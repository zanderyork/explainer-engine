"""Shared set for the tap-to-pay `hook` and `payoff` shots.

A cafe counter at night: walnut counter top, a payment reader on a tilt stand, a phone floating above it,
a paper cup and a sugar jar as soft-focus dressing, and a field of warm out-of-focus lights.
Everything is procedural (no assets). Units: the scene is in metres, the builders below take millimetres.

Used by hook.py and payoff.py:  blender -b -P hook.py -- --still 14 --scale 50
"""
import argparse
import bisect
import hashlib
import json
import math
import os
import random
import subprocess
import sys
import time
from math import cos, radians, sin

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

MM = 0.001
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
STUDIO = os.path.join(REPO, 'studio')
F_DIN = '/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf'
F_SANS = '/System/Library/Fonts/SFNS.ttf'
F_MONO = '/System/Library/Fonts/SFNSMono.ttf'

W, H, FPS = 1080, 1920, 30
STAGE_CY = 815  # centre of the stage (y 330..1300) in frame pixels

# reader geometry shared by the builders and the shots (mm, reader-local: face plane z=0, +y to the top end)
READER_TILT = 38.0
READER_Z = 81.0
SCREEN_C = (0.0, 22.0)  # centre of the reader's display
SCREEN_WH = (58.0, 44.0)
SYMBOL_C = (0.0, 60.5)  # contactless symbol
DISPLAY_WH = (66.5, 141.7)  # phone display


def lin(h):
    """'#RRGGBB' -> linear RGB tuple."""
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


AMBER = lin('#F5B437')
BLUE = lin('#4C8DFF')
GREEN = lin('#3DDC84')
BG_LIN = (0.0115, 0.0115, 0.0150)  # scene-linear value that AgX maps to the reel background #0B0B0E


def mix3(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def clamp01(x):
    return max(0.0, min(1.0, x))


def smooth(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def ramp(f, a, b):
    return clamp01((f - a) / (b - a)) if b != a else (1.0 if f >= a else 0.0)


def pulse(f, start, attack=2.0, decay=10.0):
    """0 before start, quick rise, exponential fall."""
    if f < start:
        return 0.0
    if f < start + attack:
        return smooth((f - start) / attack)
    return math.exp(-(f - start - attack) / decay)


def pchip(keys):
    """Monotone cubic through (x, y) keys; continues with the end slope outside the range. Smooth, no overshoot."""
    xs = [k[0] for k in keys]
    ys = [k[1] for k in keys]
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def f(x):
        if x <= xs[0]:
            return ys[0] + m[0] * (x - xs[0])
        if x >= xs[-1]:
            return ys[-1] + m[-1] * (x - xs[-1])
        i = bisect.bisect_right(xs, x) - 1
        t = (x - xs[i]) / h[i]
        return ((2 * t ** 3 - 3 * t ** 2 + 1) * ys[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i]
                + (-2 * t ** 3 + 3 * t ** 2) * ys[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1])

    return f


def pchip_vec(keys):
    """keys: (x, (a, b, c...)). Returns f(x) -> tuple."""
    n = len(keys[0][1])
    fs = [pchip([(k[0], k[1][i]) for k in keys]) for i in range(n)]
    return lambda x: tuple(f(x) for f in fs)


# ---------------------------------------------------------------------------------------------- scene basics

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == 'METAL'
    sc.cycles.device = 'GPU'
    sc.render.fps = FPS
    sc.unit_settings.scale_length = 1.0
    w = bpy.data.worlds.new('world')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    sc.world = w
    return sc


def wipe_objects():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    return o


def empty(name, parent=None):
    o = bpy.data.objects.new(name, None)
    o.empty_display_size = 0.01
    return link(o, parent)


def mesh_obj(name, me, parent=None, material=None, loc=None):
    o = bpy.data.objects.new(name, me)
    link(o, parent)
    if material is not None:
        me.materials.append(material)
    if loc is not None:
        o.location = Vector(loc) * MM
    return o


# ---------------------------------------------------------------------------------------------- materials

def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    return m, nt, b, out


def pbr(name, color, rough=0.5, metal=0.0, x=None, micro=0.0, micro_scale=600.0, stretch=None):
    """Principled material. `micro` adds a noise-driven roughness variation of that amplitude."""
    m, nt, b, _ = new_mat(name)
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    for k, v in (x or {}).items():
        b.inputs[k].default_value = v
    if micro > 0:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        if stretch:
            mp.inputs['Scale'].default_value = stretch
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = micro_scale
        nz.inputs['Detail'].default_value = 5
        nz.inputs['Roughness'].default_value = 0.65
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = 0.25
        mr.inputs['From Max'].default_value = 0.75
        mr.inputs['To Min'].default_value = max(0.0, rough - micro)
        mr.inputs['To Max'].default_value = min(1.0, rough + micro)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
        nt.links.new(nz.outputs['Fac'] if 'Fac' in nz.outputs else nz.outputs[0], mr.inputs['Value'])
        nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    return m


def emit_mat(name, color, strength=1.0, sampled=True):
    """Pure emission. Returns (material, emission node)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == 'BSDF_PRINCIPLED':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*color, 1)
    e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    if not sampled:
        m.cycles.emission_sampling = 'NONE'
    return m, e


# ---------------------------------------------------------------------------------------------- mesh builders

def rrect(w, h, r, n=8, cx=0.0, cy=0.0):
    """Counter-clockwise outline of a rounded rectangle (mm)."""
    r = max(0.001, min(r, w / 2 - 1e-6, h / 2 - 1e-6))
    pts = []
    for ox, oy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = radians(a0 + 90 * i / n)
            pts.append((cx + ox + r * cos(a), cy + oy + r * sin(a)))
    return pts


def circle(r, n=48, cx=0.0, cy=0.0):
    return [(cx + r * cos(2 * math.pi * i / n), cy + r * sin(2 * math.pi * i / n)) for i in range(n)]


def _finish(me, bevel_obj=None):
    for p in me.polygons:
        p.use_smooth = True
    me.update()


def add_bevel(o, width, segs=3, weight=False, angle=35.0):
    if width <= 0:
        return
    b = o.modifiers.new('bevel', 'BEVEL')
    b.width = width * MM
    b.segments = segs
    b.limit_method = 'WEIGHT' if weight else 'ANGLE'
    b.angle_limit = radians(angle)
    b.harden_normals = False
    wn = o.modifiers.new('wn', 'WEIGHTED_NORMAL')
    wn.keep_sharp = True
    wn.weight = 100
    wn.mode = 'FACE_AREA'


def loft(name, rings, parent=None, material=None, bevel=0.0, segs=3, loc=None, cap_top=True, cap_bot=True):
    """Stack of outlines joined by side faces. rings (bottom to top): (pts, z, bevel_weight[, sharp]).
    z is a number or a function of (x, y); all in mm. Edges of a ring with weight 1 get the bevel."""
    bm = bmesh.new()
    wl = bm.edges.layers.float.new('bevel_weight_edge')
    loops = []
    for ring in rings:
        pts, z = ring[0], ring[1]
        zf = z if callable(z) else (lambda x, y, z=z: z)
        loops.append([bm.verts.new((x * MM, y * MM, zf(x, y) * MM)) for x, y in pts])
    n = len(loops[0])
    sharp = []
    for k in range(len(loops) - 1):
        a, b = loops[k], loops[k + 1]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap_top:
        bm.faces.new(loops[-1])
    if cap_bot:
        bm.faces.new(list(reversed(loops[0])))
    bm.edges.ensure_lookup_table()
    for k, ring in enumerate(rings):
        wgt = ring[2] if len(ring) > 2 else 0.0
        shp = ring[3] if len(ring) > 3 else False
        lp = loops[k]
        for i in range(n):
            e = bm.edges.get((lp[i], lp[(i + 1) % n]))
            if e is not None:
                e[wl] = wgt
                if shp:
                    sharp.append(e)
    for e in sharp:
        e.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    _finish(me)
    o = mesh_obj(name, me, parent, material, loc)
    add_bevel(o, bevel, segs, weight=True)
    return o


def prism(name, pts, z0, z1, parent=None, material=None, bevel=0.0, segs=3, loc=None):
    return loft(name, [(pts, z0, 1.0), (pts, z1, 1.0)], parent, material, bevel, segs, loc)


def lathe(name, profile, parent=None, material=None, segs=64, loc=None, sharp_angle=32.0):
    """Revolve (radius, z) points (mm, bottom to top) around Z. A radius of 0 closes the end with a pole."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r <= 1e-9:
            rings.append([bm.verts.new((0, 0, z * MM))])
        else:
            rings.append([bm.verts.new((r * MM * cos(2 * math.pi * i / segs), r * MM * sin(2 * math.pi * i / segs), z * MM)) for i in range(segs)])
    for k in range(len(rings) - 1):
        a, b = rings[k], rings[k + 1]
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    _finish(me)
    me.set_sharp_from_angle(angle=radians(sharp_angle))
    return mesh_obj(name, me, parent, material, loc)


def poly(name, pts, parent=None, material=None, z=0.0, loc=None):
    """Flat n-gon in the XY plane (mm)."""
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((x * MM, y * MM, z * MM)) for x, y in pts])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return mesh_obj(name, me, parent, material, loc)


def annulus(name, r0, r1, parent=None, material=None, z=0.0, n=96, loc=None):
    bm = bmesh.new()
    a = [bm.verts.new((r0 * MM * cos(2 * math.pi * i / n), r0 * MM * sin(2 * math.pi * i / n), z * MM)) for i in range(n)]
    b = [bm.verts.new((r1 * MM * cos(2 * math.pi * i / n), r1 * MM * sin(2 * math.pi * i / n), z * MM)) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], b[i], b[j], a[j]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return mesh_obj(name, me, parent, material, loc)


def arc_pts(r, stroke, a0, a1, n=28, cx=0.0, cy=0.0):
    """Outline of an arc stroke with round ends (degrees)."""
    ro, ri = r + stroke / 2, r - stroke / 2
    pts = []
    for i in range(n + 1):
        a = radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + ro * cos(a), cy + ro * sin(a)))
    ex, ey = cx + r * cos(radians(a1)), cy + r * sin(radians(a1))
    for i in range(1, 8):
        a = radians(a1 + 180 * i / 8)
        pts.append((ex + stroke / 2 * cos(a), ey + stroke / 2 * sin(a)))
    for i in range(n + 1):
        a = radians(a1 + (a0 - a1) * i / n)
        pts.append((cx + ri * cos(a), cy + ri * sin(a)))
    sx, sy = cx + r * cos(radians(a0)), cy + r * sin(radians(a0))
    for i in range(1, 8):
        a = radians(a0 + 180 + 180 * i / 8)
        pts.append((sx + stroke / 2 * cos(a), sy + stroke / 2 * sin(a)))
    return pts


def capsule_pts(p0, p1, stroke, n=10):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    a = math.atan2(dy, dx)
    pts = []
    for i in range(n + 1):
        t = a - math.pi / 2 + math.pi * i / n
        pts.append((p1[0] + stroke / 2 * cos(t), p1[1] + stroke / 2 * sin(t)))
    for i in range(n + 1):
        t = a + math.pi / 2 + math.pi * i / n
        pts.append((p0[0] + stroke / 2 * cos(t), p0[1] + stroke / 2 * sin(t)))
    return pts


_fonts = {}


def font(path):
    if path not in _fonts:
        _fonts[path] = bpy.data.fonts.load(path)
    return _fonts[path]


def text_mesh(name, body, font_path, height, parent=None, material=None, loc=(0, 0, 0), anchor='C', spacing=1.0, max_w=None):
    """Text as a flat mesh. `height` is the height of the glyph bounds in mm; anchored on its bounds."""
    cu = bpy.data.curves.new(name + '_c', 'FONT')
    cu.body = body
    cu.font = font(font_path)
    cu.size = 1.0
    cu.space_character = spacing
    cu.resolution_u = 8
    tmp = bpy.data.objects.new(name + '_t', cu)
    bpy.context.scene.collection.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp)
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    s = height * MM / (max(ys) - min(ys))
    if max_w and (max(xs) - min(xs)) * s > max_w * MM:
        s = max_w * MM / (max(xs) - min(xs))
    ax = {'C': (min(xs) + max(xs)) / 2, 'L': min(xs), 'R': max(xs)}[anchor]
    ay = (min(ys) + max(ys)) / 2
    for v in me.vertices:
        v.co = ((v.co.x - ax) * s, (v.co.y - ay) * s, 0)
    me.name = name
    return mesh_obj(name, me, parent, material, loc)


def set_uv(o, x0, y0, x1, y1):
    """Planar UVs from local x, y (mm): the given rectangle maps to 0..1."""
    me = o.data
    uv = me.uv_layers.new(name='UVMap')
    for lp in me.loops:
        co = me.vertices[lp.vertex_index].co
        uv.data[lp.index].uv = ((co.x / MM - x0) / (x1 - x0), (co.y / MM - y0) / (y1 - y0))


def contactless_arcs(size, cx=0.0, cy=0.0):
    """The four curved arcs of a contactless symbol, opening to the right. Returns a list of outlines."""
    out = []
    for i in range(4):
        r = size * (0.26 + 0.25 * i)
        out.append(arc_pts(r, size * 0.105, -38, 38, cx=cx - size * 0.62, cy=cy))
    return out


# ---------------------------------------------------------------------------------------------- screen textures

_ui_mats = {}


def ui_mat(color):
    if isinstance(color, str):
        key = color
        if key not in _ui_mats:
            _ui_mats[key] = emit_mat('ui_' + key, lin(color))[0]
        return _ui_mats[key]
    c0, c1, ang, extent = color  # gradient across `extent` mm along the direction `ang`
    m = bpy.data.materials.new('ui_grad')
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == 'BSDF_PRINCIPLED':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    dot = nt.nodes.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = (cos(radians(ang)), sin(radians(ang)), 0)
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = -extent * MM / 2
    mr.inputs['From Max'].default_value = extent * MM / 2
    _, mf, ma, mb, mo = mix_rgba(nt)
    ma.default_value = (*lin(c0), 1)
    mb.default_value = (*lin(c1), 1)
    e = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(tc.outputs['Object'], dot.inputs[0])
    nt.links.new(dot.outputs['Value'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], mf)
    nt.links.new(mo, e.inputs['Color'])
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    return m


class UI:
    """Tiny 2D drawing kit: flat emissive shapes on the XY plane (mm), later shapes on top."""

    def __init__(self):
        self.root = empty('ui')
        self.z = 0.0

    def _z(self):
        self.z += 0.01
        return self.z

    def rect(self, x, y, w, h, r, color):
        return poly('r', rrect(w, h, r, 12), self.root, ui_mat(color), loc=(x, y, self._z()))

    def disc(self, x, y, rad, color):
        return poly('d', circle(rad, 64), self.root, ui_mat(color), loc=(x, y, self._z()))

    def ring(self, x, y, rad, stroke, color):
        return annulus('g', rad - stroke / 2, rad + stroke / 2, self.root, ui_mat(color), n=128, loc=(x, y, self._z()))

    def line(self, p0, p1, stroke, color):
        return poly('l', capsule_pts(p0, p1, stroke), self.root, ui_mat(color), loc=(0, 0, self._z()))

    def arcs(self, x, y, size, color):
        for pts in contactless_arcs(size):
            poly('a', pts, self.root, ui_mat(color), loc=(x, y, self._z()))

    def text(self, body, font_path, height, x, y, color, anchor='C', spacing=1.0, max_w=None):
        return text_mesh('t', body, font_path, height, self.root, ui_mat(color), (x, y, self._z()), anchor, spacing, max_w)


def render_ui(name, w_mm, h_mm, ppmm, draw, cache_dir):
    """Draw a screen with `draw(UI)` and render it to a PNG; returns the loaded image. Cached on this file's contents."""
    path = os.path.join(cache_dir, name + '.png')
    if not os.path.exists(path):
        sc = bpy.context.scene
        ui = UI()
        draw(ui)
        cd = bpy.data.cameras.new('ui_cam')
        cd.type = 'ORTHO'
        cd.ortho_scale = max(w_mm, h_mm) * MM
        cam = link(bpy.data.objects.new('ui_cam', cd))
        cam.location = (0, 0, 0.5)
        sc.camera = cam
        sc.render.resolution_x = round(w_mm * ppmm)
        sc.render.resolution_y = round(h_mm * ppmm)
        sc.render.resolution_percentage = 100
        sc.render.use_motion_blur = False
        sc.render.use_compositing = False
        sc.view_settings.view_transform = 'Standard'
        sc.view_settings.look = 'None'
        sc.cycles.samples = 24
        sc.cycles.use_adaptive_sampling = False
        sc.cycles.use_denoising = False
        sc.cycles.max_bounces = 0
        sc.render.image_settings.file_format = 'PNG'
        sc.render.image_settings.color_mode = 'RGB'
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        wipe_objects()
    return bpy.data.images.load(path, check_existing=True)


def draw_wallet(ui, digits_only=False):
    """The phone's wallet view: a dark payment card with a chip, the last four digits and one status line."""
    w, h = DISPLAY_WH
    white = '#F4F5F8'
    if not digits_only:
        ui.rect(0, 0, w, h, 0.1, ('#07080B', '#10131B', 90, h))
        # the pill cut-out with its lens
        ui.rect(0, h / 2 - 8.2, 21, 5.6, 2.8, '#000000')
        ui.disc(6.2, h / 2 - 8.2, 1.25, '#0C1020')
        # two more cards peeking from the bottom
        ui.rect(0, -h / 2 - 9.0, 57, 36, 3.6, '#2A2E3A')
        ui.rect(0, -h / 2 - 9.4, 56.4, 35.4, 3.4, ('#141722', '#1D2130', 0, 57))
        ui.rect(0, -h / 2 - 15.5, 57, 36, 3.6, '#3A3226')
        ui.rect(0, -h / 2 - 15.9, 56.4, 35.4, 3.4, ('#1E1A14', '#2A2318', 0, 57))
        # the card
        ui.rect(0, 24, 58.2, 37.0, 4.0, '#4A4E5C')
        ui.rect(0, 24, 57.4, 36.2, 3.6, ('#15171D', '#2B2E38', 35, 66))
        # chip
        ui.rect(-17.5, 30.5, 10.6, 8.2, 1.7, ('#B8923F', '#EBCB7E', 60, 13))
        for yy in (-1.6, 1.6):
            ui.line((-22.4, 30.5 + yy), (-12.6, 30.5 + yy), 0.28, '#7A5E22')
        ui.line((-19.3, 26.6), (-19.3, 34.4), 0.28, '#7A5E22')
        ui.line((-15.7, 26.6), (-15.7, 34.4), 0.28, '#7A5E22')
        ui.arcs(21.0, 30.5, 7.0, '#8C909E')
        # status line
        ui.arcs(1.4, -12.5, 8.5, '#4C8DFF')
        ui.text('Hold near reader', F_SANS, 5.0, 0, -25.5, '#D5D8E0', max_w=60)
    else:
        ui.rect(0, 0, w, h, 0.1, '#000000')
    for i in range(4):
        ui.disc(-22.6 + i * 4.3, 13.4, 1.25, white)
    ui.text('4729', F_MONO, 6.0, -3.4, 13.4, white, anchor='L', spacing=1.06)


def draw_price(ui):
    w, h = SCREEN_WH
    ui.rect(0, 0, w, h, 0.1, ('#05070C', '#0C111C', 90, h))
    ui.text('$4.50', F_DIN, 17.0, 0, 3.2, '#F4F6FA', spacing=1.02)
    for i, c in enumerate(('#4C8DFF', '#3566BD', '#22417A')):
        ui.disc(-5.2 + i * 5.2, -13.8, 1.15, c)


def draw_approved(ui):
    """White-on-black mask: tick in a ring and the word. Tinted in the screen shader."""
    w, h = SCREEN_WH
    ui.rect(0, 0, w, h, 0.1, '#000000')
    cx, cy = 0.0, 7.4
    ui.ring(cx, cy, 10.2, 1.9, '#FFFFFF')
    ui.line((cx - 5.0, cy + 0.1), (cx - 1.5, cy - 3.6), 2.5, '#FFFFFF')
    ui.line((cx - 1.5, cy - 3.6), (cx + 5.4, cy + 3.9), 2.5, '#FFFFFF')
    ui.text('APPROVED', F_DIN, 6.6, 0, -13.6, '#FFFFFF', spacing=1.12, max_w=50)


def make_textures():
    """Render the screens once (cached under studio/out/blender/_dev_tex, keyed on this file)."""
    with open(os.path.abspath(__file__), 'rb') as fh:
        key = hashlib.md5(fh.read()).hexdigest()[:10]
    d = os.path.join(STUDIO, 'out', 'blender', '_dev_tex', key)
    os.makedirs(d, exist_ok=True)
    return {
        'wallet': render_ui('wallet', *DISPLAY_WH, 16, draw_wallet, d),
        'digits': render_ui('digits', *DISPLAY_WH, 16, lambda u: draw_wallet(u, True), d),
        'price': render_ui('price', *SCREEN_WH, 28, draw_price, d),
        'approved': render_ui('approved', *SCREEN_WH, 28, draw_approved, d),
    }


# ---------------------------------------------------------------------------------------------- shader helpers

def tex_node(nt, img):
    n = nt.nodes.new('ShaderNodeTexImage')
    n.image = img
    n.extension = 'CLIP'
    n.interpolation = 'Cubic'
    return n


def scale_col(nt, col, val):
    """Colour socket times a value socket (or number)."""
    n = nt.nodes.new('ShaderNodeVectorMath')
    n.operation = 'SCALE'
    nt.links.new(col, n.inputs[0])
    if isinstance(val, (int, float)):
        n.inputs['Scale'].default_value = val
    else:
        nt.links.new(val, n.inputs['Scale'])
    return n.outputs['Vector']


def add_col(nt, a, b):
    n = nt.nodes.new('ShaderNodeVectorMath')
    n.operation = 'ADD'
    nt.links.new(a, n.inputs[0])
    nt.links.new(b, n.inputs[1])
    return n.outputs['Vector']


def mix_rgba(nt, blend='MIX', fac=1.0):
    """Colour Mix node; returns (node, factor, a, b, result) sockets."""
    n = nt.nodes.new('ShaderNodeMix')
    n.data_type = 'RGBA'
    n.blend_type = blend
    n.inputs[0].default_value = fac
    return n, n.inputs[0], n.inputs[6], n.inputs[7], n.outputs[2]


def value_node(nt, name, v=0.0):
    n = nt.nodes.new('ShaderNodeValue')
    n.name = name
    n.outputs[0].default_value = v
    return n


def rgb_node(nt, name, c):
    n = nt.nodes.new('ShaderNodeRGB')
    n.name = name
    n.outputs[0].default_value = (*c, 1)
    return n


def make_ripple_group(ref_obj):
    """Emission colour of up to three rings of light travelling over a surface, measured in `ref_obj`'s space.
    Drive it through the nodes R0..R2 (radius, m), S0..S2 (strength), W (band width, m), C (centre), COL."""
    ng = bpy.data.node_groups.new('DevRipple', 'ShaderNodeTree')
    ng.interface.new_socket(name='Color', in_out='OUTPUT', socket_type='NodeSocketColor')
    out = ng.nodes.new('NodeGroupOutput')
    tc = ng.nodes.new('ShaderNodeTexCoord')
    tc.object = ref_obj
    c = ng.nodes.new('ShaderNodeCombineXYZ')
    c.name = 'C'
    sub = ng.nodes.new('ShaderNodeVectorMath')
    sub.operation = 'SUBTRACT'
    ng.links.new(tc.outputs['Object'], sub.inputs[0])
    ng.links.new(c.outputs[0], sub.inputs[1])
    ln = ng.nodes.new('ShaderNodeVectorMath')
    ln.operation = 'LENGTH'
    ng.links.new(sub.outputs['Vector'], ln.inputs[0])
    wv = value_node(ng, 'W', 0.004)
    total = None
    for i in range(3):
        r = value_node(ng, f'R{i}', 0.0)
        s = value_node(ng, f'S{i}', 0.0)

        def math(op, a, b=None):
            n = ng.nodes.new('ShaderNodeMath')
            n.operation = op
            for k, v in enumerate((a, b)):
                if v is None:
                    continue
                if isinstance(v, (int, float)):
                    n.inputs[k].default_value = v
                else:
                    ng.links.new(v, n.inputs[k])
            return n.outputs[0]

        d = math('SUBTRACT', ln.outputs['Value'], r.outputs[0])
        q = math('DIVIDE', d, wv.outputs[0])
        q2 = math('MULTIPLY', q, q)
        g = math('EXPONENT', math('MULTIPLY', q2, -1.0))
        band = math('MULTIPLY', g, s.outputs[0])
        total = band if total is None else math('ADD', total, band)
    col = rgb_node(ng, 'COL', AMBER)
    ng.links.new(scale_col(ng, col.outputs[0], total), out.inputs['Color'])
    return ng


def add_ripple(m, ng):
    """Add the ripple's light on top of a material's surface shader."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    src = out.inputs['Surface'].links[0].from_socket
    g = nt.nodes.new('ShaderNodeGroup')
    g.node_tree = ng
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Strength'].default_value = 1.0
    nt.links.new(g.outputs['Color'], e.inputs['Color'])
    add = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(src, add.inputs[0])
    nt.links.new(e.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs['Surface'])


class Glow:
    """A small emissive ball that lights the scene but is hidden from the camera and from reflections.
    (Cycles draws point lights as visible balls, so practical glows use this instead.) `.energy` is its strength."""

    def __init__(self, name, parent, loc_mm, radius_mm, color):
        m, self.node = emit_mat(name, color, 0.0)
        self.obj = lathe(name, [(0, -1.0), (0.707, -0.707), (1.0, 0.0), (0.707, 0.707), (0, 1.0)], parent, m, 16, loc=loc_mm)
        self.obj.scale = (radius_mm,) * 3
        self.obj.visible_camera = False
        self.obj.visible_glossy = False
        self.obj.visible_shadow = False
        self.obj.visible_transmission = False

    @property
    def energy(self):
        return self.node.inputs['Strength'].default_value

    @energy.setter
    def energy(self, v):
        self.node.inputs['Strength'].default_value = v

    def set_color(self, c):
        self.node.inputs['Color'].default_value = (*c, 1)


# ---------------------------------------------------------------------------------------------- the phone

def build_phone(tex):
    """71.5 x 146.7 x 7.8 mm phone. Local frame: +y to the top end, +z out of the screen. Returns handles."""
    root = empty('phone')
    root.rotation_mode = 'QUATERNION'
    PW, PH, PT, PR = 71.5, 146.7, 7.8, 11.0
    ti = pbr('titanium', lin('#2A2A2E'), 0.35, 1.0, micro=0.07, micro_scale=900, stretch=(1, 0.04, 1))
    back = pbr('back_glass', (0.026, 0.028, 0.034), 0.42, 0.0, x={'Coat Weight': 0.35, 'Coat Roughness': 0.22}, micro=0.06, micro_scale=1400)
    island_m = pbr('island_glass', (0.03, 0.032, 0.038), 0.3, 0.0, x={'Coat Weight': 0.5, 'Coat Roughness': 0.12}, micro=0.04)
    ring_m = pbr('lens_ring', (0.30, 0.30, 0.32), 0.2, 1.0, micro=0.04)
    lens_m = pbr('lens_glass', (0.004, 0.005, 0.010), 0.02, 0.0, x={'Coat Weight': 1.0, 'Coat Roughness': 0.02, 'Coat Tint': (0.55, 0.6, 1.0, 1)})
    iris_m = pbr('lens_iris', (0.02, 0.03, 0.09), 0.12, 1.0)
    flash_m = pbr('flash', (0.85, 0.78, 0.5), 0.45, 0.0, x={'Coat Weight': 1.0, 'Coat Roughness': 0.05})
    dark_m = pbr('port', (0.004, 0.004, 0.005), 0.6, 0.0)
    band_m = pbr('antenna', (0.05, 0.05, 0.055), 0.5, 0.0)

    # screen glass with the emissive display
    gm, nt, b, _ = new_mat('phone_glass')
    b.inputs['Base Color'].default_value = (0.002, 0.002, 0.003, 1)
    b.inputs['Roughness'].default_value = 0.045
    b.inputs['IOR'].default_value = 1.52
    b.inputs['Coat Weight'].default_value = 0.3
    b.inputs['Coat Roughness'].default_value = 0.02
    t_ui = tex_node(nt, tex['wallet'])
    t_dg = tex_node(nt, tex['digits'])
    glow = value_node(nt, 'glow', 0.0)
    strength = value_node(nt, 'strength', 1.0)
    gcol = rgb_node(nt, 'glow_col', AMBER)
    # the digits turn from white to the glow colour as `glow` rises (above 1 they get brighter)
    fac = nt.nodes.new('ShaderNodeMath')
    fac.operation = 'MULTIPLY'
    fac.use_clamp = True
    nt.links.new(t_dg.outputs['Color'], fac.inputs[0])
    nt.links.new(glow.outputs[0], fac.inputs[1])
    boost = nt.nodes.new('ShaderNodeMath')
    boost.operation = 'MAXIMUM'
    boost.inputs[1].default_value = 1.0
    nt.links.new(glow.outputs[0], boost.inputs[0])
    _, mf, ma, mb, mo = mix_rgba(nt)
    nt.links.new(fac.outputs[0], mf)
    nt.links.new(t_ui.outputs['Color'], ma)
    nt.links.new(scale_col(nt, gcol.outputs[0], boost.outputs[0]), mb)
    total = scale_col(nt, mo, strength.outputs[0])
    nt.links.new(total, b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 1.0

    frame = prism('ph_frame', rrect(PW, PH, PR, 12), -PT / 2, PT / 2, root, ti, bevel=1.55, segs=5)
    inset = 1.75
    glass = prism('ph_glass', rrect(PW - 2 * inset, PH - 2 * inset, PR - inset, 12), PT / 2 - 0.5, PT / 2 + 0.06, root, gm, bevel=0.28, segs=3)
    dw, dh = DISPLAY_WH
    set_uv(glass, -dw / 2, -dh / 2, dw / 2, dh / 2)
    prism('ph_back', rrect(PW - 2 * inset, PH - 2 * inset, PR - inset, 12), -PT / 2 - 0.06, -PT / 2 + 0.5, root, back, bevel=0.28, segs=3)

    # camera island: top-left when you look at the back
    ix, iy, isz = PW / 2 - 4.2 - 17.0, PH / 2 - 4.2 - 17.0, 34.0
    zb = -PT / 2 - 0.06
    prism('ph_island', rrect(isz, isz, 9.5, 10, ix, iy), zb - 1.35, zb + 0.2, root, island_m, bevel=0.7, segs=4)
    for k, (lx, ly) in enumerate(((ix + 7.6, iy + 7.6), (ix - 7.6, iy - 7.6))):
        z0 = zb - 1.35
        lathe(f'ph_lens_ring{k}', [(0, z0 + 0.1), (7.3, z0 + 0.1), (7.3, z0 - 1.25), (6.9, z0 - 1.6), (6.0, z0 - 1.6), (5.7, z0 - 1.2), (0, z0 - 1.2)][::-1], root, ring_m, 64, loc=(lx, ly, 0))
        lathe(f'ph_lens{k}', [(0, z0 - 1.32), (2.2, z0 - 1.3), (5.72, z0 - 1.22), (5.72, z0 - 1.0), (0, z0 - 1.0)][::-1], root, lens_m, 64, loc=(lx, ly, 0))
        annulus(f'ph_iris{k}', 1.5, 2.9, root, iris_m, z=z0 - 1.335, n=48, loc=(lx, ly, 0))
    fx, fy = ix - 7.6, iy + 7.6
    lathe('ph_flash', [(0, zb - 1.3), (3.0, zb - 1.3), (3.0, zb - 1.52), (2.5, zb - 1.6), (0, zb - 1.62)][::-1], root, flash_m, 40, loc=(fx, fy, 0))
    lathe('ph_mic', [(0, zb - 1.3), (0.7, zb - 1.3), (0.7, zb - 1.38), (0, zb - 1.38)][::-1], root, dark_m, 16, loc=(ix + 7.6, iy - 7.6, 0))

    # buttons: side button on the right edge, two volume keys and an action key on the left
    def button(name, x, y, length):
        o = prism(name, rrect(length, 2.7, 1.3, 6), -0.9, 0.55, root, ti, bevel=0.35, segs=3)
        o.rotation_euler = (math.pi / 2, 0, math.pi / 2) if x > 0 else (math.pi / 2, 0, -math.pi / 2)
        o.location = (x * MM, y * MM, 0)

    button('ph_side', PW / 2, 24.0, 17.0)
    button('ph_vol_up', -PW / 2, 27.0, 10.5)
    button('ph_vol_dn', -PW / 2, 13.5, 10.5)
    button('ph_action', -PW / 2, 42.0, 5.6)
    # antenna bands
    for sx in (-1, 1):
        for y in (PH / 2 - 17.5, -PH / 2 + 17.5):
            o = prism('ph_band', rrect(1.0, 4.6, 0.2, 2), -0.2, 0.03, root, band_m)
            o.rotation_euler = (math.pi / 2, 0, sx * math.pi / 2)
            o.location = (sx * PW / 2 * MM, y * MM, 0)
    # bottom end: port, speaker holes, two screws
    def bottom(name, pts, depth=0.04):
        o = prism(name, pts, -0.3, depth, root, dark_m)
        o.rotation_euler = (math.pi / 2, 0, 0)
        o.location = (0, -PH / 2 * MM, 0)
        return o

    bottom('ph_port', rrect(8.6, 2.7, 1.35, 8))
    for sx in (-1, 1):
        for i in range(5):
            bottom('ph_hole', circle(0.62, 14, sx * (10.5 + i * 2.5), 0))
        o = bottom('ph_screw', circle(0.8, 14, sx * 6.4, 0), 0.05)
        o.data.materials[0] = ring_m

    # the seal: a thin ring of light that closes around the phone, drawn from the bottom end to the top end
    sm, se = emit_mat('seal', AMBER, 0.0)
    sw_, sh_, sr_ = PW + 9.0, PH + 9.0, PR + 4.5
    half = [(0.0, -sh_ / 2)]
    for oy, a0 in ((-sh_ / 2 + sr_, -90), (sh_ / 2 - sr_, 0)):
        for i in range(17):
            a = radians(a0 + 90 * i / 16)
            half.append((sw_ / 2 - sr_ + sr_ * cos(a), oy + sr_ * sin(a)))
    half.append((0.0, sh_ / 2))
    cu = bpy.data.curves.new('seal', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 0.55 * MM
    cu.bevel_resolution = 3
    cu.bevel_factor_mapping_start = 'SPLINE'
    cu.bevel_factor_mapping_end = 'SPLINE'
    cu.use_fill_caps = True
    for sx in (1, -1):
        pts = [(sx * x, y) for x, y in half]
        sp = cu.splines.new('POLY')
        sp.points.add(len(pts) - 1)
        for p, (x, y) in zip(sp.points, pts):
            p.co = (x * MM, y * MM, 0, 1)
    cu.bevel_factor_end = 0.0
    seal = link(bpy.data.objects.new('seal', cu), root)
    seal.visible_glossy = False  # its mirror image would draw a hairline across the reader's glass
    cu.materials.append(sm)

    return {
        'root': root, 'glass': glass, 'frame': frame,
        'glow': glow.outputs[0], 'strength': strength.outputs[0],
        'seal': seal, 'seal_e': se,
        'screen_local': Vector((0, 0, (PT / 2 + 0.06) * MM)),
    }


def pose(pos_mm, yaw, pitch, roll):
    """Matrix for a phone at a position (mm) with yaw (about z), pitch (top end up) and roll (about its long axis), degrees."""
    return Matrix.Translation(Vector(pos_mm) * MM) @ Matrix.Rotation(radians(yaw), 4, 'Z') @ Matrix.Rotation(radians(pitch), 4, 'X') @ Matrix.Rotation(radians(roll), 4, 'Y')


# ---------------------------------------------------------------------------------------------- the reader

def reader_zb(y):
    """Depth of the reader's back below its face (mm) at a position along its length: a slight wedge."""
    return -(26.0 + (y + 85.0) / 170.0 * 22.0)


def build_reader(rig, tex):
    """Countertop card reader 80 x 170 mm on a tilt stand. Reader-local frame: face plane z=0, +y to its top end."""
    root = empty('reader', rig)
    root.rotation_euler = (radians(READER_TILT), 0, 0)
    root.location = (0, 0, READER_Z * MM)
    ripple = make_ripple_group(root)

    body_m = pbr('soft_touch', (0.030, 0.032, 0.037), 0.52, 0.0, x={'Sheen Weight': 0.35, 'Sheen Roughness': 0.4}, micro=0.07, micro_scale=1800)
    lower_m = pbr('soft_touch_low', (0.018, 0.019, 0.022), 0.62, 0.0, micro=0.06, micro_scale=1800)
    key_m = pbr('key_rubber', (0.046, 0.048, 0.054), 0.68, 0.0, x={'Sheen Weight': 0.25}, micro=0.05, micro_scale=2200)
    legend_m, nt, b, _ = new_mat('legend')
    b.inputs['Base Color'].default_value = (0.55, 0.57, 0.62, 1)
    b.inputs['Roughness'].default_value = 0.6
    b.inputs['Emission Color'].default_value = (0.75, 0.82, 1.0, 1)
    b.inputs['Emission Strength'].default_value = 0.22
    metal_m = pbr('stand_metal', (0.05, 0.05, 0.055), 0.32, 1.0, micro=0.08, micro_scale=700, stretch=(1, 1, 0.05))
    rubber_m = pbr('rubber', (0.008, 0.008, 0.009), 0.75, 0.0)
    screw_m = pbr('screw', (0.22, 0.22, 0.24), 0.3, 1.0)
    slot_m = pbr('slot', (0.002, 0.002, 0.003), 0.4, 0.0)

    # body: upper and lower shell with a seam groove between them
    out = rrect(80, 170, 12, 10)
    ins = rrect(78.7, 168.7, 11.35, 10)
    body = loft('rd_body', [
        (out, lambda x, y: reader_zb(y), 1.0), (out, -10.4, 0.0, True), (ins, -10.25, 0.0, True), (ins, -9.55, 0.0, True), (out, -9.4, 0.0, True), (out, 0.0, 1.0),
    ], root, body_m, bevel=2.6, segs=5)
    body.data.materials.append(lower_m)
    for p in body.data.polygons:
        if p.center.z < -9.9 * MM:
            p.material_index = 1

    # glass panel over the display, the symbol and the status LEDs
    gm, nt, b, _ = new_mat('reader_glass')
    b.inputs['Base Color'].default_value = (0.003, 0.003, 0.004, 1)
    b.inputs['Roughness'].default_value = 0.06
    b.inputs['Coat Weight'].default_value = 0.3
    b.inputs['Coat Roughness'].default_value = 0.03
    t_price = tex_node(nt, tex['price'])
    t_ok = tex_node(nt, tex['approved'])
    flip = value_node(nt, 'flip', 0.0)
    strength = value_node(nt, 'strength', 1.0)
    tint = rgb_node(nt, 'tint', GREEN)
    okcol = scale_col(nt, tint.outputs[0], t_ok.outputs['Color'])
    okbg = scale_col(nt, scale_col(nt, tint.outputs[0], t_price.outputs['Alpha']), 0.005)
    _, mf, ma, mb, mo = mix_rgba(nt)
    nt.links.new(flip.outputs[0], mf)
    nt.links.new(t_price.outputs['Color'], ma)
    nt.links.new(add_col(nt, okcol, okbg), mb)
    nt.links.new(scale_col(nt, mo, strength.outputs[0]), b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 1.0
    glass = prism('rd_glass', rrect(70, 88, 7.5, 10, 0, 35.5), -0.8, 0.32, root, gm, bevel=0.3, segs=3)
    sw, sh = SCREEN_WH
    set_uv(glass, SCREEN_C[0] - sw / 2, SCREEN_C[1] - sh / 2, SCREEN_C[0] + sw / 2, SCREEN_C[1] + sh / 2)
    # thin trim around the glass
    trim = loft('rd_trim', [(rrect(71.2, 89.2, 8.1, 10, 0, 35.5), -0.5, 0.0), (rrect(71.2, 89.2, 8.1, 10, 0, 35.5), 0.16, 1.0)], root, metal_m, bevel=0.14, segs=2)

    # contactless symbol printed on the glass (its ink can light up)
    sym_m, nt, b, _ = new_mat('symbol')
    b.inputs['Base Color'].default_value = (0.42, 0.44, 0.48, 1)
    b.inputs['Roughness'].default_value = 0.4
    sym_e = b.inputs['Emission Strength']
    sym_c = b.inputs['Emission Color']
    sym_c.default_value = (0.8, 0.85, 1.0, 1)
    sym_e.default_value = 0.35
    for pts in contactless_arcs(15.0, SYMBOL_C[0], SYMBOL_C[1]):
        poly('rd_sym', pts, root, sym_m, z=0.335)
    # four status LEDs above the symbol
    leds = []
    for i in range(4):
        lm, nt, b, _ = new_mat(f'led{i}')
        b.inputs['Base Color'].default_value = (0.02, 0.02, 0.022, 1)
        b.inputs['Roughness'].default_value = 0.25
        b.inputs['Emission Strength'].default_value = 0.0
        poly('rd_led', circle(1.25, 24, -10.5 + i * 7.0, 73.6), root, lm, z=0.335)
        leds.append(b)

    # keypad
    cols = (-23.0, 0.0, 23.0)
    rows = (-21.0, -33.5, -46.0, -58.5)
    labels = ('1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#')
    for r, y in enumerate(rows):
        for c, x in enumerate(cols):
            prism('rd_key', rrect(19.0, 9.8, 2.4, 6, x, y), -0.6, 1.55, root, key_m, bevel=0.75, segs=3)
            lab = labels[r * 3 + c]
            text_mesh('rd_leg', lab, F_DIN, 4.6 if lab != '*' else 2.6, root, legend_m, (x, y + (0.9 if lab == '*' else 0), 1.58))
    yf = -71.5
    for c, x in enumerate(cols):
        prism('rd_fkey', rrect(19.0, 9.0, 2.4, 6, x, yf), -0.6, 1.55, root, key_m, bevel=0.75, segs=3)
    for a, b_ in (((-25.0, yf - 2.0), (-21.0, yf + 2.0)), ((-25.0, yf + 2.0), (-21.0, yf - 2.0)), ((-1.6, yf), (1.4, yf + 2.2)), ((-1.6, yf), (1.4, yf - 2.2))):
        poly('rd_leg', capsule_pts(a, b_, 0.75), root, legend_m, z=1.58)
    annulus('rd_leg', 1.75, 2.5, root, legend_m, z=1.58, n=40, loc=(23.0, yf, 0))

    # card slot on the bottom end and a row of vents on the back
    slot = prism('rd_slot', rrect(58, 2.6, 1.3, 6), -0.4, 0.05, root, slot_m)
    slot.rotation_euler = (math.pi / 2, 0, 0)
    slot.location = (0, -85.0 * MM, -15.0 * MM)
    lip = prism('rd_slot_lip', rrect(61, 4.6, 2.3, 6), -0.4, 0.02, root, lower_m)
    lip.rotation_euler = (math.pi / 2, 0, 0)
    lip.location = (0, -85.0 * MM, -15.0 * MM)
    wedge = math.atan(22.0 / 170.0)
    back = empty('rd_back', root)  # frame of the sloped back face
    back.rotation_euler = (math.pi - wedge, 0, 0)

    def by(ry):  # back-frame y of a position along the reader's length
        return -ry / cos(wedge)

    back.location = (0, 0, reader_zb(0) * MM)
    for i in range(6):
        poly('rd_vent', capsule_pts((-14, by(66 - i * 3.4)), (14, by(66 - i * 3.4)), 1.3), back, slot_m, z=0.03)
    for sx in (-1, 1):
        for y in (-70, 70):
            lathe('rd_screw', [(0, 0), (2.1, 0), (2.1, 0.25), (1.6, 0.5), (0, 0.5)], back, screw_m, 20, loc=(sx * 30, y, 0))
    # mount plate, hinge and stand
    prism('rd_mount', rrect(46, 58, 7, 8, 0, -8), -0.2, 5.0, back, metal_m, bevel=1.2, segs=3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            lathe('rd_mscrew', [(0, 5.0), (1.9, 5.0), (1.9, 5.3), (1.4, 5.55), (0, 5.55)], back, screw_m, 20, loc=(sx * 16, -8 + sy * 22, 0))
    hinge = lathe('rd_hinge', [(0, -21), (7.2, -21), (7.8, -20.2), (7.8, 20.2), (7.2, 21), (0, 21)], back, metal_m, 40, loc=(0, -8, 11.0))
    hinge.rotation_euler = (0, math.pi / 2, 0)
    for sx in (-1, 1):
        cap = lathe('rd_hinge_cap', [(0, 0), (4.2, 0), (4.2, 0.6), (3.6, 1.1), (0, 1.1)], back, screw_m, 24, loc=(sx * 21, -8, 11.0))
        cap.rotation_euler = (0, sx * math.pi / 2, 0)

    for mat_ in (body_m, lower_m, gm, key_m, legend_m, sym_m, metal_m):
        add_ripple(mat_, ripple)

    # stand, in rig space: a weighted puck and a neck up to the hinge
    bpy.context.view_layer.update()
    hinge_w = rig.matrix_world.inverted() @ hinge.matrix_world.translation
    base_c = Vector((0, hinge_w.y / MM - 14.0, 0))
    lathe('st_base', [(0, 0), (47, 0), (48.2, 1.0), (48.2, 2.4), (47.4, 3.0), (47.4, 8.5), (45.4, 11.2), (16, 12.6), (0, 12.6)], rig, metal_m, 96, loc=base_c)
    lathe('st_foot', [(0, 0.0), (47.6, 0.0), (48.6, 0.6), (48.6, 1.8), (47.6, 2.3), (0, 2.3)], rig, rubber_m, 96, loc=base_c + Vector((0, 0, -0.2)))
    lathe('st_collar', [(0, 12.0), (15, 12.0), (15, 15.0), (13.6, 16.4), (0, 16.4)], rig, screw_m, 48, loc=base_c)
    p0 = base_c + Vector((0, 0, 14.0))
    p1 = hinge_w / MM
    d = p1 - p0
    neck = prism('st_neck', rrect(26, 11, 5, 8), 0, d.length, rig, metal_m, bevel=0.8, segs=2)
    neck.location = p0 * MM
    neck.rotation_euler = d.to_track_quat('Z', 'X').to_euler()

    # cable from the back of the reader down to the counter and away to the cashier's side
    cab_m = pbr('cable', (0.006, 0.006, 0.007), 0.55, 0.0, x={'Sheen Weight': 0.2})
    bpy.context.view_layer.update()
    plug = (-24.0, by(52.0))
    start = rig.matrix_world.inverted() @ (back.matrix_world @ Vector((plug[0] * MM, plug[1] * MM, 0.0)))
    nrm = (rig.matrix_world.inverted().to_3x3() @ (back.matrix_world.to_3x3() @ Vector((0, 0, 1)))).normalized()
    s = start / MM
    pts = [s, s + nrm * 24, Vector((-23, s.y + 42, 16.0)), Vector((-20, s.y + 74, 2.4)), Vector((-8, 215, 2.4)), Vector((14, 320, 2.4)), Vector((40, 440, 2.4))]
    cu = bpy.data.curves.new('cable', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 2.3 * MM
    cu.bevel_resolution = 4
    cu.resolution_u = 16
    sp = cu.splines.new('NURBS')
    sp.points.add(len(pts) - 1)
    for p, v in zip(sp.points, pts):
        p.co = (v.x * MM, v.y * MM, v.z * MM, 1)
    sp.use_endpoint_u = True
    sp.order_u = 4
    cable = link(bpy.data.objects.new('cable', cu), rig)
    cu.materials.append(cab_m)
    lathe('rd_plug', [(0, -1), (4.2, -1), (4.6, 0), (4.6, 9), (3.0, 12), (0, 12)], back, rubber_m, 24, loc=(plug[0], plug[1], 0))

    # green light of the approved screen, to spill on the phone and the counter
    ld = Glow('spill', root, (SCREEN_C[0], SCREEN_C[1] - 2, 16), 9.0, GREEN)

    # and a soft pool of the same light on the counter in front of the reader
    pd = bpy.data.lights.new('spill_pool', 'SPOT')
    pd.color = GREEN
    pd.energy = 0.0
    pd.spot_size = radians(95)
    pd.spot_blend = 1.0
    pd.shadow_soft_size = 0.03
    pd.specular_factor = 0.25
    pool = link(bpy.data.objects.new('spill_pool', pd), rig)
    pool.location = (0, -0.035, 0.085)
    pool.visible_camera = False
    aim(pool, (0, -170, 0))

    return {
        'pool': pd,
        'root': root, 'glass': glass, 'ripple': ripple, 'flip': flip.outputs[0], 'strength': strength.outputs[0], 'tint': tint.outputs[0],
        'sym_e': sym_e, 'sym_c': sym_c, 'leds': leds, 'spill': ld,
        'screen_local': Vector((SCREEN_C[0] * MM, SCREEN_C[1] * MM, 0.32 * MM)),
        'symbol_local': Vector((SYMBOL_C[0] * MM, SYMBOL_C[1] * MM, 0.32 * MM)),
    }


def set_ripple(ng, i, radius_mm, strength):
    ng.nodes[f'R{i}'].outputs[0].default_value = radius_mm * MM
    ng.nodes[f'S{i}'].outputs[0].default_value = strength


def set_led(b, color, strength):
    b.inputs['Emission Color'].default_value = (*color, 1)
    b.inputs['Emission Strength'].default_value = strength


# ---------------------------------------------------------------------------------------------- set dressing

def wood_material():
    """Dark walnut with a satin lacquer."""
    m, nt, b, _ = new_mat('walnut')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.55, 13.0, 13.0)
    mp.inputs['Rotation'].default_value = (0, 0, radians(2.0))
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    big = nt.nodes.new('ShaderNodeTexNoise')
    big.inputs['Scale'].default_value = 3.0
    big.inputs['Detail'].default_value = 4
    big.inputs['Distortion'].default_value = 0.6
    nt.links.new(mp.outputs['Vector'], big.inputs['Vector'])
    warp = nt.nodes.new('ShaderNodeVectorMath')
    warp.operation = 'ADD'
    nt.links.new(mp.outputs['Vector'], warp.inputs[0])
    nt.links.new(scale_col(nt, big.outputs['Color'], 0.55), warp.inputs[1])
    wave = nt.nodes.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'Y'
    wave.inputs['Scale'].default_value = 7.0
    wave.inputs['Distortion'].default_value = 2.6
    wave.inputs['Detail'].default_value = 3.0
    wave.inputs['Detail Scale'].default_value = 1.6
    nt.links.new(warp.outputs['Vector'], wave.inputs['Vector'])
    fine = nt.nodes.new('ShaderNodeTexNoise')
    fine.inputs['Scale'].default_value = 90.0
    fine.inputs['Detail'].default_value = 6
    fine.inputs['Roughness'].default_value = 0.7
    nt.links.new(mp.outputs['Vector'], fine.inputs['Vector'])
    mixf = nt.nodes.new('ShaderNodeMix')
    mixf.inputs['Factor'].default_value = 0.35
    nt.links.new(wave.outputs['Fac'] if 'Fac' in wave.outputs else wave.outputs[1], mixf.inputs['A'])
    nt.links.new(fine.outputs[0], mixf.inputs['B'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    el = cr.color_ramp.elements
    el[0].position, el[0].color = 0.15, (0.011, 0.0058, 0.0031, 1)
    el[1].position, el[1].color = 0.9, (0.038, 0.019, 0.009, 1)
    mid = el.new(0.5)
    mid.color = (0.021, 0.0105, 0.0052, 1)
    nt.links.new(mixf.outputs[0], cr.inputs['Factor'] if 'Factor' in cr.inputs else cr.inputs[0])
    nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = 0.20
    mr.inputs['To Max'].default_value = 0.34
    nt.links.new(fine.outputs[0], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    b.inputs['Coat Weight'].default_value = 0.55
    b.inputs['Coat Roughness'].default_value = 0.13
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.12
    bump.inputs['Distance'].default_value = 0.0002
    nt.links.new(mixf.outputs[0], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def build_counter(y_near=-500.0, y_far=400.0):
    """Counter top, 2.6 m long, from y_near (customer's edge) to y_far (cashier's edge), mm."""
    o = prism('counter', rrect(2600, y_far - y_near, 8, 6), -45, 0, None, wood_material(), bevel=5, segs=4)
    o.location = (0, (y_near + y_far) / 2 * MM, 0)
    return o


def build_cup(loc_mm, rot=0.0):
    root = empty('cup')
    root.location = Vector(loc_mm) * MM
    root.rotation_euler = (0, 0, radians(rot))
    paper = pbr('cup_paper', (0.62, 0.60, 0.56), 0.62, 0.0, micro=0.06, micro_scale=900)
    lid_m = pbr('cup_lid', (0.012, 0.012, 0.014), 0.33, 0.0, x={'Coat Weight': 0.3, 'Coat Roughness': 0.2}, micro=0.05)
    sleeve, nt, b, _ = new_mat('cup_sleeve')
    b.inputs['Base Color'].default_value = (0.20, 0.115, 0.055, 1)
    b.inputs['Roughness'].default_value = 0.8
    tc = nt.nodes.new('ShaderNodeTexCoord')
    wv = nt.nodes.new('ShaderNodeTexWave')
    wv.inputs['Scale'].default_value = 260
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.5
    bump.inputs['Distance'].default_value = 0.0004
    nt.links.new(tc.outputs['UV'], wv.inputs['Vector'])
    nt.links.new(wv.outputs[1], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    rb, rt, hh = 29.0, 41.5, 110.0

    def rad(z):
        return rb + (rt - rb) * z / hh

    lathe('cup_body', [(0, 2.5), (rb - 1.5, 2.5), (rb - 1.5, 0.0), (rb, 0.0), (rad(40), 40), (rt, hh), (rt + 1.4, hh + 0.6), (rt + 1.4, hh + 1.8), (rt, hh + 2.2), (0, hh + 2.2)], root, paper, 72)
    s = lathe('cup_sleeve', [(rad(34) + 0.2, 34), (rad(34) + 1.1, 34.4), (rad(80) + 1.1, 79.6), (rad(80) + 0.2, 80)], root, sleeve, 72)
    # u around, v up, so the sleeve's ribs run vertically
    uv = s.data.uv_layers.new(name='UVMap')
    for lp in s.data.loops:
        co = s.data.vertices[lp.vertex_index].co
        uv.data[lp.index].uv = (math.atan2(co.y, co.x) / (2 * math.pi) + 0.5, 0.0)
    r1 = rt + 2.4
    lathe('cup_lid', [(r1, hh - 2.5), (r1 + 0.6, hh - 2.0), (r1 + 0.6, hh + 2.6), (r1 - 0.4, hh + 3.6), (r1 - 3.0, hh + 4.0), (r1 - 4.2, hh + 9.6), (r1 - 5.6, hh + 10.8), (r1 - 8.5, hh + 10.8), (r1 - 9.6, hh + 9.4), (r1 - 11.0, hh + 8.2), (0, hh + 8.2)], root, lid_m, 72)
    poly('cup_sip', rrect(11, 4.4, 2.2, 6, 0, -(r1 - 7.0)), root, pbr('sip', (0.001, 0.001, 0.001), 0.5), z=hh + 10.86)
    return root


def build_jar(loc_mm):
    """Sugar pourer: ribbed glass, sugar inside, a steel cap with a spout."""
    root = empty('jar')
    root.location = Vector(loc_mm) * MM
    glass = pbr('jar_glass', (0.016, 0.014, 0.012), 0.05, 0.0, x={'Coat Weight': 1.0, 'Coat Roughness': 0.03}, micro=0.02)  # smoked glass, kept opaque so it stays clean when far out of focus
    sugar = pbr('sugar', (0.80, 0.78, 0.74), 0.85, 0.0, x={'Subsurface Weight': 0.0}, micro=0.1, micro_scale=3000)
    steel = pbr('jar_steel', (0.62, 0.62, 0.64), 0.16, 1.0, micro=0.05, micro_scale=500, stretch=(1, 1, 0.05))
    R, Hh = 31.0, 104.0
    lathe('jar_glass', [(0, 0), (R - 2, 0), (R, 2), (R, Hh - 10), (R - 4, Hh - 4), (R - 4, Hh), (R - 6.2, Hh), (R - 6.2, Hh - 5), (R - 2.4, Hh - 11), (R - 2.4, 7), (R - 4, 5.5), (0, 5.5)], root, glass, 64)
    lathe('jar_sugar', [(0, 5.6), (R - 4.2, 5.6), (R - 2.6, 7.2), (R - 2.6, 66), (R - 8, 68.5), (0, 70)], root, sugar, 48)
    lathe('jar_cap', [(R - 3.2, Hh - 4), (R - 2.6, Hh - 3.4), (R - 2.6, Hh + 3), (R - 4, Hh + 5), (9, Hh + 24), (7.5, Hh + 26.5), (5.0, Hh + 27), (0, Hh + 27)], root, steel, 64)
    return root


def build_bokeh(center_az, spread=55.0, count=230, seed=11):
    """A field of emissive spheres far behind the subject, in a sector around a world azimuth (degrees, 0 = -y).
    Far out of focus they become large discs of light. They light nothing: camera and reflections only."""
    rnd = random.Random(seed)
    root = empty('bokeh')
    palette = [
        (lin('#F5B437'), 3), (lin('#FF9A3D'), 3), (lin('#FFD9A0'), 2), (lin('#FF7A2E'), 2), (lin('#FFC670'), 2),
        (lin('#E8552E'), 1), (lin('#4C8DFF'), 1), (lin('#FFF1D6'), 1),
    ]
    mats = []
    for ci, (col, wgt) in enumerate(palette):
        for si, st in enumerate((1.1, 2.6, 6.0, 14.0)):
            m, _ = emit_mat(f'bokeh_{ci}_{si}', col, st, sampled=False)
            mats.append((m, wgt * (5, 4, 2, 0.7)[si]))
    me = lathe('bokeh_ball', [(0, -1000), (707, -707), (1000, 0), (707, 707), (0, 1000)], None, None, 12).data
    bpy.data.objects.remove(bpy.data.objects['bokeh_ball'])
    total = sum(w for _, w in mats)
    meshes = {}
    for i in range(count):
        a = radians(center_az + rnd.uniform(-spread, spread))
        r = rnd.uniform(3.0, 5.5)
        z = rnd.uniform(-2.6, 0.9)
        x = rnd.uniform(0, total)
        for m, w in mats:
            x -= w
            if x <= 0:
                break
        if m.name not in meshes:
            meshes[m.name] = me.copy()
            meshes[m.name].materials.append(m)
        o = bpy.data.objects.new('bokeh', meshes[m.name])
        link(o, root)
        o.location = (r * sin(a), -r * cos(a), z)
        o.scale = (rnd.uniform(0.022, 0.075),) * 3
        o.visible_diffuse = False
        o.visible_shadow = False
        o.visible_transmission = True
        o.visible_glossy = True
    return root


def aim(o, target_mm):
    d = Vector(target_mm) * MM - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def build_lights(view_az, counter=None, no_rim=()):
    """Warm soft key from the upper left of the view, cool blue rim from behind right, a thin strip overhead."""
    rigl = empty('lights')
    rigl.rotation_euler = (0, 0, radians(view_az))

    def area(name, loc, target, size, size_y, color, energy, spread=180.0):
        d = bpy.data.lights.new(name, 'AREA')
        d.shape = 'RECTANGLE'
        d.size, d.size_y = size, size_y
        d.color = color
        d.energy = energy
        d.spread = radians(spread)
        o = link(bpy.data.objects.new(name, d), rigl)
        o.location = Vector(loc) * MM
        o.visible_camera = False
        aim(o, target)
        return d

    out = {
        'rig': rigl,
        'key': area('key', (-520, -420, 560), (0, 10, 100), 0.55, 0.55, (1.0, 0.84, 0.68), 5.0),
        'rim': area('rim', (430, 520, 330), (0, 0, 120), 0.22, 0.6, BLUE, 9.0),
        'strip': area('strip', (60, 260, 620), (0, 20, 100), 1.3, 0.07, (1.0, 0.9, 0.78), 2.0),
        'fill': area('fill', (500, -500, 200), (0, 0, 100), 0.5, 0.5, (0.5, 0.62, 1.0), 0.3),
        'under': area('under', (-260, -420, 25), (0, -20, 195), 0.5, 0.25, (1.0, 0.8, 0.62), 3.2),
    }
    # a warm pool on the counter, like a pendant lamp over it
    pd = bpy.data.lights.new('pendant', 'SPOT')
    pd.color = (1.0, 0.78, 0.55)
    pd.energy = 40.0
    pd.spot_size = radians(52)
    pd.spot_blend = 1.0
    pd.shadow_soft_size = 0.06
    pd.specular_factor = 0.4
    po = link(bpy.data.objects.new('pendant', pd), rigl)
    po.location = (-0.10, -0.06, 1.05)
    po.visible_camera = False
    aim(po, (-20, -40, 0))
    out['pendant'] = pd
    if counter is not None:
        # the rim and the strip must not mirror themselves in the counter top
        coll = bpy.data.collections.new('no_counter')
        for o in [counter] + [c for r in no_rim for c in ([r] if r.type == 'MESH' else r.children_recursive)]:
            coll.objects.link(o)
        for co in coll.collection_objects:
            co.light_linking.link_state = 'EXCLUDE'
        for nm in ('rim', 'strip'):
            bpy.data.objects[nm].light_linking.receiver_collection = coll
    return out


def build_energy(rig, n_rings=2):
    """Thin rings of light (each with its own emission) and the point light that pulses with them."""
    rings = []
    for k in range(n_rings):
        m, e = emit_mat(f'gap_ring{k}', AMBER, 0.0)
        cu = bpy.data.curves.new(f'gap_ring{k}', 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = 0.6 * MM
        cu.bevel_resolution = 3
        sp = cu.splines.new('POLY')
        n = 128
        sp.points.add(n - 1)
        for i, p in enumerate(sp.points):
            p.co = (cos(2 * math.pi * i / n), sin(2 * math.pi * i / n), 0, 1)
        sp.use_cyclic_u = True
        cu.materials.append(m)
        o = link(bpy.data.objects.new(f'gap_ring{k}', cu), rig)
        o.scale = (0.0001,) * 3
        rings.append((o, e))
    ld = Glow('gap_light', rig, (0, 0, 0), 5.0, AMBER)
    light = ld.obj
    return {'rings': rings, 'light': ld, 'light_obj': light}


def set_ring(o, radius_mm, tube_mm=0.6):
    """Radius of a ring of light with a constant tube thickness; a radius under 0.1 mm leaves no geometry at all."""
    r = max(radius_mm, 0.01) * MM
    o.scale = (r, r, r)
    o.data.bevel_depth = tube_mm * MM / r if radius_mm >= 0.1 else 0.0


# ---------------------------------------------------------------------------------------------- camera, render

def build_camera(lens=65.0, fstop=4.0):
    cd = bpy.data.cameras.new('cam')
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.clip_start = 0.02
    cd.clip_end = 60.0
    cd.shift_y = -(H / 2 - STAGE_CY) / H  # the look-at point lands on the centre of the stage
    cam = link(bpy.data.objects.new('cam', cd))
    cam.rotation_mode = 'QUATERNION'
    focus = empty('focus')
    cd.dof.use_dof = True
    cd.dof.focus_object = focus
    cd.dof.aperture_fstop = fstop
    cd.dof.aperture_blades = 0
    bpy.context.scene.camera = cam
    return cam, focus


def orbit(target_mm, az, el, dist_mm):
    """Camera position (m) on a sphere around a target. az 0 = on the customer's side (-y), positive toward +x."""
    t = Vector(target_mm) * MM
    return t + dist_mm * MM * Vector((sin(radians(az)) * cos(radians(el)), -cos(radians(az)) * cos(radians(el)), sin(radians(el))))


def bake(obj, frames, fn):
    """Key an object's world transform on every frame. fn(f) -> Matrix (4x4) or (location, quaternion)."""
    prev = None
    for f in frames:
        v = fn(f)
        if isinstance(v, Matrix):
            loc, q, _ = v.decompose()
        else:
            loc, q = v
        if prev is not None and prev.dot(q) < 0:
            q = -q
        prev = q.copy()
        obj.location = loc
        obj.keyframe_insert('location', frame=f)
        if obj.rotation_mode == 'QUATERNION':
            obj.rotation_quaternion = q
            obj.keyframe_insert('rotation_quaternion', frame=f)


def look(pos, target):
    return pos, (target - pos).to_track_quat('-Z', 'Y')


def setup_render(scale=100, samples=64):
    sc = bpy.context.scene
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, scale
    r.use_motion_blur = True
    r.motion_blur_shutter = 0.5
    r.use_persistent_data = True
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.compression = 15
    r.film_transparent = False
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.view_settings.exposure = 0.0
    c = sc.cycles
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.05
    c.adaptive_min_samples = 12
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_use_gpu = True
    c.denoising_quality = 'BALANCED'
    c.max_bounces = 6
    c.diffuse_bounces = 2
    c.glossy_bounces = 4
    c.transmission_bounces = 6
    c.volume_bounces = 0
    c.transparent_max_bounces = 6
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_indirect = 6.0
    c.sample_clamp_direct = 0.0
    c.blur_glossy = 0.6
    return sc


def build_compositor(bloom=0.55):
    """Bloom on the lights, a lift to the reel's background colour, and a falloff to that colour at the top and bottom."""
    sc = bpy.context.scene
    ng = bpy.data.node_groups.new('DevComp', 'CompositorNodeTree')
    ng.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    out = ng.nodes.new('NodeGroupOutput')
    rl = ng.nodes.new('CompositorNodeRLayers')
    rl.scene = sc
    gl = ng.nodes.new('CompositorNodeGlare')
    gl.inputs['Type'].default_value = 'Bloom'
    gl.inputs['Quality'].default_value = 'High'
    gl.inputs['Threshold'].default_value = 1.2
    gl.inputs['Smoothness'].default_value = 0.6
    gl.inputs['Strength'].default_value = bloom
    gl.inputs['Saturation'].default_value = 1.0
    gl.inputs['Size'].default_value = 0.6
    ng.links.new(rl.outputs['Image'], gl.inputs['Image'])
    co = ng.nodes.new('CompositorNodeImageCoordinates')
    ng.links.new(rl.outputs['Image'], co.inputs['Image'])
    sep = ng.nodes.new('ShaderNodeSeparateXYZ')
    ng.links.new(co.outputs['Normalized'], sep.inputs[0])

    def fade(sock, a, b, lo):
        n = ng.nodes.new('ShaderNodeMapRange')
        n.interpolation_type = 'SMOOTHSTEP'
        n.inputs['From Min'].default_value = a
        n.inputs['From Max'].default_value = b
        n.inputs['To Min'].default_value = lo
        n.inputs['To Max'].default_value = 1.0
        ng.links.new(sock, n.inputs['Value'])
        return n.outputs['Result']

    def mul(a, b):
        n = ng.nodes.new('ShaderNodeMath')
        n.operation = 'MULTIPLY'
        ng.links.new(a, n.inputs[0])
        ng.links.new(b, n.inputs[1])
        return n.outputs[0]

    y, x = sep.outputs['Y'], sep.outputs['X']
    # y runs up from the bottom: the stage is 0.323..0.828
    mask = mul(mul(fade(y, 0.0, 0.36, 0.06), fade(y, 1.0, 0.80, 0.10)), mul(fade(x, -0.05, 0.2, 0.45), fade(x, 1.05, 0.8, 0.45)))
    _, _, ma, mb, mo = mix_rgba(ng, 'MULTIPLY')
    ng.links.new(gl.outputs['Image'], ma)
    ng.links.new(mask, mb)
    _, _, la, lb, lo = mix_rgba(ng, 'ADD')
    lb.default_value = (*BG_LIN, 1)
    ng.links.new(mo, la)
    ng.links.new(lo, out.inputs['Image'])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True
    sc.render.compositor_device = 'GPU'
    return gl


def parse_args(shot, nframes):
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    p = argparse.ArgumentParser(prog=shot)
    p.add_argument('--frames', nargs=2, type=int, default=None, help='first and last frame, inclusive, shot-local')
    p.add_argument('--scale', type=int, default=100, choices=(25, 50, 100))
    p.add_argument('--out', default=os.path.join(STUDIO, 'out', 'blender', shot))
    p.add_argument('--still', type=int, nargs='+', default=None, help='render only these frames, as stills')
    p.add_argument('--samples', type=int, default=40)
    p.add_argument('--encode', action='store_true', help='encode the frames in --out to the shot mp4 when done')
    p.add_argument('--markers-only', action='store_true')
    a = p.parse_args(argv)
    a.shot, a.nframes = shot, nframes
    return a


def write_markers(shot, nframes, points):
    """points: name -> function() returning a world position (m), evaluated on every frame."""
    sc = bpy.context.scene
    cam = sc.camera
    sc.render.resolution_percentage = 100
    tracks = {k: [] for k in points}
    for f in range(nframes):
        sc.frame_set(f)
        for k, fn in points.items():
            v = world_to_camera_view(sc, cam, fn())
            x, y = v.x * W, (1 - v.y) * H
            vis = 1 if (v.z > 0 and 0 <= x <= W and 0 <= y <= H) else 0
            tracks[k].append([round(x, 1), round(y, 1), vis])
    path = os.path.join(STUDIO, 'src', 'reels', 'tap-to-pay', 'shots', f'{shot}.markers.json')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as fh:
        json.dump({'fps': FPS, 'frames': nframes, 'markers': tracks}, fh, separators=(',', ':'))
    return tracks


def frame_is_empty(path):
    """True if a saved frame is one flat colour, which is what Cycles writes after the GPU has run out of memory."""
    import numpy as np
    img = bpy.data.images.load(path, check_existing=False)
    px = np.empty(img.size[0] * img.size[1] * img.channels, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return float(px.reshape(-1, 4)[::7, :3].std()) < 0.01


def render_shot(args, apply, points, shutter=None):
    """Write the markers, then render the asked frames (skipping ones already on disk). apply(f) sets everything
    that is not a baked transform. shutter(f) optionally gives the motion blur shutter for a frame."""
    sc = bpy.context.scene
    tracks = write_markers(args.shot, args.nframes, points)
    for k, tr in tracks.items():
        print(f'[markers] {k}: f0 {tr[0]}  mid {tr[len(tr) // 2]}  last {tr[-1]}')
    if args.markers_only:
        return
    sc.render.resolution_percentage = args.scale
    os.makedirs(args.out, exist_ok=True)
    if args.still is not None:
        todo = [(f, os.path.join(args.out, f'still_{f:04d}_s{args.scale}.png')) for f in args.still]
    else:
        a, b = args.frames or (0, args.nframes - 1)
        todo = [(f, os.path.join(args.out, f'f_{f:04d}.png')) for f in range(a, b + 1)]
        todo = [(f, p) for f, p in todo if not os.path.exists(p)]
    t0 = time.time()
    for i, (f, path) in enumerate(todo):
        t1 = time.time()
        sc.frame_set(f)
        apply(f)
        sc.render.motion_blur_shutter = shutter(f) if shutter else 0.5
        sc.render.filepath = path
        # The GPU is shared. After an out-of-memory error Cycles keeps handing back empty frames, so a failed or
        # empty frame is thrown away and the process exits; run the same command again and it carries on from there.
        try:
            bpy.ops.render.render(write_still=True)
            ok = not frame_is_empty(path)
        except RuntimeError as err:
            print(f'[render] frame {f} failed: {str(err)[:90]!r}', flush=True)
            ok = False
        if not ok:
            if os.path.exists(path):
                os.remove(path)
            print(f'[render] {args.shot} stopped at frame {f}; run again to resume', flush=True)
            sys.stdout.flush()
            os._exit(3)
        print(f'[render] {args.shot} frame {f} ({i + 1}/{len(todo)}) {time.time() - t1:.1f}s  total {time.time() - t0:.0f}s', flush=True)
    if args.encode and args.still is None:
        encode(args.shot, args.out, args.nframes)


def encode(shot, frames_dir, nframes):
    missing = [f for f in range(nframes) if not os.path.exists(os.path.join(frames_dir, f'f_{f:04d}.png'))]
    if missing:
        print(f'[encode] {len(missing)} frames missing, not encoding: {missing[:10]}')
        return
    dst = os.path.join(STUDIO, 'public', 'tap-to-pay', 'shots', f'{shot}.mp4')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', os.path.join(frames_dir, 'f_%04d.png'), '-frames:v', str(nframes),
                    '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', '-g', '15', '-movflags', '+faststart', '-an', dst], check=True)
    print('[encode] wrote', dst)
