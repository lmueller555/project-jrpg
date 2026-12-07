"""Local Blender authoring; no GitHub Actions or Blender runtime dependency."""
from pathlib import Path
import argparse
import subprocess
import tempfile
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'assets/source/cinematics/fire_veinhold/environment/main_island/material_study'
def main():
    p=argparse.ArgumentParser();p.add_argument('--blender',default='blender');p.add_argument('--mode',choices=['proof','render','inspect'],default='proof');p.add_argument('--segment',default='all');p.add_argument('--start',type=int,default=0);p.add_argument('--stop',type=int,default=241);p.add_argument('--output',type=Path,default=Path(tempfile.gettempdir())/'jrpg-material-raw');a=p.parse_args()
    subprocess.run([a.blender,'-b','-t','5','--python-exit-code','1','--python',str(SOURCE/'build_scene.py'),'--','--mode',a.mode,'--segment',a.segment,'--start',str(a.start),'--stop',str(a.stop),'--output',str(a.output)],check=True)
if __name__=='__main__':main()
