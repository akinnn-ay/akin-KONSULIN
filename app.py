from datetime import datetime

import click

from flask import Flask, render_template
from sqlalchemy import text

from config import Config
from extensions import csrf, db, login_manager
from models import (
    Admin,
    AktivitasSistem,
    Dosen,
    Jadwal,
    Mahasiswa,
    PengajuanKonsultasi,
    User,
)
from routes import register_blueprints

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login_manager.init_app(app)
csrf.init_app(app)

register_blueprints(app)


@app.context_processor
def inject_template_helpers():
    return {"current_year": datetime.now().year, "today": datetime.now().date()}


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


@app.cli.command("seed-konsultasi")
@click.option("--dosen", "email_dosen", default=None, help="Email dosen tertentu (kosong = semua dosen CSV)")
def cli_seed_konsultasi(email_dosen):
    """Seed slot jadwal demo bulan berikutnya agar Modul 3 dapat diuji (idempoten)."""
    from datetime import datetime as _dt
    from datetime import time as _time

    from models import Dosen

    if email_dosen:
        dosen_list = [
            Dosen.query.join(User).filter(User.email == email_dosen).first()
        ]
        dosen_list = [d for d in dosen_list if d]
    else:
        dosen_list = Dosen.query.join(Dosen.user).order_by(User.nama).all()

    # 8 slot demo pada Desember 2026: (tanggal, jam_mulai, jam_selesai, lokasi, catatan)
    template_slot = [
        (_dt(2026, 12, 3).date(), _time(9, 0), _time(10, 30),
         "Gedung A Lt. 3 - Lab. Basis Data",
         "Konsultasi skripsi & tugas besar"),
        (_dt(2026, 12, 8).date(), _time(13, 0), _time(15, 0),
         "Ruang Dosen FMIPA lt. 2",
         "Bimbingan proposal penelitian"),
        (_dt(2026, 12, 15).date(), _time(10, 0), _time(11, 30),
         "Online via Zoom",
         "Konsultasi jarak jauh - tautan dikirim via email"),
        (_dt(2026, 12, 18).date(), _time(15, 30), _time(17, 30),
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
    print(f"Seed konsultasi selesai: {ditambah} slot baru (dari {len(dosen_list)} dosen).")


if __name__ == "__main__":
    app.run(debug=True)