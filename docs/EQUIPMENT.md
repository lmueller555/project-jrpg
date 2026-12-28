# Equipment system and armor stat budget

This document is the approved initial **design** for future armor and
accessories. It does not introduce gameplay items or change combat, leveling,
inventory or save behavior. The budget and conversion rates are starting
balance values, subject to equipped-party playtesting.

Related authoritative systems: [leveling](LEVELING.md), [combat](COMBAT.md),
[damage formula](DAMAGE_FORMULA.md), [combat outcomes](COMBAT_OUTCOMES.md),
[status effects](STATUS_EFFECTS.md), and [character attributes](../character_attributes.py).
Those documents retain ownership of their respective rules.

## Equipment slots and eligibility

Each playable character has three general equipment slots:

- One armor piece.
- Two accessories.

Existing signature equipment and configuration systems (Caelan's blade and
gems, Mira's wearable rig, etc.) retain their existing separate ownership and
are not replaced by these slots. No additional general equipment slots are
introduced by this design.

An item has a fixed equipment level in the integer range 1–100 and a minimum
character level (normally its equipment level for armor). An authored item
may also have explicit character eligibility or story/unlock requirements.
Items do not automatically gain stats as their wearers level up. The budget
uses the item's level, never the wearer's level. Accessory requirements
reflect their mechanical power; a level requirement alone need not establish
that two accessories are equally powerful.

Each equipped slot must refer to an owned, eligible item of its own type.
One owned copy cannot occupy multiple slots or be used by multiple characters
at once. The initial design assumes equipment is changed outside combat;
any in-battle equipment switching is a separate decision. Unequipping returns
the item to available inventory. No specific item catalogue, drop rates, shop
prices, rarity multipliers or starting equipment are defined here.

## Armor: a shared, level-based budget

Armor specializes in **flat attribute bonuses**. It does not need to grant
Defense: an offensive, restorative, speedy or resource-focused piece is
valid. All pieces at the same equipment level draw from the same budget,
irrespective of specialization.

Let `L` be equipment level and `B(L)` be its budget in points:

```text
p = (L − 1) / 99
B(L) = round_half_up(12 + 228 × p^1.15)
```

The exponent 1.15 matches natural ordinary-rating growth in
[LEVELING.md](LEVELING.md). The budget begins at 12 and reaches 240 at level 100.
This is a weighted budget, not a count of interchangeable raw stat points.
The level itself must be validated before evaluating the formula.

### Stat conversion rates

| Attribute | Canonical ID | Raw stat gained per allocated budget point |
| --- | --- | ---: |
| Strength | `str` | 1/5 |
| Magick | `mag` | 1/5 |
| Spirit | `spr` | 1/2 |
| Defense | `def` | 1 |
| Magick Defense | `m_def` | 1 |
| Speed | `speed` | 1/6 |
| Accuracy | `acc` | 2 |
| Evasion | `eva` | 2 |
| Luck | `lck` | 2 |
| Maximum HP | `hp` | 3 + 7 × p |
| Maximum MP | `mp` | 1/2 |

The HP rate is exactly `(297 + 7 × (L − 1)) / 99`. Use the exact ratios
above, not rounded display decimals. HP grants scale from three to ten per
point so early armor does not disproportionately inflate starting health.
All other rates are fixed.

The different conversion rates reflect the existing formulas:

- Damage scales with squared offense: a 20% increase in Strength or Magick
  gives 44% more uncapped corresponding damage at identical potency and
  defense. Offensive ratings therefore cost more than defensive ratings.
- Defense and Magick Defense enter the damage denominator `100 + Defense`
  or `100 + Magick Defense`; protection exhibits diminishing returns.
- Mira's current nominal repair is `floor(0.15 × target max HP) + 2 × Spirit`
  (capped at 9,999). Spirit bonuses have a smaller direct numerical impact
  than the squared offense bonus.
- ATB gain per charging second is `0.12 + 0.004 × Speed`; Speed is useful
  across actions and is deliberately more expensive than Defense.
- Accuracy, Evasion and Luck affect existing level-normalized chance
  formulas, not direct percentages. Their cheaper rates provide meaningful
  rating changes without redefining hit, dodge, crit or other outcome caps.

These are design weights, not a claim that all allocations have equal
expected DPS or survival in every encounter. Character roles, skill potency,
caps, elemental matchups and party composition still matter.

### Allocation and rounding

An armor design chooses one, two or three distinct attributes from the
table, assigning positive shares of the budget that sum to exactly 100%.
Shares can be even or uneven. Use exact rational shares internally (for
example, 1/3 each, rather than three rounded shares totaling 99.99%).

```text
allocated_budget_i = B(L) × share_i
bonus_i = floor(allocated_budget_i × stat_rate_i(L))
```

Floor each final bonus once, after multiplying the unrounded allocation by
its exact conversion rate. Do not round the individual allocation before
conversion. Rounding can leave some budget unused; do not redistribute or
round it upward. This ensures the realized cost
`sum(bonus_i / stat_rate_i(L))` cannot exceed `B(L)`. Every selected stat
should produce a positive integer bonus; reject or adjust a tiny allocation
that would round to zero rather than describe a nonexistent bonus.
Do not infer any extra Defense, secondary chance or unique effect from an
armor name or visual material.

Example allocations at level 100 (240 points):

| Design | Allocation | Result |
| --- | --- | --- |
| Physical specialist | 100% Def | +240 Def |
| Dual defense | 50% Def / 50% M.Def | +120 Def, +120 M.Def |
| Uneven defense | 75% Def / 25% M.Def | +180 Def, +60 M.Def |
| Caster resources | 75% Mag / 25% MP | +36 Mag, +30 MP |
| Even survival hybrid | Equal thirds Def / M.Def / HP | +80 Def, +80 M.Def, +800 HP |
| Uneven survival hybrid | 40% Def / 40% M.Def / 20% HP | +96 Def, +96 M.Def, +480 HP |

These are calculation examples, not named/shipped items. The same budget can
support many different build choices. Authored gear should make its allocation
intent clear and avoid implying that a larger sum of raw ratings always means
a better item.

### Level-by-level reference

The table shows the total budget and the **maximum** bonus when 100% is spent
on one attribute. These are mutually exclusive alternatives, not stats all
granted by the same item. Def also represents M.Def; Str also represents Mag;
Spr also represents MP; Acc also represents Eva and Lck. Use the formula, not
a duplicated hardcoded table, as the source of truth when implementing.

| Equip level | Budget | Def / M.Def | Str / Mag | Spr / MP | Speed | Acc / Eva / Lck | HP |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 12 | 12 | 2 | 6 | 2 | 24 | 36 |
| 2 | 13 | 13 | 2 | 6 | 2 | 26 | 39 |
| 3 | 15 | 15 | 3 | 7 | 2 | 30 | 47 |
| 4 | 16 | 16 | 3 | 8 | 2 | 32 | 51 |
| 5 | 18 | 18 | 3 | 9 | 3 | 36 | 59 |
| 6 | 19 | 19 | 3 | 9 | 3 | 38 | 63 |
| 7 | 21 | 21 | 4 | 10 | 3 | 42 | 71 |
| 8 | 23 | 23 | 4 | 11 | 3 | 46 | 80 |
| 9 | 25 | 25 | 5 | 12 | 4 | 50 | 89 |
| 10 | 26 | 26 | 5 | 13 | 4 | 52 | 94 |
| 11 | 28 | 28 | 5 | 14 | 4 | 56 | 103 |
| 12 | 30 | 30 | 6 | 15 | 5 | 60 | 113 |
| 13 | 32 | 32 | 6 | 16 | 5 | 64 | 123 |
| 14 | 34 | 34 | 6 | 17 | 5 | 68 | 133 |
| 15 | 36 | 36 | 7 | 18 | 6 | 72 | 143 |
| 16 | 38 | 38 | 7 | 19 | 6 | 76 | 154 |
| 17 | 40 | 40 | 8 | 20 | 6 | 80 | 165 |
| 18 | 42 | 42 | 8 | 21 | 7 | 84 | 176 |
| 19 | 44 | 44 | 8 | 22 | 7 | 88 | 188 |
| 20 | 46 | 46 | 9 | 23 | 7 | 92 | 199 |
| 21 | 48 | 48 | 9 | 24 | 8 | 96 | 211 |
| 22 | 50 | 50 | 10 | 25 | 8 | 100 | 224 |
| 23 | 52 | 52 | 10 | 26 | 8 | 104 | 236 |
| 24 | 55 | 55 | 11 | 27 | 9 | 110 | 254 |
| 25 | 57 | 57 | 11 | 28 | 9 | 114 | 267 |
| 26 | 59 | 59 | 11 | 29 | 9 | 118 | 281 |
| 27 | 61 | 61 | 12 | 30 | 10 | 122 | 295 |
| 28 | 63 | 63 | 12 | 31 | 10 | 126 | 309 |
| 29 | 65 | 65 | 13 | 32 | 10 | 130 | 323 |
| 30 | 68 | 68 | 13 | 34 | 11 | 136 | 343 |
| 31 | 70 | 70 | 14 | 35 | 11 | 140 | 358 |
| 32 | 72 | 72 | 14 | 36 | 12 | 144 | 373 |
| 33 | 74 | 74 | 14 | 37 | 12 | 148 | 389 |
| 34 | 76 | 76 | 15 | 38 | 12 | 152 | 405 |
| 35 | 79 | 79 | 15 | 39 | 13 | 158 | 426 |
| 36 | 81 | 81 | 16 | 40 | 13 | 162 | 443 |
| 37 | 83 | 83 | 16 | 41 | 13 | 166 | 460 |
| 38 | 86 | 86 | 17 | 43 | 14 | 172 | 482 |
| 39 | 88 | 88 | 17 | 44 | 14 | 176 | 500 |
| 40 | 90 | 90 | 18 | 45 | 15 | 180 | 518 |
| 41 | 92 | 92 | 18 | 46 | 15 | 184 | 536 |
| 42 | 95 | 95 | 19 | 47 | 15 | 190 | 560 |
| 43 | 97 | 97 | 19 | 48 | 16 | 194 | 579 |
| 44 | 99 | 99 | 19 | 49 | 16 | 198 | 598 |
| 45 | 102 | 102 | 20 | 51 | 17 | 204 | 623 |
| 46 | 104 | 104 | 20 | 52 | 17 | 208 | 642 |
| 47 | 106 | 106 | 21 | 53 | 17 | 212 | 662 |
| 48 | 109 | 109 | 21 | 54 | 18 | 218 | 689 |
| 49 | 111 | 111 | 22 | 55 | 18 | 222 | 709 |
| 50 | 114 | 114 | 22 | 57 | 19 | 228 | 736 |
| 51 | 116 | 116 | 23 | 58 | 19 | 232 | 758 |
| 52 | 118 | 118 | 23 | 59 | 19 | 236 | 779 |
| 53 | 121 | 121 | 24 | 60 | 20 | 242 | 807 |
| 54 | 123 | 123 | 24 | 61 | 20 | 246 | 829 |
| 55 | 126 | 126 | 25 | 63 | 21 | 252 | 859 |
| 56 | 128 | 128 | 25 | 64 | 21 | 256 | 881 |
| 57 | 130 | 130 | 26 | 65 | 21 | 260 | 904 |
| 58 | 133 | 133 | 26 | 66 | 22 | 266 | 935 |
| 59 | 135 | 135 | 27 | 67 | 22 | 270 | 958 |
| 60 | 138 | 138 | 27 | 69 | 23 | 276 | 989 |
| 61 | 140 | 140 | 28 | 70 | 23 | 280 | 1013 |
| 62 | 143 | 143 | 28 | 71 | 23 | 286 | 1045 |
| 63 | 145 | 145 | 29 | 72 | 24 | 290 | 1070 |
| 64 | 148 | 148 | 29 | 74 | 24 | 296 | 1103 |
| 65 | 150 | 150 | 30 | 75 | 25 | 300 | 1128 |
| 66 | 153 | 153 | 30 | 76 | 25 | 306 | 1162 |
| 67 | 155 | 155 | 31 | 77 | 25 | 310 | 1188 |
| 68 | 158 | 158 | 31 | 79 | 26 | 316 | 1222 |
| 69 | 160 | 160 | 32 | 80 | 26 | 320 | 1249 |
| 70 | 163 | 163 | 32 | 81 | 27 | 326 | 1284 |
| 71 | 165 | 165 | 33 | 82 | 27 | 330 | 1311 |
| 72 | 168 | 168 | 33 | 84 | 28 | 336 | 1347 |
| 73 | 170 | 170 | 34 | 85 | 28 | 340 | 1375 |
| 74 | 173 | 173 | 34 | 86 | 28 | 346 | 1411 |
| 75 | 175 | 175 | 35 | 87 | 29 | 350 | 1440 |
| 76 | 178 | 178 | 35 | 89 | 29 | 356 | 1477 |
| 77 | 180 | 180 | 36 | 90 | 30 | 360 | 1507 |
| 78 | 183 | 183 | 36 | 91 | 30 | 366 | 1545 |
| 79 | 185 | 185 | 37 | 92 | 30 | 370 | 1575 |
| 80 | 188 | 188 | 37 | 94 | 31 | 376 | 1614 |
| 81 | 190 | 190 | 38 | 95 | 31 | 380 | 1644 |
| 82 | 193 | 193 | 38 | 96 | 32 | 386 | 1684 |
| 83 | 196 | 196 | 39 | 98 | 32 | 392 | 1724 |
| 84 | 198 | 198 | 39 | 99 | 33 | 396 | 1756 |
| 85 | 201 | 201 | 40 | 100 | 33 | 402 | 1796 |
| 86 | 203 | 203 | 40 | 101 | 33 | 406 | 1829 |
| 87 | 206 | 206 | 41 | 103 | 34 | 412 | 1870 |
| 88 | 209 | 209 | 41 | 104 | 34 | 418 | 1912 |
| 89 | 211 | 211 | 42 | 105 | 35 | 422 | 1945 |
| 90 | 214 | 214 | 42 | 107 | 35 | 428 | 1988 |
| 91 | 216 | 216 | 43 | 108 | 36 | 432 | 2022 |
| 92 | 219 | 219 | 43 | 109 | 36 | 438 | 2066 |
| 93 | 222 | 222 | 44 | 111 | 37 | 444 | 2110 |
| 94 | 224 | 224 | 44 | 112 | 37 | 448 | 2144 |
| 95 | 227 | 227 | 45 | 113 | 37 | 454 | 2189 |
| 96 | 229 | 229 | 45 | 114 | 38 | 458 | 2225 |
| 97 | 232 | 232 | 46 | 116 | 38 | 464 | 2270 |
| 98 | 235 | 235 | 47 | 117 | 39 | 470 | 2316 |
| 99 | 237 | 237 | 47 | 118 | 39 | 474 | 2353 |
| 100 | 240 | 240 | 48 | 120 | 40 | 480 | 2400 |

## Accessories: mechanical specialization

Accessories emphasize **unique combat interactions** rather than competing
with armor on raw attribute budgets. They have their own power and eligibility
design. The following are categories and candidate effects, not an approved
catalogue of individual items or guaranteed stacking rules.

| Category | Candidate effects |
| --- | --- |
| Status protection | Increased resistance to harmful statuses; explicit immunity to Poison, Silence or Frozen |
| Outcome modifiers | Critical hit chance, dodge, block or status-resistance bonuses, or other existing outcome modifiers |
| Automatic beneficial effects | Auto-Haste, Auto-Regen |
| Resource efficiency | Reduced MP consumption |
| Battle-start effects | Automatic Barrier |
| Conditional effects | Increased damage below 25% HP or other explicit triggers |

Use the existing status and outcome systems rather than independent, conflicting
copies of their mechanics. Resistance is a chance with the documented normal
cap; absolute immunity is a separate explicit eligibility rule, not a
resistance chance above the cap. An accessory may provide an outcome or
capability only when its description explicitly says so (e.g., block
eligibility is not inherent to every armor piece). Treat Haste, Slow, Frozen,
Purity, Guard, Barrier, Resolve and similar existing effects according to
their canonical contracts.

Accessory design must settle the following before shipping an effect:

- Trigger, target scope, magnitude, duration/clock, refresh, charges and
  reset timing, including when a wearer enters or leaves combat.
- Whether an effect is dispellable, reapplied automatically, opposed or
  suppressed by another status. Auto-Haste must not bypass Frozen or
  invent an undefined interaction with Slow.
- Multiple sources of the same effect, duplicate accessory eligibility
  (distinct owned copies), unique limits, and whether stacking is additive,
  a single strongest source or disallowed. Do not assume multiplicative
  stacking or unlimited proc recursion.
- How its effect combines with existing abilities, immunity, resistances,
  dedicated Guard/Barrier mechanisms and caps. The same source must not be
  counted twice.
- Relative power, equipping/unlock requirements and acquisition tier.
  No numeric accessory budget or new effect magnitudes are approved here.

Equipment-derived effects must have explicit provenance independent of
ordinary temporary battle statuses and their cleanup. Once-only or conditional
effects require a defined lifecycle; persistent gear must not accidentally
provide repeated consumable benefits through refresh, save/load or re-equipping.

## Integration and lifecycle

The design builds on the current named-source attribute model rather than
baking gear into natural level growth. The intended calculation order is:

1. Preserve the character's saved base attributes and earned growth.
2. Derive flat equipment bonuses from canonical equipped item definitions.
   Combine those with other established permanent modifier sources.
3. Resolve the relevant temporary combat status/ability modifiers on top of
   the equipment-adjusted attributes using the existing combat rules.
4. Enforce the existing effective attribute caps and outcome caps at their
   documented boundaries. Do not rewrite the enemy natural-roster reference
   based on equipped party stats.

Exact integration must preserve already-defined status arithmetic and legacy
modifier behavior. Equipment changes must not add bonuses to persistent base
stats, leave stale or duplicate modifier sources, or make natural stats grow
faster. Signature inheritance questions (e.g., Mira's future bots) remain
explicitly open rather than assigning unapproved scaling.

The effective caps remain HP 9,999, MP 999, Speed 255, and 999 for each other
ordinary attribute. Equipping a piece with a nominal bonus beyond a cap does
not raise that cap; the effective preview must reflect the actual obtainable
gain. An increase in maximum HP/MP does not restore current resources. If a
maximum falls below the current amount, clamp current resources to the new
maximum. A zero-HP character remains KO'd after equipment changes. These
rules prevent free restoration by swapping items.

Persist equipped item identities and ownership through save/load, rebuilding
the canonical modifiers from them without permanently rewriting natural
attributes. Older saves without equipment slots must remain loadable.
Preserve rewards/receipts and existing signature equipment; do not award
unapproved replacement items or erase saved progress.

The equipment menu should present equipped slots, eligible inventory,
requirements, nominal bonuses, effective before/after stats including caps,
and clear mechanical accessory descriptions. Preview must be read-only:
canceling, invalid selection or failed transactions must not consume items
or change stats. Confirmation should update ownership, slots and modifiers
coherently.

## Initial balance witnesses

These examples use the actual natural character curves and equal-level
Balanced enemy baseline. They are **static synthetic calculations**, not
authored fights or win-rate measurements. The current Bestiary is early game.
All hits below use potency 1, neutral affinity, 100% variance, no critical,
no block/parry, no Barrier and no Guard. See the
[integrated combat audit](../tests/test_combat_integrated_balance.py).

A pure Strength piece gives Caelan these approximate increases to
**uncapped** physical damage against an unchanged target:

| Level | Natural Strength | Armor Strength | Damage increase |
| ---: | ---: | ---: | ---: |
| 1 | 10 | 2 | 44.0% |
| 25 | 63 | 11 | 38.0% |
| 50 | 130 | 22 | 36.7% |
| 75 | 203 | 35 | 37.5% |
| 100 | 280 | 48 | 37.2% |

At level 100, Rhea has natural HP 3,600 and physical Defense 120. The
Balanced enemy has Strength 255. With the damage formula
`floor(20 × Offense² / (100 + Defense))`:

| Armor choice | Effective max HP | Effective Defense | Incoming hit |
| --- | ---: | ---: | ---: |
| No armor | 3,600 | 120 | 5,911 |
| +240 Def | 3,600 | 360 | 2,827 |
| +2,400 HP | 6,000 | 120 | 5,911 |
| +120 Def / +1,200 HP | 4,800 | 240 | 3,825 |
| +80 Def / +80 M.Def / +800 HP | 4,400 | 200 | 4,335 |

A level-100 Caelan's ordinary incoming physical hit falls from 4,064 to
2,322 with +240 Defense; Lucan's falls from 3,251 to 2,032, and Lucan has
7,400 natural HP. These illustrate the continued distinct fragile and sturdy
roles. HP-only and some hybrid builds can still be very vulnerable to
variance or critical strikes; no guarantee of surviving every landed hit
is implied. The appropriate equipment, encounters and accessory choices
remain design decisions. Do not retune the existing damage formula on the
basis of naked-character stress tests alone.

## Implementation acceptance criteria

Future focused implementation PRs should demonstrate the following:

- Correct budget formula for every equipment level from 1 to 100, matching
  the reference table, monotone growth, half-up budget rounding and exact
  final conversion rounding. Reject out-of-range or noninteger levels.
- Only one to three distinct recognized stats per armor piece, positive
  allocations summing to exactly one, positive integer bonuses and realized
  cost at most the allowed budget. Cover equal thirds, uneven allocations
  and low-level rounding boundaries.
- All eleven attributes and their caps behave as specified. Gear is a fixed
  permanent source, and equipping, replacing and unequipping are reversible
  without changing base stats, duplicating bonuses or restoring resources.
- Slot count/type, owned copy count, requirements, restrictions and duplicate
  rules are enforced consistently in both preview and commit. Invalid or
  canceled operations leave state unchanged.
- Save/load and legacy migration preserve ownership, stats, existing gear,
  KO state and progression; repeated restoration cannot duplicate modifiers
  or items. Test equip/unequip at maximum-resource boundaries.
- Accessory behavior has explicit sources, eligibility, trigger timing,
  stacking, cap and battle cleanup rules, with cases for relevant status
  conflicts, removal, multiple copies and save/load.
- Actual equipment UI previews match resulting effective stats. Test the
  normal in-game entry point, readable presentation, keyboard/controller
  behavior where supported, and cancellation without mutation.
- Combat balance checks span fragile, offensive, balanced, healer and tank
  profiles at representative levels with realistic expected equipment.
  Compare ordinary and telegraphed hits, critical variance, healing, ATB,
  resources and multi-hit caps; distinguish deterministic witnesses from
  multi-seed gameplay results.

The first implementation should establish the generic data model and budget
validator before producing an item catalogue. Accessory powers, specific
armor/loot progression and full encounter balance remain follow-up work.
