"""Utilitas impor jadwal dosen dari file CSV (data/jadwal_dosen_11_2026.csv).

Fungsi `impor_jadwal_csv` membaca data CSV, otomatis mendaftarkan akun dosen jika
belum ada, dan memasukkan seluruh slot jadwal konsultasi ke database KonsulIn.
"""

import csv
import os
import re
from datetime import datetime

from extensions import db
from models import Dosen, Jadwal, User


def _slug_email(nama: str, nip: str) -> str:
    """Buat email unik berbasis nama dosen."""
    # Hilangkan gelar
    nama_bersih = re.sub(r"^(Dr\.|Ir\.|Drs\.|Prof\.)\s*", "", nama, flags=re.IGNORECASE).strip()
    kata = re.findall(r"[A-Za-z0-9]+", nama_bersih.lower())
    if len(kata) >= 2:
        base = f"{kata[0]}.{kata[1]}"
    elif len(kata) == 1:
        base = kata[0]
    else:
        base = nip.lower().replace("-", "")

    email = f"{base}@uho.ac.id"
    # Pastikan unik di DB
    counter = 1
    while User.query.filter_by(email=email).first():
        email = f"{base}{counter}@uho.ac.id"
        counter += 1
    return email


def impor_jadwal_csv(csv_path: str = None) -> dict:
    """Impor jadwal dari file CSV ke database."""
    if not csv_path:
        csv_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "data",
            "jadwal_dosen_11_2026.csv",
        )

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"File CSV tidak ditemukan: {csv_path}")

    with open(csv_path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    dosen_dibuat = 0
    jadwal_ditambah = 0
    jadwal_dilewati = 0

    for r in rows:
        nip_csv = r["nip"].strip()
        tanggal_str = r["tanggal"].strip()
        jam_mulai_str = r["jam_mulai"].strip()
        jam_selesai_str = r["jam_selesai"].strip()
        lokasi = r["lokasi"].strip()
        status_csv = r["status_jadwal"].strip().lower()
        catatan = r["catatan"].strip()

        # Ekstrak nama dosen dari catatan
        m_dosen = re.search(r"Dosen:\s*([^|;]+)", catatan)
        nama_dosen = m_dosen.group(1).strip() if m_dosen else nip_csv

        # Ekstrak mata kuliah / bidang keahlian
        parts = [p.strip() for p in catatan.split("|")]
        matkul = parts[0] if parts and not parts[0].startswith("Jadwal") else "Ilmu Komputer"

        # 1. Cari atau buat dosen
        dosen = None
        # Khusus Pak Ilham Julian Efendi (sudah ada di seed)
        if "Ilham Julian Efendi" in nama_dosen or nip_csv == "DUMMY-NIP-015":
            dosen = Dosen.query.filter(
                (Dosen.nip == "198507152010121001") | (Dosen.nip == nip_csv)
            ).first()
            if not dosen:
                # Cari via user nama
                u = User.query.filter(User.nama.like("%Ilham Julian%")).first()
                if u and u.dosen:
                    dosen = u.dosen

        if not dosen:
            # Cari berdasarkan NIP
            dosen = Dosen.query.filter_by(nip=nip_csv).first()

        if not dosen:
            # Cari berdasarkan kemiripan nama
            u = User.query.filter(User.nama == nama_dosen, User.role == "dosen").first()
            if u and u.dosen:
                dosen = u.dosen

        if not dosen:
            # Buat akun Dosen baru
            email_baru = _slug_email(nama_dosen, nip_csv)
            user_baru = User(
                nama=nama_dosen,
                email=email_baru,
                role="dosen",
                status_akun="aktif",
            )
            user_baru.set_password("dosen123")
            db.session.add(user_baru)
            db.session.flush()

            dosen = Dosen(
                id_user=user_baru.id_user,
                nip=nip_csv,
                bidang_keahlian=matkul if matkul != "Ilmu Komputer" else "Ilmu Komputer & Informatika",
            )
            db.session.add(dosen)
            db.session.flush()
            dosen_dibuat += 1

        # 2. Parsing waktu & tanggal
        tanggal = datetime.strptime(tanggal_str, "%Y-%m-%d").date()
        jam_mulai = datetime.strptime(jam_mulai_str, "%H:%M").time()
        jam_selesai = datetime.strptime(jam_selesai_str, "%H:%M").time()

        # 3. Status jadwal
        status_jadwal = "tersedia"
        if status_csv in ("terisi", "penuh"):
            status_jadwal = "terisi"
        elif status_csv in ("nonaktif", "batal"):
            status_jadwal = "nonaktif"

        # 4. Cek apakah slot jadwal sudah ada di DB
        ada = Jadwal.query.filter_by(
            id_dosen=dosen.id_user,
            tanggal=tanggal,
            jam_mulai=jam_mulai,
            jam_selesai=jam_selesai,
        ).first()

        if ada:
            jadwal_dilewati += 1
            continue

        item_jadwal = Jadwal(
            id_dosen=dosen.id_user,
            tanggal=tanggal,
            jam_mulai=jam_mulai,
            jam_selesai=jam_selesai,
            lokasi=lokasi,
            status_jadwal=status_jadwal,
            catatan=catatan,
        )
        db.session.add(item_jadwal)
        jadwal_ditambah += 1

    db.session.commit()

    return {
        "total_baris": len(rows),
        "dosen_dibuat": dosen_dibuat,
        "jadwal_ditambah": jadwal_ditambah,
        "jadwal_dilewati": jadwal_dilewati,
    }
