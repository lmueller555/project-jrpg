"""Inspector art, grouped pages and overflow hover target the real actor."""
from unittest.mock import patch
import pygame

from battle_status_ui import DisplayStatus, display_statuses
from status_icon_art import status_icon
from test_combat_status_presentation import setup
from test_status_grouped_rows import BUFFS, DEBUFFS
from ui_style import Painter


def test_explicit_duration_units():
    assert DisplayStatus('poison',1).duration_label=='1 recipient turn'
    assert DisplayStatus('poison',3).duration_label=='3 recipient turns'
    assert DisplayStatus('frozen',12.1).duration_label=='13 charging seconds'


def test_overflow_hover_and_keyboard_open_same_actor_and_hidden_effect(setup):
    game,b,scene,canvas=setup
    game.ui_surface=pygame.Surface((1440,960))
    for status in BUFFS+DEBUFFS:b.apply_status('player',status)
    scene.draw(canvas,game.ui_surface)
    ui=scene.status_ui
    for pol,count in (('beneficial',2),('harmful',1)):
        rect,hidden=ui.overflow['player',pol]
        scene._pointer=rect.center;scene.draw(canvas,game.ui_surface)
        assert len(hidden)==count
        assert ui.hover_label.startswith(f'{count} hidden {pol} effect')
        assert ui.hovered==('player',hidden[0])
        scene.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_i))
        actor,statuses=ui._selected()
        assert actor.identifier=='player'
        assert ui.status_index==hidden[0] and statuses[ui.status_index].polarity==pol
        scene.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE))
        assert not ui.open and b.current_action is None


def test_grouped_inspector_matches_approved_standard_view_and_paginates(setup):
    game,b,scene,canvas=setup
    for status in BUFFS+DEBUFFS:b.apply_status('player',status)
    game.ui_surface=pygame.Surface((1440,960))
    ui=scene.status_ui
    ui.show('player',0)
    images=[]
    original=Painter.image
    def record(painter,surface,rect):
        images.append(surface)
        return original(painter,surface,rect)
    with patch.object(Painter,'image',record):scene.draw(canvas,game.ui_surface)
    assert ui.group_headers==[('harmful',5),('beneficial',6)]
    assert ui.list_pages==1 and len(ui.rows)==11
    for status in BUFFS+DEBUFFS:assert any(im is status_icon(status) for im in images)
    game.ui_surface=pygame.Surface((480,320));game.audio.set_text_scale(1.5)
    scene.draw(canvas,game.ui_surface)
    assert ui.list_pages>1
    assert ui.controls['list_next'].width>0
    scene.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=ui.controls['list_next'].center))
    scene.draw(canvas,game.ui_surface)
    assert ui.list_page==1
    assert ui.status_index in ui.rows
    seen=set()
    for _ in range(11):
        scene.draw(canvas,game.ui_surface)
        assert ui.status_index in ui.rows
        assert all(pygame.Rect(30,72,168,194).contains(r) for r in ui.rows.values())
        seen.add(ui.status_index)
        scene.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_DOWN))
    assert len(seen)==11
