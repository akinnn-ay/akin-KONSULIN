from datetime import datetime

import click

from flask import Flask, render_template
from flask_login import current_user
from sqlalchemy import text

from config import Config
from extensions import csrf, db, login_manager
from models import (
    Admin,
    AktivitasSistem,
    Dosen,
    Jadwal,
    Mahasiswa,
    Notifikasi,
    PengajuanKonsultasi,
    RiwayatKonsultasi,
    User,
)
from routes import register_blueprints
from utils.notifikasi import hitung_belum_dibaca

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login_manager.init_app(app)
csrf.init_app(app)

register_blueprints(app)


@app.context_processor
def inject_template_helpers():
    return {
        "current_year": datetime.now().year,
        "today": datetime.now().date(),
        "unread_notifikasi_count": hitung_belum_dibaca(current_user),
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/cek-database")
def cek_database():
    try:
        with db.engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return "Koneksi database KonsulIn berhasil!"
    except Exception as error:
        return f"Koneksi database gagal: {error}", 500


@app.cli.command("create-admin")
@click.option("--nama", prompt="Nama admin", help="Nama lengkap admin")
@click.option("--email", prompt="Email admin", help="Email untuk login")
@click.option(
    "--password",
    prompt="Kata sandi admin",
    hide_input=True,
    confirmation_prompt=True,
)
def create_admin(nama, email, password):
    """Buat akun admin pertama (FR-03)."""
    email = email.strip().lower()

    if User.query.filter_by(email=email).first():
        print(f"Admin dengan email '{email}' sudah ada.")
        return

    user = User(
        nama=nama.strip(),
        email=email,
        role="admin",
        status_akun="aktif",
    )
    user.set_password(password)
    db.session.add(user)
    db.session.flush()
    db.session.add(Admin(id_user=user.id_user))
    db.session.commit()
    print(f"Admin dibuat: {email}")


@app.cli.command("import-jadwal")
@click.option("--file", "csv_file", default=None, help="Path ke file CSV jadwal")
def cli_import_jadwal(csv_file):
    """Impor jadwal dosen dari file CSV ke database (Modul 2)."""
    from utils.jadwal_importer import impor_jadwal_csv

    try:
        hasil = impor_jadwal_csv(csv_file)
        print("Impor Jadwal Berhasil:")
        print(f"  Total baris CSV      : {hasil['total_baris']}")
        print(f"  Dosen baru didaftarkan: {hasil['dosen_dibuat']}")
        print(f"  Slot jadwal ditambahkan: {hasil['jadwal_ditambah']}")
        print(f"  Slot jadwal dilewati (duplikat): {hasil['jadwal_dilewati']}")
    except Exception as e:
        print(f"Gagal mengimpor jadwal: {e}")


def _seed_akun_demo():
    """Buat 1 akun demo per peran (admin, dosen, mahasiswa) secara idempoten."""
    dibuat = []

    # 1. Admin demo
    admin_u = User.query.filter_by(email="admin@konsulin.com").first()
    if not admin_u:
        admin_u = User(
            nama="Administrator KonsulIn",
            email="admin@konsulin.com",
            role="admin",
            status_akun="aktif",
        )
        admin_u.set_password("admin123")
        db.session.add(admin_u)
        db.session.flush()
        db.session.add(Admin(id_user=admin_u.id_user))
        dibuat.append("admin@konsulin.com")

    # 2. Dosen demo utama (Dr. Ilham Julian Efendi)
    dosen_u = User.query.filter_by(email="dosen@konsulin.com").first()
    if not dosen_u:
        dosen_u = User(
            nama="Dr. Ilham Julian Efendi, S.T., M.T.",
            email="dosen@konsulin.com",
            role="dosen",
            status_akun="aktif",
        )
        dosen_u.set_password("dosen123")
        db.session.add(dosen_u)
        db.session.flush()
        db.session.add(
            Dosen(
                id_user=dosen_u.id_user,
                nip="198507152010121001",
                bidang_keahlian="Rekayasa Perangkat Lunak",
            )
        )
        dibuat.append("dosen@konsulin.com")

    # 3. Mahasiswa demo utama
    mhs_u = User.query.filter_by(email="mahasiswa@konsulin.com").first()
    if not mhs_u:
        mhs_u = User(
            nama="Muh Fikri Ar Rayyan",
            email="mahasiswa@konsulin.com",
            role="mahasiswa",
            status_akun="aktif",
        )
        mhs_u.set_password("mahasiswa123")
        db.session.add(mhs_u)
        db.session.flush()
        db.session.add(
            Mahasiswa(
                id_user=mhs_u.id_user,
                nim="F1G121001",
                angkatan=2023,
                id_dosen_pa=dosen_u.id_user,
            )
        )
        dibuat.append("mahasiswa@konsulin.com")

    db.session.commit()
    return dibuat


def _seed_slot_demo(email_dosen=None):
    """Tambahkan slot jadwal demo bulan Desember 2026 secara idempoten."""
    from datetime import date as _date
    from datetime import time as _time

    if email_dosen:
        dosen_list = [
            Dosen.query.join(User).filter(User.email == email_dosen).first()
        ]
        dosen_list = [d for d in dosen_list if d]
    else:
        dosen_list = Dosen.query.join(Dosen.user).order_by(User.nama).all()

    template_slot = [
        (_date(2026, 12, 3), _time(9, 0), _time(10, 30),
         "Gedung A Lt. 3 - Lab. Basis Data",
         "Konsultasi skripsi & tugas besar"),
        (_date(2026, 12, 8), _time(13, 0), _time(15, 0),
         "Ruang Dosen FMIPA lt. 2",
         "Bimbingan proposal penelitian"),
        (_date(2026, 12, 15), _time(10, 0), _time(11, 30),
         "Online via Zoom",
         "Konsultasi jarak jauh - tautan dikirim via email"),
        (_date(2026, 12, 18), _time(15, 30), _time(17, 30),
         "Gedung B Lt. 1 - F1.1.03",
         "Diskusi hasil revisi naskah"),
    ]

    ditambah = 0
    for d in dosen_list:
        for tgl, jam_m, jam_s, lokasi, catatan in template_slot:
            ada = Jadwal.query.filter_by(
                id_dosen=d.id_user, tanggal=tgl, jam_mulai=jam_m, jam_selesai=jam_s
            ).first()
            if ada:
                continue
            db.session.add(Jadwal(
                id_dosen=d.id_user,
                tanggal=tgl,
                jam_mulai=jam_m,
                jam_selesai=jam_s,
                lokasi=lokasi,
                status_jadwal="tersedia",
                catatan=catatan,
            ))
            ditambah += 1

    db.session.commit()
    return ditambah, len(dosen_list)


@app.cli.command("seed-konsultasi")
@click.option("--dosen", "email_dosen", default=None, help="Email dosen tertentu (kosong = semua dosen CSV)")
def cli_seed_konsultasi(email_dosen):
    """Seed slot jadwal demo bulan berikutnya agar Modul 3 dapat diuji (idempoten)."""
    ditambah, total_dosen = _seed_slot_demo(email_dosen)
    print(f"Seed konsultasi selesai: {ditambah} slot baru (dari {total_dosen} dosen).")


@app.cli.command("init-db")
def cli_init_db():
    """Inisialisasi penuh database lokal: buat semua tabel, akun demo, & slot jadwal."""
    from utils.jadwal_importer import impor_jadwal_csv

    db.create_all()
    print("[1/4] Semua tabel database siap.")

    akun_baru = _seed_akun_demo()
    if akun_baru:
        print(f"[2/4] Akun demo dibuat: {', '.join(akun_baru)}")
    else:
        print("[2/4] Akun demo sudah tersedia (dilewati).")

    hasil_csv = impor_jadwal_csv()
    print(
        f"[3/4] Impor CSV selesai: {hasil_csv['dosen_dibuat']} dosen baru, "
        f"{hasil_csv['jadwal_ditambah']} slot ditambahkan "
        f"({hasil_csv['jadwal_dilewati']} duplikat dilewati)."
    )

    ditambah, total_dosen = _seed_slot_demo()
    print(f"[4/4] Seed slot demo selesai: {ditambah} slot baru (dari {total_dosen} dosen).")
    print("\nDatabase KonsulIn siap digunakan!")


if __name__ == "__main__":
    app.run(debug=True)