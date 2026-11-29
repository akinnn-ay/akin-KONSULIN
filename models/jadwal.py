from sqlalchemy.dialects.mysql import BIGINT

from extensions import db


class Jadwal(db.Model):
    """Model data slot jadwal konsultasi dosen (FR-05 / UC-03 & FR-06 / UC-06)."""

    __tablename__ = "jadwal"

    id_jadwal = db.Column(
        BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True
    )
    id_dosen = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey("dosen.id_user", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False
    )
    tanggal = db.Column(db.Date, nullable=False)
    jam_mulai = db.Column(db.Time, nullable=False)
    jam_selesai = db.Column(db.Time, nullable=False)
    lokasi = db.Column(db.String(150), nullable=False)
    status_jadwal = db.Column(
        db.Enum("tersedia", "terisi", "nonaktif"),
        nullable=False,
        server_default="tersedia"
    )
    catatan = db.Column(db.Text, nullable=True)
    dibuat_pada = db.Column(
        db.TIMESTAMP,
        nullable=False,
        server_default=db.func.current_timestamp()
    )

    dosen = db.relationship("Dosen", back_populates="daftar_jadwal")
    pengajuan = db.relationship(
        "PengajuanKonsultasi",
        back_populates="jadwal",
        lazy="dynamic",
        passive_deletes=True,
    )

    __table_args__ = (
        db.Index("idx_jadwal_dosen_tanggal", "id_dosen", "tanggal"),
        db.UniqueConstraint("id_dosen", "tanggal", "jam_mulai", "jam_selesai", name="uq_slot_dosen"),
    )

    @property
    def jam_format(self):
        """Format jam konsisten, contoh: 09:00 - 10:30 WITA."""
        mulai = self.jam_mulai.strftime("%H:%M") if hasattr(self.jam_mulai, "strftime") else str(self.jam_mulai)[:5]
        selesai = self.jam_selesai.strftime("%H:%M") if hasattr(self.jam_selesai, "strftime") else str(self.jam_selesai)[:5]
        return f"{mulai} – {selesai}"

    @property
    def tanggal_format(self):
        """Format tanggal bahasa Indonesia."""
        if not self.tanggal:
            return ""
        bulan_nama = [
            "", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
            "Juli", "Agustus", "September", "Oktober", "November", "Desember"
        ]
        hari_nama = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
        hari = hari_nama[self.tanggal.weekday()]
        return f"{hari}, {self.tanggal.day} {bulan_nama[self.tanggal.month]} {self.tanggal.year}"

    def __repr__(self):
        return f"<Jadwal {self.id_jadwal} Dosen:{self.id_dosen} {self.tanggal} {self.jam_mulai}-{self.jam_selesai}>"
