import pytest
from battle_model import BattleModel,BattleAction
from character_attributes import CharacterAttributes
from combat_damage import physical_damage
from test_aether_edge_battle_model import FixedVariance


def model(**kwargs):return BattleModel(CharacterAttributes(),rng=FixedVariance(),**kwargs)


def hit(b,target=None):
    t=target or b.player
    a=BattleAction('enemy','bite',t.identifier,'Bite','physical','bite',1,.5)
    return b._damage_target(a,b.enemy,t)


def test_generic_barrier_refresh_and_duration_for_non_mira():
    b=model()
    b.apply_status('player','barrier',parameters={'hp':20})
    b.apply_status('player','barrier',parameters={'hp':10},duration=3)
    assert (b.player.barrier,b.player.barrier_turns)==(20,3)
    for left in (2,1,0):
        b._complete_status_turn(BattleAction('player','skip',None,'Skip','skip','idle',0,0))
        assert b.player.barrier_turns==left
    assert 'barrier' not in b.player.statuses and b.player.barrier==0


def test_barrier_then_mana_shield_exact_odd_cost_and_depletion():
    b=model()
    damage=physical_damage(b.enemy,b.player)
    assert damage>=3
    b.apply_status('player','barrier',parameters={'hp':damage-3})
    b.apply_status('player','mana_shield')
    b.player.mp=2
    assert hit(b)==0
    assert b.player.mp==0 and b.player.hp==b.player.max_hp
    assert 'barrier' not in b.player.statuses and 'mana_shield' not in b.player.statuses
    tick=next(e for e in b.drain_events() if e['type']=='mana_shield_absorbed')
    assert tick['amount']==3 and tick['mp_spent']==2


def test_mana_shield_partial_and_no_spend_when_barrier_covers_damage():
    b=model();b.player.mp=1
    b.apply_status('player','barrier',parameters={'hp':1000})
    b.apply_status('player','mana_shield')
    assert hit(b)==0 and b.player.mp==1
    b._clear_barrier(b.player,'test')
    expected=physical_damage(b.enemy,b.player)-2
    assert hit(b)==expected and b.player.mp==0
    assert b.player.hp==b.player.max_hp-expected


def test_mira_bulwark_refreshes_same_status_pool_and_uses_turn_lifecycle():
    b=model(guest_id='mira',rig_allocation={'weapons':0,'protection':3,'support':3})
    m=b.combatant('mira')
    b.apply_status('mira','barrier',parameters={'hp':100},duration=1)
    m.atb=1;b.update(0);assert b.choose_action('bulwark')
    b.update(b.current_action.duration)
    assert m.barrier==100 and m.barrier_turns==2
    assert m.statuses.get('barrier').remaining==2
    b._result('fled')
    assert m.barrier==0 and 'barrier' not in m.statuses


@pytest.mark.parametrize('parameters',[None,{}, {'hp':0},{'hp':True},{'hp':1.5}])
def test_invalid_barrier_input_rejected(parameters):
    b=model()
    with pytest.raises(ValueError):b.attempt_status_application('player','barrier',parameters=parameters,guaranteed=True)


def test_mana_shield_removed_when_skill_spends_last_mp():
    b=model(learned_abilities=['aether_dart'])
    b.player.mp=4
    b.apply_status('player','mana_shield')
    b.player.atb=1;b.update(0)
    assert b.choose_action('aether_dart') and b.player.mp==0
    assert 'mana_shield' not in b.player.statuses
