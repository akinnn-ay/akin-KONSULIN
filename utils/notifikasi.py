"""Utilitas notifikasi in-app (FR-11)."""

from extensions import db
from models import Notifikasi


def kirim_notifikasi(id_user, judul, pesan, tautan=None, id_pengajuan=None):
    """Tambahkan notifikasi baru untuk pengguna ke sesi transaksi aktif.

    Tidak memanggil db.session.commit() agar menyatu dengan transaksi pemanggil.
    """
    if not id_user:
        return None
    notif = Notifikasi(
        id_user=id_user,
        id_pengajuan=id_pengajuan,
        judul=(judul or "")[:150],
        pesan=pesan or "",
        tautan=(tautan or None),
        sudah_dibaca=False,
    )
    db.session.add(notif)
    return notif


def hitung_belum_dibaca(user):
    """Hitung jumlah notifikasi belum dibaca milik pengguna aktif."""
    if not user or not getattr(user, "is_authenticated", False):
        return 0
    return Notifikasi.query.filter_by(
        id_user=user.id_user,
        sudah_dibaca=False,
    ).count()
