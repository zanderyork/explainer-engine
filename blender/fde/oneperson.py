"""Shot `oneperson` (line 10, 132 frames, START 1169): "One person who hears the problem, designs the system, and
ships it."

The boardroom again, but now the amber fde pawn stands with the business pawns. One camera move along the table:
hears (a business pawn leans in, the ask appears between them as a small glowing sphere), designs (an amber
blueprint of the machine unfolds on the table and rises into lines), ships (the lines become the real machine, which
rolls a glowing sphere onto the empty pedestal: the ring goes green and everyone bounces).

    blender -b -P oneperson.py -- --still 30 70 90 110 --scale 50
    blender -b -P oneperson.py -- --encode
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fde_lib as L  # noqa: E402
import room_lib as R  # noqa: E402
from fde_lib import MB, col  # noqa: E402
from mathutils import Quaternion, Vector  # noqa: E402

N = 132
# words (shot-local frames = round(t * 30) - 1169)
HEARS = 21
DESIGNS = 62
SHIPS = 101

sh = L.Shot('oneperson', N)
br = R.Boardroom(target=(0.2, 0.2, 0.6)).slides()
c = br.c
TT = br.TT
for k_, m_ in (('key', 0.42), ('top', 0.4), ('rim', 0.7), ('fill', 0.5)):      # softer than the pitch: the amber has to read
    br.lights[k_].data.energy *= m_
L.bake_glow(br.g_screen, 0, N, gain=lambda f: 0.8)

# ---- the people
bizA = L.pawn('business', c, loc=br.behind(-2.78))
bizB = L.pawn('business', c, loc=(-3.85, 0.55, 0.0))
bizC = L.pawn('business', c, loc=(3.78, 1.2, 0.0))
bizD = L.pawn('business', c, loc=(4.32, 0.3, 0.0))
fde = L.pawn('fde', c, loc=br.behind(-1.68))
FDE2 = br.behind(-0.52)                                   # where it works from

L.tilt(bizA, HEARS - 9, HEARS + 26, angle=0.24, toward=(1, -0.1), ramp_frames=8)      # leans in to explain
L.tilt(bizB, HEARS - 5, HEARS + 22, angle=0.14, toward=(1, 0.3), ramp_frames=8)
L.nod(fde, at=HEARS + 6, amp=0.2, dur=16, times=2, toward=(-1, -0.25))                 # hears it: nods
act = R.Actor(fde)
act.hop([FDE2], HEARS + 22, DESIGNS - 3, hops=3, height=0.24)
act.bounce(SHIPS + 3, height=0.26, dur=13)
act.bake(0, N - 1)
L.tilt(fde, DESIGNS - 1, SHIPS - 6, angle=0.2, toward=(1, -0.55), ramp_frames=7)       # bends over the drawing
for p, at in ((bizC, SHIPS + 2), (bizD, SHIPS + 5)):
    a = R.Actor(p)
    a.bounce(at, height=0.3, dur=12)
    a.bounce(at + 14, height=0.18, dur=11)
    a.bake(0, N - 1)
    L.tilt(p, DESIGNS + 10, SHIPS - 2, angle=0.12, toward=(-1, -0.2), ramp_frames=9)   # watching it come together
fde.bake_glow(lambda f: 0.6 + 0.3 * L.flare(f, HEARS + 25, 3, 14) + 0.25 * L.flare(f, DESIGNS, 3, 18)
              + 0.35 * L.flare(f, SHIPS, 3, 22, 0.15), 0, N - 1)

# ---- hears: the ask, a small glowing sphere between them; then the fde takes it in
ask = R.Orb(c, 0.16, L.WARMWHITE, 2.4, 'ask', light=20.0)
ring_g = R.G('ask_ring', L.WARMWHITE, 3.0)
mb = MB()
mb.torus(0.27, 0.009, (0, 0, 0), ring_g.mat, rot=(1.2, 0, 0), seg=56, sub=6)
mb.torus(0.33, 0.008, (0, 0, 0), ring_g.mat, rot=(0.5, 0.9, 0), seg=56, sub=6)
rings = mb.obj('ask_rings', c, bevel=0, parent=ask.obj, wn=False)
rings.visible_shadow = False
L.bake(rings, 'rotation_euler', lambda f: (0, 0, f * 0.09), 0, N)
ASK0 = Vector((-2.22, 1.15, 1.5))


def ask_fn(f):
    p = ASK0 + Vector((0, 0, 0.03 * math.sin(f * 0.25)))
    e = L.ease(f, HEARS + 18, HEARS + 26)
    head = Vector((-1.68, 1.3, 0.86))
    s = L.spring(f, HEARS - 1, freq=1.3, damp=6.5) * (1 - e)
    return p.lerp(head, e), Quaternion(), max(0.0001, s)


R.bake_pose(ask.obj, ask_fn, 0, N - 1)
ask.bake(lambda f: (1.0 + 0.5 * L.flare(f, HEARS, 2, 14)) * (1 - L.ease(f, HEARS + 20, HEARS + 26)), 0, N)

# ---- designs: the blueprint, flat on the table, then standing up as lines
MLOC, MS = Vector((1.15, 0.0, TT)), 0.85
g_wire = L.emissive('wire_g', L.AMBER, 7.0)
wire = R.wire_machine(c, g_wire, loc=MLOC + Vector((0, 0, 0.006)), scale=MS)
RISE0, RISE1 = DESIGNS + 9, DESIGNS + 20                  # flat until RISE0, standing by RISE1
SOLID0, SOLID1 = DESIGNS + 20, DESIGNS + 33               # the real machine sweeps up through the lines


def wire_scale(f):
    xy = MS * L.spring(f, DESIGNS - 1, freq=1.1, damp=7.5)
    z = MS * max(0.004, 1 - (1 - L.ramp(f, RISE0, RISE1)) ** 3)
    return (max(0.0001, xy), max(0.0001, xy), z if f >= DESIGNS - 1 else 0.0001)


L.bake(wire, 'scale', wire_scale, DESIGNS - 3, N)
L.bake_glow(g_wire, 0, N, gain=lambda f: (1.0 + 0.8 * L.flare(f, DESIGNS, 2, 12)) * (1 - L.ease(f, SOLID0 + 5, SOLID1 + 4)))
g_sheet = L.emissive('sheet_g', L.AMBER, 0.9, base=(0.02, 0.014, 0.004))
mb = MB()
SW, SD = 2.62, 1.06
mb.rframe((SW, SD), 0.04, 0.014, 0.004, (SW / 2, 0, 0), g_sheet.mat)
for x in R.linspace(0.15, SW - 0.15, 17):
    mb.box((0.004, SD - 0.03, 0.003), (x, 0, 0), g_sheet.mat)
for y in R.linspace(-SD / 2 + 0.13, SD / 2 - 0.13, 6):
    mb.box((SW - 0.03, 0.004, 0.003), (SW / 2, y, 0), g_sheet.mat)
sheet = mb.obj('sheet', c, bevel=0, loc=MLOC + Vector((-SW / 2, 0, 0.004)), wn=False)
sheet.visible_shadow = False
L.bake(sheet, 'scale', lambda f: (max(0.0001, 1 - (1 - L.ramp(f, DESIGNS - 2, DESIGNS + 8)) ** 3), 1, 1), DESIGNS - 3, N)
L.bake_glow(g_sheet, 0, N, gain=lambda f: (1.0 + 1.5 * L.flare(f, DESIGNS, 2, 10)) * (1 - L.ease(f, SOLID0, SOLID1 + 6)))
desk_glow = L.light('design_glow', 'POINT', c, MLOC + Vector((0, -0.2, 0.5)), 0.0, L.AMBER, size=0.6, shadow=False)
L.bake(desk_glow.data, 'energy', lambda f: 45.0 * L.ease(f, DESIGNS - 1, DESIGNS + 6) * (1 - 0.6 * L.ease(f, SOLID0, SOLID1)),
       0, N)

# ---- ships: the lines become the machine, it runs, and the sphere lands on the pedestal
ctrl = L.empty('reveal', c, (0, 0, TT - 0.2))
L.bake(ctrl, 'location', lambda f: (0, 0, TT - 0.2 + 1.75 * L.ramp(f, SOLID0, SOLID1) ** 0.9), SOLID0 - 2, SOLID1 + 2)
mach = R.Machine(c, loc=MLOC, scale=MS, accent=L.AMBER, reveal=ctrl)
SPEED = 2.6
ON = SOLID0 + 3                                            # the machine starts as soon as its works exist
mach.run(0, N - 1, power=lambda f: 1.0 if f >= ON else 0.0, speed=SPEED)
RB = 0.11
ball = R.Orb(c, RB, col('#F5A21C'), 0.6, 'ball', light=16.0)
_b = ball.mat.node_tree.nodes['Principled BSDF']
_b.inputs['Base Color'].default_value = (*col('#F59A10')[:3], 1)
_b.inputs['Coat Weight'].default_value = 0.25
_b.inputs['Roughness'].default_value = 0.3
LEAVE = ON + mach.ride_frames(SPEED)                       # it reaches the end of the belt here
A0 = mach.wp((mach.END_X + 0.03, 0, mach.BELT_Z)) + Vector((0, 0, RB))
SEAT = br.ped.seat(RB)


def ball_fn(f):
    if f < ON:
        return mach.wp((mach.PORT_X, 0, mach.BELT_Z)) + Vector((0, 0, RB)), Quaternion(), 0.0001
    if f <= LEAVE:
        p = mach.wp(mach.ride(f, ON, 0.0, SPEED)) + Vector((0, 0, RB))
        return p, Quaternion((0, 1, 0), (f - ON) * 0.5), L.ease(f, ON, ON + 2)
    if f < SHIPS:
        u = (f - LEAVE) / float(SHIPS - LEAVE)
        p = A0.lerp(SEAT, u)
        p.z = L.lerp(A0.z, SEAT.z, u) + 0.22 * 4 * u * (1 - u)
        return p, Quaternion((0, 1, 0), (f - ON) * 0.5), 1.0
    w = L.ramp(f, SHIPS, SHIPS + 7)
    return SEAT + Vector((0, 0, 0.05 * math.sin(math.pi * w) * (1 - w))), Quaternion(), 1.0


R.bake_pose(ball.obj, ball_fn, 0, N - 1)
ball.bake(lambda f: 0.0 if f < ON else 1.0 + 0.6 * L.flare(f, SHIPS, 2, 22, 0.15), 0, N)
L.bake_glow(br.ped.ring, 0, N, gain=lambda f: 0.45 + 1.6 * L.flare(f, SHIPS, 2, 26, 0.6),
            tint=lambda f: L.ease(f, SHIPS - 2, SHIPS + 2))
L.bake(br.ped.glow.data, 'energy', lambda f: 26.0 * L.flare(f, SHIPS, 2, 28, 0.55), 0, N)

# ---- camera: one slide along the table, never stopping
LENS = 70
lx = L.spline([(-30, -2.6), (0, -2.2), (HEARS + 9, -1.85), (DESIGNS, 0.05), (DESIGNS + 22, 0.95), (SHIPS, 1.8),
               (N + 12, 2.08)])
cam = L.camera('cam', c)


def cam_fn(f):
    u = L.ramp(f, 0, N - 1)
    look = Vector((lx(f), 0.4, L.lerp(0.86, 0.74, L.smooth(u))))
    w = L.lerp(4.8, 5.3, L.smooth(u))
    pos = R.orbit(look, R.width_dist(w, LENS), L.lerp(15.5, 18.0, u), L.lerp(-7.0, 6.0, L.smooth(u)))
    focus = Vector((look.x, L.lerp(1.2, 0.2, L.ease(f, HEARS + 20, DESIGNS)), 0.8))
    return dict(pos=pos, look=look, lens=LENS, fstop=6.3, focus=focus, rise=50)


L.bake_cam(cam, cam_fn, 0, N - 1)
sh.segment(0, N - 1, cam, [c])
sh.marker('fde', fde.head)
sh.marker('pedestal', lambda f: SEAT)
sh.setup()
sh.sc.world.mist_settings.start, sh.sc.world.mist_settings.depth = 27.0, 22.0
L.compositor(sh.sc)
sh.render()
print('SEC_PER_FRAME %s' % sh.sec_per_frame)
