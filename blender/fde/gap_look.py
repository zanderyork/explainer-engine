"""Look-dev stills for gap_lib's set dressing (not a shot).

    blender -b -P gap_look.py -- [--scale 50] [--only wide left right props]
Stills go to studio/out/blender/gap_look/.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fde_lib as L  # noqa: E402
import gap_lib as G  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.join(L.STUDIO, 'out', 'blender', 'gap_look')
scale = int(argv[argv.index('--scale') + 1]) if '--scale' in argv else 50
only = argv[argv.index('--only') + 1:] if '--only' in argv else ['wide', 'left', 'right']

sc = L.reset()
L.setup_render(sc, 'eevee', scale)
L.atmosphere(sc)
L.compositor(sc)
W = L.GapWorld()
D = G.dress(W)
L.lighting(W.c, target=(0, 0, -0.5), size=11)
for i, (u, v) in enumerate(((0.1, -0.2), (0.45, 0.1), (-0.3, 0.05))):
    L.pawn('engineer', W.c, loc=W.spot('left', u, v))
for i, (u, v) in enumerate(((-0.55, -0.55), (0.0, -0.62), (0.5, -0.5))):
    L.pawn('consultant', W.c, loc=W.spot('right', u, v), briefcase=True)
L.pawn('business', W.c, loc=(3.5, 1.15, D.floor_z))
L.pawn('business', W.c, loc=(4.35, -0.75, D.floor_z))

if 'wide' in only:
    cam = L.camera('cam_w', W.c)
    L.aim(cam, pos=(0.0, -25.0, 10.0), look=(0, 0, 0.2), lens=60, fstop=11, focus=(0, -1, 0.5), rise=170)
    sc.world.mist_settings.start, sc.world.mist_settings.depth = 27.0, 32.0
    L.render_still(sc, cam, os.path.join(OUT, 'wide.png'))
if 'left' in only:
    cam = L.camera('cam_l', W.c)
    L.aim(cam, pos=(-2.6, -9.5, 3.4), look=(-3.9, 2.0, 0.6), lens=50, fstop=8, focus=(-3.9, 2.0, 0.6), rise=150)
    L.render_still(sc, cam, os.path.join(OUT, 'left.png'))
if 'right' in only:
    cam = L.camera('cam_r', W.c)
    L.aim(cam, pos=(1.2, -10.5, 2.6), look=(3.6, 0.0, 1.5), lens=45, fstop=8, focus=(3.6, -0.5, 0.8), rise=150)
    L.render_still(sc, cam, os.path.join(OUT, 'right.png'))
if 'props' in only:
    P = L.coll('props')
    y = -2.6
    G.crate(P, loc=(-5.2, y, 0), rot=(0, 0, 0.3))
    G.crate(P, loc=(-4.6, y, 0), rot=(0, 0, -0.2), broken=2, seed=3)
    G.mini_machine(P, loc=(-3.9, y, 0.27), rot=(0, 0, 0.2))
    G.blueprint(P, loc=(-3.2, y, 0.04), rot=(0, 0, 0.4))
    G.page(P, loc=(-2.7, y, 0.02), rot=(0.9, 0, 0.2))
    G.page(P, loc=(-2.25, y, 0.02), rot=(1.0, 0, -0.3), kind=1)
    cam = L.camera('cam_p', P)
    L.aim(cam, pos=(-3.8, -10.5, 2.3), look=(-3.8, y, 0.25), lens=85, fstop=8, focus=(-3.8, y, 0.25), rise=150)
    L.render_still(sc, cam, os.path.join(OUT, 'props.png'))
