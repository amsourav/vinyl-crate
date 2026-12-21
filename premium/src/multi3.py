"""Three premium crates in one drawing that fits HyperFabs' 2000 mm drawing limit
(and a standard 2440 x 1220 sheet). Reliefs and 6 mm gaps for HyperFabs' 3 mm bit. No sheet border:
HyperFabs measures the drawing from everything in the file."""
import sys, json
sys.path.insert(0, '/home/user/premium')
import cad, export, parts as p
import cadquery as cq
G = 6.0
faces = {k: cad.panel_face(k, 1.6) for k, *_ in p.PANELS}
bb = lambda f: f.BoundingBox()
W = {k: bb(f).xlen for k, f in faces.items()}; H = {k: bb(f).ylen for k, f in faces.items()}
place = []
def put(k, x, y): place.append((k, x, y)); return x + W[k]
y = 0; x = 0
for i in range(3): x = put('E', x, y) + G
put('A', x, y); put('D', x, y + H['A'] + G)
y += H['E'] + G; x = 0
for k in 'AAAB': x = put(k, x, y) + G
y += H['A'] + G; x = 0
for k in 'AABB': x = put(k, x, y) + G
y += H['A'] + G; x = 0
for i in range(3): x = put('C', x, y) + G
put('D', x, y); put('D', x, y + H['D'] + G)
placed = [faces[k].translate(cq.Vector(x - bb(faces[k]).xmin, y - bb(faces[k]).ymin, 0)) for k, x, y in place]
for i in range(len(placed)):
    for j in range(i+1, len(placed)):
        a, b = bb(placed[i]), bb(placed[j])
        assert max(b.xmin - a.xmax, a.xmin - b.xmax, b.ymin - a.ymax, a.ymin - b.ymax) >= G - 1e-6, (place[i], place[j])
from collections import Counter
cnt = Counter(k for k, *_ in place)
ext = (max(bb(f).xmax for f in placed), max(bb(f).ymax for f in placed))
area = sum(f.Area() for f in placed)
print(dict(cnt), 'drawing', [round(v, 1) for v in ext], 'use %', round(100*area/(ext[0]*ext[1]), 1))
d = export.new_doc(); msp = d.modelspace()
for f, (k, x, y) in zip(placed, place):
    export.write_face(msp, f, 0, 0)
    b = bb(f); msp.add_text(k, height=11, dxfattribs={'layer': 'LABEL'}).set_placement((b.xmin + 25, b.ymin + 20))
out = '/mnt/project-files/vinyl-crate-premium/files/premium-crate-3x-layout.dxf'
d.saveas(out); print('saved', out)
json.dump({'W': round(ext[0]), 'H': round(ext[1]), 'use': round(100*area/(ext[0]*ext[1]))}, open('/home/user/premium/multi3.json', 'w'))
