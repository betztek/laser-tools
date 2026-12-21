# Status

Updated: 2026-12-21

## Now

Kerf and fit test generators, first cardboard sheets, and the material record
layout are in. No material has been tested yet.

## Next

- [ ] Cardboard: owner cuts `cut-files/kerf-test.dxf`, sends readings; record in
      `materials/cardboard-single-wall.yaml`.
- [ ] Regenerate the cardboard fit sheet at the measured thickness, burns centred
      on kerf / 2; owner cuts it; record the chosen burn.
- [ ] Commit the RDWorks parameter library once received and checked (`rdworks/`).
- [ ] Next materials after cardboard: owner to name them.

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

- 2026-12-21 Kerf/fit generators, cardboard first-pass files, material records.
