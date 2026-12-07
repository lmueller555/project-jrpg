# Main island — approved materials, lighting and pixel finish

**Status: approved by the user for the new Blender environment.**

[View the approved materials and lighting pixel study R1](painted_materials_lighting_pixel_study_R1.png).
[approval.json](approval.json) pins its exact hash, source references and approval.
Original study/awaiting-review text remains in the approved image; the manifest
records the subsequent approval without repainting it.

The [reference-to-3D standard](../../../../../../../../docs/REFERENCE_TO_3D_STANDARD.md#2-establish-shared-scene-and-pixel-art-conventions)
owns Blender pixel authoring, render/compositing conventions and moving-camera
calibration. The [parent package](../README.md) owns this island's geometry.
This sheet governs the pixel finish where earlier paintings use finer brushwork;
their measured dimensions, landforms, palette and lighting intent remain valid.

## Material and lighting targets

The sheet pairs the same material identity under neutral inspection and moonlight.
Its clustered texture, stepped contours, controlled shading ramps and dark edge
accents are informed by actual Ice Reaper frames and Lucan's cinematic sprite,
pinned in the manifest. Preserve the island's volcanic palette rather than
copying the Ice Reaper setting's snow colors.

| Material | Appearance and response |
| --- | --- |
| Dry basalt | Fractured charcoal rock, matte finish, restrained clustered highlights |
| Wet basalt | Same geology, dark wet band and selective cool highlights |
| Rust-red ash | Granular muted red-brown mineral color; stays non-emissive at night |
| Crater ash and talus | Dry dark floor, fine ash and readable angular fragments |
| Hardy scrub | Sparse low olive/yellow-green clusters; subdued under moonlight |
| Seawater | Cold blue wavelets, discrete glints, interrupted foam and broken reflections |

The [approved night pair](../nighttime/README.md) retains one moon direction:
world azimuth 120°, elevation 15°, apparent diameter 0.8°. WNW-looking-ESE shows
the moon and silver water path. ESE-looking-WNW keeps the moon behind the camera,
lights the facing slopes and has no repeated broad reflection path. Dry ground,
scrub and faint residual steam do not emit light. No magma or eruption is added.

## Calibration and current limits

Start with a 480×320 logical render enlarged exactly 2× by nearest-neighbor to
960×640, retaining 60 FPS timing. This is the approved first trial; select and
record production settings after comparison with actual sprites and moving-camera
evidence under the central standard. Texture pixels, world units and screen pixels
are separate quantities. The generated sheet is not an exact texture atlas,
certified pixel grid, color-calibrated shader result or production render.

No `.blend`, material nodes, animated effects, movie player or Gallery integration
is delivered by this reference package. The three independent likeness reviews
and applicable technical checks apply to the later completed 3D candidate.

The production [Blender material study](../../material_study/README.md) applies
these targets in a separate source package with its own local acceptance record.
