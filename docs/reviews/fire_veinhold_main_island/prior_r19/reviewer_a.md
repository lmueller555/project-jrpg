# Main-island R19 full-still preflight — independent reviewer A

Reviewer `/root/material_final_a`; creator `/root`; candidate `main-island-r19`. **NO SCORE, PASS or formal acceptance decision.** This is the requested provisional still review before a complete motion/common freeze. No peer reports/scores were read, no approval was inherited, and no candidate, repository or evidence file was edited. Private derived viewing pages were written only under `/tmp`.

## Evidence and method

I read `AGENTS.md`, the current central reference-to-3D standard, current terrain README/contract/config and the relevant construction, material and camera source. I opened the actual pinned artwork: all eight elevated perspectives, master plan R5, elevations/sections R4, crater R2, shoreline/foreland R1, paired night paintings and primary pixel-material sheet. The numeric terrain controls govern measurements; the paintings govern geological treatment; the newer pixel sheet governs finish. I have not treated a painted camera as a certified geometric projection.

I waited for the creator's explicit R19 PALETTE READY notice before inspecting the replacement Gallery captures. Earlier raw context was not used to certify the delivered palette. I inspected **all 47 replacement captures** under `/tmp/jrpg-island-r19-gallery-preflight` in twelve private pages retaining each artwork at 480×320 logical size, plus full delivered 960×640 checks of the outcrop, crater floor, natural shore and Merovar night. Independent UI text is rendered at display resolution; it is not part of the artwork's logical grid. I verified exact 2× artwork replication throughout rows50–599 of every capture. Whole-image 2× identity is not expected because of the UI.

All47 capture hashes match `preflight.json`; all47 provisional bank images match its `source_frame_sha256`; all47 raw proofs match `raw_proof_report.json`. The provisional manifest hash matches its report. All66 current frozen source inputs and all50 pinned reference hashes match. These are useful consistency checks, not a complete formal final-package audit or an independent rerun of the renderer.

Recorded SHA-256 identities:

- Blend: `10d300d6ce1cc3b024ee265d04f5045896b384f26fb597166d4fac67d0620b6e`.
- Source freeze: `a91f39685a11bbad714e09846859d76f7aa5e19fbcce0c5fc35ab5f872bd429d`.
- Reference contract: `a083f7e455ab63ba176c7aa39fa553e1a1f7ac7d050ab93ab0015f145acb2855`.
- Current preflight report: `2c2a3d47fbdddf64edce2493b7ac727342780f1febc23bcadf4e996611427cee`.
- Provisional manifest: `8e9ace751162ec46dffa4e049854a1674d12f1d37ce0bf57cea4ef39f2d621a3`.
- Actual fitted palette: `4f98c60da040ede979cba409018c4508d96444b7e64aa9147df06e1036a6bed7`.
- Palette calibration report: `7ab48b8f13640cab4100b30c8d319a440bbc18fdc7b1acfc20da7a2c7d57177b`.

## Meaningful remaining corrections before full baking

Reference paths below are relative to `assets/source/cinematics/fire_veinhold/environment/main_island/`. Candidate view names refer to the replacement Gallery PNGs, whose exact hashes are bound above.

### A. Foreland still lacks the approved hierarchy of middle-sized rock and scrub groups

Evidence: `hero_wnw_neutral`, `hero_wnw_moonlit`, all eight neutral elevated views, `foreland_neutral` and `foreland_moonlit`. The revised lighter foreland separates from the rust cone, so the old almost-all-red finding is materially improved. However, large areas now read as a nearly uninterrupted granular carpet. Very small repeated marks do much of the work, while recognizable rock outcrop groups and separated olive crowns contribute little to the elevated picture. The close foreland shows a few low scattered groups but extensive ground dominates. This does not match the approved landscape's quiet ash spaces punctuated by distinct geological and vegetation clusters.

Reference: `reference/perspectives/view_01_wnw.png` through view08, particularly the foreland outside gold reservations; `reference/shoreline_foreland/painted_shoreline_foreland_R1.png` panelB; primary pixel-sheet rust-ash/scrub panels. The reference's grouped detail survives at the landscape scale without making all ground equally busy.

Correction: introduce a limited hierarchy of grounded middle-sized angular exposures, talus and separated wind-shaped scrub crowns outside the protected interfaces, with quieter ground between groups. Reduce the near-uniform small-mark coverage where it competes with those groups. Preserve the supported 750×650 reservation and both clear pads; the reserved interiors need not be filled to satisfy this observation. Check both lighting states at native logical size. Do not replace geometry with painted rock silhouettes or simply multiply tiny pebbles.

### B. The southeast outcrop is a smooth dark-capped dome

Evidence: `outcrop_neutral` and `outcrop_moonlit`, corroborated by its circular/dome-like read in the plan and elevated views. It is broad and connected, but its surface is largely smooth, with a sharply bounded charcoal patch and two small scrub groups. The visible contour/material edge has a regular toothed boundary. The image does not show the broken rock shelves and receding bluff masses characteristic of the approved headland.

Reference: shoreline/foreland R1 **panelC**, labeled crest113m/78m above terrace. This requires a broad connected rocky knoll, not a detached stack; the current broad connection is appropriate.

Correction: articulate selected shallow actual ledges, fractured exposures and grounded talus around the existing knoll. Break and integrate the pigment boundary with these features rather than tracing one near-circular dark cap. Preserve113m crest,35m surrounding terrace, exact underlying landform and connection. Do not enlarge or replace the knoll to imitate the painted projection. This is a substantial remaining signature-form/detail issue in the current close-ups.

### C. Natural shore retains a continuous fascia and wall organization

Evidence: `shoreline_neutral` and `shoreline_moonlit`; `shoreline_front_*` corroborates the long cap but includes the graded landing context. I specifically base the wild-coast discrepancy on the natural-shore views outside the pad. Unequal fractured shafts, real face orientation, chipped caps and shadow gaps are visible, but a nearly continuous dark horizontal slab/fascia still caps the wall. The foot is also unusually uninterrupted. Scattered stones laid on top do not break the underlying long line.

Reference: shoreline R1 **panelA**, and primary pixel sheet's dry/wet basalt panels: receding unequal cap groups and local shelves/rockfall interrupt the cliffs' organization.

Correction: make the visible backing lip thinner and selectively recess/end its apparent overhang. Compose a few unequal cap/shaft/foot groups so the wild shore reads as fractured terrain rather than a common slab over a wall. Keep exact coast/support35m and the construction buffers. This observation does not authorize moving the coast or degrading pad support.

### D. Summit/knoll dark material transitions and ribs remain too diagrammatic

Evidence: hero, plan, elevations and `foreland_neutral`. The upper cone now has the needed charcoal identity, but its broad boundary forms a rather continuous toothed cap above a rust band. A few long, isolated dark rib segments descend from it like separate strips, with conspicuous ends. Together these produce a simple capped-cone diagram rather than the reference's irregular interleaving of charcoal bluffs, ash channels and scree.

Reference: elevated paintings, crater R2 panelC and the elevations/sections R4 exterior treatment. Their geological grouping remains authoritative even though their brushwork is finer than the pixel target.

Correction: selectively break the dark/ash transition into larger connected exposures and unequal rust channels; integrate exposed ribs with their adjacent slopes and local talus. Keep the measured cone and rim envelope. More uniform fine grain over the same cap boundary will not resolve this issue. The target does not require copying every painted streak.

### E. Crater wall close-up needs more coherent geological contacts and surface grouping

Evidence: `crater_floor_neutral`, `crater_floor_moonlit`, both oblique views and vent close-ups. The old complete-ring defect is substantially reduced: interrupted shelves, unequal projecting masses, scattered angular talus and an exposed floor are visible. However, the close wall has several broad flat gray faces, very straight horizontal black undersides and narrow projecting pieces that can read as stacked blocks suspended from a smooth backing slope. This is a visual contact/organization observation, not a claim of open topology or a proven floating mesh.

Reference: crater R2 **panelsC/D** and pixel-sheet dry-basalt/crater-ash panels. The target integrates fractured wall groups, dusty ledges, recesses and angular talus with clearer large surface/shadow groupings.

Correction: selectively ground/merge the most conspicuous protrusions into the adjacent bluff; vary a few long straight underside cuts; add restrained dusty cap/contact groups and local angular talus. Keep floor500m, flat center264×198m and fissures clear. Do not revert to continuous annular shelves or fill the floor with rubble.

### F. Merovar reflection has broad pale patches near its horizonward end

Evidence: `merovar_night`, especially just below the island/sea contact: several joined pale gray-pink trapezoidal plates sit above the narrower broken foreground dashes. The reverse correctly lacks a repeated broad moon path, so the remaining discrepancy is the reflection's shape/value grouping, not evidence that its heading is painted or camera-fixed.

Reference: paired night paintings and the primary pixel sheet's WNW and seawater panels. They retain dark gaps and discrete horizontally broken crests rather than a conspicuous filled pale plateau.

Correction: reduce the connected fill of those horizonward patches while retaining physical view dependence, a readable path and finer interrupted crest grouping. Test the eventual full low-orbit sequence and water evolution; this still does not establish shimmer, cadence or seam behavior. I am not claiming a motion defect from one frame.

## Full-rubric still coverage and positive observations

- **Silhouette:** reviewed all16 elevated states, hero pair, plan, four elevations and paired low nights. The asymmetric inactive cone, broad connected land, coast and low knoll are recognizable. No numeric silhouette violation is inferred from approximate painted projections. Exact dimensions still require the formal saved-scene audit.
- **Forms/negative space:** crater cavity and interrupted wall shelves have visible depth. The flat floor is exposed. Both pad views show supported land under their guides. Knoll and natural-shore articulation remain concerns above.
- **Materials/finish:** current fitted palette preserves distinguishable rust ash, gray/charcoal basalt, lighter foreland, dark sea and original cast. Logical pixels remain crisp in the checked artwork region. Landscape detail grouping and abrupt dark boundaries remain material/finish discrepancies; a favorable RGB calibration metric cannot resolve them.
- **Lighting/states:** neutral and night states are distinct; facing slopes change consistently between opposing views. Moon is visible in Merovar and absent in reverse; the reverse lacks its broad foreground path. Crater night remains dark but its floor/wall/talus forms are discernible. This is a still check, not proof of continuous light/reflection stability.
- **Characteristic detail/cast:** both fissures are visible in the vent close-ups; no steam is required now. Floor talus exists. All four actual cast captures were inspected: source character forms remain recognizable; clear views and foreground-rock occlusion complement each other. Ground/rock pixels and sprite edges are legible in these stills. Temporal halos, occlusion pops and density stability remain untested.

Coverage: eight elevated directions×two states(16), plan(1), cardinal elevations(4), paired low nights(2), crater oblique/floor/vents×two(6), foreland/outcrop×two(4), cast clear/occluded×two(4), natural/front shore×two(4), both pads×two(4), hero×two(2) = **47**. Every current Gallery still was inspected; the notes above do not imply coverage of absent final motion or section evidence.

## Separate technical findings and limits

I read the supplied `/tmp/jrpg-island-r19-inspection.json`, which reports correct620/560/500/113m landmarks;35m supported reservations; no transformed dressing obstructions; no wall intrusions into the flat crater center; clear lower-flank intake; maximum backing height residual0.769m; zero coast-trace error; no nonmanifold edges; packed images;1,473,274 visible triangles; and unchanged source. Its blend identity matches the file I hashed. I did not rerun those Blender queries or open the saved scene during current rendering, per the requested preflight limit. Positive geometry records do not establish painted likeness.

This packet explicitly uses a temporary still-only Gallery manifest, not the final motion bank. I have not independently run continuous playback, inspected complete orbit/sweep sequences or seams, assessed Reduced Motion/window/movie delivery, rerun performance, inspected actual saved meshes or verified a final common freeze. No human real-time viewing is claimed. The formal threshold is93 overall with unchanged category floors(effective minimum94), but no score is issued here.

Fortress/reservoir/machinery, full bridges/mainland, neighboring islands, steam/weather, character actions and cinematic replacement remain deferred. Their absence is not a defect. I recommend another focused still refinement for the meaningful issues above before committing to long motion rendering. Full motion/common frozen evidence and fresh independent formal reviews remain necessary afterward.
