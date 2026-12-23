"""Rendus de contrôle à confronter aux photos.
blender -b --factory-startup -P preview.py -- <dossier_textures> <dossier_sortie> [vues...]"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).parent))
import kit
import rig

args = sys.argv[sys.argv.index("--") + 1:]
TEX, OUT, WANT = Path(args[0]), Path(args[1]), args[2:]
kit.RECTS.update(json.loads((TEX / "decals.json").read_text())["rects"])

bpy.ops.wm.read_factory_settings(use_empty=True)
rig.build()
try:
    import site_props
    site_props.build()
except ImportError:
    pass
objs = kit.build_objects()
print("TRIS", {k: sum(len(p.vertices) - 2 for p in o.data.polygons) for k, o in objs.items()},
      sum(len(p.vertices) - 2 for o in objs.values() for p in o.data.polygons))


def mat(name, img=None, emit=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    if img:
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(img))
        l.new(t.outputs["Color"], p.inputs["Base Color"])
        l.new(t.outputs["Alpha"], p.inputs["Alpha"])
        p.inputs["Roughness"].default_value = .45
    else:
        c, q = n.new("ShaderNodeVertexColor"), n.new("ShaderNodeVertexColor")
        c.layer_name, q.layer_name = "bc", "prm"
        s = n.new("ShaderNodeSeparateColor")
        l.new(c.outputs["Color"], p.inputs["Base Color"])
        l.new(q.outputs["Color"], s.inputs["Color"])
        l.new(s.outputs[0], p.inputs["Roughness"])
        l.new(s.outputs[1], p.inputs["Metallic"])
    return m


body, dec, prf = mat("body"), mat("decal", TEX / "decals.png"), mat("perf", TEX / "perf.png")
for (node, cls), o in objs.items():
    o.data.materials.append({"decal": dec, "perf": prf}.get(cls, body))

for (node, cls), o in list(objs.items()):
    if node == "chain_link":
        for f in rig.chain_frames():
            d = o.copy()
            d.matrix_world = Matrix(f)
            bpy.context.scene.collection.objects.link(d)
        o.hide_render = True

sc = bpy.context.scene
if not any(k[0].startswith("ground") for k in objs):
    bpy.ops.mesh.primitive_plane_add(size=60)
    g = bpy.data.materials.new("g")
    g.use_nodes = True
    next(x for x in g.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.2, .16, .13, 1)
    bpy.context.object.data.materials.append(g)
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
next(x for x in w.node_tree.nodes if x.type == "BACKGROUND").inputs[0].default_value = (.55, .62, .7, 1)
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.data.angle = 2.6, .15
sun.rotation_euler = (math.radians(48), math.radians(-14), math.radians(-35))
sc.collection.objects.link(sun)

V = {  # œil, cible, focale (24x36), format ; numéros = photos de référence
    "p12": ((-3.7, -2.75, 2.05), (0, .1, 2.35), 19, (900, 1200)),
    "p20": ((-.6, -7.4, 1.5), (-.25, 0, 1.9), 26, (1400, 1050)),
    "p23": ((6.0, .15, 1.75), (1.5, .28, 1.75), 24, (1400, 1050)),
    "p15": ((-4.7, 3.7, 1.8), (.2, .5, 2.7), 20, (900, 1200)),
    "p08": ((8.2, -.2, 1.6), (1.0, .1, 4.1), 22, (900, 1200)),
    "p09": ((-.5, 5.6, 1.7), (.2, 0, 2.9), 20, (900, 1200)),
    "p14": ((5.4, -2.9, 1.7), (1.6, .2, 4.4), 28, (900, 1200)),
    "p11": ((-7.6, -.2, 1.7), (0, 0, 2.6), 26, (1200, 1200)),
    "top": ((-6, -7, 5.4), (.1, 0, 1.4), 32, (1500, 1100)),
    "head": ((5.2, -2.2, 4.4), (1.9, .15, 4.2), 40, (900, 1200)),
    "cab": ((-1.2, -3.9, 1.9), (.7, -.8, 1.2), 28, (1400, 1000)),
    "full": ((-8.5, -10, 3.2), (.3, 0, 3.9), 34, (1000, 1300)),
    "wide": ((-9.5, -9.5, 4.2), (.3, .3, 2.9), 34, (1600, 1000)),
    "wide2": ((9.5, -8, 3.4), (.6, 0, 2.9), 34, (1600, 1000)),
}
sc.render.engine = "CYCLES"
pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "METAL"
pr.get_devices()
for d in pr.devices:
    d.use = d.type != "CPU"
sc.cycles.device = "GPU"
sc.cycles.samples = 48
sc.cycles.use_denoising = True
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
OUT.mkdir(parents=True, exist_ok=True)
for k in WANT or V:
    e, t, f, r = V[k]
    cam.location = e
    cam.rotation_euler = (Vector(t) - Vector(e)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = f
    cam.data.sensor_fit = "HORIZONTAL" if r[0] >= r[1] else "VERTICAL"
    sc.render.resolution_x, sc.render.resolution_y = r
    sc.render.image_settings.file_format = "JPEG"
    sc.render.filepath = str(OUT / f"{k}.jpg")
    bpy.ops.render.render(write_still=True)
