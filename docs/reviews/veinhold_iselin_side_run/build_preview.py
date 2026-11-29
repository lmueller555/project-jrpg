"""Export approved whole drawings and render source-review previews.

Only cell extraction, bank-wide nearest sampling and whole-image registration
are used. This never draws anatomy, constructs limbs or modifies production art.
"""
from __future__ import annotations
import argparse
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
import math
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
# Uniform density is selected per authored master, never by each pose's height.
BANKS={
 'keyposes':{'grid':[2,2],'scale':.14,'generation':'exec-c92d54ba-3455-40f4-adef-39109bd14ab9'},
 'passing':{'grid':[2,2],'scale':.134,'generation':'exec-2ca417b4-bb1f-4c30-85e1-628ae0ec45c3'},
 'arm_midpoints':{'grid':[3,1],'scale':.108,'generation':'exec-4b2f5f3b-244d-48b6-9600-18c42db40519'},
 'inbetweens':{'grid':[2,2],'scale':.136,'generation':'exec-b7601148-1959-4cce-ba81-f05229894e46'},
 'early_wrist_correction':{'grid':[2,1],'scale':.096,'generation':'exec-df648554-817b-41c6-8ef4-5f46c804c6dc'},
 'occluded_far_hands':{'grid':[3,1],'scale':.108,'generation':'exec-f63b4433-0c5c-43cd-a977-cf2acb19f7f6'},
 'near_recovery':{'grid':[2,1],'scale':.096,'generation':'exec-c24bdbfe-a3de-4d28-8f2b-aa3ca7507e60'},
}
# Two early source labels were corrected after observing the actual stance
# progression: passing:0 is compression, inbetweens:0 is the later stance pass.
# Hip points are measured cell-space belt/waist landmarks, not silhouette centers.
POSES=[
 ('keyposes',0,(371,309),'right contact'),
 ('early_wrist_correction',0,(527,430),'right compression'),
 ('early_wrist_correction',1,(495,422),'right stance passing'),
 ('occluded_far_hands',0,(440,350),'right push / flight'),
 ('near_recovery',0,(438,431),'left extension'),
 ('passing',1,(313,297),'left landing approach'),
 ('keyposes',2,(359,301),'left contact'),
 ('near_recovery',1,(523,430),'left compression'),
 ('occluded_far_hands',1,(444,350),'left stance passing'),
 ('occluded_far_hands',2,(420,338),'left push / flight'),
 ('inbetweens',3,(322,278),'right extension'),
 ('passing',3,(344,301),'right landing approach'),
]
AIR_CROWNS={3:47,4:47,5:48,9:46,10:46,11:47}


def digest(payload):return sha256(payload).hexdigest()
def encoded(value):return (json.dumps(value,indent=2)+'\n').encode()
def png(image):
 stream=BytesIO();image.save(stream,format='PNG',compress_level=6);return stream.getvalue()


def products():
 approved=ROOT/'docs/reviews/veinhold_cast_models/exports/iselin_model.png'
 assert digest(approved.read_bytes())=='e63a54473b39404ae98552bd51a81d2d2b395fe048072c0f38d3feccbcfa2126','Approved model changed'
 outputs={};frames=[];registrations=[];masters={}
 for name in BANKS:masters[name]=Image.open(SOURCE/(name+'_master.png')).convert('RGBA')
 for index,(bank,cell_index,hip,phase) in enumerate(POSES):
  spec=BANKS[bank];master=masters[bank];cols,rows=spec['grid'];x,y=cell_index%cols,cell_index//cols
  cell=[round(x*master.width/cols),round(y*master.height/rows),round((x+1)*master.width/cols),round((y+1)*master.height/rows)]
  image=master.crop(cell);image.putalpha(image.getchannel('A').point(lambda a:255 if a>=128 else 0))
  bounds=image.getchannel('A').getbbox()
  assert bounds and image.getchannel('A').getextrema()==(0,255)
  scale=spec['scale'];size=(round(image.width*scale),round(image.height*scale))
  sampled=image.resize(size,Image.Resampling.NEAREST)
  solid=sampled.getchannel('A').getbbox()
  # One stable head landmark in X removes generated sheet-padding drift. Do
  # not pin torso/hips/limbs; their authored relative movement is preserved.
  head_band=image.getchannel('A').crop((0,bounds[1],image.width,
                    min(image.height,bounds[1]+round(17/scale)))).getbbox()
  head_x=(head_band[0]+head_band[2])/2
  ox=round(68-head_x*scale)
  # Supports use the observed lowest boot sole. Flight is registered by body
  # crown at a smooth small rise, not forced onto the floor or height-fitted.
  oy=(AIR_CROWNS[index]-solid[1]) if index in AIR_CROWNS else 116-solid[3]
  placed=[solid[0]+ox,solid[1]+oy,solid[2]+ox,solid[3]+oy]
  assert 0<=placed[0]<placed[2]<=128 and 0<=placed[1]<placed[3]<=128,(index,placed)
  frame=Image.new('RGBA',(128,128));frame.alpha_composite(sampled,(ox,oy));frames.append(frame)
  filename=f'pose_{index:02d}.png';payload=png(frame);outputs[ACTOR/filename]=payload
  registrations.append({'frame':index,'phase':phase,'source':bank+'_master.png','cell':cell,
   'scale':scale,'source_hip':list(hip),'origin':[ox,oy],'opaque_bounds':placed,
   'source_head_center_x':head_x,'head_registration_x':68,
   'source_crown':bounds[1],'hip_exported':[round(hip[0]*scale+ox,4),round(hip[1]*scale+oy,4)],
   'registration':'Observed support sole on116' if index not in AIR_CROWNS else 'Body crown flight curve, no floor snap',
   'sha256':digest(payload)})
 data={'version':1,'actor':'iselin','canvas':[128,128],'anchor':[64,116],'duration_ms':800,
  'fps':30,'presentation_fps':60,'drawing_fps':15,'unique_drawings':12,'loop':True,
  'sampling':'nearest','drawing_scale':343/80,'art_pixels_per_metre':80/1.8,
  'contacts':[{'frame':0,'foot':'near'},{'frame':12,'foot':'far'}],
  'frames':[{'file':f'pose_{i//2:02d}.png','duration_ms':800/24} for i in range(24)]}
 outputs[ACTOR/'animation.json']=encoded(data)
 scene_path=ROOT/'assets/story/fire_veinhold_opening/shot06/scene.json'
 scene=json.loads(scene_path.read_text())
 for row in scene['actors']:
  target=ACTOR/'animation.json' if row['id']=='iselin' else scene_path.parent/row['animation']
  row['animation']=os.path.relpath(target,OUT)
 for row in scene['layers']:row['file']=os.path.relpath(scene_path.parent/row['file'],OUT)
 outputs[OUT/'bridge_scene.json']=encoded(scene)
 source_files=sorted(p for p in SOURCE.iterdir() if p.suffix in ('.png','.txt'))
 references=[ROOT/'docs/reviews/veinhold_cast_models/exports/iselin_model.png',
             ROOT/'assets/story/fire_veinhold_opening/shot06/scene.json',
             ROOT/'assets/story/fire_veinhold_opening/shot06/characters/lucan_pixel/animation.json']
 provenance={'status':'user-approved side run and character visual direction; live integration pending',
  'profile_generation':'exec-f73d6764-11c5-4fb4-9a09-6a0ad241fb8a','banks':BANKS,
  'superseded_generations':{
    'midpoint_wrist_correction':'exec-6c6fcb64-0a01-44e2-87b4-b80c9a1a93ee',
    'left_stance_foot':'exec-50841c66-d7af-4ce1-9e78-4ac4b7bf86cc',
    'left_stance_small':'exec-c0e2493f-763c-4e85-b340-e8ab238a0452'},
  'source_sha256':{p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in source_files+references},
  'registrations':registrations,'exporter_sha256':digest(Path(__file__).read_bytes()),
  'construction':'Complete ImageGen-authored drawings. Recorded cell extraction, bank-wide uniform nearest sampling and whole-figure translation only. No limb transforms, part cutouts, frame blending or occupied-height fitting.',
  'selection':'Original key3/key9, passing8 and early wrong-phase arms are superseded by complete redraws. Poses3/8 naturally occlude the far hand behind the torso; both far-arm extremes remain visible elsewhere. Rejected three-hand intermediate retained in sources and never exported. Early source1/2 labels corrected to actual stance order.',
  'rejected_foot_revisions':'The extra stance-foot candidates overextended the leg or hid the recovering boot, and are not selected. Active pose8 remains the complete two-leg stance drawing from occluded_far_hands.',
  'candidate_scene':'Production side-shot renderer/camera/environment/formation with Iselin candidate reference only; not live Gallery adoption.'}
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
