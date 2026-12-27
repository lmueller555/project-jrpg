import math

import pytest

from combat_probabilities import critical_chance, expected_rating, hit_chances
from leveling import character_ids, raw_character_stats


@pytest.mark.parametrize('level', [1, 25, 50, 75, 100])
def test_fixed_roster_references_and_equally_matched_baseline(level):
    refs = {key: sum(raw_character_stats(member, level)[key]
                     for member in character_ids()) / 5
            for key in ('acc', 'eva', 'lck')}
    assert {key: expected_rating(key, level) for key in refs} == refs
    h = hit_chances(refs['acc'], refs['eva'], level)
    assert (h.miss, h.dodge, h.landed) == pytest.approx((5, 5, 90))
    for healing in (False, True):
        assert critical_chance(refs['lck'], level, healing=healing) == pytest.approx(5)


def test_level_100_references_are_raw_character_mean():
    assert expected_rating('acc', 100) == 216
    assert expected_rating('eva', 100) == 170
    assert expected_rating('lck', 100) == 192


@pytest.mark.parametrize('ratio,expected', [(0.5, 10), (1, 5), (1.5, 10/3), (2, 2.5)])
def test_accuracy_matchup(ratio, expected):
    level = 50
    h = hit_chances(expected_rating('acc', level) * ratio,
                    expected_rating('eva', level), level)
    assert (h.miss, h.dodge, h.landed) == pytest.approx((expected, expected, 100-2*expected))


def test_evasion_changes_only_dodge():
    level = 50
    acc = expected_rating('acc', level)
    eva = expected_rating('eva', level)
    low = hit_chances(acc, eva / 2, level)
    high = hit_chances(acc, eva * 2, level)
    assert (low.miss, low.dodge, low.landed) == pytest.approx((5, 2.5, 92.5))
    assert (high.miss, high.dodge, high.landed) == pytest.approx((5, 10, 85))


def test_ratings_and_caps_are_safe_across_levels():
    for level in range(1, 101):
        for accuracy in (0, 1, 10, 100, 999):
            for evasion in (0, 1, 10, 100, 999):
                h = hit_chances(accuracy, evasion, level)
                assert 0 <= h.miss <= 50 and 0 <= h.dodge <= 50
                assert h.miss + h.dodge <= 50
                assert 50 <= h.landed <= 100
                assert math.isclose(h.miss + h.dodge + h.landed, 100)
        for luck in (0, 1, 10, 100, 999):
            for healing in (False, True):
                assert 0 <= critical_chance(luck, level, healing=healing) <= 35


def test_zero_rating_and_extreme_avoidance_allocation():
    h = hit_chances(0, 0, 100)
    assert h.dodge == 0 and h.miss == 50 and h.landed == 50
    h = hit_chances(0, 999, 100)
    assert (h.miss, h.dodge, h.landed) == (25, 25, 50)
    h = hit_chances(expected_rating('acc', 100), expected_rating('eva', 100),
                    100, miss_base=45, dodge_base=30)
    assert (h.miss, h.dodge, h.landed) == pytest.approx((30, 20, 50))


def test_ability_eligibility_and_modifier_inputs():
    h = hit_chances(0, 999, 100, miss_eligible=False, dodge_eligible=False)
    assert (h.miss, h.dodge, h.landed) == (0, 0, 100)
    h = hit_chances(0, 999, 100, dodge_eligible=False)
    assert (h.miss, h.dodge, h.landed) == (50, 0, 50)
    # Baseline overrides are applied before the final cap, so a large base
    # and a small matchup multiplier can produce a legitimate lower number.
    h = hit_chances(999, 0, 100, miss_base=100)
    assert h.miss == pytest.approx(100 * expected_rating('acc', 100) / 999)
    assert critical_chance(0, 100) == 0
    assert critical_chance(999, 1, eligible=False) == 0
    assert critical_chance(expected_rating('lck', 100) * 2, 100, healing=True) == 10
    assert critical_chance(999, 1, base=1e308) == 35


@pytest.mark.parametrize('bad', [True, -1, 1000, float('nan'), float('inf'), '10'])
def test_invalid_ratings_rejected(bad):
    with pytest.raises(ValueError):
        hit_chances(bad, 10, 1)
    with pytest.raises(ValueError):
        hit_chances(10, bad, 1)
    with pytest.raises(ValueError):
        critical_chance(bad, 1)


@pytest.mark.parametrize('bad', [0, 101, True, 1.2])
def test_invalid_levels_rejected(bad):
    with pytest.raises(ValueError):
        expected_rating('acc', bad)
    with pytest.raises(ValueError):
        hit_chances(10, 10, bad)
    with pytest.raises(ValueError):
        critical_chance(10, bad)


def test_invalid_selector_and_baseline_rejected():
    with pytest.raises(ValueError):
        expected_rating('str', 1)
    with pytest.raises(TypeError):
        hit_chances(10, 10, 1, miss_eligible=1)
    with pytest.raises(TypeError):
        critical_chance(10, 1, healing=1)
    with pytest.raises(ValueError):
        hit_chances(10, 10, 1, dodge_base=float('nan'))
    with pytest.raises(ValueError):
        critical_chance(10, 1, base=-1)
