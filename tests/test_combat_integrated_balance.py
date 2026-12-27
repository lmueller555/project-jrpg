"""Combat phase 32: reproducible level checks and seeded full-model interactions."""
import json
import random
from fractions import Fraction
from pathlib import Path

import pytest

from battle_model import BattleModel
from character_attributes import CharacterAttributes
from combat_damage import calculate_damage,NORMAL_DAMAGE_CAP
from combat_outcome_stats import OUTCOME_CAPS
from combat_probabilities import hit_chances,critical_chance
from combat_statuses import STATUS_DEFINITIONS
from enemy_growth import profile_enemy_stats
from leveling import character_stats
from mira_rig_rules import healing_amount

LEVELS=(1,25,50,75,100)
BASELINE_ROWS={
    1:(140,180,17,17,22,41),
    25:(1137,4067,475,475,461,276),
    50:(2488,14228,1438,1432,1411,589),
    75:(3990,29684,2667,2650,2661,932),
    100:(5600,50000,4041,4020,4064,1300),
}


@pytest.mark.parametrize('level',LEVELS)
def test_reference_balance_milestones_and_caps(level):
    p=character_stats('caelan',level);m=character_stats('mira',level)
    e=profile_enemy_stats('balanced',level)
    strike=calculate_damage(p['str'],e['def'])
    magic=calculate_damage(p['mag'],e['m_def'])
    reply=calculate_damage(e['str'],p['def'])
    assert (p['hp'],e['hp'],strike,magic,reply,healing_amount(m['spr'],p['hp']))==BASELINE_ROWS[level]
    h=hit_chances(p['acc'],e['eva'],level)
    assert 0<=h.miss<=50 and 0<=h.dodge<=50 and 50<=h.landed<=100
    assert h.miss+h.dodge+h.landed==pytest.approx(100)
    assert 0<=critical_chance(p['lck'],level)<=OUTCOME_CAPS['critical_chance_percent']
    extreme=hit_chances(0,999,level)
    assert extreme.miss+extreme.dodge<=50
    assert calculate_damage(999,0,100,critical=True,critical_percent=200)==NORMAL_DAMAGE_CAP


def fixture(level,seed):
    # Synthetic equal-level balanced opponent; do not change existing
    # Bestiary authored levels (currently 1–7) or save data.
    members=[]
    for name in ('caelan','mira','lucan'):
        s=character_stats(name,level)
        members.append(dict(identifier='player' if name=='caelan' else name,name=name.title(),
            attributes=s,hp=s['hp'],mp=s['mp'],attack='bolt_shot' if name=='mira' else 'attack'))
    catalog=json.loads(Path('assets/combat/bestiary.json').read_text())
    catalog['enemies']['bat']['attributes']=profile_enemy_stats('balanced',level)
    b=BattleModel(CharacterAttributes(),party_members=members,weapon_equipped=True,
        active_gem='fire',learned_abilities=['flame_edge','aether_dart'],
        party_levels={x['identifier']:level for x in members},
        rig_allocation={'weapons':0,'protection':3,'support':3},
        random_outcomes=True,status_sources_enabled=True,rng=random.Random(seed),
        enemy_data=catalog)
    b.enemy_records['enemy']={'id':'bat','level':level,'metadata':{'tier':'normal'}}
    return b


def play(level,seed):
    b=fixture(level,seed)
    b.apply_status('player','haste')
    b.apply_status('mira','regen')
    b.apply_status('lucan','resolve')
    b.apply_status('enemy','protect')
    transcript=[];turns=0
    for _ in range(400):
        b.update(30)
        for actor in (*b.party,*b.enemies):
            assert 0<=actor.hp<=actor.max_hp and 0<=actor.mp<=actor.max_mp and 0<=actor.atb<=1
        transcript.extend((e['type'],e.get('actor'),e.get('target'),e.get('status'),e.get('damage'),e.get('amount'))
                          for e in b.drain_events())
        if b.ended:break
        if not b.waiting_for_player:continue
        actor=b.active_player
        if actor.identifier=='lucan' and 'bolster' not in actor.statuses and b.choose_action('bolster'):
            pass
        elif actor.identifier=='mira':
            weakest=min((a for a in b.party if a.hp),key=lambda a:a.hp/a.max_hp)
            if weakest.hp*2<weakest.max_hp and b.choose_action('repair_pulse',target_id=weakest.identifier):
                pass
            else:assert b.choose_action('attack')
        elif actor.identifier=='player' and b.choose_action('flame_edge'):
            pass
        else:assert b.choose_action('attack')
        turns+=1
    assert b.ended,('nonterminal within bounded steps',level,seed)
    assert b.phase in ('victory','defeat')
    assert all(not a.statuses.active() and not a.barrier for a in (*b.party,*b.enemies))
    return b.phase,turns,tuple(transcript)


@pytest.mark.parametrize('level',LEVELS)
def test_seeded_complete_battles_repeat_at_each_milestone(level):
    assert play(level,771)==play(level,771)


def test_all_statuses_use_battle_local_registry_and_leave_no_save_stat_changes():
    attrs=CharacterAttributes();saved=attrs.to_dict()
    b=BattleModel(attrs,rng=random.Random(4))
    for key,definition in STATUS_DEFINITIONS.items():
        params=({'element':'fire'} if key in ('elemental_ward','elemental_fracture','elemental_imbuement')
                else {'hp':20} if key=='barrier' else None)
        source='enemy' if key=='provoked' else None
        assert b.apply_status('player',key,parameters=params,source_id=source),key
    # Opposing Haste/Slow cancellation means not every applied status coexists.
    assert b.player.barrier==20 and len(b.player.statuses.active())>50
    b._result('fled')
    assert not b.player.statuses.active() and b.player.barrier==0
    assert attrs.to_dict()==saved


def test_enemy_ko_sync_also_clears_shared_barrier_pool():
    b=fixture(1,9)
    b.apply_status('enemy','barrier',parameters={'hp':20})
    b.enemy.hp=0
    b.update(0)
    assert b.phase=='victory' and b.enemy.barrier==0 and not b.enemy.statuses.active()
