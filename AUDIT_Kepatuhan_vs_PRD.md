# Audit Kepatuhan Kode vs PRD — KonsulIn

> Tanggal audit: 29 November 2026
> Sumber acuan: _Product Requirements Document (PRD) KonsulIn.md_
> Cakupan: seluruh branch di repository (lokal + remote `origin/main`, `origin/feature/developer-1-auth`, `origin/feature/developer-2`, `origin/feature/developer-3-konsultasi`, `origin/Israwt-patch-1`, `origin/Israwt-patch-2`).
> Metode: telaah statis isi file tiap branch (tidak menjalankan aplikasi).

---

## 1. Ringkasan Eksekutif

| Indikator                                     | Nilai                                         |
| --------------------------------------------- | --------------------------------------------- |
| Kebutuhan fungsional PRD                      | 16 (FR-01 s/d FR-16)                          |
| FR **berfungsi di branch `main`**             | **0 dari 16**                                 |
| FR berfungsi di branch fitur (belum di-merge) | 2 (login, logout — di branch dev-1)           |
| FR baru berupa kerangka/placeholder           | 7                                             |
| FR belum ada sama sekali                      | 7                                             |
| Use case PRD (UC-01 s/d UC-15)                | 15                                            |
| UC yang sudah punya kode berfungsi            | 2 (UC-01 login, UC-15 logout) — belum di main |

**Kesimpulan:** implementasi baru ~2 dari 16 kebutuhan fungsional, dan keduanya masih tertahan di branch `feature/developer-1-auth` (belum masuk `main`). Seluruh modul PRD bagian 6 masih belum berfungsi. Namun fondasi data (model + skema SQL) sudah 80–90% lengkap di branch dev-3 dan sebagian di branch `Israwt-patch-2`.

---

## 2. Matriks Kepatuhan Kebutuhan Fungsional (FR)

Status:

- ✅ **Ada** = kode berfungsi lengkap (masih di branch, belum di `main`)
- 🟡 **Parsial** = ada kerangka/blueprint/data, logika belum berfungsi
- ❌ **Belum ada** = tidak ditemukan kode yang relevan

### Modul 1 — Autentikasi dan Akun

| ID    | Kebutuhan                     | UC    | Status            | Bukti di kode                                                       | Catatan                                                    |
| ----- | ----------------------------- | ----- | ----------------- | ------------------------------------------------------------------- | ---------------------------------------------------------- |
| FR-01 | Pengguna dapat login          | UC-01 | ✅ (branch dev-1) | `routes/auth.py:login()` (verifikasi `password_hash`, `login_user`) | Belum masuk `main`; `login_manager` baru ada di branch ini |
| FR-02 | Pengguna dapat logout         | UC-15 | ✅ (branch dev-1) | `routes/auth.py:logout()` dengan `@login_required`                  | Belum masuk `main`                                         |
| FR-03 | Admin mengelola akun pengguna | UC-13 | ❌                | Tidak ada route CRUD akun                                           | Tidak ada view/form kelola akun di branch mana pun         |

### Modul 2 — Informasi Dosen dan Jadwal

| ID    | Kebutuhan                                  | UC    | Status | Bukti di kode                                                                                             | Catatan                                       |
| ----- | ------------------------------------------ | ----- | ------ | --------------------------------------------------------------------------------------------------------- | --------------------------------------------- |
| FR-04 | Mahasiswa melihat daftar & informasi dosen | UC-02 | ✅     | `routes/jadwal.py` (daftar_dosen, detail_dosen) + `templates/jadwal/dosen_list.html`, `dosen_detail.html` | Lulus uji otomatis Modul 2 (commit `400bb44`) |
| FR-05 | Mahasiswa melihat jadwal dosen             | UC-03 | ✅     | `routes/jadwal.py` (index) + `templates/jadwal/index.html`                                                | Grid slot jadwal + filter pencarian           |
| FR-06 | Dosen mengelola jadwal                     | UC-06 | ✅     | `routes/jadwal.py` (kelola/tambah/edit/hapus/toggle) + `templates/jadwal/kelola.html`, `form.html`        | Validasi bentrok & urutan jam                 |

### Modul 3 — Pengajuan dan Pengelolaan Konsultasi

| ID    | Kebutuhan                        | UC    | Status | Bukti di kode                                                                                                        | Catatan                                                                            |
| ----- | -------------------------------- | ----- | ------ | -------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| FR-07 | Mahasiswa mengajukan konsultasi  | UC-04 | ✅     | `routes/konsultasi.py` (baru, ajukan) + `models/pengajuan.py` + `templates/konsultasi/baru.html`, `form_ajukan.html` | Slot lampau ditolak; pengajuan ganda dicegah                                       |
| FR-08 | Dosen melihat pengajuan masuk    | UC-07 | ✅     | `routes/konsultasi.py` (masuk, detail) + `templates/konsultasi/masuk.html`, `detail.html`                            | Statistik per status + filter                                                      |
| FR-09 | Dosen menerima/menolak pengajuan | UC-08 | ✅     | `routes/konsultasi.py` (terima, tolak)                                                                               | Slot menjadi terisi; pesaing di slot sama otomatis ditolak; alasan penolakan wajib |
| FR-10 | Dosen memberi jadwal alternatif  | UC-09 | ✅     | `routes/konsultasi.py` (alternatif) + `templates/konsultasi/form_alternatif.html`                                    | Status `menunggu_konfirmasi_alternatif`; mahasiswa dapat menyetujui                |

### Modul 4 — Notifikasi dan Riwayat

| ID    | Kebutuhan                          | UC    | Status | Bukti di kode                                                        | Catatan                                       |
| ----- | ---------------------------------- | ----- | ------ | -------------------------------------------------------------------- | --------------------------------------------- |
| FR-11 | Sistem menampilkan notifikasi      | —     | 🟡     | Belum ada blueprint `notifikasi` aktif                               | TBD Modul 4                                   |
| FR-12 | Mahasiswa melihat status pengajuan | UC-05 | ✅     | `routes/konsultasi.py` (status) + `templates/konsultasi/status.html` | Termasuk aksi setujui alternatif & batalkan   |
| FR-13 | Mahasiswa & dosen melihat riwayat  | UC-10 | ✅     | `models/riwayat.py` (`RiwayatKonsultasi`) + `routes/konsultasi.py` (`riwayat`, `riwayat_detail`, `simpan_catatan_riwayat`) + `templates/konsultasi/riwayat.html`, `riwayat_detail.html` | Filter status/tanggal/cari, catatan hasil bimbingan & tindak lanjut, cetak ringkasan |

### Modul 5 — Administrasi Sistem

| ID    | Kebutuhan                       | UC    | Status | Bukti di kode                                       | Catatan                                       |
| ----- | ------------------------------- | ----- | ------ | --------------------------------------------------- | --------------------------------------------- |
| FR-14 | Admin mengelola data mahasiswa  | UC-11 | ✅     | `routes/admin.py` (mahasiswa) + `templates/admin/`  | Lulus uji otomatis Modul 5 (commit `0a8adfd`) |
| FR-15 | Admin mengelola data dosen      | UC-12 | ✅     | `routes/admin.py` (dosen) + `templates/admin/`      |                                               |
| FR-16 | Admin memantau aktivitas sistem | UC-14 | ✅     | `routes/admin.py` (aktivitas) + `utils/activity.py` | Audit trail konsultasi juga tercatat          |

---

## 3. Matriks Use Case (UC-01 s/d UC-15)

| UC    | Nama (sesuai pemetaan PRD)    | Status                                               |
| ----- | ----------------------------- | ---------------------------------------------------- |
| UC-01 | Login                         | ✅ branch dev-1                                      |
| UC-02 | Lihat daftar/informasi dosen  | ✅                                                   |
| UC-03 | Lihat jadwal dosen            | ✅                                                   |
| UC-04 | Ajukan konsultasi             | ✅                                                   |
| UC-05 | Lihat status pengajuan        | ✅                                                   |
| UC-06 | Kelola jadwal (dosen)         | ✅                                                   |
| UC-07 | Lihat pengajuan masuk         | ✅                                                   |
| UC-08 | Terima/tolak pengajuan        | ✅                                                   |
| UC-09 | Beri jadwal alternatif        | ✅                                                   |
| UC-10 | Lihat riwayat konsultasi      | ✅                                                   |
| UC-11 | Kelola data mahasiswa (admin) | ✅                                                   |
| UC-12 | Kelola data dosen (admin)     | ✅                                                   |
| UC-13 | Kelola akun (admin)           | ✅                                                   |
| UC-14 | Pantau aktivitas sistem       | ✅                                                   |
| UC-15 | Logout                        | ✅ branch dev-1                                      |

---

## 4. Inventaris Aset per Branch

| Branch                           | Aset yang sudah ada                                                                                                                                                                                                                                                        | Catatan                                                                                               |
| -------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| `main`                           | `app.py` (2 route: home, cek-database), `config.py`, `requirements.txt`, `.gitignore`, `README.md`                                                                                                                                                                         | Tidak ada `models/`, `routes/`, `templates/`, `static/`                                               |
| `feature/developer-1-auth`       | `extensions.py` (db + login_manager), `models/user.py` (User + load_user), `routes/auth.py` (login/logout/dashboard), `templates/auth/login.html`                                                                                                                          | `models/mahasiswa.py` & `models/__init__.py` **kosong (0 byte)**; belum ada register & reset password |
| `feature/developer-2`            | —                                                                                                                                                                                                                                                                          | **Tidak ada kode baru**; file identik dengan `main`, malah README dihapus                             |
| `feature/developer-3-konsultasi` | `models.py` (9 model), `database/database_konsulin.sql` (9 tabel, **tanpa seed data**), `database/migrations/001_update_konsultasi.sql`, 3 blueprint placeholder, `routes/__init__.py` (register_blueprints), `app.py` (route cek-model), `config.py` (validasi env wajib) | Paling lengkap dari sisi data; belum ada template                                                     |
| `Israwt-patch-1`                 | README                                                                                                                                                                                                                                                                     | Sudah di-merge ke `main` (PR #1)                                                                      |
| `Israwt-patch-2`                 | `database/schema.sql.` (8 tabel, dari class diagram RPL 1.docx)                                                                                                                                                                                                            | Nama file `schema.sql.` **memiliki titik di akhir** (indikasi typo); belum di-merge                   |

Model yang sudah didefinisikan (branch dev-3): `User`, `Mahasiswa` (nim, angkatan, id_dosen_pa), `Dosen` (nip, bidang_keahlian), `Admin`, `Jadwal`, `PengajuanKonsultasi`, `RiwayatKonsultasi`, `Notifikasi`, `AktivitasSistem` — sudah mencakup hampir semua data kebutuhan 5 modul PRD.

---

## 5. Temuan Ketidaksesuaian Antar Branch (harus disepakati)

| #   | Topik                 | Versi dev-3                                                                               | Versi Israwt-patch-2                                     | Perlu keputusan                                                                                       |
| --- | --------------------- | ----------------------------------------------------------------------------------------- | -------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| 1   | Nama tabel akun       | `users`                                                                                   | `user`                                                   | Pilih satu                                                                                            |
| 2   | Nomor identitas dosen | `nip`                                                                                     | `nidn`                                                   | Samakan dengan dokumen kebutuhan                                                                      |
| 3   | Status jadwal         | `tersedia / terisi / nonaktif`                                                            | `tersedia / terpesan`                                    | Samakan                                                                                               |
| 4   | Cegah slot ganda      | generated column `id_jadwal_aktif` + UNIQUE                                               | `UNIQUE KEY (id_dosen, tanggal, jam_mulai, jam_selesai)` | Dua pendekatan berbeda, pilih/padukan                                                                 |
| 5   | Status pengajuan      | 6 nilai: menunggu, diterima, ditolak, menunggu_konfirmasi_alternatif, selesai, dibatalkan | (skema ini tidak punya)                                  | PRD mengusulkan 4 status; model dev-3 lebih lengkap — **sinkronkan PRD dengan model atau sebaliknya** |

Catatan: status model dev-3 sudah menjawab sebagian pertanyaan terbuka PRD (boleh dibatalkan → `dibatalkan`; alternatif perlu konfirmasi mahasiswa → `menunggu_konfirmasi_alternatif`; `selesai` untuk menutup konsultasi). Ini perlu **dituangkan ulang ke PRD** agar dokumen dan kode selaras.

---

## 6. Kesenjangan Teknis (di luar FR)

| Item                        | Status | Keterangan                                                                                              |
| --------------------------- | ------ | ------------------------------------------------------------------------------------------------------- |
| `templates/` + `static/`    | ✅     | Tema monokrom KonsulIn (`DESIGN.md`) + halaman auth, jadwal, konsultasi, admin                          |
| Proteksi CSRF (`Flask-WTF`) | ✅     | `extensions.py` menginisialisasi CSRFProtect; token dipakai di semua form POST                          |
| `.env.example`              | ✅     | Template konfigurasi lingkungan tersedia untuk Laragon / XAMPP / MariaDB lokal                         |
| Encoding `requirements.txt` | ✅     | Tersimpan dalam UTF-8/ASCII bersih beserta dependensi lengkap (`Flask-WTF`, `PyMySQL`, dll.)           |
| Data contoh (seed)          | ✅     | `flask init-db` (sekali jalan) + dump SQL bersih `data/konsulin.sql` + `data/jadwal_dosen_11_2026.csv` |
| Pengujian otomatis          | ✅     | `tests/test_modul3_konsultasi.py` (40 kasus, Modul 3); Modul 2 & 5 lulus uji otomatis saat implementasi |
| Notifikasi eksternal        | ⚠️     | Belum ada library email/SMS; keputusan PRD bagian 14 belum dijawab                                      |
| Hosting                     | ❌     | Belum dipilih (PRD bagian 14)                                                                           |
| Register & reset password   | ❌     | Belum ada kode (tugas Dev-1 di README), dan PRD belum memutuskan apakah mahasiswa bisa daftar sendiri   |

---

## 7. Keputusan yang Diperlukan Tim (dari PRD bagian 14)

| Pertanyaan terbuka                                           | Dampak jika tidak diputuskan                                                           |
| ------------------------------------------------------------ | -------------------------------------------------------------------------------------- |
| Akun dikelola admin saja atau mahasiswa bisa daftar sendiri? | Menentukan apakah modul auth perlu fitur register                                      |
| Notifikasi in-app saja atau + email/WhatsApp?                | Menentukan dependensi & kolom tambahan                                                 |
| Aturan bentrok slot yang dipilih 2 mahasiswa?                | Menentukan logika validasi pengajuan (FR-07)                                           |
| Apakah mahasiswa bisa menolak/menerima jadwal alternatif?    | Menentukan alur status (model dev-3 sudah menyiapkan `menunggu_konfirmasi_alternatif`) |
| Platform hosting?                                            | Menentukan langkah penyiapan deploy                                                    |

---

## 8. Prioritas Kerja yang Disarankan (selaras PRD)

1. **Fase keputusan (1 sesi tim):** jawab 7 bagian 14 + sepakati 5 item bagian 5 (skema final).
2. **Fase integrasi fondasi:** merge dev-1 → main, lalu dev-3 → main; satukan `models/` dan skema SQL final; tambah `.env.example`, `Flask-WTF`, konversi `requirements.txt` ke UTF-8.
3. **Fase fitur (sesuai pembagian tim PRD bagian 11):**
   - Dev-1: lengkapi register/reset (setelah keputusan akun) + FR-03.
   - Dev-2: FR-04, FR-05, FR-06, FR-14, FR-15.
   - Dev-3: FR-07 s/d FR-13 (isi placeholder dengan logika + view).
4. **Fase lintas tim:** FR-16 (monitoring), tema hitam-putih (`static/`), seed data, pengujian.
5. **Fase akhir:** hosting + demo (kriteria keberhasilan PRD bagian 13).
