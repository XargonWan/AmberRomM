import os
import re


_UNKNOWN_VERSION = "unknown"
_VERSION_HEADER_RE = re.compile(r"^## v(?P<version>.+?)\s*$")


def _default_changelog_path():
    core_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(os.path.dirname(core_dir), "CHANGELOG.md")


def get_app_version(changelog_path=None):
    path = changelog_path or _default_changelog_path()
    try:
        with open(path, "r", encoding="utf-8") as changelog:
            for line in changelog:
                match = _VERSION_HEADER_RE.match(line.strip())
                if match:
                    version = match.group("version").strip()
                    if version:
                        return version
    except OSError:
        pass
    return _UNKNOWN_VERSION


def get_display_version(changelog_path=None):
    version = get_app_version(changelog_path=changelog_path)
    if version == _UNKNOWN_VERSION:
        return version
    return f"v{version}"