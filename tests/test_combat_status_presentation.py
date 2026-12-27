"""Native-size, scaled, keyboard and pointer status UI regression."""
import os
import random
from types import SimpleNamespace

os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import pygame
import pytest
from audio_settings import AudioSettings
from battle_model import BattleModel
from battle_scene import BattleScene
from battle_status_ui import display_statuses,PRESENTATION
from combat_statuses import STATUS_DEFINITIONS
from character_attributes import CharacterAttributes
from test_battle_status_ui import EmptySprites
from ui_style import UIStyle


@pytest.fixture
def setup():
    pygame.display.init();pygame.font.init()
    game=SimpleNamespace(window=pygame.display.set_mode((480,320)),
        ui_surface=pygame.Surface((480,320)),audio=AudioSettings(),
        to_canvas=lambda p:p)
    game.audio.set_effects(0);game.ui=UIStyle(game)
    b=BattleModel(CharacterAttributes(),rng=random.Random(4))
    scene=BattleScene(game,b,sprites=EmptySprites())
    canvas=pygame.Surface((480,320))
    yield game,b,scene,canvas
    pygame.quit()


def test_catalog_complete_and_unique():
    assert set(PRESENTATION)==set(STATUS_DEFINITIONS)
    assert len(PRESENTATION)==65
    assert len({x['code'] for x in PRESENTATION.values()})==65


def test_chips_render_open_by_click_and_cancel_without_attacking(setup):
    game,b,scene,canvas=setup
    b.apply_status('player','poison')
    b.apply_status('player','regen')
    b.apply_status('enemy','frozen')
    scene.draw(canvas,game.ui_surface)
    assert len(scene.status_ui.chips)>=2
    rect,actor,index=next(x for x in scene.status_ui.chips if x[1]=='player')
    assert rect.bottom<=scene.panel_rect.top
    scene.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=rect.center))
    assert scene.status_ui.open
    actor,statuses=scene.status_ui._selected();assert actor.identifier=='player'
    before=(b.player.atb,b.enemy.atb,b.enemy.statuses.get('frozen').remaining)
    scene.update(2)
    assert before==(b.player.atb,b.enemy.atb,b.enemy.statuses.get('frozen').remaining)
    scene.draw(canvas,game.ui_surface)
    scene.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_RIGHT))
    actor,statuses=scene.status_ui._selected();assert actor.identifier=='enemy' and statuses[0].time=='20s'
    scene.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE))
    assert not scene.status_ui.open and b.current_action is None


def test_status_overflow_keyboard_navigation_and_large_text_detail_pages(setup):
    game,b,scene,canvas=setup
    # All statuses can be shown by the inspector, irrespective of badge capacity.
    for status in STATUS_DEFINITIONS:
        if status in ('haste','slow','provoked','barrier','elemental_ward','elemental_fracture','elemental_imbuement'):continue
        b.apply_status('player',status)
    b.apply_status('player','elemental_ward',parameters={'element':'fire'})
    b.apply_status('player','elemental_fracture',parameters={'element':'ice'})
    b.apply_status('player','elemental_imbuement',parameters={'element':'water'})
    for size in ((480,320),(960,640)):
        game.ui_surface=pygame.Surface(size)
        for scale in (1.0,1.5):
            game.audio.set_text_scale(scale)
            scene.draw(canvas,game.ui_surface)
            assert scene.status_ui.chips
            assert len(scene.status_ui.chips)<len(b.player.statuses.active())
            scene.status_ui.show('player',0)
            actor,statuses=scene.status_ui._selected()
            for index in range(len(statuses)):
                scene.status_ui.status_index=index;scene.status_ui.detail_page=0
                scene.draw(canvas,game.ui_surface)
                assert scene.status_ui.detail_bounds
                for page in range(scene.status_ui.detail_pages):
                    scene.status_ui.detail_page=page;scene.draw(canvas,game.ui_surface)
                    assert all(pygame.Rect(205,72,245,194).contains(r) for r in scene.status_ui.detail_bounds)
            scene.status_ui.open=False


def test_keyboard_i_and_reduced_motion_static_badge(setup):
    game,b,scene,canvas=setup
    b.apply_status('player','frozen');b.apply_status('enemy','frozen')
    game.audio.set_reduced_motion(True)
    scene.draw(canvas,game.ui_surface)
    scene.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_i))
    assert scene.status_ui.open
    scene.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_i))
    assert not scene.status_ui.open
