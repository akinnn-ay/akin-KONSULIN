-- ============================================================================
-- KonsulIn — Dump Database Awal (Skema 9 Tabel + Akun Demo + 88 Slot Jadwal)
-- Kompatibel dengan MySQL 8 (Laragon / XAMPP) & MariaDB.
--
-- Akun demo bawaan:
--   - Admin     : admin@konsulin.com     / admin123
--   - Dosen     : dosen@konsulin.com     / dosen123
--   - Mahasiswa : mahasiswa@konsulin.com / mahasiswa123
--   - 16 Dosen CSV lainnya (*@uho.ac.id) / dosen123
-- ============================================================================

SET NAMES utf8mb4;
SET TIME_ZONE = '+00:00';
SET FOREIGN_KEY_CHECKS = 0;

-- Struktur Tabel

DROP TABLE IF EXISTS `admin`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `admin` (
  `id_user` bigint(20) unsigned NOT NULL,
  PRIMARY KEY (`id_user`),
  CONSTRAINT `fk_admin_id_user` FOREIGN KEY (`id_user`) REFERENCES `users` (`id_user`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SET character_set_client = @saved_cs_client;
DROP TABLE IF EXISTS `aktivitas_sistem`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `aktivitas_sistem` (
  `id_aktivitas` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `id_user` bigint(20) unsigned DEFAULT NULL,
  `tipe_aktivitas` enum('autentikasi','kelola_mahasiswa','kelola_dosen','kelola_akun','konsultasi','sistem') NOT NULL,
  `aksi` varchar(50) NOT NULL,
  `deskripsi` text DEFAULT NULL,
  `alamat_ip` varchar(45) DEFAULT NULL,
  `user_agent` varchar(255) DEFAULT NULL,
  `dibuat_pada` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_aktivitas`),
  KEY `id_user` (`id_user`),
  CONSTRAINT `fk_aktivitas_sistem_id_user` FOREIGN KEY (`id_user`) REFERENCES `users` (`id_user`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SET character_set_client = @saved_cs_client;
DROP TABLE IF EXISTS `dosen`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `dosen` (
  `id_user` bigint(20) unsigned NOT NULL,
  `nip` varchar(30) NOT NULL,
  `bidang_keahlian` varchar(150) DEFAULT NULL,
  PRIMARY KEY (`id_user`),
  UNIQUE KEY `nip` (`nip`),
  CONSTRAINT `fk_dosen_id_user` FOREIGN KEY (`id_user`) REFERENCES `users` (`id_user`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SET character_set_client = @saved_cs_client;
DROP TABLE IF EXISTS `jadwal`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `jadwal` (
  `id_jadwal` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `id_dosen` bigint(20) unsigned NOT NULL,
  `tanggal` date NOT NULL,
  `jam_mulai` time NOT NULL,
  `jam_selesai` time NOT NULL,
  `lokasi` varchar(150) NOT NULL,
  `status_jadwal` enum('tersedia','terisi','nonaktif') NOT NULL DEFAULT 'tersedia',
  `catatan` text DEFAULT NULL,
  `dibuat_pada` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_jadwal`),
  UNIQUE KEY `uq_slot_dosen` (`id_dosen`,`tanggal`,`jam_mulai`,`jam_selesai`),
  KEY `idx_jadwal_dosen_tanggal` (`id_dosen`,`tanggal`),
  CONSTRAINT `fk_jadwal_id_dosen` FOREIGN KEY (`id_dosen`) REFERENCES `dosen` (`id_user`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SET character_set_client = @saved_cs_client;
DROP TABLE IF EXISTS `mahasiswa`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `mahasiswa` (
  `id_user` bigint(20) unsigned NOT NULL,
  `nim` varchar(30) NOT NULL,
  `angkatan` year NOT NULL,
  `id_dosen_pa` bigint(20) unsigned DEFAULT NULL,
  PRIMARY KEY (`id_user`),
  UNIQUE KEY `nim` (`nim`),
  KEY `id_dosen_pa` (`id_dosen_pa`),
  CONSTRAINT `fk_mahasiswa_id_user` FOREIGN KEY (`id_user`) REFERENCES `users` (`id_user`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_mahasiswa_id_dosen_pa` FOREIGN KEY (`id_dosen_pa`) REFERENCES `dosen` (`id_user`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SET character_set_client = @saved_cs_client;
DROP TABLE IF EXISTS `notifikasi`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `notifikasi` (
  `id_notifikasi` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `id_user` bigint(20) unsigned NOT NULL,
  `id_pengajuan` bigint(20) unsigned DEFAULT NULL,
  `judul` varchar(150) NOT NULL,
  `pesan` text NOT NULL,
  `tautan` varchar(255) DEFAULT NULL,
  `sudah_dibaca` tinyint(1) NOT NULL DEFAULT 0,
  `dibuat_pada` timestamp NOT NULL DEFAULT current_timestamp(),
  `dibaca_pada` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id_notifikasi`),
  KEY `id_pengajuan` (`id_pengajuan`),
  KEY `idx_notifikasi_user_dibaca` (`id_user`,`sudah_dibaca`),
  CONSTRAINT `fk_notifikasi_id_user` FOREIGN KEY (`id_user`) REFERENCES `users` (`id_user`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_notifikasi_id_pengajuan` FOREIGN KEY (`id_pengajuan`) REFERENCES `pengajuan_konsultasi` (`id_pengajuan`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SET character_set_client = @saved_cs_client;
DROP TABLE IF EXISTS `pengajuan_konsultasi`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `pengajuan_konsultasi` (
  `id_pengajuan` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `id_mahasiswa` bigint(20) unsigned NOT NULL,
  `id_jadwal` bigint(20) unsigned NOT NULL,
  `topik` varchar(200) NOT NULL,
  `keterangan` text DEFAULT NULL,
  `status_pengajuan` enum('menunggu','diterima','ditolak','menunggu_konfirmasi_alternatif','selesai','dibatalkan') NOT NULL DEFAULT 'menunggu',
  `jadwal_alternatif` text DEFAULT NULL,
  `catatan_dosen` text DEFAULT NULL,
  `dibuat_pada` timestamp NOT NULL DEFAULT current_timestamp(),
  `direspons_pada` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id_pengajuan`),
  KEY `idx_pengajuan_mahasiswa` (`id_mahasiswa`),
  KEY `idx_pengajuan_jadwal` (`id_jadwal`),
  CONSTRAINT `fk_pengajuan_konsultasi_id_mahasiswa` FOREIGN KEY (`id_mahasiswa`) REFERENCES `mahasiswa` (`id_user`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_pengajuan_konsultasi_id_jadwal` FOREIGN KEY (`id_jadwal`) REFERENCES `jadwal` (`id_jadwal`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SET character_set_client = @saved_cs_client;
DROP TABLE IF EXISTS `riwayat_konsultasi`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `riwayat_konsultasi` (
  `id_riwayat` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `id_pengajuan` bigint(20) unsigned NOT NULL,
  `catatan_hasil` text DEFAULT NULL,
  `tindak_lanjut` text DEFAULT NULL,
  `waktu_selesai` timestamp NOT NULL DEFAULT current_timestamp(),
  `diperbarui_pada` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_riwayat`),
  UNIQUE KEY `id_pengajuan` (`id_pengajuan`),
  CONSTRAINT `fk_riwayat_konsultasi_id_pengajuan` FOREIGN KEY (`id_pengajuan`) REFERENCES `pengajuan_konsultasi` (`id_pengajuan`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SET character_set_client = @saved_cs_client;
DROP TABLE IF EXISTS `users`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `users` (
  `id_user` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `nama` varchar(100) NOT NULL,
  `email` varchar(120) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `role` enum('mahasiswa','dosen','admin') NOT NULL,
  `status_akun` enum('aktif','nonaktif') NOT NULL DEFAULT 'aktif',
  `dibuat_pada` timestamp NOT NULL DEFAULT current_timestamp(),
  `diperbarui_pada` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id_user`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SET character_set_client = @saved_cs_client;

-- Data Demo Awal

-- Data tabel `users`
SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
INSERT INTO `users` (`id_user`, `nama`, `email`, `password_hash`, `role`, `status_akun`, `dibuat_pada`, `diperbarui_pada`) VALUES (1,'Administrator KonsulIn','admin@konsulin.com','scrypt:32768:8:1$l7tgxjeL9YQAj9eb$0b7c0ff6f4dca41f08f2d9c90ff6e496b4e9ff1601e0278906041692d95d574489686b13a67e5c22f53592a137725f3f91b11e31835b530a15b338e5f41889ff','admin','aktif','2026-11-29 15:59:52','2026-11-29 15:59:52'),
(2,'Dr. Ilham Julian Efendi, S.T., M.T.','dosen@konsulin.com','scrypt:32768:8:1$ngWOg0lbNQkDbOYR$85c860fcfea4d1a913ff881e6374eb1519527b856f6c60dfce49ae94647452443594badfa8418180063fecb35f0eb7a116d80bf93e3ae37583a12a2d6eb52555','dosen','aktif','2026-11-29 15:59:52','2026-11-29 15:59:52'),
(3,'Muh Fikri Ar Rayyan','mahasiswa@konsulin.com','scrypt:32768:8:1$ZzgRj7R9Gf6PCELa$abb40152ff96cad55e5b38bf3a11d7860725877b7fe53d22058056324f758b85f0cc501892453f9751f5e536aac0ca42c4c30f4c054b1732ae09a39e556c2d7a','mahasiswa','aktif','2026-11-29 15:59:52','2026-11-29 15:59:52'),
(5,'Muhammad Riansyah Tohamba','muhammad.riansyah@uho.ac.id','scrypt:32768:8:1$MhUuwkShVYR4tE6b$eb2525fe4365f95d83b66cf8cd226f3baeb7da9292087eeb38590575f9b68be06b6cfb5e9c9a66c2ac8eb9be54172730ff14cc21a0f038489034d22884709062','dosen','aktif','2026-11-29 16:32:25','2026-11-29 16:32:25'),
(6,'Budi Wijaya Rauf','budi.wijaya@uho.ac.id','scrypt:32768:8:1$5elXyxxyAqXI1zkY$9029887b07cb873bbcd97bad90cb5ff396bfb47d114392c8389d178b2ad69b3b5d0ec7c997504043c2b403bb7ee7c611987142554def24b6a860a98ca9b771e2','dosen','aktif','2026-11-29 16:32:25','2026-11-29 16:32:25'),
(7,'La Surimi','la.surimi@uho.ac.id','scrypt:32768:8:1$t3z1MK8I95R15Mtd$f72712150260acaafacfc28e00d99a9b1b937795d024c4bf85bc8693e49dce3efcff067c271d4ce80af8338374b42f83935247a58e47a9ecbde252d01367b11a','dosen','aktif','2026-11-29 16:32:25','2026-11-29 16:32:25'),
(8,'Ir. Subardin','subardin@uho.ac.id','scrypt:32768:8:1$Mfl4vGjXdcFozcgG$ef1cceef61575ce7345c1eb35a38ccb59f86d5664a26a87cf70a0eaa07ba98682f52bcc7b9dba7adf22e340acf3bd3a822d6f08451227ae868099f40fbf86c32','dosen','aktif','2026-11-29 16:32:25','2026-11-29 16:32:25'),
(9,'Gusti Arviana Rahman','gusti.arviana@uho.ac.id','scrypt:32768:8:1$n1HRWqYwyORqBzwh$4ee6ab342c5cc0c87e9136c59de0166de7e679dd7f7440dc9b9d13f1d9b311c188b350307787fdc8b88835f59d9bafd483be0df824bdd475ac02dc091b740989','dosen','aktif','2026-11-29 16:32:25','2026-11-29 16:32:25'),
(10,'Bambang Pramono','bambang.pramono@uho.ac.id','scrypt:32768:8:1$GrYXNRm3YjQZ0Vbt$16689bb295b1a4fba5b52b8569bbbd5845de4d7b6f83416aab1840e85f22eb1cb13eb5c5c9d7efc1adbe784616da352179f402229739ca9773cf601f6b376c4a','dosen','aktif','2026-11-29 16:32:25','2026-11-29 16:32:25'),
(11,'Gunawan','gunawan@uho.ac.id','scrypt:32768:8:1$3Rd8GNJ64mXunb5h$8488c33adb9ce448cd2fd36ed07e91ea435264cdde495efbfb4009682e6b6ce9df433b129df5827ccb7b2d5730df12b99e84a91690c8835f26dbf051d9e55e3d','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(12,'Ferdinand Murni Hamundu','ferdinand.murni@uho.ac.id','scrypt:32768:8:1$Y3J57kBCZ0yMtAaK$13d40e2907ec8ac035b372ada83a73b461563ec6af5efdd67ce916ee54d090f43199f682348a51203cbcb69b6eecd4a19409c989915dd48dd59544bd3f628aab','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(13,'Dr. Andi Tenriawaru','andi.tenriawaru@uho.ac.id','scrypt:32768:8:1$0cnilTO2BK1Jptu5$39ba195dbf802b20817d9cdc718ee65786d500de8315c1f6e45c3ce994738af4e6301ce99713a46a2a2def7751f1c713c6291c2679c642b428efc61cf2c1508e','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(14,'Rifa\'atus Shalihah','rifa.atus@uho.ac.id','scrypt:32768:8:1$Z88XhpRBZMvW5W3L$6ad6317ce6066f2fa066980b8f35c8efba95af0fadeabd723273b095b6b03ed8af2d4d9fba297f43ec0565ed6a7007b5f50b42fd09f1880c1c6fff5be6ab69ab','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(15,'Dr. Lisnawati Rusmin','lisnawati.rusmin@uho.ac.id','scrypt:32768:8:1$YoJdDgrF67ZpfJln$a2ac96aba9099058dc4e07037346d1d1e493fb3f77ab3787e2e1c2028c732314d6530bc5325224763f265bcf43301041ec691792cadb20177da886ee6b67b3d6','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(16,'Arga Wiradarma','arga.wiradarma@uho.ac.id','scrypt:32768:8:1$nce0ZQeONJ6f6HpI$cc028f3292ce21aca39e277a9460fc46f2bceb2403dee7706c97383c34737266e0bd360d0fa2f9cc27000853f15b1f0970759d527b5e049c803dd93381c7200e','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(17,'Muhammad Arfan','muhammad.arfan@uho.ac.id','scrypt:32768:8:1$wOzxQpjzYTi5AV6q$3d7d6f8eed67024d881d591247b3be85fe980669cdc56e4bee25ad2f27b837605f988c2de0e41f509e71352c80771c9303618bcf9a9d993da051469bffca7674','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(18,'Harmin','harmin@uho.ac.id','scrypt:32768:8:1$WF6H4tJusgRUT9OP$5a22766978872fcb72fb83583853b43369462ea877734287bfed5f01390924a275d6ec092d2a304548506e9b5bafb48465ed9448ed5be159b63ed0e2529d97a5','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(19,'Drs. Laode Saidi','laode.saidi@uho.ac.id','scrypt:32768:8:1$atrcE9RFHR85SbmJ$d2bd2e9dbe3935eb429473e5a1864b1baa3a6ee2109ea3d09893dd944be29e37b5798fd033a323983e52a9a42788c7e23896456e62c50f026ebce0169717417f','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26'),
(20,'Ali Mustopa','ali.mustopa@uho.ac.id','scrypt:32768:8:1$EjuQxx4RbUrBpHuE$7777511c43bcbd2fa95612f5c9d7d08af47512c6ff805e9dc8057f7d2334acfb1698bba4f98bee2e46a36b880db4e6c499dc83f65db55e4b7a1c73eda7fec148','dosen','aktif','2026-11-29 16:32:26','2026-11-29 16:32:26');
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;

-- Data tabel `admin`
SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
INSERT INTO `admin` (`id_user`) VALUES (1);
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;

-- Data tabel `dosen`
SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
INSERT INTO `dosen` (`id_user`, `nip`, `bidang_keahlian`) VALUES (2,'198507152010121001','Rekayasa Perangkat Lunak'),
(5,'DUMMY-NIP-002','Pengolahan Citra Digital'),
(6,'DUMMY-NIP-013','Pengolahan Citra Digital'),
(7,'DUMMY-NIP-005','Jaringan Komputer Lanjut'),
(8,'DUMMY-NIP-004','Big Data'),
(9,'DUMMY-NIP-016','Big Data'),
(10,'DUMMY-NIP-017','Pemrograman Seluler'),
(11,'DUMMY-NIP-001','Internet of Things'),
(12,'DUMMY-NIP-006','Manajemen Proyek Teknologi Informasi'),
(13,'DUMMY-NIP-014','Sistem Pakar'),
(14,'DUMMY-NIP-003','Ilmu Komputer & Informatika'),
(15,'DUMMY-NIP-007','Ilmu Komputer & Informatika'),
(16,'DUMMY-NIP-008','Ilmu Komputer & Informatika'),
(17,'DUMMY-NIP-009','Ilmu Komputer & Informatika'),
(18,'DUMMY-NIP-010','Ilmu Komputer & Informatika'),
(19,'DUMMY-NIP-011','Ilmu Komputer & Informatika'),
(20,'DUMMY-NIP-012','Ilmu Komputer & Informatika');
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;

-- Data tabel `mahasiswa`
SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
INSERT INTO `mahasiswa` (`id_user`, `nim`, `angkatan`, `id_dosen_pa`) VALUES (3,'F1G121001',2023,2);
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;

-- Data tabel `jadwal`
SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
INSERT INTO `jadwal` (`id_jadwal`, `id_dosen`, `tanggal`, `jam_mulai`, `jam_selesai`, `lokasi`, `status_jadwal`, `catatan`, `dibuat_pada`) VALUES (1,5,'2026-11-06','10:00:00','12:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Pengolahan Citra Digital | Kelas: Angkatan 2024 | Dosen: Muhammad Riansyah Tohamba | Mata kuliah Angkatan 2024','2026-11-29 16:32:25'),
(2,6,'2026-11-06','10:00:00','12:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Pengolahan Citra Digital | Kelas: Angkatan 2024 | Dosen: Budi Wijaya Rauf | Mata kuliah Angkatan 2024','2026-11-29 16:32:25'),
(3,5,'2026-11-26','15:00:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Komputasi Paralel dan Terdistribusi | Kelas: Angkatan 2024 | Dosen: Muhammad Riansyah Tohamba | Mata kuliah Angkatan 2024','2026-11-29 16:32:25'),
(4,2,'2026-11-03','07:30:00','10:00:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Data Science | Kelas: Peminatan AI | Dosen: Ilham Julian Efendi | Mata kuliah Angkatan 2024','2026-11-29 16:32:25'),
(5,6,'2026-11-16','10:00:00','12:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Data Mining | Kelas: Peminatan SI | Dosen: Budi Wijaya Rauf | Mata kuliah Angkatan 2024','2026-11-29 16:32:25'),
(6,7,'2026-11-17','15:30:00','17:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Jaringan Komputer Lanjut | Kelas: Peminatan Jaringan | Dosen: La Surimi | Mata kuliah Angkatan 2024','2026-11-29 16:32:25'),
(7,8,'2026-11-13','19:00:00','21:30:00','Online via Zoom','tersedia','Big Data | Kelas: Gabung | Dosen: Ir. Subardin | Mata kuliah Angkatan 2024; jam selesai 21:30 merupakan asumsi karena tidak dicantumkan','2026-11-29 16:32:25'),
(8,9,'2026-11-13','19:00:00','21:30:00','Online via Zoom','tersedia','Big Data | Kelas: Gabung | Dosen: Gusti Arviana Rahman | Mata kuliah Angkatan 2024; jam selesai 21:30 merupakan asumsi karena tidak dicantumkan','2026-11-29 16:32:25'),
(9,2,'2026-11-04','07:30:00','10:00:00','Fakultas Teknik - Lab. Software Engineer','tersedia','Pemrograman Seluler | Kelas: Peminatan SI | Dosen: Ilham Julian Efendi | Mata kuliah Angkatan 2024','2026-11-29 16:32:25'),
(10,10,'2026-11-04','07:30:00','10:00:00','Fakultas Teknik - Lab. Software Engineer','tersedia','Pemrograman Seluler | Kelas: Peminatan SI | Dosen: Bambang Pramono | Mata kuliah Angkatan 2024','2026-11-29 16:32:25'),
(11,11,'2026-11-30','13:00:00','15:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Internet of Things | Kelas: Gabung | Dosen: Gunawan | Mata kuliah Angkatan 2024','2026-11-29 16:32:26'),
(12,12,'2026-11-09','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Manajemen Proyek Teknologi Informasi | Kelas: Gabung | Dosen: Ferdinand Murni Hamundu | Mata kuliah Angkatan 2024','2026-11-29 16:32:26'),
(13,13,'2026-11-13','07:00:00','10:00:00','Gedung B Lt. 1 - F1.1.03','tersedia','Sistem Pakar | Kelas: Peminatan AI | Dosen: Dr. Andi Tenriawaru | Mata kuliah Angkatan 2024; jadwal masih akan diubah','2026-11-29 16:32:26'),
(14,14,'2026-11-10','08:00:00','10:00:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Jadwal dummy acak | Dosen: Rifa\'atus Shalihah | Perlu konfirmasi','2026-11-29 16:32:26'),
(15,15,'2026-11-30','13:00:00','16:00:00','Gedung B Lt. 1 - F1.1.03','tersedia','Jadwal dummy acak | Dosen: Dr. Lisnawati Rusmin | Perlu konfirmasi','2026-11-29 16:32:26'),
(16,16,'2026-11-30','13:00:00','15:00:00','Online via Zoom','tersedia','Jadwal dummy acak | Dosen: Arga Wiradarma | Perlu konfirmasi','2026-11-29 16:32:26'),
(17,17,'2026-11-04','13:00:00','15:00:00','Statistika 2','tersedia','Jadwal dummy acak | Dosen: Muhammad Arfan | Perlu konfirmasi','2026-11-29 16:32:26'),
(18,18,'2026-11-26','08:00:00','11:00:00','Statistika 2','tersedia','Jadwal dummy acak | Dosen: Harmin | Perlu konfirmasi','2026-11-29 16:32:26'),
(19,19,'2026-11-04','08:00:00','10:00:00','Gedung B Lt. 1 - F1.1.03','tersedia','Jadwal dummy acak | Dosen: Drs. Laode Saidi | Perlu konfirmasi','2026-11-29 16:32:26'),
(20,20,'2026-11-16','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Jadwal dummy acak | Dosen: Ali Mustopa | Perlu konfirmasi','2026-11-29 16:32:26'),
(22,20,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(23,20,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(24,20,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(25,20,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29'),
(26,16,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(27,16,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(28,16,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(29,16,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29'),
(30,10,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(31,10,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(32,10,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(33,10,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29'),
(34,6,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(35,6,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(36,6,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(37,6,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29'),
(38,13,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(39,13,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(40,13,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(41,13,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29'),
(42,2,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(43,2,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(44,2,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(45,2,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29'),
(46,15,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(47,15,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(48,15,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(49,15,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29'),
(50,19,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(51,19,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(52,19,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(53,19,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29'),
(54,12,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(55,12,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(56,12,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(57,12,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29'),
(58,11,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(59,11,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(60,11,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(61,11,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29'),
(62,9,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(63,9,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(64,9,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(65,9,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29'),
(66,18,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(67,18,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(68,18,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(69,18,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29'),
(70,8,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(71,8,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(72,8,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(73,8,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29'),
(74,7,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(75,7,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(76,7,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(77,7,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29'),
(78,17,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(79,17,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(80,17,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(81,17,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29'),
(82,5,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(83,5,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(84,5,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(85,5,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29'),
(86,14,'2026-12-03','09:00:00','10:30:00','Gedung A Lt. 3 - Lab. Basis Data','tersedia','Konsultasi skripsi & tugas besar','2026-11-29 16:48:29'),
(87,14,'2026-12-08','13:00:00','15:00:00','Ruang Dosen FMIPA lt. 2','tersedia','Bimbingan proposal penelitian','2026-11-29 16:48:29'),
(88,14,'2026-12-15','10:00:00','11:30:00','Online via Zoom','tersedia','Konsultasi jarak jauh - tautan dikirim via email','2026-11-29 16:48:29'),
(89,14,'2026-12-18','15:30:00','17:30:00','Gedung B Lt. 1 - F1.1.03','tersedia','Diskusi hasil revisi naskah','2026-11-29 16:48:29');
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;
SET FOREIGN_KEY_CHECKS = 1;
