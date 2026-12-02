# Fire Veinhold orbit — isolated quality study

> Maintenance: preservation/provenance metadata was migrated during the
> [character-bank retirement](../veinhold_asset_retirement/README.md).
> Retained artwork and preview media are byte-identical. Original capture
> receipts remain evidence of their recorded revision; the migration receipt
> identifies retired paths and the explicit metadata changes.


Status: review candidate only. This study does not replace any shipped frame,
activate a Gallery entry, change the 55-second film, or rebuild the full orbit.
The existing [scene document](../../narrative/scenes/FIRE_VEINHOLD_PROLOGUE.md)
remains the owner of cinematography and staging.

## Review

- [Three primary before/after views](comparison_board.png)
- [Six candidate checkpoints](candidate_checkpoints.png)
- [Four-way resolution control at 90 degrees](resolution_control.png)
- [Opening handoff motion, 0–0.5 seconds, 60 FPS](https://raw.githubusercontent.com/lmueller555/project-jrpg/1e244f18c19db7fc0ce13c97caf1102d50df9012/docs/reviews/veinhold_orbit_quality_study/opening_motion.mp4)
- [Side-view motion, 2–3 seconds, 60 FPS](https://raw.githubusercontent.com/lmueller555/project-jrpg/1e244f18c19db7fc0ce13c97caf1102d50df9012/docs/reviews/veinhold_orbit_quality_study/side_motion.mp4)
- [Compact 20 FPS motion excerpt](motion_preview.gif) · [Motion filmstrip](motion_filmstrip.png)
- [Early crops](crops_0043.png), [side crops](crops_0150.png), [reverse crops](crops_0300.png)

The primary views are production indices 43 (0.717s, approximately 10 degrees),
150 (2.5s, 90 degrees) and 300 (5s, 180 degrees). Diagnostic indices 0, 98 and
202 check the initial view and oblique angles. Each candidate is available at
1920×1280 in `candidate/2x/` and as a Lanczos downsample to 960×640 in
`candidate_display/`. The comparison boards use the same camera and image
regions. Crop enlargements use nearest sampling solely for pixel inspection.

The resolution control separates four conditions: the existing production
image, original assets freshly rendered at 2x and downsampled, candidate assets
rendered natively at 960×640, and candidate assets supersampled at 1920×1280.
It does not present sharpening an existing image as newly authored detail.

The motion clips are **native 960×640 renders**, with a new camera render for
every 60 Hz display tick. The opening clip displays 30 frames and evaluates 31
inclusive samples; the side clip displays 60 and evaluates 61. Terminal stills
do not add playback time. The GIF samples those clips at 20 FPS and cuts from
the opening window to the side window; it is not a complete orbit or a continuous
1.5-second portion of the film. All clips are silent offline review renders,
not live Gallery captures or hardware performance/audio measurements.

## Asset and model changes

Four new, unchanged ImageGen masters are 1254×1254 each, compared with the
original 627×627 schist, masonry, steel and ocean images. Exact prompts,
generation identifiers, original-reference hashes and master hashes are retained
in `assets/source/cinematics/fire_veinhold/orbit_quality_study/`. These are new
authored materials, not enlarged old textures. Their base world-space mapping
scales remain independent of image dimensions. The ocean adds a second mapping
scale and reduced contrast to break the conspicuous single repeating pattern.

The opt-in terrain uses continuous world-space variation instead of the old
angular ridge modulation. A smooth platform-to-slope transition removes the old
height discontinuity at y=45 while preserving the crater rim and its shallow
floor. A targeted height/rim regression checks that actual geometry function. More tessellation supports smooth crater/slopes and
coastlines, with one shared central vertex instead of degenerate centre faces.
Rounded shore buttresses replace the five-sided needles. The approved island,
fortress and bridge staging remains recognizable. Added keep bearing ledges,
corner seating, roof fascia, bridge abutments and continuous under-deck members
refine exposed structural joins without relocating the facility.

A native-material first test was too plain. Applying the old view paintings to
the reshaped model then exposed stretched/misaligned detail. The selected
candidate instead uses new front/side/reverse surface paintings authored from
its own actual geometry guides, with the approved opening plate as the style
reference. Their original 1536×1024 masters, prompts and guide hashes are in
`paint/`. These paintings are not claimed to have doubled dimensions. Their
visible-face projections use UV/BVH eligibility plus normalized camera-angle
weights. The matching front, side or reverse reference dominates its own angle;
intermediate views blend material contributions with a small base-material
accumulator. Grazing-angle rejection limits stretched projection on steep faces;
the volcanic base material also uses a corrected linear-color range to preserve
its rock variation instead of crushing it to a brown constant. This corrects the legacy layer order that allowed the last painted
reference to override an earlier view. Detailed materials supply uncovered faces. Camera renders, rather than
independently painted animation frames, produce the motion clips.

The main crater remains dormant, the distant island active, the facility
amber-lit, and red alarms inactive throughout the orbit. Existing complete smoke
animation, camera path, 5-second duration, global clock, two bridges and the
reservoir/conduit arrangement remain the production staging references.

## Isolation and reproduction

`tools/build_prologue_orbit.py --quality-study` provides an explicit output
boundary. Unlike its legacy `--preview` path, study mode never saves the
production packed scene, source config, continuation manifests or camera banks.
It also skips the production projection-plate preparation and post-export pass.
Invalid study ranges/scales and mixed production options fail before Blender
or write-capable preparation. Normal production options retain their original
path; this PR does not silently redirect an existing production command.

`tools/prologue_orbit_quality.py` owns candidate geometry/material adjustments
and isolated path validation. The existing architecture/projection helpers are
reused unchanged. The candidate's packed 2x Blender scene and per-run settings
are retained; intermediate native motion PNGs are rebuildable scratch products.
Their hashes remain in the receipt, while selected high-resolution stills,
encoded previews and source geometry guides are committed.

```sh
python tools/build_prologue_orbit.py --quality-study guides --study-frames 0,150,300 --scale 1 --samples 16
python tools/build_prologue_orbit.py --quality-study candidate --study-frames 0,43,98,150,202,300 --scale 2 --samples 16
python tools/build_prologue_orbit.py --quality-study control --study-frames 150 --scale 2 --samples 16
# Render native motion windows plus diagnostic stills:
python tools/build_prologue_orbit.py --quality-study candidate --study-frames "$(python -c 'print(",".join(map(str,sorted(set(range(31))|set(range(120,181))|{43,98,202,300}))))')" --scale 1 --samples 16
python tools/build_orbit_quality_previews.py
python -m unittest tests.test_orbit_quality_study tests.test_cinematic_perspective tests.test_fire_veinhold_opening tests.test_cinematic_smoke tests.test_cinematic_facility
```

The guide command is a reproducibility aid for the saved guide images; generating
new paint is a separate authored operation with retained prompts. Regenerating
images does not promise identical ImageGen output. Frozen masters plus the
recorded Blender version/settings are the render inputs.

## Acceptance boundary

Camera, source hashes, dimensions, retained artifacts, exact downsampling,
video timing and 2,665 protected production-file hashes receive automated checks.
The source materials, guide-aligned paintings, actual rendered checkpoints,
fixed image crops and motion filmstrips receive visual inspection. Tests cannot
certify artistic quality, natural geology, seamless texture coverage or user
approval. The candidate remains available for review without live adoption.

Inspection of the rendered comparisons still finds a material boundary across
the distant Damar headland in the early view. The opening relief also retains
the old painted layout while the candidate exposes its revised geometry; that
handoff needs coordinated shot-continuity work. Extraction-structure seating and
surface coverage need review across the complete turn. These are visible review
limits, not problems certified away by the automated checks. The study is not
presented as matching every detail of the approved establishing painting.

This PR does not claim a finished 301-frame replacement, complete repaired
opening/alarm joins, a 1080p shipping renderer or a universal 60 FPS hardware
guarantee. Full-turn coverage and neighboring-shot continuity belong to the
subsequent adoption PR after visual review. Measured checks and render evidence
are recorded in `validation.json` and `review_receipt.json`.
