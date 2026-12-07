"""Draw new metric reference plots from one analytic terrain definition.

This script never reads or edits the previous painted raster sheets. Those
remain appearance studies. SVG/PDF and raster previews below are new measured
engineering figures for reference approval, not a finished Blender/game asset.
"""
from pathlib import Path
import hashlib
import json
import math

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, LightSource
from matplotlib.path import Path as MPath
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle
from matplotlib.ticker import MultipleLocator
import numpy as np
from scipy.optimize import brentq

OUT = Path(__file__).resolve().parent
PAPER = '#f4ecd9'
INK = '#292b29'
SEA = '#20444d'
ACCENT = '#b35c35'
BLUE = '#357a88'
RESERVE = '#e3c47c'
CX, CY = 350., 280.
A, B = 240., 180.
RADIUS = 1000.
FORT = (-1200., -1050., 750., 650.)
RESERVOIR = np.array([-600., -700.])
EXTRACTION = np.array([CX-680., CY-510.])
LEVELS = [100., 200., 300., 400., 500., 550., 580., 600.]
DX = 2.
DRAW_METRICS = []
APPROACH_START = np.array([-1700.,1190.])
APPROACH_VECTOR = np.array([np.cos(np.pi/8),-np.sin(np.pi/8)])*500

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 10, 'text.color': INK,
    'axes.labelcolor': INK, 'axes.edgecolor': '#928772',
    'xtick.color': INK, 'ytick.color': INK,
    'svg.fonttype': 'none', 'pdf.fonttype': 42,
})


def coast_points():
    # One smooth but asymmetric coastline, normalized in metric coordinates.
    t = np.linspace(0, 2*np.pi, 2601)
    def bump(angle, width, amount):
        d = np.arctan2(np.sin(t-angle), np.cos(t-angle))
        return amount*np.exp(-(d/width)**2)
    r = (1+.055*np.sin(5*t+.4)+.033*np.sin(9*t-.8)
         +.018*np.sin(17*t)+bump(-.70,.13,.22)
         +bump(2.38,.16,.11)-bump(-2.5,.17,.08))
    # Broad coastal plateaus need a fuller foreland than a narrow ellipse.
    # A softened superellipse leaves the entire cone and both interfaces on land.
    x = r*np.sign(np.cos(t))*np.abs(np.cos(t))**(2/3)
    y = r*np.sign(np.sin(t))*np.abs(np.sin(t))**(2/3)
    x = (x-x.min())/(x.max()-x.min())*3600-1800
    y = (y-y.min())/(y.max()-y.min())*2800-1400
    return np.column_stack((x,y))


COAST = coast_points()
LAND = MPath(COAST, closed=True)


def inside(x,y):
    x,y = np.broadcast_arrays(x,y)
    return LAND.contains_points(np.column_stack((x.ravel(),y.ravel()))).reshape(x.shape)


def height(x,y):
    """Metres above sea level. Explicit flat foreland and crater floor."""
    x,y = np.broadcast_arrays(np.asarray(x,dtype=float),np.asarray(y,dtype=float))
    dx,dy=x-CX,y-CY
    radial=np.hypot(dx,dy)
    angle=np.arctan2(dy,dx)
    ellipse=np.hypot(dx/A,dy/B)
    theta=np.arctan2(dy/B,dx/A)
    rim=590+30*np.cos(theta-np.pi/4)
    r0=1/np.sqrt((np.cos(angle)/A)**2+(np.sin(angle)/B)**2)
    t=np.clip((radial-r0)/(RADIUS-r0),0,1)
    z=35+(rim-35)*(1-t)**1.45
    for gully in (-2.40,-.60,2.10):
        da=np.arctan2(np.sin(angle-gully),np.cos(angle-gully))
        z-=22*np.exp(-(da/.055)**2)*np.sin(np.pi*t)**2
    wall=np.interp(ellipse,[0,.55,.68,.74,.90,1],[0,0,.25,.25,.75,1])
    z=np.where(ellipse<=1,500+(rim-500)*wall,z)
    z=np.where(radial>=RADIUS,35,z)
    # Southeast headland outcrop; does not disturb the flat construction terrace.
    headland=35+78*np.exp(-((x-1330)/170)**2-((y+920)/220)**2)
    z=np.maximum(z,headland)
    return np.where(inside(x,y),z,0.)


def bridge(name,angle):
    u=np.array([np.cos(angle),np.sin(angle)])
    radius=brentq(lambda r: 1. if inside(*(u*r)) else -1.,0,2500,xtol=1e-7)
    shore=u*radius
    inward=-u
    transverse=np.array([-inward[1],inward[0]])
    # Buffer behind the waterline keeps all four corners supported by dry land.
    sea_edge=shore+inward*12.
    center=sea_edge+inward*30.
    corners=np.array([center+inward*along+transverse*across
                      for along,across in ((-30,-25),(30,-25),(30,25),(-30,25))])
    return dict(name=name,shore=shore,inward=inward,transverse=transverse,
                sea_edge=sea_edge,center=center,inland=sea_edge+inward*60,
                corners=corners)


MEROVAR=bridge('Merovar',np.deg2rad(158))
DAMAR=bridge('Damar / Othara',np.deg2rad(32))
U=np.array([.8,.6])
SECTION_A=np.array([[CX,CY]-1000*U,[CX,CY]+1000*U])
SECTION_B=np.array([MEROVAR['sea_edge']-160*MEROVAR['inward'],
                    MEROVAR['sea_edge'],MEROVAR['inland'],
                    [-1450,-600],[-1200,-700],[-450,-700],EXTRACTION])


def sample_route(points,step=1.):
    points=np.asarray(points);segments=[];chainage=[];offset=0.
    for a,b in zip(points[:-1],points[1:]):
        length=np.linalg.norm(b-a)
        s=np.linspace(0,length,int(np.ceil(length/step))+1)
        segments.append(a+(b-a)*s[:,None]/length)
        chainage.append(s+offset);offset+=length
    xy=np.concatenate(segments);s=np.concatenate(chainage)
    return s,xy,height(xy[:,0],xy[:,1])


def route_distance(points,point):
    offset=0.
    for a,b in zip(points[:-1],points[1:]):
        ab=b-a;length=np.linalg.norm(ab);t=np.dot(point-a,ab)/length**2
        projection=a+np.clip(t,0,1)*ab
        if np.linalg.norm(projection-point)<1e-5:
            return offset+np.clip(t,0,1)*length
        offset+=length
    raise ValueError(('Point not on section',point))


def note(ax,x,y,text,**kwargs):
    kwargs.setdefault('fontsize',9)
    return ax.text(x,y,text,bbox=dict(boxstyle='round,pad=.25',fc=PAPER,ec='none',alpha=.94),
                   va='center',**kwargs)


def leader(ax,point,label,xytext):
    ax.annotate(label,point,xytext=xytext,fontsize=9,ha='left',va='center',
                bbox=dict(boxstyle='round,pad=.3',fc=PAPER,ec='#ad9e82',lw=.6,alpha=.96),
                arrowprops=dict(arrowstyle='-',color=INK,lw=.8),zorder=20)


def dimension(ax,a,b,label,offset=0,color=INK,fontsize=9):
    a,b=np.asarray(a,float),np.asarray(b,float)
    delta=b-a;normal=np.array([-delta[1],delta[0]])/np.linalg.norm(delta)
    aa,bb=a+offset*normal,b+offset*normal
    for p,q in ((a,aa),(b,bb)):
        ax.plot([p[0],q[0]],[p[1],q[1]],color=color,lw=.65,zorder=21)
    ax.annotate('',bb,aa,arrowprops=dict(arrowstyle='<->',color=color,lw=.9),zorder=21)
    middle=(aa+bb)/2
    ax.text(*middle,label,ha='center',va='center',fontsize=fontsize,color=color,
            bbox=dict(fc=PAPER,ec='none',pad=1.8),zorder=22)


def header(fig,title,subtitle):
    fig.text(.045,.965,'CINDER ISLES  /  MAIN ISLAND',fontsize=12,weight='bold',color=ACCENT)
    fig.text(.045,.931,title,fontsize=25,weight='bold')
    fig.text(.045,.904,subtitle,fontsize=10.5)
    fig.add_artist(plt.Line2D([.045,.955],[.889,.889],transform=fig.transFigure,color=INK,lw=1))
    fig.text(.045,.026,'REFERENCE APPROVAL DRAFT  •  METRES ABOVE SEA LEVEL  •  FUTURE STRUCTURES RESERVED',fontsize=9)
    fig.text(.955,.026,'ONE SHARED TERRAIN DEFINITION  /  1:1 METRIC AXES',fontsize=9,ha='right')


def save(fig,stem):
    fig.canvas.draw()
    metric_axes = [ax for ax in fig.axes if ax.get_aspect() == 1.0]
    for index,ax in enumerate(metric_axes):
        origin=ax.transData.transform((0,0))
        east=ax.transData.transform((100,0))
        north=ax.transData.transform((0,100))
        sx=float(np.linalg.norm(east-origin)/100)
        sy=float(np.linalg.norm(north-origin)/100)
        assert abs(sx-sy)<1e-9,(stem,index,sx,sy)
        DRAW_METRICS.append(dict(sheet=stem,axis=index,
                                 pixels_per_metre_x=sx,pixels_per_metre_y=sy))
    for suffix in ('svg','pdf'):
        fig.savefig(OUT/(stem+'.'+suffix),facecolor=PAPER)
    fig.savefig(OUT/(stem+'.png'),dpi=170,facecolor=PAPER)
    fig.savefig(OUT/(stem+'_preview.png'),dpi=95,facecolor=PAPER)
    plt.close(fig)


def make_plan(x,y,z):
    fig=plt.figure(figsize=(22,16),facecolor=PAPER)
    header(fig,'MASTER SITE PLAN  /  R3','Orthographic survey drawing • X east / Y north • common horizontal scale; sea level = 0 m')
    ax=fig.add_axes([.055,.115,.665,.75],facecolor=SEA)
    cmap=LinearSegmentedColormap.from_list('basalt_ash',
        [(0,'#9c986d'),(.12,'#a98c61'),(.30,'#a07453'),(.55,'#885944'),(.8,'#6c5147'),(1,'#393e3e')])
    ls=LightSource(azdeg=315,altdeg=45)
    rgb=ls.shade(z,cmap,vert_exag=1,dx=DX,dy=DX,vmin=35,vmax=620,blend_mode='soft')
    rgb[z==0]=matplotlib.colors.to_rgba(SEA)
    ax.imshow(rgb,extent=[x[0],x[-1],y[0],y[-1]],origin='lower',interpolation='bilinear',zorder=0)
    ax.plot(COAST[:,0],COAST[:,1],color='#101d1e',lw=1.2)
    masked=np.ma.masked_where(z<=35,z)
    contours=ax.contour(x,y,masked,levels=LEVELS,colors='#eed9b2',linewidths=.7,alpha=.95)
    ax.clabel(contours,levels=[100,200,300,400,500,600],fmt=lambda n:f'{n:.0f}',fontsize=8,inline=True)
    ellipse_t=np.linspace(0,2*np.pi,400)
    ax.plot(CX+A*np.cos(ellipse_t),CY+B*np.sin(ellipse_t),color=INK,lw=1.4)
    ax.add_patch(Circle((CX,CY),RADIUS,fill=False,color=INK,lw=.9,ls=(0,(6,4))))
    ax.add_patch(Rectangle(FORT[:2],FORT[2],FORT[3],fill=False,ec=RESERVE,lw=2,ls=(0,(6,3))))
    ax.add_patch(Circle(RESERVOIR,110,fill=False,ec=RESERVE,lw=2,ls=(0,(5,3))))
    ax.plot(*EXTRACTION,'s',color=RESERVE,ms=7,mec=INK)
    for off in (-15,15):
        ax.plot([EXTRACTION[0]+off,-445+off,RESERVOIR[0]+off],
                [EXTRACTION[1],-450,RESERVOIR[1]],color=RESERVE,lw=1.4,ls=(0,(5,3)))
    # Planned approaches remain guides and do not assert completed roads.
    for pad,route in ((MEROVAR,[MEROVAR['inland'],[-1450,-600],[-1200,-700]]),
                      (DAMAR,[DAMAR['inland'],[1450,-200],[700,-1100],[-450,-1100],[-450,-700]])):
        ax.add_patch(Polygon(pad['corners'],fc=RESERVE,ec=INK,lw=.9,zorder=10))
        stub=np.array([pad['sea_edge'],pad['sea_edge']-pad['inward']*260])
        ax.plot(stub[:,0],stub[:,1],color=RESERVE,ls='--',lw=1.2)
        route=np.array(route);ax.plot(route[:,0],route[:,1],color=RESERVE,ls=(0,(3,4)),lw=1.2)
    ax.plot(SECTION_A[:,0],SECTION_A[:,1],color='#8cd2dc',lw=1.8,zorder=15)
    ax.plot(SECTION_B[:,0],SECTION_B[:,1],color='#94c8ef',lw=1.5,ls=(0,(8,3)),zorder=15)
    for label,points,color in (('A',SECTION_A,'#8cd2dc'),('B',SECTION_B,'#94c8ef')):
        for p in (points[0],points[-1]):
            ax.text(*p,label,color=INK,weight='bold',fontsize=11,ha='center',va='center',
                    bbox=dict(boxstyle='circle,pad=.2',fc=color,ec=INK,lw=.7),zorder=25)
    leader(ax,(CX,CY),'CRATER FLOOR  +500 m',(750,680))
    high=np.array([CX+A/np.sqrt(2),CY+B/np.sqrt(2)])
    low=np.array([CX-A/np.sqrt(2),CY-B/np.sqrt(2)])
    leader(ax,high,'NE RIM  +620 m',(870,1030))
    leader(ax,low,'SW RIM  +560 m',(-810,610))
    leader(ax,RESERVOIR,'RESERVOIR  Ø220 m\nInside fortress reservation',(-230,-890))
    leader(ax,(-1170,-1020),'FORTRESS RESERVATION\n750 × 650 m  /  ground +35 m',(-1560,-1190))
    leader(ax,MEROVAR['center'],'MEROVAR LANDING\n50 × 60 m / deck +35 m',(-1800,1070))
    leader(ax,DAMAR['center'],'DAMAR / OTHARA LANDING\n50 × 60 m / deck +35 m',(980,1360))
    leader(ax,EXTRACTION,'LOWER-FLANK INTERFACE\nReserved position',(-1350,-160))
    dimension(ax,(-1800,-1400),(1800,-1400),'3,600 m',offset=-125)
    dimension(ax,(-1800,-1400),(-1800,1400),'2,800 m',offset=150)
    # Landmarks are grounded in the same analytic field.
    ax.plot([1100,1600],[-1225,-1225],color=PAPER,lw=4)
    for q in (1100,1350,1600):ax.plot([q,q],[-1250,-1200],color=PAPER,lw=1.3)
    ax.text(1350,-1155,'0                 500 m',color=PAPER,ha='center',fontsize=9)
    ax.annotate('N',(1640,1210),(1640,920),color=PAPER,weight='bold',ha='center',
                arrowprops=dict(arrowstyle='-|>',color=PAPER,lw=1.6),fontsize=14)
    ax.annotate('ESE approach',APPROACH_START+APPROACH_VECTOR,APPROACH_START,color=PAPER,fontsize=9,
                arrowprops=dict(arrowstyle='->',color=PAPER))
    ax.set(xlim=(-2030,1900),ylim=(-1660,1530),aspect='equal')
    ax.set_xlabel('Easting X (m)');ax.set_ylabel('Northing Y (m)')
    ax.xaxis.set_major_locator(MultipleLocator(500));ax.yaxis.set_major_locator(MultipleLocator(500))
    ax.tick_params(labelsize=8)

    side=fig.add_axes([.75,.10,.205,.77]);side.axis('off')
    blocks=[('CHECKED METRIC DIMENSIONS',[
        'Island: 3,600 E–W × 2,800 N–S',
        'Cone base: Ø2,000', 'Crater axes: 480 E–W × 360 N–S',
        'NE rim: +620 / SW rim: +560', 'Crater floor: +500',
        'Highest-rim depth: 120', 'Lower-rim depth: 60',
        'Fortress: 750 × 650 / ground +35', 'Reservoir: Ø220, inside fortress',
        'Each pad: 50 wide × 60 deep', 'Clear deck: 18 / deck elevation +35']),
        ('SECTIONS THAT MATCH SHEET 2',[
        'A–A: straight SW–NE cut through', 'both extreme rim landmarks.',
        'Actual diagonal opening: 424.3 m.', 'It is not a 480 m axial section.',
        'B–B: explicitly bent route from', 'Merovar through the flat terrace',
        'to the reserved lower-flank intake.']),
        ('GEOMETRY / CONTOUR KEY',[
        'Contours: 100 m principal interval;', '550 / 580 m supplemental lines.',
        'All levels come from one terrain.', 'Dashed gold: future reservations.',
        'Blue lines: exact section alignments.', 'All measurements are in metres.',
        'Full bridge lengths remain open.'])]
    yy=.98
    for title,lines in blocks:
        side.text(0,yy,title,weight='bold',fontsize=11,color=ACCENT);yy-=.035
        for line in lines:side.text(0,yy,line,fontsize=10);yy-=.023
        yy-=.028
    # Precisely scaled plan insets, separately annotated as enlarged.
    inset=fig.add_axes([.765,.082,.185,.13],facecolor=PAPER)
    inset.add_patch(Rectangle((-25,0),50,60,fc='#d6c19a',ec=INK,lw=1.2))
    inset.add_patch(Rectangle((-9,0),18,60,fill=False,ec=BLUE,lw=1))
    dimension(inset,(-25,0),(25,0),'50 m',offset=-13,fontsize=8)
    dimension(inset,(25,0),(25,60),'60 m',offset=-15,fontsize=8)
    note(inset,0,31,'18 m clear\nDeck +35',ha='center',fontsize=8)
    inset.set(xlim=(-55,65),ylim=(-25,78),aspect='equal');inset.axis('off')
    inset.set_title('LANDING DETAIL  /  ENLARGED',fontsize=9,loc='left')
    save(fig,'main_island_master_site_plan_R3')
    return contours


def profile(ax,station,z,title,width,screen_left,screen_right):
    ax.set_facecolor(PAPER)
    ax.axhline(0,color=BLUE,lw=1)
    ax.fill_between(station,0,z,color='#986951',alpha=.95)
    ax.fill_between(station,0,np.minimum(z,35),color='#bca57d')
    ax.plot(station,z,color=INK,lw=1.3)
    ax.set(xlim=(-1920,1920),ylim=(-105,710),aspect='equal')
    ax.set_yticks([0,200,400,600]);ax.set_xticks([])
    ax.grid(axis='y',color='#cbbfa9',ls='--',lw=.5)
    ax.set_title(title,loc='left',fontsize=11,weight='bold',pad=9)
    ax.set_yticks([0,200,400,620])
    ax.text(.01,.92,'Elevation (m)',transform=ax.transAxes,fontsize=8)
    ax.text(.01,.04,screen_left,transform=ax.transAxes,fontsize=8)
    ax.text(.99,.04,screen_right,transform=ax.transAxes,fontsize=8,ha='right')
    dimension(ax,(-width/2,0),(width/2,0),f'{width:,.0f} m',offset=-70,fontsize=9)
    for spine in ax.spines.values():spine.set_visible(False)


def make_sections(x,y,z):
    fig=plt.figure(figsize=(22,16),facecolor=PAPER)
    header(fig,'ELEVATIONS & SECTIONS  /  R2','Companion to master R3 • identical horizontal / vertical metric scale in every plotted view • no vertical exaggeration')
    positions=[(.06,.685),(.54,.685),(.06,.475),(.54,.475)]
    values=[(-x[::-1],np.max(z,axis=0)[::-1],'NORTH  /  LOOKING SOUTH',3600,'EAST','WEST'),
            (x,np.max(z,axis=0),'SOUTH  /  LOOKING NORTH',3600,'WEST','EAST'),
            (-y[::-1],np.max(z,axis=1)[::-1],'WEST  /  LOOKING EAST',2800,'NORTH','SOUTH'),
            (y,np.max(z,axis=1),'EAST  /  LOOKING WEST',2800,'SOUTH','NORTH')]
    for (left,bottom),args in zip(positions,values):
        ax=fig.add_axes([left,bottom,.40,.16]);profile(ax,*args)
    fig.text(.06,.458,'Elevations show the visible outer envelope. The +500 m crater floor is hidden behind the rim; its depth is shown in section A–A.',fontsize=10)

    ax=fig.add_axes([.06,.205,.40,.20],facecolor=PAPER)
    s,xy,az=sample_route(SECTION_A,.5);s=s-1000
    ax.fill_between(s,0,az,color='#946950',hatch='///',edgecolor='#68584b',lw=.2)
    ax.plot(s,az,color=INK,lw=1.3);ax.axhline(0,color=BLUE,lw=1)
    ax.set(xlim=(-1100,1100),ylim=(-40,710),aspect='equal',xlabel='A–A distance from crater center (m)',ylabel='Elevation (m)')
    ax.set_yticks([0,200,400,500,560,620]);ax.tick_params(labelsize=8);ax.grid(axis='y',color='#c7bca5',ls='--',lw=.5)
    ax.set_title('A–A  /  STRAIGHT SW–NE VOLCANO SECTION',loc='left',fontsize=11,weight='bold',pad=16)
    chord=math.sqrt((A/math.sqrt(2))**2+(B/math.sqrt(2))**2)
    ax.plot([-chord,chord],[560,620],'o',color=ACCENT,ms=4)
    dimension(ax,(-chord,665),(chord,665),'424.3 m diagonal opening',fontsize=8)
    dimension(ax,(-285,500),(-285,560),'60 m',fontsize=8)
    dimension(ax,(285,500),(285,620),'120 m',fontsize=8)
    ax.text(-chord-55,575,'SW rim\n+560',fontsize=8,ha='right')
    ax.text(chord+70,626,'NE rim\n+620',fontsize=8)
    ax.text(0,472,'Floor +500',fontsize=8,ha='center')
    dimension(ax,(-1000,0),(1000,0),'2,000 m cone base',offset=-25,fontsize=8)
    fig.text(.06,.151,'A–A crosses both extreme rim landmarks. Its diagonal opening is 424.3 m; the top-view axes remain 480 × 360 m.',fontsize=9)

    ax=fig.add_axes([.54,.205,.40,.20],facecolor=PAPER)
    bs,bxy,bz=sample_route(SECTION_B,.5)
    ax.fill_between(bs,0,bz,color='#a57958',hatch='///',edgecolor='#68584b',lw=.2)
    ax.plot(bs,bz,color=INK,lw=1.2);ax.axhline(0,color=BLUE,lw=.8)
    ax.set(xlim=(-40,bs[-1]+70),ylim=(-50,620),aspect='equal',xlabel='B–B horizontal chainage along the bent plan route (m)',ylabel='Elevation (m)')
    ax.set_yticks([0,35,100,200,400,600]);ax.tick_params(labelsize=8);ax.grid(axis='y',color='#c7bca5',ls='--',lw=.5)
    ax.set_title('B–B  /  BENT COAST–TERRACE–LOWER-FLANK SECTION',loc='left',fontsize=11,weight='bold',pad=16)
    f0=route_distance(SECTION_B,np.array([-1200.,-700.]));f1=route_distance(SECTION_B,np.array([-450.,-700.]))
    r0=route_distance(SECTION_B,np.array([-710.,-700.]));r1=route_distance(SECTION_B,np.array([-490.,-700.]))
    ax.add_patch(Rectangle((f0,35),f1-f0,20,fill=False,ec=ACCENT,ls='--',lw=1.3))
    ax.add_patch(Rectangle((r0,35),r1-r0,20,fill=False,ec=BLUE,ls='--',lw=1.3))
    dimension(ax,(f0,130),(f1,130),'750 m fortress reservation',fontsize=8)
    ax.annotate('',(r1,210),(r0,210),arrowprops=dict(arrowstyle='<->',color=BLUE,lw=.9))
    ax.annotate('Ø220 m reservoir INSIDE',((r0+r1)/2,210),
                ((r0+r1)/2-700,275),fontsize=8,color=BLUE,
                arrowprops=dict(arrowstyle='-',color=BLUE,lw=.7))
    ax.annotate('Terrace / deck +35',(f0-80,35),(200,320),fontsize=8,
                arrowprops=dict(arrowstyle='-',color=INK,lw=.7))
    ax.annotate(f'Lower-flank interface\n+{height(*EXTRACTION):.1f} m',(bs[-1],bz[-1]),
                (bs[-1]-700,430),fontsize=8,arrowprops=dict(arrowstyle='-',color=INK,lw=.7))
    for bend in np.cumsum(np.linalg.norm(np.diff(SECTION_B,axis=0),axis=1))[:-1]:
        ax.axvline(bend,color='#b5a88f',lw=.5,ls=':')
    fig.text(.54,.151,'B–B follows the blue bent line on the plan. The reservoir occupies the terrace reservation; it is not added beyond its width.',fontsize=9)

    fig.text(.06,.103,'DATUM',color=ACCENT,weight='bold',fontsize=10)
    fig.text(.06,.078,'Sea 0 m • military terrace / both landing decks +35 m • crater floor +500 m • low rim +560 m • high rim +620 m',fontsize=10)
    fig.text(.06,.055,'E–W island width 3,600 m • N–S width 2,800 m • crater plan axes 480 × 360 m • no completed structures, bridges or effects',fontsize=10)
    save(fig,'main_island_elevations_sections_R2')
    return values,(s,xy,az),(bs,bxy,bz)


def validate(x,y,z,contours,elevations,section_a,section_b):
    checks={}
    checks['coastline_bounds_m']=(np.ptp(COAST,axis=0)).tolist()
    assert np.allclose(checks['coastline_bounds_m'],[3600,2800],atol=1e-8)
    t=np.linspace(0,2*np.pi,4001)
    rimxy=np.column_stack((CX+A*np.cos(t),CY+B*np.sin(t)))
    checks['crater_plan_axes_m']=np.ptp(rimxy,axis=0).tolist()
    assert np.allclose(checks['crater_plan_axes_m'],[480,360])
    high=np.array([CX+A/np.sqrt(2),CY+B/np.sqrt(2)])
    low=np.array([CX-A/np.sqrt(2),CY-B/np.sqrt(2)])
    checks['rim_floor_heights_m']=[float(height(*p)) for p in (high,low,(CX,CY))]
    assert np.allclose(checks['rim_floor_heights_m'],[620,560,500])
    a0,axy,az=section_a
    checks['section_a_endpoint_diameter_m']=float(np.linalg.norm(SECTION_A[1]-SECTION_A[0]))
    assert np.isclose(checks['section_a_endpoint_diameter_m'],2000)
    d=SECTION_A[1]-SECTION_A[0]
    assert all(abs(d[0]*(p-SECTION_A[0])[1]-d[1]*(p-SECTION_A[0])[0])<1e-7 for p in (high,low))
    chord=np.linalg.norm(high-low)
    checks['section_a_opening_chord_m']=float(chord)
    assert np.isclose(chord,math.sqrt(480**2/2+360**2/2))
    assert np.allclose(height(axy[:,0],axy[:,1]),az)
    base_angle=np.linspace(0,2*np.pi,2001)
    assert np.all(inside(CX+RADIUS*np.cos(base_angle),CY+RADIUS*np.sin(base_angle)))
    checks['complete_cone_base_supported_by_island']=True
    # Independent rect/circle containment and true section chainages.
    fx,fy,fw,fh=FORT
    assert fx<=RESERVOIR[0]-110<RESERVOIR[0]+110<=fx+fw
    assert fy<=RESERVOIR[1]-110<RESERVOIR[1]+110<=fy+fh
    xx,yy=np.meshgrid(np.linspace(fx,fx+fw,61),np.linspace(fy,fy+fh,61))
    assert np.allclose(height(xx,yy),35,atol=1e-6)
    f0=route_distance(SECTION_B,np.array([-1200.,-700.]));f1=route_distance(SECTION_B,np.array([-450.,-700.]))
    r0=route_distance(SECTION_B,np.array([-710.,-700.]));r1=route_distance(SECTION_B,np.array([-490.,-700.]))
    checks['section_b_reservations_m']={'fortress':float(f1-f0),'reservoir':float(r1-r0),'reservoir_inside':bool(f0<r0<r1<f1)}
    assert np.isclose(f1-f0,750) and np.isclose(r1-r0,220) and f0<r0<r1<f1
    checks['landings']=[]
    for pad in (MEROVAR,DAMAR):
        p=pad['corners'];sides=np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1)
        assert np.allclose(sides,[60,50,60,50])
        assert np.all(inside(p[:,0],p[:,1]))
        assert np.allclose(height(p[:,0],p[:,1]),35)
        checks['landings'].append({'name':pad['name'],'sides_m':sides.tolist(),'all_corners_supported_at_35m':True})
    # Marching-square contour vertices are evaluated against the analytic height,
    # not just the raster that generated them.
    maximum_residual=0.;n=0
    for level,segments in zip(contours.levels,contours.allsegs):
        for segment in segments:
            if len(segment)<2:continue
            points=segment[::max(1,len(segment)//200)]
            residual=np.abs(height(points[:,0],points[:,1])-level)
            maximum_residual=max(maximum_residual,float(residual.max()));n+=len(points)
    checks['contours']={'sampled_vertices':n,'maximum_analytic_height_error_m':maximum_residual,'tolerance_m':1.5}
    assert maximum_residual<1.5,checks['contours']
    checks['grid_sample_spacing_m']=DX
    checks['grid_highest_rim_m']=float(z.max())
    assert abs(z.max()-620)<1
    assert np.allclose(elevations[0][1][::-1],elevations[1][1])
    assert np.allclose(elevations[2][1][::-1],elevations[3][1])
    checks['opposite_elevations_share_exact_envelopes']=True
    checks['drawing_metric_transforms']=DRAW_METRICS
    assert len(DRAW_METRICS)==8
    elevation_scales=[r['pixels_per_metre_x'] for r in DRAW_METRICS if r['sheet'].endswith('R2')][:4]
    assert np.allclose(elevation_scales,elevation_scales[0],atol=1e-9)
    checks['all_drawing_axes_have_equal_metric_aspect']=True
    assert np.isclose(np.degrees(np.arctan2(APPROACH_VECTOR[1],APPROACH_VECTOR[0])),-22.5)
    checks['approach_arrow_degrees_clockwise_from_east']=22.5
    checks['crater_floor_hidden_in_horizontal_elevations']=True
    checks['scope']='Metric reference drafts only; no Blender asset, gameplay integration or 96/100 asset review claimed.'
    checks['source']=Path(__file__).name
    checks['source_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    checks['corrections_from_painted_drafts']=[
        'Replaced inconsistent image proportions with one metric coordinate system.',
        'Derived every contour from the same elevation surface used by the sections.',
        'A-A now crosses the high and low rim landmarks; its diagonal crater opening is 424.264 m, not either 480/360 m plan axis.',
        'B-B is explicitly a bent section and is sampled along exactly its drawn plan route.',
        'The reservoir remains inside the 750 x 650 m fortress reservation in both plan and section.',
        'Opposite elevations use consistent viewing directions and one shared visible envelope.',
        'Crater-floor depth appears in section rather than as an impossible visible valley in horizontal elevations.',
        'Both landing footprints are 50 x 60 m with all corners on level +35 m ground.',
        'The full 2 km cone footprint and construction terrace fit within the dimensioned coastline.'
    ]
    (OUT/'validation.json').write_text(json.dumps(checks,indent=2)+'\n')
    return checks


def main():
    x=np.arange(-1804,1804+DX,DX);y=np.arange(-1404,1404+DX,DX)
    xx,yy=np.meshgrid(x,y);z=height(xx,yy)
    contours=make_plan(x,y,z)
    elev,sa,sb=make_sections(x,y,z)
    report=validate(x,y,z,contours,elev,sa,sb)
    data={'units':'metres','sea_datum':0,'island_bounds':[-1800,-1400,1800,1400],
          'volcano_center':[CX,CY],'cone_radius':RADIUS,'crater_semiaxes':[A,B],
          'fortress_xywh':list(FORT),'reservoir_center':RESERVOIR.tolist(),'reservoir_radius':110,
          'extraction_interface':EXTRACTION.tolist(),'section_A':SECTION_A.tolist(),
          'section_B':SECTION_B.tolist(),'coastline':COAST.tolist()}
    (OUT/'geometry.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
