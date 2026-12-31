"""nano_lib: the transistor world of the "ask-ai" reel (shots hook, switch, bits, adder). Builder "nano".

Everything here is built on ai_lib (`import ai_lib as L`) and keeps its look and its transistor: the same fin, the
same faceted source and drain under copper, the same white gate saddle. What this file adds:

  mats()                      the shared materials of the nano world (one set per scene).
  GateMat(name, frost)        a gate's two materials driven by one level: a milky, slightly see-through body (so the
                              channel under the gate can be seen) that warms to a pale peach, and orange rim bands
                              that wrap the gate on three sides. .set(v) / .bake(fn, f0, f1).
  Pulse(name, axis, width)    an inlay strip whose orange light is a window travelling along an object axis.
  fet(c, ...)                 ONE transistor, the library's proportions, with the see-through gate, optional base,
                              optional contact rails, and a gate rail with a pulse inlay.
  stream(ft, c, ...)          the hero electrons: many small beads on the fin's surface. Gate open: they run source to
                              drain through the channel. Gate closed: the channel and drain side empty into the drain,
                              and the rest pile up against the gate on the source side.
  Flow / flow_beads           cheap electrons for rows and fields: one mesh of beads per group of transistors that
                              slides along the fins and wraps unseen inside the contacts.
  far_field / fin_array       a wide field of box transistors with a hole, and the real geometry that fills the hole.
  virus(c, loc, R)            a frosted, spiky virus particle for scale.
  letters / shards            3D letters, one object per character, and the pieces a letter breaks into.
  phone_board(c)              the inside of the phone: a white logic board with one bare chip.
  block / lod_block           28 transistors as one wired block (two metal levels and vias), and its cheap copy.

Local axes of a transistor: x runs source (-x) to drain (+x), the gate crosses along y, z is up, the fin stands
on z = 0.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ai_lib as L  # noqa: E402
from ai_lib import (MB, PI, Euler, Matrix, Vector, bake, bake_sock, bmesh, bpy, clamp, ease, empty,  # noqa: E402,F401
                    lerp, pbr, ramp, smooth)

FIN_L, FIN_H, FIN_W0, FIN_W1, FIN_TOP = L.FIN_L, L.FIN_H, L.FIN_W0, L.FIN_W1, L.FIN_TOP
GATE_L, GATE_W, GATE_H = L.GATE_L, L.GATE_W, L.GATE_H
EPI_L, EPI_X = L.EPI_L, L.EPI_X
RZ = (0, 0, PI / 2)          # prism profiles are (y, z) cross-sections, extruded along x
SLOT_W, SLOT_H = FIN_W0 / 2 + 0.065, FIN_H + 0.07
EPI = [(-0.13, -0.02), (0.13, -0.02), (0.42, 0.6), (0.12, 1.2), (-0.12, 1.2), (-0.42, 0.6)]
CAP = [(-0.56, 0.74), (0.56, 0.74), (0.56, 1.22), (0.36, 1.46), (-0.36, 1.46), (-0.56, 1.22)]
PEACH = (0.95, 0.87, 0.80)


# ---------------------------------------------------------------- which frames need the heavy per-bead keys

NEED = None        # None = every frame; else a set of frames (stills only need their own frame and its neighbours)


def need_from(sh):
    """Call once after making the Shot: with --still, bead baking is limited to those frames."""
    global NEED
    a = sh.args
    if a.still is not None:
        NEED = set()
        for s in a.still:
            NEED.update((s - 1, s, s + 1))
    elif a.markers_only:
        NEED = set()
    else:
        NEED = set(range(a.frames[0] - 1, a.frames[1] + 2))
    return NEED


def _wanted(f):
    return NEED is None or f in NEED


# ---------------------------------------------------------------- materials

def _m(name, fn):
    return bpy.data.materials.get(name) or fn(name)


class Mats:
    pass


def mats():
    """The shared materials: .ox oxide, .si silicon, .epi source/drain crystal, .cu copper, .diel the dark skin
    between gate and fin (thin, a little see-through), .ink."""
    m = Mats()
    m.ox = _m('nano_oxide', lambda nm: pbr(nm, (0.66, 0.71, 0.76, 1), rough=0.3, Coat_Weight=0.6, Coat_Roughness=0.1))
    m.si = _m('nano_silicon', lambda nm: L.silicon(nm))
    m.epi = _m('nano_epi', lambda nm: L.silicon(nm, (0.40, 0.50, 0.64, 1), rough=0.24))
    m.cu = _m('nano_copper', lambda nm: L.copper(nm))
    m.cu2 = _m('nano_copper_field', lambda nm: pbr(nm, (0.80, 0.56, 0.47, 1), rough=0.4, metal=0.7))
    m.diel = _m('nano_dielectric', lambda nm: pbr(nm, (0.05, 0.075, 0.14, 1), rough=0.35, Alpha=0.5))
    m.ink = _m('nano_ink', lambda nm: L.ink(nm))
    m.white = _m('nano_white', lambda nm: L.ceramic(nm))
    return m


class GateMat:
    """One gate's (or one group of gates') look, driven by a single level 0..1 (0 = no voltage, 1 = on).
    .body  the saddle: milky white, see-through by `frost` (alpha; 1 = solid), warming to a pale peach when on,
    .rim   the inlay bands that wrap the saddle on three sides, and the ring on the gate contact: grey, orange on."""

    def __init__(self, name, frost=0.6, tint=0.035, strength=1.3, halo=False):
        g = L.Glow(name + '_body', L.ORANGE, strength=tint, off=(0.86, 0.857, 0.845), rough=0.36, halo=halo)
        b = g.bsdf
        mx = b.inputs['Base Color'].links[0].from_node
        mx.inputs[7].default_value = (*PEACH, 1)
        b.inputs['Coat Weight'].default_value = 1.0
        b.inputs['Coat Roughness'].default_value = 0.16
        b.inputs['Alpha'].default_value = frost
        g.gain.default_value = 0.0
        self.body = g
        # the bands carry no halo by default: a halo would tint the whole gate orange and hide the channel
        self.rim = L.Glow(name + '_rim', L.ORANGE, strength, off=(0.60, 0.60, 0.59), halo=halo)
        self.rim.gain.default_value = 0.0

    def set(self, v):
        self.body.gain.default_value = v
        self.rim.gain.default_value = v

    def bake(self, fn, f0, f1):
        bake_sock(self.body.gain, fn, f0, f1)
        bake_sock(self.rim.gain, fn, f0, f1)


class Pulse:
    """An inlay strip that carries a pulse: grey when idle; its orange light is `level` (the whole strip) plus a
    window `width` wide centred on `pos` along one axis of the object's own coordinates (0 = x, 1 = y, 2 = z).
    Bake .gain (0..1 overall), .pos and .level."""

    def __init__(self, name, axis=1, width=0.5, off=(0.60, 0.60, 0.59), strength=1.25, halo=True):
        g = L.Glow(name, L.ORANGE, strength=strength, off=off, halo=halo)
        m = g.mat
        n, l = m.node_tree.nodes, m.node_tree.links
        b = g.bsdf
        tc = n.new('ShaderNodeTexCoord')
        sp = n.new('ShaderNodeSeparateXYZ')
        l.new(tc.outputs['Object'], sp.inputs[0])
        pos = n.new('ShaderNodeValue')
        pos.outputs[0].default_value = -1000.0
        lvl = n.new('ShaderNodeValue')
        lvl.outputs[0].default_value = 0.0
        d = L._math(n, l, 'ABSOLUTE', L._math(n, l, 'SUBTRACT', sp.outputs[axis], pos.outputs[0]))
        mr = n.new('ShaderNodeMapRange')
        mr.interpolation_type = 'SMOOTHSTEP'
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.0, width
        mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = 1.0, 0.0
        l.new(d, mr.inputs['Value'])
        win = L._math(n, l, 'MAXIMUM', mr.outputs['Result'], lvl.outputs[0], True)
        k = L._math(n, l, 'MULTIPLY', g.gain, win)
        mu = b.inputs['Emission Strength'].links[0].from_node
        l.new(k, mu.inputs[0])
        for nd in n:
            if nd.bl_idname == 'ShaderNodeClamp':
                l.new(k, nd.inputs['Value'])
        self.glow, self.mat, self.gain, self.pos, self.level = g, m, g.gain, pos.outputs[0], lvl.outputs[0]
        self.gain.default_value = 1.0


def bead_mat(name, strength=1.35, fade=False):
    """The electrons' material: an orange Glow. With fade=True its opacity follows its gain, so a whole group of
    beads can be faded out by one socket."""
    g = L.charge(name, strength=strength)
    if fade:
        m = g.mat
        n, l = m.node_tree.nodes, m.node_tree.links
        cl = n.new('ShaderNodeClamp')
        l.new(g.gain, cl.inputs['Value'])
        l.new(cl.outputs[0], g.bsdf.inputs['Alpha'])
    return g


# ---------------------------------------------------------------- transistor geometry (the library's proportions)

def add_fin(mb, x0, x1, y, mat, z=0.0):
    prof = [(-FIN_W0 / 2, -0.02), (FIN_W0 / 2, -0.02), (FIN_W1 / 2, FIN_H - 0.07)]
    prof += L._arc(0, FIN_H - 0.07, FIN_W1 / 2, 0, PI, 8)[1:]
    mb.prism(prof, x1 - x0, ((x0 + x1) / 2, y, z), mat, rot=RZ)


def add_sd(mb, x, y, M, via=True, rail=None, z=0.0, cu=None):
    """A source or drain: the faceted crystal on the fin, its copper cap, a via, and (rail = +1 / -1) a short rail
    leading away along +y / -y."""
    mb.prism(EPI, EPI_L, (x, y, z), M.epi, rot=RZ, smooth_=False)
    mb.prism(CAP, 0.46, (x, y, z), cu or M.cu, rot=RZ, smooth_=False)
    if via:
        mb.cyl(0.17, 0.42, (x, y, z + 1.44), M.cu, segs=40)
    if rail:
        mb.rbox((0.4, 1.7, 0.2), (x, y + 0.5 * rail, z + 1.95), M.cu, 0.19, segs=10)


def add_diel(mb, x, y, M, z=0.0):
    pts = [(-SLOT_W, -0.01), (SLOT_W, -0.01), (SLOT_W, SLOT_H - 0.06)] + L._arc(0, SLOT_H - 0.06, SLOT_W, 0, PI, 8)[1:]
    mb.prism(pts, GATE_L + 0.13, (x, y, z), M.diel, rot=RZ)


def _saddle(mb, x, y, z, off, length, mat, gw):
    hw, ht, rr = gw / 2 + off, GATE_H + off, 0.2 + off
    pts = [(-hw, 0.0), (-SLOT_W + 0.004, 0.0), (-SLOT_W + 0.004, SLOT_H - 0.06)]
    pts += list(reversed(L._arc(0, SLOT_H - 0.06, SLOT_W - 0.004, 0, PI, 8)))[1:]
    pts += [(SLOT_W - 0.004, 0.0), (hw, 0.0)]
    pts += L._arc(hw - rr, ht - rr, rr, 0, PI / 2, 6)
    pts += L._arc(-hw + rr, ht - rr, rr, PI / 2, PI, 6)
    mb.prism(pts, length, (x, y, z), mat, rot=RZ)


def add_gate(mb, x, y, gm, gw=GATE_W, bands='rim', z=0.0, band_w=0.14):
    """The gate saddle over the fin at (x, y): body in gm.body, and orange inlay bands in gm.rim: 'rim' = one at
    each end of the gate (the middle stays clear so the channel shows), 'mid' = the library's single band."""
    _saddle(mb, x, y, z, 0.0, GATE_L, gm.body.mat, gw)
    if bands == 'rim':
        for s in (-1, 1):
            _saddle(mb, x + s * (GATE_L / 2 - band_w / 2 - 0.03), y, z, 0.012, band_w, gm.rim.mat, gw)
    elif bands == 'mid':
        _saddle(mb, x, y, z, 0.012, GATE_L * 0.36, gm.rim.mat, gw)


def fet(c, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, gm=None, base=True, rails=True, contact=True, gate_rail=1.3,
        frost=0.6, bands='rim', gw=GATE_W, name='fet'):
    """ONE fin field-effect transistor with the library's proportions (see ai_lib.finfet), and:
      - a gate you can see the channel through (GateMat; pass gm to share one between transistors),
      - base=False leaves out the oxide base (for rows and blocks that stand on a shared one),
      - rails=False leaves out the short copper rails on the source and drain vias (the block wires them itself),
      - contact=False leaves out the gate via; gate_rail = length of the copper rail on it. The rail carries a
        Pulse inlay (.pulse; its axis is local y, and y = .rail_y0 .. .rail_y1 runs from the via outwards).
    Origin = centre of the oxide's top face. Returns Prop(.root .gm .fin .gate .dielectric .source .drain .base
    .gate_contact .pulse .m_gate .m_source .m_drain .m_fin .m_rail, .name)."""
    root = L._place(empty(name, c), loc, rot, scale)
    M = mats()
    gm = gm or GateMat(name + '_gate', frost=frost)
    base_o = None
    if base:
        mb = MB()
        bl_, bw_, br_ = FIN_L + 0.9, gw + 1.3, 0.22

        def bring(i, z):
            return (bl_ - 2 * i, bw_ - 2 * i, max(br_ - i, 0.02), z, M.ox)

        rings = [bring(0.03, -0.42), bring(0.0, -0.39), bring(0.0, -0.06)]
        rings += [bring(0.06 * (1 - math.cos(k * PI / 8)), -0.06 + 0.06 * math.sin(k * PI / 8)) for k in range(1, 5)]
        rings += [bring(0.2, 0.0), bring(0.222, -0.02), bring(0.244, 0.0)]
        L.slab(mb, rings, loc=(0, 0.15, 0), segs=10)
        L.sharpen(mb, 25)
        base_o = mb.obj(name + '_base', c, bevel=0.004, segs=2, parent=root, angle=25)
    mb = MB()
    add_fin(mb, -FIN_L / 2, FIN_L / 2, 0, M.si)
    fin = mb.obj(name + '_fin', c, bevel=0.012, segs=2, parent=root)
    sd = []
    for sgn, nm in ((-1, 'source'), (1, 'drain')):
        mb = MB()
        add_sd(mb, sgn * EPI_X, 0, M, via=True, rail=1 if rails else None)
        sd.append(mb.obj('%s_%s' % (name, nm), c, bevel=0.03, segs=3, parent=root))
    mb = MB()
    add_diel(mb, 0, 0, M)
    diel = mb.obj(name + '_dielectric', c, bevel=0.008, segs=2, parent=root)
    diel.visible_shadow = False
    mb = MB()
    add_gate(mb, 0, 0, gm, gw, bands)
    L.sharpen(mb, 30)
    gate = mb.obj(name + '_gate', c, bevel=0.022, segs=3, parent=root, angle=30)
    gc, pulse, y0, y1 = None, None, 0.0, 0.0
    gy = gw / 2 - 0.4
    if contact:
        pulse = Pulse(name + '_pulse', axis=1, width=0.55)
        mb = MB()
        mb.cyl(0.17, 0.36, (0, gy, GATE_H - 0.02), M.cu, segs=40)
        mb.cyl(0.25, 0.06, (0, gy, GATE_H - 0.005), gm.rim.mat, segs=40)
        yc = gy + gate_rail / 2 - 0.23
        mb.rbox((0.4, gate_rail, 0.2), (0, yc, GATE_H + 0.43), M.cu, 0.19, segs=10)
        mb.rbox((0.15, gate_rail - 0.2, 0.014), (0, yc, GATE_H + 0.534), pulse.mat, 0.07, segs=8)
        gc = mb.obj(name + '_gate_contact', c, bevel=0.025, segs=3, parent=root)
        y0, y1 = gy, yc + gate_rail / 2
    ft = L.Prop(root=root, gm=gm, base=base_o, fin=fin, gate=gate, dielectric=diel, source=sd[0], drain=sd[1],
                gate_contact=gc, pulse=pulse, rail_y0=y0, rail_y1=y1, fin_top=FIN_TOP, scale=scale, name=name, gw=gw)
    ft.m_fin = empty(name + '_m_fin', c, (-(GATE_L / 2 + EPI_X - EPI_L / 2) / 2, 0, FIN_TOP), parent=root)
    ft.m_gate = empty(name + '_m_gate', c, (0, 0, GATE_H), parent=root)
    ft.m_source = empty(name + '_m_source', c, (-EPI_X, 0, 2.05 if rails else 1.5), parent=root)
    ft.m_drain = empty(name + '_m_drain', c, (EPI_X, 0, 2.05 if rails else 1.5), parent=root)
    ft.m_rail = empty(name + '_m_rail', c, (0, y1, GATE_H + 0.55), parent=root)
    return ft


# ---------------------------------------------------------------- electrons

def bead_lanes(radius, near=-1):
    """Where electrons ride on the fin: (y, z, weight). `near` = sign of the flank that faces the camera."""
    out = [(-0.035, FIN_TOP + radius * 0.35, 1.2), (0.035, FIN_TOP + radius * 0.35, 1.0)]
    for z in (0.16, 0.36, 0.56, 0.76, 0.93):
        hw = FIN_W0 / 2 + (FIN_W1 - FIN_W0) / 2 * z / FIN_H
        out.append((near * (hw + radius * 0.45), z, 1.5))
        out.append((-near * (hw + radius * 0.45), z + 0.05, 0.5))
    return out


def _pick(rnd, lanes):
    tot = sum(w for _, _, w in lanes)
    r = rnd.random() * tot
    for y, z, w in lanes:
        r -= w
        if r <= 0:
            return y, z
    return lanes[-1][:2]


def stream(ft, c, f0, f1, open_fn, n=96, speed=0.03, radius=0.05, seed=5, fade=6, pile=0.27, near=-1, glow=None,
           warm=70):
    """The hero electrons of transistor `ft`: n small glowing beads on the fin's surface.
    While open_fn(frame) is true they run from under the source contact, through the channel under the gate, into
    the drain contact (`speed` = share of that path per frame). When it turns false, whatever is already past the
    gate's source edge keeps going and leaves through the drain, so the channel empties; the beads on the source
    side move up, crowd against the gate edge (the last `pile` of the path before it) and stay there jostling;
    nothing new comes out of the source. When it turns true again the crowd is let through and the stream follows.
    Baked on every frame f0..f1 that is needed (see need_from). Returns Prop(.objs .glow)."""
    rnd = random.Random(seed)
    g = glow or bead_mat(ft.name + '_electron')
    mb = MB()
    mb.sphere(radius, (0, 0, 0), g.mat, sub=2)
    proto = mb.obj(ft.name + '_e0', c, bevel=0, parent=ft.root, wn=False)
    proto.visible_shadow = False
    me = proto.data
    lanes = bead_lanes(radius, near)
    x0, x1 = -(EPI_X - 0.05), EPI_X - 0.05
    wall = (-GATE_L / 2 - 0.09 - x0) / (x1 - x0)          # just before the gate's source edge
    s = [(i + rnd.random() * 0.8) / n for i in range(n)]
    lane = [_pick(rnd, lanes) for _ in range(n)]
    lim = [wall - (pile if rnd.random() < 0.8 else wall - 0.05) * rnd.random() ** 1.4 for _ in range(n)]
    queued = 0
    wob = [(rnd.uniform(0.008, 0.022), rnd.uniform(0.5, 1.1), rnd.uniform(0, 6.28)) for _ in range(n)]
    size = [rnd.uniform(0.82, 1.15) for _ in range(n)]
    objs = []
    for i in range(n):
        o = proto if i == 0 else bpy.data.objects.new('%s_e%d' % (ft.name, i), me)
        if i:
            c.objects.link(o)
            o.parent = ft.root
            o.visible_shadow = False
        objs.append(o)

    def act(f):
        return smooth(sum(1.0 for k in range(f - fade + 1, f + 1) if open_fn(k)) / fade)

    for f in range(f0 - warm, f1 + 2):
        a = act(f)
        if a >= 1.0:
            queued = 0
        for i in range(n):
            si = s[i]
            if si < 0.0:
                ds = speed * a
            elif si < wall:
                ds = speed * a + (1 - a) * min(speed * 0.8, max(0.0, lim[i] - si))
            else:
                ds = speed
            si += ds
            wrapped = si >= 1.0
            if wrapped:
                si -= 1.0
                if a < 1.0:                                    # waits unseen inside the source until the gate opens,
                    queued += 1                                # in line, so the stream that follows is even
                    si = -queued / float(n)
            s[i] = si
            if f < f0 - 1 or not _wanted(f):
                continue
            o = objs[i]
            ly, lz = lane[i]
            am, wf, ph = wob[i]
            crowd = (1 - a) * (1.0 if 0 <= si < wall else 0.0)
            jx = crowd * 0.016 * math.sin(f * 1.7 * wf + ph * 3)
            o.location = (lerp(x0, x1, clamp(si)) + jx, ly + am * math.sin(f * wf + ph) * (1 + crowd),
                          lz + am * math.cos(f * wf * 0.8 + 2 * ph) * (1 + crowd))
            v = 0.0 if (si <= 0.0 or wrapped) else size[i] * min(1.0, smooth(si / 0.035), smooth((1 - si) / 0.035))
            o.scale = (v, v, v)
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('scale', frame=f)
    return L.Prop(objs=objs, glow=g)


def flow_beads(mb, mat, xa, xb, y, z=0.0, period=0.34, radius=0.045, rnd=None, near=-1, sub=1, lanes=None,
               slide=0.14):
    """Add one transistor's (or one fin stretch's) beads to mesh builder `mb`, for a Flow. xa and xb are the centres
    of the contacts at either end (each hides 0.31 either side of its centre): beads sit every `period` along x on
    the fin's lanes, from inside the first contact up to where a slide of period + `slide` still ends inside the
    second one."""
    rnd = rnd or random.Random(1)
    a0 = xa - EPI_L / 2 + radius + 0.02
    b0 = xb + EPI_L / 2 - radius - 0.02 - period - slide
    for ly, lz, w in (lanes or bead_lanes(radius, near)):
        if rnd.random() > min(1.0, w):
            continue
        x = a0 + rnd.random() * period
        while x <= b0:
            mb.sphere(radius * rnd.uniform(0.85, 1.12), (x + rnd.uniform(-0.04, 0.04), y + ly, z + lz), mat, sub=sub)
            x += period


class Flow:
    """A group of transistors' electrons as ONE object: the beads slide along +x (the object's local x) and jump
    back by one period on a half frame, unseen, so the stream is endless. Its material fades with the group's
    level. Build with flow_beads() into .mb, then .finish(), then .bake(on_fn, f0, f1)."""

    def __init__(self, name, c, parent=None, period=0.34, strength=1.35):
        self.name, self.c, self.parent, self.period = name, c, parent, period
        self.glow = bead_mat(name + '_mat', strength=strength, fade=True)
        self.glow.gain.default_value = 0.0
        self.mb = MB()
        self.obj = None
        self.objs = []                       # every object that slides (one, or several sets drawn as instances)

    def finish(self):
        self.obj = self.mb.obj(self.name, self.c, bevel=0, parent=self.parent, wn=False)
        self.obj.visible_shadow = False
        self.objs = [self.obj]
        return self.obj

    def bake(self, on_fn, f0, f1, speed=0.12, fade=5, phase=0.0):
        """on_fn(frame) -> bool. `speed` = units per frame along the fin (at most the `slide` given to
        flow_beads). The beads fade in as they start and fade out as they coast to a stop."""
        p = self.period

        def act(f):
            return smooth(sum(1.0 for k in range(f - fade + 1, f + 1) if on_fn(k)) / fade)

        def key(x, f):
            for o in self.objs:
                o.location.x = base + x
                o.keyframe_insert('location', index=0, frame=f)

        val = (phase % 1.0) * p
        base = self.obj.location.x
        for f in range(f0 - 1, f1 + 2):
            a = act(f)
            d = speed * act(f + 1)
            if _wanted(f) or _wanted(f + 1):
                key(val, f)
                if val + d >= p:
                    key(val + 0.49 * d, f + 0.49)
                    key(val + 0.51 * d - p, f + 0.51)
                self.glow.gain.default_value = a
                self.glow.gain.keyframe_insert('default_value', frame=f)
            val += d
            if val >= p:
                val -= p


def blink(seed, period=(14, 30), duty=0.5, fade=3, start_on=None):
    """fn(frame) -> 0..1: random eased on/off switching (a gate's level). period = (shortest, longest) stretch."""
    rnd = random.Random(seed)
    edges, f = [], -400
    on = (rnd.random() < duty) if start_on is None else start_on
    while f < 4000:
        span = rnd.randint(period[0], period[1])
        span = max(3, int(span * (2 * duty if on else 2 * (1 - duty))))
        edges.append((f, f + span, on))
        f += span
        on = not on

    def fn(fr):
        v = 0.0
        for a, b, o_ in edges:
            if o_ and a - fade <= fr <= b:
                v = max(v, min(ramp(fr, a - fade, a), 1 - ramp(fr, b - fade, b)))
        return smooth(v)
    return fn


# ---------------------------------------------------------------- fields

def _box_mesh(name, centres, sizes, mat_index, materials):
    import numpy as np
    cs, ss = np.asarray(centres, dtype=np.float32), np.asarray(sizes, dtype=np.float32)
    nb = len(cs)
    corners = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1],
                        [-1, 1, 1]], dtype=np.float32) * 0.5
    co = (cs[:, None, :] + corners[None, :, :] * ss[:, None, :]).reshape(-1, 3)
    quads = np.array([[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], dtype=np.int32)
    idx = (quads[None, :, :] + (np.arange(nb, dtype=np.int32) * 8)[:, None, None]).reshape(-1)
    nq = nb * len(quads)
    me = bpy.data.meshes.new(name)
    me.vertices.add(nb * 8)
    me.vertices.foreach_set('co', co.ravel())
    me.loops.add(nq * 4)
    me.loops.foreach_set('vertex_index', idx)
    me.polygons.add(nq)
    me.polygons.foreach_set('loop_start', np.arange(0, nq * 4, 4, dtype=np.int32))
    me.polygons.foreach_set('loop_total', np.full(nq, 4, dtype=np.int32))
    me.polygons.foreach_set('material_index', np.repeat(np.asarray(mat_index, dtype=np.int32), len(quads)))
    for m in materials:
        me.materials.append(m)
    me.update(calc_edges=True)
    return me


class Field(L.Prop):
    def local(self, ix, iy, z=None):
        return ((ix - (self.nx - 1) / 2) * self.px, (iy - (self.ny - 1) / 2) * self.py, GATE_H if z is None else z)

    def cell(self, ix, iy, z=None):
        bpy.context.view_layer.update()
        return self.root.matrix_world @ Vector(self.local(ix, iy, z))


def far_field(c, nx=90, ny=120, px=3.4, py=2.1, hole=None, lit=0.14, groups=6, seed=7, gw=1.5, loc=(0, 0, 0),
              rot=(0, 0, 0), name='far'):
    """A wide field of transistors as boxes (one mesh), with the library's proportions at this file's scale: fins
    along x every `py`, a gate every `px` on each fin, copper contacts between the gates, all on one oxide slab.
    hole = (ix0, ix1, iy0, iy1), inclusive: those cells are left empty for fin_array() to fill with real geometry.
    A share `lit` of the gates is spread over `groups` Glows (.glows, gains start at 0).
    Origin = field centre, fins stand on z = 0. .root .obj .glows .nx .ny .px .py .hole .gw, .local / .cell."""
    import numpy as np
    rnd = np.random.default_rng(seed)
    root = L._place(empty(name, c), loc, rot)
    M = mats()
    plain = L.Glow(name + '_gate', strength=1.1, off=(0.80, 0.795, 0.78), rough=0.3, halo=False)
    plain.gain.default_value = 0.0
    glows = [L.Glow('%s_gate_g%d' % (name, i), strength=1.1, off=(0.80, 0.795, 0.78), rough=0.3) for i in range(groups)]
    for g in glows:
        g.gain.default_value = 0.0
    xs = (np.arange(nx) - (nx - 1) / 2) * px
    ys = (np.arange(ny) - (ny - 1) / 2) * py
    bx = (np.arange(nx + 1) - nx / 2) * px
    Lx, Ly = nx * px, ny * py
    h = hole or (1, 0, 1, 0)
    cs, ss, mi = [[[0, 0, -0.17]]], [[[Lx + 2.4, Ly + 2.4, 0.3]]], [[0]]
    fins_c, fins_s = [], []
    for iy in range(ny):
        if hole and h[2] <= iy <= h[3]:
            xa, xb = bx[h[0]], bx[h[1] + 1]
            for a, b in ((-Lx / 2, xa), (xb, Lx / 2)):
                if b - a > 1e-6:
                    fins_c.append(((a + b) / 2, ys[iy], FIN_H / 2 - 0.01))
                    fins_s.append((b - a, FIN_W0 * 0.85, FIN_H))
        else:
            fins_c.append((0, ys[iy], FIN_H / 2 - 0.01))
            fins_s.append((Lx, FIN_W0 * 0.85, FIN_H))
    cs.append(fins_c)
    ss.append(fins_s)
    mi.append([1] * len(fins_c))
    gx, gy = np.meshgrid(np.arange(nx), np.arange(ny), indexing='ij')
    gx, gy = gx.ravel(), gy.ravel()
    keep = ~((gx >= h[0]) & (gx <= h[1]) & (gy >= h[2]) & (gy <= h[3]))
    gx, gy = gx[keep], gy[keep]
    ng_ = len(gx)
    cs.append(np.stack([xs[gx], ys[gy], np.full(ng_, GATE_H / 2 - 0.01)], axis=1))
    ss.append(np.tile([GATE_L, gw, GATE_H], (ng_, 1)))
    gi = np.full(ng_, 3)
    pick = rnd.random(ng_) < lit
    gi[pick] = 4 + rnd.integers(0, groups, int(pick.sum()))
    mi.append(gi)
    kx, ky = np.meshgrid(np.arange(nx + 1), np.arange(ny), indexing='ij')
    kx, ky = kx.ravel(), ky.ravel()
    keep = ~((kx >= h[0]) & (kx <= h[1] + 1) & (ky >= h[2]) & (ky <= h[3]))
    kx, ky = kx[keep], ky[keep]
    nk = len(kx)
    cs.append(np.stack([bx[kx], ys[ky], np.full(nk, 0.72)], axis=1))
    ss.append(np.tile([0.5, 1.0, 1.46], (nk, 1)))
    mi.append(np.full(nk, 2))
    me = _box_mesh(name, np.concatenate(cs), np.concatenate(ss), np.concatenate(mi),
                   [M.ox, M.si, M.cu2, plain.mat] + [g.mat for g in glows])
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    o.parent = root
    return Field(root=root, obj=o, glows=glows, nx=nx, ny=ny, px=px, py=py, hole=hole, gw=gw, size=(Lx, Ly))


def _points(c, name, pts, parent):
    """An object of bare vertices that draws its child at every one of them."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in pts], [], [])
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    o.parent = parent
    o.instance_type = 'VERTS'
    return o


def fin_array(c, far, group_of, groups=4, frost=0.6, period=0.34, bead=0.058, name='arr', near=-1, flows=True,
              variants=3, band_w=0.14):
    """The real geometry that fills far.hole: continuous silicon fins, a source/drain crystal with its copper cap
    between every two gates, a see-through gate saddle with its dielectric skin on every cell. group_of(ix, iy) ->
    0..groups-1 says which GateMat (and which Flow of electrons) a cell belongs to, so each group can be switched
    on its own. One contact, one skin, one gate per group and `variants` sets of electrons per group are built and
    drawn at every cell (instances), so a thousand cells cost no more to build than one.
    Returns Prop(.gms [GateMat] .flows [Flow] .fins .contacts .gates [objects])."""
    M = mats()
    ix0, ix1, iy0, iy1 = far.hole
    px, gw = far.px, far.gw
    bx = lambda i: (i - far.nx / 2) * px            # noqa: E731  contact (cell boundary) positions
    rows = [(iy, far.local(0, iy)[1]) for iy in range(iy0, iy1 + 1)]
    gms = [GateMat('%s_gate%d' % (name, g), frost=frost) for g in range(groups)]
    mb = MB()
    for iy, y in rows:
        add_fin(mb, bx(ix0), bx(ix1 + 1), y, M.si)
    fins = mb.obj(name + '_fins', c, bevel=0.012, segs=2, parent=far.root)
    mb = MB()
    add_sd(mb, 0.0, 0.0, M, via=False, cu=M.cu2)
    contacts = mb.obj(name + '_contacts', c, bevel=0.03, segs=2,
                      parent=_points(c, name + '_contacts_at', [(bx(i), y, 0) for iy, y in rows
                                                                for i in range(ix0, ix1 + 2)], far.root))
    cells = [(ix, iy) + tuple(far.local(ix, iy)[:2]) for iy, y in rows for ix in range(ix0, ix1 + 1)]
    mb = MB()
    add_diel(mb, 0.0, 0.0, M)
    diel = mb.obj(name + '_diel', c, bevel=0.008, segs=2,
                  parent=_points(c, name + '_diel_at', [(x, y, 0) for ix, iy, x, y in cells], far.root))
    diel.visible_shadow = False
    gates, fl = [], []
    rnd = random.Random(11)
    for g in range(groups):
        mine = [(x, y, 0) for ix, iy, x, y in cells if group_of(ix, iy) == g]
        mb = MB()
        add_gate(mb, 0.0, 0.0, gms[g], gw, band_w=band_w)
        L.sharpen(mb, 30)
        gates.append(mb.obj('%s_gates%d' % (name, g), c, bevel=0.022, segs=2, angle=30,
                            parent=_points(c, '%s_gates%d_at' % (name, g), mine, far.root)))
        if flows:
            f_ = Flow('%s_flow%d' % (name, g), c, parent=None, period=period)
            for v in range(variants):
                mb = MB()
                flow_beads(mb, f_.glow.mat, -px / 2, px / 2, 0.0, period=period, radius=bead, rnd=rnd, near=near)
                o = mb.obj('%s_flow%d_%d' % (name, g, v), c, bevel=0, wn=False,
                           parent=_points(c, '%s_flow%d_%d_at' % (name, g, v), mine[v::variants], far.root))
                o.visible_shadow = False
                f_.objs.append(o)
            f_.obj = f_.objs[0]
            fl.append(f_)
    return L.Prop(gms=gms, flows=fl, fins=fins, contacts=contacts, gates=gates, diel=diel)


# ---------------------------------------------------------------- a virus, for scale

def virus(c, loc=(0, 0, 0), R=2.4, seed=2, spikes=54, name='virus'):
    """One virus particle: a frosted, slightly lumpy pale sphere of radius R covered in stubby club-headed spikes.
    Origin = its centre. Returns Prop(.root .body .spikes .m_top (empty on its crown) .R)."""
    from mathutils import noise as mnoise
    rnd = random.Random(seed)
    root = empty(name, c, loc)
    m_body = pbr(name + '_body', (0.80, 0.815, 0.84, 1), rough=0.52, Subsurface_Weight=0.8,
                 Subsurface_Radius=(0.7, 0.7, 0.8), Subsurface_Scale=0.35 * R, Coat_Weight=0.45, Coat_Roughness=0.5)
    m_spk = pbr(name + '_spike', (0.66, 0.72, 0.82, 1), rough=0.42, Subsurface_Weight=0.6,
                Subsurface_Radius=(0.6, 0.6, 0.8), Subsurface_Scale=0.12 * R, Coat_Weight=0.5, Coat_Roughness=0.3)
    mb = MB()
    mb.sphere(R, (0, 0, 0), m_body, sub=5)
    for v in mb.bm.verts:
        d = v.co.normalized()
        k = 1.0 + 0.03 * mnoise.noise(d * 2.2 + Vector((seed, 0, 0))) + 0.012 * mnoise.noise(d * 7.0)
        v.co = d * (R * k)
    body = mb.obj(name + '_body', c, bevel=0, parent=root, wn=False)
    mb = MB()
    ga = PI * (3 - math.sqrt(5))
    for i in range(spikes):
        zz = 1 - 2 * (i + 0.5) / spikes
        rr = math.sqrt(max(0.0, 1 - zz * zz))
        d = Vector((rr * math.cos(i * ga), rr * math.sin(i * ga), zz))
        d = (d + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.09).normalized()
        e = d.to_track_quat('Z', 'Y').to_euler()
        hs = rnd.uniform(0.85, 1.12)
        mb.cyl(0.05 * R, 0.2 * R * hs, d * (R * 0.96), m_spk, segs=14, rot=e, r2=0.036 * R)
        mb.sphere(0.105 * R * hs, d * (R * (0.96 + 0.2 * hs) + 0.04 * R), m_spk, sub=2, scale=(1, 1, 0.7), rot=e)
    sp = mb.obj(name + '_spikes', c, bevel=0, parent=root, wn=False)
    top = empty(name + '_m_top', c, (0, 0, R * 1.2), parent=root)
    return L.Prop(root=root, body=body, spikes=sp, m_top=top, R=R)


# ---------------------------------------------------------------- letters that fall and break

def letters(c, body, size, mat, parent=None, loc=(0, 0, 0), font=L.FONT_SANS, extrude=0.0, name='ltr'):
    """One text object per visible character of `body`, laid out along +x from `loc` (the left end of the line;
    each object's origin is the centre of its character). obj['i'] = its index in `body`."""
    out = []
    for i, ch in enumerate(body):
        if ch == ' ':
            continue
        x = L.text_width(body[:i], size, font)
        w = L.text_width(ch, size, font)
        o = L.text('%s_%02d' % (name, i), ch, size, c, mat, loc=(loc[0] + x + w / 2, loc[1], loc[2]), font=font,
                   align='CENTER', parent=parent, extrude=extrude)
        o['i'], o['w'] = i, w
        out.append(o)
    return out


def shards(o, c, mat, nx=3, ny=3, seed=1, thick=0.03, child=False):
    """Cut a (flat) text object into irregular pieces: returns a list of mesh objects that together make up the
    letter exactly, each with its origin at its own centre, children of the same parent, placed where the letter is."""
    rnd = random.Random(seed)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ext = o.data.extrude
    o.data.extrude = 0.0
    dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.data.extrude = ext
    if not me.polygons:
        return []
    xs, ys = [v.co.x for v in me.vertices], [v.co.y for v in me.vertices]
    x0, x1, y0, y1 = min(xs) - 1e-3, max(xs) + 1e-3, min(ys) - 1e-3, max(ys) + 1e-3
    xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
    vx = [(x0 - 1, 0.0)] + [(x0 + (x1 - x0) * (i + rnd.uniform(-0.2, 0.2)) / nx, rnd.uniform(-0.35, 0.35))
                             for i in range(1, nx)] + [(x1 + 1, 0.0)]
    hy = [(y0 - 1, 0.0)] + [(y0 + (y1 - y0) * (j + rnd.uniform(-0.2, 0.2)) / ny, rnd.uniform(-0.35, 0.35))
                             for j in range(1, ny)] + [(y1 + 1, 0.0)]
    out = []
    for i in range(nx):
        for j in range(ny):
            bm = bmesh.new()
            bm.from_mesh(me)
            planes = [((vx[i][0], yc, 0), (math.cos(vx[i][1]), math.sin(vx[i][1]), 0), True),
                      ((vx[i + 1][0], yc, 0), (math.cos(vx[i + 1][1]), math.sin(vx[i + 1][1]), 0), False),
                      ((xc, hy[j][0], 0), (math.sin(hy[j][1]), math.cos(hy[j][1]), 0), True),
                      ((xc, hy[j + 1][0], 0), (math.sin(hy[j + 1][1]), math.cos(hy[j + 1][1]), 0), False)]
            for co, no, keep_pos in planes:
                if not bm.faces:
                    break
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=co,
                                       plane_no=no, clear_inner=keep_pos, clear_outer=not keep_pos)
            if not bm.faces:
                bm.free()
                continue
            cen = Vector((0, 0, 0))
            for v in bm.verts:
                cen += v.co
            cen /= len(bm.verts)
            for v in bm.verts:
                v.co -= cen
            m2 = bpy.data.meshes.new(o.name + '_sh')
            bm.to_mesh(m2)
            bm.free()
            m2.materials.append(mat)
            so = bpy.data.objects.new('%s_sh%d%d' % (o.name, i, j), m2)
            c.objects.link(so)
            if child:                                   # rides on the letter (hide the letter with hide_render)
                so.parent = o
                so.location = cen
            else:
                so.parent = o.parent
                so.matrix_basis = o.matrix_basis @ Matrix.Translation(cen)
            so['home'] = tuple(so.location)
            sd = so.modifiers.new('Solid', 'SOLIDIFY')
            sd.thickness, sd.offset = thick, 0.0
            out.append(so)
    bpy.data.meshes.remove(me)
    return out


# ---------------------------------------------------------------- the inside of the phone

def phone_board(c, loc=(0, 0, 0), name='board'):
    """What is behind the phone's glass, lying flat: a white logic board with one bare processor die on its
    substrate in the middle (the centre of the die's top face is at .die), memory beside it, shield cans, rows of
    tiny capacitors, a flex connector. Origin = centre of the board's top face. About 14 x 22."""
    root = empty(name, c, loc)
    m_pcb = L.pcb(name + '_pcb', scale=0.55, lines=14.0)
    m_gold = L.gold(name + '_gold')
    m_die = L.die_mat(name + '_die', scale=1.6)
    m_sub = L.satin(name + '_substrate', (0.60, 0.67, 0.63, 1))
    m_al = L.aluminium(name + '_can', axis=(1, 0, 0))
    m_dark = pbr(name + '_dark', (0.05, 0.052, 0.06, 1), rough=0.42)
    m_cap = pbr(name + '_mlcc', (0.56, 0.45, 0.33, 1), rough=0.5)
    m_tin = pbr(name + '_tin', (0.84, 0.84, 0.82, 1), rough=0.32, metal=1.0)
    m_si = L.silicon(name + '_under', (0.40, 0.47, 0.57, 1), rough=0.22)
    rnd = random.Random(4)
    mb = MB()
    mb.rbox((14.0, 22.0, 0.3), (0, 0, -0.15), m_pcb, 0.6)
    board = mb.obj(name + '_pcb', c, bevel=0.01, segs=2, parent=root)
    mb = MB()
    mb.rbox((4.4, 4.4, 0.14), (0, 0, 0.07), m_sub, 0.12)                    # the processor's substrate
    mb.box((2.9, 2.9, 0.05), (0, 0, 0.165), m_si)                           # underfill edge
    mb.box((2.6, 2.6, 0.16), (0, 0, 0.22), m_die)                           # the bare die
    for sx in (-1, 1):
        for i in range(9):
            for sy in (-1, 1):
                L._mlcc(mb, sx * 1.9, sy * (0.2 + i * 0.2), 0.14, m_cap, m_tin, True, 1.6)
    for i in range(16):
        for sy in (-1, 1):
            L._mlcc(mb, -1.5 + i * 0.2, sy * 1.92, 0.14, m_cap, m_tin, False, 1.6)
    for (x, y, w, h) in ((-4.4, 3.6, 3.2, 2.4), (4.3, -4.4, 3.4, 3.0), (-4.2, -6.2, 3.8, 2.2), (4.2, 5.4, 3.6, 4.2)):
        mb.rbox((w, h, 0.34), (x, y, 0.17), m_al, 0.16)                     # shield cans
        mb.rbox((w - 0.3, h - 0.3, 0.02), (x, y, 0.35), m_al, 0.1)
    for (x, y, w, h) in ((4.0, 0.2, 2.2, 3.0), (-4.3, -1.2, 2.4, 2.4), (0.3, 5.6, 2.6, 1.8), (0.0, -5.4, 2.0, 2.0)):
        mb.rbox((w, h, 0.2), (x, y, 0.1), m_dark, 0.06)                     # memory and small chips
        for i in range(int(w / 0.22)):
            for sy in (-1, 1):
                mb.box((0.1, 0.12, 0.03), (x - w / 2 + 0.16 + i * 0.22, y + sy * (h / 2 + 0.05), 0.015), m_tin)
    for _ in range(150):
        x, y = rnd.uniform(-6.4, 6.4), rnd.uniform(-10.4, 10.4)
        if abs(x) < 2.6 and abs(y) < 2.6:
            continue
        L._mlcc(mb, x, y, 0.0, m_cap, m_tin, rnd.random() < 0.5, 2.0)
    mb.rbox((5.0, 0.9, 0.26), (0, 9.4, 0.13), m_dark, 0.1)                  # flex connector
    for i in range(22):
        mb.box((0.1, 0.3, 0.02), (-2.3 + i * 0.22, 8.8, 0.01), m_gold)
    parts = mb.obj(name + '_parts', c, bevel=0.012, segs=2, parent=root)
    die = empty(name + '_die', c, (0, 0, 0.3), parent=root)
    return L.Prop(root=root, board=board, parts=parts, die=die)


# ---------------------------------------------------------------- 28 transistors wired into one block

BCX, BRY, BNC, BNR = 5.4, 3.0, 4, 7           # column pitch (along the fins), row pitch, columns, rows: 28 switches
BPX, BPY = 30.0, 26.0                          # pitch of blocks in an array
EXT = BPX / 2                                  # the through tracks reach this far either side of the centre
Z1, Z2, WW, WT = 2.25, 2.85, 0.34, 0.16        # metal 1 and metal 2 heights (centres), wire width and thickness
BXS = [(c_ - (BNC - 1) / 2) * BCX for c_ in range(BNC)]
BYS = [(r_ - (BNR - 1) / 2) * BRY for r_ in range(BNR)]


def track_y(t):
    return BYS[t] + BRY / 2


def block_net():
    """The block's wiring, the way a real cell is routed: metal 1 runs across the fins (along y) and ties the
    gates, sources and drains of neighbouring rows together; metal 2 runs along the fins (along x) on six tracks
    between the rows. Returns (m1, m2, v1, v2):
      m1 = [(x, ya, yb, kind 'g'|'s'|'d'|'j', column)]       v1 = [(x, y, z0)] vias from a transistor up to metal 1
      m2 = [(name, track, xa, xb, [via x, ...])]              v2 = [(x, y)] vias from metal 1 up to metal 2
    Tracks 2 and 4 bring two inputs in from the left ('B', 'A'), track 3 takes the result out to the right ('SUM');
    a metal 1 jog at the left edge joins them to the block before."""
    m1, v1, v2 = [], [], []
    for c_, xc in enumerate(BXS):
        for ra, rb in ((0, 1), (2, 3), (4, 5)):
            m1.append((xc, BYS[ra] - 0.3, BYS[rb] + 0.3, 'g', c_))
        m1.append((xc, BYS[6] - 0.3, BYS[6] + 0.95, 'g', c_))
        m1.append((xc - EPI_X, BYS[0] - 0.95, BYS[0] + 0.3, 's', c_))
        for ra, rb in ((1, 2), (3, 4), (5, 6)):
            m1.append((xc - EPI_X, BYS[ra] - 0.3, BYS[rb] + 0.3, 's', c_))
        for ra, rb in (((0, 1), (2, 4), (5, 6)) if c_ % 2 == 0 else ((0, 2), (3, 4), (5, 6))):
            m1.append((xc + EPI_X, BYS[ra] - 0.3, BYS[rb] + 0.3, 'd', c_))
        for y in BYS:
            v1 += [(xc, y, GATE_H - 0.02), (xc - EPI_X, y, 1.44), (xc + EPI_X, y, 1.44)]
    m1.append((-EXT + 0.4, track_y(2) - 0.3, track_y(4) + 0.3, 'j', 0))
    S, D = -EPI_X, EPI_X
    m2 = [('i0', 0, BXS[0], BXS[1], [BXS[0], BXS[1]]), ('i1', 0, BXS[2], BXS[3], [BXS[2], BXS[3]]),
          ('rail1', 1, BXS[0] + S, BXS[3] + S, [x + S for x in BXS]),
          ('B', 2, -EXT, BXS[1], [-EXT + 0.4, BXS[0], BXS[1]]), ('i2', 2, BXS[2] + D, BXS[3], [BXS[2] + D, BXS[3]]),
          ('i3', 3, BXS[0] + D, BXS[2] + D, [BXS[0] + D, BXS[1] + D, BXS[2] + D]),
          ('SUM', 3, BXS[3] + D, EXT, [BXS[3] + D]), ('J', 3, -EXT, -EXT + 0.8, [-EXT + 0.4]),
          ('A', 4, -EXT, BXS[1], [-EXT + 0.4, BXS[0], BXS[1]]), ('i4', 4, BXS[2], BXS[3], [BXS[2], BXS[3]]),
          ('rail5', 5, BXS[0] + S, BXS[3] + S, [x + S for x in BXS])]
    for name, t, xa, xb, vx in m2:
        v2 += [(x, track_y(t)) for x in vx]
    return m1, m2, v1, v2


def _grow(o, axis, at, dur):
    """Scale 0 -> 1 along one axis from frame `at` over `dur` frames (eased); nothing of it shows before `at`."""
    for f in range(int(at) - 1, int(at + dur) + 2):
        if f <= at:
            s = [1e-4, 1e-4, 1e-4]
        else:
            s = [1.0, 1.0, 1.0]
            s[axis] = max(1e-4, smooth((f - at) / float(dur)))
        o.scale = s
        o.keyframe_insert('scale', frame=f)


def block(c, parent=None, grow=None, groups=4, name='blk', strips=True):
    """28 transistors (7 rows x 4 columns, fins along x) on one oxide plate, wired on two metal levels with a via
    down to every gate, source and drain. Origin = centre of the plate's top face.
    grow = first frame of the wiring growing in (vias rise, metal 1 runs out across the rows, metal 2 along the
    fins, the inputs and the output last; done about 58 frames later); None = already wired.
    Returns Prop(.root .gms [GateMat per group] .flows [Flow per group] .group(col, row) .strips {m2 name: Pulse}
    .m1_strip [Pulse per column] .wires {m2 name: object}); every transistor is in a group (0..groups-1)."""
    root = empty(name, c, parent=parent)
    M = mats()
    m1, m2, v1, v2 = block_net()
    rnd = random.Random(21)

    def group(col, row):
        return (col * 3 + row) % groups

    mb = MB()
    L.slab(mb, [(2 * EXT - 1.2 - 2 * i, BNR * BRY + 2.4 - 2 * i, max(0.3 - i, 0.02), z, M.ox)
                for i, z in ((0.03, -0.42), (0.0, -0.39), (0.0, -0.06), (0.03, -0.02), (0.06, 0.0), (0.26, 0.0),
                             (0.282, -0.02), (0.304, 0.0))], segs=10)
    L.sharpen(mb, 25)
    mb.obj(name + '_plate', c, bevel=0.004, segs=2, parent=root, angle=25)
    mb, mbs, mbd = MB(), MB(), MB()
    for xc in BXS:
        for y in BYS:
            add_fin(mb, xc - FIN_L / 2, xc + FIN_L / 2, y, M.si)
            add_sd(mbs, xc - EPI_X, y, M, via=False)
            add_sd(mbs, xc + EPI_X, y, M, via=False)
            add_diel(mbd, xc, y, M)
    mb.obj(name + '_fins', c, bevel=0.012, segs=2, parent=root)
    mbs.obj(name + '_sd', c, bevel=0.03, segs=2, parent=root)
    mbd.obj(name + '_diel', c, bevel=0.008, segs=2, parent=root).visible_shadow = False
    gms = [GateMat('%s_gate%d' % (name, g)) for g in range(groups)]
    flows = []
    for g in range(groups):
        mb = MB()
        fl = Flow('%s_flow%d' % (name, g), c, parent=root)
        for ci, xc in enumerate(BXS):
            for ri, y in enumerate(BYS):
                if group(ci, ri) == g:
                    add_gate(mb, xc, y, gms[g])
                    flow_beads(fl.mb, fl.glow.mat, xc - EPI_X, xc + EPI_X, y, radius=0.055, rnd=rnd)
        L.sharpen(mb, 30)
        mb.obj('%s_gates%d' % (name, g), c, bevel=0.022, segs=2, parent=root, angle=30)
        fl.finish()
        flows.append(fl)
    mb = MB()                                               # vias from the transistors up to metal 1
    for x, y, z0 in v1:
        mb.cyl(0.15, Z1 - WT / 2 - z0 + 0.02, (x, y, z0 - 1.4), M.cu2, segs=24)
    va = mb.obj(name + '_vias1', c, bevel=0.012, segs=2, parent=root, loc=(0, 0, 1.4))
    mb = MB()
    for x, y in v2:
        mb.cyl(0.13, Z2 - Z1, (x, y, 0.0), M.cu2, segs=24)
    vb = mb.obj(name + '_vias2', c, bevel=0.01, segs=2, parent=root, loc=(0, 0, Z1))
    IDLE = (0.86, 0.60, 0.46)                               # an idle inlay is the copper's own colour, a shade lighter
    m1_strip = [Pulse('%s_m1s%d' % (name, i), axis=1, width=0.1, off=IDLE, halo=False) for i in range(BNC)]
    strips, wires, m1o = {}, {}, []
    for i, (x, ya, yb, kind, col) in enumerate(m1):
        ln = yb - ya
        mb = MB()
        mb.rbox((WW, ln, WT), (0, ln / 2, 0), M.cu2, WW / 2 - 0.01, segs=6)
        mb.rbox((0.12, ln - 0.24, 0.012), (0, ln / 2, WT / 2 + 0.004), m1_strip[col].mat, 0.055, segs=5)
        m1o.append(mb.obj('%s_m1_%02d' % (name, i), c, bevel=0.02, segs=2, parent=root, loc=(x, ya, Z1)))
    for name2, t, xa, xb, vx in m2:
        ln = xb - xa
        ps = Pulse('%s_m2s_%s' % (name, name2), axis=0, width=0.1, off=IDLE, halo=False)
        mb = MB()
        mb.rbox((ln, WW + 0.06, WT), (ln / 2, 0, 0), M.cu2, WW / 2, segs=6)
        mb.rbox((ln - 0.24, 0.14, 0.012), (ln / 2, 0, WT / 2 + 0.004), ps.mat, 0.065, segs=5)
        wires[name2] = mb.obj('%s_m2_%s' % (name, name2), c, bevel=0.02, segs=2, parent=root, loc=(xa, track_y(t), Z2))
        strips[name2] = ps
    if grow is not None:
        _grow(va, 2, grow, 10)
        for i, o in enumerate(m1o):
            _grow(o, 1, grow + 7 + m1[i][4] * 2.5 + (i % 11) * 1.1, 11)
        _grow(vb, 2, grow + 27, 8)
        for k, nm in enumerate(['rail1', 'rail5', 'i0', 'i3', 'i1', 'i4', 'i2', 'J']):
            _grow(wires[nm], 0, grow + 29 + k * 2.2, 13)
        for nm in ('A', 'B', 'SUM'):
            _grow(wires[nm], 0, grow + 43, 14)
    return L.Prop(root=root, gms=gms, flows=flows, group=group, strips=strips, m1_strip=m1_strip, wires=wires,
                  m1=m1o, name=name)


def run_mat(name, ref, period=9.0, duty=0.16, strength=1.25, off=(0.62, 0.50, 0.45)):
    """The far wires' inlay: short orange pulses that run along x of the object `ref` (an empty), a different
    phase on every track. Returns (Glow, time socket): bake the socket (the pulses move one period per unit)."""
    g = L.Glow(name, L.ORANGE, strength=strength, off=off)
    m = g.mat
    n, l = m.node_tree.nodes, m.node_tree.links
    tc = n.new('ShaderNodeTexCoord')
    tc.object = ref
    sp = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sp.inputs[0])
    tm = n.new('ShaderNodeValue')
    row = L._math(n, l, 'FLOOR', L._math(n, l, 'MULTIPLY', sp.outputs['Y'], 1.0 / BRY))
    ph = L._math(n, l, 'FRACT', L._math(n, l, 'MULTIPLY', row, 0.618))
    v = L._math(n, l, 'FRACT', L._math(n, l, 'SUBTRACT', L._math(n, l, 'ADD', L._math(n, l, 'MULTIPLY', sp.outputs['X'],
                                                                                     1.0 / period), ph), tm.outputs[0]))
    mask = L._math(n, l, 'LESS_THAN', v, duty)
    k = L._math(n, l, 'MULTIPLY', g.gain, mask)
    mu = g.bsdf.inputs['Emission Strength'].links[0].from_node
    l.new(k, mu.inputs[0])
    for nd in n:
        if nd.bl_idname == 'ShaderNodeClamp':
            l.new(k, nd.inputs['Value'])
    return g, tm.outputs[0]


def lod_block(c, run, glows, name='lod', seed=3):
    """The block again as plain boxes in ONE mesh (for an array of hundreds of them): plate, fins, gates (a share of
    them in the Glows `glows`), contacts, both metal levels, and the running-pulse inlay `run` (a material) on the
    metal 2 tracks. Returns the object."""
    M = mats()
    rnd = random.Random(seed)
    m1, m2, v1, v2 = block_net()
    off = L.Glow(name + '_gate', strength=1.0, off=(0.86, 0.857, 0.845), rough=0.3, halo=False)
    off.gain.default_value = 0.0
    cs, ss, mi = [(0, 0, -0.21)], [(2 * EXT - 1.2, BNR * BRY + 2.4, 0.42)], [0]
    for xc in BXS:
        for y in BYS:
            cs += [(xc, y, FIN_H / 2), (xc, y, GATE_H / 2), (xc - EPI_X, y, 0.72), (xc + EPI_X, y, 0.72)]
            ss += [(FIN_L, FIN_W0, FIN_H), (GATE_L, GATE_W, GATE_H), (0.5, 1.0, 1.46), (0.5, 1.0, 1.46)]
            mi += [1, 5 + rnd.randrange(len(glows)), 2, 2]
    for x, ya, yb, kind, col in m1:
        cs.append((x, (ya + yb) / 2, Z1 - 0.3))
        ss.append((WW, yb - ya, WT + 0.6))
        mi.append(2)
    for nm, t, xa, xb, vx in m2:
        cs.append(((xa + xb) / 2, track_y(t), Z2 - 0.1))
        ss.append((xb - xa, WW + 0.06, WT + 0.2))
        mi.append(2)
        cs.append(((xa + xb) / 2, track_y(t), Z2 + WT / 2 + 0.01))
        ss.append((xb - xa, 0.2, 0.03))
        mi.append(4)
    me = _box_mesh(name, cs, ss, mi, [M.ox, M.si, M.cu2, off.mat, run] + [g.mat for g in glows])
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    return o


def instance_on_points(c, child, points, parent=None, name='inst'):
    """Draw `child` at every point (x, y, z): one object with a vertex per point that instances its child."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in points], [], [])
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    if parent:
        o.parent = parent
    o.instance_type = 'VERTS'
    child.parent = o
    child.location = (0, 0, 0)
    return o
