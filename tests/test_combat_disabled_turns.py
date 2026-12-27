import random
import pytest
from battle_model import BattleModel
from character_attributes import CharacterAttributes


def model():
    return BattleModel(CharacterAttributes(),rng=random.Random(4))


def ready(b, actor):
    actor.atb=1.
    b.update(0)


def test_stun_forfeits_one_turn_expiring_other_statuses_and_refractory():
    b=model()
    b.apply_status('player','stun')
    b.apply_status('player','regen',duration=2)
    b.player.staggered_since_turn=True
    mp=b.player.mp
    ready(b,b.player)
    assert b.phase=='charging' and b.current_action is None
    assert b.player.atb==0 and b.player.mp==mp
    assert 'stun' not in b.player.statuses
    assert b.player.statuses.get('regen').remaining==1
    assert not b.player.staggered_since_turn
    assert any(e['type']=='turn_skipped' and e['status']=='stun' for e in b.drain_events())
    ready(b,b.player)
    assert b.waiting_for_player


def test_sleep_forfeits_two_turns_and_enemy_sequence_does_not_advance():
    b=model()
    state=b._enemy_states['enemy']
    sequence_index=state.action_index
    b.apply_status('enemy','sleep')
    b.apply_status('enemy','stun')
    ready(b,b.enemy)
    assert b.enemy.statuses.get('sleep').remaining==1
    assert 'stun' not in b.enemy.statuses
    ready(b,b.enemy)
    assert 'sleep' not in b.enemy.statuses
    assert state.action_index==sequence_index and b.current_action is None
    ready(b,b.enemy)
    assert b.current_action.actor=='enemy'


def test_sleep_wakes_on_hp_damage_not_barrier_absorption():
    b=model()
    b.apply_status('enemy','sleep')
    b.enemy.barrier=10000
    ready(b,b.player);assert b.choose_action('attack')
    b.update(b.current_action.impact_at)
    assert 'sleep' in b.enemy.statuses
    b.update(b.current_action.duration)
    b.enemy.barrier=0
    ready(b,b.player);assert b.choose_action('attack')
    b.update(b.current_action.impact_at)
    assert 'sleep' not in b.enemy.statuses
    assert any(e.get('reason')=='hp_damage' and e.get('status')=='sleep' for e in b.drain_events())


def test_ready_menu_replaced_and_all_sleepers_eventually_recover():
    b=model()
    ready(b,b.player)
    assert b.waiting_for_player
    b.apply_status('player','sleep')
    assert not b.waiting_for_player and not b.ready_members
    b.apply_status('enemy','sleep')
    b.enemy.atb=1.
    b.update(100)
    assert b.waiting_for_player
    assert 'sleep' not in b.player.statuses and 'sleep' not in b.enemy.statuses
    assert sum(e['type']=='turn_skipped' for e in b.drain_events())==4


def test_disabled_counterattacker_cannot_react():
    b=model()
    b.apply_status('enemy','counterstance')
    b.apply_status('enemy','stun')
    ready(b,b.player);assert b.choose_action('attack')
    b.update(b.current_action.duration)
    assert not any(e['type']=='counterattack_queued' for e in b.drain_events())
