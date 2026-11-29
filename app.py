from datetime import datetime

import click

from flask import Flask, render_template
from sqlalchemy import text

from config import Config
from extensions import csrf, db, login_manager
from models import Admin, AktivitasSistem, Dosen, Mahasiswa, User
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


if __name__ == "__main__":
    app.run(debug=True)