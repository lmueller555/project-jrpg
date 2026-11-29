"""Export Iselin's reviewed-format frontal run candidate; never write live art.

Complete drawings are ImageGen-authored. Technical export only crops, uniformly
nearest-samples each bank and registers whole figures by recorded neck points.
"""
from __future__ import annotations
import argparse
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
import os
import sys
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
SOURCE=ROOT/'assets/source/cinematics/fire_veinhold/iselin_pixel_front_run'
OUT=ROOT/'docs/reviews/veinhold_iselin_front_run'
ACTOR=OUT/'actor'
BANKS={
 'profile':{'grid':[1,1],'scale':74/972,'generation':'exec-d76fe870-96fc-4de3-a9e5-8a354ee34935'},
 'keyposes':{'grid':[2,2],'scale':.13,'generation':'exec-3d06c819-536f-4901-8d3e-cd2541cd8c8e'},
 'between_a':{'grid':[2,2],'scale':.13,'generation':'exec-0a8b9571-26cb-4d5b-87e3-abacfbb871e4'},
 'between_b':{'grid':[2,2],'scale':.134,'generation':'exec-8e31cd79-d2ac-43fd-8d75-7f73e09f71fe'},
 'left_compression_lower':{'grid':[1,1],'scale':.067,'generation':'exec-923df0d5-84c8-4f43-ba82-f83bdd352307'},
}
# Neck/collar centers are measured in source-cell pixels. Stable body density
# and an authored two-pixel neck cycle keep scale separate from weight/flight.
POSES=[
 ('keyposes',0,'right contact',(378,165),64),
 ('between_a',0,'right compression',(378,165),65),
 ('between_a',1,'right passing',(313,160),64),
 ('keyposes',1,'right push / flight',(320,158),63),
 ('between_a',2,'left extension',(378,154),63),
 ('between_a',3,'left landing approach',(313,145),64),
 ('keyposes',2,'left contact',(378,157),64),
 ('left_compression_lower',0,'left compression',(684,377),65),
 ('between_b',1,'left passing',(276,190),64),
 ('keyposes',3,'left push / flight',(320,145),63),
 ('between_b',2,'right extension',(353,157),63),
 ('between_b',3,'right landing approach',(276,157),64),
]


def encoded(value):return (json.dumps(value,indent=2)+'\n').encode()
def digest(payload):return sha256(payload).hexdigest()
def png(image):
 stream=BytesIO();image.save(stream,format='PNG',compress_level=6);return stream.getvalue()


def extract(master,spec,index,neck,target_y):
 cols,rows=spec['grid'];x,y=index%cols,index//cols
 cell=[round(x*master.width/cols),round(y*master.height/rows),round((x+1)*master.width/cols),round((y+1)*master.height/rows)]
 image=master.crop(cell);image.putalpha(image.getchannel('A').point(lambda a:255 if a>=128 else 0))
 scale=spec['scale'];sampled=image.resize((round(image.width*scale),round(image.height*scale)),Image.Resampling.NEAREST)
 origin=[round(64-neck[0]*scale),round(target_y-neck[1]*scale)]
 bounds=sampled.getchannel('A').getbbox()
 if not bounds:raise ValueError('Empty whole drawing')
 placed=[bounds[0]+origin[0],bounds[1]+origin[1],bounds[2]+origin[0],bounds[3]+origin[1]]
 if not (0<placed[0]<placed[2]<128 and 0<placed[1]<placed[3]<128):raise ValueError(('Clipped drawing',placed))
 frame=Image.new('RGBA',(128,128));frame.alpha_composite(sampled,tuple(origin))
 return frame,{'cell':cell,'scale':scale,'source_neck':neck,'target_neck':[64,target_y],'origin':origin,'opaque_bounds':placed}


def products():
 from cinematic_face_reveal import FACE_SCENE,camera_at
 masters={name:Image.open(SOURCE/(name+'_master.png')).convert('RGBA') for name in BANKS}
 outputs={};frames=[];registrations=[]
 for i,(bank,cell,phase,neck,target) in enumerate(POSES):
  frame,reg=extract(masters[bank],BANKS[bank],cell,neck,target)
  payload=png(frame);outputs[ACTOR/f'pose_{i:02d}.png']=payload;frames.append(frame)
  reg.update({'frame':i,'phase':phase,'source':bank+'_master.png','sha256':digest(payload),'registration':'Whole-image neck registration; no per-pose size fit or airborne floor clamp'})
  registrations.append(reg)
 profile=masters['profile'];spec=BANKS['profile'];frame,profile_reg=extract(profile,spec,0,(654,327),58)
 outputs[OUT/'front_reference.png']=png(frame)
 data={'version':1,'actor':'iselin','canvas':[128,128],'anchor':[64,116],'duration_ms':800,
  'fps':60,'presentation_fps':60,'drawing_fps':15,'unique_drawings':12,'loop':True,'sampling':'nearest',
  'art_pixels_per_metre':80/1.8,'contacts':[{'frame':0,'foot':'near'},{'frame':24,'foot':'far'}],
  'frames':[{'file':f'pose_{i//4:02d}.png','duration_ms':800/48} for i in range(48)]}
 outputs[ACTOR/'animation.json']=encoded(data)
 # Clear validated environment metadata is a bootstrap for the source compositor.
 # Fresh raw scenery is rendered independently; no previously baked cast pixels.
 outputs[OUT/'environment/clear.png']=png(Image.new('RGBA',(960,640)))
 camera_meta=[{'index':i,'time_seconds':i/60,'camera':camera_at(i/60)} for i in range(301)]
 outputs[OUT/'environment/cameras.json']=encoded(camera_meta)
 segment={'duration_ms':5000,'frames':['clear.png']*301,'alarm_frames':['clear.png']*301,'metadata_path':'cameras.json'}
 outputs[OUT/'environment/manifest.json']=encoded({'version':1,'width':960,'height':640,'fps':60,'segments':{'face_reveal':segment,'face_reveal_reduced':deepcopy(segment)}})
 scene=json.loads(FACE_SCENE.read_text());scene['baked_characters']=False;scene['environment']='environment/manifest.json'
 for actor in scene['actors']:
  target=ACTOR/'animation.json' if actor['id']=='iselin' else FACE_SCENE.parent/actor['animation']
  actor['animation']=os.path.relpath(target,OUT)
 outputs[OUT/'face_scene.json']=encoded(scene)
 source_files=sorted(p for p in SOURCE.iterdir() if p.suffix in ('.png','.txt','.json'))
 provenance={'status':'Frontal run source/review candidate; no live adoption','banks':BANKS,'registrations':registrations,'profile_registration':profile_reg,
  'construction':'ImageGen complete drawings. Uniform bank-wide nearest sampling and whole-image neck registration only. No limb transforms, temporal blending or occupied-height fitting.',
  'source_sha256':{str(p.relative_to(ROOT)):digest(p.read_bytes()) for p in source_files},'exporter_sha256':digest(Path(__file__).read_bytes()),
  'selection':'Original between_b cell0 dropped the forward right hand too early. The first compression redraw held it too high; the complete lower-clasp redraw supplies phase7. Both original source drawings are retained as history.',
  'sides':'Mantle anatomical right/viewer left; braid anatomical left/viewer right; empty hands.',
  'registration':'Recorded neck landmarks preserve body scale and a small two-pixel bob. Front-view boot height also represents depth; the logical ground anchor is not fitted to the lowest opaque pixel.',
  'wind':'Baseline trails behind with a modest viewer-left component; braid, mantle and coat responses remain attached in each complete drawing.',
  'limits':['Live Shot7, Shot8 and their baked banks are unchanged.','Candidate previews use fresh raw environment and the production source compositor, not Game.draw Gallery playback.','Elevated entry/turn artwork and coordinated baked-bank adoption are subsequent work.']}
 outputs[OUT/'provenance.json']=encoded(provenance)
 return outputs,frames,registrations


def main():
 parser=argparse.ArgumentParser(__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
 outputs,_,_=products()
 for path,payload in outputs.items():
  if args.check:
   if not path.is_file() or path.read_bytes()!=payload:raise ValueError('Stale frontal candidate export: '+str(path.relative_to(ROOT)))
  else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(payload)
 print(f'{len(outputs)} frontal review products reproduce;12 whole drawings /800ms.')


if __name__=='__main__':main()
