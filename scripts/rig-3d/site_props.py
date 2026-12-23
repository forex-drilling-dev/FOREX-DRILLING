"""Le chantier autour de la machine, d'après les photos de Singapour : boue rouge,
plaques d'acier, garde-corps tubulaires, cuve IBC, fût, tiges sur tréteaux."""
import math
import random

import bmesh
from mathutils import Matrix, Vector, noise

from kit import box, cyl, emit, lathe, part, rot
from rig import AXE, pipe

N = None
GX, GY = (-7600, 7600), (-6200, 6200)       # emprise du sol, texture 15,2 x 12,4 m


def guv(co):
    return ((co.x - GX[0]) / (GX[1] - GX[0]), (co.y - GY[0]) / (GY[1] - GY[0]))


HOLE = Vector((AXE, 0))     # trou de forage : la tige entre dans la boue, pas dans une plaque
HOLE_R = 86
PLATES = [  # cx, cy, longueur, largeur, angle : plaques de roulage, sans aucun recouvrement
    (-840, -800, 5280, 1500, .5), (-840, 800, 5280, 1500, -.4), (-4340, -150, 2400, 1520, 88),
    (1900, -2650, 3000, 1500, 7), (3600, 1000, 2400, 1520, 84)]


def outside(p, x, y):
    """Distance signée d'un point au bord d'une plaque (négative à l'intérieur)."""
    cx, cy, L, W, a = p
    t = math.radians(-a)
    u = (x - cx) * math.cos(t) - (y - cy) * math.sin(t)
    v = (x - cx) * math.sin(t) + (y - cy) * math.cos(t)
    return max(abs(u) - L / 2, abs(v) - W / 2)


def check_plates(gap=30):
    """Deux plaques superposées clignotent (même hauteur) ; la tige ne doit en percer aucune."""
    def corners(p):
        c, q = Vector(p[:2]), Matrix.Rotation(math.radians(p[4]), 2)
        return [c + q @ Vector((i * p[2] / 2, j * p[3] / 2)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    def apart(p, q):       # axe séparateur : plus grand écart entre les deux projections
        best = -1e9
        for a in (p[4], p[4] + 90, q[4], q[4] + 90):
            d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a))))
            u, v = [c.dot(d) for c in corners(p)], [c.dot(d) for c in corners(q)]
            best = max(best, min(v) - max(u), min(u) - max(v))
        return best
    for i, p in enumerate(PLATES):
        assert outside(p, *HOLE) > 2 * HOLE_R, f"plaque {i + 1} trop près du trou de forage"
        for j, q in enumerate(PLATES[:i]):
            assert apart(p, q) >= gap, f"plaques {j + 1} et {i + 1} : {apart(p, q):.0f} mm d'écart, minimum {gap}"


def height(x, y):
    h = noise.fractal(Vector((x / 900, y / 900, 3.1)), 1, 2, 4) * 34 + noise.noise(Vector((x / 2600, y / 2600, 9))) * 55
    r = math.hypot(x - HOLE.x, y - HOLE.y)
    for d in (*(outside(p, x, y) for p in PLATES), r - 260):
        k = min(1, max(0, (d + 40) / 420))
        h = h * k - 16 * (1 - k)
    if r < HOLE_R:
        return -420
    lump = .8 + .5 * noise.noise(Vector((x / 70, y / 70, 1.7)))         # bourrelet de déblais
    return h + 62 * lump * math.exp(-((r - 158) / 52) ** 2)


def ground():
    check_plates()
    bm = bmesh.new()
    nx, ny = 96, 78
    g = [[bm.verts.new((GX[0] + (GX[1] - GX[0]) * i / nx, GY[0] + (GY[1] - GY[0]) * j / ny, 0)) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    # Maille de 158 mm partout, 16 mm autour du trou
    near = {e for f in bm.faces if (f.calc_center_median().xy - HOLE).length < 420 for e in f.edges}
    bmesh.ops.subdivide_edges(bm, edges=list(near), cuts=9, use_grid_fill=True)
    for v in bm.verts:
        v.co.z = height(v.co.x, v.co.y)
    emit(None, bm, "concrete", "ground", angle=180, uv=lambda l: guv(l.vert.co))
    for cx, cy, L, W, a in PLATES:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            v.co = Vector((v.co.x * L, v.co.y * W, v.co.z * 26 - 9))
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=5, segments=1, affect="EDGES")
        bm.transform(Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(math.radians(a), 4, "Z"))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        emit(None, bm, "steel", "ground", uv=lambda l: guv(l.vert.co))


def rail(mat, posts, heights, over=260, feet=True):
    p = [Vector((*q, 0)) for q in posts]
    d0, d1 = (p[1] - p[0]).normalized(), (p[-1] - p[-2]).normalized()
    for h in heights:
        pts = [p[0] - d0 * over] + p + [p[-1] + d1 * over]
        for a, b in zip(pts, pts[1:]):
            cyl(N, mat, a + Vector((0, 0, h)), b + Vector((0, 0, h)), 24, seg=10)
    for q in p:
        cyl(N, mat, q + Vector((0, 0, 0)), q + Vector((0, 0, heights[-1] + 90)), 24, seg=10)
        if feet:
            box(N, mat, q.x - 45, q.x + 45, q.y - 260, q.y + 260, -6, 12, 3)
        for h in heights:
            box(N, "yellow" if mat == "blue" else mat, q.x - 40, q.x + 40, q.y - 40, q.y + 40, h - 38, h + 38, 9)


def ibc(x, y, a):
    m = rot("Z", a, (x, y, 0))
    for dy in (-430, 0, 430):
        box(N, "wood", x - 600, x + 600, y + dy - 60, y + dy + 60, 10, 110, 5, m)
    for k in range(6):
        box(N, "wood", x - 590 + k * 204, x - 470 + k * 204, y - 500, y + 500, 110, 132, 4, m)
    box(N, "tank", x - 565, x + 565, y - 465, y + 465, 140, 1120, 60, m, seg=3)
    lathe(N, "dark", (x, y, 1118), (0, 0, 1), [(110, 0), (110, 34), (0, 38)], 20, m=m)
    for z in (190, 420, 650, 880, 1110):
        for q in ((-600, -500, -600, 500), (600, -500, 600, 500), (-600, -500, 600, -500), (-600, 500, 600, 500)):
            cyl(N, "alu", (x + q[0], y + q[1], z), (x + q[2], y + q[3], z), 10, seg=6, cls="metal", m=m)
    for k in range(7):
        for s in (-1, 1):
            cyl(N, "alu", (x - 600 + k * 200, y + s * 500, 130), (x - 600 + k * 200, y + s * 500, 1112), 10, seg=6, cls="metal", m=m)
            if 0 < k < 6:
                cyl(N, "alu", (x + s * 600, y - 500 + k * 167, 130), (x + s * 600, y - 500 + k * 167, 1112), 10, seg=6, cls="metal", m=m)
    cyl(N, "dark", (x + 565, y - 100, 200), (x + 650, y - 100, 200), 45, seg=16, m=m)


def drum(x, y):
    prof = [(0, 0), (290, 0), (300, 10), (292, 20), (292, 290), (303, 300), (292, 310), (292, 580), (303, 590), (292, 600), (292, 860), (302, 870), (302, 884), (285, 884), (285, 872), (0, 872)]
    lathe(N, "drum", (x, y, 0), (0, 0, 1), prof, 32)
    lathe(N, "yellow", (x + 40, y - 30, 872), (0, 0, 1), [(0, 0), (120, 0), (165, 170), (176, 170), (176, 182), (158, 182), (112, 14), (0, 14)], 26)
    cyl(N, "steel", (x - 120, y + 120, 870), (x - 120, y + 120, 1130), 70, seg=18)


def trestles(x, y, a):
    m = rot("Z", a, (x, y, 0))
    for dx in (-900, 900):
        X = x + dx
        cyl(N, "blue", (X, y - 420, 520), (X, y + 420, 520), 28, seg=10, m=m)
        for s in (-1, 1):
            for q in (-230, 230):
                cyl(N, "blue", (X, y + s * 340, 515), (X + q, y + s * 420, 0), 22, seg=8, m=m)
            cyl(N, "blue", (X, y + s * 420, 510), (X, y + s * 420, 690), 24, seg=10, m=m)
    r = random.Random(4)
    for row, n in ((0, 7), (1, 6), (2, 3)):
        for k in range(n):
            p = [Vector((x + s * 1500 + r.uniform(-70, 70), y - 330 + k * 105 + row * 52, 600 + row * 91)) for s in (-1, 1)]
            pipe(N, m @ p[0], m @ p[1], 50, r.choice(("rod", "rust", "rod")))


def sandbags():
    r = random.Random(7)
    for k, (x, y, z, a) in enumerate(((2720, 980, 50, 20), (3080, 1160, 45, -12), (2880, 1080, 165, 40), (2620, 1330, 50, 70), (3000, -1000, 45, 100), (2800, -1240, 45, 60))):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1)
        for v in bm.verts:
            c = v.co
            f = 1 + .12 * noise.noise(c * 2 + Vector((k * 5, 0, 0)))
            v.co = Vector((math.copysign(abs(c.x) ** .6, c.x) * 300 * f, math.copysign(abs(c.y) ** .7, c.y) * 190 * f, c.z * 78 * f + 14 * noise.noise(c * 4)))
        bm.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, "Z"))
        emit(N, bm, "bag", "matte", angle=180)


def build():
    import kit
    kit.PAL.update(bag=("#9C8F78", .9, 0, .7))
    with part("ground", parent="site"):
        ground()
    # Un nœud par objet : RigExplorer efface ceux qui passent devant la caméra
    with part("fence_red", parent="site"):
        rail("barrier", [(5450, -2700), (5560, -1300), (5650, 100), (5780, 1500)], (520, 1000))
    with part("fence_blue", parent="site"):
        rail("blue", [(-4700, 3350), (-2700, 3420), (-700, 3480), (1300, 3560), (3300, 3600)], (520, 1040))
    with part("water_tank", parent="site"):
        ibc(-3650, 2050, 8)
    with part("drum", parent="site"):
        drum(-3950, 780)
    with part("rod_trestles", parent="site"):
        trestles(1500, 2640, 4)
    with part("sandbags", parent="site"):
        sandbags()
