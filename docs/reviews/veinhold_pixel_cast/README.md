# Veinhold: Lucan and frozen-guard pixel cast

> Historical capture archive: redundant media from this review was pruned.
> Linked removed captures use the historical-media recovery guide or a retained
> mapped revision. Capture JSON, logs and claims below describe the original run.
> Local output paths in those
> records may therefore refer to archived files. See the
> [cleanup inventory and recovery instructions](../cutscene_media_cleanup/README.md).
> The [latest complete Gallery capture](../veinhold_crown_soldier_side_integration/README.md)
> and separately reviewed [frontal candidates](../veinhold_crown_soldier_front_run/README.md)
> remain local. Re-run capture commands into a fresh review directory, or
> inspect the recorded Git revision to reproduce historical evidence.

This revision adopts the Ice Reaper cinematic's pixel-art character treatment
for Lucan and the four frozen Carcovian soldiers. It replaces their live
Veinhold appearances in the late bridge rush, frozen-guard reveal, side run,
face reveal and bridge ascent. The existing standalone gallery entries and
complete opening reel use the same updated production assets.

The approved reference is
[Lucan's ready-side drawing](../../../assets/story/ice_reaper_rescue/actors/lucan/ready_side_01.png):
a 128×128 transparent canvas, 80-pixel standing height and 64,116 anchor.
His short brown hair, silver armor, red/gold cloth, left-arm royal shield and
right-hand sword establish the model. The original Ice Reaper PNGs and action
manifests are preserved byte-for-byte. New running poses are authored whole
figures in that style; the non-looping Ice Reaper dash is not repurposed as a
continuous run.

The frozen soldiers retain closed helmets, gunmetal/charcoal armor and copper
trim. Each interrupted pose has a complete front/oblique drawing and a separate
elevated drawing. Ice uses bounded blue/white facets and dark silhouettes.
They remain motionless inside stasis. The sparse original bridge frost and
background are preserved. Three guards are visible in the held reveal, with
four retained stage planes, as before.

This is a focused cast conversion. Iselin, the accompanying Crown soldier,
live advancing guards and environment retain their previous artwork. The full
scene therefore contains both treatments until those separately reviewed
conversions are made. The rejected painted-orbit experiment is excluded.

## Animation direction and implementation

The authoritative construction rules remain in the
[sprite and animation standard](../../SPRITE_ANIMATION_STANDARD.md).
These are Lucan's local performance requirements:

| Action | Drawing/exposure plan | Required movement |
| --- | --- | --- |
| Continuous bridge run | 12 complete drawings / 800 ms, 15 new drawings/sec; four display ticks per drawing | Alternating support, compression, passing, toe-off, flight and recovery; opposite arm/leg phase; restrained shield/sword arcs; slight hair/tabard lag |
| Camera rise during run | Frontal, 30°, 45°, 60°, 80° and true overhead banks, maintaining the same gait phase | New complete views, no sprite tilts or squash. Register the projected head across view changes; retain world formation, scale and contact clock |
| Ready / guarded idle, for future shots | Reuse approved Ice Reaper poses where heading and intent fit; otherwise 4–6 authored drawings held around 150–250 ms | Small weight/breath cycle, equipment weight, settled hair; no vertical size pulse or alternating silhouette jitter |
| Shield brace / failed defense, for future shots | Reuse existing 8×180 ms brace if it tells the required action; author missing anticipation/recovery in a separate focused change | Plant feet, lower center of mass, bring shield between threat and chest, absorb recoil through knees/hips; no arm stretching or hovering feet |
| Impact / stagger, for future shots | Existing 6×100 ms impact is a reference, not a universal duration | Clear contact, torso recoil, supporting step and controlled recovery; retain one owner of sword/shield |
| Attack / turn / stop, for future shots | Plan distinct anticipation, commitment and recovery drawings for each actual camera view | Commit weight before blade arc, legible near/far overlap, natural braking step, cloth settles after the body |

A near-foot contact begins the cycle; the far-foot contact is 400 ms later.
Side and front share the existing 800 ms cycle, 4 m/s travel, phase offsets and
metal-footfall scheduling. The low side shot retains its original apparent
body size through an explicit drawing-density multiplier. Frontal/ascent
projection uses 80/1.8 source pixels per metre, independently of camera geometry.
Nearest-neighbor sampling preserves native pixels through viewport cropping
and camera scaling. Neighboring unconverted actors retain their current sampler.

The side metadata retains 24 sampling rows and the front/elevated metadata 48;
these sample clocks expose 12 actual drawings, not 24/48 independently painted
poses. Each source drawing is held four 60 Hz presentation ticks. Transition
rows continue to sample all 133 camera positions without restarting the gait.
Six authored views are deliberately discrete pixel-art views. The continuous
camera and ground/head registration carry the movement between them; there is
no blended anatomy or claim of a fully volumetric character.

Use this same native pixel density, outline weight, compact shading ramps and
whole-frame pose construction when authoring the remaining cinematic NPCs.
Convert their actual directional performances in focused changes; reducing a
painted portrait or moving a static cutout is insufficient.

## What 60 FPS means in the Ice Reaper cinematic

`main.py` targets 60 FPS and the Ice Reaper scene owner specifies 60 FPS camera
motion. Its character drawings have independent durations. Lucan's rescue dash
has six 80 ms drawings (480 ms total, non-looping); his brace has eight 180 ms
frames; his impact has six 100 ms frames. Therefore 60 FPS playback does not mean
60 new sprite drawings each second. This revision uses the same separation of
presentation cadence and deliberately held pixel-art poses.

## Sources and rebuilding

All new raw ImageGen masters, exact prompts, generation IDs, reference hashes,
uniform bank scales and per-cell registrations are retained in
[`pixel_cast`](../../../assets/source/cinematics/fire_veinhold/pixel_cast/).
`tools/export_prologue_pixel_cast.py --check` reproduces the exported drawings,
metadata and current side/front scene references. Source masters remain intact.
There are no articulated cutouts, generated limb rigs, per-frame height fitting
or interpolation between character images.

Build order:

```sh
python tools/export_prologue_pixel_cast.py
python tools/build_prologue_orbit.py --render --patch-frozen-cast --samples 16
python tools/build_prologue_orbit.py --write-recipe
python tools/build_prologue_face_environment.py
python tools/build_prologue_bridge_ascent.py --bake
```

The frozen-cast patch renders only the affected late rush and reveal. It does
not rebuild the rejected orbit experiment. Frontal and ascent pictures are
rebaked at their native 960×640 size for normal and Reduced Motion playback.

The initial near-overhead bank was rejected during native view-join review
because its torso remained too frontal. The corrected 60°/80° banks use actual
elevated camera references. The earlier nominal 60° bank is classified as 45°
by its visible anatomy. Both the rejected 80° source and its original prompt
remain as clearly named historical inputs, never live animation frames.

The final ascent bake uses an authenticated temporary environment-only cache.
Its original inputs match the committed scene; an AST comparison verifies that
only figure/provenance functions changed, and fresh renders at five camera
samples exactly match both environment images and depth. The source/output
byte checks remain enforced. `world_cache_adoption.json` records this check.
Every character composite is rebuilt from the new art for all 481 samples.

## Review and checks

The contact sheets show the actual native exported run drawings at 2× nearest
scale. `frozen_layout.png` is a source-layout diagnostic; final gallery captures
provide production pixel evidence. Their purposes are distinct.

Automated gates cover retained reference bytes, reproducible exports,
transparent cutouts, nearest sampling without invented palette colors,
four-tick exposures, shared gait phase, new-view anchor registration, observed native head continuity, front to
ascent pixel continuity, frozen/live source ownership, standalone/full-reel
parity and bounded runtime caches. Distinct anatomical image-region checks
reject a repeated static arm/leg region. They do not prove that every limb is
artistically convincing or detect every extra-limb mistake. Pose sheets,
native close views and camera/view-change sequences require visual review.

Validation results and gallery evidence are recorded in `validation.json`.
