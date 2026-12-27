"""Exclusive landed-hit defensive outcomes and trusted equipment capabilities."""
from dataclasses import dataclass
import json
from pathlib import Path
from types import MappingProxyType

from combat_avoidance import roll_chance
from combat_outcome_stats import clamp_outcome_stat, outcome_chance_percent

ROOT = Path(__file__).resolve().parent
CATALOG_PATH = ROOT / 'assets/combat/equipment_outcome_capabilities.json'
_ITEM_PATH = ROOT / 'assets/items/catalog.json'
CAPABILITIES = frozenset(('shield', 'parry', 'counterattack'))


def load_equipment_capabilities(path=CATALOG_PATH, *, items=None):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    items = json.loads(_ITEM_PATH.read_text(encoding='utf-8'))['items'] if items is None else items
    if (not isinstance(data, dict) or set(data) != {'version', 'items'}
            or type(data['version']) is not int or data['version'] != 1
            or not isinstance(data['items'], dict)):
        raise ValueError('Invalid equipment outcome catalog')
    result = {}
    for key, values in data['items'].items():
        if (key not in items or not isinstance(values, list)
                or any(not isinstance(v, str) or v not in CAPABILITIES for v in values)
                or len(values) != len(set(values))):
            raise ValueError('Invalid equipment outcome capabilities')
        # Neither ordinary armor nor a barrier is an equipped shield.
        if 'shield' in values and items[key].get('equipment_slot') != 'shield':
            raise ValueError('Block capability requires shield equipment')
        result[key] = frozenset(values)
    return MappingProxyType(result)


EQUIPMENT_CAPABILITIES = load_equipment_capabilities()


def equipment_capabilities(item_id):
    """Only an actually equipped, validated item may be passed by its owner."""
    return EQUIPMENT_CAPABILITIES.get(item_id, frozenset())


@dataclass(frozen=True)
class DefensiveOutcome:
    kind: str = 'none'
    mitigation_percent: int | float = 0


def roll_defense(rng, stats, *, parry_eligible, block_eligible):
    """Parry first; a successful parry never rolls block."""
    if type(parry_eligible) is not bool or type(block_eligible) is not bool:
        raise TypeError('Defense eligibility must be boolean')
    parry = outcome_chance_percent('parry_chance_percent', stats['parry_chance_percent'],
                                    eligible=parry_eligible)
    if roll_chance(rng, parry):
        return DefensiveOutcome('parry', clamp_outcome_stat('parry_mitigation_percent',
                                                            stats['parry_mitigation_percent']))
    block = outcome_chance_percent('block_chance_percent', stats['block_chance_percent'],
                                    eligible=block_eligible)
    if roll_chance(rng, block):
        return DefensiveOutcome('block', clamp_outcome_stat('block_mitigation_percent',
                                                            stats['block_mitigation_percent']))
    return DefensiveOutcome()
