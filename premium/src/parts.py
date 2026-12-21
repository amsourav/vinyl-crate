"""Premium vinyl crate: parametric geometry (mm).
x = length (front x=0 -> back), y = width, z = height.
Box (finger) joints at all four corners, bottom held by through-tenons.
"""
import math

T_NOM = 18.5  # HDMR 18.5 mm +/- 0.2 (HyperFabs CNC routing)
T   = 18.7    # joints sized for the thickest sheet in the tolerance (18.5 + 0.2): notches,
              # mortises and panel offsets all accept 18.7 mm; thinner sheets just leave the
              # proud fingers a little longer before sanding
P   = 0.5     # fingers and tenons stand proud by this much, sanded flush after glue-up
C   = 0.075   # finger side clearance (each finger narrowed by C per side)
CM  = 0.10    # mortise clearance per side
G   = 0.25    # gap between bottom panel edge and wall faces
S   = 20.0    # finger pitch
IN_L, IN_W = 376.0, 336.0   # inside length, width
H   = 280.0   # outside height
FRONT_H = 180.0             # top of front lower panel
RAIL_Z0 = 220.0             # bottom of front top rail (60 mm rail: HyperFabs min part size is 50 mm)
BOT_Z0  = 10.0              # underside of bottom panel (raised, so the crate stands on its walls)
L = IN_L + 2*T              # 412
W = IN_W + 2*T              # 372
NSEG = int(round(H / S))    # 14

SIDE_TENON_X = [T + IN_L*0.25, T + IN_L*0.75]   # bottom tenon centres into the sides
SIDE_TENON_W = 60.0
END_TENON_Y  = [T + IN_W*0.25, T + IN_W*0.75]   # bottom tenon centres into front and back
END_TENON_W  = 50.0
SLOT = dict(cx=L/2, cz=224.0, w=110.0, h=32.0)   # stadium hand slot in each side

def segs(owned_fn, z_lo, z_hi):
    """List of (z0, z1, owned) for 20 mm segments between z_lo and z_hi, merged."""
    out = []
    for k in range(NSEG):
        a, b = k*S, (k+1)*S
        if b <= z_lo + 1e-9 or a >= z_hi - 1e-9:
            continue
        o = owned_fn(k)
        if out and out[-1][2] == o:
            out[-1] = (out[-1][0], b, o)
        else:
            out.append((a, b, o))
    return out

def shrink(intervals, lo, hi):
    """Narrow owned fingers by C where they meet a notch (not at panel ends)."""
    res = []
    for a, b, o in intervals:
        if o:
            a2 = a if abs(a-lo) < 1e-9 else a + C
            b2 = b if abs(b-hi) < 1e-9 else b - C
        else:
            a2 = a if abs(a-lo) < 1e-9 else a - C
            b2 = b if abs(b-hi) < 1e-9 else b + C
        res.append((a2, b2, o))
    return res

def edge_points(intervals, u_owned, u_notch, ascending):
    """Points of a vertical finger edge. intervals in v; returns (u, v) list."""
    iv = intervals if ascending else list(reversed(intervals))
    pts = []
    for a, b, o in iv:
        u = u_owned if o else u_notch
        if ascending:
            pts += [(u, a), (u, b)]
        else:
            pts += [(u, b), (u, a)]
    return pts

# ownership, k = segment index from the floor
side_back_owned  = lambda k: k % 2 == 0           # side owns even at the back corner
def side_front_owned(k):                           # side at the front corner
    if k <= 8:  return k % 2 == 0                  # front lower panel 0-180: side owns even
    if k <= 10: return True                        # 40 mm finger gap 180-220
    return k == 12                                 # rail 220-280: rail owns 11 and 13, side owns 12

def rect(cx, cy, w, h):
    return [(cx-w/2, cy-h/2), (cx+w/2, cy-h/2), (cx+w/2, cy+h/2), (cx-w/2, cy+h/2)]

def clean(pts):
    out = []
    for p in pts:
        if not out or abs(p[0]-out[-1][0]) > 1e-9 or abs(p[1]-out[-1][1]) > 1e-9:
            out.append(p)
    if abs(out[0][0]-out[-1][0]) < 1e-9 and abs(out[0][1]-out[-1][1]) < 1e-9:
        out.pop()
    # drop collinear points
    res = []
    n = len(out)
    for i in range(n):
        a, b, c = out[i-1], out[i], out[(i+1) % n]
        cr = (b[0]-a[0])*(c[1]-b[1]) - (b[1]-a[1])*(c[0]-b[0])
        if abs(cr) > 1e-9:
            res.append(b)
    return res

def side():
    back  = shrink(segs(side_back_owned, 0, H), 0, H)
    front = shrink(segs(side_front_owned, 0, H), 0, H)
    pts = []
    pts += edge_points(back, L + P, L - T, True)      # back edge going up (u ~ L)
    pts += edge_points(front, -P, T, False)           # front edge going down (u ~ 0)
    # polygon: start bottom-right, up the back edge, across top, down the front edge
    outline = clean(pts)
    mort = [rect(x, BOT_Z0 + T/2, SIDE_TENON_W + 2*CM, T + 2*CM) for x in SIDE_TENON_X]
    return dict(outline=outline, mortises=mort, slot=SLOT)

def end_panel(z_lo, z_hi, owned_fn):
    """Back, front panel or rail: u = y (0..W), v = z."""
    iv = shrink(segs(owned_fn, z_lo, z_hi), z_lo, z_hi)
    pts = []
    pts += edge_points(iv, W + P, W - T, True)        # right edge going up
    pts += edge_points(iv, -P, T, False)              # left edge going down
    return clean(pts)

back_owned  = lambda k: k % 2 == 1
front_owned = lambda k: k % 2 == 1     # k 0..8
rail_owned  = lambda k: k in (11, 13)

def back():
    m = [rect(y, BOT_Z0 + T/2, END_TENON_W + 2*CM, T + 2*CM) for y in END_TENON_Y]
    return dict(outline=end_panel(0, H, back_owned), mortises=m)

def front():
    m = [rect(y, BOT_Z0 + T/2, END_TENON_W + 2*CM, T + 2*CM) for y in END_TENON_Y]
    return dict(outline=end_panel(0, FRONT_H, front_owned), mortises=m)

def rail():
    return dict(outline=end_panel(RAIL_Z0, H, rail_owned), mortises=[])

def bottom():
    """u = x, v = y. Inside panel with through-tenons on all four edges."""
    x0, x1, y0, y1 = T + G, L - T - G, T + G, W - T - G
    pts = [(x0, y0)]
    # bottom edge y = y0, tenons down into left side (to y = -P)
    for x in SIDE_TENON_X:
        a, b = x - SIDE_TENON_W/2, x + SIDE_TENON_W/2
        pts += [(a, y0), (a, -P), (b, -P), (b, y0)]
    pts.append((x1, y0))
    for y in END_TENON_Y:   # right edge x = x1, tenons into the back
        a, b = y - END_TENON_W/2, y + END_TENON_W/2
        pts += [(x1, a), (L + P, a), (L + P, b), (x1, b)]
    pts.append((x1, y1))
    for x in reversed(SIDE_TENON_X):  # top edge, into right side
        a, b = x - SIDE_TENON_W/2, x + SIDE_TENON_W/2
        pts += [(b, y1), (b, W + P), (a, W + P), (a, y1)]
    pts.append((x0, y1))
    for y in reversed(END_TENON_Y):   # left edge, into the front
        a, b = y - END_TENON_W/2, y + END_TENON_W/2
        pts += [(x0, b), (-P, b), (-P, a), (x0, a)]
    return dict(outline=clean(pts), mortises=[])

def area(pts):
    return 0.5*sum(pts[i-1][0]*pts[i][1] - pts[i][0]*pts[i-1][1] for i in range(len(pts)))

def ccw(pts):
    return pts if area(pts) > 0 else list(reversed(pts))

def dogbones(pts, r, material_left=True):
    """Centres of dogbone circles at concave 90-degree corners (centre on the bisector, in the cut-away side, circle passes through the corner).
    pts must be oriented so material is on the left (outer CCW, holes CW)."""
    out = []
    n = len(pts)
    for i in range(n):
        a, b, c = pts[i-1], pts[i], pts[(i+1) % n]
        d1 = ((b[0]-a[0]), (b[1]-a[1])); l1 = math.hypot(*d1); d1 = (d1[0]/l1, d1[1]/l1)
        d2 = ((c[0]-b[0]), (c[1]-b[1])); l2 = math.hypot(*d2); d2 = (d2[0]/l2, d2[1]/l2)
        cr = d1[0]*d2[1] - d1[1]*d2[0]
        if cr < -1e-9:
            u = (d2[0]-d1[0], d2[1]-d1[1]); lu = math.hypot(*u); u = (u[0]/lu, u[1]/lu)
            out.append((b[0] + r*u[0], b[1] + r*u[1]))
    return out

PANELS = [
    # key, letter, name, qty, builder, placement
    ("A", "A", "Side", 2, side),
    ("B", "B", "Back", 1, back),
    ("C", "C", "Front panel", 1, front),
    ("D", "D", "Top rail", 1, rail),
    ("E", "E", "Bottom", 1, bottom),
]
