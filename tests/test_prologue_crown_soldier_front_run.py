"""Soldier source reproducibility, image observations and combined-camera contract."""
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
from cinematic_face_reveal import CinematicFaceReveal, camera_at
from cinematic_bridge_ascent import CinematicBridgeAscent
from tools import export_prologue_crown_soldier_front_run as exporter

ROOT=Path(__file__).resolve().parents[1]
OUT=exporter.OUT
OBS=ROOT/'tests/fixtures/crown_front_run/hand_observations.json'


def glove_pixels(image,box):
    points=[]
    for y in range(box[1],box[3]):
        for x in range(box[0],box[2]):
            r,g,b,a=image.getpixel((x,y))
            if a and r>55 and g>35 and b>20 and r-g>12 and g-b>5:points.append((x,y))
    if not points:raise ValueError('Reviewed glove/grip pixels missing')
    return len(points),[sum(p[j] for p in points)/len(points) for j in (0,1)]


def intermediate_return(contact,compression,passing):
    # Early compression has begun returning, before most of the return travel.
    return contact<compression<passing and compression-contact<passing-compression


class CrownSoldierFrontRunTests(unittest.TestCase):
    def setUp(self):
        pygame.display.init();pygame.display.set_mode((960,640));self.addCleanup(pygame.display.quit)

    def owner(self,path=None):
        owner=CinematicFaceReveal(path or OUT/'face_scene.json',allowed_root=ROOT)
        self.addCleanup(owner.close);return owner

    def test_sixteen_source_products_reproduce_exactly(self):
        products,_,_=exporter.products();self.assertEqual(len(products),16)
        for path,payload in products.items():
            with self.subTest(path=path.name):self.assertEqual(path.read_bytes(),payload)

    def test_twelve_distinct_transparent_unclipped_drawings(self):
        hashes=[]
        for i in range(12):
            with Image.open(OUT/'actor'/f'pose_{i:02d}.png') as im:
                self.assertEqual(im.mode,'RGBA');self.assertEqual(im.size,(128,128))
                self.assertEqual(im.getchannel('A').getextrema(),(0,255))
                x0,y0,x1,y1=im.getchannel('A').getbbox()
                self.assertTrue(0<x0<x1<128 and 0<y0<y1<128)
                hashes.append(sha256(im.tobytes()).hexdigest())
        self.assertEqual(len(set(hashes)),12)

    def test_protected_live_and_approved_source_files_are_unchanged(self):
        protected=json.loads((exporter.SOURCE/'protected_references.json').read_text())
        self.assertGreater(len(protected),500)
        for name,expected in protected.items():
            with self.subTest(path=name):self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(),expected)

    def test_raw_generations_prompts_and_reference_hashes(self):
        data=json.loads((exporter.SOURCE/'generation.json').read_text())
        self.assertEqual(len(data['generations']),6)
        for row in data['generations']:
            for name,expected in [(row['master'],row['master_sha256']),(row['prompt'],row['prompt_sha256']),*row['reference_sha256'].items()]:
                with self.subTest(path=name):self.assertEqual(sha256((exporter.SOURCE/name).read_bytes()).hexdigest(),expected)

    def test_actual_sampler_density_contacts_and_four_tick_holds(self):
        owner=self.owner();row=next(a for a in owner.data['actors'] if a['id']=='crown_soldier');anim=row['animation']
        self.assertFalse(owner.baked_characters)
        self.assertEqual(anim['sampling'],'nearest');self.assertEqual(anim['canvas'],(128,128));self.assertEqual(anim['anchor'],(64,116))
        self.assertAlmostEqual(anim['art_pixels_per_metre'],80/1.8)
        self.assertAlmostEqual(anim['cycle_seconds'],.8);self.assertAlmostEqual(row['phase_offset_seconds'],.1)
        self.assertEqual([x['frame'] for x in anim['contacts']],[0,24])
        for actual,expected in zip(anim['contacts'],(0.,.4)):self.assertAlmostEqual(actual['time_seconds'],expected)
        start=(.8-row['phase_offset_seconds'])%.8;shown=[]
        for tick in range(48):
            state=next(a for a in owner.samples(start+tick/60)['runners'] if a['id']=='crown_soldier')
            shown.append(anim['frames'][state['frame_index']]['path'].name)
        self.assertEqual(shown,[f'pose_{tick//4:02d}.png' for tick in range(48)])

    def test_combined_candidate_preserves_camera_formation_and_other_cast(self):
        candidate=self.owner();previous=self.owner(exporter.ISELIN/'face_scene.json')
        with Image.open(exporter.ISELIN/'environment/clear.png') as clear:self.assertEqual(clear.getchannel('A').getextrema(),(0,0))
        for at in (0.,.5,1.5,3.,5.):
            for reduced in (False,True):
                a=candidate.samples(at,reduced_motion=reduced);b=previous.samples(at,reduced_motion=reduced)
                self.assertEqual(a['camera'],b['camera']);self.assertEqual(camera_at(at),camera_at(at,True))
                for x,y in zip(a['runners'],b['runners']):
                    self.assertEqual(x['ground_anchor'],y['ground_anchor']);self.assertEqual(x['world_position_metres'],y['world_position_metres'])
                    self.assertAlmostEqual(x['cycle_phase'],y['cycle_phase'])
                    if x['id']!='crown_soldier':self.assertEqual(x,y)
        iselin=next(a for a in candidate.data['actors'] if a['id']=='iselin')
        self.assertEqual(iselin['animation']['frames'][0]['path'],exporter.ISELIN/'actor/pose_00.png')

    def test_image_bound_glove_progression_rejects_original_early_extremes(self):
        data=json.loads(OBS.read_text());heights={}
        for row in data['frames']:
            path=OUT/'actor'/f'pose_{row["drawing"]:02d}.png'
            self.assertEqual(sha256(path.read_bytes()).hexdigest(),row['png_sha256'])
            with Image.open(path) as im:count,center=glove_pixels(im,data['box'])
            self.assertEqual(count,row['pixels'])
            for actual,expected in zip(center,row['centroid']):self.assertAlmostEqual(actual,expected)
            heights[row['drawing']]=center[1]-row['neck_y']
        self.assertGreater(heights[4],max(heights[5],heights[6]))
        self.assertTrue(intermediate_return(heights[6],heights[7],heights[8]))
        original={}
        for name,row in data['before'].items():
            path=ROOT/row['file'];self.assertEqual(sha256(path.read_bytes()).hexdigest(),row['png_sha256'])
            with Image.open(path) as im:count,center=glove_pixels(im,data['box'])
            self.assertEqual(count,row['pixels'])
            for actual,expected in zip(center,row['centroid']):self.assertAlmostEqual(actual,expected)
            original[int(name)]=center[1]-row['neck_y']
        self.assertFalse(original[4]>max(heights[5],heights[6]))
        self.assertFalse(intermediate_return(heights[6],original[7],heights[8]))

    def test_terminal_source_and_existing_ascent_camera_match_record(self):
        owner=self.owner();end=owner.samples(5.);actor=next(a for a in end['runners'] if a['id']=='crown_soldier')
        record=json.loads((OUT/'handoff.json').read_text())
        self.assertAlmostEqual(actor['cycle_phase'],.3);self.assertEqual(actor['frame_index'],18)
        self.assertEqual(record['drawing'],4);self.assertAlmostEqual(record['cycle_phase'],actor['cycle_phase'])
        self.assertEqual(review_media_path(OUT/'terminal_actor.png').read_bytes(),(OUT/'actor/pose_04.png').read_bytes())
        self.assertEqual(record['actor_sha256'],sha256(review_media_path(OUT/'terminal_actor.png').read_bytes()).hexdigest())
        ascent=CinematicBridgeAscent();self.addCleanup(ascent.close);camera=ascent.samples(0.)['camera']
        for key in ('position','target','up'):
            for a,b in zip(end['camera'][key],camera[key]):self.assertAlmostEqual(a,b)
        self.assertEqual(record['camera'],end['camera'])

    def test_video_gif_timing_and_inclusive_terminal_sample(self):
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
        owner=self.owner()
        for row in data['samples']:
            state=next(a for a in owner.samples(row['local_seconds'])['runners'] if a['id']=='crown_soldier')
            self.assertEqual(row['frame_index'],state['frame_index']);self.assertAlmostEqual(row['cycle_phase'],state['cycle_phase'])
        self.assertEqual(data['samples'][-1]['drawing'],4)


if __name__=='__main__':unittest.main()
