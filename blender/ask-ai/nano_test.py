"""Look stills for nano_lib:  blender -b -P nano_test.py -- [--scale 50] [--only a b c d]
    a  one transistor, gate on, electrons crossing      b  the same, gate off: the pile-up at the source side
    c  the fin array with electrons and the virus       d  the wired block
Stills go to studio/out/blender/ask-ai/nano_test/."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import nano_lib as N  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.join(L.STUDIO, 'out', 'blender', 'ask-ai', 'nano_test')
SCALE = int(argv[argv.index('--scale') + 1]) if '--scale' in argv else 50
ONLY = [a for a in argv[argv.index('--only') + 1:] if len(a) == 1] if '--only' in argv else list('abc')


def studio(mist=(40.0, 90.0), **comp):
    sc = L.reset()
    L.setup_render(sc, 'eevee', SCALE)
    L.atmosphere(sc, mist=mist)
    L.compositor(sc, **comp)
    return sc


def one(on, name):
    sc = studio()
    c = L.coll('fet')
    L.backdrop(c)
    L.lighting(c, target=(0, 0, 1.0), size=5)
    ft = N.fet(c, loc=(0, 0, 0.42), rot=(0, 0, math.radians(-34)), gate_rail=2.4)
    ft.gm.set(1.0 if on else 0.0)
    N.NEED = {39, 40, 41}
    N.stream(ft, c, 0, 41, lambda f: on)
    sc.frame_set(40)
    cam = L.camera('cam', c)
    L.aim(cam, pos=(0.0, -24.5, 12.5), look=(0, 0, 0.8), lens=85, fstop=4.0,
          focus=ft.m_gate.matrix_world.translation, rise=150)
    L.render_still(sc, cam, os.path.join(OUT, name))


def array():
    sc = studio(mist=(60.0, 110.0), bottom=(0.115, 0.085))
    c = L.coll('arr')
    L.backdrop(c, z=-0.4)
    L.lighting(c, target=(0, 0, 1.0), size=22, angle=14)
    far = N.far_field(c, nx=60, ny=90, hole=(22, 37, 38, 51), rot=(0, 0, math.radians(28)))
    arr = N.fin_array(c, far, lambda ix, iy: (ix * 3 + iy * 5) % 4)
    N.NEED = {19, 20, 21}
    for g, (gm, fl) in enumerate(zip(arr.gms, arr.flows)):
        gm.set(1.0 if g != 2 else 0.0)
        fl.bake(lambda f, g=g: g != 2, 0, 21, phase=g * 0.3)
    v = N.virus(c, loc=far.cell(30, 47, 0) + L.Vector((0, 0, N.GATE_H + 2.9)), R=3.0)
    sc.frame_set(20)
    cam = L.camera('cam', c, mini=7)
    L.aim(cam, pos=(2.0, -44.0, 22.0), look=(0, 0, 1.5), lens=85, fstop=2.8, focus=far.cell(30, 44), rise=-60)
    L.render_still(sc, cam, os.path.join(OUT, 'c_array.png'))


for key, fn in (('a', lambda: one(True, 'a_on.png')), ('b', lambda: one(False, 'b_off.png')), ('c', array)):
    if key in ONLY:
        fn()
