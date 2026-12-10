"""Build a complete local review packet; never assigns scores or publishes.

Still preflight is explicitly incomplete. Resume only matching frozen inputs;
missing pictures are rendered, and a stale or incomplete bank cannot pass.
"""
from pathlib import Path
import argparse,json,re,subprocess,sys,shutil,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import fire_veinhold_fortress_assets as assets
from tools import review_fire_veinhold_fortress as review
NEGATIVES={'cropped_anchor_camera':'complete intake anchor framing','filled_keep_porch':'keep entry recess','filled_reservoir':'reservoir open interior/floor','blocked_gate':'18x8 traffic prism blocked','lifted_supports':'support not grounded','moved_reservoir':'structural bounds','swapped_bridgeheads':'bridgehead actual pad fit','plugged_intake':'intake feed bore blocked','approach_rock':'assembled 18m approach blocked','cropped_heraldry':'complete heraldry framing','occluded_gate_camera':'compound gate camera occluded','deck_gap':'local deck gap/datum'}
def rejected_control(returncode,output,expected):return returncode!=0 and re.search(r'^AssertionError:.*'+re.escape(expected),output,re.MULTILINE) is not None

def run_negative_controls(blender):
    result={'candidate_id':assets.config()['candidate_id'],'source_freeze_sha256':assets.source_check(),'blend_sha256':assets.sha(assets.SOURCE/'fortress_assembly.blend'),'controls':[]};before=result['blend_sha256']
    for defect,diagnostic in NEGATIVES.items():
        command=[blender,'-b','-t','5','--python-exit-code','1',str(assets.SOURCE/'fortress_assembly.blend'),'--python',str(assets.SOURCE/'inspect_scene.py'),'--','--negative',defect,'--output',str(Path('/tmp')/('fortress-negative-'+defect+'.json'))]
        p=subprocess.run(command,cwd=ROOT,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);record={'defect':defect,'exit_code':p.returncode,'expected_diagnostic':diagnostic,'output_tail':p.stdout[-5000:],'rejected':rejected_control(p.returncode,p.stdout,diagnostic),'source_unchanged':assets.sha(assets.SOURCE/'fortress_assembly.blend')==before};assert record['rejected'] and record['source_unchanged'],record;result['controls'].append(record)
    (assets.REVIEW/'negative_controls.json').write_text(json.dumps(result,indent=2)+'\n')

def prepare(blender,raw,chronology,stop_after_stills=False,reuse_stills=False,reuse_motion=False):
    assert (ROOT/'tests/test_fire_veinhold_fortress.py').is_file(),'Fortress regression tests must exist before rendering'
    raw.mkdir(parents=True,exist_ok=True);assets.REVIEW.mkdir(parents=True,exist_ok=True);assets.source_check()
    def run(*args,output=None):
        cmd=[sys.executable,*map(str,args)]
        if output:
            with Path(output).open('w') as f:subprocess.run(cmd,cwd=ROOT,check=True,stdout=f,stderr=subprocess.STDOUT)
        else:subprocess.run(cmd,cwd=ROOT,check=True)
    run('tools/build_fire_veinhold_fortress.py','--blender',blender,'--mode','inspect','--output',assets.REVIEW/'scene_inspection.json',output=raw/'inspection.log')
    beacon_command=[blender,'-b','-t','2','--python-exit-code','1',str(assets.SOURCE/'fortress_assembly.blend'),'--python',str(ROOT/'tools/audit_fortress_beacons.py'),'--','--output',str(assets.REVIEW/'beacon_mounts.json')]
    with (raw/'beacon_mount_audit.log').open('w') as log:subprocess.run(beacon_command,cwd=ROOT,check=True,stdout=log,stderr=subprocess.STDOUT)
    command=[blender,'-b','-t','5','--python-exit-code','1',str(assets.SOURCE/'fortress_assembly.blend'),'--python',str(ROOT/'tools/audit_fortress_capture_path.py'),'--','--output',str(assets.REVIEW/'camera_path_validation.json')]
    with (raw/'camera_path_audit.log').open('w') as log:subprocess.run(command,cwd=ROOT,check=True,stdout=log,stderr=subprocess.STDOUT)
    required={n+'.png' for n in assets.proof_names()}
    reports=list(raw.glob('raw_*.json'))
    existing=assets.render_inventory(raw)[0] if reports else {}
    if reuse_stills:assert required<=set(existing),'Complete matching still proof required for --reuse-stills'
    else:
        missing=sorted(n[:-4] for n in required-set(existing))
        for i,batch in enumerate(assets.proof_batches(missing)):
            run('tools/build_fire_veinhold_fortress.py','--blender',blender,'--mode','proof','--segment',','.join(batch),'--output',raw,output=raw/f'proof_{i:02}.log')
    assert required<=set(assets.render_inventory(raw)[0]);assets.calibrate(raw);review.sections()
    if stop_after_stills:
        (assets.REVIEW/'still_preflight.json').write_text(json.dumps({'candidate_id':assets.config()['candidate_id'],'source_freeze_sha256':assets.source_check(),'still_views':len(required),'status':'INCOMPLETE: motion/Gallery/reproduction/final independent reviews pending'},indent=2)+'\n');return
    for segment,duration in assets.config()['motion'].items():
        names={f'{segment}/{i:04}.png' for i in range(round(duration*60)+1)};existing=assets.render_inventory(raw)[0]
        if names<=set(existing):
            assert reuse_motion,'Use --reuse-complete-motion explicitly to reuse motion segments'
        else:
            assert not(names&set(existing)),'Partial motion segment needs explicit --start/--stop completion before preparation resumes'
            run('tools/build_fire_veinhold_fortress.py','--blender',blender,'--mode','render','--segment',segment,'--output',raw,output=raw/(segment+'.log'))
    assets.export(raw)
    (assets.REVIEW/'still_preflight.json').unlink(missing_ok=True)
    reports=assets.REVIEW/'render_reports';reports.mkdir(exist_ok=True)
    for p in raw.glob('raw_*.json'):shutil.copyfile(p,reports/p.name)
    run_negative_controls(blender);review.reproduce(blender,raw)
    from tools.capture_fire_veinhold_material_study import capture
    capture(assets.REVIEW,True,entry_id='fire_veinhold_fortress_study')
    finish_packet(chronology)

def finish_packet(chronology):
    review.validate_captured_inputs()
    from tools.analyze_fire_veinhold_material_motion import analyze
    analyze(assets.REVIEW,chronology,bank=assets.BANK,segments=list(assets.config()['motion']),loop_segments=assets.config()['loop_segments'],event_state_bindings=review.alarm_event_bindings())
    review.compare()
    from tools.play_fire_veinhold_material_study import play
    play(assets.REVIEW/'wall_clock_validation.json',entry_id='fire_veinhold_fortress_study')
    tests=['tests/test_fire_veinhold_fortress.py','tests/test_material_study.py','tests/test_material_study_gallery.py','tests/test_material_study_review_gate.py','tests/test_main_island_review.py','tests/test_gallery_session.py','tests/test_gallery_catalogue.py','tests/test_gallery_ui.py'];log=assets.REVIEW/'tests.log';junit=assets.REVIEW/'tests.xml'
    with log.open('w') as f:p=subprocess.run([sys.executable,'-m','pytest','-q',*tests,'--junitxml='+str(junit)],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
    counts={'tests':0,'failures':0,'errors':0}
    for suite in ET.parse(junit).getroot().iter('testsuite'):
        for k in counts:counts[k]+=int(suite.get(k,0))
    result={'pytest_exit_code':p.returncode,'junit_counts':counts,'test_log':log.name,'test_log_sha256':assets.sha(log),'github_actions_used':False};(assets.REVIEW/'local_checks.json').write_text(json.dumps(result,indent=2)+'\n');assert p.returncode==0,result
    review.validate_technical();review.freeze()

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--blender',default='blender');p.add_argument('--raw',type=Path,required=True);p.add_argument('--chronology',type=Path,required=True);p.add_argument('--stop-after-stills',action='store_true');p.add_argument('--reuse-stills',action='store_true');p.add_argument('--reuse-complete-motion',action='store_true');p.add_argument('--resume-captured',action='store_true');a=p.parse_args();finish_packet(a.chronology) if a.resume_captured else prepare(a.blender,a.raw,a.chronology,a.stop_after_stills,a.reuse_stills,a.reuse_complete_motion)
