import json
import os
import time
import threading
import urllib.error
import urllib.parse
import urllib.request
import urllib

try:
    import ssl
except ImportError:
    ssl = None

from core.log import log


class Cache:
    def __init__(self, config):
        self._data = {}          # key -> (timestamp, data)
        self._sizes = {}         # key -> byte_size
        self._order = []         # insertion order for eviction
        self._total = 0
        self._max = config.get("cache_max_mb", 50) * 1024 * 1024
        self._ttl = 300

    def _approx_size(self, data):
        return len(json.dumps(data)) if isinstance(data, (dict, list)) else 0

    def get(self, key):
        entry = self._data.get(key)
        if not entry:
            return None
        ts, data = entry
        if time.time() - ts > self._ttl:
            self._evict(key)
            return None
        return data

    def set(self, key, data):
        old = self._data.get(key)
        if old:
            self._total -= self._sizes.get(key, 0)
            self._order.remove(key)
        sz = self._approx_size(data)
        self._data[key] = (time.time(), data)
        self._sizes[key] = sz
        self._total += sz
        self._order.append(key)
        self._evict_oldest()

    def _evict(self, key):
        entry = self._data.pop(key, None)
        if entry:
            sz = self._sizes.pop(key, 0)
            self._total -= sz
            if key in self._order:
                self._order.remove(key)

    def _evict_oldest(self):
        while self._total > self._max and self._order:
            oldest = self._order.pop(0)
            self._evict(oldest)

    def invalidate(self, key):
        self._evict(key)

    def clear(self):
        self._data.clear()
        self._sizes.clear()
        self._order.clear()
        self._total = 0


class RommAPI:
    _ssl_ctx_lock = threading.Lock()
    _ssl_ctx = None

    @classmethod
    def _get_ssl_ctx(cls):
        if cls._ssl_ctx is None:
            with cls._ssl_ctx_lock:
                if cls._ssl_ctx is None and ssl:
                    cls._ssl_ctx = ssl._create_unverified_context()
        return cls._ssl_ctx

    def __init__(self, config):
        self.config = config
        raw = config.get("server_url", "").rstrip("/")
        parsed = urllib.parse.urlparse(raw)
        if raw and not parsed.scheme:
            raw = "https://" + raw
        self.base_url = raw
        self.token = config.get("token", "")
        self._cache = Cache(config)

    def _headers(self):
        headers = {"User-Agent": "AmbeRomM/1.0"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _coerce_int(self, value, default=0):
        if value in (None, ""):
            return default
        try:
            return int(value)
        except (TypeError, ValueError):
            return default

    def _read_http_error_body(self, error, limit=None):
        try:
            body = error.read()
        finally:
            try:
                error.close()
            except Exception:
                pass
        if limit is not None:
            body = body[:limit]
        return body.decode(errors="replace")

    def _request(self, method, path, data=None, headers=None, raw=False, timeout=30):
        base = self.base_url.rstrip("/")
        url = f"{base}/api{path}"
        log(f"_request: {method} {url}")

        req_headers = dict(self._headers())
        if headers:
            req_headers.update(headers)

        body = None
        if data is not None:
            if isinstance(data, dict) and "Content-Type" not in req_headers:
                req_headers["Content-Type"] = "application/json"
                body = json.dumps(data).encode()
            else:
                body = data

        ctx = self._get_ssl_ctx()
        try:
            req = urllib.request.Request(url, data=body, headers=req_headers, method=method)
            with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
                resp_body = resp.read()
                log(f"_request: status={resp.status} len={len(resp_body)}")
                if raw:
                    return resp_body
                return json.loads(resp_body.decode())
        except urllib.error.HTTPError as e:
            body_text = self._read_http_error_body(e)
            log(f"_request: HTTPError {e.code} body={body_text}")
            if e.code == 401:
                raise PermissionError("Authentication failed - token may be expired")
            raise ConnectionError(f"HTTP {e.code}: {body_text}")
        except urllib.error.URLError as e:
            log(f"_request: URLError {e.reason}")
            raise ConnectionError(f"Connection failed: {e.reason}")

    def _join_query(self, path, extra_params):
        if not extra_params:
            return path
        sep = "&" if "?" in path else "?"
        return f"{path}{sep}{urllib.parse.urlencode(extra_params)}"

    def _request_all_pages(self, path, list_keys=("items", "data", "results", "roms")):
        data = self._request("GET", path)
        if not isinstance(data, dict):
            return data

        list_key = next((key for key in list_keys if isinstance(data.get(key), list)), None)
        if not list_key:
            return data

        total = self._coerce_int(data.get("total") or data.get("total_count"), 0)
        limit = self._coerce_int(data.get("limit") or data.get("per_page"), 0)
        offset = self._coerce_int(data.get("offset"), 0)
        items = list(data.get(list_key, []))

        if not total or not limit or len(items) >= total:
            data[list_key] = items
            return data

        next_offset = offset + limit
        while len(items) < total:
            page_path = self._join_query(path, {"offset": next_offset, "limit": limit})
            page = self._request("GET", page_path)
            if not isinstance(page, dict):
                break
            chunk = page.get(list_key)
            if not isinstance(chunk, list) or not chunk:
                break
            items.extend(chunk)
            page_limit = self._coerce_int(page.get("limit") or page.get("per_page"), limit)
            next_offset = self._coerce_int(page.get("offset"), next_offset) + max(page_limit, len(chunk))

        data[list_key] = items[:total] if total else items
        return data

    # --- Auth ---

    def set_token(self, token):
        """Store and validate an API token by making a test request."""
        log(f"set_token: validating token len={len(token)}")
        self.token = token.strip()
        self.config.set("token", self.token)
        try:
            platforms = self.get_platforms()
            log(f"set_token: platforms response={platforms}")
            return True
        except Exception as e:
            log(f"set_token: validation failed: {e}")
            self.token = ""
            self.config.set("token", "")
            return False

    def logout(self):
        self.token = ""
        self.config.clear_auth()

    @property
    def is_authenticated(self):
        return bool(self.token)

    def refresh_platforms(self):
        self._cache.invalidate("platforms")
        return self.get_platforms(force=True)

    def refresh_roms(self, platform_id):
        key = f"roms:{platform_id}"
        self._cache.invalidate(key)
        return self.get_roms(platform_id, force=True)

    # --- Platforms ---

    def get_platforms(self, force=False):
        if not force:
            cached = self._cache.get("platforms")
            if cached is not None:
                return cached
        data = self._request("GET", "/platforms")
        data = self._unwrap_list(data)
        self._cache.set("platforms", data)
        return data

    def get_platform(self, platform_id):
        return self._request("GET", f"/platforms/{platform_id}")

    # --- ROMs ---

    def _unwrap_list(self, data):
        if isinstance(data, dict):
            for candidate in ("roms", "data", "results", "items"):
                if candidate in data:
                    return data[candidate]
        return data

    def get_roms(self, platform_id, platform_slug=None, force=False):
        key = f"roms:{platform_id}"
        if not force:
            cached = self._cache.get(key)
            if cached is not None:
                return cached
        data = self._request_all_pages(f"/roms?platform_ids={platform_id}&with_extra=false")
        data = self._unwrap_list(data)
        self._cache.set(key, data)
        return data

    def search_roms(self, query, platform_id=None):
        params = f"search={urllib.parse.quote(query)}&with_extra=false"
        if platform_id is not None:
            params += f"&platform_ids={platform_id}"
        data = self._request_all_pages(f"/roms?{params}")
        return self._unwrap_list(data)

    def get_rom(self, rom_id):
        return self._request("GET", f"/roms/{rom_id}")

    def get_rom_size_bytes(self, rom):
        if not isinstance(rom, dict):
            return 0

        files = rom.get("files")
        if isinstance(files, list):
            for file_info in files:
                if not isinstance(file_info, dict):
                    continue
                for key in ("file_size_bytes", "fs_size_bytes", "size", "file_size"):
                    size = self._coerce_int(file_info.get(key), None)
                    if size:
                        return size

        for key in ("fs_size_bytes", "size", "file_size"):
            size = self._coerce_int(rom.get(key), None)
            if size:
                return size

        return 0

    def get_rom_regions(self, rom):
        if not isinstance(rom, dict):
            return []

        raw_regions = rom.get("regions") or rom.get("region") or rom.get("countries") or []
        if not isinstance(raw_regions, list):
            raw_regions = [raw_regions]

        regions = []
        for entry in raw_regions:
            if isinstance(entry, dict):
                entry = entry.get("name") or entry.get("region") or entry.get("slug") or entry.get("country")
            name = str(entry).strip() if entry is not None else ""
            if name and name not in regions:
                regions.append(name)
        return regions

    def download_rom(self, rom_id, file_name, dest_path, progress_callback=None):
        base = self.base_url
        paths = [f"/api/roms/{rom_id}/content/{urllib.parse.quote(file_name)}", f"/api/roms/{rom_id}/download"]
        for p in paths:
            url = f"{base}{p}"
            try:
                self._download_file(url, dest_path, progress_callback)
                from core.log import log
                log(f"download_rom: success for {url} -> {dest_path}")
                return dest_path
            except Exception as e:
                from core.log import log
                log(f"download_rom: {url} failed: {e}")
        raise ConnectionError(f"All download URLs failed for rom {rom_id}")

    # --- Saves ---

    def get_saves(self, rom_id=None):
        path = "/saves"
        if rom_id is not None:
            path += f"?rom_id={rom_id}"
        return self._request("GET", path)

    def download_save(self, save_id, file_name, dest_path, progress_callback=None):
        path = f"/saves/{save_id}"
        url = f"{self.base_url}/api{path}"
        self._download_file(url, dest_path, progress_callback)
        return dest_path

    def upload_save(self, rom_id, file_path, emulator=""):
        boundary = os.urandom(16).hex()
        filename = os.path.basename(file_path)

        with open(file_path, "rb") as f:
            file_data = f.read()

        body = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="saveFile"; filename="{filename}"\r\n'
            f"Content-Type: application/octet-stream\r\n\r\n".encode()
            + file_data
            + f"\r\n--{boundary}--\r\n".encode()
        )

        headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
        path = f"/saves?rom_id={rom_id}"
        if emulator:
            path += f"&emulator={urllib.parse.quote(emulator)}"
        return self._request("POST", path, data=body, headers=headers)

    def delete_saves(self, save_ids):
        return self._request("POST", "/saves/delete", data={"ids": save_ids})

    # --- States ---

    def get_states(self, rom_id=None):
        path = "/states"
        if rom_id is not None:
            path += f"?rom_id={rom_id}"
        return self._request("GET", path)

    def download_state(self, state_id, file_name, dest_path, progress_callback=None):
        path = f"/states/{state_id}"
        url = f"{self.base_url}/api{path}"
        self._download_file(url, dest_path, progress_callback)
        return dest_path

    def upload_state(self, rom_id, file_path, emulator=""):
        boundary = os.urandom(16).hex()
        filename = os.path.basename(file_path)

        with open(file_path, "rb") as f:
            file_data = f.read()

        body = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="stateFile"; filename="{filename}"\r\n'
            f"Content-Type: application/octet-stream\r\n\r\n".encode()
            + file_data
            + f"\r\n--{boundary}--\r\n".encode()
        )

        headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
        path = f"/states?rom_id={rom_id}"
        if emulator:
            path += f"&emulator={urllib.parse.quote(emulator)}"
        return self._request("POST", path, data=body, headers=headers)

    def delete_states(self, state_ids):
        return self._request("POST", "/states/delete", data={"ids": state_ids})

    # --- Assets / Media ---

    def get_rom(self, rom_id):
        return self._request("GET", f"/roms/{rom_id}")

    def get_screenshots(self, rom_id):
        return self._request("GET", f"/roms/{rom_id}/screenshots")

    def get_cover_url(self, platform_slug, rom_filename):
        base = self.base_url
        parsed = urllib.parse.urlparse(base)
        if not parsed.scheme:
            base = "https://" + base
        return f"{base}/assets/{platform_slug}/cover/{urllib.parse.quote(rom_filename)}"

    def get_cover_api_urls(self, rom_id, platform_slug, file_name):
        base = self.base_url.rstrip("/")
        name = urllib.parse.quote(file_name.rsplit(".", 1)[0] if "." in file_name else file_name)
        slug = urllib.parse.quote(platform_slug)
        img_type = self.config.get("image_type", "screenshot")
        types = [img_type]
        for t in ("screenshot", "cover", "titlescreen"):
            if t != img_type:
                types.append(t)
        exts = [".png", ".jpg", ".jpeg", ".webp"]
        urls = []
        for t in types:
            for ext in exts:
                urls.append(f"{base}/api/raw/assets/{slug}/{t}/{name}{ext}")
        for t in types:
            for ext in exts[:2]:
                urls.append(f"{base}/assets/{slug}/{t}/{name}{ext}")
        return urls

    def _asset_url_from_path(self, raw_path):
        raw = str(raw_path or "").strip()
        if not raw:
            return ""
        if "://" in raw:
            return raw
        if raw.startswith("/assets/"):
            raw = raw[len("/assets/"):]
        qs = ""
        if "?" in raw:
            raw, qstr = raw.split("?", 1)
            params = []
            for pair in qstr.split("&"):
                if "=" not in pair:
                    continue
                key, value = pair.split("=", 1)
                params.append((key, value))
            if params:
                qs = "?" + urllib.parse.urlencode(params)
        return f"{self.base_url.rstrip('/')}/api/raw/assets/{urllib.parse.quote(raw)}{qs}"

    def get_rom_media_urls(self, rom, platform_slug, file_name):
        if not isinstance(rom, dict):
            rom = {}

        images = []
        for key in ("path_cover_large", "path_cover_small", "url_cover"):
            url = self._asset_url_from_path(rom.get(key))
            if url:
                images.append(url)

        rom_id = rom.get("id")
        if rom_id and platform_slug and file_name:
            images.extend(self.get_cover_api_urls(rom_id, platform_slug, file_name))

        videos = []
        for key in ("path_video", "url_video"):
            url = self._asset_url_from_path(rom.get(key))
            if url:
                videos.append(url)

        def _dedupe(items):
            deduped = []
            for item in items:
                if item and item not in deduped:
                    deduped.append(item)
            return deduped

        return {
            "images": _dedupe(images),
            "videos": _dedupe(videos),
        }

    def get_platform_icon_urls(self, platform_slug):
        logo_url = ""
        if isinstance(platform_slug, dict):
            logo_url = str(platform_slug.get("url_logo", "")).strip()
            platform_slug = platform_slug.get("slug", "")

        base = self.base_url.rstrip("/")
        slug = urllib.parse.quote(platform_slug)
        urls = []
        if logo_url and "://" in logo_url:
            urls.append(logo_url)

        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            urls.append(f"{base}/api/raw/assets/{slug}/icon{ext}")
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            urls.append(f"{base}/assets/{slug}/icon{ext}")

        deduped = []
        for url in urls:
            if url not in deduped:
                deduped.append(url)
        return deduped

    def download_asset(self, url, dest_path, progress_callback=None):
        try:
            self._download_file(url, dest_path, progress_callback)
            return True
        except Exception as e:
            from core.log import log
            log(f"download_asset: {url} -> {dest_path} failed: {e}")
            return False
        return dest_path

    # --- Internal ---

    def _download_file(self, url, dest_path, progress_callback=None):
        req_headers = self._headers()
        ctx = self._get_ssl_ctx()
        from core.log import log
        log(f"_download_file: trying {url}")
        tmp_path = f"{dest_path}.part"
        try:
            req = urllib.request.Request(url, headers=req_headers)
            with urllib.request.urlopen(req, context=ctx, timeout=120) as resp:
                log(f"_download_file: status={resp.status} len={resp.headers.get('Content-Length','?')}")
                total = int(resp.headers.get("Content-Length", 0))
                downloaded = 0
                os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                try:
                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)
                except OSError:
                    pass
                with open(tmp_path, "wb") as f:
                    while True:
                        chunk = resp.read(65536)
                        if not chunk:
                            break
                        f.write(chunk)
                        downloaded += len(chunk)
                        if progress_callback and total > 0:
                            progress_callback(downloaded / total)
                if total > 0 and downloaded < total:
                    raise ConnectionError(f"Incomplete download for {url}: expected {total} bytes, got {downloaded}")
                os.replace(tmp_path, dest_path)
        except urllib.error.HTTPError as e:
            body = self._read_http_error_body(e, limit=200)
            raise ConnectionError(f"HTTPError {e.code} for {url}: {body}") from e
        except urllib.error.URLError as e:
            raise ConnectionError(f"URLError for {url}: {e.reason}") from e
        except OSError as e:
            raise ConnectionError(f"OSError for {url}: {e}") from e
        except Exception:
            try:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
            except OSError:
                pass
            raise
