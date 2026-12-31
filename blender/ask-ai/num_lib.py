"""num_lib: the number world of the ask-ai reel (builder "num"): token tiles, ribbons of number cells, the model as a
stack of frosted slabs, and the field of score bars. Shots tokens, vector, weights, multiply, scores, pick import
ai_lib as L and this as N. Nothing here restyles ai_lib; it only adds props.

Layout shared by vector / weights / multiply (the "lane world"), all on the floor z = 0, +y away from the camera:
    six token tiles stand at y = 0 on lanes LANE_X[i]; from each a ribbon of number cells runs +y along
    ribbon_xy(i, s) and arrives, six abreast (SLOT_X[i]), at the doorway of the first slab of the model at
    y = STACK_Y. The model is N_SLABS slabs, SLAB_PITCH apart, running on +y into the haze.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
from ai_lib import MB, PI, Vector, Matrix, Euler, bpy, clamp, ease, lerp, smooth  # noqa: E402,F401

import numpy as np  # noqa: E402

# ---------------------------------------------------------------- the six tokens of "Why is the sky blue?"

# (text, id, tile width). Widths are chosen so both the word and its id fit at a readable size and the two rows of
# three come out equally long (6.1 units).
TOKENS = [('Why', 10445, 2.6), (' is', 374, 1.75), (' the', 279, 1.75), (' sky', 13180, 2.6), (' blue', 6437, 2.2),
          ('?', 30, 1.3)]
TILE_H, TILE_T, TILE_TEXT = 1.7, 0.32, 0.86
SKY = 3
# The frame: captions y 280..440, so the top 440 px must be calm backdrop (the stage is y 440..1300). These are the
# compositor's top-zone stops for that (start of the fade at y ~535, full PAPER from y 440 up).
TOP_ZONE = (0.722, 0.771)


def token_tile(c, i, loc=(0, 0, 0), rot=(0, 0, 0), name=None, glow=None):
    """Token tile i of the question (word on the front, id on the back, flips about x)."""
    w, n, wd = TOKENS[i]
    return L.tile(c, w, str(n), loc=loc, rot=rot, flip_axis='x', size=(wd, TILE_H, TILE_T), text_size=TILE_TEXT,
                  name=name or 'tok%d' % i, glow=glow)


def bar_x():
    """x centres of the six pieces while they are still one bar (centred on 0), and the bar's length."""
    total = sum(t[2] for t in TOKENS)
    xs, x = [], -total / 2
    for _, _, wd in TOKENS:
        xs.append(x + wd / 2)
        x += wd
    return xs, total


def grid_xz(gap=0.26, row_gap=0.34, z0=2.75):
    """(x, z) of the six tiles in two rows of three (reading order), centred on x = 0, z = z0."""
    out = []
    for r in range(2):
        row = TOKENS[r * 3:r * 3 + 3]
        total = sum(t[2] for t in row) + 2 * gap
        x = -total / 2
        z = z0 + (0.5 - r) * (TILE_H + row_gap)
        for _, _, wd in row:
            out.append((x + wd / 2, z))
            x += wd + gap
    return out


def sentence_bar(c, loc=(0, 0, 0), name='bar'):
    """The question as ONE piece of ceramic: a long tile body with the six words inlaid where the six tiles will be
    cut from it. .root .body .words"""
    xs, total = bar_x()
    b = L.tile(c, '.', None, loc=loc, size=(total, TILE_H, TILE_T), text_size=TILE_TEXT, name=name)
    bpy.data.objects.remove(b.front)
    b.front = None
    inkm = bpy.data.materials.get('ai_ink')
    yf = TILE_T / 2 - 0.016 + 0.0015
    b.words = []
    for i, (w, _, wd) in enumerate(TOKENS):
        t = L.text('%s_w%d' % (name, i), w.strip(), TILE_TEXT, c, inkm, loc=(xs[i], -yf, 0), rot=(PI / 2, 0, 0),
                   parent=b.root)
        L.fit_text(t, wd - 2 * 0.103 - 0.24, TILE_H - 2 * 0.103 - 0.2)
        b.words.append(t)
    return b


def fcurves(idblock):
    """Every f-curve of a datablock's action (Blender 5 keeps them in layers / strips / channelbags)."""
    ad = getattr(idblock, 'animation_data', None)
    if not ad or not ad.action:
        return []
    act = ad.action
    out = []
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out += list(cb.fcurves)
    except AttributeError:
        out = list(act.fcurves)
    return out


def stepped(o, path='scale'):
    """Make the keys of one animated property jump instead of blending (so a swap does not smear in motion blur)."""
    for fc in fcurves(o):
        if fc.data_path == path:
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT'
    return o


def show_between(o, a, b):
    """Visible (scale 1) on frames a..b-1 only. A hard switch placed half a frame early, between two frames'
    shutters, so neither frame smears."""
    keys = [(a - 1.5, 0), (a - 0.5, 1), (b - 0.5, 0)] if a > -1 else [(a - 1, 1), (b - 0.5, 0)]
    for f, v in keys:
        o.scale = (v, v, v)
        o.keyframe_insert('scale', frame=f)
    return stepped(o)


def show_from(o, at):
    """Hidden before frame `at`, there from `at` on (a hard switch, see show_between)."""
    for f, v in ((at - 1.5, 0), (at - 0.5, 1)):
        o.scale = (v, v, v)
        o.keyframe_insert('scale', frame=f)
    return stepped(o)


# ---------------------------------------------------------------- numbers as geometry (thousands of them, cheaply)

class Glyphs:
    """Monospace digits as triangle meshes, so thousands of small numbers can be merged into one mesh.
    g = Glyphs(); b = g.batch(); b.add('-1.07', M, size) ...; obj = b.obj(name, c, mat)   (M: 4x4 Matrix; the string
    is centred on M's origin, lying in M's XY plane, reading along +x, facing +z)."""

    def __init__(self, font=L.FONT_MONO, chars='0123456789.-', bold=0.012):
        self.font = font
        self.g = {}
        f = bpy.data.fonts.load(font, check_existing=True)
        sc = bpy.context.scene
        for ch in chars:
            cu = bpy.data.curves.new('_g', 'FONT')
            cu.body, cu.font, cu.size, cu.offset = ch, f, 1.0, bold
            cu.align_x, cu.align_y = 'LEFT', 'BOTTOM_BASELINE'
            o = bpy.data.objects.new('_g', cu)
            sc.collection.objects.link(o)
            dg = bpy.context.evaluated_depsgraph_get()
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            me.calc_loop_triangles()
            v = np.array([p.co[:2] for p in me.vertices], dtype=np.float32).reshape(-1, 2)
            t = np.array([lt.vertices[:] for lt in me.loop_triangles], dtype=np.int32).reshape(-1, 3)
            if len(t):
                a, b_, c_ = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
                area = (b_[:, 0] - a[:, 0]) * (c_[:, 1] - a[:, 1]) - (b_[:, 1] - a[:, 1]) * (c_[:, 0] - a[:, 0])
                t[area < 0] = t[area < 0][:, ::-1]
            self.g[ch] = (v, t)
            bpy.data.objects.remove(o)
            bpy.data.curves.remove(cu)
            bpy.data.meshes.remove(me)
        self.adv = L.text_width('0', 1.0, font)
        z = self.g['0'][0]
        self.h = float(z[:, 1].max() - z[:, 1].min())
        self.y0 = float(z[:, 1].min())
        self._lay = {}

    def layout(self, body):
        """(verts N x 2, tris M x 3) of a string at size 1, centred on the origin."""
        if body not in self._lay:
            vs, ts, n = [], [], 0
            x0 = -len(body) * self.adv / 2
            for k, ch in enumerate(body):
                v, t = self.g[ch]
                if not len(t):
                    continue
                vs.append(v + np.array([x0 + k * self.adv, -self.y0 - self.h / 2], dtype=np.float32))
                ts.append(t + n)
                n += len(v)
            self._lay[body] = (np.concatenate(vs), np.concatenate(ts))
        return self._lay[body]

    def batch(self):
        return GlyphBatch(self)


class GlyphBatch:
    def __init__(self, glyphs):
        self.gl, self.vs, self.ts, self.n = glyphs, [], [], 0

    def add(self, body, M, size):
        v, t = self.gl.layout(body)
        m = np.array(M, dtype=np.float32)
        p = np.zeros((len(v), 4), dtype=np.float32)
        p[:, :2] = v * size
        p[:, 3] = 1.0
        self.vs.append((p @ m.T)[:, :3])
        self.ts.append(t + self.n)
        self.n += len(v)

    def mesh(self, name, mat=None):
        me = bpy.data.meshes.new(name)
        if not self.vs:
            return me
        co, tr = np.concatenate(self.vs), np.concatenate(self.ts)
        nt = len(tr)
        me.vertices.add(len(co))
        me.vertices.foreach_set('co', co.ravel())
        me.loops.add(nt * 3)
        me.loops.foreach_set('vertex_index', tr.ravel())
        me.polygons.add(nt)
        me.polygons.foreach_set('loop_start', np.arange(0, nt * 3, 3, dtype=np.int32))
        me.polygons.foreach_set('loop_total', np.full(nt, 3, dtype=np.int32))
        if mat is not None:
            me.materials.append(mat)
        me.update(calc_edges=True)
        return me

    def obj(self, name, c, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
        o = bpy.data.objects.new(name, self.mesh(name, mat))
        o.location, o.rotation_euler = loc, rot
        c.objects.link(o)
        if parent:
            o.parent = parent
        o.visible_shadow = False
        return o


def number(rnd):
    """An illustrative list value: two decimals, positive or negative, mostly small."""
    v = max(-2.99, min(2.99, rnd.gauss(0.0, 0.85)))
    return '%.2f' % v


# ---------------------------------------------------------------- the lane world: tiles, ribbons, the model

TILE_GAP = 0.55
_w = [t[2] for t in TOKENS]
_tot = sum(_w) + 5 * TILE_GAP
LANE_X = []
_x = -_tot / 2
for _wd in _w:
    LANE_X.append(_x + _wd / 2)
    _x += _wd + TILE_GAP
TILE_Z = TILE_H / 2 + 0.12                # tiles at the ribbon heads float just off the floor
SLOT_PITCH = 1.36
SLOT_X = [(i - 2.5) * SLOT_PITCH for i in range(6)]
STACK_Y = 46.0
RIB_Y0 = 0.62                             # the ribbon starts just behind its tile
RIB_STOP = STACK_Y - 1.3                  # 'front' of a ribbon that lies waiting in front of the model
CELL_W, CELL_L, CELL_T, CELL_PITCH = 0.98, 0.50, 0.12, 0.58
RIB_Z = 0.26                              # ribbons float just off the floor, so they throw a soft shadow

SLAB_W, SLAB_H, SLAB_T, SLAB_PITCH, N_SLABS = 14.0, 17.0, 0.3, 1.5, 126
DOOR_W, DOOR_H = 9.2, 1.55


def ribbon_x(i, y):
    """x of ribbon i at depth y: from its tile's lane into its slot of the doorway, in one long lazy S."""
    u = clamp((y - 2.5) / (STACK_Y - 8.0 - 2.5))
    x = lerp(LANE_X[i], SLOT_X[i], smooth(u))
    v = clamp((y - 2.0) / (STACK_Y - 5.0 - 2.0))
    return x + 2.3 * math.sin(2 * PI * v) * math.sin(PI * v) ** 2


def ribbon_pts(i, y0=RIB_Y0, y1=None, pitch=CELL_PITCH, xfn=None):
    """Cell centres of ribbon i at equal steps along its curve: [(x, y, heading)], heading = angle of the tangent."""
    y1 = STACK_Y + 0.5 if y1 is None else y1
    xfn = xfn or (lambda y: ribbon_x(i, y))
    out, y, acc, dy = [], y0, 0.0, 0.01
    px = xfn(y)
    nxt = 0.0
    while y <= y1:
        if acc >= nxt:
            tx = xfn(y + 0.05) - xfn(y - 0.05)
            out.append((px, y, math.atan2(0.1, tx)))
            nxt += pitch
        y2 = y + dy
        x2 = xfn(y2)
        acc += math.hypot(x2 - px, dy)
        y, px = y2, x2
    return out


def _obj_attr(n, name):
    a = n.new('ShaderNodeAttribute')
    a.attribute_type = 'OBJECT'
    a.attribute_name = name
    return a.outputs['Fac']


def _reveal(m, glow=False, tone=None):
    """Give a material the ribbon controls, read from custom properties of the object that wears it:
      front  the surface exists only where its object-space y < front (the ribbon is laid out up to there),
      hot    with glow=True: an orange glow on the last 2 units behind the front (0 = none),
      tone   with tone=(r, g, b): the base colour shifts to it by this amount (0..1), more the deeper into the
             model the cell lies (object y from STACK_Y on)."""
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    sp = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sp.inputs[0])
    front = _obj_attr(n, 'front')
    d = L._math(n, l, 'SUBTRACT', front, sp.outputs['Y'])
    l.new(L._math(n, l, 'GREATER_THAN', d, 0.0), b.inputs['Alpha'])
    m.surface_render_method = 'DITHERED'
    try:
        m.use_transparent_shadow = True
    except Exception:
        pass
    if tone is not None:
        base = b.inputs['Base Color'].default_value[:]
        mr = n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = STACK_Y, STACK_Y + 60.0
        mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = 0.15, 1.0
        l.new(sp.outputs['Y'], mr.inputs['Value'])
        l.new(L._mix(n, l, L._math(n, l, 'MULTIPLY', _obj_attr(n, 'tone'), mr.outputs['Result']), base, tone),
              b.inputs['Base Color'])
    if glow:
        k = L._math(n, l, 'SUBTRACT', 1.0, L._math(n, l, 'DIVIDE', d, 2.2), True)
        k = L._math(n, l, 'MULTIPLY', L._math(n, l, 'POWER', k, 2.0), _obj_attr(n, 'hot'))
        rgb = n.new('ShaderNodeRGB')
        rgb.outputs[0].default_value = L.ORANGE
        l.new(rgb.outputs[0], b.inputs['Emission Color'])
        st = L._math(n, l, 'MULTIPLY', k, 1.3)
        l.new(st, b.inputs['Emission Strength'])
        L._aov(m, rgb.outputs[0], st)
    return m


def ribbon_mats():
    """(cell, ink): the shared ribbon materials (see _reveal for the per-object controls)."""
    cell = bpy.data.materials.get('num_cell')
    if cell is None:
        cell = _reveal(L.ceramic('num_cell', (0.72, 0.745, 0.78, 1), rough=0.2), glow=True, tone=(0.50, 0.64, 0.90))
    inkm = bpy.data.materials.get('num_cell_ink')
    if inkm is None:
        inkm = _reveal(L.ink('num_cell_ink'))
    return cell, inkm


_GL = {}


def glyphs():
    if 'g' not in _GL:
        _GL['g'] = Glyphs()
    return _GL['g']


def _cell(mb, x, y, heading, mat, w=CELL_W, ln=CELL_L, t=CELL_T, z=0.0):
    r = 0.07
    rings = [(w - 0.05, ln - 0.05, r, 0.0, mat), (w, ln, r, 0.022, mat), (w, ln, r, t - 0.02, mat),
             (w - 0.035, ln - 0.035, r, t, mat)]
    L.slab(mb, rings, loc=(x, y, z), rot=(0, 0, heading - PI / 2), segs=3)


def ribbon(c, i=SKY, name=None, seed=None, pts=None, first=None, loc=(0, 0, RIB_Z)):
    """Ribbon i of the lane world: a single file of small ceramic cells lying on the floor, each inlaid with a short
    number, from just behind tile i to the doorway of the model. One object (cells + numbers).
    Custom properties to animate (N.bake_prop): 'front' (laid out up to this y; default: all of it), 'hot', 'tone'.
    .obj .pts [(x, y, heading)] .values"""
    name = name or 'ribbon%d' % i
    pts = pts or ribbon_pts(i)
    rnd = random.Random(seed if seed is not None else 101 + i * 7)
    cell, inkm = ribbon_mats()
    mb = MB()
    gb = glyphs().batch()
    vals = []
    for k, (x, y, h) in enumerate(pts):
        _cell(mb, x, y, h, cell)
        v = first[k] if first and k < len(first) else number(rnd)
        vals.append(v)
        M = Matrix.Translation((x, y, CELL_T + 0.002)) @ Matrix.Rotation(h - PI / 2, 4, 'Z')
        gb.add(v, M, 0.265 if len(v) > 4 else 0.30)
    nf = len(mb.bm.faces)
    L.sharpen(mb, 40)
    gm = gb.mesh('_tmp')
    mb.bm.from_mesh(gm)
    bpy.data.meshes.remove(gm)
    mb.bm.faces.ensure_lookup_table()
    mi = mb._mi(inkm)
    for f in mb.bm.faces[nf:]:
        f.material_index = mi
    o = mb.obj(name, c, bevel=0, wn=False, loc=loc)
    o['front'], o['hot'], o['tone'] = 1.0e6, 0.0, 0.0
    return L.Prop(obj=o, root=o, pts=pts, values=vals, i=i)


def bake_prop(o, name, fn, f0, f1):
    """Keyframe a custom property of an object on every frame (constant stretches only at their ends)."""
    prev = None
    for f in range(f0, f1 + 1):
        v = float(fn(f))
        nxt = float(fn(f + 1)) if f < f1 else None
        if prev is not None and nxt is not None and abs(v - prev) < 1e-9 and abs(v - nxt) < 1e-9:
            continue
        o[name] = v
        o.keyframe_insert('["%s"]' % name, frame=f)
        prev = v


def cell_roll(c, r=1.25, name='roll'):
    """The list still rolled up: a drum of number cells, axis along x, origin at its centre (see vector.py)."""
    cer = L.ceramic(name + '_ceramic', (0.72, 0.745, 0.78, 1), rough=0.2)
    inkm = L._shared('ai_ink', lambda nm: L.ink(nm))
    n = int(2 * PI * r / CELL_PITCH)
    mb = MB()
    for j in range(5):                      # the layers of the roll show as steps on its two ends
        mb.cyl(r - CELL_T - 0.13 * j, CELL_W - 0.05 + 0.016 * j, (0, 0, 0), cer, segs=56, rot=(0, PI / 2, 0),
               centre=True)
    gb = glyphs().batch()
    rnd = random.Random(5)
    for k in range(n):
        a = 2 * PI * k / n
        rad = Vector((0, -math.sin(a), math.cos(a)))
        rings = [(CELL_W, CELL_L, 0.07, -0.02, cer), (CELL_W, CELL_L, 0.07, CELL_T - 0.02, cer),
                 (CELL_W - 0.035, CELL_L - 0.035, 0.07, CELL_T, cer)]
        L.slab(mb, rings, loc=rad * (r - CELL_T), rot=(a, 0, 0), segs=3)
        gb.add(number(rnd), Matrix.Translation(rad * (r + 0.002)) @ Matrix.Rotation(a, 4, 'X'), 0.265)
    nf = len(mb.bm.faces)
    L.sharpen(mb, 40)
    gm = gb.mesh('_tmp')
    mb.bm.from_mesh(gm)
    bpy.data.meshes.remove(gm)
    mb.bm.faces.ensure_lookup_table()
    mi = mb._mi(inkm)
    for f in mb.bm.faces[nf:]:
        f.material_index = mi
    return mb.obj(name, c, bevel=0, wn=False)


# ---------------------------------------------------------------- a pulse of "active" that travels through space

class Pulse:
    """Orange that depends on WHERE a surface is: materials made by .glow() light up in a band around the plane
    world y = front and stay lit behind it by `sustain` (behind = smaller y; set(dir=-1) for a pulse that travels
    toward -y, so behind = larger y). Bake the three controls with .bake()."""

    def __init__(self, name='pulse', width=2.4):
        self.name, self.width = name, width
        self.socks = {'front': [], 'gain': [], 'sustain': [], 'dir': []}
        self.mats = []

    def glow(self, name, off, strength=1.25, rough=0.3, axis='Y'):
        g = L.Glow(name, strength=strength, off=off, rough=rough)
        m = g.mat
        n, l = m.node_tree.nodes, m.node_tree.links
        geo = n.new('ShaderNodeNewGeometry')
        sp = n.new('ShaderNodeSeparateXYZ')
        l.new(geo.outputs['Position'], sp.inputs[0])
        vals = {}
        for k, v in (('front', -1.0e6), ('gain', 1.0), ('sustain', 0.0), ('dir', 1.0)):
            nd = n.new('ShaderNodeValue')
            nd.outputs[0].default_value = v
            vals[k] = nd.outputs[0]
            self.socks[k].append(nd.outputs[0])
        d = L._math(n, l, 'MULTIPLY', L._math(n, l, 'SUBTRACT', vals['front'], sp.outputs[axis]), vals['dir'])
        bump = L._math(n, l, 'SUBTRACT', 1.0, L._math(n, l, 'DIVIDE', L._math(n, l, 'ABSOLUTE', d), self.width), True)
        bump = L._math(n, l, 'POWER', bump, 1.6)
        behind = L._math(n, l, 'MULTIPLY', L._math(n, l, 'GREATER_THAN', d, 0.0), vals['sustain'])
        tot = L._math(n, l, 'MULTIPLY', L._math(n, l, 'MAXIMUM', bump, behind), vals['gain'])
        old = g.gain
        for lk in list(old.links):
            to = lk.to_socket
            l.remove(lk)
            l.new(tot, to)
        self.mats.append(m)
        return m

    def set(self, front=None, gain=None, sustain=None, dir=None):
        for k, v in (('front', front), ('gain', gain), ('sustain', sustain), ('dir', dir)):
            if v is not None:
                for s in self.socks[k]:
                    s.default_value = v

    def bake(self, f0, f1, front=None, gain=None, sustain=None):
        for k, fn in (('front', front), ('gain', gain), ('sustain', sustain)):
            if fn is not None:
                for s in self.socks[k]:
                    L.bake_sock(s, fn, f0, f1)


# ---------------------------------------------------------------- the model: a deck of frosted slabs of numbers

GRID_W, GRID_H = 0.7, 0.34                 # one number cell on a slab's face


def _face_mat(name, faux=True, alpha=0.55, fills=None):
    """Frosted plate: pale, cool, slightly see-through, ruled into number cells (pattern in object XZ). With `faux`
    every cell also carries a few small dark marks, which is what a number looks like from far away."""
    m, n, l = L.F._new_mat(name)
    b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    sp = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sp.inputs[0])
    u = L._math(n, l, 'DIVIDE', sp.outputs['X'], GRID_W)
    v = L._math(n, l, 'DIVIDE', sp.outputs['Z'], GRID_H)
    fu, fv = L._math(n, l, 'FRACT', u), L._math(n, l, 'FRACT', v)
    du = L._math(n, l, 'ABSOLUTE', L._math(n, l, 'SUBTRACT', fu, 0.5))
    dv = L._math(n, l, 'ABSOLUTE', L._math(n, l, 'SUBTRACT', fv, 0.5))
    line = L._math(n, l, 'MAXIMUM', L._math(n, l, 'GREATER_THAN', du, 0.485), L._math(n, l, 'GREATER_THAN', dv, 0.47))
    base = (0.74, 0.80, 0.88)
    col_ = L._mix(n, l, L._math(n, l, 'MULTIPLY', line, 0.5), base, (0.50, 0.57, 0.68))
    if faux:
        cb = n.new('ShaderNodeCombineXYZ')
        l.new(L._math(n, l, 'FLOOR', u), cb.inputs[0])
        l.new(L._math(n, l, 'FLOOR', v), cb.inputs[1])
        wn = n.new('ShaderNodeTexWhiteNoise')
        wn.noise_dimensions = '2D'
        l.new(cb.outputs[0], wn.inputs['Vector'])
        half = L._math(n, l, 'ADD', 0.2, L._math(n, l, 'MULTIPLY', wn.outputs['Value'], 0.2))
        dash = L._math(n, l, 'MULTIPLY', L._math(n, l, 'LESS_THAN', dv, 0.2), L._math(n, l, 'LESS_THAN', du, half))
        marks = L._math(n, l, 'LESS_THAN', L._math(n, l, 'FRACT', L._math(n, l, 'MULTIPLY', fu, 8.0)), 0.62)
        dash = L._math(n, l, 'MULTIPLY', dash, marks)
        fill = n.new('ShaderNodeValue')
        fill.outputs[0].default_value = 1.0e6
        if fills is not None:
            fills.append(fill.outputs[0])
        dash = L._math(n, l, 'MULTIPLY', dash, L._math(n, l, 'LESS_THAN', sp.outputs['Z'], fill.outputs[0]))
        col_ = L._mix(n, l, L._math(n, l, 'MULTIPLY', dash, 0.8), col_, (0.07, 0.08, 0.11))
    l.new(col_, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.34
    b.inputs['Coat Weight'].default_value = 0.6
    b.inputs['Coat Roughness'].default_value = 0.22
    b.inputs['Alpha'].default_value = alpha
    m.surface_render_method = 'DITHERED'
    try:
        m.use_transparent_shadow = True
    except Exception:
        pass
    return m


def _portal(w=SLAB_W, h=SLAB_H, dw=DOOR_W, dh=DOOR_H, R=0.55, r=0.3):
    """Outline of a slab in XZ, counter-clockwise seen from -y: a tall plate with a low wide doorway at its foot."""
    pts = [(-w / 2, 0.0), (-dw / 2, 0.0)]
    pts += [(-dw / 2 + r - r * math.cos(a), dh - r + r * math.sin(a)) for a in [PI / 2 * k / 5 for k in range(6)]]
    pts += [(dw / 2 - r + r * math.sin(a), dh - r + r * math.cos(a)) for a in [PI / 2 * k / 5 for k in range(6)]]
    pts += [(dw / 2, 0.0), (w / 2, 0.0)]
    pts += [(w / 2 - R + R * math.cos(a), h - R + R * math.sin(a)) for a in [PI / 2 * k / 6 for k in range(7)]]
    pts += [(-w / 2 + R - R * math.sin(a), h - R + R * math.cos(a)) for a in [PI / 2 * k / 6 for k in range(7)]]
    return pts


def head_cells():
    """(x, z) centres of the six reader cells over the doorway of every slab, one above each ribbon."""
    return [(x, DOOR_H + 0.42) for x in SLOT_X]


def _slab_mesh(c, pulse, faux, name, fills=None):
    face = _face_mat(name + '_face', faux=faux, fills=fills)
    rim = pulse.glow(name + '_rim', off=(0.86, 0.91, 0.97))
    cer = L._shared('num_head_ceramic', lambda nm: L.ceramic(nm, (0.72, 0.745, 0.78, 1), rough=0.2))
    inkm = L._shared('ai_ink', lambda nm: L.ink(nm))
    mb = MB()
    fs = mb.prism(_portal(), SLAB_T, (0, 0, 0), face)
    ri = mb._mi(rim)
    for f in fs:
        if abs(f.normal.y) < 0.5:
            f.material_index = ri
    gb = glyphs().batch()
    rnd = random.Random(77)
    for x, z in head_cells():               # the row of reader cells over the doorway, on both faces
        for sgn in (-1, 1):
            rings = [(CELL_W, CELL_L, 0.07, 0.0, cer), (CELL_W, CELL_L, 0.07, 0.04, cer),
                     (CELL_W - 0.035, CELL_L - 0.035, 0.07, 0.055, cer)]
            L.slab(mb, rings, loc=(x, sgn * SLAB_T / 2, z), rot=(-sgn * PI / 2, 0, 0 if sgn < 0 else PI), segs=3)
            if sgn < 0:
                gb.add(number(rnd), Matrix.Translation((x, -SLAB_T / 2 - 0.057, z)) @ Matrix.Rotation(PI / 2, 4, 'X'),
                       0.265)
    nf = len(mb.bm.faces)
    L.sharpen(mb, 40)
    gm = gb.mesh('_tmp')
    mb.bm.from_mesh(gm)
    bpy.data.meshes.remove(gm)
    mb.bm.faces.ensure_lookup_table()
    mi = mb._mi(inkm)
    for f in mb.bm.faces[nf:]:
        f.material_index = mi
    o = mb.obj('_slab_tmp', c, bevel=0, wn=False)
    me = o.data
    me.name = name
    bpy.data.objects.remove(o)
    return me


def face_numbers(name='slab_numbers', seed=11, size=0.19, fills=None):
    """Mesh of the real numbers on a slab's front face: one in every cell of its grid (about 1,800)."""
    gb = glyphs().batch()
    rnd = random.Random(seed)
    nx, nz = int((SLAB_W - 0.8) / GRID_W), int((SLAB_H - 0.8) / GRID_H)
    for ix in range(-nx // 2, nx // 2):
        for iz in range(1, nz + 1):
            x, z = (ix + 0.5) * GRID_W, (iz + 0.5) * GRID_H
            if abs(x) < DOOR_W / 2 + 0.3 and z < DOOR_H + 0.85:
                continue
            if z > SLAB_H - 0.55 or (abs(x) > SLAB_W / 2 - 0.9 and z > SLAB_H - 0.9):
                continue
            gb.add(number(rnd), Matrix.Translation((x, -SLAB_T / 2 - 0.003, z)) @ Matrix.Rotation(PI / 2, 4, 'X'), size)
    inkm = L.pbr(name + '_ink', (0.05, 0.06, 0.09, 1), rough=0.5)
    n, l = inkm.node_tree.nodes, inkm.node_tree.links
    tc = n.new('ShaderNodeTexCoord')
    sp = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sp.inputs[0])
    fill = n.new('ShaderNodeValue')
    fill.outputs[0].default_value = 1.0e6
    if fills is not None:
        fills.append(fill.outputs[0])
    l.new(L._math(n, l, 'LESS_THAN', sp.outputs['Z'], fill.outputs[0]), n['Principled BSDF'].inputs['Alpha'])
    inkm.surface_render_method = 'DITHERED'
    return gb.mesh(name, inkm)


def model_stack(c, y0=STACK_Y, n=N_SLABS, hero=(0, 1, 2), pulse=None, name='model', flip=False):
    """The model: n frosted slabs standing one behind the other from y0 on (+y, or -y with flip=True: then the first
    slab is the model's LAST one and its front faces +y... see scores.py). Slabs listed in `hero` carry real numbers
    on their front face, the rest a drawn pattern. Their rims light orange where `pulse` is (a Pulse).
    .root .slabs (objects, nearest first) .pulse .bake_fill(fn, f0, f1) .y(k) -> world y of slab k's centre .top(k) -> world point."""
    pulse = pulse or Pulse(name + '_pulse')
    root = L.empty(name, c, (0, y0, 0), rot=(0, 0, PI if flip else 0))
    fills = []
    me_plain = _slab_mesh(c, pulse, False, name + '_slab_hero', fills)
    me_faux = _slab_mesh(c, pulse, True, name + '_slab', fills)
    nums = face_numbers(name + '_numbers', fills=fills)
    slabs = []
    for k in range(n):
        o = bpy.data.objects.new('%s_%03d' % (name, k), me_plain if k in hero else me_faux)
        c.objects.link(o)
        o.parent = root
        o.location = (0, k * SLAB_PITCH, 0)
        if k in hero:
            g = bpy.data.objects.new('%s_%03d_n' % (name, k), nums)
            c.objects.link(g)
            g.parent = o
            g.visible_shadow = False
        slabs.append(o)
    sgn = -1 if flip else 1
    def bake_fill(fn, f0, f1):
        """Numbers exist on every slab only below height fn(frame) (they fill the plates from the bottom up)."""
        for s_ in fills:
            L.bake_sock(s_, fn, f0, f1)

    return L.Prop(root=root, slabs=slabs, pulse=pulse, n=n, fills=fills, bake_fill=bake_fill,
                  y=lambda k: y0 + sgn * k * SLAB_PITCH,
                  top=lambda k: Vector((0, y0 + sgn * k * SLAB_PITCH, SLAB_H)))


# ---------------------------------------------------------------- the field of scores (scores.py, pick.py)

KEY_SIZE = (2.0, 1.1, 0.24)
KEY_PX, KEY_PY = 2.28, 1.5               # pitch across and in depth
KEY_TILT = 0.30                           # the keys lean toward the camera a little
BAR_W, BAR_D = 1.84, 0.98
# a leaning key rests its low edge on its bar: height of the key's centre / of its underside's centre over the bar
KEY_LIFT = KEY_SIZE[1] / 2 * math.sin(KEY_TILT) + KEY_SIZE[2] / 2 * math.cos(KEY_TILT) + 0.005
KEY_BASE = KEY_SIZE[1] / 2 * math.sin(KEY_TILT) + 0.005
BAR_TOP = 4.0                             # the height at which a bar is fully orange


def key_xy(ix, iy):
    return (ix * KEY_PX, iy * KEY_PY)


def bar_mat(name='num_bar'):
    """Frosted bar: pale and cool at the foot, more and more orange the higher it reaches (world z). Returns
    (material, lit): bake `lit` 0 -> 1 to make the whole bar glow orange (the picked one)."""
    m, n, l = L.F._new_mat(name)
    b = n['Principled BSDF']
    geo = n.new('ShaderNodeNewGeometry')
    sp = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Position'], sp.inputs[0])
    mr = n.new('ShaderNodeMapRange')
    mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.2, BAR_TOP
    l.new(sp.outputs['Z'], mr.inputs['Value'])
    lit = n.new('ShaderNodeValue')
    lit.outputs[0].default_value = 0.0
    t = L._math(n, l, 'MAXIMUM', mr.outputs['Result'], lit.outputs[0])
    l.new(L._mix(n, l, t, (0.70, 0.77, 0.87), (1.0, 0.36, 0.10)), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.36
    b.inputs['Coat Weight'].default_value = 0.5
    b.inputs['Coat Roughness'].default_value = 0.25
    b.inputs['Subsurface Weight'].default_value = 0.3
    b.inputs['Subsurface Radius'].default_value = (0.6, 0.4, 0.3)
    b.inputs['Subsurface Scale'].default_value = 0.2
    b.inputs['Alpha'].default_value = 0.9
    rgb = n.new('ShaderNodeRGB')
    rgb.outputs[0].default_value = L.ORANGE
    l.new(rgb.outputs[0], b.inputs['Emission Color'])
    st = L._math(n, l, 'ADD', L._math(n, l, 'MULTIPLY', mr.outputs['Result'], 0.22),
                 L._math(n, l, 'MULTIPLY', lit.outputs[0], 1.15))
    l.new(st, b.inputs['Emission Strength'])
    L._aov(m, rgb.outputs[0], L._math(n, l, 'MULTIPLY', lit.outputs[0], 1.0))
    m.surface_render_method = 'DITHERED'
    try:
        m.use_transparent_shadow = True
    except Exception:
        pass
    return m, lit.outputs[0]


def _bar_box(mb, x, y, h, mat):
    """A bar standing on the floor at (x, y), `h` tall, with softened vertical edges."""
    mb.rbox((BAR_W, BAR_D, h), (x, y, h / 2), mat, 0.1, segs=3)


def _key(mb, x, y, z, cer, ring):
    """A plain key (no legend) lying on z, leaning by KEY_TILT, in the token tile's proportions."""
    w, d, t = KEY_SIZE
    rings = [(w - 0.06, d - 0.06, 0.13, 0.0, cer), (w, d, 0.15, 0.04, cer), (w, d, 0.15, t - 0.05, cer),
             (w - 0.06, d - 0.06, 0.12, t, ring), (w - 0.2, d - 0.2, 0.08, t, cer), (w - 0.26, d - 0.26, 0.07, t - 0.016, cer)]
    L.slab(mb, rings, loc=(x, y, z), rot=(KEY_TILT, 0, 0), segs=3)


class Field(L.Prop):
    """.far (the merged far field) .keys ([(group, 'A'|'B') -> shape key]) .hero {(ix, iy): Prop(tile, bar, lit,
    ha, hb, x, y)} .pulse .groups"""

    def bake(self, f0, f1, amount_a, amount_b=None):
        """amount_a(f, delay) / amount_b(f, delay) -> 0..1 (may overshoot): how much of pattern A / B every bar
        shows at frame f; `delay` (frames) differs per bar so they do not move as one."""
        za = lambda f, d: amount_a(f, d)
        zb = (lambda f, d: amount_b(f, d)) if amount_b else (lambda f, d: 0.0)
        for g in range(self.groups):
            L.bake(self.keys[(g, 'A')], 'value', lambda f, g=g: za(f, self.delay(g)), f0, f1)
            if amount_b:
                L.bake(self.keys[(g, 'B')], 'value', lambda f, g=g: zb(f, self.delay(g)), f0, f1)
        for k, h in self.hero.items():
            def hh(f, h=h):
                return max(0.02, h.ha * za(f, h.delay) + h.hb * zb(f, h.delay))
            h.height = hh
            L.bake_xform(h.bar, f0, f1, scale=lambda f, hh=hh: (1.0, 1.0, hh(f)))
            if h.tile is not None and not h.free:
                L.bake_xform(h.tile.root, f0, f1, loc=lambda f, h=h, hh=hh: (h.x, h.y, hh(f) + KEY_LIFT))

    def delay(self, g):
        return (g * 5) % (self.groups + 3)


def score_field(c, words, ha, hb=None, cols=(-30, 30), rows=(0, 60), near=(4, 4), keep=None, seed=4, own=(),
                name='field'):
    """A wide keyboard of token keys, each standing on its own bar.
      words   {(ix, iy): text} legends of the nearest keys (real tiles with text); keys within `near` = (columns
              either side of 0, rows) without a word stay blank but are still real tiles,
      ha, hb  fn(ix, iy) -> bar height in pattern A / B (hb optional),
      keep    fn(x, y) -> False where no key should stand (the model's footprint),
      own     keys (ix, iy) that get their own glow and bar light (the ones that will be picked).
    Everything beyond `near` is ONE mesh with shape keys (per group of bars, per pattern). Call .bake()."""
    rnd = random.Random(seed)
    cer = L._shared('ai_tile_ceramic', lambda nm: L.ceramic(nm))
    pulse = Pulse(name + '_pulse', width=3.0)
    ring = pulse.glow(name + '_ring', off=(0.66, 0.66, 0.65))
    bm_, _lit = bar_mat(name + '_bar')
    g_sh = L.Prop(mat=ring, gain=None)       # the near keys wear the pulse too, so a wave crosses the whole field
    groups = 6
    mb = MB()
    info, hero = [], {}
    for iy in range(rows[0], rows[1]):
        for ix in range(cols[0], cols[1] + 1):
            x, y = key_xy(ix, iy)
            if keep and not keep(x, y):
                continue
            a = ha(ix, iy)
            b_ = hb(ix, iy) if hb else 0.0
            if abs(ix) <= near[0] and iy < near[1]:
                mine = (ix, iy) in own
                if mine:
                    mat, lit = bar_mat('%s_bar_%d_%d' % (name, ix, iy))
                else:
                    mat, lit = bm_, None
                mbb = MB()
                mbb.rbox((BAR_W, BAR_D, 1.0), (0, 0, 0.5), mat, 0.1, segs=4)
                bar = mbb.obj('%s_b_%d_%d' % (name, ix, iy), c, bevel=0.012, segs=2, loc=(x, y, 0))
                t = L.tile(c, words.get((ix, iy), ' '), None, loc=(x, y, KEY_SIZE[2] / 2), rot=(-PI / 2 + KEY_TILT, 0, 0),
                           size=KEY_SIZE, name='%s_k_%d_%d' % (name, ix, iy), glow=None if mine else g_sh,
                           text_size=0.5)
                hero[(ix, iy)] = L.Prop(tile=t, bar=bar, lit=lit, ha=a, hb=b_, x=x, y=y, free=False,
                                        delay=rnd.randint(0, 7), word=words.get((ix, iy)))
                continue
            v0 = len(mb.bm.verts)
            _bar_box(mb, x, y, 0.02, bm_)
            _key(mb, x, y, 0.02 + KEY_BASE, cer, ring)
            info.append((v0, len(mb.bm.verts), rnd.randrange(groups), a, b_))
    L.sharpen(mb, 40)
    far = mb.obj(name + '_far', c, bevel=0, wn=False)
    me = far.data
    nv = len(me.vertices)
    co = np.empty(nv * 3, dtype=np.float32)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    far.shape_key_add(name='Basis')
    keys = {}
    for pat, col_ in (('A', 3), ('B', 4)):
        if pat == 'B' and hb is None:
            continue
        for g in range(groups):
            arr = co.copy()
            for inf in info:
                if inf[2] != g:
                    continue
                seg = arr[inf[0]:inf[1]]
                seg[seg[:, 2] > 0.012, 2] += inf[col_]
            kb = far.shape_key_add(name='%s%d' % (pat, g))
            kb.data.foreach_set('co', arr.ravel())
            kb.slider_min, kb.slider_max = -0.5, 1.5
            keys[(g, pat)] = kb
    return Field(far=far, keys=keys, hero=hero, pulse=pulse, groups=groups, glow=g_sh, root=far)


# the pieces the model could say next. The six nearest are the ones the beat sheet names; `light` is the piece that
# follows `Sun` in the answer ("Sunlight scatters off the air..."). The rest are ordinary words, there as scenery.
SCORE_WORDS = {(-1, 0): 'The', (0, 0): 'It', (1, 0): 'Blue', (-1, 1): 'Because', (0, 1): 'Sun', (1, 1): 'Light',
               (0, 2): 'light'}
_MORE = ['A', 'Well', 'Sky', 'In', 'When', 'Air', 'This', 'So', 'As', 'Our', 'For', 'On', 'At', 'Yes', 'Oh', 'Red',
         'Sea', 'Due', 'Each', 'Dust', 'There', 'That', 'What', 'If', 'One', 'Many', 'Most', 'Day', 'Rays', 'We', 'You',
         'To', 'From', 'All', 'Good', 'Why', 'How', 'Its', 'An', 'Not', 'Some', 'Up', 'Gas', 'Sc', 'Ah', 'Now', 'Is',
         'Short', 'Great', 'Simple', 'First', 'Here', 'Look', 'Think', 'Out', 'By', 'Of', 'No', 'Try', 'Wave']
SUN, LIGHT = (0, 1), (0, 2)
SCORE_HA = {(-1, 0): 1.4, (0, 0): 1.15, (1, 0): 0.7, (-1, 1): 1.9, (0, 1): 3.8, (1, 1): 1.05, (0, 2): 0.45}
SCORE_HB = {(-1, 0): 0.6, (0, 0): 0.9, (1, 0): 1.2, (-1, 1): 0.8, (0, 1): 0.5, (1, 1): 1.3, (0, 2): 3.8}
SCORE_NEAR = (4, 4)


def _hash(ix, iy, k):
    v = math.sin(ix * 127.1 + iy * 311.7 + k * 74.7) * 43758.5453
    return v - math.floor(v)


def score_ha(ix, iy):
    if (ix, iy) in SCORE_HA:
        return SCORE_HA[(ix, iy)]
    return min(2.0, 0.12 + 2.2 * _hash(ix, iy, 1) ** 2.6) * (0.75 if iy == 0 else 1.0)


def score_hb(ix, iy):
    if (ix, iy) in SCORE_HB:
        return SCORE_HB[(ix, iy)]
    return min(2.0, 0.12 + 2.2 * _hash(ix, iy, 2) ** 2.6) * (0.75 if iy == 0 else 1.0)


SCORE_STACK_Y = 30.0


def scores_world(c, two_patterns=False):
    """The far end of the model (its last slab faces us at y = SCORE_STACK_Y) with the field of keys in front of it
    and on both sides, back into the haze. Returns (stack, field)."""
    st = model_stack(c, y0=SCORE_STACK_Y, n=90, name='model')
    words = dict(SCORE_WORDS)
    k = 0
    for iy in range(SCORE_NEAR[1]):
        for ix in range(-SCORE_NEAR[0], SCORE_NEAR[0] + 1):
            if (ix, iy) not in words:
                words[(ix, iy)] = _MORE[k % len(_MORE)]
                k += 1

    def keep(x, y):
        return y < SCORE_STACK_Y - 1.8 or abs(x) > SLAB_W / 2 + 1.6

    fd = score_field(c, words, score_ha, score_hb if two_patterns else None, cols=(-20, 20), rows=(0, 46),
                     near=SCORE_NEAR, keep=keep, own=(SUN, LIGHT))
    return st, fd
