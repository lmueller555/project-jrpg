"""Approved side-run adoption, playback and production/candidate parity."""
from hashlib import sha256
import json
import os
from pathlib import Path
import unittest

os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT','1')
import pygame

from cinematic_bridge_run import CinematicBridgeRun, RUN_SCENE, read_run_timing
from tools import export_prologue_iselin_side_run as exporter

ROOT=Path(__file__).resolve().parents[1]
REVIEW=ROOT/'docs/reviews/veinhold_iselin_side_run'

# Frozen from the user-approved source pack before runtime adoption.
APPROVED_SHA256=(
    'e00b9731d67b8bbb4e0b74ff90be6baa036670d0c4666c22f29fb64ed6228dfb',
    '494abe9ddef26cd1bc57014bdeea2dfc718df63a2af3b2c7e8d23204a410b526',
    '77a19d5942ad6fd8621cd07e406a81715681116675c76a120632416ede09e493',
    'b2177a5345902ada41044e5c4a3e7b33864028b43e2b3c6cd74392ec0acf6537',
    '473e2315f70fdcbd98f9a6249e4028c9a0bb377664a8187337b110b7c6c47d57',
    'aa5df5a3e483007bda0037438d34590cbb6aaa3531950d1d9078cbb07b7d6a70',
    '9c39f815fa2a2e95829aa55113914041689d15039ecd16c6f1017ebd0e456d46',
    '8e063b2b0d8396b8d56bab84a5e4a26e614a016cfdefd92ede78811b120e23c7',
    '361b5421dfb4a1afd4aee9ea65334106d4b827e4069b5a62b3f1dcbc0bfc7256',
    'b8f7bce7dd80c74cf1b64f4d5c04aa3cb5cac79e23455a2a7b9177982467a109',
    '1d0bba791d73d4aa85c373d5475dde6cf461691c46583f72d73878dcfdb8492b',
    '92577b09b66c98d804ff4ec7338905b82731ea0f9ed3e124903ec20a622e35ad',
)


class IselinSideRunTests(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((960,640))
        self.addCleanup(pygame.quit)

    def test_production_exports_reproduce_and_match_approved_review_bytes(self):
        products=exporter.products()
        self.assertEqual(len(products),14)
        for path,payload in products.items():
            with self.subTest(path=path.name):
                self.assertEqual(path.read_bytes(),payload)
                if path.name!='provenance.json':
                    self.assertEqual(payload,(REVIEW/'actor'/path.name).read_bytes())
        self.assertEqual(tuple(sha256((exporter.ACTOR/f'pose_{i:02d}.png').read_bytes()).hexdigest()
                               for i in range(12)),APPROVED_SHA256)
        scene=json.loads(RUN_SCENE.read_text())
        row=next(a for a in scene['actors'] if a['id']=='iselin')
        self.assertEqual(row['animation'],'characters/iselin_pixel/animation.json')
        self.assertNotIn('docs/',row['animation'])

    def test_actual_sampler_preserves_four_ticks_per_drawing_and_phase(self):
        owner=CinematicBridgeRun()
        self.addCleanup(owner.close)
        row=next(a for a in owner.data['actors'] if a['id']=='iselin')
        animation=row['animation']
        self.assertEqual(animation['canvas'],(128,128))
        self.assertEqual(animation['anchor'],(64,116))
        self.assertEqual(animation['sampling'],'nearest')
        self.assertAlmostEqual(row['phase_offset_seconds'],1/6)
        start=(.8-row['phase_offset_seconds'])%.8
        shown=[]
        for tick in range(48):
            stage=next(a for a in owner.samples(start+tick/60)['runners'] if a['id']=='iselin')
            shown.append(animation['frames'][stage['frame_index']]['path'].name)
        self.assertEqual(shown,[f'pose_{tick//4:02d}.png' for tick in range(48)])

    def test_contact_schedule_and_formation_match_approved_candidate(self):
        timing=next(a for a in read_run_timing() if a['id']=='iselin')
        self.assertAlmostEqual(timing['cycle_seconds'],.8)
        self.assertAlmostEqual(timing['phase_offset_seconds'],1/6)
        self.assertEqual([c['frame'] for c in timing['contacts']],[0,12])
        for contact,expected in zip(timing['contacts'],(0.,.4)):
            self.assertAlmostEqual(contact['time_seconds'],expected)
        live=CinematicBridgeRun()
        candidate=CinematicBridgeRun(REVIEW/'bridge_scene.json',allowed_root=ROOT)
        self.addCleanup(live.close)
        self.addCleanup(candidate.close)
        for reduced in (False,True):
            for tick in (0,4,12,24,36,48,72,108,144,179):
                at=tick/60
                state=live.samples(at,reduced_motion=reduced)
                self.assertEqual(state,candidate.samples(at,reduced_motion=reduced))
                pictures=[]
                for owner in (live,candidate):
                    owner.preload(at,reduced_motion=reduced,blocking=True)
                    target=pygame.Surface((960,640))
                    owner.draw(target,state)
                    pictures.append(pygame.image.tobytes(target,'RGB'))
                self.assertEqual(*pictures)
        live.close()
        self.assertEqual(live.cache_info['bytes'],0)


if __name__=='__main__':unittest.main()
