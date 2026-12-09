"""Non-emissive, world-registered pixel glints for distant ocean presentation.

Near water keeps the accepted physical shader. This far approximation represents
unresolved crest ensembles; its bump distance is not geometric wave elevation.
"""
from pathlib import Path
import bpy

def apply_far_water(here,cfg):
    mat=bpy.data.materials['seawater'];n=mat.node_tree.nodes;l=mat.node_tree.links
    output=n['Material Output'];old=output.inputs[0].links[0].from_socket
    geo=n.new('ShaderNodeNewGeometry')
    noise=n.new('ShaderNodeTexNoise');noise.name='island_glint_normal';noise.noise_dimensions='4D';noise.inputs['Scale'].default_value=.001;noise.inputs['Detail'].default_value=1;noise.inputs['Roughness'].default_value=.55;noise.inputs['W'].default_value=.35;l.new(n['water_periodic_normal_drift'].outputs[0],noise.inputs['Vector'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.75;bump.inputs['Distance'].default_value=200;l.new(noise.outputs['Fac'],bump.inputs['Height'])
    half=n.new('ShaderNodeVectorMath');half.name='island_glint_half_vector';half.operation='ADD';half.inputs[1].default_value=(.8365163037,-.4829629131,.2588190451);l.new(geo.outputs['Incoming'],half.inputs[0])
    normal=n.new('ShaderNodeVectorMath');normal.operation='NORMALIZE';l.new(half.outputs[0],normal.inputs[0]);dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';l.new(normal.outputs[0],dot.inputs[0]);l.new(bump.outputs['Normal'],dot.inputs[1])
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='CONSTANT';ramp.color_ramp.elements[0].position=.985;ramp.color_ramp.elements[0].color=(0,0,0,1);ramp.color_ramp.elements[1].position=.995;ramp.color_ramp.elements[1].color=(1,1,1,1);ramp.color_ramp.elements.new(.990).color=(.35,.35,.35,1);l.new(dot.outputs['Value'],ramp.inputs[0])
    image=bpy.data.images.load(str(here/cfg['far_glint_mask']['path']));image.name='far_pixel_glint_groups';image.colorspace_settings.name='Non-Color';image.pack();image.filepath='//'+cfg['far_glint_mask']['path']
    shift=n.new('ShaderNodeVectorMath');shift.name='island_glint_world_drift';shift.operation='ADD';shift.inputs[1].default_value=(6,0,0);l.new(n['water_uv_world_position'].outputs[0],shift.inputs[0]);textures=[]
    for depth in [1200,6000,30000]:
        uv=n.new('ShaderNodeVectorMath');uv.operation='MULTIPLY';uv.inputs[1].default_value=(1/350,1/depth,0);l.new(shift.outputs[0],uv.inputs[0]);tex=n.new('ShaderNodeTexImage');tex.image=image;tex.interpolation='Closest';tex.extension='REPEAT';l.new(uv.outputs[0],tex.inputs[0]);textures.append(tex)
    def lod(a,b,low,high):
        f=n.new('ShaderNodeMapRange');f.clamp=True;f.inputs['From Min'].default_value=low;f.inputs['From Max'].default_value=high;l.new(n['water_view_distance'].outputs['View Distance'],f.inputs[0]);m=n.new('ShaderNodeMixRGB');l.new(f.outputs[0],m.inputs[0]);l.new(a,m.inputs[1]);l.new(b,m.inputs[2]);return m.outputs[0]
    mask=lod(lod(textures[0].outputs[0],textures[1].outputs[0],1000,2200),textures[2].outputs[0],3000,5500)
    weight=n.new('ShaderNodeMath');weight.operation='MULTIPLY';l.new(ramp.outputs[0],weight.inputs[0]);l.new(mask,weight.inputs[1])
    waveuv=n.new('ShaderNodeVectorMath');waveuv.operation='SCALE';waveuv.inputs[3].default_value=1/700;l.new(shift.outputs[0],waveuv.inputs[0]);wave=n.new('ShaderNodeTexImage');wave.image=bpy.data.images['pixel_water_albedo'];wave.interpolation='Closest';wave.extension='REPEAT';l.new(waveuv.outputs[0],wave.inputs[0])
    body=n.new('ShaderNodeMixRGB');body.inputs[0].default_value=.25;l.new(n['island_distant_sea_color'].outputs[0],body.inputs[1]);l.new(wave.outputs[0],body.inputs[2])
    color=n.new('ShaderNodeMixRGB');l.new(weight.outputs[0],color.inputs[0]);l.new(body.outputs[0],color.inputs[1]);color.inputs[2].default_value=(1,1,1,1)
    diffuse=n.new('ShaderNodeBsdfDiffuse');l.new(color.outputs[0],diffuse.inputs['Color']);l.new(geo.outputs['Normal'],diffuse.inputs['Normal'])
    fade=n.new('ShaderNodeMapRange');fade.clamp=True;fade.inputs['From Min'].default_value=200;fade.inputs['From Max'].default_value=600;l.new(n['water_view_distance'].outputs['View Distance'],fade.inputs[0])
    mix=n.new('ShaderNodeMixShader');l.new(fade.outputs[0],mix.inputs[0]);l.new(old,mix.inputs[1]);l.new(diffuse.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],output.inputs[0])
