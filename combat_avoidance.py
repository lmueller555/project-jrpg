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
    draw = rng.random()
    if type(draw) not in (int, float) or not math.isfinite(draw) or not 0 <= draw < 1:
        raise ValueError('Battle RNG random() must return a value in [0, 1)')
    percent = draw * 100
    if percent < chances.miss:
        return 'miss'
    if percent < chances.miss + chances.dodge:
        return 'dodge'
    return 'landed'
