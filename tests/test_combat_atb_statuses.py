import random

import pytest

from battle_model import BattleModel
from character_attributes import CharacterAttributes


def _model():
    return BattleModel(CharacterAttributes(), rng=random.Random(5))


def test_haste_slow_and_cancellation_without_speed_change():
    model=_model()
    speed=model.player.value('speed')
    base=model.atb_rate(model.player)
    assert model.apply_status('player','haste')
    assert model.atb_rate(model.player)==pytest.approx(base*1.5)
    model.update(1)
    assert model.player.atb==pytest.approx(base*1.5)
    assert model.apply_status('player','slow')
    assert 'slow' not in model.player.statuses and 'haste' not in model.player.statuses
    assert model.atb_rate(model.player)==pytest.approx(base)
    model.apply_status('player','slow')
    assert model.atb_rate(model.player)==pytest.approx(base*.7)
    assert model.player.value('speed')==speed


def test_frozen_holds_exactly_20_active_seconds_even_when_all_gauges_stop():
    model=_model()
    model.player.atb=.4
    model.enemy.atb=.2
    model.apply_status('player','frozen')
    model.apply_status('enemy','frozen')
    assert model.charging_boundary_seconds()==20
    model.update(19.99)
    assert model.player.atb==.4 and model.enemy.atb==.2
    assert model.player.statuses.get('frozen').remaining==pytest.approx(.01)
    model.update(.01)
    assert 'frozen' not in model.player.statuses and 'frozen' not in model.enemy.statuses
    assert model.player.atb==.4 and model.enemy.atb==.2
    model.update(1)
    assert model.player.atb==pytest.approx(.56)
    assert model.enemy.atb==pytest.approx(.352)


def test_large_and_small_steps_match_and_frozen_cancels_ready_menu():
    large,small=_model(),_model()
    for model in (large,small):
        model.player.atb=1
        model.update(0)
        assert model.waiting_for_player
        assert model.apply_status('player','frozen')
        assert model.phase=='charging' and not model.ready_members
        model.apply_status('enemy','frozen')
        model.update(100,atb_multiplier=0)
        assert model.player.statuses.get('frozen').remaining==20
    large.update(20)
    for _ in range(200):small.update(.1)
    for model in (large,small):
        assert model.waiting_for_player and model.ready_actor=='player'
        assert model.player.atb==1 and model.enemy.atb==0
        assert 'frozen' not in model.player.statuses


def test_frozen_precedence_and_fire_early_thaw():
    model=BattleModel(CharacterAttributes(), learned_abilities=['flame_edge'],
                      weapon_equipped=True,active_gem='fire',rng=random.Random(2))
    model.apply_status('enemy','haste')
    model.apply_status('enemy','frozen')
    assert model.atb_rate(model.enemy)==0
    model.player.atb=1
    model.update(0)
    assert model.choose_action('flame_edge')
    model.update(model.current_action.impact_at)
    assert 'frozen' not in model.enemy.statuses
    assert 'haste' in model.enemy.statuses
    assert model.atb_rate(model.enemy)==pytest.approx((.12+.004*8)*1.5)
    assert any(e['type']=='status_removed' and e.get('reason')=='fire' for e in model.drain_events())


def test_frozen_timer_pauses_during_another_ready_turn_and_animation():
    model=_model()
    model.apply_status('enemy','frozen')
    model.player.atb=1
    model.update(0)
    model.update(90)
    assert model.enemy.statuses.get('frozen').remaining==20
    assert model.choose_action('guard')
    model.update(model.current_action.duration)
    assert model.enemy.statuses.get('frozen').remaining==20
