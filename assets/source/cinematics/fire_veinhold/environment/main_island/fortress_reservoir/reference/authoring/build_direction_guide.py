"""Numeric drawing aid for camera direction, not a modeled asset or approved art."""
from pathlib import Path
import os,json,math
os.environ['MPLCONFIGDIR']='/tmp/jrpg-fortress-reference-mpl'
os.environ['XDG_CACHE_HOME']='/tmp/jrpg-fortress-reference-cache'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
base=Path(__file__).resolve().parent.parent
p=json.loads((base/'construction_controls_R1.json').read_text())['proposed']
fig=plt.figure(figsize=(16,12),layout='constrained')
def box(ax,x,y,w,d,z,h,c):
    v=np.array([[x,y,z],[x+w,y,z],[x+w,y+d,z],[x,y+d,z],[x,y,z+h],[x+w,y,z+h],[x+w,y+d,z+h],[x,y+d,z+h]])
    faces=[[v[i] for i in inds] for inds in [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]]
    ax.add_collection3d(Poly3DCollection(faces,facecolors=c,edgecolors='#242b35',linewidths=.5,alpha=1))
for i,(name,az) in enumerate([('NW looking SE',135),('NE looking SW',45),('SE looking NW',-45),('SW looking NE',-135)]):
    ax=fig.add_subplot(2,2,i+1,projection='3d',computed_zorder=False)
    box(ax,0,0,750,650,-4,4,'#d7ccb7')
    for b in p['buildings']:
        x,y,w,d=b['xywh'];box(ax,x,y,w,d,0,b['height'],'#557db0' if b['id']=='A' else '#9aaa9a')
        ax.text(x+w/2,y+d/2,b['height']+8,b['id'],ha='center',fontsize=14,color='#0a1628')
    for x,y,w,d in [(0,0,750,8),(0,642,750,8),(0,0,8,650),(742,0,8,650)]:box(ax,x,y,w,d,0,16,'#9a9fa7')
    for x,y in [(0,0),(720,0),(0,620),(720,620)]:box(ax,x,y,30,30,0,32,'#7d828c')
    th=np.linspace(0,2*math.pi,80)
    outer=np.stack([600+110*np.cos(th),350+110*np.sin(th),np.full_like(th,20)],axis=1)
    inner=np.stack([600+80*np.cos(th),350+80*np.sin(th),np.full_like(th,20)],axis=1)
    faces=[]
    for j in range(len(th)-1):
        faces.extend([[outer[j],outer[j+1],inner[j+1],inner[j]], [outer[j],outer[j+1],[*outer[j+1,:2],0],[*outer[j,:2],0]]])
    ax.add_collection3d(Poly3DCollection(faces,facecolors='#b58a3a',edgecolors='#7d632a',linewidths=.2))
    ax.text(600,350,38,'RESERVOIR',ha='center',color='#714808',fontsize=12)
    pts=np.array(p['conduits']['centerline_world_xyz'])
    for delta in [-6,6]:ax.plot(pts[:,0]+1200+delta,pts[:,1]+1050,pts[:,2]-35,color='#e87516',linewidth=3)
    ax.text(735,620,50,'NE INTAKE',fontsize=10)
    ax.text(360,-35,5,'SOUTH GATE',fontsize=10,ha='center')
    ax.set(xlim=(-40,800),ylim=(-40,870),zlim=(0,140),xlabel='East +U',ylabel='North +V',zlabel='Above grade')
    ax.set_box_aspect((840,910,220));ax.view_init(elev=35,azim=az);ax.set_proj_type('ortho')
    ax.set_title(name,fontsize=17)
fig.suptitle('NUMERIC CAMERA-DIRECTION GUIDE ONLY — not finished art or Blender geometry',fontsize=20)
fig.savefig(Path(__file__).with_name('direction_layout_guide_R1.png'),dpi=120)
