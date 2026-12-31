"""fde_lib: the shared miniature world of the "forward deployed engineer" reel (shots import this, nothing else).

Everything is procedural. Units: one pawn is 1 unit tall. +x is right, the camera normally looks from -y toward +y,
z is up. Mesa tops are z = 0, so anything placed at z = 0 stands on a mesa (or on the bridge).

USAGE (a whole shot):

    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import fde_lib as L

    sh = L.Shot('bridge', 120)                       # name, frame count; parses --frames/--scale/--still/--encode
    W = L.GapWorld()                                 # ground, two mesas, canyon, haze, accent lights  (W.c = collection)
    L.lighting(W.c, target=(0, 0, 0), size=11)       # warm key, blue rim, soft fill
    eng = L.pawn('engineer', W.c, loc=W.spot('left', 0.5, 0.0))
    fde = L.pawn('fde', W.c, loc=W.spot('left', 0.8, 0.0))
    W.bridge(lambda f: L.ease(f, 10, 70), 0, 119)    # or W.bridge(0.6) for a fixed state
    L.hop(fde, [W.spot('left', 0.8, 0), W.spot('right', -0.8, 0)], 40, 110)
    L.nod(eng, at=80)
    cam = L.camera('cam', W.c)
    L.bake_cam(cam, lambda f: dict(pos=(0, -17, 6.5), look=(0, 0, -0.6), lens=70, fstop=4, focus=fde.head_world(),
                                   rise=120), 0, 119)
    sh.segment(0, 119, cam, [W.c])
    sh.marker('fde', fde.head)                       # object or fn(frame) -> world point
    sh.setup(); L.atmosphere(sh.sc); L.compositor(sh.sc)
    sh.render()

    blender -b -P bridge.py -- --still 0 60 --scale 50      # look at stills first
    blender -b -P bridge.py -- --encode                     # frames (resumable), markers, mp4

API
  Palette (scene-linear RGBA): AMBER #F5B437, BLUE #4C8DFF, GREEN #3DDC84, RED #FF5A5A, BG #0B0B0E, IVORY, CHARCOAL,
      WARMWHITE, WARM.  col('#RRGGBB'), mixc(a, b, t).
  Easing: clamp, smooth, smoother, ramp(f,a,b), ease(f,a,b), ease_in, ease_out, lerp, vlerp, flare(f,hit),
      spring(f,start), spline([(frame, value)]) -> fn(frame).
  Scene: reset(), coll(name), empty(name, c, loc, parent, rot), look_quat(pos, target),
      light(name, kind, c, loc, energy, color, size, target=..., shadow=..., spot=...),
      camera(name, c, lens=85, mini=MINI)   depth of field in the tilt-shift miniature style (see MINI),
      aim(cam, pos, look, lens=85, fstop=4, focus=None, rise=0)   static camera,
      bake_cam(cam, fn, f0, f1)   fn(f) -> dict(pos, look, lens, fstop, focus[, roll, rise]).
  Materials: pbr(name, color, rough, metal, vary, brushed, bump, **principled), glass(name, color, rough, ior, thin),
      lacquer(name, color) glossy game-piece lacquer, brushed_metal(name, color), frosted(name, color),
      emissive(name, color, strength) -> Glow (use .mat; bake .gain / .tint), board_mat(), rock_mat(),
      Lacquer(name, color, to) the pawn material (sockets .blend, .glow).
  Mesh: MB() collects box/bb/cyl/sphere/torus/prism/rbox/rframe/lathe/quad, then .obj(name, c, bevel=...).
      text(name, body, size, c, mat, ...), Path(pts, radii) with .at(s), .ribbon(mb, width, z, mat).
  Baking (per-frame keys, so motion blur works): bake(target, 'path', fn, f0, f1), bake_sock(socket, fn, f0, f1),
      bake_glow(glow, f0, f1, gain=fn, tint=fn), bake_xform(obj, f0, f1, loc=fn, rot=fn, scale=fn).
  Figures: pawn(kind, c, loc, scale=1, briefcase=False, morph=False, glow=None, name=None) -> Pawn
      kind: 'engineer' (blue), 'business' (ivory), 'consultant' (ivory, charcoal collar, optional briefcase),
            'fde' (amber, inner glow, casts a faint amber light).
      Pawn: .root (animate location here; origin = centre of the base), .tilt (lean pivot), .body, .head (empty at
            the head centre, for markers), .case (briefcase or None), .light, .mat,
            .set_glow(v), .set_blend(t), .bake_glow(fn, f0, f1), .bake_blend(fn, f0, f1), .head_world().
            morph=True on an 'engineer' gives it the amber light too: bake_blend 0 -> 1 turns blue into fde amber.
      hop(pawn, points, f0, f1, hops=None, height=0.3, lean=0.16)   walk along points in little arcs with a lean
      hop_fn(points, f0, f1, ...) -> fn(f) -> (loc, euler, scale)   the same motion, to combine yourself
      nod(pawn, at, amp=0.22, dur=16, times=1, toward=(0, -1))      a nod (toward the camera by default)
      tilt(pawn, f0, f1, angle=0.2, toward=(1, 0), ramp_frames=8)   lean toward something, hold, come back
  World: GapWorld(mesa=(4.2, 7.0, 2.6), gap=3.4, depth=9.0, haze=1.0, accents=1.0, seed=3, edge_glow=True)
      .c collection, .left / .right (x0, x1, y0, y1 of the flat tops), .spot(side, u, v) -> point on a top
      (u, v in -1..1), .gap, .span, .ground_z, .bridge(progress[, f0, f1]) progress 0..1 or fn(frame),
      .bridge_tip(progress) -> world point of the building front, .accent (dict of the accent lights),
      .g_edge (dict side -> Glow of the edge inlay), .haze_density (socket).
  Look: lighting(c, target, size, key=1, rim=1, fill=1) -> dict(key, rim, fill),
      atmosphere(sc, mist=(start, depth), world=1.0), setup_render(sc, engine='eevee', scale=100, samples=32),
      compositor(sc, bloom=..., mist=..., top=..., bottom=..., vignette=...): bloom, distance fade to BG, dark calm
      caption strip (top 330 px) and host area (bottom third), vignette to #0B0B0E.
  Shot(name, frames): .segment(f0, f1, cam, [collections], exposure=0), .marker(name, obj_or_fn, f0, f1), .setup(),
      .render().  Frames -> studio/out/blender/<shot>/NNNN.png (existing frames are skipped), markers ->
      studio/src/reels/fde-archetype/shots/<shot>.markers.json, clip (--encode) ->
      studio/public/fde-archetype/shots/<shot>.mp4.  Every rendered frame is checked: an empty or flat frame is
      deleted and the script exits with status 3.
      render_still(sc, cam, path, scale=50) for one-off stills, check_frame(path) -> (ok, info).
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
from mathutils import noise as mnoise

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
RED = col('#FF5A5A')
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
    o.empty_display_size = 0.1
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


# ---------------------------------------------------------------- materials

def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


def pbr(name, color, rough=0.5, metal=0.0, vary=0.0, vary_scale=6.0, brushed=None, bump=0.0, bump_scale=20.0,
        bump_dist=0.01, **kw):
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
        bp.inputs['Distance'].default_value = bump_dist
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

    def obj(self, name, c, bevel=0.01, segs=2, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, angle=38, wn=True):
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

def fillet_path(pts, radii, step=0.05):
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
    def __init__(self, pts, radii, step=0.05):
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


# ---------------------------------------------------------------- camera (tilt-shift miniature)

MINI = 20.0
"""The world is shot as if one unit were 1/MINI metres (a pawn is a 5 cm game piece). camera() scales the lens and
the sensor together by MINI: the field of view is that of the lens you ask for, the depth of field is that of a macro
shot of a tabletop. Give lens and fstop as for a real camera (85 mm, f/2.8 to f/11); focus must be farther than
lens * MINI / 1000 units (1.7 units for 85 mm)."""


def camera(name, c, lens=85, clip=(0.05, 600), mini=MINI):
    d = bpy.data.cameras.new(name)
    d['mini'] = float(mini)
    d.sensor_width = 36 * mini
    d.lens = lens * mini
    d.clip_start, d.clip_end = clip
    d.dof.use_dof = True
    d.dof.aperture_blades = 0
    o = bpy.data.objects.new(name, d)
    o.rotation_mode = 'QUATERNION'
    c.objects.link(o)
    return o


def _cam_set(cam, d, prev=None):
    pos = Vector(d['pos'])
    q = look_quat(pos, d['look'], d.get('roll', 0.0))
    if prev is not None and prev.dot(q) < 0:
        q.negate()
    cam.location = pos
    cam.rotation_quaternion = q
    cd = cam.data
    cd.lens = d.get('lens', 85) * cd.get('mini', 1.0)
    fo = d.get('focus', d['look'])
    if fo is None:
        fo = d['look']
    dist = fo if isinstance(fo, (int, float)) else (Vector(fo) - pos).dot((Vector(d['look']) - pos).normalized())
    cd.dof.focus_distance = max(dist, cd.lens / 1000.0 * 1.05)
    cd.dof.aperture_fstop = d.get('fstop', 4.0)
    cd.shift_y = -d.get('rise', 0.0) / H  # raise the picture by this many pixels (the stage centre is above centre)
    return q


def aim(cam, pos, look, lens=85, fstop=4.0, focus=None, rise=0.0, roll=0.0):
    """Static camera: place, point, focus (a world point or a distance; default the look point)."""
    _cam_set(cam, dict(pos=pos, look=look, lens=lens, fstop=fstop, focus=focus, rise=rise, roll=roll))
    return cam


def bake_cam(cam, fn, f0, f1):
    """fn(f) -> dict(pos, look, lens, fstop, focus[, roll, rise]). `focus` is a world point or a distance, `rise`
    lifts the picture by that many pixels. Keys go one frame beyond each end so the first and last frames keep
    their motion blur."""
    prev = None
    for f in range(f0 - 1, f1 + 2):
        prev = _cam_set(cam, fn(f), prev).copy()
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_quaternion', frame=f)
        cam.data.keyframe_insert('lens', frame=f)
        cam.data.dof.keyframe_insert('focus_distance', frame=f)
        cam.data.dof.keyframe_insert('aperture_fstop', frame=f)
        cam.data.keyframe_insert('shift_y', frame=f)


# ---------------------------------------------------------------- render settings, atmosphere, compositor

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
        ee.volumetric_tile_size = '8'
        ee.volumetric_samples = 48
        ee.use_volumetric_shadows = False
        ee.volumetric_start = 0.5
        ee.volumetric_end = 90.0


def atmosphere(sc, mist=(16.0, 34.0), world=1.0):
    """The dark studio air: the world colour, and the distance range (start, depth, in units from the camera) over
    which compositor() fades everything into the reel's background colour."""
    w = sc.world
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = BG_LINEAR
    bg.inputs['Strength'].default_value = world
    w.mist_settings.start, w.mist_settings.depth = mist
    w.mist_settings.falloff = 'QUADRATIC'
    for vl in sc.view_layers:
        vl.use_pass_mist = True


BG_LINEAR = (0.0105, 0.0102, 0.0128, 1)  # measured: renders as #0B0B0E through AgX medium-high contrast


def compositor(sc, bloom=0.5, bloom_size=0.55, threshold=0.95, top=(0.79, 0.885), bottom=(0.36, 0.10),
               zone_dark=1.0, vignette=0.4, mist=0.92):
    """Bloom, a fade of distant things into the background colour (the mist range set by atmosphere()), a soft pull
    toward the background in the caption strip (top) and the host area (bottom), and a vignette.
    top/bottom are (start, full) in normalised image height (0 = bottom)."""
    for vl in sc.view_layers:
        vl.use_pass_mist = True
    ng = bpy.data.node_groups.new('FdeComp', 'CompositorNodeTree')
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    n, l = ng.nodes, ng.links
    rl = n.new('CompositorNodeRLayers')
    try:
        rl.scene = sc
    except Exception:
        pass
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

    def math2(op, a=None, b=None, clampit=False):
        nd = n.new('ShaderNodeMath')
        nd.operation = op
        nd.use_clamp = clampit
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                l.new(v, nd.inputs[i])
        return nd

    def mr(a, b):
        m = n.new('ShaderNodeMapRange')
        m.interpolation_type = 'SMOOTHSTEP'
        m.inputs['From Min'].default_value = a
        m.inputs['From Max'].default_value = b
        m.inputs['To Min'].default_value = 0.0
        m.inputs['To Max'].default_value = 1.0
        l.new(sx.outputs[1], m.inputs['Value'])
        return m.outputs['Result']

    zs = math2('MULTIPLY', math2('MAXIMUM', mr(*top), mr(*bottom)).outputs[0], zone_dark)
    em = n.new('CompositorNodeEllipseMask')
    em.inputs['Size'].default_value = (1.25, 1.0, 0) if len(em.inputs['Size'].default_value) == 3 else (1.25, 1.0)
    bl = n.new('CompositorNodeBlur')
    bl.inputs['Size'].default_value = (260, 260) if len(bl.inputs['Size'].default_value) == 2 else (260, 260, 0)
    l.new(em.outputs['Mask'], bl.inputs['Image'])
    vs = math2('MULTIPLY', math2('SUBTRACT', 1.0, bl.outputs['Image']).outputs[0], vignette)
    fac = math2('MAXIMUM', zs.outputs[0], vs.outputs[0])
    # distance fade first (under the bloom threshold nothing changes), then zones and vignette
    mm = math2('MULTIPLY', None, mist, True)
    mm.inputs[0].default_value = 0.0
    try:
        l.new(rl.outputs['Mist'], mm.inputs[0])
    except Exception as e:  # no mist pass: carry on without the distance fade
        print('compositor: no mist pass (%s)' % e)
    m0 = n.new('ShaderNodeMix')
    m0.data_type = 'RGBA'
    l.new(mm.outputs[0], m0.inputs[0])
    l.new(gl.outputs['Image'], m0.inputs[6])
    m0.inputs[7].default_value = BG_LINEAR
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(fac.outputs[0], mix.inputs[0])
    l.new(m0.outputs[2], mix.inputs[6])
    mix.inputs[7].default_value = BG_LINEAR
    out = n.new('NodeGroupOutput')
    l.new(mix.outputs[2], out.inputs[0])
    sc.compositing_node_group = ng
    return {'glare': gl, 'mix': mix, 'zone': zs, 'vig': vs, 'mist': mm}


# ---------------------------------------------------------------- frame check, stills, the shot driver

def check_frame(path, min_range=0.02, min_peak=0.06):
    """(ok, info) for a rendered PNG. Not ok if the file is missing or tiny, or the picture is empty or flat (one
    colour, or all near-black), which is what a GPU out-of-memory render writes."""
    import numpy as np
    if not os.path.exists(path) or os.path.getsize(path) < 1000:
        return False, 'missing or tiny file'
    try:
        img = bpy.data.images.load(path, check_existing=False)
        n = img.size[0] * img.size[1]
        if n == 0:
            bpy.data.images.remove(img)
            return False, 'zero-size image'
        px = np.empty(n * img.channels, dtype=np.float32)
        img.pixels.foreach_get(px)
        ch = img.channels
        bpy.data.images.remove(img)
    except Exception as e:
        return False, 'unreadable (%s)' % e
    lum = px.reshape(-1, ch)[::5, :3].mean(axis=1)
    lo, hi = float(np.percentile(lum, 0.5)), float(np.percentile(lum, 99.5))
    info = 'range %.3f..%.3f, peak %.3f, mean %.3f' % (lo, hi, float(lum.max()), float(lum.mean()))
    return (hi - lo) >= min_range and float(lum.max()) >= min_peak, info


def render_still(sc, cam, path, scale=None, check=True):
    """Render the current frame through `cam` to `path` (PNG). Returns seconds. Exits with status 3 on a flat frame."""
    sc.camera = cam
    if scale:
        sc.render.resolution_percentage = scale
    sc.render.filepath = path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t0
    ok, info = check_frame(path) if check else (True, '')
    print('STILL %.2fs  %s  -> %s' % (dt, info, path), flush=True)
    if not ok:
        print('ERROR: empty or flat frame: %s (%s)' % (path, info), flush=True)
        sys.exit(3)
    return dt


REEL = 'fde-archetype'


class Shot:
    """Arguments, camera segments (hard cuts inside a shot), markers, resumable checked rendering, encoding.

    Arguments after `--`: --frames A B (inclusive), --scale 25|50|100, --still N [N ...], --out DIR, --engine
    eevee|cycles, --samples N, --encode, --no-markers, --markers-only, --allow-flat, --save-blend FILE."""

    def __init__(self, name, frames, reel=REEL):
        self.name, self.frames, self.reel = name, frames, reel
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
        ap.add_argument('--allow-flat', action='store_true')
        ap.add_argument('--save-blend', default=None)
        self.args, self.extra_args = ap.parse_known_args(argv)
        self.sc = reset()
        self.segments = []
        self.exposure_fn = None
        self.markers = {}
        self.sets = []
        self.sec_per_frame = None

    @property
    def markers_path(self):
        return os.path.join(STUDIO, 'src', 'reels', self.reel, 'shots', self.name + '.markers.json')

    @property
    def clip_path(self):
        return os.path.join(STUDIO, 'public', self.reel, 'shots', self.name + '.mp4')

    def setup(self):
        setup_render(self.sc, self.args.engine, self.args.scale, self.args.samples)
        atmosphere(self.sc)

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
        path = self.markers_path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as fh:
            json.dump({'fps': FPS, 'frames': self.frames, 'markers': out}, fh, separators=(',', ':'))
        print('markers ->', path)

    def _checked(self, fp):
        if self.args.allow_flat:
            return
        ok, info = check_frame(fp)
        if not ok:
            try:
                os.remove(fp)  # so a resumed render does not skip it
            except OSError:
                pass
            print('ERROR: empty or flat frame %s (%s). Usually the GPU ran out of memory: wait for other renders, '
                  'then run again (finished frames are kept). --allow-flat skips this check.' % (fp, info), flush=True)
            sys.exit(3)

    def render(self):
        a = self.args
        os.makedirs(a.out, exist_ok=True)
        if a.save_blend:
            bpy.ops.wm.save_as_mainfile(filepath=a.save_blend)
        if a.still is not None:
            for f in a.still:
                self.sc.frame_set(f)
                self._apply(f)
                fp = os.path.join(a.out, 'still_%s_%03d_s%d.png' % (self.name, f, a.scale))
                self.sc.render.filepath = fp
                t0 = time.time()
                bpy.ops.render.render(write_still=True)
                print('STILL %d  %.2fs -> %s' % (f, time.time() - t0, fp), flush=True)
                self._checked(fp)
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
            self._checked(fp)
            self.sec_per_frame = (time.time() - t_all) / n
            print('FRAME %d  %.2fs  (avg %.2fs over %d)' % (f, time.time() - t0, self.sec_per_frame, n), flush=True)
        if a.encode:
            missing = [f for f in range(self.frames) if not os.path.exists(os.path.join(a.out, '%04d.png' % f))]
            if missing:
                print('ERROR: cannot encode, missing frames: %s' % missing[:20], flush=True)
                sys.exit(4)
            dst = self.clip_path
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            subprocess.check_call([
                'ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-start_number', '0', '-i',
                os.path.join(a.out, '%04d.png'), '-frames:v', str(self.frames), '-vf',
                ('scale=%d:%d:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p,'
                 'setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv') % (W, H),
                '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', '-g', '15', '-colorspace', 'bt709',
                '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart',
                '-an', dst])
            print('encoded ->', dst)


# ================================================================ shared materials

def lacquer(name, color, rough=0.2):
    """Glossy lacquered game-piece paint: a coloured base under a clear coat."""
    return pbr(name, color, rough=rough, Coat_Weight=1.0, Coat_Roughness=0.03, Coat_IOR=1.6)


def brushed_metal(name='brushed_metal', color=None, rough=0.32):
    return pbr(name, color or col('#8C9099'), rough=rough, metal=1.0, brushed=(1, 1, 40), bump_scale=30, bump=0.08,
               bump_dist=0.004)


def frosted(name='frosted_glass', color=(0.9, 0.95, 1.0), rough=0.35):
    return glass(name, color, rough=rough)


def emissive(name, color, strength=4.0, **kw):
    """A Glow: use .mat on geometry, bake .gain (brightness) and .tint (0..1 toward tint_color, amber by default)."""
    return Glow(name, color, strength, **kw)


def _math(n, l, op, a=None, b=None, clampit=False):
    nd = n.new('ShaderNodeMath')
    nd.operation = op
    nd.use_clamp = clampit
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            nd.inputs[i].default_value = v
        else:
            l.new(v, nd.inputs[i])
    return nd.outputs[0]


def board_mat(name='board', a='#14151B', b='#0B0C0F', tile=1.0, rough=0.86):
    """Dark matte game board: a barely-there checker of `tile`-unit squares in world x/y."""
    m, n, l = _new_mat(name)
    bs = n['Principled BSDF']
    geo = n.new('ShaderNodeNewGeometry')
    sx = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Position'], sx.inputs[0])
    cb = n.new('ShaderNodeCombineXYZ')
    l.new(sx.outputs[0], cb.inputs[0])
    l.new(sx.outputs[1], cb.inputs[1])
    cb.inputs[2].default_value = 0.5
    ck = n.new('ShaderNodeTexChecker')
    ck.inputs['Scale'].default_value = 1.0 / tile
    ck.inputs['Color1'].default_value = col(a)
    ck.inputs['Color2'].default_value = col(b)
    l.new(cb.outputs[0], ck.inputs['Vector'])
    l.new(ck.outputs['Color'], bs.inputs['Base Color'])
    mr = n.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = rough
    mr.inputs['To Max'].default_value = rough - 0.14
    l.new(ck.outputs['Fac'], mr.inputs['Value'])
    l.new(mr.outputs['Result'], bs.inputs['Roughness'])
    bs.inputs['Specular IOR Level'].default_value = 0.18
    return m


def rock_mat(name='rock', color='#1A1B20'):
    return pbr(name, col(color), rough=0.86, bump=0.5, bump_scale=3.0, bump_dist=0.03, Specular_IOR_Level=0.3)


class Lacquer:
    """The pawn paint. Base colour = mix(color, to, blend); a soft glow from inside (strongest where the surface
    faces the camera, so the glossy rim stays). Sockets to bake: .blend (0..1), .glow (0 = none, 1 = the fde glow)."""

    def __init__(self, name, color, to=AMBER, rough=0.2, glow_strength=1.35, depth=0.7, to_depth=0.62):
        m, n, l = _new_mat(name)
        b = n['Principled BSDF']
        c0 = n.new('ShaderNodeRGB')
        c0.outputs[0].default_value = (*[v * depth for v in color[:3]], 1)
        c1 = n.new('ShaderNodeRGB')
        c1.outputs[0].default_value = (*[v * to_depth for v in to[:3]], 1)
        t = n.new('ShaderNodeValue')
        t.outputs[0].default_value = 0.0
        g = n.new('ShaderNodeValue')
        g.outputs[0].default_value = 0.0
        mx = n.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        l.new(t.outputs[0], mx.inputs[0])
        l.new(c0.outputs[0], mx.inputs[6])
        l.new(c1.outputs[0], mx.inputs[7])
        l.new(mx.outputs[2], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = rough
        b.inputs['Coat Weight'].default_value = 1.0
        b.inputs['Coat Roughness'].default_value = 0.03
        b.inputs['Coat IOR'].default_value = 1.6
        lw = n.new('ShaderNodeLayerWeight')
        lw.inputs['Blend'].default_value = 0.5
        inner = _math(n, l, 'SUBTRACT', 1.0, lw.outputs['Facing'], True)
        inner = _math(n, l, 'POWER', inner, 1.6)
        mask = _math(n, l, 'ADD', _math(n, l, 'MULTIPLY', inner, 0.8), 0.2)
        e = _math(n, l, 'MULTIPLY', _math(n, l, 'MULTIPLY', g.outputs[0], glow_strength), mask)
        hs = n.new('ShaderNodeMix')  # the glow is deeper and redder than the paint, like an ember inside it
        hs.data_type = 'RGBA'
        hs.blend_type = 'MULTIPLY'
        hs.inputs[0].default_value = 1.0
        l.new(mx.outputs[2], hs.inputs[6])
        hs.inputs[7].default_value = (1.0, 0.5, 0.22, 1)
        l.new(hs.outputs[2], b.inputs['Emission Color'])
        l.new(e, b.inputs['Emission Strength'])
        self.mat, self.blend, self.glow, self.color, self.to = m, t.outputs[0], g.outputs[0], c0.outputs[0], \
            c1.outputs[0]


# ================================================================ the figures

IVORY = col('#F3DFB6')
CHARCOAL = col('#1B1C21')
PAWN_COLORS = {'engineer': BLUE, 'business': IVORY, 'consultant': IVORY, 'fde': AMBER}
PAWN_DEPTH = {'engineer': 0.5, 'business': 0.78, 'consultant': 0.78, 'fde': 0.62}  # paint value under the coat
PAWN_HEAD_Z = 0.835
PAWN_BASE_R = 0.29


def _linspace(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def _pawn_mesh(name, c, m_body, m_collar, parent, band=False):
    """A turned game piece, 1 unit tall: bevelled weighted base, foot ring, flared body, collar, slim neck, round head."""
    mb = MB()
    base = [(0.0, 0.0), (0.252, 0.0), (0.276, 0.008), (0.288, 0.026), (0.29, 0.05), (0.29, 0.074), (0.284, 0.092),
            (0.268, 0.106), (0.244, 0.114)]
    ring = [(0.244, 0.114), (0.24, 0.122), (0.243, 0.132), (0.249, 0.142), (0.249, 0.152), (0.243, 0.162),
            (0.23, 0.168), (0.214, 0.17)]
    body = [(0.214, 0.17)] + [(0.074 + 0.134 * (1 - t) ** 2.3, 0.176 + 0.424 * t) for t in _linspace(0, 1, 22)]
    collar = [(0.074, 0.6), (0.104, 0.601), (0.124, 0.607), (0.136, 0.618), (0.14, 0.63), (0.136, 0.642),
              (0.124, 0.653), (0.104, 0.659), (0.072, 0.66)]
    if band:  # a taller, flat-faced collar band (the consultant's)
        collar = [(0.076, 0.585), (0.118, 0.586), (0.138, 0.592), (0.146, 0.602), (0.146, 0.646), (0.138, 0.656),
                  (0.118, 0.662), (0.072, 0.663)]
    neck = [(0.072, 0.66), (0.067, 0.67), (0.066, 0.682)]
    R, zc = 0.165, PAWN_HEAD_Z
    a0 = math.asin(0.066 / R)
    head = [(R * math.sin(a), zc - R * math.cos(a)) for a in _linspace(a0, PI, 28)]
    head[-1] = (0.0, zc + R)
    for prof, mat in ((base, m_body), (ring, m_body), (body, m_body), (collar, m_collar), (neck, m_body),
                      (head, m_body)):
        mb.lathe(prof, (0, 0, 0), mat, segs=72)
    return mb.obj(name, c, bevel=0, parent=parent, wn=False)


def _briefcase(name, c, parent, loc, rot_z):
    leather = pbr(name + '_leather', CHARCOAL, rough=0.5, bump=0.25, bump_scale=60, bump_dist=0.004,
                  Coat_Weight=0.25, Coat_Roughness=0.3)
    metal = pbr(name + '_brass', col('#C9A24A'), rough=0.28, metal=1.0)
    mb = MB()
    mb.rbox((0.30, 0.095, 0.205), (0, 0, 0.1025), leather, 0.022)
    mb.box((0.304, 0.099, 0.006), (0, 0, 0.142), metal)  # the lid seam
    for sx in (-1, 1):
        mb.box((0.03, 0.012, 0.04), (sx * 0.085, -0.05, 0.142), metal)  # clasps
        mb.box((0.012, 0.03, 0.012), (sx * 0.052, 0, 0.209), metal)  # handle mounts
    mb.torus(0.052, 0.0095, (0, 0, 0.212), leather, rot=(PI / 2, 0, 0), seg=28, sub=10, arc=(0, PI))
    o = mb.obj(name, c, bevel=0.006, segs=3, loc=loc, rot=(0, 0, rot_z), parent=parent)
    o.scale = (1.3, 1.3, 1.3)
    return o


class Pawn:
    """A game-piece figure. Animate .root (location, scale); hop() and nod()/tilt() do the rest."""
    LIGHT_W = 55.0  # watts of the amber ground light at glow = 1

    def __init__(self, kind, c, loc=(0, 0, 0), scale=1.0, briefcase=False, morph=False, glow=None, name=None):
        if kind not in PAWN_COLORS:
            raise ValueError('pawn kind must be one of %s' % sorted(PAWN_COLORS))
        Pawn._n = getattr(Pawn, '_n', 0) + 1
        self.kind, self.scale = kind, scale
        self.name = name or '%s_%d' % (kind, Pawn._n)
        self.root = empty(self.name, c, loc)
        self.root.scale = (scale, scale, scale)
        self.tilt = empty(self.name + '_tilt', c, parent=self.root)
        self.mat = Lacquer(self.name + '_lacquer', PAWN_COLORS[kind], to=AMBER, depth=PAWN_DEPTH[kind])
        m_collar = lacquer(self.name + '_collar', CHARCOAL, rough=0.3) if kind == 'consultant' else self.mat.mat
        self.body = _pawn_mesh(self.name + '_body', c, self.mat.mat, m_collar, self.tilt, band=kind == 'consultant')
        self.head = empty(self.name + '_head', c, (0, 0, PAWN_HEAD_Z), parent=self.tilt)
        self.case = None
        if briefcase:
            self.case = _briefcase(self.name + '_case', c, self.root, (0.47, -0.25, 0.0), 0.3)
        self.light = None
        if kind == 'fde' or morph:
            self.light = light(self.name + '_glow', 'POINT', c, (0, 0, 0.3), 0.0, AMBER, size=0.25, parent=self.root,
                               shadow=False)
        self.set_glow(glow if glow is not None else (1.0 if kind == 'fde' else 0.0))

    def set_glow(self, v):
        self.mat.glow.default_value = v
        if self.light:
            self.light.data.energy = v * self.LIGHT_W * self.scale ** 2

    def set_blend(self, t):
        """0 = the pawn's own colour, 1 = fde amber."""
        self.mat.blend.default_value = t

    def bake_glow(self, fn, f0, f1):
        bake_sock(self.mat.glow, fn, f0, f1)
        if self.light:
            bake(self.light.data, 'energy', lambda f: fn(f) * self.LIGHT_W * self.scale ** 2, f0, f1)

    def bake_blend(self, fn, f0, f1):
        bake_sock(self.mat.blend, fn, f0, f1)

    def head_world(self):
        """World position of the head centre at the current frame (for focus points)."""
        bpy.context.view_layer.update()
        return self.head.matrix_world.translation.copy()


def pawn(kind, c, loc=(0, 0, 0), scale=1.0, briefcase=False, morph=False, glow=None, name=None):
    """kind: 'engineer' | 'business' | 'consultant' | 'fde'. Returns a Pawn (see the class)."""
    return Pawn(kind, c, loc, scale, briefcase, morph, glow, name)


def _v3(p):
    return Vector((p[0], p[1], p[2] if len(p) > 2 else 0.0))


def hop_fn(points, f0, f1, hops=None, height=0.3, lean=0.16, rest=0.24, squash=0.06):
    """A game piece being moved along `points` (2D or 3D) between frames f0 and f1: little arcs, a lean into each
    hop, a small squash on landing. Returns fn(f) -> (location, euler, scale)."""
    P = [_v3(p) for p in points]
    seg = [(P[i + 1] - P[i]).length for i in range(len(P) - 1)]
    total = sum(seg)
    n = hops or max(1, round(total / 0.75))

    def along(s):
        for i, L_ in enumerate(seg):
            if s <= L_ or i == len(seg) - 1:
                k = clamp(s / L_) if L_ > 1e-9 else 0.0
                d = P[i + 1] - P[i]
                d.z = 0
                return P[i].lerp(P[i + 1], k), (d.normalized() if d.length > 1e-9 else Vector((1, 0, 0)))
            s -= L_
        return P[-1].copy(), Vector((1, 0, 0))

    def fn(f):
        if f <= f0 or total < 1e-9:
            return P[0].copy(), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)
        if f >= f1:
            return P[-1].copy(), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)
        t = (f - f0) / float(f1 - f0) * n
        i = min(n - 1, int(t))
        u = t - i
        v = clamp(u / (1 - rest))
        p, d = along(lerp(total * i / n, total * (i + 1) / n, 0.5 * smooth(v) + 0.5 * v))
        p.z += height * 4 * v * (1 - v)
        ang = lean * (0.75 * math.sin(2 * PI * v) + 0.45 * math.sin(PI * v))
        e = tuple(Quaternion(Vector((-d.y, d.x, 0)), ang).to_euler()) if abs(ang) > 1e-6 else (0.0, 0.0, 0.0)
        w = (u - (1 - rest)) / rest
        sq = squash * math.sin(PI * w) * (1 - w) * 1.6 if w > 0 else 0.0
        st = 0.03 * math.sin(PI * v)
        return p, e, (1 + sq * 0.5 - st * 0.4, 1 + sq * 0.5 - st * 0.4, 1 - sq + st)
    return fn


def hop(pw, points, f0, f1, hops=None, height=0.3, lean=0.16, rest=0.24, squash=0.06):
    """Bake a hop walk on pawn `pw` (its .root) from frame f0 to f1. Returns the motion fn (see hop_fn)."""
    fn = hop_fn(points, f0, f1, hops, height * pw.scale, lean, rest, squash)
    s = pw.scale
    bake_xform(pw.root, f0 - 1, f1 + 1, loc=lambda f: fn(f)[0], rot=lambda f: fn(f)[1],
               scale=lambda f: tuple(s * k for k in fn(f)[2]))
    return fn


def _bake_lean(pw, angle_fn, toward, f0, f1):
    d = Vector((toward[0], toward[1], 0.0))
    d = d.normalized() if d.length > 1e-9 else Vector((0, -1, 0))
    axis = Vector((-d.y, d.x, 0))
    bake(pw.tilt, 'rotation_euler', lambda f: tuple(Quaternion(axis, angle_fn(f)).to_euler()), f0, f1)
    # the piece rocks on the rim of its base, not through the floor
    bake(pw.tilt, 'location', lambda f: (0.0, 0.0, PAWN_BASE_R * abs(math.sin(angle_fn(f)))), f0, f1)


def nod(pw, at, amp=0.22, dur=16, times=1, toward=(0, -1)):
    """A reaction: the pawn dips toward `toward` (world x, y; default toward a camera at -y) and comes back, `times`
    times over `dur` frames starting at frame `at`. A sideways `toward` with times=2 reads as a head shake."""
    def ang(f):
        u = clamp((f - at) / float(dur))
        return amp * math.sin(PI * times * u) ** 2 * (1 - 0.3 * u)
    _bake_lean(pw, ang, toward, at, at + dur)


def tilt(pw, f0, f1, angle=0.2, toward=(1, 0), ramp_frames=8):
    """Lean toward `toward` from frame f0, hold, and stand back up by f1 (listening, peering over the edge)."""
    def ang(f):
        return angle * min(ease(f, f0, f0 + ramp_frames), 1 - ease(f, f1 - ramp_frames, f1))
    _bake_lean(pw, ang, toward, f0, f1)


# ================================================================ the world

def _mesh_obj(name, c, bm, mats, parent=None):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    if parent:
        o.parent = parent
    return o


def _outline(w, d, r, step):
    """Closed rounded rectangle, counter-clockwise, resampled every `step`: [(point2, outward normal2)]."""
    raw = [Vector(p) for p in MB._rrect(w, d, r, segs=12)]
    pts = []
    n = len(raw)
    for i in range(n):
        a, b = raw[i], raw[(i + 1) % n]
        L_ = (b - a).length
        k = max(1, int(round(L_ / step)))
        for j in range(k):
            pts.append(a.lerp(b, j / k))
    out = []
    n = len(pts)
    for i in range(n):
        t = (pts[(i + 1) % n] - pts[i - 1]).normalized()
        out.append((pts[i], Vector((t.y, -t.x))))
    return out


def _fbm(x, y, z, seed):
    v = Vector((x + seed * 7.13, y - seed * 3.7, z + seed * 1.9))
    return mnoise.noise(v) + 0.5 * mnoise.noise(v * 2.3) + 0.25 * mnoise.noise(v * 5.1)


class GapWorld:
    """Two mesas facing each other across a deep canyon, on a dark game board.

    Left mesa (x < 0) is the engineering side, lit cool blue; right mesa (x > 0) is the business side, lit warm
    white. Mesa tops are flat at z = 0: .left and .right give (x0, x1, y0, y1), .spot(side, u, v) a point on a top
    with u, v in -1..1 (u = +1 is the right-hand edge of that mesa, so spot('left', 1, 0) is the lip of the canyon).
    The board is at z = .ground_z = -mesa height; the canyon runs along y through the whole board and its floor is
    lost in blue haze and darkness. mesa = (width x, depth y, height), gap = distance between the two top edges."""

    def __init__(self, mesa=(4.2, 7.0, 2.6), gap=3.4, depth=9.0, haze=1.0, accents=1.0, seed=3, edge_glow=True,
                 extent=70.0):
        self.c = coll('gapworld')
        self.mw, self.md, self.mh = mesa
        self.gap = self.span = float(gap)
        self.depth, self.extent, self.seed = depth, extent, seed
        self.ground_z = -self.mh
        x1 = gap / 2.0
        self.left = (-x1 - self.mw, -x1, -self.md / 2.0, self.md / 2.0)
        self.right = (x1, x1 + self.mw, -self.md / 2.0, self.md / 2.0)
        self.flare = 0.34  # how far the foot of a cliff stands out from its top edge
        self.chasm = max(0.8, gap - 2 * (self.flare + 0.22))  # width of the cut in the board
        self.m_board = board_mat('board')
        self.m_top = board_mat('mesa_top', a='#1A1B22', b='#0F1014')
        self.m_rock = rock_mat('rock')
        self.m_lip = pbr('mesa_lip', col('#1E2026'), rough=0.3, Coat_Weight=0.5, Coat_Roughness=0.1)
        self.g_edge, self.accent = {}, {}
        self._board()
        self._mesa('left', seed)
        self._mesa('right', seed + 11)
        self._walls()
        self._haze(haze)
        if edge_glow:
            self._edges()
        self._accents(accents)
        self._bridge()
        self.bridge(0.0)

    # ---- helpers for builders
    def spot(self, side, u=0.0, v=0.0, z=0.0):
        x0, x1, y0, y1 = self.left if side == 'left' else self.right
        return Vector(((x0 + x1) / 2 + u * (x1 - x0) / 2, (y0 + y1) / 2 + v * (y1 - y0) / 2, z))

    # ---- the board, cut by the canyon
    def _board(self):
        bm = bmesh.new()
        E, cw, z = self.extent, self.chasm / 2, self.ground_z
        for s in (-1, 1):
            vs = [bm.verts.new(p) for p in ((s * cw, -E, z), (s * E, -E, z), (s * E, E, z), (s * cw, E, z))]
            bm.faces.new(vs if s > 0 else list(reversed(vs)))
        _mesh_obj('board', self.c, bm, [self.m_board])
        bm = bmesh.new()
        zf = z - self.depth
        bm.faces.new([bm.verts.new(p) for p in ((-cw - 3, -E, zf), (cw + 3, -E, zf), (cw + 3, E, zf), (-cw - 3, E, zf))])
        _mesh_obj('canyon_floor', self.c, bm, [pbr('void', (0, 0, 0), rough=1.0, Specular_IOR_Level=0.0)])

    # ---- one mesa: clean machined lip on top, faceted rock below
    def _mesa(self, side, seed):
        x0, x1, y0, y1 = self.left if side == 'left' else self.right
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        ol = _outline(self.mw, self.md, min(0.7, self.mw / 4, self.md / 4), 0.24)
        rnd = random.Random(seed)
        nz = max(6, int(round(self.mh / 0.36)))
        bottom = self.mh + 0.4
        levels = [(0.0, 0.0, 0.0), (-0.045, 0.045, 0.0), (-0.2, 0.045, 0.0), (-0.215, 0.0, 0.0)]
        for j in range(1, nz + 1):
            t = j / nz
            levels.append((-0.215 - (bottom - 0.215) * t, self.flare * t ** 0.9 + rnd.uniform(-0.02, 0.03),
                           0.09 + 0.13 * t))
        bm = bmesh.new()
        rings = []
        for k, (z, off, amp) in enumerate(levels):
            ring = []
            for i, (p, nr) in enumerate(ol):
                o, jt, jz = off, 0.0, 0.0
                if amp:
                    o += amp * _fbm((cx + p.x) * 1.5, (cy + p.y) * 1.5, z * 1.7, seed) + rnd.uniform(-0.035, 0.035)
                    jt, jz = rnd.uniform(-0.07, 0.07), (rnd.uniform(-0.07, 0.07) if k < len(levels) - 1 else 0.0)
                ring.append(bm.verts.new((cx + p.x + nr.x * o - nr.y * jt, cy + p.y + nr.y * o + nr.x * jt, z + jz)))
            rings.append(ring)
        top = bm.faces.new(rings[0])
        top.material_index = 0
        n = len(ol)
        for k in range(len(rings) - 1):
            a, b = rings[k], rings[k + 1]
            for i in range(n):
                j = (i + 1) % n
                if k < 3:
                    f = bm.faces.new((a[j], a[i], b[i], b[j]))
                    f.material_index, f.smooth = 1, True
                    continue
                tris = ((a[j], a[i], b[i]), (a[j], b[i], b[j])) if rnd.random() < 0.5 else \
                    ((a[j], a[i], b[j]), (a[i], b[i], b[j]))
                for t3 in tris:  # faceted rock
                    f = bm.faces.new(t3)
                    f.material_index, f.smooth = 2, False
        o = _mesh_obj('mesa_' + side, self.c, bm, [self.m_top, self.m_lip, self.m_rock])
        return o

    # ---- the canyon walls below the board
    def _walls(self):
        E, cw, z0 = self.extent, self.chasm / 2, self.ground_z
        ys = []
        y = -E
        while y < E:
            ys.append(y)
            y += 0.45 if abs(y) < 14 else 1.6
        ys.append(E)
        nz = 12
        levels = [(0.0, 0.0, 0.0), (-0.05, -0.03, 0.0)]
        for j in range(1, nz + 1):
            t = j / nz
            levels.append((-0.05 - (self.depth - 0.05) * t ** 1.5, 0.02 + 0.3 * t, 0.07 + 0.2 * min(1.0, t * 3)))
        for s in (-1, 1):
            bm = bmesh.new()
            cols = []
            rnd = random.Random(self.seed + 20 + s)
            for y in ys:
                colv = []
                for k, (dz, off, amp) in enumerate(levels):
                    o, jy, jz = off, 0.0, 0.0
                    if amp:
                        o += amp * _fbm(y * 1.1, s * 3.0, dz * 1.2, self.seed + 5) + rnd.uniform(-0.04, 0.04)
                        jy, jz = rnd.uniform(-0.1, 0.1), rnd.uniform(-0.08, 0.08)
                    colv.append(bm.verts.new((s * (cw - o), y + jy, z0 + dz + jz)))
                cols.append(colv)
            for i in range(len(cols) - 1):
                for k in range(len(levels) - 1):
                    q = (cols[i][k], cols[i + 1][k], cols[i + 1][k + 1], cols[i][k + 1])
                    q = q if s < 0 else tuple(reversed(q))
                    tris = ((q[0], q[1], q[2]), (q[0], q[2], q[3])) if rnd.random() < 0.5 else \
                        ((q[0], q[1], q[3]), (q[1], q[2], q[3]))
                    for t3 in tris:
                        bm.faces.new(t3).smooth = False
            _mesh_obj('canyon_wall_%s' % ('l' if s < 0 else 'r'), self.c, bm, [self.m_rock])

    # ---- blue haze in the canyon, and a glow from far below
    def _haze(self, haze):
        m, n, l = _new_mat('canyon_haze')
        n.remove(n['Principled BSDF'])
        vol = n.new('ShaderNodeVolumePrincipled')
        vol.inputs['Color'].default_value = (0.35, 0.55, 1.0, 1)
        vol.inputs['Anisotropy'].default_value = 0.2
        vol.inputs['Emission Color'].default_value = (*BLUE[:3], 1)
        geo = n.new('ShaderNodeNewGeometry')
        sx = n.new('ShaderNodeSeparateXYZ')
        l.new(geo.outputs['Position'], sx.inputs[0])
        mr = n.new('ShaderNodeMapRange')
        mr.interpolation_type = 'SMOOTHSTEP'
        mr.inputs['From Min'].default_value = self.ground_z + 0.1
        mr.inputs['From Max'].default_value = self.ground_z - 3.2
        dv = n.new('ShaderNodeValue')
        dv.outputs[0].default_value = 0.1 * haze
        l.new(sx.outputs[2], mr.inputs['Value'])
        l.new(_math(n, l, 'MULTIPLY', mr.outputs['Result'], dv.outputs[0]), vol.inputs['Density'])
        l.new(_math(n, l, 'MULTIPLY', mr.outputs['Result'], 0.012 * haze), vol.inputs['Emission Strength'])
        l.new(vol.outputs[0], n['Material Output'].inputs['Volume'])
        self.haze_density = dv.outputs[0]
        mb = MB()
        cw, E = self.chasm / 2 + 0.7, self.extent
        mb.box((cw * 2, E * 2, self.depth + 0.1), (0, 0, self.ground_z + 0.1 - (self.depth + 0.1) / 2), m)
        o = mb.obj('canyon_haze', self.c, bevel=0, wn=False)
        o.visible_shadow = False
        self.haze = o
        self.deep = light('canyon_deep', 'AREA', self.c, (0, 0, self.ground_z - self.depth * 0.55), 750.0 * haze,
                          BLUE, size=self.chasm * 0.8, size_y=26.0, shadow=False, rot=(PI, 0, 0))

    # ---- a thin line of light set into each top, just inside the edge
    def _edges(self):
        for side, colr in (('left', BLUE), ('right', col('#FFE2B8'))):
            x0, x1, y0, y1 = self.left if side == 'left' else self.right
            g = emissive('edge_' + side, colr, 2.6, tint_color=AMBER)
            mb = MB()
            r = min(0.7, self.mw / 4, self.md / 4)
            mb.rframe((self.mw - 0.44, self.md - 0.44), max(0.05, r - 0.22), 0.028, 0.012, ((x0 + x1) / 2, 0, 0.003),
                      g.mat)
            mb.obj('edge_' + side, self.c, bevel=0, wn=False)
            self.g_edge[side] = g

    def _accents(self, k):
        for side, colr, s in (('left', BLUE, -1), ('right', col('#FFE6C4'), 1)):
            x0, x1, y0, y1 = self.left if side == 'left' else self.right
            cx = (x0 + x1) / 2
            self.accent[side] = light('accent_' + side, 'AREA', self.c, (cx + s * 3.0, -1.5, 5.0), 900.0 * k, colr,
                                      size=4.0, target=(cx, 0, -0.4))
            self.accent[side + '_wash'] = light('accent_wash_' + side, 'SPOT', self.c, (cx + s * 1.0, -self.md / 2 - 6.5, 1.2),
                                                1500.0 * k, colr, size=0.6, target=(cx, -self.md / 2, -self.mh * 0.55),
                                                spot=(math.radians(50), 0.9), shadow=False)

    # ---- the light bridge
    def _bridge(self):
        span = self.span
        n = self.n_planks = max(6, int(round(span / 0.36)))
        pitch = span / n
        m, nd, l = _new_mat('bridge_light')
        b = nd['Principled BSDF']
        b.inputs['Base Color'].default_value = (*[v * 0.45 for v in AMBER[:3]], 1)
        b.inputs['Roughness'].default_value = 0.25
        oi = nd.new('ShaderNodeObjectInfo')
        gv = nd.new('ShaderNodeValue')
        gv.outputs[0].default_value = 1.15
        b.inputs['Emission Color'].default_value = (1.0, 0.36, 0.02, 1)
        l.new(_math(nd, l, 'MULTIPLY', oi.outputs['Alpha'], gv.outputs[0]), b.inputs['Emission Strength'])
        self.bridge_strength = gv.outputs[0]
        self.planks = []
        for i in range(n):
            mb = MB()
            mb.rbox((pitch * 0.72, 1.06, 0.05), (0, 0, -0.025), m, min(0.03, pitch * 0.2))
            o = mb.obj('plank_%02d' % i, self.c, bevel=0.006, loc=(-span / 2 + pitch * (i + 0.5), 0, 0))
            self.planks.append(o)
        self.rails = []
        for sy in (-1, 1):
            mb = MB()
            mb.box((span, 0.028, 0.028), (span / 2, 0, 0), m)
            o = mb.obj('rail_%d' % sy, self.c, bevel=0.004, loc=(-span / 2, sy * 0.6, -0.03))
            o.color = (1, 1, 1, 1.6)
            self.rails.append(o)
        self.tip_light = light('bridge_tip', 'POINT', self.c, (0, 0, -0.45), 0.0, AMBER, size=0.3, shadow=False)
        self.deck_light = light('bridge_deck', 'POINT', self.c, (0, 0, 0.35), 0.0, AMBER, size=0.5, shadow=False)

    def bridge_tip(self, progress):
        """World point at the building front of the bridge."""
        return Vector((-self.span / 2 + self.span * clamp(progress), 0.0, 0.0))

    def _plank(self, i, prog):
        x = -self.span / 2 + self.span / self.n_planks * (i + 0.5)
        p = clamp(prog * self.n_planks - i)
        if p <= 0:
            return (x, 0, -0.6), (0.001, 0.001, 0.001), (1, 1, 1, 0.0)
        s = 1 - (1 - p) ** 3
        return (x, 0, -0.6 * (1 - s)), (lerp(0.35, 1, s),) * 3, (1, 1, 1, s * (1 + 2.2 * (1 - p)))

    def _bridge_lights(self, prog):
        prog = clamp(prog)
        tip = self.bridge_tip(prog)
        return ((tip.x, 0, -0.45), 150.0 * clamp(prog * 8) * (1 - 0.5 * ease(prog, 0.9, 1.0)),
                (-self.span / 2 + self.span * prog / 2, 0, 0.35), 9.0 * prog)

    def bridge(self, progress, f0=None, f1=None):
        """The amber light-bridge, built from the left top edge to the right one as progress goes 0 -> 1: planks
        rise into place one after another (each flares as it lands), two rails of light run ahead under them, and an
        amber glow lights the canyon walls. progress: a number (fixed state) or fn(frame) baked over f0..f1."""
        if callable(progress):
            fn = lambda f: clamp(progress(f))  # noqa: E731
            for i, o in enumerate(self.planks):
                bake(o, 'location', lambda f, i=i: self._plank(i, fn(f))[0], f0, f1)
                bake(o, 'scale', lambda f, i=i: self._plank(i, fn(f))[1], f0, f1)
                bake(o, 'color', lambda f, i=i: self._plank(i, fn(f))[2], f0, f1)
            for o in self.rails:
                bake(o, 'scale', lambda f: (max(0.0005, min(1.0, fn(f) * 1.04)), 1, 1), f0, f1)
            bake(self.tip_light, 'location', lambda f: self._bridge_lights(fn(f))[0], f0, f1)
            bake(self.tip_light.data, 'energy', lambda f: self._bridge_lights(fn(f))[1], f0, f1)
            bake(self.deck_light, 'location', lambda f: self._bridge_lights(fn(f))[2], f0, f1)
            bake(self.deck_light.data, 'energy', lambda f: self._bridge_lights(fn(f))[3], f0, f1)
            return
        prog = clamp(progress)
        for i, o in enumerate(self.planks):
            o.location, o.scale, o.color = self._plank(i, prog)
        for o in self.rails:
            o.scale = (max(0.0005, min(1.0, prog * 1.04)), 1, 1)
        tl, te, dl, de = self._bridge_lights(prog)
        self.tip_light.location, self.tip_light.data.energy = tl, te
        self.deck_light.location, self.deck_light.data.energy = dl, de


# ================================================================ the standard light

def lighting(c, target=(0, 0, 0), size=11.0, key=1.0, rim=1.0, fill=1.0):
    """Dark-studio rig around `target`, for a subject about `size` units across (use ~11 for the whole GapWorld,
    ~3 for a pawn portrait): large warm key from the upper left front, blue rim from behind right, weak cool fill.
    Returns dict(key, rim, fill) of light objects."""
    t = Vector(target)
    s2 = size * size
    k = light('key', 'AREA', c, t + Vector((-1.05, -0.6, 1.0)) * size, 30.0 * s2 * key, col('#FFE4C2'),
              size=0.4 * size, target=t)
    r = light('rim', 'AREA', c, t + Vector((0.85, 1.0, 0.6)) * size, 38.0 * s2 * rim, BLUE, size=0.3 * size,
              target=t)
    f = light('fill', 'AREA', c, t + Vector((0.6, -1.1, 0.35)) * size, 4.0 * s2 * fill, col('#93A9D8'),
              size=0.9 * size, target=t, shadow=False)
    return {'key': k, 'rim': r, 'fill': f}
