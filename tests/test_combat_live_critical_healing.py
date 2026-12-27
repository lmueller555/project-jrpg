import pytest

from battle_model import BattleModel
from character_attributes import CharacterAttributes
from combat_healing import direct_healing_amount
from mira_rig_rules import healing_amount
from test_combat_live_critical_damage import ScriptedRNG


@pytest.mark.parametrize('critical,total,nominal,missing,expected', [
    (False, 150, 41, 200, 41), (True, 150, 41, 200, 62),
    (True, 200, 41, 200, 82), (True, 150, 41, 3, 3),
    (True, 150, 41, 0, 0), (True, 150, 0, 200, 0),
])
def test_direct_heal_rounding_and_missing_hp_bound(critical, total, nominal, missing, expected):
    assert direct_healing_amount(nominal, missing, critical=critical,
                                 critical_percent=total) == expected


def test_invalid_heal_inputs():
    for bad in (True, -1, 1.2):
        with pytest.raises(ValueError):direct_healing_amount(bad, 100)
        with pytest.raises(ValueError):direct_healing_amount(10, bad)
    for bad in (99, 201, float('nan')):
        with pytest.raises(ValueError):direct_healing_amount(10, 100, critical_percent=bad)


@pytest.mark.parametrize('draw,missing,critical,calls', [(0, 100, True, 1), (.99, 100, False, 1),
                                                       (0, 1, True, 1), (0, 0, False, 0)])
def test_actual_mira_direct_heal_crit(draw, missing, critical, calls):
    rng = ScriptedRNG([draw])
    model = BattleModel(CharacterAttributes(), guest_id='mira', random_outcomes=True,
                        rng=rng, rig_allocation={'weapons':0, 'protection':3, 'support':3})
    model.player.hp = model.player.max_hp - missing
    mira = model.combatant('mira')
    mira.atb = 1
    model.update(0)
    assert model.ready_actor == 'mira'
    # Full targets may be selected by the existing skill; they must not
    # consume a critical-heal draw when no HP can be restored.
    if not missing:
        if model.choose_action('repair_pulse', target_id='player'):
            model.update(model.current_action.impact_at)
            event, = [e for e in model.drain_events() if e['type'] == 'skill_heal']
            assert event['critical'] is False and event['amount'] == 0
        assert rng.random_calls == 0
        return
    expected = direct_healing_amount(healing_amount(mira.value('spr'), model.player.max_hp),
                                     missing, critical=critical)
    assert model.choose_action('repair_pulse', target_id='player')
    model.update(model.current_action.impact_at)
    event, = [e for e in model.drain_events() if e['type'] == 'skill_heal']
    assert event['critical'] is critical and event['amount'] == expected
    assert model.player.hp == model.player.max_hp - missing + expected
    assert model.rig_healing['player'] == expected
    assert rng.random_calls == calls and not rng.ranges
