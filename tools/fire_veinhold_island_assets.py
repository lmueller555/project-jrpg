"""Full-island frame-bank export and provenance validation, shared by local tools."""
from pathlib import Path
import hashlib,json,shutil,sys,tempfile
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
SOURCE=ROOT/'assets/source/cinematics/fire_veinhold/environment/main_island/terrain'
BANK=ROOT/'assets/story/fire_veinhold_main_island_study';REVIEW=ROOT/'docs/reviews/fire_veinhold_main_island'
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def config():return json.loads((SOURCE/'scene_config.json').read_text())
def source_check():
 f=json.loads((SOURCE/'source_freeze.json').read_text());assert f['candidate_id']==config()['candidate_id']
 for item in f['files']:assert sha(ROOT/item['path'])==item['sha256'],item['path']
 c=config()
 if c.get('far_glint_mask'):
  spec=c['far_glint_mask'];assert json.loads((SOURCE/spec['provenance']).read_text())['sha256']==sha(SOURCE/spec['path']),'Glint mask provenance contradicts actual pixels'
 if c.get('mineral_chips'):
  spec=c['mineral_chips'];assert json.loads((SOURCE/spec['provenance']).read_text())['sha256']==sha(SOURCE/spec['path']),'Mineral chip provenance contradicts actual pixels'
 return sha(SOURCE/'source_freeze.json')
def proof_names():return list(json.loads((SOURCE/'inspection_views.json').read_text()))
def export(raw):
 from tools.export_fire_veinhold_material_study import ExactPaletteQuantizer
 c=config();freeze_sha=source_check();blend_sha=sha(SOURCE/'main_island.blend');views=proof_names();technical=['section_a','section_b'];cases=[]
 for name in views+technical:cases.append({'id':name,'label':name.replace('_',' ').title(),'duration':2.,'frames':[name+'.png'],'reduced_frame':name+'.png'})
 for name,duration in c['motion'].items():
  names=[f'{name}/{i:04}.png' for i in range(round(duration*60)+1)];cases.append({'id':name+'_motion','label':name.replace('_',' ').title()+' · 60 FPS','duration':duration,'frames':names,'reduced_frame':names[0]})
 names=sorted({n for case in cases for n in case['frames']});bindings={}
 for filename,required in [('raw_proof_report.json',{n+'.png' for n in views}),('raw_render_all_report.json',{n for n in names if '/' in n}),('technical_sections_report.json',{n+'.png' for n in technical})]:
  report=json.loads((raw/filename).read_text());assert report['candidate_id']==c['candidate_id'] and report['source_freeze_sha256']==freeze_sha and report['blend_sha256']==blend_sha
  assert set(report['rendered_files'])==required,(filename,len(report['rendered_files']),len(required))
  for name,digest in report['rendered_files'].items():
   assert sha(raw/name)==digest,name
   with Image.open(raw/name) as im:assert im.size==(480,320);im.verify()
   bindings[name]=digest
 calibration=json.loads((SOURCE/'palette_calibration.json').read_text());assert calibration['pass'] and calibration['candidate_id']==c['candidate_id'] and calibration['source_freeze_sha256']==freeze_sha and calibration['blend_sha256']==blend_sha and calibration['palette_sha256']==sha(ROOT/c['palette'])
 palette=Image.new('P',(1,1));palette.putpalette(json.loads((ROOT/c['palette']).read_text()));quantizer=ExactPaletteQuantizer(palette);BANK.parent.mkdir(exist_ok=True,parents=True);files={}
 # Never overwrite pictures referenced by the existing manifest while encoding.
 # Validate the complete sibling bank before promotion; retain the old directory
 # until the new directory is in place so a failed promotion can roll back.
 with tempfile.TemporaryDirectory(prefix='.'+BANK.name+'-export-',dir=BANK.parent) as folder:
  stage=Path(folder)/'candidate';stage.mkdir()
  for name in names:
   target=stage/name;target.parent.mkdir(exist_ok=True,parents=True)
   with Image.open(raw/name) as im:quantizer.quantize(im).save(target,optimize=True)
   files[name]={'sha256':sha(target),'bytes':target.stat().st_size,'source_raw_sha256':bindings[name]}
  manifest={'version':1,'candidate_id':c['candidate_id'],'fps':60,'logical_size':[480,320],'presentation_size':[960,640],'palette_sha256':sha(ROOT/c['palette']),'palette_calibration_sha256':sha(SOURCE/'palette_calibration.json'),'palette_quantizer':'exact_rgb_nearest_24bit','source_freeze_sha256':freeze_sha,'blend_sha256':blend_sha,'cases':cases,'files':files}
  (stage/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
  check_bank(emit=False,bank=stage)
  previous=Path(folder)/'previous';had_previous=BANK.exists()
  if had_previous:BANK.rename(previous)
  try:stage.rename(BANK)
  except BaseException:
   if BANK.exists():shutil.rmtree(BANK)
   if had_previous:previous.rename(BANK)
   raise
 with Image.open(BANK/'view_01_wnw_neutral.png') as im:im.resize((320,213),Image.Resampling.NEAREST).crop((0,16,320,196)).save(ROOT/'assets/ui/gallery/fire_veinhold_main_island_study.png')
 print('Exported',len(cases),'cases;',len(files),'unique frames')
 return manifest

def check_bank(*,emit=True,bank=None):
 bank=BANK if bank is None else Path(bank)
 c=config();m=json.loads((bank/'manifest.json').read_text());assert m['candidate_id']==c['candidate_id'];assert m['source_freeze_sha256']==source_check();assert m['blend_sha256']==sha(SOURCE/'main_island.blend');assert m['palette_quantizer']=='exact_rgb_nearest_24bit';assert m['palette_sha256']==sha(ROOT/c['palette'])
 calibration=json.loads((SOURCE/'palette_calibration.json').read_text());assert calibration['pass'] and calibration['candidate_id']==c['candidate_id'] and calibration['blend_sha256']==m['blend_sha256'] and calibration['source_freeze_sha256']==m['source_freeze_sha256'] and calibration['palette_sha256']==m['palette_sha256'] and sha(SOURCE/'palette_calibration.json')==m['palette_calibration_sha256']
 expected_stills=set(proof_names())|{'section_a','section_b'};assert {x['id'] for x in m['cases'] if len(x['frames'])==1}==expected_stills
 assert len(m['cases'])==len(expected_stills)+4
 case_map={case['id']:case for case in m['cases']};assert len(case_map)==len(m['cases'])
 for name in expected_stills:assert case_map[name]['frames']==[name+'.png']
 for name,duration in c['motion'].items():
  case=case_map[name+'_motion'];assert case['duration']==duration
  assert case['frames']==[f'{name}/{i:04}.png' for i in range(round(duration*60)+1)],('Runtime motion order differs from the rendered path',name)
 palette=json.loads((ROOT/c['palette']).read_text());assert {str(p.relative_to(bank)) for p in bank.rglob('*.png')}==set(m['files'])
 for name,record in m['files'].items():
  p=bank/name;assert p.resolve().is_relative_to(bank.resolve()) and sha(p)==record['sha256'] and p.stat().st_size==record['bytes']
  with Image.open(p) as im:assert im.mode=='P' and im.size==(480,320) and im.getpalette()==palette
 for case in m['cases']:assert len(case['frames']) in (1,round(case['duration']*60)+1) and case['reduced_frame'] in case['frames']
 paths=[p for d in [SOURCE,bank] for p in d.rglob('*') if p.is_file() and '__pycache__' not in p.parts and not p.name.endswith(('.blend1','.blend2'))];total=sum(p.stat().st_size for p in paths);assert total<=c['budgets']['source_and_playback_bytes'],total
 report={'pass':True,'candidate_id':c['candidate_id'],'manifest_sha256':sha(bank/'manifest.json'),'blend_sha256':m['blend_sha256'],'source_freeze_sha256':m['source_freeze_sha256'],'cases':len(m['cases']),'unique_frames':len(m['files']),'duration_seconds':sum(x['duration'] for x in m['cases']),'source_and_playback_bytes':total,'budget_bytes':c['budgets']['source_and_playback_bytes'],'github_actions_used':False}
 if emit:print(json.dumps(report,indent=2))
 return report

def reproduction_check(review=REVIEW):
 r=json.loads((review/'saved_scene_reproduction.json').read_text());raw=json.loads((review/'raw_proof_report.json').read_text());path=(review/r['render']).resolve();assert path.is_relative_to(review.resolve()) and path.is_file()
 assert sha(path)==r['render_sha256'],'Retained reproduction image contradicts its report'
 assert r['reference_raw_sha256']==raw['rendered_files']['view_01_wnw_moonlit.png'],'Reproduction names a different raw proof'
 assert r['candidate_id']==raw['candidate_id'] and r['blend_sha256']==raw['blend_sha256'] and r['pass'] and r['RGB_exact']

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['export','check']);p.add_argument('--raw',type=Path);a=p.parse_args()
 if a.mode=='export':assert a.raw;export(a.raw)
 else:check_bank()
