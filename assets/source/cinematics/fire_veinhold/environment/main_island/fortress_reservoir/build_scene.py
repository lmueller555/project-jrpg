"""Build the new asset, then a lightweight saved assembly; inherited source is read-only."""
from pathlib import Path
import sys,json,hashlib,argparse
import bpy
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[6];sys.path.insert(0,str(HERE))
CFG=json.loads((HERE/'scene_config.json').read_text());assert bpy.app.build_hash.decode()==CFG['blender_build_hash']
p=argparse.ArgumentParser();p.add_argument('--mode',choices=['asset','assembly'],required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
terrain=HERE.parent/'terrain/main_island.blend';assert hashlib.sha256(terrain.read_bytes()).hexdigest()==CFG['terrain_sha256']
if a.mode=='asset':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    from model_geometry import build
    build();bpy.context.scene['candidate_id']=CFG['candidate_id']
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    for lib in bpy.data.libraries:lib.filepath=bpy.path.relpath(lib.filepath,start=str(HERE))
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'fortress_reservoir.blend'),compress=True)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
    # Append only the small dynamic sea, sky, lights and cast, then link the
    # immutable heavy land. Avoid appending/localizing thousands of terrain IDs.
    with bpy.data.libraries.load(str(terrain),link=False) as (src,dst):
        dst.worlds=['island_world'];dst.collections=['SEA','LIGHTS','CAMERAS','CAST_DIAGNOSTIC','RESERVATIONS']
    scene.world=dst.worlds[0]
    for col in dst.collections:scene.collection.children.link(col)
    scene.camera=scene.objects['island_camera'];scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32;scene.cycles.adaptive_min_samples=16;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.05;scene.cycles.seed=19;scene.cycles.use_animated_seed=False;scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE';scene.cycles.max_bounces=2;scene.cycles.transparent_max_bounces=8
    scene.render.resolution_x=480;scene.render.resolution_y=320;scene.render.resolution_percentage=100;scene.render.fps=60;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='8';scene.render.image_settings.compression=70
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.gamma=1
    names=['TERRAIN','GEOLOGY','SCRUB']
    print('Linking immutable land collections',flush=True)
    with bpy.data.libraries.load(str(terrain),link=True) as (src,dst):dst.collections=names
    for col in dst.collections:scene.collection.children.link(col)
    # Reuse the original linked object IDs/meshes (including their Random shader
    # identities), omitting only the three measured approach intrusions locally.
    original=bpy.data.collections['GEOLOGY'];fitted=bpy.data.collections.new('FITTED_GEOLOGY');scene.collection.children.link(fitted);excluded=[]
    from mathutils import Vector
    for ob in original.all_objects:
        if ob.name in CFG['assembly_dressing_exclusions']:
            excluded.append({'name':ob.name,'reason':CFG['assembly_dressing_exclusions'][ob.name],'bounds':[list(ob.matrix_world@Vector(q)) for q in ob.bound_box]})
        else:fitted.objects.link(ob)
    assert {v['name'] for v in excluded}==set(CFG['assembly_dressing_exclusions'])
    scene.collection.children.unlink(original);scene['dressing_exclusions']=json.dumps(excluded)
    with bpy.data.libraries.load(str(HERE/'fortress_reservoir.blend'),link=False) as (src,dst):dst.collections=['FIRE_VEINHOLD']
    scene.collection.children.link(dst.collections[0])
    from mathutils import Vector
    for ob in bpy.data.collections['CAST_DIAGNOSTIC'].objects:ob.location+=Vector((502,38,.12))
    scene['candidate_id']=CFG['candidate_id'];scene['accepted_terrain_sha256']=CFG['terrain_sha256']
    scene.render.threads_mode='FIXED';scene.render.threads=5
    from fortress_scene import pose_case,cases
    pose_case(cases()['exterior_southwest_moonlit'])
    (HERE/'inspection_views.json').write_text(json.dumps(cases(),indent=2)+'\n')
    for image in bpy.data.images:
        if image.library is None and image.type=='IMAGE' and not image.packed_file:image.pack()
    print('Assembly prepared; removing unused local inputs',flush=True)
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    for lib in bpy.data.libraries:lib.filepath=bpy.path.relpath(lib.filepath,start=str(HERE))
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'fortress_assembly.blend'),compress=True)
assert hashlib.sha256(terrain.read_bytes()).hexdigest()==CFG['terrain_sha256']
