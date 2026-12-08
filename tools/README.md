# Asset tools

Character artwork and animation must follow the
[global sprite and animation standard](../docs/SPRITE_ANIMATION_STANDARD.md).
That is the single authoring workflow; this catalogue records commands and
asset-specific implementation details. Older part/mask/layer builders remain
for reproducing approved assets, not as the construction method for new walks.
Do not rebuild approved references or migrate unrelated art as part of adopting
the standard.

Build the isolated Blender coastal material study locally with
`python tools/build_fire_veinhold_material_study.py --mode proof`, then
`--mode render`. Render the additional saved-scene cast sweep as shown in the
source recipe before export. Raw output defaults to a temporary directory. Export a complete
bank with `python tools/export_fire_veinhold_material_study.py --raw-dir PATH`;
validate it with `python tools/check_fire_veinhold_material_study.py` and capture
its real Gallery playback with `python tools/capture_fire_veinhold_material_study.py`.
The [source recipe](../assets/source/cinematics/fire_veinhold/environment/main_island/material_study/README.md)
and [local review record](../docs/reviews/fire_veinhold_material_study/README.md)
record dependencies, pixel delivery, evidence and independent acceptance. Use the official Blender 4.3.2 build with OpenImageDenoise via `--blender PATH`
or `BLENDER_BIN`. `prepare_fire_veinhold_material_textures.py` prepares/checks
the packed 256px production PNGs. `compare_fire_veinhold_material_study.py`
retains reference crops and actual mesh silhouette overlays;
`analyze_fire_veinhold_material_motion.py` supplies ordered temporal diagnostics.
`verify_fire_veinhold_saved_scene.py` checks exact saved-scene reproduction.
`check_frozen_material_study.py` gates immutable evidence and all three reports.
FFmpeg/libx264 encodes the review copy; game playback uses only the PNG bank.
This workflow uses local commands, not GitHub Actions.

Capture the Fire Veinhold prologue through its actual save-disabled Gallery
runtime with `python tools/capture_fire_veinhold_opening.py`. It defaults to the
complete 55-second film at 60 FPS and writes to
`docs/reviews/veinhold_bridge_ascent/`. The standalone eight-second ascent and
complete reel use the same native 960×640 production bank and global clocks.
Use `--shot-id island_orbit`, `alarm_hold`, `bridge_rush`, `frozen_bridge`,
`bridge_running`, `face_reveal`, `bridge_ascent` or `eagle_ascent` for an
individual clip; its Gallery ID also works. Add
`--reduced-motion`, `--fps 60`, or `--out PATH` as needed. Movies retain native
960×640 detail and reconstruct sound offline from the production exports and
global timing; this is not hardware-loopback listening evidence. Capture JSON
records frame count, full-reel offset, source/runtime hashes, timing samples,
natural Gallery return and absence of persistent writes. The encoder taps the
clean native picture from the same production draw before pause/Skip controls;
Gallery replay screenshots retain the toolbar as separate UI evidence. The
[scene owner](../docs/narrative/scenes/FIRE_VEINHOLD_PROLOGUE.md) records the
storyboard and camera contract. Use `tools/capture_gallery.py --mode thumbnails
--scene fire_veinhold_shot_02 --out PATH` for a focused thumbnail recapture;
repeat `--scene` to include other entries.

`tools/build_prologue_bridge_ascent.py` reproduces the final Shot 8 performance.
Its early inspection commands remain `--previs` for geometric camera blockout,
`--world-proof` for environment checkpoints, `--entry-proof` for the existing
frontal art at the exact handoff, and `--guard-proof` for guard staging. The
production operations are now implemented:

| Operation | Command and scope |
| --- | --- |
| Native cast checkpoints | `python tools/build_prologue_bridge_ascent.py --proof` |
| Full production bake | `python tools/build_prologue_bridge_ascent.py --bake` renders all 481 inclusive normal and Reduced Motion samples. |
| Integrity verification | `python tools/build_prologue_bridge_ascent.py --verify` checks actual source/output hashes and complete metadata without rerendering. |
| Fresh reproduction | `python tools/build_prologue_bridge_ascent.py --check` verifies integrity, then freshly renders and compares all 481 normal and Reduced Motion samples and their ledgers. |

The final [bake](../docs/reviews/veinhold_bridge_ascent/logs/bake.log),
[integrity verification](../docs/reviews/veinhold_bridge_ascent/logs/verify.log) and
[fresh reproduction](../docs/reviews/veinhold_bridge_ascent/logs/fresh_check.log) pass against the frozen
cast, guards, world and camera inputs. The
[scene owner](../docs/narrative/scenes/FIRE_VEINHOLD_PROLOGUE.md#bridge-ascent--production-contract)
owns the camera, source/export and cache contract; the
[Bridge Ascent review](../docs/reviews/veinhold_bridge_ascent/README.md) retains
source/native approval, reproducibility and Gallery evidence.

For temporary environment acceleration, run
`python tools/build_prologue_bridge_ascent.py --prepare-world-cache`; its default
destination is `/tmp/veinhold-bridge-ascent-world`. Add
`--world-cache /tmp/veinhold-bridge-ascent-world` to `--proof` or `--bake` to use
it, or to `--prepare-world-cache` to choose the destination. The cache covers
481 environment-only normal/Reduced Motion views plus depth. Its source/file
hash validation and four exact fresh RGB/depth checkpoints are retained under
[`render_logs`](../docs/reviews/veinhold_bridge_ascent/render_logs/).
It is not a production character bank. `--check` always renders from current
sources and rejects `--world-cache`.

Capture the eight-second clip with
`python tools/capture_fire_veinhold_opening.py --shot-id bridge_ascent --fps 60 --out PATH`
and repeat with `--reduced-motion`. Capture the full 55-second reel with
`--shot-id complete`. The [final Gallery record](../docs/reviews/veinhold_bridge_ascent/gallery/validation.json)
covers both modes, native timing, measured cache/lifecycle behavior, natural
return and persistent-state isolation. Captured movies alone do not establish
that normal-speed playback was watched; the review identifies the actual visual
and audio inspection scope.

`tools/export_prologue_bridge_background.py` uniformly exports the registered
far-scenery and transparent rail/deck paintings for Shot 6 to 1920×640,
preserving their 3:1 overscan. Use `--check` to verify both PNGs and their recipe
against the retained generated masters.
Runner drawing exports and their phase/registration metadata are separate from
this environment-only export.

The [orbit quality study](../docs/reviews/veinhold_orbit_quality_study/README.md)
is an isolated review workflow. Use `tools/build_prologue_orbit.py --quality-study
candidate --scale 2 --study-frames 0,43,98,150,202,300` for selected 1920×1280
candidate views; `--quality-study control` renders original assets for comparison,
and `--quality-study guides --scale 1` supplies geometry guides for surface art.
Study mode writes only its dedicated source/review directories, without changing
production scenes, manifests, camera banks or bakes. The legacy `--preview`
command retains its historical production metadata writes. `tools/build_orbit_quality_previews.py`
packages comparison boards and actual sampled native motion clips; it does not
activate the candidate in the Gallery. Follow the review README for exact windows.

`tools/build_prologue_face_environment.py` bakes the camera-registered frontal
performance for Shot 7 from retained painted scenery, complete authored figures
and the runtime's shared projection helper. `--proof` produces representative checkpoints;
`--check` rerenders all 301 inclusive views and verifies exact PNG bytes, camera
metadata and `face_reveal/environment/performance_recipe.json`. Normal and
Reduced Motion retain the same essential down-tilt bank. The builder always starts
with raw painted surfaces; repeating it cannot composite figures twice.
Runtime streams the finished native frames with a bounded cache.
Its performance signature binds the baked picture to the current camera,
formation, animation timing and declared drawing hashes. Changing those inputs
requires rebuilding the final bank; the Gallery rejects a stale performance.

`tools/export_prologue_iselin_front_run.py --check` verifies the 19 review-only
Iselin pixel-front source products.
`python docs/reviews/veinhold_iselin_front_run/build_preview.py --camera` renders
the full-body loops and both five-second camera candidates from fresh raw
scenery through the production source compositor. It writes no live assets or
bakes. The exact terminal pose is recorded for later coordinated ascent-entry
adoption.

`tools/export_prologue_crown_soldier_front_run.py --check` verifies sixteen
review-only Crown soldier frontal products, reusing the unchanged whole-image
extraction helper from the Iselin exporter.
`python docs/reviews/veinhold_crown_soldier_front_run/build_preview.py --camera`
creates soldier loops and combined camera previews with Iselin's frontal
candidate and production Lucan. It renders fresh raw scenery, preserves camera,
formation and phase, and records the soldier's terminal drawing 04 for later
ascent-entry work. It writes no live assets or shipped bakes.

First export complete frontal drawings with `tools/export_prologue_faces.py`
(`--actor` selects one, `--check` verifies). Current source profiles are
`face_reveal/<actor>/source_art_48.json`; the old 24-pose profiles and their
review remain historical. Cadence comes from the current source profile rather
than a requirement to finish the gait in 24 display ticks. Shot 6 retains its
painted lower-body banks with the separate `bridge_running/playback.json`
timing recipe, exported by `tools/export_prologue_runners.py`. These remain
reproducible historical exports for all three runners; the live side shot
uses their reviewed pixel banks. Lucan's live pixel bank is owned by
`tools/export_prologue_pixel_cast.py`. Iselin's approved live side run is owned
by `tools/export_prologue_iselin_side_run.py` (`--check` verifies all 14
production products). Its source-review builder delegates to that same recipe,
while the Gallery loads only `shot06/characters/iselin_pixel/`. The current run
cycle is 800 ms in both shots; contact audio reads that same exported timing.
`tools/export_prologue_crown_soldier_side_run.py --check` verifies all14
production soldier products; add `--review` to verify the16 retained source-review
products instead. Its preview utility under
`docs/reviews/veinhold_crown_soldier_side_run/` calls the same recipe and never
switches the live scene. Gallery playback uses `shot06/characters/crown_soldier_pixel/`.
The [motion continuity review](../docs/reviews/veinhold_motion_continuity/README.md)
records the approved 47-second baseline's construction, Gallery validation and
reproduction commands. Its Shot 7 art remains approved and reusable; Shot 8's
new elevated drawings have their own review gates.

Run `python tools/audit_prologue_motion.py` for the scoped painted boot and
material-contour regression checks, and `python tools/audit_prologue_hands.py`
for visible hand-pump coverage and range. Both follow the selected source profile
order and measure actual RGBA artwork; `--output PATH` records source hashes and
results. Both tools' `--before` option intentionally rejects their retained
faulty drawings. Use `--overlay PATH` for motion measurement windows, or
`--overlays PATH` for the hand tool. Review these overlays: regional contours and
skin/glove centroids are not anatomical joint solvers. Hidden shield wrists and
world-ground foot locking are not certified by these checks.

Use `python tools/audit_prologue_braid.py` for Iselin's reviewed distal braid
regions, including light hair painted over opaque clothing. It measures RGB
pixels rather than the outer alpha silhouette. Its `--before`, `--output PATH`
and `--overlay PATH` options retain the same rejected-art and inspection flow.
Region approval binds to the actual rendered pixels and registration; changed
sources or export geometry require a new material-identity review.

Iselin uses the approved native 24×36 idles and four 16-frame walks. Export
individual banks with `tools/export_iselin_native_idles.py` and
`tools/export_iselin_native_{front,left,right,back}_walk.py`. Each supports
`--check`. `python tools/build_iselin_native_actor.py --check` verifies the
combined ordinary actor registration, and `tools/build_regent_iselin.py --check`
verifies scene-specific views. `tools/export_iselin_portrait.py --check` keeps
the approved dialogue portrait independent from character sprites.

The old detailed overworld banks, prototype studies and dedicated HD exporters
were removed. The [native integration review](../docs/reviews/iselin_native_integration/README.md)
records ordinary actor verification. The separately approved cinematic gate
performance uses true 80×96 detail matching the retained cinematic cast. Reproduce its
selected drawings with `python tools/export_iselin_gate_detail.py --check`;
`tools/build_regent_iselin.py` includes that pack in the retained character manifest.
`gate_walk_left` anticipates a single gate stop; generic `walk_left` remains the
looping travel bank. The aerial lead-in uses `gate_incoming_left`, the first
eight approved drawings at a 16-pixel stride, to preserve detail through the
ground handoff while excluding the stop-specific tail. Directional native review helpers remain
available with temporary saves; pass `--out /tmp/iselin-review` when reproducing
them so the original approval snapshots stay intact.

Preview the retained Iselin character library with
`python tools/preview_iselin_cinematics.py --list`. This is an isolated actor
study rather than the removed arrival scene. Select `--pose`, `--loop` or
`--action`; `--headless --out /tmp/iselin-review` keeps captures outside original
approval folders. The reusable ground/aerial/seated banks live under
`assets/characters/iselin/cinematic/` and `assets/characters/lucan/cinematic/`.
The exporters preserve those drawings without rebuilding an old quest.

The old flashforward, regent scenes and MQ04 builders/captures have been removed.
Historical commands in `docs/reviews/` describe their recorded versions and are
not current reproduction instructions. Current gameplay retains only MQ01/MQ02;
new Fire Veinhold scenes remain future work.

Build the detailed Elden Vale Sanctuary reserve with `python tools/build_elden_vale_sanctuary.py` and its hall with `python tools/build_sanctuary_reserve_hall.py`. Both support `--check`. The exterior command compiles native pixel terrain, source-derived stone modules, independent depth objects and full-foot collision from the authored reserve placements. The hall uses the existing room and furniture packs. Source references and hashes accompany the exports; the original Eldenmere packs stay unchanged. The retired background-painting/cutout pipeline and its cloister/cave repair patches have been removed. See [the reserve guide](../docs/SANCTUARY_RESERVE.md) and [in-game review](../docs/reviews/sanctuary_pixel_assets/README.md).

Compile functional building doors and room transfers with `python tools/build_building_interiors.py`. It augments the playable town manifest with nine doors, five native poses per visible door, and eleven furnished scene manifests. Approved cottage door frames are reused exactly; other doors derive inward hinge poses from their existing panel pixels. Actor-free ground/light layers, furniture, fire/steam and floor-bounded collision come from approved room assets, with functional mill/workshop workrooms assembled from the same kit. Each house has a distinct scene/return link even when sharing a layout. `build_playable_eldenmere.py` invokes this compiler automatically. `tests/test_doors.py` covers proximity/hold/reversal/hysteresis, walk-in gating, all nine round trips, sanctuary room links, all scene exits/furnishing access, map behavior and small-room centering. Source art remains read only.

Compile the playable outdoor town with `python tools/build_playable_eldenmere.py`. It reads the approved terrain foundation, final sanctuary/charm and workshop assemblies, then writes actor-free runtime layers and `map.json` under `assets/maps/eldenmere/playable/`. Six ground phases retain water/gate/bridge effects; buildings and props export independently for live depth sorting, with foreground bridge rails and the established 24×12 collision mask. Frames are deduplicated within each object. The manifest registers the existing exterior workers and Mother Serene's persistent sanctuary schedule while leaving quests empty; no actor is baked into the map art. The compiler never invokes existing art export functions or modifies approved inputs. The checked-in export launches directly with `python main.py`; Pillow is needed only when recompiling. Runtime verification lives in `tests/test_game.py` and `tests/test_serene_runtime.py`.

Build Tomas's remaining walks with `python tools/build_tomas_walk.py --direction remaining`. Independent recipes in `walk_left/`, `walk_right/` and `walk_back/` register the approved directional appearance against shared strides, using the front walk's smaller arm registration. Optional neckline rectangles retain his collar; profile masks discard the source character's neck. Per-pose patch coordinates follow the near left leg in left profile, with no patch shown from right/back. Each direction exports four native frames, metadata, eight layers per phase, a 20× loop, 12× strip and 16× Caelan comparison. The combined native sheet is 96×144 (directions as rows, phases as columns), with a synchronized labeled 12× GIF and independent direction statuses. `--direction all` also rebuilds the approved front byte-for-byte; default remains front-only. `python tools/test_tomas_walk.py` checks all directions' height/baseline, stride/timing, collars/eyes, patch visibility, palette/alpha, layer reconstruction and exact GIF/sheet composition. Approved inputs remain read only.

Build Tomas's front idle with `python tools/build_tomas_idle.py`. The retained generated concept and source recipe under `assets/source/characters/tomas/` supply nearest-neighbor bands, garment material windows, two pupil/iris landmarks and a knee patch window. The export occupies 12×32 pixels starting at `[6,3]` inside a 24×36 frame, sharing Caelan's `[12,34]` foot anchor while remaining two visible pixels shorter. Outputs include one hard-alpha native frame, metadata, four source layers, an opaque 24× review and a 16× family comparison. Builder assertions check the actual occupied bounds, two green eyes, patch side, palette, layer reconstruction and measured height/baseline against the approved Caelan sprite. Existing cast art and templates remain read only; no walks are added.

Build Tomas's left/right/back idles with `python tools/build_tomas_directional_idles.py`. The retained turnaround plate and `turnaround_export.json` reuse the front export's band sampler and approved palette. Each 24×36 view stays 32 visible pixels tall; profile eyes, knee-patch visibility and material windows are direction-specific. Assertions cover hard alpha, palette, height/baseline, eye counts, patch visibility/knee rows and layer reconstruction. Outputs include three native frames with metadata, twelve source layers, individual 24× previews, a 24× three-view board, 12× four-view comparison and native 96×36 sheet. Existing approval statuses survive rebuilds; approved front art stays byte-for-byte unchanged. No walking animation is introduced.

Build Tomas's first front walk with `python tools/build_tomas_walk.py`. The recipe in `assets/characters/tomas/walk_front/` retains the approved appearance, four shared front phases at 140 ms, an explicit 24×12-to-20×11 arm registration, per-leg boot boundaries and left-knee patch poses. His head/chest and shoulders share the one-pixel passing bob; his height stays two pixels below Caelan in matching phases. Eight layers per phase reconstruct the native frames. Outputs include a 96×36 sheet, metadata, 12× strip, opaque 20× loop and synchronized 16× Caelan comparison. `python tools/test_tomas_walk.py` checks native palette/alpha/height, shared leg silhouettes/timing, face/neck/shoulder/cuff preservation, moving patch placement within the correct trouser leg, sheet/layer reconstruction and pixel-exact GIF timing/playback. Existing idles and shared templates remain read only.

Build Mother Serene's front idle with `python tools/build_serene_idle.py`. The retained generated concept and source recipe under `assets/source/characters/serene/` supply nearest-neighbor bands, garment material windows and explicit eye landmarks. The export includes one 24×36 hard-alpha frame, named palette, four reconstructable layers, metadata, an opaque 24× review and a same-scale comparison with Caelan and Mira. Builder assertions check native size/height, palette, alpha, eye colors and layer reconstruction. This review milestone adds no other directions or walking animations and reads approved characters without changing them.

Build her left, right and back idles with `python tools/build_serene_directional_idles.py`. It reads the retained turnaround source and `turnaround_export.json`, reuses the approved palette, and exports three 24×36 frames, per-view metadata, twelve source layers, a native 96×36 four-direction sheet, individual 24× previews, a 24× three-view board and a 12× four-view comparison. The approved front is read only. Assertions cover frame dimensions, hard alpha, palette, foot baseline, layer reconstruction and the absence of brown iris pixels on the back. Existing per-view approval statuses survive rebuilding. This adds still poses only.

Build Serene's first front walk with `python tools/build_serene_walk.py`. Its recipe in `assets/characters/serene/walk_front/` combines the approved idle and palette with shared front stride/arm masks and the existing dress leg adapter. Costume rows preserve the linen apron, pocket and patch, while the whole shoulder mantle follows the head's passing bob. Outputs include four native frames, a 96×36 sheet, metadata, source layers, a 20× GIF, 12× frame strip and synchronized 16× Caelan comparison. Run `python tools/test_serene_walk.py` to check shared visible leg silhouettes/timing, unchanged head/shoulder/neck appearance, both eyes, patch visibility, palette/hard alpha, layer/sheet reconstruction and pixel-exact opaque GIF playback. Approved idles and templates remain read only.

Use `python tools/build_serene_walk.py --direction remaining` for her left/right/back cycles and the synchronized four-direction review board. Each direction has an independent recipe, approved idle appearance, shared directional stride and costume row poses. Optional garment bounds keep the full back mantle moving with the head; profile neck exclusions discard the source character's neck, and under-hand cloth fills remove still hands before posing. Patch-bearing rows survive passing poses. `--direction all` also rebuilds the approved front; omitting the option remains front-only. The tests additionally cover all new direction contracts, preserved neck/head/mantle pixels, visible eyes/patches, the back's sage skirt, layer reconstruction and exact GIF/sheet composition for every phase. The combined 96×144 sheet has directions as rows and phases as columns; its labeled 12× GIF uses the four shared 140 ms phases.

Build Serene's sanctuary work loops with `python tools/build_serene_routines.py`. The source recipe under `assets/source/characters/serene/routines/` combines her approved back-facing head, mantle and planted lower body with articulated arms and small provision, paper, poker and linen props on a 48×48 canvas. Four loops export with runtime metadata: sorting provisions, consulting the preparation list, tending the hearth and arranging hall linens. Tests keep protected appearance pixels and feet exact, bound arm lengths, verify table contact and register the poker tip inside the real firebox. Run `python tools/capture_serene_routines.py` to render four 4× reviews through the actual `RoutineNPC`, sanctuary maps and depth sorter; scene/station/crop data come from `assets/maps/eldenmere/routines/serene.json`.

The legacy shared walk builder assembles character-specific source parts against retained semantic pose masks from Caelan's approved cycles. The following commands document that existing implementation; new walks use complete authored drawings under the global standard.

```sh
python -m pip install -r tools/requirements-assets.txt
python tools/build_character_walk.py mira
python tools/build_character_walk.py mira --direction all
python tools/build_character_walk.py npcs/male_01
```

Run these commands from the repository root using Python 3.12. In the current cloud environment, `/workspace/.venvs/project-jrpg/bin/python` already has the dependency installed.

Use `--refresh-template` to regenerate shared masks before assembling the character. The builder reads the recipe, idle and approved reference sprites, writes derived template/source components when requested, and writes the frame PNGs, sheets, JSON and looping review GIFs. The source idle and approved references remain unchanged.

`--direction` accepts `front`, `left`, `right`, `back`, or `all`. Front remains the default. Each direction has its own appearance input, recipe and material masks. `all` also exports a combined native sheet, metadata, and labeled four-direction comparison GIF. Approval labels come from each recipe.

This legacy builder requires a recipe and appropriately prepared appearance parts. Its semantic arm masks support clothing recoloring and its shared legs support explicit color mapping for existing packs. These are implementation facts for reproducing those packs, not instructions to construct new character walks from separate body parts.

The base male NPC front walk uses the same arm and leg poses with an explicit `leg_palette` mapping for tan trousers and brown boots. A recipe with `shared_leg_costume: false` must supply that mapping; unmapped source colors are rejected. `preserve_waist: true` retains the original belt/buckle and upper-trouser pixels instead of synthesizing a waist. Both options are opt-in, preserving the existing Mira output. Character directories may use identifier components separated by `/`, such as `npcs/male_01`; absolute paths and traversal components are rejected.

Male NPC front-idle palette variants are rebuilt with `python tools/build_npc_palette_variants.py`. The builder reads the approved native `male_01` frame and the retained `assets/source/characters/npcs/male_01/palette_variants.json` recipe. Exact replacements within material regions preserve the silhouette, shading layout and transparency. Shade aliases include brown hair highlights exported with shared leather colors, while keeping the belt and boots unchanged. It writes variants 02 and 03, their enlarged previews, a native three-frame sheet and a labeled review comparison. Existing approval statuses are preserved on rebuild.

For all four male NPC idle directions, run `python tools/build_npc_palette_variants.py --direction all`. It recolors the retained base views, preserves each frame's existing approval status and exports per-character 96×36 sheets plus the combined 96×108 sheet and labeled 12× review grid. `--direction left`, `right` or `back` rebuilds only that direction's variants and metadata. The default remains `front` for compatibility.

To re-export the three new base appearances from their retained concept, first run `python assets/source/characters/npcs/male_01/directions/export_idles.py`. Its source-specific registration bands and palette/feature rules are recorded in the adjacent `export.json`. This appearance export does not generate walking poses or edit the approved front art.

Build the two front-walk palettes and a synchronized three-NPC review with `python tools/build_npc_walk_variants.py`. The helper derives recipes from the approved base walk, reads the existing palette overrides, uses each approved palette idle for the head/waist and calls the shared walk builder. It replaces shirt and trouser material colors while keeping the leg silhouettes, boots, skin, belt, phases and bob. Existing recipe approval statuses survive rebuilds. The base walk is read only.

Outputs include each variant's four native frames, sheet, metadata, posed source parts, static strip and looping previews. `assets/characters/npcs/male_walk_front_variants.png` is a native 96×108 sheet with variants as rows and phases as columns. Its JSON records timing, anchors and per-variant animation status; `_review.gif` shows all three in synchronized 16× columns and `_review.png` is the first phase. `--direction` can select another direction after its base walk is approved.

The base male NPC has approved left, right and back walk recipes. Rebuild all base directions and the labeled four-direction comparison with `python tools/build_character_walk.py npcs/male_01 --direction all`. These use the already-approved directional idles and retained shared pose masks. The original front walk remains unchanged. The palette helper can derive each remaining direction from these approved base cycles.

Rebuild all male walking palettes and review boards with `python tools/build_npc_walk_variants.py --direction all`. This preserves all existing approval statuses, rebuilds variants 02/03 from the approved base recipes, and writes per-character directional sheets/previews plus a complete synchronized grid at `assets/characters/npcs/male_walk_all_variants_review.gif`. Its rows are front, left, right, back; columns are palettes 01, 02, 03. The corresponding native sheet is 96×432, grouped by direction then palette, with four playback phases as columns; its JSON records every frame rectangle and animation status. The base cycles remain read-only.

The first female NPC front idle is exported with `python assets/source/characters/npcs/female_01/export_idle.py`. Its source-specific registration, alpha and material rules are retained in the adjacent `export.json`. This produces the 24×36 idle, named palette, nearest-neighbor review/comparison images and four appearance layers. The dress uses its own silhouette; this export does not generate other facings or walking frames.

Female front-idle palettes are built with `python tools/build_female_npc_palette_variants.py`. It reuses the existing material-region recolor helper, applies explicit eye landmarks, exports variants 02/03 and their appearance layers, and writes the native 72×36 sheet plus labeled 16× sprite and 32× eye comparisons. Its recipe is `assets/source/characters/npcs/female_01/palette_variants.json`; all frame approval statuses are preserved. Skin, outlines, boots, silhouette and shading placement are unchanged. The first palette's two blue iris pixels are exported from its frame metadata by the source exporter, so run that exporter first after changing base appearance or eye settings. The default command rebuilds front palettes only.

Female side/back base idles are exported with `python assets/source/characters/npcs/female_01/directions/export_idles.py`. The retained turnaround source and `directions/export.json` record panel crops, row registration, material ramps and explicit feature cleanup. This registers the low bun, waist, row-28 hem, calves and boots to the approved front scale. Profiles have one pupil/iris pair; the back has no eye landmarks.

Then run `python tools/build_female_npc_palette_variants.py --direction all` to rebuild all idle palettes and comparisons, preserving each frame's approval status. It changes hair/dress ramps and profile iris accents without changing skin, boots or silhouettes. Each character receives a native 96×36 directional sheet and labeled 12× review. The combined native sheet is 96×108; its 1152×1488 review uses palette rows and front/left/right/back columns. Profile eye crops are enlarged 32×. Individual `--direction left|right|back` options rebuild only that direction's palette frames; `all` also refreshes the combined sheets. These are stationary appearances and appearance layers; walking still needs dedicated dress poses.

Build the blue female NPC's approved front walk with `python tools/build_dress_walk.py`. It reuses the shared appearance, semantic arm and preview helpers plus the approved front stride template. Its `assets/characters/npcs/female_01/walk_front/recipe.json` adds explicit skirt row poses and calf/ankle-boot boundaries. This preserves shared foot silhouettes and coordinated head/neck/shoulder bob while adding one-pixel skirt sway and passing hem lift. It exports native frames, sheet, metadata, editable posed layers, a 12× static strip, a 20× loop and a synchronized Caelan comparison. Existing approved idles, templates and other animation builders remain unchanged. Approval status is read from the recipe; the default command rebuilds only the approved blue base front cycle.

`python tools/build_dress_walk.py --direction left|right|back` selects a new base cycle; `--direction all` rebuilds all four and their labeled comparison. The three new directions use their own approved idles and shared directional templates. Profile arm masks exclude source neck pixels within the bodice, then restore the character's approved neckline so shoulder bob cannot stretch the neck. Per-phase `leg_split_x` and `boot_top_rows` adapt short boots to overlapping strides; the original leg alpha remains exact. The back has no eyes, while profiles keep one blue iris. Recipe approval statuses are preserved, and rebuilding the approved front produces identical files. The combined native sheet is 96×144, with four phases as columns and front/left/right/back as rows; its metadata records individual cycle statuses. The review GIF shows those directions side by side at 12× scale and 140 ms per frame. Individual loops are 20×.

Build female walking palette variants with `python tools/build_female_npc_walk_variants.py --direction all`. The default without `--direction` builds front only. Each selected base cycle must be approved. The helper applies the existing approved hair/dress/iris colors to complete base frames and retained posed parts, changing no positions or motion data. Complete-frame named-color replacement includes raised shoulders and skirts; idle-only region rectangles are not used for animation. Each derived recipe retains the approved stride/costume parameters and records its source animation, explicit color map and independent approval status. Previously approved base packs, palettes and idles are read only.

Outputs include eight approved palette cycles with native frames, 96×36 sheets, metadata, bob-adjusted eye landmarks, source layers, 12× strips and 20× loops. `--direction all` also writes each palette's four-direction board and a complete synchronized review grid. `female_walk_<direction>_variants_review.gif` shows all three palettes at 16×; `female_walk_all_variants_review.gif` shows directions as rows and palettes as columns at 12×. All loops retain the base's four phases at 140 ms each. Native per-direction sheets are 96×108; the complete native sheet is 96×432, grouped by direction then palette with phases as columns. JSON records all animation statuses, timing, anchors and frame rectangles. Back views never receive iris pixels. Existing variant approval statuses survive rebuilds.

Build the first 24×24 terrain pack with `python tools/build_eldenmere_terrain.py`. Its source recipe under `assets/source/terrain/eldenmere/grass_dirt/` retains the generated material plate, nearest-neighbor crops, named palette, sparse texture windows and quarter contours. Four grass variants sit below a transparent 47-state dirt overlay. Twenty 12×12 oriented quarters assemble all blob states; the output JSON records clockwise neighbor bits, diagonal gating and lookup indices for all 256 raw neighborhoods. Three opaque interior variations are available for fully surrounded dirt. The 192×144 atlas has eight columns and one unused transparent slot; individual overlays, native/enlarged material/atlas previews and a deterministic character-scale test scene are also exported. No engine or canonical town map is added.

Run `python tools/test_eldenmere_terrain.py` to verify the exported contract. Tests independently cover every raw mask, all 47 unique shapes and quarter composition, hard alpha and material colors, rotational contour symmetry, every compatible horizontal/vertical neighborhood around adjacent dirt cells (2,048 cases), and reconstruction of the review scene from native tiles and approved 24×36 characters. Shared tile borders match in both alpha and color. Approval status comes from the source recipe and survives rebuilds.

Build the approved stream milestone with `python tools/build_eldenmere_stream.py`. Its source recipe under `assets/source/terrain/eldenmere/stream/` records generated appearance crops, extracted native ripple masks, six animation poses, two compatible surface variations and stationary bank widths. The read-only approved blob helper supplies 47-state geometry; forty retained 12×12 bank/mask quarters assemble those states. The layered export uses six-frame 24×24 surfaces, a 47-state water mask and a fixed bank/shallow overlay. The canonical variation also exports six complete 47-tile atlases (282 tile frames) and their 192×864 sheet. The second surface variation works with the same mask/bank atlases.

`python tools/test_eldenmere_stream.py` checks the native exports, source-quarter composition, palette/hard alpha, 282 baked tiles, fixed shores and localized water-only movement. Every compatible adjacent neighborhood is checked in every phase and all four surface-variation pairs, including mixed variants. It reconstructs all six native scene frames and checks the 3× GIF pixel-for-pixel at 200 ms per frame, with a 1.2-second loop. The source approval status is preserved. Existing terrain/characters remain read only; `python tools/test_eldenmere_terrain.py` verifies that pack separately. The new scene is an art demonstration, with no engine or canonical map changes.

Build the irrigation milestone with `python tools/build_eldenmere_irrigation.py`. It reads approved ground/stream palettes and a retained appearance source under `assets/source/terrain/eldenmere/irrigation/`. Outputs contain 32 directed routes across 15 cardinal connection shapes, four stream inlets and four outlet orientations: 40 modules across six phases (240 tile frames). Modules use four cardinal bits N=1/E=2/S=4/W=8, independently of the existing eight-neighbor blob convention. Current marks approach the hub through the input and leave along its outputs; 12-pixel spacing and two-pixel phase steps preserve downstream motion at 24-pixel boundaries. Outlet trickles use an extracted native droplet mask and bounded poses. Banks and shallow rims are stationary.

Native exports include six 192×120 phase atlases, a 192×720 combined sheet, static bank/mask atlases, source shape layers and metadata with port semantics/effect bounds. The review scene extends the existing stream layout to 20×22 tiles, preserving approved assets and moving two characters beside the new channels. Its six-frame full-scene, cropped close-up and module GIFs retain 200 ms timing. `python tools/test_eldenmere_irrigation.py` checks palette/hard alpha, localized motion, all compatible module connections, observed current translation in all four straight directions, source-to-outlet connectivity, scene reconstruction and pixel-exact GIF playback. Approval status is read from the source recipe. Existing terrain, characters and story remain read only.

Build the fieldstone terrace milestone with `python tools/build_eldenmere_terraces.py`. A retained generated material reference and source recipe under `assets/source/terrain/eldenmere/terraces/` supply stone/stair samples and native fall/ripple masks. The builder maps them to named stone and approved grass/dirt/water ramps, standardizes wall boundary profiles, assembles 14 masonry modules, four stair quarters and two spillway quarters, and exports six 120×96 atlases plus a stacked 120×576 sheet. The complete south staircase is 48×48 with four broad treads; the complete spillway is 24×48, with fixed structure/water masks and six 200 ms water-only phases. Approval status comes from the recipe; the exported terrace designs are approved following user review.

The 20×26-tile review scene preserves the approved irrigation scene's upper sixteen rows and adds one raised terrace, dirt landings, routed upper/lower channels and unchanged characters on both levels. It exports native frames, a 3× full-scene loop, 4× close-up and 6× module board. Run `python tools/test_eldenmere_terraces.py` to check hard alpha and palette, wall joins, fixed masonry, two-pixel current motion at the ports, matching lower-channel banks, complete upper-to-lower routing, character clearance, reconstruction and exact enlarged GIF pixels/timing. The review demonstrates the art and elevation; collision, navigation and other stair directions remain future work.

Build the irrigation gate with `python tools/build_eldenmere_gate.py`. The source reference and recipe under `assets/source/terrain/eldenmere/gate/` provide wood/stone samples and lift/skew poses. Seven six-frame animations export to a 144×252 sheet and individual 24×36 frames, using a 24×24 ground rectangle offset twelve pixels south within the sprite. Three idle states loop; opening, closing, pin repair and the review's jamming transition play once. Exact wood/iron ramps supplement the existing palette; structural posts/footings remain fixed. Dry/restricted-flow atlases reuse the existing controlled branch's geometry.

The labeled 78-frame review demonstrates the gate and delayed downstream filling/draining at 200 ms per frame. It keeps the earlier terrace scene unchanged outside the gate and controlled branch, and exports a 3× full scene, 5× crop with characters and 8× three-state comparison. `python tools/test_eldenmere_gate.py` verifies native palette/hard alpha, fixed structure, transition endpoints, port flow widths, unchanged open-channel output colors, idle motion locality, routing and elevation, delayed response, exact scene reconstruction and GIF pixels/timing. No gameplay, collision or fluid simulation is introduced. Approval state comes from the source recipe.

Build the wooden bridge with `python tools/build_eldenmere_bridge.py`. Its retained reference and source recipe under `assets/source/terrain/eldenmere/bridge/` supply native plank, rail, post, stone and paper samples, mapped to the existing gate palette. Four 24×72 columns assemble the 96×72 east–west prefab, including a 48-pixel deck, modular end/middle pieces, a static base/rear rail, separate foreground rail, six-phase lanterns and separate water shadow/wake overlays. Deck and rail edge profiles support repeating either middle variant. Ground placement uses a twelve-pixel north overhang; bank and deck elevations agree and water stays below them.

The 22×26-tile scene adds a right-bank approach to the earlier gate-open example, moves unchanged Caelan onto the bridge, and preserves other pixels outside the bridge/former character cells. Six 200 ms phases export as native frames, a 3× full scene, 5× crossing close-up and 7× module board. `python tools/test_eldenmere_bridge.py` checks native palette/hard alpha, joins and multiple span lengths, structural stability, animated overlay bounds, equal dry banks and water clearance, character placement, complete scene reconstruction, localized changes and exact GIF pixels/timing. Source recipe status controls approval; no engine navigation or collision is introduced.

Build the watermill with `python tools/build_eldenmere_watermill.py`. The retained source reference/recipe under `assets/source/terrain/eldenmere/watermill/` provide an isolated building, native wheel/paddle materials, muted slate/glass ramps and explicit dimensions/elevations. A static 144×168 structure contains the 120×144 building and level service landing; separate 48×48 wheel and splash/drip layers supply six clockwise phases. Eight identical spokes/paddles advance 7.5° per 200 ms, giving a 1.2-second visual repeat and implied 9.6-second full turn. The stopped sprite holds phase zero without effects. Directed supplied/dry/blocked race pieces include a reversed-current brook return.

The 30×26-tile review extends the approved bridge example, restores the gray-haired NPC's former cells and places the unchanged sprite on the landing. Water grades from intake 18 through wheel 17 to return 16 below bank/floor 24, with paddles reaching elevation 16. Six native phases per state export as running/stopped full scenes, 4× close-ups and a 3× state comparison. `python tools/test_eldenmere_watermill.py` checks palette/hard alpha, static structure, actual paddle motion and current direction, wheel immersion, routing and falling grade, blocked-state behavior, landing/character clearance, native scene reconstruction, change locality and exact review GIF pixels/timing. Original artwork/narrative files remain unchanged; no gameplay or fluid simulation is added.

Build the first cottage with `python tools/build_eldenmere_cottage.py`. The retained reference/recipe under `assets/source/terrain/eldenmere/cottage/` export fourteen registered native source components, clean 24-pixel roof/wall inserts and optional lit-window parts. A 120×144 prefab has a 96×72 ground rectangle and separate fixed structure, five triggered 100 ms door poses, eighteen smoke phases and an anchored one-pixel lantern sway. Three staggered puffs rise, drift east and thin over 3.6 seconds. Door use repeats only in the review; game opening/closing metadata plays once. No engine entry/collision behavior is implemented.

The cottage review adds a dry approach and home to the approved 30×26-tile mill scene, keeping all earlier art, characters and waterways intact. Native frames, a 3× full-scene loop, 5× close-up, static backups and component board support review. `python tools/test_eldenmere_cottage.py` checks palette/hard alpha, source-part reconstruction, lit-window change locality, fixed door hinge, separate motion layers, observed smoke rise/drift/thinning, fixed lantern bracket, level dry access, scene reconstruction/locality and exact GIF pixels/timing. Base appearance is the first milestone; compact/wide assemblies still require their own review.

Build three cottage material palettes with `python tools/build_eldenmere_cottage_variants.py`. The source recipe/reference under `assets/source/terrain/eldenmere/cottage_variants/` define terracotta/ivory/oak, moss/buff/walnut and heather/pale/ash. Approved base geometry, crops, ground registration, five door poses and eighteen ambient phases remain identical. Semantic roof aliases recolor sampled blue/gray pixels consistently; chimney stone, hanging light, white flower details, glass, foliage and smoke are preserved. Each palette exports a complete layered kit and metadata, including retained detail shades.

The synchronized four-palette comparison is 4×. The full scene adds three homes and a dry lower-ground approach south of the original scene, preserving its cottage, characters and waterways; it exports native frames, a 2× full loop, 3× courtyard loop and static backups. `python tools/test_eldenmere_cottage_variants.py` checks all native alpha/geometry, material preservation, inherited tracks, exact layer composition, level dry access, character clearance, scene reconstruction/locality and lossless GIF pixels/timing. New appearance statuses remain separate from the approved base.

Build compact and wider cottages with `python tools/build_eldenmere_cottage_shapes.py`. The source recipe under `assets/source/terrain/eldenmere/cottage_shapes/` records native 24-pixel bay removal/insertion and registrations. The compact 96×144 prefab has a 72×72 ground rectangle and one window; the wider 144×144 prefab has a 120×72 ground rectangle and three windows. All four approved palettes are assembled from their own existing source components, with no stretching or recoloring. A sampled plaster/stone repair removes the compact's unused left-window tail; its original flower crop moves beneath the retained right window. The wider uses approved roof/wall inserts and one additional unscaled window.

Each of eight kits includes registered structure parts, five door poses/sheet, static states, eighteen ambient layers, demonstration composites and metadata. Door, smoke and lantern pixels are translated exactly with their source bay, retaining all timing, hinge positions, smoke contours and one-pixel light sway. A 32×54-tile review extends the earlier scene south/east and adds level dry access; its existing waterways/characters/cottages remain intact. Exports include a 4× three-size comparison, 3× eight-palette board, 2× full scene/courtyard loops and static backups. `python tools/test_eldenmere_cottage_shapes.py` checks dimensions/materials/coverage, component reconstruction, exact native source reuse, unclipped animation translations, layer/sheet reconstruction, connected level approaches, old-scene preservation and exact GIF pixels/timing.

Build the first tree/shrub with `python tools/build_eldenmere_foliage.py`. Its retained reference and recipe under `assets/source/terrain/eldenmere/foliage/` define source sampling, binary-alpha material quantization, native 96×120 tree and 24×24 shrub frames, fixed bark/shadow layers, canopy backing and small leaf patches. Five tree and three shrub clusters translate at most one pixel east/up through nine 600 ms poses. Woody pixels and shadows remain fixed; rest reproduces the source-derived native art. Exported layers, sheets and metadata retain a 5.4-second wind loop and 24×24 placement anchors.

Two tree/four shrub instances cover grass only in the approved cottage scene, with staggered phases. A 54-frame 200 ms review gives an exact 10.8-second shared repeat for the 5.4-second foliage and original 3.6-second cottage animation. Exports include a 6×/12× detail board with character scale reference, 4× garden view, 2× full-scene loop and static backups. `python tools/test_eldenmere_foliage.py` verifies palette/hard alpha, source rest, fixed bark/shadows, observed patch translation/local motion bounds, layer/sheet reconstruction, grass-only placement, unchanged prior scene pixels, timing and lossless GIF pixels. Existing sprites, water flow and cottage timing remain unchanged; additional foliage species and reeds are later milestones.

Build the first grass and flower overlays with `python tools/build_eldenmere_grass_flowers.py`. Its retained source atlas and recipe under `assets/source/terrain/eldenmere/grass_flowers/` produce sparse/splayed/dense grass and white/yellow/violet flower clumps in 24×24 frames. Disjoint source bands propagate a restrained one-pixel eastward bend while row-20-and-below bases remain fixed. Each plant exports native parts, nine 600 ms poses, a sheet and nonblocking decoration metadata. Flower heads keep their source shapes; no entire plant translates.

The review adds 22 nonoverlapping grass-only placements to all 54 approved foliage scene phases. Existing timing and the 10.8-second shared repeat remain exact. Exports include a 12× six-plant board with a matching character scale reference, 4× garden and 2× full-scene loops, static backups and native frames. `python tools/test_eldenmere_grass_flowers.py` checks native palettes/hard alpha, source rest, fixed roots, exact bend-band and sheet reconstruction, all-phase grass coverage, new-plant clearance, complete scene preservation and lossless GIF pixels/durations. A separate bank-reed milestone follows below.

Build tall and short bank reeds with `python tools/build_eldenmere_reeds.py`. The retained source and recipe under `assets/source/terrain/eldenmere/reeds/` use coverage-aware native sampling to retain thin stalks, followed by hard alpha and existing foliage/wood palette assignment. The tall 24×48 frame has a 24-pixel north overhang and three brown seedheads; the short green variation fits 24×24. Source-derived bands propagate one-pixel eastward bending through the stems while roots stay fixed, preserving a 5.4-second wind cycle and complete connected plant silhouettes.

Seven sparse bank placements extend all 54 approved grass/flower scene frames without altering water, paths, structures or previous animations. Full ground anchors are dry grass, every animated pixel covers grass only, and roots remain close to water. Exports include a 12× design board with matching 6× character reference, 3× banks and 2× full-scene loops, native frames and static backups. `python tools/test_eldenmere_reeds.py` checks palette/hard alpha, source rest, frame registration, connected unclipped stems/heads, exact band and sheet reconstruction, fixed roots, all-phase bank clearance, complete scene preservation and lossless review GIF pixels/durations. Approval status comes from the source recipe.

Build the modular two-rail garden fence and hinged gate with `python tools/build_eldenmere_garden_fence.py`. The retained source atlas and recipe under `assets/source/terrain/eldenmere/garden_fence/` provide two rail-wear appearances, an 18-pixel post, braced gate panel, existing wood/iron/moss ramps, landmark hardware classification and a one-pixel latch release. Fifteen connection masks in two wear appearances export thirty layered 24×48 drawing frames on 24×24 ground cells. Native ports and separate shadow/rail/post layers support straight runs, corners, junctions and end posts without moving structures. No cloth details are included.

The 48×48 gate projects sampled panel columns around a fixed hinge, with seven 100 ms opening poses and five closing poses, retaining a full 24-pixel opening when settled. Game animation metadata plays these transitions once; a 5.4-second review schedule demonstrates them twice over the existing scene’s 10.8-second shared repeat. The scene extends east onto dry lower ground, adds a small garden beside a cottage, connects its approach through the existing 47-state dirt atlas and reuses approved plant animations. Exports include 108 native 100 ms frames, a 4× garden loop, 2× full scene, 6× module/gate board and static backups. `python tools/test_eldenmere_garden_fence.py` checks native material/alpha, all connection masks and rail seams, source/layer/sheet reconstruction, fixed hardware, observed latch/swing/settling motion, clear opening, connected level access, prior scene preservation and lossless GIF pixels/timing. No engine navigation or collision is introduced; source recipe status controls approval.

Build the first cottage interior foundations with `python tools/build_eldenmere_cottage_interior.py`. Retained architecture/material sources and the recipe under `assets/source/terrain/eldenmere/cottage_interior/` supply three quiet 24×24 plank floors, plaster, exposed timber, interior window and closed adjoining-room door. Thirteen reusable floor/wall/corner/threshold tiles export individually and in a padded atlas. Source sampling, material thresholds and native registrations preserve the approved exterior ramps; the entry reuses the exact cottage stone-step crop.

The first expanded, separate room map has a 10×8-tile floor and a cutaway shell, with unchanged Caelan for scale. Projected window panes cast a fixed floor mask whose named colors vary gently through nine 600 ms daylight poses; walls, floor geometry and actors stay fixed. Exports include native structural layers, lighting overlays, a 4× room loop/static backup and a 5× component board. `python tools/test_eldenmere_cottage_interior.py` verifies palettes/hard alpha, aligned quiet plank rows, corner orientation, atlas/source reconstruction, room-layer composition, a clear entry and exact threshold reuse, original character pixels, local daylight and lossless GIF timing/pixels. This milestone is unfurnished and introduces no named residence, exterior transfer, door interaction or engine collision/navigation. Approval comes from the source recipe.

Build Elira's opening-quest cottage dressing with `python tools/build_elira_interior.py`. The retained transparent prop concept and crop/palette recipe under `assets/source/terrain/eldenmere/elira_interior/` export an unlit 12×24 memorial lantern and 24×24 two-step stool. The approved wall shelf is reused completely in 48×40 occupied/empty state frames. These overlay the approved compact 10×10 layout without changing previous assets. The stool adds a planning blocker with a reachable 24×12 actor-probe approach.

The 3× synchronized comparison shows the two discrete shelf states side by side over the unchanged 10.8-second hearth/daylight loop; individual 4× stills and a 6× prop board support review. `python tools/test_elira_interior.py` checks hard alpha/native sizes, exact shelf reuse, independent full-width approach traversal, original room/frame preservation, localized state differences and lossless GIF pixels/timing. Quest interaction, climbing/reaching/carrying character animation, engine collision and room transitions are future work. Approval is controlled by the source recipe.

Draw the proposed 64×56-tile town plan with `python tools/build_eldenmere_blockout.py`. The authored recipe, measured geography diagram, separate quest-route overlay and expanded planning JSON live under `docs/world/eldenmere/blockout/`. This is a Pillow planning diagram rather than new game artwork or a playable map. It uses system DejaVu Sans fonts. Existing asset packs and narrative files remain read-only. `python tools/test_eldenmere_blockout.py` independently checks footprint bounds and ground levels, descending water grades, independent upstream supplies and downstream joins, level bridge approaches, and access to all nine building doors, quest approaches and map exits. The opening routes retain Halden first, Tomas's return and both subsequent household orders.

Assemble the first native town scene with `python tools/build_eldenmere_town.py`. It reads the subsequently approved blockout and the recipe in `assets/source/maps/eldenmere/terrain_foundation/`, then writes native layers, eighteen 200ms frames, a 2× looping overview, labeled still and eight 3× Caelan scale snapshots under `assets/maps/eldenmere/terrain_foundation/`. Approved grass/path blobs, directed water, masonry, south-facing stairs/spillways, modular bridges, mill and cottage art are reused without changing their files. The sanctuary and workshop remain measured placeholders. Recorded fitting changes align the eastern steps, headwater cascade, native mill landing/wheel and actual cottage door centres. A full-width 24×12 foot probe checks the intended routes and all thresholds on a two-pixel lattice. `python tools/test_eldenmere_town.py` verifies preserved opaque source pixels, independent actor access, descending flow/gate response, mill and bridge registration, unmodified character pixels in every scale panel, and exact lossless GIF colors/timing. This export does not install an engine, collision system, quest interaction or exterior/interior transitions.

Export the first sanctuary appearance with `python tools/build_eldenmere_sanctuary.py`. The retained transparent concept, native sampling bands and material/registration recipe are under `assets/source/terrain/eldenmere/sanctuary/`. It writes a 216×216 exterior with an 8×5 ground footprint, paired closed doors, three windows, belfry, bronze bell and chimney to `assets/terrain/eldenmere/sanctuary/`, plus opaque 4× appearance/entrance reviews and a 2× updated town still. It reconstructs the foundation's first frame through read-only helpers and replaces only the sanctuary instance; all existing exports remain read-only. `python tools/test_eldenmere_sanctuary.py` checks hard alpha, material and source-part reconstruction, three glass accents and the bell, exact native ground registration, full-width doorway access, original actor pixels, town preservation outside the new drawing bounds and lossless enlarged RGB previews. This appearance milestone keeps the doors, bell and lantern still and defers sanctuary smoke, animation, interiors and engine interactions.

Build the sanctuary charm pass with `python tools/build_eldenmere_sanctuary_charm.py`. A retained transparent prop atlas and measured recipe export a 48×30 two-seat bench, 24×18 herb planter, 18×18 provision basket, 16×48 corner vine and 32×16 walkable flagstone cluster. Existing tree, shrub, flower and grass poses are reused; leaf motion agrees with the established eastward 5.4-second breeze. The original exterior reconstructs exactly at rest from the fixed structure and sampled hanging lantern body. Smoke reuses the approved 3.6-second cottage particles translated to the sanctuary chimney. The 54-frame 10.8-second courtyard loop keeps the bell still; separate warm lantern inserts and a one-shot bell cue support future evening/morning events. Opaque 4× looping/still courtyard views, 2× town still and focused variant/cue reviews live in `assets/terrain/eldenmere/sanctuary_charm/`. `python tools/test_eldenmere_sanctuary_charm.py` checks native materials, localized motion and fixed parts, bell/lantern reconstruction, exact smoke reuse, independent full-width courtyard access, preserved surroundings and character pixels, and lossless enlarged GIF playback/timing. Existing assets and story remain read-only; no engine behavior is introduced.

Build Mira's workshop exterior with `python tools/build_eldenmere_workshop.py`. Retained transparent building/prop concepts and the crop/material/registration recipe under `assets/source/terrain/eldenmere/workshop/` produce a terracotta/ivory/oak exterior on the reserved 5×3 ground footprint, a central 28px doorway, fixed three-tool rack and six new prop sprites. The cog sign has nine 600ms poses with a stationary top ring/bracket and at most one-pixel plaque movement. Approved smoke and grass poses repeat with it over 10.8 seconds. Read-only composition retains the complete sanctuary charm pass and original town; a locally retiled dirt apron grounds the repair yard while preserving the upper lane and woodland route. Native layers, 54 building poses and scene crops, opaque 4× looping/still review, 6× isolated view and 2× town still export to `assets/terrain/eldenmere/workshop/`. `python tools/test_eldenmere_workshop.py` checks native palette/alpha and source reconstruction, fixed sign attachment and full-frame animation composition, exact smoke reuse, independent 24×12 actor access and conversation clearance, preserved town pixels, reused grass/root motion, unchanged characters and lossless GIF colors/timing. The workshop interior, interactions and mill-quest solution remain future work; source recipe status controls approval.

Build the first sanctuary interiors with `python tools/build_eldenmere_sanctuary_interior.py`. Three retained prop atlases and the source recipe under `assets/source/terrain/eldenmere/sanctuary_interior/` export eighteen story and household props, including the family drawing, notes, breakfast settings, repaired textiles, reading furniture and three household supply bundles. Approved native architecture, furniture, kitchen pieces, benches, herbs and fire poses furnish a 10×10 bedroom, 12×10 hall and 16×10 kitchen/dining room. Separate room portal metadata links the hall to both rooms and to the approved courtyard entrance; all approaches, landings and furnishing access points pass the established 24×12 probe. Six S01 inspection lines are copied verbatim without modifying narrative files. The 36-frame, 300ms timeline combines 5.4s daylight, 1.2s fire and 1.8s kettle puffs made from an existing smoke glyph. Opaque 4× room loops/stills, a synchronized 2× comparison, connection plan, native layers, masks and metadata export to `assets/terrain/eldenmere/sanctuary_interior/`. `python tools/test_eldenmere_sanctuary_interior.py` checks hard-alpha materials, source exports, independent room navigation and portal connectivity, exterior doorway alignment, approved story text, delivery roles, localized motion, scene reconstruction, original actor pixels and lossless GIF timelines including held poses. Existing assets and narrative remain read-only; engine transfers, quest behavior and additional cast poses remain future work.
