"""Option B: deterministic grouped chips, overflow and cramped viewport fallback."""
from test_combat_status_presentation import setup
from battle_status_ui import display_statuses, ordered_candidates
import pygame

BUFFS=('haste','regen','refresh','fortune','precision','resilient')
DEBUFFS=('poison','silence','wither','curse','aether_leak')


def test_grouped_rows_have_four_per_polarity_and_exact_overflow(setup):
    game,b,scene,canvas=setup
    game.ui_surface=pygame.Surface((1440,960))
    for status in BUFFS+DEBUFFS:
        b.apply_status('player',status)
    scene.draw(canvas,game.ui_surface)
    ui=scene.status_ui
    statuses=display_statuses(b,b.player)
    chips=[(r,i) for r,a,i in ui.chips if a=='player']
    assert len(chips)==10  # four visible plus one overflow on each row
    assert len(ui.overflow['player','beneficial'][1])==2
    assert len(ui.overflow['player','harmful'][1])==1
    assert statuses[chips[0][1]].status_id=='haste'
    assert statuses[chips[5][1]].status_id=='silence'
    assert chips[0][0].top<chips[5][0].top
    col=scene.party_rows['player']['column']
    assert all(col.left<=rect.left<rect.right<=col.right and rect.bottom<col.top for rect,_ in chips)
    assert not any(a.colliderect(b) for i,(a,_) in enumerate(chips) for b,_ in chips[i+1:])
    # Duration refresh never changes rank or repositions actors.
    before=[i for _,i in chips];homes=scene._home_positions()
    b.apply_status('player','poison',duration=8)
    scene.draw(canvas,game.ui_surface)
    assert [i for _,a,i in ui.chips if a=='player']==before
    assert scene._home_positions()==homes


def test_cramped_view_retains_both_polarity_counts_and_inspector_access(setup):
    game,b,scene,canvas=setup
    game.audio.set_text_scale(1.5)
    for status in BUFFS+DEBUFFS:b.apply_status('player',status)
    scene.draw(canvas,game.ui_surface)
    assert scene.status_rail_compact
    ui=scene.status_ui
    for pol,expected in (('beneficial',6),('harmful',5)):
        rect,indices=ui.overflow['player',pol]
        assert len(indices)==expected
        assert scene.status_party_rows['player'].contains(rect)
        assert not scene.party_rows['player']['interactable'].colliderect(rect)
        scene.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=rect.center))
        actor,statuses=ui._selected()
        assert actor.identifier=='player' and len(statuses)==11
        assert statuses[ui.status_index].polarity==pol
        ui.open=False


def test_both_enemy_polarities_group_separately(setup):
    game,b,scene,canvas=setup
    game.ui_surface=pygame.Surface((1440,960))
    for status in BUFFS+DEBUFFS:b.apply_status('enemy',status)
    scene.draw(canvas,game.ui_surface)
    ui=scene.status_ui
    statuses=display_statuses(b,b.enemy)
    for pol in ('beneficial','harmful'):
        rect,indices=ui.overflow['enemy',pol]
        rows=ordered_candidates(statuses,pol)
        visible=[i for chip,who,i in ui.chips if who=='enemy' and chip!=rect
                 and i not in indices and statuses[i].polarity==pol]
        assert len(visible)<=4
        assert set(visible)|set(indices)=={i for i,_ in rows}
        assert all(statuses[i].polarity==pol for i in indices)
        assert rect.top>scene.enemy_rows['enemy']['atb'].bottom
    assert ui.overflow['enemy','beneficial'][0].top<ui.overflow['enemy','harmful'][0].top


def test_four_enemies_keep_visible_bodies_and_reachable_effects_at_maximum_text(setup):
    from test_random_enemy_groups import group
    from battle_scene import BattleScene
    game,_,_,canvas=setup
    model=group()
    scene=BattleScene(game, model, battlefield='cave_depths')
    for actor in (*model.party,*model.enemies):
        for status in BUFFS+DEBUFFS:model.apply_status(actor.identifier,status)
    for size,scale in (((1440,960),1),((480,320),1.5),((960,640),1.5)):
        game.ui_surface=pygame.Surface(size);game.audio.set_text_scale(scale)
        scene.draw(canvas,game.ui_surface)
        for actor in model.enemies:
            assert scene.enemy_rects[actor.identifier].width>0
            assert scene.enemy_rects[actor.identifier].height>0
            chips=[r for r,aid,_ in scene.status_ui.chips if aid==actor.identifier]
            assert chips and all(not r.colliderect(scene.enemy_rows[actor.identifier]['hp']) for r in chips)
            assert all(not r.colliderect(scene.enemy_rects[actor.identifier]) for r in chips)
        for actor in model.party:
            col=scene.party_rows[actor.identifier]
            chips=[r for r,aid,_ in scene.status_ui.chips if aid==actor.identifier]
            assert chips and all(scene.status_party_rows[actor.identifier].contains(r) for r in chips)
            assert all(not col['interactable'].colliderect(r) for r in chips)
