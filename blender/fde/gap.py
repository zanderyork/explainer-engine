"""Shot `gap` (scene Gap.tsx), 134 frames, line 7 of the script (25.20 s to 29.68 s), START 756.

L7 "Between them was a gap. That's where projects went to die."

We start in front of the two mesas, looking along the canyon between them: engineers on the left lip and
consultants on the right are nudging their projects over the edge (crates, a half-built machine, blueprints, slide
pages). On "gap" the camera tips over and falls with them between the cliff walls. On "projects" it reaches the
floor: a graveyard of broken crates and half-built machines in blue haze. On "die" one last crate lands with a puff
of dust, its status light turns from green to red and goes out.

Run:  blender -b -P gap.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
import fde_lib as L  # noqa: E402
import gap_lib as G  # noqa: E402
from fde_lib import (PI, Vector, bake, bake_glow, clamp, ease, ease_in, ease_out, flare, lerp, ramp,  # noqa: E402
                     smooth, spline)

N = 134
# Local frame of each word: round(t * 30) - 756, from words.json.
BETWEEN = 0    # "Between"  25.20  projects are being pushed over both rims
GAP = 34       # "gap."     26.32  the camera tips over the edge
THATS = 55     # "That's"   27.04  falling between the walls
PROJECTS = 79  # "projects" 27.84  the floor: the graveyard
DIE = 103      # "die."     28.64  the last crate lands, its light goes red and out

sh = L.Shot('gap', N)
W = L.GapWorld()
D = G.dress(W)
rig = L.lighting(W.c, target=(0, 0, -0.3), size=11, key=1.2, rim=1.2, fill=1.6)
G.blink_leds(D, -1, N)
m = G.mats()
FLOOR = W.ground_z - W.depth + 0.04   # top of the dusty floor we add over the library's black void
LIP = W.span / 2                      # |x| of the cliff edges
GRAV, SLIDE = 0.012, 9

# ------------------------------------------------------------------ the canyon floor
bm = bmesh.new()
nx, ny = 14, 150
grid = [[bm.verts.new((lerp(-1.7, 1.7, i / nx), lerp(-9, 28, j / ny),
                       FLOOR + 0.07 * L._fbm(i * 0.9, j * 0.55, 0.3, 4) + 0.05 * abs(lerp(-1, 1, i / nx)) ** 2))
         for j in range(ny + 1)] for i in range(nx + 1)]
for i in range(nx):
    for j in range(ny):
        f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
        f.smooth = True
dust = L.pbr('gap_dust', L.col('#3A3F4D'), rough=0.95, bump=0.6, bump_scale=14.0, bump_dist=0.02, Specular_IOR_Level=0.2)
L._mesh_obj('canyon_dust_floor', W.c, bm, [dust])

# ------------------------------------------------------------------ things that fall
rnd = random.Random(7)
fallers = []


def fall_time(dz, vt):
    tv, dv = vt / GRAV, vt * vt / (2 * GRAV)
    return math.sqrt(2 * dz / GRAV) if dz <= dv else tv + (dz - dv) / vt


def fallen(tau, vt):
    tv = vt / GRAV
    return 0.5 * GRAV * tau * tau if tau <= tv else vt * vt / (2 * GRAV) + vt * (tau - tv)


def drop(o, side, y0, push, land, rest_h, vt=0.26, rim_h=None, flutter=0.0, yaw=0.0, rest_rot=None, start=None,
         spin=None):
    """Animate object `o`: resting on the rim of `side` (-1 left, +1 right), pushed at frame `push`, sliding over
    the lip, falling and tumbling to `land` (x, y) on the canyon floor. `start` = (point, frame) puts it already
    in the air instead. Returns the landing frame."""
    rim_h = rest_h if rim_h is None else rim_h
    R = Vector((side * (LIP + 0.42), y0, rim_h))
    E = Vector((side * (LIP - 0.18), y0, rim_h))
    t1 = push + SLIDE
    if start is not None:
        E, t1 = Vector(start[0]), start[1]
    end_z = FLOOR + rest_h
    T = fall_time(E.z - end_z, vt)
    t2 = t1 + T
    spin = spin or (rnd.uniform(-0.09, 0.09), -side * rnd.uniform(0.05, 0.11), rnd.uniform(-0.07, 0.07))
    rest_rot = rest_rot or (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.25, 0.25), rnd.uniform(0, 6.28))
    ph = rnd.uniform(0, 6.28)

    def loc(f):
        if f <= push and start is None:
            return tuple(R)
        if f <= t1 and start is None:
            return tuple(R.lerp(E, ease_in(f, push, t1, 2)))
        tau = max(0.0, f - t1)
        if tau >= T:
            b = tau - T
            return (land[0], land[1], end_z + 0.07 * abs(math.sin(b * 0.5)) * math.exp(-b / 4.0) * (0 if flutter else 1))
        u = tau / T
        k = 1 - (1 - min(1.0, tau / 26.0)) ** 2.2
        x = lerp(E.x, land[0], k) + flutter * math.sin(tau * 0.19 + ph) * (1 - u) * 0.9
        y = lerp(E.y, land[1], smooth(u)) + flutter * 0.6 * math.cos(tau * 0.13 + ph) * (1 - u)
        return (x, y, E.z - fallen(tau, vt))

    def rot(f):
        if f <= push and start is None:
            return (0.0, 0.0, yaw)
        tau = max(0.0, f - t1)
        tip = -side * 0.5 * (ease_in(f, push + 3, t1, 2) if start is None else 1.0)
        fr = (spin[0] * tau, tip + spin[1] * tau, yaw + spin[2] * tau)
        if flutter:
            fr = (0.9 * math.sin(tau * 0.23 + ph), tip * 0.3 + 0.8 * math.sin(tau * 0.17 + ph * 2), yaw + spin[2] * tau)
        if tau >= T - 7:
            v = smooth(clamp((tau - (T - 7)) / 7.0))
            a = (spin[0] * (T - 7), tip + spin[1] * (T - 7), yaw + spin[2] * (T - 7)) if not flutter else fr
            return tuple(lerp(a[i], rest_rot[i], v) for i in range(3))
        return fr
    bake(o, 'location', loc, -1, N)
    bake(o, 'rotation_euler', rot, -1, N)
    fallers.append((o, t2, land))
    return t2


def status(o, land_f, dead_after=14):
    """Green and blinking while it falls; red on landing, then out."""
    g = G.glow_of(o)
    if g is None:
        return
    L.bake_glow(g, -1, N,
                gain=lambda f: (0.75 + 0.25 * (1 if math.sin(f * 0.9) > 0 else 0.5)) if f < land_f + 2 else
                1.5 * (1 - ease(f, land_f + 4, land_f + dead_after)) * (0.3 if 0 < (f - land_f - 7) < 3 else 1.0),
                tint=lambda f: 1.0 if f >= land_f + 2 else 0.0)


# left rim: the engineers' projects
c1 = G.crate(W.c, size=0.44, name='crate_a', seed=1, stand=False)
status(c1, drop(c1, -1, -1.35, 9, (-0.66, -0.75), 0.44 * 0.4, vt=0.25, yaw=0.2))
mm = G.mini_machine(W.c, s=0.9, name='machine_a', seed=2)
drop(mm, -1, 0.25, 18, (0.42, 1.75), 0.24, vt=0.27, rim_h=0.25, rest_rot=(1.2, 0.3, 0.8))
c2 = G.crate(W.c, size=0.4, name='crate_b', seed=3, stand=False)
status(c2, drop(c2, -1, 1.7, 26, (-0.38, 3.1), 0.4 * 0.4, vt=0.26, yaw=-0.3))
b1 = G.blueprint(W.c, name='bp_a')
drop(b1, -1, -0.55, 14, (0.5, -0.55), 0.04, vt=0.24, rim_h=0.04, yaw=1.2, rest_rot=(0, 0, 0.7))
# right rim: the consultants' projects
c3 = G.crate(W.c, size=0.42, name='crate_c', seed=5, stand=False)
status(c3, drop(c3, 1, 2.5, 21, (0.5, 2.6), 0.42 * 0.4, vt=0.25, yaw=0.4))
b2 = G.blueprint(W.c, name='bp_b', length=0.46)
drop(b2, 1, 0.0, 12, (-0.5, 0.15), 0.04, vt=0.23, rim_h=0.04, yaw=1.9, rest_rot=(0, 0, 2.2))
b3 = G.blueprint(W.c, name='bp_c', length=0.52)
drop(b3, 1, -1.75, 17, (0.3, -1.6), 0.04, vt=0.25, rim_h=0.04, yaw=1.4, rest_rot=(0, 0, -0.4))
for i in range(7):  # slide pages off the right rim, two little piles
    pile = i % 2
    pg = G.page(W.c, name='page_%d' % i, kind=i % 2, curl=0.4 + 0.1 * i)
    drop(pg, 1, (-2.3, 2.0)[pile] + rnd.uniform(-0.08, 0.08), 7 + pile * 15 + i * 2,
         (rnd.uniform(-0.55, 0.55), rnd.uniform(1.1, 4.4)), 0.012, vt=rnd.uniform(0.11, 0.15),
         rim_h=0.012 + 0.008 * (i // 2), flutter=rnd.uniform(0.18, 0.3), yaw=rnd.uniform(-0.4, 0.4),
         rest_rot=(0, 0, rnd.uniform(0, 6.28)))
for i in range(9):  # pages that were already on their way down
    pg = G.page(W.c, name='page_air_%d' % i, kind=i % 2, curl=0.6)
    z0 = rnd.uniform(-10.2, -1.5)
    drop(pg, rnd.choice((-1, 1)), 0, 0, (rnd.uniform(-0.6, 0.6), rnd.uniform(1.2, 5.0)), 0.012,
         vt=rnd.uniform(0.07, 0.1), flutter=rnd.uniform(0.15, 0.28), rest_rot=(0, 0, rnd.uniform(0, 6.28)),
         start=((rnd.uniform(-0.5, 0.5), rnd.uniform(0.9, 4.2), z0), rnd.randint(-30, 20)))

# the last one
HERO_SPOT = (0.04, 0.3)
hero = G.crate(W.c, size=0.5, name='last_crate', seed=9, stand=False)
h_fall = fall_time(0.2 - (FLOOR + 0.2), 0.3)
h_push = int(round(DIE - h_fall - SLIDE))
h_land = drop(hero, -1, 0.98, h_push, HERO_SPOT, 0.2, vt=0.3, yaw=0.15, rest_rot=(0.0, 0.0, 0.42),
              spin=(0.05, 0.085, 0.03))
hg = G.glow_of(hero)


def hero_gain(f):
    if f < DIE + 3:
        return 0.8 + 0.3 * (1 if math.sin(f * 0.9) > 0 else 0.4)   # green, blinking
    if f < DIE + 9:
        return 1.9                                                   # red
    if f < DIE + 12:
        return 0.25
    return 1.5 * (1 - ease(f, DIE + 15, DIE + 24))                   # one more weak blink, then out


L.bake_glow(hg, -1, N, gain=hero_gain, tint=lambda f: 1.0 if f >= DIE + 3 else 0.0)
status_light = L.light('status_glow', 'POINT', W.c, (0.12, -0.3, 0.07), 0.0, L.GREEN, size=0.03, parent=hero,
                       shadow=False)
bake(status_light.data, 'energy', lambda f: 0.5 * hero_gain(f), -1, N)
bake(status_light.data, 'color', lambda f: tuple(L.RED[:3]) if f >= DIE + 3 else tuple(L.GREEN[:3]), -1, N)
G.Puff(W.c, (HERO_SPOT[0], HERO_SPOT[1], FLOOR), DIE, n=14, r=0.78, dur=30, size=0.17, seed=2)
for o, t2, land in fallers:  # smaller puffs under the other heavy landings
    if o.name.startswith(('crate', 'machine')) and t2 < N - 6:
        G.Puff(W.c, (land[0], land[1], FLOOR), int(round(t2)), n=7, r=0.35, dur=20, size=0.08, seed=int(t2),
               name='puff_' + o.name)

# ------------------------------------------------------------------ the graveyard
gy = L.coll('graveyard')
rg = random.Random(21)
taken = [(HERO_SPOT[0], HERO_SPOT[1], 0.62)] + [(l[0], l[1], 0.34) for o, t2, l in fallers if not o.name.startswith('page')]


def free_spot(y0, y1, r, xmax=0.62):
    for _ in range(60):
        x, y = rg.uniform(-xmax, xmax), rg.uniform(y0, y1)
        if all(math.hypot(x - a, y - b) > r + c for a, b, c in taken):
            taken.append((x, y, r))
            return x, y
    return None


dead = []
for i in range(13):
    sp = free_spot(-2.0 + i * 0.8, 0.2 + i * 1.5, 0.27)
    if not sp:
        continue
    s = rg.uniform(0.34, 0.5)
    o = G.crate(gy, loc=(sp[0], sp[1], FLOOR + s * rg.uniform(0.2, 0.36)), size=s, lid=rg.random() < 0.5,
                broken=rg.choice((1, 2, 2, 3)), light=(i % 4 == 1), light_color=L.RED, seed=40 + i, stand=False,
                rot=(rg.uniform(-0.5, 0.5), rg.uniform(-0.45, 0.45), rg.uniform(0, 6.28)), name='dead_crate_%d' % i)
    if G.glow_of(o):
        dead.append(G.glow_of(o))
for i in range(5):
    sp = free_spot(-1.5 + i * 1.6, 1.5 + i * 2.2, 0.3)
    if sp:
        G.mini_machine(gy, loc=(sp[0], sp[1], FLOOR + 0.16), s=rg.uniform(0.8, 1.1), seed=60 + i, name='dead_machine_%d' % i,
                       rot=(rg.choice((-1.35, 1.3, 0.35)), rg.uniform(-0.3, 0.3), rg.uniform(0, 6.28)))
for i in range(9):
    x, y = rg.uniform(-0.65, 0.65), rg.uniform(-2.2, 9.0)
    G.blueprint(gy, loc=(x, y, FLOOR + 0.045), rot=(0, rg.uniform(-0.1, 0.1), rg.uniform(0, 6.28)),
                length=rg.uniform(0.36, 0.55), name='dead_bp_%d' % i)
for i in range(16):
    x, y = rg.uniform(-0.7, 0.7), rg.uniform(-2.4, 8.0)
    if math.hypot(x - HERO_SPOT[0], y - HERO_SPOT[1]) < 0.4:
        continue
    G.page(gy, loc=(x, y, FLOOR + 0.02 + 0.004 * i), rot=(rg.uniform(-0.1, 0.1), rg.uniform(-0.1, 0.1), rg.uniform(0, 6.28)),
           kind=i % 2, curl=rg.uniform(0.3, 1.0), name='dead_page_%d' % i)
mb = L.MB()
for i in range(10):  # loose gears and planks
    x, y = rg.uniform(-0.7, 0.7), rg.uniform(-2.2, 8.0)
    if math.hypot(x - HERO_SPOT[0], y - HERO_SPOT[1]) < 0.5:
        continue
    if i % 2:
        G.gear(mb, rg.uniform(0.09, 0.16), 0.035, (x, y, FLOOR + 0.03), m.brass if i % 4 == 1 else m.iron, m.steel,
               rot=(PI / 2 + rg.uniform(-0.2, 0.2), 0, rg.uniform(0, 3)), teeth=rg.choice((8, 10, 12)))
    else:
        mb.box((rg.uniform(0.3, 0.5), 0.07, 0.03), (x, y, FLOOR + 0.03), m.pale,
               rot=(rg.uniform(-0.1, 0.1), rg.uniform(-0.15, 0.15), rg.uniform(0, 3)))
mb.obj('dead_bits', gy, bevel=0.005)
for i, g in enumerate(dead):  # a couple of dying red lights in the dark
    L.bake_glow(g, -1, N, gain=lambda f, i=i: 0.5 * (0.55 + 0.45 * math.sin(f * 0.21 + i * 2.1)) *
                (1.0 if math.sin(f * 1.3 + i) > -0.8 else 0.2))

# dust drifting in the light
mo, mg = G.motes(gy, (-0.8, 0.8, -3.4, 5.5, FLOOR + 0.05, FLOOR + 2.4), count=60, r=(0.004, 0.009), seed=3, strength=1.3)
bake(mo, 'location', lambda f: (0.06 * math.sin(f * 0.035), 0.0035 * f, 0.0022 * f), -1, N)
mo2, _ = G.motes(gy, (-0.8, 0.8, -3.0, 4.0, FLOOR + 0.05, FLOOR + 1.8), count=34, r=(0.004, 0.008), seed=8, name='motes_b', strength=0.9)
bake(mo2, 'location', lambda f: (-0.05 * math.sin(f * 0.03 + 1), -0.002 * f, 0.003 * f), -1, N)

# ------------------------------------------------------------------ the pawns at the rims
def pusher(kind, x, y, t, side, briefcase=False, z=0.0, step=0.26):
    p = L.pawn(kind, W.c, loc=(x, y, z), briefcase=briefcase)
    a, b = Vector((x, y, z)), Vector((x - side * step, y, z))
    if step:
        L.hop(p, [a, b], t - 6, t + 2, hops=1, height=0.13, lean=0.2)
    L.tilt(p, t + 5, N + 30, angle=0.2, toward=(-side, 0), ramp_frames=10)  # looking down after it
    return p


pusher('engineer', -LIP - 1.12, -1.35, 9, -1)
pusher('engineer', -LIP - 1.1, 0.26, 18, -1)
pusher('engineer', -LIP - 1.12, 1.72, 26, -1)
pusher('engineer', -LIP - 1.16, 0.98, h_push, -1)
pusher('consultant', LIP + 1.12, -2.1, 11, 1, True)
pusher('consultant', D.door.x + 0.2, 0.0, 12, 1, z=D.floor_z, step=0.0)   # in the tower's doorway
pusher('consultant', LIP + 1.12, 2.5, 21, 1, True)

# ------------------------------------------------------------------ light in the canyon
# One cold shaft from far above falls on the spot where the last crate will land; everything else is nearly dark.
shaft = G.searchlight(W.c, 'shaft', (0.25, 0.9, 3.0), 30000.0, L.col('#C9DAFF'), cone=6.5, blend=0.6, volume=0.5)
G.bake_search(shaft, lambda f: Vector((HERO_SPOT[0], HERO_SPOT[1], FLOOR)), 0, N - 1)
for i, (x, y, z, e) in enumerate(((0.5, -1.4, 1.5, 9.0), (-0.45, 2.6, 1.2, 12.0), (0.3, 6.0, 1.6, 16.0))):
    L.light('floor_glow_%d' % i, 'POINT', gy, (x, y, FLOOR + z), e, L.col('#5C8FFF'), size=0.5, shadow=False)
back = L.light('floor_back', 'AREA', gy, (0.2, 6.5, FLOOR + 1.3), 110.0, L.BLUE, size=1.2, target=(0, 0.5, FLOOR + 0.3),
               shadow=True)
cam_fill = L.light('cam_fill', 'AREA', gy, (-0.5, -4.2, FLOOR + 2.3), 26.0, L.col('#AFC6FF'), size=1.6,
                   target=(0, 0.3, FLOOR + 0.1), shadow=False)
# the canyon's blue haze thins out near the bottom, or we would be looking at a wall of fog
down = lambda f: ease(f, GAP + 6, THATS + 12)  # noqa: E731
bake(W.haze_density, 'default_value', lambda f: lerp(0.1, 0.022, down(f)), -1, N)
hz = W.haze.data.materials[0].node_tree
em = next(lk.from_node for lk in hz.links if lk.to_socket.name == 'Emission Strength')
bake(em.inputs[1], 'default_value', lambda f: lerp(0.012, 0.0022, down(f)), -1, N)
bake(W.deep.data, 'energy', lambda f: lerp(750.0, 260.0, down(f)), -1, N)

# ------------------------------------------------------------------ camera: hover, tip over, fall, arrive
cam = L.camera('cam', W.c)
P = spline([(0, (0.12, -11.6, 2.0)), (GAP, (0.08, -8.9, 1.8)), (50, (0.0, -6.6, 0.1)), (64, (0.0, -4.9, -5.6)),
            (73, (0.0, -3.95, FLOOR + 2.9)), (PROJECTS, (0.0, -3.6, FLOOR + 2.05)), (90, (0.0, -3.15, FLOOR + 1.7)),
            (DIE, (0.0, -2.7, FLOOR + 1.52)), (N - 1, (0.0, -2.15, FLOOR + 1.38))])
Q = spline([(0, (0.0, -1.0, 0.2)), (GAP, (0.0, -1.4, -0.5)), (50, (0.0, -2.4, -6.0)), (64, (0.0, -1.9, FLOOR + 0.4)),
            (73, (0.0, -0.6, FLOOR + 0.4)), (PROJECTS, (0.0, 0.2, FLOOR + 0.4)), (90, (0.01, 0.3, FLOOR + 0.34)),
            (DIE, (0.02, 0.3, FLOOR + 0.3)), (N - 1, (0.03, 0.3, FLOOR + 0.28))])


def cam_fn(f):
    pos, look = Vector(P(f)), Vector(Q(f))
    falling = ease(f, GAP, 50) * (1 - ease(f, 68, PROJECTS + 6))
    focus = lerp(9.5, lerp(4.5, (Vector((HERO_SPOT[0], HERO_SPOT[1], FLOOR + 0.2)) - pos).length, ease(f, 62, PROJECTS)),
                 ease(f, GAP - 4, 52))
    return dict(pos=pos, look=look, lens=lerp(lerp(30, 27, ease(f, GAP, PROJECTS)), 36, ease(f, PROJECTS, N + 10)),
                fstop=lerp(8.0, 6.3, ease(f, GAP, PROJECTS)),
                focus=focus, rise=lerp(120, -50, ease(f, GAP + 6, PROJECTS)), roll=0.05 * math.sin(f * 0.16) * falling)


L.bake_cam(cam, cam_fn, 0, N - 1)
# a small lamp falls with the lens, so what we pass on the way down is lit for a moment
lamp = L.light('fall_lamp', 'POINT', W.c, (0, 0, 0), 0.0, L.col('#BFD0FF'), size=0.4, shadow=False)
lamp.data.volume_factor = 0.0
bake(lamp, 'location', lambda f: tuple(Vector(P(f)) + Vector((0.0, 0.5, -0.4))), -1, N)
bake(lamp.data, 'energy', lambda f: 70.0 * ease(f, GAP + 6, GAP + 18) * (1 - ease(f, PROJECTS - 8, PROJECTS + 6)), -1, N)
sh.segment(0, N - 1, cam, [W.c, gy])
sh.marker('crate', hero)
G.finish(sh, mist=(15.0, 30.0))
sh.render()
print('SEC_PER_FRAME %s' % sh.sec_per_frame)
