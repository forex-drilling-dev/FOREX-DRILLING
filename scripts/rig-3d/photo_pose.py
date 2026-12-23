"""Retrouve la position de l'appareil photo, pour superposer une photo à la scène 3D.

usage : python3 photo_pose.py            (numpy seul)

Chaque jeu associe des points du modèle (mm, repère de rig.py) à leur pixel dans une ou
plusieurs photos. Un point 3D peut bouger un peu (SIG, en mètres) : l'écart d affiché est
celui du modèle, à corriger dans rig.py s'il est grand.
Report dans rigScene.ts (PHOTOS) : eye et angles, fov = 2 atan(600 / f).
"""
import numpy as np

SIG = .06

# Vue arrière droite. Photos : rig-lx6-site.jpg et la même vue en portrait.
SITE = {
    "photos": [((1600, 1200), .62, (-3, -3, 1.9, 42, 8, 0)), ((1200, 1600), .8, (-3.4, -2.8, 2, 38, 6, 0))],
    "points": {
        "lid_rr_top": ((-1452,-652,1622), (545,739), (450,902)),
        "lid_rr_bot": ((-1452,-652,1590), (545,758), (450,931)),
        "hood_rr_bot": ((-1440,-640,735), (525,985), (440,1283)),
        "intake_br": ((-1646,-590,948), (470,914), (349,1178)),
        "intake_top": ((-1446,-590,1450), (502,793), (411,977)),
        "rest_a": ((-1775,-385,1862), (408,674), (236,802)),
        "rest_b": ((-1650,-385,1862), (446,675), (292,804)),
        "rest_c": ((-1775,50,1800), (375,686), (181,826)),
        "rest_d": ((-1775,-385,1800), (408,686), (236,826)),
        "st1_lt": ((-1611,-295,714), (423,994), (279,1299)),
        "st1_lb": ((-1611,-295,606), (419,1023), (275,1346)),
        "st1_rb": ((-1611,-545,606), (442,1043), (322,1396)),
        "st2_rb": ((-1611,-930,606), (514,1107), (483,1569)),
        "st2_rt": ((-1611,-930,714), (518,1068), (485,1492)),
        "trav_r": ((-1610,-960,735), (520,1064), (487,1492)),
        "tb_rr_top": ((-1482,-962,1190), (606,893), (593,1153)),
        "tb_rr_bot": ((-1482,-962,748), (601,1022), (594,1370)),
        "tb_fr_top": ((-560,-962,1190), (778,855), (773,1061)),
        "tb_fr_bot": ((-560,-962,748), (777,955), (777,1199)),
        "beac_bot": ((-900,-430,1622), (669,736), (598,898)),
        "beac_top": ((-900,-430,1822), (668,694), (600,836)),
        "ext_top": ((-690,-735,1598), (724,737), (676,895)),
        "cab_rt": ((-346,-960,1458), (808,776), (799,948)),
        "cab_rb": ((-336,-950,1065), (807,857), (799,1062)),
        "cab_ft": ((1188,-960,1458), (960,761), (916,926)),
        "cab_fb": ((1178,-950,1065), (961,821),None),
        "pan_t": ((80,-950,1450), (857,771), (841,943)),
        "pan_b": ((80,-950,1065), (858,846), (843,1040)),
        "leg": ((-336,-950,735), (805,940), (799,1178)),
        "mf_r": ((1246,-205,2960), (873,551), (777,672)),
        "mf_l": ((1246,205,2960), (833,560), (727,682)),
        "arm_r": ((1330,-535,2895), (903,553), (825,673)),
        "arm_l": ((1330,535,2895), (806,568), (687,698)),
        "tilt_r": ((1125,-340,1610), (868,727), (794,886)),
        "tilt_l": ((1125,340,1610), (812,725), (710,885)),
        "bar_t": ((1240,0,2125), (848,676), (760,823)),
        "bar_b": ((1240,0,2030), (848,687), (760,837)),
        "bar2": ((1240,0,2290), (848,644), (760,786)),
        "pl_l": ((1385,190,6500), (850,187), (733,232)),
        "pl_r": ((1385,-190,6500), (875,170), (767,205)),
        "top_l": ((1385,140,7764), (857,86), (738,106)),
        "top_r": ((1385,-140,7778), (874,73), (762,84)),
        "hole1": ((1424,0,5440), (865,274), (755.5,337)),
        "hole2": ((1424,0,5120), (864.5,315), (756.5,387)),
        "head_r": ((1115,72,7985), (843,47), (721,48)),
        "head_f": ((2110,-72,8000), (905,98), (802,126)),
    },
}
# Vue de face. Photo : rig-lx6-cage.jpg
CAGE = {
    "photos": [((1600, 1200), 1.0, (5.4, 1.2, 1.6, 198, 5, 2))],
    "points": {
        "door_tl": ((2350, -400, 2410), (620, 451)),
        "door_bl": ((2350, -400, 890), (592, 932)),
        "door_tr": ((2350, 244, 2410), (805, 447)),
        "door_br": ((2350, 244, 890), (784, 952)),
        "fix_tr": ((2350, 950, 2410), (1015, 444)),
        "fix_br": ((2350, 950, 890), (1002, 974)),
        "back_tr": ((1640, 950, 2410), (1044, 498)),
        "back_br": ((1640, 950, 890), (1036, 918)),
        "back_tl": ((1640, -400, 2410), (697, 486)),
        "back_bl": ((1640, -400, 890), (676, 893)),
        "mid": ((2350, -400, 1660), (608, 686)),
        "low_l": ((2350, -200, 330), (637, 1120)),
        "low_r": ((2350, 100, 330), (727, 1136)),
        "sign_tl": ((2364, 370, 1985), (831, 590)),
        "sign_tr": ((2364, 810, 1985), (973, 583)),
        "sign_br": ((2364, 810, 1650), (978, 697)),
        "sign_bl": ((2364, 370, 1650), (834, 703)),
        "clamp_1": ((2219, -200, 752), (672, 991)),
        "clamp_2": ((2219, 200, 752), (773, 1006)),
        "clamp_3": ((2219, -200, 512), (668, 1066)),
        "clamp_4": ((2219, 200, 512), (770, 1083)),
        "cyl_1": ((2050, 545, 752), (883, 1013)),
        "cyl_2": ((2050, 545, 512), (880, 1090)),
        "rack_br": ((775, 1590, 585), (1194, 981)),
        "rack_tr": ((775, 1590, 1090), (1190, 852)),
        "rack_tl": ((775, 985, 1090), (1070, 841)),
        "rack_2": ((-405, 985, 1090), (1088, 820)),
        "rack_3": ((-1210, 985, 1090), (1097, 809)),
        "jack": ((1310, 860, 20), (1002, 1163)),
        "jack_2": ((1310, 860, 395), (1006, 1048)),
        "arm": ((1330, -535, 2895), (713, 391)),
    },
}


def rot(yaw, pitch, roll):
    f = np.array([np.cos(pitch) * np.cos(yaw), np.cos(pitch) * np.sin(yaw), np.sin(pitch)])
    r = np.array([np.sin(yaw), -np.cos(yaw), 0])
    u = np.cross(r, f)
    return np.array([np.cos(roll) * r + np.sin(roll) * u, -np.sin(roll) * r + np.cos(roll) * u, f])


def project(cam, X, size):
    """cam : œil (m), lacet, tangage, roulis (rad), focale (milliers de pixels)."""
    q = (X - cam[:3]) @ rot(*cam[3:6]).T
    return np.stack([size[0] / 2 + cam[6] * 1000 * q[:, 0] / q[:, 2], size[1] / 2 - cam[6] * 1000 * q[:, 1] / q[:, 2]], 1)


def solve(data):
    names, photos = list(data["points"]), data["photos"]
    X0 = np.array([data["points"][n][0] for n in names], float) / 1000
    U = [np.array([data["points"][n][1 + i] or (np.nan, np.nan) for n in names], float) for i in range(len(photos))]
    m = 7 * len(photos)

    def residuals(v):
        out, D = [], v[m:].reshape(-1, 3)
        for i, (size, _, _) in enumerate(photos):
            e = np.nan_to_num((project(v[7 * i:7 * i + 7], X0 + D, size) - U[i]) / 2.5)
            out.append((e / (1 + (np.linalg.norm(e, axis=1) / 4) ** 2)[:, None] ** .25).ravel())
        d = D / SIG
        return np.concatenate(out + [(d / (1 + (d / 2) ** 2) ** .25).ravel()])

    v = np.concatenate([[*p[:3], *np.radians(p[3:]), f] for _, f, p in photos] + [np.zeros(3 * len(names))])
    lam, r = 1e-3, residuals(v)
    for _ in range(300):
        J = np.stack([(residuals(v + h) - r) / 1e-5 for h in np.eye(len(v)) * 1e-5], 1)
        A = J.T @ J
        w = v - np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), J.T @ r)
        q = residuals(w)
        if q @ q < r @ r:
            done = r @ r - q @ q < 1e-7 * (r @ r)
            v, r, lam = w, q, max(lam / 4, 1e-9)
            if done:
                break
        elif (lam := lam * 5) > 1e10:
            break
    for i, (size, _, _) in enumerate(photos):
        c = v[7 * i:7 * i + 7]
        off = np.linalg.norm(project(c, X0, size) - U[i], axis=1)
        print(f"photo {i} : eye {c[:3].round(3)} lacet, tangage, roulis {np.degrees(c[3:6]).round(2)} f {c[6] * 1000:.1f}",
              f"| écart du modèle : médian {np.nanmedian(off):.0f} px, max {np.nanmax(off):.0f} px")
    for n, d in zip(names, v[m:].reshape(-1, 3) * 1000):
        if np.abs(d).max() > 60:
            print(f"  {n:12s} d = {d.round()}")


if __name__ == "__main__":
    for name, data in (("site", SITE), ("cage", CAGE)):
        print(name)
        solve(data)
