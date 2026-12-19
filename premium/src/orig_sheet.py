"""Nest 5 original 12 mm crates + 3 spare rails on one 2440 x 1220 sheet (8 mm gaps)."""
import ezdxf, json
from ezdxf.math import Matrix44
from ezdxf import bbox
SRC = '/home/claude/vinyl-crate/files/vinyl-crate-%s.dxf'
NAMES = {'A': 'A-side-x2', 'B': 'B-back', 'C': 'C-front-panel', 'D': 'D-top-rail', 'E': 'E-bottom'}
SIZE = {'A': (400, 280), 'B': (336, 280), 'C': (336, 200), 'D': (336, 40), 'E': (376, 336)}
SW, SH, M, G = 2440, 1220, 8, 8
src = {k: list(ezdxf.readfile(SRC % n).modelspace()) for k, n in NAMES.items()}
out = ezdxf.new('R2010', setup=False); out.units = ezdxf.units.MM; out.header['$INSUNITS'] = 4
for ly, c in [('CUT_OUTLINE', 7), ('DRILL_4.5MM_THROUGH', 1), ('LABEL', 3), ('SHEET', 8)]:
    out.layers.add(ly, color=c)
msp = out.modelspace()
msp.add_lwpolyline([(0, 0), (SW, 0), (SW, SH), (0, SH)], close=True, dxfattribs={'layer': 'SHEET'})
boxes, labels = [], []
def put(k, x, y, lab=None, rot=False):
    w, h = SIZE[k]
    m = (Matrix44.z_rotate(1.5707963267948966) @ Matrix44.translate(x + h, y, 0)) if rot else Matrix44.translate(x, y, 0)
    for e in src[k]:
        c = e.copy(); c.transform(m); msp.add_entity(c)
    bw, bh = (h, w) if rot else (w, h)
    boxes.append((x, y, x + bw, y + bh)); lab = lab or k; labels.append(lab)
    t = msp.add_text(lab, height=11, dxfattribs={'layer': 'LABEL', 'rotation': 90 if rot else 0})
    t.set_placement((x + (28 if rot else 20), y + (40 if rot else 20)))
    return x + bw
# row 1: five bottoms, front panel with two rails, three spare rails turned
y = M; x = M
for i in range(5): x = put('E', x, y) + G
put('C', x, y); put('D', x, y + 200 + G); put('D', x, y + 200 + 40 + 2*G)
x += 336 + G
for i in range(3): x = put('D', x, y, 'D spare, grain across', True) + G
# rows 2 and 3: five sides and a back
for y in (M + 336 + G, M + 336 + 280 + 2*G):
    x = M
    for i in range(5): x = put('A', x, y) + G
    put('B', x, y)
# row 4: three backs, three front panels with a rail above, one front panel
y = M + 336 + 2*280 + 3*G; x = M
for i in range(3): x = put('B', x, y) + G
for i in range(3):
    put('C', x, y); put('D', x, y + 200 + G); x += 336 + G
put('C', x, y)
for b in boxes: assert b[0] >= M and b[1] >= M and b[2] <= SW - M and b[3] <= SH - M, b
for i in range(len(boxes)):
    for j in range(i + 1, len(boxes)):
        a, b = boxes[i], boxes[j]
        assert max(b[0] - a[2], a[0] - b[2], b[1] - a[3], a[1] - b[3]) >= G - 1e-6, (labels[i], labels[j])
from collections import Counter
cnt = Counter(l.split(',')[0] for l in labels)
area = sum((b[2]-b[0])*(b[3]-b[1]) for b in boxes) - 2*0  # rectangles (slots ignored)
print(dict(cnt), len(labels), 'use %', round(100*area/(SW*SH), 1), 'extent', max(b[2] for b in boxes), max(b[3] for b in boxes))
out.saveas('/home/user/premium/vinyl-crate-5x-8x4-sheet.dxf')
json.dump({'counts': dict(cnt), 'use': round(100*area/(SW*SH), 1)}, open('/home/user/premium/orig_sheet.json', 'w'))
