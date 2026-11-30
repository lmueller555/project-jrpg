# Historical media rewrite and recovery

Publication: **19,410 audited historical media versions removed from the
published branch history**, with the recovery migration merged through PR #675.
The verified original repository and recovery packs are retained separately in
the development workspace. GitHub release-asset uploads through this connection
return HTTP 401; these archives have not been uploaded as release assets.

The audited removal list contains 19,410 exact historical media blobs, all absent
from current `main`. The trial removes exactly those versions and preserves every
other file blob. The current tree at original commit
`a1835711130f67dbf38fc85d2fc92f37827d125f` is byte-identical at trial commit
`398dff6cff6289f6907f3e314462f6a187ba49a7`.

Original/source artwork, Blender versions, current assets, explicit historical
inputs and unmerged contributions are protected. This is a version-ID cleanup;
do not repeat it as a path-wide deletion. The historical originals require their
archive to reproduce older builds that depended on removed versions.

## Records

- [`removed-blob-ids.txt`](removed-blob-ids.txt): exact audited Git blob SHA-1 IDs.
- [`commit-map.tsv`](commit-map.tsv): original-to-trial commit identities through
  the pre-cleanup snapshot, including unchanged IDs and pruned commits. Later
  publication commits receive their own final mapping in the archive manifest.
- [`validation.json`](validation.json): preservation, recovery and test checks.
- The full path/content-SHA-256 inventory is delivered separately as
  `historical-media-audit.zip`; aliases are deduplicated by blob ID.

## Retained historical inputs

`tools.historical_git` resolves an original revision directly when available,
then consults the commit map in a rewritten clone. The Caelan outline comparison,
well-before comparison, fixed dungeon baseline and optional review-archive source
verification use this resolver. Their retained input bytes are unchanged.

The map changes identities, not file hashes. A removed media file cannot be
reconstructed from its mapped commit. Select a restored original repository to
read exact original bytes instead:

```sh
export JRPG_ORIGINAL_HISTORY_GIT_DIR=/absolute/path/to/restored-original.git
python -m tools.historical_git b333b1afb7003e9b9d7c5a3c7748f75e6ab7f27b docs/reviews/veinhold_face_reveal/shot07.mp4 --output /tmp/original-shot07.mp4
```

## Recovering a review file

Use the file path recorded in its original capture JSON or the cleanup inventory.
The inventory's `original_url` retains its historical meaning; its added
`git_blob_sha1` and `recovery_url` identify the exact file and current recovery
route. Some removed checkout copies still have identical bytes elsewhere in
current history and remain directly available at a mapped commit. Blobs that
were actually purged require the original archive.

The independently verified original bare repository is the complete backup.
A smaller recovery pack contains original objects absent from the clean history,
along with the original reference snapshot. A separate 8.8 MB supplement also
preserves original local-only objects that a clone of the advertised branches
would not supply. Paired with a full clean mirror, importing both packs
reconstructs the original commit IDs, trees and media. The restoration rehearsal
verifies the recovered graph with `git fsck`, and an object-closure audit verifies
coverage using only advertised remote history plus the two recovery packs.
Archive locations in this workspace:

- Full original bare repository: `/workspace/history-backup-2026-11-29.git`.
- Recovery pack: `/workspace/history-rewrite-prepared/history-recovery-2026-11-29.pack`.
- Supplement and restoration instructions: `/workspace/history-rewrite-prepared/archive-instructions.zip`.

Exact pack sizes and SHA-256 hashes are recorded in `validation.json` and the
prepared archive manifest. Copy the retained archive files to your own storage
for long-term retention; the workspace location is not a remote hosting service.

## Existing clones and branches

After publication, start from a fresh clone and reapply uncommitted work or
unmerged changes onto the new history. The full remote reference snapshot and
old-to-new map are retained with the archive. Merging an old branch can reintroduce
the discarded history. Restored original repositories are archival copies; keep
their old refs separate from the cleaned remote.

All affected advertised branches must move together using their recorded leases.
Any future archive tag must point into cleaned history. GitHub-managed PR refs and caches
can retain old data and delay a decrease in GitHub's reported repository size;
fresh-clone size is measured separately from that server-side retention.
