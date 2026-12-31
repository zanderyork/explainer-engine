"""ai_lib: the white studio and the shared hardware of the "What actually happens when you ask AI a question" reel.

Shots import this and nothing else (`import ai_lib as L`). The generic machinery (easing, mesh builder, baking,
camera, Shot) is fde_lib's, imported from ../fde and re-exported here (L.F is fde_lib itself); the LOOK is new: a
white cleanroom / product film on a seamless off-white backdrop, with one energy colour, ORANGE, for anything that
carries charge or is currently active.

Everything is procedural. +x is right, the camera normally looks from -y toward +y, z is up, the floor is z = 0.

USAGE (a whole shot):

    import math, os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import ai_lib as L

    sh = L.Shot('switch', 150)                       # name, frame count; parses --frames/--scale/--still/--encode
    c = L.coll('set')
    L.backdrop(c)                                    # the seamless white floor (it catches the soft shadows)
    L.lighting(c, target=(0, 0, 1.0), size=5)        # high-key rig: soft key, overhead dome, fill, cool rim
    ft = L.finfet(c, loc=(0, 0, 0.42), rot=(0, 0, math.radians(-36)))   # the hero transistor, on the floor
    on = lambda f: 40 <= f < 120                     # gate voltage applied on these frames
    L.bake_glow(ft.gate_glow, 0, 149, gain=lambda f: L.ease(f, 36, 44) - L.ease(f, 116, 124))
    L.electrons(ft, c, 0, 149, on)                   # they cross the fin while `on`, stop and vanish otherwise
    cam = L.camera('cam', c)
    L.bake_cam(cam, lambda f: dict(pos=(0.6 - 0.008 * f, -27.5, 15.5), look=(0, 0, 0.8), lens=85, fstop=4,
                                   focus=ft.m_gate.matrix_world.translation, rise=150), 0, 149)
    sh.segment(0, 149, cam, [c])
    sh.marker('gate', ft.m_gate)                     # object or fn(frame) -> world point
    sh.setup()                                       # render settings + white world + compositor (the light look)
    sh.render()

    blender -b -P switch.py -- --still 0 60 --scale 50     # look at stills first
    blender -b -P switch.py -- --encode                    # frames (resumable), markers, mp4

FRAMING. The picture is 1080 x 1920. Keep the subject inside x 40..1040, y 330..1300 (y from the top). The
compositor turns the top 330 px (captions) and the bottom 620 px (the host) into flat PAPER, with a soft ramp of
about 90 px inside the stage, so keep important detail inside y 420..1210. `rise` (pixels) in aim()/bake_cam() lifts
the picture: about 150 puts the look point at the stage centre (y ~ 810). screen_box() tells you where things land.
With lens=85 the picture is 0.237 x the camera distance wide (a 5-unit subject fills 900 px from about 25 units).

LOOK NOTES. Whites: nothing should be brighter than the backdrop; lit ceramic sits just under it, the shadow sides
carry the form. Orange: keep Glow strength between about 1.0 and 1.5; above that the view transform bleaches it
toward salmon. A Glow gets a soft orange halo in the compositor (a tint, because adding light to white shows
nothing). Everything else stays white, silver, pale blue, gold or copper. Measured about 2 s per full-size frame.

API
  Palette (scene-linear RGBA; *_HEX strings too): ORANGE #FF6A1A (charge, electrons, the active thing), BLUE #2F6BFF
      (second signal, sparingly), INK #0B0B0E (text on objects), PAPER #F4F3F0 (the backdrop; PAPER_LINEAR is the
      measured scene value that renders as exactly that), CERAMIC, SATIN, ALUMINIUM, GOLD, COPPER, SILICON, GREY
      (pale UI grey).  col('#RRGGBB'), mixc(a, b, t).
  Easing (fde_lib): clamp, smooth, smoother, ramp(f,a,b), ease(f,a,b), ease_in, ease_out, lerp, vlerp, flare(f,hit),
      spring(f,start), spline([(frame, value)]) -> fn(frame).
  Scene (fde_lib): reset(), coll(name), empty(name, c, loc, parent, rot), look_quat(pos, target),
      light(name, kind, c, loc, energy, color, size, target=..., shadow=...),
      camera(name, c, lens=85, mini=MINI)  macro depth of field (MINI = 20: one unit is shot as if it were 5 cm, so
          f/2.4..f/5.6 gives a shallow product-shot focus; pass mini=4..8 for big sets like a data hall or the
          transistor field, or the blur swallows everything),
      aim(cam, pos, look, lens=85, fstop=4, focus=None, rise=0), bake_cam(cam, fn, f0, f1) with
          fn(f) -> dict(pos, look, lens, fstop, focus[, roll, rise]).
  Mesh (fde_lib): MB() collects box/bb/cyl/sphere/torus/prism/rbox/rframe/lathe/quad, then .obj(name, c, bevel=...).
      text(name, body, size, c, mat, loc, rot, font=FONT_SANS|FONT_MONO, extrude, align), Path(pts, radii).
      Here: slab(mb, rings, loc, rot) rounded-rectangle solids from stacked outlines (pillowed slabs, recessed
      panels, grooves), sharpen(mb, deg), text_width(body, size, font), fit_text(obj, max_w, max_h).
  Baking (fde_lib; per-frame keys, so motion blur works): bake(target, 'path', fn, f0, f1), bake_sock(socket, fn, f0,
      f1), bake_glow(glow, f0, f1, gain=fn, tint=fn), bake_xform(obj, f0, f1, loc=fn, rot=fn, scale=fn).
      Here: pop(obj, at, dur=9) scale 0 -> 1 with a small overshoot (invisible before `at`), hide_until(obj, at),
      twinkle(glows, f0, f1, seed=1, duty=0.4, period=(10, 34)) random eased blinking of a list of Glows.
  Look:
      setup_render(sc, engine='eevee', scale=100, samples=None)   fde_lib's EEVEE settings (48 samples, motion
          blur), then the white-studio view transform (Khronos PBR Neutral: whites stay clean, orange stays
          orange), soft jittered shadows, dithering.
      atmosphere(sc, mist=(40, 90), ambient=1.0)   white world: the camera sees PAPER, the scene is lit softly by a
          studio dome; `mist` is the distance range (start, depth; units from the camera) over which things fade
          into PAPER.
      lighting(c, target, size, key=1, fill=1, rim=1, soft=1, dome=1, angle=16) -> dict(key, dome, fill, rim, soft)
          high-key rig around `target` for a subject about `size` units across: soft sun key from the upper left
          front (shadows fall to the right), a wide overhead dome (soft contact shadows), shadowless fill from the
          front right, a cool rim from behind, and a big softbox that only makes reflections. One rig per shot.
      backdrop(c, z=0, shadow=1.0, size=600) -> object   the seamless floor: exactly PAPER where unshadowed, soft
          cool-grey shadows where things stand on it or float above it. It has no horizon (floor = sky = PAPER).
      off_floor(light)   make an extra light skip the floor (otherwise extra lights lighten its shadows).
      compositor(sc, glow=1.0, glow_size=0.5, mist=1.0, top=(0.780, 0.827), bottom=(0.372, 0.325), zones=1.0)
          a soft halo in the glow's own colour around Glow materials only, the distance fade into PAPER, the pull
          to PAPER in the caption strip and the host area. No vignette. Call it after setup_render.
      Shot.setup() calls setup_render, atmosphere and compositor for you; call them again afterwards to override.
  Materials: ceramic(name, color, rough) glossy white, satin(name, color, rough) white plastic,
      frosted_glass(name, color, rough), clear_glass(name, color), aluminium(name, color, rough, axis=(1,0,0)
      brushing direction), gold(), copper(), silicon(name, color) pale cool blue-grey, ink() the text ink,
      die_mat(name, scale) the dark iridescent chip die (the one dark material), pcb(name, scale) white soldermask
      with fine gold traces and vias (pattern in object XY), perforated(name, pitch) white sheet with dark holes
      (pattern in object XZ), screen_mat(name, color, strength) unlit display colour (no halo),
      pbr(...), glass(...) from fde_lib.
      Glow(name, color=ORANGE, strength=1.1, off=None) = emissive(...) = charge(name, strength, off, color):
          an emissive material whose brightness is baked: glow.mat goes on geometry, glow.gain is the socket (0 off,
          1 on; bake_glow / bake_sock), glow.tint mixes toward glow.tint_color (BLUE). With `off` (a colour) the
          surface shows that colour while gain is 0 and turns orange as gain rises (inlays on white parts);
          without it the material is orange-bodied and simply stops emitting. Glows get the halo.
  Props (each returns an object with .root and named parts; everything goes into the collection you pass):
      tile(c, front, back=None, loc=(0,0,0.5), rot, flip_axis='x', size=(1.6, 1.0, 0.22), text_size=0.56)
          token tile: a pillowed white ceramic slab, INK text inlaid in a recessed panel on the front (" sky") and
          optionally a number on the back ("13180", monospace), so rotating .root by pi about its local `flip_axis`
          ('x' tumbles, 'z' spins) turns word into number. Origin at the tile centre, front faces -y.
          .root .body .front .back (text objects) .glow (a thin orange inlay line around both panels + a strip
          around the edge), .set_active(v), .bake_active(fn, f0, f1), .size.
      phone(c, loc=(0,0,3.5), rot, chrome=True) -> Phone   3.4 x 7.0 x 0.34, origin at its centre, standing,
          the screen faces -y. Aluminium frame, thin dark bezel, bright white screen; chrome = the chat input bar.
          .root .body .screen (empty at the screen centre; its local x / y are screen right / up, z out of the
          glass) .sw .sh (screen width and height: 3.16 x 6.76 units).
          .bubble(text, side='right'|'left', y=0, size=0.29, color=None, max_w=None) -> Bubble(.root .plate .text
              .w .h): a rounded chat bubble that wraps long text. right = the user's question (white on ORANGE;
              color=L.INK for an ink bubble), left = the assistant (INK on pale grey). y = the bubble's centre in
              screen units (0 = middle of the screen, + up). .root's origin is the bubble's outer bottom corner, so
              pop(b.root, frame) grows it out of that corner; hide_until(b.root, frame) just switches it on.
          .piece(text, x, y, size=0.29, color=INK) -> text object, left-aligned at screen (x, y); obj['w'] is its
              advance width.
          .pieces([' The', ' sky', ...], x0=None, y0=1.0, size=0.29, max_w=None, line=1.45) -> list of text
              objects laid out as flowing, wrapped text (an answer that types out piece by piece: reveal each with
              hide_until(obj, frame) or pop(obj, frame)).
      gpu_module(c, loc, rot) -> Prop   a data-centre accelerator module lying flat, 4 x 6 (long axis y, gold edge
          connector at -y), origin at the centre of the board's underside. White board with gold traces, the
          package (substrate, stiffener ring, interposer, the bare die between six memory stacks, rows of tiny
          capacitors), a power stage at +y, and a brushed aluminium heat spreader over the package.
          .root .board .parts .lid (animate .lid.location.z above .lid_z to lift it off) .die (empty at the centre
          of the die's top face) .die_obj .die_size .mem (6 empties on the memory stacks) .connector .package.
      server_rack(c, loc, rot, glows=None) -> Prop   white rack 2 wide x 6.5 tall x 2.4 deep, front faces -y,
          origin on the floor; 8 sleds with perforated fronts, aluminium handles and an orange status light each.
          .root .body .leds .glows (8 Glows, bottom sled first, lit by default: twinkle(rack.glows, f0, f1) makes
          them blink) .sleds (empties at the sled fronts). The body mesh is shared between all racks of a scene;
          pass glows=first_rack.glows to share the lights too (a hall of 40 is then 1 mesh and 8 materials).
      finfet(c, loc, rot, scale=1, band=0.36) -> Prop   ONE fin field-effect transistor, 5.6 long x 3.4 x 2.2 high
          (scale=0.72 makes it 4 long); x runs source (-x) to drain (+x); origin = centre of the oxide base's top
          face (the base is 0.42 thick: loc z = 0.42 stands it on the floor). Oxide base, a tall thin silicon fin,
          faceted source and drain crystals under copper contacts, a white gate saddle wrapping the fin on three
          sides with a thin dark dielectric skin between them, a copper gate contact. It reads best three-quarter
          (root turned about 35 degrees, camera 25..35 degrees above); from straight in front the fin is a wall.
          .root .base .fin .gate .dielectric .source .drain .gate_contact (objects) .m_fin .m_gate .m_source
          .m_drain (empties for markers) .gate_glow (Glow, off by default: an orange band inlaid over the saddle
          and a ring on the gate contact; bake its gain 0 -> 1 when the voltage is applied; band=1 makes the
          whole gate glow) .fin_top .length.
      electrons(ft, c, f0, f1, on_fn, n=30, speed=0.028, radius=0.095) -> Prop(.objs .glow)
          orange glowing beads that travel along the fin's surface from under the source contact, through the
          gate, into the drain contact while on_fn(frame) is true: the stream pours in from the source when it
          turns true (its front reaches the drain after about 1 / speed frames) and coasts to a stop and shrinks
          away when it turns false. Baked per frame (motion blur works). Children of ft.root.
      fin_field(c, nx=60, ny=90, loc, rot, lit=0.14, groups=10, seed=7, pitch=(1.0, 0.62)) -> FinField
          thousands of simplified transistors as one mesh (nx * ny; 60 x 55.8 units by default): long fins along x,
          a white gate and copper contacts per cell, on an oxide slab. Origin = field centre, fins stand on z = 0.
          .root .obj .glows (each Glow lights its own random subset of the gates; gains start at 0) .size (x, y)
          .pitch .nx .ny, .cell(ix, iy) -> world point on top of that gate (to dive into one transistor),
          .twinkle(f0, f1, seed=1, duty=0.35) bakes a random shimmer of switching.
  Shot(name, frames): fde_lib's, with reel 'ask-ai': .segment(f0, f1, cam, [collections], exposure=0),
      .marker(name, obj_or_fn, f0, f1), .setup(mist=(40, 90), ambient=1.0, **compositor keywords), .render().
      Frames -> studio/out/blender/ask-ai/<shot>/NNNN.png (existing frames are skipped), markers ->
      studio/src/reels/ask-ai/shots/<shot>.markers.json, clip (--encode) -> studio/public/ask-ai/shots/<shot>.mp4.
      Every rendered frame is checked: an empty or flat frame is deleted and the script exits with status 3.
      render_still(sc, cam, path, scale=50), check_frame(path),
      measure(path) -> sRGB means of the caption strip, the host area and the four corners (+ worst deviation),
      screen_box(sc, cam, objs) -> (x0, y0, x1, y1) pixel box of objects / Props through a camera.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', 'fde')))

import json  # noqa: E402
import math  # noqa: E402

import fde_lib as F  # noqa: E402
from fde_lib import (  # noqa: E402,F401  (re-exported for the shots)
    FONT_HELV, FONT_MONO, FONT_SANS, FPS, H, MINI, PI, REPO, STUDIO, W, MB, Path, aim, bake, bake_cam, bake_glow,
    bake_sock, bake_xform, camera, check_frame, clamp, col, coll, ease, ease_in, ease_out, empty, fillet_path,
    flare, glass, lerp, light, look_quat, mixc, pbr, ramp, render_still, smooth, smoother, spline, spring, text,
    vlerp)
import math  # noqa: E402
import random  # noqa: E402

import bmesh  # noqa: E402,F401
import bpy  # noqa: E402
from mathutils import Euler, Matrix, Quaternion, Vector  # noqa: E402,F401

REEL = 'ask-ai'

# ---------------------------------------------------------------- palette

ORANGE_HEX, BLUE_HEX, INK_HEX, PAPER_HEX = '#FF6A1A', '#2F6BFF', '#0B0B0E', '#F4F3F0'
ORANGE = col(ORANGE_HEX)
BLUE = col(BLUE_HEX)
INK = col(INK_HEX)
PAPER = col(PAPER_HEX)
PAPER_SRGB = (244, 243, 240)
CERAMIC = (0.80, 0.795, 0.775, 1.0)      # glazed white, a touch warm
SATIN = (0.76, 0.76, 0.75, 1.0)
ALUMINIUM = (0.80, 0.81, 0.83, 1.0)
GOLD = (1.0, 0.70, 0.27, 1.0)
COPPER = (0.74, 0.47, 0.40, 1.0)         # rosy, so it never reads as the orange of charge
SILICON = (0.50, 0.59, 0.70, 1.0)        # pale cool blue-grey
GREY = col('#E6E6EA')                    # pale UI grey (assistant bubbles)
SHADOW = (0.22, 0.235, 0.28)              # multiplies PAPER in the deepest floor shadow

VIEW = 'Khronos PBR Neutral'
# Measured: this scene-linear value renders as sRGB (244, 243, 240) = #F4F3F0 through VIEW.
PAPER_LINEAR = (1.165, 1.152, 1.117, 1.0)

# floor reference (see backdrop): light arriving on unshadowed floor = K_SUN * sum(energy * cos) + AMB_UP * ambient
K_SUN = 1.0 / math.pi
AMB_UP = 0.36
_STATE = {'suns': [], 'ambient': 1.0}


def reset():
    """A new empty scene (fde_lib.reset), with the white world already in place."""
    sc = F.reset()
    _STATE['suns'], _STATE['ambient'] = [], 1.0
    atmosphere(sc)
    return sc


# ---------------------------------------------------------------- look: render settings, world, light, floor

def setup_render(sc, engine='eevee', scale=100, samples=None):
    """fde_lib's EEVEE settings, then the white-studio view: Khronos PBR Neutral (the product-shot transform: whites
    stay clean, saturated orange keeps its hue), soft jittered shadows, dithering against banding."""
    F.setup_render(sc, engine, scale, samples or (48 if engine != 'cycles' else None))
    sc.view_settings.view_transform = VIEW
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    sc.render.dither_intensity = 1.0
    for vl in sc.view_layers:
        vl.use_pass_mist = True
        if 'glow' not in [a.name for a in vl.aovs]:
            a = vl.aovs.add()
            a.name, a.type = 'glow', 'COLOR'
    if engine != 'cycles':
        ee = sc.eevee
        ee.shadow_ray_count = 2
        ee.shadow_step_count = 6
        ee.fast_gi_distance = 0.0
        try:
            ee.fast_gi_quality = 0.5
        except Exception:
            pass


def _floor_ref():
    """The node group that tells the floor how much light arrives where nothing is in the way ('Level'), and what
    fraction of it is left where the key and most of the dome are blocked ('Umbra')."""
    ng = bpy.data.node_groups.get('ai_floor_ref')
    if ng is None:
        ng = bpy.data.node_groups.new('ai_floor_ref', 'ShaderNodeTree')
        ng.interface.new_socket('Level', in_out='OUTPUT', socket_type='NodeSocketFloat')
        ng.interface.new_socket('Umbra', in_out='OUTPUT', socket_type='NodeSocketFloat')
        v = ng.nodes.new('ShaderNodeValue')
        v.name = 'level'
        u = ng.nodes.new('ShaderNodeValue')
        u.name = 'umbra'
        out = ng.nodes.new('NodeGroupOutput')
        ng.links.new(v.outputs[0], out.inputs[0])
        ng.links.new(u.outputs[0], out.inputs[1])
    amb = AMB_UP * _STATE['ambient']
    lv, blocked = amb, 0.0
    for e, cz, shadowed in _STATE['suns']:
        lv += K_SUN * e * max(0.0, cz)
        blocked += K_SUN * e * max(0.0, cz) * shadowed
    ng.nodes['level'].outputs[0].default_value = lv
    ng.nodes['umbra'].outputs[0].default_value = clamp((lv - blocked) / max(lv, 1e-6), 0.05, 0.9)
    return ng


def atmosphere(sc, mist=(40.0, 90.0), ambient=1.0):
    """The white studio air. The camera sees PAPER in every direction; the scene is lit by a soft dome (bright
    overhead, a darker band at the horizon so metal and gloss have something to reflect, white bounce from below).
    `mist` = (start, depth) in units from the camera: compositor() fades things into PAPER over that range."""
    w = sc.world
    w.use_nodes = True
    nt = w.node_tree
    n, l = nt.nodes, nt.links
    n.clear()
    out = n.new('ShaderNodeOutputWorld')
    tc = n.new('ShaderNodeTexCoord')
    sp = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Generated'], sp.inputs[0])
    mr = n.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -1.0, 1.0
    l.new(sp.outputs['Z'], mr.inputs['Value'])
    cr = n.new('ShaderNodeValToRGB')
    e = cr.color_ramp.elements
    stops = [(0.0, 0.34), (0.44, 0.40), (0.5, 0.22), (0.57, 0.32), (0.72, 0.38), (1.0, 0.42)]
    e[0].position, e[0].color = stops[0][0], (stops[0][1],) * 3 + (1,)
    e[1].position, e[1].color = stops[-1][0], (stops[-1][1] * 0.98, stops[-1][1] * 0.99, stops[-1][1], 1)
    for p, v in stops[1:-1]:
        el = e.new(p)
        el.color = (v, v, v, 1)
    l.new(mr.outputs['Result'], cr.inputs['Fac'])
    bl = n.new('ShaderNodeBackground')
    bl.inputs['Strength'].default_value = ambient
    l.new(cr.outputs['Color'], bl.inputs['Color'])
    bc = n.new('ShaderNodeBackground')
    bc.inputs['Color'].default_value = PAPER_LINEAR
    bc.inputs['Strength'].default_value = 1.0
    lp = n.new('ShaderNodeLightPath')
    mx = n.new('ShaderNodeMixShader')
    l.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac'])
    l.new(bl.outputs[0], mx.inputs[1])
    l.new(bc.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs['Surface'])
    w.mist_settings.start, w.mist_settings.depth = mist
    w.mist_settings.falloff = 'QUADRATIC'
    for vl in sc.view_layers:
        vl.use_pass_mist = True
    _STATE['ambient'] = ambient
    _floor_ref()


def _sun(name, c, direction, energy, angle, color=(1, 1, 1), shadow=True, spec=0.0, dist=30.0, target=(0, 0, 0)):
    d = bpy.data.lights.new(name, 'SUN')
    d.energy = energy
    d.color = color[:3]
    d.angle = math.radians(angle)
    d.use_shadow = shadow
    d.specular_factor = spec
    try:
        d.use_shadow_jitter = True
        d.shadow_jitter_overblur = 12.0
        d.shadow_filter_radius = 1.5
    except Exception:
        pass
    o = bpy.data.objects.new(name, d)
    dv = Vector(direction).normalized()
    o.location = Vector(target) + dv * dist
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = look_quat(o.location, target)
    c.objects.link(o)
    return o, dv


KEY_DIR = (-0.74, -0.46, 0.72)
FILL_DIR = (0.42, -1.0, 0.42)
KEY_E, FILL_E, DOME_E = 1.9, 1.35, 1.45
DOME_ANGLE = 62.0
DOME_K = 1.0         # measured: floor light from the dome sun = DOME_K * energy / pi


def lighting(c, target=(0, 0, 0), size=5.0, key=1.0, fill=1.0, rim=1.0, soft=1.0, dome=1.0, angle=16.0,
             key_dir=KEY_DIR):
    """High-key studio rig around `target` for a subject about `size` units across. One rig per shot.
      key   a soft sun from the upper left, slightly in front (it makes the shading and the soft floor shadows that
            fall to the right; `angle` is its angular size in degrees: larger = softer shadows),
      dome  a very wide soft sun straight overhead: the gentle top light of a white studio, and the soft contact
            shadows under and between things,
      fill  a shadowless sun from the right front,
      rim   a cool area light from behind right (a thin edge on the far side of things),
      soft  a large softbox next to the key that only appears in reflections (the long white highlight on ceramic,
            glass and metal).
    Returns dict(key, dome, fill, rim, soft) of light objects."""
    t = Vector(target)
    k, kd = _sun('key', c, key_dir, KEY_E * key, angle, col('#FFF8EE'), True, 0.12, size * 4, t)
    d, dd = _sun('dome', c, (0.05, -0.12, 1.0), DOME_E * dome, DOME_ANGLE, (1, 1, 1), True, 0.0, size * 4, t)
    f, fd = _sun('fill', c, FILL_DIR, FILL_E * fill, 40.0, col('#EEF3FF'), False, 0.0, size * 4, t)
    s2 = size * size
    r = light('rim', 'AREA', c, t + Vector((0.75, 1.0, 0.55)) * size * 1.3, 26.0 * s2 * rim, col('#DCE8FF'),
              size=0.7 * size, target=t, shadow=False)
    r.data.diffuse_factor = 0.5
    sb = light('softbox', 'AREA', c, t + Vector(key_dir).normalized() * size * 1.5 + Vector((-0.25, 0.1, 0.0)) * size,
               70.0 * s2 * soft, (1, 1, 1), size=1.1 * size, size_y=0.75 * size, target=t, shadow=False)
    sb.data.diffuse_factor = 0.0
    off_floor(r)
    off_floor(sb)
    _STATE['suns'] = [(KEY_E * key * 0.946, kd.z, 1.0), (DOME_E * dome * DOME_K, 1.0, 0.7),
                      (FILL_E * fill * 0.895, fd.z, 0.0)]
    _floor_ref()
    return {'key': k, 'dome': d, 'fill': f, 'rim': r, 'soft': sb}


def backdrop(c, z=0.0, shadow=1.0, size=600.0, shadow_color=SHADOW):
    """The seamless white floor at height z. It is not lit like a normal surface: it shows exactly PAPER where the
    rig's light arrives unshadowed, and a soft cool-grey shadow where something blocks the key or the dome, so there
    is no horizon and no falloff, only shadows. `shadow` scales their strength (0 = none). Extra lights can only
    lighten the shadows; call off_floor(light) on a light that should not touch the floor at all."""
    m, n, l = F._new_mat('ai_floor')
    for nd in list(n):
        n.remove(nd)
    out = n.new('ShaderNodeOutputMaterial')
    df = n.new('ShaderNodeBsdfDiffuse')
    df.inputs['Color'].default_value = (1, 1, 1, 1)
    s2 = n.new('ShaderNodeShaderToRGB')
    l.new(df.outputs[0], s2.inputs[0])
    bw = n.new('ShaderNodeRGBToBW')
    l.new(s2.outputs[0], bw.inputs[0])
    ref = n.new('ShaderNodeGroup')
    ref.node_tree = _floor_ref()
    dv = F._math(n, l, 'DIVIDE', bw.outputs[0], ref.outputs[0])
    # 1 = everything arrives ... 0 = the key and most of the dome are blocked (headroom so noise never dims the floor)
    lit = n.new('ShaderNodeMapRange')
    lit.interpolation_type = 'SMOOTHSTEP'
    l.new(ref.outputs['Umbra'], lit.inputs['From Min'])
    lit.inputs['From Max'].default_value = 0.955
    l.new(dv, lit.inputs['Value'])
    both = lit.outputs['Result']
    dark = F._math(n, l, 'POWER', F._math(n, l, 'SUBTRACT', 1.0, both, True), 0.5)
    dark = F._math(n, l, 'MULTIPLY', dark, shadow, True)
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    l.new(dark, mx.inputs[0])
    mx.inputs[6].default_value = PAPER_LINEAR
    mx.inputs[7].default_value = tuple(PAPER_LINEAR[i] * shadow_color[i] for i in range(3)) + (1,)
    em = n.new('ShaderNodeEmission')
    l.new(mx.outputs[2], em.inputs['Color'])
    l.new(em.outputs[0], out.inputs['Surface'])
    mb = MB()
    mb.cyl(size, 0.02, (0, 0, z - 0.02), m, segs=64)
    o = mb.obj('backdrop', c, bevel=0, wn=False)
    o.visible_shadow = False
    o['ai_floor'] = 1
    _no_floor()
    return o


def _no_floor():
    """Keep the collection of floors up to date and make every light marked by off_floor() skip them."""
    cb = bpy.data.collections.get('ai_no_floor') or bpy.data.collections.new('ai_no_floor')
    for o in bpy.data.objects:
        if o.get('ai_floor') and o.name not in cb.objects:
            cb.objects.link(o)
    for co in cb.collection_objects:
        co.light_linking.link_state = 'EXCLUDE'
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.get('ai_off_floor'):
            o.light_linking.receiver_collection = cb if len(cb.objects) else None
    return cb


def off_floor(light_obj):
    """Make a light skip the backdrop floor (it still lights everything else). The rig's rim and softbox do this,
    so they cannot wash out the floor shadows."""
    light_obj['ai_off_floor'] = 1
    _no_floor()
    return light_obj


def compositor(sc, glow=1.0, glow_size=0.5, mist=1.0, top=(0.780, 0.827), bottom=(0.372, 0.325), zones=1.0):
    """The finish, in this order: an orange halo around the Glow materials (it tints the picture toward the glow's
    colour instead of adding light, so it shows on white), the distance fade into PAPER (range set by atmosphere),
    and the pull to PAPER in the caption strip (top 330 px) and the host area (bottom 620 px). top/bottom are
    (start, full) in normalised image height (0 = bottom). No vignette."""
    for vl in sc.view_layers:
        vl.use_pass_mist = True
        if 'glow' not in [a.name for a in vl.aovs]:
            a = vl.aovs.add()
            a.name, a.type = 'glow', 'COLOR'
    ng = bpy.data.node_groups.new('AiComp', 'CompositorNodeTree')
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    n, l = ng.nodes, ng.links
    rl = n.new('CompositorNodeRLayers')
    try:
        rl.scene = sc
    except Exception:
        pass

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
        return nd.outputs[0]

    img = rl.outputs['Image']
    res = {}
    if glow and 'glow' in rl.outputs:
        px = sc.render.resolution_x * sc.render.resolution_percentage / 100.0 / 1080.0
        halo = None
        for rad, wt in ((7.0, 0.55), (26.0, 0.6), (80.0, 0.5)):
            bl = n.new('CompositorNodeBlur')
            r_ = max(1.0, rad * px * glow_size / 0.5)
            bl.inputs['Size'].default_value = (r_, r_) if len(bl.inputs['Size'].default_value) == 2 else (r_, r_, 0)
            try:
                bl.inputs['Extend Bounds'].default_value = False
            except Exception:
                pass
            l.new(rl.outputs['glow'], bl.inputs['Image'])
            sc_ = n.new('ShaderNodeMix')
            sc_.data_type = 'RGBA'
            sc_.blend_type = 'MULTIPLY'
            sc_.inputs[0].default_value = 1.0
            l.new(bl.outputs['Image'], sc_.inputs[6])
            sc_.inputs[7].default_value = (wt, wt, wt, 1)
            if halo is None:
                halo = sc_.outputs[2]
            else:
                ad = n.new('ShaderNodeMix')
                ad.data_type = 'RGBA'
                ad.blend_type = 'ADD'
                ad.inputs[0].default_value = 1.0
                l.new(halo, ad.inputs[6])
                l.new(sc_.outputs[2], ad.inputs[7])
                halo = ad.outputs[2]
        sp = n.new('CompositorNodeSeparateColor')
        l.new(halo, sp.inputs[0])
        mxv = math2('MAXIMUM', math2('MAXIMUM', sp.outputs[0], sp.outputs[1]), sp.outputs[2])
        # hue of the halo (normalised so its largest channel is 1), and how much of it to lay over the picture
        inv = math2('DIVIDE', 1.0, math2('MAXIMUM', mxv, 1e-4))
        hue = n.new('ShaderNodeMix')
        hue.data_type = 'RGBA'
        hue.blend_type = 'MULTIPLY'
        hue.inputs[0].default_value = 1.0
        l.new(halo, hue.inputs[6])
        cc = n.new('CompositorNodeCombineColor')
        for i in range(3):
            l.new(inv, cc.inputs[i])
        l.new(cc.outputs[0], hue.inputs[7])
        fac = math2('MULTIPLY', mxv, 1.6 * glow)
        fac = math2('DIVIDE', fac, math2('ADD', fac, 1.0))          # soft knee: x / (1 + x)
        fac = math2('MULTIPLY', fac, 0.85, True)
        gm = n.new('ShaderNodeMix')
        gm.data_type = 'RGBA'
        l.new(fac, gm.inputs[0])
        l.new(img, gm.inputs[6])
        l.new(hue.outputs[2], gm.inputs[7])
        img = gm.outputs[2]
        res['glow'] = gm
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

    zs = math2('MULTIPLY', math2('MAXIMUM', mr(*top), mr(*bottom)), zones, True)
    mm = n.new('ShaderNodeMath')
    mm.operation = 'MULTIPLY'
    mm.use_clamp = True
    mm.inputs[0].default_value = 0.0
    mm.inputs[1].default_value = mist
    try:
        l.new(rl.outputs['Mist'], mm.inputs[0])
    except Exception as e:
        print('compositor: no mist pass (%s)' % e)
    m0 = n.new('ShaderNodeMix')
    m0.data_type = 'RGBA'
    l.new(mm.outputs[0], m0.inputs[0])
    l.new(img, m0.inputs[6])
    m0.inputs[7].default_value = PAPER_LINEAR
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(zs, mix.inputs[0])
    l.new(m0.outputs[2], mix.inputs[6])
    mix.inputs[7].default_value = PAPER_LINEAR
    out = n.new('NodeGroupOutput')
    l.new(mix.outputs[2], out.inputs[0])
    sc.compositing_node_group = ng
    res.update({'mix': mix, 'zone': zs, 'mist': mm})
    return res


def measure(path):
    """sRGB (0..255) means of the calm areas of a rendered PNG: dict(top=..., bottom=..., corners=[tl, tr, bl, br],
    worst=largest channel deviation from PAPER over those areas, checked on a grid of patches)."""
    import numpy as np
    img = bpy.data.images.load(path, check_existing=False)
    w, h, ch = img.size[0], img.size[1], img.channels
    px = np.empty(w * h * ch, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    a = (px.reshape(h, w, ch)[::-1, :, :3] * 255.0)          # row 0 = top
    ty, by = int(round(h * 330 / 1920.0)), int(round(h * (1920 - 620) / 1920.0))
    k = max(4, w // 40)
    res = {'top': a[:ty].mean(axis=(0, 1)).round(1).tolist(), 'bottom': a[by:].mean(axis=(0, 1)).round(1).tolist(),
           'corners': [a[:k, :k].mean(axis=(0, 1)).round(1).tolist(), a[:k, -k:].mean(axis=(0, 1)).round(1).tolist(),
                       a[-k:, :k].mean(axis=(0, 1)).round(1).tolist(), a[-k:, -k:].mean(axis=(0, 1)).round(1).tolist()]}
    worst = 0.0
    ref = np.array(PAPER_SRGB, dtype=np.float32)
    for zone in (a[:ty], a[by:]):
        gy, gx = max(1, zone.shape[0] // k), max(1, zone.shape[1] // k)
        for iy in range(gy):
            for ix in range(gx):
                p = zone[iy * k:(iy + 1) * k, ix * k:(ix + 1) * k].mean(axis=(0, 1))
                worst = max(worst, float(np.abs(p - ref).max()))
    res['worst'] = round(worst, 2)
    return res


class Shot(F.Shot):
    """fde_lib's Shot for this reel: clips to studio/public/ask-ai/shots, markers to studio/src/reels/ask-ai/shots,
    frames to studio/out/blender/ask-ai/<shot>/ (a per-reel folder, so another reel's frames are never reused).
    setup() applies the whole light look; keywords go to atmosphere (mist, ambient) and compositor (the rest)."""

    def __init__(self, name, frames, reel=REEL):
        super().__init__(name, frames, reel)
        argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
        if '--out' not in argv:
            self.args.out = os.path.join(STUDIO, 'out', 'blender', reel, name)
        _STATE['suns'], _STATE['ambient'] = [], 1.0
        atmosphere(self.sc)
        self.comp = None

    def setup(self, mist=(40.0, 90.0), ambient=1.0, **comp):
        setup_render(self.sc, self.args.engine, self.args.scale, self.args.samples)
        atmosphere(self.sc, mist=mist, ambient=ambient)
        self.comp = compositor(self.sc, **comp)
        return self.comp


# ---------------------------------------------------------------- materials

def _aov(m, color_out, strength_out):
    """Write emission colour x strength to the 'glow' AOV, which is what compositor() turns into the halo."""
    n, l = m.node_tree.nodes, m.node_tree.links
    mu = n.new('ShaderNodeMix')
    mu.data_type = 'RGBA'
    mu.blend_type = 'MULTIPLY'
    mu.inputs[0].default_value = 1.0
    l.new(color_out, mu.inputs[6])
    cc = n.new('ShaderNodeCombineColor')
    for i in range(3):
        l.new(strength_out, cc.inputs[i])
    l.new(cc.outputs[0], mu.inputs[7])
    a = n.new('ShaderNodeOutputAOV')
    a.aov_name = 'glow'
    l.new(mu.outputs[2], a.inputs['Color'])


class Glow(F.Glow):
    """fde_lib's Glow (emission = mix(color, tint_color, tint) * strength * gain; bake .gain and .tint), plus:
    it writes to the halo pass, and with `off` (a colour) the surface shows `off` at gain 0 and turns into the pure
    emission colour as gain rises, so an inlay on a white part reads as white-ish when idle and orange when live."""

    def __init__(self, name, color=ORANGE, strength=1.1, off=None, rough=0.3, tint_color=BLUE, halo=True, **kw):
        base = off if off is not None else (color[0] * 0.4, color[1] * 0.4, color[2] * 0.4)
        super().__init__(name, color, strength, base=base, rough=rough, tint_color=tint_color, **kw)
        n, l = self.mat.node_tree.nodes, self.mat.node_tree.links
        b = self.bsdf
        em_col = b.inputs['Emission Color'].links[0].from_socket
        em_str = b.inputs['Emission Strength'].links[0].from_socket
        if off is not None:
            cl = n.new('ShaderNodeClamp')
            l.new(self.gain, cl.inputs['Value'])
            mx = n.new('ShaderNodeMix')
            mx.data_type = 'RGBA'
            l.new(cl.outputs[0], mx.inputs[0])
            mx.inputs[6].default_value = (*off[:3], 1)
            mx.inputs[7].default_value = (color[0] * 0.4, color[1] * 0.4, color[2] * 0.4, 1)
            l.new(mx.outputs[2], b.inputs['Base Color'])
        if halo:
            _aov(self.mat, em_col, em_str)


def emissive(name, color=ORANGE, strength=1.1, **kw):
    return Glow(name, color, strength, **kw)


def charge(name='charge', strength=1.1, off=None, color=ORANGE, **kw):
    """The reel's energy colour as a material: orange emission with a halo. Returns a Glow (.mat, .gain)."""
    return Glow(name, color, strength, off=off, **kw)


def ceramic(name='ceramic', color=None, rough=0.14):
    """Glazed white ceramic: soft body under a clear glossy coat."""
    return pbr(name, color or CERAMIC, rough=0.38, Coat_Weight=1.0, Coat_Roughness=rough, Coat_IOR=1.5,
               Subsurface_Weight=0.25, Subsurface_Radius=(0.5, 0.42, 0.36), Subsurface_Scale=0.06)


def satin(name='satin', color=None, rough=0.44):
    """Satin white plastic."""
    return pbr(name, color or SATIN, rough=rough, vary=0.04, vary_scale=40.0)


def frosted_glass(name='frosted_glass', color=(0.93, 0.96, 1.0), rough=0.32):
    return glass(name, color, rough=rough)


def clear_glass(name='clear_glass', color=(0.96, 0.98, 1.0)):
    return glass(name, color, rough=0.015)


def aluminium(name='aluminium', color=None, rough=0.3, axis=(1, 0, 0)):
    """Brushed, lightly anodised aluminium. `axis` is the brushing direction (object space)."""
    sc_ = tuple(1.0 if a else 60.0 for a in axis)
    return pbr(name, color or ALUMINIUM, rough=rough, metal=0.84, brushed=sc_, bump_scale=3.0, bump=0.05,
               bump_dist=0.002)


def gold(name='gold', rough=0.24):
    return pbr(name, GOLD, rough=rough, metal=1.0)


def copper(name='copper', rough=0.3):
    return pbr(name, COPPER, rough=rough, metal=1.0, vary=0.05, vary_scale=30.0)


def silicon(name='silicon', color=None, rough=0.3):
    """Pale, cool blue-grey crystal for the nano world."""
    return pbr(name, color or SILICON, rough=rough, Coat_Weight=0.5, Coat_Roughness=0.12, Specular_IOR_Level=0.7)


def ink(name='ink', color=None):
    return pbr(name, color or INK, rough=0.42)


def screen_mat(name, color, strength=1.0, rough=0.5):
    """An unlit display colour: pure emission, no reflections, no halo."""
    m = pbr(name, (0.0, 0.0, 0.0, 1), rough=rough, Specular_IOR_Level=0.0)
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value = (*color[:3], 1)
    b.inputs['Emission Strength'].default_value = strength
    return m


def _math(n, l, op, a=None, b=None, clampit=False):
    return F._math(n, l, op, a, b, clampit)


def _mix(n, l, fac, a, b):
    """Colour mix node; fac/a/b are sockets or constants. Returns the result socket."""
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    for i, v in ((0, fac), (6, a), (7, b)):
        if hasattr(v, 'is_linked'):
            l.new(v, mx.inputs[i])
        elif i == 0:
            mx.inputs[0].default_value = v
        else:
            mx.inputs[i].default_value = (*v[:3], 1)
    return mx.outputs[2]


def _brick(n, l, vec, scale, width, row, mortar, offset=0.5):
    br = n.new('ShaderNodeTexBrick')
    br.offset = offset
    br.inputs['Color1'].default_value = (0, 0, 0, 1)
    br.inputs['Color2'].default_value = (1, 1, 1, 1)
    br.inputs['Mortar'].default_value = (0.5, 0.5, 0.5, 1)
    br.inputs['Scale'].default_value = scale
    br.inputs['Mortar Size'].default_value = mortar
    br.inputs['Mortar Smooth'].default_value = 0.0
    br.inputs['Bias'].default_value = 0.0
    br.inputs['Brick Width'].default_value = width
    br.inputs['Row Height'].default_value = row
    l.new(vec, br.inputs['Vector'])
    bw = n.new('ShaderNodeRGBToBW')
    l.new(br.outputs['Color'], bw.inputs[0])
    return bw.outputs[0], br.outputs['Fac']


def die_mat(name='die', scale=1.0):
    """A bare chip die: a dark mirror divided into fine rectangular blocks (cores, caches, memory arrays) whose
    colour drifts through blue, violet, teal and bronze with the block and the viewing angle. Pattern in object XY;
    `scale` > 1 makes the blocks finer. The one deliberately dark material of the reel."""
    m, n, l = F._new_mat(name)
    b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    v = mp.outputs['Vector']
    cva, cma = _brick(n, l, v, 3.1, 1.1, 0.62, 0.012, offset=0.37)
    mp2 = n.new('ShaderNodeMapping')
    mp2.inputs['Rotation'].default_value = (0, 0, PI / 2)
    mp2.inputs['Location'].default_value = (0.37, 0.21, 0)
    l.new(v, mp2.inputs['Vector'])
    cvb, cmb = _brick(n, l, mp2.outputs['Vector'], 2.3, 1.4, 0.74, 0.016, offset=0.41)
    cv = _math(n, l, 'FRACT', _math(n, l, 'ADD', cva, _math(n, l, 'MULTIPLY', cvb, 1.618)))
    cm = _math(n, l, 'MAXIMUM', cma, cmb)
    fv, fm = _brick(n, l, v, 26.0, 0.5, 0.25, 0.04, offset=0.0)
    lw = n.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.35
    t = _math(n, l, 'ADD', _math(n, l, 'MULTIPLY', cv, 0.75), _math(n, l, 'MULTIPLY', fv, 0.08))
    t = _math(n, l, 'ADD', t, _math(n, l, 'MULTIPLY', lw.outputs['Facing'], 0.6))
    t = _math(n, l, 'FRACT', t)
    cr = n.new('ShaderNodeValToRGB')
    e = cr.color_ramp.elements
    cols = [(0.0, (0.03, 0.06, 0.20)), (0.24, (0.11, 0.05, 0.21)), (0.48, (0.025, 0.14, 0.18)),
            (0.70, (0.20, 0.15, 0.07)), (0.86, (0.15, 0.06, 0.13)), (1.0, (0.03, 0.06, 0.20))]
    e[0].position, e[0].color = cols[0][0], (*cols[0][1], 1)
    e[1].position, e[1].color = cols[-1][0], (*cols[-1][1], 1)
    for p, c_ in cols[1:-1]:
        el = e.new(p)
        el.color = (*c_, 1)
    l.new(t, cr.inputs['Fac'])
    dark = _math(n, l, 'SUBTRACT', 1.0, _math(n, l, 'MAXIMUM', _math(n, l, 'MULTIPLY', fm, 0.45), cm), True)
    l.new(_mix(n, l, dark, (0.004, 0.004, 0.006), cr.outputs['Color']), b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = 1.0
    l.new(_math(n, l, 'ADD', 0.10, _math(n, l, 'MULTIPLY', fv, 0.22)), b.inputs['Roughness'])
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.25
    bp.inputs['Distance'].default_value = 0.002
    l.new(dark, bp.inputs['Height'])
    l.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def pcb(name='pcb', scale=1.0, lines=30.0):
    """A white circuit board: satin white soldermask with fine gold traces running in bundles along x and y, and
    gold vias. Pattern in object XY (the board lies in XY); `lines` = traces per unit, `scale` > 1 makes it finer."""
    m, n, l = F._new_mat(name)
    b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')

    def layer(rot, off, bw, thr, per):
        mp = n.new('ShaderNodeMapping')
        mp.inputs['Rotation'].default_value = (0, 0, rot)
        mp.inputs['Location'].default_value = off
        mp.inputs['Scale'].default_value = (scale, scale, scale)
        l.new(tc.outputs['Object'], mp.inputs['Vector'])
        v, _ = _brick(n, l, mp.outputs['Vector'], 1.0, bw, per / lines, 0.0)
        present = _math(n, l, 'GREATER_THAN', v, thr)
        sp = n.new('ShaderNodeSeparateXYZ')
        l.new(mp.outputs['Vector'], sp.inputs[0])
        yl = _math(n, l, 'MULTIPLY', sp.outputs['Y'], lines)
        line = _math(n, l, 'LESS_THAN', _math(n, l, 'ABSOLUTE', _math(n, l, 'SUBTRACT', _math(n, l, 'FRACT', yl), 0.5)),
                     0.2)
        idx = _math(n, l, 'MODULO', _math(n, l, 'FLOOR', _math(n, l, 'ABSOLUTE', yl)), per)
        inner = _math(n, l, 'LESS_THAN', idx, per - 2.5)
        return _math(n, l, 'MULTIPLY', _math(n, l, 'MULTIPLY', present, line), inner), present

    l1, p1 = layer(0.0, (0.13, 0.07, 0), 3.2, 0.45, 8.0)
    l2, _ = layer(PI / 2, (0.31, 0.19, 0), 2.6, 0.5, 7.0)
    tr = _math(n, l, 'MAXIMUM', l1, _math(n, l, 'MULTIPLY', l2, _math(n, l, 'SUBTRACT', 1.0, p1)))
    sp = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sp.inputs[0])
    cb = n.new('ShaderNodeCombineXYZ')
    l.new(sp.outputs['X'], cb.inputs[0])
    l.new(sp.outputs['Y'], cb.inputs[1])
    vo = n.new('ShaderNodeTexVoronoi')
    vo.voronoi_dimensions = '2D'
    vo.inputs['Scale'].default_value = 4.5 * scale
    vo.inputs['Randomness'].default_value = 0.85
    l.new(cb.outputs[0], vo.inputs['Vector'])
    ring = _math(n, l, 'LESS_THAN', vo.outputs['Distance'], 0.085)
    hole = _math(n, l, 'LESS_THAN', vo.outputs['Distance'], 0.035)
    g = _math(n, l, 'MAXIMUM', tr, ring)
    base = _mix(n, l, g, (0.80, 0.80, 0.785), GOLD)
    l.new(_mix(n, l, hole, base, (0.05, 0.045, 0.04)), b.inputs['Base Color'])
    l.new(_math(n, l, 'MULTIPLY', g, _math(n, l, 'SUBTRACT', 1.0, hole)), b.inputs['Metallic'])
    l.new(_math(n, l, 'SUBTRACT', 0.4, _math(n, l, 'MULTIPLY', g, 0.14)), b.inputs['Roughness'])
    b.inputs['Coat Weight'].default_value = 0.25
    b.inputs['Coat Roughness'].default_value = 0.2
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.35
    bp.inputs['Distance'].default_value = 0.003
    l.new(g, bp.inputs['Height'])
    l.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def perforated(name='perforated', pitch=0.05, color=None, hole=(0.03, 0.032, 0.038)):
    """White sheet metal with a grid of small dark holes (pattern in object XZ: for vertical fronts facing -y)."""
    m, n, l = F._new_mat(name)
    b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    sp = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sp.inputs[0])
    cb = n.new('ShaderNodeCombineXYZ')
    l.new(sp.outputs['X'], cb.inputs[0])
    l.new(sp.outputs['Z'], cb.inputs[1])
    vo = n.new('ShaderNodeTexVoronoi')
    vo.voronoi_dimensions = '2D'
    vo.inputs['Scale'].default_value = 1.0 / pitch
    vo.inputs['Randomness'].default_value = 0.0
    l.new(cb.outputs[0], vo.inputs['Vector'])
    mr = n.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.27, 0.34
    l.new(vo.outputs['Distance'], mr.inputs['Value'])
    l.new(_mix(n, l, mr.outputs['Result'], hole, color or SATIN), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.45
    return m


def _shared(name, fn):
    """One material per scene for the props that get built many times."""
    return bpy.data.materials.get(name) or fn(name)


# ---------------------------------------------------------------- mesh and text helpers

def slab(mb, rings, loc=(0, 0, 0), rot=(0, 0, 0), segs=8, caps=None):
    """A solid made of stacked rounded-rectangle outlines: rings = [(size_x, size_y, corner_radius, z, material)],
    bottom to top; a ring's material paints the band up to the next ring. `caps` = (bottom, top) materials (default:
    the first and last ring's). Use it for pillowed slabs, recessed panels, inlay grooves and bezels."""
    M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
    bm = mb.bm
    vr = []
    for sx, sy, r, z, _ in rings:
        vr.append([bm.verts.new(M @ Vector((p[0], p[1], z))) for p in MB._rrect(sx, sy, r, segs)])
    caps = caps or (rings[0][4], rings[-1][4])

    def paint(f, mat):
        f.material_index = mb._mi(mat)
        f.smooth = True
        for lp in f.loops:
            lp[mb.uv].uv = (-5, -5)

    paint(bm.faces.new(list(reversed(vr[0]))), caps[0])
    paint(bm.faces.new(vr[-1]), caps[1])
    cnt = len(vr[0])
    for k in range(len(vr) - 1):
        a, b = vr[k], vr[k + 1]
        for i in range(cnt):
            j = (i + 1) % cnt
            paint(bm.faces.new((a[i], a[j], b[j], b[i])), rings[k][4])


def sharpen(mb, deg=32.0):
    """Mark every crease steeper than `deg` as a sharp edge, so smooth shading does not smear across it."""
    lim = math.radians(deg)
    mb.bm.normal_update()
    for e in mb.bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim:
            e.smooth = False


_TW = {}


def _bbox_w(body, size, font, spacing):
    cu = bpy.data.curves.new('_tw', 'FONT')
    cu.body = body
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size
    cu.space_character = spacing
    o = bpy.data.objects.new('_tw', cu)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    w = o.dimensions.x
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    return w


def text_width(body, size, font=FONT_SANS, spacing=1.0):
    """The advance width of `body` (leading and trailing spaces count), in units, for laying text out by hand."""
    key = (body, font, spacing)
    if key not in _TW:
        _TW[key] = _bbox_w('|' + body + '|', 1.0, font, spacing) - _bbox_w('||', 1.0, font, spacing)
    return _TW[key] * size


def fit_text(o, max_w, max_h=None):
    """Shrink a text object's size until it fits max_w (and max_h). Returns the object."""
    bpy.context.view_layer.update()
    d = o.dimensions
    k = 1.0
    if d.x > max_w:
        k = max_w / d.x
    if max_h and d.y * k > max_h:
        k = max_h / d.y
    if k < 1.0:
        o.data.size *= k
    return o


def hide_until(o, at):
    """Invisible (scale 0) before frame `at`, there from `at` on."""
    o.scale = (0, 0, 0)
    o.keyframe_insert('scale', frame=at - 1)
    o.scale = (1, 1, 1)
    o.keyframe_insert('scale', frame=at)
    return o


def pop(o, at, dur=9, to=1.0):
    """Scale 0 -> `to` with a small overshoot starting at frame `at` (invisible before it)."""
    c1, c3 = 1.70158, 2.70158
    o.scale = (0, 0, 0)
    o.keyframe_insert('scale', frame=at - 1)
    for k in range(1, dur + 1):
        t = k / float(dur)
        v = to * (1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2)
        o.scale = (v, v, v)
        o.keyframe_insert('scale', frame=at - 1 + k)
    return o


def twinkle(glows, f0, f1, seed=1, duty=0.4, period=(10, 34), fade=3, lo=0.0, hi=1.0):
    """Random eased blinking: bakes .gain of every Glow in `glows` between lo and hi. duty = share of time lit,
    period = (shortest, longest) on-or-off stretch in frames."""
    rnd = random.Random(seed)
    for g in glows:
        edges, f, on = [], f0 - rnd.randint(0, period[1]), rnd.random() < duty
        while f <= f1 + 1:
            span = rnd.randint(period[0], period[1])
            span = max(2, int(span * (2 * duty if on else 2 * (1 - duty))))
            edges.append((f, f + span, on))
            f += span
            on = not on

        def fn(fr, edges=edges):
            v = 0.0
            for a, b, o_ in edges:
                if o_:
                    v = max(v, min(ramp(fr, a - fade, a), 1 - ramp(fr, b - fade, b)))
            return lo + (hi - lo) * smooth(v)
        bake_sock(g.gain, fn, f0, f1)


class Prop:
    """A built thing: .root plus whatever named parts its builder lists."""

    def __init__(self, **kw):
        self.__dict__.update(kw)


def _place(o, loc, rot, scale=1.0):
    o.location = loc
    o.rotation_euler = rot
    o.scale = (scale, scale, scale)
    return o


# ================================================================ token tile

class Tile(Prop):
    def set_active(self, v):
        self.glow.gain.default_value = v

    def bake_active(self, fn, f0, f1):
        bake_sock(self.glow.gain, fn, f0, f1)


def tile(c, front, back=None, loc=(0, 0, 0.5), rot=(0, 0, 0), flip_axis='x', size=(1.6, 1.0, 0.22), font=FONT_SANS,
         back_font=FONT_MONO, text_size=0.56, name='tile', glow=None):
    """A token tile: a thick pillowed slab of white ceramic with INK text inlaid in a recessed panel on its front
    (faces -y) and, with `back`, other text on its back, oriented so that rotating .root by pi about its local
    `flip_axis` ('x' tumbles it forward, 'z' spins it) shows the back the right way up. Origin = the tile centre.
    .glow lights a thin orange inlay line around both panels and a strip around the edge (set_active / bake_active).
    Leading and trailing spaces of the texts are dropped (the text is centred)."""
    Wd, Ht, T = size
    root = _place(empty(name, c), loc, rot)
    cer = _shared('ai_tile_ceramic', lambda nm: ceramic(nm))
    g = glow or charge(name + '_glow', off=(0.66, 0.66, 0.65))
    if glow is None:
        g.gain.default_value = 0.0
    R, re, p, gw, d, gs = 0.15, 0.05, 0.075, 0.028, 0.016, 0.03

    def ring(i, z, mat):
        return (Wd - 2 * i, Ht - 2 * i, max(R - i, 0.02), z, mat)

    rings = [ring(p + gw, -T / 2 + d, g.mat), ring(p, -T / 2, cer), ring(re, -T / 2, cer)]
    for k in range(1, 5):
        a = k * PI / 8
        rings.append(ring(re * (1 - math.sin(a)), -T / 2 + re * (1 - math.cos(a)), cer))
    rings += [ring(0, -gs / 2, g.mat), ring(0, gs / 2, cer), ring(0, T / 2 - re, cer)]
    for k in range(1, 5):
        a = k * PI / 8
        rings.append(ring(re * (1 - math.cos(a)), T / 2 - re + re * math.sin(a), cer))
    rings += [ring(p, T / 2, g.mat), ring(p + gw, T / 2 - d, cer)]
    mb = MB()
    slab(mb, rings, rot=(PI / 2, 0, 0), segs=10, caps=(cer, cer))
    sharpen(mb, 25)
    body = mb.obj(name + '_body', c, bevel=0.004, segs=2, parent=root, angle=25)
    inkm = _shared('ai_ink', lambda nm: ink(nm))
    yf = T / 2 - d + 0.0015
    max_w, max_h = Wd - 2 * (p + gw) - 0.24, Ht - 2 * (p + gw) - 0.2
    ft = text(name + '_front', front.strip(), text_size, c, inkm, loc=(0, -yf, 0), rot=(PI / 2, 0, 0), font=font,
              parent=root)
    fit_text(ft, max_w, max_h)
    bt = None
    if back is not None:
        brot = (-PI / 2, 0, 0) if flip_axis == 'x' else (PI / 2, 0, PI)
        bt = text(name + '_back', str(back).strip(), text_size * 0.9, c, inkm, loc=(0, yf, 0), rot=brot,
                  font=back_font, parent=root, bold=0.008)
        fit_text(bt, max_w, max_h)
    return Tile(root=root, body=body, front=ft, back=bt, glow=g, size=size, flip_axis=flip_axis)


# ================================================================ phone

class Bubble(Prop):
    pass


class Phone(Prop):
    def _mat(self, key, color, strength=1.0):
        return _shared('ai_scr_' + key, lambda nm: screen_mat(nm, color, strength))

    def bubble(self, body, side='right', y=0.0, size=0.29, color=None, max_w=None, font=FONT_SANS, name=None):
        """A chat bubble on the screen. side 'right' = the user (white text on ORANGE, or pass color=L.INK), 'left' =
        the assistant (INK text on pale grey). y = the bubble's centre in screen units (0 = middle of the screen).
        Long text wraps at max_w (default 76% of the screen). Returns Bubble(.root .plate .text .w .h); .root's
        origin is the bubble's outer bottom corner, so pop(b.root, frame) grows it out of that corner."""
        c = self.c
        name = name or 'bubble%d' % len(self.bubbles)
        right = side == 'right'
        max_w = max_w or self.sw * 0.76
        pad_x, pad_y, lh = 0.66 * size, 0.5 * size, 1.22 * size
        words, lines, cur = body.split(), [], ''
        for w_ in words:
            trial = (cur + ' ' + w_).strip()
            if cur and text_width(trial, size, font) > max_w - 2 * pad_x:
                lines.append(cur)
                cur = w_
            else:
                cur = trial
        lines.append(cur)
        tw = max(text_width(ln, size, font) for ln in lines)
        bw, bh = tw + 2 * pad_x, len(lines) * lh + 2 * pad_y - 0.22 * size
        if right:
            bcol = color if color is not None else ORANGE
            pm = self._mat('user_%02x%02x%02x' % tuple(int(255 * clamp(v) ** 0.45) for v in bcol[:3]), bcol, 1.0)
            tm = self._mat('white', (1, 1, 1), 1.25)
        else:
            bcol = color if color is not None else GREY
            pm = self._mat('asst_%02x%02x%02x' % tuple(int(255 * clamp(v) ** 0.45) for v in bcol[:3]), bcol, 1.0)
            tm = self._mat('ink', INK, 1.0)
        margin = 0.17
        x_edge = self.sw / 2 - margin if right else -self.sw / 2 + margin
        root = empty(name, c, (x_edge, y - bh / 2, 0.0), parent=self.screen)
        cx = -bw / 2 if right else bw / 2
        mb = MB()
        mb.rbox((bw, bh, 0.004), (cx, bh / 2, 0.004), pm, min(bh / 2 - 1e-3, 0.62 * size + 0.08), segs=12)
        plate = mb.obj(name + '_plate', c, bevel=0, parent=root, wn=False)
        cu_t = text(name + '_text', '\n'.join(lines), size, c, tm, loc=(cx - tw / 2, bh / 2, 0.0085), font=font,
                    align='LEFT', parent=root)
        cu_t.data.space_line = 1.2
        b = Bubble(root=root, plate=plate, text=cu_t, w=bw, h=bh, side=side)
        self.bubbles.append(b)
        return b

    def piece(self, body, x, y, size=0.29, color=None, font=FONT_SANS, name=None):
        """One piece of text on the screen, left-aligned at screen (x, y) (y = the middle of the line). Returns the
        text object; obj['w'] is its advance width (spaces included)."""
        key, colr = ('ink', INK) if color is None else ('c%02x%02x%02x' % tuple(int(255 * clamp(v) ** 0.45)
                                                                             for v in color[:3]), color)
        o = text(name or 'piece%d' % self.n_piece, body.strip(), size, self.c, self._mat(key, colr, 1.0),
                 loc=(x + text_width(body[:len(body) - len(body.lstrip())], size, font), y, 0.006), font=font,
                 align='LEFT', parent=self.screen)
        o['w'] = text_width(body, size, font)
        self.n_piece += 1
        return o

    def pieces(self, parts, x0=None, y0=1.0, size=0.29, max_w=None, line=1.45, color=None, font=FONT_SANS):
        """Lay out word pieces ([' The', ' sky', ' is', ...]: each keeps its own leading space) as flowing, wrapped
        text starting at screen (x0, y0). Returns the text objects in order; reveal them with hide_until()/pop()."""
        x0 = -self.sw / 2 + 0.24 if x0 is None else x0
        max_w = max_w or (self.sw / 2 - 0.24 - x0)
        out, x, y = [], 0.0, y0
        for p in parts:
            w_ = text_width(p, size, font)
            if x > 0 and p[:1] == ' ' and x + w_ > max_w:
                x, y = 0.0, y - line * size
            if x == 0.0:
                p = p.lstrip()
                w_ = text_width(p, size, font)
            out.append(self.piece(p, x0 + x, y, size, color, font))
            x += w_
        return out


def phone(c, loc=(0, 0, 3.5), rot=(0, 0, 0), chrome=True, name='phone'):
    """A modern phone standing upright: brushed aluminium frame, white glass back, a thin dark bezel and a bright
    white chat screen. 3.4 x 7.0 x 0.34, origin at its centre, the screen faces -y. No marks of any brand.
    `chrome` adds the chat input bar at the bottom of the screen. See Phone.bubble / .piece / .pieces."""
    Wd, Ht, T = 3.4, 7.0, 0.34
    root = _place(empty(name, c), loc, rot)
    al = aluminium(name + '_frame', axis=(0, 1, 0), rough=0.26)
    backm = ceramic(name + '_back', (0.78, 0.785, 0.79, 1), rough=0.1)
    bez = pbr(name + '_bezel', (0.008, 0.008, 0.01, 1), rough=0.5, Specular_IOR_Level=0.15)
    scr = screen_mat(name + '_screen', (1, 1, 1), 1.22)
    R, re, bz, fr = 0.5, 0.075, 0.06, 0.06

    def ring(i, z, mat):
        return (Wd - 2 * i, Ht - 2 * i, max(R - i, 0.02), z, mat)

    rings = [ring(fr + 0.03, -T / 2, al), ring(re, -T / 2, al)]
    for k in range(1, 5):
        a = k * PI / 8
        rings.append(ring(re * (1 - math.sin(a)), -T / 2 + re * (1 - math.cos(a)), al))
    rings.append(ring(0, T / 2 - re, al))
    for k in range(1, 5):
        a = k * PI / 8
        rings.append(ring(re * (1 - math.cos(a)), T / 2 - re + re * math.sin(a), al))
    rings += [ring(fr, T / 2, bez), ring(fr + bz, T / 2, scr)]
    mb = MB()
    slab(mb, rings, rot=(PI / 2, 0, 0), segs=14, caps=(backm, scr))
    # side buttons
    mb.rbox((0.035, 0.1, 0.78), (Wd / 2 + 0.008, 0, 1.25), al, 0.016)
    mb.rbox((0.035, 0.1, 0.46), (-Wd / 2 - 0.008, 0, 1.75), al, 0.016)
    mb.rbox((0.035, 0.1, 0.46), (-Wd / 2 - 0.008, 0, 1.15), al, 0.016)
    # camera island on the back
    mb.rbox((1.25, 1.25, 0.07), (0.82, T / 2 + 0.03, 2.45), backm, 0.34, rot=(PI / 2, 0, 0), segs=10)
    lens = pbr(name + '_lens', (0.01, 0.012, 0.02, 1), rough=0.03, Coat_Weight=1.0)
    for lx, lz in ((1.1, 2.75), (0.54, 2.75), (0.82, 2.14)):
        mb.cyl(0.21, 0.05, (lx, T / 2 + 0.06, lz), al, segs=32, rot=(-PI / 2, 0, 0))
        mb.cyl(0.15, 0.056, (lx, T / 2 + 0.06, lz), lens, segs=32, rot=(-PI / 2, 0, 0))
    sharpen(mb, 28)
    body = mb.obj(name + '_body', c, bevel=0.005, segs=2, parent=root, angle=28)
    sw, sh = Wd - 2 * (fr + bz), Ht - 2 * (fr + bz)
    screen = empty(name + '_screen', c, (0, -T / 2 - 0.001, 0), parent=root, rot=(PI / 2, 0, 0))
    ph = Phone(root=root, body=body, screen=screen, sw=sw, sh=sh, c=c, bubbles=[], n_piece=0, size=(Wd, Ht, T))
    mb = MB()
    mb.cyl(0.062, 0.002, (0, sh / 2 - 0.24, 0.001), ph._mat('black', (0.004, 0.004, 0.005), 1.0), segs=24)
    if chrome:
        yb = -sh / 2 + 0.42
        mb.rbox((sw - 0.4, 0.44, 0.003), (0, yb, 0.0025), ph._mat('field', col('#ECECEF'), 1.0), 0.22, segs=10)
        mb.cyl(0.15, 0.004, (sw / 2 - 0.2 - 0.22, yb, 0.004), ph._mat('send', ORANGE, 1.0), segs=32)
        wm, sx = ph._mat('white', (1, 1, 1), 1.25), sw / 2 - 0.42
        mb.box((0.028, 0.15, 0.002), (sx, yb - 0.005, 0.009), wm)
        for sgn in (-1, 1):
            mb.box((0.028, 0.1, 0.002), (sx + sgn * 0.03, yb + 0.04, 0.009), wm, rot=(0, 0, sgn * PI / 4))
    ph.ui = mb.obj(name + '_ui', c, bevel=0, parent=screen, wn=False)
    return ph


# ================================================================ GPU accelerator module

def _mlcc(mb, x, y, z, m_body, m_end, along_x=True, s=1.0):
    """One tiny ceramic capacitor (tan body, tinned ends) standing on z."""
    a, b, h = 0.085 * s, 0.045 * s, 0.04 * s
    sz = (a, b, h) if along_x else (b, a, h)
    mb.box(sz, (x, y, z + h / 2), m_body)
    for sgn in (-1, 1):
        o = sgn * (a / 2 - 0.011 * s)
        e = (0.024 * s, b + 0.004, h + 0.004) if along_x else (b + 0.004, 0.024 * s, h + 0.004)
        mb.box(e, (x + (o if along_x else 0), y + (0 if along_x else o), z + h / 2), m_end)


def gpu_module(c, loc=(0, 0, 0), rot=(0, 0, 0), name='gpu'):
    """A data-centre GPU accelerator module lying flat: a white board (4 x 6, long axis y) with gold traces and an
    edge connector at -y, the processor package in the middle (substrate, stiffener ring, silicon interposer, the
    bare die with stacks of memory on both sides, rows of tiny capacitors) under a brushed aluminium heat spreader
    that lifts off, and the power stage (inductors, regulators) at +y. Origin = centre of the board's underside.
    .root .board .parts .lid (.lid_z = its resting z: animate .lid.location.z above that to lift it)
    .die (empty at the centre of the die's top face) .die_obj .die_size .mem (empties on the 6 memory stacks)
    .connector (empty on the gold fingers) .package (empty at the package centre, board level)."""
    root = _place(empty(name, c), loc, rot)
    BW, BL, BT = 4.0, 6.0, 0.1
    py = 0.42
    m_pcb = pcb(name + '_pcb')
    m_gold = gold(name + '_gold')
    m_al = aluminium(name + '_lid', axis=(1, 0, 0))
    m_ring = aluminium(name + '_ring', color=(0.74, 0.75, 0.77, 1), rough=0.36, axis=(0, 1, 0))
    m_die = die_mat(name + '_die')
    m_memdie = die_mat(name + '_memdie', scale=2.6)
    m_si = silicon(name + '_interposer', (0.40, 0.47, 0.57, 1), rough=0.22)
    m_sub = satin(name + '_substrate', (0.60, 0.67, 0.63, 1))
    m_dark = pbr(name + '_dark', (0.03, 0.032, 0.04, 1), rough=0.42)
    m_cap = pbr(name + '_mlcc', (0.56, 0.45, 0.33, 1), rough=0.5)
    m_tin = pbr(name + '_tin', (0.84, 0.84, 0.82, 1), rough=0.32, metal=1.0)
    m_ind = pbr(name + '_inductor', (0.33, 0.35, 0.38, 1), rough=0.62)
    m_mem = pbr(name + '_mem', (0.07, 0.075, 0.09, 1), rough=0.3, metal=0.5)
    m_hole = pbr(name + '_hole', (0.02, 0.02, 0.022, 1), rough=0.8)

    # ---- the board: slab, gold fingers, fan-out traces, mounting holes, fiducials
    mb = MB()
    mb.rbox((BW, BL, BT), (0, 0, BT / 2), m_pcb, 0.14)
    zt = BT
    nf = 30
    for i in range(nf):
        if i in (8, 9):
            continue
        mb.box((0.078, 0.52, 0.006), (-1.74 + i * 0.12, -BL / 2 + 0.34, zt + 0.003), m_gold)
    for i in range(18):
        x0 = -1.02 + i * 0.12
        x1 = -1.62 + i * (3.24 / 17)
        dx = abs(x1 - x0)
        Path([(x0, py - 1.42), (x0, -1.42), (x1, -1.42 - dx), (x1, -BL / 2 + 0.6)], 0.04).ribbon(
            mb, 0.026, zt + 0.002, m_gold)
    for sx in (-1, 1):
        for sy in (-1, 1):
            hx, hy = sx * (BW / 2 - 0.27), sy * (BL / 2 - 0.27) + (0.62 if sy < 0 else 0)
            mb.cyl(0.15, 0.008, (hx, hy, zt), m_gold, segs=32)
            mb.cyl(0.085, 0.012, (hx, hy, zt), m_hole, segs=24)
    for fx, fy in ((-1.55, 1.55), (1.55, -1.25), (-1.55, -1.25)):
        mb.cyl(0.045, 0.006, (fx, fy, zt), m_gold, segs=20)
    board = mb.obj(name + '_board', c, bevel=0.006, segs=2, parent=root)

    # ---- everything soldered to it
    mb = MB()
    zs = zt + 0.07
    mb.rbox((2.84, 2.84, 0.07), (0, py, zt + 0.035), m_sub, 0.07)
    mb.rframe((2.84, 2.84), 0.07, 0.2, 0.055, (0, py, zs + 0.0275), m_ring)
    zi = zs + 0.032
    mb.box((2.12, 1.86, 0.032), (0, py, zs + 0.016), m_si)
    mem = []
    for sx in (-1, 1):
        for k in range(3):
            mx, my = sx * 0.83, py + (k - 1) * 0.58
            for j in range(4):
                mb.box((0.36, 0.5, 0.02), (mx, my, zi + 0.01 + j * 0.024), m_mem)
                if j < 3:
                    mb.box((0.34, 0.48, 0.004), (mx, my, zi + 0.022 + j * 0.024), m_gold)
            mb.box((0.36, 0.5, 0.004), (mx, my, zi + 0.094), m_memdie)
            mem.append(empty('%s_mem%d' % (name, len(mem)), c, (mx, my, zi + 0.096), parent=root))
    for sy in (-1, 1):                      # capacitors on the package, inside the ring
        for i in range(15):
            _mlcc(mb, -0.98 + i * 0.14, py + sy * 1.08, zs, m_cap, m_tin, True, 0.9)
    for sx in (-1, 1):                      # capacitor banks beside the package
        for col_ in range(2):
            for i in range(20):
                _mlcc(mb, sx * (1.62 + col_ * 0.15), py - 1.25 + i * 0.13, zt, m_cap, m_tin, True)
    for i in range(22):                     # a row between package and power stage
        _mlcc(mb, -1.42 + i * 0.135, py + 1.62, zt, m_cap, m_tin, False)
    for i in range(7):                      # power stage: inductors and regulators
        ix = -1.5 + i * 0.5
        mb.rbox((0.38, 0.38, 0.27), (ix, 2.5, zt + 0.135), m_ind, 0.06)
        mb.box((0.1, 0.4, 0.02), (ix - 0.2, 2.5, zt + 0.01), m_tin)
        mb.box((0.1, 0.4, 0.02), (ix + 0.2, 2.5, zt + 0.01), m_tin)
        mb.box((0.26, 0.2, 0.05), (ix, 2.13, zt + 0.025), m_dark)
        for q in range(4):
            mb.box((0.03, 0.012, 0.012), (ix - 0.09 + q * 0.06, 2.02, zt + 0.006), m_tin)
    for qx, qy, qs in ((-1.42, -1.78, 0.34), (1.4, -1.72, 0.3), (0.0, -1.95, 0.0)):   # small controllers
        if qs:
            mb.box((qs, qs, 0.055), (qx, qy, zt + 0.0275), m_dark)
            for q in range(6):
                for sgn in (-1, 1):
                    mb.box((0.02, 0.03, 0.012), (qx - qs / 2 + 0.045 + q * (qs - 0.09) / 5, qy + sgn * (qs / 2 + 0.008),
                                                 zt + 0.006), m_tin)
    for i in range(8):
        _mlcc(mb, -1.62 + i * 0.13, -1.38, zt, m_cap, m_tin, False)
        _mlcc(mb, 0.72 + i * 0.13, -1.38, zt, m_cap, m_tin, False)
    mb.rbox((0.3, 0.13, 0.08), (1.38, -2.15, zt + 0.04), m_tin, 0.05)      # crystal can
    parts = mb.obj(name + '_parts', c, bevel=0.005, segs=2, parent=root)

    # ---- the die
    ds = (1.16, 1.42, 0.06)
    mb = MB()
    mb.box(ds, (0, 0, ds[2] / 2), m_die)
    die_obj = mb.obj(name + '_die', c, bevel=0.004, segs=2, parent=root, loc=(0, py, zi))
    die = empty(name + '_die_top', c, (0, py, zi + ds[2]), parent=root)

    # ---- the heat spreader (lid)
    mb = MB()
    mb.rbox((2.62, 2.62, 0.05), (0, 0, 0.025), m_al, 0.09)
    slab(mb, [(2.2, 2.2, 0.14, 0.05, m_al), (2.2, 2.2, 0.14, 0.15, m_al), (2.14, 2.14, 0.11, 0.18, m_al)], segs=8)
    mb.prism([(0, 0), (0.16, 0), (0, 0.16)], 0.002, (-0.98, -0.98, 0.181), m_dark, rot=(PI / 2, 0, 0))
    sharpen(mb, 28)
    lid_z = zs + 0.055
    lid = mb.obj(name + '_lid', c, bevel=0.008, segs=3, parent=root, loc=(0, py, lid_z), angle=28)
    conn = empty(name + '_connector', c, (0, -BL / 2 + 0.34, zt), parent=root)
    pkg = empty(name + '_package', c, (0, py, zt), parent=root)
    return Prop(root=root, board=board, parts=parts, lid=lid, lid_z=lid_z, die=die, die_obj=die_obj, die_size=ds,
                mem=mem, connector=conn, package=pkg, size=(BW, BL, BT))


# ================================================================ server rack

def _rack_meshes(c):
    """Build the rack's shared meshes once per scene: ('ai_rack_body', led boxes list)."""
    Wd, Dp, Ht = 2.0, 2.4, 6.5
    white = _shared('ai_rack_white', lambda nm: satin(nm, (0.78, 0.78, 0.775, 1)))
    panel = _shared('ai_rack_panel', lambda nm: satin(nm, (0.70, 0.71, 0.72, 1), rough=0.5))
    plinth = _shared('ai_rack_plinth', lambda nm: satin(nm, (0.42, 0.43, 0.45, 1), rough=0.5))
    void = _shared('ai_rack_void', lambda nm: pbr(nm, (0.05, 0.052, 0.06, 1), rough=0.7))
    perf = _shared('ai_rack_perf', lambda nm: perforated(nm, 0.052, (0.74, 0.745, 0.75, 1)))
    alu = _shared('ai_rack_alu', lambda nm: aluminium(nm, axis=(0, 0, 1)))
    yf = -Dp / 2
    mb = MB()
    mb.box((Wd - 0.1, Dp - 0.1, 0.2), (0, 0, 0.1), plinth)
    for sx in (-1, 1):
        mb.box((0.075, Dp, Ht - 0.2 - 0.16), (sx * (Wd / 2 - 0.0375), 0, 0.2 + (Ht - 0.36) / 2), white)
    mb.box((Wd, Dp, 0.16), (0, 0, Ht - 0.08), white)
    mb.box((Wd - 0.15, 0.05, Ht - 0.36), (0, Dp / 2 - 0.025, 0.2 + (Ht - 0.36) / 2), panel)
    mb.box((Wd - 0.16, Dp - 0.3, Ht - 0.4), (0, 0.12, 0.2 + (Ht - 0.4) / 2), void)
    mb.box((Wd - 0.5, Dp - 0.7, 0.012), (0, 0, Ht + 0.006), perf, rot=(0, 0, 0))
    leds, sled_pts = [], []
    n, pitch, z0, sh_ = 8, 0.757, 0.3, 0.68
    sw_ = Wd - 0.21
    for i in range(n):
        zc = z0 + i * pitch + sh_ / 2
        mb.box((sw_, 0.5, sh_), (0, yf + 0.37, zc), white)
        mb.box((sw_ - 0.62, 0.016, sh_ - 0.2), (-0.1, yf + 0.114, zc), perf)
        mb.rframe((sw_ - 0.56, sh_ - 0.14), 0.03, 0.03, 0.02, (-0.1, yf + 0.112, zc), white, rot=(PI / 2, 0, 0))
        for hx in (-sw_ / 2 + 0.075, sw_ / 2 - 0.075):
            mb.box((0.055, 0.1, sh_ - 0.24), (hx, yf + 0.075, zc), alu)
        mb.box((0.2, 0.014, 0.2), (sw_ / 2 - 0.3, yf + 0.116, zc - 0.12), panel)
        leds.append(((0.16, 0.02, 0.05), (sw_ / 2 - 0.3, yf + 0.112, zc + 0.16)))
        sled_pts.append((0, yf + 0.11, zc))
    o = mb.obj('ai_rack_tmp', c, bevel=0.012, segs=2)
    me = o.data
    me.name = 'ai_rack_body'
    bpy.data.objects.remove(o)
    return me, leds, sled_pts


def server_rack(c, loc=(0, 0, 0), rot=(0, 0, 0), glows=None, name='rack'):
    """A white data-centre rack, 2 wide x 6.5 tall x 2.4 deep, front faces -y, origin at the centre of its footprint
    on the floor. Eight horizontal sleds with perforated fronts, aluminium handles and an orange status light each.
    .root .body .leds .glows (8 Glows, bottom sled first; pass glows=another.glows to share them) .sleds (empties at
    the sled fronts). The body mesh is shared by every rack in the scene, so a hall of 40 is cheap."""
    me = bpy.data.meshes.get('ai_rack_body')
    if me is None:
        me, leds, pts = _rack_meshes(c)
        me['ai_layout'] = json.dumps({'leds': leds, 'pts': pts})
    else:
        lay = json.loads(me['ai_layout'])
        leds, pts = lay['leds'], lay['pts']
    root = _place(empty(name, c), loc, rot)
    body = bpy.data.objects.new(name + '_body', me)
    c.objects.link(body)
    body.parent = root
    bv = body.modifiers.new('Bevel', 'BEVEL')
    bv.width, bv.segments, bv.limit_method, bv.angle_limit = 0.012, 2, 'ANGLE', math.radians(38)
    wn = body.modifiers.new('WN', 'WEIGHTED_NORMAL')
    wn.keep_sharp = True
    if glows is None:
        glows = [charge('%s_led%d' % (name, i), strength=1.3, off=(0.16, 0.16, 0.17)) for i in range(len(leds))]
        for g in glows:
            g.gain.default_value = 1.0
    mb = MB()
    for i, (sz, lc) in enumerate(leds):
        mb.box(sz, lc, glows[i % len(glows)].mat)
    led = mb.obj(name + '_leds', c, bevel=0.006, segs=2, parent=root)
    sleds = [empty('%s_sled%d' % (name, i), c, p_, parent=root) for i, p_ in enumerate(pts)]
    return Prop(root=root, body=body, leds=led, glows=glows, sleds=sleds, size=(2.0, 2.4, 6.5))


# ================================================================ the fin field-effect transistor

FIN_L, FIN_H, FIN_W0, FIN_W1 = 4.7, 1.08, 0.27, 0.18     # fin length, height, width at the bottom and at the top
FIN_TOP = FIN_H - 0.07 + FIN_W1 / 2
GATE_L, GATE_W, GATE_H = 0.72, 2.1, 1.5
EPI_L, EPI_X = 0.62, 2.04                              # source/drain crystal: length, centre |x|


def _arc(cx, cz, r, a0, a1, k=6):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / k), cz + r * math.sin(a0 + (a1 - a0) * i / k)) for i in range(k + 1)]


def finfet(c, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, band=0.36, name='fet'):
    """ONE fin field-effect transistor, built the way a real one is:
      - an oxide base (the insulator everything stands on),
      - the fin: a tall thin ridge of silicon running along x, from the source (-x) to the drain (+x),
      - faceted source and drain crystals grown on the fin's two ends, each under a copper contact,
      - the gate: a white saddle that wraps over the fin on three sides (top and both flanks), separated from the
        silicon by a thin dark dielectric skin that shows as a fine line where gate meets fin,
      - a copper gate contact on top.
    Origin = centre of the oxide's top face (the fin stands on local z = 0); about 5.2 long.
    .root .base .fin .gate .dielectric .source .drain .gate_contact (objects), .m_fin .m_gate .m_source .m_drain
    (empties: on the bare fin between source and gate, gate top, contact tops), .gate_glow (Glow: an orange band
    inlaid over the saddle plus a ring on the gate contact; bake its gain 0 -> 1 when the gate gets its voltage;
    `band` = its width as a fraction of the gate length, 1 = the whole gate), .fin_top, .length."""
    root = _place(empty(name, c), loc, rot, scale)
    m_ox = pbr(name + '_oxide', (0.66, 0.71, 0.76, 1), rough=0.3, Coat_Weight=0.6, Coat_Roughness=0.1)
    m_si = silicon(name + '_silicon')
    m_epi = silicon(name + '_epi', (0.40, 0.50, 0.64, 1), rough=0.24)
    m_gate = ceramic(name + '_gate')
    m_diel = pbr(name + '_dielectric', (0.05, 0.075, 0.14, 1), rough=0.35)
    m_cu = copper(name + '_copper')
    g = charge(name + '_gate_glow', off=(0.60, 0.60, 0.59))
    g.gain.default_value = 0.0
    rz = (0, 0, PI / 2)       # prism profiles below are (y, z) cross-sections, extruded along x

    mb = MB()
    bl_, bw_, br_ = FIN_L + 0.9, GATE_W + 1.3, 0.22

    def bring(i, z):
        return (bl_ - 2 * i, bw_ - 2 * i, max(br_ - i, 0.02), z, m_ox)

    rings = [bring(0.03, -0.42), bring(0.0, -0.39), bring(0.0, -0.06)]
    rings += [bring(0.06 * (1 - math.cos(k * PI / 8)), -0.06 + 0.06 * math.sin(k * PI / 8)) for k in range(1, 5)]
    rings += [bring(0.2, 0.0), bring(0.222, -0.02), bring(0.244, 0.0)]          # a fine machined groove
    slab(mb, rings, loc=(0, 0.15, 0), segs=10)
    sharpen(mb, 25)
    base = mb.obj(name + '_base', c, bevel=0.004, segs=2, parent=root, angle=25)

    mb = MB()
    prof = [(-FIN_W0 / 2, -0.02), (FIN_W0 / 2, -0.02), (FIN_W1 / 2, FIN_H - 0.07)]
    prof += _arc(0, FIN_H - 0.07, FIN_W1 / 2, 0, PI, 8)[1:]
    mb.prism(prof, FIN_L, (0, 0, 0), m_si, rot=rz)
    fin = mb.obj(name + '_fin', c, bevel=0.012, segs=2, parent=root)

    # faceted source / drain crystals, each under a copper contact: a cap that hugs the crystal, a round via, and a
    # short rail leading away (the first wire of the chip's wiring)
    epi = [(-0.13, -0.02), (0.13, -0.02), (0.42, 0.6), (0.12, 1.2), (-0.12, 1.2), (-0.42, 0.6)]
    cap = [(-0.56, 0.74), (0.56, 0.74), (0.56, 1.22), (0.36, 1.46), (-0.36, 1.46), (-0.56, 1.22)]
    contacts = []
    for sgn, nm in ((-1, 'source'), (1, 'drain')):
        mb = MB()
        mb.prism(epi, EPI_L, (sgn * EPI_X, 0, 0), m_epi, rot=rz, smooth_=False)
        mb.prism(cap, 0.46, (sgn * EPI_X, 0, 0), m_cu, rot=rz, smooth_=False)
        mb.cyl(0.17, 0.42, (sgn * EPI_X, 0, 1.44), m_cu, segs=40)
        mb.rbox((0.4, 1.7, 0.2), (sgn * EPI_X, 0.5, 1.95), m_cu, 0.19, segs=10)
        contacts.append(mb.obj('%s_%s' % (name, nm), c, bevel=0.03, segs=3, parent=root))

    slot_w, slot_h = FIN_W0 / 2 + 0.065, FIN_H + 0.07
    mb = MB()
    mb.prism([(-slot_w, -0.01), (slot_w, -0.01), (slot_w, slot_h - 0.06)] + _arc(0, slot_h - 0.06, slot_w, 0, PI, 8)[1:],
             GATE_L + 0.13, (0, 0, 0), m_diel, rot=rz)
    diel = mb.obj(name + '_dielectric', c, bevel=0.008, segs=2, parent=root)

    def saddle(off, length, mat, mb_):
        hw, ht, rr = GATE_W / 2 + off, GATE_H + off, 0.2 + off
        pts = [(-hw, 0.0), (-slot_w + 0.004, 0.0), (-slot_w + 0.004, slot_h - 0.06)]
        pts += list(reversed(_arc(0, slot_h - 0.06, slot_w - 0.004, 0, PI, 8)))[1:]
        pts += [(slot_w - 0.004, 0.0), (hw, 0.0)]
        pts += _arc(hw - rr, ht - rr, rr, 0, PI / 2, 6)
        pts += _arc(-hw + rr, ht - rr, rr, PI / 2, PI, 6)
        mb_.prism(pts, length, (0, 0, 0), mat, rot=rz)

    mb = MB()
    saddle(0.0, GATE_L, m_gate, mb)
    if band >= 1.0:
        for f_ in mb.bm.faces:
            f_.material_index = mb._mi(g.mat)
    elif band > 0:
        saddle(0.012, GATE_L * band, g.mat, mb)
    sharpen(mb, 30)
    gate = mb.obj(name + '_gate', c, bevel=0.022, segs=3, parent=root, angle=30)
    mb = MB()
    gy = GATE_W / 2 - 0.4
    mb.cyl(0.17, 0.36, (0, gy, GATE_H - 0.02), m_cu, segs=40)
    mb.cyl(0.25, 0.06, (0, gy, GATE_H - 0.005), g.mat, segs=40)
    mb.rbox((0.4, 1.3, 0.2), (0, gy + 0.42, GATE_H + 0.43), m_cu, 0.19, segs=10)
    gc = mb.obj(name + '_gate_contact', c, bevel=0.025, segs=3, parent=root)

    ft = Prop(root=root, base=base, fin=fin, gate=gate, dielectric=diel, source=contacts[0], drain=contacts[1],
              gate_contact=gc, gate_glow=g, fin_top=FIN_TOP, length=FIN_L + 0.9, scale=scale, name=name)
    ft.m_fin = empty(name + '_m_fin', c, (-(GATE_L / 2 + EPI_X - EPI_L / 2) / 2, 0, FIN_TOP), parent=root)
    ft.m_gate = empty(name + '_m_gate', c, (0, 0, GATE_H), parent=root)
    ft.m_source = empty(name + '_m_source', c, (-EPI_X, 0, 2.05), parent=root)
    ft.m_drain = empty(name + '_m_drain', c, (EPI_X, 0, 2.05), parent=root)
    return ft


def electrons(ft, c, f0, f1, on_fn, n=30, speed=0.028, radius=0.095, seed=3, fade=6, glow=None):
    """Electrons crossing the transistor `ft`: small orange glowing spheres that run along the surface of the fin
    (its top and both flanks, where the channel really forms) from under the source contact, through the gate, into
    the drain contact, for as long as on_fn(frame) is true. When it turns true the stream pours in from the source
    side and its front runs to the drain (about 1 / speed frames); when it turns false they coast to a stop and
    shrink away within `fade` frames. `speed` = fraction of the fin crossed per frame. Baked on every frame f0..f1, so motion blur works. Returns Prop(.objs, .glow)."""
    rnd = random.Random(seed)
    g = glow or charge(ft.name + '_electron', strength=1.3)
    mb = MB()
    mb.sphere(radius, (0, 0, 0), g.mat, sub=3)
    proto = mb.obj(ft.name + '_e0', c, bevel=0, parent=ft.root, wn=False)
    me = proto.data
    lanes = [(0.0, FIN_TOP + radius * 0.45)]
    for z in (0.26, 0.54, 0.82):
        hw = FIN_W0 / 2 + (FIN_W1 - FIN_W0) / 2 * z / FIN_H
        lanes.append((-(hw + radius * 0.5), z))
        lanes.append((hw + radius * 0.5, z + 0.1))
    frames = list(range(f0 - 1, f1 + 2))
    act, trav, since, acc = {}, {}, {}, 0.0
    run = 1.0 if on_fn(frames[0] - fade) else 0.0        # already flowing before the range: the fin starts full
    for f in frames:
        a = sum(1.0 for k in range(f - fade + 1, f + 1) if on_fn(k)) / fade
        act[f] = smooth(a)
        acc += speed * act[f]
        trav[f] = acc
        run = 0.0 if a == 0.0 else run + speed * act[f]  # how far the stream has advanced since it was let in
        since[f] = run
    x0, x1 = -(EPI_X - 0.05), EPI_X - 0.05
    objs = []
    for i in range(n):
        o = proto if i == 0 else bpy.data.objects.new('%s_e%d' % (ft.name, i), me)
        if i:
            c.objects.link(o)
            o.parent = ft.root
        ly, lz = lanes[i % len(lanes)] if i < len(lanes) else rnd.choice(lanes)
        ph, wob, wf = (i + rnd.random() * 0.7) / n, rnd.uniform(0.01, 0.03), rnd.uniform(0.5, 1.1)
        sz = rnd.uniform(0.85, 1.12)

        def s_at(f, ph=ph):
            return (ph + trav[f]) % 1.0

        for f in frames[1:-1]:
            s = s_at(f)
            wrapped = s_at(f - 1) > s + 1e-9 or s_at(f + 1) < s - 1e-9
            o.location = (lerp(x0, x1, s), ly + wob * math.sin(f * wf + i), lz + wob * math.cos(f * wf * 0.8 + 2 * i))
            front = smooth((since[f] - s) / 0.04 + 0.5)       # only electrons let in since the gate opened
            v = 0.0 if wrapped else sz * act[f] * front * min(1.0, smooth(s / 0.03), smooth((1 - s) / 0.03))
            o.scale = (v, v, v)
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('scale', frame=f)
        objs.append(o)
    return Prop(objs=objs, glow=g)


# ================================================================ a field of transistors

def _box_mesh(name, centres, sizes, mat_index, materials):
    """One mesh of many axis-aligned boxes (numpy arrays: N x 3 centres, N x 3 sizes, N material indices)."""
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


class FinField(Prop):
    def cell(self, ix, iy):
        """World point on top of the gate of cell (ix, iy)."""
        bpy.context.view_layer.update()
        return self.root.matrix_world @ Vector(self.local(ix, iy))

    def local(self, ix, iy):
        px, py = self.pitch
        return ((ix - (self.nx - 1) / 2) * px, (iy - (self.ny - 1) / 2) * py, self.gate_top)

    def twinkle(self, f0, f1, seed=1, duty=0.35, period=(8, 26), fade=3):
        """Bake a random shimmer of switching over the lit groups (see twinkle())."""
        twinkle(self.glows, f0, f1, seed=seed, duty=duty, period=period, fade=fade)


def fin_field(c, nx=60, ny=90, loc=(0, 0, 0), rot=(0, 0, 0), lit=0.14, groups=10, seed=7, pitch=(1.0, 0.62),
              name='field'):
    """A wide regular field of transistors for the "billions of them" shots: ny long silicon fins running along x,
    and on every fin nx cells, each a white gate saddle with a copper contact on either side. One merged mesh
    (nx * ny transistors; the default is 5,400), simplified to boxes, which is right at this distance.
    A share `lit` of the gates is spread over `groups` Glows (.glows); each Glow lights its random subset, so
    baking their gains (or .twinkle(f0, f1)) makes a scatter of switches flash orange. Gains start at 0.
    Origin = the centre of the field, on the oxide (fins stand on local z = 0).
    .root .obj .glows .size (x, y) .pitch (px, py) .nx .ny .gate_top, .cell(ix, iy) -> world point, .local(ix, iy)."""
    import numpy as np
    rnd = np.random.default_rng(seed)
    px, py = pitch
    root = _place(empty(name, c), loc, rot)
    m_ox = pbr(name + '_oxide', (0.62, 0.68, 0.76, 1), rough=0.4)
    m_si = silicon(name + '_silicon', (0.36, 0.46, 0.60, 1))
    m_cu = copper(name + '_copper')
    plain = Glow(name + '_gate', strength=1.1, off=(0.80, 0.795, 0.78), rough=0.3, halo=False)
    plain.gain.default_value = 0.0
    glows = [Glow('%s_gate_g%d' % (name, i), strength=1.1, off=(0.80, 0.795, 0.78), rough=0.3) for i in range(groups)]
    for g in glows:
        g.gain.default_value = 0.0
    xs = (np.arange(nx) - (nx - 1) / 2) * px
    ys = (np.arange(ny) - (ny - 1) / 2) * py
    Lx, Ly = nx * px, ny * py
    fh, fw, gh = 0.30, 0.12, 0.42
    cs, ss, mi = [], [], []
    cs.append([[0, 0, -0.16]])
    ss.append([[Lx + 1.2, Ly + 1.2, 0.3]])
    mi.append([0])
    cs.append(np.stack([np.zeros(ny), ys, np.full(ny, fh / 2 - 0.01)], axis=1))
    ss.append(np.tile([Lx, fw, fh], (ny, 1)))
    mi.append(np.full(ny, 1))
    gx, gy = np.meshgrid(xs, ys, indexing='ij')
    ng_ = nx * ny
    cs.append(np.stack([gx.ravel(), gy.ravel(), np.full(ng_, gh / 2 - 0.01)], axis=1))
    ss.append(np.tile([0.26, 0.40, gh], (ng_, 1)))
    gi = np.full(ng_, 3)
    pick = rnd.random(ng_) < lit
    gi[pick] = 4 + rnd.integers(0, groups, int(pick.sum()))
    mi.append(gi)
    cxs = (np.arange(nx + 1) - nx / 2) * px
    kx, ky = np.meshgrid(cxs, ys, indexing='ij')
    nk = kx.size
    cs.append(np.stack([kx.ravel(), ky.ravel(), np.full(nk, 0.17)], axis=1))
    ss.append(np.tile([0.17, 0.17, 0.36], (nk, 1)))
    mi.append(np.full(nk, 2))
    me = _box_mesh(name, np.concatenate(cs), np.concatenate(ss), np.concatenate(mi),
                   [m_ox, m_si, m_cu, plain.mat] + [g.mat for g in glows])
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    o.parent = root
    return FinField(root=root, obj=o, glows=glows, size=(Lx, Ly), pitch=(px, py), nx=nx, ny=ny, gate_top=gh)


# ================================================================ framing check

def screen_box(sc, cam, objs):
    """Where things land in the 1080 x 1920 picture: (x0, y0, x1, y1) in pixels (y from the top) of the bounding
    boxes of `objs` (objects, or Props with .root: then every mesh/text child counts) seen through `cam` at the
    current frame. Use it to keep a subject inside x 40..1040, y 330..1300."""
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    todo = []
    for o in objs:
        o = getattr(o, 'root', o)
        todo.append(o)
        todo += list(o.children_recursive)
    xs, ys = [], []
    for o in todo:
        if o.type not in ('MESH', 'FONT', 'CURVE'):
            continue
        for corner in o.bound_box:
            p = world_to_camera_view(sc, cam, o.matrix_world @ Vector(corner))
            xs.append(p.x * W)
            ys.append((1 - p.y) * H)
    return (round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))) if xs else None
