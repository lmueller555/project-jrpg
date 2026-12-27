import random

import pytest

from battle_model import BattleModel
from character_attributes import CharacterAttributes
from character_abilities import CharacterAbilities
from combat_damage import calculate_damage, physical_damage
from combat_defense import equipment_capabilities, roll_defense
from combat_outcome_stats import OUTCOME_BASELINES
from inventory import Inventory
from test_combat_live_critical_damage import ScriptedRNG


def test_successful_parry_is_exclusive_and_skips_block_roll():
    rng = ScriptedRNG([0])
    result = roll_defense(rng, OUTCOME_BASELINES, parry_eligible=True, block_eligible=True)
    assert (result.kind, result.mitigation_percent) == ('parry', 50)
    assert rng.random_calls == 1


def test_unparried_hit_can_block_or_land_unmitigated():
    for roll, expected in ((.10, ('block', 30)), (.99, ('none', 0))):
        rng = ScriptedRNG([.99, roll])
        result = roll_defense(rng, OUTCOME_BASELINES, parry_eligible=True, block_eligible=True)
        assert (result.kind, result.mitigation_percent) == expected
        assert rng.random_calls == 2


def test_no_eligible_defense_no_random_calls_and_caps_respected():
    rng = ScriptedRNG([])
    assert roll_defense(rng, OUTCOME_BASELINES, parry_eligible=False,
                        block_eligible=False).kind == 'none'
    assert rng.random_calls == 0
    extreme = dict(OUTCOME_BASELINES, block_chance_percent=200, block_mitigation_percent=200,
                   parry_chance_percent=200, parry_mitigation_percent=200)
    rng = ScriptedRNG([.51, .74])
    result = roll_defense(rng, extreme, parry_eligible=True, block_eligible=True)
    assert (result.kind, result.mitigation_percent) == ('block', 65)
    assert rng.random_calls == 2
    rng = ScriptedRNG([.49])
    assert roll_defense(rng, extreme, parry_eligible=True, block_eligible=True).mitigation_percent == 50


def test_conditional_distribution_not_additive_or_shared_cap():
    rng = random.Random(722)
    counts = dict.fromkeys(('parry', 'block', 'none'), 0)
    for _ in range(40000):
        counts[roll_defense(rng, OUTCOME_BASELINES, parry_eligible=True, block_eligible=True).kind] += 1
    assert counts['parry'] / 40000 == pytest.approx(.03, abs=.004)
    assert counts['block'] / 40000 == pytest.approx(.2425, abs=.006)
    assert counts['none'] / 40000 == pytest.approx(.7275, abs=.008)


def test_damage_mitigation_precedes_damage_cap_and_keeps_guard_distinct():
    assert calculate_damage(100, 100, mitigation_percent=30) == 700
    assert calculate_damage(100, 100, mitigation_percent=65) == 350
    assert calculate_damage(100, 100, mitigation_percent=50, protected=True) == 250
    assert calculate_damage(255, 200, 3, mitigation_percent=50) == 6502
    with pytest.raises(ValueError):
        calculate_damage(100, 100, mitigation_percent=66)


@pytest.mark.parametrize('draws,kind,mitigation', [
    ([.99, .99, 0], 'parry', 50), ([.99, .99, .99, 0], 'block', 30),
    ([.99, .99, .99, .99], None, 0),
])
def test_actual_enemy_attack_resolves_defense_once(draws, kind, mitigation):
    rng = ScriptedRNG(draws)
    model = BattleModel(CharacterAttributes(), random_outcomes=True, rng=rng,
                        party_outcome_capabilities={'player': ('parry', 'shield')})
    model.enemy.atb = 1
    model.update(0)
    action = model.current_action
    assert action.actor == 'enemy' and action.kind == 'physical'
    expected = physical_damage(model.enemy, model.player, model.actions[action.action]['potency'],
                               mitigation_percent=mitigation)
    model.update(action.impact_at)
    event, = [e for e in model.drain_events() if e['type']=='impact']
    assert event['damage'] == expected
    assert event.get('defense_outcome') == kind
    assert rng.random_calls == len(draws)
    assert rng.ranges == [(95, 105)]


def test_real_owned_blade_has_parry_not_shield():
    inventory = Inventory.new_journey()
    owner = CharacterAbilities(inventory)
    assert owner.equipped_weapon_id() is None
    assert equipment_capabilities(owner.equipped_weapon_id()) == set()
    assert owner.acquire_weapon('caelan','caelan_gearblade')
    assert owner.equipped_weapon_id() == 'caelan_gearblade'
    assert equipment_capabilities(owner.equipped_weapon_id()) == {'parry'}
    assert owner.equip_weapon('caelan', None)
    assert owner.equipped_weapon_id() is None


def test_hybrid_parry_mitigates_physical_component_not_magick():
    from combat_outcome_profiles import OutcomeProfile
    from combat_damage import magical_damage
    from test_combat_live_avoidance import start_attack
    rng = ScriptedRNG([.99, .99, 0], 100)
    model = BattleModel(CharacterAttributes(), learned_abilities=['aether_edge'],
                        weapon_equipped=True, random_outcomes=True, rng=rng)
    profiles = {key: dict(records) for key, records in model.outcome_profiles.items()}
    profiles['enemies']['bat'] = OutcomeProfile(OUTCOME_BASELINES, frozenset({'parry'}))
    model.outcome_profiles = profiles
    expected = (physical_damage(model.player, model.enemy, 1, mitigation_percent=50)
                + magical_damage(model.player, model.enemy, .5))
    event = start_attack(model, 'aether_edge')
    assert event['defense_outcome'] == 'parry'
    assert event['damage'] == expected
    assert rng.random_calls == 3
