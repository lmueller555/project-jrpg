"""Reproduce one complete local island evidence packet; never runs Actions or merges.

Build the editable source first. This command refuses stale source inputs. Each
motion gets a fresh Blender process; all four reports are bound to one source.
Reviewers run only after this finishes and the full packet has been frozen.
"""
from pathlib import Path
import argparse,json,shutil,subprocess,sys,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import fire_veinhold_island_assets as assets
from tools import review_fire_veinhold_main_island as review

def validate_stills(raw):
 c=assets.config();source_sha=assets.source_check();blend_sha=assets.sha(assets.SOURCE/'main_island.blend')
 proof=json.loads((raw/'raw_proof_report.json').read_text());assert proof['candidate_id']==c['candidate_id'] and proof['source_freeze_sha256']==source_sha and proof['blend_sha256']==blend_sha
 assert set(proof['rendered_files'])=={name+'.png' for name in assets.proof_names()}
 for name,digest in proof['rendered_files'].items():assert assets.sha(raw/name)==digest
 calibration=json.loads((assets.SOURCE/'palette_calibration.json').read_text());assert calibration['pass'] and calibration['candidate_id']==c['candidate_id'] and calibration['source_freeze_sha256']==source_sha and calibration['blend_sha256']==blend_sha and calibration['palette_sha256']==assets.sha(ROOT/c['palette']) and calibration['raw_proof_report_sha256']==assets.sha(raw/'raw_proof_report.json')
 path=ROOT/calibration['semantic_mask_manifest'];assert assets.sha(path)==calibration['semantic_mask_manifest_sha256'];masks=json.loads(path.read_text());assert set(masks['views'])==set(c['palette_training_views'])
 for name,item in masks['views'].items():assert assets.sha(path.parent/item['file'])==item['sha256'] and item['source_rgb_sha256']==proof['rendered_files'][name+'.png']

def prepare(blender,raw,chronology,render=True,reuse_stills=False,stop_after_stills=False):
 assert render or not (reuse_stills or stop_after_stills)
 raw.mkdir(parents=True,exist_ok=True);assets.REVIEW.mkdir(parents=True,exist_ok=True);assets.source_check()
 def run(*args):subprocess.run([sys.executable,*map(str,args)],cwd=ROOT,check=True)
 def blender_script(name,*args):subprocess.run([blender,'-b','-t','5','--python-exit-code','1',str(assets.SOURCE/'main_island.blend'),'--python',str(assets.SOURCE/name),'--',*map(str,args)],cwd=ROOT,check=True)
 # Reject bad geometry before spending hours on the production motion bank.
 run('tools/build_fire_veinhold_main_island.py','--blender',blender,'--mode','inspect','--output',assets.REVIEW/'scene_inspection.json')
 run('tools/check_fire_veinhold_island_dressing.py','--blender',blender,'--output',assets.REVIEW/'dressing_inspection.json')
 run('tools/verify_fire_veinhold_island_negatives.py','--blender',blender,'--output',assets.REVIEW)
 run('tools/verify_fire_veinhold_mineral_atlas.py','--blender',blender,'--output',assets.REVIEW)
 if render:
  if not reuse_stills:
   run('tools/build_fire_veinhold_main_island.py','--blender',blender,'--mode','proof','--output',raw)
   run('tools/calibrate_fire_veinhold_island_palette.py','--blender',blender,'--raw',raw)
  validate_stills(raw)
  if stop_after_stills:
   print('INCOMPLETE STILL PREFLIGHT: geometry and calibrated stills only. No motion bank, final freeze, score or acceptance.',flush=True);return
  reports=[]
  for segment in assets.config()['motion']:
   run('tools/build_fire_veinhold_main_island.py','--blender',blender,'--mode','render','--segment',segment,'--output',raw)
   reports.append(json.loads((raw/('raw_render_'+segment+'_report.json')).read_text()))
  merged={key:reports[0][key] for key in ['candidate_id','source_freeze_sha256','blend_sha256','blender_version']};merged.update(rendered_files={},cameras={},frame_times_seconds=[],source_unchanged=True,source_reports=[])
  for segment,report in zip(assets.config()['motion'],reports):
   assert all(report[key]==merged[key] for key in ['candidate_id','source_freeze_sha256','blend_sha256','blender_version']);assert report['source_unchanged']
   assert not set(merged['rendered_files'])&set(report['rendered_files'])
   merged['rendered_files'].update(report['rendered_files']);merged['cameras'].update(report['cameras']);merged['frame_times_seconds']+=report['frame_times_seconds'];merged['source_reports'].append({'file':'raw_render_'+segment+'_report.json','sha256':assets.sha(raw/('raw_render_'+segment+'_report.json'))})
  (raw/'raw_render_all_report.json').write_text(json.dumps(merged,indent=2)+'\n')
 else:
  validate_stills(raw)
  calibration=json.loads((assets.SOURCE/'palette_calibration.json').read_text())
  assert calibration['candidate_id']==assets.config()['candidate_id'] and calibration['palette_sha256']==assets.sha(assets.ROOT/assets.config()['palette'])
 blender_script('capture_inspection.py','--output',assets.REVIEW/'silhouettes')
 review.sections(raw,assets.REVIEW/'silhouettes');assets.export(raw)
 for path in raw.glob('*report.json'):shutil.copyfile(path,assets.REVIEW/path.name)
 review.reproduce(blender,raw)
 (assets.REVIEW/'asset_validation.json').write_text(json.dumps(assets.check_bank(),indent=2)+'\n')
 run('tools/capture_fire_veinhold_main_island.py','--output',assets.REVIEW)
 review.compare()
 run('tools/review_fire_veinhold_main_island.py','temporal','--output',assets.REVIEW,'--chronology',chronology)
 # This timing measurement runs after Blender and the video encoder exit.
 run('tools/review_fire_veinhold_main_island.py','play','--output',assets.REVIEW)
 tests=['tests/test_material_study.py','tests/test_material_study_gallery.py','tests/test_material_study_review_gate.py','tests/test_gallery_session.py','tests/test_gallery_catalogue.py','tests/test_gallery_ui.py','tests/test_main_island_review.py']
 xml=raw/'tests.xml';command=[sys.executable,'-m','pytest',*tests,'-q','--junitxml='+str(xml)]
 completed=subprocess.run(command,cwd=ROOT,capture_output=True,text=True);(assets.REVIEW/'tests.txt').write_text(completed.stdout+completed.stderr);assert completed.returncode==0,completed.stdout+completed.stderr
 suites=ET.parse(xml).getroot();counts={key:sum(int(s.attrib.get(key,0)) for s in suites.iter('testsuite')) for key in ['tests','failures','errors','skipped']}
 diff=subprocess.run(['git','diff','--check'],cwd=ROOT,capture_output=True,text=True);assert diff.returncode==0,diff.stdout+diff.stderr
 checks={'pass':True,'candidate_id':assets.config()['candidate_id'],'pytest_command':command,'pytest_exit_code':0,'junit_counts':counts,'test_log':'tests.txt','test_log_sha256':assets.sha(assets.REVIEW/'tests.txt'),'git_diff_check':True,'github_actions_used':False}
 (assets.REVIEW/'local_checks.json').write_text(json.dumps(checks,indent=2)+'\n');review.freeze()

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--blender',required=True);parser.add_argument('--raw',type=Path,required=True);parser.add_argument('--chronology',type=Path,required=True);parser.add_argument('--reuse-complete-render',action='store_true');parser.add_argument('--reuse-stills',action='store_true');parser.add_argument('--stop-after-stills',action='store_true');args=parser.parse_args()
 if args.reuse_complete_render and (args.reuse_stills or args.stop_after_stills):parser.error('Complete-render reuse cannot be combined with still-preflight flags')
 prepare(args.blender,args.raw,args.chronology,not args.reuse_complete_render,args.reuse_stills,args.stop_after_stills)
