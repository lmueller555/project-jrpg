# Combat RNG outcomes

**Status:** First-pass runtime implementation (2026-12-27). These are the
canonical outcome values, caps, and eligibility rules. The world encounter
factory enables them in live combat; explicit deterministic model fixtures
can retain their historical behavior.
The [combat guide](COMBAT.md) describes the live Wait-ATB runtime; the
[damage formula](DAMAGE_FORMULA.md) describes today's damage arithmetic;
the [status roster](STATUS_EFFECTS.md) owns named temporary effects.
The [implementation backlog](COMBAT_IMPLEMENTATION.md) records the first-pass
formula and interaction contract and the 32 dependency-ordered PRs.

## Baselines and hard caps

Baseline chances describe ordinary, eligible outcomes before equipment,
passives, matchup adjustments and temporary statuses. A combatant without
the relevant capability has no chance of an ineligible outcome, regardless of
bonuses. Percentage chance and percentage magnitude are distinct.

| Outcome or magnitude | Baseline | Hard cap |
| --- | ---: | ---: |
| Damage variance | 95–105% (±5%) | 90–110% (±10%) |
| Miss chance | 5% | 50% |
| Dodge chance | 5% | 50% |
| Critical hit chance | 5% | 35% |
| Critical damage (total multiplier) | 150% | 200% |
| Shield block chance | 25% | 75% |
| Shield block damage reduction | 30% | 65% |
| Parry chance | 3% | 50% |
| Parry damage reduction | 50% | 50% |
| Counterattack chance | 5% | 20% |
| Counterattack damage (relative to normal attack) | 50% | 100% |
| Stagger chance | 3% | 15% |
| Stagger ATB reduction (fraction of full gauge) | 25% | 75% |
| Critical healing chance | 5% | 35% |
| Critical healing (total multiplier) | 150% | 200% |
| Harmful status resistance chance | 5% | 50% |

Apply the hard caps after equipment, passives, matchup and status modifiers.
Clamp chance and mitigation to nonnegative values. A cap is a ceiling, not an
additional bonus or a target every build should reach. Preserve the existing
9,999 per-hit damage cap (99,999 only with the supported cap-break option);
the variance cap above is a separate concept.

## Authoring profiles

The [outcome stat catalog](../assets/combat/outcome_stats.json) holds shared
baselines and bounds. The [outcome profile catalog](../assets/combat/outcome_profiles.json)
is a companion dictionary covering exactly the character and Bestiary rosters.
It provides sparse baseline overrides and explicit passive parry/counterattack
capabilities without changing eleven-attribute growth, fixed enemy records,
ability unlocks or saves. Current profiles inherit the approved defaults and explicitly identify boss
status immunities. Live rolls consume these profiles, effective ratings, and
actual capability/ability eligibility. Shield block still requires shield
equipment (none authored yet), the equipped gearblade can parry, and stagger
requires an eligible action. Ordinary counterattack needs an explicit passive;
Counterstance is its own automatic reaction.

## Resolution rules

### Miss, Dodge and hit eligibility

- Miss and Dodge are distinct outcomes: an attack fails to connect, or the
  defender actively evades it. Either yields zero damage from that attempted
  hit. Accuracy and Evasion inform these probabilities.
- The two outcomes are mutually exclusive and share a 50% absolute
  combined avoidance cap, in addition to their individual 50% caps.
  For an ordinary attack eligible for both rolls against an equally matched
  target, 5% Miss plus 5% Dodge yields 90% landed hits. Treat these as
  percentages of attempts, not two successive conditional 5% rolls.
  If both chances together exceed the cap, preserve the combined cap and
  the hit floor; scale both probabilities proportionately to sum to 50%.
- Dodge is only available against attacks that can physically be evaded.
  Ability-specific eligibility, guaranteed/scripted outcomes, elemental
  immunity and absorption are separate from ordinary random avoidance.
  Do not make the guided opening encounter impossible to complete.

### Critical hits and healing

- Resolve critical hits only for genuine landed, eligible damaging hits.
  Crit amplifies the hit's damage, not its chance to connect. At the
  baseline, a pre-critical damage value of 100 becomes 150 before other
  applicable modifiers and rounding/capping.
- Eligible direct healing can crit for 150% baseline healing, capped at
  200%; actual HP restored cannot exceed missing HP.
- Luck influences critical hit and critical healing chances. Normalize its
  contribution against expected level-appropriate values using the
  [existing progression curves](LEVELING.md) so that natural leveling alone
  does not automatically reach the chance cap. The implemented level-normalized formula is in
  [combat probability rules](COMBAT_IMPLEMENTATION.md).

### Parry and shield block

- Evaluate Parry first on a landed, eligible attack. A successful parry
  reduces the damage by 50% and **skips the shield Block roll entirely**.
- Only an unparried eligible hit can roll Block. Successful Block reduces
  the damage by the effective block mitigation (30% baseline).
- The outcomes cannot stack. Their individual caps are 50% Parry and 75%
  conditional Block; there is no separate shared Block + Parry cap.
  Example with both capabilities at baseline: of 100 eligible landed hits,
  expect 3 parries and 24.25 blocks (25% of the remaining 97).
- Block requires an eligible shield; Parry requires an appropriate equipment,
  ability or passive capability. Neither is granted universally.
  Guard remains an intentional command, separate from a random block.
  Other protection and barrier ordering must preserve the existing damage
  and mitigation contracts.

### Counterattack and stagger

- Random Counterattack requires an appropriate equipment, ability or passive
  capability; it uses the chance and damage caps above. Do not grant a
  universal reaction to all fighters.
- A counterattack cannot trigger another counterattack. It does not spend
  the defender's ATB for an ordinary turn. The existing planned Counterstance
  is a separately authored automatic reaction, not a second random roll
  or an extra reaction to the same triggering hit.
- Stagger is only available to attacks marked as capable of staggering.
  A successful stagger removes 25 percentage points of the target's full
  ATB gauge at baseline, not 25% of its current charge. At the hard cap it
  removes 75 percentage points. Never reduce the gauge below zero.
  Example: a gauge at 60% becomes 35% at baseline, or 0% at maximum
  stagger. Stagger must not repeatedly interrupt an action already executing.
  Define multi-hit and repeated-stagger safeguards before implementation.

### Status resistance and multiple hits

- Each harmful-status source has its own application chance. A target's
  resistance modifies the chance of an eligible harmful application (5%
  baseline, 50% cap); ordinary status resistance cannot grant immunity
  by chance stacking. Explicit immunities and guaranteed effects follow
  their authored rules. Beneficial applications are not rolled against
  harmful-status resistance.
- Resolve each genuine hit independently. An animation's particles or
  decorative strikes must not create extra rolls. A single hybrid Spellblade
  hit shares its hit, crit and variance result across its physical and
  magical components and retains its single composed damage cap. Preserve
  component-specific affinities and absorption.

## Status interactions

The 20 outcome-related statuses in [STATUS_EFFECTS.md](STATUS_EFFECTS.md)
modify effective ratings, chances or magnitudes. Chance/magnitude bonuses
of 50% are relative multipliers, not additions of 50 percentage points.
A 25% Block chance with Shield Mastery becomes 37.5%; Reinforced changes
30% block mitigation to 45%. Keen Edge modifies the **bonus** over the
normal 100% hit: +50% of the existing 50% bonus gives 175% total critical
damage; Blunted gives 125% total. These modifiers do not grant otherwise
ineligible outcomes and still obey final caps.

## Implementation boundaries and acceptance

The damage backend accepts capped 90–110% variance (ordinary roll 95–105),
caller-selected 100–200% critical multipliers (150% default) and zero damage
on misses; it does not itself choose outcomes.
The live action path uses the existing variance and now resolves Miss/Dodge
for ordinary eligible attacks using the [level-normalized formulas](../combat_probabilities.py)
and [authored action eligibility](../assets/combat/avoidance_eligibility.json).
Ordinary targeted physical and hybrid attacks may miss or be dodged; targeted
magicks may miss but are not physically dodged. Existing telegraphed heavy
strikes, party-wide attacks and active guided lessons preserve guaranteed
resolution. The real world encounter owner enables random outcomes and
supplies party levels; direct BattleModel construction defaults to the legacy
deterministic outcome mode for historical fixtures. Eligible landed hits also
roll Luck-based critical damage using the independent
[critical eligibility catalog](../assets/combat/critical_eligibility.json).
A hybrid shares one critical and variance outcome; absorbed components do
not receive critical damage amplification. Eligible direct healing (Repair
Pulse) now rolls Luck-based healing crits, applies 150% baseline / 200% cap
before missing-HP clamping, and skips zero-restoration, periodic, item and
absorption events. Eligible landed physical/hybrid components now resolve
Parry ahead of conditional shield Block; mitigation precedes rounding, caps
and barriers. An equipped Mira’s Blade (Caelan’s gearblade) grants Parry
through the [equipment capability catalog](../assets/combat/equipment_outcome_capabilities.json).
No existing authored shield item or shield slot is available in the game;
Block is supported by the outcome resolver and a trusted equipped-shield
snapshot, but is not granted by ordinary armor, Guard or Mira’s barrier.
Counterattack now resolves the separately queued, normal-ATB-free physical
reaction at its own authored impact. An eligible equipped/passive source may
roll the 5% baseline / 20% cap with 50% baseline / 100% damage cap; the existing
Counterstance status gives its separate guaranteed half-potency reaction
instead. No reaction consumes an ordinary turn, recursively counters, or
retargets to an unrelated combatant. No new equipment grants a random counter
yet; actual source assignments remain a later integration task. Stagger
is live for [explicitly capable actions](../assets/combat/stagger_eligibility.json)
when an eligible landed hit causes actual HP loss to a charging, surviving
target. Low / normal / high Bestiary resistance maps to ×1.5 / ×1 / ×0.5
chance as initial tuning, with the final 15% chance cap. The original
action can attempt at most once per target, and a successfully staggered
target is protected from repeated stagger until its next completed/forfeited
turn. Guided lessons, reactions, misses, full absorption and empty gauges
do not roll. The popup reports the actual amount of gauge removed. Harmful
status application now uses a single source/resistance draw with a 5% normal
resistance baseline and 50% cap. Explicit immunity wins; Purity only consumes
after an otherwise successful harmful application. New ability sources use
this gate; source-specific abilities are authored later.
Retain the deterministic guided encounters, existing Guard and Mira barrier
behavior until their planned integrations are tested.

The [implementation contract](COMBAT_IMPLEMENTATION.md) resolves the initial
Accuracy/Evasion/Luck scaling. Open decisions include equipment and enemy
probability tuning; eligibility for additional spells, heals and abilities;
the complete roll order beyond the precedence rules above; final status
opposition/rounding; application chances, resistance math, explicit boss
rules and whether specific effect triggers require actual HP damage rather
than a landed hit. Do not invent these as settled values. Use battle-owned
seeded RNG when integrating outcomes; no visual-only rolls or global RNG
dependencies.

Implement in focused changes with deterministic fixtures and distribution
tests covering the baseline and extreme modifiers, guaranteed minimum hit
chance for ordinary attacks, distinct miss/dodge results, parry skipping
block, capped mitigation/crit/heal strength, real multi-hit versus hybrid
behavior, stagger floor/cap and reaction recursion prevention. Verify
readable Miss, Dodge, Critical, Block, Parry and Stagger feedback in the
actual battle scene; keep pauses/animations separate from charging and
preserve Reduced Motion. No gameplay code, assets, or runtime tests are
changed by this design record.
