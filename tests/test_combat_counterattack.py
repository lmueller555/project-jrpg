import random

import pytest

from battle_model import BattleModel
from character_attributes import CharacterAttributes
from combat_damage import physical_damage
from combat_outcome_profiles import OutcomeProfile
from combat_outcome_stats import OUTCOME_BASELINES
from combat_reactions import counterattack_damage_percent
from test_combat_live_critical_damage import ScriptedRNG


def test_counter_chance_and_damage_caps_and_automatic_override():
    rng = ScriptedRNG([.19])
    stats = dict(OUTCOME_BASELINES, counterattack_chance_percent=100,
                 counterattack_damage_percent=200)
    assert counterattack_damage_percent(rng, stats, eligible=True) == 100
    assert rng.random_calls == 1
    rng = ScriptedRNG([])
    assert counterattack_damage_percent(rng, stats, eligible=False) is None
    assert counterattack_damage_percent(rng, stats, eligible=True, automatic=True) == 50
    assert rng.random_calls == 0
    rng = random.Random(917)
    hits = sum(counterattack_damage_percent(rng, OUTCOME_BASELINES, eligible=True)
               is not None for _ in range(20000))
    assert hits / 20000 == pytest.approx(.05, abs=.005)


def test_live_counter_is_a_separate_action_no_turn_or_atb_cost():
    rng = ScriptedRNG([.99, .99, 0, .99, .99])
    model = BattleModel(CharacterAttributes(), random_outcomes=True, rng=rng,
                        party_outcome_capabilities={'player': ('counterattack',)})
    model.apply_status('player', 'regen')
    model.player.atb = .45
    model.enemy.atb = 1
    player_mp = model.player.mp
    expected = physical_damage(model.player, model.enemy, .5)
    model.update(0)
    original = model.current_action
    model.update(original.impact_at)
    assert original.resolved and model.current_action is original
    model.update(original.duration-original.impact_at)
    reaction = model.current_action
    assert reaction.reaction and reaction.actor == 'player' and reaction.target == 'enemy'
    assert model.player.atb == .45 and model.player.mp == player_mp
    assert model.player.statuses.get('regen').remaining == 3
    enemy_hp = model.enemy.hp
    model.update(reaction.impact_at)
    event = [e for e in model.drain_events() if e.get('counterattack')][-1]
    assert event['damage'] == expected
    assert model.enemy.hp == enemy_hp-expected
    model.update(reaction.duration-reaction.impact_at)
    assert model.player.statuses.get('regen').remaining == 3
    assert model.player.atb == pytest.approx(.45)
    assert not model._counter_queue and rng.random_calls == 5


def test_counterstance_supercedes_random_and_reactions_never_recurse():
    rng = ScriptedRNG([.99, .99, .99, .99])
    model = BattleModel(CharacterAttributes(), random_outcomes=True, rng=rng,
                        party_outcome_capabilities={'player': ('counterattack',)})
    profiles = {key: dict(records) for key, records in model.outcome_profiles.items()}
    profiles['enemies']['bat'] = OutcomeProfile(OUTCOME_BASELINES, frozenset({'counterattack'}))
    model.outcome_profiles = profiles
    model.apply_status('enemy', 'counterstance')
    model.player.atb = 1
    model.update(0)
    assert model.choose_action('attack')
    action = model.current_action
    model.update(action.duration)
    reaction = model.current_action
    assert reaction.reaction and reaction.actor == 'enemy'
    model.update(reaction.duration)
    events = model.drain_events()
    assert sum(e['type']=='counterattack_queued' for e in events) == 1
    assert sum(e.get('counterattack', False) for e in events) == 1
    assert not model._counter_queue
    assert rng.random_calls == 4
    assert model._enemy_states['enemy'].turns == 0


def test_missed_attack_and_knockout_do_not_queue_counter():
    model = BattleModel(CharacterAttributes(), random_outcomes=True, rng=ScriptedRNG([0]),
                        party_outcome_capabilities={'player': ('counterattack',)})
    model.enemy.atb = 1
    model.update(0)
    model.update(model.current_action.impact_at)
    assert not model._counter_queue
    rng = ScriptedRNG([.99, .99])
    model = BattleModel(CharacterAttributes(), random_outcomes=True, rng=rng,
                        party_outcome_capabilities={'player': ('counterattack',)})
    model.player.hp = 1
    model.enemy.atb = 1
    model.update(0)
    model.update(model.current_action.duration)
    assert model.phase == 'defeat' and not model._counter_queue
    assert rng.random_calls == 2


def test_automatic_counterstance_without_random_mode():
    model = BattleModel(CharacterAttributes(), rng=ScriptedRNG([]))
    model.apply_status('player', 'counterstance')
    model.enemy.atb = 1
    model.update(0)
    model.update(model.current_action.duration)
    assert model.current_action.reaction
    assert model.current_action.counterattack_percent == 50
