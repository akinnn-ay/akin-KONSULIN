"""Uji otomatis Modul 4 (FR-13 / UC-10) — Riwayat Konsultasi Mahasiswa & Dosen.

Menjalankan:
  venv/bin/python tests/test_modul4_riwayat.py
"""

import os
import sys
import tempfile
from datetime import date, time

# Gunakan SQLite sementara agar tidak mengotori data/konsulin.db saat uji berjalan
if os.getenv("DB_ENGINE", "").strip().lower() not in ("mysql", "mariadb"):
    _tmp_dir = tempfile.mkdtemp(prefix="konsulin_fr13_")
    os.environ["DB_ENGINE"] = "sqlite"
    os.environ["SQLITE_PATH"] = os.path.join(_tmp_dir, "test_riwayat.db")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import _seed_akun_demo, _seed_slot_demo, app, db  # noqa: E402
from models import (  # noqa: E402
    AktivitasSistem,
    Dosen,
    Jadwal,
    Mahasiswa,
    PengajuanKonsultasi,
    RiwayatKonsultasi,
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

        dosen1 = User.query.filter_by(email="dosen@konsulin.com").first()
        mhs1 = User.query.filter_by(email="mahasiswa@konsulin.com").first()

        # Tambah mahasiswa ke-2 & dosen ke-2 untuk uji isolasi akses lintas pengguna
        mhs2 = User.query.filter_by(email="mhs.lain@konsulin.com").first()
        if not mhs2:
            mhs2 = User(
                nama="Rina Kartika",
                email="mhs.lain@konsulin.com",
                role="mahasiswa",
                status_akun="aktif",
            )
            mhs2.set_password("mahasiswa123")
            db.session.add(mhs2)
            db.session.flush()
            db.session.add(
                Mahasiswa(
                    id_user=mhs2.id_user,
                    nim="F1G122099",
                    angkatan=2022,
                    id_dosen_pa=dosen1.id_user,
                )
            )

        dosen2 = User.query.filter_by(email="dosen.lain@konsulin.com").first()
        if not dosen2:
            dosen2 = User(
                nama="Dr. Budi Santoso, M.Kom.",
                email="dosen.lain@konsulin.com",
                role="dosen",
                status_akun="aktif",
            )
            dosen2.set_password("dosen123")
            db.session.add(dosen2)
            db.session.flush()
            db.session.add(
                Dosen(
                    id_user=dosen2.id_user,
                    nip="198001012010011002",
                    bidang_keahlian="Kecerdasan Buatan",
                )
            )
            db.session.add(
                Jadwal(
                    id_dosen=dosen2.id_user,
                    tanggal=date(2026, 12, 20),
                    jam_mulai=time(9, 0),
                    jam_selesai=time(10, 0),
                    lokasi="Lab AI Lt. 2",
                    status_jadwal="tersedia",
                )
            )

        db.session.commit()

        slots_d1 = (
            Jadwal.query.filter_by(id_dosen=dosen1.id_user)
            .order_by(Jadwal.tanggal.asc())
            .all()
        )
        assert len(slots_d1) >= 4
        return {
            "dosen1_id": dosen1.id_user,
            "dosen2_id": dosen2.id_user,
            "mhs1_id": mhs1.id_user,
            "mhs2_id": mhs2.id_user,
            "slot1": slots_d1[0].id_jadwal,  # 2026-12-03
            "slot2": slots_d1[1].id_jadwal,  # 2026-12-08
            "slot3": slots_d1[2].id_jadwal,  # 2026-12-15
            "slot4": slots_d1[3].id_jadwal,  # 2026-12-18
        }


K = siapkan_data()

# ============================================================
# 1. Kontrol Akses FR-13
# ============================================================
r = c.get("/konsultasi/riwayat", follow_redirects=True)
test("Tamu diarahkan login utk /konsultasi/riwayat", b"Silakan masuk" in r.data)

login("admin@konsulin.com", "admin123")
r = c.get("/konsultasi/riwayat", follow_redirects=True)
test("Admin diblokir dari /konsultasi/riwayat", b"hanya untuk mahasiswa dan dosen" in r.data)
c.get("/logout")

# ============================================================
# 2. Dashboard Kartu 04 Riwayat Aktif (Mahasiswa & Dosen)
# ============================================================
login("mahasiswa@konsulin.com", "mahasiswa123")
r = c.get("/dashboard")
test("Dashboard mahasiswa tautkan kartu Riwayat ke /konsultasi/riwayat", b"/konsultasi/riwayat" in r.data)
test("Dashboard mahasiswa tidak lagi tampilkan 'Modul 4 (Segera)'", b"Modul 4 (Segera)" not in r.data)
test("Navbar mahasiswa memuat link Riwayat", b"Riwayat" in r.data)

# Riwayat kosong pada awalnya
r = c.get("/konsultasi/riwayat")
test("GET /konsultasi/riwayat 200 saat kosong (mahasiswa)", r.status_code == 200)
test("Empty state riwayat tampil saat kosong", b"Belum ada riwayat konsultasi" in r.data)
c.get("/logout")

login("dosen@konsulin.com", "dosen123")
r = c.get("/dashboard")
test("Dashboard dosen tautkan kartu Riwayat ke /konsultasi/riwayat", b"/konsultasi/riwayat" in r.data)
test("Dashboard dosen tidak lagi tampilkan 'Modul 4 (Segera)'", b"Modul 4 (Segera)" not in r.data)
c.get("/logout")

# ============================================================
# 3. Buat 4 pengajuan beragam status: selesai, ditolak, dibatalkan, menunggu
# ============================================================
login("mahasiswa@konsulin.com", "mahasiswa123")
c.post(f"/konsultasi/ajukan/{K['slot1']}", data={"topik": "Bimbingan Bab 1 Skripsi", "keterangan": "Review rumusan masalah"})
c.post(f"/konsultasi/ajukan/{K['slot2']}", data={"topik": "Diskusi Metodologi Riset", "keterangan": "Pemilihan metode evaluasi"})
c.post(f"/konsultasi/ajukan/{K['slot3']}", data={"topik": "Konsultasi KRS Semester Depan", "keterangan": "Pilihan matkul peminatan"})
c.post(f"/konsultasi/ajukan/{K['slot4']}", data={"topik": "Pengajuan Masih Aktif", "keterangan": "Belum direspons"})

with app.app_context():
    p_selesai = PengajuanKonsultasi.query.filter_by(topik="Bimbingan Bab 1 Skripsi").first()
    p_ditolak = PengajuanKonsultasi.query.filter_by(topik="Diskusi Metodologi Riset").first()
    p_batal = PengajuanKonsultasi.query.filter_by(topik="Konsultasi KRS Semester Depan").first()
    p_aktif = PengajuanKonsultasi.query.filter_by(topik="Pengajuan Masih Aktif").first()
    id_selesai = p_selesai.id_pengajuan
    id_ditolak = p_ditolak.id_pengajuan
    id_batal = p_batal.id_pengajuan
    id_aktif = p_aktif.id_pengajuan

# Mahasiswa batalkan slot3
c.post(f"/konsultasi/status/{id_batal}/batalkan", follow_redirects=True)
c.get("/logout")

# Dosen terima + tandai selesai slot1 (dengan catatan hasil & tindak lanjut), tolak slot2
login("dosen@konsulin.com", "dosen123")
c.post(f"/konsultasi/masuk/{id_selesai}/terima", follow_redirects=True)
r = c.post(
    f"/konsultasi/masuk/{id_selesai}/selesai",
    data={
        "catatan_hasil": "Rumusan masalah sudah terfokus, lengkapi batasan masalah.",
        "tindak_lanjut": "Bawa draf Bab 2 dan 5 referensi jurnal minggu depan.",
    },
    follow_redirects=True,
)
test("Tandai selesai dengan catatan mengembalikan 200", r.status_code == 200)

with app.app_context():
    rw = RiwayatKonsultasi.query.filter_by(id_pengajuan=id_selesai).first()
    test("Entri RiwayatKonsultasi otomatis dibuat saat selesai", rw is not None)
    test("catatan_hasil tersimpan di RiwayatKonsultasi", rw and "terfokus" in (rw.catatan_hasil or ""))
    test("tindak_lanjut tersimpan di RiwayatKonsultasi", rw and "5 referensi jurnal" in (rw.tindak_lanjut or ""))

c.post(
    f"/konsultasi/masuk/{id_ditolak}/tolak",
    data={"alasan": "Jadwal berbenturan dengan rapat jurusan."},
    follow_redirects=True,
)

# ============================================================
# 4. Halaman Riwayat & Filter (Dosen)
# ============================================================
r = c.get("/konsultasi/riwayat")
test("GET /konsultasi/riwayat 200 (dosen)", r.status_code == 200)
test("Riwayat menampilkan status selesai", b"Bimbingan Bab 1 Skripsi" in r.data)
test("Riwayat menampilkan status ditolak", b"Diskusi Metodologi Riset" in r.data)
test("Riwayat menampilkan status dibatalkan", b"Konsultasi KRS Semester Depan" in r.data)
test("Pengajuan aktif (menunggu) tidak bocor ke riwayat", b"Pengajuan Masih Aktif" not in r.data)

# Filter status=selesai
r = c.get("/konsultasi/riwayat?status=selesai")
test("Filter status=selesai menampilkan yang selesai", b"Bimbingan Bab 1 Skripsi" in r.data)
test("Filter status=selesai menyembunyikan yang ditolak", b"Diskusi Metodologi Riset" not in r.data)

# Filter pencarian q mencocokkan catatan_hasil & NIM
r = c.get("/konsultasi/riwayat?q=5+referensi+jurnal")
test("Pencarian q mencocokkan isi tindak_lanjut di RiwayatKonsultasi", b"Bimbingan Bab 1 Skripsi" in r.data)
r = c.get("/konsultasi/riwayat?q=F1G121001")
test("Pencarian q mencocokkan NIM mahasiswa", b"Bimbingan Bab 1 Skripsi" in r.data)

# Filter rentang tanggal (2026-12-01 s/d 2026-12-05 -> hanya slot1 tgl 3 Des)
r = c.get("/konsultasi/riwayat?dari=2026-12-01&sampai=2026-12-05")
test("Filter rentang tanggal memuat slot dalam rentang", b"Bimbingan Bab 1 Skripsi" in r.data)
test("Filter rentang tanggal mengeluarkan slot di luar rentang", b"Diskusi Metodologi Riset" not in r.data)

# ============================================================
# 5. Detail Riwayat & Edit Catatan Hasil (Dosen)
# ============================================================
# Pengajuan yang masih aktif ditolak dari detail riwayat
r = c.get(f"/konsultasi/riwayat/{id_aktif}", follow_redirects=True)
test("Pengajuan aktif ditolak masuk halaman detail riwayat", b"belum masuk arsip riwayat" in r.data)

r = c.get(f"/konsultasi/riwayat/{id_selesai}")
test("GET /konsultasi/riwayat/<id> 200 (dosen)", r.status_code == 200)
test("Detail riwayat tampilkan catatan hasil & form edit utk dosen", b"Perbarui Catatan Hasil Bimbingan" in r.data)

# Validasi catatan terlalu pendek ditolak
r = c.post(
    f"/konsultasi/riwayat/{id_selesai}/catatan",
    data={"catatan_hasil": "ok"},
    follow_redirects=True,
)
test("Catatan hasil terlalu pendek ditolak", b"minimal 5 karakter" in r.data)

# Update catatan hasil & tindak lanjut sukses
r = c.post(
    f"/konsultasi/riwayat/{id_selesai}/catatan",
    data={
        "catatan_hasil": "Bab 1 disetujui penuh setelah revisi batasan masalah.",
        "tindak_lanjut": "Lanjut penyusunan instrumen pengujian Bab 3.",
    },
    follow_redirects=True,
)
test("Dosen berhasil memperbarui catatan hasil riwayat", b"Catatan hasil bimbingan berhasil disimpan" in r.data)
test("Catatan hasil baru tampil di halaman detail", b"disetujui penuh setelah revisi" in r.data)

with app.app_context():
    log_cat = AktivitasSistem.query.filter_by(aksi="catatan_riwayat").first()
    test("Pembaruan catatan riwayat tercatat di audit trail", log_cat is not None)

# Tidak boleh simpan catatan pada status ditolak
r = c.post(
    f"/konsultasi/riwayat/{id_ditolak}/catatan",
    data={"catatan_hasil": "Mencoba isi catatan pada status ditolak."},
    follow_redirects=True,
)
test("Catatan hasil ditolak utk status non-selesai", b"berstatus Selesai" in r.data)
c.get("/logout")

# ============================================================
# 6. Halaman Riwayat & Detail (Mahasiswa pemilik)
# ============================================================
login("mahasiswa@konsulin.com", "mahasiswa123")
r = c.get("/konsultasi/riwayat")
test("GET /konsultasi/riwayat 200 (mahasiswa)", r.status_code == 200)
test("Mahasiswa melihat ketiga arsip riwayat miliknya",
     b"Bimbingan Bab 1 Skripsi" in r.data
     and b"Diskusi Metodologi Riset" in r.data
     and b"Konsultasi KRS Semester Depan" in r.data)

r = c.get(f"/konsultasi/riwayat/{id_selesai}")
test("GET /konsultasi/riwayat/<id> 200 (mahasiswa)", r.status_code == 200)
test("Mahasiswa melihat catatan hasil & tindak lanjut terbaru dari dosen",
     b"disetujui penuh setelah revisi" in r.data
     and b"instrumen pengujian Bab 3" in r.data)
test("Form edit catatan tidak tampil untuk mahasiswa", b"Simpan Catatan Riwayat" not in r.data)

# Mahasiswa tidak boleh POST edit catatan
r = c.post(
    f"/konsultasi/riwayat/{id_selesai}/catatan",
    data={"catatan_hasil": "Mahasiswa mencoba ubah catatan"},
    follow_redirects=True,
)
test("Mahasiswa diblokir dari POST /riwayat/<id>/catatan", b"hanya untuk dosen" in r.data)
c.get("/logout")

# ============================================================
# 7. Isolasi Kepemilikan Lintas Pengguna
# ============================================================
login("mhs.lain@konsulin.com", "mahasiswa123")
r = c.get("/konsultasi/riwayat")
test("Mahasiswa lain tidak melihat riwayat mahasiswa pertama", b"Bimbingan Bab 1 Skripsi" not in r.data)
r = c.get(f"/konsultasi/riwayat/{id_selesai}", follow_redirects=True)
test("Mahasiswa lain diblokir dari detail riwayat milik mahasiswa pertama", b"bukan milik Anda" in r.data)
c.get("/logout")

login("dosen.lain@konsulin.com", "dosen123")
r = c.get("/konsultasi/riwayat")
test("Dosen lain tidak melihat riwayat dosen pertama", b"Bimbingan Bab 1 Skripsi" not in r.data)
r = c.get(f"/konsultasi/riwayat/{id_selesai}", follow_redirects=True)
test("Dosen lain diblokir dari detail riwayat milik dosen pertama", b"bukan milik Anda" in r.data)
r = c.post(
    f"/konsultasi/riwayat/{id_selesai}/catatan",
    data={"catatan_hasil": "Dosen lain mencoba ubah catatan"},
    follow_redirects=True,
)
test("Dosen lain diblokir dari POST edit catatan dosen pertama", b"bukan milik Anda" in r.data)
c.get("/logout")

print(f"\n--- MODUL 4 (FR-13 / UC-10 RIWAYAT): {LULUS} pengujian LULUS 100% ---")
