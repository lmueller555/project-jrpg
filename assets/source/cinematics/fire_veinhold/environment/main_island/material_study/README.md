# Blender coastal materials and lighting study

This is a diagnostic **100 × 60 m** coastal material bay with terrace Z +35 m
and sea datum Z 0 m. It establishes the scene, six reusable materials, fixed
neutral/night lighting and cast/pixel calibration. The wider sample face makes
cliff structure readable beside the reference's panoramic close-up. It is not
a placement at a new geographic location or acceptance of the complete island.

Follow the [central standard](../../../../../../../docs/REFERENCE_TO_3D_STANDARD.md)
and [approved reference package](../reference/README.md).
[reference_contract.json](reference_contract.json) pins the scope, source art,
signature features, measurements and explicit future scope before acceptance.

## Reproduce locally

Official Blender 4.3.2 (build `32f5fdce0a0a`, with OpenImageDenoise),
and Python with Pillow and NumPy are authoring dependencies; Pygame alone
plays the exported study. FFmpeg with libx264 is required only for the local
review-video capture; it is not a game playback dependency. All commands run
locally; no GitHub Actions are used.
From the repository root:

```sh
export BLENDER_BIN=/path/to/blender-4.3.2-linux-x64/blender
STUDY_SOURCE=assets/source/cinematics/fire_veinhold/environment/main_island/material_study
python tools/prepare_fire_veinhold_material_textures.py --check
python tools/build_fire_veinhold_material_study.py --mode proof --output /tmp/jrpg-material-raw
python tools/build_fire_veinhold_material_study.py --mode render --output /tmp/jrpg-material-raw
"$BLENDER_BIN" -b "$STUDY_SOURCE/material_study.blend" --python-exit-code 1 --python "$STUDY_SOURCE/capture_cast_motion.py" -- --output /tmp/jrpg-material-raw
python tools/export_fire_veinhold_material_study.py --raw-dir /tmp/jrpg-material-raw
python tools/check_fire_veinhold_material_study.py
python tools/capture_fire_veinhold_material_study.py
python tools/compare_fire_veinhold_material_study.py --blender "$BLENDER_BIN"
python tools/analyze_fire_veinhold_material_motion.py --chronology-dir /tmp/jrpg-material-chronology
python tools/play_fire_veinhold_material_study.py
```

`--segment neutral`, `moonlit` or `water_loop` and `--start`/`--stop` allow
independent render ranges. Endpoints are inclusive samples: 241 frames cover
240 intervals / four seconds. The Gallery repeats the four-second water loop twice to expose its seam.
The final water endpoint repeats phase zero;
the time-varying wave and 4D-noise inputs form a continuous periodic function.
The optional chronology directory retains every played frame in ordered,
logical-size contact sheets outside Git; their hashes appear in the temporal
report. Run the wall-clock playback benchmark after offline render and encoding
jobs finish. Capture timings under that contention are not an idle playback
benchmark.

`scene_config.json`, `build_scene.py`, packed `material_study.blend` and the
texture atlas retain editable production inputs. The builder uses metric UVs,
Closest sampling, fixed Cycles seed19, 32 maximum /16 minimum adaptive samples,
OpenImageDenoise, CPU rendering and separate diffuse-fill and
visible-sky backgrounds. The saved default camera/light transforms remain in the blend; named inspection
poses and moving-camera paths are defined in `build_scene.py` and exported in the
playback manifest.
The moon disk and directional key share one world direction. Sampling, lighting,
palette and budget values are recorded in the configuration.

`textures/pixel_atlas_source.png` retains the ImageGen authoring source created
against the approved sheet (generation ID in the config). The preparation tool
exports its exact nearest 256×256 production `pixel_atlas.png`; Blender loads and
packs those same PNG bytes. `pixel_water_source.png` similarly retains the authored
blue water albedo, prepared as `pixel_water.png`; it contains no painted moon path.
`pixel_basalt_source.png` retains the dedicated clustered mineral/weathering
albedo, prepared as `pixel_basalt.png`. Dry and wet basalt share that geological
color source; wet rock changes tint and response. Cliffs and talus have fractured, offset volumetric fragments, chipped crowns,
receding benches and real gaps; scrub uses rounded individual leaf surfaces and
short dry tufts with narrow segmented gold tips. Mostly intact cap plates mix
with shallow asymmetric chips and selective pale rim facets. Wet bands follow irregular geological edges, and shore foam follows
the outer solid waterline rather than every hidden prism boundary. Foam
boundaries use the shoreline tangent so steep segments retain upward normals.

Water is a true sea-level surface with periodic masked bump normals. Its
retained ImageGen crest control map supplies thin curved, broken pixel groups,
separate from the fine blue albedo. Exact nearest production preparation and
Closest sampling preserve that structure. The mask is Non-Color data driving
both non-emissive pale crest color and a physically view-dependent reflective
lobe; no moonlight path is painted into either image. The fixed world heading
is shared by color, crests and normals. Recorded near/far metric lookups keep
groups readable, while distant diffuse normal/color fades avoid unresolved
value grain. Generation provenance is in `textures/crest_mask_generation.json`;
all material values are recorded in config and checked on the saved scene.

Broad basalt sidewall weathering is restrained toward charcoal. Sparse warm
mineral islands use a fixed world-space field favoring vertical groups, fading
beyond 45m to avoid distant speckling. Selected pale-blue rim facets remain
separate from broad cap planes and readable dark recesses.

The local export derives **one fixed 128-color palette** from all lossless proof
renders and pinned actors, then applies it without dithering to every stored
logical frame. Separate material, foliage, actor and sky ramps prevent small but
important color groups from being lost to dominant ground colors. The
palette is pinned in `palette.json`; it never adapts per frame. A separate cast camera script opens the same frozen `.blend`, unhides the pinned
alpha cards, and captures a two-second lateral sweep under each light. Its own
`cast_source_freeze.json` binds that camera script/config to the original frozen
source before capture; it never saves or modifies the source scene.

Raw Cycles RGB
renders remain outside Git for comparison. This declared color treatment keeps
pixel clusters consistent and bounds the retained bank's size. Delivery enlarges
480×320 exactly 2× to 960×640 using nearest sampling, at a 60 Hz clock.

`source_freeze.json` is written after saving the packed source and before rendering.
It binds the builder, configuration, `.blend`, production/authoring textures and
pinned references. A render refuses changed inputs. Raw render reports bind every
PNG to that source freeze and `.blend`; export rejects stale or incomplete banks.
The final review freeze separately binds source, delivered frames, tools and actual
Gallery evidence. Review reports cite that exact final digest.

To verify the saved artifact independently of rebuilding:

```sh
"$BLENDER_BIN" -b assets/source/cinematics/fire_veinhold/environment/main_island/material_study/material_study.blend --python-exit-code 1 --python assets/source/cinematics/fire_veinhold/environment/main_island/material_study/inspect_scene.py
python tools/verify_fire_veinhold_saved_scene.py --blender "$BLENDER_BIN" --raw-dir /tmp/jrpg-material-raw --output /tmp/jrpg-saved-scene-check
"$BLENDER_BIN" -b "$STUDY_SOURCE/material_study.blend" --python-exit-code 1 --python "$STUDY_SOURCE/check_shader_regression.py" -- --output /tmp/jrpg-shader-regression.json
```

The read-only inspector checks actual geometry, groundedness, outward normals,
wet-material slots, packed PNG byte identity and non-emissive materials. The
reproduction command opens the saved `.blend` without the builder, renders its
default moonlit coast, and requires exact RGB equality to the production proof.
The shader regression runs the same inspector on the actual saved scene, then
recreates the old unmasked-wave connection in memory and requires its specific
rejection. It never saves the counterexample or changes production inputs.

## Cast and review presentation

Existing Lucan, Iselin and Crown soldier frames and their original anchors are
pinned. Their diagnostic card heights are calibration parameters, not character
canon. Camera-facing alpha cards retain the source color artwork through an
unlit image shader, as the game's sprite layer does. These cards are not new
character animations and are excluded from the non-emissive terrain requirement.
A real foreground rock exercises occlusion. Near/middle/far comparisons show how
each existing sprite reads on the same ground under neutral and moonlit scenery.

The isolated Gallery entry offers matched material/coast/ground/cast views across
26 still cases and five motion studies (72 seconds total; the water
loop repeats twice). `[` and `]` select studies; P pauses; R recreates the
Gallery preview; Esc returns to the catalogue. Reduced Motion holds a representative
frame during each moving case. Smaller Gallery viewports center the picture at
the largest fitting integer pixel scale; windows too small for the logical image
request enlargement rather than crop or stretch the artwork. Save/settings restoration belongs to the existing
isolated Gallery session. The original opening and its exported banks are intact.

## Acceptance and storage

[Local review evidence](../../../../../../../docs/reviews/fire_veinhold_material_study/README.md)
records the frozen candidate, actual game captures, technical checks and three
independent reviews under the central standard. A reference-art approval or a
successful render is not a 3D acceptance result. Scope covers this material bay,
not the full island, structures, action or movie delivery.

Combined new source/playback media budget: 64 MiB. Decoded 8-bit material image
budget: 64 MiB. Playback cache: at most 16 logical frames. Temporary raw frames,
Blender backups, caches and unsuccessful candidates are not tracked.

Material proofs discard the Cycles persistent cache between full collection
visibility changes; continuous camera sequences retain it. Raw sample-floor
checks reject the observed black-background regression before export.

The 22 protected water entries allocate 18 to near material samples and 2 per
light state to far-water controls: `cast_far` logical x0–480/y68–90 together
with the sea-only coast crop x0–70/y24–90. This keeps quiet distant values in
their own close ramp. One fixed palette is shared across every case and frame.

Offline motion renders process water first so its complete loop can receive
provisional inspection while the remaining camera sweeps render. Playback
order stays as authored; final approval requires the complete common freeze.

Export maps each raw RGB value to its exact squared-RGB-nearest entry in the
shared 128-color palette. An offline 24-bit cache avoids Pillow's approximate
lookup, which amplified quiet far-water variation into grain. Mapping is global,
frame-order independent, and uses no spatial filtering, dithering or adaptive
palette. Far-water training uses both the cast-far and coast sea-only crops
recorded in scene_config.json.
