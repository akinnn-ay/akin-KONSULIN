from extensions import db
from models.types import ID_TYPE


class Notifikasi(db.Model):
    """Notifikasi in-app untuk pengguna KonsulIn (FR-11)."""

    __tablename__ = "notifikasi"

    id_notifikasi = db.Column(
        ID_TYPE,
        primary_key=True,
        autoincrement=True,
    )
    id_user = db.Column(
        ID_TYPE,
        db.ForeignKey("users.id_user", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
    )
    id_pengajuan = db.Column(
        ID_TYPE,
        db.ForeignKey(
            "pengajuan_konsultasi.id_pengajuan",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=True,
    )
    judul = db.Column(db.String(150), nullable=False)
    pesan = db.Column(db.Text, nullable=False)
    tautan = db.Column(db.String(255), nullable=True)
    sudah_dibaca = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
        server_default=db.text("0"),
    )
    dibuat_pada = db.Column(
        db.TIMESTAMP,
        nullable=False,
        server_default=db.func.current_timestamp(),
    )
    dibaca_pada = db.Column(db.TIMESTAMP, nullable=True)

    user = db.relationship("User", back_populates="notifikasi")
    pengajuan = db.relationship("PengajuanKonsultasi", back_populates="notifikasi")

    __table_args__ = (
        db.Index("idx_notifikasi_user_dibaca", "id_user", "sudah_dibaca"),
    )

    def __repr__(self):
        return f"<Notifikasi {self.id_notifikasi} user={self.id_user} dibaca={self.sudah_dibaca}>"
