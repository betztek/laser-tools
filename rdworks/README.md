# RDWorks presets

The saved layer settings from the RDWorks V8 **Parameter Library** (layer
parameters dialog → Parameter Library).

| File | What it is |
|---|---|
| `presets.yaml` | The source. Edit this one. |
| `Param.lib` | Built from it, for RDWorks. Don't edit by hand. |
| `Param.original.lib` | The owner's library as received 2026-12-22, untouched. |

## Change something

1. Edit `presets.yaml`.
2. `python -m lasertools presets-build` writes `Param.lib`. It refuses unknown
   fields, bad power ranges and duplicate names.
3. `python -m lasertools presets-diff rdworks/Param.original.lib` lists every changed key.

If presets were changed in RDWorks instead, get its `Param.lib`, then
`presets-diff <old> <new>` to review and `presets-import <new>` to take it over.
Import rewrites the whole preset list, so comments inside the list are lost.

## Load it into RDWorks

Close RDWorks, rename its current `Param.lib` as a backup, copy the new one in
its place, start RDWorks. Not yet tried on this machine. The folder is assumed
to be the RDWorks install folder: right-click the shortcut → Open file location.

## File format

Worked out from the owner's file; RDWorks does not document it.

- Plain ASCII text, CRLF line ends. One `[preset name]` section per preset, a
  `Key=Value` line per setting, a blank line after each section.
- Numbers have six decimals, flags are `Yes`/`No`, a few choices are bare integers.
- Units: mm, mm/s, %.
- `COM_Type` and `COM_WorkType` decide which keys follow: `Cut_*` for a cut,
  `Eng_*` and `EngCut_*` for a scan. Image scans have three extra keys and
  a different key order.

| `presets.yaml` | RDWorks key | Meaning |
|---|---|---|
| `kind` | `COM_Type`, `COM_WorkType` | `cut`, `scan` (vector shapes) or `scan_bmp` (images) |
| `note` | `Note` | Description |
| `output` | `COM_Output` | Layer output on/off (assumed) |
| `speed_mm_s` | `COM_Speed` | Speed |
| `power_pct` | `COM_Pmin1`, `COM_Pmax1` | Min and max power, laser 1 |
| `air` | `COM_Blow` | Blowing (air assist) |
| `interval_mm` | `Eng_Space` | Scan line spacing |
| `independent_output` | `Eng_OptMode` | Scans each object separately (key assumed, see below) |
| `output_direct` | `Eng_OptDirect` | Output direct (assumed) |
| `negative_engrave` | `Eng_Invert` | Negative engrave (assumed) |
| `optimized_scan` | `Eng_EnOptim` | Optimized scan (assumed) |
| `through_mode` | `Cut_ThroughMode` | Through mode; 1 on Pine Vector, Fabric and Felt (assumed on) |

Any other key can be set per preset under `raw:`, by its RDWorks name.
`Eng_Type` is probably the scan mode; what 1 and 3 stand for is not known.

**Independent output.** It is an option on scan layers that treats each object
separately ([Dallas Makerspace](https://talk.dallasmakerspace.org/t/a-tip-on-making-the-thunder-laser-faster-for-rastering/30905)).
No source names its key. `Eng_OptMode` is picked by elimination: it is on every scan
preset, and no other unexplained scan flag varies. It was `Yes` on
Wood Engrave Vector and Anodized Al only. To confirm: with the original library,
those two show the box ticked in RDWorks and the other scan presets don't.
Off on all presets (owner, 2026-12-22).
