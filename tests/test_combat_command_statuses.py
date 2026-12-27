import random
from battle_model import BattleModel
from character_attributes import CharacterAttributes


def test_player_silence_allows_physical_and_guard_but_not_magicks():
    b=BattleModel(CharacterAttributes(),learned_abilities=['aether_dart','flame_edge'],
                  weapon_equipped=True,active_gem='fire',rng=random.Random(3))
    b.apply_status('player','silence')
    b.player.atb=1;b.update(0)
    assert 'Silenced' in b.action_reason('aether_dart')
    assert 'Silenced' in b.action_reason('flame_edge')
    assert not b.action_reason('attack') and not b.action_reason('guard')
    mp=b.player.mp
    assert not b.choose_action('flame_edge') and b.player.mp==mp


def test_jammed_disallows_configuration_but_preserves_current_gear_and_rig():
    b=BattleModel(CharacterAttributes(),guest_id='mira',weapon_equipped=True,
                  active_gem='fire',rng=random.Random(3))
    allocation=b.rig_allocation
    for target in ('player','mira'):b.apply_status(target,'jammed')
    assert 'jammed' in b.interactable_reason('player')
    assert not b.set_active_gem('water') and b.active_gem=='fire'
    assert not b.set_rig_allocation(allocation) and b.rig_allocation==allocation
    b.player.atb=1;b.update(0)
    assert b.choose_action('attack')


def test_guardbreak_blocks_guard_not_existing_barrier():
    b=BattleModel(CharacterAttributes(),rng=random.Random(3))
    b.player.barrier=20
    b.apply_status('player','guardbreak')
    b.player.atb=1;b.update(0)
    assert 'broken' in b.action_reason('guard')
    assert not b.choose_action('guard')
    assert b.player.barrier==20 and b.choose_action('attack')


def test_silenced_enemy_uses_physical_fallback_without_spending_mp():
    b=BattleModel(CharacterAttributes(),rng=random.Random(3))
    b._enemy_states['enemy'].action_index=1
    b.apply_status('enemy','silence')
    before=b.enemy.mp
    b.enemy.atb=1;b.update(0)
    assert b.current_action.kind=='physical' and b.enemy.mp==before


def test_enemy_provoke_redirects_single_target_and_source_ko_removes_it():
    b=BattleModel(CharacterAttributes(),guest_id='mira',rng=random.Random(3))
    assert b.attempt_status_application('enemy','provoked',source_id='mira',guaranteed=True)
    assert b._enemy_target('bite')=='mira'
    b.combatant('mira').hp=0;b._handle_ko(b.combatant('mira'))
    assert 'provoked' not in b.enemy.statuses
    assert b._enemy_target('bite')=='player'


def test_player_provoke_requires_living_opponent_and_does_not_prevent_guard():
    b=BattleModel(CharacterAttributes(),rng=random.Random(3))
    assert not b.attempt_status_application('player','provoked',source_id='player',guaranteed=True)
    assert b.attempt_status_application('player','provoked',source_id='enemy',guaranteed=True)
    b.player.atb=1;b.update(0)
    assert not b.action_reason('guard') and not b.action_reason('attack')
    assert b.choose_action('attack') and b.current_action.target=='enemy'


def test_boss_provoke_immunity_and_prepared_spell_cancel():
    b=BattleModel(CharacterAttributes(),enemy_id='ridgeback_tusker',rng=random.Random(3))
    assert not b.attempt_status_application('enemy','provoked',source_id='player',guaranteed=True)
    b=BattleModel.from_bestiary(CharacterAttributes(),'veylume',3,rng=random.Random(3))
    state=b._enemy_states['enemy']
    state.prepared_action='veylume_veinflash';state.telegraphed_target='player'
    b.apply_status('enemy','silence');b.update(0)
    assert state.prepared_action is None and state.telegraphed_target is None
    b.enemy.atb=1;b.update(0)
    assert b.current_action.kind=='guard'


def test_provoked_player_cannot_choose_another_enemy_in_group():
    b=BattleModel.from_bestiary_group(CharacterAttributes(),[
        {'enemy_id':'cave_bat','level':2},{'enemy_id':'cave_bat','level':2}],
        initial_atb=False,rng=random.Random(3))
    other=b.enemies[1].identifier
    assert b.attempt_status_application('player','provoked',source_id=other,guaranteed=True)
    b.player.atb=1;b.update(0)
    assert b.selected_target==other
    assert not b.choose_action('attack',target_id=b.enemies[0].identifier)
    assert b.choose_action('attack') and b.current_action.target==other


def test_enemy_with_no_legal_offensive_or_guard_action_forfeits_turn():
    b=BattleModel.from_bestiary(CharacterAttributes(),'veylume',3,rng=random.Random(3))
    b.apply_status('enemy','silence')
    b.apply_status('enemy','guardbreak')
    b.enemy.atb=1;b.update(0)
    assert b.current_action is None and b.enemy.atb==0
    assert b.enemy.statuses.get('silence').remaining==2
