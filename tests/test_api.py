import os
import sys
import tempfile
import unittest
import urllib.error
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.api import RommAPI


class DummyConfig:
    def __init__(self, values=None):
        self._values = values or {}

    def get(self, key, default=None):
        return self._values.get(key, default)

    def set(self, key, value):
        self._values[key] = value

    def clear_auth(self):
        self._values.pop("token", None)


class CloseTrackingHTTPError(urllib.error.HTTPError):
    def __init__(self, url, code, message, body):
        super().__init__(url, code, message, hdrs=None, fp=None)
        self._body = body
        self.was_closed = False

    def read(self):
        return self._body

    def close(self):
        self.was_closed = True


class TestRommAPI(unittest.TestCase):
    def setUp(self):
        self.api = RommAPI(DummyConfig({"server_url": "http://example.com"}))

    def test_get_rom_size_bytes_prefers_file_metadata(self):
        rom = {
            "fs_size_bytes": 100,
            "files": [
                {"file_size_bytes": 12345},
            ],
        }

        self.assertEqual(self.api.get_rom_size_bytes(rom), 12345)

    def test_get_rom_size_bytes_falls_back_to_fs_size(self):
        rom = {"fs_size_bytes": "2048"}

        self.assertEqual(self.api.get_rom_size_bytes(rom), 2048)

    def test_get_rom_regions_normalizes_and_dedupes(self):
        rom = {
            "regions": [
                "Europe",
                {"name": "USA"},
                "Europe",
                {"region": "Japan"},
                "",
            ]
        }

        self.assertEqual(self.api.get_rom_regions(rom), ["Europe", "USA", "Japan"])

    def test_get_platform_icon_urls_prefers_url_logo(self):
        urls = self.api.get_platform_icon_urls({
            "slug": "arcade",
            "url_logo": "https://cdn.example.com/platforms/arcade.jpg",
        })

        self.assertEqual(urls[0], "https://cdn.example.com/platforms/arcade.jpg")
        self.assertIn("http://example.com/api/raw/assets/arcade/icon.png", urls)
        self.assertNotIn("http://example.com/api/raw/assets/arcade/icon.svg", urls)

    def test_get_rom_media_urls_collects_images_and_videos(self):
        rom = {
            "id": 10,
            "url_cover": "https://cdn.example.com/cover.jpg",
            "path_cover_small": "/assets/romm/resources/roms/210/10/cover/small.webp?ts=1",
            "path_video": "/assets/romm/resources/roms/210/10/video/clip.mp4?ts=1",
        }

        media = self.api.get_rom_media_urls(rom, "snes", "ActRaiser.sfc")

        self.assertEqual(media["images"][0], "http://example.com/api/raw/assets/romm/resources/roms/210/10/cover/small.webp?ts=1")
        self.assertIn("https://cdn.example.com/cover.jpg", media["images"])
        self.assertIn("http://example.com/assets/snes/screenshot/ActRaiser.png", media["images"])
        self.assertEqual(media["videos"], ["http://example.com/api/raw/assets/romm/resources/roms/210/10/video/clip.mp4?ts=1"])

    def test_request_all_pages_collects_paginated_items(self):
        page1 = {
            "items": [{"id": 1}, {"id": 2}],
            "limit": 2,
            "offset": 0,
            "total": 5,
        }
        page2 = {
            "items": [{"id": 3}, {"id": 4}],
            "limit": 2,
            "offset": 2,
            "total": 5,
        }
        page3 = {
            "items": [{"id": 5}],
            "limit": 2,
            "offset": 4,
            "total": 5,
        }

        with patch.object(self.api, "_request", side_effect=[page1, page2, page3]) as request_mock:
            data = self.api._request_all_pages("/roms?platform_ids=210&with_extra=false")

        self.assertEqual([item["id"] for item in data["items"]], [1, 2, 3, 4, 5])
        self.assertEqual(request_mock.call_count, 3)

    def test_get_roms_uses_paginated_requests(self):
        with patch.object(self.api, "_request_all_pages", return_value={"items": [{"id": 10}, {"id": 11}]}) as request_mock:
            data = self.api.get_roms(210, force=True)

        self.assertEqual(data, [{"id": 10}, {"id": 11}])
        request_mock.assert_called_once_with("/roms?platform_ids=210&with_extra=false")

    def test_request_closes_http_error_body(self):
        error = CloseTrackingHTTPError(
            "http://example.com/api/platforms",
            404,
            "Not Found",
            b'{"detail":"missing"}',
        )

        with patch("urllib.request.urlopen", side_effect=error):
            with self.assertRaises(ConnectionError):
                self.api.get_platforms(force=True)

        self.assertTrue(error.was_closed)

    def test_download_file_closes_http_error_body(self):
        error = CloseTrackingHTTPError(
            "http://example.com/assets/test.png",
            404,
            "Not Found",
            b"missing image",
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            dest = os.path.join(tmpdir, "cover.png")
            with patch("urllib.request.urlopen", side_effect=error):
                with self.assertRaises(ConnectionError):
                    self.api._download_file("http://example.com/assets/test.png", dest)

        self.assertTrue(error.was_closed)


if __name__ == "__main__":
    unittest.main()