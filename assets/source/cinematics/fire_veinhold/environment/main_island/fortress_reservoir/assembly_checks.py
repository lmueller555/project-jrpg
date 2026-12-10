"""World-space assembly clearance and camera checks, including inherited scenery."""
import math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from fortress_scene import pad_frame,cases,pose_case,CONTROL

def approach_intrusions(scene,known_trees=None):
    trees=dict(known_trees or {});hits=[];samples=0
    for name in ['Merovar','Damar']:
        o,u,v=pad_frame(name)
        for ob in scene.objects:
            if ob.type!='MESH' or ob.hide_render or any(c.hide_render for c in ob.users_collection):continue
            points=[ob.matrix_world@Vector(q) for q in ob.bound_box];xs=[(q-o).dot(u) for q in points];ys=[(q-o).dot(v) for q in points];zs=[q.z for q in points]
            if max(xs)<-8.9 or min(xs)>8.9 or max(ys)<-48 or min(ys)>60 or max(zs)<35.03 or min(zs)>42.99:continue
            if ob.name not in trees:
                # FromObject is local-space; all geometry and all rays here are world-space.
                trees[ob.name]=BVHTree.FromPolygons([ob.matrix_world@q.co for q in ob.data.vertices],[tuple(f.vertices) for f in ob.data.polygons])
            tree=trees[ob.name];found=[]
            for x in [-8.9,-7,-5,-3,-1,0,1,3,5,7,8.9]:
                for i in range(72):
                    y=-47.5+i*1.5;q=o+u*x+v*y+Vector((0,0,7.99));hit=tree.ray_cast(q,Vector((0,0,-1)),7.96)[0];samples+=1
                    if hit:found.append({'across':x,'inland':y,'world_z':float(hit.z)})
            if found:hits.append({'landing':name,'object':ob.name,'samples':found[:12]})
    assert not hits,('assembled 18m approach blocked',hits)
    return {'clear_width':18,'clear_height':8,'floor_tolerance_metres':.03,'world_space_rays':samples,'intrusions':hits,'scope':'Full visible assembly, not only the gate mesh.'}

def camera_checks(scene,overrides=None,ground_tree=None):
    overrides=overrides or {};data={}
    case=dict(cases()['heraldry_detail_moonlit']);case.update(overrides.get('heraldry',{}));pose_case(case);bpy.context.view_layer.update();projections=[]
    for x in [-862.8,-847.2]:
        for z in [73.75,100.25]:
            q=world_to_camera_view(scene,scene.camera,Vector((x,-586.5,z)));assert q.z>0 and .05<=q.x<=.95 and .05<=q.y<=.95,('complete heraldry framing',list(q));projections.append(list(q))
    data['heraldry']={'camera':list(scene.camera.location),'banner_and_rod_projection':projections,'minimum_margin_fraction':.05}
    case=dict(cases()['compound_gate_moonlit']);case.update(overrides.get('compound',{}));pose_case(case);bpy.context.view_layer.update();point=Vector((-840,-1044.8,60));direction=(point-scene.camera.location).normalized();hit,location,normal,index,ob,matrix=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),scene.camera.location,direction,distance=100)
    assert hit and ob.name=='FV_WALLS',('compound gate camera occluded',ob.name if hit else None,list(location) if hit else None)
    data['compound']={'camera':list(scene.camera.location),'visible_upper_gate_target':list(location),'first_hit_object':ob.name}
    case=dict(cases()['extraction_anchor_moonlit']);case.update(overrides.get('anchor',{}));pose_case(case);bpy.context.view_layer.update()
    route=CONTROL['proposed']['conduits']['centerline_world_xyz'];direction=Vector(route[1])-Vector(route[0]);direction.z=0;direction.normalize();side=Vector((-direction.y,direction.x,0));foot=Vector((-330,-230,0))-side*40+direction*30
    if ground_tree is None:ground_tree=BVHTree.FromObject(scene.objects['main_island_closed_terrain'],bpy.context.evaluated_depsgraph_get())
    hit=ground_tree.ray_cast(Vector((foot.x,foot.y,1500)),Vector((0,0,-1)),1700)[0];assert hit;foot.z=hit.z
    intake=scene.objects['FV_INTAKE'];points=[intake.matrix_world@v.co for v in intake.data.vertices];points=[v for v in points if (Vector((v.x,v.y,0))-Vector((foot.x,foot.y,0))).length<=10 and foot.z-1<=v.z<=foot.z+8]
    assert len(points)>100,'Missing actual lower anchor hardware geometry'
    projections=[world_to_camera_view(scene,scene.camera,q) for q in points]
    assert all(q.z>0 and .07<=q.x<=.93 and .07<=q.y<=.93 for q in projections),('complete intake anchor framing',[(min(q[i] for q in projections),max(q[i] for q in projections)) for i in range(2)])
    data['anchor']={'camera':list(scene.camera.location),'actual_ground_contact':list(foot),'actual_lower_anchor_vertices':len(points),'minimum_margin_fraction':.07,'projected_bounds':[[min(q[i] for q in projections),max(q[i] for q in projections)] for i in range(2)]}
    return data
