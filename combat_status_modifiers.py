"""Temporary primary-rating modifiers for active battle status instances.

Keep original growth, equipment, resources and saves unchanged. Paired
statuses add their signed half-base modifiers before a single rounding and
cap. Previously implemented Lucan buffs remain compatible until migration.
"""
from types import MappingProxyType

from character_attributes import ATTRIBUTE_CAPS
from combat_statuses import STATUS_DEFINITIONS

# Integer half-base steps: +1 = +50%, -1 = -50%.
PRIMARY_MODIFIERS = MappingProxyType({
    'weakened': ('str', -1),
    'inspire': ('str', 1),
    'dulled_aether': ('mag', -1),
    'attunement': ('mag', 1),
    'grace': ('spr', 1),
    'sundered': ('def', -1),
    'bolster': ('def', 1),
    'unraveled': ('m_def', -1),
    'aether_ward': ('m_def', 1),
    'blinded': ('acc', -1),
    'precision': ('acc', 1),
    'hindered': ('eva', -1),
    'nimble': ('eva', 1),
    'jinxed': ('lck', -1),
    'fortune': ('lck', 1),
})
_LEGACY_BUFF_IDS = frozenset(('inspire', 'bolster'))

if any(key not in STATUS_DEFINITIONS for key in PRIMARY_MODIFIERS):
    raise RuntimeError('Primary modifier has no registered status')


def effective_primary_rating(attribute_id, base, statuses, legacy_buffs=()):
    """Return the effective rating for a battle actor without mutating base.

    Current Lucan-only buffs historically floor the +50% result. Preserve
    that exact behavior until their actual migration; when a new status
    affects the same rating, use the shared half-up rule and deduplicate the
    identical legacy/new beneficial effect. Other ratings/resources are
    returned unchanged, including enemy HP above the player HP cap.
    """
    if attribute_id not in ATTRIBUTE_CAPS:
        raise ValueError('Unknown primary attribute')
    if type(base) is not int or base < 0:
        raise ValueError('Invalid base primary rating')
    current = {key for key, (stat, _) in PRIMARY_MODIFIERS.items()
               if stat == attribute_id and key in statuses}
    legacy = {key for key in _LEGACY_BUFF_IDS if key in legacy_buffs
              and PRIMARY_MODIFIERS[key][0] == attribute_id}
    legacy_only=bool(current) and current<=legacy and callable(getattr(statuses,'get',None)) and all(
        getattr(statuses.get(key),'parameters',{}).get('legacy_rounding') is True for key in current)
    if not current or legacy_only:
        if legacy:
            return min(ATTRIBUTE_CAPS[attribute_id], base * 3 // 2)
        return base
    delta = sum(PRIMARY_MODIFIERS[key][1] for key in current | legacy)
    # Scale in exact integer half-steps; positive .5 rounds up.
    adjusted = (base * max(0, 2 + delta) + 1) // 2
    return min(ATTRIBUTE_CAPS[attribute_id], adjusted)
