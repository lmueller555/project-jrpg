"""Deterministic inspection cameras, light states and periodic water controls."""
from pathlib import Path
import json,math
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
REF=HERE.parent/'reference'
CFG=json.loads((HERE/'scene_config.json').read_text())

def aim(position,target,lens=40,ortho=None):
    cam=bpy.context.scene.camera;cam.location=position
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO' if ortho else 'PERSP';cam.data.lens=lens
    if ortho:cam.data.ortho_scale=ortho
    cam.data.clip_start=.1;cam.data.clip_end=100000
    for obj in bpy.data.collections['CAST_DIAGNOSTIC'].objects:
        d=cam.location-obj.location;obj.rotation_euler[2]=math.atan2(d.x,-d.y)

def light(state):
    scene=bpy.context.scene;night=state=='moonlit';sun=scene.objects['world_key']
    direction=Vector((math.sin(math.radians(120))*math.cos(math.radians(15)),math.cos(math.radians(120))*math.cos(math.radians(15)),math.sin(math.radians(15)))) if night else Vector((-2,-1,1.3)).normalized()
    sun.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler();sun.data.energy=2.6 if night else 3.;sun.data.color=(.50,.68,1.) if night else (1.,.94,.85);sun.data.angle=math.radians(.8 if night else 5.)
    n=scene.world.node_tree.nodes;n['ambient_fill'].inputs['Color'].default_value=(.13,.19,.32,1) if night else (.39,.45,.53,1);n['ambient_fill'].inputs['Strength'].default_value=1.25 if night else .45
    n['visible_sky'].inputs['Strength'].default_value=1 if night else .55
    n['visible_sky'].inputs['Color'].default_value=(.004,.009,.027,1) if night else (.39,.45,.53,1)
    n['moon_visible'].outputs[0].default_value=1 if night else 0
    scene.view_settings.exposure=.75 if night else 0
    wall=bpy.data.materials.get('crater_wall_basalt');gain=wall.node_tree.nodes.get('crater_lining_gain') if wall and wall.use_nodes else None
    if gain:gain.inputs[2].default_value=((.6,.6,.6,1) if night else (.3,.3,.3,1))
    water=bpy.data.materials['seawater'].node_tree.nodes
    if 'island_glint_half_vector' in water:water['island_glint_half_vector'].inputs[1].default_value=direction
    from presentation_finish import update_lighting
    update_lighting(state)

def water_phase(seconds):
    angle=2*math.pi*((seconds%4)/4);nodes=bpy.data.materials['seawater'].node_tree.nodes
    nodes['water_macro_normal_field'].inputs['W'].default_value=.35*math.cos(angle)
    nodes['water_surface_wave'].inputs['Phase Offset'].default_value=angle
    for node in nodes:
        if node.name in ['water_albedo_0_drift','water_albedo_1_drift','water_crest_0_drift','water_crest_1_drift','island_far_water_drift']:node.inputs[1].default_value=(.014*math.cos(angle),.010*math.sin(angle),0)
    nodes['water_periodic_normal_drift'].inputs[1].default_value=(0,0,.25*math.sin(angle))
    if 'island_glint_normal' in nodes:nodes['island_glint_normal'].inputs['W'].default_value=.35*math.cos(angle)
    if 'island_glint_world_drift' in nodes:nodes['island_glint_world_drift'].inputs[1].default_value=(6*math.cos(angle),4*math.sin(angle),0)

def natural_shore_anchor():
    from reference_surface import COAST
    nearest=min(range(len(COAST)),key=lambda i:(COAST[i][0]+1672.306715943968)**2+(COAST[i][1]-675.6557708816275)**2)
    return Vector([float(v) for v in COAST[(nearest+65)%len(COAST)]]+[0])

def cases():
    result={}
    for camera in json.loads((REF/'perspectives/camera_manifest.json').read_text())['cameras']:
        for state in ['neutral','moonlit']:result[camera['id']+'_'+state]={'position':camera['location_metres'],'target':camera['target_metres'],'lens':camera['lens_mm'],'light':state}
    result['plan_neutral']={'position':[0,0,8000],'target':[0,0,0],'ortho':5400,'light':'neutral'}
    for name,pos in [('north',[0,8000,300]),('south',[0,-8000,300]),('east',[8000,0,300]),('west',[-8000,0,300])]:result['elevation_'+name]={'position':pos,'target':[0,0,300],'ortho':5400,'light':'neutral'}
    for name,file in [('merovar_night','lighting_guide.json'),('reverse_night','reverse_lighting_guide.json')]:
        cam=json.loads((REF/'nighttime'/file).read_text())['camera'];p=cam['location_metres'];direction=Vector((-p[0],-p[1],0)).normalized();target=Vector(p)+direction*5000+Vector((0,0,5000*math.tan(math.radians(3))))
        result[name]={'position':p,'target':list(target),'lens':35,'light':'moonlit'}
    controls=json.loads((REF/'shoreline_foreland/construction_controls.json').read_text())
    for state in ['neutral','moonlit']:
        fixed={'crater_oblique':([-250,-420,1100],[350,280,505],42),'crater_floor':([275,230,530],[440,355,530],28),'crater_wall_detail':([275,230,530],[440,355,510],38),'vent_detail':([285,280,509],[318,324,500],42),'foreland':([-1500,-1170,110],[-780,-450,35],40),'outcrop':([1220,-1510,290],[1330,-920,105],52),'outcrop_ground':([1050,-1460,75],[1330,-920,65],60),'cast_foreland':([-1346,-797,38],[-1350,-788,36],40),'cast_clear':([-1354,-780,38.5],[-1350,-788,36.1],40)}
        for name,(pos,target,lens) in fixed.items():result[name+'_'+state]={'position':pos,'target':target,'lens':lens,'light':state,'cast':name in ['cast_foreland','cast_clear']}
        p=Vector(controls['landings']['Merovar']['shore_world_xy']+[0]);u=Vector((p.x-350,p.y-280,0)).normalized()
        side=Vector((-u.y,u.x,0))
        result['shoreline_front_'+state]={'position':list(p+u*65+Vector((0,0,19))),'target':list(p-u*8+Vector((0,0,22))),'lens':35,'light':state}
        p=natural_shore_anchor();u=Vector((p.x-350,p.y-280,0)).normalized();side=Vector((-u.y,u.x,0))
        result['shoreline_'+state]={'position':list(p+u*95+side*85+Vector((0,0,65))),'target':list(p-u*8+Vector((0,0,19))),'lens':35,'light':state}
        for port,pad in controls['landings'].items():
            q=Vector(pad['shore_world_xy']+[35]);u=Vector((350-q.x,280-q.y,0)).normalized();side=Vector((-u.y,u.x,0))
            result[port.lower()+'_pad_'+state]={'position':list(q+u*90+side*70+Vector((0,0,90))),'target':list(q+u*42),'lens':40,'light':state,'guides':True}
    for state in ['neutral','moonlit']:
        hero=dict(result['view_01_wnw_'+state]);hero.update(target=[0,0,60],lens=65);result['hero_wnw_'+state]=hero
    return result

def pose_case(case):
    bpy.data.collections['RESERVATIONS'].hide_render=not case.get('guides',False)
    bpy.data.collections['CAST_DIAGNOSTIC'].hide_render=not case.get('cast',False)
    light(case['light']);water_phase(0);aim(case['position'],case['target'],case.get('lens',40),case.get('ortho'))

def pose_motion(segment,index):
    t=index/60;duration=CFG['motion'][segment];phase=t/duration
    bpy.data.collections['RESERVATIONS'].hide_render=True;bpy.data.collections['CAST_DIAGNOSTIC'].hide_render=True
    light('moonlit' if segment in ['elevated_orbit','low_orbit'] else 'neutral');water_phase(t)
    if segment=='elevated_orbit':
        angle=math.radians(292.5)+(0 if index==480 else 2*math.pi*phase);r=6500
        aim((r*math.sin(angle),r*math.cos(angle),4731.348998363113),(0,0,180),50)
    elif segment=='low_orbit':
        angle=math.radians(292.5)-math.pi*phase;p=Vector((5000*math.sin(angle),5000*math.cos(angle),36.7));direction=Vector((-p.x,-p.y,0)).normalized();aim(p,p+direction*5000+Vector((0,0,262.039)),35)
    elif segment=='crater_sweep':
        angle=math.radians(220+35*phase);aim((350+780*math.cos(angle),280+780*math.sin(angle),1080-80*phase),(350,280,500),42)
    elif segment=='shore_sweep':
        p=natural_shore_anchor();u=Vector((p.x-350,p.y-280,0)).normalized();s=Vector((-u.y,u.x,0));aim(p+u*70+s*(-25+50*phase)+Vector((0,0,22)),p-u*12+Vector((0,0,21)),35)
    else:raise ValueError(segment)
