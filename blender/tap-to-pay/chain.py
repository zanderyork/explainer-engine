"""Shot `chain` (scene Chain.tsx), 303 frames, lines 13-14 of the script (42.24 s to 52.32 s).

L13 "The reader passes them to the store's bank, then the card network, then your bank."
L14 "Only there, deep inside the banking system, is the stand-in matched to your real card."

Run:  blender -b -P chain.py -- [--frames A B] [--scale 25|50|100] [--out DIR] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bank_lib as L  # noqa: E402
from bank_lib import (AMBER, PI, Vector, bake, bake_cam, bake_glow, bake_sock, bake_xform, clamp, ease, ease_in,  # noqa: E402
                      ease_out, flare, lerp, ramp, smooth, spline, vlerp)

N = 303
# Local frame of each word: round(t * 30) - round(42.24 * 30), from words.json.
READER = 7      # "reader"   42.48  the pulse leaves the cafe
STORES = 36     # "store's"  43.44  it reaches building 2
NETWORK = 84    # "network"  45.04  building 3
YOUR = 113      # "your"     46.00  building 4 (the "your" of "then your bank")
THERE = 156     # "there"    47.44  push through the front of building 4
DEEP = 172      # "deep"     47.96  the round vault door swings open
STANDIN = 235   # "stand-in" 50.08  the glass card floats in
MATCHED = 252   # "matched"  50.64  the drawer slides out, the gold card rises
REAL = 274      # "real"     51.36  the two cards are linked (overlay tags)
CUT = 168       # hidden cut from the diorama to the vault, inside the dark doorway

sh = L.Shot('chain', N)
D = L.Diorama()
V = L.Vault()

# ------------------------------------------------------------------ diorama: the pulse runs the chain
s1, a2, l2 = D.s_leave[1], D.s_reach[2], D.s_leave[2]
a3, l3, a4 = D.s_reach[3], D.s_leave[3], D.s_reach[4]
DW2, DW3 = 7, 6  # frames the pulse spends inside buildings 2 and 3


def pulse_s(f):
    if f <= READER:
        return s1
    if f <= STORES:
        return lerp(s1, a2, smooth(ramp(f, READER, STORES)) ** 0.85)
    if f <= STORES + DW2:
        return lerp(a2, l2, ramp(f, STORES, STORES + DW2))
    if f <= NETWORK:
        return lerp(l2, a3, smooth(ramp(f, STORES + DW2, NETWORK)) ** 0.9)
    if f <= NETWORK + DW3:
        return lerp(a3, l3, ramp(f, NETWORK, NETWORK + DW3))
    return lerp(l3, a4, smooth(ramp(f, NETWORK + DW3, YOUR)) ** 0.9)


def pulse_on(f):
    if f < READER - 1 or f > YOUR + 1:
        return 0.0
    if STORES < f < STORES + DW2 or NETWORK < f < NETWORK + DW3:
        return 0.0
    return min(ramp(f, READER - 1, READER + 2), 1 - ramp(f, YOUR - 1, YOUR + 1))


D.animate_pulse(pulse_s, pulse_on, 0, CUT)
D.animate_hero(1, 0, CUT, lambda f: 0.75 * flare(f, READER, 5, 12))
D.animate_hero(2, 0, CUT, lambda f: flare(f, STORES, 2, 16, 0.22))
D.animate_hero(3, 0, CUT, lambda f: flare(f, NETWORK, 2, 16, 0.22))
D.animate_hero(4, 0, CUT, lambda f: flare(f, YOUR, 2, 18, 0.16))

# the bank's heavy door opens as the camera comes for it
ex4 = D.hero[4]['extra']
for hinge, sx in ex4['doors']:
    bake(hinge, 'rotation_euler', lambda f, sx=sx: (0, 0, sx * math.radians(100) * ease(f, THERE - 12, THERE + 4)), 0, CUT)
ex4['void'].strength.default_value = 1.0
bake_sock(ex4['void'].gain, lambda f: 0.5 * ease(f, THERE - 12, THERE + 6), 0, CUT)

door = ex4['door_world']
hero_c = {k: Vector((L.HERO_XY[k][0], L.HERO_XY[k][1], L.HERO_TOP[k] * 0.45)) for k in (1, 2, 3, 4)}
tgt = spline([(-10, hero_c[1] + Vector((0.02, 0, 0.0))), (4, hero_c[1] + Vector((0.03, 0, 0.0))),
              (STORES - 2, hero_c[2] + Vector((-0.02, -0.03, -0.02))), (STORES + 14, hero_c[2] + Vector((-0.07, 0.0, -0.03))),
              (NETWORK - 2, hero_c[3] + Vector((0.03, -0.02, 0.0))), (NETWORK + 8, hero_c[3] + Vector((0.06, 0.02, 0.0))),
              (YOUR, hero_c[4] + Vector((-0.02, -0.03, -0.01))), (THERE - 14, door + Vector((0, 0.0, 0.012))),
              (CUT, door + Vector((0, 0.05, 0.0)))])
off = spline([(-10, (0.13, -0.60, 0.16)), (4, (0.12, -0.63, 0.17)), (STORES - 2, (-0.02, -1.02, 0.74)),
              (STORES + 14, (0.0, -1.03, 0.78)), (NETWORK - 2, (0.06, -1.0, 0.8)), (NETWORK + 8, (0.05, -1.0, 0.8)),
              (YOUR, (-0.05, -0.98, 0.66)), (THERE - 14, (-0.02, -0.74, 0.34)), (THERE, (-0.01, -0.5, 0.16)),
              (CUT, (0.0, -0.012, 0.0))])
rise = spline([(-10, 40), (STORES, 150), (YOUR, 150), (THERE - 10, 110), (CUT, 0)])
fst = spline([(0, 1.6), (STORES, 1.3), (YOUR, 1.3), (THERE, 1.6), (CUT, 2.8)])


def dio_cam(f):
    t = tgt(f)
    p = t + off(f)
    return dict(pos=p, look=t, lens=52, fstop=max(1.0, fst(f)), focus=t, rise=max(0.0, rise(f)))


cam_d = L.camera('cam_diorama', D.c, clip=(0.002, 40))
bake_cam(cam_d, dio_cam, 0, CUT - 1)

# ------------------------------------------------------------------ vault: the door, the two cards
tok, real = V.cards()
drawer = V.drawer()
V.animate_door(CUT - 6, N, lambda f: ease(f, DEEP, DEEP + 34),
               lambda f: -2.4 * PI * ease(f, DEEP - 16, DEEP + 4))

cam_y = spline([(CUT, -1.86), (DEEP + 6, -1.48), (DEEP + 30, -1.02), (222, -0.3), (STANDIN + 4, 0.1), (MATCHED + 8, 0.24),
                (N, 0.31)])
cards_c = Vector((0, V.CARD_Y, V.CARD_Z - 0.035))
door_c = Vector((0, -0.1, V.PZ))


def vault_cam(f):
    y = cam_y(f)
    k = ease(f, DEEP + 22, STANDIN - 4)
    look = vlerp(door_c, cards_c, k)
    pos = Vector((lerp(0.035, 0.0, ease(f, CUT, STANDIN)), y, lerp(0.375, 0.405, k)))
    focus = vlerp(door_c, Vector((0, V.CARD_Y, V.CARD_Z)), ease(f, DEEP + 30, STANDIN + 6))
    return dict(pos=pos, look=look, lens=lerp(38, 48, ease(f, DEEP + 20, MATCHED)), fstop=2.8, focus=focus,
                rise=lerp(40, 150, k))


cam_v = L.camera('cam_vault', V.c, clip=(0.005, 40))
bake_cam(cam_v, vault_cam, CUT, N - 1)

# the stand-in floats in on "stand-in"
tok_rest, tok_rot = V.card_pose(-1)
tok_start = Vector((-0.17, 0.42, 0.25))


def tok_loc(f):
    k = ease_out(f, STANDIN - 2, STANDIN + 19, 2.6)
    p = vlerp(tok_start, tok_rest, k)
    p.z += 0.03 * math.sin(PI * k) + 0.0025 * math.sin((f - STANDIN) * 0.13) * ramp(f, STANDIN + 14, STANDIN + 30)
    return p


def tok_rotf(f):
    k = ease_out(f, STANDIN - 2, STANDIN + 21, 2.4)
    return (tok_rot[0] - 0.5 * (1 - k), 0.9 * (1 - k), tok_rot[2] + 1.5 * (1 - k))


bake_xform(tok, CUT - 1, N, loc=tok_loc, rot=tok_rotf, scale=lambda f: max(0.001, ramp(f, STANDIN - 4, STANDIN - 1)))

# the drawer slides out on "matched", and the real card rises from it
SLIDE0, SLIDE1 = MATCHED - 3, MATCHED + 8
RISE0, RISE1 = MATCHED + 3, MATCHED + 19
LINK = RISE1 + 1
bake(drawer, 'location', lambda f: V.drawer_home + Vector((0, -0.27 * ease_out(f, SLIDE0, SLIDE1, 2.4), 0)), CUT - 1, N)
real_rest, real_rot = V.card_pose(1)


def real_loc(f):
    home = V.drawer_home + Vector((0, -0.27 * ease_out(f, SLIDE0, SLIDE1, 2.4) + 0.13, -0.015))
    k = ease(f, RISE0, RISE1)
    p = vlerp(home, real_rest, k)
    p.z += 0.05 * math.sin(PI * k) + 0.0025 * math.sin((f - MATCHED) * 0.12 + 1.0) * ramp(f, RISE1, RISE1 + 12)
    return p


def real_rotf(f):
    k = ease(f, RISE0, RISE1)
    return (real_rot[0] * k, 0, lerp(PI / 2, real_rot[2], k))


bake_xform(real, CUT - 1, N, loc=real_loc, rot=real_rotf)

# the link: a beam, a flash and a ring of light, then both cards glow steadily
V.link.location = (0, V.CARD_Y - 0.004, V.CARD_Z)
bake_xform(V.link, CUT, N, scale=lambda f: (max(0.0005, 0.03 * ease_out(f, LINK, LINK + 3)), 1, 1))
bake_sock(V.g_link.gain, lambda f: 0.0 if f < LINK else 0.35 + 0.65 * flare(f, LINK + 1, 1, 7), CUT, N)
bake(V.link_light.data, 'energy', lambda f: 0.45 * flare(f, LINK + 1, 1.5, 6) + 0.05 * ramp(f, LINK, LINK + 3), CUT, N)
bake_xform(V.link_ring, CUT, N, scale=lambda f: 0.001 if (f < LINK or f > LINK + 16) else 0.4 + 2.6 * ease_out(f, LINK, LINK + 16, 2.2))
bake_sock(V.g_link_ring.gain, lambda f: 0.0 if f < LINK else (1 - ramp(f, LINK, LINK + 16)) ** 1.4, CUT, N)
bake_sock(V.g_edge.gain, lambda f: 0.55 + 0.45 * ease(f, STANDIN + 6, STANDIN + 18) + 1.6 * flare(f, LINK + 1, 1.5, 8), CUT, N)
bake_sock(V.g_real_text.gain, lambda f: 0.0 if f < LINK else 1.2 * flare(f, LINK + 1, 1.5, 4), CUT, N)
bake(V.card_glow.data, 'energy', lambda f: 0.03 + 0.1 * flare(f, LINK + 1, 1.5, 8), CUT, N)

# ------------------------------------------------------------------ segments, cut, markers
sh.segment(0, CUT - 1, cam_d, [D.c])
sh.segment(CUT, N - 1, cam_v, [V.c])
# the cut happens in the dark: dip the exposure into the doorway and back out of it
sh.exposure_fn = lambda f: -3.2 * (ramp(f, CUT - 5, CUT - 1) if f < CUT else 1 - ramp(f, CUT, CUT + 5))

for k in (1, 2, 3, 4):
    sh.marker('b%d' % k, lambda f, k=k: D.hero[k]['top'], 0, CUT - 1)
sh.marker('pulse', lambda f: D.pulse_world(f, pulse_s), READER, YOUR)
sh.marker('token', lambda f: tok.matrix_world.translation + Vector((0, 0, 0.034)), STANDIN, N - 1)
sh.marker('real', lambda f: real.matrix_world.translation + Vector((0, 0, 0.034)), RISE0, N - 1)

sh.setup()
L.compositor(sh.sc)
sh.render()
