from extensions import db
from models.types import ID_TYPE


class RiwayatKonsultasi(db.Model):
    """Catatan hasil dan dokumentasi sesi konsultasi selesai (FR-13 / UC-10)."""

    __tablename__ = "riwayat_konsultasi"

    id_riwayat = db.Column(
        ID_TYPE,
        primary_key=True,
        autoincrement=True,
    )
    id_pengajuan = db.Column(
        ID_TYPE,
        db.ForeignKey(
            "pengajuan_konsultasi.id_pengajuan",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        unique=True,
        nullable=False,
    )
    catatan_hasil = db.Column(db.Text, nullable=True)
    tindak_lanjut = db.Column(db.Text, nullable=True)
    waktu_selesai = db.Column(
        db.TIMESTAMP,
        nullable=False,
        server_default=db.func.current_timestamp(),
    )
    diperbarui_pada = db.Column(
        db.TIMESTAMP,
        nullable=False,
        server_default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp(),
    )

    pengajuan = db.relationship("PengajuanKonsultasi", back_populates="riwayat")

    def __repr__(self):
        return f"<RiwayatKonsultasi {self.id_riwayat} pengajuan={self.id_pengajuan}>"
