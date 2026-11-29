# DESIGN.md — KonsulIn

**Sistem Informasi Pengajuan dan Penjadwalan Konsultasi Akademik Mahasiswa Berbasis Web**  
Program Studi Ilmu Komputer · FMIPA Universitas Halu Oleo  
Panduan Desain Antarmuka, Sistem Desain (*Design System*), dan Standar Visual.

---

## 1. Filosofi dan Karakter Desain

KonsulIn mengusung tema visual **monokrom terstruktur (hitam, putih, dan spektrum abu-abu netral)** sesuai spesifikasi PRD Bagian 8.

### Karakter Visual:
- **Profesional & Akademis:** Memberikan impresi resmi, tertib, dan bersih sebagai media komunikasi formal antara mahasiswa dan dosen.
- **Minimalis & Fokus:** Mengurangi distraksi warna-warni berlebih agar informasi jadwal, status pengajuan, dan riwayat bimbingan menjadi fokus utama pengguna.
- **Modern & Fluid:** Menggunakan sudut membulat (*rounded corners*), elevasi bayangan lembut, tipografi berhierarki tegas, serta animasi mikro (*micro-interactions*) yang halus.

### Prinsip Desain:
1. **Monokrom Sebagai Identitas:** Warna dominan adalah hitam (`#0a0a0a`), putih (`#ffffff`), dan abu-abu. Warna aksen hanya digunakan secara terbatas pada status operasional (misalnya hijau redup untuk status sukses/diterima, merah untuk ditolak).
2. **Hierarki Berbasis Kontras:** Membedakan tingkatan informasi bukan lewat banyak warna, melainkan melalui ukuran font, ketebalan (*font weight*), dan kontras latar/permukaan (*surface elevation*).
3. **Sentuhan Gerak Halus (*Motion with Purpose*):** Setiap animasi bertujuan memberikan umpan balik (*feedback*) posisi, keterbacaan alur, atau kesan hidup (*lively*) tanpa memperlambat interaksi kerja.

---

## 2. Token Warna

### 2.1 Palet Monokrom Inti

| Token CSS | Hex | Contoh Pemakaian |
|---|---|---|
| `--black` | `#0a0a0a` | Navbar latar, tombol utama, teks judul utama, border kartu sorotan |
| `--black-soft` | `#141414` | Permukaan gelap alternatif, footer background |
| `--gray-900` | `#1f1f23` | Sidebar aplikasi gelap, kartu dark accent |
| `--gray-800` | `#2d2d34` | Hover tombol hitam, border gelap navbar |
| `--gray-700` | `#42424d` | Teks sekunder gelap, border chip gelap |
| `--gray-600` | `#5f5f6e` | Teks pendukung (*muted text*), kicker section |
| `--gray-500` | `#7d7d8f` | Label sekunder, ikon nonaktif, border putus-putus |
| `--gray-400` | `#a1a1b3` | Angka urutan pilar, nomor ID tiket, placeholder |
| `--gray-300` | `#c9c9d6` | Border input form, garis pemisah halus |
| `--gray-200` | `#e2e2ec` | Border kartu default, pemisah horizontal |
| `--gray-100` | `#f1f1f6` | Latar header tabel, latar mockup top-bar |
| `--gray-50` | `#f8f8fa` | Latar section selang-seling (*alternate background*), latar preview card |
| `--white` | `#ffffff` | Kartu putih, modal, latar halaman utama, teks di atas elemen hitam |

### 2.2 Warna Status Operasional (Fungsional Saja)

Status pengajuan konsultasi tetap berprinsip monokrom elegan dengan aksen titik indikator:

| Status Pengajuan | Latar Badge | Teks Badge | Aksen Titik | Keterangan |
|---|---|---|---|---|
| **Menunggu** | `#f8f8fa` | `#1f1f23` | `#f59e0b` (Amber) | Pengajuan baru terkirim, menunggu verifikasi dosen |
| **Diterima** | `#0a0a0a` | `#ffffff` | `#22c55e` (Hijau neon) | Dosen menyetujui jadwal konsultasi |
| **Ditolak** | `#fef2f2` | `#991b1b` | `#ef4444` (Merah) | Dosen berhalangan / topik belum sesuai |
| **Jadwal Alternatif** | `#f1f1f6` | `#1f1f23` | `#3b82f6` (Biru) | Dosen menawarkan opsi waktu pengganti |
| **Selesai** | `#e2e2ec` | `#42424d` | `#5f5f6e` (Abu-abu) | Sesi bimbingan telah dilaksanakan |
| **Dibatalkan** | `#f1f1f6` | `#7d7d8f` | `#a1a1b3` (Netral) | Dibatalkan sebelum direspons |

---

## 3. Tipografi

**Keluarga Font:** `Plus Jakarta Sans` (Google Fonts), didukung *system fallback* modern:
```css
--font-sans: "Plus Jakarta Sans", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
--font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
```

### Skala Tipografi:

| Peran Elemen | Ukuran Font | Berat (*Weight*) | Line-height | Letter-spacing |
|---|---|---|---|---|
| **Hero Display** | `clamp(2rem, 3.8vw, 3rem)` | 800 (Bold) | 1.15 | `-0.03em` |
| **Heading 1 (H1)** | 1.75rem – 2.2rem | 800 | 1.25 | `-0.02em` |
| **Heading 2 (H2)** | 1.4rem – 1.6rem | 700 | 1.3 | `-0.02em` |
| **Heading 3 (H3)** | 1.1rem – 1.25rem | 700 | 1.35 | `-0.01em` |
| **Body (Teks Utama)** | 0.95rem (15px) | 400 | 1.6 | normal |
| **Body Muted** | 0.88rem – 0.92rem | 400 | 1.55 | normal |
| **Label / Tombol** | 0.88rem – 0.95rem | 600 | 1.0 | `0.01em` |
| **Kicker / Eyebrow** | 0.78rem (12px) | 700 (Kapital) | 1.2 | `0.08em` |
| **Monospace (ID/Waktu)** | 0.75rem – 0.85rem | 600 / 700 | 1.2 | `0.02em` |

---

## 4. Spasi, Radius, dan Bayangan

### 4.1 Skala Spasi (Grid 4/8px)
`4px, 8px, 12px, 16px, 20px, 24px, 32px, 48px, 64px, 80px`
- Jarak antar kartu grid: `20px` (4 pilar), `24px` (3 peran), `16px` (5 alur).
- Padding dalam kartu: `24px` – `32px`.
- Padding vertikal section halaman: `72px` – `80px`.

### 4.2 Sudut Membulat (*Border Radius*)
| Token | Nilai | Penggunaan |
|---|---|---|
| `--radius-sm` | `6px` | Input form, ikon badge kecil, checkbox |
| `--radius-md` | `10px` | Tombol umum, kartu fitur, kartu tahapan alur |
| `--radius-lg` | `16px` | Kartu peran, kartu form auth, modal |
| `--radius-xl` | `24px` | Banner kotak CTA, panel besar |
| `--radius-full`| `9999px`| Tombol pil, pill status, avatar, badge peran |

### 4.3 Bayangan (*Elevation Shadows*)
Bayangan dirancang halus dengan warna hitam beropasitas rendah agar kartu terasa melayang alami di atas latar:
```css
--shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.05);
--shadow-md: 0 6px 16px -2px rgba(0, 0, 0, 0.06), 0 2px 6px -1px rgba(0, 0, 0, 0.04);
--shadow-lg: 0 16px 32px -4px rgba(0, 0, 0, 0.08), 0 4px 12px -2px rgba(0, 0, 0, 0.05);
```

---

## 5. Komponen Antarmuka

### 5.1 Tombol (*Buttons*)
- **`btn-primary`:** Latar hitam pekat (`#0a0a0a`), teks putih (`#ffffff`). Untuk aksi paling utama per halaman (misalnya *"Ajukan Konsultasi"*, *"Daftar Akun"*, *"Simpan Perubahan"*). Pada latar gelap (navbar/CTA), warnanya otomatis dibalik (latar putih, teks hitam).
- **`btn-outline`:** Latar transparan, border abu-abu (`#c9c9d6`), teks hitam. Untuk aksi sekunder (misalnya *"Masuk Sistem"*, *"Batal"*).
- **`btn-ghost`:** Tanpa border, teks abu-abu terang. Untuk tautan navbar atau aksi minimal.
- **Interaksi Hover:** Naik `-2px` (`transform: translateY(-2px)`) disertai elevasi bayangan `--shadow-md`.
- **Interaksi Klik (Active):** Membal lembut `transform: translateY(0) scale(0.98)`.

### 5.2 Kartu (*Cards*)
- Latar putih murni, border `1px solid var(--border-color)`, sudut membulat `--radius-md` atau `--radius-lg`.
- **Hover Micro-interaction:** Mengambang `-4px` hingga `-6px` ke atas, border berubah menjadi lebih tegas (`--black`), dan bayangan membesar lembut.

### 5.3 Formulir Input
- Ketinggian input `44px`, padding `10px 14px`, border `1.5px solid var(--gray-300)`.
- **Fokus (Focus State):** Border berubah ke warna hitam (`#0a0a0a`) dengan cincin sorotan transparan `box-shadow: 0 0 0 3px rgba(0, 0, 0, 0.08)`. Dilarang menggunakan outline peramban default yang pecah/biru kasar.

### 5.4 Navigasi Bar (Header)
- Warna hitam pekat (`#0a0a0a`), posisi `sticky top: 0`, batas bawah `1px solid var(--gray-800)`.
- Tautan menu memiliki efek garis bawah animasi (*animated underline*) yang meluncur dari kiri saat kursor diarahkan (*hover*).
- Menampilkan sapaan nama pengguna dan badge peran (*Mahasiswa / Dosen / Admin*) ketika pengguna sudah login.

---

## 6. Sistem Gerak & Animasi (*Motion System*)

Sistem animasi KonsulIn menggunakan kurva kecepatan *custom cubic-bezier*:
```css
--ease-smooth: cubic-bezier(0.2, 0.8, 0.2, 1);
```

### 6.1 Animasi Masuk Saat Halaman Dibuka (*Entrance*)
- **Hero Title & Content:** Menggunakan `@keyframes slideInLeft` dan `@keyframes fadeInUp` dengan jeda bertahap (*staggered delays: 0.1s, 0.2s, 0.3s, 0.4s*).
- **Kartu Mockup Hero:** Meluncur masuk dari kanan (`@keyframes slideInRight`) dengan durasi `0.9s`.

### 6.2 Animasi Mengambang (*Floating Motion*)
- Kartu pratinjau hero memiliki animasi mengambang lembut naik-turun `7px` selama siklus `6 detik` secara terus-menerus (`@keyframes floatMockup`).
- Animasi otomatis berhenti saat kursor menyentuh kartu (*hover pause*).
- Didukung efek *3D Tilt interaktif* via JavaScript yang merespons posisi mouse pengguna.

### 6.3 Animasi Menggulir (*Scroll Reveal*)
- Dikelola oleh script `static/js/main.js` memanfaatkan API standar peramban `IntersectionObserver`.
- Komponen diberi kelas dasar `.reveal-init` (tersembunyi `28px` di bawah, opasitas `0`).
- Saat komponen masuk ke viewport layar, ditambahkan kelas `.revealed` sehingga komponen meluncur mulus ke posisi akhir dengan durasi `0.65s`.
- Komponen dalam grid otomatis memiliki efek jeda berurutan (*staggered delay*).

### 6.4 Denyut Status (*Pulse Animation*)
- Titik indikator badge status memiliki animasi denyut nafas halus (`@keyframes pulseDot`) dengan siklus 1.8 – 2.0 detik untuk memberikan kesan bahwa sistem sedang aktif memantau jadwal secara *live*.

### 6.5 Aksesibilitas Gerak (*Reduced Motion*)
Sistem wajib mematuhi aturan standar aksesibilitas peramban pengguna:
```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}
```

---

## 7. Penerapan Halaman (*Page Implementations*)

| Halaman | Struktur & Komponen Kunci |
|---|---|
| **Beranda (Landing)** | Hero grid 2 kolom dengan kartu mockup, 4 kartu pilar bernomor, 3 kartu peran dengan fitur checklist, 5 langkah alur horizontal, dan banner CTA gelap. |
| **Login / Register / Reset** | Kartu form terpusat (`max-width: 460px` – `520px`) berlatar abu-abu lembut (`--gray-50`), tombol aksi lebar penuh, validasi input responsif. |
| **Dashboard Mahasiswa** | Banner profil mahasiswa (NIM & Angkatan), 4 kartu menu aksi cepat (Jadwal Dosen, Ajukan Konsultasi, Status Pengajuan, Riwayat Bimbingan). |
| **Dashboard Dosen** | Banner profil dosen (NIP & Bidang Keahlian), 4 kartu menu aksi (Kelola Jadwal, Pengajuan Masuk, Agenda Konsultasi, Riwayat Bimbingan). |
| **Dashboard Admin** | Banner administrator, 4 kartu modul pengelolaan (Data Mahasiswa, Data Dosen, Akun Pengguna, Log Aktivitas Sistem). |

---

## 8. Panduan Larangan Desain (*Don'ts*)

1. **Dilarang mencampur warna dekoratif lain:** Jangan gunakan warna merah muda, ungu, oranye terang, atau gradien mencolok selain spektrum hitam, putih, dan abu-abu.
2. **Dilarang menggunakan sudut siku tajam (0px):** Seluruh kartu dan tombol wajib memiliki kelengkungan minimal `--radius-sm` (6px) hingga `--radius-lg` (16px).
3. **Dilarang menggunakan bayangan hitam pekat (*pure black shadow*):** Bayangan kartu harus lembut dan menggunakan opasitas rendah (`rgba(0,0,0,0.05)` hingga `0.08)`).
4. **Dilarang membuat animasi berulang tanpa henti pada teks:** Teks judul dan deskripsi yang sedang dibaca pengguna tidak boleh bergerak secara repetitif. Animasi mengambang hanya diperkenankan pada elemen grafis/mockup.
5. **Dilarang menggunakan singkatan yang tidak umum:** Gunakan bahasa Indonesia baku dan komunikatif (*"Masuk"*, bukan *"Sign in"*; *"Daftar"*, bukan *"Register Now"*).
