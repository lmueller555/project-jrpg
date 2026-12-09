# Main-island R8 spot preflight — reviewer A

Reviewer: `/root/material_final_a`; creator: `/root`. This is an independent, **no-score provisional visual inspection**, not an approval or a complete candidate review. No peer reports or scores were read. No repository, source or evidence files were changed.

## Inputs and method

I reread `AGENTS.md`, `docs/REFERENCE_TO_3D_STANDARD.md` and the terrain `reference_contract.json`. I visually inspected only the requested immutable `crater_oblique_neutral.png` and `shoreline_neutral.png` under `/tmp/jrpg-island-r8-probe`, at their native 480×320 size and exact nearest-neighbor 2× magnification. I compared these with the approved crater painting R2 panels C/D, shoreline painting R1 panel A, and the primary pixel-material sheet's dry-basalt neutral panel. A resized/cropped reference context board and two magnified copies were made only under `/tmp`; the original references remain authoritative.

Recorded identities:

- Candidate: `main-island-r8`.
- Source freeze SHA-256: `6c6eac73b9d1df01dfdc04de86159c4f02773f22d686cb8a4d56c03f8558e230`.
- Saved blend SHA-256: `d5d88b0552d6cc3c8185823f1116a0a9ed4e8ad6fabe2e72bd46d341cb3c90e0`.
- Contract SHA-256: `00ccd7c0187cad5e4220be2a706db621f1a7db028c1a4a9ff94ee05509f6e700`.
- Crater probe SHA-256: `efa6001049d52b8a634c7759af7d0c9bafb7de69ea1df073e4934260026a84b5`.
- Shoreline probe SHA-256: `d9843f474c8db3a72fdf34c3985734b738237b3f9955576defa29ffc62fc819e`.

The source identities identify the contemporaneous files; this spot check does not independently certify a full render-provenance chain or all frozen source inputs. I did not open/rebuild the blend, inspect mesh topology, run the player, or inspect motion/night/other views. The unfinished 45-view batch is outside this requested two-probe check. These stills cannot establish temporal stability, all-island likeness, exact numerical compliance, or final acceptance.

## Remaining major correction before the long motion bake

**The crater still reads as concentric engineered wall courses rather than the approved fractured volcanic interior.** In the crater probe, the far wall forms a broad, almost uninterrupted elliptical band of similarly aligned radial strips. Its lower edge feeds into a second nearly continuous narrow annular ledge/short wall, followed by a neat floor boundary. The new seams, uneven joints and small scattered floor rocks improve local detail, but they do not break the dominant two-ring organization at the logical display size. This is a large visible likeness discrepancy, not a request for more tiny stones.

Reference: `reference/crater_summit/painted_crater_summit_R2.png`, lower-left oblique panel C and lower-right wall/floor panel D (SHA-256 `c1d42011e57aea0fe1e7dc3f9050f6d1552baeca09d8ed168a928246a8b016c7`). Those panels organize the wall into unequal angular bluff groups, deeper recesses, selective broad shelves with broken ends, and talus aprons that interrupt the transition to the floor. The contract explicitly calls for actual shelves/recesses/volume. The construction guide's clean geometric curves should not become complete finished retaining rings.

Concrete correction: preserve the measured analytic envelope, 480×360 opening, 620 NE/560 SW rim, 500 floor and 264×198 flat center, while giving a limited number of larger interior wall groups materially different face depths/leans/widths. Terminate or merge selected shelf spans rather than tracing one continuous ledge around the opening. Add locally substantial angular talus against selected wall bases, leaving quieter floor expanses. Judge the grouped result again at 480×320; adding more fine radial fractures alone will not address this issue. Do not enlarge the crater or exaggerate the mountain to copy a conceptual painted camera.

## Shoreline improvement and residual correction

**The shoreline has substantially better geological volume.** The requested probe now shows unequal faceted shafts, offset joint heights, projecting fragments, dark recesses and a few lower rockfall groups. It no longer presents the previous broad flat rectangular facade. These improvements are visible in the image; I have not inferred closed topology from them.

A residual man-made read remains along the very long, thin, continuous tan terrace lip and dark horizontal underside at approximately logical y=90–110. The individual shaft caps are largely subordinated to that ribbon, while the basal edge remains unusually continuous. Approved shoreline panel A (`reference/shoreline_foreland/painted_shoreline_foreland_R1.png`, SHA-256 `d2c750ffc87b9f21b5b84678f8fd74c3e184b69a57c036e37a43890012e7192f`) and the pixel-sheet dry-basalt panel show grouped cap steps and receding ledges, with individual cap faces separating the rock groups. I would correct the apparent fascia before committing to long rendering, but the crater is the stronger remaining large defect.

Concrete correction: interrupt the visible lip with selective shallow cap fractures, a few ended/receding cap groups and localized talus/foot interruptions. Preserve the exact coast trace, supported 35 m terrace, required landform envelope and pad buffers. This does not require redesigning the coast or lowering the entire terrace.

## Secondary finish observation

The cone outside the crater still contains dense, similarly directed rust/charcoal streaking. At this framing it competes with the larger folds rather than allowing a clear hierarchy of broad charcoal rock groups, selected rust channels and quieter ash. This is visible around the lower half of the crater probe; some streaks also extend down the hill in the shoreline probe. The primary pixel sheet governs mark treatment, while crater panel C retains geological grouping intent. Prefer reducing continuous fine streak coverage and grouping the existing color contrast around larger folds after the major crater geometry correction. This two-view check is insufficient to prescribe a global palette change.

## Scope limits

No issue is raised for absent steam, buildings, extraction machinery, complete bridges or character action: those are explicitly deferred. I found enough remaining crater-form discrepancy to recommend another focused still iteration before the full motion bake. This recommendation is not a formal blocker determination for a complete frozen package, and no score or pass is awarded.
