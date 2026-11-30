"""Resolve recorded review-media aliases without changing runtime asset lookup.

Aliases preserve exact captured bytes. Fresh physical files take precedence;
missing unregistered files retain their normal missing-file behavior.
"""
from __future__ import annotations

import argparse
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = 'docs/reviews/media_deduplication/manifest.json'


def _review_name(value):
    if not isinstance(value, str):
        raise ValueError('Review media names must be strings')
    path = PurePosixPath(value)
    if path.is_absolute() or '..' in path.parts or not value.startswith('docs/reviews/'):
        raise ValueError('Review media alias leaves docs/reviews: '+value)
    return value


@lru_cache(maxsize=8)
def _registry(path, modified, changed):
    data = json.loads(path.read_text())
    if data.get('version') != 1 or not isinstance(data.get('aliases'), dict):
        raise ValueError('Invalid review media registry')
    aliases = data['aliases']
    for name, row in aliases.items():
        _review_name(name)
        canonical = _review_name(row['canonical'])
        if canonical in aliases:
            raise ValueError('Review media aliases must point directly to a retained file')
        if (type(row['bytes']) is not int or row['bytes'] < 0
                or len(row['sha256']) != 64
                or any(ch not in '0123456789abcdef' for ch in row['sha256'])):
            raise ValueError('Invalid review media content identity')
    return aliases


@lru_cache(maxsize=512)
def _verified(path, expected, size, modified, changed):
    payload = path.read_bytes()
    if len(payload) != size or sha256(payload).hexdigest() != expected:
        raise ValueError('Recorded review media bytes changed: '+str(path))


def review_media_path(value, *, root=ROOT):
    """Return the physical file for a known missing review alias.

    File-like objects, ordinary assets and existing outputs pass through.
    A registered alias with a missing/changed canonical file fails explicitly,
    so optional historical comparisons cannot silently skip missing evidence.
    """
    if not isinstance(value, (str, Path)):
        return value
    path = Path(value)
    root = Path(root).resolve()
    try:
        name = path.resolve().relative_to(root).as_posix()
    except ValueError:
        return value
    if not name.startswith('docs/reviews/') or path.exists():
        return value
    registry = root/REGISTRY
    stat = registry.stat()
    aliases = _registry(registry, stat.st_mtime_ns, stat.st_ctime_ns)
    row = aliases.get(name)
    if row is None:
        return value
    canonical = (root/row['canonical']).resolve()
    if not canonical.is_relative_to(root/'docs/reviews'):
        raise ValueError('Review media canonical file leaves docs/reviews')
    stat = canonical.stat()
    if not canonical.is_file():
        raise ValueError('Review media canonical path is not a file')
    _verified(canonical, row['sha256'], row['bytes'], stat.st_mtime_ns, stat.st_ctime_ns)
    return canonical


def check_registry(root=ROOT):
    root = Path(root).resolve()
    registry = root/REGISTRY
    stat = registry.stat()
    aliases = _registry(registry, stat.st_mtime_ns, stat.st_ctime_ns)
    for name in aliases:
        path = root/name
        if path.exists():
            raise ValueError('A removed review duplicate was recreated: '+name)
        review_media_path(path, root=root)
    return len(aliases)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', nargs='?', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.check:
        print(f'Verified {check_registry()} review aliases and their exact canonical bytes.')
    elif args.path is not None:
        print(review_media_path(args.path))
    else:
        parser.error('Supply a review path or --check')


if __name__ == '__main__':
    main()
