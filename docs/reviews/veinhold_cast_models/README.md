# Veinhold cinematic character models — review candidates

Status: user-approved visual direction for Iselin and the Crown soldier, including Iselin’s corrected torso orientation.
These approved appearance references are retained on the review branch; live cinematic replacements are separate work.
No animation bank, scene, portrait or overworld artwork is changed.

[Comparison beside unchanged Lucan](models_beside_lucan.png)

The board places Iselin, Lucan and the Crown soldier left to right. All figures
are enlarged four times using nearest-neighbor sampling and share the foot line.
Lucan is the exact existing Ice Reaper `ready_side_01.png`; his slightly bent
ready stance is not a newly generated standing model. The reference manifest's
standing-height value is 80 pixels; this particular pose's significant-alpha
silhouette is 75 pixels high. The candidates use 74 and 78 pixels respectively
on 128×128 canvases with a 64,116 ground anchor. These are initial standing
registrations; future animation uses stable body landmarks and physical density,
not per-frame occupied-height fitting.

Iselin preserves white hair, blue eyes, blue/silver travelling clothes, mantle
on anatomical right and braid forward over anatomical left. The soldier retains
his open-face steel helmet, blue-grey cloth, right-hand sword and left-arm plain
round shield. Settled standing poses expose the silhouette and equipment before
motion authoring. Exact side/rear/elevated references and running banks remain
subsequent work after this design review.

The raw ImageGen master and exact prompt are in
`assets/source/cinematics/fire_veinhold/cast_model_review/`. The generation ID,
reference hashes, whole-figure extraction cells, scale and placement are recorded
in `provenance.json`. `build_preview.py` only extracts, uniformly nearest-samples
and registers complete authored figures, then lays out the comparison. It never
draws or rearranges anatomy. The original generated image remains intact.

Reproduce with:

```sh
python docs/reviews/veinhold_cast_models/build_preview.py
```

Checks: both candidate canvases are 128×128 transparent RGBA; both silhouettes
fit their canvases and end at the registered ground line; the original Lucan
reference SHA-256 is unchanged. Native exports and the enlarged board were
visually inspected for costume sides, complete limbs, equipment ownership,
outline readability and face/hair separation. No gameplay behavior changed,
so no gameplay test suite was run for this art-only review.

Torso correction: Iselin now turns her shoulders, chest fastenings, waist and
belt toward her anatomical right (screen left), matching her existing face,
pelvis and feet. The edited complete source and exact prompt are retained
separately. The Crown soldier continues to export from the original master;
his PNG and the Lucan reference remain byte-identical. The user approved this visual direction for both characters before authorizing Iselin’s side run. It has not been merged.
