"""Read original review inputs after a documented Git history rewrite."""
from __future__ import annotations

import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
COMMIT_MAP = ROOT/'docs/reviews/history_media_rewrite/commit-map.tsv'
ARCHIVE_ENV = 'JRPG_ORIGINAL_HISTORY_GIT_DIR'


def git_context(revision, *, root=None, commit_map=None):
    """Prefer exact original bytes; resolve rewritten IDs in a clean clone.

    Set JRPG_ORIGINAL_HISTORY_GIT_DIR to a restored original bare repository
    when the original input itself was intentionally archived. A rewritten
    commit can supply retained inputs, but cannot recreate removed media.
    """
    root = Path(root or ROOT)
    prefix = ['git']
    archive = os.environ.get(ARCHIVE_ENV)
    if archive:
        prefix.append('--git-dir='+str(Path(archive).expanduser().resolve()))

    def resolve(value):
        result = subprocess.run(
            [*prefix, 'rev-parse', '--verify', '--quiet', '--end-of-options', value+'^{commit}'],
            cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return result.stdout.strip() if result.returncode == 0 else None

    resolved = resolve(revision)
    if resolved:
        return prefix, resolved, root
    # An explicitly selected original archive must be complete; silently using
    # a different repository would make exact historical verification misleading.
    if not archive:
        path = Path(commit_map or COMMIT_MAP)
        if path.is_file() and re.fullmatch(r'[0-9a-fA-F]{7,40}', revision):
            entries = [line.split() for line in path.read_text().splitlines()[1:] if line.strip()]
            matches = [(old, new) for old, new in entries if old.startswith(revision.lower())]
            if len(matches) == 1 and matches[0][1] != '0'*40:
                resolved = resolve(matches[0][1])
                if resolved:
                    return prefix, resolved, root
    raise ValueError(
        f'Historical revision {revision!r} is unavailable. Fetch the rewritten '
        'history, or restore the original archive and set '+ARCHIVE_ENV+'. '
        'See docs/reviews/history_media_rewrite/README.md.')


def historical_bytes(revision, path, **kwargs):
    """Read an original file or its byte-preserved retained counterpart."""
    prefix, resolved, root = git_context(revision, **kwargs)
    result = subprocess.run([*prefix, 'show', f'{resolved}:{path}'], cwd=root,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        raise FileNotFoundError(
            f'{path} is not retained at {revision}. Restore the original '
            'history archive and set '+ARCHIVE_ENV+' to recover archived media.')
    return result.stdout


def historical_tree(revision, paths, **kwargs):
    """List a retained historical baseline without hard-coding its new ID."""
    prefix, resolved, root = git_context(revision, **kwargs)
    return subprocess.check_output([*prefix, 'ls-tree', '-r', resolved, '--', *paths],
                                   cwd=root, text=True)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('revision')
    parser.add_argument('path')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        payload = historical_bytes(args.revision, args.path)
    except (ValueError, FileNotFoundError) as error:
        parser.exit(1, str(error)+'\n')
    args.output.write_bytes(payload)
    print(f'Recovered {len(payload)} original bytes to {args.output}')
