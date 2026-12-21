import sys, json, math
sys.path.insert(0, '/home/user/premium')
import parts as p
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir, gp_Vec

def poly_face(pts):
    return cq.Face.makeFromWires(cq.Wire.makePolygon([cq.Vector(x, y, 0) for x, y in pts], close=True))

def circle_face(c, r):
    return cq.Face.makeFromWires(cq.Wire.makeCircle(r, cq.Vector(c[0], c[1], 0), cq.Vector(0, 0, 1)))

def stadium_face(cx, cy, w, h):
    r = h/2
    f = poly_face(p.rect(cx, cy, w - h, h))
    f = f.fuse(circle_face((cx - (w-h)/2, cy), r)).fuse(circle_face((cx + (w-h)/2, cy), r))
    return f.clean()

def panel_face(key, r):
    d = dict((k, f) for k, l, n, q, f in p.PANELS)[key]()
    outline = p.ccw(d['outline'])
    face = poly_face(outline)
    cuts = [circle_face(c, r) for c in p.dogbones(outline, r)]
    for m in d['mortises']:
        cuts.append(poly_face(m))
        hole = list(reversed(p.ccw(m)))           # CW: material on the left
        cuts += [circle_face(c, r) for c in p.dogbones(hole, r)]
    if d.get('slot'):
        s = d['slot']; cuts.append(stadium_face(s['cx'], s['cz'], s['w'], s['h']))
    for c in cuts:
        face = face.cut(c)
    faces = face.Faces()
    assert len(faces) == 1, (key, len(faces))
    return faces[0].clean()

def placement(key, which=0):
    """4x4 matrix rows mapping local (u, v, w) -> world (x, y, z)."""
    T = p.T
    if key == 'A':
        y0 = 0 if which == 0 else p.W - T
        return [[1,0,0,0],[0,0,-1,y0 + T],[0,1,0,0]]
    if key == 'B':
        return [[0,0,1,p.L - T],[1,0,0,0],[0,1,0,0]]
    if key in ('C', 'D'):
        return [[0,0,1,0],[1,0,0,0],[0,1,0,0]]
    if key == 'E':
        return [[1,0,0,0],[0,1,0,0],[0,0,1,p.BOT_Z0]]

def to_world(shape, M):
    t = gp_Trsf()
    t.SetValues(*(M[0] + M[1] + M[2]))
    return cq.Shape.cast(shape.moved(cq.Location(t)).wrapped)

def build(r=1.6):
    faces = {k: panel_face(k, r) for k, *_ in p.PANELS}
    solids = []  # (id, key, name, solid)
    for k, l, n, q, f in p.PANELS:
        local = cq.Solid.extrudeLinear(faces[k], cq.Vector(0, 0, p.T))
        for i in range(q):
            nm = n if q == 1 else f"{n} {'left' if i == 0 else 'right'}"
            solids.append((f"{k}{i+1 if q>1 else ''}", k, nm, to_world(local, placement(k, i))))
    return faces, solids

if __name__ == '__main__':
    faces, solids = build()
    for sid, k, nm, s in solids:
        bb = s.BoundingBox()
        print(sid, nm, [round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)], 'vol', round(s.Volume()/1000, 1), 'cm3')
    # interference check
    worst = 0
    for i in range(len(solids)):
        for j in range(i+1, len(solids)):
            v = solids[i][3].intersect(solids[j][3]).Volume()
            if v > 1e-3:
                print('CLASH', solids[i][0], solids[j][0], round(v, 3))
            worst = max(worst, v)
    print('max overlap mm3', worst)
    tot = sum(s.Volume() for *_, s in solids)
    print('total volume cm3', round(tot/1000, 1), 'mass at 850 kg/m3 (HDMR):', round(tot*1e-9*850, 2), 'kg')
