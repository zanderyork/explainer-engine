"""Shot `two` (265 frames): lines 10-12 of the tap-to-pay reel.

L10 "Through that field, your phone sends two things."
L11 "The stand-in number, and a code that works exactly once."
L12 "Steal them both, and you've got nothing."

Run: blender -b -P two.py -- [--frames A B] [--scale 25|50|75|100] [--out DIR] [--still N ...]
Final: --scale 75 (16 samples), then scaled to 1080x1920 on encode (see fld_lib.py).
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fld_lib as L  # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
SHOT = 'two'
TOTAL = 265
MM = L.MM

# Shot-local frames of the spoken words (round(t*30) - round(33.40*30)); the voice is locked.
F_PHONE = 32      # "phone"     34.48 s
F_TWO = 52        # "two"       35.12 s
F_STANDIN = 85    # "stand-in"  36.24 s
F_CODE = 126      # "code"      37.60 s
F_EXACTLY = 150   # "exactly"   38.40 s
F_ONCE = 172      # "once."     39.12 s
F_STEAL = 196     # "Steal"     39.92 s
F_BOTH = 212      # "both,"     40.48 s
F_NOTHING = 241   # "nothing."  41.44 s

AZ = 33.0
HALF = 9.0
CARD_END = F_ONCE + 16
TILE_END = F_ONCE + 15

smooth, lerp = L.smooth, L.lerp
TOCAM, RIGHT = L.cam_basis(AZ)
UP = Vector((0, 0, 1))


def flip(f):
    s = math.sin(math.pi * (f + 272 - 66) / HALF + math.pi / 2)  # carries on from the `field` shot
    return abs(s), s


def field_phase(f):
    return sum(0.085 * flip(k)[1] for k in range(0, int(f) + 1))


def flash(f, at, decay=5.0):
    return math.exp(-(f - at) / decay) if f >= at else 0.0


def back_out(t, s=1.5):
    t = min(1.0, max(0.0, t)) - 1.0
    return t * t * ((s + 1) * t + s) + 1.0


# ---------------------------------------------------------------------------------------------
# materials of the two things
# ---------------------------------------------------------------------------------------------
def mat_card_glass():
    """Dark smoked glass, so the amber edge and the engraving carry the card."""
    return L.mat_smoked('two_card_glass', (0.20, 0.23, 0.30), 0.07, fres=1.0)


def mat_tile():
    """Amber glass that glows, and burns away as VAL['tile_burn'] runs 0 -> 1."""
    m, nt, out = L.new_mat('two_tile')
    tr0 = nt.nodes.new('ShaderNodeBsdfTransparent')
    tr0.inputs[0].default_value = (1.0, 0.42, 0.08, 1.0)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = L.hexlin('#F58A00')
    nt.links.new(L.value_n(nt, 'tile_glow', 1.0), em.inputs[1])
    body = nt.nodes.new('ShaderNodeMixShader')
    body.inputs[0].default_value = 0.62
    nt.links.new(tr0.outputs[0], body.inputs[1])
    nt.links.new(em.outputs[0], body.inputs[2])
    gl = nt.nodes.new('ShaderNodeBsdfAnisotropic')
    gl.inputs['Roughness'].default_value = 0.08
    fr = nt.nodes.new('ShaderNodeFresnel')
    fr.inputs['IOR'].default_value = 1.5
    p = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(fr.outputs[0], p.inputs[0])
    nt.links.new(body.outputs[0], p.inputs[1])
    nt.links.new(gl.outputs[0], p.inputs[2])
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 420.0
    nz.inputs['Detail'].default_value = 3.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    burn = L.value_n(nt, 'tile_burn', 0.0)
    thr = L.math_n(nt, 'MULTIPLY_ADD', burn, 0.75, 0.12)  # noise sits in about 0.2..0.8
    gone = L.math_n(nt, 'LESS_THAN', nz.outputs[0], thr)
    near = L.math_n(nt, 'LESS_THAN', nz.outputs[0], L.math_n(nt, 'ADD', thr, 0.07))
    edge = L.math_n(nt, 'MULTIPLY', L.math_n(nt, 'SUBTRACT', near, gone), L.math_n(nt, 'GREATER_THAN', burn, 0.001))
    hot = nt.nodes.new('ShaderNodeEmission')
    hot.inputs[0].default_value = (1.0, 0.62, 0.25, 1.0)
    hot.inputs[1].default_value = 45.0
    m1 = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(edge, m1.inputs[0])
    nt.links.new(p.outputs[0], m1.inputs[1])
    nt.links.new(hot.outputs[0], m1.inputs[2])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    m2 = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(L.math_n(nt, 'MULTIPLY', gone, L.math_n(nt, 'GREATER_THAN', burn, 0.001)), m2.inputs[0])
    nt.links.new(m1.outputs[0], m2.inputs[1])
    nt.links.new(tr.outputs[0], m2.inputs[2])
    nt.links.new(m2.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = 'NONE'
    return m


def mat_ghost(name, key):
    """The skimmed copy: a red see-through ghost while VAL[key] is 1, dull grey when it drops to 0."""
    m, nt, out = L.new_mat(name)
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.35
    alive = L.value_n(nt, key, 1.0)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = L.hexlin(L.RED)
    nt.links.new(L.math_n(nt, 'MULTIPLY_ADD', lw.outputs['Facing'], 7.0, 0.9), em.inputs[1])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs[0].default_value = (1.0, 0.42, 0.36, 1.0)
    a = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(L.math_n(nt, 'MULTIPLY_ADD', lw.outputs['Facing'], 0.7, 0.3, clamp=True), a.inputs[0])
    nt.links.new(tr.outputs[0], a.inputs[1])
    nt.links.new(em.outputs[0], a.inputs[2])
    dead = nt.nodes.new('ShaderNodeBsdfPrincipled')
    dead.inputs['Base Color'].default_value = (0.085, 0.085, 0.09, 1.0)
    dead.inputs['Roughness'].default_value = 0.85
    b = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(alive, b.inputs[0])
    nt.links.new(dead.outputs[0], b.inputs[1])
    nt.links.new(a.outputs[0], b.inputs[2])
    nt.links.new(b.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = 'NONE'
    return m


def mat_text(name, color, key, strength, dead=(0.2, 0.2, 0.21, 1.0)):
    """Glowing engraving. Strength follows VAL[key]; at 0 it is plain grey paint."""
    m, nt, out = L.new_mat(name)
    v = L.value_n(nt, key, 1.0)
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = dead
    p.inputs['Roughness'].default_value = 0.6
    p.inputs['Emission Color'].default_value = color
    nt.links.new(L.math_n(nt, 'MULTIPLY', v, strength), p.inputs['Emission Strength'])
    nt.links.new(p.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = 'NONE'
    return m


def mat_ash():
    m, nt, out = L.new_mat('two_ash')
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = (0.075, 0.075, 0.08, 1.0)
    p.inputs['Roughness'].default_value = 0.9
    p.inputs['Emission Color'].default_value = (1.0, 0.2, 0.08, 1.0)
    nt.links.new(L.value_n(nt, 'ash_hot', 0.0), p.inputs['Emission Strength'])
    L.add_bump(nt, p, 2500.0, 0.6)
    nt.links.new(p.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = 'NONE'
    return m


# ---------------------------------------------------------------------------------------------
# the two things, and their stolen copies
# ---------------------------------------------------------------------------------------------
CARD_W, CARD_H, CARD_T = 17.0, 10.7, 1.1
TILE_W, TILE_H, TILE_T = 10.6, 9.2, 1.6
DOTS = '\u2022\u2022\u2022\u2022 8843'


def build_card(name, body_mat, text_mat, rim_mat):
    root = L.empty(name)
    kids = [L.prism(name + 'Body', L.rrect(CARD_W, CARD_H, 1.4, 6), -CARD_T / 2, CARD_T / 2, body_mat, root, 0.2, 3)]
    if rim_mat:
        pts = [(x, y, 0.0) for x, y in L.rrect(CARD_W + 0.1, CARD_H + 0.1, 1.45, 8)]
        pts.append(pts[0])
        kids.append(L.tube(name + 'Rim', pts, 0.17, rim_mat, root, sides=6, cap=False))
    t = L.text_mesh(name + 'Text', DOTS, L.FONT_SANS, 3.0, text_mat, root, extrude=0.04, spacing=1.04)
    t.location = (0, -1.9 * MM, (CARD_T / 2 + 0.03) * MM)
    kids.append(t)
    # the chip outline that makes it read as a card
    pts = [(x, y, CARD_T / 2 + 0.05) for x, y in L.rrect(3.3, 2.5, 0.6, 5, -5.3, 2.2)]
    pts.append(pts[0])
    kids.append(L.tube(name + 'Chip', pts, 0.11, text_mat, root, sides=5, cap=False))
    for yy in (1.75, 2.65):
        kids.append(L.tube(name + f'ChipLine{yy}', [(-6.9, yy, CARD_T / 2 + 0.05), (-3.7, yy, CARD_T / 2 + 0.05)], 0.07, text_mat, root, sides=4))
    return root, kids


def build_tile(name, body_mat, text_mat):
    root = L.empty(name)
    kids = [L.prism(name + 'Body', L.rrect(TILE_W, TILE_H, 1.3, 6), -TILE_T / 2, TILE_T / 2, body_mat, root, 0.28, 3)]
    for line, yy in (('7F3A', 2.05), ('91C4', -2.05)):
        t = L.text_mesh(name + 'Text' + line, line, L.FONT_MONO, 3.35, text_mat, root, extrude=0.04, bold=0.05)
        t.location = (0, yy * MM, (TILE_T / 2 + 0.03) * MM)
        kids.append(t)
    return root, kids


def build_shards(root, mat, seed=4):
    rng = random.Random(seed)
    nx, ny = 5, 4
    cw, ch = TILE_W / nx, TILE_H / ny
    P = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            jx = 0 if i in (0, nx) else rng.uniform(-0.3, 0.3) * cw
            jy = 0 if j in (0, ny) else rng.uniform(-0.3, 0.3) * ch
            P[i, j] = (-TILE_W / 2 + i * cw + jx, -TILE_H / 2 + j * ch + jy)
    out = []
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]
            tris = [(a, b, c), (a, c, d)] if rng.random() < 0.5 else [(a, b, d), (b, c, d)]
            for tri in tris:
                cx = sum(p[0] for p in tri) / 3
                cy = sum(p[1] for p in tri) / 3
                loc = [((p[0] - cx) * 0.96, (p[1] - cy) * 0.96) for p in tri]
                o = L.prism(f'Shard{len(out)}', loc, -TILE_T / 2, TILE_T / 2, mat, root, 0.12, 2)
                o.location = (cx * MM, cy * MM, 0)
                out.append((o, cx, cy))
    return out


def main():
    args = L.parse_args(TOTAL)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = L.setup_render(args, TOTAL)
    M = L.build_materials()
    reader = L.build_reader(M)
    phone = L.build_phone(M)
    L.build_field(M, reader, L.field_spec(AZ))
    cam, tgt, foc = L.build_studio(M, AZ)

    # ---- camera: a little closer on the gap, easing in, leaning right when the copies are snatched
    def cam_state(f):
        u = smooth(f, -20, TOTAL + 20)
        steal = smooth(f, F_STEAL - 4, F_STEAL + 22)
        az = lerp(AZ + 3.5, AZ - 3.5, u)
        tocam, right = L.cam_basis(az)
        pos = tocam * lerp(77, 71, u) + Vector((0, 0, lerp(9.8, 9.2, u)))
        aim = Vector((0, 0, 10.2)) + right * (1.0 + 3.0 * steal)
        return pos, aim

    def focus(f):
        a = smooth(f, F_TWO, F_TWO + 30) * (1 - smooth(f, F_EXACTLY, F_ONCE))
        b = smooth(f, F_STEAL, F_STEAL + 10)
        p = Vector((0, 0, 9.0)) + TOCAM * 12.0 * a
        return p.lerp(TOCAM * 15 + RIGHT * 10 + Vector((0, 0, 10)), b)

    L.bake_xform(cam, lambda f: {'loc': cam_state(f)[0]}, TOTAL)
    L.bake_xform(tgt, lambda f: {'loc': cam_state(f)[1]}, TOTAL)
    L.bake_xform(foc, lambda f: {'loc': focus(f)}, TOTAL)
    cam.data.lens = 27.0
    cam.data.dof.aperture_fstop = 13.0

    # ---- energy: the field is faint now; both coils stay lit; the reader flashes on "once"
    send = lambda f: flash(f, F_TWO, 9.0)
    r_heat = lambda f: 0.30 + 0.10 * flip(f)[0] + 1.6 * flash(f, F_ONCE, 6.0)
    p_heat = lambda f: 0.30 + 0.10 * flip(f)[0] + 0.4 * smooth(f, F_PHONE, F_TWO) * (1 - smooth(f, F_TWO, F_TWO + 30)) + 0.9 * send(f)
    L.bake_val('reader_heat', r_heat, TOTAL)
    L.bake_val('reader_phase', lambda f: 3.2 * field_phase(f), TOTAL)
    L.bake_val('phone_heat', p_heat, TOTAL)
    L.bake_val('phone_phase', lambda f: -2.6 * field_phase(f), TOTAL)
    L.bake_val('field_grow', lambda f: 1.1, TOTAL)
    L.bake_val('field_gain', lambda f: (0.16 + 0.16 * flip(f)[0]) * (1 + 1.5 * flash(f, F_ONCE, 6.0)), TOTAL)
    L.bake_val('field_vis', lambda f: 0.5, TOTAL)
    L.bake_val('field_amp', lambda f: 1.0, TOTAL)
    L.bake_val('field_phase', field_phase, TOTAL)
    L.bake_prop(bpy.data.lights['ReaderGlow'], 'energy', lambda f: 0.05 * r_heat(f), TOTAL)
    L.bake_prop(bpy.data.lights['PhoneGlow'], 'energy', lambda f: 0.04 * p_heat(f), TOTAL)

    # ---- the card and the code tile
    m_rim = L.mat_emit('two_rim', L.hexlin(L.AMBER), 16.0, 'card_rim')
    m_rim.cycles.emission_sampling = 'NONE'
    m_card_text = mat_text('two_card_text', L.hexlin('#FFD9A0'), 'card_text', 11.0)
    m_tile_text = mat_text('two_tile_text', L.hexlin('#FFF1D6'), 'tile_text', 16.0)
    card, card_kids = build_card('Card', mat_card_glass(), m_card_text, m_rim)
    tile, tile_kids = build_tile('Tile', mat_tile(), m_tile_text)

    born = Vector((0, 0, L.GAP + 0.6))
    hover = {-1: TOCAM * 13.0 + RIGHT * -6.3 + Vector((0, 0, 12.6)), 1: TOCAM * 13.0 + RIGHT * 9.6 + Vector((0, 0, 12.6))}
    land = {-1: RIGHT * -3.2 + TOCAM * 1.0 + Vector((0, 0, 1.0)), 1: RIGHT * 3.4 + TOCAM * 1.0 + Vector((0, 0, 1.2))}

    def thing_pose(side, f):
        a = smooth(f, F_TWO, F_TWO + 30)
        drift = smooth(f, F_TWO + 20, F_EXACTLY + 6)
        c = min(1.0, max(0.0, (f - F_EXACTLY) / (F_ONCE - F_EXACTLY))) ** 2.2
        h = hover[side] + Vector((0, 0, -3.4 * drift + 0.45 * math.sin(f * 0.085 + side)))
        h += RIGHT * 0.35 * math.sin(f * 0.06 + 2 * side)
        p = born.lerp(h, a).lerp(land[side], c)
        theta = math.radians(80) * smooth(f, F_TWO + 3, F_TWO + 26) * (1 - smooth(f, F_EXACTLY + 4, F_ONCE))
        yaw = (0.10 * math.sin(f * 0.05 + side) - 0.05 * side) * (1 - c)
        roll = 0.035 * math.sin(f * 0.07 + 1.3 * side) * (1 - c)
        s = lerp(0.1, 1.0, back_out((f - F_TWO) / 22.0, 1.2)) * lerp(1.0, 0.5, c)
        if f > F_ONCE and side == -1:  # the card sinks into the reader
            k = smooth(f, F_ONCE, CARD_END)
            p = p + Vector((0, 0, -4.2 * k))
            s *= 1 - 0.45 * k
        return p, L.orient(RIGHT, TOCAM, theta, yaw, roll), s

    L.bake_pose(card, lambda f: thing_pose(-1, f), F_TWO - 1, CARD_END + 1)
    L.bake_pose(tile, lambda f: thing_pose(1, f), F_TWO - 1, TILE_END + 1)
    for o in card_kids:
        L.key_hidden(o, [(F_TWO, CARD_END)], TOTAL)
    for o in tile_kids:
        L.key_hidden(o, [(F_TWO, TILE_END)], TOTAL)
    born_glow = lambda f: 1.0 + 2.5 * flash(f, F_TWO, 7.0)
    L.bake_val('card_rim', lambda f: 16.0 * born_glow(f) * (1 - smooth(f, F_ONCE, CARD_END - 2)), TOTAL)
    L.bake_val('card_text', lambda f: born_glow(f) * (1 - smooth(f, F_ONCE, CARD_END - 2)), TOTAL)
    L.bake_val('tile_glow', lambda f: 0.8 * born_glow(f) + 4.0 * flash(f, F_ONCE, 4.0), TOTAL)
    L.bake_val('tile_text', lambda f: born_glow(f) * (1 - smooth(f, F_ONCE, F_ONCE + 6)), TOTAL)
    L.bake_val('tile_burn', lambda f: smooth(f, F_ONCE, TILE_END) ** 0.8, TOTAL)

    # ---- embers of the spent code
    m_ember = L.mat_emit('two_ember', (1.0, 0.45, 0.08, 1.0), 38.0)
    m_ember.cycles.emission_sampling = 'NONE'
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=MM)
    eme = bpy.data.meshes.new('Ember')
    bm.to_mesh(eme)
    bm.free()
    eme.materials.append(m_ember)
    rng = random.Random(11)
    for i in range(120):
        o = bpy.data.objects.new(f'Ember{i}', eme)
        sc.collection.objects.link(o)
        t0 = F_ONCE + rng.uniform(1, 12)
        life = rng.uniform(16, 36)
        start = land[1] + RIGHT * rng.uniform(-2.6, 2.6) - TOCAM * rng.uniform(-2.2, 2.2) + Vector((0, 0, rng.uniform(0, 0.8)))
        vel = RIGHT * rng.uniform(-0.22, 0.26) + TOCAM * rng.uniform(-0.05, 0.3) + UP * rng.uniform(0.25, 0.7)
        r = rng.uniform(0.16, 0.42)
        ph = rng.uniform(0, 6.28)

        def em_state(f, t0=t0, life=life, start=start, vel=vel, r=r, ph=ph):
            t = f - t0
            if t < 0 or t > life:
                return {'loc': start, 'scale': 0.0}
            wob = RIGHT * 0.5 * math.sin(t * 0.3 + ph) + TOCAM * 0.3 * math.cos(t * 0.23 + ph)
            p = start + vel * t * (1 - 0.012 * t) + wob * min(1.0, t / 10)
            return {'loc': p, 'scale': r * min(1.0, t / 2.0) * (1 - t / life) ** 0.8}

        L.bake_xform(o, em_state, TOTAL, int(t0) - 1, int(t0 + life) + 2)

    # ---- the skimmed copies
    m_ghost_card = mat_ghost('two_ghost_card', 'copy_card_alive')
    m_ghost_tile = mat_ghost('two_ghost_tile', 'copy_tile_alive')
    m_copy_text = mat_text('two_copy_text', L.hexlin('#FF8A7A'), 'copy_text', 12.0)
    ccard, ccard_kids = build_card('CopyCard', m_ghost_card, m_copy_text, None)
    ctile, ctile_kids = build_tile('CopyTile', m_ghost_tile, m_copy_text)
    shards = build_shards(ctile, mat_ash())
    src = {-1: TOCAM * 13.0 + RIGHT * -3.0 + Vector((0, 0, 9.5)), 1: TOCAM * 13.0 + RIGHT * 4.0 + Vector((0, 0, 9.5))}
    hang = {-1: TOCAM * 15.0 + RIGHT * 11.2 + Vector((0, 0, 15.3)), 1: TOCAM * 15.0 + RIGHT * 11.6 + Vector((0, 0, 5.7))}
    CS = 0.78

    def copy_pose(side, f):
        k = back_out((f - F_STEAL - 1) / 10.0, 1.7)
        p = src[side].lerp(hang[side], k)
        p = p + Vector((0, 0, 0.3 * math.sin(f * 0.11 + side))) + RIGHT * 0.25 * math.sin(f * 0.07 + 2 * side)
        dead = smooth(f, F_NOTHING, F_NOTHING + 14)
        roll = (0.06 if side == -1 else -0.09) * smooth(f, F_STEAL + 4, F_STEAL + 14)
        if side == -1:
            p = p + Vector((0, 0, -1.3 * dead))
            roll += 0.10 * dead
        s = CS * smooth(f, F_STEAL - 1, F_STEAL + 3)
        return p, L.orient(RIGHT, TOCAM, math.radians(82), -0.12, roll), s

    L.bake_pose(ccard, lambda f: copy_pose(-1, f), F_STEAL - 2, TOTAL)
    L.bake_pose(ctile, lambda f: copy_pose(1, f), F_STEAL - 2, TOTAL)
    for o in ccard_kids:
        L.key_hidden(o, [(F_STEAL, TOTAL)], TOTAL)
    for o in ctile_kids:
        L.key_hidden(o, [(F_STEAL, F_NOTHING - 1)], TOTAL)
    L.bake_val('copy_card_alive', lambda f: 1 - smooth(f, F_NOTHING, F_NOTHING + 9), TOTAL)
    L.bake_val('copy_tile_alive', lambda f: 1.0, TOTAL)
    L.bake_val('copy_text', lambda f: (1 + 1.2 * flash(f, F_STEAL, 5)) * (1 - smooth(f, F_NOTHING, F_NOTHING + 7)), TOTAL)
    L.bake_val('ash_hot', lambda f: 2.0 * flash(f, F_NOTHING, 2.5), TOTAL)
    rng = random.Random(5)
    for o, cx, cy in shards:
        L.key_hidden(o, [(F_NOTHING, TOTAL)], TOTAL)
        d = Vector((cx + 1.0, cy - 0.6, 0))
        delay = d.length * 0.45
        d = d.normalized() if d.length > 0.01 else Vector((1, 0, 0))
        axis = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
        w = rng.uniform(0.05, 0.2)
        g = rng.uniform(0.05, 0.085)
        zk = rng.uniform(-0.12, 0.2)

        def sh_state(f, cx=cx, cy=cy, d=d, delay=delay, axis=axis, w=w, g=g, zk=zk):
            t = max(0.0, f - F_NOTHING - delay)
            p = Vector((cx, cy, 0)) + d * (0.2 * t + 0.3 * min(t, 2.0)) + Vector((0, -0.5 * g * t * t, zk * t))
            return p, Quaternion(axis, w * t), 1.0 - 0.8 * smooth(t, 5, 24)

        L.bake_pose(o, sh_state, F_NOTHING - 1, TOTAL)
    # red light on the stolen pair
    Lr = bpy.data.lights.new('CopyGlow', 'POINT')
    Lr.color = L.hexlin(L.RED)[:3]
    Lr.shadow_soft_size = 6 * MM
    lo = bpy.data.objects.new('CopyGlow', Lr)
    sc.collection.objects.link(lo)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.location = (hang[-1].lerp(hang[1], 0.5) + TOCAM * 9.0) * MM
    L.bake_prop(Lr, 'energy', lambda f: 0.012 * smooth(f, F_STEAL, F_STEAL + 8) * (1 - smooth(f, F_NOTHING, F_NOTHING + 8)), TOTAL)

    # ---- markers
    pts = {
        'card': lambda f: (card.matrix_world.translation.copy(), F_TWO <= f <= CARD_END),
        'code': lambda f: (tile.matrix_world.translation.copy(), F_TWO <= f <= TILE_END),
        'copy': lambda f: ((ccard.matrix_world.translation + ctile.matrix_world.translation) / 2, f >= F_STEAL),
        'copy_card': lambda f: (ccard.matrix_world.translation.copy(), f >= F_STEAL),
        'copy_code': lambda f: (ctile.matrix_world.translation.copy(), f >= F_STEAL),
        'reader_coil': lambda f: (Vector((0, 0, 0)), True),
        'phone_coil': lambda f: (Vector((0, 0, L.GAP * MM)), True),
    }
    if args.still is None and not args.no_markers:
        L.write_markers(os.path.join(REPO, 'studio', 'src', 'reels', 'tap-to-pay', 'shots', f'{SHOT}.markers.json'), TOTAL, pts)
    L.render(args, SHOT, TOTAL, REPO)


main()
