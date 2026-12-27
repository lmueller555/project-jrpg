from fractions import Fraction
from battle_model import BattleModel
from character_attributes import CharacterAttributes
from combat_damage import physical_damage,magical_damage
from test_aether_edge_battle_model import FixedVariance


def model(**kw):return BattleModel(CharacterAttributes(),rng=FixedVariance(),**kw)


def act(b,command='attack'):
    b.player.atb=1;b.update(0);assert b.choose_action(command)
    a=b.current_action;b.update(a.duration);return a


def test_reflect_only_once_even_both_have_it_no_self_siphon():
    b=model(learned_abilities=['aether_dart'])
    b.player.hp=60
    for who in ('player','enemy'):b.apply_status(who,'reflect')
    b.apply_status('player','siphon')
    before=b.enemy.hp
    expected=magical_damage(b.player,b.player,b.actions['aether_dart']['potency'])
    a=act(b,'aether_dart')
    assert b.enemy.hp==before and b.player.hp==60-expected
    assert a.reflected_from=='enemy' and a.hp_damage_total==0
    assert 'reflect' in b.player.statuses and 'reflect' not in b.enemy.statuses


def test_reflect_does_not_consume_on_hybrid_or_aoe():
    b=model(weapon_equipped=True,active_gem='fire',learned_abilities=['flame_edge'])
    b.apply_status('enemy','reflect')
    act(b,'flame_edge');assert 'reflect' in b.enemy.statuses
    c=BattleModel.from_bestiary(CharacterAttributes(),'vespermaw',7,rng=FixedVariance(),guest_id='mira')
    c.apply_status('player','reflect')
    c._start_action('enemy','vespermaw_confluence_roar')
    a=c.current_action;c.update(a.impact_at)
    assert 'reflect' in c.player.statuses and a.reflected_from is None


def test_imbuement_basic_hybrid_no_secondary_avoidance_and_thaws():
    b=model()
    b.apply_status('player','elemental_imbuement',parameters={'element':'fire'})
    b.apply_status('enemy','frozen')
    expected=physical_damage(b.player,b.enemy)+magical_damage(b.player,b.enemy,Fraction(1,2))
    a=act(b)
    assert a.damage==expected and 'frozen' not in b.enemy.statuses
    event=next(e for e in b.drain_events() if e['type']=='impact')
    assert event['imbuement_element']=='fire' and event['imbuement_damage']>0


def test_imbuement_respects_absorb_immunity_and_ward():
    b=model();b.apply_status('player','elemental_imbuement',parameters={'element':'fire'})
    b.enemy.hp=40
    b._elemental_response=lambda t,e:(Fraction(1),e=='fire')
    physical=physical_damage(b.player,b.enemy)
    healing=magical_damage(b.player,b.enemy,Fraction(1,2))
    assert act(b).damage==physical
    assert b.enemy.hp==min(b.enemy.max_hp,40-physical+healing)
    c=model();c.apply_status('player','elemental_imbuement',parameters={'element':'fire'})
    c.apply_status('enemy','elemental_ward',parameters={'element':'fire'})
    expected=physical_damage(c.player,c.enemy)+magical_damage(c.player,c.enemy,Fraction(1,4))
    assert act(c).damage==expected
    d=model();d.apply_status('player','elemental_imbuement',parameters={'element':'fire'})
    d._elemental_response=lambda t,e:(Fraction(0) if e=='fire' else Fraction(1),False)
    assert act(d).damage==physical_damage(d.player,d.enemy)


def test_imbuement_not_a_separate_spellblade_or_counterattack_and_cap():
    b=model(weapon_equipped=True,active_gem='fire',learned_abilities=['flame_edge'])
    b.apply_status('player','elemental_imbuement',parameters={'element':'fire'})
    expected=physical_damage(b.player,b.enemy)+magical_damage(b.player,b.enemy,Fraction(1,2))
    assert act(b,'flame_edge').damage==expected
    c=model();c.player.attributes.update(str=999,mag=999);c.enemy.hp=c.enemy.attributes['hp']=100000
    c.apply_status('player','elemental_imbuement',parameters={'element':'fire'})
    assert act(c).damage==9999


def test_reflected_enemy_attack_can_end_battle_without_player_damage():
    b=model();b.apply_status('player','reflect')
    b.enemy.hp=1
    b._start_action('enemy','wing_gust')
    b.update(b.current_action.duration)
    assert b.phase=='victory' and b.enemy.hp==0 and b.player.hp==b.player.max_hp
