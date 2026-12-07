# Main island — approved shoreline and foreland reference

**Status: approved by the user.** This supplements the
[base reference package](../README.md) and its authoritative measured geometry.
[approval.json](approval.json) records the approval scope and exact file hashes.
The parent package links the conversion standard; reference approval is separate
from acceptance of a finished 3D conversion.

## Retained references

- [Painted shoreline and foreland R1](painted_shoreline_foreland_R1.png): basalt
  coast, southwest foreland reservations, southeast outcrop and landing interface.
- [Measured construction companion](shoreline_foreland_construction_guide.png):
  exact terrain sections, island plan and local landing plan.
- [Construction inputs](construction_controls.json): source hashes, coordinates,
  elevations, footprint dimensions and surface-detail requirements.

The island keeps its 3,600 × 2,800 m bounds and measured coastline. Sea datum is
0 m; the flat foreland and both supported landing reservations are +35 m. Each
landing reserves 50 m across × 60 m inland with an 18 m clear future deck corridor
and the existing 12 m inland shore buffer. The fortress remains a 750 × 650 m
reservation containing the entire 220 m diameter reservoir. No bridge length,
finished structure, excavation or new mainland geography is established.

The southeast crest at X +1330, Y −920 is +113 m: 78 m above the +35 m terrace.
It is a broad existing inland knoll, not a detached sea stack. Fractured basalt,
small rockfall, narrow salt-wet bands, thin surf, rust-red ash and sparse low scrub
provide appearance detail without moving the coastline or obstructing reserved
ground. Fine terrain dressing must preserve the major silhouettes and heights.

The painted panels establish geological treatment under inspection lighting;
the [approved nighttime pair](../nighttime/README.md) owns the moonlit appearance.
Painted projection and dimension leaders are not pixel-level certified geometry.
Use the companion and parent controls for exact construction. Original review-time
approval/proposal labels remain in the pinned images; the manifest records the
subsequent approval. Neither water animation nor the live cinematic changes here.

## Reproduce the construction companion

The [builder](build_shoreline_guide.py) imports the parent analytic terrain without
running its sheet exporter. With the dependencies recorded by the parent package,
run from this directory:

```sh
MPLCONFIGDIR=/tmp/jrpg-shoreline-mpl XDG_CACHE_HOME=/tmp/jrpg-shoreline-cache python build_shoreline_guide.py --output-dir /tmp/jrpg-shoreline-rebuild
```

It writes the review-time guide and construction metadata, retaining historical
preparation labels rather than declaring approval. It does not reproduce or edit
the painted artwork. Keep pinned files intact; compare numeric values and rendered
content if dependencies change. Drafts, duplicate exports and temporary outputs
are excluded from this package.
