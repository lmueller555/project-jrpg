"""Reproducible cameras, illumination and one deterministic operation clock."""
from pathlib import Path
import json,math,sys
import bpy
from mathutils import Vector,Matrix
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[6];TERRAIN=HERE.parent/'terrain';sys.path.insert(0,str(TERRAIN))
import scene_tools as terrain_scene
CFG=json.loads((HERE/'scene_config.json').read_text());CONTROL=json.loads((HERE/'reference/construction_controls_R1.json').read_text())
CENTER=Vector((-825,-725,55))

def aim(position,target,lens=40,ortho=None):terrain_scene.aim(position,target,lens,ortho)
def light(state):
    preset='moonlit' if state!='neutral' else 'neutral';terrain_scene.light(preset)
    mat=bpy.data.materials.get('fv_anchor_rock');gain=mat.node_tree.nodes.get('island_cluster_state_gain') if mat else None
    if gain:
        value=1.15 if preset=='moonlit' else .95;gain.outputs[0].default_value=(value,value,value,1)
def phase(seconds=0,alert=False):
    t=seconds%4;theta=math.tau*t/4
    terrain_scene.water_phase(t)
    strength=bpy.data.materials['fv_warning'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];value=3 if alert and int(t*2)%2 else 0
    if strength.default_value!=value:strength.default_value=value
    # Both ordinary windows and amber source emission remain constant through warning cycles.
    strength=bpy.data.materials['fv_window'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    if strength.default_value!=2:strength.default_value=2
    for ob in bpy.data.objects:
        if 'warning_power' in ob:
            value=ob['warning_power'] if alert and int(t*2)%2 else 0
            if ob.data.energy!=value:ob.data.energy=value
        if ob.get('cluster_geometry'):
            pivot=Vector((-600,-700,44));ob.matrix_world=Matrix.Translation(pivot+Vector((0,0,.15*math.sin(theta))))@Matrix.Rotation(.008*math.sin(theta),4,'Z')@Matrix.Translation(-pivot)
        elif 'mote_phase' in ob:ob.location=(.55*math.sin(theta+ob['mote_phase']),.4*math.cos(theta+ob['mote_phase']),.23*math.sin(theta+ob['mote_phase']))
        elif 'animated_filament' in ob:
            z=.012*math.sin(theta+ob['animated_filament']);R=Matrix.Rotation(z,4,'Z');pivot=Vector((-600,-700,0));ob.matrix_world=Matrix.Translation(pivot)@R@Matrix.Translation(-pivot);ob.location.z=.15*math.sin(theta+ob['animated_filament'])
        elif 'packet_route' in ob:
            route=[Vector(v) for v in json.loads(ob['packet_route'])];lengths=[(b-a).length for a,b in zip(route[:-1],route[1:])];total=sum(lengths);s=((t/4+ob['packet_phase'])%1)*total;remaining=s
            for a,b,length in zip(route[:-1],route[1:],lengths):
                if remaining<=length:dest=a+(b-a)*(remaining/length);break
                remaining-=length
            fade_distance=min(15,total*.15);fade=max(.02,min(1,s/fade_distance,(total-s)/fade_distance));start=Vector(ob['packet_start']);ob.matrix_world=Matrix.Translation(dest)@Matrix.Diagonal((fade,fade,fade,1))@Matrix.Translation(-start)
            if ob.get('cluster_packet'):
                pivot=Vector((-600,-700,44));ob.matrix_world=Matrix.Translation(pivot+Vector((0,0,.15*math.sin(theta))))@Matrix.Rotation(.008*math.sin(theta),4,'Z')@Matrix.Translation(-pivot)@ob.matrix_world

def pad_frame(name):
    pad=CONTROL['fixed_site']['bridge_landings'][name];p=[Vector((*v,35)) for v in pad['corners_world_xy']];return (p[0]+p[3])/2,(p[3]-p[0]).normalized(),(p[1]-p[0]).normalized()
def cases():
    result={}
    for name,dx,dy in [('south',0,-1),('southeast',1,-1),('east',1,0),('northeast',1,1),('north',0,1),('northwest',-1,1),('west',-1,0),('southwest',-1,-1)]:
        n=Vector((dx,dy,0)).normalized()
        for state in ['neutral','moonlit']:result['exterior_'+name+'_'+state]={'position':list(CENTER+n*1300+Vector((0,0,870))),'target':list(CENTER),'lens':46,'ortho':1130,'light':state}
    result['plan']={'position':[-825,-725,2200],'target':[-825,-725,35],'ortho':1130,'light':'neutral'}
    for name,dx,dy in [('south',0,-1),('east',1,0),('north',0,1),('west',-1,0)]:result['elevation_'+name]={'position':[-825+dx*2200,-725+dy*2200,75],'target':[-825,-725,75],'ortho':1100,'light':'neutral'}
    # Compound profiles supplement the honest terrain-occluded assembly views.
    compound=['KEEP','B1','B2','C','D','WALLS','RESERVOIR','YARD','AETHER','CONDUITS','TRESTLES']
    for name,dx,dy in [('south',0,-1),('east',1,0),('north',0,1),('west',-1,0)]:
        result['compound_elevation_'+name]={'position':[-825+dx*2200,-725+dy*2200,70],'target':[-825,-725,70],'ortho':800 if dy else 700,'light':'neutral','isolate':compound}
    for state in ['neutral','moonlit']:
        for name in ['Merovar','Damar']:
            o,a,b=pad_frame(name);result['approach_'+name.lower()+'_'+state]={'position':list(o-b*40+Vector((0,0,2.4))),'target':list(o+b*29+Vector((0,0,12))),'lens':28,'light':state}
            owned=['GATE_'+name.upper(),'BRIDGE_'+name.upper()];prefix='gate_'+name.lower()
            result[prefix+'_side_'+state]={'position':list(o-a*90+b*30+Vector((0,0,16))),'target':list(o+b*30+Vector((0,0,16))),'ortho':80,'light':state,'isolate':owned}
            result[prefix+'_rear_'+state]={'position':list(o+a*45+b*105+Vector((0,0,80))),'target':list(o+b*30+Vector((0,0,16))),'lens':45,'light':state,'isolate':owned}
            result[prefix+'_top_'+state]={'position':list(o+b*30+Vector((0,0,250))),'target':list(o+b*30),'ortho':80,'light':state,'isolate':owned}
        detail={
            'courtyard_overview':([-1055,-850,100],[-760,-600,60],32),
            'courtyard':([-1030,-800,37.4],[-760,-615,62],24),
            'reservoir_exterior':([-790,-905,120],[-600,-700,48],34),
            'reservoir_interior':([-670,-785,95],[-600,-700,41],28),
            'reservoir_floor':([-625,-720,53],[-590,-680,36],35),
            'reservoir_inlet':([-640,-785,75],[-548,-610,53],45),
            'pylon_detail':([-590,-832,58],[-600,-797,54],35),
            'keep_detail':([-940,-685,80],[-855,-584,72],40),
            'heraldry_detail':([-855,-650,88],[-855,-586.3,87],42),
            'extraction':([-495,-260,135],[-330,-230,102],45),
            'extraction_context':([-490,-490,160],[-330,-230,98],38),
            'extraction_anchor':([-455,-280,104],[-379.7346,-235.145,75.0281],40),
            'trestle':([-560,-460,90],[-445,-411,61],38),
            'compound_gate':([-840,-1090,37.4],[-840,-1042,50],22),
            'cast_calibration':([-847,-762,38.2],[-848,-750,36.1],40),
            'cast_middle':([-847,-790,39],[-848,-750,38],40),
            'cast_far':([-848,-875,45],[-848,-750,40],40),
            'island_context':([-3300,-3000,1600],[-450,-350,180],42),
        }
        for name,(p,q,lens) in detail.items():result[name+'_'+state]={'position':p,'target':q,'lens':lens,'light':state,'cast':name.startswith('cast_')}
    result['moonlit_alert']={**result['exterior_southwest_moonlit'],'alert':True,'seconds':.5}
    result['warning_detail']={'position':[-1170,-1065,68],'target':[-1185,-1035,65],'lens':40,'light':'moonlit','alert':True,'seconds':.5}
    return result

def hidden(name,value):
    col=bpy.data.collections[name]
    if col.hide_render!=value:col.hide_render=value

def isolate(components=None):
    layer=bpy.context.view_layer.layer_collection
    for name in ['TERRAIN','FITTED_GEOLOGY','SCRUB','SEA']:
        col=layer.children.get(name)
        if col and col.exclude!=bool(components):col.exclude=bool(components)
    for ob in bpy.data.collections['FIRE_VEINHOLD'].objects:
        value=bool(components) and ob.get('component') not in components
        if ob.hide_render!=value:ob.hide_render=value

def pose_case(case):
    isolate(case.get('isolate'))
    hidden('RESERVATIONS',True);hidden('CAST_DIAGNOSTIC',not case.get('cast',False))
    light(case['light']);phase(case.get('seconds',0),case.get('alert',False));aim(case['position'],case['target'],case.get('lens',40),case.get('ortho'))

def pose_motion(segment,index):
    isolate()
    duration=CFG['motion'][segment];p=index/(duration*60);t=index/60
    hidden('RESERVATIONS',True);hidden('CAST_DIAGNOSTIC',True)
    light('moonlit');phase(t,segment=='alarm_cycle')
    if segment=='elevated_orbit':
        angle=math.radians(225)+(math.tau*p if index!=round(duration*60) else 0);aim(CENTER+Vector((1300*math.sin(angle),1300*math.cos(angle),870)),CENTER,46,1130)
    elif segment=='low_orbit':
        angle=math.radians(225)+math.pi*p;aim(CENTER+Vector((1000*math.sin(angle),1000*math.cos(angle),105)),CENTER+Vector((0,0,5)),38)
    elif segment=='reservoir_sweep':
        angle=math.radians(215+70*p);target=Vector((-600,-700,43));aim(target+Vector((165*math.cos(angle),165*math.sin(angle),95)),target,32)
    elif segment=='alarm_cycle':pose_case({**cases()['exterior_southwest_moonlit'],'seconds':t,'alert':True})
    else:raise ValueError(segment)
