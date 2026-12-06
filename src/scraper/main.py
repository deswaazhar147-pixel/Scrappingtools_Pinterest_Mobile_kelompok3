"""
Titik Masuk Utama Skrip Scraper Pinterest Mobile.
Menjalankan alur pencarian, scrolling, ekstraksi pin & komentar,
serta penyimpanan berkas JSON & CSV.
"""
import argparse
import sys
from typing import List, Dict, Any, Set
from src.scraper.config import (
    DEFAULT_KEYWORD, FALLBACK_KEYWORD, DEFAULT_MAX_PINS,
    JSON_OUTPUT_PATH, CSV_PINS_PATH, CSV_COMMENTS_PATH, DEVICE_SERIAL
)
from src.scraper.device import connect_device, ensure_pinterest_running
from src.scraper.navigator import (
    search_keyword, get_visible_pin_cells, open_pin_by_desc_or_index,
    open_comments_panel, ensure_search_results_screen,
    scroll_feed, apply_ethical_delay
)
from src.scraper.extractor import extract_pin_metadata, extract_comments_list
from src.scraper.storage import save_all_data


def run_scraper(keyword: str, max_pins: int = DEFAULT_MAX_PINS,
                serial: str = DEVICE_SERIAL) -> Dict[str, Any]:
    """
    Menjalankan proses scraping aplikasi mobile Pinterest secara end-to-end.
    """
    effective_keyword = keyword
    if effective_keyword == DEFAULT_KEYWORD:
        print(f"[INFO] Kata kunci masih berupa placeholder '{DEFAULT_KEYWORD}'. Menggunakan kata kunci pengujian: '{FALLBACK_KEYWORD}'", flush=True)
        effective_keyword = FALLBACK_KEYWORD

    print("=" * 60, flush=True)
    print(f"Memulai Scraping Mobile Pinterest (Kelompok 3)", flush=True)
    print(f"Kata Kunci    : {effective_keyword}", flush=True)
    print(f"Target Kuota  : {max_pins} Pin", flush=True)
    print(f"Perangkat     : {serial or 'Auto-detect'}", flush=True)
    print("=" * 60, flush=True)

    # 1. Koneksi Perangkat
    print("\n[1/5] Menghubungkan ke perangkat Android via ADB...", flush=True)
    device = connect_device(serial)
    ensure_pinterest_running(device)
    print(f"[OK] Terhubung ke perangkat. Layar aktif: {device.app_current().get('activity')}", flush=True)

    # 2. Navigasi & Pencarian
    print(f"\n[2/5] Menavigasi ke fitur pencarian untuk kata kunci: '{effective_keyword}'...", flush=True)
    success = search_keyword(device, effective_keyword)
    if not success:
        print("[INFO] Kotak pencarian sudah memuat hasil atau langsung menggunakan layar hasil pencarian.", flush=True)

    # Pastikan berada di hasil pencarian
    ensure_search_results_screen(device)

    # 3. Pengumpulan Pin dan Komentar
    print(f"\n[3/5] Mengumpulkan data pin dan komentar (Target: {max_pins} pin)...", flush=True)
    scraped_pins: List[Dict[str, Any]] = []
    scraped_comments: List[Dict[str, Any]] = []
    visited_descriptions: Set[str] = set()

    consecutive_empty_scrolls = 0
    max_empty_scrolls = 6

    while len(scraped_pins) < max_pins:
        ensure_search_results_screen(device)
        visible_cells = get_visible_pin_cells(device)
        new_cells_found = 0

        for cell_idx, cell_desc in visible_cells:
            if cell_desc in visited_descriptions:
                continue

            visited_descriptions.add(cell_desc)
            new_cells_found += 1
            pin_number = len(scraped_pins) + 1
            print(f"\n--- Memproses Pin #{pin_number}/{max_pins} ---", flush=True)
            print(f"Preview: {cell_desc[:65]}...", flush=True)

            # Pastikan di search screen sebelum klik
            ensure_search_results_screen(device)

            # Buka detail pin
            if not open_pin_by_desc_or_index(device, cell_desc, cell_idx):
                print("  [LEWATI] Tidak dapat membuka elemen pin ini.", flush=True)
                continue

            # Ekstrak metadata pin
            pin_data = extract_pin_metadata(device, effective_keyword, pin_hint=cell_desc)
            print(f"  [PIN] ID: {pin_data['pin_id']} | User: {pin_data['username']} | Reaksi: {pin_data['reaksi']} | Komentar: {pin_data['jumlah_komentar']}", flush=True)

            # Ekstrak komentar
            pin_comments = []
            if pin_data.get("jumlah_komentar") and pin_data["jumlah_komentar"] > 0:
                print("  [KOMENTAR] Mencoba membuka panel komentar...", flush=True)
                panel_opened = open_comments_panel(device)
                pin_comments = extract_comments_list(
                    device, pin_data["pin_id"], allow_scroll=panel_opened
                )
                print(f"  [KOMENTAR] Berhasil mengekstrak {len(pin_comments)} komentar.", flush=True)
            else:
                pin_comments = extract_comments_list(
                    device, pin_data["pin_id"], allow_scroll=False
                )
                if pin_comments:
                    print(f"  [KOMENTAR] Terbaca {len(pin_comments)} komentar inline.", flush=True)

            scraped_pins.append(pin_data)
            scraped_comments.extend(pin_comments)

            # Simpan data secara inkremental
            save_all_data(
                scraped_pins, scraped_comments,
                JSON_OUTPUT_PATH, CSV_PINS_PATH, CSV_COMMENTS_PATH
            )

            # Kembali ke halaman hasil pencarian
            ensure_search_results_screen(device)

            if len(scraped_pins) >= max_pins:
                break

        # Gulir jika masih membutuhkan pin
        if len(scraped_pins) < max_pins:
            if new_cells_found == 0:
                consecutive_empty_scrolls += 1
                if consecutive_empty_scrolls >= max_empty_scrolls:
                    print(f"[SELESAI LEBIH AWAL] Tidak ada pin baru setelah {max_empty_scrolls} kali scroll.", flush=True)
                    break
            else:
                consecutive_empty_scrolls = 0

            print(f"Menggulir layar untuk memuat pin berikutnya (Terkumpul: {len(scraped_pins)}/{max_pins})...", flush=True)
            scroll_feed(device)

    # 4. Ringkasan Hasil
    print("\n" + "=" * 60, flush=True)
    print(f"Scraping Selesai!", flush=True)
    print(f"Total Pin Berhasil Disimpan      : {len(scraped_pins)}", flush=True)
    print(f"Total Komentar Berhasil Disimpan : {len(scraped_comments)}", flush=True)
    print(f"Lokasi Berkas JSON                : {JSON_OUTPUT_PATH}", flush=True)
    print(f"Lokasi Berkas CSV Pins            : {CSV_PINS_PATH}", flush=True)
    print(f"Lokasi Berkas CSV Comments        : {CSV_COMMENTS_PATH}", flush=True)
    print("=" * 60, flush=True)

    return {
        "pins": scraped_pins,
        "comments": scraped_comments
    }


def main():
    parser = argparse.ArgumentParser(description="Tools Scraping Mobile Pinterest via USB (Kelompok 3)")
    parser.add_argument("--keyword", type=str, default=DEFAULT_KEYWORD,
                        help="Kata kunci topik pencarian Pinterest")
    parser.add_argument("--limit", type=int, default=DEFAULT_MAX_PINS,
                        help="Jumlah batas maksimal pin yang diambil (default: 5)")
    parser.add_argument("--device", type=str, default=DEVICE_SERIAL,
                        help="Serial perangkat ADB")
    args = parser.parse_args()

    run_scraper(keyword=args.keyword, max_pins=args.limit, serial=args.device)


if __name__ == "__main__":
    main()
