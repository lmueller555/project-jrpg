"""Approved status art coverage and deterministic native export."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from combat_statuses import STATUS_DEFINITIONS
from tools.build_status_icons import export

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / 'assets/ui/status_icons'

class StatusIconAssetsTests(unittest.TestCase):
    def test_manifest_matches_registry_and_exact_native_art(self):
        manifest = json.loads((BANK / 'manifest.json').read_text())
        self.assertEqual(manifest['version'], 1)
        self.assertEqual(manifest['pixel_size'], [11, 11])
        rows = manifest['icons']
        self.assertEqual(set(rows), set(STATUS_DEFINITIONS))
        self.assertEqual(len(rows), 65)
        self.assertEqual({r['file'] for r in rows.values()}, {p.name for p in BANK.glob('*.png')})
        hashes = set()
        for key, row in rows.items():
            with self.subTest(status=key):
                self.assertEqual(row['file'], key + '.png')
                self.assertTrue(row['motif'])
                path = BANK / row['file']
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                self.assertEqual(digest, row['sha256'])
                self.assertNotIn(digest, hashes)
                hashes.add(digest)
                with Image.open(path) as im:
                    self.assertEqual(im.size, (11, 11))
                    self.assertEqual(im.mode, 'RGBA')
                    self.assertEqual(im.getchannel('A').getextrema(), (0, 255))

    def test_native_builder_is_byte_exact(self):
        with TemporaryDirectory() as path:
            export(path)
            for item in BANK.iterdir():
                with self.subTest(file=item.name):
                    self.assertEqual(item.read_bytes(), (Path(path) / item.name).read_bytes())
