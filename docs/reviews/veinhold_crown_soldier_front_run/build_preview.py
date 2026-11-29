"""Source loops and fresh-scene frontal camera previews; no production writes."""
from __future__ import annotations
import argparse
from hashlib import sha256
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
from tools import export_prologue_crown_soldier_front_run as exporter
OUT=exporter.OUT
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def encoder(path):
 return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x640','-r','60','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)


def card(frame,slow=False):
 image=Image.new('RGB',(720,432),'#172638');pen=ImageDraw.Draw(image)
 pen.text((360,13),'Crown soldier - frontal cinematic run',anchor='mt',font=ImageFont.truetype(FONT,25),fill='white')
 pen.text((360,51),'Quarter speed' if slow else '12 drawings / 800 ms / 60 FPS presentation',anchor='mt',font=ImageFont.truetype(FONT,17),fill='#b7c9db')
 big=frame.resize((512,512),Image.Resampling.NEAREST);image.paste(big,(104,-104),big)
 image.paste(frame,(18,170),frame);pen.text((18,305),'Native size',fill='#b7c9db')
 pen.text((360,399),'Review candidate - live cinematic unchanged',anchor='mt',font=ImageFont.truetype(FONT,16),fill='#b7c9db')
 return image


def artwork_previews(frames,registrations):
 normal=[card(frame) for frame in frames];slow=[card(frame,True) for frame in frames]
 for name,cards,times in [('front_run.gif',normal,[70,60,70]*4),('front_run_slow.gif',slow,[280,240,280]*4)]:
  cards[0].save(OUT/name,save_all=True,append_images=cards[1:],duration=times,loop=0,optimize=False,disposal=2)
 process=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x432','-r','60','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT/'front_run.mp4')],stdin=subprocess.PIPE)
 try:
  for tick in range(240):process.stdin.write(normal[(tick//4)%12].tobytes())
 finally:process.stdin.close()
 if process.wait()!=0:raise RuntimeError('Loop encoder failed')
 sheet=Image.new('RGB',(1024,864),'#172638');pen=ImageDraw.Draw(sheet)
 for i,frame in enumerate(frames):
  x=i%4*256;y=i//4*288;big=frame.resize((256,256),Image.Resampling.NEAREST);sheet.paste(big,(x,y),big)
  pen.text((x+5,y+260),f'{i:02d} {registrations[i]["phase"]}',fill='white')
 sheet.save(OUT/'contact_sheet.png')
 compare=Image.new('RGB',(1440,410),'#172638');pen=ImageDraw.Draw(compare)
 sources=[('Approved model',ROOT/'docs/reviews/veinhold_cast_models/exports/crown_soldier_model.png'),('Frontal reference',OUT/'front_reference.png'),('Reviewed side run',ROOT/'assets/story/fire_veinhold_opening/shot06/characters/crown_soldier_pixel/pose_00.png'),('Lucan frontal run',ROOT/'assets/story/fire_veinhold_opening/shot07/characters/lucan_pixel/pose_00.png'),('Iselin candidate',ROOT/'docs/reviews/veinhold_iselin_front_run/actor/pose_00.png'),('Soldier candidate',OUT/'actor/pose_00.png')]
 for i,(label,path) in enumerate(sources):
  im=Image.open(path).convert('RGBA').resize((256,256),Image.Resampling.NEAREST);compare.paste(im,(i*240-8,80),im);pen.text((i*240+8,350),label,fill='white')
 pen.text((16,20),'Common ground anchor and source density; uniform nearest display enlargement',fill='white');compare.save(OUT/'cast_comparison.png')


def camera_previews():
 import pygame
 from cinematic_face_reveal import CinematicFaceReveal,camera_at
 from tools.build_prologue_face_environment import PaintedBridge
 pygame.display.init();pygame.display.set_mode((1,1))
 owner=CinematicFaceReveal(OUT/'face_scene.json',allowed_root=ROOT,cache_size=96,baked_characters=False)
 scenery=PaintedBridge();processes=[encoder(OUT/'face_preview.mp4'),encoder(OUT/'face_preview_reduced_motion.mp4')]
 samples=[];stills={};peak_cache=0
 selected={0,30,60,90,120,180,240,270,299,300}
 try:
  for tick in range(301):
   at=tick/60
   # The essential tilt is identical in both current presentation modes.
   # Validate that equality before sharing the freshly rendered environment.
   if camera_at(at)!=camera_at(at,True):raise ValueError('Reduced camera requires a separate raw environment projection')
   background,camera=scenery.render(tick);pictures=[];states=[]
   for reduced in (False,True):
    state=owner.samples(at,reduced_motion=reduced)
    owner.preload(at,reduced_motion=reduced,blocking=True)
    target=pygame.image.frombytes(background.tobytes(),(960,640),'RGB')
    owner.draw_unbaked(target,state)
    picture=Image.frombytes('RGB',(960,640),pygame.image.tobytes(target,'RGB'));pictures.append(picture);states.append(state)
    peak_cache=max(peak_cache,owner.cache_info['bytes'])
   if pictures[0].tobytes()!=pictures[1].tobytes():raise AssertionError('Unexpected normal/reduced pixel difference')
   if tick<300:
    for process,picture in zip(processes,pictures):process.stdin.write(picture.tobytes())
   if tick in selected:
    stills[tick]=pictures[0].copy()
    for suffix,picture in zip(('', '_reduced_motion'),pictures):picture.save(OUT/f'face{suffix}_{tick:03d}.png')
   actor=next(a for a in states[0]['runners'] if a['id']=='crown_soldier')
   samples.append({'tick':tick,'local_seconds':at,'global_seconds':42+at,'drawing':actor['frame_index']//4,'frame_index':actor['frame_index'],'cycle_phase':actor['cycle_phase'],'ground_anchor':actor['ground_anchor'],'scale':actor['scale'],'world_position_metres':actor['world_position_metres']})
   if tick%30==0:print(f'Fresh frontal candidate {tick}/300',flush=True)
  end=next(a for a in owner.samples(5.)['runners'] if a['id']=='crown_soldier')
  # Find by ID rather than rely on the serialized cast order for the drawing.
  animation=next(a for a in owner.data['actors'] if a['id']=='crown_soldier')['animation']
  path=animation['frames'][end['frame_index']]['path'];payload=path.read_bytes()
  (OUT/'terminal_actor.png').write_bytes(payload)
  (OUT/'handoff.json').write_bytes(exporter.encoded({'global_seconds':47,'local_seconds':5,'cycle_phase':end['cycle_phase'],'frame_index':end['frame_index'],'drawing':end['frame_index']//4,'actor_file':'terminal_actor.png','actor_sha256':sha256(payload).hexdigest(),'canvas':[128,128],'anchor':[64,116],'art_pixels_per_metre':80/1.8,'ground_anchor':end['ground_anchor'],'world_position_metres':end['world_position_metres'],'scale':end['scale'],'camera':owner.samples(5.)['camera'],'status':'Frontal terminal reference only. Existing ascent still has painted Iselin/soldier appearances; compatible elevated entry drawings for both and a coordinated rebake are required before live adoption.'}))
 finally:
  for process in processes:
   process.stdin.close()
   if process.wait()!=0:raise RuntimeError('Camera preview encoder failed')
  owner.close();released=owner.cache_info['bytes'];pygame.display.quit()
 sheet=Image.new('RGB',(960,((len(stills)+2)//3)*240),'#172638');pen=ImageDraw.Draw(sheet)
 for i,(tick,picture) in enumerate(stills.items()):
  x=i%3*320;y=i//3*240;sheet.paste(picture.resize((320,213),Image.Resampling.NEAREST),(x,y));pen.text((x+4,y+217),f'{tick/60:.3f}s / reel {42+tick/60:.3f}s',fill='white')
 sheet.save(OUT/'camera_filmstrip.png')
 old=Image.open(ROOT/'assets/story/fire_veinhold_opening/shot07/environment/frame_0300.png').convert('RGB')
 compare=Image.new('RGB',(960,350),'#172638');pen=ImageDraw.Draw(compare)
 for i,(label,picture) in enumerate([('Candidate frontal terminal at47s',stills[300]),('Current live terminal / ascent-entry reference',old)]):
  compare.paste(picture.resize((480,320),Image.Resampling.NEAREST),(i*480,0));pen.text((i*480+4,329),label,fill='white')
 compare.save(OUT/'handoff_comparison.png')
 (OUT/'playback_samples.json').write_bytes(exporter.encoded({'fps':60,'displayed_frames':300,'inclusive_samples':301,'seconds':5,'normal_reduced_pixels_equal':True,'method':'Fresh PaintedBridge raw projection plus production CinematicFaceReveal.draw_unbaked with both frontal candidates and production Lucan. Not a live Gallery capture; silent.','peak_diagnostic_cache_bytes':peak_cache,'cache_after_close_bytes':released,'samples':samples}))


def main():
 parser=argparse.ArgumentParser(__doc__);parser.add_argument('--camera',action='store_true',help='Render all301 fresh camera samples and both five-second clips');args=parser.parse_args()
 outputs,frames,registrations=exporter.products()
 for path,payload in outputs.items():path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(payload)
 artwork_previews(frames,registrations)
 if args.camera:camera_previews()
 print('Soldier frontal source and combined cast previews ready; live cinematic unchanged.',flush=True)


if __name__=='__main__':main()
