import sys, json, math, os, shutil
sys.path.insert(0, '/home/user/premium')
import parts as p, cad

ROOT = '/mnt/project-files/vinyl-crate-premium'
lay = json.load(open('/home/user/premium/layout.json'))

def svg_part(key, r=1.6, maxw=260):
    f = cad.panel_face(key, r)
    bb = f.BoundingBox()
    sc = maxw / max(bb.xlen, bb.ylen * 1.0)
    W, H = bb.xlen * sc, bb.ylen * sc
    def path(wire):
        pts = []
        for e in wire.Edges():
            n = 2 if e.geomType() == 'LINE' else 8
            for i in range(n):
                q = e.positionAt(i / (n - 1))
                pts.append(((q.x - bb.xmin) * sc, (bb.ymax - q.y) * sc))
        return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z'
    d = path(f.outerWire()) + ''.join(path(w) for w in f.innerWires())
    return (f'<svg viewBox="-2 -2 {W+4:.0f} {H+4:.0f}" width="{W+4:.0f}" height="{H+4:.0f}" role="img" aria-label="Outline of part {key}">'
            f'<path d="{d}" fill-rule="evenodd" class="ply"/></svg>')

def fmt(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.')

faces = {k: cad.panel_face(k, 1.6) for k, *_ in p.PANELS}
size = {k: (f.BoundingBox().xlen, f.BoundingBox().ylen) for k, f in faces.items()}

PARTS = [
 ('A', 'Side', 2, 'Finger joints at both ends, 110 × 32 mm rounded hand slot, two mortises for the bottom'),
 ('B', 'Back', 1, 'Finger joints at both ends, two mortises for the bottom'),
 ('C', 'Front panel', 1, 'Finger joints at both ends, two mortises for the bottom'),
 ('D', 'Top rail', 1, 'Two fingers at each end, locks into the top of the sides; 60 mm tall, above a 40 mm finger gap'),
 ('E', 'Bottom', 1, 'Eight through-tenons, one pair into each wall; sits 10 mm above the floor'),
]

def build(mode):
    m3 = json.load(open('/home/user/premium/multi3.json'))
    tpl = open('/home/user/premium/template.html').read()
    rows = ''.join(
        f'<tr><td><span class="ltr">{k}</span></td><td>{n}</td><td>{q}</td><td>{fmt(size[k][0])} × {fmt(size[k][1])}</td><td>{d}</td></tr>'
        for k, n, q, d in PARTS)
    cards = ''.join(f'<figure class="pc"><div class="pic">{svg_part(k)}</div><figcaption><b>{k} · {n}{" × 2" if q==2 else ""}</b>'
                    f'<span>{fmt(size[k][0])} × {fmt(size[k][1])} mm</span></figcaption></figure>' for k, n, q, d in PARTS)
    if mode == 'artifact':
        dl = {'step': 'dl/premium-crate-step.txt', 'stl': 'dl/premium-crate-stl.txt',
              'dxf': 'dl/premium-crate-all-panels-layout-dxf.txt', 'dxf6': 'dl/premium-crate-all-panels-layout-6mm-bit-dxf.txt',
              'sheet': 'dl/premium-crate-3x-layout-6mm-bit-dxf.txt', 'svg': 'premium-3x-layout.svg'}
    else:
        dl = {'step': 'files/premium-crate.step', 'stl': 'files/premium-crate.stl',
              'dxf': 'files/premium-crate-all-panels-layout.dxf', 'dxf6': 'files/premium-crate-all-panels-layout-6mm-bit.dxf',
              'sheet': 'files/premium-crate-3x-layout-6mm-bit.dxf', 'svg': 'files/premium-crate-3x-layout.svg'}
    rep = {
        '%%ROWS%%': rows, '%%CARDS%%': cards,
        '%%DL_STEP%%': dl['step'], '%%DL_STL%%': dl['stl'], '%%DL_DXF%%': dl['dxf'], '%%DL_DXF6%%': dl['dxf6'],
        '%%SHEET%%': f"{fmt(lay['W'])} × {fmt(lay['H'])}",
        '%%MODE%%': mode, '%%DL_SHEET%%': dl['sheet'], '%%SHEETSVG%%': dl['svg'],
        '%%M3W%%': str(m3['W']), '%%M3H%%': str(m3['H']), '%%M3USE%%': str(m3['use']) + '%',
    }
    for a, b in rep.items():
        tpl = tpl.replace(a, b)
    assert '%%' not in tpl, tpl[tpl.index('%%')-50:tpl.index('%%')+50]
    return tpl

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/site', exist_ok=True)
    open(f'{ROOT}/index.html', 'w').write(build('folder'))
    shutil.copy('/home/user/premium/mesh.json', f'{ROOT}/mesh.json')
    art = '/home/user/premium/artifact'
    os.makedirs(f'{art}/dl', exist_ok=True)
    open(f'{art}/index.html', 'w').write(build('artifact'))
    shutil.copy('/home/user/premium/mesh.json', f'{art}/mesh.json')
    F = f'{ROOT}/files'
    shutil.copy(f'{F}/premium-crate.step', f'{art}/dl/premium-crate-step.txt')
    shutil.copy(f'{F}/premium-crate.stl', f'{art}/dl/premium-crate-stl.txt')
    shutil.copy(f'{F}/premium-crate-all-panels-layout.dxf', f'{art}/dl/premium-crate-all-panels-layout-dxf.txt')
    shutil.copy(f'{F}/premium-crate-all-panels-layout-6mm-bit.dxf', f'{art}/dl/premium-crate-all-panels-layout-6mm-bit-dxf.txt')
    shutil.copy(f'{F}/premium-crate-3x-layout-6mm-bit.dxf', f'{art}/dl/premium-crate-3x-layout-6mm-bit-dxf.txt')
    shutil.copy('/home/user/premium/premium-3x-layout.svg', f'{art}/premium-3x-layout.svg')
    shutil.copy('/home/user/premium/premium-3x-layout.svg', f'{F}/premium-crate-3x-layout.svg')
    os.rmdir(f'{ROOT}/site')
    print('ok')
