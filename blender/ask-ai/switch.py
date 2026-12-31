"""Shot `switch` (scene Switch.tsx), 269 frames, lines 11-12 of the script, START 1457.

L11 "A transistor is just a switch. A tiny voltage opens the gate, and electrons flow."
L12 "Flowing is a one. Blocked is a zero."

ONE transistor, lifted out of the field it came from (the field is the soft background): the fin, the gate wrapped
over it on three sides, the source and the drain. The gate is milky so the channel under it can be seen.
  0..164    look 1, a slow arc. The electrons crowd against the gate on the source side: it is shut.
            "voltage": a pulse runs down the gate's rail and the gate lights orange, brighter by "gate";
            "electrons flow": the crowd is let through and the stream runs source to drain through the channel.
  165..268  look 2, lower and tighter on the gate from the source side. "Blocked": the gate goes dark, the channel
            and the drain side empty into the drain, the electrons pile up against the gate again and stop.

Run:  blender -b -P switch.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import nano_lib as N  # noqa: E402
from ai_lib import Vector, bake_sock, ease, lerp, ramp  # noqa: E402

FRAMES = 269
START = 1457
# Local frame of each word = round(t * 30) - START, from words.json.
SWITCH = 38     # "switch."   1495
VOLTAGE = 79    # "voltage"   1536  the gate lights
OPENS = 93      # "opens"     1550
GATE = 108      # "gate,"     1565  the gate is fully on
ELECTRONS = 125  # "electrons" 1582  the crowd is let through
FLOW = 141      # "flow."     1598  the stream reaches the drain
FLOWING = 165   # "Flowing"   1622  cut to look 2
ONE = 189       # "one."      1646
BLOCKED = 211   # "Blocked"   1668  the gate goes dark, the stream stops
ZERO = 240      # "zero."     1697
CUT = FLOWING

sh = L.Shot('switch', FRAMES)
N.need_from(sh)
sc = sh.sc
c = L.coll('set')
ROT = math.radians(-34)
L.lighting(c, target=(0, 0, 1.0), size=5)

# the field it was lifted out of: far below, soft
far = N.far_field(c, nx=70, ny=100, lit=0.1, groups=6, loc=(6, 34, -7.5), rot=(0, 0, ROT))
fb = [N.blink(20 + i, period=(16, 40), duty=0.35, fade=5) for i in range(len(far.glows))]
for i, g in enumerate(far.glows):
    bake_sock(g.gain, lambda f, i=i: 0.85 * fb[i](f), -1, FRAMES)

ft = N.fet(c, loc=(0, 0, 0.42), rot=(0, 0, ROT), gate_rail=2.6)
sc.view_layers[0].update()
HM = ft.root.matrix_world.copy()


def hp(x, y, z):
    return HM @ Vector((x, y, z))


def gate_level(f):
    up = 0.5 * ease(f, VOLTAGE - 1, VOLTAGE + 6) + 0.5 * ease(f, OPENS + 4, GATE + 6)
    return up * (1 - ease(f, BLOCKED - 2, BLOCKED + 4))


def is_open(f):
    return ELECTRONS - 6 <= f < BLOCKED - 1


ft.gm.bake(gate_level, -1, FRAMES)
# the voltage arrives along the gate's rail: a pulse runs from its far end to the via, then the rail stays live
bake_sock(ft.pulse.pos, lambda f: lerp(ft.rail_y1 + 0.6, ft.rail_y0 - 0.3, ramp(f, VOLTAGE - 13, VOLTAGE)), -1, FRAMES)
bake_sock(ft.pulse.level, lambda f: ease(f, VOLTAGE - 3, VOLTAGE + 5) * (1 - ease(f, BLOCKED - 3, BLOCKED + 3)), -1,
          FRAMES)
el = N.stream(ft, c, 0, FRAMES - 1, is_open, n=112, speed=0.03, radius=0.05, near=-1)


def orbit(look, az, el_, d):
    a, e = math.radians(az), math.radians(el_)
    return Vector(look) + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d


def cam1(f):
    t = ramp(f, 0, CUT)
    d = lerp(27.6, 25.2, t) + 11.0 * (1 - L.ease_out(f, -4, 16))       # the dive of the scene before settles
    look = (0, 0, 0.85)
    return dict(pos=orbit(look, lerp(-9, 8, t), lerp(28.5, 26, t), d), look=look, lens=85, fstop=4.0,
                focus=hp(0, -0.4, 1.0), rise=25)


L2 = hp(-0.35, 0, 0.8)


def cam2(f):
    t = ramp(f, CUT, FRAMES)
    return dict(pos=orbit(L2, lerp(-60, -51, t), lerp(19, 21, t), lerp(17.8, 16.4, t)), look=L2, lens=85, fstop=4.0,
                focus=hp(-0.6, -0.2, 0.8), rise=0)


cam1_o = L.camera('cam1', c)
L.bake_cam(cam1_o, cam1, 0, CUT - 1)
cam2_o = L.camera('cam2', c)
L.bake_cam(cam2_o, cam2, CUT, FRAMES - 1)
sh.segment(0, CUT - 1, cam1_o, [c])
sh.segment(CUT, FRAMES - 1, cam2_o, [c])
sh.marker('switch', lambda f: hp(0, 0.2, 2.25))
sh.marker('gate', lambda f: hp(0, -0.55, N.GATE_H))
sh.marker('source', ft.m_source)
sh.marker('drain', ft.m_drain)
sh.setup(mist=(34.0, 70.0), top=(0.724, 0.771))        # captions end at y 440
sh.render()
if sh.sec_per_frame:
    print('SEC_PER_FRAME %.2f' % sh.sec_per_frame)
