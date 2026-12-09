"""Local whole-island evidence, immutable review freeze and three-report gate."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,sys
from PIL import Image,ImageDraw,ImageOps
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.fire_veinhold_island_assets import SOURCE,BANK,REVIEW,sha,config,source_check,reproduction_check,proof_names
from tools.check_frozen_material_study import validate_review_reports,MIN_TOTAL,FLOORS

EXCLUDED_REVIEW_METADATA={'README.md','freeze.json','reviewer_1.json','reviewer_2.json','reviewer_3.json','merge_gate.json'}
def current_changed_paths(base):
 names=set(subprocess.check_output(['git','diff','--name-only',base],cwd=ROOT,text=True).splitlines()+subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines())
 return {name for name in names if not (Path(name).parent==REVIEW.relative_to(ROOT) and Path(name).name in EXCLUDED_REVIEW_METADATA)}
def git_mode(path):return '120000' if path.is_symlink() else '100755' if path.stat().st_mode&0o111 else '100644'

def validate_media_bindings(capture,motion,folder=REVIEW):
 window=capture['ordinary_window'];assert sha(folder/window['capture'])==window['capture_sha256']
 video=capture['motion_video'];assert video['file']=='gallery_motion.mp4' and sha(folder/video['file'])==video['sha256'] and video['frames']==sum(motion.values())

def diagnostic_ui():
 # Draw only a diagnostic UI stencil, never substitute this for Game captures.
 os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy');os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT','1')
 import pygame,pygame.freetype
 from types import SimpleNamespace
 from ui_style import UIStyle
 if not pygame.font.get_init():pygame.font.init()
 if not pygame.freetype.get_init():pygame.freetype.init()
 game=SimpleNamespace(audio=SimpleNamespace(text_scale=1.,reduced_motion=False));game.ui=UIStyle(game)
 return pygame,game

def study_ui_stencil(manifest,index,reduced=False):
 """Mask exact painted UI pixels; retain all unobscured artwork and borders."""
 import numpy as np
 pygame,game=diagnostic_ui();game.audio.reduced_motion=reduced
 from material_study_player import MaterialStudyPlayer
 scene=MaterialStudyPlayer.__new__(MaterialStudyPlayer);scene.game=game;scene.data=manifest
 scene.cases=[dict(case,label=case.get('label',case['id'])) for case in manifest['cases']]
 total=0.;scene._bounds=[]
 for case in scene.cases:total+=case['duration'];scene._bounds.append(total)
 scene.duration=total;scene.elapsed=0. if index==0 else scene._bounds[index-1];scene.paused=False;scene.focused=True
 sentinel=pygame.Surface((960,640));sentinel.fill((255,0,255));scene.render_frame=lambda:sentinel
 surface=pygame.Surface((960,640));scene.draw(pygame.Surface((480,320)),surface)
 pixels=np.frombuffer(pygame.image.tobytes(surface,'RGB'),dtype=np.uint8).reshape(640,960,3)
 return np.any(pixels!=np.array([255,0,255],dtype=np.uint8),axis=2)

def validate_native_picture(path,picture,manifest,index,reduced=False):
 import numpy as np
 with Image.open(path) as image:
  assert image.size==(960,640)
  actual=np.asarray(image.convert('RGB'));expected=np.asarray(picture)
  visible=~study_ui_stencil(manifest,index,reduced)
  assert np.array_equal(actual[visible],expected[visible]),'Native Gallery picture differs from its rendered source'

def ordinary_window_layout():
 """Use production layout methods to locate the full 1x artwork in the window."""
 from types import SimpleNamespace
 pygame,parent=diagnostic_ui();parent.window=pygame.Surface((960,640))
 from gallery_session import GallerySession
 from main import Game
 session=GallerySession.__new__(GallerySession);session.parent=parent;session.game=None;session._preview_surface=None
 session.back_rect=pygame.Rect(482,5,150,24);session.restart_rect=pygame.Rect(366,5,108,24);session.bar_rect=pygame.Rect(0,0,640,34);session._layout()
 child=SimpleNamespace(window=session._preview_surface,_is_embedded=True,ui_surface=None)
 unused,size,origin=Game._ensure_ui_surface(child)
 factor=min(size[0]//480,size[1]//320);assert factor==1
 rect=pygame.Rect(0,0,480,320);rect.center=child.ui_surface.get_rect().center
 outer=rect.move(origin[0]+session.viewport_rect.x,origin[1]+session.viewport_rect.y)
 return {'window_size':[960,640],'embedded_surface_size':list(size),'viewport_rect':list(session.viewport_rect),'picture_rect':list(rect),'window_picture_rect':list(outer),'integer_picture_scale':factor}

def validate_window_picture(capture,manifest,folder,bank):
 record=capture['ordinary_window'];layout=ordinary_window_layout()
 for key,value in layout.items():assert record[key]==value,('Ordinary window layout mismatch',key)
 name=manifest['cases'][0]['frames'][0]
 assert record['source_frame']==name and record['source_file_sha256']==sha(bank/name)
 assert record['exact_source_rgb_preserved'] and sha(folder/record['capture'])==record['capture_sha256']
 with Image.open(folder/record['capture']) as image,Image.open(bank/name) as source:
  assert image.size==(960,640),'Ordinary window dimensions changed'
  x,y,w,h=layout['window_picture_rect']
  assert image.convert('RGB').crop((x,y,x+w,y+h)).tobytes()==source.convert('RGB').tobytes(),'Ordinary window artwork differs from its 1x bank frame'

def validate_gallery_bindings(capture,manifest,folder,bank):
 assert capture['ui_text_scale']==1.,'Native evidence requires the canonical UI text scale'
 for index,case in enumerate(manifest['cases']):
  record=capture['normal'][case['id']];name=case['frames'][0]
  assert record['source_frame']==name,'Normal capture names a different source frame'
  with Image.open(bank/name) as image:
   picture=image.convert('RGB').resize((960,640),Image.Resampling.NEAREST)
   assert hashlib.sha256(picture.tobytes()).hexdigest()==record['production_picture_sha256'],'Normal production picture differs from its bank frame'
  path=folder/record['game_capture'];assert sha(path)==record['game_capture_sha256']
  validate_native_picture(path,picture,manifest,index)
  if len(case['frames'])==1:continue
  count=round(case['duration']*60);record=capture['reduced_motion'][case['id']]
  assert record['source_frame']==case['reduced_frame'],'Reduced Motion uses a different authored still'
  with Image.open(bank/case['reduced_frame']) as image:
   picture=image.convert('RGB').resize((960,640),Image.Resampling.NEAREST)
   assert hashlib.sha256(picture.tobytes()).hexdigest()==record['production_picture_sha256'],'Reduced Motion production picture differs from its bank frame'
  expected=[f'reduced_motion/{case["id"]}_{i:04}.png' for i in sorted({0,round(case['duration']*30),count-1})]
  assert record['captures']==expected and set(record['capture_sha256'])==set(expected),'Missing Reduced Motion captures'
  assert record['samples']==count and record['unique_source_frames']==record['unique_production_pictures']==1
  for name in expected:
   path=folder/name;assert sha(path)==record['capture_sha256'][name]
   validate_native_picture(path,picture,manifest,index,True)

def validate_temporal_bindings(temporal,manifest,bank,loop_segments):
 import numpy as np
 for case in manifest['cases']:
  if len(case['frames'])==1:continue
  name=case['id'].removesuffix('_motion');count=round(case['duration']*60);sequence=temporal['sequences'][name]
  assert sequence['frames_inspected']==count and sequence['ordered_source_frames']==case['frames'][:count],'Temporal evidence describes a different playback order'
  endpoint=sequence['inclusive_endpoint'];path=bank/case['frames'][count]
  assert endpoint['source_frame']==case['frames'][count] and endpoint['sha256']==sha(path),'Stale inclusive endpoint'
  if name in loop_segments:
   with Image.open(path) as image:final=np.asarray(image.convert('RGB'),dtype=np.float32)/255
   with Image.open(bank/case['frames'][0]) as image:first=np.asarray(image.convert('RGB'),dtype=np.float32)/255
   delta=float(np.abs(final-first).mean())
   assert abs(delta-endpoint['mean_delta_from_start'])<1e-9 and delta<=.5/255,'Rendered loop endpoint does not close'

def reproduce(blender,raw,output=REVIEW):
 output.mkdir(parents=True,exist_ok=True);target=output/'saved_scene_view_01_wnw_moonlit.png';target.unlink(missing_ok=True)
 subprocess.run([sys.executable,'tools/build_fire_veinhold_main_island.py','--blender',blender,'--mode','reproduce','--output',str(output)],cwd=ROOT,check=True)
 with Image.open(target) as a,Image.open(raw/'view_01_wnw_moonlit.png') as b:assert a.convert('RGB').tobytes()==b.convert('RGB').tobytes(),'Saved source does not reproduce proof RGB'
 report={'pass':True,'RGB_exact':True,'candidate_id':config()['candidate_id'],'blend_sha256':sha(SOURCE/'main_island.blend'),'render':target.name,'render_sha256':sha(target),'reference_raw_sha256':sha(raw/'view_01_wnw_moonlit.png'),'limits':'Default saved scene reproduction without builder or relighting; other poses follow frozen camera/light definitions.'}
 (output/'saved_scene_reproduction.json').write_text(json.dumps(report,indent=2)+'\n');return report

def sections(raw,inspection_dir):
 data=json.loads((inspection_dir/'capture.json').read_text());c=config();assert data['candidate_id']==c['candidate_id'] and data['blend_sha256']==sha(SOURCE/'main_island.blend') and data['source_freeze_sha256']==source_check();records={}
 for name,section in data['sections'].items():
  image=Image.new('RGB',(480,320),'#111c29');draw=ImageDraw.Draw(image);scale=440/section['horizontal_length_m'];base=280
  draw.text((12,10),name.upper()+' / actual saved terrain',fill='white');draw.text((12,28),'Equal metric axes; no vertical exaggeration',fill='#d2c6a3')
  for z in [0,35,200,400,500,560,620]:
   y=base-z*scale;draw.line((20,y,460,y),fill='#26374b');draw.text((22,y-10),str(z)+'m',fill='#7790a7')
  points=[(20+p['chainage']*scale,base-p['z']*scale) for p in section['samples']];draw.line(points,fill='#d3aa69',width=2);draw.line((20,base,460,base),fill='#a3b8c9')
  draw.text((20,296),'Chainage along '+('straight SW-NE route' if name=='section_a' else 'bent landing-terrace-intake route'),fill='#d2c6a3')
  target=raw/(name+'.png');image.save(target);records[target.name]=sha(target)
 report={'candidate_id':c['candidate_id'],'blend_sha256':data['blend_sha256'],'source_freeze_sha256':data['source_freeze_sha256'],'scene_measurement_sha256':sha(inspection_dir/'capture.json'),'rendered_files':records,'kind':'Labeled technical diagrams derived from actual saved-mesh raycasts, not beauty renders.'};(raw/'technical_sections_report.json').write_text(json.dumps(report,indent=2)+'\n')
 return report

def compare():
 manifest=json.loads((BANK/'manifest.json').read_text());game=json.loads((REVIEW/'game_validation.json').read_text());assert game['candidate_id']==manifest['candidate_id'] and game['manifest_sha256']==sha(BANK/'manifest.json')
 ref=SOURCE.parent/'reference';pairs=[]
 for view in json.loads((ref/'perspectives/camera_manifest.json').read_text())['cameras']:
  for light in ['neutral','moonlit']:
   # Elevated paintings are neutral; night comparisons are labeled state views.
   if light=='neutral':pairs.append((view['id']+'_'+light,ref/'perspectives'/(view['id']+'.png'),(.02,.08,.98,.93),'Approved neutral perspective; painted camera approximate'))
 for case,image in [('merovar_night','merovar_night_establishing_R1.png'),('reverse_night','ese_reverse_night_establishing_R1.png')]:pairs.append((case,ref/'nighttime'/image,None,'Approved nighttime reference; pixel finish governed by material sheet'))
 for case,path,crop in [('crater_oblique','crater_summit/painted_crater_summit_R2.png',(0,.49,.52,.96)),('crater_floor','crater_summit/painted_crater_summit_R2.png',(.53,.49,.99,.96)),('vent_detail','crater_summit/painted_crater_summit_R2.png',(.53,.49,.99,.96)),('shoreline','shoreline_foreland/painted_shoreline_foreland_R1.png',(0,.08,.5,.5)),('foreland','shoreline_foreland/painted_shoreline_foreland_R1.png',(.5,.08,1,.5)),('outcrop_ground','shoreline_foreland/painted_shoreline_foreland_R1.png',(0,.5,.5,.97)),('merovar_pad','shoreline_foreland/painted_shoreline_foreland_R1.png',(.5,.5,1,.97)),('damar_pad','shoreline_foreland/painted_shoreline_foreland_R1.png',(.5,.5,1,.97))]:
  for state in ['neutral','moonlit']:pairs.append((case+'_'+state,ref/path,crop,'Geometry/detail reference; steam and structures explicitly deferred'))
 records=[]
 for case,path,crop,label in pairs:
  actual=REVIEW/game['normal'][case]['game_capture'];assert sha(actual)==game['normal'][case]['game_capture_sha256'];board=Image.new('RGB',(1920,696),'#101925');draw=ImageDraw.Draw(board)
  with Image.open(path) as im:
   im=im.convert('RGB')
   if crop:im=im.crop(tuple(round(a*b) for a,b in zip(crop,[im.width,im.height,im.width,im.height])))
   image=ImageOps.contain(im,(960,640),Image.Resampling.NEAREST);board.paste(image,((960-image.width)//2,48+(640-image.height)//2))
  with Image.open(actual) as im:board.paste(im.convert('RGB'),(960,48))
  draw.text((8,8),'APPROVED REFERENCE / '+label,fill='white');draw.text((968,8),'ACTUAL NATIVE GALLERY / '+case,fill='white');draw.text((8,28),'Aspect preserved. Measured construction controls govern exact shape and scale.',fill='#a5bbce')
  target=REVIEW/('compare_'+case+'.png');board.save(target,optimize=True);records.append({'case':case,'reference_path':str(path.relative_to(ROOT)),'reference_sha256':sha(path),'reference_crop_normalized':crop,'game_capture':str(actual.relative_to(REVIEW)),'game_capture_sha256':sha(actual),'comparison':target.name,'comparison_sha256':sha(target)})
 masks=json.loads((REVIEW/'silhouettes/capture.json').read_text());overlays=[]
 for case,item in masks['masks'].items():
  target=REVIEW/('silhouette_overlay_'+case+'.png')
  with Image.open(REVIEW/'silhouettes'/item['file']) as mask:
   board=Image.new('RGB',(480,320),'#101925');board.paste('#b2bac1',(0,0,480,320),mask.getchannel('A'));draw=ImageDraw.Draw(board);draw.line([tuple(p) for p in item['projected_coast_controls']],fill='#b19c60',width=1)
   for label,(x,y) in item['projected_landmarks'].items():draw.ellipse((x-2,y-2,x+2,y+2),fill='#79d0d3');draw.text((x+3,y-9),label,fill='white')
   draw.text((5,4),'ACTUAL MESH MASK / projected metric controls',fill='white');draw.text((5,305),'Hidden coast controls remain shown; no beauty override.',fill='#c2bda8');board.resize((960,640),Image.Resampling.NEAREST).save(target,optimize=True)
  overlays.append({'case':case,'file':target.name,'sha256':sha(target)})
 # Existing cast remains unchanged; retain a real Ice Reaper style comparison.
 ir=ROOT/'docs/reviews/ice_reaper_scene_awakening/final.png';board=Image.new('RGB',(2880,690),'#101925');draw=ImageDraw.Draw(board)
 for x,path in [(0,ir),(960,REVIEW/'game/cast_clear_moonlit.png'),(1920,REVIEW/'game/cast_foreland_moonlit.png')]:
  with Image.open(path) as im:im=ImageOps.contain(im.convert('RGB'),(960,640),Image.Resampling.NEAREST);board.paste(im,(x,50))
 draw.text((8,10),'PINNED ICE REAPER FRAME / different scene and light',fill='white');draw.text((968,10),'ACTUAL ISLAND / unobscured original source cast',fill='white');draw.text((1928,10),'ACTUAL ISLAND / complementary foreground occlusion',fill='white');board.save(REVIEW/'ice_reaper_style_comparison.png',optimize=True)
 result={'candidate_id':manifest['candidate_id'],'manifest_sha256':sha(BANK/'manifest.json'),'game_validation_sha256':sha(REVIEW/'game_validation.json'),'comparisons':records,'silhouette_overlays':overlays,'limits':'Painted views are approximate projections; no geometry warping or evidence retouching. Masks are actual saved geometry with labeled diagnostic shader override.'};(REVIEW/'comparison_manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result

def validate_technical_packet():
 c=config();m=json.loads((BANK/'manifest.json').read_text());assert m['candidate_id']==c['candidate_id'];source_check();reproduction_check(REVIEW)
 from tools.fire_veinhold_island_assets import check_bank
 current_asset=check_bank(emit=False)
 for filename in ['asset_validation.json','scene_inspection.json','dressing_inspection.json','negative_controls.json','atlas_validation.json','raw_proof_report.json','raw_render_all_report.json','technical_sections_report.json','game_validation.json','wall_clock_validation.json','temporal_metrics.json','comparison_manifest.json','local_checks.json']:
  r=json.loads((REVIEW/filename).read_text());assert r['candidate_id']==c['candidate_id'],filename
  if 'manifest_sha256' in r:assert r['manifest_sha256']==sha(BANK/'manifest.json'),filename
  if 'blend_sha256' in r:assert r['blend_sha256']==m['blend_sha256'],filename
  if 'source_freeze_sha256' in r:assert r['source_freeze_sha256']==m['source_freeze_sha256'],filename
  if filename in ['asset_validation.json','scene_inspection.json','dressing_inspection.json','negative_controls.json','atlas_validation.json','local_checks.json']:assert r['pass'],filename
  if filename=='asset_validation.json':assert r==current_asset,'Stale packaged asset validation'
 dressing=json.loads((REVIEW/'dressing_inspection.json').read_text());assert dressing['audit_tool_sha256']==sha(ROOT/'tools/check_fire_veinhold_island_dressing.py') and dressing['source_unchanged'] and dressing['maximum_rock_trace_outside_m']<=dressing['declared_trace_tolerance_m']==1. and all(dressing['closed_positive_volume_counts'].values())
 assert set(dressing['closed_positive_volume_counts'])=={'crater_wall_pieces','knoll_bedrock_cells','midscale_masses'}
 atlas=json.loads((REVIEW/'atlas_validation.json').read_text())
 assert atlas['audit_tool_sha256']==sha(ROOT/'tools/verify_fire_veinhold_mineral_atlas.py') and atlas['source_unchanged'] and atlas['reversed_uv_rejected']
 for path,digest in [('image','image_sha256'),('log','log_sha256'),('negative_log','negative_log_sha256')]:assert sha(REVIEW/atlas[path])==atlas[digest]
 with Image.open(REVIEW/atlas['image']) as image:assert image.size==(256,64)
 assert dressing['maximum_sea_datum_coast_error_m']<=1. and dressing['maximum_sea_datum_reverse_error_m']<=1. and all(dressing['coastal_families'].values())
 assert {item['defect'] for item in dressing['negative_controls']}=={'moved_sea_boundary','sea_boundary_spike','secondary_coastal_rock_outside','generic_rock_outside'}
 for item in dressing['negative_controls']:assert item['rejected'] and item['source_unchanged'] and sha(REVIEW/item['log'])==item['log_sha256']
 capture=json.loads((REVIEW/'game_validation.json').read_text())
 assert set(capture['normal'])=={case['id'] for case in m['cases']}
 motion={case['id']:round(case['duration']*60) for case in m['cases'] if len(case['frames'])>1}
 assert set(capture['reduced_motion'])==set(motion)
 assert all(capture[k] for k in ['parent_progress_restored','save_settings_bytes_unchanged','natural_gallery_return'])
 assert capture['peak_cache_frames']<=c['budgets']['cache_frames']
 assert capture['ordinary_window']['exact_source_rgb_preserved']
 validate_media_bindings(capture,motion,REVIEW)
 validate_window_picture(capture,m,REVIEW,BANK)
 validate_gallery_bindings(capture,m,REVIEW,BANK)
 timing=json.loads((REVIEW/'wall_clock_validation.json').read_text())
 assert timing['pass_check'] and timing['natural_gallery_return'] and timing['persistent_state_unchanged']
 assert timing['draw_timing']['p95_ms']<=c['budgets']['playback_p95_ms']
 assert not timing['draw_timing']['encoding_during_measurement']
 assert {case['case'] for case in timing['sequences']}==set(motion)
 assert all(case['max_clock_error_seconds']<.10 for case in timing['sequences'])
 expected_proof={name+'.png' for name in proof_names()}
 expected_motion={name for case in m['cases'] if len(case['frames'])>1 for name in case['frames']}
 for filename,expected in [('raw_proof_report.json',expected_proof),('raw_render_all_report.json',expected_motion),('technical_sections_report.json',{'section_a.png','section_b.png'})]:
  report=json.loads((REVIEW/filename).read_text());assert set(report['rendered_files'])==expected,filename
  for name,digest in report['rendered_files'].items():assert m['files'][name]['source_raw_sha256']==digest,(filename,name)
 masks=json.loads((REVIEW/'silhouettes/capture.json').read_text())
 expected_masks={name for name in proof_names() if name.startswith('view_') and name.endswith('_neutral') or name.startswith('elevation_') or name=='plan_neutral'}
 assert set(masks['masks'])==expected_masks and len(expected_masks)==13
 assert masks['candidate_id']==c['candidate_id'] and masks['blend_sha256']==m['blend_sha256'] and masks['source_freeze_sha256']==m['source_freeze_sha256']
 for item in masks['masks'].values():assert sha(REVIEW/'silhouettes'/item['file'])==item['sha256']
 sections=json.loads((REVIEW/'technical_sections_report.json').read_text());assert sections['scene_measurement_sha256']==sha(REVIEW/'silhouettes/capture.json')
 comparisons=json.loads((REVIEW/'comparison_manifest.json').read_text());assert comparisons['game_validation_sha256']==sha(REVIEW/'game_validation.json')
 assert len(comparisons['comparisons'])==26 and {item['case'] for item in comparisons['silhouette_overlays']}==expected_masks
 for item in comparisons['comparisons']:
  assert sha(ROOT/item['reference_path'])==item['reference_sha256'] and sha(REVIEW/item['game_capture'])==item['game_capture_sha256'] and sha(REVIEW/item['comparison'])==item['comparison_sha256']
 for item in comparisons['silhouette_overlays']:assert sha(REVIEW/item['file'])==item['sha256']
 assert (REVIEW/'ice_reaper_style_comparison.png').is_file()
 calibration=json.loads((SOURCE/'palette_calibration.json').read_text());mask_manifest=ROOT/calibration['semantic_mask_manifest'];assert sha(mask_manifest)==calibration['semantic_mask_manifest_sha256'] and calibration['raw_proof_report_sha256']==sha(REVIEW/'raw_proof_report.json') and calibration['palette_colors']==128 and calibration['protected_cast_ramps_present']
 palette_masks=json.loads(mask_manifest.read_text());assert palette_masks['candidate_id']==c['candidate_id'] and palette_masks['source_freeze_sha256']==m['source_freeze_sha256'] and palette_masks['blend_sha256']==m['blend_sha256']
 assert set(palette_masks['views'])==set(c['palette_training_views'])
 for name,item in palette_masks['views'].items():
  assert sha(mask_manifest.parent/item['file'])==item['sha256'] and item['source_rgb_sha256']==json.loads((REVIEW/'raw_proof_report.json').read_text())['rendered_files'][name+'.png']
 temporal=json.loads((REVIEW/'temporal_metrics.json').read_text());assert set(temporal['sequences'])==set(c['motion'])
 validate_temporal_bindings(temporal,m,BANK,['elevated_orbit'])
 negative=json.loads((REVIEW/'negative_controls.json').read_text());assert {item['defect'] for item in negative['controls']}=={'filled_crater','unsupported_landing'}
 assert all(item['rejected'] and item['source_unchanged'] for item in negative['controls'])
 checks=json.loads((REVIEW/'local_checks.json').read_text());assert checks['pytest_exit_code']==0 and checks['junit_counts']['tests']>0 and checks['junit_counts']['failures']==checks['junit_counts']['errors']==0
 assert sha(REVIEW/checks['test_log'])==checks['test_log_sha256']
 stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,avg_frame_rate,nb_frames','-of','json',str(REVIEW/'gallery_motion.mp4')],text=True))['streams'][0]
 assert (stream['width'],stream['height'])==(960,640) and stream['avg_frame_rate']=='60/1' and int(stream['nb_frames'])==sum(motion.values())
 return c,m

def freeze():
 c,m=validate_technical_packet()
 base='fbf966e254eaf6f0acbcb89e53dc90df6cd22c32';changed=current_changed_paths(base);names=set(changed)
 contract=json.loads((SOURCE/'reference_contract.json').read_text());names.update(r['path'] for r in contract['references']);names.update(['AGENTS.md','main.py','gallery_session.py','material_study_player.py','requirements.txt','requirements-dev.txt','tools/requirements-assets.txt'])
 names.update(['tools/export_fire_veinhold_material_study.py','tools/verify_fire_veinhold_saved_scene.py'])
 names={n for n in names if not (Path(n).parent==REVIEW.relative_to(ROOT) and Path(n).name in EXCLUDED_REVIEW_METADATA)}
 f={'candidate_id':c['candidate_id'],'creator_id':'/root','base_commit':base,'changed_paths':sorted(changed),'deleted_paths':sorted(name for name in changed if not (ROOT/name).is_file()),'scope':contract['scope'],'review_protocol':{'overall_minimum':MIN_TOTAL,'category_minima':FLOORS,'effective_minimum':max(MIN_TOTAL,sum(FLOORS.values())),'reviewers':3,'zero_blockers':True,'no_peer_reports_until_all_complete':True,'github_actions_used':False},'files':[{'path':name,'sha256':sha(ROOT/name),'bytes':(ROOT/name).stat().st_size,'git_mode':git_mode(ROOT/name),'link_target':os.readlink(ROOT/name) if (ROOT/name).is_symlink() else None} for name in sorted(names) if (ROOT/name).is_file()]}
 (REVIEW/'freeze.json').write_text(json.dumps(f,indent=2)+'\n');print(json.dumps({'candidate_id':f['candidate_id'],'files':len(f['files']),'frozen_manifest_sha256':sha(REVIEW/'freeze.json')},indent=2));return f

def gate():
 data=(REVIEW/'freeze.json').read_bytes();f=json.loads(data);digest=hashlib.sha256(data).hexdigest()
 for item in f['files']:assert (ROOT/item['path']).is_file() and sha(ROOT/item['path'])==item['sha256'],item['path']
 validate_technical_packet()
 assert current_changed_paths(f['base_commit'])==set(f['changed_paths']),'Unreviewed PR files added, removed or changed after freeze'
 for item in f['files']:
  path=ROOT/item['path'];assert git_mode(path)==item['git_mode'],('Frozen Git mode changed',item['path'])
  assert (os.readlink(path) if path.is_symlink() else None)==item['link_target'],('Frozen symlink changed',item['path'])
 assert all(not (ROOT/name).exists() for name in f['deleted_paths'])
 reproduction_check(REVIEW);results=validate_review_reports(f,digest,REVIEW);result={'pass':True,'candidate_id':f['candidate_id'],'frozen_manifest_sha256':digest,'reviews':results};print(json.dumps(result,indent=2));return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['reproduce','sections','compare','freeze','gate','temporal','play']);p.add_argument('--raw',type=Path);p.add_argument('--blender',default='blender');p.add_argument('--output',type=Path,default=REVIEW);p.add_argument('--chronology',type=Path);a=p.parse_args()
 if a.mode=='reproduce':assert a.raw;reproduce(a.blender,a.raw,a.output)
 elif a.mode=='sections':assert a.raw;sections(a.raw,a.output)
 elif a.mode=='compare':compare()
 elif a.mode=='freeze':freeze()
 elif a.mode=='gate':gate()
 elif a.mode=='temporal':
  from tools.analyze_fire_veinhold_material_motion import analyze
  analyze(a.output,a.chronology,bank=BANK,segments=list(config()['motion']),loop_segments=['elevated_orbit'])
 elif a.mode=='play':
  from tools.play_fire_veinhold_material_study import play
  play(a.output/'wall_clock_validation.json',entry_id='fire_veinhold_main_island_study')
