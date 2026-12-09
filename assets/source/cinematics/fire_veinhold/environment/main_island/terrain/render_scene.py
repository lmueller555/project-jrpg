"""Render only the frozen saved source, with reproducible inspection poses."""
from pathlib import Path
import sys,json,hashlib,time,argparse
import bpy
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[6];sys.path.insert(0,str(HERE))
from scene_tools import CFG,cases,pose_case,pose_motion
p=argparse.ArgumentParser();p.add_argument('--mode',choices=['proof','render','reproduce'],required=True);p.add_argument('--segment',default='all');p.add_argument('--start',type=int,default=0);p.add_argument('--stop',type=int);p.add_argument('--output',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.output.mkdir(parents=True,exist_ok=True)
source_bytes=(HERE/'source_freeze.json').read_bytes();freeze=json.loads(source_bytes)
for item in freeze['files']:assert hashlib.sha256((ROOT/item['path']).read_bytes()).hexdigest()==item['sha256'],item['path']
blend=HERE/'main_island.blend';digest=hashlib.sha256(blend.read_bytes()).hexdigest();assert Path(bpy.data.filepath).resolve()==blend.resolve();assert bpy.context.scene['candidate_id']==CFG['candidate_id'];assert bpy.app.build_hash.decode()==CFG['blender_build_hash']
s=bpy.context.scene;report={'candidate_id':CFG['candidate_id'],'source_freeze_sha256':hashlib.sha256(source_bytes).hexdigest(),'blend_sha256':digest,'rendered_files':{},'cameras':{},'frame_times_seconds':[],'blender_version':bpy.app.version_string}
def render(name):
 path=a.output/(name+'.png');path.parent.mkdir(parents=True,exist_ok=True);s.render.filepath=str(path);start=time.perf_counter();bpy.ops.render.render(write_still=True);report['frame_times_seconds'].append(time.perf_counter()-start)
 report['rendered_files'][str(path.relative_to(a.output))]=hashlib.sha256(path.read_bytes()).hexdigest();report['cameras'][name]={'position':list(s.camera.location),'rotation_euler':list(s.camera.rotation_euler),'lens':s.camera.data.lens,'type':s.camera.data.type,'ortho_scale':s.camera.data.ortho_scale}
if a.mode=='reproduce':render('saved_scene_view_01_wnw_moonlit')
elif a.mode=='proof':
 s.render.use_persistent_data=False
 for name,case in cases().items():
  if a.segment!='all' and name not in a.segment.split(','):continue
  pose_case(case);render(name)
else:
 s.render.use_persistent_data=True
 for segment,duration in CFG['motion'].items():
  if a.segment not in ['all',segment]:continue
  count=round(duration*60)+1
  for i in range(a.start,min(count,a.stop or count)):
   pose_motion(segment,i);render(f'{segment}/{i:04}')
assert hashlib.sha256(blend.read_bytes()).hexdigest()==digest
report['source_unchanged']=True
name='raw_'+a.mode+('_'+a.segment if a.mode=='render' else '')+'_report.json';(a.output/name).write_text(json.dumps(report,indent=2)+'\n')
