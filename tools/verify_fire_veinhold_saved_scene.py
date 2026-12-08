"""Re-render the saved .blend, without rebuilding, and compare lossless RGB pixels."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'assets/source/cinematics/fire_veinhold/environment/main_island/material_study'


def check_reproduction_evidence(review):
    """Bind the retained reproduction image to its report and exact raw proof."""
    report = json.loads((review / 'saved_scene_reproduction.json').read_text())
    proof = json.loads((review / 'raw_proof_report.json').read_text())
    image = (review / report['render']).resolve()
    assert image.is_relative_to(review.resolve()), 'Reproduction image escapes review folder'
    assert image.is_file(), 'Missing retained saved-scene reproduction image'
    assert hashlib.sha256(image.read_bytes()).hexdigest() == report['render_sha256'], \
        'Saved-scene reproduction image contradicts its report'
    assert report['reference_raw_coast_sha256'] == proof['rendered_files']['coast_moonlit.png'], \
        'Saved-scene reproduction refers to a different raw coast proof'
    assert report['candidate_id'] == proof['candidate_id']
    assert report['blend_sha256'] == proof['blend_sha256']
    assert report['pass'] and report['default_scene_reproduces_raw_coast_moonlit_exactly']
    return report


def verify(blender, raw, output):
    output.mkdir(parents=True, exist_ok=True)
    blend = SOURCE / 'material_study.blend'
    before = hashlib.sha256(blend.read_bytes()).hexdigest()
    target = output / 'saved_scene_coast_moonlit.png'
    target.unlink(missing_ok=True)
    # No source builder, relighting, material override or file save is involved.
    expression = f"import bpy; bpy.context.scene.render.filepath={str(target)!r}; bpy.ops.render.render(write_still=True)"
    subprocess.run([blender, '-b', str(blend), '-t', '5', '--python-exit-code', '1',
                    '--python-expr', expression], check=True)
    with Image.open(target) as actual, Image.open(raw / 'coast_moonlit.png') as expected:
        difference = ImageChops.difference(actual.convert('RGB'), expected.convert('RGB'))
        assert difference.getbbox() is None, 'Saved .blend does not reproduce its production coast proof'
    assert hashlib.sha256(blend.read_bytes()).hexdigest() == before
    report = {'pass': True, 'candidate_id': json.loads((SOURCE / 'scene_config.json').read_text())['candidate_id'],
              'blend_sha256': before, 'default_scene_reproduces_raw_coast_moonlit_exactly': True,
              'source_unchanged': True, 'render': target.name,
              'render_sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
              'reference_raw_coast_sha256': hashlib.sha256((raw / 'coast_moonlit.png').read_bytes()).hexdigest(),
              'limits': 'Exact default-camera reproduction; other proof poses and light presets are recorded in the builder/manifest.'}
    (output / 'saved_scene_reproduction.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--blender', default='blender')
    parser.add_argument('--raw-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    verify(args.blender, args.raw_dir, args.output)
