"""Small real edge planes and the shared thin inverted-hull treatment."""
import bpy,bmesh
from mathutils import Vector

def fracture_edges(ob,width=.18):
    if ob.get('fractured_edge_finish'):return
    bm=bmesh.new();bm.from_mesh(ob.data)
    edges=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.45 and abs((e.verts[1].co-e.verts[0].co).normalized().z)<.7]
    if edges:bmesh.ops.bevel(bm,geom=edges,offset=width,segments=1,affect='EDGES',clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update();ob['fractured_edge_finish']=True

def add_outline(ob,thickness=.14):
    hull=bpy.data.objects.new(ob.name+'_outline',ob.data.copy());ob.users_collection[0].objects.link(hull);hull.data.materials.clear();hull.data.materials.append(bpy.data.materials['thin_camera_silhouette'])
    for face in hull.data.polygons:face.material_index=0
    center=sum((v.co for v in hull.data.vertices),Vector())/len(hull.data.vertices)
    for vertex in hull.data.vertices:
        d=vertex.co-center
        if d.length:vertex.co+=d.normalized()*thickness
    hull['outline_shell']=True;hull.visible_shadow=False;hull.visible_diffuse=False;hull.visible_glossy=False;hull.visible_transmission=False
    return hull
