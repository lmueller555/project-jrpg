"""Review-only full-body loops and production-renderer bridge candidates."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT','1')
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from tools import export_prologue_crown_soldier_side_run as exporter
OUT=exporter.OUT
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def card(frame,slow=False):
 picture=Image.new('RGB',(720,432),'#172638');pen=ImageDraw.Draw(picture)
 pen.text((360,12),'Crown soldier • right-facing run',anchor='mt',font=ImageFont.truetype(FONT,25),fill='white')
 pen.text((360,50),'Quarter speed' if slow else '12 drawings • 800 ms • 60 FPS presentation',anchor='mt',font=ImageFont.truetype(FONT,17),fill='#b7c9db')
 big=frame.resize((512,512),Image.Resampling.NEAREST)
 picture.paste(big,(104,-104),big)
 pen.line((100,360,620,360),fill='#42566c')
 picture.paste(frame,(20,165),frame)
 pen.text((20,300),'Native size',fill='#b7c9db')
 pen.text((360,397),'Review candidate • live Gallery unchanged',anchor='mt',font=ImageFont.truetype(FONT,16),fill='#b7c9db')
 return picture


def video(path,frames,size):
 process=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{size[0]}x{size[1]}','-r','60','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
 try:
  for frame in frames:process.stdin.write(frame.tobytes())
 finally:process.stdin.close()
 if process.wait()!=0:raise RuntimeError('Preview encoding failed')


def previews(frames,registrations):
 import pygame
 from cinematic_bridge_run import CinematicBridgeRun
 normal=[card(frame) for frame in frames];slow=[card(frame,True) for frame in frames]
 for name,pictures,timing in [('side_run.gif',normal,[70,60,70]*4),('side_run_slow.gif',slow,[280,240,280]*4)]:
  pictures[0].save(OUT/name,save_all=True,append_images=pictures[1:],duration=timing,loop=0,optimize=False,disposal=2)
 video(OUT/'side_run.mp4',(normal[(tick//4)%12] for tick in range(240)),(720,432))
 sheet=Image.new('RGB',(1024,864),'#172638');pen=ImageDraw.Draw(sheet)
 for i,frame in enumerate(frames):
  x=i%4*256;y=i//4*288;big=frame.resize((256,256),Image.Resampling.NEAREST);sheet.paste(big,(x,y),big)
  pen.text((x+6,y+260),f'{i:02d} {registrations[i]["phase"]}',fill='white')
 sheet.save(OUT/'contact_sheet.png')
 board=Image.new('RGB',(1200,410),'#172638');pen=ImageDraw.Draw(board)
 sources=[('Approved model',ROOT/'docs/reviews/veinhold_cast_models/exports/crown_soldier_model.png'),
  ('Right profile',OUT/'profile.png'),('Lucan run',ROOT/'assets/story/fire_veinhold_opening/shot06/characters/lucan_pixel/pose_00.png'),
  ('Iselin run',ROOT/'assets/story/fire_veinhold_opening/shot06/characters/iselin_pixel/pose_00.png'),('Soldier run',OUT/'actor/pose_00.png')]
 for i,(label,path) in enumerate(sources):
  im=Image.open(path).convert('RGBA').resize((256,256),Image.Resampling.NEAREST);board.paste(im,(i*240-8,80),im);pen.text((i*240+12,350),label,fill='white')
 pen.text((16,20),'Common anchor and nearest-neighbor display - no per-pose size fitting',fill='white');board.save(OUT/'cast_comparison.png')
 pygame.display.init();pygame.display.set_mode((1,1))
 scene=CinematicBridgeRun(OUT/'bridge_scene.json',allowed_root=ROOT)
 records={}
 try:
  for reduced in (False,True):
   suffix='_reduced_motion' if reduced else '';stills={};samples=[];target=pygame.Surface((960,640))
   def pictures():
    for tick in range(180):
     state=scene.samples(tick/60,reduced_motion=reduced);scene.preload(tick/60,reduced_motion=reduced,blocking=True);scene.draw(target,state)
     picture=Image.frombytes('RGB',(960,640),pygame.image.tobytes(target,'RGB'))
     if tick in (0,36,72,108,144,156,168,174,179):
      stills[tick]=picture.copy();picture.save(OUT/f'bridge{suffix}_{tick:03d}.png')
     actor=next(a for a in state['runners'] if a['id']=='crown_soldier')
     samples.append({'tick':tick,'drawing':actor['frame_index']//2,'cycle_phase':actor['cycle_phase'],'ground_anchor':actor['ground_anchor'],'scale':actor['scale']})
     yield picture
   video(OUT/f'bridge_preview{suffix}.mp4',pictures(),(960,640))
   film=Image.new('RGB',(960,702),'#172638');p=ImageDraw.Draw(film)
   for n,(tick,picture) in enumerate(stills.items()):
    x=n%3*320;y=n//3*234;film.paste(picture.resize((320,213),Image.Resampling.NEAREST),(x,y));p.text((x+4,y+215),f'{tick/60:.2f}s / candidate',fill='white')
   film.save(OUT/f'bridge_filmstrip{suffix}.png');records['reduced' if reduced else 'normal']=samples
 finally:scene.close();pygame.display.quit()
 (OUT/'playback_samples.json').write_bytes(exporter.encoded({'fps':60,'frames':180,'duration':3,'samples':records,'method':'Production CinematicBridgeRun; candidate soldier only. Live Gallery untouched. Silent clips; existing camera/calibration/formation retained.'}))


def main():
 parser=argparse.ArgumentParser(__doc__);parser.add_argument('--previews',action='store_true');args=parser.parse_args()
 outputs,frames,registrations=exporter.products()
 for path,payload in outputs.items():path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(payload)
 if args.previews:previews(frames,registrations)
 print('Soldier source-review bank ready; production scene not modified by this utility.')


if __name__=='__main__':main()
