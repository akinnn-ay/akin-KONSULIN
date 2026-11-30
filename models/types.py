"""Tipe kolom lintas-dialect agar model kompatibel penuh di SQLite dan MySQL/MariaDB."""

from sqlalchemy.dialects.mysql import BIGINT, YEAR

from extensions import db

ID_TYPE = (
    db.BigInteger()
    .with_variant(BIGINT(unsigned=True), "mysql")
    .with_variant(BIGINT(unsigned=True), "mariadb")
    .with_variant(db.Integer(), "sqlite")
)

YEAR_TYPE = (
    db.Integer()
    .with_variant(YEAR, "mysql")
    .with_variant(YEAR, "mariadb")
)
