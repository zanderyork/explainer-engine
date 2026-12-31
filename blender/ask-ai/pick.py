"""Shot `pick` (scene Pick.tsx), 129 frames, line 18 of the script, START 2494.

L18 "It picks one. Sends it to your screen. Then runs the whole thing again."

The same field, closer. On "one" the `Sun` key and its bar light full orange and the key lifts off its bar; on
"screen" it flies up and out past the lens. On "Then runs" every bar sinks to nothing, and on "again" they all rise in
a new pattern: now `light` is the tallest, lights, and starts to lift as the shot ends.

Run:  blender -b -P pick.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import num_lib as N  # noqa: E402
from ai_lib import PI, Vector, bake_sock, bake_xform, ease, ease_in, ease_out, lerp, ramp, spline, spring, vlerp  # noqa: E402

FR = 129
# Local frame of each word: round(t * 30) - 2494 (words.json).
ONE = 15        # "one."     Sun and its bar light; the key lifts out
SENDS = 31
SCREEN = 48     # "screen."  it flies up and out toward the viewer
THEN = 72       # "Then"     the bars start down
RUNS = 80
AGAIN = 109     # "again."   they rise in a new pattern; `light` is tallest

sh = L.Shot('pick', FR)
c = L.coll('set')
L.backdrop(c)
L.lighting(c, target=(0, 10.0, 2.0), size=24, angle=14)
st, fd = N.scores_world(c, two_patterns=True)
st.pulse.set(dir=-1.0, front=N.SCORE_STACK_Y - 4.0, sustain=0.14)

sun, light = fd.hero[N.SUN], fd.hero[N.LIGHT]
sun.free = light.free = True


def down(f, d):
    return 1.0 - ease(f, THEN - 2 + d, RUNS + 12 + d)


def up(f, d):
    return spring(f, AGAIN - 4 + 0.8 * d, freq=1.0, damp=5.5)


fd.bake(-1, FR + 1, down, up)
KT = N.KEY_LIFT
LIFT = 0.95
OUT0 = SCREEN - 3


GONE = Vector((2.5, -15.5, 15.5))      # past the lens, above and behind it


def sun_loc(f):
    z = sun.height(f) + KT + LIFT * spring(f, ONE - 1, freq=1.1, damp=6.0) + 0.05 * math.sin(f * 0.16) * ease(f, ONE + 8, ONE + 20)
    return Vector((sun.x, sun.y, z)).lerp(GONE, ease_in(f, OUT0, OUT0 + 13, 2.4))


def sun_rot(f):
    k = ease(f, ONE - 1, ONE + 10)
    g = ease_in(f, OUT0, OUT0 + 13, 2.0)
    return (-PI / 2 + N.KEY_TILT + 0.55 * k + 0.5 * g, 0.25 * g, math.radians(-5) * k)


bake_xform(sun.tile.root, -1, FR + 1, loc=sun_loc, rot=sun_rot)
sun.tile.bake_active(lambda f: ease(f, ONE - 2, ONE + 2), -1, FR)
bake_sock(sun.lit, lambda f: ease(f, ONE - 2, ONE + 3) * (1 - ease(f, OUT0 + 6, OUT0 + 22)), -1, FR)

LT = AGAIN + 9          # `light` lights once it has come up


def light_loc(f):
    return (light.x, light.y, light.height(f) + KT + 0.75 * ease(f, LT + 3, LT + 17))


bake_xform(light.tile.root, -1, FR + 1, loc=light_loc,
           rot=lambda f: (-PI / 2 + N.KEY_TILT + 0.5 * ease(f, LT + 3, LT + 17), 0, 0))
light.tile.bake_active(lambda f: ease(f, LT - 3, LT + 2), -1, FR)
bake_sock(light.lit, lambda f: ease(f, LT - 3, LT + 3), -1, FR)

P0, K0 = Vector((3.2, -12.1, 12.7)), Vector((0.0, 1.2, 2.7))
P1, K1 = Vector((2.55, -11.9, 13.4)), Vector((0.0, 1.4, 3.2))
P2, K2 = Vector((0.5, -11.8, 12.3)), Vector((0.0, 2.0, 2.4))
P3, K3 = Vector((-1.7, -11.0, 12.7)), Vector((0.0, 2.6, 2.8))
pos = spline([(0, P0), (SCREEN - 6, P1), (RUNS + 6, P2), (FR, P3)])
look = spline([(0, K0), (SCREEN - 6, K1), (RUNS + 6, K2), (FR, K3)])
cam = L.camera('cam', c, mini=7)
L.bake_cam(cam, lambda f: dict(pos=pos(f), look=look(f), lens=42, fstop=5.6,
                               focus=lerp(17.0, 17.2, ease(f, THEN, AGAIN)), rise=90), 0, FR - 1)
sh.segment(0, FR - 1, cam, [c])

sh.marker('sun', sun.tile.root)
sh.marker('light', light.tile.root)
sh.setup(mist=(34.0, 70.0), top=N.TOP_ZONE)
sh.render()
