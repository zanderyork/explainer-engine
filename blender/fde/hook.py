"""Shot `hook` (scene Hook.tsx), 348 frames, lines 1-3 of the script (0.00 s to 11.60 s), START 0.

L1 "The most wanted engineer in tech isn't the best coder."
L2 "Postings for this job jumped over eight hundred percent in nine months."
L3 "Here's why. And how to become one."

A tight grid of blue engineer pawns in the dark, a searchlight already sweeping over them at frame 0. On "wanted"
the beam locks onto the one amber pawn in the middle of the grid and the camera pushes in; on "coder" its
neighbours lean away. L2 is its portrait, more beams sweeping in and converging on it while the number climbs
(overlay). On "why" the camera cranes up and back: the grid stands on the engineering mesa, the canyon and the
business mesa beyond. On "become" the crowd has made way, the amber pawn hops to the cliff edge and the first plank
of the bridge lights up in front of it.

Run:  blender -b -P hook.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fde_lib as L  # noqa: E402
import gap_lib as G  # noqa: E402
from fde_lib import (Vector, bake, bake_glow, clamp, ease, ease_out, flare, lerp, ramp, smooth,  # noqa: E402
                     spline)

N = 348
# Local frame of each word: round(t * 30), from words.json (START = 0).
WANTED = 17     # "wanted"   0.56  the beam locks onto the amber pawn
ENGINEER = 26   # "engineer" 0.88
CODER = 86      # "coder."   2.88  the neighbours lean away
POSTINGS = 120  # "Postings" 4.00  the portrait
EIGHT = 170     # "eight"    5.68  more beams sweep in (the counter starts)
PERCENT = 192   # "percent"  6.40  all beams on it (the counter lands)
HERES = 250     # "Here's"   8.32
WHY = 257       # "why."     8.56  crane up and back: the world
AND = 286       # "And"      9.52  the crowd makes way
BECOME = 305    # "become"  10.16  the amber pawn hops to the edge
ONE = 317       # "one."    10.56

sh = L.Shot('hook', N)
W = L.GapWorld()
D = G.dress(W)


def world_up(f):
    """0 while we only see the grid in the dark, 1 once the world is revealed."""
    return ease(f, WHY - 3, WHY + 30)


rig = L.lighting(W.c, target=(-1.5, 0, 0), size=11, key=1.0, rim=1.25, fill=1.4)
k0, f0_ = rig['key'].data.energy, rig['fill'].data.energy
bake(rig['key'].data, 'energy', lambda f: k0 * (0.1 + 0.95 * world_up(f)), -1, N)
bake(rig['fill'].data, 'energy', lambda f: f0_ * (0.12 + 0.88 * world_up(f)), -1, N)
r0 = rig['rim'].data.energy
bake(rig['rim'].data, 'energy', lambda f: r0 * (0.3 + 0.7 * world_up(f)), -1, N)
for name, o in W.accent.items():
    e0 = o.data.energy
    lo = 0.08 if name.startswith('left') else 0.0
    bake(o.data, 'energy', lambda f, e0=e0, lo=lo: e0 * (lo + (1.15 - lo) * world_up(f)), -1, N)
bake_glow(W.g_edge['right'], -1, N, gain=lambda f: world_up(f))
bake_glow(W.g_edge['left'], -1, N, gain=lambda f: 0.55 + 0.6 * world_up(f))
for i, g in enumerate(D.wins):  # the tower's floors come on one after another
    bake_glow(g, -1, N, gain=lambda f, i=i: 1.15 * ease(f, WHY + 4 + 5 * i, WHY + 14 + 5 * i))
bake_glow(D.lobby_glow, -1, N, gain=lambda f: ease(f, WHY, WHY + 12))
for o, e in ((D.lobby_light, 40.0), (D.pendant_light, 26.0), (D.spill, 60.0)):
    bake(o.data, 'energy', lambda f, e=e: e * ease(f, WHY, WHY + 14), -1, N)
for g in D.leds:
    bake_glow(g, -1, N, gain=lambda f: (0.5 + 0.7 * world_up(f)) * (0.85 + 0.15 * math.sin(f * 0.7)))
bake(D.hoist_light.data, 'energy', lambda f: 420.0 * world_up(f), -1, N)
bake(D.work_light.data, 'energy', lambda f: 70.0 * world_up(f), -1, N)
bake_glow(D.lamp, -1, N, gain=lambda f: 0.05 + 1.1 * world_up(f))

# ------------------------------------------------------------------ the grid
PITCH = 0.66
GX0, GY0 = -5.12, -2.9
NX, NY = 5, 7
HX, HY = 2, 3  # the amber one


def cell(ix, iy):
    return Vector((GX0 + ix * PITCH, GY0 + iy * PITCH, 0.0))


H = cell(HX, HY)
grid = {}
for ix in range(NX):
    for iy in range(NY):
        if (ix, iy) == (HX, HY):
            continue
        grid[(ix, iy)] = L.pawn('engineer', W.c, loc=cell(ix, iy), name='e_%d_%d' % (ix, iy))
# In the dark it is one of them; the moment the beam finds it (on "wanted") it shows its colour and lights up.
fde = L.pawn('engineer', W.c, loc=H, morph=True, name='hero')
fde.bake_blend(lambda f: ease(f, WANTED - 2, WANTED + 3), -1, N)
fde.bake_glow(lambda f: 1.0 * ease(f, WANTED - 1, WANTED + 7) + 0.5 * flare(f, WANTED + 2, rise=3, decay=10), -1, N)

# on "coder" the ones around it lean away, as if looking at it; they stand up again before the crowd moves
for (ix, iy), p in grid.items():
    dx, dy = ix - HX, iy - HY
    ring = max(abs(dx), abs(dy))
    if ring > 2:
        continue
    k = int(round(math.hypot(dx, dy) * 3))
    L.tilt(p, CODER - 2 + k, WHY + 6 + k, angle=0.15 if ring == 1 else 0.06, toward=(dx, dy), ramp_frames=11)

# the crowd parts in front of it, like a curtain: east of it the rows behind step back a square and the rows in
# front shuffle half a square forward, which opens a lane that points straight at where the bridge will start
BACK = [(ix, iy) for ix in (3, 4) for iy in range(HY + 1, NY)]
FRONT = [(ix, iy) for ix in (3, 4) for iy in range(0, HY + 1)]
for ix, iy in BACK:
    t0 = AND - 12 + (NY - 1 - iy) * 3 + (ix - 3)
    p0 = cell(ix, iy)
    L.hop(grid[(ix, iy)], [p0, p0 + Vector((0, PITCH, 0))], t0, t0 + 10, hops=1, height=0.2, lean=0.12)
for ix, iy in FRONT:
    t0 = AND - 12 + iy * 3 + (ix - 3)
    p0 = cell(ix, iy)
    L.hop(grid[(ix, iy)], [p0, p0 + Vector((0, -PITCH / 2, 0))], t0, t0 + 8, hops=1, height=0.12, lean=0.1)
for ix in (3, 4):  # the ones along the lane lean in to watch it pass
    L.tilt(grid[(ix, HY)], BECOME + (ix - 3) * 6, N + 30, angle=0.1, toward=(0.3, 1), ramp_frames=9)
    L.tilt(grid[(ix, HY + 1)], BECOME + (ix - 3) * 6, N + 30, angle=0.1, toward=(0.3, -1), ramp_frames=9)

# the amber pawn hops down the lane to the cliff edge, then leans out over the canyon as the first plank appears
EDGE = Vector((-1.96, -0.14, 0))
WALK = [H, Vector((-3.14, -0.66, 0)), Vector((-2.5, -0.4, 0)), EDGE]
ARRIVE = BECOME + 27
L.hop(fde, WALK, BECOME, ARRIVE, hops=3, height=0.3)
L.tilt(fde, ARRIVE + 1, N + 30, angle=0.17, toward=(1, 0.05), ramp_frames=8)
W.bridge(lambda f: (1.0 / W.n_planks) * ease_out(f, ARRIVE + 2, ARRIVE + 11, 2.2), -1, N)


def hero_at(f):
    """The hero's place without the hop arcs (for the beams and the camera)."""
    if f <= BECOME:
        return H.copy()
    s = ramp(f, BECOME, ARRIVE) * 3
    i = min(2, int(s))
    return WALK[i].lerp(WALK[i + 1], smooth(s - i))


# ------------------------------------------------------------------ searchlights
DIR = Vector((2, 1, 0)).normalized()      # the camera looks this way (east-north-east), across the canyon
SIDE = Vector((-DIR.y, DIR.x, 0))         # to the camera's left
air, air_d = G.beam_air(W.c, (-9.8, 2.2, -6.8, 5.6, -0.3, 10.5), density=0.05)


def at(a, b, z):
    return H + DIR * a + SIDE * b + Vector((0, 0, z))


S = [G.searchlight(W.c, 'beam_%d' % i, tuple(p), 0.0, col, cone=cn, blend=0.28, volume=v) for i, (p, col, cn, v) in enumerate((
    (at(-1.2, 4.6, 8.2), L.col('#EAF1FF'), 5.6, 12.0),     # the first one: from high on the left, side-on to the lens
    (at(-2.5, -3.6, 8.0), L.col('#DCE8FF'), 6.0, 7.0),   # the second sweeper
    (at(4.2, -3.2, 9.2), L.col('#FFF1DA'), 7.0, 5.0),
    (at(-5.0, 1.6, 7.4), L.col('#FFF6E8'), 7.5, 2.5),    # from the camera side: lights its face
    (at(3.4, 3.4, 8.6), L.col('#E4EDFF'), 7.0, 5.0),
))]

# the first beam crosses the pawns nearest the camera, one after another, then finds the one
sweep0 = spline([(-6, cell(1, 0) + Vector((0.2, -1.4, 0))), (0, cell(1, 0)), (5, cell(1, 1)), (10, cell(1, 2)),
                 (WANTED, H), (WANTED + 8, H)])
roam1 = spline([(-6, cell(4, 1)), (8, cell(3, 0)), (30, cell(1, 1)), (60, cell(0, 4)),
                (95, cell(2, 6)), (130, cell(4, 5)), (160, cell(4, 2)), (EIGHT + 8, cell(3, 3)), (PERCENT - 4, H),
                (PERCENT + 6, H)])
ins = [(cell(4, 6) + Vector((3.0, 2.0, 0)), EIGHT - 2, PERCENT - 8), (cell(0, 0) + Vector((-2.5, -2.5, 0)), EIGHT + 2, PERCENT - 3),
       (cell(0, 6) + Vector((-1.5, 3.5, 0)), EIGHT + 6, PERCENT)]


def tgt(i):
    def fn(f):
        h = hero_at(f) + Vector((0, 0, 0.45))
        if i == 0:
            return (Vector(sweep0(f)) + Vector((0, 0, 0.45))) if f < WANTED + 6 else h
        if i == 1:
            return (Vector(roam1(f)) + Vector((0, 0, 0.45))) if f < PERCENT + 4 else h
        p0, a, b = ins[i - 2]
        u = ease_out(f, a, b, 2.6)
        wob = Vector((math.sin(f * 0.21 + i), math.cos(f * 0.17 + i * 2), 0)) * 0.9 * (1 - u)
        return (p0 + wob).lerp(h, u) + Vector((0, 0, 0.45 * (1 - u)))
    return fn


def power(i):
    base = (6000.0, 4200.0, 3400.0, 2600.0, 3400.0)[i]

    def fn(f):
        wide = 1 - 0.35 * ease(f, WHY, WHY + 25)
        if i == 0:
            return base * (2.4 - 1.5 * ease(f, WANTED + 6, WANTED + 36) + 0.5 * flare(f, WANTED, rise=3, decay=12)) * \
                (1 - 0.3 * ease(f, EIGHT, PERCENT)) * wide
        if i == 1:
            return base * (1.5 - 0.75 * ease(f, WANTED, WANTED + 30) + 0.25 * ease(f, EIGHT, PERCENT)) * wide
        a = ins[i - 2][1]
        return base * ease(f, a - 4, a + 4) * wide
    return fn


for i, s in enumerate(S):
    G.bake_search(s, tgt(i), 0, N - 1, energy_fn=power(i))
front = L.light('front_fill', 'AREA', W.c, tuple(at(-7.0, 0.5, 4.5)), 0.0, L.col('#8FB0FF'), size=6.0, target=tuple(H),
                shadow=False)
bake(front.data, 'energy', lambda f: 210.0 + 390.0 * world_up(f), -1, N)
G.quiet_lights(W.c.objects, keep=S)
bake(air_d, 'default_value', lambda f: lerp(0.05, 0.03, ease(f, WANTED + 10, CODER)) * (1 - 0.45 * ease(f, WHY, WHY + 30)), -1, N)

# ------------------------------------------------------------------ camera
cam = L.camera('cam', W.c)
# distance from the target, elevation (degrees), sideways offset of the target, lens, picture rise
K_dist = spline([(0, 9.6), (WANTED, 9.3), (CODER, 8.3), (POSTINGS + 10, 7.7), (HERES, 7.1), (WHY + 34, 21.3), (N - 1, 12.0)])
K_elev = spline([(0, 15.0), (WANTED, 19.0), (CODER, 28.0), (POSTINGS + 10, 32.0), (HERES, 33.0), (WHY + 34, 27.0), (N - 1, 23.0)])
K_side = spline([(0, 0.85), (WANTED, 0.6), (CODER, 0.1), (POSTINGS + 10, 0.0), (HERES, 0.0), (N - 1, 0.0)])
K_lens = spline([(0, 60.0), (HERES, 60.0), (WHY + 34, 42.0), (N - 1, 46.0)])
K_rise = spline([(0, 150.0), (CODER, 130.0), (POSTINGS + 16, -30.0), (HERES, -30.0), (WHY + 34, -85.0), (N - 1, -40.0)])
K_az = spline([(0, -5.0), (CODER, 0.0), (HERES, 0.0), (WHY + 34, -8.0), (N - 1, -14.0)])   # degrees off DIR
WIDE = Vector((-2.3, -0.35, -0.1))  # what the wide shot looks at: between the grid and the canyon


def target(f):
    if f <= HERES:
        return H + Vector((0, 0, 0.5)) - SIDE * K_side(f)
    u = ease(f, HERES, WHY + 34)
    a = (H + Vector((0, 0, 0.5))).lerp(WIDE, u)
    v = ease(f, BECOME - 6, N + 8)
    return a.lerp(Vector((EDGE.x, EDGE.y, 0.45)), 0.8 * v)


def cam_fn(f):
    t = target(f)
    el, az = math.radians(K_elev(f)), math.radians(K_az(f))
    d = Vector((DIR.x * math.cos(az) - DIR.y * math.sin(az), DIR.x * math.sin(az) + DIR.y * math.cos(az), 0))
    dist = K_dist(f)
    pos = t - d * (dist * math.cos(el)) + Vector((0, 0, dist * math.sin(el)))
    h = hero_at(f)
    foc = (Vector(sweep0(f)) + Vector((0, 0, 0.6))).lerp(Vector((h.x, h.y, 0.6)), ease(f, WANTED - 7, WANTED + 1))
    return dict(pos=pos, look=t, lens=K_lens(f), fstop=lerp(lerp(3.4, 2.8, ease(f, CODER, POSTINGS)), 7.0, ease(f, WHY, WHY + 30)),
                focus=foc, rise=K_rise(f))


L.bake_cam(cam, cam_fn, 0, N - 1)
sh.segment(0, N - 1, cam, [W.c])
sh.marker('fde', fde.head)
G.finish(sh, mist=(26.0, 34.0))
sh.render()
print('SEC_PER_FRAME %s' % sh.sec_per_frame)
