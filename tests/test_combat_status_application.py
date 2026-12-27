import random

import pytest

from battle_model import BattleModel
from character_attributes import CharacterAttributes
from combat_outcome_profiles import load_outcome_profiles
from combat_status_application import resolve_status_application
from test_combat_live_critical_damage import ScriptedRNG


@pytest.mark.parametrize('draw,outcome', [(0.4,'applied'),(.48,'resisted'),(.7,'failed')])
def test_one_roll_partitions_application_from_resistance_and_source_failure(draw,outcome):
    rng=ScriptedRNG([draw])
    result=resolve_status_application(rng,50,harmful=True,resistance=10)
    assert result.outcome==outcome and result.effective_chance==45
    assert rng.random_calls==1


def test_resistance_cap_guarantees_and_beneficial_sources():
    rng=ScriptedRNG([.49,.51,.75])
    assert resolve_status_application(rng,100,harmful=True,resistance=999).outcome=='applied'
    assert resolve_status_application(rng,100,harmful=True,resistance=999).outcome=='resisted'
    assert resolve_status_application(rng,80,harmful=False,resistance=50).outcome=='applied'
    assert rng.random_calls==3
    assert resolve_status_application(rng,0,harmful=True,guaranteed=True).outcome=='applied'
    assert resolve_status_application(rng,100,harmful=True,guaranteed=True,immune=True).outcome=='immune'
    assert resolve_status_application(rng,0,harmful=True).outcome=='failed'
    assert rng.random_calls==3


def test_distribution_against_baseline_resistance():
    rng=random.Random(17)
    result=[resolve_status_application(rng,100,harmful=True,resistance=5).outcome
            for _ in range(30000)]
    assert result.count('resisted')/len(result)==pytest.approx(.05,abs=.005)


def test_purity_consumed_only_on_otherwise_successful_harmful_application():
    rng=ScriptedRNG([.99,.96,0])
    model=BattleModel(CharacterAttributes(), random_outcomes=True, rng=rng)
    assert model.apply_status('player','purity')
    assert not model.attempt_status_application('player','poison',source_chance=10)
    assert 'purity' in model.player.statuses
    assert not model.attempt_status_application('player','poison')
    assert 'purity' in model.player.statuses
    assert model.attempt_status_application('player','regen',guaranteed=True)
    assert 'purity' in model.player.statuses
    assert not model.attempt_status_application('player','poison')
    assert 'purity' not in model.player.statuses
    assert 'poison' not in model.player.statuses
    assert model.attempt_status_application('player','poison',guaranteed=True)
    assert 'poison' in model.player.statuses
    events=model.drain_events()
    assert any(e['type']=='status_failed' for e in events)
    assert any(e['type']=='status_resisted' for e in events)
    assert any(e['type']=='status_prevented' and e['reason']=='purity' for e in events)
    assert rng.random_calls==3


def test_authored_boss_immunity_is_explicit_and_precedes_purity():
    profiles=load_outcome_profiles()
    for key in ('ridgeback_tusker','vespermaw','embravyr','nivareth'):
        assert profiles['enemies'][key].status_immunities=={'stun','sleep','frozen','provoked'}
    rng=ScriptedRNG([])
    model=BattleModel(CharacterAttributes(),enemy_id='ridgeback_tusker',
                      random_outcomes=True,rng=rng)
    model.apply_status('enemy','purity')
    assert not model.attempt_status_application('enemy','frozen',guaranteed=True)
    assert 'purity' in model.enemy.statuses
    assert not model.attempt_status_application('enemy','poison',guaranteed=True)
    assert 'purity' not in model.enemy.statuses
    assert model.attempt_status_application('enemy','poison',guaranteed=True)
    assert rng.random_calls==0


def test_invalid_status_payload_cannot_consume_rng_or_purity():
    rng=ScriptedRNG([])
    model=BattleModel(CharacterAttributes(),random_outcomes=True,rng=rng)
    model.apply_status('player','purity')
    with pytest.raises(ValueError):
        model.attempt_status_application('player','poison',duration=0,guaranteed=True)
    assert 'purity' in model.player.statuses
    assert 'poison' not in model.player.statuses
    assert rng.random_calls==0
