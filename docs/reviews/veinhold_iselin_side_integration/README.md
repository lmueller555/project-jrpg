# Iselin side run — live Gallery integration

> Asset-retirement update: the old painted side banks and Lucan frontal/ascent
> banks were retired after this review. Removed inputs are recoverable at
> `9a4769401293d33470d8242d3528d8afb7efb278`; historical captures and commands
> remain bound to their own recorded review revision.
> See the [current source inventory, commands and recovery receipt](../veinhold_asset_retirement/README.md).


> Historical capture archive: redundant media from this review was pruned.
> Linked removed captures use the historical-media recovery guide or a retained
> mapped revision. Capture JSON, logs and claims below describe the original run.
> Local output paths in those
> records may therefore refer to archived files. See the
> [cleanup inventory and recovery instructions](../cutscene_media_cleanup/README.md).
> The [latest complete Gallery capture](../veinhold_crown_soldier_side_integration/README.md)
> and separately reviewed [frontal candidates](../veinhold_crown_soldier_front_run/README.md)
> remain local. Re-run capture commands into a fresh review directory, or
> inspect the recorded Git revision to reproduce historical evidence.

The approved source pack now drives Iselin in Shot 6 and seconds 39–42 of the
55-second complete Fire Veinhold opening. All twelve PNGs and the animation
manifest are byte-identical to the [approved source review](../veinhold_iselin_side_run/README.md).
Only her animation reference changes in the production scene. Camera, formation,
phase offsets, 800 ms cycle, footstep contacts and other actors are preserved.

`tools/export_prologue_iselin_side_run.py` is the canonical export owner. It
extracts/registers the same complete authored cells into the production
`shot06/characters/iselin_pixel/` bank. The source-preview utility delegates to
that implementation. Runtime never loads a review-directory asset. Production
provenance records the sources, registration, exporter hash and adoption state.
The original preview videos and their historical captions remain intact.

## Actual Gallery evidence

These captures pass through `Game.draw` in disposable, save-disabled Gallery
sessions. Each has a filmstrip, selected native PNGs, replay/return screenshots
and a JSON record of state, source hashes, performance and resource cleanup.

| Entry | Normal | Reduced Motion | Frames at 60 FPS |
| --- | --- | --- | --- |
| Side-running shot | [MP4](../history_media_rewrite/README.md#recovering-a-review-file) | [MP4](https://github.com/lmueller555/project-jrpg/blob/2e25dd222a502ea06cde3b6b4fbd73b1e88bdae7/docs/reviews/veinhold_iselin_side_integration/shot06_reduced_motion.mp4) | 180 each / 3 seconds |
| Complete opening | [MP4](../history_media_rewrite/README.md#recovering-a-review-file) | [MP4](https://github.com/lmueller555/project-jrpg/blob/2e25dd222a502ea06cde3b6b4fbd73b1e88bdae7/docs/reviews/veinhold_iselin_side_integration/complete_reduced_motion.mp4) | 3300 each / 55 seconds |

All four sessions naturally complete, return to the Gallery and write no journey
or settings files. Runner caches release all surfaces. Normal/reduced side-shot
peak runner cache reservations are 20,668,416 / 19,812,352 bytes respectively.
The recorded side-shot p95 draw/update times are 9.66 / 7.91 ms in SDL dummy.
These are offline environment measurements, not hardware playback guarantees.
Audio is reconstructed from production cues and WAVs, not recorded SDL loopback.

The actual side-shot filmstrip and [45-sample motion sheet](shot06_motion_sheet.jpg)
were inspected for source identity, near/far exchange, ground placement, coat
movement, lane overlap and framing as the camera drifts to the soldier. The
[shot boundary comparison](../history_media_rewrite/README.md#recovering-a-review-file) and complete-reel
checkpoints document the existing cut into the frontal camera. This is sampled
frame inspection and technical playback evidence, not a claim of perceptual
hardware audio review or a new approval of the unchanged source animation.

## Validation

- The dedicated adoption tests freeze all twelve user-approved PNG hashes,
  reproduce the production products, compare the approved manifest, check actual
  four-tick exposures and phase/contact timing, and compare normal/reduced live
  rendering with the approved candidate at ten timeline checkpoints.
- The bridge tests compare standalone and complete-reel states/pixels and cover
  pause, focus, completion and cache cleanup. Audio and capture checks retain
  the production footfall schedule and capture contracts.
- The Lucan/frozen-cast exporter still reproduces all119 products. Frontal
  source hashes and all304 output hashes match their existing recipe. Ascent
  integrity verification passes for all634 native bank files and both481-sample
  segments. No shared renderer, existing cast exporter or baked bank changed.
- 65 focused adoption/bridge/cast/audio/capture tests and 91 opening/ascent/
  Gallery tests pass. The three adoption tests also passed again with frozen
  approval hashes.
- Compilation and whitespace checks pass. See `validation.json` for commands
  and completed test totals. No full repository test suite is claimed.

Reproduce the artwork and review exports:

```sh
python tools/export_prologue_iselin_side_run.py --check
python docs/reviews/veinhold_iselin_side_run/build_preview.py --check
python docs/reviews/veinhold_iselin_side_run/check_preview.py
```

Capture either entry into a fresh review directory, adding `--reduced-motion`
for the alternate presentation:

```sh
python tools/capture_fire_veinhold_opening.py --shot-id bridge_running --out /tmp/iselin-gallery
python tools/capture_fire_veinhold_opening.py --shot-id complete --out /tmp/iselin-gallery
```

## Reference audit and remaining work

The old painted Shot 6 Iselin bank is no longer selected by the scene. It is
retained because `tools/export_prologue_runners.py` still reproduces all three
historical painted banks; motion audits, source recipes and older review
ledgers retain their corresponding references. Those commands must not be
silently broken by deleting their outputs. The raw masters and approval evidence
also remain intact. Frontal/elevated Iselin banks are still live and unrelated
to this side-view adoption. The Crown soldier still uses painted running art.
Ordinary overworld actors, portraits and Ice Reaper references are unchanged.

The inherited travel calibration is preserved; strict world-space foot locking
is not claimed. Iselin still changes art treatment in the subsequent frontal
and elevated shots until those performances receive their own approved drawings.
The next art task is the Crown soldier's matching side run. The abandoned orbit
experiment is excluded entirely.
