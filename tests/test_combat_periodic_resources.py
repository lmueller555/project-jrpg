import random
from battle_model import BattleModel, BattleAction
from character_attributes import CharacterAttributes
from combat_periodic import periodic_resource_amount


def model():
    return BattleModel(CharacterAttributes(),rng=random.Random(3))


def complete(b, actor='player'):
    b._complete_status_turn(BattleAction(actor,'skip',None,'Skip','skip','idle',0,0))


def test_regen_refresh_and_leak_tick_in_registry_order():
    b=model()
    b.player.hp=100
    b.player.mp=1
    for key in ('refresh','regen','aether_leak'):b.apply_status('player',key)
    complete(b)
    assert b.player.hp==107 and b.player.mp==2
    events=[e for e in b.drain_events() if e['type']=='status_tick']
    assert [e['status'] for e in events]==['aether_leak','regen','refresh']
    assert events[0]['mp_change']==-1
    assert events[1]['healing']==7
    assert events[2]['mp_change']==2


def test_clamp_no_crit_and_rounded_small_mp():
    b=model();b.player.hp=b.player.max_hp-1;b.player.mp=b.player.max_mp-1
    for key in ('regen','refresh'):b.apply_status('player',key)
    complete(b)
    assert b.player.hp==b.player.max_hp and b.player.mp==b.player.max_mp
    es=[e for e in b.drain_events() if e['type']=='status_tick']
    assert es[0]['healing']==1 and es[1]['mp_change']==1
    assert all('critical' not in e for e in es)
    assert periodic_resource_amount(9)==0
    assert periodic_resource_amount(10)==1


def test_regen_never_revives_after_poison_ko():
    b=model();b.player.hp=1
    for key in ('poison','regen'):b.apply_status('player',key)
    complete(b)
    assert b.player.hp==0 and not b.player.statuses.active()
    assert [e['status'] for e in b.drain_events() if e['type']=='status_tick']==['poison']


def test_creating_turn_no_recovery_and_duplicate_token_no_tick():
    b=model();b.player.hp=80;b.player.mp=10
    b.player.atb=1;b.update(0);assert b.choose_action('guard')
    b.apply_status('player','regen',duration=1)
    b.apply_status('player','refresh',duration=1)
    b.update(b.current_action.duration)
    assert (b.player.hp,b.player.mp)==(80,10)
    token=BattleAction('player','skip',None,'Skip','skip','idle',0,0)
    b._complete_status_turn(token);b._complete_status_turn(token)
    assert (b.player.hp,b.player.mp)==(87,12)
    assert not b.player.statuses.active()


def test_enemy_uses_its_own_maximum_and_no_minimum():
    b=model();b.enemy.mp=0
    b.apply_status('enemy','refresh')
    complete(b,'enemy')
    assert b.enemy.mp==0
