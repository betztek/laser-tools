# Status

Updated: 2026-12-22

## Now

Kerf and fit test generators, first cardboard sheets, and the material record
layout are in. No material has been tested yet.
Card tray (`docs/card-tray.md`, boxes.py DividerTray + label tags) is drawn
at the 0.19 in placeholder, with a 3D viewer; not cut yet.

## Next

- [ ] Cardboard: record the recut comb gap as a cross-check of the 0.26 mm kerf.
- [ ] Cardboard: owner cuts `cut-files/cardboard/fit-test-t4.20.dxf`; record the
      chosen burn in `materials/cardboard-single-wall.yaml`.
- [ ] RDWorks presets: apply changes as the owner sends them. Consolidate
      later, keeping `Param.original.lib` as the record (Acrylic Cut = Wood Cut, Eurobirch Cut = 1/8 Eurobirch Cut).
- [ ] Next materials after cardboard: owner to name them.
- [ ] Card tray: once thickness and kerf are measured, set them in `boxgen/regen.py`,
      run `python -m boxgen.regen`, then the owner cuts it.
- [ ] Card tray: owner to check tag width (0.79 in) after the first cut, and compare
      tagged (clipped tab) and stock dividers (about half of each are cut).

## Blocked

Nothing.

## Owner

- [ ] Send the recut comb gap.
- [ ] Cut the cardboard fit sheet (`docs/kerf-and-fit-tests.md` §2) and report each
      burn's fit: falls out, slides, snug, press, won't go.
- [ ] RDWorks presets (`rdworks/README.md`): load the new `Param.lib`; say whether Fabric
      and Felt should have output off.
- [ ] Repo settings → General: turn on "Automatically delete head branches", turn off
      squash and rebase merging.

## Done (recent)

- 2026-12-22 RDWorks library in as `rdworks/presets.yaml`, with build, import and diff; independent output off.
- 2026-12-21 Card tray: 39 mm slots, tagged clipped-tab dividers alternating with stock ones, lid skirt covers finger notches.
- 2026-12-21 Card tray from DividerTray (tagged dividers), packed DXFs, 3D assembly viewer.
- 2026-12-22 Cardboard: 0.165 in thick, cuts at 30 mm/s 70%, kerf 0.26 mm from the square.
- 2026-12-21 Kerf/fit generators, cardboard first-pass files, material records.
- 2026-12-21 Repo colour convention: black cut, red engrave, blue score; labels engravable.
