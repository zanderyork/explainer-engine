"""Shot `check` (scene Check.tsx), 216 frames, lines 15-16 of the script (52.32 s to 59.52 s).

L15 "Your bank checks the code, checks your balance, and says yes."
L16 "The answer races back the same way, and the reader beeps."

Run:  blender -b -P check.py -- [--frames A B] [--scale 25|50|100] [--out DIR] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bank_lib as L  # noqa: E402
from bank_lib import (AMBER, GREEN, PI, Vector, bake, bake_cam, bake_sock, bake_xform, clamp, ease, ease_in,  # noqa: E402
                      ease_out, flare, lerp, ramp, smooth, spline, vlerp)

N = 216
# Local frame of each word: round(t * 30) - round(52.32 * 30), from words.json.
CODE = 28      # "code"     53.28  the ring scans the code tile, it turns green
BALANCE = 60   # "balance"  54.32  the scale's meter reads full and turns green
YES = 86       # "yes"      55.20  green floods the vault, the answer launches
RACES = 127    # "races"    56.56  cut to the diorama: the green pulse tears back down the line
READER = 180   # "reader"   58.32  cut to the payment reader on the cafe counter
BEEPS = 189    # "beeps"    58.64  the screen flips to the tick and APPROVED

sh = L.Shot('check', N)
V = L.Vault()
D = L.Diorama(pulse_color=GREEN)
C = L.Counter()

# ------------------------------------------------------------------ vault: code, balance, yes
tok, real = V.cards()
V.drawer()
V.tile()
V.scale()
comet = V.comet(GREEN)
V.hinge.rotation_euler = (0, 0, -math.radians(112))  # the round door stands open
props_key = L.light('props_key', 'SPOT', V.c, (-0.34, 0.25, 0.7), 5.0, L.col('#FFEBD2'), size=0.06,
                    target=(0.04, 0.8, 0.26), spot=(math.radians(50), 0.8))
for side, o in ((-1, tok), (1, real)):
    loc, rot = V.card_pose(side)
    bake_xform(o, -1, RACES + 1, loc=lambda f, loc=loc, side=side: loc + Vector((0, 0, 0.0025 * math.sin(f * 0.12 + side))),
               rot=lambda f, rot=rot: rot)
V.link.location = (0, V.CARD_Y - 0.004, V.CARD_Z)
V.link.scale = (0.03, 1, 1)
V.g_link.gain.default_value = 0.35
V.g_real_text.gain.default_value = 0.0
V.scan_light.data.specular_factor = 0.0  # no hot spot on the tile's glass

# the code tile: a ring of light scans down over it, landing on "code"
S0, S1 = CODE - 9, CODE + 3
tz = V.tile_loc.z
bake_xform(V.scan, -1, RACES, loc=lambda f: (V.tile_loc.x, V.tile_loc.y, tz + 0.052 - 0.104 * ease(f, S0, S1)),
           scale=lambda f: 0.001 if (f < S0 - 3 or f > S1 + 5) else min(ramp(f, S0 - 3, S0), 1 - ramp(f, S1, S1 + 5)) + 0.001)
bake_sock(V.g_scan.tint, lambda f: ramp(f, CODE - 1, CODE + 1), 0, RACES)
for g in (V.g_code, V.g_code_edge):
    bake_sock(g.tint, lambda f: ramp(f, CODE - 2, CODE), 0, RACES)
    bake_sock(g.gain, lambda f: 0.8 + 1.6 * flare(f, CODE, 2, 8), 0, RACES)
bake(V.scan_light.data, 'energy', lambda f: 0.22 * flare(f, CODE, 3, 8), 0, RACES)
bake(V.scan_light.data, 'color', lambda f: L.mixc(AMBER[:3], GREEN[:3], ramp(f, CODE - 2, CODE)), 0, RACES)

# the scale: the meter fills, then reads full and turns green on "balance"
for i, g in enumerate(V.g_meter):
    on = BALANCE - 17 + 2 * i
    bake_sock(g.gain, lambda f, on=on: (0.0 if f < on else 0.85 + 0.5 * flare(f, on, 0.5, 3)) + 1.3 * flare(f, BALANCE, 1, 8), 0, RACES)
    bake_sock(g.tint, lambda f: ramp(f, BALANCE - 1, BALANCE + 1), 0, RACES)
bake(V.scale_light.data, 'energy', lambda f: 0.06 * ramp(f, BALANCE - 17, BALANCE - 2) + 0.3 * flare(f, BALANCE, 1.5, 9), 0, RACES)
bake(V.scale_light.data, 'color', lambda f: L.mixc(AMBER[:3], GREEN[:3], ramp(f, BALANCE - 1, BALANCE + 1)), 0, RACES)

# "yes": green floods the vault and a green pulse launches out through the door
for g in V.practicals:
    g.tint_color.default_value = (*GREEN[:3], 1)
    bake_sock(g.tint, lambda f: ramp(f, YES - 1, YES + 3), 0, RACES)
    bake_sock(g.gain, lambda f: 1.0 + 1.4 * flare(f, YES + 2, 3, 14, 0.5), 0, RACES)
bake(V.flood.data, 'energy', lambda f: 16.0 * flare(f, YES + 2, 3, 16, 0.55), 0, RACES)
bake(V.ring_light.data, 'color', lambda f: L.mixc(AMBER[:3], GREEN[:3], ramp(f, YES - 1, YES + 3)), 0, RACES)
LAUNCH = YES + 6


def cam_y(f):
    return lerp(0.03, 0.13, ramp(f, 0, YES + 6)) + 0.1 * ramp(f, YES + 6, RACES) - 1.66 * ease_in(f, YES + 4, RACES, 2.2)


def comet_loc(f):
    y = 0.96 - (0.96 - cam_y(RACES)) * ease_in(f, LAUNCH, RACES, 2.0)
    return (0.0, y, lerp(0.415, 0.385, ramp(f, LAUNCH, RACES)))


bake_xform(comet, YES - 2, RACES + 1, loc=comet_loc,
           scale=lambda f: 0.001 + ease_out(f, YES, YES + 5) * (1 + 0.15 * math.sin(f * 1.3)))
bake(V.comet_light.data, 'energy', lambda f: 0.7 * ease_out(f, YES, YES + 5), 0, RACES)


def vault_cam(f):
    y = cam_y(f)
    k = ease(f, YES + 6, RACES - 6)
    look = vlerp(Vector((0.0, 0.9, 0.325)), Vector((0, 0.7, 0.37)), k)
    pos = Vector((lerp(-0.03, 0.03, ease(f, 0, YES + 10)) * (1 - k), y, lerp(0.4, 0.375, k)))
    focus = vlerp(Vector((0, 0.8, 0.3)), Vector(comet_loc(f)), ease(f, YES + 2, YES + 14))
    return dict(pos=pos, look=look, lens=37, fstop=3.2, focus=focus, rise=lerp(150, 110, k))


cam_v = L.camera('cam_vault', V.c, clip=(0.005, 40))
bake_cam(cam_v, vault_cam, 0, RACES - 1)

# ------------------------------------------------------------------ diorama: the answer races back
s1, a2, l2 = D.s_leave[1], D.s_reach[2], D.s_leave[2]
a3, l3, a4 = D.s_reach[3], D.s_leave[3], D.s_reach[4]
RUN = 22  # frames from building 4 to the cafe: well under a second


def pulse_s(f):
    k = ramp(f, RACES, RACES + RUN)
    return lerp(a4, s1, 0.5 * k + 0.5 * smooth(k))


def pulse_on(f):
    s = pulse_s(f)
    if f < RACES or f > RACES + RUN or a3 <= s <= l3 or a2 <= s <= l2:
        return 0.0
    return 1.0


def frame_at(s_target):
    f = float(RACES)
    while f < RACES + RUN and pulse_s(f) > s_target:
        f += 0.1
    return f


F3, F2, F1 = frame_at((a3 + l3) / 2), frame_at((a2 + l2) / 2), RACES + RUN
D.animate_pulse(pulse_s, pulse_on, RACES - 1, READER, direction=-1.0, energy=1.4, tail=0.2)
D.l_lit.default_value = 0.6
D.animate_hero(4, RACES - 1, READER, lambda f: flare(f, RACES, 0.6, 9, 0.1), color=GREEN, boost=2.4)
D.animate_hero(3, RACES - 1, READER, lambda f: flare(f, F3, 1.5, 9, 0.1), color=GREEN, boost=2.4)
D.animate_hero(2, RACES - 1, READER, lambda f: flare(f, F2, 1.5, 9, 0.1), color=GREEN, boost=2.4)
D.animate_hero(1, RACES - 1, READER, lambda f: flare(f, F1, 1.5, 14, 0.6), color=GREEN, boost=2.6)

d_pos = spline([(RACES, (0.52, 1.46, 0.98)), (RACES + RUN, (0.42, 1.24, 0.9)), (READER, (0.33, 1.02, 0.82))])
d_look = spline([(RACES, (0.04, 0.12, 0.0)), (RACES + RUN, (-0.06, -0.18, 0.0)), (READER, (-0.11, -0.3, 0.0))])


def dio_cam(f):
    pw = D.pulse_world(f, pulse_s)
    focus = vlerp(pw, Vector((L.HERO_XY[1][0], L.HERO_XY[1][1], 0.06)), ease(f, RACES + RUN - 4, RACES + RUN + 8))
    return dict(pos=d_pos(f), look=d_look(f), lens=40, fstop=1.6, focus=focus, rise=40)


cam_d = L.camera('cam_diorama', D.c, clip=(0.01, 40))
bake_cam(cam_d, dio_cam, RACES, READER - 1)

# ------------------------------------------------------------------ counter: the reader beeps
C.reader()
C.animate_reader(READER - 1, N, BEEPS)
r_pos = spline([(READER, (0.09, -0.355, 0.262)), (N, (0.075, -0.318, 0.25))])


def reader_cam(f):
    return dict(pos=r_pos(f), look=(0.0, 0.004, 0.035), lens=60, fstop=3.2, focus=(0, 0.02, 0.05), rise=150)


cam_r = L.camera('cam_reader', C.c, clip=(0.01, 40))
bake_cam(cam_r, reader_cam, READER, N - 1)

# ------------------------------------------------------------------ segments and markers
sh.segment(0, RACES - 1, cam_v, [V.c])
sh.segment(RACES, READER - 1, cam_d, [D.c])
sh.segment(READER, N - 1, cam_r, [C.c])
sh.marker('code', lambda f: V.tile_loc + Vector((0, 0, 0.04)), 0, RACES - 1)
sh.marker('scale', lambda f: V.scale_top, 0, RACES - 1)
sh.marker('reader', lambda f: C.reader_screen_pt(), READER, N - 1)

sh.setup()
L.compositor(sh.sc)
sh.render()
