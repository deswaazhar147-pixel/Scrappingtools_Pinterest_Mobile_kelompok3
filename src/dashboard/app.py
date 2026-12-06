"""
app.py — Aplikasi web dashboard Flask untuk menampilkan data hasil scraping Pinterest.

Fitur utama:
- Login/logout dengan proteksi sesi (FR-11, FR-12)
- Ringkasan statistik (FR-13)
- Tabel daftar pin (FR-14)
- Detail pin beserta komentar (FR-15)
- Pencarian dan filter (FR-16)
- Ekspor CSV/JSON (FR-17)
"""

import csv
import io
import json
import os
import sys
from functools import wraps
from pathlib import Path

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    Response,
    session,
    url_for,
)

from src.dashboard.auth import verify_user
from src.dashboard.database import (
    get_all_comments,
    get_all_pins,
    get_comments_by_pin_id,
    get_pin_by_id,
    get_stats,
    import_scraped_data,
    init_db,
    search_pins,
    DATABASE_PATH,
)

# ── Inisialisasi aplikasi Flask ───────────────────────────────────────────

app = Flask(
    __name__,
    template_folder=str(Path(__file__).parent / "templates"),
    static_folder=str(Path(__file__).parent / "static"),
)

# SECRET_KEY diambil dari environment variable; fallback untuk development
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-ganti-di-produksi")

# Path ke file JSON hasil scraping
DATA_JSON = str(Path(__file__).resolve().parent.parent.parent / "data" / "scraped_data.json")
_last_json_mtime: float | None = None


def _sync_json_if_updated() -> None:
    """Sinkronkan data JSON terbaru ke SQLite jika file berubah sejak sinkronisasi terakhir."""
    global _last_json_mtime
    if app.testing or not os.path.exists(DATA_JSON):
        return
    mtime = os.path.getmtime(DATA_JSON)
    if _last_json_mtime is None or mtime > _last_json_mtime:
        import_scraped_data(DATA_JSON)
        _last_json_mtime = mtime


# ── Dekorator login_required ─────────────────────────────────────────────


def login_required(f):
    """Dekorator untuk melindungi rute yang membutuhkan login."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            flash("Silakan login terlebih dahulu.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return decorated_function


# ── Rute Autentikasi ─────────────────────────────────────────────────────


@app.route("/login", methods=["GET", "POST"])
def login():
    """Halaman login (FR-11)."""
    if "user" in session:
        return redirect(url_for("index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if verify_user(username, password):
            session["user"] = username
            flash(f"Selamat datang, {username}!", "success")
            return redirect(url_for("index"))
        else:
            flash("Username atau password salah.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    """Logout dan hapus sesi (FR-12)."""
    session.pop("user", None)
    flash("Anda telah berhasil logout.", "info")
    return redirect(url_for("login"))


# ── Rute Dashboard ───────────────────────────────────────────────────────


@app.route("/")
@login_required
def index():
    """Halaman utama dashboard — ringkasan statistik (FR-13)."""
    _sync_json_if_updated()
    stats = get_stats()
    return render_template("index.html", stats=stats)


@app.route("/pins")
@login_required
def pins():
    """Daftar semua pin dalam tabel (FR-14) dengan pencarian (FR-16)."""
    _sync_json_if_updated()
    query = request.args.get("q", "").strip()
    if query:
        pin_list = search_pins(query)
    else:
        pin_list = get_all_pins()
    return render_template("pins.html", pins=pin_list, query=query)


@app.route("/pin/<pin_id>")
@login_required
def pin_detail(pin_id):
    """Detail satu pin beserta daftar komentar terkait (FR-15)."""
    pin = get_pin_by_id(pin_id)
    if pin is None:
        flash("Pin tidak ditemukan.", "danger")
        return redirect(url_for("pins"))
    comments = get_comments_by_pin_id(pin_id)
    return render_template("pin_detail.html", pin=pin, comments=comments)


# ── Rute Ekspor Data (FR-17) ─────────────────────────────────────────────


@app.route("/export/pins")
@login_required
def export_pins_csv():
    """Mengunduh seluruh data pin dalam format CSV."""
    pin_list = get_all_pins()
    if not pin_list:
        flash("Tidak ada data pin untuk diekspor.", "warning")
        return redirect(url_for("pins"))

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=pin_list[0].keys())
    writer.writeheader()
    writer.writerows(pin_list)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=pins_export.csv"},
    )


@app.route("/export/comments")
@login_required
def export_comments_csv():
    """Mengunduh seluruh data komentar dalam format CSV."""
    comment_list = get_all_comments()
    if not comment_list:
        flash("Tidak ada data komentar untuk diekspor.", "warning")
        return redirect(url_for("pins"))

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=comment_list[0].keys())
    writer.writeheader()
    writer.writerows(comment_list)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=comments_export.csv"},
    )


@app.route("/export/json")
@login_required
def export_json():
    """Mengunduh seluruh data dalam format JSON."""
    pin_list = get_all_pins()
    comment_list = get_all_comments()
    data = {"pins": pin_list, "comments": comment_list}

    return Response(
        json.dumps(data, ensure_ascii=False, indent=2),
        mimetype="application/json",
        headers={"Content-Disposition": "attachment; filename=data_export.json"},
    )


# ── Entrypoint ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Pastikan stdout/stderr aman jika dijalankan tanpa console (pythonw.exe)
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
    elif hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w", encoding="utf-8")
    elif hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    # Inisialisasi database dan impor data saat pertama kali dijalankan
    print("Menginisialisasi database...")
    init_db()

    if os.path.exists(DATA_JSON):
        print(f"Mengimpor data dari {DATA_JSON}...")
        result = import_scraped_data(DATA_JSON)
        print(f"  -> {result['pins']} pin, {result['comments']} komentar di database.")
    else:
        print(f"[!] File {DATA_JSON} tidak ditemukan. Dashboard dimulai tanpa data.")

    port = int(os.environ.get("PORT", 5000))
    print(f"\nDashboard berjalan di http://127.0.0.1:{port}")
    print("Tekan Ctrl+C untuk menghentikan.\n")
    app.run(host="127.0.0.1", port=port, debug=True)
