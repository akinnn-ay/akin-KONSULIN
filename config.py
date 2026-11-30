import os
from urllib.parse import quote_plus

from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(os.path.join(BASE_DIR, ".env"))


def _build_database_uri():
    """Bangun SQLALCHEMY_DATABASE_URI.

    Prioritas:
    1. DATABASE_URL (URI penuh, mis. untuk deployment/cloud)
    2. DB_ENGINE=mysql / mariadb -> koneksi MySQL via PyMySQL
    3. Default (DB_ENGINE=sqlite) -> database file lokal (data/konsulin.db)
    """
    explicit_url = os.getenv("DATABASE_URL", "").strip()
    if explicit_url:
        return explicit_url

    engine = os.getenv("DB_ENGINE", "sqlite").strip().lower()
    if engine in ("mysql", "mariadb"):
        db_host = os.getenv("DB_HOST", "127.0.0.1")
        db_port = os.getenv("DB_PORT", "3306")
        db_name = os.getenv("DB_NAME", "tubes_rpl")
        db_user = os.getenv("DB_USER", "root")
        db_password = quote_plus(os.getenv("DB_PASSWORD", ""))
        return f"mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

    sqlite_rel = os.getenv("SQLITE_PATH", os.path.join("data", "konsulin.db")).strip()
    sqlite_abs = (
        sqlite_rel
        if os.path.isabs(sqlite_rel)
        else os.path.join(BASE_DIR, sqlite_rel)
    )
    os.makedirs(os.path.dirname(sqlite_abs), exist_ok=True)
    return f"sqlite:///{sqlite_abs.replace(os.sep, '/')}"


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY") or "dev-kunci-ubah-lewat-.env"

    # --- Database (default: file SQLite data/konsulin.db; opsional: MySQL) ---
    DB_ENGINE = os.getenv("DB_ENGINE", "sqlite").strip().lower()
    DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT = os.getenv("DB_PORT", "3306")
    DB_NAME = os.getenv("DB_NAME", "tubes_rpl")
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = quote_plus(os.getenv("DB_PASSWORD", ""))

    SQLALCHEMY_DATABASE_URI = _build_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # --- Email (reset kata sandi) ---
    APP_URL = os.getenv("APP_URL", "http://127.0.0.1:5000")
    SMTP_HOST = os.getenv("SMTP_HOST")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
    SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "true").lower() in ("1", "true", "yes")
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_DEFAULT_SENDER")

    # --- Keamanan ---
    RESET_TOKEN_MAX_AGE_SECONDS = int(os.getenv("RESET_TOKEN_MAX_AGE_SECONDS", "3600"))
