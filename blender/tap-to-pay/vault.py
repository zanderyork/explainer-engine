"""Shot `vault` (lines 6-7, 304 frames): the phone comes apart, one chip opens like a vault, the stand-in card rises.

  blender -b -P vault.py -- [--frames A B] [--still N ...] [--scale 25|50|100] [--out DIR]

Shot-local frames of the spoken words (frame = round(t*30) - 426):
  unlocked 6 | vault 35 | chip 90 | secrets 124 | Inside 161 | not 179 | card 191 | number 198
  stand-in 227 | phone 265 | only 277 | end 304
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

import ins_lib as L
from ins_lib import MM, MB, clamp, lerp, ramp, smooth, smoother

SHOT, N = 'vault', 304
FONT_DIGITS = '/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf'
F_UNLOCK, F_VAULT, F_CHIP, F_SECRETS, F_INSIDE = 6, 35, 90, 124, 161
F_NOT, F_CARD, F_NUMBER, F_STANDIN, F_PHONE, F_ONLY = 179, 191, 198, 227, 265, 277
F_LOCK = 262          # from here the card is rigid with the phone (the threads tie it there)

args = L.parse_args(SHOT)
scene = L.reset()
L.setup_render(scene, args, N, samples=20, mb_steps=2)
glare = L.setup_compositor(scene, bloom=0.55, threshold=1.6, size=0.6)
world = L.setup_world(scene, boxes=[((-0.5, -0.35, 0.9), 24, 14, L.WARM, 0.8), ((0.7, 0.75, 0.55), 11, 8, L.BLUE, 0.9),
                                    ((-0.9, 0.1, 0.3), 7, 5, L.WARM, 0.35)], ambient=0.001)

# ------------------------------------------------------------------ the phone, back up, long side toward camera
ROOT_Z = 0.062
ph = L.build_phone(internals=True, no_se=True)
root, LAY, M = ph['root'], ph['layers'], ph['mats']


def yaw(f):
    return math.radians(-90 + 27 - 0.085 * f - 6 * smooth(f, 0, 60))


def root_M(f):
    return Matrix.Translation((0, 0, ROOT_Z)) @ Matrix.Rotation(yaw(f), 4, 'Z') @ Matrix.Rotation(math.pi, 4, 'X')


L.bake(root, N, loc=lambda f: (0, 0, ROOT_Z), rot=lambda f: root_M(f).to_quaternion())

# Exploded offsets along the depth axis, millimetres toward the back (= up in this shot).
GAP = {'back': 78, 'coil': 56, 'battery': 34, 'board': 15, 'frame': 0, 'display': -18}
DELAY = {'back': 0, 'coil': 2, 'battery': 4, 'board': 6, 'frame': 0, 'display': 3}


def lift(k, f):
    """How far layer k has moved toward the back at frame f, in metres."""
    a = F_UNLOCK + DELAY[k]
    d = GAP[k] * L.back_out(f, a, a + 26, 1.1)
    if k in ('back', 'coil'):                       # "vault": the cover layers lift away and leave
        d += (150 if k == 'back' else 135) * L.ease_in(f, F_VAULT, F_VAULT + 40, 2.2)
    if k in ('battery', 'board', 'display'):        # "phone": what is left seats back into the frame
        d *= 1 - smoother(f, 236, 262)
    return d * MM


for k, o in LAY.items():
    L.bake(o, N, loc=lambda f, k=k: (0, 0, -lift(k, f)))
for k in ('back', 'coil'):
    for o in LAY[k].children_recursive:
        L.bake_hide(o, N, lambda f: f < F_VAULT + 34)

bx, by, bw, bh = ph['board_rect']
SE_LOCAL = Vector((bx + L.SE_X * MM, by + L.SE_Y * MM, ph['z_comp']))   # in the board layer, on the board surface
CHIP_H = 1.5 * MM


def chip_world(f, up=CHIP_H):
    """A point `up` metres above the secure element's footprint centre."""
    return root_M(f) @ (SE_LOCAL + Vector((0, 0, -lift('board', f) - up)))


# ------------------------------------------------------------------ materials of this shot
amber_seam, seam_em, _ = L.emit('seam_glow', L.AMBER, 0.0)
cav_mat, cav_em, _ = L.emit('cavity_glow', L.AMBER, 0.0)
lid_mat = L.brushed('se_lid', '#3B3C42', rough=0.3, axis='X', scale=5200, stretch=30, amount=0.1, bump=0.12)
door_mat = L.brushed('se_door', '#55575E', rough=0.24, axis='Z', scale=4200, stretch=1, amount=0.08, bump=0.06)
bolt_mat = L.pbr('se_bolt', '#8B8E96', metallic=1.0, rough=0.22)
silk = L.pbr('silk', '#C9CCD2', rough=0.6)
trace_mat = L.pbr('trace', '#1D2A33', rough=0.3, coat=0.5, coat_rough=0.15)

# cavity floor: concentric amber rings
nt = cav_mat.node_tree
tc = nt.nodes.new('ShaderNodeTexCoord')
ln = nt.nodes.new('ShaderNodeVectorMath')
ln.operation = 'LENGTH'
nt.links.new(tc.outputs['Object'], ln.inputs[0])
wv = nt.nodes.new('ShaderNodeMath')
wv.operation = 'SINE'
ms = nt.nodes.new('ShaderNodeMath')
ms.operation = 'MULTIPLY'
ms.inputs[1].default_value = 2 * math.pi / (0.46 * MM)
nt.links.new(ln.outputs['Value'], ms.inputs[0])
nt.links.new(ms.outputs[0], wv.inputs[0])
mr = nt.nodes.new('ShaderNodeMapRange')
mr.inputs['From Min'].default_value = -1
mr.inputs['From Max'].default_value = 1
mr.inputs['To Min'].default_value = 0.35
mr.inputs['To Max'].default_value = 1.0
nt.links.new(wv.outputs[0], mr.inputs['Value'])
mul = nt.nodes.new('ShaderNodeMath')
mul.operation = 'MULTIPLY'
mul.inputs[1].default_value = 0.0      # keyed: cavity brightness
nt.links.new(mr.outputs['Result'], mul.inputs[0])
nt.links.new(mul.outputs[0], cav_em.inputs['Strength'])
cav_gain = mul.inputs[1]


# ------------------------------------------------------------------ the secure element: a chip with a vault door
def build_se(anchor):
    """Built in the anchor's frame: +Z out of the board, millimetres scaled to metres. Hinge on -X (away from camera)."""
    out = {}
    s = 6.2
    mb = MB()
    mb.box((0, 0, 0.275 * MM), (s * MM, s * MM, 0.55 * MM), M.chip)
    mb.finish('se_body', bevel=0.06 * MM, seg=2, parent=anchor)
    # perimeter pads, fan-out traces and silk-screen corner marks on the board around it
    mb = MB()
    for i in range(11):
        t = (i - 5) * 0.5
        for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            cx, cy = (dx * (s / 2 + 0.05) + abs(dy) * t, dy * (s / 2 + 0.05) + abs(dx) * t)
            mb.box((cx * MM, cy * MM, 0.06 * MM), ((0.3 if dx else 0.2) * MM, (0.3 if dy else 0.2) * MM, 0.12 * MM), M.gold)
    mb.finish('se_pads', parent=anchor, weighted=False)
    mb = MB()
    for i in range(11):
        t = (i - 5) * 0.5
        if i % 2 == 0:
            ln_ = 0.9 + 0.5 * L.hash01(i, 5)
            mb.box(((s / 2 + 0.2 + ln_ / 2) * MM, t * MM, 0.012 * MM), (ln_ * MM, 0.09 * MM, 0.024 * MM), trace_mat)
            mb.box((t * MM, -(s / 2 + 0.2 + ln_ / 2) * MM, 0.012 * MM), (0.09 * MM, ln_ * MM, 0.024 * MM), trace_mat)
            mb.cyl(((s / 2 + 0.2 + ln_) * MM, t * MM, 0.02 * MM), 0.11 * MM, 0.04 * MM, M.gold, seg=10)
    mb.finish('se_traces', parent=anchor, weighted=False)
    mb = MB()
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        mb.box((sx * (s / 2 + 0.42) * MM, sy * (s / 2 + 0.05) * MM, 0.008 * MM), (0.09 * MM, 0.9 * MM, 0.016 * MM), silk)
        mb.box((sx * (s / 2 + 0.05) * MM, sy * (s / 2 + 0.42) * MM, 0.008 * MM), (0.9 * MM, 0.09 * MM, 0.016 * MM), silk)
    mb.cyl(((s / 2 + 0.45) * MM, (s / 2 + 0.45) * MM, 0.008 * MM), 0.13 * MM, 0.016 * MM, silk, seg=12)
    mb.finish('se_silk', parent=anchor, weighted=False)

    # lid: a machined block with a round opening, a raised collar and eight bolts
    R_IN = 1.9
    mb = MB()
    n = 48
    inner = [(R_IN * MM * math.cos(math.radians(360 * i / n + 3.75)), R_IN * MM * math.sin(math.radians(360 * i / n + 3.75))) for i in range(n)]
    mb.ring(L.rrect(5.7 * MM, 5.7 * MM, 0.7 * MM, 11), inner, 0.55 * MM, 1.32 * MM, lid_mat)
    mb.finish('se_lid', bevel=0.09 * MM, seg=3, parent=anchor)
    mb = MB()
    mb.ring(L.circle(2.42 * MM, 64), L.circle(R_IN * MM, 64), 1.3 * MM, 1.5 * MM, door_mat)
    mb.finish('se_collar', bevel=0.05 * MM, seg=2, parent=anchor)
    mb = MB()
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        if abs(math.degrees(a) - 180) < 30:
            continue                                  # the hinge sits here
        mb.cyl((2.17 * MM * math.cos(a), 2.17 * MM * math.sin(a), 1.54 * MM), 0.15 * MM, 0.1 * MM, bolt_mat, seg=6)
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):            # corner screws of the lid
        mb.cyl((sx * 2.42 * MM, sy * 2.42 * MM, 1.335 * MM), 0.2 * MM, 0.07 * MM, bolt_mat, seg=20)
        mb.box((sx * 2.42 * MM, sy * 2.42 * MM, 1.372 * MM), (0.3 * MM, 0.05 * MM, 0.02 * MM), M.dark,
               rot=Matrix.Rotation(L.hash01(sx * 3 + sy, 2) * 3, 4, 'Z'))
    mb.finish('se_bolts', bevel=0.02 * MM, seg=1, parent=anchor)
    # inside: glowing floor, a stepped wall
    mb = MB()
    mb.cyl((0, 0, 0.56 * MM), (R_IN + 0.02) * MM, 0.02 * MM, cav_mat, seg=64)
    out['floor'] = mb.finish('se_cavity_floor', parent=anchor, weighted=False)
    mb = MB()
    mb.ring(L.circle((R_IN + 0.01) * MM, 64), L.circle((R_IN - 0.22) * MM, 64), 0.57 * MM, 0.78 * MM, door_mat)
    mb.finish('se_cavity_step', bevel=0.03 * MM, seg=2, parent=anchor)
    mb = MB()
    mb.ring(L.circle((R_IN + 0.03) * MM, 64), L.circle((R_IN - 0.035) * MM, 64), 1.44 * MM, 1.49 * MM, amber_seam)
    out['seam'] = mb.finish('se_seam', parent=anchor, weighted=False)

    # door: thick disc on a hinge. Pivot on the -X side, axis along Y.
    HX, HZ = -2.62, 1.62
    pivot = L.empty('se_pivot', (HX * MM, 0, HZ * MM), parent=anchor)
    out['pivot'] = pivot

    def P(x, y, z):       # anchor mm -> pivot-local metres
        return ((x - HX) * MM, y * MM, (z - HZ) * MM)

    mb = MB()
    mb.cyl(P(0, 0, 1.25), (R_IN - 0.05) * MM, 0.5 * MM, door_mat, seg=64)             # the plug
    mb.cyl(P(0, 0, 1.53), 1.5 * MM, 0.08 * MM, lid_mat, seg=64)                        # raised boss
    mb.ring(L.circle(1.22 * MM, 48, P(0, 0, 0)[0], 0), L.circle(1.08 * MM, 48, P(0, 0, 0)[0], 0),
            P(0, 0, 1.57)[2], P(0, 0, 1.63)[2], door_mat)
    mb.box(P(-2.05, 0, 1.47), (1.2 * MM, 0.9 * MM, 0.16 * MM), lid_mat)                # hinge arm
    mb.cyl(P(HX, 0, HZ), 0.2 * MM, 1.1 * MM, door_mat, seg=20, axis='Y')               # knuckle
    for i in range(3):                                                                # locking bars under the door
        a = math.radians(60 + 120 * i)
        mb.box(P(1.2 * math.cos(a), 1.2 * math.sin(a), 0.96), (1.25 * MM, 0.26 * MM, 0.12 * MM), bolt_mat,
               rot=Matrix.Rotation(a, 4, 'Z'))
    mb.cyl(P(0, 0, 0.96), 0.5 * MM, 0.14 * MM, bolt_mat, seg=24)
    out['door'] = mb.finish('se_door', bevel=0.05 * MM, seg=2, parent=pivot)
    mb = MB()
    for i in range(6):
        a = math.radians(60 * i + 30)
        x, y = 1.36 * math.cos(a), 1.36 * math.sin(a)
        mb.cyl(P(x, y, 1.6), 0.1 * MM, 0.07 * MM, bolt_mat, seg=6)
    mb.finish('se_door_bolts', bevel=0.015 * MM, seg=1, parent=pivot)
    # fixed hinge knuckles on the lid
    mb = MB()
    for sy in (-1, 1):
        mb.cyl((HX * MM, sy * 0.86 * MM, HZ * MM), 0.2 * MM, 0.5 * MM, lid_mat, seg=20, axis='Y')
        mb.box((HX * MM, sy * 0.86 * MM, (HZ - 0.17) * MM), (0.4 * MM, 0.5 * MM, 0.3 * MM), lid_mat)
    mb.cyl((HX * MM, 0, HZ * MM), 0.07 * MM, 2.5 * MM, bolt_mat, seg=12, axis='Y')
    mb.finish('se_hinge', bevel=0.04 * MM, seg=2, parent=anchor)
    # the wheel: rim, three spokes, hub
    wheel = L.empty('se_wheel', P(0, 0, 1.57), parent=pivot)
    out['wheel'] = wheel
    mb = MB()
    rim = [(0.7 * MM * math.cos(2 * math.pi * i / 40), 0.7 * MM * math.sin(2 * math.pi * i / 40), 0.3 * MM) for i in range(40)]
    mb.tube(rim, 0.075 * MM, bolt_mat, seg=10, closed=True)
    for i in range(3):
        a = 2 * math.pi * i / 3
        mb.tube([(0, 0, 0.2 * MM), (0.7 * MM * math.cos(a), 0.7 * MM * math.sin(a), 0.3 * MM)], 0.055 * MM, bolt_mat, seg=8)
    mb.cyl((0, 0, 0.14 * MM), 0.2 * MM, 0.28 * MM, bolt_mat, seg=20)
    mb.cyl((0, 0, 0.3 * MM), 0.12 * MM, 0.08 * MM, door_mat, seg=6)
    mb.finish('se_wheel_mesh', bevel=0.02 * MM, seg=2, parent=wheel)
    return out


se = build_se(ph['se'])

DOOR_A, DOOR_B = F_SECRETS - 1, F_SECRETS + 24


def door_angle(f):
    return math.radians(112) * L.back_out(f, DOOR_A, DOOR_B, 0.9)


L.bake(se['pivot'], N, rot=lambda f: (0, -door_angle(f), 0))
L.bake(se['wheel'], N, rot=lambda f: (0, 0, math.radians(250) * smoother(f, F_SECRETS - 16, F_SECRETS + 2)))

# glow: the seam lights on "vault", the cavity floods on "secrets"
L.bake_prop(seam_em.inputs['Strength'], 'default_value', N,
            lambda f: 26 * smooth(f, F_VAULT - 1, F_VAULT + 5) * (0.85 + 0.15 * math.sin(f * 0.45)) * (1 - 0.7 * smooth(f, DOOR_A, DOOR_B)))


def open_amt(f):
    return smooth(f, DOOR_A + 1, DOOR_B - 4)


L.bake_prop(cav_gain, 'default_value', N, lambda f: 7 * open_amt(f) * (0.9 + 0.1 * math.sin(f * 0.3)))

# practical lights on the chip (children of the anchor, so they ride with the board)
halo = L.point_light('se_halo', (0, 0, 3.4 * MM), 0.0, L.AMBER, radius=1.2 * MM, parent=ph['se'], shadow=True)
core = L.point_light('se_core', (0, 0, 1.0 * MM), 0.0, L.AMBER, radius=0.9 * MM, parent=ph['se'], shadow=True)
L.bake_prop(halo.data, 'energy', N, lambda f: 0.0011 * smooth(f, F_VAULT - 1, F_VAULT + 6) * (1 + 14 * smooth(f, 236, 262)))
L.bake_prop(core.data, 'energy', N, lambda f: 0.0016 * open_amt(f) * (1 + 3 * smooth(f, 236, 262)))

# the shaft of light out of the open vault: a soft cone
shaft_mat, shaft_em, shaft_mix = L.emit('shaft', L.AMBER, 1.0, 0.0)
snt = shaft_mat.node_tree
tc = snt.nodes.new('ShaderNodeTexCoord')
sx = snt.nodes.new('ShaderNodeSeparateXYZ')
snt.links.new(tc.outputs['Object'], sx.inputs[0])
hfade = snt.nodes.new('ShaderNodeMapRange')
hfade.interpolation_type = 'SMOOTHERSTEP'
hfade.inputs['From Min'].default_value = 0.0
hfade.inputs['From Max'].default_value = 9.5 * MM
hfade.inputs['To Min'].default_value = 1.0
hfade.inputs['To Max'].default_value = 0.0
snt.links.new(sx.outputs['Z'], hfade.inputs['Value'])
lw = snt.nodes.new('ShaderNodeLayerWeight')
lw.inputs['Blend'].default_value = 0.55
inv = snt.nodes.new('ShaderNodeMath')
inv.operation = 'SUBTRACT'
inv.inputs[0].default_value = 1.0
snt.links.new(lw.outputs['Facing'], inv.inputs[1])
pw_ = snt.nodes.new('ShaderNodeMath')
pw_.operation = 'POWER'
pw_.inputs[1].default_value = 2.2
snt.links.new(inv.outputs[0], pw_.inputs[0])
m1 = snt.nodes.new('ShaderNodeMath')
m1.operation = 'MULTIPLY'
snt.links.new(pw_.outputs[0], m1.inputs[0])
snt.links.new(hfade.outputs['Result'], m1.inputs[1])
m2 = snt.nodes.new('ShaderNodeMath')
m2.operation = 'MULTIPLY'
m2.inputs[1].default_value = 0.0      # keyed
snt.links.new(m1.outputs[0], m2.inputs[0])
snt.links.new(m2.outputs[0], shaft_mix.inputs['Fac'])
shaft_em.inputs['Strength'].default_value = 5.0
mb = MB()
mb.cyl((0, 0, 5.5 * MM), 1.75 * MM, 10.0 * MM, shaft_mat, seg=48, r2=3.6 * MM)
for fc in [fc for fc in mb.bm.faces if len(fc.verts) > 4]:
    mb.bm.faces.remove(fc)
shaft = mb.finish('shaft', parent=ph['se'], weighted=False)
shaft.location = (0, 0, 0.6 * MM)
shaft.visible_shadow = False
L.bake_prop(m2.inputs[1], 'default_value', N,
            lambda f: 0.11 * open_amt(f) * (0.9 + 0.1 * math.sin(f * 0.37)) * (1 - 0.75 * smooth(f, 236, 262)))
L.bake_hide(shaft, N, lambda f: f >= DOOR_A)

# ------------------------------------------------------------------ studio
key = L.area_light('key', (-0.42, -0.24, 0.40), (0, 0, ROOT_Z + 0.03), 0.36, 20, color=L.hexlin('#FFDDB8'))
rim = L.area_light('rim', (0.32, 0.36, 0.2), (0, 0, ROOT_Z + 0.03), 0.16, 16, color=L.BLUE, size_y=0.4)
kick = L.area_light('kick', (0.45, -0.25, 0.06), (0, 0, ROOT_Z + 0.04), 0.2, 3.0, color=L.BLUE)


def dim(f):
    """Studio level: full, down to a low glow while we are inside the chip, most of the way back for the finale."""
    return 1 - 0.80 * smooth(f, F_VAULT - 2, F_VAULT + 14) + 0.42 * smooth(f, 236, 262)


L.bake_prop(key.data, 'energy', N, lambda f: 20 * dim(f))
L.bake_prop(rim.data, 'energy', N, lambda f: 16 * (0.35 + 0.65 * dim(f)))
L.bake_prop(kick.data, 'energy', N, lambda f: 3.0 * dim(f))
env = world.node_tree.nodes[world['env']]
L.bake_prop(env.inputs['Strength'], 'default_value', N, lambda f: 0.1 + 0.9 * dim(f))


# ------------------------------------------------------------------ camera
def expi(a, b, t):
    return a * (b / a) ** t


def phone_centre(f):
    return root_M(f) @ Vector((0, 0, -0.5 * (lift('back', min(f, F_VAULT)) + lift('display', f)) + 0.007))


def final_target(f):
    return root_M(f) @ Vector((0, 0.004, -0.040))


def cam_state(f):
    """Orbit parameters: target point, distance, elevation, azimuth (0 = camera on -Y, looking +Y)."""
    dive = smoother(f, F_VAULT - 3, F_CHIP - 8)
    back = smoother(f, 234, 264)
    look = smooth(f, F_INSIDE - 12, F_INSIDE + 16)            # tip over to look into the open chip
    up = smooth(f, F_NOT - 16, F_NOT + 4)                     # make room above the chip for the card
    tgt_chip = chip_world(f) + Vector((0, 0, 0.6 * MM * look + 4.6 * MM * up))
    tgt = L.vlerp(phone_centre(f), tgt_chip, dive)
    tgt = L.vlerp(tgt, final_target(f), back)
    d_macro = 0.043 - 0.004 * smooth(f, F_CHIP, F_INSIDE) + 0.019 * up
    dist = expi(0.555 - 0.03 * ramp(f, 0, F_VAULT), d_macro, dive)
    dist = expi(dist, 0.475 - 0.02 * ramp(f, 264, N), back)
    elev = lerp(27, 40, dive) + 14 * look - 9 * up - lerp(0, 12, back)
    azim = -4 + 5 * ramp(f, 0, F_VAULT) + lerp(0, 24, dive) + 10 * ramp(f, F_CHIP - 8, 234) + lerp(0, -30, back) + 3.5 * ramp(f, 264, N)
    return tgt, dist, math.radians(elev), math.radians(azim)


def cam_pos(f):
    tgt, d, el, az = cam_state(f)
    return tgt + d * Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))


def cam_fstop(f):
    dive = smoother(f, F_VAULT + 6, F_CHIP - 8)
    back = smoother(f, 234, 264)
    return expi(expi(4.0, 30.0, dive), 5.6, back)


cam = L.camera(scene, lens=60, fstop=4.0, clip=(0.004, 10))


# ------------------------------------------------------------------ the cards
CW, CH, CT, CR = 85.6 * MM, 53.98 * MM, 2.6 * MM, 3.4 * MM


def build_card(name, digits, body_mat, edge_mat, ink_mat, parent=None, thick=CT):
    """A payment card at real size: X along its length, Y up, face toward +Z. No brand, last four digits only."""
    rootc = L.empty(name, parent=parent)
    mb = MB()
    faces = mb.prism(L.rrect(CW, CH, CR, 10), -thick / 2, thick / 2, body_mat)
    ei = mb.mi(edge_mat)
    for fc in faces[2:]:
        fc.material_index = ei
    body = mb.finish(name + '_body', bevel=0.35 * MM, seg=3, parent=rootc)
    z = thick / 2 + 0.02 * MM
    L.text(name + '_digits', digits, 13.5 * MM, ink_mat, fontpath=FONT_DIGITS, extrude=0.12 * MM, parent=rootc,
           loc=(17.5 * MM, -9.0 * MM, z), spacing=1.12)
    mb = MB()
    for i in range(4):                                          # the hidden digits: four dots
        mb.cyl(((-31.5 + i * 8.2) * MM, -9.0 * MM, z + 0.05 * MM), 2.3 * MM, 0.14 * MM, ink_mat, seg=24)
    cx, cy = -26.5 * MM, 9.5 * MM                               # contact pad: outline and segments
    mb.ring(L.rrect(13 * MM, 10.4 * MM, 2 * MM, 6, cx, cy), L.rrect(12 * MM, 9.4 * MM, 1.5 * MM, 6, cx, cy), z - 0.02 * MM, z + 0.1 * MM, ink_mat)
    for dy in (-1.75, 1.75):
        mb.box((cx - 4.2 * MM, cy + dy * MM, z + 0.04 * MM), (4 * MM, 0.42 * MM, 0.12 * MM), ink_mat)
        mb.box((cx + 4.2 * MM, cy + dy * MM, z + 0.04 * MM), (4 * MM, 0.42 * MM, 0.12 * MM), ink_mat)
    mb.ring(L.rrect(4.6 * MM, 6.2 * MM, 1.2 * MM, 5, cx, cy), L.rrect(3.8 * MM, 5.4 * MM, 0.8 * MM, 5, cx, cy), z - 0.02 * MM, z + 0.1 * MM, ink_mat)
    for i in range(3):                                          # contactless arcs, top right
        r = (2.2 + i * 1.9) * MM
        pts = [(30.5 * MM + r * math.cos(math.radians(a)), 11.0 * MM + r * math.sin(math.radians(a)), z + 0.05 * MM) for a in range(-42, 43, 6)]
        mb.tube(pts, 0.36 * MM, ink_mat, seg=6)
    mb.finish(name + '_marks', parent=rootc, weighted=False)
    return rootc, body


# stand-in: thick glass, amber edge glow, digits engraved in light
glass = L.pbr('card_glass', (0.05, 0.028, 0.008, 1), rough=0.07, spec=1.0, coat=1.0, coat_rough=0.03, alpha=0.34)
glass.surface_render_method = 'BLENDED'
glass.use_transparency_overlap = False
gb = glass.node_tree.nodes['Principled BSDF']
lw = glass.node_tree.nodes.new('ShaderNodeLayerWeight')
lw.inputs['Blend'].default_value = 0.3
gm = glass.node_tree.nodes.new('ShaderNodeMath')
gm.operation = 'MULTIPLY'
gm.inputs[1].default_value = 1.1
glass.node_tree.links.new(lw.outputs['Facing'], gm.inputs[0])
gadd = glass.node_tree.nodes.new('ShaderNodeMath')
gadd.operation = 'ADD'
gadd.inputs[1].default_value = 0.035
glass.node_tree.links.new(gm.outputs[0], gadd.inputs[0])
gb.inputs['Emission Color'].default_value = L.AMBER
glass.node_tree.links.new(gadd.outputs[0], gb.inputs['Emission Strength'])
ga = glass.node_tree.nodes.new('ShaderNodeMath')        # edges-on the glass turns solid, face-on it is clear
ga.operation = 'ADD'
ga.inputs[1].default_value = 0.30
glass.node_tree.links.new(lw.outputs['Facing'], ga.inputs[0])
glass.node_tree.links.new(ga.outputs[0], gb.inputs['Alpha'])
edge_mat, edge_em, _ = L.emit('card_edge', L.AMBER, 9.0, blend=False)
ink_mat, ink_em, _ = L.emit('card_ink', L.hexlin('#FFD98A'), 7.0, blend=False)
card, card_body = build_card('standin', '8843', glass, edge_mat, ink_mat, parent=root)

# ghost of the real card: pale, see-through, flickering
ghost_body, gb_em, gb_mix = L.emit('ghost_body', L.hexlin('#BFD2FF'), 0.5, 0.0)
ghost_edge, ge_em, ge_mix = L.emit('ghost_edge', L.hexlin('#DCE6FF'), 2.5, 0.0)
ghost_ink, gi_em, gi_mix = L.emit('ghost_ink', L.hexlin('#F2F5FF'), 3.2, 0.0)
ghost, ghost_b = build_card('ghost', '4729', ghost_body, ghost_edge, ghost_ink, parent=root, thick=0.9 * MM)
strike_mat, strike_em, strike_mix = L.emit('strike', L.RED, 14.0, 1.0)
mb = MB()
mb.box((0, 0, 0), (1.0, 3.2 * MM, 1.2 * MM), strike_mat)
strike = mb.finish('strike', bevel=0.5 * MM, seg=3, parent=ghost)
strike.location = (-37 * MM, -9.0 * MM, 1.6 * MM)

G_IN, G_STRIKE, G_OUT, G_GONE = F_NOT - 1, F_CARD - 1, F_NUMBER + 5, F_NUMBER + 15


def ghost_alpha(f):
    if f < G_IN or f > G_GONE:
        return 0.0
    flick = 1.0
    k = f - G_IN
    if k < 6:
        flick = (0.25, 0.9, 0.35, 1.0, 0.6, 1.0)[k]
    flick *= 0.9 + 0.1 * math.sin(f * 1.7) * math.sin(f * 0.61)
    if f >= G_OUT:
        k = f - G_OUT
        flick *= (1.0, 0.45, 0.9, 0.3, 0.6, 0.2, 0.35, 0.1, 0.15, 0.05, 0.0)[min(k, 10)]
    return flick


L.bake_prop(gb_mix.inputs['Fac'], 'default_value', N, lambda f: 0.16 * ghost_alpha(f))
L.bake_prop(ge_mix.inputs['Fac'], 'default_value', N, lambda f: 0.9 * ghost_alpha(f))
L.bake_prop(gi_mix.inputs['Fac'], 'default_value', N, lambda f: 0.95 * ghost_alpha(f))
L.bake_prop(strike_mix.inputs['Fac'], 'default_value', N, lambda f: clamp(ghost_alpha(f) * 1.6) if f >= G_STRIKE else 0.0)
STRIKE_LEN = 74 * MM


def strike_scale(f):
    return (max(1e-4, STRIKE_LEN * L.ease_out(f, G_STRIKE, G_STRIKE + 6)), 1, 1)


def strike_loc(f):
    s = strike_scale(f)[0]
    return (-37 * MM + s / 2, -9.0 * MM, 1.6 * MM)


L.bake(strike, N, loc=strike_loc, scale=strike_scale)
for o in [ghost] + list(ghost.children_recursive):
    L.bake_hide(o, N, lambda f: G_IN <= f <= G_GONE)
for o in [card] + list(card.children_recursive):
    L.bake_hide(o, N, lambda f: f >= F_STANDIN - 2)

# Card poses are worked out in world space (facing the camera) and stored in the phone's space, so the finished
# card turns with the phone and the threads stay tied.
CARD_FINAL_LOCAL = Vector((0, 0.004, -0.080))      # above the middle of the open phone
MACRO_SCALE = 0.112                                # the card is 9.6 mm wide while it hovers over the chip
HOVER = Vector((0, 0, 11.5 * MM))                  # where it hovers, above the chip's footprint
FINAL_SCALE = 0.86


def face_camera(pos, f, tilt=0.0, spin=0.0):
    """World rotation for a card at `pos`: face toward the camera, long edge level, plus a spin about vertical."""
    z = (cam_pos(f) - pos).normalized()
    z = (z + Vector((0, 0, 0.16 + tilt))).normalized()
    x = Vector((0, 0, 1)).cross(z).normalized()
    y = z.cross(x)
    Rm = Matrix((x, y, z)).transposed()
    return Matrix.Rotation(spin, 3, 'Z') @ Rm


def away(f):
    """Unit horizontal direction from the camera past the chip."""
    d = chip_world(f) - cam_pos(f)
    d.z = 0
    return d.normalized()


def cam_axes(f):
    c = cam_pos(f)
    fw = (cam_state(f)[0] - c).normalized()
    r = fw.cross(Vector((0, 0, 1))).normalized()
    return c, r, r.cross(fw), fw


def to_cam(p, f):
    c, r, u, fw = cam_axes(f)
    d = Vector(p) - c
    return Vector((d.dot(r), d.dot(u), d.dot(fw)))


def from_cam(v, f):
    c, r, u, fw = cam_axes(f)
    return c + r * v.x + u * v.y + fw * v.z


PULL_A, PULL_B = 234, F_LOCK


def card_hover(f):
    rise = L.ease_out(f, F_STANDIN - 1, F_STANDIN + 20, 3)
    return (chip_world(f, up=0.0) + Vector((0, 0, 0.7 * MM)).lerp(HOVER + away(f) * 2.2 * MM, rise)
            + Vector((0, 0, 0.15 * MM * math.sin(f * 0.2))))


def card_world(f):
    back = smoother(f, PULL_A, PULL_B)
    if f <= PULL_A:
        pos = card_hover(f)
    else:
        # Through the pull-back the card keeps a steady place in the picture: its direction from the lens and its
        # distance are blended, so it neither dips toward the chip nor shoots out of frame.
        a, b = to_cam(card_hover(PULL_A), PULL_A), to_cam(root_M(PULL_B) @ CARD_FINAL_LOCAL, PULL_B)
        d = expi(a.z, b.z, back)
        sx, sy = lerp(a.x / a.z, b.x / b.z, back), lerp(a.y / a.z, b.y / b.z, back)
        pos = from_cam(Vector((sx * d, sy * d, d)), f)
    sc = expi(lerp(0.016, MACRO_SCALE, L.ease_out(f, F_STANDIN - 1, F_STANDIN + 16, 2.5)), FINAL_SCALE, back)
    spin = math.radians(-150) * (1 - L.ease_out(f, F_STANDIN - 1, F_STANDIN + 34, 2.6)) + math.radians(7) * math.sin(f * 0.07) * (1 - back)
    flat = 1 - smooth(f, F_STANDIN - 1, F_STANDIN + 12)        # it leaves the vault lying flat, then stands up
    R = face_camera(pos, f, tilt=1.6 * flat, spin=spin)
    return pos, R, sc


def card_local(f):
    g = min(f, F_LOCK)
    pos, R, sc = card_world(g)
    Mi = root_M(g).inverted()
    return Mi @ pos, (Mi.to_3x3() @ R).to_quaternion(), sc


L.bake(card, N, loc=lambda f: card_local(f)[0], rot=lambda f: card_local(f)[1], scale=lambda f: card_local(f)[2])


def ghost_world(f):
    pos = chip_world(f, up=0.0) + HOVER + away(f) * 2.2 * MM + Vector((0, 0, 0.12 * MM * math.sin(f * 0.25)))
    return pos, face_camera(pos, f, spin=math.radians(4) * math.sin(f * 0.11))


def ghost_scale(f):
    s = MACRO_SCALE * (0.94 + 0.06 * L.ease_out(f, G_IN, G_IN + 8))
    if f >= G_OUT:                                   # collapses to a line, like a tube switching off
        k = smooth(f, G_OUT + 2, G_GONE)
        return (s * (1 + 0.25 * k), s * (1 - 0.97 * k), s)
    return (s, s, s)


def ghost_local(f):
    pos, R = ghost_world(f)
    Mi = root_M(f).inverted()
    return Mi @ pos, (Mi.to_3x3() @ R).to_quaternion()


L.bake(ghost, N, loc=lambda f: ghost_local(f)[0], rot=lambda f: ghost_local(f)[1], scale=ghost_scale)

L.bake_camera(cam, N, cam_pos, lambda f: cam_state(f)[0],
              focus=lambda f: L.vlerp(cam_state(f)[0], card_world(min(f, F_LOCK))[0], 0.75 * smooth(f, F_STANDIN + 4, 250)),
              fstop=cam_fstop)

# card light: it is the lamp of the finale
card_lamp = L.point_light('card_lamp', (0, 0, 0), 0.0, L.AMBER, radius=0.02, parent=card, shadow=True)
card_lamp.location = (0, 0, -0.012)
card_lamp.data.transmission_factor = 0.0
L.bake_prop(card_lamp.data, 'energy', N, lambda f: 0.0009 * smooth(f, F_STANDIN, F_STANDIN + 10) + 1.1 * smoother(f, 236, 262))
L.bake_prop(edge_em.inputs['Strength'], 'default_value', N, lambda f: 9 * (0.9 + 0.1 * math.sin(f * 0.31)))

# ------------------------------------------------------------------ threads of light tying the card to the frame
th_mat, th_em, th_mix = L.emit('thread', L.AMBER, 16.0, 0.0)
tnt = th_mat.node_tree
uv = tnt.nodes.new('ShaderNodeUVMap')
sep = tnt.nodes.new('ShaderNodeSeparateXYZ')
tnt.links.new(uv.outputs['UV'], sep.inputs[0])
prog = tnt.nodes.new('ShaderNodeValue')          # keyed 0 -> 1.25: how far the threads have run
lt = tnt.nodes.new('ShaderNodeMath')
lt.operation = 'LESS_THAN'
tnt.links.new(sep.outputs['X'], lt.inputs[0])
tnt.links.new(prog.outputs[0], lt.inputs[1])
tnt.links.new(lt.outputs[0], th_mix.inputs['Fac'])
head = tnt.nodes.new('ShaderNodeMath')           # bright head at the running end, and a slow pulse after
head.operation = 'SUBTRACT'
tnt.links.new(prog.outputs[0], head.inputs[0])
tnt.links.new(sep.outputs['X'], head.inputs[1])
hm = tnt.nodes.new('ShaderNodeMapRange')
hm.inputs['From Min'].default_value = 0.0
hm.inputs['From Max'].default_value = 0.16
hm.inputs['To Min'].default_value = 70.0
hm.inputs['To Max'].default_value = 13.0
tnt.links.new(head.outputs[0], hm.inputs['Value'])
tnt.links.new(hm.outputs['Result'], th_em.inputs['Strength'])


def build_threads():
    Rf = card_local(F_LOCK)
    Mc = Matrix.Translation(Rf[0]) @ Rf[1].to_matrix().to_4x4() @ Matrix.Diagonal((Rf[2],) * 3).to_4x4()
    zr = -L.PD / 2 + 0.2 * MM                       # the frame's back rim, in the phone's space
    hw, hh = L.PW / 2 - 1.0 * MM, L.PH / 2 - 1.0 * MM
    rim_pts = [(-hw, hh * 0.9), (-hw, hh * 0.3), (-hw, -hh * 0.3), (-hw, -hh * 0.9), (hw, hh * 0.9), (hw, hh * 0.3),
               (hw, -hh * 0.3), (hw, -hh * 0.9), (-hw * 0.45, hh), (hw * 0.45, hh), (-hw * 0.45, -hh), (hw * 0.45, -hh)]
    cw, ch = CW / 2, CH / 2
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new('UVMap')
    knots = MB()
    for i, (rx, ry) in enumerate(rim_pts):
        b = Vector((rx, ry, zr))
        # nearest point of the card outline, in card space
        bl = Mc.inverted() @ b
        a_l = Vector((clamp(bl.x, -cw, cw), clamp(bl.y, -ch, ch), 0))
        ang = math.atan2(bl.y, bl.x)
        a_l = Vector((cw * clamp(1.45 * math.cos(ang), -1, 1), ch * clamp(1.45 * math.sin(ang), -1, 1), 0))
        a = Mc @ a_l
        mid = (a + b) / 2 + Vector((0, 0, 0.010)) + (b - Vector((0, 0, zr))).normalized() * 0.006
        seg, rad, m = 30, 0.2 * MM, 6
        rings = []
        for s in range(seg + 1):
            t = s / seg
            p = (1 - t) ** 2 * a + 2 * t * (1 - t) * mid + t * t * b
            d = (2 * (1 - t) * (mid - a) + 2 * t * (b - mid)).normalized()
            u = d.cross(Vector((0.3, 0.2, 1))).normalized()
            v = d.cross(u)
            rings.append([bm.verts.new(p + rad * (math.cos(2 * math.pi * k / m) * u + math.sin(2 * math.pi * k / m) * v)) for k in range(m)])
        delay = 0.2 * L.hash01(i, 9)
        for s in range(seg):
            for k in range(m):
                fc = bm.faces.new((rings[s][k], rings[s][(k + 1) % m], rings[s + 1][(k + 1) % m], rings[s + 1][k]))
                for lp, tt in zip(fc.loops, (s, s, s + 1, s + 1)):
                    lp[uvl].uv = (tt / seg + delay, 0.5)
        knots.cyl(b + Vector((0, 0, -0.05 * MM)), 0.62 * MM, 0.5 * MM, kn_mat, seg=16)
        knots.cyl(a, 0.9 * MM, 0.9 * MM, kn_mat, seg=12, rot=Rf[1].to_matrix().to_4x4())
    me = bpy.data.meshes.new('threads')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(th_mat)
    o = bpy.data.objects.new('threads', me)
    L.link(o, root)
    o.visible_shadow = False
    k = knots.finish('knots', parent=root, weighted=False)
    k.visible_shadow = False
    return o, k


kn_mat, kn_em, kn_mix = L.emit('knot', L.AMBER, 30.0, 0.0)
# Dithered, not blended: a blended surface writes no depth, so against the empty background the lens would focus
# 'through' the threads and smear them wide wherever nothing solid is behind them.
for m in (th_mat, kn_mat):
    m.surface_render_method = 'DITHERED'
threads, knots = build_threads()
L.bake_prop(prog.outputs[0], 'default_value', N, lambda f: 1.25 * L.ease_out(f, F_PHONE - 1, F_PHONE + 15, 2))
L.bake_prop(kn_mix.inputs['Fac'], 'default_value', N, lambda f: smooth(f, F_PHONE + 8, F_PHONE + 15))
for o in (threads, knots):
    L.bake_hide(o, N, lambda f: f >= F_PHONE - 1)

# ------------------------------------------------------------------ markers and render
from bpy_extras.object_utils import world_to_camera_view


def screen_extreme(points, top):
    """Of some world points, the one highest (or lowest) in the picture at the current frame; labels sit beyond it."""
    key = lambda p: world_to_camera_view(scene, scene.camera, p).y
    return max(points, key=key) if top else min(points, key=key)


def card_corners(f):
    M = card.matrix_world
    return [M @ Vector((sx * CW / 2, sy * CH / 2, 0)) for sx in (-1, 1) for sy in (-1, 1)]


def chip_corners(f):
    c, M = chip_world(f), root_M(f).to_3x3()
    return [c + M @ Vector((sx * 3.6 * MM, sy * 3.6 * MM, 0)) for sx in (-1, 1) for sy in (-1, 1)]


def phone_corners(f):
    M = root_M(f)
    return [M @ Vector((sx * L.PW / 2, sy * L.PH / 2, 0)) for sx in (-1, 1) for sy in (-1, 1)]


L.write_markers(scene, SHOT, N, {
    'chip': lambda f: chip_world(f),
    'card': (lambda f: card_world(min(f, F_LOCK))[0] if f <= F_LOCK else root_M(f) @ CARD_FINAL_LOCAL, lambda f: f >= F_STANDIN),
    'ghost': (lambda f: ghost_world(f)[0], lambda f: G_IN <= f <= G_GONE),
    'phone': lambda f: root_M(f) @ Vector((0, 0, 0)),
    # edges that labels hang from: only the y of these is meant to be used
    'chip_low': lambda f: screen_extreme(chip_corners(f), False),
    'card_top': (lambda f: screen_extreme(card_corners(f), True), lambda f: f >= F_STANDIN),
    'phone_low': lambda f: screen_extreme(phone_corners(f), False),
})
L.render(scene, args, N)
