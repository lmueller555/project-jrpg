"""Retired banks stay absent while live source graphs remain reproducible."""
from pathlib import Path
from hashlib import sha256
import json
import tempfile
import unittest
from unittest.mock import patch

from tools import build_prologue_bridge_ascent as ascent
from tools import build_prologue_face_environment as front
from tools import export_prologue_faces as painted
from tools.audit_prologue_motion import LUCAN_OBSERVATIONS, load_fixture

ROOT = Path(__file__).resolve().parents[1]
RECEIPT = ROOT/'docs/reviews/veinhold_asset_retirement/retired_files.json'


class RetirementTests(unittest.TestCase):
    def test_every_retired_path_is_absent_and_receipt_totals_agree(self):
        receipt = json.loads(RECEIPT.read_text())
        paths = [row['path'] for row in receipt['files']]
        self.assertEqual(len(paths), len(set(paths)))
        self.assertEqual(receipt['removed_files'], len(paths))
        self.assertEqual(receipt['removed_bytes'], sum(row['bytes'] for row in receipt['files']))
        for row in receipt['files']:
            with self.subTest(path=row['path']):
                path = Path(row['path'])
                self.assertFalse(path.is_absolute())
                self.assertNotIn('..', path.parts)
                self.assertEqual(len(row['sha256']), 64)
                self.assertFalse((ROOT/path).exists())

    def test_live_profiles_and_declared_source_hashes_have_no_missing_dependencies(self):
        story = ROOT/'assets/story/fire_veinhold_opening'
        painted_actors = []
        for shot in ('shot06', 'shot07', 'shot08'):
            scene_path = story/shot/'scene.json'
            scene = json.loads(scene_path.read_text())
            relative = (list(scene['party_performances'].values())+[scene['guard_performance']]
                        if shot == 'shot08' else [actor['animation'] for actor in scene['actors']])
            for name in relative:
                profile = (scene_path.parent/name).resolve()
                self.assertTrue(profile.is_relative_to(ROOT))
                self.assertTrue(profile.is_file(), str(profile))
                data = json.loads(profile.read_text())
                for filename in data.get('source_sha256', {}):
                    source = ROOT/filename if filename.startswith('assets/') else profile.parent/filename
                    self.assertTrue(source.resolve().is_relative_to(ROOT))
                    self.assertTrue(source.is_file(), str(source))
            if shot == 'shot07':
                painted_actors = [actor['id'] for actor in scene['actors']
                                  if Path(actor['animation']).parent.name == actor['id']]
        self.assertEqual(tuple(painted_actors), painted.ACTORS)
        self.assertEqual(painted.ACTORS, ('iselin', 'crown_soldier'))

    def test_historical_lucan_observations_remain_exact_independent_witnesses(self):
        drawings = load_fixture('lucan', LUCAN_OBSERVATIONS)
        self.assertEqual([drawing.index for drawing in drawings], [0, 23, 26, 35, 36])
        self.assertEqual(len({drawing.digest for drawing in drawings}), 5)
        receipt = json.loads(RECEIPT.read_text())
        originals = {row['path']: row for row in receipt['files']}
        for reference in receipt['relocated_authoring_references']:
            payload = (ROOT/reference['retained_path']).read_bytes()
            self.assertEqual(sha256(payload).hexdigest(), reference['sha256'])
            self.assertEqual(reference['sha256'], originals[reference['original_path']]['sha256'])
            self.assertEqual(len(payload), reference['bytes'])

    def test_ascent_source_ledger_ignores_retired_raw_actor_siblings(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root/'source'
            names = ('source/environment/master.png', 'source/guards/master.png',
                     'source/characters/iselin/master.png', 'source/characters/crown_soldier/master.png',
                     'source/characters/lucan/retired.png', 'source/note.json',
                     'source/performance_recipe.json', 'source/camera_authoring_samples.json',
                     'assets/source/cinematics/fire_veinhold/pixel_cast/master.png',
                     'tools/export_prologue_pixel_cast.py', 'cinematic_bridge_run.py',
                     'exported.png', 'scene.json')
            for name in names:
                path = root/name;path.parent.mkdir(parents=True, exist_ok=True);path.write_bytes(b'fixture')
            with patch.multiple(ascent, ROOT=root, SOURCE=source, ASCENT_SCENE=root/'scene.json'), \
                    patch.object(ascent, '_art_inputs', return_value={root/'exported.png'}), \
                    patch.object(ascent, '_environment_inputs', return_value=set()):
                sources = ascent._sources()
            self.assertNotIn('source/characters/lucan/retired.png', sources)
            self.assertNotIn('source/performance_recipe.json', sources)
            self.assertNotIn('source/camera_authoring_samples.json', sources)
            for name in ('source/characters/iselin/master.png', 'source/characters/crown_soldier/master.png',
                         'source/environment/master.png', 'source/guards/master.png',
                         'assets/source/cinematics/fire_veinhold/pixel_cast/master.png', 'exported.png'):
                self.assertIn(name, sources)

    def test_frontal_source_ledger_ignores_unselected_export_siblings(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary);source = root/'source';story = root/'shot07'
            names = ('builder.py', 'source/generation.json', 'approach.png',
                     'cinematic_face_reveal.py', 'cinematic_bridge_run.py', 'cinematic_perspective.py',
                     'tools/export_prologue_pixel_cast.py',
                     'assets/source/cinematics/fire_veinhold/pixel_cast/master.png',
                     'shot07/characters/lucan_pixel/pose.png', 'shot07/characters/iselin/pose.png',
                     'shot07/characters/lucan/retired.png')
            for name in names:
                path = root/name;path.parent.mkdir(parents=True, exist_ok=True);path.write_bytes(b'fixture')
            scene = story/'scene.json'
            scene.write_text(json.dumps({'actors':[{'animation':'characters/lucan_pixel/animation.json'},
                                                  {'animation':'characters/iselin/animation.json'}]}))
            with patch.multiple(front, ROOT=root, SOURCE=source, FACE_SCENE=scene,
                                APPROACH_SOURCE=root/'approach.png', OUTPUT=story/'environment',
                                __file__=str(root/'builder.py')):
                sources = front._sources()
            self.assertNotIn('shot07/characters/lucan/retired.png', sources)
            self.assertIn('shot07/characters/lucan_pixel/pose.png', sources)
            self.assertIn('shot07/characters/iselin/pose.png', sources)


if __name__ == '__main__':
    unittest.main()
