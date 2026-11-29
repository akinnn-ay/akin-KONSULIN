"""Modul 2: Informasi Dosen dan Jadwal — FR-04 (UC-02), FR-05 (UC-03), FR-06 (UC-06).

Mencakup:
- Melihat daftar dan profil informasi dosen (FR-04 / UC-02)
- Melihat slot jadwal ketersediaan konsultasi dosen (FR-05 / UC-03)
- Dosen mengelola jadwal konsultasinya: tambah, ubah, hapus, toggle status (FR-06 / UC-06)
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
from sqlalchemy import or_

from extensions import db
from models import Dosen, Jadwal, PengajuanKonsultasi, User
from utils.activity import catat_aktivitas

jadwal_bp = Blueprint("jadwal", __name__, url_prefix="/jadwal")


def dosen_required(view):
    """Pembatas akses: hanya dosen terautentikasi (atau admin) yang boleh mengelola."""
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role not in ("dosen", "admin"):
            flash("Hanya dosen yang dapat mengelola jadwal konsultasi.", "warning")
            return redirect(url_for("jadwal.index"))
        return view(*args, **kwargs)
    return wrapped


def _page_dari_request():
    try:
        return max(1, int(request.args.get("hal", "1")))
    except (TypeError, ValueError):
        return 1


# --------------------------------------------------------------------------
# UC-03 · Mahasiswa melihat jadwal dosen (FR-05)
# --------------------------------------------------------------------------
@jadwal_bp.route("")
@jadwal_bp.route("/")
@login_required
def index():
    q = request.args.get("q", "").strip()
    id_dosen = request.args.get("id_dosen", "").strip()
    tanggal_str = request.args.get("tanggal", "").strip()
    status = request.args.get("status", "").strip().lower()

    query = Jadwal.query.join(Jadwal.dosen).join(Dosen.user)

    if q:
        pola = f"%{q}%"
        query = query.filter(
            or_(
                User.nama.like(pola),
                Dosen.nip.like(pola),
                Jadwal.lokasi.like(pola),
                Jadwal.catatan.like(pola),
            )
        )

    if id_dosen.isdigit():
        query = query.filter(Jadwal.id_dosen == int(id_dosen))

    if tanggal_str:
        try:
            filter_tgl = datetime.strptime(tanggal_str, "%Y-%m-%d").date()
            query = query.filter(Jadwal.tanggal == filter_tgl)
        except ValueError:
            pass

    if status in ("tersedia", "terisi", "nonaktif"):
        query = query.filter(Jadwal.status_jadwal == status)

    data = query.order_by(
        Jadwal.tanggal.desc(),
        Jadwal.jam_mulai.asc()
    ).paginate(page=_page_dari_request(), per_page=12, error_out=False)

    daftar_dosen = Dosen.query.join(Dosen.user).order_by(User.nama).all()

    return render_template(
        "jadwal/index.html",
        data=data,
        daftar_dosen=daftar_dosen,
        q=q,
        id_dosen=id_dosen,
        tanggal_str=tanggal_str,
        status=status,
    )


# --------------------------------------------------------------------------
# UC-02 · Mahasiswa melihat daftar dan informasi dosen (FR-04)
# --------------------------------------------------------------------------
@jadwal_bp.route("/dosen")
@login_required
def daftar_dosen():
    q = request.args.get("q", "").strip()
    bidang = request.args.get("bidang", "").strip()

    query = Dosen.query.join(Dosen.user)

    if q:
        pola = f"%{q}%"
        query = query.filter(
            or_(
                User.nama.like(pola),
                User.email.like(pola),
                Dosen.nip.like(pola),
                Dosen.bidang_keahlian.like(pola),
            )
        )

    if bidang:
        query = query.filter(Dosen.bidang_keahlian.like(f"%{bidang}%"))

    data = query.order_by(User.nama).paginate(
        page=_page_dari_request(), per_page=12, error_out=False
    )

    daftar_bidang = [
        b[0] for b in db.session.query(Dosen.bidang_keahlian)
        .filter(Dosen.bidang_keahlian.isnot(None))
        .distinct()
        .order_by(Dosen.bidang_keahlian)
        .all()
    ]

    return render_template(
        "jadwal/dosen_list.html",
        data=data,
        daftar_bidang=daftar_bidang,
        q=q,
        bidang=bidang,
    )


@jadwal_bp.route("/dosen/<int:id_user>")
@login_required
def detail_dosen(id_user):
    dosen = Dosen.query.get_or_404(id_user)
    jadwal_aktif = Jadwal.query.filter_by(
        id_dosen=dosen.id_user,
        status_jadwal="tersedia"
    ).order_by(Jadwal.tanggal.asc(), Jadwal.jam_mulai.asc()).all()

    riwayat_jadwal = Jadwal.query.filter(
        Jadwal.id_dosen == dosen.id_user,
        Jadwal.status_jadwal != "tersedia"
    ).order_by(Jadwal.tanggal.desc()).limit(10).all()

    return render_template(
        "jadwal/dosen_detail.html",
        dosen=dosen,
        jadwal_aktif=jadwal_aktif,
        riwayat_jadwal=riwayat_jadwal,
    )


# --------------------------------------------------------------------------
# UC-06 · Dosen mengelola jadwal konsultasinya (FR-06)
# --------------------------------------------------------------------------
@jadwal_bp.route("/kelola")
@dosen_required
def kelola():
    # Pastikan dosen memiliki id_user
    dosen = current_user.dosen
    if not dosen and current_user.role == "admin":
        flash("Sebagai admin, Anda dapat melihat seluruh jadwal di menu utama Jadwal.", "info")
        return redirect(url_for("jadwal.index"))

    periode = request.args.get("periode", "semua").strip().lower()
    status = request.args.get("status", "").strip().lower()

    query = Jadwal.query.filter_by(id_dosen=dosen.id_user)
    hari_ini = date.today()

    if periode == "mendatang":
        query = query.filter(Jadwal.tanggal >= hari_ini)
    elif periode == "lewat":
        query = query.filter(Jadwal.tanggal < hari_ini)

    if status in ("tersedia", "terisi", "nonaktif"):
        query = query.filter(Jadwal.status_jadwal == status)

    data = query.order_by(
        Jadwal.tanggal.desc(),
        Jadwal.jam_mulai.asc()
    ).paginate(page=_page_dari_request(), per_page=15, error_out=False)

    total_tersedia = Jadwal.query.filter_by(id_dosen=dosen.id_user, status_jadwal="tersedia").count()
    total_terisi = Jadwal.query.filter_by(id_dosen=dosen.id_user, status_jadwal="terisi").count()
    total_nonaktif = Jadwal.query.filter_by(id_dosen=dosen.id_user, status_jadwal="nonaktif").count()

    return render_template(
        "jadwal/kelola.html",
        data=data,
        periode=periode,
        status=status,
        total_tersedia=total_tersedia,
        total_terisi=total_terisi,
        total_nonaktif=total_nonaktif,
    )


@jadwal_bp.route("/tambah", methods=["GET", "POST"])
@dosen_required
def tambah():
    dosen = current_user.dosen
    if not dosen:
        flash("Profil dosen tidak ditemukan.", "danger")
        return redirect(url_for("jadwal.index"))

    if request.method == "POST":
        hasil, pesan = _simpan_jadwal(None, dosen.id_user)
        if hasil:
            flash(pesan, "success")
            return redirect(url_for("jadwal.kelola"))
        flash(pesan, "danger")

    return render_template("jadwal/form.html", item=None)


@jadwal_bp.route("/<int:id_jadwal>/edit", methods=["GET", "POST"])
@dosen_required
def edit(id_jadwal):
    item = Jadwal.query.get_or_404(id_jadwal)

    # Validasi kepemilikan jadwal (kecuali admin)
    if current_user.role != "admin" and item.id_dosen != current_user.id_user:
        flash("Anda tidak memiliki izin mengubah jadwal milik dosen lain.", "danger")
        return redirect(url_for("jadwal.kelola"))

    if request.method == "POST":
        hasil, pesan = _simpan_jadwal(item, item.id_dosen)
        if hasil:
            flash(pesan, "success")
            return redirect(url_for("jadwal.kelola"))
        flash(pesan, "danger")

    return render_template("jadwal/form.html", item=item)


def _simpan_jadwal(item, id_dosen):
    tanggal_str = request.form.get("tanggal", "").strip()
    jam_mulai_str = request.form.get("jam_mulai", "").strip()
    jam_selesai_str = request.form.get("jam_selesai", "").strip()
    lokasi = request.form.get("lokasi", "").strip()
    status_jadwal = request.form.get("status_jadwal", "tersedia").strip().lower()
    catatan = request.form.get("catatan", "").strip()

    errors = []
    if not tanggal_str:
        errors.append("Tanggal konsultasi wajib diisi.")
    if not jam_mulai_str or not jam_selesai_str:
        errors.append("Jam mulai dan jam selesai wajib diisi.")
    if len(lokasi) < 3:
        errors.append("Lokasi konsultasi minimal 3 karakter.")
    if status_jadwal not in ("tersedia", "terisi", "nonaktif"):
        errors.append("Status jadwal tidak valid.")

    tanggal = None
    jam_mulai = None
    jam_selesai = None

    if not errors:
        try:
            tanggal = datetime.strptime(tanggal_str, "%Y-%m-%d").date()
        except ValueError:
            errors.append("Format tanggal tidak valid (harus YYYY-MM-DD).")

        try:
            jam_mulai = datetime.strptime(jam_mulai_str, "%H:%M").time()
            jam_selesai = datetime.strptime(jam_selesai_str, "%H:%M").time()
            if jam_selesai <= jam_mulai:
                errors.append("Jam selesai harus lebih akhir dari jam mulai.")
        except ValueError:
            errors.append("Format jam tidak valid (harus HH:MM).")

    # Cek bentrok jadwal dosen yang sama di waktu yang sama
    if not errors and tanggal and jam_mulai and jam_selesai:
        query_bentrok = Jadwal.query.filter(
            Jadwal.id_dosen == id_dosen,
            Jadwal.tanggal == tanggal,
            Jadwal.jam_mulai < jam_selesai,
            Jadwal.jam_selesai > jam_mulai,
        )
        if item is not None:
            query_bentrok = query_bentrok.filter(Jadwal.id_jadwal != item.id_jadwal)

        bentrok = query_bentrok.first()
        if bentrok:
            errors.append(
                f"Waktu bentrok dengan jadwal Anda yang lain pada hari tersebut: "
                f"{bentrok.jam_format} di {bentrok.lokasi}."
            )

    if errors:
        return False, "; ".join(errors)

    if item is None:
        item = Jadwal(
            id_dosen=id_dosen,
            tanggal=tanggal,
            jam_mulai=jam_mulai,
            jam_selesai=jam_selesai,
            lokasi=lokasi,
            status_jadwal=status_jadwal,
            catatan=catatan or None,
        )
        db.session.add(item)
        aksi = "tambah"
        keterangan = f"Menambahkan slot jadwal konsultasi pada {item.tanggal_format} ({item.jam_format})."
    else:
        item.tanggal = tanggal
        item.jam_mulai = jam_mulai
        item.jam_selesai = jam_selesai
        item.lokasi = lokasi
        item.status_jadwal = status_jadwal
        item.catatan = catatan or None
        aksi = "ubah"
        keterangan = f"Memperbarui slot jadwal konsultasi pada {item.tanggal_format} ({item.jam_format})."

    catat_aktivitas(current_user, "konsultasi", aksi, keterangan)
    db.session.commit()

    return True, f"Slot jadwal berhasil {'ditambahkan' if aksi == 'tambah' else 'diperbarui'}."


@jadwal_bp.route("/<int:id_jadwal>/hapus", methods=["POST"])
@dosen_required
def hapus(id_jadwal):
    item = Jadwal.query.get_or_404(id_jadwal)

    if current_user.role != "admin" and item.id_dosen != current_user.id_user:
        flash("Anda tidak memiliki izin menghapus jadwal ini.", "danger")
        return redirect(url_for("jadwal.kelola"))

    ada_pengajuan = db.session.query(PengajuanKonsultasi.id_pengajuan).filter_by(
        id_jadwal=item.id_jadwal
    ).first()
    if ada_pengajuan:
        flash(
            "Slot jadwal tidak dapat dihapus karena masih terkait pengajuan konsultasi. "
            "Selesaikan/tolak pengajuan terlebih dahulu.",
            "danger",
        )
        return redirect(url_for("jadwal.kelola"))

    tgl_info = item.tanggal_format
    jam_info = item.jam_format

    db.session.delete(item)
    catat_aktivitas(
        current_user,
        "konsultasi",
        "hapus",
        f"Menghapus slot jadwal konsultasi pada {tgl_info} ({jam_info}).",
    )
    db.session.commit()

    flash(f"Slot jadwal ({tgl_info}, {jam_info}) berhasil dihapus.", "success")
    return redirect(url_for("jadwal.kelola"))


@jadwal_bp.route("/<int:id_jadwal>/toggle", methods=["POST"])
@dosen_required
def toggle_status(id_jadwal):
    item = Jadwal.query.get_or_404(id_jadwal)

    if current_user.role != "admin" and item.id_dosen != current_user.id_user:
        flash("Anda tidak memiliki izin mengubah jadwal ini.", "danger")
        return redirect(url_for("jadwal.kelola"))

    if item.status_jadwal == "tersedia":
        item.status_jadwal = "nonaktif"
        status_teks = "dinonaktifkan"
    else:
        item.status_jadwal = "tersedia"
        status_teks = "diaktifkan kembali (tersedia)"

    catat_aktivitas(
        current_user,
        "konsultasi",
        "ubah_status",
        f"Mengubah status slot jadwal {item.tanggal_format} menjadi {item.status_jadwal}.",
    )
    db.session.commit()

    flash(f"Status jadwal berhasil {status_teks}.", "success")
    return redirect(url_for("jadwal.kelola"))
