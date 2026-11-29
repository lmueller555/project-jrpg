"""Export whole ImageGen drawings at Ice Reaper pixel density.

No anatomy is constructed here. Source cells are uniformly nearest-sampled,
translated onto fixed canvases and selected on the existing 60Hz shot clocks.
The approved Ice Reaper banks are reference inputs and are never overwritten.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SOURCE = ROOT/'assets/source/cinematics/fire_veinhold/pixel_cast'
STORY = ROOT/'assets/story/fire_veinhold_opening'
DENSITY = 80/1.8
VIEWS = {'side': .32, 'front': .29, '30': .28, '45': .25, '60': .22, '80': .20, 'top': .20}
GUARDS = ('left_back', 'left_front', 'right_mid', 'right_back')
GENERATIONS = {
 'frozen_front': 'exec-99e80b66-a33f-4bcd-ac2f-5db4abe802b4',
 'frozen_high': 'exec-710f4d85-4cc5-41b5-b101-ca229e61650c',
 'lucan_side': 'exec-58bd3849-3477-4eb8-8364-e43c822f0018',
 'lucan_front': 'exec-197917e8-34c7-4c1a-80c0-23174ccac0c1',
 'lucan_30': 'exec-81eedeb7-174d-427c-bfd8-ed4ff873df4e',
 'lucan_45': 'exec-006c5431-76f8-4df9-92b4-2829ba69fb31',
 'lucan_60': 'exec-f3ef0aca-196c-4c53-8ed4-1703efff9ae5',
 'lucan_80': 'exec-60c87b09-3d33-4aff-9a8c-d61e339c738b',
 'rejected_front_bias_80': 'exec-23b651a0-578c-4602-a2f3-f4cfc087562b',
 'lucan_top': 'exec-575e1360-37e8-49d1-804e-52ce215a3b9a',
}


def encoded(value):
    return (json.dumps(value, indent=2, allow_nan=False)+'\n').encode()


def png(image):
    stream = BytesIO();image.save(stream, format='PNG', compress_level=6)
    return stream.getvalue()


def digest(payload):
    return sha256(payload).hexdigest()


def cell_box(image, index, cols, rows):
    x, y = index % cols, index // cols
    return (round(x*image.width/cols), round(y*image.height/rows),
            round((x+1)*image.width/cols), round((y+1)*image.height/rows))


def cutout(image):
    image = image.convert('RGBA')
    # Binary edges at native pixel size; the raw generated transparency remains
    # available in the master. No hue replacement, palette synthesis or limbs.
    image.putalpha(image.getchannel('A').point(lambda a: 255 if a >= 128 else 0))
    return image


def products():
    outputs = {};registrations = [];banks = {}
    reference = ROOT/'assets/story/ice_reaper_rescue/actors/lucan/ready_side_01.png'
    for view, scale in VIEWS.items():
        path = SOURCE/f'lucan_{view}_master.png'
        master = Image.open(path).convert('RGBA');frames = []
        for index in range(12):
            box = cell_box(master,index,4,3);cell = cutout(master.crop(box))
            bounds = cell.getchannel('A').getbbox()
            if bounds is None: raise ValueError('Empty authored Lucan cell')
            # Crown-of-head registration removes sheet-layout padding without
            # changing body scale. A single scale is shared by each full bank.
            crown = cell.getchannel('A').crop((0,bounds[1],cell.width,bounds[1]+35)).getbbox()
            head_x = (crown[0]+crown[2])/2
            head_y = bounds[1]
            bob = (0,1,0,-1,-2,-1,0,1,0,-1,-2,-1)[index]
            target_y = {'side':36,'front':36,'30':37,'45':43,'60':55,'80':65,'top':65}[view]+bob
            sampled = cell.resize((round(cell.width*scale),round(cell.height*scale)),Image.Resampling.NEAREST)
            origin = (round(64-head_x*scale),round(target_y-head_y*scale))
            frame = Image.new('RGBA',(128,128));frame.alpha_composite(sampled,origin)
            placed = sampled.getchannel('A').getbbox()
            if any((placed[0]+origin[0]<0,placed[1]+origin[1]<0,
                    placed[2]+origin[0]>128,placed[3]+origin[1]>128)):
                raise ValueError(f'Clipped complete drawing {view}:{index}')
            frames.append(png(frame))
            registrations.append({'view':view,'drawing':index,'source':path.name,'cell':list(box),
                'uniform_scale':scale,'source_crown':[head_x,head_y],'origin':list(origin),
                'canvas':[128,128],'anchor':[64,116],'sha256':digest(frames[-1])})
        banks[view] = frames

    # Side uses the existing 30Hz source-sample clock. Front/ascent use60Hz.
    # Each authored drawing is held four DISPLAY ticks in every shot.
    for shot, view, count in (('shot06','side',24),('shot07','front',48)):
        folder = STORY/shot/'characters/lucan_pixel'
        for index, payload in enumerate(banks[view]):
            outputs[folder/f'pose_{index:02d}.png'] = payload
        data = {'version':1,'actor':'lucan','canvas':[128,128],'anchor':[64,116],
            'duration_ms':800,'fps':count/0.8,'drawing_fps':15,'unique_drawings':12,
            'presentation_fps':60,'loop':True,'sampling':'nearest',
            'art_pixels_per_metre':DENSITY,
            'contacts':[{'frame':0,'foot':'near'},{'frame':count//2,'foot':'far'}],
            'frames':[{'file':f'pose_{i//(count//12):02d}.png','duration_ms':800/count}
                      for i in range(count)]}
        if shot == 'shot06': data['drawing_scale'] = 343/80
        outputs[folder/'animation.json'] = encoded(data)
        scene_path = STORY/shot/'scene.json';scene = json.loads(scene_path.read_text())
        next(actor for actor in scene['actors'] if actor['id']=='lucan')['animation'] = 'characters/lucan_pixel/animation.json'
        outputs[scene_path] = encoded(scene)

    from cinematic_bridge_ascent import actor_states_at
    folder = STORY/'shot08/characters/lucan_pixel';hashes = {}
    for view in ('front','30','45','60','80','top'):
        for index,payload in enumerate(banks[view]):
            name = f'{view}_{index:02d}.png';outputs[folder/name] = payload;hashes[name] = digest(payload)
    transition = []
    for index in range(133):
        stage = actor_states_at(index/60)['runners'][0]
        elevation = stage['view_elevation_degrees']
        view = ('front' if elevation < 22 else '30' if elevation < 43 else
                '45' if elevation < 61 else '60' if elevation < 76 else
                '80' if elevation < 86 else 'top')
        name = f'{view}_{stage["frame_index"]//4:02d}.png'
        # Native hair/head centers measured on the exported contact sheets.
        head_y = {'front':47,'30':49,'45':57,'60':80,'80':91,'top':90}[view]
        # A frontal ground anchor cannot be reused under a top-down drawing.
        # Calibrate physical head height to the exact preceding frontal anchor.
        # Register its projection continuously while retaining authored bob. This
        # changes only whole-drawing placement, never proportions or limbs.
        entry_elevation = actor_states_at(0)['runners'][0]['view_elevation_degrees']
        head_height = (116-47)/(DENSITY*math.cos(math.radians(entry_elevation)))
        anchor = [64, head_y+head_height*DENSITY*math.cos(math.radians(elevation))]
        transition.append({'index':index,'file':name,'gait_frame':stage['frame_index'],
                           'authored_view':view,'anchor':anchor})
    profile = {'version':1,'actor':'lucan','canvas':[128,128],'anchor':[64,116],
        'art_pixels_per_metre':DENSITY,'sampling':'nearest','unique_drawings_per_view':12,
        'source_state':'whole_figure_pixel_art','transition_frames':transition,
        'overhead_cycle':{'cycle_ms':800,'drawing_fps':15,
            'frames':[{'file':f'top_{i//4:02d}.png','gait_frame':i,
                       'anchor':[64,90]}
                      for i in range(48)]},
        'source_sha256':hashes}
    outputs[folder/'actorperformance.json'] = encoded(profile)

    frozen_native = {}
    for view, scale in (('front',.19),('high',.15)):
        path = SOURCE/f'frozen_{view}_master.png';master = Image.open(path).convert('RGBA')
        for index,name in enumerate(GUARDS):
            box = cell_box(master,index,2,2);cell = cutout(master.crop(box))
            sampled = cell.resize((round(cell.width*scale),round(cell.height*scale)),Image.Resampling.NEAREST)
            bounds = sampled.getchannel('A').getbbox()
            frame = Image.new('RGBA',(160,160))
            origin = (round(80-(bounds[0]+bounds[2])/2),144-bounds[3])
            frame.alpha_composite(sampled,origin)
            payload = png(frame);outputs[STORY/f'pixel_cast/frozen/{view}_{name}.png'] = payload
            frozen_native[(view,name)] = frame
            registrations.append({'view':view,'guard':name,'source':path.name,'cell':list(box),
                'uniform_scale':scale,'origin':list(origin),'canvas':[160,160],
                'anchor':[80,144],'sha256':digest(payload)})

    # Preserve original screen positions/depth, substituting complete frozen
    # cutouts on the same full-canvas actor planes in the saved Blender stage.
    material_folder = ROOT/'assets/source/cinematics/fire_veinhold/continuation/materials'
    for name in GUARDS:
        original = Image.open(material_folder/f'frozen_guard_{name}.png').convert('RGBA')
        box = original.getchannel('A').getbbox()
        figure = frozen_native[('front',name)]
        figure = figure.crop(figure.getchannel('A').getbbox())
        scale = (box[3]-box[1])/figure.height
        figure = figure.resize((round(figure.width*scale),round(figure.height*scale)),Image.Resampling.NEAREST)
        layer = Image.new('RGBA',original.size)
        layer.alpha_composite(figure,(round((box[0]+box[2]-figure.width)/2),box[3]-figure.height))
        outputs[SOURCE/f'frozen_guard_{name}.png'] = png(layer)

    # Frozen profile keeps the existing live reinforcements by portable reference.
    old = json.loads((STORY/'shot08/guards/guardperformance.json').read_text())
    folder = STORY/'shot08/guards_pixel';frozen = [];hashes = {}
    for row in old['frozen']:
        name = Path(row['source']).stem.removeprefix('frozen_')
        filename = f'frozen_{name}.png';payload = png(frozen_native[('high',name)])
        outputs[folder/filename] = payload;hashes[filename] = digest(payload)
        frozen.append({**row,'source':filename,'cell':[0,0,160,160],
            'anchor':[80,144],'art_pixels_per_metre':DENSITY,'sampling':'nearest'})
    live = old['live']
    live['frames'] = [{**row,'file':'../guards/'+row['file']} for row in live['frames']]
    for row in live['frames']:
        hashes[row['file']] = digest((folder/row['file']).resolve().read_bytes())
    outputs[folder/'guardperformance.json'] = encoded({'version':1,'frozen':frozen,'live':live,'source_sha256':hashes})

    inputs = [reference, ROOT/'assets/story/ice_reaper_rescue/actors/lucan/dash_03.png',
              material_folder/'frozen_bridge_final.png']
    inputs += sorted(SOURCE.glob('*_camera_reference.png'))
    inputs += sorted(SOURCE.glob('*_master.png'))+sorted(SOURCE.glob('*_prompt.txt'))
    provenance = {'version':1,'style_reference':str(reference.relative_to(ROOT)),
        'reference_canvas':[128,128],'reference_anchor':[64,116],'standing_height_pixels':80,
        'construction':'Complete ImageGen drawings. Only recorded cell extraction, bank-wide uniform nearest sampling and whole-figure registration. No articulated anatomy, silhouette warping, frame blending or per-frame height fitting.',
        'animation':'12 unique drawings per800ms; four60Hz display ticks per drawing. Source-sample manifests retain the existing shot clocks.',
        'generations':GENERATIONS,'sources':{str(p.relative_to(ROOT)):digest(p.read_bytes()) for p in inputs},
        'exporter_sha256':digest(Path(__file__).read_bytes()),'registrations':registrations}
    outputs[SOURCE/'provenance.json'] = encoded(provenance)
    return outputs


def main():
    parser = argparse.ArgumentParser(__doc__);parser.add_argument('--check',action='store_true');args = parser.parse_args()
    outputs = products()
    for path,payload in outputs.items():
        if args.check:
            if not path.is_file() or path.read_bytes()!=payload: raise ValueError('Stale pixel cast export: '+str(path.relative_to(ROOT)))
        else:
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(payload)
    print(f'{len(outputs)} whole-drawing pixel cast products reproduce.')


if __name__ == '__main__': main()
