# Status

Updated: 2026-12-21

## Now

Kerf and fit test generators, first cardboard sheets, and the material record
layout are in. No material has been tested yet.
Card tray (`docs/card-tray.md`, boxes.py DividerTray + label tags) is drawn
at the 0.19 in placeholder, with a 3D viewer; not cut yet.

## Next

- [ ] Cardboard: owner cuts `cut-files/kerf-test.dxf`, sends readings; record in
      `materials/cardboard-single-wall.yaml`.
- [ ] Regenerate the cardboard fit sheet at the measured thickness, burns centred
      on kerf / 2; owner cuts it; record the chosen burn.
- [ ] Commit the RDWorks parameter library once received and checked (`rdworks/`).
- [ ] Next materials after cardboard: owner to name them.
- [ ] Card tray: once thickness and kerf are measured, set them in `boxgen/regen.py`,
      run `python -m boxgen.regen`, then the owner cuts it.
- [ ] Card tray: owner to check tag width (0.79 in) after the first cut, and compare
      tagged (clipped tab) and stock dividers (about half of each are cut).

## Blocked

- RDWorks library file: waiting on the owner to find and send it (`rdworks/README.md`).

## Owner

- [ ] Measure cardboard thickness with calipers at 3 to 4 spots and send it.
- [ ] Cut the kerf sheet (`docs/kerf-and-fit-tests.md` §1). Send square part, hole
      and comb gap readings, plus the RDWorks speed / min power / max power / passes used.
- [ ] Find the RDWorks library file (steps in `rdworks/README.md`) and send it.
- [ ] Repo settings → General: turn on "Automatically delete head branches", turn off
      squash and rebase merging.

## Done (recent)

- 2026-12-21 Card tray: 39 mm slots, tagged clipped-tab dividers alternating with stock ones, lid skirt covers finger notches.
- 2026-12-21 Card tray from DividerTray (tagged dividers), packed DXFs, 3D assembly viewer.
- 2026-12-21 Kerf/fit generators, cardboard first-pass files, material records.
- 2026-12-21 Repo colour convention: black cut, red engrave, blue score; labels engravable.
