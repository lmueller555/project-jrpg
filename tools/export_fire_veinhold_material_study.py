"""Validate complete local renders, then export the fixed-palette Gallery study."""
from pathlib import Path
import argparse
import ast
import hashlib
import json
from PIL import Image
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'assets/source/cinematics/fire_veinhold/environment/main_island/material_study'
DEST=ROOT/'assets/story/fire_veinhold_material_study'

class ExactPaletteQuantizer:
    """Map RGB to the fixed palette exactly, without Pillow's coarse RGB cache.

    The approximate lookup amplified sub-level distant-water noise into a
    six-level palette jump. Cache exact 24-bit keys instead; frame order cannot
    change a pixel's nearest palette color. This is an offline export cache.
    """
    def __init__(self, palette):
        self.palette = list(palette.getpalette())
        self.colors = np.asarray(self.palette, dtype=np.int32).reshape(-1, 3)
        self.lookup = np.full(1 << 24, -1, dtype=np.int16)

    def quantize(self, image):
        pixels = np.asarray(image.convert('RGB'), dtype=np.uint8)
        keys = ((pixels[:, :, 0].astype(np.uint32) << 16)
                | (pixels[:, :, 1].astype(np.uint32) << 8)
                | pixels[:, :, 2].astype(np.uint32))
        missing = np.unique(keys[self.lookup[keys] < 0])
        for start in range(0, len(missing), 4096):
            part = missing[start:start + 4096]
            rgb = np.stack([(part >> 16) & 255, (part >> 8) & 255,
                            part & 255], axis=1).astype(np.int32)
            difference = rgb[:, None, :] - self.colors[None, :, :]
            squared = (difference * difference).sum(axis=2, dtype=np.int32)
            self.lookup[part] = squared.argmin(axis=1)
        indices = self.lookup[keys].astype(np.uint8)
        result = Image.frombytes('P', image.size, indices.tobytes())
        result.putpalette(self.palette)
        return result

def camera_cases():
    tree=ast.parse((SOURCE/'build_scene.py').read_text())
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='proofs' for t in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError('Missing source inspection-camera contract')

def _ramp(pixels,count):
    if not len(pixels):raise ValueError('Missing protected palette training pixels')
    image=Image.fromarray(np.asarray(pixels,dtype=np.uint8).reshape(1,-1,3))
    values=image.quantize(colors=count,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).getpalette()[:count*3]
    return [tuple(values[i:i+3]) for i in range(0,len(values),3)]

def make_palette(raw,cfg,proof_names):
    """Protect semantic material/actor ramps rather than weighting only pixel area."""
    arrays={}
    for name in proof_names:
        with Image.open(raw/(name+'.png')) as im:arrays[name]=np.asarray(im.convert('RGB'))
    colors=[(0,0,0),(255,255,255)]
    # Basalt26, ash26, water22, foliage16, cast30, sky6, extremes2 =128.
    for light in ['neutral','moonlit']:
        pixels=np.concatenate([arrays[f'{name}_{light}'].reshape(-1,3) for name in ['dry_basalt','wet_basalt']]).astype(float)
        r,g,b=pixels.T;mask=(b<r*2.8+4)&(r<b*1.45+4)&(g<r*1.7+4)
        colors.extend(_ramp(pixels[mask],13))
    for name in ['red_ash','crater_ash']:
        colors.extend(_ramp(np.concatenate([arrays[f'{name}_{light}'].reshape(-1,3) for light in ['neutral','moonlit']]),13))
    colors.extend(_ramp(np.concatenate([arrays[f'seawater_{light}'].reshape(-1,3) for light in ['neutral','moonlit']]),18))
    # Preserve quiet distant sea colors within the same22 water slots.
    for light in ['neutral','moonlit']:
        colors.extend(_ramp(np.concatenate([arrays['cast_far_'+light][68:90,:,:].reshape(-1,3),arrays['coast_'+light][24:90,:70,:].reshape(-1,3)]),2))
    for light in ['neutral','moonlit']:
        pixels=arrays[f'hardy_scrub_{light}'].reshape(-1,3).astype(float);r,g,b=pixels.T
        mask=(g>r*.85)&(g>b*1.20)&(r>b*1.15)
        colors.extend(_ramp(pixels[mask],8))
    for actor in cfg['cast']:
        with Image.open(ROOT/actor['file']) as image:rgba=np.asarray(image.convert('RGBA'))
        pixels=rgba[:,:,:3][rgba[:,:,3]>=128]
        if actor['name']=='Lucan':
            r,g,b=pixels.astype(float).T;red=pixels[(r>65)&(r>g*1.45)&(r>b*1.3)]
            colors.extend(_ramp(pixels,7))
            for low,high in [(0,115),(115,155),(155,256)]:
                colors.extend(_ramp(red[(red[:,0]>=low)&(red[:,0]<high)],1))
        else:colors.extend(_ramp(pixels,10))
    # Clear sky is a large stable field: preserve its actual gray/night-blue
    # levels so tiny Cycles differences never map to distant pink/black entries.
    for light in ['neutral','moonlit']:
        colors.extend(_ramp(arrays['cast_near_'+light][:40,:,:].reshape(-1,3),3))
    unique=list(dict.fromkeys(colors))
    # Reuse spare slots after exact duplicates for sky and uncommon world shades.
    if len(unique)<128:
        background=np.concatenate([a.reshape(-1,3) for a in arrays.values()])
        for color in _ramp(background,128):
            if color not in unique:unique.append(color)
            if len(unique)==128:break
    unique=(unique+[(0,0,0)]*128)[:128]
    palette=Image.new('P',(1,1));palette.putpalette([value for color in unique for value in color])
    return palette


def check_sample_floors(folder):
    """Reject the observed cached-render black floors, not geological shadows.

    The fixed dry/wet sample cameras have an exposed ash floor in their top-left
    8x8 corner. R18's failed sequential renders turned that whole control patch
    black; isolated saved-scene renders retained ash. This diagnostic is specific
    to those pinned inspection cameras and does not score general brightness.
    """
    values={}
    for material in ['dry_basalt','wet_basalt']:
        for light in ['neutral','moonlit']:
            name=material+'_'+light+'.png'
            with Image.open(folder/name) as image:
                rgb=np.asarray(image.convert('RGB'))[:8,:8].mean(axis=(0,1))
            values[name]=rgb.tolist()
            if rgb.sum()<40:
                raise ValueError('Missing ash sample floor in '+name)
    return values

def export(raw):
    cfg=json.loads((SOURCE/'scene_config.json').read_text());cameras=camera_cases();cast=json.loads((SOURCE/'cast_motion_config.json').read_text())
    proof_names=[name+'_'+light for name in cfg['materials'] for light in ['neutral','moonlit']]+list(cameras)
    cases=[];files={}
    for name in proof_names:
        cases.append({'id':name,'label':name.replace('_',' ').title(),'duration':2.,'frames':[name+'.png'],'reduced_frame':name+'.png'})
    for name in cfg['motion']:
        frames=[f'{name}/{i:04}.png' for i in range(241)]
        if name=='water_loop':frames=frames[:-1]*2+[frames[0]]
        cases.append({'id':name+'_motion','label':name.replace('_',' ').title()+(' · Two 4s Loops' if name=='water_loop' else ' · 60 FPS'),'duration':8. if name=='water_loop' else 4.,'frames':frames,'reduced_frame':frames[0]})
    for name in cast['segments']:
        frames=[f'{name}/{i:04}.png' for i in range(round(cast['duration_seconds']*60)+1)]
        cases.append({'id':name+'_motion','label':name.replace('_',' ').title()+' · 60 FPS',
                      'duration':cast['duration_seconds'],'frames':frames,'reduced_frame':frames[0]})
    names=sorted({name for case in cases for name in case['frames']})
    # Missing/corrupt input must not partially replace a previously playable study.
    for name in names:
        p=raw/name
        if not p.is_file():raise ValueError('Incomplete Blender render bank: '+name)
        with Image.open(p) as im:
            if im.size!=(480,320):raise ValueError('Wrong logical render size: '+name)
            im.verify()
    check_sample_floors(raw)
    camera_evidence=json.loads((raw/'proof_cameras.json').read_text())
    if set(camera_evidence)!=set(proof_names):raise ValueError('Incomplete camera evidence')
    with Image.open(raw/'water_loop/0000.png') as a,Image.open(raw/'water_loop/0240.png') as b:
        if a.convert('RGB').tobytes()!=b.convert('RGB').tobytes():raise ValueError('Water loop endpoint differs from phase zero')
    freeze_bytes=(SOURCE/'source_freeze.json').read_bytes();freeze=json.loads(freeze_bytes)
    freeze_sha=hashlib.sha256(freeze_bytes).hexdigest()
    if freeze['candidate_id']!=cfg['candidate_id']:raise ValueError('Wrong frozen candidate')
    for item in freeze['files']:
        if hashlib.sha256((ROOT/item['path']).read_bytes()).hexdigest()!=item['sha256']:
            raise ValueError('Source changed after freeze: '+item['path'])
    blend_sha=hashlib.sha256((SOURCE/'material_study.blend').read_bytes()).hexdigest()
    cast_freeze_bytes=(SOURCE/'cast_source_freeze.json').read_bytes();cast_freeze=json.loads(cast_freeze_bytes)
    cast_freeze_sha=hashlib.sha256(cast_freeze_bytes).hexdigest()
    if cast_freeze['candidate_id']!=cfg['candidate_id']:raise ValueError('Wrong cast calibration candidate')
    for item in cast_freeze['files']:
        if hashlib.sha256((ROOT/item['path']).read_bytes()).hexdigest()!=item['sha256']:
            raise ValueError('Cast inspection source changed: '+item['path'])
    raw_hashes={}
    for report_name,expected_names in [('geometry_report.json',{name+'.png' for name in proof_names}),
             ('geometry_report_all.json',{f'{segment}/{i:04}.png' for segment in cfg['motion'] for i in range(241)}),
             ('cast_motion_report.json',{f'{segment}/{i:04}.png' for segment in cast['segments'] for i in range(round(cast['duration_seconds']*60)+1)})]:
        report=json.loads((raw/report_name).read_text())
        if (report['candidate_id']!=cfg['candidate_id'] or report['source_freeze_sha256']!=freeze_sha
                or report['blend_sha256']!=blend_sha or set(report['rendered_files'])!=expected_names):
            raise ValueError('Stale or incomplete raw render provenance: '+report_name)
        if report_name=='cast_motion_report.json' and report['cast_source_freeze_sha256']!=cast_freeze_sha:raise ValueError('Stale cast motion provenance')
        for name,digest in report['rendered_files'].items():
            if hashlib.sha256((raw/name).read_bytes()).hexdigest()!=digest:raise ValueError('Raw frame changed: '+name)
            raw_hashes[name]=digest
    palette=make_palette(raw,cfg,proof_names)
    quantizer=ExactPaletteQuantizer(palette)
    DEST.mkdir(parents=True,exist_ok=True)
    for name in names:
        p=DEST/name;p.parent.mkdir(parents=True,exist_ok=True)
        with Image.open(raw/name) as im:quantizer.quantize(im).save(p,optimize=True)
        files[name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'source_raw_sha256':raw_hashes[name]}
    (SOURCE/'palette.json').write_text(json.dumps(palette.getpalette())+'\n')
    manifest={'version':1,'candidate_id':cfg['candidate_id'],'source_freeze_sha256':freeze_sha,'cast_source_freeze_sha256':cast_freeze_sha,'blend_sha256':blend_sha,'fps':60,'logical_size':[480,320],'presentation_size':[960,640],'inspection_cameras':json.loads((raw/'proof_cameras.json').read_text()),'palette_quantizer':cfg['presentation_palette']['quantizer'],'palette_sha256':hashlib.sha256((SOURCE/'palette.json').read_bytes()).hexdigest(),'cases':cases,'files':files}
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
