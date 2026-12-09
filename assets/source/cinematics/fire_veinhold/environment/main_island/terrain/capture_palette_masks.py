"""Read-only semantic visibility IDs for one fixed whole-island palette fit.

These are diagnostic masks, never beauty renders or replacement references.
Saved source and actual rendered RGB remain unchanged.
"""
from pathlib import Path
import sys,json,hashlib,argparse
import bpy
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[6];sys.path.insert(0,str(HERE))
from scene_tools import CFG,cases,aim,light
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.output.mkdir(parents=True,exist_ok=True)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
source=HERE/'main_island.blend';before=sha(source);proof=json.loads((a.raw/'raw_proof_report.json').read_text());assert proof['candidate_id']==CFG['candidate_id'] and proof['blend_sha256']==before and proof['source_freeze_sha256']==sha(HERE/'source_freeze.json')
colors={'basalt':(1,0,0,1),'rust_ash':(0,1,0,1),'crater_ash':(0,0,1,1),'foreland_tuff':(1,1,0,1),'seawater':(0,1,1,1),'foliage':(1,0,1,1),'cast':(1,1,1,1),'sky':(0,0,0,1)}
for mat in bpy.data.materials:
 image=next((node.image for node in mat.node_tree.nodes if node.bl_idname=='ShaderNodeTexImage'),None) if mat.use_nodes else None
 role='basalt'
 if mat.name=='red_ash':role='rust_ash'
 elif mat.name=='crater_ash':role='crater_ash'
 elif mat.name=='foreland_tuff':role='foreland_tuff'
 elif mat.name.startswith(('sea','foam')):role='seawater'
 elif mat.name.startswith(('leaf_','dry_grass')):role='foliage'
 elif mat.name.startswith('cast_original_'):role='cast'
 mat.use_nodes=True;n=mat.node_tree.nodes;n.clear();l=mat.node_tree.links;em=n.new('ShaderNodeEmission');em.inputs['Color'].default_value=colors[role];out=n.new('ShaderNodeOutputMaterial')
 if role=='foreland_tuff':
  attribute=n.new('ShaderNodeAttribute');attribute.attribute_name='foreland_mix';threshold=n.new('ShaderNodeMath');threshold.operation='GREATER_THAN';threshold.inputs[1].default_value=.5;l.new(attribute.outputs['Fac'],threshold.inputs[0]);mix=n.new('ShaderNodeMixRGB');mix.inputs[1].default_value=colors['rust_ash'];mix.inputs[2].default_value=colors['foreland_tuff'];l.new(threshold.outputs[0],mix.inputs[0]);knoll=n.new('ShaderNodeAttribute');knoll.attribute_name='knoll_rock_mix';cone=n.new('ShaderNodeAttribute');cone.attribute_name='cone_rock_mix';both=n.new('ShaderNodeMath');both.operation='MAXIMUM';l.new(knoll.outputs['Fac'],both.inputs[0]);l.new(cone.outputs['Fac'],both.inputs[1]);test=n.new('ShaderNodeMath');test.operation='GREATER_THAN';test.inputs[1].default_value=.5;l.new(both.outputs[0],test.inputs[0]);final=n.new('ShaderNodeMixRGB');l.new(test.outputs[0],final.inputs[0]);l.new(mix.outputs[0],final.inputs[1]);final.inputs[2].default_value=colors['basalt'];l.new(final.outputs[0],em.inputs['Color'])
 if role=='cast':
  assert image;tex=n.new('ShaderNodeTexImage');tex.image=image;tex.interpolation='Closest';transparent=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');l.new(tex.outputs['Alpha'],mix.inputs[0]);l.new(transparent.outputs[0],mix.inputs[1]);l.new(em.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs[0])
 elif mat.name=='thin_camera_silhouette':
  geometry=n.new('ShaderNodeNewGeometry');transparent=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');l.new(geometry.outputs['Backfacing'],mix.inputs[0]);l.new(transparent.outputs[0],mix.inputs[1]);l.new(em.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs[0])
 else:l.new(em.outputs[0],out.inputs[0])
s=bpy.context.scene;s.cycles.samples=1;s.cycles.adaptive_min_samples=1;s.cycles.use_denoising=False;s.render.use_persistent_data=False;s.render.film_transparent=False;s.render.image_settings.color_mode='RGB';report={'candidate_id':CFG['candidate_id'],'blend_sha256':before,'source_freeze_sha256':sha(HERE/'source_freeze.json'),'raw_proof_report_sha256':sha(a.raw/'raw_proof_report.json'),'purpose':'Diagnostic semantic IDs for palette training; temporary shader overrides, not beauty renders or new references.','role_colors':{name:[round(v*255) for v in color[:3]] for name,color in colors.items()},'views':{}}
def pose_mask(case):
 # Preserve production camera/light transforms, but semantic IDs have no water shader.
 bpy.data.collections['RESERVATIONS'].hide_render=not case.get('guides',False)
 bpy.data.collections['CAST_DIAGNOSTIC'].hide_render=not case.get('cast',False)
 light(case['light']);aim(case['position'],case['target'],case.get('lens',40),case.get('ortho'))
for name in CFG['palette_training_views']:
 assert sha(a.raw/(name+'.png'))==proof['rendered_files'][name+'.png'];pose_mask(cases()[name]);s.view_settings.exposure=0;s.world.node_tree.nodes['visible_sky'].inputs['Strength'].default_value=0;s.world.node_tree.nodes['moon_visible'].outputs[0].default_value=0;s.render.filepath=str(a.output/(name+'.png'));bpy.ops.render.render(write_still=True)
 report['views'][name]={'file':name+'.png','sha256':sha(a.output/(name+'.png')),'source_rgb_sha256':proof['rendered_files'][name+'.png']}
assert sha(source)==before;report['source_unchanged']=True;(a.output/'capture.json').write_text(json.dumps(report,indent=2)+'\n')
