"""Draw proposed 2D construction controls; does not create or alter a 3D asset."""
from pathlib import Path
import hashlib
import json
import math
import os

os.environ.setdefault('MPLCONFIGDIR', '/tmp/jrpg-fortress-reference-mpl')
os.environ.setdefault('XDG_CACHE_HOME', '/tmp/jrpg-fortress-reference-cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[7]
TERRAIN_REFERENCE = HERE.parents[1] / 'reference'
TERRAIN = HERE.parents[1] / 'terrain'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def build():
    fixed = json.loads((TERRAIN_REFERENCE / 'geometry.json').read_text())
    shore = json.loads((TERRAIN_REFERENCE / 'shoreline_foreland/construction_controls.json').read_text())
    buildings = [
        {'id':'A','name':'Command keep','xywh':[280,450,130,120],'height':70},
        {'id':'B1','name':'North barracks','xywh':[70,470,160,70],'height':22},
        {'id':'B2','name':'South barracks','xywh':[70,360,160,70],'height':22},
        {'id':'C','name':'Stores','xywh':[90,110,160,90],'height':18},
        {'id':'D','name':'Workshop','xywh':[480,90,170,90],'height':18},
    ]
    data = {
        'status':'PROPOSED — awaiting user reference approval',
        'units':'metres; local U east, V north; all heights above +35 m grade unless labeled absolute',
        'fixed_site':{'world_xywh':fixed['fortress_xywh'],'grade_z':35,
                      'reservoir_world_center':fixed['reservoir_center'],
                      'reservoir_reservation_diameter':220,
                      'intake_world_xy':fixed['extraction_interface'],
                      'intake_terrain_z':82.0944,'bridge_landings':shore['landings']},
        'proposed':{
            'buildings':buildings,'courtyard_xywh':[280,240,160,150],
            'perimeter_wall':{'height':16,'thickness':8},
            'corner_towers':{'height':32,'footprint_width':30,'count':4},
            'compound_gates':{'west_center_uv':[0,350],'south_center_uv':[360,0],'clear_width':24},
            'bridge_gatehouse':{'footprint_width':44,'footprint_depth':36,'height':32,
                               'clear_arch_width':18,'clear_arch_height':8,
                               'pad_local_across_bounds':[-22,22],
                               'pad_local_inland_bounds':[12,48]},
            'reservoir':{'center_uv':[600,350],'outer_diameter':220,'inner_opening_diameter':160,
                         'rim_z_absolute':55,'floor_z_absolute':36,
                         'energy_band_z_absolute':[41,47],'inlet_z_absolute':53,
                         'containment_pylons':8,'pylon_top_z_absolute':67,
                         'note':'Raised chamber; no excavation; suspended ember-like aether, no liquid lake.'},
            'extraction_head':{'footprint_metres':[96,70],'frame_height_above_anchor':30,
                               'note':'Concept envelope, not a flattened foundation; anchors follow existing rock.'},
            'conduits':{'count':2,'outer_diameter':8,'center_separation':12,
                        'centerline_world_xyz':[[-330,-230,102],[-390,-330,90],[-470,-450,72],[-510,-540,61],[-545,-605,53]],
                        'note':'Engineering concept for supported route; exact bend/support geometry awaits Blender assembly.'},
            'internal_access':{'width':24,
                               'west_centerline_uv':[[0,350],[40,350],[70,320],[260,320],[300,320]],
                               'south_centerline_uv':[[360,0],[360,220],[360,280]]},
            'offsite_roads':'Connections indicated only; full island road grades and bridge lengths not established.',
        },
        'appearance':{'materials':['charcoal basalt','blackened steel','weathered bronze','charcoal cloth'],
                      'heraldry':'copper split-ring and vertical-bar mark',
                      'energy':'amber; confined to machinery/chamber',
                      'warning':'red; separate from cloth and steady windows',
                      'moon':{'azimuth':120,'elevation':15,'angular_diameter':0.8},
                      'finish':'clustered pixel art, controlled ramps and thin near-black accents'},
        'source_bindings':{
            str((TERRAIN_REFERENCE/'geometry.json').relative_to(ROOT)):digest(TERRAIN_REFERENCE/'geometry.json'),
            str((TERRAIN/'main_island.blend').relative_to(ROOT)):digest(TERRAIN/'main_island.blend'),
        },
        'authority':'Fixed site controls retain prior approval. All new architecture and heights are proposals. Numeric controls own dimensions; generated artwork is illustrative.',
    }
    checks = {'fixed_site_matches':data['fixed_site']['world_xywh']==[-1200.,-1050.,750.,650.],
              'reservoir_matches_world_center':[-1200+600,-1050+350]==fixed['reservoir_center'],
              'reservoir_contained':0<=600-110 and 600+110<=750 and 0<=350-110 and 350+110<=650,
              'vessel_above_existing_grade':36>=35,
              'gatehouse_fits_pad':44<=50 and 0<=12<48<=60,
              'gatehouse_clearance':18>=shore['landings']['Merovar']['clear_width'],
              'buildings_contained':all(8<=b['xywh'][0] and 8<=b['xywh'][1] and b['xywh'][0]+b['xywh'][2]<=742 and b['xywh'][1]+b['xywh'][3]<=642 for b in buildings),
              'buildings_clear_reservoir':all(math.hypot(max(b['xywh'][0]-600,0,600-(b['xywh'][0]+b['xywh'][2])),max(b['xywh'][1]-350,0,350-(b['xywh'][1]+b['xywh'][3])))>110 for b in buildings)}
    assert all(checks.values()), checks
    (HERE/'construction_controls_R1.json').write_text(json.dumps(data,indent=2)+'\n')
    (HERE/'control_validation_R1.json').write_text(json.dumps({'pass':True,'scope':'2D numeric controls only; not certification of generated artwork or a Blender asset','checks':checks},indent=2)+'\n')
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'none'})
    fig,ax=plt.subplots(figsize=(11,10.4),layout='constrained')
    fig.patch.set_facecolor('#f5ecd9');ax.set_facecolor('#ece0c9')
    ax.add_patch(Rectangle((0,0),750,650,facecolor='#b99779',edgecolor='#34363b',lw=6))
    ax.add_patch(Rectangle((8,8),734,634,fill=False,edgecolor='#575961',lw=1))
    for x,y in [(0,0),(720,0),(0,620),(720,620)]:
        ax.add_patch(Rectangle((x,y),30,30,facecolor='#454a54',edgecolor='#181e27',lw=1))
    colors={'A':'#606873','B1':'#777d81','B2':'#777d81','C':'#8c7e69','D':'#7a7369'}
    for b in buildings:
        x,y,w,h=b['xywh'];ax.add_patch(Rectangle((x,y),w,h,facecolor=colors[b['id']],edgecolor='#151c25',lw=2))
        ax.text(x+w/2,y+h/2,f"{b['id']}  {b['name']}\n{w} × {h} m\nH {b['height']} m",ha='center',va='center',color='white',fontsize=9)
    ax.add_patch(Rectangle((280,240),160,150,facecolor='#c4b19a',edgecolor='#77624a',lw=2))
    ax.text(360,365,'E  SERVICE YARD\n160 × 150 m',ha='center',va='center',fontsize=9)
    for points in data['proposed']['internal_access'].values():
        if not isinstance(points,list):continue
        ax.plot(*zip(*points),color='#d0c3ab',lw=18,solid_capstyle='butt',zorder=3)
        ax.plot(*zip(*points),color='#675d4f',lw=1,ls='--',zorder=4)
    ax.add_patch(Circle((600,350),110,facecolor='#555966',edgecolor='#1c232e',lw=3,zorder=5))
    ax.add_patch(Circle((600,350),80,facecolor='#d78722',edgecolor='#ac742e',lw=2,zorder=6))
    for i in range(8):
        a=2*math.pi*i/8;x=600+99*math.cos(a);y=350+99*math.sin(a)
        ax.add_patch(Rectangle((x-7,y-7),14,14,facecolor='#373e4d',edgecolor='#d3ac63',lw=1,zorder=7))
    ax.text(600,350,'F  RESERVOIR\nØ220 outer / Ø160 opening\nRaised rim +55 m absolute',ha='center',va='center',fontsize=9,zorder=8)
    route=data['proposed']['conduits']['centerline_world_xyz']
    for off in [-6,6]:
        xs=[];ys=[]
        for i,p in enumerate(route):
            before=route[max(0,i-1)];after=route[min(len(route)-1,i+1)]
            dx=after[0]-before[0];dy=after[1]-before[1];length=math.hypot(dx,dy)
            xs.append(p[0]+1200-off*dy/length);ys.append(p[1]+1050+off*dx/length)
        ax.plot(xs,ys,color='#9a5d24',lw=6,zorder=8)
        ax.plot(xs,ys,color='#f1b44d',lw=2,zorder=9)
    ax.annotate('TO EXTRACTION HEAD\nCenterlines only: 2 × Ø8 m',xy=(755,640),xytext=(490,600),arrowprops={'arrowstyle':'->','color':'#593c28'},fontsize=9)
    ax.text(-15,350,'WEST GATE\n24 m clear',ha='right',va='center',fontsize=9)
    ax.text(360,-18,'SOUTH SERVICE GATE — 24 m clear',ha='center',va='top',fontsize=9)
    ax.annotate('N',xy=(790,620),xytext=(790,550),ha='center',va='center',arrowprops={'arrowstyle':'-|>','lw':2},fontsize=14)
    ax.plot([0,100],[-65,-65],color='#1e2833',lw=5);ax.text(50,-60,'100 m',ha='center',va='bottom')
    ax.set(xlim=(-85,825),ylim=(-90,700),xlabel='Local U east (m)',ylabel='Local V north (m)',aspect='equal')
    ax.set_title('FIRE VEINHOLD — EXACT FOOTPRINT CONTROL R1\n750 × 650 m site; grade +35 m; architecture PROPOSED',fontsize=14)
    ax.grid(alpha=.15);fig.text(.5,.005,'Flat orthographic control; not a beauty render. Heights are above grade unless marked absolute.',ha='center',fontsize=9)
    for suffix in ['svg','png']:fig.savefig(HERE/f'measured_compound_plan_R1.{suffix}',dpi=160)
    plt.close(fig)
    fig,axes=plt.subplots(2,2,figsize=(14,9),layout='constrained')
    fig.patch.set_facecolor('#f5ecd9')
    for ax in axes.flat:ax.set_facecolor('#ece0c9');ax.set_aspect('equal');ax.grid(alpha=.15)
    ax=axes[0,0];ax.axhline(35,color='#574636',lw=2)
    ax.add_patch(Rectangle((-65,35),130,70,facecolor='#68717d',edgecolor='#1b232d'))
    ax.add_patch(Rectangle((95,35),8,16,facecolor='#414a59'));ax.add_patch(Rectangle((135,35),30,32,facecolor='#414a59'))
    ax.text(0,72,'KEEP\n130 m width\n70 m above grade\napex +105 m',ha='center',va='center',fontsize=9)
    ax.text(99,15,'WALL 16 m',ha='center',fontsize=8);ax.text(150,5,'TOWER 32 m',ha='center',fontsize=8)
    ax.set(xlim=(-85,185),ylim=(0,125),title='A — Proposed height hierarchy; common sea datum')
    ax=axes[0,1]
    ax.add_patch(Rectangle((-22,35),44,32,facecolor='#555f70',edgecolor='#202936'))
    ax.add_patch(Rectangle((-9,35),18,8,facecolor='#ece0c9',edgecolor='#262d35'))
    ax.axhline(35,color='#574636',lw=2);ax.text(0,77,'44 m width × 36 m DEPTH × 32 m HEIGHT',ha='center',fontsize=9)
    ax.text(0,23,'Clear arch 18 m W × 8 m H\nDeck / grade +35 m',ha='center',fontsize=9)
    ax.set(xlim=(-35,35),ylim=(10,85),title='B — Bridge gatehouse FRONT; depth is not height')
    ax=axes[1,0];ax.axhline(35,color='#574636',lw=2)
    ax.add_patch(Rectangle((-110,35),220,1,facecolor='#444b55'))
    for x in [-110,80]:ax.add_patch(Rectangle((x,36),30,19,facecolor='#535b67',edgecolor='#202733'))
    ax.add_patch(Rectangle((-80,41),160,6,facecolor='#eaa331',alpha=.65));ax.text(0,44,'SUSPENDED AETHER — NO LIQUID SURFACE',ha='center',va='center',fontsize=7)
    ax.text(0,72,'Ø220 m outer; Ø160 m opening\nrim +55 / floor +36 / grade +35 m ABSOLUTE',ha='center',fontsize=9)
    ax.text(0,16,'Raised vessel: no terrain excavation; pylons reach +67 m',ha='center',fontsize=9)
    ax.set(xlim=(-125,125),ylim=(0,90),title='C — Reservoir central cross-section; shared sea datum')
    ax=axes[1,1];points=data['proposed']['conduits']['centerline_world_xyz'];chain=[0.]
    for a,b in zip(points,points[1:]):chain.append(chain[-1]+math.dist(a[:2],b[:2]))
    ax.plot(chain,[p[2] for p in points],color='#b46c28',lw=5,marker='o')
    ax.text(chain[0],115,'Head outlet +102 m\nTerrain anchor +82.0944 m',ha='left',fontsize=9)
    ax.text(chain[-1],35,'Reservoir inlet +53 m',ha='right',fontsize=9)
    ax.set(xlim=(-10,chain[-1]+10),ylim=(20,140),title='D — Proposed conduit elevation; NOT ground profile',xlabel='Horizontal chainage (m)',ylabel='Absolute Z (m)')
    fig.suptitle('FIRE VEINHOLD — MEASURED SECTIONS R1 / PROPOSED ARCHITECTURE',fontsize=15)
    fig.text(.5,.005,'Numeric controls govern scale. Support feet and offsite road grades require later terrain-fit validation.',ha='center',fontsize=9)
    for suffix in ['svg','png']:fig.savefig(HERE/f'measured_elevations_sections_R1.{suffix}',dpi=160)
    plt.close(fig)
    print(json.dumps({'numeric_controls_pass':all(checks.values()),'checks':checks,'architecture_status':data['status']},indent=2))

if __name__=='__main__':build()
