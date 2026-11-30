from extensions import db
from models.types import ID_TYPE


class Admin(db.Model):
    __tablename__ = "admin"

    id_user = db.Column(
        ID_TYPE,
        db.ForeignKey("users.id_user", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True
    )

    user = db.relationship("User", back_populates="admin", uselist=False)

    def __repr__(self):
        return f"<Admin {self.id_user}>"