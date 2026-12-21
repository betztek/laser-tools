# Card tray

Upright trading cards in three rows, cut from cardboard on the 14 x 20 in
table. It is boxes.py's stock **DividerTray** generator with an
**overthetop** lid. We add sizing from the card dimensions and the
footprint, plus one owner-approved change: a raised label tag on each
divider (`boxgen/tagged_dividertray.py`, owner, 2026-12-21).

Open [`cut-files/card-tray/viewer.html`](../cut-files/card-tray/viewer.html)
to see it assembled. The file opens straight from disk.

## Spec (owner, 2026-12-21)

- Pokemon cards, 2.5 x 3.5 in (64 x 89 mm), stored upright.
- Board 0.19 in (4.8 mm). This is a placeholder until the stock is measured.
- About 10 x 10 in footprint, with a lid.
- Dividers held in slots, with full-depth (full-thickness) tabs for strength.
  Three dividers per row; every slot is still cut so they can be moved.
  Dividers in neighbouring rows not lining up is fine (owner, 2026-12-21).
- Use stock boxes.py generators. No custom geometry without asking.
- Label tag on the dividers: approved as the one custom change.

## What the generator gives

| Item | Default | Setting |
|---|---|---|
| Rows | 3 x 2.75 in (70 mm) | `--rows`, `--row-clearance` (DividerTray `sx`) |
| Slots | 8 per row, about 1.05 in (27 mm) apart | `--slot-pitch` sets the target; DividerTray `sy` |
| Slot depth | 20 mm (0.79 in) | `--slot-depth` (`Slot_depth`) |
| Walls | Card height + 0.1 in = 3.6 in (91 mm) | `--height-clearance` (`h`) |
| Dividers | 3 per row, full-thickness tabs, in slots 2, 4, 6 (middle row 3, 5, 7) | `--dividers`, `--divider-style` |
| Tags | 0.5 in (13 mm) tall, about 0.6 in (15 mm) wide, alternating left and right slot by slot | `--tag-height`; `0` gives stock dividers |
| Lid | Over the top, full depth: the skirt stands on the table and the top clears the tags by 0.15 in (4 mm) | `--lid-clearance` (sets `Lid_height`) |
| Closed box | 9.41 x 10.00 x 4.63 in (239 x 254 x 118 mm) | |

**Tag size.** Each tag fills the flat third of the divider top beside the
finger notch. That leaves about 0.6 in of width for an engraved label. A
smaller notch (`Notch_lower_radius`, `Notch_upper_radius`) gives wider tags.

The walls and dividers have finger notches on top. These are DividerTray's
`notches_in_wall` and `Notch_*` settings.

**Divider styles.** DividerTray draws four styles. The cut files keep one,
`--dividers` times per row:

- `full` (default): full-thickness tabs, the strongest. Two of them can't
  share a slot in a middle wall, so the middle row's dividers sit one slot
  further back than the outer rows' (shown in the 3D view).
- `staggered`: every tab is full thickness. Two neighbours share a slot in a
  middle wall, one tab in the top half and the other in the bottom half.
  Where two share a slot, lift the right-hand one out first.
- `half`: half-thickness tabs side by side. Any divider lifts out on its own,
  but the tabs are weak in cardboard.
- `onepiece`: one divider across all three rows.

Capacity is roughly 75 bare or 40 sleeved cards per 1 in section. That is an
estimate (assumed): about 0.3 mm per bare card and 0.6 mm per sleeved card.

## Make it

```
python -m boxgen.make_divider_tray --thickness 0.19in --kerf 0.2mm
python -m boxgen.regen        # rewrite the committed files after a code change
python -m boxgen.check cut-files/card-tray/card-tray.model.json
```

The cut files are R12 DXF in mm. They have two layers by colour: blue
`CUT_INNER` for the finger holes and black/white `CUT_OUTER` for the outlines.
In RDWorks, run the inner layer first. Parts are packed onto 20 x 14 in
sheets with a 5 mm (0.2 in) margin. Whether RDWorks imports R12 polylines
cleanly is assumed, not yet confirmed. Kerf is a parameter: boxes.py's burn
is kerf / 2.

## How the 3D view is made

`boxgen.capture` runs the generator once. It records each part that boxes.py
places, in the part's own frame, and the same pass writes the DXF.
`boxgen/assemblies/dividertray.py` says where each part sits.
`boxgen.check` extrudes every part to the board thickness and tests every pair
for overlap, with the lid on and lifted. The ghost card stacks in the viewer
count too. One test moves a divider half a slot along its row and expects a
collision with the walls, which proves its tabs reach into the slots.
