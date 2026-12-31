"""room_lib: the indoor sets and props of the fde-archetype reel (shots engineer, consultant, oneperson, agents,
payoff). Built on fde_lib (pawns, GapWorld, materials, camera, Shot); nothing here restyles what fde_lib provides.

Units as in fde_lib: a pawn is 1 unit tall, the camera looks from -y toward +y, z is up.

  Machine(c, loc, scale, accent)      the tabletop contraption, 2.8 wide: parts dict, run(), ride(), wp()
  wire_machine(c, loc, scale, glow)   its blueprint as glowing lines
  Workshop(night=False)               engineering side: workbench (top at z = 0), pegboard wall, server rack
  Boardroom()                         business side: glass-and-walnut table (top at z = TT), screen, windows, door
  Orb, Pedestal, OrderCard            "the ask": a glowing sphere, the stand it belongs on, the order for it
  deck(), Briefcase, Drone, Sparks, Bars, keyboard(), podium(), Nameplate, rack(), tower()
  Actor                               sequences hops and bounces on one pawn and bakes them once
  orbit(), width_dist()               camera placement helpers
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Euler, Quaternion, Vector  # noqa: E402

import fde_lib as L  # noqa: E402
from fde_lib import MB, PI, clamp, col  # noqa: E402

# ---------------------------------------------------------------- small helpers

_C = {}


def _m(name, make):
    """One material (or Glow) per name per Blender session."""
    if name not in _C:
        _C[name] = make()
    return _C[name]


def dim(c, k):
    return (c[0] * k, c[1] * k, c[2] * k, 1)


def orbit(look, dist, elev, azim=0.0):
    """Camera position `dist` from `look`, `elev` degrees above the horizon, `azim` degrees round toward +x
    (0 = straight in front, on the -y side)."""
    e, a = math.radians(elev), math.radians(azim)
    return Vector(look) + dist * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def width_dist(width, lens):
    """Distance at which a `lens` mm camera sees `width` units across the 1080 px frame."""
    return width * lens / 20.25


def linspace(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)] if n > 1 else [a]


def tube(mb, pts, r, mat, corner=0.06, sides=12):
    """A round pipe along a 3D polyline with rounded corners."""
    P = [Vector(p) for p in pts]
    path = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c_ = P[i - 1], P[i], P[i + 1]
        t = min(corner, (a - b).length * 0.45, (c_ - b).length * 0.45)
        p1, p2 = b + (a - b).normalized() * t, b + (c_ - b).normalized() * t
        for k in range(7):
            u = k / 6.0
            path.append(p1 * (1 - u) ** 2 + b * (2 * u * (1 - u)) + p2 * (u * u))
    path.append(P[-1])
    tan0 = (path[1] - path[0]).normalized()
    up = Vector((0, 0, 1)) if abs(tan0.z) < 0.9 else Vector((1, 0, 0))
    nrm = tan0.cross(up).normalized()
    rings = []
    for i, p in enumerate(path):
        tan = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        nrm = (nrm - tan * nrm.dot(tan)).normalized()
        bn = tan.cross(nrm)
        rings.append([mb.bm.verts.new(p + (nrm * math.cos(2 * PI * j / sides) + bn * math.sin(2 * PI * j / sides)) * r)
                      for j in range(sides)])
    for a, b in zip(rings[:-1], rings[1:]):
        for j in range(sides):
            k = (j + 1) % sides
            mb.bm.faces.new((a[j], b[j], b[k], a[k]))
    mb.bm.faces.new(rings[0])
    mb.bm.faces.new(list(reversed(rings[-1])))
    faces = mb._faces([v for ring in rings for v in ring], mat)
    bmesh.ops.recalc_face_normals(mb.bm, faces=list(faces))
    return faces


def clone(o, c, name=None, parent=None):
    o2 = o.copy()
    if name:
        o2.name = name
    c.objects.link(o2)
    if parent is not None:
        o2.parent = parent
    return o2


def bake_pose(o, fn, f0, f1):
    """Keyframe a rigid object from fn(frame) -> (location, Quaternion, scale number) on every frame f0-1..f1+1.
    The quaternion sign is kept continuous so motion blur never sees a flip."""
    o.rotation_mode = 'QUATERNION'
    prev = None
    for f in range(f0 - 1, f1 + 2):
        loc, q, s = fn(f)
        q = Quaternion(q)
        if prev is not None and prev.dot(q) < 0:
            q.negate()
        prev = q.copy()
        o.location, o.rotation_quaternion, o.scale = loc, q, (s, s, s)
        o.keyframe_insert('location', frame=f)
        o.keyframe_insert('rotation_quaternion', frame=f)
        o.keyframe_insert('scale', frame=f)


def roll_fn(p0, d, size, quarters, base=None):
    """A box of edge `size` rolling over its edges along the ground from p0 (its centre) in unit direction d:
    fn(s) -> (centre, Quaternion) for s in 0..quarters (quarter turns done). base: its orientation at s = 0."""
    d = Vector((d[0], d[1], 0.0)).normalized()
    p0 = Vector(p0)
    axis = Vector((-d.y, d.x, 0.0))
    base = base or Quaternion((0, 0, 1), math.atan2(d.y, d.x))
    hs = size / 2.0
    rad = size / math.sqrt(2.0)

    def fn(s):
        s = clamp(s, 0.0, float(quarters))
        k = min(quarters - 1, int(math.floor(s)))
        u = s - k
        th = u * PI / 2
        pivot = p0 + d * (size * k + hs)
        pivot.z = p0.z - hs
        ctr = pivot - d * (rad * math.cos(PI / 4 + th)) + Vector((0, 0, rad * math.sin(PI / 4 + th)))
        return ctr, Quaternion(axis, (k + u) * PI / 2) @ base
    return fn


# ---------------------------------------------------------------- materials

def wood(name, dark='#2B170C', light='#6A3F1E', grain=(1.0, 12.0, 12.0), rough=0.34, coat=0.45):
    """Procedural timber, the grain running along local x."""
    m, n, l = L._new_mat(name)
    b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = grain
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 2.4
    nz.inputs['Detail'].default_value = 6
    nz.inputs['Distortion'].default_value = 1.4
    cr = n.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.32
    cr.color_ramp.elements[0].color = col(dark)
    cr.color_ramp.elements[1].position = 0.72
    cr.color_ramp.elements[1].color = col(light)
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.15
    bp.inputs['Distance'].default_value = 0.004
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    l.new(nz.outputs['Fac'], cr.inputs['Fac'])
    l.new(cr.outputs['Color'], b.inputs['Base Color'])
    l.new(nz.outputs['Fac'], bp.inputs['Height'])
    l.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.12
    return m


def dots(name, base, hole, pitch=0.11, radius=0.2, rough=0.7):
    """Pegboard: a grid of dark holes in world x/z."""
    m, n, l = L._new_mat(name)
    b = n['Principled BSDF']
    geo = n.new('ShaderNodeNewGeometry')
    mu = n.new('ShaderNodeVectorMath')
    mu.operation = 'MULTIPLY'
    mu.inputs[1].default_value = (1 / pitch, 0, 1 / pitch)
    fr = n.new('ShaderNodeVectorMath')
    fr.operation = 'FRACTION'
    su = n.new('ShaderNodeVectorMath')
    su.operation = 'SUBTRACT'
    su.inputs[1].default_value = (0.5, 0, 0.5)
    ln = n.new('ShaderNodeVectorMath')
    ln.operation = 'LENGTH'
    l.new(geo.outputs['Position'], mu.inputs[0])
    l.new(mu.outputs['Vector'], fr.inputs[0])
    l.new(fr.outputs['Vector'], su.inputs[0])
    l.new(su.outputs['Vector'], ln.inputs[0])
    lt = L._math(n, l, 'LESS_THAN', ln.outputs['Value'], radius)
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    l.new(lt, mx.inputs[0])
    mx.inputs[6].default_value = base
    mx.inputs[7].default_value = hole
    l.new(mx.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    return m


def belt_mat(name):
    """Rubber conveyor belt with cross ribs that travel along local +x: bake .offset (units)."""
    m, n, l = L._new_mat(name)
    b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    sx = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sx.inputs[0])
    off = n.new('ShaderNodeValue')
    off.outputs[0].default_value = 0.0
    x = L._math(n, l, 'SUBTRACT', sx.outputs[0], off.outputs[0])
    fr = L._math(n, l, 'FRACT', L._math(n, l, 'MULTIPLY', x, 10.0))
    rib = L._math(n, l, 'LESS_THAN', fr, 0.22)
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    l.new(rib, mx.inputs[0])
    mx.inputs[6].default_value = col('#0C0D10')
    mx.inputs[7].default_value = col('#3A3E47')
    l.new(mx.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.6
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.6
    bp.inputs['Distance'].default_value = 0.01
    l.new(rib, bp.inputs['Height'])
    l.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m, off.outputs[0]


def add_reveal(m, ctrl, edge=0.05, color=L.AMBER, strength=14.0):
    """Make material `m` exist only below the empty `ctrl` (its local z < 0), with a glowing rim at the front."""
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    out = n['Material Output']
    src = out.inputs['Surface'].links[0].from_socket
    tc = n.new('ShaderNodeTexCoord')
    tc.object = ctrl
    sx = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sx.inputs[0])
    above = L._math(n, l, 'GREATER_THAN', sx.outputs[2], 0.0)
    rim = L._math(n, l, 'GREATER_THAN', sx.outputs[2], -edge)
    em = n.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*color[:3], 1)
    em.inputs['Strength'].default_value = strength
    tr = n.new('ShaderNodeBsdfTransparent')
    m1 = n.new('ShaderNodeMixShader')
    l.new(rim, m1.inputs[0])
    l.new(src, m1.inputs[1])
    l.new(em.outputs[0], m1.inputs[2])
    m2 = n.new('ShaderNodeMixShader')
    l.new(above, m2.inputs[0])
    l.new(m1.outputs[0], m2.inputs[1])
    l.new(tr.outputs[0], m2.inputs[2])
    l.new(m2.outputs[0], out.inputs['Surface'])
    try:
        m.use_transparent_shadow = True
    except Exception:
        pass


def curtain_mat(name, color, strength=1.0, height=2.0):
    """A sheet of light: additive, brightest at the floor (object z = 0), gone by z = height. Returns (material,
    gain socket)."""
    m, n, l = L._new_mat(name)
    n.remove(n['Principled BSDF'])
    tc = n.new('ShaderNodeTexCoord')
    sx = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sx.inputs[0])
    fall = L._math(n, l, 'POWER', L._math(n, l, 'SUBTRACT', 1.0, L._math(n, l, 'DIVIDE', sx.outputs[2], height), True), 2.2)
    g = n.new('ShaderNodeValue')
    g.outputs[0].default_value = 1.0
    em = n.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*color[:3], 1)
    l.new(L._math(n, l, 'MULTIPLY', L._math(n, l, 'MULTIPLY', fall, strength), g.outputs[0]), em.inputs['Strength'])
    tr = n.new('ShaderNodeBsdfTransparent')
    add = n.new('ShaderNodeAddShader')
    l.new(em.outputs[0], add.inputs[0])
    l.new(tr.outputs[0], add.inputs[1])
    l.new(add.outputs[0], n['Material Output'].inputs['Surface'])
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        m.blend_method = 'BLEND'
    return m, g.outputs[0]


def pool_mat(name, color, strength=1.0, radius=1.0):
    """A pool of light on the floor: additive, brightest at the object's origin, gone at `radius`. Returns
    (material, gain socket)."""
    m, n, l = L._new_mat(name)
    n.remove(n['Principled BSDF'])
    tc = n.new('ShaderNodeTexCoord')
    ln = n.new('ShaderNodeVectorMath')
    ln.operation = 'LENGTH'
    l.new(tc.outputs['Object'], ln.inputs[0])
    fall = L._math(n, l, 'POWER', L._math(n, l, 'SUBTRACT', 1.0, L._math(n, l, 'DIVIDE', ln.outputs['Value'], radius), True), 2.0)
    g = n.new('ShaderNodeValue')
    g.outputs[0].default_value = 1.0
    em = n.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*color[:3], 1)
    l.new(L._math(n, l, 'MULTIPLY', L._math(n, l, 'MULTIPLY', fall, strength), g.outputs[0]), em.inputs['Strength'])
    tr = n.new('ShaderNodeBsdfTransparent')
    add = n.new('ShaderNodeAddShader')
    l.new(em.outputs[0], add.inputs[0])
    l.new(tr.outputs[0], add.inputs[1])
    l.new(add.outputs[0], n['Material Output'].inputs['Surface'])
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        m.blend_method = 'BLEND'
    return m, g.outputs[0]


def thin_glass(name, color=(0.88, 0.95, 1.0), rough=0.03):
    try:
        return L.glass(name, color, rough=rough, thin=True)
    except Exception:
        return L.glass(name, color, rough=rough)


def M_gun():
    return _m('rm_gun', lambda: L.pbr('rm_gun', col('#262A32'), rough=0.36, metal=0.85, vary=0.08))


def M_steel():
    return _m('rm_steel', lambda: L.brushed_metal('rm_steel', col('#A9AEB6'), rough=0.3))


def M_brass():
    return _m('rm_brass', lambda: L.pbr('rm_brass', col('#C9A24A'), rough=0.24, metal=1.0, vary=0.06))


def M_black():
    return _m('rm_black', lambda: L.pbr('rm_black', col('#0A0B0D'), rough=0.55))


def M_walnut():
    return _m('rm_walnut', lambda: wood('rm_walnut'))


def M_oak():
    return _m('rm_oak', lambda: wood('rm_oak', '#4A2E18', '#93602F', grain=(0.7, 9, 9), rough=0.45, coat=0.2))


def M_leather():
    return _m('rm_leather', lambda: L.pbr('rm_leather', L.CHARCOAL, rough=0.5, bump=0.25, bump_scale=60,
                                          bump_dist=0.004, Coat_Weight=0.25, Coat_Roughness=0.3))


def G(name, color, strength=4.0, **kw):
    return _m(name, lambda: L.emissive(name, color, strength, **kw))


# ---------------------------------------------------------------- acting

class Actor:
    """Root motion for one pawn, as a list of moves, baked once: a.hop([...], f0, f1); a.bounce(at); a.bake(f0, f1)."""

    def __init__(self, pw, loc=None):
        self.pw = pw
        self.pos = Vector(loc if loc is not None else pw.root.location)
        self.start = self.pos.copy()
        self.moves = []

    def hop(self, pts, f0, f1, hops=None, height=0.3, lean=0.16):
        pts = [L._v3(p) for p in pts]
        fn = L.hop_fn([self.pos.copy()] + pts, f0, f1, hops, height * self.pw.scale, lean)
        self.moves.append((f0, f1, fn, pts[-1].copy()))
        self.pos = pts[-1].copy()
        return self

    def bounce(self, at, height=0.22, dur=13, times=1):
        p0 = self.pos.copy()
        h = height * self.pw.scale

        def fn(f):
            u = clamp((f - at) / float(dur)) * times
            u -= min(times - 1, math.floor(u))
            if u < 0.18:  # crouch
                k = math.sin(PI * u / 0.18)
                return p0.copy(), (0, 0, 0), (1 + 0.05 * k, 1 + 0.05 * k, 1 - 0.1 * k)
            if u < 0.78:
                v = (u - 0.18) / 0.6
                st = 0.05 * math.sin(PI * v)
                return p0 + Vector((0, 0, h * 4 * v * (1 - v))), (0, 0, 0), (1 - st * 0.5, 1 - st * 0.5, 1 + st)
            w = (u - 0.78) / 0.22
            k = math.sin(PI * w) * (1 - w) * 1.5
            return p0.copy(), (0, 0, 0), (1 + 0.045 * k, 1 + 0.045 * k, 1 - 0.09 * k)
        self.moves.append((at, at + dur, fn, p0))
        return self

    def state(self, f):
        cur = self.start
        for f0, f1, fn, end in self.moves:
            if f0 <= f <= f1:
                return fn(f)
            if f > f1:
                cur = end
        return cur.copy(), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)

    def bake(self, f0, f1):
        s = self.pw.scale
        L.bake_xform(self.pw.root, f0 - 1, f1 + 1, loc=lambda f: self.state(f)[0], rot=lambda f: self.state(f)[1],
                     scale=lambda f: tuple(s * k for k in self.state(f)[2]))


# ---------------------------------------------------------------- the machine

BELT_V = 0.035  # belt speed, local units per frame at speed 1


class Machine:
    """The contraption. Local frame: x -1.4..1.4 (the conveyor runs out to +x), y -0.5..0.5 (front = -y), base at
    z = 0, top of the hopper at 1.54. Every part is its own object in .parts (base, body, lamps, hopper, stack,
    needle, pipes, housing, conveyor, gear0..2), parented to .root with its mesh in machine coordinates, so a part
    can be flown in by animating its location from an offset to (0, 0, 0) (gears and the needle rest at .rest[k])."""
    PORT_X, END_X, BELT_Z = 0.3, 1.3, 0.40

    def __init__(self, c, loc=(0, 0, 0), scale=1.0, yaw=0.0, accent=None, name='mach', reveal=None):
        self.c, self.name, self.s, self.yaw = c, name, scale, yaw
        self.loc = Vector(loc)
        self.root = L.empty(name, c, loc, rot=(0, 0, yaw))
        self.root.scale = (scale, scale, scale)
        accent = accent or L.BLUE
        p = name + '_'
        self.steel = L.pbr(p + 'steel', col('#C6CAD1'), rough=0.36, metal=0.72, brushed=(1, 1, 40), bump_scale=30,
                           bump=0.08, bump_dist=0.004)
        self.gun = L.pbr(p + 'gun', col('#262A32'), rough=0.36, metal=0.85, vary=0.08)
        self.brass = L.pbr(p + 'brass', col('#C9A24A'), rough=0.24, metal=1.0, vary=0.06)
        self.copper = L.pbr(p + 'copper', col('#C2703A'), rough=0.28, metal=1.0, vary=0.06)
        self.rubber = L.pbr(p + 'rubber', col('#0D0E11'), rough=0.72)
        self.black = L.pbr(p + 'black', col('#0A0B0D'), rough=0.55)
        self.glass = thin_glass(p + 'glass')
        self.face = L.pbr(p + 'face', col('#EDE6D6'), rough=0.5)
        self.belt, self.belt_off = belt_mat(p + 'belt')
        self.g_lamps = [L.emissive(p + 'lamp%d' % i, L.WARMWHITE if i == 2 else accent, 7.0) for i in range(4)]
        self.g_slot = L.emissive(p + 'slot', accent, 6.0)
        self.g_core = L.emissive(p + 'core', accent, 2.2, base=dim(accent, 0.3))
        self.mats = [self.steel, self.gun, self.brass, self.copper, self.rubber, self.black, self.glass, self.face,
                     self.belt, self.g_slot.mat, self.g_core.mat] + [g.mat for g in self.g_lamps]
        self.parts, self.rest, self.gears = {}, {}, []
        self._base()
        self._body()
        self._hopper()
        self._stack()
        self._pipes()
        self._housing()
        self._conveyor()
        self._gears()
        if reveal is not None:
            for m in self.mats:
                add_reveal(m, reveal)

    def _part(self, key, mb, bevel=0.01, loc=(0, 0, 0), segs=2):
        o = mb.obj(self.name + '_' + key, self.c, bevel=bevel, segs=segs, loc=loc, parent=self.root)
        self.parts[key] = o
        self.rest[key] = Vector(loc)
        return o

    def wp(self, p):
        """Machine-local point to world."""
        v = Vector(p) * self.s
        v.rotate(Euler((0, 0, self.yaw)))
        return self.loc + v

    def ride(self, f, f_spawn, h, speed=1.0):
        """Local position of a product (half-height h) that came out of the port at frame f_spawn."""
        return Vector((self.PORT_X + BELT_V * speed * (f - f_spawn), 0.0, self.BELT_Z + h))

    def ride_frames(self, speed=1.0):
        return (self.END_X - self.PORT_X) / (BELT_V * speed)

    # ---- parts
    def _base(self):
        mb = MB()
        mb.rbox((2.8, 1.0, 0.1), (0, 0, 0.05), self.gun, 0.09)
        mb.rframe((2.66, 0.86), 0.05, 0.024, 0.014, (0, 0, 0.1), self.brass)
        for sx in (-1, 1):
            for sy in (-1, 1):
                mb.cyl(0.036, 0.022, (sx * 1.27, sy * 0.385, 0.1), self.brass, segs=6)
        self._part('base', mb, bevel=0.012)

    def _body(self):
        mb = MB()
        x0, x1 = -1.22, 0.05
        cx, w = (x0 + x1) / 2, x1 - x0
        mb.rbox((w, 0.84, 0.88), (cx, 0, 0.54), self.steel, 0.09)
        mb.rbox((w - 0.1, 0.74, 0.03), (cx, 0, 0.99), self.gun, 0.07)
        # the gear bay on the front
        mb.box((0.94, 0.02, 0.64), (-0.65, -0.425, 0.56), self.black)
        mb.rframe((1.0, 0.7), 0.06, 0.035, 0.035, (-0.65, -0.43, 0.56), self.brass, rot=(PI / 2, 0, 0))
        # lamp column
        mb.rbox((0.12, 0.54, 0.02), (-0.07, -0.425, 0.66), self.gun, 0.05, rot=(PI / 2, 0, 0))
        for z in self.LAMP_Z:
            mb.torus(0.043, 0.011, (-0.07, -0.437, z), self.brass, rot=(PI / 2, 0, 0), seg=24, sub=8)
        # vents and a maker's plate without a name
        for i in range(6):
            mb.box((0.03, 0.014, 0.085), (-1.08 + i * 0.065, -0.422, 0.17), self.black)
        mb.rbox((0.34, 0.06, 0.012), (-0.42, -0.424, 0.17), self.brass, 0.02, rot=(PI / 2, 0, 0))
        for x in linspace(x0 + 0.1, x1 - 0.1, 9):
            for z in (0.125, 0.955):
                mb.sphere(0.015, (x, -0.42, z), self.brass, sub=1, scale=(1, 0.5, 1))
        for y in linspace(-0.3, 0.3, 4):
            for z in (0.2, 0.9):
                mb.sphere(0.015, (x0, y, z), self.brass, sub=1, scale=(0.5, 1, 1))
        self._part('body', mb, bevel=0.01)
        mb = MB()
        for i, z in enumerate(self.LAMP_Z):
            mb.sphere(0.034, (-0.07, -0.44, z), self.g_lamps[i].mat, sub=2, scale=(1, 0.6, 1))
        o = self._part('lamps', mb, bevel=0)
        o.parent = self.parts['body']

    LAMP_Z = (0.84, 0.72, 0.60, 0.48)
    HOP = (-0.85, 0.05)
    STK = (-0.2, 0.12)

    def _hopper(self):
        hx, hy = self.HOP
        mb = MB()
        mb.cyl(0.17, 0.07, (hx, hy, 0.985), self.brass, segs=40)
        mb.torus(0.17, 0.018, (hx, hy, 1.055), self.brass, seg=48)
        mb.lathe([(0.115, 1.05), (0.125, 1.12), (0.34, 1.42), (0.37, 1.52)], (hx, hy, 0), self.glass, segs=56)
        mb.torus(0.372, 0.02, (hx, hy, 1.52), self.brass, seg=64)
        mb.torus(0.235, 0.011, (hx, hy, 1.272), self.brass, seg=56)
        rnd = random.Random(4)
        for i in range(26):
            z = rnd.uniform(1.13, 1.33)
            rmax = 0.125 + (z - 1.12) * 0.716 - 0.055
            a, r = rnd.uniform(0, 2 * PI), rmax * math.sqrt(rnd.random())
            mb.sphere(0.04, (hx + r * math.cos(a), hy + r * math.sin(a), z), self.g_core.mat, sub=2)
        self._part('hopper', mb, bevel=0)

    def _stack(self):
        sx_, sy_ = self.STK
        mb = MB()
        mb.cyl(0.15, 0.04, (sx_, sy_, 0.985), self.brass, segs=40)
        mb.cyl(0.125, 0.36, (sx_, sy_, 1.02), self.copper, segs=40)
        mb.sphere(0.125, (sx_, sy_, 1.38), self.copper, sub=3, scale=(1, 1, 0.55))
        for z in (1.1, 1.32):
            mb.torus(0.127, 0.012, (sx_, sy_, z), self.brass, seg=40)
        mb.cyl(0.018, 0.09, (sx_, sy_, 1.43), self.brass, segs=12)
        mb.torus(0.062, 0.012, (sx_, sy_, 1.52), self.gun, seg=32, sub=8)
        mb.box((0.124, 0.014, 0.012), (sx_, sy_, 1.52), self.gun)
        mb.box((0.014, 0.124, 0.012), (sx_, sy_, 1.52), self.gun)
        mb.cyl(0.085, 0.05, (sx_, sy_ - 0.11, 1.2), self.brass, rot=(PI / 2, 0, 0), segs=40)
        mb.cyl(0.07, 0.006, (sx_, sy_ - 0.16, 1.2), self.face, rot=(PI / 2, 0, 0), segs=40)
        self._part('stack', mb, bevel=0.006)
        mb = MB()
        mb.box((0.01, 0.005, 0.062), (0, 0, 0.022), self.black)
        mb.cyl(0.01, 0.008, (0, 0.002, 0), self.brass, rot=(PI / 2, 0, 0), segs=10)
        o = self._part('needle', mb, bevel=0, loc=(sx_, sy_ - 0.168, 1.2))
        o.parent = self.parts['stack']

    def _pipes(self):
        mb = MB()
        tube(mb, [(-1.2, 0.12, 0.3), (-1.33, 0.12, 0.3), (-1.33, 0.12, 0.82), (-1.2, 0.12, 0.82)], 0.04, self.brass,
             corner=0.07)
        for z in (0.3, 0.82):
            mb.cyl(0.062, 0.025, (-1.245, 0.12, z), self.gun, rot=(0, PI / 2, 0), segs=20)
        sx_, sy_ = self.STK
        tube(mb, [(sx_ + 0.11, sy_, 1.24), (0.28, sy_, 1.24), (0.28, sy_, 0.8)], 0.03, self.copper, corner=0.08)
        mb.cyl(0.05, 0.025, (0.28, sy_, 0.8), self.brass, segs=20)
        hx, hy = self.HOP
        tube(mb, [(hx + 0.15, hy, 1.02), (-0.52, hy, 1.02), (-0.52, sy_, 1.16), (sx_ - 0.11, sy_, 1.16)], 0.022,
             self.brass, corner=0.05)
        self._part('pipes', mb, bevel=0)

    def _housing(self):
        mb = MB()
        for sy in (-1, 1):
            mb.box((0.45, 0.06, 0.7), (0.275, sy * 0.27, 0.45), self.steel)
        mb.box((0.45, 0.6, 0.08), (0.275, 0, 0.76), self.gun)
        mb.box((0.3, 0.014, 0.032), (0.275, -0.302, 0.62), self.g_slot.mat)
        mb.rbox((0.36, 0.09, 0.012), (0.275, -0.301, 0.62), self.gun, 0.03, rot=(PI / 2, 0, 0))
        mb.box((0.38, 0.46, 0.012), (0.275, 0, 0.714), self.g_core.mat)
        mb.rframe((0.62, 0.74), 0.05, 0.04, 0.022, (0.505, 0, 0.45), self.brass, rot=(PI / 2, 0, PI / 2))
        for z in (0.2, 0.4):
            mb.sphere(0.015, (0.12, -0.3, z), self.brass, sub=1, scale=(1, 0.5, 1))
            mb.sphere(0.015, (0.42, -0.3, z), self.brass, sub=1, scale=(1, 0.5, 1))
        self._part('housing', mb, bevel=0.008)

    def _conveyor(self):
        mb = MB()
        mb.box((1.2, 0.4, 0.03), (0.7, 0, 0.385), self.belt)
        mb.box((1.2, 0.4, 0.03), (0.7, 0, 0.265), self.rubber)
        mb.cyl(0.075, 0.4, (1.3, 0, 0.325), self.rubber, rot=(PI / 2, 0, 0), centre=True, segs=28)
        mb.cyl(0.028, 0.54, (1.3, 0, 0.325), self.brass, rot=(PI / 2, 0, 0), centre=True, segs=16)
        for sy in (-1, 1):
            mb.box((1.27, 0.035, 0.1), (0.72, sy * 0.235, 0.345), self.steel)
            mb.cyl(0.05, 0.022, (1.3, sy * 0.262, 0.325), self.brass, rot=(PI / 2, 0, 0), centre=True, segs=6)
            for x in (0.64, 1.2):
                mb.box((0.05, 0.035, 0.2), (x, sy * 0.235, 0.2), self.gun)
                mb.rbox((0.12, 0.09, 0.02), (x, sy * 0.235, 0.11), self.gun, 0.02)
            for x in linspace(0.62, 1.2, 4):
                mb.sphere(0.012, (x, sy * 0.254, 0.36), self.brass, sub=1, scale=(1, 0.5, 1))
        self._part('conveyor', mb, bevel=0.007)

    GEARS = ((16, (-0.85, 0.50)), (9, (-0.62, 0.693)), (12, (-0.383, 0.607)))

    def _gears(self):
        mod = 0.024
        phi = [0.0, 0.0, 0.0]
        (n0, c0), (n1, c1), (n2, c2) = self.GEARS
        t01 = math.atan2(c1[1] - c0[1], c1[0] - c0[0])
        phi[0] = t01
        phi[1] = t01 + PI - PI / n1
        t12 = math.atan2(c2[1] - c1[1], c2[0] - c1[0])
        p1, p2 = 2 * PI / n1, 2 * PI / n2
        u = ((t12 - phi[1]) % p1) / p1
        phi[2] = t12 + PI - ((0.5 - u) % 1.0) * p2
        ratio = [1.0, -n0 / n1, n0 / n2]
        for i, (N, cc) in enumerate(self.GEARS):
            rp = mod * N / 2
            rr, rt, p = rp - 1.15 * mod, rp + 0.95 * mod, 2 * PI / N
            pts = []
            for k in range(N):
                for da, r in ((-0.27, rr), (-0.13, rt), (0.13, rt), (0.27, rr)):
                    pts.append((r * math.cos((k + da) * p), r * math.sin((k + da) * p)))
            mb = MB()
            mb.prism(pts, 0.045, (0, 0, 0), self.brass, smooth_=False)
            mb.cyl(rp * 0.34, 0.07, (0, 0, 0), self.gun, rot=(PI / 2, 0, 0), centre=True, segs=24)
            mb.cyl(rp * 0.14, 0.085, (0, 0, 0), self.steel, rot=(PI / 2, 0, 0), centre=True, segs=6)
            nh = 5 if N >= 12 else 4
            for k in range(nh):
                a = 2 * PI * k / nh
                mb.cyl(rp * 0.15, 0.006, (rp * 0.6 * math.cos(a), -0.024, rp * 0.6 * math.sin(a)), self.black,
                       rot=(PI / 2, 0, 0), centre=True, segs=14)
            o = self._part('gear%d' % i, mb, bevel=0.004, loc=(cc[0], -0.462, cc[1]))
            o.rotation_euler = (0, -phi[i], 0)
            self.gears.append((o, phi[i], ratio[i]))

    # ---- animation
    def run(self, f0, f1, power=None, speed=1.0):
        """Bake gears, belt, lamps and gauge needle. power: fn(frame) -> 0..1 (default: running the whole time)."""
        pw = power or (lambda f: 1.0)
        acc = [0.0]
        for f in range(f0 - 1, f1 + 2):
            acc.append(acc[-1] + pw(f) * speed)

        def A(f):
            return acc[int(clamp(f - (f0 - 1), 0, len(acc) - 1))]
        for o, ph, ra in self.gears:
            L.bake(o, 'rotation_euler', lambda f, ph=ph, ra=ra: (0.0, -(ph + ra * 0.085 * A(f)), 0.0), f0 - 1, f1 + 1)
        L.bake_sock(self.belt_off, lambda f: BELT_V * A(f), f0 - 1, f1 + 1)
        for i, g in enumerate(self.g_lamps):
            L.bake_glow(g, f0, f1, gain=lambda f, i=i: pw(f) * (0.3 + 1.1 * max(0.0, math.sin(f * 0.26 - i * 1.25)) ** 2)
                        + 0.03)
        L.bake_glow(self.g_slot, f0, f1, gain=lambda f: pw(f) * (0.8 + 0.3 * math.sin(f * 0.4)) + 0.02)
        L.bake_glow(self.g_core, f0, f1, gain=lambda f: pw(f) * (0.85 + 0.15 * math.sin(f * 0.17)) + 0.03)
        L.bake(self.parts['needle'], 'rotation_euler',
               lambda f: (0.0, pw(f) * (0.7 + 0.25 * math.sin(f * 0.21) + 0.1 * math.sin(f * 0.57)) - 0.9, 0.0), f0, f1)


def wire_machine(c, glow, loc=(0, 0, 0), scale=1.0, name='wire', thick=0.018):
    """The machine's main volumes as glowing lines (a Wireframe modifier on a plain cage). Origin = base centre."""
    mb = MB()
    m = glow.mat
    mb.box((2.8, 1.0, 0.1), (0, 0, 0.05), m)
    mb.box((1.27, 0.84, 0.88), (-0.585, 0, 0.54), m)
    mb.cyl(0.12, 0.47, (-0.85, 0.05, 1.05), m, segs=10, r2=0.37)
    mb.cyl(0.125, 0.4, (-0.2, 0.12, 1.0), m, segs=8)
    mb.box((0.45, 0.6, 0.7), (0.275, 0, 0.45), m)
    mb.box((0.83, 0.47, 0.13), (0.915, 0, 0.335), m)
    for x in (0.64, 1.2):
        mb.box((0.05, 0.47, 0.2), (x, 0, 0.2), m)
    for N, cc in Machine.GEARS:
        mb.cyl(0.012 * N, 0.04, (cc[0], -0.46, cc[1]), m, rot=(PI / 2, 0, 0), centre=True, segs=10)
    mb.box((0.94, 0.02, 0.64), (-0.65, -0.43, 0.56), m)
    o = mb.obj(name, c, bevel=0, loc=loc, wn=False)
    o.scale = (scale, scale, scale)
    wf = o.modifiers.new('wire', 'WIREFRAME')
    wf.thickness = thick
    wf.use_replace = True
    wf.use_boundary = True
    o.visible_shadow = False
    return o


def make_cubes(c, n, size=0.24, name='cube'):
    """n glossy blue cubes sharing one mesh (origin at the centre)."""
    m = _m('cube_blue', lambda: L.pbr('cube_blue', dim(col('#1F5CFF'), 0.42), rough=0.16, Coat_Weight=1.0, Coat_Roughness=0.03,
                                      Coat_IOR=1.6))
    mb = MB()
    mb.box((size, size, size), (0, 0, 0), m)
    first = mb.obj(name + '0', c, bevel=size * 0.14, segs=4)
    first.rotation_mode = 'QUATERNION'
    out = [first]
    for i in range(1, n):
        o = clone(first, c, '%s%d' % (name, i))
        o.rotation_mode = 'QUATERNION'
        out.append(o)
    return out


# ---------------------------------------------------------------- the ask

class Orb:
    """A glowing glass marble: glossy shell, light from inside (brightest at the centre). .obj, .gain, .light."""

    def __init__(self, c, r=0.13, color=None, strength=1.7, name='orb', light=14.0, loc=(0, 0, 0), parent=None,
                 mat_only=False):
        color = color or L.WARMWHITE
        m, n, l = L._new_mat(name + '_m')
        b = n['Principled BSDF']
        b.inputs['Base Color'].default_value = dim(color, 0.35)
        b.inputs['Roughness'].default_value = 0.08
        b.inputs['Coat Weight'].default_value = 1.0
        b.inputs['Coat Roughness'].default_value = 0.02
        lw = n.new('ShaderNodeLayerWeight')
        lw.inputs['Blend'].default_value = 0.42
        inner = L._math(n, l, 'POWER', L._math(n, l, 'SUBTRACT', 1.0, lw.outputs['Facing'], True), 1.5)
        mask = L._math(n, l, 'ADD', L._math(n, l, 'MULTIPLY', inner, 0.8), 0.2)
        g = n.new('ShaderNodeValue')
        g.outputs[0].default_value = 1.0
        b.inputs['Emission Color'].default_value = (*color[:3], 1)
        l.new(L._math(n, l, 'MULTIPLY', L._math(n, l, 'MULTIPLY', g.outputs[0], strength), mask),
              b.inputs['Emission Strength'])
        self.mat, self.gain, self.r, self.watts = m, g.outputs[0], r, light
        if mat_only:
            return
        mb = MB()
        mb.sphere(r, (0, 0, 0), m, sub=4)
        self.obj = mb.obj(name, c, bevel=0, loc=loc, parent=parent, wn=False)
        self.obj.rotation_mode = 'QUATERNION'
        self.light = L.light(name + '_l', 'POINT', c, (0, 0, 0), light, color, size=r * 0.9, parent=self.obj,
                             shadow=False)

    def bake(self, fn, f0, f1):
        L.bake_sock(self.gain, fn, f0, f1)
        L.bake(self.light.data, 'energy', lambda f: fn(f) * self.watts, f0, f1)


class Pedestal:
    """A small turned stand with a brass dish and a ring of light round it (.ring: warm white, tint -> green).
    .seat(r) is where the centre of a sphere of radius r rests."""

    def __init__(self, c, loc, h=0.66, name='ped'):
        self.loc, self.h = Vector(loc), h
        self.ring = L.emissive(name + '_ring', L.WARMWHITE, 6.0, tint_color=L.GREEN)
        wal, br = M_walnut(), M_brass()
        mb = MB()
        mb.lathe([(0, 0), (0.27, 0), (0.285, 0.03), (0.265, 0.07), (0.17, 0.1), (0.135, 0.17), (0.115, h - 0.17),
                  (0.15, h - 0.1), (0.225, h - 0.055), (0.25, h - 0.03)], (0, 0, 0), wal, segs=56)
        mb.lathe([(0.25, h - 0.03), (0.262, h - 0.015), (0.25, h), (0.205, h), (0.1, h - 0.024), (0, h - 0.03)], (0, 0, 0),
                 br, segs=56)
        for z in (0.105, h - 0.105):
            mb.torus(0.155, 0.014, (0, 0, z), br, seg=48)
        mb.torus(0.228, 0.013, (0, 0, h + 0.006), self.ring.mat, seg=64)
        self.obj = mb.obj(name, c, bevel=0, loc=loc, wn=False)
        self.glow = L.light(name + '_glow', 'POINT', c, self.loc + Vector((0, 0, h + 0.12)), 0.0, L.GREEN, size=0.15,
                            shadow=False)

    def seat(self, r):
        return self.loc + Vector((0, 0, self.h - 0.03 + r * 0.93))

    @property
    def top(self):
        return self.loc + Vector((0, 0, self.h))


class OrderCard:
    """The order: a framed glass card on a small stand, showing a glowing sphere. .root (place), .rock (animate
    rotation_euler to rock it on its base), .orb, .mark (empty at the sphere)."""

    def __init__(self, c, loc, yaw=0.0, name='card'):
        self.root = L.empty(name, c, loc, rot=(0, 0, yaw))
        self.rock = L.empty(name + '_rock', c, parent=self.root)
        wal, br = M_walnut(), M_brass()
        ink = G('card_ink', L.WARMWHITE, 3.0)
        gl = _m('card_glass', lambda: thin_glass('card_glass', (0.8, 0.9, 1.0), rough=0.06))
        mb = MB()
        mb.rbox((0.7, 0.26, 0.055), (0, 0, 0.0275), wal, 0.04)
        mb.rframe((0.62, 0.18), 0.03, 0.016, 0.01, (0, 0, 0.055), br)
        mb.obj(name + '_base', c, bevel=0.008, parent=self.rock)
        tiltp = L.empty(name + '_tilt', c, (0, 0.02, 0.05), parent=self.rock, rot=(-0.13, 0, 0))
        mb = MB()
        mb.rbox((0.6, 0.82, 0.022), (0, 0, 0.44), gl, 0.05, rot=(PI / 2, 0, 0))
        mb.rframe((0.66, 0.88), 0.06, 0.036, 0.05, (0, 0, 0.44), br, rot=(PI / 2, 0, 0))
        mb.torus(0.2, 0.009, (0, -0.02, 0.54), ink.mat, rot=(PI / 2, 0, 0), seg=56, sub=8)
        for i, w in enumerate((0.36, 0.26, 0.31)):
            mb.box((w, 0.008, 0.022), (-0.18 + w / 2, -0.02, 0.24 - i * 0.055), ink.mat)
        mb.obj(name + '_plate', c, bevel=0.006, parent=tiltp)
        self.orb = Orb(c, 0.125, L.WARMWHITE, 3.0, name + '_orb', light=10.0, loc=(0, -0.03, 0.54), parent=tiltp)
        self.mark = L.empty(name + '_mark', c, (0, -0.03, 0.54), parent=tiltp)
        self.top = L.empty(name + '_top', c, (0, 0, 0.9), parent=tiltp)


# ---------------------------------------------------------------- small props

def rack(c, loc, w=1.2, d=0.8, h=3.6, units=9, name='rack', leds=None, scale=1.0, yaw=0.0):
    """A server rack; its front faces -y. leds: three Glow objects (blink them with blink())."""
    gun, steel, black = M_gun(), M_steel(), M_black()
    leds = leds or rack_leds()
    plate = _m('rack_plate', lambda: L.pbr('rack_plate', col('#23272F'), rough=0.42, metal=0.8))
    mb = MB()
    mb.rbox((w, d, h), (0, 0, h / 2), gun, 0.05)
    mb.box((w - 0.14, 0.02, h - 0.16), (0, -d / 2 - 0.004, h / 2), black)
    uh = (h - 0.3) / units
    rnd = random.Random(7)
    for i in range(units):
        z = 0.15 + uh * (i + 0.5)
        mb.box((w - 0.22, 0.03, uh * 0.78), (0, -d / 2 - 0.02, z), plate)
        for k in range(5):
            mb.box((0.035, 0.012, 0.035), (-w / 2 + 0.2 + k * 0.075, -d / 2 - 0.037, z + uh * 0.18),
                   leds[rnd.randrange(3)].mat)
        for k in range(7):
            mb.box((0.02, 0.012, uh * 0.42), (w / 2 - 0.2 - k * 0.045, -d / 2 - 0.037, z), black)
        mb.box((w - 0.3, 0.012, 0.012), (0, -d / 2 - 0.037, z - uh * 0.26), steel)
    for sx in (-1, 1):
        mb.box((0.03, 0.03, h - 0.1), (sx * (w / 2 - 0.045), -d / 2 - 0.012, h / 2), steel)
    o = mb.obj(name, c, bevel=0.008, loc=loc, rot=(0, 0, yaw))
    o.scale = (scale, scale, scale)
    return o


def rack_leds():
    return [G('rack_led0', L.BLUE, 7.0), G('rack_led1', col('#9FC2FF'), 6.0), G('rack_led2', L.BLUE, 7.0)]


def blink(glow, f0, f1, seed=1, period=5, base=0.25, on=0.6):
    def gain(f):
        return 1.0 if random.Random(seed * 131 + (f + seed * 3) // period).random() < on else base
    L.bake_glow(glow, f0, f1, gain=gain)


def blink_rack(f0, f1):
    for i, g in enumerate(rack_leds()):
        blink(g, f0, f1, seed=i + 1, period=4 + 2 * i)


def tower(c, loc, size=(1.1, 1.1, 2.8), name='tower', scale=1.0):
    """A small lit glass tower for the business mesa (kept in soft focus)."""
    body = _m('tower_body', lambda: L.pbr('tower_body', col('#18222F'), rough=0.1, metal=0.5))
    lit = G('tower_lit', col('#FFAE55'), 1.5)
    off = _m('tower_off', lambda: L.pbr('tower_off', col('#2C3A4E'), rough=0.1, metal=0.3))
    sx, sy, sz = size
    mb = MB()
    mb.rbox(size, (0, 0, sz / 2), body, 0.08)
    mb.rbox((sx * 0.7, sy * 0.7, 0.12), (0, 0, sz + 0.06), body, 0.06)
    rnd = random.Random(5)
    floors = int(sz / 0.26)
    for i in range(floors):
        z = 0.2 + i * (sz - 0.3) / floors
        for k in range(4):
            u = -sx / 2 + sx * (k + 0.5) / 4
            mb.box((sx / 4 * 0.78, 0.01, 0.15), (u, -sy / 2 - 0.004, z), lit.mat if rnd.random() < 0.72 else off)
            mb.box((0.01, sy / 4 * 0.78, 0.15), (-sx / 2 - 0.004, u, z), lit.mat if rnd.random() < 0.72 else off)
            mb.box((0.01, sy / 4 * 0.78, 0.15), (sx / 2 + 0.004, u, z), lit.mat if rnd.random() < 0.6 else off)
    o = mb.obj(name, c, bevel=0.006, loc=loc)
    o.scale = (scale, scale, scale)
    return o


def deck(c, name='deck'):
    """A thick comb-bound slide deck lying flat, origin at the centre of its underside. 0.56 x 0.4 x 0.09."""
    paper = _m('deck_paper', lambda: L.pbr('deck_paper', col('#F1EEE6'), rough=0.62, brushed=(1, 1, 70), bump=0.35,
                                           bump_scale=14, bump_dist=0.003))
    cover = _m('deck_cover', lambda: L.pbr('deck_cover', col('#F4F1EA'), rough=0.3, Coat_Weight=0.6,
                                           Coat_Roughness=0.1))
    ink = _m('deck_ink', lambda: L.pbr('deck_ink', col('#23262E'), rough=0.4))
    ink2 = _m('deck_ink2', lambda: L.pbr('deck_ink2', col('#8E929B'), rough=0.4))
    w, d, h = 0.56, 0.4, 0.09
    mb = MB()
    mb.box((w - 0.02, d - 0.03, h - 0.016), (0, 0.008, h / 2), paper)
    mb.rbox((w, d, 0.01), (0, 0, h - 0.005), cover, 0.02)
    mb.rbox((w, d, 0.01), (0, 0, 0.005), cover, 0.02)
    mb.box((0.3, 0.04, 0.004), (-0.08, 0.09, h + 0.001), ink)
    mb.box((0.2, 0.02, 0.004), (-0.13, 0.035, h + 0.001), ink2)
    for i, bh in enumerate((0.05, 0.085, 0.065, 0.11)):
        mb.box((0.035, bh, 0.004), (0.02 + i * 0.05, -0.15 + bh / 2, h + 0.001), ink if i == 3 else ink2)
    mb.cyl(0.05, 0.004, (-0.15, -0.09, h), ink2, segs=24)
    for x in linspace(-w / 2 + 0.04, w / 2 - 0.04, 12):
        mb.torus(0.052, 0.007, (x, -d / 2 + 0.012, h / 2), ink, rot=(0, PI / 2, 0), seg=20, sub=6)
    return mb.obj(name, c, bevel=0.004)


class Briefcase:
    """A charcoal leather case lying flat on a table, hinged at the back. .lid.rotation_euler.x = -angle to open."""
    W, D, H = 0.7, 0.5, 0.09

    def __init__(self, c, loc, yaw=0.0, name='case'):
        W_, D_, H_ = self.W, self.D, self.H
        lea, br = M_leather(), M_brass()
        lining = _m('case_lining', lambda: L.pbr('case_lining', col('#7A5A38'), rough=0.8))
        self.root = L.empty(name, c, loc, rot=(0, 0, yaw))
        mb = MB()
        mb.rbox((W_, D_, 0.02), (0, 0, 0.01), lea, 0.06)
        mb.rframe((W_, D_), 0.06, 0.03, H_, (0, 0, H_ / 2), lea)
        mb.rbox((W_ - 0.06, D_ - 0.06, 0.006), (0, 0, 0.023), lining, 0.035)
        mb.rframe((W_ + 0.004, D_ + 0.004), 0.062, 0.012, 0.012, (0, 0, H_ - 0.006), br)
        mb.torus(0.1, 0.016, (0, -D_ / 2 - 0.004, H_ * 0.55), lea, seg=28, sub=10, arc=(PI, 2 * PI))
        for sx in (-1, 1):
            mb.box((0.05, 0.016, 0.05), (sx * 0.2, -D_ / 2 - 0.004, H_ * 0.6), br)
        mb.obj(name + '_base', c, bevel=0.006, parent=self.root)
        mb = MB()
        mb.rbox((W_, D_, 0.02), (0, -D_ / 2, H_ - 0.01), lea, 0.06)
        mb.rframe((W_, D_), 0.06, 0.03, H_, (0, -D_ / 2, H_ / 2), lea)
        mb.rbox((W_ - 0.06, D_ - 0.06, 0.006), (0, -D_ / 2, H_ - 0.023), lining, 0.035)
        for sx in (-1, 1):
            mb.box((0.05, 0.016, 0.04), (sx * 0.2, -D_ - 0.004, 0.03), br)
        self.lid = mb.obj(name + '_lid', c, bevel=0.006, loc=(0, D_ / 2, H_), parent=self.root)


class Drone:
    """A small hovering agent pod: one amber eye (local +x is forward), a work arm, a thin beam of light.
    fly() bakes its flight; .beam scale.x is the beam length (0 = off)."""

    def __init__(self, c, name, scale=1.0):
        self.s = scale
        shell = _m('drone_shell', lambda: L.pbr('drone_shell', col('#3B404B'), rough=0.26, metal=0.55, Coat_Weight=1.0,
                                                Coat_Roughness=0.04))
        gun, br = M_gun(), M_brass()
        eye = G('drone_eye', col('#FFA21F'), 7.0)
        thr = G('drone_thr', col('#FFB45A'), 1.6)
        self.g_beam = G('drone_beam', col('#FF9A1F'), 3.2)
        self.root = L.empty(name, c)
        self.root.scale = (scale, scale, scale)
        mb = MB()
        prof = [(0.155 * math.sin(a) ** 0.85, -0.085 * math.cos(a)) for a in linspace(0.0, PI, 22)]
        prof[0], prof[-1] = (0.0, -0.085), (0.0, 0.085)
        mb.lathe(prof, (0, 0, 0), shell, segs=40)
        mb.torus(0.153, 0.012, (0, 0, 0), gun, seg=40, sub=8)
        mb.torus(0.062, 0.014, (0.142, 0, 0.012), gun, rot=(0, PI / 2, 0), seg=24, sub=8)
        mb.sphere(0.06, (0.138, 0, 0.012), eye.mat, sub=3, scale=(0.62, 1, 1))
        mb.torus(0.075, 0.012, (0, 0, -0.074), thr.mat, seg=32, sub=8)
        mb.cyl(0.006, 0.09, (-0.06, 0, 0.07), gun, segs=8)
        mb.sphere(0.013, (-0.06, 0, 0.165), eye.mat, sub=1)
        tube(mb, [(0.05, 0, -0.07), (0.15, 0, -0.14), (0.25, 0, -0.11)], 0.011, gun, corner=0.03, sides=8)
        mb.cyl(0.016, 0.03, (0.25, 0, -0.11), br, rot=(0, PI / 2, 0), segs=10)
        self.body = mb.obj(name + '_body', c, bevel=0, parent=self.root, wn=False)
        mb = MB()
        mb.cyl(0.0055, 1.0, (0, 0, 0), self.g_beam.mat, rot=(0, PI / 2, 0), segs=8)
        self.beam = mb.obj(name + '_beam', c, bevel=0, loc=(0.16, 0, 0.012), parent=self.root, wn=False)
        self.beam.scale = (0.0001, 1, 1)
        self.beam.visible_shadow = False
        self.light = L.light(name + '_l', 'POINT', c, (0.24, 0, 0), 5.0, L.AMBER, size=0.05, parent=self.root,
                             shadow=False)
        self.tip = Vector((0.28, 0, -0.11))

    def fly(self, pos, look, f0, f1, beam=None, bob=0.035, seed=0):
        """pos(f), look(f) -> world points. beam(f) -> 0..1 of the way from the eye to the look point."""
        yaw_prev = [None]

        def state(f):
            p = Vector(pos(f)) + Vector((0, 0, bob * math.sin(f * 0.23 + seed * 1.7)))
            d = Vector(look(f)) - p
            yaw = math.atan2(d.y, d.x)
            pitch = -math.atan2(d.z, max(1e-6, math.hypot(d.x, d.y)))
            return p, yaw, clamp(pitch, -1.2, 1.2), d.length
        yaws = {}
        prev = None
        for f in range(f0 - 1, f1 + 2):
            y = state(f)[1]
            if prev is not None:
                while y - prev > PI:
                    y -= 2 * PI
                while y - prev < -PI:
                    y += 2 * PI
            yaws[f] = prev = y

        def rot(f):
            v = Vector(pos(f + 1)) - Vector(pos(f - 1))
            p, _, pitch, _ = state(f)
            y = yaws[f]
            side = -v.x * math.sin(y) + v.y * math.cos(y)
            return (clamp(-side * 2.2, -0.45, 0.45), pitch, y)
        L.bake_xform(self.root, f0 - 1, f1 + 1, loc=lambda f: state(f)[0], rot=rot)
        if beam:
            L.bake(self.beam, 'scale', lambda f: (max(0.0001, beam(f) * (state(f)[3] / self.s - 0.16)), 1, 1),
                   f0 - 1, f1 + 1)


class Sparks:
    """A spray of welding sparks with a flickering light. bake(origin(f), active(f), f0, f1)."""

    def __init__(self, c, n=12, name='spark'):
        g = G('spark_hot', col('#FFC46B'), 40.0)
        mb = MB()
        mb.sphere(0.011, (0, 0, 0), g.mat, sub=1)
        first = mb.obj(name + '0', c, bevel=0, wn=False)
        first.visible_shadow = False
        self.objs = [first] + [clone(first, c, '%s%d' % (name, i)) for i in range(1, n)]
        self.light = L.light(name + '_l', 'POINT', c, (0, 0, 0), 0.0, col('#BFD8FF'), size=0.04, shadow=False)

    def bake(self, origin, active, f0, f1, seed=1, watts=60.0):
        for i, o in enumerate(self.objs):
            rs = random.Random(seed * 977 + i)
            life, off = rs.randint(6, 11), rs.randint(0, 10)

            def st(f, i=i, life=life, off=off):
                k, age = divmod(f + off, life)
                if not active(f - age):
                    return Vector(origin(f)), 0.0
                r = random.Random(seed * 1000 + i * 97 + k)
                v = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0.3, 2.0))) * 0.03
                return Vector(origin(f - age)) + v * age + Vector((0, 0, -0.0045 * age * age)), 1.0 - age / life
            L.bake_xform(o, f0, f1, loc=lambda f, st=st: st(f)[0], scale=lambda f, st=st: max(0.0001, st(f)[1]))
        L.bake(self.light, 'location', lambda f: tuple(origin(f)), f0, f1)
        L.bake(self.light.data, 'energy',
               lambda f: watts * random.Random(seed * 31 + f).uniform(0.3, 1.0) if active(f) else 0.0, f0, f1)


def bar_mat():
    def make():
        m, n, l = L._new_mat('skill_bar')
        b = n['Principled BSDF']
        b.inputs['Base Color'].default_value = (0.035, 0.038, 0.045, 1)
        b.inputs['Roughness'].default_value = 0.18
        b.inputs['Coat Weight'].default_value = 1.0
        oi = n.new('ShaderNodeObjectInfo')
        l.new(oi.outputs['Color'], b.inputs['Emission Color'])
        l.new(L._math(n, l, 'MULTIPLY', oi.outputs['Alpha'], 7.0), b.inputs['Emission Strength'])
        return m
    return _m('skill_bar', make)


class Bars:
    """Four light bars floating above a pawn's head (the four skills). bake(i, fn, f0, f1): fn(f) -> (r, g, b,
    brightness 0..1). They follow the pawn's root."""
    OFF = (0.5, 0.6, 0.8, 0.012)

    def __init__(self, c, pw, yaw=0.0, z=1.3, lit=0, color=None):
        self.root = L.empty(pw.name + '_bars', c, (0, 0, z), parent=pw.root, rot=(0, 0, yaw))
        m = bar_mat()
        self.objs = []
        for i in range(4):
            mb = MB()
            mb.rbox((0.078, 0.2, 0.04), (0, 0, 0), m, 0.032, rot=(PI / 2, 0, 0))
            o = mb.obj('%s_bar%d' % (pw.name, i), c, bevel=0.008, loc=((i - 1.5) * 0.114, 0, 0), parent=self.root)
            o.color = self.OFF
            o.visible_shadow = False
            self.objs.append(o)
        mb = MB()
        mb.rbox((0.48, 0.03, 0.016), (0, 0, -0.128), M_gun(), 0.007, rot=(PI / 2, 0, 0))
        mb.obj(pw.name + '_barrail', c, bevel=0.003, parent=self.root)
        if lit:
            self.set(lit, color or L.BLUE)

    def set(self, n, color, k=1.0):
        for i, o in enumerate(self.objs):
            o.color = (color[0], color[1], color[2], k) if i < n else self.OFF

    def bake(self, i, fn, f0, f1):
        L.bake(self.objs[i], 'color', fn, f0, f1)


def keyboard(c, loc, yaw=0.0, name='kbd'):
    """A small dark keyboard, unlit."""
    cap = _m('kbd_cap', lambda: L.pbr('kbd_cap', col('#191B21'), rough=0.42))
    mb = MB()
    mb.rbox((1.06, 0.4, 0.05), (0, 0, 0.025), M_gun(), 0.04)
    for r in range(4):
        n = 13 if r < 3 else 0
        for k in range(n):
            mb.box((0.06, 0.06, 0.026), (-0.468 + k * 0.078 + r * 0.012 - 0.018, 0.13 - r * 0.08, 0.06), cap)
    mb.box((0.14, 0.06, 0.026), (-0.42, -0.11, 0.06), cap)
    mb.box((0.42, 0.06, 0.026), (-0.02, -0.11, 0.06), cap)
    mb.box((0.14, 0.06, 0.026), (0.37, -0.11, 0.06), cap)
    return mb.obj(name, c, bevel=0.007, loc=loc, rot=(0.05, 0, yaw))


def podium(c, loc, name='podium', h=0.22):
    """A conductor's step: walnut block with a brass inlay on a dark plinth. The top is at loc.z + h."""
    mb = MB()
    mb.rbox((1.1, 1.1, 0.06), (0, 0, 0.03), M_gun(), 0.12)
    mb.rbox((0.92, 0.92, h - 0.06), (0, 0, 0.06 + (h - 0.06) / 2), M_walnut(), 0.1)
    mb.rframe((0.8, 0.8), 0.07, 0.02, 0.012, (0, 0, h), M_brass())
    return mb.obj(name, c, bevel=0.01, loc=loc)


class Nameplate:
    """A brass desk nameplate (a wedge) engraved with one word. .root sits on its front bottom edge: rotate
    .root.rotation_euler.x from 0 to FLAT to tip it onto its face."""
    FLAT = 2.28

    def __init__(self, c, loc, word='TITLE', yaw=0.0, name='plate', width=1.05):
        self.root = L.empty(name, c, loc, rot=(0, 0, yaw))
        br = _m('plate_brass', lambda: L.pbr('plate_brass', col('#E2B458'), rough=0.36, metal=0.35))
        dark = _m('plate_ink', lambda: L.pbr('plate_ink', col('#15120C'), rough=0.5))
        wal = M_walnut()
        mb = MB()
        mb.prism([(-0.01, 0.0), (0.27, 0.0), (0.2, 0.235)], width, (0, 0, 0), br, rot=(0, 0, PI / 2), smooth_=False)
        mb.box((width + 0.04, 0.3, 0.02), (0, 0.13, 0.0), wal)
        self.obj = mb.obj(name + '_body', c, bevel=0.008, parent=self.root)
        a = math.atan2(0.235, 0.21)
        mid = Vector((0, 0.095, 0.1175)) + Vector((0, -math.sin(a), math.cos(a))) * 0.004
        self.text = L.text(name + '_txt', word, 0.185, c, dark, loc=mid, rot=(a, 0, 0), extrude=0.003, spacing=1.12,
                           parent=self.root)


# ---------------------------------------------------------------- the workshop (engineering side)

class Workshop:
    """A workbench in a dark workshop. The bench top is the stage: z = 0 is its work mat. A pegboard wall with
    tools at y = WALL_Y, a server rack at the right, a lamp at the left. Lights in .lights."""
    WALL_Y = 1.78
    FLOOR_Z = -1.5

    def __init__(self, night=False, name='workshop', target=(0, 0, 0.5)):
        self.c = c = L.coll(name)
        self.night = night
        gun, steel, brass, black, oak, wal = M_gun(), M_steel(), M_brass(), M_black(), M_oak(), M_walnut()
        wy = self.WALL_Y
        # floor and bench
        mb = MB()
        fm = L.board_mat('ws_floor', rough=0.92)
        fm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.04
        mb.box((60, 60, 0.2), (0, 0, self.FLOOR_Z - 0.1), fm)
        mb.obj('ws_floor', c, bevel=0, wn=False)
        mat_ = _m('ws_mat', lambda: L.pbr('ws_mat', col('#17181C'), rough=0.8))
        line = _m('ws_matline', lambda: L.pbr('ws_matline', col('#3C404A'), rough=0.6))
        mb = MB()
        mb.rbox((10.4, 3.1, 0.16), (0.3, 0.05, -0.092), oak, 0.1)
        mb.rframe((10.46, 3.16), 0.12, 0.04, 0.12, (0.3, 0.05, -0.11), gun)
        mb.rbox((8.2, 2.3, 0.012), (0.3, -0.1, -0.006), mat_, 0.08)
        for x in linspace(-3.5, 4.1, 20):
            mb.box((0.008, 2.14, 0.002), (x, -0.1, 0.0), line)
        for y in linspace(-1.1, 0.9, 6):
            mb.box((8.04, 0.008, 0.002), (0.3, y, 0.0), line)
        for sx in (-4.6, 5.2):
            for sy in (-1.3, 1.4):
                mb.box((0.16, 0.16, 1.34), (sx, sy, -0.84), gun)
        enamel = _m('ws_drawer', lambda: L.pbr('ws_drawer', col('#171C26'), rough=0.34, Coat_Weight=0.6,
                                               Coat_Roughness=0.1))
        mb.box((9.9, 2.7, 1.2), (0.3, 0.05, -0.8), gun)
        for i, x in enumerate(linspace(-3.9, 4.5, 7)):
            for z, hh in ((-0.42, 0.36), (-0.9, 0.5)):
                mb.rbox((1.3, hh, 0.04), (x, -1.31, z), enamel, 0.04, rot=(PI / 2, 0, 0))
                mb.rbox((0.42, 0.05, 0.035), (x, -1.345, z + hh * 0.2), brass, 0.02, rot=(PI / 2, 0, 0))
        mb.obj('ws_bench', c, bevel=0.012)
        # wall, pegboard, shelf
        wallm = _m('ws_wall', lambda: L.pbr('ws_wall', col('#1A1C22'), rough=0.85, bump=0.2, bump_scale=30,
                                            bump_dist=0.004))
        peg = _m('ws_peg', lambda: dots('ws_peg', col('#2E313A'), col('#0C0D10')))
        mb = MB()
        mb.box((18, 0.3, 7.0), (0.3, wy + 0.15, 2.0), wallm)
        mb.obj('ws_wall', c, bevel=0, wn=False)
        mb = MB()
        px = -1.2
        mb.box((6.2, 0.05, 2.3), (px, wy - 0.025, 1.8), peg)
        mb.rframe((6.3, 2.4), 0.05, 0.06, 0.08, (px, wy - 0.04, 1.8), gun, rot=(PI / 2, 0, 0))
        mb.box((6.4, 0.42, 0.06), (px, wy - 0.21, 3.12), oak)
        for x in (px - 2.6, px, px + 2.6):
            mb.prism([(0, 0), (0.3, 0), (0, -0.3)], 0.04, (x, wy - 0.02, 3.09), gun, rot=(0, 0, -PI / 2), smooth_=False)
        self.g_led = G('ws_led', L.BLUE, 9.0)
        mb.box((6.1, 0.03, 0.03), (px, wy - 0.38, 3.075), self.g_led.mat)
        binm = [_m('ws_bin%d' % i, lambda i=i: L.pbr('ws_bin%d' % i, col(('#1F3A66', '#3A3F4A', '#27456F')[i]), rough=0.4,
                                                     Coat_Weight=0.4)) for i in range(3)]
        for i, x in enumerate(linspace(px - 2.7, px + 2.7, 8)):
            hh = 0.26 + 0.1 * ((i * 7) % 3)
            mb.rbox((0.5, 0.32, hh), (x, wy - 0.2, 3.15 + hh / 2), binm[i % 3], 0.04)
            mb.box((0.2, 0.01, 0.07), (x, wy - 0.362, 3.15 + hh * 0.55), brass)
        mb.obj('ws_pegboard', c, bevel=0.008)
        self._tools(px, wy - 0.07)
        # server rack
        blink_leds = rack_leds()
        self.rack = rack(c, (3.35, 1.3, self.FLOOR_Z), w=1.35, d=0.9, h=4.45, units=11, name='ws_rack', leds=blink_leds)
        self.rack2 = rack(c, (4.85, 1.3, self.FLOOR_Z), w=1.35, d=0.9, h=4.45, units=11, name='ws_rack2',
                          leds=blink_leds)
        # bench clutter (kept clear of the working area)
        self._clutter()
        # light
        t = Vector(target)
        k = 0.22 if night else 1.0
        self.lights = {
            'key': L.light('ws_key', 'AREA', c, t + Vector((-5.5, -7.0, 7.0)), 5200 * k, col('#FFE2C4'), size=3.4,
                           target=t),
            'top': L.light('ws_top', 'AREA', c, t + Vector((0.5, -0.6, 5.2)), 380 * k, col('#F3F0EA'), size=5.0,
                           target=t),
            'rim': L.light('ws_rim', 'AREA', c, t + Vector((4.2, 1.0, 4.6)), 1000 * (0.7 if night else 1.0), L.BLUE,
                           size=2.2, target=t + Vector((0, -0.2, 0))),
            'rim2': L.light('ws_rim2', 'AREA', c, t + Vector((-4.6, 1.0, 3.8)), 520 * (0.7 if night else 1.0), L.BLUE,
                            size=2.0, target=t),
            'fill': L.light('ws_fill', 'AREA', c, t + Vector((3.5, -7.5, 2.2)), 420 * (0.45 if night else 1.0),
                            col('#93A9D8'), size=6.0, target=t, shadow=False),
            'soft': L.light('ws_soft', 'AREA', c, t + Vector((-1.5, -9.0, 3.0)), 380 * k, col('#FFF1E2'), size=7.0,
                            target=t, shadow=False),
            'led': L.light('ws_ledl', 'AREA', c, (px, wy - 0.45, 3.0), 130, L.BLUE, size=6.0, size_y=0.25,
                           target=(px, wy - 0.25, 0.0)),
            'wall': L.light('ws_wallwash', 'SPOT', c, (3.6, -1.2, -0.6), 900 * (0.5 if night else 1.0), L.BLUE,
                            size=0.5, target=(3.8, wy, 2.2), spot=(math.radians(70), 0.9), shadow=False),
        }

    def _tools(self, px, y):
        c = self.c
        steel, gun, brass, oak = M_steel(), M_gun(), M_brass(), M_oak()
        grip = _m('ws_grip', lambda: L.lacquer('ws_grip', dim(L.BLUE, 0.5), rough=0.3))
        rubber = _m('ws_cable', lambda: L.pbr('ws_cable', col('#0E0F12'), rough=0.6))
        mb = MB()
        # ring spanners
        for x, hgt in ((px - 2.6, 0.95), (px - 2.3, 0.75), (px - 2.02, 0.6)):
            z0 = 2.55
            mb.box((0.07, 0.025, hgt), (x, y, z0 - hgt / 2), steel)
            mb.torus(0.075, 0.028, (x, y, z0 + 0.03), steel, rot=(PI / 2, 0, 0), seg=24, sub=8)
            mb.torus(0.06, 0.024, (x, y, z0 - hgt - 0.03), steel, rot=(PI / 2, 0, 0), seg=24, sub=8, arc=(-PI / 2 + 0.7, 1.5 * PI - 0.7))
        # hammer
        mb.cyl(0.03, 0.85, (px - 1.4, y, 1.3), oak, segs=14)
        mb.rbox((0.36, 0.11, 0.13), (px - 1.4, y, 2.2), steel, 0.03)
        # screwdrivers
        for i, x in enumerate((px - 0.8, px - 0.55, px - 0.3)):
            mb.cyl(0.05, 0.28, (x, y, 2.2), grip, segs=14)
            mb.cyl(0.015, 0.42 + 0.08 * i, (x, y, 1.78 - 0.08 * i), steel, segs=10)
        # set square
        mb.box((0.06, 0.02, 0.9), (px + 0.35, y, 2.05), brass)
        mb.box((0.6, 0.02, 0.06), (px + 0.62, y, 1.63), brass)
        # coil of cable
        for k in range(3):
            mb.torus(0.26 - k * 0.012, 0.04, (px + 1.6, y - 0.02 - k * 0.05, 2.1), rubber, rot=(PI / 2, 0, 0), seg=40, sub=10)
        # callipers / saw frame
        mb.rframe((0.9, 0.34), 0.08, 0.035, 0.03, (px + 2.5, y, 2.3), gun, rot=(PI / 2, 0, 0))
        mb.box((0.84, 0.012, 0.03), (px + 2.5, y, 2.15), steel)
        mb.cyl(0.04, 0.3, (px + 2.92, y, 1.85), grip, segs=14)
        # hooks
        for x in (px - 2.6, px - 2.3, px - 2.02, px - 1.4, px + 0.35, px + 1.6, px + 2.5):
            mb.cyl(0.012, 0.08, (x, y + 0.06, 2.62), gun, rot=(PI / 2, 0, 0), segs=8)
        mb.obj('ws_tools', c, bevel=0.006)

    def _clutter(self):
        c = self.c
        steel, gun, brass, oak = M_steel(), M_gun(), M_brass(), M_oak()
        box_ = _m('ws_toolbox', lambda: L.pbr('ws_toolbox', col('#1C2F52'), rough=0.3, metal=0.6, Coat_Weight=0.5))
        paper = _m('ws_blueprint', lambda: L.pbr('ws_blueprint', col('#2D5BA8'), rough=0.6))
        mb = MB()
        # toolbox, back left
        mb.rbox((0.95, 0.5, 0.42), (-4.0, 1.05, 0.21), box_, 0.05)
        mb.rbox((0.99, 0.54, 0.07), (-4.0, 1.05, 0.44), gun, 0.05)
        mb.torus(0.12, 0.018, (-4.0, 1.05, 0.48), steel, rot=(PI / 2, 0, 0), seg=24, sub=8, arc=(0, PI))
        for sx in (-1, 1):
            mb.box((0.07, 0.02, 0.1), (-4.0 + sx * 0.28, 0.79, 0.36), brass)
        # rolled drawings
        mb.cyl(0.07, 1.1, (-3.3, 0.75, 0.07), paper, rot=(0, PI / 2, 0.25), segs=20)
        mb.cyl(0.06, 0.9, (-3.2, 0.55, 0.06), paper, rot=(0, PI / 2, -0.1), segs=20)
        # an oil can
        mb.lathe([(0, 0), (0.11, 0), (0.12, 0.02), (0.12, 0.13), (0.03, 0.2), (0.012, 0.36), (0, 0.36)], (4.5, 0.5, 0),
                 brass, segs=28)
        # spare gears and bolts lying about
        for x, y_, r in ((-3.9, -0.55, 0.16), (-3.55, -0.75, 0.1), (4.45, -0.3, 0.13)):
            mb.cyl(r, 0.04, (x, y_, 0), brass, segs=14)
            mb.cyl(r * 0.35, 0.06, (x, y_, 0), gun, segs=12)
        for x, y_ in ((-3.2, -0.5), (-3.05, -0.72), (4.2, -0.62), (4.05, 0.2)):
            mb.cyl(0.03, 0.025, (x, y_, 0), steel, segs=6)
            mb.cyl(0.014, 0.1, (x, y_, 0), steel, segs=8)
        mb.obj('ws_clutter', c, bevel=0.006)
        # anglepoise lamp, back left
        mb = MB()
        b0 = Vector((-2.95, 1.25, 0))
        mb.cyl(0.2, 0.04, tuple(b0), gun, segs=32)
        tube(mb, [b0 + Vector((0, 0, 0.04)), b0 + Vector((-0.2, 0, 0.85)), b0 + Vector((0.42, -0.1, 1.5))], 0.02, brass,
             corner=0.04)
        head = b0 + Vector((0.42, -0.1, 1.5))
        mb.lathe([(0.03, 0.0), (0.06, -0.02), (0.2, -0.24), (0.21, -0.26)], tuple(head), gun, rot=(0, -0.6, 0), segs=32)
        self.g_bulb = G('ws_bulb', L.WARMWHITE, 12.0)
        dirn = Vector((math.sin(0.6), 0, -math.cos(0.6)))
        mb.sphere(0.07, tuple(head + dirn * 0.13), self.g_bulb.mat, sub=2)
        mb.obj('ws_lamp', c, bevel=0, wn=False)
        self.lamp = L.light('ws_lampl', 'SPOT', c, head + dirn * 0.12, 0.0 if self.night else 500.0, L.WARMWHITE,
                            size=0.1, target=head + dirn * 2 + Vector((0.3, -0.3, 0)), spot=(math.radians(75), 0.6))
        if self.night:
            self.g_bulb.gain.default_value = 0.02


# ---------------------------------------------------------------- the boardroom (business side)

class Boardroom:
    """A boardroom: floor at z = 0, a long glass-and-walnut table (top at z = TT, x TX0..TX1, y +-0.85), a back wall
    at y = WALL_Y with a tall window, the wall screen, another window and an open door (x DOOR), an empty pedestal
    past the right end of the table (.ped). Screen content goes on .screen (an empty at the centre of the picture,
    x right, z up, 1.84 x 1.04). Lights in .lights."""
    TT = 0.44
    TX0, TX1 = -3.1, 2.5
    WALL_Y = 2.4
    DOOR = (3.5, 4.4)
    SCREEN = (0.35, 1.98)
    PED_X = 3.02

    def __init__(self, name='boardroom', target=(0, 0, 0.6), ped=True, chairs=(-2.35, -1.05, 0.25, 1.55)):
        self.c = c = L.coll(name)
        wal, brass, gun, black = M_walnut(), M_brass(), M_gun(), M_black()
        TT, wy = self.TT, self.WALL_Y
        # floor and rug
        mb = MB()
        fm = L.board_mat('br_floor', a='#1A1512', b='#100D0B', tile=0.8, rough=0.92)
        fm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.04
        mb.box((60, 60, 0.2), (0, 0, -0.1), fm)
        mb.obj('br_floor', c, bevel=0, wn=False)
        rug = _m('br_rug', lambda: L.pbr('br_rug', col('#241F1C'), rough=0.95, bump=0.5, bump_scale=120,
                                         bump_dist=0.004))
        rug2 = _m('br_rug2', lambda: L.pbr('br_rug2', col('#6B5A44'), rough=0.9))
        mb = MB()
        mb.rbox((8.2, 3.6, 0.03), (0.1, 0.05, 0.015), rug, 0.2)
        mb.rframe((7.8, 3.2), 0.12, 0.05, 0.006, (0.1, 0.05, 0.031), rug2)
        mb.obj('br_rug', c, bevel=0.008)
        # the table
        tcx, tl = (self.TX0 + self.TX1) / 2, self.TX1 - self.TX0
        top = _m('br_glass', lambda: L.pbr('br_glass', col('#0C1116'), rough=0.045, Coat_Weight=1.0, Coat_Roughness=0.02,
                                           Specular_IOR_Level=0.8))
        mb = MB()
        mb.rframe((tl, 1.7), 0.14, 0.17, 0.075, (tcx, 0, TT - 0.0375), wal)
        mb.rbox((tl - 0.3, 1.4, 0.03), (tcx, 0, TT - 0.016), top, 0.05)
        mb.rframe((tl - 0.3, 1.4), 0.05, 0.012, 0.006, (tcx, 0, TT - 0.002), brass)
        for x in (self.TX0 + 0.75, self.TX1 - 0.75):
            mb.rbox((0.16, 1.15, TT - 0.075), (x, 0, (TT - 0.075) / 2), wal, 0.05)
            mb.rbox((0.3, 1.3, 0.035), (x, 0, 0.0175), brass, 0.05)
        mb.box((tl - 1.6, 0.07, 0.07), (tcx, 0, 0.2), brass)
        mb.obj('br_table', c, bevel=0.01)
        # low chairs along the near side, their backs to the camera (soft foreground)
        if chairs:
            lea = M_leather()
            for i, x in enumerate(chairs):
                mb = MB()
                mb.rbox((0.7, 0.62, 0.14), (0, 0.02, 0.31), lea, 0.16)
                mb.rbox((0.72, 0.5, 0.13), (0, -0.27, 0.44), lea, 0.2, rot=(PI / 2, 0, 0))
                for sx in (-1, 1):
                    mb.rbox((0.11, 0.56, 0.24), (sx * 0.33, 0.0, 0.4), lea, 0.05)
                mb.cyl(0.04, 0.24, (0, 0, 0.03), brass, segs=16)
                for k in range(5):
                    a_ = 2 * PI * k / 5
                    mb.box((0.3, 0.05, 0.03), (0.15 * math.cos(a_), 0.15 * math.sin(a_), 0.02), brass, rot=(0, 0, a_))
                mb.obj('br_chair%d' % i, c, bevel=0.014, segs=3, loc=(x, -1.5, 0), rot=(0, 0, 0.3 * ((i * 7) % 3 - 1)))
        # back wall with a door opening, wainscot, rail
        plaster = _m('br_wall', lambda: L.pbr('br_wall', col('#1F1A17'), rough=0.85, bump=0.15, bump_scale=40,
                                              bump_dist=0.003))
        wal_d = _m('rm_walnut_d', lambda: wood('rm_walnut_d', '#1A0E07', '#472A15'))
        d0, d1 = self.DOOR
        mb = MB()
        mb.box((d0 + 9, 0.3, 6.0), ((d0 - 9) / 2, wy + 0.15, 3.0), plaster)
        mb.box((d1 - d0, 0.3, 4.0), ((d0 + d1) / 2, wy + 0.15, 4.0), plaster)
        mb.box((6, 0.3, 6.0), (d1 + 3, wy + 0.15, 3.0), plaster)
        mb.obj('br_wall', c, bevel=0, wn=False)
        mb = MB()
        for a, b in ((-8.5, d0 - 0.09), (d1 + 0.09, 8.5)):
            mb.box((b - a, 0.05, 0.98), ((a + b) / 2, wy - 0.025, 0.49), wal_d)
            mb.box((b - a, 0.07, 0.05), ((a + b) / 2, wy - 0.035, 1.0), brass)
            x = a + 0.45
            while x < b - 0.3:
                mb.rframe((0.78, 0.74), 0.03, 0.04, 0.03, (x, wy - 0.06, 0.5), wal_d, rot=(PI / 2, 0, 0))
                x += 0.9
        # door frame, the open leaf, a lit hallway beyond
        for x in (d0 - 0.045, d1 + 0.045):
            mb.box((0.09, 0.36, 2.04), (x, wy + 0.13, 1.02), wal)
        mb.box((d1 - d0 + 0.18, 0.36, 0.09), ((d0 + d1) / 2, wy + 0.13, 2.045), wal)
        mb.obj('br_panels', c, bevel=0.008)
        mb = MB()
        mb.rbox((0.88, 0.05, 1.98), (0.44, 0, 0.99), wal, 0.02)
        mb.rframe((0.6, 1.5), 0.03, 0.04, 0.02, (0.44, -0.03, 1.05), wal, rot=(PI / 2, 0, 0))
        mb.cyl(0.02, 0.08, (0.78, -0.02, 0.95), brass, rot=(PI / 2, 0, 0), segs=12)
        mb.sphere(0.035, (0.78, -0.11, 0.95), brass, sub=2)
        mb.obj('br_door', c, bevel=0.006, loc=(d1, wy + 0.02, 0), rot=(0, 0, PI + 1.25))
        self.g_hall = G('br_hall', col('#FFB86B'), 1.1)
        mb = MB()
        mb.box((3.0, 0.1, 3.2), ((d0 + d1) / 2, wy + 1.6, 1.6), self.g_hall.mat)
        mb.obj('br_hall', c, bevel=0, wn=False)
        # tall windows
        self.g_win = G('br_window', col('#FFAE5C'), 2.0)
        mb = MB()
        self.windows = (-3.3, 2.35)
        for x in self.windows:
            mb.box((0.96, 0.02, 2.3), (x, wy - 0.01, 2.35), self.g_win.mat)
            mb.rframe((1.1, 2.44), 0.03, 0.07, 0.09, (x, wy - 0.04, 2.35), wal, rot=(PI / 2, 0, 0))
            mb.box((0.03, 0.05, 2.3), (x, wy - 0.035, 2.35), wal)
            for z in (1.95, 2.75):
                mb.box((0.96, 0.05, 0.03), (x, wy - 0.035, z), wal)
            mb.box((1.2, 0.16, 0.05), (x, wy - 0.08, 1.11), wal)
        mb.obj('br_windows', c, bevel=0.006)
        # the wall screen
        sx_, sz_ = self.SCREEN
        self.g_screen = G('br_screen', col('#172338'), 1.0)
        mb = MB()
        mb.rbox((1.98, 1.18, 0.06), (sx_, wy - 0.05, sz_), gun, 0.04, rot=(PI / 2, 0, 0))
        mb.box((1.84, 0.012, 1.04), (sx_, wy - 0.083, sz_), self.g_screen.mat)
        mb.rbox((0.9, 0.05, 0.05), (sx_, wy - 0.06, sz_ - 0.64), brass, 0.02, rot=(PI / 2, 0, 0))
        mb.obj('br_screen', c, bevel=0.006)
        self.screen = L.empty('br_screen_o', c, (sx_, wy - 0.095, sz_))
        # the pedestal past the end of the table, in its own pool of light
        self.ped = Pedestal(c, (self.PED_X, 0.0, 0.0), h=0.66) if ped else None
        t = Vector(target)
        self.lights = {
            'key': L.light('br_key', 'AREA', c, t + Vector((-6.5, -5.5, 6.0)), 2300, col('#FFDDB4'), size=3.6, target=t),
            'top': L.light('br_top', 'AREA', c, (tcx, 0.4, 4.6), 520, L.WARMWHITE, size=5.5, size_y=1.6,
                           target=(tcx, 0.4, 0), spread=math.radians(100)),
            'rim': L.light('br_rim', 'AREA', c, t + Vector((3.8, 1.3, 4.8)), 1500, col('#FFD9A6'), size=2.4,
                           target=t + Vector((0, 0.3, 0))),
            'rim2': L.light('br_rim2', 'AREA', c, t + Vector((-4.5, 1.6, 4.2)), 1000, col('#FFD9A6'), size=2.2,
                            target=t + Vector((0, 0.3, 0))),
            'fill': L.light('br_fill', 'AREA', c, t + Vector((3.5, -7.5, 2.4)), 480, col('#AFC0E8'), size=6.0, target=t,
                            shadow=False),
            'hall': L.light('br_halll', 'POINT', c, ((d0 + d1) / 2, wy + 0.9, 1.5), 160, col('#FFCF94'), size=0.4),
        }
        for i, x in enumerate(self.windows):
            self.lights['win%d' % i] = L.light('br_winl%d' % i, 'AREA', c, (x, wy - 0.25, 2.5), 280, col('#FFC98A'),
                                               size=0.9, size_y=2.2, target=(x + 0.4, wy - 3.0, 0.6))
        if ped:
            self.lights['ped'] = L.light('br_pedspot', 'SPOT', c, (self.PED_X - 0.2, -1.0, 4.2), 700, L.WARMWHITE,
                                         size=0.12, target=(self.PED_X, 0, 0.6), spot=(math.radians(17), 0.5))

    def behind(self, x, y=1.3):
        """A standing place behind the table."""
        return Vector((x, y, 0.0))

    def on_table(self, x, y=0.0, z=0.0):
        return Vector((x, y, self.TT + z))

    def slides(self):
        """Screen content, no words: .slide_a (a bar chart) and .slide_b (a glowing sphere with arrows pointing at
        it), two empties on the screen to scale in and out; .dia_orb (Orb material of the sphere), .arrows."""
        c = self.c
        ink = G('br_ink', L.WARMWHITE, 2.6)
        ink2 = G('br_ink2', col('#7F93B8'), 1.3)
        self.slide_a = L.empty('br_slide_a', c, parent=self.screen)
        mb = MB()
        mb.box((0.62, 0.006, 0.055), (-0.5, 0, 0.38), ink.mat)
        mb.box((0.4, 0.006, 0.03), (-0.61, 0, 0.3), ink2.mat)
        mb.box((1.5, 0.006, 0.012), (0.0, 0, -0.38), ink2.mat)
        for i, h in enumerate((0.2, 0.3, 0.26, 0.42, 0.52)):
            mb.box((0.15, 0.006, h), (-0.34 + i * 0.25, 0, -0.37 + h / 2), ink.mat if i == 4 else ink2.mat)
        for i in range(3):
            mb.box((0.3, 0.006, 0.02), (-0.66, 0, 0.12 - i * 0.07), ink2.mat)
        mb.obj('br_slide_a_m', c, bevel=0, parent=self.slide_a, wn=False)
        self.slide_b = L.empty('br_slide_b', c, parent=self.screen)
        self.dia_orb = Orb(c, 0.25, L.WARMWHITE, 2.4, 'br_dia_orb', light=0.0, loc=(0, 0, 0), parent=self.slide_b)
        self.dia_orb.obj.scale = (1, 0.25, 1)
        mb = MB()
        mb.torus(0.34, 0.01, (0, 0, 0), ink.mat, rot=(PI / 2, 0, 0), seg=64, sub=8)
        mb.obj('br_dia_ring', c, bevel=0, parent=self.slide_b, wn=False)
        self.arrows = []
        shape = [(-0.13, -0.022), (0.02, -0.022), (0.02, -0.07), (0.13, 0.0), (0.02, 0.07), (0.02, 0.022), (-0.13, 0.022)]
        for k, deg in enumerate((180, 0, 132, 48, 228, 312)):
            a = math.radians(deg)
            mb = MB()
            mb.prism(shape, 0.008, (0, 0, 0), ink.mat, smooth_=False)
            hold = L.empty('br_arrow_p%d' % k, c, parent=self.slide_b, rot=(0, -(a + PI), 0))
            o = mb.obj('br_arrow%d' % k, c, bevel=0, loc=(-0.6, 0, 0), parent=hold, wn=False)
            self.arrows.append(o)
        self.slide_b.scale = (0.0001, 0.0001, 0.0001)
        return self
