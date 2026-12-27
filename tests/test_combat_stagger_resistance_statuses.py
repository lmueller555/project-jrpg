import pytest
from battle_model import BattleModel
from character_attributes import CharacterAttributes
from combat_secondary_statuses import incoming_stagger_scale,effective_secondary_stats
from combat_outcome_stats import OUTCOME_BASELINES
from combat_stagger import roll_stagger
from test_combat_live_critical_damage import ScriptedRNG


def actual_stagger(statuses,draw):
    b=BattleModel(CharacterAttributes(),guest_id='mira',random_outcomes=True,
                  rng=ScriptedRNG([.99,.99,draw]))
    for status in statuses:b.apply_status('enemy',status)
    b.combatant('mira').atb=1;b.enemy.atb=.6;b.update(0)
    assert b.choose_action('impact_bolt')
    b.update(b.current_action.impact_at)
    return b


@pytest.mark.parametrize('statuses,draw,expected', [
    (['unsteady'],.04,.225),
    (['unshakable'],.02,.6),
    (['unshakable'],.01,.475),
    (['unsteady','unshakable'],.029,.35),
])
def test_real_stagger_chance_magnitude_and_cancelling(statuses,draw,expected):
    b=actual_stagger(statuses,draw)
    assert b.enemy.atb==pytest.approx(expected)


def test_stagger_final_cap_even_when_incoming_vulnerable():
    stats=dict(OUTCOME_BASELINES,stagger_chance_percent=15,stagger_atb_reduction_percent=75)
    scale=incoming_stagger_scale({'unsteady'})
    assert roll_stagger(ScriptedRNG([.149]),stats,'low',chance_scale=scale,magnitude_scale=scale)==75
    assert roll_stagger(ScriptedRNG([.151]),stats,'low',chance_scale=scale,magnitude_scale=scale) is None


@pytest.mark.parametrize('statuses,expected',[
    (['resilient'],False),(['susceptible'],True),(['resilient','susceptible'],True)])
def test_real_status_resistance_single_draw(statuses,expected):
    b=BattleModel(CharacterAttributes(),rng=ScriptedRNG([.94]))
    for status in statuses:b.apply_status('player',status)
    assert b.attempt_status_application('player','poison') is expected
    assert b.rng.random_calls==1


def test_resistance_cap_and_guarantee_purity_order():
    base=dict(OUTCOME_BASELINES,status_resistance_chance_percent=50)
    assert effective_secondary_stats(base,{'resilient'})['status_resistance_chance_percent']==50
    b=BattleModel(CharacterAttributes(),enemy_id='ridgeback_tusker',rng=ScriptedRNG([]))
    b.apply_status('enemy','susceptible');b.apply_status('enemy','purity')
    assert not b.attempt_status_application('enemy','frozen',guaranteed=True)
    assert 'purity' in b.enemy.statuses
    assert not b.attempt_status_application('enemy','poison',guaranteed=True)
    assert 'purity' not in b.enemy.statuses and b.rng.random_calls==0
