# Fire Veinhold fortress and reservoir — conversion review

The [approved target](../../../assets/source/cinematics/fire_veinhold/environment/main_island/fortress_reservoir/reference/README.md),
[conversion contract](../../../assets/source/cinematics/fire_veinhold/environment/main_island/fortress_reservoir/reference_contract.json)
and [source/reproduction guide](../../../assets/source/cinematics/fire_veinhold/environment/main_island/fortress_reservoir/README.md)
identify the asset and its exact scope. The [central standard](../../REFERENCE_TO_3D_STANDARD.md)
owns the rubric and the three independent non-creator reviews. Reference approval,
a still preflight, successful tests and earlier island/material-study approvals
do not approve this conversion.

## Required packet

The final packet must contain all eight exterior directions in neutral and
moonlit states; north-up plan and four cardinal elevations; both bridgehead
approaches and courtyard; isolated bridgehead side/rear/top in both lights; keep, materials, heraldry, reservoir/floor/inlets/pylons,
extraction/anchor/trestle and near/middle/far original-cast calibration views.
Actual-mesh technical sections supplement those beauty views. The complete
12/5/4/4-second paths use 60 Hz rendering, inclusive source endpoints and actual
Gallery playback; normal and Reduced Motion captures and ordinary-window
integer scaling are separate evidence requirements.

`scene_inspection.json`, `beacon_mounts.json`, `negative_controls.json`, `render_validation.json`,
`game_validation.json`, `temporal_metrics.json`, `wall_clock_validation.json`,
`saved_scene_reproduction.json`, `sections.json`, `comparisons.json` and
`local_checks.json` must bind the exact source and candidate. Their cited media
must be present and match. The complete lossless presentation bank lives at
`assets/story/fire_veinhold_fortress_study/`; raw still proofs and ID masks remain
in this packet. Disposable raw motion renders and complete chronology sheets
can be regenerated from the pinned inputs and stay outside Git.

`freeze.json` binds the final inputs, evidence and actual PR changed-file set.
The three distinct agents write `reviewer_1.json`, `reviewer_2.json` and
`reviewer_3.json` against that same hash. No peer scores/reports are provided
until all three have completed their independent round. Any relevant changed
input creates a new revision requiring three new full decisions. A failure is
corrected and re-reviewed rather than averaged away.

## Interpretation

Numeric controls own dimensions. Illustrated panels are not orthographic surveys
or known-lens photographs. Reference comparisons preserve aspect and label their
framing limits. Actual structural silhouettes plus projected approved envelopes
are construction diagnostics; they do not claim a pixel-exact fit to a painted
contour. Native Gallery captures and the continuous movie remain the presentation
evidence; annotated boards and enlarged crops supplement them.

The 160 m nominal reservoir floor/rim opening includes fitted peripheral service
structure shown in the approved section. Measurements do not claim an empty 160 m
collision cylinder. The actual central field stays clear. The extraction head
fits its sloping ground with stepped supports and a buried rear coupling; the
accepted terrain is not reshaped. Source budget counts shared terrain once as
a pinned dependency rather than duplicating its editable geometry.

## Decision

Revision R20 failed its independent art review; its complete frozen packet is preserved outside the checkout. R27 is **accepted by the owner after personal playback review**, with explicit authorization to merge. Its complete technical packet passes. The three agent reports remain **INCOMPLETE** and are preserved without invented passing scores. No GitHub Actions were used.

The owner's instruction was: “It's ok, I was able to watch and approve of this myself, so merge it into main.” This is acceptance of this exact frozen candidate, superseding its remaining agent-observation/acceptance condition. It does not amend the global standard for future assets. The [owner acceptance record](merge_gate.json) binds the instruction to the frozen package and preview hashes and records renewed technical and file-integrity verification.

All three reports assess common freeze `d43d6214f4ba23c5e95b6b0160bcdbe3c160b348597340ed8b03ec1a8e4d5d15`, based on `9b80cf51b4b58d6111b684b38a4ee63104cf1f22`:

| Independent reviewer | Report | Decision |
| --- | --- | --- |
| `/root/fortress_review_1` | [reviewer 1](reviewer_1.json) | INCOMPLETE |
| `/root/fortress_review_2` | [reviewer 2](reviewer_2.json) | INCOMPLETE |
| `/root/fortress_review_3` | [reviewer 3](reviewer_3.json) | INCOMPLETE |

Each reviewer verified the frozen inputs, independently inspected the saved Blender assembly and completed the available final Gallery, reference-comparison and decoded-frame work. All 1,504 inclusive source motion frames were inspected as ordered stills, with final byte identity checked. Their sampled decoded-movie coverage differs and is stated in each report. None had a tool that could supply required continuous visual playback. All therefore withheld final rubric completion and totals; no passing scores are claimed. The owner subsequently watched and approved the preview and explicitly instructed merge. That instruction supplies this candidate's final acceptance; it does not turn the agents' frame inspection into watched playback or retroactively change their decisions.

Observed non-blocking deductions concern localized shaded-ash finish, weaker warning emphasis at the wide overview and simplified bridgehead side-entry trim. Their reference-linked scope and provisional points are preserved in the individual reports. No additional geometric or technical blocker was identified. `merge_gate.json` records explicit owner acceptance and technical verification, and expressly states that the standard three-reviewer gate did not pass. It is not a fabricated output of the automated likeness gate.

An unscored extended frame inspection exposed purple stippling on lit slate roofs in the second derived palette. Revision3 adds measured cool-blue value bands and regression checks while preserving the inherited128 entries,256-color total and warning-state separation. All three reviewers inspected the same586-sample trial without identifying a new regression; the existing localized shaded-ash finish concern remains for final scoring. These trial observations do not establish motion, Gallery or final acceptance. The raw Blender source is unchanged; all derived delivery and final evidence must use the corrected palette.

## Recorded local technical results

- **145 tests and 185 subtests passed**, with zero failures/errors.
- Actual Gallery evidence contains 83 normal studies, four Reduced Motion cases sampled at three times each, an ordinary-window capture and a 25-second, 1,500-frame, 60 FPS movie at 960×640. The source bank retains 79 stills and 1,504 inclusive motion images at 480×320, enlarged with nearest sampling.
- Actual saved geometry contains 358,078 added and 2,327,998 total triangles; decoded texture data is 18,075,648 bytes. Fourteen deliberate geometry/camera defects reject for their intended reasons. The default saved assembly reproduces its recorded raw picture RGB exactly.
- Recorded offline render p95 is 27.204 seconds, maximum 48.199 seconds, against the 60-second p95 limit.
- The separate actual-player wall-clock run covers the four motion paths for about 25 seconds. Without capture encoding, draw median is 5.572 ms and p95 is **10.519 ms**, below 16.667 ms; maximum is 85.388 ms and peak cache is 16 frames. This establishes the declared p95 budget, not an all-frame limit or a visual motion judgment.
- The video-capture run separately records **22.399 ms p95** and 143.588 ms maximum while encoding is active; its target flag is false. That measurement is retained, not presented as passing. The technical playback gate uses the dedicated non-encoding wall-clock run.
- Source plus playback measures **140.343 MiB** (41.629 MiB source and 98.714 MiB bank), below the declared 160 MiB delivery cap. Retained final review evidence measures 125.493 MiB separately. The initial 96 MiB planning target was not met.

## Measured delivery budget

The immutable Blender inputs retain the initial 96 MiB disk planning target.
The [delivery budget record](delivery_budget.json) declares a 160 MiB final cap
before final technical acceptance and independent scoring. The completed source and lossless PNG playback bank are measured by the
technical gate. Review evidence is counted separately from this delivery budget. The sampled lossless formats did not meet the initial target. The final
delivery keeps the established PNG player, every pixel and every 60 Hz sample. Geometry, texture memory, cache, draw/render timing and likeness
limits are unchanged. The final common freeze binds this measured disk policy,
so it cannot be changed after review without invalidating the gate.

## Inspection path provenance

The [capture recipe](capture_recipe.json) supplements the immutable Blender scene with the final low inspection camera. Its southern 180-degree route preserves the 5-second/60 Hz study while avoiding the volcano. The raw capture records bind the recipe and helper hashes and measured camera transforms. `camera_path_validation.json` checks all 301 positions, terrain clearances, keep/reservoir sightlines and full compound framing; the original unsafe arc is rejected as a negative control. Static and elevated captures keep their unchanged original source/pose bindings. The final common freeze covers the complete source-plus-recipe evidence chain.

## Alarm loop analysis

The alarm cycle ends on an illuminated frame and starts on an unlit frame, so its seam is an authored state edge. Its inclusive endpoint still matches the first frame exactly. The analyzer compares that seam with the three recorded internal on-to-off edges at frames 60, 120 and 180; it requires their magnitudes to agree within 25%. The original smooth-motion seam check remains in force for the elevated orbit. State labels are verified against every actual render-camera record and bound to the render report hash. Regression checks reject an unexpected seam, missing state evidence and invalid smooth-loop jumps.

`--resume-captured` resumes analysis/comparison/playback/tests only after validating the complete bank, source, geometry, path, palette, deliberate defects, exact reproduction and actual Gallery captures. It cannot convert a missing or stale capture into a final packet.

## Beacon mounting regression

The independent actual-mesh mount audit checks all20 corner glass core rays, all four mounting platforms and32m tower heights. A deliberately opaque crown must fail the same core-visibility test; a duplicate cap must fail the coincident-surface check. Both leave the saved source unchanged. Native normal/alert and close-glass images remain necessary; mesh visibility alone does not establish alert readability.
