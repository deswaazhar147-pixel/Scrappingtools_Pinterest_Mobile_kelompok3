"""
Modul Penyimpanan Data Scraping.
Menyimpan hasil ekstraksi pin dan komentar ke berkas JSON dan CSV,
serta mengimplementasikan deduplikasi data.
"""
import csv
import json
import os
from typing import Dict, List, Any


def ensure_directory(path: str) -> None:
    """
    Memastikan direktori tujuan penyimpanan tersedia.
    """
    os.makedirs(path, exist_ok=True)


def load_existing_data(json_path: str) -> Dict[str, Any]:
    """
    Memuat data tersimpan dari berkas JSON jika sudah ada sebelumnya.
    """
    if os.path.exists(json_path):
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"pins": [], "comments": []}


def save_to_json(pins: List[Dict[str, Any]], comments: List[Dict[str, Any]], output_path: str) -> None:
    """
    Menyimpan seluruh data pin dan komentar ke dalam satu berkas JSON terstruktur.
    Menerapkan deduplikasi berdasarkan pin_id dan comment_id.
    """
    ensure_directory(os.path.dirname(output_path))
    existing = load_existing_data(output_path)

    existing_pin_ids = {p["pin_id"] for p in existing.get("pins", [])}
    existing_comment_ids = {c["comment_id"] for c in existing.get("comments", [])}

    for p in pins:
        if p["pin_id"] not in existing_pin_ids:
            existing["pins"].append(p)
            existing_pin_ids.add(p["pin_id"])

    for c in comments:
        if c["comment_id"] not in existing_comment_ids:
            existing["comments"].append(c)
            existing_comment_ids.add(c["comment_id"])

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(existing, f, indent=2, ensure_ascii=False)


def save_pins_to_csv(pins: List[Dict[str, Any]], output_path: str) -> None:
    """
    Menyimpan data pin ke dalam berkas CSV.
    """
    ensure_directory(os.path.dirname(output_path))
    fieldnames = [
        "pin_id", "pin_url", "keyword", "judul", "deskripsi",
        "username", "user_id", "board", "tanggal", "reaksi",
        "jumlah_komentar", "scraped_at"
    ]

    existing_rows = []
    existing_ids = set()
    if os.path.exists(output_path):
        with open(output_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                existing_rows.append(row)
                existing_ids.add(row.get("pin_id"))

    for p in pins:
        if p["pin_id"] not in existing_ids:
            existing_rows.append(p)
            existing_ids.add(p["pin_id"])

    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(existing_rows)


def save_comments_to_csv(comments: List[Dict[str, Any]], output_path: str) -> None:
    """
    Menyimpan data komentar ke dalam berkas CSV.
    """
    ensure_directory(os.path.dirname(output_path))
    fieldnames = [
        "comment_id", "pin_id", "comment_username", "comment_user_id",
        "isi_komentar", "waktu_komentar", "scraped_at"
    ]

    existing_rows = []
    existing_ids = set()
    if os.path.exists(output_path):
        with open(output_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                existing_rows.append(row)
                existing_ids.add(row.get("comment_id"))

    for c in comments:
        if c["comment_id"] not in existing_ids:
            existing_rows.append(c)
            existing_ids.add(c["comment_id"])

    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(existing_rows)


def save_all_data(pins: List[Dict[str, Any]], comments: List[Dict[str, Any]],
                  json_path: str, pins_csv: str, comments_csv: str) -> None:
    """
    Menyimpan seluruh data ke JSON dan CSV sekaligus.
    """
    save_to_json(pins, comments, json_path)
    save_pins_to_csv(pins, pins_csv)
    save_comments_to_csv(comments, comments_csv)
