"""Validate, calibrate and transactionally export the exact fortress candidate."""
from pathlib import Path
import json,hashlib,sys,shutil,tempfile,importlib.util
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));SOURCE=ROOT/'assets/source/cinematics/fire_veinhold/environment/main_island/fortress_reservoir';BANK=ROOT/'assets/story/fire_veinhold_fortress_study';REVIEW=ROOT/'docs/reviews/fire_veinhold_fortress'
spec=importlib.util.spec_from_file_location('fortress_contract',SOURCE/'asset_contract.py');contract=importlib.util.module_from_spec(spec);spec.loader.exec_module(contract);sha=contract.sha;config=contract.config;source_check=contract.check_source

def proof_batches(names,max_characters=160):
    batches=[];current=[];size=0
    for name in names:
        if len(name)>max_characters:raise ValueError('Inspection view ID exceeds safe report filename length')
        extra=len(name)+(1 if current else 0)
        if current and size+extra>max_characters:batches.append(current);current=[];size=0
        current.append(name);size+=len(name)+(1 if len(current)>1 else 0)
    if current:batches.append(current)
    return batches

def proof_names():return list(json.loads((SOURCE/'inspection_views.json').read_text()))
def render_inventory(raw):
    freeze=source_check();blend=sha(SOURCE/'fortress_assembly.blend');result={};times=[];cameras={};masks={}
    for path in sorted(Path(raw).glob('raw_*.json')):
        r=json.loads(path.read_text());assert r['candidate_id']==config()['candidate_id'] and r['source_freeze_sha256']==freeze and r['blend_sha256']==blend,('Stale render report',path)
        assert r['source_unchanged']
        for name,digest in r['rendered_files'].items():
            p=Path(raw)/name;assert p.resolve().is_relative_to(Path(raw).resolve()) and sha(p)==digest,name
            with Image.open(p) as im:
                assert im.size==(480,320)
                assert max(hi for lo,hi in im.convert('RGB').getextrema())>8,('Black inspection render',name)
                im.load()
            if name in result:assert result[name]==digest,('Conflicting rendered picture',name)
            result[name]=digest
        times+=r['frame_times_seconds']
        for n,record in r['cameras'].items():
            if n in cameras:assert cameras[n]==record,('Conflicting camera report',n)
            cameras[n]=record
            if n.startswith('low_orbit/'):
                from tools.fire_veinhold_fortress_capture import validate_low_capture
                validate_low_capture(r,n,record)
        for n,record in r.get('semantic_masks',{}).items():
            assert set(record)=={'stone','paving','metal','copper','amber','cloth','warning','geometry'},('Missing semantic group',n)
            for item in record.values():
                path=(Path(raw)/item['path']).resolve();assert path.is_relative_to(Path(raw).resolve()) and path.is_file()
                assert sha(path)==item['sha256'] and item['source_rgb_sha256']==r['rendered_files'].get(n+'.png'),('Stale semantic picture binding',n)
                with Image.open(path) as im:assert im.size==(480,320);im.verify()
            if n.startswith('compound_elevation_'):
                camera=r['cameras'][n]
                assert {'TERRAIN','FITTED_GEOLOGY','SCRUB','SEA'}<=set(camera['excluded_collections']),'Architectural elevation requires explicit terrain isolation'
                assert {'KEEP','B1','B2','C','D','WALLS','RESERVOIR'}<=set(camera['visible_owned_components']),'Architectural elevation is missing compound components'
                with Image.open(Path(raw)/record['geometry']['path']) as im:
                    assert int((np.asarray(im.convert('L'))>=128).sum())>=750,'Architectural elevation has insufficient visible geometry'
            if n in masks:assert masks[n]==record,('Conflicting semantic mask report',n)
            masks[n]=record
    assert result,'No bound raw renders'
    return result,times,cameras,masks

def calibrate(raw):
    from tools.fire_veinhold_fortress_palette import architectural_palette,RAMP_COUNTS
    inventory,_,_,masks=render_inventory(raw);colors=[]
    REVIEW.mkdir(parents=True,exist_ok=True)
    for name in proof_names():
        target=REVIEW/'raw_proof'/(name+'.png');target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(Path(raw)/(name+'.png'),target)
    # Preserve all128 accepted terrain/cast/sky ramps. Add architecture from
    # actual ID-mask pixels in both lights, then freeze one256-entry table.
    old=json.loads((SOURCE.parent/'terrain/palette.json').read_text());colors.extend(tuple(old[i:i+3]) for i in range(0,128*3,3))
    materials={name:[] for name in RAMP_COUNTS};bindings={}
    for view,groups in masks.items():
        if view+'.png' not in inventory:continue
        with Image.open(Path(raw)/(view+'.png')) as im:pixels=np.asarray(im.convert('RGB'))
        for group,record in groups.items():
            assert record['source_rgb_sha256']==inventory[view+'.png'],'Semantic mask belongs to different source picture'
            path=Path(raw)/record['path'];assert sha(path)==record['sha256']
            with Image.open(path) as im:mask=np.asarray(im.convert('L'))>=128
            samples=pixels[mask]
            if len(samples) and group in materials:materials[group].append(samples)
        retained={}
        for group,record in groups.items():
            target=REVIEW/'palette_masks'/view/(group+'.png');target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(Path(raw)/record['path'],target)
            retained[group]={'path':str(target.relative_to(ROOT)),'sha256':sha(target)}
        bindings[view]={'source_rgb_sha256':inventory[view+'.png'],'retained_raw_proof':str((REVIEW/'raw_proof'/(view+'.png')).relative_to(ROOT)),'groups':retained}
    all_pixels=np.concatenate([np.asarray(Image.open(Path(raw)/(n+'.png')).convert('RGB')).reshape(-1,3)[::4] for n in proof_names()])
    colors,policy=architectural_palette(colors,{name:np.concatenate(samples) for name,samples in materials.items()},all_pixels)
    palette=[v for rgb in colors for v in rgb];(SOURCE/'palette.json').write_text(json.dumps(palette)+'\n')
    report={'candidate_id':config()['candidate_id'],'blend_sha256':sha(SOURCE/'fortress_assembly.blend'),'source_freeze_sha256':source_check(),'palette_sha256':sha(SOURCE/'palette.json'),'inherited_palette_sha256':sha(SOURCE.parent/'terrain/palette.json'),'semantic_training':bindings,'ramp_policy':policy,'palette_policy_sha256':sha(ROOT/'tools/fire_veinhold_fortress_palette.py'),'pass':True,'note':'Fixed exact nearest256-color mapping,128 unchanged inherited entries, dedicated paving and measured gray/brown shadow coverage; native independent review still required.'}
    (SOURCE/'palette_calibration.json').write_text(json.dumps(report,indent=2)+'\n');return report

def expected_cases():
    views=json.loads((SOURCE/'inspection_views.json').read_text())
    cases=[{'id':n,'label':('Isolated ' if views[n].get('isolate') else 'Assembly Context ' if n.startswith('elevation_') else '')+n.replace('_',' ').title(),'duration':2.,'frames':[n+'.png'],'reduced_frame':n+'.png'} for n in proof_names()]
    for name,duration in config()['motion'].items():
        frames=[f'{name}/{i:04}.png' for i in range(round(duration*60)+1)];index=30 if name=='alarm_cycle' else 0
        cases.append({'id':name+'_motion','label':name.replace('_',' ').title()+' ·60 FPS','duration':duration,'frames':frames,'reduced_frame':frames[index]})
    return cases

def export(raw):
    from tools.export_fire_veinhold_material_study import ExactPaletteQuantizer
    inventory,times,cameras,masks=render_inventory(raw);cases=expected_cases();names=sorted({n for case in cases for n in case['frames']});assert set(names)<=set(inventory),('Incomplete render bank',set(names)-set(inventory))
    palette=json.loads((SOURCE/'palette.json').read_text());calibration=json.loads((SOURCE/'palette_calibration.json').read_text());assert calibration['pass'] and calibration['blend_sha256']==sha(SOURCE/'fortress_assembly.blend') and calibration['palette_sha256']==sha(SOURCE/'palette.json')
    p=Image.new('P',(1,1));p.putpalette(palette);q=ExactPaletteQuantizer(p);BANK.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.'+BANK.name+'-',dir=BANK.parent) as t:
        stage=Path(t)/'stage';stage.mkdir();files={}
        for n in names:
            target=stage/n;target.parent.mkdir(parents=True,exist_ok=True)
            with Image.open(Path(raw)/n) as im:q.quantize(im).save(target,optimize=True)
            files[n]={'sha256':sha(target),'bytes':target.stat().st_size,'source_raw_sha256':inventory[n]}
        manifest={'version':1,'candidate_id':config()['candidate_id'],'fps':60,'logical_size':[480,320],'presentation_size':[960,640],'source_freeze_sha256':source_check(),'blend_sha256':sha(SOURCE/'fortress_assembly.blend'),'palette_sha256':sha(SOURCE/'palette.json'),'palette_calibration_sha256':sha(SOURCE/'palette_calibration.json'),'palette_quantizer':'exact_rgb_nearest_24bit','capture_recipe_sha256':sha(REVIEW/'capture_recipe.json'),'cases':cases,'files':files}
        (stage/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');check_bank(stage)
        prior=Path(t)/'prior';exists=BANK.exists()
        if exists:BANK.rename(prior)
        try:stage.rename(BANK)
        except BaseException:
            if BANK.exists():shutil.rmtree(BANK)
            if exists:prior.rename(BANK)
            raise
    with Image.open(BANK/'exterior_southwest_moonlit.png') as im:im.resize((320,213),Image.Resampling.NEAREST).crop((0,16,320,196)).save(ROOT/'assets/ui/gallery/fire_veinhold_fortress_study.png')
    REVIEW.mkdir(parents=True,exist_ok=True);(REVIEW/'render_validation.json').write_text(json.dumps({'candidate_id':config()['candidate_id'],'source_freeze_sha256':source_check(),'blend_sha256':sha(SOURCE/'fortress_assembly.blend'),'raw_pictures':inventory,'cameras':cameras,'render_frame_count':len(times),'render_seconds_p95':float(np.percentile(times,95)),'render_seconds_max':max(times),'semantic_masks':masks,'capture_recipe_sha256':sha(REVIEW/'capture_recipe.json')},indent=2)+'\n');return manifest

def delivery_budget_bytes():
    # Disk planning is separate from immutable render inputs. Its measured cap
    # is declared before final review and is bound by the final common freeze.
    path=REVIEW/'delivery_budget.json';record=json.loads(path.read_text());c=config()
    assert record['candidate_id']==c['candidate_id'] and record['source_freeze_sha256']==source_check(),'Delivery budget belongs to different source inputs'
    assert record['planning_target_bytes']==c['budgets']['source_and_playback_bytes'],'Delivery planning baseline differs'
    cap=record['delivery_cap_bytes'];assert type(cap) is int and cap>0 and record['reason'] and record['status']=='declared_for_final_independent_review_before_acceptance','Invalid final delivery budget'
    return cap

def check_bank(bank=BANK):
    m=json.loads((bank/'manifest.json').read_text());assert m['candidate_id']==config()['candidate_id'] and m['source_freeze_sha256']==source_check() and m['blend_sha256']==sha(SOURCE/'fortress_assembly.blend')
    assert m['capture_recipe_sha256']==sha(REVIEW/'capture_recipe.json')
    assert m['cases']==expected_cases(),'Missing or reordered required views/motions'
    assert m['palette_sha256']==sha(SOURCE/'palette.json') and m['palette_calibration_sha256']==sha(SOURCE/'palette_calibration.json')
    names={n for c in m['cases'] for n in c['frames']};assert set(m['files'])==names and {str(p.relative_to(bank)) for p in bank.rglob('*.png')}==names
    palette=json.loads((SOURCE/'palette.json').read_text())
    assert palette[:128*3]==json.loads((SOURCE.parent/'terrain/palette.json').read_text())[:128*3],'Inherited terrain/cast/sky palette changed'
    for n,f in m['files'].items():
        path=bank/n;assert path.resolve().is_relative_to(bank.resolve()) and path.is_file() and sha(path)==f['sha256'] and path.stat().st_size==f['bytes'],n
        with Image.open(path) as im:assert im.mode=='P' and im.size==(480,320) and im.getpalette()==palette
    # Caches/backups excluded; accepted shared terrain is bound and counted separately.
    source_paths=set(contract.source_files())|{SOURCE/n for n in ['source_freeze.json','palette.json','palette_calibration.json','README.md']}|{ROOT/'tools'/n for n in ['build_fire_veinhold_fortress.py','fire_veinhold_fortress_assets.py','prepare_fire_veinhold_fortress.py','review_fire_veinhold_fortress.py','fire_veinhold_fortress_capture.py','audit_fortress_capture_path.py','fire_veinhold_fortress_palette.py','audit_fortress_beacons.py']}|{REVIEW/'capture_recipe.json',REVIEW/'delivery_budget.json'}
    source_bytes=sum(p.stat().st_size for p in source_paths);bank_bytes=sum(p.stat().st_size for p in bank.rglob('*') if p.is_file());assert source_bytes+bank_bytes<=delivery_budget_bytes(),('Source and playback storage budget',source_bytes+bank_bytes,delivery_budget_bytes())
    return {'pass':True,'candidate_id':m['candidate_id'],'source_and_playback_bytes':source_bytes+bank_bytes,'planning_target_bytes':config()['budgets']['source_and_playback_bytes'],'delivery_cap_bytes':delivery_budget_bytes(),'bank_frames':len(names),'manifest_sha256':sha(bank/'manifest.json')}

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['export','check','palette']);p.add_argument('--raw',type=Path);a=p.parse_args()
    if a.mode=='check':print(json.dumps(check_bank(),indent=2))
    elif a.mode=='palette':calibrate(a.raw)
    else:export(a.raw)
