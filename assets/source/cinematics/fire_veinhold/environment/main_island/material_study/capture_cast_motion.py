"""Render a short cast calibration from the frozen saved scene, never re-save it."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import time
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[6]
parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
args.output.mkdir(parents=True,exist_ok=True)
cfg=json.loads((HERE/'scene_config.json').read_text())
settings=json.loads((HERE/'cast_motion_config.json').read_text())
source_bytes=(HERE/'source_freeze.json').read_bytes();source=json.loads(source_bytes)
for item in source['files']:
    assert hashlib.sha256((ROOT/item['path']).read_bytes()).hexdigest()==item['sha256'],item['path']
assert Path(bpy.data.filepath).resolve()==(HERE/'material_study.blend').resolve()
scene=bpy.context.scene
assert scene['candidate_id']==cfg['candidate_id']
assert bpy.app.build_hash.decode()==cfg['blender_build_hash']
inputs=[HERE/'capture_cast_motion.py',HERE/'cast_motion_config.json',HERE/'source_freeze.json',HERE/'material_study.blend']
frozen={'candidate_id':cfg['candidate_id'],'purpose':'Additional inspection camera coverage of unchanged frozen source; no modeling or source save.',
        'files':[{'path':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in inputs]}
freeze_path=HERE/'cast_source_freeze.json'
if freeze_path.exists():assert json.loads(freeze_path.read_text())==frozen,'Cast inspection inputs changed'
else:freeze_path.write_text(json.dumps(frozen,indent=2)+'\n')
report={'candidate_id':cfg['candidate_id'],'source_freeze_sha256':hashlib.sha256(source_bytes).hexdigest(),
        'cast_source_freeze_sha256':hashlib.sha256(freeze_path.read_bytes()).hexdigest(),
        'blend_sha256':hashlib.sha256((HERE/'material_study.blend').read_bytes()).hexdigest(),
        'rendered_files':{},'camera_samples':{},'frame_times_seconds':[]}
for name,hidden in [('STUDY_GEOMETRY',False),('MATERIAL_SAMPLES',True),('CAST_CALIBRATION',False),('LIGHTING_BAY',True),('REFERENCE_GUIDES',True)]:
    bpy.data.collections[name].hide_render=hidden
for ob in bpy.data.collections['STUDY_GEOMETRY'].objects:ob.hide_render=False
camera=scene.camera;sun=scene.objects['world_key'];world=scene.world.node_tree.nodes
for light in settings['segments']:
    night=light=='cast_moonlit';sun.data.energy=2.6 if night else 3.;sun.data.color=(.50,.68,1.) if night else (1.,.94,.85)
    direction=Vector((math.sin(math.radians(120))*math.cos(math.radians(15)),math.cos(math.radians(120))*math.cos(math.radians(15)),math.sin(math.radians(15)))) if night else Vector((-1,-1,2)).normalized()
    sun.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler();sun.data.angle=math.radians(.8 if night else 5.)
    world['Background'].inputs['Color'].default_value=(.13,.19,.32,1) if night else (.39,.45,.53,1)
    world['Background'].inputs['Strength'].default_value=.85 if night else .55
    world['camera_and_reflection_sky'].inputs['Color'].default_value=(.004,.009,.027,1) if night else (.39,.45,.53,1)
    world['camera_and_reflection_sky'].inputs['Strength'].default_value=1. if night else .55
    scene.view_settings.exposure=.75 if night else 0.;scene.objects['fixed_world_moon_disk'].hide_render=not night
    folder=args.output/light;folder.mkdir(exist_ok=True);records=[]
    count=round(settings['duration_seconds']*60)
    for index in range(count+1):
        phase=index/count
        camera.location=(4*math.cos(math.pi*phase),3,38)
        camera.rotation_euler=(Vector((0,12,36))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=40
        for actor in bpy.data.collections['CAST_CALIBRATION'].objects:
            delta=camera.location-actor.location;actor.rotation_euler[2]=math.atan2(delta.x,-delta.y)
        path=folder/f'{index:04}.png';scene.render.filepath=str(path)
        started=time.perf_counter();bpy.ops.render.render(write_still=True)
        report['frame_times_seconds'].append(time.perf_counter()-started)
        report['rendered_files'][str(path.relative_to(args.output))]=hashlib.sha256(path.read_bytes()).hexdigest()
        records.append({'index':index,'position':list(camera.location),'rotation_euler':list(camera.rotation_euler),'lens_mm':40})
    report['camera_samples'][light]=records
for item in frozen['files']:assert hashlib.sha256((ROOT/item['path']).read_bytes()).hexdigest()==item['sha256']
report['source_unchanged']=True
(args.output/'cast_motion_report.json').write_text(json.dumps(report,indent=2)+'\n')
