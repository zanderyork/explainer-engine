"""Shot `scores` (scene Scores.tsx), 152 frames, line 17 of the script, START 2342.

L17 "Out the other end comes one thing. A score for every piece it could say next."

A clean wide on the far end of the model: its last slabs still warm, and in front of it a field of token keys laid out
like a keyboard, away to both sides and back into the haze. On "one thing" a single wave of orange runs out of the
doorway across every key, toward us. The camera pulls back and down over the field; on "score" a frosted bar lifts
every key to its own height, more orange the higher it goes (counter to 128,000, overlay), and we settle on the six
nearest: The, It, Blue, Because, Sun (clearly the tallest), Light.

Run:  blender -b -P scores.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import num_lib as N  # noqa: E402
from ai_lib import PI, Vector, bake, ease, flare, lerp, ramp, spline, spring  # noqa: E402

FR = 152
# Local frame of each word: round(t * 30) - 2342 (words.json).
END = 17        # "end"
ONE = 36        # "one"     the wave leaves the doorway
THING = 44      # "thing."
SCORE = 70      # "score"   the bars rise (counter, overlay)
EVERY = 94
PIECE = 104
NEXT = 128      # "next."

sh = L.Shot('scores', FR)
c = L.coll('set')
L.backdrop(c)
SY = N.SCORE_STACK_Y
L.lighting(c, target=(0, 10.0, 2.0), size=24, angle=14)
st, fd = N.scores_world(c)

# the model's last slabs are still lit from the work, and calm down
st.pulse.set(dir=-1.0, front=SY - 4.0)
st.pulse.bake(-1, FR, gain=lambda f: 1.0, sustain=lambda f: lerp(0.55, 0.14, ease(f, 6, ONE + 20)))


# one wave out of the doorway, across the whole field, toward the camera
def wave(f):
    return lerp(SY + 1.0, -9.0, ramp(f, ONE - 3, ONE + 27))


fd.pulse.set(dir=-1.0, sustain=0.0)
fd.pulse.bake(-1, FR, front=wave, gain=lambda f: 1.0 if ONE - 4 <= f <= ONE + 30 else 0.0)
for k in (N.SUN, N.LIGHT):
    h = fd.hero[k]
    hit = ONE - 3 + 30.0 * (SY + 1.0 - h.y) / (SY + 10.0)
    h.tile.bake_active(lambda f, hit=hit: 0.9 * flare(f, hit, 2, 3), -1, FR)

# the bars: every one springs up to its own height, a few frames apart
fd.bake(-1, FR, lambda f, d: spring(f, SCORE - 3 + 1.3 * d, freq=1.0, damp=5.5))

W0, W0K = Vector((-9.0, -21.0, 17.0)), Vector((0.0, SY, 6.5))           # the far end of the model, wide and whole
W1, W1K = Vector((-11.0, -16.0, 20.0)), Vector((0.0, 12.0, 1.0))        # down over the field
W2K = Vector((0.0, 1.0, 2.2))                                           # the six nearest keys
W2 = W2K + 17.0 * Vector((-0.224, -0.775, 0.592))
pos = spline([(0, W0), (ONE + 4, (-9.8, -19.5, 18.0)), (SCORE - 2, W1), (PIECE + 4, W2), (FR, W2 + Vector((0.7, 0.1, 0.1)))])
look = spline([(0, W0K), (ONE + 4, (0.0, 24.0, 4.0)), (SCORE - 2, W1K), (PIECE + 4, W2K), (FR, W2K)])
FOC = spline([(0, 50.0), (ONE + 4, 40.0), (SCORE - 2, 32.0), (PIECE + 4, 17.0), (FR, 17.0)])
RISE = spline([(0, 30.0), (ONE + 4, 60.0), (SCORE - 2, 90.0), (FR, 90.0)])
cam = L.camera('cam', c, mini=7)
L.bake_cam(cam, lambda f: dict(pos=pos(f), look=look(f), lens=42, fstop=5.6, focus=FOC(f), rise=RISE(f)), 0, FR - 1)
sh.segment(0, FR - 1, cam, [c])

for k, nm in ((N.SUN, 'sun'), ((-1, 0), 'the'), ((0, 0), 'it')):
    h = fd.hero[k]
    sh.marker(nm, lambda f, h=h: h.tile.root.matrix_world.translation.copy())
sh.setup(mist=(34.0, 70.0), top=N.TOP_ZONE)
if '--boxes' in sys.argv:
    for f in (0, 60, 151):
        sh.sc.frame_set(f)
        print('BOX', f, L.screen_box(sh.sc, cam, [fd.hero[k].tile for k in list(N.SCORE_WORDS)[:6]]))
sh.render()
