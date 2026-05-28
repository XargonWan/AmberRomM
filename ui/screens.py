import os
import sys
import threading
import urllib.parse
from core import sdl2w as pygame
from core.version import get_display_version
from ui import theme
from ui.widgets import (
    Widget, Label, Button, List, ImageWidget, RegionFlagsWidget, StorageBar, TextInput, OSKeyboard, ProgressBar
)
from core.gamelist import sync_downloaded_rom
from core.sync import format_filesize, get_storage_info, map_platform_slug
from core.log import log


def _summary_line(text):
    if not isinstance(text, str):
        return ""
    for line in text.replace("\r", "\n").split("\n"):
        line = line.strip()
        if line:
            return line
    return ""


def _image_cache_ext(url, default=".png"):
    path = urllib.parse.urlparse(str(url or "")).path.lower()
    ext = os.path.splitext(path)[1]
    if ext in (".png", ".jpg", ".jpeg", ".webp"):
        return ext
    return default


def _cover_cache_candidates(base_path):
    stem = os.path.splitext(base_path)[0]
    return [f"{stem}{ext}" for ext in (".png", ".jpg", ".jpeg", ".webp")]


class Screen:
    def __init__(self, app):
        self.app = app
        self.config = app.config
        self.api = app.api
        self.sync_engine = app.sync_engine
        self.widgets = []
        self._loading = False
        self._load_error = None
        self._load_thread = None
        self._load_result = None
        self._load_done = False
        self._bg_surface = None

    def on_enter(self, **kwargs):
        self._load_error = None
        self._load_result = None
        self._load_done = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            for w in self.widgets:
                if w.visible and w.rect.collidepoint(mx, my):
                    w.activate()

    def handle_action(self, action):
        pass

    def update(self, dt):
        for w in self.widgets:
            w.update(dt)

    def draw(self, surface):
        if self._bg_surface:
            surface.blit(self._bg_surface, (0, 0))
        for w in self.widgets:
            w.draw(surface)

    def _start_loading(self, target, args=()):
        self._widgets_backup = list(self.widgets)
        self._loading = True
        self._load_done = False
        self._load_error = None
        self._load_result = None
        self.app.service_queue.submit(self._load_worker, target, args)

    def _load_worker(self, target, args):
        try:
            self._load_result = target(*args)
        except Exception as e:
            self._load_error = str(e)
        self._load_done = True
        self._loading = False

    def _check_load(self, on_success):
        if self._load_done:
            self._load_done = False
            if self._load_error:
                self._show_error(self._load_error)
            elif on_success:
                if hasattr(self, '_widgets_backup') and self._widgets_backup:
                    self.widgets = self._widgets_backup
                on_success(self._load_result)
            return True
        if self._loading:
            self._show_loading()
        return False

    def _show_loading(self, msg="Loading..."):
        self.widgets = [Label((theme.SCREEN_W // 2 - 100, theme.SCREEN_H // 2 - 20, 200, 40), msg, theme.font_medium(), theme.GRAY, "center")]

    def _show_error(self, msg):
        self._load_error = None
        self._load_done = False
        self._loading = False
        ew = min(theme.SCREEN_W - 80, 500)
        self.widgets = [
            Label((theme.SCREEN_W // 2 - ew // 2, 100, ew, 40), "Error", theme.font_large(), theme.RED, "center"),
            Label((theme.SCREEN_W // 2 - ew // 2, 150, ew, 100), msg, theme.font_normal(), theme.WHITE, "center"),
            Button((theme.SCREEN_W // 2 - 80, 300, 160, 40), "[A] OK", self._on_error_dismissed),
        ]

    def _on_error_dismissed(self):
        pass


class PlatformListScreen(Screen):
    def on_enter(self, **kwargs):
        super().on_enter(**kwargs)
        self._build_ui()
        self._start_loading(self.api.get_platforms)

    def _on_error_dismissed(self):
        self.app.sm.switch("settings")

    def _build_ui(self):
        self._storage_bar = StorageBar((10, 8, 400, 20))
        self._title = Label((10, 36, 300, 28), "Systems", theme.font_large(), theme.HIGHLIGHT)
        self._list = List((10, 70, 420, 350), item_height=42)
        self._list.on_selection_changed = self._on_platform_selected
        self._cover = ImageWidget((450, 80, 170, 170))
        self._info_name = Label((450, 250, 180, 52), "", theme.font_normal(), theme.WHITE, "center", wrap=True, max_lines=2)
        self._info_count = Label((450, 304, 180, 20), "", theme.font_small(), theme.LIGHT_GRAY, "center")
        # Save sync is temporarily disabled until the RomM save/state APIs land.
        # self._btn_sync = Button((450, 330, 180, 36), "[Select] Sync", self._open_sync, theme.ACCENT)
        self._btn_settings = Button((450, 375, 180, 36), "[Start] Settings", self._open_settings, theme.ACCENT)
        self._footer = Label((10, 440, 620, 20), "[A] Browse  [R/r] Refresh  [Start] Settings  [X] Search", theme.font_small(), theme.GRAY, "center")
        self._focus_idx = 0
        self._focus_widgets = [self._list, self._btn_settings]
        self._list.focused = True
        self._search_osk = None
        self.widgets = [
            self._storage_bar, self._title, self._list,
            self._cover, self._info_name, self._info_count,
            self._btn_settings, self._footer,
        ]

    def _on_platform_selected(self, item):
        if not item:
            return
        self._info_name.text = item.get("name", "")
        count = item.get("rom_count", item.get("game_count", ""))
        self._info_count.text = f"{count} games" if count else ""
        slug = item.get("slug", "")
        cache_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".cache")
        os.makedirs(cache_dir, exist_ok=True)
        cache_candidates = [os.path.join(cache_dir, f"platform_{slug}{ext}") for ext in (".png", ".jpg", ".jpeg", ".webp")]
        cached_cover = next((path for path in cache_candidates if os.path.exists(path) and os.path.getsize(path) >= 100), None)
        if cached_cover:
            self._cover.load(cached_cover)
        else:
            self._cover.clear()
            if slug and not getattr(self, '_dl_busy', False):
                self.app.media_queue.clear()

                def _dl():
                    self._dl_busy = True
                    try:
                        urls = self.api.get_platform_icon_urls(item)
                        for url in urls:
                            platform_cover = os.path.join(cache_dir, f"platform_{slug}{_image_cache_ext(url)}")
                            if not self.api.download_asset(url, platform_cover):
                                continue
                            if os.path.getsize(platform_cover) < 100:
                                os.remove(platform_cover)
                                continue
                            self._cover.load(platform_cover)
                            break
                    finally:
                        self._dl_busy = False

                self.app.media_queue.submit(_dl)

    def on_data_loaded(self, platforms):
        if not platforms:
            return
        items = []
        for p in platforms:
            count = p.get("rom_count", p.get("game_count", 0))
            items.append({
                "id": p["id"],
                "name": f"{p.get('name', '?')}",
                "slug": p.get("slug", ""),
                "rom_count": count,
                "url_logo": p.get("url_logo", ""),
                "right": f"{count} roms" if count else ""
            })
        self._list.set_items(items)
        self._platforms = items
        self._on_platform_selected(self._list.get_selected())

    # def _open_sync(self):
    #     self.app.sm.switch("sync")

    def _open_settings(self):
        self.app.sm.switch("settings")

    def handle_action(self, action):
        if action == "up":
            cf = self._focus_widgets[self._focus_idx]
            if cf == self._list:
                self._list.move_up()
            else:
                self._focus_idx = (self._focus_idx - 1) % len(self._focus_widgets)
                self._update_focus()
        elif action == "down":
            cf = self._focus_widgets[self._focus_idx]
            if cf == self._list:
                self._list.move_down()
            else:
                self._focus_idx = (self._focus_idx + 1) % len(self._focus_widgets)
                self._update_focus()
        elif action == "pageup" or action == "left" or action == "prev_tab":
            if self._search_osk and self._search_osk.visible:
                self._search_osk.move_up()
            else:
                self._list.move_page_up()
        elif action == "pagedown" or action == "right" or action == "next_tab":
            if self._search_osk and self._search_osk.visible:
                self._search_osk.move_down()
            else:
                self._list.move_page_down()
        elif action == "confirm":
            cf = self._focus_widgets[self._focus_idx]
            if cf == self._list:
                item = self._list.get_selected()
                if item:
                    self.app.sm.switch("games", platform=item, platforms=getattr(self, '_platforms', []))
            else:
                cf.activate()
        elif action == "back":
            if self._search_osk and self._search_osk.visible:
                self._cancel_search()
        elif action == "menu":
            self._open_settings()
        # elif action == "extra":
        #     self._open_sync()
        elif action == "alt":
            self._show_search()
        elif action == "refresh":
            self._start_loading(self.api.refresh_platforms)
        elif action == "quit":
            self.app.quit()

    def _show_search(self):
        ti = TextInput((60, 120, 520, 36), label="Search all games...", max_length=64)
        ti.on_done = self._on_search_submit
        osk = OSKeyboard((60, 170, 520, 260), target_input=ti)
        osk.visible = True
        self._search_ti = ti
        self._search_osk = osk
        self._saved_widgets = list(self.widgets)
        self.widgets = [ti, osk]
        self._focus_idx = 0
        self._focus_widgets = [ti, osk]

    def _on_search_submit(self, text):
        text = text.strip()
        self._cancel_search()
        if text:
            self.app.sm.switch("games", search=text, platforms=getattr(self, '_platforms', []))

    def _cancel_search(self):
        if hasattr(self, '_saved_widgets') and self._saved_widgets:
            self.widgets = self._saved_widgets
            self._saved_widgets = None
        self._search_osk = None
        self._search_ti = None
        self._focus_idx = 0
        self._focus_widgets = [self._list, self._btn_settings]

    def _update_focus(self):
        for i, w in enumerate(self._focus_widgets):
            w.focused = (i == self._focus_idx)

    def update(self, dt):
        super().update(dt)
        self._storage_bar.get_storage_info()
        if self._check_load(self.on_data_loaded):
            pass


class GameListScreen(Screen):
    def on_enter(self, **kwargs):
        super().on_enter(**kwargs)
        self._platform = kwargs.get("platform", {})
        self._platform_id = self._platform.get("id")
        self._platform_name = kwargs.get("search", "") or self._platform.get("name", "Games")
        self._platform_slug = self._platform.get("slug", "")
        self._platforms = kwargs.get("platforms", [])
        self._search = kwargs.get("search", "")
        self._roms = []
        self._hover_item = None
        self._cover_loading = False
        self._dl_status = None
        self._dl_done = False
        self._dl_result = None
        self._dl_error = None
        self._build_ui()
        if self._search:
            self._start_loading(self.api.search_roms, (self._search, self._platform_id))
        else:
            self._start_loading(self.api.get_roms, (self._platform_id, self._platform_slug))

    def _build_ui(self):
        self._storage_bar = StorageBar((10, 8, 300, 20))
        self._title = Label((10, 36, 400, 24), self._platform_name, theme.font_medium(), theme.HIGHLIGHT)
        self._count_label = Label((10, 62, 300, 18), "", theme.font_small(), theme.LIGHT_GRAY)
        self._list = List((10, 85, 280, 330), item_height=34)
        self._list.on_selection_changed = self._on_game_selected
        self._cover = ImageWidget((310, 85, 300, 200))
        self._game_title = Label((310, 292, 300, 52), "", theme.font_normal(), theme.WHITE, wrap=True, max_lines=2)
        self._regions = RegionFlagsWidget((310, 350, 300, 22))
        self._size_label = Label((310, 378, 300, 20), "", theme.font_small(), theme.LIGHT_GRAY, "center")
        self._dl_label = Label((310, 405, 300, 20), "", theme.font_small(), theme.HIGHLIGHT, "center")
        self._footer = Label((10, 440, 620, 20), "[A] Download  [Y] Details  [R/r] Refresh  [L1/R1] Tab  [B] Back  [PgUp/Dn] Page", theme.font_small(), theme.GRAY, "center")
        self._focus_widgets = [self._list]
        self._focus_idx = 0
        self.widgets = [
            self._storage_bar, self._title, self._count_label,
            self._list, self._cover, self._game_title,
            self._regions, self._size_label,
            self._dl_label, self._footer,
        ]

    def _get_install_path(self, item):
        fn = item.get("file_name", "")
        if isinstance(fn, dict):
            fn = fn.get("name", "")
        if not fn:
            return ""

        platform_path = self.config.get_platform_path(self._platform_slug)
        if platform_path:
            dest_dir = platform_path
        else:
            slug = map_platform_slug(self._platform_slug, self.config.get("platform_mapping"))
            dest_dir = os.path.join(self.config.get("roms_path", "/storage/roms"), slug)
        return os.path.join(dest_dir, fn)

    def _update_selection_panel(self, item):
        if not item:
            self._game_title.text = ""
            self._regions.set_regions([])
            self._size_label.text = "Size: ?"
            self._storage_bar.set_preview(0)
            return

        self._game_title.text = item.get("name", "")
        self._regions.set_regions(item.get("regions", []))
        fsize = item.get("size", 0)
        self._size_label.text = f"Size: {format_filesize(fsize)}"

        dest = self._get_install_path(item)
        preview_size = 0 if not fsize or (dest and os.path.exists(dest)) else fsize
        self._storage_bar.set_preview(preview_size)

    def _extract_file_name(self, r):
        fn = r.get("file_name", r.get("filename", ""))
        if isinstance(fn, dict):
            fn = fn.get("name", "")
        elif not fn:
            files = r.get("files", [])
            if files and isinstance(files[0], dict):
                fn = files[0].get("name", files[0].get("file_name", ""))
            elif files:
                fn = str(files[0])
        if not fn:
            fn = r.get("name", "") + ".zip"
        return fn

    def on_data_loaded(self, roms):
        self._roms = list(roms)
        items = []
        for r in roms:
            items.append({
                "id": r["id"],
                "name": r.get("name", "?"),
                "file_name": self._extract_file_name(r),
                "size": self.api.get_rom_size_bytes(r),
                "summary": r.get("summary", ""),
                "regions": self.api.get_rom_regions(r),
            })
        self._list.set_items(items)
        self._count_label.text = f"{len(items)} games"
        self._on_game_selected(self._list.get_selected())

    def _on_game_selected(self, item):
        if not item:
            return
        self._hover_item = item
        self._cover_loading = False
        self._update_selection_panel(item)
        self._cover.clear()
        self._cover.show_loading()
        fn = item.get("file_name", "")
        if isinstance(fn, dict):
            fn = fn.get("name", "")
        if isinstance(fn, str) and fn:
            cache_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".cache")
            os.makedirs(cache_dir, exist_ok=True)
            basename = os.path.splitext(fn)[0]
            local_cover = os.path.join(cache_dir, f"{item['id']}_{basename}.png")
            local_candidates = _cover_cache_candidates(local_cover)
            from core.log import log
            log(f"_on_game_selected: fn={fn!r} cache={local_cover!r}")
            cached_cover = next((path for path in local_candidates if os.path.exists(path) and os.path.getsize(path) >= 100), None)
            if cached_cover:
                self._cover.load(cached_cover)
                self._cover_loading = True
            else:
                self.app.media_queue.clear()
                self._start_cover_load(item["id"], fn, local_cover)
                self._cover_loading = True
        else:
            from core.log import log
            log(f"_on_game_selected: no file_name for {item.get('name','?')}")

    def _start_cover_load(self, rom_id, file_name, cache_path):
        def worker():
            import urllib.parse as _up
            import traceback as _tb
            slug = self._platform_slug
            found = None
            base_cache = os.path.splitext(cache_path)[0]
            from core.log import log
            try:
                try:
                    rom = self.api.get_rom(rom_id)
                    if isinstance(rom, dict):
                        for key in ("path_cover_small", "path_cover_large", "url_cover"):
                            val = rom.get(key)
                            if not val:
                                continue
                            if key == "url_cover":
                                if "://" not in str(val):
                                    continue
                                target = base_cache + _image_cache_ext(val)
                                if not self.api.download_asset(val, target):
                                    continue
                                sz = os.path.getsize(target) if os.path.exists(target) else 0
                                if sz < 100:
                                    os.remove(target)
                                    continue
                                found = target
                                log(f"Cover: via url_cover {sz}B")
                                break
                            raw = str(val)
                            target = base_cache + _image_cache_ext(raw)
                            if raw.startswith("/assets/"):
                                raw = raw[len("/assets/"):]
                            qs = ""
                            if "?" in raw:
                                raw, qstr = raw.split("?", 1)
                                qs = "?" + _up.urlencode({p.split("=",1)[0]: p.split("=",1)[1] for p in qstr.split("&") if "=" in p})
                            url = f"{self.api.base_url}/api/raw/assets/{_up.quote(raw)}{qs}"
                            if not self.api.download_asset(url, target):
                                continue
                            sz = os.path.getsize(target) if os.path.exists(target) else 0
                            if sz < 100:
                                os.remove(target)
                                log(f"Cover: {key} placeholder {sz}B, skipping")
                                continue
                            found = target
                            log(f"Cover: via {key} {sz}B")
                            break
                except NameError as e:
                    import sys
                    _tb.print_exc(file=sys.stderr)
                    sys.stderr.flush()
                    log(f"Cover: get_rom({rom_id}) NameError: {e}\n{_tb.format_exc()}")
                except Exception as e:
                    log(f"Cover: get_rom({rom_id}) failed: {e}\n{_tb.format_exc()}")
                if not found:
                    try:
                        urls = self.api.get_cover_api_urls(rom_id, slug, file_name)
                        for url in urls:
                            ext = os.path.splitext(url.split("?")[0])[1] or ".png"
                            cp = os.path.splitext(cache_path)[0] + ext
                            if not self.api.download_asset(url, cp):
                                log(f"Cover: {url} failed")
                                continue
                            sz = os.path.getsize(cp) if os.path.exists(cp) else 0
                            if sz < 100:
                                os.remove(cp)
                                log(f"Cover: {url} placeholder {sz}B, skipping")
                                continue
                            found = cp
                            log(f"Cover: via constructed URL {sz}B")
                            break
                    except Exception as e:
                        log(f"Cover: constructed URLs failed: {e}\n{_tb.format_exc()}")
                if found and os.path.exists(found):
                    log(f"Cover: loading {found}")
                    self._cover.load(found)
            except Exception as e:
                log(f"Cover: worker crashed: {e}\n{_tb.format_exc()}")
        self.app.media_queue.submit(worker)

    def _switch_platform(self, direction):
        if not self._platforms:
            return
        idx = -1
        for i, p in enumerate(self._platforms):
            if p.get("id") == self._platform_id:
                idx = i
                break
        if idx < 0:
            return
        idx = (idx + direction) % len(self._platforms)
        p = self._platforms[idx]
        self.app.sm.switch("games", platform=p, platforms=self._platforms)

    def handle_action(self, action):
        if action == "up":
            self._list.move_up()
        elif action == "down":
            self._list.move_down()
        elif action == "pageup" or action == "left":
            self._list.move_page_up()
        elif action == "pagedown" or action == "right":
            self._list.move_page_down()
        elif action == "prev_tab":
            self._switch_platform(-1)
        elif action == "next_tab":
            self._switch_platform(1)
        elif action == "confirm":
            item = self._list.get_selected()
            if item:
                self._download_rom(item)
        elif action == "extra":
            item = self._list.get_selected()
            if item:
                self.app.sm.switch("detail", rom=item, platform=self._platform)
        elif action == "back":
            self.app.sm.switch("platforms")
        elif action == "refresh":
            self._start_loading(self.api.refresh_roms, (self._platform_id,))
        elif action == "quit":
            self.app.quit()

    def _download_rom(self, item):
        fn = item.get("file_name", "")
        if isinstance(fn, dict):
            fn = fn.get("name", "")
        if not fn:
            return

        dest = self._get_install_path(item)
        existed = os.path.exists(dest)
        self._dl_label.text = "Updating media..." if existed else "Downloading..."
        self._dl_done = False
        self._dl_result = None
        self._dl_error = None

        def worker():
            try:
                if not existed:
                    self.api.download_rom(item["id"], fn, dest)
                sync_result = sync_downloaded_rom(self.api, item, self._platform_slug, dest)
                sync_result["existing"] = existed
                self._dl_result = sync_result
            except Exception as e:
                self._dl_error = str(e)
            self._dl_done = True
        self.app.rom_queue.submit(worker)

    def update(self, dt):
        super().update(dt)
        self._storage_bar.get_storage_info()
        self._check_load(self.on_data_loaded)
        if self._dl_done:
            self._dl_done = False
            if self._dl_error:
                self._dl_label.text = f"Failed: {self._dl_error}"
            elif self._dl_result:
                for warning in self._dl_result.get("errors", []):
                    log(f"ROM sync warning: {warning}")
                if self._dl_result.get("existing"):
                    self._dl_label.text = "Exists: media + gamelist updated" if not self._dl_result.get("errors") else "Exists: media/gamelist partial"
                else:
                    self._dl_label.text = f"Saved: {self._dl_result.get('dest_path', '')}" if not self._dl_result.get("errors") else "Saved: media/gamelist partial"
                self._storage_bar.set_preview(0)
            self.app.needs_rescan = True


class GameDetailScreen(Screen):
    def on_enter(self, **kwargs):
        super().on_enter(**kwargs)
        self._rom = kwargs.get("rom", {})
        self._platform = kwargs.get("platform", {})
        self._rom_id = self._rom.get("id")
        self._rom_name = self._rom.get("name", "?")
        self._file_name = self._rom.get("file_name", "")
        self._download_done = False
        self._download_result = None
        self._build_ui()
        self._start_loading(self.api.get_rom, (self._rom_id,))

    def _build_ui(self):
        self._cover = ImageWidget((20, 20, 200, 200))
        self._lbl_name = Label((240, 20, 380, 28), self._rom_name, theme.font_medium(), theme.HIGHLIGHT)
        self._lbl_size = Label((240, 52, 380, 20), "", theme.font_small(), theme.LIGHT_GRAY)
        self._lbl_genre = Label((240, 74, 380, 20), "", theme.font_small(), theme.LIGHT_GRAY)
        self._lbl_year = Label((240, 96, 380, 20), "", theme.font_small(), theme.LIGHT_GRAY)
        self._lbl_dev = Label((240, 118, 380, 20), "", theme.font_small(), theme.LIGHT_GRAY)
        self._desc = Label((240, 145, 380, 180), "", theme.font_small(), theme.WHITE)
        self._btn_download = Button((240, 340, 200, 40), "[A] Download ROM", self._download_rom, theme.ACCENT2)
        self._btn_back = Button((460, 340, 160, 40), "[B] Back", self._go_back, theme.GRAY)
        self._progress = ProgressBar((20, 400, 600, 20))
        self._progress.visible = False
        self._status = Label((20, 430, 600, 20), "", theme.font_small(), theme.GREEN, "center")
        self._focus_idx = 0
        self._focus_widgets = [self._btn_download, self._btn_back]
        self._focus_widgets[0].focused = True
        self.widgets = [
            self._cover, self._lbl_name, self._lbl_size,
            self._lbl_genre, self._lbl_year, self._lbl_dev,
            self._desc, self._btn_download, self._btn_back,
            self._progress, self._status,
        ]

    def on_data_loaded(self, detail):
        if not detail:
            return
        name = detail.get("name", self._rom_name)
        self._lbl_name.text = name
        fsize = self.api.get_rom_size_bytes(detail)
        self._lbl_size.text = f"Size: {format_filesize(fsize)}"
        meta = detail.get("metadata", detail)
        if isinstance(meta, dict):
            self._lbl_genre.text = f"Genre: {meta.get('genre', meta.get('genres', ''))}"
            self._lbl_year.text = f"Year: {meta.get('year', meta.get('release_date', ''))}"
            self._lbl_dev.text = f"Developer: {meta.get('developer', meta.get('company', ''))}"
            d = meta.get("description", meta.get("summary", ""))
            if isinstance(d, str):
                self._desc.text = d[:500] if len(d) > 500 else d

    def _download_rom(self):
        if not self._file_name:
            self._status.text = "No filename available"
            return
            
        # Check for platform-specific path first
        platform_path = self.config.get_platform_path(self._platform.get("slug", ""))
        if platform_path:
            dest_dir = platform_path
        else:
            # Fall back to original behavior
            slug = map_platform_slug(self._platform.get("slug", ""), self.config.get("platform_mapping"))
            dest_dir = os.path.join(self.config.get("roms_path", "/storage/roms"), slug)
            
        self._dest = os.path.join(dest_dir, self._file_name)
        existed = os.path.exists(self._dest)

        self._btn_download.visible = False
        self._progress.visible = True
        self._progress.progress = 0
        self._progress.text = "Updating media..." if existed else "Starting download..."

        def progress_cb(pct):
            self._progress.progress = pct
            self._progress.text = f"{int(pct * 100)}%"

        def download():
            try:
                if not existed:
                    self.api.download_rom(self._rom_id, self._file_name, self._dest, progress_cb)
                result = sync_downloaded_rom(self.api, self._rom, self._platform.get("slug", ""), self._dest)
                result["existing"] = existed
                return result
            except Exception as e:
                return str(e)

        def done(result):
            if result is True:
                self._status.text = f"Downloaded to {dest}"
                self._progress.visible = False
            else:
                self._status.text = f"Failed: {result}"
                self._progress.visible = False
                self._btn_download.visible = True

        self._download_done = False
        self._download_result = None

        def worker():
            self._download_result = download()
            self._download_done = True
        self.app.rom_queue.submit(worker)

    def _go_back(self):
        self.app.sm.switch("games", platform=self._platform)

    def handle_action(self, action):
        if action == "up":
            self._focus_idx = (self._focus_idx - 1) % len(self._focus_widgets)
            self._update_focus()
        elif action == "down":
            self._focus_idx = (self._focus_idx + 1) % len(self._focus_widgets)
            self._update_focus()
        elif action == "confirm":
            self._focus_widgets[self._focus_idx].activate()
        elif action == "back":
            self._go_back()
        elif action == "quit":
            self.app.quit()

    def _update_focus(self):
        for i, w in enumerate(self._focus_widgets):
            w.focused = (i == self._focus_idx)

    def update(self, dt):
        super().update(dt)
        if self._check_load(self._on_detail_loaded):
            pass
        if self._download_done:
            self._download_done = False
            result = self._download_result
            if isinstance(result, dict):
                for warning in result.get("errors", []):
                    log(f"ROM sync warning: {warning}")
                if result.get("existing"):
                    self._status.text = "Already present: media + gamelist updated" if not result.get("errors") else "Already present: metadata partial"
                else:
                    self._status.text = f"Downloaded to {self._dest}" if not result.get("errors") else "Downloaded: metadata partial"
                self._progress.visible = False
                self.app.needs_rescan = True
            else:
                self._status.text = f"Failed: {result}"
                self._progress.visible = False
                self._btn_download.visible = True

    def _on_detail_loaded(self, detail):
        self.on_data_loaded(detail)


class SettingsScreen(Screen):
    def on_enter(self, **kwargs):
        super().on_enter(**kwargs)
        self._build_ui()

    def _build_ui(self):
        y = 10
        self._title = Label((15, y, 400, 28), "Settings", theme.font_large(), theme.HIGHLIGHT)
        y += 38

        self._lbl_url = Label((15, y, 400, 16), "Server URL", theme.font_small(), theme.LIGHT_GRAY)
        y += 18
        self._input_url = TextInput((15, y, 610, 32), password=False)
        self._input_url.text = self.config.get("server_url", "")
        self._input_url.on_done = self._on_url_done
        self._input_url.on_change = lambda t: self.config.set("server_url", t.strip())
        y += 42

        self._lbl_user = Label((15, y, 200, 16), "API Token", theme.font_small(), theme.LIGHT_GRAY)
        y += 18

        if self.api.is_authenticated:
            self._btn_login = Button((15, y, 280, 36), "[A] Logout", self._do_logout, theme.RED)
        else:
            self._btn_login = Button((15, y, 280, 36), "[A] Set Token", self._do_login, theme.ACCENT)
        y += 46

        # Save sync is temporarily disabled until the RomM save/state APIs land.
        # self._btn_sync = Button((15, y, 280, 36), "[X] Save Sync Manager", self._open_sync, theme.ACCENT)
        # y += 46

        ct = self.config.get("image_type", "screenshot")
        self._btn_image_type = Button((15, y, 280, 36), f"[Y] Image: {ct}", self._cycle_image_type, theme.ACCENT)
        y += 50

        self._btn_quit = Button((15, y, 260, 36), "[Start+Select] Quit", self._quit_app, theme.RED)

        self._lbl_version = Label((490, 450, 140, 20), get_display_version(), theme.font_small(), theme.GRAY)

        self._osk = OSKeyboard((60, 200, 520, 220))
        self._focus_idx = 0
        self._focus_widgets = [self._input_url, self._btn_login, self._btn_image_type, self._btn_quit]
        self._focus_widgets[0].focused = True

        self.widgets = [
            self._title, self._lbl_url, self._input_url,
            self._lbl_user, self._btn_login,
            self._btn_image_type, self._btn_quit, self._lbl_version, self._osk,
        ]

    def _cycle_image_type(self):
        types = ["screenshot", "cover", "titlescreen"]
        cur = self.config.get("image_type", "screenshot")
        idx = (types.index(cur) + 1) % len(types) if cur in types else 0
        self.config.set("image_type", types[idx])
        self._btn_image_type.text = f"[Y] Image: {types[idx]}"

    def _on_url_done(self, text):
        self.config.set("server_url", text.strip())

    def _do_login(self):
        if self.api.is_authenticated:
            self._do_logout()
        else:
            self.app.sm.switch("login")

    def _do_logout(self):
        self.api.logout()
        self._build_ui()

    # def _open_sync(self):
    #     self.app.sm.switch("sync")

    def _go_back(self):
        if self.api.is_authenticated and self.config.get("server_url"):
            self.app.sm.switch("platforms")
        else:
            self._btn_back.text = "Need server URL + login"

    def _quit_app(self):
        self.app.quit()

    def handle_action(self, action):
        if self._osk.visible:
            if action == "up":
                self._osk.move_up()
            elif action == "down":
                self._osk.move_down()
            elif action == "left":
                self._osk.move_left()
            elif action == "right":
                self._osk.move_right()
            elif action == "confirm":
                self._osk.activate()
            elif action == "back":
                self._osk.visible = False
                self._update_focus()
            return
        if action == "up":
            if self._input_url.focused:
                pass
            else:
                self._focus_idx = (self._focus_idx - 1) % len(self._focus_widgets)
                self._update_focus()
        elif action == "down":
            if self._input_url.focused:
                self._input_url.focused = False
                self._focus_idx = 1
                self._update_focus()
            else:
                self._focus_idx = (self._focus_idx + 1) % len(self._focus_widgets)
                self._update_focus()
        elif action == "confirm":
            self._focus_widgets[self._focus_idx].activate()
        elif action == "back":
            self._go_back()
        elif action == "extra":
            w = self._focus_widgets[self._focus_idx]
            if isinstance(w, Button):
                w.activate()
            # else:
            #     self._open_sync()
        elif action == "alt":
            focused = self._focus_widgets[self._focus_idx]
            if isinstance(focused, TextInput):
                self._osk.set_target(focused)
                self._osk.visible = not self._osk.visible

    def _update_focus(self):
        for i, w in enumerate(self._focus_widgets):
            w.focused = (i == self._focus_idx)

    def handle_event(self, event):
        super().handle_event(event)
        self._input_url.handle_event(event)


class SaveSyncScreen(Screen):
    def on_enter(self, **kwargs):
        super().on_enter(**kwargs)
        self._running = False
        self._build_ui()

    def _build_ui(self):
        self._title = Label((20, 20, 400, 30), "Save Sync Manager", theme.font_large(), theme.HIGHLIGHT)

        self._btn_download = Button((20, 70, 290, 44), "[A] Download All (RomM -> Device)", self._run_download, theme.ACCENT)
        self._btn_upload = Button((330, 70, 290, 44), "[X] Upload All (Device -> RomM)", self._run_upload, theme.ACCENT2)
        self._btn_sync = Button((20, 125, 600, 44), "[Y] SYNC (bidirectional)", self._run_sync, theme.HIGHLIGHT)

        last_sync = self.config.get("last_sync", "")
        ls_text = f"Last sync: {last_sync}" if last_sync else "Last sync: never"
        self._lbl_last = Label((20, 180, 600, 20), ls_text, theme.font_small(), theme.LIGHT_GRAY)

        self._progress = ProgressBar((20, 210, 600, 24))
        self._progress.visible = False

        self._log = LogPanel((20, 245, 600, 185), max_lines=14)

        self._btn_back = Button((20, 440, 160, 32), "[B] Back", self._go_back, theme.GRAY)

        self._focus_idx = 0
        self._focus_widgets = [self._btn_download, self._btn_upload, self._btn_sync, self._btn_back]
        self._focus_widgets[0].focused = True

        self.widgets = [
            self._title, self._btn_download, self._btn_upload, self._btn_sync,
            self._lbl_last, self._progress, self._log, self._btn_back,
        ]

    def _run_download(self):
        self._run("download")

    def _run_upload(self):
        self._run("upload")

    def _run_sync(self):
        self._run("sync")

    def _run(self, mode):
        if self._running:
            return
        self._running = True
        self._log.clear()
        self._progress.visible = True
        self._progress.progress = 0
        self._progress.text = "Starting..."
        for w in self._focus_widgets:
            w.focused = False

        def worker():
            self._log_add(f"Starting {mode}...")
            try:
                if mode == "download":
                    self.sync_engine.download_all()
                elif mode == "upload":
                    self.sync_engine.upload_all()
                elif mode == "sync":
                    self.sync_engine.sync_all()
            except Exception as e:
                self._log_add(f"Fatal error: {e}", theme.RED)

        def monitor():
            while self._running:
                p = self.sync_engine.progress
                total = p.get("total", 0)
                done = p.get("done", 0)
                current = p.get("current", "")
                errors = p.get("errors", [])
                self._progress.progress = (done / total) if total > 0 else 0
                self._progress.text = f"{done}/{total}" if total > 0 else current
                for err in errors:
                    self._log_add(f"ERROR: {err}", theme.RED)
                if current and not current.startswith("ERROR:"):
                    self._log_add(current)
                if current in ("Download complete", "Cancelled") or current.endswith("complete") or "Cancelled" in current:
                    self._running = False
                    self._progress.visible = False
                    self._log_add("Done!", theme.GREEN)
                    self._restore_focus()
                    break
                threading.Event().wait(0.1)

        t = threading.Thread(target=worker, daemon=True)
        t.start()
        mt = threading.Thread(target=monitor, daemon=True)
        mt.start()

    def _log_add(self, msg, color=theme.WHITE):
        self._log.add(msg, color)

    def _restore_focus(self):
        self._focus_widgets[self._focus_idx].focused = True
        for w in self._focus_widgets:
            self._log_add(f"  widget focus: {w.text if hasattr(w, 'text') else '?'}")

    def handle_action(self, action):
        if action == "up":
            self._focus_idx = (self._focus_idx - 1) % len(self._focus_widgets)
            self._update_focus()
        elif action == "down":
            self._focus_idx = (self._focus_idx + 1) % len(self._focus_widgets)
            self._update_focus()
        elif action == "confirm":
            self._focus_widgets[self._focus_idx].activate()
        elif action == "extra":
            self._run_upload()
        elif action == "alt":
            self._run_sync()
        elif action == "back":
            self._go_back()
        elif action == "quit":
            self.app.quit()

    def _update_focus(self):
        for i, w in enumerate(self._focus_widgets):
            w.focused = (i == self._focus_idx)

    def _go_back(self):
        self.app.sm.switch("settings" if self._focus_idx else "platforms")


class LoginScreen(Screen):
    def on_enter(self, **kwargs):
        super().on_enter(**kwargs)
        self._login_done = False
        self._login_result = None
        self._build_ui()

    def _build_ui(self):
        self._title = Label((20, 30, 600, 30), "API Token", theme.font_large(), theme.HIGHLIGHT, "center")

        self._input_token = TextInput((60, 100, 520, 36), "Paste API token from RomM UI")
        self._input_token.focused = True

        self._btn_login = Button((200, 170, 240, 44), "[A] SAVE TOKEN", self._do_login, theme.ACCENT2)
        self._status = Label((20, 230, 600, 24), "", theme.font_small(), theme.GREEN, "center")
        self._btn_back = Button((220, 280, 200, 40), "[B] Cancel", self._go_back, theme.GRAY)

        self._osk = OSKeyboard((60, 340, 520, 160))
        self._focus_idx = 0
        self._focus_widgets = [self._input_token, self._btn_login, self._btn_back]
        self._focus_widgets[0].focused = True

        self.widgets = [
            self._title, self._input_token,
            self._btn_login, self._status, self._btn_back, self._osk,
        ]

    def _do_login(self):
        token = self._input_token.text.strip()
        log(f"LoginScreen: server_url={self.config.get('server_url')!r}")
        if not self.config.get("server_url"):
            self._status.text = "Set Server URL in Settings first"
            self._status.color = theme.RED
            return
        if not token:
            self._status.text = "Paste your API token"
            self._status.color = theme.RED
            return
        log(f"LoginScreen: validating token len={len(token)}")
        self._status.text = "Validating token..."
        self._status.color = theme.LIGHT_GRAY
        self._btn_login.visible = False

        self._login_done = False
        self._login_result = None

        def worker():
            log(f"LoginScreen: worker starting...")
            result = self.api.set_token(token)
            log(f"LoginScreen: worker result={result}")
            self._login_result = result
            self._login_done = True
        t = threading.Thread(target=worker, daemon=True)
        t.start()

    def _go_back(self):
        self.app.sm.switch("settings")

    def handle_action(self, action):
        if action == "up":
            self._focus_idx = (self._focus_idx - 1) % len(self._focus_widgets)
            self._update_focus()
        elif action == "down":
            self._focus_idx = (self._focus_idx + 1) % len(self._focus_widgets)
            self._update_focus()
        elif action == "confirm":
            self._focus_widgets[self._focus_idx].activate()
        elif action == "back":
            self._go_back()
        elif action == "alt":
            focused = self._focus_widgets[self._focus_idx]
            if isinstance(focused, TextInput):
                self._osk.set_target(focused)
                self._osk.visible = not self._osk.visible
        elif action == "quit":
            self.app.quit()

    def _update_focus(self):
        for i, w in enumerate(self._focus_widgets):
            w.focused = (i == self._focus_idx)

    def handle_event(self, event):
        super().handle_event(event)
        self._input_token.handle_event(event)
        self._osk.handle_event(event)

    def update(self, dt):
        super().update(dt)
        if self._login_done:
            self._login_done = False
            self._btn_login.visible = True
            if self._login_result:
                self._status.text = "Token valid!"
                self._status.color = theme.GREEN
                self.app.sm.switch("platforms")
            else:
                self._status.text = "Token invalid - check URL and token"
                self._status.color = theme.RED
