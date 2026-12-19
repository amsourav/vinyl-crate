"""Original 12 mm crate as STEP/STL with the 50 mm top rail."""
import cadquery as cq
L, W, H, T = 400, 360, 280, 12
def box(x0, x1, y0, y1, z0, z1): return cq.Workplane().box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0)).val()
def side(y0):
    s = box(0, L, y0, y0 + T, 0, H)
    slot = cq.Workplane('XZ').center(200, 225).slot2D(100, 30).extrude(-T).translate((0, y0, 0)).val()
    return s.cut(slot)
parts = [('A1_Side', side(0), (0.85, 0.75, 0.58)), ('A2_Side', side(W - T), (0.85, 0.75, 0.58)),
         ('B_Back', box(L - T, L, T, W - T, 0, H), (0.80, 0.68, 0.50)),
         ('C_Front_panel', box(0, T, T, W - T, 0, 200), (0.88, 0.78, 0.62)),
         ('D_Top_rail', box(0, T, T, W - T, 230, H), (0.78, 0.65, 0.46)),
         ('E_Bottom', box(T, L - T, T, W - T, 0, T), (0.83, 0.72, 0.55))]
for i, (x, y) in enumerate([(0, 0), (L - 40, 0), (0, W - 40), (L - 40, W - 40)]):
    parts.append((f'F{i}_Foot', box(x, x + 40, y, y + 40, -10, 0), (0.3, 0.3, 0.3)))
for i in range(len(parts)):
    for j in range(i + 1, len(parts)):
        assert parts[i][1].intersect(parts[j][1]).Volume() < 1e-6, (parts[i][0], parts[j][0])
asm = cq.Assembly(name='vinyl_crate')
for n, s, c in parts: asm.add(s, name=n, color=cq.Color(*c))
asm.save('/home/claude/vinyl-crate/files/vinyl-crate.step')
cq.exporters.export(cq.Compound.makeCompound([s for _, s, _ in parts]), '/home/claude/vinyl-crate/files/vinyl-crate.stl', tolerance=0.05, angularTolerance=0.2)
print('ok')
