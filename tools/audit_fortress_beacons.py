"""Read-only actual-mesh checks for the four corner beacon mounts.

A filled-crown control must fail the same ray test. This supplements native
visual review; visible geometry alone does not certify a readable alarm.
"""
from pathlib import Path
import argparse,json,subprocess,sys
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'assets/source/cinematics/fire_veinhold/environment/main_island/fortress_reservoir'
sys.path.insert(0,str(SOURCE))
from asset_contract import check_source,sha,config
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--negative',choices=['buried_warning_lens','coincident_platform_cap']);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
source=check_source();blend=SOURCE/'fortress_assembly.blend';before=sha(blend)
control=json.loads((SOURCE/'reference/construction_controls_R1.json').read_text());x,y,w,h=control['fixed_site']['world_xywh'];grade=control['fixed_site']['grade_z'];tower=control['proposed']['corner_towers'];radius=tower['footprint_width']/2
corners=[Vector((xx,yy,grade)) for xx in [x+radius,x+w-radius] for yy in [y+radius,y+h-radius]]
ob=bpy.context.scene.objects['FV_WALLS']
if a.negative:
    bm=bmesh.new();bm.from_mesh(ob.data)
    if a.negative=='buried_warning_lens':
        v=bmesh.ops.create_cube(bm,size=1)['verts'];center=corners[0]+Vector((0,0,29))
        for q in v:q.co=ob.matrix_world.inverted()@(center+Vector((q.co.x*9,q.co.y*9,q.co.z*4)))
    else:
        v=bmesh.ops.create_circle(bm,cap_ends=True,cap_tris=False,segments=8,radius=12.45)['verts']
        for q in v:q.co=ob.matrix_world.inverted()@(corners[0]+Vector((q.co.x,q.co.y,27)))
    for f in bm.faces:
        if all(q in v for q in f.verts):f.material_index=next(i for i,m in enumerate(ob.data.materials) if m.name=='fv_stone')
    bm.to_mesh(ob.data);bm.free()
points=[ob.matrix_world@v.co for v in ob.data.vertices];faces=[tuple(f.vertices) for f in ob.data.polygons];tree=BVHTree.FromPolygons(points,faces)
warning={i for f in ob.data.polygons if ob.data.materials[f.material_index].name=='fv_warning' for i in f.vertices};adj={i:set() for i in warning}
for f in ob.data.polygons:
    if ob.data.materials[f.material_index].name=='fv_warning':
        for i in f.vertices:adj[i].update(f.vertices)
seen=set();groups=[]
for i in sorted(warning):
    if i in seen:continue
    stack=[i];ids=set()
    while stack:
        j=stack.pop()
        if j in ids:continue
        ids.add(j);stack.extend(adj[j]-ids)
    seen|=ids;groups.append([points[j] for j in ids])
# The walls also contain the compound-gate beacons. Select only the four
# approved corner mounts; retain the exact five-face requirement per corner.
groups=[g for g in groups if any(((sum(g,Vector())/len(g))-c).to_2d().length<radius for c in corners)]
assert len(groups)==tower['count']*5,('Missing corner warning glass faces',len(groups))
result={'candidate_id':config()['candidate_id'],'source_freeze_sha256':source,'blend_sha256':before,'audit_script_sha256':sha(__file__),'corners':[]}
for corner in corners:
    glass=[g for g in groups if ((sum(g,Vector())/len(g))-corner).to_2d().length<radius]
    assert len(glass)==5,('Incomplete corner glass',list(corner),len(glass))
    samples=[]
    for g in glass:
        center=sum(g,Vector())/len(g);normal=Vector((center.x-corner.x,center.y-corner.y,0))
        normal=Vector((0,0,1)) if normal.length<.1 else normal.normalized()
        hit,_,index,_=tree.ray_cast(center+normal*30,-normal,31)
        material=ob.data.materials[ob.data.polygons[index].material_index].name if hit is not None else None
        assert hit is not None and material=='fv_warning' and (hit-center).length<.15,('beacon glass core occluded',list(corner),list(center),material,list(hit) if hit else None)
        samples.append({'glass_center':list(center),'first_hit':list(hit),'material':material,'outward_normal':list(normal)})
    nearby=[v for v in points if (v-corner).to_2d().length<=radius+.01]
    top=max(v.z for v in nearby)-grade
    assert abs(top-tower['height'])<=.05,('Corner tower height',top,tower['height'])
    platforms=[]
    for n in [Vector((1,0,0)),Vector((-1,0,0)),Vector((0,1,0)),Vector((0,-1,0))]:
        hit=tree.ray_cast(corner+n*7+Vector((0,0,80)),Vector((0,0,-1)),90)[0]
        assert hit is not None and abs(hit.z-grade-27)<=.05,('Corner mounting platform',list(corner),list(hit) if hit else None)
        platforms.append(float(hit.z-grade))
    caps=[]
    for face in ob.data.polygons:
        vertices=[points[i] for i in face.vertices]
        if max(abs(v.z-grade-27) for v in vertices)<.002 and all((v-corner).to_2d().length<radius+.01 for v in vertices):
            caps.append({'material':ob.data.materials[face.material_index].name,'height_m':sum(v.z-grade for v in vertices)/len(vertices),'vertices':len(vertices)})
    assert len(caps)==1 and caps[0]['material']=='fv_copper',('corner platform coincident caps',list(corner),caps)
    side_bottom=min(v.z for g in glass if (sum(g,Vector())/len(g)-corner).to_2d().length>.1 for v in g)-grade
    assert side_bottom-max(platforms)>.25,('Corner glass buried in platform',side_bottom,platforms)
    result['corners'].append({'center_xy':list(corner)[:2],'tower_top_m':top,'platform_tops_m':platforms,'side_glass_bottom_m':side_bottom,'clear_core_rays':samples,'platform_cap_faces':caps})
assert not a.negative,'Damaged crown control unexpectedly passed'
result['negative_controls']=[]
for defect,expected in [('buried_warning_lens','beacon glass core occluded'),('coincident_platform_cap','corner platform coincident caps')]:
    command=[bpy.app.binary_path,'-b','-t','2','--python-exit-code','1',str(blend),'--python',str(Path(__file__).resolve()),'--','--negative',defect,'--output',str(a.output.with_name(a.output.stem+'.'+defect+'.json'))]
    r=subprocess.run(command,cwd=ROOT,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    rejected=r.returncode!=0 and any(line.startswith('AssertionError:') and expected in line for line in r.stdout.splitlines())
    assert rejected,('Damaged crown was not rejected by the intended check',defect,r.returncode,r.stdout[-3000:])
    result['negative_controls'].append({'defect':defect,'rejected':rejected,'exit_code':r.returncode,'expected_diagnostic':expected,'output_tail':r.stdout[-3000:]})
assert sha(blend)==before;result['source_unchanged']=True;result['pass']=True;a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'pass':True,'clear_core_rays':20,'corners':4,'negative_rejected':2}))
