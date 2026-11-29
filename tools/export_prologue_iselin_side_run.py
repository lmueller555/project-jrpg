"""Export the approved Iselin side run for the live bridge shot.

Only cell extraction, bank-wide nearest sampling and whole-image registration
are used. This never draws anatomy, constructs limbs or modifies production art.
"""
from __future__ import annotations
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'assets/source/cinematics/fire_veinhold/iselin_pixel_side_run'
ACTOR=ROOT/'assets/story/fire_veinhold_opening/shot06/characters/iselin_pixel'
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


def build():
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
 return outputs,frames,registrations


def provenance(registrations):
 source_files=sorted(p for p in SOURCE.iterdir() if p.suffix in ('.png','.txt'))
 references=[ROOT/'docs/reviews/veinhold_cast_models/exports/iselin_model.png',
             ROOT/'assets/story/fire_veinhold_opening/shot06/scene.json',
             ROOT/'assets/story/fire_veinhold_opening/shot06/characters/lucan_pixel/animation.json']
 provenance={'status':'user-approved side run; adopted by live shot06',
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
  'production_scene':'shot06/scene.json; original formation, camera calibration and phase retained.'}
 return provenance


def products():
 outputs,_,registrations=build()
 outputs[ACTOR/'provenance.json']=encoded(provenance(registrations))
 return outputs


def main():
 parser=argparse.ArgumentParser(__doc__)
 parser.add_argument('--check',action='store_true')
 args=parser.parse_args()
 outputs=products()
 for path,payload in outputs.items():
  if args.check:
   if not path.is_file() or path.read_bytes()!=payload:
    raise ValueError('Stale Iselin production export: '+str(path.relative_to(ROOT)))
  else:
   path.parent.mkdir(parents=True,exist_ok=True)
   path.write_bytes(payload)
 print(f'{len(outputs)} production products reproduce;12 approved drawings,800ms cycle.')


if __name__=='__main__':main()
