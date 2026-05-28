import os
import threading
import time


PLATFORM_SLUG_MAP = {
    "snes": "snes",
    "nes": "nes",
    "nintendo-64": "n64",
    "game-boy": "gb",
    "game-boy-color": "gbc",
    "game-boy-advance": "gba",
    "nintendo-ds": "nds",
    "psx": "psx",
    "sega-genesis": "megadrive",
    "sega-master-system": "mastersystem",
    "sega-game-gear": "gamegear",
    "sega-32x": "sega32x",
    "sega-cd": "segacd",
    "atari-2600": "atari2600",
    "atari-7800": "atari7800",
    "atari-lynx": "lynx",
    "neo-geo-pocket": "ngp",
    "neo-geo-pocket-color": "ngpc",
    "pc-engine": "pcengine",
    "turbografx-16": "pcengine",
    "wonderswan": "wonderswan",
    "wonderswan-color": "wonderswancolor",
    "mame": "mame",
    "fba": "fba",
    "fbn": "fba",
    "psp": "psp",
    "nintendo-3ds": "3ds",
    "sega-saturn": "saturn",
    "sega-dreamcast": "dreamcast",
    "playstation-2": "ps2",
}


def format_timestamp(ts):
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts)) if ts else "never"


def format_filesize(size_bytes):
    if size_bytes is None:
        return "?"
    if size_bytes < 1024:
        return f"{size_bytes}B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f}KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f}MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.2f}GB"


def get_storage_info(path):
    try:
        stat = os.statvfs(path)
        free = stat.f_bavail * stat.f_frsize
        total = stat.f_blocks * stat.f_frsize
        used = total - free
        return used, total
    except (OSError, FileNotFoundError):
        return 0, 0


def map_platform_slug(romm_slug, custom_map=None):
    mapping = dict(PLATFORM_SLUG_MAP)
    if custom_map:
        mapping.update(custom_map)
    return mapping.get(romm_slug, romm_slug)


class SyncEngine:
    def __init__(self, config, api):
        self.config = config
        self.api = api
        self._cancel = False
        self._progress = {"total": 0, "done": 0, "current": "", "errors": []}

    def cancel(self):
        self._cancel = True

    def _reset_progress(self):
        self._cancel = False
        self._progress = {"total": 0, "done": 0, "current": "", "errors": []}

    def _report(self, msg):
        self._progress["current"] = msg

    def _inc(self):
        self._progress["done"] += 1

    def _error(self, msg):
        self._progress["errors"].append(msg)
        self._report(f"ERROR: {msg}")

    @property
    def progress(self):
        return dict(self._progress)

    # --- Download: RomM -> Device ---

    def download_all(self):
        self._reset_progress()
        self._report("Fetching platforms...")
        try:
            platforms = self.api.get_platforms()
        except Exception as e:
            self._error(f"Failed to get platforms: {e}")
            return

        tasks = []
        for plat in platforms:
            slug = map_platform_slug(plat.get("slug", ""), self.config.get("platform_mapping"))
            saves_dir = os.path.join(self.config.get("saves_path", "/storage/roms/saves"), slug)
            states_dir = os.path.join(self.config.get("states_path", "/storage/roms/states"), slug)
            tasks.append((plat, saves_dir, states_dir))

        total = len(tasks)
        self._progress["total"] = total

        for plat, saves_dir, states_dir in tasks:
            if self._cancel:
                self._report("Cancelled")
                return

            pid = plat.get("id")
            pname = plat.get("name", "?")
            slug = map_platform_slug(plat.get("slug", ""), self.config.get("platform_mapping"))
            self._report(f"Checking {pname}...")

            try:
                saves = self.api.get_saves()
                states = self.api.get_states()

                for s in saves:
                    if s.get("rom_id") is None:
                        continue
                    rom_id = s["rom_id"]
                    fname = s.get("file_name", "save.srm")
                    dest = os.path.join(saves_dir, fname)
                    sname = f"{rom_id}/{fname}"
                    self._report(f"Downloading save {sname}...")
                    if not os.path.exists(dest):
                        try:
                            self.api.download_save(s.get("id"), fname, dest)
                            self._report(f"Downloaded save {sname}")
                        except Exception as e:
                            self._error(f"Save {sname}: {e}")
                    self._inc()

                for s in states:
                    if s.get("rom_id") is None:
                        continue
                    rom_id = s["rom_id"]
                    fname = s.get("file_name", "state.state")
                    dest = os.path.join(states_dir, fname)
                    sname = f"{rom_id}/{fname}"
                    self._report(f"Downloading state {sname}...")
                    if not os.path.exists(dest):
                        try:
                            self.api.download_state(s.get("id"), fname, dest)
                            self._report(f"Downloaded state {sname}")
                        except Exception as e:
                            self._error(f"State {sname}: {e}")
                    self._inc()

            except Exception as e:
                self._error(f"{pname}: {e}")

        self.config.set("last_sync", str(int(time.time())))
        self._report("Download complete")

    # --- Upload: Device -> RomM ---

    def upload_all(self):
        self._reset_progress()
        self._report("Fetching platforms...")
        try:
            platforms = self.api.get_platforms()
        except Exception as e:
            self._error(f"Failed to get platforms: {e}")
            return

        for plat in platforms:
            if self._cancel:
                self._report("Cancelled")
                return

            pid = plat.get("id")
            pname = plat.get("name", "?")
            slug = map_platform_slug(plat.get("slug", ""), self.config.get("platform_mapping"))
            saves_dir = os.path.join(self.config.get("saves_path", "/storage/roms/saves"), slug)
            states_dir = os.path.join(self.config.get("states_path", "/storage/roms/states"), slug)

            self._report(f"Scanning {pname} local files...")

            local_saves = []
            local_states = []
            if os.path.isdir(saves_dir):
                local_saves = [os.path.join(saves_dir, f) for f in os.listdir(saves_dir)]
            if os.path.isdir(states_dir):
                local_states = [os.path.join(states_dir, f) for f in os.listdir(states_dir)]

            if not local_saves and not local_states:
                self._report(f"No local files for {pname}")
                continue

            try:
                roms = self.api.get_roms(pid)
            except Exception as e:
                self._error(f"{pname}: failed to list ROMs - {e}")
                continue

            rom_map = {}
            for r in roms:
                for rf in r.get("files", []):
                    rom_map[rf] = r["id"]

            remote_saves = {}
            remote_states = {}
            try:
                for s in self.api.get_saves():
                    remote_saves[s.get("file_name", "")] = s
                for s in self.api.get_states():
                    remote_states[s.get("file_name", "")] = s
            except Exception:
                pass

            total_local = len(local_saves) + len(local_states)
            self._progress["total"] = total_local
            self._progress["done"] = 0

            for fp in local_saves:
                if self._cancel:
                    return
                fname = os.path.basename(fp)
                local_mtime = os.path.getmtime(fp)
                self._report(f"Processing save {fname}...")

                if fname in remote_saves:
                    remote_mtime = remote_saves[fname].get("updated_at", 0)
                    if isinstance(remote_mtime, str):
                        remote_mtime = 0
                    if local_mtime <= remote_mtime:
                        self._report(f"Save {fname} already up to date")
                        self._inc()
                        continue

                found_rom_id = self._match_file_to_rom(fname, rom_map, pid)
                if found_rom_id is None:
                    self._error(f"Save {fname}: no matching ROM found on server")
                    self._inc()
                    continue

                try:
                    self.api.upload_save(found_rom_id, fp)
                    self._report(f"Uploaded save {fname}")
                except Exception as e:
                    self._error(f"Save {fname}: {e}")
                self._inc()

            for fp in local_states:
                if self._cancel:
                    return
                fname = os.path.basename(fp)
                self._report(f"Processing state {fname}...")

                if fname in remote_states:
                    self._report(f"State {fname} already on server")
                    self._inc()
                    continue

                found_rom_id = self._match_file_to_rom(fname, rom_map, pid)
                if found_rom_id is None:
                    self._error(f"State {fname}: no matching ROM found")
                    self._inc()
                    continue

                try:
                    self.api.upload_state(found_rom_id, fp)
                    self._report(f"Uploaded state {fname}")
                except Exception as e:
                    self._error(f"State {fname}: {e}")
                self._inc()

        self.config.set("last_sync", str(int(time.time())))

    def _match_file_to_rom(self, filename, rom_map, platform_id):
        basename = os.path.splitext(filename)[0]
        for rom_fname, rom_id in rom_map.items():
            if os.path.splitext(rom_fname)[0] == basename or basename in rom_fname or rom_fname.startswith(basename):
                return rom_id
        return None

    def sync_all(self):
        self.download_all()
        if not self._cancel:
            self.upload_all()
