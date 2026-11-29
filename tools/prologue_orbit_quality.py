"""Opt-in orbit study geometry/materials. No runtime dependency or file writes."""
from __future__ import annotations
import math
import hashlib
import random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
STUDY_SOURCE=ROOT/'assets/source/cinematics/fire_veinhold/orbit_quality_study'
STUDY_REVIEW=ROOT/'docs/reviews/veinhold_orbit_quality_study'


def study_paths(variant,scale):
    if variant not in ('candidate','control','guides'):raise ValueError('Unknown study variant')
    if scale not in (1.,2.):raise ValueError('Study renders support 1x and 2x only')
    tag='2x' if scale==2 else '1x'
    return STUDY_SOURCE/'scenes'/variant/tag,STUDY_REVIEW/variant/tag


def frame_indices(value):
    indices=sorted(set(int(x) for x in value.split(',') if x))
    if not indices or any(i<0 or i>300 for i in indices):raise ValueError('Study indices must be in 0..300')
    return indices


def _smooth(a,b,x):
    u=max(0.,min(1.,(x-a)/(b-a)));return u*u*(3-2*u)


def _noise(x,y,seed):
    # Continuous world-space value noise, rather than angular/radial bands.
    ix,iy=math.floor(x),math.floor(y);u=_smooth(0,1,x-ix);v=_smooth(0,1,y-iy)
    def at(a,b):
        q=math.sin(a*127.1+b*311.7+seed*17.3)*43758.5453
        return 2*(q-math.floor(q))-1
    a=at(ix,iy)*(1-u)+at(ix+1,iy)*u;b=at(ix,iy+1)*(1-u)+at(ix+1,iy+1)*u
    return a*(1-v)+b*v


def land_height(x,y,u,height,volcanic,main,seed):
    broad=_noise(x/65,y/65,seed);fine=_noise(x/23,y/23,seed+31)
    if volcanic:
        z=height*max(0,1-u)**1.2
        z+=height*.245*math.exp(-((u-.22)/.085)**2)
        if u<.18:z-=height*.14*(1-(u/.18)**2)**2
        z+=(broad*height*.055+fine*height*.012)*math.sin(math.pi*u)
        if main and -150<x<170:
            platform=12+max(0,y-15)*1.4
            blend=1-_smooth(20,35,y)
            z+=(min(z,platform)-z)*blend
    else:
        z=height*max(0,1-u*u)**1.55
        z+=(broad*height*.16+fine*height*.025)*math.sin(math.pi*u)
    return z-12*_smooth(.94,1,u)


def island(mesh,cx,cy,rx,ry,height,volcanic=False,seed=5,material_override=None):
    sectors,rings=192,64
    main=volcanic and cx==0 and cy==65
    offset=len(mesh.verts)
    mesh.verts.append((cx,cy,land_height(cx,cy,0,height,volcanic,main,seed)))
    for r in range(1,rings+1):
        u=r/rings
        for i in range(sectors):
            a=i*math.tau/sectors
            boundary=1+.035*math.sin(a*5+seed)+.018*math.sin(a*9-seed*.3)
            x=cx+math.cos(a)*rx*u*boundary;y=cy+math.sin(a)*ry*u*boundary
            mesh.verts.append((x,y,land_height(x,y,u,height,volcanic,main,seed)))
    material=mesh.names.index(material_override or ('rock_rust' if volcanic else 'rock'))
    for i in range(sectors):
        mesh.faces.append((offset,offset+1+i,offset+1+(i+1)%sectors));mesh.indices.append(material)
    for r in range(rings-1):
        for i in range(sectors):
            j=(i+1)%sectors
            for face in ((r*sectors+i,(r+1)*sectors+i,(r+1)*sectors+j),(r*sectors+i,(r+1)*sectors+j,r*sectors+j)):
                mesh.faces.append(tuple(offset+1+k for k in face));mesh.indices.append(material)
    # Rounded cliff buttresses replace the old field of five-sided needles.
    rng=random.Random(seed)
    for i in range(24 if rx<800 else 0):
        a=i*math.tau/24+rng.uniform(-.05,.05);r=rng.uniform(.94,1.)
        x=cx+math.cos(a)*rx*r;y=cy+math.sin(a)*ry*r
        mesh.cone((x,y,-1),rng.uniform(2.8,5.5),rng.uniform(1.2,2.7),rng.uniform(3,7),material_override or 'rock',10)
    return cx,cy,height


def refine_materials(bpy,materials):
    """Modify only the candidate's newly built materials, before projection."""
    for key in ('rock','rock_dark','rock_rust','snow','rock_damar','basalt','basalt_light','steel','steel_light','roof','roof_light'):
        m=materials[key];nodes=m.node_tree.nodes;links=m.node_tree.links
        p=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        # Keep material tint variation broad; do not multiply baked glints.
        for n in nodes:
            if n.type=='TEX_IMAGE':n.interpolation='Linear'
        if key=='rock_rust':
            # Generated albedo is decoded from sRGB into linear values. The
            # old .025..38 range crushed most of it to a flat brown constant.
            for node in nodes:
                if node.type=='VALTORGB' and node.inputs[0].is_linked and node.inputs[0].links[0].from_node.type=='RGBTOBW':
                    low,high=node.color_ramp.elements[0],node.color_ramp.elements[-1]
                    low.position=.003;low.color=(.012,.022,.040,1)
                    high.position=.08;high.color=(.22,.25,.29,1)
        if key in ('rock','rock_dark','rock_rust','snow','rock_damar'):
            noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.018;noise.inputs['Detail'].default_value=2
            coord=nodes.new('ShaderNodeTexCoord');links.new(coord.outputs['Object'],noise.inputs['Vector'])
            colors=nodes.new('ShaderNodeValToRGB')
            colors.color_ramp.elements[0].color=(.038,.055,.083,1)
            colors.color_ramp.elements[1].color=(.19,.235,.28,1)
            links.new(noise.outputs['Fac'],colors.inputs[0])
            current=p.inputs['Base Color'].links[0].from_socket
            blend=nodes.new('ShaderNodeMixRGB');blend.inputs[0].default_value=.08
            links.new(current,blend.inputs[1]);links.new(colors.outputs[0],blend.inputs[2]);links.new(blend.outputs[0],p.inputs['Base Color'])
        if key in ('basalt','basalt_light','roof','roof_light'):
            # Apply stone density in object/world metres, independent of image dimensions.
            for n in nodes:
                if n.type=='VECT_MATH' and n.operation=='SCALE':n.inputs['Scale'].default_value=.065
    # Quiet surface reflection: two world-space orientations break the tile grid.
    water=bpy.data.materials.get('Night sea')
    if water:
        nodes=water.node_tree.nodes;links=water.node_tree.links;p=nodes.get('Principled BSDF')
        coord=next(n for n in nodes if n.type=='TEX_COORD')
        original=p.inputs['Base Color'].links[0].from_socket
        tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(STUDY_SOURCE/'materials/ocean.png'),check_existing=True)
        mapping=nodes.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(.00123,.00171,.001)
        links.new(coord.outputs['Object'],mapping.inputs[0]);links.new(mapping.outputs[0],tex.inputs['Vector'])
        blend=nodes.new('ShaderNodeMixRGB');blend.inputs[0].default_value=.45;links.new(original,blend.inputs[1]);links.new(tex.outputs['Color'],blend.inputs[2])
        tone=nodes.new('ShaderNodeMixRGB');tone.blend_type='MULTIPLY';tone.inputs[0].default_value=1;tone.inputs[2].default_value=(.58,.66,.76,1)
        links.new(blend.outputs[0],tone.inputs[1]);links.new(tone.outputs[0],p.inputs['Base Color'])
        for n in nodes:
            if n.type=='BUMP':n.inputs['Strength'].default_value=.035


def fortress_refinements(m):
    """Stepped bearing ledges and structural roof seating on the hero keep."""
    for z,width in ((13,31.5),(24,29.5),(26,30.5)):
        m.cube((8,-53,z),(width,width,.35),'basalt_light')
    # The four keep corners read as masonry piers, with seated coping courses.
    for sx in (-1,1):
        for sy in (-1,1):
            x,y=8+sx*12.2,-53+sy*12.2
            m.cube((x,y,28),(1.6,1.6,3.5),'basalt_light')
            m.cube((x,y,30),(2.15,2.15,.35),'steel_light')
    # Raised fascia physically supports the existing roof edge.
    for x,y,w,d in ((-80,-63,42,18),(-91,-8,40,19),(-53,13,35,16)):
        h={-80:19,-91:22,-53:20}[x]
        for side in (-1,1):
            m.beam((x-w*.5,y+side*d*.5,12+h),(x+w*.5,y+side*d*.5,12+h),.34,'basalt_light')


def render_inputs(candidate):
    paths=[ROOT/'tools/build_prologue_orbit.py',ROOT/'tools/prologue_orbit_quality.py',
           ROOT/'tools/prologue_orbit_architecture.py',ROOT/'tools/prologue_orbit_projection.py',
           ROOT/'assets/story/fire_veinhold_opening/continuation/orbit/cameras.json']
    paths.extend((ROOT/'assets/source/cinematics/fire_veinhold/continuation/materials').glob('*.png'))
    paths.extend((ROOT/'assets/story/fire_veinhold_opening/shot01/environment').glob('plume_*.png'))
    paths.extend((ROOT/'assets/source/cinematics/fire_veinhold/pixel_cast').glob('frozen_*.png'))
    if candidate:
        paths.extend((STUDY_SOURCE/'materials').glob('*.png'))
        paths.extend((STUDY_SOURCE/'paint').glob('*.png'))
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}


def reference_weights(degrees):
    """Camera-driven material weights; projections remain on shared geometry."""
    degrees=max(0.,min(180.,degrees))
    return {label:max(0.,1-abs(degrees-angle)/90) for label,angle in [('000',0),('090',90),('180',180)]}
