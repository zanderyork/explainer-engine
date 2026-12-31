"""Shot `field` (272 frames): lines 8-9 of the tap-to-pay reel.

L8 "Then the reader makes a magnetic field, flipping thirteen million times a second."
L9 "A coil in your phone feels it. That's why you have to be inches away."

Run: blender -b -P field.py -- [--frames A B] [--scale 25|50|75|100] [--out DIR] [--still N ...]
Final: --scale 75 (16 samples), then scaled to 1080x1920 on encode (see fld_lib.py).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fld_lib as L  # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
SHOT = 'field'
TOTAL = 272
MM = L.MM

# Shot-local frames of the spoken words (round(t*30) - round(24.32*30)); the voice is locked.
F_READER = 14     # "reader"   24.80 s
F_MAGNETIC = 33   # "magnetic" 25.44 s
F_FIELD = 48      # "field,"   25.92 s
F_FLIPPING = 66   # "flipping" 26.52 s
F_THIRTEEN = 79   # "thirteen" 26.96 s
F_COIL = 153      # "coil"     29.44 s
F_FEELS = 182     # "feels"    30.40 s
F_INCHES = 235    # "inches"   32.16 s
F_AWAY = 244      # "away."    32.48 s

AZ = 40.0
HALF = 9.0  # frames per half cycle of the alternating field once it "flips"
RISE = 78.0  # mm, where the phone goes on "inches"

smooth, lerp = L.smooth, L.lerp


def gap(f):
    """Distance between reader face and phone back at the coil centre, mm."""
    up = smooth(f, F_INCHES, F_INCHES + 15)
    down = smooth(f, F_INCHES + 19, TOTAL - 3)
    return lerp(L.GAP, RISE, up * (1 - down))


def flip(f):
    """(envelope 0..1, signed drive) of the alternating field."""
    if f < F_FLIPPING:
        return 1.0, 1.0
    s = math.sin(math.pi * (f - F_FLIPPING) / HALF + math.pi / 2)
    return abs(s), s


def field_phase(f):
    # steady upward flow first, then it swings back and forth with the drive
    ph = 0.0
    for k in range(0, int(f) + 1):
        ph += 0.085 * flip(k)[1]
    return ph


def coupling(f):
    """How much of the field reaches the phone coil: falls off fast with the gap."""
    g = gap(f)
    return 1.0 - smooth(g, 30.0, 46.0)


def reader_heat(f):
    on = smooth(f, F_READER, F_READER + 9)
    env = flip(f)[0]
    return on * (0.72 + 0.28 * env)


def phone_heat(f):
    on = smooth(f, F_COIL, F_COIL + 8)
    throb = smooth(f, F_FEELS - 4, F_FEELS + 2)
    env = flip(f)[0]
    level = lerp(0.8, 0.35 + 0.95 * env, throb)
    return on * level * coupling(f)


def main():
    args = L.parse_args(TOTAL)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = L.setup_render(args, TOTAL)
    M = L.build_materials()
    reader = L.build_reader(M)
    phone = L.build_phone(M)
    spec = L.field_spec(AZ)
    L.build_field(M, reader, spec)
    cam, tgt, foc = L.build_studio(M, AZ)

    # ---- camera: a slow arc and pull-back, then it cranes back with the phone on "inches"
    def cam_state(f):
        u = smooth(f, -20, TOTAL + 20)
        back = gap(f) - L.GAP  # 0..60
        az = lerp(AZ + 5, AZ - 6, u)
        dist = lerp(82, 94, u) + back * 0.95
        h = lerp(9.5, 8.5, u) + back * 0.12
        tocam, right = L.cam_basis(az)
        pos = tocam * dist + Vector((0, 0, h))
        aim = Vector((0, 0, 10.0 + back * 0.47)) + right * 2.0
        return pos, aim

    L.bake_xform(cam, lambda f: {'loc': cam_state(f)[0]}, TOTAL)
    L.bake_xform(tgt, lambda f: {'loc': cam_state(f)[1]}, TOTAL)
    L.bake_xform(foc, lambda f: {'loc': (0, 0, 8.0)}, TOTAL)
    cam.data.lens = 27.0
    cam.data.dof.aperture_fstop = 14.0

    # ---- phone
    L.bake_xform(phone, lambda f: {'loc': (0, 0, gap(f))}, TOTAL)

    # ---- energy
    L.bake_val('reader_heat', reader_heat, TOTAL)
    L.bake_val('reader_phase', lambda f: 3.2 * field_phase(f), TOTAL)
    L.bake_val('phone_heat', phone_heat, TOTAL)
    L.bake_val('phone_phase', lambda f: -2.6 * field_phase(f), TOTAL)
    L.bake_val('field_grow', lambda f: lerp(-0.1, 1.1, smooth(f, F_MAGNETIC, F_MAGNETIC + 26) ** 0.8), TOTAL)
    L.bake_val('field_gain', lambda f: 0.35 + 0.65 * flip(f)[0], TOTAL)
    L.bake_val('field_vis', lambda f: 1.0, TOTAL)
    L.bake_val('field_amp', lambda f: smooth(f, F_FIELD - 6, F_FIELD + 8), TOTAL)
    L.bake_val('field_phase', field_phase, TOTAL)
    L.bake_prop(bpy.data.lights['ReaderGlow'], 'energy', lambda f: 0.05 * reader_heat(f), TOTAL)
    L.bake_prop(bpy.data.lights['PhoneGlow'], 'energy', lambda f: 0.035 * phone_heat(f), TOTAL)
    pg = bpy.data.objects['PhoneGlow']
    L.bake_xform(pg, lambda f: {'loc': (0, 0, gap(f) - 4.0)}, TOTAL)

    # ---- markers
    tocam, right = L.cam_basis(AZ)
    side = right * 26.0 + tocam * 2.0  # the bracket stands beside the coils, on the open side
    pts = {
        'reader_coil': lambda f: (Vector((0, 0, 0)), True),
        'phone_coil': lambda f: (Vector((0, 0, gap(f) * MM)), True),
        'gap_top': lambda f: (Vector((0, 0, gap(f) * MM)), True),
        'gap_bottom': lambda f: (Vector((0, 0, 0)), True),
        'brk_top': lambda f: (side * MM + Vector((0, 0, gap(f) * MM)), True),
        'brk_bottom': lambda f: (side * MM, True),
        'brk_limit': lambda f: (side * MM + Vector((0, 0, 38.1 * MM)), True),
    }
    if args.still is None and not args.no_markers:
        L.write_markers(os.path.join(REPO, 'studio', 'src', 'reels', 'tap-to-pay', 'shots', f'{SHOT}.markers.json'), TOTAL, pts)
    L.render(args, SHOT, TOTAL, REPO)


main()
