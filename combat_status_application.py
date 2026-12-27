"""One-roll status application and explicit immunity/resistance precedence."""
from dataclasses import dataclass
import math

from combat_avoidance import draw_percent
from combat_outcome_stats import clamp_outcome_stat


@dataclass(frozen=True)
class StatusApplication:
    outcome: str
    effective_chance: float


def resolve_status_application(rng, source_chance, *, harmful, resistance=0,
                               immune=False, guaranteed=False):
    """Resolve an application before one-use Purity and lifecycle mutation.

    The source's ordinary success region is partitioned once into applied
    versus resisted. Explicit immunity precedes guarantee; guaranteed
    applications bypass chance/resistance, not subsequent Purity.
    """
    if any(type(flag) is not bool for flag in (harmful, immune, guaranteed)):
        raise TypeError('Status application flags must be boolean')
    if (type(source_chance) not in (int, float) or not math.isfinite(source_chance)
            or not 0 <= source_chance <= 100):
        raise ValueError('Invalid source status application chance')
    resistance = clamp_outcome_stat('status_resistance_chance_percent', resistance)
    if harmful and immune:return StatusApplication('immune', 0)
    if guaranteed:return StatusApplication('applied', 100)
    effective = source_chance * (1 - resistance/100) if harmful else source_chance
    if source_chance == 0:return StatusApplication('failed', 0)
    if effective == 100:return StatusApplication('applied', 100)
    draw = draw_percent(rng)
    if draw < effective:return StatusApplication('applied', effective)
    if harmful and draw < source_chance:return StatusApplication('resisted', effective)
    return StatusApplication('failed', effective)
