from pathlib import Path

import pytest

from battle_model import BattleModel
from character_attributes import CharacterAttributes
from combat_statuses import STATUS_DEFINITIONS, StatusBook


def test_registry_matches_exact_documented_status_names_and_polarities():
    text = (Path(__file__).resolve().parents[1] / 'docs/STATUS_EFFECTS.md').read_text()
    for heading, polarity, count in (
            ('## Harmful statuses (30)', 'harmful', 30),
            ('## Beneficial statuses (35)', 'beneficial', 35)):
        section = text.split(heading)[1].split('\n## ')[0]
        names = {row.split('|')[1].strip() for row in section.splitlines()
                 if row.startswith('| ') and not row.startswith(('| Status', '| ---'))}
        actual = {definition.name for definition in STATUS_DEFINITIONS.values()
                  if definition.polarity == polarity}
        assert len(actual) == count
        assert actual == names
    assert STATUS_DEFINITIONS['frozen'].duration == 20
    assert STATUS_DEFINITIONS['stun'].duration == 1
    assert STATUS_DEFINITIONS['sleep'].duration == 2


def test_refresh_nonstacking_and_application_turn_not_consumed():
    book = StatusBook()
    action = object()
    assert book.apply('poison', duration=3, creating_action=action).kind == 'applied'
    assert book.complete_turn(action) == ()
    assert book.get('poison').remaining == 3
    next_action = object()
    assert book.complete_turn(next_action) == ()
    assert book.complete_turn(next_action) == ()
    assert book.get('poison').remaining == 2
    assert book.apply('poison', duration=3, creating_action=next_action).kind == 'refreshed'
    assert len(book.active()) == 1 and book.get('poison').remaining == 3
    for _ in range(2):
        book.complete_turn(object())
    assert book.get('poison').remaining == 1
    expired, = book.complete_turn(object())
    assert (expired.kind, expired.status_id, expired.reason) == ('expired', 'poison', 'duration')
    assert not book.active()


def test_forfeit_turn_counts_and_charge_clock_is_separate():
    book = StatusBook()
    book.apply('stun')
    book.apply('frozen')
    book.apply('regen')
    assert [c.status_id for c in book.complete_turn(object())] == ['stun']
    assert book.get('regen').remaining == 2
    assert book.get('frozen').remaining == 20
    assert book.advance_charging(19.75) == ()
    assert book.get('frozen').remaining == pytest.approx(0.25)
    assert book.get('regen').remaining == 2
    change, = book.advance_charging(0.25)
    assert change.status_id == 'frozen' and change.kind == 'expired'
    assert 'frozen' not in book


def test_registry_order_and_parameters_are_independent():
    book = StatusBook()
    payload = {'element': 'fire', 'nested': [1]}
    book.apply('elemental_ward', parameters=payload)
    book.apply('poison')
    payload['nested'].append(2)
    record = book.get('elemental_ward')
    record.parameters['nested'].append(3)
    assert book.get('elemental_ward').parameters['nested'] == [1]
    assert [s.status_id for s in book.active()] == ['poison', 'elemental_ward']
    assert [c.status_id for c in book.clear(reason='ko')] == ['poison', 'elemental_ward']
    assert not book.active()


def test_invalid_inputs():
    book = StatusBook()
    with pytest.raises(ValueError):book.apply('typo')
    with pytest.raises(ValueError):book.apply('poison', duration=2.5)
    with pytest.raises(ValueError):book.apply('frozen', duration=float('nan'))
    with pytest.raises(ValueError):book.advance_charging(-1)
    with pytest.raises(ValueError):book.complete_turn(None)


def test_wait_atb_lifecycle_both_sides_charge_only_and_no_persistence():
    attributes = CharacterAttributes()
    original = attributes.to_dict()
    model = BattleModel(attributes)
    assert model.apply_status('player', 'frozen')
    assert model.apply_status('enemy', 'poison', duration=2, source_id='player')
    model.update(1.25)
    assert model.player.statuses.get('frozen').remaining == pytest.approx(18.75)
    assert model.enemy.statuses.get('poison').remaining == 2
    model.update(100)
    assert model.waiting_for_player
    remaining = model.player.statuses.get('frozen').remaining
    model.update(50)
    assert model.player.statuses.get('frozen').remaining == remaining
    assert model.choose_action('guard')
    model.update(model.current_action.duration / 2)
    assert model.player.statuses.get('frozen').remaining == remaining
    assert attributes.to_dict() == original
    model._result('fled')
    assert not model.player.statuses.active() and not model.enemy.statuses.active()
    assert not model.apply_status('player', 'regen')
    assert attributes.to_dict() == original


def test_self_applied_and_enemy_applied_turn_expiry_in_battle_owner():
    model = BattleModel(CharacterAttributes())
    model.update(100)
    assert model.choose_action('guard')
    action = model.current_action
    assert model.apply_status('player', 'regen', duration=1, source_id='player')
    assert model.apply_status('enemy', 'slow', duration=1)
    model.update(action.duration)
    assert model.player.statuses.get('regen').remaining == 1
    model.update(100)
    assert model.waiting_for_player
    assert model.enemy.statuses.get('slow') is None
    assert model.choose_action('guard')
    model.update(model.current_action.duration)
    assert model.player.statuses.get('regen') is None


def test_ko_clears_battle_statuses_without_affecting_other_actor():
    model = BattleModel(CharacterAttributes())
    model.apply_status('player', 'regen')
    model.apply_status('enemy', 'poison')
    model.player.hp = 0
    model.update(0)
    assert not model.player.statuses.active()
    assert model.ended
    assert not model.enemy.statuses.active()
