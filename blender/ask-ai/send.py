"""Shot `send` (scene Send.tsx), 158 frames, line 4 of the script, START 384.

L4 "You hit send. Your question lands in a data center, on a rack of GPUs."

Two set-ups, one hard cut.
  0..61    The phone, whole, the question in its bubble. On "send" the send button is pressed, the bubble squeezes
           into a pulse of orange light and shoots up off the phone; the camera tilts up after it as it streaks away.
  62..157  Cut on "lands": a long white data hall, two rows of racks, cable trays overhead. The pulse races toward
           us along the right-hand tray and drops into one rack, whose lights flash down to an open slot. On "rack"
           the camera pushes in on that rack; on "GPUs" its sled slides out: eight GPU modules, two rows of four,
           their status lights turning orange in a ripple.

Run:  blender -b -P send.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import mach_lib as M  # noqa: E402
from ai_lib import MB, PI, Vector, bake, bake_sock, bake_xform, clamp, ease, flare, lerp, ramp, smooth  # noqa: E402

N = 158
# Local frame of each word: round(t * 30) - 384, from words.json.
SEND = 17       # "send."    the button is pressed, the bubble leaves as a pulse
LANDS = 62      # "lands"    cut to the data hall
DATA = 77       # "data"     (overlay: DATA CENTER)
RACK = 112      # "rack"     the camera is pushing in on the one rack
GPUS = 120      # "GPUs."    the sled slides out (overlay: GPU)
CUT = LANDS

sh = L.Shot('send', N)

# ================================================================ 1. the phone
c1 = L.coll('phone')
L.backdrop(c1)
L.lighting(c1, target=(0, 0, 4.0), size=8)
ph = L.phone(c1, loc=(0, 0, 3.55), rot=(math.radians(-7), 0, math.radians(13)))
BY = 1.7
b = ph.bubble('Why is the sky blue?', side='right', y=BY, size=0.40)
bcx = ph.sw / 2 - 0.17 - b.w / 2
pivot = L.empty('bubble_pivot', c1, (bcx, BY, 0.0), parent=ph.screen)
b.root.parent = pivot
b.root.location = (b.w / 2, -b.h / 2, 0.0)
# the bubble squeezes together and lifts off the glass, and is gone as the pulse leaves
bake_xform(pivot, SEND - 2, SEND + 10,
           loc=lambda f: (bcx, BY + 0.9 * L.ease_in(f, SEND + 1, SEND + 8, 2), 0.02 + 0.3 * ease(f, SEND, SEND + 7)),
           scale=lambda f: ((1 + 0.06 * flare(f, SEND, rise=2, decay=3)) * (1 - ease(f, SEND + 1, SEND + 7)) ** 1.0,
                            (1 + 0.06 * flare(f, SEND, rise=2, decay=3)) * (1 - 0.9 * ease(f, SEND + 1, SEND + 6)) *
                            (1.0 if f < SEND + 7 else 0.0), 1.0))

# the send button, pressed: a live copy over the library's, and a ring that spreads from it
yb, sx = -ph.sh / 2 + 0.42, ph.sw / 2 - 0.42
bg = L.charge('send_btn', strength=1.25)
mb = MB()
mb.cyl(0.152, 0.004, (0, 0, 0.0), bg.mat, segs=40)
wm = ph._mat('white', (1, 1, 1), 1.25)
mb.box((0.028, 0.15, 0.002), (0, -0.005, 0.006), wm)
for sgn in (-1, 1):
    mb.box((0.028, 0.1, 0.002), (sgn * 0.03, 0.04, 0.006), wm, rot=(0, 0, sgn * PI / 4))
btn = mb.obj('send_btn', c1, bevel=0, parent=ph.screen, wn=False, loc=(sx, yb, 0.0055))
bake_xform(btn, SEND - 5, SEND + 14, scale=lambda f: 1.0 - 0.24 * ease(f, SEND - 4, SEND - 1) + 0.24 * L.spring(
    f, SEND, freq=1.6, damp=7.0))
bake_sock(bg.gain, lambda f: 0.0 + 1.0 * flare(f, SEND, rise=2, decay=9), -1, CUT)
rm = L.screen_mat('send_ring', L.ORANGE, 1.0)
r_alpha = M.fadeable(rm)
mb = MB()
mb.torus(0.19, 0.012, (0, 0, 0), rm, seg=48, sub=6)
ring = mb.obj('send_ring', c1, bevel=0, parent=ph.screen, wn=False, loc=(sx, yb, 0.007))
ring.scale = (1, 1, 0.1)
ring.visible_shadow = False
bake_xform(ring, SEND - 1, SEND + 16, scale=lambda f: (1 + 2.6 * L.ease_out(f, SEND, SEND + 14),
                                                        1 + 2.6 * L.ease_out(f, SEND, SEND + 14), 0.1))
bake_sock(r_alpha, lambda f: 0.0 if f < SEND else 0.75 * (1 - ease(f, SEND + 2, SEND + 14)), -1, CUT)

# the pulse: out of the bubble, up the screen, off the top of the phone and away
P0 = M.screen_pt(ph, bcx, BY, 0.12)
P1 = M.screen_pt(ph, bcx * 0.5, 3.9, 0.9)
P2 = Vector((0.6, 5.0, 13.5))
P3 = Vector((1.5, 34.0, 27.0))
fly = L.spline([(0.0, P0), (0.22, P1), (0.55, P2), (1.0, P3)])
T0 = SEND + 3


def fly_prog(f):
    return -0.01 if f < T0 else L.ease_in(f, T0, CUT + 6, 1.9)


p1 = M.pulse(c1, lambda s: fly(s), fly_prog, 0, CUT, n=12, radius=0.2, gap=0.012, name='fly')


def cam1(f):
    up = ease(f, SEND + 6, CUT - 10)                       # the camera lets go of the phone and follows the pulse
    head = Vector(fly(clamp(fly_prog(f))))
    look0 = M.screen_pt(ph, 0.0, -0.1 + 0.25 * ease(f, 0, SEND + 6))
    look = look0.lerp(head, 0.97 * up)
    d = lerp(43.5, 41.0, ease(f, -8, SEND + 10))
    pos = Vector((-3.4 + 0.02 * f, -d, 5.4 + 0.012 * f + 2.5 * up))
    return dict(pos=pos, look=look, lens=85, fstop=4.0, focus=lerp(d, (head - pos).length, up), rise=lerp(120, 60, up))


cam_a = L.camera('cam_phone', c1)
L.bake_cam(cam_a, cam1, 0, CUT - 1)

# ================================================================ 2. the data hall
c2 = L.coll('hall')
L.backdrop(c2, z=-0.03)
HERO = 2
hall = M.data_hall(c2, n=13, hero=HERO, open_slot=3)
rig = L.lighting(c2, target=(1.5, 5.0, 3.0), size=16, rim=0.25, soft=0.4)
HY = HERO * hall.pitch
L.twinkle(hall.glows, CUT - 2, N, seed=3, duty=0.6, period=(8, 26))
slot = Vector((hall.rack_x - 1.09, HY, 0.3 + 3 * 0.757 + 0.34))      # the open slot (front centre), world

# the pulse along the tray toward us, across, and down the drop cable into the hero rack
TX, TZ = hall.tray_x - 0.31, hall.tray_z + 0.3
PTS = [Vector((TX, 27.0, TZ)), Vector((TX, HY + 0.25, TZ)), Vector((hall.rack_x + 0.3, HY + 0.25, TZ)),
       Vector((hall.rack_x + 0.3, HY + 0.25, 6.45))]
LEN = [0.0]
for a_, b_ in zip(PTS, PTS[1:]):
    LEN.append(LEN[-1] + (b_ - a_).length)


def tray_path(s):
    d = s * LEN[-1]
    for i in range(len(PTS) - 1):
        if d <= LEN[i + 1] or i == len(PTS) - 2:
            return PTS[i].lerp(PTS[i + 1], clamp((d - LEN[i]) / (LEN[i + 1] - LEN[i])))


ARRIVE = RACK - 7
p2 = M.pulse(c2, tray_path, lambda f: ramp(f, CUT - 6, ARRIVE) if f < ARRIVE else 1.01, CUT, N - 1, n=14, radius=0.19,
             gap=0.012, name='run')
# the rack takes it: its lights flash from the top down to the open slot, then sit bright
for i, g in enumerate(hall.hero.glows):
    hit = ARRIVE + 1 + (7 - i) * 1.3
    bake_sock(g.gain, lambda f, hit=hit: 0.25 + 0.75 * ease(f, hit - 1, hit + 2) + 0.5 * flare(f, hit + 1, rise=2, decay=7),
              CUT - 1, N)
# the sled slides out on "GPUs", its modules' lights come on in a ripple
sl = hall.sled
OUT = 1.42
bake_xform(sl.root, GPUS - 6, GPUS + 22, loc=lambda f: (0, -OUT * L.ease_out(f, GPUS - 5, GPUS + 14, 3), 0))
bake_sock(sl.front_glow.gain, lambda f: 0.2 + 0.8 * ease(f, GPUS - 6, GPUS - 2), CUT - 1, N)
ORDER = [0, 1, 2, 3, 7, 6, 5, 4]
for k, i in enumerate(ORDER):
    t0 = GPUS + 5 + k * 3
    bake_sock(sl.leds[i].gain, lambda f, t0=t0: ease(f, t0, t0 + 3) * (0.82 + 0.18 * flare(f, t0 + 3, rise=2, decay=8)),
              CUT - 1, N)

deck = Vector((slot.x - OUT + 0.86, HY, slot.z + 0.17))      # the middle of the deck once the sled is out


def cam2(f):
    push = ease(f, RACK - 16, GPUS + 9)
    t = (f - CUT) / float(N - CUT)
    a_pos = Vector((-0.9 + 0.5 * t, -7.4 + 5.2 * t, 3.5 + 0.3 * t))
    a_look = Vector((1.5, 13.0, 4.3))
    b_pos = Vector((deck.x - 3.8 + 0.3 * t, HY - 1.6 + 0.9 * t, deck.z + 4.05 - 0.2 * t))
    b_look = deck + Vector((-0.1, 0.0, -0.05))
    pos = a_pos.lerp(b_pos, push)
    pos.z += 0.5 * math.sin(push * PI)                      # a small crane over the top of the move
    look = a_look.lerp(b_look, smooth(clamp(push * 1.25)))
    return dict(pos=pos, look=look, lens=lerp(30, 40, push), fstop=2.8,
                focus=lerp(11.0, (b_look - b_pos).length, push), rise=lerp(80, M.RISE, push))


cam_b = L.camera('cam_hall', c2, mini=6)
L.bake_cam(cam_b, cam2, CUT, N - 1)

sh.segment(0, CUT - 1, cam_a, [c1])
sh.segment(CUT, N - 1, cam_b, [c2])
sh.marker('bubble', lambda f: M.screen_pt(ph, bcx, BY), 0, CUT - 1)
sh.marker('hall', lambda f: Vector((0.9, 15.0, 6.4)), CUT, N - 1)
sh.marker('rack', lambda f: Vector((hall.rack_x - 1.2, HY, 6.5)), CUT, N - 1)
sh.marker('gpu', sl.mods[1].die, CUT, N - 1)
sh.marker('sled', lambda f: sl.root.matrix_world @ Vector((0, 0.86, M.DECK_Z)), CUT, N - 1)
sh.setup(mist=(60.0, 90.0), top=M.TOP)
# the hall is deep: its far end fades into the white; the phone set-up must not
bake(sh.sc.world.mist_settings, 'start', lambda f: 60.0 if f < CUT else 13.0, -1, N)
bake(sh.sc.world.mist_settings, 'depth', lambda f: 90.0 if f < CUT else 30.0, -1, N)
# while the camera follows the pulse up there is only the pulse on the bare studio: not a failed frame
_checked = sh._checked
sh._checked = lambda fp: None if (os.path.basename(fp)[:4].isdigit() and SEND + 20 <= int(os.path.basename(fp)[:4]) < CUT) \
    else _checked(fp)
sh.render()
