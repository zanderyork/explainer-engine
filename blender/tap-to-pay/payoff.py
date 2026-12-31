"""Shot `payoff` (scene Payoff.tsx, lines 20-21, 190 frames): the same counter after the tap, seen from the
cashier's side, then a push into the reader's green tick, which warms to amber on "promise".

  blender -b -P payoff.py -- --still 150 --scale 50
  blender -b -P payoff.py -- --frames 0 189 --encode
"""
import math
import os
import sys
from math import radians

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dev_lib as L  # noqa: E402
from dev_lib import AMBER, GREEN, MM, Matrix, Vector, mix3, pulse, ramp, smooth  # noqa: E402

SHOT, N = 'payoff', 190
# Frames of the spoken words: round(t * 30) - 2056 (the scene starts at 68.52 s; the voice is locked).
F_SAW = 36       # "saw"      69.72
F_HAD = 97       # "had"      71.76
F_AND = 119      # "And"      72.507
F_BEEP = 129     # "beep"     72.84
F_PROMISE = 159  # "promise." 73.84

RIG_YAW = -60.0  # the reader is swivelled on its stand; the camera starts on the cashier's side of the counter
HOVER = dict(pos=Vector((0.0, -5.7, 173.2)), yaw=4.0, pitch=-12.0, roll=-2.0)


def phone_matrix(f):
    lift = smooth(ramp(f, 96, 152))  # the phone draws back as the camera goes in to the reader
    pos = HOVER['pos'] + Vector((0.7 * math.sin(f / 27.0), -38.0 * lift, 1.2 * math.sin(f / 17.5 + 0.6) + 52.0 * lift))
    return L.pose(pos, HOVER['yaw'], HOVER['pitch'] - 5.0 * lift + 0.4 * math.sin(f / 23.0), HOVER['roll'] + 0.5 * math.sin(f / 20.0 + 1.0))


# camera: (frame, azimuth relative to the reader, elevation, distance mm); look-at and focus in the rig's space (mm)
CAM = L.pchip_vec([
    (-4, (-61.0, 14.5, 885.0)),
    (0, (-60.0, 14.7, 880.0)),
    (108, (-46.0, 18.0, 800.0)),     # slow arc, three-quarter view
    (150, (-20.0, 35.0, 340.0)),     # push into the reader's screen
    (192, (-12.0, 38.0, 296.0)),
])
TARGET = L.pchip_vec([
    (-4, (0.0, 0.0, 66.0)), (108, (0.0, 2.0, 68.0)), (150, (0.0, 12.0, 78.0)), (192, (0.0, 12.0, 79.0)),
])
SCREEN_R = (0.0, 17.1, 94.8)
FOCUS = L.pchip_vec([(-4, SCREEN_R), (192, SCREEN_R)])
TICK = (L.SCREEN_C[0], L.SCREEN_C[1] + 7.4)  # centre of the tick on the reader's face (reader-local mm)


def build(args):
    import bpy
    L.reset()
    tex = L.make_textures()
    L.setup_render(args.scale, args.samples)
    rig = L.empty('rig')
    rig.rotation_euler = (0, 0, radians(RIG_YAW))
    counter = L.build_counter(-275.0, 625.0)
    reader = L.build_reader(rig, tex)
    phone = L.build_phone(tex)
    phone['root'].parent = rig
    energy = L.build_energy(reader['root'], 2)
    L.build_cup((72, -196, 0), 200)
    jar = L.build_jar((360, 25, 0))
    L.build_bokeh(85.0, 64.0, 260, seed=23)
    lights = L.build_lights(-110.0, counter, no_rim=[jar, reader['glass'], phone['glass']])
    lights['key'].energy = 3.0
    lights['fill'].energy = 0.18
    cam, focus = L.build_camera(65.0, 4.5)
    L.build_compositor()

    bpy.context.view_layer.update()
    rigm = rig.matrix_world.copy()
    frames = range(-2, N + 2)
    L.bake(phone['root'], frames, phone_matrix)

    def cam_pose(f):
        az, el, dist = CAM(f)
        tgt = rigm @ (Vector(TARGET(f)) * MM)
        return L.look(L.orbit(tgt / MM, az + RIG_YAW, el, dist), tgt)

    L.bake(cam, frames, cam_pose)
    focus.rotation_mode = 'XYZ'
    L.bake(focus, frames, lambda f: Matrix.Translation(rigm @ (Vector(FOCUS(f)) * MM)))

    # the two rings of the beep leave the tick, just above the glass
    for o, e in energy['rings']:
        o.location = (TICK[0] * MM, TICK[1] * MM, 3.0 * MM)
    energy['light_obj'].location = (TICK[0] * MM, TICK[1] * MM, 14 * MM)
    rp = reader['ripple']
    rp.nodes['C'].inputs[0].default_value = TICK[0] * MM
    rp.nodes['C'].inputs[1].default_value = TICK[1] * MM
    rp.nodes['W'].outputs[0].default_value = 0.0028

    def apply(f):
        warm = smooth(ramp(f, F_PROMISE - 1, F_PROMISE + 12))  # green -> amber on "promise"
        col = mix3(GREEN, AMBER, warm)
        beep = pulse(f, F_BEEP - 1, 2, 6) + 0.7 * pulse(f, F_BEEP + 6, 2, 6)
        reader['flip'].default_value = 1.0
        reader['tint'].default_value = (*col, 1)
        reader['strength'].default_value = 2.0 * (1 + 0.9 * beep + 0.5 * pulse(f, F_PROMISE - 1, 3, 8))
        reader['spill'].set_color(col)
        reader['spill'].energy = 14.0 * (1 + 0.8 * beep)
        reader['pool'].color = col
        reader['pool'].energy = 0.4
        reader['sym_c'].default_value = (*AMBER, 1)
        # as the camera goes in, the symbol and the lights above the screen go idle: they end up under the caption strip
        idle = smooth(ramp(f, F_AND - 7, F_AND + 27))
        reader['sym_e'].default_value = 0.9 * (1 - 0.92 * idle)
        for b in reader['leds']:
            L.set_led(b, col, 7.0 * (1 - 0.9 * idle))
        rp.nodes['COL'].outputs[0].default_value = (*col, 1)
        for k, (o, e) in enumerate(energy['rings']):
            start = F_BEEP - 1 + 7 * k
            p = ramp(f, start, start + 18)
            e.inputs['Color'].default_value = (*col, 1)
            if 0 < p < 1:
                L.set_ring(o, 11 + 62 * (1 - (1 - p) ** 2), 0.55)
                e.inputs['Strength'].default_value = 22.0 * (1 - p) ** 1.4
                L.set_ripple(rp, k, 11 + 62 * (1 - (1 - p) ** 2), 1.6 * (1 - p) ** 1.3)
            else:
                L.set_ring(o, 0.01)
                e.inputs['Strength'].default_value = 0.0
                L.set_ripple(rp, k, 0.0, 0.0)
        energy['light'].set_color(col)
        energy['light'].energy = 0.0
        phone['strength'].default_value = 1.5
        phone['glow'].default_value = 1.6
        phone['seal'].data.bevel_factor_end = 1.0
        phone['seal_e'].inputs['Strength'].default_value = 4.0

    points = {
        'phone': lambda: phone['root'].matrix_world @ phone['screen_local'],
        'reader': lambda: reader['root'].matrix_world @ reader['screen_local'],
    }
    return apply, points


if __name__ == '__main__':
    args = L.parse_args(SHOT, N)
    apply, points = build(args)
    L.render_shot(args, apply, points)
