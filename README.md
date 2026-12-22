# Vinyl record crate

> [!WARNING]
> **Not built yet.** Neither design has been tested by building a real crate. The first one is out for fabrication now, and I’ll share photos of the finished crate here soon. Until then, treat the sizes and cut files as untested.

An open-top crate for 12-inch LPs in 12 mm plywood, sized like a record-store crate. It holds about 80 records.

> **How this was made:** the whole design, from the 3D model and cut list to the CNC files and this repo, was built with Claude Duet on my phone, starting from a few photos I took of a record-store crate.


**Live site:** one page with tabs to switch between the two designs: https://amsourav.github.io/vinyl-crate/

There are two designs:

- **Premium** ([`premium/`](premium)): 18.5 mm HDMR board (joints sized for ±0.2 mm), finger-jointed corners, a bottom held by through-tenons, no screws. 3D page, cut list, a three-crate layout under 2000 mm, DXF/STEP/STL and generator scripts.
- **Original** (this folder): 12 mm ply with glued and screwed butt joints. 3D page [original.html](original.html), cut list [specs.html](specs.html), files in [`files/`](files), including a four-crate layout that fits HyperFabs’ 2000 mm drawing limit.

The sections below describe the original design.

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
| D · Front top rail | 1 | 336 × 50 | Flush with the top, 30 mm finger gap below (50 mm is HyperFabs’ minimum part size) |
| E · Bottom | 1 | 376 × 336 | Inside all four walls, flush with their bottom edges |
| F · Feet (optional) | 4 | 40 × 40 | Rubber or felt pads |

Hardware: 30 countersunk wood screws 4 × 35 mm, PVA wood glue.

## Files

| File | What it is |
|---|---|
| `files/vinyl-crate-4x-layout.dxf` | Four crates in one 1968 × 1200 mm drawing, 8 mm gaps |
| `files/vinyl-crate-all-panels-layout.dxf` | All six panels nested on one 1176 × 636 mm sheet, for a CNC shop |
| `files/vinyl-crate-{A,B,C,D,E}-*.dxf` | One DXF per panel |
| `files/vinyl-crate.step` | Assembled crate with named parts (Fusion, FreeCAD, Onshape) |
| `files/vinyl-crate.stl` | Assembled crate as one mesh |

DXFs are in mm. Outlines are on layer `CUT_OUTLINE`, 4.5 mm clearance holes on `DRILL_4.5MM_THROUGH`.

For 18 mm ply, keep the inside size: sides become 412 × 280 mm and everything else stays the same.
