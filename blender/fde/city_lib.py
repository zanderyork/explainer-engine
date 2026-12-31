"""city_lib: shared pieces for the shots `pods`, `internal` and `archetype` (built on fde_lib, never instead of it).

    import fde_lib as L, city_lib as CL

  board(c)                         the flat dark game board (no canyon), z = 0
  brass(), dark_lacquer(), satin() the second materials used by every prop
  facet_glow(glow)                 make a Glow shine facet by facet (a gem, not a lamp)
  LineGlow(name)                   inlaid line that lights along its length: bake .prog (0..1 of UV.x)
  road(mb, path, ...)              a road: a satin strip with two thin inlaid kerb lines (UV.x = arc fraction)
  building(name, c, loc, ...)      a small bevelled block with real window panes; one Glow per floor
  gem(name, c, r)                  a faceted crystal core -> (object, Glow, light)
  tube(mb, a, b, r, mat)           a cylinder between two points
  Seq(...)                         piecewise motion: several fn(f) -> (loc, rot, scale) one after another
  bounce_fn(p, f0, n, height)      a pawn bouncing on the spot
  probe(sh, pts, frames)           print where world points land on screen (frame pixels), without rendering
"""
import math
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fde_lib as L  # noqa: E402
from fde_lib import PI, clamp  # noqa: E402

BRASS = L.col('#C9A24A')
GOLD = L.col('#E2B64C')


# ---------------------------------------------------------------- materials

def brass(name='brass', rough=0.26, color=None):
    return L.pbr(name, color or BRASS, rough=rough, metal=1.0, vary=0.07, vary_scale=14.0)


def dark_lacquer(name, color='#20242E', rough=0.32, coat=0.6):
    return L.pbr(name, L.col(color) if isinstance(color, str) else color, rough=rough, Coat_Weight=coat,
                 Coat_Roughness=0.08)


def satin(name, color, rough=0.55):
    return L.pbr(name, L.col(color) if isinstance(color, str) else color, rough=rough, vary=0.06,
                 Specular_IOR_Level=0.35)


def facet_glow(g, lo=0.28, power=1.8):
    """Rewire a Glow so its emission follows the facing of each (flat) facet: facets toward the camera burn,
    grazing ones stay dark. Returns the Glow."""
    n, l = g.mat.node_tree.nodes, g.mat.node_tree.links
    b = g.bsdf
    src = b.inputs['Emission Strength'].links[0].from_socket
    lw = n.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.45
    inner = L._math(n, l, 'POWER', L._math(n, l, 'SUBTRACT', 1.0, lw.outputs['Facing'], True), power)
    mask = L._math(n, l, 'ADD', L._math(n, l, 'MULTIPLY', inner, 1.0 - lo), lo)
    l.new(L._math(n, l, 'MULTIPLY', src, mask), b.inputs['Emission Strength'])
    return g


class LineGlow:
    """An inlaid line. Where UV.x < prog it burns `lit`, with a hot head at the front; the rest is a faint `dim`."""

    def __init__(self, name, dim=(0.30, 0.38, 0.55), lit=L.AMBER, dim_s=0.22, lit_s=3.2, head=0.035, head_s=7.0):
        m, n, l = L._new_mat(name)
        b = n['Principled BSDF']
        b.inputs['Base Color'].default_value = (0.012, 0.012, 0.015, 1)
        b.inputs['Roughness'].default_value = 0.3
        uv = n.new('ShaderNodeUVMap')
        sx = n.new('ShaderNodeSeparateXYZ')
        l.new(uv.outputs['UV'], sx.inputs[0])
        pv = n.new('ShaderNodeValue')
        pv.outputs[0].default_value = 0.0
        on = L._math(n, l, 'LESS_THAN', sx.outputs[0], pv.outputs[0])
        mx = n.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        l.new(on, mx.inputs[0])
        mx.inputs[6].default_value = (*dim[:3], 1)
        mx.inputs[7].default_value = (*lit[:3], 1)
        l.new(mx.outputs[2], b.inputs['Emission Color'])
        # head: 1 at the front of the lit part, falling to 0 over `head` of the length behind it
        d = L._math(n, l, 'SUBTRACT', pv.outputs[0], sx.outputs[0])
        hd = L._math(n, l, 'SUBTRACT', 1.0, L._math(n, l, 'DIVIDE', d, head), True)
        hd = L._math(n, l, 'MULTIPLY', L._math(n, l, 'MULTIPLY', hd, on), head_s)
        st = L._math(n, l, 'ADD', L._math(n, l, 'ADD', dim_s, L._math(n, l, 'MULTIPLY', on, lit_s - dim_s)), hd)
        gv = n.new('ShaderNodeValue')
        gv.outputs[0].default_value = 1.0
        l.new(L._math(n, l, 'MULTIPLY', st, gv.outputs[0]), b.inputs['Emission Strength'])
        self.mat, self.prog, self.gain = m, pv.outputs[0], gv.outputs[0]


# ---------------------------------------------------------------- geometry

def board(c, extent=70.0, z=0.0, tile=1.0, name='board'):
    mb = L.MB()
    m = L.board_mat(name, tile=tile)
    mb.quad([(-extent, -extent, z), (extent, -extent, z), (extent, extent, z), (-extent, extent, z)], m)
    return mb.obj(name, c, bevel=0, wn=False)


def tube(mb, a, b, r, mat, segs=12, r2=None):
    a, b = Vector(a), Vector(b)
    d = b - a
    rot = tuple(d.to_track_quat('Z', 'Y').to_euler())
    return mb.cyl(r, d.length, tuple(a), mat, segs=segs, rot=rot, r2=r2)


def strip(mb, path, off, width, z, mat, s0=0.0, s1=None):
    """A flat strip running beside a 2D Path at lateral offset `off` (left of travel is +). UV.x = arc fraction."""
    s1 = path.length if s1 is None else s1
    n = max(2, int((s1 - s0) / 0.06))
    prev = None
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        p, t = path.at(s)
        nr = Vector((-t.y, t.x))
        a = Vector((*(p + nr * (off + width / 2)), z))
        b_ = Vector((*(p + nr * (off - width / 2)), z))
        u = s / path.length
        if prev:
            mb.quad((prev[1], b_, a, prev[0]), mat, ((prev[2], 0), (u, 0), (u, 1), (prev[2], 1)))
        prev = (a, b_, u)


def road(mb, path, m_road, m_line, width=0.95, z=0.004, line=0.032, s0=0.0, s1=None):
    strip(mb, path, 0.0, width, z, m_road, s0, s1)
    for sgn in (-1, 1):
        strip(mb, path, sgn * (width / 2 - 0.05), line, z + 0.003, m_line, s0, s1)


def gem(name, c, r=0.2, color=(0.22, 0.42, 1.0), strength=5.0, loc=(0, 0, 0), light_w=0.0):
    """A cut crystal, 2.2 r tall: a short crown over a long pavilion, seven flat sides. Returns (obj, Glow, light).
    Dim it is a cold grey-blue stone; bake glow.gain and glow.tint (toward amber) to wake it."""
    g = L.emissive(name + '_glow', color, strength, base=(0.09, 0.12, 0.2), rough=0.06, tint_color=L.AMBER)
    g.bsdf.inputs['Coat Weight'].default_value = 1.0
    g.bsdf.inputs['Coat Roughness'].default_value = 0.02
    g.bsdf.inputs['Specular IOR Level'].default_value = 0.9
    facet_glow(g, lo=0.3, power=1.5)
    mb = L.MB()
    prof = [(0.0, -1.25), (0.74, -0.12), (0.86, 0.12), (0.52, 0.62), (0.0, 0.74)]
    fs = mb.lathe([(p[0] * r, p[1] * r) for p in prof], (0, 0, 0), g.mat, segs=7)
    for f in fs:
        f.smooth = False
    o = mb.obj(name, c, bevel=0.009 * r / 0.17, segs=1, loc=loc, wn=False, angle=20)
    lt = L.light(name + '_light', 'POINT', c, (0, 0, 0), light_w, L.AMBER, size=0.12, parent=o, shadow=False)
    return o, g, lt


def building(name, c, loc, w, d, floors, fh=0.6, gh=0.7, cols=4, body='#1D212B', trim='#3A404E', glows=None,
             win_color=None, door=True, socket=False, strip_glow=None, seed=0, sides=True, roof=True, bevel=0.022):
    """A small bevelled block, front toward -y, base centre at `loc`. Windows are real panes with sills; each floor
    has its own Glow (dark glass until its gain is raised). Returns dict(obj, glows=[ground, floor1, ...], top,
    front, socket (world point or None), w, d, h)."""
    import random
    rnd = random.Random(seed)
    m_body = dark_lacquer(name + '_body', body)
    m_trim = satin(name + '_trim', trim, rough=0.4)
    wc = win_color or L.mixc(L.AMBER, L.WARM, 0.3)
    if glows is None:
        glows = [L.emissive('%s_win%d' % (name, i), wc, 0.9 if i == 0 else 1.45, base=(0.012, 0.014, 0.02), rough=0.08)
                 for i in range(floors + 1)]
        for g in glows:
            g.gain.default_value = 0.0
    elif isinstance(glows, L.Glow):
        glows = [glows] * (floors + 1)
    H = gh + floors * fh + 0.1
    z0 = 0.07
    mb = L.MB()
    mb.rbox((w + 0.14, d + 0.14, z0), (0, 0, z0 / 2), m_trim, 0.06)
    mb.rbox((w, d, H), (0, 0, z0 + H / 2), m_body, 0.05)
    mb.box((w + 0.03, d + 0.03, 0.03), (0, 0, z0 + gh - 0.02), m_trim)
    top = z0 + H
    mb.rbox((w + 0.1, d + 0.1, 0.06), (0, 0, top + 0.03), m_trim, 0.06)
    mb.rframe((w + 0.02, d + 0.02), 0.05, 0.07, 0.1, (0, 0, top + 0.11), m_body)
    for sx in (-1, 1):  # corner pilasters on the front
        mb.box((0.07, 0.035, H - 0.02), (sx * (w / 2 - 0.075), -d / 2 - 0.004, z0 + H / 2), m_trim)
    if socket:  # a brass line under the cornice and over the ground floor
        m_line = brass(name + '_line')
        mb.box((w - 0.2, 0.02, 0.022), (0, -d / 2 - 0.006, top - 0.045), m_line)
        mb.box((w - 0.2, 0.02, 0.022), (0, -d / 2 - 0.012, z0 + gh - 0.02), m_line)
    if roof:
        mb.rbox((w * 0.28, d * 0.3, 0.16), (rnd.uniform(-0.2, 0.2) * w, rnd.uniform(-0.1, 0.2) * d, top + 0.14), m_trim,
                0.03)
        cx, cy = rnd.choice((-1, 1)) * w * 0.3, -d * 0.22
        r_t = min(0.11, w * 0.07)
        mb.cyl(r_t, 0.2, (cx, cy, top + 0.1), m_body, segs=16)              # a water tank on legs
        mb.cyl(r_t * 1.08, 0.012, (cx, cy, top + 0.3), m_trim, segs=16)
        mb.cyl(r_t * 1.05, 0.06, (cx, cy, top + 0.31), m_body, segs=16, r2=0.01)
        for a in range(3):
            mb.cyl(0.01, 0.1, (cx + r_t * 0.7 * math.cos(a * 2.1), cy + r_t * 0.7 * math.sin(a * 2.1), top + 0.02), m_trim,
                   segs=6)
        mb.cyl(0.012, 0.42, (-cx, d * 0.3, top + 0.06), m_trim, segs=8)
    pitch = w / (cols + 0.55)
    ww, wh = pitch * 0.6, fh * 0.6

    def pane(x, y, z, sx, sy, g, nrm):
        """A pane in a raised frame over a sill. nrm: 'f' front (-y), 'l' (-x), 'r' (+x)."""
        fw = 0.028
        if nrm == 'f':
            mb.box((sx, 0.03, sy), (x, y - 0.002, z), g.mat)
            mb.rframe((sx + 2 * fw, sy + 2 * fw), 0.012, fw, 0.036, (x, y - 0.006, z), m_trim, rot=(PI / 2, 0, 0))
            mb.box((sx + 0.09, 0.06, 0.022), (x, y - 0.012, z - sy / 2 - fw - 0.008), m_trim)
        else:
            s = -1 if nrm == 'l' else 1
            mb.box((0.03, sx, sy), (x + s * 0.002, y, z), g.mat)
            mb.rframe((sx + 2 * fw, sy + 2 * fw), 0.012, fw, 0.036, (x + s * 0.006, y, z), m_trim,
                      rot=(PI / 2, 0, PI / 2))
            mb.box((0.06, sx + 0.09, 0.022), (x + s * 0.012, y, z - sy / 2 - fw - 0.008), m_trim)

    centre_gap = 0.16 if (socket or strip_glow) else 0.0
    for i in range(floors):
        z = z0 + gh + i * fh + fh * 0.52
        g = glows[i + 1]
        for j in range(cols):
            x = (j - (cols - 1) / 2) * pitch
            if centre_gap:
                x += math.copysign(centre_gap * 0.5, x) if abs(x) > 1e-6 else 0.0
            pane(x, -d / 2, z, ww, wh, g, 'f')
        if sides:
            ns = max(1, int(round(d / pitch - 0.4)))
            for j in range(ns):
                y = (j - (ns - 1) / 2) * (d / (ns + 0.4))
                pane(-w / 2, y, z, ww, wh, g, 'l')
                pane(w / 2, y, z, ww, wh, g, 'r')
    g0 = glows[0]
    sock = None
    if door:
        dw, dh = min(0.42, w * 0.2), min(0.62, gh * 0.8)
        mb.box((dw + 0.1, 0.05, dh + 0.05), (0, -d / 2 - 0.005, z0 + (dh + 0.05) / 2), m_trim)
        mb.box((dw, 0.06, dh), (0, -d / 2 - 0.012, z0 + dh / 2), g0.mat)
        mb.box((dw + 0.3, 0.2, 0.03), (0, -d / 2 - 0.1, z0 + dh + 0.09), m_trim)
        # shop windows either side of the door
        sw = (w - dw - 0.1) / 2 - 0.22
        sh_ = min(dh * 0.72, gh - 0.3)
        if sw > 0.2:
            for s in (-1, 1):
                x = s * (dw / 2 + 0.16 + sw / 2)
                mb.box((sw, 0.03, sh_), (x, -d / 2 - 0.004, z0 + 0.14 + sh_ / 2), g0.mat)
                mb.box((sw + 0.05, 0.05, 0.022), (x, -d / 2 - 0.008, z0 + 0.13), m_trim)
    o = mb.obj(name, c, bevel=bevel, segs=2, loc=loc)
    out = dict(obj=o, glows=glows, top=loc[2] + top + 0.16, front=loc[1] - d / 2, w=w, d=d, h=top, loc=Vector(loc),
               socket=None, body=m_body, trim=m_trim)
    if socket:
        zs = z0 + gh - 0.36
        m_br = brass(name + '_brass')
        mb2 = L.MB()
        mb2.torus(0.2, 0.04, (0, -d / 2 - 0.02, zs), m_br, rot=(PI / 2, 0, 0), seg=40, sub=10)
        mb2.cyl(0.19, 0.03, (0, -d / 2 - 0.0, zs), dark_lacquer(name + '_dish', '#07080B', rough=0.2), segs=32,
                rot=(PI / 2, 0, 0), centre=True)
        for k in range(8):
            a = 2 * PI * k / 8
            mb2.cyl(0.018, 0.02, (0.27 * math.cos(a), -d / 2 - 0.01, zs + 0.27 * math.sin(a)), m_br, segs=10,
                    rot=(PI / 2, 0, 0), centre=True)
        mb2.obj(name + '_socket', c, bevel=0.006, loc=loc)
        out['socket'] = Vector(loc) + Vector((0, -d / 2 - 0.06, zs))
        if strip_glow is not None:
            mb3 = L.MB()
            zt = top - 0.02
            mb3.box((0.05, 0.02, zt - (zs + 0.3)), (0, -d / 2 - 0.004, (zt + zs + 0.3) / 2), strip_glow.mat)
            f = None
            so = mb3.obj(name + '_conduit', c, bevel=0, loc=loc, wn=False)
            # UV.x along the height so a LineGlow can run up it
            me = so.data
            uvl = me.uv_layers[0]
            for poly in me.polygons:
                for li in poly.loop_indices:
                    v = me.vertices[me.loops[li].vertex_index].co
                    uvl.data[li].uv = ((v.z - (zs + 0.3)) / (zt - (zs + 0.3)), 0.5)
            out['conduit_z'] = (zs + 0.3, zt)
    return out


# ---------------------------------------------------------------- motion

class Seq:
    """Piecewise motion. parts: [(f_end, fn)] in order; frame f uses the first part with f <= f_end (the last part
    after that). Each fn(f) -> (loc, euler, scale)."""

    def __init__(self, parts):
        self.parts = parts

    def __call__(self, f):
        for fe, fn in self.parts:
            if f <= fe:
                return fn(f)
        return self.parts[-1][1](f)

    def bake(self, pw, f0, f1):
        s = pw.scale
        L.bake_xform(pw.root, f0 - 1, f1 + 1, loc=lambda f: self(f)[0], rot=lambda f: self(f)[1],
                     scale=lambda f: tuple(s * k for k in self(f)[2]))


def still_fn(p):
    p = Vector(p)
    return lambda f: (p.copy(), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0))


def bounce_fn(p, f0, n=2, height=0.22, period=9, decay=0.75):
    """A pawn bouncing on the spot `p`, n times from frame f0, each bounce lower than the last."""
    p = Vector(p)

    def fn(f):
        u = (f - f0) / float(period)
        if u <= 0 or u >= n:
            return p.copy(), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)
        i = int(u)
        v = u - i
        air = 0.78
        h = height * decay ** i
        if v < air:
            w = v / air
            z = h * 4 * w * (1 - w)
            st = 0.05 * math.sin(PI * w)
            return p + Vector((0, 0, z)), (0.0, 0.0, 0.0), (1 - st * 0.5, 1 - st * 0.5, 1 + st)
        w = (v - air) / (1 - air)
        sq = 0.08 * math.sin(PI * w)
        return p.copy(), (0.0, 0.0, 0.0), (1 + sq * 0.5, 1 + sq * 0.5, 1 - sq)
    return fn


def offset_points(path, lat, back, n=60):
    """Points beside a 2D Path: `lat` to the left of travel, `back` behind (the start is extended backward)."""
    out = []
    for i in range(n + 1):
        s = path.length * i / n - back
        p, t = path.at(max(0.0, s))
        if s < 0:
            p = p + t * s
        nr = Vector((-t.y, t.x))
        q = p + nr * lat
        out.append((q.x, q.y, 0.0))
    return out


# ---------------------------------------------------------------- framing probe

def probe(sh, pts, frames):
    """Print the frame-pixel position of world points (dict name -> point or fn(frame)) at the given frames."""
    sc = sh.sc
    for f in frames:
        sc.frame_set(f)
        cam = sh._apply(f)
        bpy.context.view_layer.update()
        row = []
        for k, g in pts.items():
            p = g(f) if callable(g) else (g.matrix_world.translation.copy() if hasattr(g, 'matrix_world') else g)
            co = world_to_camera_view(sc, cam, Vector(p))
            row.append('%s (%d, %d)' % (k, round(co.x * L.W), round((1 - co.y) * L.H)))
        print('PROBE f%03d  %s' % (f, '  '.join(row)), flush=True)


def want_probe(sh):
    return '--probe' in sh.extra_args


# ---------------------------------------------------------------- lacquer to glass

def glassify(pw, tint=(1.0, 0.84, 0.58), ior=1.04, band_s=9.0):
    """Give a fde_lib pawn a wipe from lacquer to clear amber glass. Returns the socket to bake: the height (in pawn
    units, 0 = base, 1 = top of the head) below which the shell is glass. -0.2 = all lacquer, 1.2 = all glass.
    A bright line rides the boundary."""
    m = pw.mat.mat
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    wipe = n.new('ShaderNodeValue')
    wipe.outputs[0].default_value = -0.2
    tc = n.new('ShaderNodeTexCoord')
    sx = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sx.inputs[0])
    d = L._math(n, l, 'SUBTRACT', wipe.outputs[0], sx.outputs[2])
    msk = L._math(n, l, 'ADD', L._math(n, l, 'DIVIDE', d, 0.03), 0.5, True)
    band = L._math(n, l, 'SUBTRACT', 1.0, L._math(n, l, 'DIVIDE', L._math(n, l, 'ABSOLUTE', d), 0.04), True)
    src_c = b.inputs['Base Color'].links[0].from_socket
    mc = n.new('ShaderNodeMix')
    mc.data_type = 'RGBA'
    l.new(msk, mc.inputs[0])
    l.new(src_c, mc.inputs[6])
    mc.inputs[7].default_value = (*tint[:3], 1)
    l.new(mc.outputs[2], b.inputs['Base Color'])
    l.new(msk, b.inputs['Transmission Weight'])
    l.new(L._math(n, l, 'SUBTRACT', 0.2, L._math(n, l, 'MULTIPLY', msk, 0.18)), b.inputs['Roughness'])
    src_e = b.inputs['Emission Strength'].links[0].from_socket
    src_ec = b.inputs['Emission Color'].links[0].from_socket
    lw = n.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.35
    rimv = n.new('ShaderNodeValue')   # glow of the glass edges, 0..1
    rimv.outputs[0].default_value = 0.5
    edge = L._math(n, l, 'ADD', L._math(n, l, 'MULTIPLY', L._math(n, l, 'POWER', lw.outputs['Facing'], 1.3), 0.88), 0.12)
    rim = L._math(n, l, 'MULTIPLY', L._math(n, l, 'MULTIPLY', edge, msk), rimv.outputs[0])
    e = L._math(n, l, 'ADD', L._math(n, l, 'MULTIPLY', src_e, L._math(n, l, 'SUBTRACT', 1.0, msk)),
                L._math(n, l, 'ADD', L._math(n, l, 'MULTIPLY', band, band_s), rim))
    l.new(e, b.inputs['Emission Strength'])
    me = n.new('ShaderNodeMix')
    me.data_type = 'RGBA'
    l.new(L._math(n, l, 'MAXIMUM', band, msk), me.inputs[0])
    l.new(src_ec, me.inputs[6])
    me.inputs[7].default_value = (1.0, 0.56, 0.16, 1)
    l.new(me.outputs[2], b.inputs['Emission Color'])
    b.inputs['IOR'].default_value = ior
    m.use_raytrace_refraction = True
    # a thin shell: without this EEVEE starts refracted rays a whole pawn-width behind the surface and
    # nothing inside the pawn can be seen
    tv = n.new('ShaderNodeValue')
    tv.outputs[0].default_value = 0.012
    outn = [x for x in n if x.type == 'OUTPUT_MATERIAL'][0]
    if 'Thickness' in outn.inputs:
        l.new(tv.outputs[0], outn.inputs['Thickness'])
    try:
        m.thickness_mode = 'SLAB'
        m.use_transparent_shadow = True
    except Exception:
        pass
    return wipe.outputs[0], rimv.outputs[0]


def gear_pts(n, r_root, r_tip, duty=0.5, taper=0.25):
    """Outline of a spur gear in 2D, counter-clockwise: n teeth, trapezoid flanks."""
    pts = []
    step = 2 * PI / n
    for i in range(n):
        a0 = step * i
        wr, wt = duty * step * 0.5 * (1 + taper), duty * step * 0.5 * (1 - taper)
        for r, a in ((r_root, a0 - wr), (r_tip, a0 - wt), (r_tip, a0 + wt), (r_root, a0 + wr), (r_root, a0 + step / 2)):
            pts.append((r * math.cos(a), r * math.sin(a)))
    return pts


def rim_glow(mat, color=(0.6, 0.8, 1.0), strength=0.4, power=2.0):
    """Add a soft glow to the grazing edges of a Principled material (so clear glass reads against black).
    Returns the Value socket that scales it."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    b = n['Principled BSDF']
    lw = n.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.35
    v = n.new('ShaderNodeValue')
    v.outputs[0].default_value = strength
    b.inputs['Emission Color'].default_value = (*color[:3], 1)
    l.new(L._math(n, l, 'MULTIPLY', L._math(n, l, 'POWER', lw.outputs['Facing'], power), v.outputs[0]),
          b.inputs['Emission Strength'])
    return v.outputs[0]


def flat(faces):
    for f in faces:
        f.smooth = False
    return faces


def bake_hide(o, fn, f0, f1):
    """Keyframe o.hide_render = fn(frame) (a bool) over f0..f1."""
    prev = None
    for f in range(f0, f1 + 1):
        v = bool(fn(f))
        if v != prev or f == f1:
            o.hide_render = v
            o.keyframe_insert('hide_render', frame=f)
        prev = v
