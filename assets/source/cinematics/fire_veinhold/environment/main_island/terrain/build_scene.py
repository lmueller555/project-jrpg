"""Build the complete metric terrain; no reference exporter or old study is run."""
from pathlib import Path
import sys,json,math,hashlib,random
import numpy as np
import bpy,bmesh
from mathutils import Vector
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[6];sys.path.insert(0,str(HERE))
from reference_surface import terrain_arrays,height,contains,protected,COAST,GEOMETRY
from scene_tools import CFG,cases,pose_case
assert bpy.app.build_hash.decode()==CFG['blender_build_hash']
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for col in list(bpy.data.collections):bpy.data.collections.remove(col)
scene=bpy.context.scene;scene['candidate_id']=CFG['candidate_id'];scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=CFG['samples'];scene.cycles.adaptive_min_samples=CFG['min_samples'];scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=CFG['adaptive_threshold'];scene.cycles.seed=CFG['seed'];scene.cycles.use_animated_seed=False;scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE';scene.cycles.max_bounces=2;scene.cycles.transparent_max_bounces=8
scene.render.threads_mode='FIXED';scene.render.threads=CFG['threads'];scene.render.resolution_x,scene.render.resolution_y=CFG['logical_size'];scene.render.resolution_percentage=100;scene.render.fps=60;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='8';scene.render.image_settings.compression=70;scene.render.use_persistent_data=False
scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.gamma=1
COL={}
for name in ['TERRAIN','GEOLOGY','SCRUB','SEA','LIGHTS','CAMERAS','RESERVATIONS','CAST_DIAGNOSTIC']:
 col=bpy.data.collections.new(name);scene.collection.children.link(col);COL[name]=col
print('Loading accepted packed materials',flush=True)
with bpy.data.libraries.load(str(ROOT/CFG['material_library']),link=False) as (source,target):
 target.materials=[n for n in source.materials if n in ['dry_basalt','wet_basalt','red_ash','crater_ash','leaf_middle','leaf_shadow','leaf_tip','dry_grass','dry_grass_tip','seawater','foam','foam_tip','edge_rim','thin_camera_silhouette']]
 target.objects=[n for n in source.objects if n in ['cast_Lucan','cast_Iselin','cast_Crown soldier']]
for obj in target.objects:
 COL['CAST_DIAGNOSTIC'].objects.link(obj);obj.location+=Vector((-1350,-800,0))
# Every loaded image is packed in the deliverable; the old source is read-only.
for image in bpy.data.images:
 if image.type=='IMAGE':
  if not image.packed_file:image.pack()
  image.filepath='//../material_study/textures/'+Path(image.filepath).name
# Preserve the real cast dependencies when unpacking or editing the source.
# Their packed pixels stay byte-for-byte unchanged.
import os
for actor in target.objects:
 for material in actor.data.materials:
  if not material.use_nodes:continue
  for node in material.node_tree.nodes:
   if node.bl_idname=='ShaderNodeTexImage':node.image.filepath='//'+os.path.relpath(ROOT/actor['source_path'],HERE)

mats={name:bpy.data.materials[name] for name in ['red_ash','dry_basalt','crater_ash','wet_basalt']}
# Preserve the accepted close material while grouping world-scale ash values.
mat=mats['red_ash'];nodes=mat.node_tree.nodes;links=mat.node_tree.links;bsdf=nodes.get('Principled BSDF');old=bsdf.inputs['Base Color'].links[0].from_socket
pos=nodes.new('ShaderNodeNewGeometry');noise=nodes.new('ShaderNodeTexNoise');noise.name='island_macro_mineral_groups';noise.inputs['Scale'].default_value=.003;noise.inputs['Detail'].default_value=1;links.new(pos.outputs['Position'],noise.inputs['Vector'])
ramp=nodes.new('ShaderNodeValToRGB');ramp.name='island_grouped_ash_values';ramp.color_ramp.interpolation='EASE';ramp.color_ramp.elements[0].position=.25;ramp.color_ramp.elements[0].color=(.82,.77,.69,1);ramp.color_ramp.elements[1].position=.73;ramp.color_ramp.elements[1].color=(1.16,1.10,.95,1);links.new(noise.outputs['Fac'],ramp.inputs[0])
mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.85;links.new(old,mix.inputs[1]);links.new(ramp.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],bsdf.inputs['Base Color'])

# World-scale warmth separates the foreland from rust cone flanks without
# enlarging the micro-texture or repainting any approved reference.
radial=nodes.new('ShaderNodeVectorMath');radial.operation='SUBTRACT';radial.inputs[1].default_value=(350,280,0);links.new(pos.outputs['Position'],radial.inputs[0])
length=nodes.new('ShaderNodeVectorMath');length.operation='LENGTH';links.new(radial.outputs[0],length.inputs[0]);fade=nodes.new('ShaderNodeMapRange');fade.clamp=True;fade.inputs['From Min'].default_value=650;fade.inputs['From Max'].default_value=1100;links.new(length.outputs['Value'],fade.inputs['Value'])
warm=nodes.new('ShaderNodeMixRGB');warm.blend_type='MULTIPLY';warm.inputs[2].default_value=(1.12,1.40,.95,1);links.new(fade.outputs[0],warm.inputs[0]);links.new(mix.outputs[0],warm.inputs[1]);links.new(warm.outputs[0],bsdf.inputs['Base Color'])
for basalt_name in ['dry_basalt','wet_basalt']:
    bn=bpy.data.materials[basalt_name].node_tree.nodes;bl=bpy.data.materials[basalt_name].node_tree.links;bs=bn.get('Principled BSDF');old_color=bs.inputs['Base Color'].links[0].from_socket
    obinfo=bn.new('ShaderNodeObjectInfo');var=bn.new('ShaderNodeMapRange');var.inputs['To Min'].default_value=.70;var.inputs['To Max'].default_value=1.22;bl.new(obinfo.outputs['Random'],var.inputs['Value']);m=bn.new('ShaderNodeMixRGB');m.blend_type='MULTIPLY';m.inputs[0].default_value=.65;bl.new(old_color,m.inputs[1]);bl.new(var.outputs[0],m.inputs[2]);bl.new(m.outputs[0],bs.inputs['Base Color'])

from island_surface_materials import apply_island_materials
apply_island_materials(HERE,CFG)
from far_water import apply_far_water
apply_far_water(HERE,CFG)
# Lighter muted tuff separates the broad35m foreland from the rust cone.
foreland=mats['red_ash'].copy();foreland.name='foreland_tuff';n=foreland.node_tree.nodes;l=foreland.node_tree.links;bs=n.get('Principled BSDF');old=bs.inputs['Base Color'].links[0].from_socket;warm=n.new('ShaderNodeMixRGB');blend=n.new('ShaderNodeAttribute');blend.attribute_name='foreland_mix';weight=n.new('ShaderNodeMath');weight.operation='MULTIPLY';weight.inputs[1].default_value=.55;l.new(blend.outputs['Fac'],weight.inputs[0]);l.new(weight.outputs[0],warm.inputs[0]);warm.blend_type='MULTIPLY';warm.inputs[2].default_value=(1.65,2.55,1.65,1);l.new(old,warm.inputs[1]);l.new(warm.outputs[0],bs.inputs['Base Color']);mats['foreland_tuff']=foreland
# A continuous mineral transition follows the knoll, avoiding a face-index comb.
n=foreland.node_tree.nodes;l=foreland.node_tree.links;bs=n.get('Principled BSDF');old=bs.inputs['Base Color'].links[0].from_socket
rockweight=n.new('ShaderNodeAttribute');rockweight.attribute_name='knoll_rock_mix';cone=n.new('ShaderNodeAttribute');cone.attribute_name='cone_rock_mix';combined=n.new('ShaderNodeMath');combined.operation='MAXIMUM';l.new(rockweight.outputs['Fac'],combined.inputs[0]);l.new(cone.outputs['Fac'],combined.inputs[1]);geo=n.new('ShaderNodeNewGeometry');uv=n.new('ShaderNodeVectorMath');uv.operation='SCALE';uv.inputs[3].default_value=1/160;l.new(geo.outputs['Position'],uv.inputs[0]);tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images['clustered_basalt_albedo'];tex.interpolation='Closest';tex.projection='BOX';tex.projection_blend=.15;l.new(uv.outputs[0],tex.inputs[0]);tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=(.60,.55,.48,1);l.new(tex.outputs[0],tint.inputs[1]);mix=n.new('ShaderNodeMixRGB');l.new(combined.outputs[0],mix.inputs[0]);l.new(old,mix.inputs[1]);l.new(tint.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],bs.inputs['Base Color'])
vent=mats['dry_basalt'].copy();vent.name='vent_mouth';n=vent.node_tree.nodes;l=vent.node_tree.links;bs=n.get('Principled BSDF');old=bs.inputs['Base Color'].links[0].from_socket;dark=n.new('ShaderNodeMixRGB');dark.blend_type='MULTIPLY';dark.inputs[0].default_value=1;dark.inputs[2].default_value=(.20,.20,.20,1);l.new(old,dark.inputs[1]);l.new(dark.outputs[0],bs.inputs['Base Color']);mats['vent_mouth']=vent
# Charcoal crater lining retains the material response while making the
# cavity/floor distinct from sunlit exterior basalt at overview distance.
for material,factor in [(mats['crater_ash'],.5)]:
 n=material.node_tree.nodes;l=material.node_tree.links;bs=n.get('Principled BSDF');old=bs.inputs['Base Color'].links[0].from_socket;gain=n.new('ShaderNodeMixRGB');gain.blend_type='MULTIPLY';gain.inputs[0].default_value=1;gain.inputs[2].default_value=(factor,factor,factor,1);l.new(old,gain.inputs[1]);l.new(gain.outputs[0],bs.inputs['Base Color'])
wall=mats['dry_basalt'].copy();wall.name='crater_wall_basalt';n=wall.node_tree.nodes;l=wall.node_tree.links;bs=n.get('Principled BSDF');old=bs.inputs['Base Color'].links[0].from_socket;gain=n.new('ShaderNodeMixRGB');gain.blend_type='MULTIPLY';gain.inputs[0].default_value=1;gain.name='crater_lining_gain';gain.inputs[2].default_value=(.3,.3,.3,1);l.new(old,gain.inputs[1]);l.new(gain.outputs[0],bs.inputs['Base Color']);mats['crater_wall_basalt']=wall
ledge=mats['dry_basalt'].copy();ledge.name='crater_ledge_basalt';n=ledge.node_tree.nodes;l=ledge.node_tree.links;bs=n.get('Principled BSDF');old=bs.inputs['Base Color'].links[0].from_socket;gain=n.new('ShaderNodeMixRGB');gain.blend_type='MULTIPLY';gain.inputs[0].default_value=1;gain.inputs[2].default_value=(.65,.65,.65,1);l.new(old,gain.inputs[1]);l.new(gain.outputs[0],bs.inputs['Base Color']);mats['crater_ledge_basalt']=ledge
knoll=mats['dry_basalt'].copy();knoll.name='knoll_bedrock'
for node in knoll.node_tree.nodes:
 if node.bl_idname=='ShaderNodeMapRange' and abs(node.inputs['To Min'].default_value-.70)<.0001 and abs(node.inputs['To Max'].default_value-1.22)<.0001:node.inputs['To Min'].default_value=.90;node.inputs['To Max'].default_value=1.05
mats['knoll_bedrock']=knoll
from presentation_finish import apply_finish,fix_glint_footprint
apply_finish();fix_glint_footprint()


def mesh_object(name,vertices,faces,materials,col='GEOLOGY',indices=None):
 data=bpy.data.meshes.new(name);data.from_pydata(vertices,[],faces);data.update();obj=bpy.data.objects.new(name,data);COL[col].objects.link(obj)
 for material in materials:data.materials.append(material)
 if indices is not None:data.polygons.foreach_set('material_index',indices)
 uv=data.uv_layers.new(name='metric_surface_uv');loop_v=np.empty(len(data.loops),dtype=np.int32);data.loops.foreach_get('vertex_index',loop_v);points=np.asarray(vertices,dtype=float)[loop_v]
 totals=np.empty(len(data.polygons),dtype=np.int32);data.polygons.foreach_get('loop_total',totals);normal=np.empty(len(data.polygons)*3);data.polygons.foreach_get('normal',normal);axis=np.repeat(np.abs(normal.reshape(-1,3)).argmax(axis=1),totals)
 coords=points[:,:2].copy();coords[axis==0]=points[axis==0][:,[1,2]];coords[axis==1]=points[axis==1][:,[0,2]]
 perface=np.asarray(indices if indices is not None else [0]*len(data.polygons));tiles=np.asarray([m.get('tile_metres',7.) for m in materials]);coords/=np.repeat(tiles[perface],totals)[:,None];uv.data.foreach_set('uv',coords.astype(np.float32).ravel())
 xyz=np.asarray(vertices,dtype=float);z=xyz[:,2]
 radial=np.hypot(xyz[:,0]-350,xyz[:,1]-280);angles=np.arctan2(xyz[:,1]-280,xyz[:,0]-350);foot=1000+90*np.sin(angles*3)+45*np.sin(angles*7)+20*np.sin(angles*19);blend=np.clip((radial-foot+110)/220,0,1);blend=blend*blend*(3-2*blend)
 knollq=np.hypot((xyz[:,0]-1330)/170,(xyz[:,1]+920)/220);knolla=np.arctan2((xyz[:,1]+920)/220,(xyz[:,0]-1330)/170);knoll=np.clip((1.38+.12*np.sin(knolla*5)+.08*np.sin(knolla*13)-knollq)/.55,0,1);knoll=knoll*knoll*(3-2*knoll);knoll=np.where(knollq>.3,knoll*.35,knoll)
 r0=1/np.sqrt((np.cos(angles)/240)**2+(np.sin(angles)/180)**2);cap=r0+(1000-r0)*(.23+.07*np.sin(angles*3)+.04*np.sin(angles*11)+.025*np.sin(angles*23));broken=24*np.sin(xyz[:,0]*.027+np.sin(xyz[:,1]*.016))+16*np.sin(xyz[:,1]*.039);conerock=np.clip((cap-radial+45+broken)/90,0,1)
 for a in [-2.95,-1.75,-.05,.85,1.5,2.7]:
  d=np.arctan2(np.sin(angles-a-.08*np.sin(radial*.012+a)),np.cos(angles-a-.08*np.sin(radial*.012+a)));conerock*=1-.92*np.exp(-(d/.10)**2)*np.clip((radial-r0-20)/60,0,1)
 for g in [-2.4,-.6,2.1]:
  distance=np.arctan2(np.sin(angles-g),np.cos(angles-g));width=.055+.015*np.sin(radial*.014+g)**2;root=np.exp(-(distance/width)**2)*np.clip((radial-330)/120,0,1)*np.clip((1000-radial)/240,0,1);conerock=np.maximum(conerock,root)
 for g in [-1.5,.2,1.1,2.85]:
  distance=np.arctan2(np.sin(angles-g),np.cos(angles-g));width=.045+.02*np.sin(radial*.018+g)**2;exposure=np.exp(-(distance/width)**2)*np.clip((radial-380)/110,0,1)*np.clip((1020-radial)/190,0,1)*(.60+.20*np.sin(radial*.022+g)**2);conerock=np.maximum(conerock,exposure)
 conerock=conerock*conerock*(3-2*conerock)
 for attribute_name,value in [('cone_rock_mix',conerock),('knoll_rock_mix',knoll),('foreland_mix',blend),('soil_depth',np.full(len(xyz),.12)),('edge_weight',np.where(np.abs(np.hypot((xyz[:,0]-350)/240,(xyz[:,1]-280)/180)-1)<.001,.95,.20) if col=='TERRAIN' else np.clip((z-z.min())/max(.001,float(z.max()-z.min())),0,1)),('wetness',np.clip((1.6-z)/.35,0,1))]:
  a=data.attributes.new(attribute_name,'FLOAT','POINT');a.data.foreach_set('value',value.astype(np.float32))
 if col=='GEOLOGY' and not name.startswith('accepted_'):
  exposed=data.attributes.new('exposed_plane','FLOAT','FACE');exposed.data.foreach_set('value',(normal.reshape(-1,3)[:,2]>.62).astype(np.float32))
 return obj

print('Constructing measured island mesh',flush=True)
verts,faces,indices,meta=terrain_arrays();terrain=mesh_object('main_island_closed_terrain',verts,faces,list(mats.values()),'TERRAIN',indices)
terrain['construction_metadata']=json.dumps(meta);terrain['geometry_source']='../reference/geometry.json and exact height-function AST'
# Cut actual shallow fissures into the closed floor. Cutters never ship.
for i,(x,y) in enumerate([(310,320),(325,330)]):
 for branch,(dx,dy,length,width,angle) in enumerate([(0,0,9,1.2,20 if i==0 else -12),(1.5,1.1,4,.65,65),(-1.8,-.8,3.7,.6,-35)]):
  bpy.ops.mesh.primitive_cube_add(size=1,location=(x+dx,y+dy,500.04));cut=bpy.context.object;cut.name='temporary_vent_cutter';cut.dimensions=(length,width,1.3);cut.rotation_euler[2]=math.radians(angle)
  for material in mats.values():cut.data.materials.append(material)
  for face in cut.data.polygons:face.material_index=5
  bpy.context.view_layer.objects.active=cut;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  bpy.context.view_layer.objects.active=terrain;mod=terrain.modifiers.new('shallow_floor_fissure_'+str(i)+'_'+str(branch),'BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
 terrain['vent_'+str(i)]=[x,y,500]
from accepted_geology import add_detail
add_detail(mesh_object,{**mats,'foam':bpy.data.materials['foam']})
print('Adding grounded geology and low scrub',flush=True)
rng=random.Random(CFG['geometry']['seed'])
def angular_prototype(name):
 bm=bmesh.new()
 for i in range(18):
  direction=Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-1,1))).normalized();sc=rng.uniform(.82,1.15)
  bm.verts.new((direction.x*sc,direction.y*sc,direction.z*sc*.70+.35))
 bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.verts.ensure_lookup_table();bm.verts.index_update()
 vertices=[tuple(v.co) for v in bm.verts];faces=[tuple(v.index for v in f.verts) for f in bm.faces];bm.free();return mesh_object(name,vertices,faces,[mats['dry_basalt']])
prototypes=[]
for i in range(8):
 ob=angular_prototype('rock_prototype_'+str(i));prototypes.append(ob);ob.hide_render=True;ob.hide_viewport=True
for i in range(1800):
 x=rng.uniform(-1750,1750);y=rng.uniform(-1350,1350)
 if not contains([[x,y]])[0] or protected(x,y):continue
 z=float(height(x,y));r=np.hypot(x-350,y-280);ell=np.hypot((x-350)/240,(y-280)/180)
 if ell<.58:scale=rng.uniform(.6,2.)
 elif .58<ell<1:continue
 else:scale=rng.uniform(.65,3.5)
 base=prototypes[i%len(prototypes)];ob=bpy.data.objects.new('angular_talus_'+str(i),base.data);COL['GEOLOGY'].objects.link(ob);ob.location=(x,y,z-.12*scale);ob.scale=(scale,scale*.8,min(1.35,scale*.4));ob.rotation_euler[2]=rng.uniform(0,2*math.pi)
# The dry floor has local angular talus as well as mineral marks in its albedo.
for i in range(160):
    angle=rng.uniform(0,2*math.pi);q=rng.uniform(.14,.53);x=350+240*q*math.cos(angle);y=280+180*q*math.sin(angle)
    if min(math.hypot(x-vx,y-vy) for vx,vy in [(310,320),(325,330)])<9:continue
    base=prototypes[i%8];ob=bpy.data.objects.new('floor_talus_'+str(i),base.data);COL['GEOLOGY'].objects.link(ob);size=rng.uniform(.35,2.2);ob.location=(x,y,500);ob.scale=(size,size*.8,min(1.4,size*.5));ob.rotation_euler[2]=angle
# Broken talus at wall feet and on interrupted benches; stones have physical
# volume and cast shadows. The center floor and metric rim anchors stay clear.
for i in range(115):
 angle=rng.uniform(0,2*math.pi);q=rng.uniform(.47,.56) if i<80 else rng.uniform(.68,.735)
 x=350+240*q*math.cos(angle);y=280+180*q*math.sin(angle)
 if min(math.hypot(x-vx,y-vy) for vx,vy in [(310,320),(325,330)])<12:continue
 base=prototypes[i%8];ob=bpy.data.objects.new('wall_foot_talus_'+str(i),base.data);COL['GEOLOGY'].objects.link(ob);size=rng.uniform(2.5,7.5)
 ob.location=(x,y,float(height(x,y))-.2);ob.scale=(size,size*rng.uniform(.65,1.1),rng.uniform(3.,8.));ob.rotation_euler=(rng.uniform(-.2,.2),rng.uniform(-.2,.2),angle)
# Small broken pieces interrupt the lip without raising the620m high point or
# moving the exact measured NE/SW rim landmarks. These are geological dressing.
for i in range(130):
 angle=i*2*math.pi/130;q=rng.uniform(.985,1.018);x=350+240*q*math.cos(angle);y=280+180*q*math.sin(angle)
 if min(math.hypot(x-vx,y-vy) for vx,vy in [(519.7056274847714,407.27922061357856),(180.29437251522862,152.72077938642144)])<22:continue
 z=float(height(x,y));size=rng.uniform(1.2,3.8);vertical=min(rng.uniform(.7,1.7),max(.2,619.5-z))
 base=prototypes[i%8];ob=bpy.data.objects.new('fractured_rim_lip_'+str(i),base.data);COL['GEOLOGY'].objects.link(ob);ob.location=(x,y,z-.25);ob.scale=(size,size*.8,vertical);ob.rotation_euler=(.1,-.12,angle)
# Unequal angular rockfall at the cliff toe remains landward of the coastline.
for i in range(0,len(COAST)-3,7):
 if i%3==0:continue
 p=(COAST[i]+COAST[i+2])/2;inward=np.array([350,280])-p;inward/=np.linalg.norm(inward);angle=math.atan2(inward[1],inward[0]);base=prototypes[i%8]
 ob=bpy.data.objects.new('coastal_toe_talus_'+str(i),base.data);COL['GEOLOGY'].objects.link(ob);xy=p+inward*2.4;ob.location=(*xy,.2);ob.scale=(1.6,rng.uniform(2,4.5),rng.uniform(1.3,4.5));ob.rotation_euler[2]=angle
# Low broken capstones disrupt the straight backing lip. They stay within the
#12m coastal buffer and below the construction pads, which start farther inland.
for i in range(0,len(COAST)-3,4):
 if rng.random()<.32:continue
 p=(COAST[i]+COAST[i+2])/2;inward=np.array([350,280])-p;inward/=np.linalg.norm(inward);base=prototypes[i%8];xy=p+inward*2.3
 ob=bpy.data.objects.new('coastal_lip_stone_'+str(i),base.data);COL['GEOLOGY'].objects.link(ob);ob.location=(*xy,float(height(*xy))-.3);ob.scale=(1.1,rng.uniform(2,5),rng.uniform(1.5,4.5));ob.rotation_euler=(.08,-.1,math.atan2(inward[1],inward[0]))
# Ground-conforming basalt ribs flank the three measured erosion gullies.
# They supply actual relief instead of relying on long painted dark stripes.
for g,angle in enumerate([-2.4,-.6,2.1]):
 for bank in [-1,1]:
  for section,radius in enumerate([470,650,820]):
   a=angle+bank*rng.uniform(.075,.115);radius+=rng.uniform(-65,65);cx=350+radius*math.cos(a);cy=280+radius*math.sin(a);vs=[];n=9;foot=[]
   for j in range(n):
    t=j*2*math.pi/n;along=rng.uniform(28,52)*math.cos(t);across=rng.uniform(10,23)*math.sin(t);x=cx+along*math.cos(a)-across*math.sin(a);y=cy+along*math.sin(a)+across*math.cos(a);foot.append((x,y))
   for level in [0,1,2]:
    for x,y in foot:
     scale=[1.,.93,.60][level];x=cx+(x-cx)*scale;y=cy+(y-cy)*scale;vs.append((x,y,float(height(x,y))+([-3,rng.uniform(3,7),rng.uniform(7,15)][level])))
   fs=[tuple(range(n-1,-1,-1)),tuple(range(2*n,3*n))]+[(level*n+j,level*n+(j+1)%n,(level+1)*n+(j+1)%n,(level+1)*n+j) for level in range(2) for j in range(n)]
   mesh_object('flank_basalt_rib_'+str(g)+'_'+str(bank)+'_'+str(section),vs,fs,[mats['dry_basalt']])
# Broad low crown groups break selected wild-coast crest spans. All construction
# interfaces remain protected; these sit over the measured terrace backing.
for i in range(0,len(COAST)-3,14):
 if rng.random()<.2:continue
 p=(COAST[i]+COAST[i+2])/2;inward=np.array([350,280])-p;inward/=np.linalg.norm(inward);xy=p+inward*4
 if protected(*xy,margin=22):continue
 base=prototypes[i%8];ob=bpy.data.objects.new('coastal_crown_group_'+str(i),base.data);COL['GEOLOGY'].objects.link(ob);ob.location=(*xy,float(height(*xy))-.6);ob.scale=(rng.uniform(1.5,3.1),rng.uniform(8,16),rng.uniform(2,5));ob.rotation_euler=(.10,-.08,math.atan2(inward[1],inward[0]))
# Ground-conforming fractured exposures break the otherwise smooth upper
# cone. The opening and named rim extrema remain clear; every crest stays below
# its local rim ceiling. Fine relief complements the measured base surface.
for i in range(24):
 a=i*2*math.pi/24+rng.uniform(-.12,.12);radius=rng.uniform(310,550);cx=350+radius*math.cos(a);cy=280+radius*math.sin(a);n=8;foot=[]
 for j in range(n):
  t=j*2*math.pi/n;along=rng.uniform(30,65)*math.cos(t);across=rng.uniform(18,40)*math.sin(t);x=cx+along*math.cos(a)-across*math.sin(a);y=cy+along*math.sin(a)+across*math.cos(a);ell=math.hypot((x-350)/240,(y-280)/180)
  if ell<1.13:x=350+(x-350)*1.13/ell;y=280+(y-280)*1.13/ell
  foot.append((x,y))
 vs=[]
 for level in [0,1,2]:
  for x,y in foot:
   factor=[1,.94,.64][level];x=cx+(x-cx)*factor;y=cy+(y-cy)*factor;angle=math.atan2((y-280)/180,(x-350)/240);ceiling=585+30*math.cos(angle-math.pi/4);z=float(height(x,y))+[-3,rng.uniform(5,11),rng.uniform(12,26)][level];vs.append((x,y,min(z,ceiling)))
 fs=[tuple(range(n-1,-1,-1)),tuple(range(2*n,3*n))]+[(level*n+j,level*n+(j+1)%n,(level+1)*n+(j+1)%n,(level+1)*n+j) for level in range(2) for j in range(n)]
 mesh_object('upper_cone_exposure_'+str(i),vs,fs,[mats['dry_basalt']])
# Original real leaf-surface prototypes, instanced in unequal crown clusters.
leafm=[bpy.data.materials[n] for n in ['leaf_shadow','leaf_middle','leaf_tip']]
leafverts=[];leaffaces=[];leafindices=[]
for j in range(18):
 angle=j*2.39996;rr=.25+.5*(j%5)/5;cx=rr*math.cos(angle);cy=rr*math.sin(angle);zz=.18+.52*(1-rr);a=len(leafverts);w=.27 if j%4 else .38
 leafverts.extend([(cx-w,cy,zz),(cx,cy-w*.65,zz+.08),(cx+w,cy,zz),(cx,cy+w*.65,zz-.03)]);leaffaces.extend([(a,a+1,a+2),(a,a+2,a+3)]);leafindices.extend([2 if j%5==0 else j%2]*2)
proto=mesh_object('scrub_leaf_prototype',leafverts,leaffaces,leafm,'SCRUB',leafindices);proto.hide_render=True;proto.hide_viewport=True
for region in range(150):
 gx=rng.uniform(-1700,1700);gy=rng.uniform(-1300,1300)
 for j in range(rng.randint(65,95)):
  x=gx+rng.gauss(0,11);y=gy+rng.gauss(0,8)
  if not contains([[x,y]])[0] or protected(x,y) or np.hypot(x-350,y-280)<600:continue
  ob=bpy.data.objects.new('scrub_cluster_'+str(region)+'_'+str(j),proto.data);COL['SCRUB'].objects.link(ob);ob.location=(x,y,float(height(x,y)));sc=rng.uniform(.65,1.5);ob.scale=(sc*4.8,sc*4.8,sc*2.0);ob.rotation_euler[2]=rng.uniform(0,2*math.pi)
# A few wind-shaped crowns along wild shore spans break the bare cap line;
# the graded bridge interfaces and all reservations stay clear.
for i in range(0,len(COAST)-3,80):
 p=(COAST[i]+COAST[i+2])/2;inward=np.array([350,280])-p;inward/=np.linalg.norm(inward);tangent=np.array([-inward[1],inward[0]])
 for j in range(12):
  xy=p+inward*rng.uniform(5,12)+tangent*rng.uniform(-9,9)
  if protected(*xy,margin=8) or not contains([xy])[0]:continue
  ob=bpy.data.objects.new('coastal_scrub_'+str(i)+'_'+str(j),proto.data);COL['SCRUB'].objects.link(ob);ob.location=(*xy,float(height(*xy)));sc=rng.uniform(.8,1.3);ob.scale=(sc*4.8,sc*4.8,sc*2.0);ob.rotation_euler[2]=rng.uniform(0,2*math.pi)
# A foreground physical outcrop tests source sprite occlusion outside reservations.
occluder=bpy.data.objects.new('cast_foreground_occluder',prototypes[3].data);COL['GEOLOGY'].objects.link(occluder);occluder.location=(-1350,-791.2,35);occluder.scale=(1.1,.85,1.2)
from midscale_detail import add_midscale_detail
add_midscale_detail(mesh_object,mats)
# Keep the pinned lower-flank attachment point visible at its measured surface.
# This8m authoring guard is a technical seam clearance, not a machinery footprint.
bpy.context.view_layer.update();intake=np.asarray(GEOMETRY['extraction_interface']);removed=[]
for ob in list(COL['GEOLOGY'].objects)+list(COL['SCRUB'].objects):
 if ob.type!='MESH' or ob.hide_render:continue
 box=np.asarray([tuple(ob.matrix_world@Vector(v)) for v in ob.bound_box]);nearest=np.clip(intake,box[:,:2].min(axis=0),box[:,:2].max(axis=0))
 if np.linalg.norm(intake-nearest)<=CFG['intake_authoring_guard_m']:
  removed.append(ob.name);bpy.data.objects.remove(ob,do_unlink=True)
scene['intake_authoring_guard_m']=CFG['intake_authoring_guard_m'];scene['intake_removed_objects']=json.dumps(removed)
# Constrain every visible rock family, including generic loose talus. Work in
# world space and copy shared prototypes only when an instance needs clipping.
bpy.context.view_layer.update()
rocks=[o for o in COL['GEOLOGY'].objects if o.type=='MESH' and not o.hide_render and not any(m.name=='foam' for m in o.data.materials)]
world_vertices=[[o.matrix_world@v.co for v in o.data.vertices] for o in rocks]
points=np.asarray([tuple(v)[:2] for group in world_vertices for v in group]);outside=~contains(points)
coast_edges=np.roll(COAST,-1,axis=0)-COAST;coast_edge_lengths=(coast_edges*coast_edges).sum(axis=1);offset=0
for ob,group in zip(rocks,world_vertices):
 local_outside=np.flatnonzero(outside[offset:offset+len(group)]);offset+=len(group)
 if not len(local_outside):continue
 ob.data=ob.data.copy();inverse=ob.matrix_world.inverted()
 for index in local_outside:
  v=group[index];point=np.array([v.x,v.y]);f=np.clip(((point-COAST)*coast_edges).sum(axis=1)/coast_edge_lengths,0,1);nearest=COAST+coast_edges*f[:,None];distances=((nearest-point)**2).sum(axis=1);j=int(np.argmin(distances));distance=math.sqrt(distances[j])
  if distance>.75:
   point=nearest[j]+(point-nearest[j])*(.75/distance);ob.data.vertices[int(index)].co=inverse@Vector((float(point[0]),float(point[1]),v.z))
 ob.data.update()
mesh_object('sea_at_zero',[(-50000,-50000,0),(50000,-50000,0),(50000,50000,0),(-50000,50000,0)],[(0,1,2,3)],[bpy.data.materials['seawater']],'SEA')
# Wire reservations are inspection objects, hidden in ordinary scenery views.
guide=bpy.data.materials.new('diagnostic_reservation_gold');guide.diffuse_color=(.72,.43,.06,1)
def line(name,points):
 curve=bpy.data.curves.new(name,'CURVE');curve.dimensions='3D';curve.bevel_depth=.30;curve.bevel_resolution=0;s=curve.splines.new('POLY');s.points.add(len(points)-1)
 for v,p in zip(s.points,points):v.co=(*p,1)
 ob=bpy.data.objects.new(name,curve);COL['RESERVATIONS'].objects.link(ob);curve.materials.append(guide)
controls=json.loads((HERE.parent/'reference/shoreline_foreland/construction_controls.json').read_text())
for name,pad in controls['landings'].items():
 corners=pad['corners_world_xy'];line(name+'_pad_boundary',[(x,y,35.25) for x,y in corners+[corners[0]]])
line('fortress_boundary',[(-1200,-1050,35.25),(-450,-1050,35.25),(-450,-400,35.25),(-1200,-400,35.25),(-1200,-1050,35.25)])
line('reservoir_boundary',[(-600+110*math.cos(t),-700+110*math.sin(t),35.25) for t in np.linspace(0,2*math.pi,97)])
from mineral_finish import assign_edge_fields
assign_edge_fields()

# One sky-angle moon. It cannot translate or resize with the camera position.
world=bpy.data.worlds.new('island_world');world.use_nodes=True;scene.world=world;n=world.node_tree.nodes;n.clear();l=world.node_tree.links
ambient=n.new('ShaderNodeBackground');ambient.name='ambient_fill';sky=n.new('ShaderNodeBackground');sky.name='visible_sky';moonbg=n.new('ShaderNodeBackground');moonbg.inputs['Color'].default_value=(.78,.84,1,1);moonbg.inputs['Strength'].default_value=2
coord=n.new('ShaderNodeTexCoord');dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.name='fixed_world_moon_direction';dot.inputs[1].default_value=(math.sin(math.radians(120))*math.cos(math.radians(15)),math.cos(math.radians(120))*math.cos(math.radians(15)),math.sin(math.radians(15)));normal_flip=n.new('ShaderNodeVectorMath');normal_flip.operation='SCALE';normal_flip.inputs[3].default_value=-1;l.new(coord.outputs['Normal'],normal_flip.inputs[0]);l.new(normal_flip.outputs[0],dot.inputs[0])
mask=n.new('ShaderNodeMath');mask.operation='GREATER_THAN';mask.inputs[1].default_value=math.cos(math.radians(.4));l.new(dot.outputs['Value'],mask.inputs[0]);visible=n.new('ShaderNodeValue');visible.name='moon_visible';weight=n.new('ShaderNodeMath');weight.operation='MULTIPLY';l.new(mask.outputs[0],weight.inputs[0]);l.new(visible.outputs[0],weight.inputs[1]);sky_mix=n.new('ShaderNodeMixShader');l.new(weight.outputs[0],sky_mix.inputs[0]);l.new(sky.outputs[0],sky_mix.inputs[1]);l.new(moonbg.outputs[0],sky_mix.inputs[2])
path=n.new('ShaderNodeLightPath');camera_gloss=n.new('ShaderNodeMath');camera_gloss.operation='MAXIMUM';l.new(path.outputs['Is Camera Ray'],camera_gloss.inputs[0]);l.new(path.outputs['Is Glossy Ray'],camera_gloss.inputs[1]);output_mix=n.new('ShaderNodeMixShader');l.new(camera_gloss.outputs[0],output_mix.inputs[0]);l.new(ambient.outputs[0],output_mix.inputs[1]);l.new(sky_mix.outputs[0],output_mix.inputs[2]);out=n.new('ShaderNodeOutputWorld');l.new(output_mix.outputs[0],out.inputs[0])
sundata=bpy.data.lights.new('world_key','SUN');sun=bpy.data.objects.new('world_key',sundata);COL['LIGHTS'].objects.link(sun)
camera=bpy.data.objects.new('island_camera',bpy.data.cameras.new('island_camera'));COL['CAMERAS'].objects.link(camera);scene.camera=camera
pose_case(cases()['view_01_wnw_moonlit'])
for image in bpy.data.images:
 if image.type=='IMAGE':assert image.packed_file
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'main_island.blend'),compress=True)
(HERE/'inspection_views.json').write_text(json.dumps(cases(),indent=2)+'\n')
contract=json.loads((HERE/'reference_contract.json').read_text());paths=list(HERE.glob('*.py'))+[HERE/p for p in ['scene_config.json','reference_contract.json','inspection_views.json','main_island.blend']]+[HERE/CFG['surface_texture'][key] for key in ['source','path']]+[HERE/'texture_generation.json']+[HERE/CFG['far_glint_mask'][k] for k in ['path','provenance']]+[HERE/CFG['mineral_chips'][k] for k in ['path','provenance']]+[ROOT/r['path'] for r in contract['references']]
freeze={'candidate_id':CFG['candidate_id'],'files':[{'path':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(set(paths))]};(HERE/'source_freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
print('BUILT',len(terrain.data.vertices),'terrain vertices;',len(terrain.data.polygons),'faces',flush=True)
