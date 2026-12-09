"""Grouped, genuinely volumetric exposures between grains and whole landforms."""
import math,random
import bpy,numpy as np
from mathutils import Vector
from reference_surface import COAST,height,contains,protected
from geology_finish import fracture_edges,add_outline

def add_midscale_detail(mesh,mats):
    rng=random.Random(61429);leaf=bpy.data.objects['scrub_leaf_prototype']
    def safe(x,y,r):
        return bool(contains([[x,y]])[0]) and np.linalg.norm(COAST-[x,y],axis=1).min()>r+9 and not protected(x,y,margin=r+8) and math.hypot(x+1350,y+788)>r+55
    def mass(name,x,y,along,across,rise,angle,cap=619.):
        radius=math.hypot(along,across)
        if not safe(x,y,radius):return None
        n=8;base=float(height(x,y));gx=float(height(x+1,y)-height(x-1,y))*.5;gy=float(height(x,y+1)-height(x,y-1))*.5;foot=[]
        for j in range(n):
            a=j*2*math.pi/n+rng.uniform(-.09,.09);dx=along*math.cos(a)*rng.uniform(.78,1.1);dy=across*math.sin(a)*rng.uniform(.78,1.1);foot.append((dx*math.cos(angle)-dy*math.sin(angle),dx*math.sin(angle)+dy*math.cos(angle)))
        vertices=[]
        for layer,scale in enumerate([1.,.94,.73]):
            for dx,dy in foot:
                xx=x+dx*scale;yy=y+dy*scale;ground=float(height(xx,yy));plane=base+gx*(xx-x)+gy*(yy-y)
                z=ground-3 if layer==0 else max(ground-2.5,plane+rise*[0,.42,1.][layer]+rng.uniform(-1.5,1.5))
                vertices.append((xx,yy,min(cap,z)))
        vertices.append((x,y,min(cap,base+rise*.87)));top=len(vertices)-1
        faces=[tuple(range(n-1,-1,-1))]+[(2*n+j,2*n+(j+1)%n,top) for j in range(n)]+[(layer*n+j,layer*n+(j+1)%n,(layer+1)*n+(j+1)%n,(layer+1)*n+j) for layer in range(2) for j in range(n)]
        ob=mesh(name,vertices,faces,[mats['dry_basalt']]);fracture_edges(ob,.16);add_outline(ob,.12);return ob
    # Irregular partly buried radial outcrops give the cone actual side-light
    # breaks; gaps retain ash, and the original measured erosional troughs stay.
    belts=[g+bank*.07 for g in [-2.4,-.6,2.1] for bank in [-1,1]]+[-1.5,.2,1.1,2.85]
    for belt,angle in enumerate(belts):
        for part,radius in enumerate([410,480,550,620,690,760,830,910]):
            if rng.random()<.18:continue
            radius+=rng.uniform(-24,24);a=angle+rng.uniform(-.025,.025);x=350+radius*math.cos(a);y=280+radius*math.sin(a)
            mass(f'midscale_flank_exposure_{belt}_{part}',x,y,rng.uniform(44,92),rng.uniform(10,22),rng.uniform(3,9),a)
        if belt<6:
            # Follow the actual bank instead of bridging it with a tangent plane.
            # Low joined feet connect selected heads; tapered ends retain ash gaps.
            for part,radius in enumerate([515,655,795]):
                x=350+radius*math.cos(angle);y=280+radius*math.sin(angle)
                if not safe(x,y,77):continue
                points=[]
                for j in range(10):
                    a=j*2*math.pi/10;along=65*math.cos(a);across=(10+rng.uniform(-2,2))*math.sin(a)
                    xx=x+along*math.cos(angle)-across*math.sin(angle);yy=y+along*math.sin(angle)+across*math.cos(angle)
                    ground=float(height(xx,yy));rise=.15+rng.uniform(3.5,7)*(1-abs(math.cos(a)))**.6
                    points.append((xx,yy,ground,min(619.,ground+rise)))
                vertices=[(xx,yy,z-8) for xx,yy,z,top in points]+[(xx,yy,top) for xx,yy,z,top in points]+[(x,y,min(619.,float(height(x,y))+5.5))]
                faces=[tuple(range(9,-1,-1))]+[(j,(j+1)%10,10+(j+1)%10,10+j) for j in range(10)]+[(10+j,10+(j+1)%10,20) for j in range(10)]
                ob=mesh(f'midscale_bank_foot_{belt}_{part}',vertices,faces,[mats['dry_basalt']]);fracture_edges(ob,.18);add_outline(ob,.12)
    # Field colonies combine several low exposed rock masses, loose stones and
    # wind-shaped scrub, with unoccupied ground between their larger groups.
    count=0
    for attempt in range(430):
        gx=rng.uniform(-1700,1700);gy=rng.uniform(-1300,1300)
        if math.hypot(gx-350,gy-280)<1080 or math.hypot((gx-1330)/170,(gy+920)/220)<1.6 or not safe(gx,gy,80):continue
        count+=1
        for part in range(rng.randint(3,6)):
            a=rng.uniform(0,2*math.pi);r=rng.uniform(8,58);x=gx+r*math.cos(a);y=gy+r*math.sin(a)
            mass(f'midscale_foreland_{attempt}_{part}',x,y,rng.uniform(9,23),rng.uniform(6,15),rng.uniform(3,9),a)
        for colony in range(rng.randint(2,4)):
            a=rng.uniform(0,2*math.pi);r=rng.uniform(25,72);cx=gx+r*math.cos(a);cy=gy+r*math.sin(a)
            for j in range(5):
                x=cx+rng.uniform(-9,9);y=cy+rng.uniform(-8,8)
                if not safe(x,y,11):continue
                ob=bpy.data.objects.new(f'midscale_scrub_{attempt}_{colony}_{j}',leaf.data);bpy.data.collections['SCRUB'].objects.link(ob);ob.location=(x,y,float(height(x,y)));sc=rng.uniform(4.8,7.5);ob.scale=(sc,sc,rng.uniform(1.9,2.6));ob.rotation_euler[2]=rng.uniform(0,2*math.pi)
    # Broaden existing colonies without increasing their leaf count. Unsafe
    # candidates retain their original tested placement and scale.
    groups={}
    for ob in bpy.data.collections['SCRUB'].objects:
        if ob.name.startswith('scrub_cluster_'):groups.setdefault(ob.name.split('_')[2],[]).append(ob)
    for objects in groups.values():
        center=np.mean([tuple(o.location)[:2] for o in objects],axis=0)
        for ob in objects:
            xy=center+(np.array(ob.location[:2])-center)*1.8
            if safe(*xy,11):ob.location=(*xy,float(height(*xy)));ob.scale.x*=1.18;ob.scale.y*=1.18;ob.scale.z*=1.12
    bpy.context.scene['midscale_field_groups']=count

    # Low three-dimensional crowns retain their grouped footprint.
    for ob in bpy.data.collections['SCRUB'].objects:
        if ob.type=='MESH' and ob.name!='scrub_leaf_prototype':
            ob.scale.z=max(ob.scale.z,(ob.scale.x+ob.scale.y)*.26)
