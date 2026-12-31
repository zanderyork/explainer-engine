"""Shared helpers for the `ins` shots of the tap-to-pay reel (faceid, vault, swipe).

Everything is procedural and in real units (metres; MM = one millimetre). A shot script builds its scene from an
empty file with these helpers, bakes its animation as one key per frame, writes the marker tracks and renders PNGs.
"""
import argparse
import json
import math
import os
import sys

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
STUDIO = os.path.join(REPO, 'studio')
W, H, FPS = 1080, 1920, 30
MM = 0.001
STAGE_CY = 815  # the look-at target lands here (stage centre), not at the frame centre

FONT_SANS = '/System/Library/Fonts/Helvetica.ttc'
FONT_MONO = '/System/Library/Fonts/SFNSMono.ttf'


def hexlin(h, a=1.0):
    """sRGB hex -> scene-linear RGBA."""
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, a)


AMBER = hexlin('#F5B437')
BLUE = hexlin('#4C8DFF')
RED = hexlin('#FF5A4F')
GREEN = hexlin('#3DDC84')
WARM = hexlin('#FFE9CF')
# World colour seen by the camera. Through AgX (medium-high contrast) it renders as about #030405; ins_encode.sh
# lifts the blacks at encode time so the finished mp4 sits on the reel's flat background #0B0B0E.
BG = (0.0049, 0.0049, 0.0066, 1.0)


# ------------------------------------------------------------------ arguments / easing

def parse_args(shot):
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument('--frames', nargs=2, type=int, help='inclusive shot-local range')
    p.add_argument('--still', nargs='+', type=int, help='render only these frames')
    p.add_argument('--scale', type=int, default=100)
    p.add_argument('--out', default=os.path.join(STUDIO, 'out', 'blender', shot))
    p.add_argument('--samples', type=int)
    p.add_argument('--engine', default='EEVEE')
    p.add_argument('--no-render', action='store_true', help='build and write markers only')
    p.add_argument('--save', help='also save the .blend here')
    return p.parse_args(argv)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def ramp(f, a, b):
    return clamp((f - a) / (b - a)) if b != a else (1.0 if f >= a else 0.0)


def smooth(f, a, b):
    t = ramp(f, a, b)
    return t * t * (3 - 2 * t)


def smoother(f, a, b):
    t = ramp(f, a, b)
    return t * t * t * (t * (6 * t - 15) + 10)


def ease_out(f, a, b, p=3):
    return 1 - (1 - ramp(f, a, b)) ** p


def ease_in(f, a, b, p=3):
    return ramp(f, a, b) ** p


def back_out(f, a, b, s=1.4):
    t = ramp(f, a, b) - 1
    return t * t * ((s + 1) * t + s) + 1


def hash01(i, salt=0.0):
    x = math.sin(i * 127.1 + salt * 311.7) * 43758.5453
    return x - math.floor(x)


def vlerp(a, b, t):
    return Vector(a).lerp(Vector(b), t)


# ------------------------------------------------------------------ scene / render

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    return bpy.context.scene


def setup_render(scene, args, frames, samples=32, mb_steps=2, shutter=0.4, exposure=0.0):
    r = scene.render
    r.resolution_x, r.resolution_y = W, H
    r.resolution_percentage = args.scale
    r.fps = FPS
    scene.frame_start, scene.frame_end = 0, frames - 1
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.compression = 15
    r.film_transparent = False
    r.use_motion_blur = True
    r.motion_blur_shutter = shutter
    vs = scene.view_settings
    vs.view_transform = 'AgX'
    try:
        vs.look = 'AgX - Medium High Contrast'
    except TypeError:
        pass
    vs.exposure = exposure
    n = args.samples or samples
    if args.engine.upper() == 'CYCLES':
        r.engine = 'CYCLES'
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'METAL'
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == 'METAL'
        c = scene.cycles
        c.device = 'GPU'
        c.samples = n
        c.use_adaptive_sampling = True
        c.adaptive_threshold = 0.03
        c.use_denoising = True
        c.denoiser = 'OPENIMAGEDENOISE'
        c.max_bounces = 6
        c.diffuse_bounces = 2
        c.glossy_bounces = 4
        c.transmission_bounces = 6
        c.transparent_max_bounces = 8
        c.caustics_reflective = False
        c.caustics_refractive = False
        c.sample_clamp_indirect = 4
        r.use_persistent_data = True
    else:
        r.engine = 'BLENDER_EEVEE'
        e = scene.eevee
        e.taa_render_samples = n
        e.use_raytracing = True
        e.ray_tracing_method = 'SCREEN'
        o = e.ray_tracing_options
        o.resolution_scale = '1'
        o.screen_trace_quality = 0.5
        o.use_denoise = True
        o.trace_max_roughness = 0.6
        o.screen_trace_thickness = 0.002
        e.use_fast_gi = True
        e.fast_gi_method = 'GLOBAL_ILLUMINATION'
        e.fast_gi_distance = 0.0
        e.use_shadows = True
        e.shadow_ray_count = 2
        e.shadow_step_count = 6
        e.use_bokeh_jittered = True
        e.bokeh_overblur = 8
        e.bokeh_max_size = 200
        e.motion_blur_steps = mb_steps
        e.use_volumetric_shadows = False
        e.volumetric_tile_size = '4'
        e.volumetric_samples = 64
        e.gi_cubemap_resolution = '1024'
        e.use_overscan = True
        e.overscan_size = 6
    return scene


def setup_compositor(scene, bloom=0.5, threshold=1.2, size=0.55, saturation=1.0):
    """Bloom on everything brighter than `threshold` (screens, energy)."""
    ng = bpy.data.node_groups.new('ins_comp', 'CompositorNodeTree')
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new('CompositorNodeRLayers')
    rl.scene = scene
    gl = ng.nodes.new('CompositorNodeGlare')
    gl.inputs['Type'].default_value = 'Bloom'
    gl.inputs['Quality'].default_value = 'High'
    gl.inputs['Threshold'].default_value = threshold
    gl.inputs['Smoothness'].default_value = 0.4
    gl.inputs['Strength'].default_value = bloom
    gl.inputs['Saturation'].default_value = saturation
    gl.inputs['Size'].default_value = size
    out = ng.nodes.new('NodeGroupOutput')
    ng.links.new(rl.outputs['Image'], gl.inputs['Image'])
    ng.links.new(gl.outputs['Image'], out.inputs[0])
    scene.compositing_node_group = ng
    scene.render.use_compositing = True
    return gl


def setup_world(scene, boxes=(), bg=BG, ambient=0.0):
    """Flat near-black to the camera; a procedural softbox studio to reflections and bounce light.

    boxes: (direction, half-angle in degrees, softness in degrees, linear rgb, strength).
    """
    w = bpy.data.worlds.new('ins_world')
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    mix = nt.nodes.new('ShaderNodeMixShader')
    lp = nt.nodes.new('ShaderNodeLightPath')
    cam = nt.nodes.new('ShaderNodeBackground')
    cam.inputs['Color'].default_value = bg
    env = nt.nodes.new('ShaderNodeBackground')
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    acc = None
    for d, half, soft, col, strength in boxes:
        dot = nt.nodes.new('ShaderNodeVectorMath')
        dot.operation = 'DOT_PRODUCT'
        dot.inputs[1].default_value = Vector(d).normalized()
        nt.links.new(geo.outputs['Incoming'], dot.inputs[0])
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.interpolation_type = 'SMOOTHSTEP'
        # Incoming points back along the view ray, so the box sits where dot(-incoming, d) is high.
        mr.inputs['From Min'].default_value = -math.cos(math.radians(half + soft))
        mr.inputs['From Max'].default_value = -math.cos(math.radians(max(0.1, half - soft)))
        mr.inputs['To Min'].default_value = 0
        mr.inputs['To Max'].default_value = 1
        nt.links.new(dot.outputs['Value'], mr.inputs['Value'])
        inv = nt.nodes.new('ShaderNodeMath')
        inv.operation = 'SUBTRACT'
        inv.inputs[0].default_value = 1.0
        nt.links.new(mr.outputs['Result'], inv.inputs[1])
        sc = nt.nodes.new('ShaderNodeVectorMath')
        sc.operation = 'SCALE'
        sc.inputs[0].default_value = (col[0] * strength, col[1] * strength, col[2] * strength)
        nt.links.new(inv.outputs['Value'], sc.inputs['Scale'])
        if acc is None:
            acc = sc.outputs['Vector']
        else:
            add = nt.nodes.new('ShaderNodeVectorMath')
            add.operation = 'ADD'
            nt.links.new(acc, add.inputs[0])
            nt.links.new(sc.outputs['Vector'], add.inputs[1])
            acc = add.outputs['Vector']
    if acc is not None:
        add = nt.nodes.new('ShaderNodeVectorMath')
        add.operation = 'ADD'
        add.inputs[1].default_value = (ambient, ambient, ambient)
        nt.links.new(acc, add.inputs[0])
        nt.links.new(add.outputs['Vector'], env.inputs['Color'])
    else:
        env.inputs['Color'].default_value = (ambient, ambient, ambient, 1)
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
    nt.links.new(env.outputs[0], mix.inputs[1])
    nt.links.new(cam.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    scene.world = w
    w['env'] = env.name
    return w


def link(obj, parent=None):
    bpy.context.scene.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    o.location = loc
    o.empty_display_size = 0.005
    return link(o, parent)


def _soft(l):
    """EEVEE shadow settings that hold up at millimetre scale."""
    l.use_shadow_jitter = True
    l.shadow_jitter_overblur = 10
    l.shadow_maximum_resolution = 0.00005
    l.shadow_filter_radius = 1.5


def area_light(name, loc, target, size, power, color=WARM, size_y=None, spread=None, parent=None, shadow=True):
    l = bpy.data.lights.new(name, 'AREA')
    l.shape = 'RECTANGLE' if size_y else 'SQUARE'
    l.size = size
    if size_y:
        l.size_y = size_y
    l.energy = power
    l.color = color[:3]
    l.use_shadow = shadow
    _soft(l)
    if spread is not None:
        l.spread = math.radians(spread)
    o = bpy.data.objects.new(name, l)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return link(o, parent)


def point_light(name, loc, power, color=AMBER, radius=0.002, parent=None, shadow=True):
    l = bpy.data.lights.new(name, 'POINT')
    l.energy = power
    l.color = color[:3]
    l.shadow_soft_size = radius
    l.use_shadow = shadow
    _soft(l)
    o = bpy.data.objects.new(name, l)
    o.location = loc
    return link(o, parent)


def spot_light(name, loc, target, power, color=WARM, angle=40, blend=0.6, radius=0.01, parent=None):
    l = bpy.data.lights.new(name, 'SPOT')
    l.energy = power
    l.color = color[:3]
    l.spot_size = math.radians(angle)
    l.spot_blend = blend
    l.shadow_soft_size = radius
    _soft(l)
    o = bpy.data.objects.new(name, l)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return link(o, parent)


# ------------------------------------------------------------------ materials

def _nt(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes.get('Principled BSDF')


def pbr(name, color, metallic=0.0, rough=0.5, micro=None, bump=None, coat=0.0, coat_rough=0.05, emission=None,
        emission_strength=0.0, aniso=0.0, spec=0.5, transmission=0.0, ior=1.5, alpha=1.0):
    """Principled material. micro=(scale, amount): roughness breakup. bump=(scale, strength): fine surface noise."""
    m, nt, b = _nt(name)
    col = hexlin(color) if isinstance(color, str) else color
    b.inputs['Base Color'].default_value = col
    b.inputs['Metallic'].default_value = metallic
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = coat_rough
    b.inputs['Anisotropic'].default_value = aniso
    b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Transmission Weight'].default_value = transmission
    b.inputs['IOR'].default_value = ior
    b.inputs['Alpha'].default_value = alpha
    if emission is not None:
        b.inputs['Emission Color'].default_value = emission
        b.inputs['Emission Strength'].default_value = emission_strength
    tc = nt.nodes.new('ShaderNodeTexCoord')
    if micro:
        n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = micro[0]
        n.inputs['Detail'].default_value = 5
        n.inputs['Roughness'].default_value = 0.6
        nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = 0.3
        mr.inputs['From Max'].default_value = 0.7
        mr.inputs['To Min'].default_value = max(0.0, rough - micro[1])
        mr.inputs['To Max'].default_value = min(1.0, rough + micro[1])
        nt.links.new(n.outputs['Fac'], mr.inputs['Value'])
        nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = bump[0]
        n.inputs['Detail'].default_value = 3
        nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump[1]
        bp.inputs['Distance'].default_value = 0.0001
        nt.links.new(n.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def brushed(name, color, rough=0.32, axis='Y', scale=900, stretch=60, amount=0.12, bump=0.25):
    """Brushed / bead-blasted metal: noise stretched along one object axis drives roughness and a fine bump."""
    m, nt, b = _nt(name)
    b.inputs['Base Color'].default_value = hexlin(color) if isinstance(color, str) else color
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = rough
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    s = [1.0, 1.0, 1.0]
    s['XYZ'.index(axis)] = 1.0 / stretch
    mp.inputs['Scale'].default_value = s
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = 4
    nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.3
    mr.inputs['From Max'].default_value = 0.7
    mr.inputs['To Min'].default_value = rough - amount
    mr.inputs['To Max'].default_value = rough + amount
    nt.links.new(n.outputs['Fac'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = bump
    bp.inputs['Distance'].default_value = 0.00005
    nt.links.new(n.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def emit(name, color, strength=5.0, alpha=1.0, blend=True):
    """Pure emitter with keyable Strength / Alpha. Returns (material, emission node, transparency mix node).

    blend=False makes it opaque (writes depth), for emitters that sit on or inside see-through bodies."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = color
    em.inputs['Strength'].default_value = strength
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    mix.inputs['Fac'].default_value = alpha
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    if blend:
        m.surface_render_method = 'BLENDED'
        m.use_transparency_overlap = True
    else:
        nt.links.new(em.outputs[0], out.inputs['Surface'])
    m.use_backface_culling = False
    return m, em, mix


def floor(name='floor', z=0.0, size=6.0, fade=(0.25, 0.9), color=(0.012, 0.012, 0.014, 1), rough=0.22, bg=BG,
          center=(0, 0)):
    """Glossy dark studio floor that dissolves into the flat background colour away from `center`."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = (center[0], center[1], z)
    m, nt, b = _nt(name + '_mat')
    b.inputs['Base Color'].default_value = color
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.6
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 40
    n.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = rough - 0.06
    mr.inputs['To Max'].default_value = rough + 0.10
    nt.links.new(n.outputs['Fac'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    ln = nt.nodes.new('ShaderNodeVectorMath')
    ln.operation = 'LENGTH'
    nt.links.new(tc.outputs['Object'], ln.inputs[0])
    fr = nt.nodes.new('ShaderNodeMapRange')
    fr.interpolation_type = 'SMOOTHSTEP'
    fr.inputs['From Min'].default_value = fade[0]
    fr.inputs['From Max'].default_value = fade[1]
    nt.links.new(ln.outputs['Value'], fr.inputs['Value'])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = bg
    mix = nt.nodes.new('ShaderNodeMixShader')
    out = nt.nodes.get('Material Output')
    nt.links.new(fr.outputs['Result'], mix.inputs['Fac'])
    nt.links.new(b.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    me.materials.append(m)
    return link(o)


# ------------------------------------------------------------------ geometry

def rrect(w, h, r, seg=10, cx=0.0, cy=0.0):
    """Rounded-rectangle outline, counter-clockwise, as (x, y) points."""
    r = min(r, w / 2 - 1e-7, h / 2 - 1e-7)
    pts = []
    for (sx, sy, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ox, oy = cx + sx * (w / 2 - r), cy + sy * (h / 2 - r)
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((ox + r * math.cos(a), oy + r * math.sin(a)))
    return pts


def circle(r, seg=32, cx=0.0, cy=0.0):
    return [(cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]


class MB:
    """Accumulates primitives into one mesh with per-face materials. All sizes in metres."""

    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []

    def mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def _tag(self, faces, mat):
        i = self.mi(mat)
        for f in faces:
            f.material_index = i
            f.smooth = True

    def _faces_of(self, verts):
        s = set()
        for v in verts:
            s.update(v.link_faces)
        return s

    def box(self, c, size, mat, rot=None):
        M = Matrix.Translation(c)
        if rot is not None:
            M = M @ rot
        M = M @ Matrix.Diagonal((size[0], size[1], size[2], 1))
        r = bmesh.ops.create_cube(self.bm, size=1.0, matrix=M)
        self._tag(self._faces_of(r['verts']), mat)

    def cyl(self, c, r, h, mat, seg=32, axis='Z', r2=None, rot=None):
        M = Matrix.Translation(c)
        if rot is not None:
            M = M @ rot
        if axis == 'X':
            M = M @ Matrix.Rotation(math.pi / 2, 4, 'Y')
        elif axis == 'Y':
            M = M @ Matrix.Rotation(math.pi / 2, 4, 'X')
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r,
                                    radius2=r if r2 is None else r2, depth=h, matrix=M)
        self._tag(self._faces_of(res['verts']), mat)

    def prism(self, pts, z0, z1, mat, M=None):
        """Extrude a 2D outline between z0 and z1 (n-gon caps)."""
        bm = self.bm
        lo = [bm.verts.new((x, y, z0)) for x, y in pts]
        hi = [bm.verts.new((x, y, z1)) for x, y in pts]
        n = len(pts)
        faces = [bm.faces.new(list(reversed(lo))), bm.faces.new(hi)]
        for i in range(n):
            j = (i + 1) % n
            faces.append(bm.faces.new((lo[i], lo[j], hi[j], hi[i])))
        if M is not None:
            bmesh.ops.transform(bm, matrix=M, verts=lo + hi)
        self._tag(faces, mat)
        return faces

    def ring(self, outer, inner, z0, z1, mat, M=None):
        """Solid between two outlines with the same point count."""
        bm = self.bm
        n = len(outer)
        ol = [bm.verts.new((x, y, z0)) for x, y in outer]
        oh = [bm.verts.new((x, y, z1)) for x, y in outer]
        il = [bm.verts.new((x, y, z0)) for x, y in inner]
        ih = [bm.verts.new((x, y, z1)) for x, y in inner]
        faces = []
        for i in range(n):
            j = (i + 1) % n
            faces.append(bm.faces.new((ol[i], ol[j], oh[j], oh[i])))
            faces.append(bm.faces.new((il[j], il[i], ih[i], ih[j])))
            faces.append(bm.faces.new((oh[i], oh[j], ih[j], ih[i])))
            faces.append(bm.faces.new((ol[j], ol[i], il[i], il[j])))
        if M is not None:
            bmesh.ops.transform(bm, matrix=M, verts=ol + oh + il + ih)
        self._tag(faces, mat)
        return faces

    def tube(self, path, r, mat, seg=8, closed=False):
        """Round tube along a 3D polyline."""
        bm = self.bm
        pts = [Vector(p) for p in path]
        n = len(pts)
        rings = []
        up = Vector((0, 0, 1))
        for i, p in enumerate(pts):
            a = pts[(i - 1) % n] if (closed or i > 0) else p
            b = pts[(i + 1) % n] if (closed or i < n - 1) else p
            t = (b - a).normalized()
            if abs(t.dot(up)) > 0.98:
                up = Vector((1, 0, 0))
            u = t.cross(up).normalized()
            v = t.cross(u).normalized()
            rings.append([bm.verts.new(p + r * (math.cos(2 * math.pi * k / seg) * u + math.sin(2 * math.pi * k / seg) * v))
                          for k in range(seg)])
        faces = []
        m = n if closed else n - 1
        for i in range(m):
            a, b = rings[i], rings[(i + 1) % n]
            for k in range(seg):
                l = (k + 1) % seg
                faces.append(bm.faces.new((a[k], a[l], b[l], b[k])))
        if not closed:
            faces.append(bm.faces.new(list(reversed(rings[0]))))
            faces.append(bm.faces.new(rings[-1]))
        self._tag(faces, mat)
        bmesh.ops.recalc_face_normals(bm, faces=faces)

    def finish(self, name, bevel=None, seg=2, parent=None, loc=(0, 0, 0), angle=30, smooth=True, weighted=True):
        me = bpy.data.meshes.new(name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        o = bpy.data.objects.new(name, me)
        o.location = loc
        link(o, parent)
        if not smooth:
            for p in me.polygons:
                p.use_smooth = False
        if bevel:
            b = o.modifiers.new('bevel', 'BEVEL')
            b.width = bevel
            b.segments = seg
            b.limit_method = 'ANGLE'
            b.angle_limit = math.radians(angle)
            b.harden_normals = False
            b.miter_outer = 'MITER_ARC'
        if weighted and smooth:
            wn = o.modifiers.new('wn', 'WEIGHTED_NORMAL')
            wn.keep_sharp = True
            wn.weight = 100
        return o


def solid(name, mat, bevel=None, seg=2, parent=None, loc=(0, 0, 0), **kw):
    """One-primitive shortcut: solid('x', mat, box=(c, size)) | cyl=(c, r, h) | prism=(pts, z0, z1) | ring=(...)."""
    mb = MB()
    if 'box' in kw:
        mb.box(kw['box'][0], kw['box'][1], mat)
    if 'cyl' in kw:
        c = kw['cyl']
        mb.cyl(c[0], c[1], c[2], mat, seg=kw.get('segs', 48), axis=kw.get('axis', 'Z'))
    if 'prism' in kw:
        mb.prism(kw['prism'][0], kw['prism'][1], kw['prism'][2], mat)
    if 'ring' in kw:
        mb.ring(kw['ring'][0], kw['ring'][1], kw['ring'][2], kw['ring'][3], mat)
    return mb.finish(name, bevel=bevel, seg=seg, parent=parent, loc=loc)


_fonts = {}


def font(path):
    if path not in _fonts:
        _fonts[path] = bpy.data.fonts.load(path)
    return _fonts[path]


def text(name, body, size, mat, fontpath=FONT_MONO, extrude=0.0, parent=None, loc=(0, 0, 0), rot=(0, 0, 0),
         align='CENTER', spacing=1.0, bevel=0.0):
    """Text object, centred on its origin, facing +Z, `size` = cap height roughly in metres."""
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.font = font(fontpath)
    cu.size = size
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.space_character = spacing
    cu.resolution_u = 6
    o = bpy.data.objects.new(name, cu)
    o.location = loc
    o.rotation_euler = rot
    cu.materials.append(mat)
    return link(o, parent)


# ------------------------------------------------------------------ animation

def frames_range(n):
    """Bake one frame beyond each end so motion blur has neighbours."""
    return range(-1, n + 1)


def bake(obj, n, loc=None, rot=None, scale=None):
    """Key an object's transform every frame. rot returns Euler XYZ (radians) or a Quaternion."""
    quat = False
    prev = None
    for f in frames_range(n):
        if loc is not None:
            obj.location = loc(f)
            obj.keyframe_insert('location', frame=f)
        if rot is not None:
            r = rot(f)
            if isinstance(r, Quaternion):
                quat = True
                obj.rotation_mode = 'QUATERNION'
                if prev is not None and prev.dot(r) < 0:
                    r = -r
                prev = r.copy()
                obj.rotation_quaternion = r
                obj.keyframe_insert('rotation_quaternion', frame=f)
            else:
                obj.rotation_euler = r
                obj.keyframe_insert('rotation_euler', frame=f)
        if scale is not None:
            s = scale(f)
            obj.scale = (s, s, s) if isinstance(s, (int, float)) else s
            obj.keyframe_insert('scale', frame=f)
    return quat


def bake_prop(target, path, n, fn, index=-1):
    """Key any property (light energy, node socket default_value, ...) every frame."""
    for f in frames_range(n):
        v = fn(f)
        if index >= 0:
            getattr(target, path)[index] = v
        else:
            setattr(target, path, v)
        target.keyframe_insert(path, frame=f, index=index)


def bake_hide(obj, n, visible):
    """Key render visibility per frame (constant interpolation by nature)."""
    last = None
    for f in frames_range(n):
        v = not visible(f)
        if v != last:
            obj.hide_render = v
            obj.keyframe_insert('hide_render', frame=f)
            last = v


def camera(scene, lens=60.0, fstop=2.8, clip=(0.005, 20.0)):
    cd = bpy.data.cameras.new('cam')
    cd.lens = lens
    cd.sensor_fit = 'VERTICAL'
    cd.sensor_height = 36.0
    cd.clip_start, cd.clip_end = clip
    # Shift the picture so the optical axis (the look-at target) sits at the stage centre, y = 815 px.
    cd.shift_y = -(H / 2 - STAGE_CY) / H * (H / max(W, H))
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cd.dof.aperture_blades = 0
    o = bpy.data.objects.new('cam', cd)
    link(o)
    scene.camera = o
    return o


def bake_camera(cam, n, pos, target, focus=None, lens=None, fstop=None, roll=None):
    """pos(f), target(f) -> world points; focus(f) -> world point or distance; lens/fstop/roll(f) -> numbers."""
    cam.rotation_mode = 'QUATERNION'
    prev = None
    for f in frames_range(n):
        p, t = Vector(pos(f)), Vector(target(f))
        q = (t - p).to_track_quat('-Z', 'Y')
        if roll is not None:
            q = q @ Quaternion((0, 0, 1), roll(f))
        if prev is not None and prev.dot(q) < 0:
            q = -q
        prev = q.copy()
        cam.location = p
        cam.rotation_quaternion = q
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_quaternion', frame=f)
        if focus is not None:
            d = focus(f)
            if not isinstance(d, (int, float)):
                fwd = q @ Vector((0, 0, -1))
                d = max(0.001, (Vector(d) - p).dot(fwd))
            cam.data.dof.focus_distance = d
            cam.data.dof.keyframe_insert('focus_distance', frame=f)
        if lens is not None:
            cam.data.lens = lens(f)
            cam.data.keyframe_insert('lens', frame=f)
        if fstop is not None:
            cam.data.dof.aperture_fstop = fstop(f)
            cam.data.dof.keyframe_insert('aperture_fstop', frame=f)


# ------------------------------------------------------------------ markers / render loop

def write_markers(scene, shot, n, tracks):
    """tracks: {name: object | fn(frame) -> world point, or (that, fn(frame) -> visible)}."""
    cam = scene.camera
    out = {k: [] for k in tracks}
    for f in range(n):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        for k, src in tracks.items():
            vis = None
            if isinstance(src, tuple):
                src, vis = src
            p = src.matrix_world.translation if hasattr(src, 'matrix_world') else Vector(src(f))
            c = world_to_camera_view(scene, cam, p)
            x, y = c.x * W, (1 - c.y) * H
            v = c.z > 0 and -40 <= x <= W + 40 and -40 <= y <= H + 40
            if vis is not None:
                v = v and bool(vis(f))
            out[k].append([round(x, 1), round(y, 1), 1 if v else 0])
    path = os.path.join(STUDIO, 'src', 'reels', 'tap-to-pay', 'shots', f'{shot}.markers.json')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as fh:
        json.dump({'fps': FPS, 'frames': n, 'markers': out}, fh, separators=(',', ':'))
    print('markers ->', path)
    return out


def render(scene, args, n):
    """Render the requested frames to PNG, skipping ones that already exist (so a render can resume)."""
    if args.save:
        bpy.ops.wm.save_as_mainfile(filepath=args.save)
    if args.no_render:
        return
    os.makedirs(args.out, exist_ok=True)
    if args.still:
        todo = args.still
    elif args.frames:
        todo = range(args.frames[0], args.frames[1] + 1)
    else:
        todo = range(n)
    import time
    for f in todo:
        suffix = '' if args.scale == 100 else f'_s{args.scale}'
        path = os.path.join(args.out, f'{f:04d}{suffix}.png')
        if os.path.exists(path) and not args.still:
            continue
        t0 = time.time()
        scene.frame_set(f)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print(f'frame {f} -> {path} ({time.time() - t0:.1f}s)', flush=True)


# ------------------------------------------------------------------ the phone (shared spec)

PW, PH, PD, PR = 71.5 * MM, 146.7 * MM, 7.8 * MM, 11 * MM
BUTTON_Y = 24 * MM  # centre of the side button along the phone's height


class PhoneMats:
    def __init__(self):
        self.ti = brushed('titanium', '#2A2A2E', rough=0.35, axis='Y', scale=2500, stretch=40, amount=0.08, bump=0.15)
        self.ti_btn = brushed('titanium_btn', '#2E2E33', rough=0.3, axis='Y', scale=2500, stretch=40, amount=0.06, bump=0.1)
        self.front = pbr('front_glass', '#020203', rough=0.04, coat=1.0, coat_rough=0.02, spec=0.8)
        self.back = pbr('back_glass', '#101114', rough=0.42, micro=(600, 0.06), coat=0.25, coat_rough=0.25, spec=0.6)
        self.island = pbr('island_glass', '#0E0F12', rough=0.3, micro=(600, 0.05), coat=0.4, coat_rough=0.15, spec=0.6)
        self.lens = pbr('lens_glass', '#010102', rough=0.02, coat=1.0, coat_rough=0.0, spec=1.0)
        self.lens_coat = pbr('lens_coat', '#0A1030', rough=0.05, metallic=0.6, coat=1.0)
        self.ring = brushed('lens_ring', '#3A3A40', rough=0.25, axis='Z', scale=3000, stretch=1, amount=0.06, bump=0.05)
        self.plastic = pbr('antenna', '#17171A', rough=0.5)
        self.dark = pbr('recess', '#020202', rough=0.7)
        self.flash = pbr('flash', '#D8CFA8', rough=0.45, coat=1.0, coat_rough=0.05)
        self.screen = pbr('screen', '#000000', rough=0.03, coat=1.0, spec=0.8)
        self.alu = brushed('alu', '#6F7278', rough=0.38, axis='Y', scale=1800, stretch=20, amount=0.1, bump=0.2)
        self.alu_dark = brushed('alu_dark', '#2B2D31', rough=0.42, axis='Y', scale=1800, stretch=20, amount=0.1, bump=0.2)
        self.steel = brushed('steel', '#9A9CA1', rough=0.26, axis='X', scale=2600, stretch=30, amount=0.1, bump=0.15)
        self.shield = brushed('shield', '#4A4C52', rough=0.36, axis='X', scale=2600, stretch=30, amount=0.1, bump=0.15)
        self.copper = pbr('copper', '#C7733A', metallic=1.0, rough=0.28, micro=(900, 0.08))
        self.gold = pbr('gold', '#E2B458', metallic=1.0, rough=0.22, micro=(900, 0.06))
        self.pcb = pcb_material()
        self.chip = pbr('chip', '#0C0C0E', rough=0.55, micro=(3000, 0.08), bump=(9000, 0.15))
        self.chip_gloss = pbr('chip_gloss', '#08080A', rough=0.22, micro=(2000, 0.05))
        self.cap = pbr('mlcc', '#8C7458', rough=0.5)
        self.tin = pbr('tin', '#B9BCC2', metallic=1.0, rough=0.35)
        self.batt = pbr('battery', '#0D0D10', rough=0.36, micro=(300, 0.07), bump=(500, 0.08), coat=0.3, coat_rough=0.3)
        self.batt_label = pbr('battery_label', '#3A3C42', rough=0.5)
        self.flex = pbr('flex', '#1A1208', rough=0.4, coat=0.5, coat_rough=0.2)
        self.graphite = pbr('graphite', '#111214', rough=0.5, micro=(500, 0.08), bump=(800, 0.1))
        self.foil = pbr('foil', '#7E5A3C', metallic=1.0, rough=0.38, micro=(200, 0.12), bump=(300, 0.15))
        self.rubber = pbr('rubber', '#060607', rough=0.8)
        self.screw = pbr('screw', '#8E9096', metallic=1.0, rough=0.3)


def pcb_material():
    """Black solder-mask board: faint copper traces showing through as slightly lighter, slightly raised lines."""
    m, nt, b = _nt('pcb')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1400, 1400, 1400)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = 0.37
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.06
    br.inputs['Mortar Smooth'].default_value = 0.2
    br.inputs['Brick Width'].default_value = 2.4
    br.inputs['Row Height'].default_value = 0.22
    br.inputs['Color1'].default_value = (1, 1, 1, 1)
    br.inputs['Color2'].default_value = (0.75, 0.75, 0.75, 1)
    br.inputs['Mortar'].default_value = (0, 0, 0, 1)
    nt.links.new(mp.outputs['Vector'], br.inputs['Vector'])
    big = nt.nodes.new('ShaderNodeTexNoise')
    big.inputs['Scale'].default_value = 160
    nt.links.new(tc.outputs['Object'], big.inputs['Vector'])
    gate = nt.nodes.new('ShaderNodeMath')
    gate.operation = 'MULTIPLY'
    step = nt.nodes.new('ShaderNodeMapRange')
    step.inputs['From Min'].default_value = 0.42
    step.inputs['From Max'].default_value = 0.5
    nt.links.new(big.outputs['Fac'], step.inputs['Value'])
    nt.links.new(br.outputs['Color'], gate.inputs[0])
    nt.links.new(step.outputs['Result'], gate.inputs[1])
    ramp_ = nt.nodes.new('ShaderNodeMix')
    ramp_.data_type = 'RGBA'
    ramp_.inputs[6].default_value = hexlin('#07090B')
    ramp_.inputs[7].default_value = hexlin('#152027')
    nt.links.new(gate.outputs[0], ramp_.inputs[0])
    nt.links.new(ramp_.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.34
    b.inputs['Coat Weight'].default_value = 0.5
    b.inputs['Coat Roughness'].default_value = 0.18
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.35
    bp.inputs['Distance'].default_value = 0.00004
    nt.links.new(gate.outputs[0], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def build_phone(parent=None, mats=None, internals=False, no_se=False):
    """The reel's phone. Local axes: X right (seen from the front), Y up, Z toward the viewer of the screen.

    Returns a dict: root, layers {back, coil, battery, board, frame, display} (empties, for exploded views),
    button (the side button object, moves along local X), pill (empty at the sensor pill), se (secure-element anchor
    on the board when internals=True), mats.
    """
    M = mats or PhoneMats()
    root = empty('phone', parent=parent)
    L = {k: empty('L_' + k, parent=root) for k in ('back', 'coil', 'battery', 'board', 'frame', 'display')}
    zf, zb = PD / 2, -PD / 2

    # --- frame: titanium band with softly rounded edges
    band = 2.3 * MM
    mb = MB()
    mb.ring(rrect(PW, PH, PR, 14), rrect(PW - 2 * band, PH - 2 * band, PR - band, 14), zb + 0.45 * MM, zf - 0.45 * MM, M.ti)
    solid_frame = mb.finish('frame', bevel=0.55 * MM, seg=4, parent=L['frame'])
    # antenna breaks: thin plastic bands let into the frame
    mb = MB()
    for (x, y, horiz) in ((PW / 2, 49 * MM, False), (-PW / 2, 49 * MM, False), (PW / 2, -52 * MM, False),
                          (-PW / 2, -52 * MM, False), (18 * MM, PH / 2, True), (-20 * MM, -PH / 2, True)):
        if horiz:
            mb.box((x, y - math.copysign(band / 2 - 0.02 * MM, y), 0), (1.1 * MM, band, PD - 0.95 * MM), M.plastic)
        else:
            mb.box((x - math.copysign(band / 2 - 0.02 * MM, x), y, 0), (band, 1.1 * MM, PD - 0.95 * MM), M.plastic)
    mb.finish('antenna_breaks', bevel=0.5 * MM, seg=3, parent=L['frame'])

    # --- buttons. The side button sits in a shallow dark slot on the right edge.
    def button(name, x_sign, y, length, mat=M.ti_btn):
        mbs = MB()
        mbs.prism(rrect(length, 2.9 * MM, 1.45 * MM, 8), -0.7 * MM, 0.5 * MM, mat,
                  M=Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'Z'))
        o = mbs.finish(name, bevel=0.3 * MM, seg=3, parent=L['frame'], loc=(x_sign * (PW / 2), y, 0))
        if x_sign < 0:
            o.rotation_euler = (0, math.pi, 0)
        slot = MB()
        slot.prism(rrect(length + 0.5 * MM, 3.4 * MM, 1.7 * MM, 8), -0.9 * MM, 0.02 * MM, M.dark,
                   M=Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'Z'))
        s = slot.finish(name + '_slot', parent=L['frame'], loc=(x_sign * (PW / 2), y, 0), weighted=False)
        if x_sign < 0:
            s.rotation_euler = (0, math.pi, 0)
        return o, s

    btn, btn_slot = button('side_button', 1, BUTTON_Y, 19 * MM)
    button('vol_up', -1, 22 * MM, 11 * MM)
    button('vol_down', -1, 7 * MM, 11 * MM)
    button('action', -1, 40 * MM, 6 * MM)

    # bottom edge: port, speaker holes, two screws
    mb = MB()
    Rx = Matrix.Rotation(math.pi / 2, 4, 'X')
    mb.prism(rrect(8.4 * MM, 2.6 * MM, 1.3 * MM, 8), -1.2 * MM, 0.02 * MM, M.dark, M=Matrix.Translation((0, -PH / 2, 0)) @ Rx)
    for i in range(5):
        for sx in (-1, 1):
            mb.cyl((sx * (9.5 + i * 2.6) * MM, -PH / 2 + 0.3 * MM, 0), 0.62 * MM, 0.7 * MM, M.dark, seg=16, axis='Y')
    for sx in (-1, 1):
        mb.cyl((sx * 6.4 * MM, -PH / 2 + 0.12 * MM, 0), 0.7 * MM, 0.3 * MM, M.screw, seg=16, axis='Y')
    mb.finish('bottom_details', parent=L['frame'], weighted=False)

    # --- front: black glass to the edge, screen with a 2.5 mm bezel, sensor pill
    g = 0.35 * MM
    solid('front_glass', M.front, bevel=0.4 * MM, seg=3, parent=L['display'],
          prism=(rrect(PW - 2 * g, PH - 2 * g, PR - g, 14), zf - 1.0 * MM, zf))
    bz = 2.5 * MM
    solid('screen', M.screen, parent=L['display'],
          prism=(rrect(PW - 2 * bz, PH - 2 * bz, PR - bz, 14), zf, zf + 0.012 * MM))
    pill_y = PH / 2 - bz - 6.2 * MM
    solid('pill', M.dark, parent=L['display'], prism=(rrect(21 * MM, 6.0 * MM, 3.0 * MM, 10, cy=pill_y), zf + 0.012 * MM, zf + 0.024 * MM))
    mb = MB()
    mb.cyl((6.2 * MM, pill_y, zf + 0.03 * MM), 1.7 * MM, 0.02 * MM, M.lens, seg=24)
    mb.cyl((6.2 * MM, pill_y, zf + 0.045 * MM), 0.8 * MM, 0.02 * MM, M.lens_coat, seg=24)
    mb.finish('pill_lens', parent=L['display'], weighted=False)
    pill = empty('pill_anchor', (-3 * MM, pill_y, zf), parent=L['display'])

    # --- back: frosted graphite glass, raised camera island (top-left as seen from the back = +X here)
    solid('back_glass', M.back, bevel=0.4 * MM, seg=3, parent=L['back'],
          prism=(rrect(PW - 2 * g, PH - 2 * g, PR - g, 14), zb, zb + 1.0 * MM))
    isz, icx, icy = 35.5 * MM, PW / 2 - 4.2 * MM - 35.5 * MM / 2, PH / 2 - 4.2 * MM - 35.5 * MM / 2
    solid('island', M.island, bevel=0.7 * MM, seg=4, parent=L['back'],
          prism=(rrect(isz, isz, 10 * MM, 12, cx=icx, cy=icy), zb - 1.5 * MM, zb + 0.2 * MM))
    zi = zb - 1.5 * MM
    mb = MB()
    lens_pos = ((icx + 7.6 * MM, icy + 7.6 * MM), (icx - 7.6 * MM, icy - 7.6 * MM))
    for (lx, ly) in lens_pos:
        mb.ring(circle(7.6 * MM, 48, lx, ly), circle(6.1 * MM, 48, lx, ly), zi - 1.5 * MM, zi + 0.1 * MM, M.ring)
    mb.finish('lens_rings', bevel=0.25 * MM, seg=3, parent=L['back'])
    mb = MB()
    for (lx, ly) in lens_pos:
        mb.cyl((lx, ly, zi - 1.05 * MM), 6.12 * MM, 0.5 * MM, M.lens, seg=48)
        mb.ring(circle(4.6 * MM, 40, lx, ly), circle(3.3 * MM, 40, lx, ly), zi - 1.36 * MM, zi - 1.3 * MM, M.plastic)
        mb.cyl((lx, ly, zi - 1.32 * MM), 3.2 * MM, 0.06 * MM, M.lens_coat, seg=40)
        mb.cyl((lx, ly, zi - 1.36 * MM), 1.5 * MM, 0.04 * MM, M.lens, seg=32)
    fx, fy = icx - 8.6 * MM, icy + 8.6 * MM
    mb.ring(circle(3.6 * MM, 32, fx, fy), circle(2.9 * MM, 32, fx, fy), zi - 0.25 * MM, zi + 0.1 * MM, M.ring)
    mb.cyl((fx, fy, zi - 0.1 * MM), 2.9 * MM, 0.12 * MM, M.flash, seg=32)
    mb.cyl((icx + 9.2 * MM, icy - 9.2 * MM, zi - 0.02 * MM), 0.55 * MM, 0.06 * MM, M.dark, seg=16)
    mb.finish('lens_glass', bevel=0.08 * MM, seg=2, parent=L['back'])

    out = {'root': root, 'layers': L, 'button': btn, 'button_slot': btn_slot, 'pill': pill, 'mats': M,
           'island': (icx, icy, isz)}
    if internals:
        out.update(_phone_internals(L, M, icx, icy, isz, no_se))
    return out


SE_X, SE_Y = 6.4, -3.4  # secure element, board millimetres


def _phone_internals(L, M, icx, icy, isz, no_se=False):
    """What you see when the back comes off: mid-plate, camera modules, battery, logic board, coil, display back.

    Seen from the back (-Z looking toward +Z) with the phone's top up, +X is on the LEFT.
    """
    zb = -PD / 2
    z_plate = 1.6 * MM   # mid-plate top (toward the display)
    z_floor = 1.0 * MM   # the plate face parts sit on (they extend toward -Z, the back)

    # ---- mid-plate, part of the frame layer: machined aluminium with pockets, ribs, bosses
    band = 2.3 * MM
    iw, ih = PW - 2 * band + 0.2 * MM, PH - 2 * band + 0.2 * MM
    mb = MB()
    mb.prism(rrect(iw, ih, PR - band, 12), z_floor, z_plate, M.alu_dark)
    for y in (-58, -50.5, 41, 68):                      # cross ribs
        mb.box((0, y * MM, z_floor - 0.5 * MM), (iw - 3 * MM, 0.8 * MM, 1.0 * MM), M.alu_dark)
    mb.box((7.4 * MM, -5 * MM, z_floor - 0.5 * MM), (0.8 * MM, 91 * MM, 1.0 * MM), M.alu_dark)   # battery / board wall
    mb.finish('midplate', bevel=0.18 * MM, seg=2, parent=L['frame'])
    mb = MB()
    bosses = [(-31, 66), (31, -62), (-31, -62), (5, 38), (-31, 20), (-31, -30), (31, -44), (9, -47), (9, 36), (31, 36)]
    for (x, y) in bosses:
        mb.cyl((x * MM, y * MM, z_floor - 0.6 * MM), 1.25 * MM, 1.2 * MM, M.alu, seg=20)
        mb.cyl((x * MM, y * MM, z_floor - 1.22 * MM), 0.8 * MM, 0.1 * MM, M.screw, seg=6)
    mb.finish('bosses', bevel=0.1 * MM, seg=2, parent=L['frame'])
    # camera modules (stay with the chassis): two lens blocks under the island, plus flash and sensor
    mb = MB()
    for (dx, dy) in ((7.6, 7.6), (-7.6, -7.6)):
        cx, cy = icx + dx * MM, icy + dy * MM
        mb.box((cx, cy, z_floor - 2.4 * MM), (14.6 * MM, 14.6 * MM, 4.8 * MM), M.steel)
        mb.cyl((cx, cy, z_floor - 5.2 * MM), 5.6 * MM, 1.0 * MM, M.chip_gloss, seg=40)
        mb.cyl((cx, cy, z_floor - 5.72 * MM), 3.6 * MM, 0.1 * MM, M.lens_coat, seg=40)
        mb.cyl((cx, cy, z_floor - 5.76 * MM), 1.7 * MM, 0.06 * MM, M.lens, seg=32)
    mb.box((icx - 8.6 * MM, icy + 8.6 * MM, z_floor - 1.6 * MM), (6.5 * MM, 6.5 * MM, 3.2 * MM), M.chip)
    mb.cyl((icx - 8.6 * MM, icy + 8.6 * MM, z_floor - 3.25 * MM), 2.6 * MM, 0.12 * MM, M.flash, seg=24)
    mb.box((icx + 8.8 * MM, icy - 8.8 * MM, z_floor - 1.3 * MM), (5 * MM, 5 * MM, 2.6 * MM), M.chip_gloss)
    # front sensor bar, earpiece (top, -X side) and the bottom modules: haptic motor and speaker box
    mb.box((-17 * MM, 61 * MM, z_floor - 1.7 * MM), (24 * MM, 9 * MM, 3.4 * MM), M.steel)
    mb.box((-17 * MM, 49.5 * MM, z_floor - 1.2 * MM), (22 * MM, 7 * MM, 2.4 * MM), M.chip)
    mb.box((16 * MM, -58.5 * MM, z_floor - 2.0 * MM), (28 * MM, 11 * MM, 4.0 * MM), M.steel)
    mb.box((-16.5 * MM, -58.5 * MM, z_floor - 1.9 * MM), (27 * MM, 11 * MM, 3.8 * MM), M.chip)
    mb.box((-16.5 * MM, -58.5 * MM, z_floor - 3.85 * MM), (20 * MM, 6 * MM, 0.12 * MM), M.batt_label)
    mb.finish('modules', bevel=0.35 * MM, seg=3, parent=L['frame'])

    # ---- battery layer: pouch cell with wrap seam, label blocks, flex tail and connector
    bx, by, bw, bh, bt = -13.2 * MM, -3 * MM, 38.5 * MM, 90 * MM, 3.9 * MM
    zt = z_floor - 0.25 * MM
    solid('battery', M.batt, bevel=0.9 * MM, seg=4, parent=L['battery'],
          prism=(rrect(bw, bh, 2.2 * MM, 8, bx, by), zt - bt, zt))
    mb = MB()
    mb.box((bx, by + bh / 2 - 5 * MM, zt - bt - 0.02 * MM), (bw - 3 * MM, 0.25 * MM, 0.05 * MM), M.batt_label)
    mb.box((bx - 6 * MM, by - 22 * MM, zt - bt - 0.02 * MM), (17 * MM, 2.2 * MM, 0.04 * MM), M.batt_label)
    for i in range(4):
        mb.box((bx - (10.5 - i * 0.6) * MM + i * 2.2 * MM, by - 27 * MM, zt - bt - 0.02 * MM), (8 * MM - i * 1.2 * MM, 1.0 * MM, 0.04 * MM), M.batt_label)
        mb.box((bx - 8.5 * MM, by - (30.5 + i * 2.1) * MM, zt - bt - 0.02 * MM), ((12 - 2.2 * (i % 2)) * MM, 0.8 * MM, 0.04 * MM), M.batt_label)
    mb.box((bx + 9 * MM, by - 29 * MM, zt - bt - 0.02 * MM), (9 * MM, 9 * MM, 0.04 * MM), M.batt_label)
    mb.box((bx + 9 * MM, by - 29 * MM, zt - bt - 0.03 * MM), (7.6 * MM, 7.6 * MM, 0.04 * MM), M.batt)
    mb.finish('battery_print', parent=L['battery'], weighted=False)
    mb = MB()
    mb.box((bx + bw / 2 + 0.2 * MM, by + 24 * MM, zt - 1.2 * MM), (5 * MM, 9 * MM, 0.18 * MM), M.flex)
    mb.box((bx + bw / 2 + 3.2 * MM, by + 24 * MM, zt - 1.45 * MM), (2.8 * MM, 7.4 * MM, 0.6 * MM), M.steel)
    mb.box((bx - 2 * MM, by + bh / 2 + 1.5 * MM, zt - 1.0 * MM), (10 * MM, 3.5 * MM, 0.15 * MM), M.rubber)
    mb.box((bx - 10 * MM, by - bh / 2 - 1.5 * MM, zt - 1.0 * MM), (9 * MM, 3.5 * MM, 0.15 * MM), M.rubber)
    mb.finish('battery_flex', bevel=0.12 * MM, seg=2, parent=L['battery'])

    # ---- logic board layer: a long narrow board down the +X side, dense with parts
    px, py, pw, ph = 20.6 * MM, -5.5 * MM, 24.6 * MM, 81 * MM
    zp = z_floor - 0.5 * MM            # board top surface faces -Z: parts grow toward -Z from zp - 0.9
    zs = zp - 0.9 * MM                 # component side
    board = empty('board', (px, py, zs), parent=L['board'])
    mb = MB()
    outline = rrect(pw, ph, 1.6 * MM, 5)
    mb.prism(outline, 0, 0.9 * MM, M.pcb)
    brd = mb.finish('pcb', bevel=0.08 * MM, seg=2, parent=board)

    def comp(mb_, x, y, w, h, t, mat):       # board coords in mm, centred on the board; z grows toward the camera
        mb_.box((x * MM, y * MM, -t * MM / 2), (w * MM, h * MM, t * MM), mat)

    shields, chips, small, gold = MB(), MB(), MB(), MB()
    # shield cans (stamped steel) with dimple rows
    for (x, y, w, h) in ((-1.5, 30.5, 17.5, 15), (2.5, 9.0, 15, 13.5), (-3.2, -28.5, 14.5, 18)):
        comp(shields, x, y, w, h, 1.5, M.shield)
        for i in range(int(w // 2.4)):
            for j in range(int(h // 2.4)):
                if (i + j) % 2 == 0:
                    shields.cyl(((x - w / 2 + 1.5 + i * 2.4) * MM, (y - h / 2 + 1.5 + j * 2.4) * MM, -1.5 * MM), 0.34 * MM, 0.05 * MM, M.dark, seg=10)
    # bare chips: SoC-style package, memory, power, radio
    for (x, y, w, h, t, mat) in ((-6.6, 12.5, 2.6, 5.2, 0.7, M.chip), (-7.4, 3.6, 3.2, 3.2, 0.6, M.chip_gloss),
                                 (-4.6, -5.4, 5.6, 4.2, 0.75, M.chip),
                                 (7.6, -34.0, 4.4, 6.0, 0.8, M.chip), (7.9, -25.2, 3.6, 3.6, 0.65, M.chip_gloss),
                                 (8.9, 20.2, 2.8, 4.6, 0.7, M.chip), (-9.2, 20.6, 2.6, 3.0, 0.6, M.chip_gloss)):
        comp(chips, x, y, w, h, t, mat)
    # board-to-board connectors: black housing, gold lip
    for (x, y, w, h) in ((8.0, 36.3, 6.2, 2.2), (-8.6, -16.0, 2.2, 6.4), (8.9, -18.4, 2.2, 5.2), (4.4, -38.2, 5.0, 1.9)):
        comp(chips, x, y, w, h, 0.75, M.chip_gloss)
        comp(gold, x, y, w + 0.45, h + 0.45, 0.28, M.gold)
        n = int(max(w, h) / 0.55)
        for i in range(n):
            if w > h:
                comp(gold, x - w / 2 + 0.35 + i * 0.55, y, 0.22, h * 0.55, 0.8, M.gold)
            else:
                comp(gold, x, y - h / 2 + 0.35 + i * 0.55, w * 0.55, 0.22, 0.8, M.gold)
    # passives: rows of tiny capacitors and resistors around everything
    k = 0
    for (x0, y0, nx, ny, sx, sy) in ((-10.6, -9.6, 6, 2, 0.95, 1.3), (-0.4, -11.2, 8, 2, 0.95, 1.3), (1.2, -16.6, 5, 4, 1.0, 1.3),
                                     (-10.4, 0.3, 2, 2, 1.0, 1.4), (9.6, 3.2, 2, 11, 1.05, 1.15), (-10.8, 16.6, 4, 1, 1.0, 1.2),
                                     (-10.6, 22.6, 1, 0, 1, 1), (2.6, -22.0, 3, 5, 1.0, 1.25), (-10.9, -39.6, 12, 1, 1.0, 1.2),
                                     (3.2, 19.0, 4, 3, 1.05, 1.2), (-4.0, 18.2, 5, 2, 1.0, 1.25), (5.6, -29.6, 1, 6, 1.0, 1.15),
                                     (-10.6, 39.0, 9, 1, 1.0, 1.2)):
        for i in range(nx):
            for j in range(ny):
                k += 1
                if hash01(k, 3) < 0.12:
                    continue
                x, y = x0 + i * sx, y0 + j * sy
                horiz = hash01(k, 7) < 0.5
                w, h = (0.62, 0.34) if horiz else (0.34, 0.62)
                mat = M.cap if hash01(k, 11) < 0.7 else M.chip
                comp(small, x, y, w, h, 0.36, mat)
                if horiz:
                    comp(small, x - 0.26, y, 0.14, 0.36, 0.38, M.tin)
                    comp(small, x + 0.26, y, 0.14, 0.36, 0.38, M.tin)
                else:
                    comp(small, x, y - 0.26, 0.36, 0.14, 0.38, M.tin)
                    comp(small, x, y + 0.26, 0.36, 0.14, 0.38, M.tin)
    # gold test points and the two screw lands
    for i in range(26):
        x, y = (hash01(i, 21) - 0.5) * (pw / MM - 3), (hash01(i, 22) - 0.5) * (ph / MM - 3)
        gold.cyl((x * MM, y * MM, -0.01 * MM), 0.2 * MM, 0.03 * MM, M.gold, seg=10)
    for (x, y) in ((-9.8, 38.2 - 6), (9.9, -39.0 + 3.6)):
        gold.ring(circle(1.25 * MM, 24, x * MM, y * MM), circle(0.7 * MM, 24, x * MM, y * MM), -0.04 * MM, 0.0, M.gold)
        gold.cyl((x * MM, y * MM, -0.25 * MM), 0.95 * MM, 0.5 * MM, M.screw, seg=6)
    if not no_se:
        comp(chips, SE_X, SE_Y, 6.2, 6.2, 0.85, M.chip)
    shields.finish('shields', bevel=0.16 * MM, seg=3, parent=board)
    chips.finish('chips', bevel=0.06 * MM, seg=2, parent=board)
    small.finish('passives', bevel=0.03 * MM, seg=1, parent=board)
    gold.finish('gold', parent=board, weighted=False)
    # The secure element's place on the board (the vault shot builds the chip itself here).
    se = empty('se_anchor', (SE_X * MM, SE_Y * MM, 0), parent=board)
    se.rotation_euler = (math.pi, 0, 0)   # its +Z points out of the board, toward the back of the phone

    # ---- coil layer: graphite sheet, copper charging coil, NFC loop, flex tail
    zc = zb + 1.25 * MM
    mb = MB()
    mb.prism(rrect(56 * MM, 66 * MM, 6 * MM, 8, 0, -8 * MM), zc, zc + 0.22 * MM, M.graphite)
    mb.finish('coil_sheet', bevel=0.08 * MM, seg=2, parent=L['coil'])
    mb = MB()
    turns = 11
    for i in range(turns):
        r = (11.5 + i * 1.12) * MM
        mb.ring(circle(r + 0.42 * MM, 72, 0, -8 * MM), circle(r - 0.42 * MM, 72, 0, -8 * MM), zc - 0.26 * MM, zc + 0.02 * MM, M.copper)
    for i in range(3):                                   # NFC loop near the top: rounded-rectangle turns
        w_, h_ = (44 - i * 2.2) * MM, (17 - i * 2.2) * MM
        mb.ring(rrect(w_, h_, 3 * MM - i * 0.6 * MM, 6, -8 * MM, 43 * MM), rrect(w_ - 1.1 * MM, h_ - 1.1 * MM, 2.45 * MM - i * 0.6 * MM, 6, -8 * MM, 43 * MM),
                zc - 0.08 * MM, zc + 0.12 * MM, M.copper)
    mb.finish('coil', bevel=0.05 * MM, seg=2, parent=L['coil'])
    mb = MB()
    mb.ring(circle(10.2 * MM, 48, 0, -8 * MM), circle(7.6 * MM, 48, 0, -8 * MM), zc - 0.2 * MM, zc + 0.02 * MM, M.steel)
    mb.prism(rrect(52 * MM, 22 * MM, 4 * MM, 6, -8 * MM + 4 * MM, 43 * MM), zc + 0.05 * MM, zc + 0.2 * MM, M.graphite)
    mb.box((22 * MM, 14 * MM, zc + 0.1 * MM), (16 * MM, 5 * MM, 0.16 * MM), M.flex)
    mb.box((29 * MM, 14 * MM, zc - 0.1 * MM), (2.6 * MM, 6.4 * MM, 0.55 * MM), M.steel)
    mb.box((5.5 * MM, -8 * MM + 14.5 * MM, zc - 0.1 * MM), (2.2 * MM, 8 * MM, 0.12 * MM), M.copper)
    mb.finish('coil_parts', bevel=0.06 * MM, seg=2, parent=L['coil'])

    # ---- display layer back: copper-foil shield, graphite strip, driver flex with connector
    zd = PD / 2 - 1.0 * MM
    mb = MB()
    mb.prism(rrect(PW - 6 * MM, PH - 6 * MM, PR - 3 * MM, 10), zd - 0.5 * MM, zd, M.foil)
    mb.prism(rrect(PW - 16 * MM, 20 * MM, 2 * MM, 5, 0, -50 * MM), zd - 0.62 * MM, zd - 0.5 * MM, M.graphite)
    mb.box((12 * MM, -48 * MM, zd - 0.72 * MM), (20 * MM, 9 * MM, 0.14 * MM), M.flex)
    mb.box((20 * MM, -48 * MM, zd - 0.95 * MM), (2.6 * MM, 7 * MM, 0.5 * MM), M.steel)
    mb.box((-10 * MM, -50 * MM, zd - 0.8 * MM), (9 * MM, 4 * MM, 0.5 * MM), M.chip)
    mb.finish('display_back', bevel=0.1 * MM, seg=2, parent=L['display'])
    return {'board': board, 'se': se, 'board_rect': (px, py, pw, ph), 'z_comp': zs}
