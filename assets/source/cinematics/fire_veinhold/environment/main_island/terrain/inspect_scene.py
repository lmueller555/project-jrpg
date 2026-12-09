"""Read-only saved-scene measurements; actual raycasts, not builder declarations."""
from pathlib import Path
import sys,json,math,hashlib,argparse
import numpy as np
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[6];sys.path.insert(0,str(HERE))
from reference_surface import height,COAST,contains,GEOMETRY
from scene_tools import CFG
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--negative',choices=['filled_crater','unsupported_landing']);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);source=HERE/'main_island.blend';before=hashlib.sha256(source.read_bytes()).hexdigest()
s=bpy.context.scene;obj=s.objects['main_island_closed_terrain'];assert s['candidate_id']==CFG['candidate_id'];assert bpy.app.build_hash.decode()==CFG['blender_build_hash'];assert s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1
if a.negative:
 for vertex in obj.data.vertices:
  if a.negative=='filled_crater' and np.hypot((vertex.co.x-350)/240,(vertex.co.y-280)/180)<.9:vertex.co.z=590
  if a.negative=='unsupported_landing' and vertex.co.x<-1500 and vertex.co.y>550:vertex.co.z-=20
 obj.data.update()
bpy.context.view_layer.update();tree=BVHTree.FromObject(obj,bpy.context.evaluated_depsgraph_get())
def ground(x,y):
 hit=tree.ray_cast(Vector((float(x),float(y),1500)),Vector((0,0,-1)),1600)[0];assert hit is not None,('unsupported terrain',x,y);return float(hit.z)
landmarks={}
for name,x,y,expected in [('high_rim',519.7056274847714,407.27922061357856,620),('low_rim',180.29437251522862,152.72077938642144,560),('floor',350,280,500),('outcrop',1330,-920,113)]:
 actual=ground(x,y);landmarks[name]=actual;assert abs(actual-expected)<.01,(name,actual,expected)
controls=json.loads((HERE.parent/'reference/shoreline_foreland/construction_controls.json').read_text());reservations={}
for name,pad in controls['landings'].items():
 pts=np.asarray(pad['corners_world_xy']);samples=[pts[0]+u*(pts[1]-pts[0])+v*(pts[3]-pts[0]) for u in np.linspace(0,1,11) for v in np.linspace(0,1,11)]
 zs=[ground(*p) for p in samples];assert max(abs(z-35) for z in zs)<.01,(name,min(zs),max(zs));reservations[name]={'samples':len(zs),'min_z':min(zs),'max_z':max(zs),'corners':pts.tolist(),'sides':np.linalg.norm(np.roll(pts,-1,axis=0)-pts,axis=1).tolist()}
zs=[ground(x,y) for x in np.linspace(-1200,-450,26) for y in np.linspace(-1050,-400,24)];assert max(abs(z-35) for z in zs)<.01;reservations['fortress']={'samples':len(zs),'min_z':min(zs),'max_z':max(zs),'reservoir_contained':True}
# Test the actual transformed dressing bounds, not just the scatter predicate.
# Project onto rectangle axes and world axes: conservative separating-axis test.
rectangles={name:np.asarray(pad['corners_world_xy']) for name,pad in controls['landings'].items()}
rectangles['fortress']=np.array([[-1200,-1050],[-450,-1050],[-450,-400],[-1200,-400]])
clearance_objects=0
for ob in list(bpy.data.collections['GEOLOGY'].objects)+list(bpy.data.collections['SCRUB'].objects):
 if ob.type!='MESH' or ob.hide_render:continue
 corners=np.asarray([tuple(ob.matrix_world@Vector(v)) for v in ob.bound_box])
 if corners[:,2].max()<=35.01:continue
 clearance_objects+=1
 for name,rect in rectangles.items():
  axes=[np.array([1.,0]),np.array([0.,1]),rect[1]-rect[0],rect[3]-rect[0]]
  overlaps=True
  for axis in axes:
   axis=axis/np.linalg.norm(axis);a0=corners[:,:2]@axis;b0=rect@axis
   if a0.max()<b0.min() or b0.max()<a0.min():overlaps=False;break
  assert not overlaps,('reservation obstructed above deck',name,ob.name)
for i,(x,y) in enumerate([(310,320),(325,330)]):
 hit=tree.ray_cast(Vector((x,y,1500)),Vector((0,0,-1)),1600);bottom=float(hit[0].z);assert 499.2<bottom<499.6,('fissure depth',i,bottom)
 assert obj.data.materials[obj.data.polygons[hit[2]].material_index].name=='vent_mouth',('fissure material',i)
reservations['clearance']={'actual_transformed_bounds_checked':clearance_objects,'obstructions':0,'above_deck_threshold_m':35.01}
# Diagnostic cast and prop must occupy distinct space before occlusion is judged.
occluder=s.objects['cast_foreground_occluder'];box=np.asarray([tuple(occluder.matrix_world@Vector(v)) for v in occluder.bound_box])
for actor in bpy.data.collections['CAST_DIAGNOSTIC'].objects:
 point=np.asarray(actor.location[:2]);assert not np.all(point>=box[:,:2].min(axis=0)) or not np.all(point<=box[:,:2].max(axis=0)),('cast anchor inside occluder',actor.name)
# The actual wall masses, including outline shells, cannot shrink the measured
# flat center. Deliberate floor talus/fissures are separate features.
wall_objects=[obj]+[ob for ob in bpy.data.collections['GEOLOGY'].objects if ob.type=='MESH' and ob.name.startswith(('accepted_crater_','macro_crater_bluff_'))]
wall_vertices=[];wall_faces=[]
for ob in wall_objects:
 offset=len(wall_vertices);wall_vertices.extend(ob.matrix_world@v.co for v in ob.data.vertices);wall_faces.extend(tuple(offset+i for i in face.vertices) for face in ob.data.polygons)
wall_tree=BVHTree.FromPolygons(wall_vertices,wall_faces);floor_samples=[]
for q in [0,.25,.45,.54]:
 for angle in np.linspace(0,2*np.pi,65)[:-1]:
  x=350+240*q*np.cos(angle);y=280+180*q*np.sin(angle);hit=wall_tree.ray_cast(Vector((float(x),float(y),1500)),Vector((0,0,-1)),1600)[0];assert hit is not None;floor_samples.append(float(hit.z))
assert max(floor_samples)<=500.01,('wall enters flat center',max(floor_samples))
reservations['flat_center']={'actual_core_and_wall_samples':len(floor_samples),'maximum_z':max(floor_samples),'wall_intrusions':0,'floor_talus_excluded':True}
intake=np.asarray(GEOMETRY['extraction_interface']);guard=CFG['intake_authoring_guard_m'];intake_z=ground(*intake)
for ob in list(bpy.data.collections['GEOLOGY'].objects)+list(bpy.data.collections['SCRUB'].objects):
 if ob.type!='MESH' or ob.hide_render:continue
 box=np.asarray([tuple(ob.matrix_world@Vector(v)) for v in ob.bound_box]);nearest=np.clip(intake,box[:,:2].min(axis=0),box[:,:2].max(axis=0));assert np.linalg.norm(intake-nearest)>guard,('intake interface obstructed',ob.name)
visible_hit=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((float(intake[0]),float(intake[1]),1500)),Vector((0,0,-1)),distance=1700)
assert visible_hit[0] and visible_hit[4]==obj and abs(visible_hit[1].z-intake_z)<.01,('intake visible surface',visible_hit[4].name,visible_hit[1].z,intake_z)
reservations['lower_flank_intake']={'xy':intake.tolist(),'actual_core_and_visible_z':intake_z,'authoring_guard_m':guard,'obstructions':0,'guard_is_not_a_machinery_footprint':True}


# Independent stratified interior control samples plus every principal contour
# bearing, including both construction-section routes.
points=[]
for x in np.linspace(-1750,1750,55):
 for y in np.linspace(-1350,1350,47):
  if contains([[x,y]])[0]:points.append([x,y])
for path in [GEOMETRY['section_A'],GEOMETRY['section_B']]:
 for p0,p1 in zip(path[:-1],path[1:]):
  for t in np.linspace(0,1,81):
   p0=np.asarray(p0);p1=np.asarray(p1);pnt=p0+(p1-p0)*t
   if contains([pnt])[0]:points.append(pnt.tolist())
residual=[abs(ground(x,y)-float(height(x,y))) for x,y in points];assert max(residual)<1.5,('surface approximation',max(residual))
# Every declared coastline point survives on the production mesh.
from mathutils.kdtree import KDTree
vertices=[v.co[:] for v in obj.data.vertices if v.co.z>25]
coast_tree=KDTree(len(vertices))
for i,v in enumerate(vertices):coast_tree.insert((v[0],v[1],0),i)
coast_tree.balance();errors=[float(coast_tree.find((pnt[0],pnt[1],0))[2]) for pnt in COAST]
assert max(errors)<1.,('coast trace',max(errors))
sea_vertices=[v.co[:] for v in obj.data.vertices if abs(v.co.z)<1e-5]
assert sea_vertices,'Missing actual sea-datum boundary'
sea_tree=KDTree(len(sea_vertices))
for i,v in enumerate(sea_vertices):sea_tree.insert(v,i)
sea_tree.balance();sea_errors=[float(sea_tree.find((float(p[0]),float(p[1]),0))[2]) for p in COAST]
assert max(sea_errors)<1.,('sea-datum coast trace',max(sea_errors))
bm=bmesh.new();bm.from_mesh(obj.data);nonmanifold=sum(not e.is_manifold for e in bm.edges);volume=bm.calc_volume(signed=True);bm.free();assert not nonmanifold and volume>0,(nonmanifold,volume)
for name in ['uv_layers','attributes']:assert getattr(obj.data,name)
for ob in bpy.data.collections['GEOLOGY'].objects:
 if ob.type=='MESH' and any(m.name in ['dry_basalt','wet_basalt'] for m in ob.data.materials):
  assert 'exposed_plane' in ob.data.attributes,('missing accepted basalt face attributes',ob.name)
  assert not any(a.name.startswith('exposed_plane.') for a in ob.data.attributes),('duplicate face attribute hides intended caps',ob.name)

for image in bpy.data.images:
 if image.type=='IMAGE':
  assert image.packed_file,image.name
  assert image.filepath.startswith('//') and Path(bpy.path.abspath(image.filepath)).is_file(),('nonportable texture link',image.name,image.filepath)
textures=sum(image.size[0]*image.size[1]*4 for image in bpy.data.images if image.type=='IMAGE');assert textures<=CFG['budgets']['decoded_texture_bytes']
tris=sum(len(p.vertices)-2 for ob in s.objects if ob.type=='MESH' and not ob.hide_render for p in ob.data.polygons);assert tris<=CFG['budgets']['evaluated_triangles'],tris
for material in bpy.data.materials:
 if not material.use_nodes:continue
 for node in material.node_tree.nodes:
  if node.bl_idname=='ShaderNodeTexImage':assert node.interpolation=='Closest'
  if node.bl_idname=='ShaderNodeEmission':assert material.name.startswith('cast_original'),material.name
moon=s.world.node_tree.nodes['fixed_world_moon_direction'];expected=[math.sin(math.radians(120))*math.cos(math.radians(15)),math.cos(math.radians(120))*math.cos(math.radians(15)),math.sin(math.radians(15))];assert np.allclose(moon.inputs[1].default_value[:],expected)
assert not any('moon_disk' in ob.name for ob in s.objects)
assert hashlib.sha256(source.read_bytes()).hexdigest()==before
report={'pass':True,'candidate_id':CFG['candidate_id'],'blend_sha256':before,'landmarks_m':landmarks,'reservations':reservations,'surface_samples':len(points),'maximum_height_residual_m':max(residual),'maximum_coast_trace_error_m':max(errors),'maximum_sea_datum_coast_error_m':max(sea_errors),'nonmanifold_edges':nonmanifold,'signed_volume_m3':volume,'visible_triangles':tris,'decoded_texture_bytes':textures,'all_images_packed':True,'world_moon_direction':expected,'source_unchanged':True}
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
