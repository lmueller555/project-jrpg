"""Freeze the completed candidate/evidence before three independent final reviews."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'assets/source/cinematics/fire_veinhold/environment/main_island/material_study'
REVIEW = ROOT / 'docs/reviews/fire_veinhold_material_study'
BASE = '6c1d46533504ed3876b64d682ecce8875e27a629'
sys.path.insert(0, str(ROOT))
from tools.verify_fire_veinhold_saved_scene import check_reproduction_evidence
from tools.check_frozen_material_study import MIN_TOTAL


def freeze():
    cfg = json.loads((SOURCE / 'scene_config.json').read_text())
    manifest = json.loads((ROOT / 'assets/story/fire_veinhold_material_study/manifest.json').read_text())
    assert cfg['candidate_id'] == manifest['candidate_id']
    # Reject stale labeled evidence even when its filename is not in the
    # required-report list below. Historical records belong in prior_r3/.
    for path in REVIEW.glob('*.json'):
        if path.name=='freeze.json' or path.name.startswith('reviewer_'):continue
        data=json.loads(path.read_text())
        if isinstance(data,dict) and 'candidate_id' in data:
            assert data['candidate_id']==cfg['candidate_id'],'Stale current report: '+path.name
    manifest_hash=hashlib.sha256((ROOT/'assets/story/fire_veinhold_material_study/manifest.json').read_bytes()).hexdigest()
    for name in ['asset_validation.json','game_validation.json','wall_clock_validation.json',
                 'temporal_metrics.json','comparison_manifest.json','scene_inspection.json',
                 'saved_scene_reproduction.json','raw_proof_report.json','raw_motion_report.json','cast_motion_report.json']:
        report=json.loads((REVIEW/name).read_text())
        assert report['candidate_id']==cfg['candidate_id'], 'Stale evidence: '+name
        if 'manifest_sha256' in report:assert report['manifest_sha256']==manifest_hash,name
        if 'source_freeze_sha256' in report:assert report['source_freeze_sha256']==manifest['source_freeze_sha256'],name
        if 'blend_sha256' in report:assert report['blend_sha256']==manifest['blend_sha256'],name
        if 'cast_source_freeze_sha256' in report:assert report['cast_source_freeze_sha256']==manifest['cast_source_freeze_sha256'],name
    comparisons=json.loads((REVIEW/'comparison_manifest.json').read_text())
    check_reproduction_evidence(REVIEW)
    assert comparisons['game_validation_sha256']==hashlib.sha256((REVIEW/'game_validation.json').read_bytes()).hexdigest()
    captures=json.loads((REVIEW/'game_validation.json').read_text())
    for item in captures['normal'].values():
        assert hashlib.sha256((REVIEW/item['game_capture']).read_bytes()).hexdigest()==item['game_capture_sha256']
    for item in captures['reduced_motion'].values():
        for name,digest in item['capture_sha256'].items():assert hashlib.sha256((REVIEW/name).read_bytes()).hexdigest()==digest

    # Include the complete PR, not only modifications since a draft commit.
    changed = subprocess.check_output(['git', 'diff', '--name-only', BASE], cwd=ROOT, text=True).splitlines()
    untracked = subprocess.check_output(['git', 'ls-files', '--others', '--exclude-standard'], cwd=ROOT, text=True).splitlines()
    paths = set(changed + untracked)
    contract = json.loads((SOURCE / 'reference_contract.json').read_text())
    paths.update(ref['path'] for ref in contract['references'])
    paths.update(['AGENTS.md', 'docs/REFERENCE_TO_3D_STANDARD.md', 'main.py',
                  'cutscene_gallery.py', 'gallery_session.py', 'material_study_player.py',
                  'requirements.txt', 'tools/requirements-assets.txt', 'requirements-dev.txt'])
    # Reports cite this digest, so they cannot be inputs to their own freeze.
    # The prose result table may be updated after reports; all art/capture inputs
    # and technical results remain frozen.
    excluded = {'README.md', 'freeze.json', 'reviewer_1.json', 'reviewer_2.json', 'reviewer_3.json', 'merge_gate.json'}
    paths = {name for name in paths if not (
        Path(name).parent == REVIEW.relative_to(ROOT) and Path(name).name in excluded)}
    files = []
    for name in sorted(paths):
        path = ROOT / name
        if not path.is_file():
            continue  # A deleted file is not an input to the surviving candidate.
        files.append({'path': name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                      'bytes': path.stat().st_size})
    data = {'candidate_id': cfg['candidate_id'], 'creator_id': '/root', 'base_commit': BASE,
            'scope': cfg['scope'],
            'review_protocol': f'Three independent non-creator reviewers; each >={MIN_TOTAL}, all category floors, zero blockers. Peer reports withheld until all complete. No GitHub Actions.',
            'source_freeze_sha256': hashlib.sha256((SOURCE / 'source_freeze.json').read_bytes()).hexdigest(),
            'files': files}
    path = REVIEW / 'freeze.json'
    path.write_text(json.dumps(data, indent=2) + '\n')
    print(json.dumps({'candidate_id': cfg['candidate_id'], 'files': len(files),
                      'frozen_manifest_sha256': hashlib.sha256(path.read_bytes()).hexdigest()}, indent=2))


if __name__ == '__main__':
    freeze()
