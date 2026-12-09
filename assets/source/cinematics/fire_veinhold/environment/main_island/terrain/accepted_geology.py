"""Reuse the accepted bay's chipped, jointed volumetric basalt construction.

Only its rock function is extracted; its scene/exporter is never executed.
The subpixel .025m bevel is omitted here; real fracture planes and silhouettes
are retained at island scale. No accepted source asset is changed.
"""
from pathlib import Path
import ast,math,random
import numpy as np
import bpy,bmesh
from mathutils import Vector
from reference_surface import COAST,height,contains,protected

def add_detail(mesh,mats):
    rng=random.Random(512)
    def silhouette(ob,thickness=.18):
        from geology_finish import fracture_edges,add_outline
        main=ob.name.startswith('accepted_coast_') and ob.name[len('accepted_coast_'):].isdigit()
        if main or ob.name.startswith(('macro_crater_bluff_column_','macro_knoll_bedrock_cell_')):fracture_edges(ob,.7 if ob.name.startswith('macro_knoll_bedrock_cell_') else .18)
        return add_outline(ob,thickness)
    def wrapper(name,vertices,faces,material):return mesh('accepted_'+name,vertices,faces,[material])
    def solid(name,vertices,faces):
        # Orient newly authored closed profiles outward before deriving normals.
        volume=sum(float(np.dot(vertices[f[0]],np.cross(vertices[f[i]],vertices[f[i+1]])))/6 for f in faces for i in range(1,len(f)-1))
        if volume<0:faces=[tuple(reversed(f)) for f in faces]
        return mesh(name,vertices,faces,[mats['crater_ledge_basalt'] if name.startswith('macro_crater_bluff_bench_') else mats['crater_wall_basalt'] if name.startswith('macro_crater_') else mats['knoll_bedrock'] if name.startswith('macro_knoll_bedrock_cell_') else mats['dry_basalt']])
    recipe=Path(__file__).resolve().parent.parent/'material_study/build_scene.py';tree=ast.parse(recipe.read_text());function=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='rock')
    def bevel_assignment(node):
        if not isinstance(node,ast.Assign):return False
        return any(isinstance(t,ast.Name) and t.id=='bevel' or isinstance(t,ast.Attribute) and isinstance(t.value,ast.Name) and t.value.id=='bevel' for t in node.targets)
    function.body=[node for node in function.body if not bevel_assignment(node)]
    ns={'bpy':bpy,'math':math,'rng':rng,'Vector':Vector,'mesh':wrapper,'silhouette':silhouette};exec(compile(ast.Module(body=[function],type_ignores=[]),str(recipe),'exec'),ns);rock=ns['rock']
    # Grounded, receding courses at the coast. Their cap/shelf attributes and
    # irregular crown breaks are the same recipe that passed the material bay.
    def coast_clip(ob,mid,inward,limit,minimum_depth=.25):
        for candidate in [ob,bpy.data.objects.get(ob.name+'_outline')]:
            if not candidate:continue
            for v in candidate.data.vertices:
                depth=np.dot(np.array(v.co[:2])-mid,inward)
                if depth<minimum_depth:v.co.x+=inward[0]*(minimum_depth-depth);v.co.y+=inward[1]*(minimum_depth-depth)
                # Keep dressing within the existing1m trace tolerance; no
                # outward terrain shelf or change to the sea-datum coastline.
                point=np.array(v.co[:2])
                if not contains([point])[0]:
                    edge=np.roll(COAST,-1,axis=0)-COAST;f=np.clip(((point-COAST)*edge).sum(axis=1)/(edge*edge).sum(axis=1),0,1);nearest=COAST+edge*f[:,None];distance=((nearest-point)**2).sum(axis=1);j=int(np.argmin(distance));d=math.sqrt(distance[j])
                    if d>.75:
                        point=nearest[j]+(point-nearest[j])*(.75/d);v.co.x,v.co.y=point

                v.co.z=min(limit,max(.02,v.co.z))
            candidate.data.update()
    for i in range(0,len(COAST)-5,4):
        mid=(COAST[i]+COAST[i+4])/2;inward=np.array([350,280])-mid;inward/=np.linalg.norm(inward);radius=np.linalg.norm(COAST[i+4]-COAST[i])*.52
        top=35.3+rng.uniform(0,4.2)
        if protected(*mid,margin=radius*3+25):top=34.9
        center=mid+inward*(radius*.90+.4)
        # Long unequal shafts retain the accepted recipe's internal fractures,
        # rather than multiplying it into many short uniform courses.
        ob=rock(f'coast_{i}',(*center,1.55),radius*rng.uniform(1.10,1.40),top-1.55,mats['dry_basalt'])
        local=(i%48)//4;recess=(local<3 if (i//48)%2 else 4<=local<8)
        # Recess lower shaft faces; the upper crown retains a vertical face.
        # This exposes forward toe benches without a broad shadowed canopy.
        strength=(15+8*math.sin(i*.53)**2) if recess else (7+5*math.sin(i*.37)**2)
        for candidate in [ob,bpy.data.objects.get(ob.name+'_outline')]:
            if candidate:
                for vertex in candidate.data.vertices:
                    weight=math.sin(math.pi*max(0,min(1,vertex.co.z/(top*.70))))**.85;vertex.co.x+=inward[0]*strength*weight;vertex.co.y+=inward[1]*strength*weight
                candidate.data.update()
        coast_clip(ob,mid,inward,top)
        wet_center=mid+inward*(radius*1.02+.65)
        wet=rock(f'coast_wet_{i}',(*wet_center,0),radius*1.02,1.65,mats['wet_basalt']);coast_clip(wet,mid,inward,1.65)
        if rng.random()<.68:
            lower_radius=radius*rng.uniform(1.05,1.45);lower_center=mid+inward*(lower_radius*.85+.2);h=[9,15,20,12][(i//12)%4]+2*math.sin(i*.17)+rng.uniform(-1,1)
            ob=rock(f'coast_lower_bluff_{i}',(*lower_center,1.5),lower_radius,h,mats['dry_basalt']);coast_clip(ob,mid,inward,h+1.5,minimum_depth=-.65)
        if rng.random()<.44:
            tangent=(COAST[i+4]-COAST[i])/np.linalg.norm(COAST[i+4]-COAST[i]);center=mid-inward*rng.uniform(1.2,3.5);length=rng.uniform(2,6);width=rng.uniform(.6,1.5)
            v=[tuple(center+tangent*a+inward*b)+(.055,) for a,b in [(-length,0),(length*.65,0),(length*.4,width),(-length*.75,width*.7)]];mesh('broken_contact_surf_'+str(i),v,[(0,1,2,3)],[mats['foam']])
    # Filled irregular wall profiles retain the measured lower ledge and add
    # selected ended upper shelves. Every face is backed continuously to floor.
    angle=-math.pi;index=0
    while angle<math.pi:
        width=rng.uniform(.065,.105);a=angle+width*.5;rim=590+30*math.cos(math.atan2(math.sin(a)/180,math.cos(a)/240)-math.pi/4);d=rim-500
        qlower=.60+.012*math.sin(a*5)+rng.uniform(-.006,.006);qupper=.735+.01*math.sin(a*7)
        lower_enabled=math.sin(a*3)+.65*math.sin(a*7)>.2 and math.sin(a*11)<.72
        midfront=.78+.014*math.sin(a*4+1);midback=.855
        upper_enabled=math.sin(a*5+.4)>.35 and math.sin(a*13+.8)<.8
        qs=[.565,qlower,qupper,midfront,midback,.91,.995,.995,.565]
        fs0=[0,.25 if lower_enabled else .20,.265 if lower_enabled else .34,.54 if upper_enabled else .46,.55 if upper_enabled else .64,.77,.985,-.005,-.005]
        lower_shift=.055*math.sin(a*7+.3);upper_shift=.045*math.sin(a*9)
        fs0[1]+=lower_shift;fs0[2]+=lower_shift;fs0[3]+=upper_shift;fs0[4]+=upper_shift
        points=[(qs[0],fs0[0])];cap_segments=[]
        for j in range(len(qs)-1):
            cap=(j==1 and lower_enabled) or (j==3 and upper_enabled)
            if j in [0,2,4,5] and not cap:
                points.append(((qs[j]+qs[j+1])*.5+rng.uniform(-.010,.010),(fs0[j]+fs0[j+1])*.5+rng.uniform(-.015,.015)));cap_segments.append(False)
            points.append((qs[j+1],fs0[j+1]));cap_segments.append(cap)
        cap_segments.append(False);qs=[p[0] for p in points];fs0=[p[1] for p in points]
        vs=[];segments=3
        for row,offset in enumerate([-width*.5,0,width*.5]):
            theta=a+offset
            for j,(q,f) in enumerate(zip(qs,fs0)):
                shift=0 if j in [0,len(qs)-3,len(qs)-2,len(qs)-1] else rng.uniform(-.008,.008)
                z=500+d*f+(rng.uniform(-1,1) if 0<j<len(qs)-3 else 0)
                vs.append((350+240*(q+shift)*math.cos(theta),280+180*(q+shift)*math.sin(theta),z))
        n=len(qs);faces=[tuple(range(n-1,-1,-1)),tuple(range((segments-1)*n,segments*n))]+[(row*n+j,row*n+(j+1)%n,(row+1)*n+(j+1)%n,(row+1)*n+j) for row in range(segments-1) for j in range(n)]
        ob=solid('macro_crater_bluff_column_'+str(index),vs,faces)
        ob.data.materials.append(mats['crater_ledge_basalt'])
        exposure=ob.data.attributes.get('exposed_plane')
        for face in ob.data.polygons:
            j=(face.index-2)%n if face.index>=2 else -1
            cap=cap_segments[j] if j>=0 else False
            face.material_index=1 if cap else 0
            if exposure:exposure.data[face.index].value=1 if cap else 0
        silhouette(ob,.14)
        angle+=width;index+=1

    def angular_mass(name,center,radius,h):
        bm=bmesh.new();cx,cy,cz=center
        for row,number in [(0,7),(1,11),(2,7)]:
            for j in range(number):
                a=j*2*math.pi/number+rng.uniform(-.16,.16);r=radius*rng.uniform(*[(.65,.95),(.75,1.15),(.30,.75)][row]);z=cz+rng.uniform(*[(-1.4,-.4),(.22*h,.62*h),(.78*h,1.08*h)][row]);bm.verts.new((cx+r*math.cos(a),cy+r*math.sin(a),z))
        bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
        for vertex in list(bm.verts):
            if not vertex.link_faces:bm.verts.remove(vertex)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.verts.ensure_lookup_table();bm.verts.index_update();vertices=[tuple(v.co) for v in bm.verts];faces=[tuple(v.index for v in f.verts) for f in bm.faces];bm.free()
        ob=solid(name,vertices,faces);silhouette(ob,.14);return ob

    # Authored regional pockets give foreland rockfall a readable middle scale.
    # These are real fractured masses, not enlarged marks in a ground texture.
    pockets=[(-1500,-150),(-1450,-650),(-900,-1190),(-300,-1240),(250,-1190),(850,-1140),(1300,-600),(1430,-100),(1390,480),(1000,850),(500,1080),(-200,1040),(-820,750),(-1150,350),(-600,800),(-100,-900),(600,-800),(1200,-600),(-1100,0),(-100,1300),(1400,280)]
    def safe_site(x,y,radius):
        margin=radius*1.75+3
        if protected(x,y,margin=margin):return False
        if np.linalg.norm(COAST-np.array([x,y]),axis=1).min()<margin:return False
        return bool(contains([[x,y]])[0])
    for group in range(96):
        gx,gy=pockets[group%len(pockets)];gx+=rng.uniform(-100,100);gy+=rng.uniform(-85,85)
        for part in range(rng.randint(2,4)):
            x=gx+rng.uniform(-22,22);y=gy+rng.uniform(-18,18);radius=rng.uniform(10,22);z=float(height(x,y))
            if math.hypot(x-350,y-280)<1060 or z>48 or not safe_site(x,y,radius) or math.hypot(x+1350,y+788)<radius+50:continue
            angular_mass(f'foreland_group_{group}_{part}',(x,y,z-.8),radius,rng.uniform(7,18))
    # Local loose angular fragments integrate the exposed bedding into its foot.
    for i in range(18):
        a=i*2*math.pi/18+rng.uniform(-.12,.12);q=rng.uniform(.85,1.30);x=1330+170*q*math.cos(a);y=-920+220*q*math.sin(a);radius=rng.uniform(4,9)
        if not safe_site(x,y,radius):continue
        ob=angular_mass('knoll_foot_fragment_'+str(i),(x,y,float(height(x,y))-.8),radius,rng.uniform(3,7))
        for candidate in [ob,bpy.data.objects.get(ob.name+'_outline')]:
            if candidate:
                for vertex in candidate.data.vertices:vertex.co.z=min(112.5,vertex.co.z)
                candidate.data.update()
    from knoll_relief import add_knoll_relief
    add_knoll_relief(solid,silhouette)
