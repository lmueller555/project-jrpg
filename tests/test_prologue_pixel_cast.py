"""Pixel-cast source, timing, scale and production-rendering contracts.

These gates catch incorrect source adoption and presentation; they do not
claim to infer convincing anatomy from labels, hashes or passing tests.
"""
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile
import unittest

os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT','1')
import pygame
from PIL import Image

from cinematic_bridge_run import CinematicBridgeRun, _animation
from cinematic_face_reveal import CinematicFaceReveal
from tools import export_prologue_pixel_cast as exporter
from tools.build_prologue_bridge_ascent import party_records, guard_records, scene_data

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT/'assets/story/fire_veinhold_opening'


class PixelCastTests(unittest.TestCase):
    def setUp(self):
        pygame.init();pygame.display.set_mode((960,640))
        self.addCleanup(pygame.quit)

    def test_approved_ice_reaper_reference_is_byte_identical(self):
        path = ROOT/'assets/story/ice_reaper_rescue/actors/lucan/ready_side_01.png'
        self.assertEqual(sha256(path.read_bytes()).hexdigest(),
                         'a3b0fc5206c484418acde4fb4d1fe47eaf86bcde86936db8eb8bbc3338c10c1a')
        data = json.loads(path.with_name('animation.json').read_text())
        self.assertEqual((data['canvas'],data['anchor'],data['standing_height']),([128,128],[64,116],80))
        self.assertEqual([r['duration_ms'] for r in data['animations']['dash']['frames']],[80]*6)

    def test_all_whole_drawing_exports_reproduce_from_retained_masters(self):
        for path,payload in exporter.products().items():
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertEqual(path.read_bytes(),payload)

    def test_live_scenes_use_pixel_banks_with_four_display_ticks_per_drawing(self):
        for shot, factory in (('shot06',CinematicBridgeRun),('shot07',CinematicFaceReveal)):
            scene = json.loads((STORY/shot/'scene.json').read_text())
            actor = next(row for row in scene['actors'] if row['id']=='lucan')
            self.assertIn('lucan_pixel',actor['animation'])
            profile = STORY/shot/actor['animation'];data = json.loads(profile.read_text())
            self.assertEqual(data['sampling'],'nearest')
            self.assertEqual(data['canvas'],[128,128])
            self.assertEqual(data['drawing_fps'],15)
            self.assertEqual(data['duration_ms'],800)
            self.assertEqual(len({row['file'] for row in data['frames']}),12)
            owner = factory();self.addCleanup(owner.close)
            # Sample one full run from a phase-zero boundary on each shot clock.
            phase = next(a for a in owner.data['actors'] if a['id']=='lucan')['phase_offset_seconds']
            start = (.8-phase)%.8
            shown = []
            for tick in range(48):
                stage = next(a for a in owner.samples(start+tick/60)['runners'] if a['id']=='lucan')
                shown.append(data['frames'][stage['frame_index']]['file'])
            self.assertEqual([len(set(shown[i:i+4])) for i in range(0,48,4)],[1]*12)
            self.assertEqual(len(set(shown)),12)
            self.assertNotEqual(shown[0],shown[24])

    def test_ascent_keeps_actual_front_entry_and_continuous_gait(self):
        front = CinematicFaceReveal();self.addCleanup(front.close)
        ending = next(a for a in front.samples(5.)['runners'] if a['id']=='lucan')
        record = next(r for r in party_records(0) if r['id']=='lucan')
        animation = next(a for a in front.data['actors'] if a['id']=='lucan')['animation']
        frame = animation['frames'][ending['frame_index']]
        self.assertEqual(record['path'].read_bytes(),frame['path'].read_bytes())
        for actual,expected in zip(record['anchor'],animation['anchor']):
            self.assertAlmostEqual(actual,expected,places=10)
        self.assertEqual(record['sampling'],'nearest')
        profile = STORY/'shot08'/scene_data()['party_performances']['lucan']
        data = json.loads(profile.read_text())
        for row in data['transition_frames']:
            self.assertEqual(int(Path(row['file']).stem.split('_')[-1]),row['gait_frame']//4)
        self.assertEqual(data['overhead_cycle']['frames'][0]['file'],'top_00.png')
        self.assertLess(data['overhead_cycle']['frames'][0]['anchor'][1],116)

    def test_frozen_high_views_and_live_reinforcements_have_separate_owners(self):
        for row in guard_records(180):
            if 'reinforcement' in row['id']:
                self.assertEqual(row['path'].parent.name,'guards')
                self.assertEqual(row['sampling'],'smooth')
            else:
                self.assertEqual(row['path'].parent.name,'guards_pixel')
                self.assertEqual(row['sampling'],'nearest')
                with Image.open(row['path']) as image:
                    self.assertEqual(image.size,(160,160))
                    self.assertEqual(image.getchannel('A').getextrema(),(0,255))

    def test_nearest_native_renderer_cannot_invent_smoothed_palette_colours(self):
        source = pygame.Surface((2,2),pygame.SRCALPHA)
        palette = [(240,20,20,255),(20,240,20,255),(20,20,240,255),(0,0,0,0)]
        for i,colour in enumerate(palette):source.set_at((i%2,i//2),colour)
        target = pygame.Surface((960,640),pygame.SRCALPHA);target.fill((0,0,0,0))
        CinematicBridgeRun._whole_drawing(target,source,(10,10),7,sampling='nearest')
        actual = {tuple(target.get_at((x,y))) for y in range(10,24) for x in range(10,24)}
        self.assertTrue(actual.issubset(set(palette)))
        self.assertEqual(len(actual),4)
        smoothed = target.copy();smoothed.fill((0,0,0,0))
        CinematicBridgeRun._whole_drawing(smoothed,source,(10,10),7,sampling='smooth')
        self.assertTrue(any(tuple(smoothed.get_at((x,y))) not in palette
                            for y in range(10,24) for x in range(10,24)))

    def test_invalid_pixel_sampling_or_density_fails_before_image_decode(self):
        profile = STORY/'shot06/characters/lucan_pixel/animation.json'
        original = json.loads(profile.read_text())
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary)/'animation.json'
            for key,value in (('sampling','bilinear'),('drawing_scale',0),('art_pixels_per_metre',-1)):
                data = deepcopy(original);data[key] = value;path.write_text(json.dumps(data))
                with self.subTest(key=key),self.assertRaisesRegex(ValueError,'sampling or density'):
                    _animation(path,path.parent,check_images=False)

    def test_run_drawings_remain_distinct_in_arm_and_leg_pixels(self):
        # Observe exported pixels in registered anatomical regions, rather than
        # permitting a repeated pose plus idealised gait labels to pass.
        folder = STORY/'shot06/characters/lucan_pixel'
        images = [Image.open(folder/f'pose_{i:02d}.png').convert('RGBA') for i in range(12)]
        for box in ((25,50,82,89),(22,88,94,121)):
            regions = [im.crop(box).tobytes() for im in images]
            self.assertGreaterEqual(len(set(regions)),10)
            self.assertNotEqual(regions[0],regions[6])

    def test_native_close_view_change_preserves_observed_head_position(self):
        # Registered native witness at the45-to60-degree view switch. This
        # measures the actual brown hair pixels, independently of pose labels
        # and source anchor declarations. The rising camera moves the head
        # about seven pixels here; a thirty-pixel registration pop must fail.
        centers = []
        for index in (53,54):
            path = STORY/'shot08/environment'/f'frame_{index:04d}.png'
            with Image.open(path) as image:
                points = []
                for y in range(360,430):
                    for x in range(440,515):
                        r,g,b = image.getpixel((x,y))[:3]
                        if 30 < g < 160 and 1.15*g < r < 1.7*g and 1.1*b < g < 1.8*b:
                            points.append(y)
            self.assertGreater(len(points),300)
            centers.append(sum(points)/len(points))
        self.assertLess(abs(centers[1]-centers[0]),15)


if __name__=='__main__':unittest.main()
