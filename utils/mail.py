import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from itsdangerous import URLSafeTimedSerializer
from flask import current_app

SALT_RESET = "konsulin-reset-password"


def generate_reset_token(email):
    serializer = URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"], salt=SALT_RESET
    )
    return serializer.dumps(email)


def verify_reset_token(token, max_age_seconds):
    serializer = URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"], salt=SALT_RESET
    )
    try:
        return serializer.loads(token, max_age=max_age_seconds)
    except Exception:
        return None


def send_reset_email(to_email, reset_url):
    """Kirim email berisi tautan reset kata sandi.

    Mengembalikan (True, detail sukses) bila terkirim, atau
    (False, alasan) bila SMTP belum dikonfigurasi.
    """
    host = current_app.config.get("SMTP_HOST")
    if not host:
        return False, "SMTP belum dikonfigurasi."

    port = current_app.config.get("SMTP_PORT", 587)
    username = current_app.config.get("SMTP_USERNAME") or ""
    password = current_app.config.get("SMTP_PASSWORD") or ""
    use_tls = current_app.config.get("SMTP_USE_TLS", True)
    sender = current_app.config.get("MAIL_DEFAULT_SENDER") or username

    max_age = current_app.config.get("RESET_TOKEN_MAX_AGE_SECONDS", 3600)
    jam = max_age // 3600

    message = MIMEMultipart("alternative")
    message["Subject"] = "Reset Kata Sandi Akun KonsulIn"
    message["From"] = sender
    message["To"] = to_email

    teks = (
        "Halo,\n\n"
        "Kami menerima permintaan untuk mereset kata sandi akun KonsulIn Anda.\n\n"
        "Buka tautan berikut untuk membuat kata sandi baru "
        f"(berlaku {jam} jam):\n\n{reset_url}\n\n"
        "Jika Anda tidak meminta reset ini, abaikan email ini.\n"
        "— KonsulIn"
    )

    message.attach(MIMEText(teks, "plain", "utf-8"))

    try:
        server = smtplib.SMTP(host, port, timeout=15)
        if use_tls:
            server.starttls()
        if username:
            server.login(username, password)
        server.sendmail(sender, [to_email], message.as_string())
        server.quit()
        return True, "Email terkirim."
    except Exception as error:
        return False, f"Gagal mengirim email: {error}"