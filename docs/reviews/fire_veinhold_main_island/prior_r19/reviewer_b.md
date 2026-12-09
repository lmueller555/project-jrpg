# Main island R19 — independent full-still preflight B

Reviewer `/root/material_final_b`; creator `/root`. **NO SCORE and NO PASS/approval at this stage.** This review addresses all47 corrected provisional native Gallery stills. It is not a final common-freeze review, a motion assessment or acceptance of the island. I have not read peer notes/scores and have not modified candidate, source, references or evidence. Only private `/tmp` diagnostics and this report were created.

## Exact package and methods

I waited for the creator's explicit **R19 PALETTE READY** message. I did not view any R19 candidate raw/native image before that notice and did not inspect the discarded old-seed-palette capture set. My contact pages were created only after the corrected47 captures were replaced.

- Capture packet: `/tmp/jrpg-island-r19-gallery-preflight/preflight.json`, SHA-256 `2c2a3d47fbdddf64edce2493b7ac727342780f1febc23bcadf4e996611427cee`.
- Packet identity: `main-island-r19-PROVISIONAL-STILLS`, explicitly a temporary still-only manifest injected into the actual Gallery factory, not the final motion bank.
- Provisional bank manifest SHA-256: `8e9ace751162ec46dffa4e049854a1674d12f1d37ce0bf57cea4ef39f2d621a3`, independently checked against the packet.
- R19 blend SHA-256: `10d300d6ce1cc3b024ee265d04f5045896b384f26fb597166d4fac67d0620b6e`.
- Source freeze SHA-256: `a91f39685a11bbad714e09846859d76f7aa5e19fbcce0c5fc35ab5f872bd429d`.
- Reference contract SHA-256: `a083f7e455ab63ba176c7aa39fa553e1a1f7ac7d050ab93ab0015f145acb2855`.
- Terrain palette SHA-256 observed at palette-ready time: `4f98c60da040ede979cba409018c4508d96444b7e64aa9147df06e1036a6bed7`.

Before candidate image inspection, I independently verified all66 entries in the R19 source freeze and all50 contract-pinned references: no hash mismatches. That record is `/tmp/island-r19-preflight-b-source-check.json`. After palette readiness, I checked the47 native capture hashes against `preflight.json`: no mismatches. I did not perform a complete formal delivery/provenance audit or rerun palette fitting. The creator subsequently preserved the R19 source at `/tmp/jrpg-island-r19-source` and began R20; no evolving current source is treated here as R19 or rehashed as though unchanged.

All47 native960×640 captures were viewed, laid out without resizing in twelve private2×2 pages under `/tmp/island-r19-preflight-b/native-00.png` through `native-11.png`. Their names/hashes/page positions are in `native_inventory.json`. I additionally viewed full single native images of Merovar/reverse night, outcrop neutral, foreland neutral, crater-floor neutral and shoreline-front neutral, and directly compared the actual R19 raw480×320 Merovar/reverse images with their final-palette native outputs.

I read current `AGENTS.md`, the complete central `REFERENCE_TO_3D_STANDARD.md`, terrain contract/README/config and source construction/material/camera code. I did not execute or rebuild the source. I freshly viewed the approved master plan, elevations/sections painting, all eight elevated perspective paintings, both night paintings, crater and shoreline sheets, the pixel material sheet and the actual pinned Ice Reaper frame. Numeric measured controls govern geometry; the pixel sheet governs finish where the older paintings use finer brushwork. The current93 overall threshold with unchanged floors is acknowledged, but **no numerical art judgment is issued here**.

## Overall finding

The island has a coherent inactive cone/open crater and broad connected low terrain, and the native display preserves distinct cast, ground, basalt and sea colors. The protected cast is readable in both clear/occluded diagnostics. The crater now has genuine visible wall depth and uneven long masses, and the broad-color transitions are less arbitrary than the R12 patchwork.

Meaningful likeness problems remain visible across the actual Gallery stills. The largest are the missing middle level of geological/vegetation structure, the smooth broad knoll and upper-cone material boundary, the continuous black coast overhang, and the delivered low-angle water. Passing support/shape measurements does not resolve those appearances.

## Priority corrections

### B1 — Foreland dressing is too small/sparse to supply the reference's middle-scale structure

**Current evidence:** `hero_wnw_neutral`, `hero_wnw_moonlit`, `plan_neutral`, all sixteen `view_01…08` neutral/night captures, and the two `foreland` close views. Broad foreland areas resolve mainly into fairly uniform ochre/gray grain. At the foreland camera there are only a few tiny low clumps and stones against a large unbroken ground field. At whole-island framing these mostly disappear. This is consistent across directions, not a defect hidden in one view.

**Pinned comparison:** `reference/perspectives/view_01_wnw.png` through `view_08_wsw.png`, master plan R5, shoreline/foreland R1 panel B, and the pixel sheet's ash/scrub rows. The reference uses quiet bare ash, but also a readable hierarchy of occasional angular rock ribs/outcrops and sparse distinct olive/yellow-green shrub islands. It does not require the earlier fine brushwork or dense random grass.

**Correction:** Add or rescale a restrained set of middle-sized angular rock groups and low clustered scrub so they read at the actual hero and foreland camera scales. Vary their footprint, spacing and value groups; preserve substantial quiet ash intervals. Retain fully clear construction pads/fortress/reservoir/intake interfaces. Do not solve this with all-over fine noise, more microstones that remain subpixel, or an opaque vegetation carpet. The close static cast remains useful calibration, but its readable pixels do not demonstrate that distant terrain dressing has sufficient apparent size.

### B2 — The SE knoll is a smooth gray dome with a sharp serrated material edge

**Current evidence:** `outcrop_neutral`, `outcrop_moonlit`, `plan_neutral` and every elevated view where the knoll appears. In the close view, a large uninterrupted gray dome fills most of the picture; its lower color boundary has repeated tooth-like edges. Two small shrub patches do not establish its geological form. From above it reads as an isolated gray oval pigment region on the ochre foreland, despite being physically connected terrain.

**Pinned comparison:** `reference/shoreline_foreland/painted_shoreline_foreland_R1.png`, panel C. This is a broad connected113m knoll with fractured shelf/exposure groups, rusty/charcoal transitions and local relief, not an isolated boulder pile and not a smooth color bubble.

**Correction:** Preserve the broad connected knoll, crest height and measured backing surface. Articulate it with a limited number of ground-conforming fractured exposure/shelf groups, irregular selected facet highlights and a less geometrically serrated material transition into the surrounding ash. Avoid rebuilding it as a pile of disconnected small blocks or changing its measured height to imitate a painted projection.

### B3 — Upper-cone material separation and a few long ribs look applied rather than eroded

**Current evidence:** `foreland_neutral`, `foreland_moonlit`, both hero views, `plan_neutral`, elevations and all elevated directions. The cone has a strongly bounded charcoal/blue-gray upper cap with a repeated scalloped/toothed lower edge. A few long isolated dark ribs project downslope from it; in the close foreland view the central long rib and two detached side pieces dominate, with smooth broad faces and abrupt ends. This gives the appearance of a dark cap with attached strips rather than an unequal network of naturally exposed fractured rock and ash deposits.

**Pinned comparison:** the eight elevated perspective references and crater sheet C for geology; approved pixel sheet WNW/ESE night panels and basalt/ash rows for finish. They support a darker upper cone and eroded ribs, but the transitions are unequal and interwoven with rock/ash groups rather than a near-uniform cap contour plus several isolated bars.

**Correction:** Break the cap transition into fewer larger unequal exposures/deposits, varying their downslope extent and allowing some rust/ash transitions within the upper region. Integrate the long ribs into the surrounding fractured surface using varied width, cross fractures, taper and smaller adjacent exposure groups; avoid abrupt strip-like terminations. Keep the underlying cone/rim measurements fixed and retain dark upper basalt. Do not return to the earlier dense painted radial streak field, and do not hide the transition with blur or global darkness.

### B4 — The coast still has a dominant continuous jet-black overhanging lip

**Current evidence:** `shoreline_front_neutral`, `shoreline_front_moonlit`, both natural `shoreline` views, and the upper/shore edges of the pad diagnostics. In the front neutral view, approximately native y125–225 contains a broad nearly continuous black canopy above the prism faces, with repeated downward lobes. The oblique natural coast also carries a continuous black band over the long face run. Loose rocks sitting on the level top do not break that band into believable integrated crown/lip geology. The individual long prisms have real depth; this finding is about the dominant top interface and its value/shape.

**Pinned comparison:** shoreline/foreland R1 panel A and pixel-material dry/wet basalt rows/lower-right clustered-shading example. Dark recesses are intended, but the top lip is broken stone/ash with selective facet highlights. The broad black ceiling does not read like those local crevices.

**Correction:** Inspect actual backing/cap-facing surfaces, their normals, material/outline assignment and relative placement against the prism crowns. Integrate selected crown/ash termination faces so the shore top reads as a thin irregular rocky edge rather than a continuous black underside. Preserve the35m terrace, coast trace and graded pads. Avoid globally lifting all shadows or removing genuine deep gaps. I have not opened the saved scene, so I do not diagnose this as a particular normal error, missing face or flat substitute solely from a picture.

The prism faces also retain some repeated short transverse courses, but they now contain substantially longer unequal runs. That local regularity is less urgent than the black lip and should not be solved by adding more short blocks everywhere.

### B5 — Crater wall depth improves, but several shelf masses read as blunt attached platforms

**Current evidence:** `crater_floor_neutral`, `crater_floor_moonlit`, both oblique crater images. Long upper wall faces and real recesses now read better than the earlier uniformly banded bowl. In the floor view, however, a group of broad flat-topped/round-ended projecting masses sits halfway up the backing wall with abrupt black undersides and short seams. Some look like block platforms attached to a smooth wall. The near-rim cap also remains quite continuous and repetitive in the oblique view. The dry floor and two dark shallow fissures are readable and do not need steam to explain them.

**Pinned comparison:** crater/summit R2 panels C/D and pixel basalt rows. Natural shelves are part of the target; the discrepancy is their attachment/fracture hierarchy and repeated blunt caps, not the existence of shelves.

**Correction:** Integrate a few of those projecting masses into longer unequal fractured wall planes, taper or recess their ends, and vary the relationship between shelf cap area and steep face area. Let some shelf sectors end in fractured/sloping transitions. Retain the measured floor center free of wall intrusions, visible talus, the dry matte state and both fissures. Do not replace the now-readable long wall runs with more uniformly short masonry courses.

### B6 — Low-angle water has a delivery stipple band and source-level bar/patch morphology

**Current evidence:** actual native `reverse_night` and `merovar_night`, directly compared with `/tmp/jrpg-island-r19-proof/reverse_night.png` and `merovar_night.png`.

In the reverse native image, the lower foreground contains a conspicuous band of dark pepper/stipple (roughly native y485–610) while the middle sea is almost flat dark blue. This band is not visible in the smoother raw RGB in that form. Merovar shows a similar band outside the bright path. Thus the new global exact mapper does not itself guarantee a good ramp for these gradients; this remains a delivered-picture defect, not evidence that spatial dithering was deliberately used.

The Merovar raw also retains long, nearly parallel horizontal silver bars in the middle/distant path and a compact pale far-path pool just below the island. Those shapes survive into the native image. The mask has broken parts of the reflection, but its hierarchy still feels more like separated horizontal streaks over a smooth plane than the approved short/medium irregular blue crests and broken silver groups. A long dark cut is also visible near the right side of the path; a still does not establish its cause or temporal severity.

**Pinned comparison:** pixel sheet seawater row and WNW/ESE panels; paired night paintings for world-light relationship. The reverse correctly has no moon disk or repeated broad bright path, but it should still read as cold dark water with controlled scattered crest groups rather than a large flat field and a stipple belt.

**Correction:** Fit the single frozen global palette's dark-water/gradient ramps to the actual corrected low-angle raw range in both directions, preserving cast and sky/water identities; inspect the resulting native images, not only aggregate MAE. Do not apply a regional filter, retouch or spatial noise/dither to conceal the band. Separately refine the source reflection/crest hierarchy at these distances to shorten/break the broad bars and calm the far pool while retaining dark gaps and physical view dependence. Check full low-orbit transitions and cycle/loop coverage later; no still-only conclusion about flicker/shimmer is possible.

## Full-scope observations without a score

| Contract area | Fresh still observation / outstanding limit |
| --- | --- |
| Coast outline, cone and asymmetric rim | All eight directions, plan and four elevations present a coherent island/cone/opening with the low foreland. Exact controls are supported by the supplied inspection record; I did not reopen Blender to remeasure them. B1–B4 address visible appearance rather than changing the measured outline. |
| Crater, dry floor, shelves and fissures | Both oblique/floor/vent states inspected. The floor remains dry/non-emissive, both dark shallow branched fissures are visible, and actual wall depth reads. B5 remains. Steam is deferred and not treated as missing. |
| Foreland and reserved construction areas | Both foreland and both bridge-pad states inspected; pads show clear ground and diagnostic boundary guides. There is no expectation of a fortress, reservoir object, machines or complete bridges. Natural dressing must remain outside protected footprints/clearances. |
| SE knoll | Broad connected mass exists in the correct general area and has its own two-state close-ups. B2 concerns visual articulation, not a new crest/footprint. |
| Material/pixel identities | Rust cone, ochre tuff, charcoal wall/floor, green/yellow scrub and dark sea distinguishable. Texture clusters and cast pixel structure survive native presentation. B1/B3/B6 remain; exact mapping and source recipe reuse are not appearance waivers. |
| Moon/night | Forward moon is visible, reverse moon is absent and reverse facing slopes are brighter; no copied broad reverse reflection. Source light direction is recorded correctly. The very thin low coast/foreland and weak selective pale-blue rims remain less readable than the approved night examples; address local facet contrast after geometric/dressing changes, without flooding every shadow. |
| Actual cast calibration | All four clear/occluded neutral/night captures inspected. Original sprites remain readable; foreground occlusion changes coherently between the complementary static poses. No blocking rectangular alpha halo identified in these stills. Static cast is diagnostic, not final action or final actor lighting. |
| Detail | Angular talus, shallow fissures, crown chips, local wet/foam contacts and small leaf groups exist. Their presence alone does not establish the far-scale hierarchy in B1. No audio/action/weather/collision/movie-player requirement is invented. |

## Technical record and limitations

The supplied `/tmp/jrpg-island-r19-inspection.json` reports pass true for the stated blend: high/low rim620.000061/560m, floor500m, knoll113m, supported35m pads/fortress/reservoir, zero above-deck obstructions, flat-center wall intrusions0, lower-flank intake guard clear, maximum sampled backing height residual0.769043m and coast error0m, nonmanifold edges0,1,473,274 visible triangles,11,714,560 decoded texture bytes and all images packed. I read this record and relevant source code; these are not my own saved-scene inspection results. Formal scene opening/audit was explicitly deferred to avoid contending with current rendering.

This preflight covers every one of the47 provisional native stills and the actual pinned artwork. It does **not** inspect all complete60Hz paths, orbit closure, water/phase behavior through time, Reduced Motion start/mid/end, ordinary outer window, actual continuous player timing or decoded video. It does not inspect formal silhouette/section evidence or perform a complete final freeze/report-to-media/source audit. No Blender job, rebuild, rendering, palette fit or expensive timing run was executed. Ordered static image inspection is not human real-time playback.

The source/scene and provisional captures were immutable for the inspection interval. After I confirmed all47 viewed, the creator began R20 and retained R19 source/raw/captures. These findings stay bound to the recorded R19 hashes; planned fixes are not credited here and earlier material-study reviews/preflights do not carry approval into this island submission.

A complete common frozen packet, actual saved scene, all states and full motion/game presentation still require fresh independent formal review. This report intentionally provides no total, category points, final pass or waiver.
