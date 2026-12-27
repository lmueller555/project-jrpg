"""Explicit attack eligibility and categorical Miss/Dodge resolution."""
import json
from pathlib import Path
import math
from types import MappingProxyType

from combat_probabilities import hit_chances

CATALOG_PATH = Path(__file__).resolve().parent / 'assets/combat/avoidance_eligibility.json'


def load_avoidance_eligibility(path=CATALOG_PATH):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    if (not isinstance(data, dict) or set(data) != {'version', 'actions'}
            or type(data['version']) is not int or data['version'] != 1
            or not isinstance(data['actions'], dict)):
        raise ValueError('Invalid avoidance eligibility catalog')
    result = {}
    for key, item in data['actions'].items():
        if (not isinstance(key, str) or not key or not isinstance(item, dict)
                or set(item) != {'miss', 'dodge'}
                or any(type(value) is not bool for value in item.values())):
            raise ValueError('Invalid avoidance eligibility record')
        result[key] = (item['miss'], item['dodge'])
    return MappingProxyType(result)


AVOIDANCE_ELIGIBILITY = load_avoidance_eligibility()


def roll_avoidance(rng, attacker_accuracy, defender_evasion, defender_level, *,
                   miss_eligible, dodge_eligible, miss_base=None, dodge_base=None):
    """Draw once from the battle-owned RNG for a genuine eligible hit attempt."""
    chances = hit_chances(attacker_accuracy, defender_evasion, defender_level,
                          miss_eligible=miss_eligible, dodge_eligible=dodge_eligible,
                          miss_base=miss_base, dodge_base=dodge_base)
    if not chances.miss and not chances.dodge:
        return 'landed'
    percent = draw_percent(rng)
    if percent < chances.miss:
        return 'miss'
    if percent < chances.miss + chances.dodge:
        return 'dodge'
    return 'landed'


def draw_percent(rng):
    """Validate a single uniform draw from the supplied battle RNG."""
    draw = rng.random()
    if type(draw) not in (int, float) or not math.isfinite(draw) or not 0 <= draw < 1:
        raise ValueError('Battle RNG random() must return a value in [0, 1)')
    return draw * 100


def roll_chance(rng, chance):
    """Use one draw for an eligible nontrivial chance; deterministic bounds skip it."""
    if type(chance) not in (int, float) or not math.isfinite(chance) or not 0 <= chance <= 100:
        raise ValueError('Chance must be a finite percentage')
    if chance == 0:return False
    if chance == 100:return True
    return draw_percent(rng) < chance


def load_critical_eligibility(path=CATALOG_PATH.with_name('critical_eligibility.json')):
    """Load explicit damaging-action crit eligibility independently of avoidance."""
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    if (not isinstance(data, dict) or set(data) != {'version', 'actions'}
            or type(data['version']) is not int or data['version'] != 1
            or not isinstance(data['actions'], dict)
            or any(not isinstance(key, str) or not key or type(value) is not bool
                   for key, value in data['actions'].items())):
        raise ValueError('Invalid critical eligibility catalog')
    return MappingProxyType(data['actions'])


CRITICAL_ELIGIBILITY = load_critical_eligibility()
