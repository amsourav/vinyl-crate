# Vinyl record crate

An open-top crate for 12-inch LPs in 12 mm plywood, sized like a record-store crate. It holds about 80 records.

> **How this was made:** the whole design, from the 3D model and cut list to the CNC files and this repo, was built with Claude Duet on my phone, starting from a few photos I took of a record-store crate.


- **3D model and assembly steps:** [index.html](index.html), the interactive page (rotate, pull apart, step through assembly)
- **Specs and cut list:** [specs.html](specs.html)
- **Cut and CAD files:** [`files/`](files)
- **Premium version:** [`premium/`](premium), 18 mm birch ply with finger joints and a tenoned bottom, no screws

## Size

| | mm |
|---|---|
| Outside (L × W × H) | 400 × 360 × 280 |
| Inside | 376 × 336 × 268 |
| Material | 12 mm BWR plywood |

## Cut list (one crate)

| Part | Qty | Size (mm) | Notes |
|---|---|---|---|
| A · Side | 2 | 400 × 280 | 100 × 30 mm hand slot, centred, top 40 mm below the top edge |
| B · Back | 1 | 336 × 280 | Between the sides, full height |
| C · Front lower panel | 1 | 336 × 200 | Between the sides, on the floor line |
| D · Front top rail | 1 | 336 × 40 | Flush with the top, 40 mm finger gap below |
| E · Bottom | 1 | 376 × 336 | Inside all four walls, flush with their bottom edges |
| F · Feet (optional) | 4 | 40 × 40 | Rubber or felt pads |

Hardware: 30 countersunk wood screws 4 × 35 mm, PVA wood glue.

## Files

| File | What it is |
|---|---|
| `files/vinyl-crate-all-panels-layout.dxf` | All six panels nested on one 1176 × 636 mm sheet, for a CNC shop |
| `files/vinyl-crate-{A,B,C,D,E}-*.dxf` | One DXF per panel |
| `files/vinyl-crate.step` | Assembled crate with named parts (Fusion, FreeCAD, Onshape) |
| `files/vinyl-crate.stl` | Assembled crate as one mesh |

DXFs are in mm. Outlines are on layer `CUT_OUTLINE`, 4.5 mm clearance holes on `DRILL_4.5MM_THROUGH`.

For 18 mm ply, keep the inside size: sides become 412 × 280 mm and everything else stays the same.
