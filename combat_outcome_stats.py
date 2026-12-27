"""Data-driven secondary combat stat contract; not a live outcome roller.

Values use percentage units (25 means 25%, not 0.25). Variance describes
the symmetric half-width around 100%; other magnitudes describe the total
percentage unless named mitigation or reduction. Eligibility is a caller-
supplied gate: a non-eligible outcome always has a zero occurrence chance.
"""
import json
import math
from pathlib import Path
from types import MappingProxyType

CATALOG_PATH = Path(__file__).resolve().parent / 'assets/combat/outcome_stats.json'
STAT_IDS = (
    'damage_variance_percent', 'miss_chance_percent', 'dodge_chance_percent',
    'critical_chance_percent', 'critical_damage_percent',
    'block_chance_percent', 'block_mitigation_percent',
    'parry_chance_percent', 'parry_mitigation_percent',
    'counterattack_chance_percent', 'counterattack_damage_percent',
    'stagger_chance_percent', 'stagger_atb_reduction_percent',
    'critical_healing_chance_percent', 'critical_healing_percent',
    'status_resistance_chance_percent',
)
CHANCE_IDS = frozenset(key for key in STAT_IDS if key.endswith('_chance_percent'))
_TOTAL_MULTIPLIERS = frozenset(('critical_damage_percent', 'critical_healing_percent'))


def _valid_number(value):
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate outcome catalog field: ' + key)
        result[key] = value
    return result


def load_outcome_catalog(path=CATALOG_PATH):
    """Return a validated independent copy of the secondary-stat definitions."""
    data = json.loads(Path(path).read_text(encoding='utf-8'),
                      object_pairs_hook=_unique_object)
    if (not isinstance(data, dict)
            or set(data) != {'version', 'stats', 'combined_avoidance_cap_percent'}
            or type(data['version']) is not int or data['version'] != 1
            or not isinstance(data['stats'], dict)
            or set(data['stats']) != set(STAT_IDS)):
        raise ValueError('Invalid outcome stat catalog')
    for key, entry in data['stats'].items():
        if (not isinstance(entry, dict) or set(entry) != {'baseline', 'minimum', 'cap'}
                or not all(_valid_number(value) for value in entry.values())):
            raise ValueError('Invalid outcome stat definition: ' + key)
        expected_minimum = 100 if key in _TOTAL_MULTIPLIERS else 0
        maximum = 200 if key in _TOTAL_MULTIPLIERS else 100
        if (entry['minimum'] != expected_minimum
                or not expected_minimum <= entry['baseline'] <= entry['cap'] <= maximum):
            raise ValueError('Invalid outcome stat bounds: ' + key)
    combined = data['combined_avoidance_cap_percent']
    if not _valid_number(combined) or not 0 <= combined <= 50:
        raise ValueError('Invalid combined avoidance cap')
    for key in ('miss_chance_percent', 'dodge_chance_percent'):
        if data['stats'][key]['cap'] > combined:
            raise ValueError('Individual avoidance cap exceeds combined cap')
    return data


_CATALOG = load_outcome_catalog()
OUTCOME_BASELINES = MappingProxyType({
    key: data['baseline'] for key, data in _CATALOG['stats'].items()
})
OUTCOME_CAPS = MappingProxyType({
    key: data['cap'] for key, data in _CATALOG['stats'].items()
})
OUTCOME_MINIMUMS = MappingProxyType({
    key: data['minimum'] for key, data in _CATALOG['stats'].items()
})
COMBINED_AVOIDANCE_CAP_PERCENT = _CATALOG['combined_avoidance_cap_percent']


def clamp_outcome_stat(stat_id, value):
    """Clamp a finite final value after all sources and relative modifiers."""
    if stat_id not in OUTCOME_CAPS:
        raise ValueError('Unknown outcome stat: ' + str(stat_id))
    if not _valid_number(value):
        raise ValueError('Outcome stat must be a finite number')
    return min(OUTCOME_CAPS[stat_id], max(OUTCOME_MINIMUMS[stat_id], value))


def outcome_chance_percent(stat_id, value, *, eligible):
    """Effective bounded occurrence chance; never grant an ineligible outcome."""
    if stat_id not in CHANCE_IDS:
        raise ValueError('Outcome stat is not an occurrence chance: ' + str(stat_id))
    if type(eligible) is not bool:
        raise TypeError('Eligibility must be a boolean')
    bounded = clamp_outcome_stat(stat_id, value)
    return bounded if eligible else 0
