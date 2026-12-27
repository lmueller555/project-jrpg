import json
import pytest

from combat_outcome_stats import (
    CATALOG_PATH, CHANCE_IDS, COMBINED_AVOIDANCE_CAP_PERCENT, OUTCOME_BASELINES,
    OUTCOME_CAPS, OUTCOME_MINIMUMS, STAT_IDS, clamp_outcome_stat,
    load_outcome_catalog, outcome_chance_percent,
)

EXPECTED = {
    'damage_variance_percent': (5, 10),
    'miss_chance_percent': (5, 50),
    'dodge_chance_percent': (5, 50),
    'critical_chance_percent': (5, 35),
    'critical_damage_percent': (150, 200),
    'block_chance_percent': (25, 75),
    'block_mitigation_percent': (30, 65),
    'parry_chance_percent': (3, 50),
    'parry_mitigation_percent': (50, 50),
    'counterattack_chance_percent': (5, 20),
    'counterattack_damage_percent': (50, 100),
    'stagger_chance_percent': (3, 15),
    'stagger_atb_reduction_percent': (25, 75),
    'critical_healing_chance_percent': (5, 35),
    'critical_healing_percent': (150, 200),
    'status_resistance_chance_percent': (5, 50),
}


def test_approved_contract():
    assert set(STAT_IDS) == set(EXPECTED)
    assert len(STAT_IDS) == 16
    assert {k: (OUTCOME_BASELINES[k], OUTCOME_CAPS[k]) for k in STAT_IDS} == EXPECTED
    assert COMBINED_AVOIDANCE_CAP_PERCENT == 50
    with pytest.raises(TypeError):
        OUTCOME_BASELINES['block_chance_percent'] = 99


@pytest.mark.parametrize('key', STAT_IDS)
def test_final_clamping_and_baseline(key):
    baseline, cap = EXPECTED[key]
    assert clamp_outcome_stat(key, baseline) == baseline
    assert clamp_outcome_stat(key, 10000) == cap
    expected_min = 100 if key in ('critical_damage_percent', 'critical_healing_percent') else 0
    assert OUTCOME_MINIMUMS[key] == expected_min
    assert clamp_outcome_stat(key, -100) == expected_min


@pytest.mark.parametrize('key', sorted(CHANCE_IDS))
def test_eligibility_and_fractional_values(key):
    assert outcome_chance_percent(key, 1000, eligible=False) == 0
    assert outcome_chance_percent(key, 1000, eligible=True) == EXPECTED[key][1]
    assert outcome_chance_percent(key, 2.5, eligible=True) == 2.5


@pytest.mark.parametrize('bad', [True, '5', float('inf'), float('nan'), None])
def test_invalid_final_values(bad):
    with pytest.raises(ValueError):
        clamp_outcome_stat('block_chance_percent', bad)


def test_reject_unknown_and_nonchance():
    with pytest.raises(ValueError):
        clamp_outcome_stat('unregistered', 5)
    with pytest.raises(ValueError):
        outcome_chance_percent('block_mitigation_percent', 5, eligible=True)
    with pytest.raises(TypeError):
        outcome_chance_percent('block_chance_percent', 5, eligible=1)


@pytest.mark.parametrize('change', ['unknown', 'missing', 'boolean', 'inverted', 'nonfinite', 'combined'])
def test_invalid_catalog(tmp_path, change):
    data = load_outcome_catalog()
    if change == 'unknown':
        data['stats']['extra'] = {'baseline': 1, 'minimum': 0, 'cap': 5}
    elif change == 'missing':
        del data['stats']['parry_chance_percent']
    elif change == 'boolean':
        data['stats']['parry_chance_percent']['baseline'] = True
    elif change == 'inverted':
        data['stats']['block_chance_percent']['baseline'] = 99
    elif change == 'nonfinite':
        data['stats']['block_chance_percent']['cap'] = float('inf')
    elif change == 'combined':
        data['combined_avoidance_cap_percent'] = 100
    path = tmp_path / 'outcome.json'
    path.write_text(json.dumps(data), encoding='utf-8')
    with pytest.raises(ValueError):
        load_outcome_catalog(path)


def test_catalog_fresh_and_duplicate_rejected(tmp_path):
    catalog = load_outcome_catalog()
    catalog['stats']['block_chance_percent']['baseline'] = 0
    assert load_outcome_catalog()['stats']['block_chance_percent']['baseline'] == 25
    path = tmp_path / 'duplicate.json'
    original = CATALOG_PATH.read_text(encoding='utf-8')
    path.write_text(original.replace('"version": 1', '"version": 1, "version": 1'), encoding='utf-8')
    with pytest.raises(ValueError, match='Duplicate'):
        load_outcome_catalog(path)
