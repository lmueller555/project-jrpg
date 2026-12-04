# Title water and expanded music

Implemented and merged at the user's request for review in the running game.
Launch `python main.py`; the existing bottom-center menu and opaque fullscreen
presentation remain in place.

- [Full title preview with the complete soundtrack](https://raw.githubusercontent.com/lmueller555/project-jrpg/a2d60562d0a9e8b6c2cc27fa41b63e42d8608370/docs/reviews/title_water_music/title_with_music.mp4)
- [Foreground water animation, enlarged 3×](water_closeup.gif)
- [Still title capture](title_screen.png)
- [Music only, Ogg Vorbis](../../../assets/ui/title/eldenmere_theme.ogg)
- [Lossless WAV music master](../../../assets/ui/title/eldenmere_theme.wav)

The video records the actual `main.Game` renderer at 640×360 and 10 fps for the
whole 93.33-second composition. It contains the newly shipped music encoded as
AAC. The water GIF isolates the shipped water layer over the original art for
inspection, at 3× nearest-neighbor scale with one shared palette. It is silent.

## Water

Eleven registered regions cover the distant brook, upstream water and fall,
mill discharge, main stream, bridge fall, upper pool, foreground cascades,
lower pool, foam and bank trickle. Twenty-four 100 ms hard-alpha frames give a
2.4-second surface loop. Cascades and discharge complete three moving cycles
inside that period; slower surface patterns complete one. Reflections change
across full water regions rather than only isolated decorative glints.

The masks combine hand-authored water outlines, a water-color selection and
explicit exclusions for rocks. Texture samples are taken only from within the
same registered region. The buildings, characters, banks, bridge and rocks stay
in the approved background; water layers cannot displace them. The rotating
mill wheel, chimney wisps and lantern animation remain separate.

## Music replacement

The earlier 89-second flute/harp composition was discarded at the user's
request. All shipped title audio and this page's video now use the replacement
93.33-second sampled piano/cello score, **A Place to Return To**.

See [the new music review](../title_piano_cello/README.md) for a clean excerpt,
metronome reference, composition notes, sample licensing and the measured
onset-alignment report. Every written entrance/release follows one fixed
72-BPM quarter-note grid in 4/4. The piano leads, the cello answers, restrained
strings join, then the arrangement recedes into a quiet closing phrase.

Reproduce using Pillow, NumPy, FFmpeg, libfluidsynth and the documented
GeneralUser GS 2.0.3 SoundFont:

```sh
python tools/build_title_water.py
python tools/build_title_music.py --soundfont /path/to/GeneralUser-GS.sf2
python tools/capture_title_water_music.py
```

The game runtime still requires only Pygame. Tests check mask registration,
water-only changes, motion in every region, protected landmarks, faster falls,
audio length/stereo/headroom/loop seam and actual Ogg playback/muting.
