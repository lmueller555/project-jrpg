import pytest
from battle_model import BattleModel
from character_attributes import CharacterAttributes
from combat_outcome_stats import OUTCOME_BASELINES,OUTCOME_CAPS
from combat_secondary_statuses import effective_secondary_stats,SECONDARY_PAIRS
from combat_damage import physical_damage
from test_combat_live_critical_damage import ScriptedRNG


@pytest.mark.parametrize('stat,choices',list(SECONDARY_PAIRS.items()))
def test_all_outcome_status_pairs_cancel_and_cap(stat,choices):
    positive,negative=choices;base=OUTCOME_BASELINES[stat]
    offset=100 if stat=='critical_damage_percent' else 0
    assert effective_secondary_stats(OUTCOME_BASELINES,{positive})[stat]==min(OUTCOME_CAPS[stat],offset+(base-offset)*1.5)
    assert effective_secondary_stats(OUTCOME_BASELINES,{negative})[stat]==offset+(base-offset)*.5
    assert effective_secondary_stats(OUTCOME_BASELINES,{positive,negative})[stat]==base
    high=dict(OUTCOME_BASELINES,**{stat:OUTCOME_CAPS[stat]})
    assert effective_secondary_stats(high,{positive})[stat]==OUTCOME_CAPS[stat]
    assert OUTCOME_BASELINES[stat]==base


def test_keen_edge_landed_critical_uses_bonus_not_total_multiplier():
    b=BattleModel(CharacterAttributes(),random_outcomes=True,rng=ScriptedRNG([.99,0]))
    b.apply_status('player','keen_edge')
    b.player.atb=1;b.update(0);assert b.choose_action('attack')
    a=b.current_action;b.update(a.impact_at)
    assert a.damage==physical_damage(b.player,b.enemy,critical=True,critical_percent=175)
    assert b.outcome_profile(b.player).stats['critical_damage_percent']==150


def test_shield_mastery_and_reinforced_actual_block():
    b=BattleModel(CharacterAttributes(),random_outcomes=True,rng=ScriptedRNG([.99,.99,.30]),
                  party_outcome_capabilities={'player':('shield',)})
    b.apply_status('player','shield_mastery');b.apply_status('player','reinforced')
    b.enemy.atb=1;b.update(0);a=b.current_action;b.update(a.impact_at)
    e=next(e for e in b.drain_events() if e['type']=='impact')
    assert e['defense_outcome']=='block' and e['defense_mitigation_percent']==45
    assert a.damage==physical_damage(b.enemy,b.player,mitigation_percent=45)


def test_deflection_parry_first_and_no_roll_for_ineligible_capability():
    b=BattleModel(CharacterAttributes(),random_outcomes=True,rng=ScriptedRNG([.99,.99,.04]),
                  party_outcome_capabilities={'player':('parry','shield')})
    b.apply_status('player','deflection')
    b.enemy.atb=1;b.update(0);a=b.current_action;b.update(a.impact_at)
    e=next(e for e in b.drain_events() if e['type']=='impact')
    assert e['defense_outcome']=='parry' and b.rng.random_calls==3
    c=BattleModel(CharacterAttributes(),random_outcomes=True,rng=ScriptedRNG([.99,.99]))
    c.apply_status('player','shield_mastery');c.apply_status('player','deflection')
    c.enemy.atb=1;c.update(0);c.update(c.current_action.impact_at)
    assert c.rng.random_calls==2


def test_riposte_ordinary_counter_and_counterstance_unaffected():
    b=BattleModel(CharacterAttributes(),random_outcomes=True,rng=ScriptedRNG([.99,.99,.06]),
                  party_outcome_capabilities={'player':('counterattack',)})
    b.apply_status('player','riposte')
    b.enemy.atb=1;b.update(0);b.update(b.current_action.impact_at)
    assert any(e['type']=='counterattack_queued' for e in b.drain_events())
    c=BattleModel(CharacterAttributes(),random_outcomes=True,rng=ScriptedRNG([.99,.99]))
    c.apply_status('player','counterstance');c.apply_status('player','hesitant')
    c.enemy.atb=1;c.update(0);c.update(c.current_action.impact_at)
    assert any(e['type']=='counterattack_queued' for e in c.drain_events())
    assert c.rng.random_calls==2
