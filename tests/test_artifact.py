# SPDX-License-Identifier: GPL-3.0-or-later

import tempfile
import unittest
from pathlib import Path

from fatbuildr.artifact import ArtifactDefs
from fatbuildr.errors import FatbuildrArtifactError


class TestArtifactDefs(unittest.TestCase):
    def test_invalid_yaml_reports_location(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'artifact.yml'
            path.write_text('checksums:\n  sha256: -\n')
            with self.assertRaises(FatbuildrArtifactError) as error:
                ArtifactDefs(path.parent, 'example')

        self.assertIn(str(path), str(error.exception))
        self.assertIn('line 2, column 11', str(error.exception))
