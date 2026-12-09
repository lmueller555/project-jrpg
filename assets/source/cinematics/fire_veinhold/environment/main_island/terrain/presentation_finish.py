"""World-registered material scales and non-emissive state calibration.

The same authored pixel albedo is sampled at fixed metric scales. Only the LOD
weights change with viewing distance; surface marks never follow the camera.
"""
import bpy

DAY={'dry_basalt':.95,'wet_basalt':.90,'crater_wall_basalt':.40,'crater_ledge_basalt':.85,'knoll_bedrock':.95}
NIGHT={'dry_basalt':1.15,'wet_basalt':1.10,'crater_wall_basalt':1.00,'crater_ledge_basalt':1.10,'knoll_bedrock':1.15}

def quiet_color(mat,color,name,face=(.065,.075,.10,1),cap=None):
    """Quiet albedo planes keep authored clusters subordinate to real breaks."""
    n=mat.node_tree.nodes;l=mat.node_tree.links
    mix=n.new('ShaderNodeMixRGB');mix.name=name;mix.inputs[0].default_value=.28
    mix.inputs[1].default_value=face;l.new(color,mix.inputs[2])
    if cap:
        geo=n.new('ShaderNodeNewGeometry');split=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Normal'],split.inputs[0])
        mask=n.new('ShaderNodeMath');mask.operation='GREATER_THAN';mask.inputs[1].default_value=.85;l.new(split.outputs['Z'],mask.inputs[0])
        base=n.new('ShaderNodeMixRGB');l.new(mask.outputs[0],base.inputs[0]);base.inputs[1].default_value=face;base.inputs[2].default_value=cap;l.new(base.outputs[0],mix.inputs[1])
    if mat.name!='crater_ledge_basalt':
        view=n.new('ShaderNodeCameraData');weights=[]
        for low,high,value in [(15,180,.30),(180,700,.12)]:
            fade=n.new('ShaderNodeMapRange');fade.clamp=True;fade.inputs['From Min'].default_value=low;fade.inputs['From Max'].default_value=high;fade.inputs['To Min'].default_value=value;fade.inputs['To Max'].default_value=0;l.new(view.outputs['View Distance'],fade.inputs[0]);weights.append(fade.outputs[0])
        add=n.new('ShaderNodeMath');add.operation='ADD';l.new(weights[0],add.inputs[0]);l.new(weights[1],add.inputs[1]);amount=n.new('ShaderNodeMath');amount.operation='ADD';amount.inputs[1].default_value=.28;l.new(add.outputs[0],amount.inputs[0]);result=amount.outputs[0]
        if cap:
            protected=n.new('ShaderNodeMixRGB');l.new(mask.outputs[0],protected.inputs[0]);l.new(result,protected.inputs[1]);protected.inputs[2].default_value=(.28,.28,.28,1);result=protected.outputs[0]
        l.new(result,mix.inputs[0])
    from mineral_finish import mineral_chips
    return mineral_chips(mat,mix.outputs[0])

def clustered_color(mat,prefix):
    n=mat.node_tree.nodes;l=mat.node_tree.links
    coord=n.new('ShaderNodeTexCoord');view=n.new('ShaderNodeCameraData');samples=[]
    for metres in [15.,60.,400.]:
        uv=n.new('ShaderNodeVectorMath');uv.operation='SCALE';uv.inputs[3].default_value=mat.get('tile_metres',6.)/metres;l.new(coord.outputs['UV'],uv.inputs[0])
        tex=n.new('ShaderNodeTexImage');tex.name=prefix+'_'+str(int(metres))+'m';tex.image=bpy.data.images['clustered_basalt_albedo'];tex.interpolation='Closest';tex.extension='REPEAT';l.new(uv.outputs[0],tex.inputs[0]);samples.append(tex.outputs['Color'])
    def blend(a,b,low,high):
        fade=n.new('ShaderNodeMapRange');fade.clamp=True;fade.inputs['From Min'].default_value=low;fade.inputs['From Max'].default_value=high;l.new(view.outputs['View Distance'],fade.inputs[0]);mix=n.new('ShaderNodeMixRGB');l.new(fade.outputs[0],mix.inputs[0]);l.new(a,mix.inputs[1]);l.new(b,mix.inputs[2]);return mix.outputs[0]
    return blend(blend(samples[0],samples[1],80,550),samples[2],700,3600)

def apply_finish():
    for name in DAY:
        mat=bpy.data.materials.get(name)
        if not mat or 'island_cluster_state_gain' in mat.node_tree.nodes:continue
        n=mat.node_tree.nodes;l=mat.node_tree.links;bs=n.get('Principled BSDF');old=bs.inputs['Base Color'].links[0].from_socket
        color=clustered_color(mat,'island_cluster_albedo')
        if name=='wet_basalt':
            response=bs.inputs['Roughness'].links[0].from_node
            weight=response.inputs[0].links[0].from_socket
            tint=n.new('ShaderNodeMixRGB');l.new(weight,tint.inputs[0]);tint.inputs[1].default_value=(1,1,1,1);tint.inputs[2].default_value=(.40,.52,.72,1)
            wet=n.new('ShaderNodeMixRGB');wet.blend_type='MULTIPLY';wet.inputs[0].default_value=1;l.new(color,wet.inputs[1]);l.new(tint.outputs[0],wet.inputs[2]);color=wet.outputs[0]
        gain=n.new('ShaderNodeRGB');gain.name='island_cluster_state_gain';gain.outputs[0].default_value=(DAY[name],)*3+(1,)
        pigment=n.new('ShaderNodeMixRGB');pigment.blend_type='MULTIPLY';pigment.inputs[0].default_value=1;l.new(color,pigment.inputs[1]);l.new(gain.outputs[0],pigment.inputs[2])
        mix=n.new('ShaderNodeMixRGB');mix.inputs[0].default_value=.80;l.new(old,mix.inputs[1]);l.new(pigment.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],bs.inputs['Base Color'])
        gray=n.new('ShaderNodeRGBToBW');l.new(color,gray.inputs[0]);bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.13;bump.inputs['Distance'].default_value=.22;l.new(gray.outputs[0],bump.inputs['Height'])
        if bs.inputs['Normal'].is_linked:l.new(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
        l.new(bump.outputs[0],bs.inputs['Normal'])
    core=bpy.data.materials.get('foreland_tuff')
    if core and 'island_core_cluster_15m' not in core.node_tree.nodes:
        n=core.node_tree.nodes;l=core.node_tree.links
        old=next(node for node in n if node.bl_idname=='ShaderNodeTexImage' and node.image.name=='clustered_basalt_albedo' and node.projection=='BOX')
        destinations=[link.to_socket for link in list(old.outputs['Color'].links)]
        color=quiet_color(core,clustered_color(core,'island_core_cluster'),'island_core_quiet_planes')
        for socket in destinations:
            l.new(color,socket)
            node=socket.node
            if node.bl_idname=='ShaderNodeMixRGB' and node.blend_type=='MULTIPLY':node.inputs[2].default_value=(.78,.82,.90,1)
    if core and 'island_ground_cluster_mix' not in core.node_tree.nodes:
        n=core.node_tree.nodes;l=core.node_tree.links;bs=n.get('Principled BSDF');old=bs.inputs['Base Color'].links[0].from_socket;coord=n.new('ShaderNodeTexCoord');view=n.new('ShaderNodeCameraData');samples=[]
        for metres in [25.,100.,600.]:
            scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs[3].default_value=core.get('tile_metres',7.)/metres;l.new(coord.outputs['UV'],scale.inputs[0]);frac=n.new('ShaderNodeVectorMath');frac.operation='FRACTION';l.new(scale.outputs[0],frac.inputs[0]);crop=n.new('ShaderNodeVectorMath');crop.operation='MULTIPLY_ADD';crop.inputs[1].default_value=(.496,.496,0);crop.inputs[2].default_value=(.502,.502,0);l.new(frac.outputs[0],crop.inputs[0]);tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images['approved_finish_pixel_color_atlas'];tex.interpolation='Closest';l.new(crop.outputs[0],tex.inputs[0]);samples.append(tex.outputs['Color'])
        def soil_lod(a,b,low,high):
            fade=n.new('ShaderNodeMapRange');fade.clamp=True;fade.inputs['From Min'].default_value=low;fade.inputs['From Max'].default_value=high;l.new(view.outputs['View Distance'],fade.inputs[0]);mix=n.new('ShaderNodeMixRGB');l.new(fade.outputs[0],mix.inputs[0]);l.new(a,mix.inputs[1]);l.new(b,mix.inputs[2]);return mix.outputs[0]
        color=soil_lod(soil_lod(samples[0],samples[1],80,550),samples[2],700,3600)
        cone=n.new('ShaderNodeAttribute');cone.attribute_name='cone_rock_mix';knoll=n.new('ShaderNodeAttribute');knoll.attribute_name='knoll_rock_mix';maximum=n.new('ShaderNodeMath');maximum.operation='MAXIMUM';l.new(cone.outputs['Fac'],maximum.inputs[0]);l.new(knoll.outputs['Fac'],maximum.inputs[1]);weight=n.new('ShaderNodeMath');weight.operation='MULTIPLY_ADD';weight.inputs[1].default_value=-.25;weight.inputs[2].default_value=.25;l.new(maximum.outputs[0],weight.inputs[0])
        tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=(1.10,1.25,.95,1);l.new(color,tint.inputs[1]);mix=n.new('ShaderNodeMixRGB');mix.name='island_ground_cluster_mix';l.new(weight.outputs[0],mix.inputs[0]);l.new(old,mix.inputs[1]);l.new(tint.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],bs.inputs['Base Color'])
    floor=bpy.data.materials.get('crater_ash')
    if floor:
        for node in floor.node_tree.nodes:
            if node.bl_idname=='ShaderNodeMixRGB' and node.blend_type=='MULTIPLY' and all(abs(node.inputs[2].default_value[i]-.5)<1e-5 for i in range(3)):
                node.name='island_floor_state_gain';break
    for name in DAY:
        mat=bpy.data.materials[name];n=mat.node_tree.nodes;l=mat.node_tree.links
        if 'island_quiet_planes' in n:continue
        bs=n.get('Principled BSDF');old=bs.inputs['Base Color'].links[0].from_socket
        face=(.055,.065,.09,1);cap=None
        if name=='crater_ledge_basalt':face=(.18,.185,.20,1)
        elif name=='dry_basalt':cap=(.18,.185,.20,1)
        elif name=='wet_basalt':face=(.025,.038,.06,1);cap=(.075,.095,.14,1)
        l.new(quiet_color(mat,old,'island_quiet_planes',face,cap),bs.inputs['Base Color'])

def update_lighting(state):
    night=state=='moonlit';factors=NIGHT if night else DAY
    for name,value in factors.items():
        mat=bpy.data.materials.get(name);gain=mat.node_tree.nodes.get('island_cluster_state_gain') if mat and mat.use_nodes else None
        if gain:gain.outputs[0].default_value=(value,value,value,1)
    floor=bpy.data.materials.get('crater_ash');gain=floor.node_tree.nodes.get('island_floor_state_gain') if floor and floor.use_nodes else None
    if gain:gain.inputs[2].default_value=((1.1,1.1,1.1,1) if night else (.65,.65,.65,1))
    water=bpy.data.materials.get('seawater');swatch=water.node_tree.nodes.get('island_glint_color') if water else None
    if swatch:swatch.outputs[0].default_value=((.80,.90,1.,1) if night else (.25,.40,.60,1))

def glint_mask(mat,image):
    n=mat.node_tree.nodes;l=mat.node_tree.links
    geo=n.new('ShaderNodeNewGeometry');split=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Incoming'],split.inputs[0])
    absolute=n.new('ShaderNodeMath');absolute.operation='ABSOLUTE';l.new(split.outputs['Z'],absolute.inputs[0])
    safe=n.new('ShaderNodeMath');safe.operation='MAXIMUM';safe.inputs[1].default_value=.0001;l.new(absolute.outputs[0],safe.inputs[0])
    inverse=n.new('ShaderNodeMath');inverse.name='island_glint_projected_lod';inverse.operation='DIVIDE';inverse.inputs[0].default_value=1;l.new(safe.outputs[0],inverse.inputs[1])
    def blend(a,b,control,low,high):
        fade=n.new('ShaderNodeMapRange');fade.clamp=True;fade.inputs['From Min'].default_value=low;fade.inputs['From Max'].default_value=high;l.new(control,fade.inputs[0]);mix=n.new('ShaderNodeMixRGB');l.new(fade.outputs[0],mix.inputs[0]);l.new(a,mix.inputs[1]);l.new(b,mix.inputs[2]);return mix.outputs[0]
    levels=[]
    for width in [50.,140.,350.]:
        angles=[]
        for stretch in [1.,6.,80.]:
            uv=n.new('ShaderNodeVectorMath');uv.operation='MULTIPLY';uv.inputs[1].default_value=(1/width,1/(width*stretch),0);l.new(n['island_glint_world_drift'].outputs[0],uv.inputs[0]);tex=n.new('ShaderNodeTexImage');tex.name='island_glint_'+str(int(width))+'_'+str(int(stretch));tex.image=image;tex.interpolation='Closest';tex.extension='REPEAT';l.new(uv.outputs[0],tex.inputs[0]);angles.append(tex.outputs['Color'])
        levels.append(blend(blend(angles[0],angles[1],inverse.outputs[0],2,8),angles[2],inverse.outputs[0],12,70))
    distance=n['water_view_distance'].outputs['View Distance']
    return blend(blend(levels[0],levels[1],distance,450,1600),levels[2],distance,2200,6000)

def fix_glint_footprint(image=None):
    """Working-saved-source adapter; production can call glint_mask directly."""
    mat=bpy.data.materials['seawater'];n=mat.node_tree.nodes;l=mat.node_tree.links
    if 'island_glint_projected_lod' in n:return
    ramp=next(node for node in n if node.bl_idname=='ShaderNodeValToRGB' and abs(node.color_ramp.elements[0].position-.985)<.0001)
    weight=next(link.to_node for link in ramp.outputs[0].links if link.to_node.bl_idname=='ShaderNodeMath' and link.to_node.operation=='MULTIPLY')
    mask=glint_mask(mat,image or bpy.data.images['far_pixel_glint_groups']);contrast=n.new('ShaderNodeMath');contrast.name='island_glint_mask_contrast';contrast.operation='POWER';contrast.inputs[1].default_value=2.;l.new(mask,contrast.inputs[0]);l.new(contrast.outputs[0],weight.inputs[1])
    for element in ramp.color_ramp.elements:
        if abs(element.position-.990)<.0001:element.color=(.15,.15,.15,1)
    half=n.new('ShaderNodeVectorMath');half.operation='NORMALIZE';l.new(n['island_glint_half_vector'].outputs[0],half.inputs[0]);geo=n.new('ShaderNodeNewGeometry');flat=n.new('ShaderNodeVectorMath');flat.operation='DOT_PRODUCT';l.new(half.outputs[0],flat.inputs[0]);l.new(geo.outputs['Normal'],flat.inputs[1])
    footprint=n.new('ShaderNodeMapRange');footprint.name='island_glint_flat_footprint';footprint.clamp=True;footprint.interpolation_type='SMOOTHERSTEP';footprint.inputs['From Min'].default_value=.97;footprint.inputs['From Max'].default_value=.997;l.new(flat.outputs['Value'],footprint.inputs[0])
    bounded=n.new('ShaderNodeMath');bounded.operation='MULTIPLY';l.new(ramp.outputs[0],bounded.inputs[0]);l.new(footprint.outputs[0],bounded.inputs[1]);l.new(bounded.outputs[0],weight.inputs[0])
    dot=ramp.inputs[0].links[0].from_node;bump=dot.inputs[1].links[0].from_node;bump.inputs['Strength'].default_value=.45;bump.inputs['Distance'].default_value=120
    color=next(link.to_node for link in weight.outputs[0].links if link.to_node.bl_idname=='ShaderNodeMixRGB')
    swatch=n.new('ShaderNodeRGB');swatch.name='island_glint_color';swatch.outputs[0].default_value=(.80,.90,1.,1);l.new(swatch.outputs[0],color.inputs[2])

