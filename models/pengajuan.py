from extensions import db
from models.types import ID_TYPE

# Enam status pengajuan konsultasi (selaras dengan DESIGN.md 2.2 & AUDIT doc)
STATUS_PENGAJUAN = (
    "menunggu",
    "diterima",
    "ditolak",
    "menunggu_konfirmasi_alternatif",
    "selesai",
    "dibatalkan",
)


class PengajuanKonsultasi(db.Model):
    """Pengajuan konsultasi mahasiswa ke slot jadwal dosen (Modul 3).

    Mendukung FR-07 (UC-04), FR-08 (UC-07), FR-09 (UC-08), FR-10 (UC-09):
    mahasiswa mengajukan dengan memilih slot jadwal + topik, lalu dosen merespons
    dengan menerima, menolak, atau mengusulkan jadwal alternatif.
    """

    __tablename__ = "pengajuan_konsultasi"

    id_pengajuan = db.Column(
        ID_TYPE,
        primary_key=True,
        autoincrement=True
    )
    id_mahasiswa = db.Column(
        ID_TYPE,
        db.ForeignKey("mahasiswa.id_user", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
    )
    id_jadwal = db.Column(
        ID_TYPE,
        db.ForeignKey("jadwal.id_jadwal", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
    )
    topik = db.Column(db.String(200), nullable=False)
    keterangan = db.Column(db.Text, nullable=True)
    status_pengajuan = db.Column(
        db.Enum(*STATUS_PENGAJUAN),
        nullable=False,
        server_default="menunggu",
    )
    jadwal_alternatif = db.Column(db.Text, nullable=True)
    catatan_dosen = db.Column(db.Text, nullable=True)
    dibuat_pada = db.Column(
        db.TIMESTAMP,
        nullable=False,
        server_default=db.func.current_timestamp()
    )
    direspons_pada = db.Column(db.TIMESTAMP, nullable=True)

    mahasiswa = db.relationship("Mahasiswa", back_populates="pengajuan")
    jadwal = db.relationship("Jadwal", back_populates="pengajuan")
    riwayat = db.relationship(
        "RiwayatKonsultasi",
        back_populates="pengajuan",
        uselist=False,
        passive_deletes=True,
    )
    notifikasi = db.relationship(
        "Notifikasi",
        back_populates="pengajuan",
        lazy="dynamic",
        passive_deletes=True,
    )

    __table_args__ = (
        db.Index("idx_pengajuan_mahasiswa", "id_mahasiswa"),
        db.Index("idx_pengajuan_jadwal", "id_jadwal"),
    )

    @property
    def dosen(self):
        """Dosen pemilik slot jadwal dari pengajuan ini."""
        return self.jadwal.dosen if self.jadwal else None

    @property
    def status_label(self):
        """Label status bahasa Indonesia untuk tampilan."""
        return {
            "menunggu": "Menunggu",
            "diterima": "Diterima",
            "ditolak": "Ditolak",
            "menunggu_konfirmasi_alternatif": "Jadwal Alternatif",
            "selesai": "Selesai",
            "dibatalkan": "Dibatalkan",
        }.get(self.status_pengajuan, self.status_pengajuan)

    @property
    def status_css(self):
        """Kelas CSS indikator status (badge monokrom)."""
        return {
            "menunggu_konfirmasi_alternatif": "alternatif",
        }.get(self.status_pengajuan, self.status_pengajuan)

    def __repr__(self):
        return f"<PengajuanKonsultasi {self.id_pengajuan} {self.status_pengajuan}>"