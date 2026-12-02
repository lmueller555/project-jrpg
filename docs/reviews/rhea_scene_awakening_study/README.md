# Rhea awakening — isolated scene-sprite study

[Watch only the updated awakening section](https://raw.githubusercontent.com/lmueller555/project-jrpg/1e244f18c19db7fc0ce13c97caf1102d50df9012/docs/reviews/rhea_scene_awakening_study/preview.mp4): 5.2 seconds, 60 FPS.

The camera moves closer to the existing full-body scene sprite inside the original prison. Her closed eyes strain and open angrily with a green gleam. When the prison shatters, the camera rapidly retreats behind the Ice Reaper while Rhea turns to face her. The camera then holds while the authored rune constructs across the ground; there is no shoulder sweep.

[Filmstrip](filmstrip.png) · [Angry eyes](angry.png) · [Prison shatter](shatter.png) · [Final composition](final.png) · [Capture record](verification.json)

This is an isolated visual proposal. The full cinematic, Gallery, production sprites and saves are unchanged. It has not been integrated or merged. Audio uses a continuous Wintermute 2 excerpt and the existing timed effects.

The existing draft PR #108 has not been patched with this study. [Sprite, camera, and determinism checks](root_checks.json) accompany the capture. Actual render tracing verifies exactly one Rhea drawing in each of the 312 frames, one original back/front prison pair before its shatter fade, and no prison layers afterward.
