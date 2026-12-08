"""Local merge gate: immutable candidate plus three independent, passing reports."""
from pathlib import Path
import hashlib
import json
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.verify_fire_veinhold_saved_scene import check_reproduction_evidence
REVIEW=ROOT/'docs/reviews/fire_veinhold_material_study'
FLOORS={'silhouette':29,'forms':24,'materials':18,'lighting':14,'detail':9}
MAXIMA={'silhouette':30,'forms':25,'materials':20,'lighting':15,'detail':10}

def check():
    path=REVIEW/'freeze.json';data=path.read_bytes();freeze=json.loads(data);digest=hashlib.sha256(data).hexdigest()
    for item in freeze['files']:
        p=ROOT/item['path'];assert p.is_file(),item['path']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256'],f'Frozen input changed: {p}'
    check_reproduction_evidence(REVIEW)
    identities=set();results=[]
    for number in range(1,4):
        r=json.loads((REVIEW/f'reviewer_{number}.json').read_text())
        assert r['frozen_manifest_sha256']==digest
        assert r['candidate_id']==freeze['candidate_id']
        assert r['reviewer_id']!=freeze['creator_id']
        identities.add(r['reviewer_id'])
        assert r['decision']=='PASS' and not r['blockers'],r['reviewer_id']
        assert set(r['scores'])==set(FLOORS)
        for name,minimum in FLOORS.items():assert minimum<=r['scores'][name]<=MAXIMA[name],(r['reviewer_id'],name)
        assert r['total']==sum(r['scores'].values()) and r['total']>=96,r['reviewer_id']
        results.append({'reviewer':r['reviewer_id'],'total':r['total']})
    assert len(identities)==3
    print(json.dumps({'pass':True,'candidate_id':freeze['candidate_id'],'frozen_manifest_sha256':digest,'reviews':results},indent=2))
if __name__=='__main__':check()
