"""Read-only diagnostic masks from the saved production scene, never a beauty substitute.

Invoke Blender with the saved .blend and this script. Nothing is saved back to
the source. The emission override exists only to identify actual mesh silhouettes.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

parser = argparse.ArgumentParser()
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
args.output.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
source = Path(bpy.data.filepath)
source_hash = hashlib.sha256(source.read_bytes()).hexdigest()
scene.render.resolution_x, scene.render.resolution_y = 480, 320
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.color_mode = 'RGBA'
scene.cycles.samples = 1
scene.cycles.adaptive_min_samples = 1
scene.cycles.use_denoising = False
scene.use_nodes = False
override = bpy.data.materials.new('diagnostic_mask_only')
override.use_nodes = True
nodes = override.node_tree.nodes
nodes.clear()
white = nodes.new('ShaderNodeEmission')
white.inputs['Color'].default_value = (1, 1, 1, 1)
output = nodes.new('ShaderNodeOutputMaterial')
override.node_tree.links.new(white.outputs[0], output.inputs[0])
scene.view_layers[0].material_override = override
camera = scene.camera
records = {}


def capture(name, objects, position, target, *, lens=40, ortho=None):
    visible = {ob.name for ob in objects}
    for collection in bpy.data.collections:
        collection.hide_render = False
    for ob in scene.objects:
        if ob.type == 'MESH':
            ob.hide_render = ob.name not in visible
    camera.location = position
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.data.type = 'ORTHO' if ortho else 'PERSP'
    camera.data.lens = lens
    if ortho:
        camera.data.ortho_scale = ortho
    scene.render.filepath = str(args.output / (name + '.png'))
    bpy.ops.render.render(write_still=True)
    records[name] = {'position': position, 'target': target, 'lens_mm': lens,
                     'orthographic_width_m': ortho, 'objects': sorted(visible)}


coast = [ob for ob in scene.objects
         if 'STUDY_GEOMETRY' in {col.name for col in ob.users_collection}
         and ob.type == 'MESH' and ob.name != 'sea_at_zero'
         and not ob.name.startswith(('foam_', 'broken_surf_', 'scrub_'))
         and not ob.get('outline_shell') and not ob.get('water_contact')]
sample = [ob for ob in scene.objects
          if ob.get('sample_material') == 'dry_basalt'
          and not ob.name.startswith('sample_floor_') and not ob.get('outline_shell') and not ob.get('water_contact')]
capture('coast_perspective', coast, (55, -96, 80), (0, 8, 18))
capture('coast_front', coast, (0, -160, 17.5), (0, 0, 17.5), ortho=120)
capture('coast_plan', coast, (0, 27.5, 200), (0, 27.5, 35), ortho=130)
capture('basalt_sample', sample, (-18, 77, 40.5), (-22.25, 90, 36.7), lens=45)
assert hashlib.sha256(source.read_bytes()).hexdigest() == source_hash
(args.output / 'capture.json').write_text(json.dumps({
    'candidate_blend_sha256': source_hash, 'mask_size': [480, 320],
    'purpose': 'Actual mesh silhouettes; diagnostic emission override, not production shading.',
    'source_unchanged': True, 'views': records,
}, indent=2) + '\n')
