"""Metric architectural geometry. All structures have real depth and openings."""
from pathlib import Path
import json,math,random
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[6]
CONTROL=json.loads((HERE/'reference/construction_controls_R1.json').read_text())
COL=None;PART='';M={};GROUND=None

def mesh(name,verts,faces,material):
    data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.materials.append(M[material]);data.update()
    uv=data.uv_layers.new(name='metric_uv')
    for p in data.polygons:
        n=p.normal;axis=max(range(3),key=lambda j:abs(n[j]));axes=(1,2) if axis==0 else (0,2) if axis==1 else (0,1)
        for i in p.loop_indices:
            v=data.vertices[data.loops[i].vertex_index].co;uv.data[i].uv=(v[axes[0]],v[axes[1]])
    ob=bpy.data.objects.new(name,data);COL.objects.link(ob);ob['component']=PART;return ob

def box(name,center,size,mat='stone',basis=None):
    v=[Vector((i*size[0]/2,j*size[1]/2,k*size[2]/2)) for k in [-1,1] for j in [-1,1] for i in [-1,1]]
    if basis:v=[basis@p for p in v]
    faces=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
    if basis is not None and basis.determinant()<0:faces=[face[::-1] for face in faces]
    return mesh(name,[tuple(p+Vector(center)) for p in v],faces,mat)

def cylinder(name,a,b,r,mat='steel',n=12,r2=None):
    a,b=Vector(a),Vector(b);axis=(b-a).normalized();side=axis.cross(Vector((0,0,1)))
    if side.length<.001:side=Vector((1,0,0))
    side.normalize();other=axis.cross(side);v=[]
    for origin,radius in [(a,r),(b,r if r2 is None else r2)]:
        v.extend(tuple(origin+radius*(math.cos(i*2*math.pi/n)*side+math.sin(i*2*math.pi/n)*other)) for i in range(n))
    f=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh(name,v,f,mat)

def beam(name,a,b,width,mat='copper',depth=None):
    a,b=Vector(a),Vector(b);rot=(b-a).to_track_quat('Z','Y').to_matrix();return box(name,(a+b)/2,(width,width if depth is None else depth,(b-a).length),mat,rot)

def ring(name,c,inner,outer,z0,z1,mat='stone',n=96):
    v=[]
    for z,r in [(z0,inner),(z0,outer),(z1,inner),(z1,outer)]:v.extend((c[0]+r*math.cos(i*2*math.pi/n),c[1]+r*math.sin(i*2*math.pi/n),z) for i in range(n))
    f=[]
    for i in range(n):
        j=(i+1)%n;f.extend([(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),(i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)])
    return mesh(name,v,f,mat)

def tube(name,points,r,mat='steel',n=20,wall=.45):
    pts=[Vector(p) for p in points];v=[];count=len(pts)
    for radius in [r,r-wall]:
        for i,p in enumerate(pts):
            d=(pts[min(i+1,count-1)]-pts[max(i-1,0)]).normalized();u=d.cross(Vector((0,0,1))).normalized();w=d.cross(u)
            v.extend(tuple(p+radius*(math.cos(j*2*math.pi/n)*u+math.sin(j*2*math.pi/n)*w)) for j in range(n))
    f=[]
    for layer in [0,1]:
        off=layer*count*n
        for i in range(count-1):
            for j in range(n):
                q=(j+1)%n;face=(off+i*n+j,off+i*n+q,off+(i+1)*n+q,off+(i+1)*n+j);f.append(face if layer==0 else face[::-1])
    for i in [0,count-1]:
        for j in range(n):f.append((i*n+j,i*n+(j+1)%n,count*n+i*n+(j+1)%n,count*n+i*n+j))
    return mesh(name,v,f,mat)

def point(x,y,z):return (x-1200,y-1050,z+35)
def ground(x,y):
    hit=GROUND.ray_cast(Vector((x,y,1500)),Vector((0,0,-1)),1700)[0]
    if hit is None:raise ValueError(('No ground under support',x,y))
    return float(hit.z)

def rock_socket(name,base,w,d,h,basis):
    outline=[(-.4,-.5),(.35,-.5),(.5,-.32),(.5,.3),(.3,.5),(-.3,.5),(-.5,.27),(-.5,-.3)];v=[];rng=random.Random(name+str(tuple(base)))
    for level,(z,k) in enumerate([(-.8,.94),(h*.5,1),(h,.68)]):
        for x,y in outline:
            jitter=1 if level==0 else rng.uniform(.92,1);zz=z
            if level==1:zz+=rng.uniform(-.10,.10)*h
            elif level==2:zz-=rng.uniform(0,.04 if 'rear' in name else .08)*h
            v.append(tuple(Vector(base)+basis@Vector((x*w*k*jitter,y*d*k*jitter,zz))))
    faces=[tuple(range(7,-1,-1))];center=sum((Vector(q) for q in v[16:24]),Vector((0,0,0)))/8;v.append(tuple(center))
    faces.extend((16+j,16+(j+1)%8,24) for j in range(8))
    for layer in [0,1]:
        for j in range(8):
            a=layer*8+j;b=layer*8+(j+1)%8;c=(layer+1)*8+(j+1)%8;d1=(layer+1)*8+j;faces.extend([(a,b,c),(a,c,d1)])
    if basis.determinant()<0:faces=[face[::-1] for face in faces]
    return mesh(name,v,faces,'anchor_rock')

def coursed_surface(material, colors, width, height, mortar=.08, atlas_mix=.10):
    """World-metric courses with stable groups, retaining the authored atlas.

    Hard course edges and quiet color groups replace fine repeated noise. They
    remain surface shading; structural ribs, openings and trim are real meshes.
    """
    nodes=material.node_tree.nodes;links=material.node_tree.links
    shader=nodes['Principled BSDF'];old=shader.inputs['Base Color'].links[0].from_socket if shader.inputs['Base Color'].is_linked else None
    uv=nodes.new('ShaderNodeTexCoord');brick=nodes.new('ShaderNodeTexBrick');brick.name='metric_pixel_courses';brick.offset=.5;brick.offset_frequency=2
    links.new(uv.outputs['UV'],brick.inputs['Vector'])
    for key,value in [('Scale',1.),('Mortar Size',mortar),('Mortar Smooth',0.),('Bias',0.),('Brick Width',width),('Row Height',height)]:brick.inputs[key].default_value=value
    brick.inputs['Color1'].default_value=(*colors[0],1);brick.inputs['Color2'].default_value=(*colors[1],1);brick.inputs['Mortar'].default_value=(*colors[2],1)
    if old:
        mix=nodes.new('ShaderNodeMixRGB');mix.name='restrained_authored_cluster_marks';mix.inputs[0].default_value=atlas_mix;links.new(brick.outputs['Color'],mix.inputs[1]);links.new(old,mix.inputs[2]);links.new(mix.outputs[0],shader.inputs['Base Color'])
    else:links.new(brick.outputs['Color'],shader.inputs['Base Color'])

def distance_detail(nodes,links,start,end,name):
    camera=nodes.new('ShaderNodeCameraData');fade=nodes.new('ShaderNodeMapRange');fade.name=name
    fade.interpolation_type='SMOOTHSTEP';fade.clamp=True
    for key,value in [('From Min',start),('From Max',end),('To Min',1.),('To Max',0.)]:fade.inputs[key].default_value=value
    links.new(camera.outputs['View Distance'],fade.inputs['Value']);return fade.outputs['Result']

def woven_cloth(material):
    """Quiet warp/weft and broad folds, with no masonry joints."""
    n=material.node_tree.nodes;l=material.node_tree.links;p=n['Principled BSDF']
    uv=n.new('ShaderNodeTexCoord');axes=n.new('ShaderNodeSeparateXYZ');l.new(uv.outputs['UV'],axes.inputs[0])
    frequency=n.new('ShaderNodeMath');frequency.operation='MULTIPLY';frequency.inputs[1].default_value=math.tau/4;l.new(axes.outputs['X'],frequency.inputs[0])
    sine=n.new('ShaderNodeMath');sine.operation='SINE';l.new(frequency.outputs[0],sine.inputs[0])
    unit=n.new('ShaderNodeMath');unit.operation='MULTIPLY_ADD';unit.inputs[1].default_value=.5;unit.inputs[2].default_value=.5;l.new(sine.outputs[0],unit.inputs[0])
    folds=n.new('ShaderNodeValToRGB');folds.name='charcoal_fabric_folds';folds.color_ramp.interpolation='EASE'
    folds.color_ramp.elements[0].color=(.018,.024,.035,1);folds.color_ramp.elements[1].color=(.040,.052,.071,1);folds.color_ramp.elements.new(.5).color=(.027,.035,.049,1);l.new(unit.outputs[0],folds.inputs[0])
    threads=[]
    for axis,period in [('X',.65),('Y',.50)]:
        multiply=n.new('ShaderNodeMath');multiply.operation='MULTIPLY';multiply.inputs[1].default_value=math.tau/period;l.new(axes.outputs[axis],multiply.inputs[0])
        wave=n.new('ShaderNodeMath');wave.operation='SINE';l.new(multiply.outputs[0],wave.inputs[0]);value=n.new('ShaderNodeMath');value.operation='MULTIPLY_ADD';value.inputs[1].default_value=.5;value.inputs[2].default_value=.5;l.new(wave.outputs[0],value.inputs[0]);threads.append(value.outputs[0])
    crossing=n.new('ShaderNodeMath');crossing.operation='MULTIPLY';l.new(threads[0],crossing.inputs[0]);l.new(threads[1],crossing.inputs[1])
    strength=n.new('ShaderNodeMath');strength.operation='MULTIPLY';strength.inputs[1].default_value=.25;l.new(distance_detail(n,l,50,140,'fabric_thread_distance'),strength.inputs[0])
    weave=n.new('ShaderNodeMixRGB');weave.blend_type='MULTIPLY';l.new(strength.outputs[0],weave.inputs[0]);l.new(folds.outputs[0],weave.inputs[1]);l.new(crossing.outputs[0],weave.inputs[2]);l.new(weave.outputs[0],p.inputs['Base Color'])
    p.inputs['Specular IOR Level'].default_value=.08
    material['finish']='4m soft folds with .65/.50m clustered warp/weft; thread contrast25% fades50..140m; no staggered courses'

def warning_lens_finish(material):
    """Stepped dark glass, red face and bright center without clipped panels."""
    n=material.node_tree.nodes;l=material.node_tree.links;p=n['Principled BSDF']
    uv=n.new('ShaderNodeUVMap');uv.uv_map='lens_uv';axes=n.new('ShaderNodeSeparateXYZ');l.new(uv.outputs['UV'],axes.inputs[0]);edges=[]
    for axis in ['X','Y']:
        centered=n.new('ShaderNodeMath');centered.operation='SUBTRACT';centered.inputs[1].default_value=.5;l.new(axes.outputs[axis],centered.inputs[0])
        absolute=n.new('ShaderNodeMath');absolute.operation='ABSOLUTE';l.new(centered.outputs[0],absolute.inputs[0]);edges.append(absolute.outputs[0])
    radius=n.new('ShaderNodeMath');radius.operation='MAXIMUM';l.new(edges[0],radius.inputs[0]);l.new(edges[1],radius.inputs[1])
    ramp=n.new('ShaderNodeValToRGB');ramp.name='warning_glass_center_face_rim';ramp.color_ramp.interpolation='CONSTANT'
    ramp.color_ramp.elements[0].position=0;ramp.color_ramp.elements[0].color=(.25,.020,.008,1)
    ramp.color_ramp.elements[1].position=.44;ramp.color_ramp.elements[1].color=(.007,.0002,.0001,1)
    ramp.color_ramp.elements.new(.20).color=(.16,.006,.002,1)
    ramp.color_ramp.elements.new(.35).color=(.055,.0015,.0008,1)
    l.new(radius.outputs[0],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Emission Color'])
    p.inputs['Base Color'].default_value=(.035,.0015,.001,1);p.inputs['Specular IOR Level'].default_value=.08
    material['finish']='Normalized local glass UV: dark perimeter, deep-red face, bright-red core; controlled linear emission colors; phase strength0/3 unchanged'

def paving_surface(material,colors,tint):
    """Human-scale painted stones near the cast, grouped wear at distance.

    The original nearest-sampled atlas supplies the real near stone pattern.
    Only its fine contrast fades; the fixed logical picture is never blurred.
    """
    n=material.node_tree.nodes;l=material.node_tree.links;p=n['Principled BSDF'];paint=p.inputs['Base Color'].links[0].from_socket
    next(node for node in n if node.bl_idname=='ShaderNodeVectorMath' and node.operation=='SCALE').inputs[3].default_value=1/6
    gray=n.new('ShaderNodeRGBToBW');l.new(paint,gray.inputs[0]);near=n.new('ShaderNodeMixRGB');near.blend_type='MULTIPLY';near.inputs[0].default_value=1;near.inputs[2].default_value=(*tint,1);l.new(gray.outputs[0],near.inputs[1])
    uv=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.noise_dimensions='3D';noise.inputs['Scale'].default_value=.16;noise.inputs['Detail'].default_value=0;l.new(uv.outputs['UV'],noise.inputs['Vector'])
    clusters=n.new('ShaderNodeValToRGB');clusters.name='quiet_paving_wear_groups';clusters.color_ramp.interpolation='CONSTANT';clusters.color_ramp.elements[0].position=.38;clusters.color_ramp.elements[0].color=(*colors[0],1);clusters.color_ramp.elements[1].position=.65;clusters.color_ramp.elements[1].color=(*colors[2],1);clusters.color_ramp.elements.new(.52).color=(*colors[1],1);l.new(noise.outputs['Fac'],clusters.inputs[0])
    weight=n.new('ShaderNodeMath');weight.operation='MULTIPLY';weight.inputs[1].default_value=.8;l.new(distance_detail(n,l,80,280,'paving_detail_distance'),weight.inputs[0])
    finish=n.new('ShaderNodeMixRGB');finish.name='painted_stone_distance_finish';l.new(weight.outputs[0],finish.inputs[0]);l.new(clusters.outputs[0],finish.inputs[1]);l.new(near.outputs[0],finish.inputs[2]);l.new(finish.outputs[0],p.inputs['Base Color'])
    material['finish']='6m atlas repeat (~.8m stones); authored near detail fades80..280m into quiet6m wear groups; no giant slab joints'

def bolted_plate(name,center,width,height,basis,normal,material='copper',thickness=.5):
    c=Vector(center);normal=Vector(normal);side=basis.col[0];up=basis.col[2]
    box(name+'_back',c,(width+.8,thickness,height+.8),'edge',basis)
    box(name+'_plate',c+normal*thickness*.55,(width,thickness,height),material,basis)
    for x in [-width*.32,width*.32]:
        for z in [-height*.32,height*.32]:
            q=c+side*x+up*z+normal*thickness
            cylinder(name+'_bolt',q,q+normal*.35,.28 if width<7 else .4,'steel',6)

def materials():
    atlas=bpy.data.images.load(str(HERE/'textures/architecture_atlas.png'));atlas.pack();atlas.filepath='//textures/architecture_atlas.png'
    specs={'stone':((0,.5),16,.78,0),'steel':((.5,.5),24,.7,.25),'slate':((0,0),28,.85,.05),'copper':((.5,0),12,.58,.25)}
    for name,(offset,tile,rough,metal) in specs.items():
        mat=bpy.data.materials.new('fv_'+name);mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;p=n['Principled BSDF'];p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
        uv=n.new('ShaderNodeTexCoord');scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs[3].default_value=1/tile;l.new(uv.outputs['UV'],scale.inputs[0]);fract=n.new('ShaderNodeVectorMath');fract.operation='FRACTION';l.new(scale.outputs[0],fract.inputs[0]);shrink=n.new('ShaderNodeVectorMath');shrink.operation='SCALE';shrink.inputs[3].default_value=.49;l.new(fract.outputs[0],shrink.inputs[0]);add=n.new('ShaderNodeVectorMath');add.operation='ADD';add.inputs[1].default_value=(offset[0]+.005,offset[1]+.005,0);l.new(shrink.outputs[0],add.inputs[0]);tex=n.new('ShaderNodeTexImage');tex.image=atlas;tex.interpolation='Closest';l.new(add.outputs[0],tex.inputs[0]);gain=n.new('ShaderNodeMixRGB');gain.blend_type='MULTIPLY';gain.inputs[0].default_value=1;g={'stone':3.,'steel':1.8,'slate':1.8,'copper':2.4}[name];gain.inputs[2].default_value=(g,g,g,1);l.new(tex.outputs['Color'],gain.inputs[1]);
        if name in ['stone','steel','slate']:
            quiet=n.new('ShaderNodeMixRGB');quiet.inputs[0].default_value=.5 if name=='stone' else .55;quiet.inputs[1].default_value=(*({'stone':(.04,.047,.06),'steel':(.025,.032,.043),'slate':(.028,.038,.059)}[name]),1);l.new(gain.outputs[0],quiet.inputs[2]);l.new(quiet.outputs[0],p.inputs['Base Color'])
        else:l.new(gain.outputs[0],p.inputs['Base Color'])
        if name=='stone':p.inputs['Specular IOR Level'].default_value=.04
        M[name]=mat
    for name,color,rough,metal,emit in [('edge',(.012,.017,.024),.9,0,0),('cloth',(.035,.045,.061),1,0,0),('gold',(.65,.32,.08),.62,.25,0),('floor',(.028,.032,.039),.9,0,0),('paver',(.23,.225,.2),.9,0,0),('crate',(.18,.095,.035),.95,0,0),('window',(.52,.17,.018),.6,0,2),('aether',(.8,.22,.018),.6,0,1.4),('warning',(.55,.008,.005),.5,0,0),('lens_off',(.09,.006,.004),.45,.1,0)]:
        mat=bpy.data.materials.new('fv_'+name);mat.use_nodes=True;p=mat.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emit;mat['role']=name;M[name]=mat
        if emit:mat.cycles.emission_sampling='NONE'
    for name,strength in [('aether_faint',.65),('aether_hot',3.)]:
        mat=M['aether'].copy();mat.name='fv_'+name;mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=strength;M[name]=mat
    lining=M['stone'].copy();lining.name='fv_lining';M['lining']=lining;lining.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
    for node in lining.node_tree.nodes:
        if node.bl_idname=='ShaderNodeMixRGB' and node.blend_type=='MULTIPLY':node.inputs[2].default_value=(1.5,1.5,1.5,1)
        elif node.bl_idname=='ShaderNodeMixRGB':node.inputs[1].default_value=(.018,.022,.028,1)
    paver=M['stone'].copy();paver.name='fv_paver';M['paver']=paver
    g=next(n for n in paver.node_tree.nodes if n.bl_idname=='ShaderNodeMixRGB');g.inputs[2].default_value=(4.4,3.8,2.5,1)
    quiet=next(n for n in paver.node_tree.nodes if n.bl_idname=='ShaderNodeMixRGB' and n.blend_type!='MULTIPLY');quiet.inputs[0].default_value=.55;quiet.inputs[1].default_value=(.08,.065,.043,1)
    court=M['stone'].copy();court.name='fv_court';M['court']=court
    for node in court.node_tree.nodes:
        if node.bl_idname=='ShaderNodeMixRGB' and node.blend_type=='MULTIPLY':node.inputs[2].default_value=(2.1,1.95,1.7,1)
        elif node.bl_idname=='ShaderNodeMixRGB':node.inputs[0].default_value=.65;node.inputs[1].default_value=(.032,.029,.025,1)
    next(n for n in court.node_tree.nodes if n.bl_idname=='ShaderNodeVectorMath' and n.operation=='SCALE').inputs[3].default_value=1/24
    # Coherent course/plate groups at near and middle camera distances. The
    # immutable hand-painted atlas remains packed and nearest sampled.
    coursed_surface(M['slate'],[(.060,.080,.120),(.095,.120,.165),(.017,.023,.035)],4.8,1.8,.09,.10)
    paving_surface(M['court'],[(.030,.033,.038),(.040,.043,.050),(.051,.055,.064)],(1.03,1.06,1.10))
    paving_surface(M['paver'],[(.095,.100,.108),(.115,.120,.130),(.138,.144,.156)],(1.45,1.48,1.52))
    cap=M['copper'].copy();cap.name='fv_cap_bronze';M['cap_bronze']=cap
    coursed_surface(cap,[(.22,.105,.040),(.32,.165,.060),(.075,.055,.035)],5,4,.09,.22)
    vessel=M['stone'].copy();vessel.name='fv_vessel_blocks';M['vessel']=vessel
    coursed_surface(vessel,[(.048,.057,.074),(.066,.077,.095),(.021,.027,.038)],7,2.5,.08,.10)
    woven_cloth(M['cloth'])
    warning_lens_finish(M['warning'])
    base=bpy.data.materials.get('dry_basalt')
    if base is None:
        with bpy.data.libraries.load(str(HERE.parent/'terrain/main_island.blend'),link=True) as (src,dst):dst.materials=['dry_basalt']
        base=dst.materials[0]
    rock=base.copy();rock.name='fv_anchor_rock';rock['role']='anchor_rock';M['anchor_rock']=rock

def practical(name,position,target,power=1800,size=3,color=(1,.52,.18),warning=False):
    data=bpy.data.lights.new(name,'AREA');data.energy=0 if warning else power;data.shape='DISK';data.size=size;data.color=color
    ob=bpy.data.objects.new(name,data);COL.objects.link(ob);ob.location=position;ob.rotation_euler=(Vector(target)-Vector(position)).to_track_quat('-Z','Y').to_euler();ob['component']=PART
    if warning:ob['warning_power']=power
    return ob

def trim_box(name,c,w,d,z,mat='copper',h=.6):return box(name,(c[0],c[1],z),(w,d,h),mat)
def cornices(c,w,d,z):
    trim_box('dark_coping',(c[0],c[1]),w,d,z,'edge',.6);trim_box('bronze_coping',(c[0],c[1]),w,d,z+.4,'gold',.35)

def banner(name,center,w,h,normal=(0,-1,0)):
    c=Vector(center);normal=Vector(normal);side=Vector((-normal.y,normal.x,0));v=[];rows=8
    for j in range(rows+1):
        z=h*.5-j*h/rows;half=w*.5 if j<rows-1 else w*.5*(rows-j)
        for u in [-1,1]:v.append(tuple(c+side*half*u+Vector((0,0,z))+normal*(.1*math.sin(j*.8))))
    cloth=mesh(name,v,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(rows)],'cloth');solid=cloth.modifiers.new('cloth_thickness','SOLIDIFY');solid.thickness=.06
    for sign in [-1,1]:
        a=c+side*w*.5*sign+Vector((0,0,h*.5));b=c+side*w*.5*sign+Vector((0,0,-h*.35));d=c+Vector((0,0,-h*.5));beam('banner_border',a,b,.15,'gold');beam('banner_tail',b,d,.15,'gold')
    # Open split-ring and uninterrupted vertical bar, modeled rather than letter art.
    r=min(w*.29,h*.26);points=[]
    for j in range(33):
        a=math.radians(110+(320*j/32));points.append(c+side*r*math.cos(a)+Vector((0,0,r*math.sin(a)+h*.05))+normal*.16)
    for a,b in zip(points[:-1],points[1:]):beam('split_ring_mark',a,b,w*.045,'gold')
    beam('vertical_bar_mark',c+Vector((0,0,h*.05-r*1.4))+normal*.2,c+Vector((0,0,h*.05+r*1.4))+normal*.2,w*.045,'gold')
    beam('banner_rod',c-side*(w*.65)+Vector((0,0,h*.53)),c+side*(w*.65)+Vector((0,0,h*.53)),.35,'copper')

def window(center,w=2,h=3,normal=(0,-1,0)):
    c=Vector(center);normal=Vector(normal);side=Vector((-normal.y,normal.x,0));up=Vector((0,0,1))
    spring=h/2-w/2;profile=[(-w/2,-h/2),(w/2,-h/2)]+[(w/2*math.cos(t),spring+w/2*math.sin(t)) for t in [math.pi*i/12 for i in range(13)]]
    pane=[tuple(c+side*x+up*z+normal*.25) for x,z in profile]
    n=len(pane);back=[tuple(Vector(q)-normal*.08) for q in pane];faces=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];mesh('arched_steady_glass',pane+back,faces,'window')
    # A true raised frame and dark back create a recessed pane; no interior is implied.
    basis=Matrix((side,normal,up)).transposed();box('window_dark_reveal',c,(w+.5,.35,h+.5),'edge',basis)
    for i in range(len(profile)):
        x,z=profile[i];xx,zz=profile[(i+1)%len(profile)];beam('window_reveal_frame',c+side*x+up*z+normal*.55,c+side*xx+up*zz+normal*.55,.25,'copper')
    beam('window_mullion',c+normal*.37-up*h*.5,c+normal*.37+up*h*.5,.15,'steel')
    beam('window_crossbar',c-side*w*.5+normal*.37,c+side*w*.5+normal*.37,.12,'steel')

def lens_face(name,c,width,height,frame):
    ob=box(name,c,(width,.12,height),'warning',frame);uv=ob.data.uv_layers.new(name='lens_uv')
    for poly in ob.data.polygons:
        for i in poly.loop_indices:
            q=ob.data.vertices[ob.data.loops[i].vertex_index].co-Vector(c)
            uv.data[i].uv=(q.dot(frame.col[0])/width+.5,q.dot(frame.col[2])/height+.5)
    return ob

def beacon(c,basis=None,scale=1.):
    # Preserve the32m tower envelope. Wider glass and an upward lens give the
    # actual tiny overview fixture a visible area, instead of adding bloom.
    c=Vector(c)+Vector((0,0,1.56-1.31*scale));basis=basis or Matrix.Identity(3);box('warning_cage',c,(3.8*scale,3.8*scale,2.4*scale),'steel',basis)
    for direction in [(0,-1,0),(0,1,0),(-1,0,0),(1,0,0)]:
        n=basis@Vector(direction);a=Vector((-n.y,n.x,0));frame=Matrix((a,n,Vector((0,0,1)))).transposed()
        lens_face('red_warning_lens',c+n*(1.92*scale),3.2*scale,1.8*scale,frame)
        aid=practical('warning_lens_sampling_aid',c+n*(2.08*scale)+Vector((0,0,.65*scale+.2)),c+n*(9*scale)+Vector((0,0,1.0*scale)),300,1.2,(1,.015,.008),warning=True)
        aid.data.type='SPOT';aid.data.spot_size=math.radians(55);aid.data.spot_blend=.45;aid.data.shadow_soft_size=.2
    for z in [-1.2,1.2]:box('beacon_hood',c+Vector((0,0,z*scale)),(4.2*scale,4.2*scale,.25),'copper',basis)
    top_frame=Matrix((basis.col[0],Vector((0,0,1)),basis.col[1])).transposed()
    lens_face('red_warning_upper_glass',c+Vector((0,0,1.35*scale)),3.2*scale,3.2*scale,top_frame)

def tower(x,y,foot=30,h=32):
    c=Vector(point(x,y,0));r=foot/2
    cylinder('tower_battered_foot',c,c+Vector((0,0,4)),r,'stone',8,r*.83)
    cylinder('octagonal_tower',c+Vector((0,0,4)),c+Vector((0,0,h-5.5)),r*.83,'stone',8)
    for z in [5,h*.5,h-7.5]:ring('tower_bronze_belt',c[:2],r*.824,r*.86,c.z+z,c.z+z+.45,'copper',8)
    cylinder('tower_crown',c+Vector((0,0,h-7)),c+Vector((0,0,h-5)),r,'copper',8)
    for a in range(0,360,45):
        d=Vector((math.cos(math.radians(a)),math.sin(math.radians(a)),0));box('tower_merlon',c+d*(r-1)+Vector((0,0,h-4.5)),(2,2,1.5),'stone')
    for a in [0,90,180,270]:
        n=Vector((math.cos(math.radians(a)),math.sin(math.radians(a)),0));window(c+n*(r*.835)+Vector((0,0,h*.56)),1.8,2.7,n)
        window(c+n*(r*.835)+Vector((0,0,8)),1.8,2.7,n)
    beacon(c+Vector((0,0,h-1.7)),scale=2.)

def roof_house(name,xywh,h):
    x,y,w,d=xywh;c=Vector(point(x+w/2,y+d/2,0));eave=h*.38
    box(name+'_foundation',c+Vector((0,0,1)),(w,d,2),'stone');box(name+'_walls',c+Vector((0,0,2+(eave-2)/2)),(w-3,d-3,eave-2),'stone')
    z=c.z+eave;v=[(c.x-w/2,c.y-d/2,z),(c.x+w/2,c.y-d/2,z),(c.x+w/2,c.y+d/2,z),(c.x-w/2,c.y+d/2,z),(c.x-w/2+8,c.y,z+h-eave-.4),(c.x+w/2-8,c.y,z+h-eave-.4)]
    mesh(name+'_hipped_slate_roof',v,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'slate')
    cornices(c,w,d,z);beam('roof_ridge',v[4],v[5],.8,'copper')
    for n,extent,other in [(Vector((0,-1,0)),w,d),(Vector((0,1,0)),w,d),(Vector((-1,0,0)),d,w),(Vector((1,0,0)),d,w)]:
        side=Vector((-n.y,n.x,0))
        for t in range(max(2,int(extent/14))):window(c+n*(other/2-1.45)+side*((t+.5)*extent/max(2,int(extent/14))-extent/2)+Vector((0,0,eave*.55)),2.7,3.5,n)
    for xx in [-w/2+3,w/2-3]:
        for yy in [-d/2+3,d/2-3]:box('corner_quoin',c+Vector((xx,yy,eave/2)),(4,4,eave),'steel');cornices((c.x+xx,c.y+yy),5,5,c.z+eave)
    for xx in range(int(-w/2+12),int(w/2-12),24):beam('facade_brace',c+Vector((xx,-d/2+1.4,2)),c+Vector((xx+9,-d/2+1.4,eave-1)),.45,'copper')
    door_h=min(eave-.6,7.6);box('door_recess',c+Vector((0,-d/2+1.25,door_h/2)),(6,.5,door_h),'edge');box('door',c+Vector((0,-d/2+.9,door_h/2)),(5,.4,door_h),'steel')

def arch_gate(name,origin,across,inland,width=44,depth=36,opening=18,height=32):
    a=Vector(across);b=Vector(inland);o=Vector(origin)+b*1.1;full_depth=depth;depth-=2.2;up=Vector((0,0,1));basis=Matrix((a,b,up)).transposed();outer=width/2;radius=opening/2;deep=full_depth>=30
    def p(x,y,z):return o+a*x+b*y+up*z
    def cupola(xx,yy,base,roof,top,r):
        cylinder('cupola_lantern',p(xx,yy,base),p(xx,yy,roof),r,'stone',8)
        for normal in [-b,b,-a,a]:window(p(xx,yy,(base+roof)/2)+normal*(r-.08),.9,max(.9,roof-base-.4),normal)
        cylinder('cupola_wide_eave',p(xx,yy,roof),p(xx,yy,roof+.3),r+.75,'cap_bronze',8,r+.75)
        cylinder('cupola_lower_hip',p(xx,yy,roof+.3),p(xx,yy,roof+1.0),r+.75,'copper',8,r+.18)
        cylinder('cupola_stepped_belt',p(xx,yy,roof+1.0),p(xx,yy,roof+1.15),r+.3,'gold',8,r+.18)
        cylinder('cupola_upper_taper',p(xx,yy,roof+1.15),p(xx,yy,top-.95),r+.18,'copper',8,.75)
        cylinder('cupola_finial_neck',p(xx,yy,top-.95),p(xx,yy,top-.65),.75,'cap_bronze',8,.55)
        cylinder('cupola_finial',p(xx,yy,top-.65),p(xx,yy,top),.5,'gold',8,0)
    side=(width-opening)/2
    for sign in [-1,1]:
        box(name+'_foot',p(sign*(radius+side/2),depth/2,.5),(side,full_depth,1),'lining',basis)
        box('recessed_load_pier',p(sign*(radius+(side-.8)/2),depth/2,10),(side-.8,max(4,depth-6),20),'lining',basis)
        # Tall inner banner towers and lower outer warning shafts are distinct
        # masses, matching the stepped silhouette rather than a wide slab.
        xx=sign*(radius+4.2);ends=[3.3,depth-3.3] if deep else [depth/2]
        for yy in ends:
            dd=8.8 if deep else full_depth;shaft_d=6.8 if deep else full_depth-2
            box('inner_tower_foot',p(xx,yy,2),(8.4,dd,4),'stone',basis)
            box('inner_banner_tower',p(xx,yy,13.6),(6.8,shaft_d,19.2),'stone',basis)
            for z in [4.5,22.8]:box('inner_tower_belt',p(xx,yy,z),(7.4,shaft_d+.5,.55),'gold',basis)
            box('upper_window_lantern',p(xx,yy,24.8),(7.6,dd-1.6,3.2),'stone',basis)
            for z,ww in [(25.9,7.5),(26.45,8),(27.0,8.6),(27.4,9)]:box('layered_inner_crown',p(xx,yy,z),(ww,dd,.4),'stone' if z<27.4 else 'cap_bronze',basis)
            for dx in [-3.8,3.8]:
                for dy in [-dd/2+.7,dd/2-.7]:box('crown_corner_block',p(xx+dx,yy+dy,27.8),(1.2,1.2,.5),'stone',basis)
            cupola(xx,yy,27.5,28.25,31.8,3.0)
            for face,normal in [(yy-shaft_d/2,-b),(yy+shaft_d/2,b)]:
                banner(name+'_inner_standard',p(xx,face,14)+normal*.35,3.8,13,normal)
                window(p(xx,face,6),1.5,2.6,normal)
            for face,normal in [(yy-(dd-1.6)/2,-b),(yy+(dd-1.6)/2,b)]:
                for offset in [-1.8,1.8]:window(p(xx+offset,face,24.8),1.,1.8,normal)
            for dx in [-3.2,3.2]:
                for dy in [-shaft_d/2+.2,shaft_d/2-.2]:box('inner_shaft_quoin',p(xx+dx,yy+dy,13.5),(.6,.6,20),'steel',basis)
        low_x=sign*(outer-2.5);low_ends=[2.9,depth-2.9] if deep else [depth/2]
        for yy in low_ends:
            dd=8 if deep else full_depth
            box('outer_warning_foot',p(low_x,yy,1.5),(5,dd,3),'stone',basis)
            box('lower_outer_warning_shaft',p(low_x,yy,11),(4.4,dd-1.6,16),'stone',basis)
            for z in [4,19.5]:box('warning_shaft_belt',p(low_x,yy,z),(5,dd,.5),'copper',basis)
            box('warning_shaft_crown',p(low_x,yy,20.2),(5,dd,1.2),'stone',basis)
            beacon(p(low_x,yy,21.5),basis)
            v=[p(low_x+dx,yy+dy,23.03) for dy in [-1.6,1.6] for dx in [-1.6,1.6]]+[p(low_x,yy,24.2)]
            faces=[(0,1,4),(1,3,4),(3,2,4),(2,0,4)]
            if basis.determinant()<0:faces=[f[::-1] for f in faces]
            mesh('warning_bronze_cap',[tuple(q) for q in v],faces,'copper');cylinder('warning_cap_finial',p(low_x,yy,24.2),p(low_x,yy,24.6),.25,'gold',8,0)
            for face,normal in [(yy-(dd-1.6)/2,-b),(yy+(dd-1.6)/2,b)]:window(p(low_x,face,15),1.2,2.4,normal)
        if deep:
            box('upper_side_connector',p(sign*(outer-4),depth/2,12.25),(5,depth-15.4,24.5),'stone',basis)
            normal=a*sign;mid=depth/2
            window(p(sign*(outer-.95),mid,3.75),3.8,7,normal)
            for yy in [mid-5,mid+5]:window(p(sign*(outer-.95),yy,18),1.6,2.6,normal)
            for yy in [mid-5,mid,mid+5]:window(p(sign*(outer-1.65),yy,22.8),1.2,2,normal)
            for yy in [9.5,depth-9.5]:box('side_connector_pier',p(sign*(outer-1.4),yy,10),(1.8,1.8,20),'steel',basis)
            box('side_entry_lower_canopy',p(sign*(outer-2),mid,13.8),(4,14,1.2),'stone',basis)
            box('side_entry_upper_canopy',p(sign*(outer-2),mid,14.95),(3.4,12,1.1),'slate',basis)
            box('side_entry_canopy_coping',p(sign*(outer-2),mid,15.6),(3.5,13,.2),'gold',basis)
    spring=8.25;radius=opening/2;n=24
    # Extruded spandrel wedges leave an18x8 (or24x8) empty prism below the arch.
    for i in range(n):
        t0=math.pi*i/n;t1=math.pi*(i+1)/n;x0=-radius*math.cos(t0);x1=-radius*math.cos(t1);z0=spring+radius*math.sin(t0);z1=spring+radius*math.sin(t1)
        verts=[p(x0,y,z0) for y in [4,depth-4]]+[p(x1,y,z1) for y in [4,depth-4]]+[p(x1,y,25) for y in [4,depth-4]]+[p(x0,y,25) for y in [4,depth-4]]
        faces=[(0,2,4,6),(1,7,5,3),(0,1,3,2),(2,3,5,4),(4,5,7,6),(6,7,1,0)];faces=[q[::-1] for q in faces] if basis.determinant()<0 else faces
        ob=mesh('arch_spandrel',[tuple(v) for v in verts],faces,'stone');ob.data.materials.append(M['lining']);ob.data.polygons[2].material_index=1
        for y0,y1 in [(3.05,4.05),(depth-4.05,depth-3.05)]:
            angles=[t0+.006,t1-.006];pairs=[(-rr*math.cos(t),spring+rr*math.sin(t)) for rr,t in [(radius+.7,angles[0]),(radius+.7,angles[1]),(radius+2.7,angles[1]),(radius+2.7,angles[0])]]
            vv=[p(x,y,z) for y in [y0,y1] for x,z in pairs];faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)];faces=[q[::-1] for q in faces] if basis.determinant()<0 else faces;mesh('segmented_arch_voussoir',[tuple(v) for v in vv],faces,'stone')
        # Gaps, inset stone blocks and substantial metal keys remain legible
        # from the actual approach; a continuous bright line hid these before.
        for y,normal in [(2.75,-b),(depth-2.75,b)]:
            beam('arch_bronze_voussoir',p(-(radius+.65)*math.cos(t0+.014),y,spring+(radius+.65)*math.sin(t0+.014)),p(-(radius+.65)*math.cos(t1-.014),y,spring+(radius+.65)*math.sin(t1-.014)),.85,'cap_bronze')
            if i%3==1:
                mid=(t0+t1)/2;q=p(-(radius+1.7)*math.cos(mid),y,spring+(radius+1.7)*math.sin(mid));cylinder('arch_block_fastener',q,q+normal*.38,.25,'gold',6)
    for y,normal in [(2.4,-b),(depth-2.4,b)]:
        box('projecting_arch_keystone',p(0,y,spring+radius+1.45),(2.7,1.4,3.4),'stone',basis)
        bolted_plate('keystone_clamp',p(0,y,spring+radius+1.45)+normal*.8,1.8,2.6,basis,normal,'cap_bronze',.3)
    box('gate_upper_lintel',p(0,depth/2,25.5),(opening+4,max(4,depth-8),1),'steel',basis)
    course_ends=[6,depth-6] if deep else [depth/2]
    for yy in course_ends:
        box('central_window_course',p(0,yy,24.5),(opening+4,5.4,3.5),'stone',basis)
        for face,normal in [(yy-2.7,-b),(yy+2.7,b)]:
            for xx in [-opening*.25,0,opening*.25]:window(p(xx,face,24.4),1.4,2.4,normal)
        box('central_bronze_cornice',p(0,yy,26.3),(opening+5,6,.4),'cap_bronze',basis)
    rd=max(4,depth-8);v=[p(dx,depth/2+dy,26.5) for dy in [-rd/2,rd/2] for dx in [-(opening+4)/2,(opening+4)/2]]+[p(-5,depth/2,27.8),p(5,depth/2,27.8)]
    faces=[(0,1,5,4),(1,3,5),(3,2,4,5),(2,0,4)]
    if basis.determinant()<0:faces=[f[::-1] for f in faces]
    mesh('central_hipped_connector_roof',[tuple(q) for q in v],faces,'slate')
    for yy in course_ends:
        cylinder('central_cupola_pedestal',p(0,yy,26.3),p(0,yy,27.2),2.5,'copper',8)
        cupola(0,yy,27.2,28.1,32,2.7)
    # Fixed wall sconces reveal the soffit and depth while preserving every
    # sampled 18/24 m clearance ray. Their windows use the steady window clock.
    for sign in [-1,1]:
        for yy in ([8,depth-8] if deep else [depth/2]):
            normal=-a*sign;q=p(sign*(radius-.7),yy,10)
            window(q,1.1,1.3,normal)
            beam('passage_sconce_bracket',q,p(sign*(radius+.3),yy,10),.3,'copper')
            practical('passage_wall_practical',q+normal*.6,p(0,depth/2,4.2),2600,1.8,(1,.50,.21))
    return p

def keep():
    c=Vector(point(345,510,0));box('keep_foundation',c+Vector((0,5,2)),(130,110,4),'stone')
    hall=box('keep_main_hall',c+Vector((0,6,21)),(110,100,38),'stone')
    cornices((c.x,c.y+6),113,103,c.z+39)
    box('keep_terrace_deck',c+Vector((0,6,40.15)),(112,102,.3),'slate')
    box('keep_setback_clerestory',c+Vector((0,6,42)),(88,70,4),'stone')
    cornices((c.x,c.y+6),90,72,c.z+43.5)
    # The command-keep apex belongs to the raised heraldic bay/rear crowns.
    # A narrow setback roof restores the steep slate pitch without letting a
    # full-width apex-height roof overwhelm the stepped turret hierarchy.
    v=[(c.x-46,c.y-31,c.z+44),(c.x+46,c.y-31,c.z+44),(c.x+46,c.y+43,c.z+44),(c.x-46,c.y+43,c.z+44),(c.x-32,c.y+6,c.z+65.5),(c.x+32,c.y+6,c.z+65.5)]
    mesh('keep_slate_hip_roof',v,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'slate');beam('keep_ridge',v[4],v[5],1,'copper')
    for xx in [-54,54]:
        for yy in [-35,49]:
            h=32 if yy<0 else 70;t=c+Vector((xx,yy,0))
            box('keep_turret_plinth',t+Vector((0,0,2.5)),(20,20,5),'stone')
            box('keep_attached_turret',t+Vector((0,0,(h-9+5)/2)),(16,16,h-14),'stone')
            for z in [5,h*.42,h-10]:cornices(t,18,18,t.z+z)
            box('keep_solid_crown_core',t+Vector((0,0,h-5.4)),(16,16,7.6),'stone')
            for j,w in enumerate([18,19.5,21,22]):
                box('keep_corbelled_crown',t+Vector((0,0,h-8.3+j*1.3)),(w,w,1.3),'stone')
            for normal in [Vector((0,-1,0)),Vector((0,1,0)),Vector((1,0,0)),Vector((-1,0,0))]:
                tangent=Vector((-normal.y,normal.x,0));basis=Matrix((tangent,normal,Vector((0,0,1)))).transposed()
                for offset in [-5,5]:box('turret_stone_corbel',t+normal*9+tangent*offset+Vector((0,0,h-7)),(2,2,6),'stone',basis)
            box('keep_crown_platform',t+Vector((0,0,h-2.3)),(21,21,1.4),'slate')
            box('keep_crown_bronze_lip',t+Vector((0,0,h-1.55)),(22,22,.3),'cap_bronze')
            for dx in [-9,9]:
                for dy in [-9,9]:box('keep_crown_corner_lug',t+Vector((dx,dy,h-.75)),(3.4,3.4,1.5),'stone')
            for n in [Vector((0,-1,0)),Vector((0,1,0)),Vector((1,0,0)),Vector((-1,0,0))]:
                for z in ([12,23] if h==32 else [12,28,46,57]):window(t+n*8.05+Vector((0,0,z)),2.5,4,n)
                tangent=Vector((-n.y,n.x,0));basis=Matrix((tangent,n,Vector((0,0,1)))).transposed()
                for dz in [h-9.1,h-3.1]:
                    beam('turret_crown_band',t+n*8.3-tangent*8+Vector((0,0,dz)),t+n*8.3+tangent*8+Vector((0,0,dz)),.65,'copper')
                for off in [-6,6]:bolted_plate('turret_crown_joint',t+n*8.55+tangent*off+Vector((0,0,h-6.2)),2.4,3.4,basis,n,'cap_bronze',.3)
            if yy<0:banner('lower_keep_turret_standard',t+Vector((0,-8.7,17)),6,14)
    # Raised central heraldic bay is actual architecture, not a decal facade.
    bay=c+Vector((0,-37,0));front=box('keep_heraldic_bay',bay+Vector((0,0,35)),(28,16,66),'stone')
    # Recessed exterior porch, closed by the back door: actual depth with no
    # invented interior. Its aperture stays within the existing keep footprint.
    profile=[(-7,7.5),(7,7.5)]+[(7*math.cos(t),20+7*math.sin(t)) for t in [math.pi*i/24 for i in range(25)]]
    vv=[tuple(c+Vector((x,y,z))) for y in [-50,-37.5] for x,z in profile];count=len(profile)
    faces=[tuple(range(count)),tuple(range(2*count-1,count-1,-1))]+[(i,i+count,(i+1)%count+count,(i+1)%count) for i in range(count)]
    cutter=mesh('keep_porch_cutter',vv,faces,'edge')
    for volume in [front,hall]:
        mod=volume.modifiers.new('real_recessed_entry','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter;bpy.context.view_layer.objects.active=volume;bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
    for z in [35,52,67]:cornices(bay,30,18,bay.z+z)
    for xx in [-12.7,12.7]:beam('heraldic_bay_frame',c+Vector((xx,-45.4,28)),c+Vector((xx,-45.4,67)),.8,'gold')
    box('heraldic_bay_crest',bay+Vector((0,0,68.5)),(20,12,3),'slate')
    for n in [Vector((0,-1,0)),Vector((0,1,0)),Vector((1,0,0)),Vector((-1,0,0))]:
        side=Vector((-n.y,n.x,0));ext=110 if n.x==0 else 100;dist=50 if n.y==1 else 44 if n.y==-1 else 55
        for z in [10,22,34]:
            for xx in [-32,-16,16,32]:window(c+Vector((0,6 if n.x else 0,0))+n*(dist+.04)+side*xx+Vector((0,0,z)),3,5,n)
        upper_extent=35 if n.y else 44
        for xx in [-27,-13.5,13.5,27]:window(c+Vector((0,6,42))+n*(upper_extent+.04)+side*xx,2.2,2.6,n)
        for xx in [-42,0,42]:
            if xx==0 and n.y==-1:continue  # exterior porch must remain open
            beam('keep_bronze_upright',c+n*(dist+.4)+side*xx+Vector((0,0,4)),c+n*(dist+.4)+side*xx+Vector((0,0,39)),1.3,'copper')
        basis=Matrix((side,n,Vector((0,0,1)))).transposed()
        for xx in [-42,42]:
            for z in [9,22,35]:bolted_plate('keep_strap_junction',c+n*(dist+.55)+side*xx+Vector((0,0,z)),3.3,3.8,basis,n,'cap_bronze',.35)
        for xx in [-36,-18,18,36]:
            box('keep_upper_shoulder_corbel',c+n*(dist+.2)+side*xx+Vector((0,0,35.5)),(2.8,2.4,6),'stone',basis)
    banner('keep_front_standard',c+Vector((0,-46.3,52)),12,25)
    for xx in [-30,30]:
        practical('keep_warm_fixture',c+Vector((xx,-45.5,34)),c+Vector((xx,-44,22)),2200,6)
    for xx in [-38,38]:
        beam('keep_diagonal_brace',c+Vector((xx,-44.7,5)),c+Vector((xx+(-12 if xx>0 else 12),-44.7,20)),1.1,'copper')
    window(c+Vector((0,-37.8,14.5)),10,14)
    for xx in [-4,-2,0,2,4]:beam('keep_entry_grille',c+Vector((xx,-38.35,7.5)),c+Vector((xx,-38.35,20)),.35,'steel')
    for zz in [12,17]:beam('keep_entry_grille_cross',c+Vector((-5,-38.35,zz)),c+Vector((5,-38.35,zz)),.35,'copper')
    for sign in [-1,1]:
        for z,w in [(10,5.5),(20,4.5),(29,3.5)]:
            box('keep_portal_pier',c+Vector((sign*10.5,-47,z)),(w,5.5,7),'stone')
        for z in [7.7,15,26.5,32]:box('keep_entry_pier_cap',c+Vector((sign*10.5,-47,z)),(6,6,.7),'cap_bronze')
    for i in range(18):
        a=math.pi*i/18;b=math.pi*(i+1)/18
        beam('keep_arch_stone_key',c+Vector((8.2*math.cos(a),-48,20+8.2*math.sin(a))),c+Vector((8.2*math.cos(b),-48,20+8.2*math.sin(b))),1.6,'stone',2)
        beam('keep_arch_bronze_key',c+Vector((7.25*math.cos(a+.01),-49.05,20+7.25*math.sin(a+.01))),c+Vector((7.25*math.cos(b-.01),-49.05,20+7.25*math.sin(b-.01))),.35,'cap_bronze')
    box('keep_entry_keystone',c+Vector((0,-48.7,29)),(3,3,4),'stone')
    box('keep_raised_arrival_landing',c+Vector((0,-41,7)),(34,6,1),'stone')
    for sign in [-1,1]:
        box('keep_landing_parapet',c+Vector((sign*16,-41,8.8)),(2,7,3),'stone')
        box('keep_landing_parapet_cap',c+Vector((sign*16,-41,10.4)),(2.5,7,.25),'cap_bronze')
    practical('keep_recess_lantern',c+Vector((0,-42,24)),c+Vector((0,-47,10)),1300,3)
    for i in range(8):box('keep_arrival_stair',point(345,451+i*2, .25+i*.5),(28,2,.5+i),'stone')
    for sign in [-1,1]:beam('keep_stair_rail',point(345+sign*14,450.1,2),point(345+sign*14,466,6),.5,'copper')

def walls():
    # wall runs omit complete gateway bodies, preserving actual open passages.
    for y in [4,646]:
        for start,end in ([(0,335),(385,750)] if y==4 else [(0,750)]):
            box('perimeter_wall',point((start+end)/2,y+(.3 if y==4 else -.3),7.1),(end-start,7.4,14.2),'stone')
            for x in range(start+2,end-1,7):
                for side in [-3.25,3.25]:box('wall_merlon',point(x,y+side,15.1),(3,1.5,1.8),'stone')
            box('wall_bronze_belt',point((start+end)/2,y,12),(end-start,8.05,.45),'copper')
            box('wall_full_coping',point((start+end)/2,y,14.15),(end-start,8,.5),'stone')
            for x in range(start+18,end-10,36):box('wall_projecting_pier',point(x,y,7.2),(2.2,8,14.4),'steel');box('pier_copper_head',point(x,y,13.7),(2.5,8,.4),'copper')
            for x in range(start+36,end-14,36):
                window(point(x,.75 if y==4 else 649.25,7.5),1.3,2.6,(0,-1 if y==4 else 1,0))
                window(point(x,8.1 if y==4 else 641.9,7.5),1.3,2.6,(0,1 if y==4 else -1,0))
    for x in [4,746]:
        for start,end in ([(0,325),(375,650)] if x==4 else [(0,650)]):
            box('perimeter_wall',point(x+(.3 if x==4 else -.3),(start+end)/2,7.1),(7.4,end-start,14.2),'stone')
            for y in range(start+2,end-1,7):
                for side in [-3.25,3.25]:box('wall_merlon',point(x+side,y,15.1),(1.5,3,1.8),'stone')
            box('wall_bronze_belt',point(x,(start+end)/2,12),(8.05,end-start,.45),'copper')
            box('wall_full_coping',point(x,(start+end)/2,14.15),(8,end-start,.5),'stone')
            for y in range(start+18,end-10,36):box('wall_projecting_pier',point(x,y,7.2),(8,2.2,14.4),'steel');box('pier_copper_head',point(x,y,13.7),(8,2.5,.4),'copper')
            for y in range(start+36,end-14,36):
                window(point(.75 if x==4 else 749.25,y,7.5),1.3,2.6,(-1 if x==4 else 1,0,0))
                window(point(8.1 if x==4 else 741.9,y,7.5),1.3,2.6,(1 if x==4 else -1,0,0))
    arch_gate('south_compound_gate',point(360,0,0),(1,0,0),(0,1,0),50,16,24)
    arch_gate('west_compound_gate',point(0,350,0),(0,-1,0),(1,0,0),50,16,24)
    for x,y in [(15,15),(735,15),(15,635),(735,635)]:tower(x,y)

def reservoir():
    c=(-600,-700);ring('reservoir_foundation',c,80,110,35,36,'stone',96)
    cylinder('reservoir_ribbed_floor',(c[0],c[1],35.6),(c[0],c[1],36),80,'floor',96)
    wall=ring('reservoir_open_containment_wall',c,80,101,36,55,'vessel',128)
    # Two genuine penetrations intersect the upper rim, as the53m pipe centers require.
    direction=Vector((55,95,0)).normalized();side=Vector((-direction.y,direction.x,0))
    for sign in [-1,1]:
        p=Vector((*c,53))+side*6*sign
        cutter=cylinder('inlet_cutter',p+direction*72,p+direction*120,4.15,'steel',32)
        mod=wall.modifiers.new('actual_inlet_opening','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter;bpy.context.view_layer.objects.active=wall;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
    ring('reservoir_external_walk',c,101,109,37,37.5,'steel',96)
    for r in [81,99]:ring('reservoir_rim_band',c,r-.6,r+.6,54.4,55,'copper',128)
    for z in [38.5,45.5,52.8]:
        ring('vessel_dark_structural_belt',c,100.8,101.55,z-.5,z+.5,'steel',128)
        ring('vessel_bronze_belt_edge',c,101.35,101.65,z+.5,z+.75,'cap_bronze',128)
    ring('interior_service_walk',c,76,80,46.5,47,'steel',96)
    ring('service_gallery_rail',c,76.25,76.5,48.5,48.7,'copper',96)
    for a in range(0,360,15):
        n=Vector((math.cos(math.radians(a)),math.sin(math.radians(a)),0));beam('gallery_rail_post',Vector((*c,47))+n*76.4,Vector((*c,48.6))+n*76.4,.25,'steel')
    for radius in [22,45,68,76]:ring('floor_concentric_frame',c,radius-.35,radius+.35,36.01,36.18,'steel',96)
    for sign in [-1,1]:
        for j in range(44):
            x=c[0]-10.75+j*.5;top=36+(j+1)*.25;box('reservoir_service_stair',(x,c[1]+sign*77,36+(top-36)/2),(.5,4,top-36),'steel');box('stair_nosing',(x-.2,c[1]+sign*77,top+.015),(.1,4,.03),'copper')
        for y in [75,79]:beam('service_stair_handrail',(c[0]-11,c[1]+sign*y,37),(c[0]+11,c[1]+sign*y,48),.25,'copper')
    for x,y in [(-29,-12),(20,19),(13,-30)]:
        aid=practical('aether_indirect_sampling_aid',(c[0]+x,c[1]+y,44.5),(c[0],c[1],36),7200,1,(1,.39,.10));aid.data.type='POINT';aid.data.shadow_soft_size=6
    for a in range(0,360,45):
        t=math.radians(a);n=Vector((math.cos(t),math.sin(t),0));p=Vector((*c,35))+n*97;basis=Matrix((Vector((-n.y,n.x,0)),n,Vector((0,0,1)))).transposed()
        box('reservoir_pylon_foot',p+Vector((0,0,2)),(17,17,4),'stone',basis);box('reservoir_pylon',p+Vector((0,0,15)),(14,14,30),'stone',basis);box('reservoir_pylon_crown',p+Vector((0,0,30.7)),(17,17,1.4),'steel',basis);box('pylon_cap_bronze_edge',p+Vector((0,0,31.7)),(17,17,.6),'cap_bronze',basis)
        tangent=Vector((-n.y,n.x,0));verts=[]
        # Sloped buttress shoulders stay outside the80m opening and inside the
        #110m outer reservation. They support, rather than fill, the chamber.
        levels=[(35,20,81,107),(40,18,89,107),(44,16,95,103.8),(55,14,97,103.8)]
        for z,w,inner,outer in levels:
            verts.extend(tuple(Vector((*c,z))+tangent*x+n*y) for y in [inner,outer] for x in [-w/2,w/2])
        faces=[(0,2,3,1),(12,13,15,14)]
        for layer in range(3):
            start=layer*4
            for i,j in [(0,1),(1,3),(3,2),(2,0)]:faces.append((start+i,start+j,start+j+4,start+i+4))
        if basis.determinant()<0:faces=[face[::-1] for face in faces]
        mesh('layered_pylon_buttress',verts,faces,'stone')
        for z,radial,width in [(39.8,103,18),(47.8,100.5,16),(54.5,100.5,14)]:
            box('buttress_shoulder_plate',Vector((*c,z))+n*radial,(width,6,.45),'cap_bronze',basis)
        for off in [-5.4,5.4]:
            beam('pylon_vertical_copper_strap',p+n*7.15+tangent*off+Vector((0,0,5)),p+n*7.15+tangent*off+Vector((0,0,29)),.55,'copper')
            for z in [9,24]:bolted_plate('pylon_strap_joint',p+n*7.5+tangent*off+Vector((0,0,z)),2.1,2.7,basis,n,'cap_bronze',.22)
        window(p+n*7.1+Vector((0,0,27)),2.5,2.4,n)
        for z in [4,25,29]:box('pylon_copper_band',p+Vector((0,0,z)),(15.4,15.4,1.2),'copper',basis)
        banner('reservoir_pylon_standard',p+n*7.2+Vector((0,0,17)),5.5,12,n)
        beam('floor_radial_rib',Vector((*c,36.1))+n*8,Vector((*c,36.1))+n*76,1.5,'steel',.35)
        basis=Matrix((Vector((-n.y,n.x,0)),n,Vector((0,0,1)))).transposed()
        box('inner_reinforcement_column',Vector((*c,45.25))+n*79.1,(2.5,1.5,18.5),'steel',basis)
        for z in [38,43,48,53]:box('inner_column_band',Vector((*c,z))+n*79.1,(2.8,1.7,.35),'copper',basis)
        beam('gallery_bracket',Vector((*c,43))+n*79.8,Vector((*c,46.7))+n*76.4,.7,'steel')
    for deg in range(0,360,45):
        angle=math.radians(deg+22.5);n=Vector((math.cos(angle),math.sin(angle),0));window(Vector((*c,42))+n*100.85,2.2,3.2,n)
    ring('floor_center_inlay',c,6.5,7,36.01,36.06,'copper',48)
    for radius in [9,12,16,32,55]:
        ring('floor_recess_channel',c,radius-.35,radius+.35,36.005,36.045,'edge',96)
        ring('floor_channel_bronze_lip',c,radius+.35,radius+.52,36.04,36.10,'copper',96)
    for i in range(16):
        a=i*math.tau/16;n=Vector((math.cos(a),math.sin(a),0));tangent=Vector((-n.y,n.x,0))
        for off in [-.8,.8]:beam('paired_floor_rib',Vector((*c,36.12))+n*16+tangent*off,Vector((*c,36.12))+n*74+tangent*off,.18,'copper',.16)
        for r in [19,40,62,72]:
            q=Vector((*c,36.1))+n*r;basis=Matrix((tangent,n,Vector((0,0,1)))).transposed();box('floor_rib_junction',q,(2.4,2,.16),'steel',basis)
            for off in [-.7,.7]:cylinder('floor_fastening',q+tangent*off,q+tangent*off+Vector((0,0,.12)),.19,'copper',6)
        q=Vector((*c,36.08))+n*4.6;box('hub_segment',q,(1.3,1.3,.16),'steel');cylinder('hub_fastener',q,q+Vector((0,0,.16)),.24,'copper',6)
    # Readable individual filament strands and motes, never a liquid surface plane.
    global PART
    old=PART;PART='AETHER'
    random.seed(177);nodes=[]
    for i in range(30):
        cx,cy=[(-29,-12),(20,19),(13,-30)][i%3];angle=random.random()*math.tau;r=8+random.random()*22;nodes.append(Vector((c[0]+cx+r*math.cos(angle),c[1]+cy+r*math.sin(angle),41.5+random.random()*4.8)))
    edges=set()
    for i,p in enumerate(nodes):
        for j in sorted((j for j in range(len(nodes)) if j!=i),key=lambda j:(nodes[j]-p).length)[:3 if i%3==0 else 2]:edges.add(tuple(sorted((i,j))))
    for k,(i,j) in enumerate(sorted(edges)):
        a,b=nodes[i],nodes[j];d=b-a;side=Vector((-d.y,d.x,0)).normalized();pts=[a+d*(n/48)+side*(1.5*math.sin(n/48*math.pi*3+k)*math.sin(n/48*math.pi)) for n in range(49)]
        ob=tube('branching_aether_'+str(k),pts,.045 if k%3 else .10,'aether_faint' if k%3 else 'aether',5,.03);ob['cluster_geometry']=True
        if k%3==0:
            start=pts[0];spark=cylinder('branch_flow_packet',start-Vector((0,0,.15)),start+Vector((0,0,.15)),.28,'aether_hot',6);spark['packet_route']=json.dumps([list(p) for p in pts]);spark['packet_phase']=(k*.173)%1;spark['packet_start']=list(start);spark['cluster_packet']=True
    for p in nodes:
        ob=cylinder('aether_junction',p-Vector((0,0,.25)),p+Vector((0,0,.25)),.8,'aether_hot',6);ob['cluster_geometry']=True
        for j in range(4):
            q=p+Vector((random.uniform(-2.5,2.5),random.uniform(-2.5,2.5),random.uniform(-.3,.3)));ob=cylinder('junction_satellite',q-Vector((0,0,.12)),q+Vector((0,0,.12)),.25,'aether',5);ob['cluster_geometry']=True
    for i in range(140):
        a=random.random()*math.tau;r=math.sqrt(random.random())*72;p=Vector((c[0]+r*math.cos(a),c[1]+r*math.sin(a),41.6+random.random()*4.8));ob=cylinder('amber_mote',p-Vector((0,0,.15)),p+Vector((0,0,.15)),(.65+random.random()*.25) if i%7==0 else (.25+random.random()*.30),'aether_hot' if i%7==0 else 'aether',5);ob['mote_phase']=random.random()*math.tau;ob['base_z']=p.z
    PART=old

def conduits_and_intake():
    global PART
    PART='INTAKE'
    route=[Vector(p) for p in CONTROL['proposed']['conduits']['centerline_world_xyz']];dir=(route[1]-route[0]);dir.z=0;dir.normalize();side=Vector((-dir.y,dir.x,0));up=Vector((0,0,1));basis=Matrix((side,dir,up)).transposed();anchor=Vector((-330,-230,82.0944))
    # Portal frame follows a hillside; actual feet raycast from the accepted terrain mesh.
    for s in [-1,1]:
        for along in [-20,30]:
            xy=anchor+side*s*40+dir*along;g=ground(xy.x,xy.y);foot=Vector((xy.x,xy.y,g));box('intake_rock_anchor',foot+up*.7,(7,7,1.4),'steel',basis)
            shoe_h=min(2.2,max(.6,anchor.z+30-g-1.8))
            rock_socket('portal_basalt_footing',foot,13,12,shoe_h,basis)
            top=anchor+side*s*40+up*28
            beam('intake_braced_leg',foot+up*1.2,top,3,'steel');beam('intake_copper_leg_strip',foot+up*1.2+dir*.3,top+dir*.3,.5,'copper')
            box('anchor_lower_bearing_plate',foot+up*(shoe_h+.25),(8.5,8.5,.5),'steel',basis)
            box('anchor_bronze_pressure_plate',foot+up*(shoe_h+.65),(7.5,7.5,.3),'cap_bronze',basis)
            for x in [-2.8,2.8]:
                for y in [-2.8,2.8]:
                    q=foot+side*x+dir*y+up*(shoe_h+.85);cylinder('anchor_stud_and_nut',q,q+up*.45,.42,'steel',6)
            # Stacked collars align to the leg itself, rather than floating at
            # a generic flat datum on the sloping rock.
            axis=(top-foot).normalized();length=(top-foot).length
            if axis.z>.15:
                for offset,w in [(1.6,7),(3.4,6)]:
                    distance=(shoe_h+offset)/axis.z
                    if distance<length*.8:
                        q=foot+axis*distance;rot=axis.to_track_quat('Z','Y').to_matrix();box('leg_bronze_clamp',q,(w,w,1.1),'cap_bronze',rot)
    #96m wide frame occupies70m depth, without a flattened foundation.
    beam('portal_upper_crossbeam',anchor-side*48+up*28.5,anchor+side*48+up*28.5,3,'steel')
    for s in [-1,1]:beam('portal_diagonal_brace',anchor+side*s*40+up*8,anchor+side*s*15+up*28,2,'steel')
    # An inset frame and separate inner braces give the portal its nested
    # machine/gantry hierarchy. All members remain outside the two feed bores.
    beam('portal_inner_header',anchor-side*34+dir*1.8+up*25.5,anchor+side*34+dir*1.8+up*25.5,2.4,'copper')
    for sign in [-1,1]:
        beam('portal_inner_upright',anchor+side*sign*32+dir*1.8+up*9,anchor+side*sign*32+dir*1.8+up*25.5,2.4,'steel')
        beam('portal_inner_diagonal',anchor+side*sign*31+dir*2.2+up*10,anchor+side*sign*18+dir*2.2+up*24.5,1.25,'copper')
        for x,z in [(32,24.5),(39,25),(32,10)]:bolted_plate('portal_layered_joint',anchor+side*sign*x+dir*3+up*z,6.8,5.6,basis,dir,'cap_bronze',.55)
    # Basalt cheek sockets and a drilled rear cradle establish a real rock interface.
    for sign in [-1,1]:
        xy=anchor+side*sign*32-dir*7;samples=[ground(*(xy+side*xx+dir*yy)[:2]) for xx in [-7,7] for yy in [-14,14]];z0=min(samples)-.4;h=anchor.z+26.8-z0
        if h>.3:rock_socket('intake_basalt_cheek',(xy.x,xy.y,z0),14,28,h,basis)
    xy=anchor-dir*30;samples=[ground(*(xy+side*xx+dir*yy)[:2]) for xx in [-40,0,40] for yy in [-4,4]];z0=min(samples)-.4;h=anchor.z+26.8-z0
    if h>.3:
        cradle=rock_socket('drilled_basalt_rear_cradle',(xy.x,xy.y,z0),80,8,h,basis)
        for sign in [-1,1]:
            port=Vector((-330,-230,102))+side*sign*6;cut=cylinder('rock_socket_bore',port-dir*40,port-dir*24,4.4,'steel',32)
            mod=cradle.modifiers.new('real_rock_feed_bore','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut;bpy.context.view_layer.objects.active=cradle;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
    body=box('intake_machine_housing',anchor-dir*13+up*19,(80,26,18),'steel',basis)
    outlet=Vector((-330,-230,102))
    for sign in [-1,1]:
        port=outlet+side*sign*6;cut=cylinder('machine_port_cutter',port-dir*28,port+dir*3,4.25,'steel',32)
        mod=body.modifiers.new('actual_feed_bore','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut;bpy.context.view_layer.objects.active=body;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
        tube('machine_outlet_flange',[port-dir*.6,port+dir*1.2],5.3,'copper',32,1.25)
        for j in range(8):
            a=j*math.tau/8;q=port+side*4.8*math.cos(a)+up*4.8*math.sin(a);cylinder('outlet_flange_bolt',q+dir*1.2,q+dir*1.6,.28,'steel',6)
    for sign in [-1,1]:
        beam('housing_edge_flange',anchor+side*sign*39+dir*.55+up*10,anchor+side*sign*39+dir*.55+up*28,1.4,'copper')
        beam('housing_diagonal_brace',anchor+side*sign*38+dir*.9+up*10.5,anchor+side*sign*23+dir*.9+up*23,1.6,'steel')
    for z in [10.6,27.3]:beam('housing_header_band',anchor-side*40+dir*.55+up*z,anchor+side*40+dir*.55+up*z,1.1,'copper')
    box('intake_service_deck',anchor-dir*13+up*28.15,(86,30,.3),'steel',basis)
    for sign in [-1,1]:
        a=anchor+side*sign*42-dir*28+up*29.5;b=anchor+side*sign*42+dir*2+up*29.5;beam('head_deck_rail',a,b,.4,'copper')
        for t in range(0,31,6):beam('head_deck_rail_post',anchor+side*sign*42+dir*(-28+t)+up*28.3,anchor+side*sign*42+dir*(-28+t)+up*29.5,.2,'steel')
    # Grounded service ladder stays inside the96x70 concept envelope.
    foot=anchor-side*41+dir*3;z0=ground(foot.x,foot.y);z1=anchor.z+28.3
    for sign in [-1,1]:beam('intake_ladder_rail',Vector((foot.x,foot.y,z0))+side*sign*1.2,Vector((foot.x,foot.y,z1))+side*sign*1.2,.22,'steel')
    for i in range(max(1,int((z1-z0)/.35))):
        z=z0+i*.35;beam('intake_ladder_rung',Vector((foot.x,foot.y,z))-side*1.2,Vector((foot.x,foot.y,z))+side*1.2,.16,'copper')
    banner('extraction_standard',anchor-side*19+dir*1+up*19,10,14,dir)
    for sign in [-1,1]:
        for side_offset in [15,40]:
            q=anchor+side*sign*side_offset+dir*1.7+up*26.5
            box('portal_bronze_gusset',q,(5,.7,5),'copper',basis)
            for xx in [-1.5,1.5]:
                for zz in [-1.5,1.5]:
                    bolt=q+side*xx+up*zz;cylinder('portal_gusset_bolt',bolt+dir*.4,bolt+dir*.8,.3,'steel',6)
    practical('extraction_power_sampling_aid',anchor+dir*20+up*24,anchor+up*15,7000,12)
    PART='CONDUITS'
    for sign in [-1,1]:
        pts=[]
        for i,p in enumerate(route):
            tangent=route[min(i+1,len(route)-1)]-route[max(0,i-1)];tangent.z=0;tangent.normalize();n=Vector((-tangent.y,tangent.x,0));pts.append(p+n*(sign*6))
        # Continue each separate pipe through its real penetration into the chamber.
        n=(route[-1]-Vector((-600,-700,53)));n.z=0;n.normalize();pts.append(pts[-1]-n*35+Vector((0,0,-3)))
        end_direction=(pts[-1]-pts[-2]).normalized();tube('reinforced_inlet_end_collar', [pts[-1]-end_direction*.8,pts[-1]+end_direction*.3],4.6,'copper',24,1.)
        ob=tube('reinforced_conduit_'+str(sign),pts,4,'steel',24);ob['route_points']=json.dumps([list(p) for p in pts]);ob['outer_diameter']=8
        # Banded pipe segments and dark/gold exposed channel along the upper crown.
        for i,(a,b) in enumerate(zip(pts[:-1],pts[1:])):
            dist=(b-a).length;d=(b-a).normalized()
            for j in range(max(2,int(dist/12))):
                p=a+(b-a)*((j+.5)/max(2,int(dist/12)));cylinder('conduit_collar',p-d*.75,p+d*.75,4.3,'copper',24)
            beam('power_inspection_channel',a+up*4.03,b+up*4.03,.18,'aether')
        old=globals()['PART'];globals()['PART']='AETHER'
        for j in range(9):
            ob=cylinder('conduit_power_packet',pts[0],pts[0]+up*.4,.4,'aether',6);ob['packet_route']=json.dumps([list(p+up*4.2) for p in pts]);ob['packet_phase']=j/9;ob['packet_base_vertices']=json.dumps([list(v.co) for v in ob.data.vertices]);ob['packet_start']=list(pts[0]+up*.2)
        globals()['PART']=old
    # Full cross-pair trestles: columns terminate on actual saved-mesh ground.
    PART='TRESTLES'
    for i,(a,b) in enumerate(zip(route[:-1],route[1:])):
        steps=max(1,int((b-a).length/42))
        for j in range(steps):
            p=a+(b-a)*((j+.35)/steps);d=(b-a).normalized();horizontal=Vector((d.x,d.y,0)).normalized();n=Vector((-horizontal.y,horizontal.x,0));feet=[]
            for sign in [-1,1]:
                xy=p+n*sign*13;g=ground(xy.x,xy.y);f=Vector((xy.x,xy.y,g));top=Vector((xy.x,xy.y,p.z-4));feet.append((f,top))
                box('trestle_ground_shoe',f+up*.35,(5,5,.7),'stone');beam('trestle_column',f+up*.35,top,1.4,'steel')
                # Contact shoes remain actual stone volumes within FV_TRESTLES.
            beam('trestle_crosshead',feet[0][1],feet[1][1],1.3,'steel');beam('trestle_diagonal',feet[0][0]+up*.8,feet[1][1],.8,'copper');beam('trestle_diagonal',feet[1][0]+up*.8,feet[0][1],.8,'copper')

def courtyard():
    # Separate paved forecourts expose existing ash between routes/buildings.
    patches=[(40,340,220,260),(260,400,210,230),(260,200,210,200),(70,80,180,190),(480,80,230,140),(470,220,260,340)]
    routes=[[(360,0),(360,280)],[(0,350),(40,350),(70,320),(300,320)]]
    def route_distance(x,y):
        q=Vector((x,y));best=1e9
        for route in routes:
            for start,end in zip(route[:-1],route[1:]):
                a=Vector(start);d=Vector(end)-a;t=max(0,min(1,(q-a).dot(d)/d.length_squared));best=min(best,(q-a-d*t).length)
        return best
    def dressable(x,y):
        if route_distance(x,y)<18:return False
        if (Vector((x,y))-Vector((600,350))).length<115:return False
        for b in CONTROL['proposed']['buildings']:
            xx,yy,w,d=b['xywh']
            if xx-4<x<xx+w+4 and yy-4<y<yy+d+4:return False
            if abs(x-(xx+w/2))<15 and yy-60<y<yy+4:return False
        return True
    for x,y,w,d in patches:
        box('textured_forecourt_paving',point(x+w/2,y+d/2,.003),(w,d,.006),'court')
        for xx in range(x+5,x+w-4,10):
            for yy in [y,y+d]:
                if dressable(xx,yy):box('forecourt_edge_curb',point(xx,yy,.2),(8,1.1,.4),'stone')
        for yy in range(y+5,y+d-4,10):
            for xx in [x,x+w]:
                if dressable(xx,yy):box('forecourt_edge_curb',point(xx,yy,.2),(1.1,8,.4),'stone')
    box('service_yard_paving',point(360,315,.06),(160,150,.12),'paver')
    box('south_road_paving',point(360,120,.06),(24,240,.12),'paver')
    path=[Vector((0,350)),Vector((40,350)),Vector((70,320)),Vector((260,320)),Vector((280,320))];edges=[[],[]]
    for i,p in enumerate(path):
        ds=[]
        if i:ds.append((p-path[i-1]).normalized())
        if i+1<len(path):ds.append((path[i+1]-p).normalized())
        normals=[Vector((-d.y,d.x)) for d in ds];n=sum(normals,Vector((0,0))).normalized();offset=n*(12/n.dot(normals[0]))
        for j,sgn in enumerate([-1,1]):edges[j].append(p+offset*sgn)
    polygon=edges[0]+edges[1][::-1];verts=[point(p.x,p.y,z) for z in [0,.12] for p in polygon];n=len(polygon)
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh('west_road_paving',verts,faces,'paver')
    for x in range(290,440,12):
        for y in [246,384]:
            if y==246 and x+5>=348 and x-5<=372:continue
            box('yard_curb',point(x,y,.35),(10,1,.7),'stone')
    for y in range(252,384,12):
        for x in [280,440]:
            if x==280 and 303<=y<=337:continue
            box('yard_side_curb',point(x,y,.35),(1,10,.7),'stone')
    for x in [347,373]:box('south_road_edge',point(x,120,.1),(1,239,.2),'edge')
    for x,y in [(285,248),(430,248),(285,380),(430,380),(346,100),(374,100),(255,305),(35,365)]:
        p=Vector(point(x,y,0));cylinder('yard_lamp_post',p,p+Vector((0,0,7)),.25,'steel',8);box('yard_lamp',p+Vector((0,0,7)),(1,1,1.5),'window');box('yard_lamp_cap',p+Vector((0,0,7.9)),(1.5,1.5,.25),'steel');practical('yard_practical',p+Vector((0,0,7.2)),p,1600,2)
    random.seed(52)
    for x,y in [(290,365),(420,365),(95,215),(218,215),(530,205),(620,205)]:
        for i in range(3):
            c=Vector(point(x+i*3.5,y,1.5));box('service_crate',c,(3,3,3),'copper');beam('crate_x_brace',c+Vector((-1.4,-1.52,-1.4)),c+Vector((1.4,-1.52,1.4)),.2,'steel')

    for x,y in [(130,230),(155,230),(200,235),(520,215),(570,215)]:
        c=Vector(point(x,y,3.75));box('reinforced_supply_crate',c,(8,8,7.5),'crate')
        for sign in [-1,1]:
            beam('crate_reinforcement',c+Vector((sign*3.8,-4.05,-3.7)),c+Vector((-sign*3.8,-4.05,3.7)),.3,'copper')
    for x,y in [(50,580),(110,215),(225,220),(500,195),(650,200)]:
        for j in range(4):
            xx=x+(j%2)*2.2;yy=y+(j//2)*2.2
            if not dressable(xx,yy):continue
            p=Vector(point(xx,yy,0));cylinder('loading_barrel',p,p+Vector((0,0,2.2)),.85,'crate',12)
            for z in [.25,1.95]:ring('barrel_steel_hoop',p[:2],.81,.9,p.z+z,p.z+z+.14,'steel',12)
    for x,y in [(25,90),(35,170),(265,120),(280,160),(730,180),(725,210),(720,520),(650,610),(480,610),(25,580),(35,610),(250,600)]:
        for j in range(3):
            xx=x+j*2.2;yy=y+(j%2)*2
            if dressable(xx,yy):rock_socket('ash_bed_basalt_rubble',point(xx,yy,0),2.2,1.7,.8+j*.15,Matrix.Identity(3))

def bridgeheads():
    for name,pad in CONTROL['fixed_site']['bridge_landings'].items():
        p=[Vector((*v,35)) for v in pad['corners_world_xy']];across=(p[3]-p[0]).normalized();inland=(p[1]-p[0]).normalized();origin=(p[0]+p[3])/2
        global PART;PART='GATE_'+name.upper();arch_gate(name+'_bridgehead',origin+inland*12,across,inland);PART='BRIDGE_'+name.upper()
        basis=Matrix((across,inland,Vector((0,0,1)))).transposed()
        for i in range(20):
            q=origin+inland*(-46.5+i*3);box('local_bridge_deck',q-Vector((0,0,.45)),(22,3,.9),'steel',basis)
            for sign in [-1,1]:
                r=q+across*sign*10.5;beam('bridge_rail_post',r,r+Vector((0,0,2.5)),.3,'steel')
        for sign in [-1,1]:
            for z in [1,2.4]:beam('bridge_rail',origin-inland*48+across*sign*10.5+Vector((0,0,z)),origin+inland*12+across*sign*10.5+Vector((0,0,z)),.3,'copper')
        # Preserve the18m traffic deck and an unobstructed short approach through pad.
        box('pad_approach_deck',origin+inland*36+Vector((0,0,.004)),(18,48,.008),'lining',basis)

def build():
    global COL,PART,GROUND
    with bpy.data.libraries.load(str(HERE.parent/'terrain/main_island.blend'),link=True) as (src,dst):dst.objects=['main_island_closed_terrain']
    land=dst.objects[0];bpy.context.scene.collection.objects.link(land);bpy.context.view_layer.update();GROUND=BVHTree.FromObject(land,bpy.context.evaluated_depsgraph_get())
    COL=bpy.data.collections.new('FIRE_VEINHOLD');bpy.context.scene.collection.children.link(COL);materials()
    print('Modeling keep and supporting buildings',flush=True)
    PART='KEEP';keep()
    for b in CONTROL['proposed']['buildings'][1:]:
        PART=b['id'];roof_house(b['name'].replace(' ','_'),b['xywh'],b['height'])
        if b['id']=='D':
            for x in [550,570]:
                cylinder('workshop_stack',point(x,158,9.5),point(x,158,17.5),2,'steel',12)
                ring('workshop_stack_cap',point(x,158,0)[:2],1.6,2.4,52.5,53,'copper',12)
    print('Modeling perimeter and open reservoir',flush=True)
    PART='WALLS';walls();PART='RESERVOIR';reservoir()
    print('Fitting conduits and bridgeheads',flush=True)
    PART='EXTRACTION';conduits_and_intake();PART='YARD';courtyard();bridgeheads()
    print('Joining static components',flush=True)
    bpy.data.objects.remove(land,do_unlink=True)
    # Join static objects by semantic component, retaining material slots/metric UVs.
    for component in sorted({o['component'] for o in COL.objects} - {'AETHER'}):
        objects=[o for o in COL.objects if o['component']==component and o.type=='MESH']
        for o in objects:
            if len(o.modifiers):
                bpy.context.view_layer.objects.active=o
                for mod in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.ops.object.select_all(action='DESELECT')
        for o in objects:o.select_set(True)
        bpy.context.view_layer.objects.active=objects[0];bpy.ops.object.join();o=bpy.context.object;o.name='FV_'+component;o['component']=component
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
