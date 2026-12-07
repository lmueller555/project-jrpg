"""Local integrity, delivery-grid, footprint and storage checks for the study."""
from pathlib import Path
import hashlib
import json
import sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'assets/source/cinematics/fire_veinhold/environment/main_island/material_study'
DEST=ROOT/'assets/story/fire_veinhold_material_study'

def check():
    cfg=json.loads((SOURCE/'scene_config.json').read_text());contract=json.loads((SOURCE/'reference_contract.json').read_text());m=json.loads((DEST/'manifest.json').read_text())
    assert m['candidate_id']=='material-study-r3' and m['fps']==60
    assert len(m['cases'])==27
    assert len(m['files'])==746
    assert sum(c['duration'] for c in m['cases'])==64
    for ref in contract['references']:
        assert hashlib.sha256((ROOT/ref['path']).read_bytes()).hexdigest()==ref['sha256'],ref['path']
    palette=json.loads((SOURCE/'palette.json').read_text())
    assert hashlib.sha256((SOURCE/'palette.json').read_bytes()).hexdigest()==m['palette_sha256']
    for name,record in m['files'].items():
        path=(DEST/name).resolve();assert path.is_relative_to(DEST.resolve())
        assert path.stat().st_size==record['bytes'];assert hashlib.sha256(path.read_bytes()).hexdigest()==record['sha256'],name
        with Image.open(path) as image:
            assert image.size==(480,320) and image.mode=='P',name
            assert image.getpalette()==palette,name
        with Image.open(path) as image:image.verify()
    for case in m['cases']:
        assert len(case['frames']) in (1,round(case['duration']*60)+1)
        assert case['reduced_frame'] in case['frames']
    water=next(c for c in m['cases'] if c['id']=='water_loop_motion')
    assert water['frames'][0]==water['frames'][240]==water['frames'][480]
    assert water['frames'][:240]==water['frames'][240:480]
    paths=[p for folder in [SOURCE,DEST] for p in folder.rglob('*') if p.is_file() and not p.name.endswith('.blend1') and '__pycache__' not in p.parts]
    total=sum(p.stat().st_size for p in paths)
    assert total<=cfg['budgets']['committed_bytes'],f'Source/playback budget exceeded: {total}'
    assert not any((ROOT/'.github/workflows').glob('*')),'Unexpected Actions workflows; audit before publication'
    report={'pass':True,'candidate_id':m['candidate_id'],'cases':len(m['cases']),'unique_logical_frames':len(m['files']),'duration_seconds':64,'logical_grid':[480,320],'nearest_output':[960,640],'fixed_palette_colors':len(palette)//3,'source_and_playback_bytes':total,'source_and_playback_budget_bytes':cfg['budgets']['committed_bytes'],'water_loop_repetitions':2,'github_actions_used':False}
    print(json.dumps(report,indent=2));return report
if __name__=='__main__':check()
