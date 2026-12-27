from battle_model import BattleModel,BattleAction
from character_attributes import CharacterAttributes
from test_aether_edge_battle_model import FixedVariance
from combat_damage import physical_damage


def model():return BattleModel(CharacterAttributes(),rng=FixedVariance())


def hit(b):
    a=BattleAction('enemy','bite','player','Bite','physical','bite',1,.5)
    return b._damage_target(a,b.enemy,b.player)


def test_resolve_survives_lethal_once():
    b=model();b.player.hp=1
    b.apply_status('player','resolve')
    hit(b);assert b.player.hp==1 and 'resolve' not in b.player.statuses
    hit(b);assert b.player.hp==0
    assert sum(e['type']=='status_triggered' and e['status']=='resolve' for e in b.drain_events())==1


def test_second_wind_only_on_crossing_and_uses_actual_damage_before_healing():
    b=model()
    b.player.hp=b.player.max_hp//4+1
    b.apply_status('player','second_wind')
    damage=physical_damage(b.enemy,b.player);before=b.player.hp
    assert damage>1 and damage<before
    hit(b)
    assert b.player.hp==before-damage+28
    event=next(e for e in b.drain_events() if e['type']=='impact')
    assert event['actual_hp_damage']==damage
    assert 'second_wind' not in b.player.statuses
    c=model();c.player.hp=20;c.apply_status('player','second_wind')
    hit(c)
    assert c.player.hp>0 and 'second_wind' in c.player.statuses


def test_resolve_then_second_wind_and_wither():
    b=model();b.player.hp=b.player.max_hp//4
    b.enemy.attributes['str']=50
    for status in ('resolve','second_wind','wither'):b.apply_status('player',status)
    hit(b)
    assert b.player.hp==15
    triggers=[e['status'] for e in b.drain_events() if e['type']=='status_triggered']
    assert triggers==['resolve','second_wind']
    assert 'resolve' not in b.player.statuses and 'second_wind' not in b.player.statuses


def test_absorbed_hit_does_not_consume_resolve_or_second_wind():
    b=model();b.player.hp=36
    b.apply_status('player','resolve');b.apply_status('player','second_wind')
    b.apply_status('player','barrier',parameters={'hp':100})
    assert hit(b)==0
    assert 'resolve' in b.player.statuses and 'second_wind' in b.player.statuses


def test_poison_resolve_and_exact_quarter_not_triggered():
    b=model();b.player.hp=5
    b.apply_status('player','poison');b.apply_status('player','resolve')
    b._complete_status_turn(BattleAction('player','skip',None,'Skip','skip','idle',0,0))
    assert b.player.hp==1 and 'resolve' not in b.player.statuses
    c=model();c.player.hp=40;c.apply_status('player','second_wind')
    loss,_=c._apply_hp_damage(c.player,5)
    assert loss==5 and c.player.hp==35 and 'second_wind' in c.player.statuses
