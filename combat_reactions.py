"""Bounded, non-recursive counterattack scheduling inputs."""
from dataclasses import dataclass

from combat_avoidance import roll_chance
from combat_outcome_stats import clamp_outcome_stat, outcome_chance_percent


@dataclass(frozen=True)
class CounterReaction:
    actor: str
    target: str
    action_id: str
    damage_percent: int | float


def counterattack_damage_percent(rng, stats, *, eligible, automatic=False):
    """None means no counter; Counterstance supersedes the ordinary roll."""
    if type(eligible) is not bool or type(automatic) is not bool:
        raise TypeError('Counterattack eligibility must be boolean')
    if automatic:
        return 50
    chance = outcome_chance_percent('counterattack_chance_percent',
                                    stats['counterattack_chance_percent'],
                                    eligible=eligible)
    damage = clamp_outcome_stat('counterattack_damage_percent',
                                stats['counterattack_damage_percent'])
    return damage if damage > 0 and roll_chance(rng, chance) else None
