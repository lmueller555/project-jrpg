"""Measured, hue-preserving architectural ramps for the fixed 256-color bank.

Frequent masonry and unlit glass must not consume rare slate, shaded ground or
bright warning cores. Training uses actual captured pixels and bound material IDs.
"""
import numpy as np
from tools.export_fire_veinhold_material_study import _ramp

RAMP_COUNTS={'stone':18,'paving':16,'metal':14,'copper':18,
             'amber':16,'cloth':8,'warning':6}
NEUTRAL_SLOTS=10
COOL_SLOTS=10
WARM_SHADOW_SLOTS=12


def stratified_actual_colors(pixels,count,maximum=256):
    """Retain actual captured colors across value, including rare shades."""
    pixels=np.asarray(pixels,dtype=np.uint8).reshape(-1,3)
    if not len(pixels):raise ValueError('Missing measured ramp pixels')
    light=pixels@np.array([.2126,.7152,.0722]);colors=[]
    for low,high in zip(np.linspace(0,maximum,count+1)[:-1],
                        np.linspace(0,maximum,count+1)[1:]):
        samples=pixels[(light>=low)&(light<high)]
        if not len(samples):continue
        median=np.median(samples,axis=0)
        nearest=np.argmin(((samples.astype(np.float32)-median)**2).sum(axis=1))
        colors.append(tuple(int(v) for v in samples[nearest]))
    return colors


def architectural_palette(inherited,materials,scene_pixels):
    """Keep all128 inherited entries and reserve gray, cool-blue and brown ramps."""
    inherited=[tuple(int(v) for v in color) for color in inherited]
    assert len(inherited)==128,'Inherited terrain/cast/sky ramp must remain intact'
    assert set(materials)==set(RAMP_COUNTS),'Missing material-ID training group'
    groups={name:np.asarray(pixels,dtype=np.uint8).reshape(-1,3)
            for name,pixels in materials.items()}
    assert all(len(pixels) for pixels in groups.values()),'Empty material-ID training'
    structural=np.concatenate([groups[n] for n in ['stone','paving','metal','copper']])
    values=structural.astype(np.int16);r,g,b=values.T
    neutral=(values.max(axis=1)-values.min(axis=1)<=24)&(r<=g+3)&(g<=b+3)
    # Copper highlights can be almost red; they must not dominate the muted
    # brown shadows inside the steel bores. Reserve their measured hue range.
    # Open bores also expose shaded ground. New architectural shadows on that
    # inherited terrain need coverage even though those pixels have no owned
    # material ID. Sample their real rendered response from the complete scene.
    scene_pixels=np.asarray(scene_pixels,dtype=np.uint8).reshape(-1,3)
    shadow=scene_pixels.astype(np.int16);sr,sg,sb=shadow.T
    warm=(sr>=sg*1.65)&(sg>=sb*1.35)&(shadow.max(axis=1)<160)&(sr<=sg*2.6+2)&(sg<=sb*3+4)
    gray_colors=stratified_actual_colors(structural[neutral],NEUTRAL_SLOTS)
    brown_colors=stratified_actual_colors(scene_pixels[warm],WARM_SHADOW_SLOTS,112)
    # Near-neutral samples omit lit blue slate. Its rare middle values otherwise
    # map to a protected purple cast color, making quiet roofs look stippled.
    cool_mask=(g>=r+6)&(b>=g+8)&(b-r>=24)&(b-r<=85)&(g-r<=42)
    cool_colors=stratified_actual_colors(structural[cool_mask],COOL_SLOTS,160)
    spare=NEUTRAL_SLOTS+WARM_SHADOW_SLOTS+COOL_SLOTS-len(gray_colors)-len(brown_colors)-len(cool_colors)
    muted=(sr>=sg+5)&(sr<=sg+24)&(sb>=sg-2)&(sb<=sg+15)&(shadow.max(axis=1)<140)
    muted_colors=_ramp(scene_pixels[muted],spare) if spare and muted.any() else []
    candidates=gray_colors+brown_colors+cool_colors+muted_colors
    for name,count in RAMP_COUNTS.items():
        if name=='warning':
            pixels=groups[name];r,g,b=pixels.astype(np.int16).T
            active=(r>=120)&(r>=2*g)&(r>=2*b)
            core=active&(r>=240)&(g>=70);face=active&~core
            assert core.any() and face.any() and (~active).any(),'Warning training requires bright core, red face and unlit glass'
            candidates.extend(_ramp(pixels[core],1));candidates.extend(_ramp(pixels[face],3));candidates.extend(_ramp(pixels[~active],2))
        else:candidates.extend(_ramp(groups[name],count))
    colors=list(inherited);used=set(colors)
    # Repeated protected entries retain their original indices. Only new
    # duplicates release slots for other actually captured surface colors.
    shadow_fill=_ramp(scene_pixels[muted],16) if muted.any() else []
    mandatory=set(inherited+candidates)
    if shadow_fill:
        representatives=np.asarray(shadow_fill,dtype=np.int32)
        samples=scene_pixels[muted].astype(np.int32)
        assignment=((samples[:,None,:]-representatives[None,:,:])**2).sum(axis=2).argmin(axis=1)
        frequency=np.bincount(assignment,minlength=len(shadow_fill))
        existing=np.asarray(sorted(mandatory),dtype=np.int32)
        error=((representatives[:,None,:]-existing[None,:,:])**2).sum(axis=2).min(axis=1)
        shadow_fill=[color for _,color in sorted([(-float(frequency[i])*float(error[i]),color) for i,color in enumerate(shadow_fill)])]
    for color in candidates+shadow_fill+_ramp(scene_pixels,256):
        if len(colors)==256:break
        if color not in used:colors.append(color);used.add(color)
    colors=(colors+[(0,0,0)]*256)[:256]
    assert colors[:128]==inherited
    checks=known_color_checks(colors)
    return colors,{'protected_inherited_entries':128,'semantic_ramp_slots':RAMP_COUNTS,
                   'neutral_reserved_slots':NEUTRAL_SLOTS,
                   'warm_shadow_reserved_slots':WARM_SHADOW_SLOTS,'warm_shadow_luma_range':112,
                   'warning_state_slots':{'bright_core':1,'active_red_face':3,'unlit':2},
                   'cool_reserved_slots':COOL_SLOTS,'cool_luma_range':160,'cool_actual_colors':cool_colors,
                   'neutral_actual_colors':gray_colors,'warm_shadow_actual_colors':brown_colors,
                   'unused_guard_slots_reassigned':spare,'muted_scene_shadow_colors':muted_colors,
                   'mandatory_unique_entries':len(mandatory),'targeted_shadow_fill_colors':[c for c in shadow_fill if c not in mandatory and c in colors],
                   'known_color_checks':checks,
                   'note':'Measured gray/cool-blue/brown and muted shadow ramps supplement material training. Warning core/face/unlit pools stay distinct; deduplication vacancies prioritize underrepresented shadow clusters.'}


def nearest_color(color,palette):
    table=np.asarray(palette,dtype=np.int32)
    index=np.argmin(((table-np.asarray(color,dtype=np.int32))**2).sum(axis=1))
    return tuple(int(v) for v in table[index])


def known_color_checks(palette):
    """Protect measured slate/brown hues and the warning's face/core contrast."""
    result=[];mapped={}
    shades=[('cool_neutral_slate',(100,105,113)),('cool_slate_dark',(76,93,123)),('cool_slate_middle',(80,99,132)),('cool_slate_light',(83,104,137)),('warm_inlet_shadow',(63,32,18)),('muted_ground_light',(71,56,62)),('muted_ground_dark',(66,50,54)),('warning_red_face',(235,51,31)),('warning_bright_core',(255,91,59))]
    for role,source in shades:
        target=nearest_color(source,palette);mapped[role]=target
        error=max(abs(a-b) for a,b in zip(source,target))
        limit=4 if role.startswith('muted_ground_') else 10 if role.startswith('cool_slate_') else 12
        assert error<=limit,('Known architectural shade lost',role,source,target,error)
        if role=='cool_neutral_slate':
            assert target[0]<=target[1]+2 and target[1]<=target[2]+2,('Neutral slate shifted mauve',target)
        elif role.startswith('cool_slate_'):
            assert target[1]>=target[0]+5 and target[2]>=target[1]+8,('Cool slate shifted hue',role,target)
        elif role=='warm_inlet_shadow':
            assert target[0]>=target[1]+8 and target[1]>=target[2]+4,('Warm inlet shifted burgundy',target)
        elif role.startswith('muted_ground_'):
            assert target[0]>=target[1]+4 and abs((target[2]-target[1])-(source[2]-source[1]))<=4,('Muted ground hue lost',role,target)
        else:
            assert target[0]>=2*target[1] and target[0]>=2*target[2],('Warning red hue lost',role,target)
        result.append({'role':role,'source_rgb':list(source),'mapped_rgb':list(target),'maximum_channel_error':error,'allowed_maximum_error':limit})
    delta=sum((a-b)*weight for a,b,weight in zip(mapped['warning_bright_core'],mapped['warning_red_face'],[.2126,.7152,.0722]))
    assert delta>=20,('Warning bright core collapsed into red face',delta)
    result[-1]['core_minus_face_luma']=delta
    return result
