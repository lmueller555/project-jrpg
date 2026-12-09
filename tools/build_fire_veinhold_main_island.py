"""Local authoring/inspection entry; Blender is never a game dependency."""
from pathlib import Path
import argparse,os,subprocess
ROOT=Path(__file__).resolve().parents[1];SOURCE=ROOT/'assets/source/cinematics/fire_veinhold/environment/main_island/terrain'
p=argparse.ArgumentParser();p.add_argument('--blender',default=os.environ.get('BLENDER_BIN','blender'));p.add_argument('--mode',choices=['build','proof','render','inspect','reproduce'],required=True);p.add_argument('--segment',default='all');p.add_argument('--output',type=Path,default=Path('/tmp/jrpg-island-raw'));p.add_argument('--start',type=int,default=0);p.add_argument('--stop',type=int);a=p.parse_args()
cmd=[a.blender,'-b','-t','5','--python-exit-code','1']
if a.mode=='build':cmd+=['--python',str(SOURCE/'build_scene.py')]
elif a.mode=='inspect':cmd+=[str(SOURCE/'main_island.blend'),'--python',str(SOURCE/'inspect_scene.py'),'--','--output',str(a.output)]
else:
 cmd+=[str(SOURCE/'main_island.blend'),'--python',str(SOURCE/'render_scene.py'),'--','--mode',a.mode,'--segment',a.segment,'--start',str(a.start),'--output',str(a.output)]
 if a.stop is not None:cmd+=['--stop',str(a.stop)]
subprocess.run(cmd,cwd=ROOT,check=True)
