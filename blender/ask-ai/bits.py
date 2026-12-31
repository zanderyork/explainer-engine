"""Shot `bits` (scene Bits.tsx), 103 frames, line 13 of the script, START 1726.

L13 "Every number in the model is a row of ones and zeros."

Pull back from one blocked transistor to a row of sixteen standing side by side on one bar: the ones conduct
(orange gate, electrons running down the fin), the zeros are shut. Behind them, out of focus, more rows: the other
numbers. The overlay puts a 1 or a 0 over each, left to right from "row". Two of them flip once (bits 14 and 15,
which turns 0011001101111010 into 0011001101111100 = 13180, the id of " sky").

Run:  blender -b -P bits.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import nano_lib as N  # noqa: E402
from ai_lib import Vector, ease, lerp, ramp  # noqa: E402

FRAMES = 103
START = 1726
# Local frame of each word = round(t * 30) - START, from words.json.
ROW = 45        # "row"    1771  the digits start, left to right
ONES = 60       # "ones"   1786
ZEROS = 72      # "zeros." 1798  the last digit is up
FLIP_A = 82     # bit 14 turns on
FLIP_B = 90     # bit 15 turns off
BITS = [0, 0, 1, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 0, 1, 0]
IA, IB = 13, 14
PITCH = 2.5
Z0 = 1.0        # the bar floats a little above the floor, for a clear shadow

sh = L.Shot('bits', FRAMES)
N.need_from(sh)
sc = sh.sc
c = L.coll('set')
L.backdrop(c)
L.lighting(c, target=(0, 0, 1.0), size=22, angle=14)
M = N.mats()
rnd = random.Random(5)

row = L.empty('row', c, (0, 0, Z0), rot=(0, 0, -math.pi / 2))        # local x = toward the camera, local y = right
gm_on, gm_off = N.GateMat('g_on'), N.GateMat('g_off')
gm_a, gm_b = N.GateMat('g_a'), N.GateMat('g_b')
gm_on.set(1.0)
gm_a.bake(lambda f: ease(f, FLIP_A - 2, FLIP_A + 3), -1, FRAMES)
gm_b.bake(lambda f: 1 - ease(f, FLIP_B - 2, FLIP_B + 3), -1, FRAMES)
lanes = [(y, z, 1.0) for y, z, w in N.bead_lanes(0.05)]
flows = {k: N.Flow('flow_' + k, c, parent=row, period=0.34) for k in ('on', 'a', 'b')}
ys = [(i - 7.5) * PITCH for i in range(16)]
fets = []
for i, bit in enumerate(BITS):
    key = 'a' if i == IA else 'b' if i == IB else 'on' if bit else 'off'
    gm = {'a': gm_a, 'b': gm_b, 'on': gm_on, 'off': gm_off}[key]
    ft = N.fet(c, loc=(0, ys[i], 0), gm=gm, base=False, rails=False, gate_rail=0.62, name='bit%02d' % i)
    ft.root.parent = row
    fets.append(ft)
    if key != 'off':
        fl = flows[key]
        N.flow_beads(fl.mb, fl.glow.mat, -N.EPI_X, N.EPI_X, ys[i], period=0.34, radius=0.05, rnd=rnd, sub=2,
                     lanes=lanes)
for k, fl in flows.items():
    fl.finish()
flows['on'].bake(lambda f: True, -1, FRAMES, speed=0.12)
flows['a'].bake(lambda f: f >= FLIP_A, -1, FRAMES, speed=0.12, phase=0.4)
flows['b'].bake(lambda f: f < FLIP_B, -1, FRAMES, speed=0.12, phase=0.7)

# the bar they stand on (the same oxide as a single transistor's base)
mb = L.MB()
bl_, bw_ = N.FIN_L + 0.9, 16 * PITCH + 0.9


def ring(i, z):
    return (bl_ - 2 * i, bw_ - 2 * i, max(0.22 - i, 0.02), z, M.ox)


rings = [ring(0.03, -0.42), ring(0.0, -0.39), ring(0.0, -0.06)]
rings += [ring(0.06 * (1 - math.cos(k * math.pi / 8)), -0.06 + 0.06 * math.sin(k * math.pi / 8)) for k in range(1, 5)]
rings += [ring(0.2, 0.0), ring(0.222, -0.02), ring(0.244, 0.0)]
L.slab(mb, rings, segs=10)
L.sharpen(mb, 25)
mb.obj('bar', c, bevel=0.004, segs=2, parent=row, angle=25)

# the other numbers: more rows of sixteen in front and behind, as plain boxes, paler
g_far = [L.Glow('far_on%d' % i, (1.0, 0.62, 0.42), strength=0.6, off=(0.80, 0.795, 0.78), rough=0.3, halo=False)
         for i in range(3)]
fbl = [N.blink(30 + i, period=(22, 50), duty=0.75, fade=4) for i in range(3)]
for i, g in enumerate(g_far):
    L.bake_sock(g.gain, lambda f, i=i: fbl[i](f), -1, FRAMES)
g_off = L.Glow('far_off', strength=1.1, off=(0.80, 0.795, 0.78), rough=0.3, halo=False)
g_off.gain.default_value = 0.0
cs, ss, mi = [], [], []
for r in list(range(-3, 0)) + list(range(1, 15)):
    y0 = (2.0 + r * 11.0) if r > 0 else (r * 11.0 - 1.0)
    cs.append((0, y0, Z0 - 0.21))
    ss.append((bw_, bl_, 0.42))
    mi.append(0)
    for i in range(16):
        x = (i - 7.5) * PITCH
        cs += [(x, y0, Z0 + N.FIN_H / 2), (x, y0, Z0 + N.GATE_H / 2), (x, y0 - N.EPI_X, Z0 + 0.72),
               (x, y0 + N.EPI_X, Z0 + 0.72)]
        ss += [(N.FIN_W0, N.FIN_L, N.FIN_H), (N.GATE_W, N.GATE_L, N.GATE_H), (1.0, 0.5, 1.46), (1.0, 0.5, 1.46)]
        mi += [1, (4 + rnd.randrange(3)) if rnd.random() < 0.4 else 3, 2, 2]
me = N._box_mesh('far_rows', cs, ss, mi, [M.ox, M.si, M.cu2, g_off.mat] + [g.mat for g in g_far])
fo = L.bpy.data.objects.new('far_rows', me)
c.objects.link(fo)

X8 = ys[8]


def cam_fn(f):
    k = L.ease_out(f, -6, ROW - 3, 2.6)                       # the pull-back, settled by "row"
    drift = ramp(f, 0, FRAMES)
    d = lerp(30.0, 184.0, k) + 7.0 * drift
    look = Vector((lerp(X8, 0.0, k), 0.6, Z0 + 0.9))
    el, az = math.radians(lerp(28, 50, k)), math.radians(lerp(-14, -1, k) + 2.0 * drift)
    pos = look + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * d
    return dict(pos=pos, look=look, lens=85, fstop=2.8, focus=(look - pos).length, rise=lerp(60, 55, k))


cam = L.camera('cam', c, mini=45)
cam.data.clip_end = 1500
L.bake_cam(cam, cam_fn, 0, FRAMES - 1)
sh.segment(0, FRAMES - 1, cam, [c])
for i in range(16):
    sh.marker('b%d' % i, (lambda f, i=i: Vector(((i - 7.5) * PITCH, 2.9, Z0 + 1.5))))
sh.setup(mist=(150.0, 150.0), top=(0.724, 0.771))      # captions end at y 440
mist = sc.world.mist_settings
_apply = sh._apply


def apply(f):
    cam_ = _apply(f)
    d = (Vector(cam_fn(f)['pos']) - Vector(cam_fn(f)['look'])).length
    mist.start, mist.depth = d + 5.0, 50.0 + 0.12 * d
    return cam_


sh._apply = apply
sh.render()
if sh.sec_per_frame:
    print('SEC_PER_FRAME %.2f' % sh.sec_per_frame)
