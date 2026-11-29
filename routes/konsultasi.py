"""Modul 3: Pengajuan dan Pengelolaan Konsultasi.

Mendukung:
- FR-07 / UC-04 : Mahasiswa mengajukan konsultasi (pilih slot, isi topik & keterangan)
- FR-08 / UC-07 : Dosen melihat pengajuan konsultasi yang masuk
- FR-09 / UC-08 : Dosen menerima atau menolak pengajuan
- FR-10 / UC-09 : Dosen memberikan jadwal alternatif
- Bonus antar-modul : status pengajuan mahasiswa, agenda dosen (fondasi Modul 4)
"""

from datetime import date, datetime
from functools import wraps

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required
from sqlalchemy import func, or_

from extensions import db
from models import Jadwal, Mahasiswa, PengajuanKonsultasi, User
from utils.activity import catat_aktivitas

konsultasi_bp = Blueprint("konsultasi", __name__, url_prefix="/konsultasi")

# Status yang masih "aktif" (belum final) dari sudut pandang antrean
STATUS_ANTREAN = ("menunggu", "menunggu_konfirmasi_alternatif")

SEMUA_STATUS = (
    "menunggu",
    "diterima",
    "ditolak",
    "menunggu_konfirmasi_alternatif",
    "selesai",
    "dibatalkan",
)


def _page_dari_request():
    try:
        return max(1, int(request.args.get("hal", "1")))
    except (TypeError, ValueError):
        return 1


def mahasiswa_required(view):
    """Pembatas akses: hanya mahasiswa terautentikasi."""
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role != "mahasiswa" or not current_user.mahasiswa:
            flash("Halaman ini hanya untuk mahasiswa.", "warning")
            return redirect(url_for("auth.dashboard"))
        return view(*args, **kwargs)
    return wrapped


def dosen_required(view):
    """Pembatas akses: hanya dosen terautentikasi."""
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role != "dosen" or not current_user.dosen:
            flash("Halaman ini hanya untuk dosen.", "warning")
            return redirect(url_for("auth.dashboard"))
        return view(*args, **kwargs)
    return wrapped


def _pengajuan_milik_dosen(pengajuan):
    """Pastikan pengajuan mengarah ke slot jadwal milik dosen yang sedang login."""
    return (
        pengajuan is not None
        and pengajuan.id_jadwal is not None
        and pengajuan.jadwal is not None
        and pengajuan.jadwal.id_dosen == current_user.id_user
    )


def _slot_masih_terbuka(slot):
    """Slot masih dapat diajukan jika tersedia dan tanggalnya belum lewat."""
    if slot.status_jadwal != "tersedia":
        return False, "Slot jadwal ini tidak lagi tersedia untuk pengajuan."
    if slot.tanggal < date.today():
        return False, (
            f"Slot jadwal pada {slot.tanggal_format} sudah lewat dan "
            f"tidak dapat diajukan lagi."
        )
    if slot.tanggal == date.today() and slot.jam_selesai <= datetime.now().time():
        return False, "Slot jadwal hari ini sudah berakhir dan tidak dapat diajukan lagi."
    return True, None


def _statistik_pengajuan_dosen():
    """Rekap jumlah pengajuan per status untuk dosen yang sedang login."""
    baris = (
        db.session.query(
            PengajuanKonsultasi.status_pengajuan,
            func.count(PengajuanKonsultasi.id_pengajuan),
        )
        .join(PengajuanKonsultasi.jadwal)
        .filter(Jadwal.id_dosen == current_user.id_user)
        .group_by(PengajuanKonsultasi.status_pengajuan)
        .all()
    )
    hasil = {status: 0 for status in SEMUA_STATUS}
    for status, jumlah in baris:
        hasil[status] = jumlah
    return hasil


# --------------------------------------------------------------------------
# UC-04 · Mahasiswa: memilih slot & mengajukan konsultasi (FR-07)
# --------------------------------------------------------------------------
@konsultasi_bp.route("/baru")
@mahasiswa_required
def baru():
    """Landing 'Ajukan Konsultasi': pilih salah satu slot yang tersedia."""
    id_pending = db.session.query(PengajuanKonsultasi.id_jadwal).filter(
        PengajuanKonsultasi.id_mahasiswa == current_user.id_user,
        PengajuanKonsultasi.status_pengajuan.in_(STATUS_ANTREAN),
    )

    query = Jadwal.query.join(Jadwal.dosen).filter(
        Jadwal.status_jadwal == "tersedia",
        Jadwal.tanggal >= date.today(),
        ~Jadwal.id_jadwal.in_(id_pending),
    )

    data = query.order_by(
        Jadwal.tanggal.asc(),
        Jadwal.jam_mulai.asc(),
    ).paginate(page=_page_dari_request(), per_page=12, error_out=False)

    return render_template("konsultasi/baru.html", data=data)


@konsultasi_bp.route("/ajukan/<int:id_jadwal>", methods=["GET", "POST"])
@mahasiswa_required
def ajukan(id_jadwal):
    """Formulir pengajuan konsultasi untuk satu slot jadwal tertentu (FR-07)."""
    slot = db.session.get(Jadwal, id_jadwal)
    if not slot:
        flash("Slot jadwal tidak ditemukan.", "danger")
        return redirect(url_for("konsultasi.baru"))

    # Slot yang sudah lewat tidak bisa diajukan; tampilkan halaman informatif.
    if slot.tanggal < date.today():
        return render_template(
            "konsultasi/form_ajukan.html",
            slot=slot,
            lewat=True,
            pesan=(
                f"Slot jadwal {slot.tanggal_format} ({slot.jam_format}) sudah lewat. "
                "Mahasiswa tidak dapat mengirim pengajuan pada slot yang sudah berlalu."
            ),
        )

    if request.method == "POST":
        topik = request.form.get("topik", "").strip()
        keterangan = request.form.get("keterangan", "").strip()

        ok, pesan = _slot_masih_terbuka(slot)
        if not ok:
            flash(pesan, "danger")
            return render_template("konsultasi/form_ajukan.html", slot=slot)

        if len(topik) < 3:
            flash("Topik konsultasi wajib diisi minimal 3 karakter.", "danger")
            return render_template("konsultasi/form_ajukan.html", slot=slot)

        sudah_pending = PengajuanKonsultasi.query.filter(
            PengajuanKonsultasi.id_mahasiswa == current_user.id_user,
            PengajuanKonsultasi.id_jadwal == slot.id_jadwal,
            PengajuanKonsultasi.status_pengajuan.in_(STATUS_ANTREAN),
        ).first()
        if sudah_pending:
            flash(
                "Anda sudah mengajukan permohonan pada slot ini dan masih "
                "menunggu respons dosen.",
                "warning",
            )
            return redirect(url_for("konsultasi.status"))

        pengajuan = PengajuanKonsultasi(
            id_mahasiswa=current_user.id_user,
            id_jadwal=slot.id_jadwal,
            topik=topik,
            keterangan=keterangan or None,
            status_pengajuan="menunggu",
        )
        db.session.add(pengajuan)
        catat_aktivitas(
            current_user,
            "konsultasi",
            "ajukan",
            (
                f"Mengajukan konsultasi: '{topik}' pada slot "
                f"{slot.tanggal_format} ({slot.jam_format}) bersama "
                f"{slot.dosen.user.nama}."
            ),
        )
        db.session.commit()

        flash(
            "Pengajuan konsultasi berhasil dikirim. Silakan pantau statusnya "
            "di menu Status Pengajuan.",
            "success",
        )
        return redirect(url_for("konsultasi.status"))

    return render_template("konsultasi/form_ajukan.html", slot=slot)


# --------------------------------------------------------------------------
# UC-05 (fondasi Modul 4) · Mahasiswa melihat status pengajuannya
# --------------------------------------------------------------------------
@konsultasi_bp.route("/status")
@mahasiswa_required
def status():
    data = (
        PengajuanKonsultasi.query.filter_by(id_mahasiswa=current_user.id_user)
        .order_by(PengajuanKonsultasi.dibuat_pada.desc())
        .paginate(page=_page_dari_request(), per_page=10, error_out=False)
    )

    ringkasan = {
        "total": PengajuanKonsultasi.query.filter_by(
            id_mahasiswa=current_user.id_user
        ).count(),
        "menunggu": PengajuanKonsultasi.query.filter_by(
            id_mahasiswa=current_user.id_user, status_pengajuan="menunggu"
        ).count(),
        "diterima": PengajuanKonsultasi.query.filter_by(
            id_mahasiswa=current_user.id_user, status_pengajuan="diterima"
        ).count(),
        "alternatif": PengajuanKonsultasi.query.filter_by(
            id_mahasiswa=current_user.id_user,
            status_pengajuan="menunggu_konfirmasi_alternatif",
        ).count(),
    }

    return render_template("konsultasi/status.html", data=data, ringkasan=ringkasan)


@konsultasi_bp.route("/status/<int:id_pengajuan>/konfirmasi-alternatif", methods=["POST"])
@mahasiswa_required
def konfirmasi_alternatif(id_pengajuan):
    """Mahasiswa menyetujui jadwal alternatif yang diusulkan dosen."""
    pengajuan = db.session.get(PengajuanKonsultasi, id_pengajuan)
    if not pengajuan or pengajuan.id_mahasiswa != current_user.id_user:
        flash("Pengajuan tidak ditemukan.", "danger")
        return redirect(url_for("konsultasi.status"))

    if pengajuan.status_pengajuan != "menunggu_konfirmasi_alternatif":
        flash("Tidak ada jadwal alternatif yang menunggu konfirmasi.", "warning")
        return redirect(url_for("konsultasi.status"))

    pengajuan.status_pengajuan = "diterima"
    pengajuan.direspons_pada = datetime.now()
    pengajuan.catatan_dosen = (pengajuan.catatan_dosen or "").strip().rstrip(".") + (
        ". Jadwal alternatif disetujui mahasiswa."
    )
    catat_aktivitas(
        current_user,
        "konsultasi",
        "konfirmasi_alternatif",
        (
            f"Mahasiswa menyetujui jadwal alternatif untuk pengajuan "
            f"'{pengajuan.topik}' bersama {pengajuan.dosen.user.nama}."
        ),
    )
    db.session.commit()

    flash("Jadwal alternatif disetujui. Konsultasi kini berstatus Diterima.", "success")
    return redirect(url_for("konsultasi.status"))


@konsultasi_bp.route("/status/<int:id_pengajuan>/batalkan", methods=["POST"])
@mahasiswa_required
def batalkan(id_pengajuan):
    """Mahasiswa membatalkan pengajuan yang masih berstatus menunggu."""
    pengajuan = db.session.get(PengajuanKonsultasi, id_pengajuan)
    if not pengajuan or pengajuan.id_mahasiswa != current_user.id_user:
        flash("Pengajuan tidak ditemukan.", "danger")
        return redirect(url_for("konsultasi.status"))

    if pengajuan.status_pengajuan not in STATUS_ANTREAN:
        flash("Pengajuan sudah diproses dosen dan tidak dapat dibatalkan.", "warning")
        return redirect(url_for("konsultasi.status"))

    pengajuan.status_pengajuan = "dibatalkan"
    pengajuan.direspons_pada = datetime.now()
    pengajuan.catatan_dosen = (pengajuan.catatan_dosen or "").strip().rstrip(".") + (
        ". Dibatalkan oleh mahasiswa."
    )
    catat_aktivitas(
        current_user,
        "konsultasi",
        "batalkan",
        f"Mahasiswa membatalkan pengajuan konsultasi '{pengajuan.topik}'.",
    )
    db.session.commit()

    flash("Pengajuan konsultasi dibatalkan.", "success")
    return redirect(url_for("konsultasi.status"))


# --------------------------------------------------------------------------
# UC-07 · Dosen: melihat pengajuan masuk (FR-08)
# --------------------------------------------------------------------------
@konsultasi_bp.route("/masuk")
@dosen_required
def masuk():
    status_filter = request.args.get("status", "").strip().lower()
    q = request.args.get("q", "").strip()

    query = (
        PengajuanKonsultasi.query
        .join(PengajuanKonsultasi.jadwal)
        .join(PengajuanKonsultasi.mahasiswa)
        .join(Mahasiswa.user)
        .filter(Jadwal.id_dosen == current_user.id_user)
    )

    if status_filter in SEMUA_STATUS:
        query = query.filter(PengajuanKonsultasi.status_pengajuan == status_filter)

    if q:
        pola = f"%{q}%"
        query = query.filter(
            or_(
                PengajuanKonsultasi.topik.like(pola),
                PengajuanKonsultasi.keterangan.like(pola),
                User.nama.like(pola),
            )
        )

    data = query.order_by(PengajuanKonsultasi.dibuat_pada.desc()).paginate(
        page=_page_dari_request(), per_page=10, error_out=False
    )

    return render_template(
        "konsultasi/masuk.html",
        data=data,
        status_filter=status_filter,
        q=q,
        statistik=_statistik_pengajuan_dosen(),
    )


@konsultasi_bp.route("/masuk/<int:id_pengajuan>")
@dosen_required
def detail(id_pengajuan):
    """Detail satu pengajuan + tombol aksi respons dosen."""
    pengajuan = db.session.get(PengajuanKonsultasi, id_pengajuan)
    if not _pengajuan_milik_dosen(pengajuan):
        flash("Pengajuan tidak ditemukan atau bukan milik Anda.", "danger")
        return redirect(url_for("konsultasi.masuk"))

    return render_template("konsultasi/detail.html", p=pengajuan)


# --------------------------------------------------------------------------
# UC-08 · Dosen: menerima / menolak pengajuan (FR-09)
# --------------------------------------------------------------------------
@konsultasi_bp.route("/masuk/<int:id_pengajuan>/terima", methods=["POST"])
@dosen_required
def terima(id_pengajuan):
    pengajuan = db.session.get(PengajuanKonsultasi, id_pengajuan)
    if not _pengajuan_milik_dosen(pengajuan):
        flash("Pengajuan tidak ditemukan atau bukan milik Anda.", "danger")
        return redirect(url_for("konsultasi.masuk"))

    if pengajuan.status_pengajuan != "menunggu":
        flash("Hanya pengajuan berstatus Menunggu yang dapat diterima.", "warning")
        return redirect(url_for("konsultasi.masuk"))

    slot = pengajuan.jadwal
    if slot.status_jadwal == "terisi":
        flash(
            "Slot jadwal sudah terisi oleh sesi lain. Tolak pengajuan ini "
            "atau berikan jadwal alternatif.",
            "danger",
        )
        return redirect(url_for("konsultasi.masuk"))

    pengajuan.status_pengajuan = "diterima"
    pengajuan.direspons_pada = datetime.now()
    slot.status_jadwal = "terisi"

    # Otomatis tolak pengajuan lain yang masih mengantre di slot yang sama
    pesaing = PengajuanKonsultasi.query.filter(
        PengajuanKonsultasi.id_jadwal == slot.id_jadwal,
        PengajuanKonsultasi.id_pengajuan != pengajuan.id_pengajuan,
        PengajuanKonsultasi.status_pengajuan.in_(STATUS_ANTREAN),
    ).all()
    for p in pesaing:
        p.status_pengajuan = "ditolak"
        p.direspons_pada = datetime.now()
        p.catatan_dosen = (
            (p.catatan_dosen or "").strip().rstrip(".") +
            ". Slot ini telah disetujui untuk pengajuan mahasiswa lain."
        )

    catat_aktivitas(
        current_user,
        "konsultasi",
        "terima",
        (
            f"Dosen menerima pengajuan '{pengajuan.topik}' dari "
            f"{pengajuan.mahasiswa.user.nama} untuk slot "
            f"{slot.tanggal_format} ({slot.jam_format})."
        ),
    )
    db.session.commit()

    flash("Pengajuan diterima. Slot jadwal kini berstatus Terisi.", "success")
    return redirect(url_for("konsultasi.masuk"))


@konsultasi_bp.route("/masuk/<int:id_pengajuan>/tolak", methods=["POST"])
@dosen_required
def tolak(id_pengajuan):
    pengajuan = db.session.get(PengajuanKonsultasi, id_pengajuan)
    if not _pengajuan_milik_dosen(pengajuan):
        flash("Pengajuan tidak ditemukan atau bukan milik Anda.", "danger")
        return redirect(url_for("konsultasi.masuk"))

    alasan = request.form.get("alasan", "").strip()
    if not alasan:
        flash("Alasan penolakan wajib diisi.", "danger")
        return redirect(url_for("konsultasi.detail", id_pengajuan=id_pengajuan))

    if pengajuan.status_pengajuan != "menunggu":
        flash("Hanya pengajuan berstatus Menunggu yang dapat ditolak.", "warning")
        return redirect(url_for("konsultasi.masuk"))

    pengajuan.status_pengajuan = "ditolak"
    pengajuan.catatan_dosen = alasan
    pengajuan.direspons_pada = datetime.now()
    catat_aktivitas(
        current_user,
        "konsultasi",
        "tolak",
        (
            f"Dosen menolak pengajuan '{pengajuan.topik}' dari "
            f"{pengajuan.mahasiswa.user.nama}. Alasan: {alasan}"
        ),
    )
    db.session.commit()

    flash("Pengajuan telah ditolak. Alasan telah dikirim ke mahasiswa.", "success")
    return redirect(url_for("konsultasi.masuk"))


# --------------------------------------------------------------------------
# UC-09 · Dosen: memberi jadwal alternatif (FR-10)
# --------------------------------------------------------------------------
@konsultasi_bp.route("/masuk/<int:id_pengajuan>/alternatif", methods=["GET", "POST"])
@dosen_required
def alternatif(id_pengajuan):
    pengajuan = db.session.get(PengajuanKonsultasi, id_pengajuan)
    if not _pengajuan_milik_dosen(pengajuan):
        flash("Pengajuan tidak ditemukan atau bukan milik Anda.", "danger")
        return redirect(url_for("konsultasi.masuk"))

    if pengajuan.status_pengajuan != "menunggu":
        flash(
            "Hanya pengajuan berstatus Menunggu yang dapat diberi alternatif.",
            "warning",
        )
        return redirect(url_for("konsultasi.masuk"))

    if request.method == "POST":
        jadwal_alt = request.form.get("jadwal_alternatif", "").strip()
        catatan = request.form.get("catatan_dosen", "").strip()

        if len(jadwal_alt) < 5:
            flash("Usulan jadwal alternatif wajib diisi (minimal 5 karakter).", "danger")
            return render_template("konsultasi/form_alternatif.html", p=pengajuan)

        pengajuan.jadwal_alternatif = jadwal_alt
        pengajuan.catatan_dosen = catatan or None
        pengajuan.status_pengajuan = "menunggu_konfirmasi_alternatif"
        pengajuan.direspons_pada = datetime.now()
        catat_aktivitas(
            current_user,
            "konsultasi",
            "alternatif",
            (
                f"Dosen mengusulkan jadwal alternatif untuk pengajuan "
                f"'{pengajuan.topik}' dari {pengajuan.mahasiswa.user.nama}: {jadwal_alt}"
            ),
        )
        db.session.commit()

        flash("Jadwal alternatif terkirim. Menunggu konfirmasi mahasiswa.", "success")
        return redirect(url_for("konsultasi.masuk"))

    return render_template("konsultasi/form_alternatif.html", p=pengajuan)


@konsultasi_bp.route("/masuk/<int:id_pengajuan>/selesai", methods=["POST"])
@dosen_required
def tandai_selesai(id_pengajuan):
    """Dosen menandai sesi konsultasi yang telah dilaksanakan."""
    pengajuan = db.session.get(PengajuanKonsultasi, id_pengajuan)
    if not _pengajuan_milik_dosen(pengajuan):
        flash("Pengajuan tidak ditemukan atau bukan milik Anda.", "danger")
        return redirect(url_for("konsultasi.masuk"))

    if pengajuan.status_pengajuan != "diterima":
        flash("Hanya konsultasi berstatus Diterima yang dapat ditandai selesai.", "warning")
        return redirect(url_for("konsultasi.masuk"))

    pengajuan.status_pengajuan = "selesai"
    pengajuan.catatan_dosen = (pengajuan.catatan_dosen or "").strip().rstrip(".") + (
        ". Sesi konsultasi telah selesai dilaksanakan."
    )
    catat_aktivitas(
        current_user,
        "konsultasi",
        "selesai",
        (
            f"Dosen menandai selesai konsultasi '{pengajuan.topik}' bersama "
            f"{pengajuan.mahasiswa.user.nama}."
        ),
    )
    db.session.commit()

    flash("Konsultasi ditandai selesai.", "success")
    return redirect(url_for("konsultasi.agenda"))


# --------------------------------------------------------------------------
# Dosen: agenda konsultasi (disetujui) & riwayat selesai/ditolak
# --------------------------------------------------------------------------
@konsultasi_bp.route("/agenda")
@dosen_required
def agenda():
    style = request.args.get("periode", "mendatang").strip().lower()
    hari_ini = date.today()

    agenda_query = (
        PengajuanKonsultasi.query
        .join(PengajuanKonsultasi.jadwal)
        .filter(
            Jadwal.id_dosen == current_user.id_user,
            PengajuanKonsultasi.status_pengajuan == "diterima",
        )
    )

    if style == "lewat":
        agenda_query = agenda_query.filter(Jadwal.tanggal < hari_ini)
    else:
        agenda_query = agenda_query.filter(Jadwal.tanggal >= hari_ini)

    agenda = agenda_query.order_by(
        Jadwal.tanggal.asc(), Jadwal.jam_mulai.asc()
    ).all()

    riwayat = (
        PengajuanKonsultasi.query
        .join(PengajuanKonsultasi.jadwal)
        .filter(
            Jadwal.id_dosen == current_user.id_user,
            PengajuanKonsultasi.status_pengajuan.in_(
                ["selesai", "ditolak", "dibatalkan"]
            ),
        )
        .order_by(PengajuanKonsultasi.dibuat_pada.desc())
        .limit(20)
        .all()
    )

    return render_template(
        "konsultasi/agenda.html",
        agenda=agenda,
        riwayat=riwayat,
        style=style,
        hari_ini=hari_ini,
    )