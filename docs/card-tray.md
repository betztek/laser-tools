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
- Board 0.165 in (4.19 mm), measured cardboard. Kerf 0.26 mm (burn 0.13 mm), the best joint on the cardboard fit sheet (owner, 2026-12-22).
- About 10 x 10 in footprint, with a lid.
- Dividers held in slots, with full-depth (full-thickness) tabs for strength.
  Three dividers per row; every slot is still cut so they can be moved.
  Dividers in neighbouring rows not lining up is fine (owner, 2026-12-21).
- Use stock boxes.py generators. No custom geometry without asking.
- Label tag on the dividers: approved as the one custom change. Tags are
  formed by cutting down the rest of the divider top, with walls tall enough
  that the lid sits on the walls. Deep finger notches that reach past the
  card tops (owner, 2026-12-21).

## What the generator gives

| Item | Default | Setting |
|---|---|---|
| Rows | 3 x 2.75 in (70 mm) | `--rows`, `--row-clearance` (DividerTray `sx`) |
| Slots | 8 per row, about 1.05 in (27 mm) apart | `--slot-pitch` sets the target; DividerTray `sy` |
| Slot depth | 39 mm (1.54 in): stock 20 mm plus 0.75 in, so clipped tabs still sit deep (owner, 2026-12-21) | `--slot-depth` (`Slot_depth`) |
| Walls | Card height + 0.1 in + tag = 4.23 in (107 mm) | `--height-clearance`, `--tag-height` (`h`) |
| Dividers | 3 per row, full-thickness tabs, in slots 2, 4, 6 (middle row 3, 5, 7) | `--dividers`, `--divider-style` |
| Tags | One third of the divider top kept at wall height, 0.79 in (20 mm) wide; the rest of the top is cut 0.625 in (16 mm) lower, level with the card tops. Left and right alternate slot by slot | `--tag-height`; `0` gives stock dividers |
| Finger notches | Walls and dividers, 25 mm (0.98 in) below the wall top: 0.25 in past the card tops. 4 mm bottom radius (stock: 15 mm, 8 mm) | `--notch-depth`, `--notch-radius` |
| Lid | Stock over-the-top lid, resting on the walls; the tags stop level with the wall top. Skirt 1.23 in (31.4 mm), 0.25 in past the finger notch bottoms so it hides them (owner, 2026-12-21) | `--lid-cover` sets `Lid_height` (stock 4 x thickness) |
| Tagged vs stock | Half the dividers are tagged (side tab on the cut-down side clipped), the rest are stock DividerTray dividers with no tag, so both can be tried (owner, 2026-12-21). Rows 1 and 3: first and third tagged; row 2: the middle one | `--mix half` (or `all`) |
| Closed box | 9.26 x 10.00 x 4.56 in (235 x 254 x 116 mm) | |
| Slot slack | 0.15 mm (0.006 in): slot tests at burn 0.13 mm felt good at 0.06-0.12 mm, 0.13 mm burn on a slot felt tight; a little looser because the slots are deep and dividers get moved | `--slot-slack` (`Slot_extra_slack`, stock 0.2 mm) |

**Tag size.** Each tag is the flat third of the divider top beside the
finger notch. A smaller notch radius gives a wider tag: the width is
(row width - 2 x (notch radius + 1 mm)) / 3. The tag is cut out of a
wall-height divider rather than added on top, so the lid rests on the walls,
not the tags (owner, 2026-12-21).

**Clipped tabs.** On a full-tab divider the side tab beside the cut-down
third stands alone above the cut, a thin post one board thick by 0.625 in held only at
its foot. The clipped version starts that tab at the cut-down level, so it
sits 23 mm (0.91 in) deep in its 39 mm slot; the tag side's tab sits the full
39 mm. This is part of the owner-approved tag change in
`boxgen/tagged_dividertray.py`. The unclipped tagged divider (tag cut, tab left as a
post) is no longer cut.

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
python -m boxgen.make_divider_tray --thickness 4.19mm --kerf 0.26mm
python -m boxgen.regen        # rewrite the committed files after a code change
python -m boxgen.check cut-files/card-tray/card-tray.model.json
```

The cut files are R12 DXF in mm. All cuts are black (ACI 7): `CUT_INNER`
for the finger holes, then `CUT_OUTER` for the outlines, in that order in the
file. Engraving is red (repo convention, owner, 2026-12-21). In RDWorks, use
inner-first cut ordering. Parts are packed onto 20 x 14 in
sheets with a 5 mm (0.2 in) margin.

**Pieces and flute direction.** The parts are laid out onto the owner's
pieces cut from a 32 x 36 in sheet (owner, 2026-12-22), 5 mm (0.2 in) from
the piece edges and 3 mm apart:

| File | Piece, flutes on the bed | Parts |
|---|---|---|
| `card-tray-graphics.dxf` | 19.5 x 14 in, front to back | lid top, Front (both get graphics), lid left and right, Back, one sidepiece |
| `card-tray-plain.dxf` | 19.5 x 14 in, front to back | Bottom, lid front and back, three sidepieces |
| `card-tray-dividers-stock.dxf` | 17 x 12.5 in, left to right | 10 stock dividers (no tag) |
| `card-tray-dividers-tagged.dxf` | 19 x 12.5 in, left to right | 12 tagged dividers, 6 tag left and 6 tag right |

Both divider pieces come off a 12.5 x 36 in strip. The box needs 4 stock and
5 tagged dividers; the rest are spares (owner, 2026-12-22). Every other
divider is turned 180 degrees so its side tabs tuck beside the neighbour's
narrower body, which gets six to a row on 19 in. Nesting the tags row to row
would need 12.3 in (313 mm) for three rows, about 0.2 in more than the piece
has inside its margins, so each piece has two rows.

Walls and lid sides have flutes vertical (against crushing, and stiff strips
between the divider slots), dividers have them tab to tab (they span the row
and take the cards' push), and the bottom and lid top go either way. Each file
has a purple (ACI 6, `NOTE` layer) "FLUTES" arrow in a free gap low on the
piece, never beyond the parts' left, right or top edges, so it doesn't move an
upper-corner origin. Set the purple layer's output off in RDWorks
(owner, 2026-12-22). `--layout auto` packs onto full 20 x 14 in sheets instead. Whether RDWorks imports R12 polylines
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
