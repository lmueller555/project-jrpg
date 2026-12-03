# Crown soldier side run — live Gallery adoption

> Review-media maintenance: byte-identical captures were consolidated.
> [The alias registry](../media_deduplication/README.md) preserves original
> filenames, exact hashes and their retained owners. Capture JSON records
> retain their historical paths and separate mode-specific results.

> Asset-retirement update: the old painted side banks and Lucan frontal/ascent
> banks were retired after this review. Removed inputs are recoverable at
> `9a4769401293d33470d8242d3528d8afb7efb278`; historical captures and commands
> remain bound to their own recorded review revision.
> See the [current source inventory, commands and recovery receipt](../veinhold_asset_retirement/README.md).


Shot 6 and seconds 39–42 of the complete 55-second opening now use the reviewed
Crown soldier pixel-art bank. This completes the three runners' side-view
conversion. The twelve production PNGs and animation manifest are byte-identical
to the [reviewed source pack](../veinhold_crown_soldier_side_run/README.md).
No artwork, cadence, staging or camera is redrawn/retimed in this integration.

The production scene changes only the soldier's animation reference to
`shot06/characters/crown_soldier_pixel/animation.json`. Source density, `[64,116]`
anchor, nearest sampling, 800 ms cycle and four 60 Hz ticks per drawing are retained.
His 0.3-second phase offset, 10-foot trailing gap, lane, ground position and
footfall contacts are unchanged. Lucan and Iselin's artwork is preserved.

## Export ownership and historical records

`tools/export_prologue_crown_soldier_side_run.py` remains the single drawing
recipe. Its default command writes/checks 14 production products; `--review`
selects the 16 retained source-review products. The preview utility delegates to
that recipe. Runtime loads only production assets, never files under reviews.
Original source masters, rejected cells, prompts, previews and the source PR's
validation record remain intact as history. Current provenance records adoption.

The retained protected-reference snapshot includes the scene hash before
adoption. Tests reconstruct that scene by replacing only the new soldier path
with its former value, then compare the exact old hash. This protects every
other scene field rather than discarding the source PR's staging guarantee.
Iselin's provenance and candidate scene are refreshed for the changed shared
scene reference; her drawings and manifest remain unchanged. Her old candidate
videos retain their original supporting cast and are labeled as history.

## Actual Gallery evidence

These clips pass through `Game.draw` in disposable, save-disabled Gallery
sessions. Each has native stills, replay/return screenshots, a filmstrip and
JSON containing frame counts, state, source hashes, timing and cache measurements.

| Entry | Normal | Reduced Motion | Frames at 60 FPS |
| --- | --- | --- | --- |
| Individual side shot | [MP4](shot06.mp4) | [MP4](shot06_reduced_motion.mp4) | 180 each / 3 seconds |
| Complete opening | [MP4](https://raw.githubusercontent.com/lmueller555/project-jrpg/a3981376b0c97914ae24a8f83571dbfc97c07f47/docs/reviews/veinhold_crown_soldier_side_integration/complete.mp4) | [MP4](https://raw.githubusercontent.com/lmueller555/project-jrpg/a3981376b0c97914ae24a8f83571dbfc97c07f47/docs/reviews/veinhold_crown_soldier_side_integration/complete_reduced_motion.mp4) | 3300 each / 55 seconds |

The two full-opening MP4 links above are pinned to the exact review checkout. The individual side-shot clips and all validation records remain here.

All four sessions complete naturally, return to the Gallery, release runner
surfaces and write no journey/settings files. Peak runner-image cache
reservations are 15,532,032 bytes in both presentations. These are offline SDL
dummy measurements, not a hardware frame-rate guarantee. Audio is reconstructed
from production cues/WAVs, not recorded mixer loopback or a listening review.

The [45-sample motion sheet](shot06_motion_sheet.jpg), normal/Reduced Motion
filmstrips and native checkpoints were inspected for the soldier's entry,
feet, overlap and framing during the existing camera drift. The
[side/front comparison](side_to_front_boundary.png) records the existing shot
cut and the subsequent older frontal artwork. This is sampled-frame inspection;
artistic gait acceptance is not inferred from hashes or encoded frame counts.

The Gallery thumbnail was recaptured. Its image is unchanged because its
representative cue shows the leaders before the trailing soldier enters;
`assets/ui/gallery/capture.json` now records the current production hashes.
The focused Gallery replay composition is retained under `gallery/`.

## Verification and remaining scope

The focused tests freeze all twelve reviewed PNG hashes, reproduce production
and review exports, check exact manifest bytes, actual four-tick exposure,
contact timing and formation, compare candidate/live pixels in both modes, and
verify observed supporting-boot progression. Existing checks cover standalone/
complete-reel parity, audio cues, pause/focus/skip, completion and cleanup.
All 74 focused adoption/bridge/cast/audio/capture tests and 91 opening/ascent/
Gallery tests pass. Commands are recorded in `validation.json`.

The existing cast exporter reproduces all 119 products. Frontal source/output
integrity passes for all 304 outputs; ascent verification passes all 634 native
bank files and both 481-sample segments. Shared renderers and existing baked
banks remain untouched. No fresh frontal/ascent bake or full repository suite
is claimed. Compilation and whitespace checks pass.

```sh
python tools/export_prologue_crown_soldier_side_run.py --check
python tools/export_prologue_crown_soldier_side_run.py --review --check
python tools/capture_fire_veinhold_opening.py --shot-id bridge_running --out /tmp/crown-gallery
python tools/capture_fire_veinhold_opening.py --shot-id complete --reduced-motion --out /tmp/crown-gallery
```

The legacy painted side bank remains as a reproducible historical output of
`tools/export_prologue_runners.py`, with retained source/audit/review consumers.
It is no longer selected by the live side shot. The soldier's and Iselin's
frontal/elevated performances remain live and require their own conversions.
The inherited travel calibration is preserved; exact world-space foot locking
is not claimed. Ordinary actors/portraits and the rejected orbit experiment are
outside this PR.
