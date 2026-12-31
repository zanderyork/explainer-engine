"""Shot `hook` (scene Hook.tsx, lines 1-4, 259 frames): the tap, the approval, and the rewind.

  blender -b -P hook.py -- --still 14 --scale 50
  blender -b -P hook.py -- --frames 0 258 --encode
"""
import math
import os
import sys
from math import radians

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dev_lib as L  # noqa: E402
from dev_lib import AMBER, GREEN, MM, Matrix, Vector, mix3, pulse, ramp, smooth  # noqa: E402

SHOT, N = 'hook', 259
# Frames of the spoken words (round(t * 30); the scene starts at 0.00 s and the voice is locked).
F_TAPPED = 14     # "tapped"    0.48
F_PAY = 29        # "pay."      0.96
F_NUMBER = 67     # "number"    2.24
F_NEVER = 79      # "never"     2.64
F_LEFT = 86       # "left"      2.88
F_AND = 121       # "And"       4.04
F_NO = 127        # "no"        4.24
F_CENT = 178      # "cent."     5.92
F_HERES = 204     # "Here's"    6.80
F_ACTUALLY = 218  # "actually"  7.28
F_HAPPENED = 232  # "happened." 7.72

RIG_YAW = -8.0
# phone poses in the rig's space (mm, degrees): hovering 2 cm over the reader's top, and far up its approach path
HOVER = dict(pos=Vector((0.0, -2.9, 183.1)), yaw=5.0, pitch=-20.0, roll=-3.0)
FAR = dict(pos=Vector((-28.0, -108.0, 333.0)), yaw=-12.0, pitch=-4.0, roll=11.0)


def phone_u(f):
    """Progress along the approach path: 0 far, 1 at the tap. Tap on F_TAPPED, rewind on F_ACTUALLY."""
    x = ramp(f, F_TAPPED - 28, F_TAPPED)
    u = 1 - (1 - x) ** 2.2
    u -= 0.28 * smooth(ramp(f, F_ACTUALLY, F_ACTUALLY + 7))         # time runs back, about three times as fast
    u += 0.06 * smooth(ramp(f, F_ACTUALLY + 6, F_ACTUALLY + 56))    # and it starts to come down again
    return u


def phone_matrix(f):
    u = phone_u(f)
    k = 1 - u
    pos = HOVER['pos'].lerp(FAR['pos'], k) + Vector((0, -30.0, 10.0)) * (k * u * 1.6)
    settle = -2.2 * math.exp(-(f - F_TAPPED) / 5.0) * math.cos((f - F_TAPPED) / 2.6) if F_TAPPED <= f < F_ACTUALLY else 0.0
    pos = pos + Vector((0.6 * math.sin(f / 27.0), 0.0, 1.0 * math.sin(f / 17.5 + 0.6) + settle))
    yaw = HOVER['yaw'] + (FAR['yaw'] - HOVER['yaw']) * k
    pitch = HOVER['pitch'] + (FAR['pitch'] - HOVER['pitch']) * k + 0.4 * math.sin(f / 23.0)
    roll = HOVER['roll'] + (FAR['roll'] - HOVER['roll']) * k + 0.5 * math.sin(f / 20.0 + 1.0)
    return L.pose(pos, yaw, pitch, roll)


# camera: (frame, azimuth, elevation, distance mm), look-at and focus points in the rig's space (mm)
CAM = L.pchip_vec([
    (-6, (-25.0, 6.0, 575.0)),
    (0, (-23.0, 7.0, 560.0)),
    (46, (-14.0, 9.5, 515.0)),      # L1: low and close
    (74, (5.0, 60.0, 400.0)),       # L2: up over the phone's screen
    (118, (12.0, 64.0, 372.0)),
    (152, (23.0, 22.0, 490.0)),     # L3: back down to the reader
    (206, (30.0, 18.5, 465.0)),
    (232, (33.0, 11.0, 590.0)),     # L4: ease back as the phone lifts
    (262, (37.0, 8.0, 680.0)),
])
TARGET = L.pchip_vec([
    (-6, (0.0, 10.0, 129.0)), (46, (0.0, 8.0, 127.0)),
    (74, (0.0, -2.0, 181.0)), (118, (0.0, -4.0, 179.0)),
    (152, (0.0, 4.0, 62.0)), (206, (0.0, 4.0, 63.0)),
    (232, (0.0, 6.0, 138.0)), (262, (0.0, 6.0, 152.0)),
])
SCREEN_R = (0.0, 17.1, 94.8)   # reader screen centre in the rig's space
SCREEN_P = (0.0, -1.5, 186.8)  # phone screen centre at the hover
FOCUS = L.pchip_vec([
    (-6, SCREEN_R), (48, SCREEN_R), (72, SCREEN_P), (118, SCREEN_P), (150, SCREEN_R), (262, SCREEN_R),
])


def build(args):
    L.reset()
    tex = L.make_textures()
    sc = L.setup_render(args.scale, args.samples)
    rig = L.empty('rig')
    rig.rotation_euler = (0, 0, radians(RIG_YAW))
    counter = L.build_counter()
    reader = L.build_reader(rig, tex)
    phone = L.build_phone(tex)
    phone['root'].parent = rig
    energy = L.build_energy(rig, 3)
    L.build_cup((-104, 225, 0), 25)
    jar = L.build_jar((300, 285, 0))
    L.build_bokeh(180.0, 62.0, 250)
    lights = L.build_lights(0.0, counter, no_rim=[jar])
    cam, focus = L.build_camera(65.0, 4.5)
    L.build_compositor()

    import bpy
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

    # where the signal jumps: between the reader's symbol and the top end of the phone's back
    p_sym = Matrix.Rotation(radians(L.READER_TILT), 4, 'X') @ Vector((L.SYMBOL_C[0] * MM, L.SYMBOL_C[1] * MM, 0)) + Vector((0, 0, L.READER_Z * MM))
    p_ph = L.pose(HOVER['pos'], HOVER['yaw'], HOVER['pitch'], HOVER['roll']) @ Vector((0, 58 * MM, -4.0 * MM))
    gap_c = (p_sym + p_ph) / 2
    gap_q = (p_ph - p_sym).to_track_quat('Z', 'Y')
    for o, _ in energy['rings']:
        o.location = gap_c
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = gap_q
    energy['light_obj'].location = gap_c
    T0 = F_TAPPED - 1  # the light is already there on the word's own frame
    rp = reader['ripple']
    rp.nodes['C'].inputs[0].default_value = L.SYMBOL_C[0] * MM
    rp.nodes['C'].inputs[1].default_value = L.SYMBOL_C[1] * MM

    def apply(f):
        back = 1 - smooth(ramp(f, F_ACTUALLY, F_ACTUALLY + 7))  # everything the tap did, undone by the rewind
        # reader screen: "$4.50" -> green tick on "pay", and back on the rewind
        flip = smooth(ramp(f, F_PAY, F_PAY + 2)) * (1 - smooth(ramp(f, F_ACTUALLY + 3, F_ACTUALLY + 5)))
        reader['flip'].default_value = flip
        reader['strength'].default_value = 2.0 * (1 + 1.0 * pulse(f, F_PAY, 2, 5) + 0.5 * pulse(f, F_ACTUALLY + 3, 2, 3))
        reader['tint'].default_value = (*GREEN, 1)
        green = smooth(ramp(f, F_PAY, F_PAY + 4)) * (1 + 1.2 * pulse(f, F_PAY, 2, 7)) * back
        reader['spill'].energy = 14.0 * green
        reader['pool'].energy = 0.8 * green
        # the symbol and the four status lights wake up on the tap
        near = smooth(ramp(f, F_TAPPED - 2, F_TAPPED)) * back
        reader['sym_c'].default_value = (*mix3((0.8, 0.85, 1.0), AMBER, near), 1)
        reader['sym_e'].default_value = 0.35 + near * (0.9 + 1.6 * pulse(f, F_TAPPED, 1, 6))
        for i, b in enumerate(reader['leds']):
            on = (1.0 if f >= F_TAPPED + 1 + 3 * i else 0.0) * (1.0 if f < F_ACTUALLY + 1 + 2 * (3 - i) else 0.0)
            L.set_led(b, mix3(AMBER, GREEN, smooth(ramp(f, F_PAY, F_PAY + 2)) * (1 - smooth(ramp(f, F_ACTUALLY, F_ACTUALLY + 2)))), 7.0 * on)
        # rings of light in the gap (they run backwards on the rewind)
        for k, (o, e) in enumerate(energy['rings']):
            p = ramp(f, T0 + 4 * k, T0 + 4 * k + 16)
            q = ramp(f, F_ACTUALLY + 2 * k, F_ACTUALLY + 2 * k + 8)
            if 0 < p < 1:
                L.set_ring(o, 6 + 78 * (1 - (1 - p) ** 2), 0.7)
                e.inputs['Strength'].default_value = 26.0 * (1 - p) ** 1.4
            elif 0 < q < 1:
                L.set_ring(o, 6 + 70 * (1 - q) ** 2, 0.6)
                e.inputs['Strength'].default_value = 16.0 * math.sin(math.pi * q)
            else:
                L.set_ring(o, 0.01)
                e.inputs['Strength'].default_value = 0.0
        energy['light'].energy = 220.0 * pulse(f, T0, 2, 7) + 14.0 * near + 90.0 * pulse(f, F_ACTUALLY, 2, 4)
        for i in range(3):
            p = ramp(f, T0 + 4 * i, T0 + 4 * i + 20)
            q = ramp(f, F_ACTUALLY + 2 * i, F_ACTUALLY + 2 * i + 9)
            if 0 < p < 1:
                L.set_ripple(rp, i, 4 + 160 * p, 3.5 * (1 - p) ** 1.3)
            elif 0 < q < 1:
                L.set_ripple(rp, i, 150 * (1 - q), 2.4 * math.sin(math.pi * q))
            else:
                L.set_ripple(rp, i, 0.0, 0.0)
        # phone: digits glow on "number", the seal closes from "never" to "left"
        phone['strength'].default_value = 1.5
        phone['glow'].default_value = 2.2 * smooth(ramp(f, F_NUMBER, F_NUMBER + 3)) * (1 + 0.8 * pulse(f, F_NUMBER, 3, 6)) * back
        draw = smooth(ramp(f, F_NEVER, F_LEFT)) * (1 - smooth(ramp(f, F_ACTUALLY, F_ACTUALLY + 5)))
        phone['seal'].data.bevel_factor_end = max(draw, 0.0)
        phone['seal_e'].inputs['Strength'].default_value = (4.5 * (1 + 2.5 * pulse(f, F_LEFT, 1, 7))) if draw > 0.001 else 0.0

    points = {
        'phone': lambda: phone['root'].matrix_world @ phone['screen_local'],
        'reader': lambda: reader['root'].matrix_world @ reader['screen_local'],
        'gap': lambda: ((phone['root'].matrix_world @ phone['screen_local']) + (reader['root'].matrix_world @ reader['screen_local'])) / 2,
    }
    return apply, points


if __name__ == '__main__':
    args = L.parse_args(SHOT, N)
    apply, points = build(args)
    L.render_shot(args, apply, points, shutter=lambda f: 0.9 if F_ACTUALLY <= f <= F_ACTUALLY + 14 else 0.5)
