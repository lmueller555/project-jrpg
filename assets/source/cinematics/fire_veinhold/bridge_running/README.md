# Fire Veinhold side-shot environment sources

The live Shot 6 scenery remains in `environment/`. Its complete far and bridge
layers reproduce with:

```sh
python tools/export_prologue_bridge_background.py --check
```

The three painted side-run source banks, their phase guides and
`tools/export_prologue_runners.py` were retired. The current scene selects
`lucan_pixel`, `iselin_pixel` and `crown_soldier_pixel`; their sources live in
`../pixel_cast/`, `../iselin_pixel_side_run/` and
`../crown_soldier_pixel_side_run/` respectively. Each retains its authored
800 ms cycle and 12 complete drawings. Camera presentation remains separate.

The [retirement receipt](../../../../../docs/reviews/veinhold_asset_retirement/README.md)
records original paths, hashes and recovery revision. Earlier painted-side
approvals describe their historical revision and remain in the review archive.
