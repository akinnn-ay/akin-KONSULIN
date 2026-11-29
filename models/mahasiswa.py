from sqlalchemy.dialects.mysql import BIGINT, YEAR

from extensions import db


class Mahasiswa(db.Model):
    __tablename__ = "mahasiswa"

    id_user = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey("users.id_user", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True
    )
    nim = db.Column(db.String(30), unique=True, nullable=False)
    angkatan = db.Column(YEAR, nullable=False)
    id_dosen_pa = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey("dosen.id_user", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=True
    )

    user = db.relationship("User", back_populates="mahasiswa")
    dosen_pa = db.relationship(
        "Dosen",
        back_populates="mahasiswa_bimbingan",
        foreign_keys=[id_dosen_pa]
    )
    pengajuan = db.relationship(
        "PengajuanKonsultasi",
        back_populates="mahasiswa",
        lazy="dynamic",
        passive_deletes=True,
    )

    def __repr__(self):
        return f"<Mahasiswa {self.nim}>"