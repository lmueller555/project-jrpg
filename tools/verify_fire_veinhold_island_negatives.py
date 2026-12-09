"""Prove the saved-mesh inspector rejects filled craters and unsupported pads.

Mutations exist only in each Blender process. The editable source is never saved.
"""
from pathlib import Path
import json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.fire_veinhold_island_assets import SOURCE,REVIEW,config,sha,source_check

def verify(blender,output=REVIEW):
 output.mkdir(parents=True,exist_ok=True);before=sha(SOURCE/'main_island.blend');records=[];freeze=source_check()
 for defect,expected in [('filled_crater',"'floor'"),('unsupported_landing',"'Merovar'")]:
  target=output/('negative_'+defect+'.json');assert not target.exists()
  command=[blender,'-b','-t','5','--python-exit-code','1',str(SOURCE/'main_island.blend'),'--python',str(SOURCE/'inspect_scene.py'),'--','--output',str(target),'--negative',defect]
  result=subprocess.run(command,cwd=ROOT,capture_output=True,text=True);log=result.stdout+result.stderr
  assert result.returncode!=0 and 'AssertionError' in log and expected in log,(defect,result.returncode,log)
  assert not target.exists() and sha(SOURCE/'main_island.blend')==before
  records.append({'defect':defect,'rejected':True,'exit_code':result.returncode,'assertion_mentions':expected,'assertion':next(line for line in reversed(log.splitlines()) if 'AssertionError' in line),'source_unchanged':True})
 report={'pass':True,'candidate_id':config()['candidate_id'],'blend_sha256':before,'source_freeze_sha256':freeze,'controls':records};(output/'negative_controls.json').write_text(json.dumps(report,indent=2)+'\n');return report

if __name__=='__main__':
 import argparse
 parser=argparse.ArgumentParser();parser.add_argument('--blender',required=True);parser.add_argument('--output',type=Path,default=REVIEW);args=parser.parse_args();print(json.dumps(verify(args.blender,args.output),indent=2))
