"""Source-review export and timing gates, not automatic artistic acceptance."""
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

    def test_approved_references_and_live_scene_are_unchanged(self):
        protected=json.loads((exporter.SOURCE/'protected_references.json').read_text())
        for name,expected in protected.items():
            with self.subTest(path=name):self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(),expected)
        live=json.loads((ROOT/'assets/story/fire_veinhold_opening/shot06/scene.json').read_text())
        self.assertEqual(next(a for a in live['actors'] if a['id']=='crown_soldier')['animation'],'characters/crown_soldier/animation.json')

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
