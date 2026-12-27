import random
from battle_model import BattleAction, BattleModel
from character_attributes import CharacterAttributes
from combat_healing import direct_healing_amount
from inventory import Inventory
from mira_rig_rules import healing_amount


def test_wither_applies_before_missing_hp_and_crit_clamp():
    assert direct_healing_amount(100,70,received_percent=50)==50
    assert direct_healing_amount(41,100,critical=True,received_percent=50)==31
    assert direct_healing_amount(100,1,received_percent=50)==1


def test_wither_ordinary_heal_and_regen_no_mp_change():
    b=BattleModel(CharacterAttributes(),guest_id='mira',rng=random.Random(3),
                  rig_allocation={'weapons':0,'protection':3,'support':3})
    b.player.hp=20;b.player.mp=10
    b.apply_status('player','wither')
    b.apply_status('player','regen')
    b.apply_status('player','refresh')
    mira=b.combatant('mira');mira.atb=1;b.update(0)
    expected=direct_healing_amount(healing_amount(mira.value('spr'),b.player.max_hp),b.player.max_hp-20,received_percent=50)
    assert b.choose_action('repair_pulse',target_id='player')
    b.update(b.current_action.duration)
    assert b.player.hp==20+expected
    before=b.player.hp
    b._complete_status_turn(BattleAction('player','skip',None,'Skip','skip','idle',0,0))
    assert b.player.hp==min(b.player.max_hp,before+4) and b.player.mp==12


def test_wither_potion_reduces_full_nominal_before_clamp():
    b=BattleModel(CharacterAttributes(),rng=random.Random(3))
    b.set_item_inventory(Inventory.new_journey())
    amount=b.item_definitions['potion']['effect']['amount']
    b.player.hp=1
    b.apply_status('player','wither')
    b.player.atb=1;b.update(0)
    assert b.choose_item('potion','player')
    b.update(b.current_action.duration)
    assert b.player.hp==min(b.player.max_hp,1+(amount+1)//2)


def test_curse_clarity_same_effective_cost_for_validation_and_spend():
    b=BattleModel(CharacterAttributes(),learned_abilities=['aether_dart'],rng=random.Random(3))
    b.apply_status('player','curse')
    b.player.mp=5;b.player.atb=1;b.update(0)
    assert b.action_mp_cost('aether_dart','player')==6
    assert not b.choose_action('aether_dart')
    assert b.player.mp==5
    b.apply_status('player','clarity')
    assert b.action_mp_cost('aether_dart','player')==4
    b.player.statuses.remove('curse')
    assert b.action_mp_cost('aether_dart','player')==2
    assert b.action_mp_cost('guard','player')==0
    assert b.choose_action('aether_dart')
    assert b.player.mp==3 and b.current_action.mp_spent==2


def test_enemy_cost_fallback_and_half_up_odd_cost():
    b=BattleModel(CharacterAttributes(),rng=random.Random(3),guest_id='mira')
    b.apply_status('mira','curse')
    assert b.action_mp_cost('charged_bolt','mira')==5
    b.apply_status('enemy','curse')
    b.enemy.mp=2
    b._enemy_states['enemy'].action_index=1
    b.enemy.atb=1;b.update(0)
    assert b.current_action.action=='bite' and b.enemy.mp==2


def test_enemy_preparation_cost_reflects_curse():
    b=BattleModel.from_bestiary(CharacterAttributes(),'veylume',3,rng=random.Random(3))
    state=b._enemy_states['enemy']
    b.enemy.mp=4
    state.prepared_action='veylume_veinflash';state.telegraphed_target='player'
    b.apply_status('enemy','curse')
    b.update(0)
    assert state.prepared_action is None


def test_wither_elemental_absorption_stays_healing_at_reduced_amount():
    from test_elemental_miniboss_model import ElementalMinibossModelTests
    from combat_damage import magical_damage, physical_damage
    b=ElementalMinibossModelTests().model('embravyr')
    b.enemy.hp=100
    b.apply_status('enemy','wither')
    assert b.set_active_gem('fire')
    b.player.atb=1;b.update(0)
    physical=physical_damage(b.player,b.enemy)
    healing=magical_damage(b.player,b.enemy,.5)
    assert b.choose_action('flame_edge')
    b.update(b.current_action.duration)
    assert b.enemy.hp==100-physical+(healing+1)//2
