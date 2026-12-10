"""Local authoring wrapper. No Blender runtime requirement, Actions or publishing."""
from pathlib import Path
import argparse,os,subprocess,sys
ROOT=Path(__file__).resolve().parents[1];SOURCE=ROOT/'assets/source/cinematics/fire_veinhold/environment/main_island/fortress_reservoir'
p=argparse.ArgumentParser();p.add_argument('--blender',default=os.environ.get('BLENDER_BIN','blender'));p.add_argument('--mode',choices=['build','asset','assembly','proof','render','inspect','reproduce'],required=True);p.add_argument('--segment',default='all');p.add_argument('--output',type=Path,default=Path('/tmp/jrpg-fortress-raw'));p.add_argument('--start',type=int,default=0);p.add_argument('--stop',type=int);a=p.parse_args()
env=os.environ.copy();env.setdefault('XDG_CONFIG_HOME','/tmp/jrpg-fortress-config');env.setdefault('XDG_CACHE_HOME','/tmp/jrpg-fortress-cache')
base=[a.blender,'-b','-t','5','--python-exit-code','1']
if a.mode in ['build','asset','assembly']:
 for mode in (['asset','assembly'] if a.mode=='build' else [a.mode]):subprocess.run(base+['--python',str(SOURCE/'build_scene.py'),'--','--mode',mode],cwd=ROOT,check=True,env=env)
else:
 script=SOURCE/('inspect_scene.py' if a.mode=='inspect' else 'render_scene.py')
 if a.mode=='render' and a.segment in ['all','low_orbit']:script=ROOT/'tools/fire_veinhold_fortress_capture.py'
 cmd=base+[str(SOURCE/'fortress_assembly.blend'),'--python',str(script),'--','--output',str(a.output)]
 if a.mode!='inspect':cmd+=['--mode',a.mode,'--segment',a.segment,'--start',str(a.start)]+(['--stop',str(a.stop)] if a.stop is not None else [])
 if a.mode=='proof' and ',' in a.segment:
  sys.path.insert(0,str(ROOT));from tools.fire_veinhold_fortress_assets import proof_batches
  index=cmd.index('--segment')+1
  for batch in proof_batches(a.segment.split(',')):
   selected=list(cmd);selected[index]=','.join(batch);subprocess.run(selected,cwd=ROOT,check=True,env=env)
 else:subprocess.run(cmd,cwd=ROOT,check=True,env=env)
