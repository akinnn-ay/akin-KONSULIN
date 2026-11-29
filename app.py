from datetime import datetime

import click

from flask import Flask, render_template
from sqlalchemy import text

from config import Config
from extensions import csrf, db, login_manager
from models import Admin, AktivitasSistem, Dosen, Jadwal, Mahasiswa, User
from routes import register_blueprints

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login_manager.init_app(app)
csrf.init_app(app)

register_blueprints(app)


@app.context_processor
def inject_template_helpers():
    return {"current_year": datetime.now().year}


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


if __name__ == "__main__":
    app.run(debug=True)