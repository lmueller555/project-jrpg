"""Behavioral shader regression: the packed seam must lie on its actual edge.

The strip is a technical, unlit sampler of the saved material graph. It is not
beauty/reference art. A reversed-UV in-memory negative control must fail.
"""
from pathlib import Path
import argparse,json,subprocess,tempfile,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.fire_veinhold_island_assets import ROOT,SOURCE,REVIEW,sha,config,source_check
SCRIPT=r'''
from pathlib import Path
import sys,json,hashlib
import bpy
from mathutils import Vector
source=Path(sys.argv[sys.argv.index('--')+1]);output=Path(sys.argv[sys.argv.index('--')+2]);negative='--negative' in sys.argv
cfg=json.loads((source/'scene_config.json').read_text());before=hashlib.sha256((source/'main_island.blend').read_bytes()).hexdigest();assert bpy.app.build_hash.decode()==cfg['blender_build_hash']
assert bpy.context.scene['candidate_id']==cfg['candidate_id']
material=bpy.data.materials['dry_basalt'].copy();n=material.node_tree.nodes;l=material.node_tree.links
mix=n['Principled BSDF'].inputs['Base Color'].links[0].from_node
for link in list(mix.inputs[1].links):l.remove(link)
mix.inputs[1].default_value=(.1,.2,.3,1)
if negative:
 vertical=n['atlas_top_row_at_actual_edge'];original=vertical.inputs[1].links[0].from_socket
 for link in list(vertical.outputs[0].links):l.new(original,link.to_socket)
emission=n.new('ShaderNodeEmission');l.new(mix.outputs[0],emission.inputs['Color']);l.new(emission.outputs[0],n['Material Output'].inputs['Surface'])
diagnostic=bpy.data.scenes.new('atlas_diagnostic');bpy.context.window.scene=diagnostic;diagnostic.render.engine='CYCLES';diagnostic.cycles.device='CPU';diagnostic.render.threads_mode='FIXED';diagnostic.render.threads=2
mesh=bpy.data.meshes.new('diagnostic_strip');mesh.from_pydata([(0,0,0),(1.2,0,0),(1.2,1,0),(0,1,0)],[],[(0,1,2,3)]);mesh.materials.append(material);ob=bpy.data.objects.new('diagnostic_strip',mesh);bpy.context.scene.collection.objects.link(ob)
def attr(name,kind,value,field):
 a=mesh.attributes.new(name,kind,'FACE');a.data.foreach_set(field,value)
attr('mineral_edge_width','FLOAT',[1.],'value');attr('mineral_edge_strength','FLOAT',[1.],'value')
for slot in range(4):
 attr('mineral_edge_plane_'+str(slot),'FLOAT_VECTOR',[1.,0.,0.] if slot==0 else [0.,0.,0.],'vector');attr('mineral_edge_tangent_'+str(slot),'FLOAT_VECTOR',[0.,1.,0.],'vector');attr('mineral_edge_offset_'+str(slot),'FLOAT',[0. if slot==0 else 100000.],'value')
cam=bpy.data.objects.new('sampler_camera',bpy.data.cameras.new('sampler_camera'));bpy.context.scene.collection.objects.link(cam);cam.location=(.6,.5,2.);cam.data.type='ORTHO';cam.data.ortho_scale=1.4
s=bpy.context.scene;s.camera=cam;s.render.resolution_x=256;s.render.resolution_y=64;s.render.resolution_percentage=100;s.cycles.samples=1;s.cycles.adaptive_min_samples=1;s.cycles.use_denoising=False;s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1;s.render.image_settings.color_mode='RGB';s.render.filepath=str(output);frame=cam.data.view_frame(scene=s);span=max(v.x for v in frame)-min(v.x for v in frame);cam.data.ortho_scale*=1.4/span;frame=cam.data.view_frame(scene=s);xmin=cam.location.x+min(v.x for v in frame);xmax=cam.location.x+max(v.x for v in frame);assert xmin<.02 and xmax>1.1;bpy.ops.render.render(write_still=True)
image=bpy.data.images.load(str(output),check_existing=False);pixels=list(image.pixels)
def sample(x):
 column=round((x-xmin)/(xmax-xmin)*256);values=[]
 for row in range(24,40):
  for col in range(column-1,column+2):
   i=(row*256+col)*4;values.append(sum(pixels[i:i+3])/3)
 return sum(values)/len(values)
near,inner,far=sample(.02),sample(.95),sample(1.10)
assert near<far-.015 and abs(inner-far)<.005,('Atlas seam orientation wrong',near,inner,far)
assert hashlib.sha256((source/'main_island.blend').read_bytes()).hexdigest()==before
print('Actual packed shader edge/quiet samples',near,inner,far)
'''
def verify(blender,output):
 source_sha=source_check();blend_sha=sha(SOURCE/'main_island.blend');output.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='jrpg-atlas-probe-') as temp:
  script=Path(temp)/'probe.py';script.write_text(SCRIPT)
  image=output/'atlas_edge_sampler.png';command=[blender,'-b','-t','2','--python-exit-code','1',str(SOURCE/'main_island.blend'),'--python',str(script),'--',str(SOURCE),str(image)]
  actual=subprocess.run(command,cwd=ROOT,capture_output=True,text=True);log=output/'atlas_edge_sampler.txt';log.write_text(actual.stdout+actual.stderr);assert actual.returncode==0,actual.stdout+actual.stderr
  bad=subprocess.run(command+['--negative'],cwd=ROOT,capture_output=True,text=True);negative=output/'atlas_reversed_negative.txt';negative.write_text(bad.stdout+bad.stderr)
  assert bad.returncode!=0 and 'Atlas seam orientation wrong' in bad.stdout+bad.stderr
  # The negative wrote a diagnostic image; restore the actual accepted probe.
  actual=subprocess.run(command,cwd=ROOT,capture_output=True,text=True);log.write_text(actual.stdout+actual.stderr);assert actual.returncode==0,actual.stdout+actual.stderr
 assert sha(SOURCE/'main_island.blend')==blend_sha
 report={'pass':True,'candidate_id':config()['candidate_id'],'blend_sha256':blend_sha,'source_freeze_sha256':source_sha,'audit_tool_sha256':sha(Path(__file__)),'source_unchanged':True,'reversed_uv_rejected':True,'image':image.name,'image_sha256':sha(image),'log':log.name,'log_sha256':sha(log),'negative_log':negative.name,'negative_log_sha256':sha(negative),'limits':'Unlit diagnostic of actual saved shader registration, not a beauty render, likeness score or reference replacement.'}
 (output/'atlas_validation.json').write_text(json.dumps(report,indent=2)+'\n');return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--blender',required=True);p.add_argument('--output',type=Path,default=REVIEW);a=p.parse_args();verify(a.blender,a.output)
