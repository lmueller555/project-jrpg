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

Blender 4.3.2 and Python with Pillow are authoring dependencies; Pygame alone
plays the exported study. All commands run locally; no GitHub Actions are used.
From the repository root:

```sh
python tools/build_fire_veinhold_material_study.py --mode proof --output /tmp/jrpg-material-raw
python tools/build_fire_veinhold_material_study.py --mode render --output /tmp/jrpg-material-raw
python tools/export_fire_veinhold_material_study.py --raw-dir /tmp/jrpg-material-raw
```

`--segment neutral`, `moonlit` or `water_loop` and `--start`/`--stop` allow
independent render ranges. Endpoints are inclusive samples: 241 frames cover
240 intervals / four seconds. The Gallery repeats the four-second water loop twice to expose its seam.
The final water endpoint repeats phase zero;
the time-varying wave and 4D-noise inputs form a continuous periodic function.

`scene_config.json`, `build_scene.py`, packed `material_study.blend` and the
texture atlas retain editable production inputs. The builder uses metric UVs,
Closest sampling, fixed Cycles seed, CPU sampling and separate diffuse-fill and
visible-sky backgrounds. The saved default camera/light transforms remain in the blend; named inspection
poses and moving-camera paths are defined in `build_scene.py` and exported in the
playback manifest.
The moon disk and directional key share one world direction. Sampling, lighting,
palette and budget values are recorded in the configuration.

`textures/pixel_atlas.png` is an ImageGen color atlas created against the approved
sheet (generation ID in the config). Basalt/wet basalt share its geological color
source; wet rock changes tint and response. Cliffs and talus have actual prism
volume; scrub uses small bent leaf triangles. Water is a true sea-level surface
with periodic bump normals and a non-emissive rough/reflective patch shader.

The local export derives **one fixed 128-color palette** from all lossless proof
renders, then applies it without dithering to every stored logical frame. The
palette is pinned in `palette.json`; it never adapts per frame. Raw Cycles RGB
renders remain outside Git for comparison. This declared color treatment keeps
pixel clusters consistent and bounds the retained bank's size. Delivery enlarges
480×320 exactly 2× to 960×640 using nearest sampling, at a 60 Hz clock.

## Cast and review presentation

Existing Lucan, Iselin and Crown soldier frames and their original anchors are
pinned. Their diagnostic card heights are calibration parameters, not character
canon. Camera-facing alpha cards retain the source color artwork through an
unlit image shader, as the game's sprite layer does. These cards are not new
character animations and are excluded from the non-emissive terrain requirement.
A real foreground rock exercises occlusion. Near/middle/far comparisons show how
each existing sprite reads on the same ground under neutral and moonlit scenery.

The isolated Gallery entry offers matched material/coast/ground/cast views and
three short motion studies. `[` and `]` select studies; P pauses; R recreates the
Gallery preview; Esc returns to the catalogue. Reduced Motion holds a representative
frame during each moving case. Save/settings restoration belongs to the existing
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
