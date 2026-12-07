# Local Blender material-study review

**DRAFT — acceptance failed; do not merge.** The local implementation and
production Gallery evidence are retained for review. Main remains unchanged.

This record covers the first coastal material/lighting study, not the complete
island or a replacement opening. The [source recipe](../../../assets/source/cinematics/fire_veinhold/environment/main_island/material_study/README.md)
and [pinned contract](../../../assets/source/cinematics/fire_veinhold/environment/main_island/material_study/reference_contract.json)
identify current scope, approved references and future work. The
[central standard](../../REFERENCE_TO_3D_STANDARD.md) owns acceptance.

## Candidate and evidence

The [frozen manifest](freeze.json) binds 817 input/evidence files for candidate
`material-study-r3`; SHA-256
`5c6321f60f103bda4bfbbb62ab60ba12c9162cedae7b32d094dddc354751e9e1`.
Three independent non-creator reviewers inspected that same revision and
withheld their reports from peers until all three were complete.

- `scene_inspection.json`: read-only inspection of the actual saved `.blend`.
- `asset_validation.json`: complete bank integrity, palette, timing and size checks.
- `game_validation.json`: real isolated Gallery draw/update route, logical-to-display
  delivery, cache, Reduced Motion, completion and persistent-state checks.
- `game/`: native 960×640 captured game views, including scene review labels.
- `gallery_contact_sheet.png`: labeled reduced-size overview; native captures remain.
- `gallery_motion.mp4`: actual Gallery capture of matched 60 Hz camera paths and
  two consecutive repetitions of the four-second water loop. This encoded review
  copy is not a new movie player; lossless source bank/captures govern pixel fidelity.

The renderer produces lossless Cycles RGB frames outside Git. The declared asset
export applies one pinned 128-color palette without dithering to every logical
frame, then the Gallery presents it with exact nearest enlargement. Captured game
images are not repainted or replaced with the reference art. The cast is the
existing approved artwork on diagnostic alpha cards, not newly animated models.

## Local reproduction and checks

From the repository root, using the recorded Blender version and asset dependencies:

```sh
python tools/build_fire_veinhold_material_study.py --mode proof --output /tmp/jrpg-material-raw
python tools/build_fire_veinhold_material_study.py --mode render --output /tmp/jrpg-material-raw
python tools/export_fire_veinhold_material_study.py --raw-dir /tmp/jrpg-material-raw
python tools/check_fire_veinhold_material_study.py
python tools/capture_fire_veinhold_material_study.py
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest -q tests/test_material_study.py tests/test_material_study_gallery.py tests/test_gallery_session.py tests/test_gallery_catalogue.py tests/test_gallery_ui.py
blender -b assets/source/cinematics/fire_veinhold/environment/main_island/material_study/material_study.blend --python-exit-code 1 --python assets/source/cinematics/fire_veinhold/environment/main_island/material_study/inspect_scene.py
```

The read-only Blender inspector writes `/tmp/jrpg-material-scene-inspection.json`.
Builds, renders, captures, tests and agent reviews run locally. No Actions workflow
is added or invoked. Three independent non-creator reports must assess the same
frozen candidate and evidence before merge; preliminary inspection is not approval.

Collision, complete-island views/assembly, smoke, final character actions, soundtrack
and decoded movie-player behavior are outside this declared study scope. The actual
PNG-bank Gallery fixture and its controls, state restoration and pixel delivery
are in scope and must pass.

## Independent results and merge decision

| Reviewer | Silhouette /30 | Forms /25 | Materials /20 | Lighting /15 | Detail /10 | Total | Decision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [Reviewer 1](reviewer_1.json) | 29 | 23 | 16 | 13 | 8 | 89 | INCOMPLETE |
| [Reviewer 2](reviewer_2.json) | 29 | 22 | 16 | 13 | 8 | 88 | INCOMPLETE |
| [Reviewer 3](reviewer_3.json) | 29 | 22 | 16 | 12 | 8 | 87 | INCOMPLETE |

All three totals fall below 96 and several categories miss their floors. The
provided technical checks pass; **the visual/evidence gate fails**. No asset
approval, production-opening replacement, publication to main or merge is claimed.
`python tools/check_frozen_material_study.py` deliberately exits nonzero for these
reports; it must pass only after three valid approvals of one future candidate.

The principal visual failures are coplanar cliff-cap artifacts, repetitive
geological forms, dense mottled texture treatment, weak night value separation,
and water/foliage marks that do not closely match the approved clustered finish.
Required visual evidence is incomplete: the current capture tool checks Reduced
Motion behavior but does not retain Reduced Motion pictures; silhouette overlays
and an explicit actual Ice Reaper comparison-frame pin are also missing. Reviewers
inspected decoded temporal samples and neighboring frames, and explicitly did not
claim a real-time continuous playback clearance. These omissions are blockers,
not waived requirements. Full deductions and limitations remain in the reports.

A local correction proof identified and removed the cap artifact by separating
coplanar surfaces, but further art inspection still found substantial finish/form
mismatches. That unfrozen experiment is not included in the candidate or claimed
as accepted work. The draft retains the exact tested and scored revision rather
than mixing its runtime bank with unreviewed source changes.

Before resubmission: correct the geology, clustered material finish, selective
night highlights, scrub and water; supply the missing comparison evidence; rebuild
and capture the actual Gallery output; freeze a new revision; and have all three
reviewers independently assess that same revision again. Old failed reports
cannot be converted into passing reports by updating scores or changing targets.
