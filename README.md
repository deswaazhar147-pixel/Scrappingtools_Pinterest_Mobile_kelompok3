# Pinterest Scrapper — Pinterest Mobile Scraper & Dashboard

Proyek tugas mata kuliah Kelompok 3 (Sistem Teknologi Informasi).
Aplikasi otomasi scraping mobile Pinterest berbasis Python (ADB + uiautomator2) serta Web Dashboard lokal berbasis Flask dengan autentikasi berlogin.

---

## 👥 Anggota Kelompok 3
1. **Desmiwa Azhar** (Stat 24) — Lead Scraper & Integrasi Perangkat
2. **Zahrul Riskya Rahmandira** (Stat 24) — Parser Data & Manajemen Database
3. **Justicia Nadien Azzahra** (Stat 25) — Backend Dashboard & Autentikasi
4. **Siska Ayu Ramadhani** (Stat 25) — Frontend Dashboard & QA / Dokumentasi

---

## 📋 Prasyarat Sistem
- Python 3.10+
- HP Android fisik dengan mode **USB Debugging** & **USB Debugging (Security settings)** aktif
- Aplikasi Pinterest terpasang dan dalam kondisi login di HP Android
- Kabel USB terhubung ke komputer

---

## 🚀 Panduan Instalasi & Menjalankan

### 1. Persiapan Virtual Environment & Instalasi Dependensi
Buat dan aktifkan `venv` (lingkungan virtual Python), lalu instal dependensi:

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Windows (CMD) / macOS / Linux:**
```bash
# Windows CMD:
venv\Scripts\activate.bat

# macOS / Linux:
python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Konfigurasi Environment (Opsional)
Salin `.env.example` menjadi `.env` jika ingin mengubah konfigurasi default:
```bash
cp .env.example .env
```

### 3. Menjalankan Scraper Mobile Pinterest
Pastikan HP Android terhubung via USB dan terdeteksi oleh ADB, lalu jalankan:
```bash
python -m src.scraper.main --keyword "[KEYWORD/TOPIK SCRAPING]" --limit 50
```
*Catatan: Data hasil scraping akan otomatis tersimpan di folder `data/` dalam format JSON dan CSV.*

### 4. Membuat Akun Pengguna Dashboard
Jalankan modul autentikasi secara interaktif untuk membuat username dan password admin:
```bash
python -m src.dashboard.auth
```
*(Password akan di-hash secara aman menggunakan algoritma scrypt).*

### 5. Menjalankan Web Dashboard
Jalankan server dashboard Flask:
```bash
python -m src.dashboard.app
```
Buka browser dan akses alamat:
```
http://127.0.0.1:5000
```
Login menggunakan akun yang telah dibuat pada langkah sebelumnya.

---

## 📁 Struktur Proyek
```
STI Kelompok 3/
├── src/
│   ├── scraper/            # Modul otomasi scraping Android (ADB + uiautomator2)
│   │   ├── config.py       # Konfigurasi scraper & selektor UI
│   │   ├── device.py       # Manajemen koneksi perangkat via ADB
│   │   ├── extractor.py    # Ekstraksi metadata pin & komentar
│   │   ├── navigator.py    # Navigasi UI Pinterest & delay etis
│   │   ├── storage.py      # Penyimpanan JSON & CSV
│   │   └── main.py         # CLI entrypoint scraper
│   └── dashboard/          # Modul web dashboard Flask
│       ├── app.py          # Rute & aplikasi web Flask
│       ├── auth.py         # Modul autentikasi & CLI pembuatan user
│       ├── database.py     # SQLite schema, importer, & kueri
│       ├── templates/      # Template Jinja2 (HTML)
│       └── static/         # File CSS & asset tampilan
├── data/                   # Dataset hasil scraping (JSON, CSV, SQLite)
├── docs/
│   └── PRD.md              # Product Requirements Document acuan
├── .env.example            # Contoh variabel lingkungan
├── .gitignore              # Konfigurasi pengabaian file Git
├── README.md               # Panduan ringkas penggunaan
└── requirements.txt        # Daftar pustaka Python
```

---

## 📄 Dokumen Spesifikasi
Rincian kebutuhan fungsional dan skema data dapat dilihat di [docs/PRD.md](docs/PRD.md).

Note:
Saya Suka cara persentasi dan scriptnya, lengkap. Mantap :)
