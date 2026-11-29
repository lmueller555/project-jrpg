"""Export approved whole drawings and render source-review previews.

Only cell extraction, bank-wide nearest sampling and whole-image registration
are used. This never draws anatomy, constructs limbs or modifies production art.
"""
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
SOURCE=ROOT/'assets/source/cinematics/fire_veinhold/iselin_pixel_side_run'
OUT=Path(__file__).resolve().parent
ACTOR=OUT/'actor'
from tools import export_prologue_iselin_side_run as exporter
encoded=exporter.encoded


def products():
 production,frames,registrations=exporter.build()
 outputs={ACTOR/path.name:payload for path,payload in production.items()}
 scene_path=ROOT/'assets/story/fire_veinhold_opening/shot06/scene.json'
 scene=json.loads(scene_path.read_text())
 for row in scene['actors']:
  target=ACTOR/'animation.json' if row['id']=='iselin' else scene_path.parent/row['animation']
  row['animation']=os.path.relpath(target,OUT)
 for row in scene['layers']:row['file']=os.path.relpath(scene_path.parent/row['file'],OUT)
 outputs[OUT/'bridge_scene.json']=encoded(scene)
 provenance=exporter.provenance(registrations)
 provenance['review_scene']='Approved source-review copy; live Gallery uses the identical production bank.'
 outputs[OUT/'provenance.json']=encoded(provenance)
 return outputs,frames,registrations


def card(frame,*,slow=False):
 image=Image.new('RGB',(720,432),'#172638');pen=ImageDraw.Draw(image)
 font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
 title=ImageFont.truetype(font,25);small=ImageFont.truetype(font,17)
 pen.text((360,16),'Iselin • right-facing cinematic run',font=title,fill='#eef3fa',anchor='mt')
 label='Quarter speed • pose diagnostic' if slow else '12 drawings • 800 ms cycle • 60 FPS presentation'
 pen.text((360,53),label,font=small,fill='#b7c9db',anchor='mt')
 pen.line((90,360,630,360),fill='#42566c')
 big=frame.resize((512,512),Image.Resampling.NEAREST);image.paste(big,(360-256,360-116*4),big)
 pen.text((360,399),'Approved artwork • integration pending',font=small,fill='#b7c9db',anchor='mt')
 return image


def video(path,frames,size):
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24',
      '-video_size',f'{size[0]}x{size[1]}','-framerate','60','-i','-','-an','-c:v','libx264',
      '-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(path)]
 process=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for frame in frames:process.stdin.write(frame.tobytes())
 finally:process.stdin.close()
 assert process.wait()==0


def previews(frames,registrations):
 import pygame
 from cinematic_bridge_run import CinematicBridgeRun
 pygame.display.init();pygame.display.set_mode((1,1))
 loop=[card(frame) for frame in frames];durations=[70,60,70]*4
 loop[0].save(OUT/'side_run.gif',save_all=True,append_images=loop[1:],duration=durations,loop=0,optimize=False,disposal=2)
 slow=[card(frame,slow=True) for frame in frames]
 slow[0].save(OUT/'side_run_slow.gif',save_all=True,append_images=slow[1:],duration=[d*4 for d in durations],loop=0,optimize=False,disposal=2)
 video(OUT/'side_run.mp4',(loop[(tick//4)%12] for tick in range(240)),(720,432))
 sheet=Image.new('RGB',(1024,864),'#172638');pen=ImageDraw.Draw(sheet)
 for i,frame in enumerate(frames):
  x=i%4*256;y=i//4*288;big=frame.resize((256,256),Image.Resampling.NEAREST);sheet.paste(big,(x,y),big)
  pen.text((x+5,y+260),f'{i:02d} {registrations[i]["phase"]}',fill='white')
 sheet.save(OUT/'contact_sheet.png')
 scene=CinematicBridgeRun(OUT/'bridge_scene.json',allowed_root=ROOT)
 records=[];stills={};target=pygame.Surface((960,640))
 def pictures():
  for tick in range(180):
   state=scene.samples(tick/60);scene.preload(tick/60,blocking=True);scene.draw(target,state)
   picture=Image.frombytes('RGB',(960,640),pygame.image.tobytes(target,'RGB'))
   if tick in (0,12,24,36,48,72,108,144,179):
    stills[tick]=picture.copy();picture.save(OUT/f'bridge_{tick:03d}.png')
   actor=next(a for a in state['runners'] if a['id']=='iselin')
   records.append({'tick':tick,'drawing':actor['frame_index']//2,'cycle_phase':actor['cycle_phase'],
    'ground_anchor':actor['ground_anchor'],'scale':actor['scale']})
   yield picture
 try:video(OUT/'bridge_preview.mp4',pictures(),(960,640))
 finally:scene.close();pygame.display.quit()
 film=Image.new('RGB',(960,702),'#172638');p=ImageDraw.Draw(film)
 for n,(tick,picture) in enumerate(stills.items()):
  small=picture.resize((320,213),Image.Resampling.NEAREST);x=n%3*320;y=n//3*234;film.paste(small,(x,y));p.text((x+4,y+215),f'{tick/60:.2f}s / approved preview',fill='white')
 film.save(OUT/'bridge_filmstrip.png')
 (OUT/'playback_samples.json').write_bytes(encoded({'fps':60,'duration':3,'frames':180,'samples':records,
  'method':'Production CinematicBridgeRun with candidate manifest, unchanged native camera, scenery, actor root formation and contact phase. No claim of live Gallery installation.'}))
 print('Loop, quarter-speed diagnostic, contact sheet and production-renderer bridge preview ready.')


def main():
 parser=argparse.ArgumentParser(__doc__);parser.add_argument('--check',action='store_true');parser.add_argument('--previews',action='store_true');args=parser.parse_args()
 outputs,frames,registrations=products()
 for path,payload in outputs.items():
  if args.check:
   assert path.is_file() and path.read_bytes()==payload,'Stale candidate export: '+str(path)
  else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(payload)
 if args.previews:previews(frames,registrations)
 print(f'{len(outputs)} candidate products reproduce;12 whole drawings,800ms full cycle.')


if __name__=='__main__':main()
