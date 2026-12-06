"""
Modul Ekstraksi Data UI Pinterest.
Membaca elemen UI pada halaman detail pin dan panel komentar,
mengonversinya ke dalam skema data terstruktur sesuai PRD.
"""
import re
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Any
import uiautomator2 as u2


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


def extract_comments_list(device: u2.Device, pin_id: str) -> List[Dict[str, Any]]:
    """
    Mengekstrak daftar komentar dari panel atau preview komentar yang terlihat.
    """
    comments: List[Dict[str, Any]] = []
    scraped_at = datetime.now().isoformat()

    # Pola 1: Panel komentar lengkap (BottomSheet)
    user_nodes = device(resourceId="com.pinterest:id/user_name")
    comment_nodes = device(resourceId="com.pinterest:id/comment_text")
    time_nodes = device(resourceId="com.pinterest:id/timestamp_action_bar")

    count = min(user_nodes.count, comment_nodes.count)
    if count > 0:
        for i in range(count):
            try:
                c_username = sanitize_text(user_nodes[i].get_text())
                c_text = sanitize_text(comment_nodes[i].get_text())
                c_time = None
                if i < time_nodes.count:
                    c_time = sanitize_text(time_nodes[i].info.get("contentDescription") or time_nodes[i].get_text())

                if not c_username and not c_text:
                    continue

                cid_source = f"{pin_id}_{c_username}_{c_text}"
                comment_id = hashlib.md5(cid_source.encode("utf-8")).hexdigest()[:16]

                comments.append({
                    "comment_id": comment_id,
                    "pin_id": pin_id,
                    "comment_username": c_username,
                    "comment_user_id": None,
                    "isi_komentar": c_text,
                    "waktu_komentar": c_time,
                    "scraped_at": scraped_at
                })
            except Exception:
                continue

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
