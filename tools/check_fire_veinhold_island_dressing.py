"""Audit actual saved rock trace and closed geological volumes locally."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,tempfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.fire_veinhold_island_assets import SOURCE,REVIEW,sha,source_check,config
SCRIPT=r"""
import sys,json,hashlib
from pathlib import Path
import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
source=Path(sys.argv[sys.argv.index('--')+1]);output=Path(sys.argv[sys.argv.index('--')+2]);toolsha=sys.argv[sys.argv.index('--')+3];sys.path.insert(0,str(source))
from reference_surface import COAST,contains
cfg=json.loads((source/'scene_config.json').read_text());blend=source/'main_island.blend'
negative=sys.argv[sys.argv.index('--')+4] if len(sys.argv)>sys.argv.index('--')+4 else None
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
before=sha(blend);assert bpy.context.scene['candidate_id']==cfg['candidate_id']
prefixes=('accepted_coast_','coastal_toe_talus_','coastal_lip_stone_','coastal_crown_group_')
coast=[o for o in bpy.data.collections['GEOLOGY'].objects if o.type=='MESH' and o.name.startswith(prefixes) and not o.hide_render]
terrain=bpy.data.objects['main_island_closed_terrain']
if negative=='moved_sea_boundary':
 for v in terrain.data.vertices:
  if abs(v.co.z)<1e-5:v.co.x+=10
 terrain.data.update()
if negative=='sea_boundary_spike':
 bm=bmesh.new();bm.from_mesh(terrain.data)
 edge=next(e for e in bm.edges if all(abs(v.co.z)<1e-5 for v in e.verts))
 _,vertex=bmesh.utils.edge_split(edge,edge.verts[0],.5)
 direction=Vector((vertex.co.x-350,vertex.co.y-280,0)).normalized();vertex.co+=direction*50
 bm.to_mesh(terrain.data);bm.free();terrain.data.update()
if negative=='secondary_coastal_rock_outside':
 next(o for o in coast if o.name.startswith('coastal_toe_talus_')).location.x+=10000
 bpy.context.view_layer.update()
if negative=='generic_rock_outside':
 next(o for o in bpy.data.collections['GEOLOGY'].objects if o.name.startswith('angular_talus_')).location.x+=10000
 bpy.context.view_layer.update()
sea_vertices=[terrain.matrix_world@v.co for v in terrain.data.vertices if abs((terrain.matrix_world@v.co).z)<1e-5]
assert sea_vertices,'Missing actual sea-datum terrain boundary'
tree=KDTree(len(sea_vertices))
for i,v in enumerate(sea_vertices):tree.insert(v,i)
tree.balance();sea_error=max(float(tree.find((float(p[0]),float(p[1]),0))[2]) for p in COAST)
assert sea_error<=1.,('Actual sea-datum coastline moved',sea_error)
sea_indices={v.index for v in terrain.data.vertices if abs((terrain.matrix_world@v.co).z)<1e-5}
sea_probes=[np.array(v[:2]) for v in sea_vertices]
for edge in terrain.data.edges:
 if all(index in sea_indices for index in edge.vertices):
  a,b=[terrain.matrix_world@terrain.data.vertices[index].co for index in edge.vertices];sea_probes.append(np.array(((a.x+b.x)*.5,(a.y+b.y)*.5)))
segments=np.roll(COAST,-1,axis=0)-COAST;lengths=(segments*segments).sum(axis=1);sea_reverse=0.
for point in sea_probes:
 f=np.clip(((point-COAST)*segments).sum(axis=1)/lengths,0,1);near=COAST+segments*f[:,None];sea_reverse=max(sea_reverse,float(np.sqrt(((near-point)**2).sum(axis=1).min())))
assert sea_reverse<=1.,('Actual sea-datum boundary leaves approved trace',sea_reverse)
coast_materials=sorted({m.name for o in coast for m in o.data.materials});assert set(coast_materials)<={'dry_basalt','wet_basalt','thin_camera_silhouette'},('Unexpected coast material',coast_materials)
rocks=[o for o in bpy.data.collections['GEOLOGY'].objects if o.type=='MESH' and not o.hide_render and not any(m.name=='foam' for m in o.data.materials)]
points=np.asarray([tuple(o.matrix_world@v.co)[:2] for o in rocks for v in o.data.vertices]);outside=points[~contains(points)];edge=np.roll(COAST,-1,axis=0)-COAST;den=(edge*edge).sum(axis=1);maximum=0.
for point in outside:
 f=np.clip(((point-COAST)*edge).sum(axis=1)/den,0,1);near=COAST+edge*f[:,None];maximum=max(maximum,float(np.sqrt(((near-point)**2).sum(axis=1).min())))
assert maximum<=1.,('Rock dressing exceeds measured coast trace tolerance',maximum)
counts={'crater_wall_pieces':0,'knoll_bedrock_cells':0,'midscale_masses':0}
for o in bpy.data.collections['GEOLOGY'].objects:
 if o.type!='MESH' or o.get('outline_shell'):continue
 if o.name.startswith('macro_crater_bluff_column_'):key='crater_wall_pieces'
 elif o.name.startswith('macro_knoll_bedrock_cell_'):key='knoll_bedrock_cells'
 elif o.name.startswith('midscale_'):key='midscale_masses'
 else:continue
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),('Open geological mass',o.name);assert bm.calc_volume(signed=True)>0,('Nonpositive volume',o.name);bm.free();counts[key]+=1
assert all(counts.values()),counts;assert sha(blend)==before
r={'pass':True,'candidate_id':cfg['candidate_id'],'blend_sha256':before,'source_freeze_sha256':sha(source/'source_freeze.json'),'audit_tool_sha256':toolsha,'source_unchanged':True,'coastal_families':{prefix:sum(o.name.startswith(prefix) for o in coast) for prefix in prefixes},'sea_datum_boundary_vertices':len(sea_vertices),'sea_datum_vertex_and_edge_midpoint_samples':len(sea_probes),'maximum_sea_datum_coast_error_m':sea_error,'maximum_sea_datum_reverse_error_m':sea_reverse,'coast_materials':coast_materials,'rock_meshes_including_outlines':len(rocks),'coast_vertices_checked':len(points),'outside_vertices':len(outside),'maximum_rock_trace_outside_m':maximum,'declared_trace_tolerance_m':1.,'closed_positive_volume_counts':counts,'limits':'Seafoam excluded: it is ocean surface detail, not land rock. Sea-datum trace is checked in both directions, including actual edge midpoints; all visible rock meshes are inspected regardless of naming family.'}
output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
"""
def check(blender,output):
 source_check()
 with tempfile.TemporaryDirectory(prefix='jrpg-island-dressing-') as temp:
  script=Path(temp)/'inspect.py';script.write_text(SCRIPT)
  command=[blender,'-b','-t','5','--python-exit-code','1',str(SOURCE/'main_island.blend'),'--python',str(script),'--',str(SOURCE),str(output),sha(Path(__file__))]
  subprocess.run(command,cwd=ROOT,check=True)
  controls=[];before=sha(SOURCE/'main_island.blend')
  for defect,message in [('moved_sea_boundary','Actual sea-datum coastline moved'),('sea_boundary_spike','Actual sea-datum boundary leaves approved trace'),('secondary_coastal_rock_outside','Rock dressing exceeds measured coast trace tolerance'),('generic_rock_outside','Rock dressing exceeds measured coast trace tolerance')]:
   result=subprocess.run(command+[defect],cwd=ROOT,capture_output=True,text=True);log=output.parent/('dressing_negative_'+defect+'.txt');log.write_text(result.stdout+result.stderr)
   assert result.returncode!=0 and message in result.stdout+result.stderr,(defect,result.stdout,result.stderr)
   assert sha(SOURCE/'main_island.blend')==before
   controls.append({'defect':defect,'rejected':True,'source_unchanged':True,'log':log.name,'log_sha256':sha(log)})
 r=json.loads(output.read_text());assert r['pass'] and r['candidate_id']==config()['candidate_id'];r['negative_controls']=controls;output.write_text(json.dumps(r,indent=2)+'\n');return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--blender',required=True);p.add_argument('--output',type=Path,default=REVIEW/'dressing_inspection.json');a=p.parse_args();check(a.blender,a.output)
