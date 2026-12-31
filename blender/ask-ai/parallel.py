"""Shot `parallel` (scene Parallel.tsx), 151 frames, line 15 of the script, START 2002.

L15 "A GPU runs thousands of those at once. That's why A.I. lives on them."

One unbroken pull-out, from a few blocks to a row of racks.
  0..66     Just above the die: its surface is thousands of identical small blocks (each stands for a multiplier),
            a few ticking over, the camera rising.
  67        "once": every block fires orange together, then waves of firing sweep across the die.
  117       "lives": the camera is out at the whole module, lid off, the die pulsing.
  ..150     Still pulling out: the module is one of eight on its sled, the sled is one of a rack, the rack one of a
            row, every die and every status light pulsing.

Run:  blender -b -P parallel.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import mach_lib as M  # noqa: E402
from ai_lib import PI, Vector, bake_sock, clamp, ease, flare, lerp, smooth  # noqa: E402

import bpy  # noqa: E402

N = 151
# Local frame of each word: round(t * 30) - 2002, from words.json.
THOUSANDS = 36  # "thousands"
ONCE = 67       # "once."   every block fires together, then in waves
WHY = 98        # "why"
LIVES = 117     # "lives"   the whole module (overlay: GPU)
THEM = 132      # "them."   the sled, the rack, the row

sh = L.Shot('parallel', N)
c = L.coll('set')
L.backdrop(c)
# the rack row at the module's scale, turned so the rack fronts face the camera side (-y)
hall = M.data_hall(c, n=7, hero=3, open_slot=3, unit=10.0, sides=('r',), ceiling=False, floor=False)
hall.root.rotation_euler = (0, 0, PI / 2)
sl = hall.sled
sl.root.location = (0, -1.42, 0)                      # the sled is out
for m in sl.mods:
    m.lid.hide_render = True                          # lids off: the dies at work
hero = sl.mods[1]
blocks = M.die_blocks(c, hero)
for m in sl.mods:
    if m is not hero:
        o = blocks.obj.copy()
        c.objects.link(o)
        o.parent = m.die
bpy.context.view_layer.update()
DC = hero.die.matrix_world.translation.copy()
RC = hall.hero.root.matrix_world @ Vector((0, -1.2, 3.4))     # the hero rack's front, a little above the middle
L.lighting(c, target=DC, size=10)

LD = L.spline([(0, math.log(0.8)), (ONCE, math.log(3.4)), (LIVES, math.log(25.0)), (139, math.log(350.0)),
               (N - 1, math.log(440.0))])
EL = L.spline([(0, 50.0), (ONCE, 46.0), (LIVES, 41.0), (N - 1, 23.0)])
AZ = L.spline([(0, 32.0), (ONCE, 26.0), (LIVES, 20.0), (N - 1, 9.0)])


def far(f):
    return smooth((LD(f) - math.log(3.0)) / (math.log(15.0) - math.log(3.0)))


blocks.far(far, -1, N)


def fire(f, u):
    idle = 0.08 + 0.3 * max(0.0, math.sin(f * 0.31 + u * 23.0)) ** 4
    if f < ONCE - 2:
        return idle
    allf = flare(f, ONCE, rise=2, decay=8)
    w = max(0.0, math.sin(2 * PI * ((f - ONCE - 8) / 11.0 - u * 1.6))) ** 2 * ease(f, ONCE + 6, ONCE + 13)
    return min(1.0, max(allf, 0.95 * w) + 0.05)


M.fire(blocks, -1, N, fire)
L.twinkle(hall.glows + hall.hero.glows, -1, N, seed=6, duty=0.6, period=(3, 9), fade=2)
for i, g in enumerate(sl.leds):
    bake_sock(g.gain, lambda f, i=i: 0.75 + 0.25 * math.sin(f * 0.9 + i * 1.3), -1, N)
sl.front_glow.gain.default_value = 1.0


def cam_fn(f):
    d = math.exp(LD(f))
    el, az = math.radians(EL(f)), math.radians(AZ(f))
    dr = Vector((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    start = DC + Vector((0.16, -0.12, 0)) * (1 - ease(f, 0, ONCE))
    look = start.lerp(RC, 0.9 * ease(f, LIVES + 2, N + 4))
    return dict(pos=look + dr * d, look=look, lens=85, fstop=lerp(11.0, 4.0, smooth((LD(f) - 0.4) / 2.0)), focus=d, rise=M.RISE)


cam = L.camera('cam', c, clip=(0.02, 4000), mini=6)
L.bake_cam(cam, cam_fn, 0, N - 1)
# far out, panels a hair apart would fight for depth: keep the near clip in step with the distance
L.bake(cam.data, 'clip_start', lambda f: max(0.02, math.exp(LD(f)) * 0.25), -1, N)
sh.segment(0, N - 1, cam, [c])
sh.marker('die', hero.die)
sh.marker('module', hero.package)
sh.marker('rack', lambda f: hall.hero.root.matrix_world @ Vector((0, -1.2, 6.5)))
sh.setup(mist=(900.0, 1200.0), top=M.TOP)
sh.render()
