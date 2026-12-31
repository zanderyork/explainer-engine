"""Shot `vector` (scene Vector.tsx), 190 frames, line 6 of the script, START 698.

L6 "Each number unlocks a list of sixteen thousand more. That list is what the piece means."

Opens exactly where `tokens` ends (two rows of ids). The " sky" tile (13180) lights and comes forward to stand on the
floor while the others drift away. On "list" a roll of number cells drops behind it and unrolls into a ribbon that
runs off into the distance in one long S; the camera swoops along it (counter 0 to 16,384, overlay). On "That list"
we cut high and wide: all six tiles, each with its own list, and crane down to the head of the " sky" ribbon, where
on "means" the tile tumbles back to its word. `weights` starts from this last frame.

Run:  blender -b -P vector.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import num_lib as N  # noqa: E402
from ai_lib import PI, Vector, bake_xform, clamp, ease, ease_in, ease_out, flare, lerp, ramp, smooth, spline, vlerp  # noqa: E402

FR = 190
# Local frame of each word: round(t * 30) - 698 (words.json).
EACH = 0
NUMBER = 10     # "number"   the sky tile lights and comes forward
UNLOCKS = 22    # "unlocks"  it lands
LIST = 36       # "list"     the roll drops and the ribbon unrolls
SIXTEEN = 51    # "sixteen"  counter (overlay)
MORE = 87       # "more."
THAT = 111      # "That"     cut: all six lists, from above
LIST2 = 118
MEANS = 156     # "means."   the tile is back on its word
CUT = THAT

sh = L.Shot('vector', FR)
c = L.coll('set')            # everything both cameras see
c1 = L.coll('drift')         # the other five tiles drifting away (first camera)
c2 = L.coll('lanes')         # the other five tiles with their own ribbons (second camera)
L.backdrop(c)
L.lighting(c, target=(0, 12, 1.0), size=16)

S = N.SKY
ZB = 2.75
grid = N.grid_xz(z0=ZB)
HEAD = Vector((N.LANE_X[S], 0.0, N.TILE_Z))


def bob(f, i):
    return 0.035 * math.sin((f + 156) * 0.07 + i * 1.3)


# ---- the hero tile: from its place in the grid down to the head of its lane
sky = N.token_tile(c, S)
FLIP_BACK = MEANS - 9


def sky_loc(f):
    g = ease(f, 5, 31)
    p = vlerp((grid[S][0], 0, grid[S][1] + bob(f, S)), HEAD, g)
    p.y -= 2.2 * math.sin(g * PI)                       # it swings out toward the camera on the way
    p.z += 0.10 * math.exp(-max(0.0, f - 31) / 5.0) * math.sin((f - 31) * 0.9) * (f >= 31)   # a small settle
    h = math.sin(ramp(f, FLIP_BACK, FLIP_BACK + 10) * PI)
    return (p.x, p.y - 0.45 * h, p.z + 0.14 * h)


bake_xform(sky.root, -1, FR, loc=sky_loc, rot=lambda f: (PI * (1 + ease(f, FLIP_BACK, FLIP_BACK + 10)), 0, 0))
def residue(f, i):
    """What is left of the glow each tile got when it flipped at the end of `tokens`."""
    return flare(f + 156, 131 + 3 * i + 3, 3, 9)


sky.bake_active(lambda f: max(residue(f, S), 0.9 * ease(f, 2, 9) * (1 - 0.45 * ease(f, 60, 100)),
                              flare(f, FLIP_BACK + 4, 3, 30, sustain=0.75)), -1, FR)

# ---- the other five: drifting away (camera 1), standing at their lanes with their ribbons (camera 2)
g_idle = L.charge('idle_glow', off=(0.66, 0.66, 0.65))
g_idle.gain.default_value = 0.0
for i in range(6):
    if i == S:
        continue
    t = N.token_tile(c1, i, name='drift%d' % i)
    t.bake_active(lambda f, i=i: residue(f, i), -1, 40)
    side = -1 if grid[i][0] < grid[S][0] + 2.0 and i < 3 else 1
    out = Vector(((i % 3 - 1) * 6.5 + (2.0 if i > 3 else -2.0), 15.0 + 2.0 * (i % 3), 6.5 + (2.5 if i < 3 else 0.5)))

    def dloc(f, i=i, out=out):
        g = ease_in(f, 3, 40, 2)
        return (grid[i][0] + out.x * g, out.y * g, grid[i][1] + bob(f, i) + out.z * g)

    bake_xform(t.root, -1, 60, loc=dloc, rot=lambda f, i=i: (PI, 0.25 * ease(f, 3, 40) * (1 if i % 2 else -1),
                                                              0.5 * ease(f, 3, 40) * (i % 3 - 1)))
    t2 = N.token_tile(c2, i, loc=(N.LANE_X[i], 0, N.TILE_Z), rot=(PI, 0, 0), name='lane%d' % i, glow=g_idle)
    N.ribbon(c2, i)

# ---- the list: the ribbon and the roll it unrolls from
rib = N.ribbon(c, S, first=['0.42', '-1.07', '0.88', '-0.31'])
Y_END = N.STACK_Y + 3.0
ROLL0, ROLL1 = LIST, LIST + 58


def front(f):
    return N.RIB_Y0 - 0.3 + (Y_END - N.RIB_Y0) * (0.25 * ease_out(f, ROLL0, ROLL0 + 22, 2) + 0.75 * ease(f, ROLL0 + 4, ROLL1))


N.bake_prop(rib.obj, 'front', lambda f: -1.0 if f < ROLL0 else front(f), -1, FR)
N.bake_prop(rib.obj, 'hot', lambda f: ease(f, ROLL0, ROLL0 + 4) * (1 - ease(f, ROLL1 - 12, ROLL1 + 2)), -1, FR)

R0 = 1.25
roll = N.cell_roll(c, R0)


def roll_r(f):
    return R0 * max(0.12, math.sqrt(max(0.0, 1 - (front(f) - N.RIB_Y0) / (Y_END - N.RIB_Y0))))


_ang = [0.0]
_last = [None]
_cache = {}


def roll_state(f):
    if f not in _cache:
        a = 0.0
        for k in range(ROLL0, int(f) + 1):
            a += (front(k) - front(k - 1)) / max(0.2, roll_r(k))
        _cache[f] = a
    return _cache[f]


def roll_loc(f):
    y = front(f)
    r = roll_r(f)
    return (N.ribbon_x(S, y), y + 0.05, r + N.CELL_T + N.RIB_Z)


def roll_rot(f):
    y = front(f)
    hd = math.atan2(0.1, N.ribbon_x(S, y + 0.05) - N.ribbon_x(S, y - 0.05))
    return (-roll_state(f), 0, hd - PI / 2)


bake_xform(roll, ROLL0 - 2, ROLL1 + 3, loc=roll_loc, rot=roll_rot,
           scale=lambda f: (0, 0, 0) if f < ROLL0 or f > ROLL1 + 1 else
           (ease(f, ROLL0 - 1, ROLL0 + 2),) + (roll_r(f) / R0 * ease(f, ROLL0 - 1, ROLL0 + 2),) * 2)

# ---- camera 1: out of the grid, down behind the tile, then along the ribbon
P0, K0 = Vector((5.0, -32.0, 9.6)), Vector((0.0, 0.0, ZB - 0.05))          # where `tokens` ends (lens 85, rise 150)
P1, K1 = HEAD + Vector((1.2, -13.0, 7.4)), HEAD + Vector((0.6, 5.5, -0.5))  # the hero view of the tile and its lane


def fly(f):
    """How far the camera has flown along the lane: a slow start (the numbers read), then faster and faster."""
    return 0.07 * max(0.0, f - (LIST + 30)) + 27.0 * ramp(f, MORE - 2, CUT + 5) ** 2.6


def cam1(f):
    g = ease(f, 2, 33)
    pos, look = vlerp(P0, P1, g), vlerp(K0, K1, g)
    pos.x -= 3.0 * math.sin(g * PI)
    k = ease(f, LIST + 5, LIST + 36)
    cy = P1.y + 14.6 * k + fly(f)                         # the camera's own y: over the tile, then along the lane
    pf = Vector((N.ribbon_x(S, cy + 2.5) + 0.75, cy, 2.55))
    kf = Vector((N.ribbon_x(S, cy + 11.0) + 0.1, cy + 11.0, 0.0))
    pos, look = pos.lerp(pf, k), look.lerp(kf, k)
    return dict(pos=pos, look=look, lens=lerp(85, 42, g), fstop=lerp(5.6, 4.0, g),
                focus=lerp((vlerp(K0, HEAD, g) - pos).length, 6.5, k), rise=lerp(150, 110, g) - 200 * k)


cam = L.camera('cam', c, mini=7)
L.bake_cam(cam, cam1, 0, CUT - 1)
sh.segment(0, CUT - 1, cam, [c, c1])

# ---- camera 2: high and wide over all six lists, craning down to the head of the sky ribbon
A0, B0 = Vector((-5.0, -20.0, 36.0)), Vector((0.0, 13.0, 0.0))
A1, B1 = HEAD + Vector((2.4, -12.6, 7.2)), HEAD + Vector((0.3, 5.5, -0.5))


def cam2f(f):
    g = ease(f, CUT - 8, MEANS - 8)
    d = ramp(f, MEANS - 12, FR + 10)
    pos = vlerp(A0, A1, g) + Vector((0.5, 0.25, 0.1)) * d
    return dict(pos=pos, look=vlerp(B0, B1, g), lens=42, fstop=lerp(8.0, 4.0, g),
                focus=vlerp(B0, HEAD, g), rise=lerp(110, 112, g))


cam2 = L.camera('cam2', c, mini=7)
L.bake_cam(cam2, cam2f, CUT, FR - 1)
sh.segment(CUT, FR - 1, cam2, [c, c2])

sh.marker('tile', lambda f: sky.root.matrix_world.translation + Vector((0, 0, N.TILE_H / 2)))
sh.setup(mist=(36.0, 52.0), top=N.TOP_ZONE)
if '--boxes' in sys.argv:
    for f in (0, 34, 150, 189):
        sh.sc.frame_set(f)
        print('BOX', f, L.screen_box(sh.sc, cam if f < CUT else cam2, [sky]))
sh.render()
