# Materials

One YAML file per material and stock thickness. Each file holds the measured
stock thickness, the names of the RDWorks presets to load (their speed and power
live in [`rdworks/presets.yaml`](../rdworks/presets.yaml)), every kerf and fit
test run, and the values to use in boxes.py.

Values are in mm, mm/s and %, the units RDWorks and boxes.py use.

| Material | Thickness | Kerf | boxes.py burn | Cut settings | Status |
|---|---|---|---|---|---|
| [Cardboard, single-wall](cardboard-single-wall.yaml) | 0.165 in (4.19 mm) | 0.010 in (0.26 mm); comb 0.23 mm, low confidence | fit test pending (start 0.13 mm) | 30 mm/s, 70%, 1 pass | fit sheet ready |

Start a new material from [`_template.yaml`](_template.yaml). How to run the tests:
[`docs/kerf-and-fit-tests.md`](../docs/kerf-and-fit-tests.md).
