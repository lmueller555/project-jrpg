"""Element-specific status parameters and matching damage multiplier."""
from fractions import Fraction
from bestiary import ELEMENT_IDS

ELEMENTAL_STATUS_IDS = frozenset(('elemental_ward','elemental_fracture','elemental_imbuement'))


def validate_elemental_status(status_id, parameters):
    if status_id not in ELEMENTAL_STATUS_IDS:return
    if (not isinstance(parameters,dict) or set(parameters)!={'element'}
            or parameters['element'] not in ELEMENT_IDS[1:]):
        raise ValueError('Elemental status requires one valid non-neutral element')


def elemental_status_multiplier(statuses, element, *, absorbed=False):
    if absorbed or element not in ELEMENT_IDS[1:]:return Fraction(1)
    result=Fraction(1)
    for key,delta in (('elemental_ward',Fraction(-1,2)),('elemental_fracture',Fraction(1,2))):
        active=statuses.get(key)
        if active is not None and active.parameters.get('element')==element:result+=delta
    return result
