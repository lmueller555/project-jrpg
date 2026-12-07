# Main island — approved crater and summit reference

**Status: approved by the user.** This supplements the
[base reference package](../README.md); its measured geometry remains authoritative.
The [approval manifest](approval.json) pins the exact artwork, construction inputs
and portable reproduction source. Reference approval is separate from acceptance
of a finished 3D conversion under the standard linked by the parent package.

## Retained sheets

- [Painted crater and summit R2](painted_crater_summit_R2.png): summit plan,
  SW–NE section, SW-looking-NE oblique and wall/floor/residual-vent details.
- [Measured construction companion](crater_summit_construction_guide.png): exact
  plan/section controls and a rough oblique construction view.
- [Construction inputs](construction_controls.json): metric coordinates, rim/floor
  values, section direction and original vent-guide points.

The opening remains 480 m east–west × 360 m north–south, centered at world
X +350 / Y +280 m. The NE rim is +620 m, SW rim +560 m and flat floor +500 m,
relative to sea datum. The aligned A–A chord is 424.264 m, with depths of 120 m
and 60 m. The central flat-floor ellipse is 264 × 198 m, derived from the existing
analytic surface at normalized radius 0.55; it is not a new crater enlargement.

The painted sheet owns the appearance of fractured charcoal basalt, discontinuous
natural shelves, dry ash, angular talus and two shallow steam fissures in the NW
portion of the floor. Residual steam is faint and non-emissive. No lava, magma
chamber, deep shaft, cave or geyser is established. Small surface details must not
change the approved rim silhouette, floor elevation or major construction geometry.

Painted projection, strokes and dimension leaders are not pixel-level certified
measurements. Use the companion and parent geometry to construct exact forms;
use the painting for geological treatment and signature detail. The original
review-time “proposed” and “awaiting approval” labels remain in the pinned images.
The manifest records the subsequent user approval without altering those images.
This package does not implement steam animation or change the existing cinematic.

## Reproduce the construction companion

The [builder](build_crater_guide.py) imports the parent analytic terrain without
running its sheet exporter. With the parent package's recorded NumPy, SciPy and
Matplotlib dependencies installed, run from this directory:

```sh
MPLCONFIGDIR=/tmp/jrpg-crater-mpl XDG_CACHE_HOME=/tmp/jrpg-crater-cache python build_crater_guide.py --output-dir /tmp/jrpg-crater-rebuild
```

Output includes the review-time guide PNG and review-time construction metadata;
the exporter does not reproduce or edit the painted artwork. Its historical
status text describes the preparation stage, not current approval. Compare numeric
inputs and rendered content when dependencies change. Keep pinned files intact
until a deliberate reference revision. Temporary outputs and older drafts are
excluded from the package.
