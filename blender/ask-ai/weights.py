"""Shot `weights` (scene Weights.tsx), 127 frames, line 7 of the script, START 888.

L7 "The model is numbers too. Over four hundred billion of them."

Starts on the last frame of `vector` (the " sky" tile at the head of its ribbon) and cranes up and back: the six
ribbons run to the foot of the model, a deck of 126 tall frosted slabs standing one behind the other into the haze.
On "numbers" every slab fills with numbers from the bottom up. From "four" the camera sinks toward the first slab's
face, where the numbers become readable (counter to 405,000,000,000, overlay).

Run:  blender -b -P weights.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import num_lib as N  # noqa: E402
from ai_lib import PI, Vector, bake, bake_sock, ease, lerp, ramp, spline  # noqa: E402

FR = 127
# Local frame of each word: round(t * 30) - 888 (words.json).
MODEL = 5       # "model"    label THE MODEL (overlay, pinned to the first slab)
NUMBERS = 24    # "numbers"  the slabs fill with numbers
TOO = 31
OVER = 53
FOUR = 65       # "four"     counter (overlay); the camera starts down toward the face
BILLION = 91
THEM = 108

sh = L.Shot('weights', FR)
c = L.coll('set')
L.backdrop(c)
L.lighting(c, target=(0, N.STACK_Y, 6.0), size=26, angle=14)

S = N.SKY
HEAD = Vector((N.LANE_X[S], 0.0, N.TILE_Z))
g_idle = L.charge('idle_glow', off=(0.66, 0.66, 0.65))
g_idle.gain.default_value = 0.0
for i in range(6):
    if i == S:
        t = N.token_tile(c, i, loc=HEAD)
        t.bake_active(lambda f: 0.75 * (1 - ease(f, 4, 30)), -1, FR)
    else:
        N.token_tile(c, i, loc=(N.LANE_X[i], 0, N.TILE_Z), rot=(PI, 0, 0), glow=g_idle)
    r = N.ribbon(c, i, first=['0.42', '-1.07', '0.88', '-0.31'] if i == S else None)
    r.obj['front'] = N.RIB_STOP

st = N.model_stack(c)
st.pulse.set(gain=0.0)
st.bake_fill(lambda f: N.SLAB_H * 1.05 * ease(f, NUMBERS - 4, NUMBERS + 26), -1, FR)

# ---- camera: from the head of the sky ribbon up and back to the whole model, then down toward its face
V_END = HEAD + Vector((2.4, -12.6, 7.2)) + Vector((0.5, 0.25, 0.1)) * ramp(189, 144, 200)    # last frame of `vector`
FACE = Vector((0.0, N.STACK_Y, 0.0))
pos = spline([(0, V_END), (20, (-5.5, -19.0, 21.0)), (OVER, (-23.0, -22.0, 35.0)), (FOUR + 8, (-21.5, -9.0, 30.0)),
              (110, (-7.6, 27.5, 9.0)), (FR + 8, (-5.6, 33.0, 6.6))])
look = spline([(0, HEAD + Vector((0.3, 5.5, -0.5))), (20, (0.0, 30.0, 3.0)), (OVER, (2.5, 58.0, 6.0)),
               (FOUR + 8, (2.0, 56.0, 6.0)), (110, (0.6, 47.0, 4.2)), (FR + 8, (0.2, 46.0, 3.6))])


def camf(f):
    f = 14.0 * (max(f, 0) / 14.0) ** 2 if f < 14 else f          # start from rest (the cut comes from a held frame)
    return dict(pos=pos(f), look=look(f), lens=42, fstop=lerp(4.0, 11.0, ease(f, 0, 30)),
                focus=HEAD.lerp(FACE + Vector((0, 0, 6)), ease(f, 0, 26)), rise=lerp(112, 60, ease(f, 0, 30)) + 40 * ease(f, 80, 115))


cam = L.camera('cam', c, mini=7)
L.bake_cam(cam, camf, 0, FR - 1)
sh.segment(0, FR - 1, cam, [c])

sh.marker('model', lambda f: Vector((0.0, N.STACK_Y - 0.2, N.SLAB_H * 0.72)))
sh.marker('top', lambda f: Vector((0.0, N.STACK_Y, N.SLAB_H)))
sh.setup(mist=(36.0, 52.0), top=N.TOP_ZONE)
ms = sh.sc.world.mist_settings
bake(ms, 'start', lambda f: lerp(36.0, 80.0, ease(f, 0, 24)), -1, FR)       # the haze opens as we rise
bake(ms, 'depth', lambda f: lerp(52.0, 150.0, ease(f, 0, 24)), -1, FR)
if '--boxes' in sys.argv:
    for f in (0, 30, 60, 126):
        sh.sc.frame_set(f)
        print('BOX', f, L.screen_box(sh.sc, cam, [st.slabs[0]]))
sh.render()
