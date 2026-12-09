# R8 island material/finish spot preflight — reviewer B

Reviewer `/root/material_final_b`, independent of creator `/root`. **No score, pass or final acceptance is awarded.** No peer reports/scores were read. No candidate, source or evidence files were modified. Only my diagnostics and these notes were written under `/tmp`.

I directly inspected the two requested immutable raw probes at logical480×320 and their exact-nearest2×960×640 copies. I also directly viewed the actual R8 batch files `view_01_wnw_neutral.png`, `view_01_wnw_moonlit.png`, `view_02_nnw_moonlit.png` and `view_05_ese_moonlit.png` as they became available. I used the pinned pixel material sheet for finish and the crater, shoreline and WNW/night paintings for geological/light intent; I did not treat the older fine brushwork as the required output grid. Current repository standards and the terrain contract from the R4 preflight remain the governing scope; current scene_config identifies main-island-r8 and the same logical/presentation grids.

## Visible progress

The shoreline is substantially improved from the R4 panel wall. Unequal fractures, inward recesses, projecting pieces and the along-coast camera framing now show real depth. There is visible angular material at the toe, and the water contact is included. The huge smooth rectangles are no longer the sole image structure.

The crater now has visible vertical fracture lines and some wall-foot fragments, and the stronger orange effect is gone. The hero's quieter land color reduces the previous glare-like orange striping. Those changes are visible in the actual pictures; they do not by themselves establish fidelity to the complete reference.

## Persisting issues before committing to the full motion bake

### 1. Crater: regular concentric construction still dominates

**Candidate:** `/tmp/jrpg-island-r8-probe/crater_oblique_neutral.png`, logical x80–370/y60–210. The inner wall remains a near-continuous even curved band, with many fine narrow vertical panel divisions. The lower wall/shelf traces a second nearly continuous ellipse of similar course height. The floor is readable and dry, but the rim-to-floor transition still reads closer to a built stepped bowl/amphitheater than irregular fractured rock. Darkening or increasing mineral mottle would not solve the underlying shape hierarchy.

**Reference:** `reference/crater_summit/painted_crater_summit_R2.png`, oblique C and wall/floor D; approved pixel sheet dry/wet basalt and crater-talus rows. These establish longer unequal fracture planes and discontinuous natural shelves, including larger angular masses and real recesses.

**Concrete correction:** Interrupt the shelf visually and geometrically in several unequal sectors: vary where it begins/ends, combine narrow subdivisions into some larger fractured faces, and expose deeper recesses between selected groups. Give a few rim lips and wall-foot fragments clear angular profile/lighting rather than a continuous row of tiny joints. Keep the measured rim, opening, floor and flat-center controls intact. Existing fractures/talus help, but their visible scale is currently too small and regular to change the overall reading.

### 2. Cone/foreland: muted color still has dense elongated surface streaks

**Candidate:** crater-oblique foreground, plus actual WNW neutral and night proofs. The orange reduction is useful, but much of the cone is now salmon/taupe versus charcoal, with dense narrow elongated streaks running through nearly every slope. The native-grid texture still draws attention ahead of large geological facet/deposit groups. The foreland uses fine dark-green/gray flecking instead of enough distinct low scrub islands separated by quiet bare ash.

**Reference:** approved pixel sheet rust-red ash and hardy-scrub rows; `reference/perspectives/view_01_wnw.png`; crater sheet C. The target has muted rust-red ash, substantial quieter charcoal/exposed rock groups, unequal darker gullies and sparse clustered olive/yellow-green plants. A desaturated version of the former uniform stripe field does not fully establish that hierarchy.

**Concrete correction:** Regroup the terrain albedo rather than merely lowering global saturation again. Retain selected rust-red deposits, larger quiet dark-rock/ash areas, and fewer uneven channel marks with varied lengths/widths. Tune the visible group scale at both the crater camera and full-island camera; preserve the pixel grid without a final-image blur. Consolidate far vegetation into a smaller number of legible low clumps and bare-ground intervals. Check that actual erosion facets/negative spaces contribute to the read, rather than having all gullies carried only by long albedo stripes. I am describing their visible reading, not asserting that inspected geometry is absent.

### 3. Shore: stronger fragments sit beneath a very straight cap and above a continuous toe

**Candidate:** `/tmp/jrpg-island-r8-probe/shoreline_neutral.png`. The fractured face is convincingly deeper, but the upper tan lip remains a thin nearly straight sheet running across the image; the lower boundary is also a fairly continuous gray/dark strip. Some projecting pieces read as isolated blocks attached to an extruded wall between those two continuous boundaries. Large side faces remain almost uniformly charcoal, so the new volumes depend mostly on black gaps rather than the reference's selected clustered facet highlights.

**Reference:** `reference/shoreline_foreland/painted_shoreline_foreland_R1.png`, panel A; approved pixel sheet basalt/shore examples. The sheet has uneven cap/lip breaks, staggered shelf/toe groups and a restrained pale/warm highlight hierarchy on actual angular faces.

**Concrete correction:** Break the *visible* upper lip into larger unequal stone/ash terminations and short local steps, retaining the terrace datum and supported reservation/shore controls. Avoid a thin continuous tan band over all fractures. Break some of the continuous toe reading into the existing angular masses and short interrupted wet/foam contacts. Add a small number of controlled facet/rim highlights and sparse warm mineral islands to the actual faces so the depth reads in charcoal values, without returning the high-contrast mottle overlay. Keep coast and named interface tolerances intact; this is not a request to randomize the measured coastline.

### 4. Night: lower land tends toward pale gray/lilac, and the new low-angle water response is still uninspected

**Candidate:** actual batch WNW, NNW and ESE moonlit elevated views. Large exposed foreland areas become comparatively pale gray/lilac and the cone remains a fine dark/taupe streak field. There is less separation into muted rusty ground, charcoal rock groups and selective cool rim light than the paired targets. I can see a directional shadow and a localized reflected region in WNW, but these elevated shots cannot verify the intended low-eye Merovar reflection or the opposite low-eye state.

**Reference:** approved pixel sheet paired material/night rows and WNW/ESE panels; `reference/nighttime/merovar_night_establishing_R1.png` and reverse counterpart for world-light intent.

**Concrete correction/check:** Evaluate the current night material ramps after the neutral albedo regrouping, retaining muted rust deposits and charcoal masses with selected cool facets rather than a uniform pale lift. Preserve the fixed120°/15°/.8° moon. Inspect the actual R8 `merovar_night` and reverse low-angle pictures before clearance of the previous smooth reflection wedge/long dark streak concern. These low-angle files were not available during this spot check. The available WNW sea has a broken bright region, but I cannot infer from it that the 700m mask has solved the low-angle morphology or temporal behavior. Do not add extra fine ripple noise to hide a distant smooth patch; judge short/medium broken crest groups and dark gaps at the final grid.

## Identity and limits

Immutable probe hashes inspected and rechecked:

- Crater: `efa6001049d52b8a634c7759af7d0c9bafb7de69ea1df073e4934260026a84b5`.
- Shore: `d9843f474c8db3a72fdf34c3985734b738237b3f9955576defa29ffc62fc819e`.

The probe report identifies `main-island-r8`, sourcefreeze `6c6eac73b9d1df01dfdc04de86159c4f02773f22d686cb8a4d56c03f8558e230`, blend `d5d88b0552d6cc3c8185823f1116a0a9ed4e8ad6fabe2e72bd46d341cb3c90e0` and source_unchanged true, but its rendered-files map contains only the shoreline probe. I therefore identify the crater feedback with its immutable image hash, not a claimed complete report binding.

The additional WNW neutral/night and NNW night hashes are retained in `/tmp/island-r8-preflight-b/inspected_available_hashes.json`. The ESE night file was viewed subsequently and its hash is recorded below by the end check. No full common freeze or report/media/source provenance audit was requested or performed here.

No actual saved Blender scene, all45 proofs, final indexed fixed-palette delivery, Gallery presentation, cast integration, Reduced Motion, ordinary window or full moving sequence was inspected for this spot preflight. I did not execute a renderer, builder or timing run. Still inspection cannot establish shimmer, crawling, water cycle/wrap or every-angle continuity. No human real-time viewing is claimed.

The highest-value next probes are the crater oblique after genuinely uneven shelf/facet hierarchy, the full neutral/night land after texture regrouping, and the actual low-angle Merovar/reverse water. Source revisions and a full exact common packet still require a fresh complete independent final review; none of these notes carries a score or prior acceptance forward.

End check: all recorded images remained byte-identical. Additional ESE moonlit SHA-256: `3f4ab60d66c2c2c92a014cdc7988ab40ad983fa072a2103d54b7079340f6b500`.
