"""Per-component incoming damage status multipliers (before rounding/cap)."""
from fractions import Fraction


def incoming_damage_multiplier(statuses, *, physical, absorbed=False, legacy_exposed=False):
    if absorbed:return Fraction(1)
    factor=Fraction(1)
    if 'exposed' in statuses and not legacy_exposed:factor*=Fraction(3,2)
    if ('protect' if physical else 'shell') in statuses:factor*=Fraction(1,2)
    if 'guarded' in statuses:factor*=Fraction(1,2)
    return factor
