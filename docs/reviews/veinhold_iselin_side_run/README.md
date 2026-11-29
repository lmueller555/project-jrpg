# Iselin cinematic side run — review candidate

The user approved the corrected Iselin and Crown soldier models, then authorized
Iselin's right-facing profile and side-running performance for review before
merging. This candidate retains the approved blue/silver costume, right-shoulder
mantle, left-front braid and unarmed hands. Model approval is separate from
approval of this new animation. Nothing here installs a replacement in the live
Gallery or changes an ordinary overworld actor.

- [Normal-speed loop](side_run.gif) · [60 FPS MP4](side_run.mp4)
- [Quarter-speed diagnostic](side_run_slow.gif)
- [Bridge-shot candidate preview](bridge_preview.mp4)
- [Numbered actual drawings](contact_sheet.png) · [Bridge filmstrip](bridge_filmstrip.png)

The performance contains 12 individually authored complete drawings over 800 ms.
The native 128×128 exports use a 64,116 anchor, nearest-neighbor sampling, and
four 60 Hz display ticks per drawing. Normal GIF exposures alternate 70/60/70 ms
to represent the 800 ms cycle within GIF's 10 ms timing resolution. The MP4 uses
exactly 60 display frames per second. Its 4-second loop contains five cycles.
The diagnostic GIF uses the same 12 drawings at one-quarter speed.

The three-second bridge clip uses the actual `CinematicBridgeRun` renderer,
production scenery/camera and actor formation, with only Iselin's source path
replaced by this candidate. Lucan's existing pixel run and the soldier's current
painted performance are unchanged. Source density matches Lucan's pixel bank.
The camera drifts toward the trailing soldier as in the production shot, so this
clip intentionally does not keep Iselin centered throughout. It is a silent
candidate-renderer capture, not a claim of live Gallery adoption. The inherited
side-shot travel/scale calibration remains unchanged; strict world-space stance
locking is not claimed by this art review.

## Construction and review

Sources, exact prompts, reference crops, technical annotation guides and all
ImageGen masters are retained under
`assets/source/cinematics/fire_veinhold/iselin_pixel_side_run/`.
`provenance.json` records the selected source cell for every drawing, bank-wide
sampling density, body registration, source/reference hashes and generation IDs.
The builder only extracts complete cells, nearest-samples each authored bank
uniformly and translates whole drawings onto their canvases. It never draws
anatomy, deforms limbs, interpolates images or fits each pose to occupied height.
Support drawings use their observed boot sole on the ground anchor; flight
drawings use a small separate crown-height curve without snapping airborne feet
onto the floor. One stable horizontal head landmark removes source-sheet padding
drift while preserving relative torso/hip/limb movement.

The first contact/flight keys established opposite near/far ownership. Subsequent
poses were inspected for actual support progression, rather than trusting their
generated labels. Two early labels were reversed after observing their planted
feet. Further complete redraws repaired early arm exchanges, held forward hands
and extra-hand output. At poses 3 and 8 the far hand naturally passes behind the
torso and is fully occluded; it remains visible through the opposite swing
extremes. Rejected originals, the three-hand intermediate and unsuccessful extra
support-foot studies remain in source history and are never selected as final
frames. Hair, braid, mantle and coat keep their attachments and have authored
follow-through in the complete images; they are not separate animated cutouts.

`validation.json` records reproducible exports, transparent canvas/clipping
checks, distinct source drawings, normal/slow GIF timings, exact 60 FPS video
counts, production sampler exposures and observed boot pixels through both
stance halves. Actual pose sheets and bridge-camera images were inspected for
identity, overlap and source/loop joins. These checks do not certify all motion
quality; the animation is awaiting the user's review.

```sh
python docs/reviews/veinhold_iselin_side_run/build_preview.py --previews
python docs/reviews/veinhold_iselin_side_run/build_preview.py --check
python docs/reviews/veinhold_iselin_side_run/check_preview.py
```

After approval, the next step is scoped integration of this source bank, followed
by the soldier's side run and the remaining frontal/elevated appearances. No
production scene or shared exporter should adopt this candidate implicitly.
