import json
from pathlib import Path
import pytest
from battle_model import BattleModel,load_actions
from character_attributes import CharacterAttributes
from combat_status_sources import load_status_sources,CATALOG_PATH
from test_combat_live_critical_damage import ScriptedRNG
from leveling import character_stats


def test_all_current_bestiary_species_covered_by_existing_attacks():
    enemy_ids=set(json.loads(Path('assets/combat/bestiary.json').read_text())['enemies'])
    rules=[s for s in load_status_sources(load_actions()) if s.side=='enemy']
    assert {s.actor for s in rules}==enemy_ids
    assert all(s.trigger=='hp_damage' and 0<s.chance<=30 for s in rules)


def test_bestiary_validation_rejects_other_species_attack(tmp_path):
    data=json.loads(CATALOG_PATH.read_text())
    rule=next(s for s in data['sources'] if s['side']=='enemy')
    rule['action']='lithrusk_shell_bash'
    p=tmp_path/'invalid.json';p.write_text(json.dumps(data))
    with pytest.raises(ValueError):load_status_sources(load_actions(),p)


def test_real_legacy_bat_bleed_source_and_resistance():
    b=BattleModel(CharacterAttributes(),random_outcomes=True,status_sources_enabled=True,
                  rng=ScriptedRNG([.99,.99,.05]))
    b.enemy.atb=1;b.update(0);b.update(b.current_action.impact_at)
    assert b.player.statuses.get('bleed').source_id=='enemy'
    assert b.rng.random_calls==3
    c=BattleModel(CharacterAttributes(),random_outcomes=True,status_sources_enabled=True,
                  rng=ScriptedRNG([.99,.99,.115]))
    c.enemy.atb=1;c.update(0);c.update(c.current_action.impact_at)
    assert 'bleed' not in c.player.statuses
    assert any(e['type']=='status_resisted' for e in c.drain_events())


def test_real_cave_bat_wing_gust_slow_and_purity():
    b=BattleModel.from_bestiary(CharacterAttributes(),'cave_bat',2,random_outcomes=True,
                               status_sources_enabled=True,rng=ScriptedRNG([.99,.99,.02]))
    b._start_action('enemy','cave_bat_wing_gust')
    b.update(b.current_action.impact_at)
    assert 'slow' in b.player.statuses
    c=BattleModel.from_bestiary(CharacterAttributes(),'cave_bat',2,random_outcomes=True,
                               status_sources_enabled=True,rng=ScriptedRNG([.99,.99,.02]))
    c.apply_status('player','purity')
    c._start_action('enemy','cave_bat_wing_gust')
    c.update(c.current_action.impact_at)
    assert 'slow' not in c.player.statuses and 'purity' not in c.player.statuses


def test_nivareth_aoe_individual_recipient_roll_and_frozen_clock():
    profiles=[]
    for key in ('caelan','mira'):
        stats=character_stats(key,5);stats['hp']=9000
        profiles.append({'identifier':'player' if key=='caelan' else key,'name':key.title(),
            'attributes':stats,'hp':9000,'mp':stats['mp'],'attack':'attack' if key=='caelan' else 'bolt_shot'})
    b=BattleModel.from_bestiary(CharacterAttributes(),'nivareth',5,party_members=profiles,
        random_outcomes=True,status_sources_enabled=True,rng=ScriptedRNG([.05,.9]))
    b._start_action('enemy','nivareth_glassfall');b.update(b.current_action.impact_at)
    assert b.player.statuses.get('frozen').remaining==20
    assert 'frozen' not in b.combatant('mira').statuses
    assert b.rng.random_calls==2


def test_reflected_and_fully_mitigated_enemy_attacks_do_not_apply_source():
    b=BattleModel.from_bestiary(CharacterAttributes(),'cave_bat',2,random_outcomes=True,
                               status_sources_enabled=True,rng=ScriptedRNG([.99,.99]))
    b.apply_status('player','reflect')
    b._start_action('enemy','cave_bat_wing_gust');b.update(b.current_action.impact_at)
    assert 'slow' not in b.player.statuses and 'slow' not in b.enemy.statuses
    c=BattleModel(CharacterAttributes(),random_outcomes=True,status_sources_enabled=True,
                  rng=ScriptedRNG([.99,.99]))
    c.apply_status('player','barrier',parameters={'hp':500})
    c.enemy.atb=1;c.update(0);c.update(c.current_action.impact_at)
    assert 'bleed' not in c.player.statuses


def test_guided_elemental_encounter_no_new_enemy_source():
    from test_elemental_miniboss_model import ElementalMinibossModelTests
    b=ElementalMinibossModelTests().model('nivareth',rng=ScriptedRNG([]),
        random_outcomes=True,status_sources_enabled=True)
    b._start_action('enemy','nivareth_glassfall');b.update(b.current_action.impact_at)
    assert all('frozen' not in member.statuses for member in b.party)
    assert b.rng.random_calls==0


@pytest.mark.parametrize('rule',[s for s in load_status_sources(load_actions()) if s.side=='enemy'],
                         ids=lambda s:s.actor+'-'+s.status)
def test_each_authored_enemy_source_resolves_through_bestiary_identity(rule):
    from battle_model import BattleAction
    records=json.loads(Path('assets/combat/bestiary.json').read_text())['enemies']
    options=dict(random_outcomes=True,status_sources_enabled=True,rng=ScriptedRNG([0]))
    b=(BattleModel(CharacterAttributes(),enemy_id='bat',**options) if rule.actor=='bat' else
       BattleModel.from_bestiary(CharacterAttributes(),rule.actor,records[rule.actor]['level_range']['min'],**options))
    r=b.actions[rule.action]
    action=BattleAction('enemy',rule.action,'player',r['name'],r['kind'],r['animation'],r['duration'],r['impact_at'])
    b._apply_authored_statuses(action,b.enemy,b.player,'hp_damage',1)
    assert b.player.statuses.get(rule.status).remaining==rule.duration
    b._apply_authored_statuses(action,b.enemy,b.player,'hp_damage',1)
    assert b.rng.random_calls==1


def test_ko_recipient_does_not_roll_for_status():
    b=BattleModel(CharacterAttributes(),random_outcomes=True,status_sources_enabled=True,
                  rng=ScriptedRNG([.99,.99]))
    b.player.hp=1;b.enemy.atb=1;b.update(0);b.update(b.current_action.impact_at)
    assert b.player.hp==0 and not b.player.statuses.active()
    assert b.rng.random_calls==2
