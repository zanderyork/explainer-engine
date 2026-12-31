"""Shot `tokens` (scene Tokens.tsx), 156 frames, line 5 of the script, START 542.

L5 "First, it's chopped into pieces called tokens. And every piece becomes a number."

The question floats in the white studio as ONE bar of ceramic with the sentence inlaid. On "chopped" five thin blades
of orange light land together and the bar is six tiles; they slide apart with a little weight, then regroup into two
rows of three as the camera pushes in (label TOKENS, overlay). On "every piece" a pulse runs over them; on "number"
they tumble one after another, left to right, to their ids: 10445, 374, 279, 13180, 6437, 30.

Run:  blender -b -P tokens.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import num_lib as N  # noqa: E402
from ai_lib import PI, Vector, bake_xform, clamp, ease, ease_out, flare, lerp, ramp, smooth, spline  # noqa: E402

FR = 156
# Local frame of each word: round(t * 30) - 542 (words.json).
CHOPPED = 26    # "chopped"  the five cuts land
INTO = 34       # "into"
PIECES = 41     # "pieces"   the tiles are apart
CALLED = 53     # "called"   they regroup into two rows
TOKENS = 63     # "tokens."  label (overlay)
EVERY = 96      # "every"    a pulse runs over the tiles
PIECE = 108     # "piece"
BECOMES = 118   # "becomes"
NUMBER = 132    # "number."  they flip to their ids, 3 frames apart

sh = L.Shot('tokens', FR)
c = L.coll('set')
L.backdrop(c)
ZB = 2.75                                   # height of the bar's centre line
L.lighting(c, target=(0, 0, ZB), size=9)

xs_bar, total = N.bar_x()
grid = N.grid_xz(z0=ZB)
APART = 0.2                                 # gap that opens at each cut
FLIP0 = NUMBER - 1                          # first flip starts a frame early so the id lands on the word
FLIP_GAP, FLIP_DUR = 3, 10

bar = N.sentence_bar(c, loc=(0, 0, ZB))
N.show_between(bar.root, -1, CHOPPED)

tiles = []
for i in range(6):
    t = N.token_tile(c, i, loc=(xs_bar[i], 0, ZB))
    N.show_from(t.root, CHOPPED)
    tiles.append(t)


def bob(f, i):
    return 0.035 * math.sin(f * 0.07 + i * 1.3)


def tile_loc(f, i):
    xb = xs_bar[i]
    xa = xb + (i - 2.5) * APART
    gx, gz = grid[i]
    # 1) apart, with a little weight: a quick shove that overshoots and settles
    a = ease_out(f, CHOPPED + 1, CHOPPED + 13, 3)
    over = 0.22 * math.sin(clamp((f - CHOPPED - 1) / 20.0) * PI) * (1 - ramp(f, CHOPPED + 14, CHOPPED + 21))
    x = lerp(xb, xa, a) + (i - 2.5) * APART * over
    # 2) regroup: first row lifts, second row swings under and forward
    s0 = CALLED - 9 + (i % 3) * 2
    g = ease(f, s0, s0 + 20)
    x = lerp(x, gx, g)
    z = lerp(ZB, gz, g)
    row = i // 3
    y = (-0.9 if row else 0.5) * math.sin(g * PI)
    # the flip: a small hop toward the camera
    fs = FLIP0 + i * FLIP_GAP
    h = math.sin(ramp(f, fs, fs + FLIP_DUR) * PI)
    return (x, y - 0.55 * h, z + 0.12 * h + bob(f, i) * smooth(ramp(f, CHOPPED, CHOPPED + 20)))


def tile_rot(f, i):
    fs = FLIP0 + i * FLIP_GAP
    k = ease(f, fs, fs + FLIP_DUR)
    g = math.sin(ease(f, CALLED - 9, CALLED + 15) * PI)
    return (PI * k, 0, math.radians(4.0) * g * (1 if i < 3 else -1))


for i, t in enumerate(tiles):
    bake_xform(t.root, CHOPPED, FR, loc=lambda f, i=i: tile_loc(f, i), rot=lambda f, i=i: tile_rot(f, i))
    fs = FLIP0 + i * FLIP_GAP
    t.bake_active(lambda f, i=i, fs=fs: max(0.9 * flare(f, CHOPPED, 2, 7),
                                            0.85 * flare(f, EVERY + i * 4, 3, 7),
                                            1.0 * flare(f, fs + 3, 3, 9, sustain=0.0)), -1, FR)
bar.bake_active(lambda f: 0.9 * ease(f, CHOPPED - 3, CHOPPED), -1, CHOPPED)
bake_xform(bar.root, -1, CHOPPED - 1, loc=lambda f: (0, 0, ZB))

# ---- the five cuts: thin blades of orange light that land together
g_cut = L.charge('cut', strength=1.5)
L.bake_glow(g_cut, -1, FR, gain=lambda f: flare(f, CHOPPED, 3, 5))
x = -total / 2
for i in range(5):
    x += N.TOKENS[i][2]
    mb = L.MB()
    mb.box((0.03, 0.34, 2.7), (0, 0, 0), g_cut.mat)
    o = mb.obj('cut%d' % i, c, bevel=0, wn=False, loc=(x, 0, ZB))
    o.visible_shadow = False
    def blade(f):
        if f < CHOPPED - 3 or f > CHOPPED + 9:
            return (0.0, 0.0, 0.0)
        return (1.0 - 0.6 * ease(f, CHOPPED + 2, CHOPPED + 9), 1.0,
                lerp(0.45, 1.0, ease(f, CHOPPED - 3, CHOPPED)) * (1 - ease(f, CHOPPED + 3, CHOPPED + 9)))

    bake_xform(o, -1, CHOPPED + 12,
               loc=lambda f, x=x, i=i: (x + (i - 2) * APART * ease_out(f, CHOPPED + 1, CHOPPED + 13, 3), -0.02,
                                        ZB + 2.4 * (1 - ease_out(f, CHOPPED - 3, CHOPPED, 2))),
               scale=blade)

# ---- camera: the whole bar, then a steady push in to the two rows, arcing from the left to the right
look_z = spline([(0, ZB), (CHOPPED, ZB), (TOKENS, ZB - 0.05), (FR, ZB - 0.05)])
pos = spline([(0, (-25.0, -50.0, 15.5)), (CHOPPED, (-20.5, -53.5, 15.0)), (PIECES + 4, (-15.5, -54.5, 14.2)),
              (TOKENS + 4, (-6.0, -33.6, 10.6)), (NUMBER, (3.0, -32.6, 9.8)), (FR, (5.0, -32.0, 9.6))])
cam = L.camera('cam', c)
L.bake_cam(cam, lambda f: dict(pos=pos(f), look=(0, 0, look_z(f)), lens=85, fstop=5.6, focus=(0, -0.2, ZB), rise=150),
           0, FR - 1)
sh.segment(0, FR - 1, cam, [c])

top = L.empty('m_top', c, (0, 0, ZB))
bake_xform(top, -1, FR, loc=lambda f: (0, 0, ZB + N.TILE_H / 2 + ease(f, CALLED - 9, CALLED + 13) * (N.TILE_H + 0.34) / 2))
sh.marker('top', top)
for i, t in enumerate(tiles):
    sh.marker('t%d' % i, t.root)
sh.setup()
if '--boxes' in sys.argv:
    for f in (0, 40, 70, 150):
        sh.sc.frame_set(f)
        print('BOX', f, L.screen_box(sh.sc, cam, tiles if f >= CHOPPED else [bar]))
sh.render()
