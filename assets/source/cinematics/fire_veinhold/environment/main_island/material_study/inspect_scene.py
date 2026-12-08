"""Independent read-only Blender inspection of the saved candidate; writes to /tmp."""
import bpy
import bmesh
import json
import hashlib
import math
from pathlib import Path
from mathutils import Vector
scene=bpy.context.scene
cfg=json.loads((Path(__file__).resolve().parent/'scene_config.json').read_text())
assert bpy.app.version_string==cfg['blender_version']
assert bpy.app.build_hash.decode()==cfg['blender_build_hash']
assert scene.cycles.samples==cfg['cycles_samples']
assert scene.cycles.seed==cfg['seed']
assert not scene.cycles.use_animated_seed
assert scene.cycles.use_denoising==cfg['denoising']
assert scene.get('candidate_id',cfg['candidate_id'])==cfg['candidate_id']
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
rock_count=sum(o.name.startswith('basalt_column_') and bool(o.get('column_rock')) for o in scene.objects)
leaf_count=sum(o.name.startswith('scrub_') for o in scene.objects)
assert rock_count==140 and leaf_count>30
images=[i for i in bpy.data.images if i.source=='FILE']
assert all(i.packed_file for i in images)
atlas=bpy.data.images['approved_finish_pixel_color_atlas']
assert tuple(atlas.size)==tuple(cfg['texture']['packed_color_atlas_size'])
expected=(Path(__file__).resolve().parent/cfg['texture']['path']).read_bytes()
assert hashlib.sha256(bytes(atlas.packed_file.data)).digest()==hashlib.sha256(expected).digest()
water=bpy.data.images['pixel_water_albedo']
assert tuple(water.size)==tuple(cfg['water_texture']['production_size'])
expected=(Path(__file__).resolve().parent/cfg['water_texture']['path']).read_bytes()
assert hashlib.sha256(bytes(water.packed_file.data)).digest()==hashlib.sha256(expected).digest()
basalt=bpy.data.images['clustered_basalt_albedo']
assert tuple(basalt.size)==tuple(cfg['basalt_texture']['production_size'])
expected=(Path(__file__).resolve().parent/cfg['basalt_texture']['path']).read_bytes()
assert hashlib.sha256(bytes(basalt.packed_file.data)).digest()==hashlib.sha256(expected).digest()
for ob in scene.objects:
    if ob.get('column_rock') and (ob.name.startswith('sample_dry_basalt_') or ob.name.startswith('sample_wet_basalt_')):
        assert min((ob.matrix_world@v.co).z for v in ob.data.vertices)<=35.01,ob.name
# Guard the actual causes found in the failed candidate, not only its completion.
upper=[o for o in scene.objects if o.name.startswith('basalt_column_') and o.name.endswith('_3') and o.get('column_rock')]
assert len(upper)==35
flat=[]
for ob in upper:
    cap=ob.data.polygons[1];points=[ob.matrix_world@ob.data.vertices[i].co for i in cap.vertices]
    assert max(p.z for p in points)<34.99, 'Cliff cap touches separate Z35 deck: '+ob.name
    if max(p.z for p in points)-min(p.z for p in points)<1e-6:
        bounds=(min(p.x for p in points),max(p.x for p in points),min(p.y for p in points),max(p.y for p in points))
        assert abs(points[0].z-35)>1e-5, 'Cap shares terrace plane: '+ob.name
        flat.append((ob.name,points[0].z,bounds))
for i,(name,z,a) in enumerate(flat):
    for other,z2,b in flat[i+1:]:
        overlap=min(a[1],b[1])>max(a[0],b[0]) and min(a[3],b[3])>max(a[2],b[2])
        assert not (abs(z-z2)<1e-5 and overlap), 'Coincident cap overlap: '+name+' / '+other
benches=[o for o in scene.objects if o.name.startswith('grounded_receding_bench_') and not o.get('outline_shell')]
for ob in benches:
    bm=bmesh.new();bm.from_mesh(ob.data)
    assert all(edge.is_manifold for edge in bm.edges) and bm.calc_volume(signed=True)>0, ob.name
    bm.free()
wet_samples=[o for o in scene.objects if o.name.startswith('sample_wet_basalt_') and o.get('column_rock')]
for ob in wet_samples:
    values=[d.value for d in ob.data.attributes['wetness'].data]
    assert min(values)<.01 and max(values)>.99, ob.name
    assert any(ob.data.materials[p.material_index].name=='wet_basalt' for p in ob.data.polygons), ob.name
for ob in scene.objects:
    if ob.get('outline_shell'):assert not ob.visible_shadow and not ob.visible_glossy and ob.visible_camera
surf=[o for o in scene.objects if o.get('water_contact')]
assert len(surf)>20
for ob in surf:assert all(p.normal.z>.9 for p in ob.data.polygons),ob.name
# Guard the real masked-normal graph: unmasked bands must not overwrite it.
water_nodes=bpy.data.materials['seawater'].node_tree.nodes
height=water_nodes['height_noise_crest_mix'];crests=water_nodes['masked_wave_crests'];gate=water_nodes['wave_crest_gate'];patches=water_nodes['reflection_patch_mask']
assert abs(height.inputs[0].default_value-cfg['water_loop']['normal_height_mix'])<1e-6
assert height.inputs[2].links[0].from_node==crests
assert crests.operation=='MULTIPLY' and crests.inputs[1].links[0].from_node==gate
assert gate.bl_idname=='ShaderNodeMapRange' and gate.interpolation_type=='SMOOTHERSTEP' and gate.clamp
assert abs(gate.inputs['From Min'].default_value-cfg['water_loop']['normal_gate_range'][0])<1e-6
assert abs(gate.inputs['From Max'].default_value-cfg['water_loop']['normal_gate_range'][1])<1e-6
normal_field=water_nodes['water_macro_normal_field']
assert abs(normal_field.inputs['Scale'].default_value-cfg['water_loop']['normal_noise_scale'])<1e-6
assert abs(normal_field.inputs['Detail'].default_value-cfg['water_loop']['normal_noise_detail'])<1e-6
assert gate.inputs['Value'].links[0].from_node==normal_field
assert abs(water_nodes['water_uv_world_warp'].inputs['Scale'].default_value-cfg['water_texture']['world_uv_warp_scale'])<1e-6
bump=next(n for n in water_nodes if n.bl_idname=='ShaderNodeBump')
assert bump.inputs['Height'].links[0].from_node==height, 'Water bump bypasses masked crest mix'
assert abs(bump.inputs['Strength'].default_value-cfg['water_loop']['bump_strength'])<1e-6
assert abs(bump.inputs['Distance'].default_value-cfg['water_loop']['bump_distance_m'])<1e-6
assert water_nodes.get('Principled BSDF').inputs['Normal'].links[0].from_node==bump
roughness=water_nodes['water_base_roughness']
assert abs(roughness.inputs['To Min'].default_value-cfg['water_loop']['roughness_range'][0])<1e-6
assert abs(roughness.inputs['To Max'].default_value-cfg['water_loop']['roughness_range'][1])<1e-6
assert patches.bl_idname=='ShaderNodeMapRange' and patches.interpolation_type=='SMOOTHERSTEP' and patches.clamp
assert abs(patches.inputs['From Min'].default_value-cfg['crest_mask']['reflection_gate'][0])<1e-6
assert abs(patches.inputs['From Max'].default_value-cfg['crest_mask']['reflection_gate'][1])<1e-6
crest_image=bpy.data.images['pixel_crest_control_mask']
assert crest_image.colorspace_settings.name=='Non-Color'
assert tuple(crest_image.size)==tuple(cfg['crest_mask']['production_size'])
expected_mask=(Path(__file__).resolve().parent/cfg['crest_mask']['path']).read_bytes()
assert hashlib.sha256(bytes(crest_image.packed_file.data)).digest()==hashlib.sha256(expected_mask).digest()
for i,tile in enumerate(cfg['crest_mask']['tile_metres']):
    texture=water_nodes['water_crest_'+str(i)]
    assert texture.image==crest_image and texture.interpolation=='Closest'
    uv=water_nodes['water_crest_'+str(i)+'_world_uv']
    assert uv.operation=='SCALE' and abs(uv.inputs[3].default_value-1/tile)<1e-6
assert patches.inputs['Value'].links[0].from_node==water_nodes['water_crest_value']
assert water_nodes['water_diffuse_body'].inputs['Color'].links[0].from_node==water_nodes['water_body_with_pale_crests']
assert water_nodes['water_diffuse_body'].inputs['Normal'].links[0].from_node==water_nodes['water_diffuse_normal']
assert abs(water_nodes['water_world_heading'].inputs['Angle'].default_value-math.radians(-cfg['crest_mask']['heading_rotation_degrees']))<1e-6
for material_name in ['dry_basalt','wet_basalt']:
    nodes=bpy.data.materials[material_name].node_tree.nodes
    assert abs(nodes['sidewall_mark_restraint'].inputs[1].default_value-cfg['basalt_surface']['restraint'])<1e-6
    assert nodes['quiet_sidewall_marks'].inputs[0].links[0].from_node==nodes['sidewall_mark_restraint']
    assert 'vertical_mineral_clusters' in nodes
wave=next(n for n in water_nodes if n.bl_idname=='ShaderNodeTexWave')
assert abs(wave.inputs['Scale'].default_value-cfg['water_loop']['wave_scale'])<1e-6
assert abs(wave.inputs['Distortion'].default_value-cfg['water_loop']['wave_distortion'])<1e-6
breakup=water_nodes['reflection_breakup_gate'];groups=water_nodes['broken_reflection_groups'];field=water_nodes['reflection_breakup_field']
assert abs(field.inputs['Scale'].default_value-cfg['water_loop']['reflection_breakup_scale'])<1e-6
assert breakup.operation=='GREATER_THAN' and abs(breakup.inputs[1].default_value-cfg['water_loop']['reflection_breakup_threshold'])<1e-6
assert breakup.inputs[0].links[0].from_node==field
assert groups.operation=='MULTIPLY' and groups.inputs[0].links[0].from_node==patches and groups.inputs[1].links[0].from_node==breakup
assert water_nodes.get('Material Output').inputs[0].links[0].from_node.inputs[0].links[0].from_node==groups
texture_bytes=sum(i.size[0]*i.size[1]*4 for i in images)
assert texture_bytes<=64*1024*1024
report={'pass':True,'candidate_id':cfg['candidate_id'],'blend_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'source_freeze_sha256':hashlib.sha256((Path(__file__).resolve().parent/'source_freeze.json').read_bytes()).hexdigest(),'blender_version':bpy.app.version_string,'cycles_max_samples':scene.cycles.samples,'adaptive_min_samples':scene.cycles.adaptive_min_samples,'seed':scene.cycles.seed,'terrace_dimensions_m':[width,depth],'terrace_z_m':35,'sea_z_m':0,'source_moon_azimuth':azimuth,'source_moon_elevation':elevation,'moon_diameter_deg':math.degrees(sun.data.angle),'actual_basalt_mesh_count':rock_count,'outward_grounded_benches':len(benches),'noncoincident_cap_check':True,'upper_cliff_cap_count':len(upper),'upper_cliff_caps_separate_from_deck':True,'wet_material_slot_and_transition_check':True,'masked_crest_normal_graph_check':True,'actual_shrub_mesh_count':leaf_count,'decoded_8bit_texture_bytes':texture_bytes,'upward_contact_foam_faces':len(surf),'all_images_packed':True,'packed_production_atlas_matches_source':True,'packed_water_albedo_matches_source':True,'packed_basalt_albedo_matches_source':True,'packed_crest_mask_matches_source':True,'quiet_diffuse_normal_lod_check':True,'materials':materials,'actual_cast_cards':[{'name':o.name,'source':o.get('source_path'),'anchor':list(o.get('anchor_pixels',[]))} for o in scene.objects if o.name.startswith('cast_')]}
Path('/tmp/jrpg-material-scene-inspection.json').write_text(json.dumps(report,indent=2)+'\n')
print('MATERIAL_STUDY_INSPECTION_PASS',json.dumps({k:v for k,v in report.items() if k not in ['materials','actual_cast_cards']}))
