"""Blender-only scene authoring. Run via tools/build_fire_veinhold_material_study.py."""
import bpy
import bmesh
import argparse
import json
import hashlib
import tempfile
import math
import random
import sys
import time
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[6]
parser = argparse.ArgumentParser()
parser.add_argument('--mode', choices=['proof', 'render', 'inspect'], default='proof')
parser.add_argument('--segment', default='all')
parser.add_argument('--start', type=int, default=0)
parser.add_argument('--stop', type=int, default=241)
parser.add_argument('--output', type=Path, default=Path(tempfile.gettempdir())/'jrpg-material-raw')
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
CFG = json.loads((HERE/'scene_config.json').read_text())
assert bpy.app.version_string==CFG['blender_version'], 'Use the pinned Blender release'
assert bpy.app.build_hash.decode()==CFG['blender_build_hash'], 'Use the official pinned Blender build with OpenImageDenoise'
if args.mode=='render':
    frozen=json.loads((HERE/'source_freeze.json').read_text())
    for item in frozen['files']:
        assert hashlib.sha256((ROOT/item['path']).read_bytes()).hexdigest()==item['sha256'], 'Source changed after freeze: '+item['path']
OUT = args.output.resolve(); OUT.mkdir(parents=True, exist_ok=True)
rng = random.Random(CFG['seed'])
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene['candidate_id']=CFG['candidate_id']
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'
scene.cycles.samples = CFG['cycles_samples']; scene.cycles.seed = CFG['seed']
scene.cycles.use_animated_seed = False; scene.cycles.use_denoising = CFG['denoising']
if CFG['denoising']:scene.cycles.denoiser='OPENIMAGEDENOISE'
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
atlas.name = 'approved_finish_pixel_color_atlas'; assert tuple(atlas.size)==tuple(CFG['texture']['packed_color_atlas_size']); atlas.pack()

basalt_image=bpy.data.images.load(str(HERE/CFG['basalt_texture']['path']),check_existing=True);basalt_image.name='clustered_basalt_albedo';basalt_image.pack()

def material(name, quad=None, color=(.2,.2,.2,1), rough=.9, tint=1., tile=9.):
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nodes = mat.node_tree.nodes; links = mat.node_tree.links
    bsdf = nodes.get('Principled BSDF'); bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Roughness'].default_value = rough; bsdf.inputs['Specular IOR Level'].default_value = .18
    if quad is not None:
        uv = nodes.new('ShaderNodeTexCoord')
        frac = nodes.new('ShaderNodeVectorMath'); frac.operation = 'FRACTION'; links.new(uv.outputs['UV'], frac.inputs[0])
        scale = nodes.new('ShaderNodeVectorMath'); scale.operation = 'SCALE'; scale.inputs[3].default_value = .996 if name in ['dry_basalt','wet_basalt'] else .496
        links.new(frac.outputs[0],scale.inputs[0])
        offset = nodes.new('ShaderNodeVectorMath'); offset.operation = 'ADD'
        offset.inputs[1].default_value = (.002,.002,0) if name in ['dry_basalt','wet_basalt'] else (quad[0]+.002,quad[1]+.002,0); links.new(scale.outputs[0],offset.inputs[0])
        tex = nodes.new('ShaderNodeTexImage'); tex.image = basalt_image if name in ['dry_basalt','wet_basalt'] else atlas; tex.interpolation = 'Closest'
        links.new(offset.outputs[0],tex.inputs['Vector'])
        mul = nodes.new('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
        mul.inputs[2].default_value = (tint,tint,tint,1); links.new(tex.outputs['Color'],mul.inputs[1]); links.new(mul.outputs[0],bsdf.inputs['Base Color'])
    if quad is not None and name!='hardy_scrub':
        grouped=nodes.new('ShaderNodeMixRGB');grouped.blend_type='MIX';grouped.inputs[0].default_value=.45 if name in ['red_ash','crater_ash'] else .90
        grouped.inputs[1].default_value=(*({'dry_basalt':(.070,.080,.105),'wet_basalt':(.070,.080,.105),'red_ash':(.20,.070,.038),'crater_ash':(.070,.069,.085)}[name]),1)
        links.new(mul.outputs[0],grouped.inputs[2]);links.new(grouped.outputs[0],bsdf.inputs['Base Color'])
    if quad is not None and name!='hardy_scrub':
        coord_small=nodes.new('ShaderNodeVectorMath');coord_small.operation='MULTIPLY';coord_small.inputs[1].default_value=(2.5,2.5,1) if name in ['red_ash','crater_ash'] else (2.,2.,1);links.new(uv.outputs['UV'],coord_small.inputs[0])
        frac_small=nodes.new('ShaderNodeVectorMath');frac_small.operation='FRACTION';links.new(coord_small.outputs[0],frac_small.inputs[0])
        scale_small=nodes.new('ShaderNodeVectorMath');scale_small.operation='SCALE';scale_small.inputs[3].default_value=.996 if name in ['dry_basalt','wet_basalt'] else .496;links.new(frac_small.outputs[0],scale_small.inputs[0])
        off_small=nodes.new('ShaderNodeVectorMath');off_small.operation='ADD';off_small.inputs[1].default_value=(.502,.002,0) if name in ['red_ash','crater_ash'] else (.002,.002,0);links.new(scale_small.outputs[0],off_small.inputs[0])
        fine=nodes.new('ShaderNodeTexImage');fine.image=basalt_image if name in ['dry_basalt','wet_basalt'] else atlas;fine.interpolation='Closest';links.new(off_small.outputs[0],fine.inputs['Vector'])
        distance=nodes.new('ShaderNodeCameraData');fade=nodes.new('ShaderNodeMapRange');fade.clamp=True;fade.inputs['From Min'].default_value=12;fade.inputs['From Max'].default_value=45;fade.inputs['To Min'].default_value=.5 if name in ['red_ash','crater_ash'] else .10;fade.inputs['To Max'].default_value=0;links.new(distance.outputs['View Distance'],fade.inputs['Value'])
        fine_mix=nodes.new('ShaderNodeMixRGB');fine_mix.blend_type='MULTIPLY';links.new(fade.outputs['Result'],fine_mix.inputs[0]);links.new(grouped.outputs[0],fine_mix.inputs[1]);links.new(fine.outputs['Color'],fine_mix.inputs[2]);links.new(fine_mix.outputs[0],bsdf.inputs['Base Color'])
        if name in ['red_ash','crater_ash']:
            mineral_position=nodes.new('ShaderNodeNewGeometry');islands=nodes.new('ShaderNodeTexNoise');islands.inputs['Scale'].default_value=.8;islands.inputs['Detail'].default_value=0;links.new(mineral_position.outputs['Position'],islands.inputs['Vector'])
            island_weight=nodes.new('ShaderNodeMapRange');island_weight.clamp=True;island_weight.inputs['From Min'].default_value=.4;island_weight.inputs['From Max'].default_value=.6;island_weight.inputs['To Min'].default_value=.15;island_weight.inputs['To Max'].default_value=1;links.new(islands.outputs['Fac'],island_weight.inputs['Value'])
            localized=nodes.new('ShaderNodeMath');localized.operation='MULTIPLY';links.new(fade.outputs['Result'],localized.inputs[0]);links.new(island_weight.outputs['Result'],localized.inputs[1]);links.new(localized.outputs[0],fine_mix.inputs[0])
            grain=nodes.new('ShaderNodeRGBToBW');links.new(fine.outputs['Color'],grain.inputs[0])
            marks=nodes.new('ShaderNodeValToRGB');marks.color_ramp.interpolation='CONSTANT';r=marks.color_ramp;r.elements[0].position=CFG['grain_quantiles'][0];r.elements[0].color=(.55,.55,.55,1);r.elements[1].position=CFG['grain_quantiles'][2];r.elements[1].color=(1.3,1.3,1.3,1);r.elements.new(CFG['grain_quantiles'][1]).color=(.92,.92,.92,1);links.new(grain.outputs[0],marks.inputs[0]);links.new(marks.outputs[0],fine_mix.inputs[2])
            granular=nodes.new('ShaderNodeBump');granular.inputs['Strength'].default_value=.10;granular.inputs['Distance'].default_value=.015;links.new(grain.outputs[0],granular.inputs['Height']);links.new(granular.outputs['Normal'],bsdf.inputs['Normal'])
        if name in ['red_ash','crater_ash']:
            depth=nodes.new('ShaderNodeAttribute');depth.attribute_name='soil_depth'
            earth=nodes.new('ShaderNodeMixRGB');earth.blend_type='MULTIPLY';earth.inputs[0].default_value=1;earth.inputs[2].default_value=(.62,.62,.62,1);links.new(fine_mix.outputs[0],earth.inputs[1])
            soil=nodes.new('ShaderNodeMixRGB');links.new(depth.outputs['Fac'],soil.inputs[0]);links.new(fine_mix.outputs[0],soil.inputs[1]);links.new(earth.outputs[0],soil.inputs[2]);links.new(soil.outputs[0],bsdf.inputs['Base Color'])
        if name in ['dry_basalt','wet_basalt']:
            brightness=nodes.new('ShaderNodeRGBToBW');links.new(tex.outputs['Color'],brightness.inputs[0])
            pale=nodes.new('ShaderNodeMath');pale.operation='GREATER_THAN';pale.inputs[1].default_value=CFG['basalt_surface']['mark_min_luma'];links.new(brightness.outputs[0],pale.inputs[0])
            edge=nodes.new('ShaderNodeAttribute');edge.attribute_name='edge_weight';edgecut=nodes.new('ShaderNodeMath');edgecut.operation='LESS_THAN';edgecut.inputs[1].default_value=.83;links.new(edge.outputs['Fac'],edgecut.inputs[0])
            mask=nodes.new('ShaderNodeMath');mask.operation='MULTIPLY';links.new(pale.outputs[0],mask.inputs[0]);links.new(edgecut.outputs[0],mask.inputs[1])
            # Restrain broad weathering bands; spare only sparse, mostly
            # vertical warm mineral islands instead of every warm-colored band.
            channels=nodes.new('ShaderNodeSeparateXYZ');links.new(tex.outputs['Color'],channels.inputs[0])
            red_limit=nodes.new('ShaderNodeMath');red_limit.operation='MULTIPLY';red_limit.inputs[1].default_value=CFG['basalt_surface']['warm_b_to_r'];links.new(channels.outputs['X'],red_limit.inputs[0])
            warm=nodes.new('ShaderNodeMath');warm.operation='LESS_THAN';links.new(channels.outputs['Z'],warm.inputs[0]);links.new(red_limit.outputs[0],warm.inputs[1])
            position=nodes.new('ShaderNodeNewGeometry');stretch=nodes.new('ShaderNodeVectorMath');stretch.operation='MULTIPLY';stretch.inputs[1].default_value=tuple(CFG['basalt_surface']['cluster_axes']);links.new(position.outputs['Position'],stretch.inputs[0])
            mineral=nodes.new('ShaderNodeTexNoise');mineral.name='vertical_mineral_clusters';mineral.inputs['Scale'].default_value=1;mineral.inputs['Detail'].default_value=0;links.new(stretch.outputs[0],mineral.inputs[0])
            islands=nodes.new('ShaderNodeMath');islands.operation='GREATER_THAN';islands.inputs[1].default_value=CFG['basalt_surface']['cluster_threshold'];links.new(mineral.outputs['Fac'],islands.inputs[0])
            selected=nodes.new('ShaderNodeMath');selected.operation='MULTIPLY';links.new(warm.outputs[0],selected.inputs[0]);links.new(islands.outputs[0],selected.inputs[1])
            distance=nodes.new('ShaderNodeCameraData');mineral_fade=nodes.new('ShaderNodeMapRange');mineral_fade.clamp=True;mineral_fade.inputs['From Min'].default_value=12;mineral_fade.inputs['From Max'].default_value=45;mineral_fade.inputs['To Min'].default_value=1;mineral_fade.inputs['To Max'].default_value=0;links.new(distance.outputs['View Distance'],mineral_fade.inputs['Value'])
            spared=nodes.new('ShaderNodeMath');spared.operation='MULTIPLY';links.new(selected.outputs[0],spared.inputs[0]);links.new(mineral_fade.outputs[0],spared.inputs[1])
            quiet=nodes.new('ShaderNodeMath');quiet.operation='SUBTRACT';quiet.inputs[0].default_value=1;links.new(spared.outputs[0],quiet.inputs[1])
            quiet_mask=nodes.new('ShaderNodeMath');quiet_mask.operation='MULTIPLY';links.new(mask.outputs[0],quiet_mask.inputs[0]);links.new(quiet.outputs[0],quiet_mask.inputs[1])
            restrained=nodes.new('ShaderNodeMixRGB');restrained.name='quiet_sidewall_marks';restrained.inputs[2].default_value=(*CFG['basalt_surface']['restrained_color'],1)
            restraint=nodes.new('ShaderNodeMath');restraint.name='sidewall_mark_restraint';restraint.operation='MULTIPLY';restraint.inputs[1].default_value=CFG['basalt_surface']['restraint'];links.new(quiet_mask.outputs[0],restraint.inputs[0]);links.new(restraint.outputs[0],restrained.inputs[0]);links.new(fine_mix.outputs[0],restrained.inputs[1]);links.new(restrained.outputs[0],bsdf.inputs['Base Color'])
        if name in ['dry_basalt','wet_basalt']:
            exposed=nodes.new('ShaderNodeAttribute');exposed.attribute_name='exposed_plane'
            lift=nodes.new('ShaderNodeMath');lift.operation='MULTIPLY_ADD';lift.inputs[1].default_value=1.20;lift.inputs[2].default_value=1;links.new(exposed.outputs['Fac'],lift.inputs[0])
            planes=nodes.new('ShaderNodeMixRGB');planes.blend_type='MULTIPLY';planes.inputs[0].default_value=1;links.new(restrained.outputs[0],planes.inputs[1]);links.new(lift.outputs[0],planes.inputs[2]);links.new(planes.outputs[0],bsdf.inputs['Base Color'])
        if name=='wet_basalt':
            wet=nodes.new('ShaderNodeAttribute');wet.attribute_name='wetness'
            wet_zone=nodes.new('ShaderNodeMapRange');wet_zone.clamp=True;wet_zone.inputs['From Min'].default_value=.05;wet_zone.inputs['From Max'].default_value=.5;wet_zone.inputs['To Min'].default_value=0;wet_zone.inputs['To Max'].default_value=1;links.new(wet.outputs['Fac'],wet_zone.inputs['Value'])
            dark=nodes.new('ShaderNodeMixRGB');dark.blend_type='MULTIPLY';dark.inputs[0].default_value=1;dark.inputs[2].default_value=(.30,.36,.46,1);links.new(planes.outputs[0],dark.inputs[1])
            wetmix=nodes.new('ShaderNodeMixRGB');links.new(wet_zone.outputs['Result'],wetmix.inputs[0]);links.new(planes.outputs[0],wetmix.inputs[1]);links.new(dark.outputs[0],wetmix.inputs[2]);links.new(wetmix.outputs[0],bsdf.inputs['Base Color'])
            response=nodes.new('ShaderNodeMapRange');response.inputs['From Min'].default_value=0;response.inputs['From Max'].default_value=1;response.inputs['To Min'].default_value=.94;response.inputs['To Max'].default_value=.10;links.new(wet_zone.outputs['Result'],response.inputs['Value']);links.new(response.outputs['Result'],bsdf.inputs['Roughness'])
            bsdf.inputs['Specular IOR Level'].default_value=.35
            height=nodes.new('ShaderNodeRGBToBW');links.new(fine.outputs['Color'],height.inputs[0])
            surface=nodes.new('ShaderNodeMapRange');surface.clamp=True;surface.inputs['From Min'].default_value=.04;surface.inputs['From Max'].default_value=.22;links.new(height.outputs[0],surface.inputs['Value'])
            amount=nodes.new('ShaderNodeMath');amount.operation='MULTIPLY';amount.inputs[1].default_value=.30;links.new(wet_zone.outputs['Result'],amount.inputs[0])
            wet_normal=nodes.new('ShaderNodeBump');wet_normal.inputs['Distance'].default_value=.018;links.new(amount.outputs[0],wet_normal.inputs['Strength']);links.new(surface.outputs['Result'],wet_normal.inputs['Height']);links.new(wet_normal.outputs['Normal'],bsdf.inputs['Normal'])
    mat['tile_metres'] = tile; mat['role'] = 'non_emissive_environment'
    return mat

mats = {
'dry_basalt': material('dry_basalt',(0,.5),rough=.94,tint=1.1,tile=6),
'wet_basalt': material('wet_basalt',(0,.5),rough=.12,tint=1.1,tile=6),
'red_ash': material('red_ash',(.5,.5),rough=1,tint=.82,tile=7),
'crater_ash': material('crater_ash',(0,0),rough=1,tint=.82,tile=7),
'hardy_scrub': material('hardy_scrub',color=(.15,.18,.025,1),rough=1,tile=1.2),
'seawater': material('seawater',color=(.006,.028,.060,1),rough=.24),
'foam': material('foam',color=(.43,.59,.64,1),rough=.9),
'foam_tip':material('foam_tip',color=(.65,.75,.80,1),rough=.9),
'edge_chips':material('edge_chips',color=(.30,.28,.23,1),rough=.88),
'edge_rim':material('edge_rim',color=(.57,.60,.68,1),rough=.88),
'salt_wet':material('salt_wet',color=(.14,.18,.22,1),rough=.10),
'dry_grass': material('dry_grass',color=(.45,.31,.07,1),rough=1),
'dry_grass_tip':material('dry_grass_tip',color=(.60,.45,.15,1),rough=1),
'dark_edge': material('dark_edge',color=(.018,.023,.032,1),rough=1),
'leaf_shadow':material('leaf_shadow',color=(.050,.065,.012,1),rough=1),
'leaf_middle':material('leaf_middle',color=(.13,.15,.025,1),rough=1),
'leaf_tip':material('leaf_tip',color=(.44,.34,.075,1),rough=1)
}
leaf_normal=mats['hardy_scrub'].node_tree.nodes.new('ShaderNodeNormal');leaf_normal.outputs[0].default_value=(0,0,1)
mats['hardy_scrub'].node_tree.links.new(leaf_normal.outputs[0],mats['hardy_scrub'].node_tree.nodes.get('Principled BSDF').inputs['Normal'])
water_nodes = mats['seawater'].node_tree.nodes
wl = mats['seawater'].node_tree.links

def water_node(kind, name):
    node = water_nodes.new(kind); node.name = name
    return node

def water_range(name, source, bounds, values=(0, 1)):
    node = water_node('ShaderNodeMapRange', name)
    node.clamp = True; node.interpolation_type = 'SMOOTHERSTEP'
    node.inputs['From Min'].default_value, node.inputs['From Max'].default_value = bounds
    node.inputs['To Min'].default_value, node.inputs['To Max'].default_value = values
    wl.new(source, node.inputs['Value'])
    return node

water_bsdf = water_nodes.get('Principled BSDF')
water_bsdf.inputs['IOR'].default_value = 1.333
water_bsdf.inputs['Specular IOR Level'].default_value = .22
coord = water_node('ShaderNodeTexCoord', 'water_coordinates')
wind = water_node('ShaderNodeVectorRotate', 'water_world_heading')
wind.rotation_type = 'AXIS_ANGLE'; wind.inputs['Axis'].default_value = (0, 0, 1)
wind.inputs['Angle'].default_value = math.radians(-CFG['crest_mask']['heading_rotation_degrees'])
wl.new(coord.outputs['Object'], wind.inputs['Vector'])
watercoords = water_node('ShaderNodeVectorMath', 'water_normal_metric_scale')
watercoords.operation = 'MULTIPLY'; watercoords.inputs[1].default_value = (.62, 1.2, 1)
wl.new(wind.outputs['Vector'], watercoords.inputs[0])
warp = water_node('ShaderNodeTexNoise', 'water_normal_warp')
warp.inputs['Scale'].default_value = .35; warp.inputs['Detail'].default_value = 0
wl.new(watercoords.outputs[0], warp.inputs['Vector'])
warp_amount = water_node('ShaderNodeVectorMath', 'water_normal_warp_amount')
warp_amount.operation = 'SCALE'; warp_amount.inputs[3].default_value = .65
wl.new(warp.outputs['Color'], warp_amount.inputs[0])
warped = water_node('ShaderNodeVectorMath', 'water_warped_position'); warped.operation = 'ADD'
wl.new(watercoords.outputs[0], warped.inputs[0]); wl.new(warp_amount.outputs[0], warped.inputs[1])
water_drift = water_node('ShaderNodeVectorMath', 'water_periodic_normal_drift'); water_drift.operation = 'ADD'
wl.new(warped.outputs[0], water_drift.inputs[0])
noise = water_node('ShaderNodeTexNoise', 'water_macro_normal_field'); noise.noise_dimensions = '4D'
noise.inputs['Scale'].default_value = CFG['water_loop']['normal_noise_scale']
noise.inputs['Detail'].default_value = CFG['water_loop']['normal_noise_detail']
noise.inputs['Roughness'].default_value = .55; noise.inputs['W'].default_value = .35
wl.new(water_drift.outputs[0], noise.inputs['Vector'])
wave = water_node('ShaderNodeTexWave', 'water_surface_wave')
wave.wave_type = 'BANDS'; wave.bands_direction = 'Y'; wave.wave_profile = 'SIN'
wave.inputs['Scale'].default_value = CFG['water_loop']['wave_scale']
wave.inputs['Distortion'].default_value = CFG['water_loop']['wave_distortion']
wave.inputs['Detail'].default_value = 1; wave.inputs['Detail Scale'].default_value = 1
wl.new(water_drift.outputs[0], wave.inputs['Vector'])
gate = water_range('wave_crest_gate', noise.outputs['Fac'], CFG['water_loop']['normal_gate_range'])
crests = water_node('ShaderNodeMath', 'masked_wave_crests'); crests.operation = 'MULTIPLY'
wl.new(wave.outputs['Fac'], crests.inputs[0]); wl.new(gate.outputs[0], crests.inputs[1])
height = water_node('ShaderNodeMixRGB', 'height_noise_crest_mix')
height.inputs[0].default_value = CFG['water_loop']['normal_height_mix']
wl.new(noise.outputs['Fac'], height.inputs[1]); wl.new(crests.outputs[0], height.inputs[2])
bump = water_node('ShaderNodeBump', 'water_periodic_bump')
bump.inputs['Strength'].default_value = CFG['water_loop']['bump_strength']
bump.inputs['Distance'].default_value = CFG['water_loop']['bump_distance_m']
wl.new(height.outputs[0], bump.inputs['Height']); wl.new(bump.outputs['Normal'], water_bsdf.inputs['Normal'])

# Stable authored color and crest maps share one fixed world heading and a
# small periodic drift. No camera-facing or painted moonlight path is used.
water_image = bpy.data.images.load(str(HERE / CFG['water_texture']['path']), check_existing=True)
water_image.name = 'pixel_water_albedo'; water_image.pack()
crest_image = bpy.data.images.load(str(HERE / CFG['crest_mask']['path']), check_existing=True)
crest_image.name = 'pixel_crest_control_mask'; crest_image.colorspace_settings.name = 'Non-Color'; crest_image.pack()
albedo_warp = water_node('ShaderNodeTexNoise', 'water_uv_world_warp')
albedo_warp.inputs['Scale'].default_value = CFG['water_texture']['world_uv_warp_scale']
albedo_warp.inputs['Detail'].default_value = 0; wl.new(wind.outputs['Vector'], albedo_warp.inputs['Vector'])
centered = water_node('ShaderNodeVectorMath', 'water_uv_centered_warp'); centered.operation = 'SUBTRACT'
centered.inputs[1].default_value = (.5, .5, .5); wl.new(albedo_warp.outputs['Color'], centered.inputs[0])
metres = water_node('ShaderNodeVectorMath', 'water_uv_warp_metres'); metres.operation = 'SCALE'
metres.inputs[3].default_value = CFG['water_texture']['world_uv_warp_m']; wl.new(centered.outputs[0], metres.inputs[0])
albedo_position = water_node('ShaderNodeVectorMath', 'water_uv_world_position'); albedo_position.operation = 'ADD'
wl.new(wind.outputs['Vector'], albedo_position.inputs[0]); wl.new(metres.outputs[0], albedo_position.inputs[1])
water_offset_nodes = []
def water_lookup(name, image, tile):
    uv = water_node('ShaderNodeVectorMath', name + '_world_uv'); uv.operation = 'SCALE'
    uv.inputs[3].default_value = 1 / tile; wl.new(albedo_position.outputs[0], uv.inputs[0])
    drift = water_node('ShaderNodeVectorMath', name + '_drift'); drift.operation = 'ADD'
    drift.inputs[1].default_value = (.014, 0, 0); wl.new(uv.outputs[0], drift.inputs[0]); water_offset_nodes.append(drift)
    texture = water_node('ShaderNodeTexImage', name); texture.image = image
    texture.interpolation = 'Closest'; texture.extension = 'REPEAT'; wl.new(drift.outputs[0], texture.inputs['Vector'])
    return texture
blue = [water_lookup('water_albedo_' + str(i), water_image, tile) for i, tile in enumerate(CFG['water_texture']['tile_metres'])]
crest_textures = [water_lookup('water_crest_' + str(i), crest_image, tile) for i, tile in enumerate(CFG['crest_mask']['tile_metres'])]
view = water_node('ShaderNodeCameraData', 'water_view_distance')
lod = water_range('water_albedo_lod', view.outputs['View Distance'], CFG['water_texture']['lod_distance_m'])
paint = water_node('ShaderNodeMixRGB', 'water_blue_detail')
wl.new(lod.outputs[0], paint.inputs[0]); wl.new(blue[0].outputs['Color'], paint.inputs[1]); wl.new(blue[1].outputs['Color'], paint.inputs[2])
quiet_blue = water_node('ShaderNodeMixRGB', 'water_quiet_blue_body')
quiet_blue.inputs[0].default_value = CFG['water_texture']['base_detail_weight']
quiet_blue.inputs[1].default_value = (.006, .024, .050, 1); wl.new(paint.outputs[0], quiet_blue.inputs[2])
far_fade = water_range('water_far_color_fade', view.outputs['View Distance'], CFG['water_texture']['far_albedo_fade_m'], (0, CFG['water_texture']['far_albedo_fade_max']))
far_color = water_node('ShaderNodeMixRGB', 'water_far_color')
wl.new(far_fade.outputs[0], far_color.inputs[0]); wl.new(quiet_blue.outputs[0], far_color.inputs[1]); far_color.inputs[2].default_value = (.006, .021, .04, 1)
crest_lod = water_range('water_crest_lod', view.outputs['View Distance'], CFG['crest_mask']['lod_distance_m'])
crest_mix = water_node('ShaderNodeMixRGB', 'water_crest_world_mix')
wl.new(crest_lod.outputs[0], crest_mix.inputs[0]); wl.new(crest_textures[0].outputs['Color'], crest_mix.inputs[1]); wl.new(crest_textures[1].outputs['Color'], crest_mix.inputs[2])
crest_value = water_node('ShaderNodeRGBToBW', 'water_crest_value'); wl.new(crest_mix.outputs[0], crest_value.inputs[0])
patches = water_range('reflection_patch_mask', crest_value.outputs[0], CFG['crest_mask']['reflection_gate'])
body_gate = water_range('water_pale_crest_gate', crest_value.outputs[0], CFG['crest_mask']['color_gate'])
body_fade = water_range('water_pale_crest_fade', view.outputs['View Distance'], CFG['crest_mask']['color_fade_m'], (1, 0))
body_amount = water_node('ShaderNodeMath', 'water_pale_crest_amount'); body_amount.operation = 'MULTIPLY'
wl.new(body_gate.outputs[0], body_amount.inputs[0]); wl.new(body_fade.outputs[0], body_amount.inputs[1])
body_weight = water_node('ShaderNodeMath', 'water_pale_crest_weight'); body_weight.operation = 'MULTIPLY'
body_weight.inputs[1].default_value = CFG['crest_mask']['pale_weight']; wl.new(body_amount.outputs[0], body_weight.inputs[0])
body_color = water_node('ShaderNodeMixRGB', 'water_body_with_pale_crests')
wl.new(body_weight.outputs[0], body_color.inputs[0]); wl.new(far_color.outputs[0], body_color.inputs[1]); body_color.inputs[2].default_value = (*CFG['crest_mask']['pale_color'], 1)
wl.new(body_color.outputs[0], water_bsdf.inputs['Base Color'])
matte_water = water_node('ShaderNodeBsdfDiffuse', 'water_diffuse_body'); wl.new(body_color.outputs[0], matte_water.inputs['Color'])

# Distant diffuse shading uses a calmer normal to avoid unresolved light/value
# pepper. The reflective lobe retains the actual periodic surface normal.
normal_fade = water_range('water_diffuse_normal_fade', view.outputs['View Distance'], CFG['water_loop']['diffuse_normal_fade_m'], (1, 0))
normal_inverse = water_node('ShaderNodeMath', 'water_diffuse_normal_inverse'); normal_inverse.operation = 'SUBTRACT'
normal_inverse.inputs[0].default_value = 1; wl.new(normal_fade.outputs[0], normal_inverse.inputs[1])
geometry = water_node('ShaderNodeNewGeometry', 'water_geometric_normal')
normal_near = water_node('ShaderNodeVectorMath', 'water_diffuse_near_normal'); normal_near.operation = 'SCALE'
wl.new(bump.outputs['Normal'], normal_near.inputs[0]); wl.new(normal_fade.outputs[0], normal_near.inputs[3])
normal_far = water_node('ShaderNodeVectorMath', 'water_diffuse_far_normal'); normal_far.operation = 'SCALE'
wl.new(geometry.outputs['Normal'], normal_far.inputs[0]); wl.new(normal_inverse.outputs[0], normal_far.inputs[3])
normal_sum = water_node('ShaderNodeVectorMath', 'water_diffuse_normal_sum'); normal_sum.operation = 'ADD'
wl.new(normal_near.outputs[0], normal_sum.inputs[0]); wl.new(normal_far.outputs[0], normal_sum.inputs[1])
normal_final = water_node('ShaderNodeVectorMath', 'water_diffuse_normal'); normal_final.operation = 'NORMALIZE'
wl.new(normal_sum.outputs[0], normal_final.inputs[0]); wl.new(normal_final.outputs[0], matte_water.inputs['Normal'])
roughness = water_range('water_base_roughness', noise.outputs['Fac'], (0, 1), CFG['water_loop']['roughness_range'])
far_rough = water_node('ShaderNodeMath', 'water_far_roughness'); far_rough.operation = 'MULTIPLY'
far_rough.inputs[1].default_value = CFG['water_loop']['far_roughness_add']; wl.new(lod.outputs[0], far_rough.inputs[0])
total_rough = water_node('ShaderNodeMath', 'water_total_roughness'); total_rough.operation = 'ADD'
wl.new(roughness.outputs[0], total_rough.inputs[0]); wl.new(far_rough.outputs[0], total_rough.inputs[1]); wl.new(total_rough.outputs[0], water_bsdf.inputs['Roughness'])
breakup_axes = water_node('ShaderNodeVectorMath', 'reflection_breakup_axes'); breakup_axes.operation = 'MULTIPLY'
breakup_axes.inputs[1].default_value = (1, 2.5, 1); wl.new(albedo_position.outputs[0], breakup_axes.inputs[0])
breakup_noise = water_node('ShaderNodeTexNoise', 'reflection_breakup_field')
breakup_noise.inputs['Scale'].default_value = CFG['water_loop']['reflection_breakup_scale']; breakup_noise.inputs['Detail'].default_value = 0; wl.new(breakup_axes.outputs[0], breakup_noise.inputs[0])
breakup_cut = water_node('ShaderNodeMath', 'reflection_breakup_gate'); breakup_cut.operation = 'GREATER_THAN'
breakup_cut.inputs[1].default_value = CFG['water_loop']['reflection_breakup_threshold']; wl.new(breakup_noise.outputs['Fac'], breakup_cut.inputs[0])
reflection_groups = water_node('ShaderNodeMath', 'broken_reflection_groups'); reflection_groups.operation = 'MULTIPLY'
wl.new(patches.outputs[0], reflection_groups.inputs[0]); wl.new(breakup_cut.outputs[0], reflection_groups.inputs[1])
watermix = water_node('ShaderNodeMixShader', 'water_diffuse_reflection_mix')
wl.new(reflection_groups.outputs[0], watermix.inputs[0]); wl.new(matte_water.outputs[0], watermix.inputs[1]); wl.new(water_bsdf.outputs[0], watermix.inputs[2]); wl.new(watermix.outputs[0], water_nodes.get('Material Output').inputs[0])


def uv_mesh(ob, tile):
    me=ob.data; layer=me.uv_layers.new(name='stable_metric_uv')
    for poly in me.polygons:
        axis=max(range(3),key=lambda i:abs(poly.normal[i])); axes=[i for i in range(3) if i!=axis]
        for li in poly.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co
            layer.data[li].uv=(co[axes[0]]/tile,co[axes[1]]/tile)

def rock_attributes(ob,mat):
    me=ob.data
    if mat.name in ['dry_basalt','wet_basalt']:
        edge=me.attributes.new('edge_weight','FLOAT','POINT');zs=[v.co.z for v in me.vertices];lo=min(zs);span=max(zs)-lo
        for v,d in zip(me.vertices,edge.data):d.value=0 if span<.001 else max(0,min(1,(v.co.z-lo)/span))
    if mat.name=='wet_basalt':
        datum=35 if min(v.co.z for v in me.vertices)>30 else 0;wet=me.attributes.new('wetness','FLOAT','POINT')
        for v,d in zip(me.vertices,wet.data):d.value=max(0,min(1,(datum+1.65+.15*math.sin(v.co.x*3+v.co.y*2)-v.co.z)/.35))
        ob['wet_datum']=datum

def mesh(name,verts,faces,mat,col='STUDY_GEOMETRY'):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me)
    if bm.faces and all(edge.is_manifold for edge in bm.edges) and bm.calc_volume(signed=True)<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(me);me.update()
    bm.free()
    ob=bpy.data.objects.new(name,me);collections[col].objects.link(ob);ob.data.materials.append(mat)
    uv_mesh(ob,mat.get('tile_metres',9))
    rock_attributes(ob,mat)
    return ob

outline=bpy.data.materials.new('thin_camera_silhouette');outline.use_nodes=True
on=outline.node_tree.nodes;on.clear();ol=outline.node_tree.links
geo=on.new('ShaderNodeNewGeometry');trans=on.new('ShaderNodeBsdfTransparent');black=on.new('ShaderNodeBsdfDiffuse');black.inputs['Color'].default_value=(.008,.010,.016,1)
mix=on.new('ShaderNodeMixShader');ol.new(geo.outputs['Backfacing'],mix.inputs[0]);ol.new(trans.outputs[0],mix.inputs[1]);ol.new(black.outputs[0],mix.inputs[2]);output=on.new('ShaderNodeOutputMaterial');ol.new(mix.outputs[0],output.inputs[0]);outline['role']='non_emissive_environment'
def silhouette(ob,thickness=.025):
    hull=bpy.data.objects.new(ob.name+'_outline',ob.data.copy());ob.users_collection[0].objects.link(hull);hull.data.materials.clear();hull.data.materials.append(outline)
    center=sum((v.co for v in hull.data.vertices),Vector())/len(hull.data.vertices)
    for v in hull.data.vertices:
        delta=v.co-center
        if delta.length:v.co+=delta.normalized()*thickness
    hull.parent=ob;hull['outline_shell']=True;hull.visible_shadow=False;hull.visible_diffuse=False;hull.visible_glossy=False;hull.visible_transmission=False
    return hull

def refresh_silhouette(ob,thickness=.025):
    center=sum((v.co for v in ob.data.vertices),Vector())/len(ob.data.vertices)
    for child in ob.children:
        if not child.get('outline_shell'):continue
        for actual,shell in zip(ob.data.vertices,child.data.vertices):
            delta=actual.co-center;shell.co=actual.co+(delta.normalized()*thickness if delta.length else Vector())
        child.data.update()

def rock(name, center, radius, height, mat, sides=6):
    x,y,z=center;angle=rng.uniform(0,2*math.pi)
    corners=[Vector((math.cos(angle+i*2*math.pi/sides+rng.uniform(-.13,.13))*radius*rng.uniform(.72,1.16),math.sin(angle+i*2*math.pi/sides+rng.uniform(-.13,.13))*radius*rng.uniform(.72,1.16),0)) for i in range(sides)]
    notch_count=rng.choices([0,1,2],weights=[.32,.60,.08])[0]
    notch_edges=set(rng.sample(range(sides),notch_count));plan=[];crown_breaks=[]
    for i,a in enumerate(corners):
        plan.append(a)
        if i in notch_edges:
            b=corners[(i+1)%sides];mid=a.lerp(b,.45);inside=-mid.normalized()*radius*rng.uniform(.045,.095)
            plan.append(a.lerp(b,.22));crown_breaks.extend([len(plan),len(plan)+1]);plan.append(mid+inside);plan.append(a.lerp(b,.72))
    n=len(plan);variation_key=sum(map(ord,name.replace('dry_basalt','basalt').replace('wet_basalt','basalt')))
    segments=2 if height<2 or variation_key%4==0 else 3
    boundaries=[0.,rng.uniform(.20,.39),rng.uniform(.59,.79),1.] if segments==3 else [0.,rng.uniform(.24,.74),1.]
    gap=rng.uniform(.025,.065);lean=Vector((height*rng.uniform(-.09,.12),height*rng.uniform(-.06,.09),0));slope=Vector((rng.uniform(-.16,.16),rng.uniform(-.12,.12),0));vertices=[]
    for segment in range(segments):
        rotation=0 if segment==0 else rng.uniform(-.16,.16)
        shift=Vector((rng.uniform(-.14,.14)*radius,rng.uniform(-.13,.13)*radius,0)) if segment else Vector()
        taper=rng.uniform(.87,1.04)
        for top in [False,True]:
            fraction=boundaries[segment+int(top)]
            for i,point in enumerate(plan):
                xy=Vector((point.x*math.cos(rotation)-point.y*math.sin(rotation),point.x*math.sin(rotation)+point.y*math.cos(rotation),0))*taper+shift+lean*fraction
                if not top and segment==0:zz=z+rng.uniform(-.02,.02)*radius
                elif top and segment==segments-1:
                    zz=z+height+rng.uniform(-.065,.065)*radius
                    if i in crown_breaks:zz-=radius*rng.uniform(.055,.12);xy*=rng.uniform(.96,.995)
                else:zz=z+height*fraction+slope.dot(xy)+(gap if not top else 0)
                vertices.append((x+xy.x,y+xy.y,zz))
    # Cap remains face1 so close-up/geometry inspection addresses the actual crown.
    faces=[tuple(range(n-1,-1,-1)),tuple(range((segments*2-1)*n,segments*2*n))];exposed_faces=[1]
    for segment in range(segments):
        low=segment*2*n;high=low+n
        if segment:faces.append(tuple(range(low+n-1,low-1,-1)))
        if segment<segments-1:exposed_faces.append(len(faces));faces.append(tuple(range(high,high+n)))
        for i in range(n):faces.append((low+i,low+(i+1)%n,high+(i+1)%n,high+i))
    ob=mesh(name,vertices,faces,mat)
    exposed=ob.data.attributes.new('exposed_plane','FLOAT','FACE')
    for i,d in enumerate(exposed.data):d.value=1 if i in exposed_faces else 0
    attribute=ob.data.attributes.get('edge_weight')
    if attribute:
        for i,d in enumerate(attribute.data):d.value=1 if (i//n)%2 else 0
    bevel=ob.modifiers.new('chipped_edge_planes','BEVEL');bevel.width=min(.025,radius*.02);bevel.segments=1
    ob['column_rock']=True;ob['rock_radius']=radius
    if radius>.65:silhouette(ob)
    return ob

def angular_rock(name,center,scale,mat,col='STUDY_GEOMETRY'):
    bm=bmesh.new()
    for i in range(18):
        direction=Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-1,1))).normalized()
        bm.verts.new(tuple(center[k]+direction[k]*scale[k]*rng.uniform(.82,1.15) for k in range(3)))
    bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
    data=bpy.data.meshes.new(name);bm.to_mesh(data);bm.free();data.update()
    ob=bpy.data.objects.new(name,data);collections[col].objects.link(ob);data.materials.append(mat);uv_mesh(ob,mat.get('tile_metres',6));rock_attributes(ob,mat)
    if max(scale)>.25:silhouette(ob,.012)
    return ob

# A representative local material bay; all measured guides stay separate.
mesh('terrace_100x60_at_35m',[(-50,6,35),(50,6,35),(50,66,35),(-50,66,35)],[(0,1,2,3)],mats['red_ash'])
mesh('solid_coastal_core',[(-50,6,0),(50,6,0),(50,66,0),(-50,66,0),(-50,6,35),(50,6,35),(50,66,35),(-50,66,35)],[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mats['dry_basalt'])
for i in range(35):
    x=-48.5+i*2.85+rng.uniform(-.25,.25);front=rng.uniform(-3.0,3.0)
    radius=rng.uniform(1.4,2.5)
    levels=[0.,rng.uniform(6,11),rng.uniform(16,23),rng.uniform(27,31),35.]
    for row,(z,top) in enumerate(zip(levels,levels[1:])):
        ob=rock(f'basalt_column_{i:02}_{row}',(x+rng.uniform(-.8,.8),front+[-5.,-1.,2.,4.5][row]+rng.uniform(-1.,1.),z),radius*rng.uniform(.9,1.2),top-z+(.12 if row<3 else -.32),mats['wet_basalt'] if row==0 else mats['dry_basalt'])
        for v in ob.data.vertices:
            v.co.z=min(34.94-i*.009,max(0.,v.co.z));v.co.x=min(50.,max(-50.,v.co.x))
        ob.data.update();refresh_silhouette(ob)
for i in range(11):
    level=[7.5,17.,25.5][i%3]
    angular_rock(f'fractured_shelf_{i:02}',(rng.uniform(-47,47),[-6.,-2.,1.][i%3],level),(rng.uniform(2.2,4.),rng.uniform(2.,3.5),rng.uniform(1.3,2.3)),mats['dry_basalt'])
for i in range(6):
    cx=-43+i*17+rng.uniform(-2,2);cy=rng.uniform(-1.5,.5);cz=rng.uniform(12,24)
    w=rng.uniform(3.0,4.5);d=rng.uniform(3,4)
    plan=[(-w,-d),(-w*.6,-d*1.2),(w*.7,-d),(w,d*.6),(w*.3,d),(-w*.8,d*.8)]
    vertices=[(cx+x,cy+y,.05) for x,y in plan]+[(cx+x*.85,cy+y*.85,cz+rng.uniform(-.45,.45)) for x,y in plan]
    faces=[tuple(range(5,-1,-1)),tuple(range(6,12))]+[(j,(j+1)%6,(j+1)%6+6,j+6) for j in range(6)]
    ob=mesh(f'grounded_buttress_{i:02}',vertices,faces,mats['dry_basalt']);silhouette(ob,.04)
for i,cx in enumerate([-31.,-3.,27.]):
    w=[7.5,8.5,6.5][i];h=[12.,8.5,15.][i];front=-12+rng.uniform(-1,1)
    xs=[-w,-w*.55,-w*.15,w*.35,w];vertices=[]
    for section,x in enumerate(xs):
        stagger=rng.uniform(-.65,.65);rise=rng.uniform(-.35,.35)
        profile=[(front+stagger,-.6),(front+.8+stagger,h*.45+rise),(front+5.+stagger,h*.48+rise),(front+6.5+stagger,h+rise),(6.,h+.4+rise),(6.,-.6)]
        vertices.extend((cx+x,y,z) for y,z in profile)
    faces=[tuple(range(5,-1,-1)),tuple(range(24,30))]
    for section in range(4):
        for j in range(6):faces.append((section*6+j,section*6+(j+1)%6,(section+1)*6+(j+1)%6,(section+1)*6+j))
    ob=mesh(f'grounded_receding_bench_{i}',vertices,faces,mats['dry_basalt']);silhouette(ob,.035)
    tree=BVHTree.FromPolygons([Vector(v) for v in vertices],faces)
    for chip in range(14):
        x=cx+rng.uniform(-w*.9,w*.9);y=rng.uniform(front+1,4.)
        hit,normal,face,distance=tree.ray_cast(Vector((x,y,100)),Vector((0,0,-1)))
        if hit is not None and hit.z>1:
            angular_rock(f'bench_loose_rubble_{i}_{chip}',(x,y,hit.z+.05),(rng.uniform(.15,.4),rng.uniform(.12,.35),rng.uniform(.12,.3)),mats['dry_basalt'])
for i in range(54):
    x=rng.uniform(-48,48); y=rng.uniform(3,47)
    if -11<x<11 and y<16:continue
    angular_rock(f'terrace_rubble_{i:02}',(x,y,35.15),(rng.uniform(.2,.7),rng.uniform(.2,.6),rng.uniform(.15,.5)),mats['dry_basalt'])
def shrub(name,x,y,z,scale=1.):
    vertices=[];faces=[];tones=[]
    for leaf in range(380):
        a=rng.uniform(0,2*math.pi);rad=.34*math.sqrt(rng.random())*scale
        cx=x+math.cos(a)*rad;cy=y+math.sin(a)*rad
        crown=math.sqrt(max(0,1-(rad/(.36*scale))**2))*.29*scale
        cz=z+.035*scale+crown*rng.uniform(.55,1.)
        leaf_a=rng.uniform(0,2*math.pi);length=rng.uniform(.024,.041)*scale;width=length*.80;k=len(vertices)
        for j in range(6):
            theta=j*2*math.pi/6;dx=math.cos(theta)*length;dy=math.sin(theta)*width
            vertices.append((cx+dx*math.cos(leaf_a)-dy*math.sin(leaf_a),cy+dx*math.sin(leaf_a)+dy*math.cos(leaf_a),cz+math.cos(theta)*length*.30))
        faces.append(tuple(range(k,k+6)));tones.append(2 if cz>z+.16*scale and leaf%2==0 else (1 if leaf%4 else 0))
    for tuft in range(5):
        a=tuft*2*math.pi/5;cx=x+math.cos(a)*.35*scale;cy=y+math.sin(a)*.35*scale
        for blade in range(4):
            direction=a+(blade-1.5)*.32;dx=math.cos(direction);dy=math.sin(direction);k=len(vertices);h=rng.uniform(.16,.30)*scale;w=.009*scale
            vertices.extend([(cx-dy*w,cy+dx*w,z),(cx+dy*w,cy-dx*w,z),(cx+dx*h*.45+dy*w*.55,cy+dy*h*.45-dx*w*.55,z+h*.65),(cx+dx*h*.45-dy*w*.55,cy+dy*h*.45+dx*w*.55,z+h*.65),(cx+dx*h*.85,cy+dy*h*.85,z+h)])
            faces.extend([(k,k+1,k+2,k+3),(k+3,k+2,k+4)]);tones.extend([3,4 if blade%3==0 else 3])
    ob=mesh(name,vertices,faces,mats['leaf_shadow'])
    for key in ['leaf_middle','leaf_tip','dry_grass','dry_grass_tip']:ob.data.materials.append(mats[key])
    for poly,tone in zip(ob.data.polygons,tones):poly.material_index=tone
    return ob
for i in range(60):
    x=rng.uniform(-48,48);y=rng.uniform(3,43)
    if -11<x<11 and y<16:continue
    shrub(f'scrub_{i:02}',x,y,35,scale=rng.uniform(1.,1.7))
for i in range(85):
    ob=angular_rock(f'coast_talus_{i:02}',(rng.uniform(-50,50),rng.uniform(-11,-5),.5),(rng.uniform(.8,3.5),rng.uniform(.6,2.5),rng.uniform(.5,2)),mats['wet_basalt'])
    dz=-.25-min(v.co.z for v in ob.data.vertices)
    for v in ob.data.vertices:v.co.z+=dz
    for v,d in zip(ob.data.vertices,ob.data.attributes['wetness'].data):d.value=max(0,min(1,(1.65+.15*math.sin(v.co.x*3+v.co.y*2)-v.co.z)/.35))
    ob.data.update();refresh_silhouette(ob,.012)
mesh('sea_at_zero',[(-1000,-1000,0),(1000,-1000,0),(1000,1000,0),(-1000,1000,0)],[(0,1,2,3)],mats['seawater'])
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
        for j in range(7):
            ob=rock(f'sample_{name}_{j}',(x+[-3.0,-1.9,-.6,.7,1.9,3.0,4.1][j],y+rng.uniform(-.6,.6),35),[1.15,1.3,1.1,1.25,1.15,1.3,1.1][j],[3.1,3.7,2.9,4.1,3.2,3.9,3.1][j],mats['dry_basalt'])
            dz=35-min(v.co.z for v in ob.data.vertices)-.03
            for v in ob.data.vertices:v.co.z+=dz
            refresh_silhouette(ob)
            if name=='wet_basalt':
                wet_index=len(ob.data.materials);ob.data.materials.append(mats['wet_basalt'])
                for poly in ob.data.polygons:
                    if poly.material_index==0:poly.material_index=wet_index
                wet=ob.data.attributes.new('wetness','FLOAT','POINT')
                for v,d in zip(ob.data.vertices,wet.data):d.value=max(0,min(1,(36.65+.15*math.sin(v.co.x*3+v.co.y*2)-v.co.z)/.35))
                ob['wet_datum']=35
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
    elif name=='red_ash':
        for j in range(14):samples.append(angular_rock(f'sample_ash_stone_{j}',(x+rng.uniform(-2.5,2.5),y+rng.uniform(-2,2),35.1),(rng.uniform(.12,.35),rng.uniform(.10,.25),rng.uniform(.08,.22)),mats['dry_basalt']))
    if name in ['red_ash','crater_ash']:
        centers=[(x+rng.uniform(-2.3,2.3),y+rng.uniform(-1.8,1.8)) for _ in range(9)]
        for j in range(75):
            gx,gy=centers[j%len(centers)] if j%4 else (x+rng.uniform(-2.5,2.5),y+rng.uniform(-2,2))
            samples.append(angular_rock(f'sample_{name}_microstone_{j}',(gx+rng.uniform(-.48,.48),gy+rng.uniform(-.38,.38),35.025),(rng.uniform(.025,.07),rng.uniform(.02,.06),rng.uniform(.02,.06)),mats['dry_basalt']))
    if name=='crater_ash':
        for j in range(15):samples.append(angular_rock(f'sample_talus_{j}',(x+rng.uniform(-2,2),y+rng.uniform(-2,2),35.1),(rng.uniform(.15,.4),rng.uniform(.15,.4),rng.uniform(.1,.25)),mats['dry_basalt']))
    for ob in list(samples[before:]):
        samples.extend(list(ob.children))
    for ob in samples[before:]:ob['sample_material']=name;move_to(ob,'MATERIAL_SAMPLES')

def shallow_ash_patch(name,cx,cy,mat,col='MATERIAL_SAMPLES',sample=None):
    count=128;size=8.;step=size/count;vertices=[];depths=[]
    paths=[([(-2.,-.9),(-1.65,-.65),(-1.3,-.2)],.09),([(.6,.3),(1.0,.48),(1.3,.85)],.10),([(-.4,1.7),(0.,1.9),(.4,1.8)],.08)]
    for j in range(count+1):
        for i in range(count+1):
            x=-size/2+i*step;y=-size/2+j*step;depth=0.
            for points,width in paths:
                p=Vector((x,y))
                for aa,bb in zip(points,points[1:]):
                    a=Vector(aa);b=Vector(bb);ab=b-a;t=max(0,min(1,(p-a).dot(ab)/ab.length_squared));distance=(p-(a+ab*t)).length
                    depth=max(depth,max(0,1-distance/(width/2)))
            feather=min(1,max(0,(size/2-max(abs(x),abs(y)))/.6))
            z=35+feather*(.04-.025*depth)
            vertices.append((cx+x,cy+y,z));depths.append(depth)
    faces=[]
    for j in range(count):
        for i in range(count):
            k=j*(count+1)+i;faces.append((k,k+1,k+count+2,k+count+1))
    ob=mesh(name,vertices,faces,mat,col);attribute=ob.data.attributes.new('soil_depth','FLOAT','POINT')
    for value,d in zip(depths,attribute.data):d.value=value
    ob['surface_detail']=True
    if sample:ob['sample_material']=sample
    return ob
shallow_ash_patch('sample_red_ash_shallow_rills',-4.5,90,mats['red_ash'],sample='red_ash')
shallow_ash_patch('sample_crater_ash_shallow_rills',4.5,90,mats['crater_ash'],sample='crater_ash')
shallow_ash_patch('cast_ground_shallow_rills',0,12,mats['red_ash'],'STUDY_GEOMETRY')
for ob in list(collections['MATERIAL_SAMPLES'].objects):
    if ob.name.startswith(('sample_ash_stone_','sample_red_ash_microstone_','sample_crater_ash_microstone_','sample_talus_')) and not ob.get('outline_shell'):
        for v in ob.data.vertices:v.co.z+=.03
        ob.data.update();refresh_silhouette(ob,.012)

# Small volumetric edge flakes are located from final grounded/clipped mesh edges.
for index,ob in enumerate([o for o in list(scene.objects) if o.get('column_rock')]):
    cap=ob.data.polygons[1];ids=list(cap.vertices);radius=ob['rock_radius']
    center=sum((ob.data.vertices[j].co for j in ids),Vector())/len(ids)
    for pick in [index%len(ids),(index+2)%len(ids),(index+4)%len(ids)]:
        a=ob.data.vertices[ids[pick]].co;b=ob.data.vertices[ids[(pick+1)%len(ids)]].co
        p=a.lerp(b,.16);q=a.lerp(b,.40);inside=(center-(p+q)/2);inside.z=0
        if inside.length:inside=inside.normalized()*min(.13*radius,.16)
        top=[p+Vector((0,0,.012)),q+Vector((0,0,.012)),q+inside+Vector((0,0,.018)),p+inside*.75+Vector((0,0,.018))]
        vertices=[tuple(v-Vector((0,0,.018))) for v in top]+[tuple(v) for v in top]
        faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        chip=mesh(ob.name+f'_edge_flake_{pick}',vertices,faces,mats['edge_rim'] if pick==index%len(ids) else mats['edge_chips'],ob.users_collection[0].name);chip.parent=ob;chip['surface_detail']=True
        if ob.get('sample_material'):chip['sample_material']=ob['sample_material']

def solid_tree(objects):
    vertices=[];faces=[]
    for ob in objects:
        offset=len(vertices);vertices.extend(ob.matrix_world@v.co for v in ob.data.vertices)
        faces.extend(tuple(offset+i for i in p.vertices) for p in ob.data.polygons)
    return BVHTree.FromPolygons(vertices,faces)

def actual_waterline(ob,datum):
    points=[]
    for edge in ob.data.edges:
        a=ob.matrix_world@ob.data.vertices[edge.vertices[0]].co;b=ob.matrix_world@ob.data.vertices[edge.vertices[1]].co
        if (a.z-datum)*(b.z-datum)<=0 and abs(a.z-b.z)>1e-7:
            p=a.lerp(b,(datum-a.z)/(b.z-a.z));points.append(p)
    unique={tuple(round(v,5) for v in p):p for p in points};points=list(unique.values())
    if len(points)<3:return []
    center=sum(points,Vector())/len(points)
    return sorted(points,key=lambda p:math.atan2(p.y-center.y,p.x-center.x))

def contact_foam(objects,datum,col,sample=False):
    tree=solid_tree(objects);count=0
    coords=[ob.matrix_world@v.co for ob in objects for v in ob.data.vertices]
    xmin=max(-52,min(v.x for v in coords));xmax=min(52,max(v.x for v in coords))
    if sample:xmin=min(v.x for v in coords)-.1;xmax=max(v.x for v in coords)+.1
    ymin=min(v.y for v in coords)-5;step=.045 if sample else .22
    spans=[];cursor=xmin
    while cursor<xmax:
        length=rng.uniform(.10,.46) if sample else rng.uniform(.6,2.5)
        spans.append((cursor,cursor+length));cursor+=length+(rng.uniform(.10,.38) if sample else rng.uniform(.6,2.2))
    def hit_at(x):
        p,n,face,d=tree.ray_cast(Vector((x,ymin,datum+.035)),Vector((0,1,0)))
        return p
    for start,end in spans:
        x=start
        while x+step*.5<min(end,xmax):
            stride=step*rng.uniform(.55,1.5)
            if rng.random()<.22:x+=stride;continue
            a=hit_at(x);b=hit_at(min(end,x+stride))
            if a is not None and b is not None and (b-a).length<(1.0 if sample else 2.8):
                width=rng.uniform(.035,.13) if sample else rng.uniform(.20,.70)
                tangent=b-a;tangent.z=0
                outward=Vector((tangent.y,-tangent.x,0)).normalized()
                a+=outward*.018;b+=outward*.018
                cut=rng.uniform(.35,.85)
                points=[a,b,b+outward*width*cut,a.lerp(b,rng.uniform(.45,.8))+outward*width,a.lerp(b,.15)+outward*width*rng.uniform(.40,.85),a+outward*width*.25]
                # A monotone boundary in the shoreline tangent frame cannot
                # cross itself on a steep shore segment. Reverse for up normals.
                corners=[(p.x,p.y,datum+.045) for p in points]
                foam=mesh(f'contact_surf_{col}_{count:03}',corners,[tuple(range(5,-1,-1))],mats['foam_tip'] if count%3!=1 else mats['foam'],col);foam['water_contact']=True
                if sample:foam['sample_material']='wet_basalt'
                if rng.random()<.30:
                    for fleck in range(rng.randint(1,4)):
                        fx=a.x+rng.uniform(-stride,stride);fy=a.y-width*rng.uniform(.25,1.8);w=width*rng.uniform(.12,.32)
                        bubble=mesh(f'contact_froth_{col}_{count}_{fleck}',[(fx-w,fy,datum+.055),(fx+w,fy,datum+.055),(fx+w*.45,fy+w*.7,datum+.055),(fx-w*.6,fy+w*.5,datum+.055)],[(0,1,2,3)],mats['foam_tip'] if fleck%2 else mats['foam'],col);bubble['water_contact']=True
                        if sample:bubble['sample_material']='wet_basalt'
                if rng.random()<.11:
                    fx=a.x+rng.uniform(-stride*.3,stride*.3);fy=a.y+.012
                    h=rng.uniform(.05,.18) if sample else rng.uniform(.08,.35);w=h*rng.uniform(.10,.25)
                    splash=mesh(f'broken_contact_splash_{col}_{count}',[(fx-w,fy,datum+.02),(fx+w,fy,datum+.02),(fx+w*.3,fy+.01,datum+h),(fx-w*.2,fy+.015,datum+h*.65)],[(0,1,2),(0,2,3)],mats['foam_tip'],col);splash['water_splash']=True
                    if sample:splash['sample_material']='wet_basalt'
                count+=1
            x+=stride
    return count

for ob in [o for o in list(scene.objects) if o.get('column_rock') and o.get('sample_material')=='wet_basalt']:
    tree=BVHTree.FromPolygons([v.co.copy() for v in ob.data.vertices],[list(p.vertices) for p in ob.data.polygons])
    cx=sum(v.co.x for v in ob.data.vertices)/len(ob.data.vertices)
    for i in range(3):
        z=35.30+i*.28;x=cx+(i-1)*.20
        hit,normal,face,distance=tree.ray_cast(Vector((x,70,z)),Vector((0,1,0)))
        if hit is None:continue
        normal=(normal+Vector((0,0,.22))).normalized();tangent=normal.cross(Vector((0,0,1))).normalized();up=normal.cross(tangent).normalized()
        center=hit+normal*.006;points=[center-tangent*.055-up*.025,center+tangent*.050-up*.022,center+tangent*.035+up*.027,center-tangent*.045+up*.018]
        vertices=[tuple(p-normal*.008) for p in points]+[tuple(p) for p in points]
        faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        glint=mesh(ob.name+f'_wet_facet_{i}',vertices,faces,mats['salt_wet'],'MATERIAL_SAMPLES');glint['sample_material']='wet_basalt';glint['surface_detail']=True;glint.parent=ob
bpy.context.view_layer.update()
coast_solids=[o for o in collections['STUDY_GEOMETRY'].objects if o.type=='MESH' and o.name!='sea_at_zero' and not o.get('outline_shell') and not o.get('surface_detail') and not o.name.startswith('scrub_')]
wet_solids=[o for o in collections['MATERIAL_SAMPLES'].objects if o.get('sample_material')=='wet_basalt' and not o.get('outline_shell') and not o.get('surface_detail') and not o.name.startswith('sample_floor_') and o.name!='sample_wet_contact_water']
coastal_surf_count=contact_foam(coast_solids,0,'STUDY_GEOMETRY')
sample_surf_count=contact_foam(wet_solids,35.02,'MATERIAL_SAMPLES',True)

def lighting(preset):
    night=preset=='moonlit'
    direction=moon_dir if night else Vector((-1,-1,2)).normalized()
    sun.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
    sun_data.energy=2.6 if night else 3.0;sun_data.color=(.50,.68,1.) if night else (1.,.94,.85)
    sun_data.angle=math.radians(.8 if night else 5)
    bg.inputs['Color'].default_value=(.13,.19,.32,1) if night else (.39,.45,.53,1)
    bg.inputs['Strength'].default_value=.85 if night else .55
    scene.view_settings.exposure=.75 if night else 0.0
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
'basalt_profile_neutral':('neutral',(-18.,77.,40.5),(-22.25,90.,36.7),45),
'basalt_profile_moonlit':('moonlit',(-18.,77.,40.5),(-22.25,90.,36.7),45),
'coast_neutral':('neutral',(55,-96,80),(0,8,18),40),
'coast_moonlit':('moonlit',(55,-96,80),(0,8,18),40),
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

camera_records={}
rendered_files={}
def record_camera(name,light):
    bpy.context.view_layer.update()
    camera_records[name]={'lighting':light,'position':list(camera.location),'rotation_euler':list(camera.rotation_euler),'lens_mm':camera.data.lens,'matrix_world':[list(row) for row in camera.matrix_world],'render_samples':scene.cycles.samples,'exposure':scene.view_settings.exposure}

def render(path):
    # Material proof views change collection/object visibility wholesale.
    # Reusing Cycles' cached scene across those switches produced black sample
    # floors despite a correct isolated saved-scene render. Rebuild that cache
    # for each proof; continuous camera-only sequences retain their cache.
    scene.render.use_persistent_data=args.mode=='render'
    scene.render.filepath=str(path);t=time.perf_counter();bpy.ops.render.render(write_still=True)
    rendered_files[str(path.relative_to(OUT))]=hashlib.sha256(path.read_bytes()).hexdigest()
    return time.perf_counter()-t

metrics={'blender_version':bpy.app.version_string,'engine':scene.render.engine,'object_count':len(scene.objects),'polygon_count':sum(len(o.data.polygons) for o in scene.objects if o.type=='MESH'),'units':scene.unit_settings.system,'unit_scale':scene.unit_settings.scale_length,'cliff_width_m':100,'terrace_depth_m':60,'terrace_elevation_m':35,'logical_size':[480,320],'coastal_contact_foam_count':coastal_surf_count,'sample_contact_foam_count':sample_surf_count,'texture_bytes':sum(i.size[0]*i.size[1]*4 for i in bpy.data.images if i.name!='Render Result'),'moon_direction':list(moon_dir),'settings':CFG,'frame_times_seconds':[]}
terrace=scene.objects['terrace_100x60_at_35m']
metrics['terrace_vertex_elevations_m']=sorted(set(round(v.co.z,6) for v in terrace.data.vertices))
metrics['terrace_dimensions_m']=[max(v.co[i] for v in terrace.data.vertices)-min(v.co[i] for v in terrace.data.vertices) for i in [0,1]]
for image in bpy.data.images:
    if image.packed_file and image.filepath:image.filepath=bpy.path.relpath(image.filepath,start=str(HERE))
lighting('moonlit');hide_geometry();aim(*proofs['coast_moonlit'][1:]);
if args.mode!='render':
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'material_study.blend'),compress=True)
    contract=json.loads((HERE/'reference_contract.json').read_text())
    paths=[HERE/'build_scene.py',HERE/'scene_config.json',HERE/'reference_contract.json',HERE/'material_study.blend',HERE/CFG['texture']['path'],HERE/CFG['texture_provenance']['authoring_source'],HERE/CFG['water_texture']['path'],HERE/CFG['water_texture']['authoring_source'],HERE/CFG['basalt_texture']['path'],HERE/CFG['basalt_texture']['authoring_source']]+[HERE/CFG['crest_mask']['path'],HERE/CFG['crest_mask']['authoring_source'],HERE/CFG['crest_mask']['generation_record']]+[ROOT/ref['path'] for ref in contract['references']]
    inputs=[{'path':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()} for path in paths]
    (HERE/'source_freeze.json').write_text(json.dumps({'candidate_id':CFG['candidate_id'],'blender_build_hash':bpy.app.build_hash.decode(),'files':inputs,'note':'Source frozen after scene setup and before proof/motion rendering. Production camera/light poses vary through the pinned builder.'},indent=2)+'\n')
metrics['candidate_id']=CFG['candidate_id']
metrics['source_freeze_sha256']=hashlib.sha256((HERE/'source_freeze.json').read_bytes()).hexdigest()
metrics['blend_sha256']=hashlib.sha256((HERE/'material_study.blend').read_bytes()).hexdigest()
metrics['rendered_files']=rendered_files
if args.mode=='inspect':
    (OUT/'geometry_report.json').write_text(json.dumps(metrics,indent=2)+'\n');sys.exit(0)
if args.mode=='proof':
    for name,(light,pos,target,lens) in proofs.items():
        if args.segment not in ['all',name]:continue
        lighting(light);hide_geometry(samples_only=name.startswith('basalt_profile_'),lighting_only=name in ['merovar_moonlit','reverse_moonlit'])
        if name.startswith('basalt_profile_'):
            for ob in collections['MATERIAL_SAMPLES'].objects:ob.hide_render=ob.get('sample_material')!='dry_basalt'
        collections['CAST_CALIBRATION'].hide_render=not name.startswith('cast_');aim(pos,target,lens);record_camera(name,light);metrics['frame_times_seconds'].append(render(OUT/(name+'.png')))
    for light in ['neutral','moonlit']:
        if args.segment!='all' and not any(args.segment==name+'_'+light for name in CFG['materials']):continue
        lighting(light);hide_geometry(True)
        for i,name in enumerate(CFG['materials']):
            if args.segment not in ['all',name+'_'+light]:continue
            x=i*9-22.5
            for ob in collections['MATERIAL_SAMPLES'].objects:ob.hide_render=ob.get('sample_material')!=name
            if name=='seawater':aim((x-5.5,96,41),(x,90,35),45)
            elif name in ['red_ash','crater_ash']:aim((x+3,86,40),(x,90,35),48)
            elif name=='hardy_scrub':aim((x+3,86,37.5),(x,90,35.4),48)
            else:aim((x+5,79,44),(x,90,36.5),48)
            record_camera(name+'_'+light,light);metrics['frame_times_seconds'].append(render(OUT/(name+'_'+light+'.png')))
else:
    for segment in CFG['render_order']:
        if args.segment not in ['all',segment]:continue
        lighting('neutral' if segment=='neutral' else 'moonlit');hide_geometry()
        folder=OUT/segment;folder.mkdir(exist_ok=True)
        for i in range(args.start,min(241,args.stop)):
            t=i/60;phase=t/4
            if segment=='water_loop':aim((-52,-40,10),(0,-70,0),35)
            else:
                angle=math.radians(-65+phase*28)
                aim((108*math.cos(angle),108*math.sin(angle),80+2*math.sin(phase*math.pi)),(0,3,18),40)
            phase_angle=0. if i==240 else 2*math.pi*phase
            noise.inputs['W'].default_value=.35*math.cos(phase_angle)
            wave.inputs['Phase Offset'].default_value=phase_angle
            for drift in water_offset_nodes:drift.inputs[1].default_value=(.014*math.cos(phase_angle),.010*math.sin(phase_angle),0)
            water_drift.inputs[1].default_value=(0,0,.25*math.sin(phase_angle))
            metrics['frame_times_seconds'].append(render(folder/f'{i:04}.png'))
if args.mode=='proof':(OUT/'proof_cameras.json').write_text(json.dumps(camera_records,indent=2)+'\n')
(OUT/('geometry_report_'+args.segment+'.json' if args.mode=='render' else 'geometry_report.json')).write_text(json.dumps(metrics,indent=2)+'\n')
