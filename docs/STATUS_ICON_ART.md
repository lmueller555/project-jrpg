# Battle status icon art

The Option B artwork approved on 2026-12-29 uses 65 distinct transparent
11×11 pixel glyphs, one per canonical status in assets/combat/status_catalog.json.
The frame, polarity indicator, counter and focus highlight are separate UI
elements; do not bake them into the glyphs. Related strengths and weaknesses
share semantic art motifs, but each glyph is unique.

Asset bank: assets/ui/status_icons/manifest.json. The manifest maps each
canonical status ID to its approved native PNG, a short visual motif and its
SHA-256. The original approved glyph bytes are preserved. The builder is
tools/build_status_icons.py (Pillow from tools/requirements-assets.txt);
regeneration is independently byte-checked by tests/test_status_icon_assets.py.
The game will use nearest-neighbor integer scaling and maintain the existing
high-resolution text renderer.

The asset-only change deliberately leaves the current status presentation
registry and combat UI unchanged. Later UI PRs activate these glyphs, numeric
turn counters (seconds retain s), grouped status rows, and the inspector.

## Option B battlefield layout

Party cards use aligned beneficial (plus) and harmful (diamond) rows above the
character panel, four glyphs per polarity where the measured counter widths
permit. Reserve layout space for the encounter once effects appear. A stable
semantic priority puts action restrictions and survival-critical effects ahead
of ordinary modifiers; expiry and refresh do not resequence equal-priority
effects. Overflow counts are per polarity and open the correct combatant.
Existing Inspire, Bolster, Provoke and Barrier are represented by their
registered icons, not duplicate floating turn badges; the shield pool remains
a separate HP readout.

At cramped maximum-text layouts, keep the text size and battle field rather
than overlapping characters. Summarize the two polarities in the bottom of
each party column, reserving space outside the rig and gear controls. Enemy
cards can use a combined inspector count when too narrow for two summaries.
All effects remain available in the inspector. The normal layout keeps the
two rows and native art; guided tutorial scenes retain their original staging.

The paused status inspector lists harmful and beneficial groups, with the
same native glyphs and compact duration numbers. Full duration units,
source, element, shield pool and effect description remain in the detail
pane. Group headings and page buttons remain readable at larger text; the
selected effect's page follows keyboard navigation. Overflow hover identifies
the actual number and polarity of hidden effects, not an arbitrary hidden
effect. Clicking an overflow count opens its combatant on the first hidden
effect. Pointer and keyboard share the existing paused inspector controls.
There is no existing gamepad event adapter in the game; global controller
support is not introduced by this status-only change.

## Integrated verification

Run the reproducible visual review (generated images stay outside the repo):

```sh
python tools/render_status_hud_review.py --output /tmp/status-hud-review
```

This renders the approved three-party Veylume windup (11 effects on Caelan,
Frozen Mira, Slow Lucan), plus a four-enemy cave stress encounter. Each has
100%/125%/150% layouts at 1440×960, 960×640 and native 480×320 respectively,
normal/Reduced Motion and battlefield/paused inspector frames. The fixture
intentionally stages already-authorized status applications; it is not new
ability/source content.

At 125% or maximum text with several enemies, the compact status summaries
preserve battlefield visibility. If an inset summary would compress the
rig below its required header/three rows/footer, its single rail stays
above the panel. Extreme-width enemy cards retain one accurate combined
count instead of silently dropping hidden statuses. A rendered chip stores
the status identity (and overflow identities), so if an earlier effect
expires before input, selecting the chip still targets the correct effect
or the first surviving hidden effect on the same combatant.

The integrated tests render all 65 registered glyphs through both compact
chips and inspector, verify all actual scene matrices, pause without
resource/time advancement, no overlapping chips, intact command targets,
target ring and Haste/Slow/Frozen gauge colors. The original battle model,
status catalog and effect formulas are unchanged.
