"""A sculptural mannequin bust, modelled as a signed distance field and meshed with OpenVDB (bundled with Blender).

Head centre is the origin, Z up, the face looks toward -Y. Life size, metres. The eye line is z = 0, the crown
z = +0.118, the chin z = -0.118; the tip of the nose is NOSE_TIP.
"""
import bmesh
import bpy
import numpy as np

import ins_lib as L

NOSE_TIP = (0.0, -0.1236, -0.0395)
VOX = 0.002


def _smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def _smax(a, b, k):
    return -_smin(-a, -b, k)


class Field:
    def __init__(self, lo, hi, vox):
        self.lo = np.array(lo, dtype=np.float32)
        self.vox = vox
        n = np.ceil((np.array(hi) - np.array(lo)) / vox).astype(int)
        ax = [np.arange(n[i], dtype=np.float32) * vox + lo[i] for i in range(3)]
        self.X, self.Y, self.Z = np.meshgrid(*ax, indexing='ij', sparse=True)
        self.d = np.full(n, 1.0, dtype=np.float32)

    def ell(self, c, r, rot=None):
        x, y, z = self.X - c[0], self.Y - c[1], self.Z - c[2]
        if rot is not None:  # (axis, radians): rotate the query point by the inverse
            ax, a = rot
            ca, sa = np.cos(-a), np.sin(-a)
            if ax == 'x':
                y, z = y * ca - z * sa, y * sa + z * ca
            elif ax == 'y':
                x, z = x * ca + z * sa, -x * sa + z * ca
            else:
                x, y = x * ca - y * sa, x * sa + y * ca
        k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
        k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2)
        return (k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)).astype(np.float32)

    def sph(self, c, r):
        return np.sqrt((self.X - c[0]) ** 2 + (self.Y - c[1]) ** 2 + (self.Z - c[2]) ** 2) - r

    def cone(self, a, b, ra, rb):
        """Capsule whose radius goes from ra at a to rb at b."""
        a = np.array(a, dtype=np.float32)
        b = np.array(b, dtype=np.float32)
        ab = b - a
        px, py, pz = self.X - a[0], self.Y - a[1], self.Z - a[2]
        t = np.clip((px * ab[0] + py * ab[1] + pz * ab[2]) / float(ab @ ab), 0.0, 1.0)
        dx, dy, dz = px - t * ab[0], py - t * ab[1], pz - t * ab[2]
        return np.sqrt(dx * dx + dy * dy + dz * dz) - (ra + (rb - ra) * t)

    def add(self, s, k):
        self.d = _smin(self.d, s.astype(np.float32), k)

    def cut(self, s, k):
        self.d = _smax(self.d, -s.astype(np.float32), k)


def bust_field():
    F = Field((-0.262, -0.150, -0.405), (0.262, 0.165, 0.130), VOX)
    # --- skull and face mass
    F.d = F.ell((0, 0.014, 0.030), (0.0765, 0.097, 0.088))                      # cranium
    F.add(F.ell((0, -0.026, -0.030), (0.0625, 0.066, 0.086)), 0.030)            # face
    F.add(F.ell((0, -0.050, 0.040), (0.058, 0.040, 0.050)), 0.030)              # forehead
    for s in (-1, 1):
        F.add(F.sph((s * 0.046, -0.058, -0.024), 0.022), 0.028)                 # cheekbones
        F.add(F.cone((s * 0.050, 0.000, -0.062), (s * 0.018, -0.062, -0.098), 0.022, 0.018), 0.024)  # jaw line
    F.add(F.ell((0, -0.074, -0.101), (0.021, 0.019, 0.018)), 0.018)             # chin
    F.add(F.ell((0, -0.076, -0.070), (0.030, 0.022, 0.022)), 0.020)             # muzzle under the lips
    # --- brow, eye sockets, lids
    F.add(F.cone((-0.036, -0.0835, 0.013), (0.036, -0.0835, 0.013), 0.0125, 0.0125), 0.016)
    for s in (-1, 1):
        F.cut(F.ell((s * 0.032, -0.099, -0.004), (0.0175, 0.016, 0.0125)), 0.012)
        F.add(F.ell((s * 0.0325, -0.0775, -0.0035), (0.0135, 0.0105, 0.0088)), 0.006)  # closed lid
    # --- nose: narrow bridge, round tip, soft wings
    F.add(F.cone((0, -0.0895, 0.006), (0, -0.1125, -0.0355), 0.0060, 0.0090), 0.012)
    F.add(F.sph((0, -0.1138, -0.0395), 0.0098), 0.007)
    for s in (-1, 1):
        F.add(F.ell((s * 0.0122, -0.1005, -0.0448), (0.0070, 0.0090, 0.0060)), 0.007)
        F.cut(F.ell((s * 0.0058, -0.1070, -0.0518), (0.0032, 0.0052, 0.0026)), 0.003)   # nostril shadow
    # --- lips: two soft rolls on the muzzle, a crease that turns back at the corners
    F.add(F.ell((0, -0.0962, -0.0660), (0.0185, 0.0075, 0.0048)), 0.006)
    F.add(F.ell((0, -0.0952, -0.0762), (0.0150, 0.0080, 0.0058)), 0.006)
    for s in (-1, 1):
        F.cut(F.cone((0, -0.1045, -0.0712), (s * 0.0225, -0.0880, -0.0708), 0.0011, 0.0011), 0.004)
    F.cut(F.ell((0, -0.1065, -0.0880), (0.014, 0.008, 0.0050)), 0.010)                  # dip between lip and chin
    # --- ears: a flat shell close to the skull, with a hollow
    for s in (-1, 1):
        F.add(F.ell((s * 0.0755, 0.017, -0.014), (0.0058, 0.0125, 0.0255), rot=('z', s * 0.30)), 0.007)
        F.add(F.ell((s * 0.0768, 0.019, -0.002), (0.0056, 0.0135, 0.0150), rot=('z', s * 0.30)), 0.006)
        F.cut(F.ell((s * 0.0838, 0.0145, -0.008), (0.0050, 0.0070, 0.0150), rot=('z', s * 0.30)), 0.005)
        F.add(F.sph((s * 0.0760, 0.0110, -0.0370), 0.0058), 0.006)                      # lobe
    # --- neck and its two big muscles
    F.add(F.cone((0, 0.024, -0.055), (0, 0.036, -0.215), 0.049, 0.055), 0.030)
    for s in (-1, 1):
        F.add(F.cone((s * 0.060, 0.030, -0.045), (s * 0.014, -0.016, -0.212), 0.012, 0.011), 0.022)
    F.add(F.sph((0, -0.014, -0.150), 0.012), 0.020)                             # larynx
    # --- shoulders and chest
    for s in (-1, 1):
        F.add(F.cone((s * 0.030, 0.040, -0.190), (s * 0.150, 0.045, -0.245), 0.028, 0.044), 0.050)  # trapezius
        F.add(F.ell((s * 0.185, 0.045, -0.290), (0.066, 0.068, 0.070)), 0.050)                      # deltoid
        F.add(F.cone((s * 0.022, -0.030, -0.236), (s * 0.160, 0.008, -0.226), 0.0095, 0.0105), 0.022)  # collar bone
    F.add(F.ell((0, 0.030, -0.365), (0.185, 0.105, 0.135)), 0.050)              # chest
    F.cut(F.sph((0, -0.060, -0.232), 0.020), 0.030)                             # notch between the collar bones
    # --- museum cut: flat base, and the arms sliced off
    F.d = _smax(F.d, (-0.392 - F.Z).astype(np.float32), 0.006)
    F.d = _smax(F.d, (np.abs(F.X) - 0.236).astype(np.float32), 0.006)
    return F


def build_bust(name='bust', mat=None, parent=None, subdiv=0):
    import openvdb as vdb
    F = bust_field()
    g = vdb.FloatGrid(1.0)
    g.copyFromArray(F.d)
    pts, quads = g.convertToQuads(0.0)
    pts = pts.astype(np.float32) * F.vox + F.lo
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(pts))
    me.vertices.foreach_set('co', pts.ravel())
    me.loops.add(quads.size)
    me.loops.foreach_set('vertex_index', quads[:, ::-1].ravel().astype(np.int32))
    me.polygons.add(len(quads))
    me.polygons.foreach_set('loop_start', np.arange(0, quads.size, 4, dtype=np.int32))
    me.polygons.foreach_set('loop_total', np.full(len(quads), 4, dtype=np.int32))
    me.update(calc_edges=True)
    me.validate()
    bm = bmesh.new()
    bm.from_mesh(me)
    for _ in range(6):
        bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    L.link(o, parent)
    if mat is None:
        mat = L.pbr('bust_clay', '#3A3633', rough=0.62, micro=(60, 0.05), bump=(900, 0.06), spec=0.35)
    me.materials.append(mat)
    if subdiv:
        sd = o.modifiers.new('sd', 'SUBSURF')
        sd.levels = sd.render_levels = subdiv
    return o
