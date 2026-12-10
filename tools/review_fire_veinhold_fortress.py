"""Local evidence and immutable three-independent-review gate for the fortress."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys
from PIL import Image,ImageDraw,ImageOps
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import fire_veinhold_fortress_assets as assets
from tools import review_fire_veinhold_main_island as shared_review
from tools.check_frozen_material_study import validate_review_reports,MIN_TOTAL,FLOORS
SOURCE=assets.SOURCE;REVIEW=assets.REVIEW;BANK=assets.BANK;sha=assets.sha
EXCLUDED={'README.md','freeze.json','reviewer_1.json','reviewer_2.json','reviewer_3.json','merge_gate.json'}
BASE='9b80cf51b4b58d6111b684b38a4ee63104cf1f22'
def changed_paths(base=BASE):
    names=set(subprocess.check_output(['git','diff','--name-only',base],cwd=ROOT,text=True).splitlines()+subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines())
    return {n for n in names if not(Path(n).parent==REVIEW.relative_to(ROOT) and Path(n).name in EXCLUDED)}
def mode(p):return '120000' if p.is_symlink() else '100755' if p.stat().st_mode&0o111 else '100644'
def validate_reproduction(folder=REVIEW):
    r=json.loads((folder/'saved_scene_reproduction.json').read_text());proof=json.loads((folder/'render_validation.json').read_text())
    target=(folder/r['render']).resolve();assert target.is_relative_to(folder.resolve()) and target.is_file()
    assert sha(target)==r['render_sha256'] and r['reference_raw_sha256']==proof['raw_pictures']['exterior_southwest_moonlit.png']
    raw=folder/'raw_proof/exterior_southwest_moonlit.png';assert sha(raw)==r['reference_raw_sha256']
    with Image.open(target) as saved,Image.open(raw) as source:
        assert saved.size==source.size==(480,320) and saved.convert('RGB').tobytes()==source.convert('RGB').tobytes(),'Saved reproduction RGB differs from retained proof'
    assert r['candidate_id']==proof['candidate_id'] and r['blend_sha256']==proof['blend_sha256'] and r['source_freeze_sha256']==proof['source_freeze_sha256'] and r['RGB_exact'] and r['pass']

def reproduce(blender,raw):
    output=REVIEW/'saved_scene';output.mkdir(parents=True,exist_ok=True)
    subprocess.run([sys.executable,'tools/build_fire_veinhold_fortress.py','--blender',blender,'--mode','reproduce','--output',str(output)],cwd=ROOT,check=True)
    target=output/'saved_scene_exterior_southwest_moonlit.png';reference=raw/'exterior_southwest_moonlit.png'
    with Image.open(target) as a,Image.open(reference) as b:assert a.convert('RGB').tobytes()==b.convert('RGB').tobytes(),'Saved assembly default render differs from proof'
    r={'pass':True,'candidate_id':assets.config()['candidate_id'],'source_freeze_sha256':assets.source_check(),'blend_sha256':sha(SOURCE/'fortress_assembly.blend'),'RGB_exact':True,'render':str(target.relative_to(REVIEW)),'render_sha256':sha(target),'reference_raw_sha256':sha(reference),'scope':'Default saved assembly opened and rendered without builder, posing or relighting.'}
    (REVIEW/'saved_scene_reproduction.json').write_text(json.dumps(r,indent=2)+'\n')

def sections():
    data=json.loads((REVIEW/'scene_inspection.json').read_text());out=REVIEW/'sections';out.mkdir(exist_ok=True);records=[]
    for name,points in data['sections'].items():
        image=Image.new('RGB',(480,320),'#101925');draw=ImageDraw.Draw(image)
        length=219.98 if name=='reservoir_diameter' else 43.98;scale=min(440/length,230/35);x0=(480-length*scale)/2;bottom=275
        project=lambda x,z:(x0+(x+(21.99 if name=='gate_arch' else 0))*scale,bottom-(z-35)*scale)
        top=[project(p['x'],p['top_z']) for p in points if p['top_z'] is not None];draw.line(top,fill='#d0a557',width=2)
        if name=='gate_arch':
            arch=[project(p['x'],p['ceiling_z']) for p in points if abs(p['x'])<8.99 and p['ceiling_z'] is not None];draw.line(arch,fill='#80c4d4',width=2)
            draw.rectangle([project(-9,43)[0],project(-9,43)[1],project(9,35)[0],project(9,35)[1]],outline='#b5d1d7',width=1)
        for z in [35,36,43,55,67]:
            y=project(0,z)[1];draw.text((8,y-8),str(z)+'m',fill='#a8bccb')
        draw.text((10,8),name.replace('_',' ').upper(),fill='white');draw.text((10,25),'Actual saved geometry raycasts / equal metric axes',fill='#c4d2db');draw.text((10,300),'Amber: upper surface. Cyan: arch ceiling /18x8 clearance.' if name=='gate_arch' else 'Floor nominal+36; rib relief and pylons remain geometry.',fill='#a8bccb')
        target=out/(name+'.png');image.save(target);records.append({'file':str(target.relative_to(REVIEW)),'sha256':sha(target),'source_inspection_sha256':sha(REVIEW/'scene_inspection.json')})
    (REVIEW/'sections.json').write_text(json.dumps({'candidate_id':data['candidate_id'],'blend_sha256':data['blend_sha256'],'sections':records},indent=2)+'\n')

def required_comparison_cases():
    directions=['south','southeast','east','northeast','north','northwest','west','southwest'];details=['approach_merovar','approach_damar','courtyard_overview','reservoir_exterior','reservoir_interior','extraction','trestle','gate_merovar_side','gate_damar_side']
    return {f'exterior_{d}_{s}' for d in directions for s in ['neutral','moonlit']}|{f'{d}_{s}' for d in details for s in ['neutral','moonlit']}|{'moonlit_alert'}|{'compound_elevation_'+d for d in ['south','north','east','west']}

def required_overlay_cases():return {f'exterior_{d}_{s}' for d in ['south','southeast','east','northeast','north','northwest','west','southwest'] for s in ['neutral','moonlit']}|{'plan'}|{'compound_elevation_'+d for d in ['south','north','east','west']}

def validate_comparison_coverage(data):
    assert {v['case'] for v in data['comparisons']}==required_comparison_cases() and len(data['comparisons'])==len(required_comparison_cases()),'Missing/duplicated reference comparison'
    assert {v['case'] for v in data['silhouette_overlays']}==required_overlay_cases() and len(data['silhouette_overlays'])==len(required_overlay_cases()),'Missing/duplicated silhouette overlay'

def compare():
    game=json.loads((REVIEW/'game_validation.json').read_text());ref=SOURCE/'reference';records=[];pairs=[]
    card={'south':(20,65,750,493),'east':(790,65,1515,493),'north':(20,545,750,958),'west':(790,545,1515,958)};diag={'northwest':(20,65,750,493),'northeast':(790,65,1515,493),'southeast':(20,545,750,958),'southwest':(790,545,1515,958)}
    for mapping,file in [(card,'03A_exterior_cardinal_R1.png'),(diag,'03B_exterior_diagonal_R2.png')]:
        for name,crop in mapping.items():
            for state in ['neutral','moonlit']:pairs.append(('exterior_'+name+'_'+state,ref/file,crop,'Illustrative camera approximate; measured controls own dimensions.'))
    for name,file,crop in [('approach_merovar','04_ground_approaches_R1.png',(20,110,750,495)),('approach_damar','04_ground_approaches_R1.png',(790,110,1520,495)),('courtyard_overview','04_ground_approaches_R1.png',(20,540,1520,970)),('reservoir_exterior','05_reservoir_extraction_R2.png',(10,70,730,530)),('reservoir_interior','05_reservoir_extraction_R2.png',(740,70,1520,530)),('extraction','05_reservoir_extraction_R2.png',(10,555,730,968)),('trestle','05_reservoir_extraction_R2.png',(750,555,1520,817)),('gate_merovar_side','02_elevations_sections_R2.png',(1295,660,1518,877)),('gate_damar_side','02_elevations_sections_R2.png',(1295,660,1518,877))]:
        for state in ['neutral','moonlit']:pairs.append((name+'_'+state,ref/file,crop,'Interior reference is a labeled cutaway; candidate remains intact.' if name=='reservoir_interior' else 'Measured geometry; illustration is a detail/appearance target.'))
    for name,crop in [('south',(125,75,1515,255)),('north',(125,270,1515,446)),('west',(125,465,755,623)),('east',(775,465,1425,623))]:
        pairs.append(('compound_elevation_'+name,ref/'02_elevations_sections_R2.png',crop,'Isolated compound profile; exact numeric proportions, not painted-contour registration.'))
    pairs.append(('moonlit_alert',ref/'06_materials_operating_states_R2.png',(1026,90,1520,530),'Same candidate architecture; only warning state differs.'))
    out=REVIEW/'comparisons';out.mkdir(exist_ok=True)
    for case,path,crop,note in pairs:
        actual=REVIEW/game['normal'][case]['game_capture'];assert sha(actual)==game['normal'][case]['game_capture_sha256'];board=Image.new('RGB',(1920,704),'#101925');draw=ImageDraw.Draw(board)
        with Image.open(path) as im:
            im=ImageOps.contain(im.convert('RGB').crop(crop),(960,640),Image.Resampling.NEAREST);board.paste(im,((960-im.width)//2,56+(640-im.height)//2))
        with Image.open(actual) as im:board.paste(im.convert('RGB'),(960,56))
        draw.text((8,8),'APPROVED REFERENCE /'+path.name,fill='white');draw.text((968,8),'ACTUAL NATIVE GALLERY /'+case,fill='white');draw.text((8,30),note+' Aspect preserved; no perspective warp.',fill='#a8bccb')
        target=out/(case+'.png');board.save(target,optimize=True);records.append({'case':case,'reference':str(path.relative_to(ROOT)),'reference_sha256':sha(path),'reference_crop':crop,'game_capture':str(actual.relative_to(REVIEW)),'game_capture_sha256':sha(actual),'comparison':str(target.relative_to(REVIEW)),'comparison_sha256':sha(target)})
    overlays=[]
    # Overlay exact approved envelopes on actual geometry masks. It is labeled as
    # a construction overlay, not a certified contour trace of generated paintings.
    reports=[json.loads(p.read_text()) for p in (REVIEW/'render_reports').glob('raw_proof*.json')]
    for r in reports:
        for case,lines in r['envelope_projection'].items():
            if case not in required_overlay_cases():continue
            record=r['semantic_masks'][case]['geometry'];mask=REVIEW/'palette_masks'/case/'geometry.png';assert sha(mask)==record['sha256']
            with Image.open(mask) as im:
                board=Image.new('RGB',(480,320),'#101925');board.paste('#9cabb5',(0,0,480,320),im.convert('L'));draw=ImageDraw.Draw(board)
                for points in lines:draw.line([tuple(p) for p in points],fill='#d7a75b',width=1)
            target=out/('envelope_'+case+'.png');board.save(target);overlays.append({'case':case,'file':str(target.relative_to(REVIEW)),'sha256':sha(target),'kind':'Actual structural silhouette plus projected approved building envelopes; not painted-contour registration.'})
    # Actual Ice Reaper style/cast calibration comparison, clearly separate from
    # geometric reference matching.
    cast=REVIEW/game['normal']['cast_calibration_moonlit']['game_capture'];ice=ROOT/'docs/reviews/ice_reaper_scene_awakening/final.png';board=Image.new('RGB',(1920,690),'#101925');draw=ImageDraw.Draw(board)
    for i,path in enumerate([ice,cast]):
        with Image.open(path) as im:
            picture=ImageOps.contain(im.convert('RGB'),(960,640),Image.Resampling.NEAREST);board.paste(picture,(i*960+(960-picture.width)//2,45+(640-picture.height)//2))
    draw.text((8,8),'ICE REAPER PIXEL STYLE / existing cast art',fill='white');draw.text((968,8),'FORTRESS ASSEMBLY / actual unchanged cast art',fill='white');board.save(out/'ice_reaper_style.png',optimize=True)
    (REVIEW/'comparisons.json').write_text(json.dumps({'comparisons':records,'silhouette_overlays':overlays,'style':{'file':'comparisons/ice_reaper_style.png','sha256':sha(out/'ice_reaper_style.png'),'ice_reaper_reference_sha256':sha(ice)}},indent=2)+'\n')

def validate_temporal_identity(report,manifest,manifest_sha,source_sha):
    assert report['candidate_id']==manifest['candidate_id'],'Temporal report names a different candidate'
    assert report['manifest_sha256']==manifest_sha,'Temporal report names a different playback manifest'
    assert report['source_freeze_sha256']==source_sha==manifest['source_freeze_sha256'],'Temporal report names different source inputs'
    assert report['fps']==manifest['fps']==60,'Temporal sample rate differs'

def validate_beacon_report(report,source_sha,blend):
    assert report['pass'] and report['source_unchanged'] and report['candidate_id']==assets.config()['candidate_id']
    assert report['source_freeze_sha256']==source_sha and report['blend_sha256']==blend,'Stale beacon mount evidence'
    assert report['audit_script_sha256']==sha(ROOT/'tools/audit_fortress_beacons.py'),'Beacon audit changed'
    control=json.loads((SOURCE/'reference/construction_controls_R1.json').read_text());x,y,w,h=control['fixed_site']['world_xywh'];radius=control['proposed']['corner_towers']['footprint_width']/2
    expected={(x+radius,y+radius),(x+radius,y+h-radius),(x+w-radius,y+radius),(x+w-radius,y+h-radius)}
    corners=report['corners'];assert len(corners)==4 and {tuple(v['center_xy']) for v in corners}==expected,'Missing corner mount evidence'
    for corner in corners:
        assert abs(corner['tower_top_m']-control['proposed']['corner_towers']['height'])<=.05
        assert len(corner['platform_tops_m'])==4 and all(abs(z-27)<=.05 for z in corner['platform_tops_m'])
        assert corner['side_glass_bottom_m']-max(corner['platform_tops_m'])>.25
        caps=corner['platform_cap_faces'];assert len(caps)==1 and caps[0]['material']=='fv_copper' and abs(caps[0]['height_m']-27)<.005,'Corner platform coincident caps'
        assert len(corner['clear_core_rays'])==5,'Missing side/upper glass core evidence'
        assert {tuple(ray['outward_normal']) for ray in corner['clear_core_rays']}=={(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1)},'Missing or duplicated glass direction'
        for ray in corner['clear_core_rays']:
            assert ray['material']=='fv_warning' and sum((a-b)**2 for a,b in zip(ray['first_hit'],ray['glass_center']))<.15**2,'Beacon core occluded'
    expected={'buried_warning_lens':'beacon glass core occluded','coincident_platform_cap':'corner platform coincident caps'}
    negatives=report['negative_controls'];assert len(negatives)==2 and {n['defect'] for n in negatives}==set(expected)
    for negative in negatives:
        assert negative['rejected'] and negative['exit_code']!=0
        assert any(line.startswith('AssertionError:') and expected[negative['defect']] in line for line in negative['output_tail'].splitlines()),'Wrong damaged-crown failure'

def validate_captured_inputs():
    c=assets.config();bank=assets.check_bank();m=json.loads((BANK/'manifest.json').read_text());source_sha=assets.source_check();blend=sha(SOURCE/'fortress_assembly.blend')
    scene=json.loads((REVIEW/'scene_inspection.json').read_text());assert scene['pass'] and scene['candidate_id']==c['candidate_id'] and scene['source_freeze_sha256']==source_sha and scene['blend_sha256']==blend
    validate_beacon_report(json.loads((REVIEW/'beacon_mounts.json').read_text()),source_sha,blend)
    r=json.loads((REVIEW/'render_validation.json').read_text());assert r['candidate_id']==c['candidate_id'] and r['source_freeze_sha256']==source_sha and r['blend_sha256']==blend and r['render_seconds_p95']<=c['budgets']['render_p95_seconds']
    for n,f in m['files'].items():assert f['source_raw_sha256']==r['raw_pictures'][n],('Bank/raw binding differs',n)
    from tools import fire_veinhold_fortress_capture as capture_recipe
    path_audit=json.loads((REVIEW/'camera_path_validation.json').read_text())
    assert path_audit['pass'] and path_audit['candidate_id']==c['candidate_id'] and path_audit['source_freeze_sha256']==source_sha and path_audit['blend_sha256']==blend and path_audit['source_unchanged']
    assert path_audit['capture_recipe']==capture_recipe.signature() and path_audit['audit_script_sha256']==sha(ROOT/'tools/audit_fortress_capture_path.py')
    assert path_audit['sample_count']==301 and [v['index'] for v in path_audit['samples']]==list(range(301)) and min(v['clearance_m'] for v in path_audit['samples'])>5 and min(v['frame_margin'] for v in path_audit['samples'])>.025
    assert path_audit['old_arc_negative_control'] and r['capture_recipe_sha256']==m['capture_recipe_sha256']==sha(REVIEW/'capture_recipe.json')
    cal=json.loads((SOURCE/'palette_calibration.json').read_text());assert cal['pass'] and cal['source_freeze_sha256']==source_sha and cal['palette_sha256']==m['palette_sha256'] and cal['blend_sha256']==blend
    from tools.fire_veinhold_fortress_palette import known_color_checks,RAMP_COUNTS
    assert cal['palette_policy_sha256']==sha(ROOT/'tools/fire_veinhold_fortress_palette.py'),'Palette policy changed after training'
    assert cal['inherited_palette_sha256']==sha(SOURCE.parent/'terrain/palette.json'),'Inherited palette changed after training'
    assert cal['ramp_policy']['protected_inherited_entries']==128 and cal['ramp_policy']['semantic_ramp_slots']==RAMP_COUNTS
    assert cal['ramp_policy']['warning_state_slots']=={'bright_core':1,'active_red_face':3,'unlit':2},'Missing warning state ramp separation'
    assert cal['ramp_policy']['neutral_reserved_slots']==10 and cal['ramp_policy']['cool_reserved_slots']==10 and cal['ramp_policy']['warm_shadow_reserved_slots']==12,'Architectural value/hue reservations differ'
    assert cal['ramp_policy']['cool_luma_range']==160 and cal['ramp_policy']['cool_actual_colors'],'Missing measured cool-slate ramp'
    rgb=json.loads((SOURCE/'palette.json').read_text());assert cal['ramp_policy']['known_color_checks']==known_color_checks([rgb[i:i+3] for i in range(0,len(rgb),3)])
    for view,item in cal['semantic_training'].items():
        assert sha(ROOT/item['retained_raw_proof'])==item['source_rgb_sha256']==r['raw_pictures'][view+'.png']
        for record in item['groups'].values():assert sha(ROOT/record['path'])==record['sha256']
    capture=json.loads((REVIEW/'game_validation.json').read_text());assert capture['candidate_id']==c['candidate_id'] and capture['manifest_sha256']==sha(BANK/'manifest.json')
    shared_review.validate_gallery_bindings(capture,m,REVIEW,BANK);shared_review.validate_window_picture(capture,m,REVIEW,BANK);motion={name:round(seconds*60) for name,seconds in c['motion'].items()};shared_review.validate_media_bindings(capture,motion,REVIEW)
    negatives=json.loads((REVIEW/'negative_controls.json').read_text());assert negatives['candidate_id']==c['candidate_id'] and negatives['source_freeze_sha256']==source_sha and negatives['blend_sha256']==blend
    assert {v['defect'] for v in negatives['controls']}=={'cropped_anchor_camera','filled_keep_porch','filled_reservoir','blocked_gate','lifted_supports','moved_reservoir','swapped_bridgeheads','plugged_intake','approach_rock','cropped_heraldry','occluded_gate_camera','deck_gap'} and all(v['rejected'] and v['source_unchanged'] and v['expected_diagnostic'] in v['output_tail'] for v in negatives['controls'])
    validate_reproduction()
    return {'config':c,'bank':bank,'manifest':m,'source_sha':source_sha,'blend':blend}

def alarm_event_bindings():
    report=json.loads((REVIEW/'render_validation.json').read_text());count=round(assets.config()['motion']['alarm_cycle']*60);states=[];first=None
    for index in range(count+1):
        camera=report['cameras'][f'alarm_cycle/{index:04}'];expected=3 if (index//30)%2 else 0
        assert camera['warning_strength']==expected and camera['window_strength']==2,'Recorded alarm/window clock differs from authored state sequence'
        pose={key:camera[key] for key in ['position','rotation_euler','lens','type','ortho_scale']}
        if first is None:first=pose
        assert pose==first,'Discrete alarm seam comparison requires the same fixed camera'
        states.append(camera['warning_strength'])
    return {'alarm_cycle':{'states':states[:-1],'source_report_sha256':sha(REVIEW/'render_validation.json'),'source_field':'cameras.alarm_cycle.warning_strength'}}

def validate_technical():
    context=validate_captured_inputs();c=context['config'];bank=context['bank'];m=context['manifest'];source_sha=context['source_sha'];blend=context['blend'];motion={name:round(seconds*60) for name,seconds in c['motion'].items()}
    temporal=json.loads((REVIEW/'temporal_metrics.json').read_text());validate_temporal_identity(temporal,m,sha(BANK/'manifest.json'),source_sha);assert set(temporal['sequences'])==set(c['motion']);shared_review.validate_temporal_bindings(temporal,m,BANK,c['loop_segments'])
    assert temporal.get('event_state_bindings')==alarm_event_bindings(),'Alarm seam metadata is not bound to the actual rendered clock'
    guard=temporal['sequences']['alarm_cycle']['loop_boundary_guard'];assert guard['reference_kind']=='recorded_state_transition' and guard['matching_transition_indices']==[60,120,180] and .75<=guard['seam_to_matching_transition_ratio']<=1.25
    played=json.loads((REVIEW/'wall_clock_validation.json').read_text());assert played['pass_check'] and played['candidate_id']==c['candidate_id'] and played['peak_cache_frames']<=16 and played['manifest_sha256']==sha(BANK/'manifest.json') and played['draw_timing']['p95_within_target']
    checks=json.loads((REVIEW/'local_checks.json').read_text());assert checks['pytest_exit_code']==0 and checks['junit_counts']['tests']>0 and checks['junit_counts']['failures']==checks['junit_counts']['errors']==0 and sha(REVIEW/checks['test_log'])==checks['test_log_sha256']
    for item in json.loads((REVIEW/'sections.json').read_text())['sections']:assert sha(REVIEW/item['file'])==item['sha256'] and item['source_inspection_sha256']==sha(REVIEW/'scene_inspection.json')
    comparisons=json.loads((REVIEW/'comparisons.json').read_text());validate_comparison_coverage(comparisons)
    for item in comparisons['comparisons']:
        assert sha(ROOT/item['reference'])==item['reference_sha256'] and sha(REVIEW/item['game_capture'])==item['game_capture_sha256'] and sha(REVIEW/item['comparison'])==item['comparison_sha256']
    for item in comparisons['silhouette_overlays']:assert sha(REVIEW/item['file'])==item['sha256']
    assert sha(REVIEW/comparisons['style']['file'])==comparisons['style']['sha256']
    stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,avg_frame_rate,nb_frames','-of','json',str(REVIEW/'gallery_motion.mp4')],text=True))['streams'][0];assert (stream['width'],stream['height'])==(960,640) and stream['avg_frame_rate']=='60/1' and int(stream['nb_frames'])==sum(motion.values())
    return {'pass':True,'candidate_id':c['candidate_id'],'bank':bank,'source_freeze_sha256':source_sha,'blend_sha256':blend}

def freeze():
    result=validate_technical();paths=changed_paths();names=set(paths)
    for f in json.loads((SOURCE/'source_freeze.json').read_text())['accepted_dependencies']:names.add(f['path'])
    names.update(['AGENTS.md','docs/REFERENCE_TO_3D_STANDARD.md','main.py','gallery_session.py','material_study_player.py','tools/check_frozen_material_study.py','tools/review_fire_veinhold_main_island.py','tools/capture_fire_veinhold_material_study.py','tools/play_fire_veinhold_material_study.py','tools/analyze_fire_veinhold_material_motion.py','tools/export_fire_veinhold_material_study.py',str((SOURCE.parent/'terrain/palette.json').relative_to(ROOT))])
    f={'candidate_id':result['candidate_id'],'creator_id':'/root','base_commit':BASE,'source_freeze_sha256':result['source_freeze_sha256'],'scope':json.loads((SOURCE/'reference_contract.json').read_text())['scope'],'changed_paths':sorted(paths),'deleted_paths':sorted(n for n in paths if not (ROOT/n).exists()),'review_protocol':{'overall_minimum':MIN_TOTAL,'category_minima':FLOORS,'effective_minimum':sum(FLOORS.values()),'reviewers':3,'zero_blockers':True,'no_peer_reports_until_all_complete':True,'github_actions_used':False},'files':[{'path':n,'sha256':sha(ROOT/n),'bytes':(ROOT/n).stat().st_size,'git_mode':mode(ROOT/n),'link_target':os.readlink(ROOT/n) if (ROOT/n).is_symlink() else None} for n in sorted(names) if(ROOT/n).is_file()]}
    (REVIEW/'freeze.json').write_text(json.dumps(f,indent=2)+'\n');print(json.dumps({'candidate_id':f['candidate_id'],'frozen_manifest_sha256':sha(REVIEW/'freeze.json'),'files':len(f['files'])},indent=2));return f

def gate():
    path=REVIEW/'freeze.json';f=json.loads(path.read_text());digest=sha(path)
    assert changed_paths(f['base_commit'])==set(f['changed_paths']),'Changed-file set differs from frozen review'
    for item in f['files']:
        p=ROOT/item['path'];assert p.is_file() and sha(p)==item['sha256'] and mode(p)==item['git_mode'] and (os.readlink(p) if p.is_symlink() else None)==item['link_target'],item['path']
    assert all(not(ROOT/n).exists() for n in f['deleted_paths']);validate_technical();reviews=validate_review_reports(f,digest,REVIEW);r={'pass':True,'candidate_id':f['candidate_id'],'frozen_manifest_sha256':digest,'reviews':reviews};(REVIEW/'merge_gate.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));return r
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['reproduce','sections','compare','validate','freeze','gate']);p.add_argument('--blender',default='blender');p.add_argument('--raw',type=Path);a=p.parse_args()
    if a.mode=='reproduce':reproduce(a.blender,a.raw)
    elif a.mode=='sections':sections()
    elif a.mode=='compare':compare()
    elif a.mode=='validate':print(json.dumps(validate_technical(),indent=2))
    elif a.mode=='freeze':freeze()
    else:gate()
