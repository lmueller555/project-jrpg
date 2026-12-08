"""Prove the saved-scene inspector rejects the former unmasked-wave connection.

Run in official Blender with material_study.blend open. The counterexample is
in memory only: this script never saves the scene or changes production inputs.
"""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import sys

import bpy

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
blend = HERE / 'material_study.blend'
assert Path(bpy.data.filepath).resolve() == blend.resolve()
before = hashlib.sha256(blend.read_bytes()).hexdigest()
runpy.run_path(str(HERE / 'inspect_scene.py'))

nodes = bpy.data.materials['seawater'].node_tree.nodes
links = bpy.data.materials['seawater'].node_tree.links
bump = next(node for node in nodes if node.bl_idname == 'ShaderNodeBump')
wave = next(node for node in nodes if node.bl_idname == 'ShaderNodeTexWave')
links.new(wave.outputs['Fac'], bump.inputs['Height'])
try:
    runpy.run_path(str(HERE / 'inspect_scene.py'))
except AssertionError as error:
    assert str(error) == 'Water bump bypasses masked crest mix', str(error)
else:
    raise AssertionError('Inspector accepted the former unmasked-wave defect')

assert hashlib.sha256(blend.read_bytes()).hexdigest() == before
report = {
    'candidate_id': json.loads((HERE / 'scene_config.json').read_text())['candidate_id'],
    'blend_sha256': before,
    'pass': True,
    'actual_saved_scene_passes': True,
    'unmasked_wave_counterexample_rejected': True,
    'source_blend_unchanged': True,
    'method': 'Run actual inspector, replace bump height link in memory with bare wave, require specific inspector rejection. Never save.',
}
args.output.parent.mkdir(parents=True, exist_ok=True)
args.output.write_text(json.dumps(report, indent=2) + '\n')
print('SHADER_REGRESSION_PASS', json.dumps(report))
