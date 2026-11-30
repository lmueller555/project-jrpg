# Review media consolidation

This pass consolidates byte-identical media within the review-evidence role.
Authoring originals, runtime assets, frozen test fixtures, current exporter
products and declared source inputs remain separate and unchanged.

[manifest.json](manifest.json) records each original alias, its retained owner,
byte count and SHA-256 at baseline
`6d2e1b2883d7cd0241c5eac5d6d56f60a1b99cf8`. It also records protected review
inputs and their retention reasons. Canonical files point directly to real
retained review files; there are no alias chains or filesystem links.

Current Markdown links use retained files. Historical capture JSON and logs keep
their original paths and independently recorded normal/Reduced Motion results.
`tools.review_media.review_media_path` resolves known missing aliases and checks
that retained bytes still match their exact recorded identity. It leaves assets,
file-like objects, fresh existing outputs and unregistered missing paths alone.
A registered alias with a missing, changed or out-of-scope owner fails explicitly.
Capture readers resolve aliases before optional existence checks, so removal does
not silently disable before/after comparisons.
Historical `SHA256SUMS` and capture records describe the original file layout.
For removed paths, use the registry check below or resolve the filename before
reading; those old records are preserved rather than rewritten as new captures.

```sh
python -m tools.review_media --check
python -m tools.review_media docs/reviews/veinhold_iselin_front_run/face_preview_reduced_motion.mp4
python -m pytest tests/test_review_media.py
```

The two identical frontal preview movies retain separate mode receipts and
behavior checks; only their physical media is shared. Frame lists, durations,
source geometry and gameplay rendering are unchanged.

Canonical owners are frozen review evidence. Write fresh captures into a new
output directory. Fresh physical files take precedence during capture, while
`--check` reports recreated aliases before publication. If an owner must change,
preserve its recorded version first and deliberately migrate its dependents;
changing an image must not silently replace historical evidence.

[validation.json](validation.json) records the executed checks and measured
checkout savings. All 3,176 active methods ran: 3,129 passed, with
86 failure events matching the PR #677 baseline by method, multiplicity
and assertion location. There are zero new failures. The focused checks passed
43 methods and 1,145 subtests. After resolving the archive verifier's additional
read dependency, its affected method passed on rerun; final suite counts include
that correction. All 26 archive/resolver checks also passed, with 254 subtests. Independent source/runtime/fixture ownership and remaining
source-reference candidates are outside this conservative review-media pass.
Git already stores identical blobs once; these are tracked-checkout savings.
