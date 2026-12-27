import json

import pytest

from bestiary import build_enemy, fixed_enemy_definitions, load_bestiary
from character_abilities import CharacterAbilities
from combat_outcome_profiles import (
    CATALOG_PATH, get_outcome_profile, load_outcome_profiles,
)
from combat_outcome_stats import OUTCOME_BASELINES
from inventory import Inventory
from leveling import character_ids


def _data():
    return json.loads(CATALOG_PATH.read_text(encoding='utf-8'))


def _write(tmp_path, data):
    path = tmp_path / 'profiles.json'
    path.write_text(json.dumps(data), encoding='utf-8')
    return path


def test_every_canonical_profile_resolves_without_retuning_or_granting_abilities():
    profiles = load_outcome_profiles()
    assert set(profiles['characters']) == set(character_ids())
    assert set(profiles['characters']) == set(CharacterAbilities(Inventory()).characters)
    bestiary = load_bestiary()['enemies']
    assert set(profiles['enemies']) == set(bestiary)
    assert len(profiles['characters']) == 5
    assert len(profiles['enemies']) == 8
    assert set(fixed_enemy_definitions()) == {'bat'}
    for kind, records in profiles.items():
        for identifier, profile in records.items():
            assert profile == get_outcome_profile(kind, identifier, profiles=profiles)
            assert profile.stats == OUTCOME_BASELINES
            assert profile.passive_capabilities == frozenset()
            with pytest.raises(TypeError):
                profile.stats['block_chance_percent'] = 100
    for identifier, entry in bestiary.items():
        level = entry.get('level_range', {}).get('min')
        assert set(build_enemy(identifier, level)['combat']) == {
            'name', 'attributes', 'abilities', 'rewards',
        }


def test_valid_authored_override_is_local_to_one_actor(tmp_path):
    data = _data()
    data['enemies']['lithrusk'] = {
        'overrides': {'parry_chance_percent': 12.5, 'status_resistance_chance_percent': 20},
        'passive_capabilities': ['parry'],
    }
    profiles = load_outcome_profiles(_write(tmp_path, data))
    lithrusk = profiles['enemies']['lithrusk']
    assert lithrusk.stats['parry_chance_percent'] == 12.5
    assert lithrusk.stats['status_resistance_chance_percent'] == 20
    assert lithrusk.stats['critical_chance_percent'] == 5
    assert lithrusk.passive_capabilities == {'parry'}
    assert profiles['characters']['caelan'].stats == OUTCOME_BASELINES
    assert profiles['enemies']['bat'].passive_capabilities == set()
    assert get_outcome_profile('enemies', 'lithrusk').stats == OUTCOME_BASELINES


@pytest.mark.parametrize('override', [
    {'not_a_stat': 5}, {'block_chance_percent': 76},
    {'parry_chance_percent': True}, {'critical_damage_percent': 99},
    {'counterattack_damage_percent': float('nan')},
    {'miss_chance_percent': -1},
])
def test_invalid_override(tmp_path, override):
    data = _data()
    data['characters']['caelan']['overrides'] = override
    with pytest.raises(ValueError):
        load_outcome_profiles(_write(tmp_path, data))


@pytest.mark.parametrize('capabilities', [['shield'], ['stagger'], ['block'],
    ['parry', 'parry'], [True], 'parry'])
def test_profile_cannot_grant_unregistered_or_equipment_only_capabilities(tmp_path, capabilities):
    data = _data()
    data['characters']['caelan']['passive_capabilities'] = capabilities
    with pytest.raises(ValueError):
        load_outcome_profiles(_write(tmp_path, data))


@pytest.mark.parametrize('kind,identifier', [('characters', 'mira'), ('enemies', 'bat')])
def test_missing_and_unknown_roster_ids_are_rejected(tmp_path, kind, identifier):
    data = _data()
    del data[kind][identifier]
    with pytest.raises(ValueError):
        load_outcome_profiles(_write(tmp_path, data))
    data[kind]['typo'] = {'overrides': {}, 'passive_capabilities': []}
    with pytest.raises(ValueError):
        load_outcome_profiles(_write(tmp_path, data))


def test_unknown_lookup_rejected():
    with pytest.raises(ValueError):
        get_outcome_profile('enemies', 'caelan')
    with pytest.raises(ValueError):
        get_outcome_profile('invalid', 'caelan')
