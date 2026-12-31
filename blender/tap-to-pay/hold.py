"""Shot `hold` (scene Hold.tsx), 270 frames, lines 17-19 of the script (59.52 s to 68.52 s).

L17 "But here's the weird part. The store hasn't been paid."
L18 "Your bank just put a hold on the money."
L19 "The real money moves later. It can take up to three days."

Run:  blender -b -P hold.py -- [--frames A B] [--scale 25|50|100] [--out DIR] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bank_lib as L  # noqa: E402
from bank_lib import (AMBER, PI, Vector, bake, bake_cam, bake_sock, bake_xform, clamp, ease, ease_in, ease_out,  # noqa: E402
                      flare, lerp, ramp, smooth, spline, vlerp)

N = 270
# Local frame of each word: round(t * 30) - round(59.52 * 30), from words.json.
WEIRD = 17     # "weird"  60.08  the cash drawer is sliding open
PAID = 79      # "paid"   62.16  overlay "$0.00 / PAID TO THE STORE"
YOUR = 103     # "Your"   62.96  cut to the vault (line 18 starts)
HOLD = 129     # "hold"   63.84  the glass dome lands over the money and locks
LATER = 196    # "later"  66.08  cut to the diorama, day 1 begins
THREE = 237    # "three"  67.44  day 3 begins; the money finally leaves the bank
DAYLEN = (THREE - LATER) / 2.0   # 20.5 frames per day, so DAY 2 lands half-way and DAY 3 on "three"
MOVE0, MOVE1 = THREE + 3, N - 8  # the money pulse: building 4 to the cafe

sh = L.Shot('hold', N)
C = L.Counter()
V = L.Vault()
D = L.Diorama()

# ------------------------------------------------------------------ counter: the empty cash drawer
C.cash_drawer((0, 0.1, 0))
C.reader((-0.36, 0.33, 0), 0.35)
C.state_a.scale = (0.001, 0.001, 0.001)      # the reader behind still shows APPROVED
C.state_b.scale = (1, 1, 1)
C.g_screen.tint.default_value = 1.0
C.g_led.tint.default_value = 1.0
C.g_led.gain.default_value = 9.0
C.screen_light.data.energy = 0.05
C.screen_light.data.color = L.GREEN[:3]
for o, g in C.rings:
    o.scale = (0.001, 0.001, 0.001)
for lo, t in ((C.key, (0, -0.32, 0.05)), (C.rim, (0, -0.25, 0.05)), (C.fill, (0, -0.3, 0.03))):
    lo.rotation_quaternion = L.look_quat(lo.location, t)
C.key.data.energy = 62.0
C.rim.data.energy = 75.0   # a blue edge so the black case reads against the dark counter
C.fill.data.energy = 9.0
C.key.data.color = L.col('#FFD9A8')[:3]
C.rim.location = (0.75, 0.75, 0.5)
C.rim.rotation_quaternion = L.look_quat(C.rim.location, (0, -0.2, 0.05))
bake(C.tray, 'location', lambda f: (0, -0.31 * ease_out(f, WEIRD - 4, WEIRD + 26, 2.6), 0), -1, YOUR)
c_pos = spline([(0, (0.16, -1.06, 0.5)), (WEIRD + 26, (0.1, -1.0, 0.9)), (PAID, (0.06, -0.92, 1.08)), (YOUR, (0.04, -0.88, 1.13))])
c_look = spline([(0, (0.0, -0.26, 0.06)), (WEIRD + 26, (0.0, -0.3, 0.04)), (YOUR, (0.0, -0.31, 0.03))])


def counter_cam(f):
    return dict(pos=c_pos(f), look=c_look(f), lens=50, fstop=2.8, focus=(0, -0.32, 0.04), rise=lerp(60, 120, ease(f, 0, 50)))


cam_c = L.camera('cam_counter', C.c, clip=(0.02, 40))
bake_cam(cam_c, counter_cam, 0, YOUR - 1)

# ------------------------------------------------------------------ vault: the hold
V.drawer()
dome = V.money()
V.hinge.rotation_euler = (0, 0, -math.radians(112))
V.key.location = (-0.42, 0.5, 0.72)
V.aim(V.money_pt, key=7.0, rim=9.0)
V.key.data.spot_size = math.radians(40)
dome_home = dome.location.copy()
bake(dome, 'location', lambda f: dome_home + Vector((0, 0, 0.44 * (1 - ease_in(f, HOLD - 14, HOLD, 2.0)))), YOUR - 1, LATER)
bake_sock(V.g_hold.gain, lambda f: 0.0 if f < HOLD - 1 else flare(f, HOLD, 1, 9, 0.5) * 1.5, YOUR - 1, LATER)
coin_fill = L.light('coin_fill', 'POINT', V.c, (0.25, 0.62, 0.5), 0.5, L.col('#FFE2B8'), size=0.05, shadow=False)
coin_fill.data.specular_factor = 0.0  # no round hot spots in the dome
V.key.data.specular_factor = 0.2
v_pos = spline([(YOUR, (0.15, 0.33, 0.6)), (HOLD + 16, (0.07, 0.37, 0.575)), (LATER, (-0.03, 0.42, 0.55))])


def vault_cam(f):
    return dict(pos=v_pos(f), look=(0.0, 0.9, 0.262), lens=50, fstop=2.8, focus=(0, 0.88, 0.25), rise=120)


cam_v = L.camera('cam_vault', V.c, clip=(0.005, 40))
bake_cam(cam_v, vault_cam, YOUR, LATER - 1)

# ------------------------------------------------------------------ diorama: three days pass, then the money moves
def sun(f):
    """Daylight level 0..1: three days of DAYLEN frames, the sun up for the first two thirds of each."""
    if f < LATER or f >= LATER + 3 * DAYLEN:
        return 0.0
    q = (((f - LATER) / DAYLEN) % 1.0) / 0.66
    return math.sin(PI * q) ** 0.8 if q < 1.0 else 0.0


def sun_q(f):
    return clamp((((f - LATER) / DAYLEN) % 1.0) / 0.66) if f < LATER + 3 * DAYLEN else 1.0


sun_l = L.light('dio_sun', 'AREA', D.c, (0, -0.9, 2.3), 0.0, L.col('#FFF1DC'), size=0.22, target=(0, 0, 0))
sun_l.rotation_mode = 'XYZ'
# an arc over the board from the left to the right; the light keeps facing the board centre
def sun_pos(f):
    return (-2.1 * math.cos(PI * sun_q(f)), 0.8, 0.25 + 1.7 * math.sin(PI * sun_q(f)))


bake(sun_l, 'location', sun_pos, LATER - 1, N)
bake(sun_l, 'rotation_euler', lambda f: L.look_quat(sun_pos(f), (0, 0, 0)).to_euler('XYZ')[:], LATER - 1, N)
bake(sun_l.data, 'energy', lambda f: 560.0 * sun(f), LATER - 1, N)
bake(sun_l.data, 'color', lambda f: L.mixc(L.col('#FF9E5A')[:3], L.col('#FFF4E4')[:3], sun(f) ** 1.5), LATER - 1, N)
bake(D.key.data, 'energy', lambda f: 260.0 * (1 - 0.85 * sun(f)), LATER - 1, N)
bake(D.rim.data, 'energy', lambda f: 60.0 * (1 - 0.6 * sun(f)), LATER - 1, N)
bg = sh.sc.world.node_tree.nodes['Background']
bake_sock(bg.inputs['Strength'], lambda f: 0.35 + 0.3 * sun(f), LATER - 1, N)


def dim(f):
    return 1 - 0.93 * smooth(sun(f) * 1.6)


s1, a2, l2 = D.s_leave[1], D.s_reach[2], D.s_leave[2]
a3, l3, a4 = D.s_reach[3], D.s_leave[3], D.s_reach[4]


def pulse_s(f):
    return lerp(a4, s1, smooth(ramp(f, MOVE0, MOVE1)))


def pulse_on(f):
    s = pulse_s(f)
    if f < MOVE0 or f > MOVE1 or a3 <= s <= l3 or a2 <= s <= l2:
        return 0.0
    return min(1.0, ramp(f, MOVE0, MOVE0 + 2))


def frame_at(s_target):
    f = float(MOVE0)
    while f < MOVE1 and pulse_s(f) > s_target:
        f += 0.1
    return f


F3, F2 = frame_at((a3 + l3) / 2), frame_at((a2 + l2) / 2)
D.animate_pulse(pulse_s, pulse_on, LATER - 1, N, direction=-1.0, energy=1.3, tail=0.09)
D.l_lit.default_value = 0.8
D.animate_hero(4, LATER - 1, N, lambda f: 0.8 * flare(f, MOVE0, 2, 8), dim=dim)
D.animate_hero(3, LATER - 1, N, lambda f: 0.6 * flare(f, F3, 1.5, 7), dim=dim)
D.animate_hero(2, LATER - 1, N, lambda f: 0.6 * flare(f, F2, 1.5, 7), dim=dim)
D.animate_hero(1, LATER - 1, N, lambda f: flare(f, MOVE1, 2, 12, 0.6), dim=dim, boost=2.6)
for g in D.g_fill + [D.g_street]:
    bake_sock(g.gain, dim, LATER - 1, N)
for lo in D.lamp_lights:
    bake(lo.data, 'energy', lambda f: 0.012 * dim(f), LATER - 1, N)
d_pos = spline([(LATER, (0.16, -2.3, 1.78)), (N, (0.04, -2.08, 1.62))])


def dio_cam(f):
    return dict(pos=d_pos(f), look=(0.0, -0.02, 0.02), lens=47, fstop=2.2, focus=(0, -0.1, 0.03), rise=130)


cam_d = L.camera('cam_diorama', D.c, clip=(0.01, 40))
bake_cam(cam_d, dio_cam, LATER, N - 1)

# ------------------------------------------------------------------ segments and markers
sh.segment(0, YOUR - 1, cam_c, [C.c])
sh.segment(YOUR, LATER - 1, cam_v, [V.c])
sh.segment(LATER, N - 1, cam_d, [D.c])
sh.marker('drawer', lambda f: C.tray_centre(), 0, YOUR - 1)
sh.marker('money', lambda f: V.dome_top, YOUR, LATER - 1)
sh.marker('b1', lambda f: D.hero[1]['top'], LATER, N - 1)
sh.marker('b4', lambda f: D.hero[4]['top'], LATER, N - 1)

sh.setup()
L.compositor(sh.sc)
sh.render()
