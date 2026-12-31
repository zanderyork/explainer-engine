"""Shot `adder` (scene Adder.tsx), 173 frames, line 14 of the script, START 1829.

L14 "Wire a few dozen switches together, and they can add. Wire up thousands, and they multiply."

28 transistors on one plate (the count of a standard full adder). "Wire": copper grows between them on two metal
levels above, a via down to every gate, source and drain. "add": two numbers arrive on the two input wires as
trains of pulses, lowest bit first (0101 and 0011), the block switches as each pair of bits passes, the carry going
round, and the sum leaves on the output wire (1000: one pulse, last). "thousands": the camera pulls up and out,
the block is one tile in an array of identical blocks wired in rows, pulses running along every track.

Run:  blender -b -P adder.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import nano_lib as N  # noqa: E402
from ai_lib import Vector, bake_sock, ease, lerp, ramp, smooth  # noqa: E402

FRAMES = 173
START = 1829
# Local frame of each word = round(t * 30) - START, from words.json.
WIRE = 0          # "Wire"       1829  the wiring starts to grow
TOGETHER = 38     # "together,"  1867
AND = 56          # "and"        1885  the wiring is complete, the numbers appear
ADD = 72          # "add."       1901  the pulses are going through
WIRE2 = 89        # "Wire"       1918
THOUSANDS = 103   # "thousands," 1932  pull up and out
MULTIPLY = 139    # "multiply."  1968
SLOT = [61, 66, 71, 76]            # when each pair of bits reaches the block (lowest bit first)
A_BITS, B_BITS, S_BITS = [1, 0, 1, 0], [1, 1, 0, 0], [0, 0, 0, 1]      # 0101 + 0011 = 1000
TOP = (0.724, 0.771)               # the caption strip now ends at y 440: calm paper above it

sh = L.Shot('adder', FRAMES)
N.need_from(sh)
sc = sh.sc
c = L.coll('set')
L.backdrop(c, z=-1.0)
L.lighting(c, target=(0, 0, 1.0), size=24, angle=14)
ROT = math.radians(-28)
arr = L.empty('array', c, rot=(0, 0, ROT))
cb = L.bpy.data.collections.new('block')
c.children.link(cb)
blk = N.block(cb, parent=None, grow=WIRE - 3)
blk.root.rotation_euler = (0, 0, ROT)
sc.view_layers[0].update()
BM = blk.root.matrix_world.copy()


def bp(x, y, z):
    return BM @ Vector((x, y, z))


nbl = [N.blink(70 + g, period=(7, 16), duty=0.45, fade=2) for g in range(4)]


def wave(g):
    """A group of gates switches as each pair of bits passes through (the carry keeps it busy on every slot)."""
    def fn(f):
        v = 0.0
        for k, t in enumerate(SLOT):
            a = t + 0.5 + ((g + k) % 4) * 0.9
            v = max(v, min(ease(f, a - 1.5, a + 0.5), 1 - ease(f, a + 2.5, a + 5.0)))
        return max(v, nbl[(g + 2) % 4](f) * ease(f, WIRE2 + 4, WIRE2 + 12))        # and on to the next numbers
    return fn


for g in range(4):
    blk.gms[g].bake(wave(g), -1, FRAMES)
    blk.flows[g].bake(lambda f, g=g: wave(g)(f) > 0.5, -1, FRAMES, speed=0.13, fade=3, phase=g * 0.3)
STAGE = {'i0': 1, 'i3': 1, 'rail1': 2, 'i2': 2, 'i1': 3, 'i4': 3, 'rail5': 1}
for nm, p in blk.strips.items():
    if nm in STAGE:                                        # A, B, SUM and the jog carry the pulses themselves
        bake_sock(p.level, lambda f, k=STAGE[nm]: wave(k)(f - 1.5), -1, FRAMES)

# the pulses: a train on each input wire, one on the output
g_p = N.bead_mat('pulse', strength=1.4)
ZP = N.Z2 + N.WT / 2 + 0.09


def pulse(name, y, xa, xb, t_end, speed=1.35):
    """A pulse running along a track from xa to xb, arriving at frame t_end."""
    mb = L.MB()
    mb.rbox((1.5, 0.46, 0.16), (0, 0, 0), g_p.mat, 0.22, segs=8)
    o = mb.obj(name, cb, bevel=0.03, segs=2, parent=blk.root, wn=False)
    o.visible_shadow = False
    t0 = t_end - (xb - xa) / speed
    for f in range(int(t0) - 3, int(t_end) + 5):
        v = min(ease(f, t0 - 1, t0 + 1.5), 1 - ease(f, t_end - 0.5, t_end + 2))
        o.location = (lerp(xa, xb, ramp(f, t0, t_end)), y, ZP)
        o.scale = (v, v, v)
        o.keyframe_insert('location', frame=f)
        o.keyframe_insert('scale', frame=f)
    return o


for k, t in enumerate(SLOT):
    if A_BITS[k]:
        pulse('pa%d' % k, N.track_y(4), -N.EXT + 1.0, N.BXS[1], t + 4)
    if B_BITS[k]:
        pulse('pb%d' % k, N.track_y(2), -N.EXT + 1.0, N.BXS[1], t + 4)
    if S_BITS[k]:
        pulse('ps%d' % k, N.track_y(3), N.BXS[3] + N.EPI_X, N.EXT - 0.6, t + 4 + 6.5, speed=0.75)

# the array: the eight blocks around it are the same block again (wired at the same time, busy with numbers of
# their own), the hundreds beyond are boxes
cn = L.bpy.data.collections.new('neighbour')
nb = N.block(cn, parent=None, grow=WIRE - 3, name='nb')
for g in range(4):
    nb.gms[g].bake(lambda f, g=g: nbl[g](f) * ease(f, AND + 6, AND + 16), -1, FRAMES)
    nb.flows[g].bake(lambda f, g=g: f > AND + 10 and nbl[g](f) > 0.5, -1, FRAMES, speed=0.13, fade=3, phase=g * 0.3)
for i in (-1, 0, 1):
    for j in (-1, 0, 1):
        if i or j:
            e = L.empty('nb_%d_%d' % (i, j), c, tuple(BM.to_3x3() @ Vector((i * N.BPX, j * N.BPY, 0))),
                        rot=(0, 0, ROT))
            e.instance_type = 'COLLECTION'
            e.instance_collection = cn
far_g = [L.Glow('far_g%d' % i, (1.0, 0.62, 0.42), strength=0.6, off=(0.86, 0.857, 0.845), rough=0.3, halo=False)
         for i in range(4)]
for i, g in enumerate(far_g):
    bake_sock(g.gain, lambda f, i=i: nbl[i](f) * ease(f, AND + 6, AND + 16), -1, FRAMES)
run, run_t = N.run_mat('run', arr)
bake_sock(run_t, lambda f: f * 0.12, -1, FRAMES)
lod = N.lod_block(c, run.mat, far_g)
NI, NJ = 17, 26
pts = [(i * N.BPX, j * N.BPY, 0) for i in range(-NI, NI + 1) for j in range(-NJ, NJ + 1) if abs(i) > 1 or abs(j) > 1]
N.instance_on_points(c, lod, pts, parent=arr)


def cam_fn(f):
    k = smooth(ramp(f, THOUSANDS - 4, FRAMES + 34))                      # still pulling out at the last frame
    t = ramp(f, 0, THOUSANDS)
    d = lerp(lerp(96.0, 132.0, L.ease_out(f, -8, 64, 2.0)) + 6 * t, 860.0, k ** 1.7)
    el = math.radians(lerp(lerp(42, 38, t), 58, k))
    az = math.radians(lerp(-7, 5, t) + 14 * k)
    look = Vector((0.5, 0, 1.2 + 6 * k))
    pos = look + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * d
    return dict(pos=pos, look=look, lens=lerp(85, 56, k), fstop=lerp(2.0, 16, k), focus=d, rise=60)


cam = L.camera('cam', c, mini=30)
cam.data.clip_end = 5000
L.bake_cam(cam, cam_fn, 0, FRAMES - 1)
sh.segment(0, FRAMES - 1, cam, [c])
sh.marker('a', lambda f: bp(-N.EXT + 4.2, N.track_y(4), N.Z2 + 0.4))
sh.marker('b', lambda f: bp(-N.EXT + 4.2, N.track_y(2), N.Z2 + 0.4))
sh.marker('sum', lambda f: bp(N.EXT - 2.6, N.track_y(3), N.Z2 + 0.4))
sh.marker('add', lambda f: bp(0, 0, N.Z2 + 0.6))
sh.setup(mist=(200.0, 200.0), top=TOP)
mist = sc.world.mist_settings
_apply = sh._apply


def apply(f):
    cam_ = _apply(f)
    d = (Vector(cam_fn(f)['pos']) - Vector(cam_fn(f)['look'])).length
    mist.start, mist.depth = d * 1.02 + 20, 80 + d * 1.1
    return cam_


sh._apply = apply
sh.render()
if sh.sec_per_frame:
    print('SEC_PER_FRAME %.2f' % sh.sec_per_frame)
