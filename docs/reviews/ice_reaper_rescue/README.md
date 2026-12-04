# Ice Reaper: coordinated rescue review

> Review-media maintenance: byte-identical captures were consolidated.
> [The alias registry](../media_deduplication/README.md) preserves original
> filenames, exact hashes and their retained owners. Capture JSON records
> retain their historical paths and separate mode-specific results.

[Watch the full twenty-second preview](https://raw.githubusercontent.com/lmueller555/project-jrpg/a2d60562d0a9e8b6c2cc27fa41b63e42d8608370/docs/reviews/ice_reaper_rescue/preview.mp4) — 60 FPS, with Wintermute2 and the action sound effects.

The extension begins at 5 seconds, after Caelan's alarm. Lucan covers the rescue; Caelan cracks Rhea's prison with a flaming sword; Mira loads and fires her launcher to destroy a second shard. Rhea opens green-lit eyes, breaks free, and manifests the red rune. The camera finishes above and behind the Ice Reaper, keeping Rhea central. The planned full cinematic remains 45 seconds; this review stops at 20 seconds.

- [Action keyframes](keyframes.png)
- [Rescue poster](rescue_poster.png)
- [Rune panorama poster](rune_poster.png)
- [Capture verification and per-frame telemetry](verification.json)

The new assets include 126 authored character/action/view drawings, alternate frozen-landscape plates, a launcher sight overlay, and Lucan's portrait. Original generated source images, provenance and mechanical exporters are retained. The first five seconds use the new sword-equipped Caelan variant; this does not unlock equipment or skills in the saved game.

Replay from Title → Gallery → Scene Studies → Ice Reaper: Frozen Clearing (20s). P pauses, R restarts, Esc returns to Gallery. Reduced Motion uses stable camera compositions. The preview cannot advance or overwrite the saved journey.

Validation: 106 distinct focused tests passed across Ice Reaper stage/playback/audio, Gallery catalogue/session, and the existing opening cinematic. The final production capture contains exactly 1,200 frames and 20 seconds of audio; save and settings files remain unchanged. SDL dummy has no audio loopback, so preview audio is reconstructed from the runtime score and the same timed sound-effect files and gains. It is not hardware loopback audio.

These changes and new artwork are awaiting user review and are not merged into main.
