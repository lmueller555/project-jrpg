# Iselin — frontal cinematic run candidate

> Review-media maintenance: byte-identical captures were consolidated.
> [The alias registry](../media_deduplication/README.md) preserves original
> filenames, exact hashes and their retained owners. Capture JSON records
> retain their historical paths and separate mode-specific results.

> Maintenance: preservation/provenance metadata was migrated during the
> [character-bank retirement](../veinhold_asset_retirement/README.md).
> Retained artwork and preview media are byte-identical. Original capture
> receipts remain evidence of their recorded revision; the migration receipt
> identifies retired paths and the explicit metadata changes.


Status: source/artwork PR for user review. This pack does not activate the new
performance in the live Gallery. The approved model/side run remain appearance
references; the new frontal reference and cycle are candidates for review.

- [Normal-speed GIF](front_run.gif) · [60 FPS MP4](front_run.mp4)
- [Quarter-speed diagnostic](front_run_slow.gif)
- [Numbered drawings](contact_sheet.png) · [Model/cast comparison](cast_comparison.png)
- [Five-second camera preview](face_preview.mp4) · [Reduced Motion](face_preview.mp4)
- [Camera checkpoints](camera_filmstrip.png)
- [Right-hand correction](hand_progression.png)
- [Terminal/ascent comparison](handoff_comparison.png) · [Terminal drawing](actor/pose_02.png)

## Character and performance

Twelve complete drawings form an 800 ms two-step cycle, presented at 60 FPS with
four display ticks per drawing. The transparent 128×128 frames use anchor
`[64,116]`, nearest sampling and Lucan's frontal density of `80/1.8` artwork
pixels per metre. They do not inherit the old painted density or the side-shot
scale multiplier. The manifest has 48 timing rows, each PNG referenced four
times; it does not claim 48 unique drawings.

White hair, blue eyes, blue/silver coat, dark trousers/boots and empty hands
follow the reviewed cinematic model. Her right-shoulder mantle is viewer left;
her left-front braid is viewer right. Contacts 00/06 exchange the legs and
opposite arms. Frontal knee/boot motion uses depth and foreshortening rather
than sideways kicks. Head/chest/pelvis keep a coherent forward heading while
the shoulders and hips counterrotate through the complete drawings.

The long hair has a baseline trailing/leftward component; the braid bends and
lags from its fixed root. The mantle changes folds from its shoulder fastening
through the free hem, while coat panels react to alternating thighs. Those
motions belong to each flattened figure, not separate overlays. A small
recorded neck-height curve gives two native pixels of body bob. Source banks
use uniform densities from the shared body/head/costume proportions, without
fitting every drawing to its occupied height. Front-view boot height also
represents depth; the ground anchor is not repeatedly moved to the lowest boot.

The first left-compression drawing dropped the right fist too quickly after
its forward contact. The first complete repair kept it too high. A second
complete redraw places the fist near the lowest coat fastening, between the
forward and passing poses. The superseded raw cells/master and
`before_compression_pose.png` / `before_compression_fix.gif` remain labeled
history, never selected for the current cycle.

`tests/fixtures/iselin_front_run/hand_observations.json` binds the inspected
right-hand windows in drawings 06/07/08 to their actual PNG hashes. Warm skin
pixels show the hand returning through the new intermediate after accounting
for the small neck bob. The old 07 has no hand pixels in that intermediate
window and fails the negative control. This is a scoped image observation,
not an anatomical solver or proof of the entire gait/cloth performance.

## Source ownership and previews

The [sprite and animation standard](../../SPRITE_ANIMATION_STANDARD.md) remains
the authoring authority. Raw masters, exact prompts, generation ancestry,
reference crops/enlargements and protected live-file hashes are in
`assets/source/cinematics/fire_veinhold/iselin_pixel_front_run/`.

`tools/export_prologue_iselin_front_run.py` owns the 19 deterministic source
products: twelve drawings, frontal reference, manifest, clear environment
bootstrap, camera metadata, candidate scene and provenance. It only extracts,
nearest-samples and translates complete authored figures. No limb generation,
warping, image interpolation, detached parts or occupied-height fitting is used.
The review utility delegates to that recipe.

The normal GIF's 70/60/70 ms exposures repeat four times for 800 ms on GIF's
centisecond clock. The diagnostic lasts 3200 ms. The normal MP4 shows five
cycles over four seconds / 240 display frames, including native and 4× views.

The camera previews use freshly rendered `PaintedBridge` raw scenery plus
`CinematicFaceReveal.draw_unbaked`. The metadata bootstrap is transparent;
previously baked characters are never used as scenery. Only Iselin's source
path changes in the candidate. Lucan and the soldier, lens, movement, 1.5-second
tilt and formation retain their production configuration. An original-cast raw
reconstruction is checked against the existing baked terminal to validate this
preview path.

Both five-second videos have 300 displayed frames. All 301 inclusive camera
samples are evaluated, including the terminal still. Normal/Reduced Motion
currently share the essential tilt: camera equality is checked at every sample,
then the fresh projection is composited through both renderer options and the
resulting pixels compared. Diagnostic source caches are closed afterward.
These are silent source-compositor clips, not live Gallery captures or hardware
playback/audio measurements.

## Phase and the ascent handoff

The starting phase is 0.766666… seconds, inherited from the preceding side run.
It is not reset to contact 00. At global 47 seconds the phase is 0.166666…,
logical row 10 / drawing 02. `handoff.json` records the exact source PNG hash,
anchor, density, projected scale, camera and world/ground positions.

The existing ascent's entry camera matches this terminal, but it still contains
the painted Iselin. The comparison intentionally shows the remaining visual
mismatch. Compatible elevated entry/turn drawings and a coordinated baked-bank
update are required before live adoption; this PR does not claim a seamless
new-art ascent or create those directional banks.

## Verification and review boundary

The chronological source sheets, native exports, model/cast comparison, hand
crops, camera checkpoints and terminal comparison were inspected for identity,
costume sides, limb connections/exchanges, source joins, overlap, cloth volume,
framing and phase. Timing/image checks support that review; generating a movie
or passing tests is not a claim of perceptual playback approval. Final visual
acceptance remains with the user.

Focused tests and export/capture facts are recorded in `validation.json`.
Protected-reference checks retain the live scenes, side run, painted frontal
sources, shared renderer/builder files and existing frontal baked bank. No
production scene, Gallery thumbnail, ordinary sprite, portrait, source builder
or shipped bake is modified. No full repository suite is claimed.

```sh
python tools/export_prologue_iselin_front_run.py --check
python docs/reviews/veinhold_iselin_front_run/build_preview.py --camera
python -m unittest tests.test_prologue_iselin_front_run tests.test_cinematic_face_reveal tests.test_prologue_ascent_production tests.test_prologue_iselin_side_run
```
