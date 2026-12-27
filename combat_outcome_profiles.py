"""Secondary-stat authoring profiles keyed to canonical character/enemy IDs.

Keep authoring data separate from the fixed enemy combat record, character
growth and save schemas. Loading a profile neither unlocks abilities nor
activates combat rolls. Shield eligibility requires actual shield equipment;
stagger eligibility belongs to the attacking ability, not this profile.
"""
from dataclasses import dataclass
from pathlib import Path
import json
from types import MappingProxyType
from typing import Mapping

from combat_outcome_stats import (
    OUTCOME_BASELINES, OUTCOME_CAPS, clamp_outcome_stat,
    _unique_object, _valid_number,
)
from leveling import character_ids
from combat_statuses import STATUS_DEFINITIONS

ROOT = Path(__file__).resolve().parent
CATALOG_PATH = ROOT / 'assets/combat/outcome_profiles.json'
_BESTIARY_PATH = ROOT / 'assets/combat/bestiary.json'
PASSIVE_CAPABILITIES = frozenset(('parry', 'counterattack'))


def _read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'),
                      object_pairs_hook=_unique_object)


def _enemy_ids():
    return tuple(_read_json(_BESTIARY_PATH)['enemies'])


def _decode_profile(record):
    if (not isinstance(record, dict)
            or set(record) not in ({'overrides', 'passive_capabilities'},
                                   {'overrides', 'passive_capabilities', 'status_immunities'})
            or not isinstance(record['overrides'], dict)
            or not isinstance(record['passive_capabilities'], list)):
        raise ValueError('Invalid outcome profile')
    overrides = record['overrides']
    if any(key not in OUTCOME_CAPS or not _valid_number(value)
           or clamp_outcome_stat(key, value) != value
           for key, value in overrides.items()):
        raise ValueError('Unknown or out-of-bounds outcome profile override')
    capabilities = record['passive_capabilities']
    if (any(not isinstance(value, str) or value not in PASSIVE_CAPABILITIES
            for value in capabilities)
            or len(set(capabilities)) != len(capabilities)):
        raise ValueError('Invalid passive capability')
    immunities = record.get('status_immunities', [])
    if (not isinstance(immunities, list)
            or any(not isinstance(value, str) or value not in STATUS_DEFINITIONS
                   or STATUS_DEFINITIONS[value].polarity != 'harmful' for value in immunities)
            or len(set(immunities)) != len(immunities)):
        raise ValueError('Invalid status immunity')
    return OutcomeProfile(MappingProxyType({**OUTCOME_BASELINES, **overrides}),
                          frozenset(capabilities), frozenset(immunities))


@dataclass(frozen=True)
class OutcomeProfile:
    """Resolved baseline percentages before equipment and status modifiers."""
    stats: Mapping[str, int | float]
    passive_capabilities: frozenset[str]
    status_immunities: frozenset[str] = frozenset()


def load_outcome_profiles(path=CATALOG_PATH, *, known_character_ids=None,
                          known_enemy_ids=None):
    """Validate every profile and exactly match both canonical rosters.

    Optional ID arguments support tests and future transactional catalog
    validation. They do not initialize a battle or touch player saves.
    """
    data = _read_json(path)
    if (not isinstance(data, dict) or set(data) != {'version', 'characters', 'enemies'}
            or type(data['version']) is not int or data['version'] != 1):
        raise ValueError('Invalid outcome profile catalog')
    expected = {
        'characters': set(character_ids() if known_character_ids is None else known_character_ids),
        'enemies': set(_enemy_ids() if known_enemy_ids is None else known_enemy_ids),
    }
    profiles = {}
    for kind, ids in expected.items():
        records = data[kind]
        if not isinstance(records, dict) or set(records) != ids:
            raise ValueError('Outcome profiles must cover canonical ' + kind)
        profiles[kind] = MappingProxyType({
            key: _decode_profile(record) for key, record in records.items()
        })
    return MappingProxyType(profiles)


def get_outcome_profile(kind, identifier, *, profiles=None):
    """Resolve only known IDs. No fallback to an unrelated actor or capability."""
    if kind not in ('characters', 'enemies'):
        raise ValueError('Unknown outcome profile kind')
    profiles = load_outcome_profiles() if profiles is None else profiles
    if not isinstance(identifier, str) or identifier not in profiles[kind]:
        raise ValueError('Unknown outcome profile ID')
    return profiles[kind][identifier]
