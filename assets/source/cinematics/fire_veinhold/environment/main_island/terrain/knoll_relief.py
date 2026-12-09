"""Discontinuous jointed bedding exposures, solid below the backing."""
import math,random
import bpy
import numpy as np
from reference_surface import COAST,height,contains

def add_knoll_relief(solid,finish=None):
    rng=random.Random(9137);index=0
    for tier,base_level in enumerate([45.,59.,74.,89.,101.]):
        angle=-math.pi+rng.uniform(0,.4)
        while angle<math.pi:
            width=rng.uniform(.24,.55);start=angle;angle+=width+rng.uniform(.12,.32)
            local_base=base_level+rng.uniform(-6,6);top_level=min(112.1,local_base+rng.uniform(7,12))
            outer=math.sqrt(-math.log((max(39,local_base)-35)/78))+.018
            inner=math.sqrt(-math.log((top_level-35)/78))-.025
            # A buried, uneven foot joins the jointed heads. Its ends disappear
            # into ash rather than terminating as freestanding rectangular blocks.
            n=9;front=[];back=[]
            for k in range(n):
                a=start+width*k/(n-1);taper=math.sin(math.pi*k/(n-1))**.7
                for row,q in [(front,outer+.045+rng.uniform(-.018,.018)),(back,inner+.012)]:
                    x=1330+170*q*math.cos(a);y=-920+220*q*math.sin(a);ground=float(height(x,y))
                    rise=rng.uniform(2.5,6)*taper-.2 if row is front else .15*taper-.2
                    row.append((x,y,min(112.2,ground+rise)))
            if all(contains([[x,y]])[0] and np.linalg.norm(COAST-[x,y],axis=1).min()>10 for x,y,z in front+back):
                vertices=front+back+[(x,y,31.5) for x,y,z in front+back]
                faces=[]
                for k in range(n-1):
                    faces.extend([(k,k+1,n+k+1,n+k),(2*n+k+1,2*n+k,3*n+k,3*n+k+1),(2*n+k,2*n+k+1,k+1,k),(n+k,n+k+1,3*n+k+1,3*n+k)])
                faces.extend([(0,n,3*n,2*n),(n-1,3*n-1,4*n-1,2*n-1)])
                foot=solid('macro_knoll_bedrock_cell_'+str(index),vertices,faces)
                foot['construction']='Joined uneven bedrock foot, tapered below ash at both ends; solid to31.5m.'
                if finish:finish(foot,.25)
                index+=1
            divisions=rng.randint(3,6)
            widths=np.asarray([rng.uniform(1,2.7) for j in range(divisions)]);bounds=np.r_[0,np.cumsum(widths)/widths.sum()]
            for j in range(divisions):
                a0=start+width*bounds[j];a1=start+width*bounds[j+1]-.006;da=(a1-a0)*.20
                front=outer+rng.uniform(-.07,.07);back=inner+rng.uniform(-.045,.045);level=min(112.1,top_level+rng.uniform(-2.5,2.5))
                polar=[(front,a0+da),(front,a1-da),(front-.035,a1),(back+.025,a1),(back,a1-da),(back,a0+da),(back+.025,a0),(front-.035,a0)]
                points=[np.array([1330+170*q*math.cos(a),-920+220*q*math.sin(a)]) for q,a in polar]
                if not all(contains([p])[0] and np.linalg.norm(COAST-p,axis=1).min()>10 for p in points):continue
                center=np.mean(points,axis=0);vertices=[];tops=[min(112.3,level+rng.uniform(-1.5,1.5)) for p in points]
                if j in [0,divisions-1]:
                    tops=[min(z,float(height(*p))+rng.uniform(2,5)) for p,z in zip(points,tops)]
                lean=np.array([rng.uniform(-1.5,1.5),rng.uniform(-1.5,1.5)])
                for layer in range(3):
                    for k,p in enumerate(points):
                        p=center+(p-center)*([1.03,1.,.89][layer])+rng.uniform(-.25,.25)+lean*layer*.5
                        z=31.5 if layer==0 else tops[k]-rng.uniform(2,5) if layer==1 else tops[k]
                        vertices.append((float(p[0]),float(p[1]),z))
                vertices.append((float(center[0]+lean[0]),float(center[1]+lean[1]),min(112.3,float(np.mean(tops))+.15)))
                faces=[tuple(range(7,-1,-1))]+[(layer*8+k,layer*8+(k+1)%8,(layer+1)*8+(k+1)%8,(layer+1)*8+k) for layer in range(2) for k in range(8)]+[(16+k,16+(k+1)%8,24) for k in range(8)]
                ob=solid('macro_knoll_bedrock_cell_'+str(index),vertices,faces)
                ob.data.materials.append(bpy.data.materials['crater_ledge_basalt'])
                for face in ob.data.polygons:face.material_index=1 if face.normal.z>.8 else 0
                ob['construction']='Short chipped jointed bedding exposure; filled below31.5m. Pinned crest/core untouched.'
                if finish:finish(ob,.35)
                index+=1
