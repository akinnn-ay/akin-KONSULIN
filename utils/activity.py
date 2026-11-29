"""Pencatatan aktivitas sistem (FR-16 / UC-14).

Fungsi `catat_aktivitas` menambahkan satu baris ke tabel `aktivitas_sistem`.
Pemanggil bertanggung jawab untuk melakukan `db.session.commit()` agar transaksi
yang sedang berjalan tetap atomik dengan pencatatan log.
"""

from flask import request

from extensions import db
from models.aktivitas import AktivitasSistem

TIPE_VALID = {
    "autentikasi",
    "kelola_mahasiswa",
    "kelola_dosen",
    "kelola_akun",
    "konsultasi",
    "sistem",
}


def catat_aktivitas(
    user,
    tipe_aktivitas: str,
    aksi: str,
    deskripsi: str,
):
    """Tambahkan catatan aktivitas ke sesi database (belum di-commit)."""
    if tipe_aktivitas not in TIPE_VALID:
        tipe_aktivitas = "sistem"

    alamat_ip = None
    user_agent = None
    try:
        alamat_ip = request.headers.get("X-Forwarded-For") or request.remote_addr
        if alamat_ip and "," in alamat_ip:
            alamat_ip = alamat_ip.split(",")[0].strip()
        user_agent = request.headers.get("User-Agent", "")[:255] or None
    except RuntimeError:
        # Di luar konteks request (mis. perintah CLI) — IP/UA dibiarkan None.
        pass

    id_user = getattr(user, "id_user", None) if user is not None else None

    db.session.add(
        AktivitasSistem(
            id_user=id_user,
            tipe_aktivitas=tipe_aktivitas,
            aksi=aksi,
            deskripsi=deskripsi,
            alamat_ip=alamat_ip,
            user_agent=user_agent,
        )
    )
