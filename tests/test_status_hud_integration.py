"""Full runtime presentation witness for the approved Option B HUD."""
import pygame
from unittest.mock import patch

from battle_status_ui import display_statuses
from combat_statuses import STATUS_DEFINITIONS
from status_icon_art import status_icon
from test_combat_status_presentation import setup
from tools.render_status_hud_review import scenario
from ui_style import Painter


def test_every_status_can_render_its_approved_glyph_and_inspector(setup):
    game,model,scene,canvas=setup
    game.ui_surface=pygame.Surface((960,640))
    original=Painter.image
    seen=set()
    for key in STATUS_DEFINITIONS:
        model._clear_statuses(model.player,'fixture_reset')
        model.player.barrier=0;model.player.barrier_turns=0
        kwargs=({'parameters':{'element':'fire'}} if key in ('elemental_ward','elemental_fracture','elemental_imbuement')
                else {'parameters':{'hp':20}} if key=='barrier' else {'source_id':'enemy'} if key=='provoked' else {})
        assert model.apply_status('player',key,**kwargs),key
        captures=[]
        def capture(painter,surface,rect):
            captures.append(surface)
            return original(painter,surface,rect)
        with patch.object(Painter,'image',capture):
            scene.status_ui.open=False;scene.draw(canvas,game.ui_surface)
            assert any(im is status_icon(key) for im in captures),key
            rect,_,_=next(chip for chip in scene.status_ui.chips if chip[1]=='player')
            assert scene.status_ui.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1),rect.center)
            actor,statuses=scene.status_ui._selected()
            assert actor.identifier=='player'
            assert statuses[scene.status_ui.status_index].status_id==key
            captures.clear();scene.draw(canvas,game.ui_surface)
            assert any(im is status_icon(key) for im in captures),key
            assert scene.status_ui.detail_bounds
        seen.add(key)
    assert seen==set(STATUS_DEFINITIONS)


def test_stale_painted_chip_resolves_status_identity_after_expiry(setup):
    game,model,scene,canvas=setup
    model.apply_status('player','poison',duration=1)
    model.apply_status('player','silence',duration=2)
    model.apply_status('player','wither',duration=2)
    scene.draw(canvas,game.ui_surface)
    statuses=display_statuses(model,model.player)
    rect,index=next((r,i) for r,a,i in scene.status_ui.chips if a=='player' and statuses[i].status_id=='silence')
    # An effect earlier in registry order disappears after painting, before input.
    model._status_changes(model.player,(model.player.statuses.remove('poison',reason='duration'),))
    assert scene.status_ui.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1),rect.center)
    _,statuses=scene.status_ui._selected()
    assert statuses[scene.status_ui.status_index].status_id=='silence'


def test_actual_approved_scene_stress_matrix_preserves_clocks_and_layout(setup):
    for is_group in (False,True):
        game,model,scene,canvas=scenario(group=is_group)
        before=tuple((a.identifier,a.hp,a.mp,a.atb,tuple(a.statuses.active())) for a in (*model.party,*model.enemies))
        for size,scale in (((1440,960),1.),((960,640),1.25),((480,320),1.5)):
            for reduced in (False,True):
                game.audio.set_text_scale(scale);game.audio.set_reduced_motion(reduced)
                game.ui_surface=pygame.Surface(size)
                scene.status_ui.open=False;scene.draw(canvas,game.ui_surface)
                ui=scene.status_ui
                for actor in model.party:
                    col=scene.party_rows[actor.identifier]
                    rects=[r for r,who,_ in ui.chips if who==actor.identifier]
                    assert rects and all(scene.status_party_rows[actor.identifier].contains(r) for r in rects)
                    assert all(not r.colliderect(col['interactable']) and not r.colliderect(col['row']) for r in rects)
                rects=[r for r,_,_ in ui.chips]
                assert all(not a.colliderect(b) for i,a in enumerate(rects) for b in rects[i+1:])
                for enemy in model.enemies:
                    assert scene.enemy_rects[enemy.identifier].width>0 and scene.enemy_rects[enemy.identifier].height>0
                    assert any(who==enemy.identifier for _,who,_ in ui.chips)
                assert not any(ui.button.colliderect(r) for r in scene.command_rects.values())
                if not scene.status_rail_compact and scene.target_marker_rects.get('ring'):
                    assert all(not scene.target_marker_rects['ring'].colliderect(r) for r in rects)
                assert scene._atb_color(model.player)=='#ef5350'
                assert scene._atb_color(model.party[1])=='#f8fbff'
                assert scene._atb_color(model.party[2])=='#5da9e9'
                ui.show('player',0);scene.draw(canvas,game.ui_surface)
                scene.update(2)
                assert tuple((a.identifier,a.hp,a.mp,a.atb,tuple(a.statuses.active())) for a in (*model.party,*model.enemies))==before
                scene.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE))
                assert not ui.open and model.current_action is None
