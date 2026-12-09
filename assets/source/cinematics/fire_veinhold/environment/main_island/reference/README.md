# Fire Veinhold main island — approved reference package

**Status: user-approved reference art and measured construction controls.**
The user approved the base sheets, all eight elevated perspectives and the
paired nighttime paintings, crater/summit and shoreline/foreland detail, and the
materials/lighting pixel-finish sheet. This package contains their approved
artwork and construction metadata. The compact [Blender material study](../material_study/README.md) provides the first
production calibration. The [main-island terrain conversion](../terrain/README.md)
is accepted. The separate [fortress and reservoir reference package](../fortress_reservoir/reference/README.md)
is now user-approved; its Blender structures and the cinematic replacement remain later work.

Follow the repository's [reference-to-3D standard](../../../../../../../docs/REFERENCE_TO_3D_STANDARD.md).
It owns the workflow and acceptance rubric; this folder owns the asset-specific
approved references and dimensions. Reference approval is separate from the
three-reviewer acceptance of a completed 3D conversion.

## Approved sheets

- [Painted master site plan R5](painted_master_site_plan_R5.png).
- [Painted elevations and sections R4](painted_elevations_sections_R4.png).
- [Measured master site plan R3](main_island_master_site_plan_R3.svg).
- [Measured elevations and sections R2](main_island_elevations_sections_R2.svg).
- [Eight approved elevated perspectives](perspectives/README.md).
- [Approved Merovar-side and reverse-side nighttime studies](nighttime/README.md).
- [Approved crater and summit detail](crater_summit/README.md).
- [Approved shoreline and foreland detail](shoreline_foreland/README.md).
- [Approved materials, lighting and pixel finish](materials_lighting/README.md).

The measured companions and [geometry.json](geometry.json) govern exact geometry.
The paintings establish the visual treatment. The numeric validation of the
measured drawings is not a pixel-level certification of the generated artwork.
When a painted feature differs from its measured companion, retain the measured
geometry rather than changing scale to fit a painterly approximation. The newer
approved materials/lighting sheet governs the pixel finish where older paintings
use finer brushwork; their landforms, geological palette and lighting intent remain
reference targets.

[approval.json](approval.json) records the approval scope and exact hashes of the
retained images, controls and builder. Earlier painted drafts are superseded;
they are not included in this package.

## Local construction contract

Coordinates are metric: X east, Y north, elevation relative to sea level 0 m.
These are local asset dimensions, not measurements of the global map or travel
times between continents.

| Feature | Approved construction value |
| --- | --- |
| Coastline bounds | 3,600 m east–west × 2,800 m north–south |
| Volcano cone base | 2,000 m diameter; center X +350, Y +280 m |
| Crater opening | 480 m east–west × 360 m north–south |
| High / low rim | +620 m northeast / +560 m southwest |
| Crater floor | +500 m; depth 120 m below high rim and 60 m below low rim |
| Fortress reservation | 750 × 650 m on level +35 m ground |
| Reservoir reservation | 220 m diameter, wholly inside the fortress reservation |
| Each bridge landing | 50 m wide × 60 m inland depth; deck +35 m, clear deck 18 m |
| A–A section | Straight southwest–northeast through both rim extrema; diagonal opening 424.264 m |
| B–B section | Bent Merovar landing → fortress terrace → lower-flank intake route; horizontal chainage follows its plan polyline |

The entire cone base and fortress footprint fit within the coast. Both bridge
pads have full ground support at +35 m. The fortress, reservoir, extraction works,
conduits and bridges remain reserved interfaces; they are not completed structures
in the terrain reference. Full bridge lengths and mainland distances remain open.

## Form, appearance and viewing requirements

Preserve the asymmetric rim, deep dark crater, broad coastal foreland, basalt
shore, lower-flank gullies and southeast outcrop. The volcano is inactive: no
erupting lava, glowing crater or magma chamber is established. Its geometry and
residual-vent placement do not yet implement smoke animation.

Use charcoal basalt, rust-red ash, restrained hardy vegetation, cold dark water
and the readable dark outlines shown in the painted sheets. Neutral inspection
and later nighttime lighting must both preserve the forms. Surface weathering
must not change the approved major silhouettes or the usable construction areas.

The four horizontal elevations show the visible outer envelope. The crater floor
is concealed by the rim there; the section and elevated perspectives disclose it.
All plotted horizontal/vertical units match, and the four measured elevations
share a common drawing scale. Do not invent a tall mountain by exaggerating one
axis or stretch the shorter north–south views to fill the page.

The eight approved elevated perspectives record camera directions around the
same layout. Their landmarks must remain fixed. The paired approved nighttime
studies add the moonlit sky, water and terrain treatment from opposite sides;
the approved materials/lighting sheet defines the finish compatible with the Ice
Reaper cast. Follow the central standard for the initial 480×320-to-960×640
calibration and moving-camera checks. Production Blender conversion and technical
acceptance remain future work; the existing cinematic is unchanged.

## Measured verification and reproduction

[validation.json](validation.json) records the original numeric checks, including
2,574 independently evaluated contour vertices, a maximum analytic height
residual of approximately 0.525 m, footprint containment, supported landings,
section intersections and eight measured equal-axis drawing transforms. It also
records readback hashes for the original exported formats; only the editable
SVG controls are retained here. PNG/PDF/preview copies can be reproduced locally.

The source is [build_sheets.py](build_sheets.py). Its analytic terrain supplies
the contour plots, elevations and sections, sampled at 2 m for the contour grid.
It creates new engineering figures; it does not edit the painted images.
Recorded NumPy, SciPy and Matplotlib versions are in the approval manifest.

From this directory, with those authoring dependencies installed:

```sh
MPLCONFIGDIR=/tmp/jrpg-reference-mpl XDG_CACHE_HOME=/tmp/jrpg-reference-cache python build_sheets.py
```

The builder writes the measured figures, geometry and fresh validation. SVG/PDF
serialization metadata may differ across library versions; compare dimensions,
geometry and rendered content when reproducing. Preserve the pinned approved
versions before replacing them. Disposable previews, PDF/PNG duplicates and logs
are ignored so authoring does not add another historical image bank.
