"""Shared set for the `field` and `two` shots of the tap-to-pay reel.

An extreme-macro cutaway of the gap between a payment reader (below) and a phone (above, back
facing down). Everything is procedural. Lengths are written in millimetres and converted with MM.

World frame: the origin is the point on the reader's top surface above the centre of its antenna
coil. +Z is up. The customer stands at +Y, so the reader's face (a wedge) and the phone's back both
lean a little toward +Y. The camera sits low on the -X/+Y side and looks into the gap.

Engine: Cycles on the GPU, 16 samples + OpenImageDenoise, bloom in the compositor. The final clips were rendered
with `--scale 75` (810x1440) and scaled to 1080x1920 with lanczos when encoding, to stay inside the render budget:
  ffmpeg -framerate 30 -i <shot>_%04d.png -vf scale=1080:1920:flags=lanczos -c:v libx264 -crf 15 -pix_fmt yuv420p \
         -g 15 -movflags +faststart -an <shot>.mp4
Debug switches (environment): FLD_NODOF, FLD_NOFIELD, FLD_EXPOSURE=<stops>, FLD_TOP=top|bottom|side (orthographic
check views), FLD_NORENDER (build and write markers only), FLD_DEBUG (print where things land on screen).
"""
import argparse
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

MM = 0.001
AMBER = '#F5B437'
BLUE = '#4C8DFF'
RED = '#FF5A4F'
FONT_SANS = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
FONT_MONO = '/System/Library/Fonts/SFNSMono.ttf'

WEDGE = math.radians(11.0)  # slope of the reader's face, higher at the far end
PHONE_TILT = math.radians(7.0)  # the phone's top end dips toward the reader
GAP = 20.0  # mm between the reader's face and the phone's back at the coil centre
COIL_Z = -2.65  # reader coil plane, in the reader-top frame
FLOOR_Z = -58.0

VAL = {}  # name -> animatable shader value socket


# --------------------------------------------------------------------------------------------
# arguments
# --------------------------------------------------------------------------------------------
def parse_args(total):
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument('--frames', nargs=2, type=int, default=[0, total - 1])
    p.add_argument('--scale', type=int, default=100)
    p.add_argument('--out', default=None)
    p.add_argument('--still', type=int, nargs='+', default=None)
    p.add_argument('--samples', type=int, default=None)
    p.add_argument('--no-markers', action='store_true')
    return p.parse_args(argv)


# --------------------------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------------------------
def hexlin(h, a=1.0):
    h = h.lstrip('#')
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (a,)


def smooth(x, a=0.0, b=1.0):
    """Smoothstep of x between a and b."""
    if a == b:
        return 0.0 if x < a else 1.0
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    o.parent = parent
    return o


def mesh_obj(name, verts, faces, mat=None, parent=None, shade_smooth=True, scale=MM):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x * scale, y * scale, z * scale) for x, y, z in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    if shade_smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    if mat:
        me.materials.append(mat)
    return o


def bevel(o, width, segments=3, angle=35):
    m = o.modifiers.new('bevel', 'BEVEL')
    m.width = width * MM
    m.segments = segments
    m.limit_method = 'ANGLE'
    m.angle_limit = math.radians(angle)
    m.harden_normals = False
    w = o.modifiers.new('wn', 'WEIGHTED_NORMAL')
    w.keep_sharp = False
    return o


def rrect(w, h, r, seg=8, cx=0.0, cy=0.0):
    """Rounded rectangle outline, counter-clockwise."""
    r = max(0.001, min(r, w / 2 - 1e-4, h / 2 - 1e-4))
    pts = []
    for ox, oy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + ox + r * math.cos(a), cy + oy + r * math.sin(a)))
    return pts


def circle(r, seg=48, cx=0.0, cy=0.0):
    return [(cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]


def prism(name, outline, z0, z1, mat=None, parent=None, bev=0.0, seg=3):
    n = len(outline)
    verts = [(x, y, z0) for x, y in outline] + [(x, y, z1) for x, y in outline]
    faces = [list(range(n))[::-1], list(range(n, 2 * n))]
    faces += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    o = mesh_obj(name, verts, faces, mat, parent)
    if bev > 0:
        bevel(o, bev, seg)
    return o


def sheet(name, outline, z, mat=None, parent=None):
    """A single-sided pane (one surface is far cheaper to trace than a slab). Casts no shadow."""
    o = mesh_obj(name, [(x, y, z) for x, y in outline], [list(range(len(outline)))], mat, parent)
    o.visible_shadow = False
    return o


def ring_prism(name, outer, inner, z0, z1, mat=None, parent=None, bev=0.0, seg=3):
    n = len(outer)
    assert len(inner) == n
    verts = ([(x, y, z0) for x, y in outer] + [(x, y, z1) for x, y in outer] +
             [(x, y, z1) for x, y in inner] + [(x, y, z0) for x, y in inner])
    faces = []
    for i in range(n):
        j = (i + 1) % n
        for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
            faces.append([a * n + i, a * n + j, b * n + j, b * n + i])
    o = mesh_obj(name, verts, faces, mat, parent)
    if bev > 0:
        bevel(o, bev, seg)
    return o


def box(name, cx, cy, w, h, z0, z1, mat=None, parent=None, r=0.4, bev=0.15, seg=2):
    return prism(name, rrect(w, h, r, 4, cx, cy), z0, z1, mat, parent, bev, seg)


def tube(name, pts, radius, mat=None, parent=None, sides=8, uv_u=None, uv_v=None, rnd=None, cap=True):
    """Tube mesh along a polyline (mm). UV = (uv_u, uv_v) per ring; `rnd` is a per-tube float attribute."""
    P = np.asarray(pts, dtype=float)
    n = len(P)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    # parallel transport frame
    N = np.zeros_like(P)
    a = np.array([0.0, 0.0, 1.0])
    if abs(T[0] @ a) > 0.9:
        a = np.array([1.0, 0.0, 0.0])
    N[0] = np.cross(T[0], a)
    N[0] /= np.linalg.norm(N[0])
    for i in range(1, n):
        v = N[i - 1] - T[i] * (N[i - 1] @ T[i])
        N[i] = v / (np.linalg.norm(v) + 1e-12)
    B = np.cross(T, N)
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rad = np.broadcast_to(np.asarray(radius, dtype=float), (n,))
    ring = (N[:, None, :] * np.cos(ang)[None, :, None] + B[:, None, :] * np.sin(ang)[None, :, None]) * rad[:, None, None]
    V = (P[:, None, :] + ring).reshape(-1, 3)
    faces = []
    for i in range(n - 1):
        for s in range(sides):
            t = (s + 1) % sides
            faces.append([i * sides + s, i * sides + t, (i + 1) * sides + t, (i + 1) * sides + s])
    if cap:
        faces.append(list(range(sides))[::-1])
        faces.append(list(range((n - 1) * sides, n * sides)))
    o = mesh_obj(name, V.tolist(), faces, mat, parent)
    me = o.data
    if uv_u is None:
        seglen = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        uv_u = seglen / seglen[-1]
    if uv_v is None:
        uv_v = np.zeros(n)
    uvv = np.stack([np.repeat(np.asarray(uv_u, float), sides), np.repeat(np.asarray(uv_v, float), sides)], axis=1)
    li = np.empty(len(me.loops), dtype=np.int64)
    me.loops.foreach_get('vertex_index', li)
    uvl = me.uv_layers.new(name='UVMap')
    uvl.data.foreach_set('uv', uvv[li].ravel())
    if rnd is not None:
        at = me.attributes.new('rnd', 'FLOAT', 'POINT')
        at.data.foreach_set('value', np.full(len(me.vertices), float(rnd)))
    return o


_fonts = {}


def text_mesh(name, body, font, size, mat=None, parent=None, extrude=0.0, align=('CENTER', 'CENTER'), spacing=1.0, bold=0.0):
    """Text converted to a mesh. `size` and `extrude` in mm. Lies in the local XY plane, reading along +X."""
    cu = bpy.data.curves.new(name + '_cu', 'FONT')
    cu.body = body
    cu.size = size * MM
    cu.extrude = extrude * MM
    cu.offset = bold * MM
    if font not in _fonts:
        _fonts[font] = bpy.data.fonts.load(font)
    cu.font = _fonts[font]
    cu.align_x, cu.align_y = align
    cu.space_character = spacing
    cu.resolution_u = 6
    tmp = bpy.data.objects.new(name + '_tmp', cu)
    bpy.context.scene.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    if mat:
        me.materials.append(mat)
    return o


# --------------------------------------------------------------------------------------------
# materials
# --------------------------------------------------------------------------------------------
def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    return m, nt, out


def P(name, base, metallic=0.0, rough=0.5, **extra):
    """Plain principled material."""
    m, nt, out = new_mat(name)
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = base if len(base) == 4 else tuple(base) + (1.0,)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = rough
    for k, v in extra.items():
        p.inputs[k.replace('_', ' ')].default_value = v
    nt.links.new(p.outputs[0], out.inputs[0])
    return m


def math_n(nt, op, a, b=None, c=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def value_n(nt, key, v):
    n = nt.nodes.new('ShaderNodeValue')
    n.name = n.label = key
    n.outputs[0].default_value = v
    VAL[key] = n.outputs[0]
    return n.outputs[0]


def mix_color(nt, fac, a, b):
    n = nt.nodes.new('ShaderNodeMix')
    n.data_type = 'RGBA'
    n.clamp_factor = True
    for sock, v in ((n.inputs[0], fac), (n.inputs[6], a), (n.inputs[7], b)):
        if isinstance(v, (int, float, tuple)):
            sock.default_value = v
        else:
            nt.links.new(v, sock)
    return n.outputs[2]


def uv_xy(nt):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['UV'], sep.inputs[0])
    return sep.outputs[0], sep.outputs[1]


def add_bump(nt, p, scale=600.0, strength=0.08, detail=3.0):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = scale
    noise.inputs['Detail'].default_value = detail
    nt.links.new(tc.outputs['Object'], noise.inputs['Vector'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = strength
    bump.inputs['Distance'].default_value = 0.0002
    nt.links.new(noise.outputs[0], bump.inputs['Height'])
    nt.links.new(bump.outputs[0], p.inputs['Normal'])
    return noise.outputs[0]


def mat_plastic(name, base=(0.022, 0.022, 0.026), rough=0.62):
    m, nt, out = new_mat(name)
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = tuple(base) + (1.0,)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Sheen Weight'].default_value = 0.25
    p.inputs['Sheen Roughness'].default_value = 0.4
    add_bump(nt, p, 900.0, 0.12)
    nt.links.new(p.outputs[0], out.inputs[0])
    return m


def mat_metal(name, base, rough=0.35, aniso=0.0, bump=0.04):
    m, nt, out = new_mat(name)
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = tuple(base[:3]) + (1.0,)
    p.inputs['Metallic'].default_value = 1.0
    p.inputs['Roughness'].default_value = rough
    p.inputs['Anisotropic'].default_value = aniso
    noise = add_bump(nt, p, 1400.0, bump)
    # micro roughness variation
    r = math_n(nt, 'MULTIPLY_ADD', noise, 0.12, rough - 0.06)
    nt.links.new(r, p.inputs['Roughness'])
    nt.links.new(p.outputs[0], out.inputs[0])
    return m


def mat_smoked(name, tint=(0.34, 0.36, 0.40), rough=0.05, ior=1.5, refl=1.0, fres=1.0):
    """Smoked see-through glass: tinted transparency plus fresnel reflections. Cheap and noise free."""
    m, nt, out = new_mat(name)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs[0].default_value = tuple(tint) + (1.0,)
    gl = nt.nodes.new('ShaderNodeBsdfAnisotropic')
    gl.inputs['Roughness'].default_value = rough
    gl.inputs['Color'].default_value = (refl, refl, refl, 1.0)
    fr = nt.nodes.new('ShaderNodeFresnel')
    fr.inputs['IOR'].default_value = ior
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(math_n(nt, 'MULTIPLY', fr.outputs[0], fres), mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m


def mat_copper(name, key, pulses=6.0, gain=7.0):
    """Copper wire that heats to amber. VAL[key+'_heat'] 0..1+, VAL[key+'_phase'] moves the pulses along the wire."""
    m, nt, out = new_mat(name)
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = (0.72, 0.30, 0.13, 1.0)
    p.inputs['Metallic'].default_value = 1.0
    p.inputs['Roughness'].default_value = 0.3
    u, _ = uv_xy(nt)
    heat = value_n(nt, key + '_heat', 0.0)
    phase = value_n(nt, key + '_phase', 0.0)
    x = math_n(nt, 'SUBTRACT', math_n(nt, 'MULTIPLY', u, pulses), phase)
    s = math_n(nt, 'SINE', math_n(nt, 'MULTIPLY', x, 2 * math.pi))
    pulse = math_n(nt, 'POWER', math_n(nt, 'MULTIPLY_ADD', s, 0.5, 0.5), 6.0)
    strength = math_n(nt, 'MULTIPLY', heat, math_n(nt, 'MULTIPLY_ADD', pulse, gain, gain * 0.09))
    col = mix_color(nt, math_n(nt, 'MULTIPLY_ADD', pulse, 0.75, math_n(nt, 'MULTIPLY', heat, 0.25), clamp=True),
                    (1.0, 0.16, 0.012, 1.0), hexlin('#FFB23C'))
    nt.links.new(col, p.inputs['Emission Color'])
    nt.links.new(strength, p.inputs['Emission Strength'])
    nt.links.new(p.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = 'NONE'
    return m


def mat_field(name, key='field', wave=0.9):
    """Field line: emissive where grown, clear elsewhere. UV.x = fraction along the line, UV.y = arc length in cm.
    VAL: field_grow (-0.1..1.1), field_gain, field_vis (0..1), field_phase (pulses move with it)."""
    m, nt, out = new_mat(name)
    u, v = uv_xy(nt)
    grow = value_n(nt, key + '_grow', 1.1)
    gain = value_n(nt, key + '_gain', 1.0)
    vis = value_n(nt, key + '_vis', 1.0)
    phase = value_n(nt, key + '_phase', 0.0)
    amp = value_n(nt, key + '_amp', 1.0)
    d = math_n(nt, 'SUBTRACT', grow, u)
    mask = math_n(nt, 'DIVIDE', d, 0.03, clamp=True)
    tip = math_n(nt, 'SUBTRACT', 1.0, math_n(nt, 'DIVIDE', d, 0.08, clamp=True))  # hot head while growing
    tip = math_n(nt, 'MULTIPLY', tip, math_n(nt, 'LESS_THAN', grow, 1.02))
    at = nt.nodes.new('ShaderNodeAttribute')
    at.attribute_name = 'rnd'
    x = math_n(nt, 'SUBTRACT', math_n(nt, 'MULTIPLY', v, wave), phase)
    x = math_n(nt, 'ADD', x, math_n(nt, 'MULTIPLY', at.outputs['Fac'], 0.12))
    s = math_n(nt, 'SINE', math_n(nt, 'MULTIPLY', x, 2 * math.pi))
    pulse = math_n(nt, 'POWER', math_n(nt, 'MULTIPLY_ADD', s, 0.5, 0.5), 3.0)
    pulse = math_n(nt, 'MULTIPLY', pulse, amp)
    body = math_n(nt, 'ADD', math_n(nt, 'MULTIPLY_ADD', pulse, 9.0, 1.1), math_n(nt, 'MULTIPLY', tip, 14.0))
    strength = math_n(nt, 'MULTIPLY', math_n(nt, 'MULTIPLY', body, gain), mask)
    em = nt.nodes.new('ShaderNodeEmission')
    col = mix_color(nt, math_n(nt, 'ADD', pulse, tip, clamp=True), hexlin('#F09A20'), hexlin('#FFD27A'))
    nt.links.new(col, em.inputs[0])
    nt.links.new(strength, em.inputs[1])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(math_n(nt, 'MULTIPLY', mask, vis), mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = 'NONE'
    return m


def mat_emit(name, color, strength, key=None):
    m, nt, out = new_mat(name)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = color
    if key:
        nt.links.new(value_n(nt, key, strength), em.inputs[1])
    else:
        em.inputs[1].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def build_materials():
    M = {}
    M['plastic'] = mat_plastic('fld_plastic')
    M['plastic_key'] = mat_plastic('fld_key', (0.05, 0.05, 0.056), 0.5)
    M['titanium'] = mat_metal('fld_titanium', hexlin('#2A2A2E'), 0.35, 0.2)
    M['trim'] = mat_metal('fld_trim', (0.10, 0.10, 0.11), 0.28, 0.5)
    M['steel'] = mat_metal('fld_steel', (0.42, 0.43, 0.45), 0.32, 0.6, 0.02)
    M['smoked'] = mat_smoked('fld_smoked', (0.55, 0.57, 0.62), 0.3, fres=0.16)
    M['smoked_back'] = mat_smoked('fld_smoked_back', (0.46, 0.48, 0.54), 0.26, fres=0.2)
    M['island'] = mat_smoked('fld_island', (0.10, 0.11, 0.13), 0.04)
    M['black_glass'] = P('fld_black_glass', (0.004, 0.004, 0.005), 0.0, 0.04, Coat_Weight=1.0)
    M['lens'] = P('fld_lens', (0.002, 0.003, 0.008), 0.0, 0.02, Coat_Weight=1.0, Coat_Tint=(0.5, 0.6, 1.0, 1.0))
    M['pcb'] = P('fld_pcb', (0.006, 0.022, 0.018), 0.0, 0.42, Coat_Weight=0.6, Coat_Roughness=0.15)
    M['pcb_phone'] = P('fld_pcb_phone', (0.008, 0.012, 0.02), 0.0, 0.45, Coat_Weight=0.5, Coat_Roughness=0.2)
    M['chip'] = P('fld_chip', (0.012, 0.012, 0.013), 0.0, 0.38)
    M['smd'] = P('fld_smd', (0.32, 0.22, 0.12), 0.0, 0.45)
    M['solder'] = P('fld_solder', (0.62, 0.62, 0.6), 1.0, 0.3)
    M['trace'] = P('fld_trace', (0.45, 0.22, 0.10), 1.0, 0.42)
    M['battery'] = P('fld_battery', (0.016, 0.016, 0.018), 0.6, 0.42)
    M['chassis'] = P('fld_chassis', (0.03, 0.03, 0.033), 1.0, 0.5)
    M['print'] = P('fld_print', (0.55, 0.57, 0.60), 0.0, 0.5)
    M['flash'] = P('fld_flash', (0.9, 0.82, 0.55), 0.0, 0.25, Coat_Weight=1.0)
    M['reader_coil'] = mat_copper('fld_reader_coil', 'reader', pulses=5.0)
    M['phone_coil'] = mat_copper('fld_phone_coil', 'phone', pulses=4.0)
    M['field'] = mat_field('fld_field')
    M['screen'] = mat_emit('fld_screen', (0.012, 0.03, 0.08, 1.0), 1.0)
    M['screen_text'] = mat_emit('fld_screen_text', (0.9, 0.95, 1.0, 1.0), 6.0)
    # floor: glossy near the set, falling to nothing further out
    m, nt, out = new_mat('fld_floor')
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = (0.0012, 0.0012, 0.0016, 1.0)
    p.inputs['Roughness'].default_value = 0.5
    add_bump(nt, p, 40.0, 0.02)
    nt.links.new(p.outputs[0], out.inputs[0])
    M['floor'] = m
    return M


# --------------------------------------------------------------------------------------------
# the reader
# --------------------------------------------------------------------------------------------
def spiral_pts(r0, r1, turns, z, n_per_turn=96, a0=0.0):
    n = int(turns * n_per_turn)
    t = np.linspace(0, 1, n)
    ang = a0 + t * turns * 2 * np.pi
    r = r0 + (r1 - r0) * t
    return np.stack([r * np.cos(ang), r * np.sin(ang), np.full(n, z)], axis=1)


def build_reader(M):
    root = empty('ReaderTop', rot=(-WEDGE, 0, 0))  # local z=0 is the face of the reader
    x0, x1, y0, y1 = -40.0, 40.0, -45.0, 125.0
    w, h = x1 - x0, y1 - y0
    cx, cy = 0.0, (y0 + y1) / 2
    seg = 10
    outer = rrect(w, h, 11.0, seg, cx, cy)
    inner = rrect(w - 4.6, h - 4.6, 8.7, seg, cx, cy)
    n = len(outer)
    th = -WEDGE
    c, s = math.cos(th), math.sin(th)
    floor_pt = lambda x, y, inset: (x, (y * c) * c + FLOOR_Z * s, -(y * c) * s + FLOOR_Z * c)
    tub_z = -4.6
    verts = ([floor_pt(x, y, 0.0) for x, y in outer] + [(x, y, -0.2) for x, y in outer] +
             [(x, y, -0.2) for x, y in inner] + [(x, y, tub_z) for x, y in inner])
    faces = [list(range(n))[::-1], list(range(3 * n, 4 * n))]
    for i in range(n):
        j = (i + 1) % n
        for a in range(3):
            faces.append([a * n + i, a * n + j, (a + 1) * n + j, (a + 1) * n + i])
    body = mesh_obj('ReaderBody', verts, faces, M['plastic'], root)
    bevel(body, 1.1, 4, 40)
    # trim band under the rim, and a seam line lower down
    ring_prism('ReaderTrim', rrect(w + 0.5, h + 0.5, 11.25, seg, cx, cy), rrect(w - 1, h - 1, 10.5, seg, cx, cy), -7.4, -6.4, M['trim'], root, 0.15, 2)
    # smoked top plate
    sheet('ReaderGlass', rrect(w - 4.7, h - 4.7, 8.6, seg, cx, cy), -0.25, M['smoked'], root)
    # circuit board
    prism('ReaderPCB', rrect(w - 6.5, h - 6.5, 7.8, seg, cx, cy), tub_z, -3.2, M['pcb'], root, 0.1, 2)
    # antenna: flat spiral
    pts = spiral_pts(12.5, 27.0, 7, COIL_Z, a0=math.radians(200))
    # lead-out from the outer end to the driver chip
    end = pts[-1]
    tang = pts[-1] - pts[-2]
    tang /= np.linalg.norm(tang)
    lead = np.array([end + tang * d for d in np.linspace(0.5, 5.0, 6)])
    pts = np.concatenate([pts, lead])
    coil = tube('ReaderCoil', pts, 0.55, M['reader_coil'], root, sides=10)
    coil.data.polygons.foreach_set('use_smooth', [True] * len(coil.data.polygons))
    prism('ReaderVia', circle(1.0, 16, 12.5 * math.cos(math.radians(200)), 12.5 * math.sin(math.radians(200))), -3.2, -2.5, M['solder'], root, 0.1)
    # chips, parts and traces
    chips = [(-27, 32, 9, 9), (26, -32, 8, 6), (27, 33, 7, 10), (-28, -33, 6, 6), (0, 37.5, 12, 5)]
    for i, (px, py, cw, ch) in enumerate(chips):
        box(f'ReaderChip{i}', px, py, cw, ch, -3.2, -1.75, M['chip'], root, 0.3, 0.12)
        for sx in (-1, 1):  # pin rows
            box(f'ReaderPins{i}{sx}', px + sx * (cw / 2 + 0.25), py, 0.5, ch * 0.8, -3.2, -2.85, M['solder'], root, 0.1, 0.0)
    rng = np.random.default_rng(7)
    k = 0
    while k < 26:
        px, py = rng.uniform(-34, 34), rng.uniform(-40, 40)
        if math.hypot(px, py) < 29.5 or any(abs(px - a) < c / 2 + 2 and abs(py - b) < d / 2 + 2 for a, b, c, d in chips):
            continue
        horiz = rng.random() < 0.5
        box(f'ReaderSmd{k}', px, py, 1.6 if horiz else 0.8, 0.8 if horiz else 1.6, -3.2, -2.7,
            M['smd'] if rng.random() < 0.5 else M['chip'], root, 0.1, 0.06)
        k += 1
    for i in range(7):  # parallel traces running down the board toward the screen
        xx = -9 + i * 1.1
        tube(f'ReaderTrace{i}', [(xx, 31.5, -3.17), (xx, 34 + i * 0.3, -3.17), (xx - 12 + i * 0.4, 37.5, -3.17), (-27 + i * 0.2, 37.5, -3.17)],
             0.14, M['trace'], root, sides=4)
    for i in range(5):
        xx = 14 + i * 1.2
        tube(f'ReaderTraceB{i}', [(xx, 40, -3.17), (xx, 34 - i, -3.17), (27, 30 - i * 1.2, -3.17)], 0.14, M['trace'], root, sides=4)
    # contactless symbol printed on the glass over the coil centre: four arcs
    for i, r in enumerate((2.2, 4.4, 6.6, 8.8)):
        a = np.radians(np.linspace(-42, 42, 24)) + math.radians(-90)
        arc = np.stack([r * np.cos(a), r * np.sin(a) + 5.5, np.full(24, 0.03)], axis=1)
        o = tube(f'ReaderNfc{i}', arc, 0.34, M['print'], root, sides=6)
        o.scale = (1, 1, 0.2)
    # screen module and its $4.50
    box('ReaderScreenBezel', 0, 63, 66, 42, tub_z, -1.5, M['chip'], root, 3.0, 0.3)
    box('ReaderScreen', 0, 63, 60, 36, -1.5, -1.42, M['screen'], root, 2.0, 0.0)
    t = text_mesh('ReaderScreenText', '$4.50', FONT_SANS, 13.0, M['screen_text'], root)
    t.location = (0, 63 * MM, -1.38 * MM)
    t.rotation_euler = (0, 0, math.pi)
    # number pad
    for r_ in range(4):
        for c_ in range(3):
            box(f'ReaderKey{r_}{c_}', (c_ - 1) * 19.0, 92 + r_ * 8.2, 15.0, 5.6, -0.1, 1.5, M['plastic_key'], root, 1.6, 0.5, 3)
    # status LEDs along the far edge
    for i in range(4):
        prism(f'ReaderLed{i}', circle(1.0, 16, -12 + i * 8, -38.5), -1.25, -0.9, M['print'], root)
    return root


# --------------------------------------------------------------------------------------------
# the phone (back down)
# --------------------------------------------------------------------------------------------
def rr_point(w, h, r, s):
    """Point at perimeter fraction s (0..1) of a rounded rectangle, starting mid right side, counter-clockwise."""
    r = max(0.01, min(r, w / 2, h / 2))
    sx, sy = w / 2 - r, h / 2 - r
    arc = math.pi * r / 2
    segs = [('l', sy), ('a', arc), ('l', 2 * sx), ('a', arc), ('l', 2 * sy), ('a', arc), ('l', 2 * sx), ('a', arc), ('l', sy)]
    total = sum(L for _, L in segs)
    d = (s % 1.0) * total
    corners = [(sx, sy, 0), (-sx, sy, 90), (-sx, -sy, 180), (sx, -sy, 270)]
    lines = [((w / 2, 0), (0, 1)), ((sx, h / 2), (-1, 0)), ((-w / 2, sy), (0, -1)), ((-sx, -h / 2), (1, 0)), ((w / 2, -sy), (0, 1))]
    li = ci = 0
    for kind, L in segs:
        if d <= L or (kind == 'l' and li == 4):
            if kind == 'l':
                (px, py), (dx, dy) = lines[li]
                return px + dx * d, py + dy * d
            cx, cy, a0 = corners[ci]
            a = math.radians(a0) + d / r
            return cx + r * math.cos(a), cy + r * math.sin(a)
        d -= L
        if kind == 'l':
            li += 1
        else:
            ci += 1
    return w / 2, 0.0


def rr_spiral(w, h, r, turns, pitch, z, cx=0.0, cy=0.0, n_per_turn=140):
    pts = []
    n = int(turns * n_per_turn)
    for i in range(n + 1):
        t = i / n_per_turn
        sh = pitch * t
        x, y = rr_point(w - 2 * sh, h - 2 * sh, max(1.5, r - sh), t % 1.0)
        pts.append((cx + x, cy + y, z))
    return np.array(pts)


PH = dict(x0=-35.75, x1=35.75, y0=-50.0, y1=96.7, t=7.8)  # phone-back frame: coil centre at the origin, top toward -Y


def build_phone(M):
    root = empty('PhoneRoot', loc=(0, 0, GAP * MM), rot=(PHONE_TILT, 0, 0))  # local z=0 is the outside of the back glass
    w, h = PH['x1'] - PH['x0'], PH['y1'] - PH['y0']
    cx, cy = 0.0, (PH['y0'] + PH['y1']) / 2
    seg = 12
    T = PH['t']
    ring_prism('PhoneFrame', rrect(w, h, 11.0, seg, cx, cy), rrect(w - 5.0, h - 5.0, 8.5, seg, cx, cy), 0.35, T - 0.35, M['titanium'], root, 0.7, 4)
    sheet('PhoneBack', rrect(w - 1.6, h - 1.6, 10.2, seg, cx, cy), 0.12, M['smoked_back'], root)
    prism('PhoneFront', rrect(w - 1.0, h - 1.0, 10.5, seg, cx, cy), T - 0.85, T, M['black_glass'], root, 0.3, 3)
    prism('PhoneChassis', rrect(w - 5.2, h - 5.2, 8.4, seg, cx, cy), 5.6, T - 0.85, M['chassis'], root)
    # side button on the right edge (x-), antenna breaks
    box('PhoneButton', PH['x0'] - 0.25, -8.0, 1.3, 19.0, 2.6, 5.2, M['titanium'], root, 0.6, 0.3, 3)
    for yy in (-36.0, 80.0):
        box(f'PhoneBand{yy}', PH['x0'] + 0.25, yy, 0.62, 1.5, 0.5, T - 0.5, M['chip'], root, 0.1, 0.0)
    # battery, board, shields
    box('PhoneBattery', 3.0, 46.0, 54.0, 84.0, 2.3, 5.6, M['battery'], root, 3.0, 0.5, 3)
    box('PhoneBoard', 0.0, -22.0, 62.0, 46.0, 3.4, 4.2, M['pcb_phone'], root, 3.0, 0.1)
    for i, (px, py, cw, ch) in enumerate(((14, -36, 22, 12), (20, -20, 16, 14), (-6, -8, 20, 9), (-24, 0, 8, 12))):
        box(f'PhoneShield{i}', px, py, cw, ch, 2.1, 3.4, M['steel'], root, 1.0, 0.25)
    for i, (px, py, cw, ch) in enumerate(((2, -24, 8, 8), (24, -4, 6, 6), (-27, 16, 5, 9))):
        box(f'PhoneChip{i}', px, py, cw, ch, 2.5, 3.4, M['chip'], root, 0.3, 0.1)
    # the coil: a rounded-rectangle loop of several turns, right behind the back glass
    pts = rr_spiral(50.0, 46.0, 13.0, 6, 1.75, 1.5)
    tube('PhoneCoil', pts, 0.5, M['phone_coil'], root, sides=10)
    lead = [tuple(pts[-1]), (pts[-1][0] - 3, pts[-1][1] - 2.5, 1.8), (pts[-1][0] - 6, -19.0, 2.4), (-6.0, -14.0, 2.4)]
    tube('PhoneCoilLead', lead, 0.3, M['trace'], root, sides=6)
    # camera island, top-left of the back: two lenses and a flash
    ix, iy = -17.0, -31.0
    prism('PhoneIsland', rrect(30.0, 30.0, 8.5, 10, ix, iy), -1.7, 0.3, M['island'], root, 0.6, 4)
    for k, (lx, ly) in enumerate(((ix - 5.2, iy - 5.2), (ix + 5.2, iy + 5.2))):
        ring_prism(f'PhoneLensRing{k}', circle(6.6, 48, lx, ly), circle(5.2, 48, lx, ly), -2.9, -1.6, M['steel'], root, 0.25, 3)
        prism(f'PhoneLensGlass{k}', circle(5.25, 48, lx, ly), -2.55, -1.6, M['lens'], root, 0.2, 2)
        ring_prism(f'PhoneLensInner{k}', circle(3.4, 32, lx, ly), circle(2.3, 32, lx, ly), -1.5, 1.2, M['trim'], root, 0.1, 2)
        prism(f'PhoneCamBody{k}', circle(6.0, 32, lx, ly), 0.9, 5.4, M['chip'], root, 0.3, 2)
    prism('PhoneFlash', circle(2.4, 32, ix + 6.2, iy - 6.2), -1.85, -1.6, M['flash'], root, 0.15, 2)
    prism('PhoneMic', circle(0.7, 16, ix - 6.4, iy + 6.4), -1.78, -1.6, M['chip'], root)
    return root


# --------------------------------------------------------------------------------------------
# field lines: traced through the real field of the coil (a few current loops)
# --------------------------------------------------------------------------------------------
_LOOPS = (21.0,)
_PHI = np.linspace(0, 2 * np.pi, 72, endpoint=False)
_C = np.cos(_PHI)


def _bdir(rho, z):
    br = bz = 0.0
    for a in _LOOPS:
        d = (rho * rho + a * a - 2 * a * rho * _C + z * z) ** 1.5
        br += float(np.sum(a * _C * z / d))
        bz += float(np.sum(a * (a - rho * _C) / d))
    n = math.hypot(br, bz) + 1e-30
    return br / n, bz / n


def trace_line(rho0, ds=0.3, maxn=4000):
    """Upper half of the field line that leaves the coil plane at radius rho0: array of (rho, z)."""
    p = (rho0, 1e-4)
    pts = [(rho0, 0.0)]
    for _ in range(maxn):
        k1 = _bdir(*p)
        k2 = _bdir(p[0] + 0.5 * ds * k1[0], p[1] + 0.5 * ds * k1[1])
        q = (p[0] + ds * k2[0], p[1] + ds * k2[1])
        if q[1] <= 0:
            f = p[1] / (p[1] - q[1])
            pts.append((p[0] + (q[0] - p[0]) * f, 0.0))
            break
        pts.append(q)
        p = q
    return np.array(pts)


def line_for_apex(apex):
    lo, hi = 0.3, 20.0  # bigger rho0 -> tighter loop
    for _ in range(18):
        mid = (lo + hi) / 2
        if trace_line(mid)[:, 1].max() > apex:
            lo = mid
        else:
            hi = mid
    return trace_line((lo + hi) / 2)


def build_field(M, parent, spec):
    """spec: list of (apex_mm, azimuth_deg). Lines live in the reader-top frame, around the coil axis."""
    cache = {}
    objs = []
    for i, (apex, az) in enumerate(spec):
        if apex not in cache:
            cache[apex] = line_for_apex(apex)
        up = cache[apex]
        full = np.concatenate([up, np.stack([up[::-1, 0], -up[::-1, 1]], axis=1)[1:]])
        a = math.radians(az)
        pts = np.stack([full[:, 0] * math.cos(a), full[:, 0] * math.sin(a), full[:, 1] + COIL_Z], axis=1)
        seglen = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        o = tube(f'Field{i}', pts, 0.17, M['field'], parent, sides=6, uv_u=seglen / seglen[-1], uv_v=seglen / 10.0,
                 rnd=(i * 0.618) % 1.0, cap=False)
        o.visible_shadow = False
        objs.append(o)
    return objs


# --------------------------------------------------------------------------------------------
# studio: floor, lights, camera, render settings, compositor
# --------------------------------------------------------------------------------------------
def cam_basis(az_deg):
    """Unit vectors for a camera standing at azimuth az (from +Y toward -X) looking at the axis: (toward camera, screen right)."""
    a = math.radians(az_deg)
    tocam = Vector((-math.sin(a), math.cos(a), 0.0))
    right = (-tocam).cross(Vector((0, 0, 1)))
    return tocam, right


def area_light(name, loc, target, size, energy, color, spread=None):
    L = bpy.data.lights.new(name, 'AREA')
    L.shape = 'RECTANGLE'
    L.size, L.size_y = size[0] * MM, size[1] * MM
    L.energy = energy
    L.color = color[:3]
    if spread is not None:
        L.spread = spread
    o = bpy.data.objects.new(name, L)
    bpy.context.scene.collection.objects.link(o)
    o.location = Vector(loc) * MM
    d = Vector(target) * MM - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False
    return o


def build_studio(M, az=40.0):
    sc = bpy.context.scene
    tocam, right = cam_basis(az)
    # floor
    fl = mesh_obj('Floor', [(-900, -900, FLOOR_Z), (900, -900, FLOOR_Z), (900, 900, FLOOR_Z), (-900, 900, FLOOR_Z)], [[0, 1, 2, 3]], M['floor'])
    # key: large, warm, upper left, raking into the gap from the camera side
    key_pos = tocam * 150 - right * 210 + Vector((0, 0, 120))
    area_light('Key', key_pos, (0, 0, 8), (220, 160), 2.6, (1.0, 0.93, 0.84))
    # rim: cool blue from behind right
    rim_pos = -tocam * 190 + right * 170 + Vector((0, 0, 60))
    area_light('Rim', rim_pos, (0, 0, 10), (60, 240), 3.2, hexlin(BLUE))
    # a low strip behind to draw a soft line along both glass faces
    strip_pos = -tocam * 260 - right * 40 + Vector((0, 0, 14))
    area_light('Strip', strip_pos, (0, 0, 10), (420, 8), 0.55, (0.75, 0.82, 1.0))
    # faint cool fill from the front so the near masses are not pure black
    area_light('Fill', tocam * 220 + right * 60 + Vector((0, 0, 30)), (0, 0, 8), (200, 200), 0.18, (0.6, 0.7, 1.0))
    # practical glow of the coils (animated by the shots)
    for nm, z in (('ReaderGlow', 4.0), ('PhoneGlow', GAP - 4.0)):
        L = bpy.data.lights.new(nm, 'POINT')
        L.color = hexlin(AMBER)[:3]
        L.energy = 0.0
        L.shadow_soft_size = 12 * MM
        o = bpy.data.objects.new(nm, L)
        sc.collection.objects.link(o)
        o.location = (0, 0, z * MM)
        o.visible_camera = False
        o.visible_glossy = False
    # world
    w = bpy.data.worlds.new('fld_world')
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.00275, 0.00275, 0.0038, 1.0)
    bg.inputs[1].default_value = 1.0
    sc.world = w
    # camera rig
    cam_data = bpy.data.cameras.new('Cam')
    cam = bpy.data.objects.new('Cam', cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam_data.sensor_fit = 'VERTICAL'
    cam_data.sensor_height = 36.0
    cam_data.clip_start = 2 * MM
    cam_data.clip_end = 5.0
    cam_data.shift_y = -0.09
    tgt = empty('CamTarget')
    con = cam.constraints.new('TRACK_TO')
    con.target = tgt
    con.track_axis = 'TRACK_NEGATIVE_Z'
    con.up_axis = 'UP_Y'
    foc = empty('Focus')
    cam_data.dof.use_dof = True
    cam_data.dof.focus_object = foc
    cam_data.dof.aperture_blades = 0
    return cam, tgt, foc


def setup_render(args, total, samples=16):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == 'METAL'
    try:
        prefs.kernel_optimization_level = 'OFF'  # one generic kernel: no recompiles when shaders change
    except Exception as e:
        print('kernel opt', e)
    cy = sc.cycles
    cy.device = 'GPU'
    cy.samples = args.samples or samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.03
    cy.use_denoising = True
    cy.denoiser = 'OPENIMAGEDENOISE'
    try:
        cy.denoising_use_gpu = True
    except Exception:
        pass
    cy.use_light_tree = False
    cy.max_bounces = 4
    cy.diffuse_bounces = 1
    cy.glossy_bounces = 2
    cy.transmission_bounces = 4
    cy.transparent_max_bounces = 12
    cy.volume_bounces = 0
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.sample_clamp_indirect = 6.0
    cy.sample_clamp_direct = 0.0
    sc.render.use_persistent_data = True
    sc.render.resolution_x = 1080
    sc.render.resolution_y = 1920
    sc.render.resolution_percentage = args.scale
    sc.render.fps = 30
    sc.frame_start = 0
    sc.frame_end = total - 1
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.45
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.compression = 15
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.view_settings.exposure = 0.0
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    # compositor: bloom
    ng = bpy.data.node_groups.new('fld_comp', 'CompositorNodeTree')
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new('CompositorNodeRLayers')
    g1 = ng.nodes.new('CompositorNodeGlare')
    g1.inputs['Type'].default_value = 'Bloom'
    g1.inputs['Quality'].default_value = 'High'
    g1.inputs['Threshold'].default_value = 1.2
    g1.inputs['Smoothness'].default_value = 0.4
    g1.inputs['Strength'].default_value = 0.55
    g1.inputs['Size'].default_value = 0.55
    go = ng.nodes.new('NodeGroupOutput')
    ng.links.new(rl.outputs['Image'], g1.inputs['Image'])
    ng.links.new(g1.outputs['Image'], go.inputs[0])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True
    return sc


# --------------------------------------------------------------------------------------------
# animation baking, markers, rendering
# --------------------------------------------------------------------------------------------
def bake_val(key, fn, total):
    sock = VAL[key]
    for f in range(-1, total + 1):
        sock.default_value = float(fn(f))
        sock.keyframe_insert('default_value', frame=f)


def bake_prop(idblock, path, fn, total):
    for f in range(-1, total + 1):
        setattr(idblock, path, fn(f))
        idblock.keyframe_insert(path, frame=f)


def bake_xform(obj, fn, total, f0=None, f1=None):
    """fn(f) -> dict with any of loc (mm), rot (radians euler), scale. Keys every frame so motion blur is exact."""
    a = -1 if f0 is None else f0
    b = total if f1 is None else f1
    for f in range(a, b + 1):
        d = fn(f)
        if 'loc' in d:
            obj.location = Vector(d['loc']) * MM
            obj.keyframe_insert('location', frame=f)
        if 'rot' in d:
            obj.rotation_euler = d['rot']
            obj.keyframe_insert('rotation_euler', frame=f)
        if 'scale' in d:
            s = d['scale']
            obj.scale = (s, s, s) if isinstance(s, (int, float)) else s
            obj.keyframe_insert('scale', frame=f)


def orient(right, tocam, theta, yaw=0.0, roll=0.0):
    """Orientation of a flat object (text along local +X, face normal local +Z): theta=0 lies flat face-up,
    theta=90deg stands facing the camera. yaw turns it about world Z, roll about its own normal."""
    from mathutils import Matrix, Quaternion
    up = Vector((0, 0, 1))
    X = right.normalized()
    Y = (-tocam * math.cos(theta) + up * math.sin(theta)).normalized()
    Z = X.cross(Y)
    q = Matrix((X, Y, Z)).transposed().to_quaternion()
    return Quaternion((0, 0, 1), yaw) @ q @ Quaternion((0, 0, 1), roll)


def bake_pose(obj, fn, f0, f1):
    """fn(f) -> (location mm, quaternion, scale). Keys every frame from f0 to f1."""
    obj.rotation_mode = 'QUATERNION'
    prev = None
    for f in range(f0, f1 + 1):
        loc, q, sc_ = fn(f)
        if prev is not None and prev.dot(q) < 0:
            q = -q
        prev = q.copy()
        obj.location = Vector(loc) * MM
        obj.rotation_quaternion = q
        obj.scale = (sc_, sc_, sc_) if isinstance(sc_, (int, float)) else sc_
        obj.keyframe_insert('location', frame=f)
        obj.keyframe_insert('rotation_quaternion', frame=f)
        obj.keyframe_insert('scale', frame=f)


def key_hidden(obj, spans, total):
    """Visible only inside the given (first, last) frame spans."""
    for f in range(-1, total + 1):
        obj.hide_render = not any(a <= f <= b for a, b in spans)
        obj.keyframe_insert('hide_render', frame=f)


def write_markers(path, total, points):
    """points: name -> fn(frame) returning (world position Vector in metres, exists bool)."""
    sc = bpy.context.scene
    cam = sc.camera
    out = {k: [] for k in points}
    for f in range(total):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        for k, fn in points.items():
            p, alive = fn(f)
            v = world_to_camera_view(sc, cam, Vector(p))
            x, y = v.x * 1080.0, (1.0 - v.y) * 1920.0
            vis = 1 if (alive and v.z > 0 and -40 <= x <= 1120 and -40 <= y <= 1960) else 0
            out[k].append([round(x, 1), round(y, 1), vis])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as fh:
        json.dump({'fps': 30, 'frames': total, 'markers': out}, fh, separators=(',', ':'))
    print('markers ->', path)


def render(args, shot, total, repo):
    sc = bpy.context.scene
    out = args.out or os.path.join(repo, 'studio', 'out', 'blender', shot)
    os.makedirs(out, exist_ok=True)
    if args.still is not None:
        frames = args.still
    else:
        frames = range(args.frames[0], args.frames[1] + 1)
    import time
    if os.environ.get('FLD_NODOF'):
        sc.camera.data.dof.use_dof = False
    if os.environ.get('FLD_NOFIELD'):
        for o in bpy.data.objects:
            if o.name.startswith('Field'):
                o.hide_render = True
    if os.environ.get('FLD_TOP'):
        mode = os.environ['FLD_TOP']
        cd = bpy.data.cameras.new('dbg')
        cd.type = 'ORTHO'
        cd.ortho_scale = 0.2
        co = bpy.data.objects.new('dbg', cd)
        sc.collection.objects.link(co)
        if mode == 'top':
            co.location = (0, 0.04, 0.5)
        elif mode == 'bottom':
            co.location = (0, 0.02, -0.5 + 0.02)
            co.rotation_euler = (math.pi, 0, 0)
        else:
            co.location = (-0.5, 0.04, 0.0)
            co.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
        sc.camera = co
        sc.render.use_motion_blur = False
        hide = {'top': ('Phone',), 'bottom': ('Reader', 'Floor'), 'side': ()}[mode]
        for o in bpy.data.objects:
            if o.name.startswith(hide) and hide:
                o.hide_render = True
        L = bpy.data.lights.new('dbgsun', 'SUN')
        L.energy = 2.0
        lo = bpy.data.objects.new('dbgsun', L)
        sc.collection.objects.link(lo)
        lo.rotation_euler = (0.5, 0.3, 0) if mode != 'bottom' else (math.pi - 0.5, 0.3, 0)
    if os.environ.get('FLD_EXPOSURE'):
        sc.view_settings.exposure = float(os.environ['FLD_EXPOSURE'])
    for f in frames:
        name = f'{shot}_{f:04d}.png' if args.still is None else f'{shot}_still_{f:04d}_s{args.scale}.png'
        fp = os.path.join(out, name)
        if args.still is None and os.path.exists(fp):
            continue
        t0 = time.time()
        sc.frame_set(f)
        sc.render.filepath = fp
        if not os.environ.get('FLD_NORENDER'):
            bpy.ops.render.render(write_still=True)
        print(f'FRAME {f} {time.time() - t0:.2f}s -> {fp}', flush=True)
    if os.environ.get('FLD_DEBUG'):
        from bpy_extras.object_utils import world_to_camera_view as w2c
        cam = sc.camera
        print('DEBUG vals', {k: round(v.default_value, 3) for k, v in VAL.items()})
        m = bpy.data.materials['fld_reader_coil']
        print('DEBUG anim', m.node_tree.animation_data, m.node_tree.animation_data and m.node_tree.animation_data.action)
        dg = bpy.context.evaluated_depsgraph_get()
        me = m.evaluated_get(dg)
        print('DEBUG eval', me.node_tree.nodes['reader_heat'].outputs[0].default_value)
        print('DEBUG cam', [round(v * 1000, 1) for v in cam.matrix_world.translation], 'lens', cam.data.lens)
        for nm in ('ReaderCoil', 'PhoneCoil', 'ReaderGlass', 'PhoneBack', 'PhoneFrame', 'ReaderBody', 'Field0', 'ReaderGlow', 'PhoneGlow', 'CamTarget'):
            o = bpy.data.objects[nm]
            mw = o.matrix_world
            if o.type == 'MESH':
                bb = [mw @ Vector(c) for c in o.bound_box]
                lo = [round(min(b[i] for b in bb) * 1000, 1) for i in range(3)]
                hi = [round(max(b[i] for b in bb) * 1000, 1) for i in range(3)]
            else:
                lo = hi = [round(v * 1000, 1) for v in mw.translation]
            c = w2c(sc, cam, mw.translation)
            print('DEBUG', nm, lo, hi, 'screen', round(c.x * 1080), round((1 - c.y) * 1920), 'depth mm', round(c.z * 1000, 1))


def field_spec(az):
    """(apex mm, azimuth deg) of every field line, placed relative to the camera so the dipole reads in silhouette."""
    c0 = 90.0 + az
    return ([(a, c0 + s * 90) for a in (11.0, 23.0, 36.0) for s in (1, -1)] +
            [(a, c0 + s * 148) for a in (16.0, 30.0) for s in (1, -1)] +
            [(12.0, c0 + s * 38) for s in (1, -1)])
