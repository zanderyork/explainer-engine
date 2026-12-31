"""Proof sheet for fde_lib: three stills, and a 10-frame clip through the Shot path.

Stills (studio/out/blender/fde_test/):
    blender -b -P fde_test.py -- [--scale 50] [--only a b c]
        a_pawns.png   close portrait of the four pawn kinds
        b_world.png   wide of the GapWorld, bridge at 0.6, an fde pawn standing on it
        c_canyon.png  low angle looking along the canyon
Clip (render, markers, encode end to end):
    blender -b -P fde_test.py -- --clip --encode
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fde_lib as L  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.join(L.STUDIO, 'out', 'blender', 'fde_test')


def stills():
    scale = int(argv[argv.index('--scale') + 1]) if '--scale' in argv else 100
    only = argv[argv.index('--only') + 1:] if '--only' in argv else ['a', 'b', 'c']
    sc = L.reset()
    L.setup_render(sc, 'eevee', scale)
    L.atmosphere(sc)
    L.compositor(sc)
    W = L.GapWorld()
    world_lights = L.lighting(W.c, target=(0, 0, -0.5), size=11)

    # (a) the four kinds in a row on the left mesa, close
    if 'a' in only:
        row = L.coll('row')
        y = -1.6
        kinds = ['engineer', 'business', 'consultant', 'fde']
        ps = [L.pawn(k, row, loc=(-4.9 + i * 0.97, y, 0), briefcase=(k == 'consultant'))
              for i, k in enumerate(kinds)]
        cx = -4.9 + 1.5 * 0.97 + 0.08
        cam = L.camera('cam_a', row)
        L.aim(cam, pos=(cx - 2.3, y - 16.4, 3.9), look=(cx, y, 0.45), lens=85, fstop=5.6, focus=(cx, y, 0.5), rise=170)
        sc.world.mist_settings.start, sc.world.mist_settings.depth = 16.0, 26.0
        L.render_still(sc, cam, os.path.join(OUT, 'a_pawns.png'))
        row.hide_render = True
        sc.world.mist_settings.start, sc.world.mist_settings.depth = 16.0, 34.0

    # (b) the whole world, the bridge at 0.6 with the fde on it
    if 'b' in only or 'c' in only:
        W.bridge(0.6)
        fde = L.pawn('fde', W.c, loc=W.bridge_tip(0.6) + L.Vector((-0.45, 0, 0)))
        eng = L.pawn('engineer', W.c, loc=W.spot('left', 0.55, 0.1))
        biz = L.pawn('business', W.c, loc=W.spot('right', -0.5, -0.1))
        con = L.pawn('consultant', W.c, loc=W.spot('right', 0.1, 0.25), briefcase=True)
    if 'b' in only:
        cam = L.camera('cam_b', W.c)
        L.aim(cam, pos=(1.8, -26.0, 12.0), look=(0, 0, -0.9), lens=58, fstop=11, focus=fde.head_world(), rise=190)
        sc.world.mist_settings.start, sc.world.mist_settings.depth = 27.0, 32.0
        L.render_still(sc, cam, os.path.join(OUT, 'b_world.png'))

    # (c) low, along the canyon, the bridge overhead
    if 'c' in only:
        cam = L.camera('cam_c', W.c)
        L.aim(cam, pos=(0.25, -13.5, -1.7), look=(0.0, 0.0, -0.35), lens=40, fstop=4.0, focus=fde.head_world(), rise=150)
        sc.world.mist_settings.start, sc.world.mist_settings.depth = 12.0, 30.0
        L.render_still(sc, cam, os.path.join(OUT, 'c_canyon.png'))


def clip():
    N = 10
    sh = L.Shot('fde_test_clip', N)
    W = L.GapWorld()
    L.lighting(W.c, target=(0, 0, -0.5), size=11)
    fde = L.pawn('engineer', W.c, loc=W.spot('left', 0.7, 0), morph=True)
    biz = L.pawn('business', W.c, loc=W.spot('right', -0.6, 0))
    W.bridge(lambda f: L.ease(f, 0, N - 1), 0, N - 1)
    L.hop(fde, [W.spot('left', 0.7, 0), W.spot('left', 1.0, 0) + L.Vector((0.6, 0, 0))], 0, N - 1)
    fde.bake_blend(lambda f: L.ease(f, 0, N - 1), 0, N - 1)
    fde.bake_glow(lambda f: L.ease(f, 2, N - 1), 0, N - 1)
    L.nod(biz, at=2, dur=7)
    cam = L.camera('cam', W.c)
    L.bake_cam(cam, lambda f: dict(pos=(1.5 - 0.03 * f, -21.0, 9.5), look=(0, 0, -0.9), lens=70, fstop=5.6,
                                   focus=(0, 0, 0.5), rise=170), 0, N - 1)
    sh.segment(0, N - 1, cam, [W.c])
    sh.marker('fde', fde.head)
    sh.marker('tip', lambda f: W.bridge_tip(L.ease(f, 0, N - 1)))
    sh.setup()
    L.compositor(sh.sc)
    sh.render()
    print('SEC_PER_FRAME %s' % sh.sec_per_frame)


if '--clip' in argv:
    clip()
else:
    stills()
