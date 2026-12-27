from fractions import Fraction
from battle_model import BattleModel
from character_attributes import CharacterAttributes
from combat_damage import physical_damage,magical_damage
from test_aether_edge_battle_model import FixedVariance
from test_combat_live_critical_damage import ScriptedRNG


def model(**kw):return BattleModel(CharacterAttributes(),rng=FixedVariance(),**kw)


def act(b,command='attack'):
    b.player.atb=1;b.update(0);assert b.choose_action(command)
    a=b.current_action;b.update(a.duration);return a


def test_overcharge_snapshot_applies_to_both_hybrid_components_and_consumes():
    b=model(weapon_equipped=True,active_gem='fire',learned_abilities=['flame_edge'])
    b.apply_status('player','overcharge')
    act(b,'guard');assert 'overcharge' in b.player.statuses
    a=act(b,'flame_edge')
    assert a.potency_percent==150
    assert a.damage==physical_damage(b.player,b.enemy,Fraction(3,2))+magical_damage(b.player,b.enemy,Fraction(3,4))
    assert 'overcharge' not in b.player.statuses


def test_overcharge_consumes_even_when_actual_miss():
    b=BattleModel(CharacterAttributes(),rng=ScriptedRNG([0.01]),random_outcomes=True)
    b.apply_status('player','overcharge')
    a=act(b)
    assert a.damage==0 and a.hp_damage_total==0 and 'overcharge' not in b.player.statuses


def test_siphon_only_actual_hp_damage_not_overkill_or_barrier():
    b=model();b.player.hp=40;b.enemy.hp=5
    b.apply_status('player','siphon')
    a=act(b)
    assert a.hp_damage_total==5 and b.player.hp==41
    c=model();c.player.hp=40;c.enemy.barrier=1000
    c.apply_status('player','siphon')
    a=act(c)
    assert a.hp_damage_total==0 and c.player.hp==40


def test_second_wind_does_not_fake_zero_damage_and_wither_reduces_siphon():
    b=model();b.player.hp=40;b.enemy.hp=b.enemy.max_hp//4+1
    b.apply_status('player','siphon');b.apply_status('player','wither')
    b.apply_status('enemy','second_wind')
    a=act(b)
    assert a.hp_damage_total>0
    expected=(a.hp_damage_total+5)//10
    assert b.player.hp==40+expected


def test_siphon_aoe_sum_and_no_overcharge_on_reaction():
    b=BattleModel.from_bestiary(CharacterAttributes(),'vespermaw',7,rng=FixedVariance(),guest_id='mira')
    enemy=b.enemy;enemy.hp-=100
    b.apply_status('enemy','siphon')
    b.apply_status('enemy','overcharge')
    before=enemy.hp
    b._start_action('enemy','vespermaw_confluence_roar')
    a=b.current_action;b.update(a.impact_at)
    assert a.potency_percent==150 and len(a.targets)==2
    assert enemy.hp==min(enemy.max_hp,before+(a.hp_damage_total+2)//5)
    c=model();c.apply_status('enemy','counterstance');c.apply_status('enemy','overcharge');c.apply_status('enemy','siphon')
    a=act(c)
    assert c.current_action.reaction and c.current_action.potency_percent==100
    assert 'overcharge' in c.enemy.statuses
    before=c.enemy.hp;reaction=c.current_action
    c.update(reaction.duration)
    assert c.enemy.hp==min(c.enemy.max_hp,before+(reaction.hp_damage_total+2)//5)
