from sqlalchemy.dialects.mysql import BIGINT

from extensions import db


class Dosen(db.Model):
    __tablename__ = "dosen"

    id_user = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey("users.id_user", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True
    )
    nip = db.Column(db.String(30), unique=True, nullable=False)
    bidang_keahlian = db.Column(db.String(150), nullable=True)

    user = db.relationship("User", back_populates="dosen", uselist=False)
    mahasiswa_bimbingan = db.relationship(
        "Mahasiswa",
        back_populates="dosen_pa",
        foreign_keys="Mahasiswa.id_dosen_pa"
    )
    daftar_jadwal = db.relationship(
        "Jadwal",
        back_populates="dosen",
        cascade="all, delete-orphan",
        order_by="Jadwal.tanggal.desc(), Jadwal.jam_mulai.asc()",
        passive_deletes=True
    )

    def __repr__(self):
        return f"<Dosen {self.nip}>"