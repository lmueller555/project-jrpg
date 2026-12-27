# Combat overhaul implementation backlog

Status: 2026-12-27 implementation plan. The approved balance targets in
[combat outcomes](COMBAT_OUTCOMES.md) and [status effects](STATUS_EFFECTS.md)
remain authoritative. The following operational defaults resolve the formulas
for the first implementation pass; they are reversible balance choices, not
new narrative canon or claims about current runtime. Keep the existing
[damage arithmetic](DAMAGE_FORMULA.md), [leveling](LEVELING.md) and
[combat runtime](COMBAT.md) contracts unless an explicit scoped migration
changes them.

## Common numerical contract

- Keep the eleven primary ratings and their existing IDs. Use the mean of
  the **unrounded natural** five-character growth curves at a specified level
  as the fixed rating reference (Caelan, Mira, Lucan, Rhea, Edran; never the
  active party). Do not include enemy's existing 1.25 growth multiplier,
  equipment or temporary statuses in this reference.
- For an attack at a specific target, let A = effective attacker Accuracy /
  reference Accuracy at target level; E = effective defender Evasion /
  reference Evasion at target level. For crits and crit healing, let L =
  effective Luck / reference Luck at the acting character's level.
- Miss = 0.05 / A; Dodge = 0.05 × E / A; critical and critical healing base
  occurrence = 0.05 × L. Apply the existing approved baseline values and
  caps. In implementation, evaluate non-eligible outcomes as zero before
  capping; when Accuracy is zero, use effective Accuracy of at least 1
  for division (not as a saved attribute adjustment). Reference values
  must be finite and positive. If Miss + Dodge exceeds 0.50 after individual
  caps and modifiers, scale both proportionally to sum to 0.50.
  Use one uniform draw for the categorical Miss/Dodge/landed result.
- At A=1, E=1, 90% of ordinary eligible attacks land; at A=0.5, E=1,
  80%; at A=1.5, E=1, 93.333%; at A=2, E=1, 95%. L=1 means
  5% critical chance; L=2 means 10%. No intermediate probability rounding.
- Represent secondary chance/mitigation magnitudes as bounded numeric
  values, not primary growth ratings. Equipment, traits and authored
  overrides supply base values explicitly. Apply named status changes to
  the pre-status effective value; opposite +50%/−50% statuses on a single
  quantity cancel numerically (additive relative bonuses, not 1.5×0.5).
  Apply final chance and magnitude caps once. For crit damage, operate on
  the bonus above 1.0. Do not turn a negative damage multiplier into damage.
- For primary ratings, compute temporary modifiers from non-status
  effective ratings and retain the existing attribute caps, half-up rating
  rounding, and nonnegative effective ratings. Never overwrite growth or
  persistent equipment sources. Temporary bonuses must not be serialized as
  permanent progression.

## Initial interaction contract

- Use one battle-owned RNG; each actual hit/recipient resolves only once at the
  authored impact. Avoidance first, then eligible crit and variance; on
  eligible landed physical hits assess Parry before Block, skip Block if
  parried. Do not generate random rolls for decorative particles, failed
  targeting, invalid or scripted fixed actions. Keep hybrid components
  together for their single outcome and composed damage cap, respecting
  distinct physical and magical mitigation eligibility.
- Preserve guaranteed authored story outcomes and existing enemy immunities.
  Ordinary directly aimed damaging actions can miss, with physical dodge
  eligibility where authored. Direct ordinary healing can crit; periodic
  heals, fixed restoration, resource transfer and absorption do not crit
  by default. Mark exceptions in ability data rather than infer them from
  animation names. Damage multipliers precede rounding and cap; Guard and
  eligible protection/mitigation precede barrier and Mana Shield absorption;
  resolve lethal prevention before committing KO; apply surviving-hit
  reactive healing after the HP change. Preserve current Mira/Guard behavior
  exactly until the relevant PR introduces a tested migration.
- A random harmful application uses its authored source chance ×
  (1 − effective resistance), with one resolution per source and recipient.
  Explicit immunity wins; Purity only consumes when an otherwise successful
  harmful application would land. Guaranteed authored applications are
  explicitly defined, not created by exceeding probability caps. Beneficial
  applications do not roll harmful-status resistance. Authored immunities
  and cleansing take precedence over an otherwise eligible application.
- Ordinary status durations without an authored value initially use three
  subsequent recipient turns. Never decrement the creating action; forced
  skipped turns count. Frozen uses active charging seconds as approved.
  Reapplication refreshes, not stacks. Named opposites follow the approved
  Haste/Slow cancellation and the additive modifier rule above. End-turn
  periodic damage and resource/HP recovery each resolve only once; harmful
  expiration does not create a separate action. Use explicit deterministic
  ordering by status registry order and report simultaneous boundary outcomes.
  Existing authored durations and one-use statuses override the default.
  KO/exit clear battle-local effects, never persistent learned abilities.
- Periodic damage defaults for still-unassigned effects are deliberately
  conservative tuning targets: Burn 3% max HP per recipient turn as Fire
  damage respecting elemental response, Bleed 3% max HP per offensive action.
  Round resource deltas half-up and clamp to the legal range; nonzero
  eligible periodic damage is at least one. On boss percentage-HP damage
  use an explicit authored multiplier (default 0.2 for such periodic
  effects); do not make boss immunity or tick scaling depend on a name.
  Initial Elemental Fracture is +50% damage of the specified element;
  immunity and absorption remain separate.
- Counterattack at most once per defender per provoking action, with
  no recursive reaction or ATB cost. Counterstance provides its authored
  reaction instead of an additional random counterattack. Stagger at most
  once per target per source action, and after a successful stagger the
  target cannot be staggered again until it next completes or forfeits a
  turn. Do not interrupt an already executing action. Stagger subtracts a
  fraction of the full gauge, floored at zero. Use explicit boss resistance/
  immunity and preserve required story triggers; do not introduce a
  permanent charge lock.

Exact input eligibility, source chances and new ability assignments belong
to the focused integration PRs; when a story-specific decision is material
and unclear, leave that source unused rather than change live narrative
progression. Every new module needs deterministic tests and every runtime
migration needs a test through the battle owner. Never treat a design document
as live implementation.

## Dependency-ordered PR queue

Use one focused branch/PR per numbered row. Source of progress is the actual
merged pull requests and their tested exact heads; no item is complete merely
because tentative code exists. Sequential dependencies may be relaxed only
where prerequisites are already integrated, without merging untested changes.

| # | Scope | Dependencies | Observable acceptance |
| ---: | --- | --- | --- |
| 01 | Formula/interaction contract and backlog | #701, #702 | Canonical references, 32 enumerated items, numeric outcome fixtures |
| 02 | Secondary definitions/defaults/caps | 01 | Validated all 16 values and zero eligibility |
| 03 | Character and Bestiary overrides | 02 | Five profiles and eight enemies decode; old records remain valid |
| 04 | Probability formula module | 02,03 | Rating/level reference fixtures, zero safety and capped categorical probabilities |
| 05 | Battle status lifecycle | 02,03 | Refresh, skip, expiry, KO/exit and no persistence leaks |
| 06 | Temporary primary-attribute modifiers | 04,05 | All approved ±50% rating effects, caps and exact restoration |
| 07 | Miss/Dodge | 04,06 | Real impact yields distinct zero-damage outcomes, combined cap |
| 08 | Critical damage and variance | 07 | Landed-only crit, exact multipliers, hybrid/cap preserved |
| 09 | Critical healing | 04,06 | Direct heal crits and missing-HP clamp; periodic excludes |
| 10 | Parry/Block | 07,08 | Eligibility, exclusive roll precedence, mitigation caps |
| 11 | Counterattack | 10 | One reaction per action, no recursion or ATB expenditure |
| 12 | Stagger | 07 | Full-gauge subtraction, cap, immunity and no charge lock |
| 13 | Status application/resistance/Purity | 05,07 | Seeded resistance, immunity, no accidental purity consumption |
| 14 | Haste/Slow/Frozen | 05,12 | Active gauge rates/colors, Frozen 20 active seconds, no deadlock |
| 15 | Stun/Sleep | 13,14 | Forced turn skip, HP wake and expiry semantics |
| 16 | Poison/Burn/Bleed | 13 | Exact tick/action triggers, affinity and boss scaling |
| 17 | Regen/Refresh/Aether Leak | 13 | Once-per-turn bounded HP/MP changes |
| 18 | Silence/Jammed/Guardbreak/Provoked | 13 | Ability/config/Guard restriction, forced targeting and immunity |
| 19 | Wither/Curse/Clarity | 09,13 | Bounded healing and MP cost modifiers |
| 20 | Exposed/Protect/Shell/Guarded | 08,10,13 | Damage modifiers and one-use Guard without duplicate exposure |
| 21 | Elemental Ward/Fracture | 20 | Element-specific modifiers never convert immunity/absorption |
| 22 | Barrier/Mana Shield | 20,21 | Absorption order, resource accounting and Mira compatibility |
| 23 | Resolve/Second Wind | 22 | Fatal-hit and threshold effects consume exactly once |
| 24 | Siphon/Overcharge | 22,23 | Actual HP damage healing and single-action potency |
| 25 | Reflect/Elemental Imbuement | 21,24 | No reflection recursion; correct hybrid damage and cap |
| 26 | Tenacity/Renewal | 13,25 | Status duration and deterministic cleanse behavior |
| 27 | Critical/block/parry/counter modifiers | 06,08,10,11,26 | All ten relevant outcome statuses respect final caps and eligibility |
| 28 | Stagger and resistance modifiers | 12,13,26 | Four statuses modify specified quantities and obey caps |
| 29 | Combat presentation | 14–28 | Readable feedback, icons, duration, accessible UI and Reduced Motion |
| 30 | Playable-character ability sources | 29 | Explicitly authored sources, unchanged learned history/tutorials |
| 31 | Bestiary ability sources | 29 | Authored enemy capabilities, boss restrictions and readable cues |
| 32 | Integrated balance/regression | 30,31 | Exact head tests, levels 1/25/50/75/100, live battle entry, save/reward regression |

For every implementation PR, verify the changed behavior with focused tests,
check integration and any applicable visual evidence, inspect the final diff,
merge via PR only, and verify the resulting main. Stop if a required check
fails; resume from the exact branch rather than abandoning the work.
