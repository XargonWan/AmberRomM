import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.version import get_app_version, get_display_version


class TestVersion(unittest.TestCase):
    def test_get_app_version_reads_latest_changelog_entry(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            changelog_path = os.path.join(temp_dir, "CHANGELOG.md")
            with open(changelog_path, "w", encoding="utf-8") as changelog:
                changelog.write("# Changelog\n\n## v0.2.0\n\n- Latest\n\n## v0.1.9\n")

            self.assertEqual(get_app_version(changelog_path), "0.2.0")
            self.assertEqual(get_display_version(changelog_path), "v0.2.0")

    def test_get_app_version_falls_back_to_unknown_without_version_entry(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            changelog_path = os.path.join(temp_dir, "CHANGELOG.md")
            with open(changelog_path, "w", encoding="utf-8") as changelog:
                changelog.write("# Changelog\n\n## Unreleased\n")

            self.assertEqual(get_app_version(changelog_path), "unknown")
            self.assertEqual(get_display_version(changelog_path), "unknown")

    def test_get_app_version_falls_back_to_unknown_when_file_is_missing(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            changelog_path = os.path.join(temp_dir, "missing.md")

            self.assertEqual(get_app_version(changelog_path), "unknown")
            self.assertEqual(get_display_version(changelog_path), "unknown")