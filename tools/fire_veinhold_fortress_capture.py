"""Bound inspection cameras for the immutable fortress assembly.

The asset and its saved source remain untouched. This capture recipe supplies
an unobstructed low inspection arc and records the exact extension in raw proof.
"""
from pathlib import Path
import argparse, hashlib, json, math, runpy, sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'assets/source/cinematics/fire_veinhold/environment/main_island/fortress_reservoir'
REVIEW = ROOT/'docs/reviews/fire_veinhold_fortress'
RECIPE = REVIEW/'capture_recipe.json'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def recipe():
    value = json.loads(RECIPE.read_text())
    path = value['low_orbit']
    assert value['version'] == 1
    assert path['fps'] == 60 and path['duration_seconds'] == 5
    assert path['span_degrees'] == 180 and path['lens_mm'] == 38
    return value


def signature():
    return {'recipe': str(RECIPE.relative_to(ROOT)), 'recipe_sha256': sha(RECIPE),
            'capture_helper': str(Path(__file__).relative_to(ROOT)),
            'capture_helper_sha256': sha(__file__)}


def low_pose(index, *, start_degrees=None, radius_m=None):
    value = recipe()['low_orbit']
    count = round(value['fps'] * value['duration_seconds'])
    assert type(index) is int and 0 <= index <= count
    angle = math.radians(value['start_degrees'] if start_degrees is None else start_degrees)
    angle += math.radians(value['span_degrees']) * index / count
    x, y, z = value['center_xyz']
    radius=value['radius_m'] if radius_m is None else radius_m
    position = [x + radius*math.sin(angle),
                y + radius*math.cos(angle), z + value['height_offset_m']]
    return position, [x, y, z + value['target_offset_m']], value['lens_mm']


def validate_low_capture(report, name, camera):
    value = recipe()
    assert report.get('capture_recipe') == signature(), 'Missing/stale low-orbit capture recipe'
    assert report['candidate_id'] == value['candidate_id'] and report['source_freeze_sha256'] == value['source_freeze_sha256'], 'Capture recipe names different asset inputs'
    index = int(Path(name).name)
    position, target, lens = low_pose(index)
    assert max(abs(a-b) for a,b in zip(position,camera['position'])) < .001, 'Low-orbit camera deviates from safe path'
    assert camera['type'] == 'PERSP' and abs(camera['lens']-lens) < .001
    # Blender XYZ Euler rotation applied to local camera forward (0,0,-1).
    rx, ry, rz = camera['rotation_euler']
    sx, cx = math.sin(rx), math.cos(rx)
    sy, cy = math.sin(ry), math.cos(ry)
    sz, cz = math.sin(rz), math.cos(rz)
    forward = [-cz*sy*cx-sz*sx, -sz*sy*cx+cz*sx, -cy*cx]
    direction = [a-b for a,b in zip(target,position)]
    length = math.sqrt(sum(v*v for v in direction))
    assert sum(a*b/length for a,b in zip(forward,direction)) > .99999, 'Low-orbit camera points away from the compound'


def render():
    sys.path.insert(0, str(SOURCE))
    import fortress_scene
    value = recipe()
    assert fortress_scene.CFG['candidate_id'] == value['candidate_id']
    assert fortress_scene.CFG['motion']['low_orbit'] == value['low_orbit']['duration_seconds']
    original = fortress_scene.pose_motion

    def pose_motion(segment, index):
        original(segment, index)
        if segment == 'low_orbit':
            position, target, lens = low_pose(index)
            fortress_scene.aim(position, target, lens)

    fortress_scene.pose_motion = pose_motion
    args = sys.argv[sys.argv.index('--')+1:]
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode')
    parser.add_argument('--segment', default='all')
    parser.add_argument('--start', type=int, default=0)
    parser.add_argument('--stop', type=int)
    parser.add_argument('--output', type=Path, required=True)
    options = parser.parse_args(args)
    assert options.mode == 'render' and options.segment in ('all', 'low_orbit')
    runpy.run_path(str(SOURCE/'render_scene.py'), run_name='__main__')
    path = options.output/f'raw_render_{options.segment}_{options.start}_{options.stop}.json'
    report = json.loads(path.read_text())
    report['capture_recipe'] = signature()
    for name, camera in report['cameras'].items():
        if name.startswith('low_orbit/'):
            validate_low_capture(report, name, camera)
    temporary = path.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(report, indent=2)+'\n')
    temporary.replace(path)


if __name__ == '__main__':
    render()
