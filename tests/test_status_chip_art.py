"""Production chip glyphs and compact counters preserve duration semantics."""
import os
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
from unittest.mock import patch
import pygame
from battle_status_ui import DisplayStatus
from combat_statuses import STATUS_DEFINITIONS
from status_icon_art import status_icon, ICON_SIZE
from test_combat_status_presentation import setup
from ui_style import Painter


def test_all_icon_surfaces_are_native_transparent():
    for key in STATUS_DEFINITIONS:
        im = status_icon(key)
        assert im.get_size() == ICON_SIZE
        assert im.get_flags() & pygame.SRCALPHA
        assert status_icon(key) is im


def test_only_compact_turn_counter_drops_t():
    turns = DisplayStatus('poison', 3)
    frozen = DisplayStatus('frozen', 12.1)
    assert (turns.time, turns.compact_time) == ('3t', '3')
    assert (frozen.time, frozen.compact_time) == ('13s', '13s')


def test_actual_battle_painter_draws_icons_and_numeric_counters(setup):
    game,b,scene,canvas=setup
    b.apply_status('player', 'poison', duration=3)
    b.apply_status('player', 'frozen', duration=13)
    images=[]; texts=[]
    original_image=Painter.image; original_text=Painter.text
    def capture_image(painter, surface, rect):
        images.append((surface, pygame.Rect(rect)))
        return original_image(painter,surface,rect)
    def capture_text(painter,text,*args,**kwargs):
        texts.append(str(text))
        return original_text(painter,text,*args,**kwargs)
    with patch.object(Painter,'image',capture_image), patch.object(Painter,'text',capture_text):
        scene.draw(canvas,game.ui_surface)
    assert any(s is status_icon('poison') and r.size==ICON_SIZE for s,r in images)
    assert any(s is status_icon('frozen') and r.size==ICON_SIZE for s,r in images)
    assert '3' in texts and '13s' in texts
    assert 'POI 3t' not in texts
