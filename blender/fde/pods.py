"""Shot `pods` (scene Pods.tsx), 180 frames, line 11 of the script (43.36 s to 49.36 s).

L11 "Now A.I. companies send them out in pods. Because a model is worth nothing until someone deploys it."

A miniature night city on the game board. Three pods of three amber pawns leave the lab's loading bay, each with a
dim crystal "model" floating over its lead pawn. Cut closer: one pod reaches a dark customer building, the crystal
flickers and stays dim, then the pod sets it into the socket over the door and the building lights floor by floor.

Run:  blender -b -P pods.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode] [--probe]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fde_lib as L  # noqa: E402
import city_lib as CL  # noqa: E402
from fde_lib import AMBER, PI, Vector, bake, bake_sock, bake_xform, clamp, ease, flare, lerp, spline  # noqa: E402

N = 180
# Local frame of each word: round(t * 30) - 1301, from words.json.
SEND = 33       # "send"     44.48  the three pods hop out of the bay
PODS = 53       # "pods"     45.12  (overlay tag PODS)
MODEL = 91      # "model"    46.40  cut to the pod arriving at the customer's building
NOTHING = 122   # "nothing"  47.44  the crystal flickers weakly and stays dim
DEPLOYS = 146   # "deploys"  48.24  the crystal goes into the socket and blazes; the windows light floor by floor
CUT = MODEL

sh = L.Shot('pods', N)
c = L.coll('city')
labc = L.coll('lab')  # only in the wide: in the close-up it is behind the camera
CL.board(c)

# ------------------------------------------------------------------ the city
CONDUIT = CL.LineGlow('hero_conduit', dim_s=0.0, lit_s=5.0, head=0.2)
HERO = CL.building('hero', c, (0.0, 2.2, 0), 2.5, 2.3, 3, fh=0.52, gh=2.0, cols=4, body='#262B3A', trim='#4A5266',
                   socket=True, strip_glow=CONDUIT, seed=1)
B1 = CL.building('cust1', c, (-2.6, 8.0, 0), 2.1, 2.0, 3, fh=0.52, gh=2.0, cols=4, body='#2C2634', trim='#51485C',
                 socket=True, seed=2)
B2 = CL.building('cust2', c, (2.6, 9.2, 0), 2.1, 2.0, 4, fh=0.5, gh=2.0, cols=4, body='#1F2D30', trim='#43585C',
                 socket=True, seed=3)
dark_win = L.emissive('dark_win', L.BLUE, 1.0, base=(0.012, 0.014, 0.02), rough=0.08)
dark_win.gain.default_value = 0.0
dim_win = L.emissive('dim_win', L.col('#9DB6FF'), 1.0, base=(0.012, 0.014, 0.02), rough=0.08)
dim_win.gain.default_value = 0.16
FILL = [  # x, y, w, d, floors, body, trim
    (-1.3, -4.3, 0.8, 1.1, 2, '#252A36', '#454C5C'), (1.3, -3.3, 0.8, 1.2, 1, '#2B2832', '#4C4656'),
    (-1.3, -1.7, 0.8, 1.3, 3, '#1F2B2E', '#3F5357'), (1.3, -0.7, 0.8, 1.0, 2, '#272B38', '#474E60'),
    (-1.05, 5.7, 1.3, 1.3, 2, '#2A2733', '#4B4658'), (1.15, 6.3, 1.2, 1.4, 3, '#22283A', '#434A62'),
    (-5.0, 2.7, 1.2, 1.4, 2, '#252A36', '#454C5C'), (5.0, 3.5, 1.2, 1.3, 3, '#2B2832', '#4C4656'),
    (-0.9, 11.6, 1.6, 1.4, 4, '#222733', '#414859'), (1.2, 13.2, 1.5, 1.5, 5, '#262230', '#474052'),
    (-5.6, 7.2, 1.3, 1.5, 3, '#1F2B2E', '#3F5357'), (5.9, 8.0, 1.3, 1.4, 2, '#252A36', '#454C5C'),
    (-3.6, 13.0, 1.7, 1.5, 4, '#232733', '#434A5C'), (4.0, 14.0, 1.6, 1.6, 3, '#232733', '#434A5C'),
]
for i, (x, y, w, d, fl, bc, tc) in enumerate(FILL):
    CL.building('fill%d' % i, c, (x, y, 0), w, d, fl, fh=0.42, gh=0.5, cols=3, body=bc, trim=tc,
                glows=dim_win if i in (2, 5, 9) else dark_win, seed=10 + i)

# roads: the three avenues the pods take, and two cross streets
P_HERO = L.Path([(0.0, -7.25), (0.0, -6.0), (0.0, 0.2)], 0.0)
P_LEFT = L.Path([(-1.35, -7.25), (-1.35, -6.3), (-2.4, -4.6), (-2.4, 2.5), (-2.6, 4.2), (-2.6, 6.15)], 0.9)
P_RIGHT = L.Path([(1.35, -7.25), (1.35, -6.3), (2.4, -4.6), (2.4, 2.9), (2.6, 4.6), (2.6, 7.35)], 0.9)
m_road = CL.satin('road', '#1B1D25', rough=0.5)
lines = [CL.LineGlow('kerb_%d' % i) for i in range(3)]
kerb0 = CL.LineGlow('kerb_static')
mb = L.MB()
for p, lg in zip((P_HERO, P_LEFT, P_RIGHT), lines):
    CL.road(mb, p, m_road, lg.mat, s0=0.75)
for y, x0, x1 in ((-5.45, -6.5, 6.5), (4.55, -7.0, 7.0), (10.4, -7.0, 7.0)):
    CL.road(mb, L.Path([(x0, y), (x1, y)], 0.0), m_road, kerb0.mat, width=0.8, z=0.002)
mb.obj('roads', c, bevel=0, wn=False)


# ------------------------------------------------------------------ the lab
def lab():
    m_body = CL.dark_lacquer('lab_body', '#1B2030', rough=0.25, coat=0.8)
    m_trim = L.brushed_metal('lab_metal', L.col('#9AA3B5'))
    m_pad = CL.satin('lab_pad', '#232735', rough=0.42)
    g_cool = L.emissive('lab_strip', L.col('#8FB8FF'), 2.4)
    g_sky = L.emissive('lab_sky', L.col('#4C8DFF'), 0.9, base=(0.01, 0.015, 0.03), rough=0.1)
    m_brass = CL.brass('lab_brass')
    mb = L.MB()
    # the low main block at the back
    mb.rbox((5.2, 1.5, 0.95), (0, -9.9, 0.475), m_body, 0.12)
    mb.rframe((5.3, 1.6), 0.14, 0.08, 0.05, (0, -9.9, 0.975), m_trim)
    for i in range(6):                                                      # six skylights
        mb.rbox((0.56, 0.7, 0.03), (-1.8 + 0.72 * i, -9.92, 0.965), g_sky.mat, 0.05)
        mb.rframe((0.62, 0.76), 0.06, 0.03, 0.05, (-1.8 + 0.72 * i, -9.92, 0.975), m_trim)
    mb.box((5.22, 0.02, 0.16), (0, -10.655, 0.6), g_cool.mat)               # a ribbon window on the back face
    for sx in (-1, 1):
        mb.cyl(0.16, 0.12, (sx * 2.25, -9.5, 1.0), m_trim, segs=24)         # roof fans
        mb.cyl(0.11, 0.03, (sx * 2.25, -9.5, 1.12), m_body, segs=24)
    # the bay: two wings, a paved floor, a gate over its mouth
    for sx in (-1, 1):
        mb.rbox((0.3, 2.4, 0.85), (sx * 2.45, -8.05, 0.425), m_body, 0.08)
        mb.box((0.32, 2.42, 0.04), (sx * 2.45, -8.05, 0.87), m_trim)
        mb.box((0.03, 2.2, 0.05), (sx * 2.29, -8.05, 0.74), g_cool.mat)     # a light strip along the inside
        mb.box((0.11, 0.11, 0.55), (sx * 2.45, -6.95, 0.85 + 0.27), m_trim)  # gate pylons with a lamp each
        mb.box((0.15, 0.15, 0.07), (sx * 2.45, -6.95, 1.44), g_cool.mat)
        mb.box((0.17, 0.17, 0.02), (sx * 2.45, -6.95, 1.49), m_trim)
    mb.rbox((4.6, 2.5, 0.03), (0, -8.0, 0.015), m_pad, 0.1)
    mb.rframe((4.3, 2.2), 0.1, 0.025, 0.012, (0, -8.0, 0.033), m_brass)
    mb.obj('lab', labc, bevel=0.022)
    # five plinths for the models
    spots = []
    mbp = L.MB()
    for i in range(5):
        x = -1.7 + 0.85 * i
        mbp.lathe([(0, 0), (0.17, 0), (0.18, 0.02), (0.17, 0.05), (0.12, 0.07), (0.105, 0.36), (0.15, 0.39), (0.155, 0.42),
                   (0.0, 0.42)], (x, -8.6, 0.03), m_body, segs=28)
        mbp.torus(0.13, 0.018, (x, -8.6, 0.45), m_brass, seg=28, sub=8)
        spots.append(Vector((x, -8.6, 0.45 + 0.29)))
    mbp.obj('plinths', labc, bevel=0, wn=False)
    L.light('bay_light', 'AREA', labc, (0.4, -7.6, 4.2), 170.0, L.col('#CFE0FF'), size=2.6, target=(0, -8.0, 0))
    return spots


PLINTHS = lab()

# ------------------------------------------------------------------ light
rig = L.lighting(c, target=(0, -1.0, 0), size=15, key=1.15, rim=1.0, fill=1.6)
L.light('top_soft', 'AREA', c, (0, -2.0, 14.0), 2600.0, L.col('#AEBEE6'), size=16.0, target=(0, 0, 0), shadow=False)
L.light('street_hero', 'AREA', c, (-1.6, -2.2, 4.6), 420.0, L.col('#FFE6C8'), size=1.6, target=(0, 0.3, 0.8))


# ------------------------------------------------------------------ the pods
class Pod:
    def __init__(self, k, path, f0, f1, hops, deploy, bld, plinth, lunge=True):
        self.k, self.path, self.f1, self.deploy, self.bld = k, path, f1, deploy, bld
        self.lead = L.pawn('fde', c, name='pod%d_lead' % k)
        self.fol = [L.pawn('fde', c, name='pod%d_f%d' % (k, j)) for j in range(2)]
        pts = [(q.x, q.y, 0.0) for q in (path.at(path.length * i / 60.0)[0] for i in range(61))]
        end = Vector(pts[-1])
        travel = L.hop_fn(pts, f0, f1, hops, height=0.34, lean=0.17)
        end2 = end + Vector((0, 0.16, 0))
        self.lead_fn = CL.Seq([(f1, travel), (deploy - 11, CL.still_fn(end)),
                               (deploy + 3, L.hop_fn([end, end2], deploy - 10, deploy, 1, height=0.2, lean=0.2)),
                               (999, CL.bounce_fn(end2, deploy + 6, n=3, height=0.26))])
        self.lead_fn.bake(self.lead, 0, N - 1)
        self.fol_fn = []
        for j, lat in enumerate((0.34, -0.34)):
            fp = CL.offset_points(path, lat, 0.68)
            d = 2 + 2 * j
            fe = Vector(fp[-1])
            fn = CL.Seq([(f1 + d, L.hop_fn(fp, f0 + d, f1 + d, hops, height=0.3, lean=0.17)),
                         (999, CL.bounce_fn(fe, deploy + 9 + 4 * j, n=3, height=0.22))])
            fn.bake(self.fol[j], 0, N - 1)
            self.fol_fn.append(fn)
            # they lean in toward the crystal when it flickers
            if lunge:
                L.tilt(self.fol[j], NOTHING + 1, NOTHING + 17, angle=0.2, toward=(end.x - fe.x, end.y - fe.y + 0.5))
        if lunge:
            L.nod(self.lead, at=NOTHING, amp=0.14, dur=14, toward=(0, -1))
        # the crystal
        self.core, self.glow, self.clight = CL.gem('core%d' % k, c, r=0.2)
        self.plinth = plinth
        sock = bld['socket']

        def hover(f):
            p = self.lead_fn(f - 1)[0]
            return Vector((p.x, p.y, 1.36 + 0.45 * p.z + 0.02 * math.sin(f * 0.23 + k)))

        def pos(f):
            if f <= 8:
                return plinth.copy()
            if f <= 30:
                u = L.smoother(L.ramp(f, 8, 30))
                p = plinth.lerp(hover(f), u)
                p.z += 0.55 * math.sin(PI * u)
                return p
            if f <= deploy - 10:
                return hover(f)
            u = ease(f, deploy - 10, deploy)
            p = hover(f).lerp(sock, u)
            p.z += 0.22 * math.sin(PI * u)
            return p

        self.pos = pos
        bake_xform(self.core, 0, N - 1, loc=pos,
                   rot=lambda f: (PI / 2 * ease(f, deploy - 10, deploy), 0, 0.05 * min(f, deploy - 10)))
        base = 0.06

        def gain(f):
            g = base + 0.02 * math.sin(f * 0.3 + k)
            if lunge:
                g += 0.3 * max(flare(f, NOTHING, 2, 4), 0.75 * flare(f, NOTHING + 8, 2, 4)) * (1 - L.ramp(f, NOTHING + 12, NOTHING + 18))
            return g + 7.0 * flare(f, deploy, 1.5, 12, 0.42)

        L.bake_glow(self.glow, 0, N - 1, gain=gain,
                    tint=lambda f: max(ease(f, deploy - 2, deploy + 1),
                                       0.5 * flare(f, NOTHING, 2, 6) if lunge else 0.0))
        bake(self.clight.data, 'energy', lambda f: 260.0 * flare(f, deploy, 1.5, 16, 0.4), 0, N - 1)
        # the building wakes floor by floor
        for i, g in enumerate(bld['glows']):
            t0 = deploy + 3 + 4 * i
            bake_sock(g.gain, lambda f, t0=t0: 0.0 if f < t0 - 1 else (1.0 + 0.9 * math.exp(-(f - t0) / 5.0)) * L.ramp(f, t0 - 1, t0 + 1),
                      0, N - 1)
        fr = bld['front']
        self.blight = L.light('bld_light%d' % k, 'POINT', c, (bld['loc'].x, fr - 0.9, 1.5), 0.0, AMBER, size=0.5,
                              shadow=False)
        bake(self.blight.data, 'energy', lambda f: 520.0 * ease(f, deploy, deploy + 16), 0, N - 1)


pods = [Pod(0, P_HERO, SEND, 112, 7, DEPLOYS, HERO, PLINTHS[2]),
        Pod(1, P_LEFT, SEND + 2, 139, 12, DEPLOYS + 7, B1, PLINTHS[0], lunge=False),
        Pod(2, P_RIGHT, SEND + 4, 145, 13, DEPLOYS + 12, B2, PLINTHS[4], lunge=False)]
hero = pods[0]

# the two models nobody took stay on their plinths, inert
for i in (1, 3):
    o, g, _ = CL.gem('idle%d' % i, labc, r=0.2, loc=PLINTHS[i])
    g.gain.default_value = 0.06
    o.rotation_euler = (0, 0, 0.7 * i)

# the kerb lines turn amber behind each pod
for pod, lg in zip(pods, lines):
    bake_sock(lg.prog, lambda f, pod=pod: pod.path.nearest_s(pod.lead_fn(f)[0].xy) / pod.path.length if f > SEND else 0.0,
              0, N - 1)
# the hero's conduit runs from the socket to the roof
bake_sock(CONDUIT.prog, lambda f: 1.1 * ease(f, DEPLOYS, DEPLOYS + 15), 0, N - 1)

# ------------------------------------------------------------------ cameras
def hero_xy(f):
    """The hero pod's position without its hops (for focus and for the tag)."""
    s = hero.path.nearest_s(hero.lead_fn(f)[0].xy)
    return hero.path.at(s)[0]


posA = spline([(-5, (0.95, -17.3, 9.9)), (30, (0.8, -16.7, 9.4)), (62, (0.45, -16.0, 8.5)), (96, (0.12, -13.7, 6.6))])
lookA = spline([(-5, (0.0, -8.1, 0.4)), (30, (0.0, -7.6, 0.5)), (62, (0.0, -4.6, 0.6)), (96, (0.0, -1.2, 0.7))])


def cam_a(f):
    h = hero_xy(f)
    return dict(pos=posA(f), look=lookA(f), lens=44, fstop=4.0, focus=(h.x, h.y - 0.3, 0.6), rise=150)


posB = spline([(86, (0.65, -7.3, 2.35)), (118, (0.5, -7.7, 2.6)), (146, (0.2, -9.7, 3.4)), (184, (-0.3, -10.5, 3.85))])
lookB = spline([(86, (0.0, 0.5, 1.25)), (118, (0.0, 0.6, 1.42)), (146, (0.0, 0.9, 2.0)), (184, (0.0, 1.0, 2.12))])


def cam_b(f):
    return dict(pos=posB(f), look=lookB(f), lens=42, fstop=2.8, focus=(0.0, 0.5, 1.2), rise=108)


camA = L.camera('camA', c)
camB = L.camera('camB', c)
L.bake_cam(camA, cam_a, 0, CUT - 1)
L.bake_cam(camB, cam_b, CUT, N - 1)
sh.segment(0, CUT - 1, camA, [c, labc])
sh.segment(CUT, N - 1, camB, [c])


def pod_mark(f):
    q = Vector((0.0, 0.0))
    for d in range(-6, 7):
        q += hero_xy(f + d)
    q /= 13.0
    return (q.x, q.y, 2.0)


sh.marker('pod', pod_mark)
sh.marker('core', hero.core)
sh.marker('building', (lambda f: (0.0, HERO['front'], HERO['top'])), CUT, N - 1)

sh.setup()
L.atmosphere(sh.sc, mist=(22.0, 26.0))
bake(sh.sc.world.mist_settings, 'start', lambda f: 22.0 if f < CUT else 17.0, 0, N - 1)
bake(sh.sc.world.mist_settings, 'depth', lambda f: 26.0 if f < CUT else 34.0, 0, N - 1)
L.compositor(sh.sc)

if CL.want_probe(sh):
    CL.probe(sh, {'pod': pod_mark, 'lead': hero.lead.head, 'core': hero.core, 'bldtop': (0, HERO['front'], HERO['top']),
                  'bldL': (-1.45, HERO['front'], 0), 'bldR': (1.45, HERO['front'], 0), 'labL': (-2.6, -8, 0),
                  'labR': (2.6, -8, 0), 'p1': pods[1].lead.head, 'p2': pods[2].lead.head,
                  'b1': (-2.6, 7.0, B1['top']), 'b2': (2.6, 8.2, B2['top'])},
             [0, 33, 53, 70, 90, 91, 112, 122, 146, 160, 179])
else:
    sh.render()
