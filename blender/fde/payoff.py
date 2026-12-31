"""Shot `payoff` (lines 17-19, 366 frames, START 2232):
L17 "Most engineers have one. Have all four, and you're the hardest person in the room to replace."
L18 "You don't need the title. Start acting like one."
L19 "Send this to an engineer who needs to hear it."

Every pawn carries four light bars above its head (the four skills).
A (0-165): a row of blue engineers, one bar each. A line of pale light sweeps along the row and each pawn it touches
   glides back into the dark. It reaches the amber fde pawn (four bars) on "four", cannot move it and breaks round it.
B (166-365): the cliff edge of the engineering mesa. A blue engineer with one bar hops past a brass nameplate
   ("TITLE"), out onto the bridge; each hop lights a bar and turns it further amber. The camera cranes back to the
   wide hero picture and holds nearly still for the end card.

    blender -b -P payoff.py -- --still 30 60 76 150 170 240 300 360 --scale 50
    blender -b -P payoff.py -- --encode
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fde_lib as L  # noqa: E402
import room_lib as R  # noqa: E402
from fde_lib import MB, col  # noqa: E402
from mathutils import Vector  # noqa: E402

N = 366
# words (shot-local frames = round(t * 30) - 2232)
ONE = 34        # L17 "one."
FOUR = 72       # L17 "four,"
REPLACE = 146   # L17 "replace."
CUT = 166       # L18 starts: cut to the canyon
TITLE = 192     # L18 "title."
ACTING = 226    # L18 "acting"
SEND = 264      # L19 "Send"
HOLD = 326      # the last 40 frames are the end-card hold

sh = L.Shot('payoff', N)
PALE = col('#DCE6FF')
BLUEWHITE = col('#A9C8FF')

# =================================================================== A: the room
hall = L.coll('hall')
mb = MB()
mb.box((70, 70, 0.2), (0, 0, -0.1), L.board_mat('hall_floor'))
mb.obj('hall_floor', hall, bevel=0, wn=False)
wallm = L.pbr('hall_wall', col('#14161C'), rough=0.8)
g_slot = L.emissive('hall_slot', col('#7FA2F0'), 3.0)
mb = MB()
mb.box((40, 0.4, 9), (0, 9.2, 4.5), wallm)
for x in R.linspace(-8.4, 8.4, 9):
    mb.box((0.2, 0.05, 4.6), (x, 8.98, 2.9), g_slot.mat)
    mb.rframe((0.4, 4.8), 0.02, 0.05, 0.08, (x, 8.97, 2.9), R.M_gun(), rot=(math.pi / 2, 0, 0))
mb.obj('hall_wall', hall, bevel=0.01)

XS = [-3.0, -2.2, -1.4, -0.6, 0.2]
FX = 1.3
engs = [L.pawn('engineer', hall, loc=(x, 0, 0)) for x in XS]
fde = L.pawn('fde', hall, loc=(FX, 0, 0))
line_m = R.bar_mat()
pads = []
for i, x in enumerate(XS + [FX]):
    mb = MB()
    mb.rbox((0.66, 0.66, 0.03), (0, 0, 0.015), R.M_gun(), 0.1)
    mb.obj('pad%d' % i, hall, bevel=0.008, loc=(x, 0, 0))
    mb = MB()
    mb.rframe((0.58, 0.58), 0.07, 0.02, 0.006, (0, 0, 0.032), line_m)
    o = mb.obj('padline%d' % i, hall, bevel=0, loc=(x, 0, 0), wn=False)
    o.visible_shadow = False
    pads.append(o)

# the sweep: when it reaches each one
SW_X0, SW_STOP = -4.1, FX - 0.4
SW_V = (SW_STOP - SW_X0) / float(FOUR - 40)                 # it sets off on frame 40 and hits on "four"


def sweep_x(f):
    return SW_X0 + SW_V * (f - 40)


HIT = [40 + (x - 0.3 - SW_X0) / SW_V for x in XS]            # the frame it touches engineer i
bars = []
for i, p in enumerate(engs):
    b = R.Bars(hall, p)
    bars.append(b)
    t_on, t_off = ONE - 4 + i, HIT[i]
    b.bake(0, lambda f, a=t_on, z=t_off: (*BLUEWHITE[:3], (0.012 + 0.95 * L.ease(f, a - 1, a + 2)
                                                           + 0.9 * L.flare(f, a + 1, 2, 9)) * (1 - L.ease(f, z, z + 9)) + 0.012),
           0, CUT)
    # touched: it glides back out of the light, leaning away, and its place goes dark
    GL = 30
    L.bake(p.root, 'location', lambda f, x=XS[i], z=t_off: (x, 6.5 * L.smoother(L.ramp(f, z + 1, z + 1 + GL)), 0.0), 0, CUT)
    L.tilt(p, int(t_off), int(t_off) + GL, angle=0.1, toward=(0, 1), ramp_frames=7)
    L.bake(pads[i], 'color', lambda f, z=t_off: (*L.BLUE[:3], 0.22 * (1 - L.ease(f, z, z + 7)) + 0.004), 0, CUT)
fb = R.Bars(hall, fde)
for k in range(4):
    fb.bake(k, lambda f, k=k: (*L.AMBER[:3], 0.8 + 0.08 * math.sin(f * 0.2 + k) + 1.3 * L.flare(f, FOUR + k * 0.7, 2, 14)
                               + 0.9 * L.flare(f, REPLACE + k * 0.8, 3, 22, 0.3)), 0, CUT)
L.bake(pads[5], 'color', lambda f: (*L.AMBER[:3], 0.3 + 0.8 * L.flare(f, FOUR, 2, 20, 0.5)), 0, CUT)
fde.bake_glow(lambda f: 0.55 + 0.6 * L.flare(f, FOUR, 2, 18, 0.25) + 0.2 * L.ease(f, 100, REPLACE)
              + 0.35 * L.flare(f, REPLACE, 3, 26, 0.3), 0, CUT)

# the line of light on the floor and the pale sheet standing on it, in three pieces: the middle one breaks on the fde
g_side = L.emissive('sweep_side', PALE, 9.0)
g_mid = L.emissive('sweep_mid', PALE, 9.0)
cur_s, cur_s_gain = R.curtain_mat('sweep_cur_s', PALE, 0.55, 2.3)
cur_m, cur_m_gain = R.curtain_mat('sweep_cur_m', PALE, 0.55, 2.3)
HALF = 0.5
pieces = []
for key, y0, y1, gm, cm in (('front', -3.6, -HALF, g_side, cur_s), ('mid', -HALF, HALF, g_mid, cur_m),
                            ('back', HALF, 3.6, g_side, cur_s)):
    mb = MB()
    mb.box((0.035, y1 - y0, 0.012), (0, (y0 + y1) / 2, 0.01), gm.mat)
    mb.quad([(0, y0, 0.0), (0, y1, 0.0), (0, y1, 2.3), (0, y0, 2.3)], cm)
    o = mb.obj('sweep_' + key, hall, bevel=0, wn=False)
    o.visible_shadow = False
    pieces.append((key, o))


def piece_x(key):
    def fn(f):
        if f <= FOUR:
            return (sweep_x(f), 0, 0)
        if key == 'mid':
            return (SW_STOP + 0.02, 0, 0)
        return (SW_STOP + SW_V * 0.9 * (f - FOUR) + 0.0, 0, 0)       # the two ends carry on past it
    return fn


for key, o in pieces:
    L.bake(o, 'location', piece_x(key), 38, CUT)
    gone = FOUR + (7 if key == 'mid' else 21)                      # once its light is out, take it away
    L.bake(o, 'scale', lambda f, gone=gone: (1, 1, 1) if f < gone else (0.0001, 0.0001, 0.0001), 0, CUT)
    if key != 'mid':                                                # and bend away round the pawn as they go
        s = -1 if key == 'front' else 1
        L.bake(o, 'rotation_euler', lambda f, s=s: (0, 0, -s * 0.5 * L.ease(f, FOUR, FOUR + 10)), FOUR - 1, CUT)
L.bake_glow(g_side, 0, CUT, gain=lambda f: L.ease(f, 38, 43) * (1 - L.ease(f, FOUR + 5, FOUR + 20)))
L.bake_glow(g_mid, 0, CUT, gain=lambda f: L.ease(f, 38, 43) * (1 + 2.5 * L.flare(f, FOUR, 1, 3)) * (1 - L.ease(f, FOUR + 1, FOUR + 7)))
L.bake_sock(cur_s_gain, lambda f: L.ease(f, 38, 43) * (1 - L.ease(f, FOUR + 4, FOUR + 18)), 0, CUT)
L.bake_sock(cur_m_gain, lambda f: L.ease(f, 38, 43) * (1 - L.ease(f, FOUR, FOUR + 5)), 0, CUT)
sw_light = L.light('sweep_l', 'AREA', hall, (0, 0, 1.0), 0.0, PALE, size=0.3, size_y=4.0, rot=(0, -math.pi / 2, 0),
                   shadow=False)
L.bake(sw_light, 'location', lambda f: (min(sweep_x(f), SW_STOP) - 0.15, 0, 1.0), 38, CUT)
L.bake(sw_light.data, 'energy', lambda f: 260.0 * L.ease(f, 38, 43) * (1 - L.ease(f, FOUR + 2, FOUR + 14)), 0, CUT)
# the break: a ring of light thrown off the fde pawn, and a few pale fragments
g_ring = L.emissive('shock', col('#FFC978'), 10.0)
mb = MB()
mb.torus(0.4, 0.012, (0, 0, 0), g_ring.mat, seg=72, sub=8)
ring = mb.obj('shock', hall, bevel=0, loc=(FX, 0, 0.04), wn=False)
ring.visible_shadow = False
L.bake(ring, 'scale', lambda f: (1 + 2.6 * L.ease_out(f, FOUR, FOUR + 22),) * 2 + (1,), FOUR - 2, FOUR + 30)
L.bake_glow(g_ring, 0, CUT, gain=lambda f: L.flare(f, FOUR, 1, 12, 0.07))
frag = R.Sparks(hall, 14, 'frag')
frag.bake(lambda f: Vector((SW_STOP, 0, 0.45)), lambda f: FOUR <= f < FOUR + 4, 0, CUT, seed=9, watts=0.0)

# light: the row in a cool wash that goes out behind the sweep; the fde's own pool of warm light
row_t = Vector((-1.2, 0, 0.5))
row_key = L.light('row_key', 'SPOT', hall, (-3.6, -7.5, 7.5), 0, col('#F1EEE8'), size=0.9, target=row_t,
                  spot=(math.radians(50), 0.7))
row_top = L.light('row_top', 'AREA', hall, (-1.3, -0.4, 5.5), 0, col('#DDE7FF'), size=5.5, size_y=1.3,
                  target=(-1.3, 0, 0), spread=math.radians(70))
row_rim = L.light('row_rim', 'AREA', hall, (0.5, 3.2, 3.6), 0, L.BLUE, size=6.0, size_y=1.0, target=(-0.5, 0, 0.6),
                  spread=math.radians(80))
dimr = lambda f: 1 - 0.93 * L.ease(f, 44, FOUR + 6)  # noqa: E731
L.bake(row_key.data, 'energy', lambda f: 3800 * dimr(f), 0, CUT)
L.bake(row_top.data, 'energy', lambda f: 280 * dimr(f), 0, CUT)
L.bake(row_rim.data, 'energy', lambda f: 1300 * (1 - 0.6 * L.ease(f, 44, FOUR + 6)), 0, CUT)
pool = L.light('pool', 'SPOT', hall, (FX - 0.6, -1.6, 6.0), 0, L.WARM, size=0.25, target=(FX, 0, 0.3),
               spot=(math.radians(24), 0.55))
L.bake(pool.data, 'energy', lambda f: 420 + 520 * L.ease(f, FOUR, FOUR + 12) + 520 * L.ease(f, REPLACE - 10, REPLACE + 4),
       0, CUT)
pm, pm_gain = R.pool_mat('pool_m', col('#FFB45A'), 0.5, 1.9)
mb = MB()
mb.cyl(1.9, 0.002, (0, 0, 0), pm, segs=64)
pool_d = mb.obj('pool_disc', hall, bevel=0, loc=(FX, 0, 0.004), wn=False)
pool_d.visible_shadow = False
L.bake_sock(pm_gain, lambda f: 0.12 + 0.5 * L.ease(f, FOUR, FOUR + 14) + 0.5 * L.ease(f, REPLACE - 12, REPLACE + 4), 0, CUT)
pool_fill = L.light('pool_fill', 'AREA', hall, (FX + 2.5, -5.0, 2.0), 0, col('#FFD9B0'), size=3.0, target=(FX, 0, 0.6),
                    shadow=False)
L.bake(pool_fill.data, 'energy', lambda f: 30 + 110 * L.ease(f, FOUR, REPLACE), 0, CUT)

LENS = 70
camA = L.camera('camA', hall)


def camA_fn(f):
    a, b = L.smooth(L.ramp(f, 26, 92)), L.smoother(L.ramp(f, 66, 158))
    look = Vector((-0.95 + 0.62 * a + 1.5 * b + 0.0012 * f, 0.25 - 0.2 * b, 0.8 + 0.06 * b))
    w = 5.45 - 0.35 * a - 1.75 * b
    pos = R.orbit(look, R.width_dist(w, LENS), 15.0 - 2.5 * b, 9.0 - 5.0 * b)
    focus = Vector((L.lerp(-0.8, FX, L.ease(f, 40, FOUR + 4)), 0, 0.7))
    return dict(pos=pos, look=look, lens=LENS, fstop=L.lerp(8.0, 5.0, b), focus=focus, rise=150)


L.bake_cam(camA, camA_fn, 0, CUT - 1)

# =================================================================== B: the canyon
W = L.GapWorld()
wc = W.c
lit = L.lighting(wc, target=(0, 0, -0.5), size=11, key=0.75, fill=1.0)
W.bridge(1.0)
leds = R.rack_leds()
for i, (u, v) in enumerate(((-0.25, 0.5), (-0.62, 0.62), (0.12, 0.72))):
    R.rack(wc, W.spot('left', u, v), w=1.2, d=0.8, h=3.6, units=9, name='mesa_rack%d' % i, leds=leds, scale=0.42,
           yaw=-0.1 + 0.1 * i)
R.blink_rack(CUT - 1, N)
R.tower(wc, W.spot('right', -0.7, 0.45), size=(1.1, 1.1, 2.8), name='mesa_tower', scale=0.4)
R.tower(wc, W.spot('right', -0.2, 0.78), size=(1.0, 1.0, 2.0), name='mesa_tower2', scale=0.4)

P0 = W.spot('left', 0.24, 0.0)            # x = -3.3
P1 = W.spot('left', 0.86, 0.0)            # x = -2.0, near the lip
P2 = Vector((0.0, 0.0, 0.0))              # mid-bridge
hero = L.pawn('engineer', wc, loc=P0, morph=True)
hb = R.Bars(wc, hero)
act = R.Actor(hero)
act.hop([P1], TITLE, TITLE + 17, hops=2, height=0.3)                 # "title": past the nameplate
act.hop([P2], ACTING, ACTING + 36, hops=3, height=0.32)              # "acting": out onto the bridge
act.bake(CUT - 1, N - 1)
L.tilt(hero, CUT + 4, TITLE - 4, angle=0.16, toward=(0.7, -0.7), ramp_frames=8)   # looks down at the plate
LANDS = [ACTING + 36 / 3.0 * (i + 0.76) for i in range(3)]             # 235, 247, 259: each landing lights a bar


def blend(f):
    return sum(L.ease(f, t - 1, t + 3) for t in LANDS) / 3.0


hero.bake_blend(blend, CUT - 1, N - 1)
hero.bake_glow(lambda f: blend(f) * (0.4 + 0.45 * L.flare(f, LANDS[2] + 1, 2, 26, 0.2)) + 0.03 * math.sin(f * 0.12) * blend(f),
               CUT - 1, N - 1)


def bar_col(f, k):
    c_ = L.mixc(BLUEWHITE, L.AMBER, blend(f))
    if k == 0:
        on, t = 1.0, -99
    else:
        t = LANDS[k - 1]
        on = L.ease(f, t - 1, t + 2)
    return (*c_[:3], 0.012 + on * (0.9 + 1.2 * L.flare(f, t + 1, 2, 12)))


for k in range(4):
    hb.bake(k, lambda f, k=k: bar_col(f, k), CUT - 1, N - 1)

plate = R.Nameplate(wc, W.spot('left', 0.5, 0.0) + Vector((0.1, -0.86, 0.0)), 'TITLE', yaw=0.14)
plate.root.scale = (1.3, 1.3, 1.3)
PL = plate.root.location.copy()
L.light('plate_l', 'SPOT', wc, PL + Vector((-0.5, -1.8, 2.0)), 150, col('#FFE6C2'), size=0.08, target=PL + Vector((0, 0.1, 0.1)),
        spot=(math.radians(20), 0.6))
TOPPLE = TITLE + 9                          # knocked flat as the pawn lands beside it and goes on
L.bake(plate.root, 'rotation_euler',
       lambda f: (R.Nameplate.FLAT * (L.ease_in(f, TOPPLE, TOPPLE + 9, 2) - 0.035 * math.sin(math.pi * L.ramp(f, TOPPLE + 9, TOPPLE + 15))),
                  0, 0.14), TOPPLE - 1, TOPPLE + 16)
# warm light grows on the business side as the pawn crosses
for key in ('right', 'right_wash'):
    e0 = W.accent[key].data.energy
    L.bake(W.accent[key].data, 'energy', lambda f, e0=e0: e0 * (1.0 + 1.3 * L.ease(f, ACTING, HOLD)), CUT - 1, N)

camB = L.camera('camB', wc)


def hero_x(f):
    return act.state(f)[0].x


def camB_fn(f):
    fol = L.smoother(L.ramp(f, TITLE - 8, SEND + 4))
    cr = L.smoother(L.ramp(f, SEND - 8, HOLD + 4))
    close = Vector((L.lerp(-2.8, -0.25, fol), -0.1, 0.62))
    wide = Vector((0.4, 0.45, -0.32))
    still = 0.00045 * (f - HOLD)                                     # the hold: a drift you can barely see
    look = close.lerp(wide, cr) + Vector((still, 0, 0))
    w = L.lerp(4.3 - 0.0022 * (f - CUT), 5.4, cr) - 0.0012 * max(0, f - HOLD)
    pos = R.orbit(look, R.width_dist(w, LENS), L.lerp(14.0, 26.0, cr), L.lerp(-8.0 + 5.0 * fol, 8.0, cr))
    focus = Vector((hero_x(f), 0, 0.6))
    return dict(pos=pos, look=look, lens=LENS, fstop=L.lerp(5.6, 9.0, cr), focus=focus, rise=150)


L.bake_cam(camB, camB_fn, CUT, N - 1)

# =================================================================== shot
sh.segment(0, CUT - 1, camA, [hall])
sh.segment(CUT, N - 1, camB, [wc])
sh.marker('fde', lambda f: Vector((FX, 0, 1.52)), 0, CUT - 1)
sh.marker('row', lambda f: Vector((-1.4, 0, 1.52)), 0, CUT - 1)
sh.marker('hero', hero.head, CUT, N - 1)
sh.setup()
L.compositor(sh.sc)


def mist(f):
    cf = camA_fn(f) if f < CUT else camB_fn(f)
    return (Vector(cf['pos']) - Vector(cf['look'])).length + (1.5 if f < CUT else 6.0)


ms = sh.sc.world.mist_settings
for f in range(0, N):
    ms.start = mist(f)
    ms.depth = 9.0 if f < CUT else 30.0
    ms.keyframe_insert('start', frame=f)
    ms.keyframe_insert('depth', frame=f)
sh.render()
print('SEC_PER_FRAME %s' % sh.sec_per_frame)
