from fractions import Fraction
from battle_model import BattleModel
from character_attributes import CharacterAttributes
from combat_damage import physical_damage,magical_damage
from combat_damage_statuses import incoming_damage_multiplier
from test_aether_edge_battle_model import FixedVariance


def model(**kwargs):
    return BattleModel(CharacterAttributes(),rng=FixedVariance(),**kwargs)


def attack(b,action='attack'):
    b.player.atb=1;b.update(0);assert b.choose_action(action)
    a=b.current_action;b.update(a.duration)
    return a.damage


def test_component_protection_and_exposure_before_rounding():
    b=model()
    b.apply_status('enemy','protect')
    b.apply_status('enemy','exposed')
    assert attack(b)==physical_damage(b.player,b.enemy,Fraction(3,4))
    c=model(learned_abilities=['aether_dart'])
    c.apply_status('enemy','shell')
    assert attack(c,'aether_dart')==magical_damage(c.player,c.enemy,Fraction(str(c.actions['aether_dart']['potency']))/2)


def test_hybrid_physical_magical_components_protected_independently():
    b=model(learned_abilities=['flame_edge'],weapon_equipped=True,active_gem='fire')
    b.apply_status('enemy','protect')
    expected=physical_damage(b.player,b.enemy,Fraction(1,2))+magical_damage(b.player,b.enemy,Fraction(1,2))
    assert attack(b,'flame_edge')==expected
    c=model(learned_abilities=['flame_edge'],weapon_equipped=True,active_gem='fire')
    c.apply_status('enemy','shell')
    expected=physical_damage(c.player,c.enemy)+magical_damage(c.player,c.enemy,Fraction(1,4))
    assert attack(c,'flame_edge')==expected


def test_guarded_independent_guard_consumed_on_damage_even_barrier_absorbed():
    b=model()
    b.apply_status('enemy','guarded');b.enemy.guarded=True
    b.enemy.barrier=500
    expected=physical_damage(b.player,b.enemy,Fraction(1,2),protected=True)
    assert attack(b)==0 and b.enemy.barrier==500-expected
    assert 'guarded' not in b.enemy.statuses and not b.enemy.guarded


def test_guarded_not_consumed_on_immune_and_absorption():
    b=model(learned_abilities=['aether_dart'])
    b.apply_status('enemy','guarded')
    b._elemental_response=lambda t,e:(0,False)
    assert attack(b,'aether_dart')==0 and 'guarded' in b.enemy.statuses
    c=model(learned_abilities=['aether_dart'])
    c.apply_status('enemy','guarded');c.apply_status('enemy','shell')
    c._elemental_response=lambda t,e:(1,True)
    c.enemy.hp=1
    expected=magical_damage(c.player,c.enemy,c.actions['aether_dart']['potency'])
    assert attack(c,'aether_dart')==0 and 'guarded' in c.enemy.statuses
    assert c.enemy.hp==min(c.enemy.max_hp,1+expected)


def test_real_boss_exposure_not_double_counted():
    from test_elemental_miniboss_model import ElementalMinibossModelTests
    def run(status):
        b=ElementalMinibossModelTests().model('embravyr')
        b._enemy_states['enemy'].vulnerable=True
        if status:b.apply_status('enemy','exposed')
        return attack(b)
    assert run(True)==run(False)


def test_damage_multiplier_pure_flags():
    assert incoming_damage_multiplier({'protect','shell','exposed','guarded'},physical=True)==Fraction(3,8)
    assert incoming_damage_multiplier({'protect','shell','exposed','guarded'},physical=False,absorbed=True)==1
    assert incoming_damage_multiplier({'exposed'},physical=False,legacy_exposed=True)==1


def test_guarded_unspent_on_actual_miss():
    from test_combat_live_critical_damage import ScriptedRNG
    b=BattleModel(CharacterAttributes(),rng=ScriptedRNG([0.01]),random_outcomes=True)
    b.apply_status('enemy','guarded')
    assert attack(b)==0 and 'guarded' in b.enemy.statuses
