"""Frontal source contract, image-bound arm repair and camera/clock evidence."""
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
from tools.review_media import review_media_path
from cinematic_face_reveal import CinematicFaceReveal,FACE_SCENE,camera_at
from cinematic_bridge_ascent import CinematicBridgeAscent
from tools import export_prologue_iselin_front_run as exporter
from tools.build_prologue_face_environment import PaintedBridge

ROOT=Path(__file__).resolve().parents[1]
OUT=exporter.OUT
OBS=ROOT/'tests/fixtures/iselin_front_run/hand_observations.json'


def hand_pixels(image,box):
    points=[]
    for y in range(box[1],box[3]):
        for x in range(box[0],box[2]):
            r,g,b,a=image.getpixel((x,y))
            if a and r>120 and g>75 and b>45 and r>g*1.09 and g>b*1.08:points.append((x,y))
    if not points:raise ValueError('Reviewed hand pixels missing from observation window')
    return len(points),[sum(p[j] for p in points)/len(points) for j in (0,1)]


class IselinFrontRunTests(unittest.TestCase):
    def setUp(self):
        pygame.display.init();pygame.display.set_mode((960,640));self.addCleanup(pygame.display.quit)

    def owner(self,candidate=True,**kwargs):
        path=OUT/'face_scene.json' if candidate else FACE_SCENE
        owner=CinematicFaceReveal(path,allowed_root=ROOT,**kwargs);self.addCleanup(owner.close)
        return owner

    def test_nineteen_source_products_reproduce_exactly(self):
        products,_,_=exporter.products();self.assertEqual(len(products),19)
        for path,payload in products.items():
            with self.subTest(path=path.name):self.assertEqual(path.read_bytes(),payload)

    def test_real_transparent_unclipped_complete_drawings(self):
        hashes=[]
        for i in range(12):
            with Image.open(OUT/'actor'/f'pose_{i:02d}.png') as im:
                self.assertEqual(im.mode,'RGBA');self.assertEqual(im.size,(128,128))
                self.assertEqual(im.getchannel('A').getextrema(),(0,255))
                box=im.getchannel('A').getbbox();self.assertTrue(0<box[0]<box[2]<128 and 0<box[1]<box[3]<128)
                hashes.append(sha256(im.tobytes()).hexdigest())
        self.assertEqual(len(set(hashes)),12)

    def test_all_protected_live_sources_and_baked_front_files_are_unchanged(self):
        protected=json.loads((exporter.SOURCE/'protected_references.json').read_text())
        self.assertGreater(len(protected),500)
        for name,expected in protected.items():
            with self.subTest(path=name):self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(),expected)

    def test_raw_generations_prompts_and_reference_bindings_are_intact(self):
        data=json.loads((exporter.SOURCE/'generation.json').read_text())
        for row in data['generations']:
            for name,expected in [(row['master'],row['master_sha256']),(row['prompt'],row['prompt_sha256']),*row['reference_sha256'].items()]:
                with self.subTest(path=name):self.assertEqual(sha256((exporter.SOURCE/name).read_bytes()).hexdigest(),expected)

    def test_actual_display_sampler_density_and_contact_contract(self):
        owner=self.owner();row=next(a for a in owner.data['actors'] if a['id']=='iselin');anim=row['animation']
        self.assertFalse(owner.baked_characters)
        self.assertEqual(anim['sampling'],'nearest');self.assertEqual(anim['canvas'],(128,128));self.assertEqual(anim['anchor'],(64,116))
        self.assertAlmostEqual(anim['art_pixels_per_metre'],80/1.8)
        self.assertAlmostEqual(anim['cycle_seconds'],.8);self.assertAlmostEqual(row['phase_offset_seconds'],23/30)
        self.assertEqual([x['frame'] for x in anim['contacts']],[0,24])
        for actual,expected in zip(anim['contacts'],(0.,.4)):self.assertAlmostEqual(actual['time_seconds'],expected)
        start=(.8-row['phase_offset_seconds'])%.8;shown=[]
        for tick in range(48):
            stage=next(a for a in owner.samples(start+tick/60)['runners'] if a['id']=='iselin')
            shown.append(anim['frames'][stage['frame_index']]['path'].name)
        self.assertEqual(shown,[f'pose_{tick//4:02d}.png' for tick in range(48)])

    def test_actual_camera_formation_supporting_cast_and_clear_bootstrap(self):
        candidate=self.owner();live=self.owner(False)
        with Image.open(OUT/'environment/clear.png') as clear:self.assertEqual(clear.getchannel('A').getextrema(),(0,0))
        for at in (0.,.5,1.5,3.,5.):
            for reduced in (False,True):
                a=candidate.samples(at,reduced_motion=reduced);b=live.samples(at,reduced_motion=reduced)
                self.assertEqual(a['camera'],b['camera']);self.assertEqual(camera_at(at),camera_at(at,True))
                for x,y in zip(a['runners'],b['runners']):
                    self.assertEqual(x['ground_anchor'],y['ground_anchor']);self.assertAlmostEqual(x['cycle_phase'],y['cycle_phase'])
                    if x['id']!='iselin':self.assertEqual(x,y)

    def test_observed_right_hand_returns_through_the_repaired_middle_pose(self):
        data=json.loads(OBS.read_text());heights=[]
        for row in data['frames']:
            path=OUT/'actor'/f'pose_{row["drawing"]:02d}.png'
            self.assertEqual(sha256(path.read_bytes()).hexdigest(),row['png_sha256'])
            with Image.open(path) as im:count,center=hand_pixels(im,row['box'])
            self.assertEqual(count,row['observed_skin_pixels'])
            for a,b in zip(center,row['observed_centroid']):self.assertAlmostEqual(a,b)
            heights.append(center[1]-row['neck_y'])
        self.assertLess(heights[0],heights[1]);self.assertLess(heights[1],heights[2])
        before=data['before'];path=ROOT/before['file'];self.assertEqual(sha256(path.read_bytes()).hexdigest(),before['png_sha256'])
        with Image.open(path) as im:
            with self.assertRaisesRegex(ValueError,'hand pixels missing'):hand_pixels(im,before['box'])

    def test_terminal_drawing_and_existing_ascent_camera_phase_are_recorded(self):
        owner=self.owner();end=owner.samples(5.);actor=next(a for a in end['runners'] if a['id']=='iselin')
        record=json.loads((OUT/'handoff.json').read_text())
        self.assertAlmostEqual(actor['cycle_phase'],1/6);self.assertEqual(actor['frame_index'],10)
        self.assertEqual(record['drawing'],2);self.assertAlmostEqual(record['cycle_phase'],actor['cycle_phase'])
        self.assertEqual(review_media_path(OUT/'terminal_actor.png').read_bytes(),(OUT/'actor/pose_02.png').read_bytes())
        ascent=CinematicBridgeAscent();self.addCleanup(ascent.close)
        camera=ascent.samples(0.)['camera']
        for key in ('position','target','up'):
            for a,b in zip(end['camera'][key],camera[key]):self.assertAlmostEqual(a,b)
        self.assertEqual(record['camera'],end['camera'])

    def test_preview_exposures_and_inclusive_terminal_do_not_add_display_time(self):
        for name,total in [('front_run.gif',800),('front_run_slow.gif',3200)]:
            with Image.open(OUT/name) as gif:
                times=[]
                for i in range(gif.n_frames):gif.seek(i);times.append(gif.info['duration'])
                self.assertEqual(gif.n_frames,12);self.assertEqual(sum(times),total)
        for name,count in [('front_run.mp4',240),('face_preview.mp4',300),('face_preview_reduced_motion.mp4',300)]:
            stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate,nb_frames','-of','json',str(review_media_path(OUT/name))]))['streams'][0]
            self.assertEqual(stream['r_frame_rate'],'60/1');self.assertEqual(int(stream['nb_frames']),count)
        data=json.loads((OUT/'playback_samples.json').read_text());self.assertEqual(len(data['samples']),301)
        self.assertEqual(data['cache_after_close_bytes'],0);self.assertTrue(data['normal_reduced_pixels_equal'])

    def test_raw_scenery_and_original_cast_reconstruct_the_live_terminal(self):
        # Reject an authoring preview that accidentally uses a baked cast plate
        # as scenery. Reconstruct the old full frame from raw materials/actors.
        owner=self.owner(False,baked_characters=False,cache_size=144)
        raw,_=PaintedBridge().render(300)
        target=pygame.image.frombytes(raw.tobytes(),(960,640),'RGB')
        owner.draw_unbaked(target,owner.samples(5.))
        expected=pygame.image.load(str(ROOT/'assets/story/fire_veinhold_opening/shot07/environment/frame_0300.png'))
        self.assertEqual(pygame.image.tobytes(target,'RGB'),pygame.image.tobytes(expected,'RGB'))


if __name__=='__main__':unittest.main()
