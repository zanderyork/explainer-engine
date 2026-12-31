"""Shot `payoff` (scene Payoff.tsx), 243 frames, lines 21-22 of the script, START 2942.

L21 "So A.I. never read your question. Electrons flipped switches, and words came out."
L22 "Follow for the next one."

The phone from the opening: the question bubble and the complete answer under it, in its token pieces. On
"Electrons" the screen turns clear for about a second and beneath the words is the chip: rows of fins and gates,
orange electrons streaming along every fin, gates switching. On "words" the screen is solid again and the answer
glows softly. On "Follow" the phone slides down and out and the stage is clear backdrop: the Remotion scene draws
the profile card there.

Run:  blender -b -P payoff.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import mach_lib as M  # noqa: E402
from ai_lib import MB, bake, bake_sock, bake_xform, ease, flare  # noqa: E402

N = 243
# Local frame of each word: round(t * 30) - 2942, from words.json.
QUESTION = 51    # "question."
ELECTRONS = 77   # "Electrons"  the screen turns clear: the chip under the words
FLIPPED = 98     # "flipped"    the gates switch harder
SWITCHES = 111   # "switches,"
WORDS = 132      # "words"      solid again, the answer glows
OUT = 150        # "out."
FOLLOW = 168     # "Follow"     the phone slides down and out
NEXT = 183       # "next"       (overlay: the Follow button is pressed)

PARTS = ['Sun', 'light', ' sc', 'atters', ' off', ' the', ' air', ',', ' and', ' blue', ' sc', 'atters', ' far',
         ' more', ' than', ' red', '.']

sh = L.Shot('payoff', N)
c = L.coll('set')
L.backdrop(c)
L.lighting(c, target=(0, 0, 4.4), size=8)
ph = L.phone(c, loc=(0, 0, 3.55), rot=(math.radians(-7), 0, math.radians(13)))
plate, solid = M.open_screen(ph)
ph.bubble('Why is the sky blue?', side='right', y=2.52, size=0.30)
pcs = M.tokens(ph, PARTS, y0=1.62, size=0.335, line=1.6)


def clear(f):
    """0 = the screen is its white self, 1 = it is clear glass."""
    return ease(f, ELECTRONS - 4, ELECTRONS + 4) - ease(f, WORDS - 12, WORDS - 1)


bake_sock(solid, lambda f: 1.0 - 0.97 * clear(f), -1, N)
for pc in pcs:
    pc.text.scale = (1, 1, 1)
    pc.tile.scale = (1, 1, 1)
    pc.tile.visible_shadow = False
    ts = M.fadeable(pc.tile.data.materials[0])
    bake_sock(ts, lambda f: 1.0 - clear(f), -1, N)
    # "words came out": the answer glows softly, the tiles warm with it
    bake_sock(pc.glow.gain, lambda f: 0.46 * flare(f, WORDS + 1, rise=5, decay=13), -1, N)
    bake_sock(pc.tile_col, lambda f, pc=pc: (*L.mixc(pc.idle, M.TILE_HOT, 0.36 * flare(f, WORDS + 1, rise=5, decay=11)),
                                             1.0), -1, N)

# ---- the chip under the glass: a field of transistors inside the phone, fins running across the screen
S = 0.2
fd = L.fin_field(c, nx=15, ny=50, lit=0.2, groups=10, seed=5, name='under')
fd.root.parent = ph.screen
fd.root.location = (0, 0, -0.11)
fd.root.scale = (S, S, S)
fd.obj.visible_shadow = False
L.twinkle(fd.glows, ELECTRONS - 6, WORDS + 4, seed=9, duty=0.45, period=(4, 11), fade=2)
strips, t_sock, g_sock = M.field_streams(c, fd)
bake_sock(t_sock, lambda f: 0.105 * f, -1, N)
bake_sock(g_sock, lambda f: ease(f, ELECTRONS - 3, ELECTRONS + 5) - ease(f, WORDS - 10, WORDS), -1, N)
mb = MB()                                      # the floor of the phone's inside, so no gap shows around the field
mb.rbox((3.3, 6.9, 0.01), (0, 0, -0.18), L.pbr('under_floor', (0.62, 0.68, 0.76, 1), rough=0.4), 0.42, segs=10)
back = mb.obj('under_floor', c, bevel=0, parent=ph.screen, wn=False)
back.visible_shadow = False

# ---- "Follow": the phone slides down and out
Z0 = 3.55
bake_xform(ph.root, FOLLOW - 6, FOLLOW + 16, loc=lambda f: (0, 0, Z0 - 13.5 * L.ease_in(f, FOLLOW - 5, FOLLOW + 10, 2.4)))

K = dict(
    x=[(0, 0.0), (68, 0.0), (100, -0.05), (124, 0.0), (152, 0.0), (N, 0.0)],
    y=[(0, 1.34), (68, 1.30), (100, 1.08), (124, 1.12), (152, 1.30), (N, 1.30)],
    d=[(0, 23.4), (68, 21.6), (100, 15.6), (124, 15.2), (152, 21.0), (N, 22.4)],
    yaw=[(0, -17.0), (68, -11.0), (100, -5.0), (124, -2.0), (152, 3.0), (N, 9.0)],
    pitch=[(0, 7.0), (68, 6.0), (100, 9.0), (124, 9.0), (152, 5.0), (N, 4.0)],
)


def seg(keys, f):
    f = max(keys[0][0], min(keys[-1][0], f))
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= f <= b:
            return va + (vb - va) * L.smooth((f - a) / float(b - a))
    return keys[-1][1]


def blend(keys, f):
    return sum(seg(keys, f + o) for o in (-8, -4, 0, 4, 8)) / 5.0


# the camera frames the place where the phone stood, also after it has left
ph.root.location = (0, 0, Z0)


def cam_fn(f):
    pos, look = M.screen_cam(ph, blend(K['x'], f), blend(K['y'], f), blend(K['d'], f), yaw=blend(K['yaw'], f),
                             pitch=blend(K['pitch'], f))
    return dict(pos=pos, look=look, lens=85, fstop=3.4, focus=look, rise=40)


cam = L.camera('cam', c)
sh.sc.frame_set(0)
L.bake_cam(cam, cam_fn, 0, N - 1)
sh.segment(0, N - 1, cam, [c])
sh.marker('answer', lambda f: M.screen_pt(ph, 0.0, pcs[0].y))
sh.setup(top=M.TOP)
# once the phone has left, the frame is plain backdrop on purpose: skip the flat-frame check there
_checked = sh._checked
sh._checked = lambda fp: None if int(os.path.basename(fp)[-8:-4] if fp.endswith('.png') and os.path.basename(
    fp)[:4].isdigit() else 0) >= FOLLOW + 2 else _checked(fp)
sh.render()
