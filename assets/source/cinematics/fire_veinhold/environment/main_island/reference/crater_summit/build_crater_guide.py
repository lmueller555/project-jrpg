from pathlib import Path
import runpy,json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
import argparse
parser=argparse.ArgumentParser(description='Reproduce the approved review-time construction companion.')
parser.add_argument('--output-dir',type=Path,default=Path(__file__).resolve().parent)
args=parser.parse_args()
root=Path(__file__).resolve().parents[1]
out=args.output_dir.resolve();out.mkdir(parents=True,exist_ok=True)
m=runpy.run_path(str(root/'build_sheets.py')); h=m['height']; cx,cy=m['CX'],m['CY']
t=np.linspace(0,2*np.pi,721); ex=240*np.cos(t); ey=180*np.sin(t)
hi=np.array([240,180])/np.sqrt(2);lo=-hi
assert np.allclose([h(cx+hi[0],cy+hi[1]),h(cx+lo[0],cy+lo[1]),h(cx,cy)],[620,560,500])
chord=1/np.sqrt((.8/240)**2+(.6/180)**2)
assert np.isclose(2*chord,424.26406871192853)
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':'#302d28','axes.labelcolor':'#302d28','font.size':10})
fig=plt.figure(figsize=(16,10.666),facecolor='#f3e7ce')
gs=fig.add_gridspec(2,2,left=.055,right=.96,top=.88,bottom=.09,hspace=.38,wspace=.20)
fig.suptitle('CRATER & SUMMIT — CONSTRUCTION GUIDE',fontsize=21,y=.965)
fig.text(.5,.92,'Same approved geometry • local offsets from summit center X +350 / Y +280 m • inactive volcano',ha='center',fontsize=11)
a=fig.add_subplot(gs[0,0]); a.set_facecolor('#eddfbf')
x=np.linspace(-320,320,321);y=np.linspace(-250,250,251);xx,yy=np.meshgrid(x,y);z=h(cx+xx,cy+yy)
a.contourf(xx,yy,z,levels=[500,515,530,550,560,580,600,620,650],cmap='copper')
a.plot(ex,ey,color='#202629',lw=2);a.plot(ex*.55,ey*.55,color='#9dada6',lw=1)
a.plot([-260,260],[-195,195],color='#22667b',ls='--',lw=1.5)
a.scatter([hi[0],lo[0]], [hi[1],lo[1]],color='#185e77')
a.text(hi[0]+5,hi[1]+14,'NE +620',fontsize=10);a.text(lo[0]-90,lo[1]-28,'SW +560',fontsize=10)
a.scatter([-40,-25],[40,50],marker='x',color='#97d7db',s=35)
a.annotate('V: proposed steam fissures',xy=(-40,40),xytext=(-295,220),arrowprops={'arrowstyle':'->'},fontsize=10)
a.text(-287,-220,'SW A',color='#22667b');a.text(235,200,'NE A',color='#22667b')
a.set(xlim=(-320,320),ylim=(-250,250),aspect='equal',xlabel='East offset (m)',ylabel='North offset (m)',title='A. Summit plan — north up / opening 480 × 360 m')
a=fig.add_subplot(gs[0,1]);a.set_facecolor('#eddfbf');s=np.linspace(-320,320,2001);zz=h(cx+.8*s,cy+.6*s)
a.fill_between(s,480,zz,color='#64564a');a.plot(s,zz,color='#25282b',lw=2)
for elev in [500,560,620]:a.axhline(elev,color='#8a948f',lw=.7,ls=':')
a.annotate('',xy=(-chord,645),xytext=(chord,645),arrowprops={'arrowstyle':'<->','color':'#22667b'})
a.text(0,650,'424.3 m diagonal opening',ha='center',fontsize=11)
a.text(-chord,553,'SW +560',ha='center');a.text(chord,625,'NE +620',ha='center');a.text(0,504,'Floor +500',ha='center')
a.set(xlim=(-320,320),ylim=(480,680),aspect='equal',xlabel='A–A distance from crater center (m)',ylabel='Elevation above sea (m)',title='B. Aligned A–A section — SW to NE / equal axes')
a=fig.add_subplot(gs[1,0],projection='3d');a.set_facecolor('#eddfbf')
x=np.linspace(-380,380,153);y=np.linspace(-330,330,133);xx,yy=np.meshgrid(x,y);zz=h(cx+xx,cy+yy)
a.plot_surface(xx,yy,zz,cmap='copper',rstride=2,cstride=2,linewidth=0,antialiased=True)
a.set_box_aspect((760,660,180));a.view_init(elev=43,azim=225);a.set_axis_off();a.set_title('C. Oblique from SW looking NE — low rim near / high rim far',fontsize=11,pad=-2)
a=fig.add_subplot(gs[1,1]);a.set_axis_off()
a.text(0,.93,'D. WALL / FLOOR / RESIDUAL-VENT DETAIL',fontsize=13,weight='bold',transform=a.transAxes)
a.text(0,.75,'Basalt wall: fractured dark rock, discontinuous shelves.\nDry floor: fine charcoal ash, scattered angular rubble.\nRust-red dust on exterior gullies; no red emission.',fontsize=12,linespacing=1.6,transform=a.transAxes)
a.text(0,.40,'Proposed V cluster: two small shallow fissures\nnear the NW floor margin; faint thin pale steam.\nNo lava, magma chamber, deep shaft or geyser.',fontsize=12,linespacing=1.6,transform=a.transAxes)
a.text(0,.06,'Rim depths: 60 m SW / 120 m NE.\nFlat inner floor: 264 × 198 m (derived at r = 0.55).\nSurface details do not change the measured silhouette.',fontsize=11,linespacing=1.6,transform=a.transAxes)
fig.text(.5,.025,'REFERENCE PREPARATION ONLY — no completed 3D asset; measured controls remain authoritative; new vent detail awaits user approval.',ha='center',fontsize=10)
fig.savefig(out/'crater_summit_construction_guide.png',dpi=150,facecolor=fig.get_facecolor())
controls={'status':'Unmerged reference preparation; vent surface detail proposed for user review.','units':'metres','approved_base_commit':'df730f010ce56e3c8dfd403d51ba605f24aac2f2','summit_center_world_xy':[cx,cy],'opening_plan_axes':[480,360],'high_rim_ne':{'world_xyz':[cx+hi[0],cy+hi[1],620]},'low_rim_sw':{'world_xyz':[cx+lo[0],cy+lo[1],560]},'floor_elevation':500,'floor_flat_axes_derived':[264,198],'section_A':{'direction_xy':[.8,.6],'opening_chord':2*chord,'vertical_exaggeration':1},'proposed_vent_surface_points_xyz':[[cx-40,cy+40,500],[cx-25,cy+50,500]],'vent_note':'Two shallow surface fissures with faint residual steam. No large geometry removal or crater elevation change. Proposed appearance detail, not previously approved.','source_sha256':hashlib.sha256((root/'build_sheets.py').read_bytes()).hexdigest()}
(out/'construction_controls.json').write_text(json.dumps(controls,indent=2)+'\n')
print('Verified rim/floor levels and 424.264 m aligned chord; construction guide saved.')
