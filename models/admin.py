from sqlalchemy.dialects.mysql import BIGINT

from extensions import db


class Admin(db.Model):
    __tablename__ = "admin"

    id_user = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey("users.id_user", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True
    )

    user = db.relationship("User", back_populates="admin", uselist=False)

    def __repr__(self):
        return f"<Admin {self.id_user}>"