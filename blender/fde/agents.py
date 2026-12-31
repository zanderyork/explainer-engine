"""Shot `agents` (line 13, 163 frames, START 1680): "And they don't type every line. They direct coding agents.
That's the expectation now."

The workshop at night. The fde pawn stands on a small podium like a conductor; seven agent drones build a new
machine by themselves (carrying parts in, welding, fitting gears, writing lines of amber light on its panels). A
keyboard lies dark and unused in the foreground. On "direct" the pawn tilts left and a group of drones swings left
to work there, then right; on "expectation" the machine completes, lights up amber and every drone turns to the pawn.

    blender -b -P agents.py -- --still 10 60 75 90 140 --scale 50
    blender -b -P agents.py -- --encode
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fde_lib as L  # noqa: E402
import room_lib as R  # noqa: E402
from fde_lib import MB, col  # noqa: E402
from mathutils import Vector  # noqa: E402

N = 163
# words (shot-local frames = round(t * 30) - 1680)
TYPE = 19        # "type"
DIRECT = 65      # "direct"
AGENTS = 91      # "agents."
EXPECT = 127     # "expectation"

sh = L.Shot('agents', N)
ws = R.Workshop(night=True, target=(0.3, 0.1, 0.5))
c = ws.c
R.blink_rack(0, N - 1)
for k_, m_ in (('key', 0.4), ('soft', 0.45), ('top', 0.55), ('fill', 0.7)):       # night
    ws.lights[k_].data.energy *= m_

M = Vector((0.95, 0.55, 0.0))
mach = R.Machine(c, loc=M, accent=L.AMBER)
mach.run(0, N - 1, power=lambda f: L.ease(f, EXPECT - 1, EXPECT + 4))


def mp(p):
    return M + Vector(p)


# ---- the conductor, the podium, the keyboard nobody is using
POD = Vector((-1.6, -0.5, 0.0))
R.podium(c, POD)
fde = L.pawn('fde', c, loc=POD + Vector((0, 0, 0.22)))
HEAD = POD + Vector((0, 0, 0.22 + 0.9))
R.keyboard(c, (-0.1, -1.2, 0.0), yaw=0.1)
L.tilt(fde, DIRECT, DIRECT + 15, angle=0.27, toward=(-1, 0), ramp_frames=6)        # "direct": left...
L.tilt(fde, DIRECT + 15, DIRECT + 32, angle=0.27, toward=(1, 0), ramp_frames=6)   # ...and right
act = R.Actor(fde)
act.bounce(EXPECT + 3, height=0.2, dur=12)
act.bake(0, N - 1)
L.nod(fde, at=30, amp=0.12, dur=14, toward=(1, 0.4))
fde.bake_glow(lambda f: 0.6 + 0.3 * L.flare(f, DIRECT + 3, 3, 10) + 0.3 * L.flare(f, DIRECT + 18, 3, 10)
              + 0.5 * L.flare(f, EXPECT, 3, 30, 0.25), 0, N - 1)


# ---- parts that are flown in
def fly_part(key, off, f0, f1, wob=0.025):
    o, rest = mach.parts[key], mach.rest[key]
    off = Vector(off)

    def loc(f):
        exy = 1 - L.smoother(L.ramp(f, f0, f0 + (f1 - f0) * 0.72))
        ez = 1 - L.smoother(L.ramp(f, f0 + (f1 - f0) * 0.3, f1))
        v = Vector((off.x * exy, off.y * exy, off.z * ez + wob * math.sin(f * 0.31) * min(1.0, ez * 5)))
        return rest + v
    L.bake(o, 'location', lambda f: tuple(loc(f)), -1, N)
    return loc


conv = fly_part('conveyor', (2.7, -0.35, 1.5), -12, 34)
hop_ = fly_part('hopper', (-0.7, -0.6, 1.5), 4, 48)
g1 = fly_part('gear1', (0.25, -1.1, 0.75), 14, 48, wob=0.015)
pipes = fly_part('pipes', (-1.5, -0.9, 0.95), 18, 58)
# the last gear waits on the bench, flat, and is fitted just before the machine wakes
g2o, g2rest, g2ph = mach.parts['gear2'], mach.rest['gear2'], mach.gears[2][1]
G2B = Vector((2.55, -1.1, 0.03)) - M
PICK, PLACE = 104, 122


def g2loc(f):
    e = L.smoother(L.ramp(f, PICK, PLACE - 2))
    p = G2B.lerp(g2rest + Vector((0, -0.12, 0)), e)
    p.z += 0.5 * math.sin(math.pi * e) + 0.015 * math.sin(f * 0.31) * (0 < e < 1)
    return p.lerp(g2rest, L.ease(f, PLACE - 3, PLACE))


L.bake(g2o, 'location', lambda f: tuple(g2loc(f)), -1, N)
L.bake(g2o, 'rotation_euler', lambda f: (math.pi / 2 * (1 - L.ease(f, PICK + 3, PLACE - 6)), -g2ph, 0.0), -1, EXPECT - 2)


# ---- lines of code-like light written on the panels
g_code = L.emissive('code_g', L.AMBER, 6.5)
rows = []


def code_row(x0, x1, y, z, f0, f1, seed, h=0.02, parent=None):
    rnd = random.Random(seed)
    x = x0 + rnd.choice((0.0, 0.03, 0.06))
    while x < x1 - 0.05:
        w = min(rnd.choice((0.05, 0.08, 0.12, 0.17)), x1 - x)
        mb = MB()
        mb.box((w, 0.006, h), (w / 2, 0, 0), g_code.mat)
        o = mb.obj('code', c, bevel=0, loc=(x, y, z), parent=parent or mach.root, wn=False)
        o.visible_shadow = False
        fa = f0 + (x - x0) / (x1 - x0) * (f1 - f0)
        fb = max(fa + 1.0, f0 + (x + w - x0) / (x1 - x0) * (f1 - f0))
        L.bake(o, 'scale', lambda f, fa=fa, fb=fb: (max(0.0001, L.ramp(f, fa, fb)), 1, 1), int(fa) - 2, int(fb) + 2)
        x += w + 0.028
    rows.append((f0, f1, Vector((x0, y, z)), Vector((x1, y, z))))


def writer(my_rows):
    """World point the writing drone's beam is on at frame f."""
    def fn(f):
        cur = my_rows[0]
        for r in my_rows:
            if f >= r[0]:
                cur = r
        return mp(cur[2].lerp(cur[3], L.ramp(f, cur[0], cur[1])))
    return fn


BAY_Y = -0.438
bay = [(-1.08, -0.24, 0.848), (-1.08, -0.8, 0.79), (-1.08, -0.84, 0.745), (-0.58, -0.22, 0.41), (-0.58, -0.22, 0.36),
       (-0.6, -0.22, 0.31), (-1.08, -0.22, 0.264)]
t = 12
n0 = len(rows)
for i, (xa, xb, z) in enumerate(bay):
    d = 4 + int((xb - xa) * 12)
    code_row(xa, xb, BAY_Y, z, t, t + d, 20 + i)
    t += d + 2
code_row(-1.3, 1.3, -0.503, 0.05, t + 2, EXPECT - 9, 40, h=0.024)
rows_d5 = rows[n0:]
n1 = len(rows)
t = 40
for i, z in enumerate((0.52, 0.46, 0.3, 0.24)):
    code_row(0.15, 0.4, -0.304, z, t, t + 5, 50 + i)
    t += 6
code_row(0.16, 1.3, -0.254, 0.352, t + 2, EXPECT - 12, 60, h=0.026, parent=mach.parts['conveyor'])
rows_d1 = rows[n1:]
L.bake_glow(g_code, 0, N, gain=lambda f: 0.8 + 0.12 * math.sin(f * 0.5) + 1.1 * L.flare(f, EXPECT, 2, 24, 0.5))


# ---- the drones
def track(keys):
    ks = [(f, Vector(p)) for f, p in keys]

    def fn(f):
        if f <= ks[0][0]:
            return ks[0][1].copy()
        for (fa, pa), (fb, pb) in zip(ks[:-1], ks[1:]):
            if f <= fb:
                return pa.lerp(pb, L.smooth((f - fa) / float(fb - fa)))
        return ks[-1][1].copy()
    return fn


def switch(parts):
    """parts: [(from_frame, fn)] -> fn that uses the last one whose frame has come, blending over 6 frames."""
    def fn(f):
        out = Vector(parts[0][1](f))
        for f0, g in parts[1:]:
            e = L.ease(f, f0, f0 + 6)
            if e > 0:
                out = out.lerp(Vector(g(f)), e)
        return out
    return fn


drones = [R.Drone(c, 'drone%d' % i, scale=1.3) for i in range(7)]
FIN0, FIN1 = EXPECT - 7, EXPECT + 2                          # they gather and turn to the conductor
FORM = [mp(p) for p in ((1.8, -0.2, 1.5), (1.4, -0.8, 0.95), (-0.8, 0.0, 2.1), (0.55, -0.25, 2.0), (-0.15, 0.25, 2.4),
                        (1.2, 0.1, 2.15), (-1.3, -0.7, 1.5))]
WL, WR = mp((-1.33, 0.05, 0.55)), mp((1.3, 0.0, 0.45))       # where the group works on "left" and on "right"
SL0, SL1, SR0, SR1 = DIRECT + 2, DIRECT + 14, DIRECT + 17, DIRECT + 31
GROUP = {0: (Vector((-0.5, -0.5, 0.3)), Vector((0.5, -0.45, 0.4))),
         2: (Vector((0.05, -0.4, 0.95)), Vector((-0.15, -0.45, 0.95))),
         4: (Vector((-0.55, -0.1, 1.0)), Vector((0.45, -0.1, 1.05))),
         6: (Vector((-0.15, -0.85, 0.5)), Vector((0.0, -0.85, 0.5)))}


def conducted(i, home):
    """home(f) with the swing to the left and then to the right laid over it."""
    lo, ro = GROUP[i]

    def fn(f):
        sl = L.ease(f, SL0, SL0 + 6) * (1 - L.ease(f, SL1, SL1 + 7))
        sr = L.ease(f, SR0, SR0 + 7) * (1 - L.ease(f, SR1, SR1 + 8))
        p = Vector(home(f))
        return p + (WL + lo - p) * sl + (WR + ro - p) * sr
    return fn


def conducted_look(i, look):
    def fn(f):
        sl = L.ease(f, SL0, SL0 + 6) * (1 - L.ease(f, SL1, SL1 + 7))
        sr = L.ease(f, SR0, SR0 + 7) * (1 - L.ease(f, SR1, SR1 + 8))
        p = Vector(look(f))
        jig = Vector((0, 0, 0.12 * math.sin(f * 0.45 + i)))
        return p + (WL + jig - p) * sl + (WR + jig - p) * sr
    return fn


def finale(i, pos, look):
    e = lambda f: L.smoother(L.ramp(f, FIN0 + i % 3, FIN1 + i % 3))  # noqa: E731
    return (lambda f: Vector(pos(f)).lerp(FORM[i], e(f)), lambda f: Vector(look(f)).lerp(HEAD, e(f)))


plans = {}
# 0 and 1 bring the conveyor in between them; then 0 welds its joint, 1 writes on the housing and the rail
cA, cB = Vector((0.72, 0, 0.75)), Vector((1.22, 0, 0.78))
plans[0] = (switch([(-99, lambda f: mp(conv(f) + cB)), (36, track([(36, mp((1.5, -0.55, 1.0))), (N, mp((1.5, -0.55, 1.0)))]))]),
            switch([(-99, lambda f: mp(conv(f) + Vector((1.22, 0, 0.4)))), (36, lambda f: mp((0.52, -0.3, 0.5)))]),
            lambda f: 1.0 if f < 34 else (0.0 if f < 40 else 1.0))
plans[1] = (switch([(-99, lambda f: mp(conv(f) + cA)), (36, track([(36, mp((0.7, -1.05, 0.85))), (N, mp((0.95, -1.05, 0.8)))]))]),
            switch([(-99, lambda f: mp(conv(f) + Vector((0.72, 0, 0.4)))), (37, writer(rows_d1))]),
            lambda f: 1.0 if f < 34 else (0.0 if f < 40 else 1.0))
# 2 lowers the hopper on, then checks it
hc = Vector((-0.85, 0.05, 1.3))
plans[2] = (switch([(-99, lambda f: mp(hop_(f) + hc + Vector((0, 0, 0.72)))), (50, lambda f: mp((-0.75, -0.45, 2.0)))]),
            switch([(-99, lambda f: mp(hop_(f) + hc)), (50, lambda f: mp((-0.85 + 0.3 * math.sin(f * 0.2), 0.05, 1.5)))]),
            lambda f: 1.0 if f < 47 else (0.0 if f < 54 else 0.8))
# 3 fits gear 1, watches the gear bay, then fetches the last gear from the bench
g1c = mach.rest['gear1']
plans[3] = (switch([(-99, lambda f: mp(g1(f) - g1c + g1c + Vector((0.05, -0.38, 0.22)))),
                    (50, track([(50, mp((-0.6, -0.95, 0.95))), (PICK - 9, mp((-0.5, -0.95, 0.9))),
                                (PICK, mp(G2B + Vector((-0.1, -0.2, 0.42))))])),
                    (PICK, lambda f: mp(g2loc(f) + Vector((0.0, -0.3, 0.36))))]),
            switch([(-99, lambda f: mp(g1(f))), (50, lambda f: mp((-0.6, -0.46, 0.6))), (PICK - 8, lambda f: mp(g2loc(f)))]),
            lambda f: 1.0 if (f < 47 or PICK - 2 <= f < PLACE) else 0.0)
# 4 brings the pipes
pc = Vector((-1.25, 0.12, 0.95))
plans[4] = (switch([(-99, lambda f: mp(pipes(f) + pc + Vector((0, -0.1, 0.45)))), (60, lambda f: mp((-1.35, -0.3, 1.55)))]),
            switch([(-99, lambda f: mp(pipes(f) + pc)), (60, lambda f: mp((-0.2, 0.12, 1.3)))]),
            lambda f: 1.0 if f < 57 else (0.0 if f < 64 else 0.7))
# 5 writes on the gear bay and the base
plans[5] = (track([(0, mp((-0.75, -1.25, 0.95))), (60, mp((-0.5, -1.2, 0.8))), (N, mp((0.2, -1.25, 0.55)))]),
            writer(rows_d5), lambda f: 1.0 if f >= rows_d5[0][0] else 0.0)
# 6 welds on the left
plans[6] = (track([(0, mp((-2.3, -0.6, 1.5))), (40, mp((-1.75, -0.3, 0.95))), (N, mp((-1.72, -0.35, 0.7)))]),
            track([(0, mp((-1.3, 0.12, 0.82))), (96, mp((-1.3, 0.12, 0.82))), (102, mp((-1.3, 0.12, 0.3))),
                   (N, mp((-1.3, 0.12, 0.3)))]),
            lambda f: 0.0)

for i, d in enumerate(drones):
    pos, look, beam = plans[i]
    if i in GROUP:
        pos, look = conducted(i, pos), conducted_look(i, look)
    pos, look = finale(i, pos, look)
    d.fly(pos, look, 0, N - 1, beam=lambda f, beam=beam: beam(f) * (1 - L.ease(f, FIN0 - 2, FIN0 + 2)), seed=i)

# welding: on the left pipe joint, where the group is sent, and on the conveyor joint
sp1, sp2 = R.Sparks(c, 12, 'sparkA'), R.Sparks(c, 12, 'sparkB')
W6a, W6b, W0 = mp((-1.25, 0.1, 0.82)), mp((-1.25, 0.1, 0.3)), mp((0.52, -0.3, 0.5))
sp1.bake(lambda f: W6a if f < 66 else (WL if f < 98 else W6b),
         lambda f: (48 <= f < 64) or (SL0 + 5 <= f < SL1 + 2) or (103 <= f < FIN0 - 3), 0, N - 1, seed=3)
sp2.bake(lambda f: W0 if f < 80 or f > 100 else WR,
         lambda f: (40 <= f < 62) or (SR0 + 6 <= f < SR1 + 2) or (104 <= f < FIN0 - 5), 0, N - 1, seed=5)

# ---- light: night, with a warm pool over the work and an amber wake-up on "expectation"
L.light('work', 'AREA', c, mp((-0.7, -2.6, 4.6)), 620, col('#FFD9A8'), size=2.6, target=mp((-0.5, -0.4, 0.4)))
L.light('pawn_spot', 'SPOT', c, POD + Vector((-1.2, -2.4, 4.0)), 240, col('#FFE2BD'), size=0.2, target=HEAD,
        spot=(math.radians(24), 0.6))
wake = L.light('wake', 'POINT', c, mp((-0.3, -0.7, 0.9)), 0.0, L.AMBER, size=0.5, shadow=False)
L.bake(wake.data, 'energy', lambda f: 90.0 * L.flare(f, EXPECT + 1, 3, 26, 0.45), 0, N)

# ---- camera: the unused keyboard first, then up and back to the whole orchestra
LENS = 70
K0 = dict(look=Vector((-0.5, -1.0, 0.22)), w=3.1, elev=14.0, az=-11.0, focus=Vector((-0.1, -1.2, 0.05)), fs=4.5)
K1 = dict(look=Vector((0.22, -0.08, 0.74)), w=5.55, elev=22.0, az=-9.0, focus=Vector((-0.3, -0.35, 0.7)), fs=7.0)
cam = L.camera('cam', c)


def cam_fn(f):
    e = L.smoother(L.ramp(f, TYPE - 6, TYPE + 34))
    d = (f - 50) / 110.0
    look = K0['look'].lerp(K1['look'], e) + Vector((0.2 * d, 0, 0.0))
    w = L.lerp(K0['w'], K1['w'], e) - 0.42 * max(0.0, d) - 0.004 * f * (1 - e)
    pos = R.orbit(look, R.width_dist(w, LENS), L.lerp(K0['elev'], K1['elev'], e), L.lerp(K0['az'], K1['az'], e) + 6 * d)
    return dict(pos=pos, look=look, lens=LENS, fstop=L.lerp(K0['fs'], K1['fs'], e),
                focus=K0['focus'].lerp(K1['focus'], L.smoother(L.ramp(f, TYPE + 2, TYPE + 26))), rise=150)


L.bake_cam(cam, cam_fn, 0, N - 1)
sh.segment(0, N - 1, cam, [c])
sh.marker('fde', fde.head)
sh.setup()
sh.sc.world.mist_settings.start, sh.sc.world.mist_settings.depth = 27.0, 22.0
L.compositor(sh.sc)
sh.render()
print('SEC_PER_FRAME %s' % sh.sec_per_frame)
