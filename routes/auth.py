import re

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required, login_user, logout_user

from extensions import db
from models import Admin, Dosen, Mahasiswa, User
from utils.activity import catat_aktivitas
from utils.mail import generate_reset_token, send_reset_email, verify_reset_token

auth_bp = Blueprint("auth", __name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("auth.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password) and user.is_active:
            login_user(user, remember=request.form.get("remember") == "on")
            catat_aktivitas(
                user,
                "autentikasi",
                "login",
                f"{user.nama} ({user.email}) masuk ke sistem.",
            )
            db.session.commit()
            return redirect(url_for("auth.dashboard"))

        flash("Email atau kata sandi salah.", "danger")

    return render_template("auth/login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    catat_aktivitas(
        current_user,
        "autentikasi",
        "logout",
        f"{current_user.nama} ({current_user.email}) keluar dari sistem.",
    )
    db.session.commit()
    logout_user()
    flash("Anda telah keluar.", "success")
    return redirect(url_for("auth.login"))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("auth.dashboard"))

    selected_role = (
        request.form.get("role")
        or request.args.get("role")
        or "mahasiswa"
    ).strip().lower()

    if selected_role not in ("mahasiswa", "dosen", "admin"):
        selected_role = "mahasiswa"

    if request.method == "POST":
        role = request.form.get("role", "mahasiswa").strip().lower()
        nama = request.form.get("nama", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        konfirmasi = request.form.get("konfirmasi_password", "")

        nim = request.form.get("nim", "").strip()
        angkatan = request.form.get("angkatan", "").strip()
        nip = request.form.get("nip", "").strip()
        bidang_keahlian = request.form.get("bidang_keahlian", "").strip()

        errors = []

        if role not in ("mahasiswa", "dosen", "admin"):
            errors.append("Pilihan peran tidak valid.")
        if len(nama) < 3:
            errors.append("Nama minimal 3 karakter.")
        if not EMAIL_RE.match(email):
            errors.append("Format email tidak valid.")
        if len(password) < 6:
            errors.append("Kata sandi minimal 6 karakter.")
        if password != konfirmasi:
            errors.append("Konfirmasi kata sandi tidak cocok.")

        # Validasi spesifik per peran
        if role == "mahasiswa":
            if not re.fullmatch(r"[A-Za-z0-9]{3,30}", nim):
                errors.append("Format NIM tidak valid (huruf/angka, 3–30 karakter).")
            if not (angkatan.isdigit() and len(angkatan) == 4):
                errors.append("Angkatan harus 4 digit tahun (contoh: 2024).")
        elif role == "dosen":
            if not re.fullmatch(r"[A-Za-z0-9\s.-]{5,30}", nip):
                errors.append("Format NIP tidak valid (5–30 karakter).")

        # Cek keunikan di database jika belum ada error format
        if not errors:
            if User.query.filter_by(email=email).first():
                errors.append("Alamat email sudah terdaftar.")
            elif role == "mahasiswa" and Mahasiswa.query.filter_by(nim=nim).first():
                errors.append("NIM sudah terdaftar.")
            elif role == "dosen" and Dosen.query.filter_by(nip=nip).first():
                errors.append("NIP sudah terdaftar.")

        if errors:
            for pesan in errors:
                flash(pesan, "danger")
            selected_role = role
        else:
            user = User(
                nama=nama,
                email=email,
                role=role,
                status_akun="aktif",
            )
            user.set_password(password)
            db.session.add(user)
            db.session.flush()

            if role == "mahasiswa":
                db.session.add(
                    Mahasiswa(
                        id_user=user.id_user,
                        nim=nim,
                        angkatan=int(angkatan),
                    )
                )
            elif role == "dosen":
                db.session.add(
                    Dosen(
                        id_user=user.id_user,
                        nip=nip,
                        bidang_keahlian=bidang_keahlian or None,
                    )
                )
            elif role == "admin":
                db.session.add(Admin(id_user=user.id_user))

            catat_aktivitas(
                user,
                "autentikasi",
                "daftar",
                f"{nama} mendaftarkan akun {role.capitalize()} baru ({email}).",
            )
            db.session.commit()
            label_role = role.capitalize()
            flash(f"Pendaftaran akun {label_role} berhasil. Silakan masuk.", "success")
            return redirect(url_for("auth.login"))

    return render_template("auth/register.html", selected_role=selected_role)


@auth_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("auth/dashboard.html")


@auth_bp.route("/lupa-password", methods=["GET", "POST"])
def lupa_password():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = User.query.filter_by(email=email).first()

        if not user:
            # Tidak membocorkan apakah email terdaftar.
            flash("Jika email terdaftar, tautan reset akan dikirim.", "info")
            return redirect(url_for("auth.login"))

        token = generate_reset_token(user.email)
        reset_url = url_for("auth.reset_password", token=token, _external=True)

        terkirim, _detail = send_reset_email(user.email, reset_url)
        if terkirim:
            flash("Tautan reset telah dikirim ke email Anda.", "success")
        elif current_app.debug or current_app.testing:
            # Mode pengembangan: SMTP belum dikonfigurasi, tampilkan tautannya.
            flash(f"[Mode pengembangan] Buka tautan ini: {reset_url}", "info")
        else:
            flash("Pengiriman email tidak tersedia saat ini. Hubungi admin.", "danger")

        return redirect(url_for("auth.login"))

    return render_template("auth/forgot.html")


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    max_age = current_app.config.get("RESET_TOKEN_MAX_AGE_SECONDS", 3600)
    email = verify_reset_token(token, max_age)

    if not email:
        flash("Tautan reset tidak valid atau sudah kedaluwarsa.", "danger")
        return redirect(url_for("auth.lupa_password"))

    if request.method == "POST":
        password = request.form.get("password", "")
        konfirmasi = request.form.get("konfirmasi_password", "")

        if len(password) < 6:
            flash("Kata sandi minimal 6 karakter.", "danger")
        elif password != konfirmasi:
            flash("Konfirmasi kata sandi tidak cocok.", "danger")
        else:
            user = User.query.filter_by(email=email).first()
            if user:
                user.set_password(password)
                db.session.commit()
                flash("Kata sandi berhasil diubah. Silakan masuk.", "success")
                return redirect(url_for("auth.login"))
            flash("Akun tidak ditemukan.", "danger")

    return render_template("auth/reset.html", token=token)