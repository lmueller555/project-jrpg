"""Read-only measurements of the actual saved assembly and damaged controls."""
from pathlib import Path
import sys,json,math,argparse
import bpy,bmesh
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from asset_contract import sha,check_source
from fortress_scene import CFG,CONTROL,pad_frame,phase
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--negative',choices=['filled_reservoir','blocked_gate','lifted_supports','moved_reservoir','swapped_bridgeheads','plugged_intake','approach_rock','cropped_heraldry','occluded_gate_camera','deck_gap','filled_keep_porch','cropped_anchor_camera']);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);source_sha=check_source();source=HERE/'fortress_assembly.blend';before=sha(source);s=bpy.context.scene;assert s['candidate_id']==CFG['candidate_id']
def obj(name):return s.objects['FV_'+name]
def verts(ob):return [ob.matrix_world@v.co for v in ob.data.vertices]
def tree(ob):
    return BVHTree.FromPolygons(verts(ob),[tuple(f.vertices) for f in ob.data.polygons])
def add_block(ob,center,scale):
    bm=bmesh.new();bm.from_mesh(ob.data);v=bmesh.ops.create_cube(bm,size=1)['verts']
    for q in v:q.co=Vector(center)+Vector((q.co.x*scale[0],q.co.y*scale[1],q.co.z*scale[2]))
    bm.to_mesh(ob.data);bm.free()
if a.negative=='filled_keep_porch':add_block(obj('KEEP'),(-855,-584,50),(12,4,14))
elif a.negative=='filled_reservoir':add_block(obj('RESERVOIR'),(-600,-700,48),(155,155,2))
elif a.negative=='blocked_gate':
    o,u,v=pad_frame('Merovar');add_block(obj('GATE_MEROVAR'),o+v*30+Vector((0,0,4)),(4,4,6))
elif a.negative=='plugged_intake':
    route=CONTROL['proposed']['conduits']['centerline_world_xyz'];d=Vector(route[1])-Vector(route[0]);d.z=0;d.normalize();side=Vector((-d.y,d.x,0));add_block(obj('INTAKE'),Vector((-330,-230,102))-side*6-d*5,(4,4,4))
elif a.negative=='approach_rock':
    o,u,v=pad_frame('Damar');bm=bmesh.new();bmesh.ops.create_cube(bm,size=4);data=bpy.data.meshes.new('deliberate_approach_rock');bm.to_mesh(data);bm.free();block=bpy.data.objects.new('deliberate_approach_rock',data);s.collection.objects.link(block);block.location=o-v*10+Vector((0,0,2))
elif a.negative=='deck_gap':
    o,u,v=pad_frame('Damar');ob=obj('BRIDGE_DAMAR');bm=bmesh.new();bm.from_mesh(ob.data);faces=[f for f in bm.faces if all(8.99<=(ob.matrix_world@q.co-o).dot(v)<=12.01 for q in f.verts)];assert faces,'Deck-gap control needs an actual bridge segment';bmesh.ops.delete(bm,geom=faces,context='FACES');bm.to_mesh(ob.data);bm.free()
elif a.negative=='lifted_supports':obj('TRESTLES').location.z+=2
elif a.negative=='moved_reservoir':obj('RESERVOIR').location.x+=2
elif a.negative=='swapped_bridgeheads':
    frames=[]
    for name in ['Merovar','Damar']:
        o,u,v=pad_frame(name);frame=Matrix((u,v,Vector((0,0,1)))).transposed().to_4x4();frame.translation=o;frames.append(frame)
    ma=obj('GATE_MEROVAR').matrix_world.copy();mb=obj('GATE_DAMAR').matrix_world.copy();obj('GATE_MEROVAR').matrix_world=frames[1]@frames[0].inverted()@ma;obj('GATE_DAMAR').matrix_world=frames[0]@frames[1].inverted()@mb
bpy.context.view_layer.update();report={'candidate_id':CFG['candidate_id'],'source_freeze_sha256':source_sha,'blend_sha256':before,'dimensions':{},'gate_clearance':{},'support_contacts':[],'negative':a.negative}
# Explicit independent dimensions and anchors from the approved controls.
for name,expected in {'KEEP':(-920,-790,-600,-480,35,105),'B1':(-1130,-970,-580,-510,35,57),'B2':(-1130,-970,-690,-620,35,57),'C':(-1110,-950,-940,-850,35,53),'D':(-720,-550,-960,-870,35,53),'RESERVOIR':(-710,-490,-810,-590,35,67)}.items():
    points=verts(obj(name));bounds=tuple(k for i in range(3) for k in [min(v[i] for v in points),max(v[i] for v in points)])
    exp=(expected[0],expected[1],expected[2],expected[3],expected[4],expected[5]);report['dimensions'][name]={'actual':bounds,'expected':exp}
    assert max(abs(x-y) for x,y in zip(bounds,exp))<=.05,(name,'structural bounds',bounds,exp)
# Probe actual outer crown corner lugs, outside the adjacent pitched roof.
keep_tree=tree(obj('KEEP'));turrets=[]
for xx in [-54,54]:
    for yy in [-35,49]:
        x=-855+xx+(9 if xx>0 else -9);y=-540+yy+(9 if yy>0 else -9);expected=105 if yy>0 else 67
        hit=keep_tree.ray_cast(Vector((x,y,160)),Vector((0,0,-1)),200)[0];assert hit and abs(hit.z-expected)<.05,('keep turret crown',x,y,hit);turrets.append([x,y,float(hit.z)])
report['keep_turret_crowns']=turrets
entry=keep_tree.ray_cast(Vector((-855,-600,50)),Vector((0,1,0)),40)[0]
assert entry and -579<=entry.y<=-577,('keep entry recess',entry)
report['keep_entry_recess']={'first_surface':list(entry),'front_facade_y':-585,'depth_m':float(entry.y+585),'scope':'closed exterior porch, not an interior room'}
basin=tree(obj('RESERVOIR'));floor=[];opening=[]
for deg in range(5,360,15):
    r=55;t=math.radians(deg);hit=basin.ray_cast(Vector((-600+r*math.cos(t),-700+r*math.sin(t),50)),Vector((0,0,-1)),20)[0]
    assert hit and 35.99<=hit.z<=36.3,('reservoir open interior/floor',deg,hit);floor.append(float(hit.z))
    # At40m, unobstructed interior extends80m to the actual containment wall.
    h=basin.ray_cast(Vector((-600,-700,54.9)),Vector((math.cos(t),math.sin(t),0)),150)[0]
    # The160m rim opening is surveyed above fitted columns/galleries and
    # outside the two real inlet penetrations, not as an empty collision cylinder.
    if not 52<=deg<=68:
        assert h;distance=(h-Vector((-600,-700,54.9))).length;assert 79.9<=distance<=80.05,('reservoir inner diameter',deg,distance);opening.append(distance)
    for z in [37,40,45,47]:
        hit=basin.ray_cast(Vector((-600,-700,z)),Vector((math.cos(t),math.sin(t),0)),150)[0];assert hit and (hit-Vector((-600,-700,z))).length>=74,('service fittings invade central field',deg,z,hit)
report['reservoir']={'floor_samples':floor,'inner_wall_radii':opening,'rim_z':55,'pylon_top':67}
# Bridgehead footprints are measured in each real pad frame, never as world AABBs.
for name in ['Merovar','Damar']:
    o,u,v=pad_frame(name);ob=obj('GATE_'+name.upper());points=verts(ob);across=[(q-o).dot(u) for q in points];inland=[(q-o).dot(v) for q in points];zs=[q.z for q in points]
    bounds=[min(across),max(across),min(inland),max(inland),min(zs),max(zs)];expected=[-22,22,12,48,35,67]
    assert max(abs(x-y) for x,y in zip(bounds,expected))<.05,('bridgehead actual pad fit',name,bounds)
    deck=tree(obj('BRIDGE_'+name.upper()))
    for x in [-8.9,0,8.9]:
        for y in [-47.9,-40,-25,-12,0,9.1,10.6,11,11.9,12.1,20,30,40,47.9,59.9]:
            hit=deck.ray_cast(o+u*x+v*y+Vector((0,0,20)),Vector((0,0,-1)),30)[0];assert hit and abs(hit.z-35)<.01,('local deck gap/datum',name,x,y,hit)
    gate=tree(ob);samples=0
    for x in [-8.95,-6,-3,0,3,6,8.95]:
        for z in [.05,1,2,3,4,5,6,7,7.95]:
            hit=gate.ray_cast(o+u*x+Vector((0,0,z)),v,61)[0];assert hit is None,('18x8 traffic prism blocked',name,x,z,hit);samples+=1
    report['gate_clearance'][name]={'pad_bounds':bounds,'clear_width':18,'clear_height':8,'unobstructed_rays':samples}
# Compound24m passages are independent of bridgeheads.
wall=tree(obj('WALLS'))
for name,o,u,v in [('south',Vector((-840,-1050,35)),Vector((1,0,0)),Vector((0,1,0))),('west',Vector((-1200,-700,35)),Vector((0,-1,0)),Vector((1,0,0)))]:
    for x in [-11.95,-8,-4,0,4,8,11.95]:
        for z in [.05,2,4,6,7.95]:assert wall.ray_cast(o-v*.1+u*x+Vector((0,0,z)),v,16.2)[0] is None,('24m compound gate blocked',name,x,z)
    report['gate_clearance'][name]={'clear_width':24,'clear_height':8}
# Internal24m service routes remain clear of lamps, curbs and dressing.
yard=tree(obj('YARD'));routes=[[(360,0),(360,240),(360,280)],[(0,350),(40,350),(70,320),(260,320),(300,320)]];route_samples=0
for route in routes:
    for p0,p1 in zip(route[:-1],route[1:]):
        p0=Vector((p0[0]-1200,p0[1]-1050,35));p1=Vector((p1[0]-1200,p1[1]-1050,35));direction=(p1-p0).normalized();side=Vector((-direction.y,direction.x,0))
        for offset in [-11.9,-6,0,6,11.9]:
            for z in [.25,1,2,4]:
                hit=yard.ray_cast(p0+side*offset+Vector((0,0,z)),direction,(p1-p0).length)[0];assert hit is None,('service route blocked by dressing',list(p0),list(p1),offset,z,hit);route_samples+=1
report['service_routes']={'clear_width':24,'unobstructed_rays':route_samples,'scope':'visual/service envelope; no gameplay collider'}
report['sections']={'reservoir_diameter':[],'gate_arch':[]}
for i in range(221):
    x=-709.99+i*219.98/220;h=basin.ray_cast(Vector((x,-700,150)),Vector((0,0,-1)),160)[0]
    report['sections']['reservoir_diameter'].append({'x':i*219.98/220,'top_z':float(h.z) if h else None})
o,u,v=pad_frame('Merovar');gate=tree(obj('GATE_MEROVAR'))
for i in range(221):
    x=-21.99+i*43.98/220;q=o+u*x+v*30;top=gate.ray_cast(q+Vector((0,0,70)),Vector((0,0,-1)),80)[0];ceiling=gate.ray_cast(q+Vector((0,0,.01)),Vector((0,0,1)),80)[0]
    report['sections']['gate_arch'].append({'x':x,'top_z':float(top.z) if top else None,'ceiling_z':float(ceiling.z) if ceiling else None})
# Footing contact comes from each connected stone shoe in the actual trestle mesh.
terrain=s.objects['main_island_closed_terrain'];land=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());ob=obj('TRESTLES');points=verts(ob);faces=[f for f in ob.data.polygons if ob.data.materials[f.material_index].name.startswith('fv_stone')];adj={}
for f in faces:
    for i in f.vertices:adj.setdefault(i,set()).update(f.vertices)
seen=set();groups=[]
for i in adj:
    if i in seen:continue
    todo=[i];ids=set()
    while todo:
        q=todo.pop()
        if q in ids:continue
        ids.add(q);todo.extend(adj[q]-ids)
    seen.update(ids);groups.append(ids)
assert len(groups)>=16,('missing trestle ground shoes',len(groups))
for ids in groups:
    vs=[points[i] for i in ids];x=(min(q.x for q in vs)+max(q.x for q in vs))/2;y=(min(q.y for q in vs)+max(q.y for q in vs))/2;bottom=min(q.z for q in vs)
    g=land.ray_cast(Vector((x,y,1500)),Vector((0,0,-1)),1700)[0];assert g and abs(g.z-bottom)<=.15,('support not grounded',x,y,bottom,g)
    report['support_contacts'].append({'xy':[x,y],'actual_bottom_z':bottom,'saved_terrain_z':float(g.z)})
from assembly_checks import approach_intrusions,camera_checks
assert terrain.matrix_world==Matrix.Identity(4),'Cached terrain BVH requires the pinned identity transform'
report['assembled_approaches']=approach_intrusions(s,{terrain.name:land})
assert {v['name'] for v in json.loads(s['dressing_exclusions'])}==set(CFG['assembly_dressing_exclusions'])
assert not(set(CFG['assembly_dressing_exclusions'])&set(s.objects.keys()))
report['assembly_dressing_exclusions']=json.loads(s['dressing_exclusions'])
overrides={}
if a.negative=='cropped_heraldry':overrides['heraldry']={'position':[-855,-625,69],'target':[-855,-585,69],'lens':48}
if a.negative=='occluded_gate_camera':overrides['compound']={'position':[-840,-1110,38],'target':[-840,-1040,48],'lens':28}
if a.negative=='cropped_anchor_camera':overrides['anchor']={'position':[-440,-220,115],'target':[-370,-224,89],'lens':38}
report['inspection_cameras']=camera_checks(s,overrides,ground_tree=land)
# Prototype96x70 portal-local envelope and frame maximum relative to the82.0944 anchor.
route=CONTROL['proposed']['conduits']['centerline_world_xyz'];d=Vector(route[1])-Vector(route[0]);d.z=0;d.normalize();u=Vector((-d.y,d.x,0));origin=Vector((-330,-230,82.0944));vs=verts(obj('INTAKE'))
width=[(p-origin).dot(u) for p in vs];depth=[(p-origin).dot(d) for p in vs]
assert max(width)-min(width)<=96.05 and max(depth)-min(depth)<=70.05,('intake envelope',min(width),max(width),min(depth),max(depth))
assert abs(max(p.z for p in vs)-112.0944)<.05,('intake frame top',max(p.z for p in vs))
intake_tree=tree(obj('INTAKE'));bore_samples=0
for sign in [-1,1]:
    port=Vector((-330,-230,102))+u*sign*6
    for lateral,vertical in [(0,0),(-2,0),(2,0),(0,-2),(0,2)]:
        start=port+d*4+u*lateral+Vector((0,0,vertical));hit=intake_tree.ray_cast(start,-d,33)[0];assert hit is None,('intake feed bore blocked',sign,lateral,vertical,hit);bore_samples+=1
report['intake_bore_samples']=bore_samples
report['intake']={'width':max(width)-min(width),'depth':max(depth)-min(depth),'top':max(p.z for p in vs)}
# Consistent global moon, constant windows and deterministic operation closure.
moon=s.world.node_tree.nodes['fixed_world_moon_direction'].inputs[1].default_value;expected=Vector((math.sin(math.radians(120))*math.cos(math.radians(15)),math.cos(math.radians(120))*math.cos(math.radians(15)),math.sin(math.radians(15))))
assert (Vector(moon)-expected).length<1e-6
states=[]
for t in [0,.5,1,1.5,2,2.5,3,3.5,4]:
    phase(t,True);w=bpy.data.materials['fv_window'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value;r=bpy.data.materials['fv_warning'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value;assert w==2 and r==(3 if int((t%4)*2)%2 else 0)
    aids=[ob for ob in s.objects if 'warning_power' in ob];assert aids,'Missing warning sampling aids'
    assert all(ob.data.energy==(ob['warning_power'] if r else 0) for ob in aids),'Warning light/emission state differs'
    chamber=[v.z for ob in s.objects if ob.type=='MESH' and (ob.get('cluster_geometry') or ob.get('cluster_packet') or 'mote_phase' in ob) for v in verts(ob)]
    assert 40.99<=min(chamber)<=max(chamber)<=47.01,('suspended chamber aether elevation',t,min(chamber),max(chamber))
    states.append({'seconds':t,'window':w,'warning':r,'chamber_aether_z_bounds':[min(chamber),max(chamber)],'warning_sampling_aids':len(aids),'warning_total_watts':sum(ob.data.energy for ob in aids)})
phase(0,True);first={o.name:list(v for row in o.matrix_world for v in row) for o in s.objects if o.get('component')=='AETHER'};phase(4,True);last={o.name:list(v for row in o.matrix_world for v in row) for o in s.objects if o.get('component')=='AETHER'};assert first==last
report['operation']={'states':states,'four_second_geometry_closure':True}
triangles=added=0
for ob in s.objects:
    if ob.type!='MESH' or ob.hide_render or any(c.hide_render for c in ob.users_collection):continue
    data=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();data.calc_loop_triangles();n=len(data.loop_triangles);triangles+=n;added+=n if ob.get('component') else 0;ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
texture_bytes=sum(i.size[0]*i.size[1]*4 for i in bpy.data.images if i.type=='IMAGE' and i.users)
assert triangles<=CFG['budgets']['assembly_triangles'] and added<=CFG['budgets']['added_triangles'],('geometry budget',triangles,added)
assert texture_bytes<=CFG['budgets']['decoded_texture_bytes'],('texture budget',texture_bytes)
baseline=json.loads((HERE.parents[6]/'docs/reviews/fire_veinhold_main_island/scene_inspection.json').read_text());added_texture_bytes=max(0,texture_bytes-baseline['decoded_texture_bytes']);assert added_texture_bytes<=CFG['budgets']['added_texture_bytes'];report['added_decoded_texture_bytes']=added_texture_bytes
report.update({'pass':True,'assembly_triangles':triangles,'added_triangles':added,'decoded_texture_bytes':texture_bytes,'linked_libraries':[{'path':bpy.path.abspath(l.filepath),'sha256':sha(bpy.path.abspath(l.filepath))} for l in bpy.data.libraries],'source_unchanged':sha(source)==before})
assert report['source_unchanged'];a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:report[k] for k in ['pass','candidate_id','assembly_triangles','added_triangles','decoded_texture_bytes']},indent=2))
