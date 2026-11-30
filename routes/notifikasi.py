"""Modul 4 (FR-11): Sistem Notifikasi In-App."""

from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from extensions import db
from models import Notifikasi

notifikasi_bp = Blueprint("notifikasi", __name__, url_prefix="/notifikasi")


def _page_dari_request():
    try:
        return max(1, int(request.args.get("hal", "1")))
    except (TypeError, ValueError):
        return 1


def _tautan_aman(tautan):
    """Pastikan tautan tujuan adalah path lokal aplikasi (cegah open redirect)."""
    if tautan and isinstance(tautan, str) and tautan.startswith("/") and not tautan.startswith("//"):
        return tautan
    return None


@notifikasi_bp.route("")
@notifikasi_bp.route("/")
@login_required
def index():
    """Daftar notifikasi milik pengguna yang sedang login (FR-11)."""
    saring = request.args.get("saring", "semua").strip().lower()
    if saring not in ("semua", "belum"):
        saring = "semua"

    base_q = Notifikasi.query.filter_by(id_user=current_user.id_user)
    total_semua = base_q.count()
    total_belum = base_q.filter_by(sudah_dibaca=False).count()

    query = base_q
    if saring == "belum":
        query = query.filter_by(sudah_dibaca=False)

    data = query.order_by(
        Notifikasi.sudah_dibaca.asc(),
        Notifikasi.dibuat_pada.desc(),
        Notifikasi.id_notifikasi.desc(),
    ).paginate(page=_page_dari_request(), per_page=12, error_out=False)

    return render_template(
        "notifikasi/index.html",
        data=data,
        saring=saring,
        total_semua=total_semua,
        total_belum=total_belum,
    )


@notifikasi_bp.route("/<int:id_notifikasi>/buka")
@login_required
def buka(id_notifikasi):
    """Tandai notifikasi dibaca lalu arahkan ke halaman terkait."""
    notif = db.session.get(Notifikasi, id_notifikasi)
    if not notif or notif.id_user != current_user.id_user:
        flash("Notifikasi tidak ditemukan.", "danger")
        return redirect(url_for("notifikasi.index"))

    if not notif.sudah_dibaca:
        notif.sudah_dibaca = True
        notif.dibaca_pada = datetime.now()
        db.session.commit()

    tujuan = _tautan_aman(notif.tautan)
    if tujuan:
        return redirect(tujuan)
    return redirect(url_for("notifikasi.index"))


@notifikasi_bp.route("/<int:id_notifikasi>/baca", methods=["POST"])
@login_required
def tandai_dibaca(id_notifikasi):
    """Tandai satu notifikasi sebagai sudah dibaca."""
    notif = db.session.get(Notifikasi, id_notifikasi)
    if not notif or notif.id_user != current_user.id_user:
        flash("Notifikasi tidak ditemukan.", "danger")
        return redirect(url_for("notifikasi.index"))

    if not notif.sudah_dibaca:
        notif.sudah_dibaca = True
        notif.dibaca_pada = datetime.now()
        db.session.commit()

    return redirect(url_for("notifikasi.index", saring=request.form.get("saring", "semua")))


@notifikasi_bp.route("/baca-semua", methods=["POST"])
@login_required
def baca_semua():
    """Tandai seluruh notifikasi belum dibaca milik pengguna sebagai sudah dibaca."""
    sekarang = datetime.now()
    diperbarui = (
        Notifikasi.query.filter_by(id_user=current_user.id_user, sudah_dibaca=False)
        .update({"sudah_dibaca": True, "dibaca_pada": sekarang}, synchronize_session=False)
    )
    db.session.commit()
    if diperbarui:
        flash(f"{diperbarui} notifikasi ditandai sudah dibaca.", "success")
    else:
        flash("Semua notifikasi sudah dibaca.", "info")
    return redirect(url_for("notifikasi.index"))
