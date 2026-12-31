"""Shot `faceid` (line 5, 167 frames): the double-click on the side button, then thousands of dots map a face.

  blender -b -P faceid.py -- [--frames A B] [--still N ...] [--scale 25|50|100] [--out DIR]

Shot-local frames of the spoken words (frame = round(t*30) - 259):
  double-clicked 11 | phone 45 | scanned 51 | face 69 | thirty 93 | thousand 106 | invisible 120 | dots 137 | end 167
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import ins_bust
import ins_lib as L
from ins_lib import MM, MB, clamp, lerp, ramp, smooth, smoother

SHOT, N = 'faceid', 167
F_CLICK1, F_CLICK2, F_PHONE, F_SCAN, F_FACE, F_THIRTY, F_THOUSAND = 11, 18, 45, 51, 69, 93, 106

args = L.parse_args(SHOT)
scene = L.reset()
L.setup_render(scene, args, N, samples=20, mb_steps=2)
L.setup_compositor(scene, bloom=0.6, threshold=1.4, size=0.5)
world = L.setup_world(scene, boxes=[((-0.6, -0.5, 0.7), 22, 14, L.WARM, 0.5), ((0.7, 0.6, 0.4), 12, 8, L.BLUE, 0.5)], ambient=0.0004)

# ------------------------------------------------------------------ the person: a matte sculptural bust
bust_mat = L.pbr('bust', '#2F2A26', rough=0.66, micro=(40, 0.05), bump=(1400, 0.05), spec=0.3)
bust = ins_bust.build_bust(mat=bust_mat)
NOSE = Vector(ins_bust.NOSE_TIP)

# ------------------------------------------------------------------ the phone, held up to the face
ph = L.build_phone()
root, M = ph['root'], ph['mats']
PHONE_POS = Vector((-0.030, -0.455, -0.038))
R0 = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).transposed()          # screen toward +Y, top up
PHONE_R = (Matrix.Rotation(math.radians(-4), 3, 'Z') @ Matrix.Rotation(math.radians(10), 3, 'X') @ R0)
PHONE_M = Matrix.Translation(PHONE_POS) @ PHONE_R.to_4x4()
root.matrix_world = PHONE_M
BUTTON = PHONE_M @ Vector((L.PW / 2, L.BUTTON_Y, 0))
PILL = PHONE_M @ Vector((0, L.PH / 2 - 8.7 * MM, L.PD / 2 + 0.3 * MM))
OUTWARD = (PHONE_R @ Vector((1, 0, 0))).normalized()                   # out of the right edge


def press(f):
    """0..1 pressed-in amount: two quick clicks."""
    p = 0.0
    for a in (F_CLICK1, F_CLICK2):
        p = max(p, smooth(f, a - 1, a + 1.5) * (1 - smooth(f, a + 2, a + 5)))
    return p


btn = ph['button']
bx0 = btn.location.x
L.bake(btn, N, loc=lambda f: (bx0 - 0.42 * MM * press(f), btn.location.y, btn.location.z))

# the glint: light leaks from the seam around the button and a small amber flash kisses the frame
glint_mat, glint_em, _ = L.emit('glint', L.AMBER, 0.0, blend=False)
ph['button_slot'].data.materials[0] = glint_mat


def glint(f):
    g = 0.0
    for a in (F_CLICK1, F_CLICK2):
        if f >= a - 1:
            g = max(g, smooth(f, a - 1, a + 0.5) * math.exp(-max(0.0, f - a - 0.5) / 1.5))
    return g


L.bake_prop(glint_em.inputs['Strength'], 'default_value', N, lambda f: 0.002 + 34 * glint(f))
flash = L.point_light('glint_light', BUTTON + OUTWARD * 6 * MM, 0.0, L.AMBER, radius=2 * MM, shadow=False)
L.bake_prop(flash.data, 'energy', N, lambda f: 0.006 * glint(f))
# ------------------------------------------------------------------ the scan: a faint cone, then the dots
AIM = NOSE + Vector((0, 0.012, 0.012))
beam_len = (AIM - PILL).length + 0.02
beam_mat, beam_em, beam_mix = L.emit('beam', L.hexlin('#FFE3B0'), 1.6, 0.0)
nt = beam_mat.node_tree
tc = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(tc.outputs['Object'], sep.inputs[0])
grow = nt.nodes.new('ShaderNodeValue')                      # keyed: how far the cone has reached, metres
edge = nt.nodes.new('ShaderNodeMapRange')                   # 1 behind the front, 0 ahead of it
edge.interpolation_type = 'SMOOTHSTEP'
nt.links.new(sep.outputs['Z'], edge.inputs['Value'])
sub = nt.nodes.new('ShaderNodeMath')
sub.operation = 'SUBTRACT'
sub.inputs[1].default_value = 0.05
nt.links.new(grow.outputs[0], sub.inputs[0])
nt.links.new(sub.outputs[0], edge.inputs['From Min'])
nt.links.new(grow.outputs[0], edge.inputs['From Max'])
edge.inputs['To Min'].default_value = 1.0
edge.inputs['To Max'].default_value = 0.0
fall = nt.nodes.new('ShaderNodeMapRange')                   # brighter near the phone
fall.interpolation_type = 'SMOOTHSTEP'
fall.inputs['From Min'].default_value = 0.02
fall.inputs['From Max'].default_value = beam_len - 0.03
fall.inputs['To Min'].default_value = 1.0
fall.inputs['To Max'].default_value = 0.0
nt.links.new(sep.outputs['Z'], fall.inputs['Value'])
lw = nt.nodes.new('ShaderNodeLayerWeight')
lw.inputs['Blend'].default_value = 0.5
inv = nt.nodes.new('ShaderNodeMath')
inv.operation = 'SUBTRACT'
inv.inputs[0].default_value = 1.0
nt.links.new(lw.outputs['Facing'], inv.inputs[1])
pw = nt.nodes.new('ShaderNodeMath')
pw.operation = 'POWER'
pw.inputs[1].default_value = 1.6
nt.links.new(inv.outputs[0], pw.inputs[0])
m1 = nt.nodes.new('ShaderNodeMath')
m1.operation = 'MULTIPLY'
nt.links.new(pw.outputs[0], m1.inputs[0])
nt.links.new(edge.outputs['Result'], m1.inputs[1])
m2 = nt.nodes.new('ShaderNodeMath')
m2.operation = 'MULTIPLY'
nt.links.new(m1.outputs[0], m2.inputs[0])
nt.links.new(fall.outputs['Result'], m2.inputs[1])
m3 = nt.nodes.new('ShaderNodeMath')
m3.operation = 'MULTIPLY'
m3.inputs[1].default_value = 0.0                            # keyed: overall opacity
nt.links.new(m2.outputs[0], m3.inputs[0])
nt.links.new(m3.outputs[0], beam_mix.inputs['Fac'])
mb = MB()
mb.cyl((0, 0, beam_len / 2), 0.004, beam_len, beam_mat, seg=64, r2=0.105)
for fc in [fc for fc in mb.bm.faces if len(fc.verts) > 4]:
    mb.bm.faces.remove(fc)                                  # no end caps: only the soft mantle
beam = mb.finish('beam', weighted=False)
beam.location = PILL
beam.rotation_euler = (AIM - PILL).to_track_quat('Z', 'Y').to_euler()
beam.visible_shadow = False
L.bake_prop(grow.outputs[0], 'default_value', N, lambda f: (beam_len + 0.06) * L.ease_out(f, F_SCAN - 1, F_SCAN + 9, 2))
L.bake_prop(m3.inputs[1], 'default_value', N,
            lambda f: 0.15 * smooth(f, F_SCAN - 1, F_SCAN + 3) * (0.92 + 0.08 * math.sin(f * 0.9)) * (1 + 0.5 * smooth(f, F_THIRTY - 3, F_THIRTY + 4)))
L.bake_hide(beam, N, lambda f: f >= F_SCAN - 1)
# the emitter in the pill lights up too
pill_mat, pill_em, _ = L.emit('pill_emitter', L.hexlin('#FFD9A0'), 0.0, blend=False)
mb = MB()
mb.cyl((0, 0, 0), 1.3 * MM, 0.05 * MM, pill_mat, seg=20)
pe = mb.finish('pill_emitter', parent=root, weighted=False)
pe.location = (0, L.PH / 2 - 8.7 * MM, L.PD / 2 + 0.06 * MM)
L.bake_prop(pill_em.inputs['Strength'], 'default_value', N, lambda f: 40 * smooth(f, F_SCAN - 1, F_SCAN + 2))


def build_dots():
    """Project a dense hexagonal dot grid from the phone onto the bust; every hit becomes a tiny disc on the skin."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = bust.evaluated_get(dg)
    me = ev.to_mesh()
    verts = [v.co.copy() for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    bvh = BVHTree.FromPolygons(verts, polys)
    axis = (AIM - PILL).normalized()
    u = axis.cross(Vector((0, 0, 1))).normalized()
    v = u.cross(axis).normalized()
    step = 0.0074                               # radians between neighbouring dots: about 2.5 mm on the face
    co, uvs, loops = [], [], []
    n = 0
    R = 0.62 * MM
    rows = int(0.52 / step)
    for j in range(-rows, rows + 1):
        for i in range(-rows, rows + 1):
            a = (i + 0.5 * (j & 1)) * step + (L.hash01(i * 131 + j, 1) - 0.5) * step * 0.35
            b = j * step * 0.866 + (L.hash01(i * 131 + j, 2) - 0.5) * step * 0.35
            if a * a / 0.36 ** 2 + b * b / 0.50 ** 2 > 1:
                continue
            d = (axis + math.tan(a) * u + math.tan(b) * v).normalized()
            hit, nrm, _, dist = bvh.ray_cast(PILL, d, 1.2)
            if hit is None or hit.z < -0.172 or nrm.dot(d) > -0.08:
                continue
            # a hexagon lying on the surface
            t1 = nrm.cross(Vector((0.31, 0.2, 0.93))).normalized()
            t2 = nrm.cross(t1)
            c = hit + nrm * 0.25 * MM
            r = R * (0.85 + 0.4 * L.hash01(n, 3))
            for k in range(6):
                ang = math.pi / 3 * k
                co.extend(c + r * (math.cos(ang) * t1 + math.sin(ang) * t2))
            reach = (hit - NOSE).length
            uvs.append((reach, L.hash01(n, 5)))
            n += 1
    me = bpy.data.meshes.new('dots')
    me.vertices.add(n * 6)
    me.vertices.foreach_set('co', co)
    me.loops.add(n * 6)
    me.loops.foreach_set('vertex_index', np.arange(n * 6, dtype=np.int32))
    me.polygons.add(n)
    me.polygons.foreach_set('loop_start', np.arange(0, n * 6, 6, dtype=np.int32))
    me.polygons.foreach_set('loop_total', np.full(n, 6, dtype=np.int32))
    uvl = me.uv_layers.new(name='UVMap')
    uvl.data.foreach_set('uv', np.repeat(np.array(uvs, dtype=np.float32), 6, axis=0).ravel())
    me.update(calc_edges=True)
    o = bpy.data.objects.new('dots', me)
    L.link(o)
    o.visible_shadow = False
    print('dots:', n)
    return o, max(x[0] for x in uvs)


dots, REACH = build_dots()
dot_mat, dot_em, _ = L.emit('dot', L.hexlin('#FFE2B4'), 1.0, blend=False)
nt = dot_mat.node_tree
uv = nt.nodes.new('ShaderNodeUVMap')
sp = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(uv.outputs['UV'], sp.inputs[0])
front = nt.nodes.new('ShaderNodeValue')                    # keyed: radius of the bloom from the nose, metres
tm = nt.nodes.new('ShaderNodeValue')                       # keyed: time in frames
d = nt.nodes.new('ShaderNodeMath')                         # how far behind the front this dot is
d.operation = 'SUBTRACT'
nt.links.new(front.outputs[0], d.inputs[0])
nt.links.new(sp.outputs['X'], d.inputs[1])
on = nt.nodes.new('ShaderNodeMapRange')
on.inputs['From Min'].default_value = 0.0
on.inputs['From Max'].default_value = 0.006
nt.links.new(d.outputs[0], on.inputs['Value'])
crest = nt.nodes.new('ShaderNodeMapRange')                 # the leading edge burns brighter
crest.inputs['From Min'].default_value = 0.0
crest.inputs['From Max'].default_value = 0.035
crest.inputs['To Min'].default_value = 7.0
crest.inputs['To Max'].default_value = 1.0
nt.links.new(d.outputs[0], crest.inputs['Value'])
ph_ = nt.nodes.new('ShaderNodeMath')                       # shimmer: each dot breathes at its own phase
ph_.operation = 'MULTIPLY_ADD'
ph_.inputs[1].default_value = 43.0
nt.links.new(sp.outputs['Y'], ph_.inputs[0])
ts = nt.nodes.new('ShaderNodeMath')
ts.operation = 'MULTIPLY'
ts.inputs[1].default_value = 0.42
nt.links.new(tm.outputs[0], ts.inputs[0])
nt.links.new(ts.outputs[0], ph_.inputs[2])
sn = nt.nodes.new('ShaderNodeMath')
sn.operation = 'SINE'
nt.links.new(ph_.outputs[0], sn.inputs[0])
sh = nt.nodes.new('ShaderNodeMapRange')
sh.inputs['From Min'].default_value = -1
sh.inputs['From Max'].default_value = 1
sh.inputs['To Min'].default_value = 0.35
sh.inputs['To Max'].default_value = 1.5
nt.links.new(sn.outputs[0], sh.inputs['Value'])
k1 = nt.nodes.new('ShaderNodeMath')
k1.operation = 'MULTIPLY'
nt.links.new(on.outputs['Result'], k1.inputs[0])
nt.links.new(crest.outputs['Result'], k1.inputs[1])
k2 = nt.nodes.new('ShaderNodeMath')
k2.operation = 'MULTIPLY'
nt.links.new(k1.outputs[0], k2.inputs[0])
nt.links.new(sh.outputs['Result'], k2.inputs[1])
k3 = nt.nodes.new('ShaderNodeMath')
k3.operation = 'MULTIPLY'
k3.inputs[1].default_value = 11.0                          # overall dot brightness
nt.links.new(k2.outputs[0], k3.inputs[0])
nt.links.new(k3.outputs[0], dot_em.inputs['Strength'])
dots.data.materials.append(dot_mat)
BLOOM_END = F_THIRTY + 15
L.bake_prop(front.outputs[0], 'default_value', N, lambda f: -0.001 + (REACH + 0.05) * L.ease_out(f, F_THIRTY - 1, BLOOM_END, 1.7))
L.bake_prop(tm.outputs[0], 'default_value', N, lambda f: float(f))
L.bake_hide(dots, N, lambda f: f >= F_THIRTY - 1)
# the dots light the skin a little
dot_fill = L.area_light('dot_fill', PILL + Vector((0, 0.02, 0)), AIM, 0.05, 0.0, color=L.hexlin('#FFDCA8'), shadow=False)
L.bake_prop(dot_fill.data, 'energy', N, lambda f: 0.55 * smooth(f, F_THIRTY, BLOOM_END))

# ------------------------------------------------------------------ light: the person sits in darkness
T_HEAD = Vector((0.0, -0.03, -0.004))
key = L.area_light('key', (-0.55, -0.60, 0.45), T_HEAD, 0.5, 13.0, color=L.hexlin('#FFD9B0'))
rim = L.area_light('rim', (0.5, 0.55, 0.25), T_HEAD, 0.3, 34, color=L.BLUE, size_y=0.7)
rim2 = L.area_light('rim2', (-0.45, 0.5, 0.35), T_HEAD, 0.2, 10, color=L.hexlin('#FFD0A0'), shadow=False)
screen = L.area_light('screen', PHONE_M @ Vector((0, 0, 0.012)), AIM, 0.07, 0.14, color=L.hexlin('#E9E2D8'), size_y=0.14, shadow=False)
# macro light on the button: a soft strip so the titanium edge and the button catch a long highlight
def macro_lights(f):
    return 1 - smooth(f, 30, 58)


btn_key = L.area_light('btn_key', BUTTON + Vector((-0.20, -0.16, 0.16)), BUTTON, 0.18, 0.5, color=L.WARM, size_y=0.3)
# a strip where the titanium band mirrors it toward the lens, and a soft box that puts a sheen on the back glass
btn_strip = L.area_light('btn_strip', BUTTON + 0.26 * Vector((-0.744, 0.624, -0.10)), BUTTON, 0.035, 1.3, color=L.WARM, size_y=0.34)
btn_sheen = L.area_light('btn_sheen', BUTTON + 0.42 * Vector((0.744, -0.624, -0.30)), BUTTON, 0.16, 2.4, color=L.hexlin('#FFE4C4'), size_y=0.26)
btn_rim = L.area_light('btn_rim', BUTTON + Vector((0.02, 0.22, 0.12)), BUTTON, 0.06, 0.35, color=L.BLUE, size_y=0.25)
for lt_, e in ((btn_key, 0.5), (btn_strip, 1.3), (btn_sheen, 0.55), (btn_rim, 0.35)):
    lt_.data.use_shadow = False
    L.bake_prop(lt_.data, 'energy', N, lambda f, e=e: e * macro_lights(f))
L.bake_prop(key.data, 'energy', N, lambda f: 13.0 * (1 - 0.5 * smooth(f, F_THIRTY - 4, BLOOM_END)))


for lt_ in (key, rim):                      # a half-metre subject does not need 50-micron shadow texels
    lt_.data.shadow_maximum_resolution = 0.0008
for lt_ in (rim2, screen, dot_fill, flash):
    lt_.data.use_shadow = False

# ------------------------------------------------------------------ camera
C0 = BUTTON + Vector((-0.062, -0.052, 0.020))             # macro: three-quarter on the right edge
C0b = BUTTON + Vector((-0.050, -0.060, 0.016))
C1 = Vector((0.075, -0.925, 0.112))                       # behind the phone, the person beyond it


def orbit(p, deg, about=T_HEAD):
    return about + Matrix.Rotation(math.radians(deg), 3, 'Z') @ (p - about)


def cam_pos(f):
    swing = smoother(f, 24, 66)
    p0 = L.vlerp(C0, C0b, ramp(f, 0, 30))
    arc = 0.10 * ramp(f, 58, 104) + 0.90 * smoother(f, 100, N + 26)     # hold on the phone, then travel round the face
    p1 = orbit(C1, 30 * arc)
    p1 = T_HEAD + (p1 - T_HEAD) * (1 - 0.12 * arc) + Vector((0, 0, -0.06 * arc))
    p = L.vlerp(p0, p1, swing)
    # bow the path outward so the swing is an arc behind the phone, not a straight cut across it
    p += Vector((-0.03, -0.10, 0.03)) * math.sin(math.pi * swing) * 0.6
    return p


def cam_target(f):
    swing = smoother(f, 26, 62)
    return L.vlerp(BUTTON + Vector((0, 0, -1.5 * MM)), T_HEAD, swing)


def cam_focus(f):
    rack = smoother(f, 34, 64)
    return L.vlerp(BUTTON, NOSE + Vector((0, 0.03, 0)), rack)


cam = L.camera(scene, lens=60, fstop=2.8, clip=(0.01, 20))
L.bake_camera(cam, N, cam_pos, cam_target, focus=cam_focus,
              fstop=lambda f: lerp(11, 5.0, smoother(f, 28, 60)))

# ------------------------------------------------------------------ markers and render
L.write_markers(scene, SHOT, N, {
    'button': lambda f: BUTTON,
    'face': lambda f: NOSE,
    'phone_top': lambda f: PILL,
})
L.render(scene, args, N)
