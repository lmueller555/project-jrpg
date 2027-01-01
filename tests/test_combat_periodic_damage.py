from fractions import Fraction
import random

import pytest
from battle_model import BattleModel
from character_attributes import CharacterAttributes
from combat_periodic import periodic_damage_amount


def model():
    return BattleModel(CharacterAttributes(),rng=random.Random(3))


def turn(b, command='guard'):
    b.player.atb=1.
    b.update(0)
    assert b.choose_action(command)
    b.update(b.current_action.duration)


def test_poison_ticks_at_completed_turn_and_not_creating_turn():
    b=model()
    b.player.atb=1.;b.update(0)
    assert b.choose_action('guard')
    b.apply_status('player','poison',duration=2)
    hp=b.player.hp
    b.update(b.current_action.duration)
    assert b.player.hp==hp
    turn(b)
    assert b.player.hp==hp-7
    turn(b)
    assert b.player.hp==hp-14
    assert 'poison' not in b.player.statuses
    assert [e['damage'] for e in b.drain_events() if e['type']=='status_tick']==[7,7]


def test_burn_uses_fire_affinity_absorption_and_half_up():
    assert periodic_damage_amount(150,'burn')==5
    assert periodic_damage_amount(1,'poison')==1
    assert periodic_damage_amount(100,'burn',affinity=0)==0
    assert periodic_damage_amount(100,'burn',affinity=Fraction(3,2))==5
    assert periodic_damage_amount(1000,'poison',tier='boss')==10
    b=model()
    b.apply_status('player','burn')
    b.apply_status('player','frozen')
    b.player.hp-=30
    # Invoke the periodic boundary with an already-completed real action.
    from battle_model import BattleAction
    action=BattleAction('player','guard','player','Guard','guard','idle',1,.5)
    b._elemental_response=lambda target,element:(Fraction(1),True)
    before=b.player.hp
    b._complete_status_turn(action)
    assert b.player.hp==before+4 and 'frozen' in b.player.statuses
    b._elemental_response=lambda target,element:(Fraction(0),False)
    before=b.player.hp
    b._complete_status_turn(BattleAction('player','guard','player','Guard','guard','idle',1,.5))
    assert b.player.hp==before


def test_bleed_offensive_only_and_no_counter_tick():
    b=model()
    b.apply_status('player','bleed',duration=3)
    hp=b.player.hp
    turn(b)
    assert b.player.hp==hp
    turn(b,'attack')
    assert b.player.hp==hp-4
    assert b.player.statuses.get('bleed').remaining==1


def test_periodic_tick_on_skip_and_ko_clears_statuses():
    b=model()
    b.apply_status('player','poison')
    b.apply_status('player','stun')
    b.player.hp=5
    b.player.atb=1.
    b.update(0)
    assert b.ended and b.phase=='defeat' and b.player.hp==0
    assert not b.player.statuses.active()
    assert any(e['type']=='status_tick' and e['damage']==5 for e in b.drain_events())


def test_multiple_periodic_effects_order_and_duplicate_turn_token():
    from battle_model import BattleAction
    b=model()
    for status in ('bleed','burn','poison'):b.apply_status('player',status)
    action=BattleAction('player','attack','enemy','Attack','physical','attack',1,.5)
    before=b.player.hp
    b._complete_status_turn(action)
    after=b.player.hp
    assert before-after==15
    b._complete_status_turn(action)
    assert b.player.hp==after
    assert [e['status'] for e in b.drain_events() if e['type']=='status_tick']==['poison','burn','bleed']


def test_burn_damage_wakes_and_thaws_but_does_not_reduce_barrier():
    from battle_model import BattleAction
    b=model()
    for status in ('burn','sleep','frozen'):b.apply_status('player',status)
    b.player.barrier=500
    b._complete_status_turn(BattleAction('player','skip',None,'Skip','skip','idle',0,0))
    assert 'sleep' not in b.player.statuses and 'frozen' not in b.player.statuses
    assert b.player.barrier==500 and b.player.hp==b.player.max_hp-4


def test_live_boss_tick_uses_bestiary_tier_and_enemy_ko_resolves():
    from battle_model import BattleAction
    b=BattleModel(CharacterAttributes(),enemy_id='ridgeback_tusker',rng=random.Random(3))
    assert b.enemy_records['enemy']['metadata']['tier']=='boss'
    b.apply_status('enemy','poison')
    before=b.enemy.hp
    b._complete_status_turn(BattleAction('enemy','skip',None,'Skip','skip','idle',0,0))
    assert b.enemy.hp==before-periodic_damage_amount(b.enemy.max_hp,'poison',tier='boss')
    normal=model()
    normal.apply_status('enemy','poison')
    normal.apply_status('enemy','stun')
    normal.enemy.hp=1;normal.enemy.atb=1
    normal.update(0)
    assert normal.phase=='victory' and normal.enemy.hp==0
    assert normal.selected_target is None


@pytest.mark.parametrize('status', ('bleed', 'poison', 'burn'))
def test_lethal_periodic_damage_cannot_overturn_final_blow(status):
    b = model()
    b.player.hp = b.enemy.hp = 1
    assert b.apply_status('player', status)
    b.player.atb = 1.
    b.update(0)
    assert b.choose_action('attack')
    action = b.current_action
    # Preserve the finishing animation, but never run a post-victory tick.
    b.update(action.impact_at)
    assert b.enemy.hp == 0 and b.player.hp == 1
    b.update(action.duration - action.impact_at)
    assert b.phase == 'victory' and b.player.hp == 1
    assert b.last_action is action and b.current_action is None
    assert not b.player.statuses.active()
    b.update(100)
    events = b.drain_events()
    assert not any(e['type'] == 'status_tick' for e in events)
    assert [e['outcome'] for e in events if e['type'] == 'result'] == ['victory']


@pytest.mark.parametrize('status', ('bleed', 'poison', 'burn'))
def test_periodic_damage_still_resolves_if_another_enemy_survives(status):
    b = BattleModel.from_bestiary_group(
        CharacterAttributes(), [{'enemy_id': 'cave_bat', 'level': 2}]*2,
        initial_atb=False, rng=random.Random(3))
    b.player.hp = b.enemy.hp = 1
    assert b.apply_status('player', status)
    turn(b, 'attack')
    assert b.enemy.hp == 0 and b.enemies[1].hp > 0
    assert b.phase == 'defeat' and b.player.hp == 0
    events = b.drain_events()
    assert [e['status'] for e in events if e['type'] == 'status_tick'] == [status]


def test_successful_flee_ends_before_pending_periodic_damage():
    b = model()
    b.player.hp = 1
    assert b.apply_status('player', 'poison')
    turn(b, 'flee')
    assert b.phase == 'fled' and b.player.hp == 1
    assert not b.player.statuses.active()
    assert not any(e['type'] == 'status_tick' for e in b.drain_events())


def test_terminal_action_does_not_process_periodic_healing_either():
    b = model()
    b.player.hp = 50
    b.enemy.hp = 1
    assert b.apply_status('player', 'regen')
    turn(b, 'attack')
    assert b.phase == 'victory' and b.player.hp == 50
    assert not any(e['type'] == 'status_tick' for e in b.drain_events())
