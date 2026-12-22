# Premium vinyl record crate

> [!WARNING]
> **Not built yet.** Neither design has been tested by building a real crate. The first one is out for fabrication now, and I’ll share photos of the finished crate here soon. Until then, treat the sizes and cut files as untested.

A finger-jointed version of the record crate, in 18.5 mm HDMR board. No screws: interlocking finger joints at all four corners, a bottom held by eight through-tenons, glue, and a sealed, painted finish. It holds about 80 12-inch LPs.

- **3D model, assembly steps and cut list:** [index.html](index.html)
- **Cut and CAD files:** [`files/`](files)
- **Generator scripts:** [`src/`](src) (Python + CadQuery; `T` in `parts.py` is the thickness the joints are sized for)

## Size

| | mm |
|---|---|
| Outside (L × W × H) | 413 × 373 × 280 |
| Inside | 376 × 336, floor 28 mm up |
| Material | 18.5 mm HDMR (±0.2), one piece at least 1195 × 680 |
| Weight | about 8 kg |

## Cut list (one crate, cut sizes incl. 0.5 mm proud fingers)

| Part | Qty | Size (mm) | Notes |
|---|---|---|---|
| A · Side | 2 | 414.4 × 280 | Finger joints both ends, 110 × 32 rounded hand slot, 2 mortises |
| B · Back | 1 | 374.4 × 280 | Finger joints both ends, 2 mortises |
| C · Front panel | 1 | 374.4 × 180 | Finger joints both ends, 2 mortises |
| D · Top rail | 1 | 374.4 × 60 | Two fingers each end, 40 mm finger gap below (HyperFabs needs parts at least 50 mm) |
| E · Bottom | 1 | 414.4 × 374.4 | 8 through-tenons, sits 10 mm above the floor |

Joinery is sized for the thickest sheet in HDMR’s 18.5 ± 0.2 mm range: notches 18.7 mm deep, bottom mortises 18.9 mm tall (0.1 mm per side on an 18.7 mm sheet), 20 mm fingers with 0.15 mm play per face. Thinner sheets leave the proud ends longer, up to 0.9 mm, to sand flush. Every inside corner has a dogbone relief.

## Files

| File | What it is |
|---|---|
| `files/premium-crate-all-panels-layout.dxf` | All six panels for one crate in one 1175 × 660 mm drawing, 6 mm gaps, reliefs for a 3 mm bit. Upload this one to HyperFabs |
| `files/premium-crate-3x-layout.dxf` | Three crates in one 1676 × 1132 mm drawing (HyperFabs limit 2000 mm), 6 mm gaps, reliefs for a 3 mm bit |
| `files/premium-crate-{A,B,C,D,E}-*.dxf` | One DXF per panel (3 mm bit) |
| `files/premium-crate.step` | Assembled crate, each panel a named part |
| `files/premium-crate.stl` | Assembled crate as one mesh |

DXF layers: `CUT_OUTLINE` (outside profiles), `CUT_INSIDE` (mortises and hand slots, cut first), `LABEL` (part letters, don't cut). All cuts go right through. Units mm.
