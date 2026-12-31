"""Shared sets and helpers for the three "bank" shots of the tap-to-pay reel: chain, check, hold.

Sets (all procedural, no assets):
  build_diorama()  a miniature night city on a dark board: cafe, store's bank, card network hub, your bank,
                   linked by a glowing fibre line.
  build_vault()    the inside of the classical bank: antechamber, round vault door, safe-deposit room and its props.
  build_reader()   the payment reader on the cafe counter (shared spec of the reel).
  build_drawer()   the cafe's cash drawer.
Helpers: a mesh builder with bevels, materials, per-frame baking of Python functions to keyframes (so motion blur
works), a compositor (bloom and calm dark top/bottom zones), and the Shot driver (arguments, segments, markers,
resumable rendering, encoding).

Units are metres. The city and the vault are built at model scale (a hero building is about 0.2 m wide) and shot
like a miniature: long-ish lens, wide aperture.
"""
import argparse
import json
import math
import os
import random
import subprocess
import sys
import time

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
STUDIO = os.path.join(REPO, 'studio')
FONT_SANS = '/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf'
FONT_MONO = '/System/Library/Fonts/SFNSMono.ttf'
FONT_HELV = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
W, H, FPS = 1080, 1920, 30
PI = math.pi


# ---------------------------------------------------------------- colour

def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def col(hexs, a=1.0):
    """'#RRGGBB' (sRGB) to a scene-linear RGBA tuple."""
    h = hexs.lstrip('#')
    return (_lin(int(h[0:2], 16) / 255), _lin(int(h[2:4], 16) / 255), _lin(int(h[4:6], 16) / 255), a)


AMBER = col('#F5B437')
BLUE = col('#4C8DFF')
GREEN = col('#3DDC84')
RED = col('#FF5A4F')
WARM = col('#FFB866')
WARMWHITE = col('#FFE9CF')
BG = col('#0B0B0E')


def mixc(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))


# ---------------------------------------------------------------- easing

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def smoother(x):
    x = clamp(x)
    return x * x * x * (x * (x * 6 - 15) + 10)


def ramp(f, a, b):
    """0 to 1 between frames a and b, clamped, linear."""
    return clamp((f - a) / float(b - a)) if b != a else (1.0 if f >= a else 0.0)


def ease(f, a, b):
    return smooth(ramp(f, a, b))


def ease_out(f, a, b, p=3):
    return 1 - (1 - ramp(f, a, b)) ** p


def ease_in(f, a, b, p=3):
    return ramp(f, a, b) ** p


def lerp(a, b, t):
    return a + (b - a) * t


def vlerp(a, b, t):
    return Vector(a) + (Vector(b) - Vector(a)) * t


def flare(f, hit, rise=2.0, decay=16.0, sustain=0.0):
    """A flash that starts just before frame `hit`, peaks on it, then decays to `sustain`."""
    if f < hit - rise:
        return 0.0
    if f < hit:
        return smooth((f - (hit - rise)) / rise)
    return sustain + (1 - sustain) * math.exp(-(f - hit) / decay)


def spring(f, start, freq=0.9, damp=5.0):
    """0 to 1 with a small overshoot, starting at frame `start`."""
    if f <= start:
        return 0.0
    t = (f - start) / FPS
    return 1 - math.exp(-damp * t) * math.cos(2 * PI * freq * t)


def spline(keys):
    """keys: [(frame, value)] with scalar or 3-vector values. Returns fn(frame): a smooth (Catmull-Rom style,
    C1) curve through the keys, extrapolated flat-velocity outside. Used for camera paths."""
    ks = sorted(keys, key=lambda k: k[0])
    ts = [float(k[0]) for k in ks]
    vs = [Vector(k[1]) if hasattr(k[1], '__len__') else Vector((k[1], 0, 0)) for k in ks]
    scalar = not hasattr(ks[0][1], '__len__')
    n = len(ks)
    tang = []
    for i in range(n):
        if i == 0:
            m = (vs[1] - vs[0]) / (ts[1] - ts[0])
        elif i == n - 1:
            m = (vs[-1] - vs[-2]) / (ts[-1] - ts[-2])
        else:
            m = (vs[i + 1] - vs[i - 1]) / (ts[i + 1] - ts[i - 1])
        tang.append(m)

    def fn(f):
        if f <= ts[0]:
            v = vs[0] + tang[0] * (f - ts[0])
        elif f >= ts[-1]:
            v = vs[-1] + tang[-1] * (f - ts[-1])
        else:
            i = max(j for j in range(n - 1) if ts[j] <= f)
            h = ts[i + 1] - ts[i]
            u = (f - ts[i]) / h
            h00, h10 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u
            h01, h11 = -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
            v = vs[i] * h00 + tang[i] * (h10 * h) + vs[i + 1] * h01 + tang[i + 1] * (h11 * h)
        return v.x if scalar else v
    return fn


# ---------------------------------------------------------------- scene basics

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.frame_start, sc.frame_end = 0, 400
    w = bpy.data.worlds.new('World')
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.012, 0.013, 0.018, 1)
    bg.inputs['Strength'].default_value = 0.35
    sc.world = w
    return sc


def coll(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def empty(name, c, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    o.empty_display_size = 0.01
    o.location = loc
    o.rotation_euler = rot
    c.objects.link(o)
    if parent:
        o.parent = parent
    return o


def look_quat(pos, target, roll=0.0):
    q = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y')
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    return q


def light(name, kind, c, loc, energy, color=(1, 1, 1), size=0.1, target=None, parent=None, shadow=True, spot=None,
          size_y=None, spread=None, rot=None, soft=None):
    d = bpy.data.lights.new(name, kind)
    d.energy = energy
    d.color = color[:3]
    d.use_shadow = shadow
    if kind == 'AREA':
        d.size = size
        d.shadow_filter_radius = 2.5
        if size_y:
            d.shape = 'RECTANGLE'
            d.size_y = size_y
        if spread is not None:
            d.spread = spread
    else:
        d.shadow_soft_size = size if soft is None else soft
    if kind == 'SPOT' and spot:
        d.spot_size, d.spot_blend = spot
    o = bpy.data.objects.new(name, d)
    o.location = loc
    if target is not None:
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = look_quat(loc, target)
    elif rot is not None:
        o.rotation_euler = rot
    c.objects.link(o)
    if parent:
        o.parent = parent
    return o


def camera(name, c, lens=50, clip=(0.01, 60)):
    d = bpy.data.cameras.new(name)
    d.lens = lens
    d.sensor_width = 36
    d.clip_start, d.clip_end = clip
    d.dof.use_dof = True
    d.dof.aperture_blades = 0
    o = bpy.data.objects.new(name, d)
    o.rotation_mode = 'QUATERNION'
    c.objects.link(o)
    return o


# ---------------------------------------------------------------- materials

def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


def pbr(name, color, rough=0.5, metal=0.0, vary=0.0, vary_scale=60.0, brushed=None, bump=0.0, bump_scale=200.0,
        **kw):
    """Principled material. `vary` adds micro-roughness noise, `brushed`=(x,y,z) stretches a fine noise into a
    brushed-metal bump along one axis. Extra keywords set Principled inputs by socket name with _ for spaces."""
    m, n, l = _new_mat(name)
    b = n['Principled BSDF']
    c = color if len(color) == 4 else (*color, 1)
    b.inputs['Base Color'].default_value = c
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    for k, v in kw.items():
        b.inputs[k.replace('_', ' ')].default_value = v
    if vary:
        tc = n.new('ShaderNodeTexCoord')
        nz = n.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = vary_scale
        nz.inputs['Detail'].default_value = 4
        mr = n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = 0.3
        mr.inputs['From Max'].default_value = 0.7
        mr.inputs['To Min'].default_value = max(0.0, rough - vary)
        mr.inputs['To Max'].default_value = min(1.0, rough + vary)
        l.new(tc.outputs['Object'], nz.inputs['Vector'])
        l.new(nz.outputs['Fac'], mr.inputs['Value'])
        l.new(mr.outputs['Result'], b.inputs['Roughness'])
    if brushed or bump:
        tc = n.new('ShaderNodeTexCoord')
        mp = n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = brushed if brushed else (1, 1, 1)
        nz = n.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = bump_scale
        nz.inputs['Detail'].default_value = 3
        bp = n.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump if bump else 0.12
        bp.inputs['Distance'].default_value = 0.0005
        l.new(tc.outputs['Object'], mp.inputs['Vector'])
        l.new(mp.outputs['Vector'], nz.inputs['Vector'])
        l.new(nz.outputs['Fac'], bp.inputs['Height'])
        l.new(bp.outputs['Normal'], b.inputs['Normal'])
        if brushed:
            b.inputs['Anisotropic'].default_value = 0.6
    return m


def glass(name, color=(1, 1, 1), rough=0.02, ior=1.5, thin=False):
    m, n, l = _new_mat(name)
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color[:3], 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['IOR'].default_value = ior
    b.inputs['Transmission Weight'].default_value = 1.0
    m.use_raytrace_refraction = True
    if thin:
        b.inputs['Thin Wall'].default_value = True
        m.thickness_mode = 'SLAB'
    try:
        m.use_transparent_shadow = True
    except Exception:
        pass
    return m


class Glow:
    """An emissive material whose brightness and colour are baked per frame:
    emission = mix(color, tint_color, tint) * strength * gain."""

    def __init__(self, name, color, strength=1.0, base=(0.01, 0.01, 0.012), rough=0.35, tint_color=AMBER,
                 metal=0.0):
        m, n, l = _new_mat(name)
        b = n['Principled BSDF']
        b.inputs['Base Color'].default_value = (*base[:3], 1)
        b.inputs['Roughness'].default_value = rough
        b.inputs['Metallic'].default_value = metal
        c0 = n.new('ShaderNodeRGB')
        c0.outputs[0].default_value = (*color[:3], 1)
        c1 = n.new('ShaderNodeRGB')
        c1.outputs[0].default_value = (*tint_color[:3], 1)
        t = n.new('ShaderNodeValue')
        t.outputs[0].default_value = 0.0
        g = n.new('ShaderNodeValue')
        g.outputs[0].default_value = 1.0
        mx = n.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        l.new(t.outputs[0], mx.inputs[0])
        l.new(c0.outputs[0], mx.inputs[6])
        l.new(c1.outputs[0], mx.inputs[7])
        mu = n.new('ShaderNodeMath')
        mu.operation = 'MULTIPLY'
        mu.inputs[1].default_value = strength
        l.new(g.outputs[0], mu.inputs[0])
        l.new(mx.outputs[2], b.inputs['Emission Color'])
        l.new(mu.outputs[0], b.inputs['Emission Strength'])
        self.mat, self.gain, self.tint, self.tint_color, self.color = m, g.outputs[0], t.outputs[0], c1.outputs[0], \
            c0.outputs[0]
        self.strength = mu.inputs[1]
        self.bsdf = b


class Windows:
    """Procedural lit windows for box buildings. Faces carry UVs measured in window cells (see MB.box(win=...));
    a share of the cells is lit, each with its own brightness. `gain`, `tint` are baked per frame for flares."""

    def __init__(self, name, wall, lit=WARM, alt=None, strength=4.0, share=0.5, seed=0.0, mu=0.2, mv=(0.25, 0.8),
                 glass_col=(0.012, 0.016, 0.024), wall_rough=0.75, tint_color=AMBER, metal=0.0):
        m, n, l = _new_mat(name)
        b = n['Principled BSDF']
        uv = n.new('ShaderNodeUVMap')

        def math1(op, a=None, bv=None):
            nd = n.new('ShaderNodeMath')
            nd.operation = op
            for i, v in enumerate((a, bv)):
                if v is None:
                    continue
                if isinstance(v, (int, float)):
                    nd.inputs[i].default_value = v
                else:
                    l.new(v, nd.inputs[i])
            return nd.outputs[0]

        fl = n.new('ShaderNodeVectorMath')
        fl.operation = 'FLOOR'
        l.new(uv.outputs[0], fl.inputs[0])
        ad = n.new('ShaderNodeVectorMath')
        ad.operation = 'ADD'
        ad.inputs[1].default_value = (seed, seed * 1.7, 0)
        l.new(fl.outputs[0], ad.inputs[0])
        wn = n.new('ShaderNodeTexWhiteNoise')
        wn.noise_dimensions = '2D'
        l.new(ad.outputs[0], wn.inputs['Vector'])
        sc = n.new('ShaderNodeSeparateColor')
        l.new(wn.outputs['Color'], sc.inputs[0])
        fr = n.new('ShaderNodeVectorMath')
        fr.operation = 'FRACTION'
        l.new(uv.outputs[0], fr.inputs[0])
        sx = n.new('ShaderNodeSeparateXYZ')
        l.new(fr.outputs[0], sx.inputs[0])
        su = n.new('ShaderNodeSeparateXYZ')
        l.new(uv.outputs[0], su.inputs[0])
        mask = math1('MULTIPLY', math1('GREATER_THAN', sx.outputs[0], mu), math1('LESS_THAN', sx.outputs[0], 1 - mu))
        mask = math1('MULTIPLY', mask, math1('MULTIPLY', math1('GREATER_THAN', sx.outputs[1], mv[0]),
                                             math1('LESS_THAN', sx.outputs[1], mv[1])))
        mask = math1('MULTIPLY', mask, math1('GREATER_THAN', su.outputs[0], -1.0))
        on = math1('GREATER_THAN', wn.outputs['Value'], 1 - share)
        bright = math1('ADD', math1('MULTIPLY', sc.outputs[0], 0.75), 0.25)
        g = n.new('ShaderNodeValue')
        g.outputs[0].default_value = 1.0
        t = n.new('ShaderNodeValue')
        t.outputs[0].default_value = 0.0
        allon = n.new('ShaderNodeValue')  # 0 = the lit share only, 1 = every window lit (flares)
        allon.outputs[0].default_value = 0.0
        on2 = math1('MAXIMUM', on, allon.outputs[0])
        e = math1('MULTIPLY', math1('MULTIPLY', mask, on2), math1('MULTIPLY', bright, strength))
        e = math1('MULTIPLY', e, g.outputs[0])
        c0 = n.new('ShaderNodeMix')
        c0.data_type = 'RGBA'
        c0.inputs[6].default_value = (*lit[:3], 1)
        c0.inputs[7].default_value = (*(alt or lit)[:3], 1)
        l.new(sc.outputs[1], c0.inputs[0])
        c1 = n.new('ShaderNodeRGB')
        c1.outputs[0].default_value = (*tint_color[:3], 1)
        c2 = n.new('ShaderNodeMix')
        c2.data_type = 'RGBA'
        l.new(t.outputs[0], c2.inputs[0])
        l.new(c0.outputs[2], c2.inputs[6])
        l.new(c1.outputs[0], c2.inputs[7])
        bc = n.new('ShaderNodeMix')
        bc.data_type = 'RGBA'
        bc.inputs[6].default_value = (*wall[:3], 1)
        bc.inputs[7].default_value = (*glass_col[:3], 1)
        l.new(mask, bc.inputs[0])
        l.new(bc.outputs[2], b.inputs['Base Color'])
        ro = n.new('ShaderNodeMapRange')
        ro.inputs['To Min'].default_value = wall_rough
        ro.inputs['To Max'].default_value = 0.08
        l.new(mask, ro.inputs['Value'])
        l.new(ro.outputs['Result'], b.inputs['Roughness'])
        b.inputs['Metallic'].default_value = metal
        l.new(c2.outputs[2], b.inputs['Emission Color'])
        l.new(e, b.inputs['Emission Strength'])
        self.mat, self.gain, self.tint, self.tint_color, self.allon = m, g.outputs[0], t.outputs[0], c1.outputs[0], \
            allon.outputs[0]


# ---------------------------------------------------------------- mesh builder

class MB:
    """Collects boxes, cylinders and friends into one mesh, then makes one object with a bevel on every edge."""

    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new('UVMap')
        self.mats = []
        self.k = 0

    def _mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def _faces(self, verts, mat, win=None, smooth_=True):
        faces = set()
        for v in verts:
            faces.update(v.link_faces)
        mi = self._mi(mat)
        for f in faces:
            f.material_index = mi
            f.smooth = smooth_
            f.normal_update()
            nrm = f.normal
            if win is None or abs(nrm.z) > 0.5:
                for lp in f.loops:
                    lp[self.uv].uv = (-5, -5)
            else:
                hdir = Vector((0, 0, 1)).cross(nrm).normalized()
                ds = [lp.vert.co.dot(hdir) for lp in f.loops]
                zs = [lp.vert.co.z for lp in f.loops]
                w, hh = max(ds) - min(ds), max(zs) - min(zs)
                nu, nv = max(1, round(w / win[0])), max(1, round(hh / win[1]))
                self.k += 1
                ou, ov = (self.k * 7) % 97, (self.k * 13) % 89
                for lp, d, z in zip(f.loops, ds, zs):
                    lp[self.uv].uv = ((d - min(ds)) / max(w, 1e-9) * nu + ou, (z - min(zs)) / max(hh, 1e-9) * nv + ov)
        return faces

    def box(self, size, loc, mat, rot=(0, 0, 0), win=None):
        """Box by centre."""
        M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*size, 1))
        r = bmesh.ops.create_cube(self.bm, size=1.0, matrix=M)
        return self._faces(r['verts'], mat, win)

    def bb(self, size, base, mat, rot=(0, 0, 0), win=None):
        """Box by the centre of its base."""
        return self.box(size, (base[0], base[1], base[2] + size[2] / 2), mat, rot, win)

    def cyl(self, r, h, base, mat, segs=20, rot=(0, 0, 0), r2=None, cap=True, centre=False):
        """Cylinder or cone. `base` is the centre of the bottom cap (before rot), or the centre if centre=True."""
        M = Matrix.Translation(base) @ Euler(rot).to_matrix().to_4x4()
        if not centre:
            M = M @ Matrix.Translation((0, 0, h / 2))
        r_ = bmesh.ops.create_cone(self.bm, cap_ends=cap, cap_tris=False, segments=segs, radius1=r,
                                   radius2=r if r2 is None else r2, depth=h, matrix=M)
        return self._faces(r_['verts'], mat)

    def sphere(self, r, loc, mat, sub=2, scale=(1, 1, 1), rot=(0, 0, 0)):
        M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1))
        r_ = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=r, matrix=M)
        return self._faces(r_['verts'], mat)

    def torus(self, R, r, loc, mat, rot=(0, 0, 0), seg=64, sub=10, arc=(0, 2 * PI)):
        M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
        full = abs(arc[1] - arc[0] - 2 * PI) < 1e-6
        n = seg if full else seg + 1
        rings = []
        for i in range(n):
            a = arc[0] + (arc[1] - arc[0]) * i / seg
            ring = []
            for j in range(sub):
                b = 2 * PI * j / sub
                p = Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
                ring.append(self.bm.verts.new(M @ p))
            rings.append(ring)
        verts = [v for ring in rings for v in ring]
        for i in range(seg if not full else n):
            a, b = rings[i], rings[(i + 1) % n]
            for j in range(sub):
                self.bm.faces.new((a[j], b[j], b[(j + 1) % sub], a[(j + 1) % sub]))
        if not full:
            self.bm.faces.new(rings[0])
            self.bm.faces.new(list(reversed(rings[-1])))
        return self._faces(verts, mat)

    def prism(self, pts, depth, loc, mat, rot=(0, 0, 0), smooth_=True):
        """Extrude a 2D polygon (in local XZ, counter-clockwise seen from -Y) along local +Y by `depth`, centred."""
        M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
        a = [self.bm.verts.new(M @ Vector((p[0], -depth / 2, p[1]))) for p in pts]
        b = [self.bm.verts.new(M @ Vector((p[0], depth / 2, p[1]))) for p in pts]
        n = len(pts)
        self.bm.faces.new(a)
        self.bm.faces.new(list(reversed(b)))
        for i in range(n):
            j = (i + 1) % n
            self.bm.faces.new((a[j], a[i], b[i], b[j]))
        return self._faces(a + b, mat, None, smooth_)

    def rbox(self, size, loc, mat, radius, rot=(0, 0, 0), segs=8):
        """Box with rounded vertical corners (rounded rectangle in XY, extruded in Z), by centre."""
        sx, sy, sz = size
        radius = min(radius, sx / 2 - 1e-6, sy / 2 - 1e-6)
        pts = []
        for cx, cy, a0 in ((sx / 2 - radius, sy / 2 - radius, 0), (-sx / 2 + radius, sy / 2 - radius, PI / 2),
                           (-sx / 2 + radius, -sy / 2 + radius, PI), (sx / 2 - radius, -sy / 2 + radius, 1.5 * PI)):
            for i in range(segs + 1):
                a = a0 + PI / 2 * i / segs
                pts.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
        M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
        a = [self.bm.verts.new(M @ Vector((p[0], p[1], -sz / 2))) for p in pts]
        b = [self.bm.verts.new(M @ Vector((p[0], p[1], sz / 2))) for p in pts]
        n = len(pts)
        self.bm.faces.new(list(reversed(a)))
        self.bm.faces.new(b)
        for i in range(n):
            j = (i + 1) % n
            self.bm.faces.new((a[i], a[j], b[j], b[i]))
        return self._faces(a + b, mat)

    def quad(self, pts, mat, uvs=None):
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self._mi(mat)
        f.smooth = True
        for lp, u in zip(f.loops, uvs or [(-5, -5)] * len(vs)):
            lp[self.uv].uv = u
        return f

    def lathe(self, profile, loc, mat, rot=(0, 0, 0), segs=48, closed=False):
        """Revolve a profile of (radius, height) points around local Z. Radius 0 closes the shape on the axis."""
        M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
        rings = []
        for r, z in profile:
            if r < 1e-9:
                rings.append([self.bm.verts.new(M @ Vector((0, 0, z)))])
            else:
                rings.append([self.bm.verts.new(M @ Vector((r * math.cos(2 * PI * i / segs), r * math.sin(2 * PI * i / segs), z)))
                              for i in range(segs)])
        pairs = list(zip(rings[:-1], rings[1:]))
        if closed:
            pairs.append((rings[-1], rings[0]))
        for a, b in pairs:
            if len(a) == 1 and len(b) == 1:
                continue
            for i in range(segs):
                j = (i + 1) % segs
                if len(a) == 1:
                    self.bm.faces.new((a[0], b[j], b[i]))
                elif len(b) == 1:
                    self.bm.faces.new((a[i], a[j], b[0]))
                else:
                    self.bm.faces.new((a[i], a[j], b[j], b[i]))
        verts = [v for ring in rings for v in ring]
        faces = self._faces(verts, mat)
        bmesh.ops.recalc_face_normals(self.bm, faces=list(faces))
        return faces

    @staticmethod
    def _rrect(sx, sy, radius, segs=8):
        radius = max(1e-5, min(radius, sx / 2 - 1e-6, sy / 2 - 1e-6))
        pts = []
        for cx, cy, a0 in ((sx / 2 - radius, sy / 2 - radius, 0), (-sx / 2 + radius, sy / 2 - radius, PI / 2),
                           (-sx / 2 + radius, -sy / 2 + radius, PI), (sx / 2 - radius, -sy / 2 + radius, 1.5 * PI)):
            for i in range(segs + 1):
                a = a0 + PI / 2 * i / segs
                pts.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
        return pts

    def rframe(self, size, radius, width, thick, loc, mat, rot=(0, 0, 0)):
        """A rounded-rectangle ring in local XY (outer size, bar width), `thick` along Z, by centre."""
        M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
        o = self._rrect(size[0], size[1], radius)
        i_ = self._rrect(size[0] - 2 * width, size[1] - 2 * width, max(1e-5, radius - width))
        n = len(o)
        vo0 = [self.bm.verts.new(M @ Vector((p[0], p[1], -thick / 2))) for p in o]
        vo1 = [self.bm.verts.new(M @ Vector((p[0], p[1], thick / 2))) for p in o]
        vi0 = [self.bm.verts.new(M @ Vector((p[0], p[1], -thick / 2))) for p in i_]
        vi1 = [self.bm.verts.new(M @ Vector((p[0], p[1], thick / 2))) for p in i_]
        for k in range(n):
            j = (k + 1) % n
            self.bm.faces.new((vo0[k], vo0[j], vo1[j], vo1[k]))
            self.bm.faces.new((vi0[j], vi0[k], vi1[k], vi1[j]))
            self.bm.faces.new((vo1[k], vo1[j], vi1[j], vi1[k]))
            self.bm.faces.new((vo0[j], vo0[k], vi0[k], vi0[j]))
        return self._faces(vo0 + vo1 + vi0 + vi1, mat)

    def plate_hole(self, w, h, r, thick, loc, mat, hole=(0.0, 0.0), segs=72):
        """A w x h wall plate in local XZ (thickness along Y, by centre) with a round hole of radius r at `hole`."""
        M = Matrix.Translation(loc)
        hx, hz = hole
        angs = [2 * PI * i / segs for i in range(segs)]
        for cx, cz in ((w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2), (w / 2, -h / 2)):
            angs.append(math.atan2(cz - hz, cx - hx) % (2 * PI))
        angs = sorted(set(round(a, 6) for a in angs))
        rings = {k: [] for k in ('i0', 'i1', 'o0', 'o1')}
        for a in angs:
            dx, dz = math.cos(a), math.sin(a)
            ts = []
            if abs(dx) > 1e-9:
                ts += [((w / 2) - hx) / dx, ((-w / 2) - hx) / dx]
            if abs(dz) > 1e-9:
                ts += [((h / 2) - hz) / dz, ((-h / 2) - hz) / dz]
            t = min(x for x in ts if x > 0)
            for key, rad, yy in (('i0', r, -thick / 2), ('i1', r, thick / 2), ('o0', t, -thick / 2), ('o1', t, thick / 2)):
                rings[key].append(self.bm.verts.new(M @ Vector((hx + dx * rad, yy, hz + dz * rad))))
        n = len(angs)
        for k in range(n):
            j = (k + 1) % n
            self.bm.faces.new((rings['i0'][k], rings['i0'][j], rings['o0'][j], rings['o0'][k]))
            self.bm.faces.new((rings['i1'][j], rings['i1'][k], rings['o1'][k], rings['o1'][j]))
            self.bm.faces.new((rings['i0'][j], rings['i0'][k], rings['i1'][k], rings['i1'][j]))
        verts = [v for ring in rings.values() for v in ring]
        faces = self._faces(verts, mat)
        bmesh.ops.recalc_face_normals(self.bm, faces=list(faces))
        return faces

    def obj(self, name, c, bevel=0.0008, segs=2, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, angle=38, wn=True):
        me = bpy.data.meshes.new(name)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        o = bpy.data.objects.new(name, me)
        o.location = loc
        o.rotation_euler = rot
        c.objects.link(o)
        if parent:
            o.parent = parent
        if bevel:
            bv = o.modifiers.new('Bevel', 'BEVEL')
            bv.width = bevel
            bv.segments = segs
            bv.limit_method = 'ANGLE'
            bv.angle_limit = math.radians(angle)
            bv.miter_outer = 'MITER_ARC'
        if wn:
            w = o.modifiers.new('WN', 'WEIGHTED_NORMAL')
            w.keep_sharp = True
        return o


def text(name, body, size, c, mat, loc=(0, 0, 0), rot=(0, 0, 0), font=FONT_SANS, extrude=0.0, align='CENTER',
         spacing=1.0, parent=None, bevel=0.0, bold=0.0):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.offset = bold
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.space_character = spacing
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    o.location = loc
    o.rotation_euler = rot
    c.objects.link(o)
    if parent:
        o.parent = parent
    return o


# ---------------------------------------------------------------- paths and ribbons

def fillet_path(pts, radii, step=0.003):
    """A 2D polyline with rounded corners, resampled about every `step`. Returns (points, cumulative lengths)."""
    P = [Vector(p) for p in pts]
    raw = [P[0]]
    for i in range(1, len(P) - 1):
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        a, b, c_ = P[i - 1], P[i], P[i + 1]
        d1, d2 = (a - b).normalized(), (c_ - b).normalized()
        ang = d1.angle(d2)
        if r <= 0 or ang > PI - 1e-3:
            raw.append(b)
            continue
        t = r / math.tan(ang / 2)
        p1, p2 = b + d1 * t, b + d2 * t
        centre = b + (d1 + d2).normalized() * (r / math.sin(ang / 2))
        a1 = math.atan2(p1.y - centre.y, p1.x - centre.x)
        a2 = math.atan2(p2.y - centre.y, p2.x - centre.x)
        da = (a2 - a1 + PI) % (2 * PI) - PI
        nseg = 12
        for k in range(nseg + 1):
            aa = a1 + da * k / nseg
            raw.append(centre + Vector((math.cos(aa), math.sin(aa))) * r)
    raw.append(P[-1])
    # resample
    out, cum = [raw[0].copy()], [0.0]
    carry = 0.0
    total = 0.0
    for i in range(1, len(raw)):
        seg = raw[i] - raw[i - 1]
        L = seg.length
        if L < 1e-9:
            continue
        d = step - carry
        while d <= L:
            out.append(raw[i - 1] + seg * (d / L))
            cum.append(total + d)
            d += step
        carry = L - (d - step)
        total += L
    if (out[-1] - raw[-1]).length > 1e-6:
        out.append(raw[-1].copy())
        cum.append(total)
    return out, cum


class Path:
    def __init__(self, pts, radii, step=0.003):
        self.p, self.s = fillet_path(pts, radii, step)
        self.length = self.s[-1]

    def at(self, s):
        """Point and unit tangent at arc length s."""
        s = clamp(s, 0, self.length)
        lo, hi = 0, len(self.s) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if self.s[mid] <= s:
                lo = mid
            else:
                hi = mid
        t = (s - self.s[lo]) / max(1e-9, self.s[hi] - self.s[lo])
        p = self.p[lo].lerp(self.p[hi], t)
        i0, i1 = max(0, lo - 2), min(len(self.p) - 1, hi + 2)
        tan = (self.p[i1] - self.p[i0]).normalized()
        return p, tan

    def nearest_s(self, pt):
        pt = Vector(pt)
        best = min(range(len(self.p)), key=lambda i: (self.p[i] - pt).length_squared)
        return self.s[best]

    def dist(self, pt):
        pt = Vector(pt)
        return min((q - pt).length for q in self.p[::3])

    def ribbon(self, mb, width, z, mat):
        """Flat strip along the path. UV.x is the arc-length fraction (0 at the start, 1 at the end)."""
        n = len(self.p)
        prev = None
        for i in range(n):
            a, b = self.p[max(0, i - 1)], self.p[min(n - 1, i + 1)]
            t = (b - a).normalized()
            nr = Vector((-t.y, t.x))
            l_ = Vector((*(self.p[i] + nr * width / 2), z))
            r_ = Vector((*(self.p[i] - nr * width / 2), z))
            u = self.s[i] / self.length
            if prev:
                mb.quad((prev[1], r_, l_, prev[0]), mat, ((prev[2], 0), (u, 0), (u, 1), (prev[2], 1)))
            prev = (l_, r_, u)


# ---------------------------------------------------------------- baking Python functions to keyframes

def _same(a, b):
    if isinstance(a, (int, float)):
        return abs(a - b) < 1e-9
    return all(abs(x - y) < 1e-9 for x, y in zip(a, b))


def bake(target, path, fn, f0, f1):
    """Keyframe target.path = fn(frame) on every frame f0..f1 (constant stretches get keys only at their ends)."""
    fr = list(range(f0, f1 + 1))
    vals = []
    for f in fr:
        v = fn(f)
        vals.append(tuple(v) if hasattr(v, '__len__') else float(v))
    for i, f in enumerate(fr):
        v = vals[i]
        if 0 < i < len(fr) - 1 and _same(vals[i - 1], v) and _same(vals[i + 1], v):
            continue
        setattr(target, path, v)
        target.keyframe_insert(path, frame=f)


def bake_sock(sock, fn, f0, f1):
    bake(sock, 'default_value', fn, f0, f1)


def bake_glow(g, f0, f1, gain=None, tint=None, tint_color=None):
    if gain:
        bake_sock(g.gain, gain, f0, f1)
    if tint:
        bake_sock(g.tint, tint, f0, f1)
    if tint_color:
        bake_sock(g.tint_color, lambda f: (*tint_color(f)[:3], 1), f0, f1)


def bake_xform(o, f0, f1, loc=None, rot=None, scale=None):
    """rot is an Euler tuple (XYZ) function."""
    if loc:
        bake(o, 'location', loc, f0, f1)
    if rot:
        bake(o, 'rotation_euler', rot, f0, f1)
    if scale:
        def sfn(f):
            v = scale(f)
            return (v, v, v) if isinstance(v, (int, float)) else v
        bake(o, 'scale', sfn, f0, f1)


def bake_cam(cam, fn, f0, f1):
    """fn(f) -> dict(pos, look, lens, fstop, focus[, roll, shift_y]). `focus` is a world point or a distance.
    Keys are written one frame beyond each end so the first and last frames keep their motion blur."""
    prev = None
    for f in range(f0 - 1, f1 + 2):
        d = fn(f)
        pos = Vector(d['pos'])
        q = look_quat(pos, d['look'], d.get('roll', 0.0))
        if prev is not None and prev.dot(q) < 0:
            q.negate()
        prev = q.copy()
        cam.location = pos
        cam.rotation_quaternion = q
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_quaternion', frame=f)
        cd = cam.data
        cd.lens = d.get('lens', 50)
        cd.keyframe_insert('lens', frame=f)
        fo = d.get('focus', d['look'])
        dist = fo if isinstance(fo, (int, float)) else max(0.02, (Vector(fo) - pos).dot((Vector(d['look']) - pos).normalized()))
        cd.dof.focus_distance = dist
        cd.dof.keyframe_insert('focus_distance', frame=f)
        cd.dof.aperture_fstop = d.get('fstop', 2.8)
        cd.dof.keyframe_insert('aperture_fstop', frame=f)
        cd.shift_y = -d.get('rise', 0.0) / H  # raise the picture by this many pixels (stage centre is above frame centre)
        cd.keyframe_insert('shift_y', frame=f)


# ---------------------------------------------------------------- render settings and compositor

def setup_render(sc, engine='eevee', scale=100, samples=None):
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, scale
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.compression = 15
    r.film_transparent = False
    r.use_motion_blur = True
    r.motion_blur_shutter = 0.5
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.view_settings.exposure = 0.0
    try:
        r.compositor_device = 'GPU'
    except Exception:
        pass
    if engine == 'cycles':
        r.engine = 'CYCLES'
        cp = bpy.context.preferences.addons['cycles'].preferences
        cp.compute_device_type = 'METAL'
        cp.get_devices()
        for d in cp.devices:
            d.use = d.type == 'METAL'
        cy = sc.cycles
        cy.device = 'GPU'
        cy.samples = samples or 64
        cy.use_adaptive_sampling = True
        cy.adaptive_threshold = 0.03
        cy.use_denoising = True
        cy.denoiser = 'OPENIMAGEDENOISE'
        try:
            cy.denoising_use_gpu = True
        except Exception:
            pass
        cy.max_bounces = 6
        cy.diffuse_bounces = 2
        cy.glossy_bounces = 4
        cy.transmission_bounces = 6
        cy.volume_bounces = 0
        cy.caustics_reflective = False
        cy.caustics_refractive = False
        cy.sample_clamp_indirect = 6.0
        r.use_persistent_data = True
    else:
        r.engine = 'BLENDER_EEVEE'
        ee = sc.eevee
        ee.taa_render_samples = samples or 32
        ee.use_raytracing = True
        ee.ray_tracing_method = 'SCREEN'
        o = ee.ray_tracing_options
        o.resolution_scale = '2'
        o.trace_max_roughness = 0.5
        o.screen_trace_quality = 0.5
        o.use_denoise = True
        ee.use_fast_gi = True
        ee.fast_gi_method = 'GLOBAL_ILLUMINATION'
        ee.fast_gi_distance = 0.0
        ee.use_shadows = True
        ee.shadow_ray_count = 3
        ee.shadow_step_count = 6
        ee.use_bokeh_jittered = True
        ee.bokeh_overblur = 8.0
        ee.bokeh_max_size = 160.0
        ee.motion_blur_steps = 1
        ee.motion_blur_max = 64
        ee.volumetric_tile_size = '4'
        ee.volumetric_samples = 64
        ee.use_volumetric_shadows = False
        ee.volumetric_end = 8.0


def compositor(sc, bloom=0.5, bloom_size=0.55, threshold=1.2, top=(0.79, 0.885), bottom=(0.34, 0.06),
               zone_dark=0.9, vignette=0.35):
    """Bloom, then a soft pull toward the reel's background colour in the caption strip (top) and the host area
    (bottom), then a light vignette. top/bottom are (start, full) in normalised image height (0 = bottom)."""
    ng = bpy.data.node_groups.new('BankComp', 'CompositorNodeTree')
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    n, l = ng.nodes, ng.links
    rl = n.new('CompositorNodeRLayers')
    gl = n.new('CompositorNodeGlare')
    gl.inputs['Type'].default_value = 'Bloom'
    gl.inputs['Quality'].default_value = 'High'
    gl.inputs['Threshold'].default_value = threshold
    gl.inputs['Smoothness'].default_value = 0.4
    gl.inputs['Strength'].default_value = bloom
    gl.inputs['Size'].default_value = bloom_size
    gl.inputs['Saturation'].default_value = 1.0
    l.new(rl.outputs['Image'], gl.inputs['Image'])
    ic = n.new('CompositorNodeImageCoordinates')
    l.new(rl.outputs['Image'], ic.inputs[0])
    sx = n.new('ShaderNodeSeparateXYZ')
    l.new(ic.outputs['Normalized'], sx.inputs[0])

    def mr(a, b):
        m = n.new('ShaderNodeMapRange')
        m.interpolation_type = 'SMOOTHSTEP'
        m.inputs['From Min'].default_value = a
        m.inputs['From Max'].default_value = b
        m.inputs['To Min'].default_value = 0.0
        m.inputs['To Max'].default_value = 1.0
        l.new(sx.outputs[1], m.inputs['Value'])
        return m.outputs['Result']

    mx = n.new('ShaderNodeMath')
    mx.operation = 'MAXIMUM'
    l.new(mr(*top), mx.inputs[0])
    l.new(mr(*bottom), mx.inputs[1])
    zs = n.new('ShaderNodeMath')
    zs.operation = 'MULTIPLY'
    zs.inputs[1].default_value = zone_dark
    l.new(mx.outputs[0], zs.inputs[0])
    # elliptical vignette
    em = n.new('CompositorNodeEllipseMask')
    em.inputs['Size'].default_value = (1.25, 1.0, 0) if len(em.inputs['Size'].default_value) == 3 else (1.25, 1.0)
    bl = n.new('CompositorNodeBlur')
    bl.inputs['Size'].default_value = (260, 260) if len(bl.inputs['Size'].default_value) == 2 else (260, 260, 0)
    l.new(em.outputs['Mask'], bl.inputs['Image'])
    iv = n.new('ShaderNodeMath')
    iv.operation = 'SUBTRACT'
    iv.inputs[0].default_value = 1.0
    l.new(bl.outputs['Image'], iv.inputs[1])
    vs = n.new('ShaderNodeMath')
    vs.operation = 'MULTIPLY'
    vs.inputs[1].default_value = vignette
    l.new(iv.outputs[0], vs.inputs[0])
    fac = n.new('ShaderNodeMath')
    fac.operation = 'MAXIMUM'
    l.new(zs.outputs[0], fac.inputs[0])
    l.new(vs.outputs[0], fac.inputs[1])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(fac.outputs[0], mix.inputs[0])
    l.new(gl.outputs['Image'], mix.inputs[6])
    mix.inputs[7].default_value = (0.0052, 0.0052, 0.0068, 1)
    out = n.new('NodeGroupOutput')
    l.new(mix.outputs[2], out.inputs[0])
    sc.compositing_node_group = ng
    return {'glare': gl, 'mix': mix, 'zone': zs, 'vig': vs}


# ---------------------------------------------------------------- the shot driver

class Shot:
    """Arguments, camera segments (hard cuts inside a shot), markers, resumable rendering, encoding."""

    def __init__(self, name, frames):
        self.name, self.frames = name, frames
        argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
        ap = argparse.ArgumentParser()
        ap.add_argument('--frames', nargs=2, type=int, default=[0, frames - 1])
        ap.add_argument('--scale', type=int, default=100)
        ap.add_argument('--out', default=os.path.join(STUDIO, 'out', 'blender', name))
        ap.add_argument('--still', type=int, nargs='*', default=None)
        ap.add_argument('--engine', default='eevee')
        ap.add_argument('--samples', type=int, default=None)
        ap.add_argument('--encode', action='store_true')
        ap.add_argument('--no-markers', action='store_true')
        ap.add_argument('--markers-only', action='store_true')
        ap.add_argument('--save-blend', default=None)
        self.args = ap.parse_args(argv)
        self.sc = reset()
        self.segments = []
        self.exposure_fn = None
        self.markers = {}
        self.sets = []

    def setup(self):
        setup_render(self.sc, self.args.engine, self.args.scale, self.args.samples)

    def segment(self, f0, f1, cam, colls, exposure=0.0):
        """Frames f0..f1 inclusive are seen by `cam`, with only the collections in `colls` rendered."""
        self.segments.append((f0, f1, cam, colls, exposure))
        for c in colls:
            if c not in self.sets:
                self.sets.append(c)

    def marker(self, name, getter, f0=0, f1=None):
        """getter: an object (its world origin is tracked) or fn(frame) -> world point. Visible on f0..f1."""
        self.markers[name] = (getter, f0, self.frames - 1 if f1 is None else f1)

    def _apply(self, f):
        for f0, f1, cam, colls, exposure in self.segments:
            if f0 <= f <= f1:
                self.sc.camera = cam
                for c in self.sets:
                    c.hide_render = c not in colls
                self.sc.view_settings.exposure = exposure + (self.exposure_fn(f) if self.exposure_fn else 0.0)
                return cam
        raise RuntimeError('frame %d is in no segment' % f)

    def write_markers(self):
        out = {k: [] for k in self.markers}
        for f in range(self.frames):
            self.sc.frame_set(f)
            cam = self._apply(f)
            bpy.context.view_layer.update()
            for k, (g, f0, f1) in self.markers.items():
                p = Vector(g(f)) if callable(g) else g.matrix_world.translation.copy()
                co = world_to_camera_view(self.sc, cam, p)
                vis = 1 if (f0 <= f <= f1 and co.z > 0 and -0.05 <= co.x <= 1.05 and -0.05 <= co.y <= 1.05) else 0
                out[k].append([round(co.x * W, 1), round((1 - co.y) * H, 1), vis])
        path = os.path.join(STUDIO, 'src', 'reels', 'tap-to-pay', 'shots', self.name + '.markers.json')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as fh:
            json.dump({'fps': FPS, 'frames': self.frames, 'markers': out}, fh, separators=(',', ':'))
        print('markers ->', path)

    def render(self):
        a = self.args
        os.makedirs(a.out, exist_ok=True)
        if a.save_blend:
            bpy.ops.wm.save_as_mainfile(filepath=a.save_blend)
        if a.still is not None:
            for f in a.still:
                self.sc.frame_set(f)
                self._apply(f)
                self.sc.render.filepath = os.path.join(a.out, 'still_%s_%03d_s%d.png' % (self.name, f, a.scale))
                t0 = time.time()
                bpy.ops.render.render(write_still=True)
                print('STILL %d  %.2fs -> %s' % (f, time.time() - t0, self.sc.render.filepath))
            return
        if not a.no_markers:
            self.write_markers()
        if a.markers_only:
            return
        t_all, n = time.time(), 0
        for f in range(a.frames[0], a.frames[1] + 1):
            fp = os.path.join(a.out, '%04d.png' % f)
            if os.path.exists(fp) and os.path.getsize(fp) > 1000:
                continue
            self.sc.frame_set(f)
            self._apply(f)
            self.sc.render.filepath = fp
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            n += 1
            print('FRAME %d  %.2fs  (avg %.2fs over %d)' % (f, time.time() - t0, (time.time() - t_all) / n, n), flush=True)
        if a.encode:
            dst = os.path.join(STUDIO, 'public', 'tap-to-pay', 'shots', self.name + '.mp4')
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-start_number', '0', '-i',
                                   os.path.join(a.out, '%04d.png'), '-frames:v', str(self.frames), '-vf',
                                   'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-crf', '15', '-pix_fmt',
                                   'yuv420p', '-g', '15', '-movflags', '+faststart', '-an', dst])
            print('encoded ->', dst)


# ================================================================ SET 1: the diorama

HERO_XY = {1: (-0.24, -0.50), 2: (0.22, -0.20), 3: (-0.22, 0.14), 4: (0.20, 0.50)}
HERO_HALF = {1: (0.11, 0.09), 2: (0.095, 0.085), 3: (0.17, 0.10), 4: (0.14, 0.115)}  # footprint half sizes
HERO_TOP = {1: 0.125, 2: 0.275, 3: 0.13, 4: 0.165}
LINE_PTS = [(-0.24, -0.50), (0.22, -0.50), (0.22, -0.20), (-0.22, -0.20), (-0.22, 0.14), (0.20, 0.14), (0.20, 0.405)]
LINE_RAD = [0, 0.05, 0, 0.05, 0, 0.05, 0]


class Diorama:
    """The miniature night city. Board top is z = 0; +y is 'up the stage', the camera looks from -y."""

    def __init__(self, pulse_color=AMBER):
        self.c = coll('diorama')
        self.hero = {}
        self.path = Path(LINE_PTS, LINE_RAD)
        P = self.path
        # arc lengths where the pulse leaves / reaches each building's wall
        self.s_leave = {1: P.nearest_s((-0.145, -0.50)), 2: P.nearest_s((0.125, -0.20)), 3: P.nearest_s((-0.05, 0.14))}
        self.s_reach = {2: P.nearest_s((0.22, -0.285)), 3: P.nearest_s((-0.22, 0.04)), 4: P.length}
        self._mats()
        self._ground()
        self._line(pulse_color)
        self._cafe()
        self._store_bank()
        self._network()
        self._your_bank()
        self._fillers()
        self._lights()

    # ---- materials
    def _mats(self):
        self.m_board = pbr('board', col('#0B0C0F'), rough=0.8, vary=0.03, vary_scale=40)
        self.m_floor = pbr('studio_floor', (0.002, 0.002, 0.003), rough=0.6, Specular_IOR_Level=0.0)
        self.m_plot = pbr('plot', col('#121318'), rough=0.7)
        self.m_dark = pbr('charcoal', col('#17181C'), rough=0.55)
        self.m_steel = pbr('steel', col('#6E737B'), rough=0.38, metal=1.0)
        self.m_bronze = pbr('bronze', col('#6B4A2A'), rough=0.38, metal=1.0, vary=0.08)
        self.m_tree = pbr('tree', col('#12301F'), rough=0.9, bump=0.6, bump_scale=900)
        self.m_trunk = pbr('trunk', col('#221A14'), rough=0.9)

    # ---- board and studio floor
    def _ground(self):
        mb = MB()
        mb.rbox((1.06, 1.62, 0.03), (0, 0, -0.015), self.m_board, 0.03)
        mb.obj('board', self.c, bevel=0.003, segs=3)
        mb = MB()
        mb.box((16, 16, 0.02), (0, 0, -0.04), self.m_floor)
        mb.obj('studio_floor', self.c, bevel=0)
        # raised paving plots under the heroes
        mb = MB()
        for k, (x, y) in HERO_XY.items():
            hx, hy = HERO_HALF[k]
            mb.rbox((hx * 2 + 0.03, hy * 2 + 0.035, 0.0025), (x, y - 0.004, 0.00125), self.m_plot, 0.012)
        mb.obj('plots', self.c, bevel=0.0006)

    # ---- the fibre line and the pulse
    def _line(self, pulse_color):
        m, n, l = _new_mat('fibre')
        b = n['Principled BSDF']
        b.inputs['Base Color'].default_value = (0.02, 0.015, 0.008, 1)
        b.inputs['Roughness'].default_value = 0.3
        uv = n.new('ShaderNodeUVMap')
        sx = n.new('ShaderNodeSeparateXYZ')
        l.new(uv.outputs[0], sx.inputs[0])

        def val(v):
            nd = n.new('ShaderNodeValue')
            nd.outputs[0].default_value = v
            return nd.outputs[0]

        def math1(op, a, bv=None, clampit=False):
            nd = n.new('ShaderNodeMath')
            nd.operation = op
            nd.use_clamp = clampit
            for i, v in enumerate((a, bv)):
                if v is None:
                    continue
                if isinstance(v, (int, float)):
                    nd.inputs[i].default_value = v
                else:
                    l.new(v, nd.inputs[i])
            return nd.outputs[0]

        self.l_prog, self.l_dir, self.l_tail = val(-1.0), val(1.0), val(0.06)
        self.l_base, self.l_lit, self.l_head = val(1.2), val(1.5), val(30.0)
        d = math1('MULTIPLY', math1('SUBTRACT', self.l_prog, sx.outputs[0]), self.l_dir)
        behind = math1('GREATER_THAN', d, 0.0)
        tail = math1('MULTIPLY', behind, math1('EXPONENT', math1('DIVIDE', math1('MULTIPLY', d, -1.0), self.l_tail)))
        stren = math1('ADD', self.l_base, math1('ADD', math1('MULTIPLY', behind, self.l_lit),
                                                 math1('MULTIPLY', tail, self.l_head)))
        cb = n.new('ShaderNodeRGB')
        cb.outputs[0].default_value = (*AMBER[:3], 1)
        cp = n.new('ShaderNodeRGB')
        cp.outputs[0].default_value = (*pulse_color[:3], 1)
        mx = n.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        l.new(math1('MULTIPLY', tail, 4.0, True), mx.inputs[0])
        l.new(cb.outputs[0], mx.inputs[6])
        l.new(cp.outputs[0], mx.inputs[7])
        l.new(mx.outputs[2], b.inputs['Emission Color'])
        l.new(stren, b.inputs['Emission Strength'])
        self.l_base_color, self.l_pulse_color = cb.outputs[0], cp.outputs[0]
        mb = MB()
        self.path.ribbon(mb, 0.0042, 0.0012, m)
        mb.obj('fibre', self.c, bevel=0, wn=False)
        mb = MB()
        self.path.ribbon(mb, 0.011, 0.0006, pbr('channel', col('#2B2D33'), rough=0.3, metal=1.0))
        mb.obj('channel', self.c, bevel=0, wn=False)
        # the pulse head: a glowing capsule with its own light
        self.g_pulse = Glow('pulse', pulse_color, 60.0, tint_color=pulse_color)
        mb = MB()
        mb.sphere(0.0048, (0, 0, 0), self.g_pulse.mat, sub=3, scale=(2.6, 1, 1))
        self.pulse = mb.obj('pulse', self.c, bevel=0, wn=False)
        self.pulse.rotation_mode = 'XYZ'
        self.pulse_light = light('pulse_light', 'POINT', self.c, (0, 0, 0.012), 0.0, pulse_color, size=0.004,
                                 parent=self.pulse)

    def animate_pulse(self, s_fn, on_fn, f0, f1, direction=1.0, energy=0.9, tail=0.06, z=0.0085):
        """s_fn(f): arc length of the pulse. on_fn(f): 0..1 visibility (0 while it is inside a building)."""
        P = self.path

        def loc(f):
            p, _ = P.at(s_fn(f))
            return (p.x, p.y, z)

        def rot(f):
            _, t = P.at(s_fn(f))
            return (0, 0, math.atan2(t.y, t.x))
        bake_xform(self.pulse, f0 - 1, f1 + 1, loc=loc, rot=rot, scale=lambda f: max(0.001, on_fn(f)))
        bake(self.pulse_light.data, 'energy', lambda f: energy * on_fn(f), f0, f1)
        bake_sock(self.l_prog, lambda f: s_fn(f) / P.length, f0 - 1, f1 + 1)
        self.l_dir.default_value = direction
        self.l_tail.default_value = tail / P.length

    def pulse_world(self, f, s_fn):
        p, _ = self.path.at(s_fn(f))
        return Vector((p.x, p.y, 0.02))

    def _register(self, k, root, glows, lights, extra=None):
        x, y = HERO_XY[k]
        self.hero[k] = {'root': root, 'glows': glows, 'lights': lights, 'top': Vector((x, y, HERO_TOP[k] + 0.025)),
                        'extra': extra or {}}

    def animate_hero(self, k, f0, f1, fl, dim=None, boost=2.0, color=AMBER):
        """fl(f): flare 0..1 (colours the lights toward `color`, lights every window, adds a wash of light).
        dim(f): overall level of the building's lights (1 = night)."""
        h = self.hero[k]
        dim = dim or (lambda f: 1.0)
        for g in h['glows']:
            g.tint_color.default_value = (*color[:3], 1)
            bake_sock(g.gain, lambda f: dim(f) * (1 + boost * fl(f)), f0, f1)
            bake_sock(g.tint, lambda f: clamp(fl(f) * 1.6), f0, f1)
            if hasattr(g, 'allon'):
                bake_sock(g.allon, lambda f: clamp(fl(f) * 3.0), f0, f1)
        for lo, base, peak, base_col in h['lights']:
            bake(lo.data, 'energy', lambda f, b=base, p=peak: b * dim(f) + p * fl(f), f0, f1)
            bake(lo.data, 'color', lambda f, bc=base_col: mixc(bc[:3], color[:3], clamp(fl(f) * 1.6)), f0, f1)

    # ---- hero 1: the cafe
    def _cafe(self):
        c = self.c
        x0, y0 = HERO_XY[1]
        root = empty('cafe', c, (x0, y0, 0.0025))
        Wd, D, h1 = 0.19, 0.125, 0.058
        brick = pbr('cafe_brick', col('#6A382B'), rough=0.85, bump=0.5, bump_scale=700)
        cream = pbr('cafe_cream', col('#D4C6A6'), rough=0.6)
        teal = pbr('cafe_teal', col('#1E5F5C'), rough=0.6)
        wood = pbr('cafe_wood', col('#3A2417'), rough=0.5)
        chrome = pbr('chrome', (0.8, 0.8, 0.82), rough=0.15, metal=1.0)
        g_in = Glow('cafe_inside', WARM, 2.2, base=col('#8A6A45'))
        g_menu = Glow('cafe_menu', WARMWHITE, 5.0)
        g_pend = Glow('cafe_pendant', WARM, 14.0)
        g_win = Glow('cafe_upper_win', WARM, 2.6)
        g_sign = Glow('cafe_sign', WARMWHITE, 5.0)
        mb = MB()
        # shell of the ground floor
        mb.bb((Wd, D, 0.003), (0, 0, 0), wood)
        mb.bb((Wd, 0.008, h1), (0, D / 2 - 0.004, 0), brick)
        for sx in (-1, 1):
            mb.bb((0.008, D, h1), (sx * (Wd / 2 - 0.004), 0, 0), brick)
            mb.bb((0.012, 0.011, h1), (sx * (Wd / 2 - 0.006), -D / 2 + 0.0055, 0), cream)
        mb.bb((Wd, D, 0.006), (0, 0, h1), self.m_dark)
        # shop front: window on the left, door on the right
        wl, wr = -Wd / 2 + 0.012, 0.028
        wc, ww = (wl + wr) / 2, wr - wl
        mb.bb((ww, 0.012, 0.011), (wc, -D / 2 + 0.006, 0), cream)  # sill
        mb.bb((ww, 0.005, 0.003), (wc, -D / 2 + 0.004, 0.043), self.m_dark)  # transom
        mb.bb((ww, 0.006, 0.004), (wc, -D / 2 + 0.004, h1 - 0.004), self.m_dark)
        for i in (1, 2):
            mb.bb((0.0028, 0.005, h1 - 0.011), (wl + ww * i / 3, -D / 2 + 0.004, 0.011), self.m_dark)
        mb.bb((0.008, 0.011, h1), (0.032, -D / 2 + 0.0055, 0), cream)  # pier between window and door
        dl, dr = 0.036, Wd / 2 - 0.012
        dc, dw = (dl + dr) / 2, dr - dl
        mb.bb((dw, 0.005, 0.003), (dc, -D / 2 + 0.004, 0.045), self.m_dark)
        for xx in (dl + 0.0015, dr - 0.0015):
            mb.bb((0.003, 0.005, 0.045), (xx, -D / 2 + 0.004, 0), self.m_dark)
        mb.bb((dw + 0.006, 0.012, 0.002), (dc, -D / 2 - 0.004, 0), cream)  # door step
        # inside
        mb.bb((Wd - 0.02, 0.002, h1 - 0.006), (0, D / 2 - 0.009, 0.003), g_in.mat)
        mb.bb((0.105, 0.022, 0.019), (-0.03, 0.022, 0.003), wood)
        mb.bb((0.109, 0.026, 0.002), (-0.03, 0.022, 0.022), cream)
        mb.bb((0.02, 0.013, 0.013), (-0.055, 0.024, 0.024), chrome)
        mb.bb((0.012, 0.012, 0.008), (-0.018, 0.024, 0.024), self.m_dark)
        mb.bb((0.07, 0.002, 0.018), (-0.03, D / 2 - 0.011, 0.034), g_menu.mat)
        for sx in (-0.07, 0.01, 0.055):
            mb.bb((0.03, 0.005, 0.002), (sx + 0.005, D / 2 - 0.012, 0.028), wood)
        rnd = random.Random(4)
        for i in range(9):
            mb.bb((0.004, 0.004, 0.006 + 0.004 * rnd.random()), (0.04 + i * 0.0045, D / 2 - 0.012, 0.03),
                  [cream, teal, chrome, brick][i % 4])
        for px in (-0.065, -0.03, 0.005):
            mb.sphere(0.0034, (px, 0.008, 0.046), g_pend.mat, sub=2)
            mb.cyl(0.0004, 0.01, (px, 0.008, 0.048), self.m_dark, segs=6)
        for tx, ty in ((-0.06, -0.03), (-0.02, -0.035), (0.058, -0.02)):
            mb.cyl(0.0012, 0.011, (tx, ty, 0.003), self.m_dark, segs=8)
            mb.cyl(0.0075, 0.0015, (tx, ty, 0.014), cream, segs=20)
            for a in (0.4, 3.5):
                mb.cyl(0.003, 0.007, (tx + 0.012 * math.cos(a), ty + 0.012 * math.sin(a), 0.003), wood, segs=10)
        # fascia and awning
        mb.bb((Wd + 0.006, 0.014, 0.019), (0, -D / 2 + 0.001, h1 - 0.001), self.m_dark)
        n_st = 11
        aw_w = Wd - 0.004
        ang = math.atan2(0.013, 0.034)
        L = math.hypot(0.034, 0.013)
        for i in range(n_st):
            sx = -aw_w / 2 + aw_w * (i + 0.5) / n_st
            m_ = teal if i % 2 == 0 else cream
            mb.box((aw_w / n_st, L, 0.0016), (sx, -D / 2 - 0.017 - 0.004, 0.0475), m_, rot=(ang, 0, 0))
            mb.box((aw_w / n_st, 0.0014, 0.006), (sx, -D / 2 - 0.0375, 0.0385), m_)
        for sx in (-1, 1):
            mb.cyl(0.0007, 0.036, (sx * (aw_w / 2 - 0.002), -D / 2 - 0.037, 0.003), self.m_dark, segs=6)
        # upper floor
        z2 = h1 + 0.006
        mb.bb((Wd, D, 0.044), (0, 0, z2), brick)
        for wx in (-0.06, 0.0, 0.06):
            mb.bb((0.03, 0.004, 0.03), (wx, -D / 2 - 0.0005, z2 + 0.009), cream)
            mb.bb((0.024, 0.003, 0.024), (wx, -D / 2 - 0.002, z2 + 0.012), g_win.mat)
            mb.bb((0.0016, 0.004, 0.024), (wx, -D / 2 - 0.0025, z2 + 0.012), cream)
            mb.bb((0.024, 0.004, 0.0016), (wx, -D / 2 - 0.0025, z2 + 0.0235), cream)
            mb.bb((0.034, 0.007, 0.002), (wx, -D / 2 - 0.002, z2 + 0.007), cream)
        for sx in (-1, 1):
            for wy in (-0.03, 0.03):
                mb.bb((0.004, 0.026, 0.03), (sx * (Wd / 2 + 0.0005), wy, z2 + 0.009), cream)
                mb.bb((0.003, 0.02, 0.024), (sx * (Wd / 2 + 0.002), wy, z2 + 0.012), g_win.mat)
        for wx in (-0.055, 0.02):  # back windows and a back door
            mb.bb((0.028, 0.004, 0.028), (wx, D / 2 + 0.0005, z2 + 0.009), cream)
            mb.bb((0.022, 0.003, 0.022), (wx, D / 2 + 0.002, z2 + 0.012), g_win.mat)
        mb.bb((0.02, 0.003, 0.036), (0.055, D / 2 + 0.001, 0), self.m_dark)
        mb.bb((0.03, 0.004, 0.02), (-0.04, D / 2 + 0.0005, 0.022), cream)
        mb.bb((0.024, 0.003, 0.015), (-0.04, D / 2 + 0.002, 0.0245), g_win.mat)
        zt = z2 + 0.044
        mb.bb((Wd + 0.012, D + 0.012, 0.005), (0, 0, zt), cream)
        mb.bb((Wd + 0.002, D + 0.002, 0.009), (0, 0, zt + 0.005), brick)
        mb.bb((Wd - 0.012, D - 0.012, 0.0095), (0, 0, zt + 0.005), self.m_dark)
        mb.bb((0.016, 0.016, 0.032), (0.06, 0.03, zt + 0.004), brick)
        mb.bb((0.02, 0.02, 0.003), (0.06, 0.03, zt + 0.036), cream)
        mb.bb((0.03, 0.022, 0.012), (-0.045, 0.02, zt + 0.0145), self.m_steel)
        mb.cyl(0.008, 0.0015, (-0.045, 0.02, zt + 0.0265), self.m_dark, segs=16)
        mb.cyl(0.011, 0.02, (0.015, -0.02, zt + 0.0145), self.m_steel, segs=20)
        # outside: planters and pavement tables
        for px in (0.03, 0.088):
            mb.bb((0.012, 0.01, 0.008), (px, -D / 2 - 0.012, 0), self.m_dark)
            mb.sphere(0.007, (px, -D / 2 - 0.012, 0.012), self.m_tree, sub=2, scale=(1, 0.9, 0.9))
        for tx in (-0.075, -0.035):
            mb.cyl(0.001, 0.01, (tx, -D / 2 - 0.06, 0), self.m_dark, segs=8)
            mb.cyl(0.007, 0.0014, (tx, -D / 2 - 0.06, 0.01), cream, segs=18)
            for a in (0.6, 2.6, 4.6):
                mb.cyl(0.0028, 0.006, (tx + 0.012 * math.cos(a), -D / 2 - 0.06 + 0.012 * math.sin(a), 0), teal, segs=10)
        mb.obj('cafe_mesh', c, bevel=0.0007, parent=root)
        text('cafe_sign', 'CAFE', 0.0145, c, g_sign.mat, (0, -D / 2 - 0.0066, h1 + 0.0085), (PI / 2, 0, 0),
             extrude=0.0006, spacing=1.25, parent=root)
        li = light('cafe_inside_light', 'POINT', c, (-0.02, -0.005, 0.045), 0.55, WARM, size=0.01, parent=root)
        lf = light('cafe_flare', 'POINT', c, (0.0, -0.13, 0.07), 0.0, WARM, size=0.03, parent=root, shadow=False)
        self._register(1, root, [g_in, g_menu, g_pend, g_win, g_sign],
                       [(li, 0.55, 2.5, WARM), (lf, 0.0, 1.6, WARM)])

    # ---- hero 2: the store's bank, a modern glass-and-stone block
    def _store_bank(self):
        c = self.c
        x0, y0 = HERO_XY[2]
        root = empty('store_bank', c, (x0, y0, 0.0025))
        stone = pbr('travertine', col('#B5AC9B'), rough=0.62, bump=0.35, bump_scale=500)
        stone_d = pbr('podium', col('#4B4842'), rough=0.6)
        bronze = pbr('fin', col('#3A3128'), rough=0.35, metal=1.0)
        TW, TD, TH, zb = 0.13, 0.11, 0.222, 0.04
        wins = Windows('bank2_windows', col('#14161A'), lit=WARM, alt=col('#FFD09A'), strength=1.5, share=0.5, seed=3,
                       mu=0.1, mv=(0.16, 0.86))
        lobby = Windows('bank2_lobby', col('#14161A'), lit=WARM, strength=1.8, share=1.0, seed=9, mu=0.07,
                        mv=(0.05, 0.92))
        g_led = Glow('bank2_led', col('#DCE8FF'), 2.5)
        mb = MB()
        mb.bb((0.17, 0.15, 0.007), (0, 0, 0), stone_d)
        mb.bb((0.112, 0.092, zb - 0.007), (0, 0, 0.007), lobby.mat, win=(0.0187, 0.033))
        for sx in (-1, 1):
            for sy in (-1, 1):
                mb.bb((0.014, 0.014, zb - 0.007), (sx * 0.058, sy * 0.048, 0.007), stone)
        mb.bb((0.056, 0.034, 0.003), (0, -0.062, 0.03), stone_d)  # entrance canopy
        mb.bb((0.05, 0.002, 0.002), (0, -0.078, 0.0285), g_led.mat)
        mb.bb((TW + 0.02, TD + 0.016, 0.006), (0, 0, zb - 0.002), stone)
        mb.bb((TW, TD, TH), (0, 0, zb + 0.004), wins.mat, win=(TW / 8, TH / 19))
        for sx in (-1, 1):  # stone blades on the flanks, with a glass slot between
            for sy in (-1, 1):
                mb.bb((0.009, 0.034, TH), (sx * (TW / 2 + 0.003), sy * (TD / 2 - 0.016), zb + 0.004), stone)
            mb.bb((0.0022, 0.0022, TH - 0.004), (sx * (TW / 2 - 0.001), -TD / 2 - 0.0012, zb + 0.004), g_led.mat)
        for i in range(1, 8):  # bronze fins on the glass front
            if i % 2 == 0:
                mb.bb((0.0016, 0.006, TH), (-TW / 2 + TW * i / 8, -TD / 2 - 0.003, zb + 0.004), bronze)
        for k in (5, 10, 15):  # stone spandrels
            mb.bb((TW + 0.004, TD + 0.004, 0.0032), (0, 0, zb + 0.004 + TH * k / 19 - 0.0016), bronze)
        mb.bb((TW + 0.024, TD + 0.02, 0.011), (0, 0, zb + 0.004 + TH), stone)
        mb.bb((TW + 0.002, 0.002, 0.0022), (0, -TD / 2 - 0.009, zb + TH + 0.0015), g_led.mat)
        zr = zb + 0.015 + TH
        mb.bb((0.07, 0.05, 0.012), (0.01, 0.01, zr), self.m_dark)
        mb.bb((0.022, 0.022, 0.008), (-0.04, -0.025, zr), self.m_steel)
        mb.cyl(0.0012, 0.035, (0.035, 0.025, zr + 0.012), self.m_steel, segs=8)
        for px in (-0.05, 0.05):
            mb.bb((0.014, 0.012, 0.007), (px, -0.064, 0.007), stone_d)
            mb.sphere(0.0075, (px, -0.064, 0.018), self.m_tree, sub=2)
        mb.obj('store_bank_mesh', c, bevel=0.0007, parent=root)
        lf = light('bank2_flare', 'POINT', c, (0.0, -0.15, 0.09), 0.0, WARM, size=0.03, parent=root, shadow=False)
        ll = light('bank2_lobby_light', 'POINT', c, (0.0, -0.085, 0.022), 0.05, WARM, size=0.01, parent=root, shadow=False)
        self._register(2, root, [wins, lobby, g_led], [(lf, 0.0, 2.2, WARM), (ll, 0.05, 0.3, WARM)])

    # ---- hero 3: the card network, a data-centre hub
    def _network(self):
        c = self.c
        x0, y0 = HERO_XY[3]
        root = empty('network', c, (x0, y0, 0.0025))
        clad = pbr('cladding', col('#23262C'), rough=0.42, metal=0.7, vary=0.08)
        clad2 = pbr('cladding_light', col('#3B3F47'), rough=0.4, metal=0.8)
        g_strip = Glow('net_strip', col('#7FAEFF'), 3.5)
        g_ring = Glow('net_ring', col('#7FAEFF'), 6.0)
        g_led = Glow('net_led', col('#7FE0FF'), 6.0)
        Wd, D, Hh = 0.24, 0.15, 0.062
        mb = MB()
        mb.bb((Wd, D, Hh), (0, 0, 0), clad)
        mb.bb((Wd + 0.006, D + 0.006, 0.004), (0, 0, Hh), clad2)
        mb.bb((Wd + 0.004, D + 0.004, 0.006), (0, 0, 0), self.m_dark)
        for i in range(13):  # cladding ribs, front and both flanks
            xx = -Wd / 2 + 0.012 + i * (Wd - 0.024) / 12
            mb.bb((0.003, 0.004, Hh - 0.016), (xx, -D / 2 - 0.001, 0.012), clad2)
        for i in range(8):
            yy = -D / 2 + 0.012 + i * (D - 0.024) / 7
            for sx in (-1, 1):
                mb.bb((0.004, 0.003, Hh - 0.016), (sx * (Wd / 2 + 0.001), yy, 0.012), clad2)
        mb.bb((Wd + 0.003, 0.002, 0.0026), (0, -D / 2 - 0.0035, 0.0075), g_strip.mat)
        for sx in (-1, 1):
            mb.bb((0.002, D + 0.003, 0.0026), (sx * (Wd / 2 + 0.0035), 0, 0.0075), g_strip.mat)
        mb.bb((Wd + 0.003, 0.002, 0.0018), (0, -D / 2 - 0.0035, Hh - 0.004), g_strip.mat)
        mb.bb((Wd + 0.003, 0.002, 0.0026), (0, D / 2 + 0.0035, 0.0075), g_strip.mat)
        mb.bb((Wd + 0.003, 0.002, 0.0018), (0, D / 2 + 0.0035, Hh - 0.004), g_strip.mat)
        # door with status lights
        mb.bb((0.02, 0.004, 0.034), (0.07, -D / 2 - 0.001, 0.006), self.m_steel)
        mb.bb((0.026, 0.008, 0.002), (0.07, -D / 2 - 0.004, 0.041), self.m_dark)
        for i in range(4):
            mb.bb((0.0022, 0.002, 0.0022), (0.088 + i * 0.005, -D / 2 - 0.003, 0.03), g_led.mat)
        # annex with a roller door
        mb.bb((0.07, 0.09, 0.04), (Wd / 2 + 0.033, 0.01, 0), clad)
        mb.bb((0.074, 0.094, 0.003), (Wd / 2 + 0.033, 0.01, 0.04), clad2)
        for i in range(9):
            mb.bb((0.044, 0.002, 0.0022), (Wd / 2 + 0.035, -0.036, 0.006 + i * 0.003), self.m_steel)
        # roof plant: cooling units with fans, pipe runs
        zr = Hh + 0.004
        for i in range(4):
            for j in range(2):
                ux, uy = 0.0 + i * 0.036 - 0.012, -0.04 + j * 0.05
                mb.bb((0.03, 0.036, 0.013), (ux, uy, zr), clad2)
                mb.bb((0.032, 0.038, 0.002), (ux, uy, zr + 0.013), self.m_dark)
                mb.cyl(0.011, 0.0022, (ux, uy, zr + 0.015), self.m_steel, segs=20)
                mb.cyl(0.0085, 0.0026, (ux, uy, zr + 0.015), self.m_dark, segs=20)
                mb.bb((0.0018, 0.002, 0.0018), (ux - 0.012, uy - 0.0185, zr + 0.008), g_led.mat)
        for py in (-0.065, 0.062):
            mb.cyl(0.0022, 0.2, (0.0, py, zr + 0.004), self.m_steel, segs=10, rot=(0, PI / 2, 0), centre=True)
        mb.bb((0.05, 0.03, 0.016), (0.07, 0.05, zr), self.m_dark)
        # ground-level generators on the left
        for gy in (-0.03, 0.03):
            mb.bb((0.03, 0.04, 0.022), (-Wd / 2 - 0.024, gy, 0), clad2)
            for i in range(5):
                mb.bb((0.031, 0.03, 0.0012), (-Wd / 2 - 0.024, gy, 0.005 + i * 0.0035), self.m_dark)
        # the mast, dishes and the ring of light
        mx, my = -0.078, 0.03
        mb.bb((0.03, 0.03, 0.008), (mx, my, zr), self.m_dark)
        mb.cyl(0.0042, 0.165, (mx, my, zr + 0.008), self.m_steel, segs=12, r2=0.0016)
        for hh, rr in ((0.05, 0.011), (0.095, 0.009), (0.135, 0.007)):
            mb.cyl(rr, 0.0018, (mx, my, zr + hh), self.m_dark, segs=16)
        for hh, az, rr in ((0.065, -2.0, 0.017), (0.108, -0.7, 0.014), (0.082, 2.6, 0.012)):
            dx, dy = math.cos(az), math.sin(az)
            p = (mx + dx * 0.012, my + dy * 0.012, zr + hh)
            mb.cyl(rr, 0.007, p, clad2, segs=24, rot=(0, PI / 2, az), r2=0.003, centre=True)
            mb.cyl(0.0012, 0.012, p, self.m_steel, segs=6, rot=(0, PI / 2, az), centre=True)
        for a in range(3):
            az = a * 2.094 + 0.5
            mb.box((0.004, 0.0022, 0.024), (mx + 0.007 * math.cos(az), my + 0.007 * math.sin(az), zr + 0.152), clad2,
                   rot=(0, 0, az + PI / 2))
        zring = zr + 0.118
        mb.torus(0.05, 0.0023, (mx, my, zring), g_ring.mat, seg=72, sub=8)
        for a in range(3):
            az = a * 2.094
            mb.cyl(0.0007, 0.05, (mx + 0.025 * math.cos(az), my + 0.025 * math.sin(az), zring), self.m_steel, segs=6,
                   rot=(0, PI / 2, az), centre=True)
        mb.sphere(0.003, (mx, my, zr + 0.176), g_led.mat, sub=2)
        mb.obj('network_mesh', c, bevel=0.0007, parent=root)
        lr = light('net_ring_light', 'POINT', c, (mx, my - 0.02, zring - 0.01), 0.12, col('#9CC0FF'), size=0.04,
                   parent=root, shadow=False)
        lf = light('net_flare', 'POINT', c, (0.0, -0.17, 0.08), 0.0, col('#9CC0FF'), size=0.03, parent=root, shadow=False)
        self._register(3, root, [g_strip, g_ring, g_led], [(lr, 0.12, 1.4, col('#9CC0FF')), (lf, 0.0, 2.0, col('#9CC0FF'))])

    # ---- hero 4: your bank, classical
    def _your_bank(self):
        c = self.c
        x0, y0 = HERO_XY[4]
        root = empty('your_bank', c, (x0, y0, 0.0025))
        lime = pbr('limestone', col('#C6BBA2'), rough=0.68, bump=0.3, bump_scale=600)
        lime_d = pbr('limestone_dark', col('#8F8672'), rough=0.7)
        slate = pbr('slate', col('#2A3038'), rough=0.5)
        g_win = Glow('bank4_windows', WARM, 2.8)
        g_lamp = Glow('bank4_lamps', WARMWHITE, 7.0)
        g_void = Glow('bank4_void', AMBER, 0.0, base=(0.001, 0.001, 0.001))
        WB, DB = 0.23, 0.17
        mb = MB()
        for i in range(3):
            mb.bb((WB + 0.04 - 0.013 * i, DB + 0.04 - 0.013 * i, 0.005), (0, 0, 0.005 * i), lime)
        zp = 0.015
        colh = 0.089
        yc = -0.062  # column row
        cy_, cd = 0.024, 0.112  # cella centre y and depth
        mb.bb((0.2, cd, colh), (0, cy_, zp), lime)
        yf = cy_ - cd / 2  # cella front face
        for i in range(6):
            cx = -0.092 + i * 0.0368
            mb.bb((0.0155, 0.0155, 0.004), (cx, yc, zp), lime)
            mb.cyl(0.0058, colh - 0.009, (cx, yc, zp + 0.004), lime, segs=18, r2=0.0051)
            mb.cyl(0.0068, 0.002, (cx, yc, zp + colh - 0.005), lime, segs=18)
            mb.bb((0.0158, 0.0158, 0.003), (cx, yc, zp + colh - 0.003), lime)
        for sx in (-1, 1):
            for i in range(5):
                mb.bb((0.004, 0.011, colh), (sx * 0.1005, yf + 0.008 + i * 0.024, zp), lime)
            for i in range(4):
                mb.bb((0.003, 0.012, 0.045), (sx * 0.1005, yf + 0.02 + i * 0.024, zp + 0.024), g_win.mat)
        yb = cy_ + cd / 2  # cella back face
        for i in range(6):
            mb.bb((0.011, 0.004, colh), (-0.092 + i * 0.0368, yb + 0.0005, zp), lime)
        for i in range(5):
            mb.bb((0.014, 0.003, 0.045), (-0.0736 + i * 0.0368, yb + 0.0005, zp + 0.024), g_win.mat)
        ze = zp + colh
        mb.bb((WB, DB, 0.015), (0, 0, ze), lime)
        mb.bb((WB + 0.003, DB + 0.003, 0.0025), (0, 0, ze + 0.0075), lime_d)
        mb.bb((WB + 0.016, DB + 0.016, 0.004), (0, 0, ze + 0.015), lime)
        zg = ze + 0.019
        gh = 0.04
        mb.prism([(-WB / 2 - 0.006, 0), (WB / 2 + 0.006, 0), (0, gh)], DB + 0.012, (0, 0, zg), slate)
        for ysign in (-1, 1):
            mb.prism([(-WB / 2 + 0.01, 0.003), (WB / 2 - 0.01, 0.003), (0, gh - 0.007)], 0.003,
                     (0, ysign * (DB / 2 + 0.006), zg), lime_d)
            Lr = math.hypot(WB / 2 + 0.006, gh)
            ar = math.atan2(gh, WB / 2 + 0.006)
            for sx in (-1, 1):
                mb.box((Lr + 0.004, 0.007, 0.0045), (sx * (WB / 4 + 0.003), ysign * (DB / 2 + 0.0065), zg + gh / 2 + 0.001),
                       lime, rot=(0, sx * ar, 0))
        mb.cyl(0.0085, 0.002, (0, -DB / 2 - 0.008, zg + 0.014), self.m_bronze, segs=24, rot=(PI / 2, 0, 0), centre=True)
        # the front wall: door surround and tall windows
        mb.bb((0.05, 0.006, 0.07), (0, yf - 0.002, zp), lime_d)
        mb.bb((0.058, 0.009, 0.005), (0, yf - 0.003, zp + 0.07), lime)
        mb.bb((0.038, 0.0025, 0.06), (0, yf - 0.0045, zp), g_void.mat)
        for wx in (-0.066, 0.066):
            mb.bb((0.028, 0.004, 0.054), (wx, yf - 0.001, zp + 0.018), lime_d)
            mb.bb((0.022, 0.003, 0.048), (wx, yf - 0.0025, zp + 0.021), g_win.mat)
            mb.bb((0.0014, 0.004, 0.048), (wx, yf - 0.003, zp + 0.021), self.m_bronze)
            for kz in (0.016, 0.032):
                mb.bb((0.022, 0.004, 0.0014), (wx, yf - 0.003, zp + 0.021 + kz), self.m_bronze)
        for sx in (-1, 1):  # lamp posts flanking the steps
            lx, ly = sx * 0.092, -DB / 2 - 0.012
            mb.bb((0.012, 0.012, 0.02), (lx, ly, 0.0), lime)
            mb.cyl(0.0012, 0.026, (lx, ly, 0.02), self.m_bronze, segs=8)
            mb.sphere(0.0042, (lx, ly, 0.049), g_lamp.mat, sub=2)
        mb.sphere(0.0026, (0, yf - 0.012, zp + 0.08), g_lamp.mat, sub=2)
        mb.obj('your_bank_mesh', c, bevel=0.0007, parent=root)
        # the heavy double door: two bronze leaves on outer hinges
        doors = []
        for sx in (-1, 1):
            hinge = empty('bank_door_hinge', c, (sx * 0.019, yf - 0.0075, zp), parent=root)
            mb = MB()
            mb.bb((0.0185, 0.0028, 0.0595), (-sx * 0.00925, 0, 0), self.m_bronze)
            for kz in (0.006, 0.024, 0.042):
                mb.bb((0.013, 0.0012, 0.013), (-sx * 0.00925, -0.0018, kz), self.m_bronze)
            mb.sphere(0.0014, (-sx * 0.016, -0.003, 0.028), pbr('brass_knob', col('#C9A24A'), rough=0.25, metal=1.0), sub=2)
            mb.obj('bank_door_leaf', c, bevel=0.0005, parent=hinge)
            doors.append((hinge, sx))
        lp = light('bank4_portico', 'POINT', c, (0, yc + 0.012, zp + colh - 0.012), 0.22, WARM, size=0.012, parent=root)
        lf = light('bank4_flare', 'POINT', c, (0.0, -0.19, 0.08), 0.0, WARM, size=0.03, parent=root, shadow=False)
        self._register(4, root, [g_win, g_lamp], [(lp, 0.22, 1.6, WARM), (lf, 0.0, 2.4, WARM)],
                       extra={'doors': doors, 'void': g_void,
                              'door_world': Vector((x0, y0 + yf - 0.006, 0.0025 + zp + 0.03))})

    # ---- low dark filler blocks, trees, street lamps
    def _fillers(self):
        c = self.c
        rnd = random.Random(11)
        fw = Windows('filler_windows', col('#15171C'), lit=col('#E8B878'), alt=col('#8FB2E8'), strength=0.9, share=0.2,
                     seed=5, mu=0.22, mv=(0.3, 0.75))
        fw2 = Windows('filler_windows_b', col('#1C1D22'), lit=col('#E8B878'), alt=col('#8FB2E8'), strength=0.8,
                      share=0.14, seed=8, mu=0.2, mv=(0.25, 0.7))
        self.g_fill = [fw, fw2]
        g_lamp = Glow('street_lamp', WARMWHITE, 7.0)
        self.g_street = g_lamp

        def clear(x, y, r):
            if abs(x) > 0.5 - r or abs(y) > 0.77 - r:
                return False
            for k, (hx_, hy_) in HERO_XY.items():
                a, b = HERO_HALF[k]
                if abs(x - hx_) < a + r + 0.03 and y - hy_ > -(b + r + 0.075) and y - hy_ < b + r + 0.02:
                    return False
            return self.path.dist((x, y)) > r + 0.03

        mb = MB()
        placed = []
        tries = 0
        while len(placed) < 44 and tries < 5000:
            tries += 1
            x, y = rnd.uniform(-0.47, 0.47), rnd.uniform(-0.74, 0.74)
            sx, sy = rnd.uniform(0.05, 0.11), rnd.uniform(0.05, 0.1)
            r = max(sx, sy) / 2
            if not clear(x, y, r) or any(abs(x - px) < (sx + ps) / 2 + 0.018 and abs(y - py) < (sy + pt) / 2 + 0.018
                                         for px, py, ps, pt in placed):
                continue
            placed.append((x, y, sx, sy))
            hh = rnd.uniform(0.022, 0.07) * (0.75 if y < -0.3 else 1.0)
            m_ = fw.mat if rnd.random() < 0.5 else fw2.mat
            mb.bb((sx, sy, hh), (x, y, 0), m_, win=(0.012, 0.011))
            mb.bb((sx + 0.003, sy + 0.003, 0.002), (x, y, hh), self.m_dark)
            if rnd.random() < 0.6:
                mb.bb((sx * 0.4, sy * 0.4, 0.008), (x + sx * 0.15, y - sy * 0.1, hh + 0.002), self.m_dark)
            if rnd.random() < 0.35:
                mb.bb((sx * 0.5, sy * 0.6, hh * 0.5), (x - sx * 0.2, y + sy * 0.1, hh), m_, win=(0.012, 0.011))
        mb.obj('fillers', c, bevel=0.0008)
        self.filler_xy = placed
        # trees
        mb = MB()
        n_t, tries = 0, 0
        while n_t < 34 and tries < 4000:
            tries += 1
            x, y = rnd.uniform(-0.48, 0.48), rnd.uniform(-0.75, 0.75)
            if self.path.dist((x, y)) < 0.03:
                continue
            if any(abs(x - px) < ps / 2 + 0.012 and abs(y - py) < pt / 2 + 0.012 for px, py, ps, pt in placed):
                continue
            if any(abs(x - hx_) < HERO_HALF[k][0] + 0.014 and -(HERO_HALF[k][1] + 0.07) < y - hy_ < HERO_HALF[k][1] + 0.014
                   for k, (hx_, hy_) in HERO_XY.items()):
                continue
            s = rnd.uniform(0.8, 1.35)
            mb.cyl(0.0014 * s, 0.012 * s, (x, y, 0), self.m_trunk, segs=6)
            mb.sphere(0.0095 * s, (x, y, 0.018 * s), self.m_tree, sub=2, scale=(1, 1, 1.15),
                      rot=(rnd.random(), rnd.random(), rnd.random()))
            mb.sphere(0.0065 * s, (x + 0.004 * s, y - 0.003 * s, 0.026 * s), self.m_tree, sub=2,
                      rot=(rnd.random(), rnd.random(), rnd.random()))
            n_t += 1
        mb.obj('trees', c, bevel=0, wn=False)
        # street lamps along the line
        mb = MB()
        self.lamp_lights = []
        s, side = 0.05, 1
        while s < self.path.length - 0.02:
            p, t = self.path.at(s)
            nrm = Vector((-t.y, t.x)) * side
            q = p + nrm * 0.026
            ok = all(not (abs(q.x - hx_) < HERO_HALF[k][0] + 0.004 and abs(q.y - hy_) < HERO_HALF[k][1] + 0.004)
                     for k, (hx_, hy_) in HERO_XY.items())
            if ok:
                mb.cyl(0.0011, 0.034, (q.x, q.y, 0), self.m_dark, segs=6)
                arm = q - nrm * 0.006
                mb.box((0.012, 0.0012, 0.0012), ((q.x + arm.x) / 2 - nrm.x * 0.003, (q.y + arm.y) / 2 - nrm.y * 0.003, 0.034),
                       self.m_dark, rot=(0, 0, math.atan2(nrm.y, nrm.x)))
                mb.sphere(0.0026, (arm.x - nrm.x * 0.004, arm.y - nrm.y * 0.004, 0.0325), g_lamp.mat, sub=2)
                lo = light('lamp', 'POINT', c, (arm.x - nrm.x * 0.004, arm.y - nrm.y * 0.004, 0.03), 0.012, WARMWHITE,
                           size=0.003, shadow=False)
                self.lamp_lights.append(lo)
            s += 0.105
            side = -side
        mb.obj('street_lamps', c, bevel=0)

    # ---- studio light
    def _lights(self):
        c = self.c
        self.key = light('dio_key', 'AREA', c, (-1.5, -1.0, 1.9), 260.0, col('#FFE7C8'), size=0.9, target=(0, 0, 0))
        self.rim = light('dio_rim', 'SPOT', c, (1.3, 1.7, 0.75), 60.0, BLUE, size=0.25, target=(0, 0.0, 0.05),
                         spot=(math.radians(38), 0.7))
        self.fill = light('dio_fill', 'AREA', c, (0.6, -1.8, 0.9), 6.0, col('#8FA8D8'), size=1.5, target=(0, -0.2, 0.0))


# ================================================================ SET 2: the vault

class Vault:
    """Inside the classical bank. The camera comes down an antechamber (y < 0), through a round steel door in the
    wall at y = 0, into the safe-deposit room (0 < y < RD). Floor is z = 0. Props are built on request."""
    RW, RD, RH = 1.0, 1.5, 0.75
    PZ, PR = 0.36, 0.23
    WALL = 0.09
    COLS, ROWS = 12, 11
    CARD_Y, CARD_Z = 1.0, 0.43

    def __init__(self, drawer_cell=(6, 3), accent=AMBER):
        self.c = coll('vault')
        self.pu, self.pz = self.RW / self.COLS, self.RH / self.ROWS
        self.drawer_cell = drawer_cell
        self.accent = accent
        self._mats()
        self._shell()
        self._boxes()
        self._door()
        self._lights()

    def _mats(self):
        br = (1.5, 160, 160)
        self.m_floor = pbr('vault_floor', (0.014, 0.015, 0.018), rough=0.09, vary=0.04, vary_scale=5)
        self.m_wall = pbr('vault_wall', col('#1B1D22'), rough=0.45, metal=0.8)
        self.m_dark = pbr('vault_dark', col('#0E0F12'), rough=0.5, metal=0.5)
        self.m_steel = [pbr('box_steel_a', col('#6F747C'), rough=0.3, metal=1.0, brushed=br, bump_scale=260, bump=0.05),
                        pbr('box_steel_b', col('#585D65'), rough=0.34, metal=1.0, brushed=br, bump_scale=260, bump=0.05),
                        pbr('box_steel_c', col('#80858D'), rough=0.27, metal=1.0, brushed=br, bump_scale=260, bump=0.05)]
        self.m_door = pbr('door_steel', col('#A6ABB2'), rough=0.24, metal=1.0, vary=0.035, vary_scale=14)
        self.m_door_d = pbr('door_steel_dark', col('#4A4E55'), rough=0.34, metal=1.0)
        self.m_brass = pbr('brass', col('#C9A24A'), rough=0.24, metal=1.0, vary=0.05)
        self.m_plate = pbr('number_plate', col('#101114'), rough=0.4)
        self.g_strip = Glow('vault_strip', self.accent, 5.0)
        self.g_ring = Glow('vault_ring', self.accent, 6.0)
        self.g_ceil = Glow('vault_ceiling', col('#CFE0FF'), 0.12)
        self.g_slot = Glow('ante_slot', self.accent, 4.0)
        self.g_led = Glow('box_led', self.accent, 6.0)
        self.g_strip_top = Glow('vault_strip_top', self.accent, 0.9)  # sits under the caption strip: kept quiet
        self.practicals = [self.g_strip, self.g_strip_top, self.g_ring, self.g_slot, self.g_led]

    def _shell(self):
        c = self.c
        RW, RD, RH, PZ, PR, WL = self.RW, self.RD, self.RH, self.PZ, self.PR, self.WALL
        mb = MB()
        mb.box((2.2, 4.4, 0.04), (0, -0.2, -0.02), self.m_floor)
        mb.obj('vault_floor', c, bevel=0)
        mb = MB()
        # room: backing walls and ceiling
        mb.box((0.05, RD, RH + 0.1), (-RW / 2 - 0.031, RD / 2, RH / 2), self.m_wall)
        mb.box((0.05, RD, RH + 0.1), (RW / 2 + 0.031, RD / 2, RH / 2), self.m_wall)
        mb.box((RW + 0.2, 0.05, RH + 0.1), (0, RD + 0.031, RH / 2), self.m_wall)
        mb.box((RW + 0.2, RD + 0.1, 0.05), (0, RD / 2, RH + 0.035), self.m_dark)
        # light coves: floor-level and ceiling-level strips, and two ceiling panels
        for z, gm in ((0.004, self.g_strip.mat), (RH + 0.004, self.g_strip_top.mat)):
            mb.box((0.004, RD, 0.004), (-RW / 2 + 0.016, RD / 2, z), gm)
            mb.box((0.004, RD, 0.004), (RW / 2 - 0.016, RD / 2, z), gm)
            mb.box((RW, 0.004, 0.004), (0, RD - 0.016, z), gm)
        for x in (-0.24, 0.24):
            mb.box((0.16, 1.05, 0.004), (x, 0.72, RH + 0.008), self.g_ceil.mat)
            mb.rframe((0.19, 1.08), 0.01, 0.015, 0.012, (x, 0.72, RH + 0.004), self.m_dark)
        # antechamber
        AW, AH, AL = 1.24, 0.8, 1.9
        mb.box((0.05, AL, AH + 0.1), (-AW / 2 - 0.025, -WL - AL / 2, AH / 2), self.m_dark)
        mb.box((0.05, AL, AH + 0.1), (AW / 2 + 0.025, -WL - AL / 2, AH / 2), self.m_dark)
        mb.box((AW + 0.1, AL, 0.05), (0, -WL - AL / 2, AH + 0.025), self.m_dark)
        mb.box((AW + 0.1, 0.05, AH + 0.1), (0, -WL - AL - 0.025, AH / 2), self.m_dark)
        for i in range(6):
            y = -WL - 0.22 - i * 0.3
            for sx in (-1, 1):
                mb.box((0.006, 0.014, 0.62), (sx * (AW / 2 - 0.003), y, 0.36), self.g_slot.mat)
                mb.box((0.02, 0.05, AH), (sx * (AW / 2 - 0.01), y - 0.15, AH / 2), self.m_wall)
            mb.box((AW, 0.03, 0.02), (0, y - 0.15, AH - 0.01), self.m_wall)
        # the wall with the round opening, and its steel collars
        mb.plate_hole(AW + 0.1, AH + 0.1, PR, WL, (0, -WL / 2, AH / 2), self.m_wall, hole=(0.0, PZ - AH / 2))
        collar = [(PR - 0.002, 0), (PR + 0.055, 0), (PR + 0.055, 0.016), (PR + 0.035, 0.03), (PR - 0.002, 0.03)]
        mb.lathe(collar, (0, -WL, PZ), self.m_door_d, rot=(PI / 2, 0, 0), segs=72, closed=True)
        mb.lathe(collar, (0, 0, PZ), self.m_door_d, rot=(-PI / 2, 0, 0), segs=72, closed=True)
        mb.torus(PR + 0.075, 0.0045, (0, -WL - 0.003, PZ), self.g_ring.mat, rot=(PI / 2, 0, 0), seg=96, sub=8)
        mb.torus(PR + 0.075, 0.0045, (0, 0.003, PZ), self.g_ring.mat, rot=(PI / 2, 0, 0), seg=96, sub=8)
        mb.obj('vault_shell', c, bevel=0.0015, segs=2)

    def cell_centre(self, i, j):
        return (-self.RW / 2 + (i + 0.5) * self.pu, (j + 0.5) * self.pz)

    def _one_box(self, mb, P, rz, rnd, led=False, front=None):
        """One safe-deposit box front. P(lx, ly, lz) maps wall-local (x along the wall, -y out of it) to world."""
        pu, pz = self.pu, self.pz
        m = front or rnd.choice(self.m_steel)
        mb.box((pu - 0.007, 0.012, pz - 0.007), P(0, -0.004, 0), m, rot=(0, 0, rz))
        mb.box((pu - 0.02, 0.003, pz - 0.02), P(0, -0.0105, 0), m, rot=(0, 0, rz))
        mb.cyl(0.0052, 0.005, P(-pu * 0.24, -0.013, -0.002), self.m_brass, segs=14, rot=(PI / 2, 0, rz), centre=True)
        mb.box((0.0012, 0.002, 0.0045), P(-pu * 0.24, -0.016, -0.002), self.m_plate, rot=(0, 0, rz))
        mb.box((0.02, 0.002, 0.0085), P(pu * 0.14, -0.0125, 0.012), self.m_plate, rot=(0, 0, rz))
        mb.box((0.024, 0.006, 0.004), P(pu * 0.14, -0.014, -0.012), self.m_door_d, rot=(0, 0, rz))
        if led:
            mb.box((0.003, 0.002, 0.003), P(pu * 0.36, -0.0125, 0.012), self.g_led.mat, rot=(0, 0, rz))

    def _boxes(self):
        c = self.c
        RW, RD = self.RW, self.RD
        rnd = random.Random(7)
        mb = MB()
        walls = [  # origin of the wall's local frame (its left end at floor level, on the wall plane), yaw, columns
            ((-RW / 2, RD, 0), 0.0, self.COLS, 'back'),
            ((-RW / 2, 0.0, 0), PI / 2, int(round(RD / self.pu)), 'left'),
            ((RW / 2, RD, 0), -PI / 2, int(round(RD / self.pu)), 'right')]
        for org, rz, cols, name in walls:
            R = Matrix.Rotation(rz, 4, 'Z')
            for i in range(cols):
                for j in range(self.ROWS):
                    if name == 'back' and (i, j) == self.drawer_cell:
                        continue
                    lx, lz = (i + 0.5) * self.pu, (j + 0.5) * self.pz

                    def P(x, y, z, lx=lx, lz=lz, R=R, org=org):
                        v = R @ Vector((lx + x, y, lz + z))
                        return (org[0] + v.x, org[1] + v.y, org[2] + v.z)
                    self._one_box(mb, P, rz, rnd, led=rnd.random() < 0.07)
        mb.obj('deposit_boxes', c, bevel=0.0012, segs=2)

    def _door(self):
        c = self.c
        PZ, PR, WL = self.PZ, self.PR, self.WALL
        hx, hy = -(PR + 0.095), -WL - 0.03
        self.hinge = empty('vault_hinge', c, (hx, hy, 0))
        mb = MB()
        prof = [(0, -0.075), (PR - 0.004, -0.075), (PR - 0.004, 0.0), (PR + 0.032, 0.0), (PR + 0.032, 0.03),
                (PR + 0.008, 0.038), (PR - 0.03, 0.038), (PR - 0.036, 0.028), (0.165, 0.028), (0.158, 0.04),
                (0.062, 0.04), (0.056, 0.056), (0, 0.056)]
        ox, oy = -hx, -WL - hy  # leaf origin in hinge space: the flange's back face sits on the wall
        mb.lathe(prof, (ox, oy, PZ), self.m_door, rot=(PI / 2, 0, 0), segs=96)
        for i in range(12):
            a = 2 * PI * (i + 0.5) / 12
            mb.cyl(0.0115, 0.012, (ox + (PR + 0.012) * math.cos(a), oy - 0.03, PZ + (PR + 0.012) * math.sin(a)),
                   self.m_door_d, segs=6, rot=(PI / 2, 0, 0))
            mb.cyl(0.006, 0.004, (ox + (PR + 0.012) * math.cos(a), oy - 0.042, PZ + (PR + 0.012) * math.sin(a)),
                   self.m_door, segs=12, rot=(PI / 2, 0, 0))
        for k in range(3):  # locking bars under the wheel
            a = k * PI / 3 + PI / 6
            mb.box((0.31, 0.007, 0.02), (ox, oy - 0.0315, PZ), self.m_door_d, rot=(0, a, 0))
        for k in range(6):
            a = k * PI / 3 + PI / 6
            mb.box((0.03, 0.016, 0.03), (ox + 0.148 * math.cos(a), oy - 0.036, PZ + 0.148 * math.sin(a)), self.m_door,
                   rot=(0, -a, 0))
        for zz in (-0.14, 0.14):  # hinge arms
            mb.box((0.14, 0.03, 0.04), (ox - PR - 0.03, oy - 0.02, PZ + zz), self.m_door_d)
            mb.cyl(0.026, 0.06, (0, 0, PZ + zz - 0.03), self.m_door, segs=24)
        self.door = mb.obj('vault_door', c, bevel=0.0018, segs=2, parent=self.hinge)
        mb = MB()
        mb.cyl(0.02, 0.62, (hx, hy, PZ - 0.31), self.m_door_d, segs=24)
        for zz in (-0.23, 0.0, 0.23):
            mb.box((0.06, 0.05, 0.05), (hx - 0.01, hy + 0.025, PZ + zz), self.m_door_d)
        mb.obj('vault_hinge_post', c, bevel=0.0015)
        # the spoked wheel (its own object so it can spin)
        self.wheel = empty('vault_wheel', c, (ox, oy - 0.056, PZ), parent=self.hinge)
        mb = MB()
        mb.cyl(0.014, 0.04, (0, 0, 0), self.m_door_d, segs=20, rot=(PI / 2, 0, 0))
        mb.lathe([(0, 0.034), (0.03, 0.034), (0.03, 0.044), (0.022, 0.052), (0, 0.052)], (0, 0, 0), self.m_brass,
                 rot=(PI / 2, 0, 0), segs=32)
        mb.torus(0.105, 0.0075, (0, -0.04, 0), self.m_door, rot=(PI / 2, 0, 0), seg=72, sub=10)
        for k in range(5):
            a = 2 * PI * k / 5 + PI / 2
            mb.cyl(0.0052, 0.1, (0.055 * math.cos(a), -0.04, 0.055 * math.sin(a)), self.m_door, segs=12,
                   rot=(0, PI / 2 - a, 0), centre=True)
            mb.sphere(0.011, (0.105 * math.cos(a), -0.04, 0.105 * math.sin(a)), self.m_brass, sub=2)
        wm = mb.obj('vault_wheel_mesh', c, bevel=0.0012, parent=self.wheel)
        self.wheel.rotation_mode = 'XYZ'

    def animate_door(self, f0, f1, open_fn, spin_fn=None):
        """open_fn(f): 0 closed .. 1 fully open (swings out toward the antechamber, hinged on the left)."""
        bake(self.hinge, 'rotation_euler', lambda f: (0, 0, -math.radians(112) * open_fn(f)), f0 - 1, f1 + 1)
        if spin_fn:
            bake(self.wheel, 'rotation_euler', lambda f: (0, spin_fn(f), 0), f0 - 1, f1 + 1)

    def _lights(self):
        c = self.c
        ct = (0, self.CARD_Y, self.CARD_Z)
        self.key = light('vault_key', 'SPOT', c, (-0.36, 0.35, 0.72), 9.0, col('#F3EEE6'), size=0.08, target=(0, self.CARD_Y - 0.1, 0.3),
                         spot=(math.radians(58), 0.8))
        self.rim = light('vault_rim', 'AREA', c, (0.44, 1.42, 0.62), 10.0, BLUE, size=0.3, target=ct)
        self.top = light('vault_top', 'AREA', c, (0, 0.8, 0.73), 1.6, col('#CFE0FF'), size=0.9, target=(0, 0.8, 0))
        self.wash = light('vault_wash', 'AREA', c, (0, self.RD - 0.45, 0.72), 2.6, col('#C4D6FF'), size=0.9, size_y=0.1,
                          target=(0, self.RD, 0.3), shadow=False)
        self.flood = light('vault_flood', 'AREA', c, (0, 0.75, 0.7), 0.0, GREEN, size=0.8, target=(0, 0.9, 0.1))
        self.ante_key = light('ante_key', 'AREA', c, (-0.45, -1.0, 0.74), 14.0, col('#FFE9CF'), size=0.4,
                              target=(0, -0.1, self.PZ))
        self.ante_rim = light('ante_rim', 'AREA', c, (0.58, -0.45, 0.5), 5.0, BLUE, size=0.3, target=(0, -0.12, self.PZ))
        self.ring_light = light('vault_ring_glow', 'POINT', c, (0, -0.3, self.PZ), 0.25, self.accent, size=0.2,
                                shadow=False)

    def aim(self, pt, key=None, rim=None):
        """Point the key and rim lights of the room at a world point."""
        for lo, e in ((self.key, key), (self.rim, rim)):
            lo.rotation_quaternion = look_quat(lo.location, pt)
            if e is not None:
                lo.data.energy = e

    def comet(self, color=GREEN):
        """A pulse of light with its own lamp, for the answer that leaves the vault."""
        self.g_comet = Glow('vault_comet', color, 70.0, tint_color=color)
        mb = MB()
        mb.sphere(0.012, (0, 0, 0), self.g_comet.mat, sub=3, scale=(1, 3.0, 1))
        self.comet_obj = mb.obj('vault_comet', self.c, bevel=0, wn=False)
        self.comet_obj.scale = (0.001, 0.001, 0.001)
        self.comet_light = light('vault_comet_light', 'POINT', self.c, (0, 0, 0), 0.0, color, size=0.02,
                                 parent=self.comet_obj)
        return self.comet_obj

    # ---------------- props

    def cards(self):
        """The stand-in (thick glass, amber edge) and the real card (pale gold). Built flat, face +Z, at the origin."""
        c = self.c
        m_glass = glass('card_glass', (0.42, 0.3, 0.14), rough=0.55, ior=1.45, thin=True)
        m_glass.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0.3
        m_glass.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 1.0
        m_glass.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value = 0.04
        self.g_edge = Glow('card_edge', AMBER, 9.0)
        self.g_tok_text = Glow('card_token_text', col('#FFD98A'), 7.0)
        m_gold = pbr('card_gold', col('#E3CB8E'), rough=0.3, metal=1.0, brushed=(1.5, 260, 260), bump_scale=1200)
        m_gold_l = pbr('card_gold_light', col('#F2E3B5'), rough=0.2, metal=1.0)
        m_gold_d = pbr('card_gold_dark', col('#6E5522'), rough=0.35, metal=1.0)
        self.g_real_text = Glow('card_real_text', AMBER, 3.0, base=col('#1E1608'), rough=0.5)
        Wc, Hc = 0.0856, 0.054
        mb = MB()
        mb.rbox((Wc, Hc, 0.003), (0, 0, 0), m_glass, 0.0035)
        self.token = mb.obj('card_token', c, bevel=0.0005, segs=2)
        mb = MB()
        mb.rframe((Wc + 0.0004, Hc + 0.0004), 0.0037, 0.0012, 0.0033, (0, 0, 0), self.g_edge.mat)
        mb.rframe((0.0125, 0.0098), 0.002, 0.0006, 0.0003, (-0.0265, 0.0085, 0.00165), self.g_tok_text.mat)
        mb.obj('card_token_edge', c, bevel=0, parent=self.token)
        text('card_token_no', '\u2022\u2022\u2022\u2022 8843', 0.0128, c, self.g_tok_text.mat, (0, -0.009, 0.00158),
             font=FONT_MONO, extrude=0.00015, parent=self.token, bold=0.00022)
        mb = MB()
        mb.rbox((Wc, Hc, 0.0022), (0, 0, 0), m_gold, 0.0035)
        mb.rbox((0.0125, 0.0098, 0.0005), (-0.0265, 0.0085, 0.00125), m_gold_l, 0.002)
        for k in (-1, 0, 1):
            mb.box((0.0125, 0.0003, 0.0002), (-0.0265, 0.0085 + k * 0.0026, 0.00156), m_gold_d)
        mb.box((0.0003, 0.0098, 0.0002), (-0.0265, 0.0085, 0.00156), m_gold_d)
        mb.rframe((Wc - 0.006, Hc - 0.006), 0.002, 0.0004, 0.0003, (0, 0, 0.0011), m_gold_d)
        self.real = mb.obj('card_real', c, bevel=0.00035, segs=2)
        text('card_real_no', '\u2022\u2022\u2022\u2022 4729', 0.0128, c, self.g_real_text.mat, (0, -0.009, 0.00112),
             font=FONT_MONO, extrude=0.00018, parent=self.real, bold=0.00022)
        for o in (self.token, self.real):
            o.rotation_mode = 'XYZ'
        # the link: a beam of light between the two cards, and a flash
        self.g_link = Glow('card_link', AMBER, 30.0)
        mb = MB()
        mb.cyl(0.0012, 1.0, (0, 0, 0), self.g_link.mat, segs=10, rot=(0, PI / 2, 0), centre=True)
        self.link = mb.obj('card_link', c, bevel=0, wn=False)
        self.g_link_ring = Glow('card_link_ring', AMBER, 14.0)
        self.g_link_ring.gain.default_value = 0.0
        mb = MB()
        mb.torus(0.05, 0.0012, (0, 0, 0), self.g_link_ring.mat, rot=(PI / 2, 0, 0), seg=96, sub=8)
        self.link_ring = mb.obj('card_link_ring', c, bevel=0, wn=False)
        self.link_ring.location = (0, self.CARD_Y - 0.02, self.CARD_Z)
        self.link_ring.scale = (0.001, 0.001, 0.001)
        self.link_light = light('card_link_light', 'POINT', c, (0, self.CARD_Y - 0.04, self.CARD_Z), 0.0, AMBER,
                                size=0.02, shadow=False)
        self.card_glow = light('card_token_glow', 'POINT', c, (0, 0, 0.02), 0.03, AMBER, size=0.02, parent=self.token,
                               shadow=False)
        return self.token, self.real

    def card_pose(self, side):
        """Resting pose of a card: side -1 = stand-in (left), +1 = real card (right). Returns (loc, euler)."""
        return (Vector((side * 0.0555, self.CARD_Y, self.CARD_Z)), (PI / 2, 0, -side * math.radians(18)))

    def drawer(self):
        """The safe-deposit drawer that slides out of the back wall (the box front left out of the wall grid)."""
        c = self.c
        i, j = self.drawer_cell
        x, z = self.cell_centre(i, j)
        self.drawer_home = Vector((x, self.RD, z))
        root = empty('drawer', c, self.drawer_home)
        mb = MB()
        rnd = random.Random(1)
        self._one_box(mb, lambda a, b, d: (a, b, d), 0.0, rnd, front=self.m_steel[2])
        w, h, L = self.pu - 0.012, self.pz - 0.014, 0.34
        lining = pbr('drawer_lining', col('#15161B'), rough=0.9)
        mb.box((w, L, 0.003), (0, L / 2, -h / 2), self.m_steel[1])
        mb.box((w - 0.006, L - 0.004, 0.001), (0, L / 2, -h / 2 + 0.002), lining)
        for sx in (-1, 1):
            mb.box((0.003, L, h), (sx * w / 2, L / 2, 0), self.m_steel[1])
        mb.box((w, 0.003, h), (0, L, 0), self.m_steel[1])
        mb.obj('drawer_mesh', c, bevel=0.0008, parent=root)
        self.drawer_obj = root
        return root

    def tile(self, loc=(-0.1, 0.8, 0.285), yaw=0.16):
        """A glass tile carrying the one-time code, with a ring of light that scans down over it."""
        c = self.c
        root = empty('code_tile', c, loc, rot=(PI / 2, 0, yaw))
        self.g_code = Glow('code_text', AMBER, 5.0, tint_color=GREEN)
        self.g_code_edge = Glow('code_edge', AMBER, 7.0, tint_color=GREEN)
        self.g_scan = Glow('code_scan', col('#FFE2A8'), 18.0, tint_color=GREEN)
        m_glass = glass('tile_glass', (1.0, 0.9, 0.7), rough=0.1, thin=True)
        mb = MB()
        mb.rbox((0.15, 0.05, 0.004), (0, 0, 0), m_glass, 0.006)
        mb.obj('tile_glass', c, bevel=0.0006, parent=root)
        mb = MB()
        mb.rframe((0.1505, 0.0505), 0.0062, 0.0012, 0.0043, (0, 0, 0), self.g_code_edge.mat)
        mb.obj('tile_edge', c, bevel=0, parent=root)
        text('tile_code', '7F3A 91C4', 0.0195, c, self.g_code.mat, (0, 0, 0.0022), font=FONT_MONO, extrude=0.0002,
             parent=root, bold=0.0003)
        mb = MB()
        mb.torus(0.092, 0.0016, (0, 0, 0), self.g_scan.mat, seg=96, sub=8)
        self.scan = mb.obj('tile_scan', c, bevel=0, wn=False)
        self.scan.location = (loc[0], loc[1], loc[2] + 0.06)
        self.scan.rotation_euler = (0.0, 0.0, 0.0)
        self.scan_light = light('tile_scan_light', 'POINT', c, (loc[0], loc[1] - 0.05, loc[2]), 0.0, AMBER, size=0.02,
                                shadow=False)
        self.tile_root = root
        self.tile_loc = Vector(loc)
        return root

    def pedestal(self, mb, x, y, r=0.06, h=0.17):
        stone = pbr('pedestal_stone', col('#1A1B20'), rough=0.2, vary=0.06, vary_scale=40)
        prof = [(0, 0), (r * 1.08, 0), (r * 1.08, 0.012), (r * 0.9, 0.022), (r * 0.82, h - 0.02), (r, h - 0.012),
                (r, h), (0, h)]
        mb.lathe(prof, (x, y, 0), stone, segs=64)
        mb.torus(r * 0.93, 0.0022, (x, y, h + 0.0004), self.m_brass, seg=72, sub=8)

    def scale(self, x=0.125, y=0.8, k=1.25):
        """A brass scale carrying stacks of gold coins, with a level meter that fills and turns green."""
        c = self.c
        h = 0.175
        mb = MB()
        self.pedestal(mb, x, y, 0.062, h)
        prof = [(0, 0), (0.044, 0), (0.044, 0.006), (0.03, 0.012), (0.009, 0.016), (0.009, 0.036), (0.013, 0.04),
                (0.045, 0.044), (0.05, 0.05), (0.05, 0.053), (0.046, 0.053), (0.044, 0.049), (0, 0.049)]
        mb.lathe([(r * k, z * k) for r, z in prof], (x, y, h), self.m_brass, segs=64)
        gold = pbr('coin_gold', col('#E2B24A'), rough=0.22, metal=1.0, vary=0.05)
        rnd = random.Random(3)
        zc = h + 0.049 * k
        coin = [(0, 0), (0.0108, 0), (0.0112, 0.0004), (0.0112, 0.0015), (0.0108, 0.0019), (0.0096, 0.0019),
                (0.0094, 0.0016), (0, 0.0016)]
        coin = [(r * k, z * k) for r, z in coin]
        for sx, sy, n in ((-0.017, -0.012, 9), (0.016, -0.014, 6), (0.0, 0.016, 13), (-0.024, 0.014, 4)):
            for i in range(n):
                mb.lathe(coin, (x + (sx + rnd.uniform(-0.0007, 0.0007)) * k, y + (sy + rnd.uniform(-0.0007, 0.0007)) * k,
                                zc + i * 0.00195 * k), gold, segs=28)
        # the level meter: a brass post behind the pan with eight segments
        mb.box((0.02 * k, 0.008 * k, 0.14 * k), (x, y + 0.058 * k, h + 0.07 * k), self.m_brass)
        mb.box((0.03 * k, 0.012 * k, 0.006 * k), (x, y + 0.058 * k, h + 0.143 * k), self.m_brass)
        mb.obj('scale', c, bevel=0.0007)
        self.g_meter = []
        for i in range(8):
            g = Glow('meter_%d' % i, AMBER, 9.0, tint_color=GREEN, base=(0.02, 0.016, 0.01))
            g.gain.default_value = 0.0
            mb = MB()
            mb.box((0.015 * k, 0.003 * k, 0.0105 * k), (x, y + 0.0535 * k, h + (0.03 + i * 0.0138) * k), g.mat)
            mb.obj('meter_%d' % i, c, bevel=0.0006)
            self.g_meter.append(g)
        self.scale_light = light('scale_light', 'POINT', c, (x, y - 0.03, h + 0.1), 0.0, AMBER, size=0.02, shadow=False)
        self.scale_top = Vector((x, y, h + 0.16 * k))
        self.scale_mid = Vector((x, y, h + 0.07 * k))
        return self.scale_mid

    def money(self, x=0.0, y=0.9):
        """A small neat pile of money on a pedestal (four notes, two coins), and the glass dome that holds it."""
        c = self.c
        h = 0.2
        R = 0.1
        mb = MB()
        self.pedestal(mb, x, y, R, h)
        paper = pbr('note_paper', col('#DCE5D2'), rough=0.75)
        ink = pbr('note_ink', col('#5F9A7A'), rough=0.7)
        ink_d = pbr('note_ink_dark', col('#2F6B4E'), rough=0.7)
        gold = pbr('coin_gold2', col('#E2B24A'), rough=0.22, metal=1.0, vary=0.05)
        rnd = random.Random(2)
        for k in range(4):
            a = math.radians(-9 + k * 6)
            z = h + 0.0008 + k * 0.0011
            ox, oy = x - 0.006 + k * 0.004, y + 0.006 - k * 0.003
            mb.box((0.128, 0.058, 0.0008), (ox, oy, z), paper, rot=(0, 0, a))
            mb.box((0.118, 0.048, 0.0003), (ox, oy, z + 0.0005), ink, rot=(0, 0, a))
            mb.box((0.108, 0.038, 0.0003), (ox, oy, z + 0.0007), paper, rot=(0, 0, a))
            R2 = Matrix.Rotation(a, 3, 'Z')
            mb.cyl(0.013, 0.0003, (ox, oy, z + 0.0009), ink_d, segs=32)
            mb.cyl(0.0095, 0.0003, (ox, oy, z + 0.0011), paper, segs=32)
            for sx in (-1, 1):
                v = R2 @ Vector((sx * 0.04, 0, 0))
                mb.box((0.012, 0.016, 0.0003), (ox + v.x, oy + v.y, z + 0.0009), ink, rot=(0, 0, a))
        coin = [(0, 0), (0.0138, 0), (0.0143, 0.0005), (0.0143, 0.0019), (0.0138, 0.0024), (0.0124, 0.0024),
                (0.0121, 0.002), (0, 0.002)]
        mb.lathe(coin, (x + 0.036, y - 0.03, h + 0.0054), gold, segs=40)
        mb.lathe(coin, (x + 0.05, y - 0.022, h + 0.0054 + 0.0024), gold, segs=40, rot=(0.12, 0.05, 0))
        mb.obj('money', c, bevel=0.00025, segs=1)
        # the dome: glass, a brass rim and a knob
        m_glass = glass('dome_glass', (0.97, 0.98, 1.0), rough=0.02, thin=True)
        Rd = 0.086
        prof_o = [(Rd, 0.0)] + [(Rd * math.cos(a), 0.03 + Rd * math.sin(a)) for a in
                                [PI / 2 * i / 20 for i in range(20)]] + [(0, 0.03 + Rd)]
        t = 0.0025
        prof_i = [(0, 0.03 + Rd - t)] + [((Rd - t) * math.cos(a), 0.03 + (Rd - t) * math.sin(a)) for a in
                                         [PI / 2 * i / 20 for i in range(19, -1, -1)]] + [(Rd - t, 0.0)]
        self.dome = empty('dome', c, (x, y, h))
        mb = MB()
        mb.lathe(prof_o + prof_i, (0, 0, 0.004), m_glass, segs=72, closed=True)
        dg = mb.obj('dome_glass', c, bevel=0, parent=self.dome)
        dg.visible_shadow = False
        mb = MB()
        mb.lathe([(Rd - 0.004, 0), (Rd + 0.005, 0), (Rd + 0.005, 0.005), (Rd + 0.002, 0.009), (Rd - 0.004, 0.009)],
                 (0, 0, 0), self.m_brass, segs=72, closed=True)
        mb.lathe([(0, 0), (0.008, 0), (0.006, 0.004), (0.004, 0.006), (0.009, 0.012), (0.009, 0.017), (0, 0.02)],
                 (0, 0, 0.034 + Rd), self.m_brass, segs=32)
        mb.obj('dome_rim', c, bevel=0.0006, parent=self.dome)
        self.g_hold = Glow('hold_ring', AMBER, 7.0)
        self.g_hold.gain.default_value = 0.0
        mb = MB()
        mb.torus(Rd + 0.0085, 0.0022, (x, y, h + 0.0026), self.g_hold.mat, seg=96, sub=8)
        mb.obj('hold_ring', c, bevel=0, wn=False)
        self.hold_light = light('hold_light', 'POINT', c, (x, y - 0.06, h + 0.05), 0.0, AMBER, size=0.03, shadow=False)
        self.hold_light.data.specular_factor = 0.0
        self.money_pt = Vector((x, y, h + 0.03))
        self.dome_top = Vector((x, y, h + 0.03 + Rd + 0.03))
        return self.dome


# ================================================================ SET 3: the cafe counter (reader, cash drawer)

def wood(name, a='#1C120C', b='#33211A', rough=0.3):
    m, n, l = _new_mat(name)
    bs = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.8, 9, 9)
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.0
    nz.inputs['Detail'].default_value = 8
    nz.inputs['Distortion'].default_value = 1.2
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.inputs[6].default_value = col(a)
    mx.inputs[7].default_value = col(b)
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    l.new(nz.outputs['Fac'], mx.inputs[0])
    l.new(mx.outputs[2], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Coat Weight'].default_value = 0.4
    bs.inputs['Coat Roughness'].default_value = 0.12
    return m


class Counter:
    """The cafe counter at real scale: a wooden top (z = 0), soft cafe lights far behind, and on request the
    payment reader and the cash drawer."""

    def __init__(self):
        self.c = coll('counter')
        c = self.c
        mb = MB()
        mb.rbox((2.4, 1.3, 0.05), (0, 0.25, -0.025), wood('counter_wood'), 0.03)
        mb.obj('counter_top', c, bevel=0.004, segs=3)
        mb = MB()
        mb.box((14, 14, 0.02), (0, 0, -0.9), pbr('counter_floor', (0.005, 0.005, 0.006), rough=0.6))
        mb.obj('counter_floor', c, bevel=0)
        # cafe lights far behind, to melt into bokeh
        rnd = random.Random(5)
        self.g_bokeh = Glow('bokeh', WARM, 22.0)
        self.g_bokeh2 = Glow('bokeh_amber', col('#FFD9A8'), 16.0)
        mb = MB()
        for i in range(20):
            mb.sphere(rnd.uniform(0.008, 0.02), (rnd.uniform(-1.3, 1.3), rnd.uniform(1.6, 3.2), rnd.uniform(0.25, 1.0)),
                      self.g_bokeh.mat if i % 3 else self.g_bokeh2.mat, sub=2)
        mb.obj('bokeh_lights', c, bevel=0, wn=False)
        # a cup and saucer, out of focus
        cer = pbr('ceramic', col('#E9E4DA'), rough=0.18)
        mb = MB()
        mb.lathe([(0, 0), (0.07, 0), (0.075, 0.004), (0.072, 0.008), (0.03, 0.006), (0, 0.006)], (-0.4, 0.42, 0), cer, segs=48)
        mb.lathe([(0, 0.006), (0.022, 0.006), (0.026, 0.012), (0.04, 0.06), (0.041, 0.066), (0.038, 0.066), (0.036, 0.06),
                  (0.024, 0.016), (0, 0.014)], (-0.4, 0.42, 0), cer, segs=48)
        mb.torus(0.016, 0.0035, (-0.355, 0.42, 0.04), cer, rot=(PI / 2, 0, 0), seg=24, sub=8)
        mb.cyl(0.0355, 0.002, (-0.4, 0.42, 0.052), pbr('coffee', col('#2A150B'), rough=0.1), segs=32)
        mb.obj('cup', c, bevel=0.0008)
        self.key = light('counter_key', 'AREA', c, (-0.55, -0.35, 0.75), 55.0, col('#FFE2BE'), size=0.6, target=(0, 0, 0.03))
        self.rim = light('counter_rim', 'AREA', c, (0.5, 0.6, 0.35), 22.0, BLUE, size=0.3, target=(0, 0, 0.04))
        self.fill = light('counter_fill', 'AREA', c, (0.4, -0.7, 0.4), 3.0, col('#9FB4E0'), size=0.8, target=(0, 0, 0.03))

    def reader(self, loc=(0, 0, 0), yaw=0.0):
        """The payment reader: about 80 x 170 x 60 mm, a slight wedge, screen on top, pad below, contactless
        symbol above the screen. Returns the root; screen states and lights are kept on self."""
        c = self.c
        root = empty('reader', c, loc, rot=(0, 0, yaw))
        soft = pbr('reader_body', col('#1B1C20'), rough=0.6, bump=0.25, bump_scale=2500)
        gloss = pbr('reader_gloss', (0.004, 0.004, 0.005), rough=0.06)
        rubber = pbr('reader_key', col('#2C2E34'), rough=0.5)
        rubber_d = pbr('reader_foot', col('#0C0C0E'), rough=0.7)
        printc = pbr('reader_print', col('#C9CDD4'), rough=0.5)
        Wd, Ln, hf, hb = 0.08, 0.17, 0.032, 0.06
        mb = MB()
        faces = mb.rbox((Wd, Ln, hb), (0, 0, hb / 2), soft, 0.012)
        for v in {v for f in faces for v in f.verts}:
            if v.co.z > hb / 2:
                v.co.z = hf + (hb - hf) * (v.co.y + Ln / 2) / Ln
        mb.rbox((Wd + 0.002, Ln + 0.002, 0.004), (0, 0, 0.002), rubber_d, 0.013)
        mb.rframe((Wd + 0.0006, Ln + 0.0006), 0.0123, 0.001, 0.0012, (0, 0, 0.018), gloss)
        mb.box((0.058, 0.003, 0.0035), (0, -Ln / 2 - 0.0002, 0.013), gloss)
        mb.obj('reader_body', c, bevel=0.0035, segs=4, parent=root)
        alpha = math.atan2(hb - hf, Ln)
        deck = empty('reader_deck', c, (0, 0, (hf + hb) / 2 + 0.0002), parent=root, rot=(alpha, 0, 0))
        self.g_screen = Glow('reader_screen', col('#101B33'), 1.6, tint_color=col('#0D3A22'))
        self.g_amount = Glow('reader_amount', (1, 1, 1), 3.2)
        self.g_ok = Glow('reader_ok', GREEN, 6.0)
        self.g_led = Glow('reader_led', col('#3A4A66'), 1.0, tint_color=GREEN)
        mb = MB()
        sy = 0.027
        mb.rbox((0.068, 0.056, 0.0012), (0, sy, 0.0003), gloss, 0.004)
        mb.rbox((0.061, 0.047, 0.0003), (0, sy, 0.001), self.g_screen.mat, 0.002)
        for i, xx in enumerate((-0.027, -0.019, 0.019, 0.027)):
            mb.cyl(0.0013, 0.0008, (xx, 0.0705, 0.0), self.g_led.mat, segs=12)
        for k, R_ in enumerate((0.0032, 0.0056, 0.008, 0.0104)):
            mb.torus(R_, 0.00065, (-0.0055, 0.0705, 0.0003), printc, seg=28, sub=6, arc=(-0.78, 0.78))
        # number pad
        for r in range(4):
            for q in range(3):
                kx, ky = (q - 1) * 0.0215, -0.0135 - r * 0.0162
                mb.rbox((0.0175, 0.0122, 0.0032), (kx, ky, 0.0012), rubber, 0.003)
        mb.obj('reader_deck_mesh', c, bevel=0.0005, segs=2, parent=deck)
        labels = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '', '0', '']
        for i, lab in enumerate(labels):
            r, q = divmod(i, 3)
            kx, ky = (q - 1) * 0.0215, -0.0135 - r * 0.0162
            if lab:
                text('key_' + lab, lab, 0.0072, c, printc, (kx, ky - 0.0002, 0.0029), parent=deck)
            else:
                mbb = MB()
                mbb.rframe((0.007, 0.007), 0.0034, 0.0008, 0.0002, (kx, ky, 0.0029), printc)
                mbb.obj('key_ring', c, bevel=0, parent=deck)
        # screen states: A = the amount, B = the tick and APPROVED
        self.state_a = empty('screen_amount', c, (0, sy, 0.0013), parent=deck)
        text('amount', '$4.50', 0.0205, c, self.g_amount.mat, (0, 0.0, 0), parent=self.state_a, extrude=0.00005)
        self.state_b = empty('screen_ok', c, (0, sy, 0.0013), parent=deck)
        mb = MB()
        mb.box((0.0095, 0.0036, 0.0002), (-0.0058, 0.0085, 0), self.g_ok.mat, rot=(0, 0, -PI / 4))
        mb.box((0.0195, 0.0036, 0.0002), (0.0036, 0.0118, 0), self.g_ok.mat, rot=(0, 0, math.radians(52)))
        mb.obj('tick', c, bevel=0, parent=self.state_b)
        text('approved', 'APPROVED', 0.0102, c, self.g_ok.mat, (0, -0.0125, 0), parent=self.state_b, extrude=0.00005,
             spacing=1.08)
        self.state_b.scale = (0.001, 0.001, 0.001)
        self.screen_light = light('reader_screen_light', 'POINT', c, (0, sy, 0.03), 0.02, (0.6, 0.7, 1.0), size=0.03,
                                  parent=deck, shadow=False)
        # two rings of light that pulse off the reader on the beep
        self.rings = []
        for i in range(2):
            g = Glow('reader_ring_%d' % i, GREEN, 14.0)
            g.gain.default_value = 0.0
            mb = MB()
            mb.torus(0.05, 0.0011, (0, 0, 0), g.mat, seg=96, sub=8)
            o = mb.obj('reader_ring_%d' % i, c, bevel=0, wn=False, parent=deck)
            o.location = (0, 0.0, 0.004)
            self.rings.append((o, g))
        self.reader_root, self.reader_deck = root, deck
        self.reader_screen_pt = lambda: deck.matrix_world @ Vector((0, sy, 0.0))
        return root

    def animate_reader(self, f0, f1, beep):
        """Before `beep` the screen shows the amount; on it, it flips to the tick and APPROVED, and rings pulse off."""
        bake_xform(self.state_a, f0, f1, scale=lambda f: 1.0 if f < beep else 0.001)
        bake_xform(self.state_b, f0, f1, scale=lambda f: 0.001 if f < beep else 0.82 + 0.18 * spring(f, beep - 1, 2.2, 9))
        bake_sock(self.g_screen.tint, lambda f: 1.0 if f >= beep else 0.0, f0, f1)
        bake_sock(self.g_screen.gain, lambda f: 1.0 + 2.5 * flare(f, beep, 1, 8), f0, f1)
        bake_sock(self.g_led.tint, lambda f: 1.0 if f >= beep else 0.0, f0, f1)
        bake_sock(self.g_led.gain, lambda f: 1.0 if f < beep else 9.0, f0, f1)
        bake(self.screen_light.data, 'energy', lambda f: 0.02 if f < beep else 0.05 + 0.35 * flare(f, beep, 1, 9), f0, f1)
        bake(self.screen_light.data, 'color', lambda f: (0.6, 0.7, 1.0) if f < beep else GREEN[:3], f0, f1)
        for i, (o, g) in enumerate(self.rings):
            st = beep + i * 6
            bake_xform(o, f0 - 1, f1 + 1, scale=lambda f, st=st: 0.001 if (f < st or f > st + 14) else 0.5 + 0.95 * ease_out(f, st, st + 18, 2.2))
            bake_sock(g.gain, lambda f, st=st: 0.0 if f < st else 0.6 * (1 - ramp(f, st, st + 14)) ** 2, f0, f1)

    def cash_drawer(self, loc=(0, 0, 0)):
        """A cash drawer: a black steel case and a tray that slides out toward -y, every compartment empty."""
        c = self.c
        root = empty('cash_drawer', c, loc)
        steel = pbr('till_steel', col('#141518'), rough=0.42, metal=0.6, bump=0.2, bump_scale=1800)
        insert = pbr('till_insert', col('#5F5B54'), rough=0.55)
        insert_d = pbr('till_insert_dark', col('#45423D'), rough=0.6)
        wire = pbr('till_wire', col('#B9BDC4'), rough=0.25, metal=1.0)
        brass = pbr('till_brass', col('#C9A24A'), rough=0.25, metal=1.0)
        Wd, D, Hh = 0.42, 0.44, 0.105
        mb = MB()
        mb.box((Wd, D, 0.004), (0, 0, Hh - 0.002), steel)
        mb.box((Wd, D, 0.004), (0, 0, 0.002), steel)
        for sx in (-1, 1):
            mb.box((0.004, D, Hh), (sx * (Wd / 2 - 0.002), 0, Hh / 2), steel)
        mb.box((Wd, 0.004, Hh), (0, D / 2 - 0.002, Hh / 2), steel)
        mb.obj('till_case', c, bevel=0.0015, segs=2, parent=root)
        tray = empty('till_tray', c, (0, 0, 0), parent=root)
        mb = MB()
        tw, td, th = Wd - 0.014, D - 0.02, 0.07
        y0 = -D / 2  # front plane
        mb.box((Wd - 0.002, 0.014, Hh - 0.006), (0, y0 - 0.005, Hh / 2), steel)
        mb.cyl(0.009, 0.004, (0.13, y0 - 0.012, Hh / 2), brass, segs=24, rot=(PI / 2, 0, 0), centre=True)
        mb.box((0.002, 0.003, 0.008), (0.13, y0 - 0.0142, Hh / 2), steel)
        mb.box((0.16, 0.004, 0.004), (-0.04, y0 - 0.0122, Hh * 0.74), pbr('till_slot', (0.002, 0.002, 0.002), rough=0.3))
        mb.box((0.12, 0.012, 0.006), (0, y0 - 0.012, 0.012), steel)
        mb.box((tw, td, 0.003), (0, y0 + td / 2 + 0.002, 0.012), steel)
        for sx in (-1, 1):
            mb.box((0.003, td, th), (sx * (tw / 2), y0 + td / 2 + 0.002, 0.012 + th / 2), steel)
        mb.box((tw, 0.003, th), (0, y0 + td + 0.002, 0.012 + th / 2), steel)
        # the insert: five coin cups in front, five note bays behind, all empty
        iw, zi = tw - 0.008, 0.0135
        yc0, yc1, yn1 = y0 + 0.012, y0 + 0.15, y0 + td - 0.004
        mb.box((iw, yn1 - yc0, 0.004), (0, (yc0 + yn1) / 2, zi + 0.002), insert)
        for k in range(6):
            xx = -iw / 2 + iw * k / 5
            mb.box((0.005, yn1 - yc0, 0.05), (xx, (yc0 + yn1) / 2, zi + 0.025), insert)
        for yy in (yc0, yc1, yn1):
            mb.box((iw, 0.005, 0.05), (0, yy, zi + 0.025), insert)
        for k in range(5):
            xx = -iw / 2 + iw * (k + 0.5) / 5
            bw = iw / 5 - 0.005
            # scooped front of each coin cup
            mb.box((bw, 0.05, 0.004), (xx, yc0 + 0.022, zi + 0.014), insert_d, rot=(math.radians(-32), 0, 0))
            # the spring clip of each note bay
            mb.box((0.006, 0.15, 0.003), (xx, yc1 + 0.11, zi + 0.02), wire, rot=(math.radians(-6), 0, 0))
            mb.cyl(0.005, 0.03, (xx, yc1 + 0.035, zi + 0.012), wire, segs=14, rot=(0, PI / 2, 0), centre=True)
            mb.box((0.03, 0.02, 0.022), (xx, yn1 - 0.012, zi + 0.03), insert_d)
        mb.obj('till_tray_mesh', c, bevel=0.0016, segs=2, parent=tray)
        self.tray = tray
        self.tray_centre = lambda: tray.matrix_world @ Vector((0, y0 + td * 0.42, 0.05))
        self.till_root = root
        return root
