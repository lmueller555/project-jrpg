# Historical cutscene media cleanup

This cleanup removes superseded preview movies, repeated still captures and
intermediate image sequences from thirteen early Fire Veinhold review folders.
It preserves compact visual evidence, original capture JSON, diagnostic scripts,
test logs, source provenance and the media needed by exporter checks and Gallery
thumbnail capture. No tracked game assets, source art, music, cinematic frames,
scene manifests or gameplay code are changed.

## Current evidence

- [Complete 55-second production Gallery reel, normal and Reduced Motion](../veinhold_crown_soldier_side_integration/README.md).
- [Approved cast reference models](../veinhold_cast_models/README.md).
- [Iselin side run](../veinhold_iselin_side_run/README.md) and [Crown soldier side run](../veinhold_crown_soldier_side_run/README.md).
- [Iselin frontal candidate](../veinhold_iselin_front_run/README.md) and [Crown soldier frontal candidate](../veinhold_crown_soldier_front_run/README.md). These source reviews remain separate from live adoption.
- [Current isolated orbit quality study](../veinhold_orbit_quality_study/README.md).

These directories and the negative controls under `tests/fixtures` are retained.
The old review folders still hold representative filmstrips/contact sheets,
renderer regression witnesses and the exact review products checked by the older
runner/face exporters. Their historical claims are not claims about a new capture.

## Inventory and recovery

[`inventory.csv`](inventory.csv) lists all 1,105 audited media paths with byte
counts, SHA-256 hashes, disposition, retention reason and original URLs.
Of these, 943 files (1,257,865,866 bytes) are archived and 162 files
(73,303,134 bytes) remain in the checkout. The original capture baseline is
`b333b1afb7003e9b9d7c5a3c7748f75e6ab7f27b`. The subsequent
[history cleanup](../history_media_rewrite/README.md) adds exact Git blob IDs and
recovery routes: retained copies use mapped commits, while purged versions use
the separately preserved original archive. Its publication status is recorded
in that guide.

Capture JSON and log records are retained verbatim. Their relative output paths
and hashes describe the original run, including files now archived. They are
historical receipts, not a promise that every output is still present locally.
Use the inventory's `recovery_url` for the current route; `original_url` records
the historical location. To read an original version from a restored archive
without changing the working tree, substitute its inventory path:

```sh
JRPG_ORIGINAL_HISTORY_GIT_DIR=/absolute/path/to/restored-original.git python -m tools.historical_git b333b1afb7003e9b9d7c5a3c7748f75e6ab7f27b docs/reviews/veinhold_face_reveal/shot07.mp4 --output /tmp/veinhold-original-shot07.mp4
```

Run old capture commands into a fresh output directory; use the restored original
archive when exact pre-rewrite source/media hashes are needed. Exporter `--check`
commands continue to have their canonical local inputs and review outputs.

## Storage accounting and limits

The inventory's removed-byte count measures tracked file content, before the
small replacement documentation. It is not a Git object-store savings claim.
The initial checkout cleanup did not rewrite history. The later history cleanup
has a separate archive and validation record linked above; after publication,
purged originals are recovered through that archive.
Duplicate-path savings also do not imply duplicate Git blobs.

The approved local cleanup additionally removed the rejected, untracked
painted-orbit experiment as one complete assets/tools/test bundle (150,600,400
bytes), and 99 explicitly identified ignored trial render/Blender files
(180,292,073 bytes). Those are local checkout savings, not changes included in
the PR. Saves and other ignored files were not blanket-cleaned. The tracked
2× Blender scene, current study frames and approval media are retained.

The larger legacy character source banks and exports are deferred. Some remain
live in the frontal/ascent shots or participate in exporter/provenance checks;
they require their own reference migration before retirement.

[`validation.json`](validation.json) records the checks run for this cleanup,
including a byte-for-byte audit of every tracked file under `assets/`.
