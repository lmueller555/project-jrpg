"""Explicit, inspectable status application sources for authored actions."""
from dataclasses import dataclass
import json
from pathlib import Path

from combat_statuses import StatusBook, STATUS_DEFINITIONS
from combat_elemental_statuses import validate_elemental_status

ROOT=Path(__file__).resolve().parent
CATALOG_PATH=ROOT/'assets/combat/status_sources.json'
PARTY_ACTORS=frozenset(('player','mira','lucan','rhea','edran'))
DAMAGE_KINDS=frozenset(('physical','magical','spellblade'))


@dataclass(frozen=True)
class StatusSource:
    side:str
    actor:str
    action:str
    trigger:str
    status:str
    chance:int
    duration:int|float|None=None
    parameters:dict|None=None


def load_status_sources(actions,path=CATALOG_PATH):
    data=json.loads(Path(path).read_text())
    if not isinstance(data,dict) or set(data)!={'version','sources'} or data['version']!=1 or not isinstance(data['sources'],list):
        raise ValueError('Invalid status source catalog')
    enemies=json.loads((ROOT/'assets/combat/bestiary.json').read_text())['enemies']
    required={'side','actor','action','trigger','status','chance'}
    seen=set();result=[]
    for row in data['sources']:
        if (not isinstance(row,dict) or not required<=set(row)
                or set(row)-required-{'duration','parameters'}
                or row['side'] not in ('party','enemy')
                or row['actor'] not in (PARTY_ACTORS if row['side']=='party' else enemies)
                or row['action'] not in actions
                or row['trigger'] not in ('hp_damage','hp_heal')
                or row['status'] not in STATUS_DEFINITIONS
                or type(row['chance']) is not int or not 0<row['chance']<=100):
            raise ValueError('Invalid authored status source')
        if row['side']=='enemy':
            species=enemies[row['actor']]
            behavior=species.get('behavior',{})
            allowed=set(species.get('abilities',()))|set(behavior.get('sequence',()))
            if behavior.get('fallback'):allowed.add(behavior['fallback'])
            if row['action'] not in allowed:raise ValueError('Enemy source action not in Bestiary behavior')
        kind=actions[row['action']]['kind']
        if (row['trigger']=='hp_damage' and kind not in DAMAGE_KINDS
                or row['trigger']=='hp_heal' and kind!='heal'):
            raise ValueError('Status source trigger does not match action')
        key=(row['side'],row['actor'],row['action'],row['trigger'],row['status'])
        if key in seen:raise ValueError('Duplicate status source')
        seen.add(key)
        StatusBook.validate_application(row['status'],duration=row.get('duration'),parameters=row.get('parameters'))
        validate_elemental_status(row['status'],row.get('parameters'))
        result.append(StatusSource(**row))
    return tuple(result)
