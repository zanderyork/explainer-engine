"""Shot `stream` (scene Stream.tsx), 139 frames, line 19 of the script, START 2623.

L19 "That's why the answer types out piece by piece. It's being made while you watch."

The phone, close: the question bubble at the top of the chat, and the answer arriving under it one token piece at a
time on a steady beat that starts on "types". Each piece appears already in its place in the sentence, flashes
orange (the text and a soft tile behind it) and settles to ink; the tiles stay as faint chips, so the joins show
that pieces are not whole words: Sun|light, sc|atters. On "made" the camera pushes in on the pieces still landing.

Run:  blender -b -P stream.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import mach_lib as M  # noqa: E402
from ai_lib import Vector, ease, lerp  # noqa: E402

N = 139
# Local frame of each word: round(t * 30) - 2623, from words.json.
TYPES = 27      # "types"   the first piece lands; one more every STEP frames
PIECE = 43      # "piece"
MADE = 96       # "made"    the camera pushes in on the newest piece
WATCH = 115     # "watch."
STEP = 6

PARTS = ['Sun', 'light', ' sc', 'atters', ' off', ' the', ' air', ',', ' and', ' blue', ' sc', 'atters', ' far',
         ' more', ' than', ' red', '.']

sh = L.Shot('stream', N)
c = L.coll('set')
L.backdrop(c)
L.lighting(c, target=(0, 0, 4.4), size=8)
ph = L.phone(c, loc=(0, 0, 3.55), rot=(math.radians(-7), 0, math.radians(13)))
ph.bubble('Why is the sky blue?', side='right', y=2.52, size=0.30)
pcs = M.tokens(ph, PARTS, y0=1.62, size=0.335, line=1.6)
for i, pc in enumerate(pcs):
    M.land(pc, TYPES + i * STEP, -1, N)


def newest(f):
    """Screen point of the piece that landed last (smoothed between pieces)."""
    s = max(0.0, min(len(pcs) - 1.0, (f - TYPES) / float(STEP)))
    i = int(s)
    j = min(len(pcs) - 1, i + 1)
    u = L.smooth(s - i)
    return Vector((lerp(pcs[i].cx, pcs[j].cx, u), lerp(pcs[i].y, pcs[j].y, u)))


def cam_fn(f):
    push = ease(f, MADE - 6, N + 8)
    drift = f / float(N)
    n = newest(min(f, N))
    x = lerp(0.0, 0.02 + 0.10 * n.x, push)
    y = lerp(1.30, n.y + 0.42, push)
    dist = lerp(22.6 - 1.6 * drift, 16.6, push)
    yaw = lerp(-17.0 + 5.0 * drift, -8.0, push)
    pos, look = M.screen_cam(ph, x, y, dist, yaw=yaw, pitch=lerp(7.0, 4.0, push))
    return dict(pos=pos, look=look, lens=85, fstop=lerp(3.4, 2.6, push), focus=look, rise=lerp(40, -20, push))


cam = L.camera('cam', c)
L.bake_cam(cam, cam_fn, 0, N - 1)
sh.segment(0, N - 1, cam, [c])
sh.marker('newest', lambda f: M.screen_pt(ph, *newest(f)))
sh.marker('answer', lambda f: M.screen_pt(ph, 0.0, pcs[0].y))
sh.setup(top=M.TOP)
sh.render()
