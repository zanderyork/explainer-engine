"""Shot `multiply` (scene Multiply.tsx), 245 frames, line 8 of the script, START 1015.

L8 "To answer, it multiplies your numbers by its numbers. Hundreds of billions of times. For one piece of one word."

Three cameras on the one model:
  A (0-99)     close on the doorway of the first slab. The six ribbons slide in; on "multiplies" the first ribbon cell
               passes under the slab's reader cell: an orange x between them, a spark. More on "your", "numbers",
               "by", "numbers".
  B (100-170)  inside the doorways, flying down the model faster and faster behind the ribbons' glowing heads: slab
               after slab lights as they pass, the cells turning bluer the deeper they go (counter, overlay).
  C (171-244)  the far end. The last slabs light, and on "one" a single blank tile slides out toward us and holds,
               its edge softly orange. It stays blank.

Run:  blender -b -P multiply.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import num_lib as N  # noqa: E402
from ai_lib import PI, Vector, bake, bake_glow, bake_xform, clamp, ease, ease_out, flare, lerp, ramp, smooth, spring, vlerp  # noqa: E402

FR = 245
# Local frame of each word: round(t * 30) - 1015 (words.json).
MULTIPLIES = 30   # "multiplies"  the first cell meets the slab: x, spark
YOUR = 46         # "your"
NUMBERS = 53      # "numbers"
BY = 69           # "by"
ITS = 76          # "its"
NUMBERS2 = 85     # "numbers."
HUNDREDS = 106    # "Hundreds"    counter (overlay); we are flying down the model
BILLIONS = 127
TIMES = 147       # "times."
FOR = 171         # "For"         cut to the far end
ONE = 178         # "one"         the blank tile comes out
PIECE = 185
ONE2 = 209        # "one" (word)  it stays blank: a soft breath of its edge
WORD = 216
CUT_B, CUT_C = 100, FOR

sh = L.Shot('multiply', FR)
c = L.coll('set')            # floor, light, the model
cA = L.coll('feed')          # camera A: the sliding ribbons, the x's, the sparks
cB = L.coll('through')       # camera B: the ribbons running the whole length of the model
cC = L.coll('out')           # camera C: the blank tile
L.backdrop(c)
L.lighting(c, target=(0, N.STACK_Y, 5.0), size=26, angle=14)
SY = N.STACK_Y
FACE_Y = SY - N.SLAB_T / 2

st = N.model_stack(c)
P = st.pulse
# light inside the doorways, so the way through the model is never a dark hole: one long panel under the lintels
# shining down on the ribbons, a weaker one on the floor shining up at the lintels
LEN = N.N_SLABS * N.SLAB_PITCH
for nm, z, e, tz in (('in_down', N.DOOR_H - 0.06, 9000.0, 0.0), ('in_up', 0.03, 3500.0, 3.0)):
    L.light(nm, 'AREA', c, (0, SY + LEN / 2 - 1.0, z), e, (1.0, 0.985, 0.96), size=N.DOOR_W - 1.6, size_y=LEN,
            target=(0, SY + LEN / 2 - 1.0, tz), shadow=False)
# and one in the first doorway shining in, on the lintels behind it
L.light('in_front', 'AREA', c, (0, SY - 0.6, 0.8), 420.0, (1.0, 0.985, 0.96), size=N.DOOR_W - 1.0, size_y=1.3,
        target=(0, SY + 10.0, 0.8), shadow=False)

# ================================================================ A: the ribbons feed in
V0 = 0.066


def slide(f):
    """How far the ribbons have slid toward the model (units): a soft start, steady, then quicker."""
    if f < 3:
        d = 0.0
    elif f < 15:
        d = V0 * 6.0 * ((f - 3) / 12.0) ** 2
    else:
        d = V0 * (f - 9)
    return d + 0.004 * max(0.0, f - 58) ** 1.6


ribsA = []
for i in range(6):
    pts = N.ribbon_pts(i, y0=SY - 24.0, y1=N.RIB_STOP, xfn=lambda y, i=i: N.ribbon_x(i, y + 11.0))
    r = N.ribbon(cA, i, name='feed%d' % i, pts=pts, seed=300 + i)
    r.obj['front'], r.obj['hot'] = N.RIB_STOP + 0.4, 1.0
    bake_xform(r.obj, -1, CUT_B, loc=lambda f: (0, slide(f), N.RIB_Z))
    ribsA.append(r)

# the meetings: (frame, slot). Each one: the reader cell's frame lights, an x pops between the two cells, a spark.
MEET = [(MULTIPLIES, 3), (YOUR, 2), (NUMBERS, 4), (BY, 3), (NUMBERS2, 2)]
HX, HZ = [h[0] for h in N.head_cells()], N.head_cells()[0][1]
g_spark = L.charge('spark', strength=1.45)
rnd = random.Random(8)
for slot in sorted(set(m[1] for m in MEET)):
    hits = [m[0] for m in MEET if m[1] == slot]
    g = L.charge('head%d' % slot, strength=1.3, off=(0.62, 0.62, 0.61))
    bake_glow(g, -1, CUT_B, gain=lambda f, hits=hits: max(flare(f, h, 2, 9) for h in hits))
    mb = L.MB()
    mb.rframe((N.CELL_W + 0.16, N.CELL_L + 0.16), 0.11, 0.06, 0.05, (HX[slot], FACE_Y - 0.03, HZ), g.mat, rot=(PI / 2, 0, 0))
    mb.obj('head_frame%d' % slot, cA, bevel=0.008)
    gx = L.charge('x%d' % slot, strength=1.4)
    bake_glow(gx, -1, CUT_B, gain=lambda f, hits=hits: max(clamp(1.3 * flare(f, h, 2, 22)) for h in hits))
    mb = L.MB()
    for a in (PI / 4, -PI / 4):
        mb.rbox((0.95, 0.17, 0.09), (0, 0, 0), gx.mat, 0.08, rot=(PI / 2, a, 0), segs=4)
    xo = mb.obj('x%d' % slot, cA, bevel=0.012, loc=(HX[slot], FACE_Y - 0.45, 1.02))
    xo.visible_shadow = False

    def xs(f, hits=hits):
        v = 0.0
        for h in hits:
            v = max(v, spring(f, h - 2, freq=1.4, damp=9.0) * (1 - ease(f, h + 11, h + 17)))
        return v

    bake_xform(xo, -1, CUT_B, scale=xs, rot=lambda f, hits=hits: (0, 0.5 * (1 - ease_out(f, hits[0] - 2, hits[0] + 6)), 0))
    for h in hits:                                             # the spark: a few beads thrown out and gone
        for k in range(7):
            a = rnd.uniform(0, 2 * PI)
            d = Vector((math.cos(a) * rnd.uniform(0.5, 1.2), -rnd.uniform(0.2, 0.9), abs(math.sin(a)) * rnd.uniform(0.4, 1.0) + 0.2))
            mb = L.MB()
            mb.sphere(rnd.uniform(0.03, 0.055), (0, 0, 0), g_spark.mat, sub=2)
            o = mb.obj('spark', cA, bevel=0, wn=False)
            o.visible_shadow = False
            p0 = Vector((HX[slot], FACE_Y - 0.5, 1.02))
            life = rnd.randint(9, 15)

            def sl(f, p0=p0, d=d, h=h, life=life):
                t = clamp((f - h) / life)
                return p0 + d * (1 - (1 - t) ** 2) * 1.2 + Vector((0, 0, -0.9 * t * t))

            bake_xform(o, h - 2, h + life + 1, loc=sl,
                       scale=lambda f, h=h, life=life: 0.0 if f < h or f > h + life else 1.0 - ramp(f, h, h + life) ** 2)

CX = HX[3]
A0, A0K = Vector((CX - 5.9, SY - 11.2, 5.5)), Vector((CX - 0.3, SY, 1.2))
A1, A1K = Vector((CX - 2.7, SY - 7.2, 3.1)), Vector((CX, FACE_Y, 1.15))


def camA(f):
    g = ease(f, -8, MULTIPLIES + 6) * 0.82 + 0.18 * ramp(f, 0, CUT_B + 20)
    return dict(pos=vlerp(A0, A1, g), look=vlerp(A0K, A1K, g), lens=35, fstop=8.0,
                focus=Vector((CX, FACE_Y - 0.45, 1.02)), rise=90)


camA_ = L.camera('camA', c, mini=7)
L.bake_cam(camA_, camA, 0, CUT_B - 1)
sh.segment(0, CUT_B - 1, camA_, [c, cA])

# ================================================================ B: down the model, slab after slab
Y_FAR = SY + N.N_SLABS * N.SLAB_PITCH + 2.0
ribsB = []
for i in range(6):
    pts, y = [], SY - 4.0
    while y < Y_FAR:
        pts.append((N.SLOT_X[i], y, PI / 2))
        y += N.CELL_PITCH
    r = N.ribbon(cB, i, name='thru%d' % i, pts=pts, seed=500 + i)
    ribsB.append(r)


def cam_y(f):
    t = max(0.0, f - CUT_B)
    return SY + 0.4 + 0.75 * t + (2.9 / 140.0) * t * t


def frontB(f):
    return cam_y(f) + 13.0 + 3.0 * ramp(f, CUT_B, CUT_C)


for r in ribsB:
    N.bake_prop(r.obj, 'front', frontB, CUT_B - 1, CUT_C)
    r.obj['hot'], r.obj['tone'] = 1.0, 1.0


def camB(f):
    y = cam_y(f)
    sway = 0.18 * math.sin((f - CUT_B) * 0.09)
    return dict(pos=(0.3 + sway, y, 1.0), look=(0.15 - sway * 0.5, y + 22.0, 0.72), lens=25, fstop=8.0, focus=9.0, rise=40,
                roll=0.03 * math.sin((f - CUT_B) * 0.07))


camB_ = L.camera('camB', c, mini=4)
L.bake_cam(camB_, camB, CUT_B, CUT_C - 1)
sh.segment(CUT_B, CUT_C - 1, camB_, [c, cB])

# ================================================================ C: the far end, one blank tile
blank = L.tile(cC, ' ', None, name='blank')
# seen from low down the doorway shows many lintels, one behind the other: light their faces
L.light('out_fill', 'AREA', cC, (0, SY + 0.3, 0.7), 900.0, (1.0, 0.985, 0.96), size=N.DOOR_W - 1.0, size_y=1.2,
        target=(0, SY + 12.0, 1.0), shadow=False)
T_OUT = Vector((0.0, SY - 6.6, 0.86))


def blank_loc(f):
    g = ease_out(f, ONE - 5, ONE + 20, 3)
    p = vlerp((0.0, SY + 3.2, 0.72), T_OUT, g)
    p.z += 0.05 * math.sin((f - ONE) * 0.11) * ease(f, ONE + 14, ONE + 30)
    return p


bake_xform(blank.root, CUT_C - 1, FR, loc=blank_loc,
           rot=lambda f: (math.radians(-9) * ease(f, ONE, ONE + 22), 0, math.radians(13) * ease(f, ONE + 2, ONE + 26)))
blank.bake_active(lambda f: 0.5 * ease(f, ONE - 2, ONE + 10) + 0.3 * flare(f, ONE2, 5, 14), CUT_C - 1, FR)


def frontC(f):
    return lerp(SY + 38.0, SY - 6.0, ease(f, CUT_C - 2, ONE + 1))


def pulse_front(f):
    return -1.0e6 if f < CUT_B else (frontB(f) if f < CUT_C else frontC(f))


P.bake(-1, FR, front=pulse_front,
       gain=lambda f: 0.0 if f < CUT_B else (1.0 if f < CUT_C else lerp(1.0, 0.5, ease(f, ONE + 4, ONE + 30))),
       sustain=lambda f: 0.42 if f < CUT_C else lerp(0.6, 0.28, ease(f, ONE + 4, ONE + 30)))
for s_ in P.socks['dir']:
    bake(s_, 'default_value', lambda f: 1.0 if f < CUT_C else -1.0, -1, FR)

C0, C0K = Vector((5.0, SY - 16.5, 5.6)), Vector((0.0, SY - 1.0, 2.0))
C1, C1K = Vector((2.1, SY - 11.6, 2.1)), T_OUT + Vector((0.0, 0.0, 0.05))


def camC(f):
    g = ease(f, CUT_C - 6, ONE + 34)
    d = ramp(f, ONE + 20, FR + 20)
    return dict(pos=vlerp(C0, C1, g) + Vector((-0.5, 0.3, 0.1)) * d, look=vlerp(C0K, C1K, g), lens=50,
                fstop=lerp(6.0, 4.0, g), focus=vlerp((0, FACE_Y, 1.0), T_OUT, ease(f, ONE - 2, ONE + 16)), rise=150)


camC_ = L.camera('camC', c, mini=7)
L.bake_cam(camC_, camC, CUT_C, FR - 1)
sh.segment(CUT_C, FR - 1, camC_, [c, cC])

sh.marker('x', lambda f: Vector((CX, FACE_Y - 0.45, 1.02)))
sh.marker('blank', lambda f: blank.root.matrix_world.translation + Vector((0, 0, 0.55)))
sh.setup(mist=(34.0, 80.0), top=N.TOP_ZONE)
ms = sh.sc.world.mist_settings
bake(ms, 'start', lambda f: 16.0 if CUT_B <= f < CUT_C else 34.0, -1, FR)
bake(ms, 'depth', lambda f: 70.0 if CUT_B <= f < CUT_C else 80.0, -1, FR)
N.stepped(sh.sc.world, 'mist_settings.start')
N.stepped(sh.sc.world, 'mist_settings.depth')
if '--boxes' in sys.argv:
    for f in (30, 240):
        sh.sc.frame_set(f)
        print('BOX', f, L.screen_box(sh.sc, camA_ if f < CUT_B else camC_, [blank] if f > CUT_C else [ribsA[3]]))
sh.render()
