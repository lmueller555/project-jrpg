# Main island R4 — independent visual preflight B

Reviewer: `/root/material_final_b`, independent of creator `/root`.
This is a targeted **no-score preflight**, not formal acceptance, a complete technical audit, or clearance for a full bake. No peer reports or scores were read and no candidate/evidence/repository files were modified.

I read current `AGENTS.md`, `docs/REFERENCE_TO_3D_STANDARD.md`, terrain `README.md` and `reference_contract.json`, plus the material, crater and nighttime reference notes. I directly viewed the four requested raw RGB probes at 480×320 and exact-nearest 2× copies at 960×640 written only under `/tmp/island-r4-preflight-b/`. I compared them with the approved pixel material sheet, crater/summit R2 sheet, shoreline/foreland R1 sheet, Merovar night painting and elevated WNW perspective. The pixel sheet governs finish; the older paintings still govern geology and lighting intent. These are approximate matched inspection views, not certified pixel-perfect painting projections.

The probe image identities inspected are:

| Probe | SHA-256 |
| --- | --- |
| `hero_wnw_neutral.png` | `970386a09bc68ce35c826f0e5a59d8f0b089b2029540846624258236d968684a` |
| `crater_oblique_neutral.png` | `abff8a5b33d8a4676ba945a27af8fe16376a20238c542936603de07f8154d003` |
| `shoreline_neutral.png` | `c46ad5475dca65b5de5442cfb5ad34467d9f6279914477e9985be2999910686d` |
| `merovar_night.png` | `f4f8418bef396e59817d1b0280a7ae1e338b975f14f72b5c54e638220c21d971` |

All paths above are under `/tmp/jrpg-island-r4-probe/`.

## Concrete visual priorities

### 1. The shore presents as an engineered panel wall rather than fractured basalt

**Evidence:** `shoreline_neutral.png`, particularly logical x0–480/y65–310. The view is dominated by about six enormous flat charcoal rectangles, full-height straight black vertical joints, several straight transverse joints and a near-horizontal upper edge. Fine mineral marks at the top of each panel do not create geological relief. The water/toe occupies only a narrow bottom strip, and the terrace is hidden. The resulting picture resembles a retaining wall or tiled embankment.

**Reference:** `reference/shoreline_foreland/painted_shoreline_foreland_R1.png`, panel A; pixel finish sheet dry/wet basalt rows and lower-right clustered-shading example. The characteristic form is unequal, slightly leaning/faceted prism masses, broken shelf heights, recesses and angular toe rockfall, with selected pale facet highlights. The issue is not the absence of fine painted brushwork.

**Correction:** Break long coplanar fronts into genuine unequal fracture planes with depth changes, short narrow bevels and irregular interrupted joints; introduce actual recessed clefts and a limited set of projecting/stepped toe masses within the approved coast/elevation controls. Keep highlights tied to those facets rather than repeating a mineral-mottle stripe at every panel top. Also pull back or angle the shoreline diagnostic enough to retain the top lip, water contact and some along-coast depth in frame. A close front view is useful, but cannot by itself demonstrate the reference's shelf/rockfall hierarchy. Camera reframing alone will not fix the visible rectangular masonry pattern.

### 2. The crater interior reads as a smooth banded bowl

**Evidence:** `crater_oblique_neutral.png`, logical x75–370/y60–210. The inner wall is a continuous rounded charcoal ring with an almost continuous concentric lower band. The same light/dark mineral mottle runs across the wall. The floor is correctly dry/dark in appearance, but the perimeter has little readable angular talus or broken wall-foot transition at this scale.

**Reference:** `reference/crater_summit/painted_crater_summit_R2.png`, panels C and D; the material sheet's basalt and crater ash/talus rows. The summit reference calls for real fractured walls, discontinuous natural shelves and angular rubble. A smooth bowl with two bands does not supply that geological treatment even if its measured section is correct.

**Correction:** Add larger, unequal inward-facing fracture facets and discontinuous shelves with visible depth, leaving real recesses between groups; vary shelf starts/ends and fractured wall heights locally instead of tracing uniform rings around the opening. Add a readable but restrained angular talus transition at selected wall feet. Preserve the 480×360 opening, asymmetric rim heights, floor datum and flat-center controls. The two fissures need their dedicated floor view; I cannot determine their readability from this oblique alone. Deferred steam should not be added merely to mask the wall/floor issue.

### 3. Ground/cone texture frequency and color hierarchy overpower the landform

**Evidence:** Both neutral hero and crater-oblique probes. The cone has dense, nearly continuous orange/dark radial stripes; close to the crater these become many elongated streaks of similar strength. The hero foreland carries a pervasive fine yellow-green/orange mottle. At the intended grid, much of this reads as a noisy painted carpet rather than sparse low scrub separated by broad dry ash and charcoal rock groups. The principal cone is visible, but individual geological facet/value groups are weak relative to the surface pattern.

**Reference:** Pixel sheet rust-red ash and hardy scrub rows; WNW perspective `reference/perspectives/view_01_wnw.png`; crater sheet C. The refs support rust-red erosion channels, but retain quieter ash fields, larger unequal exposed charcoal masses, occasional rock groups, and distinct low olive/yellow-green shrub islands. They do not call for uniform high-contrast streaks over almost every cone slope.

**Correction:** Reduce the contrast and coverage of the repeated radial marks/mineral mottle, group some of the orange channels into larger unequal deposits separated by quieter charcoal/ash areas, and author the far texture scale specifically for these kilometer-wide views. Break up repeated continuous streak lengths. Consolidate vegetation into sparse legible clumps with visible bare ground between them; do not rely on one-pixel yellow-green speckling across the whole foreland. Recheck the close crater and whole-island hero together so solving the hero does not make close ash blurry or enormous. Do not simply blur/downsample the final picture. No shader-emission claim is made: the concern is the visual brightness and streak pattern, not proof of actual lava/emission nodes.

### 4. Merovar night loses the readable coastal/foreland mass

**Evidence:** `merovar_night.png`. The cone silhouette and moon are visible, but the low island beneath and to the right of the cone compresses into a nearly uninterrupted dark hairline around logical y183–190. The coast, long foreland and differences between lit rim rock, rusty slope and lower land scarcely separate. On the cone, repeated orange stripes remain more visible than pale-blue geological facet accents.

**Reference:** `reference/nighttime/merovar_night_establishing_R1.png`; pixel sheet upper-right WNW→ESE panel. These retain a dark night while letting the fractured coast, low foreland, selected crown/ridge facets and muted rust deposits read as connected three-dimensional land. The finished moon need not be arbitrarily enlarged or moved to imitate the painting's uncalibrated projection.

**Correction:** After geological relief is repaired, use a small number of moon-facing blue-gray/pale-blue facet groups and controlled coastal/rim contrast to separate those masses, while preserving dark recesses. Check the camera and horizon framing against the recorded guide so the terrain can be read at the intended shot size. Keep the measured low terrace and fixed world moon; do not raise the foreland or flood all shadows with bright blue to compensate. A fresh reverse view will be needed to prove consistent world lighting; I have not inspected one for R4.

### 5. The night water has a smooth reflection wedge and long dark streaks

**Evidence:** `merovar_night.png`, roughly logical x225–365/y190–320. There are broken silver glints in the lower reflection, which is useful, but above them is a broad pale smooth wedge. Long narrow dark diagonal streaks cut through the reflection. Away from the central path the sea becomes low-contrast fine texture with comparatively few deliberate grouped blue crests. The elevated hero's sea is also comparatively uniform. Still images cannot establish whether any of these marks crawl or flash.

**Reference:** Pixel sheet seawater row and WNW night panel; Merovar night painting for the physical light/path relationship. The target is a hierarchy of dark gaps, short/medium broken cold-blue crests and discrete silver groups. It is not a solid spotlight-shaped patch on the distant water, nor a set of long straight cuts through it.

**Correction:** Inspect the source of the long diagonal marks and smooth distant response in the actual water geometry/normals/reflection falloff; tune the terrain-scale water response to remain broken at the rendered grid. Preserve physical view dependence and fixed moon heading. Use fewer clear crest groups and quiet dark gaps, with a controlled distance transition, rather than adding more fine ripple noise to hide the wedge. Check neutral near water, the reverse view, a full low-angle cycle and the final exact fixed-palette output before considering this resolved. I am not diagnosing the dark streaks as mesh seams or a specific shader link from a still alone.

## What is already readable in these probes

The overall hero clearly communicates an inactive cone with an opening and a lower foreland, and the crater floor reads dry and dark rather than luminous. The raw pixel grid is coherent and the nearest enlargement introduces no smoothing. A visible moon and localized water path establish a recognizable Merovar lighting setup. These useful aspects do not resolve the geological relief and material hierarchy issues above, and do not confer any prior material-study approval on this whole-island submission.

## Methods, provenance limits and next evidence

The task requested four provisional probes while a larger render was running. I did not inspect all43 proofs, any complete motion path, a current Gallery capture, final indexed palette output, Reduced Motion, ordinary-window presentation, sections or the actual saved `.blend`. No Blender job, rebuild, renderer, timing benchmark or full freeze verification was performed for this targeted preflight. I do not claim real-time motion viewing or final technical readiness.

The probe directory's `raw_proof_report.json` read during this inspection identifies `main-island-r4`, source freeze `9ead64f70e0cb81895ced2f67e821a6e8ec85959f879f58b183703d49d3e0fc3`, blend `d01222aeef654e744c37b785fb8ddd50be961ef2d54a18b2d6f6cd33244e5b10`, and `source_unchanged: true`, but its rendered-files list contains only `merovar_night.png`. Therefore the four image hashes above, rather than an asserted complete report binding, identify this visual feedback. The three neutral probes need their own retained provenance in a later formal packet.

I read current `island_surface_materials.py`, `scene_config.json` and parts of `geological_detail.py` for context. The latter changed during inspection as the creator moved to R5; I did not load or execute them and do not attribute the current changing implementation to these R4 images. The creator then confirmed stopping the incomplete R4 bake and preserving these R4 probes. This report deliberately judges their visible output, not R5 changes or source comments claiming that an issue is fixed.

Prioritize geological relief (shore and crater), then quiet/group the land albedo at its actual viewing scales, then revisit night terrain contrast and terrain-scale water. Preserve the pinned measurements and future-scope exclusions. Fresh immutable probes should demonstrate the actual improvements before another full production motion bake; a later complete common freeze still requires a fresh full review.
