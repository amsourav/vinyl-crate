"""Original 12 mm crate: 50 mm top rail (HyperFabs minimum part size is 50 mm),
rail screw holes moved, single-crate layout rebuilt, four crates in one drawing under 2000 mm."""
import ezdxf, json
from ezdxf.math import Matrix44
R = '/home/claude/vinyl-crate/files/vinyl-crate-%s.dxf'
SIZE = {'A': (400, 280), 'B': (336, 280), 'C': (336, 200), 'D': (336, 50), 'E': (376, 336)}
NAMES = {'A': 'A-side-x2', 'B': 'B-back', 'C': 'C-front-panel', 'D': 'D-top-rail', 'E': 'E-bottom'}
MOVE = {(6.0, 250.0): (6.0, 243.0), (6.0, 270.0): (6.0, 267.0)}

def new_doc():
    d = ezdxf.new('R2010', setup=False); d.units = ezdxf.units.MM; d.header['$INSUNITS'] = 4
    for ly, c in [('CUT_OUTLINE', 7), ('DRILL_4.5MM_THROUGH', 1), ('LABEL', 3)]: d.layers.add(ly, color=c)
    return d

# 1. side: move the two rail holes
d = ezdxf.readfile(R % NAMES['A'])
for e in d.modelspace():
    if e.dxftype() == 'CIRCLE':
        k = (round(e.dxf.center.x, 1), round(e.dxf.center.y, 1))
        if k in MOVE: e.dxf.center = MOVE[k]
d.saveas(R % NAMES['A'])
# 2. rail: 336 x 50
d = new_doc(); d.modelspace().add_lwpolyline([(0, 0), (336, 0), (336, 50), (0, 50)], close=True, dxfattribs={'layer': 'CUT_OUTLINE'})
d.saveas(R % NAMES['D'])

src = {k: list(ezdxf.readfile(R % n).modelspace()) for k, n in NAMES.items()}
def layout(placements, fn, G):
    d = new_doc(); msp = d.modelspace(); boxes = []
    for k, x, y in placements:
        m = Matrix44.translate(x, y, 0)
        for e in src[k]:
            c = e.copy(); c.transform(m); msp.add_entity(c)
        w, h = SIZE[k]; boxes.append((x, y, x + w, y + h, k))
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            assert max(b[0]-a[2], a[0]-b[2], b[1]-a[3], a[1]-b[3]) >= G - 1e-6, (a, b)
    d.saveas(fn)
    from collections import Counter
    W = max(b[2] for b in boxes); H = max(b[3] for b in boxes)
    area = sum((b[2]-b[0])*(b[3]-b[1]) for b in boxes)
    print(fn.split('/')[-1], dict(Counter(b[4] for b in boxes)), W, H, 'use %', round(100*area/(W*H), 1))
    return W, H

# 3. single crate, same arrangement as before
layout([('A', 0, 0), ('A', 420, 0), ('B', 840, 0), ('E', 0, 300), ('C', 396, 300), ('D', 396, 520)], R % 'all-panels-layout', 20)
# 4. four crates, 8 mm gaps
G = 8; P = []
x = 0
for i in range(4): P.append(('E', x, 0)); x += 376 + G
P += [('C', x, 0), ('D', x, 200 + G), ('D', x, 200 + 50 + 2*G)]
for y in (336 + G, 336 + 280 + 2*G):
    x = 0
    for i in range(4): P.append(('A', x, y)); x += 400 + G
    P.append(('B', x, y))
y = 336 + 2*280 + 3*G; x = 0
for i in range(2): P.append(('B', x, y)); x += 336 + G
for i in range(2): P += [('C', x, y), ('D', x, y + 200 + G)]; x += 336 + G
P.append(('C', x, y))
W, H = layout(P, R % '4x-layout', G)
json.dump({'W': W, 'H': H}, open('/home/user/premium/orig4.json', 'w'))
