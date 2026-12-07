# Reference-to-3D production and acceptance standard

This is Project JRPG's single authoritative workflow for converting approved
reference art into 3D assets, assembling those assets into environments, and
verifying their rendered presentation in the game. It applies to Blender-authored
cinematic scenery and to reference-based 3D assets proposed for other uses.

**Acceptance requires three independent reviewers, each scoring the same frozen
candidate at least 96/100, meeting every category minimum, and finding no
blockers. All applicable technical checks must also pass before merge.**

Likeness measures fidelity to the approved design. A visually attractive redesign
does not earn approval for an inaccurate conversion. The score is a documented
art-review judgment, not a literal percentage of matching pixels or an objective
similarity probability.

## Authority and scope

This document owns the conversion workflow, evidence contract, rubric, review
independence and acceptance decision. Asset-specific reference packages supply
dimensions, signature features, required views and state requirements; they must
link here rather than copy or weaken the rubric. Historical review records retain
their original context and do not establish competing requirements for new work.

The [sprite and animation standard](SPRITE_ANIMATION_STANDARD.md) continues to
govern character artwork and animation. Character/prop staging also follows the
[interaction standard](OBJECT_INTERACTION_STANDARD.md) and
[personal-prop policy](PERSONAL_PROPS.md). Story and geographic canon retain
their existing owners. This workflow does not authorize a narrative revision.

Build environments incrementally: establish terrain and spatial interfaces,
then add structures, materials, lighting and effects in focused submissions.
Characters, final cinematography and action can follow accepted scenery. Use
inspection cameras and lights during asset production without treating those
studies as finished cinematic choreography.

This standard defines required production and acceptance behavior. Adding it
does not implement Blender automation, a review viewer or movie playback.
Existing approved assets need no automatic conversion or retroactive re-review.

## 1. Lock the reference package before modeling

Give each asset a stable ID, named scope and versioned reference package. Record:

- The approved reference sheets, repository revision and SHA-256 hashes. Pin
  primary views and supporting details, including crop coordinates when needed.
- Required front, rear, side, top and perspective views appropriate to the asset;
  specify which views are mandatory and identify camera matching parameters.
- Dimensions, footprint, elevations, orientation, named landmarks, connection
  points and explicit measurement tolerances. Label conceptual dimensions that
  still need resolution; they cannot serve as final acceptance criteria.
- Signature features, each with an ID and reference location. Identify the views
  in which each feature must be visible and what constitutes faithful geometry.
- Materials, palette, texture density, outline treatment, finish and required
  details. Specify where decals, transparent planes or other surface treatments
  are permitted and where actual volumetric geometry is required.
- Neutral inspection lighting, intended presentation lighting and any required
  states, with matching reference evidence for judging each state.
- Intended display resolution, scaling/filtering, render settings and use:
  isolated cinematic scenery, assembled scenery or a playable environment.
- Current deliverables, accepted neighbors and explicit future scope. Reserve
  interfaces for future assets without penalizing an intentionally absent future
  building, character, effect or action sequence.

Views must describe one coherent asset. Reconcile conflicting perspectives,
dimensions or lighting instructions before modeling; identify which approved
source controls an ambiguous feature. Generated perspective sheets require this
consistency review just as manually drawn sheets do.

Reference approval establishes the target. Follow the user's requested approval
boundary; do not assume that new artwork is approved. An explicit redesign must
receive its own reference revision before scoring. Do not quietly change the
target to fit the candidate or relax requirements after seeing its score.

## 2. Establish shared scene and pixel-art conventions

Before separate assets are modeled, record the scene's unit scale and conversion
to physical dimensions, axes, origin, sea/ground datum, elevations and placement
transforms. Define bridge endpoints, terrain seams and other shared interfaces
in that coordinate system. Separate assets must agree on these measurements.

Record the Blender version and render engine, camera lenses/projection, color
management, exposure, lighting, texture filtering, outline method and output
settings. Keep neutral inspection and intended presentation presets reproducible.
Use an agreed palette, readable dark outlines and consistent pixel texture
treatment as specified by the approved references.

Artwork/texture pixels, 3D world units and display pixels are different units.
Record their relationship. The current Fire Veinhold [Gallery](GALLERY.md) uses
native 960×640 cinematic detail and 60 FPS; use that as the initial presentation
target unless the reference contract explicitly establishes another target.
This does not impose a 24×24 texture or an overworld sprite scale on scenery.

Judge detail at the native presentation size. Magnified crops supplement those
views. Downsampling, blur, darkness or oversized previews must not conceal poor
geometry, missing details or a departure from the approved pixel-art treatment.

## 3. Build, render and capture the exact candidate

1. Model the specified volume, dimensions, negative spaces and connection points.
   Inspect the actual scene from required and intermediate angles. Textures must
   not substitute for depth where the contract requires geometry.
2. Add the reference's material treatment and details. Verify neutral-light form
   and materials before assessing intended moonlight, reflections and emissions.
3. Assemble with accepted neighbors. Check scale, terrain seams, clearances,
   silhouettes and interfaces from the relevant scene positions.
4. Freeze the candidate. Record the asset revision, `.blend` and texture hashes,
   dependencies, settings and exact reproduction commands. Capture after this
   freeze; any subsequent relevant change creates a new candidate revision.
5. Render matched views and the inspection motion study using the declared
   production settings. Record camera transforms, render size and color pipeline.
6. Display these outputs through an isolated asset-review Gallery entry or an
   equivalent production presentation fixture, then capture the game output.
   The fixture must preserve saves/settings and identify its candidate revision.
7. When encoded movie delivery is available, capture decoded frames and playback
   from that actual player. Compare with the approved render to detect compression,
   scaling, filtering or color-conversion damage.

For pre-rendered cinematics the evidence chain is:

**Pinned 3D candidate → production Blender render → game presentation → capture.**

A Blender viewport screenshot alone cannot prove in-game presentation. The asset
study may use static images or an inspection sequence before final cinematography
exists. If a required presentation fixture or capture is unavailable, report the
submission as incomplete; do not claim an in-game pass from offline renders.

## 4. Required evidence

| Evidence | Required purpose |
| --- | --- |
| Matched reference/render/game views | Comparable framing for every required angle; identify perspective and lens |
| Silhouette overlays | Expose contour, landmark and proportion differences without hiding the originals |
| Dimension report | Verify named dimensions, footprint, elevations, transforms and interfaces against tolerances |
| Neutral-light views | Expose major forms, openings and base material treatment |
| Intended-light/state views | Verify night lighting, shadows, reflections, glow and every required state |
| Detail close-ups | Compare signature trim, hardware, geology and other named details |
| Short turntable or angle sweep | Demonstrate depth and continuity between the required static angles |
| Assembly views | Show the asset's fit with accepted neighbors and reserved interfaces |
| Native-size game captures | Demonstrate actual presentation; enlarged crops must be labeled |
| Provenance manifest | Bind references, asset, dependencies, renders and captures to the reviewed revision |

Any asset-specific non-applicability must be declared in its contract before
modeling. Static assets need their specified static states. Animated smoke,
water, alarms and other effects additionally require continuous playback covering
their transitions and loop seams. Include normal and reduced-motion evidence
where that behavior applies. A good still does not prove a good animation.

Keep raw captures available alongside annotated comparison boards. Label overlays,
cropping and magnification. Do not retouch candidate evidence, replace captured
frames with concept art, or compare differently lit/framed views without clearly
identifying their purpose. Supplemental image metrics can flag differences; they
cannot substitute for required geometry checks and independent visual review.

## 5. Scoring rubric and mandatory pass rules

Each reviewer assigns points directly within these maxima. These weights and
floors apply to every submission; do not reweight categories or average away a
defect in a required view.

| Scoring criterion | Points | Minimum to pass | What to compare |
| --- | ---: | ---: | --- |
| Silhouette | 30 | **29** | Outer contour, proportions and overall shape from all required key angles |
| Forms and negative space | 25 | **24** | Major 3D masses, depth, placement and the shapes of openings between them |
| Materials | 20 | **18** | Color, pixel textures, outlines, surface finish and readable material identities |
| Lighting and state readability | 15 | **14** | Approved lighting, shadows, reflections, glow and required states in game presentation |
| Detail | 10 | **9** | Characteristic trim, seams, hardware, wear, geological features and other specified details |

For **each reviewer**, all of the following are mandatory:

- Total score **at least 96/100**.
- Silhouette **at least 29/30**.
- Forms and negative space **at least 24/25**.
- Materials **at least 18/20**.
- Lighting and state readability **at least 14/15**.
- Detail **at least 9/10**.
- **Zero blockers**, complete required evidence and inspection of every required
  view, state and signature feature.

The asset passes likeness only when **all three independent reviewers pass the
same frozen candidate against the same pinned references and evidence**. There
is no averaging between reviewers, majority approval, rounding a score below 96
into a pass, or combining approvals from different candidate revisions.

Examples:

- All category floors total 94: fail despite meeting every category minimum.
- A total of 97 with materials at 17/20: fail the materials floor.
- A total of 99 with a missing required view or signature feature: blocked.
- Reviewer totals of 96, 98 and 95: fail; the third reviewer must also reach 96.

Every deduction needs a reference-linked explanation of the discrepancy and its
effect. Scores must follow the evidence; never allocate deductions backward to
produce a desired passing total.

## 6. Review independence, revisions and disagreements

The creator prepares the candidate and evidence but cannot count as a reviewer.
Use three distinct reviewing agents in separate review contexts. None may have
created or modified the candidate. All three assess the full rubric; specialist
attention may differ, but no agent reviews only a subset of categories.

Give each reviewer the same frozen package, reference contract and instructions
to inspect the actual scene plus its presentation evidence. Withhold peer scores
and peer reports until all three independent reports for that round are complete.
Do not ask reviewers to produce a desired result. Record reviewer identities, candidate/reference
hashes, category points, total, deductions, blockers and final decision.

Reviewers must state missing evidence or inspection limitations. An agent that
cannot inspect required media or geometry cannot claim an independent pass.
Three agents may share biases; their agreement does not waive measurements,
required views or technical checks.

If a review fails, fix the stated discrepancies and produce a new frozen
candidate/evidence package. All three reviewers must assess that revision.
Previous approvals remain historical and cannot be carried forward to changed
geometry, textures, lighting, render settings or delivery media. A changed
reference also starts a new review round. Documentation-only changes that do not
alter any reviewed input can retain the existing asset review identifiers.

For disagreements, inspect the cited feature and capture additional evidence or
resolve reference ambiguity explicitly. Do not discard a failing reviewer,
cherry-pick approvals or decide by majority vote. Resolve the defect or ambiguity
and repeat independent scoring against the resulting common package.

## 7. Blockers override every score

Approval is blocked by any of the following within the declared asset scope:

- A missing signature feature or a substantial unapproved redesign.
- Flat substitutes for required volume, recesses or openings. Surface decals,
  transparent effects and other planes are permitted only where the contract
  allows them; they must remain coherent across the required views.
- Incorrect geometry, footprint, scale, elevation or connection points outside
  the declared tolerances; gaps, intersections or misalignment at required seams.
- A missing required view, state, close-up, measurement or game capture.
- A candidate that works from one angle but breaks between angles or exposes
  missing required surfaces during the inspection sweep.
- A substantial departure from the approved palette, pixel treatment or outline
  style, including presentation settings that conceal an inaccurate conversion.
- Broken dependencies, missing textures or an asset that cannot reproduce its
  declared render using the recorded inputs and settings.
- Evidence from another candidate revision, retouched evidence, missing provenance
  or a failure to bind the scene and captured media to the submission.

## 8. Separate technical readiness and final cinematic delivery

Likeness approval never waives technical checks. Select and record the checks
that apply to the asset's declared use:

- **Cinematic scenery:** dependencies, reproducible rendering, agreed memory and
  render-cost budgets, clipping, transparency, texture stability, pixel shimmer,
  visible seams and correct assembly. Record budgets before acceptance rather
  than treating an unlimited render as a performance pass.
- **Animated effects:** continuity, timing, state transitions, loop seams and
  applicable reduced-motion behavior.
- **Playable assets:** collision, passability, snapping, depth/occlusion, interaction,
  animation and performance as applicable. Cinematic-only geometry does not need
  an invented gameplay collider.
- **Movie delivery:** decoded visual fidelity, frame rate, picture/audio sync,
  memory/performance, volume controls, subtitles, pause/resume, skip/completion,
  Gallery return, resource cleanup and reduced-motion presentation as applicable.

An accepted scenery asset can merge once its three likeness reviews and current
technical checks pass. Record future sequence-level checks as pending; do not
claim they passed or require unfinished characters/action to complete asset scope.

Later assembly and final cinematic delivery require fresh evidence for the actual
lighting, effects, camera coverage and decoded playback. Changes to reviewed
inputs invalidate the corresponding approval and require re-review. Preserve
accepted source revisions so later integration can be compared with them.
Do not replace the existing cinematic or New Game handoff solely because a
standalone scenery asset passed; sequence integration has its own scoped PR.

## 9. Acceptance record, storage and merge

Keep one asset-specific record containing:

- Asset ID, current scope, reference IDs/hashes and the author/creator identity.
- Candidate revision and hashes of the `.blend`, textures, linked assets, settings,
  scripts, renders and captured evidence; exact reproduction commands and versions.
- Required-view/state/feature checklist, dimensions and measured tolerances.
- Three independent reviewer reports for that exact revision, including every
  deduction and explicit category, total and blocker decisions.
- Technical-check commands/results, assembly outcome, limitations and separately
  scoped future work.

Use existing source/cinematic asset locations and `docs/reviews/` conventions.
Commit the required editable source, dependencies and compact final evidence.
Keep disposable frames, caches and unsuccessful render iterations outside the
tracked checkout. Do not add full intermediate frame banks merely to document
approval, and do not remove required reproducibility inputs as storage cleanup.

The PR links this standard and the asset's pinned reference, evidence, three
reports and technical results. Verify that its actual changed files match the
reviewed candidate before merging into `main`. A later candidate change requires
new evidence and three new passing reviews before merge. Merge only after the
likeness gate and applicable technical gate are both satisfied.

### Reviewer report template

```text
Asset ID and scope:
Reviewer ID (independent of creator):
Reference revision and hashes:
Candidate revision and hashes:
Evidence package revision and hashes:
Views, states, signature features and actual scene inspected:
Inspection limitations / missing evidence:

Silhouette:                         __/30 (minimum 29)
Forms and negative space:            __/25 (minimum 24)
Materials:                          __/20 (minimum 18)
Lighting and state readability:      __/15 (minimum 14)
Detail:                             __/10 (minimum 9)
Total:                              __/100 (minimum 96)

Each deduction: criterion, points, reference feature/view, candidate evidence,
discrepancy and required correction.
Blockers: explicit list, or "none" only after all required checks.
Likeness decision: PASS / FAIL / INCOMPLETE
Technical findings: recorded separately; no likeness waiver.
```

### Source of the rubric

The category weights and floors follow the user's
[Universe Survival reference-review example](https://github.com/lmueller555/universe-survival/blob/8451437e5a26277b35000047f5358a9338eebd8f/docs/design/art-reference/reviews/sidewalk-drain-r1-standalone.md).
That example uses 95 overall. **Project JRPG requires 96/100 from each of three
independent reviewers**, as specified above; its local rule controls acceptance.
