import configparser
import os

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_DIR = os.environ.get("AMBEROMM_EXEC_DIR", "") or APP_DIR
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.ini")

DEFAULT_CONFIG = {
    "server_url": "",
    "token": "",
    "username": "",
    "roms_path": "/storage/roms",
    "saves_path": "/storage/roms/saves",
    "states_path": "/storage/roms/states",
    "last_sync": "",
    "cache_max_mb": 50,
    "image_type": "screenshot",
}


class Config:
    def __init__(self):
        self._cp = configparser.ConfigParser(interpolation=None)
        self._cp.optionxform = str
        self._cp["RomM"] = {}
        self.load()

    def load(self):
        if os.path.exists(CONFIG_PATH):
            try:
                self._cp.read(CONFIG_PATH)
            except configparser.Error:
                pass
        if "RomM" not in self._cp:
            self._cp["RomM"] = {}
        for k, v in DEFAULT_CONFIG.items():
            if k not in self._cp["RomM"]:
                self._cp["RomM"][k] = str(v) if not isinstance(v, dict) else str(v)

    def save(self):
        try:
            with open(CONFIG_PATH, "w") as f:
                self._cp.write(f)
        except IOError:
            pass

    def get(self, key, default=None):
        section = self._cp["RomM"]
        if key not in section:
            return default
        val = section[key]
        if key in DEFAULT_CONFIG and isinstance(DEFAULT_CONFIG[key], bool):
            return self._cp.getboolean("RomM", key)
        if key in DEFAULT_CONFIG and isinstance(DEFAULT_CONFIG[key], int):
            return self._cp.getint("RomM", key)
        if key in DEFAULT_CONFIG and isinstance(DEFAULT_CONFIG[key], dict):
            import json
            try:
                return json.loads(val) if val else {}
            except (json.JSONDecodeError, TypeError):
                return {}
        return val

    def set(self, key, value):
        if isinstance(value, dict):
            import json
            value = json.dumps(value)
        self._cp["RomM"][key] = str(value)
        self.save()

    def clear_auth(self):
        self._cp["RomM"]["token"] = ""
        self._cp["RomM"]["username"] = ""
        self.save()

    def get_platform_path(self, platform_code):
        """Get the platform-specific path from the [platforms] section, replacing $roms with the roms_path."""
        if not self._cp.has_section("platforms"):
            return None
        if not self._cp.has_option("platforms", platform_code):
            return None
        path = self._cp.get("platforms", platform_code)
        roms_path = self.get("roms_path", "/storage/roms")
        return path.replace("$roms", roms_path)
