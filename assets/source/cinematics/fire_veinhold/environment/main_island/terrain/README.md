# Main island and inactive volcano

Editable terrain conversion of the [approved reference package](../reference/README.md),
following the [reference-to-3D standard](../../../../../../../docs/REFERENCE_TO_3D_STANDARD.md).
The [pinned contract](reference_contract.json) identifies dimensions, signature
features, required views and budgets. The central standard owns scoring and
acceptance. Historical approvals of the reference art and material bay remain
historical; they do not approve this terrain conversion.

## Construction and interfaces

The scene uses metres: X east, Y north, Z up and sea level 0. The closed analytic
backing preserves the measured 3,600 × 2,800 m coastline, offset cone, asymmetric
620/560 m rim, 480 × 360 m opening, 500 m floor, 264 × 198 m flat center and broad
113 m southeast knoll. `reference_surface.py` extracts the approved height
function without running its sheet exporter. Coastal weathering stays within
the declared backing tolerance and avoids construction interfaces.

Actual volumes supply cliff shafts and lower benches, filled crater walls with
interrupted shelves, talus and partly buried knoll exposures. The measured flat
center remains clear of wall intrusions. Short chipped knoll columns share uneven bedrock feet and intersect the
curved backing. Terminated groups taper into ash, with unequal fracture widths,
heights and slight lean. Gaps retain ash; the original 113 m crest remains visible. `geology_finish.py` adds small real edge planes and thin inverted hulls.
It preserves UVs and surface attributes and gives every outline face its single
valid outline material.

`midscale_detail.py` adds regional rock-and-scrub groups, short exposures along
existing gully banks and secondary bedrock fingers. Longer embedded heads and
low terrain-following feet connect selected bank sections, tapering into ash. The separate knoll relief
module owns its connected shelf groups. Low scrub crowns retain real height.
These are real geometry. They leave quiet ground between groups and preserve
protected areas. The original cast remains a static style/occlusion diagnostic;
its source artwork is unchanged.

The 750 × 650 m fortress terrace remains level at 35 m and contains the entire
220 m reservoir reservation. Both 50 × 60 m bridge pads retain 18 m clear future
decks and 12 m inland buffers. The lower-flank intake at (−330, −230) retains its
82.0944 m analytic surface. Its 8 m authoring guard excludes dressing without
defining future machinery size. Actual transformed bounds are checked, and the
intake clearance pass runs after all dressing is added.

All visible rock meshes, including generic loose talus and outline shells, are
constrained in world space to 0.75 m from the approved coast trace, within its
predeclared 1 m tolerance. Shared prototype data is copied before an individual
instance needs clipping. Sea-datum vertices and edge midpoints are checked in
both directions against the approved contour. Seafoam is ocean detail and is
excluded from the land-rock footprint audit.

Two shallow branched fissures cut the northwest crater floor. No lava is
authored. Fortress/reservoir/intake machinery, full bridges, mainland and other
islands, steam/weather, character actions, audio and opening-sequence replacement
are separate work. This is cinematic scenery, not a playable collision world.

## Pixel materials and lighting

The accepted material study supplies packed pixel images, baseline material
nodes and unchanged original cast art. Surface images use Closest sampling.
Metric UVs follow the dominant face plane, including steep rock faces.

`presentation_finish.py` samples the same authored basalt image at fixed
15/60/400 m scales and the ash quadrant at 25/100/600 m scales. Distance changes
blend weights between registered surface patterns; it does not move the UVs
with the camera. Quiet non-emissive planes preserve the authored pigment: steep
faces use 70% of the accepted texture within 15 m, 40% at 180 m, and 28% beyond 700 m,
with continuous weight transitions. Explicit ledge and near-horizontal cap
values retain their quieter 28% texture mix. The broad upper-cone pigment mask
is narrower and interrupted by six ash tongues; the actual cone, rim, eroded
gullies and surface height remain unchanged. Muted foreland and rust-red cone
ash remain distinct. Small bumps and real bevels complement color, rather than
replacing required geology.

`build_mineral_texture.py` authors a 64×16 RGBA atlas with three unequal finite
chip groups attached to a broken dark/warm seam. `mineral_finish.py` derives
fixed object-space distance planes from actual sharp mesh edges after all
beveling and clipping. It selects exposed cap/upper-ledge intersections, leaves
long vertical joints dark, and weakens small-rubble accents. Up to four actual
edge equations and tangents per face register the atlas; no extra polygons or
camera-following coordinates are introduced. Shared mesh instances retain
object-space registration. Width is fixed relative to the face's short edge
(maximum four local units); the longitudinal period is 24 local units with a
stable per-object phase. The packed image, generator and pixel digest are
frozen production inputs, not replacement approved reference art. All mineral
response uses albedo rather than emission. The top-down atlas rows map with
V=1−distance/width, placing the seam on the actual edge. A separate unlit saved-
shader strip probe verifies this registration and must reject reversed UVs.

Non-emissive day/night value calibration keeps charcoal recesses distinct while
retaining cool plane separation. The state gains, including the crater floor,
are explicit in `presentation_finish.py`; neutral inspection and moonlit
presentation are reproducible presets. The moon stays at world azimuth 120°,
elevation 15° and angular diameter 0.8°. Neutral inspection uses a 3.0 key,
0.45 fill and exposure 0; moonlight uses a 2.6 key, 1.25 fill and exposure +0.75.
Crater ash gains are 0.65 neutral / 1.10 moonlit. No local value lift uses emission.

Near water retains the accepted physical shader. Far water uses an analytic,
non-emissive specular approximation with the real key/view half-vector, a
periodic statistical normal field and bounded flat-normal footprint. The bump
parameter describes unresolved crest ensembles, not literal large waves.

Thirty irregular wrapped pixel crests form a deterministic scalar control mask.
Nine fixed world lookups combine widths of 50/140/350 m with depth stretches of
1/6/80. Distance and viewing angle select their blend, so grazing-view crests do
not become upright bars from an elevated camera. A contrast curve and explicit
state colors restrain broad glare. All masks share a 4 s period and 6 × 4 m
world drift. Their generator, actual PNG and provenance hash are retained.
Far structure mirror reflections require an assembly check when structures are
added; they are not claimed by this terrain study.

One fixed 128-color table is fitted to the complete material range under both
light states, protecting original cast ramps. Twenty diagnostic semantic
views select training pixels; they never replace beauty renders or game
captures. The palette and calibration are post-render inputs bound by the
playback manifest and final review freeze. They are not Blender rendering inputs.
The accepted material bay's palette remains unchanged.

Use official Blender 4.3.2 build `32f5fdce0a0a`, Cycles CPU, 32 maximum/16 minimum
samples, adaptive threshold 0.05, seed 19, OIDN and Standard color management.
Render at 480 × 320, apply exact RGB-nearest palette mapping, and present at
exactly 2× nearest, 960 × 640/60 Hz. World metres, texture pixels and screen
pixels are separate units.

## Local preflight, completion and review

From the repo root, with the normal Python asset/test dependencies and
`BLENDER_BIN` set to the official binary:

```bash
python tools/build_fire_veinhold_main_island.py --blender "$BLENDER_BIN" --mode build
python tools/prepare_fire_veinhold_main_island.py --blender "$BLENDER_BIN" --raw /tmp/jrpg-island-raw --chronology /tmp/jrpg-island-chronology --stop-after-stills
```

This first phase validates saved geometry and six deliberately damaged in-memory
controls, then renders and calibrates every still. It explicitly stops as an
incomplete preflight: no motion bank, final freeze, scores or acceptance are
created. Inspect the entire still set against the pinned art before the long
motion bake. Resume the same source and validated cached stills with:

```bash
python tools/prepare_fire_veinhold_main_island.py --blender "$BLENDER_BIN" --raw /tmp/jrpg-island-raw --chronology /tmp/jrpg-island-chronology --reuse-stills
python tools/review_fire_veinhold_main_island.py gate
```

Omit both phase flags for a single complete preparation run.
`--reuse-complete-render` requires all matching raw stills, motions and calibration;
it cannot substitute a partial render set. Still reuse verifies source, RGB,
palette and semantic-mask bindings. A staged exporter validates a complete
sibling bank before replacing existing playback files and rolls back a failed
promotion.

The complete package has 51 beauty views, two actual-mesh technical sections and
four complete 60 Hz paths: elevated 360° orbit, low 180° orbit, crater sweep and
shore sweep. Source banks retain inclusive endpoints; playback omits duplicate
terminal pictures. Close wall/outcrop views remain available alongside wider
reference-matched floor and ground-level knoll views.

Preparation also captures actual mesh masks and sections, exact default saved
scene reproduction, normal/Reduced Motion/ordinary-window Gallery evidence,
a continuous motion movie, reference comparisons, full chronological diagnostics,
idle playback timings and focused tests. Only then does it create the complete
PR freeze. The final gate additionally requires three genuine independent reports
under the central standard. Preparation never creates scores, publishes, merges
or runs GitHub Actions. Blender is not a game dependency.

In game: **Title → Gallery → Scene Studies → Fire Veinhold — Main Island &
Inactive Volcano**. Brackets change studies, P pauses, R restarts and Esc returns.
The isolated entry preserves saves/settings and does not replace New Game.

Budgets are 96 MiB for source plus playback bank, 64 MiB decoded textures,
2 million visible triangles, 16 logical cached frames and 16.667 ms p95 draw time.
The [acceptance record](../../../../../../../docs/reviews/fire_veinhold_main_island/README.md)
records actual measurements, technical checks, independent findings and limits.
Keep raw caches, Blender backups, provisional captures and failed banks outside Git.
