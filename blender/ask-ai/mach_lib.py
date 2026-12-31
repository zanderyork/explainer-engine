"""mach_lib: shared pieces of builder "mach"'s shots (send, chip, parallel, heat, stream, wrong, payoff).

Everything here sits on top of ai_lib (the look, the phone, the GPU module, the rack, the transistor field) and adds
only what those shots need and the library does not have:

  Phone shots (send, stream, wrong, payoff)
    screen_pt(ph, x, y, z=0)          world point of a screen coordinate
    screen_cam(ph, x, y, dist, yaw, pitch)  -> (pos, look) for a camera looking at screen point (x, y)
    tokens(ph, parts, ...)            an answer laid out as token pieces: each piece its own text object with its own
                                      Glow (orange flash, ink at rest) and a soft tile behind it that shows the joins
    land(piece, at)                   make one piece arrive on a frame: it appears in place, flashes orange, goes ink
    cross(ph, x, y, size)             a red cross on the screen (the wrong answer)

  The machine (send, chip, parallel, heat)
    clone(prop)                       a linked copy of a library Prop (shared meshes and materials)
    sled(c, ...)                      a rack sled as a drawer: two rows of four GPU modules on a white baseboard, the
                                      library's sled front on its face, a status light per module
    hero_rack(c, loc, rot, open=3)    the library's rack rebuilt with one slot open, so a sled can slide out of it
    data_hall(c, ...)                 two rows of white racks, cable trays overhead, a polished pale floor
    pulse(c, path_fn, f0, f1)         the question as an orange pulse of light running along a path
    die_blocks(c, gpu, ...)           the die's surface as thousands of identical small blocks that fire orange
    cold_plate(c, ...)                a liquid-cooling cold plate with two coolant tubes
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
from ai_lib import MB, PI, Vector, bake, bake_sock, clamp, ease, lerp, ramp, smooth  # noqa: E402

import bpy  # noqa: E402
from mathutils import Euler, Matrix  # noqa: E402,F401

RED_HEX = '#E5372B'
RED = L.col(RED_HEX)
SCREEN_WHITE = 1.22          # the library phone's screen emission strength
# Layout (owner, after the first post): captions sit at y 280..440, the stage is y 440..1300. Every shot passes
# sh.setup(top=TOP) so the compositor pulls the top 440 px to PAPER (clean from y 530), and aims with RISE so the
# look point sits at the middle of that stage (y 870).
TOP = (0.724, 0.771)
RISE = 90


# ================================================================ phone helpers

def screen_pt(ph, x, y, z=0.0):
    """World point of screen coordinate (x right, y up, z out of the glass)."""
    bpy.context.view_layer.update()
    return ph.screen.matrix_world @ Vector((x, y, z))


def screen_cam(ph, x, y, dist, yaw=0.0, pitch=0.0):
    """(pos, look): a camera `dist` away from screen point (x, y), turned `yaw` degrees to the right of the screen's
    normal and `pitch` degrees above it."""
    bpy.context.view_layer.update()
    mw = ph.screen.matrix_world
    look = mw @ Vector((x, y, 0))
    r = mw.to_3x3().normalized()
    ya, pa = math.radians(yaw), math.radians(pitch)
    d = Vector((math.sin(ya) * math.cos(pa), math.sin(pa), math.cos(ya) * math.cos(pa)))
    return look + (r @ d) * dist, look


class Piece:
    def __init__(self, **kw):
        self.__dict__.update(kw)


def _tile_mat(name, color):
    m = L.screen_mat(name, color, SCREEN_WHITE)
    return m, m.node_tree.nodes['Principled BSDF'].inputs['Emission Color']


TILE_IDLE = (0.80, 0.815, 0.86)       # the faint tile that stays behind every piece (shows the joins)
TILE_HOT = (1.0, 0.50, 0.22)            # the tile on the frames the piece lands


def tokens(ph, parts, x0=None, y0=1.0, size=0.30, max_w=None, line=1.56, name='tok', tile_idle=TILE_IDLE,
           color=L.ORANGE):
    """Lay `parts` out as flowing text on the phone screen, one object per token piece (each keeps its own leading
    space, so "Sun" + "light" join into a word and " sc" + "atters" too). Behind every piece sits a soft rounded
    tile with a hairline gap to its neighbours, so the joins stay visible. Returns [Piece(text, glow, tile,
    tile_col, x, y, w, cx)] with x = left edge, cx = centre, y = line centre (screen units). Nothing is visible until
    land(piece, frame)."""
    c = ph.c
    x0 = -ph.sw / 2 + 0.26 if x0 is None else x0
    max_w = max_w or (ph.sw / 2 - 0.26 - x0)
    out, x, y = [], 0.0, y0
    gap, th = 0.03, 1.26 * size
    for i, p in enumerate(parts):
        w_ = L.text_width(p, size)
        if x > 0 and p[:1] == ' ' and x + w_ > max_w:
            x, y = 0.0, y - line * size
        if x == 0.0:
            p = p.lstrip()
            w_ = L.text_width(p, size)
        g = L.Glow('%s_ink%d' % (name, i), color, strength=1.25, off=L.INK, rough=0.6)
        g.gain.default_value = 0.0
        g.bsdf.inputs['Specular IOR Level'].default_value = 0.0
        o = ph.piece(p, x0 + x, y, size, name='%s_t%d' % (name, i))
        o.data.materials[0] = g.mat
        o.location.z = 0.0075
        tm, tcol = _tile_mat('%s_tile%d' % (name, i), tile_idle)
        mb = MB()
        tw = max(w_ - gap, 0.05)
        # the origin is the tile's centre, so it pops from its middle
        mb.rbox((tw, th, 0.0025), (0, 0, 0), tm, min(0.075, tw / 2 - 1e-3), segs=6)
        t = mb.obj('%s_p%d' % (name, i), c, bevel=0, parent=ph.screen, wn=False,
                   loc=(x0 + x + w_ / 2, y - 0.17 * size, 0.0035))
        o.scale = (0, 0, 0)
        t.scale = (0, 0, 0)
        out.append(Piece(text=o, glow=g, tile=t, tile_col=tcol, x=x0 + x, cx=x0 + x + w_ / 2, y=y, w=w_, body=p,
                         idle=tile_idle))
        x += w_
    return out


def land(pc, at, f0=0, f1=400, hold=3, fade=11, hot=TILE_HOT):
    """Piece `pc` arrives on frame `at`: text and tile appear in place, orange, and settle to ink / the idle tile."""
    L.hide_until(pc.text, at)
    L.pop(pc.tile, at, dur=5)

    def k(f):
        return 0.0 if f < at else 1.0 - ease(f, at + hold, at + hold + fade)

    bake_sock(pc.glow.gain, k, f0, f1)
    bake_sock(pc.tile_col, lambda f: (*L.mixc(pc.idle, hot, k(f) ** 0.8), 1.0), f0, f1)
    pc.at = at
    return pc


def cross(ph, x, y, size=0.5, name='cross', color=None, arm=0.24):
    """A bold cross lying on the screen at (x, y) with rounded arms, in the failure red. Returns (root, glow)."""
    c = ph.c
    # no halo: the halo tints whatever is under it, and the crossed-out text has to stay readable
    g = L.Glow(name + '_red', color or RED, strength=1.2, rough=0.5, tint_color=RED, halo=False)
    root = L.empty(name, c, (x, y, 0.012), parent=ph.screen)
    mb = MB()
    for sgn in (-1, 1):
        mb.rbox((size * 1.36, size * arm, 0.012), (0, 0, 0), g.mat, size * arm * 0.48, rot=(0, 0, sgn * PI / 4), segs=6)
    mb.obj(name + '_mesh', c, bevel=0, parent=root, wn=False)
    return root, g


def fadeable(mat):
    """Make a material able to turn clear: returns a socket to bake (1 = as built, 0 = fully transparent)."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    out = next(x for x in n if x.type == 'OUTPUT_MATERIAL')
    src = out.inputs['Surface'].links[0].from_socket
    tr = n.new('ShaderNodeBsdfTransparent')
    mx = n.new('ShaderNodeMixShader')
    v = n.new('ShaderNodeValue')
    v.outputs[0].default_value = 1.0
    l.new(v.outputs[0], mx.inputs[0])
    l.new(tr.outputs[0], mx.inputs[1])
    l.new(src, mx.inputs[2])
    l.new(mx.outputs[0], out.inputs['Surface'])
    try:
        mat.surface_render_method = 'DITHERED'
    except Exception:
        pass
    return v.outputs[0]


def open_screen(ph):
    """Cut the library phone's screen out of its body and put it back as a separate plate that can turn clear.
    Returns (plate object, socket): bake the socket 1 (solid white screen) .. 0 (clear glass)."""
    import bmesh
    me = ph.body.data
    idx = [i for i, m in enumerate(me.materials) if m and m.name.endswith('_screen')]
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in idx], context='FACES')
    bm.to_mesh(me)
    bm.free()
    m = L.screen_mat('mach_screen_plate', (1, 1, 1), SCREEN_WHITE)
    sock = fadeable(m)
    mb = MB()
    mb.rbox((ph.sw, ph.sh, 0.0012), (0, 0, -0.0012), m, 0.38, segs=14)
    plate = mb.obj('mach_screen_plate', ph.c, bevel=0, parent=ph.screen, wn=False)
    plate.visible_shadow = False
    return plate, sock


def stream_mat(name, period=2.4, radius=0.16, strip_w=0.4, color=None, strength=1.35):
    """Beads of light running along a strip: for flat quads whose UV is (distance along, row number + 0.5 across).
    Every row gets its own phase and speed. Returns (material, time socket, gain socket): bake time (the beads move
    one `period` per unit of time along +u) and gain (0 = nothing there, 1 = full)."""
    m, n, l = L.F._new_mat(name)
    for nd in list(n):
        n.remove(nd)
    mt = lambda op, a=None, b=None, cl=False: L._math(n, l, op, a, b, cl)  # noqa: E731
    out = n.new('ShaderNodeOutputMaterial')
    uv = n.new('ShaderNodeUVMap')
    sp = n.new('ShaderNodeSeparateXYZ')
    l.new(uv.outputs['UV'], sp.inputs[0])
    u, v = sp.outputs[0], sp.outputs[1]
    row = mt('FLOOR', v)
    ac = mt('MULTIPLY', mt('SUBTRACT', mt('FRACT', v), 0.5), strip_w)
    wn = n.new('ShaderNodeTexWhiteNoise')
    wn.noise_dimensions = '1D'
    l.new(row, wn.inputs['W'])
    rnd = wn.outputs['Value']
    tv = n.new('ShaderNodeValue')
    gv = n.new('ShaderNodeValue')
    gv.outputs[0].default_value = 1.0
    s = mt('ADD', mt('MULTIPLY', u, 1.0 / period), mt('MULTIPLY', rnd, 7.31))
    s = mt('SUBTRACT', s, mt('MULTIPLY', tv.outputs[0], mt('ADD', 0.7, mt('MULTIPLY', rnd, 0.6))))
    du = mt('MULTIPLY', mt('SUBTRACT', mt('FRACT', s), 0.5), period)
    d2 = mt('ADD', mt('MULTIPLY', mt('MULTIPLY', du, du), 0.55), mt('MULTIPLY', ac, ac))
    mr = n.new('ShaderNodeMapRange')
    mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value = radius * radius * 0.35
    mr.inputs['From Max'].default_value = radius * radius
    mr.inputs['To Min'].default_value = 1.0
    mr.inputs['To Max'].default_value = 0.0
    l.new(d2, mr.inputs['Value'])
    on = mt('MULTIPLY', mr.outputs['Result'], gv.outputs[0], True)
    rgb = n.new('ShaderNodeRGB')
    rgb.outputs[0].default_value = (*(color or L.ORANGE)[:3], 1)
    em = n.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = strength
    l.new(rgb.outputs[0], em.inputs['Color'])
    tr = n.new('ShaderNodeBsdfTransparent')
    mx = n.new('ShaderNodeMixShader')
    l.new(on, mx.inputs[0])
    l.new(tr.outputs[0], mx.inputs[1])
    l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs['Surface'])
    L._aov(m, rgb.outputs[0], mt('MULTIPLY', on, strength))
    try:
        m.surface_render_method = 'DITHERED'
    except Exception:
        pass
    return m, tv.outputs[0], gv.outputs[0]


def field_streams(c, fd, z=0.375, **kw):
    """Electrons streaming along every fin of a library fin_field `fd`: one flat strip per fin just above the
    contacts (the gates hide the beads as they pass under them). Returns (object, time socket, gain socket)."""
    m, tsock, gsock = stream_mat(fd.root.name + '_stream', **kw)
    px, py = fd.pitch
    lx = fd.nx * px
    mb = MB()
    for iy in range(fd.ny):
        y = (iy - (fd.ny - 1) / 2) * py
        mb.quad([(-lx / 2, y - 0.2, z), (lx / 2, y - 0.2, z), (lx / 2, y + 0.2, z), (-lx / 2, y + 0.2, z)], m,
                [(0, iy + 0.0), (lx, iy + 0.0), (lx, iy + 0.999), (0, iy + 0.999)])
    o = mb.obj(fd.root.name + '_streams', c, bevel=0, parent=fd.root, wn=False)
    o.visible_shadow = False
    return o, tsock, gsock


# ================================================================ the machine: modules, sled, rack, hall

def clone(src_root, c, name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """A linked copy of an object tree: new objects, the same meshes and materials (cheap, and each copy can be
    animated on its own). Returns (root, {source object name: copy})."""
    made = {}

    def cp(o, par):
        n = o.copy()
        n.name = '%s_%s' % (name, o.name)
        n.animation_data_clear()
        c.objects.link(n)
        n.parent = par
        made[o.name] = n
        for ch in o.children:
            cp(ch, n)
        return n

    root = cp(src_root, parent)
    root.location, root.rotation_euler, root.scale = loc, rot, (scale, scale, scale)
    return root, made


SLED_W, SLED_H, SLED_D = 1.79, 0.68, 1.74      # the library rack's sled front; how deep the drawer is
DECK_Z = 0.26                                  # the deck with the modules, above the sled's centre line
MOD_S = 0.1                                    # a GPU module (4 x 6) at rack scale


def sled(c, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, name='sled'):
    """A GPU sled as a drawer, in the library rack's units (scale=10 brings its modules to the library's full
    size). Origin = the centre of its front (a rack's .sleds[i] point), the drawer runs back along +y. The front is
    the library's sled front (perforated panel, aluminium handles, status light); behind it a white chassis with a
    deck near the top carrying a white baseboard and eight GPU modules in two rows of four, as real GPU trays are
    laid out, with a status light in front of every module.
    .root .mods (8 Props like L.gpu_module's: front row left to right, then the back row; .root .lid .lid_z .die
    .die_obj .board) .leds (8 Glows, off by default) .front_glow (the status light on the front) .deck_z."""
    root = L._place(L.empty(name, c), loc, rot, scale)
    white = L._shared('ai_rack_white', lambda nm: L.satin(nm, (0.78, 0.78, 0.775, 1)))
    panel = L._shared('ai_rack_panel', lambda nm: L.satin(nm, (0.70, 0.71, 0.72, 1), rough=0.5))
    perf = L._shared('ai_rack_perf', lambda nm: L.perforated(nm, 0.052, (0.74, 0.745, 0.75, 1)))
    alu = L._shared('ai_rack_alu', lambda nm: L.aluminium(nm, axis=(0, 0, 1)))
    dark = L._shared('mach_dark', lambda nm: L.pbr(nm, (0.035, 0.037, 0.045, 1), rough=0.45))
    gold = L._shared('mach_gold', lambda nm: L.gold(nm))
    sw, sh = SLED_W, SLED_H
    fg = L.charge(name + '_front_led', strength=1.3, off=(0.16, 0.16, 0.17))
    mb = MB()
    mb.box((sw, 0.10, sh), (0, 0.06, 0), white)
    mb.box((sw - 0.62, 0.016, sh - 0.2), (-0.1, 0.004, 0), perf)
    mb.rframe((sw - 0.56, sh - 0.14), 0.03, 0.03, 0.02, (-0.1, 0.002, 0), white, rot=(PI / 2, 0, 0))
    for hx in (-sw / 2 + 0.075, sw / 2 - 0.075):
        mb.box((0.055, 0.1, sh - 0.24), (hx, -0.035, 0), alu)
    mb.box((0.2, 0.014, 0.2), (sw / 2 - 0.3, 0.006, -0.12), panel)
    mb.box((0.16, 0.02, 0.05), (sw / 2 - 0.3, 0.002, 0.16), fg.mat)
    # chassis: a white body up to the deck, a low rim around it, a taller wall at the back
    y0, y1 = 0.11, SLED_D
    zb = -sh / 2 + 0.02
    mb.box((sw - 0.03, y1 - y0, DECK_Z - zb), (0, (y0 + y1) / 2, (DECK_Z + zb) / 2), white)
    for sx in (-1, 1):
        mb.box((0.035, y1 - y0, 0.075), (sx * (sw / 2 - 0.0325), (y0 + y1) / 2, DECK_Z + 0.0375), white)
        mb.box((0.02, y1 - y0 - 0.1, 0.03), (sx * (sw / 2 - 0.08), (y0 + y1) / 2, DECK_Z + 0.015), alu)   # slide rails
    mb.box((sw - 0.03, 0.06, sh / 2 - 0.03 - DECK_Z), (0, y1 - 0.03, (DECK_Z + sh / 2 - 0.03) / 2), white)
    body = mb.obj(name + '_body', c, bevel=0.012, segs=2, parent=root)

    # the deck: baseboard, a socket frame and a status light per module, a rail between the rows, connectors behind
    mb = MB()
    pcbm = L.pcb(name + '_pcb', scale=7.0)
    mb.rbox((sw - 0.2, y1 - y0 - 0.12, 0.012), (0, (y0 + y1) / 2 - 0.02, DECK_Z + 0.006), pcbm, 0.03)
    zt = DECK_Z + 0.012
    xs = [(i - 1.5) * 0.415 for i in range(4)]
    ys = [0.54, 1.25]
    leds = []
    slots = []
    for r_, yy in enumerate(ys):
        for i, xx in enumerate(xs):
            g = L.charge('%s_led%d' % (name, len(leds)), strength=1.35, off=(0.60, 0.61, 0.63))
            g.gain.default_value = 0.0
            leds.append(g)
            mb.rframe((0.405, 0.62), 0.02, 0.016, 0.014, (xx, yy, zt + 0.007), white)
            mb.rbox((0.25, 0.042, 0.016), (xx, yy - 0.356, zt + 0.008), g.mat, 0.018, segs=4)
            slots.append((xx, yy, zt + 0.004))
    for i in range(8):
        cx = (i - 3.5) * 0.2
        mb.box((0.13, 0.07, 0.07), (cx, y1 - 0.105, zt + 0.035), dark)
        for q in range(4):
            mb.box((0.012, 0.03, 0.012), (cx - 0.045 + q * 0.03, y1 - 0.15, zt + 0.006), gold)
    deck = mb.obj(name + '_deck', c, bevel=0.004, segs=2, parent=root)

    # the modules: one built, seven linked copies
    master = L.gpu_module(c, name=name + '_gpu')
    master.root.parent = root
    mods = []
    for k, (xx, yy, zz) in enumerate(slots):
        if k == 0:
            L._place(master.root, (xx, yy, zz), (0, 0, 0), MOD_S)
            mods.append(master)
            continue
        r2, made = clone(master.root, c, '%s_m%d' % (name, k), parent=root, loc=(xx, yy, zz), scale=MOD_S)
        pre = name + '_gpu'
        mods.append(L.Prop(root=r2, lid=made[pre + '_lid'], lid_z=master.lid_z, die=made[pre + '_die_top'],
                           die_obj=made[pre + '_die'], board=made[pre + '_board'], parts=made[pre + '_parts'],
                           die_size=master.die_size, package=made[pre + '_package']))
    return L.Prop(root=root, body=body, deck=deck, mods=mods, leds=leds, front_glow=fg, deck_z=zt, slots=slots)


def hero_rack(c, loc=(0, 0, 0), rot=(0, 0, 0), open_slot=3, glows=None, name='hrack'):
    """The library's server rack, rebuilt here with the same sizes and materials but with one slot left open, so a
    sled() can sit in it and slide out. .root .body .leds .glows (8; the open slot's is unused) .sleds (8 empties
    at the sled fronts: put the sled at .sleds[open_slot])."""
    Wd, Dp, Ht = 2.0, 2.4, 6.5
    white = L._shared('ai_rack_white', lambda nm: L.satin(nm, (0.78, 0.78, 0.775, 1)))
    panel = L._shared('ai_rack_panel', lambda nm: L.satin(nm, (0.70, 0.71, 0.72, 1), rough=0.5))
    plinth = L._shared('ai_rack_plinth', lambda nm: L.satin(nm, (0.42, 0.43, 0.45, 1), rough=0.5))
    void = L._shared('ai_rack_void', lambda nm: L.pbr(nm, (0.05, 0.052, 0.06, 1), rough=0.7))
    perf = L._shared('ai_rack_perf', lambda nm: L.perforated(nm, 0.052, (0.74, 0.745, 0.75, 1)))
    alu = L._shared('ai_rack_alu', lambda nm: L.aluminium(nm, axis=(0, 0, 1)))
    root = L._place(L.empty(name, c), loc, rot)
    yf = -Dp / 2
    mb = MB()
    mb.box((Wd - 0.1, Dp - 0.1, 0.2), (0, 0, 0.1), plinth)
    for sx in (-1, 1):
        mb.box((0.075, Dp, Ht - 0.2 - 0.16), (sx * (Wd / 2 - 0.0375), 0, 0.2 + (Ht - 0.36) / 2), white)
    mb.box((Wd, Dp, 0.16), (0, 0, Ht - 0.08), white)
    mb.box((Wd - 0.15, 0.05, Ht - 0.36), (0, Dp / 2 - 0.025, 0.2 + (Ht - 0.36) / 2), panel)
    mb.box((Wd - 0.16, Dp - 0.3, Ht - 0.4), (0, 0.12, 0.2 + (Ht - 0.4) / 2), void)
    mb.box((Wd - 0.5, Dp - 0.7, 0.012), (0, 0, Ht + 0.006), perf)
    leds, pts = [], []
    n, pitch, z0, sh_ = 8, 0.757, 0.3, 0.68
    sw_ = Wd - 0.21
    for i in range(n):
        zc = z0 + i * pitch + sh_ / 2
        pts.append((0, yf + 0.11, zc))
        if i == open_slot:
            for sz in (-1, 1):                                  # the shelf the sled runs on, and the one above
                mb.box((sw_, 0.34, 0.03), (0, yf + 0.29, zc + sz * (sh_ / 2 + 0.022)), white)
            leds.append(None)
            continue
        mb.box((sw_, 0.5, sh_), (0, yf + 0.37, zc), white)
        mb.box((sw_ - 0.62, 0.016, sh_ - 0.2), (-0.1, yf + 0.114, zc), perf)
        mb.rframe((sw_ - 0.56, sh_ - 0.14), 0.03, 0.03, 0.02, (-0.1, yf + 0.112, zc), white, rot=(PI / 2, 0, 0))
        for hx in (-sw_ / 2 + 0.075, sw_ / 2 - 0.075):
            mb.box((0.055, 0.1, sh_ - 0.24), (hx, yf + 0.075, zc), alu)
        mb.box((0.2, 0.014, 0.2), (sw_ / 2 - 0.3, yf + 0.116, zc - 0.12), panel)
        leds.append(((0.16, 0.02, 0.05), (sw_ / 2 - 0.3, yf + 0.112, zc + 0.16)))
    body = mb.obj(name + '_body', c, bevel=0.012, segs=2, parent=root)
    if glows is None:
        glows = [L.charge('%s_led%d' % (name, i), strength=1.3, off=(0.16, 0.16, 0.17)) for i in range(n)]
        for g in glows:
            g.gain.default_value = 1.0
    mb = MB()
    for i, ld in enumerate(leds):
        if ld:
            mb.box(ld[0], ld[1], glows[i % len(glows)].mat)
    led = mb.obj(name + '_leds', c, bevel=0.006, segs=2, parent=root)
    sleds = [L.empty('%s_sled%d' % (name, i), c, p_, parent=root) for i, p_ in enumerate(pts)]
    return L.Prop(root=root, body=body, leds=led, glows=glows, sleds=sleds, size=(Wd, Dp, Ht))


def floor_mat(name='hall_floor', tile=2.0):
    """The data hall's raised floor: big pale polished tiles with fine seams (pattern in object XY)."""
    m, n, l = L.F._new_mat(name)
    b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / tile, 1.0 / tile, 1.0)
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    _, seam = L._brick(n, l, mp.outputs['Vector'], 1.0, 1.0, 1.0, 0.012, offset=0.0)
    l.new(L._mix(n, l, seam, (0.80, 0.80, 0.79), (0.50, 0.51, 0.54)), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.14
    b.inputs['Coat Weight'].default_value = 0.6
    b.inputs['Coat Roughness'].default_value = 0.06
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.2
    bp.inputs['Distance'].default_value = 0.01
    l.new(L._math(n, l, 'SUBTRACT', 1.0, seam), bp.inputs['Height'])
    l.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def data_hall(c, n=13, pitch=2.07, aisle=6.4, hero=2, open_slot=3, unit=1.0, name='hall', sides=('r', 'l'),
              ceiling=True, floor=True):
    """A long white data hall: two rows of the library's racks facing each other across an aisle that runs along
    +y (rack i of a row stands at y = i * pitch), a cable tray with bundles of cables over each row, a drop cable
    into every rack, a polished tiled floor, light panels overhead. The rack `hero` of the right-hand row is a
    hero_rack() with slot `open_slot` open and a sled() in it. `unit` scales the whole hall (10 = the GPU module's
    scale); sides=('r',) builds only the right-hand row; ceiling / floor = False leave those out (studio floor). Returns Prop(.root .racks .hero .sled .glows .tray_x .tray_z .rack_x .pitch .n)."""
    root = L._place(L.empty(name, c), (0, 0, 0), (0, 0, 0), unit)
    rx = aisle / 2 + 1.2
    first, racks, hr = None, [], None
    for side, sgn in (('r', 1), ('l', -1)):
        if side not in sides:
            continue
        for i in range(n):
            loc, rot = (sgn * rx, i * pitch, 0), (0, 0, -sgn * PI / 2)
            if side == 'r' and i == hero:
                hr = hero_rack(c, loc, rot, open_slot=open_slot, name=name + '_hero')
                hr.root.parent = root
                continue
            rk = L.server_rack(c, loc, rot, glows=first.glows if first else None, name='%s_%s%d' % (name, side, i))
            rk.root.parent = root
            first = first or rk
            racks.append(rk)
    sl = sled(c, name=name + '_sled')
    sl.root.parent = hr.sleds[open_slot]

    white = L._shared('ai_rack_white', lambda nm: L.satin(nm, (0.78, 0.78, 0.775, 1)))
    alu = L._shared('ai_rack_alu', lambda nm: L.aluminium(nm, axis=(0, 0, 1)))
    y0, y1 = -pitch * 0.5 - 1.5, (n - 0.5) * pitch + 4.0
    ln = y1 - y0
    # floor
    mb = MB()
    mb.box((2 * rx + 9.0, ln + 30.0, 0.02), (0, (y0 + y1) / 2, -0.008), floor_mat(name + '_floor'))
    floor_o = mb.obj(name + '_floor', c, bevel=0, parent=root, wn=False)
    floor_o.visible_shadow = False
    floor_o.hide_render = not floor
    # cable trays over both rows: a ladder (two rails, rungs), hangers, bundles of cables, a drop into each rack
    tz, tx = 7.3, rx - 0.15
    cab = [L.satin(name + '_cab%d' % i, col_, rough=0.5) for i, col_ in enumerate(
        ((0.80, 0.80, 0.79, 1), (0.62, 0.65, 0.70, 1), (0.74, 0.76, 0.80, 1), (0.50, 0.53, 0.58, 1)))]
    mb = MB()
    rnd = random.Random(4)
    for sgn in [(-1, 1)[k_] for k_ in (0, 1) if ('l', 'r')[k_] in sides]:
        cx = sgn * tx
        for q in (-1, 1):
            mb.box((0.045, ln, 0.13), (cx + q * 0.36, (y0 + y1) / 2, tz + 0.065), alu)
        k = 0
        y = y0 + 0.3
        while y < y1:
            mb.box((0.72, 0.05, 0.03), (cx, y, tz + 0.015), alu)
            if k % 5 == 0:
                for q in (-1, 1):
                    mb.cyl(0.018, 2.6, (cx + q * 0.39, y, tz + 0.1), alu, segs=10)
            y += 0.62
            k += 1
        xoff = -0.27
        for j in range(7):
            r_ = rnd.choice((0.035, 0.045, 0.055))
            mb.cyl(r_, ln, (cx + xoff + r_, y0, tz + 0.03 + r_), cab[j % len(cab)], segs=12, rot=(-PI / 2, 0, 0))
            xoff += 2 * r_ + 0.012
        for i in range(n):
            mb.cyl(0.05, tz - 6.5 + 0.06, (sgn * rx + sgn * 0.3, i * pitch + 0.25, 6.5), cab[(i + (sgn > 0)) % len(cab)],
                   segs=12)
            mb.cyl(0.075, 0.07, (sgn * rx + sgn * 0.3, i * pitch + 0.25, 6.5), alu, segs=16)
    trays = mb.obj(name + '_trays', c, bevel=0.008, segs=2, parent=root)
    # the ceiling: beams across the aisle and long light panels above it
    mb = MB()
    lamp = L.screen_mat(name + '_lamp', (1, 1, 1), 1.3)
    y = y0 + 1.0
    while y < y1 + 20:
        mb.box((2 * rx + 3.0, 0.16, 0.3), (0, y, 10.05), white)
        for q in (-1, 1):
            mb.rbox((0.42, 2.5, 0.05), (q * 1.25, y + 1.75, 10.0), lamp, 0.08, segs=4)
        y += 3.5
    ceil = mb.obj(name + '_ceiling', c, bevel=0.01, segs=2, parent=root)
    ceil.visible_shadow = False
    ceil.hide_render = not ceiling
    return L.Prop(root=root, racks=racks, hero=hr, sled=sl, glows=first.glows, tray_x=tx, tray_z=tz, rack_x=rx,
                  pitch=pitch, n=n, trays=trays, floor=floor_o, ceiling=ceil, aisle=aisle, y0=y0, y1=y1)


def pulse(c, path, prog, f0, f1, n=10, radius=0.16, gap=0.018, name='pulse', glow=None, taper=1.3):
    """The question as a pulse of orange light: a glowing head and a tapering tail running along path(s) (s in 0..1
    -> world point) with progress prog(frame) (it is hidden while prog is outside 0..1, so it appears at the start
    and is swallowed at the end). Baked on every frame f0..f1. Returns Prop(.objs .glow)."""
    g = glow or L.charge(name + '_glow', strength=1.5)
    mb = MB()
    mb.sphere(radius, (0, 0, 0), g.mat, sub=3)
    proto = mb.obj(name + '_0', c, bevel=0, wn=False)
    proto.visible_shadow = False
    objs = [proto]
    for k in range(1, n):
        o = bpy.data.objects.new('%s_%d' % (name, k), proto.data)
        c.objects.link(o)
        o.visible_shadow = False
        objs.append(o)
    for k, o in enumerate(objs):
        def loc(f, k=k):
            return tuple(path(clamp(prog(f) - k * gap)))

        def sc(f, k=k):
            s = prog(f) - k * gap
            if s < 0.0 or s > 1.0:
                return 0.0
            return (1.0 - k / float(n)) ** taper * min(1.0, smooth(s / 0.02))
        L.bake_xform(o, f0 - 1, f1 + 1, loc=loc, scale=sc)
    return L.Prop(objs=objs, glow=g)


# ================================================================ the die at work

PALE_BLOCK = (0.62, 0.68, 0.76)


def die_blocks(c, gpu, nx=56, ny=68, bands=14, name='blk'):
    """The surface of a GPU module's die as thousands of identical small blocks (each stands for a multiplier):
    a foot, copper rails, and a top plate with fine lines that lights orange when the block fires. The blocks are
    spread over `bands` Glows in diagonal bands, so baking the gains with a phase per band makes waves run across
    the die. Parented to gpu.die (the centre of the die's top face).
    Returns Prop(.obj .glows .nx .ny .pitch, .far(fn, f0, f1)): far 0 = seen close, pale silicon like the rest of
    the small world; far 1 = seen from the module, the dark iridescent die (the same pattern as the die's own)."""
    import numpy as np
    dx, dy, _ = gpu.die_size
    px, py = dx / nx, dy / ny
    body = L.die_mat(name + '_body')
    n, l = body.node_tree.nodes, body.node_tree.links
    b = n['Principled BSDF']
    fv = n.new('ShaderNodeValue')
    fv.outputs[0].default_value = 1.0
    src = b.inputs['Base Color'].links[0].from_socket
    l.new(L._mix(n, l, fv.outputs[0], PALE_BLOCK, src), b.inputs['Base Color'])
    l.new(fv.outputs[0], b.inputs['Metallic'])
    rsrc = b.inputs['Roughness'].links[0].from_socket
    l.new(L._math(n, l, 'ADD', 0.3, L._math(n, l, 'MULTIPLY', fv.outputs[0], L._math(n, l, 'SUBTRACT', rsrc, 0.3))),
          b.inputs['Roughness'])
    cu = L.copper(name + '_cu')
    line = L.pbr(name + '_line', (0.20, 0.24, 0.32, 1), rough=0.35, metal=0.6)
    glows = [L.Glow('%s_g%d' % (name, i), strength=1.35, off=(0.80, 0.795, 0.78), rough=0.3) for i in range(bands)]
    offs = []
    for g in glows:
        g.gain.default_value = 0.0
        offs.append(g.bsdf.inputs['Base Color'].links[0].from_node.inputs[6])
    ix, iy = np.meshgrid(np.arange(nx), np.arange(ny), indexing='ij')
    cx = ((ix - (nx - 1) / 2) * px).ravel()
    cy = ((iy - (ny - 1) / 2) * py).ravel()
    nb = cx.size
    band = (np.floor((ix / nx * 0.8 + iy / ny * 0.6) / 1.4 * bands * 2.0).astype(int) % bands).ravel()
    cs, ss, mi = [], [], []

    def add(ox, oy, z, sx, sy, sz, m_):
        cs.append(np.stack([cx + ox, cy + oy, np.full(nb, z)], axis=1))
        ss.append(np.tile([sx, sy, sz], (nb, 1)))
        mi.append(np.full(nb, m_) if isinstance(m_, int) else m_)

    add(0, 0, 0.003, 0.86 * px, 0.86 * py, 0.006, 0)                      # the block's foot
    add(0, 0, 0.008, 0.62 * px, 0.70 * py, 0.004, 3 + band)               # its top plate: this is what fires
    for q in (-1, 1):
        add(q * 0.36 * px, 0, 0.0075, 0.05 * px, 0.74 * py, 0.003, 1)     # copper rails either side
    for oy in (-0.24, -0.08, 0.08, 0.24):
        add(0, oy * py, 0.0105, 0.5 * px, 0.05 * py, 0.0012, 2)           # fine lines across the plate
    me = L._box_mesh(name, np.concatenate(cs), np.concatenate(ss), np.concatenate(mi),
                     [body, cu, line] + [g.mat for g in glows])
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    o.parent = gpu.die
    pr = L.Prop(obj=o, glows=glows, nx=nx, ny=ny, pitch=(px, py), body=body, far_sock=fv.outputs[0], offs=offs)

    def far(fn, f0, f1):
        bake_sock(fv.outputs[0], fn, f0, f1)
        for s in offs:
            bake(s, 'default_value', lambda f: (*L.mixc((0.80, 0.795, 0.78), (0.035, 0.03, 0.075), fn(f)), 1.0), f0, f1)

    pr.far = far
    return pr


def fire(blocks, f0, f1, fn):
    """Bake the firing of the die's blocks: fn(frame, u) -> 0..1 for the band at position u (0..1 across the die)."""
    nb = len(blocks.glows)
    for k, g in enumerate(blocks.glows):
        bake_sock(g.gain, lambda f, k=k: fn(f, k / float(nb)), f0, f1)


# ================================================================ cooling

def flow_mat(name, base, hi, period=0.9, rough=0.32):
    """A coolant hose: `base` colour with soft bands of `hi` running along it (UV.x = distance along the hose).
    Returns (material, time socket): the bands move one period along +u per unit of time."""
    m, n, l = L.F._new_mat(name)
    b = n['Principled BSDF']
    uv = n.new('ShaderNodeUVMap')
    sp = n.new('ShaderNodeSeparateXYZ')
    l.new(uv.outputs['UV'], sp.inputs[0])
    tv = n.new('ShaderNodeValue')
    s = L._math(n, l, 'SUBTRACT', L._math(n, l, 'MULTIPLY', sp.outputs[0], 1.0 / period), tv.outputs[0])
    w = L._math(n, l, 'ABSOLUTE', L._math(n, l, 'SUBTRACT', L._math(n, l, 'FRACT', s), 0.5))
    mr = n.new('ShaderNodeMapRange')
    mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.08, 0.42
    mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = 1.0, 0.0
    l.new(w, mr.inputs['Value'])
    l.new(L._mix(n, l, mr.outputs['Result'], base, hi), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = 0.8
    b.inputs['Coat Roughness'].default_value = 0.08
    return m, tv.outputs[0]


def tube(mb, pts, radius, mat, sides=16, steps=90):
    """Sweep a round hose through the points `pts` (a smooth curve through them) into mesh builder `mb`.
    UV.x = distance along the hose."""
    fn = L.spline([(i, p) for i, p in enumerate(pts)])
    cen = [Vector(fn(i * (len(pts) - 1) / float(steps))) for i in range(steps + 1)]
    rings, dist = [], 0.0
    up = Vector((0.0, -1.0, 0.0))
    for i, p in enumerate(cen):
        t = (cen[min(steps, i + 1)] - cen[max(0, i - 1)]).normalized()
        a = t.cross(up)
        if a.length < 1e-4:
            a = t.cross(Vector((1, 0, 0)))
        a.normalize()
        b_ = t.cross(a).normalized()
        if i:
            dist += (p - cen[i - 1]).length
        rings.append(([p + (a * math.cos(2 * PI * k / sides) + b_ * math.sin(2 * PI * k / sides)) * radius
                       for k in range(sides)], dist))
    for i in range(steps):
        (r0, d0), (r1, d1) = rings[i], rings[i + 1]
        for k in range(sides):
            j = (k + 1) % sides
            mb.quad((r0[k], r0[j], r1[j], r1[k]), mat, ((d0, 0.5), (d0, 0.5), (d1, 0.5), (d1, 0.5)))
    return dist


def cold_plate(c, loc=(0, 0, 0), rot=(0, 0, 0), name='plate'):
    """A liquid-cooling cold plate for the GPU module, in the module's units: a copper base, a brushed aluminium
    body with a white cover, four sprung corner screws, two hose fittings, and two coolant hoses that rise and
    sweep away behind (+y): pale blue coming in, tinted orange going out, each with soft bands that travel along
    it. Origin = the centre of its underside. Returns Prop(.root .body .hoses .t_in .t_out (time sockets))."""
    root = L._place(L.empty(name, c), loc, rot)
    alu = L.aluminium(name + '_alu', axis=(1, 0, 0), rough=0.28)
    cu = L.copper(name + '_cu')
    cer = L.ceramic(name + '_cover')
    steel = L.pbr(name + '_steel', (0.62, 0.63, 0.66, 1), rough=0.3, metal=1.0)
    dark = L.pbr(name + '_dark', (0.03, 0.032, 0.04, 1), rough=0.4)
    mb = MB()
    mb.rbox((2.36, 2.36, 0.07), (0, 0, 0.035), cu, 0.1)
    L.slab(mb, [(2.56, 2.56, 0.2, 0.07, alu), (2.56, 2.56, 0.2, 0.36, alu), (2.5, 2.5, 0.17, 0.41, alu)], segs=8)
    L.slab(mb, [(1.96, 1.96, 0.16, 0.41, cer), (1.96, 1.96, 0.16, 0.45, cer), (1.9, 1.9, 0.13, 0.475, cer)], segs=8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 1.1, sy * 1.1
            mb.cyl(0.105, 0.05, (x, y, 0.41), steel, segs=24)
            mb.cyl(0.05, 0.056, (x, y, 0.41), dark, segs=6)
    for k in range(7):                                   # machined fins along the front edge of the body
        mb.box((0.03, 0.05, 0.2), (-0.72 + k * 0.24, -1.285, 0.21), dark)
    fx, fy = 0.52, 0.5
    for sx in (-1, 1):
        mb.cyl(0.2, 0.1, (sx * fx, fy, 0.475), steel, segs=6)
        mb.cyl(0.15, 0.16, (sx * fx, fy, 0.575), steel, segs=24)
        mb.cyl(0.17, 0.035, (sx * fx, fy, 0.735), steel, segs=24)
    L.sharpen(mb, 30)
    body = mb.obj(name + '_body', c, bevel=0.01, segs=2, parent=root, angle=30)
    m_in, t_in = flow_mat(name + '_in', (0.66, 0.78, 0.95), (0.86, 0.92, 1.0))
    m_out, t_out = flow_mat(name + '_out', (0.98, 0.60, 0.36), (1.0, 0.80, 0.62))
    mb = MB()
    for sx, m_ in ((-1, m_in), (1, m_out)):
        x = sx * fx
        tube(mb, [(x, fy, 0.72), (x, fy, 1.5), (x * 1.25, fy + 0.5, 2.6), (x * 1.9, fy + 2.4, 3.9),
                  (x * 2.5, fy + 5.5, 4.9), (x * 2.8, fy + 10.0, 5.6), (x * 3.0, fy + 16.0, 6.0)], 0.135, m_)
    hoses = mb.obj(name + '_hoses', c, bevel=0, parent=root, wn=False)
    for p_ in hoses.data.polygons:
        p_.use_smooth = True
    return L.Prop(root=root, body=body, hoses=hoses, t_in=t_in, t_out=t_out)


def wisp_mat(name, color=None, strength=1.0):
    """Rising heat: soft translucent bands that travel up a ribbon. For ribbons whose UV is (ribbon number + across,
    0..1 along). Returns (material, time socket, gain socket)."""
    m, n, l = L.F._new_mat(name)
    for nd in list(n):
        n.remove(nd)
    mt = lambda op, a=None, b=None, cl=False: L._math(n, l, op, a, b, cl)  # noqa: E731
    out = n.new('ShaderNodeOutputMaterial')
    uv = n.new('ShaderNodeUVMap')
    sp = n.new('ShaderNodeSeparateXYZ')
    l.new(uv.outputs['UV'], sp.inputs[0])
    u, v = sp.outputs[0], sp.outputs[1]
    wn = n.new('ShaderNodeTexWhiteNoise')
    wn.noise_dimensions = '1D'
    l.new(mt('FLOOR', u), wn.inputs['W'])
    rnd = wn.outputs['Value']
    tv = n.new('ShaderNodeValue')
    gv = n.new('ShaderNodeValue')
    gv.outputs[0].default_value = 1.0
    edge = mt('SINE', mt('MULTIPLY', mt('FRACT', u), PI))
    env = mt('MULTIPLY', mt('MULTIPLY', v, mt('SUBTRACT', 1.0, v)), 4.0)
    ph = mt('SUBTRACT', mt('ADD', mt('MULTIPLY', v, 1.7), mt('MULTIPLY', rnd, 5.0)),
            mt('MULTIPLY', tv.outputs[0], mt('ADD', 0.75, mt('MULTIPLY', rnd, 0.5))))
    bandv = mt('ADD', 0.5, mt('MULTIPLY', mt('SINE', mt('MULTIPLY', ph, 2 * PI)), 0.5))
    bandv = mt('MULTIPLY', bandv, bandv)
    a = mt('MULTIPLY', mt('MULTIPLY', mt('MULTIPLY', edge, edge), env), bandv)
    a = mt('MULTIPLY', a, gv.outputs[0], True)
    rgb = n.new('ShaderNodeRGB')
    rgb.outputs[0].default_value = (*(color or L.ORANGE)[:3], 1)
    em = n.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = strength
    l.new(rgb.outputs[0], em.inputs['Color'])
    tr = n.new('ShaderNodeBsdfTransparent')
    mx = n.new('ShaderNodeMixShader')
    l.new(mt('MULTIPLY', a, 0.55), mx.inputs[0])
    l.new(tr.outputs[0], mx.inputs[1])
    l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs['Surface'])
    L._aov(m, rgb.outputs[0], mt('MULTIPLY', a, 0.5 * strength))
    try:
        m.surface_render_method = 'DITHERED'
    except Exception:
        pass
    return m, tv.outputs[0], gv.outputs[0]


def heat_wisps(c, spots, height=3.4, width=0.34, name='wisp', seed=2, parent=None):
    """Heat coming off something: at each of `spots` (points) a wavy vertical ribbon that faces the camera (-y)
    with soft bands of orange travelling up it. Returns (object, time socket, gain socket)."""
    m, tsock, gsock = wisp_mat(name)
    rnd = random.Random(seed)
    mb = MB()
    segs = 40
    for j, sp_ in enumerate(spots):
        x0, y0, z0 = sp_
        k1, k2, p1, p2 = rnd.uniform(2.2, 3.2), rnd.uniform(4.5, 6.0), rnd.uniform(0, 6), rnd.uniform(0, 6)
        amp = rnd.uniform(0.10, 0.16)
        hh = height * rnd.uniform(0.8, 1.1)
        prev = None
        for i in range(segs + 1):
            t = i / float(segs)
            x = x0 + amp * (0.35 + t) * (math.sin(k1 * t * 2 + p1) + 0.4 * math.sin(k2 * t * 2 + p2))
            z = z0 + t * hh
            wv = width * (0.7 + 0.5 * t)
            a_, b_ = Vector((x - wv / 2, y0, z)), Vector((x + wv / 2, y0, z))
            if prev:
                mb.quad((prev[0], prev[1], b_, a_), m, ((j + 0.02, prev[2]), (j + 0.98, prev[2]), (j + 0.98, t),
                                                        (j + 0.02, t)))
            prev = (a_, b_, t)
    o = mb.obj(name, c, bevel=0, parent=parent, wn=False)
    o.visible_shadow = False
    return o, tsock, gsock
