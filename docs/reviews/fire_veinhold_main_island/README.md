# Main island and inactive volcano

Status: local acceptance passed. Three independent likeness reviews and the
complete frozen-file/technical merge gate passed for `main-island-r40`.

This is the terrain PR, following the accepted material-and-lighting study. It
adds an editable Blender island and an isolated game Gallery study. It does not
replace the opening cinematic or change New Game.

## Authority and scope

The [reference-to-3D standard](../../REFERENCE_TO_3D_STANDARD.md) owns acceptance.
The [pinned terrain contract](../../../assets/source/cinematics/fire_veinhold/environment/main_island/terrain/reference_contract.json)
identifies approved source hashes, geometry controls, signature features,
required views and budgets. The [source record](../../../assets/source/cinematics/fire_veinhold/environment/main_island/terrain/README.md)
documents construction, material mapping, lighting, rendering and reproduction.

Current scope includes the measured 3600×2800m island, asymmetric inactive cone,
620/560m rim, 480×360m opening, 500m floor, branched non-emissive vents, broad
113m SE knoll, geological shore/wall dressing, sparse scrub and reserved
construction interfaces. The 35m fortress terrace, reservoir reservation and
both supported bridge pads remain available for subsequent structure work.

Fortress/reservoir/intake machinery, complete bridges, mainland scenery, other
islands, the active volcano, steam/smoke animation, character action, audio and
opening-sequence replacement are future work. The unchanged original cast is a
static style/occlusion diagnostic. This terrain is cinematic scenery, not a
playable collision world. Labeled section diagrams and semantic/silhouette masks
are technical evidence, not beauty renders or new approved reference art.

## Local evidence and review

No GitHub Actions are used. Preparation renders the actual saved source at
480×320 and exports one fixed 128-color table for exact 2× nearest presentation
at 960×640. The palette is fitted to actual island materials in both lighting
states, protecting the original cast ramps; the accepted compact study remains
unchanged. All views and all motion frames use the same table.

Required presentation covers eight elevated directions in neutral and moonlit
states; plan and four elevations; paired low night directions; crater, floor,
vents, foreland, knoll, natural shore, landing front and both pad close-ups;
complementary clear/occluded cast views; and two closer WNW overviews. Two
labeled sections derive from the actual saved terrain. Four full 60Hz paths
cover an elevated 360° orbit, low 180° orbit, crater sweep and shoreline sweep.
Close wall and overhead-knoll views are retained alongside wider floor and ground-level knoll views. The source banks retain inclusive endpoints; continuous playback omits duplicate
terminal frames. Actual Gallery captures include Reduced Motion and ordinary
window scaling. Save/settings isolation, natural return, bounded cache, wall-clock
timing and independent visual inspection are separate obligations.

The final packet contains actual mesh inspection and six in-memory negative controls,
silhouette/section captures, reference-versus-native-game comparisons, retained
saved-scene reproduction, the complete lossless playback bank, chronological
motion diagnostics, a captured Gallery motion movie, timing and focused tests. Temporal evidence retains each inclusive endpoint as
well as played-frame chronology, with an explicit rendered closure check for the
full orbit. Gallery capture evidence binds the exact source picture and requires
the retained Reduced Motion views. Exact UI stencils preserve checks on every
unobscured native picture pixel; retained ordinary-window artwork is checked
against the full 1× bank frame. A separate unlit saved-shader atlas probe rejects
reversed UV registration.
Each report binds the same source, palette, bank and candidate identifiers.
Disposable raw frames, failed banks and full chronology sheets stay outside Git.

Three non-creator reviewers inspect one common final freeze without reading
peer reports. Every reviewer must reach 93 overall and every unchanged category
floor (29/24/18/14/9), which gives an effective 94 minimum, with zero blockers.
Old study approvals and preliminary still notes do not count. The earlier study's historical freeze remains unchanged; shared tool improvements in this PR do
not constitute a new approval of that older snapshot. A changed
candidate requires all three to review again. The merge gate validates both the
technical packet and the frozen PR files, including Git modes and symlinks.

## Reproduce and inspect

Use official Blender4.3.2 build32f5fdce0a0a and the normal Python asset/test
dependencies. From the repository root:

```bash
python tools/build_fire_veinhold_main_island.py --blender "$BLENDER_BIN" --mode build
python tools/prepare_fire_veinhold_main_island.py --blender "$BLENDER_BIN" --raw /tmp/jrpg-island-raw --chronology /tmp/jrpg-island-chronology
python tools/review_fire_veinhold_main_island.py gate
```

The final command requires three genuine reports; preparation never invents
scores or publishes changes. `--reuse-complete-render` resumes only a complete,
matching render set. `--stop-after-stills` produces an explicitly incomplete
geometry/still preflight; after independent still inspection, `--reuse-stills`
resumes the matching candidate through all four motion paths and final checks.
Neither mode waives final complete-packet review. Blender is an authoring
dependency, not a game dependency.

In game: **Title → Gallery → Scene Studies → Fire Veinhold — Main Island &
Inactive Volcano**. Brackets change studies, P pauses, R restarts and Esc returns.
The entry identifies its candidate; it preserves the parent game and save files.

## Results

Current source candidate: `main-island-r40`. The complete terrain source, fixed
128-color palette, 51 beauty views, two mesh-derived sections and four full
motion paths have been rendered and captured in the actual Gallery. The source
banks contain 1,264 inclusive motion frames; continuous playback uses 1,260
frames over 21 seconds. The complete 57-case bank contains 1,317 images and runs
for 127 seconds including its static studies. Prior incomplete still diagnostics
do not count as approvals.

| Technical check | Recorded result |
| --- | --- |
| Visible triangles | 1,970,012 / 2,000,000 budget |
| Decoded textures | 11,784,192 bytes / 64 MiB budget |
| Source plus playback | About 89.3 MiB / 96 MiB budget; exact bytes in `asset_validation.json` |
| Saved scene reproduction | Exact RGB match without the builder or relighting |
| Geometry/dressing controls | All six damaged in-memory candidates rejected; source unchanged |
| Actual shader registration | Correct seam placement; reversed UV control rejected |
| Gallery presentation | Native and ordinary-window pixel bindings, all Reduced Motion cases, state/save isolation and natural return verified |
| Uncontended playback | 7.264 ms p95 draw, cache peak 16; all four 60 Hz paths returned naturally |
| Local regression suites | 120 tests and 148 subtests; 268 JUnit cases, no failures/errors/skips; no GitHub Actions |

The retained capture benchmark ran alongside video encoding and recorded
17.947 ms p95; it is not used as the runtime performance pass. The separate
wall-clock run began after Blender and the encoder exited and recorded
7.264 ms p95, 4.502 ms median and 62.991 ms maximum. Maximum clock error across
the four paths was below 0.0001 seconds. These are measurements on this local
host, not a cross-platform hardware certification. Motion diagnostics retain
every ordered frame and inclusive endpoint; the elevated orbit's stored first
and last source pictures match exactly. Visual likeness and motion quality
remain separate independent judgments.

All three independent reviewers assessed the same complete
[freeze](freeze.json), SHA-256
`2c215e4d2edd5cc8503aec3d2d092167afdf51d0bfd0605ac13f0f979516319e`.
The [merge gate](merge_gate.json) passes with zero blockers and every category
at or above its minimum:

| Independent report | Silhouette | Forms | Materials | Lighting | Detail | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Reviewer A](reviewer_1.json) | 30 | 24 | 19 | 14 | 9 | 96 |
| [Reviewer B](reviewer_2.json) | 30 | 24 | 18 | 14 | 9 | 95 |
| [Reviewer C](reviewer_3.json) | 30 | 24 | 18 | 14 | 9 | 95 |

Reports retain each reference-linked deduction, inspection coverage and method
limitations. Reviewers inspected the actual saved scene, all required native
views and the complete ordered motion/decoded-frame sequences with native
adjacent-frame checks. They do not claim continuous real-time video viewing.
The retained continuous Gallery movie and separate actual 21-second wall-clock
playback provide the presentation/timing evidence. No required visual behavior
was left unassessed. No prior preliminary score was carried forward as approval.

Publication preserves the reviewed authoring bytes, including one extra blank
line at EOF in `presentation_finish.py`. The staged whitespace check disables
only `blank-at-eof` for that cosmetic case; end-of-line whitespace and
space-before-tab checks remain enabled. No rendered input was edited to silence
the warning.
Prior `prior_r4/`, `prior_r8/` and `prior_r19/` notes are explicitly incomplete preflights,
retained as history rather than approvals of this revision.
