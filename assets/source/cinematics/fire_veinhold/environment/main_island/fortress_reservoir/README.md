# Fire Veinhold fortress and reservoir

Editable cinematic scenery built against the [approved reference package](reference/README.md).
The [reference-to-3D standard](../../../../../../../docs/REFERENCE_TO_3D_STANDARD.md)
owns acceptance. The [conversion contract](reference_contract.json) pins the
reference target, features, current scope, tolerances and budgets. The separate
[review record](../../../../../../../docs/reviews/fire_veinhold_fortress/README.md)
owns the candidate's evidence, technical findings and independent decisions.
Reference approval and scenery-conversion acceptance are separate records.

## Source and assembly

`fortress_reservoir.blend` contains the authored architecture, machinery,
paving, service props and operating effects. `fortress_assembly.blend` is the
saved presentation scene. It links the accepted island's heavy land/geology/scrub
collections, incorporates the owned fortress geometry, and retains local copies
of the accepted sea, sky, lights and original diagnostic cast for phase control.
It does not contain another full local copy of the terrain geometry.

The original island source remains unchanged. Assembly lighting/sea overrides,
new materials, effect clocks and inspection cameras belong to this candidate and
are covered by its own review. Small fixture illumination uses fixed world-space
lights; none follows the inspection camera. Local warm practicals and declared
aether illumination sampling aids preserve material readability. Stone, steel,
slate, copper and cloth do not use emission. Direct sampling of steady amber window/aether meshes
is disabled; their visible emission is retained and their local illumination is
represented by the recorded practical/field lights. Warning glass retains its
declared emission response alongside the synchronized contained spots.

The original flat pixel atlas and prompt provenance are retained in `textures/`.
Its four UV quadrants supply masonry, steel, slate and bronze, with Closest
sampling, stable metric UVs and controlled material ramps. Slate uses 28 m
UV repeats and steel 24 m, with restrained tint mixing to keep courses and plate
groups readable rather than subpixel stippling. Images are packed
in the editable source, and original texture files remain reproducibility inputs.
The existing cast artwork is unchanged and used only for appearance/occlusion
calibration, with near, middle and far inspection framing.

## Geometry and interfaces

Units are metres; X east, Y north, Z up and sea level zero. The compound's
750 × 650 m reservation remains on +35 m ground at world origin (−1200, −1050).
Every building retains the approved footprint and overall height. The keep's
70 m apex belongs to its raised heraldic bay and two rear turret crowns; two
front turret crowns reach 32 m. The main hall shoulder is 40 m; a narrower setback clerestory supports
44 m eaves and a steep 65.5 m slate ridge surface (66 m with ridge trim). These secondary forms are recorded before final scoring.

The reservoir has a 220 m outer envelope, including base and buttresses, and
160 m nominal floor/rim opening. Floor +36 m, rim +55 m and pylon tops +67 m are
absolute. Fitted gallery, stairs, columns and brackets occupy its outer service
band; they do not redefine the nominal rim diameter as an empty gameplay
collision cylinder. The central 74 m radius field remains clear of service
structure above floor relief. Actual geometry measurements survey the rim
outside the two inlet penetrations and explicitly inspect the central field.

Two 8 m nominal outer-barrel conduits have 12 m centre spacing, reinforced
couplings, actual inlet penetrations and grounded trestles. Local bands and
flanges are secondary projections. The extraction head follows the 96 × 70 m
portal-local concept envelope. Its two bored machine ports meet the fixed
(+102 m) outlet control; the machined housing, service deck, ladder and stepped
anchors fit the existing hillside. Its rear coupling deliberately embeds into
rock. No terrace, island coastline or volcano is reshaped to fit the head.

The two detached bridgeheads use the real pad frames and retain their
44 × 36 × 32 m envelopes. The 18 × 8 m minimum traffic prism stays clear beneath
the raised arch spring. Their local approach paving covers the passage, with
an 8 mm surface skin over the +35 m structural deck. Complete bridge spans,
mainland endpoints and cross-island road grading remain future work.

Court paving uses a 6 mm owned surface overlay inside the existing walls, with
selected ash beds, raised service paving and loading props. All 24 m compound
service routes remain clear. These are cinematic construction clearances, not
new gameplay movement/collision integration.

## Presentation and operation

Official Blender 4.3.2 build `32f5fdce0a0a`, Cycles CPU, fixed seeds and the
recorded sample/thread settings produce 480 × 320 logical RGB pictures at
60 Hz. Export uses one fixed 256-entry palette: protected accepted terrain,
water, sky and cast ramps plus architectural ramps trained from actual
material-ID masks in both lighting states. Quantization uses exact 24-bit
nearest-colour mapping. Game presentation enlarges exactly 2× to 960 × 640 with
nearest sampling; ordinary embedded windows may show the full 1× picture with
letterboxing. Blender is not required to play the Gallery study.

Eight elevated views use consistent isometric framing for the illustrative
references. Ground, detail and low-orbit views use perspective. Plan/elevation
views and actual-mesh sections expose the measured construction. Lens recovery
from the generated paintings is not claimed. The moon stays at world azimuth
120°, elevation 15°, apparent diameter 0.8°.

`fortress_scene.phase(seconds, alert)` drives water, suspended branching aether,
coherent junctions, travelling packets and separate red warning fixtures.
Amber power and ordinary windows retain constant source strengths. The normal
and alert studies use the same source architecture. The four-second operating
study includes four complete one-second warning cycles. Reduced Motion uses
an authored still, with steady warning illumination for the alert study.
The source scene's declared clock origin is frame 1; procedural inspection
rendering evaluates explicit 60 Hz times rather than relying on UI scrubbing.

The final inspection paths are a 12-second elevated 360° orbit, five-second
low 180° orbit, four-second reservoir sweep and four-second operating study.
Source banks retain inclusive endpoints; playback omits duplicate terminal
pictures. The first and last paths require actual rendered loop closure.
They are inspection paths, not replacements for the opening's authored shots.

## Local production and review

From the repository root, with the existing authoring dependencies installed:

```sh
python tools/build_fire_veinhold_fortress.py --blender "$BLENDER_BIN" --mode build
python assets/source/cinematics/fire_veinhold/environment/main_island/fortress_reservoir/asset_contract.py
python tools/prepare_fire_veinhold_fortress.py --blender "$BLENDER_BIN" --raw /tmp/jrpg-fortress-raw --chronology /tmp/jrpg-fortress-chronology --stop-after-stills
python tools/prepare_fire_veinhold_fortress.py --blender "$BLENDER_BIN" --raw /tmp/jrpg-fortress-raw --chronology /tmp/jrpg-fortress-chronology --reuse-stills
python tools/review_fire_veinhold_fortress.py gate
```

Preserve an accepted source/packet before rebuilding; a changed candidate
requires new evidence and independent review. Rendering/capturing the saved
source is distinct from rebuilding it. `--stop-after-stills` is explicitly
incomplete and cannot satisfy the final gate. Reuse requires matching source
and render bindings; `--reuse-complete-motion` additionally permits complete
matching motion segments. A partial segment must be completed explicitly.
Preparation never creates reviewer scores, publishes, merges or runs Actions.

The source freeze binds approved references, model/assembly, textures, scripts,
configuration and inherited rendering inputs. A documented historical README
link/status change from reference PR #698 is pinned separately from its earlier
terrain record; historical terrain approvals are not rewritten. Derived palette
metadata binds the same raw-render source freeze and is separately pinned by
export, capture and the final review freeze.

The final packet includes actual-mesh dimensions/sections, deliberate damaged
geometry controls, raw still proofs, semantic masks, native Gallery comparisons,
normal/Reduced Motion/ordinary-window captures, all motion frames and a captured
Gallery movie, wall-clock timings, exact saved-scene reproduction, focused tests
and three independent reports. Numeric-envelope overlays are labeled separately
from approximate painted-reference comparisons; they are not claimed as
pixel-exact contour registration of generated artwork.

In game: **Title → Gallery → Scene Studies → Fire Veinhold — Fortress & Reservoir**.
Brackets select studies, P pauses, R restarts and Esc returns. The isolated entry
preserves saves/settings. The active opening, New Game, characters/actions,
weapons, interiors, smoke/weather and audio remain separately scoped work.

Budgets: 750,000 added evaluated triangles; 3 million for the complete assembly;
32 MiB added/64 MiB total decoded textures; 96 MiB for fortress source, approved
references and playback bank was the initial disk planning target. The linked
review record owns the measured final delivery cap. Other limits are 16 cached
logical frames, 16.667 ms p95 Gallery draw time and 60 seconds p95 offline
rendering under the recorded authoring setup.
Retain final source and required evidence. Keep failed banks, raw motion caches,
full disposable chronology sheets and Blender backups outside Git.

The courtyard illustration is compared with the explicitly elevated `courtyard_overview` camera; a separate 2.4 m eye-height courtyard view is retained because the 20 m reservoir rim physically occludes its floor from ground level. Both close machine and wide terrain-context extraction views are mandatory. The two feed bores are tested on actual housing geometry, including a plugged-port negative control.

Assembly fitting retains the accepted terrain file and all surviving linked geology object IDs. Only three measured coastal stones (`coastal_lip_stone_1132`, `coastal_lip_stone_268`, `coastal_lip_stone_272`) are omitted locally where they intersect the bridge decks. Their original bounds and reasons are saved in the assembly; the full visible assembly is tested for 18 m approach clearance. No source landform is reshaped. The compound-gate camera sits beyond an existing foreland boulder rather than removing it. Twelve general geometry/camera defects plus buried-warning-lens and coincident-cap controls must fail for their intended reasons; black images and cropped heraldry cannot pass the evidence pipeline.

Sequential motion rendering avoids reapplying an unchanged lighting preset and unchanged collection visibility; standalone posing always reapplies its lighting. Sampling, engine, geometry and explicit 60 Hz frame coverage remain the same.

Local bridge deck samples cover the full steel stub and its transition to the pad paving, including the final 9–12 m segment; a removed-segment negative control must fail the actual mesh-raycast checks.

Each bridgehead also has isolated side, elevated rear and top views in both light presets, supplementing its assembled ground approach. Isolation hides only neighboring scenery and other owned components for that inspection; render reports record the actual visible component set and excluded collections. Full-scene views and motion restore every component.

The intake sockets reuse a local copy of the pinned island basalt shader, linked to the accepted texture inputs, with the same neutral/moonlit gain controls. Faceted rock geometry and irregular top edges distinguish them from dressed concrete. Pylon bodies/caps face radially so all eight outward banners and windows remain exposed; gate cloth sits clear of the shaft faces.

The court uses separate textured forecourts and exposed accepted ash rather than a uniform surface. Low bed edges, ordinary loading barrels and basalt rubble avoid route/door envelopes. Wall piers and steady slit windows, plus lower ring-wall windows between reservoir pylons, supply repeated architectural detail. Gate prototypes distinguish tall inner banner/cupola towers, lower outer warning shafts, raised central cupolas and modeled side entries/canopies. Calibration cast position includes the 0.12 m service-paving height; source character artwork remains unchanged.

Suspended aether uses individually modeled amber motes and bright junctions over fine smooth connecting strands, sized for native 480 px visibility. Bounded four-second drift keeps every mote within the approved hover band. Warm service paving separates routes from dark court stones and exposed ash. Unchanged window/warning strengths are not reassigned during sequential rendering; state values remain identical.

Four explicitly isolated compound elevation views supplement the original assembled context elevations, whose accepted foreground landforms can obstruct the architecture. These companions use unmodified orthographic proportions and hide neighboring terrain and detached bridgeheads only for inspection. Every beacon lens has a declared local outward/downward sampling aid synchronized with the red emission, verified through the full operating clock; window strengths stay constant.

Owned dry masonry uses restrained specular response. Passage piers and bridgehead approach skins use the darker matte lining material so the fixed low moon does not wash them into pale blocks; courtyard service paving retains its separate warm material. Reflected pad bases preserve outward wedge/voussoir winding as well as box/cupola winding.

## Final inspection camera recipe

The [capture recipe](../../../../../../../docs/reviews/fire_veinhold_fortress/capture_recipe.json) is a separate frozen inspection input for the unchanged editable assembly. The production wrapper applies its southern180-degree low arc through `tools/fire_veinhold_fortress_capture.py`; that camera stays clear of the accepted volcano. Use the documented wrapper rather than invoking the original construction fixture's low-camera generator directly. Raw low-orbit reports bind the recipe/helper hashes and actual camera transforms; the final common review freeze binds these inputs with the source and captured media. No earlier low-orbit image is relabeled as the new capture. The completed static and elevated renders retain their original camera/source bindings.

`tools/audit_fortress_capture_path.py` checks every one of301 low-camera positions against actual terrain height, keep/reservoir sightlines and projected compound bounds. The original northeast arc is a deliberate rejected control. The measured report lives beside the other final review evidence.

## Architecture and material calibration

The exterior porch is cut through the actual hall and heraldic-bay volumes and closed by its recessed door. A mesh-raycast depth check and a deliberately filled-porch control guard that volume. The footprint and raised stair/landing stay inside the keep reservation. The steep roof sits on a narrower setback tier.

Gate lanterns/cupolas have stepped crowns, a distinct central peak, segmented metal arch keys and a projecting keystone. Passage fixtures are above the8m traffic clearance, with their light sources outside solid masonry. Reservoir pylons have layered sloping buttresses that taper behind the banner planes. Real low floor channels, paired ribs and hub fasteners stay below+36.3m, preserving the clear field from+37m upward. The intake has a nested frame and grounded collar/anchor hardware outside the open bores. Bearing plates stand above the measured rock-shoe top. The anchor camera gate checks actual lower-anchor vertices against a7% frame margin; the cropped-camera negative control must fail.

Paving near the original cast uses the retained hand-painted stone atlas at a6m repeat (roughly0.8m stones), with Closest sampling and stable metric UVs. Fine stone/wear contrast fades smoothly from80 to280m camera distance into quiet, low-frequency gray wear groups. There are no large artificial slab joints; the logical picture is never blurred. Slate, vessel blocks and bronze caps retain their stable world-metric surface groups. Near/middle/far captures and complete camera studies must verify this finish.

Charcoal cloth has broad4m fold shading and restrained0.65/0.50m clustered warp/weft marks. Thread contrast is25% and fades50..140m; it has no masonry courses or mortar joints. Cloth training masks contain actual fabric, separate from hard-surface edge accents.

Palette training preserves all128 inherited terrain/cast/sky entries, including their indices. Within256 colors it reserves measured neutral-gray, cool-blue slate and moderate brown-shadow value ramps, then trains separate stone, paving, metal, copper, amber, cloth and warning groups. The ramps use actual captured colors; shaded inherited ground is included because open pipe bores expose it. Regression shades guard slate-to-mauve and brown-to-burgundy encoding damage. The policy helper hash and source/palette/mask bindings accompany calibration. Color checks supplement native visual review.

Warning glass uses normalized local UVs and stepped dark perimeter/red face/bright-core colors. Gate shafts carry3.8m housings/4.2m hoods/3.2m glass. Broad perimeter crowns carry7.6m housings/8.4m hoods/6.4m glass, giving the overview an actual readable emitting area. Corner crown top is27m and merlon tops28.25m abovegrade; the lower side-glass edge is27.44m and total tower envelope32m. The upper structural belt follows the supported shaft below the crown. The glass is not buried in its mounting platform.

Warning geometry stays inside the structural envelopes. No screen-space flare or blurred bloom enlarges the lamps. Alert strengths remain0/3, windows remain steady at2, and contained300W/55degree spot lights stay outside their housings. Chamber junction practicals supply localized warm depth. Compare the normal/alert overview and unmodified native lens close-up; every changed candidate requires fresh relevant media and three independent final reviews under the central standard.

`tools/audit_fortress_beacons.py` measures the four actual corner mounts,32m total heights,27m platforms and20 unobstructed side/upper-glass core rays. Its deliberately filled crown must fail the same visibility test, and its duplicate-cap control must fail the surface check. The bound report is `beacon_mounts.json`; visible geometry does not substitute for native alarm-state review.

The corner stone shaft ends at26.5m below the27m copper platform, leaving0.5m of cap depth. The actual-mesh audit rejects a second coincident cap surface; the diagnostic altered-in-memory image used to isolate that defect is not candidate evidence.

The six warning palette slots are trained separately from actual bright-core, active-face and unlit pixels (1/3/2). Brown value bins cover their actual0..112 luminance range. Unused gray/brown guard bins and deduplication vacancies refine measured muted ground shadows. Observed gray, brown, shaded-ground and lens face/core colors have regression guards; native review remains required. The128 inherited entries,256-color total and raw Blender source remain unchanged.

Derived palette revision3 divides the32 guard slots into10 neutral,10 cool-blue and12 warm-shadow reservations. Cool-blue value bins cover0..160 luminance, preserving rare lit-slate shades that otherwise mapped into a purple cast color. Actual low/median/high luminance pixels from the reported roof patch supplement the original gray, brown, ground and warning checks. The96 semantic slots and protected inherited entries remain unchanged. Palette/calibration and the export policy are separate from the immutable raw Blender inputs; the final common review freeze binds both. A palette correction requires fresh derived playback, Gallery evidence and independent final review, while matching raw RGB renders remain valid.
