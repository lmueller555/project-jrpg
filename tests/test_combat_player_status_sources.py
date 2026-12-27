"""Explicit live ability source rules, exact eligibility and old skills."""
import json
from types import SimpleNamespace
import pytest
from battle_model import BattleModel,load_actions
from character_attributes import CharacterAttributes
from combat_status_sources import load_status_sources,CATALOG_PATH
from test_combat_live_critical_damage import ScriptedRNG
from test_lucan_support_model import LucanSupportModelTests
from world_encounters import CombatEncounters


def flame(draws,*,enabled=True,**kw):
    return BattleModel(CharacterAttributes(),weapon_equipped=True,active_gem='fire',
        learned_abilities=['flame_edge'],random_outcomes=True,
        status_sources_enabled=enabled,rng=ScriptedRNG(draws),**kw)


def attack(b,action='flame_edge'):
    b.player.atb=1;b.update(0);assert b.choose_action(action)
    a=b.current_action;b.update(a.impact_at);return a


def test_live_player_damage_source_success_resistance_purity_and_miss():
    b=flame([.99,.99,.1]);a=attack(b)
    assert 'burn' in b.enemy.statuses and b.enemy.statuses.get('burn').source_id=='player'
    assert b.rng.random_calls==3
    b._apply_authored_statuses(a,b.player,b.enemy,'hp_damage',a.hp_damage_total)
    assert b.rng.random_calls==3
    c=flame([.99,.99,.29]);attack(c)
    assert 'burn' not in c.enemy.statuses # 30% × 95%=28.5%
    assert any(e['type']=='status_resisted' for e in c.drain_events())
    d=flame([.99,.99,.1]);d.apply_status('enemy','purity');attack(d)
    assert 'burn' not in d.enemy.statuses and 'purity' not in d.enemy.statuses
    e=flame([.01]);attack(e)
    assert 'burn' not in e.enemy.statuses and e.rng.random_calls==1


def test_barrier_absorb_and_deterministic_fixture_no_extra_rolls():
    b=flame([.99,.99]);b.enemy.barrier=1000;attack(b)
    assert 'burn' not in b.enemy.statuses and b.rng.random_calls==2
    c=flame([.99,.99],enabled=False);attack(c)
    assert 'burn' not in c.enemy.statuses


def test_mira_repair_pulse_source_after_actual_healing():
    b=BattleModel(CharacterAttributes(),guest_id='mira',rig_allocation={'weapons':0,'protection':3,'support':3},
        random_outcomes=True,status_sources_enabled=True,rng=ScriptedRNG([.99,.1]))
    b.player.hp=10
    b.combatant('mira').atb=1;b.update(0)
    assert b.choose_action('repair_pulse',target_id='player')
    b.update(b.current_action.impact_at)
    assert 'regen' in b.player.statuses and b.player.hp>10


def test_lucan_skills_share_owner_and_purity_prevents_provoke():
    fixture=LucanSupportModelTests();b=fixture.model()
    fixture.cast(b,'inspire')
    assert b.player.statuses.get('inspire').remaining==b.player.buffs['inspire']==5
    fixture.cast(b,'guard','player')
    assert b.player.statuses.get('inspire').remaining==b.player.buffs['inspire']==4
    b.apply_status('enemy','purity')
    fixture.cast(b,'provoke')
    assert 'provoked' not in b.enemy.statuses and 'purity' not in b.enemy.statuses
    assert not b.enemy_provocations


def test_catalog_rejects_bad_triggers_and_duplicates(tmp_path):
    data=json.loads(CATALOG_PATH.read_text())
    data['sources'].append(dict(data['sources'][0]))
    p=tmp_path/'sources.json';p.write_text(json.dumps(data))
    with pytest.raises(ValueError):load_status_sources(load_actions(),p)
    data['sources'].pop();data['sources'][0]['trigger']='hp_heal'
    p.write_text(json.dumps(data))
    with pytest.raises(ValueError):load_status_sources(load_actions(),p)


def test_live_encounter_option_enabled():
    from types import SimpleNamespace
    party=SimpleNamespace(active_ids=('caelan',),battle_members=lambda:[])
    g=SimpleNamespace(party=party,character_abilities=SimpleNamespace(known_abilities=lambda key:()))
    # Read the actual world factory's options without modifying journey data.
    options=CombatEncounters.__new__(CombatEncounters)
    options.game=g
    assert options._party_options()['status_sources_enabled'] is True


def test_ice_edge_freezes_and_boss_immunity_preserves_purity():
    b=BattleModel(CharacterAttributes(),weapon_equipped=True,active_gem='ice',
        learned_abilities=['ice_edge'],random_outcomes=True,status_sources_enabled=True,
        rng=ScriptedRNG([.99,.99,.1]))
    attack(b,'ice_edge')
    assert b.enemy.statuses.get('frozen').remaining==20
    c=BattleModel(CharacterAttributes(),enemy_id='ridgeback_tusker',weapon_equipped=True,
        active_gem='ice',learned_abilities=['ice_edge'],random_outcomes=True,
        status_sources_enabled=True,rng=ScriptedRNG([.99,.99]))
    c.apply_status('enemy','purity')
    attack(c,'ice_edge')
    assert 'frozen' not in c.enemy.statuses and 'purity' in c.enemy.statuses


def test_story_tutorial_elemental_sources_never_roll_or_apply():
    from test_elemental_miniboss_model import ElementalMinibossModelTests
    b=ElementalMinibossModelTests().model('nivareth',rng=ScriptedRNG([]),
        random_outcomes=True,status_sources_enabled=True,active_gem='fire')
    attack(b,'flame_edge')
    assert 'burn' not in b.enemy.statuses and b.rng.random_calls==0


def test_hybrid_immune_element_does_not_apply_its_status_from_physical_damage():
    b=flame([.99,.99])
    b._elemental_response=lambda target,element:(0,False)
    a=attack(b)
    assert a.hp_damage_total>0 and 'burn' not in b.enemy.statuses
    assert b.rng.random_calls==2


def test_mira_arc_discharge_stun_source():
    b=BattleModel(CharacterAttributes(),guest_id='mira',rig_allocation={'weapons':3,'protection':0,'support':3},
        random_outcomes=True,status_sources_enabled=True,rng=ScriptedRNG([.99,.99,.1]))
    b.combatant('mira').atb=1;b.update(0);assert b.choose_action('arc_discharge')
    b.update(b.current_action.impact_at)
    assert 'stun' in b.enemy.statuses
