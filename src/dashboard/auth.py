"""
auth.py — Modul autentikasi pengguna dashboard.

Menyediakan fungsi:
- Pembuatan akun pengguna dengan password yang di-hash (werkzeug)
- Verifikasi login pengguna
- CLI untuk membuat akun admin secara interaktif
"""

import getpass
import sys

from werkzeug.security import check_password_hash, generate_password_hash

from src.dashboard.database import get_connection, init_db, DATABASE_PATH


def create_user(username: str, password: str, db_path: str | None = None) -> bool:
    """
    Membuat akun pengguna baru di database.

    Password disimpan dalam bentuk hash menggunakan werkzeug.
    Mengembalikan True jika berhasil, False jika username sudah ada.
    """
    conn = get_connection(db_path)
    try:
        password_hash = generate_password_hash(password)
        conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash),
        )
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


def verify_user(username: str, password: str, db_path: str | None = None) -> bool:
    """
    Memverifikasi kombinasi username dan password.

    Mengembalikan True jika kredensial valid, False jika tidak.
    """
    conn = get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT password_hash FROM users WHERE username = ?", (username,)
        ).fetchone()
        if row is None:
            return False
        return check_password_hash(row["password_hash"], password)
    finally:
        conn.close()


# ── CLI: Pembuatan akun admin ─────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Pembuatan Akun Dashboard ===")
    print(f"Database: {DATABASE_PATH}\n")

    # Pastikan tabel sudah ada
    init_db()

    username = input("Username: ").strip()
    if not username:
        print("Error: Username tidak boleh kosong.")
        sys.exit(1)

    password = getpass.getpass("Password: ")
    if not password:
        print("Error: Password tidak boleh kosong.")
        sys.exit(1)

    password_confirm = getpass.getpass("Konfirmasi Password: ")
    if password != password_confirm:
        print("Error: Password tidak cocok.")
        sys.exit(1)

    if create_user(username, password):
        print(f"\n✅ Akun '{username}' berhasil dibuat.")
    else:
        print(f"\n❌ Gagal membuat akun. Username '{username}' mungkin sudah ada.")
        sys.exit(1)
