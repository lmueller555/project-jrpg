"""Effective outcome percentages from status modifiers; no new eligibility."""
from combat_outcome_stats import clamp_outcome_stat

SECONDARY_PAIRS = {
    'critical_damage_percent':('keen_edge','blunted'),
    'block_chance_percent':('shield_mastery','compromised'),
    'block_mitigation_percent':('reinforced','battered_shield'),
    'parry_chance_percent':('deflection','off_balance'),
    'counterattack_chance_percent':('riposte','hesitant'),
    'status_resistance_chance_percent':('resilient','susceptible'),
}


def effective_secondary_stats(base, statuses):
    """Scale the pre-status value, cancel opposites, then clamp once."""
    result=dict(base)
    for stat,(positive,negative) in SECONDARY_PAIRS.items():
        delta=0.5*((positive in statuses)-(negative in statuses))
        offset=100 if stat=='critical_damage_percent' else 0
        result[stat]=clamp_outcome_stat(stat,offset+(base[stat]-offset)*(1+delta))
    return result


def incoming_stagger_scale(statuses):
    """Unsteady/Unshakable act on incoming chance and full-gauge magnitude."""
    return 1+0.5*(('unsteady' in statuses)-('unshakable' in statuses))
