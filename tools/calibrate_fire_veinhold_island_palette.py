"""Fit one fixed128-color full-island palette from actual rendered material IDs.

The compact bay's accepted palette remains unchanged. Diagnostic masks select
surface pixels; they are never substituted for beauty renders or game captures.
"""
from pathlib import Path
import argparse,json,subprocess,sys
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.fire_veinhold_island_assets import SOURCE,REVIEW,sha,config,source_check
from tools.export_fire_veinhold_material_study import _ramp,ExactPaletteQuantizer
COUNTS={'basalt':20,'rust_ash':10,'crater_ash':10,'foreland_tuff':14,'seawater':24,'foliage':14,'cast':30,'sky':4,'extremes':2}

def eroded_role(mask,color):
 selected=np.all(mask==color,axis=2);valid=selected.copy()
 for dy in [-1,0,1]:
  for dx in [-1,0,1]:valid&=np.roll(np.roll(selected,dy,axis=0),dx,axis=1)
 valid[0,:]=False;valid[-1,:]=False;valid[:,0]=False;valid[:,-1]=False;return valid

def calibrate(blender,raw,output=REVIEW/'palette_masks',capture=True):
 c=config();source_sha=source_check();blend_sha=sha(SOURCE/'main_island.blend');proof=json.loads((raw/'raw_proof_report.json').read_text());assert proof['candidate_id']==c['candidate_id'] and proof['blend_sha256']==blend_sha and proof['source_freeze_sha256']==source_sha
 if capture:subprocess.run([blender,'-b','-t','5','--python-exit-code','1',str(SOURCE/'main_island.blend'),'--python',str(SOURCE/'capture_palette_masks.py'),'--','--raw',str(raw),'--output',str(output)],cwd=ROOT,check=True)
 masks=json.loads((output/'capture.json').read_text());assert masks['candidate_id']==c['candidate_id'] and masks['blend_sha256']==blend_sha and masks['source_freeze_sha256']==source_sha and masks['source_unchanged'];assert masks['raw_proof_report_sha256']==sha(raw/'raw_proof_report.json');assert set(masks['views'])==set(c['palette_training_views'])
 samples={role:{light:[] for light in ['neutral','moonlit']} for role in masks['role_colors']};raw_arrays=[];bindings=[]
 for name,item in masks['views'].items():
  assert sha(output/item['file'])==item['sha256'] and sha(raw/(name+'.png'))==item['source_rgb_sha256']==proof['rendered_files'][name+'.png']
  with Image.open(output/item['file']) as image:mask=np.asarray(image.convert('RGB'))
  with Image.open(raw/(name+'.png')) as image:rgb=np.asarray(image.convert('RGB'))
  assert mask.shape==rgb.shape==(320,480,3);light='neutral' if name.endswith('_neutral') else 'moonlit';raw_arrays.append(rgb)
  for role,color in masks['role_colors'].items():
   pixels=rgb[eroded_role(mask,color)]
   if len(pixels):samples[role][light].append((name,pixels))
  bindings.append({'view':name,'source_rgb_sha256':item['source_rgb_sha256'],'mask_sha256':item['sha256']})
 def pixels(role,light=None,names=None):
  entries=[(name,values) for key,items in samples[role].items() if light is None or key==light for name,values in items if names is None or name in names]
  assert entries,('Missing required palette-training role',role,light,names)
  values=np.concatenate([p for _,p in entries]);assert len(values)>0;return values[::max(1,len(values)//200000)]
 colors=[(0,0,0),(255,255,255)]
 for light in ['neutral','moonlit']:colors.extend(_ramp(pixels('basalt',light),10))
 for role in ['rust_ash','crater_ash']:colors.extend(_ramp(pixels(role),10))
 for light in ['neutral','moonlit']:colors.extend(_ramp(pixels('foreland_tuff',light),7))
 colors.extend(_ramp(pixels('seawater',names={'shoreline_neutral','shoreline_moonlit'}),16))
 colors.extend(_ramp(pixels('seawater','neutral',{'hero_wnw_neutral'}),4));colors.extend(_ramp(pixels('seawater','moonlit',{'hero_wnw_moonlit','merovar_night','reverse_night'}),4))
 for light in ['neutral','moonlit']:colors.extend(_ramp(pixels('foliage',light),7))
 cast_colors=[];old_cfg=json.loads((SOURCE.parent/'material_study/scene_config.json').read_text())
 for actor in old_cfg['cast']:
  with Image.open(ROOT/actor['file']) as image:rgba=np.asarray(image.convert('RGBA'))
  values=rgba[:,:,:3][rgba[:,:,3]>=128]
  if actor['name']=='Lucan':
   r,g,b=values.astype(float).T;red=values[(r>65)&(r>g*1.45)&(r>b*1.3)];cast_colors.extend(_ramp(values,7))
   for low,high in [(0,115),(115,155),(155,256)]:cast_colors.extend(_ramp(red[(red[:,0]>=low)&(red[:,0]<high)],1))
  else:cast_colors.extend(_ramp(values,10))
 colors.extend(cast_colors)
 for light in ['neutral','moonlit']:colors.extend(_ramp(pixels('sky',light),2))
 # MEDIANCUT may return fewer entries for a nearly uniform sky ramp.
 # Unused semantic slots join the balanced-material fill below.
 assert sum(COUNTS.values())==128 and len(colors)<=128
 unique=list(dict.fromkeys(colors));balanced=np.concatenate([pixels(role)[::4] for role in samples])
 if len(unique)<128:
  for color in _ramp(balanced,128):
   if color not in unique:unique.append(color)
   if len(unique)==128:break
 assert len(unique)==128 and all(color in unique for color in cast_colors)
 palette=Image.new('P',(1,1));palette.putpalette([channel for color in unique for channel in color]);target=ROOT/c['palette'];target.write_text(json.dumps(palette.getpalette())+'\n')
 old_palette=Image.new('P',(1,1));old_palette.putpalette(json.loads((SOURCE.parent/'material_study/palette.json').read_text()));old=ExactPaletteQuantizer(old_palette);new=ExactPaletteQuantizer(palette);errors={}
 for role in samples:
  values=pixels(role);image=Image.fromarray(values.reshape(1,-1,3));a=np.asarray(old.quantize(image).convert('RGB')).reshape(-1,3).astype(float);b=np.asarray(new.quantize(image).convert('RGB')).reshape(-1,3).astype(float);values=values.astype(float)
  errors[role]={'sample_pixels':len(values),'old_mean_absolute_rgb_error':float(np.abs(a-values).mean()),'new_mean_absolute_rgb_error':float(np.abs(b-values).mean()),'old_channel_bias':(a-values).mean(axis=0).tolist(),'new_channel_bias':(b-values).mean(axis=0).tolist()}
 assert errors['foreland_tuff']['new_mean_absolute_rgb_error']<errors['foreland_tuff']['old_mean_absolute_rgb_error'],'Foreland fit did not improve'
 report={'pass':True,'candidate_id':c['candidate_id'],'blend_sha256':blend_sha,'source_freeze_sha256':source_sha,'raw_proof_report_sha256':sha(raw/'raw_proof_report.json'),'semantic_mask_manifest':str((output/'capture.json').relative_to(ROOT)),'semantic_mask_manifest_sha256':sha(output/'capture.json'),'palette_sha256':sha(target),'palette_colors':128,'semantic_slot_budget':COUNTS,'protected_cast_ramp_colors':len(cast_colors),'protected_cast_ramps_present':True,'training_views':bindings,'rgb_error_diagnostics':errors,'limits':['One fixed table for all stills/motion; no per-frame palette or dithering.','Palette is a post-render presentation input bound by the delivery manifest and final review freeze, not a Blender rendering input.','Error diagnostics do not substitute for independent likeness judgments.']}
 (SOURCE/'palette_calibration.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'candidate_id':c['candidate_id'],'palette_colors':128,'foreland_error':errors['foreland_tuff']},indent=2));return report

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--blender',required=True);parser.add_argument('--raw',type=Path,required=True);parser.add_argument('--output',type=Path,default=REVIEW/'palette_masks');parser.add_argument('--reuse-masks',action='store_true');args=parser.parse_args();calibrate(args.blender,args.raw,args.output,not args.reuse_masks)
