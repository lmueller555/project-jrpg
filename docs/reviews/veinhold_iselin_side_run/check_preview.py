"""Candidate export and playback checks, separate from visual acceptance."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from cinematic_bridge_run import CinematicBridgeRun
from docs.reviews.veinhold_iselin_side_run.build_preview import OUT,products


def main():
 checks=[]
 outputs,frames,registrations=products()
 for path,payload in outputs.items():assert path.read_bytes()==payload,path
 checks.append('15 source/cell/registration products reproduce exactly')
 assert len({sha256(frame.tobytes()).hexdigest() for frame in frames})==12
 for frame in frames:
  assert frame.size==(128,128)
  assert frame.getchannel('A').getextrema()==(0,255)
  box=frame.getchannel('A').getbbox();assert 0<box[0]<box[2]<128 and 0<box[1]<box[3]<128
 checks.append('12 distinct transparent complete canvases, no clipped silhouettes')
 for filename,duration in (('side_run.gif',800),('side_run_slow.gif',3200)):
  with Image.open(OUT/filename) as movie:
   times=[]
   for tick in range(movie.n_frames):movie.seek(tick);times.append(movie.info['duration'])
   assert movie.n_frames==12 and sum(times)==duration
 checks.append('Normal GIF800ms and quarter-speed GIF3200ms,12 drawings each')
 for filename,count in (('side_run.mp4',240),('bridge_preview.mp4',180)):
  result=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
   '-show_entries','stream=r_frame_rate,nb_frames','-of','json',str(OUT/filename)],text=True))['streams'][0]
  assert result['r_frame_rate']=='60/1' and int(result['nb_frames'])==count
 checks.append('Native videos contain all240/180 display frames at60FPS')
 owner=CinematicBridgeRun(OUT/'bridge_scene.json',allowed_root=ROOT)
 try:
  phase=next(a['phase_offset_seconds'] for a in owner.data['actors'] if a['id']=='iselin')
  start=(.8-phase)%.8;shown=[]
  for tick in range(48):
   actor=next(a for a in owner.samples(start+tick/60)['runners'] if a['id']=='iselin')
   shown.append(actor['frame_index']//2)
  assert shown==[tick//4 for tick in range(48)]
 finally:owner.close()
 checks.append('Production sampler exposes each drawing for four60Hz ticks and retains formation/phase')
 sole_observations={}
 for cycle in ((0,1,2),(6,7,8)):
  centers=[]
  for index in cycle:
   image=frames[index];xs=[x for x in range(128) if image.getpixel((x,115))[3]>=128]
   assert xs,index
   centers.append(sum(xs)/len(xs));sole_observations[str(index)]=centers[-1]
  assert centers[0]>centers[1]>centers[2],centers
 checks.append('Observed planted-boot pixels progress backward through both stance halves')
 from tools.export_prologue_iselin_side_run import ACTOR,products as production_products
 for path,payload in production_products().items():assert path.read_bytes()==payload,path
 for path in (OUT/'actor').iterdir():
  if path.suffix in ('.png','.json'):assert path.read_bytes()==(ACTOR/path.name).read_bytes(),path
 checks.append('Live production bank reproduces and matches all approved actor PNG/manifest bytes')
 record={'checks_passed':checks,'support_sole_centers_native_x':sole_observations,
  'visual_review':['Profile identity and costume sides; complete pose sheets; both anatomical limb exchanges; rejected extra-hand and overextended-foot drawings excluded; normal/slow frame ordering and source-batch/loop boundaries; native bridge-camera stills.',
   'Far hand passes behind the torso at poses3/8 and is intentionally occluded, not present as an extra hand. Far swings remain visible at the opposite contacts.'],
  'limits':['Pixel observations and metadata checks do not prove artistic quality. The user approved the animation artwork; actual Gallery evidence is recorded separately in veinhold_iselin_side_integration.',
   'Bridge clip is silent and uses the current production camera/travel calibration unchanged. Strict world-space foot locking is not claimed by this art review.',
   'This source-review check does not claim other directional runs, soldier conversion, a quest walkthrough or the full repository test suite.']}
 (OUT/'validation.json').write_text(json.dumps(record,indent=2)+'\n')
 for check in checks:print('PASS:',check)


if __name__=='__main__':main()
