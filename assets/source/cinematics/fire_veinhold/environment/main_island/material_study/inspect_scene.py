"""Independent read-only Blender inspection of the saved candidate; writes to /tmp."""
import bpy
import json
import math
from pathlib import Path
from mathutils import Vector
scene=bpy.context.scene
cfg=json.loads((Path(__file__).resolve().parent/'scene_config.json').read_text())
assert bpy.app.version_string==cfg['blender_version']
assert scene.cycles.samples==cfg['cycles_samples']
assert scene.cycles.seed==cfg['seed']
assert not scene.cycles.use_animated_seed
assert scene.cycles.adaptive_min_samples==cfg['adaptive_sampling']['minimum_samples']
terrace=scene.objects['terrace_100x60_at_35m'];sea=scene.objects['sea_at_zero']
points=[terrace.matrix_world@v.co for v in terrace.data.vertices]
width=max(p.x for p in points)-min(p.x for p in points)
depth=max(p.y for p in points)-min(p.y for p in points)
assert abs(width-100)<.01 and abs(depth-60)<.01
assert all(abs(p.z-35)<.01 for p in points)
assert all(abs(v.co.z)<.01 for v in sea.data.vertices)
assert scene.unit_settings.system=='METRIC' and scene.unit_settings.scale_length==1
assert (scene.render.resolution_x,scene.render.resolution_y)==(480,320)
assert scene.render.fps==60 and scene.render.engine=='CYCLES'
sun=scene.objects['world_key'];source_direction=-(sun.rotation_euler.to_matrix()@Vector((0,0,-1)))
azimuth=math.degrees(math.atan2(source_direction.x,source_direction.y))%360
elevation=math.degrees(math.asin(source_direction.z))
assert abs(azimuth-120)<.001 and abs(elevation-15)<.001
assert abs(math.degrees(sun.data.angle)-.8)<.001
materials={}
for mat in bpy.data.materials:
    if not mat.use_nodes:continue
    nearest=[n.interpolation for n in mat.node_tree.nodes if n.bl_idname=='ShaderNodeTexImage']
    assert all(v=='Closest' for v in nearest),mat.name
    if mat.get('role')=='non_emissive_environment':
        assert not any(n.bl_idname=='ShaderNodeEmission' for n in mat.node_tree.nodes),mat.name
        for n in mat.node_tree.nodes:
            if n.bl_idname=='ShaderNodeBsdfPrincipled':assert n.inputs['Emission Strength'].default_value==0
    materials[mat.name]={'pixel_color_sampling':nearest,'role':mat.get('role','diagnostic cast or light')}
rock_count=sum(o.name.startswith('basalt_column_') for o in scene.objects)
leaf_count=sum(o.name.startswith('scrub_') for o in scene.objects)
assert rock_count==140 and leaf_count>30
images=[i for i in bpy.data.images if i.source=='FILE']
assert all(i.packed_file for i in images)
for ob in scene.objects:
    if ob.name.startswith('sample_dry_basalt_') or ob.name.startswith('sample_wet_basalt_'):
        assert min((ob.matrix_world@v.co).z for v in ob.data.vertices)<=35.01,ob.name
texture_bytes=sum(i.size[0]*i.size[1]*4 for i in images)
assert texture_bytes<=64*1024*1024
report={'pass':True,'blender_version':bpy.app.version_string,'cycles_max_samples':scene.cycles.samples,'adaptive_min_samples':scene.cycles.adaptive_min_samples,'seed':scene.cycles.seed,'terrace_dimensions_m':[width,depth],'terrace_z_m':35,'sea_z_m':0,'source_moon_azimuth':azimuth,'source_moon_elevation':elevation,'moon_diameter_deg':math.degrees(sun.data.angle),'actual_basalt_mesh_count':rock_count,'actual_shrub_mesh_count':leaf_count,'decoded_8bit_texture_bytes':texture_bytes,'all_images_packed':True,'materials':materials,'actual_cast_cards':[{'name':o.name,'source':o.get('source_path'),'anchor':list(o.get('anchor_pixels',[]))} for o in scene.objects if o.name.startswith('cast_')]}
Path('/tmp/jrpg-material-scene-inspection.json').write_text(json.dumps(report,indent=2)+'\n')
print('MATERIAL_STUDY_INSPECTION_PASS',json.dumps({k:v for k,v in report.items() if k not in ['materials','actual_cast_cards']}))
