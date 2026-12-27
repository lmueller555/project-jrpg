"""Pure direct HP-healing amount, including a separately resolved critical."""
from fractions import Fraction
import math


def direct_healing_amount(nominal, missing_hp, *, critical=False, critical_percent=150, received_percent=100):
    """Apply a bounded total multiplier, round half-up, then clamp to missing HP."""
    if (type(nominal) is not int or nominal < 0
            or type(missing_hp) is not int or missing_hp < 0):
        raise ValueError('Healing inputs must be nonnegative integer HP amounts')
    if type(critical) is not bool:
        raise TypeError('Critical flag must be a boolean')
    if type(critical_percent) not in (int, float, Fraction):
        raise TypeError('Critical healing percentage must be numeric')
    if type(critical_percent) is float and not math.isfinite(critical_percent):
        raise ValueError('Critical healing percentage must be finite')
    percent = Fraction(str(critical_percent))
    if not 100 <= percent <= 200:
        raise ValueError('Critical healing percentage must be 100 to 200')
    if type(received_percent) is not int or not 0 <= received_percent <= 100:
        raise ValueError('Received healing percentage must be 0 to 100')
    amount = Fraction(nominal) * (percent / 100 if critical else 1) * Fraction(received_percent,100)
    rounded = (2 * amount.numerator + amount.denominator) // (2 * amount.denominator)
    return min(missing_hp, rounded)
