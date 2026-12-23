#!/usr/bin/env python3
"""Contrôle du GLB livré : poids, arborescence, pivots. usage : python3 check.py lx6.glb"""
import json
import struct
import sys
from pathlib import Path

LIMIT = 5_000_000
# Pivots attendus, en mètres dans le repère glTF (x avant, y haut, z droite)
PIVOTS = {
    "mast": ("rig", (1.19, 1.4, 0)),
    "rotary_head": ("mast", (2.05, 3.632, 0)),
    "rod_string": ("rotary_head", (2.05, 3.33, 0)),
    "cage": ("mast", (2.36, 1.65, -.25)),
    "cage_door": ("cage", (2.36, 1.65, -.25)),
    "rod_clamps": ("mast", (2.05, .58, 0)),
    "crawler_left": ("rig", (-.835, .266, -.8)),
    "crawler_right": ("rig", (-.835, .266, .8)),
    "tilt_cylinder_barrels": ("rig", (.84, 1, 0)),
    "tilt_cylinder_rods": ("mast", (1.125, 1.61, 0)),
}
data = Path(sys.argv[1]).read_bytes()
magic, version, _, n, kind = struct.unpack("<4sII I4s", data[:20])
assert (magic, version, kind) == (b"glTF", 2, b"JSON"), "ce n'est pas un GLB 2.0"
g = json.loads(data[20:20 + n])
nodes = g["nodes"]
parent = {c: i for i, x in enumerate(nodes) for c in x.get("children", [])}
byname = {x.get("name"): i for i, x in enumerate(nodes)}


def world(i):
    p = [0, 0, 0]
    while i is not None:
        assert "matrix" not in nodes[i] and nodes[i].get("scale", [1, 1, 1]) == [1, 1, 1], nodes[i]
        p = [a + b for a, b in zip(p, nodes[i].get("translation", [0, 0, 0]))]
        i = parent.get(i)
    return p


for name, (up, at) in PIVOTS.items():
    i = byname[name]
    assert nodes[parent[i]]["name"] == up, f"{name} devrait dépendre de {up}"
    assert all(abs(a - b) < .002 for a, b in zip(world(i), at)), f"{name} : pivot {world(i)}, attendu {at}"
    assert nodes[i].get("children"), f"{name} est vide"
assert all("uri" not in x for x in g["images"]), "textures non embarquées"
assert len(data) < LIMIT, f"{len(data) / 1e6:.2f} Mo, limite {LIMIT / 1e6:.0f} Mo"
print(f"OK : {len(data) / 1e6:.2f} Mo, {len(PIVOTS)} pivots, {len(g['images'])} textures embarquées")
