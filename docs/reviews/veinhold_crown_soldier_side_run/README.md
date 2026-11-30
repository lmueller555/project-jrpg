# Crown soldier — right-facing cinematic run candidate

> Review-media maintenance: byte-identical captures were consolidated.
> [The alias registry](../media_deduplication/README.md) preserves original
> filenames, exact hashes and their retained owners. Capture JSON records
> retain their historical paths and separate mode-specific results.

Status: the reviewed actor bank is now adopted by the live side-running Gallery
shot and seconds39–42 of the complete opening.
[Live integration evidence](../veinhold_crown_soldier_side_integration/README.md)
records production playback. The original source previews below keep their
historical candidate labels; the standing model remains the appearance owner.

- [Normal-speed loop](side_run.gif) · [60 FPS MP4](side_run.mp4)
- [Quarter-speed diagnostic](side_run_slow.gif)
- [Numbered drawings](contact_sheet.png) · [Cast/model comparison](cast_comparison.png)
- [Production-renderer bridge candidate](bridge_preview.mp4)
- [Reduced Motion candidate](bridge_preview_reduced_motion.mp4)
- [Bridge filmstrip](bridge_filmstrip.png) · [Reduced Motion filmstrip](bridge_filmstrip_reduced_motion.png)

## Drawing and performance

Twelve complete right-facing drawings form an800ms two-step cycle. Transparent
128×128 frames use the64,116 anchor, nearest sampling, and the same drawing
multiplier/density as Lucan and Iselin. Every drawing lasts four60Hz display
ticks. The manifest retains24 sampling rows, each drawing referenced twice;
these are not24 unique drawings. The normal GIF alternates70/60/70ms exposures
four times to represent800ms on GIF's centisecond clock. Its quarter-speed
version lasts3200ms. The normal MP4 contains five cycles /240 ticks /4 seconds.
The card includes native-size and4× views.

The soldier retains his open steel helmet, silver armor, blue-grey short tunic,
brown boots, right-hand sword and left-arm plain round shield. In the right
profile his sword arm is near and his shield arm is far. The shield sweeps
from forward exposure to a side/rear rim behind the torso. Natural hidden
portions are not drawn through the body to prove their existence.

Contacts0/6 exchange the legs. Supporting boot pixels progress backward
through0→1→2 and6→7→8. Flight/landing-approach drawings keep airborne feet
above the ground rather than snapping their lowest boot onto the floor.
The near sword wrist moves through backward, passing and forward positions,
with restrained counterbalancing shield carry. Armor retains its plate shapes;
the short tunic changes silhouette with weight/leg exchange. The two neutral
flight passes are deliberately similar profile geometries; both are distinct
complete drawings. The source sheet and chronological native exports were
inspected for connections, equipment ownership, overlap, body proportions,
phase ordering and loop joins. The cast board and native bridge stills were
also inspected. Encoded-frame/timing verification is not a substitute for the
user's visual review or proof of perceptual playback quality.

## Construction and reproducibility

The authoritative rules are the
[sprite and animation standard](../../SPRITE_ANIMATION_STANDARD.md).
Raw ImageGen masters, exact prompts, reference crops/enlargements, generation
records and protected reference hashes are retained under
`assets/source/cinematics/fire_veinhold/crown_soldier_pixel_side_run/`.
Rejected/unused cells remain in those masters and are excluded by the explicit
selection recipe. The early sword-arm passes and left compression were revised
as complete drawings; no detached parts, procedural limbs or blended frames
are used.

`tools/export_prologue_crown_soldier_side_run.py` is the single export owner,
including the candidate manifest, whole-image registration, source hashes and
provenance. Bank-wide uniform source densities are recorded from the common
model/head/armor proportions; poses are never independently fitted to their
occupied height. Reviewed supporting boot soles supply contact registration;
a separate helmet-crown curve registers airborne drawings. The preview utility
calls this exporter rather than maintaining a second artwork recipe.

```sh
python tools/export_prologue_crown_soldier_side_run.py --review --check
python docs/reviews/veinhold_crown_soldier_side_run/build_preview.py --previews
python -m unittest tests.test_prologue_crown_soldier_side_run tests.test_cinematic_bridge_run
```

## Original candidate bridge presentation and source-PR scope

The two silent3-second bridge clips use the actual `CinematicBridgeRun` owner
at960×640 /60 FPS /180 frames. `bridge_scene.json` substitutes only the soldier's
review bank, retaining Lucan/Iselin, environment, camera, lanes, ten-foot trailing
gap,0.3-second phase offset and contacts. Because the camera is low and only
reaches the soldier late in the shot, these clips cannot replace full-body
review of his arm/upper-body motion. Reduced Motion is sampled through its
actual renderer option. Neither clip is a live Gallery capture.

The original source PR modified no production scene, shared renderer, ordinary
sprite, portrait or Gallery thumbnail. Its candidate captures retained the old
soldier bank in the live Gallery; subsequent adoption is documented separately. The
existing travel calibration is inherited; exact world-space support-foot
locking is not claimed by this source-art review. Frontal/elevated performances
and legacy deletion are separate work. The abandoned orbit experiment is
excluded. The integration PR now adopts the exact reviewed drawing bank in the live side
shot and complete reel; frontal/elevated appearances remain separate.

The original source PR's focused verification and23-test record remain in
`validation.json`. Current Gallery captures and adoption checks are recorded
in the separate integration review. No full repository suite or hardware/audio
review is claimed.
