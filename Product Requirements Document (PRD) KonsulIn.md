# Product Requirements Document (PRD): KonsulIn

*Sistem Informasi Pengajuan dan Penjadwalan Konsultasi Akademik Mahasiswa Berbasis Web*

Proyek Mata Kuliah Rekayasa Perangkat Lunak · Program Studi Ilmu Komputer, FMIPA, Universitas Halu Oleo · Kelompok 1 (5 anggota)

> Catatan: PRD ini disusun dari presentasi kelompok. Bagian yang bersumber langsung dari PPT ditulis apa adanya. Bagian yang tidak ada di PPT (misalnya kebutuhan non-fungsional, metrik keberhasilan, dan rincian aturan bisnis) ditandai **\[Usulan\]** agar bisa ditinjau dan disetujui tim.

## 1. Ringkasan Produk

KonsulIn adalah aplikasi web yang membantu mahasiswa mengajukan, menjadwalkan, dan memantau konsultasi akademik dengan dosen, serta mencatat riwayat konsultasi secara terpusat. Sistem melayani tiga peran: Mahasiswa, Dosen, dan Admin.

Tagline: *Membantu proses konsultasi akademik menjadi lebih teratur, mudah, dan terpusat.*

## 2. Latar Belakang dan Masalah

Konsultasi akademik adalah ruang komunikasi antara mahasiswa dan dosen untuk arahan studi dan pendampingan. Saat ini prosesnya belum tertata, dengan empat masalah utama:

- **Jadwal dosen sulit diketahui.** Informasi jadwal tidak mudah diakses, sehingga mahasiswa harus bertanya lebih dulu.
- **Pengajuan tidak terorganisasi.** Permintaan konsultasi tidak tercatat rapi.
- **Riwayat tidak terpusat.** Catatan konsultasi tersebar dan tidak tersimpan di satu tempat.
- **Status sulit dipantau.** Mahasiswa sulit mengetahui tindak lanjut dari pengajuan yang sudah dikirim.

Akibatnya, proses konsultasi akademik kurang efisien bagi mahasiswa maupun dosen.

## 3. Tujuan dan Ruang Lingkup

### 3.1 Tujuan

Mempermudah proses konsultasi akademik di Program Studi Ilmu Komputer FMIPA UHO.

### 3.2 Solusi

| Pilar | Deskripsi |
| --- | --- |
| Pengajuan | Mahasiswa mengajukan konsultasi secara daring |
| Penjadwalan | Jadwal dosen tersedia dan jelas |
| Pemantauan status | Status pengajuan dapat dilihat mahasiswa |
| Pencatatan riwayat | Riwayat konsultasi tersimpan |

### 3.3 Dalam Ruang Lingkup

- Tiga peran pengguna: Mahasiswa, Dosen, Admin
- Lingkup pengguna: Program Studi Ilmu Komputer FMIPA UHO
- Lima modul fungsional (lihat bagian 6)

### 3.4 Di Luar Ruang Lingkup

- Video conference
- Pengelolaan nilai
- Penggantian sistem akademik universitas

## 4. Pengguna dan Peran

| Peran | Kemampuan utama |
| --- | --- |
| Mahasiswa | Melihat dosen dan jadwal; mengajukan konsultasi; memantau status; melihat riwayat |
| Dosen | Mengatur jadwal; menerima atau menolak pengajuan; memberi jadwal alternatif; melihat riwayat |
| Admin | Mengelola data mahasiswa dan dosen; mengelola akun; memantau aktivitas sistem |

## 5. Alur Sistem Utama

1. Mahasiswa login.
2. Mahasiswa memilih dosen dan jadwal.
3. Mahasiswa mengirim pengajuan.
4. Dosen memberikan respons: **Terima**, **Tolak**, atau **Jadwal alternatif**.
5. Mahasiswa melihat status dan riwayat konsultasi.

## 6. Kebutuhan Fungsional

PPT menyebut 16 kebutuhan fungsional dalam 5 modul, tetapi daftar rincinya tidak ditampilkan. Penomoran FR di bawah ini **\[Usulan\]**, dipetakan dari nama modul dan 15 use case (UC) pada diagram, dan perlu disesuaikan dengan dokumen kebutuhan tim.

### Modul 1: Autentikasi dan Akun

| ID | Kebutuhan | Peran | UC |
| --- | --- | --- | --- |
| FR-01 | Pengguna dapat login | Semua | UC-01 |
| FR-02 | Pengguna dapat logout | Semua | UC-15 |
| FR-03 | Admin dapat mengelola akun pengguna | Admin | UC-13 |

### Modul 2: Informasi Dosen dan Jadwal

| ID | Kebutuhan | Peran | UC |
| --- | --- | --- | --- |
| FR-04 | Mahasiswa dapat melihat daftar dan informasi dosen | Mahasiswa | UC-02 |
| FR-05 | Mahasiswa dapat melihat jadwal dosen | Mahasiswa | UC-03 |
| FR-06 | Dosen dapat mengelola jadwal konsultasinya | Dosen | UC-06 |

### Modul 3: Pengajuan dan Pengelolaan Konsultasi

| ID | Kebutuhan | Peran | UC |
| --- | --- | --- | --- |
| FR-07 | Mahasiswa dapat mengajukan konsultasi (pilih dosen, pilih jadwal, isi topik) | Mahasiswa | UC-04 |
| FR-08 | Dosen dapat melihat pengajuan konsultasi yang masuk | Dosen | UC-07 |
| FR-09 | Dosen dapat menerima atau menolak pengajuan | Dosen | UC-08 |
| FR-10 | Dosen dapat memberikan jadwal alternatif | Dosen | UC-09 |

### Modul 4: Notifikasi dan Riwayat

| ID | Kebutuhan | Peran | UC |
| --- | --- | --- | --- |
| FR-11 | Sistem menampilkan notifikasi terkait pengajuan | Mahasiswa, Dosen | — |
| FR-12 | Mahasiswa dapat melihat status pengajuan | Mahasiswa | UC-05 |
| FR-13 | Mahasiswa dan Dosen dapat melihat riwayat konsultasi | Mahasiswa, Dosen | UC-10 |

### Modul 5: Administrasi Sistem

| ID | Kebutuhan | Peran | UC |
| --- | --- | --- | --- |
| FR-14 | Admin dapat mengelola data mahasiswa | Admin | UC-11 |
| FR-15 | Admin dapat mengelola data dosen | Admin | UC-12 |
| FR-16 | Admin dapat memantau aktivitas sistem | Admin | UC-14 |

## 7. Aturan Bisnis dan Status Pengajuan **\[Usulan\]**

PPT menunjukkan tiga respons dosen (Terima, Tolak, Jadwal alternatif). Model status berikut diusulkan agar pemantauan status (FR-12) konsisten:

| Status | Arti | Dipicu oleh |
| --- | --- | --- |
| Menunggu | Pengajuan terkirim, belum direspons | Mahasiswa mengirim pengajuan |
| Diterima | Dosen menyetujui jadwal yang diajukan | Dosen |
| Ditolak | Dosen menolak pengajuan | Dosen |
| Jadwal alternatif | Dosen mengusulkan jadwal lain | Dosen |

Hal yang perlu diputuskan tim: apakah mahasiswa dapat menerima atau menolak jadwal alternatif, dan apakah pengajuan boleh dibatalkan sebelum direspons.

## 8. Rancangan Antarmuka

Mockup di PPT menetapkan gaya visual **hitam putih yang konsisten untuk semua peran**. Layar yang sudah dirancang:

| Layar | Isi utama |
| --- | --- |
| Login | Username, password, tombol Masuk |
| Dashboard Mahasiswa | Menu Dosen, Jadwal, Status, Riwayat Konsultasi |
| Form Pengajuan Konsultasi | Pilih Dosen, Pilih Jadwal, Topik Konsultasi, Kirim Pengajuan |
| Dashboard Dosen | Pengajuan masuk dengan aksi Terima/Tolak, Jadwal Konsultasi |
| Dashboard Admin | Menu Mhs, Dosen, Akun, Log |

## 9. Kebutuhan Non-Fungsional **\[Usulan\]**

PPT tidak memuat bagian ini. Poin berikut adalah usulan awal yang masuk akal untuk aplikasi web akademik:

- **Keamanan:** kata sandi disimpan dalam bentuk hash; akses halaman dibatasi sesuai peran.
- **Kegunaan:** antarmuka konsisten dan dapat dipakai di peramban desktop modern; idealnya responsif untuk layar ponsel.
- **Keandalan:** data pengajuan dan riwayat tidak hilang saat terjadi kesalahan; ada pencadangan basis data.
- **Kinerja:** halaman utama dimuat dalam waktu wajar untuk jumlah pengguna satu program studi.
- **Keterlacakan:** aktivitas penting tercatat di log yang dapat dilihat Admin (mendukung FR-16).

## 10. Arsitektur dan Teknologi

| Komponen | Teknologi |
| --- | --- |
| Frontend | HTML, CSS, JavaScript |
| Backend | Python Flask |
| Database | MySQL |
| Lingkungan database lokal | Laragon |
| Version control | Git dan GitHub |
| IDE | Visual Studio Code |

Struktur proyek yang direncanakan:

```
KonsulIn/
├─ app.py            # aplikasi utama
├─ config.py         # konfigurasi
├─ models/           # model data
├─ routes/           # rute dan logika
├─ templates/        # tampilan HTML
├─ static/           # CSS dan JavaScript
└─ requirements.txt  # daftar dependensi
```

## 11. Tim dan Pembagian Tugas

| Peran tim | Tanggung jawab |
| --- | --- |
| Scrum Master | Koordinasi, pengelolaan repository, integrasi, pemantauan progres |
| Product Owner | Kebutuhan, validasi fitur |
| Developer 1 | Autentikasi, pengelolaan akun, data pengguna |
| Developer 2 | Informasi dosen, jadwal, administrasi |
| Developer 3 | Pengajuan konsultasi, respons dosen, notifikasi, riwayat |

## 12. Status Proyek dan Roadmap

### 12.1 Status Saat Ini

**Sudah dikonfirmasi:**

- Repository GitHub telah dibuat
- Struktur awal proyek telah disiapkan
- Commit awal telah dilakukan
- Branch pengembangan telah dibuat
- Flask berhasil dijalankan secara lokal
- Koneksi database lokal telah diuji

**Dalam pengembangan:** autentikasi dan akun; informasi dosen dan jadwal; pengajuan dan respons dosen; notifikasi dan riwayat; administrasi sistem.

Sistem belum dihosting dan fitur utama masih dalam tahap pengembangan.

### 12.2 Tahapan Pengembangan

| Tahap | Kegiatan | Status |
| --- | --- | --- |
| 1. Analisis Kebutuhan | Menyusun 16 kebutuhan fungsional | Selesai |
| 2. Perancangan | Use case dan rancangan antarmuka | Selesai |
| 3. Implementasi | Pengembangan fitur dengan Flask | Sedang berjalan |
| 4. Pengujian dan Hosting | Uji sistem dan demo akhir | Belum dimulai |

### 12.3 Langkah Selanjutnya

1. Pengembangan fitur: membangun fitur utama (sedang berjalan)
2. Integrasi: menyatukan seluruh modul
3. Pengujian: menguji alur sistem
4. Perbaikan: memperbaiki kendala
5. Hosting dan demo akhir: sistem siap didemokan

## 13. Kriteria Keberhasilan **\[Usulan\]**

- Seluruh 16 kebutuhan fungsional berjalan pada demo akhir.
- Alur utama (login sampai melihat status dan riwayat) dapat dijalankan dari awal sampai akhir tanpa kesalahan.
- Tiga peran pengguna hanya dapat mengakses fitur yang sesuai perannya.
- Sistem berhasil dihosting dan dapat diakses saat demo.

## 14. Risiko dan Pertanyaan Terbuka

| Item | Catatan |
| --- | --- |
| Daftar 16 FR belum rinci di PPT | Perlu disamakan dengan dokumen kebutuhan tim |
| Mekanisme notifikasi | Belum ditentukan: di dalam aplikasi saja, atau juga email/WhatsApp |
| Penanganan bentrok jadwal | Belum ada aturan jika dua mahasiswa memilih slot yang sama |
| Registrasi akun | Akun dikelola Admin; belum jelas apakah mahasiswa bisa mendaftar sendiri |
| Hosting | Platform hosting belum dipilih |
| Waktu bersisa | Tahap integrasi, pengujian, dan hosting masih menunggu implementasi selesai |
