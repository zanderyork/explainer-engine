"""Shot `twokinds` (scene TwoKinds.tsx), 101 frames, line 4 of the script (11.60 s to 14.96 s), START 348.

L4 "For decades, companies had two kinds of people."

A wide, symmetrical establishing shot of the canyon world with no bridge: engineers by their workshop on the left
mesa, consultants by their tower on the right, the canyon dead centre. On "two" the left group lights up (blue),
then the right one (warm), and each group answers with a little bounce; then both lean in to look across the gap.

Run:  blender -b -P twokinds.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fde_lib as L  # noqa: E402
import gap_lib as G  # noqa: E402
from fde_lib import Vector, bake, bake_glow, ease, flare, lerp, smooth, ramp  # noqa: E402

N = 101
# Local frame of each word: round(t * 30) - 348, from words.json.
TWO = 50      # "two"    13.28  the engineers light up
KINDS = 58    # "kinds"  13.52  the consultants light up
PEOPLE = 74   # "people" 14.08  both groups lean in toward the gap

sh = L.Shot('twokinds', N)
W = L.GapWorld()
D = G.dress(W)
rig = L.lighting(W.c, target=(0, -0.5, -0.3), size=11, key=1.15, rim=1.2, fill=1.6)

# ------------------------------------------------------------------ the two groups
ENG = [(-3.2, -1.3), (-2.55, -2.05), (-2.1, -1.1), (-3.2, -2.75), (-2.8, -0.35)]
CON = [(3.0, -1.7), (2.4, -2.55), (2.1, -1.5), (3.0, -3.05)]
engs = [L.pawn('engineer', W.c, loc=(x, y, 0)) for x, y in ENG]
cons = [L.pawn('consultant', W.c, loc=(x, y, 0), briefcase=True) for x, y in CON]
inside = [L.pawn('business', W.c, loc=(3.45, 1.12, D.floor_z)), L.pawn('business', W.c, loc=(4.5, -0.35, D.floor_z))]
ENG_C = Vector((sum(p[0] for p in ENG[:3]) / 3, -1.5, 0))
CON_C = Vector((sum(p[0] for p in CON[:3]) / 3, -2.1, 0))


def act(group, cue, order, away):
    """Idle sway before the cue, a bounce on it, then a lean toward the canyon."""
    for i, p in enumerate(group):
        x0, y0 = p.root.location.x, p.root.location.y
        t0 = cue + order[i] * 3
        lean_dir = Vector((-away, 0.35 * (1 if i % 2 else -1), 0)).normalized()
        axis = Vector((-lean_dir.y, lean_dir.x, 0))

        def z(f, t0=t0):
            u = ramp(f, t0, t0 + 11)
            return 0.2 * 4 * u * (1 - u) if 0 < u < 1 else 0.0

        def sc(f, t0=t0):
            u = ramp(f, t0 + 11, t0 + 17)
            s = 0.07 * math.sin(math.pi * u) if 0 < u < 1 else 0.0
            pre = 0.05 * math.sin(math.pi * ramp(f, t0 - 4, t0)) if t0 - 4 < f < t0 else 0.0
            return (1 + (s + pre) * 0.5, 1 + (s + pre) * 0.5, 1 - s - pre)

        def ang(f, i=i, t0=t0):
            idle = 0.035 * math.sin(f * 0.09 + i * 1.9) * (1 - ease(f, cue - 6, cue))
            look = 0.17 * ease(f, PEOPLE + i * 2, PEOPLE + 14 + i * 2)
            return idle + look
        bake(p.root, 'location', lambda f, x0=x0, y0=y0, z=z: (x0, y0, z(f)), -1, N)
        bake(p.root, 'scale', sc, -1, N)
        bake(p.tilt, 'rotation_euler', lambda f, axis=axis, ang=ang: tuple(L.Quaternion(axis, ang(f)).to_euler()),
             -1, N)
        bake(p.tilt, 'location', lambda f, ang=ang: (0, 0, L.PAWN_BASE_R * abs(math.sin(ang(f)))), -1, N)


act(engs, TWO, [0, 1, 2, 3, 1], away=-1)
act(cons, KINDS, [0, 1, 2, 3], away=1)

# ------------------------------------------------------------------ light: moody, then each side comes alive
eng_spot = G.searchlight(W.c, 'eng_spot', (-3.4, -9.5, 8.5), 0.0, L.col('#9FC2FF'), cone=30, blend=0.6)
con_spot = G.searchlight(W.c, 'con_spot', (3.4, -9.5, 8.5), 0.0, L.col('#FFD9A8'), cone=30, blend=0.6)
G.bake_search(eng_spot, lambda f: ENG_C + Vector((0, 0.6, 0.3)), 0, N - 1)
G.bake_search(con_spot, lambda f: CON_C + Vector((0, 0.8, 0.3)), 0, N - 1)


def up(cue, lo, hi, over=0.35):
    """lo before the cue, a flash on it, hi after."""
    return lambda f: lo + (hi - lo) * (ease(f, cue - 2, cue + 5) + over * flare(f, cue + 2, rise=3, decay=9))


bake(eng_spot.data, 'energy', up(TWO, 600.0, 6500.0), -1, N)
bake(con_spot.data, 'energy', up(KINDS, 450.0, 4200.0), -1, N)
for side, cue in (('left', TWO), ('right', KINDS)):
    a, w = W.accent[side], W.accent[side + '_wash']
    e0, w0 = a.data.energy, w.data.energy
    bake(a.data, 'energy', up(cue, e0 * 0.45, e0 * 1.5), -1, N)
    bake(w.data, 'energy', up(cue, w0 * 0.5, w0 * 1.3), -1, N)
    bake_glow(W.g_edge[side], -1, N, gain=up(cue, 0.55, 1.5))
for g in D.leds:
    bake_glow(g, -1, N, gain=lambda f: up(TWO, 0.5, 1.5)(f) * (0.85 + 0.15 * math.sin(f * 0.8)))
bake_glow(D.screen, -1, N, gain=up(TWO, 0.5, 1.4))
for i, g in enumerate(D.wins):
    bake_glow(g, -1, N, gain=up(KINDS + i, 0.42, 1.25))
bake_glow(D.lobby_glow, -1, N, gain=up(KINDS, 0.5, 1.2))
l0 = D.lobby_light.data.energy
bake(D.lobby_light.data, 'energy', up(KINDS, l0 * 0.5, l0 * 1.25), -1, N)
bake(D.spill.data, 'energy', up(KINDS, 10.0, 70.0), -1, N)
bake(D.work_light.data, 'energy', up(TWO, 25.0, 90.0), -1, N)
bake(D.hoist_light.data, 'energy', up(TWO, 160.0, 520.0), -1, N)
bake_glow(D.lamp, -1, N, gain=up(TWO, 0.5, 1.3))

shop = L.light('shop_light', 'AREA', W.c, (-3.9, 1.2, 3.6), 0.0, L.col('#A9C6FF'), size=2.4, target=(-3.9, 2.4, 0.4), shadow=False)
bake(shop.data, 'energy', up(TWO, 260.0, 800.0), -1, N)

# ------------------------------------------------------------------ camera: one slow push in, dead centre
cam = L.camera('cam', W.c)


def cam_fn(f):
    u = (f + 6) / (N + 12.0)
    k = lerp(0.0, 1.0, 0.5 * u + 0.5 * smooth(u))  # never stops
    pos = Vector((0.0, lerp(-18.2, -15.8, k), lerp(6.2, 5.4, k)))
    look = Vector((0.0, -0.6, lerp(0.95, 0.8, k)))
    return dict(pos=pos, look=look, lens=36, fstop=lerp(8.0, 6.3, k), focus=Vector((0, -1.9, 0.5)), rise=165)


L.bake_cam(cam, cam_fn, 0, N - 1)
sh.segment(0, N - 1, cam, [W.c])
sh.marker('eng', lambda f: ENG_C + Vector((0, 0, 1.25)))
sh.marker('con', lambda f: CON_C + Vector((0, 0, 1.25)))
G.finish(sh, mist=(19.0, 30.0))
sh.render()
print('SEC_PER_FRAME %s' % sh.sec_per_frame)
