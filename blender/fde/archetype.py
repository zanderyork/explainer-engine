"""Shot `archetype` (scene Archetype.tsx), 389 frames, lines 14-16 of the script (61.44 s to 74.40 s).

L14 "But here's what matters for you."
L15 "Forward deployed engineer is a title. Really, it's an archetype."
L16 "Four skills. Know the business. Explain it simply. Design the system. Build it."

One amber pawn on a round plinth in a pool of light. The brass nameplate on the plinth (FORWARD DEPLOYED ENGINEER)
loses a screw, swings and drops into the dark. The pawn's lacquer turns to clear glass from the base up and shows four
glowing shapes stacked inside; they rise out and open into four objects, two by two: brass scales, a glass speech
bubble, a wireframe blueprint, brass gears with a code bracket. Each lights on its word.

Run:  blender -b -P archetype.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode] [--probe]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fde_lib as L  # noqa: E402
import city_lib as CL  # noqa: E402
from fde_lib import AMBER, PI, Vector, bake, bake_sock, bake_xform, clamp, ease, flare, lerp, spline  # noqa: E402

N = 389
# Local frame of each word: round(t * 30) - 1843, from words.json.
YOU = 41         # "you"        62.80  the plinth comes round to face us, the pawn hops and nods at the camera
FORWARD = 67     # "Forward"    63.68  the nameplate is square to the camera and readable
TITLE = 123      # "title"      65.52  the plate glints, one screw spins out, the plate swings and drops
REALLY = 147     # "Really,"    66.32  (the plate is gone)
ARCHETYPE = 168  # "archetype"  67.04  lacquer turns to glass from the base up; the camera arcs round
FOUR = 202       # "Four"       68.16  the four shapes rise out and spread two by two
BUSINESS = 259   # "business"   70.08  the scales light
EXPLAIN = 276    # "Explain"    70.64  the speech bubble lights, dot by dot
DESIGN = 322     # "Design"     72.16  the blueprint lights
BUILD = 360      # "Build"      73.44  the gears light and spin up
PULSE = 372      # after "it."  all four pulse and lines link them to the pawn

sh = L.Shot('archetype', N)
c = L.coll('stage')
PT = 0.42        # height of the plinth top
R = 0.9          # plinth radius

m_dark = CL.dark_lacquer('plinth_lacquer', '#171920', rough=0.28, coat=0.9)
m_col = CL.satin('column', '#111217', rough=0.6)
m_brass = CL.brass('brass')
m_enamel = L.pbr('enamel', (0.012, 0.011, 0.01), rough=0.45)

# ------------------------------------------------------------------ plinth, column, nameplate
turn = L.empty('turn', c)
mb = L.MB()
k = R / 0.78
prof = [(0, 0), (0.74, 0), (0.78, 0.015), (0.79, 0.05), (0.78, 0.085), (0.745, 0.10), (0.735, 0.12), (0.735, 0.30),
        (0.745, 0.32), (0.775, 0.335), (0.785, 0.37), (0.775, 0.405), (0.755, 0.42), (0, 0.42)]
mb.lathe([(r * k, z) for r, z in prof], (0, 0, 0), m_dark, segs=128)
plinth = mb.obj('plinth', c, bevel=0, parent=turn, wn=False)
mb = L.MB()
mb.torus(0.737 * k, 0.011, (0, 0, 0.125), m_brass, seg=128, sub=10)
mb.torus(0.737 * k, 0.011, (0, 0, 0.295), m_brass, seg=128, sub=10)
mb.rbox((1.2, 0.3, 0.22), (0, -(R * 0.94 - 0.15) - 0.065, 0.21), m_col, 0.04)      # the flat the plate sits on
for a in range(24):                                                                   # a ring of brass studs on top
    an = 2 * PI * a / 24
    mb.cyl(0.012, 0.006, (0.68 * k * math.cos(an), 0.68 * k * math.sin(an), PT), m_brass, segs=10)
mb.torus(0.62 * k, 0.006, (0, 0, PT + 0.001), m_brass, seg=96, sub=8)
mb.obj('plinth_trim', c, bevel=0.008, parent=turn)
mb = L.MB()
mb.lathe([(0, -0.001), (0.7, -0.001), (0.7, -0.05), (0.62, -0.09), (0.6, -0.14), (0.6, -9.0), (0, -9.0)], (0, 0, 0),
         m_col, segs=64)
mb.torus(0.605, 0.014, (0, 0, -0.2), m_brass, seg=96, sub=8)
mb.torus(0.605, 0.008, (0, 0, -0.26), m_brass, seg=96, sub=8)
mb.obj('column', c, bevel=0, wn=False)
# a far backdrop that catches a soft pool of cool light, so the stage has depth
mb = L.MB()
m_back = L.pbr('backdrop', L.col('#1A1C26'), rough=0.95, Specular_IOR_Level=0.0)
mb.quad([(-40, 12.0, -16), (40, 12.0, -16), (40, 12.0, 22), (-40, 12.0, 22)], m_back)
mb.obj('backdrop', c, bevel=0, wn=False)

PLATE_Y = -(R * 0.94) - 0.065 - 0.012   # front face of the flat, plus half the plate
PW_, PH_ = 1.12, 0.3
SX = 0.5                                # the screws sit this far left and right of the centre
g_plate = L.Glow('plate_brass', L.WARMWHITE, 1.0, base=CL.BRASS, rough=0.24, metal=1.0)
g_plate.gain.default_value = 0.0
mb = L.MB()
mb.rbox((PW_, PH_, 0.022), (-SX, 0, 0), g_plate.mat, 0.035, rot=(PI / 2, 0, 0))
mb.rframe((PW_ - 0.05, PH_ - 0.05), 0.02, 0.008, 0.004, (-SX, -0.0115, 0), m_enamel, rot=(PI / 2, 0, 0))
plate = mb.obj('nameplate', c, bevel=0.005, segs=2, loc=(SX, PLATE_Y, 0.21), parent=turn)
for body, z in (('FORWARD DEPLOYED', 0.058), ('ENGINEER', -0.066)):
    L.text('plate_' + body[:3], body, 0.094, c, m_enamel, loc=(-SX, -0.0118, z - 0.002), rot=(PI / 2, 0, 0),
           extrude=0.0012, spacing=1.06, parent=plate)
screws = []
for sgn in (-1, 1):
    mb = L.MB()
    mb.cyl(0.03, 0.012, (0, 0, 0), m_brass, segs=24, rot=(PI / 2, 0, 0), centre=True)
    mb.cyl(0.012, 0.05, (0, 0.03, 0), m_brass, segs=10, rot=(PI / 2, 0, 0), centre=True)
    mb.box((0.05, 0.004, 0.008), (0, -0.0065, 0), m_enamel)
    screws.append(mb.obj('screw%d' % sgn, c, bevel=0.003, loc=(sgn * SX, PLATE_Y - 0.017, 0.21), parent=turn))
screwL, screwR = screws
G = 30.0                       # stylised gravity, units / s^2
T_L0, T_L1 = TITLE - 1, TITLE + 5  # the left screw spins out
T_SW = TITLE + 4               # the plate starts to swing on the right screw
T_R1 = TITLE + 15              # the right screw lets go, the plate drops


def fall(f, t0):
    t = max(0.0, (f - t0) / 30.0)
    return 0.5 * G * t * t


def screw_l(f):
    u = L.ramp(f, T_L0, T_L1)
    return Vector((-SX - 0.3 * fall(f, T_L1) ** 0.5 * 0.2, PLATE_Y - 0.017 - 0.09 * u - 0.6 * max(0.0, (f - T_L1) / 30.0),
                   0.21 - fall(f, T_L1)))


bake_xform(screwL, 0, N - 1, loc=screw_l,
           rot=lambda f: (1.4 * max(0.0, (f - T_L1) / 6.0), -6 * PI * ease(f, T_L0 - 2, T_L1), 0))


def swing(f):
    return -math.radians(90) * L.spring(f, T_SW, freq=1.15, damp=3.4)


def plate_loc(f):
    return Vector((SX, PLATE_Y - 0.5 * max(0.0, (f - T_R1) / 30.0), 0.21 - fall(f, T_R1)))


bake_xform(plate, 0, N - 1, loc=plate_loc,
           rot=lambda f: (-2.2 * max(0.0, (f - T_R1) / 30.0) ** 1.3, swing(f) - 1.5 * max(0.0, (f - T_R1) / 30.0), 0))
bake_xform(screwR, 0, N - 1,
           loc=lambda f: Vector((SX, PLATE_Y - 0.017 - 0.09 * L.ramp(f, T_R1 - 8, T_R1) - 0.5 * max(0.0, (f - T_R1) / 30.0),
                                 0.21 - fall(f, T_R1 + 1))),
           rot=lambda f: (0, -5 * PI * ease(f, T_R1 - 9, T_R1), 0))

# everything that fell is hidden once it is far below
for o in [plate, screwL, screwR] + list(plate.children):
    CL.bake_hide(o, lambda f: f > T_R1 + 40, 0, N - 1)

# the turntable: the plate comes round to the camera on "you", then creeps
TH = spline([(0, -104.0), (20, -62.0), (YOU, -33.5), (FORWARD, -30.0), (110, -27.5), (150, -25.0), (N, -8.0)])
bake(turn, 'rotation_euler', lambda f: (0, 0, math.radians(TH(f))), 0, N - 1)

# ------------------------------------------------------------------ the pawn
fde = L.pawn('fde', c, loc=(0, 0, PT))
WIPE, RIM = CL.glassify(fde)
bake_sock(WIPE, lambda f: -0.2 + 1.45 * ease(f, ARCHETYPE - 1, ARCHETYPE + 17), 0, N - 1)
bake_sock(RIM, lambda f: 0.7 + 0.5 * ease(f, PULSE - 3, PULSE + 3) + 1.2 * flare(f, PULSE, 3, 12) * (f >= PULSE - 4), 0, N - 1)
CAMDIR = (math.sin(math.radians(-31)), -math.cos(math.radians(-31)))
base = Vector((0, 0, PT))
seq = CL.Seq([(YOU - 7, CL.still_fn(base)),
              (YOU + 12, CL.bounce_fn(base, YOU - 6, n=2, height=0.2, period=8, decay=0.45)),
              (PULSE - 2, CL.still_fn(base)),
              (999, CL.bounce_fn(base, PULSE - 2, n=2, height=0.16, period=8, decay=0.5))])
seq.bake(fde, 0, N - 1)


def lean(f):
    a = 0.2 * math.sin(PI * clamp((f - (YOU + 1)) / 15.0)) ** 2                      # the nod on "you"
    a += 0.24 * min(ease(f, T_SW + 4, T_SW + 14), 1 - ease(f, REALLY + 6, REALLY + 18))  # peering after the plate
    return a


L._bake_lean(fde, lean, CAMDIR, 0, N - 1)
bake_sock(fde.mat.glow, lambda f: 1.0 + 0.5 * flare(f, YOU, 3, 14), 0, N - 1)   # (not bake_glow: the light is baked below)
# its ground light, kept low: through the glass a bright pool would read as something still inside
bake(fde.light.data, 'energy', lambda f: 20.0 * (1 - ease(f, ARCHETYPE - 4, ARCHETYPE + 6)) * (1 + 0.5 * flare(f, YOU, 3, 14))
     + 4.0 * ease(f, FOUR + 20, FOUR + 40) + (6.0 * ease(f, PULSE - 3, PULSE + 3) + 14.0 * flare(f, PULSE, 3, 12)) * (f >= PULSE - 4), 0, N - 1)

# ------------------------------------------------------------------ the four objects
COLS, ROWS = (-0.76, 0.76), (3.0, 1.98)
OSCALE = (1.05, 1.05, 0.92, 1.03)
TARGET = [Vector((COLS[0], 0, ROWS[0])), Vector((COLS[1], 0, ROWS[0])), Vector((COLS[0], 0, ROWS[1])),
          Vector((COLS[1], 0, ROWS[1]))]
STACK = [0.835, 0.47, 0.285, 0.105]
WORD = [BUSINESS, EXPLAIN, DESIGN, BUILD]
T0 = [FOUR + 3 * i for i in range(4)]
FLY = 27
S = [L.empty('s%d' % (i + 1), c) for i in range(4)]


def level(i):
    w = WORD[i]
    return lambda f: 0.05 + 0.95 * ease(f, w - 1, w + 3) + 0.8 * flare(f, w, 2, 7) * (f >= w - 2) + 0.9 * flare(f, PULSE, 3, 10)


def glow(name, color, strength, i, **kw):
    g = L.emissive(name, color, strength, **kw)
    bake_sock(g.gain, level(i), 0, N - 1)
    return g


def scales(par):
    i = 0
    g_gold = glow('ingot', CL.GOLD, 2.2, i, base=(0.5, 0.36, 0.1), rough=0.25, metal=1.0)
    g_jewel = glow('jewel', AMBER, 5.0, i, base=(0.3, 0.15, 0.02), rough=0.1)
    mb = L.MB()
    mb.lathe([(0, -0.30), (0.15, -0.30), (0.162, -0.292), (0.162, -0.276), (0.13, -0.262), (0.06, -0.25), (0.03, -0.232),
              (0.022, -0.2), (0.016, -0.17), (0.016, 0.02), (0.026, 0.035), (0.026, 0.05), (0.016, 0.065), (0.016, 0.2),
              (0.0, 0.2)], (0, 0, 0), m_brass, segs=40)
    a = -0.13
    mb.box((0.56, 0.024, 0.03), (0, 0, 0.19), m_brass, rot=(0, a, 0))
    mb.cyl(0.03, 0.04, (0, 0, 0.19), m_brass, segs=20, rot=(PI / 2, 0, 0), centre=True)
    for s in (-1, 1):
        e = Vector((s * 0.27 * math.cos(a), 0, 0.19 - s * 0.27 * math.sin(a)))
        mb.torus(0.014, 0.004, (e.x, 0, e.z - 0.012), m_brass, rot=(PI / 2, 0, 0), seg=16, sub=6)
        zp = e.z - 0.3
        mb.lathe([(0, 0), (0.085, 0.003), (0.112, 0.026), (0.118, 0.034), (0.112, 0.037), (0.086, 0.013), (0, 0.009)],
                 (e.x, 0, zp), m_brass, segs=36)
        for j in range(3):
            an = 2 * PI * j / 3 + PI / 2
            CL.tube(mb, (e.x, 0, e.z - 0.024), (e.x + 0.108 * math.cos(an), 0.108 * math.sin(an), zp + 0.034), 0.0035,
                    m_brass, segs=6)
        if s < 0:
            for dx, dz in ((-0.034, 0.02), (0.034, 0.02), (0.0, 0.043)):
                mb.box((0.062, 0.034, 0.02), (e.x + dx, 0, zp + dz), g_gold.mat)
        else:
            for j in range(3):
                mb.cyl(0.032, 0.011, (e.x + 0.006 * j, 0.004 * j, zp + 0.012 + 0.012 * j), m_brass, segs=20)
    mb.obj('scales', c, bevel=0.003, parent=par)
    mb = L.MB()
    CL.flat(mb.lathe([(0, 0.2), (0.03, 0.235), (0, 0.275)], (0, 0, 0), g_jewel.mat, segs=6))
    mb.obj('scales_jewel', c, bevel=0, parent=par, wn=False)


def bubble(par):
    i = 1
    m_gl = L.glass('bubble_glass', (0.82, 0.9, 1.0), rough=0.04, thin=True)
    CL.rim_glow(m_gl, (0.55, 0.75, 1.0), 0.5, 2.0)
    mb = L.MB()
    mb.rbox((0.66, 0.44, 0.16), (0, 0, 0.03), m_gl, 0.15, rot=(PI / 2, 0, 0))
    mb.prism([(-0.21, -0.17), (-0.05, -0.17), (-0.25, -0.34)], 0.12, (0, 0, 0.03), m_gl)
    mb.obj('bubble', c, bevel=0.035, segs=4, parent=par)
    mb = L.MB()
    mb.rframe((0.7, 0.48), 0.17, 0.018, 0.03, (0, 0, 0.03), m_brass, rot=(PI / 2, 0, 0))
    mb.obj('bubble_rim', c, bevel=0.006, parent=par)
    for j in range(3):
        g = L.emissive('dot%d' % j, AMBER, 5.0, base=(0.25, 0.14, 0.03), rough=0.2)
        w = EXPLAIN + 4 * j
        bake_sock(g.gain, lambda f, w=w, j=j: 0.05 + 0.95 * ease(f, w - 1, w + 2) + 0.9 * flare(f, w, 2, 6) * (f >= w - 2)
                  + 0.25 * (f > w + 8) * (0.5 + 0.5 * math.sin((f - w) * 0.22 - j * 1.2)) + 0.9 * flare(f, PULSE, 3, 10),
                  0, N - 1)
        mb = L.MB()
        mb.sphere(0.052, (0, 0, 0), g.mat, sub=3)
        o = mb.obj('dot%d' % j, c, bevel=0, parent=par, loc=((j - 1) * 0.17, 0, 0.03), wn=False)
        bake_xform(o, 0, N - 1, loc=lambda f, w=w, j=j: ((j - 1) * 0.17, 0, 0.03 + 0.05 * flare(f, w, 3, 5) * (f >= w - 3)))


def blueprint(par):
    i = 2
    g_line = glow('bp_line', L.col('#7FB0FF'), 3.2, i)
    g_node = glow('bp_node', AMBER, 4.5, i, base=(0.25, 0.14, 0.03))
    spin = L.empty('bp_spin', c, parent=par, rot=(0.42, 0.0, 0.0))
    h = 0.18
    V = [Vector((x, y, z)) for x in (-h, h) for y in (-h, h) for z in (-h, h)]
    mb = L.MB()
    for a in range(8):
        for b in range(a + 1, 8):
            if abs((V[a] - V[b]).length - 2 * h) < 1e-6:
                CL.tube(mb, V[a], V[b], 0.0075, g_line.mat, segs=8)
        CL.tube(mb, V[a], (0, 0, 0), 0.004, g_line.mat, segs=6)
    for sat in (Vector((0.36, 0, 0.1)), Vector((-0.3, 0.2, 0.16))):
        CL.tube(mb, sat, min(V, key=lambda v: (v - sat).length), 0.005, g_line.mat, segs=6)
    cube = mb.obj('bp_cube', c, bevel=0, parent=spin, wn=False)
    mb = L.MB()
    for v in V:
        mb.sphere(0.03, v, g_node.mat, sub=2)
    mb.sphere(0.048, (0, 0, 0), g_node.mat, sub=2)
    for sat in (Vector((0.36, 0, 0.1)), Vector((-0.3, 0.2, 0.16))):
        mb.sphere(0.036, sat, g_node.mat, sub=2)
    nodes = mb.obj('bp_nodes', c, bevel=0, parent=spin, wn=False)
    for o in (cube, nodes):
        bake(o, 'rotation_euler', lambda f: (0, 0, 0.6 + 0.022 * f + 0.5 * ease(f, DESIGN - 2, DESIGN + 14)), 0, N - 1)
    # a drafting ring behind it, with ticks
    mb = L.MB()
    mb.torus(0.345, 0.004, (0, 0.05, 0), g_line.mat, rot=(PI / 2, 0, 0), seg=72, sub=6)
    for t in range(24):
        an = 2 * PI * t / 24
        r0 = 0.345 - (0.04 if t % 6 == 0 else 0.02)
        CL.tube(mb, (r0 * math.cos(an), 0.05, r0 * math.sin(an)), (0.345 * math.cos(an), 0.05, 0.345 * math.sin(an)),
                0.003, g_line.mat, segs=5)
    mb.obj('bp_ring', c, bevel=0, parent=par, wn=False)


def gears(par):
    i = 3
    g_code = glow('code', AMBER, 4.2, i, base=(0.3, 0.17, 0.03), rough=0.25)
    m_bore = L.pbr('bore', (0.01, 0.01, 0.012), rough=0.4)
    al = math.radians(38)
    ca = Vector((-0.11, 0.02, 0.05))
    cb = ca + Vector((0.283 * math.cos(al), 0, 0.283 * math.sin(al)))
    out = []
    for name, n, rr, rt, cen, dep in (('gearA', 10, 0.148, 0.2, ca, 0.085), ('gearB', 6, 0.08, 0.132, cb, 0.07)):
        mb = L.MB()
        mb.prism(CL.gear_pts(n, rr, rt), dep, (0, 0, 0), m_brass, smooth_=False)
        mb.torus(rr * 0.72, 0.012, (0, -dep / 2, 0), m_brass, rot=(PI / 2, 0, 0), seg=40, sub=8)
        mb.cyl(rr * 0.42, dep + 0.03, (0, 0, 0), m_brass, segs=28, rot=(PI / 2, 0, 0), centre=True)
        mb.cyl(rr * 0.2, dep + 0.036, (0, 0, 0), m_bore, segs=6, rot=(PI / 2, 0, 0), centre=True)
        for h_ in range(5 if n > 6 else 3):
            an = 2 * PI * h_ / (5 if n > 6 else 3)
            mb.cyl(rr * 0.13, dep + 0.004, (rr * 0.6 * math.cos(an), 0, rr * 0.6 * math.sin(an)), m_bore, segs=16,
                   rot=(PI / 2, 0, 0), centre=True)
        out.append(mb.obj(name, c, bevel=0.006, segs=2, loc=cen, parent=par, angle=30))

    def om(f):  # the turn of the big gear, radians
        return 0.012 * f + 1.6 * ease(f, BUILD - 2, BUILD + 26) + 0.9 * ease(f, PULSE - 2, PULSE + 14)

    bake(out[0], 'rotation_euler', lambda f: (0, -al + om(f), 0), 0, N - 1)
    bake(out[1], 'rotation_euler', lambda f: (0, (PI / 6 - al - PI) - om(f) * 10 / 6, 0), 0, N - 1)
    L.text('code', '</>', 0.3, c, g_code.mat, loc=(0.08, -0.09, -0.15), rot=(PI / 2, 0, 0), font=L.FONT_MONO,
           extrude=0.022, bevel=0.004, spacing=0.92, parent=par)


scales(S[0])
bubble(S[1])
blueprint(S[2])
gears(S[3])

# the seeds: what the four are while they are still inside the pawn
g_seed = L.emissive('seed', AMBER, 2.4, base=(0.3, 0.18, 0.05), rough=0.2)
CL.facet_glow(g_seed, lo=0.45, power=1.2)
SEEDS = []
for i in range(4):
    mb = L.MB()
    r = (0.1, 0.06, 0.075, 0.085)[i]
    if i == 0:
        CL.flat(mb.sphere(r, (0, 0, 0), g_seed.mat, sub=1))
    elif i == 1:
        CL.flat(mb.lathe([(0, -r * 1.3), (r, 0), (0, r * 1.3)], (0, 0, 0), g_seed.mat, segs=4))
    elif i == 2:
        mb.box((r * 1.5, r * 1.5, r * 1.5), (0, 0, 0), g_seed.mat, rot=(0.5, 0.4, 0.3))
    else:
        CL.flat(mb.cyl(r * 1.3, r * 1.5, (0, 0, -r * 0.6), g_seed.mat, segs=3, r2=0.001))
    SEEDS.append(mb.obj('seed%d' % i, c, bevel=0.004, segs=1, wn=False, angle=20))


def obj_pos(i):
    p0 = Vector((0, 0, PT + STACK[i]))
    p1 = Vector((TARGET[i].x * 0.15, 0, max(2.25, TARGET[i].z - 0.1)))
    p2 = TARGET[i]

    def fn(f):
        bob = Vector((0, 0, 0.014 * math.sin(f * 0.09 + i * 1.7)))
        if f <= T0[i]:
            return p0 + bob * 0.5
        u = L.smoother(L.ramp(f, T0[i], T0[i] + FLY))
        return (1 - u) ** 2 * p0 + 2 * u * (1 - u) * p1 + u * u * p2 + bob
    return fn


POS = [obj_pos(i) for i in range(4)]
for i in range(4):
    lv = level(i)
    bake_xform(S[i], 0, N - 1, loc=POS[i],
               rot=lambda f, i=i: (0, 0, (0.0 if i == 2 else 0.2) * math.sin(f * 0.05 + i * 2.1)),
               scale=lambda f, i=i, lv=lv: max(0.001, OSCALE[i] * (0.2 + 0.8 * L.spring(f, T0[i] + 10, freq=0.8, damp=6.0))
                                               * ease(f, T0[i] + 6, T0[i] + 14)
                                               * (1 + 0.07 * flare(f, WORD[i], 2, 6) * (f >= WORD[i] - 2) + 0.07 * flare(f, PULSE, 3, 8))))
    bake_xform(SEEDS[i], 0, N - 1, loc=POS[i], rot=lambda f, i=i: (0.02 * f + i, 0.013 * f, 0.03 * f + i),
               scale=lambda f, i=i: max(0.001, 1 - ease(f, T0[i] + 7, T0[i] + 16)))
bake_sock(g_seed.gain, lambda f: 0.25 + 0.75 * ease(f, ARCHETYPE - 2, ARCHETYPE + 16), 0, N - 1)

# thin amber lines from the pawn to the four
g_link = L.emissive('link', AMBER, 5.0)
bake_sock(g_link.gain, lambda f: 0.7 + 0.8 * flare(f, PULSE, 3, 12), 0, N - 1)
HEADTOP = Vector((0, 0, PT + 1.01))
FORK = Vector((0, 0, 2.5))


def link(a, b, f0, f1, name):
    a, b = Vector(a), Vector(b)
    d = b - a
    mbq = L.MB()
    CL.tube(mbq, (0, 0, 0), (0, 0, 1), 0.0065, g_link.mat, segs=8)
    o = mbq.obj(name, c, bevel=0, loc=a, wn=False)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    bake(o, 'scale', lambda f: (1, 1, max(0.0005, d.length * ease(f, f0, f1))), 0, N - 1)
    CL.bake_hide(o, lambda f: f < f0, 0, N - 1)


link(HEADTOP, FORK, BUILD + 4, BUILD + 10, 'trunk')
for i in range(4):
    a = FORK if i < 2 else Vector((0, 0, 1.62))
    end = TARGET[i] + (a - TARGET[i]).normalized() * 0.42
    link(a, end, BUILD + (9 if i < 2 else 6), BUILD + (16 if i < 2 else 13), 'link%d' % i)

# ------------------------------------------------------------------ light
rig = L.lighting(c, target=(0, 0, 0.9), size=3.4, key=0.6, rim=1.3, fill=1.6)
L.light('pool', 'SPOT', c, (-1.3, -2.4, 6.6), 2600.0, L.WARMWHITE, size=0.35, target=(0, 0, 0.5),
        spot=(math.radians(25), 0.55))
card = L.light('card', 'AREA', c, (0.5, -6.5, 5.5), 0.0, L.col('#FFE9CF'), size=5.0, target=(0, 0, 2.2), shadow=False)
bake(card.data, 'energy', lambda f: 900.0 * ease(f, FOUR, FOUR + 30) * (0.4 + 0.6 * ease(f, BUILD + 6, PULSE + 4)), 0, N - 1)
rim2 = L.light('obj_rim', 'AREA', c, (2.5, 4.0, 4.2), 0.0, L.BLUE, size=2.5, target=(0, 0, 2.4))
bake(rim2.data, 'energy', lambda f: 900.0 * ease(f, FOUR, FOUR + 30), 0, N - 1)
L.light('backwash', 'SPOT', c, (0.0, -9.0, 5.0), 7500.0, L.col('#6F82C8'), size=1.0, target=(0.0, 12.0, 1.3),
        spot=(math.radians(11.5), 1.0), shadow=False)
# the brass plate is a mirror: it needs something to reflect, low in front of it
plate_card = L.light('plate_card', 'AREA', c, (0, 0, 0), 0.0, L.col('#FFE2B8'), size=3.6, shadow=False)
pc_pos = Vector((math.sin(math.radians(-28)) * 5.6, -math.cos(math.radians(-28)) * 5.6, -0.75))
plate_card.location = pc_pos
plate_card.rotation_euler = L.look_quat(pc_pos, (0, 0, 0.2)).to_euler()
bake(plate_card.data, 'energy', lambda f: 60.0 * ease(f, 10, YOU) * (1 - ease(f, T_R1 - 3, T_R1 + 5)), 0, N - 1)
glint = L.light('glint', 'AREA', c, (0, 0, 0), 0.0, L.WARMWHITE, size=0.5, size_y=2.2)
gx = lambda f: lerp(-2.6, 1.8, L.ramp(f, TITLE - 12, TITLE + 2))  # noqa: E731
az_g = math.radians(-28)


def glint_pos(f):
    cdir = Vector((math.sin(az_g), -math.cos(az_g), 0))
    side = Vector((math.cos(az_g), math.sin(az_g), 0))
    return cdir * 3.6 + side * gx(f) + Vector((0, 0, -0.45))


bake(glint, 'location', glint_pos, 0, N - 1)
bake(glint, 'rotation_euler', lambda f: tuple(L.look_quat(glint_pos(f), (0, 0, 0.25)).to_euler()), 0, N - 1)
bake(glint.data, 'energy', lambda f: 110.0 * min(L.ramp(f, TITLE - 13, TITLE - 9), 1 - L.ramp(f, TITLE + 1, TITLE + 5)), 0, N - 1)
for i in range(4):
    t = TARGET[i]
    sp = L.light('spot%d' % i, 'SPOT', c, (t.x * 1.5, -4.6, t.z + 1.6), 0.0, L.col('#FFE2B8'), size=0.25, target=t,
                 spot=(math.radians(13), 0.6))
    lv = level(i)
    bake(sp.data, 'energy', lambda f, lv=lv: 1500.0 * max(0.0, lv(f) - 0.05), 0, N - 1)

# ------------------------------------------------------------------ camera
AZ = spline([(-10, -42.0), (YOU, -32.0), (FORWARD, -29.5), (110, -27.0), (150, -24.5), (ARCHETYPE, -22.5), (200, -11.0),
             (236, -2.0), (300, 1.0), (N, 4.0)])
EL = spline([(-10, 14.5), (YOU, 12.5), (FORWARD, 12.0), (110, 11.0), (ARCHETYPE, 10.2), (236, 9.0), (N, 8.6)])
DI = spline([(-10, 14.2), (YOU, 11.4), (FORWARD, 10.1), (110, 8.85), (150, 8.6), (ARCHETYPE, 8.75), (200, 11.2),
             (236, 13.5), (300, 13.75), (N, 13.5)])
LZ = spline([(-10, 0.98), (YOU, 0.9), (FORWARD, 0.84), (110, 0.74), (150, 0.74), (ARCHETYPE, 0.8), (200, 1.38),
             (236, 1.88), (300, 1.91), (N, 1.92)])
FS = spline([(-10, 8.0), (YOU, 11.0), (FORWARD, 22.0), (150, 22.0), (200, 11.0), (236, 9.0), (N, 9.0)])
FOC = spline([(-10, 0.0), (YOU, 0.25), (FORWARD, 0.55), (150, 0.55), (ARCHETYPE + 10, 0.1), (200, 0.0), (N, 0.0)])


def cam_fn(f):
    az, el, d, lz = math.radians(AZ(f)), math.radians(EL(f)), DI(f), LZ(f)
    look = Vector((0, 0, lz))
    v = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    return dict(pos=look + v * d, look=look, lens=85, fstop=max(2.8, FS(f)), focus=d - FOC(f), rise=145)


cam = L.camera('cam', c)
L.bake_cam(cam, cam_fn, 0, N - 1)
sh.segment(0, N - 1, cam, [c])
sh.marker('fde', fde.head)
for i in range(4):
    sh.marker('s%d' % (i + 1), S[i], T0[i] + 8, N - 1)

sh.setup()
L.atmosphere(sh.sc, mist=(30.0, 30.0))
sh.sc.eevee.ray_tracing_options.resolution_scale = '1'
sh.sc.eevee.ray_tracing_options.screen_trace_quality = 1.0   # the glass pawn shows half-res refraction as blocks
L.compositor(sh.sc)

if CL.want_probe(sh):
    CL.probe(sh, {'head': fde.head, 'top': (0, 0, PT + 1.0), 'base': (0, 0, 0), 'plateL': lambda f: turn.matrix_world @ Vector((-PW_ / 2, PLATE_Y, 0.21)),
                  'plateR': lambda f: turn.matrix_world @ Vector((PW_ / 2, PLATE_Y, 0.21)), 's1': S[0], 's2': S[1], 's3': S[2],
                  's4': S[3]}, [0, 41, 67, 110, 123, 150, 168, 185, 202, 220, 240, 300, 388])
else:
    sh.render()
