# Local Blender material-study review

Current revision: **R24, accepted by three independent final reviewers**.
The source, playback bank and technical evidence below all identify R24.
No earlier score or approval carries to this revision.

This record covers the first diagnostic 100×60m coastal material/lighting study,
not the complete island or a replacement opening. The
[source recipe](../../../assets/source/cinematics/fire_veinhold/environment/main_island/material_study/README.md)
and [pinned contract](../../../assets/source/cinematics/fire_veinhold/environment/main_island/material_study/reference_contract.json)
identify scope, approved references and explicit future work. The
[central standard](../../REFERENCE_TO_3D_STANDARD.md) owns acceptance.

## Candidate and evidence

`source_freeze.json` freezes the packed `.blend`, builder, settings, authored and
production textures, and pinned references before rendering. Each raw render
report records its source-freeze and `.blend` hashes and every raw PNG hash.
The exporter rejects changed inputs, incomplete banks and mismatched provenance;
its delivered manifest binds the indexed frame hashes to the raw frame hashes.
`cast_source_freeze.json` independently binds the additional inspection-camera
script/config to the same frozen source before the two cast sweeps are rendered.
It opens the saved `.blend`, changes only inspection visibility/lighting/cameras,
and never saves a source modification.
`freeze.json` then binds the complete delivered candidate and evidence used by
all three independent reviewers. Reports must cite that exact manifest digest.

- `scene_inspection.json`: read-only inspection of the actual saved `.blend`;
  dimensions, datums, moon vector, material slots, normals and packed-image bytes.
- `saved_scene_reproduction.json`: exact RGB reproduction of the production
  moonlit coast by opening the saved `.blend`, without rerunning its builder.
- `shader_regression.json`: actual saved-scene validation plus rejection of the
  former unmasked-wave connection recreated only in memory; source unchanged.
- `raw_proof_report.json`, `raw_motion_report.json`, `cast_motion_report.json`, `proof_cameras.json`:
  local render provenance and all 26 actual inspection-camera transforms.
- `asset_validation.json`: complete bank integrity, palette, timing, loop and size checks.
- `game_validation.json`: actual isolated Gallery draw/update route, native delivery,
  cache, Reduced Motion captures, natural completion and persistent-state checks.
- `game/`: native 960×640 game captures, with candidate and case labels.
- `reduced_motion/`: retained beginning/middle/end pictures for every moving case.
- `gallery_contact_sheet.png`: labeled overview; native captures remain authoritative.
- `gallery_motion.mp4`: actual Gallery capture, authored 60FPS, of neutral/night
  sweeps and two consecutive water loops, plus the two cast sweeps. This review copy is not a new movie
  player; the lossless source bank governs pixel fidelity.
- `compare_*.png`, `comparison_manifest.json`: approved reference crops beside
  unretouched actual Gallery captures. Crops use exact 2× nearest enlargement.
- `silhouettes/`, `silhouette_overlay_*.png`: actual saved-scene mesh masks and
  pinned metric control overlays. The diagnostic bay has no invented whole-island
  contour claim; material morphology is compared separately with approved art.
- `ice_reaper_style_comparison.png`: pinned actual Ice Reaper frame beside the
  current cast calibration at native size. Its different scene/light is labeled.
- `wall_clock_validation.json`: continuous actual Gallery playback measured
  against elapsed real time, with selected-frame chronology and lifecycle checks.
- `temporal_metrics.json`, `temporal_*.png`: complete-frame numeric diagnostics,
  consecutive worst-change/flash bursts and the explicit water-loop boundary.
  Measurements supplement visual judgment rather than substitute for it.
- `black_cap_regression.json`: the rejected R3 cap defects compared with the new
  bank, alongside source geometry checks for the actual coplanar causes.

The renderer produces lossless Cycles RGB outside Git. Export applies one fixed
128-color palette using exact RGB-nearest mapping without dithering to all frames, preserving material, foliage,
actor and sky ramps. Gallery delivery uses exact 2× nearest enlargement from 480×320.
The cast is existing pinned artwork on diagnostic alpha cards, not newly animated
models. Captures are not repainted, retouched or replaced with reference art.

## Local reproduction and checks

Local validation passed **94 tests and 129 subtests** in 253.32 seconds. The
delivery contains 31 cases / 72 seconds and 990 unique logical PNGs; 991 raw RGB
renders retain the inclusive endpoints. Source and playback total **55,546,827
bytes (52.974 MiB)** against the 64 MiB budget. Actual saved-scene inspection,
exact coast and initial cast-pose RGB reproduction, the shader counterexample,
known-cap regression, native/window scaling, Reduced Motion and save/settings
restoration checks passed. See `local_checks.json` and the individual reports.

The uncontended actual-player run measured 1,205 draws: median **3.90 ms**,
p95 **5.75 ms**, maximum **76.64 ms**. Its p95 meets the 16.67 ms target; this
local headless measurement does not guarantee that every frame meets the budget
on every machine. Capture/encoding and render-contended preflight timings are
separate measurements. Numeric diagnostics supplement the required visual
review; they do not establish likeness approval.

Use official Blender 4.3.2 build 32f5fdce0a0a with OpenImageDenoise. Set
`BLENDER_BIN` to that executable and follow the source recipe for proof, complete
motion render and export. Then run from the repository root:

```sh
python tools/check_fire_veinhold_material_study.py
python tools/capture_fire_veinhold_material_study.py
python tools/compare_fire_veinhold_material_study.py --blender "$BLENDER_BIN"
python tools/analyze_fire_veinhold_material_motion.py --chronology-dir /tmp/jrpg-material-chronology
python tools/play_fire_veinhold_material_study.py
python tools/verify_fire_veinhold_saved_scene.py --blender "$BLENDER_BIN" --raw-dir /tmp/jrpg-material-raw --output docs/reviews/fire_veinhold_material_study
"$BLENDER_BIN" -b assets/source/cinematics/fire_veinhold/environment/main_island/material_study/material_study.blend --python-exit-code 1 --python assets/source/cinematics/fire_veinhold/environment/main_island/material_study/inspect_scene.py
"$BLENDER_BIN" -b assets/source/cinematics/fire_veinhold/environment/main_island/material_study/material_study.blend --python-exit-code 1 --python assets/source/cinematics/fire_veinhold/environment/main_island/material_study/check_shader_regression.py -- --output /tmp/jrpg-shader-regression.json
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest -q tests/test_material_study.py tests/test_material_study_gallery.py tests/test_material_study_review_gate.py tests/test_gallery_session.py tests/test_gallery_catalogue.py tests/test_gallery_ui.py
python tools/check_frozen_material_study.py
```

The inspector writes `/tmp/jrpg-material-scene-inspection.json`. Builds, renders,
captures, tests and reviews run locally. **No GitHub Actions are added or used.**
Run the wall-clock benchmark without concurrent Blender renders or video
encoding. The complete ordered chronology can be regenerated from the committed
bank; its temporary sheets are kept outside Git and bound by report hashes.
Collision, complete-island assembly, smoke, final actions, soundtrack and a movie
player are outside this originally declared scope. The actual PNG-bank Gallery
fixture, controls, state restoration, animation and pixel delivery are in scope.

## Independent results

R20 did not pass: A 96/FAIL (materials 17 below 18), B 97/PASS, and
C 96/INCOMPLETE (stale reproduction image). Its unchanged reports and rejected
gate are preserved in [prior_r20](prior_r20/README.md). The fresh R24 results
below each meet the total minimum, every category floor and zero blockers.

| Reviewer | Silhouette /30 | Forms /25 | Materials /20 | Lighting /15 | Detail /10 | Total /100 | Result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [/root/material_final_a](reviewer_1.json) | 30 | 25 | 19 | 14 | 10 | **98** | PASS |
| [/root/material_final_b](reviewer_2.json) | 30 | 24 | 19 | 14 | 10 | **97** | PASS |
| [/root/material_final_c](reviewer_3.json) | 30 | 24 | 19 | 14 | 9 | **96** | PASS |

All three reports bind the same 1,188-input freeze `4302476a426f125bb40390774c4c2d0f2cb3b13799b7f5154cb6e739274f4066`.
The actual [local merge gate](merge_gate.json) passes. Reports were withheld
from peers until all three assessments finished; no earlier score carried.
Their inspection methods, disclosures and limitations remain in each unchanged
report.

Scores cannot be averaged, rounded or carried forward from a changed revision.

The [rejected R3 reports](prior_r3/README.md),
[rejected R13 reports](prior_r13/README.md) and
[rejected R16 reports](prior_r16/README.md) are retained as history. Corrections
include separated rock caps, grounded fractured volumes, outward bench faces,
actual wet material slots, finer irregular grain, upward water-contact foam,
periodic water detail, readable night lighting and protected palette ramps.
Missing comparison, silhouette and Reduced Motion evidence has been supplied by
the revised tooling. Historical failures are not rewritten as approvals.

R24 replaces the broad water reflection mask with authored thin broken crest
groups and quiet distance treatment, restrains broad basalt sidewall marks, and
uses exact nearest-color export to avoid amplified far-water grain. The retained
reproduction report, PNG and raw-source binding are checked together; regression
tests reject the genuine R20 stale-image pattern. These corrections do not change
the approved references, scope, category floors or three-reviewer minimum.
