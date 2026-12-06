"""
database.py — Modul manajemen basis data SQLite untuk dashboard.

Menyediakan fungsi untuk:
- Inisialisasi skema tabel (users, pins, comments)
- Impor data hasil scraping dari JSON ke SQLite (dengan deduplikasi)
- Kueri data untuk ditampilkan di dashboard
"""

import json
import os
import sqlite3
from pathlib import Path

# Lokasi default database — bisa di-override via environment variable
DATABASE_PATH = os.environ.get(
    "DATABASE_PATH",
    str(Path(__file__).resolve().parent.parent.parent / "data" / "database.sqlite"),
)


def get_connection(db_path: str | None = None) -> sqlite3.Connection:
    """Membuat koneksi ke database SQLite."""
    path = db_path or DATABASE_PATH
    if path != ":memory:":
        # Pastikan direktori induk database tersedia sebelum membuka koneksi
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row  # agar hasil kueri bisa diakses via nama kolom
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db(db_path: str | None = None) -> None:
    """Membuat tabel users, pins, dan comments jika belum ada."""
    conn = get_connection(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                username    TEXT    NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS pins (
                pin_id          TEXT PRIMARY KEY,
                pin_url         TEXT,
                keyword         TEXT,
                judul           TEXT,
                deskripsi       TEXT,
                username        TEXT,
                user_id         TEXT,
                board           TEXT,
                tanggal         TEXT,
                reaksi          TEXT,
                jumlah_komentar INTEGER,
                scraped_at      TEXT
            );

            CREATE TABLE IF NOT EXISTS comments (
                comment_id       TEXT PRIMARY KEY,
                pin_id           TEXT NOT NULL,
                comment_username TEXT,
                comment_user_id  TEXT,
                isi_komentar     TEXT,
                waktu_komentar   TEXT,
                scraped_at       TEXT,
                FOREIGN KEY (pin_id) REFERENCES pins(pin_id)
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


def import_scraped_data(json_path: str, db_path: str | None = None) -> dict:
    """
    Mengimpor data dari file JSON hasil scraping ke database SQLite.

    Menggunakan INSERT OR IGNORE agar pin/komentar duplikat tidak dimasukkan ulang.
    Mengembalikan dict berisi jumlah pin dan komentar yang berhasil diimpor.
    """
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    conn = get_connection(db_path)
    try:
        pins_imported = 0
        for pin in data.get("pins", []):
            try:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO pins
                        (pin_id, pin_url, keyword, judul, deskripsi, username,
                         user_id, board, tanggal, reaksi, jumlah_komentar, scraped_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        pin["pin_id"],
                        pin.get("pin_url"),
                        pin.get("keyword"),
                        pin.get("judul"),
                        pin.get("deskripsi"),
                        pin.get("username"),
                        pin.get("user_id"),
                        pin.get("board"),
                        pin.get("tanggal"),
                        pin.get("reaksi"),
                        pin.get("jumlah_komentar"),
                        pin.get("scraped_at"),
                    ),
                )
                pins_imported += conn.total_changes  # akan bertambah jika INSERT berhasil
            except sqlite3.IntegrityError:
                pass  # duplikat, abaikan

        comments_imported = 0
        for comment in data.get("comments", []):
            try:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO comments
                        (comment_id, pin_id, comment_username, comment_user_id,
                         isi_komentar, waktu_komentar, scraped_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        comment["comment_id"],
                        comment["pin_id"],
                        comment.get("comment_username"),
                        comment.get("comment_user_id"),
                        comment.get("isi_komentar"),
                        comment.get("waktu_komentar"),
                        comment.get("scraped_at"),
                    ),
                )
                comments_imported += conn.total_changes
            except sqlite3.IntegrityError:
                pass

        conn.commit()

        # Hitung jumlah aktual di database
        pin_count = conn.execute("SELECT COUNT(*) FROM pins").fetchone()[0]
        comment_count = conn.execute("SELECT COUNT(*) FROM comments").fetchone()[0]
        return {"pins": pin_count, "comments": comment_count}
    finally:
        conn.close()


# ── Fungsi kueri untuk dashboard ──────────────────────────────────────────


def get_stats(db_path: str | None = None) -> dict:
    """Mengambil statistik ringkasan: total pin, total komentar, waktu scraping terakhir."""
    conn = get_connection(db_path)
    try:
        total_pins = conn.execute("SELECT COUNT(*) FROM pins").fetchone()[0]
        total_comments = conn.execute("SELECT COUNT(*) FROM comments").fetchone()[0]
        last_scraped = conn.execute(
            "SELECT MAX(scraped_at) FROM pins"
        ).fetchone()[0]
        return {
            "total_pins": total_pins,
            "total_comments": total_comments,
            "last_scraped": last_scraped,
        }
    finally:
        conn.close()


def get_all_pins(db_path: str | None = None) -> list[dict]:
    """Mengambil semua pin dari database, diurutkan berdasarkan scraped_at terbaru."""
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT * FROM pins ORDER BY scraped_at DESC"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_pin_by_id(pin_id: str, db_path: str | None = None) -> dict | None:
    """Mengambil satu pin berdasarkan pin_id."""
    conn = get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT * FROM pins WHERE pin_id = ?", (pin_id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_comments_by_pin_id(pin_id: str, db_path: str | None = None) -> list[dict]:
    """Mengambil semua komentar yang terkait dengan pin_id tertentu."""
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT * FROM comments WHERE pin_id = ? ORDER BY scraped_at",
            (pin_id,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def search_pins(query: str, db_path: str | None = None) -> list[dict]:
    """
    Mencari pin berdasarkan teks di kolom judul, deskripsi, atau username.
    Menggunakan LIKE dengan wildcard untuk pencarian substring.
    """
    conn = get_connection(db_path)
    try:
        like_query = f"%{query}%"
        rows = conn.execute(
            """
            SELECT * FROM pins
            WHERE judul LIKE ? OR deskripsi LIKE ? OR username LIKE ?
            ORDER BY scraped_at DESC
            """,
            (like_query, like_query, like_query),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_all_comments(db_path: str | None = None) -> list[dict]:
    """Mengambil semua komentar dari database."""
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT * FROM comments ORDER BY scraped_at DESC"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()
