"""Foreuse Boart Longyear LX6 aux couleurs Forex Drilling. Cotes en millimètres.

Repère : x vers l'avant (mât), y vers la gauche, z vers le haut, origine au sol au
centre du train de chenilles. Cotes relevées sur les élévations de la fiche LX6
(DB525) : hauteur 8103, largeur 1900 à 2000, entraxe 1715. Détails et livrée d'après
les 25 photos de chantier.
"""
import math

from mathutils import Matrix, Vector

from kit import (arc, bolts, box, cyl, decal, lathe, mesh_panel, part, perf_tube, poly,
                 rot, tube, wrap_decal)

S = None            # pièce en cours, voir kit.part et build()
AXE = 2050          # axe de forage
MAST_PIVOT = (1190, 0, 1400)        # axe de relevage du mât
CAGE_HINGE = (2360, 250, 1650)      # charnière de la porte, au droit de son contacteur
CHAIN = dict(x=1797, r=282, fixed=4650, moving=5400, apex=6490, pitch=130)


def crawler(s):
    y0, y1 = (650, 950) if s > 0 else (-950, -650)
    yc = s * 800
    # Enveloppe convexe galet + barbotin + rouleau porteur
    pts = [(858 + 222 * math.cos(t), 266 + 222 * math.sin(t)) for t in [math.radians(a) for a in range(0, 360, 4)]]
    pts += [(-835 + 222 * math.cos(t), 266 + 222 * math.sin(t)) for t in [math.radians(a) for a in range(0, 360, 4)]]
    pts += [(60, 556), (-60, 556)]
    pts = sorted(set(pts))

    def half(p):
        h = []
        for q in p:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        return h[:-1]
    hull = half(pts) + half(pts[::-1])
    L = [math.dist(a, b) for a, b in zip(hull, hull[1:] + hull[:1])]
    n = 38
    pitch = sum(L) / n
    for k in range(n):
        d, i = (k + .5) * pitch, 0
        while d > L[i]:
            d -= L[i]
            i += 1
        a, b = hull[i], hull[(i + 1) % len(hull)]
        t = d / L[i]
        px, pz = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        # tangente lissée
        a2, b2 = hull[i - 1], hull[(i + 2) % len(hull)]
        tx, tz = b2[0] - a2[0], b2[1] - a2[1]
        ln = math.hypot(tx, tz)
        tx, tz = tx / ln, tz / ln
        # repère du patin : X tangente, Z vers l'extérieur
        m = Matrix(((tx, 0, tz, px), (0, 1, 0, yc), (tz, 0, -tx, pz), (0, 0, 0, 1)))
        h = pitch / 2 - 3
        box(S, "track", -h, h, -150, 150, 0, 12, 3, m)
        for g, gh in ((-h + 8, 34), (0, 26), (h - 8, 26)):
            box(S, "track", g - 6, g + 6, -150, 150, 10, gh, 2, m)
        for w in (-48, 48):
            box(S, "dark", -h - 8, h + 8, w - 14, w + 14, -42, 0, 0, m)
    # Galet tendeur, barbotin, rouleaux
    for x, r in ((858, 178),):
        lathe(S, "dark", (x, yc - 45, 266), (0, 1, 0), [(0, 0), (60, 0), (70, 18), (r - 30, 18), (r, 0), (r, 90), (r - 30, 72), (70, 72), (60, 90), (0, 90)], 32)
    lathe(S, "dark", (-835, yc - 25, 266), (0, 1, 0), [(0, 0), (182, 0), (182, 50), (0, 50)], 26)
    for k in range(13):
        t = 2 * math.pi * k / 13
        box(S, "steel", 170, 206, -22, 22, -20, 20, 5, Matrix.Translation(Vector((-835, yc, 266))) @ Matrix.Rotation(t, 4, "Y"))
    o = s * 1
    f = yc + o * 25
    lathe(S, "black", (-835, f, 266), (0, o, 0), [(150, 0), (150, 70), (128, 88), (110, 88), (104, 112), (40, 118), (0, 118)], 28)
    bolts(S, [(-835 + 129 * math.cos(t), f + o * 80, 266 + 129 * math.sin(t)) for t in [2 * math.pi * k / 14 for k in range(14)]], (0, o, 0), 9, 14)
    lathe(S, "dark", (858, yc + o * 45, 266), (0, o, 0), [(62, 0), (62, 26), (40, 34), (0, 34)], 20)
    for x in range(-560, 641, 200):
        lathe(S, "steel", (x, yc - 95, 118), (0, 1, 0), [(30, 0), (72, 6), (72, 34), (56, 40), (56, 150), (72, 156), (72, 184), (30, 190)], 16)
    cyl(S, "steel", (0, yc - 70, 478), (0, yc + 70, 478), 38, seg=14)
    # Longeron
    poly(S, "black", [(-640, 190), (-600, 168), (660, 168), (700, 200), (700, 330), (640, 372), (-560, 372), (-640, 330)], "y", yc - 92, yc + 92, 6)
    poly(S, "black", [(-560, 205), (560, 205), (590, 240), (590, 310), (540, 350), (-560, 350)], "y", yc + o * 92, yc + o * 104, 3)
    box(S, "black", 690, 830, yc - 78, yc - 58, 225, 307, 4)
    box(S, "black", 690, 830, yc + 58, yc + 78, 225, 307, 4)
    box(S, "alu", 40, 150, *sorted((yc + o * 103, yc + o * 107)), 245, 325, 1)
    box(S, "black", -90, 90, yc - 60, yc + 60, 370, 452, 8)
    bolts(S, [(x, yc + o * 103, z) for x in (-520, -300, 330, 530) for z in (230, 326)], (0, o, 0), 10, 9)


def chassis():
    for x in (-420, 300):
        box(S, "black", x, x + 170, -660, 660, 300, 560, 10)
    box(S, "black", -900, 1000, -420, 420, 420, 600, 12)
    for s in (-1, 1):
        a, b = sorted((s * 880, s * 960))
        box(S, "black", -1500, 1330, a, b, 590, 730, 6)
        a, b = sorted((s * 958, s * 966))
        box(S, "black", -1420, 1250, a, b, 612, 708, 2)     # âme du profilé
    box(S, "black", -1480, 1310, -890, 890, 706, 736, 3)    # plancher
    box(S, "black", -1610, -1480, -960, 960, 585, 735, 8)   # traverse arrière
    box(S, "black", 1300, 1420, -960, 960, 578, 735, 8)     # traverse avant
    box(S, "black", 1418, 1436, -507, 500, 397, 700, 5)
    for y, w in ((770, 260), (300, 290), (-420, 250), (-815, 230)):
        decal(S, "stripes", (-1611, y, 660), (-1, 0, 0), w, 108, crop=(0, .42))
    for y in (-730, 730):
        decal(S, "stripes", (1421, y, 657), (1, 0, 0), 400, 108, crop=(0, .5))
    for y in (585, 115, -255, -640):
        lathe(S, "dark", (-1611, y, 665), (-1, 0, 0), [(40, 0), (40, 16), (24, 20), (0, 14)], 16)
        bolts(S, [(-1611, y + a, 665 + b) for a in (-42, 42) for b in (-46, 46)], (-1, 0, 0), 7, 6)
    # Manilles de levage
    for x, y, d in ((-1625, 880, -1), (-1625, -905, -1), (1390, 975, 0), (1390, -975, 0)):
        nx, ny = (d, 0) if d else (0, 1 if y > 0 else -1)
        px, py = (0, 1) if d else (1, 0)
        c = Vector((x, y, 640))
        arcp = [c + Vector((px * a, py * a, b)) + Vector((nx, ny, 0)) * 26 for a, b in ((-24, 20), (-34, -30), (-24, -72), (0, -86), (24, -72), (34, -30), (24, 20))]
        tube(S, "red", arcp, 11, 8, 20)
        cyl(S, "red", c + Vector((-px * 42, -py * 42, 20)) + Vector((nx, ny, 0)) * 26, c + Vector((px * 42, py * 42, 20)) + Vector((nx, ny, 0)) * 26, 12, seg=10, cls="matte")
        if d:
            decal(S, "tag", c + Vector((-46, 30, -130)), (-1, 0, 0), 62, 108)
    # Boîte de remorquage, crochet mandrin
    box(S, "black", -1790, -1600, -245, -95, 580, 725, 8)
    for z in (590, 690):
        poly(S, "red", [(-1780, -240), (-1850, -230), (-1880, -200), (-1880, -140), (-1850, -110), (-1780, -100)], "z", z, z + 24, 4)
    box(S, "red", -1800, -1784, -250, -90, 575, 730, 4)
    cyl(S, "red", (-1845, -170, 560), (-1845, -170, 760), 17, seg=12)
    bolts(S, [(-1800, y, z) for y in (-235, -105) for z in (592, 712)], (-1, 0, 0), 9, 8, "alu")


def jack(x, y, front):
    box(S, "black", x - 82, x + 82, y - 78, y + 78, 562, 738, 7)
    s = 1 if y > 0 else -1
    bolts(S, [(x + a, y + s * 78, z) for a in (-62, 62) for z in (590, 650, 710)], (0, s, 0), 9, 8)
    top = 1330
    cyl(S, "black", (x, y, 390), (x, y, top), 52, seg=22, bev=4)
    cyl(S, "black", (x, y, 372), (x, y, 420), 58, seg=22, bev=3)
    cyl(S, "alu", (x, y, 50), (x, y, 395), 37, seg=18)
    lathe(S, "yellow", (x, y, 2), (0, 0, 1), [(0, 0), (118, 0), (118, 16), (52, 34), (46, 62), (0, 66)], 26)
    d = -1 if not front else 1
    a0 = 90 if d < 0 else -90
    wrap_decal(S, "stripes", (x, y), 54, 760, 1250, 14, (0, .9), a0 + 10, a0 + 170)
    box(S, "black", x - 30, x + 30, y - 30, y + 30, top, top + 46, 5)
    cyl(S, "alu", (x, y, top + 40), (x + d * 80, y, top + 40), 13, seg=8, cls="metal")
    tube(S, "hose", [(x + d * 70, y, top + 40), (x + d * 120, y, top), (x + d * 110, y + s * -30, top - 180), (x + d * 66, y - s * 40, 900), (x + d * 60, y - s * 60, 740)], 11, 6, 70)
    box(S, "alu", x - 26, x + 26, y + s * 50 - 12, y + s * 50 + 12, 1080, 1180, 4)


def powerpack():
    # Capot principal
    box(S, "white", -1440, -520, -640, 610, 735, 1598, 10)
    for y0, y1, z0, z1 in ((-610, 580, 892, 1560), (-610, 580, 760, 880)):
        box(S, "white", -1447, -1438, y0, y1, z0, z1, 3)
    bolts(S, [(-1447, y, z) for y in (-585, 555) for z in (915, 1535)], (-1, 0, 0), 13, 8, "dark")
    box(S, "white", -1430, -530, -650, -638, 1200, 1570, 3)
    bolts(S, [(x, -650, 1545) for x in range(-1400, -540, 140)], (0, -1, 0), 6, 4)
    # Couvercle, tôles, anneaux
    box(S, "white", -1452, -508, -652, 622, 1590, 1622, 6)
    bolts(S, [(x, y, 1622) for x in range(-1410, -540, 170) for y in (-625, 595)], (0, 0, 1), 6, 4)
    for y0, y1 in ((-540, -210), (-60, 330)):
        poly(S, "white", [(y0, 1622), (y0, 1654), (y0 + 14, 1654), (y0 + 14, 1634), (y1 - 14, 1634), (y1 - 14, 1654), (y1, 1654), (y1, 1622)], "x", -1390, -560, 0)
    for x in (-1400, -560):
        for y in (-590, 560):
            cyl(S, "alu", (x, y, 1620), (x, y, 1640), 15, seg=10, cls="metal")
            tube(S, "alu", [(x + 22 * math.cos(t), y, 1664 + 22 * math.sin(t)) for t in [2 * math.pi * k / 10 for k in range(11)]], 6, 6, smooth=False)
    # Réservoir latéral gauche, flanc arrondi
    prof = [(604, 1604), (700, 1604)] + arc(700, 1450, 154, 88, 2, 9) + [(854, 1160), (846, 1120), (700, 985), (604, 985)]
    poly(S, "white", prof, "x", -1425, -520, 6)
    box(S, "white", -1432, -513, 600, 858, 1068, 1080, 3)
    bolts(S, [(x, 700, 1604) for x in range(-1390, -540, 160)], (0, 0, 1), 6, 4)
    poly(S, "white", [(-1290, 737), (-1240, 960), (-660, 960), (-610, 737)], "y", 610, 690, 4)
    lathe(S, "dark", (-975, 688, 855), (0, 1, 0), [(96, 0), (96, 24), (74, 30), (74, 14), (0, 14)], 22)
    bolts(S, [(-975 + 85 * math.cos(t), 714, 855 + 85 * math.sin(t)) for t in [2 * math.pi * k / 8 for k in range(8)]], (0, 1, 0), 8, 7)
    for k in range(4):
        tube(S, "hose", [(-560, 700, 830 + k * 34), (-760, 800 + k * 10, 800 + k * 30), (-1040, 830 + k * 6, 790 + k * 26), (-1330, 760, 850 + k * 30), (-1440, 660, 900 + k * 20)], 19 - k * 2, 8, 80)
    decal(S, "caution", (-690, 854, 1315), (0, 1, 0), 215, 280)
    decal(S, "sheet", (-935, 854, 1385), (0, 1, 0), 200, 140)
    decal(S, "sheet", (-935, 854, 1235), (0, 1, 0), 200, 140)
    decal(S, "safe", (-1160, 854, 1330), (0, 1, 0), 170, 216)
    # Prise d'air arrière, logo
    x0 = -1446
    prof = [(x0, 948), (x0 - 200, 948), (x0 - 200, 1310)] + arc(x0 - 60, 1310, 140, 178, 92, 8) + [(x0, 1450)]
    poly(S, "white", prof, "y", -590, -100, 6)
    decal(S, "forex", (x0 - 200, -345, 1235), (-1, 0, 0), 440, 185)
    for i in range(16):
        for j in range(3):
            y, z = -570 + i * 30, 962 + j * 26
            box(S, "dark", x0 - 203, x0 - 199, y, y + 20, z, z + 17, 0)
    for y in (-420, -300):
        box(S, "cleanwhite", x0 - 208, x0 - 198, y - 38, y + 38, 1052, 1122, 5)
        cyl(S, "dark", (x0 - 212, y - 18, 1088), (x0 - 212, y + 18, 1096), 5, seg=6, cls="matte")
    box(S, "grey", x0 - 6, x0, -560, -490, 765, 870, 2)
    # Échappement sous tôle perforée
    a, b = (-1500, -770, 1385), (-775, -770, 1385)
    cyl(S, "steel", (-1470, -770, 1385), (-810, -770, 1385), 118, seg=24, bev=12)
    perf_tube(S, a, b, 168)
    for x in (a[0], b[0]):
        lathe(S, "alu", (x - 8, -770, 1385), (1, 0, 0), [(170, 0), (174, 0), (174, 16), (170, 16)], 32)
    lathe(S, "steel", (b[0] - 4, -770, 1385), (1, 0, 0), [(0, 0), (120, 0), (168, 2), (168, 6), (0, 6)], 28)
    tube(S, "steel", [(-1480, -770, 1385), (-1580, -770, 1390), (-1625, -770, 1450), (-1630, -770, 1610)], 52, 14, 40, cls="atlas")
    perf_tube(S, (-1625, -770, 1195), (-1625, -770, 1585), 128, 28)
    for z in (1195, 1577):
        lathe(S, "alu", (-1625, -770, z), (0, 0, 1), [(128, 0), (133, 0), (133, 9), (128, 9)], 28)
    box(S, "white", -1100, -1060, -760, -640, 1195, 1240, 4)
    cyl(S, "oldred", (-1600, -905, 1202), (-520, -905, 1202), 11, seg=10)
    # Coffre à outils Forex
    box(S, "white", -1370, -560, -962, -470, 748, 1190, 9)
    box(S, "white", -1350, -580, -970, -958, 768, 1172, 4)
    bolts(S, [(x, -962, 1181) for x in (-1330, -1148, -965, -782, -600)], (0, -1, 0), 5, 3)
    decal(S, "forex", (-955, -970, 1040), (0, -1, 0), 400, 168)
    decal(S, "ppe", (-947, -970, 875), (0, -1, 0), 738, 103)
    for x in (-1310, -640):
        lathe(S, "rubber", (x, -970, 1120), (0, -1, 0), [(12, 0), (12, 14), (27, 18), (27, 34), (0, 38)], 8, cls="matte")
    # Gyrophare
    lathe(S, "rubber", (-810, -505, 1622), (0, 0, 1), [(80, 0), (80, 12), (62, 56), (58, 66), (0, 66)], 24, cls="matte")
    lathe("beacon", "amber", (-810, -505, 1688), (0, 0, 1), [(56, 0), (54, 40), (52, 108), (40, 128), (0, 134)], 24, cls="beacon")
    # Extincteur
    e = (-690, -735)
    lathe(S, "red", (*e, 1215), (0, 0, 1), [(0, 0), (60, 0), (68, 12), (68, 330), (56, 366), (24, 384), (0, 384)], 22)
    lathe(S, "dark", (*e, 1598), (0, 0, 1), [(20, 0), (20, 34), (0, 36)], 10, cls="matte")
    box(S, "dark", e[0] - 70, e[0] + 20, e[1] - 9, e[1] + 9, 1632, 1646, 3, cls="matte")
    for z in (1290, 1470):
        lathe(S, "dark", (*e, z), (0, 0, 1), [(69, 0), (71, 0), (71, 24), (69, 24)], 22, cls="matte")
    box(S, "red", e[0] - 80, e[0] + 80, -668, -640, 1190, 1600, 3)
    tube(S, "rubber", [(e[0] + 15, e[1], 1615), (e[0] + 95, e[1] - 10, 1570), (e[0] + 92, e[1] - 20, 1400), (e[0] + 78, e[1] - 20, 1260)], 9, 6)
    # Récepteur de télécommande
    box(S, "amber", -545, -415, -905, -800, 1255, 1430, 8)
    box(S, "red", -520, -440, -800, -770, 1090, 1180, 3)
    cyl(S, "rubber", (-450, -850, 1430), (-450, -850, 1560), 7, seg=6, cls="matte")
    box(S, "white", -430, -380, -830, -790, 740, 1430, 4)


def cabinet():
    """Pupitre moteur et hydraulique, flanc droit."""
    box(S, "white", 80, 1178, -950, -563, 1065, 1450, 6)
    box(S, "white", -336, 80, -950, -563, 1065, 1450, 6)
    box(S, "white", -346, 1188, -960, -553, 1446, 1458, 3)
    box(S, "dark", 77, 83, -953, -945, 1070, 1446, 0)
    bolts(S, [(x, -950, z) for x in range(130, 1170, 170) for z in (1085, 1432)], (0, -1, 0), 6, 4)
    bolts(S, [(1178, y, z) for y in (-925, -760, -590) for z in (1085, 1430)], (1, 0, 0), 6, 4)
    # Tableau moteur
    box(S, "cleanwhite", -300, 40, -962, -948, 1090, 1425, 4)
    decal(S, "panel", (-130, -962, 1257), (0, -1, 0), 312, 322)
    for x, z in ((-232, 1300), (-172, 1310), (-116, 1310)):
        lathe(S, "rubber", (x, -962, z), (0, -1, 0), [(15, 0), (15, 16), (9, 24), (0, 24)], 10, cls="matte")
    # Pieds et vannes sous le tableau
    for x in (-336, 45):
        for y in (-950, -600):
            box(S, "white", x, x + 35, y, y + 35, 735, 1068, 3)
    box(S, "white", -336, 80, -950, -925, 895, 925, 3)
    box(S, "white", -336, 80, -600, -575, 895, 925, 3)
    for k in range(6):
        box(S, "grey" if k % 2 else "alu", -285 + k * 52, -245 + k * 52, -850, -690, 950, 1045, 4)
        cyl(S, "alu", (-265 + k * 52, -770, 940), (-265 + k * 52, -770, 900), 11, seg=8, cls="metal")
    box(S, "amber", -330, -300, -955, -925, 905, 1000, 4)
    cyl(S, "amber", (-300, -965, 905), (90, -965, 905), 12, seg=10, cls="matte")
    for k in range(5):
        tube(S, "hose", [(-265 + k * 60, -760, 905), (-250 + k * 58, -820, 840), (-200 + k * 50, -780, 770), (-140 + k * 60, -650, 748)], 13, 6)
    # Instruments
    for x, z, r in ((150, 1385, 40), (245, 1385, 40), (600, 1190, 46)):
        lathe(S, "alu", (x, -950, z), (0, -1, 0), [(r + 4, 0), (r + 4, 16), (r - 4, 18), (r - 4, 12), (0, 12)], 22, cls="metal")
        decal(S, "gauge", (x, -962, z), (0, -1, 0), r * 1.9, r * 1.9, off=1)
    for x, z in ((190, 1300), (300, 1425), (470, 1430), (560, 1340), (700, 1290), (740, 1395), (850, 1390), (960, 1300), (1110, 1395), (1120, 1130)):
        box(S, "grey", x, x + 38, -953, -949, z - 36, z - 4, 0)
    lathe(S, "rubber", (140, -950, 1125), (0, -1, 0), [(16, 0), (16, 20), (30, 26), (30, 44), (0, 48)], 12, cls="matte")
    cyl(S, "alu", (800, -950, 1350), (800, -985, 1350), 14, seg=10, cls="metal")
    cyl(S, "alu", (800, -980, 1355), (775, -985, 1250), 9, seg=8, cls="metal")
    box(S, "grey", 1010, 1110, -1000, -950, 1250, 1335, 6)
    lathe(S, "red", (1085, -1000, 1292), (0, -1, 0), [(14, 0), (14, 10), (24, 14), (22, 28), (0, 32)], 14, cls="matte")
    decal(S, "db", (930, -950, 1165), (0, -1, 0), 105, 138)
    lathe(S, "alu", (1080, -950, 1395), (0, -1, 0), [(24, 0), (24, 12), (13, 14), (13, 50), (0, 52)], 12, cls="metal")
    for z in (1120, 1165):
        tube(S, "amber", [(395, -950, z), (395, -1040, z), (430, -1060, z), (640, -1060, z), (675, -1040, z), (675, -950, z)], 11, 8, 50)
    # Niveau à bulle posé sur le dessus
    box(S, "yellow", 760, 1160, -930, -905, 1458, 1518, 4)
    # Levier en bout de pupitre
    cyl(S, "alu", (1178, -700, 1300), (1215, -700, 1300), 16, seg=10, cls="metal")
    cyl(S, "white", (1205, -700, 1310), (1240, -790, 1130), 13, seg=8, cls="matte")
    # Faisceaux sous le pupitre
    for k in range(9):
        j = k * 17
        tube(S, "hose", [(160 + j * 2, -640 - j, 1075), (240 + j * 2, -790 - j * .8, 960 - j * .5), (520 + j, -900 - j * .2, 850 - j * .3), (880, -900 - j * .2, 850 - j * .2), (1130, -900 - j * .3, 900 - j * .1), (1330, -960 - j * .5, 930 - j * .2), (1470, -1060 - j, 930)], 14, 7, 70)


def console():
    """Pupitre de forage sur bras pivotant, plaque LX6 côté avant."""
    cyl(S, "white", (1260, -960, 735), (1260, -960, 1010), 42, seg=20, bev=4)
    cyl(S, "white", (1260, -960, 990), (1260, -960, 1025), 70, seg=22, bev=4)
    m = rot("Z", -9, (1520, -1010, 0))
    box(S, "white", 1240, 1560, -1090, -1030, 930, 985, 5)
    box(S, "white", 1500, 1560, -1090, -1000, 900, 990, 5, m)
    y0, y1 = -1990, -1060
    prof = [(1395, 905), (1735, 905), (1735, 1190), (1690, 1200), (1650, 1196), (1395, 1062)]
    poly(S, "white", prof, "y", y0, y1, 6, m)
    decal(S, "plate", (1735, -1595, 1050), (1, 0, 0), 560, 221, m=m)
    tube(S, "rubber", [(1737, -1170, 1120), (1775, -1170, 1115), (1780, -1170, 1050), (1775, -1170, 985), (1737, -1170, 980)], 11, 8, 30, m=m)
    n = Vector((-134, 0, 255)).normalized()
    up = Vector((255, 0, 134)).normalized()
    c = Vector((1522, -1525, 1129))
    decal(S, "console", c, n, 900, 250, up=up, m=m)
    side = Vector((0, -1, 0))

    def on(a, b, h):
        return c + side * a + up * b + n * h
    for k in range(5):
        a = -345 + k * 46
        for dx in (0,):
            cyl(S, "alu", on(a, -10, 0), on(a, 14, 85), 5, seg=6, cls="metal", m=m)
            cyl(S, "rubber", on(a, 12, 76), on(a, 22, 118), 11, seg=8, cls="matte", m=m)
        cyl(S, "rubber", on(a, -10, 0), on(a, -6, 26), 17, 9, seg=8, cls="matte", m=m)
    for k in range(4):
        for j in range(2):
            cyl(S, "rubber", on(105 + k * 46, -34 + j * 60, 0), on(105 + k * 46, -34 + j * 60, 44), 13, 10, seg=8, cls="matte", m=m)
    cyl(S, "rubber", on(230, 20, 0), on(236, 40, 95), 12, seg=8, cls="matte", m=m)
    box(S, "yellow", 1386, 1396, -1450, -1360, 940, 1030, 2, m, cls="matte")
    lathe(S, "red", (1386, -1405, 985), (-1, 0, 0), [(15, 0), (15, 14), (30, 18), (27, 38), (0, 42)], 16, cls="matte", m=m)
    lathe(S, "rubber", (1395, -1800, 985), (-1, 0, 0), [(14, 0), (14, 14), (22, 18), (22, 34), (0, 36)], 10, cls="matte", m=m)
    tube(S, "amber", [(1660, y1 + 10, 1185), (1500, y1 + 45, 1130), (1340, y1 + 40, 1040), (1325, y1 - 40, 930), (1325, -1525, 915), (1325, y0 + 40, 930), (1340, y0 - 40, 1040), (1500, y0 - 45, 1130), (1660, y0 - 10, 1185)], 14, 10, 70, m=m)


def mast_support():
    """Chevalet fixé au châssis : porte l'axe de relevage du mât."""
    for s in (-1, 1):
        poly(S, "white", [(1230, 735), (1230, 1470), (1180, 1500), (1110, 1470), (930, 1230), (700, 1010), (640, 735)], "y", *sorted((s * 232, s * 262)), 5)
        lathe(S, "white", (MAST_PIVOT[0], s * 262, MAST_PIVOT[2]), (0, s, 0), [(62, 0), (62, 22), (34, 26), (34, 40), (0, 40)], 20)
        box(S, "white", 1170, 1230, *sorted((s * 262, s * 420)), 760, 1120, 6)
        bolts(S, [(870 + k * 75, s * 262, 900 + k * 52) for k in range(5)], (0, s, 0), 11, 9)
    box(S, "white", 640, 1230, -232, 232, 735, 775, 5)


def tilt_barrels():
    for s in (-1, 1):
        cyl(S, "white", (840, s * 292, 1000), (1010, s * 292, 1310), 56, seg=20, bev=5)


def tilt_rods():
    for s in (-1, 1):
        cyl(S, "chrome", (1010, s * 292, 1310), (1120, s * 292, 1550), 30, seg=16, cls="metal")
        lathe(S, "white", (1125, s * 325, 1610), (0, -s, 0), [(0, 0), (52, 0), (52, 62), (0, 62)], 18)


def mast():
    for s in (-1, 1):
        poly(S, "white", [(1230, 1690), (1100, 1690), (1062, 1655), (1062, 1575), (1100, 1545), (1230, 1545)], "y", *sorted((s * 205, s * 235)), 4)
        lathe(S, "alu", (1125, s * 340, 1610), (0, -s, 0), [(0, 0), (24, 0), (24, 130), (0, 130)], 12, cls="metal")
    # Mât inférieur : deux flasques et traverses
    for s in (-1, 1):
        a, b = sorted((s * 172, s * 205))
        box(S, "white", 1246, 1440, a, b, 790, 2960, 6)
        bolts(S, [(1415, s * 205, z) for z in range(2350, 2951, 100)], (0, s, 0), 10, 8)
    for z, h in ((800, 130), (1230, 95), (1560, 120), (2030, 95), (2290, 440), (2850, 110)):
        box(S, "white", 1240, 1262, -178, 178, z, z + h, 5)
    box(S, "dark", 1425, 1440, -172, 172, 790, 2960, 0)
    cyl(S, "white", (1340, 0, 830), (1340, 0, 2900), 48, seg=22, bev=4)
    cyl(S, "chrome", (1340, 0, 2900), (1340, 0, 4110), 29, seg=18, cls="metal")
    lathe(S, "white", (1340, 0, 2890), (0, 0, 1), [(0, 0), (60, 0), (60, 50), (34, 62), (0, 62)], 22)
    # Bras latéraux
    for s in (-1, 1):
        cyl(S, "white", (1330, s * 205, 2895), (1330, s * 520, 2895), 40, seg=20, bev=4)
        cyl(S, "white", (1330, s * 520, 2895), (1330, s * 535, 2895), 48, seg=20, bev=3)
        tube(S, "alu", [(1330, s * 505, 2935), (1330, s * 505, 2985), (1330, s * 540, 3010), (1330, s * 560, 2980)], 9, 6, 30)
    # Treuil principal
    w = (1060, 20, 2510)
    for y in (-130, 170):
        poly(S, "white", [(1240, 2330), (1240, 2730), (1190, 2730), (1010, 2570), (1010, 2440), (1190, 2330)], "y", y - 9, y + 9, 4)
        lathe(S, "white", (w[0], y - 8, w[2]), (0, 1, 0), [(0, 0), (182, 0), (182, 14), (0, 14)], 30)
    cyl(S, "steel", (w[0], -122, w[2]), (w[0], 162, w[2]), 104, seg=24)
    for k in range(17):
        y = -112 + k * 16
        lathe(S, "alu", (w[0], y, w[2]), (0, 1, 0), [(126, 0), (134, 5), (134, 10), (126, 15)], 22, cls="metal")
    cyl(S, "grey", (w[0], -140, w[2]), (w[0], -270, w[2]), 78, seg=20, bev=8)
    box(S, "dark", w[0] - 60, w[0] + 60, -330, -270, w[2] - 60, w[2] + 60, 8)
    cyl(S, "alu", (w[0], 170, w[2]), (w[0], 215, w[2]), 40, seg=16)
    cyl(S, "white", (1000, -130, 2690), (1000, 170, 2690), 20, seg=12)
    # Mât coulissant
    box(S, "white", 1440, 1600, -150, 150, 560, 6520, 7)
    for s in (-1, 1):
        a, b = sorted((s * 108, s * 152))
        box(S, "steel", 1598, 1628, a, b, 580, 6500, 4)
        a, b = sorted((s * 150, s * 160))
        box(S, "white", 1452, 1588, a, b, 3300, 5760, 3)
        bolts(S, [(x, s * 160, z) for x in (1470, 1570) for z in range(3350, 5760, 200)], (0, s, 0), 9, 7)
        for z in (3390, 3470, 5870, 5990, 6090, 2670, 2510, 2440):
            cyl(S, "dark", (1520, s * 149, z), (1520, s * 151.5 if z < 3300 or z > 5760 else s * 161, z), 22, seg=12, cls="matte")
        tube(S, "alu", [(1480, s * 150, 6100), (1440, s * 215, 6090), (1440, s * 225, 5990), (1440, s * 215, 5900), (1480, s * 150, 5890)], 11, 8, 40)
    # Chaîne d'avance dans l'âme du mât
    box(S, "dark", 1599, 1603, -106, 106, 580, 6500, 0)
    for k in range(116):
        z = 600 + k * 51
        box(S, "steel", 1603, 1617, -26, 26, z, z + 30, 0, cls="metal")
        box(S, "dark", 1603, 1621, -36, -28, z - 6, z + 40, 0, cls="metal")
        box(S, "dark", 1603, 1621, 28, 36, z - 6, z + 40, 0, cls="metal")
    # Face arrière : plaque boulonnée, chape de vérin
    box(S, "white", 1424, 1441, -172, 172, 4060, 5780, 4)
    bolts(S, [(1424, y, z) for y in (-155, 155) for z in range(4100, 5780, 165)], (-1, 0, 0), 9, 8)
    for z in (4480, 4800, 5120, 5440):
        cyl(S, "dark", (1424, 0, z), (1422, 0, z), 21, seg=14, cls="matte")
    for y in (-52, 34):
        poly(S, "white", [(1424, 4010), (1424, 4300), (1390, 4300), (1300, 4140), (1300, 4090), (1335, 4060)], "y", y, y + 18, 3)
    cyl(S, "alu", (1340, -64, 4105), (1340, 64, 4105), 22, seg=14, cls="metal")
    lathe(S, "white", (1340, -30, 4105), (0, 1, 0), [(0, 0), (44, 0), (44, 60), (0, 60)], 18)
    for z in (3250, 3780):
        box(S, "dark", 1436, 1441, -45, 45, z, z + 210, 0)
    decal(S, "blmark", (1520, -160, 5420), (0, -1, 0), 620, 197, spin=90, m=None)
    # Rehausse et brides
    for z in (6500, 6680):
        box(S, "white", 1385, 1650, -190, 190, z, z + 28, 4)
        bolts(S, [(x, s * 168, z + 28) for x in (1410, 1520, 1630) for s in (-1, 1)], (0, 0, 1), 12, 12)
    cyl(S, "alu", (1370, 120, 6480), (1370, 120, 6800), 14, seg=10, cls="metal")
    box(S, "white", 1430, 1590, -100, 100, 6520, 7752, 7)
    for s in (-1, 1):
        for z in (7030, 7210, 7390):
            box(S, "dark", 1468, 1552, *sorted((s * 99, s * 101.5)), z, z + 84, 0)
        poly(S, "white", [(1440, 6708), (1580, 6708), (1510, 6940)], "y", *sorted((s * 100, s * 118)), 2)
    poly(S, "white", [(-100, 6708), (-185, 6708), (-100, 6930)], "x", 1500, 1518, 2)
    poly(S, "white", [(100, 6708), (185, 6708), (100, 6930)], "x", 1500, 1518, 2)
    poly(S, "white", [(1600, 7450), (1690, 7540), (1700, 7590), (1665, 7625), (1590, 7640)], "y", -14, 14, 4)
    # Tête de mât et poulies
    box(S, "white", 1385, 1640, -140, 140, 7750, 7778, 4)
    for s in (-1, 1):
        a, b = sorted((s * 52, s * 72))
        poly(S, "white", [(2110, 7985), (2095, 8022), (1135, 8022), (1115, 7985), (1115, 7930), (1310, 7815), (1420, 7776), (1620, 7776), (1960, 7880), (2110, 7930)], "y", a, b, 4)
        for x in (1400, 1510, 1620, 1730, 1840):
            cyl(S, "dark", (x, s * 71, 7965), (x, s * 73.5, 7965), 24, seg=16, cls="matte")
        for x in (1290, 1960):
            bolts(S, [(x, s * 72, 7965)], (0, s, 0), 26, 16)
        poly(S, "white", [(1430, 7778), (1590, 7778), (1540, 7870), (1480, 7870)], "y", *sorted((s * 72, s * 128)), 3)
    for x in (1290, 1960):
        lathe(S, "dark", (x, -30, 7965), (0, 1, 0), [(0, 0), (138, 0), (138, 14), (118, 30), (138, 46), (138, 60), (0, 60)], 30)
    box(S, "white", 1150, 1200, -52, 52, 7950, 8000, 4)
    # Fanion à damier
    cyl(S, "alu", (1225, 88, 7820), (1185, 96, 8950), 11, seg=8, cls="metal")
    # Câble et moufle
    tube(S, "wire", [(1150, 40, 2600), (1168, 20, 4500), (1160, 0, 6500), (1158, 0, 7900)], 7, 6, 900)
    tube(S, "wire", [(1290 + 125 * math.cos(t), 0, 7965 + 125 * math.sin(t)) for t in [math.radians(a) for a in range(180, 85, -15)]] + [(1960 + 125 * math.cos(t), 0, 7965 + 125 * math.sin(t)) for t in [math.radians(a) for a in range(90, -5, -15)]] + [(2085, 0, 7250)], 7, 6, smooth=False)
    lathe(S, "dark", (2085, 0, 7060), (0, 0, 1), [(0, 0), (46, 10), (60, 60), (60, 150), (40, 190), (0, 196)], 18, cls="matte")
    tube(S, "red", [(2085, 0, 7060), (2085, 0, 7000), (2110, 0, 6950), (2090, 0, 6895), (2045, 0, 6900), (2035, 0, 6950)], 13, 8, 25)
    tube(S, "wire", [(2085, -40, 7070), (2120, -150, 6000), (2060, -330, 4400), (2100, -470, 3000), (2180, -500, 2050)], 9, 6, 300)
    # Flexible gainé et collier
    tube(S, "hose", [(1515, 420, 4560), (1530, 400, 4100), (1510, 360, 3000), (1500, 350, 2100), (1470, 350, 1600), (1330, 390, 1250), (1180, 430, 1080), (1000, 470, 1000)], 62, 12, ribs=52)
    for k in range(4):
        tube(S, "hose", [(1500 + k * 22, 300 + k * 20, 4640), (1545, 270 + k * 34, 4200), (1560 - k * 10, 290 + k * 8, 3300), (1545 - k * 8, 280, 2300), (1500, 270 + k * 12, 1500), (1380, 330, 1120)], 20 - k * 2, 7, 140)
    box(S, "white", 1480, 1530, 150, 440, 2990, 3030, 4)
    lathe(S, "white", (1510, 362, 2975), (0, 0, 1), [(66, 0), (74, 0), (74, 70), (66, 70)], 20)
    # Platine fixe de la chaîne porte-câbles
    f = CHAIN["fixed"]
    for y in (225, 562):
        box(S, "white", 1462, 1572, y, y + 14, f - 330, f + 60, 4)
    box(S, "white", 1455, 1470, 225, 576, f - 330, f - 230, 4)
    box(S, "white", 1455, 1470, 225, 576, f - 30, f + 60, 4)
    box(S, "white", 1480, 1560, 150, 235, f - 310, f - 250, 4)
    bolts(S, [(1455, y, z) for y in (250, 550) for z in (f - 300, f - 255, f, f + 35)], (-1, 0, 0), 9, 7)
    # Potence jaune et corde
    tube(S, "amber", [(1560, 570, 4400), (1560, 830, 4400), (2010, 830, 4400)], 24, 10, cls="matte", smooth=False)
    cyl(S, "alu", (2010, 822, 4400), (2010, 838, 4365), 18, seg=10, cls="metal")
    tube(S, "wire", [(2010, 830, 4370), (2014, 832, 3300), (2010, 830, 2140)], 5, 5, 400)


def foot_and_clamps():
    box(S, "steel", 1560, 1760, -160, 160, 90, 880, 8)
    box(S, "steel", 1520, 1790, -190, 190, 0, 62, 6)
    cyl(S, "alu", (1660, 0, 50), (1660, 0, 110), 90, seg=22)
    box(S, "steel", 1750, 1840, -300, 300, 350, 870, 8)
    for z in (420, 660):
        for s in (-1, 1):
            a, b = sorted((s * 70, s * 330))
            poly(S, "steel", [(1830, a), (2170, a), (2215, a + 50), (2215, b - 50), (2170, b), (1830, b)], "z", z, z + 185, 9)
            cyl(S, "black", (AXE, s * 326, z + 92), (AXE, s * 545, z + 92), 66, seg=24, bev=6)
            cyl(S, "steel", (AXE, s * 326, z + 92), (AXE, s * 352, z + 92), 88, seg=24, bev=4)
            bolts(S, [(AXE + 74 * math.cos(t), s * 352, z + 92 + 74 * math.sin(t)) for t in [math.pi / 4 + math.pi / 2 * k for k in range(4)]], (0, s, 0), 11, 10)
            cyl(S, "alu", (AXE, s * 60, z + 92), (AXE, s * 100, z + 92), 46, seg=16)
            cyl(S, "yellow", (2215, s * 200, z + 92), (2219, s * 200, z + 92), 14, seg=12, cls="matte")
            for q in (-28, 28):
                tube(S, "hose", [(AXE - 30 + q, s * 480, z + 40), (1950 + q, s * 560, z - 30), (1760 + q, s * 480, z + 20), (1600, s * 360, z + 60)], 13, 7)
    lathe(S, "steel", (AXE, 0, 280), (0, 0, 1), [(66, 0), (150, 0), (150, 60), (66, 60), (66, 0)], 26)
    box(S, "steel", 1780, 1930, -90, 90, 285, 335, 5)
    lathe(S, "steel", (AXE, 0, 860), (0, 0, 1), [(70, 0), (165, 0), (165, 26), (70, 26), (70, 0)], 28)


# Volume relevé sur trois photos (arrière droit et face) : photo_pose.py
CAGE = dict(x0=1640, x1=2350, y0=-400, y1=950, z0=890, z1=2410, zm=1640, ys=250, t=40)


def cage_bar(a, b):
    lo = [min(p, q) for p, q in zip(a, b)]
    hi = [max(p, q) for p, q in zip(a, b)]
    k = 0 if hi[1] - lo[1] > 1 else 1 if hi[0] - lo[0] > 1 else 2     # retrait : pas de faces coplanaires
    t = CAGE["t"]
    box(S, "amber", *[v for l, h in zip(lo, hi) for v in ((l + k, h + t - k) if h - l < 1 else (l + k, h - k))], 4, cls="matte")


def cage_frame(a0, a1, side):
    """Cadre avant de a0 à a1, plus le retour latéral en y = side."""
    c = CAGE
    x0, z0, z1, T = c["x0"], c["z0"], c["z1"], c["t"]
    X = c["x1"] - T
    for z in (z0, z1 - T):
        cage_bar((X, a0, z), (X, a1, z))
        cage_bar((x0, side, z), (X, side, z))
    for y in (a0, a1 - T):
        cage_bar((X, y, z0), (X, y, z1))
    for x in (x0, (x0 + X) // 2):
        cage_bar((x, side, z0), (x, side, z1))
    mesh_panel(S, "amber", (X + 20, a0 + T, z0 + T), (0, 1, 0), (0, 0, 1), a1 - a0 - 2 * T, z1 - z0 - 2 * T)
    mesh_panel(S, "amber", (x0 + T, side + 20, z0 + T), (1, 0, 0), (0, 0, 1), X - x0 - T, z1 - z0 - 2 * T)


def cage():
    """Moitié gauche, fixée au mât : porte la charnière et son contacteur."""
    c = CAGE
    x0, x1, y1, z0, z1, zm, ys, T = (c[k] for k in ("x0", "x1", "y1", "z0", "z1", "zm", "ys", "t"))
    cage_frame(ys + 6, y1, y1 - T)
    for z in (z0, z1 - T):
        cage_bar((x0, 420, z), (x0, y1, z))
    for z in (z1 - 140, zm - 50, z0 + 10):
        box(S, "alu", x1 - 4, x1 + 28, ys + 6, ys + 62, z + 14, z + 122, 6, cls="metal")
    for sy, q in ((1, ys + 46), (-1, y1 - T)):
        poly(S, "amber", [(q, z0 + T), (q + sy * 130, z0 + T), (q, z0 + T + 130)], "x", x1 - T + 8, x1 - T + 30, 2, cls="matte")
    box(S, "dark", x1 - 2, x1 + 50, ys - 40, ys + 90, 2180, 2275, 6, cls="matte")
    tube(S, "rubber", [(x1 + 20, ys + 20, 2180), (x1 + 24, ys + 30, 1960), (x1 + 10, ys + 26, 1400), (x1, ys + 60, 1240)], 8, 6)
    box(S, "dark", x1 + 2, x1 + 14, 370, 810, 1650, 1985, 2, cls="matte")
    decal(S, "warning", (x1 + 14, 590, 1817), (1, 0, 0), 434, 328)
    decal(S, "sheet", (2175, y1 + 4, 1560), (0, 1, 0), 210, 290)


def cage_door():
    """Porte droite et son retour : s'ouvre vers l'avant autour de CAGE_HINGE (photo du 11/12)."""
    c = CAGE
    x1, y0, z0, z1, zm, ys, T = (c[k] for k in ("x1", "y0", "z0", "z1", "zm", "ys", "t"))
    X = x1 - T
    cage_frame(y0, ys - 6, y0)
    cage_bar((X, y0 + 300, z0), (X, y0 + 300, z1))
    cage_bar((X, y0, zm), (X, ys - 6, zm))
    for z in (z1 - 140, zm - 50, z0 + 10):
        box(S, "amber", X + 4, X + 34, ys - 190, ys - 10, z, z + 130, 3, cls="matte")
        box(S, "alu", x1 - 4, x1 + 40, ys - 170, ys + 10, z + 40, z + 96, 16, cls="metal", seg=2)
    # Panneau bas suspendu
    for a, b in (((X, -200, 330), (X, -200, z0)), ((X, 60, 330), (X, 60, z0)), ((X, -200, 330), (X, 100, 330))):
        cage_bar(a, b)
    mesh_panel(S, "amber", (X + 20, -160, 370), (0, 1, 0), (0, 0, 1), 220, 520)


def left_side():
    # Refroidisseur
    x0, x1, z0, z1 = -470, 155, 890, 1545
    box(S, "black", x0, x1, 700, 868, z0, z1, 7)
    box(S, "dark", x0 + 36, x1 - 36, 866, 871, z0 + 36, z1 - 36, 0)
    for k in range(26):
        z = z0 + 48 + k * 22.4
        box(S, "black", x0 + 36, x1 - 36, 870, 878, z, z + 5, 0, cls="matte")
    for k in range(16):
        x = x0 + 50 + k * 35
        box(S, "black", x, x + 5, 872, 881, z0 + 36, z1 - 36, 0, cls="matte")
    for a, b, c, d in ((x0, x1, z0, z0 + 38), (x0, x1, z1 - 38, z1), (x0, x0 + 38, z0, z1), (x1 - 38, x1, z0, z1)):
        box(S, "black", a, b, 860, 888, c, d, 5)
    box(S, "black", x0 + 20, x1 - 20, 740, 880, z1, z1 + 22, 4)
    lathe(S, "dark", (-160, 690, 1215), (0, -1, 0), [(255, 0), (255, 90), (240, 90), (240, 20), (0, 20)], 28)
    cyl(S, "alu", (-40, 800, z1 + 20), (-40, 800, z1 + 60), 34, seg=14, cls="metal")
    # Filtres
    for x in (20, -330):
        cyl(S, "black", (x, 845, 738), (x, 845, 762), 40, seg=16)
        cyl(S, "cleanwhite", (x, 845, 762), (x, 845, 880), 44, seg=20, bev=7)
        cyl(S, "dark", (x, 845, 880), (x, 845, 900), 20, seg=8, cls="matte")
    # Boîte de transfert et vérins
    poly(S, "white", [(330, 780), (330, 1130), (420, 1225), (600, 1225), (660, 1180), (900, 1180), (960, 1120), (960, 900), (890, 820), (760, 780)], "y", 520, 790, 8)
    lathe(S, "white", (540, 790, 1080), (0, 1, 0), [(105, 0), (105, 26), (70, 34), (38, 34), (38, 48), (0, 48)], 24)
    bolts(S, [(540 + 88 * math.cos(t), 816, 1080 + 88 * math.sin(t)) for t in [2 * math.pi * k / 10 for k in range(10)]], (0, 1, 0), 10, 8)
    bolts(S, [(x, 790, z) for x, z in ((370, 830), (370, 1100), (740, 830), (900, 1120), (910, 930))], (0, 1, 0), 11, 9)
    cyl(S, "white", (210, 600, 1330), (1130, 600, 1330), 52, seg=22, bev=5)
    cyl(S, "chrome", (1130, 600, 1330), (1180, 560, 1335), 26, seg=14, cls="metal")
    box(S, "white", 250, 1120, 420, 560, 1250, 1290, 5)
    box(S, "white", 990, 1180, 480, 820, 760, 1010, 8)
    lathe(S, "white", (1180, 660, 900), (1, 0, 0), [(80, 0), (80, 30), (46, 40), (46, 90), (0, 90)], 20)
    box(S, "steel", 400, 700, 560, 760, 740, 790, 5)
    lathe(S, "dark", (760, 560, 1290), (0, 0, 1), [(60, 0), (84, 30), (92, 90), (70, 150), (0, 172)], 20)
    # Bloc distributeur
    box(S, "steel", 260, 560, 300, 420, 1190, 1310, 6)
    for k in range(6):
        cyl(S, "alu" if k % 2 else "dark", (290 + k * 48, 360, 1310), (290 + k * 48, 360, 1385), 17, seg=10, cls="metal")
    for k in range(8):
        y = 420 + k * 34
        tube(S, "hose", [(240 + k * 55, y, 1180), (330 + k * 50, y + 60, 1060), (520 + k * 45, y + 40, 960 - k * 14), (900 + k * 20, y - 20, 960 - k * 10), (1180, y - 60, 1040), (1340, 420 - k * 12, 1200)], 17 - k % 3 * 3, 7, 80)
    for k in range(4):
        tube(S, "hose", [(-120 + k * 60, 700, 960), (60 + k * 60, 660, 850), (260 + k * 50, 700, 800), (400 + k * 40, 760, 830)], 20 - k * 2, 8, 70)
    # Capot central entre pupitre et réservoirs
    box(S, "white", -510, 140, -540, 560, 740, 1180, 8)
    box(S, "white", -500, 200, -300, 300, 1180, 1330, 8)
    box(S, "steel", 200, 640, -200, 200, 740, 1010, 8)
    lathe(S, "dark", (620, -380, 740), (0, 0, 1), [(0, 0), (105, 0), (105, 260), (90, 285), (0, 290)], 22)
    # Alimentation annelée claire (photos de nuit), le long du flanc
    tube(S, "beige", [(1080, 700, 880), (1140, 900, 960), (1010, 1000, 880), (640, 1010, 640), (100, 1015, 560), (-500, 1010, 640), (-1050, 1005, 900), (-1400, 1000, 1190), (-1600, 960, 1240), (-1780, 800, 980), (-1850, 480, 640), (-1980, 150, 420), (-2250, 420, 110), (-2500, 1050, 60), (-2720, 1700, 110), (-3000, 1990, 200)], 37, 10, ribs=34)


def rear():
    # Mât de repos
    box(S, "white", -1760, -1665, -215, -120, 735, 1800, 6)
    box(S, "white", -1790, -1590, -260, -75, 700, 742, 5)
    for a, b in ((-1770, -1758), (-1667, -1655)):
        box(S, "white", a, b, -250, -85, 742, 830, 3)
    bolts(S, [(-1770, y, z) for y in (-235, -100) for z in (770, 808)], (-1, 0, 0), 12, 10)
    poly(S, "white", [(-215, 1700), (-120, 1700), (-20, 1800), (-315, 1800)], "x", -1740, -1685, 4)
    box(S, "white", -1775, -1650, -385, 50, 1800, 1820, 4)
    for y in (-385, 38):
        box(S, "white", -1775, -1650, y, y + 12, 1800, 1862, 3)
    # Boîtier de commande de translation
    poly(S, "white", [(-10, 1060), (175, 1060), (195, 1090), (195, 1265), (175, 1285), (10, 1285), (-10, 1265)], "x", -1880, -1745, 5)
    box(S, "white", -1770, -1700, -125, 0, 1130, 1220, 4)
    for k in range(3):
        y = 35 + k * 55
        cyl(S, "rubber", (-1812, y, 1285), (-1812, y, 1310), 18, 11, seg=10, cls="matte")
        cyl(S, "alu", (-1812, y, 1305), (-1822 + k * 8, y, 1420), 6, seg=6, cls="metal")
        lathe(S, "rubber", (-1822 + k * 8, y, 1412), (0, 0, 1), [(0, 0), (13, 6), (15, 26), (0, 40)], 8, cls="matte")
    for k in range(4):
        tube(S, "hose", [(-1800, 30 + k * 40, 1065), (-1830 - k * 8, 40 + k * 40, 940), (-1800, 60 + k * 30, 820), (-1700, 30 + k * 20, 740), (-1600, 20, 690)], 12, 6)
    # Flexible annelé noir qui contourne le vérin arrière droit
    tube(S, "hose", [(-1805, 150, 1070), (-1870, 132, 971), (-1900, -141, 859), (-1930, -468, 806), (-1935, -680, 776), (-1925, -859, 763), (-1890, -993, 771), (-1850, -1079, 813), (-1776, -1060, 847), (-1690, -1062, 999), (-1588, -1070, 1116), (-1447, -1075, 1151), (-1277, -1070, 1074), (-1078, -1060, 876), (-921, -1055, 703), (-779, -1050, 650), (-660, -1040, 690), (-590, -1010, 868), (-540, -900, 1090)], 40, 12, ribs=40)


def rod_rack():
    K = "black"
    for x in (750, -430, -1235):
        a, b = x - 25, x + 25
        box(S, K, a, b, 960, 1590, 585, 640, 4)
        box(S, K, a, b, 985, 1035, 585, 1090, 4)
        box(S, K, a, b, 1540, 1590, 585, 1090, 4)
        for y, d in ((1035, 1), (1540, -1)):
            poly(S, K, [(y, 640), (y + d * 95, 640), (y, 735)], "x", a + 6, b - 6, 2)
        bolts(S, [(a, 1565, z) for z in (610, 1060)], (-1, 0, 0), 10, 8)
    n = 0
    for row in range(4):
        cnt = 5 if row % 2 == 0 else 4
        for k in range(cnt):
            if (row, k) in ((3, 0), (3, 3)):
                continue
            y = 1084 + k * 100 + (row % 2) * 50
            z = 690 + row * 87
            off = (n * 137 % 90) - 45
            pipe(S, (-1960 + off, y, z), (1040 + off, y, z), 47, ("rod", "rust")[n % 3 == 0])
            n += 1


def pipe(node, a, b, r, mat="rod", seg=14):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    cyl(node, mat, a + d * 90, b - d * 90, r, seg=seg)
    lathe(node, "steel", a, d, [(r * .72, 40), (r * .72, 0), (r * 1.04, 0), (r * 1.04, 92), (r * .9, 92)], seg)
    lathe(node, "steel", b - d * 92, d, [(r * .9, 0), (r * 1.04, 0), (r * 1.04, 50), (r * .8, 56), (r * .66, 92), (r * .5, 92), (r * .5, 60)], seg)
    cyl(node, "dark", a + d * 38, a + d * 40, r * .74, seg=seg, cls="matte")


def head():
    H = None
    # Chariot
    box(H, "dark", 1632, 1700, -178, 178, 3330, 4260, 7)
    for z in (3370, 4140):
        for s in (-1, 1):
            lathe(H, "steel", (1615, s * 200, z + 40), (0, -s, 0), [(0, 0), (54, 0), (54, 40), (0, 40)], 18)
            box(H, "dark", 1560, 1690, *sorted((s * 178, s * 205)), z, z + 90, 6)
    bolts(H, [(1700, y, z) for y in (-150, 150) for z in (3390, 3450, 4100, 4200)], (1, 0, 0), 12, 10)
    box(H, "dark", 1700, 1770, -230, 330, 3470, 3560, 7)
    box(H, "dark", 1700, 1770, -230, 330, 3920, 4000, 7)
    cyl(H, "chrome", (1745, -240, 3735), (1745, 340, 3735), 22, seg=14, cls="metal")
    cyl(H, "dark", (1745, -120, 3735), (1745, 200, 3735), 42, seg=18, bev=4)
    for y in (-190, 200):
        box(H, "white", 1760, 1850, y, y + 90, 3490, 3980, 8)
    # Réducteur
    poly(H, "white", [(1830, -225), (2170, -225), (2240, -160), (2240, 270), (2180, 325), (1830, 325)], "z", 3500, 3765, 12)
    decal(H, "blmark", (2240, 60, 3665), (1, 0, 0), 330, 105)
    for k in range(7):
        poly(H, "yellow", [(-110 + k * 52, 3545), (-70 + k * 52, 3545), (-90 + k * 52, 3580)], "x", 2240, 2242, 0, cls="matte")
    bolts(H, [(x, y, 3765) for x, y in ((1870, -190), (2020, -200), (2160, -190), (2205, 30), (2205, 200), (1870, 290), (2140, 290))], (0, 0, 1), 12, 11)
    # Palier inférieur et moteur auxiliaire
    lathe(H, "white", (AXE, 0, 3400), (0, 0, 1), [(0, 0), (98, 0), (98, 60), (122, 74), (122, 102), (0, 102)], 28)
    bolts(H, [(AXE + 108 * math.cos(t), 108 * math.sin(t), 3474) for t in [2 * math.pi * k / 8 for k in range(8)]], (0, 0, -1), 10, 12)
    box(H, "white", 1960, 2160, 120, 290, 3340, 3502, 14)
    # Moteur hydraulique
    lathe(H, "white", (AXE, 205, 3765), (0, 0, 1), [(118, 0), (118, 34), (92, 44), (92, 170), (104, 180), (104, 214), (84, 226), (84, 330), (60, 356), (0, 360)], 26)
    bolts(H, [(AXE + 104 * math.cos(t), 205 + 104 * math.sin(t), 3799) for t in [2 * math.pi * k / 8 for k in range(8)]], (0, 0, 1), 10, 12)
    box(H, "white", 2110, 2200, 165, 245, 3960, 4080, 9)
    box(H, "steel", 1880, 1990, 150, 280, 3860, 4020, 8)
    for k in range(3):
        cyl(H, "alu", (2200, 180 + k * 24, 4000 + k * 26), (2245, 180 + k * 24, 4006 + k * 26), 13, seg=8, cls="metal")
    # Tête d'injection et anneau de levage
    lathe(H, "steel", (AXE, 0, 3765), (0, 0, 1), [(74, 0), (74, 40), (50, 52), (50, 120), (62, 130), (62, 215), (46, 232), (0, 236)], 22)
    lathe(H, "red", (AXE, 0, 3862), (0, 0, 1), [(52, 0), (53, 0), (53, 22), (52, 22)], 18, cls="matte")
    poly(H, "white", [(2004, 3990), (2096, 3990), (2100, 4090), (2080, 4130), (2050, 4142), (2020, 4130), (2000, 4090)], "y", -16, 16, 5)
    cyl(H, "dark", (AXE, -17.5, 4088), (AXE, 17.5, 4088), 22, seg=14, cls="matte")
    tube(H, "beige", [(AXE, -40, 3930), (1990, -170, 3950), (1880, -290, 4040), (1760, -330, 3990), (1660, -300, 3850), (1610, -245, 3600), (1600, -235, 3300)], 34, 10, ribs=32)
    # Goulotte de protection au-dessus de la tête
    for y0, y1, x0, x1 in ((-120, 110, 1705, 1717), (-130, -118, 1705, 1840), (108, 120, 1705, 1840)):
        box(H, "white", x0, x1, y0, y1, 4270, 5020, 3)
    poly(H, "rust", [(-100, 4300), (90, 4300), (90, 4980), (-100, 4980)], "x", 1717, 1719, 0)
    # Bras porte-chaîne
    poly(H, "white", [(1700, 4260), (1765, 4260), (1840, 4800), (2020, 4960), (2020, 5050), (1700, 5050)], "y", 196, 214, 4)
    box(H, "white", 1640, 1705, 150, 250, 4180, 5050, 6)
    box(H, "white", 1690, 2140, 193, 264, 4967, 5052, 6)
    c, z = CHAIN["x"] + CHAIN["r"], CHAIN["moving"]
    for y in (222, 562):
        box(H, "white", c - 58, c + 58, y, y + 16, z - 440, z + 30, 4)
    for a, b in ((z - 440, z - 330), (z - 60, z + 30)):
        box(H, "white", c + 44, c + 60, 222, 578, a, b, 4)
    box(H, "white", c - 56, c + 56, 224, 576, z - 438, z - 415, 4)
    bolts(H, [(c + 60, y, q) for y in (250, 400, 550) for q in (z - 405, z - 365, z - 15)], (1, 0, 0), 9, 7)
    # Flexibles entre la chaîne et la tête : ils pendent en boucle côté gauche
    for k in range(7):
        y, o = 262 + k * 46, k * 22
        tube(H, "hose" if k % 3 else "beige", [
            (c, y, z - 420), (c + 14, y + 6, z - 560), (c + 40 + o, y + 70 + o * .7, z - 820),
            (c + 60 + o, y + 110 + o * .6, 4300 - o * .8), (c + 30 + o * .5, y + 60, 4085 - o),
            (c - 30, 330 + k * 14, 4010 - o * .8), (AXE + 40 - k * 16, 255, 4010 - k * 26)], 21 - k % 3 * 3, 8, 38)
    for z in (4560, 4720):
        cyl(H, "alu", (c + 8, 262, z), (c + 36, 640, z), 8, seg=6, cls="metal")


def string():
    """Train de tiges : tourne autour de l'axe de forage et suit la tête."""
    T = None
    lathe(T, "steel", (AXE, 0, 3310), (0, 0, 1), [(0, 0), (74, 0), (74, 92), (0, 92)], 24)
    lathe(T, "white", (AXE, 0, 3190), (0, 0, 1), [(56, 0), (104, 0), (112, 10), (112, 60), (90, 120), (56, 120)], 26)
    bolts(T, [(AXE + 112 * math.cos(t), 112 * math.sin(t), 3225) for t in [2 * math.pi * k / 6 for k in range(6)]], (0, 0, 1), 15, 16)
    lathe(T, "steel", (AXE, 0, 3040), (0, 0, 1), [(48, 0), (62, 14), (62, 130), (52, 150)], 20)
    for z0, z1 in ((1540, 3050), (40, 1540), (-1460, 40), (-2700, -1460)):
        cyl(T, "rod", (AXE, 0, z0), (AXE, 0, z1), 44, seg=20)
        lathe(T, "steel", (AXE, 0, z0 - 90), (0, 0, 1), [(44, 0), (51, 6), (51, 174), (44, 180)], 20)
        for a in (0, 180):
            box(T, "dark", 40, 53, -20, 20, z0 - 40, z0 + 40, 2, Matrix.Translation(Vector((AXE, 0, 0))) @ Matrix.Rotation(math.radians(a), 4, "Z"), cls="matte")


def chain_link():
    """Un maillon, tangente selon z, normale selon x ; répété le long de la boucle au rendu."""
    N = None
    h = CHAIN["pitch"] / 2 + 3
    for y in (226, 558):
        box(N, "alu", -46, 46, y, y + 14, -h, h, 5, cls="metal")
        cyl(N, "dark", (0, y - 1.5, 0), (0, y + 15.5, 0), 26, seg=12, cls="matte")
    for x in (-40, 34):
        box(N, "alu", x, x + 6, 238, 560, -9, 9, 0, cls="metal")
    for k, (y, r) in enumerate(((272, 20), (316, 16), (356, 20), (400, 13), (438, 20), (480, 16), (522, 19))):
        cyl(N, "blue" if k == 2 else "hose", (0, y, -h), (0, y, h), r, seg=7, caps=False, cls="matte")


def flag():
    """Fanion 3 x 3, subdivisé pour onduler dans le navigateur."""
    import bmesh
    from kit import ATLAS, RECTS, emit
    x, y, w, h = RECTS["flag"]
    bm, uvs, g = bmesh.new(), {}, {}
    n, W, Hh = 12, 760, 620
    for i in range(n + 1):
        for j in range(5):
            u, v = i / n, j / 4
            vt = bm.verts.new((1200 - 22 * v - u * W, 94 + math.sin(u * 5) * 60 * u, 8280 + v * Hh))
            uvs[vt] = ((x + 1 + (w - 2) * u) / ATLAS, 1 - (y + 1 + (h - 2) * (1 - v)) / ATLAS)
            g[i, j] = vt
    for i in range(n):
        for j in range(4):
            bm.faces.new((g[i, j], g[i, j + 1], g[i + 1, j + 1], g[i + 1, j]))
    emit(None, bm, "white", "decal", angle=180, uv=lambda l: uvs[l.vert])


def build():
    """Arborescence exportée. Chaque pièce mobile a son origine sur son axe réel."""
    with part("chassis"):
        chassis()
        for x, y, f in ((1310, -700, True), (1310, 860, True), (-1515, -875, False), (-1515, 875, False)):
            jack(x, y, f)
        powerpack()
        cabinet()
        console()
        mast_support()
        left_side()
        rear()
        rod_rack()
    with part("beacon", (-810, -505, 1688), "chassis"):
        pass                                                # modelé dans powerpack()
    for s, name in ((1, "crawler_left"), (-1, "crawler_right")):
        with part(name, (-835, s * 800, 266)):              # axe du barbotin
            crawler(s)
    with part("tilt_cylinder_barrels", (840, 0, 1000)):     # articulation basse des vérins
        tilt_barrels()
    with part("mast", MAST_PIVOT):
        mast()
    with part("tilt_cylinder_rods", (1125, 0, 1610), "mast"):       # articulation haute
        tilt_rods()
    with part("rod_clamps", (AXE, 0, 580), "mast"):
        foot_and_clamps()
    with part("cage", CAGE_HINGE, "mast"):
        cage()
    with part("cage_door", CAGE_HINGE, "cage"):
        cage_door()
    with part("rotary_head", (AXE, 0, 3632), "mast"):       # axe de forage, centre du réducteur
        head()
    with part("rod_string", (AXE, 0, 3330), "rotary_head"):
        string()
    with part("chain_link", parent="mast"):
        chain_link()
    with part("flag", (1200, 94, 8280), "mast"):
        flag()


def chain_frames():
    """Repères (4x4, en mètres) des maillons au repos. Même calcul que RigViewer.tsx."""
    c = CHAIN
    pi_r = math.pi * c["r"]
    L = (c["apex"] - c["fixed"]) + pi_r + (c["apex"] - c["moving"])
    n = round(L / c["pitch"])
    out = []
    for k in range(n):
        s = (k + .5) * L / n
        up = c["apex"] - c["fixed"]
        if s < up:
            x, z, a = c["x"] - c["r"], c["fixed"] + s, 0
        elif s < up + pi_r:
            a = (s - up) / c["r"]
            x, z = c["x"] - c["r"] * math.cos(a), c["apex"] + c["r"] * math.sin(a)
        else:
            x, z, a = c["x"] + c["r"], c["apex"] - (s - up - pi_r), math.pi
        out.append([[math.cos(a), 0, math.sin(a), x / 1000], [0, 1, 0, 0], [-math.sin(a), 0, math.cos(a), z / 1000], [0, 0, 0, 1]])
    return out
