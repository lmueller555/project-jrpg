# Crown soldier — frontal cinematic run candidate

> Review-media maintenance: byte-identical captures were consolidated.
> [The alias registry](../media_deduplication/README.md) preserves original
> filenames, exact hashes and their retained owners. Capture JSON records
> retain their historical paths and separate mode-specific results.

> Maintenance: preservation/provenance metadata was migrated during the
> [character-bank retirement](../veinhold_asset_retirement/README.md).
> Retained artwork and preview media are byte-identical. Original capture
> receipts remain evidence of their recorded revision; the migration receipt
> identifies retired paths and the explicit metadata changes.


Status: source/artwork PR for review. This pack supplies the soldier's frontal
run and a combined preview with Iselin's frontal candidate and production Lucan.
Live Shot 7, Shot 8, Gallery entries and shipped bakes retain their current art.

- [Normal-speed GIF](front_run.gif) · [60 FPS MP4](front_run.mp4)
- [Quarter-speed diagnostic](front_run_slow.gif)
- [Numbered drawings](contact_sheet.png) · [Model/cast comparison](cast_comparison.png)
- [Combined five-second camera preview](face_preview.mp4) · [Reduced Motion](face_preview.mp4)
- [Camera checkpoints](camera_filmstrip.png)
- [Sword-hand progression](sword_arm_progression.png) · [Shield rotation](shield_motion.png)
- [Terminal/ascent comparison](handoff_comparison.png) · [Terminal drawing](actor/pose_04.png)

## Character and motion

The twelve complete 128×128 RGBA drawings form an 800 ms two-step loop.
Four display ticks hold each drawing at 60 FPS. The 48-row manifest records
that exposure; it does not claim 48 unique drawings. Anchor `[64,116]`, nearest
sampling and `80/1.8` artwork pixels per metre match Lucan's frontal bank.

The open-face steel kettle helmet, silver armor, blue-grey short tunic and brown
boots follow the approved Crown soldier model. The sword remains in anatomical
right/viewer left; the plain round shield stays on anatomical left/viewer right.
The soldier has no red/gold cloth, plume or royal mantle. His restrained loaded
arm action differs from Lucan's broader effort. The shield turns between a
broad front, oblique edge and back/inside view as its shoulder advances/returns;
it is drawn into the figure, never repositioned as a detached prop.

Contact drawings 00/06 exchange legs; passing and flight drawings foreshorten
the boots and knees into frontal depth. Armor plates remain rigid while the
short cloth hem changes folds. Whole-image neck registration records two native
pixels of body bob. Each source bank uses one calibrated density; no drawing
is resized to fit its occupied height and no airborne foot is forced to ground.
Boot image Y represents depth as well as height, so these observations do not
claim an exact world-space foot-lock solution.

The first extension 04 reached the forward sword-hand extreme too early. A
complete redraw keeps the wrist lower until 05/06. Original compression 07
returned too far too soon; a whole-figure redraw places its hand just after
contact 06 on the way to passing 08. Drawings 10/11 also moderate the low sword
carry at the loop join. Original masters/cells remain retained history and are
not selected by the current cycle. The two exported faulty poses are labeled
`before_extension_pose.png` and `before_compression_pose.png`.

The [image observation fixture](../../../tests/fixtures/crown_front_run/README.md)
binds manually inspected brown glove/grip windows to their PNG hashes. Tests
measure those actual pixels relative to the recorded neck bob: 04 precedes the
forward 05/06 position, and 07 begins returning before most of the travel to 08.
Both faulty originals fail the corresponding ordering test. This is a local
regression observation, not a joint solver or proof of the whole animation.
Shield crops support visual review; no arbitrary shield-area threshold claims
attachment or correct articulation.

## Sources and reproduction

The [sprite and animation standard](../../SPRITE_ANIMATION_STANDARD.md) remains
the authoring authority. Raw ImageGen masters, exact prompts, generation/reference
hashes, technical reference crops and 524 protected live/source-file hashes are
in `assets/source/cinematics/fire_veinhold/crown_soldier_pixel_front_run/`.

`tools/export_prologue_crown_soldier_front_run.py` owns sixteen deterministic
products: twelve pose PNGs, frontal reference, manifest, candidate scene and
provenance. It reuses the unchanged Iselin exporter's technical extraction
helper. Operations are whole-cell extraction, uniform nearest sampling per
bank and whole-image neck translation. There are no detached limbs, warps,
blended in-betweens or per-pose occupied-height fitting.

The candidate scene references Iselin's unchanged transparent environment
bootstrap and frontal actor bank, plus Lucan's production frontal bank. The
preview utility renders fresh `PaintedBridge` raw scenery and composites it via
`CinematicFaceReveal.draw_unbaked`. It never uses the already baked cast frame
as scenery. Existing Iselin tests reconstruct the original production terminal
from raw scenery and actors to verify this compositor path.

The normal GIF uses repeating 70/60/70 ms exposures for 800 ms; the diagnostic
lasts 3200 ms. The loop MP4 displays five cycles over four seconds, 240 frames
at 60 FPS. Both five-second camera MP4s contain 300 displayed frames at 60 FPS.
All 301 inclusive camera samples, including the terminal still, are evaluated.
Normal/Reduced Motion camera equality is checked for every index, then both
renderer options are composited and their RGB pixels compared. Source caches
are released afterward. These are silent source-compositor clips, not live
Gallery captures or hardware playback/audio measurements.

## Camera and handoff

Lens, 1.5-second reveal tilt, 4 m/s travel, formation, actor offsets and timing
remain production values. The soldier starts at phase 0.1 seconds, retaining
his lane and ten-foot trailing distance. At global 47 seconds/local 5 seconds,
he reaches phase 0.3, logical row 18, drawing 04. `handoff.json` records its hash,
anchor, density, projected scale and world/ground positions with the actual
terminal camera. Iselin reaches her existing candidate drawing 02 at that point.

The old ascent-entry camera matches, but its soldier and Iselin are still painted.
`handoff_comparison.png` exposes that remaining mismatch. Compatible elevated
entry/turn banks for both characters and a coordinated frontal/ascent rebake
are required before live adoption. This PR does not activate either frontal
candidate or claim that new-art ascent transition is finished.

## Verification boundary

The chronological source sheets, registered native exports, comparison board,
sword/shield crops, camera checkpoints and terminal comparison were inspected
for identity, costume/equipment sides, limb exchanges, registration, overlap and
framing. Timing, image observations, reproducibility and cache tests support
that inspection; they cannot certify perceived naturalness or user approval.
Focused results are in `validation.json`. No full repository suite is claimed.
Protected-file checks cover existing live scenes/bakes, renderers/builders,
side runs, painted sources and the Iselin frontal candidate.

```sh
python tools/export_prologue_crown_soldier_front_run.py --check
python docs/reviews/veinhold_crown_soldier_front_run/build_preview.py --camera
python -m unittest tests.test_prologue_crown_soldier_front_run tests.test_prologue_iselin_front_run tests.test_cinematic_face_reveal tests.test_prologue_ascent_production
```
