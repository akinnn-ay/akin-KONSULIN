from sqlalchemy.dialects.mysql import BIGINT

from extensions import db


class AktivitasSistem(db.Model):
    """Catatan aktivitas pengguna & proses sistem (mendukung FR-16 / UC-14)."""

    __tablename__ = "aktivitas_sistem"

    id_aktivitas = db.Column(
        BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True
    )
    id_user = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey("users.id_user", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True
    )
    tipe_aktivitas = db.Column(
        db.Enum(
            "autentikasi",
            "kelola_mahasiswa",
            "kelola_dosen",
            "kelola_akun",
            "konsultasi",
            "sistem",
        ),
        nullable=False
    )
    aksi = db.Column(db.String(50), nullable=False)
    deskripsi = db.Column(db.Text, nullable=True)
    alamat_ip = db.Column(db.String(45), nullable=True)
    user_agent = db.Column(db.String(255), nullable=True)
    dibuat_pada = db.Column(
        db.TIMESTAMP,
        nullable=False,
        server_default=db.func.current_timestamp()
    )

    user = db.relationship("User", back_populates="aktivitas")

    def __repr__(self):
        return f"<AktivitasSistem {self.id_aktivitas} {self.tipe_aktivitas}/{self.aksi}>"
