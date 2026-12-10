"""Read-only Blender clearance/visibility audit of every low-orbit sample."""
from pathlib import Path
import argparse, json, sys
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import fire_veinhold_fortress_capture as capture
sys.path.insert(0, str(capture.SOURCE))
from asset_contract import check_source

parser = argparse.ArgumentParser()
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
source_sha = check_source()
scene = bpy.context.scene
value = capture.recipe()
blend = capture.SOURCE/'fortress_assembly.blend'
before = capture.sha(blend)
assert Path(bpy.data.filepath).resolve() == blend.resolve()
assert scene['candidate_id'] == value['candidate_id']
assert source_sha == value['source_freeze_sha256']
land = scene.objects['main_island_closed_terrain']
assert land.matrix_world == Matrix.Identity(4)
depsgraph = bpy.context.evaluated_depsgraph_get()
tree = BVHTree.FromObject(land, depsgraph)


def inspect(index, old=False):
    position, target, lens = capture.low_pose(index, start_degrees=225 if old else None, radius_m=1000 if old else None)
    eye = Vector(position)
    hit = tree.ray_cast(Vector((eye.x, eye.y, 3000)), Vector((0,0,-1)), 6000)[0]
    height = float(hit.z) if hit else 0.
    clearance = eye.z-height
    assert clearance > 5, ('camera terrain clearance', index, position, height, clearance)
    frame_margin=None
    if not old:
        sys.path.insert(0,str(capture.SOURCE))
        from fortress_scene import aim
        aim(position,target,lens)
        bpy.context.view_layer.update()
        points=[world_to_camera_view(scene,scene.camera,ob.matrix_world@Vector(q)) for ob in scene.objects if ob.get('component') in ['KEEP','B1','B2','C','D','WALLS','RESERVOIR'] and ob.type=='MESH' for q in ob.bound_box]
        assert points and all(q.z>0 for q in points),'Compound behind inspection camera'
        frame_margin=min(min(q.x,q.y,1-q.x,1-q.y) for q in points)
        assert frame_margin>.025,('compound cropped by inspection camera',index,frame_margin)
    rays = []
    for name, target in [('keep',(-855,-540,80)), ('reservoir',(-600,-700,46))]:
        direction = Vector(target)-eye
        found, point, normal, face, ob, matrix = scene.ray_cast(depsgraph, eye, direction.normalized(), distance=direction.length-.25)
        assert not found or ob.get('component'), ('camera view terrain-occluded', index, name, ob.name, list(point))
        rays.append({'target':name,'first_hit':ob.name if found else None})
    return {'index':index,'position':position,'terrain_z':height,'clearance_m':clearance,'frame_margin':float(frame_margin) if frame_margin is not None else None,'rays':rays}


samples = [inspect(i) for i in range(301)]
rejected = None
for index in range(301):
    try:
        inspect(index, True)
    except AssertionError as error:
        assert 'camera terrain clearance' in str(error) or 'camera view terrain-occluded' in str(error)
        rejected = {'index':index,'diagnostic':str(error)}
        break
assert rejected, 'Old unsafe arc negative control unexpectedly passed'
assert capture.sha(blend) == before
report = {'pass':True,'candidate_id':value['candidate_id'],'source_freeze_sha256':source_sha,
          'blend_sha256':before,'capture_recipe':capture.signature(),
          'audit_script_sha256':capture.sha(__file__),'samples':samples,
          'sample_count':len(samples),'minimum_clearance_m':min(s['clearance_m'] for s in samples),
          'minimum_frame_margin':min(s['frame_margin'] for s in samples),
          'old_arc_negative_control':rejected,'source_unchanged':True}
args.output.parent.mkdir(parents=True,exist_ok=True)
args.output.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ['pass','sample_count','minimum_clearance_m','minimum_frame_margin','old_arc_negative_control']},indent=2))
