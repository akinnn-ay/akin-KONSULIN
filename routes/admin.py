"""Modul Administrasi Sistem — FR-03 (UC-13), FR-14 (UC-11), FR-15 (UC-12), FR-16 (UC-14).

Semua rute pada blueprint ini hanya boleh diakses oleh pengguna berperan `admin`.
"""

import re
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
from models import (
    AktivitasSistem,
    Admin,
    Dosen,
    Mahasiswa,
    User,
)
from utils.activity import catat_aktivitas

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
KATA_SANDI_BAWAAN = "konsulin123"

ROLE_LABEL = {
    "mahasiswa": "Mahasiswa",
    "dosen": "Dosen",
    "admin": "Admin",
}


def admin_required(view):
    """Pembatas akses: hanya admin terautentikasi yang boleh lewat."""

    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role != "admin":
            flash("Anda tidak memiliki akses ke halaman administrasi ini.", "danger")
            return redirect(url_for("auth.dashboard"))
        return view(*args, **kwargs)

    return wrapped


def _page_dari_request():
    try:
        return max(1, int(request.args.get("hal", "1")))
    except (TypeError, ValueError):
        return 1


# --------------------------------------------------------------------------
# UC-11 · Kelola Data Mahasiswa (FR-14)
# --------------------------------------------------------------------------
@admin_bp.route("")
@admin_bp.route("/")
@admin_required
def index():
    return redirect(url_for("admin.mahasiswa"))


@admin_bp.route("/mahasiswa")
@admin_required
def mahasiswa():
    q = request.args.get("q", "").strip()
    angkatan = request.args.get("angkatan", "").strip()

    query = Mahasiswa.query.join(Mahasiswa.user)
    if q:
        pola = f"%{q}%"
        query = query.filter(
            or_(User.nama.like(pola), User.email.like(pola), Mahasiswa.nim.like(pola))
        )
    if angkatan.isdigit():
        query = query.filter(Mahasiswa.angkatan == int(angkatan))

    data = query.order_by(Mahasiswa.nim).paginate(
        page=_page_dari_request(), per_page=10, error_out=False
    )

    daftar_angkatan = [
        (a[0])
        for a in db.session.query(Mahasiswa.angkatan)
        .distinct()
        .order_by(Mahasiswa.angkatan.desc())
        .all()
    ]
    daftar_dosen = Dosen.query.join(Dosen.user).order_by(User.nama).all()

    return render_template(
        "admin/mahasiswa.html",
        data=data,
        daftar_angkatan=daftar_angkatan,
        daftar_dosen=daftar_dosen,
        q=q,
        angkatan=angkatan,
        halaman_aktif="mahasiswa",
    )


@admin_bp.route("/mahasiswa/tambah", methods=["GET", "POST"])
@admin_required
def mahasiswa_tambah():
    if request.method == "POST":
        hasil, pesan = _simpan_mahasiswa(None)
        if hasil:
            flash(pesan, "success")
            return redirect(url_for("admin.mahasiswa"))
        flash(pesan, "danger")

    return render_template(
        "admin/mahasiswa_form.html",
        item=None,
        daftar_dosen=Dosen.query.join(Dosen.user).order_by(User.nama).all(),
        halaman_aktif="mahasiswa",
    )


@admin_bp.route("/mahasiswa/<int:id_user>/edit", methods=["GET", "POST"])
@admin_required
def mahasiswa_edit(id_user):
    item = Mahasiswa.query.get_or_404(id_user)

    if request.method == "POST":
        hasil, pesan = _simpan_mahasiswa(item)
        if hasil:
            flash(pesan, "success")
            return redirect(url_for("admin.mahasiswa"))
        flash(pesan, "danger")

    return render_template(
        "admin/mahasiswa_form.html",
        item=item,
        daftar_dosen=Dosen.query.join(Dosen.user).order_by(User.nama).all(),
        halaman_aktif="mahasiswa",
    )


def _simpan_mahasiswa(item):
    """Validasi & simpan perubahan data mahasiswa beserta akun usernya."""
    nama = request.form.get("nama", "").strip()
    email = request.form.get("email", "").strip().lower()
    nim = request.form.get("nim", "").strip()
    angkatan = request.form.get("angkatan", "").strip()
    password = request.form.get("password", "")
    id_dosen_pa = request.form.get("id_dosen_pa", "").strip()

    errors = []
    if len(nama) < 3:
        errors.append("Nama minimal 3 karakter.")
    if not EMAIL_RE.match(email):
        errors.append("Format email tidak valid.")
    if not re.fullmatch(r"[A-Za-z0-9]{3,30}", nim):
        errors.append("Format NIM tidak valid (huruf/angka, 3–30 karakter).")
    if not (angkatan.isdigit() and len(angkatan) == 4):
        errors.append("Angkatan harus 4 digit (contoh: 2024).")
    if item is None and password and len(password) < 6:
        errors.append("Kata sandi minimal 6 karakter.")
    if password and len(password) < 6:
        errors.append("Kata sandi minimal 6 karakter.")

    if not errors:
        email_ada = User.query.filter(User.email == email, User.id_user != (item.user.id_user if item else 0)).first()
        if email_ada:
            errors.append("Alamat email sudah dipakai akun lain.")

        nim_ada = Mahasiswa.query.filter(
            Mahasiswa.nim == nim,
            Mahasiswa.id_user != (item.id_user if item else 0),
        ).first()
        if nim_ada:
            errors.append("NIM sudah terdaftar.")

    if errors:
        return False, "; ".join(errors)

    if item is None:
        user = User(
            nama=nama,
            email=email,
            role="mahasiswa",
            status_akun="aktif",
        )
        user.set_password(password or KATA_SANDI_BAWAAN)
        db.session.add(user)
        db.session.flush()
        item = Mahasiswa(
            id_user=user.id_user,
            nim=nim,
            angkatan=int(angkatan),
            id_dosen_pa=int(id_dosen_pa) if id_dosen_pa.isdigit() else None,
        )
        db.session.add(item)
        aksi, keterangan = "tambah", f"Menambahkan mahasiswa {nama} (NIM {nim})."
    else:
        item.user.nama = nama
        item.user.email = email
        if password:
            item.user.set_password(password)
        item.nim = nim
        item.angkatan = int(angkatan)
        item.id_dosen_pa = int(id_dosen_pa) if id_dosen_pa.isdigit() else None
        aksi, keterangan = "ubah", f"Mengubah data mahasiswa {nama} (NIM {nim})."

    catat_aktivitas(current_user, "kelola_mahasiswa", aksi, keterangan)
    db.session.commit()
    return True, f"Data mahasiswa {nama} berhasil {'ditambahkan' if aksi == 'tambah' else 'diperbarui'}."


@admin_bp.route("/mahasiswa/<int:id_user>/hapus", methods=["POST"])
@admin_required
def mahasiswa_hapus(id_user):
    item = Mahasiswa.query.get_or_404(id_user)
    nama = item.user.nama
    nim = item.nim

    user = item.user
    db.session.delete(user)  # hapus profil mahasiswa ikut ter-cascade
    catat_aktivitas(
        current_user,
        "kelola_mahasiswa",
        "hapus",
        f"Menghapus mahasiswa {nama} (NIM {nim}).",
    )
    db.session.commit()
    flash(f"Data mahasiswa {nama} (NIM {nim}) berhasil dihapus.", "success")
    return redirect(url_for("admin.mahasiswa"))


# --------------------------------------------------------------------------
# UC-12 · Kelola Data Dosen (FR-15)
# --------------------------------------------------------------------------
@admin_bp.route("/dosen")
@admin_required
def dosen():
    q = request.args.get("q", "").strip()

    query = Dosen.query.join(Dosen.user)
    if q:
        pola = f"%{q}%"
        query = query.filter(
            or_(User.nama.like(pola), User.email.like(pola), Dosen.nip.like(pola))
        )

    data = query.order_by(Dosen.nip).paginate(
        page=_page_dari_request(), per_page=10, error_out=False
    )

    return render_template(
        "admin/dosen.html",
        data=data,
        q=q,
        halaman_aktif="dosen",
    )


@admin_bp.route("/dosen/tambah", methods=["GET", "POST"])
@admin_required
def dosen_tambah():
    if request.method == "POST":
        hasil, pesan = _simpan_dosen(None)
        if hasil:
            flash(pesan, "success")
            return redirect(url_for("admin.dosen"))
        flash(pesan, "danger")

    return render_template("admin/dosen_form.html", item=None, halaman_aktif="dosen")


@admin_bp.route("/dosen/<int:id_user>/edit", methods=["GET", "POST"])
@admin_required
def dosen_edit(id_user):
    item = Dosen.query.get_or_404(id_user)

    if request.method == "POST":
        hasil, pesan = _simpan_dosen(item)
        if hasil:
            flash(pesan, "success")
            return redirect(url_for("admin.dosen"))
        flash(pesan, "danger")

    return render_template("admin/dosen_form.html", item=item, halaman_aktif="dosen")


def _simpan_dosen(item):
    nama = request.form.get("nama", "").strip()
    email = request.form.get("email", "").strip().lower()
    nip = request.form.get("nip", "").strip()
    bidang_keahlian = request.form.get("bidang_keahlian", "").strip()
    password = request.form.get("password", "")

    errors = []
    if len(nama) < 3:
        errors.append("Nama minimal 3 karakter.")
    if not EMAIL_RE.match(email):
        errors.append("Format email tidak valid.")
    if not re.fullmatch(r"[A-Za-z0-9\s.-]{5,30}", nip):
        errors.append("Format NIP tidak valid (5–30 karakter).")
    if password and len(password) < 6:
        errors.append("Kata sandi minimal 6 karakter.")

    if not errors:
        email_ada = User.query.filter(User.email == email, User.id_user != (item.user.id_user if item else 0)).first()
        if email_ada:
            errors.append("Alamat email sudah dipakai akun lain.")
        nip_ada = Dosen.query.filter(
            Dosen.nip == nip,
            Dosen.id_user != (item.id_user if item else 0),
        ).first()
        if nip_ada:
            errors.append("NIP sudah terdaftar.")

    if errors:
        return False, "; ".join(errors)

    if item is None:
        user = User(
            nama=nama,
            email=email,
            role="dosen",
            status_akun="aktif",
        )
        user.set_password(password or KATA_SANDI_BAWAAN)
        db.session.add(user)
        db.session.flush()
        item = Dosen(id_user=user.id_user, nip=nip, bidang_keahlian=bidang_keahlian or None)
        db.session.add(item)
        aksi = "tambah"
    else:
        item.user.nama = nama
        item.user.email = email
        if password:
            item.user.set_password(password)
        item.nip = nip
        item.bidang_keahlian = bidang_keahlian or None
        aksi = "ubah"

    catat_aktivitas(
        current_user,
        "kelola_dosen",
        aksi,
        f"{'Menambahkan' if aksi == 'tambah' else 'Mengubah'} dosen {nama} (NIP {nip}).",
    )
    db.session.commit()
    return True, f"Data dosen {nama} berhasil {'ditambahkan' if aksi == 'tambah' else 'diperbarui'}."


@admin_bp.route("/dosen/<int:id_user>/hapus", methods=["POST"])
@admin_required
def dosen_hapus(id_user):
    item = Dosen.query.get_or_404(id_user)
    nama = item.user.nama
    nip = item.nip

    if current_user.id_user == id_user:
        flash("Tidak dapat menghapus akun dosen yang sedang Anda gunakan.", "danger")
        return redirect(url_for("admin.dosen"))

    if item.mahasiswa_bimbingan:
        flash(
            f"Dosen {nama} masih menjadi Dosen PA bagi {len(item.mahasiswa_bimbingan)} mahasiswa. "
            "Pindahkan pembimbing mahasiswa tersebut terlebih dahulu.",
            "danger",
        )
        return redirect(url_for("admin.dosen"))

    db.session.delete(item.user)  # hapus profil dosen ikut ter-cascade
    catat_aktivitas(
        current_user,
        "kelola_dosen",
        "hapus",
        f"Menghapus dosen {nama} (NIP {nip}).",
    )
    db.session.commit()
    flash(f"Data dosen {nama} (NIP {nip}) berhasil dihapus.", "success")
    return redirect(url_for("admin.dosen"))


# --------------------------------------------------------------------------
# UC-13 · Kelola Akun Pengguna (FR-03)
# --------------------------------------------------------------------------
@admin_bp.route("/akun")
@admin_required
def akun():
    q = request.args.get("q", "").strip()
    role = request.args.get("role", "").strip()

    query = User.query
    if q:
        pola = f"%{q}%"
        query = query.filter(or_(User.nama.like(pola), User.email.like(pola)))
    if role in ("mahasiswa", "dosen", "admin"):
        query = query.filter(User.role == role)

    data = query.order_by(User.dibuat_pada.desc()).paginate(
        page=_page_dari_request(), per_page=10, error_out=False
    )

    return render_template(
        "admin/akun.html",
        data=data,
        q=q,
        role=role,
        role_label=ROLE_LABEL,
        halaman_aktif="akun",
    )


@admin_bp.route("/akun/tambah", methods=["GET", "POST"])
@admin_required
def akun_tambah():
    if request.method == "POST":
        hasil, pesan = _simpan_akun()
        if hasil:
            flash(pesan, "success")
            return redirect(url_for("admin.akun"))
        flash(pesan, "danger")

    return render_template("admin/akun_form.html", halaman_aktif="akun")


def _simpan_akun():
    role = request.form.get("role", "").strip().lower()
    nama = request.form.get("nama", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    nip = request.form.get("nip", "").strip()
    bidang_keahlian = request.form.get("bidang_keahlian", "").strip()

    errors = []
    if role not in ("dosen", "admin"):
        errors.append("Pilihan peran harus Dosen atau Admin.")
    if len(nama) < 3:
        errors.append("Nama minimal 3 karakter.")
    if not EMAIL_RE.match(email):
        errors.append("Format email tidak valid.")
    if password and len(password) < 6:
        errors.append("Kata sandi minimal 6 karakter.")
    if role == "dosen" and not re.fullmatch(r"[A-Za-z0-9\s.-]{5,30}", nip):
        errors.append("NIP dosen tidak valid (5–30 karakter).")

    if not errors:
        if User.query.filter_by(email=email).first():
            errors.append("Alamat email sudah terdaftar.")
        if role == "dosen" and Dosen.query.filter_by(nip=nip).first():
            errors.append("NIP sudah terdaftar.")

    if errors:
        return False, "; ".join(errors)

    user = User(nama=nama, email=email, role=role, status_akun="aktif")
    user.set_password(password or KATA_SANDI_BAWAAN)
    db.session.add(user)
    db.session.flush()

    if role == "dosen":
        db.session.add(Dosen(id_user=user.id_user, nip=nip, bidang_keahlian=bidang_keahlian or None))
    else:
        db.session.add(Admin(id_user=user.id_user))

    catat_aktivitas(
        current_user,
        "kelola_akun",
        "tambah",
        f"Membuat akun {ROLE_LABEL[role]} baru: {nama} ({email}).",
    )
    db.session.commit()

    catatan_sandi = " Kata sandi awal: konsulin123." if not password else ""
    return True, f"Akun {ROLE_LABEL[role]} {nama} berhasil dibuat.{catatan_sandi}"


@admin_bp.route("/akun/<int:id_user>/nonaktifkan", methods=["POST"])
@admin_required
def akun_nonaktifkan(id_user):
    return _atur_status_akun(id_user, nonaktif=True)


@admin_bp.route("/akun/<int:id_user>/aktifkan", methods=["POST"])
@admin_required
def akun_aktifkan(id_user):
    return _atur_status_akun(id_user, nonaktif=False)


def _atur_status_akun(id_user, nonaktif):
    target = User.query.get_or_404(id_user)

    if nonaktif and target.id_user == current_user.id_user:
        flash("Anda tidak dapat menonaktifkan akun yang sedang digunakan.", "danger")
        return redirect(url_for("admin.akun"))

    if nonaktif and target.status_akun != "aktif":
        flash(f"Akun {target.nama} sudah dalam keadaan nonaktif.", "warning")
        return redirect(url_for("admin.akun"))
    if not nonaktif and target.status_akun == "aktif":
        flash(f"Akun {target.nama} sudah dalam keadaan aktif.", "warning")
        return redirect(url_for("admin.akun"))

    target.status_akun = "nonaktif" if nonaktif else "aktif"
    catat_aktivitas(
        current_user,
        "kelola_akun",
        "nonaktifkan" if nonaktif else "aktifkan",
        f"{'Menonaktifkan' if nonaktif else 'Mengaktifkan'} akun {ROLE_LABEL.get(target.role, target.role)} {target.nama}.",
    )
    db.session.commit()

    keadaan = "dinonaktifkan" if nonaktif else "diaktifkan kembali"
    flash(f"Akun {target.nama} berhasil {keadaan}.", "success")
    return redirect(url_for("admin.akun"))


@admin_bp.route("/akun/<int:id_user>/sandi", methods=["GET", "POST"])
@admin_required
def akun_sandi(id_user):
    target = User.query.get_or_404(id_user)

    if request.method == "POST":
        password = request.form.get("password", "")
        konfirmasi = request.form.get("konfirmasi_password", "")

        if len(password) < 6:
            flash("Kata sandi minimal 6 karakter.", "danger")
        elif password != konfirmasi:
            flash("Konfirmasi kata sandi tidak cocok.", "danger")
        else:
            target.set_password(password)
            catat_aktivitas(
                current_user,
                "kelola_akun",
                "atur_sandi",
                f"Mengatur ulang kata sandi akun {ROLE_LABEL.get(target.role, target.role)} {target.nama}.",
            )
            db.session.commit()
            flash(f"Kata sandi akun {target.nama} berhasil diubah.", "success")
            return redirect(url_for("admin.akun"))

    return render_template("admin/akun_sandi.html", target=target, halaman_aktif="akun")


# --------------------------------------------------------------------------
# UC-14 · Pantau Aktivitas Sistem (FR-16)
# --------------------------------------------------------------------------
@admin_bp.route("/aktivitas")
@admin_required
def aktivitas():
    tipe = request.args.get("tipe", "").strip()
    q = request.args.get("q", "").strip()

    query = AktivitasSistem.query.options(db.joinedload(AktivitasSistem.user))
    if tipe in ("autentikasi", "kelola_mahasiswa", "kelola_dosen", "kelola_akun", "konsultasi", "sistem"):
        query = query.filter(AktivitasSistem.tipe_aktivitas == tipe)
    if q:
        query = query.filter(AktivitasSistem.deskripsi.like(f"%{q}%"))

    data = query.order_by(AktivitasSistem.dibuat_pada.desc()).paginate(
        page=_page_dari_request(), per_page=15, error_out=False
    )

    return render_template(
        "admin/aktivitas.html",
        data=data,
        tipe=tipe,
        q=q,
        tipe_label={
            "autentikasi": "Autentikasi",
            "kelola_mahasiswa": "Kelola Mahasiswa",
            "kelola_dosen": "Kelola Dosen",
            "kelola_akun": "Kelola Akun",
            "konsultasi": "Konsultasi",
            "sistem": "Sistem",
        },
        halaman_aktif="aktivitas",
    )