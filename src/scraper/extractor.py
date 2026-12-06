"""
Modul Ekstraksi Data UI Pinterest.
Membaca elemen UI pada halaman detail pin dan panel komentar,
mengonversinya ke dalam skema data terstruktur sesuai PRD.
"""
import re
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
import uiautomator2 as u2
from src.scraper.config import MAX_COMMENT_SCROLLS, MAX_COMMENTS_PER_PIN
from src.scraper.navigator import scroll_comments_panel


def sanitize_text(text: Optional[str]) -> Optional[str]:
    """
    Membersihkan teks dari spasi berlebih atau mengembalikan None jika kosong.
    """
    if not text:
        return None
    cleaned = text.strip()
    return cleaned if cleaned else None


def extract_pin_metadata(device: u2.Device, keyword: str, pin_hint: Optional[str] = None) -> Dict[str, Any]:
    """
    Mengekstrak metadata pin dari halaman detail pin.
    Field yang tidak tersedia di antarmuka diisi dengan None (null) secara konsisten.
    """
    scraped_at = datetime.now().isoformat()

    # 1. Ekstraksi username pembuat
    username = None
    avatar_module = device(resourceId="com.pinterest:id/pin_closeup_avatar_with_right_text")
    if avatar_module.exists:
        user_node = avatar_module.child(className="android.widget.TextView")
        if user_node.exists:
            username = sanitize_text(user_node.get_text())
        else:
            desc = avatar_module.info.get("contentDescription") or ""
            username = sanitize_text(desc.split("\n")[0])

    if not username and pin_hint and "Pin dari " in pin_hint:
        m = re.search(r"Pin dari ([^,]+)", pin_hint)
        if m:
            username = sanitize_text(m.group(1))

    # 2. Ekstraksi judul & deskripsi
    judul = None
    deskripsi = None
    if pin_hint and "Judul: " in pin_hint:
        m = re.search(r"Judul:\s*(.+)", pin_hint)
        if m:
            judul = sanitize_text(m.group(1))

    title_elem = device(resourceId="com.pinterest:id/title")
    if title_elem.exists:
        judul = sanitize_text(title_elem.get_text()) or judul

    desc_elem = device(resourceId="com.pinterest:id/description")
    if desc_elem.exists:
        deskripsi = sanitize_text(desc_elem.get_text())

    # 3. Ekstraksi jumlah reaksi
    reaksi = None
    for res_id in (
        "com.pinterest:id/pin_reaction_count_simple",
        "com.pinterest:id/reaction_count",
    ):
        reaction_elem = device(resourceId=res_id)
        if reaction_elem.exists:
            reaksi = sanitize_text((reaction_elem.get_text() or "").replace("\xa0", " "))
            if reaksi:
                break

    if not reaksi:
        reaction_desc_elem = device(descriptionMatches=r"(?i)^\d[\d.,]*\s*reaksi.*")
        if reaction_desc_elem.exists:
            desc = reaction_desc_elem.info.get("contentDescription") or ""
            m = re.search(r"(\d[\d.,]*(?:\s*(?:rb|jt|k|m))?)\s*reaksi", desc, re.IGNORECASE)
            if m:
                reaksi = sanitize_text(m.group(1))

    # 4. Ekstraksi jumlah komentar
    jumlah_komentar = None
    for res_id in (
        "com.pinterest:id/comment",
        "com.pinterest:id/action_module_comments_icon",
    ):
        comment_elem = device(resourceId=res_id)
        if comment_elem.exists:
            txt = comment_elem.get_text() or ""
            if not txt:
                child_tv = comment_elem.child(className="android.widget.TextView")
                if child_tv.exists:
                    txt = child_tv.get_text() or ""
            if not txt:
                txt = comment_elem.info.get("contentDescription") or ""
            digits = re.findall(r"\d+", txt)
            if digits:
                jumlah_komentar = int(digits[0])
                break
            elif "komentar" in txt.lower():
                jumlah_komentar = 0
                break

    # 5. Identifier unik pin (pin_id)
    id_source = f"{username}_{judul}_{pin_hint}_{scraped_at}"
    pin_id = hashlib.md5(id_source.encode("utf-8")).hexdigest()[:16]

    # 6. Alur URL Pin (jika share button ada, tanpa memblokir alur)
    pin_url = None

    return {
        "pin_id": pin_id,
        "pin_url": pin_url,
        "keyword": keyword,
        "judul": judul,
        "deskripsi": deskripsi,
        "username": username,
        "user_id": None,          # Tidak tampil di UI Pinterest
        "board": None,            # Tidak tampil di UI Pinterest
        "tanggal": None,          # Tidak tampil di UI Pinterest
        "reaksi": reaksi,
        "jumlah_komentar": jumlah_komentar,
        "scraped_at": scraped_at
    }


def _collect_nodes_with_top(device: u2.Device, resource_id: str, use_desc: bool = False) -> List[Tuple[int, Optional[str]]]:
    """Mengambil pasangan (posisi_top, teks) dari semua elemen yang terlihat."""
    nodes = device(resourceId=resource_id)
    items: List[Tuple[int, Optional[str]]] = []
    for i in range(nodes.count):
        try:
            node = nodes[i]
            info = node.info
            top = info.get("bounds", {}).get("top", 0)
            raw = (info.get("contentDescription") or node.get_text()) if use_desc else node.get_text()
            items.append((top, sanitize_text(raw)))
        except Exception:
            continue
    items.sort(key=lambda x: x[0])
    return items


def _read_visible_panel_comments(device: u2.Device) -> List[Tuple[Optional[str], Optional[str], Optional[str]]]:
    """Membaca komentar yang terlihat pada panel dan memasangkan elemen berdasarkan posisi vertikal."""
    users = _collect_nodes_with_top(device, "com.pinterest:id/user_name")
    texts = _collect_nodes_with_top(device, "com.pinterest:id/comment_text")
    times = _collect_nodes_with_top(device, "com.pinterest:id/timestamp_action_bar", use_desc=True)

    if not users or not texts:
        return []

    paired: List[Tuple[Optional[str], Optional[str], Optional[str]]] = []
    for idx, (u_top, u_name) in enumerate(users):
        next_u_top = users[idx + 1][0] if idx + 1 < len(users) else float("inf")
        c_text = next((t for pos, t in texts if u_top - 10 <= pos < next_u_top and t), None)
        c_time = next((tm for pos, tm in times if u_top - 10 <= pos < next_u_top and tm), None)
        if not u_name or not c_text:
            continue
        paired.append((u_name, c_text, c_time))
    return paired


def extract_comments_list(
    device: u2.Device,
    pin_id: str,
    allow_scroll: bool = True,
    max_scrolls: int = MAX_COMMENT_SCROLLS,
    max_comments: int = MAX_COMMENTS_PER_PIN,
) -> List[Dict[str, Any]]:
    """
    Mengekstrak daftar komentar dari panel (dengan scroll terbatas) atau preview komentar yang terlihat.
    """
    comments: List[Dict[str, Any]] = []
    seen_ids = set()
    scraped_at = datetime.now().isoformat()

    # Pola 1: Panel komentar lengkap (BottomSheet) dengan scroll terbatas
    scroll_attempts = max_scrolls if allow_scroll else 0
    for step in range(scroll_attempts + 1):
        new_in_pass = 0
        for c_username, c_text, c_time in _read_visible_panel_comments(device):
            cid_source = f"{pin_id}_{c_username}_{c_text}"
            comment_id = hashlib.md5(cid_source.encode("utf-8")).hexdigest()[:16]
            if comment_id in seen_ids:
                continue

            seen_ids.add(comment_id)
            new_in_pass += 1
            comments.append({
                "comment_id": comment_id,
                "pin_id": pin_id,
                "comment_username": c_username,
                "comment_user_id": None,
                "isi_komentar": c_text,
                "waktu_komentar": c_time,
                "scraped_at": scraped_at,
            })
            if len(comments) >= max_comments:
                break

        if len(comments) >= max_comments or step >= scroll_attempts:
            break
        if step > 0 and new_in_pass == 0:
            break

        scroll_comments_panel(device)

    # Pola 2: Inline comment preview di halaman pin jika panel tidak dibuka
    if len(comments) == 0:
        preview_node = device(resourceId="com.pinterest:id/comment_preview")
        text_node = device(resourceId="com.pinterest:id/comment_text")
        if preview_node.exists and text_node.exists:
            p_desc = preview_node.info.get("contentDescription") or ""
            p_user = None
            if "Komentar oleh " in p_desc:
                p_user = p_desc.replace("Komentar oleh ", "").strip()
            p_text = sanitize_text(text_node.get_text())
            if p_user or p_text:
                cid_source = f"{pin_id}_{p_user}_{p_text}"
                comment_id = hashlib.md5(cid_source.encode("utf-8")).hexdigest()[:16]
                comments.append({
                    "comment_id": comment_id,
                    "pin_id": pin_id,
                    "comment_username": p_user,
                    "comment_user_id": None,
                    "isi_komentar": p_text,
                    "waktu_komentar": None,
                    "scraped_at": scraped_at
                })

    return comments
