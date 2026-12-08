"""Local integrity, delivery-grid, footprint and storage checks for the study."""
from pathlib import Path
import hashlib
import json
import sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
SOURCE=ROOT/'assets/source/cinematics/fire_veinhold/environment/main_island/material_study'
DEST=ROOT/'assets/story/fire_veinhold_material_study'

def compact_black_caps(path):
    """Find the compact jet-black cap cutouts observed in the rejected Gallery frames.

    The rejected planar cutouts covered 360–1,164 logical pixels. A 46-pixel
    compact natural crevice shadow in the corrected moonlit frame is not that
    defect. Keep a 200-pixel lower bound, then test actual rejected controls.
    Thin outline strokes and long vertical geological fissures are not cap shapes.
    This is a specific regression detector, not a general darkness/likeness score.
    """
    with Image.open(path) as image:
        pixels=image.convert('RGB')
        black={(x,y) for y in range(200,320) for x in range(480)
               if max(pixels.getpixel((x,y)))<=3}
    found=[]
    while black:
        first=black.pop();pending=[first];component=[first]
        while pending:
            x,y=pending.pop()
            for neighbor in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if neighbor in black:black.remove(neighbor);pending.append(neighbor);component.append(neighbor)
        if len(component)<200:continue
        xs,ys=zip(*component);width=max(xs)-min(xs)+1;height=max(ys)-min(ys)+1
        if width>=8 and height>=6 and .65<=width/height<=8 and len(component)/(width*height)>=.45:
            found.append({'pixels':len(component),'bbox':[min(xs),min(ys),max(xs)+1,max(ys)+1]})
    return found

def check():
    cfg=json.loads((SOURCE/'scene_config.json').read_text());contract=json.loads((SOURCE/'reference_contract.json').read_text());m=json.loads((DEST/'manifest.json').read_text())
    assert m['candidate_id']==cfg['candidate_id'] and m['fps']==60
    assert m['palette_quantizer']==cfg['presentation_palette']['quantizer']=='exact_rgb_nearest_24bit'
    frozen_bytes=(SOURCE/'source_freeze.json').read_bytes();frozen=json.loads(frozen_bytes)
    assert m['source_freeze_sha256']==hashlib.sha256(frozen_bytes).hexdigest()
    assert m['blend_sha256']==hashlib.sha256((SOURCE/'material_study.blend').read_bytes()).hexdigest()
    for item in frozen['files']:
        assert hashlib.sha256((ROOT/item['path']).read_bytes()).hexdigest()==item['sha256'],item['path']
    cast_bytes=(SOURCE/'cast_source_freeze.json').read_bytes()
    assert m['cast_source_freeze_sha256']==hashlib.sha256(cast_bytes).hexdigest()
    for item in json.loads(cast_bytes)['files']:
        assert hashlib.sha256((ROOT/item['path']).read_bytes()).hexdigest()==item['sha256'],item['path']
    assert {str(p.relative_to(DEST)) for p in DEST.rglob('*.png')}==set(m['files'])
    assert len(m['cases'])==31
    assert len(m['files'])==990
    assert sum(c['duration'] for c in m['cases'])==72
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
    from tools.export_fire_veinhold_material_study import check_sample_floors
    sample_floors=check_sample_floors(DEST)
    for case in m['cases']:
        assert len(case['frames']) in (1,round(case['duration']*60)+1)
        assert case['reduced_frame'] in case['frames']
    water=next(c for c in m['cases'] if c['id']=='water_loop_motion')
    assert water['frames'][0]==water['frames'][240]==water['frames'][480]
    assert water['frames'][:240]==water['frames'][240:480]
    for light in ['neutral','moonlit']:
        assert not compact_black_caps(DEST/f'cast_middle_{light}.png'), 'Known black cap artifact returned'
    paths=[p for folder in [SOURCE,DEST] for p in folder.rglob('*') if p.is_file() and not p.name.endswith('.blend1') and '__pycache__' not in p.parts]
    total=sum(p.stat().st_size for p in paths)
    assert total<=cfg['budgets']['committed_bytes'],f'Source/playback budget exceeded: {total}'
    assert not any((ROOT/'.github/workflows').glob('*')),'Unexpected Actions workflows; audit before publication'
    report={'pass':True,'candidate_id':m['candidate_id'],'manifest_sha256':hashlib.sha256((DEST/'manifest.json').read_bytes()).hexdigest(),'source_freeze_sha256':m['source_freeze_sha256'],'blend_sha256':m['blend_sha256'],'cases':len(m['cases']),'unique_logical_frames':len(m['files']),'duration_seconds':72,'logical_grid':[480,320],'nearest_output':[960,640],'fixed_palette_colors':len(palette)//3,'source_and_playback_bytes':total,'source_and_playback_budget_bytes':cfg['budgets']['committed_bytes'],'water_loop_repetitions':2,'sample_floor_control_RGB':sample_floors,'github_actions_used':False}
    print(json.dumps(report,indent=2));return report
if __name__=='__main__':check()
