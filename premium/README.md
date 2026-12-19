# Premium vinyl record crate

A finger-jointed version of the record crate, in 18 mm birch plywood. No screws: interlocking finger joints at all four corners, a bottom held by eight through-tenons, glue, and an oil finish. It holds about 80 12-inch LPs.

- **3D model, assembly steps and cut list:** [index.html](index.html)
- **Cut and CAD files:** [`files/`](files)
- **Generator scripts:** [`src/`](src) (Python + CadQuery; change `T` in `parts.py` for another sheet thickness)

## Size

| | mm |
|---|---|
| Outside (L × W × H) | 412 × 372 × 280 |
| Inside | 376 × 336, floor 28 mm up |
| Material | 18 mm birch ply, one piece at least 1203 × 685 |
| Weight | about 6.4 kg |

## Cut list (one crate, cut sizes incl. 0.5 mm proud fingers)

| Part | Qty | Size (mm) | Notes |
|---|---|---|---|
| A · Side | 2 | 413 × 280 | Finger joints both ends, 110 × 32 rounded hand slot, 2 mortises |
| B · Back | 1 | 373 × 280 | Finger joints both ends, 2 mortises |
| C · Front panel | 1 | 373 × 180 | Finger joints both ends, 2 mortises |
| D · Top rail | 1 | 373 × 60 | Two fingers each end, 40 mm finger gap below (HyperFabs needs parts at least 50 mm) |
| E · Bottom | 1 | 413 × 373 | 8 through-tenons, sits 10 mm above the floor |

Joinery: 20 mm fingers, 0.15 mm play per face; mortises 0.2 mm over the tenons. Every inside corner has a dogbone relief.

## Files

| File | What it is |
|---|---|
| `files/premium-crate-all-panels-layout.dxf` | All six panels on one 1203 × 685 mm sheet, reliefs for a 3 mm bit |
| `files/premium-crate-all-panels-layout-6mm-bit.dxf` | Same layout, reliefs for a 6 mm bit |
| `files/premium-crate-3x-layout-6mm-bit.dxf` | Three crates in one 1682 × 1143 mm drawing (HyperFabs limit 2000 mm), 10 mm gaps |
| `files/premium-crate-{A,B,C,D,E}-*.dxf` | One DXF per panel (3 mm bit) |
| `files/premium-crate.step` | Assembled crate, each panel a named part |
| `files/premium-crate.stl` | Assembled crate as one mesh |

DXF layers: `CUT_OUTLINE` (outside profiles), `CUT_INSIDE` (mortises and hand slots, cut first), `LABEL` (part letters, don't cut). All cuts go right through. Units mm.
