"""Battle-local status registry and lifecycle, independent of effect behavior.

No status changes ratings, HP, MP, ATB or action availability in this module.
Effects will be connected in their scoped combat implementation PRs. Entries
are never serialized to character progression or journey data.
"""
from copy import deepcopy
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
from types import MappingProxyType

CATALOG_PATH = Path(__file__).resolve().parent / 'assets/combat/status_catalog.json'
_STATUS_ID = re.compile(r'^[a-z][a-z0-9_]*$')
_UNITS = ('turns', 'charging_seconds')
_EPSILON = 1e-9


def _read_unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate status catalog key: ' + key)
        result[key] = value
    return result


def _number(value):
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _validate_duration(unit, duration):
    if (unit not in _UNITS or not _number(duration) or duration <= 0
            or (unit == 'turns' and type(duration) is not int)):
        raise ValueError('Invalid status duration')


@dataclass(frozen=True)
class StatusDefinition:
    name: str
    polarity: str
    duration_unit: str
    duration: int | float


def load_status_definitions(path=CATALOG_PATH):
    """Validated registry in explicit deterministic authored order."""
    data = json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=_read_unique)
    if (not isinstance(data, dict) or set(data) != {'version', 'statuses'}
            or type(data['version']) is not int or data['version'] != 1
            or not isinstance(data['statuses'], dict) or not data['statuses']):
        raise ValueError('Invalid status registry')
    result = {}
    names = set()
    for key, row in data['statuses'].items():
        if (not _STATUS_ID.fullmatch(key) or not isinstance(row, dict)
                or set(row) != {'name', 'polarity', 'duration_unit', 'duration'}
                or not isinstance(row['name'], str) or not row['name'].strip()
                or row['name'] in names or row['polarity'] not in ('harmful', 'beneficial')):
            raise ValueError('Invalid status definition')
        _validate_duration(row['duration_unit'], row['duration'])
        if (key == 'frozen') != (row['duration_unit'] == 'charging_seconds'):
            raise ValueError('Only Frozen uses active charging seconds')
        names.add(row['name'])
        result[key] = StatusDefinition(**row)
    return MappingProxyType(result)


STATUS_DEFINITIONS = load_status_definitions()


@dataclass(frozen=True)
class ActiveStatus:
    status_id: str
    remaining: int | float
    source_id: str | None
    parameters: dict


@dataclass
class _Entry:
    view: ActiveStatus
    creating_action: object | None


@dataclass(frozen=True)
class StatusChange:
    kind: str
    status_id: str
    remaining: int | float
    reason: str | None = None


class StatusBook:
    """Own at most one instance of each status for one battle combatant."""

    def __init__(self):
        self._entries = {}
        self._last_completed_action = None

    def __contains__(self, status_id):
        return status_id in self._entries

    def get(self, status_id):
        entry = self._entries.get(status_id)
        return deepcopy(entry.view) if entry is not None else None

    def active(self):
        return tuple(self.get(key) for key in STATUS_DEFINITIONS if key in self._entries)

    @staticmethod
    def validate_application(status_id, *, duration=None, source_id=None, parameters=None):
        if status_id not in STATUS_DEFINITIONS:
            raise ValueError('Unknown status ID')
        definition = STATUS_DEFINITIONS[status_id]
        duration = definition.duration if duration is None else duration
        _validate_duration(definition.duration_unit, duration)
        if source_id is not None and (not isinstance(source_id, str) or not source_id):
            raise ValueError('Invalid status source')
        if parameters is not None and not isinstance(parameters, dict):
            raise ValueError('Status parameters must be a dictionary')
        return duration

    def apply(self, status_id, *, duration=None, source_id=None,
              parameters=None, creating_action=None):
        duration = self.validate_application(status_id, duration=duration,
                                             source_id=source_id, parameters=parameters)
        kind = 'refreshed' if status_id in self._entries else 'applied'
        self._entries[status_id] = _Entry(
            ActiveStatus(status_id, duration, source_id, deepcopy(parameters or {})),
            creating_action,
        )
        return StatusChange(kind, status_id, duration)

    def remove(self, status_id, *, reason='removed'):
        if not isinstance(reason, str) or not reason:
            raise ValueError('Invalid status removal reason')
        if status_id not in self._entries:
            return None
        del self._entries[status_id]
        return StatusChange('expired' if reason == 'duration' else 'removed',
                            status_id, 0, reason)

    def clear(self, *, reason):
        changes = tuple(self.remove(key, reason=reason)
                        for key in STATUS_DEFINITIONS if key in self._entries)
        self._last_completed_action = None
        return changes

    def _decrement(self, key, amount):
        entry = self._entries[key]
        view = entry.view
        remaining = view.remaining - amount
        if remaining <= _EPSILON:
            return self.remove(key, reason='duration')
        entry.view = ActiveStatus(key, remaining, view.source_id, view.parameters)
        return None

    def due_this_turn(self, action_token):
        """Snapshot effects due before completion; skip creating/duplicate turns."""
        if action_token is None:
            raise ValueError('A completed turn requires an action token')
        if action_token is self._last_completed_action:return ()
        return tuple(self.get(key) for key in STATUS_DEFINITIONS
                     if key in self._entries
                     and STATUS_DEFINITIONS[key].duration_unit == 'turns'
                     and self._entries[key].creating_action is not action_token)

    def complete_turn(self, action_token):
        """Complete a recipient's normal or forfeited turn exactly once.

        The caller supplies a unique object identity for each completed turn.
        It must be the same object as the creating action for self-applied
        effects so that the creating turn is not consumed.
        """
        if action_token is None:
            raise ValueError('A completed turn requires an action token')
        if action_token is self._last_completed_action:
            return ()
        self._last_completed_action = action_token
        changes = []
        for key in STATUS_DEFINITIONS:
            entry = self._entries.get(key)
            if (entry is not None and STATUS_DEFINITIONS[key].duration_unit == 'turns'
                    and entry.creating_action is not action_token):
                change = self._decrement(key, 1)
                if change is not None:
                    changes.append(change)
        return tuple(changes)

    def advance_charging(self, seconds):
        """Advance only charging-time statuses, independent of own gauge gain."""
        if not _number(seconds) or seconds < 0:
            raise ValueError('Invalid active charging time')
        if not seconds:
            return ()
        changes = []
        for key in STATUS_DEFINITIONS:
            if (key in self._entries
                    and STATUS_DEFINITIONS[key].duration_unit == 'charging_seconds'):
                change = self._decrement(key, seconds)
                if change is not None:
                    changes.append(change)
        return tuple(changes)
