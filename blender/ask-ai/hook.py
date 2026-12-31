"""Shot `hook` (scene Hook.tsx), 384 frames, lines 1-3 of the script, START 0. No host: the picture uses the frame
down to y 1750.

L1 "A.I. has never read a single word you typed."
L2 "Deep down, there are no words. Just electrons, flowing through switches smaller than a virus."
L3 "Let's follow one question all the way down."

A  0..61     macro on the phone, the question still being typed, the camera pushing in hard; on "word" it goes
             through the glass (inside the letter u).
B  62..84    inside the phone: the letters of the question fall with us onto the logic board and its bare chip.
C  85..301   into the chip: we come down on rows of fins; on "words" the letters break up and are gone; on
             "electrons" every gate opens and the electrons stream along the fins; on "switches" the gates open and
             close and the streams start and stop with them; on "virus" the camera lifts to a virus particle
             resting on the switches.
D  302..383  hard cut to the whole phone; on "question" the bubble lights orange; on "down" the camera starts in.

Run:  blender -b -P hook.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_lib as L  # noqa: E402
import nano_lib as N  # noqa: E402
from ai_lib import Vector, bake, bake_sock, clamp, ease, lerp, ramp, smooth, spline  # noqa: E402

FRAMES = 384
# Local frame of each word = round(t * 30) (START = 0), from words.json.
WORD = 67        # "word"       the camera goes through the glass (the cut is on 61/62, the fall lands on the word)
DEEP = 108       # "Deep"       we are among the structures
WORDS = 151      # "words."     the letters break up
JUST = 178       # "Just"
ELECTRONS = 187  # "electrons," the streams are running
SWITCHES = 230   # "switches"   the gates open and close
VIRUS = 266      # "virus."     the camera has lifted to the virus
LETS = 302       # "Let's"      hard cut to the phone
QUESTION = 329   # "question"   the bubble lights orange
DOWN = 360       # "down."      the camera starts to sink in
A1, B0, B1, C0, C1 = 61, 62, 84, 85, 301

sh = L.Shot('hook', FRAMES)
N.need_from(sh)
sc = sh.sc
Q = 'Why is the sky blue?'
rnd = random.Random(8)

# ================================================================ A / D: the phone
cA = L.coll('phone')
L.backdrop(cA)
L.lighting(cA, target=(0, 0, 3.5), size=8)
ph = L.phone(cA, loc=(0, 0, 3.52), rot=(math.radians(-9), 0, math.radians(24)))
SIZE = 0.32
bub = ph.bubble(Q, side='right', y=1.7, size=SIZE, max_w=2.95)
bub.text.hide_render = True
m_plate = L.screen_mat('hook_bubble', L.GREY)
m_text = L.screen_mat('hook_text', L.INK)
bub.plate.data.materials[0] = m_plate
pe = m_plate.node_tree.nodes['Principled BSDF'].inputs['Emission Color']
te = m_text.node_tree.nodes['Principled BSDF'].inputs['Emission Color']


def lit(f):
    return ease(f, QUESTION - 1, QUESTION + 4)


bake_sock(pe, lambda f: (*L.mixc(L.GREY, L.ORANGE, lit(f))[:3], 1), -1, FRAMES)
bake_sock(te, lambda f: (*L.mixc(L.INK, (1.25, 1.25, 1.25, 1), lit(f))[:3], 1), -1, FRAMES)
L.bake_xform(bub.root, -1, FRAMES, scale=lambda f: 1 + 0.07 * L.flare(f, QUESTION + 2, 3, 7))
tw = L.text_width(Q, SIZE)
x_left = -bub.w / 2 - tw / 2
scr_letters = N.letters(cA, Q, SIZE, m_text, parent=bub.root, loc=(x_left, bub.h / 2, 0.0085), name='scr')
TYPE = {15: -20, 16: 5, 17: 12, 18: 20, 19: 29}          # "blue?" is still being typed at frame 0
for o in scr_letters:
    if o['i'] in TYPE and TYPE[o['i']] > 0:
        L.hide_until(o, TYPE[o['i']])
mb = L.MB()
mb.box((0.022, SIZE * 0.92, 0.002), (0, 0, 0), L.screen_mat('hook_caret', L.ORANGE))
caret = mb.obj('caret', cA, bevel=0, parent=bub.root, wn=False)


def caret_x(f):
    k = 15 + sum(1 for i, at in TYPE.items() if f >= at)
    return x_left + L.text_width(Q[:k], SIZE) + 0.035


L.bake_xform(caret, -1, FRAMES, loc=lambda f: (caret_x(f), bub.h / 2, 0.009),
             scale=lambda f: 1.0 if (f < 40 and (f < 30 or (f // 5) % 2 == 0)) else 0.0)
sc.view_layers[0].update()
SM = ph.screen.matrix_world.copy()
BR = bub.root.matrix_world.copy()
u_letter = [o for o in scr_letters if o['i'] == 17][0]
P_BUB = BR @ Vector((-bub.w / 2, bub.h / 2, 0))
P_U = BR @ Vector((u_letter.location.x, bub.h / 2 + 0.03, 0))
N_SCR = (SM.to_3x3() @ Vector((0, 0, 1))).normalized()
X_SCR = (SM.to_3x3() @ Vector((1, 0, 0))).normalized()
Y_SCR = (SM.to_3x3() @ Vector((0, 1, 0))).normalized()
dA = spline([(0, 13.6), (20, 10.4), (40, 8.2), (52, 6.8), (57, 4.9), (60, 2.3), (61, 1.35), (62, 0.7)])


def camA(f):
    k = 1 - ease(f, 22, 60)
    t = P_BUB.lerp(P_U, ease(f, 18, 56))
    n = (N_SCR + X_SCR * (-0.30 * k) + Y_SCR * (-0.42 * k)).normalized()
    return dict(pos=t + n * dA(f), look=t, lens=85, fstop=4.0, focus=t, rise=-100 + 40 * k, roll=0.10 * k)


camA_o = L.camera('camA', cA)
L.bake_cam(camA_o, camA, 0, A1)

P_PH = Vector((0, 0, 3.45))
D0 = Vector((-1.12, -26.95, 3.45))


def camD(f):
    a = lerp(-0.075, 0.02, ramp(f, LETS, FRAMES))                 # a slow arc, never still
    push = ease(f, DOWN - 4, FRAMES + 26)                         # "down": start to sink toward the question
    d = lerp(27.6, 26.6, ramp(f, LETS, FRAMES)) - 13.0 * push
    look = P_PH.lerp(P_BUB, push * 0.9)
    pos = look + Vector((math.sin(a) * d, -math.cos(a) * d * 0.992, 0.126 * d))
    return dict(pos=pos, look=look, lens=85, fstop=4.0, focus=look, rise=-115 + 50 * push)


camD_o = L.camera('camD', cA)
L.bake_cam(camD_o, camD, LETS, FRAMES - 1)

# ================================================================ the letters that fall with us (B and C)
M = N.mats()
ROLL = lambda f: 0.55 * (1 - ease(f, B0, 132))                     # noqa: E731


def camB(f):
    t = ramp(f, B0, B1 + 1)
    z = 19.0 + 27.0 * (1 - t) ** 1.5
    pos = Vector((1.6 * (1 - t), -2.6 * (1 - t) - 0.4, z))
    return dict(pos=pos, look=(pos.x * 0.35, pos.y * 0.35 + 0.3, 0.3), lens=85, fstop=4.0, focus=dist_letters(f),
                rise=-110, roll=ROLL(f))


ROT = math.radians(30)                 # the fins cross the picture on a diagonal, flanks toward the camera
V_AT = Vector((3.8, 24.0, 0))          # the virus: over gate column 59, between fins 83 and 84
kC = [(C0, (0, -34, 165), (0, 0, 0)), (97, (0, -31, 100), (0, 1, 0)), (DEEP, (0, -32, 62), (0, 2, 0)),
      (126, (0.5, -37, 37), (0, 3, 0.5)), (WORDS, (1.5, -41, 25), (0.5, 2.5, 1)),
      (ELECTRONS, (3.2, -39.5, 21.5), (1.2, 2.5, 1)), (212, (4.0, -36.5, 19), (2.0, 2.0, 1)),
      (SWITCHES + 4, (4.6, -30.5, 15.2), (2.6, 1.2, 1)), (248, (5.0, -31.5, 15.6), (3.0, 2.0, 1.2)),
      (VIRUS, (6.2, -30, 24), (4.0, 22.0, 3.2)), (C1 + 1, (10.0, -31, 25.5), (4.2, 22.6, 3.4))]
posC = spline([(k[0], k[1]) for k in kC])
lookC = spline([(k[0], k[2]) for k in kC])


def dist_letters(f):
    """How far ahead of the camera the cluster of letters is."""
    return spline([(B0, 7.6), (B1, 8.2), (C0, 8.6), (DEEP, 9.4), (WORDS, 10.6), (WORDS + 30, 12.0)])(f)


def camC(f):
    pos, look = posC(f), lookC(f)
    focus_field = (Vector(look) - Vector(pos)).length
    k = ease(f, WORDS + 2, WORDS + 20)                            # rack focus from the letters to the fins
    return dict(pos=pos, look=look, lens=85, fstop=lerp(4.0, 2.8, k), focus=lerp(dist_letters(f), focus_field, k),
                rise=-135, roll=ROLL(f))


def rig_fn(cam_fn):
    def loc(f):
        d = cam_fn(f)
        pos, look = Vector(d['pos']), Vector(d['look'])
        q = L.look_quat(pos, look, d.get('roll', 0.0))
        up = q @ Vector((0, 1, 0))
        return pos + (look - pos).normalized() * dist_letters(f) + up * (0.6 * ramp(f, B0, DEEP))

    def quat(f):
        d = cam_fn(f)
        return L.look_quat(Vector(d['pos']), Vector(d['look']), d.get('roll', 0.0))
    return loc, quat


LSIZE = 0.27
lw = L.text_width(Q, LSIZE)
tumble = {}
for i, ch in enumerate(Q):
    if ch != ' ':
        ax = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 0.6))).normalized()
        tumble[i] = (ax, rnd.uniform(0.02, 0.05), Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(-1.0, 1.0),
                                                           rnd.uniform(-0.5, 0.5))))


def fall_letters(c, cam_fn, f0, f1, name):
    """The question as loose 3D letters riding ahead of the camera: in line at first, drifting apart and tumbling."""
    rig = L.empty(name + '_rig', c)
    rig.rotation_mode = 'QUATERNION'
    loc, quat = rig_fn(cam_fn)
    prev = None
    for f in range(f0 - 1, f1 + 2):
        rig.location = loc(f)
        q = quat(f)
        if prev is not None and prev.dot(q) < 0:
            q.negate()
        prev = q.copy()
        rig.rotation_quaternion = q
        rig.keyframe_insert('location', frame=f)
        rig.keyframe_insert('rotation_quaternion', frame=f)
    ls = N.letters(c, Q, LSIZE, M.ink, parent=rig, loc=(-lw / 2, 0, 0), extrude=0.014, name=name)
    for o in ls:
        ax, rate, drift = tumble[o['i']]
        home = Vector(o.location)
        o.data.offset = 0.004
        o.rotation_mode = 'QUATERNION'
        for f in range(f0 - 1, f1 + 2):
            g = ramp(f, B0 - 6, WORDS) ** 1.3
            o.location = home + Vector((home.x * 0.12, 0, 0)) * g + drift * (0.26 * g)
            o.rotation_quaternion = L.Quaternion(ax, (0.25 + 0.5 * g) * math.sin(rate * 3.2 * (f - B0) + o['i']))
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('rotation_quaternion', frame=f)
    return rig, ls


# ================================================================ B: inside the phone
cB = L.coll('board')
L.lighting(cB, target=(0, 0, 0), size=12)
board = N.phone_board(cB)
camB_o = L.camera('camB', cB, mini=6)
L.bake_cam(camB_o, camB, B0, B1)
fall_letters(cB, camB, B0, B1, 'lb')

# ================================================================ C: the transistor world
cC = L.coll('nano')
L.backdrop(cC, z=-0.4)
L.lighting(cC, target=(0, 0, 1.0), size=22, angle=14)
G = 5
far = N.far_field(cC, nx=110, ny=150, hole=(47, 66, 64, 99), lit=0.12, groups=6, rot=(0, 0, ROT))
arr = N.fin_array(cC, far, lambda ix, iy: (ix * 2 + iy * 3 + (ix * iy) % 3) % G, groups=G, frost=0.9, band_w=0.1)
blinks = [N.blink(40 + g, period=(11, 22), duty=0.5) for g in range(G)]


def level(g):
    def fn(f):
        if f < JUST:
            return 0.0
        on = ease(f, JUST + 1 + g * 1.6, JUST + 5 + g * 1.6)       # "Just electrons": every gate opens, in a sweep
        if f < SWITCHES - 4:
            return on
        return lerp(on, blinks[g](f), ease(f, SWITCHES - 4, SWITCHES))
    return fn


for g in range(G):
    arr.gms[g].bake(level(g), C0 - 1, C1 + 1)
    arr.flows[g].bake(lambda f, g=g: level(g)(f) > 0.5, C0 - 1, C1 + 1, speed=0.125, phase=g * 0.37)
fb = [N.blink(70 + i, period=(10, 26), duty=0.4) for i in range(len(far.glows))]
for i, g in enumerate(far.glows):
    bake_sock(g.gain, lambda f, i=i: ease(f, JUST, JUST + 10) * fb[i](f), C0 - 1, C1 + 1)
vr = N.virus(cC, loc=(V_AT.x, V_AT.y, N.GATE_H + 2.86), R=3.0)
vr.root.rotation_euler = (0.2, 0.1, 0.4)
camC_o = L.camera('camC', cC, mini=7)
L.bake_cam(camC_o, camC, C0, C1)
rigC, lc = fall_letters(cC, camC, C0, WORDS + 28, 'lc')
# "words": every letter breaks into pieces that fly apart and are gone
for o in lc:
    brk = WORDS - 1 + (o['i'] % 3)
    o.hide_render = False
    o.keyframe_insert('hide_render', frame=brk - 1)
    o.hide_render = True
    o.keyframe_insert('hide_render', frame=brk)
    for so in N.shards(o, cC, M.ink, nx=3, ny=3, seed=o['i'], thick=0.028, child=True):
        home = Vector(so.location)
        d = Vector((home.x, home.y, 0))
        d = (d.normalized() if d.length > 1e-4 else Vector((0, 1, 0))) + Vector((rnd.uniform(-0.5, 0.5),
                                                                                rnd.uniform(-0.5, 0.5),
                                                                                rnd.uniform(-0.8, 0.8)))
        v0, spin, life = rnd.uniform(0.012, 0.034), rnd.uniform(0.1, 0.3), rnd.uniform(15, 23)
        ax = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        so.rotation_mode = 'QUATERNION'
        for f in range(brk - 2, WORDS + 28):
            t = max(0.0, f - brk + 1)
            so.location = home + d * (v0 * t * (1 + 0.04 * t))
            so.rotation_quaternion = L.Quaternion(ax, spin * t)
            v = 0.0 if f < brk else 1 - smooth(t / life)
            so.scale = (v, v, v)
            so.keyframe_insert('location', frame=f)
            so.keyframe_insert('rotation_quaternion', frame=f)
            so.keyframe_insert('scale', frame=f)

# ================================================================ cuts, markers, look
sh.segment(0, A1, camA_o, [cA])
sh.segment(B0, B1, camB_o, [cB])
sh.segment(C0, C1, camC_o, [cC])
sh.segment(LETS, FRAMES - 1, camD_o, [cA])
sh.exposure_fn = lambda f: 1.0 * max(0.0, 1 - abs(f - 61.5) / 2.6, 1 - abs(f - 84.5) / 2.6)
sw_cell = (60, 82)                      # a switch beside the virus, inside the stage for the label
sh.marker('virus', vr.m_top, VIRUS - 12, C1)
sh.marker('switch', lambda f: far.cell(*sw_cell), VIRUS - 12, C1)
sh.setup(bottom=(0.115, 0.085), top=(0.724, 0.771))     # captions end at y 440; no host: picture to y 1750
mist_s = spline([(C0, 190.0), (DEEP, 80.0), (WORDS, 58.0), (C1, 58.0)])
mist_d = spline([(C0, 220.0), (DEEP, 130.0), (WORDS, 80.0), (C1, 80.0)])
_apply = sh._apply


def apply(f):
    cam = _apply(f)
    ms = sc.world.mist_settings
    if C0 <= f <= C1:
        ms.start, ms.depth = mist_s(f), mist_d(f)
    else:
        ms.start, ms.depth = 40.0, 90.0
    return cam


sh._apply = apply
sh.render()
if sh.sec_per_frame:
    print('SEC_PER_FRAME %.2f' % sh.sec_per_frame)
