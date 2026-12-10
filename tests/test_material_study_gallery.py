"""Exercise the real title/Gallery route, including translated controls and restoration."""
import gc
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch,MagicMock
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT','1')
import pygame
from main import Game

class MaterialStudyGalleryTests(unittest.TestCase):
    def test_actual_gallery_controls_completion_and_parent_restoration(self):
        self.exercise_gallery('fire_veinhold_material_study')

    def test_main_island_gallery_controls_completion_and_parent_restoration(self):
        self.exercise_gallery('fire_veinhold_main_island_study')

    def test_fortress_gallery_controls_completion_and_parent_restoration(self):
        self.exercise_gallery('fire_veinhold_fortress_study')

    def exercise_gallery(self, entry_id):
        with tempfile.TemporaryDirectory() as folder, patch('pygame.mixer.music',MagicMock()):
            folder=Path(folder);save=folder/'journey.json';settings=folder/'settings.json'
            game=Game(window_size=(960,720),fullscreen=False,save_path=save,settings_path=settings)
            try:
                pygame.event.clear();signature=game._progress_signature();world=id(game.world)
                saved={p.name:p.read_bytes() for p in folder.iterdir() if p.is_file()}
                self.assertTrue(game.open_gallery());self.assertTrue(game.launch_gallery_scene(entry_id),game.gallery.error)
                session=game.gallery_session;scene=session.game.cinematic
                self.assertFalse(session.game.save_store.enabled);self.assertFalse(session.game.save_progress())
                game.draw()
                self.assertIsNotNone(game.gallery_session,game.gallery.error)
                # Real Gallery toolbar/layout at ordinary and larger windows
                # must preserve whole source pixels instead of stretching them.
                for window_size in [(960,640),(960,720),(1440,1000)]:
                    game.window=pygame.display.set_mode(window_size);game.draw()
                    rect=scene.picture_rect;self.assertIsNotNone(rect)
                    factor=rect.width//480
                    self.assertIn(factor,(1,2,3));self.assertEqual(rect.size,(480*factor,320*factor))
                    source=scene._frame(scene.state_at(scene.elapsed)['frame'])
                    for x in (24,159,320):
                        for dx,dy in ((0,0),(factor-1,factor-1)):
                            self.assertEqual(session.game.ui_surface.get_at((rect.x+x*factor+dx,rect.y+160*factor+dy)),source.get_at((x,160)))
                pygame.event.clear();pygame.event.post(pygame.event.Event(pygame.WINDOWFOCUSGAINED));game.handle_events()
                def key(code):
                    pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=code,repeat=False))
                    pygame.event.post(pygame.event.Event(pygame.KEYUP,key=code))
                    self.assertTrue(game.handle_events())
                key(pygame.K_p);self.assertTrue(scene.paused)
                t=scene.elapsed;game.update(.5,(0,0),False);self.assertEqual(scene.elapsed,t)
                key(pygame.K_p);self.assertFalse(scene.paused)
                key(pygame.K_RIGHTBRACKET);self.assertEqual(scene.state_at(scene.elapsed)['index'],1)
                key(pygame.K_LEFTBRACKET);self.assertEqual(scene.state_at(scene.elapsed)['index'],0)
                scene.render_frame();self.assertTrue(scene._cache)
                key(pygame.K_r);self.assertIsNot(game.gallery_session,session);self.assertFalse(scene._cache)
                scene=game.gallery_session.game.cinematic;scene.elapsed=scene.duration-.001
                game.update(.01,(0,0),False);game.update(.01,(0,0),False)
                self.assertIsNone(game.gallery_session);self.assertTrue(game.on_gallery)
                self.assertEqual(signature,game._progress_signature());self.assertEqual(world,id(game.world))
                self.assertEqual(saved,{p.name:p.read_bytes() for p in folder.iterdir() if p.is_file()})
            finally:
                if game.gallery_session is not None:game.gallery_session.close()
                game.music.stop();game.opening_audio.reset();game.regional_audio.reset();pygame.quit();gc.collect()

if __name__=='__main__':unittest.main()
