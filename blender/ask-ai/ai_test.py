"""Proof sheet for ai_lib: five look stills of the white studio and the shared props.

    blender -b -P ai_test.py -- [--scale 50] [--only 1 2 3 4 5]

Stills (studio/out/blender/ask-ai/ai_test/):
    1_tiles.png    five token tiles in a row on the white floor, one active, one mid-flip, shallow depth of field
    2_gpu.png      the GPU module, three-quarter view, heat spreader lifted to show the die
    3_finfet.png   the transistor close up: gate on, electrons crossing the fin
    4_field.png    the field of transistors, wide, a scatter of them switching
    5_phone.png    the phone standing three-quarter with the question in a chat bubble
Each still prints its render time, the pixel box of the subject and the measured backdrop colour (the caption
strip, the host area and the corners must come out as PAPER #F4F3F0 = 244, 243, 240).
A 12-frame clip through the Shot path (frames, markers, mp4):
    blender -b -P ai_test.py -- --clip --encode
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.join(L.STUDIO, 'out', 'blender', 'ask-ai', 'ai_test')
SCALE = int(argv[argv.index('--scale') + 1]) if '--scale' in argv else 100
ONLY = [a for a in argv[argv.index('--only') + 1:] if a.isdigit()] if '--only' in argv else list('12345')


def studio(mist=(40.0, 90.0), **comp):
    """A fresh scene with the light look applied (what Shot.setup() does inside a shot)."""
    sc = L.reset()
    L.setup_render(sc, 'eevee', SCALE)
    L.atmosphere(sc, mist=mist)
    L.compositor(sc, **comp)
    return sc


def finish(sc, cam, name, subject):
    path = os.path.join(OUT, name)
    dt = L.render_still(sc, cam, path)
    m = L.measure(path)
    print('LOOK %s  %.2fs  box %s  top %s  bottom %s  corners %s  worst %.2f' % (
        name, dt, L.screen_box(sc, cam, subject), m['top'], m['bottom'], m['corners'], m['worst']), flush=True)


def tiles():
    sc = studio()
    c = L.coll('tiles')
    L.backdrop(c)
    L.lighting(c, target=(0, 0, 0.5), size=6)
    words = [('Why', '5195'), (' is', '374'), (' the', '279'), (' sky', '13180'), (' blue', '6437')]
    ts = []
    for i, (w, n) in enumerate(words):                      # a row receding into the blur, every tile turned to us
        ts.append(L.tile(c, w, n, loc=((i - 2) * 1.5, (2 - i) * 1.0, 0.5), rot=(0, 0, math.radians(10)),
                         name='tile%d' % i))
    ts[3].set_active(1.0)                                   # " sky" is the piece being worked on
    ts[1].root.location.z = 0.95                            # " is" is half way through its flip to a number
    ts[1].root.rotation_euler = (math.radians(-64), 0, math.radians(10))
    cam = L.camera('cam', c)
    L.aim(cam, pos=(5.0, -34.0, 8.6), look=(0.0, 0, 0.45), lens=85, fstop=2.4, focus=ts[3].root.location, rise=150)
    finish(sc, cam, '1_tiles.png', ts)


def gpu():
    sc = studio()
    c = L.coll('gpu')
    L.backdrop(c)
    L.lighting(c, target=(0, 0.3, 0.4), size=6)
    g = L.gpu_module(c, loc=(0, 0, 0.45), rot=(math.radians(5), 0, math.radians(-24)))     # floating a little
    g.lid.location.z = g.lid_z + 1.25                       # the heat spreader, lifted
    g.lid.rotation_euler = (math.radians(-7), math.radians(5), 0)
    cam = L.camera('cam', c)
    L.aim(cam, pos=(2.7, -24.5, 21.5), look=(0.1, 0.1, 0.5), lens=85, fstop=4.0, focus=g.die.matrix_world.translation,
          rise=150)
    finish(sc, cam, '2_gpu.png', [g])


def finfet():
    sc = studio()
    c = L.coll('fet')
    L.backdrop(c)
    L.lighting(c, target=(0, 0, 1.0), size=5)
    ft = L.finfet(c, loc=(0, 0, 0.42), rot=(0, 0, math.radians(-36)))
    ft.gate_glow.gain.default_value = 1.0                   # gate voltage applied
    L.electrons(ft, c, 0, 60, lambda f: True)
    sc.frame_set(40)
    cam = L.camera('cam', c)
    L.aim(cam, pos=(0.0, -27.5, 15.5), look=(0, 0, 0.8), lens=85, fstop=4.0,
          focus=ft.m_gate.matrix_world.translation, rise=150)
    finish(sc, cam, '3_finfet.png', [ft])


def field():
    sc = studio(mist=(44.0, 52.0))
    c = L.coll('field')
    L.backdrop(c)
    L.lighting(c, target=(0, 0, 0), size=24, angle=14)
    fd = L.fin_field(c, nx=70, ny=110, loc=(4.9, 42.6, 0.3), rot=(0, 0, math.radians(40)))   # a corner toward us
    fd.twinkle(0, 40, seed=4)
    sc.frame_set(20)
    cam = L.camera('cam', c, mini=6)
    L.aim(cam, pos=(0, -34.0, 15.0), look=(0, 6.0, 0), lens=50, fstop=2.8, focus=(0, 4.0, 0.5), rise=150)
    finish(sc, cam, '4_field.png', [])


def phone():
    sc = studio()
    c = L.coll('phone')
    L.backdrop(c)
    L.lighting(c, target=(0, 0, 3.5), size=8)
    ph = L.phone(c, loc=(0, 0, 3.52), rot=(math.radians(-9), 0, math.radians(26)))
    ph.bubble('Why is the sky blue?', side='right', y=1.7)
    cam = L.camera('cam', c)
    L.aim(cam, pos=(-1.6, -38.5, 8.4), look=(0, 0, 3.45), lens=85, fstop=4.0, focus=ph.screen.matrix_world.translation,
          rise=165)
    finish(sc, cam, '5_phone.png', [ph])


def clip():
    N = 12
    sh = L.Shot('ai_test_clip', N)
    c = L.coll('set')
    L.backdrop(c)
    L.lighting(c, target=(0, 0, 1.0), size=5)
    ft = L.finfet(c, loc=(0, 0, 0.42), rot=(0, 0, math.radians(-18)))
    L.bake_glow(ft.gate_glow, 0, N - 1, gain=lambda f: L.ease(f, 2, 6))
    L.electrons(ft, c, 0, N - 1, lambda f: f >= 3, n=18)
    cam = L.camera('cam', c)
    L.bake_cam(cam, lambda f: dict(pos=(-5.5 + 0.05 * f, -24.0, 12.0), look=(0, 0, 0.75), lens=85, fstop=4.0,
                                   focus=ft.m_gate.matrix_world.translation, rise=150), 0, N - 1)
    sh.segment(0, N - 1, cam, [c])
    sh.marker('gate', ft.m_gate)
    sh.marker('source', ft.m_source)
    sh.setup()
    sh.render()
    print('SEC_PER_FRAME %s' % sh.sec_per_frame)


if '--clip' in argv:
    clip()
else:
    for key, fn in (('1', tiles), ('2', gpu), ('3', finfet), ('4', field), ('5', phone)):
        if key in ONLY:
            fn()
