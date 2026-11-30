from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db, login_manager
from models.types import ID_TYPE


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id_user = db.Column(
        ID_TYPE,
        primary_key=True,
        autoincrement=True
    )
    nama = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(
        db.Enum("mahasiswa", "dosen", "admin"),
        nullable=False
    )
    status_akun = db.Column(
        db.Enum("aktif", "nonaktif"),
        nullable=False,
        server_default="aktif"
    )
    dibuat_pada = db.Column(
        db.TIMESTAMP,
        nullable=False,
        server_default=db.func.current_timestamp()
    )
    diperbarui_pada = db.Column(
        db.TIMESTAMP,
        nullable=False,
        server_default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp()
    )

    mahasiswa = db.relationship(
        "Mahasiswa",
        back_populates="user",
        uselist=False,
        passive_deletes=True,
    )
    dosen = db.relationship(
        "Dosen",
        back_populates="user",
        uselist=False,
        passive_deletes=True,
    )
    admin = db.relationship(
        "Admin",
        back_populates="user",
        uselist=False,
        passive_deletes=True,
    )
    aktivitas = db.relationship(
        "AktivitasSistem",
        back_populates="user",
        lazy="dynamic",
        passive_deletes=True,
    )
    notifikasi = db.relationship(
        "Notifikasi",
        back_populates="user",
        lazy="dynamic",
        passive_deletes=True,
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_id(self):
        return str(self.id_user)

    @property
    def is_active(self):
        return self.status_akun == "aktif"

    def __repr__(self):
        return f"<User {self.id_user} {self.email} ({self.role})>"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))