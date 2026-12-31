"""Shot `internal` (scene Internal.tsx), 199 frames, line 12 of the script (49.36 s to 56.00 s).

L12 "Big companies grow their own. Engineers who move from team to team, turning what people need into what gets
built."

A doll's-house cutaway of one company: three floors by two rooms, six teams of ivory pawns, all dim. One amber pawn
grows out of the ground floor, hops through every room (two lifts), and in each room the team leans to it and a small
glowing shape (what they need) rises. An amber line follows its route. The shapes gather at the middle of the house,
click into one hub, pipes run to every room, and the house lights up.

Run:  blender -b -P internal.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode] [--probe]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fde_lib as L  # noqa: E402
import city_lib as CL  # noqa: E402
from fde_lib import AMBER, PI, Vector, bake, bake_sock, bake_xform, clamp, ease, flare, lerp, spline  # noqa: E402

N = 199
# Local frame of each word: round(t * 30) - 1481, from words.json.
OWN = 33      # "own"    50.48  the amber pawn grows out of the ground floor
TEAM = 89     # "team"   52.32  it is on the first lift, half the house visited (overlay TEAM TO TEAM)
NEED = 146    # "need"   54.24  the six shapes start for the middle of the house
BUILT = 182   # "built"  55.44  they click into one hub; pipes, lights, everyone bounces (overlay ONE ARCHITECTURE)

sh = L.Shot('internal', N)
c = L.coll('hq')
CL.board(c)
rnd = random.Random(7)

RW, RH, RD, ST, WT = 2.6, 1.72, 2.1, 0.12, 0.12
Z0 = 0.14
ZF = [Z0 + k * (RH + ST) for k in range(3)]          # floor heights
XR = WT / 2 + RW                                     # inner face of the outer walls
CX = WT / 2 + RW / 2                                 # room centre |x|
TOP = ZF[2] + RH + ST
YP = 0.42                                            # the lane the amber pawn uses, near the open front
LX = XR - 0.4                                        # lift centre |x|
DOOR_D, DOOR_H = 0.84, 1.46
PS = 1.12                                            # pawns a little over scale, so the amber one reads at reel size

m_shell = CL.dark_lacquer('shell', '#1C2029', rough=0.3, coat=0.7)
m_cut = CL.satin('cut', '#565C6C', rough=0.45)       # the sawn faces of the cutaway
m_floor = CL.satin('floor', '#2B2D36', rough=0.5)
m_metal = L.brushed_metal('metal', L.col('#8A91A0'))
m_brass = CL.brass('brass')
m_dark = CL.dark_lacquer('dark', '#101116', rough=0.35)
WALLS = {(0, -1): '#3B3226', (0, 1): '#23343A', (1, 1): '#262F45', (1, -1): '#2C3A2E', (2, -1): '#3F2A2C', (2, 1): '#332B40'}
ROOMS = [(0, -1), (0, 1), (1, 1), (1, -1), (2, -1), (2, 1)]   # in the order they are visited


# ------------------------------------------------------------------ the house
def house():
    mb = L.MB()
    W = 2 * XR + 2 * WT
    mb.rbox((W + 0.24, RD + WT + 0.3, Z0), (0, (RD + WT) / 2, Z0 / 2), m_cut, 0.06)            # foundation
    for sx in (-1, 1):                                                                        # outer walls
        mb.box((WT, RD + WT, TOP - Z0), (sx * (XR + WT / 2), (RD + WT) / 2, (TOP + Z0) / 2), m_shell)
        mb.box((WT - 0.02, 0.012, TOP - Z0 - 0.02), (sx * (XR + WT / 2), -0.004, (TOP + Z0) / 2), m_cut)
    mb.box((W, WT, TOP - Z0), (0, RD + WT / 2, (TOP + Z0) / 2), m_shell)                       # back wall
    for k in range(3):
        zc = ZF[k] + RH / 2
        # centre wall, with a doorway at the front
        mb.box((WT, RD - DOOR_D, RH), (0, DOOR_D + (RD - DOOR_D) / 2, zc), m_shell)
        mb.box((WT, DOOR_D, RH - DOOR_H), (0, DOOR_D / 2, ZF[k] + DOOR_H + (RH - DOOR_H) / 2), m_shell)
        mb.box((WT - 0.02, 0.012, RH - DOOR_H - 0.02), (0, -0.004, ZF[k] + DOOR_H + (RH - DOOR_H) / 2), m_cut)
        mb.box((WT + 0.04, DOOR_D, 0.035), (0, DOOR_D / 2, ZF[k] + DOOR_H), m_metal)              # lintel
        mb.box((WT + 0.04, 0.035, DOOR_H), (0, DOOR_D, ZF[k] + DOOR_H / 2), m_metal)             # and jamb
        for sx in (-1, 1):
            mwall = CL.satin('wall_%d_%d' % (k, sx), WALLS[(k, sx)], rough=0.6)
            mb.box((RW, 0.02, RH), (sx * CX, RD - 0.008, zc), mwall)                             # coloured back wall
            mb.box((RW, 0.03, 0.09), (sx * CX, RD - 0.02, ZF[k] + 0.045), m_cut)                 # skirting
            mb.box((RW, RD, 0.012), (sx * CX, RD / 2, ZF[k] + 0.004), m_floor)                   # floor finish
    # slabs: the upper ones leave a notch for a lift
    for k in (1, 2, 3):
        zt = ZF[k] if k < 3 else TOP
        zc = zt - ST / 2
        side = {1: 1, 2: -1}.get(k)
        if side is None:
            mb.box((W, RD + WT, ST), (0, (RD + WT) / 2, zc), m_shell)
            mb.box((W - 0.02, 0.012, ST - 0.03), (0, -0.004, zc), m_cut)
        else:
            mb.box((W, RD + WT - DOOR_D, ST), (0, DOOR_D + (RD + WT - DOOR_D) / 2, zc), m_shell)
            x_in = side * (LX - 0.4)
            x_far = -side * (XR + WT)
            mb.box((abs(x_in - x_far), DOOR_D, ST), ((x_in + x_far) / 2, DOOR_D / 2, zc), m_shell)
            mb.box((abs(x_in - x_far) - 0.02, 0.012, ST - 0.03), ((x_in + x_far) / 2, -0.004, zc), m_cut)
    mb.box((W - 0.2, 0.012, 0.012), (0, -0.008, TOP - ST / 2), m_brass)
    # roof: parapet, a plant room, a tank
    mb.rframe((W, RD + WT), 0.04, 0.1, 0.16, (0, (RD + WT) / 2, TOP + 0.08), m_shell)
    mb.rbox((1.1, 0.9, 0.2), (-2.0, 1.3, TOP + 0.1), m_cut, 0.05)
    mb.cyl(0.22, 0.24, (2.1, 1.4, TOP + 0.1), m_shell, segs=24)
    mb.cyl(0.24, 0.02, (2.1, 1.4, TOP + 0.34), m_metal, segs=24)
    mb.cyl(0.015, 0.5, (2.55, 1.7, TOP), m_metal, segs=8)
    mb.obj('house', c, bevel=0.012)


house()


# ------------------------------------------------------------------ furniture, one team per room
ROOM_GLOW = {}   # (floor, side) -> list of Glows that come up when the house lights
EXTRA = {}


def rg(key, name, color, strength, dim=0.1, **kw):
    g = L.emissive(name, color, strength, **kw)
    g.dim = dim
    ROOM_GLOW.setdefault(key, []).append(g)
    return g


def lamp(mb, key, ox, oz):
    g = rg(key, 'lamp_%d_%d' % key, L.col('#FFD9A0'), 5.0, dim=0.05)
    mb.rbox((1.1, 0.26, 0.03), (ox, 1.0, oz + RH - 0.03), g.mat, 0.06)
    mb.rframe((1.16, 0.32), 0.08, 0.03, 0.05, (ox, 1.0, oz + RH - 0.03), m_metal)


def warehouse(key, ox, oz):
    mb = L.MB()
    lamp(mb, key, ox, oz)
    m_card = CL.satin('cardboard', '#8D6B45', rough=0.7)
    m_tape = CL.satin('tape', '#C9A56B', rough=0.5)
    x0, x1 = ox - 1.2, ox - 0.05
    for x in (x0, x1):
        for y in (1.66, 2.0):
            mb.box((0.04, 0.04, 1.36), (x, y, oz + 0.68), m_metal)
    for z in (0.3, 0.72, 1.14):
        mb.box((x1 - x0 + 0.06, 0.4, 0.03), ((x0 + x1) / 2, 1.83, oz + z), m_metal)
        x = x0 + 0.08
        while x < x1 - 0.2:
            w, h = rnd.uniform(0.2, 0.32), rnd.uniform(0.18, 0.32)
            mb.box((w, 0.28, h), (x + w / 2, 1.83, oz + z + 0.015 + h / 2), m_card)
            mb.box((0.05, 0.285, h + 0.004), (x + w / 2, 1.83, oz + z + 0.015 + h / 2), m_tape)
            x += w + rnd.uniform(0.03, 0.1)
    px = ox + 0.8                                                # a pallet of boxes
    for i in range(4):
        mb.box((0.72, 0.09, 0.03), (px, 1.42 + 0.17 * i, oz + 0.075), m_card)
    for i in (-1, 1):
        mb.box((0.06, 0.6, 0.06), (px + i * 0.3, 1.675, oz + 0.03), m_card)
    for (dx, dy, dz, s) in ((-0.17, -0.1, 0, 0.32), (0.18, -0.08, 0, 0.3), (0.0, 0.2, 0, 0.34), (0.02, -0.05, 0.32, 0.3)):
        mb.box((s, s, s * 0.9), (px + dx, 1.67 + dy, oz + 0.09 + dz + s * 0.45), m_card, rot=(0, 0, rnd.uniform(-0.2, 0.2)))
    mb.obj('warehouse', c, bevel=0.008)
    return [(ox - 0.35, 1.2), (ox + 0.2, 1.05)]


def operations(key, ox, oz):
    mb = L.MB()
    lamp(mb, key, ox, oz)
    m_belt = L.pbr('belt', (0.02, 0.02, 0.024), rough=0.7)
    g_ok = rg(key, 'ops_lamp', L.GREEN, 5.0, dim=0.0)
    x0, x1, y, z = ox - 1.15, ox + 0.75, 1.72, 0.5
    mb.box((x1 - x0, 0.42, 0.05), ((x0 + x1) / 2, y, oz + z), m_belt)
    for sy in (-1, 1):
        mb.box((x1 - x0 + 0.06, 0.035, 0.1), ((x0 + x1) / 2, y + sy * 0.225, oz + z), m_metal)
    for x in (x0 + 0.12, (x0 + x1) / 2, x1 - 0.12):
        for sy in (-1, 1):
            mb.box((0.05, 0.05, z - 0.04), (x, y + sy * 0.19, oz + (z - 0.04) / 2), m_metal)
    for i in range(12):
        mb.cyl(0.03, 0.44, (x0 + 0.08 + i * (x1 - x0 - 0.16) / 11, y, oz + z - 0.01), m_metal, segs=10, rot=(PI / 2, 0, 0),
               centre=True)
    mb.box((0.07, 0.07, 1.0), (x1 + 0.2, 1.9, oz + 0.5), m_metal)                      # a signal post
    mb.cyl(0.06, 0.1, (x1 + 0.2, 1.9, oz + 1.0), g_ok.mat, segs=16)
    mb.cyl(0.07, 0.02, (x1 + 0.2, 1.9, oz + 1.1), m_metal, segs=16)
    mb.obj('operations', c, bevel=0.008)
    m_card = CL.satin('parcel', '#7C6247', rough=0.7)
    for i in range(3):                                                                 # parcels ride the belt
        mbp = L.MB()
        s = (0.26, 0.22, 0.3)[i]
        mbp.box((s, 0.26, s * 0.8), (0, 0, s * 0.4), m_card)
        mbp.box((0.05, 0.265, s * 0.8 + 0.004), (0, 0, s * 0.4), CL.satin('ptape', '#C9A56B'))
        o = mbp.obj('parcel%d' % i, c, bevel=0.008)
        bake(o, 'location', lambda f, i=i: (x0 + 0.25 + 0.6 * i + 0.0026 * f, y, oz + z + 0.025), 0, N - 1)
    return [(ox - 0.5, 1.12), (ox + 0.3, 1.2)]


def support(key, ox, oz):
    mb = L.MB()
    lamp(mb, key, ox, oz)
    g_scr = rg(key, 'screen', L.col('#6FA0FF'), 2.6, dim=0.22, base=(0.01, 0.012, 0.02), rough=0.15)
    m_desk = CL.dark_lacquer('desk', '#2A2D38', rough=0.35)
    for dx in (-0.62, 0.5):
        x = ox + dx
        mb.rbox((0.82, 0.42, 0.04), (x, 1.78, oz + 0.56), m_desk, 0.04)
        for sx in (-1, 1):
            mb.box((0.04, 0.36, 0.54), (x + sx * 0.36, 1.78, oz + 0.27), m_metal)
        mb.rbox((0.5, 0.03, 0.32), (x, 1.86, oz + 0.86), m_dark, 0.01)                 # a monitor
        mb.box((0.45, 0.01, 0.27), (x, 1.842, oz + 0.86), g_scr.mat)
        mb.box((0.05, 0.03, 0.14), (x, 1.88, oz + 0.65), m_metal)
        mb.rbox((0.2, 0.12, 0.015), (x, 1.87, oz + 0.587), m_metal, 0.03)
        mb.rbox((0.34, 0.11, 0.015), (x, 1.66, oz + 0.588), m_dark, 0.02)              # a keyboard
    mb.obj('support', c, bevel=0.007)
    return [(ox - 0.62, 1.32), (ox + 0.5, 1.32)]


def headset(pw):
    mb = L.MB()
    z = L.PAWN_HEAD_Z
    mb.torus(0.172, 0.014, (0, 0, z), m_dark, rot=(PI / 2, 0, 0), seg=28, sub=8, arc=(0, PI))
    for sx in (-1, 1):
        mb.cyl(0.05, 0.035, (sx * 0.178, 0, z), m_dark, segs=16, rot=(0, PI / 2, 0), centre=True)
    CL.tube(mb, (-0.185, -0.01, z - 0.02), (-0.13, -0.15, z - 0.07), 0.007, m_dark, segs=6)
    mb.sphere(0.018, (-0.13, -0.15, z - 0.07), m_dark, sub=1)
    mb.obj(pw.name + '_headset', c, bevel=0.004, parent=pw.tilt)


def finance(key, ox, oz):
    mb = L.MB()
    lamp(mb, key, ox, oz)
    m_safe = CL.dark_lacquer('safe', '#2A3040', rough=0.3, coat=0.8)
    x = ox - 0.72
    mb.rbox((0.78, 0.58, 0.92), (x, 1.74, oz + 0.5), m_safe, 0.06)
    mb.rbox((0.62, 0.03, 0.76), (x, 1.44, oz + 0.5), m_metal, 0.04, rot=(PI / 2, 0, 0))
    mb.cyl(0.1, 0.04, (x - 0.08, 1.42, oz + 0.54), m_brass, segs=28, rot=(PI / 2, 0, 0), centre=True)
    mb.cyl(0.04, 0.07, (x - 0.08, 1.41, oz + 0.54), m_dark, segs=20, rot=(PI / 2, 0, 0), centre=True)
    mb.box((0.03, 0.05, 0.3), (x + 0.2, 1.41, oz + 0.54), m_brass)
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.cyl(0.04, 0.05, (x + sx * 0.3, 1.74 + sy * 0.2, oz), m_metal, segs=12)
        mb.cyl(0.025, 0.05, (x + 0.38, 1.46, oz + 0.5 + sx * 0.28), m_brass, segs=10, rot=(PI / 2, 0, 0), centre=True)
    # a table of ledgers
    tx = ox + 0.52
    mb.rbox((0.9, 0.46, 0.04), (tx, 1.76, oz + 0.5), CL.dark_lacquer('ftable', '#34291F', rough=0.4), 0.04)
    for sx in (-1, 1):
        mb.box((0.05, 0.4, 0.48), (tx + sx * 0.38, 1.76, oz + 0.24), m_metal)
    cols = ['#6B2E2E', '#2E4A6B', '#2F5A44', '#6B552E', '#4A2E6B']
    zz = oz + 0.52
    for i in range(5):
        h = rnd.uniform(0.045, 0.07)
        mc = CL.satin('ledger%d' % i, cols[i], rough=0.5)
        r = rnd.uniform(-0.15, 0.15)
        mb.box((0.34, 0.26, h), (tx - 0.18, 1.76, zz + h / 2), mc, rot=(0, 0, r))
        mb.box((0.32, 0.262, h - 0.016), (tx - 0.172, 1.758, zz + h / 2), CL.satin('pages', '#D9D0BC'), rot=(0, 0, r))
        zz += h
    for i in range(3):                                           # three stood upright, and a stack of coins
        mb.box((0.06, 0.26, 0.34), (tx + 0.12 + 0.075 * i, 1.8, oz + 0.69), CL.satin('ledgerv%d' % i, cols[(i + 2) % 5]))
    for i in range(5):
        mb.cyl(0.05, 0.016, (tx + 0.3, 1.62, oz + 0.52 + 0.017 * i), m_brass, segs=18)
    mb.obj('finance', c, bevel=0.008)
    return [(ox - 0.1, 1.1), (ox + 0.75, 1.22)]


def sales(key, ox, oz):
    mb = L.MB()
    lamp(mb, key, ox, oz)
    g_bar = rg(key, 'chart_bar', L.col('#E9DCC4'), 1.9, dim=0.14, base=(0.2, 0.18, 0.14), rough=0.3)
    g_ln = rg(key, 'chart_line', L.col('#8FB2FF'), 3.4, dim=0.2)
    cx_, cz = ox - 0.1, oz + 0.98
    mb.rbox((1.7, 0.04, 1.02), (cx_, RD - 0.03, cz), m_dark, 0.01)
    mb.rframe((1.76, 1.08), 0.03, 0.045, 0.06, (cx_, RD - 0.045, cz), m_brass, rot=(PI / 2, 0, 0))
    hs = [0.2, 0.3, 0.26, 0.46, 0.62, 0.8]
    for i, h in enumerate(hs):
        mb.box((0.17, 0.05, h), (cx_ - 0.66 + 0.245 * i, RD - 0.07, cz - 0.44 + h / 2), g_bar.mat)
    pts = [(cx_ - 0.66 + 0.245 * i, RD - 0.11, cz - 0.44 + h + 0.1) for i, h in enumerate(hs)]
    for a, b in zip(pts[:-1], pts[1:]):
        CL.tube(mb, a, b, 0.012, g_ln.mat, segs=8)
    for p in pts:
        mb.sphere(0.028, p, g_ln.mat, sub=2)
    mb.box((0.5, 0.36, 0.04), (ox + 0.98, 1.7, oz + 0.66), CL.dark_lacquer('lectern', '#3B2B22'), rot=(0.3, 0, 0))
    mb.box((0.08, 0.08, 0.66), (ox + 0.98, 1.74, oz + 0.33), m_metal)
    mb.rbox((0.4, 0.3, 0.03), (ox + 0.98, 1.74, oz + 0.015), m_metal, 0.05)
    mb.obj('sales', c, bevel=0.007)
    return [(ox - 0.55, 1.25), (ox + 0.3, 1.12)]


def leadership(key, ox, oz):
    mb = L.MB()
    lamp(mb, key, ox, oz)
    m_wood = CL.dark_lacquer('ltable', '#3A2A20', rough=0.3, coat=0.9)
    tx = ox - 0.05
    mb.rbox((1.8, 0.56, 0.05), (tx, 1.55, oz + 0.5), m_wood, 0.12)
    mb.rframe((1.7, 0.46), 0.1, 0.012, 0.008, (tx, 1.55, oz + 0.527), m_brass)
    for sx in (-1, 1):
        mb.rbox((0.1, 0.4, 0.46), (tx + sx * 0.62, 1.55, oz + 0.24), m_wood, 0.04)
        mb.rbox((0.3, 0.46, 0.03), (tx + sx * 0.62, 1.55, oz + 0.015), m_wood, 0.04)
    g_p = rg(key, 'pendant', L.col('#FFD9A0'), 6.0, dim=0.06)
    for dx in (-0.5, 0.5):
        mb.cyl(0.006, 0.42, (tx + dx, 1.55, oz + RH - 0.45), m_metal, segs=6)
        mb.cyl(0.12, 0.12, (tx + dx, 1.55, oz + RH - 0.56), m_brass, segs=24, r2=0.03)
        mb.cyl(0.1, 0.012, (tx + dx, 1.55, oz + RH - 0.565), g_p.mat, segs=24)
    mb.box((0.3, 0.2, 0.012), (tx - 0.3, 1.5, oz + 0.532), CL.satin('paper', '#D9D0BC'), rot=(0, 0, 0.2))
    mb.box((0.3, 0.2, 0.012), (tx + 0.35, 1.58, oz + 0.532), CL.satin('paper2', '#D9D0BC'), rot=(0, 0, -0.15))
    mb.obj('leadership', c, bevel=0.007)
    return [(tx - 0.5, 1.95), (tx + 0.5, 1.95), (tx + 1.1, 1.3)]


MAKE = {(0, -1): warehouse, (0, 1): operations, (1, 1): support, (1, -1): finance, (2, -1): sales, (2, 1): leadership}
TEAMS = {}
for key in ROOMS:
    k, sx = key
    spots = MAKE[key](key, sx * CX, ZF[k])
    TEAMS[key] = [L.pawn('business', c, loc=(x, y, ZF[k] + 0.012), scale=PS) for x, y in spots]
    if key == (1, 1):
        for pw in TEAMS[key]:
            headset(pw)

# ------------------------------------------------------------------ the route, the lifts, the amber pawn
T_GO = 46
LEGS = [  # (kind, f0, f1, from, to)
    ('hop', T_GO, 70, (-CX, 0), (LX, 0)),
    ('lift', 70, 80, (LX, 0), (LX, 1)),
    ('hop', 80, 110, (LX, 1), (-LX, 1)),
    ('lift', 110, 120, (-LX, 1), (-LX, 2)),
    ('hop', 120, 142, (-LX, 2), (CX, 2)),
]
PAD = 0.06


def wp(x, k, on_pad=False):
    return Vector((x, YP, ZF[k] + 0.012))


parts, legs_s, s_acc = [], [], 0.0
start = wp(-CX, 0)
parts.append((T_GO, CL.still_fn(start)))
for kind, f0, f1, a, b in LEGS:
    pa, pb = wp(*a), wp(*b)
    if kind == 'hop':
        nh = max(2, round(abs(pb.x - pa.x) / 1.15))
        parts.append((f1, L.hop_fn([pa, pb], f0, f1, nh, height=0.28, lean=0.2, rest=0.2)))
        ln = abs(pb.x - pa.x)
    else:
        parts.append((f1, (lambda f, pa=pa, pb=pb, f0=f0, f1=f1: (pa.lerp(pb, ease(f, f0, f1)), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)))))
        ln = abs(pb.z - pa.z)
    legs_s.append((f0, f1, s_acc, s_acc + ln))
    s_acc += ln
END = wp(CX, 2)
parts.append((BUILT + 1, CL.still_fn(END)))
parts.append((999, CL.bounce_fn(END, BUILT + 2, n=2, height=0.3, period=8, decay=0.6)))
route = CL.Seq(parts)
fde = L.pawn('fde', c, loc=start, glow=0.0, scale=PS)


def grow(f):
    return max(0.001, L.spring(f, OWN - 3, freq=1.2, damp=5.5)) if f > OWN - 3 else 0.001


bake_xform(fde.root, 0, N - 1, loc=lambda f: route(f)[0], rot=lambda f: route(f)[1],
           scale=lambda f: tuple(PS * k * grow(f) for k in route(f)[2]))
fde.bake_glow(lambda f: (ease(f, OWN - 2, OWN + 2) + 0.8 * flare(f, OWN, 2, 10)) * (f >= OWN - 3) + 0.6 * flare(f, BUILT, 2, 10) * (f >= BUILT - 2), 0, N - 1)


def route_s(f):
    s = 0.0
    for f0, f1, s0, s1 in legs_s:
        if f >= f1:
            s = s1
        elif f > f0:
            s = lerp(s0, s1, (f - f0) / float(f1 - f0))
    return s / s_acc


trail = CL.LineGlow('trail', dim=(0.2, 0.2, 0.25), dim_s=0.0, lit_s=3.4, head=0.03, head_s=6.0)
bake_sock(trail.prog, route_s, 0, N - 1)
bake_sock(trail.gain, lambda f: 1.0 + 1.2 * flare(f, NEED, 3, 14) + 1.0 * flare(f, BUILT, 2, 10), 0, N - 1)
mb = L.MB()
m_pad = CL.dark_lacquer('pad', '#232732', rough=0.3)
g_pad = L.emissive('pad_edge', AMBER, 2.5)
for (kind, f0, f1, a, b), (_, _, s0, s1) in zip(LEGS, legs_s):
    u0, u1 = s0 / s_acc, s1 / s_acc
    if kind == 'hop':
        z = ZF[a[1]] + 0.014
        mb.quad([(a[0], YP - 0.025, z), (b[0], YP - 0.025, z), (b[0], YP + 0.025, z), (a[0], YP + 0.025, z)][::(1 if b[0] > a[0] else -1)],
                trail.mat, [(u0, 0), (u1, 0), (u1, 1), (u0, 1)][::(1 if b[0] > a[0] else -1)])
    else:
        sx = 1 if a[0] > 0 else -1
        x, y = sx * (XR - 0.05), 0.06
        z0, z1 = ZF[a[1]], ZF[b[1]]
        for dx, dy in ((0.02, 0.0), (0.0, 0.02)):
            mb.quad([(x - dx, y - dy, z0), (x + dx, y + dy, z0), (x + dx, y + dy, z1), (x - dx, y - dy, z1)], trail.mat,
                    [(u0, 0), (u0, 1), (u1, 1), (u1, 0)])
mb.obj('trail', c, bevel=0, wn=False)
for kind, f0, f1, a, b in LEGS:
    if kind != 'lift':
        continue
    mbp = L.MB()
    mbp.rbox((0.74, 0.74, PAD), (0, 0, -PAD / 2), m_pad, 0.08)
    mbp.rframe((0.7, 0.7), 0.07, 0.025, 0.008, (0, 0, 0.001), g_pad.mat)
    o = mbp.obj('lift_%d' % f0, c, bevel=0.008)
    bake(o, 'location', lambda f, a=a, b=b, f0=f0, f1=f1: (a[0], YP, lerp(ZF[a[1]] + 0.012, ZF[b[1]] + 0.012, ease(f, f0, f1))), 0, N - 1)

# teams lean to the amber pawn while it is in their room, and a shape rises: what they need
VISIT = {(0, -1): (OWN + 3, 60), (0, 1): (58, 74), (1, 1): (82, 97), (1, -1): (97, 113), (2, -1): (121, 133), (2, 1): (134, 150)}
RISE = {(0, -1): 38, (0, 1): 61, (1, 1): 86, (1, -1): 101, (2, -1): 124, (2, 1): 138}
for key in ROOMS:
    k, sx = key
    f0, f1 = VISIT[key]
    for j, pw in enumerate(TEAMS[key]):
        p = pw.root.location
        L.tilt(pw, f0 + 2 * j, f1 + 6, angle=0.25, toward=(sx * CX * 0.6 - p.x, YP - p.y), ramp_frames=7)
        CL.Seq([(BUILT + 2 + 2 * j, CL.still_fn(p)),
                (999, CL.bounce_fn(p, BUILT + 3 + 2 * j + (ROOMS.index(key) % 3), n=2, height=0.22, period=7, decay=0.6))]).bake(pw, 0, N - 1)

g_need = L.emissive('need', L.mixc(AMBER, L.WARMWHITE, 0.2), 3.0, base=(0.5, 0.3, 0.06), rough=0.12)
g_need.bsdf.inputs['Coat Weight'].default_value = 1.0
CL.facet_glow(g_need, lo=0.5, power=1.3)
bake_sock(g_need.gain, lambda f: 1.0 + 0.9 * flare(f, BUILT, 2, 9) - 0.35 * ease(f, BUILT + 2, BUILT + 10), 0, N - 1)
HUB = Vector((0.0, -0.32, ZF[1] + 1.5))
NODE = {key: Vector((key[1] * CX, -0.32, ZF[key[0]] + 1.5)) for key in ROOMS}
NEEDS = []
for i, key in enumerate(ROOMS):
    k, sx = key
    mb = L.MB()
    r = 0.13
    if i == 0:
        mb.box((r * 1.6, r * 1.6, r * 1.6), (0, 0, 0), g_need.mat)
    elif i == 1:
        mb.sphere(r * 1.05, (0, 0, 0), g_need.mat, sub=3)
    elif i == 2:
        CL.flat(mb.cyl(r * 1.15, r * 1.9, (0, 0, -r * 0.8), g_need.mat, segs=4, r2=0.001))
    elif i == 3:
        mb.cyl(r * 0.85, r * 1.7, (0, 0, 0), g_need.mat, segs=28, centre=True)
    elif i == 4:
        mb.torus(r * 0.85, r * 0.36, (0, 0, 0), g_need.mat, rot=(PI / 2, 0, 0), seg=36, sub=14)
    else:
        CL.flat(mb.lathe([(0, -r * 1.25), (r, 0), (0, r * 1.25)], (0, 0, 0), g_need.mat, segs=4))
    o = mb.obj('need%d' % i, c, bevel=0.012, segs=2, wn=False)
    team = TEAMS[key]
    src = Vector((sum(p.root.location.x for p in team) / len(team), 1.15, ZF[k] + 0.75))
    hov = Vector((sx * CX, 0.75, ZF[k] + 1.46))
    an = PI / 2 - i * PI / 3
    slot = HUB + Vector((0.31 * math.cos(an), 0, 0.31 * math.sin(an)))
    t_r = RISE[key]
    t_d = max(NEED + 2 * i, t_r + 14)

    def pos(f, src=src, hov=hov, slot=slot, t_r=t_r, t_d=t_d, i=i):
        bob = Vector((0, 0, 0.03 * math.sin(f * 0.16 + i)))
        if f <= t_d:
            return src.lerp(hov, L.ease_out(f, t_r, t_r + 13)) + bob
        u = L.smoother(L.ramp(f, t_d, BUILT - 5))
        p = hov.lerp(slot, u)
        p.y -= 0.35 * math.sin(PI * u)
        p += bob * (1 - u)
        return p.lerp(HUB + (slot - HUB) * 0.8, ease(f, BUILT - 2, BUILT + 1))

    bake_xform(o, 0, N - 1, loc=pos, rot=lambda f, i=i: (0.3 + 0.03 * f, 0.02 * f * (1 if i % 2 else -1), 0.04 * f + i),
               scale=lambda f, t_r=t_r: max(0.001, L.spring(f, t_r, freq=1.0, damp=6.0)) * (1 + 0.25 * flare(f, BUILT, 2, 6) * (f >= BUILT - 2)))
    NEEDS.append(o)

# the system: a hub, pipes to every room, a node in each
g_pipe = L.emissive('pipe', AMBER, 2.3, base=(0.3, 0.17, 0.03), rough=0.3)
bake_sock(g_pipe.gain, lambda f: 1.0 + 0.7 * flare(f, BUILT + 4, 3, 10), 0, N - 1)


def pipe(a, b, f0, f1, name):
    a, b = Vector(a), Vector(b)
    mbq = L.MB()
    d = b - a
    CL.tube(mbq, (0, 0, 0), (0, 0, 1), 0.024, g_pipe.mat, segs=14)
    o = mbq.obj(name, c, bevel=0, loc=a, wn=False)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    bake(o, 'scale', lambda f: (1, 1, max(0.0005, d.length * ease(f, f0, f1))), 0, N - 1)
    CL.bake_hide(o, lambda f: f < f0, 0, N - 1)


def joint(p, f0, name, r=0.075):
    mbq = L.MB()
    mbq.sphere(r, (0, 0, 0), g_pipe.mat, sub=3)
    mbq.torus(r * 1.05, r * 0.22, (0, 0, 0), m_brass, rot=(PI / 2, 0, 0), seg=28, sub=8)
    o = mbq.obj(name, c, bevel=0, loc=p, wn=False)
    bake(o, 'scale', lambda f: (max(0.001, L.spring(f, f0, freq=1.3, damp=7.0)),) * 3, 0, N - 1)
    CL.bake_hide(o, lambda f: f < f0, 0, N - 1)


B = BUILT
LIT = {}
up, dn = Vector((0, HUB.y, NODE[(2, 1)].z)), Vector((0, HUB.y, NODE[(0, 1)].z))
pipe(HUB, up, B, B + 4, 'riser_up')
pipe(HUB, dn, B, B + 4, 'riser_dn')
joint(HUB, B - 1, 'hub', 0.1)
joint(up, B + 4, 'tee_up', 0.06)
joint(dn, B + 4, 'tee_dn', 0.06)
for key in ROOMS:
    k, sx = key
    a = Vector((0, HUB.y, NODE[key].z))
    f0 = B if k == 1 else B + 4
    pipe(a, NODE[key], f0, f0 + 4, 'pipe_%d_%d' % key)
    joint(NODE[key], f0 + 4, 'node_%d_%d' % key)
    LIT[key] = f0 + 4

# ------------------------------------------------------------------ light
rig = L.lighting(c, target=(0, 0.6, 2.9), size=10, key=0.62, rim=0.9, fill=3.2)
L.light('front_soft', 'AREA', c, (1.5, -11.0, 4.0), 900.0, L.col('#B9C7EE'), size=7.0, target=(0, 1.0, 2.9), shadow=False)
for key in ROOMS:
    k, sx = key
    t = LIT[key]
    lt = L.light('room_%d_%d' % key, 'POINT', c, (sx * CX, 0.85, ZF[k] + RH - 0.3), 12.0, L.col('#9FB4E6'), size=0.3)
    bake(lt.data, 'energy', lambda f, t=t: 42.0 + 240.0 * ease(f, t - 1, t + 4) + 90.0 * flare(f, t, 2, 8) * (f >= t - 2), 0, N - 1)
    bake(lt.data, 'color', lambda f, t=t: tuple(L.mixc(L.col('#9FB4E6'), L.col('#FFD3A0'), ease(f, t - 1, t + 3))[:3]), 0, N - 1)
    for g in ROOM_GLOW.get(key, []):
        bake_sock(g.gain, lambda f, t=t, g=g: g.dim + (1 - g.dim) * ease(f, t - 1, t + 3) + 0.6 * flare(f, t, 2, 7) * (f >= t - 2), 0, N - 1)
hubl = L.light('hub_light', 'POINT', c, HUB + Vector((0, -0.4, 0)), 0.0, AMBER, size=0.4, shadow=False)
bake(hubl.data, 'energy', lambda f: 260.0 * flare(f, BUILT, 2, 12, 0.35) * (f >= BUILT - 2), 0, N - 1)

# a few dark blocks far behind, so the board is not empty
dark_win = L.emissive('dark_win', L.BLUE, 1.0, base=(0.012, 0.014, 0.02), rough=0.08)
dark_win.gain.default_value = 0.0
for i, (x, y, w, d, fl) in enumerate(((-6.4, 7.5, 1.6, 1.5, 4), (6.2, 8.5, 1.5, 1.5, 5), (-5.0, 11.5, 1.6, 1.5, 6), (4.6, 12.5, 1.7, 1.6, 4))):
    CL.building('far%d' % i, c, (x, y, 0), w, d, fl, fh=0.5, gh=0.6, cols=3, glows=dark_win, seed=40 + i)

# ------------------------------------------------------------------ camera
AZ = spline([(-10, 15.0), (OWN, 13.0), (60, 11.0), (95, 9.0), (125, 7.5), (NEED, 7.0), (BUILT, 9.0), (N + 5, 10.5)])
EL = spline([(-10, 8.5), (60, 7.0), (125, 6.0), (BUILT, 6.5), (N + 5, 6.8)])
DI = spline([(-10, 27.5), (OWN, 25.0), (60, 21.8), (95, 21.5), (125, 21.8), (NEED, 23.0), (BUILT, 25.2), (N + 5, 24.4)])
LX_ = spline([(-10, 0.0), (OWN, -0.1), (60, 0.1), (95, 0.12), (125, -0.08), (NEED, 0.0), (N + 5, 0.0)])
LZ = spline([(-10, 3.0), (OWN, 2.8), (60, 2.5), (95, 2.9), (125, 3.3), (NEED, 3.25), (BUILT, 3.08), (N + 5, 3.08)])


def cam_fn(f):
    az, el, d = math.radians(AZ(f)), math.radians(EL(f)), DI(f)
    look = Vector((LX_(f), 0.5, LZ(f)))
    v = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    return dict(pos=look + v * d, look=look, lens=70, fstop=9.0, focus=d - 0.2, rise=145)


cam = L.camera('cam', c)
L.bake_cam(cam, cam_fn, 0, N - 1)
sh.segment(0, N - 1, cam, [c])
sh.marker('fde', fde.head)
sh.marker('system', lambda f: HUB)

sh.setup()
L.atmosphere(sh.sc, mist=(30.0, 26.0))
try:
    sh.sc.eevee.shadow_pool_size = '1024'   # six room lights and the rig overflow the default pool at full size
except Exception as e:  # noqa: BLE001
    print('shadow pool:', e)
L.compositor(sh.sc)

if CL.want_probe(sh):
    CL.probe(sh, {'fde': fde.head, 'hub': HUB, 'TL': (-XR - WT, 0, TOP + 0.16), 'TR': (XR + WT, 0, TOP + 0.16), 'BL': (-XR - WT, 0, 0),
                  'BR': (XR + WT, 0, 0)}, [0, 33, 50, 70, 89, 110, 125, 146, 170, 182, 198])
else:
    sh.render()
