"""Nest 4 crates + spares on one 2440 x 1220 sheet, reliefs for a 6 mm bit."""
import sys, json
sys.path.insert(0, '/home/user/premium')
import cad, export, parts as p
import cadquery as cq

SW, SH, M, G = 2440.0, 1220.0, 10.0, 10.0
faces = {k: cad.panel_face(k, 3.2) for k, *_ in p.PANELS}
rot = {k: f.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 90) for k, f in faces.items()}
def bb(f): return f.BoundingBox()

place = []  # (key, rotated, x, y, label)
def put(k, x, y, label=None, r=False):
    place.append((k, r, x, y, label or k))
    b = bb(rot[k] if r else faces[k]); return x + b.xlen, y + b.ylen

wA, hA = bb(faces['A']).xlen, bb(faces['A']).ylen
wE, hE = bb(faces['E']).xlen, bb(faces['E']).ylen
wB = bb(faces['B']).xlen; hC = bb(faces['C']).ylen; hD = bb(faces['D']).ylen
# row 1: four bottoms, a side with a rail under... above it, then rotated spares
y = M; x = M
for i in range(4):
    x2, _ = put('E', x, y); x = x2 + G
put('A', x, y); put('D', x, y + hA + G)
x += wA + G
x2, _ = put('C', x, y, 'C spare, grain across', True); x = x2 + G
for i in range(2):
    x2, _ = put('D', x, y, 'D spare, grain across', True); x = x2 + G
row1_top = y + hE
# row 2: three sides, three backs
y = row1_top + G; x = M
for k in 'AAABBB':
    x2, _ = put(k, x, y); x = x2 + G
# row 3: four sides, one back
y = y + hA + G; x = M
for k in 'AAAAB':
    x2, _ = put(k, x, y); x = x2 + G
# row 4: four front panels, a column of rails, a spare front panel
y = y + hA + G; x = M
for i in range(4):
    x2, _ = put('C', x, y); x = x2 + G
for i in range(4):
    put('D', x, y + i*(hD + G), 'D spare' if i == 3 else 'D')
x += wB + G
put('C', x, y, 'C spare')

def shifted(k, r, x, y):
    f = rot[k] if r else faces[k]; b = bb(f)
    return f.translate(cq.Vector(x - b.xmin, y - b.ymin, 0))
placed = [shifted(k, r, x, y) for k, r, x, y, _ in place]
# checks: inside sheet margins, no overlaps (with gap)
for f, (k, r, x, y, lab) in zip(placed, place):
    b = bb(f); assert b.xmin >= M - 1e-6 and b.ymin >= M - 1e-6 and b.xmax <= SW - M + 1e-6 and b.ymax <= SH - M + 1e-6, (lab, b.xmax, b.ymax)
minsep = 1e9
for i in range(len(placed)):
    for j in range(i+1, len(placed)):
        bi, bj = bb(placed[i]), bb(placed[j])
        dx = max(bj.xmin - bi.xmax, bi.xmin - bj.xmax); dy = max(bj.ymin - bi.ymax, bi.ymin - bj.ymax)
        sep = max(dx, dy); minsep = min(minsep, sep)
        assert sep >= G - 1e-6, (place[i], place[j], sep)
from collections import Counter
cnt = Counter(lab.split(',')[0] for *_, lab in place)
area = sum(f.Area() for f in placed)
used_bb = (max(bb(f).xmax for f in placed), max(bb(f).ymax for f in placed))
print('counts', dict(cnt), 'parts', len(place))
print('min gap', round(minsep, 2), 'extent', [round(v, 1) for v in used_bb])
print('part area m2', round(area/1e6, 3), 'sheet use %', round(100*area/(SW*SH), 1))
crate_area = sum(f.Area() for f, (k, r, x, y, lab) in zip(placed, place) if 'spare' not in lab)
print('crates only %', round(100*crate_area/(SW*SH), 1))

d = export.new_doc(); msp = d.modelspace()
d.layers.add('SHEET', color=8)
msp.add_lwpolyline([(0, 0), (SW, 0), (SW, SH), (0, SH)], close=True, dxfattribs={'layer': 'SHEET'})
for f, (k, r, x, y, lab) in zip(placed, place):
    export.write_face(msp, f, 0, 0)
    b = bb(f)
    t = msp.add_text(lab, height=11, dxfattribs={'layer': 'LABEL', 'rotation': 90 if r else 0}); t.set_placement((b.xmin + (28 if r else 25), b.ymin + (40 if r else 45)))
out = '/mnt/project-files/vinyl-crate-premium/files/premium-crate-4x-8x4-sheet-6mm-bit.dxf'
d.saveas(out); print('saved', out)
json.dump({'counts': dict(cnt), 'use': round(100*area/(SW*SH), 1), 'crates': round(100*crate_area/(SW*SH), 1)}, open('/home/user/premium/sheet8x4.json', 'w'))
