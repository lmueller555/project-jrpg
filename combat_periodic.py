"""Deterministic percentage-HP periodic effects; no hit/crit/reaction rolls."""
from fractions import Fraction

OFFENSIVE_KINDS = frozenset(('physical','magical','spellblade','failed_edge'))
PERIODIC_HP_PERCENT = {'poison':5,'burn':3,'bleed':3}
TIER_PERIODIC_MULTIPLIER = {'boss':Fraction(1,5)}


def round_half_up(value):
    value = Fraction(value)
    return (2*value.numerator+value.denominator)//(2*value.denominator)


def periodic_damage_amount(max_hp, status_id, *, tier='normal', affinity=1):
    amount = (Fraction(max_hp)*PERIODIC_HP_PERCENT[status_id]/100
              *TIER_PERIODIC_MULTIPLIER.get(tier,Fraction(1))*Fraction(affinity))
    return max(1,round_half_up(amount)) if amount>0 else 0

def periodic_resource_amount(maximum, *, received_percent=100):
    """Five percent of max resource, half-up; no minimum for recovery/MP."""
    return round_half_up(Fraction(maximum,20)*Fraction(received_percent,100))
