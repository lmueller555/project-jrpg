from pathlib import Path
import runpy,json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle
import argparse
parser=argparse.ArgumentParser(description='Reproduce the approved review-time shoreline construction companion.')
parser.add_argument('--output-dir',type=Path,default=Path(__file__).resolve().parent)
args=parser.parse_args()
root=Path(__file__).resolve().parents[1]
out=args.output_dir.resolve();out.mkdir(parents=True,exist_ok=True)
m=runpy.run_path(str(root/'build_sheets.py'));h=m['height'];land=m['inside'];coast=m['COAST'];mer=m['MEROVAR'];dam=m['DAMAR']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':'#302c26','axes.labelcolor':'#302c26'})
fig=plt.figure(figsize=(16,10.666),facecolor='#f3e7ce');gs=fig.add_gridspec(2,2,left=.055,right=.96,top=.87,bottom=.10,wspace=.22,hspace=.36)
fig.suptitle('SHORELINE & FORELAND — CONSTRUCTION GUIDE',fontsize=21,y=.96)
fig.text(.5,.914,'Same approved island: 3,600 × 2,800 m • sea datum 0 m • terrace +35 m • structures reserved',ha='center',fontsize=12)
a=fig.add_subplot(gs[0,0]);a.set_facecolor('#e8ddc4')
s=np.linspace(-60,140,1201);xy=mer['shore'][None,:]+s[:,None]*mer['inward'];zz=h(xy[:,0],xy[:,1]);a.fill_between(s,-5,zz,color='#665b4c');a.plot(s,zz,color='#25292a',lw=2);a.axhline(0,color='#36778e',lw=1.5)
a.plot([12,72],[35,35],color='#cc9c32',lw=5);a.text(42,40,'50 × 60 m landing, +35 m',ha='center')
a.text(-30,4,'Sea 0 m',ha='center');a.text(110,37,'Flat foreland',ha='center');a.annotate('',xy=(-10,35),xytext=(-10,0),arrowprops={'arrowstyle':'<->'});a.text(-15,18,'35 m',ha='right')
a.set(xlim=(-60,140),ylim=(-5,55),aspect='equal',xlabel='Distance inland from measured shore (m)',ylabel='Elevation (m)',title='A. Representative Merovar shoreline section — equal axes')
a=fig.add_subplot(gs[0,1]);a.set_facecolor('#153949');a.fill(coast[:,0],coast[:,1],color='#a98355')
x=np.linspace(-1800,1800,401);y=np.linspace(-1400,1400,321);xx,yy=np.meshgrid(x,y);z=np.ma.masked_where(~land(xx,yy),h(xx,yy));a.contour(xx,yy,z,levels=[100,200,300,400,500,600],colors='#674d38',linewidths=.8)
a.add_patch(Rectangle((-1200,-1050),750,650,fill=False,edgecolor='#ffe091',linewidth=2,linestyle='--'));a.add_patch(Circle((-600,-700),110,fill=False,edgecolor='#ffe091',linewidth=2))
a.text(-1400,-1250,'FORT 750 × 650 / +35 m',fontsize=9,color='#fff0bf');a.annotate('Reservoir Ø220\nINSIDE reservation',xy=(-600,-700),xytext=(-1700,-180),color='#fff0bf',arrowprops={'arrowstyle':'->','color':'#fff0bf'},fontsize=9)
for b,label in [(mer,'Merovar'),(dam,'Damar')]:
 p=b['corners'];a.fill(p[:,0],p[:,1],color='#ffe091');a.text(*b['inland'],label,color='#fff0bf',fontsize=9)
a.scatter([1330],[-920],color='#94cdd4');a.text(1350,-880,'SE +113',color='#e9fbfc',fontsize=9)
a.set(xlim=(-1900,1900),ylim=(-1500,1500),aspect='equal',xlabel='East X (m)',ylabel='North Y (m)',title='B. Foreland and reserved interfaces — north up')
a=fig.add_subplot(gs[1,0]);a.set_facecolor('#e8ddc4');x=np.linspace(900,1800,1801);y=np.full_like(x,-920);z=h(x,y);a.fill_between(x,0,z,color='#78614a');a.plot(x,z,color='#25292a',lw=2);a.axhline(35,color='#8b8b75',ls=':');a.axhline(0,color='#36778e',lw=1.5);a.scatter([1330],[113],color='#20566b');a.annotate('Crest +113 m\n78 m above terrace',xy=(1330,113),xytext=(1180,160),arrowprops={'arrowstyle':'->'})
a.text(1000,39,'Terrace +35 m');a.set(xlim=(900,1800),ylim=(-10,190),aspect='equal',xlabel='East X (m), section at Y = −920 m',ylabel='Elevation (m)',title='C. Southeast outcrop — inland knoll, not a sea stack')
a=fig.add_subplot(gs[1,1]);a.set_facecolor('#e8ddc4');a.axhspan(-20,0,color='#23516a');a.axhline(0,color='#172b33');a.add_patch(Rectangle((-25,12),50,60,fill=False,edgecolor='#ad7c1f',ls='--',lw=2));a.add_patch(Rectangle((-9,12),18,60,fill=False,edgecolor='#4e8190',ls=':',lw=1.4))
a.annotate('',xy=(-25,82),xytext=(25,82),arrowprops={'arrowstyle':'<->'});a.text(0,85,'50 m',ha='center');a.annotate('',xy=(34,12),xytext=(34,72),arrowprops={'arrowstyle':'<->'});a.text(38,42,'60 m',rotation=90,va='center');a.text(0,42,'18 m clear\nfuture deck\n+35 m',ha='center',va='center');a.text(0,4,'12 m shore buffer',ha='center',fontsize=9)
a.set(xlim=(-48,56),ylim=(-20,98),aspect='equal',xlabel='Across landing (m)',ylabel='Inland from shore (m)',title='D. Both reserved landings — local plan / no bridge built')
fig.text(.5,.025,'Appearance proposals: fractured basalt, thin salt-wet band, small surf, rust-red ash, low scrub. Keep all construction reservations clear.',ha='center',fontsize=11)
fig.savefig(out/'shoreline_foreland_construction_guide.png',dpi=150,facecolor=fig.get_facecolor())
assert float(h(1330,-920))==113
for b in [mer,dam]:assert np.allclose(h(b['corners'][:,0],b['corners'][:,1]),35)
assert np.allclose(h(np.array([-1200,-450,-1200,-450]),np.array([-1050,-1050,-400,-400])),35)
controls={'status':'Unmerged shoreline/foreland reference preparation for user review.','units':'metres','source_geometry_sha256':hashlib.sha256((root/'geometry.json').read_bytes()).hexdigest(),'source_builder_sha256':hashlib.sha256((root/'build_sheets.py').read_bytes()).hexdigest(),'island_bounds':[-1800,-1400,1800,1400],'sea_datum':0,'flat_terrace':35,'fortress_xywh':list(m['FORT']),'reservoir_center':m['RESERVOIR'].tolist(),'reservoir_radius':110,'landings':{name:{'shore_world_xy':b['shore'].tolist(),'corners_world_xy':b['corners'].tolist(),'width':50,'inland_depth':60,'deck_elevation':35,'clear_width':18,'shore_buffer':12} for name,b in [('Merovar',mer),('Damar',dam)]},'southeast_outcrop':{'crest_world_xyz':[1330,-920,113],'prominence_above_terrace':78,'form':'Existing broad inland terrain knoll; not a freestanding sea stack.'},'appearance_proposals':['Fractured charcoal basalt with natural column joints and occasional rockfall','Narrow dark salt-wet band and thin interrupted surf at sea datum','Rust-red ash, stone fragments and low wind-shaped sparse scrub','Terrain detail must not move the coastline, fill clear reservations or alter major heights'],'note':'Builder geometry governs exact metric construction. Painted reference is appearance guidance, not a pixel-certified geometric projection. No structures or bridge lengths are established.'}
(out/'construction_controls.json').write_text(json.dumps(controls,indent=2)+'\n')
print('PASS: +35 m supported landing corners, flat fortress corners, +113 m outcrop crest; guide saved.')
