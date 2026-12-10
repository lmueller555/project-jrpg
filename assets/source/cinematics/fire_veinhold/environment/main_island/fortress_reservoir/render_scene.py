"""Render only the exact frozen assembly; recorded poses never rebuild scenery."""
from pathlib import Path
import sys,json,time,argparse
import bpy
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from asset_contract import sha,check_source
from fortress_scene import CFG,cases,pose_case,pose_motion
p=argparse.ArgumentParser();p.add_argument('--mode',choices=['proof','render','reproduce'],required=True);p.add_argument('--segment',default='all');p.add_argument('--start',type=int,default=0);p.add_argument('--stop',type=int);p.add_argument('--output',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.output.mkdir(parents=True,exist_ok=True)
freeze_sha=check_source();blend=HERE/'fortress_assembly.blend';digest=sha(blend);assert Path(bpy.data.filepath).resolve()==blend.resolve();assert bpy.context.scene['candidate_id']==CFG['candidate_id'];assert bpy.app.build_hash.decode()==CFG['blender_build_hash']
# Only sequential motion uses a preset cache; standalone posing always reapplies lighting.
if a.mode=='render':
    import fortress_scene
    original_light=fortress_scene.light;last_preset=None
    def render_light(state):
        global last_preset
        if last_preset!=state:original_light(state);last_preset=state
    fortress_scene.light=render_light
s=bpy.context.scene;assert s.frame_current==1,'Saved study requires declared frame1 clock origin';s.render.use_persistent_data=a.mode=='render';report={'candidate_id':CFG['candidate_id'],'source_freeze_sha256':freeze_sha,'blend_sha256':digest,'rendered_files':{},'cameras':{},'frame_times_seconds':[],'blender_version':bpy.app.version_string,'semantic_masks':{},'envelope_projection':{}}
# Geometry-derived ID masks are diagnostic outputs, never beauty replacements.
mask_groups={'stone':['stone','lining','floor','vessel_blocks','anchor_rock','edge'],'paving':['paver','court'],'metal':['steel','slate'],'copper':['copper','cap_bronze','gold','crate'],'amber':['window','aether','aether_faint','aether_hot'],'cloth':['cloth'],'warning':['warning','lens_off']}
mask_outputs={}
if a.mode=='proof':
    roles={name:i+1 for i,name in enumerate(sum(mask_groups.values(),[]))}
    for mat in bpy.data.materials:
        if mat.name.startswith('fv_'):mat.pass_index=roles.get(mat.name.split('.')[0][3:],0)
    owned_materials={mat.name for ob in s.objects if ob.type=='MESH' and ob.get('component') for mat in ob.data.materials if mat is not None}
    unclassified=sorted(name for name in owned_materials if name.startswith('fv_') and name.split('.')[0][3:] not in roles)
    assert not unclassified,('Unclassified fortress material training',unclassified)
    report['material_training_roles']={name:next(group for group,names in mask_groups.items() if name.split('.')[0][3:] in names) for name in sorted(owned_materials) if name.startswith('fv_')}

    s.view_layers[0].use_pass_material_index=True;s.view_layers[0].use_pass_object_index=True
    for ob in s.objects:ob.pass_index=1 if ob.get('component') not in [None,'AETHER'] else 0
    s.use_nodes=True;n=s.node_tree.nodes;l=s.node_tree.links;n.clear();rl=n.new('CompositorNodeRLayers');composite=n.new('CompositorNodeComposite');l.new(rl.outputs['Image'],composite.inputs['Image'])
    for group,names in mask_groups.items():
        combined=None
        for name in names:
            test=n.new('CompositorNodeMath');test.operation='COMPARE';test.inputs[1].default_value=roles[name];test.inputs[2].default_value=.1;l.new(rl.outputs['IndexMA'],test.inputs[0])
            if combined is None:combined=test.outputs[0]
            else:
                union=n.new('CompositorNodeMath');union.operation='MAXIMUM';l.new(combined,union.inputs[0]);l.new(test.outputs[0],union.inputs[1]);combined=union.outputs[0]
        out=n.new('CompositorNodeOutputFile');out.format.file_format='PNG';out.format.color_mode='BW';out.format.color_depth='8';l.new(combined,out.inputs[0]);mask_outputs[group]=out
    shape=n.new('CompositorNodeMath');shape.operation='COMPARE';shape.inputs[1].default_value=1;shape.inputs[2].default_value=.1;l.new(rl.outputs['IndexOB'],shape.inputs[0]);out=n.new('CompositorNodeOutputFile');out.format.file_format='PNG';out.format.color_mode='BW';out.format.color_depth='8';l.new(shape.outputs[0],out.inputs[0]);mask_outputs['geometry']=out
def render(name):
    target=a.output/(name+'.png')
    for group,node in mask_outputs.items():
        node.base_path=str(a.output/'semantic'/name);node.file_slots[0].path=group+'_'
    target.parent.mkdir(parents=True,exist_ok=True);s.render.filepath=str(target);start=time.perf_counter();bpy.ops.render.render(write_still=True);report['frame_times_seconds'].append(time.perf_counter()-start);report['rendered_files'][str(target.relative_to(a.output))]=sha(target)
    if mask_outputs:
        report['semantic_masks'][name]={}
        for group in mask_outputs:
            path=a.output/'semantic'/name/(group+f'_{s.frame_current:04}.png');assert path.is_file(),path
            report['semantic_masks'][name][group]={'path':str(path.relative_to(a.output)),'sha256':sha(path),'source_rgb_sha256':sha(target)}
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    lines=[]
    for b in __import__('fortress_scene').CONTROL['proposed']['buildings']:
        x,y,w,d=b['xywh'];h=b['height']
        for z in [35,35+h]:
            path=[]
            for xx,yy in [(x,y),(x+w,y),(x+w,y+d),(x,y+d),(x,y)]:
                q=world_to_camera_view(s,s.camera,Vector((xx-1200,yy-1050,z)));path.append([q.x*480,(1-q.y)*320])
            lines.append(path)
    report['envelope_projection'][name]=lines
    report['cameras'][name]={'position':list(s.camera.location),'rotation_euler':list(s.camera.rotation_euler),'lens':s.camera.data.lens,'type':s.camera.data.type,'ortho_scale':s.camera.data.ortho_scale,'window_strength':bpy.data.materials['fv_window'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value,'warning_strength':bpy.data.materials['fv_warning'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value,'visible_owned_components':sorted({ob['component'] for ob in bpy.data.collections['FIRE_VEINHOLD'].objects if not ob.hide_render}),'excluded_collections':sorted(col.name for col in bpy.context.view_layer.layer_collection.children if col.exclude)}
if a.mode=='reproduce':render('saved_scene_exterior_southwest_moonlit')
elif a.mode=='proof':
    for name,case in cases().items():
        if a.segment!='all' and name not in a.segment.split(','):continue
        pose_case(case);render(name)
else:
    for segment,duration in CFG['motion'].items():
        if a.segment not in ['all',segment]:continue
        for i in range(a.start,min(round(duration*60)+1,a.stop if a.stop is not None else round(duration*60)+1)):
            pose_motion(segment,i);render(f'{segment}/{i:04}')
assert sha(blend)==digest;report['source_unchanged']=True
name='raw_'+a.mode+('_'+a.segment if a.mode in ['proof','render'] else '')+f'_{a.start}_{a.stop}'+'.json';(a.output/name).write_text(json.dumps(report,indent=2)+'\n')
