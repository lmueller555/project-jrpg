"""Stagger eligibility, resistance and full-gauge reduction."""
import json
import math
from pathlib import Path
from types import MappingProxyType

from combat_avoidance import roll_chance
from combat_outcome_stats import clamp_outcome_stat

CATALOG_PATH = Path(__file__).resolve().parent / 'assets/combat/stagger_eligibility.json'


def load_stagger_catalog(path=CATALOG_PATH):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    if (not isinstance(data, dict)
            or set(data) != {'version', 'actions', 'resistance_chance_multipliers'}
            or type(data['version']) is not int or data['version'] != 1
            or not isinstance(data['actions'], list)
            or any(not isinstance(key, str) or not key for key in data['actions'])
            or len(set(data['actions'])) != len(data['actions'])):
        raise ValueError('Invalid stagger action catalog')
    factors = data['resistance_chance_multipliers']
    if (not isinstance(factors, dict) or set(factors) != {'low', 'normal', 'high'}
            or any(type(v) not in (int, float) or not math.isfinite(v) or v < 0
                   for v in factors.values())):
        raise ValueError('Invalid stagger resistance factors')
    return frozenset(data['actions']), MappingProxyType(factors)


STAGGER_ACTIONS, STAGGER_RESISTANCE = load_stagger_catalog()


def roll_stagger(rng, stats, resistance='normal', *, chance_scale=1, magnitude_scale=1):
    """Return capped full-gauge removal percent, or None on no trigger."""
    if resistance not in STAGGER_RESISTANCE:
        raise ValueError('Unknown stagger resistance')
    for scale in (chance_scale, magnitude_scale):
        if type(scale) not in (int, float) or not math.isfinite(scale) or scale < 0:
            raise ValueError('Invalid stagger modifier')
    chance = clamp_outcome_stat('stagger_chance_percent',
        stats['stagger_chance_percent'] * STAGGER_RESISTANCE[resistance] * chance_scale)
    magnitude = clamp_outcome_stat('stagger_atb_reduction_percent',
        stats['stagger_atb_reduction_percent'] * magnitude_scale)
    return magnitude if magnitude > 0 and roll_chance(rng, chance) else None


def reduce_atb(atb, percent):
    """Subtract a percentage of the full gauge, never of current charge."""
    if type(atb) not in (int, float) or not math.isfinite(atb) or not 0 <= atb <= 1:
        raise ValueError('Invalid current ATB')
    percent = clamp_outcome_stat('stagger_atb_reduction_percent', percent)
    return max(0.0, atb - percent / 100)
