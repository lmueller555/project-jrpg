import random
import pytest

from battle_model import BattleAction, BattleModel, load_actions
from character_attributes import CharacterAttributes
from combat_outcome_profiles import OutcomeProfile
from combat_outcome_stats import OUTCOME_BASELINES
from combat_stagger import STAGGER_ACTIONS, STAGGER_RESISTANCE, reduce_atb, roll_stagger
from test_combat_live_critical_damage import ScriptedRNG


@pytest.mark.parametrize('charge,magnitude,expected', [
    (.6,25,.35), (.6,75,0), (1,75,.25), (.1,25,0), (1,100,.25),
])
def test_stagger_is_full_gauge_reduction_and_capped(charge,magnitude,expected):
    assert reduce_atb(charge,magnitude) == pytest.approx(expected)


def test_expected_resistance_and_caps():
    assert set(STAGGER_ACTIONS) <= set(load_actions())
    assert STAGGER_RESISTANCE == {'low':1.5,'normal':1,'high':.5}
    assert roll_stagger(ScriptedRNG([.029]), OUTCOME_BASELINES) == 25
    assert roll_stagger(ScriptedRNG([.031]), OUTCOME_BASELINES) is None
    assert roll_stagger(ScriptedRNG([.04]), OUTCOME_BASELINES, 'low') == 25
    assert roll_stagger(ScriptedRNG([.02]), OUTCOME_BASELINES, 'high') is None
    stats = dict(OUTCOME_BASELINES, stagger_chance_percent=100, stagger_atb_reduction_percent=100)
    assert roll_stagger(ScriptedRNG([.149]), stats, 'low') == 75
    assert roll_stagger(ScriptedRNG([.151]), stats, 'low') is None


def test_ordinary_hit_is_not_stagger_eligible():
    model = BattleModel(CharacterAttributes(), random_outcomes=True,
                        rng=ScriptedRNG([.99,.99]))
    model.player.atb=1
    model.enemy.atb=.6
    model.update(0)
    assert model.choose_action('attack')
    model.update(model.current_action.impact_at)
    assert model.enemy.atb == pytest.approx(.6)
    assert not model.enemy.staggered_since_turn


def _impact_model(draws, atb=.6):
    model = BattleModel(CharacterAttributes(), guest_id='mira', random_outcomes=True,
                        rng=ScriptedRNG(draws))
    model.combatant('mira').atb=1
    model.enemy.atb=atb
    model.update(0)
    assert model.ready_actor=='mira'
    assert model.choose_action('impact_bolt')
    return model


def test_real_impact_bolt_stagger_and_refractory_until_target_turn():
    model = _impact_model([.99,.99,0])
    action = model.current_action
    model.update(action.impact_at)
    assert model.enemy.atb == pytest.approx(.35)
    assert model.enemy.staggered_since_turn
    event, = [e for e in model.drain_events() if e['type']=='stagger']
    assert event['percent']==25 and event['removed_percent']==pytest.approx(25)
    model.enemy.atb=.8
    model.rng=ScriptedRNG([])
    actor=model.combatant('mira')
    next_action=BattleAction('mira','impact_bolt','enemy','Impact','physical','attack',1,.5)
    model._try_stagger(next_action,actor,model.enemy,5)
    assert model.enemy.atb == .8 and model.rng.random_calls==0
    # A completed recipient turn releases the refractory guard; not an ally turn.
    model._complete_status_turn(BattleAction('enemy','bite','player','Bite','physical','attack',1,.5))
    assert not model.enemy.staggered_since_turn
    model.rng=ScriptedRNG([0])
    model._try_stagger(next_action,actor,model.enemy,5)
    assert model.enemy.atb==pytest.approx(.55)
    assert model.rng.random_calls==1
    # Even when another turn clears the refractory flag, this original action
    # cannot roll twice at the same target.
    model.enemy.staggered_since_turn=False
    model._try_stagger(next_action,actor,model.enemy,5)
    assert model.rng.random_calls==1


def test_stagger_does_not_trigger_on_miss_or_barrier_only_or_empty_charge():
    for draws,atb,shield in [([0],.7,0),([.99,.99],.7,100),([.99,.99],0,0)]:
        model=_impact_model(draws,atb)
        model.enemy.barrier=shield
        model.update(model.current_action.impact_at)
        assert not model.enemy.staggered_since_turn
        assert model.enemy.atb==pytest.approx(atb)
        assert not any(e['type']=='stagger' for e in model.drain_events())


def test_authored_override_magnitude_hits_floor_at_maximum():
    model=_impact_model([.99,.99,0],.6)
    profiles={key:dict(records) for key,records in model.outcome_profiles.items()}
    profiles['characters']['mira']=OutcomeProfile(
        dict(OUTCOME_BASELINES,stagger_atb_reduction_percent=75),frozenset())
    model.outcome_profiles=profiles
    model.update(model.current_action.impact_at)
    assert model.enemy.atb==0
    event, = [e for e in model.drain_events() if e['type']=='stagger']
    assert event['percent']==75 and event['removed_percent']==pytest.approx(60)
