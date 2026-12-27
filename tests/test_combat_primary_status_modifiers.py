import pytest

from battle_model import BattleModel
from character_attributes import CharacterAttributes
from combat_damage import physical_damage
from combat_probabilities import hit_chances
from combat_status_modifiers import PRIMARY_MODIFIERS, effective_primary_rating
from combat_statuses import StatusBook


EXPECTED = {
    'weakened': ('str', -1), 'inspire': ('str', 1),
    'dulled_aether': ('mag', -1), 'attunement': ('mag', 1),
    'grace': ('spr', 1),
    'sundered': ('def', -1), 'bolster': ('def', 1),
    'unraveled': ('m_def', -1), 'aether_ward': ('m_def', 1),
    'blinded': ('acc', -1), 'precision': ('acc', 1),
    'hindered': ('eva', -1), 'nimble': ('eva', 1),
    'jinxed': ('lck', -1), 'fortune': ('lck', 1),
}


def test_exact_modifier_mapping():
    assert PRIMARY_MODIFIERS == EXPECTED


@pytest.mark.parametrize('status,stat,sign', [(key, *val) for key, val in EXPECTED.items()])
def test_each_modifier_half_up_and_cap(status, stat, sign):
    book = StatusBook()
    book.apply(status)
    assert effective_primary_rating(stat, 10, book) == (15 if sign == 1 else 5)
    assert effective_primary_rating(stat, 11, book) == (17 if sign == 1 else 6)
    assert effective_primary_rating(stat, 999, book) == (999 if sign == 1 else 500)
    assert effective_primary_rating(stat, 0, book) == 0
    assert effective_primary_rating('hp', 50000, book) == 50000
    book.remove(status)
    assert effective_primary_rating(stat, 11, book) == 11


@pytest.mark.parametrize('positive,negative,stat', [
    ('inspire', 'weakened', 'str'), ('bolster', 'sundered', 'def'),
    ('attunement', 'dulled_aether', 'mag'), ('aether_ward', 'unraveled', 'm_def'),
    ('precision', 'blinded', 'acc'), ('nimble', 'hindered', 'eva'),
    ('fortune', 'jinxed', 'lck'),
])
def test_opposing_effects_cancel_before_round_and_cap(positive, negative, stat):
    book = StatusBook()
    book.apply(positive)
    book.apply(negative)
    assert effective_primary_rating(stat, 999, book) == 999
    assert effective_primary_rating(stat, 11, book) == 11
    book.remove(positive)
    assert effective_primary_rating(stat, 11, book) == 6


def test_legacy_inspire_unchanged_and_not_double_counted():
    book = StatusBook()
    assert effective_primary_rating('str', 11, book, {'inspire'}) == 16
    book.apply('inspire')
    assert effective_primary_rating('str', 11, book, {'inspire'}) == 17
    book.apply('weakened')
    assert effective_primary_rating('str', 11, book, {'inspire'}) == 11
    book.remove('inspire')
    assert effective_primary_rating('str', 11, book, {'inspire'}) == 11
    book.remove('weakened')
    assert effective_primary_rating('str', 11, book, {'inspire'}) == 16


def test_actual_combatants_and_damage_calculator_use_effective_ratings_without_mutation():
    source = CharacterAttributes()
    original = source.to_dict()
    model = BattleModel(source)
    before = dict(model.player.attributes)
    enemy_before = dict(model.enemy.attributes)
    damage = physical_damage(model.player, model.enemy, variance_percent=100)
    assert model.apply_status('player', 'inspire')
    assert model.player.value('str') == 15
    assert physical_damage(model.player, model.enemy, variance_percent=100) > damage
    assert model.apply_status('enemy', 'sundered')
    assert model.enemy.value('def') == 3
    assert model.player.attributes == before
    assert model.enemy.attributes == enemy_before
    baseline = hit_chances(model.player.value('acc'), model.enemy.value('eva'), 1)
    assert model.apply_status('player', 'precision')
    revised = hit_chances(model.player.value('acc'), model.enemy.value('eva'), 1)
    assert revised.landed > baseline.landed
    model._result('fled')
    assert model.player.value('str') == before['str']
    assert model.enemy.value('def') == enemy_before['def']
    assert source.to_dict() == original
