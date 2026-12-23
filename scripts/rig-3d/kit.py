"""Petite boîte à outils de modélisation pour build.py : primitives en millimètres,
accumulées par (nœud, classe de matériau) puis converties en maillages Blender."""
import math
from contextlib import contextmanager

import bmesh
import bpy
from mathutils import Matrix, Vector

NODES = {}          # (node, cls) -> dict de listes
ORIGIN = {}         # pièce -> Vector en mm (pivot de la pièce)
PARENT = {}         # pièce -> pièce porteuse
_current = []
RECTS = {}          # marquages : nom -> (x, y, w, h) en pixels
ATLAS = 2048
STATS = {"flipped": 0}


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c)


# nom : (couleur, rugosité, métal, salissure)
PAL = {
    "white": ("#E9E7DF", .42, 0, .55), "cleanwhite": ("#EDEBE4", .38, 0, .2),
    "black": ("#1B1D20", .5, 0, .5), "steel": ("#4A4744", .5, .7, .7),
    "dark": ("#26262A", .55, .4, .4), "chrome": ("#D5D7D8", .16, 1, 0),
    "alu": ("#B4B6B5", .42, .85, .25), "amber": ("#E8A01A", .42, 0, .25),
    "yellow": ("#F2B90F", .45, 0, .4), "red": ("#BE1420", .4, 0, .25),
    "rubber": ("#17181A", .78, 0, .3), "hose": ("#26282B", .62, 0, .3),
    "beige": ("#A79C85", .7, 0, .5), "rust": ("#77553A", .72, .3, .8), "oldred": ("#8A4A46", .6, 0, .4),
    "rod": ("#82766A", .5, .55, .7), "track": ("#4B4038", .62, .45, 1),
    "blue": ("#2B6CA3", .5, 0, .6), "barrier": ("#C2202B", .45, 0, .5),
    "wood": ("#8E6C48", .8, 0, .5), "tank": ("#D9D9CF", .5, 0, .6),
    "drum": ("#3E4A46", .55, .3, .9), "wire": ("#2A2B2D", .5, .6, 0),
    "grey": ("#9DA1A3", .5, 0, .2), "concrete": ("#8F8A80", .9, 0, .8),
}


@contextmanager
def part(name, origin=(0, 0, 0), parent="rig"):
    """Tout ce qui est modelé sans nœud explicite va dans cette pièce, pivot en `origin`."""
    ORIGIN[name], PARENT[name] = Vector(origin), parent
    _current.append(name)
    yield
    _current.pop()


def _buf(node, cls):
    node = node or _current[-1]
    return NODES.setdefault((node, cls), dict(v=[], f=[], c=[], p=[], uv=[], sharp=set()))


def emit(node, bm, mat, cls="atlas", angle=50, uv=None):
    """Verse un bmesh dans le tampon (node, cls). uv : fonction (loop) -> (u, v)."""
    b = _buf(node, cls)
    if uv is None:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        # recalc se trompe parfois sur les formes très allongées : un volume fermé
        # négatif est une pièce retournée, noire une fois dans le navigateur.
        if all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
            STATS["flipped"] += 1
    base = len(b["v"])
    bm.verts.index_update()
    col, ro, me, di = PAL.get(mat, PAL["white"])
    col = lin(col)
    b["v"] += [v.co.copy() for v in bm.verts]
    thr = math.radians(angle)
    for e in bm.edges:
        if len(e.link_faces) != 2 or e.calc_face_angle(0) > thr:
            b["sharp"].add(frozenset((e.verts[0].index + base, e.verts[1].index + base)))
    for f in bm.faces:
        b["f"].append([l.vert.index + base for l in f.loops])
        b["c"].append(col)
        b["p"].append((ro, me, di))
        b["uv"].append([uv(l) if uv else (0, 0) for l in f.loops])
    bm.free()


def small(mat):
    return "metal" if PAL[mat][2] >= .5 else "matte"


def box(node, mat, x0, x1, y0, y1, z0, z1, bev=4, m=None, cls="atlas", seg=1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((x0 + (v.co.x + .5) * (x1 - x0), y0 + (v.co.y + .5) * (y1 - y0), z0 + (v.co.z + .5) * (z1 - z0)))
    bev = min(bev, .35 * min(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)))
    if bev:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=seg, affect="EDGES", profile=.5)
    if m:
        bm.transform(m)
    emit(node, bm, mat, cls)


def rot(axis, deg, pivot):
    p = Matrix.Translation(Vector(pivot))
    return p @ Matrix.Rotation(math.radians(deg), 4, axis) @ p.inverted()


def basis(d, up=None):
    d = Vector(d).normalized()
    up = Vector(up) if up else (Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((1, 0, 0)))
    x = up.cross(d).normalized()
    return x, d.cross(x), d


def cyl(node, mat, a, b, r, r2=None, seg=20, bev=0, cls="atlas", caps=True, uv=None, m=None):
    a, b = Vector(a), Vector(b)
    x, y, d = basis(b - a)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length)
    if bev:
        ring = [e for e in bm.edges if sum(len(f.verts) > 4 for f in e.link_faces) == 1]
        bmesh.ops.bevel(bm, geom=ring, offset=bev, segments=1, affect="EDGES")
    bm.transform(Matrix((x, y, d)).transposed().to_4x4())
    bm.transform(Matrix.Translation((a + b) / 2))
    if m:
        bm.transform(m)
    emit(node, bm, mat, cls, uv=uv)


def lathe(node, mat, base, axis, prof, seg=24, cls="atlas", m=None):
    """prof : [(rayon, hauteur)...] le long de axis."""
    x, y, d = basis(axis)
    base = Vector(base)
    bm = bmesh.new()
    rings = []
    for r, h in prof:
        if r < .01:
            rings.append([bm.verts.new(base + d * h)])
        else:
            rings.append([bm.verts.new(base + d * h + (x * math.cos(t) + y * math.sin(t)) * r) for t in [2 * math.pi * k / seg for k in range(seg)]])
    for p, q in zip(rings, rings[1:]):
        for k in range(seg):
            n = (k + 1) % seg
            vs = [p[k % len(p)], p[n % len(p)], q[n % len(q)], q[k % len(q)]]
            vs = list(dict.fromkeys(vs))
            if len(vs) > 2:
                bm.faces.new(vs)
    for rg in (rings[0], rings[-1]):
        if len(rg) > 2:
            bm.faces.new(rg)
    if m:
        bm.transform(m)
    emit(node, bm, mat, cls)


def poly(node, mat, pts, axis, lo, hi, bev=3, m=None, cls="atlas"):
    """Polygone 2D extrudé. axis 'y' : pts=(x,z) ; 'x' : pts=(y,z) ; 'z' : pts=(x,y)."""
    f = {"y": lambda a, b, t: (a, t, b), "x": lambda a, b, t: (t, a, b), "z": lambda a, b, t: (a, b, t)}[axis]
    bm = bmesh.new()
    lov = [bm.verts.new(f(a, b, lo)) for a, b in pts]
    hiv = [bm.verts.new(f(a, b, hi)) for a, b in pts]
    bm.faces.new(lov)
    bm.faces.new(hiv)
    n = len(pts)
    for k in range(n):
        bm.faces.new((lov[k], lov[(k + 1) % n], hiv[(k + 1) % n], hiv[k]))
    if bev:
        es = [e for e in bm.edges if e.calc_face_angle(0) > math.radians(50)]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.bevel(bm, geom=es, offset=bev, segments=1, affect="EDGES")
    if m:
        bm.transform(m)
    emit(node, bm, mat, cls)


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def spline(pts, step):
    p = [Vector(q) for q in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        n = max(2, int((p[i + 1] - p[i]).length / step))
        for k in range(n):
            t = k / n
            out.append(.5 * ((2 * p[i]) + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t
                             + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return out + [p[-2]]


def fillet(pts, r):
    """Polyligne aux angles arrondis."""
    p = [Vector(q) for q in pts]
    out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, v = a - b, c - b
        q = min(r, u.length * .45, v.length * .45)
        s, e = b + u.normalized() * q, b + v.normalized() * q
        out += [s, s * .5625 + b * .375 + e * .0625, s * .25 + b * .5 + e * .25, s * .0625 + b * .375 + e * .5625, e]
    return out + [p[-1]]


def tube(node, mat, pts, r, seg=8, step=60, cls=None, smooth=True, ribs=0, caps=True, m=None):
    """Tuyau le long d'une courbe. ribs > 0 : annelé, un anneau tous les `ribs` mm."""
    cls = cls or small(mat)
    path = spline(pts, ribs / 2 if ribs else step) if smooth else fillet(pts, r * 1.6)
    bm = bmesh.new()
    up, rings = None, []
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        if up is None:
            up = basis(d)[0]
        x = (up - d * up.dot(d)).normalized()
        up, y = x, d.cross(x)
        rr = r * (1.1 if ribs and i % 2 else 1 if not ribs else .92)
        rings.append([bm.verts.new(p + (x * math.cos(t) + y * math.sin(t)) * rr) for t in [2 * math.pi * q / seg for q in range(seg)]])
    for a, b in zip(rings, rings[1:]):
        for q in range(seg):
            n = (q + 1) % seg
            bm.faces.new((a[q], a[n], b[n], b[q]))
    if caps:
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1])
    if m:
        bm.transform(m)
    emit(node, bm, mat, cls, angle=65)


def bolts(node, pts, d, r=9, h=7, mat="alu"):
    d = Vector(d).normalized()
    for p in pts:
        p = Vector(p)
        bm = bmesh.new()
        x, y, _ = basis(d)
        lo = [bm.verts.new(p + (x * math.cos(t) + y * math.sin(t)) * r) for t in [math.pi / 3 * k for k in range(6)]]
        hi = [bm.verts.new(v.co + d * h) for v in lo]
        for k in range(6):
            bm.faces.new((lo[k], lo[(k + 1) % 6], hi[(k + 1) % 6], hi[k]))
        bm.faces.new(hi)
        emit(node, bm, mat, small(mat))


def decal(node, key, c, n, w, h, up=(0, 0, 1), off=2, m=None, crop=(0, 1), spin=0):
    c, n, up = Vector(c), Vector(n).normalized(), Vector(up)
    up = (up - n * up.dot(n)).normalized()
    if spin:
        up = Matrix.Rotation(math.radians(spin), 3, n) @ up
    right = up.cross(n)
    x, y, rw, rh = RECTS[key]
    u0, u1 = (x + rw * crop[0]) / ATLAS, (x + rw * crop[1]) / ATLAS
    v0, v1 = 1 - (y + rh) / ATLAS, 1 - y / ATLAS
    bm = bmesh.new()
    q = [(-1, -1, u0, v0), (1, -1, u1, v0), (1, 1, u1, v1), (-1, 1, u0, v1)]
    vs, uvs = [], {}
    for a, b, u, v in q:
        vt = bm.verts.new(c + n * off + right * (a * w / 2) + up * (b * h / 2))
        vs.append(vt)
        uvs[vt] = (u, v)
    bm.faces.new(vs)
    if m:
        bm.transform(m)
    emit(node, bm, "white", "decal", uv=lambda l: uvs[l.vert])


def wrap_decal(node, key, base, r, z0, z1, seg=16, crop=(0, 1), a0=0, a1=360):
    """Bande enroulée autour d'un tube vertical."""
    x, y, rw, rh = RECTS[key]
    bm, uvs = bmesh.new(), {}
    cols = []
    for k in range(seg + 1):
        t = math.radians(a0 + (a1 - a0) * k / seg)
        pair = []
        for z, s in ((z0, 0), (z1, 1)):
            vt = bm.verts.new((base[0] + r * math.cos(t), base[1] + r * math.sin(t), z))
            uvs[vt] = ((x + rw * (crop[0] + (crop[1] - crop[0]) * s)) / ATLAS, 1 - (y + rh * k / seg) / ATLAS)
            pair.append(vt)
        cols.append(pair)
    for p, q in zip(cols, cols[1:]):
        bm.faces.new((p[0], q[0], q[1], p[1]))
    emit(node, bm, "white", "decal", uv=lambda l: uvs[l.vert])


def perf_tube(node, a, b, r, seg=32, scale=.022, a0=0, a1=360):
    """Cylindre en tôle perforée (texture alpha), uv en mètres / scale."""
    a, b = Vector(a), Vector(b)
    x, y, d = basis(b - a)
    L = (b - a).length
    bm, uvs, cols = bmesh.new(), {}, []
    for k in range(seg + 1):
        t = math.radians(a0 + (a1 - a0) * k / seg)
        o = (x * math.cos(t) + y * math.sin(t)) * r
        pair = []
        for p, s in ((a, 0), (b, L)):
            vt = bm.verts.new(p + o)
            uvs[vt] = (s / 1000 / scale, math.radians(a0 + (a1 - a0) * k / seg) * r / 1000 / scale)
            pair.append(vt)
        cols.append(pair)
    for p, q in zip(cols, cols[1:]):
        bm.faces.new((p[0], q[0], q[1], p[1]))
    emit(node, bm, "alu", "perf", uv=lambda l: uvs[l.vert])


def mesh_panel(node, mat, o, u, v, U, V, pitch=52, r=2.6):
    """Treillis soudé : fils triangulaires dans le plan (o, u, v)."""
    o, u, v = Vector(o), Vector(u), Vector(v)
    n = u.cross(v)
    for d, w, L, W, s in ((u, v, U, V, 1), (v, u, V, U, -1)):
        k = pitch / 2
        while k < W:
            a = o + w * k + n * (s * r)
            bm = bmesh.new()
            ra = [bm.verts.new(a + (w * math.cos(t) + n * math.sin(t)) * r) for t in (0, 2.094, 4.189)]
            rb = [bm.verts.new(q.co + d * L) for q in ra]
            for i in range(3):
                bm.faces.new((ra[i], ra[(i + 1) % 3], rb[(i + 1) % 3], rb[i]))
            emit(node, bm, mat, small(mat), angle=180)
            k += pitch


def build_objects(scale=.001):
    """Crée les objets Blender depuis les tampons ; renvoie {(node, cls): objet}."""
    objs = {}
    for (node, cls), b in NODES.items():
        me = bpy.data.meshes.new(f"{node}_{cls}")
        o = ORIGIN.get(node, Vector((0, 0, 0)))
        me.from_pydata([tuple((v - o) * scale) for v in b["v"]], [], b["f"])
        ca = me.color_attributes.new("bc", "FLOAT_COLOR", "CORNER")
        pa = me.color_attributes.new("prm", "FLOAT_COLOR", "CORNER")
        uvl = me.uv_layers.new(name="UVMap")
        cs, ps, us = [], [], []
        for f, c, p, uv in zip(b["f"], b["c"], b["p"], b["uv"]):
            cs += [*c, 1] * len(f)
            ps += [*p, 1] * len(f)
            for q in uv:
                us += q
        ca.data.foreach_set("color", cs)
        pa.data.foreach_set("color", ps)
        uvl.data.foreach_set("uv", us)
        me.shade_smooth()
        sh = me.attributes.new("sharp_edge", "BOOLEAN", "EDGE") if "sharp_edge" not in me.attributes else me.attributes["sharp_edge"]
        sh.data.foreach_set("value", [frozenset(e.vertices) in b["sharp"] for e in me.edges])
        ob = bpy.data.objects.new(f"{node}_{cls}", me)
        ob.location = o * scale
        bpy.context.scene.collection.objects.link(ob)
        objs[(node, cls)] = ob
        if cls in ("atlas", "metal", "matte"):
            wn = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
            wn.keep_sharp = True
    return objs
