"""
Konfigurasi Modul Scraper Pinterest.
Mengelola parameter kata kunci, kuota, jeda etis, dan lokasi berkas data.
"""
import os

# Placeholder kata kunci yang wajib dipertahankan
DEFAULT_KEYWORD = "[KEYWORD/TOPIK SCRAPING]"

# Kata kunci default fallback jika placeholder belum diganti pengguna
FALLBACK_KEYWORD = "nature"

# Kuota pengambilan pin dan komentar per sesi
DEFAULT_MAX_PINS = 5
MAX_COMMENT_SCROLLS = 3
MAX_COMMENTS_PER_PIN = 15

# Jeda acak antar aksi (Etika Scraping: minimal 2 detik)
MIN_DELAY_SECONDS = 2.0
MAX_DELAY_SECONDS = 4.0

# Direktori dan berkas output
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data")
JSON_OUTPUT_PATH = os.path.join(DATA_DIR, "scraped_data.json")
CSV_PINS_PATH = os.path.join(DATA_DIR, "pins.csv")
CSV_COMMENTS_PATH = os.path.join(DATA_DIR, "comments.csv")

# Package Android
PINTEREST_PACKAGE = "com.pinterest"
DEVICE_SERIAL = "jb6hjr5pwsrgz9vo"
