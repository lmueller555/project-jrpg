import pytest
from battle_model import BattleModel,BattleAction
from character_attributes import CharacterAttributes
from test_aether_edge_battle_model import FixedVariance


def model():return BattleModel(CharacterAttributes(),rng=FixedVariance())


def turn(b,actor='player'):
    b._complete_status_turn(BattleAction(actor,'skip',None,'Skip','skip','idle',0,0))


def test_tenacity_new_harmful_duration_only_and_ceil():
    b=model()
    b.apply_status('player','poison',duration=5)
    b.apply_status('player','tenacity')
    assert b.player.statuses.get('poison').remaining==5
    b.attempt_status_application('player','poison',duration=5,guaranteed=True)
    assert b.player.statuses.get('poison').remaining==3
    b.apply_status('player','stun')
    b.apply_status('player','sleep')
    b.apply_status('player','frozen')
    b.apply_status('player','regen',duration=5)
    assert b.player.statuses.get('stun').remaining==1
    assert b.player.statuses.get('sleep').remaining==1
    assert b.player.statuses.get('frozen').remaining==10
    assert b.player.statuses.get('regen').remaining==5


def test_renewal_registry_order_one_harmful_per_turn_after_poison_ticks():
    b=model()
    for key in ('bleed','poison','slow','regen','renewal'):b.apply_status('player',key)
    turn(b)
    assert 'poison' not in b.player.statuses and 'bleed' in b.player.statuses and 'slow' in b.player.statuses
    assert 'regen' in b.player.statuses
    events=b.drain_events()
    assert [e['status'] for e in events if e['type']=='status_tick']==['poison','regen']
    assert [e['cleansed'] for e in events if e.get('status')=='renewal' and e['type']=='status_triggered']==['poison']
    turn(b);assert 'bleed' not in b.player.statuses and 'slow' in b.player.statuses
    turn(b);assert 'slow' not in b.player.statuses


def test_renewal_no_consumption_on_creating_turn_and_does_not_remove_beneficial():
    b=model()
    b.player.atb=1;b.update(0);assert b.choose_action('guard')
    b.apply_status('player','renewal',duration=1)
    b.apply_status('player','poison',duration=2)
    b.apply_status('player','purity')
    b.update(b.current_action.duration)
    assert 'poison' in b.player.statuses
    turn(b)
    assert 'poison' not in b.player.statuses and 'purity' in b.player.statuses


def test_renewal_cleanses_frozen_on_a_forfeited_turn_token_and_does_not_tick_if_dead():
    b=model();b.apply_status('player','frozen');b.apply_status('player','renewal')
    turn(b);assert 'frozen' not in b.player.statuses
    c=model();c.apply_status('player','poison');c.apply_status('player','renewal');c.player.hp=1
    turn(c)
    assert not any(e['type']=='status_triggered' and e['status']=='renewal' for e in c.drain_events())


def test_legacy_provoke_tenacity_and_renewal():
    from test_lucan_support_model import LucanSupportModelTests
    b=LucanSupportModelTests().model()
    b.apply_status('enemy','tenacity');b.apply_status('enemy','renewal')
    lucan=b.combatant('lucan');lucan.atb=1;b.update(0)
    assert b.choose_action('provoke')
    b.update(b.current_action.duration)
    assert b._enemy_states['enemy'].provoke_turns==3
    turn(b,'enemy')
    assert not b._enemy_states['enemy'].provoke_turns
