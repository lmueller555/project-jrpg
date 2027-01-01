"""Deterministic wait-ATB battle rules, independent of rendering and saves.

Gauge fill is 0.12 + 0.004 * Speed per charging second. Every gauge pauses at
the exact party-ready boundary and throughout action animations or results.
Only this battle's copied resources change; the owning game settles outcomes.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from fractions import Fraction
import json
import math
from pathlib import Path
import random

from character_attributes import ATTRIBUTE_IDS, ATTRIBUTE_CAPS
from character_abilities import starting_abilities
from combat_statuses import STATUS_DEFINITIONS, StatusBook
from combat_status_application import resolve_status_application
from combat_avoidance import (AVOIDANCE_ELIGIBILITY, CRITICAL_ELIGIBILITY,
                             roll_avoidance, roll_chance)
from combat_outcome_profiles import get_outcome_profile, load_outcome_profiles
from combat_outcome_stats import clamp_outcome_stat
from combat_probabilities import critical_chance
from combat_defense import CAPABILITIES, DefensiveOutcome, roll_defense
from combat_reactions import CounterReaction, counterattack_damage_percent
from combat_stagger import STAGGER_ACTIONS, roll_stagger, reduce_atb
from combat_atb_status import atb_status_multiplier
from combat_periodic import periodic_damage_amount, periodic_resource_amount, round_half_up, OFFENSIVE_KINDS
from combat_healing import direct_healing_amount
from combat_damage_statuses import incoming_damage_multiplier
from combat_elemental_statuses import validate_elemental_status, elemental_status_multiplier
from combat_status_modifiers import effective_primary_rating
from combat_secondary_statuses import effective_secondary_stats, incoming_stagger_scale
from combat_status_sources import load_status_sources
from battle_choreography import timing_override
from combat_damage import (NORMAL_DAMAGE_CAP, magical_damage, physical_damage,
                           roll_variance)
from gear_state import DEFAULT_GEM, GEM_NAMES, GEM_ORDER, REQUIRED_GEMS, valid_gem
from mira_rig_rules import (CHANNELS as RIG_CHANNELS, CAPACITY as RIG_CAPACITY,
                           DEFAULT_ALLOCATION, SKILLS as RIG_SKILLS,
                           valid_allocation, healing_amount, barrier_amount)


ROOT = Path(__file__).resolve().parent
ACTION_PATH = ROOT/'assets/combat/actions.json'
ENEMY_PATH = ROOT/'assets/combat/bestiary.json'
GUEST_PATH = ROOT/'assets/combat/guests.json'
RESULT_PHASES = frozenset(('victory', 'defeat', 'fled'))
PLAYER_ACTIONS = ('attack', 'guard', 'flee')
SUPPORTED_LEARNED_ACTIONS = ('aether_dart',)
ELEMENTAL_EDGE_ACTIONS = ('aqua_edge', 'flame_edge', 'ice_edge')
LUCAN_SKILLS = ('inspire', 'bolster', 'provoke')
LUCAN_BUFF_STATS = {'inspire': 'str', 'bolster': 'def'}
SUPPORTED_SKILL_ACTIONS = ('aether_edge', *ELEMENTAL_EDGE_ACTIONS, *RIG_SKILLS, *LUCAN_SKILLS)
ELEMENTAL_EDGE_ATTEMPTS = ('aqua_edge',)
EPSILON = 1e-10
MAX_ENEMY_RESOURCE = 999999999
PARTY_IDENTIFIERS = frozenset(('player', 'mira', 'lucan', 'rhea', 'edran'))
MAX_PARTY_MEMBERS = 3
MAX_ENEMIES = 4


def _integer(value, minimum=0, maximum=MAX_ENEMY_RESOURCE):
    return type(value) is int and minimum <= value <= maximum


def _number(value, minimum=0, maximum=1000000):
    return (type(value) in (int, float) and math.isfinite(value)
            and minimum <= value <= maximum)


def load_actions(data=None):
    """Validate and copy the supported action catalog and optional element tags.

    Element tags apply the Bestiary response to elemental damage components.
    """
    if data is None:data = json.loads(ACTION_PATH.read_text(encoding='utf-8'))
    if (not isinstance(data, dict) or set(data) != {'version', 'actions'}
            or type(data['version']) is not int or data['version'] != 1
            or not isinstance(data['actions'], dict) or not data['actions']):
        raise ValueError('Invalid battle action catalog')
    fields = {'name', 'kind', 'potency', 'mp_cost', 'duration', 'impact_at', 'animation', 'target'}
    for identifier, action in data['actions'].items():
        expected_fields = fields.copy()
        if isinstance(action, dict):
            expected_fields = (fields | {'weapon_hits'} if action.get('kind') == 'enchant' else
                               fields | {'magical_potency'} if action.get('kind') == 'spellblade' else fields.copy())
            if 'element' in action:expected_fields = expected_fields | {'element'}
            if 'power_requirements' in action:expected_fields |= {'power_requirements'}
            if 'barrier_percent' in action:expected_fields |= {'barrier_percent', 'barrier_turns'}
            if action.get('kind') == 'heal':expected_fields |= {'heal_percent', 'spirit_multiplier'}
        if (not isinstance(identifier, str) or not identifier
                or not isinstance(action, dict)
                or set(action) != expected_fields
                or any(not isinstance(action[key], str) or not action[key].strip()
                       for key in ('name', 'animation'))
                or action['kind'] not in ('physical', 'magical', 'guard', 'flee', 'prepare', 'recover', 'enchant', 'spellblade', 'failed_edge', 'barrier', 'heal', 'buff', 'provoke')
                or action['target'] not in ('opponent', 'all_opponents', 'self', 'none', 'ally', 'all_allies')
                or not _integer(action['mp_cost'], maximum=999999)
                or not _number(action['duration'], .001, 10)
                or not _number(action['impact_at'], 0, action['duration'])
                or not _number(action['potency'])):
            raise ValueError('Invalid battle action')
        if 'power_requirements' in action:
            requirements = action['power_requirements']
            if (identifier not in RIG_SKILLS or not isinstance(requirements, dict)
                    or set(requirements) != set(RIG_CHANNELS)
                    or any(not _integer(value, 0, RIG_CAPACITY) for value in requirements.values())
                    or sum(requirements.values()) > RIG_CAPACITY):
                raise ValueError('Invalid rig power requirements')
        if identifier in RIG_SKILLS:
            rule = RIG_SKILLS[identifier]
            if (action.get('power_requirements') != rule['requirements']
                    or action['kind'] != rule['kind'] or action['mp_cost'] != rule['mp_cost']
                    or action['potency'] != rule['potency']
                    or action.get('barrier_percent') != rule.get('barrier_percent')
                    or action.get('element') != rule.get('element')):
                raise ValueError('Rig action does not match its canonical rules')
        if 'barrier_percent' in action:
            if (identifier not in RIG_SKILLS or not _integer(action['barrier_percent'], 1, 100)
                    or action['barrier_turns'] != 2 or type(action['barrier_turns']) is not int):
                raise ValueError('Invalid rig barrier')
        if 'element' in action:
            from bestiary import ELEMENT_IDS
            if (action['kind'] not in ('physical', 'magical', 'spellblade')
                    or action['kind'] == 'spellblade' and (identifier not in ELEMENTAL_EDGE_ACTIONS
                        or action['element'] != REQUIRED_GEMS[identifier])
                    or not isinstance(action['element'], str)
                    or action['element'] not in ELEMENT_IDS):
                raise ValueError('Invalid battle action element')
        if action['kind'] in ('physical', 'magical', 'spellblade'):
            if (action['potency'] <= 0 or action['target'] not in ('opponent', 'all_opponents')
                    or action['kind'] == 'spellblade' and action['target'] != 'opponent'):
                raise ValueError('Invalid damaging action')
            if action['kind'] == 'spellblade' and not _number(action['magical_potency'], .001):
                raise ValueError('Invalid spellblade component')
        elif action['kind'] == 'enchant':
            if (action['potency'] <= 0 or action['target'] != 'self'
                    or action['animation'] != 'cast'
                    or not _integer(action['weapon_hits'], 1, 999)):
                raise ValueError('Invalid weapon enchantment')
        elif action['kind'] == 'barrier':
            if action['potency'] != 0 or action['target'] != 'self' or 'barrier_percent' not in action:
                raise ValueError('Invalid barrier action')
        elif action['kind'] == 'heal':
            if (identifier != 'repair_pulse' or action['potency'] != 0 or action['target'] != 'ally'
                    or type(action['heal_percent']) is not int or action['heal_percent'] != 15
                    or type(action['spirit_multiplier']) is not int or action['spirit_multiplier'] != 2):
                raise ValueError('Invalid restorative skill')
        elif action['kind'] in ('buff', 'provoke'):
            expected = ('buff', 'all_allies', 5) if identifier in LUCAN_BUFF_STATS else ('provoke', 'all_opponents', 8)
            if (identifier not in LUCAN_SKILLS or action['potency'] != 0
                    or (action['kind'], action['target'], action['mp_cost']) != expected):
                raise ValueError('Invalid Lucan support skill')
        elif (action['potency'] != 0 or action['mp_cost'] != 0
              or action['target'] != ('self' if action['kind'] in ('guard', 'prepare', 'recover', 'failed_edge') else 'none')):
            raise ValueError('Invalid utility action')
    if not set(PLAYER_ACTIONS+SUPPORTED_LEARNED_ACTIONS+SUPPORTED_SKILL_ACTIONS) <= set(data['actions']):
        raise ValueError('Missing player battle action')
    return deepcopy(data['actions'])


def load_enemies(actions, data=None):
    """Validate the Bestiary and compile fixed encounters plus MQ02 at level one.

    Level-derived definitions require ``BattleModel.from_bestiary`` so a caller
    cannot accidentally fight one at an unspecified level. MQ02's Tusker has
    an explicit level-one binding for its established story constructor.
    """
    from bestiary import FIXED_FIELDS, build_enemy, load_bestiary
    catalog = load_bestiary(data, actions=actions)
    enemies = {identifier: deepcopy(enemy)
            for identifier, enemy in catalog['enemies'].items()
            if set(enemy) == FIXED_FIELDS}
    # MQ02 is an explicitly level-one authored encounter. Retain its established
    # constructor API while compiling its stats from the canonical template.
    if 'ridgeback_tusker' in catalog['enemies'] and 'ridgeback_tusker' not in enemies:
        enemies['ridgeback_tusker'] = build_enemy('ridgeback_tusker', 1,
            data=catalog, actions=actions)['combat']
    return enemies


def load_guests(actions, data=None):
    """A guest owns a fixed combat profile, not the player's saved growth."""
    if data is None:data = json.loads(GUEST_PATH.read_text(encoding='utf-8'))
    if (not isinstance(data, dict) or set(data) != {'version', 'guests'}
            or type(data['version']) is not int or data['version'] != 1
            or not isinstance(data['guests'], dict) or not data['guests']):
        raise ValueError('Invalid guest catalog')
    for identifier, guest in data['guests'].items():
        if (not isinstance(identifier, str) or not identifier
                or identifier in ('player', 'enemy') or not isinstance(guest, dict)
                or set(guest) != {'name', 'attributes', 'attack'}
                or not isinstance(guest['name'], str) or not guest['name'].strip()
                or not isinstance(guest['attributes'], dict)
                or set(guest['attributes']) != set(ATTRIBUTE_IDS)
                or any(not _integer(value, 1 if key == 'hp' else 0, ATTRIBUTE_CAPS[key])
                       for key, value in guest['attributes'].items())
                or not isinstance(guest['attack'], str) or guest['attack'] not in actions
                or actions[guest['attack']]['kind'] not in ('physical', 'magical')):
            raise ValueError('Invalid guest definition')
    return deepcopy(data['guests'])




def _party_snapshot(members, actions):
    """Copy a saved active lineup without refilling anyone's resources."""
    if (not isinstance(members, (tuple, list))
            or not 1 <= len(members) <= MAX_PARTY_MEMBERS):
        raise ValueError('A battle requires one to three party members')
    copied = []
    used = set()
    fields = {'identifier', 'name', 'attributes', 'hp', 'mp', 'attack'}
    for member in members:
        if (not isinstance(member, dict) or set(member) != fields
                or not isinstance(member['identifier'], str)
                or member['identifier'] not in PARTY_IDENTIFIERS
                or member['identifier'] in used
                or not isinstance(member['name'], str) or not member['name'].strip()
                or not isinstance(member['attributes'], dict)
                or set(member['attributes']) != set(ATTRIBUTE_IDS)
                or any(not _integer(value, 1 if key == 'hp' else 0, ATTRIBUTE_CAPS[key])
                       for key, value in member['attributes'].items())
                or not _integer(member['hp'], 0, member['attributes']['hp'])
                or not _integer(member['mp'], 0, member['attributes']['mp'])
                or member['attack'] not in ('attack', 'bolt_shot')
                or member['attack'] not in actions):
            raise ValueError('Invalid battle party member')
        used.add(member['identifier'])
        copied.append(deepcopy(member))
    if 'player' not in used:raise ValueError('The battle party requires Caelan')
    return copied


@dataclass
class Combatant:
    identifier: str
    name: str
    attributes: dict
    hp: int
    mp: int
    atb: float = 0.0
    guarded: bool = False
    aether_edge_hits: int = 0
    barrier: int = 0
    barrier_turns: int = 0
    buffs: dict = field(default_factory=dict)
    statuses: StatusBook = field(default_factory=StatusBook, repr=False, compare=False)
    staggered_since_turn: bool = False

    def value(self, identifier):
        legacy = (skill for skill, turns in self.buffs.items() if turns > 0)
        return effective_primary_rating(identifier, self.attributes[identifier],
                                        self.statuses, set(legacy))

    @property
    def max_hp(self):return self.value('hp')

    @property
    def max_mp(self):return self.value('mp')




@dataclass
class BattleAction:
    actor: str
    action: str
    target: str | None
    name: str
    kind: str
    animation: str
    duration: float
    impact_at: float
    elapsed: float = 0.0
    damage: int = 0
    resolved: bool = False
    active_gem: str | None = None
    choreography: str | None = None
    weapon_equipped: bool = False
    targets: tuple[str, ...] = ()
    rig_allocation: dict | None = None
    barrier_granted: bool = False
    element: str | None = None
    channel_from: str | None = None
    channel_to: str | None = None
    refreshed_buffs: tuple = ()
    reaction: bool = False
    counterattack_percent: int | float = 0
    stagger_checked: tuple[str, ...] = ()
    mp_spent: int = 0
    potency_percent: int = 100
    hp_damage_total: int = 0
    reflected_from: str | None = None
    status_source_checks: tuple = ()


@dataclass
class EnemyState:
    """Independent action selection and prepared spell state for one opponent."""
    behavior: dict | None = None
    style: str | None = None
    preparations: dict | None = None
    prepared_action: str | None = None
    target_index: int = 0
    action_index: int = 0
    telegraphed_target: str | None = None
    design: dict | None = None
    response_actions: int = 0
    vulnerable: bool = False
    channeling: dict | None = None
    element: str | None = None
    turns: int = 0
    shifted_at: int = -1
    provoked_by: str | None = None
    provoke_turns: int = 0


def _primary_enemy_state(field):
    """Keep the established single-opponent attributes as first-enemy aliases."""
    return property(lambda self: getattr(self._enemy_states['enemy'], field),
                    lambda self, value: setattr(self._enemy_states['enemy'], field, value))


class BattleModel:
    """Player-commanded party against up to four independently acting enemies.

    ``player`` remains Caelan for save settlement and existing callers. Commands
    default to ``active_player``; any living, full-gauge member can be selected
    while the model waits. Supplied party profiles and resources are copied;
    the caller settles their persistent state when the encounter ends.
    """

    _enemy_behavior = _primary_enemy_state('behavior')
    _enemy_style = _primary_enemy_state('style')
    _enemy_preparations = _primary_enemy_state('preparations')
    _enemy_prepared_action = _primary_enemy_state('prepared_action')
    _enemy_target_index = _primary_enemy_state('target_index')
    _enemy_action_index = _primary_enemy_state('action_index')
    telegraphed_target = _primary_enemy_state('telegraphed_target')
    vespermaw_element = _primary_enemy_state('element')
    vespermaw_turns = _primary_enemy_state('turns')

    @property
    def vespermaw_channeling(self):
        return (not self.ended and self.current_action is not None
                and self.current_action.kind == 'channel')

    def _install_channeling(self, identifier, record):
        config = record['metadata'].get('elemental_channeling')
        if config is None:return
        state = self._enemy_states[identifier]
        state.channeling = deepcopy(config)
        state.element = config['cycle'][0]
        # A scene-local presentation event, never a selectable combat ability.
        self.actions['vespermaw_attune'] = {
            'name':'Elemental Confluence', 'kind':'channel', 'animation':'channel',
            'duration':config['duration_ms']/1000, 'impact_at':config['commit_ms']/1000,
            'target':'self', 'mp_cost':0, 'potency':0}

    @staticmethod
    def _prepared_spells(record, actions):
        if record['metadata'].get('combat_pending'):
            raise ValueError('Bestiary enemy combat implementation is pending')
        if record['metadata']['presentation_pending']:
            raise ValueError('Bestiary enemy presentation is pending')
        design = record['metadata'].get('combat_design')
        designed = design is not None and design['status'] == 'ready'
        if (record['fighting_style'] not in (None, 'standard_attacks',
                                            'physical_magical_alternation', 'magical_offense')
                and not ((designed or record['id'] == 'ridgeback_tusker')
                         and record['fighting_style'] == 'telegraphed_windup')):
            raise ValueError('Unsupported Bestiary fighting style')
        behavior = record['behavior']
        if behavior is not None and behavior['targeting'] != 'cycle_living_party':
            raise ValueError('Unsupported Bestiary targeting')
        preparations = {}
        if designed:
            preparations[design['windup']['prepare_action']] = design['windup']['attack_action']
        if record['fighting_style'] == 'magical_offense':
            for index, identifier in enumerate(behavior['sequence']):
                action = actions[identifier]
                if action['kind'] == 'prepare':
                    if index+1 >= len(behavior['sequence']):
                        raise ValueError('Magical preparation requires a following spell')
                    spell = behavior['sequence'][index+1]
                    if (actions[spell]['kind'] != 'magical' or not actions[spell]['mp_cost']
                            or preparations.get(identifier, spell) != spell):
                        raise ValueError('Magical preparation requires one paid spell')
                    preparations[identifier] = spell
                elif action['kind'] != 'magical' and identifier != behavior['fallback']:
                    raise ValueError('Magical offense requires damaging spells')
        return preparations

    @classmethod
    def from_bestiary(cls, player_attributes, enemy_id, level, *,
                      bestiary_data=None, **options):
        """Create a level-specific encounter without settling XP or saved state.

        Bestiary planning metadata stays inert. Only supported behavior and the
        compiled combat profile are installed in this battle's private copies.
        """
        from bestiary import build_enemy
        if 'enemy_data' in options:
            raise ValueError('Use bestiary_data for Bestiary encounters')
        actions = load_actions(options.get('action_data'))
        record = build_enemy(enemy_id, level, data=bestiary_data, actions=actions)
        preparations = cls._prepared_spells(record, actions)
        # The Tusker retains MQ02's authored targeting and forced Guard lesson.
        behavior = None if enemy_id == 'ridgeback_tusker' else record['behavior']
        model = cls(player_attributes, enemy_id=enemy_id,
                    enemy_data={'version': 1, 'enemies': {enemy_id: record['combat']}},
                    **options)
        model.enemy_bestiary_record = deepcopy(record)
        model.enemy_bestiary_id = record['id']
        model.enemy_level = record['level']
        model.enemy_xp_reward = record['xp_reward']
        model.enemy_sprite_id = record['presentation']['sprite_id']
        model.enemy_action_aliases = deepcopy(record['presentation']['action_aliases'])
        model._enemy_behavior = deepcopy(behavior)
        model._enemy_style = record['fighting_style']
        model._enemy_preparations = preparations
        model._enemy_states['enemy'].design = deepcopy(record['metadata'].get('combat_design'))
        model.enemy_records['enemy'] = model.enemy_bestiary_record
        model._install_channeling('enemy', record)
        return model

    @classmethod
    def from_bestiary_group(cls, player_attributes, members, *, bestiary_data=None,
                            initial_atb=True, initial_atb_seed=None, **options):
        """Build a fixed one-to-four-opponent formation at explicit levels.

        The formation is copied before battle. Initial ATB rolls are independent
        per participant; a dedicated seed can preserve the encounter handoff
        without coupling opening readiness to later damage variance.
        """
        from bestiary import build_enemy
        if (not isinstance(members, (tuple, list)) or not 1 <= len(members) <= MAX_ENEMIES
                or type(initial_atb) is not bool
                or initial_atb_seed is not None and not _integer(initial_atb_seed, maximum=2**63-1)
                or any(key in options for key in ('enemy_id', 'enemy_data'))
                or options.get('spellblade_tutorial', False)):
            raise ValueError('Invalid Bestiary formation')
        if options.get('aqua_edge_tutorial', False) and list(members) != [
                {'enemy_id': 'cave_bat', 'level': 2}, {'enemy_id': 'cave_bat', 'level': 2}]:
            raise ValueError('Aqua Edge lesson requires its two level-two Cave Bats')
        actions = load_actions(options.get('action_data'))
        records = []
        for member in members:
            if not isinstance(member, dict) or set(member) != {'enemy_id', 'level'}:
                raise ValueError('Invalid Bestiary formation member')
            record = build_enemy(member['enemy_id'], member['level'], data=bestiary_data,
                                 actions=actions)
            cls._prepared_spells(record, actions)
            records.append(record)
        if any(record['metadata'].get('combat_design', {}).get('status') == 'ready'
               and record['metadata']['combat_design']['encounter']['formation_size'] != len(records)
               for record in records):
            raise ValueError('Story boss requires its authored solo formation')
        first = records[0]
        model = cls.from_bestiary(player_attributes, first['id'], first['level'],
                                  bestiary_data=bestiary_data, **options)
        enemies = [model.enemy]
        for index, record in enumerate(records[1:], 2):
            identifier = 'enemy_'+str(index)
            definition = deepcopy(record['combat'])
            attributes = definition['attributes']
            enemies.append(Combatant(identifier, definition['name'], dict(attributes),
                                     attributes['hp'], attributes['mp']))
            model.enemy_definitions[identifier] = definition
            model.enemy_records[identifier] = deepcopy(record)
            model._enemy_states[identifier] = EnemyState(
                behavior=None if record['id'] == 'ridgeback_tusker' else deepcopy(record['behavior']),
                style=record['fighting_style'],
                preparations=cls._prepared_spells(record, actions),
                design=deepcopy(record['metadata'].get('combat_design')),
                target_index=(index-1) % len(model.party))
            model._install_channeling(identifier, record)
        model.enemies = tuple(enemies)
        model.enemy_xp_reward = sum(record['xp_reward'] or 0 for record in records)
        drops = {}
        for record in records:
            for item, quantity in record['combat']['rewards']['drops'].items():
                drops[item] = drops.get(item, 0)+quantity
        model.encounter_rewards = {'drops': drops}
        if initial_atb:
            generator = model.randomize_initial_atb(initial_atb_seed)
            offset = generator.randint(0, len(model.party)-1)
            for index, enemy in enumerate(model.enemies):
                model._enemy_states[enemy.identifier].target_index = (offset+index) % len(model.party)
        model.message = ('Enemies approach!' if len(model.enemies) > 1
                         else model.enemy.name+' approaches!')
        return model

    def __init__(self, player_attributes, learned_abilities=(), rng=None, enemy_id='bat',
                 *, guest_id=None, weapon_equipped=False, action_data=None,
                 enemy_data=None, guest_data=None,
                 guest_abilities=None, spellblade_tutorial=False, aqua_edge_tutorial=False,
                 elemental_tutorial=False,
                 active_gem=DEFAULT_GEM, owned_gems=GEM_ORDER, party_members=None, initial_atb=False,
                 initial_atb_seed=None, rig_allocation=None,
                 random_outcomes=False, party_levels=None, party_outcome_capabilities=None,
                 status_sources_enabled=False):
        if (type(initial_atb) is not bool or initial_atb_seed is not None
                and not _integer(initial_atb_seed, maximum=2**63-1)):
            raise ValueError('Invalid initial ATB configuration')
        if (type(elemental_tutorial) is not bool
                or elemental_tutorial and enemy_id not in ('embravyr', 'nivareth')):
            raise ValueError('Invalid elemental teaching encounter')
        self.elemental_tutorial = elemental_tutorial
        self.actions = load_actions(action_data)
        self.item_counts = None
        self.item_spent = {}
        self.item_definitions = {}
        rig_allocation = DEFAULT_ALLOCATION if rig_allocation is None else rig_allocation
        if not valid_allocation(rig_allocation):raise ValueError('Invalid rig allocation')
        self._rig_allocation = dict(rig_allocation)
        self.rig_skill_uses = {}
        self.rig_healing = {}
        self.restorative_skills = {}
        enemies = load_enemies(self.actions, enemy_data)
        if not isinstance(enemy_id, str) or enemy_id not in enemies:
            raise ValueError('Unknown battle enemy')
        if (not isinstance(learned_abilities, (tuple, list, set, frozenset))
                or any(not isinstance(identifier, str) for identifier in learned_abilities)):
            raise ValueError('Invalid learned abilities')
        if type(weapon_equipped) is not bool:raise ValueError('Invalid weapon equipment state')
        self.weapon_equipped = weapon_equipped
        if not valid_gem(active_gem):raise ValueError('Invalid active gem')
        if owned_gems is None:owned_gems = GEM_ORDER
        if (not isinstance(owned_gems, (tuple, list))
                or any(not valid_gem(gem) for gem in owned_gems)
                or len(set(owned_gems)) != len(owned_gems)
                or owned_gems and active_gem not in owned_gems):
            raise ValueError('Invalid owned gems')
        self.owned_gems = tuple(gem for gem in GEM_ORDER if gem in owned_gems)
        self.active_gem = active_gem
        # Presentation-only selector motion. Readiness cancels unfinished
        # motion; commands always use the last committed focus without delay.
        self.gear_settling = False
        values = {key: player_attributes.value(key) for key in ATTRIBUTE_IDS}
        if any(not _integer(value, 1 if key == 'hp' else 0, ATTRIBUTE_CAPS[key])
               for key, value in values.items()):
            raise ValueError('Invalid player battle attributes')
        hp, mp = player_attributes.current_hp, player_attributes.current_mp
        if not _integer(hp, 0, values['hp']) or not _integer(mp, 0, values['mp']):
            raise ValueError('Invalid player battle resources')
        name = getattr(player_attributes, 'name', 'Caelan')
        if not isinstance(name, str) or not name.strip():raise ValueError('Invalid player name')
        self.player = Combatant('player', name, dict(values), hp, mp)
        self.guest_definitions = {}
        members = [self.player]
        if party_members is not None:
            if guest_id is not None:raise ValueError('Supply a party or a legacy guest, not both')
            profiles = _party_snapshot(party_members, self.actions)
            members = []
            for profile in profiles:
                identifier = profile['identifier']
                member = Combatant(identifier, profile['name'], profile['attributes'],
                                   profile['hp'], profile['mp'])
                members.append(member)
                if identifier == 'player':self.player = member
                else:
                    self.guest_definitions[identifier] = {
                        key: profile[key] for key in ('name', 'attributes', 'attack')}
            if guest_data is not None:load_guests(self.actions, guest_data)
        elif guest_id is not None:
            guests = load_guests(self.actions, guest_data)
            if not isinstance(guest_id, str) or guest_id not in guests:
                raise ValueError('Unknown battle guest')
            guest = guests[guest_id]
            members.append(Combatant(guest_id, guest['name'], dict(guest['attributes']),
                                     guest['attributes']['hp'], guest['attributes']['mp']))
            self.guest_definitions[guest_id] = guest
        elif guest_data is not None:
            # An explicitly supplied catalog must be valid even without a guest.
            load_guests(self.actions, guest_data)
        self.party = tuple(members)
        if type(random_outcomes) is not bool:
            raise ValueError('Random outcomes flag must be boolean')
        levels = {} if party_levels is None else party_levels
        if (not isinstance(levels, dict)
                or not set(levels) <= {member.identifier for member in self.party}
                or any(not _integer(value, 1, 100) for value in levels.values())):
            raise ValueError('Invalid party combat levels')
        self.party_levels = {member.identifier: levels.get(member.identifier, 1)
                             for member in self.party}
        equipped = {} if party_outcome_capabilities is None else party_outcome_capabilities
        if (not isinstance(equipped, dict)
                or not set(equipped) <= set(self.party_levels)
                or any(not isinstance(values, (list, tuple, set, frozenset))
                       or any(not isinstance(value, str) or value not in CAPABILITIES for value in values)
                       for values in equipped.values())):
            raise ValueError('Invalid party outcome capabilities')
        self.party_outcome_capabilities = {key: frozenset(values) for key, values in equipped.items()}
        if type(status_sources_enabled) is not bool or status_sources_enabled and not random_outcomes:
            raise ValueError('Authored status sources require live random outcomes')
        self.status_sources = load_status_sources(self.actions) if status_sources_enabled else ()
        self.random_outcomes = random_outcomes
        self.outcome_profiles = load_outcome_profiles() if random_outcomes else None
        self.guest_abilities = self._guest_ability_map(guest_abilities)
        self._active_actor = 'player'
        self._enemy_states = {'enemy': EnemyState(preparations={})}
        self.enemy_id = enemy_id
        self.enemy_bestiary_id = None
        self.enemy_bestiary_record = None
        self.enemy_level = self.enemy_xp_reward = None
        self.enemy_sprite_id = enemy_id
        self.enemy_action_aliases = {}
        self._enemy_behavior = None
        self._enemy_style = None
        self._enemy_preparations = {}
        self._enemy_prepared_action = None
        self._enemy_target_index = 0
        self.enemy_definition = deepcopy(enemies[enemy_id])
        enemy = self.enemy_definition
        self.enemy = Combatant('enemy', enemy['name'], dict(enemy['attributes']),
                               enemy['attributes']['hp'], enemy['attributes']['mp'])
        self.enemies = (self.enemy,)
        self.enemy_definitions = {'enemy': self.enemy_definition}
        self.enemy_records = {'enemy': None}
        if enemy_id == 'ridgeback_tusker' and enemy_data is None:
            from bestiary import build_enemy
            record = build_enemy(enemy_id, 1, actions=self.actions)
            self.enemy_bestiary_id = enemy_id
            self.enemy_bestiary_record = self.enemy_records['enemy'] = record
            self.enemy_level, self.enemy_xp_reward = record['level'], record['xp_reward']
            self._enemy_style = record['fighting_style']
        self.encounter_rewards = deepcopy(enemy['rewards'])
        self.initial_atb_values = {}
        self.selected_target = 'enemy'
        self.learned_abilities = frozenset(learned_abilities)
        self.rng = random.Random() if rng is None else rng
        if not callable(getattr(self.rng, 'randint', None)):
            raise TypeError('Battle RNG must expose randint')
        if random_outcomes and not callable(getattr(self.rng, 'random', None)):
            raise TypeError('Random outcomes require battle RNG random()')
        self.phase = 'charging' if any(member.hp for member in self.party) else 'defeat'
        self.current_action = self.last_action = None
        self._counter_queue = []
        self.events = []
        self.message = 'A Bat approaches!' if enemy_id == 'bat' else self.enemy.name+' approaches!'
        self._pending_outcome = None
        self._enemy_action_index = 0
        self.telegraphed_target = None
        if type(spellblade_tutorial) is not bool:raise ValueError('Invalid spellblade tutorial state')
        if type(aqua_edge_tutorial) is not bool:raise ValueError('Invalid Aqua Edge tutorial state')
        if aqua_edge_tutorial and (spellblade_tutorial or enemy_id != 'cave_bat'
                                   or not weapon_equipped or not self.player.hp
                                   or 'water' not in self.owned_gems or active_gem != 'water'):
            raise ValueError('Aqua Edge lesson requires conscious armed Caelan and Blue gem')
        if spellblade_tutorial and (enemy_id != 'ridgeback_tusker'
                                   or self.combatant('mira') is None or not weapon_equipped
                                   or 'water' not in self.owned_gems):
            raise ValueError('Spellblade lesson requires the armed mill party')
        self.spellblade_stage = ('opening' if spellblade_tutorial and
                                'aether_edge' not in self.learned_abilities else None)
        if self.spellblade_guided and self.player.mp < self.actions['aether_edge']['mp_cost']:
            raise ValueError('The mill lesson requires preparation for Aether Edge')
        self.aether_edge_discovered = False
        self.aqua_edge_stage = (('complete' if 'aqua_edge' in self.learned_abilities else 'attempt')
                                if aqua_edge_tutorial else None)
        self.aqua_edge_discovered = False
        if initial_atb and not self.spellblade_guided:self.randomize_initial_atb(initial_atb_seed)
        if self.spellblade_guided:self.enemy.atb = 1.
        if self.phase == 'defeat':self._result('defeat')

    def randomize_initial_atb(self, seed=None):
        """Roll each living participant once, independently, in [0, 0.5]."""
        if seed is not None and not _integer(seed, maximum=2**63-1):
            raise ValueError('Invalid initial ATB seed')
        generator = random.Random(seed) if seed is not None else self.rng
        self.initial_atb_values = {}
        for actor in (*self.party, *self.enemies):
            value = (generator.random()*.5 if callable(getattr(generator, 'random', None))
                     else generator.randint(0, 500000)/1000000)
            alive = bool(actor.hp)
            actor.atb = value if alive else 0.
            self.initial_atb_values[actor.identifier] = actor.atb
        return generator

    @property
    def spellblade_guided(self):
        return self.spellblade_stage not in (None, 'complete')

    @property
    def aqua_edge_guided(self):
        return self.aqua_edge_stage not in (None, 'complete')

    @property
    def lesson_guided(self):
        return self.spellblade_guided or self.aqua_edge_guided

    @property
    def waiting_for_player(self):return self.phase == 'ready'

    @property
    def ended(self):return self.phase in RESULT_PHASES

    def interactable_reason(self, actor_id):
        """Configuration is preparation during actual gauge charging only.

        ATB resets when an action starts, so a sub-full gauge alone cannot
        authorize editing. Menus and all action playback freeze preparation.
        """
        actor = self._party_actor(actor_id)
        if actor is None:return 'This character is not in the combat party.'
        if not actor.hp:return actor.name+' is incapacitated.'
        if 'jammed' in actor.statuses:return 'Configuration is jammed.'
        if self._turn_prevented(actor):return 'Character cannot act.'
        if self.ended:return 'The battle has ended.'
        if actor.atb+EPSILON >= 1:return actor.name+' is ready; configuration is locked.'
        if self.phase != 'charging' or self.current_action is not None:
            return 'Wait for ATB charging to resume.'
        return ''

    @property
    def gear_available(self):
        """A settled gem can change only inside Caelan's charging window."""
        return bool(self.weapon_equipped and not self.interactable_reason('player'))

    @property
    def gear_busy(self):
        return bool(self.gear_settling or not self.gear_available)

    def set_active_gem(self, gem):
        """Commit a settled focus without spending MP, ATB, or teaching skills.

        A late animation callback cannot bypass the charging-window cutoff.
        Settling never extends that cutoff or delays an already ready turn.
        """
        if (not valid_gem(gem) or gem not in self.owned_gems or not self.gear_available
                or self.lesson_guided and gem != 'water'):return False
        self.active_gem = gem
        return True

    @staticmethod
    def atb_rate(combatant):
        rate = .12+.004*combatant.value('speed')
        return rate*atb_status_multiplier(combatant.statuses)

    def combatant(self, identifier):
        return next((member for member in (*self.party,
                                           *getattr(self, 'enemies', ()))
                     if member.identifier == identifier), None)

    def is_enemy(self, identifier):
        return any(enemy.identifier == identifier for enemy in self.enemies)

    @property
    def living_enemies(self):return tuple(enemy for enemy in self.enemies if enemy.hp)

    @property
    def enemy_telegraphs(self):
        return {identifier: state.telegraphed_target
                for identifier, state in self._enemy_states.items()
                if state.telegraphed_target is not None}

    @property
    def enemy_prepared_actions(self):
        return {identifier: state.prepared_action
                for identifier, state in self._enemy_states.items()
                if state.prepared_action is not None}

    @property
    def enemy_recovery_states(self):
        return {identifier: state.design['recovery']['damage_taken_multiplier']
                for identifier, state in self._enemy_states.items()
                if state.design is not None and state.vulnerable}

    @property
    def enemy_provocations(self):
        return {identifier: {'target': state.provoked_by, 'turns': state.provoke_turns}
                for identifier, state in self._enemy_states.items()
                if state.provoked_by is not None and state.provoke_turns > 0}

    @property
    def flee_allowed(self):
        return not any(state.design is not None
                       and not state.design['encounter'].get('flee_allowed', False)
                       for state in self._enemy_states.values())

    def enemy_record(self, identifier='enemy'):
        return self.enemy_records.get(identifier)

    def enemy_definition_for(self, identifier='enemy'):
        return self.enemy_definitions.get(identifier)

    def enemy_sprite_id_for(self, identifier='enemy'):
        if identifier == 'enemy':return self.enemy_sprite_id
        record = self.enemy_records.get(identifier)
        return record['presentation']['sprite_id'] if record is not None else None

    def enemy_action_aliases_for(self, identifier='enemy'):
        if identifier == 'enemy':return self.enemy_action_aliases
        record = self.enemy_records.get(identifier)
        return record['presentation']['action_aliases'] if record is not None else {}

    def enemy_sprite(self, identifier='enemy'):
        return self.enemy_sprite_id_for(identifier)

    def select_target(self, identifier):
        target = self.combatant(identifier)
        if not self.is_enemy(identifier) or target is None or not target.hp:return False
        self.selected_target = identifier
        return True

    def _living_target(self, preferred=None):
        target = self.combatant(preferred or self.selected_target)
        if target is not None and self.is_enemy(target.identifier) and target.hp:
            return target.identifier
        return self.living_enemies[0].identifier if self.living_enemies else None



    def _guest_ability_map(self, supplied):
        if supplied is None:
            return {member.identifier: starting_abilities(member.identifier)
                    for member in self.party if member.identifier != 'player'}
        if (not isinstance(supplied, dict)
                or any(not isinstance(owner, str) or not owner
                       or not isinstance(known, (tuple, list, set, frozenset))
                       or any(not isinstance(key, str) or not key for key in known)
                       for owner, known in supplied.items())):
            raise ValueError('Invalid guest abilities')
        return {owner: frozenset(known) for owner, known in supplied.items()}


    @property
    def active_player(self):
        return self.combatant(self._active_actor)

    @property
    def ready_actor(self):
        return self._active_actor if self.waiting_for_player else None

    @property
    def ready_members(self):
        return tuple(member.identifier for member in self.party
                     if member.hp and not self._turn_prevented(member) and member.atb+EPSILON >= 1
                     and (not self.lesson_guided or member.identifier == 'player'))

    def select_ready(self, identifier):
        if (not self.waiting_for_player or not isinstance(identifier, str)
                or identifier not in self.ready_members):return False
        self._active_actor = identifier
        provoker=self._status_provoker(self.combatant(identifier))
        if provoker is not None:self.selected_target=provoker.identifier
        return True

    def _party_actor(self, actor_id=None):
        if actor_id is None:actor_id = self._active_actor
        return next((member for member in self.party if member.identifier == actor_id), None)

    @property
    def rig_allocation(self):return dict(self._rig_allocation)

    def rig_reason(self):
        mira = self._party_actor('mira')
        if mira is None:return 'Mira is not in the combat party.'
        if not mira.hp:return 'Mira is incapacitated.'
        if self.ended:return 'The battle has ended.'
        if self.lesson_guided:return 'Finish the guided action first.'
        return self.interactable_reason('mira')

    def set_rig_allocation(self, allocation):
        if not valid_allocation(allocation) or self.rig_reason():return False
        self._rig_allocation = dict(allocation)
        return True

    def _repair_reason(self, target_id):
        if target_id is None:
            return '' if any(member.hp and member.hp < member.max_hp for member in self.party) else 'No injured living ally.'
        target = self._party_actor(target_id)
        if target is None:return 'Choose an active party member.'
        if not target.hp:return 'Repair Pulse cannot revive a KO character.'
        if target.hp >= target.max_hp:return 'HP is already full.'
        return ''

    def available_actions(self, actor_id=None):
        actor = self._party_actor(actor_id)
        if actor is None:return []
        if actor.identifier != 'player':return list(PLAYER_ACTIONS)+self.skill_actions(actor.identifier)
        return list(PLAYER_ACTIONS)+[key for key in SUPPORTED_LEARNED_ACTIONS
                                    if key in self.learned_abilities]+self.skill_actions(actor.identifier)

    def skill_actions(self, actor_id=None):
        """Implemented skills owned by this party member."""
        actor = self._party_actor(actor_id)
        if actor is None:return []
        if actor.identifier == 'player':
            if self.spellblade_stage == 'first_edge' or self.aqua_edge_guided:
                return ['aqua_edge']
            # Focus ownership never grants the corresponding technique.
            return [key for key in ('aether_edge', *REQUIRED_GEMS)
                    if key in self.learned_abilities and key in self.actions
                    and self.actions[key]['kind'] != 'failed_edge']
        if actor.identifier == 'mira':
            return [key for key in RIG_SKILLS if key in self.guest_abilities.get('mira', ())]
        if actor.identifier == 'lucan':
            return [key for key in LUCAN_SKILLS if key in self.guest_abilities.get('lucan', ())]
        return []

    def command_actions(self, actor_id=None):
        """Root commands include the Skills submenu, never a synthetic action."""
        actor = self._party_actor(actor_id)
        if actor is None:return []
        spells = [key for key in SUPPORTED_LEARNED_ACTIONS
                  if actor.identifier == 'player' and key in self.learned_abilities]
        return ['attack', 'skills']+(['items'] if self.item_counts is not None else [])+['guard', 'flee']+spells

    def command_reason(self, identifier, actor_id=None):
        if identifier == 'items':
            if self.item_counts is None:return 'Items are unavailable.'
            if self.lesson_guided:return 'Finish the guided action first.'
            if not self.waiting_for_player:return 'Wait until a character is ready.'
            if not any(self.item_counts.get(key, 0) for key in self.item_definitions):return 'No items carried.'
            return ''
        if identifier != 'skills':return self.action_reason(identifier, actor_id)
        actor = self._party_actor(actor_id)
        if actor is None:return 'This action is not available.'
        if self.spellblade_guided:
            if actor.identifier != 'player':return 'Mira is covering Caelan.'
            if self.spellblade_stage != 'first_edge':
                return 'Guard against the charge first.'
        if self.aqua_edge_guided and actor.identifier != 'player':return 'Mira is covering Caelan.'
        if (self.phase != 'ready' or not actor.hp
                or self._turn_prevented(actor) or actor.atb+EPSILON < 1):return actor.name+' is not ready.'
        if actor.identifier == 'player' and not self.weapon_equipped:
            return 'Requires a weapon.'
        if not self.skill_actions(actor.identifier):return 'No skills learned.'
        return ''

    def _action_id(self, command, actor):
        if command == 'attack' and actor.identifier in self.guest_definitions:
            return self.guest_definitions[actor.identifier]['attack']
        return command

    def action_reason(self, identifier, actor_id=None, target_id=None):
        actor = self._party_actor(actor_id)
        if (actor is None or not isinstance(identifier, str)
                or identifier not in self.available_actions(actor.identifier)):
            return 'This action is not available.'
        if identifier == 'flee' and not self.flee_allowed:
            return 'Cannot flee this boss battle.'
        if self.aqua_edge_guided and actor.identifier != 'player':return 'Mira is covering Caelan.'
        if (self.phase != 'ready' or not actor.hp
                or self._turn_prevented(actor) or actor.atb+EPSILON < 1):return actor.name+' is not ready.'
        if self.spellblade_guided:
            if actor.identifier != 'player':return 'Mira is covering Caelan.'
            expected = ('guard',) if self.spellblade_stage == 'guard' else ELEMENTAL_EDGE_ATTEMPTS
            if identifier not in expected:
                return ('Guard against the charge first.' if self.spellblade_stage == 'guard'
                        else 'Choose a focus from Skills.')
        if (actor.identifier == 'player' and identifier in ('aether_edge', *REQUIRED_GEMS)
                and not self.weapon_equipped):
            return 'Requires a weapon.'
        if actor.identifier == 'player' and identifier in REQUIRED_GEMS:
            gem = REQUIRED_GEMS[identifier]
            if gem not in self.owned_gems:return 'Requires the '+GEM_NAMES[gem]+' gem.'
            if self.active_gem != gem:return 'Requires the '+GEM_NAMES[gem]+' gem.'
        action_id = self._action_id(identifier,actor)
        record = self.actions[action_id]
        if self._silenced_action(actor,action_id):return 'Silenced: magicks are unavailable.'
        if identifier=='guard' and 'guardbreak' in actor.statuses:return 'Guard is broken.'
        provoker = self._status_provoker(actor)
        if (provoker is not None and record['target']=='opponent'
                and target_id is not None and target_id!=provoker.identifier):
            return 'Provoked: target '+provoker.name+'.'
        if identifier == 'provoke' and all(self._provoke_immune(enemy.identifier)
                                           for enemy in self.living_enemies):
            return 'Minibosses and bosses are immune to Provoke.'
        if identifier in RIG_SKILLS:
            requirements = self.actions[identifier]['power_requirements']
            missing = [key.title()+' '+str(amount)+' (currently '+str(self._rig_allocation[key])+')'
                       for key, amount in requirements.items() if self._rig_allocation[key] < amount]
            if missing:return 'Requires '+', '.join(missing)+'.'
            if identifier == 'repair_pulse':
                reason = self._repair_reason(target_id)
                if reason:return reason
        if self.aqua_edge_guided and identifier != 'aqua_edge':
            return 'Try Aqua Edge from Skills.'
        if actor.mp < self.action_mp_cost(identifier, actor.identifier):
            return 'Not enough MP.'
        return ''

    def action_mp_cost(self, identifier, actor_id=None):
        """Use one effective cost for eligibility, display, preparation and spend."""
        actor = self.combatant(actor_id) if actor_id is not None else self._party_actor()
        if actor is not None and actor.identifier == 'player':
            if self.elemental_tutorial and identifier in ELEMENTAL_EDGE_ACTIONS:return 0
            if identifier == 'aqua_edge' and (self.aqua_edge_stage is not None
                                             or self.spellblade_stage == 'first_edge'):return 0
        action_id = self._action_id(identifier,actor) if actor is not None and not self.is_enemy(actor.identifier) else identifier
        base = self.actions[action_id]['mp_cost']
        factor = 100
        if actor is not None:
            factor += 50*('curse' in actor.statuses)-50*('clarity' in actor.statuses)
        return round_half_up(Fraction(base*factor,100))

    @staticmethod
    def _healing_received_percent(target):
        return 50 if 'wither' in target.statuses else 100

    def choose_action(self, identifier, actor_id=None, target_id=None, *, target=None):
        if target is not None:
            if target_id is not None and target_id != target:return False
            target_id = target
        if self.action_reason(identifier, actor_id, target_id):return False
        actor = self._party_actor(actor_id)
        self._active_actor = actor.identifier
        action = ('aqua_edge_attempt' if actor.identifier == 'player' and
                  self.spellblade_stage == 'first_edge' and identifier == 'aqua_edge'
                  else self._action_id(identifier, actor))
        if self.actions[action]['target'] == 'opponent':
            provoker = self._status_provoker(actor)
            if provoker is not None:target_id=provoker.identifier
            if target_id is not None and not self.select_target(target_id):return False
            target_id = self._living_target(target_id)
            if target_id is None:return False
        elif self.actions[action]['target'] == 'ally' and target_id is None:return False
        self._start_action(actor.identifier, action, target_id=target_id)
        return True

    def set_item_inventory(self, inventory):
        """Copy shared supplies for this attempt; settlement owns durable costs."""
        from inventory import Inventory
        if not isinstance(inventory, Inventory) or self.item_counts is not None:return
        self.item_definitions = {key: deepcopy(value) for key, value in inventory.definitions.items()
                                 if value.get('use_context') in ('consumable', 'rest_policy_pending')}
        self.item_counts = {key: inventory.quantity(key) for key in self.item_definitions}
        for key, item in self.item_definitions.items():
            self.actions['item:'+key] = {'name': item['name'], 'kind': 'item',
                'potency': 0, 'mp_cost': 0, 'duration': 1., 'impact_at': .5,
                'animation': 'idle', 'target': 'none' if item.get('effect', {}).get('kind') == 'escape' else 'ally'}

    def item_reason(self, item_id, target_id=None, actor_id=None):
        from consumables import target_reason
        actor = self._party_actor(actor_id)
        if not isinstance(item_id, str):return 'Choose an item.'
        if self.item_counts is None or item_id not in self.item_definitions:return 'This item is unavailable.'
        item = self.item_definitions[item_id]
        if not item.get('effect'):return 'Rest Kit use is not available yet.'
        if not self.item_counts[item_id]:return 'None remaining.'
        if self.lesson_guided:return 'Finish the guided action first.'
        if self.phase != 'ready' or actor is None or not actor.hp or self._turn_prevented(actor) or actor.atb+EPSILON < 1:
            return 'This character is not ready.'
        if item['effect']['kind'] == 'escape':return '' if self.flee_allowed else 'Cannot flee this boss battle.'
        if target_id is None:
            return '' if any(not self.item_reason(item_id, member.identifier, actor.identifier)
                             for member in self.party) else 'No valid target.'
        target = self._party_actor(target_id)
        if target is None:return 'Choose a party member.'
        return target_reason(self.item_definitions[item_id]['effect'], target.hp, target.mp,
                             target.max_hp, target.max_mp)

    def choose_item(self, item_id, target_id=None, actor_id=None):
        if self.item_reason(item_id, target_id, actor_id):return False
        if self.item_definitions[item_id]['effect']['kind'] != 'escape' and target_id is None:return False
        actor = self._party_actor(actor_id)
        self._active_actor = actor.identifier
        self.item_counts[item_id] -= 1
        self.item_spent[item_id] = self.item_spent.get(item_id, 0)+1
        self._start_action(actor.identifier, 'item:'+item_id, target_id=target_id)
        return True

    def drain_events(self):
        result, self.events = self.events, []
        return result

    def _sync_enemy_preparation(self):
        """Keep each held spell's visible target and MP reservation truthful."""
        living = [member for member in self.party if member.hp]
        for enemy in self.enemies:
            state = self._enemy_states[enemy.identifier]
            spell = state.prepared_action
            if spell is None:continue
            casting = (self.current_action is not None
                       and self.current_action.actor == enemy.identifier
                       and self.current_action.action == spell)
            if (not enemy.hp or not living or self.ended
                    or not casting and (enemy.mp < self.action_mp_cost(spell,enemy.identifier)
                                        or self._silenced_action(enemy,spell))):
                state.prepared_action = state.telegraphed_target = None
                continue
            if not any(member.identifier == state.telegraphed_target for member in living):
                state.telegraphed_target = self._enemy_target(spell, enemy.identifier)
                if state.design is not None:
                    state.response_actions = 0
                    self._warn_target(enemy.identifier, state.telegraphed_target, retargeted=True)
                else:
                    self._warn_preparation(enemy.identifier)
                if casting and state.design is not None and not self.current_action.resolved:
                    # A target lost during the leap cannot turn its replacement
                    # into an unannounced hit. Restart the held strike only
                    # after the replacement has had its own command opportunity.
                    enemy.mp = min(enemy.max_mp, enemy.mp+self.current_action.mp_spent)
                    enemy.atb = 1.0
                    state.action_index = state.behavior['sequence'].index(spell)
                    self.last_action, self.current_action = self.current_action, None
                    self.phase = 'charging'
                elif casting and not self.current_action.resolved:
                    self.current_action.target = state.telegraphed_target

    def _warn_target(self, enemy_actor, target, *, retargeted=False):
        state = self._enemy_states[enemy_actor]
        member = self.combatant(target)
        if member is None:return
        prepare = state.design['windup']['prepare_action']
        self.message = self.combatant(enemy_actor).name+' gathers resonance toward '+member.name+'.'
        self.events.append({'type': 'telegraph', 'actor': enemy_actor,
                            'action': prepare, 'target': target,
                            'prepared_action': state.prepared_action,
                            'hold_after': 0 if retargeted else
                                self.actions[prepare]['duration']-self.actions[prepare]['impact_at'],
                            'retargeted': retargeted})

    def _enemy_response_pending(self, enemy_actor):
        state = self._enemy_states[enemy_actor]
        if state.design is None:return False
        windup = state.design['windup']
        next_action = state.behavior['sequence'][state.action_index % len(state.behavior['sequence'])]
        return (next_action == windup['attack_action']
                and state.prepared_action == next_action
                and state.response_actions < windup['minimum_target_actions'])

    def _status_provoker(self, actor):
        status = actor.statuses.get('provoked')
        if status is None:return None
        source = self.combatant(status.source_id)
        if source is None or not source.hp or self.is_enemy(source.identifier)==self.is_enemy(actor.identifier):
            return None
        return source

    def _valid_provoke_source(self, target, source_id):
        source = self.combatant(source_id)
        return (source is not None and source.hp
                and self.is_enemy(source.identifier)!=self.is_enemy(target.identifier))

    def _silenced_action(self, actor, identifier):
        return ('silence' in actor.statuses
                and self.actions[identifier]['kind'] in ('magical','spellblade','failed_edge'))

    def _enemy_target(self, identifier, enemy_actor='enemy'):
        living = [member for member in self.party if member.hp]
        if not living:return None
        state = self._enemy_states[enemy_actor]
        status_provoker = self._status_provoker(self.combatant(enemy_actor))
        if status_provoker is not None and self.actions[identifier]['target']=='opponent':
            return status_provoker.identifier
        provoker = next((member for member in living if member.identifier == state.provoked_by), None)
        if (state.provoke_turns > 0 and provoker is not None
                and self.actions.get(identifier, {}).get('target') == 'opponent'):
            return provoker.identifier
        if identifier == state.prepared_action and state.telegraphed_target:
            target = next((member for member in living
                           if member.identifier == state.telegraphed_target), None)
            if target is not None:return target.identifier
        if state.behavior is not None:
            for offset in range(len(self.party)):
                member = self.party[(state.target_index+offset) % len(self.party)]
                if member.hp:return member.identifier
        if self.spellblade_guided and identifier == 'tusker_charge':return 'player'
        if identifier == 'tusker_charge' and state.telegraphed_target:
            target = next((member for member in living
                           if member.identifier == state.telegraphed_target), None)
            if target is not None:return target.identifier
        record = self.enemy_records.get(enemy_actor)
        species = self.enemy_id if enemy_actor == 'enemy' else record['id'] if record else None
        if species == 'ridgeback_tusker' and identifier == 'tusk_strike':
            mira = self.combatant('mira')
            if mira is not None and mira.hp:return 'mira'
        return living[0].identifier

    def _start_action(self, actor_id, identifier, target_id=None):
        actor = self.combatant(actor_id)
        record = self.actions[identifier]
        enemy_actor = self.is_enemy(actor_id)
        if not enemy_actor and self._party_actor(actor_id) is not None:
            for state in self._enemy_states.values():
                if state.design is not None and state.telegraphed_target == actor_id:
                    state.response_actions += 1
        if enemy_actor:
            state = self._enemy_states[actor_id]
            if (state.design is not None and state.vulnerable
                    and identifier == state.design['recovery']['ends_before_action']):
                state.vulnerable = False
                self.events.append({'type': 'recovery_ended', 'actor': actor_id, 'action': identifier})
        spent = self.action_mp_cost(identifier, actor_id)
        actor.mp -= spent
        self._consume_empty_mana_shield(actor)
        actor.atb = 0.0
        target = (self._enemy_target(identifier, actor_id) if enemy_actor
                  else self._living_target(target_id))
        if record['target'] == 'self':target = actor_id
        elif record['target'] == 'ally':target = target_id
        elif record['target'] == 'all_allies':target = 'all_allies'
        elif record['target'] == 'all_opponents':target = 'all_opponents'
        elif record['target'] == 'none':target = None
        if enemy_actor and record['target'] == 'opponent' and target is not None:
            state = self._enemy_states[actor_id]
            if state.behavior is not None:
                if identifier == state.prepared_action:state.telegraphed_target = target
                state.target_index = (next(index for index, member in enumerate(self.party)
                                          if member.identifier == target)+1) % len(self.party)
        choreography = 'aether_edge' if identifier in ELEMENTAL_EDGE_ACTIONS else identifier
        timing = (timing_override(choreography, record['duration'], record['impact_at'])
                  if actor_id == 'player' else None)
        duration, impact_at = timing or (record['duration'], record['impact_at'])
        self.current_action = BattleAction(actor_id, identifier, target, record['name'],
                                          record['kind'], record['animation'],
                                          duration, impact_at,
                                          active_gem=self.active_gem if actor_id == 'player' else None,
                                          choreography=choreography if timing else None,
                                          weapon_equipped=self.weapon_equipped if actor_id == 'player' else False)
        self.current_action.mp_spent = spent
        if record['kind'] in OFFENSIVE_KINDS and 'overcharge' in actor.statuses:
            self.current_action.potency_percent=150
            self._status_changes(actor,(actor.statuses.remove('overcharge',reason='consumed'),))
            self.events.append({'type':'status_triggered','target':actor_id,
                                'status':'overcharge','healing':0})
        self.current_action.element = (self._enemy_states[actor_id].element
            if enemy_actor and identifier == 'vespermaw_confluence_roar'
            else record.get('element'))
        if actor_id == 'mira' and identifier in RIG_SKILLS:
            self.current_action.rig_allocation = self.rig_allocation
            self.rig_skill_uses[identifier] = self.rig_skill_uses.get(identifier, 0)+1
            if identifier == 'repair_pulse':
                self.restorative_skills[identifier] = self.restorative_skills.get(identifier, 0)+1
        if target == 'all_opponents':
            opponents = self.party if enemy_actor else self.enemies
            self.current_action.targets = tuple(member.identifier for member in opponents if member.hp)
        elif target == 'all_allies':
            allies = self.enemies if enemy_actor else self.party
            self.current_action.targets = tuple(member.identifier for member in allies if member.hp)
        self.phase = 'acting'
        self.message = actor.name+' uses '+record['name']+'.'
        self.events.append({'type': 'action_started', 'actor': actor_id,
                            'action': identifier, 'target': target, 'name': record['name']})

    def _start_enemy_action(self, enemy_actor='enemy'):
        enemy = self.combatant(enemy_actor)
        if enemy is None or not enemy.hp:return
        state = self._enemy_states[enemy_actor]
        if self._enemy_response_pending(enemy_actor):return False
        config = state.channeling
        if (config is not None and state.turns > 0
                and state.turns % config['turns_per_form'] == 0
                and state.shifted_at != state.turns):
            state.shifted_at = state.turns
            cycle = config['cycle']
            destination = cycle[(cycle.index(state.element)+1) % len(cycle)]
            record = self.actions['vespermaw_attune']
            self.current_action = BattleAction(enemy_actor,'vespermaw_attune',enemy_actor,
                record['name'],'channel','channel',record['duration'],record['impact_at'],
                active_gem=destination, element=destination,
                channel_from=state.element, channel_to=destination)
            self.phase = 'acting'
            self.message = enemy.name+' channels '+destination.title()+' aether.'
            self.events.append({'type':'action_started','actor':enemy_actor,
                'action':'vespermaw_attune','target':enemy_actor,'name':record['name'],
                'channel_from':state.element,'channel_to':destination})
            return True
        choices = (state.behavior['sequence'] if state.behavior is not None
                   else self.enemy_definitions[enemy_actor]['abilities'])
        if self.spellblade_guided:
            identifier = ('prepare_charge' if self.spellblade_stage == 'opening' else
                          'tusker_charge' if self.spellblade_stage == 'charge' else 'tusk_strike')
        else:
            identifier = choices[state.action_index % len(choices)]
            if (state.design is not None and identifier == state.design['windup']['attack_action']
                    and state.prepared_action != identifier):
                state.action_index = choices.index(state.design['windup']['prepare_action'])
                identifier = choices[state.action_index]
            state.action_index += 1
        prepared_spell = state.preparations.get(identifier)
        if (prepared_spell is not None
                and enemy.mp < self.action_mp_cost(prepared_spell,enemy_actor)):
            identifier = state.behavior['fallback']
            state.action_index = 0
            state.prepared_action = state.telegraphed_target = None
        if enemy.mp < self.action_mp_cost(identifier,enemy_actor):
            identifier = (state.behavior['fallback'] if state.behavior is not None
                          else next(key for key in choices if self.actions[key]['mp_cost'] == 0
                                    and self.actions[key]['kind'] in ('physical', 'magical')))
            if state.style == 'magical_offense':
                state.action_index = 0
                state.prepared_action = state.telegraphed_target = None
        planned_spell = state.preparations.get(identifier)
        if (self._silenced_action(enemy,identifier)
                or planned_spell is not None and self._silenced_action(enemy,planned_spell)
                or identifier=='guard' and 'guardbreak' in enemy.statuses):
            state.prepared_action = state.telegraphed_target = None
            state.response_actions = 0
            candidates = [key for key in choices if self.actions[key]['kind']=='physical'
                          and enemy.mp>=self.action_mp_cost(key,enemy_actor)]
            identifier = candidates[0] if candidates else 'guard'
            if identifier=='guard' and 'guardbreak' in enemy.statuses:
                self._forfeit_turn(enemy,'restricted')
                return False
        self._start_action(enemy_actor, identifier)

    def _apply_authored_statuses(self,action,actor,target,trigger,amount):
        if (not self.status_sources or amount<=0 or not actor.hp or not target.hp
                or action.reaction or action.reflected_from is not None
                or self.lesson_guided or self.elemental_tutorial):return
        enemy=self.is_enemy(actor.identifier)
        record=self.enemy_records.get(actor.identifier)
        actor_key=(record['id'] if record is not None else self.enemy_id) if enemy else actor.identifier
        side='enemy' if enemy else 'party'
        for source in self.status_sources:
            if (source.side,source.actor,source.action,source.trigger)!=(side,actor_key,action.action,trigger):continue
            check=(target.identifier,source.status,trigger)
            if check in action.status_source_checks:continue
            action.status_source_checks+=(check,)
            self.attempt_status_application(target.identifier,source.status,source_chance=source.chance,
                source_id=actor.identifier,duration=source.duration,parameters=source.parameters)

    def _resolve_siphon(self,action,actor):
        if not actor.hp or 'siphon' not in actor.statuses or action.hp_damage_total<=0:return
        recovery = round_half_up(Fraction(action.hp_damage_total*self._healing_received_percent(actor),500))
        actual=min(actor.max_hp-actor.hp,recovery)
        actor.hp+=actual
        if actual:
            self.events.append({'type':'status_triggered','target':actor.identifier,
                                'status':'siphon','healing':actual,'remaining_hp':actor.hp})

    def _resolve_action(self):
        action = self.current_action
        actor = self.combatant(action.actor)
        if action.reaction:
            target = self.combatant(action.target)
            if actor is not None and actor.hp and target is not None and target.hp:
                action.damage = self._damage_target(action, actor, target)
                self._resolve_siphon(action,actor)
            if not any(member.hp for member in self.party):self._pending_outcome = 'defeat'
            self._sync_party_activity()
            self._sync_enemy_preparation()
            action.resolved = True
            return
        if action.kind == 'channel':
            state = self._enemy_states[action.actor]
            state.element = action.channel_to
            self.events.append({'type':'elemental_shift','actor':action.actor,
                'action':action.action,'element':state.element,
                'channel_from':action.channel_from,'channel_to':action.channel_to})
        elif action.kind == 'buff':
            skill = action.action
            recipients = tuple(member for member in self.party if member.hp)
            action.targets = tuple(member.identifier for member in recipients)
            action.refreshed_buffs = tuple((member.identifier, skill) for member in recipients)
            for member in recipients:
                self.attempt_status_application(member.identifier,skill,guaranteed=True,duration=5,source_id=action.actor,
                                                parameters={'legacy_rounding':True})
                member.buffs[skill] = 5
                self.events.append({'type': 'buff_applied', 'actor': action.actor,
                    'target': member.identifier, 'action': skill, 'turns': 5,
                    'stat': LUCAN_BUFF_STATS[skill], 'percent': 50})
            self.message = actor.name+' inspires the party.' if skill == 'inspire' else actor.name+' bolsters the party.'
        elif action.kind == 'provoke':
            action.targets = tuple(enemy.identifier for enemy in self.living_enemies
                                   if not self._provoke_immune(enemy.identifier))
            for enemy in self.living_enemies:
                if self._provoke_immune(enemy.identifier):
                    self.events.append({'type': 'provoke_immune', 'actor': action.actor,
                        'target': enemy.identifier, 'action': 'provoke'})
                    continue
                self.attempt_status_application(enemy.identifier,'provoked',guaranteed=True,
                                                duration=5,source_id=action.actor)
            self.message = actor.name+' challenges the enemies.'
        elif action.kind == 'guard':
            actor.guarded = True
            self.message = actor.name+' braces for the next attack.'
            self.events.append({'type': 'guard', 'actor': action.actor})
            if self.spellblade_stage == 'guard' and action.actor == 'player':
                self.spellblade_stage = 'charge';self.enemy.atb = 1.
        elif action.kind == 'barrier':
            self._grant_barrier(actor, self.actions[action.action]['barrier_percent'], action)
            self.message = actor.name+' activates Bulwark.'
        elif action.kind == 'heal':
            target = self._party_actor(action.target)
            if target is not None and target.hp:
                nominal = healing_amount(actor.value('spr'), target.max_hp)
                missing = target.max_hp - target.hp
                critical, crit_percent = self._roll_heal_critical(action, actor, nominal, missing)
                amount = direct_healing_amount(nominal, missing, critical=critical,
                                               critical_percent=crit_percent,
                                               received_percent=self._healing_received_percent(target))
                target.hp += amount
                if amount:self.rig_healing[target.identifier] = self.rig_healing.get(target.identifier, 0)+amount
                event = {'type': 'skill_heal', 'actor': actor.identifier,
                    'target': target.identifier, 'action': action.action, 'amount': amount, 'resource': 'hp'}
                if self.random_outcomes:event['critical'] = critical
                self.events.append(event)
                self.message = target.name+' recovers '+str(amount)+' HP.'
                self._apply_authored_statuses(action,actor,target,'hp_heal',amount)
        elif action.kind == 'item':
            from consumables import restore, target_reason
            item_id = action.action.split(':', 1)[1]
            effect = self.item_definitions[item_id]['effect']
            if effect['kind'] == 'escape':
                self._pending_outcome = 'fled'
                self.message = 'The party escapes under cover of smoke.'
                self.events.append({'type': 'item_effect', 'actor': action.actor,
                    'target': action.actor, 'item': item_id, 'action': action.action, 'amount': 0})
            else:
                target = self._party_actor(action.target)
                if target is not None and not target_reason(effect, target.hp, target.mp, target.max_hp, target.max_mp):
                    before_hp, before_mp = target.hp, target.mp
                    target.hp, target.mp = restore(effect, target.hp, target.mp, target.max_hp, target.max_mp)
                    if effect['kind']=='restore_hp':
                        target.hp = before_hp+direct_healing_amount(effect['amount'],target.max_hp-before_hp,
                            received_percent=self._healing_received_percent(target))
                    if before_hp == 0:target.atb = 0.;target.guarded = False
                    amount = target.mp-before_mp if effect['kind'] == 'restore_mp' else target.hp-before_hp
                    self.events.append({'type': 'item_effect', 'actor': action.actor,
                        'target': target.identifier, 'item': item_id, 'action': action.action,
                        'amount': amount, 'revived': before_hp == 0,
                        'resource': 'mp' if effect['kind'] == 'restore_mp' else 'hp'})
                    self.message = target.name+' recovers '+str(amount)+(' MP.' if effect['kind'] == 'restore_mp' else ' HP.')
                    self._sync_party_activity()
        elif action.kind == 'flee':
            self._pending_outcome = 'fled'
            self.message = actor.name+' gets away safely.'
        elif action.kind == 'prepare':
            state = self._enemy_states[action.actor]
            prepared_spell = state.preparations.get(action.action)
            target = self._enemy_target(prepared_spell or 'tusker_charge', action.actor)
            state.telegraphed_target = target
            member = self.combatant(target)
            if prepared_spell is not None:
                state.prepared_action = prepared_spell
                state.response_actions = 0
                self.message = actor.name+' gathers charge toward '+member.name+'.'
            else:self.message = actor.name+' lowers its head toward '+member.name+'.'
            self.events.append({'type': 'telegraph', 'actor': action.actor,
                                'action': action.action, 'target': target,
                                **({'prepared_action': prepared_spell,
                                    'hold_after': action.duration-action.impact_at}
                                   if prepared_spell else {})})
            if self.spellblade_stage == 'opening':self.spellblade_stage = 'guard'
        elif action.kind == 'recover':
            self.message = actor.name+' is exhausted.'
            self.events.append({'type': 'recover', 'actor': action.actor, 'action': action.action})
        elif action.kind == 'failed_edge':
            self.message = 'The Blue gem flickers; Aqua Edge fails. Raw aether floods the blade.'
            self.spellblade_stage = 'second_edge'
            self.events.append({'type': 'spellblade_failed', 'actor': action.actor,
                                'action': action.action})
        elif action.kind == 'enchant':
            actor.aether_edge_hits = self.actions[action.action]['weapon_hits']
            self.message = actor.name+' enchants their weapon with Aether Edge.'
            self.events.append({'type': 'enchant', 'actor': action.actor,
                                'action': action.action,
                                'remaining_hits': actor.aether_edge_hits})
        else:
            if self.actions[action.action]['target'] == 'all_opponents':
                opponents = self.party if self.is_enemy(action.actor) else self.enemies
                targets = tuple(member for member in opponents if member.hp)
                action.targets = tuple(member.identifier for member in targets)
                action.damage = sum(self._damage_target(action, actor, target) for target in targets)
                side = 'the party' if self.is_enemy(action.actor) else 'the enemies'
                self.message = actor.name+' strikes '+side+' with '+action.name+'.'
            else:
                target = self.combatant(action.target)
                if target is None or not target.hp:
                    action.target = (self._enemy_target(action.action, action.actor)
                                     if self.is_enemy(action.actor) else self._living_target())
                    target = self.combatant(action.target)
                if target is None:
                    self._pending_outcome = 'defeat' if self.is_enemy(action.actor) else 'victory'
                    action.resolved = True
                    return
                action.damage = self._damage_target(action, actor, target)
            self._resolve_siphon(action,actor)
            if action.action == 'impact_bolt' and actor.hp:
                self._grant_barrier(actor, self.actions[action.action]['barrier_percent'], action)
            if self.is_enemy(action.actor):
                state = self._enemy_states[action.actor]
                if action.action == state.prepared_action:
                    state.prepared_action = state.telegraphed_target = None
                    state.response_actions = 0
                if state.design is not None and action.action == state.design['recovery']['after_action']:
                    state.vulnerable = True
                    self.events.append({'type': 'recovery_started', 'actor': action.actor,
                        'action': action.action,
                        'damage_taken_multiplier': state.design['recovery']['damage_taken_multiplier']})
            if action.action == 'tusker_charge':
                self._enemy_states[action.actor].telegraphed_target = None
                if self.spellblade_stage == 'charge':self.spellblade_stage = 'first_edge'
            if action.action == 'aqua_edge' and self.aqua_edge_guided:
                self.aqua_edge_stage = 'complete'
                self.learned_abilities = self.learned_abilities | {'aqua_edge'}
                self.aqua_edge_discovered = True
                self.events.append({'type': 'aqua_edge_discovered', 'actor': 'player',
                                    'action': 'aqua_edge'})
            if action.action == 'aether_edge' and self.spellblade_stage == 'second_edge':
                self.spellblade_stage = 'complete'
                self.learned_abilities = self.learned_abilities | {'aether_edge'}
                self.aether_edge_discovered = True
                self.events.append({'type': 'spellblade_discovered', 'actor': 'player',
                                    'action': 'aether_edge'})
            if not any(member.hp for member in self.party):self._pending_outcome = 'defeat'
            self._sync_party_activity()
        self._sync_enemy_preparation()
        action.resolved = True

    def _elemental_response(self, target, element):
        """Shared Bestiary response for a tagged damage component.

        Unaligned and fixed legacy actors are neutral. Same-element absorption
        supersedes the percentage and restores the neutral component's damage.
        """
        record = self.enemy_records.get(target.identifier)
        state = self._enemy_states.get(target.identifier)
        profile = (state.channeling['forms'][state.element]
            if state is not None and state.channeling is not None
            else record['metadata'].get('elemental_profile') if record else None)
        if profile is None or element in (None, 'non_elemental'):return Fraction(1), False
        if element in profile['absorption']['elements']:return Fraction(1), True
        return Fraction(str(profile['damage_percentages'][element]))/100, False

    def _grant_barrier(self, target, percent, action):
        action.barrier_granted = True
        self.apply_status(target.identifier,'barrier',duration=2,source_id=action.actor,
                          parameters={'hp':barrier_amount(target.max_hp,percent)})

    def _consume_empty_mana_shield(self,target):
        if not target.mp:
            self._status_changes(target,(target.statuses.remove('mana_shield',reason='depleted'),))

    def _clear_barrier(self, target, reason):
        self._status_changes(target,(target.statuses.remove('barrier',reason=reason),))
        if target.barrier or target.barrier_turns:
            target.barrier = target.barrier_turns = 0
            self.events.append({'type': 'barrier_expired', 'actor': target.identifier,
                                'target': target.identifier, 'reason': reason})

    def _complete_rig_turn(self, action):
        # Legacy direct-fixture pools retain old behavior; authored pools use
        # the same status lifecycle as generic Barrier and never tick twice.
        target = self._party_actor(action.actor)
        if (target is None or target.identifier != 'mira' or not target.hp
                or 'barrier' in target.statuses):return
        if target.barrier_turns and not action.barrier_granted:
            target.barrier_turns -= 1
            if not target.barrier_turns:self._clear_barrier(target, 'duration')

    def _provoke_immune(self, enemy_actor):
        record = self.enemy_records.get(enemy_actor)
        if record is not None:return record['metadata'].get('tier') not in (None, 'normal')
        # Legacy/custom constructors still retain the Tusker's boss identity.
        return enemy_actor == 'enemy' and self.enemy_id == 'ridgeback_tusker'

    def _redirect_preparation(self, enemy_actor, target_id):
        """A changed marked target receives its own warning/opportunity."""
        state = self._enemy_states[enemy_actor]
        spell = state.prepared_action
        if (not spell or self.actions[spell]['target'] != 'opponent'
                or state.telegraphed_target == target_id):return
        state.telegraphed_target = target_id
        if state.design is not None:
            state.response_actions = 0
            self._warn_target(enemy_actor, target_id, retargeted=True)
        else:
            self._warn_preparation(enemy_actor)

    def _warn_preparation(self, enemy_actor):
        state = self._enemy_states[enemy_actor]
        spell = state.prepared_action
        prepare = next((key for key, value in state.preparations.items() if value == spell), spell)
        self.events.append({'type': 'telegraph', 'actor': enemy_actor,
            'action': prepare, 'target': state.telegraphed_target, 'prepared_action': spell,
            'hold_after': 0, 'retargeted': True})

    def _clear_buffs(self, actor, reason):
        for skill in tuple(actor.buffs):
            del actor.buffs[skill]
            self.events.append({'type': 'buff_expired', 'actor': actor.identifier,
                'target': actor.identifier, 'action': skill, 'stat': LUCAN_BUFF_STATS[skill],
                'turns': 0, 'reason': reason})

    def _clear_provoke(self, enemy_actor, reason):
        state = self._enemy_states[enemy_actor]
        if state.provoked_by is None and not state.provoke_turns:return
        source = state.provoked_by
        state.provoked_by = None
        state.provoke_turns = 0
        self.events.append({'type': 'provoke_expired', 'actor': source,
            'target': enemy_actor, 'action': 'provoke', 'turns': 0, 'reason': reason})

    def _status_changes(self, target, changes):
        for change in changes:
            if change is None:continue
            event = {'type': 'status_'+change.kind, 'target': target.identifier,
                     'status': change.status_id, 'remaining': change.remaining}
            if change.reason is not None:event['reason'] = change.reason
            self.events.append(event)
            if change.kind in ('removed','expired'):
                if change.status_id in target.buffs:
                    del target.buffs[change.status_id]
                    self.events.append({'type':'buff_expired','actor':target.identifier,
                        'target':target.identifier,'action':change.status_id,
                        'stat':LUCAN_BUFF_STATS[change.status_id],'turns':0,'reason':change.reason})
                if change.status_id=='provoked' and self.is_enemy(target.identifier):
                    self._clear_provoke(target.identifier,change.reason)

    def apply_status(self, target_id, status_id, *, duration=None, source_id=None, parameters=None):
        """Record an already-authorized application; resistance/effects come later."""
        target = self.combatant(target_id)
        if self.ended or target is None or not target.hp:return False
        if source_id is not None and self.combatant(source_id) is None:
            raise ValueError('Invalid battle status source')
        duration=target.statuses.validate_application(status_id, duration=duration,
                                             source_id=source_id, parameters=parameters)
        validate_elemental_status(status_id,parameters)
        if status_id=='barrier' and (not isinstance(parameters,dict) or set(parameters)!={'hp'}
                or not _integer(parameters['hp'],1,MAX_ENEMY_RESOURCE)):
            raise ValueError('Barrier requires a positive integer HP pool')
        if status_id=='provoked' and not self._valid_provoke_source(target,source_id):return False
        definition=STATUS_DEFINITIONS[status_id]
        if definition.polarity=='harmful' and 'tenacity' in target.statuses:
            duration=(max(1,(duration+1)//2) if definition.duration_unit=='turns' else duration/2)
        opposite = {'haste':'slow', 'slow':'haste'}.get(status_id)
        if opposite is not None and opposite in target.statuses:
            self._status_changes(target, (target.statuses.remove(opposite, reason='opposed'),))
            self.events.append({'type':'status_cancelled','target':target.identifier,
                                'status':status_id,'opposed':opposite})
            return True
        self._status_changes(target, (target.statuses.apply(
            status_id, duration=duration, source_id=source_id,
            parameters=parameters, creating_action=self.current_action),))
        if status_id in target.buffs:target.buffs[status_id]=target.statuses.get(status_id).remaining
        if status_id=='mana_shield':self._consume_empty_mana_shield(target)
        if status_id=='barrier':
            previous=target.barrier
            target.barrier=max(previous,parameters['hp'])
            target.barrier_turns=target.statuses.get('barrier').remaining
            self.events.append({'type':'barrier_applied','actor':source_id,'target':target_id,
                'action':self.current_action.action if self.current_action is not None else 'barrier',
                'amount':target.barrier,'previous':previous,'turns':target.barrier_turns})
        if status_id=='provoked':
            if self.is_enemy(target_id):
                self._clear_provoke(target_id,'replaced')
                state=self._enemy_states[target_id]
                state.provoked_by=source_id
                state.provoke_turns=target.statuses.get('provoked').remaining
                self.events.append({'type':'provoke_applied','actor':source_id,'target':target_id,
                                    'action':'provoke','turns':state.provoke_turns})
                self._redirect_preparation(target_id,source_id)
            elif self.waiting_for_player and self._active_actor==target_id:
                self.selected_target = source_id
        if (status_id in ('frozen','stun','sleep') and self.waiting_for_player
                and target.identifier == self._active_actor):
            ready = self.ready_members
            if ready:self._active_actor = ready[0]
            else:self.phase = 'charging'
        return True

    def attempt_status_application(self, target_id, status_id, *, source_chance=100,
                                   guaranteed=False, duration=None, source_id=None,
                                   parameters=None):
        """Apply authored status sources through immunity/resistance/Purity."""
        target = self.combatant(target_id)
        if self.ended or target is None or not target.hp:return False
        target.statuses.validate_application(status_id, duration=duration,
                                             source_id=source_id, parameters=parameters)
        validate_elemental_status(status_id,parameters)
        if status_id=='barrier' and (not isinstance(parameters,dict) or set(parameters)!={'hp'}
                or not _integer(parameters['hp'],1,MAX_ENEMY_RESOURCE)):
            raise ValueError('Barrier requires a positive integer HP pool')
        if source_id is not None and self.combatant(source_id) is None:
            raise ValueError('Invalid battle status source')
        if status_id=='provoked' and not self._valid_provoke_source(target,source_id):return False
        harmful = STATUS_DEFINITIONS[status_id].polarity == 'harmful'
        profile = self.outcome_profile(target)
        immune = (status_id in profile.status_immunities
                  or status_id == 'provoked' and self.is_enemy(target_id)
                  and self._provoke_immune(target_id))
        result = resolve_status_application(self.rng, source_chance,
            harmful=harmful, resistance=self.effective_outcome_stats(target)['status_resistance_chance_percent'],
            immune=immune, guaranteed=guaranteed)
        if result.outcome != 'applied':
            self.events.append({'type':'status_'+result.outcome, 'actor':source_id,
                                'target':target_id, 'status':status_id})
            return False
        if harmful and 'purity' in target.statuses:
            self._status_changes(target, (target.statuses.remove('purity', reason='prevented'),))
            self.events.append({'type':'status_prevented', 'actor':source_id,
                                'target':target_id, 'status':status_id, 'reason':'purity'})
            return False
        return self.apply_status(target_id, status_id, duration=duration,
                                 source_id=source_id, parameters=parameters)

    @staticmethod
    def _turn_prevented(actor):
        return any(status in actor.statuses for status in ('frozen','stun','sleep'))

    def _skip_disabled_turn(self, actor):
        # Both conditions count the same forfeited turn; no action, MP, or
        # enemy sequence advancement. Stun wins the presentation tie.
        if 'stun' not in actor.statuses and 'sleep' not in actor.statuses:return False
        reason = 'stun' if 'stun' in actor.statuses else 'sleep'
        self._forfeit_turn(actor,reason)
        return True

    def _forfeit_turn(self,actor,reason):
        actor.atb = 0.0
        token = BattleAction(actor.identifier,'skip',None,'Skipped turn','skip','idle',0.,0.)
        self.events.append({'type':'turn_skipped','actor':actor.identifier,
                            'target':actor.identifier,'status':reason})
        self.message = actor.name+{'stun':' is stunned.','sleep':' is asleep.',
                                  'restricted':' cannot use an action.'}[reason]
        self._complete_rig_turn(token)
        self._complete_status_turn(token)

    def _wake_on_damage(self, target):
        self._status_changes(target, (target.statuses.remove('sleep', reason='hp_damage'),))

    def _thaw_on_fire(self, target):
        self._status_changes(target, (target.statuses.remove('frozen', reason='fire'),))

    def _clear_statuses(self, target, reason):
        target.staggered_since_turn = False
        self._status_changes(target, target.statuses.clear(reason=reason))

    def _apply_hp_damage(self,target,damage,healing=0):
        """Resolve actual HP loss before one-use threshold healing and KO."""
        before = target.hp
        target.hp = max(0,min(target.max_hp,before-damage+healing))
        restored = max(0,target.hp-max(0,before-damage))
        if before and not target.hp and damage and 'resolve' in target.statuses:
            self._status_changes(target,(target.statuses.remove('resolve',reason='consumed'),))
            target.hp=1
            self.events.append({'type':'status_triggered','target':target.identifier,
                                'status':'resolve','remaining_hp':1,'healing':0})
        loss=max(0,before-target.hp)
        if (loss and target.hp and 'second_wind' in target.statuses
                and before*4>=target.max_hp and target.hp*4<target.max_hp):
            self._status_changes(target,(target.statuses.remove('second_wind',reason='consumed'),))
            recovery=round_half_up(Fraction(target.max_hp*self._healing_received_percent(target),500))
            actual=min(target.max_hp-target.hp,recovery)
            target.hp+=actual
            self.events.append({'type':'status_triggered','target':target.identifier,
                                'status':'second_wind','remaining_hp':target.hp,'healing':actual})
        return loss,restored

    def _periodic_damage(self, actor, status, action):
        status_id = status.status_id
        if status_id not in ('poison','burn','bleed'):return
        if status_id == 'bleed' and action.kind not in OFFENSIVE_KINDS:return
        record = self.enemy_records.get(actor.identifier)
        tier = record['metadata'].get('tier','normal') if record is not None else 'normal'
        affinity, absorbed = self._elemental_response(actor, 'fire') if status_id=='burn' else (1,False)
        if status_id=='burn':affinity*=elemental_status_multiplier(actor.statuses,'fire',absorbed=absorbed)
        amount = periodic_damage_amount(actor.max_hp,status_id, tier=tier, affinity=affinity)
        before = actor.hp
        if absorbed:
            actor.hp = min(actor.max_hp,actor.hp+round_half_up(Fraction(amount*self._healing_received_percent(actor),100)))
            actual_damage=0
            actual_heal=actor.hp-before
        else:
            actual_damage,actual_heal=self._apply_hp_damage(actor,amount)
        self.events.append({'type':'status_tick','actor':status.source_id,'target':actor.identifier,
                            'status':status_id,'damage':actual_damage,'healing':actual_heal,
                            'remaining_hp':actor.hp})
        if not actor.hp:self._handle_ko(actor)
        elif actual_damage:
            self._wake_on_damage(actor)
            if status_id=='burn':self._thaw_on_fire(actor)

    def _periodic_resources(self, actor, status):
        status_id = status.status_id
        if status_id not in ('regen','refresh','aether_leak'):return
        before_hp,before_mp = actor.hp,actor.mp
        if status_id == 'regen':
            actor.hp = min(actor.max_hp,actor.hp+periodic_resource_amount(actor.max_hp,received_percent=self._healing_received_percent(actor)))
        else:
            amount = periodic_resource_amount(actor.max_mp)
            actor.mp = max(0,min(actor.max_mp,actor.mp+(-amount if status_id=='aether_leak' else amount)))
        self._consume_empty_mana_shield(actor)
        self.events.append({'type':'status_tick','actor':status.source_id,'target':actor.identifier,
                            'status':status_id,'damage':0,'healing':actor.hp-before_hp,
                            'mp_change':actor.mp-before_mp,
                            'remaining_hp':actor.hp,'remaining_mp':actor.mp})

    def _renewal_cleanse(self,actor):
        for candidate in actor.statuses.active():
            if STATUS_DEFINITIONS[candidate.status_id].polarity=='harmful':
                self._status_changes(actor,(actor.statuses.remove(candidate.status_id,reason='renewal'),))
                self.events.append({'type':'status_triggered','target':actor.identifier,
                                    'status':'renewal','cleansed':candidate.status_id,'healing':0})
                return
        # Legacy Lucan Provoke shares the one cleanse allowance.
        if self.is_enemy(actor.identifier) and self._enemy_states[actor.identifier].provoke_turns>0:
            self._clear_provoke(actor.identifier,'renewal')
            self.events.append({'type':'status_triggered','target':actor.identifier,
                                'status':'renewal','cleansed':'provoked','healing':0})

    def _complete_status_turn(self, action):
        if action.kind == 'channel':return
        actor = self.combatant(action.actor)
        actor.staggered_since_turn = False
        if actor.hp:
            for status in actor.statuses.due_this_turn(action):
                if not actor.hp:break
                self._periodic_damage(actor,status,action)
                if actor.hp:self._periodic_resources(actor,status)
                if actor.hp and status.status_id=='renewal':self._renewal_cleanse(actor)
            if actor.hp:
                had_barrier='barrier' in actor.statuses
                self._status_changes(actor, actor.statuses.complete_turn(action))
                if had_barrier:
                    barrier=actor.statuses.get('barrier')
                    if barrier is None:self._clear_barrier(actor,'duration')
                    else:actor.barrier_turns=barrier.remaining
        if self.is_enemy(action.actor):
            state = self._enemy_states[action.actor]
            shared=actor.statuses.get('provoked')
            if shared is not None:state.provoke_turns=shared.remaining
            elif state.provoke_turns:
                state.provoke_turns -= 1
                if state.provoke_turns == 0:self._clear_provoke(action.actor, 'duration')
            return
        for skill in tuple(actor.buffs):
            shared=actor.statuses.get(skill)
            if shared is not None:
                actor.buffs[skill]=shared.remaining
                continue
            if (actor.identifier, skill) in action.refreshed_buffs:continue
            actor.buffs[skill] -= 1
            if actor.buffs[skill] == 0:
                del actor.buffs[skill]
                self.events.append({'type': 'buff_expired', 'actor': actor.identifier,
                    'target': actor.identifier, 'action': skill, 'stat': LUCAN_BUFF_STATS[skill],
                    'turns': 0, 'reason': 'duration'})

    def combat_level(self, combatant):
        if self.is_enemy(combatant.identifier):
            record = self.enemy_records.get(combatant.identifier)
            return (record.get('level') if record else None) or 1
        return self.party_levels[combatant.identifier]

    def outcome_profile(self, combatant):
        if self.is_enemy(combatant.identifier):
            record = self.enemy_records.get(combatant.identifier)
            key = record['id'] if record else self.enemy_id
            kind = 'enemies'
        else:
            key = 'caelan' if combatant.identifier == 'player' else combatant.identifier
            kind = 'characters'
        return get_outcome_profile(kind, key, profiles=self.outcome_profiles)

    def effective_outcome_stats(self,combatant):
        return effective_secondary_stats(self.outcome_profile(combatant).stats,combatant.statuses)

    def _roll_hit_outcome(self, action, actor, target):
        if not self.random_outcomes or self.lesson_guided or self.elemental_tutorial:
            return 'landed'
        miss, dodge = AVOIDANCE_ELIGIBILITY.get(action.action, (False, False))
        if not miss and not dodge:return 'landed'
        attack_stats = self.outcome_profile(actor).stats
        target_stats = self.outcome_profile(target).stats
        return roll_avoidance(self.rng, actor.value('acc'), target.value('eva'),
            self.combat_level(target), miss_eligible=miss, dodge_eligible=dodge,
            miss_base=attack_stats['miss_chance_percent'],
            dodge_base=target_stats['dodge_chance_percent'])

    def _roll_heal_critical(self, action, actor, nominal, missing):
        if (not self.random_outcomes or self.lesson_guided or self.elemental_tutorial
                or action.kind != 'heal' or action.action != 'repair_pulse'
                or nominal <= 0 or missing <= 0):
            return False, 150
        stats = self.outcome_profile(actor).stats
        chance = critical_chance(actor.value('lck'), self.combat_level(actor), healing=True,
                                 base=stats['critical_healing_chance_percent'])
        return (roll_chance(self.rng, chance),
                clamp_outcome_stat('critical_healing_percent', stats['critical_healing_percent']))

    def _roll_damage_critical(self, action, actor, affinity, absorbed):
        # Crit eligibility is independent from hit/avoidance eligibility.
        # Authored heavy/AoE lesson strikes retain their old behavior.
        if (not self.random_outcomes or self.lesson_guided or self.elemental_tutorial
                or not CRITICAL_ELIGIBILITY.get(action.action, False)
                or action.kind != 'spellblade' and (absorbed or not affinity)):
            return False, 150
        stats = self.effective_outcome_stats(actor)
        chance = critical_chance(actor.value('lck'), self.combat_level(actor),
                                 base=stats['critical_chance_percent'])
        return (roll_chance(self.rng, chance),
                clamp_outcome_stat('critical_damage_percent', stats['critical_damage_percent']))

    def _roll_damage_variance(self, actor):
        if not self.random_outcomes or self.lesson_guided or self.elemental_tutorial:
            return roll_variance(self.rng)
        stats = self.outcome_profile(actor).stats
        spread = int(clamp_outcome_stat('damage_variance_percent',
                                       stats['damage_variance_percent']))
        return roll_variance(self.rng, spread)

    def outcome_capabilities(self, combatant):
        profile = self.outcome_profile(combatant)
        return profile.passive_capabilities | self.party_outcome_capabilities.get(
            combatant.identifier, frozenset())

    def _roll_defense_outcome(self, action, target):
        if (not self.random_outcomes or self.lesson_guided or self.elemental_tutorial
                or action.kind not in ('physical', 'spellblade')):
            return DefensiveOutcome()
        capabilities = self.outcome_capabilities(target)
        if not capabilities.intersection(('parry', 'shield')):
            return DefensiveOutcome()
        return roll_defense(self.rng, self.effective_outcome_stats(target),
                            parry_eligible='parry' in capabilities,
                            block_eligible='shield' in capabilities)

    def _counter_basic_action(self, actor):
        if self.is_enemy(actor.identifier):
            candidates = self.enemy_definitions[actor.identifier]['abilities']
        else:
            candidates = (self._action_id('attack', actor),)
        return next((key for key in candidates if self.actions[key]['kind'] == 'physical'
                     and self.actions[key]['target'] == 'opponent'
                     and self.actions[key]['mp_cost'] == 0), None)

    def _queue_counterattack(self, action, actor, defender):
        if (action.reaction or action.kind not in ('physical', 'spellblade')
                or not actor.hp or not defender.hp or self._turn_prevented(defender) or self.lesson_guided
                or self.elemental_tutorial or self._pending_outcome is not None
                or any(reaction.actor == defender.identifier for reaction in self._counter_queue)):
            return
        automatic = 'counterstance' in defender.statuses
        if not self.random_outcomes and not automatic:return
        basic = self._counter_basic_action(defender)
        if basic is None:return
        if automatic:
            percent = 50
        else:
            eligible = 'counterattack' in self.outcome_capabilities(defender)
            if not eligible:return
            percent = counterattack_damage_percent(self.rng, self.effective_outcome_stats(defender),
                                                   eligible=True)
        if percent is None:return
        self._counter_queue.append(CounterReaction(defender.identifier, actor.identifier, basic, percent))
        self.events.append({'type': 'counterattack_queued', 'actor': defender.identifier,
                            'target': actor.identifier, 'action': basic})

    def _start_next_counterattack(self):
        while self._counter_queue:
            reaction = self._counter_queue.pop(0)
            actor = self.combatant(reaction.actor)
            target = self.combatant(reaction.target)
            if actor is None or not actor.hp or self._turn_prevented(actor) or target is None or not target.hp:
                continue
            record = self.actions[reaction.action_id]
            timing = (timing_override(reaction.action_id, record['duration'], record['impact_at'])
                      if reaction.actor == 'player' else None)
            duration, impact_at = timing or (record['duration'], record['impact_at'])
            self.current_action = BattleAction(reaction.actor, reaction.action_id, reaction.target,
                'Counterattack', 'physical', record['animation'], duration, impact_at,
                active_gem=self.active_gem if reaction.actor == 'player' else None,
                choreography=reaction.action_id if timing else None,
                weapon_equipped=self.weapon_equipped if reaction.actor == 'player' else False,
                reaction=True, counterattack_percent=reaction.damage_percent)
            self.phase = 'acting'
            self.message = actor.name+' counterattacks!'
            self.events.append({'type': 'action_started', 'actor': reaction.actor,
                                'action': reaction.action_id, 'target': reaction.target,
                                'name': 'Counterattack', 'reaction': True})
            return True
        return False

    def _stagger_resistance(self, target):
        record = self.enemy_records.get(target.identifier) if self.is_enemy(target.identifier) else None
        if record is None:return 'normal'
        return record['metadata'].get('planned_mechanics', {}).get('stagger', {}).get('resistance', 'normal')

    def _try_stagger(self, action, actor, target, actual_hp_damage):
        if (not self.random_outcomes or self.lesson_guided or self.elemental_tutorial
                or action.reaction or action.action not in STAGGER_ACTIONS
                or not target.hp or actual_hp_damage <= 0 or target.atb <= 0
                or target.staggered_since_turn or target.identifier in action.stagger_checked):
            return
        action.stagger_checked += (target.identifier,)
        scale = incoming_stagger_scale(target.statuses)
        magnitude = roll_stagger(self.rng, self.outcome_profile(actor).stats,
                                 self._stagger_resistance(target),chance_scale=scale,magnitude_scale=scale)
        if magnitude is None:return
        before = target.atb
        target.atb = reduce_atb(before, magnitude)
        target.staggered_since_turn = True
        self.events.append({'type':'stagger', 'actor': actor.identifier,
                            'target': target.identifier, 'action': action.action,
                            'percent': magnitude, 'removed_percent': (before-target.atb)*100,
                            'before_atb': before, 'after_atb': target.atb})

    def _imbuement_element(self,action,actor):
        if action.reaction or action.kind!='physical':return None
        basic=self._counter_basic_action(actor) if self.is_enemy(actor.identifier) else self._action_id('attack',actor)
        if action.action!=basic:return None
        status=actor.statuses.get('elemental_imbuement')
        return status.parameters['element'] if status is not None else None

    def _damage_target(self, action, actor, target):
        """Resolve one hit; vulnerability modifies the complete hit once."""
        if (action.kind=='magical' and self.actions[action.action]['target']=='opponent'
                and action.reflected_from is None and actor.identifier!=target.identifier
                and 'reflect' in target.statuses):
            action.reflected_from=target.identifier
            self._status_changes(target,(target.statuses.remove('reflect',reason='consumed'),))
            self.events.append({'type':'status_triggered','target':target.identifier,
                                'status':'reflect','healing':0,'redirected_to':actor.identifier})
            target=actor
        outcome = self._roll_hit_outcome(action, actor, target)
        if outcome != 'landed':
            self.message = (actor.name+' misses '+target.name+'.' if outcome == 'miss'
                            else target.name+' dodges the attack.')
            self.events.append({'type': 'impact', 'actor': action.actor,
                'action': action.action, 'target': target.identifier, 'damage': 0,
                'remaining_hp': target.hp, 'guarded': False, 'hit': False,
                'outcome': outcome, **({'reflected_from':action.reflected_from} if action.reflected_from else {}), **({'counterattack': True} if action.reaction else {})})
            return 0
        protected = target.guarded
        calculator = physical_damage if action.kind in ('physical', 'spellblade') else magical_damage
        source = actor
        record = self.actions[action.action]
        potency = Fraction(str(record['potency']))*Fraction(action.potency_percent,100)
        if action.reaction:potency = Fraction(str(potency))*Fraction(str(action.counterattack_percent))/100
        element = action.element or record.get('element')
        affinity, absorbed = self._elemental_response(target, element)
        critical, crit_percent = self._roll_damage_critical(action, actor, affinity, absorbed)
        variance = self._roll_damage_variance(actor)
        defense = self._roll_defense_outcome(action, target)
        # A spellblade's element belongs only to its magical component.
        recovery = self._enemy_states.get(target.identifier)
        legacy_exposed = bool(recovery is not None and recovery.design is not None and recovery.vulnerable)
        physical = action.kind in ('physical','spellblade')
        damage_factor = incoming_damage_multiplier(target.statuses,physical=physical,
            absorbed=absorbed and action.kind!='spellblade',legacy_exposed=legacy_exposed)
        elemental_factor = elemental_status_multiplier(target.statuses,element,absorbed=absorbed)
        if action.kind!='spellblade':damage_factor*=elemental_factor
        damage = calculator(source, target, Fraction(str(potency))*damage_factor,
                            affinity=1 if action.kind == 'spellblade' else affinity,
                            protected=protected, variance_percent=variance,
                            critical=critical, critical_percent=crit_percent,
                            mitigation_percent=defense.mitigation_percent)
        healing = damage if absorbed and action.kind != 'spellblade' else 0
        if healing:damage = 0
        if action.kind == 'spellblade':
            bonus = magical_damage(source, target, Fraction(str(record['magical_potency']))*Fraction(action.potency_percent,100)*elemental_factor*
                                   incoming_damage_multiplier(target.statuses,physical=False,absorbed=absorbed,
                                                               legacy_exposed=legacy_exposed),
                                   affinity=affinity, protected=protected, variance_percent=variance,
                                   critical=critical and not absorbed, critical_percent=crit_percent)
            if absorbed:healing = bonus
            else:damage = min(NORMAL_DAMAGE_CAP, damage+bonus)
        enchanted = (not action.reaction and action.actor == 'player' and self.weapon_equipped
                     and action.kind == 'physical' and actor.aether_edge_hits > 0)
        if enchanted:
            bonus = magical_damage(actor, target, Fraction(str(self.actions['aether_edge']['potency']))*Fraction(action.potency_percent,100)*
                                   incoming_damage_multiplier(target.statuses,physical=False,
                                                               legacy_exposed=legacy_exposed),
                                   protected=protected, variance_percent=variance,
                                   critical=critical, critical_percent=crit_percent)
            damage = min(NORMAL_DAMAGE_CAP, damage+bonus)
            actor.aether_edge_hits -= 1
        imbuement=self._imbuement_element(action,actor)
        imbuement_damage=0
        imbuement_absorbed=False
        if imbuement is not None:
            imb_affinity,imbuement_absorbed=self._elemental_response(target,imbuement)
            imb_factor=elemental_status_multiplier(target.statuses,imbuement,absorbed=imbuement_absorbed)
            imb_power=Fraction(1,2)*Fraction(action.potency_percent,100)*imb_factor*incoming_damage_multiplier(
                target.statuses,physical=False,absorbed=imbuement_absorbed,legacy_exposed=legacy_exposed)
            bonus=magical_damage(actor,target,imb_power,affinity=imb_affinity,protected=protected,
                                variance_percent=variance,critical=critical and not imbuement_absorbed,
                                critical_percent=crit_percent)
            if imbuement_absorbed:healing+=bonus
            else:
                imbuement_damage=bonus
                damage=min(NORMAL_DAMAGE_CAP,damage+bonus)
        if self.is_enemy(target.identifier):
            state = self._enemy_states[target.identifier]
            if state.design is not None and state.vulnerable:
                factor = Fraction(str(state.design['recovery']['damage_taken_multiplier']))
                damage = min(NORMAL_DAMAGE_CAP, damage*factor.numerator//factor.denominator)
        if damage and 'guarded' in target.statuses:
            self._status_changes(target,(target.statuses.remove('guarded',reason='consumed'),))
        blocked = min(target.barrier, damage)
        if blocked:
            target.barrier -= blocked
            damage -= blocked
            self.events.append({'type': 'barrier_absorbed', 'actor': action.actor,
                'target': target.identifier, 'action': action.action,
                'amount': blocked, 'remaining': target.barrier})
            if not target.barrier:self._clear_barrier(target, 'depleted')
        mana_absorbed = 0
        if damage and 'mana_shield' in target.statuses:
            mana_absorbed = min(damage,target.mp*2)
            spent = (mana_absorbed+1)//2
            target.mp -= spent
            damage -= mana_absorbed
            if mana_absorbed:
                self.events.append({'type':'mana_shield_absorbed','target':target.identifier,
                    'actor':action.actor,'action':action.action,'amount':mana_absorbed,
                    'mp_spent':spent,'remaining_mp':target.mp})
            self._consume_empty_mana_shield(target)
        healing = round_half_up(Fraction(healing*self._healing_received_percent(target),100))
        actual_hp_damage,restored = self._apply_hp_damage(target,damage,healing)
        if target.identifier!=actor.identifier:action.hp_damage_total += actual_hp_damage
        target.guarded = False
        self.message = target.name+' takes '+str(damage)+' damage.'
        if restored:self.message += ' The element restores '+str(restored)+' HP.'
        event = {'type': 'impact', 'actor': action.actor, 'action': action.action,
                 'target': target.identifier, 'damage': damage,
                 'remaining_hp': target.hp, 'guarded': protected, 'actual_hp_damage':actual_hp_damage}
        if self.random_outcomes:event.update(hit=True, outcome='landed', critical=critical,
                                             variance_percent=variance)
        if action.reaction:event.update(counterattack=True)
        if defense.kind != 'none':event.update(defense_outcome=defense.kind,
                                             defense_mitigation_percent=defense.mitigation_percent)
        if absorbed:event.update(healing=restored, element=element, absorbed=True)
        if imbuement is not None:
            event.update(imbuement_element=imbuement,imbuement_damage=imbuement_damage)
            if imbuement_absorbed:event.update(healing=restored,imbuement_absorbed=True)
        if action.reflected_from is not None:event['reflected_from']=action.reflected_from
        if blocked:event['barrier_absorbed'] = blocked
        if mana_absorbed:event['mana_shield_absorbed'] = mana_absorbed
        if enchanted:event.update(aether_edge=True, remaining_hits=actor.aether_edge_hits)
        self.events.append(event)
        if not target.hp:self._handle_ko(target)
        if target.hp and actual_hp_damage:
            self._wake_on_damage(target)
            if (element == 'fire' and affinity and not absorbed
                    or imbuement=='fire' and imbuement_damage):self._thaw_on_fire(target)
        self._try_stagger(action, actor, target, actual_hp_damage)
        self._apply_authored_statuses(action,actor,target,'hp_damage',
                                      actual_hp_damage if not element or affinity and not absorbed else 0)
        self._queue_counterattack(action, actor, target)
        return damage

    def _handle_ko(self, target):
        target.atb = 0.0
        self._clear_barrier(target, 'ko')
        self._clear_buffs(target, 'ko')
        self._clear_statuses(target, 'ko')
        for member in (*self.party,*self.enemies):
            status=member.statuses.get('provoked')
            if status is not None and status.source_id==target.identifier:
                self._status_changes(member,(member.statuses.remove('provoked',reason='source_ko'),))
        for identifier, state in self._enemy_states.items():
            if state.provoked_by == target.identifier:
                self._clear_provoke(identifier, 'source_ko')
        if self.is_enemy(target.identifier):
            self._clear_provoke(target.identifier, 'ko')
            state = self._enemy_states[target.identifier]
            state.prepared_action = state.telegraphed_target = None
            state.response_actions = 0
            state.vulnerable = False
            self.selected_target = self._living_target()
            if not self.living_enemies:self._pending_outcome = 'victory'

    def _result(self, outcome):
        self._counter_queue.clear()
        if self.current_action is not None and self.current_action.kind == 'channel':
            self.last_action, self.current_action = self.current_action, None
        for state in self._enemy_states.values():
            if state.style == 'magical_offense' or state.design is not None:
                state.prepared_action = state.telegraphed_target = None
                state.response_actions = 0
                state.vulnerable = False
        for actor in (*self.party, *self.enemies):
            actor.aether_edge_hits = 0
            self._clear_barrier(actor, 'battle_end')
            self._clear_buffs(actor, 'battle_end')
            self._clear_statuses(actor, 'battle_end')
        for identifier in self._enemy_states:self._clear_provoke(identifier, 'battle_end')
        self.phase = outcome
        defeat = ('The party has fallen.' if len(self.party) > 1
                  else self.player.name+' has fallen.')
        self.message = {'victory': 'Victory!', 'defeat': defeat,
                        'fled': 'Escaped safely.'}[outcome]
        self.events.append({'type': 'result', 'outcome': outcome})

    def _advance_gauges(self, seconds, atb_multiplier=1.0):
        scaled_seconds = seconds*atb_multiplier
        for combatant in (*self.party, *self.enemies):
            if combatant.hp and (not self.aqua_edge_guided or combatant.identifier == 'player'):
                combatant.atb = min(1.0, combatant.atb+self.atb_rate(combatant)*scaled_seconds)
            if combatant.hp and atb_multiplier:
                self._status_changes(combatant, combatant.statuses.advance_charging(seconds))
    def _sync_party_activity(self):
        # A lesson cannot keep ordering an incapacitated character to act.
        # Release the companions without treating survival as a skill discovery.
        for member in self.party:
            if not member.hp:
                self._clear_barrier(member, 'ko')
                self._clear_buffs(member, 'ko')
                self._clear_statuses(member, 'ko')
        for enemy in self.enemies:
            if not enemy.hp:
                self._clear_barrier(enemy,'ko')
                self._clear_buffs(enemy,'ko')
                self._clear_statuses(enemy, 'ko')
        for member in (*self.party,*self.enemies):
            if 'provoked' in member.statuses and self._status_provoker(member) is None:
                self._status_changes(member,(member.statuses.remove('provoked',reason='source_ko'),))
        for identifier, state in self._enemy_states.items():
            provoker = self._party_actor(state.provoked_by) if state.provoked_by else None
            if state.provoked_by and (provoker is None or not provoker.hp):
                self._clear_provoke(identifier, 'source_ko')
        if self.lesson_guided and not self.player.hp:
            was_aqua = self.aqua_edge_guided
            self.spellblade_stage = self.aqua_edge_stage = None
            self.telegraphed_target = None
            if self.current_action is not None and self.current_action.actor == 'player':
                self.last_action, self.current_action = self.current_action, None
                self.phase = 'charging'
            elif self.waiting_for_player and self._active_actor == 'player':
                self.phase = 'charging'
            self.events.append({'type': 'aqua_edge_interrupted' if was_aqua else 'spellblade_interrupted',
                                'actor': 'player'})

    def _charging_candidates(self):
        return [*(member for member in self.party if member.hp
                  and (not self.aqua_edge_guided or member.identifier == 'player')),
                *(enemy for enemy in self.living_enemies if not self.aqua_edge_guided
                  and not self._enemy_response_pending(enemy.identifier))]

    def _time_to_ready(self, actor, atb_multiplier):
        if 'frozen' in actor.statuses:return math.inf
        rate = self.atb_rate(actor)*atb_multiplier
        if rate:return max(0., (1-actor.atb)/rate)
        return 0.0 if actor.atb+EPSILON>=1 else math.inf

    def _next_freeze_expiry(self, atb_multiplier):
        if not atb_multiplier:return math.inf
        frozen = (actor.statuses.get('frozen') for actor in (*self.party,*self.enemies)
                  if actor.hp and 'frozen' in actor.statuses)
        return min((status.remaining for status in frozen), default=math.inf)

    def charging_boundary_seconds(self, atb_multiplier=1.0):
        """Read the next charging cutoff without advancing any battle state.

        Presentation uses this boundary to order selector completion against
        gauge readiness. At a tie, readiness wins and the edit is discarded.
        Guided-lesson and marked-target restrictions match normal ATB choice.
        """
        if type(atb_multiplier) not in (int, float):raise TypeError('ATB multiplier must be numeric')
        if not math.isfinite(atb_multiplier) or atb_multiplier < 0:
            raise ValueError('Invalid ATB multiplier')
        if self.phase != 'charging':return math.inf
        readiness = min((self._time_to_ready(actor,atb_multiplier)
                         for actor in self._charging_candidates()), default=math.inf)
        return min(readiness,self._next_freeze_expiry(atb_multiplier))

    def update(self, seconds, *, atb_multiplier=1.0):
        """Consume wall time through exact boundaries; choice time is free.

        The global multiplier affects every charging gauge, but never action animations. Zero freezes charging while still
        allowing an already full gauge to act. Ready menus always pause gauges.
        """
        if type(seconds) not in (int, float):raise TypeError('Battle time must be numeric')
        if not math.isfinite(seconds) or seconds < 0:raise ValueError('Invalid battle time')
        if type(atb_multiplier) not in (int, float):raise TypeError('ATB multiplier must be numeric')
        if not math.isfinite(atb_multiplier) or atb_multiplier < 0:
            raise ValueError('Invalid ATB multiplier')
        self._sync_party_activity()
        self._sync_enemy_preparation()
        remaining = float(seconds)
        while True:
            if self.ended or self.waiting_for_player:return
            if self.phase == 'charging':
                living = [member for member in self.party if member.hp]
                if not living:
                    self._result('defeat')
                    return
                if not self.living_enemies:
                    self._result('victory')
                    return
                times = [(actor,self._time_to_ready(actor,atb_multiplier))
                         for actor in self._charging_candidates()]
                earliest = min((time for actor,time in times),default=math.inf)
                expiry = self._next_freeze_expiry(atb_multiplier)
                boundary = min(earliest,expiry)
                if math.isinf(boundary) or remaining+EPSILON < boundary:
                    self._advance_gauges(remaining,atb_multiplier)
                    return
                self._advance_gauges(boundary,atb_multiplier)
                remaining = max(0.,remaining-boundary)
                # A Frozen timer is a charge boundary, including when every
                # gauge is stopped. Recompute readiness with the thawed rates.
                if expiry <= earliest:continue
                member = next(actor for actor,time in times if time <= earliest+EPSILON)
                if self._skip_disabled_turn(member):continue
                if member in living:
                    member.atb = 1.0
                    self.gear_settling = False
                    if self.spellblade_guided and member.identifier != 'player':
                        self._start_action(member.identifier, 'guard')
                        continue
                    self._active_actor = member.identifier
                    provoker=self._status_provoker(member)
                    if provoker is not None:self.selected_target=provoker.identifier
                    self.phase = 'ready'
                    self.message = 'Choose an action.'
                    self.events.append({'type': 'player_ready', 'actor': member.identifier})
                    return
                member.atb = 1.0
                self._start_enemy_action(member.identifier)
            elif self.phase == 'acting':
                action = self.current_action
                actor = self.combatant(action.actor)
                if not action.resolved and action.elapsed+EPSILON >= action.impact_at:
                    event_start = len(self.events)
                    self._resolve_action()
                    # Presentation clocks advance by the caller's full frame,
                    # including time left unused at a ready/result boundary.
                    for event in self.events[event_start:]:
                        if (event['type'] in ('impact', 'stagger', 'skill_heal', 'barrier_applied', 'barrier_absorbed', 'mana_shield_absorbed', 'status_triggered',
                                              'buff_applied', 'provoke_applied', 'provoke_immune')
                                or event['type'] == 'telegraph'
                                and event.get('prepared_action')):
                            event['frame_age'] = remaining
                if action.elapsed+EPSILON >= action.duration:
                    action.elapsed = action.duration
                    # A terminal impact (or successful escape) ends combat
                    # before end-of-turn effects. Finish its animation, then
                    # clear battle-local statuses through the normal result.
                    if not action.reaction and self._pending_outcome is None:
                        self._complete_rig_turn(action)
                        self._complete_status_turn(action)
                    self.last_action, self.current_action = action, None
                    if not any(member.hp for member in self.party):
                        self._pending_outcome = 'defeat'
                    if self._pending_outcome is not None:
                        self._result(self._pending_outcome)
                        return
                    if action.kind == 'channel':
                        self.phase = 'charging'
                        self._start_enemy_action(action.actor)
                        continue
                    if self.is_enemy(action.actor) and not action.reaction:
                        self._enemy_states[action.actor].turns += 1
                    if (action.action == 'aqua_edge_attempt' and self.spellblade_stage == 'second_edge'
                            and self.player.hp):
                        self._start_action('player', 'aether_edge')
                    elif not self._start_next_counterattack():self.phase = 'charging'
                    continue
                boundary = action.duration if action.resolved else action.impact_at
                wait = max(0.0, boundary-action.elapsed)
                if remaining+EPSILON < wait:
                    action.elapsed += remaining
                    return
                action.elapsed = boundary
                remaining = max(0.0, remaining-wait)
