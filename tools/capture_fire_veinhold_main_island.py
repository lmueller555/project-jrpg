"""Use the same production Gallery route and capture engine as the material bay."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy');os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT','1')
from pathlib import Path
import argparse,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import capture_fire_veinhold_material_study as capture_tool
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'docs/reviews/fire_veinhold_main_island');p.add_argument('--no-video',action='store_true');a=p.parse_args()
# Capture tool takes an explicit entry ID; no monkeypatch/fake scene is needed.
capture_tool.capture(a.output,not a.no_video,entry_id='fire_veinhold_main_island_study')
