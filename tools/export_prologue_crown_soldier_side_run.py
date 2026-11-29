"""Export the reviewed Crown soldier run for production and source review.

ImageGen owns all artwork. This recipe only extracts cells, nearest-samples at
recorded bank density and translates whole drawings; approved pixels are retained.
"""
from __future__ import annotations
import argparse
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'assets/source/cinematics/fire_veinhold/crown_soldier_pixel_side_run'
OUT=ROOT/'docs/reviews/veinhold_crown_soldier_side_run'
REVIEW_ACTOR=OUT/'actor'
ACTOR=ROOT/'assets/story/fire_veinhold_opening/shot06/characters/crown_soldier_pixel'
BANKS={
 'profile':{'grid':[1,1],'scale':78/852,'generation':'exec-16f4f1b1-1104-48e5-8af4-2a484d5a72c3'},
 'keyposes':{'grid':[2,2],'scale':.16,'generation':'exec-2b706229-a7cc-4ab1-ba3b-df6bef77c049'},
 'between_a':{'grid':[2,2],'scale':.154,'generation':'exec-512e099e-046f-432f-8558-30916b186637'},
 'between_b':{'grid':[2,2],'scale':.154,'generation':'exec-8f2694b2-f7cb-4557-bb32-a0df04a064f7'},
 'flight_midpoints':{'grid':[2,1],'scale':.095,'generation':'exec-5c7eedbd-c852-4659-8ce2-a4a462f6cf23'},
 'arm_progression_v2':{'grid':[2,2],'scale':.14,'generation':'exec-1716eb6b-fd10-4bf9-868c-75819427a996'},
 'left_compression':{'grid':[1,1],'scale':.08,'generation':'exec-bdb7a4e8-9663-41f6-8b7f-bf0faeb67ad2'},
}
# Hip and wrist are reviewed cell-space landmarks, not alpha-box centers.
# Support sole registration applies only to the explicit six support drawings.
POSES=[
 ('keyposes',0,'right contact',(345,321),(220,290)),
 ('between_a',0,'right compression',(345,323),(245,318)),
 ('arm_progression_v2',0,'right stance passing',(390,300),(373,300)),
 ('flight_midpoints',0,'right toe-off / flight',(542,443),(470,480)),
 ('between_a',2,'left extension',(345,285),(405,286)),
 ('between_a',3,'left landing approach',(345,285),(399,286)),
 ('keyposes',2,'left contact',(345,280),(411,289)),
 ('left_compression',0,'left compression',(710,615),(790,600)),
 ('between_b',1,'left stance passing',(320,300),(285,320)),
 ('flight_midpoints',1,'left toe-off / flight',(542,443),(470,480)),
 ('between_b',2,'right extension',(345,285),(230,280)),
 ('between_b',3,'right landing approach',(330,280),(210,286)),
]
FLIGHT_CROWNS={3:42,4:43,5:45,9:42,10:43,11:45}
PROTECTED={
 'docs/reviews/veinhold_cast_models/exports/crown_soldier_model.png':'31ea33f1b1e25647b2ed5f5906f8ab685a894d3dfa35609822e5682dc4abe5c0',
 'assets/story/ice_reaper_rescue/actors/lucan/ready_side_01.png':'a3b0fc5206c484418acde4fb4d1fe47eaf86bcde86936db8eb8bbc3338c10c1a',
}


def digest(payload):return sha256(payload).hexdigest()
def encoded(value):return (json.dumps(value,indent=2)+'\n').encode()
def png(image):
 stream=BytesIO();image.save(stream,format='PNG',compress_level=6);return stream.getvalue()


def extract(master,spec,index,*,flight_crown=None):
 cols,rows=spec['grid'];x,y=index%cols,index//cols
 cell=[round(x*master.width/cols),round(y*master.height/rows),round((x+1)*master.width/cols),round((y+1)*master.height/rows)]
 image=master.crop(cell);image.putalpha(image.getchannel('A').point(lambda a:255 if a>=128 else 0))
 bounds=image.getchannel('A').getbbox()
 if not bounds:raise ValueError('Empty complete drawing')
 scale=spec['scale']
 sampled=image.resize((round(image.width*scale),round(image.height*scale)),Image.Resampling.NEAREST)
 solid=sampled.getchannel('A').getbbox()
 # Helmet-only band, excluding independently moving arms/shield/tunic.
 band=image.getchannel('A').crop((0,bounds[1],image.width,bounds[1]+round(12/scale))).getbbox()
 head_x=(band[0]+band[2])/2
 ox=round(68-head_x*scale)
 oy=116-solid[3] if flight_crown is None else flight_crown-solid[1]
 placed=[solid[0]+ox,solid[1]+oy,solid[2]+ox,solid[3]+oy]
 if not (0<placed[0]<placed[2]<128 and 0<placed[1]<placed[3]<128):raise ValueError(('Clipped drawing',placed))
 frame=Image.new('RGBA',(128,128));frame.alpha_composite(sampled,(ox,oy))
 return frame,{'cell':cell,'scale':scale,'origin':[ox,oy],'opaque_bounds':placed,'source_head_center_x':head_x}


def products():
 for name,expected in PROTECTED.items():
  if digest((ROOT/name).read_bytes())!=expected:raise ValueError('Approved reference changed: '+name)
 masters={name:Image.open(SOURCE/(name+'_master.png')).convert('RGBA') for name in BANKS}
 outputs={};frames=[];registrations=[]
 for i,(bank,cell,phase,hip,wrist) in enumerate(POSES):
  frame,reg=extract(masters[bank],BANKS[bank],cell,flight_crown=FLIGHT_CROWNS.get(i))
  payload=png(frame);outputs[REVIEW_ACTOR/f'pose_{i:02d}.png']=payload;frames.append(frame)
  scale=reg['scale'];ox,oy=reg['origin']
  reg.update({'frame':i,'phase':phase,'source':bank+'_master.png','source_hip':hip,'source_near_wrist':wrist,
   'hip_exported':[hip[0]*scale+ox,hip[1]*scale+oy],
   'near_wrist_exported':[wrist[0]*scale+ox,wrist[1]*scale+oy],
   'registration':'Reviewed supporting boot sole on116' if i not in FLIGHT_CROWNS else 'Helmet crown curve; airborne feet not floor-clamped',
   'sha256':digest(payload)})
  registrations.append(reg)
 idle,_=extract(masters['profile'],BANKS['profile'],0)
 outputs[OUT/'profile.png']=png(idle)
 animation={'version':1,'actor':'crown_soldier','canvas':[128,128],'anchor':[64,116],
  'duration_ms':800,'fps':30,'presentation_fps':60,'drawing_fps':15,'unique_drawings':12,
  'loop':True,'sampling':'nearest','drawing_scale':343/80,'art_pixels_per_metre':80/1.8,
  'contacts':[{'frame':0,'foot':'near'},{'frame':12,'foot':'far'}],
  'frames':[{'file':f'pose_{i//2:02d}.png','duration_ms':800/24} for i in range(24)]}
 outputs[REVIEW_ACTOR/'animation.json']=encoded(animation)
 live=ROOT/'assets/story/fire_veinhold_opening/shot06/scene.json';scene=json.loads(live.read_text())
 for row in scene['actors']:
  path=REVIEW_ACTOR/'animation.json' if row['id']=='crown_soldier' else live.parent/row['animation']
  row['animation']=os.path.relpath(path,OUT)
 for layer in scene['layers']:layer['file']=os.path.relpath(live.parent/layer['file'],OUT)
 outputs[OUT/'bridge_scene.json']=encoded(scene)
 source_paths=sorted(p for p in SOURCE.iterdir() if p.suffix in ('.png','.txt','.json'))
 provenance={'status':'Reviewed side run adopted by live shot06; source previews retained as history','banks':BANKS,
  'construction':'ImageGen-authored complete drawings. Technical cell extraction, bank-wide uniform nearest sampling and whole-image translation only. No limb transforms, in-between blending or occupied-height fitting.',
  'registrations':registrations,'source_sha256':{str(p.relative_to(ROOT)):digest(p.read_bytes()) for p in source_paths},
  'protected_reference_sha256':PROTECTED,'live_scene_sha256':digest(live.read_bytes()),
  'exporter_sha256':digest(Path(__file__).read_bytes()),
  'selection':'Key contacts0/6 retained; early arm extremes in source2/3/7/9 superseded by complete redraws. Revised phase2 comes from arm_progression_v2 cell0;7 has its own complete compression drawing. Flight_midpoints cells0/1 supply neutral arm passes3/9. Other arm_progression_v2 cells1/2/3 are rejected; original sources retained.',
  'occlusion':'Shield remains on far left arm. Broad exposed shield at forward contacts becomes a side/rear rim during its backward/passing sweep; obscured wrist is annotated rather than invented.',
  'limits':['Live Gallery uses the identical reviewed drawings; original candidate clips remain historical evidence.','Candidate bridge clip uses inherited production travel calibration; strict world-space foot locking is not claimed.','No frontal/elevated soldier conversion or ordinary gameplay changes.']}
 outputs[OUT/'provenance.json']=encoded(provenance)
 return outputs,frames,registrations


def production_products():
 review,_,_=products()
 outputs={ACTOR/path.name:payload for path,payload in review.items() if path.parent==REVIEW_ACTOR}
 provenance=json.loads(review[OUT/'provenance.json'])
 provenance['production_scene']='shot06/scene.json; camera, formation, phase and contacts retained'
 outputs[ACTOR/'provenance.json']=encoded(provenance)
 return outputs


def main():
 parser=argparse.ArgumentParser(__doc__);parser.add_argument('--check',action='store_true');parser.add_argument('--review',action='store_true',help='Verify/write the historical source-review copy instead of production assets');args=parser.parse_args()
 outputs=products()[0] if args.review else production_products()
 for path,payload in outputs.items():
  if args.check:
   if not path.is_file() or path.read_bytes()!=payload:raise ValueError('Stale soldier export: '+str(path.relative_to(ROOT)))
  else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(payload)
 print(f'{len(outputs)} soldier products reproduce;12 complete drawings /800ms.')


if __name__=='__main__':main()
