"""Keep historical capture controls working after exact-media consolidation."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import shutil

import pytest
from PIL import Image

from tools.review_media import REGISTRY, ROOT, check_registry, review_media_path


@pytest.fixture
def review_root(tmp_path):
    alias = tmp_path/'docs/reviews/old/control.png'
    owner = tmp_path/'docs/reviews/retained/control.png'
    owner.parent.mkdir(parents=True)
    owner.write_bytes(b'original capture')
    registry = tmp_path/REGISTRY
    registry.parent.mkdir(parents=True)
    row = dict(canonical=owner.relative_to(tmp_path).as_posix(),
               bytes=owner.stat().st_size, sha256=sha256(owner.read_bytes()).hexdigest())
    registry.write_text(json.dumps(dict(version=1, aliases={alias.relative_to(tmp_path).as_posix(): row})))
    return tmp_path, alias, owner, registry


def test_published_aliases_retain_exact_content_and_removed_names():
    data = json.loads((ROOT/REGISTRY).read_text())
    assert data['aliases']
    assert check_registry() == len(data['aliases'])
    assert sum(row['bytes'] for row in data['aliases'].values()) == data['gross_removed_bytes']
    for name, row in data['aliases'].items():
        assert not (ROOT/name).exists()
        payload = review_media_path(ROOT/name).read_bytes()
        assert len(payload) == row['bytes']
        assert sha256(payload).hexdigest() == row['sha256']


def test_alias_reads_original_bytes_and_fresh_capture_takes_precedence(review_root):
    root, alias, owner, _ = review_root
    assert review_media_path(alias, root=root) == owner
    alias.parent.mkdir(parents=True)
    alias.write_bytes(b'new capture')
    assert review_media_path(alias, root=root) == alias
    assert review_media_path(alias, root=root).read_bytes() == b'new capture'
    with pytest.raises(ValueError, match='recreated'):
        check_registry(root)


def test_unregistered_missing_files_assets_and_streams_keep_normal_behavior(review_root):
    root, _, _, _ = review_root
    missing = root/'docs/reviews/unrecorded/missing.png'
    assert review_media_path(missing, root=root) == missing
    with pytest.raises(FileNotFoundError):
        review_media_path(missing, root=root).read_bytes()
    for value in (root/'assets/missing.png', root.parent/'outside.png', BytesIO(b'pixels')):
        assert review_media_path(value, root=root) is value


def test_changed_owner_cannot_silently_replace_cached_historical_capture(review_root):
    root, alias, owner, _ = review_root
    review_media_path(alias, root=root)
    owner.write_bytes(b'changed! capture')  # Same length as the accepted original.
    with pytest.raises(ValueError, match='bytes changed'):
        review_media_path(alias, root=root)


def test_missing_owner_fails_before_optional_existence_check(review_root):
    root, alias, owner, _ = review_root
    owner.unlink()
    with pytest.raises(FileNotFoundError):
        review_media_path(alias, root=root).exists()


@pytest.mark.parametrize('canonical', ['../outside.png', '/tmp/outside.png',
                                      'docs/reviews/old/control.png'])
def test_registry_rejects_escaped_targets_and_alias_chains(review_root, canonical):
    root, alias, _, registry = review_root
    data = json.loads(registry.read_text())
    data['aliases'][alias.relative_to(root).as_posix()]['canonical'] = canonical
    registry.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        review_media_path(alias, root=root)


def test_owner_symlink_cannot_escape_review_evidence(review_root):
    root, alias, owner, _ = review_root
    outside = root/'outside.png'
    outside.write_bytes(owner.read_bytes())
    owner.unlink()
    owner.symlink_to(outside)
    with pytest.raises(ValueError, match='leaves docs/reviews'):
        review_media_path(alias, root=root)


def test_real_opening_comparisons_execute_and_still_reject_changed_frames(tmp_path):
    from tools.capture_ice_reaper_continuity import PREVIOUS, verify_opening

    names = ('0000_brush.png', '0060_wide.png', '0252_alarm.png')
    assert all(not (PREVIOUS/name).exists() for name in names)
    for name in names:
        shutil.copyfile(review_media_path(PREVIOUS/name), tmp_path/name)
    results = verify_opening(tmp_path)
    assert results == [dict(file=name, unchanged=True) for name in names]
    path = tmp_path/names[1]
    with Image.open(path) as original:
        changed = original.convert('RGBA')
    pixel = changed.getpixel((0, 0))
    changed.putpixel((0, 0), (pixel[0] ^ 255, *pixel[1:]))
    changed.save(path)
    with pytest.raises(AssertionError, match=names[1]):
        verify_opening(tmp_path)
