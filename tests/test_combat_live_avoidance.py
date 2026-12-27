import random

import pytest

from battle_model import BattleModel, load_actions
from character_attributes import CharacterAttributes
from combat_avoidance import AVOIDANCE_ELIGIBILITY, roll_avoidance
from combat_probabilities import expected_rating


class PredictableRNG:
    def __init__(self, draw):
        self.draw = draw
        self.rolls = self.variance = 0

    def random(self):
        self.rolls += 1
        return self.draw

    def randint(self, low, high):
        self.variance += 1
        assert (low, high) == (95, 105)
        return 100


def start_attack(model, ability='attack'):
    model.player.atb = 1
    model.update(0)
    assert model.waiting_for_player
    assert model.choose_action(ability)
    model.update(model.current_action.impact_at)
    return [e for e in model.drain_events() if e['type'] == 'impact'][-1]


@pytest.mark.parametrize('draw,outcome', [(0.01, 'miss'), (.07, 'dodge'), (.99, 'landed')])
def test_live_attempt_distinct_outcomes_and_single_draw(draw, outcome):
    rng = PredictableRNG(draw)
    model = BattleModel(CharacterAttributes(), rng=rng, random_outcomes=True)
    model.enemy.guarded = True
    model.enemy.barrier = 4
    hp = model.enemy.hp
    event = start_attack(model)
    assert event['outcome'] == outcome
    assert rng.rolls == (2 if outcome == "landed" else 1)
    if outcome != 'landed':
        assert event['damage'] == 0 and event['hit'] is False
        assert model.enemy.hp == hp and model.enemy.guarded
        assert model.enemy.barrier == 4 and rng.variance == 0
    else:
        assert event['hit'] is True and rng.variance == 1
        assert not model.enemy.guarded
    model.update(0)
    assert not [e for e in model.drain_events() if e['type'] == 'impact']


def test_magical_hit_not_dodge_eligible_and_scripted_action_metadata():
    rng = PredictableRNG(.07)
    model = BattleModel(CharacterAttributes(), ['aether_dart'], rng=rng,
                        random_outcomes=True)
    event = start_attack(model, 'aether_dart')
    assert event['outcome'] == 'landed'
    assert rng.rolls == 2 and rng.variance == 1
    actions = load_actions()
    assert set(AVOIDANCE_ELIGIBILITY) == {
        key for key, action in actions.items()
        if action['kind'] in ('physical', 'magical', 'spellblade')
    }
    assert AVOIDANCE_ELIGIBILITY['tusker_charge'] == (False, False)
    assert AVOIDANCE_ELIGIBILITY['vespermaw_confluence_roar'] == (False, False)


def test_categorical_distribution_and_guaranteed_no_rng_call():
    rng = random.Random(741)
    acc, eva = expected_rating('acc', 50), expected_rating('eva', 50)
    counts = dict.fromkeys(('miss', 'dodge', 'landed'), 0)
    for _ in range(30000):
        outcome = roll_avoidance(rng, acc, eva, 50, miss_eligible=True, dodge_eligible=True)
        counts[outcome] += 1
    assert counts['miss'] / 30000 == pytest.approx(.05, abs=.005)
    assert counts['dodge'] / 30000 == pytest.approx(.05, abs=.005)
    assert counts['landed'] / 30000 == pytest.approx(.9, abs=.01)
    guaranteed = PredictableRNG(0)
    assert roll_avoidance(guaranteed, 0, 999, 100,
                          miss_eligible=False, dodge_eligible=False) == 'landed'
    assert guaranteed.rolls == 0


def test_explicit_party_levels_used_and_invalid_level_rejected():
    model = BattleModel(CharacterAttributes(), random_outcomes=True,
                        party_levels={'player': 42})
    assert model.combat_level(model.player) == 42
    assert model.combat_level(model.enemy) == 1
    with pytest.raises(ValueError):
        BattleModel(CharacterAttributes(), random_outcomes=True, party_levels={'player': 101})
    group = BattleModel.from_bestiary_group(CharacterAttributes(),
              [{'enemy_id': 'cave_bat', 'level': 4}, {'enemy_id': 'cave_bat', 'level': 5}],
              random_outcomes=True, initial_atb=False)
    assert [group.combat_level(enemy) for enemy in group.enemies] == [4, 5]
