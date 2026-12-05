"""
Modul Pengelolaan Koneksi Perangkat Android.
Menghubungkan komputer dengan HP via ADB dan uiautomator2.
"""
import uiautomator2 as u2
from src.scraper.config import PINTEREST_PACKAGE, DEVICE_SERIAL


def connect_device(serial: str = DEVICE_SERIAL) -> u2.Device:
    """
    Menghubungkan ke perangkat Android fisik melalui serial ADB.
    Jika serial tidak ditentukan, uiautomator2 akan mendeteksi otomatis.
    """
    try:
        if serial:
            d = u2.connect(serial)
        else:
            d = u2.connect()
        return d
    except Exception as e:
        raise ConnectionError(f"Gagal terhubung ke perangkat Android via ADB: {e}")


def ensure_pinterest_running(device: u2.Device) -> None:
    """
    Memastikan aplikasi Pinterest berada dalam status aktif di layar (foreground).
    """
    current = device.app_current()
    if current.get("package") != PINTEREST_PACKAGE:
        device.app_start(PINTEREST_PACKAGE)
        device.sleep(2)
