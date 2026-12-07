"""Blender-only scene authoring. Run via tools/build_fire_veinhold_material_study.py."""
import bpy
import bmesh
import argparse
import json
import math
import random
import sys
import time
from pathlib import Path
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[6]
parser = argparse.ArgumentParser()
parser.add_argument('--mode', choices=['proof', 'render', 'inspect'], default='proof')
parser.add_argument('--segment', default='all')
parser.add_argument('--start', type=int, default=0)
parser.add_argument('--stop', type=int, default=241)
parser.add_argument('--output', type=Path, default=ROOT/'assets/story/fire_veinhold_material_study')
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
CFG = json.loads((HERE/'scene_config.json').read_text())
OUT = args.output.resolve(); OUT.mkdir(parents=True, exist_ok=True)
rng = random.Random(CFG['seed'])
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'
scene.cycles.samples = CFG['cycles_samples']; scene.cycles.seed = CFG['seed']
scene.cycles.use_animated_seed = False; scene.cycles.use_denoising = False
scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=CFG['adaptive_sampling']['threshold'];scene.cycles.adaptive_min_samples=CFG['adaptive_sampling']['minimum_samples']
scene.cycles.max_bounces = 2; scene.cycles.transparent_max_bounces = 8
scene.render.threads_mode = 'FIXED'; scene.render.threads = CFG['threads']
scene.unit_settings.system = 'METRIC'; scene.unit_settings.scale_length = 1
scene.render.resolution_x, scene.render.resolution_y = CFG['logical_size']
scene.render.resolution_percentage = 100; scene.render.fps = 60
scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.color_depth = '8'; scene.render.image_settings.compression = 70
scene.render.film_transparent = False
scene.render.use_persistent_data = True
scene.view_settings.view_transform = CFG['view_transform']; scene.view_settings.look = 'None'
scene.view_settings.exposure = CFG['exposure']; scene.view_settings.gamma = 1
world = scene.world; world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
sky = world.node_tree.nodes.new('ShaderNodeBackground'); sky.name='camera_and_reflection_sky'
lightpath=world.node_tree.nodes.new('ShaderNodeLightPath')
worldmix=world.node_tree.nodes.new('ShaderNodeMixShader')
worldmask=world.node_tree.nodes.new('ShaderNodeMath');worldmask.operation='MAXIMUM'
world.node_tree.links.new(lightpath.outputs['Is Camera Ray'],worldmask.inputs[0]);world.node_tree.links.new(lightpath.outputs['Is Glossy Ray'],worldmask.inputs[1])
world.node_tree.links.new(worldmask.outputs[0],worldmix.inputs[0])
world.node_tree.links.new(bg.outputs[0],worldmix.inputs[1]);world.node_tree.links.new(sky.outputs[0],worldmix.inputs[2])
world.node_tree.links.new(worldmix.outputs[0],world.node_tree.nodes['World Output'].inputs[0])

collections = {}
for name in ['STUDY_GEOMETRY','MATERIAL_SAMPLES','LIGHTS','CAMERAS','CAST_CALIBRATION','REFERENCE_GUIDES','LIGHTING_BAY']:
    col = bpy.data.collections.new(name); scene.collection.children.link(col); collections[name] = col
collections['REFERENCE_GUIDES'].hide_render = True

def move_to(ob, col='STUDY_GEOMETRY'):
    for old in list(ob.users_collection): old.objects.unlink(ob)
    collections[col].objects.link(ob)
    return ob

atlas = bpy.data.images.load(str(HERE/CFG['texture']['path']), check_existing=True)
atlas.name = 'approved_finish_pixel_color_atlas'; atlas.pack()

def material(name, quad=None, color=(.2,.2,.2,1), rough=.9, tint=1., tile=9.):
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nodes = mat.node_tree.nodes; links = mat.node_tree.links
    bsdf = nodes.get('Principled BSDF'); bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Roughness'].default_value = rough; bsdf.inputs['Specular IOR Level'].default_value = .18
    if quad is not None:
        uv = nodes.new('ShaderNodeTexCoord')
        frac = nodes.new('ShaderNodeVectorMath'); frac.operation = 'FRACTION'; links.new(uv.outputs['UV'], frac.inputs[0])
        scale = nodes.new('ShaderNodeVectorMath'); scale.operation = 'SCALE'; scale.inputs[3].default_value = .496
        links.new(frac.outputs[0],scale.inputs[0])
        offset = nodes.new('ShaderNodeVectorMath'); offset.operation = 'ADD'
        offset.inputs[1].default_value = (quad[0]+.002,quad[1]+.002,0); links.new(scale.outputs[0],offset.inputs[0])
        tex = nodes.new('ShaderNodeTexImage'); tex.image = atlas; tex.interpolation = 'Closest'
        links.new(offset.outputs[0],tex.inputs['Vector'])
        mul = nodes.new('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
        mul.inputs[2].default_value = (tint,tint,tint,1); links.new(tex.outputs['Color'],mul.inputs[1]); links.new(mul.outputs[0],bsdf.inputs['Base Color'])
    mat['tile_metres'] = tile; mat['role'] = 'non_emissive_environment'
    return mat

mats = {
'dry_basalt': material('dry_basalt',(0,.5),rough=.94,tint=1.5,tile=6),
'wet_basalt': material('wet_basalt',(0,.5),rough=.12,tint=.65,tile=6),
'red_ash': material('red_ash',(.5,.5),rough=1,tint=.82,tile=7),
'crater_ash': material('crater_ash',(0,0),rough=1,tint=.82,tile=7),
'hardy_scrub': material('hardy_scrub',(.5,0),rough=1,tint=1.8,tile=1.2),
'seawater': material('seawater',color=(.006,.028,.060,1),rough=.24),
'foam': material('foam',color=(.43,.59,.64,1),rough=.9),
'dry_grass': material('dry_grass',color=(.28,.22,.08,1),rough=1),
'dark_edge': material('dark_edge',color=(.018,.018,.023,1),rough=1)
}
leaf_normal=mats['hardy_scrub'].node_tree.nodes.new('ShaderNodeNormal');leaf_normal.outputs[0].default_value=(0,0,1)
mats['hardy_scrub'].node_tree.links.new(leaf_normal.outputs[0],mats['hardy_scrub'].node_tree.nodes.get('Principled BSDF').inputs['Normal'])
water_nodes=mats['seawater'].node_tree.nodes; wl=mats['seawater'].node_tree.links
water_bsdf=water_nodes.get('Principled BSDF'); water_bsdf.inputs['IOR'].default_value=1.333
water_bsdf.inputs['Specular IOR Level'].default_value=.22
coord=water_nodes.new('ShaderNodeTexCoord')
bump=water_nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.4;bump.inputs['Distance'].default_value=.08
noise=water_nodes.new('ShaderNodeTexNoise');noise.noise_dimensions='4D';noise.inputs['Scale'].default_value=3.2;noise.inputs['Detail'].default_value=1.5;noise.inputs['Roughness'].default_value=.55;noise.inputs['W'].default_value=.35
watercoords=water_nodes.new('ShaderNodeVectorMath');watercoords.operation='MULTIPLY';watercoords.inputs[1].default_value=(.35,1.2,1)
wl.new(coord.outputs['Object'],watercoords.inputs[0])
water_drift=water_nodes.new('ShaderNodeVectorMath');water_drift.operation='ADD';wl.new(watercoords.outputs[0],water_drift.inputs[0]);wl.new(water_drift.outputs[0],noise.inputs['Vector'])
wl.new(noise.outputs['Fac'],bump.inputs['Height']);wl.new(bump.outputs['Normal'],water_bsdf.inputs['Normal'])
roughness=water_nodes.new('ShaderNodeMapRange');roughness.inputs['From Min'].default_value=0.;roughness.inputs['From Max'].default_value=1.;roughness.inputs['To Min'].default_value=.20;roughness.inputs['To Max'].default_value=.40
wl.new(noise.outputs['Fac'],roughness.inputs['Value']);wl.new(roughness.outputs['Result'],water_bsdf.inputs['Roughness'])
# Rough and locally reflective patches break the moon path into surface glints.
matte_water=water_nodes.new('ShaderNodeBsdfDiffuse');matte_water.inputs['Color'].default_value=(.006,.025,.055,1);wl.new(bump.outputs['Normal'],matte_water.inputs['Normal'])
patches=water_nodes.new('ShaderNodeMath');patches.operation='GREATER_THAN';patches.inputs[1].default_value=.63;wl.new(noise.outputs['Fac'],patches.inputs[0])
watermix=water_nodes.new('ShaderNodeMixShader');wl.new(patches.outputs[0],watermix.inputs[0]);wl.new(matte_water.outputs[0],watermix.inputs[1]);wl.new(water_bsdf.outputs[0],watermix.inputs[2]);wl.new(watermix.outputs[0],water_nodes.get('Material Output').inputs[0])
wave_color=water_nodes.new('ShaderNodeValToRGB');wave_color.color_ramp.interpolation='LINEAR'
cr=wave_color.color_ramp;cr.elements.remove(cr.elements[1]);cr.elements[0].position=0.;cr.elements[0].color=(.006,.018,.036,1)
for position,color in [(.22,(.008,.032,.06,1)),(.40,(.014,.055,.085,1)),(.60,(.025,.09,.13,1)),(.78,(.06,.15,.18,1))]:cr.elements.new(position).color=color
wl.new(noise.outputs['Fac'],wave_color.inputs[0]);wl.new(wave_color.outputs[0],matte_water.inputs['Color']);wl.new(wave_color.outputs[0],water_bsdf.inputs['Base Color'])



def uv_mesh(ob, tile):
    me=ob.data; layer=me.uv_layers.new(name='stable_metric_uv')
    for poly in me.polygons:
        axis=max(range(3),key=lambda i:abs(poly.normal[i])); axes=[i for i in range(3) if i!=axis]
        for li in poly.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co
            layer.data[li].uv=(co[axes[0]]/tile,co[axes[1]]/tile)

def mesh(name,verts,faces,mat,col='STUDY_GEOMETRY'):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(name,me);collections[col].objects.link(ob);ob.data.materials.append(mat)
    uv_mesh(ob,mat.get('tile_metres',9));return ob

def rock(name, center, radius, height, mat, sides=6):
    x,y,z=center; verts=[]
    angle_offset=rng.uniform(0,2*math.pi)
    angles=[angle_offset+2*math.pi*i/sides for i in range(sides)]
    radii=[radius*rng.uniform(.82,1.12) for i in angles]
    for level in [0,height*.55,height]:
        for i,a in enumerate(angles):
            inset=.78 if level==height else 1
            verts.append((x+math.cos(a)*radii[i]*inset+rng.uniform(-.12,.12)*radius,y+math.sin(a)*radii[i]*inset+rng.uniform(-.10,.10)*radius,z+level+rng.uniform(-.06,.06)*radius))
    faces=[tuple(range(sides-1,-1,-1)),tuple(range(2*sides,3*sides))]
    for ring in range(2):
        for i in range(sides):faces.append((ring*sides+i,ring*sides+(i+1)%sides,(ring+1)*sides+(i+1)%sides,(ring+1)*sides+i))
    return mesh(name,verts,faces,mat)

def angular_rock(name,center,scale,mat,col='STUDY_GEOMETRY'):
    bm=bmesh.new()
    for i in range(18):
        direction=Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-1,1))).normalized()
        bm.verts.new(tuple(center[k]+direction[k]*scale[k]*rng.uniform(.82,1.15) for k in range(3)))
    bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
    data=bpy.data.meshes.new(name);bm.to_mesh(data);bm.free();data.update()
    ob=bpy.data.objects.new(name,data);collections[col].objects.link(ob);data.materials.append(mat);uv_mesh(ob,mat.get('tile_metres',6));return ob

# A representative local material bay; all measured guides stay separate.
mesh('terrace_100x60_at_35m',[(-50,6,35),(50,6,35),(50,66,35),(-50,66,35)],[(0,1,2,3)],mats['red_ash'])
mesh('solid_coastal_core',[(-50,6,0),(50,6,0),(50,66,0),(-50,66,0),(-50,6,35),(50,6,35),(50,66,35),(-50,66,35)],[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mats['dry_basalt'])
for i in range(35):
    x=-48.5+i*2.85+rng.uniform(-.25,.25);front=rng.uniform(-.8,.8)
    radius=rng.uniform(1.6,2.2)
    levels=[0.,rng.uniform(6,11),rng.uniform(16,23),rng.uniform(27,31),35.]
    for row,(z,top) in enumerate(zip(levels,levels[1:])):
        ob=rock(f'basalt_column_{i:02}_{row}',(x+rng.uniform(-.8,.8),front+[-5.,-1.,2.,4.5][row]+rng.uniform(-1.,1.),z),radius*rng.uniform(.9,1.2),top-z+.35,mats['wet_basalt'] if row==0 else mats['dry_basalt'])
        for v in ob.data.vertices:
            v.co.z=min(35.,max(0.,v.co.z));v.co.x=min(50.,max(-50.,v.co.x))
for i in range(11):
    level=[7.5,17.,25.5][i%3]
    angular_rock(f'fractured_shelf_{i:02}',(rng.uniform(-47,47),[-6.,-2.,1.][i%3],level),(rng.uniform(2.2,4.),rng.uniform(2.,3.5),rng.uniform(1.3,2.3)),mats['dry_basalt'])
for i in range(54):
    x=rng.uniform(-48,48); y=rng.uniform(3,47)
    if -11<x<11 and y<16:continue
    angular_rock(f'terrace_rubble_{i:02}',(x,y,35.15),(rng.uniform(.2,.7),rng.uniform(.2,.6),rng.uniform(.15,.5)),mats['dry_basalt'])
def shrub(name,x,y,z,scale=1.):
    vertices=[];faces=[]
    for leaf in range(150):
        angle=rng.uniform(0,2*math.pi);rad=rng.uniform(0,.38)*scale
        cx=x+math.cos(angle)*rad;cy=y+math.sin(angle)*rad
        height=(.12+.25*(1-(rad/(.4*scale))**2)+rng.uniform(-.025,.025))*scale
        length=rng.uniform(.04,.085)*scale;width=length*.8;k=len(vertices)
        dx=math.cos(angle);dy=math.sin(angle)
        vertices.extend([(cx-dx*length,cy-dy*length,z+height),(cx-dy*width,cy+dx*width,z+height),(cx+dx*length,cy+dy*length,z+height),(cx+dy*width,cy-dx*width,z+height),(cx,cy,z+height+.035*scale)])
        faces.extend([(k,k+1,k+4),(k+1,k+2,k+4),(k+2,k+3,k+4),(k+3,k,k+4)])
    green_faces=len(faces)
    for blade in range(8):
        angle=rng.uniform(0,2*math.pi);r=.4*scale;cx=x+math.cos(angle)*r;cy=y+math.sin(angle)*r;k=len(vertices)
        vertices.extend([(cx-.015,cy,z),(cx+.015,cy,z),(cx+math.cos(angle)*.11*scale,cy+math.sin(angle)*.11*scale,z+rng.uniform(.3,.5)*scale)])
        faces.append((k,k+1,k+2))
    ob=mesh(name,vertices,faces,mats['hardy_scrub']);ob.data.materials.append(mats['dry_grass'])
    for poly in list(ob.data.polygons)[green_faces:]:poly.material_index=1
    return ob
for i in range(60):
    x=rng.uniform(-48,48);y=rng.uniform(3,43)
    if -11<x<11 and y<16:continue
    shrub(f'scrub_{i:02}',x,y,35,scale=rng.uniform(1.,1.7))
for i in range(85):
    angular_rock(f'coast_talus_{i:02}',(rng.uniform(-50,50),rng.uniform(-11,-5),.5),(rng.uniform(.8,3.5),rng.uniform(.6,2.5),rng.uniform(.5,2)),mats['wet_basalt'])
mesh('sea_at_zero',[(-1000,-1000,0),(1000,-1000,0),(1000,1000,0),(-1000,1000,0)],[(0,1,2,3)],mats['seawater'])
# Small discontinuous foam slivers, not a uniform white band.
for i in range(120):
    x=-51+i*.86; y=-10+rng.uniform(-1.4,1.3);w=rng.uniform(.4,1.3)
    mesh(f'foam_{i:02}',[(x,y,.06),(x+w,y,.06),(x+w+.15,y+.30,.06),(x,y+.22,.06)],[(0,1,2,3)],mats['foam'])
# A dark-ash comparison patch and deliberately real basalt fragments.
mesh('crater_ash_sample',[(-7,18,35.02),(7,18,35.02),(7,31,35.02),(-7,31,35.02)],[(0,1,2,3)],mats['crater_ash'])
for i in range(12):angular_rock(f'crater_fragment_{i:02}',(rng.uniform(-6,6),rng.uniform(19,30),35.12),(rng.uniform(.2,.6),rng.uniform(.15,.5),rng.uniform(.12,.4)),mats['dry_basalt'])


cast_objects=[]
for ci,actor in enumerate(CFG['cast']):
    image=bpy.data.images.load(str(ROOT/actor['file']),check_existing=True);image.pack()
    width,height=actor['canvas']; ax,ay=actor['anchor']
    # Head landmark is used only for diagnostic physical scale, never image fitting.
    source_head_y=36 if width==128 else 100
    pixels_per_metre=(ay-source_head_y)/actor['body_height_m']
    verts=[(-ax/pixels_per_metre,0,-(height-ay)/pixels_per_metre),((width-ax)/pixels_per_metre,0,-(height-ay)/pixels_per_metre),((width-ax)/pixels_per_metre,0,ay/pixels_per_metre),(-ax/pixels_per_metre,0,ay/pixels_per_metre)]
    mat=bpy.data.materials.new('cast_original_'+actor['name']);mat.use_nodes=True;n=mat.node_tree.nodes;n.clear();l=mat.node_tree.links
    tex=n.new('ShaderNodeTexImage');tex.image=image;tex.interpolation='Closest'
    emission=n.new('ShaderNodeEmission');l.new(tex.outputs['Color'],emission.inputs[0])
    transparent=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');l.new(tex.outputs['Alpha'],mix.inputs[0]);l.new(transparent.outputs[0],mix.inputs[1]);l.new(emission.outputs[0],mix.inputs[2]);output=n.new('ShaderNodeOutputMaterial');l.new(mix.outputs[0],output.inputs[0])
    ob=mesh('cast_'+actor['name'],verts,[(0,1,2,3)],mat,'CAST_CALIBRATION');ob.location=((ci-1)*2.4,12,35.04)
    uv=ob.data.uv_layers.active
    for li,pair in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[li].uv=pair
    ob['source_path']=actor['file'];ob['anchor_pixels']=actor['anchor'];cast_objects.append(ob)
rock('calibration_foreground_occluder',(0,11.2,35),.75,1.1,mats['dry_basalt'])

for i in range(5):
    angular_rock(f'lighting_rock_{i}',((i-2)*1.5,-120+rng.uniform(-1,1),.6),(1.7,1.2,1.4),mats['wet_basalt'] if i%2 else mats['dry_basalt'],'LIGHTING_BAY')

sun_data=bpy.data.lights.new('world_key','SUN');sun_data.angle=math.radians(.8)
sun=bpy.data.objects.new('world_key',sun_data);collections['LIGHTS'].objects.link(sun)
cam_data=bpy.data.cameras.new('study_camera');camera=bpy.data.objects.new('study_camera',cam_data);collections['CAMERAS'].objects.link(camera);scene.camera=camera
camera.data.clip_start=.05;camera.data.clip_end=5000
# Moon disk shares the fixed world light vector; neutral preset hides it.
moon_dir=Vector((math.sin(math.radians(120))*math.cos(math.radians(15)),math.cos(math.radians(120))*math.cos(math.radians(15)),math.sin(math.radians(15))))
bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=69.81,location=moon_dir*10000)
moon=move_to(bpy.context.object,'LIGHTS');moon.name='fixed_world_moon_disk'
moonmat=bpy.data.materials.new('moon_disk_only');moonmat.use_nodes=True;mn=moonmat.node_tree.nodes;mn.clear();em=mn.new('ShaderNodeEmission');em.inputs[0].default_value=(.78,.84,1,1);em.inputs[1].default_value=2;mo=mn.new('ShaderNodeOutputMaterial');moonmat.node_tree.links.new(em.outputs[0],mo.inputs[0]);moon.data.materials.append(moonmat)
camera.data.clip_end=30000

# Matched metric sample rigs for reference material comparisons.
for ob in list(collections['STUDY_GEOMETRY'].objects):ob['study_geometry']=True
samples=[]
for index,name in enumerate(CFG['materials']):
    x=index*9-22.5;y=90;before=len(samples)
    floor_mat=mats['red_ash'] if name in ['dry_basalt','wet_basalt','hardy_scrub'] else mats[name]
    samples.append(mesh(f'sample_floor_{name}',[(x-20,y-20,35),(x+20,y-20,35),(x+20,y+20,35),(x-20,y+20,35)],[(0,1,2,3)],floor_mat))
    if name in ['dry_basalt','wet_basalt']:
        state=rng.getstate();rng.seed(417)
        for j in range(4):
            ob=rock(f'sample_{name}_{j}',(x+[-2.1,-.65,.8,2.15][j],y+rng.uniform(-.25,.25),35),[1.15,.9,1.1,.95][j],[3.1,2.5,2.9,3.4][j],mats['dry_basalt'])
            dz=35-min(v.co.z for v in ob.data.vertices)-.03
            for v in ob.data.vertices:v.co.z+=dz
            if name=='wet_basalt':
                ob.data.materials.append(mats['wet_basalt'])
                for poly in ob.data.polygons:
                    if sum(ob.data.vertices[v].co.z for v in poly.vertices)/len(poly.vertices)<36.8:poly.material_index=1
            samples.append(ob)
        for j in range(7):
            ob=angular_rock(f'sample_base_{name}_{j}',(x+rng.uniform(-3,3),y-.8,35.2),(.45,.4,.4),mats['wet_basalt'] if name=='wet_basalt' else mats['dry_basalt'])
            dz=35-min(v.co.z for v in ob.data.vertices)-.03
            for v in ob.data.vertices:v.co.z+=dz
            samples.append(ob)
        if name=='wet_basalt':
            samples.append(mesh('sample_wet_contact_water',[(x-20,y-20,35.02),(x+20,y-20,35.02),(x+20,y-.1,35.02),(x-20,y-.1,35.02)],[(0,1,2,3)],mats['seawater']))
        rng.setstate(state)
    elif name=='hardy_scrub':
        for j in range(9):samples.append(shrub(f'sample_leaf_{j}',x+rng.uniform(-1.5,1.5),y+rng.uniform(-1.5,1.5),35,scale=1.2))
    elif name=='crater_ash':
        for j in range(15):samples.append(angular_rock(f'sample_talus_{j}',(x+rng.uniform(-2,2),y+rng.uniform(-2,2),35.1),(rng.uniform(.15,.4),rng.uniform(.15,.4),rng.uniform(.1,.25)),mats['dry_basalt']))
    for ob in samples[before:]:ob['sample_material']=name;move_to(ob,'MATERIAL_SAMPLES')

def lighting(preset):
    night=preset=='moonlit'
    direction=moon_dir if night else Vector((-1,-1,2)).normalized()
    sun.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
    sun_data.energy=1.1 if night else 3.0;sun_data.color=(.62,.73,1.) if night else (1.,.94,.85)
    sun_data.angle=math.radians(.8 if night else 5)
    bg.inputs['Color'].default_value=(.10,.16,.30,1) if night else (.39,.45,.53,1)
    bg.inputs['Strength'].default_value=.7 if night else .55
    scene.view_settings.exposure=.65 if night else 0.0
    sky.inputs['Color'].default_value=(.004,.009,.027,1) if night else (.39,.45,.53,1)
    sky.inputs['Strength'].default_value=1 if night else .55
    moon.hide_render=not night

def aim(pos,target,lens=40):
    camera.location=pos;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=lens
    for ob in cast_objects:
        delta=camera.location-ob.location;ob.rotation_euler[2]=math.atan2(delta.x,-delta.y)

def hide_geometry(samples_only=False,lighting_only=False):
    collections['STUDY_GEOMETRY'].hide_render=samples_only
    collections['MATERIAL_SAMPLES'].hide_render=not samples_only
    collections['CAST_CALIBRATION'].hide_render=True
    collections['LIGHTING_BAY'].hide_render=not lighting_only
    for ob in collections['STUDY_GEOMETRY'].objects:ob.hide_render=lighting_only and ob.name!='sea_at_zero'

proofs={
'coast_neutral':('neutral',(55,-96,53),(0,8,21),40),
'coast_moonlit':('moonlit',(55,-96,53),(0,8,21),40),
'merovar_moonlit':('moonlit',(-43.3,-95,1.7),(0,-120,3),30),
'reverse_moonlit':('moonlit',(43.3,-145,1.7),(0,-120,3),30),
'ground_neutral':('neutral',(19,-11,51),(0,18,35),40),
'ground_moonlit':('moonlit',(19,-11,51),(0,18,35),40),
'cast_near_neutral':('neutral',(4,3,38),(0,12,36),40),
'cast_near_moonlit':('moonlit',(4,3,38),(0,12,36),40),
'cast_middle_neutral':('neutral',(9,-8,41),(0,12,36),40),
'cast_middle_moonlit':('moonlit',(9,-8,41),(0,12,36),40),
'cast_far_neutral':('neutral',(18,-30,46),(0,12,36),40),
'cast_far_moonlit':('moonlit',(18,-30,46),(0,12,36),40)
}

def render(path):
    scene.render.filepath=str(path);t=time.perf_counter();bpy.ops.render.render(write_still=True);return time.perf_counter()-t

metrics={'blender_version':bpy.app.version_string,'engine':scene.render.engine,'object_count':len(scene.objects),'polygon_count':sum(len(o.data.polygons) for o in scene.objects if o.type=='MESH'),'units':scene.unit_settings.system,'unit_scale':scene.unit_settings.scale_length,'cliff_width_m':100,'terrace_depth_m':60,'terrace_elevation_m':35,'logical_size':[480,320],'texture_bytes':sum(i.size[0]*i.size[1]*4 for i in bpy.data.images if i.name!='Render Result'),'moon_direction':list(moon_dir),'settings':CFG,'frame_times_seconds':[]}
terrace=scene.objects['terrace_100x60_at_35m']
metrics['terrace_vertex_elevations_m']=sorted(set(round(v.co.z,6) for v in terrace.data.vertices))
metrics['terrace_dimensions_m']=[max(v.co[i] for v in terrace.data.vertices)-min(v.co[i] for v in terrace.data.vertices) for i in [0,1]]
for image in bpy.data.images:
    if image.packed_file and image.filepath:image.filepath=bpy.path.relpath(image.filepath,start=str(HERE))
lighting('moonlit');hide_geometry();aim(*proofs['coast_moonlit'][1:]);
if args.mode!='render':bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'material_study.blend'),compress=True)
if args.mode=='inspect':
    (OUT/'geometry_report.json').write_text(json.dumps(metrics,indent=2)+'\n');sys.exit(0)
if args.mode=='proof':
    for name,(light,pos,target,lens) in proofs.items():
        if args.segment not in ['all',name]:continue
        lighting(light);hide_geometry(lighting_only=name in ['merovar_moonlit','reverse_moonlit']);collections['CAST_CALIBRATION'].hide_render=not name.startswith('cast_');aim(pos,target,lens);metrics['frame_times_seconds'].append(render(OUT/(name+'.png')))
    for light in ['neutral','moonlit']:
        if args.segment!='all':continue
        lighting(light);hide_geometry(True)
        for i,name in enumerate(CFG['materials']):
            x=i*9-22.5
            for ob in collections['MATERIAL_SAMPLES'].objects:ob.hide_render=ob.get('sample_material')!=name
            if name=='seawater':aim((x-10.4,96,38),(x,90,35),45)
            elif name in ['red_ash','crater_ash']:aim((x+3,86,40),(x,90,35),48)
            elif name=='hardy_scrub':aim((x+3,86,37.5),(x,90,35.4),48)
            else:aim((x+4,80,39),(x,90,36.4),48)
            metrics['frame_times_seconds'].append(render(OUT/(name+'_'+light+'.png')))
else:
    for segment in ['neutral','moonlit','water_loop']:
        if args.segment not in ['all',segment]:continue
        lighting('neutral' if segment=='neutral' else 'moonlit');hide_geometry()
        folder=OUT/segment;folder.mkdir(exist_ok=True)
        for i in range(args.start,min(241,args.stop)):
            t=i/60;phase=t/4
            if segment=='water_loop':aim((-52,-40,10),(0,-70,0),35)
            else:
                angle=math.radians(-65+phase*28)
                aim((108*math.cos(angle),108*math.sin(angle),53+2*math.sin(phase*math.pi)),(0,3,21),40)
            phase_angle=0. if i==240 else 2*math.pi*phase
            noise.inputs['W'].default_value=.35*math.cos(phase_angle)
            water_drift.inputs[1].default_value=(0,0,.25*math.sin(phase_angle))
            metrics['frame_times_seconds'].append(render(folder/f'{i:04}.png'))
(OUT/('geometry_report_'+args.segment+'.json' if args.mode=='render' else 'geometry_report.json')).write_text(json.dumps(metrics,indent=2)+'\n')
