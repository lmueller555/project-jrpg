# Eagle exit after the crest

> Historical capture archive: redundant media from this review was pruned.
> Linked removed captures open the preserved Git revision; capture JSON, logs
> and claims below describe that original run. Local output paths in those
> records may therefore refer to archived files. See the
> [cleanup inventory and recovery instructions](../cutscene_media_cleanup/README.md).
> The [latest complete Gallery capture](../veinhold_crown_soldier_side_integration/README.md)
> and separately reviewed [frontal candidates](../veinhold_crown_soldier_front_run/README.md)
> remain local. Re-run capture commands into a fresh review directory, or
> inspect the recorded Git revision to reproduce historical evidence.

After cresting at 15s, the eagle descends through the lower edge at full sprite
scale. It has fully cleared the frame by 17s, leaving the rest of the ten-second
vista unobstructed. The camera continues a restrained forward push through 25s
instead of following the eagle down. There is no bird fade or shrink-away.

- [Updated production preview](https://github.com/lmueller555/project-jrpg/blob/b333b1afb7003e9b9d7c5a3c7748f75e6ab7f27b/docs/reviews/eagle_exit/shot01.mp4)
- [Reduced Motion preview](https://github.com/lmueller555/project-jrpg/blob/b333b1afb7003e9b9d7c5a3c7748f75e6ab7f27b/docs/reviews/eagle_exit/shot01_reduced_motion.mp4)
- [Exit frames at 15/15.5/16/16.5/17/20s](exit_filmstrip.png)
- [Unobstructed fortress at 20s](https://github.com/lmueller555/project-jrpg/blob/b333b1afb7003e9b9d7c5a3c7748f75e6ab7f27b/docs/reviews/eagle_exit/shot01_600.png)
- [Actual Gallery replay](https://github.com/lmueller555/project-jrpg/blob/b333b1afb7003e9b9d7c5a3c7748f75e6ab7f27b/docs/reviews/eagle_exit/gallery_replay.png)

The completed shot remains 25 seconds, with the same fortress, smoke, beacons,
wind and Gallery fixtures. Both individual and complete Gallery entries use
this production controller. Existing source artwork is unchanged.

**27 targeted tests passed**: controller timing/rendering/lifecycle, eagle exit
continuity and complete offscreen bounds, continued camera movement after the
exit, save/settings isolation and both Gallery entries' production completion.
See [test output](tests.log). Compilation, whitespace and capture-hash checks
pass. The 20 unrelated Gallery thumbnails/records remain unchanged.

Normal and Reduced Motion movies each capture 750 actual production Game.draw
frames at 30 Hz in a 960×640 Gallery viewport. Capture JSON records current art
and runtime hashes. Audio remains the existing offline production cue mix.
Earlier review folders retain historical versions.

```sh
PYTHONPATH=.:tests SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m unittest \
  tests.test_fire_veinhold_opening \
  tests.test_gallery_catalogue.GalleryCatalogueTests.test_fire_veinhold_opening_production_completion \
  tests.test_gallery_catalogue.GalleryCatalogueTests.test_fire_veinhold_shot_01_production_completion \
  tests.test_gallery_catalogue.GalleryCatalogueTests.test_fire_veinhold_lists_complete_replay_and_only_completed_shots -v
python tools/capture_fire_veinhold_opening.py
python tools/capture_fire_veinhold_opening.py --reduced-motion
python tools/capture_gallery.py --mode thumbnails \
  --scene fire_veinhold_opening --scene fire_veinhold_shot_01 \
  --out docs/reviews/eagle_exit/gallery
```
