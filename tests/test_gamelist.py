import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.gamelist import sync_downloaded_rom


class DummyAPI:
    def __init__(self, rom_detail=None, media=None, payloads=None):
        self._rom_detail = rom_detail or {}
        self._media = media or {"images": [], "videos": []}
        self._payloads = payloads or {}

    def get_rom(self, rom_id):
        return dict(self._rom_detail)

    def get_rom_media_urls(self, rom, platform_slug, file_name):
        return {
            "images": list(self._media.get("images", [])),
            "videos": list(self._media.get("videos", [])),
        }

    def download_asset(self, url, dest_path, progress_callback=None):
        payload = self._payloads.get(url)
        if payload is None:
            return False
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        with open(dest_path, "wb") as fh:
            fh.write(payload)
        return True


class TestGamelistSync(unittest.TestCase):
    def test_sync_downloaded_rom_falls_back_to_png_for_php_image_urls(self):
        rom = {
            "id": 55,
            "name": "Test Game",
        }
        api = DummyAPI(
            rom_detail=rom,
            media={
                "images": ["https://example.com/mediaJeu.php?media=box-2D(us)"],
            },
            payloads={
                "https://example.com/mediaJeu.php?media=box-2D(us)": b"i" * 200,
            },
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            rom_path = os.path.join(tmpdir, "Test Game.zip")
            with open(rom_path, "wb") as fh:
                fh.write(b"rom")

            result = sync_downloaded_rom(api, rom, "snes", rom_path)

            self.assertEqual(result["errors"], [])
            self.assertTrue(result["image_path"].endswith("-image.png"))
            tree = ET.parse(result["gamelist_path"])
            game = tree.getroot().find("game")
            self.assertEqual(game.findtext("image"), "./images/Test Game-image.png")

    def test_sync_downloaded_rom_writes_media_and_gamelist(self):
        rom = {
            "id": 42,
            "name": "U.N. Squadron",
            "summary": "Side-scrolling shooter.",
            "developer": "Capcom",
            "players": 2,
            "rating": 80,
            "year": 1989,
        }
        api = DummyAPI(
            rom_detail=rom,
            media={
                "images": ["https://cdn.example.com/un-squadron.jpg"],
                "videos": ["https://cdn.example.com/un-squadron.mp4"],
            },
            payloads={
                "https://cdn.example.com/un-squadron.jpg": b"j" * 200,
                "https://cdn.example.com/un-squadron.mp4": b"v" * 4096,
            },
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            rom_path = os.path.join(tmpdir, "U.N. Squadron (USA).zip")
            with open(rom_path, "wb") as fh:
                fh.write(b"rom")

            result = sync_downloaded_rom(api, rom, "snes", rom_path)

            self.assertEqual(result["errors"], [])
            self.assertTrue(os.path.exists(result["image_path"]))
            self.assertTrue(os.path.exists(result["video_path"]))
            tree = ET.parse(result["gamelist_path"])
            games = tree.getroot().findall("game")
            self.assertEqual(len(games), 1)
            self.assertEqual(games[0].findtext("path"), "./U.N. Squadron (USA).zip")
            self.assertEqual(games[0].attrib.get("id"), "42")
            self.assertEqual(games[0].findtext("name"), "U.N. Squadron")
            self.assertEqual(games[0].findtext("desc"), "Side-scrolling shooter.")
            self.assertEqual(games[0].findtext("image"), "./images/U.N. Squadron (USA)-image.jpg")
            self.assertEqual(games[0].findtext("thumbnail"), "./images/U.N. Squadron (USA)-image.jpg")
            self.assertEqual(games[0].findtext("video"), "./videos/U.N. Squadron (USA)-video.mp4")
            self.assertEqual(games[0].findtext("developer"), "Capcom")
            self.assertEqual(games[0].findtext("players"), "2")
            self.assertEqual(games[0].findtext("rating"), "0.80000")
            self.assertEqual(games[0].findtext("releasedate"), "19890101T000000")

    def test_sync_downloaded_rom_updates_existing_entry_without_duplicates(self):
        rom = {
            "id": 7,
            "name": "ActRaiser",
            "summary": "New summary.",
        }
        api = DummyAPI(rom_detail=rom)

        with tempfile.TemporaryDirectory() as tmpdir:
            rom_path = os.path.join(tmpdir, "ActRaiser.sfc")
            with open(rom_path, "wb") as fh:
                fh.write(b"rom")

            gamelist_path = os.path.join(tmpdir, "gamelist.xml")
            root = ET.Element("gameList")
            game = ET.SubElement(root, "game")
            ET.SubElement(game, "path").text = "./ActRaiser.sfc"
            ET.SubElement(game, "name").text = "Old Name"
            ET.SubElement(game, "desc").text = "Old summary"
            ET.ElementTree(root).write(gamelist_path, encoding="utf-8", xml_declaration=True)

            result = sync_downloaded_rom(api, rom, "snes", rom_path)

            self.assertEqual(result["errors"], [])
            tree = ET.parse(gamelist_path)
            games = tree.getroot().findall("game")
            self.assertEqual(len(games), 1)
            self.assertEqual(games[0].findtext("name"), "ActRaiser")
            self.assertEqual(games[0].findtext("desc"), "New summary.")

    def test_sync_downloaded_rom_does_not_create_gamelist_for_missing_rom(self):
        rom = {"id": 99, "name": "Missing Game"}
        api = DummyAPI(rom_detail=rom)

        with tempfile.TemporaryDirectory() as tmpdir:
            rom_path = os.path.join(tmpdir, "Missing Game.zip")

            result = sync_downloaded_rom(api, rom, "snes", rom_path)

            self.assertIn("ROM file missing", result["errors"][0])
            self.assertFalse(os.path.exists(os.path.join(tmpdir, "gamelist.xml")))


if __name__ == "__main__":
    unittest.main()