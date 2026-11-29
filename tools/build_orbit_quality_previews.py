"""Package the isolated orbit study's actual stills and sampled motion renders."""
from __future__ import annotations
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from PIL import Image,ImageDraw,ImageFont
from tools.prologue_orbit_quality import ROOT,STUDY_REVIEW as OUT,STUDY_SOURCE

PRIMARY=(43,150,300)
CHECKPOINTS=(0,43,98,150,202,300)
LIVE=ROOT/'assets/story/fire_veinhold_opening/continuation/orbit'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def picture(path,size=None):
    with Image.open(path) as source:image=source.convert('RGB')
    return image.resize(size,Image.Resampling.LANCZOS) if size else image


def digest(path):return sha256(path.read_bytes()).hexdigest()


def encode(path,images,size):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{size[0]}x{size[1]}','-r','60','-i','-','-an','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
    try:
        for image in images:p.stdin.write(image.tobytes())
    finally:p.stdin.close()
    if p.wait():raise RuntimeError('Review encoder failed')


def package(stills_only=False):
    display=OUT/'candidate_display';display.mkdir(exist_ok=True)
    for i in CHECKPOINTS:
        picture(OUT/f'candidate/2x/frame_{i:04d}.png',(960,640)).save(display/f'frame_{i:04d}.png')
    board=Image.new('RGB',(1440,3*510),'#102033');pen=ImageDraw.Draw(board)
    for row,i in enumerate(PRIMARY):
        for col,(title,path) in enumerate([('Current production',LIVE/f'frame_{i:04d}.png'),('Candidate: 2x render shown at display size',display/f'frame_{i:04d}.png')]):
            board.paste(picture(path,(720,480)),(col*720,row*510+30))
            pen.text((col*720+12,row*510+8),f'{title} | {i/60:.3f}s',fill='white')
    board.save(OUT/'comparison_board.png')
    if not stills_only:
        # Four-way controlled view separates asset changes from supersampling.
        control=Image.new('RGB',(1920,1340),'#102033');pen=ImageDraw.Draw(control)
        entries=[('A: production / 960x640',LIVE/'frame_0150.png'),('B: original assets / 1920x1280 downsampled',OUT/'control/2x/frame_0150.png'),('C: candidate assets / native 960x640',OUT/'candidate/1x/frame_0150.png'),('D: candidate assets / 1920x1280 downsampled',display/'frame_0150.png')]
        for i,(label,path) in enumerate(entries):
            x=i%2*960;y=i//2*670;control.paste(picture(path,(960,640)),(x,y+30));pen.text((x+12,y+8),label,fill='white')
        control.save(OUT/'resolution_control.png')
    sheet=Image.new('RGB',(1440,700),'#102033');pen=ImageDraw.Draw(sheet)
    for i,tick in enumerate(CHECKPOINTS):
        x=i%3*480;y=i//3*350;sheet.paste(picture(display/f'frame_{tick:04d}.png',(480,320)),(x,y+30))
        pen.text((x+10,y+8),f'Candidate frame {tick}: {tick/60:.3f}s',fill='white')
    sheet.save(OUT/'candidate_checkpoints.png')
    # Fixed, identical image regions. These are enlarged crops, not new asset detail.
    for tick in PRIMARY:
        images=[picture(LIVE/f'frame_{tick:04d}.png'),picture(display/f'frame_{tick:04d}.png')]
        crops=Image.new('RGB',(960,1050),'#102033');pen=ImageDraw.Draw(crops)
        for row,(name,box) in enumerate([('Terrain',(510,300,750,460)),('Architecture',(350,390,590,550)),('Water',(10,230,250,390))]):
            for col,im in enumerate(images):
                crops.paste(im.crop(box).resize((480,320),Image.Resampling.NEAREST),(col*480,row*350+24))
                pen.text((col*480+8,row*350+5),f'{name}: '+('current' if col==0 else 'candidate'),fill='white')
        crops.save(OUT/f'crops_{tick:04d}.png')
    if stills_only:
        print('Packaged the six candidate stills and controlled comparisons.');return
    clips=[('opening_motion',range(0,31)),('side_motion',range(120,181))]
    compact=[];motion=[]
    for name,indices in clips:
        shown=list(indices)[:-1]
        def frames():
            for i in shown:yield picture(OUT/f'candidate/1x/frame_{i:04d}.png')
        encode(OUT/(name+'.mp4'),frames(),(960,640))
        for i in shown[::3]:
            im=Image.new('RGB',(420,304),'#102033');im.paste(picture(OUT/f'candidate/1x/frame_{i:04d}.png',(420,280)),(0,24))
            ImageDraw.Draw(im).text((9,9),f'{name.replace("_"," ")} | compact 20 FPS | source {i/60:.3f}s',fill='white')
            compact.append(im.quantize(colors=64,method=Image.Quantize.MEDIANCUT))
        motion.append({'file':name+'.mp4','first_index':indices.start,'terminal_index':indices.stop-1,'displayed_frames':len(shown),'inclusive_samples':len(indices),'fps':60,'render_size':[960,640],'method':'Actual native candidate camera renders, not interpolated/synthesized views.'})
    strip=Image.new('RGB',(1440,792),'#102033');pen=ImageDraw.Draw(strip)
    for index,tick in enumerate((0,6,12,18,24,30,120,132,144,156,168,180)):
        x=index%4*360;y=index//4*264
        strip.paste(picture(OUT/f'candidate/1x/frame_{tick:04d}.png',(360,240)),(x,y+24))
        pen.text((x+7,y+6),f'Native motion frame {tick} / {tick/60:.3f}s',fill='white')
    strip.save(OUT/'motion_filmstrip.png')
    compact[0].save(OUT/'motion_preview.gif',save_all=True,append_images=compact[1:],duration=[50]*30,loop=0,optimize=True,disposal=2)
    with Image.open(OUT/'motion_preview.gif') as encoded_gif:gif_frames=encoded_gif.n_frames
    records={}
    for variant,scale in [('candidate','2x'),('candidate','1x'),('control','2x'),('control','1x')]:
        folder=OUT/variant/scale
        records[variant+'/'+scale]={'settings':json.loads((folder/'render_settings.json').read_text()),'cameras':json.loads((folder/'cameras.json').read_text()),'frame_sha256':{p.name:digest(p) for p in sorted(folder.glob('frame_*.png'))}}
    candidates=[p for p in OUT.rglob('*') if p.is_file() and p.suffix in ('.png','.mp4','.gif') and 'initial_' not in p.name]
    # Full motion-source images are rebuildable scratch products; retain their
    # hashes above. Commit six high-resolution proof views and encoded evidence.
    retained=[p for p in candidates if '/candidate/1x/frame_' not in str(p) or p.name=='frame_0150.png']
    retained=[p for p in retained if '/candidate/2x/frame_' not in str(p) or int(p.stem.split('_')[-1]) in CHECKPOINTS]
    receipt={'status':'Review study only; no Gallery adoption','renderer_records':records,'motion':motion,
             'gif':{'fps':20,'source_samples':30,'encoded_frames':gif_frames,'seconds':1.5,'note':'Opening 0-.5s followed by side 2-3s; intentional edit between separate tests.'},
             'high_resolution_stills':[1920,1280],'display_size':[960,640],
             'material_density':'Same metres-per-tile as before; 2x source dimensions increase detail, not world size.',
             'resampling':'Lanczos downsample; crop enlargements nearest only for inspection.',
             'preview_builder_sha256':digest(Path(__file__)),
             'packed_scene':{'file':str((STUDY_SOURCE/'scenes/candidate/2x/fire_veinhold_continuation.blend').relative_to(ROOT)),'sha256':digest(STUDY_SOURCE/'scenes/candidate/2x/fire_veinhold_continuation.blend')},
             'artifact_sha256':{str(p.relative_to(ROOT)):digest(p) for p in sorted(retained)},
             'limits':['Silent offline review renders, not live Gallery capture.','Motion proofs are native 960x640; supersampling experiment is in the six 1920x1280 stills.','Only sampled windows are reviewed; full 301-frame orbit and neighboring-shot joins require a later PR.','Existing perspective paintings retain their original resolution; only four newly authored surface materials double in dimensions.']}
    (OUT/'review_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('Packaged six supersampled views, controlled comparison and two native60FPS motion clips.')


def main():
    parser=argparse.ArgumentParser(__doc__);parser.add_argument('--stills-only',action='store_true');args=parser.parse_args();package(args.stills_only)


if __name__=='__main__':main()
