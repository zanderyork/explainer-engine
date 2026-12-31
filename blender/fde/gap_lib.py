"""gap_lib: set dressing and props shared by the four exterior shots of the canyon world
(hook.py, twokinds.py, gap.py, forward.py). Everything is built with fde_lib; nothing here restyles it.

    import gap_lib as G
    W = L.GapWorld()
    D = G.dress(W)          # workshop on the left mesa, glass office tower on the right mesa

Left mesa (engineering), along the back edge so the front stays free for pawns:
    three server racks with blue status lights, a workbench (vise, laptop, lamp), a half-built machine of gears
    and pipes under a gantry hoist, a parts crate and a toolbox.
Right mesa (the business): a small glass office tower. Ground floor = a glass lobby with a boardroom table and a
    pendant light, open double door on the canyon side at y = 0 (the bridge lands in front of it), three floors of
    warm lit windows above.

D (a Dress) gives: .leds (Glows of the rack lights), .screen, .lamp, .wins (Glows of the tower windows: bright,
mid, low), .lobby_glow, .lobby_light, .pendant_light, .door (threshold point), .floor_z (lobby floor height),
.table (centre), .lobby (x0, x1, y0, y1 inside faces), .work_light, .hoist_light, .bench (centre), .machine (centre).

Props for the canyon shot: crate(), broken_crate(), mini_machine(), blueprint(), page(), motes(), Puff.
Lights: searchlight() + bake_search(), beam_air() (a thin haze so spot beams are visible).
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import fde_lib as L  # noqa: E402
from fde_lib import MB, PI, Vector, col  # noqa: E402
from mathutils import Euler, Quaternion  # noqa: E402

# ---------------------------------------------------------------- materials


def wood(name, a, b, grain=(1.2, 16.0, 16.0), rough=0.55, coat=0.0):
    """Two-tone wood with a grain stretched along local x (object space)."""
    m, n, l = L._new_mat(name)
    bs = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = grain
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.0
    nz.inputs['Detail'].default_value = 6
    mr = n.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.32
    mr.inputs['From Max'].default_value = 0.68
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.inputs[6].default_value = a
    mx.inputs[7].default_value = b
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    l.new(nz.outputs['Fac'], mr.inputs['Value'])
    l.new(mr.outputs['Result'], mx.inputs[0])
    l.new(mx.outputs[2], bs.inputs['Base Color'])
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.25
    bp.inputs['Distance'].default_value = 0.006
    l.new(nz.outputs['Fac'], bp.inputs['Height'])
    l.new(bp.outputs['Normal'], bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value = rough
    if coat:
        bs.inputs['Coat Weight'].default_value = coat
        bs.inputs['Coat Roughness'].default_value = 0.12
    return m


def pane(name, tint=(0.82, 0.92, 1.0), base=0.03, reflect=0.14):
    """Clear architectural glass for EEVEE: see-through with a fresnel reflection, no refraction blur."""
    m, n, l = L._new_mat(name)
    n.remove(n['Principled BSDF'])
    tr = n.new('ShaderNodeBsdfTransparent')
    tr.inputs['Color'].default_value = (*tint, 1)
    gl = n.new('ShaderNodeBsdfDiffuse')  # no mirror image of the room lights: a faint sheen only
    gl.inputs['Color'].default_value = (0.1, 0.14, 0.2, 1)
    fr = n.new('ShaderNodeFresnel')
    fr.inputs['IOR'].default_value = 1.45
    fac = L._math(n, l, 'ADD', L._math(n, l, 'MULTIPLY', fr.outputs[0], reflect), base, True)
    mx = n.new('ShaderNodeMixShader')
    l.new(fac, mx.inputs[0])
    l.new(tr.outputs[0], mx.inputs[1])
    l.new(gl.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], n['Material Output'].inputs['Surface'])
    m.surface_render_method = 'BLENDED'
    try:
        m.use_transparent_shadow = True
    except Exception:
        pass
    return m


class M:
    """Material cache (one Blender process = one scene)."""
    ok = False


def mats():
    if M.ok and M.rack.name in bpy.data.materials:
        return M
    M.rack = L.pbr('gap_rack', col('#262A35'), rough=0.34, Coat_Weight=0.7, Coat_Roughness=0.1)
    M.dark = L.pbr('gap_dark', col('#0E0F13'), rough=0.5)
    M.unit = L.pbr('gap_unit', col('#3A3F4C'), rough=0.3, metal=1.0, vary=0.08)
    M.steel = L.brushed_metal('gap_steel', col('#9AA0AB'), rough=0.3)
    M.iron = L.pbr('gap_iron', col('#4A4F5A'), rough=0.42, metal=1.0, vary=0.1)
    M.brass = L.pbr('gap_brass', col('#D2A94E'), rough=0.26, metal=1.0, vary=0.06)
    M.copper = L.pbr('gap_copper', col('#D0784A'), rough=0.28, metal=1.0, vary=0.08)
    M.bluepaint = L.lacquer('gap_bluepaint', L.mixc(L.BLUE, (0, 0, 0, 1), 0.45), rough=0.3)
    M.wood = wood('gap_wood', col('#9A6B3F'), col('#5E3D22'))
    M.pale = wood('gap_palewood', col('#C79A63'), col('#8D6638'), rough=0.6)
    M.walnut = wood('gap_walnut', col('#5A3722'), col('#2E1B10'), rough=0.3, coat=0.8)
    M.stone = L.pbr('gap_stone', col('#CDBD9E'), rough=0.5, vary=0.1, bump=0.08, bump_scale=40, bump_dist=0.003)
    M.bronze = L.pbr('gap_bronze', col('#4A3B2B'), rough=0.32, metal=1.0, vary=0.06)
    M.floor = L.pbr('gap_floor', col('#8F7C5E'), rough=0.22, Coat_Weight=0.6, Coat_Roughness=0.06)
    M.glass = pane('gap_glass')
    M.paper = L.pbr('gap_paper', col('#EFEADF'), rough=0.6)
    M.ink = L.pbr('gap_ink', col('#8D93A1'), rough=0.6)
    M.blueprint = L.pbr('gap_blueprint', col('#2D5FC4'), rough=0.55)
    M.rubber = L.pbr('gap_rubber', col('#15161A'), rough=0.7)
    M.white = L.pbr('gap_white', col('#F1EEE8'), rough=0.35)
    M.led = [L.emissive('gap_led_%d' % i, L.BLUE, s, base=(0.02, 0.03, 0.06)) for i, s in enumerate((9.0, 5.0, 2.2))]
    M.screen = L.emissive('gap_screen', col('#5A9BFF'), 2.2, base=(0.01, 0.02, 0.04), rough=0.15)
    M.lamp = L.emissive('gap_lamp', col('#DCE8FF'), 8.0)
    M.win = [L.emissive('gap_win_%d' % i, col(c), s, base=(0.05, 0.04, 0.03), rough=0.12)
             for i, (c, s) in enumerate((('#FFB45E', 2.6), ('#FFA54C', 1.3), ('#FF9440', 0.45)))]
    for g in M.win:
        nt, lk = g.mat.node_tree.nodes, g.mat.node_tree.links
        geo = nt.new('ShaderNodeNewGeometry')
        sx = nt.new('ShaderNodeSeparateXYZ')
        lk.new(geo.outputs['Position'], sx.inputs[0])
        zf = L._math(nt, lk, 'FRACT', L._math(nt, lk, 'DIVIDE', L._math(nt, lk, 'SUBTRACT', sx.outputs[2], 1.83), 0.72))
        grad = L._math(nt, lk, 'ADD', L._math(nt, lk, 'MULTIPLY', L._math(nt, lk, 'POWER', L._math(nt, lk, 'SUBTRACT', 1.0, zf), 1.6), 1.25), 0.3)
        nz = nt.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 2.6
        nz.inputs['Detail'].default_value = 1.0
        lk.new(geo.outputs['Position'], nz.inputs['Vector'])
        var = L._math(nt, lk, 'ADD', L._math(nt, lk, 'MULTIPLY', nz.outputs['Fac'], 0.9), 0.55)
        em = g.bsdf.inputs['Emission Strength']
        src = em.links[0].from_socket
        lk.new(L._math(nt, lk, 'MULTIPLY', L._math(nt, lk, 'MULTIPLY', src, grad), var), em)
    M.win_off = L.pbr('gap_win_off', col('#1B1A1C'), rough=0.08, Coat_Weight=1.0, Coat_Roughness=0.03)
    M.lobby = L.emissive('gap_lobby_glow', col('#FFD29A'), 2.2)
    M.blind = L.pbr('gap_blind', col('#E8D9B8'), rough=0.5)
    M.winglass = pane('gap_winglass', tint=(1.0, 0.95, 0.88), base=0.03, reflect=0.7)
    M.ok = True
    return M


# ---------------------------------------------------------------- small shape helpers

def gear_pts(r, teeth=12, depth=0.2, flat=0.45):
    """Outline of a spur gear (counter-clockwise), outer radius r."""
    pts = []
    r0 = r * (1 - depth)
    for i in range(teeth):
        a = 2 * PI * i / teeth
        da = 2 * PI / teeth
        for rr, k in ((r0, 0.0), (r, 0.5 - flat / 2 - 0.02), (r, 0.5 + flat / 2 - 0.3), (r0, 0.72)):
            aa = a + da * k
            pts.append((rr * math.cos(aa), rr * math.sin(aa)))
    return pts


def gear(mb, r, thick, loc, mat, hub, rot=(0, 0, 0), teeth=12, spin=0.0):
    """A gear whose face looks along local -y (prism in XZ). `hub` = material of the boss and axle cap."""
    pts = gear_pts(r, teeth)
    if spin:
        cs, sn = math.cos(spin), math.sin(spin)
        pts = [(x * cs - y * sn, x * sn + y * cs) for x, y in pts]
    mb.prism(pts, thick, loc, mat, rot=rot, smooth_=False)
    Mx = L.Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
    for rr, tt, m in ((r * 0.62, thick * 1.25, mat), (r * 0.3, thick * 1.9, hub), (r * 0.12, thick * 2.6, mat)):
        c = Mx @ Vector((0, 0, 0))
        e = (Euler(rot).to_matrix() @ Euler((PI / 2, 0, 0)).to_matrix()).to_euler()
        mb.cyl(rr, tt, tuple(c), m, segs=24, rot=tuple(e), centre=True)


def pipe(mb, r, a, b, mat, flange=None):
    """Straight pipe from point a to point b; optional flange rings at both ends."""
    a, b = Vector(a), Vector(b)
    d = b - a
    q = d.to_track_quat('Z', 'Y')
    e = tuple(q.to_euler())
    mb.cyl(r, d.length, tuple(a), mat, segs=18, rot=e)
    if flange:
        for p in (a, b - d.normalized() * 0.03):
            mb.cyl(r * 1.55, 0.03, tuple(p), flange, segs=18, rot=e)


# ---------------------------------------------------------------- the workshop (left mesa)

def _racks(c, W, D):
    m = mats()
    mb = MB()
    rnd = random.Random(5)
    w, d, h = 0.62, 0.6, 1.52
    xs = (-5.18, -4.53, -3.88)
    y = 2.83
    for x in xs:
        mb.box((w - 0.08, d - 0.08, 0.06), (x, y, 0.03), m.dark)
        mb.rbox((w, d, h - 0.06), (x, y, 0.06 + (h - 0.06) / 2), m.rack, 0.04)
        mb.box((w - 0.1, 0.02, h - 0.2), (x, y - d / 2 - 0.002, 0.08 + (h - 0.2) / 2 + 0.03), m.dark)  # door recess
        for k in range(9):
            z = 0.24 + k * 0.142
            mb.box((w - 0.16, 0.022, 0.105), (x, y - d / 2 - 0.014, z), m.unit)
            mb.box((0.15, 0.012, 0.014), (x + 0.11, y - d / 2 - 0.03, z - 0.022), m.dark)  # vent slot
            mb.box((0.15, 0.012, 0.014), (x + 0.11, y - d / 2 - 0.03, z + 0.012), m.dark)
            nled = rnd.choice((2, 3, 3, 4))
            for j in range(nled):
                g = m.led[rnd.choice((0, 0, 1, 1, 2))]
                mb.box((0.026, 0.014, 0.026), (x - w / 2 + 0.125 + j * 0.052, y - d / 2 - 0.03, z + 0.008), g.mat)
        mb.box((w - 0.18, d - 0.2, 0.022), (x, y, h + 0.008), m.dark)  # top vent
        for sx in (-1, 1):
            mb.box((0.02, d - 0.12, h - 0.3), (x + sx * (w / 2 + 0.004), y, h / 2 + 0.03), m.unit)  # side rails
    # a cable tray over the racks and drooping cables to the bench
    mb.box((xs[-1] - xs[0] + 0.5, 0.16, 0.03), ((xs[0] + xs[-1]) / 2, y + 0.12, h + 0.09), m.iron)
    for x in xs:
        mb.box((0.03, 0.03, 0.08), (x, y + 0.12, h + 0.04), m.iron)
    for i, (x0, x1, sag) in enumerate(((-5.2, -4.5, 0.09), (-4.55, -3.85, 0.12), (-3.9, -3.2, 0.2))):
        R = ((x1 - x0) ** 2 / 4 + sag ** 2) / (2 * sag)
        a = math.asin((x1 - x0) / 2 / R)
        mb.torus(R, 0.014, ((x0 + x1) / 2, y + 0.05 + 0.03 * i, h + 0.1 + R - sag), m.rubber, rot=(PI / 2, 0, 0),
                 seg=20, sub=8, arc=(-PI / 2 - a, -PI / 2 + a))
    mb.obj('racks', c, bevel=0.008)
    D.racks = [Vector((x, y, 0)) for x in xs]


def _bench(c, W, D):
    m = mats()
    bx, by = -2.72, 2.86
    mb = MB()
    mb.box((1.34, 0.58, 0.06), (bx, by, 0.6), m.wood)
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.box((0.05, 0.05, 0.57), (bx + sx * 0.6, by + sy * 0.23, 0.285), m.iron)
        mb.box((0.04, 0.46, 0.04), (bx + sx * 0.6, by, 0.12), m.iron)
    mb.box((1.2, 0.44, 0.03), (bx, by, 0.16), m.pale)
    mb.box((1.2, 0.03, 0.04), (bx, by - 0.23, 0.5), m.iron)
    # pegboard with tools
    mb.box((1.34, 0.03, 0.56), (bx, by + 0.275, 0.63 + 0.28), m.rack)
    mb.box((0.26, 0.016, 0.04), (bx - 0.4, by + 0.25, 1.02), m.steel, rot=(0, 0.5, 0))
    mb.box((0.05, 0.016, 0.3), (bx - 0.1, by + 0.25, 0.95), m.pale)
    mb.box((0.16, 0.03, 0.06), (bx - 0.1, by + 0.245, 1.1), m.steel)
    mb.torus(0.07, 0.012, (bx + 0.2, by + 0.25, 1.0), m.rubber, rot=(PI / 2, 0, 0), seg=24, sub=8)
    mb.box((0.05, 0.016, 0.24), (bx + 0.45, by + 0.25, 0.98), m.steel, rot=(0, -0.3, 0))
    # vise
    mb.box((0.16, 0.2, 0.05), (bx - 0.5, by - 0.12, 0.655), m.bluepaint)
    mb.box((0.14, 0.05, 0.12), (bx - 0.5, by - 0.06, 0.74), m.bluepaint)
    mb.box((0.14, 0.04, 0.12), (bx - 0.5, by - 0.17, 0.74), m.bluepaint)
    mb.cyl(0.012, 0.2, (bx - 0.5, by - 0.3, 0.72), m.steel, segs=10, rot=(-PI / 2, 0, 0))
    # laptop
    mb.box((0.3, 0.2, 0.016), (bx + 0.05, by - 0.08, 0.64), m.unit)
    mb.box((0.3, 0.014, 0.2), (bx + 0.05, by + 0.05, 0.735), m.unit, rot=(-0.28, 0, 0))
    mb.box((0.27, 0.006, 0.17), (bx + 0.05, by + 0.041, 0.737), m.screen.mat, rot=(-0.28, 0, 0))
    for k, wd in enumerate((0.16, 0.11, 0.19, 0.08)):
        mb.box((wd, 0.004, 0.012), (bx - 0.07 + wd / 2, by + 0.037 + 0.011 * (1.5 - k), 0.79 - 0.036 * k),
               m.led[0].mat, rot=(-0.28, 0, 0))
    # mug, a small gear on the bench
    mb.cyl(0.035, 0.07, (bx + 0.33, by - 0.15, 0.63), m.white, segs=16)
    gear(mb, 0.09, 0.025, (bx + 0.48, by + 0.02, 0.645), m.brass, m.steel, rot=(PI / 2, 0, 0), teeth=10)
    # desk lamp
    lx, ly = bx + 0.55, by + 0.16
    mb.cyl(0.06, 0.02, (lx, ly, 0.63), m.dark, segs=18)
    pipe(mb, 0.012, (lx, ly, 0.64), (lx - 0.04, ly, 0.95), m.steel)
    pipe(mb, 0.012, (lx - 0.04, ly, 0.95), (lx - 0.3, ly - 0.12, 1.08), m.steel)
    mb.cyl(0.03, 0.1, (lx - 0.3, ly - 0.12, 1.0), m.bluepaint, segs=18, r2=0.075, rot=(PI, 0, 0), centre=True)
    mb.sphere(0.03, (lx - 0.3, ly - 0.12, 0.97), m.lamp.mat)
    mb.obj('bench', c, bevel=0.006)
    D.work_light = L.light('bench_lamp', 'SPOT', c, (lx - 0.3, ly - 0.12, 0.96), 60.0, col('#DCE8FF'), size=0.03,
                           target=(lx - 0.36, ly - 0.2, 0.6), spot=(math.radians(110), 0.6), shadow=False)
    D.bench = Vector((bx, by, 0))


def _machine(c, W, D, at=(-4.42, 1.98)):
    m = mats()
    mx_, my = at
    mb = MB()
    mb.rbox((1.2, 0.72, 0.07), (mx_, my, 0.035), m.iron, 0.04)
    for sx in (-1, 1):
        mb.box((1.1, 0.07, 0.05), (mx_, my + sx * 0.25, 0.095), m.pale)
    # the frame: three posts up, one still short, a beam missing
    posts = ((-0.52, 0.28, 1.0), (0.52, 0.28, 1.0), (-0.52, -0.28, 1.0), (0.52, -0.28, 0.42))
    for px, py, ph in posts:
        mb.box((0.055, 0.055, ph), (mx_ + px, my + py, 0.07 + ph / 2), m.iron)
        mb.box((0.11, 0.11, 0.02), (mx_ + px, my + py, 0.08), m.steel)
    mb.box((1.1, 0.055, 0.055), (mx_, my + 0.28, 1.05), m.iron)
    mb.box((0.055, 0.56, 0.055), (mx_ - 0.52, my, 1.05), m.iron)
    mb.box((0.62, 0.05, 0.05), (mx_ + 0.3, my - 0.5, 0.03), m.iron, rot=(0, 0, 0.35))  # the beam still on the floor
    # gearbox housing with two meshing gears on its front
    mb.rbox((0.62, 0.26, 0.62), (mx_ - 0.12, my + 0.08, 0.12 + 0.31), m.bluepaint, 0.05)
    mb.box((0.5, 0.02, 0.5), (mx_ - 0.12, my - 0.055, 0.43), m.dark)
    gear(mb, 0.25, 0.05, (mx_ - 0.2, my - 0.11, 0.42), m.brass, m.steel, teeth=14, spin=0.1)
    gear(mb, 0.135, 0.05, (mx_ + 0.145, my - 0.11, 0.6), m.steel, m.brass, teeth=8, spin=0.42)
    # copper pipes: one fitted with an elbow, one open-ended, one on the floor
    pipe(mb, 0.035, (mx_ - 0.3, my + 0.1, 0.74), (mx_ - 0.3, my + 0.1, 0.98), m.copper, m.brass)
    mb.torus(0.1, 0.035, (mx_ - 0.2, my + 0.1, 0.98), m.copper, rot=(PI / 2, 0, 0), seg=14, sub=12, arc=(PI / 2, PI))
    pipe(mb, 0.035, (mx_ - 0.2, my + 0.1, 1.08), (mx_ + 0.22, my + 0.1, 1.08), m.copper, m.brass)
    pipe(mb, 0.03, (mx_ + 0.06, my + 0.1, 0.74), (mx_ + 0.06, my + 0.1, 0.9), m.copper, m.brass)
    pipe(mb, 0.035, (mx_ - 0.75, my - 0.42, 0.035), (mx_ - 0.2, my - 0.52, 0.035), m.copper, m.brass)
    # gauge
    mb.cyl(0.07, 0.04, (mx_ + 0.3, my - 0.05, 0.3), m.brass, segs=24, rot=(PI / 2, 0, 0), centre=True)
    mb.cyl(0.058, 0.044, (mx_ + 0.3, my - 0.052, 0.3), m.white, segs=24, rot=(PI / 2, 0, 0), centre=True)
    mb.box((0.008, 0.05, 0.05), (mx_ + 0.31, my - 0.076, 0.31), m.dark, rot=(0, 0.6, 0))
    # a loose gear leaning on the skid
    gear(mb, 0.17, 0.04, (mx_ + 0.47, my - 0.44, 0.165), m.brass, m.steel, rot=(0.32, 0, 0.2), teeth=10)
    # status lamp
    mb.cyl(0.03, 0.03, (mx_ - 0.52, my - 0.28, 1.07), m.led[0].mat, segs=12)
    mb.obj('machine', c, bevel=0.007)
    D.machine = Vector((mx_, my, 0))


def _hoist(c, W, D, at=(-4.42, 1.98)):
    """A gantry over the half-built machine: two lattice posts, a beam, a chain hoist holding a gear, a work lamp."""
    m = mats()
    hx, hy = at
    mb = MB()
    H_, half = 2.55, 0.86
    for sx in (-1, 1):
        px = hx + sx * half
        for dy in (-0.09, 0.09):
            mb.box((0.04, 0.04, H_), (px, hy + dy, H_ / 2), m.iron)
        for k in range(7):
            z = 0.25 + k * 0.34
            mb.box((0.03, 0.22, 0.025), (px, hy, z), m.iron, rot=(0.9 * (1 if k % 2 else -1), 0, 0))
        mb.box((0.2, 0.34, 0.03), (px, hy, 0.015), m.steel)
    mb.box((2 * half + 0.3, 0.07, 0.1), (hx, hy - 0.09, H_ + 0.02), m.bluepaint)
    mb.box((2 * half + 0.3, 0.07, 0.1), (hx, hy + 0.09, H_ + 0.02), m.bluepaint)
    # trolley, chain, hook, the gear it is holding
    tx = hx + 0.12
    mb.rbox((0.22, 0.3, 0.12), (tx, hy, H_ - 0.06), m.iron, 0.03)
    mb.cyl(0.05, 0.3, (tx, hy, H_ - 0.14), m.brass, segs=16, rot=(PI / 2, 0, 0), centre=True)
    zc = 1.62
    k = 0
    z = H_ - 0.19
    while z > zc + 0.06:
        mb.torus(0.022, 0.007, (tx, hy, z), m.steel, rot=(PI / 2, 0, (PI / 2) * (k % 2)), seg=10, sub=6)
        z -= 0.036
        k += 1
    mb.torus(0.04, 0.012, (tx, hy, zc + 0.02), m.steel, rot=(PI / 2, 0, 0), seg=14, sub=8, arc=(PI * 0.9, PI * 2.35))
    gear(mb, 0.2, 0.045, (tx, hy, zc - 0.2), m.brass, m.steel, teeth=12, spin=0.2)
    # work lamp under the beam
    lx = hx - 0.45
    mb.cyl(0.035, 0.09, (lx, hy, H_ - 0.12), m.dark, segs=14)
    mb.cyl(0.05, 0.1, (lx, hy, H_ - 0.17), m.bluepaint, segs=18, r2=0.12, rot=(PI, 0, 0), centre=True)
    mb.sphere(0.04, (lx, hy, H_ - 0.2), m.lamp.mat)
    mb.obj('hoist', c, bevel=0.006)
    D.hoist_light = L.light('hoist_lamp', 'SPOT', c, (lx, hy, H_ - 0.22), 420.0, col('#C9DBFF'), size=0.05,
                            target=(lx + 0.1, hy - 0.2, 0), spot=(math.radians(95), 0.7))
    D.hoist_light.data.volume_factor = 0.0


def _bits(c, W, D):
    """A parts crate and a toolbox between the machine and the bench."""
    cx_, cy_ = -3.2, 2.36
    crate(c, loc=(cx_, cy_, 0), rot=(0, 0, 0.3), size=0.42, lid=False, light=False, name='parts_crate')
    m = mats()
    mb = MB()
    x, y = -2.45, 2.32
    mb.rbox((0.42, 0.2, 0.17), (x, y, 0.085), m.bluepaint, 0.03, rot=(0, 0, -0.25))
    mb.box((0.43, 0.21, 0.012), (x, y, 0.13), m.steel, rot=(0, 0, -0.25))
    mb.torus(0.07, 0.012, (x, y, 0.17), m.steel, rot=(PI / 2, 0, -0.25), seg=20, sub=8, arc=(0, PI))
    for i, (dx, dy, r) in enumerate(((-0.1, -0.05, 0.05), (0.07, 0.06, 0.035), (-0.02, 0.1, 0.03))):
        mb.cyl(r, 0.035, (cx_ + dx, cy_ + dy, 0.3), m.brass if i != 1 else m.steel, segs=12)
    mb.obj('workshop_bits', c, bevel=0.006)


# ---------------------------------------------------------------- the office tower (right mesa)

TOWER = dict(x0=2.45, x1=4.95, y0=-1.25, y1=1.6, lobby_h=1.67, floor=0.03, floors=3, fh=0.72)


def _tower(c, W, D):
    m = mats()
    T = TOWER
    x0, x1, y0, y1, lh, fz = T['x0'], T['x1'], T['y0'], T['y1'], T['lobby_h'], T['floor']
    cx, cy, wx, wy = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    wt = 0.1
    mb = MB()
    # plinth and polished floor
    mb.rbox((wx + 0.36, wy + 0.36, fz), (cx, cy, fz / 2), m.stone, 0.06)
    mb.box((wx - 0.06, wy - 0.06, 0.006), (cx, cy, fz + 0.002), m.floor)
    # solid back and east walls, with walnut slats and a brass rail on the back wall
    mb.box((wx, wt, lh - fz), (cx, y1 - wt / 2, fz + (lh - fz) / 2), m.stone)
    mb.box((wt, wy, lh - fz), (x1 - wt / 2, cy, fz + (lh - fz) / 2), m.stone)
    nsl = 15
    for i in range(nsl):
        sx = x0 + 0.45 + i * (wx - 1.0) / (nsl - 1)
        mb.box((0.05, 0.03, 1.2), (sx, y1 - wt - 0.014, fz + 0.2 + 0.6), m.walnut)
    mb.box((wx - 0.7, 0.02, 0.025), (cx, y1 - wt - 0.034, fz + 0.2), m.brass)
    mb.box((wx - 0.7, 0.02, 0.025), (cx, y1 - wt - 0.034, fz + 1.4), m.brass)
    # a framed panel on the east wall
    mb.box((0.02, 1.2, 0.7), (x1 - wt - 0.01, cy - 0.1, fz + 0.9), m.bronze)
    mb.box((0.012, 1.1, 0.6), (x1 - wt - 0.022, cy - 0.1, fz + 0.9), m.walnut)
    # columns at the glass corners
    for px, py in ((x0 + 0.07, y0 + 0.07), (x1 - 0.07, y0 + 0.07), (x0 + 0.07, y1 - 0.07)):
        mb.box((0.14, 0.14, lh - fz), (px, py, fz + (lh - fz) / 2), m.stone)
    # south front: two slim mullions, a sill and a head rail
    for px in (x0 + wx / 3, x0 + 2 * wx / 3):
        mb.box((0.04, 0.05, lh - fz), (px, y0 + 0.05, fz + (lh - fz) / 2), m.bronze)
    mb.box((wx - 0.14, 0.06, 0.05), (cx, y0 + 0.05, fz + 0.025), m.bronze)
    mb.box((wx - 0.14, 0.06, 0.05), (cx, y0 + 0.05, lh - 0.025), m.bronze)
    # west front: the door (centre y = 0), jambs, header, sill and head rail
    dw, dh = 0.98, 1.44
    for sy in (-1, 1):
        mb.box((0.06, 0.06, dh), (x0 + 0.05, sy * (dw / 2 + 0.03), fz + dh / 2), m.bronze)
    mb.box((0.07, dw + 0.12, 0.07), (x0 + 0.05, 0, fz + dh + 0.035), m.bronze)
    mb.box((0.06, wy - 0.14, 0.05), (x0 + 0.05, cy, lh - 0.025), m.bronze)
    for ya, yb in ((y0 + 0.14, -dw / 2 - 0.06), (dw / 2 + 0.06, y1 - 0.14)):
        mb.box((0.06, yb - ya, 0.05), (x0 + 0.05, (ya + yb) / 2, fz + 0.025), m.bronze)
    # the two door leaves, swung wide open, flat against the glass either side of the doorway
    for sy in (-1, 1):
        yc = sy * (dw / 2 + 0.06 + 0.24)
        xx = x0 + 0.115
        mb.box((0.03, 0.48, 0.04), (xx, yc, fz + 0.03), m.bronze)
        mb.box((0.03, 0.48, 0.04), (xx, yc, fz + dh - 0.03), m.bronze)
        mb.box((0.03, 0.035, dh - 0.02), (xx, yc + sy * 0.225, fz + dh / 2), m.bronze)
        mb.box((0.05, 0.02, 0.3), (xx + 0.03, yc + sy * 0.17, fz + 0.72), m.brass)
    # first-floor slab = canopy, with a brass fascia
    mb.rbox((wx + 0.4, wy + 0.4, 0.16), (cx, cy, lh + 0.08), m.stone, 0.06)
    mb.rframe((wx + 0.42, wy + 0.42), 0.07, 0.02, 0.04, (cx, cy, lh + 0.03), m.brass)
    # recessed ceiling light panel
    mb.box((wx - 0.9, wy - 1.0, 0.02), (cx, cy - 0.1, lh - 0.012), m.lobby.mat)
    mb.rframe((wx - 0.82, wy - 0.92), 0.03, 0.04, 0.03, (cx, cy - 0.1, lh - 0.016), m.bronze)
    # upper floors
    ux0, ux1, uy0, uy1 = x0 + 0.16, x1 - 0.16, y0 + 0.16, y1 - 0.16
    ucx, ucy, uwx, uwy = (ux0 + ux1) / 2, (uy0 + uy1) / 2, ux1 - ux0, uy1 - uy0
    z = lh + 0.16
    rnd = random.Random(11)
    for f in range(T['floors']):
        fh = T['fh']
        mb.box((uwx - 0.06, uwy - 0.06, fh), (ucx, ucy, z + fh / 2), m.dark)  # core
        mb.rbox((uwx + 0.06, uwy + 0.06, 0.12), (ucx, ucy, z + fh - 0.06), m.stone, 0.04)  # spandrel
        wh = fh - 0.12
        for side in range(4):
            horiz = side in (0, 2)
            length = uwx if horiz else uwy
            nb = 6 if horiz else 7
            bw = (length - 0.1) / nb
            sgn = -1 if side in (0, 1) else 1
            face = (uy0 if side == 0 else uy1) if horiz else (ux0 if side == 1 else ux1)

            def put(mb_, along, thick, hgt, t, zc, mat, out=0.0):
                if horiz:
                    mb_.box((along, thick, hgt), (ucx + t, face + sgn * out, zc), mat)
                else:
                    mb_.box((thick, along, hgt), (face + sgn * out, ucy + t, zc), mat)

            for b in range(nb):
                t = -length / 2 + 0.05 + bw * (b + 0.5)
                r = rnd.random()
                mat = m.win[0].mat if r < 0.34 else m.win[1].mat if r < 0.64 else m.win[2].mat if r < 0.86 else m.win_off
                put(mb, bw - 0.04, 0.03, wh - 0.04, t, z + wh / 2, mat, -0.03)
                put(mb, bw - 0.04, 0.03, 0.028, t, z + wh * 0.7, m.bronze, 0.0)  # transom
                if rnd.random() < 0.45:  # blinds, part-way down
                    for k in range(rnd.randint(2, 5)):
                        put(mb, bw - 0.07, 0.014, 0.03, t, z + wh - 0.05 - k * 0.055, m.blind, -0.004)
            for b in range(nb + 1):  # mullions
                t = -length / 2 + 0.05 + bw * b
                put(mb, 0.04, 0.07, wh, t, z + wh / 2, m.bronze, 0.022)
        z += fh
    # roof: parapet, plant room, mast
    mb.rframe((uwx + 0.1, uwy + 0.1), 0.05, 0.07, 0.1, (ucx, ucy, z + 0.05), m.stone)
    mb.rframe((uwx + 0.12, uwy + 0.12), 0.05, 0.015, 0.03, (ucx, ucy, z + 0.1), m.brass)
    mb.rbox((0.8, 0.7, 0.26), (ucx + 0.4, ucy + 0.4, z + 0.13), m.bronze, 0.05)
    mb.cyl(0.16, 0.05, (ucx - 0.5, ucy - 0.3, z), m.iron, segs=20)
    mb.cyl(0.014, 0.9, (ucx + 0.4, ucy + 0.4, z + 0.26), m.steel, segs=8)
    mb.sphere(0.03, (ucx + 0.4, ucy + 0.4, z + 1.17), m.lobby.mat)
    mb.obj('tower', c, bevel=0.008)
    D.tower_top = z

    # glass: lobby panes and door leaves (separate object, no bevel)
    gb = MB()
    gt = 0.014
    gb.box((wx - 0.2, gt, lh - fz - 0.1), (cx, y0 + 0.05, fz + (lh - fz) / 2), m.glass)
    for ya, yb in ((y0 + 0.14, -dw / 2 - 0.06), (dw / 2 + 0.06, y1 - 0.14)):
        gb.box((gt, yb - ya, lh - fz - 0.1), (x0 + 0.05, (ya + yb) / 2, fz + (lh - fz) / 2), m.glass)
    gb.box((gt, dw, lh - fz - dh - 0.12), (x0 + 0.05, 0, fz + dh + 0.07 + (lh - fz - dh - 0.12) / 2), m.glass)
    go = gb.obj('tower_glass', c, bevel=0, wn=False)
    go.visible_shadow = False

    # boardroom table, pendant light
    tx, ty = cx + 0.22, 0.62
    tb = MB()
    tb.rbox((1.36, 0.62, 0.05), (tx, ty, fz + 0.5), m.walnut, 0.3)
    tb.rframe((1.38, 0.64), 0.31, 0.016, 0.03, (tx, ty, fz + 0.5), m.brass)
    for sx in (-1, 1):
        tb.cyl(0.07, 0.46, (tx + sx * 0.36, ty, fz + 0.015), m.bronze, segs=20)
        tb.cyl(0.17, 0.02, (tx + sx * 0.36, ty, fz), m.brass, segs=24)
    for i, (dx, dy, rz) in enumerate(((-0.38, -0.06, 0.15), (0.05, 0.08, -0.1), (0.4, -0.08, 0.3))):
        tb.box((0.19, 0.135, 0.004), (tx + dx, ty + dy, fz + 0.528), m.paper, rot=(0, 0, rz))
        tb.box((0.11, 0.02, 0.003), (tx + dx - 0.01, ty + dy + 0.035, fz + 0.531), m.ink, rot=(0, 0, rz))
    tb.cyl(0.03, 0.05, (tx - 0.12, ty - 0.14, fz + 0.526), m.white, segs=14)
    tb.cyl(0.03, 0.05, (tx + 0.24, ty + 0.16, fz + 0.526), m.white, segs=14)
    # pendant
    tb.rbox((1.05, 0.07, 0.045), (tx, ty, fz + 1.3), m.brass, 0.02)
    tb.box((1.0, 0.045, 0.012), (tx, ty, fz + 1.274), m.lobby.mat)
    for sx in (-1, 1):
        tb.cyl(0.006, lh - fz - 1.32, (tx + sx * 0.42, ty, fz + 1.32), m.brass, segs=6)
    tb.obj('boardroom', c, bevel=0.006)

    D.lobby_light = L.light('lobby_light', 'AREA', c, (cx, cy - 0.1, lh - 0.05), 30.0, col('#FFD9AC'),
                            size=wx - 1.0, size_y=wy - 1.1, rot=(0, 0, 0))
    D.pendant_light = L.light('pendant_light', 'AREA', c, (tx, ty, fz + 1.26), 26.0, col('#FFCB8E'), size=0.9,
                              size_y=0.06, rot=(0, 0, 0), shadow=False)
    # warm spill out of the door and the front glass onto the mesa
    D.spill = L.light('tower_spill', 'AREA', c, (cx - 0.2, y0 - 0.25, 1.2), 40.0, col('#FFCB8E'), size=2.0,
                      size_y=0.8, target=(cx - 0.4, y0 - 1.6, 0), shadow=False)
    D.door = Vector((x0, 0.0, fz))
    D.floor_z = fz
    D.table = Vector((tx, ty, fz))
    D.lobby = (x0 + 0.1, x1 - wt, y0 + 0.1, y1 - wt)
    D.tower = (x0, x1, y0, y1)


class Dress:
    pass


def dress(W, workshop=True, tower=True):
    """Dress the two mesas of a GapWorld (objects go into W.c). Returns a Dress (see the module docstring)."""
    D = Dress()
    m = mats()
    D.leds, D.screen, D.lamp, D.wins, D.lobby_glow = m.led, m.screen, m.lamp, m.win, m.lobby
    if workshop:
        _racks(W.c, W, D)
        _bench(W.c, W, D)
        _machine(W.c, W, D)
        _hoist(W.c, W, D)
        _bits(W.c, W, D)
    if tower:
        _tower(W.c, W, D)
    return D


def blink_leds(D, f0, f1, seed=1):
    """A slow, uneven flicker on the rack status lights (the brightest group stays steady)."""
    for i, g in enumerate(D.leds[1:]):
        ph, sp = 1.7 * i + seed, (0.55, 0.9)[i]
        L.bake_glow(g, f0, f1, gain=lambda f, ph=ph, sp=sp: 0.55 + 0.45 * (1 if math.sin(f * sp + ph) +
                                                                           0.5 * math.sin(f * sp * 2.7 + ph) > 0 else 0.2))


# ---------------------------------------------------------------- props: crates, machines, paper

def _crate_mesh(mb, s, m, lid=True, light=None, broken=0, rnd=None):
    """A project crate centred on the origin (so it can tumble): pale planks, iron corner straps, a small status
    light on the front. `broken` 0..3 removes planks and tilts the lid."""
    rnd = rnd or random.Random(0)
    h = s * 0.8
    t = s * 0.07
    mb.box((s - 2 * t, s - 2 * t, t), (0, 0, -h / 2 + t / 2), m.pale)
    drop = set()
    if broken:
        drop = set(rnd.sample(range(12), min(11, 2 + broken * 2)))
    k = 0
    for side in range(4):
        for p in range(3):
            z = -h / 2 + (p + 0.5) * h / 3
            k += 1
            if (k - 1) in drop:
                continue
            ph = h / 3 - 0.012 * s / 0.4
            jz = rnd.uniform(-0.04, 0.04) if broken else 0.0
            if side in (0, 2):
                yy = (-1 if side == 0 else 1) * (s / 2 - t / 2)
                mb.box((s - 0.01, t, ph), (0, yy, z), m.pale if (p + side) % 2 else m.wood, rot=(0, jz, 0))
            else:
                xx = (-1 if side == 1 else 1) * (s / 2 - t / 2)
                mb.box((t, s - 2 * t - 0.004, ph), (xx, 0, z), m.wood if (p + side) % 2 else m.pale, rot=(jz, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.box((t * 1.5, t * 1.5, h + 0.01), (sx * (s / 2 - t * 0.6), sy * (s / 2 - t * 0.6), 0), m.iron)
    if lid:
        tilt = (0.0, 0.0, 0.0)
        off = (0, 0, h / 2 + t / 2)
        if broken:
            tilt = (0.5, 0.12, 0.3)
            off = (s * 0.12, -s * 0.3, h / 2 - t)
        mb.box((s + 0.012, s + 0.012, t), off, m.pale, rot=tilt)
        for sy in (-0.3, 0.3):
            v = Euler(tilt).to_matrix() @ Vector((0, sy * s, t * 0.6))
            mb.box((s + 0.02, t * 1.4, t * 0.5), (off[0] + v.x, off[1] + v.y, off[2] + v.z), m.iron, rot=tilt)
    # status light housing on the front (-y)
    mb.box((s * 0.3, t * 0.7, s * 0.16), (s * 0.18, -s / 2 - t * 0.2, h * 0.14), m.dark)
    if light is not None:
        mb.cyl(s * 0.05, t * 0.5, (s * 0.24, -s / 2 - t * 0.5, h * 0.14), light.mat, segs=14, rot=(PI / 2, 0, 0),
               centre=True)
    mb.box((s * 0.1, t * 0.5, s * 0.02), (s * 0.1, -s / 2 - t * 0.55, h * 0.14), m.steel)


def crate(c, loc=(0, 0, 0), rot=(0, 0, 0), size=0.42, lid=True, light=True, broken=0, name='crate', seed=0,
          stand=True, light_color=None):
    """A crate object. With stand=True `loc` is the point under it (it sits on z = loc.z); otherwise `loc` is its
    centre. Returns the object; .glow is the status light's Glow (GREEN, tint -> RED) or None."""
    m = mats()
    g = None
    if light:
        g = L.emissive(name + '_status', light_color or L.GREEN, 7.0, tint_color=L.RED, base=(0.02, 0.02, 0.02))
    mb = MB()
    _crate_mesh(mb, size, m, lid, g, broken, random.Random(seed))
    z = loc[2] + (size * 0.4 if stand else 0.0)
    o = mb.obj(name, c, bevel=0.006 * size / 0.42, loc=(loc[0], loc[1], z), rot=rot)
    o['size'] = size
    o_glow[o.name] = g
    return o


o_glow = {}


def glow_of(o):
    return o_glow.get(o.name)


def mini_machine(c, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, name='mini_machine', seed=0):
    """A small half-built machine, centred on the origin: an open frame, a gearbox, two gears, a pipe stub."""
    m = mats()
    rnd = random.Random(seed)
    mb = MB()
    mb.rbox((0.6 * s, 0.42 * s, 0.05 * s), (0, 0, -0.25 * s), m.iron, 0.03 * s)
    for px, py, ph in ((-0.25, 0.16, 0.5), (0.25, 0.16, 0.5), (-0.25, -0.16, 0.5), (0.25, -0.16, 0.24)):
        mb.box((0.04 * s, 0.04 * s, ph * s), (px * s, py * s, (-0.225 + ph / 2) * s), m.iron)
    mb.box((0.54 * s, 0.04 * s, 0.04 * s), (0, 0.16 * s, 0.27 * s), m.iron)
    mb.box((0.04 * s, 0.36 * s, 0.04 * s), (-0.25 * s, 0, 0.27 * s), m.iron)
    mb.rbox((0.3 * s, 0.16 * s, 0.3 * s), (-0.04 * s, 0.05 * s, -0.07 * s), m.bluepaint, 0.03 * s)
    gear(mb, 0.14 * s, 0.035 * s, (-0.08 * s, -0.06 * s, -0.06 * s), m.brass, m.steel, teeth=10,
         spin=rnd.uniform(0, 0.5))
    gear(mb, 0.08 * s, 0.035 * s, (0.125 * s, -0.06 * s, 0.03 * s), m.steel, m.brass, teeth=7, spin=rnd.uniform(0, 0.5))
    pipe(mb, 0.022 * s, (-0.1 * s, 0.05 * s, 0.08 * s), (-0.1 * s, 0.05 * s, 0.32 * s), m.copper, m.brass)
    return mb.obj(name, c, bevel=0.005 * s, loc=loc, rot=rot)


def blueprint(c, loc=(0, 0, 0), rot=(0, 0, 0), length=0.5, r=0.035, name='blueprint'):
    """A rolled blueprint (centred, lying along local x): blue paper, a white inside, a band around the middle."""
    m = mats()
    mb = MB()
    mb.cyl(r, length, (0, 0, 0), m.blueprint, segs=18, rot=(0, PI / 2, 0), centre=True)
    mb.cyl(r * 0.72, length + 0.004, (0, 0, 0), m.paper, segs=14, rot=(0, PI / 2, 0), centre=True)
    mb.cyl(r * 1.06, length * 0.07, (0, 0, 0), m.paper, segs=18, rot=(0, PI / 2, 0), centre=True)
    return mb.obj(name, c, bevel=0.002, loc=loc, rot=rot)


def page(c, loc=(0, 0, 0), rot=(0, 0, 0), s=0.34, name='page', kind=0, curl=0.5):
    """A loose slide-deck page (centred, lying in local XY, landscape): a title bar and a little bar chart or
    bullet lines, drawn as shapes (no text). Slightly curled."""
    m = mats()
    mb = MB()
    w, h = s, s * 0.62
    n = 6
    for i in range(n):
        u0, u1 = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n
        z0 = curl * 0.06 * s * ((2 * i / n - 1) ** 2)
        z1 = curl * 0.06 * s * ((2 * (i + 1) / n - 1) ** 2)
        for zz, mat, flip in ((0.0, m.paper, False),):
            mb.quad(((u0, -h / 2, z0), (u1, -h / 2, z1), (u1, h / 2, z1), (u0, h / 2, z0)), mat)
            mb.quad(((u0, h / 2, z0 - 0.0015), (u1, h / 2, z1 - 0.0015), (u1, -h / 2, z1 - 0.0015),
                     (u0, -h / 2, z0 - 0.0015)), mat)
    zt = 0.004 + curl * 0.012 * s
    mb.box((w * 0.5, h * 0.11, 0.002), (-w * 0.17, h * 0.3, zt), m.blueprint)
    if kind == 0:
        for i, bh in enumerate((0.2, 0.34, 0.26, 0.42)):
            mb.box((w * 0.09, h * bh, 0.002), (-w * 0.3 + i * w * 0.14, -h * 0.34 + h * bh / 2, zt), m.ink)
        mb.cyl(h * 0.17, 0.002, (w * 0.28, -h * 0.1, zt - 0.001), m.ink, segs=20)
    else:
        for i, lw in enumerate((0.62, 0.5, 0.56, 0.4)):
            mb.box((w * lw, h * 0.05, 0.002), (-w * 0.42 + w * lw / 2, h * 0.08 - i * h * 0.13, zt), m.ink)
    return mb.obj(name, c, bevel=0, loc=loc, rot=rot, wn=False)


def motes(c, bounds, count=70, r=(0.006, 0.014), seed=0, name='motes', strength=1.2, color=None):
    """Dust drifting in the light: `count` tiny bright specks in one object (animate its location for a drift).
    bounds = (x0, x1, y0, y1, z0, z1)."""
    g = L.emissive(name + '_mat', color or col('#9DBBFF'), strength, base=(0.3, 0.35, 0.5))
    rnd = random.Random(seed)
    mb = MB()
    x0, x1, y0, y1, z0, z1 = bounds
    for _ in range(count):
        mb.sphere(rnd.uniform(*r), (rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(z0, z1)), g.mat, sub=1)
    o = mb.obj(name, c, bevel=0, wn=False)
    o.visible_shadow = False
    return o, g


class Puff:
    """A small puff of dust: a ring of soft blobs that burst outward from `loc` at frame `at`, swell, and vanish."""

    def __init__(self, c, loc, at, n=11, r=0.5, dur=26, size=0.11, seed=0, name='puff'):
        rnd = random.Random(seed)
        m, nd, l = L._new_mat(name + '_dust')
        b = nd['Principled BSDF']
        b.inputs['Base Color'].default_value = (0.42, 0.47, 0.6, 1)
        b.inputs['Roughness'].default_value = 1.0
        b.inputs['Specular IOR Level'].default_value = 0.0
        oi = nd.new('ShaderNodeObjectInfo')
        lw = nd.new('ShaderNodeLayerWeight')
        lw.inputs['Blend'].default_value = 0.35
        soft = L._math(nd, l, 'POWER', L._math(nd, l, 'SUBTRACT', 1.0, lw.outputs['Facing'], True), 1.8)
        l.new(L._math(nd, l, 'MULTIPLY', soft, oi.outputs['Alpha']), b.inputs['Alpha'])
        m.surface_render_method = 'BLENDED'
        try:
            m.use_transparent_shadow = True
        except Exception:
            pass
        self.objs = []
        loc = Vector(loc)
        for i in range(n):
            a = 2 * PI * (i + rnd.uniform(-0.3, 0.3)) / n
            mb = MB()
            mb.sphere(1.0, (0, 0, 0), m, sub=3)
            o = mb.obj('%s_%02d' % (name, i), c, bevel=0, wn=False)
            o.visible_shadow = False
            d = Vector((math.cos(a), math.sin(a), 0))
            reach, rise, sz = r * rnd.uniform(0.6, 1.0), rnd.uniform(0.05, 0.3), size * rnd.uniform(0.7, 1.3)
            d0 = rnd.randint(0, 2)

            def locf(f, d=d, reach=reach, rise=rise, d0=d0):
                u = L.ease_out(f, at + d0, at + d0 + dur, 2.5)
                return tuple(loc + d * (0.05 + reach * u) + Vector((0, 0, 0.03 + rise * u)))

            def scf(f, sz=sz, d0=d0):
                if f < at + d0:
                    return 0.0001
                u = L.ramp(f, at + d0, at + d0 + dur)
                return sz * (0.35 + 1.5 * L.ease_out(f, at + d0, at + d0 + dur, 2))

            def colf(f, d0=d0):
                if f < at + d0:
                    return (1, 1, 1, 0.0)
                u = L.ramp(f, at + d0, at + d0 + dur)
                return (1, 1, 1, 0.5 * min(1.0, u * 6) * (1 - u) ** 1.4)
            L.bake(o, 'location', locf, at - 1, at + dur + 4)
            L.bake_xform(o, at - 1, at + dur + 4, scale=scf)
            L.bake(o, 'color', colf, at - 1, at + dur + 4)
            self.objs.append(o)


# ---------------------------------------------------------------- lights

def searchlight(c, name, pos, energy=4000.0, color=None, cone=9.0, blend=0.35, volume=1.0, shadow=True):
    """A narrow spot. Aim it with bake_search(). `volume` scales how strongly it shows in beam_air()."""
    o = L.light(name, 'SPOT', c, pos, energy, color or col('#EAF1FF'), size=0.05, target=(pos[0], pos[1], 0),
                spot=(math.radians(cone), blend), shadow=shadow)
    o.data.volume_factor = volume
    return o


def bake_search(lamp, target_fn, f0, f1, energy_fn=None):
    """Point the spot at target_fn(frame) on every frame; optionally bake its energy too."""
    pos = Vector(lamp.location)
    prev = None
    for f in range(f0 - 1, f1 + 2):
        q = L.look_quat(pos, target_fn(f))
        if prev is not None and prev.dot(q) < 0:
            q.negate()
        prev = q.copy()
        lamp.rotation_quaternion = q
        lamp.keyframe_insert('rotation_quaternion', frame=f)
    if energy_fn:
        L.bake(lamp.data, 'energy', energy_fn, f0 - 1, f1 + 1)


def beam_air(c, bounds, density=0.02, name='beam_air'):
    """A box of very thin haze so that spot beams are visible in it. Returns (object, density socket).
    Set volume_factor = 0 on every light that should not glow in it (quiet_lights does that)."""
    m, n, l = L._new_mat(name)
    n.remove(n['Principled BSDF'])
    vol = n.new('ShaderNodeVolumeScatter')
    vol.inputs['Color'].default_value = (0.85, 0.9, 1.0, 1)
    vol.inputs['Anisotropy'].default_value = 0.35
    dv = n.new('ShaderNodeValue')
    dv.outputs[0].default_value = density
    l.new(dv.outputs[0], vol.inputs['Density'])
    l.new(vol.outputs[0], n['Material Output'].inputs['Volume'])
    x0, x1, y0, y1, z0, z1 = bounds
    mb = MB()
    mb.box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m)
    o = mb.obj(name, c, bevel=0, wn=False)
    o.visible_shadow = False
    return o, dv.outputs[0]


def quiet_lights(objs, keep=()):
    """volume_factor = 0 on every light object in `objs` except those in `keep`."""
    for o in objs:
        if o.type == 'LIGHT' and o not in keep:
            o.data.volume_factor = 0.0


def finish(sh, mist=(16.0, 34.0), pool='1024', **comp):
    """Render settings for a shot: the library setup, the distance fade, the compositor, and a larger shadow pool
    (the dressed world has more shadow-casting lights than the default pool holds at full size)."""
    sh.setup()
    L.atmosphere(sh.sc, mist=mist)
    try:
        sh.sc.eevee.shadow_pool_size = pool
    except Exception as e:
        print('shadow pool:', e)
    return L.compositor(sh.sc, **comp)
