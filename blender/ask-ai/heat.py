"""Shot `heat` (scene Heat.tsx), 189 frames, line 16 of the script, START 2153.

L16 "That's all this chip does. Trillions of times a second. And it burns seven hundred watts doing it."

  0..54     Close on the bare die of the module, its blocks firing in fast waves.
  55        "Trillions": the camera pulls back to the whole module as the firing goes faster still (overlay: an
            odometer too fast to read, PER SECOND).
  120       "burns": a liquid-cooling cold plate comes down onto the die, two coolant hoses with it: pale blue
            going in, tinted orange coming out, the flow visible as bands running along them.
  132       "seven": heat rises off the module in wavering ribbons, the edge of the die still glowing under the
            plate (overlay: the power climbing to 700 W).

Run:  blender -b -P heat.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import mach_lib as M  # noqa: E402
from ai_lib import MB, PI, Vector, bake_sock, bake_xform, clamp, ease, flare, lerp, smooth  # noqa: E402

import bpy  # noqa: E402

N = 189
# Local frame of each word: round(t * 30) - 2153, from words.json.
CHIP = 24        # "chip"
TRILLIONS = 55   # "Trillions"  pull back, faster still (overlay: the odometer)
SECOND = 89      # "second."
BURNS = 120      # "burns"      the cold plate seats on the die
SEVEN = 132      # "seven"      heat rises (overlay: the power meter)
WATTS = 151      # "watts"

sh = L.Shot('heat', N)
c = L.coll('set')
L.backdrop(c)
L.lighting(c, target=(0, 0.3, 0.7), size=6)
g = L.gpu_module(c, loc=(0, 0, 0.45), rot=(math.radians(5), 0, math.radians(-24)))
g.lid.hide_render = True
blocks = M.die_blocks(c, g)
bpy.context.view_layer.update()
DC = g.die.matrix_world.translation.copy()
MC = g.root.matrix_world @ Vector((0, 0.1, 0.25))

K = dict(
    d=[(0, 9.2), (50, 8.0), (86, 37.0), (114, 38.0), (136, 39.0), (N, 40.5)],
    el=[(0, 44.0), (50, 42.0), (86, 41.0), (114, 40.0), (136, 37.0), (N, 34.0)],
    az=[(0, 20.0), (50, 14.0), (86, 8.0), (114, 4.0), (136, -2.0), (N, -9.0)],
    up=[(0, 0.0), (50, 0.0), (86, 0.0), (114, 0.0), (136, 1.0), (N, 1.0)],
    w=[(0, 0.0), (50, 0.0), (86, 1.0), (N, 1.0)],
)


def seg(keys, f):
    f = max(keys[0][0], min(keys[-1][0], f))
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= f <= b:
            return va + (vb - va) * smooth((f - a) / float(b - a))
    return keys[-1][1]


def blend(keys, f):
    return sum(seg(keys, f + o) for o in (-8, -4, 0, 4, 8)) / 5.0


def far(f):
    return 0.3 + 0.7 * smooth((blend(K['d'], f) - 9.0) / 9.0)


blocks.far(far, -1, N)


# phase of the firing waves = running sum of 1 / period, so the speed-up on "Trillions" never jumps
PHASE = [0.0]
for k_ in range(1, N + 4):
    PHASE.append(PHASE[-1] + 1.0 / lerp(9.0, 4.2, ease(k_, TRILLIONS - 6, TRILLIONS + 14)))


def fire(f, u):
    t = PHASE[max(0, min(len(PHASE) - 1, int(f) + 1))]
    w = max(0.0, math.sin(2 * PI * (t - u * 1.9))) ** 2
    w2 = max(0.0, math.sin(2 * PI * (t * 0.61 + u * 3.1))) ** 2
    return min(1.0, 0.1 + 0.75 * w + 0.35 * w2)


M.fire(blocks, -1, N, fire)

# ---- the cold plate comes down onto the die on "burns"
SEAT = 0.302
plate = M.cold_plate(c)
plate.root.parent = g.root


def drop(f):
    return 12.0 * (1 - L.ease_out(f, BURNS - 14, BURNS + 1, 2.6)) + 0.05 * math.exp(-max(0, f - BURNS - 1) / 3.0) * \
        math.sin(max(0, f - BURNS - 1) * 1.3)


bake_xform(plate.root, -1, N, loc=lambda f: (0, 0.42, SEAT + drop(f)),
           rot=lambda f: (0, 0, math.radians(-10) * (1 - ease(f, BURNS - 14, BURNS))))
bake_sock(plate.t_in, lambda f: -0.075 * f, -1, N)       # in: the bands run down toward the plate
bake_sock(plate.t_out, lambda f: 0.075 * f, -1, N)       # out: away from it
# the die goes on working under the plate: its glow shows all round the plate's edge
rim = L.charge('rim_glow', strength=1.4)
mb = MB()
mb.rframe((2.62, 2.62), 0.2, 0.07, 0.03, (0, 0.42, SEAT - 0.03), rim.mat)
rim_o = mb.obj('rim_glow', c, bevel=0, parent=g.root, wn=False)
bake_xform(rim_o, -1, N, scale=lambda f: (1, 1, 1) if f >= BURNS - 1 else (0, 0, 0))
bake_sock(rim.gain, lambda f: ease(f, BURNS, BURNS + 6) * (0.75 + 0.25 * math.sin(f * 1.7)), -1, N)

# ---- heat coming off
spots = [g.root.matrix_world @ Vector(p) for p in ((-1.75, 0.3, 0.5), (-0.9, 2.1, 0.5), (0.5, 2.3, 0.5), (1.75, 0.9, 0.5),
                                                 (1.3, -1.1, 0.5), (-0.6, -1.2, 0.5), (0.1, 0.6, 0.9))]
w_obj, w_t, w_g = M.heat_wisps(c, spots, height=3.6, width=0.36)
bake_sock(w_t, lambda f: 0.045 * f, -1, N)
bake_sock(w_g, lambda f: 0.6 * ease(f, BURNS + 2, SEVEN + 10), -1, N)


def cam_fn(f):
    d = blend(K['d'], f)
    el, az = math.radians(blend(K['el'], f)), math.radians(blend(K['az'], f))
    dr = Vector((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    look = DC.lerp(MC, blend(K['w'], f)) + Vector((0, 0, 0.9 * blend(K['up'], f)))
    # pulled back, the module sits high in the stage: the foot of it is for the scene's numbers
    return dict(pos=look + dr * d, look=look, lens=85, fstop=4.0, focus=d, rise=lerp(M.RISE, 190, blend(K['w'], f)))


cam = L.camera('cam', c, mini=14)
L.bake_cam(cam, cam_fn, 0, N - 1)
sh.segment(0, N - 1, cam, [c])
sh.marker('die', g.die)
sh.marker('module', g.package)
sh.marker('plate', lambda f: plate.root.matrix_world @ Vector((0, 0, 0.5)))
sh.setup(top=M.TOP)
sh.render()
