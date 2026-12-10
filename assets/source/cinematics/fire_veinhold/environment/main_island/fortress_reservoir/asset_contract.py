"""Pure Python provenance shared by Blender rendering and offline validation."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[6]
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def config():return json.loads((HERE/'scene_config.json').read_text())
def source_files():
    return sorted(p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in ['source_freeze.json','palette.json','palette_calibration.json'] and p!=HERE/'README.md' and not p.name.endswith(('.blend1','.blend2')))
def check_approved_references():
    ref=HERE/'reference';approval=json.loads((ref/'approval.json').read_text());contract=json.loads((HERE/'reference_contract.json').read_text());manifest=ref/approval['reference_manifest']['path']
    assert approval['status']=='user_approved_reference_art_and_construction_controls'
    assert sha(manifest)==approval['reference_manifest']['sha256']==contract['reference_manifest_sha256'],'Approved reference target changed'
    for item in json.loads(manifest.read_text())['files']:assert sha(ref/item['path'])==item['sha256'],('Approved reference file changed',item['path'])
    return True
def freeze_source():
    check_approved_references()
    base=HERE.parent/'terrain';terrain=json.loads((base/'source_freeze.json').read_text());dependencies=terrain['files']+[{'path':str((base/'main_island.blend').relative_to(ROOT)),'sha256':sha(base/'main_island.blend')},{'path':str((base/'source_freeze.json').relative_to(ROOT)),'sha256':sha(base/'source_freeze.json')}]
    measurement=ROOT/'docs/reviews/fire_veinhold_main_island/scene_inspection.json';dependencies.append({'path':str(measurement.relative_to(ROOT)),'sha256':sha(measurement)})
    for f in dependencies:
        actual=sha(ROOT/f['path'])
        if f['path']=='assets/source/cinematics/fire_veinhold/environment/main_island/reference/README.md' and actual=='06113113f26ed53a6868988430ff70b28b96e66745513b7f5547274db56a2f1a':
            f['historical_terrain_hash']=f['sha256'];f['sha256']=actual;f['documentation_only_update']='Approved fortress link/status in PR698; no render input changed. Historical terrain freeze remains untouched.'
        assert actual==f['sha256'],f['path']
    data={'candidate_id':config()['candidate_id'],'files':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)} for p in source_files()],'accepted_dependencies':dependencies}
    (HERE/'source_freeze.json').write_text(json.dumps(data,indent=2)+'\n');return sha(HERE/'source_freeze.json')
def check_source():
    check_approved_references()
    data=json.loads((HERE/'source_freeze.json').read_text());assert data['candidate_id']==config()['candidate_id']
    assert {f['path'] for f in data['files']}=={str(p.relative_to(ROOT)) for p in source_files()},'Source file inventory changed'
    for f in data['files']+data['accepted_dependencies']:assert sha(ROOT/f['path'])==f['sha256'],f['path']
    return sha(HERE/'source_freeze.json')
if __name__=='__main__':print(freeze_source())
