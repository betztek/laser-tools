# Card file box

A box for upright trading cards, cut from cardboard on the 14 x 20 in table.
It has three rows of cards running front to back, loose dividers with label
tags, one follower per row, and a lift-off lid that covers the whole tray.

Open [`cut-files/card-file-box/viewer.html`](../cut-files/card-file-box/viewer.html)
to see it assembled. The file opens straight from disk.

## Spec (owner, 2026-12-21)

- Pokemon cards, 2.5 x 3.5 in (64 x 89 mm), stored upright.
- Board 0.19 in (4.8 mm). This is a placeholder until the stock is measured.
- About 10 x 10 in footprint. Divider tray with a lid.
- Dividers have a tag above the cards for an engraved label.

## Design

| Item | Default | Why |
|---|---|---|
| Rows | 3 x 2.75 in (70 mm) wide | 0.25 in over card width leaves room for sleeves |
| Row length | 9.18 in (233 mm) | Fills the 10 in footprint once the tray and lid walls are counted |
| Tray walls | 2.5 in (64 mm) | The top inch of each card shows, so you can flip through them |
| Divider | Card height, plus a 0.5 x 1.1 in (13 x 28 mm) tag | Tags step left, center, right so the one in front doesn't hide them |
| Lid | Full-depth cap, 0.75 mm (0.03 in) play per side | Clears the tag tops by 0.15 in (3.8 mm) |
| Closed box | 9.45 x 10.00 x 4.53 in (240 x 254 x 115 mm) | |

Capacity is roughly 700 bare cards or 380 sleeved cards per row. That is an
estimate (assumed): about 0.3 mm per bare card and 0.6 mm per sleeved card.

**No tilt.** A 5° lean only helps when a row is nearly full. It takes space
and needs angled slots, which are weak in cardboard. The L-shaped follower,
an upright on a foot that the cards stand on, keeps a part-full row standing
instead.

The dividers are loose, not slotted, so they can go anywhere in a row. The
files have 3 per row. Cut the dividers sheet again when you need more.
Engrave labels in RDWorks on a separate layer before cutting.

## Make it

```
python -m boxgen.make_card_file_box --thickness 0.19in --kerf 0.2mm
python -m boxgen.regen        # rewrite the committed files after a code change
python -m boxgen.check cut-files/card-file-box/card-file-box.model.json
```

`--help` lists every size. Lengths take `in` or `mm`. Kerf is a parameter:
boxes.py's burn is kerf / 2. Use the measured kerf from
`materials/cardboard-single-wall.yaml` once the kerf test is done.

The cut files are R12 DXF in mm. They have two layers by colour: blue
`CUT_INNER` for the finger holes and black/white `CUT_OUTER` for the outlines.
In RDWorks, run the inner layer first. Parts are packed onto 20 x 14 in
sheets with a 5 mm (0.2 in) margin. Whether RDWorks imports R12 polylines
cleanly is assumed, not yet confirmed.

## Assembly

1. Glue the two row walls into the tray bottom's finger holes.
2. Add the front and back walls. Their holes take the row walls' end fingers.
3. Add the two side walls.
4. Build the lid the same way, upside down: top, then front and back, then sides.
5. Each follower: glue the upright onto the foot's fingers.

## How the 3D view is made

`boxgen` runs the generator through boxes.py once. It records each wall's
outline in the wall's own frame, and the same pass writes the DXF. A short
per-design file (`boxgen/assemblies/`) says where each wall sits in 3D.
`boxgen.check` extrudes every part to the board thickness and tests every pair
for overlap, with the lid on and lifted. The tests also check the outside
size against the spec above. The ghost card stacks in the viewer are part of
that overlap test, so they prove the cards fit.

The finger joints are modeled at nominal size, which is the size the cut part
comes out once kerf is removed.
