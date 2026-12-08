"""Study clock, asset integrity, exact pixel delivery and isolated Gallery lifecycle."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT','1')
import pygame
from material_study_player import MaterialStudyPlayer

class MaterialStudyTests(unittest.TestCase):
    def setUp(self):
        pygame.init();pygame.display.set_mode((960,640))
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);files={};frames=[]
        for i in range(21):
            name=f'{i}.png';im=pygame.Surface((480,320));im.fill((i*7,40,80));im.set_at((1,1),(210,15,33));pygame.image.save(im,str(self.root/name))
            files[name]={'sha256':hashlib.sha256((self.root/name).read_bytes()).hexdigest()};frames.append(name)
        self.data={'version':1,'fps':60,'logical_size':[480,320],'presentation_size':[960,640],'files':files,'cases':[{'id':'still','label':'Still','duration':2,'frames':[frames[0]],'reduced_frame':frames[0]},{'id':'motion','label':'Motion','duration':1/3,'frames':frames,'reduced_frame':frames[0]}]}
        self.path=self.root/'manifest.json';self.save()
        self.game=SimpleNamespace(_music_focused=True,audio=SimpleNamespace(reduced_motion=False))
    def tearDown(self):pygame.quit()
    def save(self):self.path.write_text(json.dumps(self.data))
    def player(self):return MaterialStudyPlayer(self.game,manifest_path=self.path)
    def test_clock_boundaries_and_inclusive_endpoint(self):
        p=self.player();self.assertEqual(p.state_at(2)['case'],'motion');self.assertEqual(p.state_at(2+7/60)['frame'],'7.png');self.assertEqual(p.state_at(p.duration)['frame'],'20.png')
        with self.assertRaises(ValueError):p.state_at(float('nan'))
    def test_pause_focus_restart_and_callback_once(self):
        p=self.player();done=[];p.start(lambda:done.append(True));p.update(.5)
        p.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE,repeat=False));p.update(1);self.assertEqual(p.elapsed,.5)
        p.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE,repeat=True));self.assertTrue(p.paused)
        p.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE,repeat=False));p.handle_event(pygame.event.Event(pygame.WINDOWFOCUSLOST));p.update(1);self.assertEqual(p.elapsed,.5)
        p.handle_event(pygame.event.Event(pygame.WINDOWFOCUSGAINED));p.update(100);p.skip();self.assertEqual(done,[True]);self.assertFalse(p._cache)
        p.start();self.assertEqual(p.elapsed,0);self.assertTrue(p.active)
    def test_navigation_and_reduced_motion(self):
        p=self.player();p.start();p.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_RIGHTBRACKET,repeat=False));self.assertEqual(p.elapsed,2)
        self.game.audio.reduced_motion=True;self.assertEqual(p.state_at(2.2)['frame'],'0.png')
    def test_nearest_delivery_and_bounded_cache(self):
        p=self.player();p.start()
        for i in range(21):p.render_frame(2+i/60)
        self.assertEqual(len(p._cache),16);self.assertEqual(p.peak_cache_frames,16)
        frame=p.render_frame(0)
        self.assertEqual(frame.get_at((2,2)),pygame.Color(210,15,33,255));self.assertEqual(frame.get_at((3,3)),pygame.Color(210,15,33,255));self.assertNotEqual(frame.get_at((4,4)),pygame.Color(210,15,33,255))
    def test_corrupt_and_escaping_assets_fail(self):
        p=self.player();(self.root/'0.png').write_bytes(b'corrupt')
        with self.assertRaisesRegex(ValueError,'checksum'):p.start()
        self.data['cases'][0]['frames']=['../escape.png'];self.data['cases'][0]['reduced_frame']='../escape.png';self.save()
        with self.assertRaisesRegex(ValueError,'escapes'):self.player()
    def test_incomplete_frame_bank_is_rejected(self):
        self.data['cases'][1]['frames'].pop();self.save()
        with self.assertRaisesRegex(ValueError,'endpoint'):self.player()


class MaterialStudyExportTests(unittest.TestCase):
    def test_exact_palette_keeps_a_nearly_constant_water_band_quiet(self):
        from PIL import Image
        from tools.export_fire_veinhold_material_study import ExactPaletteQuantizer
        palette=Image.new('P',(1,1))
        palette.putpalette([0,0,0,255,255,255,4,21,47,8,27,51,10,32,52,80,110,150])
        source=Image.new('RGB',(8,1))
        source.putdata([(8,27,51),(8,28,51),(7,27,51),(7,27,50),
                        (8,28,52),(7,26,50),(255,255,255),(0,0,0)])
        result=ExactPaletteQuantizer(palette).quantize(source)
        rgb=result.convert('RGB')
        self.assertEqual([rgb.getpixel((x,0)) for x in range(8)],
                         [(8,27,51)]*6+[(255,255,255),(0,0,0)])
        self.assertEqual(result.getpalette(),palette.getpalette())

    def test_exact_palette_result_does_not_depend_on_frame_order(self):
        from PIL import Image
        from tools.export_fire_veinhold_material_study import ExactPaletteQuantizer
        palette=Image.new('P',(1,1));palette.putpalette([4,21,47,8,27,51,80,110,150])
        a=Image.new('RGB',(3,1));a.putdata([(8,27,50),(7,26,50),(79,111,149)])
        b=Image.new('RGB',(3,1));b.putdata([(80,110,150),(4,21,47),(8,28,51)])
        first=ExactPaletteQuantizer(palette);forward=[first.quantize(i).tobytes() for i in [a,b]]
        second=ExactPaletteQuantizer(palette);reverse=[second.quantize(i).tobytes() for i in [b,a]]
        self.assertEqual(forward,reverse[::-1])

    def test_incomplete_bake_does_not_touch_existing_manifest(self):
        from unittest.mock import patch
        from tools import export_fire_veinhold_material_study as exporter
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp);dest=folder/'existing';dest.mkdir();manifest=dest/'manifest.json';manifest.write_text('existing playable study')
            with patch.object(exporter,'DEST',dest):
                with self.assertRaisesRegex(ValueError,'Incomplete'):exporter.export(folder/'missing')
            self.assertEqual(manifest.read_text(),'existing playable study')

    def test_black_render_floor_is_rejected_in_each_fixed_inspection_view(self):
        from PIL import Image
        from tools.export_fire_veinhold_material_study import check_sample_floors
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp)
            names=[m+'_'+light+'.png' for m in ['dry_basalt','wet_basalt']
                   for light in ['neutral','moonlit']]
            def sample(name, floor):
                image=Image.new('RGB',(480,320),floor)
                # Preserve visible rock geometry while the background fails,
                # matching the observed cached-render defect rather than an
                # entirely blank render. Whole-image brightness is insufficient.
                image.paste((30,35,45),(80,40,400,280))
                image.save(folder/name)
            for name in names:sample(name,(61,46,48))
            self.assertEqual(len(check_sample_floors(folder)),4)
            for name in names:
                with self.subTest(view=name):
                    sample(name,(0,0,0))
                    with self.assertRaisesRegex(ValueError,'Missing ash sample floor'):
                        check_sample_floors(folder)
                    sample(name,(61,46,48))

    def test_comparison_rejects_mixed_revisions_before_rendering_masks(self):
        from unittest.mock import patch
        from tools import compare_fire_veinhold_material_study as comparer
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);source=root/'source';source.mkdir()
            bank=root/'assets/story/fire_veinhold_material_study';bank.mkdir(parents=True)
            output=root/'review';output.mkdir()
            (source/'scene_config.json').write_text(json.dumps({'candidate_id':'current'}))
            manifest=bank/'manifest.json';manifest.write_text(json.dumps({'candidate_id':'current'}))
            capture={'candidate_id':'old','manifest_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'normal':{}}
            with patch.object(comparer,'ROOT',root),patch.object(comparer,'SOURCE',source),patch.object(comparer.subprocess,'run') as render:
                (output/'game_validation.json').write_text(json.dumps(capture))
                with self.assertRaisesRegex(AssertionError,'Stale'):comparer.comparisons('unused',output)
                capture['candidate_id']='current';capture['manifest_sha256']='wrong'
                (output/'game_validation.json').write_text(json.dumps(capture))
                with self.assertRaises(AssertionError):comparer.comparisons('unused',output)
                render.assert_not_called()

if __name__=='__main__':unittest.main()
