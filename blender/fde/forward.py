"""Shot `forward` (scene Forward.tsx), 279 frames, lines 8-9 of the script (29.68 s to 38.96 s), START 890.

L8 "Then one company tried something strange. It sent its engineers to sit inside the customer's building."
L9 "It called them forward deployed engineers."

One blue engineer turns away from the workshop and hops to the cliff edge. On "strange" it hops off the edge and an
amber plank of light appears under every hop, the bridge building under it as it crosses the canyon. On "inside" it
hops through the open door of the office tower, where the business pawns turn to it. On "forward" it turns amber
and starts to glow, the business pawns bounce, and the camera holds on a slow push in with the bridge behind.

Run:  blender -b -P forward.py -- [--frames A B] [--scale 25|50|100] [--still N ...] [--encode]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fde_lib as L  # noqa: E402
import gap_lib as G  # noqa: E402
from fde_lib import (Vector, bake, bake_glow, clamp, ease, ease_out, flare, lerp, ramp, smooth,  # noqa: E402
                     spline)

N = 279
# Local frame of each word: round(t * 30) - 890, from words.json.
THEN = 0        # "Then"      29.68  the engineer turns away from the workshop
TRIED = 32      # "tried"     30.72  it is hopping to the edge
STRANGE = 53    # "strange"   31.44  it hops off the edge: the first plank appears
SENT = 89       # "sent"      32.64  mid-canyon
INSIDE = 144    # "inside"    34.48  it hops through the tower's door
BUILDING = 173  # "building"  35.44  the business pawns have turned to it
FORWARD = 224   # "forward"   37.12  blue -> amber, the glow comes up, the others bounce
DEPLOYED = 238  # "deployed"  37.60

sh = L.Shot('forward', N)
W = L.GapWorld()
D = G.dress(W)
rig = L.lighting(W.c, target=(0, 0, -0.2), size=11, key=1.2, rim=1.2, fill=1.8)
fz = D.floor_z

# ------------------------------------------------------------------ the hero: walk to the edge, cross, go inside
START = Vector((-3.45, 0.55, 0))
EDGE = Vector((-1.98, 0.0, 0))
LAND = Vector((2.0, 0.0, 0))
SEAT = Vector((3.42, -0.55, fz))
GO, AT_EDGE = 14, 46
ARRIVE = 166
HOPS = 9
fde = L.pawn('engineer', W.c, loc=START, morph=True, name='hero')
L.hop(fde, [START, EDGE], GO, AT_EDGE, hops=3, height=0.26)
L.hop(fde, [EDGE, LAND, SEAT], STRANGE, ARRIVE, hops=HOPS, height=0.3)


def turn_away(f):
    """Leaning toward the workshop (+y), then straightening up to leave."""
    a = 0.17 * (1 - ease(f, 3, 12))
    return tuple(L.Quaternion(Vector((-1, 0, 0)), a).to_euler())


bake(fde.tilt, 'rotation_euler', turn_away, -1, 13)
L.tilt(fde, AT_EDGE - 1, STRANGE + 1, angle=0.17, toward=(1, 0), ramp_frames=4)  # a look over the edge

# the bridge: every plank the next hop needs is up before the landing
SEG = (LAND - EDGE).length + (SEAT - LAND).length


def land_x(k):
    """x of the landing point of hop k (1-based) along the path, while over the canyon."""
    return EDGE.x + SEG * k / HOPS


def bridge_fn(f):
    if f <= STRANGE:
        return 0.0
    t = (f - STRANGE) / float(ARRIVE - STRANGE) * HOPS
    i = min(HOPS - 1, int(t))
    u = t - i

    def need(k):
        return clamp((land_x(k) + 0.42 - (-W.span / 2)) / W.span) if k > 0 else 0.0
    return lerp(need(i), need(i + 1), ease_out(clamp(u / 0.55), 0, 1, 2.2))


W.bridge(bridge_fn, -1, N)
bake(W.bridge_strength, 'default_value', lambda f: 1.15 + 0.5 * flare(f, FORWARD + 6, rise=6, decay=30), -1, N)

# colour and glow on "forward"
fde.bake_blend(lambda f: ease(f, FORWARD - 1, FORWARD + 6), -1, N)
fde.bake_glow(lambda f: 1.0 * ease(f, FORWARD - 2, FORWARD + 12) + 0.6 * flare(f, FORWARD + 6, rise=5, decay=10),
              -1, N)
bake(fde.root, 'location', lambda f: (SEAT.x, SEAT.y, SEAT.z + 0.16 * math.sin(math.pi * ramp(f, FORWARD - 1, FORWARD + 11))),
     FORWARD - 1, FORWARD + 12)
# a point light hidden inside the body (small, so it cannot light the hero's own surface): the warm spill on the others
halo = L.light('hero_halo', 'POINT', W.c, (0, 0, 0.42), 0.0, L.AMBER, size=0.02, parent=fde.root, shadow=False)
bake(halo.data, 'energy', lambda f: 200.0 * ease(f, FORWARD, FORWARD + 14) + 160 * flare(f, FORWARD + 8, rise=6, decay=14),
     -1, N)

# ------------------------------------------------------------------ everyone else
mates = [L.pawn('engineer', W.c, loc=p) for p in ((-4.5, 0.8, 0), (-3.9, 1.3, 0), (-4.85, -0.15, 0))]
for i, p in enumerate(mates):
    bake(p.tilt, 'rotation_euler', lambda f, i=i: tuple(L.Quaternion(Vector((-1, 0, 0)), 0.13 * (1 - ease(f, 16 + 4 * i, 26 + 4 * i))).to_euler()), -1, 32 + 4 * i)
    L.tilt(p, 34 + 4 * i, N + 30, angle=0.15, toward=(1, -0.25), ramp_frames=12)  # watching it go

BIZ = [(3.3, 1.12), (4.12, 1.14), (4.55, 0.25), (4.5, -0.72)]
biz = [L.pawn('business', W.c, loc=(x, y, fz)) for x, y in BIZ]
for i, p in enumerate(biz):
    x, y = BIZ[i]
    to = (SEAT.x - x, SEAT.y - y)
    t0 = INSIDE + 4 + i * 4
    L.tilt(p, t0, N + 30, angle=0.16, toward=to, ramp_frames=10)  # they turn to it
    b0 = FORWARD + 6 + i * 3

    def z(f, b0=b0):
        u = ramp(f, b0, b0 + 10)
        return 0.17 * 4 * u * (1 - u) + 0.05 * 4 * ramp(f, b0 + 10, b0 + 17) * (1 - ramp(f, b0 + 10, b0 + 17))
    bake(p.root, 'location', lambda f, x=x, y=y, z=z: (x, y, fz + z(f)), b0 - 1, b0 + 18)

# ------------------------------------------------------------------ light
def _hero(f):
    """Head-height point of the hero without the hop arcs (smooth, for the camera and the follow light)."""
    if f <= GO:
        return START.copy()
    if f <= AT_EDGE:
        return START.lerp(EDGE, smooth(ramp(f, GO, AT_EDGE)) * 0.5 + 0.5 * ramp(f, GO, AT_EDGE))
    if f <= STRANGE:
        return EDGE.copy()
    s = ramp(f, STRANGE, ARRIVE) * SEG
    a = (LAND - EDGE).length
    return EDGE.lerp(LAND, s / a) if s <= a else LAND.lerp(SEAT, (s - a) / (SEG - a))


follow = G.searchlight(W.c, 'follow', (0.5, -10.0, 8.5), 2600.0, L.col('#F3F6FF'), cone=13, blend=0.8, volume=0.0)
G.bake_search(follow, lambda f: _hero(f) + Vector((0, 0, 0.5)), 0, N - 1,
              energy_fn=lambda f: 2600.0 * (1 - 0.85 * ease(f, INSIDE, INSIDE + 20)) * (1 - 0.8 * ease(f, FORWARD - 4, FORWARD + 8)))
G.blink_leds(D, -1, N)
k0, f0_ = rig['key'].data.energy, rig['fill'].data.energy
dim = lambda f: 1 - 0.4 * ease(f, FORWARD - 4, FORWARD + 12)  # noqa: E731  the room dims as the glow comes up
bake(rig['key'].data, 'energy', lambda f: k0 * dim(f), -1, N)
bake(rig['fill'].data, 'energy', lambda f: f0_ * (1 - 0.9 * ease(f, FORWARD - 4, FORWARD + 12)), -1, N)
shop = L.light('shop_light', 'AREA', W.c, (-3.9, 1.0, 3.6), 520.0, L.col('#A9C6FF'), size=2.4, target=(-3.9, 2.2, 0.4),
               shadow=False)
bake(D.lobby_light.data, 'energy', lambda f: 28.0 + 8.0 * ease(f, INSIDE, BUILDING) - 22.0 * ease(f, FORWARD - 4, FORWARD + 12), -1, N)
bake_glow(D.lobby_glow, -1, N, gain=lambda f: 1.0 - 0.55 * ease(f, FORWARD - 4, FORWARD + 12))
bake_glow(W.g_edge['right'], -1, N, gain=lambda f: 1.0, tint=lambda f: 0.8 * ease(f, FORWARD, FORWARD + 20))


# ------------------------------------------------------------------ camera: a profile track that ends as a slow push in
cam = L.camera('cam', W.c)
look_x = spline([(0, -3.0), (46, -1.8), (60, -1.4), (100, 0.35), (140, 2.05), (172, 2.9), (224, 2.8), (278, 2.72)])
off_x = spline([(0, -1.4), (60, -0.7), (140, 0.5), (200, 1.7), (278, 2.3)])
cam_y = spline([(0, -12.4), (53, -11.5), (140, -11.4), (200, -10.8), (278, -10.0)])
cam_z = spline([(0, 3.4), (60, 3.0), (140, 2.6), (278, 2.15)])
look_z = spline([(0, 0.45), (140, 0.4), (278, 0.6)])


def cam_fn(f):
    lx = look_x(f)
    pos = Vector((lx + off_x(f), cam_y(f), cam_z(f)))
    h = _hero(f)
    return dict(pos=pos, look=Vector((lx, 0.0, look_z(f))), lens=50, fstop=lerp(6.3, 5.0, ease(f, 150, 278)),
                focus=Vector((h.x, h.y, 0.6)), rise=165)


L.bake_cam(cam, cam_fn, 0, N - 1)
sh.segment(0, N - 1, cam, [W.c])
sh.marker('fde', fde.head)
G.finish(sh, mist=(17.0, 30.0))
sh.render()
print('SEC_PER_FRAME %s' % sh.sec_per_frame)
