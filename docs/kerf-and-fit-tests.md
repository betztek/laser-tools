# Kerf and fit tests

Two sheets per material. The kerf sheet measures how much the beam removes.
The fit sheet picks the boxes.py `burn` value that gives the joint fit you want.
Run the kerf sheet first, then the fit sheet centred on what it found.

Passing tests in this repo only prove the files have the intended geometry.
The cut on the machine is the real test.

## Words

- **Kerf**: width of material removed along a cut line.
- **Burn**: boxes.py's kerf correction. It is half the kerf: every outline
  moves out by `burn`, so parts grow and holes shrink. Bigger burn means a
  tighter fit ([boxes.py manual, "burn"](https://florianfesti.github.io/boxes/html/usermanual.html#burn)).

## 1. Kerf sheet: `cut-files/kerf-test.dxf`

About 6.3 x 2.2 in (159 x 55 mm). Same file for every material.

![kerf test](../cut-files/kerf-test.svg)

- **Square**: a 1.000 in (25.40 mm) square cut out of a plate. The part comes
  out one kerf small, the hole one kerf big.
- **Comb**: a 3.94 x 1.18 in (100 x 30 mm) cavity split into ten 0.39 in
  (10 mm) bars. Push all bars to one side: the gap is 11 kerfs (9 inner cuts
  plus the 2 cavity walls), so it is easy to read even when one kerf is tiny.

Cut it:

1. Import the DXF into RDWorks. Check the square reads 25.40 mm. The file is
   DXF R12, which carries no units; RDWorks should read it as mm (assumed,
   not yet checked on this machine).
2. Black layer = cut. Red layer = labels, as filled outlines: set it to scan
   (engrave), or turn its output off. Purple layer = the flute-direction note
   under the parts: turn its output off. Lay the stock with its flutes the way
   the arrow points.
3. Cut inner shapes before outer ones (RDWorks "inner first" cut ordering).
4. Write down the layer settings you used: speed, min/max power, passes, air.

Measure, with calipers:

- Part: across flats, both directions, away from the corners. Average.
- Hole: across flats, both directions.
- Comb gap: push the bars hard to one end, measure the gap at the other.

Cardboard and foam squash under caliper jaws. Close the jaws until they just
touch.

Compute (any subset of readings works):

```
python -m lasertools kerf-calc --part 25.20 --hole 25.62 --gap 2.3
```

## 2. Fit sheet: `cut-files/<material>/fit-test-t<thickness>.dxf`

Generated for the measured thickness of the stock, with one row per burn value.

```
python -m lasertools fit-test --thickness 0.157in --burns 0.05,0.08,0.10,0.12,0.15 \
    --out cut-files/cardboard/fit-test-t3.99.dxf
```

Centre the burn values on half the measured kerf. The default set (0 to 0.25
mm in 0.05 mm steps) is for a first pass with no kerf data.

![fit test](../cut-files/cardboard/fit-test-t4.19.svg)

- **Finger pairs**: two plates per burn value, labelled `B0.10` and so on, with a
  0.31 in (8 mm) finger joint along the top. They are boxes.py-style corners:
  each outline grows by the burn. Push each pair together at 90°.
- **Slot plate**: one through slot per burn value, nominal width = stock
  thickness, shrunk by the burn on every side. Push the edge of any coupon
  (the stock itself) into each slot. This is the fit boxes.py uses for
  dividers and slot-and-tab joints.

Record for each burn: falls out, slides, snug, press fit, won't go.
The burn for boxes.py is the one with the fit you want: press fit for glueless
wood and cardboard, slides for glued acrylic.

## 3. Record the result

Add a run to `materials/<material>.yaml` (see `materials/README.md`): settings,
readings, computed kerf, chosen burn.
