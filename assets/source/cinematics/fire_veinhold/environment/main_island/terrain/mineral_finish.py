"""Object-space distances to actual sharp edges, with no extra polygons."""
import math
import bpy,numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent

def assign_edge_fields():
    seen=set();meshes=0;marked=0
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH' or ob.get('outline_shell') or ob.hide_render:continue
        if ob.name not in bpy.data.collections['GEOLOGY'].objects and ob.name not in bpy.data.collections['TERRAIN'].objects:continue
        data=ob.data;key=data.as_pointer()
        if key in seen:continue
        seen.add(key)
        selected={i for i,m in enumerate(data.materials) if m and m.name in ['dry_basalt','wet_basalt','crater_wall_basalt','crater_ledge_basalt','knoll_bedrock']}
        if not selected:continue
        count=len(data.polygons);totals=np.empty(count,dtype=np.int32);data.polygons.foreach_get('loop_total',totals)
        edges=np.empty(len(data.loops),dtype=np.int32);data.loops.foreach_get('edge_index',edges);faceids=np.repeat(np.arange(count,dtype=np.int32),totals)
        unique,first=np.unique(edges,return_index=True);unused,last=np.unique(edges[::-1],return_index=True)
        a=np.full(len(data.edges),-1,dtype=np.int32);b=a.copy();a[unique]=faceids[first];b[unique]=faceids[len(edges)-1-last]
        normals=np.empty((count,3),dtype=np.float32);data.polygons.foreach_get('normal',normals.ravel())
        sharp=(a==b)|(np.einsum('ij,ij->i',normals[a],normals[b])<math.cos(.30))
        planes=np.zeros((4,count,3),dtype=np.float32);tangents=planes.copy();offsets=np.full((4,count),100000.,dtype=np.float32);widths=np.zeros(count,dtype=np.float32);strengths=widths.copy()
        starts=np.r_[0,np.cumsum(totals)[:-1]]
        for p in data.polygons:
            if p.material_index not in selected or p.normal.length<.1:continue
            vs=list(p.vertices);candidates=[];lengths=[]
            for j,k in enumerate(vs):
                p0=data.vertices[k].co;p1=data.vertices[vs[(j+1)%len(vs)]].co;delta=p1-p0;length=delta.length
                if length<1e-5:continue
                lengths.append(length)
                edgeid=edges[starts[p.index]+j]
                if not sharp[edgeid]:continue
                other=b[edgeid] if a[edgeid]==p.index else a[edgeid]
                adjacent_z=normals[other,2] if other>=0 and other!=p.index else -1.
                top=p.normal.z>.65 and adjacent_z<.60
                upper=p.normal.z>-.1 and abs(delta.z/length)<.45 and (p0.z+p1.z)*.5>p.center.z+.05 and adjacent_z>.65
                if not (top or upper):continue
                direction=delta/length;inward=p.normal.cross(direction).normalized();candidates.append((length,tuple(inward),-inward.dot(p0),tuple(direction)))
            if not candidates:continue
            widths[p.index]=min(4.,min(lengths)*.18);strengths[p.index]=.20+.55*min(1.,max(0.,(max(lengths)-2)/14));marked+=1
            for slot,record in enumerate(sorted(candidates,reverse=True)[:4]):
                length,normal,offset,tangent=record;planes[slot,p.index]=normal;offsets[slot,p.index]=offset;tangents[slot,p.index]=tangent
        def attribute(name,kind,values,field):
            old=data.attributes.get(name)
            if old:data.attributes.remove(old)
            attr=data.attributes.new(name,kind,'FACE');attr.data.foreach_set(field,values.ravel())
        attribute('mineral_edge_width','FLOAT',widths,'value');attribute('mineral_edge_strength','FLOAT',strengths,'value')
        for slot in range(4):
            attribute('mineral_edge_plane_'+str(slot),'FLOAT_VECTOR',planes[slot],'vector');attribute('mineral_edge_offset_'+str(slot),'FLOAT',offsets[slot],'value');attribute('mineral_edge_tangent_'+str(slot),'FLOAT_VECTOR',tangents[slot],'vector')
        meshes+=1
    bpy.context.scene['mineral_edge_meshes']=meshes;bpy.context.scene['mineral_edge_faces']=marked
    print('Bound mineral edges:',meshes,'meshes;',marked,'faces',flush=True)

def mineral_chips(mat,base):
    n=mat.node_tree.nodes;l=mat.node_tree.links
    image=bpy.data.images.get('island_bound_edge_atlas')
    if not image:image=bpy.data.images.load(str(HERE/'textures/mineral_chips.png'));image.name='island_bound_edge_atlas';image.pack();image.filepath='//textures/mineral_chips.png'
    geometry=n.new('ShaderNodeNewGeometry');local=n.new('ShaderNodeVectorTransform');local.vector_type='POINT';local.convert_from='WORLD';local.convert_to='OBJECT';l.new(geometry.outputs['Position'],local.inputs[0])
    closest=along=None
    for slot in range(4):
        plane=n.new('ShaderNodeAttribute');plane.attribute_name='mineral_edge_plane_'+str(slot)
        offset=n.new('ShaderNodeAttribute');offset.attribute_name='mineral_edge_offset_'+str(slot)
        tangent=n.new('ShaderNodeAttribute');tangent.attribute_name='mineral_edge_tangent_'+str(slot)
        dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';l.new(local.outputs[0],dot.inputs[0]);l.new(plane.outputs['Vector'],dot.inputs[1]);distance=n.new('ShaderNodeMath');distance.operation='ADD';l.new(dot.outputs['Value'],distance.inputs[0]);l.new(offset.outputs['Fac'],distance.inputs[1])
        length=n.new('ShaderNodeVectorMath');length.operation='DOT_PRODUCT';l.new(local.outputs[0],length.inputs[0]);l.new(tangent.outputs['Vector'],length.inputs[1])
        if closest is None:closest=distance.outputs[0];along=length.outputs['Value']
        else:
            less=n.new('ShaderNodeMath');less.operation='LESS_THAN';l.new(distance.outputs[0],less.inputs[0]);l.new(closest,less.inputs[1]);select=n.new('ShaderNodeMixRGB');l.new(less.outputs[0],select.inputs[0]);l.new(along,select.inputs[1]);l.new(length.outputs['Value'],select.inputs[2]);along=select.outputs[0]
            minimum=n.new('ShaderNodeMath');minimum.operation='MINIMUM';l.new(closest,minimum.inputs[0]);l.new(distance.outputs[0],minimum.inputs[1]);closest=minimum.outputs[0]
    width=n.new('ShaderNodeAttribute');width.attribute_name='mineral_edge_width';safe=n.new('ShaderNodeMath');safe.operation='MAXIMUM';safe.inputs[1].default_value=.0001;l.new(width.outputs['Fac'],safe.inputs[0])
    across=n.new('ShaderNodeMath');across.operation='DIVIDE';l.new(closest,across.inputs[0]);l.new(safe.outputs[0],across.inputs[1]);scale=n.new('ShaderNodeMath');scale.operation='DIVIDE';scale.inputs[1].default_value=24;l.new(along,scale.inputs[0]);ob=n.new('ShaderNodeObjectInfo');phase=n.new('ShaderNodeMath');phase.operation='ADD';l.new(scale.outputs[0],phase.inputs[0]);l.new(ob.outputs['Random'],phase.inputs[1]);wrap=n.new('ShaderNodeMath');wrap.operation='FRACT';l.new(phase.outputs[0],wrap.inputs[0]);uv=n.new('ShaderNodeCombineXYZ');l.new(wrap.outputs[0],uv.inputs[0]);vertical=n.new('ShaderNodeMath');vertical.name='atlas_top_row_at_actual_edge';vertical.operation='SUBTRACT';vertical.inputs[0].default_value=1.;l.new(across.outputs[0],vertical.inputs[1]);l.new(vertical.outputs[0],uv.inputs[1]);tex=n.new('ShaderNodeTexImage');tex.image=image;tex.interpolation='Closest';tex.extension='CLIP';l.new(uv.outputs[0],tex.inputs[0])
    valid=n.new('ShaderNodeMath');valid.operation='GREATER_THAN';valid.inputs[1].default_value=.0001;l.new(width.outputs['Fac'],valid.inputs[0]);alpha=n.new('ShaderNodeMath');alpha.operation='MULTIPLY';l.new(valid.outputs[0],alpha.inputs[0]);l.new(tex.outputs['Alpha'],alpha.inputs[1]);strength=n.new('ShaderNodeAttribute');strength.attribute_name='mineral_edge_strength';weight=n.new('ShaderNodeMath');weight.operation='MULTIPLY';l.new(alpha.outputs[0],weight.inputs[0]);l.new(strength.outputs['Fac'],weight.inputs[1]);mix=n.new('ShaderNodeMixRGB');l.new(weight.outputs[0],mix.inputs[0]);l.new(base,mix.inputs[1]);l.new(tex.outputs['Color'],mix.inputs[2]);return mix.outputs[0]
