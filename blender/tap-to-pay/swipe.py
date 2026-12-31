"""Shot `swipe` (line 22, 102 frames): an old swipe terminal, a card dragged through it, its number left hanging in the air.

  blender -b -P swipe.py -- [--frames A B] [--still N ...] [--scale 25|50|100] [--out DIR]

Shot-local frames of the spoken words (frame = round(t*30) - 2246):
  Send 0 | this 8 | to 12 | someone 17 | who 27 | still 34 | swipes 41 | end 102 (the last 20 frames hold)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Quaternion, Vector

import ins_lib as L
from ins_lib import MM, MB, clamp, lerp, ramp, smooth, smoother

SHOT, N = 'swipe', 102
F_SWIPES, F_HOLD = 41, 82
FONT_DIGITS = '/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf'

args = L.parse_args(SHOT)
scene = L.reset()
L.setup_render(scene, args, N, samples=20, mb_steps=2)
L.setup_compositor(scene, bloom=0.55, threshold=1.5, size=0.55)
L.setup_world(scene, boxes=[((0.5, -0.6, 0.75), 24, 14, L.WARM, 0.7), ((-0.7, 0.5, 0.75), 11, 8, L.BLUE, 0.3)], ambient=0.0006)

# ------------------------------------------------------------------ materials
plastic = L.pbr('shell', '#232325', rough=0.52, micro=(260, 0.06), bump=(2600, 0.10))
plastic2 = L.pbr('rail', '#1C1D20', rough=0.46, micro=(260, 0.06), bump=(2600, 0.10))
key_mat = L.pbr('keys', '#4A4B4F', rough=0.62, bump=(1800, 0.06))
key_dark = L.pbr('keys_dark', '#2F3035', rough=0.62, bump=(1800, 0.06))
legend = L.pbr('legend', '#8E9097', rough=0.6)
steel = L.brushed('head_steel', '#A4A6AB', rough=0.2, axis='Z', scale=3000, stretch=30, amount=0.08, bump=0.1)
screw = L.pbr('screw', '#7E8087', metallic=1.0, rough=0.3)
dark = L.pbr('void', '#020202', rough=0.8)
flex = L.pbr('flex', '#141416', rough=0.4, coat=0.5, coat_rough=0.2)
paper = L.pbr('paper', '#5E5B56', rough=0.8)
lcd_mat, lcd_em, _ = L.emit('lcd', L.hexlin('#93ACDE'), 0.9, blend=False)
lcd_ink = L.pbr('lcd_ink', '#0B0F1A', rough=0.4)
glass = L.pbr('lcd_glass', '#05070A', rough=0.08, coat=1.0, spec=0.7)
card_mat = L.pbr('card', '#0B1730', rough=0.24, micro=(300, 0.05), coat=0.6, coat_rough=0.08)
card_edge = L.pbr('card_core', '#D9DADF', rough=0.5)
stripe_mat = L.pbr('stripe', '#24160F', rough=0.3, micro=(1200, 0.05), coat=0.8, coat_rough=0.05, spec=0.8)
sig_mat = L.pbr('signature', '#77756F', rough=0.75)
ink_mat = L.pbr('card_print', '#3F5486', rough=0.5)
deboss = L.pbr('deboss', '#0E2248', rough=0.3, coat=0.6, coat_rough=0.1)
read_mat, read_em, _ = L.emit('read_glow', L.AMBER, 0.0, blend=False)

# ------------------------------------------------------------------ the terminal. X right, Y toward its front, Z up.
YZ = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # prism (a, b, c) -> world (c, a, b)
SLOPE = math.atan2(0.012, 0.152)
SLOT_X, SLOT_FLOOR = 39.1 * MM, 34 * MM


def top_z(y):
    return 0.044 - (y + 0.060) * math.tan(SLOPE)


mb = MB()
profile = [(0.092, 0.0), (0.092, 0.032), (-0.060, 0.044), (-0.062, 0.056), (-0.092, 0.056), (-0.092, 0.0)]
mb.prism(profile, -0.052, 0.0302, plastic, M=YZ)
body = mb.finish('terminal_body', bevel=3.0 * MM, seg=4)
mb = MB()
mb.box((0.0410, 0, 0.017), (0.022, 0.184, 0.034), plastic2)                                   # rail base
mb.box((0.0338, 0, 0.034 + 0.009), (0.0075, 0.184, 0.018), plastic2)                           # inner wall
mb.box((0.04635, 0, 0.034 + 0.00225), (0.0113, 0.184, 0.0045), plastic2)                      # low outer wall: the stripe rides above it
rail = mb.finish('rail', bevel=1.1 * MM, seg=3)
mb = MB()
mb.box((SLOT_X, 0, SLOT_FLOOR - 0.2 * MM), (3.4 * MM, 0.183, 0.5 * MM), dark)                 # slot floor
mb.finish('slot_floor', weighted=False)

# read head: a polished block clamped on the outer wall, flex tail, two screws
mb = MB()
mb.box((0.04640, 0, 0.0444), (0.0112, 0.0110, 0.0118), steel)
mb.cyl((0.0410, 0, 0.0444), 0.0048, 0.0090, steel, seg=28, axis='Y')
head = mb.finish('read_head', bevel=0.8 * MM, seg=3)
mb = MB()
for sy in (-1, 1):
    mb.box((0.0468, sy * 0.0085, 0.0412), (0.0100, 0.0050, 0.0054), plastic)
    mb.cyl((0.0476, sy * 0.0085, 0.0441), 0.0015, 0.0008, screw, seg=16)
    mb.box((0.0476, sy * 0.0085, 0.0445), (0.0022, 0.0003, 0.0002), dark, rot=Matrix.Rotation(0.6 * sy, 4, 'Z'))
mb.box((0.0522, 0, 0.0300), (0.0003, 0.0046, 0.0170), flex)
mb.finish('head_mount', bevel=0.3 * MM, seg=2)
mb = MB()
mb.box((0.04065, 0, 0.0444), (0.0004, 0.0005, 0.0085), read_mat)                              # the gap that reads
mb.box((0.0416, 0, 0.05035), (0.0007, 0.0084, 0.0003), read_mat)                              # and its glow along the top edge
gap = mb.finish('read_gap', weighted=False)
gap.visible_shadow = False
# printed pictogram on the outer wall: a card with its stripe, and an arrow of dashes
mb = MB()
for y0 in (-0.062, 0.050):
    mb.box((0.0521, y0, 0.0245), (0.0002, 0.0120, 0.0075), legend)
    mb.box((0.0522, y0, 0.0262), (0.0002, 0.0120, 0.0016), plastic2)
for i in range(5):
    mb.box((0.0521, -0.040 + i * 0.0065, 0.0245), (0.0002, 0.0034, 0.0009), legend)
mb.finish('rail_print', weighted=False)

# screen: recessed window, back-lit panel, a few dark blocks where characters would be
Rs = Matrix.Rotation(-SLOPE, 4, 'X')
sy0, sx0 = -0.034, -0.011


def on_top(x, y, lift=0.0):
    return Vector((x, y, top_z(y) + lift))


mb = MB()
mb.box(on_top(sx0, sy0, -0.0004), (0.066, 0.030, 0.0040), plastic2, rot=Rs)
mb.finish('lcd_bezel', bevel=0.8 * MM, seg=3)
mb = MB()
mb.box(on_top(sx0, sy0, 0.0016), (0.058, 0.022, 0.0004), lcd_mat, rot=Rs)
mb.finish('lcd_panel', weighted=False)
mb = MB()
k = 0
for row in range(2):
    for col in range(14):
        k += 1
        if L.hash01(k, 4) < 0.28 or (row == 1 and col > 8):
            continue
        y = sy0 - 0.0045 + row * 0.0085
        mb.box(on_top(sx0 - 0.0255 + col * 0.0039, y, 0.0019), (0.0026, 0.0052, 0.0002), lcd_ink, rot=Rs)
mb.finish('lcd_chars', weighted=False)
mb = MB()
mb.box(on_top(sx0, sy0, 0.0022), (0.060, 0.024, 0.0006), glass, rot=Rs)
lg = mb.finish('lcd_glass', bevel=0.2 * MM, seg=2)
glass.surface_render_method = 'BLENDED'
glass.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.22
lg.visible_shadow = False

# keypad: 4 x 4 rubber keys with pale legends
keys, marks = MB(), MB()
for r in range(4):
    for c in range(4):
        x = -0.0395 + c * 0.0162
        y = 0.004 + r * 0.0182
        mat = key_dark if c == 3 else key_mat
        keys.box(on_top(x, y, 0.0012), (0.0122, 0.0112, 0.0050), mat, rot=Rs)
        if c < 3:
            marks.box(on_top(x, y, 0.0038), (0.0012, 0.0042, 0.0002), legend, rot=Rs)
            if (r + c) % 2:
                marks.box(on_top(x, y - 0.0015, 0.0038), (0.0034, 0.0012, 0.0002), legend, rot=Rs)
        else:
            marks.box(on_top(x, y, 0.0038), (0.0060, 0.0012, 0.0002), legend, rot=Rs)
keys.finish('keys', bevel=1.3 * MM, seg=3)
marks.finish('key_legends', weighted=False)
# printer hump: slot and a curl of paper
mb = MB()
mb.box((-0.011, -0.078, 0.0562), (0.062, 0.0030, 0.0010), dark)
mb.finish('paper_slot', weighted=False)
mb = MB()
pts = []
for i in range(15):
    t = i / 14
    pts.append((-0.078 - 0.016 * t * t, 0.0560 + 0.030 * t - 0.006 * t * t))
outline = pts + [(p[0] - 0.0002, p[1] + 0.00012) for p in reversed(pts)]
mb.prism(outline, -0.040, 0.018, paper, M=YZ)
mb.finish('paper', weighted=False)
# cable out of the back
mb = MB()
mb.tube([(-0.030, -0.090, 0.012), (-0.030, -0.125, 0.008), (-0.045, -0.20, 0.004), (-0.11, -0.30, 0.004), (-0.25, -0.42, 0.004)], 0.0032, dark, seg=10)
mb.finish('cable')

# ------------------------------------------------------------------ the card: back toward the lens, stripe low in the slot
CW, CH, CT = 85.6 * MM, 53.98 * MM, 0.76 * MM
card = L.empty('card')
mb = MB()
faces = mb.prism(L.rrect(CW, CH, 3.2 * MM, 10), -CT / 2, CT / 2, card_mat)
ei = mb.mi(card_edge)
for fc in faces[2:]:
    fc.material_index = ei
mb.finish('card_body', bevel=0.12 * MM, seg=2, parent=card)
z = CT / 2
mb = MB()
STRIPE_Y = -CH / 2 + 5.5 * MM + 4.75 * MM
mb.box((0, STRIPE_Y, z), (CW - 0.02 * MM, 9.5 * MM, 0.03 * MM), stripe_mat)
mb.box((-10 * MM, 1.5 * MM, z), (54 * MM, 8.2 * MM, 0.03 * MM), sig_mat)
for i in range(6):
    mb.box((-10 * MM, (-1.6 + i * 1.25) * MM, z + 0.012 * MM), (53 * MM, 0.18 * MM, 0.02 * MM), ink_mat)
for i in range(4):
    mb.box(((-37 + 14) * MM - i * 1.6 * MM + 14 * MM, (11.5 + i * 2.2) * MM, z), ((40 - i * 6) * MM, 0.9 * MM, 0.02 * MM), ink_mat)
mb.box((30.5 * MM, 1.5 * MM, z), (12 * MM, 8.2 * MM, 0.03 * MM), ink_mat)
mb.box((27 * MM, 17.5 * MM, z), (17 * MM, 11 * MM, 0.03 * MM), L.pbr('holo', '#6F7FA8', metallic=1.0, rough=0.32))
mb.finish('card_back_print', parent=card, weighted=False)
# the embossed number shows through on the back as a mirrored dent
emb = L.text('card_emboss', '4729', 5.4 * MM, deboss, fontpath=FONT_DIGITS, extrude=0.03 * MM, parent=card,
             loc=(-16 * MM, 20.5 * MM, z + 0.005 * MM), spacing=1.25)
emb.scale = (-1, 1, 1)
CARD_R = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))).transposed()       # card X -> world Y, Y -> Z, Z (back) -> +X
CARD_Z = SLOT_FLOOR + CH / 2 + 0.15 * MM


def card_y(f):
    """Centre of the card along the slot: the swipe ends on "swipes", then it coasts to rest."""
    if f <= F_SWIPES:
        return lerp(-0.047, 0.046, ramp(f, -2, F_SWIPES) ** 0.92)
    return 0.046 + 0.013 * L.ease_out(f, F_SWIPES, F_HOLD + 6, 2.4)


def card_pos(f):
    return Vector((SLOT_X, card_y(f), CARD_Z + 0.15 * MM * math.sin(f * 0.21)))


def card_rot(f):
    lean = math.radians(1.2) + math.radians(0.35) * math.sin(f * 0.17)
    return (Matrix.Rotation(lean, 3, 'Y') @ Matrix.Rotation(math.radians(0.5) * math.sin(f * 0.13), 3, 'Z') @ CARD_R).to_quaternion()


L.bake(card, N, loc=card_pos, rot=card_rot)
# the head lights amber while it reads
L.bake_prop(read_em.inputs['Strength'], 'default_value', N,
            lambda f: 26 * (1 - smooth(f, F_SWIPES - 1, F_SWIPES + 3)) * (0.6 + 0.4 * abs(math.sin(f * 1.9)) * abs(math.sin(f * 0.83))))
read_light = L.point_light('read_light', (0.0400, 0, 0.0520), 0.0, L.AMBER, radius=1.5 * MM, shadow=False)
L.bake_prop(read_light.data, 'energy', N, lambda f: 0.004 * (1 - smooth(f, F_SWIPES - 1, F_SWIPES + 3)))

# ------------------------------------------------------------------ studio
fl = L.floor(z=0.0, fade=(0.14, 0.46), rough=0.22, color=(0.006, 0.006, 0.007, 1), center=(0.03, 0.02))
fl.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.2
key = L.area_light('key', (0.28, -0.36, 0.42), (0.03, 0, 0.05), 0.34, 17, color=L.hexlin('#FFDDB8'))
rim = L.area_light('rim', (-0.36, 0.10, 0.13), (0.03, 0, 0.06), 0.10, 4.5, color=L.BLUE, size_y=0.4)
fill = L.area_light('fill', (0.30, 0.36, 0.10), (0.04, 0.02, 0.05), 0.2, 0.7, color=L.hexlin('#FFE6CC'), shadow=False)
for lt_ in (key, rim):
    lt_.data.shadow_maximum_resolution = 0.0002
lcd_light = L.area_light('lcd_light', on_top(sx0, sy0, 0.012), on_top(sx0, sy0, 0.2), 0.04, 0.02, color=L.hexlin('#93ACDE'), shadow=False)


# ------------------------------------------------------------------ camera
def cam_target(f):
    rise = smoother(f, F_SWIPES - 6, F_SWIPES + 28)
    follow = 0.6 * (card_y(f) - 0.0)
    return Vector((0.040, 0.004 + follow, lerp(0.056, 0.076, rise)))


def cam_pos(f):
    settle = L.ease_out(f, 0, F_HOLD + 4, 2.0)
    drift = 0.0012 * ramp(f, F_HOLD, N)
    az = math.radians(lerp(42, 29, settle) - 0.8 * ramp(f, F_HOLD, N))
    el = math.radians(lerp(20, 24, settle))
    d = lerp(0.36, 0.41, smoother(f, F_SWIPES - 10, F_SWIPES + 30)) - drift
    return cam_target(f) + d * Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))


cam = L.camera(scene, lens=60, fstop=8.0, clip=(0.02, 20))


def cam_right(f):
    fw = (cam_target(f) - cam_pos(f)).normalized()
    return fw.cross(Vector((0, 0, 1))).normalized()


# ------------------------------------------------------------------ the number, lifted off the stripe and left in the air
red_mat, red_em, red_mix = L.emit('exposed', L.RED, 9.0, blend=False)
GLYPHS = ['dot', 'dot', 'dot', 'dot', None, '4', '7', '2', '9']
SLOTS = [i for i, g in enumerate(GLYPHS) if g]
GH, GS = 13.0 * MM, 10.0 * MM
glyphs = []
for i in SLOTS:
    g = GLYPHS[i]
    if g == 'dot':
        mbd = MB()
        mbd.cyl((0, 0, 0), 2.5 * MM, 1.4 * MM, red_mat, seg=28)
        o = mbd.finish('g_dot%d' % i, bevel=0.3 * MM, seg=2)
    else:
        o = L.text('g_' + g, g, GH, red_mat, fontpath=FONT_DIGITS, extrude=0.7 * MM, bevel=0.12 * MM)
    o.visible_shadow = False
    glyphs.append((i, o))
FORM_C = Vector((0.058, 0.052, 0.116))          # where the row hangs, between the card and the lens
F_REST = F_SWIPES + 30


def form_pos(i, f):
    g = min(f, 400)
    r = cam_right(F_HOLD)
    bob = Vector((0, 0, 0.45 * MM * math.sin(f * 0.13 + i * 0.9) + 0.02 * MM * (f - F_REST)))
    return FORM_C + r * ((i - 4) * GS) + bob + Vector((0.6 * MM * math.sin(f * 0.07 + i * 1.7), 0, 0))


def form_rot(i, f):
    zf = (cam_pos(F_HOLD) - FORM_C).normalized()
    xf = Vector((0, 0, 1)).cross(zf).normalized()
    yf = zf.cross(xf)
    q = Matrix((xf, yf, zf)).transposed().to_quaternion()
    wob = Quaternion((0, 0, 1), math.radians(5) * math.sin(f * 0.09 + i * 1.3)) @ Quaternion((1, 0, 0), math.radians(4) * math.sin(f * 0.11 + i * 2.1))
    return wob @ q


def start_pos(i, f):
    """On the stripe, riding with the card."""
    local = Vector(((i - 4) * 6.2 * MM, STRIPE_Y, CT / 2 + 0.5 * MM))
    return card_pos(f) + card_rot(f).to_matrix() @ local


def glyph_t(i, f):
    a = F_SWIPES - 1 + 1.5 * SLOTS.index(i)
    return ramp(f, a, a + 22)


def glyph_pos(i, f):
    t = glyph_t(i, f)
    e = 1 - (1 - t) ** 3
    p = start_pos(i, f).lerp(form_pos(i, f), e)
    return p + Vector((0.012, 0, 0.010)) * math.sin(math.pi * t) * (1 - t)      # peels outward first, then up


def glyph_rot(i, f):
    t = glyph_t(i, f)
    e = smooth(t, 0, 1)
    q0 = card_rot(f)
    q = q0.slerp(form_rot(i, f), e)
    return Quaternion((0, 0, 1), math.radians(55) * math.sin(math.pi * e) * (1 if i % 2 else -1)) @ q


def glyph_scale(i, f):
    t = glyph_t(i, f)
    return lerp(0.42, 1.0, L.back_out(t, 0, 1, 1.2)) if t > 0 else 0.42


for i, o in glyphs:
    L.bake(o, N, loc=lambda f, i=i: glyph_pos(i, f), rot=lambda f, i=i: glyph_rot(i, f), scale=lambda f, i=i: glyph_scale(i, f))
    L.bake_hide(o, N, lambda f, i=i: glyph_t(i, f) > 0)
L.bake_prop(red_em.inputs['Strength'], 'default_value', N,
            lambda f: 9.0 * (0.9 + 0.1 * math.sin(f * 0.5)) * (1 + 1.2 * math.exp(-max(0, f - F_SWIPES) / 5.0)))
red_light = L.point_light('red_light', FORM_C + Vector((0.01, 0, -0.004)), 0.0, L.RED, radius=0.03, shadow=True)
red_light.data.shadow_maximum_resolution = 0.0003
L.bake_prop(red_light.data, 'energy', N, lambda f: 0.085 * smooth(f, F_SWIPES, F_SWIPES + 22))
L.bake_prop(key.data, 'energy', N, lambda f: 17 * (1 - 0.45 * smooth(f, F_SWIPES, F_SWIPES + 26)))

L.bake_camera(cam, N, cam_pos, cam_target,
              focus=lambda f: L.vlerp(card_pos(f) + Vector((0.004, 0, 0)), FORM_C, 0.6 * smooth(f, F_SWIPES + 2, F_SWIPES + 26)),
              fstop=lambda f: 8.0)

# ------------------------------------------------------------------ markers and render
L.write_markers(scene, SHOT, N, {
    'card': card_pos,
    'digits': (lambda f: sum((glyph_pos(i, f) for i, _ in glyphs), Vector()) / len(glyphs), lambda f: f >= F_SWIPES),
    'head': lambda f: Vector((0.0464, 0, 0.0470)),
})
L.render(scene, args, N)
