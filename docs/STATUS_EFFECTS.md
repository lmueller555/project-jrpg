# Combat status effects

**Status:** First-pass battle behavior implemented for all 65 registered effects
(2026-12-27). The playable source catalog deliberately assigns a subset to
existing abilities; effects without a source are available for later authored
abilities or items, not automatically obtainable in current gameplay.

The [combat guide](COMBAT.md) owns the current Wait-ATB runtime, including
charging, command decisions, impact and action completion. The
[damage formula](DAMAGE_FORMULA.md) owns per-hit arithmetic and caps; the
[rig guide](MIRA_RIG_COMBAT.md) owns Mira's existing barrier and allocation
rules. [Character abilities](CHARACTER_ABILITIES.md) owns skills and unlocks.
Status effects do not by themselves grant any character a new skill, item,
elemental affinity or equipment capability.

## Shared lifecycle foundation

The [status registry](../assets/combat/status_catalog.json) assigns stable
IDs, polarity and default turn/charging-time duration to all 65 definitions.
[StatusBook](../combat_statuses.py) stores battle-local applications, refreshes,
expiry, and removal; the battle owner advances that clock and clears it at KO
or battle end. Mira’s barrier and Lucan’s support skills now share this lifecycle while
retaining their existing behavior and compatible UI. New authored sources call the
battle owner’s `attempt_status_application`: it resolves one combined chance
(source chance × (1 − capped resistance)), respects explicit immunities, and
consumes Purity only when an otherwise successful harmful status would land.
The four existing bosses explicitly resist Stun, Sleep, Frozen and Provoked
via immunity; other ordinary harmful applications use the resistance roll.
The lower-level `apply_status` registers an already authorized application
and is not a substitute for evaluating an ordinary new ability source.

## Shared rules

- The roster contains 30 harmful and 35 beneficial status effects. Effects may
  be assigned to party members and enemies as appropriate; application sources,
  chances, durations not specified below, resistance tables and encounter
  tuning are still implementation/design work.
- Direct attribute modifiers use a standard 50% increase or decrease for
  Strength (`str`), Defense (`def`), Magick, Magick Defense, Spirit,
  Accuracy, Evasion and Luck. They
  modify effective battle ratings, not saved base growth or equipment.
  Retain the existing integer rounding and rating caps. The damage formula
  squares offense, so +50% Strength/Magick implies about 2.25 times damage
  before other modifiers, while −50% implies about one quarter. Do not
  silently replace the approved stat percentages with damage percentages.
- Haste and Slow change ATB charging rate directly, not the Speed rating.
  Haste and Slow are mutually exclusive and cancel one another; Frozen
  overrides charging and appearance while active. The exact resolution of
  simultaneous applications is still to be specified.
- Most durations are measured in the affected combatant's turns. A newly
  applied status does not consume a turn from its own creating action.
  Subsequent completed actions and forced skips advance that recipient's
  duration; other combatants' turns, configuration edits and UI navigation
  do not. Stun and Sleep consume a full gauge as a forced skip without spending MP
  or advancing an enemy action sequence; simultaneous Stun and Sleep count the
  same skipped turn. Frozen, Stun and Sleep prevent counterattacks.
  End-of-turn effects are evaluated once per applicable turn. Poison, Burn and
  Bleed use direct HP deltas, bypassing Guard and damage barriers; Fire
  immunity/absorption still applies to Burn. Boss-tier enemies take 20% of
  the normal percentage-based tick. Round half-up, with at least one point
  for positive damage. Regen, Refresh and Aether Leak use 5% of maximum
  HP/MP without a minimum and clamp to the actual resource bounds. They
  resolve in registry order with other ticks, cannot crit, and Regen cannot
  revive someone who was KO’d by an earlier tick. If an action has already
  decided the outcome (final enemy defeated, final party KO, or successful
  escape), finish its animation and resolve the result before any end-of-turn
  status effects; clear them through the normal battle-end cleanup instead.
  A lethal Bleed, Poison or Burn tick must not turn a finishing blow into a
  defeat. If combat is still ongoing, ticks and KO resolve normally, including
  on skipped turns; final-party KO takes precedence over a genuinely
  simultaneous enemy KO. A newly applied status must not accidentally tick
  or expire twice.
- Frozen instead uses active charging time. Its base duration is 20 charging
  seconds; menus, action animations, explicit pause, focus loss and results
  do not consume it. The charging clock must still advance for its duration
  when ATB progress is stopped by Frozen, so a frozen battle cannot deadlock.
- Reapplying the same status refreshes duration rather than stacking identical
  copies. Different statuses can coexist (for example Poison and Regen).
  Same-stat buff/debuff combination precedence and refresh rules for
  differently parameterized instances require explicit implementation
  decisions rather than implicit multipliers.
- All temporary statuses are battle-local. Preserve the current KO cleanup
  for existing buffs/barriers and clear temporary effects at battle end;
  broader KO/revival and persistence policy must be addressed when
  implementing the system. Do not add new saved progression from status
  effects or change existing entry-checkpoint/retry semantics.
- Strong bosses should resist or be immune to hard crowd control. Boss
  damage-over-time scaling must be designed separately so percent-of-max-HP
  effects cannot trivialize encounters. Existing Provoke immunity for
  minibosses and bosses remains in force unless deliberately changed.
- The [combat RNG design](COMBAT_OUTCOMES.md) owns chance and magnitude
  baselines, hard caps, eligibility and outcome precedence. Accuracy, Evasion
  and Luck modify effective ratings; other outcome modifiers use relative
  50% changes to the specified chance or magnitude, not percentage points.
  They do not grant otherwise ineligible outcomes. Apply final caps after
  modifiers; exact rating-to-chance scaling and opposing status interactions
  remain implementation decisions.

## ATB gauge and status presentation

| Condition | Gauge appearance | Charge multiplier |
| --- | --- | ---: |
| Normal | Yellow | 1.00 |
| Haste | Red | 1.50 |
| Slow | Blue | 0.70 |
| Frozen | White with animated ice particles | 0.00 |

Haste/Slow multiply the normal charging rate, currently
`0.12 + 0.004 × Speed` per second, without changing the exact readiness
boundary or other actors' normal rate. At Speed 10, a full empty-to-ready
charge takes 6.25 seconds normally, about 4.17 with Haste and 8.93 with Slow,
before other charging modifiers. Frozen holds current gauge progress and
takes presentation precedence. When Frozen ends, restore the appropriate
remaining status color and charge rate, or normal yellow if none applies.

The shipped [Option B status HUD](STATUS_ICON_ART.md) uses the 65 approved
pixel-art glyphs, separate beneficial and harmful rails, numeric turn counters
(active charging seconds with an s for Frozen), measured overflow and a
paused grouped inspector. Icons use distinct shapes as well as color, and
accessible effect descriptions/tooltips retain explicit duration units. Draw ice particles around the white ATB gauge
without obscuring its fill or nearby HP/MP values. Pause particles with battle
time; Reduced Motion should retain the white icy appearance with restrained
or static particles. Preserve current party-column and text-size behavior.
Displayed enemy ATB gauges (group and selected cave encounters) use the same
visuals; other encounters retain their original enemy readouts.

## Harmful statuses (30)

| Status | Intended effect |
| --- | --- |
| Poison | Lose 5% of maximum HP at the end of each turn. |
| Burn | Take 3% maximum HP as periodic Fire damage at the end of each turn, respecting elemental affinities (initial tuning). |
| Bleed | Lose 3% maximum HP on each completed offensive turn (initial tuning); Guard, healing, forced skips and free counterattacks do not trigger it. |
| Slow | ATB charges 30% slower (×0.70). |
| Stun | Forfeit the next ATB turn. |
| Sleep | Unable to act for up to two turns; taking actual HP damage wakes the target, not a fully absorbed hit. |
| Frozen | ATB stops charging for 20 active charging seconds; Fire damage can thaw the target early. |
| Silence | Prevents magical, spellblade and failed elemental techniques such as Aqua Edge; physical attacks remain available. Silenced enemies cancel held magical preparations and use a physical fallback or Guard. |
| Jammed | Prevents changing character-specific combat configuration, such as Caelan's gem focus or Mira's rig allocation. Existing applied configuration remains usable. |
| Weakened | Strength reduced by 50%. |
| Dulled Aether | Magick reduced by 50%. |
| Sundered | Physical Defense reduced by 50%. |
| Unraveled | Magick Defense reduced by 50%. |
| Wither | Healing received reduced by 50%, including direct heals, healing items, Regen and elemental absorption. Apply before the missing-HP clamp; MP recovery is unchanged. |
| Aether Leak | Lose 5% of maximum MP at the end of each turn. |
| Curse | Skill/spell MP costs increased by 50%; cancels numerically with Clarity. |
| Exposed | Incoming damage increased by 50%. Equivalent in magnitude to existing boss exhaustion; if exhaustion is already active, use its existing factor only. Independent Guard, Guarded and applicable Protect/Shell multiply together before rounding. |
| Elemental Fracture | Increases damage received from one specified element by 50% (initial tuning) without turning an existing immunity or absorption into damage. |
| Guardbreak | Prevents the use of Guard. Existing barriers still function. |
| Provoked | Directs single-target hostile actions toward a living opposing source, consistent with Lucan's existing skill and its immunity rules. The newest application replaces a legacy Provoke; source KO releases the target. |
| Blinded | Accuracy reduced by 50%. |
| Hindered | Evasion reduced by 50%. |
| Jinxed | Luck reduced by 50%, decreasing critical hit and critical healing chances. |
| Blunted | Critical damage bonus above the normal 100% hit reduced by 50%. |
| Compromised | Block chance reduced by 50%. |
| Battered Shield | Block damage mitigation reduced by 50%. |
| Off-Balance | Parry chance reduced by 50%. |
| Hesitant | Counterattack chance reduced by 50%. |
| Unsteady | Incoming stagger chance and full-gauge ATB loss increased by 50%, before final caps; cancels Unshakable. |
| Susceptible | Harmful status resistance chance reduced by 50%. |

## Beneficial statuses (35)

| Status | Intended effect |
| --- | --- |
| Regen | Restore 5% of maximum HP at the end of each turn. |
| Refresh | Restore 5% of maximum MP at the end of each turn. |
| Haste | ATB charges 50% faster (×1.50). |
| Inspire | Strength increased by 50%; already supported by Lucan's skill. |
| Bolster | Physical Defense increased by 50%; already supported by Lucan's skill. |
| Attunement | Magick increased by 50%. |
| Aether Ward | Magick Defense increased by 50%. |
| Grace | Spirit increased by 50%, improving Spirit-based healing. |
| Barrier | Absorbs incoming damage up to a specified positive HP pool, sharing Mira's Bulwark pool. Reapply to refresh duration and keep the stronger remaining pool rather than stacking. |
| Guarded | Halves damage from the next landed damaging action before barriers, then consumes itself once. Independent from the existing Guard command; misses, dodges, immunity and pure absorption do not consume it. |
| Elemental Ward | Reduces damage received from one specified element by 50%; cancels a matching Elemental Fracture additively. Both modify the matching component only, including Burn. Immunity and absorption are unchanged. |
| Clarity | Skill/spell MP costs reduced by 50%. |
| Siphon | Restore HP equal to 20% of the actual opposing HP damage dealt by an action, including a counterattack. Sum all recipients before rounding; no healing for overkill, barriers, missed hits, self-damage or periodic ticks. Wither reduces the heal. |
| Resolve | Survive one otherwise fatal HP loss with 1 HP (including a periodic tick); consumed after barriers and Mana Shield when activated. |
| Purity | Prevents the next harmful status application; consumed on activation. |
| Protect | Reduces incoming physical damage by 50%, including the physical component of hybrid hits. |
| Shell | Reduces incoming magical damage by 50%, including the magical component of hybrid hits; does not reduce elemental absorption. |
| Counterstance | Automatically retaliate against a landed physical attack with a half-potency physical strike, without spending ATB. |
| Reflect | Redirects the next single-target, purely magical damaging attack back at its caster before hit resolution; consumed once, with no recursive reflection. Hybrid and area attacks do not trigger it. |
| Tenacity | Halves the duration of newly applied or refreshed harmful statuses; round recipient turns upward to a minimum of one (3→2, 1→1), charging seconds exactly in half. Existing effects remain unchanged. |
| Renewal | Removes one harmful status at the end of each subsequent recipient turn, after prior periodic effects and before duration decrement. Select the first active harmful effect in registry order; legacy Provoke is eligible if no registry harmful effect remains. |
| Mana Shield | Redirects HP damage remaining after barriers into MP, absorbing two damage per MP spent until MP is depleted. Odd damage spends one MP for the final point, and depletion consumes the status. |
| Elemental Imbuement | Normal basic attacks deal an additional magical component of a specified element at 0.5 potency, sharing the original hit outcome and damage cap. Elemental affinity, Ward/Fracture and magical protection apply to this component. Does not apply to free counters or Spellblade Edges. |
| Overcharge | Increases all damaging components of the next normal offensive action by 50%; consumed when the action starts, including if it misses. A free counterattack or Guard does not consume it. |
| Second Wind | When HP crosses from at least 25% to below 25%, restore 20% of maximum HP if the character survived the loss; consumed on activation. Wither reduces this heal. Resolve can save the target before Second Wind triggers. |
| Precision | Accuracy increased by 50%. |
| Nimble | Evasion increased by 50%. |
| Fortune | Luck increased by 50%, improving critical hit and critical healing chances. |
| Keen Edge | Critical damage bonus above the normal 100% hit increased by 50%. |
| Shield Mastery | Block chance increased by 50%. |
| Reinforced | Block damage mitigation increased by 50%. |
| Deflection | Parry chance increased by 50%. |
| Riposte | Counterattack chance increased by 50%. |
| Unshakable | Incoming stagger chance and full-gauge ATB loss reduced by 50%, before final caps; cancels Unsteady. |
| Resilient | Harmful status resistance chance increased by 50%; cancels Susceptible before the 50% cap. Immunity, guaranteed sources and Purity retain precedence. |

Keen Edge/Blunted modify only the critical bonus above 100%; Shield Mastery/Compromised, Reinforced/Battered Shield, Deflection/Off-Balance and Riposte/Hesitant modify their matching pre-status outcome percentage. Opposite statuses cancel additively, final caps apply once, and none of these effects grant a missing shield/parry/counterattack capability. Counterstance still supplies its explicit automatic half-potency reaction.

## Integration boundaries and remaining tuning

The shared model implements the roster, lifecycle, probability and interaction
rules. Mira’s pool, Lucan’s support skills, Guard and boss exhaustion retain
their existing behavior; the status versions do not stack duplicate effects.
The runtime keeps elemental affinities, absorption and immunity separate from
physical/magical components, and resolves protection, absorption, prevention
and actual HP loss in the documented order. Status effects are battle-local
and never change persistent progression or saved equipment.

The current source assignments and periodic values are first-pass tuning.
Additional abilities, items, shield equipment, passive counterattack sources
and encounter-specific immunity/resistance should be designed deliberately.
No shield item or slot is implicitly created by Shield Mastery; no ordinary
counterattack capability is granted by Riposte. Future work should refine
late-game encounter health/damage/ability pacing using the balance findings
in [Combat implementation and acceptance](COMBAT_IMPLEMENTATION.md#integrated-balance-witness).
The runtime inspector shows effects even when no source is currently assigned.

## Initial playable-character application sources

These sources operate in live encounters, not forced teaching sequences.
A damaging source rolls once per recipient after actual opposing HP loss;
a healing source requires actual HP restoration. Misses, absorption,
fully shielded hits, immune/absorbed elemental components, reflection, counterattacks and KO recipients do not
apply new statuses. Listed chances are prototype source chances before
harmful resistance; Purity and explicit immunity still apply.

| Existing ability | Condition | Status | Source chance |
| --- | --- | --- | ---: |
| Flame Edge | Actual HP damage | Burn | 30% |
| Ice Edge | Actual HP damage | Frozen | 15% |
| Mira Arc Discharge | Actual HP damage | Stun | 15% |
| Mira Repair Pulse | Actual HP restored | Regen | 25% |
| Lucan Inspire / Bolster | Existing skill | Inspire / Bolster (five recipient turns) | Guaranteed |
| Lucan Provoke | Existing target eligibility | Provoked (five recipient turns) | Guaranteed |

The Lucan skills use the shared status owner and maintain their existing
presentation and rounding. No new techniques are auto-learned and no
previously learned abilities change. Other effects remain supported for
future authored abilities/items rather than being assigned arbitrarily.


## Initial Bestiary status application sources

Each currently defined species has at least one deliberate, conservative
source on an existing attack. The authored action sequence, elemental
identity, MP costs, level ranges and encounter rewards are unchanged.
Chance is per eligible damaged recipient, including independent rolls on
an area attack, not a roll against the entire party at once. Forced
teaching encounters retain their original choreography and outcomes.

| Bestiary species | Existing attack | Status | Source chance | Duration |
| --- | --- | --- | ---: | --- |
| Bat | Bite | Bleed | 12% | 3 turns |
| Ridgeback Tusker | Bankbreaker Charge | Weakened | 15% | 2 turns |
| Cave Bat | Wing Gust | Slow | 15% | 3 turns |
| Lithrusk | Shell Bash | Sundered | 20% | 2 turns |
| Veylume | Veinflash | Aether Leak | 25% | 3 turns |
| Vespermaw | Ruinous Pounce | Exposed | 20% | 2 turns |
| Embravyr | Emberwash | Burn | 30% | 3 turns |
| Nivareth | Rime Needle | Slow | 20% | 3 turns |
| Nivareth | Glassfall | Frozen | 15% | 20 active charging seconds |

All values are initial gameplay tuning, not a claim of final encounter
balance. assets/combat/status_sources.json is the canonical executable
source table. Its loader rejects unrecognized species, duplicate sources,
mismatched trigger types, and attacks not owned by that species in the
Bestiary.
