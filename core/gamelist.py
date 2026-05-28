import os
import re
import urllib.parse
import xml.etree.ElementTree as ET


_METADATA_SOURCES = (
    "metadatum",
    "gamelist_metadata",
    "igdb_metadata",
    "launchbox_metadata",
    "moby_metadata",
    "ss_metadata",
    "hasheous_metadata",
    "merged_ra_metadata",
    "flashpoint_metadata",
    "manual_metadata",
)

_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
_VIDEO_EXTS = {".mp4", ".webm", ".avi", ".mkv"}


def _asset_ext(value, default, allowed_exts=None):
    path = urllib.parse.urlparse(str(value or "")).path.lower()
    ext = os.path.splitext(path)[1]
    if allowed_exts and ext not in allowed_exts:
        return default
    return ext or default


def _safe_remove(path):
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except OSError:
        pass


def _coerce_text(value):
    if value in (None, "", [], {}):
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, list):
        parts = []
        for entry in value:
            text = _coerce_text(entry)
            if text and text not in parts:
                parts.append(text)
        return ", ".join(parts)
    if isinstance(value, dict):
        for key in ("name", "title", "label", "value", "display_name", "description", "summary", "slug"):
            text = _coerce_text(value.get(key))
            if text:
                return text
        return ""
    return str(value).strip()


def _iter_metadata_maps(rom):
    if isinstance(rom, dict):
        yield rom
        for key in _METADATA_SOURCES:
            data = rom.get(key)
            if isinstance(data, dict):
                yield data


def _pick_raw(rom, *keys):
    for mapping in _iter_metadata_maps(rom):
        for key in keys:
            if key not in mapping:
                continue
            value = mapping.get(key)
            if value not in (None, "", [], {}):
                return value
    return None


def _pick_text(rom, *keys):
    return _coerce_text(_pick_raw(rom, *keys))


def _normalize_desc(text):
    text = _coerce_text(text)
    if not text:
        return ""
    lines = [line.strip() for line in text.replace("\r", "\n").split("\n")]
    return "\n".join(line for line in lines if line)


def _normalize_release_date(value):
    text = _coerce_text(value)
    if not text:
        return ""
    match = re.search(r"((?:19|20)\d{2})[-/](\d{1,2})[-/](\d{1,2})", text)
    if match:
        year, month, day = match.groups()
        return f"{year}{int(month):02d}{int(day):02d}T000000"
    match = re.search(r"((?:19|20)\d{2})", text)
    if match:
        return f"{match.group(1)}0101T000000"
    return ""


def _normalize_rating(value):
    raw = _coerce_text(value)
    if not raw:
        return ""
    try:
        number = float(raw)
    except (TypeError, ValueError):
        return ""
    if number > 10:
        number /= 100.0
    elif number > 1:
        number /= 10.0
    number = max(0.0, min(1.0, number))
    return f"{number:.5f}"


def _relative_path(base_dir, target_path):
    rel = os.path.relpath(target_path, base_dir).replace(os.sep, "/")
    if not rel.startswith("./") and not rel.startswith("../"):
        rel = f"./{rel}"
    return rel


def _indent_xml(elem, level=0):
    indent = "\n" + level * "  "
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = indent + "  "
        for child in elem:
            _indent_xml(child, level + 1)
        if not elem[-1].tail or not elem[-1].tail.strip():
            elem[-1].tail = indent
    elif level and (not elem.tail or not elem.tail.strip()):
        elem.tail = indent


def _find_game_node(root, rom_rel_path):
    candidates = {rom_rel_path, rom_rel_path.lstrip("./")}
    for game in root.findall("game"):
        path_text = (game.findtext("path") or "").strip()
        if path_text in candidates:
            return game
    return None


def _set_child_text(node, tag, value):
    child = node.find(tag)
    if value:
        if child is None:
            child = ET.SubElement(node, tag)
        child.text = value
    elif child is not None:
        node.remove(child)


def _download_first_asset(api, urls, dest_stem, min_size=100, default_ext=".png", allowed_exts=None):
    for url in urls:
        ext = _asset_ext(url, default_ext, allowed_exts=allowed_exts)
        target = f"{dest_stem}{ext}"
        if os.path.exists(target) and os.path.getsize(target) >= min_size:
            return target
        if not api.download_asset(url, target):
            continue
        size = os.path.getsize(target) if os.path.exists(target) else 0
        if size < min_size:
            _safe_remove(target)
            continue
        return target
    return None


def _write_gamelist(system_dir, rom_path, rom, image_path=None, video_path=None):
    gamelist_path = os.path.join(system_dir, "gamelist.xml")
    if os.path.exists(gamelist_path):
        try:
            tree = ET.parse(gamelist_path)
            root = tree.getroot()
        except ET.ParseError as exc:
            raise RuntimeError(f"Could not parse gamelist.xml: {exc}")
        if root.tag != "gameList":
            raise RuntimeError(f"Unexpected gamelist root: {root.tag}")
    else:
        root = ET.Element("gameList")
        tree = ET.ElementTree(root)

    rom_rel = _relative_path(system_dir, rom_path)
    game = _find_game_node(root, rom_rel)
    if game is None:
        game = ET.SubElement(root, "game")

    rom_id = _pick_text(rom, "id")
    if rom_id:
        game.set("id", rom_id)

    _set_child_text(game, "path", rom_rel)
    _set_child_text(game, "name", _pick_text(rom, "name", "title") or os.path.splitext(os.path.basename(rom_path))[0])
    _set_child_text(game, "desc", _normalize_desc(_pick_raw(rom, "description", "summary")))
    _set_child_text(game, "image", _relative_path(system_dir, image_path) if image_path else "")
    _set_child_text(game, "thumbnail", _relative_path(system_dir, image_path) if image_path else "")
    _set_child_text(game, "video", _relative_path(system_dir, video_path) if video_path else "")
    _set_child_text(game, "genre", _pick_text(rom, "genre", "genres"))
    _set_child_text(game, "developer", _pick_text(rom, "developer", "developers", "company"))
    _set_child_text(game, "publisher", _pick_text(rom, "publisher", "publishers"))
    _set_child_text(game, "players", _pick_text(rom, "players", "player_count"))
    _set_child_text(game, "rating", _normalize_rating(_pick_raw(rom, "rating", "community_rating", "vote_average")))
    _set_child_text(game, "releasedate", _normalize_release_date(_pick_raw(rom, "release_date", "released_at", "released", "year")))

    _indent_xml(root)
    tmp_path = gamelist_path + ".tmp"
    tree.write(tmp_path, encoding="utf-8", xml_declaration=True)
    os.replace(tmp_path, gamelist_path)
    return gamelist_path


def sync_downloaded_rom(api, rom, platform_slug, dest_path, fetch_detail=True):
    result = {
        "dest_path": dest_path,
        "image_path": None,
        "video_path": None,
        "gamelist_path": os.path.join(os.path.dirname(dest_path), "gamelist.xml"),
        "errors": [],
    }
    if not isinstance(rom, dict):
        rom = {}

    working_rom = dict(rom)
    if fetch_detail and rom.get("id"):
        try:
            detail = api.get_rom(rom.get("id"))
            if isinstance(detail, dict):
                working_rom = detail
        except Exception as exc:
            result["errors"].append(f"metadata fetch failed: {exc}")

    system_dir = os.path.dirname(dest_path)
    file_name = os.path.basename(dest_path)
    os.makedirs(system_dir, exist_ok=True)

    if not os.path.exists(dest_path):
        result["errors"].append(f"ROM file missing: {dest_path}")
        return result

    try:
        media_urls = api.get_rom_media_urls(working_rom, platform_slug or working_rom.get("platform_slug", ""), file_name)
    except Exception as exc:
        media_urls = {"images": [], "videos": []}
        result["errors"].append(f"media lookup failed: {exc}")

    image_stem = os.path.join(system_dir, "images", os.path.splitext(file_name)[0] + "-image")
    os.makedirs(os.path.dirname(image_stem), exist_ok=True)
    image_path = _download_first_asset(api, media_urls.get("images", []), image_stem, min_size=100, default_ext=".png", allowed_exts=_IMAGE_EXTS)
    if image_path:
        result["image_path"] = image_path

    video_stem = os.path.join(system_dir, "videos", os.path.splitext(file_name)[0] + "-video")
    os.makedirs(os.path.dirname(video_stem), exist_ok=True)
    video_path = _download_first_asset(api, media_urls.get("videos", []), video_stem, min_size=1024, default_ext=".mp4", allowed_exts=_VIDEO_EXTS)
    if video_path:
        result["video_path"] = video_path

    try:
        result["gamelist_path"] = _write_gamelist(system_dir, dest_path, working_rom, image_path=image_path, video_path=video_path)
    except Exception as exc:
        result["errors"].append(str(exc))

    return result