"""Uji otomatis Modul 4 (FR-11) — Sistem Notifikasi In-App.

Menjalankan:
  venv/bin/python tests/test_modul4_notifikasi.py
"""

import os
import sys
import tempfile

# Gunakan SQLite sementara agar data/konsulin.db tetap bersih
if os.getenv("DB_ENGINE", "").strip().lower() not in ("mysql", "mariadb"):
    _tmp_dir = tempfile.mkdtemp(prefix="konsulin_fr11_")
    os.environ["DB_ENGINE"] = "sqlite"
    os.environ["SQLITE_PATH"] = os.path.join(_tmp_dir, "test_notifikasi.db")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import _seed_akun_demo, _seed_slot_demo, app, db  # noqa: E402
from models import (  # noqa: E402
    Jadwal,
    Mahasiswa,
    Notifikasi,
    PengajuanKonsultasi,
    User,
)

app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
c = app.test_client()

LULUS = 0


def test(name, condition):
    global LULUS
    print(("PASS" if condition else "FAIL"), name)
    assert condition, f"Gagal pada tes: {name}"
    LULUS += 1


def login(email, pw):
    return c.post("/login", data={"email": email, "password": pw}, follow_redirects=True)


def siapkan_data():
    with app.app_context():
        db.create_all()
        _seed_akun_demo()
        _seed_slot_demo()

        dosen = User.query.filter_by(email="dosen@konsulin.com").first()
        mhs1 = User.query.filter_by(email="mahasiswa@konsulin.com").first()

        mhs2 = User.query.filter_by(email="mhs2.notif@konsulin.com").first()
        if not mhs2:
            mhs2 = User(
                nama="Andi Pratama",
                email="mhs2.notif@konsulin.com",
                role="mahasiswa",
                status_akun="aktif",
            )
            mhs2.set_password("mahasiswa123")
            db.session.add(mhs2)
            db.session.flush()
            db.session.add(
                Mahasiswa(
                    id_user=mhs2.id_user,
                    nim="F1G123088",
                    angkatan=2023,
                    id_dosen_pa=dosen.id_user,
                )
            )
            db.session.commit()

        slots = (
            Jadwal.query.filter_by(id_dosen=dosen.id_user)
            .order_by(Jadwal.tanggal.asc())
            .all()
        )
        assert len(slots) >= 4
        return {
            "dosen_id": dosen.id_user,
            "mhs1_id": mhs1.id_user,
            "mhs2_id": mhs2.id_user,
            "slot1": slots[0].id_jadwal,
            "slot2": slots[1].id_jadwal,
            "slot3": slots[2].id_jadwal,
            "slot4": slots[3].id_jadwal,
        }


K = siapkan_data()

# ============================================================
# 1. Kontrol Akses & Keadaan Kosong
# ============================================================
r = c.get("/notifikasi", follow_redirects=True)
test("Tamu diarahkan ke login untuk /notifikasi", b"Silakan masuk" in r.data)

login("dosen@konsulin.com", "dosen123")
r = c.get("/notifikasi")
test("GET /notifikasi 200 saat kosong", r.status_code == 200)
test("Empty state notifikasi tampil", b"Belum ada notifikasi" in r.data)
c.get("/logout")

# ============================================================
# 2. Mahasiswa mengajukan -> Dosen terima notifikasi
# ============================================================
login("mahasiswa@konsulin.com", "mahasiswa123")
c.post(f"/konsultasi/ajukan/{K['slot1']}", data={"topik": "Review Proposal Bab 1"})
c.post(f"/konsultasi/ajukan/{K['slot2']}", data={"topik": "Diskusi Basis Data"})
c.post(f"/konsultasi/ajukan/{K['slot3']}", data={"topik": "Konsultasi Alternatif"})
c.post(f"/konsultasi/ajukan/{K['slot4']}", data={"topik": "Batal Konsultasi"})
c.get("/logout")

# Mahasiswa ke-2 juga mengajukan slot1 (pesaing)
login("mhs2.notif@konsulin.com", "mahasiswa123")
c.post(f"/konsultasi/ajukan/{K['slot1']}", data={"topik": "Pesaing Slot 1"})
c.get("/logout")

with app.app_context():
    p1 = PengajuanKonsultasi.query.filter_by(topik="Review Proposal Bab 1").first()
    p2 = PengajuanKonsultasi.query.filter_by(topik="Diskusi Basis Data").first()
    p3 = PengajuanKonsultasi.query.filter_by(topik="Konsultasi Alternatif").first()
    p4 = PengajuanKonsultasi.query.filter_by(topik="Batal Konsultasi").first()
    id1, id2, id3, id4 = p1.id_pengajuan, p2.id_pengajuan, p3.id_pengajuan, p4.id_pengajuan

    notif_dosen = Notifikasi.query.filter_by(id_user=K["dosen_id"], sudah_dibaca=False).all()
    test("5 pengajuan baru memicu 5 notifikasi belum dibaca utk dosen", len(notif_dosen) == 5)
    nid_dosen_pertama = notif_dosen[0].id_notifikasi

# Cek tampilan navbar badge & dashboard banner di sisi dosen
login("dosen@konsulin.com", "dosen123")
r = c.get("/dashboard")
test("Dashboard dosen tampilkan banner 5 notifikasi baru", b"5 notifikasi baru" in r.data)

r = c.get("/notifikasi?saring=belum")
test("GET /notifikasi?saring=belum 200", r.status_code == 200)
test("Daftar notifikasi dosen memuat judul Pengajuan konsultasi baru", b"Pengajuan konsultasi baru" in r.data)

# Klik Buka pada 1 notifikasi -> otomatis tandai dibaca & redirect ke tautan
r = c.get(f"/notifikasi/{nid_dosen_pertama}/buka", follow_redirects=False)
test("GET /notifikasi/<id>/buka mengarahkan (302) ke halaman terkait", r.status_code == 302 and "/konsultasi/masuk/" in r.location)
with app.app_context():
    n_cek = db.session.get(Notifikasi, nid_dosen_pertama)
    test("Notifikasi otomatis berstatus sudah_dibaca setelah dibuka", n_cek.sudah_dibaca is True and n_cek.dibaca_pada is not None)

# Tandai semua dibaca
r = c.post("/notifikasi/baca-semua", follow_redirects=True)
test("POST /notifikasi/baca-semua berhasil", b"4 notifikasi ditandai sudah dibaca" in r.data)
with app.app_context():
    sisa = Notifikasi.query.filter_by(id_user=K["dosen_id"], sudah_dibaca=False).count()
    test("Sisa belum dibaca dosen = 0 setelah baca-semua", sisa == 0)

# ============================================================
# 3. Aksi Dosen (terima + pesaing, tolak, alternatif, selesai, catatan) -> Mahasiswa terima notifikasi
# ============================================================
# Terima p1 (otomatis tolak pesaing mhs2)
c.post(f"/konsultasi/masuk/{id1}/terima", follow_redirects=True)
# Tandai selesai p1 + catatan
c.post(f"/konsultasi/masuk/{id1}/selesai", data={"catatan_hasil": "Bab 1 bagus dan rapi."}, follow_redirects=True)
# Perbarui catatan riwayat p1
c.post(f"/konsultasi/riwayat/{id1}/catatan", data={"catatan_hasil": "Bab 1 disetujui penuh untuk seminar."}, follow_redirects=True)
# Tolak p2
c.post(f"/konsultasi/masuk/{id2}/tolak", data={"alasan": "Jadwal berbenturan rapat."}, follow_redirects=True)
# Alternatif p3
c.post(f"/konsultasi/masuk/{id3}/alternatif", data={"jadwal_alternatif": "Jumat 14:00 WITA Online"}, follow_redirects=True)
c.get("/logout")

with app.app_context():
    notif_mhs1 = Notifikasi.query.filter_by(id_user=K["mhs1_id"], sudah_dibaca=False).all()
    juduls_mhs1 = [n.judul for n in notif_mhs1]
    test("Mahasiswa 1 menerima 5 notifikasi (terima, selesai, catatan, tolak, alternatif)", len(notif_mhs1) == 5)
    test("Ada notif Pengajuan konsultasi diterima", "Pengajuan konsultasi diterima" in juduls_mhs1)
    test("Ada notif Sesi konsultasi selesai", "Sesi konsultasi selesai" in juduls_mhs1)
    test("Ada notif Catatan hasil bimbingan diperbarui", "Catatan hasil bimbingan diperbarui" in juduls_mhs1)
    test("Ada notif Pengajuan konsultasi ditolak", "Pengajuan konsultasi ditolak" in juduls_mhs1)
    test("Ada notif Usulan jadwal alternatif dari dosen", "Usulan jadwal alternatif dari dosen" in juduls_mhs1)
    nid_mhs1 = notif_mhs1[0].id_notifikasi

    notif_mhs2 = Notifikasi.query.filter_by(id_user=K["mhs2_id"], sudah_dibaca=False).all()
    test("Mahasiswa pesaing (mhs2) juga menerima notif penolakan otomatis",
         len(notif_mhs2) == 1 and "ditolak" in notif_mhs2[0].judul.lower())

# ============================================================
# 4. Aksi Mahasiswa (konfirmasi alternatif & batalkan) -> Dosen terima notifikasi
# ============================================================
login("mahasiswa@konsulin.com", "mahasiswa123")
r = c.get("/dashboard")
test("Dashboard mahasiswa tampilkan banner 5 notifikasi baru", b"5 notifikasi baru" in r.data)

# Tandai 1 notifikasi dibaca via POST /baca
r = c.post(f"/notifikasi/{nid_mhs1}/baca", data={"saring": "semua"}, follow_redirects=True)
test("POST /notifikasi/<id>/baca 200", r.status_code == 200)
with app.app_context():
    test("Notifikasi mhs1 tsb berubah menjadi sudah_dibaca", db.session.get(Notifikasi, nid_mhs1).sudah_dibaca is True)

# Setujui alternatif p3 & batalkan p4
c.post(f"/konsultasi/status/{id3}/konfirmasi-alternatif", follow_redirects=True)
c.post(f"/konsultasi/status/{id4}/batalkan", follow_redirects=True)
c.get("/logout")

with app.app_context():
    notif_dosen_baru = Notifikasi.query.filter_by(id_user=K["dosen_id"], sudah_dibaca=False).all()
    juduls_dosen_baru = [n.judul for n in notif_dosen_baru]
    test("Dosen menerima 2 notifikasi baru (konfirmasi alternatif & pembatalan)", len(notif_dosen_baru) == 2)
    test("Ada notif Jadwal alternatif disetujui mahasiswa", "Jadwal alternatif disetujui mahasiswa" in juduls_dosen_baru)
    test("Ada notif Pengajuan konsultasi dibatalkan", "Pengajuan konsultasi dibatalkan" in juduls_dosen_baru)

# ============================================================
# 5. Isolasi Kepemilikan Lintas Pengguna
# ============================================================
login("mhs2.notif@konsulin.com", "mahasiswa123")
r = c.get(f"/notifikasi/{nid_mhs1}/buka", follow_redirects=True)
test("Pengguna lain diblokir membuka notifikasi milik user lain", b"tidak ditemukan" in r.data)
r = c.post(f"/notifikasi/{nid_mhs1}/baca", follow_redirects=True)
test("Pengguna lain diblokir menandai dibaca notifikasi milik user lain", b"tidak ditemukan" in r.data)
c.get("/logout")

print(f"\n--- MODUL 4 (FR-11 NOTIFIKASI): {LULUS} pengujian LULUS 100% ---")
