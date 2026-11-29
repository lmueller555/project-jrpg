"""Reviewed source preservation, live adoption and timing contracts."""
import json
import os
from hashlib import sha256
from pathlib import Path
import subprocess
import unittest
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT','1')
import pygame
from PIL import Image
from cinematic_bridge_run import CinematicBridgeRun
from tools import export_prologue_crown_soldier_side_run as exporter

ROOT=Path(__file__).resolve().parents[1]
OUT=exporter.OUT

# Frozen from the reviewed source pack before live adoption.
REVIEWED_SHA256=(
    'c4dfe4bf7930dfe6922287d2dcc128a6b713b863f947b58afed94503c316e30b',
    'b12a314a627e3df57490a578e8640e533f3ad4a313811ba8d46b019b6af643c9',
    'fe01923dedadded61fc2022b3a047f676b86ffc2bad0249405d41d5548b99706',
    '3f3cfc7bf6b29a57b644782d3028b81fe8ab67f5dbe6c0acbe0e412129fdabdd',
    'bf65e88e42860442a6091f12943084ee8e8e48042476999fc5dddaa22a18a4e0',
    'c8f071fe921bf33448328e6068a400dbfcbf815f8943406bdb747b5a7dbf54a1',
    '775adb5f7d13059d9af1ed2765787cf2f39231f60c767953db8592ccf57c4d46',
    '70555359253822d9129e721f753454e64a5920e1ad3c001d05628ded5aa98bc5',
    '64bd9382df1f73ea371102f5b2bb39bcc1419d21c2de4abaffed18ed4e1f58a4',
    '1603666858fcc8a290de66cc846a30a36decbdc9927416656285fce361841159',
    '169aa66d44b523c4ca12eaaf10072b323cb6b7876c47c12f95a3bf076631f8bb',
    'cbe038c8566676d5e70db4ecfb978da5b91add51418a4cf845140e9fb04c94c1',
)


class CrownSoldierSideRunTests(unittest.TestCase):
    def owner(self,candidate=True):
        pygame.display.init();pygame.display.set_mode((1,1));self.addCleanup(pygame.display.quit)
        owner=CinematicBridgeRun(OUT/'bridge_scene.json',allowed_root=ROOT) if candidate else CinematicBridgeRun()
        self.addCleanup(owner.close)
        return owner

    def test_all_sixteen_review_products_reproduce(self):
        outputs,_,_=exporter.products()
        self.assertEqual(len(outputs),16)
        for path,payload in outputs.items():
            with self.subTest(path=path.name):self.assertEqual(path.read_bytes(),payload)

    def test_complete_drawings_have_real_alpha_no_clipping_and_distinct_pixels(self):
        signatures=[]
        for i in range(12):
            with Image.open(OUT/'actor'/f'pose_{i:02d}.png') as im:
                self.assertEqual(im.size,(128,128));self.assertEqual(im.mode,'RGBA')
                self.assertEqual(im.getchannel('A').getextrema(),(0,255))
                box=im.getchannel('A').getbbox()
                self.assertTrue(0<box[0]<box[2]<128 and 0<box[1]<box[3]<128)
                signatures.append(sha256(im.tobytes()).hexdigest())
        self.assertEqual(len(set(signatures)),12)

    def test_protected_references_and_only_the_soldier_scene_path_change(self):
        protected=json.loads((exporter.SOURCE/'protected_references.json').read_text())
        live_path=ROOT/'assets/story/fire_veinhold_opening/shot06/scene.json'
        live=json.loads(live_path.read_text())
        row=next(a for a in live['actors'] if a['id']=='crown_soldier')
        self.assertEqual(row['animation'],'characters/crown_soldier_pixel/animation.json')
        # Reconstruct the pre-adoption scene and compare to its retained hash:
        # no camera, formation, timing or other-actor change can hide here.
        row['animation']='characters/crown_soldier/animation.json'
        for name,expected in protected.items():
            payload=exporter.encoded(live) if ROOT/name==live_path else (ROOT/name).read_bytes()
            with self.subTest(path=name):self.assertEqual(sha256(payload).hexdigest(),expected)

    def test_production_export_reproduces_exact_reviewed_pngs_and_manifest(self):
        products=exporter.production_products()
        self.assertEqual(len(products),14)
        for path,payload in products.items():
            with self.subTest(path=path.name):
                self.assertEqual(path.read_bytes(),payload)
                if path.name!='provenance.json':self.assertEqual(payload,(OUT/'actor'/path.name).read_bytes())
        self.assertEqual(tuple(sha256((exporter.ACTOR/f'pose_{i:02d}.png').read_bytes()).hexdigest()
                               for i in range(12)),REVIEWED_SHA256)

    def test_live_pixels_match_review_candidate_in_both_presentations(self):
        candidate=self.owner();live=self.owner(False)
        for reduced in (False,True):
            for tick in (0,4,12,24,36,48,72,108,144,156,168,174,179):
                at=tick/60;state=live.samples(at,reduced_motion=reduced)
                self.assertEqual(state,candidate.samples(at,reduced_motion=reduced))
                pictures=[]
                for owner in (live,candidate):
                    owner.preload(at,reduced_motion=reduced,blocking=True)
                    target=pygame.Surface((960,640));owner.draw(target,state)
                    pictures.append(pygame.image.tobytes(target,'RGB'))
                self.assertEqual(*pictures)
        live.close();self.assertEqual(live.cache_info['bytes'],0)

    def test_actual_sampler_holds_each_drawing_for_four_display_ticks(self):
        owner=self.owner();row=next(a for a in owner.data['actors'] if a['id']=='crown_soldier')
        animation=row['animation'];self.assertEqual(animation['sampling'],'nearest')
        self.assertEqual(animation['canvas'],(128,128));self.assertEqual(animation['anchor'],(64,116))
        self.assertAlmostEqual(animation['cycle_seconds'],.8)
        start=(.8-row['phase_offset_seconds'])%.8
        shown=[]
        for tick in range(48):
            stage=next(a for a in owner.samples(start+tick/60)['runners'] if a['id']=='crown_soldier')
            shown.append(animation['frames'][stage['frame_index']]['path'].name)
        self.assertEqual(shown,[f'pose_{tick//4:02d}.png' for tick in range(48)])

    def test_candidate_retains_formation_camera_and_audio_contact_contract(self):
        candidate=self.owner();live=self.owner(False)
        row=next(a for a in candidate.data['actors'] if a['id']=='crown_soldier')
        self.assertAlmostEqual(row['phase_offset_seconds'],.3)
        self.assertEqual(row['offset_metres'],-3.048);self.assertEqual(row['lane_metres'],-.75)
        self.assertEqual([c['frame'] for c in row['animation']['contacts']],[0,12])
        for contact,expected in zip(row['animation']['contacts'],(0.,.4)):
            self.assertAlmostEqual(contact['time_seconds'],expected)
        for reduced in (False,True):
            for time in (0.,.4,1.2,2.4,179/60):
                a=candidate.samples(time,reduced_motion=reduced);b=live.samples(time,reduced_motion=reduced)
                self.assertEqual(a['camera'],b['camera'])
                for x,y in zip(a['runners'],b['runners']):
                    if x['id']!='crown_soldier':self.assertEqual(x,y)
                    else:
                        self.assertEqual(x['ground_anchor'],y['ground_anchor'])
                        self.assertEqual(x['frame_index'],y['frame_index'])

    def test_observed_support_boot_pixels_progress_in_both_halves(self):
        for phases in ((0,1,2),(6,7,8)):
            centers=[]
            for i in phases:
                with Image.open(OUT/'actor'/f'pose_{i:02d}.png') as im:
                    xs=[x for x in range(128) if im.getpixel((x,115))[3]>=128]
                    self.assertTrue(xs);centers.append(sum(xs)/len(xs))
            self.assertGreater(centers[0],centers[1]);self.assertGreater(centers[1],centers[2])
        for i in (3,4,5,9,10,11):
            with Image.open(OUT/'actor'/f'pose_{i:02d}.png') as im:
                self.assertLess(im.getchannel('A').getbbox()[3],116)

    def test_gif_exposures_and_video_display_frames_are_correct(self):
        for name,expected in [('side_run.gif',800),('side_run_slow.gif',3200)]:
            with Image.open(OUT/name) as gif:
                timings=[]
                for i in range(gif.n_frames):gif.seek(i);timings.append(gif.info['duration'])
                self.assertEqual(gif.n_frames,12);self.assertEqual(sum(timings),expected)
        for name,count in [('side_run.mp4',240),('bridge_preview.mp4',180),('bridge_preview_reduced_motion.mp4',180)]:
            stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate,nb_frames','-of','json',str(OUT/name)]))['streams'][0]
            self.assertEqual(stream['r_frame_rate'],'60/1');self.assertEqual(int(stream['nb_frames']),count)


if __name__=='__main__':unittest.main()
