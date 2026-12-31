"""Shot `chip` (scene Chip.tsx), 197 frames, lines 9-10 of the script, START 1260.

L9  "So what actually does the math?"
L10 "This. One chip. Eighty billion transistors."

Two set-ups, one cut hidden in the dive.
  0..149    The GPU sled on the studio floor: eight modules, two rows of four. The camera is already sliding along
            the front row. On "This" one module lifts out of its socket and the camera settles on it, three-quarter,
            filling the stage. On "One" its aluminium lid lifts off and floats up out of frame: the bare die, dark
            and iridescent. On "Eighty" the camera dives straight at the die.
  150..196  Inside the die: the surface is blocks, a block is finer blocks, a finer block is an endless regular
            field of transistors, a scatter of them switching orange. The shot ends still diving, looking down at
            the field with one lit transistor at the centre (the next scene opens on one transistor).

Run:  blender -b -P chip.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import mach_lib as M  # noqa: E402
from ai_lib import MB, PI, Vector, bake, bake_sock, bake_xform, clamp, ease, flare, lerp, ramp, smooth  # noqa: E402

N = 197
# Local frame of each word: round(t * 30) - 1260, from words.json.
MATH = 43       # "math?"
THIS = 74       # "This."         the camera has settled on one module
ONE = 101       # "One"           the lid lifts off
CHIP = 108      # "chip."
EIGHTY = 132    # "Eighty"        the dive starts (overlay: the counter)
BILLION = 146   # "billion"
TRANS = 158     # "transistors."  (overlay: TRANSISTORS)
CUT = 150       # the dive passes through the die's surface

sh = L.Shot('chip', N)

# ================================================================ 1. the sled and the one module
c1 = L.coll('sled')
L.backdrop(c1)
SZ = 3.42
sl = M.sled(c1, loc=(0, 0, SZ), scale=10.0)
L.lighting(c1, target=(-2.0, 5.0, 6.0), size=10)
hero = sl.mods[1]
home = Vector(hero.root.location)
LIFT0, LIFT1 = THIS - 16, THIS + 8


def lift(f):
    return ease(f, LIFT0, LIFT1)


bake_xform(hero.root, LIFT0 - 1, LIFT1 + 1,
           loc=lambda f: (home.x, home.y - 0.03 * lift(f), home.z + 0.17 * lift(f)),
           rot=lambda f: (math.radians(7) * lift(f), 0, math.radians(-15) * lift(f)))
for i, g in enumerate(sl.leds):                           # the sled is running: every module's light is on
    bake_sock(g.gain, lambda f, i=i: 0.85 + 0.15 * math.sin(f * 0.21 + i), -1, CUT)
# the lid lifts off, turning a little, and floats up out of frame
bake_xform(hero.lid, ONE - 2, EIGHTY + 4,
           loc=lambda f: (0.0 + 0.4 * ease(f, ONE + 4, EIGHTY), 0.42 + 0.9 * ease(f, ONE + 4, EIGHTY),
                          hero.lid_z + 0.5 * ease(f, ONE - 1, ONE + 7) + 13.0 * L.ease_in(f, ONE + 3, EIGHTY, 2.0)),
           rot=lambda f: (math.radians(-9) * ease(f, ONE, ONE + 20), math.radians(6) * ease(f, ONE, ONE + 20),
                          math.radians(14) * ease(f, ONE + 2, EIGHTY)))

sh.sc.frame_set(THIS + 20)
import bpy  # noqa: E402
bpy.context.view_layer.update()
HC = hero.root.matrix_world @ Vector((0, 0.3, 0.2))        # the lifted module's middle
DC = hero.die.matrix_world.translation.copy()              # the middle of the die's top face
DN = (hero.die.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
sh.sc.frame_set(0)

P = L.spline([(-1, Vector((-17.5, -19.0, 28.5))), (48, Vector((-11.0, -19.8, 28.8))),
              (THIS + 4, HC + Vector((-10.5, -21.5, 19.0))), (EIGHTY, HC + Vector((-8.6, -22.6, 19.6)))])
K = L.spline([(-1, Vector((-9.2, 5.0, 6.6))), (48, Vector((-4.2, 5.2, 6.8))), (THIS + 4, HC), (EIGHTY, HC)])
O0 = (Vector(P(EIGHTY)) - DC)
D0 = O0.length
O0h = Vector((O0.x, O0.y, 0)).normalized()
DIVE_DIR = (DN + 0.22 * O0h).normalized()                  # almost straight down the die's normal
D1 = 3.3


def cam1(f):
    if f <= EIGHTY:
        pos, look = Vector(P(f)), Vector(K(f)).lerp(DC, ease(f, ONE, EIGHTY))
    else:
        u = clamp((f - EIGHTY) / float(CUT - EIGHTY))
        d = math.exp(lerp(math.log(D0), math.log(D1), u ** 1.6))
        dr = O0.normalized().lerp(DIVE_DIR, smooth(clamp(u * 1.5))).normalized()
        pos, look = DC + dr * d, DC
    return dict(pos=pos, look=look, lens=85, fstop=lerp(3.2, 4.5, ease(f, THIS - 10, THIS + 10)),
                focus=(look - pos).length, rise=M.RISE)


cam_a = L.camera('cam_sled', c1)
L.bake_cam(cam_a, cam1, 0, CUT - 1)

# ================================================================ 2. inside the die
c2 = L.coll('die')
L.lighting(c2, target=(0, 0, 0), size=40, rim=0.0, soft=0.3)
V0, V1 = 1100.0, 8.8            # how many units wide the picture is at the cut and on the last frame
m1 = L.die_mat('die_far', scale=0.35 / 400.0)             # blocks 400 across
m2 = L.die_mat('die_mid', scale=0.35 / 30.0)              # a block is finer blocks, 30 across


def paling(mat):
    """Let a die material turn into the pale silicon of the small world: returns the socket to bake (0..1)."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    b = n['Principled BSDF']
    v = n.new('ShaderNodeValue')
    src = b.inputs['Base Color'].links[0].from_socket
    l.new(L._mix(n, l, v.outputs[0], src, (0.60, 0.66, 0.75)), b.inputs['Base Color'])
    l.new(L._math(n, l, 'SUBTRACT', 1.0, v.outputs[0]), b.inputs['Metallic'])
    return v.outputs[0]


pale1 = paling(m1)
pale2 = paling(m2)
mb = MB()
mb.box((9000, 9000, 1.0), (0, 0, -14.0), m1)
mb.obj('die_far', c2, bevel=0, wn=False)
mb = MB()
mb.box((300, 300, 2.0), (0, 0, -2.6), m2)
mb.obj('die_mid', c2, bevel=0.05, segs=2)
fd = L.fin_field(c2, nx=140, ny=226, lit=0.16, groups=10, seed=11)
fd.twinkle(CUT - 2, N + 2, seed=5, duty=0.4, period=(6, 18))
CX, CY = 70, 113
one = Vector(fd.local(CX, CY))
og = L.charge('one_gate', strength=1.35)                  # the one the next scene is about
mb = MB()
mb.box((0.29, 0.43, 0.45), (one.x, one.y, 0.215), og.mat)
mb.obj('one_gate', c2, bevel=0.02, segs=2)
bake_sock(og.gain, lambda f: 0.9 + 0.1 * math.sin(f * 0.6), CUT - 1, N)


def view(f):
    t = f - CUT
    return math.exp(math.log(V0) - (0.15 * t - (0.09 / (2 * 46.0)) * t * t))


# the dark die pales as the camera falls into it: by the time the transistors show, everything is their pale silicon
bake_sock(pale1, lambda f: 1.0 - smooth(clamp((math.log(view(f)) - math.log(380.0)) / (math.log(900.0) - math.log(380.0)))),
          CUT - 1, N)
bake_sock(pale2, lambda f: 1.0 - 0.5 * smooth(clamp((math.log(view(f)) - math.log(200.0)) / (math.log(600.0) - math.log(200.0)))),
          CUT - 1, N)


def cam2(f):
    h = view(f) / 0.2365
    az = math.radians(16.0) * (f - CUT) / float(N - CUT)
    hx = O0h.x * math.cos(az) - O0h.y * math.sin(az)
    hy = O0h.x * math.sin(az) + O0h.y * math.cos(az)
    tilt = lerp(0.22, 0.42, ease(f, CUT + 14, N + 6))      # leans over as it gets close, so the field has depth
    dr = Vector((hx * tilt, hy * tilt, 1.0)).normalized()
    look = Vector((one.x, one.y, 0.2))
    return dict(pos=look + dr * h, look=look, lens=85, fstop=4.0, focus=h, rise=M.RISE)


cam_b = L.camera('cam_die', c2, clip=(0.5, 20000), mini=6)
L.bake_cam(cam_b, cam2, CUT, N - 1)
# from high up the layers are a hair apart: keep the near clip in step with the height so they never fight
bake(cam_b.data, 'clip_start', lambda f: max(0.5, view(f) / 0.2365 * 0.2), CUT - 1, N)

sh.segment(0, CUT - 1, cam_a, [c1])
sh.segment(CUT, N - 1, cam_b, [c2])
sh.marker('module', hero.package, 0, CUT - 1)
sh.marker('die', hero.die, 0, CUT - 1)
sh.marker('one', lambda f: Vector((one.x, one.y, 0.45)), CUT, N - 1)
sh.setup(mist=(70.0, 120.0), top=M.TOP)
bake(sh.sc.world.mist_settings, 'start', lambda f: 70.0 if f < CUT else 60000.0, -1, N)
sh.render()
