import sys, json, math, os
sys.path.insert(0, '/home/user/premium')
import cad, parts as p
import cadquery as cq
import ezdxf

OUT = '/mnt/project-files/vinyl-crate-premium/files'
os.makedirs(OUT, exist_ok=True)

def edge_entities(face, dx=0, dy=0):
    """Yield ('line', p0, p1) / ('arc', c, r, a0, a1) / ('circle', c, r) for a planar face in XY."""
    for w in [face.outerWire()] + face.innerWires():
        for e in w.Edges():
            gt = e.geomType()
            s, t = e.startPoint(), e.endPoint()
            if gt == 'LINE':
                yield ('line', (s.x+dx, s.y+dy), (t.x+dx, t.y+dy))
            elif gt == 'CIRCLE':
                c = e.arcCenter(); r = e.radius()
                if (s - t).Length < 1e-6:
                    yield ('circle', (c.x+dx, c.y+dy), r); continue
                m = e.positionAt(0.5)
                ang = lambda q: math.degrees(math.atan2(q.y - c.y, q.x - c.x)) % 360
                a0, am, a1 = ang(s), ang(m), ang(t)
                ccw_has_mid = ((am - a0) % 360) < ((a1 - a0) % 360)
                if not ccw_has_mid:
                    a0, a1 = a1, a0
                yield ('arc', (c.x+dx, c.y+dy), r, a0, a1)
            else:
                raise ValueError(gt)

def add_face(msp, face, dx=0, dy=0, layer='CUT'):
    outer = set(id(e) for e in [])
    for ent in edge_entities(face, dx, dy):
        if ent[0] == 'line':
            msp.add_line(ent[1], ent[2], dxfattribs={'layer': layer})
        elif ent[0] == 'arc':
            msp.add_arc(ent[1], ent[2], ent[3], ent[4], dxfattribs={'layer': layer})
        else:
            msp.add_circle(ent[1], ent[2], dxfattribs={'layer': layer})

def new_doc():
    d = ezdxf.new('R2010', setup=False)
    d.units = ezdxf.units.MM
    d.header['$INSUNITS'] = 4
    d.layers.add('CUT_OUTLINE', color=7)
    d.layers.add('CUT_INSIDE', color=1)
    d.layers.add('LABEL', color=3)
    return d

def write_face(msp, face, dx, dy):
    # outer wire on CUT_OUTLINE, inner wires (mortises, slots) on CUT_INSIDE
    ow = face.outerWire()
    f_out = cq.Face.makeFromWires(ow)
    add_face(msp, f_out, dx, dy, 'CUT_OUTLINE')
    for iw in face.innerWires():
        add_face(msp, cq.Face.makeFromWires(iw), dx, dy, 'CUT_INSIDE')

FILE = {'A': 'A-side-x2', 'B': 'B-back', 'C': 'C-front-panel', 'D': 'D-top-rail', 'E': 'E-bottom'}

def layout_positions(faces, gap=12, margin=10):
    """Two rows: bottom, front panel with rail above it, back; then the two sides. Returns {(key,i): (dx,dy)}."""
    bb = {k: f.BoundingBox() for k, f in faces.items()}
    pos = {}
    # row 1 (y from margin): bottom, front panel, rail stacked over front
    x = margin
    y = margin
    pos[('E', 0)] = (x - bb['E'].xmin, y - bb['E'].ymin); x += bb['E'].xlen + gap
    pos[('C', 0)] = (x - bb['C'].xmin, y - bb['C'].ymin)
    pos[('D', 0)] = (x - bb['D'].xmin, y + bb['C'].ylen + gap - bb['D'].ymin)
    x += bb['C'].xlen + gap
    pos[('B', 0)] = (x - bb['B'].xmin, y - bb['B'].ymin)
    row1_h = max(bb['E'].ylen, bb['C'].ylen + gap + bb['D'].ylen, bb['B'].ylen)
    row1_w = x + bb['B'].xlen
    # row 2: the two sides
    x = margin; y = margin + row1_h + gap
    for i in range(2):
        pos[('A', i)] = (x - bb['A'].xmin, y - bb['A'].ymin); x += bb['A'].xlen + gap
    x -= gap
    W = max(row1_w, x) + margin
    H = y + bb['A'].ylen + margin
    return pos, W, H

def export_dxfs(r, suffix, per_part=True):
    faces = {k: cad.panel_face(k, r) for k, *_ in p.PANELS}
    if per_part:
        for k, f in faces.items():
            d = new_doc(); write_face(d.modelspace(), f, 0, 0)
            d.saveas(f'{OUT}/premium-crate-{FILE[k]}{suffix}.dxf')
    pos, W, H = layout_positions(faces)
    d = new_doc(); msp = d.modelspace()
    for (k, i), (dx, dy) in pos.items():
        write_face(msp, faces[k], dx, dy)
        bb = faces[k].BoundingBox()
        msp.add_text(k, height=12, dxfattribs={'layer': 'LABEL'}).set_placement((bb.xmin + dx + 30, bb.ymin + dy + 40))
    d.saveas(f'{OUT}/premium-crate-all-panels-layout{suffix}.dxf')
    return faces, pos, W, H

if __name__ == '__main__':
    faces, pos, W, H = export_dxfs(1.6, '')
    print('layout 3mm bit', round(W, 1), 'x', round(H, 1))
    _, _, W6, H6 = export_dxfs(3.2, '-6mm-bit', per_part=False)
    print('layout 6mm bit', round(W6, 1), 'x', round(H6, 1))
    json.dump({'W': W, 'H': H, 'pos': {f'{k}{i}': v for (k, i), v in pos.items()}}, open('/home/user/premium/layout.json', 'w'))

    # 3D: STEP assembly with named, coloured parts, and STL
    _, solids = cad.build(1.6)
    col = {'A': (0.86, 0.72, 0.52), 'B': (0.80, 0.64, 0.44), 'C': (0.90, 0.77, 0.58), 'D': (0.76, 0.60, 0.40), 'E': (0.84, 0.70, 0.50)}
    asm = cq.Assembly(name='premium-vinyl-crate')
    for sid, k, nm, s in solids:
        asm.add(s, name=f'{sid} {nm}'.replace(' ', '_'), color=cq.Color(*col[k]))
    asm.save(f'{OUT}/premium-crate.step')
    comp = cq.Compound.makeCompound([s for *_, s in solids])
    cq.exporters.export(comp, f'{OUT}/premium-crate.stl', tolerance=0.05, angularTolerance=0.2)

    # mesh for the web viewer: Int16 positions at 0.1 mm, Uint16 indices, base64
    import base64, array
    mesh = []
    for sid, k, nm, s in solids:
        vs, tris = s.tessellate(0.3, 0.5)
        v = array.array('h', [int(round(c*10)) for q in vs for c in (q.x, q.y, q.z)])
        f = array.array('H', [i for t in tris for i in t])
        mesh.append({'id': sid, 'key': k, 'name': nm,
                     'v': base64.b64encode(v.tobytes()).decode(), 'f': base64.b64encode(f.tobytes()).decode()})
    json.dump(mesh, open('/home/user/premium/mesh.json', 'w'), separators=(',', ':'))
    print('tris', sum(len(base64.b64decode(m['f']))//6 for m in mesh), 'json KB', os.path.getsize('/home/user/premium/mesh.json')//1024)
