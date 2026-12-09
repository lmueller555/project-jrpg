"""Actual saved-mesh masks, projected metric landmarks and bent-section samples.

All shader/visibility overrides are temporary diagnostics. Source is never saved.
"""
from pathlib import Path
import sys,json,hashlib,argparse,math
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[6];sys.path.insert(0,str(HERE))
from scene_tools import CFG,cases,pose_case
from reference_surface import COAST,GEOMETRY
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.output.mkdir(parents=True,exist_ok=True)
source=HERE/'main_island.blend';before=hashlib.sha256(source.read_bytes()).hexdigest();s=bpy.context.scene;obj=s.objects['main_island_closed_terrain'];tree=BVHTree.FromObject(obj,bpy.context.evaluated_depsgraph_get());sections={}
for name,path in [('section_a',GEOMETRY['section_A']),('section_b',GEOMETRY['section_B'])]:
 distance=0.;points=[]
 for p0,p1 in zip(path[:-1],path[1:]):
  p0=np.asarray(p0);p1=np.asarray(p1);length=np.linalg.norm(p1-p0)
  for t in np.linspace(0,1,max(2,math.ceil(length/5)+1)):
   x,y=p0+(p1-p0)*t;hit=tree.ray_cast(Vector((float(x),float(y),1500)),Vector((0,0,-1)),1600)[0];points.append({'chainage':float(distance+t*length),'x':float(x),'y':float(y),'z':float(hit.z) if hit else 0.})
  distance+=length
 sections[name]={'plan_polyline':path,'samples':points,'horizontal_length_m':float(distance),'vertical_exaggeration':1}
report={'candidate_id':CFG['candidate_id'],'blend_sha256':before,'source_freeze_sha256':hashlib.sha256((HERE/'source_freeze.json').read_bytes()).hexdigest(),'sections':sections,'masks':{},'purpose':'Actual-mesh diagnostic silhouettes and raycast sections; never a replacement for production shading.'}
mat=bpy.data.materials.new('mask_override_diagnostic');mat.use_nodes=True;n=mat.node_tree.nodes;n.clear();em=n.new('ShaderNodeEmission');em.inputs['Color'].default_value=(1,1,1,1);output=n.new('ShaderNodeOutputMaterial');mat.node_tree.links.new(em.outputs[0],output.inputs[0]);s.view_layers[0].material_override=mat
s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA';s.cycles.samples=1;s.cycles.adaptive_min_samples=1;s.cycles.use_denoising=False;s.view_settings.exposure=0;s.render.use_persistent_data=False
for name,case in cases().items():
 if not (name.startswith('view_') and name.endswith('_neutral') or name.startswith('elevation_') or name=='plan_neutral'):continue
 pose_case(case);s.view_settings.exposure=0
 for col in bpy.data.collections:col.hide_render=col.name not in ['TERRAIN','GEOLOGY','CAMERAS']
 s.render.filepath=str(a.output/(name+'.png'));bpy.ops.render.render(write_still=True)
 coast=[]
 for x,y in COAST:
  q=world_to_camera_view(s,s.camera,Vector((float(x),float(y),35)));coast.append([float(q.x*480),float((1-q.y)*320)])
 anchors={}
 for label,point in [('NE620',[519.7056274847714,407.27922061357856,620]),('SW560',[180.29437251522862,152.72077938642144,560]),('Floor500',[350,280,500]),('SE113',[1330,-920,113])]:
  q=world_to_camera_view(s,s.camera,Vector(point));anchors[label]=[float(q.x*480),float((1-q.y)*320)]
 report['masks'][name]={'file':name+'.png','sha256':hashlib.sha256((a.output/(name+'.png')).read_bytes()).hexdigest(),'projected_coast_controls':coast,'projected_landmarks':anchors}
assert hashlib.sha256(source.read_bytes()).hexdigest()==before;report['source_unchanged']=True;(a.output/'capture.json').write_text(json.dumps(report,indent=2)+'\n')
