"""Pure level-normalized chance formulas for the shared combat resolver.

All returned probabilities are in percentage points. No RNG calls or combat
mutations occur here. The future impact resolver owns the random draw and
explicit ability eligibility. Expected ratings use the fixed *natural*
playable roster, not equipment, party composition, or enemy growth modifiers.
"""
from dataclasses import dataclass
from functools import lru_cache

from character_attributes import ATTRIBUTE_CAPS
from combat_outcome_stats import (
    COMBINED_AVOIDANCE_CAP_PERCENT, OUTCOME_BASELINES, outcome_chance_percent,
    _valid_number,
)
from leveling import MIN_LEVEL, MAX_LEVEL, character_ids, raw_character_stats

_REFERENCE_IDS = ('acc', 'eva', 'lck')


def _level(level):
    if type(level) is not int or not MIN_LEVEL <= level <= MAX_LEVEL:
        raise ValueError('Combat probability level must be an integer from 1 to 100')
    return level


@lru_cache(maxsize=100)
def _reference_ratings(level):
    roster = tuple(raw_character_stats(key, level) for key in character_ids())
    return tuple(sum(row[key] for row in roster) / len(roster) for key in _REFERENCE_IDS)


def expected_rating(attribute_id, level):
    """Return the unrounded natural-roster mean for an approved RNG rating."""
    _level(level)
    if attribute_id not in _REFERENCE_IDS:
        raise ValueError('Unknown combat probability reference rating')
    return _reference_ratings(level)[_REFERENCE_IDS.index(attribute_id)]


def _rating(key, value):
    if not _valid_number(value) or not 0 <= value <= ATTRIBUTE_CAPS[key]:
        raise ValueError('Invalid effective ' + key + ' rating')
    return value


def _baseline(key, value):
    if value is None:
        return OUTCOME_BASELINES[key]
    if not _valid_number(value) or value < 0:
        raise ValueError('Invalid chance baseline for ' + key)
    return value


def _chance(key, base, scale, eligible):
    if type(eligible) is not bool:
        raise TypeError('Eligibility must be a boolean')
    # Saturate overly large finite authored magnitudes without overflow.
    # The final cap applies after scaling rather than capping the base first.
    from combat_outcome_stats import OUTCOME_CAPS
    cap = OUTCOME_CAPS[key]
    if scale == 0 or base == 0 or not eligible:
        raw = 0
    elif base >= cap / scale:
        raw = cap
    else:
        raw = base * scale
    return outcome_chance_percent(key, raw, eligible=eligible)


@dataclass(frozen=True)
class HitChances:
    miss: float
    dodge: float
    landed: float


def hit_chances(attacker_accuracy, defender_evasion, defender_level, *,
                miss_eligible=True, dodge_eligible=True,
                miss_base=None, dodge_base=None):
    """Return mutually exclusive capped outcome chances for one attack attempt.

    Each optional base is a pre-matchup effective secondary chance (including
    applicable authored modifiers, but *before* final caps). Zero Accuracy uses
    a denominator of one rating point, not an altered character stat. Dodge
    remains zero when the target lacks Evasion or the ability cannot be dodged.
    """
    acc = _rating('acc', attacker_accuracy)
    eva = _rating('eva', defender_evasion)
    level = _level(defender_level)
    a = max(acc, 1) / expected_rating('acc', level)
    e = eva / expected_rating('eva', level)
    miss = _chance('miss_chance_percent', _baseline('miss_chance_percent', miss_base),
                   1 / a, miss_eligible)
    dodge = _chance('dodge_chance_percent', _baseline('dodge_chance_percent', dodge_base),
                    e / a, dodge_eligible)
    total = miss + dodge
    if total > COMBINED_AVOIDANCE_CAP_PERCENT:
        # Assign the remainder to dodge so the combined cap is exact even when
        # a floating-point proportional division would exceed it by an ulp.
        miss = COMBINED_AVOIDANCE_CAP_PERCENT * miss / total
        dodge = COMBINED_AVOIDANCE_CAP_PERCENT - miss
        total = COMBINED_AVOIDANCE_CAP_PERCENT
    return HitChances(miss, dodge, 100 - total)


def critical_chance(luck, actor_level, *, healing=False, eligible=True,
                    base=None):
    """Return the level-normalized crit/healing-crit probability in percent."""
    if type(healing) is not bool:
        raise TypeError('Healing selector must be a boolean')
    lck = _rating('lck', luck)
    level = _level(actor_level)
    key = 'critical_healing_chance_percent' if healing else 'critical_chance_percent'
    return _chance(key, _baseline(key, base),
                   lck / expected_rating('lck', level), eligible)
