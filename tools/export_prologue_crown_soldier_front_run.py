"""Export the Crown soldier's frontal source/review candidate, not live assets.

Artwork is authored as complete ImageGen figures. The shared technical helper
only extracts cells, nearest-samples at a bank density and registers necks.
"""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.export_prologue_iselin_front_run import extract,encoded,digest,png
SOURCE=ROOT/'assets/source/cinematics/fire_veinhold/crown_soldier_pixel_front_run'
OUT=ROOT/'docs/reviews/veinhold_crown_soldier_front_run'
ACTOR=OUT/'actor'
ISELIN=ROOT/'docs/reviews/veinhold_iselin_front_run'
BANKS={
 'profile':{'grid':[1,1],'scale':78/1006,'generation':'exec-5369901e-68db-4189-9c4f-d1a7e226a974'},
 'keyposes':{'grid':[2,2],'scale':.132,'generation':'exec-1e22f8f7-15cf-4b26-b889-5e43a573da08'},
 'between_a':{'grid':[2,2],'scale':.13,'generation':'exec-5b9ea4bc-f78c-4eae-abc1-03576a68858e'},
 'between_b':{'grid':[2,2],'scale':.132,'generation':'exec-9ab0af06-8a65-4491-933a-b7f121c1773e'},
 'arm_correction':{'grid':[3,1],'scale':.11,'generation':'exec-f3cb3dce-adde-4596-8292-bdd1b39f709c'},
 'left_compression':{'grid':[1,1],'scale':.066,'generation':'exec-b7e118c3-6c46-42b4-a3d1-8ee8d4345621'},
}
POSES=[
 ('keyposes',0,'right contact',(330,165),59),
 ('between_a',0,'right compression',(327,167),60),
 ('between_a',1,'right passing',(304,165),59),
 ('keyposes',1,'right push / flight',(308,163),58),
 ('arm_correction',0,'left extension',(418,199),58),
 ('between_a',3,'left landing approach',(302,168),59),
 ('keyposes',2,'left contact',(330,166),59),
 ('left_compression',0,'left compression',(652,327),60),
 ('between_b',1,'left passing',(305,166),59),
 ('keyposes',3,'left push / flight',(309,166),58),
 ('arm_correction',1,'right extension',(353,198),58),
 ('arm_correction',2,'right landing approach',(305,198),59),
]


def products():
 from cinematic_face_reveal import FACE_SCENE
 masters={name:Image.open(SOURCE/(name+'_master.png')).convert('RGBA') for name in BANKS}
 outputs={};frames=[];registrations=[]
 for i,(bank,cell,phase,neck,target) in enumerate(POSES):
  frame,reg=extract(masters[bank],BANKS[bank],cell,neck,target)
  payload=png(frame);outputs[ACTOR/f'pose_{i:02d}.png']=payload;frames.append(frame)
  reg.update({'frame':i,'phase':phase,'source':bank+'_master.png','sha256':digest(payload),'registration':'Whole-image neck registration; no per-pose size fit, limb transform or airborne floor clamp'})
  registrations.append(reg)
 profile,profile_reg=extract(masters['profile'],BANKS['profile'],0,(633,328),55)
 outputs[OUT/'front_reference.png']=png(profile)
 animation={'version':1,'actor':'crown_soldier','canvas':[128,128],'anchor':[64,116],
  'duration_ms':800,'fps':60,'presentation_fps':60,'drawing_fps':15,'unique_drawings':12,
  'loop':True,'sampling':'nearest','art_pixels_per_metre':80/1.8,
  'contacts':[{'frame':0,'foot':'near'},{'frame':24,'foot':'far'}],
  'frames':[{'file':f'pose_{i//4:02d}.png','duration_ms':800/48} for i in range(48)]}
 outputs[ACTOR/'animation.json']=encoded(animation)
 scene=json.loads(FACE_SCENE.read_text());scene['baked_characters']=False
 scene['environment']=os.path.relpath(ISELIN/'environment/manifest.json',OUT)
 for actor in scene['actors']:
  target=ACTOR/'animation.json' if actor['id']=='crown_soldier' else ISELIN/'actor/animation.json' if actor['id']=='iselin' else FACE_SCENE.parent/actor['animation']
  actor['animation']=os.path.relpath(target,OUT)
 outputs[OUT/'face_scene.json']=encoded(scene)
 source_paths=sorted(p for p in SOURCE.iterdir() if p.suffix in ('.png','.txt','.json'))
 helper=ROOT/'tools/export_prologue_iselin_front_run.py'
 provenance={'status':'Frontal soldier source/review candidate; combined preview only, no live adoption','banks':BANKS,'registrations':registrations,'profile_registration':profile_reg,
  'construction':'ImageGen-authored complete figures. Shared technical helper only crops, uniformly nearest-samples each bank and translates whole drawings. No procedural limbs, warps, blends or per-pose occupied-height fitting.',
  'source_sha256':{str(p.relative_to(ROOT)):digest(p.read_bytes()) for p in source_paths},'exporter_sha256':digest(Path(__file__).read_bytes()),'registration_helper_sha256':digest(helper.read_bytes()),
  'selection':'Key contacts/flight retained. Original between_a cell2 reached the forward wrist extreme too early; arm_correction cell0 supplies04. Its cells1/2 moderate the low carry10/11; left_compression supplies07 return. Original cells remain raw history.',
  'sides':'Sword anatomical right/viewer left; round shield anatomical left/viewer right; plate armor rigid, short cloth hem delayed.',
  'preview_cast':'Production Lucan frontal bank, unchanged Iselin frontal candidate and this soldier candidate; same production camera, formation, offsets and contact clock.',
  'limits':['Live Shot7/Shot8 and their shipped bakes are unchanged.','Silent source-compositor previews, not Game.draw Gallery playback or hardware audio review.','Compatible elevated-entry drawings and a coordinated rebake are required before adoption.']}
 outputs[OUT/'provenance.json']=encoded(provenance)
 return outputs,frames,registrations


def main():
 parser=argparse.ArgumentParser(__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
 outputs,_,_=products()
 for path,payload in outputs.items():
  if args.check:
   if not path.is_file() or path.read_bytes()!=payload:raise ValueError('Stale soldier front candidate: '+str(path.relative_to(ROOT)))
  else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(payload)
 print(f'{len(outputs)} soldier frontal products reproduce;12 whole drawings /800ms.')


if __name__=='__main__':main()
