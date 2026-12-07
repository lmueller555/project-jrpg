"""Validate complete local renders, then export the fixed-palette Gallery study."""
from pathlib import Path
import argparse
import ast
import hashlib
import json
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'assets/source/cinematics/fire_veinhold/environment/main_island/material_study'
DEST=ROOT/'assets/story/fire_veinhold_material_study'

def camera_cases():
    tree=ast.parse((SOURCE/'build_scene.py').read_text())
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='proofs' for t in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError('Missing source inspection-camera contract')

def export(raw):
    cfg=json.loads((SOURCE/'scene_config.json').read_text());cameras=camera_cases()
    proof_names=[name+'_'+light for name in cfg['materials'] for light in ['neutral','moonlit']]+list(cameras)
    cases=[];files={}
    for name in proof_names:
        cases.append({'id':name,'label':name.replace('_',' ').title(),'duration':2.,'frames':[name+'.png'],'reduced_frame':name+'.png'})
    for name in cfg['motion']:
        frames=[f'{name}/{i:04}.png' for i in range(241)]
        if name=='water_loop':frames=frames[:-1]*2+[frames[0]]
        cases.append({'id':name+'_motion','label':name.replace('_',' ').title()+(' · Two 4s Loops' if name=='water_loop' else ' · 60 FPS'),'duration':8. if name=='water_loop' else 4.,'frames':frames,'reduced_frame':frames[0]})
    names=sorted({name for case in cases for name in case['frames']})
    # Missing/corrupt input must not partially replace a previously playable study.
    for name in names:
        p=raw/name
        if not p.is_file():raise ValueError('Incomplete Blender render bank: '+name)
        with Image.open(p) as im:
            if im.size!=(480,320):raise ValueError('Wrong logical render size: '+name)
            im.verify()
    with Image.open(raw/'water_loop/0000.png') as a,Image.open(raw/'water_loop/0240.png') as b:
        if a.convert('RGB').tobytes()!=b.convert('RGB').tobytes():raise ValueError('Water loop endpoint differs from phase zero')
    board=Image.new('RGB',(480*4,320*((len(proof_names)+3)//4)))
    for i,name in enumerate(proof_names):
        with Image.open(raw/(name+'.png')) as im:board.paste(im.convert('RGB'),(i%4*480,i//4*320))
    palette=board.quantize(colors=cfg['presentation_palette']['colors']-2,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    # Reserve exact black and white for creases, sprite eyes and moon glints.
    palette.putpalette(palette.getpalette()[:126*3]+[0,0,0,255,255,255])
    DEST.mkdir(parents=True,exist_ok=True)
    for name in names:
        p=DEST/name;p.parent.mkdir(parents=True,exist_ok=True)
        with Image.open(raw/name) as im:im.convert('RGB').quantize(palette=palette,dither=Image.Dither.NONE).save(p,optimize=True)
        files[name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
    (SOURCE/'palette.json').write_text(json.dumps(palette.getpalette())+'\n')
    manifest={'version':1,'candidate_id':'material-study-r3','fps':60,'logical_size':[480,320],'presentation_size':[960,640],'inspection_cameras':cameras,'palette_sha256':hashlib.sha256((SOURCE/'palette.json').read_bytes()).hexdigest(),'cases':cases,'files':files}
    (DEST/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    # Remove only known disposable outputs from earlier local authoring passes.
    for name in ['geometry_report.json','water_loop/0240.png']:
        p=DEST/name
        if p.is_file() and name not in files:p.unlink()
    with Image.open(DEST/'coast_neutral.png') as im:
        im.resize((320,213),Image.Resampling.NEAREST).crop((0,16,320,196)).save(ROOT/'assets/ui/gallery/fire_veinhold_material_study.png')
    print('Exported',len(cases),'cases,',len(files),'unique source frames;',round(sum(f['bytes'] for f in files.values())/2**20,2),'MiB')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--raw-dir',type=Path,required=True);export(p.parse_args().raw_dir)
