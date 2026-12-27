import random

import pytest

from battle_model import BattleModel, load_actions
from character_attributes import CharacterAttributes
from combat_avoidance import CRITICAL_ELIGIBILITY, roll_chance
from combat_damage import calculate_damage, roll_variance, physical_damage, magical_damage
from test_combat_live_avoidance import start_attack


class ScriptedRNG:
    def __init__(self, draws, variance=100):
        self.draws = iter(draws)
        self.random_calls = 0
        self.ranges = []
        self.variance = variance

    def random(self):
        self.random_calls += 1
        return next(self.draws)

    def randint(self, low, high):
        self.ranges.append((low, high))
        return self.variance


@pytest.mark.parametrize('total,expected', [(150, 1500), (175, 1750), (200, 2000)])
def test_critical_total_multiplier_before_floor_and_cap(total, expected):
    assert calculate_damage(100, 100, critical=True, critical_percent=total) == expected
    assert calculate_damage(100, 100, critical=True, critical_percent=total,
                            variance_percent=90) == expected * 90 // 100
    assert calculate_damage(999, 0, critical=True, critical_percent=200,
                            variance_percent=110) == 9999


def test_variance_spread_supports_explicit_cap_and_retains_default():
    rng = ScriptedRNG([], 100)
    assert roll_variance(rng) == 100
    assert roll_variance(rng, 10) == 100
    assert roll_variance(rng, 0) == 100
    assert rng.ranges == [(95, 105), (90, 110), (100, 100)]
    for bad in (11, -1, True, 1.2):
        with pytest.raises(ValueError):roll_variance(rng, bad)
    for v in (89, 111):
        with pytest.raises(ValueError):calculate_damage(100, 100, variance_percent=v)
    for v in (99, 201, float('nan')):
        with pytest.raises(ValueError):calculate_damage(100, 100, critical=True, critical_percent=v)


def test_live_critical_and_noncritical_use_one_roll_plus_avoidance():
    for draw, critical in ((0, True), (.99, False)):
        rng = ScriptedRNG([.99, draw], 100)
        model = BattleModel(CharacterAttributes(), random_outcomes=True, rng=rng)
        expected = physical_damage(model.player, model.enemy, critical=critical)
        event = start_attack(model)
        assert event['damage'] == expected
        assert event['critical'] is critical
        assert event['variance_percent'] == 100
        assert rng.random_calls == 2 and rng.ranges == [(95, 105)]


def test_missed_attack_cannot_crit_or_roll_variance():
    rng = ScriptedRNG([0])
    model = BattleModel(CharacterAttributes(), random_outcomes=True, rng=rng)
    event = start_attack(model)
    assert not event['hit'] and event['damage'] == 0
    assert rng.random_calls == 1 and not rng.ranges


def test_hybrid_uses_one_crit_and_one_variance_for_both_components():
    rng = ScriptedRNG([.99, 0], 105)
    model = BattleModel(CharacterAttributes(), learned_abilities=['aether_edge'],
                        weapon_equipped=True, random_outcomes=True, rng=rng)
    expected = (physical_damage(model.player, model.enemy, 1, critical=True, variance_percent=105)
                + magical_damage(model.player, model.enemy, .5, critical=True, variance_percent=105))
    event = start_attack(model, 'aether_edge')
    assert event['damage'] == expected and event['critical']
    assert rng.random_calls == 2 and rng.ranges == [(95, 105)]


def test_critical_eligibility_and_chance_extremes():
    actions = load_actions()
    assert set(CRITICAL_ELIGIBILITY) == {k for k,v in actions.items()
                                      if v['kind'] in ('physical', 'magical', 'spellblade')}
    assert not CRITICAL_ELIGIBILITY['tusker_charge']
    assert CRITICAL_ELIGIBILITY['attack']
    rng = ScriptedRNG([])
    assert not roll_chance(rng, 0)
    assert roll_chance(rng, 100)
    assert 4 < 100 * sum(roll_chance(random.Random(seed), 5) for seed in range(10000)) / 10000 < 6
