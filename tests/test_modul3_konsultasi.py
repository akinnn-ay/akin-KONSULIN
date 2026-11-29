"""Uji otomatis Modul 3 — Pengajuan dan Pengelolaan Konsultasi (FR-07 s/d FR-10).

Menjalankan:  venv/bin/python tests/test_modul3_konsultasi.py
Prasyarat : data Modul 2 sudah ada (klaim jadwal via `flask import-jadwal`
            dan slot demo via `flask seed-konsultasi`).
"""

import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app, db  # noqa: E402
from models import (
    AktivitasSistem,
    Jadwal,
    Mahasiswa,
    PengajuanKonsultasi,
    User,
)  # noqa: E402

TGL_FUTURE = date(2026, 12, 1)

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


def siapkan_konteks():
    """Ambil referensi data uji dan bersihkan state dari run sebelumnya."""
    with app.app_context():
        ilham_user = User.query.filter_by(email="dosen@konsulin.com").first()
        assert ilham_user and ilham_user.dosen, "Akun dosen@konsulin.com tidak ditemukan."
        ilham_id = ilham_user.id_user

        slots = Jadwal.query.filter(
            Jadwal.id_dosen == ilham_id, Jadwal.tanggal >= TGL_FUTURE
        ).order_by(Jadwal.tanggal).all()
        assert len(slots) >= 3, "Jalankan dulu: flask seed-konsultasi"
        slot_future, slot_future2, slot_alt = slots[0], slots[-1], slots[1]
        slot_past = Jadwal.query.filter(
            Jadwal.id_dosen == ilham_id, Jadwal.tanggal < TGL_FUTURE
        ).first()
        assert slot_past, "Tidak ada slot lampau milik Pak Ilham."

        mhs1 = User.query.filter_by(email="mahasiswa@konsulin.com").first()
        assert mhs1, "Akun mahasiswa@konsulin.com tidak ditemukan."

        mhs2 = User.query.filter_by(email="fikri2@konsulin.com").first()
        if not mhs2:
            u2 = User(nama="Siti Nurhaliza", email="fikri2@konsulin.com",
                      role="mahasiswa", status_akun="aktif")
            u2.set_password("mahasiswa123")
            db.session.add(u2)
            db.session.flush()
            db.session.add(Mahasiswa(id_user=u2.id_user, nim="E1J122999",
                                     angkatan=2022, id_dosen_pa=ilham_id))
            db.session.commit()
            mhs2 = u2

        # Bersihkan pengajuan milik kedua mahasiswa & kembalikan status slot terkait.
        ids_pengajuan = db.session.query(PengajuanKonsultasi.id_jadwal).filter(
            PengajuanKonsultasi.id_mahasiswa.in_([mhs1.id_user, mhs2.id_user])
        ).all()
        PengajuanKonsultasi.query.filter(
            PengajuanKonsultasi.id_mahasiswa.in_([mhs1.id_user, mhs2.id_user])
        ).delete(synchronize_session=False)
        if ids_pengajuan:
            for (idj,) in ids_pengajuan:
                j = db.session.get(Jadwal, idj)
                if j:
                    j.status_jadwal = "tersedia"
        # Kembalikan status slot yang dipakai di pengujian ini.
        for s in (slot_future, slot_future2, slot_alt):
            s.status_jadwal = "tersedia"
        db.session.commit()

        return {
            "ilham_id": ilham_id,
            "slot_future": slot_future.id_jadwal,
            "slot_future2": slot_future2.id_jadwal,
            "slot_alt": slot_alt.id_jadwal,
            "slot_past": slot_past.id_jadwal,
            "mhs1": mhs1.id_user,
            "mhs2": mhs2.id_user,
            "slot_future_tgl": slot_future.tanggal_format,
        }


K = siapkan_konteks()

# ============================================================
# 1. Kontrol akses
# ============================================================
r = c.get("/konsultasi/status", follow_redirects=True)
test("Tamu diarahkan login utk /konsultasi/status", b"Silakan masuk" in r.data)

login("mahasiswa@konsulin.com", "mahasiswa123")
r = c.get("/konsultasi/masuk", follow_redirects=True)
test("Mahasiswa diblokir dari /konsultasi/masuk", b"hanya untuk dosen" in r.data)
c.get("/logout")

login("dosen@konsulin.com", "dosen123")
r = c.get("/konsultasi/status", follow_redirects=True)
test("Dosen diblokir dari /konsultasi/status", b"hanya untuk mahasiswa" in r.data)
c.get("/logout")

# ============================================================
# 2. FR-07 · Mahasiswa mengajukan konsultasi (UC-04)
# ============================================================
login("mahasiswa@konsulin.com", "mahasiswa123")

r = c.get("/konsultasi/baru")
test("GET /konsultasi/baru 200 & berisi slot", r.status_code == 200 and b"Ajukan Konsultasi" in r.data)

r = c.get(f"/konsultasi/ajukan/{K['slot_past']}")
test("Slot lampau: pesan kadaluarsa & tanpa form", b"Slot jadwal sudah lewat" in r.data and b"Kirim Pengajuan" not in r.data)

r = c.get(f"/konsultasi/ajukan/{K['slot_future']}")
test("Form ajukan tampil utk slot mendatang",
     r.status_code == 200 and b"Topik Konsultasi" in r.data and b"Kirim Pengajuan" in r.data)

r = c.post(f"/konsultasi/ajukan/{K['slot_future']}", data={"topik": " ", "keterangan": "x"}, follow_redirects=True)
test("Topik kosong ditolak", b"Topik konsultasi wajib diisi" in r.data)

r = c.post(f"/konsultasi/ajukan/{K['slot_future']}", data={
    "topik": "Konsultasi Proposal Skripsi Bab 1",
    "keterangan": "Mohon arahan metode penelitian dan cek kesesuaian judul.",
}, follow_redirects=True)
test("Pengajuan berhasil terkirim", b"berhasil dikirim" in r.data)

with app.app_context():
    p1 = PengajuanKonsultasi.query.filter_by(
        id_mahasiswa=K["mhs1"], id_jadwal=K["slot_future"]
    ).first()
    test("Pengajuan tersimpan berstatus menunggu",
         p1 is not None and p1.status_pengajuan == "menunggu")
    ID_P1 = p1.id_pengajuan

r = c.post(f"/konsultasi/ajukan/{K['slot_future']}", data={
    "topik": "Dup", "keterangan": ""}, follow_redirects=True)
test("Pengajuan ganda di slot sama ditolak", b"masih menunggu respons dosen" in r.data)

r = c.get("/konsultasi/status")
test("Status menampilkan pengajuan & badge Menunggu",
     b"Konsultasi Proposal Skripsi Bab 1" in r.data and b"Menunggu" in r.data)

r_baru2 = c.get("/konsultasi/baru")
test("Slot yang sudah diajukan hilang dari menu baru",
     f"/konsultasi/ajukan/{K['slot_future']}" not in r_baru2.get_data(as_text=True))

c.get("/logout")

# ============================================================
# 3. FR-08 & FR-09 · Dosen melihat & merespons pengajuan (UC-07/UC-08)
# ============================================================
login("dosen@konsulin.com", "dosen123")

r = c.get("/konsultasi/masuk")
test("GET /konsultasi/masuk 200", r.status_code == 200)
test("Masuk menampilkan pengajuan mahasiswa",
     b"Konsultasi Proposal Skripsi Bab 1" in r.data and b"Fikri" in r.data)

r = c.get(f"/konsultasi/masuk/{ID_P1}")
test("Detail pengajuan 200 memuat 3 aksi respons",
     b"Terima Pengajuan" in r.data and b"Jadwal Alternatif" in r.data and b"Tolak Pengajuan" in r.data)

r = c.post(f"/konsultasi/masuk/{ID_P1}/tolak", data={"alasan": ""}, follow_redirects=True)
test("Penolakan tanpa alasan ditolak", b"Alasan penolakan wajib diisi" in r.data)

r = c.post(f"/konsultasi/masuk/{ID_P1}/tolak",
           data={"alasan": "Jadwal bertepatan dengan rapat prodi."}, follow_redirects=True)
test("Penolakan berhasil tersimpan", b"telah ditolak" in r.data)
with app.app_context():
    p1b = db.session.get(PengajuanKonsultasi, ID_P1)
    test("Status ditolak + alasan tercatat",
         p1b.status_pengajuan == "ditolak" and p1b.catatan_dosen.startswith("Jadwal bertepatan"))

# Antrean dua mahasiswa di slot yang sama -> terima satu, sisanya otomatis ditolak
with app.app_context():
    p2 = PengajuanKonsultasi(id_mahasiswa=K["mhs1"], id_jadwal=K["slot_future2"],
                             topik="Konsultasi Proposal Skripsi Bab 1", status_pengajuan="menunggu")
    db.session.add(p2)
    db.session.flush()
    ID_P2 = p2.id_pengajuan
    comp = PengajuanKonsultasi(id_mahasiswa=K["mhs2"], id_jadwal=K["slot_future2"],
                               topik="Pengajuan Kompetitor", status_pengajuan="menunggu")
    db.session.add(comp)
    db.session.commit()
    ID_COMP = comp.id_pengajuan

r = c.post(f"/konsultasi/masuk/{ID_P2}/terima", follow_redirects=True)
test("Dosen menerima pengajuan", b"Pengajuan diterima" in r.data)
with app.app_context():
    p2b = db.session.get(PengajuanKonsultasi, ID_P2)
    compb = db.session.get(PengajuanKonsultasi, ID_COMP)
    slot2 = db.session.get(Jadwal, K["slot_future2"])
    test("Terima -> diterima & slot terisi",
         p2b.status_pengajuan == "diterima" and slot2.status_jadwal == "terisi")
    test("Kompetitor di slot sama otomatis ditolak",
         compb.status_pengajuan == "ditolak" and "mahasiswa lain" in (compb.catatan_dosen or ""))

r = c.post(f"/konsultasi/masuk/{ID_P2}/terima", follow_redirects=True)
test("Pengajuan diproses tidak bisa diterima ulang", b"Hanya pengajuan berstatus Menunggu" in r.data)

r = c.get("/konsultasi/agenda")
test("Agenda menampilkan sesi diterima",
     b"Konsultasi Proposal Skripsi Bab 1" in r.data and b"Diterima" in r.data)

r = c.post(f"/konsultasi/masuk/{ID_P2}/selesai", follow_redirects=True)
test("Dosen menandai konsultasi selesai", b"Konsultasi ditandai selesai" in r.data)
with app.app_context():
    test("Status konsultasi menjadi selesai",
         db.session.get(PengajuanKonsultasi, ID_P2).status_pengajuan == "selesai")

c.get("/logout")

# ============================================================
# 4. FR-10 · Dosen memberi jadwal alternatif (UC-09)
# ============================================================
login("fikri2@konsulin.com", "mahasiswa123")
r = c.post(f"/konsultasi/ajukan/{K['slot_alt']}", data={
    "topik": "Bimbingan revisi proposal",
    "keterangan": "Revisi sesuai catatan penguji.",
}, follow_redirects=True)
test("Mahasiswa ke-2 mengajukan konsultasi", b"berhasil dikirim" in r.data)
with app.app_context():
    p3 = PengajuanKonsultasi.query.filter_by(
        id_mahasiswa=K["mhs2"], id_jadwal=K["slot_alt"]
    ).order_by(PengajuanKonsultasi.id_pengajuan.desc()).first()
    ID_P3 = p3.id_pengajuan
c.get("/logout")

login("dosen@konsulin.com", "dosen123")
r = c.post(f"/konsultasi/masuk/{ID_P3}/alternatif",
           data={"jadwal_alternatif": "x", "catatan_dosen": ""}, follow_redirects=True)
test("Alternatif terlalu pendek ditolak", b"minimal 5 karakter" in r.data)

r = c.get(f"/konsultasi/masuk/{ID_P3}/alternatif")
test("GET form alternatif 200", r.status_code == 200 and b"Usulan Jadwal Alternatif" in r.data)

r = c.post(f"/konsultasi/masuk/{ID_P3}/alternatif", data={
    "jadwal_alternatif": "Kamis, 17 Des 2026 · 09:00 - 10:00 WITA · Online via Zoom",
    "catatan_dosen": "Mohon konfirmasi sebelum H-1.",
}, follow_redirects=True)
test("Jadwal alternatif terkirim", b"Jadwal alternatif terkirim" in r.data)
with app.app_context():
    p3b = db.session.get(PengajuanKonsultasi, ID_P3)
    test("Status -> menunggu konfirmasi + teks tersimpan",
         p3b.status_pengajuan == "menunggu_konfirmasi_alternatif" and "Zoom" in p3b.jadwal_alternatif)
c.get("/logout")

login("fikri2@konsulin.com", "mahasiswa123")
r = c.get("/konsultasi/status")
test("Status menampilkan badge Alternatif + tombol setujui",
     b"Jadwal Alternatif" in r.data and b"Setujui Alternatif" in r.data)
r = c.post(f"/konsultasi/status/{ID_P3}/konfirmasi-alternatif", follow_redirects=True)
test("Mahasiswa menyetujui alternatif", b"Jadwal alternatif disetujui" in r.data)
with app.app_context():
    test("Status setelah konfirmasi alternatif = diterima",
         db.session.get(PengajuanKonsultasi, ID_P3).status_pengajuan == "diterima")
c.get("/logout")

# ============================================================
# 5. Wiring dashboard
# ============================================================
login("mahasiswa@konsulin.com", "mahasiswa123")
r = c.get("/dashboard")
test("Dashboard mahasiswa: kartu 02 & 03 aktif",
     b"/konsultasi/baru" in r.data and b"/konsultasi/status" in r.data and b"Ajukan Sekarang" in r.data)
c.get("/logout")

login("dosen@konsulin.com", "dosen123")
r = c.get("/dashboard")
test("Dashboard dosen: kartu 02 & 03 aktif",
     b"/konsultasi/masuk" in r.data and b"/konsultasi/agenda" in r.data and b"Tinjau Pengajuan" in r.data)
c.get("/logout")

# ============================================================
# 6. Regresi Modul 2 & pengamanan data
# ============================================================
login("mahasiswa@konsulin.com", "mahasiswa123")
r = c.get("/jadwal")
test("Regresi: /jadwal 200 & tombol jadi link", r.status_code == 200 and b"/konsultasi/ajukan/" in r.data)
r = c.get("/jadwal/dosen")
test("Regresi: /jadwal/dosen 200", r.status_code == 200)
c.get("/logout")

login("dosen@konsulin.com", "dosen123")
r = c.post(f"/jadwal/{K['slot_future']}/hapus", follow_redirects=True)
test("Slot ber-pengajuan tidak bisa dihapus",
     b"tidak dapat dihapus karena masih terkait pengajuan" in r.data)
with app.app_context():
    test("Slot ber-pengajuan tetap ada di DB",
         db.session.get(Jadwal, K["slot_future"]) is not None)
c.get("/logout")

with app.app_context():
    jumlah = AktivitasSistem.query.filter_by(tipe_aktivitas="konsultasi", aksi="ajukan").count()
    test("Aktivitas pengajuan tercatat di audit trail", jumlah >= 1)

print(f"\n--- MODUL 3 (FR-07 s/d FR-10): {LULUS} pengujian LULUS 100% ---")