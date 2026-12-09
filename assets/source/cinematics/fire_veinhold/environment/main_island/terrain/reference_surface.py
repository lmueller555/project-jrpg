"""Use the pinned analytic height function without running its figure exporter.

Only the immutable height-function AST is evaluated. NumPy is sufficient inside
Blender; Matplotlib/SciPy are not game or Blender dependencies. Boundary vertices
are the approved land edge, so landward heights are evaluated at that boundary.
"""
from pathlib import Path
import ast,json
import numpy as np
HERE=Path(__file__).resolve().parent
REFERENCE=HERE.parent/'reference'
GEOMETRY=json.loads((REFERENCE/'geometry.json').read_text())
COAST=np.asarray(GEOMETRY['coastline'][:-1],dtype=float)
CX,CY=GEOMETRY['volcano_center'];A,B=GEOMETRY['crater_semiaxes'];RADIUS=GEOMETRY['cone_radius']
tree=ast.parse((REFERENCE/'build_sheets.py').read_text())
function=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='height')
namespace={'np':np,'CX':CX,'CY':CY,'A':A,'B':B,'RADIUS':RADIUS,'inside':lambda x,y:np.ones(np.broadcast(x,y).shape,dtype=bool)}
exec(compile(ast.Module(body=[function],type_ignores=[]),str(REFERENCE/'build_sheets.py'),'exec'),namespace)
height=namespace['height']

def contains(points):
    points=np.atleast_2d(points);out=[];p=COAST;q=np.roll(COAST,-1,axis=0)
    for offset in range(0,len(points),64):
        x,y=points[offset:offset+64].T;x=x[None,:];y=y[None,:]
        crosses=((p[:,1,None]>y)!=(q[:,1,None]>y)) & (x<(q[:,0,None]-p[:,0,None])*(y-p[:,1,None])/(q[:,1,None]-p[:,1,None]+1e-30)+p[:,0,None])
        out.extend(np.logical_xor.reduce(crosses,axis=0))
    return np.asarray(out,dtype=bool)

def protected(x,y,margin=8.):
    if -1200-margin<=x<=-450+margin and -1050-margin<=y<=-400+margin:return True
    controls=json.loads((REFERENCE/'shoreline_foreland/construction_controls.json').read_text())
    for pad in controls['landings'].values():
        p=np.asarray(pad['corners_world_xy']);a=p[1]-p[0];b=p[3]-p[0];d=np.array([x,y])-p[0]
        if -margin/np.linalg.norm(a)<=np.dot(d,a)/np.dot(a,a)<=1+margin/np.linalg.norm(a) and -margin/np.linalg.norm(b)<=np.dot(d,b)/np.dot(b,b)<=1+margin/np.linalg.norm(b):return True
    return False

def terrain_arrays():
    # Include every approved coast vertex plus exact rim/outcrop/axis bearings.
    offset=COAST-np.array([CX,CY]);angles=np.arctan2(offset[:,1],offset[:,0]);radii=np.linalg.norm(offset,axis=1);order=np.argsort(angles)
    angles,radii=angles[order],radii[order]
    high=np.array([240/np.sqrt(2),180/np.sqrt(2)])
    extra=[np.arctan2(high[1],high[0]),np.arctan2(-high[1],-high[0]),np.arctan2(-920-CY,1330-CX)]
    theta=np.unique(np.r_[angles,extra]);edge=np.interp(theta,np.r_[angles[-1]-2*np.pi,angles,angles[0]+2*np.pi],np.r_[radii[-1],radii,radii[0]])
    r0=1/np.sqrt((np.cos(theta)/A)**2+(np.sin(theta)/B)**2)
    cap_radius=r0+(1000-r0)*(.40+.07*np.sin(theta*3)+.035*np.sin(theta*11)+.025*np.sin(theta*31)+.015*np.sin(theta*67))
    head_angle=extra[-1];head_edge=np.interp(head_angle,theta,edge);head_fraction=(np.hypot(1330-CX,-920-CY)-1000)/(head_edge-1000)
    bands=[r0*q for q in [.55,.68,.74,.90,1.]]
    bands += [r0+(1000-r0)*t for t in np.linspace(0,1,101)[1:]]
    bands += [1000+(edge-1000)*t for t in sorted(set(np.r_[np.linspace(0,1,51)[1:],head_fraction]))]
    rings=np.sort(np.asarray(bands+[edge-5,edge-2]),axis=0);x=CX+rings*np.cos(theta);y=CY+rings*np.sin(theta);z=height(x,y)
    weather=(.85*np.sin(theta*61)+.35*np.sin(theta*137))*np.clip((5-(edge-rings))/5,0,1)
    for row,col in np.argwhere(np.abs(weather)>1e-8):
        if protected(x[row,col],y[row,col],margin=24):weather[row,col]=0
    z+=weather
    vertices=np.stack((x,y,z),axis=-1).reshape(-1,3).tolist();vertices.append([CX,CY,500]);center=len(vertices)-1;n=len(theta);faces=[];materials=[]
    for i in range(n):faces.append((center,i,(i+1)%n));materials.append(2)
    for j in range(len(rings)-1):
        for i in range(n):
            k=(i+1)%n;idx=(j*n+i,(j+1)*n+i,(j+1)*n+k,j*n+k)
            avg_r=(rings[j,i]+rings[j+1,i])*.5;ell=avg_r/r0[i]
            # Real inner risers and the original erosional channels expose rock.
            gully=min(abs(np.arctan2(np.sin(theta[i]-a),np.cos(theta[i]-a))) for a in [-2.4,-.6,2.1])
            mat=6 if (.55<ell<.68 or .74<ell<1) else 2 if ell<.55 else 0
            if ell>=1:
                mat=4
                # Exterior rock/ash transition is now continuous vertex shading.
                # Gully exposure blends into its real fractured bank geometry.
                # Knoll pigmentation blends per vertex; no jagged face-index contour.
                # Its broken shelves are genuine separate basalt volumes.
            if edge[i]-avg_r<22:mat=1
            faces.append(idx);materials.append(mat)
    coast_top=(len(rings)-1)*n;previous=coast_top
    for layer,level in enumerate([33.,24.,9.,1.6,0.,-20.]):
        current=len(vertices)
        for i,a in enumerate(theta):
            # Grounded recesses and unequal wall fractures stay landward of the
            # exact top coastline. Vertical sea/wet datums do not undulate.
            inset=0 if level<=0 else (22+4*np.sin(a*73)**2) if level==33 else ((28+4*np.sin(a*31)**2) if level==24 else (16+3*np.sin(a*37)**2) if level==9 else 2.5)
            zz=level+(1.7*np.sin(a*61)+.9*np.sin(a*137) if level in (24.,9.) else 0)
            vertices.append([CX+(edge[i]-inset)*np.cos(a),CY+(edge[i]-inset)*np.sin(a),zz])
        for i in range(n):
            k=(i+1)%n;faces.append((previous+i,current+i,current+k,previous+k));materials.append(3 if level<=1.6 else 1)
        previous=current
    vertices.append([CX,CY,-20]);bottom=len(vertices)-1
    for i in range(n):faces.append((bottom,previous+(i+1)%n,previous+i));materials.append(1)
    return vertices,faces,materials,{'angular_samples':n,'surface_rings':len(rings),'coast_top_start':coast_top,'top_vertex_count':len(rings)*n+1}
