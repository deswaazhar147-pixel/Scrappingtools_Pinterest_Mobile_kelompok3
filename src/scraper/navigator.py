"""
Modul Navigasi Antarmuka Pinterest.
Mengendalikan alur pencarian, pembukaan pin, pembukaan komentar,
pengguliran layar, serta jeda etis.
"""
import random
import time
from typing import Optional, List, Tuple
import uiautomator2 as u2
from src.scraper.config import MIN_DELAY_SECONDS, MAX_DELAY_SECONDS, PINTEREST_PACKAGE


def apply_ethical_delay(min_s: float = MIN_DELAY_SECONDS, max_s: float = MAX_DELAY_SECONDS) -> None:
    """
    Menerapkan jeda acak manusiawi antar aksi navigasi sesuai batasan etika PRD.
    """
    delay = random.uniform(min_s, max_s)
    time.sleep(delay)


def ensure_app_foreground(device: u2.Device) -> None:
    """
    Memastikan aplikasi Pinterest tetap berada di latar depan (foreground).
    """
    current = device.app_current()
    if current.get("package") != PINTEREST_PACKAGE:
        device.app_start(PINTEREST_PACKAGE)
        time.sleep(2.0)


def search_keyword(device: u2.Device, keyword: str) -> bool:
    """
    Menavigasi ke tab pencarian dan memasukkan kata kunci.
    """
    ensure_app_foreground(device)
    apply_ethical_delay()

    # Pastikan di tab pencarian
    search_tab = device(resourceId="com.pinterest:id/menu_search")
    if search_tab.exists:
        search_tab.click()
        apply_ethical_delay(1.5, 2.5)

    # Klik kotak pencarian statis
    static_box = device(resourceId="com.pinterest:id/static_search_text")
    if static_box.exists:
        static_box.click()
        apply_ethical_delay(1.0, 2.0)

    # Masukkan teks pencarian
    input_box = device(resourceId="com.pinterest:id/search_src_text")
    if input_box.exists:
        input_box.set_text(keyword)
        time.sleep(1.0)
        device.press("enter")
        apply_ethical_delay(2.5, 4.0)
        return True

    return False


PIN_CELL_RESOURCE_IDS = (
    "com.pinterest:id/lego_pin_grid_cell_id",
    "com.pinterest:id/pin_rep_id",
)


def _find_pin_cells(device: u2.Device):
    """Mengembalikan selector cell pin pertama yang ditemukan di layar."""
    for res_id in PIN_CELL_RESOURCE_IDS:
        cells = device(resourceId=res_id)
        if cells.count > 0:
            return cells
    return None


def get_visible_pin_cells(device: u2.Device) -> List[Tuple[int, str]]:
    """
    Mengambil indeks dan deskripsi pin yang terlihat di layar hasil pencarian,
    mengabaikan iklan bersponsor.
    """
    cells = _find_pin_cells(device)
    if cells is None:
        return []

    valid_pins = []
    for i in range(cells.count):
        try:
            desc = cells[i].info.get("contentDescription") or ""
            # Abaikan iklan bersponsor / iklan Shopee
            if not desc or "iklan" in desc.lower() or "bersponsor" in desc.lower() or "sponsored" in desc.lower():
                continue
            valid_pins.append((i, desc))
        except Exception:
            continue
    return valid_pins


def open_pin_by_desc_or_index(device: u2.Device, desc: str, index: int) -> bool:
    """
    Membuka halaman detail dari pin berdasarkan content-desc atau indeks cell.
    """
    try:
        # Coba klik langsung dengan selector deskripsi
        for res_id in PIN_CELL_RESOURCE_IDS:
            target = device(resourceId=res_id, description=desc)
            if target.exists:
                target.click()
                apply_ethical_delay(2.0, 3.5)
                return True

        # Fallback ke indeks
        cells = _find_pin_cells(device)
        if cells is not None and index < cells.count:
            cells[index].click()
            apply_ethical_delay(2.0, 3.5)
            return True
    except Exception:
        pass
    return False


def open_comments_panel(device: u2.Device) -> bool:
    """
    Membuka panel komentar jika tersedia tombol komentar.
    """
    for sel in [
        device(resourceId="com.pinterest:id/comment"),
        device(resourceId="com.pinterest:id/action_module_comments_icon"),
        device(resourceId="com.pinterest:id/comment_preview"),
        device(textMatches="(?i).*komentar.*"),
        device(descriptionMatches="(?i).*komentar.*")
    ]:
        if sel.exists:
            try:
                sel.click()
                # Tunggu daftar komentar muncul (maksimal 5 detik)
                deadline = time.time() + 5.0
                while time.time() < deadline:
                    if (
                        device(resourceId="com.pinterest:id/user_name").exists
                        or device(resourceId="com.pinterest:id/comment_text").exists
                    ):
                        break
                    time.sleep(0.4)
                apply_ethical_delay(0.8, 1.5)
                return True
            except Exception:
                pass
    return False


def scroll_comments_panel(device: u2.Device) -> None:
    """
    Menggulir panel komentar secara singkat ke bawah agar komentar berikutnya termuat.
    """
    ensure_app_foreground(device)
    width, height = device.window_size()
    x = int(width * 0.5)
    start_y = int(height * 0.78)
    end_y = int(height * 0.42)
    device.swipe(x, start_y, x, end_y, 0.3)
    apply_ethical_delay(1.0, 2.0)


def ensure_search_results_screen(device: u2.Device, max_tries: int = 5) -> bool:
    """
    Memastikan layar kembali ke hasil pencarian sebelum memproses pin berikutnya.
    """
    for _ in range(max_tries):
        ensure_app_foreground(device)
        if device(resourceId="com.pinterest:id/fragment_search_content").exists:
            return True

        back_btn = device(resourceId="com.pinterest:id/closeup_back_button")
        if back_btn.exists:
            back_btn.click()
        else:
            # Hanya tekan back jika masih di Pinterest dan bukan di launcher
            if device.app_current().get("package") == PINTEREST_PACKAGE:
                device.press("back")
        apply_ethical_delay(1.0, 2.0)

    return device(resourceId="com.pinterest:id/fragment_search_content").exists


def scroll_feed(device: u2.Device) -> None:
    """
    Menggulir layar ke bawah secara bertahap dengan jeda acak.
    """
    ensure_app_foreground(device)
    device.swipe(500, 1600, 500, 700, 0.25)
    apply_ethical_delay(2.0, 3.5)
