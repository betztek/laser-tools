# laser-tools

Tools, configs and test patterns for laser work: a Boss LS1420 CO2 laser
(14 x 20 in bed) driven from RDWorks V8.

- `cut-files/`: ready-to-cut DXFs. [Kerf and fit tests](docs/kerf-and-fit-tests.md).
- `materials/`: measured kerf and fit per material, and which preset to load.
- `lasertools/`: the generators. `python -m lasertools --help`.
- `boxgen/`: box designs built on [boxes.py](https://github.com/florianfesti/boxes), with packed DXFs and a 3D assembly viewer (`viewer/`). First design: [card tray](docs/card-tray.md) (DividerTray).
- `rdworks/`: [RDWorks layer presets](rdworks/README.md), editable as YAML and built into a `Param.lib`.

Passing tests prove the files have the intended geometry, nothing more. The
cut on the machine is the real test.

```
pip install -r requirements.txt
python -m lasertools kerf-test
python -m lasertools fit-test --thickness 0.157in --out cut-files/cardboard/fit-test.dxf
python -m lasertools kerf-calc --part 25.20 --hole 25.62
```
