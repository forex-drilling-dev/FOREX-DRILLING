#!/usr/bin/env python3
"""Planche de marquages de la LX6 (decals.png + decals.json), lue par build.py.

usage : python3 decals.py <photo_plaque_lx6.jpeg> <dossier_sortie>
La plaque constructeur est redressée depuis la photo ; tout le reste est dessiné ici.
Les affiches de tiers visibles sur les photos (donneur d'ordre, QR code, portrait)
sont volontairement absentes.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance

photo, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
ROOT = Path(__file__).resolve().parents[2]
LOGO = ROOT / "LIVRAISON-LOGO-FOREX-DRILLING/SVG/Logo_Forex_Drilling_clrs.svg"

SIZE = 2048
R = {  # x, y, w, h en pixels
    "forex": (8, 8, 1000, 420),
    "plate": (1024, 8, 760, 300),
    "blmark": (1024, 320, 420, 130),
    "ppe": (8, 440, 1000, 140),
    "stripes": (8, 592, 1000, 110),
    "warning": (1024, 464, 476, 360),
    "caution": (1024, 836, 400, 520),
    "safe": (1440, 836, 330, 420),
    "panel": (8, 716, 440, 480),
    "gauge": (460, 716, 220, 220),
    "db": (694, 716, 130, 170),
    "console": (8, 1210, 900, 250),
    "flag": (460, 950, 256, 256),
    "tag": (840, 716, 110, 190),
    "sheet": (1440, 1270, 330, 230),
}


def picto(i):
    c = 70 + i * 143
    blue, red = "#1C3F94", "#C4161C"
    w = 'fill="#fff"'
    head = f'<circle cx="{c}" cy="66" r="24" {w}/>'
    art = [
        head + f'<path d="M{c-30} 60a30 30 0 0 1 60 0z" {w}/><rect x="{c-36}" y="57" width="72" height="7" fill="{blue}"/><rect x="{c-36}" y="55" width="72" height="5" {w}/>',
        head + f'<path d="M{c-28} 62a28 28 0 0 1 56 0" fill="none" stroke="#fff" stroke-width="6"/><rect x="{c-34}" y="54" width="14" height="28" rx="5" {w}/><rect x="{c+20}" y="54" width="14" height="28" rx="5" {w}/>',
        head + f'<rect x="{c-26}" y="54" width="23" height="15" rx="5" fill="{blue}"/><rect x="{c+3}" y="54" width="23" height="15" rx="5" fill="{blue}"/>',
        f'<path d="M{c-22} 34h40v44c0 20-10 28-20 28s-20-8-20-28z" {w}/><path d="M{c-8} 34v30M{c+5} 34v30" stroke="{blue}" stroke-width="4"/>',
        f'<path d="M{c-18} 30h28v40l24 12v18h-52z" {w}/><rect x="{c-18}" y="93" width="52" height="7" fill="{blue}"/>',
        f'<path d="M{c-14} 100V56a5 5 0 0 1 9 0V40a5 5 0 0 1 9 0v-4a5 5 0 0 1 9 0v8a5 5 0 0 1 9 0v36c0 14-8 20-18 20z" fill="#111"/>',
        f'<circle cx="{c}" cy="38" r="9" fill="#111"/><path d="M{c} 48v26M{c} 74l-15 26M{c} 74l15 26M{c-18} 60l18-6 18 6" stroke="#111" stroke-width="9" fill="none" stroke-linecap="round"/>',
    ][i]
    if i < 5:
        return f'<circle cx="{c}" cy="70" r="63" fill="#fff"/><circle cx="{c}" cy="70" r="60" fill="{blue}"/>{art}'
    return (f'<circle cx="{c}" cy="70" r="63" fill="#fff"/>{art}'
            f'<circle cx="{c}" cy="70" r="55" fill="none" stroke="{red}" stroke-width="11"/>'
            f'<path d="M{c-39} 31L{c+39} 109" stroke="{red}" stroke-width="10"/>')


def dial(cx, cy, r, a, face="#F2F2EC", ink="#222"):
    import math
    t = "".join(
        f'<path d="M{cx+math.cos(b)*r*.72:.1f} {cy+math.sin(b)*r*.72:.1f}L{cx+math.cos(b)*r*.86:.1f} {cy+math.sin(b)*r*.86:.1f}" stroke="{ink}" stroke-width="{r*.035:.1f}"/>'
        for b in [math.radians(135 + k * 27) for k in range(11)])
    b = math.radians(a)
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#9A9C9C"/><circle cx="{cx}" cy="{cy}" r="{r*.9}" fill="{face}"/>{t}'
            f'<path d="M{cx} {cy}L{cx+math.cos(b)*r*.68:.1f} {cy+math.sin(b)*r*.68:.1f}" stroke="#C4161C" stroke-width="{r*.06:.1f}"/><circle cx="{cx}" cy="{cy}" r="{r*.1}" fill="{ink}"/>')


def at(key, body):
    x, y, w, h = R[key]
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'


FONT = 'font-family="Helvetica Neue, Helvetica, Arial" font-weight="700"'
leds = "".join(f'<circle cx="{62+k*35}" cy="98" r="9" fill="{"#2E8B45" if k == 3 else "#22262A"}"/>' for k in range(10))
hatch = "".join(f'<path d="M{k*44-60} 360l60-360h22l-60 360z" fill="#111"/>' for k in range(18))
lines = lambda x, y, w, n, s: "".join(f'<rect x="{x}" y="{y+k*s}" width="{w*(0.72 if k % 3 == 2 else 1)}" height="6" fill="#8b9096"/>' for k in range(n))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}">
<defs><linearGradient id="s" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F4F5F6"/><stop offset=".55" stop-color="#D9DCDF"/><stop offset="1" stop-color="#EEF0F1"/></linearGradient></defs>
{at("forex", '<rect width="1000" height="420" fill="url(#s)"/>')}
{at("ppe", "".join(picto(i) for i in range(7)))}
{at("stripes", '<rect width="1000" height="110" fill="#ECECE8"/>' + "".join(f'<path d="M{k*100-110} 110L{k*100} 0h50l-110 110z" fill="#C1121C"/>' for k in range(12)))}
{at("warning", f'<rect width="476" height="360" fill="#F0B400"/>{hatch}<rect x="26" y="26" width="424" height="308" fill="#fff"/><rect x="40" y="40" width="396" height="84" fill="#F0641E" stroke="#111" stroke-width="4"/><path d="M58 108l32-56 32 56z" fill="#111"/><path d="M90 72v18M90 96v6" stroke="#F0641E" stroke-width="7"/><text x="134" y="101" {FONT} font-size="56" fill="#111">WARNING</text><g fill="#111"><circle cx="105" cy="200" r="34"/><circle cx="155" cy="262" r="28"/></g><g stroke="#111" stroke-width="14">' + "".join(f'<path d="M105 200l{48*c:.0f} {48*s:.0f}"/><path d="M155 262l{40*c:.0f} {40*s:.0f}"/>' for c, s in [(1,0),(-1,0),(0,1),(0,-1),(.7,.7),(-.7,.7),(.7,-.7),(-.7,-.7)]) + f'</g><circle cx="105" cy="200" r="13" fill="#fff"/><circle cx="155" cy="262" r="10" fill="#fff"/><path d="M217 140v170" stroke="#111" stroke-width="4"/><text x="229" y="190" {FONT} font-size="35" fill="#111">ROTATING</text><text x="229" y="232" {FONT} font-size="35" fill="#111">PARTS</text><text x="229" y="294" {FONT} font-size="35" fill="#111">KEEP AWAY</text>')}
{at("caution", f'<rect width="400" height="520" fill="#F5D60A"/><rect x="12" y="12" width="376" height="110" fill="#111"/><text x="200" y="92" text-anchor="middle" {FONT} font-size="78" fill="#F5D60A">CAUTION</text><g {FONT} fill="#111" text-anchor="middle"><text x="200" y="190" font-size="42">EAR PROTECTION</text><text x="200" y="240" font-size="42">MAY BE</text><text x="200" y="290" font-size="42">REQUIRED</text></g><circle cx="200" cy="405" r="84" fill="#1C3F94"/><circle cx="200" cy="405" r="34" fill="#fff"/><path d="M158 402a42 42 0 0 1 84 0" fill="none" stroke="#fff" stroke-width="9"/><rect x="146" y="392" width="21" height="42" rx="7" fill="#fff"/><rect x="233" y="392" width="21" height="42" rx="7" fill="#fff"/>')}
{at("safe", f'<rect width="330" height="420" fill="#FAFAF7"/><rect x="60" y="50" width="210" height="210" rx="22" fill="none" stroke="#2A8A3E" stroke-width="18"/><path d="M105 155l45 50 90-115" fill="none" stroke="#2A8A3E" stroke-width="26"/><text x="165" y="325" text-anchor="middle" {FONT} font-size="42" fill="#222">SAFE TO</text><text x="165" y="375" text-anchor="middle" {FONT} font-size="42" fill="#222">USE</text>')}
{at("sheet", f'<rect width="330" height="230" fill="#FAFAF7"/><rect x="18" y="18" width="294" height="30" fill="#1C3F94"/>{lines(18, 66, 294, 9, 17)}')}
{at("panel", f'<rect width="440" height="480" rx="14" fill="#C9CCCB"/><rect x="10" y="10" width="420" height="460" rx="8" fill="#D8DAD8"/><rect x="40" y="34" width="360" height="34" fill="#8D9296"/>{leds}<circle cx="96" cy="190" r="24" fill="#22262A"/><circle cx="180" cy="176" r="30" fill="#22262A"/><circle cx="262" cy="176" r="26" fill="#22262A"/>{dial(346, 200, 46, 250, "#22262A", "#EDEDED")}{dial(212, 312, 84, 220, "#1E2226", "#EDEDED")}{dial(86, 330, 44, 200, "#22262A", "#EDEDED")}{dial(346, 330, 44, 300, "#22262A", "#EDEDED")}<rect x="40" y="420" width="360" height="26" fill="#8D9296"/>')}
{at("gauge", dial(110, 110, 108, 215))}
{at("db", f'<rect width="130" height="170" fill="#9A9EA0"/><rect x="6" y="6" width="118" height="158" fill="none" stroke="#33383B" stroke-width="5"/><text x="65" y="70" text-anchor="middle" {FONT} font-size="34" fill="#22262A">LwA</text><text x="65" y="136" text-anchor="middle" {FONT} font-size="34" fill="#22262A">104dB</text>')}
{at("console", f'<rect width="900" height="250" fill="#E8E7E1"/><rect y="34" width="900" height="182" fill="#8B8F92"/><g fill="#22262A">' + "".join(f'<rect x="{x}" y="60" width="{w}" height="130" rx="8"/>' for x, w in [(60, 250), (520, 200)]) + f'</g><g fill="#EDEDED" {FONT} font-size="14">' + "".join(f'<rect x="{70+k*48}" y="196" width="34" height="9"/>' for k in range(5)) + f'</g>{dial(420, 120, 46, 230)}{dial(810, 120, 46, 190)}')}
{at("flag", "".join(f'<rect x="{x*85.4}" y="{y*85.4}" width="86" height="86" fill="{"#C8141E" if (x+y)%2==0 else "#F4F2EE"}"/>' for x in range(3) for y in range(3)))}
{at("tag", f'<rect width="110" height="190" rx="10" fill="#F4F2EE"/><circle cx="55" cy="60" r="34" fill="none" stroke="#C4161C" stroke-width="9"/><path d="M31 36l48 48" stroke="#C4161C" stroke-width="8"/><g {FONT} font-size="23" fill="#222" text-anchor="middle"><text x="55" y="130">LIFTING</text><text x="55" y="160">POINT</text></g>')}
</svg>'''
(out / "decals.svg").write_text(svg)
subprocess.run(["rsvg-convert", str(out / "decals.svg"), "-o", str(out / "decals.png")], check=True)
atlas = Image.open(out / "decals.png").convert("RGBA")

# Logo officiel sur son panneau
x, y, w, h = R["forex"]
subprocess.run(["rsvg-convert", "-w", str(w - 20), str(LOGO), "-o", str(out / "logo.png")], check=True)
logo = Image.open(out / "logo.png").convert("RGBA")
atlas.alpha_composite(logo, (x + 10, y + (h - logo.height) // 2 + 6))


def homography(src, dst):
    a = []
    for (X, Y), (u, v) in zip(dst, src):
        a += [[X, Y, 1, 0, 0, 0, -u * X, -u * Y], [0, 0, 0, X, Y, 1, -v * X, -v * Y]]
    return np.linalg.solve(np.array(a, float), np.array(src, float).reshape(8))


# Plaque Boart Longyear LX6 : coins relevés sur la photo 1200 x 1600 du poste de commande
x, y, w, h = R["plate"]
corners = [(440 + 474 / 2, 1000 + 160 / 2), (440 + 1194 / 2, 1000 + 114 / 2),
           (440 + 1189 / 2, 1000 + 404 / 2), (440 + 470 / 2, 1000 + 463 / 2)]
plate = Image.open(photo).convert("RGB").transform(
    (w, h), Image.PERSPECTIVE, homography(corners, [(0, 0), (w, 0), (w, h), (0, h)]), Image.BICUBIC)
plate = ImageEnhance.Brightness(plate).enhance(1.12)
atlas.paste(plate, (x, y))

# Marque seule, en sombre sur fond transparent, extraite de la même plaque
g = np.asarray(plate.convert("L"), float)[60:235, 25:460]
a = np.clip((g - g.mean() - 34) / 36, 0, 1)
mark = np.zeros((*a.shape, 4), np.uint8)
mark[..., :3] = (34, 38, 42)
mark[..., 3] = (a * 255).astype(np.uint8)
x, y, w, h = R["blmark"]
m = Image.fromarray(mark)
m.thumbnail((w, h), Image.LANCZOS)
atlas.alpha_composite(m, (x + (w - m.width) // 2, y + (h - m.height) // 2))
atlas.save(out / "decals.png")

# Tôle perforée : tuile de deux trous en quinconce
S = 128
yy, xx = np.mgrid[0:S, 0:S] / S
d = np.minimum.reduce([np.hypot(xx - cx, yy - cy) for cx, cy in [(.25, .25), (.75, .75), (1.25, .25), (-.25, .75), (.25, 1.25), (.75, -.25)]])
perf = np.zeros((S, S, 4), np.uint8)
perf[..., :3] = (150, 150, 146)
perf[..., 3] = (np.clip((d - .235) * S / 2 + .5, 0, 1) * 255).astype(np.uint8)
Image.fromarray(perf).save(out / "perf.png")

(out / "decals.json").write_text(json.dumps({"size": SIZE, "rects": R}))
