import ezdxf, sys
from ezdxf import path as P
def dxf2svg(fn, out):
    from ezdxf import bbox
    msp = ezdxf.readfile(fn).modelspace()
    ex = bbox.extents(msp); W, H = ex.extmax.x, ex.extmax.y
    cut, drill, sheet, txt = [], [], [], []
    for e in msp:
        ly = e.dxf.layer
        if e.dxftype() == 'TEXT':
            x, y = e.dxf.insert.x, e.dxf.insert.y; r = e.dxf.get('rotation', 0)
            t = e.dxf.text.replace('&', '&amp;').replace('<', '&lt;')
            tr = f' transform="rotate({-r:.0f} {x:.0f} {H-y:.0f})"' if r else ''
            txt.append(f'<text x="{x:.0f}" y="{H-y:.0f}"{tr}>{t}</text>'); continue
        pts = list(P.make_path(e).flattening(0.25))
        d = 'M' + ' '.join(f'{p.x:.1f},{H-p.y:.1f}' for p in pts)
        if e.dxftype() in ('CIRCLE',) or (pts and (pts[0]-pts[-1]).magnitude < 1e-6): d += 'Z'
        (sheet if ly == 'SHEET' else drill if 'DRILL' in ly else cut).append(d)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -10 {W+20:.0f} {H+20:.0f}">'
           f'<style>.s{{fill:#efe9df;stroke:#8c8579;stroke-width:3}}.c{{fill:none;stroke:#17140f;stroke-width:2.2;stroke-linejoin:round}}.d{{fill:none;stroke:#b3261e;stroke-width:2}}text{{font:600 26px Archivo,Helvetica,Arial,sans-serif;fill:#8a5a12}}</style>'
           f'<path class="s" d="{" ".join(sheet)}"/><path class="c" d="{" ".join(cut)}"/>'
           + (f'<path class="d" d="{" ".join(drill)}"/>' if drill else '') + ''.join(txt) + '</svg>')
    open(out, 'w').write(svg)
if __name__ == '__main__':
    dxf2svg(sys.argv[1], sys.argv[2])
