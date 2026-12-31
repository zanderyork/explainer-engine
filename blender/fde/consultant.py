"""Shot `consultant` (line 6, 166 frames, START 590): "And consultants, who knew exactly what the business needed.
And delivered a slide deck."

The boardroom. The consultant presents at the wall screen; on "exactly" the slide becomes a glowing sphere with
arrows pointing at it and the business pawns nod. On "delivered" the briefcase snaps open and slide decks fly out
into a teetering stack. The camera moves on to the pedestal where the real sphere should be: empty. The consultant
hops out of the door.

    blender -b -P consultant.py -- --still 30 60 130 160 --scale 50
    blender -b -P consultant.py -- --encode
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fde_lib as L  # noqa: E402
import room_lib as R  # noqa: E402
from mathutils import Quaternion, Vector  # noqa: E402

N = 166
# words (shot-local frames = round(t * 30) - 590)
EXACTLY = 51     # "exactly"
NEEDED = 92      # "needed."
DELIVERED = 116  # "delivered"
SLIDE = 132      # "slide"
DECK = 142       # "deck."
NOTHING = SLIDE + 18   # the red tag, a beat after "slide"

sh = L.Shot('consultant', N)
br = R.Boardroom(target=(0.8, 0.2, 0.6)).slides()
c = br.c
TT = br.TT

# ---- the people
biz = [L.pawn('business', c, loc=br.behind(x, y)) for x, y in ((-1.78, 1.3), (-0.82, 1.38), (0.14, 1.3))]
con = L.pawn('consultant', c, loc=(1.95, 1.5, 0.0))
act = R.Actor(con)
act.bounce(34, height=0.16, dur=11)
act.bounce(NEEDED - 3, height=0.2, dur=12)                                   # a flourish on "needed"
# out of the door, round the open leaf
act.hop([(2.9, 1.55, 0), (3.85, 1.9, 0), (3.9, 3.1, 0), (5.6, 3.4, 0)], 139, 166, hops=7, height=0.26, lean=0.2)
act.bake(0, N - 1)
L.tilt(con, 6, 30, angle=0.2, toward=(-1, 0.2), ramp_frames=7)                # gestures at the slide
L.nod(con, at=EXACTLY, amp=0.2, dur=14, toward=(-1, -0.2))                    # "exactly": taps the point home
L.tilt(con, DELIVERED - 5, DELIVERED + 16, angle=0.24, toward=(-0.1, -1), ramp_frames=5)   # leans over the case
for i, p in enumerate(biz):
    L.nod(p, at=EXACTLY + 7 + 4 * i, amp=0.2, dur=20, times=2, toward=(0.3, -1))            # they nod
    L.tilt(p, NOTHING - 8 + 2 * i, N + 40, angle=0.16, toward=(1, -0.15), ramp_frames=9)     # ...then look for the sphere

# ---- the screen: a chart, then on "exactly" the sphere everyone agrees on
L.bake_xform(br.slide_a, 0, N, scale=lambda f: max(0.0001, 1 - L.ease(f, EXACTLY - 3, EXACTLY)))
L.bake_xform(br.slide_b, 0, N, scale=lambda f: max(0.0001, L.spring(f, EXACTLY - 1, freq=1.3, damp=7.0)))
for k, a in enumerate(br.arrows):
    L.bake(a, 'location', lambda f, k=k: (-0.6 + 0.035 * math.sin((f - EXACTLY) * 0.32 + k * 0.4) * (f > EXACTLY), 0, 0),
           EXACTLY, N)
L.bake_sock(br.dia_orb.gain, lambda f: 1.0 + 0.5 * L.flare(f, EXACTLY + 2, 3, 20, 0.3) + 0.08 * math.sin(f * 0.2), 0, N)
L.bake_glow(br.g_screen, 0, N, gain=lambda f: 1.0 + 0.6 * L.flare(f, EXACTLY, 2, 14))

# ---- the briefcase and what it delivers
CASE = Vector((1.78, 0.18, TT))
case = R.Briefcase(c, CASE, yaw=0.08)
L.bake(case.lid, 'rotation_euler', lambda f: (-1.95 * L.spring(f, DELIVERED - 1, freq=1.6, damp=6.5), 0, 0),
       DELIVERED - 2, N)
ND = 6
STACK = Vector((0.72, -0.12, TT))
LANDS = [SLIDE - 4, SLIDE + 2, SLIDE + 7, SLIDE + 12, SLIDE + 17, SLIDE + 22]   # 128 134 139 144 149 154
rnd = random.Random(8)
first = R.deck(c, 'deck0')
decks = [first] + [R.clone(first, c, 'deck%d' % k) for k in range(1, ND)]
DH = 0.09
rest = []
for k in range(ND):
    lean = 0.014 * k ** 1.35                                  # each one sits a little further off true
    rest.append((STACK + Vector((lean + rnd.uniform(-0.03, 0.03), rnd.uniform(-0.035, 0.035), DH * k)),
                 rnd.uniform(-0.3, 0.3)))


def sway(f):
    """The lean of the whole stack (radians): a kick from every landing, and a slow teeter at the end."""
    s = 0.0
    for k, t in enumerate(LANDS):
        if f >= t and k > 0:
            s += 0.012 * k * math.exp(-(f - t) / 8.0) * math.sin((f - t) * 0.75)
    s += 0.05 * L.ease(f, LANDS[-1] - 4, LANDS[-1] + 10) * math.sin((f - LANDS[-1]) * 0.2 + 0.6)
    return s


def thud(f, k):
    """How far deck k is pressed down by the ones landing on it."""
    return sum(0.014 * math.exp(-(f - t) / 2.5) for j, t in enumerate(LANDS) if j > k and f >= t)


def deck_fn(k):
    p1, yaw = rest[k]
    land = LANDS[k]
    start = (DELIVERED + 1) if k == 0 else land - 9
    p0 = CASE + Vector((0, 0, 0.03))

    def fn(f):
        if f < start:
            return p0, Quaternion((0, 0, 1), 0.08), (1.0 if k == 0 else 0.0001)
        if f < land:
            u = (f - start) / float(land - start)
            if k == 0:                                         # the first one is slid out across the glass
                e = 1 - (1 - u) ** 2.4
                p = p0.lerp(p1, e)
                p.z = p1.z + 0.03 * (1 - e) + 0.16 * math.sin(math.pi * min(1.0, u / 0.4))
                return p, Quaternion((0, 0, 1), L.lerp(0.08, yaw, e)), 1.0
            p = p0.lerp(p1, u)
            p.z = L.lerp(p0.z, p1.z, u) + (0.5 + 0.05 * k) * 4 * u * (1 - u)
            q = Quaternion((0, 0, 1), yaw - 2.4 * (1 - u)) @ Quaternion((0, 1, 0), 0.35 * math.sin(math.pi * u))
            return p, q, min(1.0, u * 5)
        ph = sway(f)
        h = p1.z - TT + DH / 2
        p = p1 + Vector((h * ph * 1.0, 0, -thud(f, k)))
        return p, Quaternion((0, 1, 0), ph) @ Quaternion((0, 0, 1), yaw), 1.0
    return fn


for k, o in enumerate(decks):
    R.bake_pose(o, deck_fn(k), 0, N - 1)

# ---- the empty pedestal: its ring goes red a beat after "slide"
br.ped.ring.tint_color.default_value = (*L.col('#FF2222')[:3], 1)
L.bake_glow(br.ped.ring, 0, N, gain=lambda f: 0.5 - 0.3 * L.ease(f, NOTHING - 3, NOTHING + 2) + 0.22 * L.flare(f, NOTHING, 3, 30, 0.6),
            tint=lambda f: L.ease(f, NOTHING - 3, NOTHING + 2))
br.ped.glow.data.color = L.RED[:3]
L.bake(br.ped.glow.data, 'energy', lambda f: 9.0 * L.flare(f, NOTHING, 3, 30, 0.5), 0, N)

# ---- camera: the presentation, then along the table to the pedestal on "slide"
LENS = 70
A = dict(look=Vector((0.12, 0.45, 0.8)), w=4.9, elev=15.0, az=-5.0, focus=Vector((0.4, 1.3, 0.8)))
B = dict(look=Vector((1.8, 0.2, 0.66)), w=4.95, elev=17.0, az=4.0, focus=Vector((2.2, 0.0, 0.7)))
cam = L.camera('cam', c)


def cam_fn(f):
    e = L.smoother(L.ramp(f, DELIVERED + 2, SLIDE + 21))
    drift = (f - 60) * 0.0028
    look = A['look'].lerp(B['look'], e) + Vector((drift, 0, 0))
    w = L.lerp(A['w'], B['w'], e) - 0.0012 * f
    pos = R.orbit(look, R.width_dist(w, LENS), L.lerp(A['elev'], B['elev'], e), L.lerp(A['az'], B['az'], e))
    return dict(pos=pos, look=look, lens=LENS, fstop=6.3, focus=A['focus'].lerp(B['focus'], e), rise=150)


L.bake_cam(cam, cam_fn, 0, N - 1)
sh.segment(0, N - 1, cam, [c])
sh.marker('deck', lambda f: STACK + Vector((0.03, 0, 0.14 + DH * sum(L.ease(f, t - 3, t + 3) for t in LANDS))))
sh.marker('pedestal', lambda f: br.ped.top + Vector((0, 0, 0.3)))
sh.marker('con', con.head)
sh.setup()
sh.sc.world.mist_settings.start, sh.sc.world.mist_settings.depth = 27.0, 22.0
L.compositor(sh.sc)
sh.render()
print('SEC_PER_FRAME %s' % sh.sec_per_frame)
