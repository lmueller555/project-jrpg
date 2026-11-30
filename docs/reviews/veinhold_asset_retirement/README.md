# Veinhold character asset retirement

The live cinematic remains 55 seconds with eight Gallery shots. Shot 6 uses the
three pixel banks; Shots 7 and 8 use pixel Lucan and the retained painted Iselin
and Crown soldier performances. This cleanup changes asset ownership and source
accounting, not the approved drawings, exposures, camera, audio or staging.

## Retirement and recovery

[retired_files.json](retired_files.json) records each retired path, original Git
blob, byte count and SHA-256 at original revision
`9a4769401293d33470d8242d3528d8afb7efb278`. Ordinary deletion preserves these
objects in Git history. Read an original file with `git show REVISION:PATH`, or
browse the original revision on GitHub. The independent history-rewrite backups
remain separate and untouched.

The receipt includes two exact appearance images relocated from unselected side
exports into retained frontal source folders. Five original corrected Lucan PNGs
are retained in `tests/fixtures/prologue_motion/lucan_observations/` for specific
registration, sole-identity and hand-transition controls. Existing rejected-art
fixtures remain unchanged. They are historical test inputs, not production banks.

The live `bridge_running/environment/`, current source masters, frontal pixel
candidates, orbit study, current reviews, music and gameplay assets remain.

## Current authoring and checks

```sh
python tools/export_prologue_bridge_background.py --check
python tools/export_prologue_pixel_cast.py --check
python tools/export_prologue_iselin_side_run.py --check
python tools/export_prologue_crown_soldier_side_run.py --check
python tools/export_prologue_faces.py --check
python tools/export_prologue_iselin_front_run.py --check
python tools/export_prologue_crown_soldier_front_run.py --check
python tools/build_prologue_face_environment.py --check
python tools/build_prologue_bridge_ascent.py --verify
python tools/build_prologue_bridge_ascent.py --check
python tools/audit_prologue_motion.py
python tools/audit_prologue_hands.py
python tools/audit_prologue_braid.py
python -m pytest tests/test_prologue_asset_retirement.py tests/test_prologue_motion.py tests/test_prologue_hands.py tests/test_prologue_pixel_cast.py
```

The painted exporter and default painted motion/hand audits cover Iselin and the
Crown soldier. Lucan's live coverage uses his selected pixel source/export and
presentation tests. `audit_prologue_motion.py --actor lucan --before` still
exercises rejected historical paintings; it is expected to report violations.
`export_prologue_runners.py` is retired and cannot recreate its old banks.

Frontal provenance follows selected actor folders. Ascent provenance follows
selected performances, their raw authoring inputs, shared scenery and guards.
Unselected historical actor siblings do not enter either build via broad globs.
Both complete picture sequences are reproduced from retained sources and checked
against the original runtime bytes; their recipes are derived by the exporters.

[protected_reference_migration.json](protected_reference_migration.json) records
retired memberships and explicit metadata-only changes to preservation snapshots.
Retained image hashes are never refreshed to conceal pixel differences. The
front-candidate source/provenance products are regenerated after that migration;
their retained drawings remain unchanged. Historical review logs still describe
the original revision, rather than current validation.

## Verification

[validation.json](validation.json) records the executed checks, exact storage
measurements, provenance comparison and 38 unchanged production frame/state
witnesses. All 3,166 collected methods ran in two disjoint
partitions: 3,119 passed, with 86 reported failures
and 21,301 passing subtests. All failures match the
[PR #676 baseline](https://github.com/lmueller555/project-jrpg/pull/676) by method,
multiplicity and source assertion location. There are zero new failures; the
existing failures remain separately scoped. The cinematic partition passed
425 methods; its two failures are the recorded millrace save-resumption cases.

All seven retained source exporters reproduce their products. Eight CLI checks
verify current audit success, real rejected-art failures and rejection of retired
Lucan command-line selections. Both complete picture sequences were freshly
reproduced, and the ascent's source/output integrity check passes. Retained
images, animation media and audio are byte-identical. Twenty-nine duplicate
review stills generated during reproduction were excluded from the checkout
changes; existing review evidence is preserved.
