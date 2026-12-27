from fractions import Fraction
import pytest
from battle_model import BattleModel,BattleAction
from character_attributes import CharacterAttributes
from combat_damage import physical_damage,magical_damage
from combat_elemental_statuses import elemental_status_multiplier
from test_aether_edge_battle_model import FixedVariance


def model():
    return BattleModel(CharacterAttributes(),weapon_equipped=True,active_gem='fire',
                       learned_abilities=['flame_edge'],rng=FixedVariance())


def strike(b):
    b.player.atb=1;b.update(0);assert b.choose_action('flame_edge')
    a=b.current_action;b.update(a.duration);return a.damage


def test_matching_elemental_ward_only_reduces_magical_component():
    b=model();b.apply_status('enemy','elemental_ward',parameters={'element':'fire'})
    expected=physical_damage(b.player,b.enemy)+magical_damage(b.player,b.enemy,Fraction(1,4))
    assert strike(b)==expected
    c=model();c.apply_status('enemy','elemental_ward',parameters={'element':'ice'})
    assert strike(c)==physical_damage(c.player,c.enemy)+magical_damage(c.player,c.enemy,Fraction(1,2))


def test_fracture_multiplies_existing_weakness_and_cancels_ward():
    b=model();b.apply_status('enemy','elemental_fracture',parameters={'element':'fire'})
    b._elemental_response=lambda target,element:(Fraction(2),False)
    expected=physical_damage(b.player,b.enemy)+magical_damage(b.player,b.enemy,Fraction(3,4),affinity=2)
    assert strike(b)==expected
    c=model()
    for key in ('elemental_ward','elemental_fracture'):c.apply_status('enemy',key,parameters={'element':'fire'})
    assert elemental_status_multiplier(c.enemy.statuses,'fire')==1


def test_immunity_absorption_unaffected_and_parameter_refresh():
    b=model()
    b.apply_status('enemy','elemental_fracture',parameters={'element':'ice'})
    b.apply_status('enemy','elemental_fracture',parameters={'element':'fire'})
    assert elemental_status_multiplier(b.enemy.statuses,'ice')==1
    assert elemental_status_multiplier(b.enemy.statuses,'fire')==Fraction(3,2)
    b._elemental_response=lambda t,e:(Fraction(0),False)
    assert strike(b)==physical_damage(b.player,b.enemy)
    c=model();c.enemy.hp=40
    c.apply_status('enemy','elemental_ward',parameters={'element':'fire'})
    c._elemental_response=lambda t,e:(Fraction(1),True)
    physical=physical_damage(c.player,c.enemy);healing=magical_damage(c.player,c.enemy,Fraction(1,2))
    assert strike(c)==physical
    assert c.enemy.hp==min(c.enemy.max_hp,40-physical+healing)


@pytest.mark.parametrize('payload',[None,{}, {'element':'non_elemental'},{'element':'typo'},{'element':'fire','extra':1}])
def test_invalid_elemental_payload_rejected_before_purity(payload):
    b=model();b.apply_status('enemy','purity')
    with pytest.raises(ValueError):
        b.attempt_status_application('enemy','elemental_fracture',parameters=payload,guaranteed=True)
    assert 'purity' in b.enemy.statuses


def test_burn_respects_matching_ward_and_fracture():
    b=model()
    b.apply_status('player','burn')
    b.apply_status('player','elemental_ward',parameters={'element':'fire'})
    b._complete_status_turn(BattleAction('player','skip',None,'Skip','skip','idle',0,0))
    assert b.player.hp==b.player.max_hp-2
    c=model();c.apply_status('player','burn')
    c.apply_status('player','elemental_fracture',parameters={'element':'fire'})
    c._complete_status_turn(BattleAction('player','skip',None,'Skip','skip','idle',0,0))
    assert c.player.hp==c.player.max_hp-6
