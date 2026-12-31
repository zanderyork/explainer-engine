"""Shot `wrong` (scene Wrong.tsx), 180 frames, line 20 of the script, START 2762.

L20 "And why it can sound sure and still be wrong. It's not looking anything up. It's predicting."

The phone, a fresh chat: "How many R's in strawberry?" The answer lands piece by piece and is complete by "sure":
"There are 2." On "wrong" a red cross stamps onto the 2 and a large ceramic tile with the word "strawberry" drops in
over the top of the phone; its three r's light red one after another (the scene counts 1, 2, 3 over them). On
"predicting" the camera pushes back in on the wrong answer.

Run:  blender -b -P wrong.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import mach_lib as M  # noqa: E402
from ai_lib import PI, Vector, bake_sock, bake_xform, ease, flare, spline  # noqa: E402

N = 180
# Local frame of each word: round(t * 30) - 2762, from words.json.
SURE = 32        # "sure"        the answer is complete
WRONG = 65       # "wrong."      the cross stamps onto the 2, the tile is there
ITS = 87         # "It's"
LOOKING = 99     # "looking"
UP = 118         # "up."
PREDICTING = 142  # "predicting." the camera is back on the answer
R_AT = (78, 89, 100)      # the three r's light, one per beat through "It's not looking"
LANDS = (6, 13, 20, 26)   # "There" " are" " 2" "."

sh = L.Shot('wrong', N)
c = L.coll('set')
L.backdrop(c)
L.lighting(c, target=(0, 0, 5.0), size=8)
RX, RZ = math.radians(-7), math.radians(13)
ph = L.phone(c, loc=(0, 0, 3.55), rot=(RX, 0, RZ))
ph.bubble("How many R's in strawberry?", side='right', y=1.92, size=0.30)
pcs = M.tokens(ph, ['There', ' are', ' 2', '.'], y0=0.80, size=0.46, line=1.6)
for pc, at in zip(pcs, LANDS):
    M.land(pc, at, -1, N)

# "wrong": the 2 turns red on its tile and a red cross stamps down right beside it (over the digit itself a cross
# hides the digit, and the digit is the point)
two, dot = pcs[2], pcs[3]
sp_w = L.text_width(' ', 0.46)
two_x = two.x + (two.w + sp_w) / 2
RED_TILE = (1.0, 0.56, 0.50)
bake_sock(two.glow.color, lambda f: (*L.mixc(L.ORANGE, M.RED, ease(f, WRONG - 3, WRONG))[:3], 1.0), -1, N)
bake_sock(two.glow.gain, lambda f: 0.8 * ease(f, WRONG - 2, WRONG + 1) + 0.3 * flare(f, WRONG + 1, rise=2, decay=9),
          WRONG - 3, N)
bake_sock(two.tile_col, lambda f: (*L.mixc(two.idle, RED_TILE, ease(f, WRONG - 2, WRONG + 1)), 1.0), WRONG - 3, N)
cross_x = dot.x + dot.w + 0.42
x_root, x_glow = M.cross(ph, cross_x, two.y - 0.03, size=0.46, arm=0.23)
L.pop(x_root, WRONG - 1, dur=7)
bake_sock(x_glow.gain, lambda f: 0.8 + 0.45 * flare(f, WRONG + 1, rise=2, decay=9), -1, N)

# the tile with the word, letter by letter, floating in front of the top of the phone
WORD = 'strawberry'
TW, TH, TT = 4.9, 2.0, 0.3            # tall: the word below, room above each r for the count
TS = min(0.9, 4.3 / L.text_width(WORD, 1.0))
LZ, CZ = -0.34, 0.50                 # letters' and count digits' height on the tile face
t_home = M.screen_pt(ph, 0.02, 3.52, 0.6)
tl = L.tile(c, ' ', loc=t_home, rot=(RX, 0, RZ), size=(TW, TH, TT), text_size=TS, name='berry')
inkm = L.ink('berry_ink')
total = L.text_width(WORD, TS)
yf = TT / 2 - 0.016 + 0.002
r_marks, r_glows, k = [], [], 0
for i, ch in enumerate(WORD):
    x = -total / 2 + L.text_width(WORD[:i], TS)
    w = L.text_width(ch, TS)
    mat = inkm
    if ch == 'r':
        g = L.Glow('berry_r%d' % k, M.RED, strength=1.25, off=L.INK, rough=0.42, tint_color=M.RED)
        g.gain.default_value = 0.0
        at = R_AT[k]
        bake_sock(g.gain, lambda f, at=at: 0.0 if f < at - 2 else 0.8 * ease(f, at - 2, at + 1) + 0.45 * flare(
            f, at + 1, rise=2, decay=8), -1, N)
        r_glows.append(g)
        r_marks.append(L.empty('berry_m%d' % k, c, (x + w / 2, -yf, CZ), parent=tl.root))
        mat = g.mat
        k += 1
    L.text('berry_l%d' % i, ch, TS, c, mat, loc=(x, -yf, LZ), rot=(PI / 2, 0, 0), align='LEFT', parent=tl.root)
up = Vector(M.screen_pt(ph, 0, 1, 0) - M.screen_pt(ph, 0, 0, 0))
# a soft light of its own, so the tile's face is as white as the rest of the studio
tl_light = L.off_floor(L.light('tile_fill', 'AREA', c, M.screen_pt(ph, -1.5, 5.0, 9.0), 1500.0, (1, 0.985, 0.97), size=7.0,
                               target=t_home, shadow=False))
tl_light.data.specular_factor = 0.3
L.pop(tl.root, WRONG - 6, dur=10)
bake_xform(tl.root, WRONG - 8, WRONG + 12,
           loc=lambda f: Vector(t_home) + up * (1.5 * (1 - L.ease_out(f, WRONG - 6, WRONG + 6, 3))),
           rot=lambda f: (RX + math.radians(10) * (1 - L.ease_out(f, WRONG - 6, WRONG + 8, 3)), 0, RZ))

# ---- camera: on the chat, up to take in the tile, back down onto the answer
K = dict(
    x=[(0, 0.0), (56, 0.0), (76, 0.02), (128, 0.02), (152, 0.0), (N, 0.0)],
    y=[(0, 1.28), (56, 1.22), (76, 2.47), (128, 2.43), (152, 1.04), (N, 0.98)],
    d=[(0, 22.6), (56, 21.6), (76, 26.8), (128, 26.2), (152, 17.6), (N, 16.6)],
    rise=[(0, 40.0), (56, 40.0), (76, 85.0), (128, 85.0), (152, 60.0), (N, 60.0)],
    yaw=[(0, -17.0), (56, -13.0), (76, -10.0), (128, -6.0), (152, -4.0), (N, -1.5)],
    pitch=[(0, 7.0), (56, 6.5), (76, 5.0), (128, 5.0), (152, 4.0), (N, 3.5)],
)


def seg(keys, f):
    """Eased blend between the keys (no overshoot)."""
    f = max(keys[0][0], min(keys[-1][0], f))
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= f <= b:
            return va + (vb - va) * L.smooth((f - a) / float(b - a))
    return keys[-1][1]


def blend(keys, f):
    """A smooth curve through the keys: the eased blend, averaged over a window so the camera never stops."""
    return sum(seg(keys, f + o) for o in (-8, -4, 0, 4, 8)) / 5.0


def cam_fn(f):
    pos, look = M.screen_cam(ph, blend(K['x'], f), blend(K['y'], f), blend(K['d'], f), yaw=blend(K['yaw'], f),
                             pitch=blend(K['pitch'], f))
    return dict(pos=pos, look=look, lens=85, fstop=5.0, focus=look, rise=blend(K['rise'], f))


cam = L.camera('cam', c)
L.bake_cam(cam, cam_fn, 0, N - 1)
sh.segment(0, N - 1, cam, [c])
for i, e in enumerate(r_marks):
    sh.marker('r%d' % (i + 1), e)
sh.marker('answer', lambda f: M.screen_pt(ph, 0.0, pcs[0].y))
sh.marker('two', lambda f: M.screen_pt(ph, two_x, two.y))
sh.marker('below', lambda f: M.screen_pt(ph, 0.0, pcs[0].y - 0.78))
sh.setup(top=M.TOP)
sh.render()
