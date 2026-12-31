"""Shot `engineer` (line 5, 141 frames, START 449): "Engineers, who could build anything. Except what the business
actually needed."

The workshop. The machine runs beautifully and stacks perfect blue cubes; the engineer pawn is proud of the pile.
The camera pans to the order card on the bench: a glowing sphere. The pawn turns to it and tilts its head, and one
cube rolls off the pile and bumps the card.

    blender -b -P engineer.py -- --still 0 50 100 135 --scale 50
    blender -b -P engineer.py -- --encode
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fde_lib as L  # noqa: E402
import room_lib as R  # noqa: E402
from mathutils import Quaternion, Vector  # noqa: E402

N = 141
# words (shot-local frames = round(t * 30) - 449)
ANYTHING = 50   # "anything."
EXCEPT = 74     # "Except"
NEEDED = 125    # "needed."

sh = L.Shot('engineer', N)
ws = R.Workshop(target=(0.4, 0.2, 0.5))
c = ws.c
R.blink_rack(0, N - 1)

mach = R.Machine(c, loc=(-1.6, 0.35, 0.0), accent=L.BLUE)
mach.run(0, N - 1)

# ---- the order card and the engineer
card = R.OrderCard(c, (2.62, -0.42, 0.0), yaw=0.22)
eng = L.pawn('engineer', c, loc=(1.47, 0.62, 0.0))
act = R.Actor(eng)
act.bounce(ANYTHING - 3, height=0.3, dur=14)            # proud of the pile, on "anything"
act.hop([(1.77, 0.36, 0.0)], 104, 116, hops=1, height=0.22)   # turns to the card
act.bake(0, N - 1)
L.nod(eng, at=14, amp=0.14, dur=18, toward=(-1, -0.2))   # watching the cubes come
L.nod(eng, at=62, amp=0.12, dur=12, toward=(-1, -0.2))
L.tilt(eng, NEEDED - 3, NEEDED + 60, angle=0.26, toward=(1, -0.25), ramp_frames=8)   # head tilt on "needed"

# ---- cubes: a pyramid that keeps growing
S = 0.24
PY, PX = 0.35, 0.1            # pile: y of the centre line, x of the first column
LZ = 0.243


def slot(layer, row, i):
    """row: 0 back, 1 front, None = single centre row."""
    y = PY + (0.13 if row == 0 else -0.13 if row == 1 else 0.0)
    return Vector((PX + layer * 0.13 + i * 0.26, y, S / 2 + layer * LZ))


placed = [slot(0, r, i) for r in (0, 1) for i in range(4)] + [slot(1, 0, i) for i in range(3)]
arrive = [slot(1, 1, i) for i in (2, 1, 0)] + [slot(2, 0, i) for i in (1, 0)] + [slot(2, 1, i) for i in (1, 0)]
arrive += [slot(3, 0, 0), slot(0, 0, 4), slot(3, 1, 0), slot(3, 1, 0), slot(0, 1, 4)]
ROGUE = 9                     # the 10th arrival does not stay
LAND0, EVERY, ARC = 7, 12, 9  # arrival i lands on frame LAND0 + EVERY * i, after an arc of ARC frames off the belt
RIDE = mach.ride_frames()
n_dyn = len(arrive) + 3       # three more are still on the belt when the shot ends
cubes = R.make_cubes(c, len(placed) + n_dyn, S)
rnd = __import__('random').Random(11)
for o, p in zip(cubes, placed):
    o.location = p + Vector((rnd.uniform(-0.006, 0.006), rnd.uniform(-0.006, 0.006), 0))
    o.rotation_quaternion = Quaternion((0, 0, 1), rnd.uniform(-0.035, 0.035))

# the rogue cube: lands on top, twists, tumbles down the front of the pile and rolls to the card
STOP = Vector((2.13, -0.35, S / 2))                       # where it comes to rest against the card
RDIR = Vector((1.0, -0.3, 0.0)).normalized()
P0 = STOP - RDIR * (S * 4)                                # four quarter-turns before that
T_TIP, T_GROUND, T_BUMP = 119, 124, 132   # it landed on 115
roll = R.roll_fn(P0, RDIR, S, 4)
QY = Quaternion((0, 1, 0), math.pi)                       # every arrival lands after half a forward flip
RYAW = math.atan2(RDIR.y, RDIR.x)
RAX = Vector((-RDIR.y, RDIR.x, 0))


def cube_fn(i):
    land = LAND0 + EVERY * i
    leave = land - ARC                                    # frame it leaves the end of the belt
    spawn = leave - RIDE
    tgt = arrive[i] if i < len(arrive) else None
    jit = Quaternion((0, 0, 1), rnd.uniform(-0.04, 0.04))
    a = mach.wp((mach.END_X + 0.05, 0, mach.BELT_Z + S / 2))

    def fn(f):
        if f < spawn:
            return mach.wp((mach.PORT_X, 0, mach.BELT_Z + S / 2)), Quaternion(), 0.0001
        if f <= leave or tgt is None:
            return mach.wp(mach.ride(f, spawn, S / 2)), Quaternion(), L.ease(f, spawn, spawn + 4)
        if f < land:
            u = (f - leave) / float(ARC)
            p = a.lerp(tgt, 0.35 * u + 0.65 * L.smooth(u))
            hgt = 0.15 + 0.3 * max(0.0, tgt.z - a.z)
            p.z = L.lerp(a.z, tgt.z, u) + 4 * hgt * u * (1 - u) * (1 - 0.35 * u)
            return p, jit @ Quaternion((0, 1, 0), math.pi * L.smooth(u) ** 0.8), 1.0
        w = f - land
        settle = Vector((0, 0, 0.035 * math.sin(math.pi * min(1.0, w / 4.0)) * (1 - min(1.0, w / 4.0))))
        if i != ROGUE or f < T_TIP - 3:
            return tgt + settle, jit @ QY, 1.0
        if f < T_TIP:                                      # it twists on the top, off balance
            e = L.ease(f, T_TIP - 3, T_TIP)
            return tgt + Vector((0.05 * e, -0.03 * e, 0.0)), Quaternion((0, 0, 1), RYAW * e) @ jit @ QY, 1.0
        if f < T_GROUND:                                   # one full turn down the front of the pile
            u = (f - T_TIP) / float(T_GROUND - T_TIP)
            s0 = tgt + Vector((0.05, -0.03, 0.0))
            p = s0.lerp(P0, u)
            p.z = L.lerp(s0.z, P0.z, u ** 1.7) + 0.12 * math.sin(math.pi * u)
            return p, Quaternion(RAX, 2 * math.pi * u) @ Quaternion((0, 0, 1), RYAW) @ jit @ QY, 1.0
        s = 4 * (1 - (1 - L.ramp(f, T_GROUND, T_BUMP)) ** 1.7)
        p, q = roll(s)
        back = 0.012 * math.sin(math.pi * L.ramp(f, T_BUMP, T_BUMP + 5))   # a little recoil off the card
        return p - RDIR * back, q @ jit @ QY, 1.0
    return fn


for k in range(n_dyn):
    R.bake_pose(cubes[len(placed) + k], cube_fn(k), 0, N - 1)

# the card rocks when the cube hits it, and its sphere pulses a little brighter on "needed"
L.bake(card.rock, 'rotation_euler',
       lambda f: (0.0, 0.0 if f < T_BUMP else 0.085 * math.exp(-(f - T_BUMP) / 7.0) * math.sin((f - T_BUMP) * 0.85), 0.0),
       T_BUMP - 1, N)
card.orb.bake(lambda f: 1.0 + 0.08 * math.sin(f * 0.16) + 0.55 * L.flare(f, NEEDED, 3, 22, 0.35), 0, N - 1)

# ---- camera: the machine and its pile, then a pan to the card on "Except"
LENS = 70
A = dict(look=Vector((-0.5, 0.1, 0.42)), w=5.4, elev=23.0, az=9.0, focus=Vector((-0.9, -0.1, 0.55)))
B = dict(look=Vector((1.42, -0.1, 0.34)), w=4.3, elev=21.0, az=2.0, focus=Vector((2.2, -0.2, 0.45)))
cam = L.camera('cam', c)


def cam_fn(f):
    e = L.smoother(L.ramp(f, EXCEPT - 3, EXCEPT + 33))
    drift = (f - 70) * 0.0032
    look = A['look'].lerp(B['look'], e) + Vector((drift, 0, 0))
    w = L.lerp(A['w'], B['w'], e) - 0.0016 * f
    pos = R.orbit(look, R.width_dist(w, LENS), L.lerp(A['elev'], B['elev'], e), L.lerp(A['az'], B['az'], e))
    return dict(pos=pos, look=look, lens=LENS, fstop=6.3, focus=A['focus'].lerp(B['focus'], e), rise=150)


L.bake_cam(cam, cam_fn, 0, N - 1)
sh.segment(0, N - 1, cam, [c])
sh.marker('cubes', lambda f: Vector((0.49, PY, 1.0)))
sh.marker('card', card.top)
sh.marker('eng', eng.head)
sh.setup()
sh.sc.world.mist_settings.start, sh.sc.world.mist_settings.depth = 27.0, 22.0
L.compositor(sh.sc)
sh.render()
print('SEC_PER_FRAME %s' % sh.sec_per_frame)
