#!/usr/bin/env python3
#
# Copyright (C) 2026 Fatbuildr contributors
#
# This file is part of Fatbuildr.
#
# Fatbuildr is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Fatbuildr is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Fatbuildr.  If not, see <https://www.gnu.org/licenses/>.

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fatbuildr.errors import FatbuildrTaskExecutionError
from fatbuildr.utils import dl_file


class TestDownloadFile(unittest.TestCase):
    def setUp(self):
        cache = TemporaryDirectory()
        self.addCleanup(cache.cleanup)
        self.path = Path(cache.name) / "source.tar.gz"
        self.url = "https://example.org/source.tar.gz"

    @patch("fatbuildr.utils.requests.get")
    def test_download_archive(self, get):
        get.return_value.status_code = 200
        get.return_value.content = b"\x1f\x8b\x08\x00"

        dl_file(self.url, self.path)

        get.assert_called_once_with(self.url, allow_redirects=True)
        self.assertEqual(self.path.read_bytes(), get.return_value.content)

    @patch("fatbuildr.utils.requests.get")
    def test_missing_archive_is_not_cached(self, get):
        get.return_value.status_code = 404
        get.return_value.reason = "Not Found"
        get.return_value.content = b"<html>Not Found</html>"

        with self.assertRaisesRegex(
            FatbuildrTaskExecutionError, "HTTP 404 Not Found"
        ):
            dl_file(self.url, self.path)

        self.assertFalse(self.path.exists())

    @patch("fatbuildr.utils.requests.get")
    def test_server_error_preserves_existing_archive(self, get):
        self.path.write_bytes(b"original")
        get.return_value.status_code = 503
        get.return_value.reason = "Service Unavailable"
        get.return_value.content = b"retry later"

        with self.assertRaisesRegex(FatbuildrTaskExecutionError, "HTTP 503"):
            dl_file(self.url, self.path)

        self.assertEqual(self.path.read_bytes(), b"original")
