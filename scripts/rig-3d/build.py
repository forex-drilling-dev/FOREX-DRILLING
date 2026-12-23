"""Construit la scène LX6, cuit les textures et exporte un GLB brut.
blender -b --factory-startup -P build.py -- <dossier_textures> <sortie.glb> [taille_atlas]

Un seul atlas (couleur + occlusion/rugosité/métal) pour toutes les tôles ; les petites
pièces (vis, flexibles, treillis) portent leur couleur, déjà ombrée, sur les sommets."""
import json
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).parent))
import kit
import rig
import site_props

args = sys.argv[sys.argv.index("--") + 1:]
TEX, OUT = Path(args[0]), Path(args[1])
SIZE = int(args[2]) if len(args) > 2 else 4096
GROUND = 2048
t0 = time.time()


def log(m):
    print(f"[{time.time() - t0:5.1f}s] {m}", flush=True)


kit.RECTS.update(json.loads((TEX / "decals.json").read_text())["rects"])
OUT.unlink(missing_ok=True)      # un échec ne doit pas laisser l'ancien export en place
bpy.ops.wm.read_factory_settings(use_empty=True)
rig.build()
site_props.build()
objs = kit.build_objects()
sc = bpy.context.scene
log(f"{kit.STATS['flipped']} pièces remises à l'endroit")
log(f"modèle : {sum(len(p.vertices) - 2 for o in objs.values() for p in o.data.polygons)} triangles")

sc.render.engine = "CYCLES"
pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "METAL"
pr.get_devices()
for d in pr.devices:
    d.use = d.type != "CPU"
sc.cycles.device = "GPU"
sc.cycles.use_denoising = False
sc.render.bake.margin = 2         # moins que l'écart entre îlots, sinon un objet déborde sur l'autre
sc.render.bake.use_clear = False


class Nodes:
    """Écriture compacte des graphes de nuanceurs."""

    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.t.nodes.clear()
        self.out = self.t.nodes.new("ShaderNodeOutputMaterial")
        self.pos = self.n("ShaderNodeNewGeometry").outputs["Position"]

    def n(self, kind, **kw):
        x = self.t.nodes.new(kind)
        for k, v in kw.items():
            setattr(x, k, v)
        return x

    def link(self, src, dst):
        if hasattr(src, "links"):
            self.t.links.new(src, dst)
        else:
            dst.default_value = src

    def math(self, op, a, b=0.0, c=None, clamp=False):
        x = self.n("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b) if c is None else (a, b, c)):
            self.link(v, x.inputs[i])
        return x.outputs[0]

    def noise(self, scale, detail=4, sc3=None):
        x = self.n("ShaderNodeTexNoise")
        x.inputs["Scale"].default_value = scale
        x.inputs["Detail"].default_value = detail
        p = self.pos
        if sc3:
            v = self.n("ShaderNodeVectorMath", operation="MULTIPLY")
            self.link(p, v.inputs[0])
            v.inputs[1].default_value = sc3
            p = v.outputs[0]
        self.link(p, x.inputs["Vector"])
        return x.outputs[0]

    def ramp(self, v, a, b, lo=0.0, hi=1.0):
        x = self.n("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        self.link(v, x.inputs["Value"])
        for k, q in zip(("From Min", "From Max", "To Min", "To Max"), (a, b, lo, hi)):
            x.inputs[k].default_value = q
        return x.outputs[0]

    def mix(self, f, a, b, mode="MIX"):
        x = self.n("ShaderNodeMix", data_type="RGBA", blend_type=mode)
        ins = [i for i in x.inputs if i.type == "RGBA"]
        self.link(f, x.inputs[0])
        for v, i in zip((a, b), ins):
            self.link((*kit.lin(v), 1) if isinstance(v, str) else v, i)
        return next(o for o in x.outputs if o.type == "RGBA")

    def ao(self, dist, local):
        x = self.n("ShaderNodeAmbientOcclusion", samples=24, only_local=local)
        x.inputs["Distance"].default_value = dist
        return x.outputs["AO"]

    def attr(self, name):
        return self.n("ShaderNodeVertexColor", layer_name=name).outputs["Color"]

    def split(self, c):
        x = self.n("ShaderNodeSeparateColor")
        self.link(c, x.inputs[0])
        return x.outputs

    def join(self, *rgb):
        x = self.n("ShaderNodeCombineColor")
        for v, i in zip(rgb, x.inputs):
            self.link(v, i)
        return x.outputs[0]

    def emit(self, c):
        e = self.n("ShaderNodeEmission")
        self.link(c, e.inputs[0])
        self.link(e.outputs[0], self.out.inputs[0])


def body_graph(mode, local):
    """mode : 'color', 'orm' (atlas) ou 'vertex' (couleur ombrée)."""
    g = Nodes(f"bake_{mode}_{local}")
    rough, metal, dirt = g.split(g.attr("prm"))[:3]
    z = g.n("ShaderNodeSeparateXYZ")
    g.link(g.pos, z.inputs[0])
    z = z.outputs[2]
    tight, wide = g.ao(.09, local), g.ao(.7, local)
    fine, big = g.noise(9, 6), g.noise(1.7, 4)
    cav = g.math("MULTIPLY", g.ramp(tight, .98, .45), g.ramp(fine, .3, .62))
    splash = g.math("MULTIPLY", g.ramp(z, 1.0, .12), g.ramp(g.math("ADD", fine, g.ramp(z, .75, .05, 0, .34)), .5, .78))
    streak = g.math("MULTIPLY", g.ramp(g.noise(1, 3, (26, 26, 1.1)), .58, .8), g.ramp(big, .42, .68))
    speck = g.math("MULTIPLY", g.ramp(g.noise(38, 2), .66, .76), g.ramp(big, .45, .7))
    d = g.math("ADD", g.math("MULTIPLY", cav, .62), g.math("MULTIPLY", splash, .72 if not local else 0))
    d = g.math("ADD", d, g.math("ADD", g.math("MULTIPLY", streak, .2), g.math("MULTIPLY", speck, .3)))
    d = g.math("MULTIPLY", d, g.math("ADD", g.math("MULTIPLY", dirt, 1.15), .05), clamp=True)
    mud = g.mix(g.ramp(big, .35, .65), "#4E3A2D", "#80624C")
    col = g.mix(d, g.attr("bc"), mud)
    if mode == "color":
        g.emit(col)
    elif mode == "orm":
        g.emit(g.join(wide, g.math("ADD", g.math("MULTIPLY", rough, g.math("SUBTRACT", 1, d)), g.math("MULTIPLY", d, .86)),
                      g.math("MULTIPLY", metal, g.math("SUBTRACT", 1, d))))
    else:
        g.emit(g.mix(1.0, col, g.join(*[g.ramp(wide, 0, 1, .3, 1)] * 3), "MULTIPLY"))
    return g


def ground_graph(mode):
    g = Nodes(f"ground_{mode}")
    plate = g.ramp(g.split(g.attr("prm"))[1], .1, .2)
    xyz = g.n("ShaderNodeSeparateXYZ")
    g.link(g.pos, xyz.inputs[0])
    x, y, z = xyz.outputs
    big, mid, fine = g.noise(.55, 4), g.noise(2.6, 6), g.noise(11, 8)
    grit = g.noise(46, 8)
    pud = g.math("MULTIPLY", g.ramp(g.math("ADD", big, g.math("MULTIPLY", z, -2.4)), .54, .6), g.ramp(mid, .3, .42))
    mud = g.mix(g.ramp(fine, .3, .7), "#4A3024", "#7D5A45")
    mud = g.mix(g.ramp(mid, .5, .72), mud, "#97765E")
    mud = g.mix(g.ramp(grit, .52, .7), mud, "#3E281D")
    mud = g.mix(g.ramp(grit, .36, .25), mud, "#A98B74")
    mud = g.mix(pud, mud, "#3D2C22")
    smear = g.math("MULTIPLY", g.ramp(g.math("ADD", mid, g.math("MULTIPLY", fine, .35)), .62, .8), g.ramp(g.noise(.9, 3), .38, .6))
    steel = g.mix(g.ramp(g.noise(1, 5, (1.2, 9, 1)), .3, .7), "#26211E", "#453B34")
    steel = g.mix(smear, steel, "#6E513F")
    col = g.mix(plate, mud, steel)
    # Trou de forage : fond noir, déblais humides autour
    r = g.n("ShaderNodeVectorMath", operation="DISTANCE")
    g.link(g.pos, r.inputs[0])
    r.inputs[1].default_value = (site_props.HOLE.x * .001, 0, 0)
    r = r.outputs["Value"]
    spoil = g.math("MULTIPLY", g.ramp(g.math("ADD", r, g.math("MULTIPLY", mid, .16)), .42, .27), g.math("SUBTRACT", 1, plate))
    col = g.mix(spoil, col, g.mix(g.ramp(grit, .35, .65), "#5E4A3D", "#94796A"))
    col = g.mix(g.ramp(r, .1, .078), col, "#050403")
    ao = g.ao(1.1, False)
    if mode == "color":
        g.emit(g.mix(1.0, col, g.join(*[g.ramp(ao, 0, 1, .38, 1)] * 3), "MULTIPLY"))
    elif mode == "orm":
        rm = g.math("SUBTRACT", g.ramp(fine, .2, .8, .72, .95), g.math("MULTIPLY", pud, .46))
        rs = g.math("ADD", g.ramp(mid, .3, .7, .4, .62), g.math("MULTIPLY", smear, .4))
        r = g.math("ADD", g.math("MULTIPLY", rm, g.math("SUBTRACT", 1, plate)), g.math("MULTIPLY", rs, plate))
        g.emit(g.join(ao, r, g.math("MULTIPLY", plate, g.math("MULTIPLY", g.math("SUBTRACT", 1, smear), .15))))
    elif mode == "alpha":
        c = [g.math("POWER", g.math("ABSOLUTE", g.math("DIVIDE", v, k)), 3) for v, k in ((x, 7.35), (y, 5.95))]
        r = g.math("ADD", g.math("POWER", g.math("ADD", *c), 1 / 3), g.math("MULTIPLY", g.math("SUBTRACT", mid, .5), .16))
        g.emit(g.join(*[g.ramp(r, .97, .72)] * 3))
    else:
        b = g.n("ShaderNodeBump")
        b.inputs["Strength"].default_value = .55
        b.inputs["Distance"].default_value = .05
        h = g.math("ADD", g.math("ADD", g.math("MULTIPLY", fine, .55), mid), g.math("MULTIPLY", grit, .3))
        h = g.math("MULTIPLY", h, g.math("MULTIPLY", g.math("SUBTRACT", 1, pud), g.math("SUBTRACT", 1, g.math("MULTIPLY", plate, .92))))
        g.link(h, b.inputs["Height"])
        s = g.n("ShaderNodeBsdfDiffuse")
        g.link(b.outputs[0], s.inputs["Normal"])
        g.link(s.outputs[0], g.out.inputs[0])
    return g


def select(obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]


def new_image(name, size, data):
    im = bpy.data.images.new(name, size, size, alpha=False, float_buffer=False, is_data=data)
    im.generated_color = (1, 1, 1, 1) if data else (.5, .5, .5, 1)
    return im


def bake(obs, graph, image=None, samples=16, kind="EMIT"):
    for o in obs:
        o.data.materials.clear()
        o.data.materials.append(graph.m)
    if image:
        t = graph.n("ShaderNodeTexImage", image=image)
        graph.t.nodes.active = t
    sc.cycles.samples = samples
    select(obs)
    bpy.ops.object.bake(type=kind, target="IMAGE_TEXTURES" if image else "VERTEX_COLORS")


def visible(nodes):
    """Seules ces pièces portent ombre. Les marquages, posés à 2 mm, saliraient leur support."""
    for (node, cls), o in objs.items():
        o.hide_render = node not in nodes or cls in ("decal", "perf", "beacon")


# UV de l'atlas. Un chanfrein de 4 mm est plus fin qu'un texel : déplié à part, il prend
# la couleur du voisin. On le replie sur le bord de la face qu'il prolonge.
def chamfers(bm):
    """[(face, {sommet: (face porteuse, sommet porteur)})], porteuses toujours traitées avant.
    Le repli se fait en cascade : grande face, chanfrein, chant de tôle, chanfrein suivant."""
    def pairs(f):
        ls = f.loops
        n = [l.edge.calc_length() for l in ls]
        if len(ls) == 4:
            k = 0 if n[0] + n[2] < n[1] + n[3] else 1
            if n[k] < .02:
                v = [l.vert for l in ls]
                return (v[k], v[k + 1]), (v[(k + 3) % 4], v[(k + 2) % 4])      # reliés par l'arête courte
        elif len(ls) == 3 and max(n) < .03:
            return ()
        return None

    thin = {f: p for f in bm.faces if (p := pairs(f)) is not None}
    out, done = [], {}
    while True:
        layer = []
        for f, pr in thin.items():
            if f in done:
                continue
            for i in (0, 1) if pr else (0,):
                p, q = (pr[0][i], pr[1][i]) if pr else (f.verts[0], f.verts[0])
                hosts = [g for g in p.link_faces if g is not f and q in g.verts and (g not in thin or g in done)]
                if hosts:
                    g = max(hosts, key=lambda h: h.calc_area())
                    layer.append((f, {v: (g, p) for v in (pr[0] if pr else f.verts)} | ({v: (g, q) for v in pr[1]} if pr else {})))
                    break
        if not layer:
            return out
        out += layer
        done.update(layer)


atlas = [o for (n, c), o in objs.items() if c == "atlas"]
select(atlas)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_mode(type="FACE")
folded = {}
for o in atlas:
    bm = bmesh.from_edit_mesh(o.data)
    folded[o] = (bm, chamfers(bm))
    for f in bm.faces:
        f.select_set(True)
    for f, _ in folded[o][1]:
        f.select_set(False)
    bmesh.update_edit_mesh(o.data)
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, margin_method="ADD", area_weight=0, scale_to_bounds=False)
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(shape_method="AABB", margin_method="FRACTION", margin=4.5 / SIZE, rotate=True)
for o, (bm, m) in folded.items():
    uv = bm.loops.layers.uv.active
    for f, verts in m:
        for l in f.loops:
            g, v = verts[l.vert]
            l[uv].uv = next(k for k in g.loops if k.vert is v)[uv].uv
    bmesh.update_edit_mesh(o.data)
bpy.ops.object.mode_set(mode="OBJECT")
log(f"{sum(len(m) for _, m in folded.values())} chanfreins repliés")
log("UV dépliées")

color, orm = new_image("lx6_color", SIZE, False), new_image("lx6_orm", SIZE, True)
# La tête et les tiges se déplacent : cuites seules, pour ne laisser d'ombre sur rien.
MOVING = ("rotary_head", "rod_string")
fixed = tuple(dict.fromkeys(n for n, _ in objs if n not in (*MOVING, "chain_link", "flag", "beacon", "ground")))
for group in (fixed, *((n,) for n in MOVING)):
    local = group is not fixed
    visible(group if local else (*group, "ground"))
    obs = [objs[g, "atlas"] for g in group if (g, "atlas") in objs]
    bake(obs, body_graph("color", local), color)
    bake(obs, body_graph("orm", local), orm)
    small = [o for (n, c), o in objs.items() if n in group and c in ("metal", "matte")]
    for o in small:
        a = o.data.color_attributes.new("col", "BYTE_COLOR", "CORNER")
        o.data.color_attributes.active_color = a
    bake(small, body_graph("vertex", local), samples=24)
    log("cuisson : " + ", ".join(group))

visible(("ground", *fixed))
g = [objs["ground", "ground"]]
gc, go, ga, gn = new_image("sol_color", GROUND, False), new_image("sol_orm", GROUND, True), new_image("sol_alpha", GROUND, True), new_image("sol_normal", GROUND, True)
bake(g, ground_graph("color"), gc, 48)
bake(g, ground_graph("orm"), go, 32)
bake(g, ground_graph("alpha"), ga, 4)
bake(g, ground_graph("normal"), gn, 16, "NORMAL")
log("cuisson du sol")


def pixels(im):
    a = np.empty(len(im.pixels), np.float32)
    im.pixels.foreach_get(a)
    return a


a, m = pixels(gc), pixels(ga)
rgba = bpy.data.images.new("sol_rgba", GROUND, GROUND, alpha=True)
rgba.alpha_mode = "CHANNEL_PACKED"
a[3::4] = m[0::4]
rgba.pixels.foreach_set(a)
WORK = OUT.parent
for im, n in ((color, "lx6_color"), (orm, "lx6_orm"), (rgba, "sol_rgba"), (go, "sol_orm"), (gn, "sol_normal")):
    im.filepath_raw = str(WORK / f"{n}.png")
    im.file_format = "PNG"
    im.save()


# Matériaux finaux
def final(name, base=None, ormi=None, normal=None, vcol=False, rough=.5, metal=0.0, alpha=None, two=False, emission=None, specular=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = rough, metal
    p.inputs["Specular IOR Level"].default_value = .5 * specular
    if base:
        t = n.new("ShaderNodeTexImage")
        t.image = base
        l.new(t.outputs[0], p.inputs["Base Color"])
        if alpha:
            l.new(t.outputs[1], p.inputs["Alpha"])
    if vcol:
        c = n.new("ShaderNodeVertexColor")
        c.layer_name = "col"
        l.new(c.outputs[0], p.inputs["Base Color"])
    if ormi:
        t, s = n.new("ShaderNodeTexImage"), n.new("ShaderNodeSeparateColor")
        t.image = ormi
        l.new(t.outputs[0], s.inputs[0])
        l.new(s.outputs[1], p.inputs["Roughness"])
        l.new(s.outputs[2], p.inputs["Metallic"])
        k = bpy.data.node_groups.get("glTF Material Output")
        if not k:
            k = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
            k.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
        q = n.new("ShaderNodeGroup")
        q.node_tree = k
        l.new(s.outputs[0], q.inputs["Occlusion"])
    if normal:
        t, s = n.new("ShaderNodeTexImage"), n.new("ShaderNodeNormalMap")
        t.image = normal
        l.new(t.outputs[0], s.inputs["Color"])
        l.new(s.outputs[0], p.inputs["Normal"])
    if emission:
        p.inputs["Base Color"].default_value = (*emission, 1)
        p.inputs["Emission Color"].default_value = (*emission, 1)
        p.inputs["Emission Strength"].default_value = 1
    m.use_backface_culling = not two
    return m


def load(p, data=False):
    im = bpy.data.images.load(str(p))
    if data:
        im.colorspace_settings.name = "Non-Color"
    return im


mats = {
    "atlas": final("atlas", load(WORK / "lx6_color.png"), load(WORK / "lx6_orm.png", True)),
    "metal": final("metal", vcol=True, rough=.34, metal=.9),
    "matte": final("matte", vcol=True, rough=.58, two=True),
    "decal": final("decal", load(TEX / "decals.png"), rough=.42, alpha="BLEND", two=True),
    "perf": final("perf", load(TEX / "perf.png"), rough=.45, metal=.8, alpha="CLIP", two=True),
    "ground": final("ground", load(WORK / "sol_rgba.png"), load(WORK / "sol_orm.png", True), load(WORK / "sol_normal.png", True), alpha="BLEND", specular=.35),
    "beacon": final("beacon", rough=.25, emission=kit.lin("#FF7A12")),
}
for (node, cls), o in objs.items():
    o.hide_render = False
    o.data.materials.clear()
    o.data.materials.append(mats[cls])
    if node == "chain_link":                      # non cuit : couleur brute
        o.data.color_attributes["bc"].name = "col"
    for nme in ("bc", "prm"):
        if nme in o.data.color_attributes:
            o.data.color_attributes.remove(o.data.color_attributes[nme])
    if cls in ("metal", "matte", "beacon"):
        o.data.uv_layers.remove(o.data.uv_layers[0])

# Arborescence : un nœud vide par pièce, placé sur son pivot ; ses maillages dessous.
def empty(name, parent=None, at=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.location, e.parent = at, parent
    sc.collection.objects.link(e)
    return e


tree = {"rig": empty("rig"), "site": empty("site")}
kit.ORIGIN.update(rig=Vector((0, 0, 0)), site=Vector((0, 0, 0)))
for name, parent in kit.PARENT.items():
    if name != "chain_link":
        tree[name] = empty(name, tree[parent], (kit.ORIGIN[name] - kit.ORIGIN[parent]) * .001)
for (node, cls), o in objs.items():
    if node != "chain_link":
        o.parent, o.location = tree[node], (0, 0, 0)
        o.name = o.data.name = f"{node}_{cls}"

links = [o for (n, _), o in objs.items() if n == "chain_link"]
select(links)
for o in links:
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="wn")
bpy.ops.object.join()
link = bpy.context.view_layer.objects.active
link.data.name = "chain_link"
for k, m in enumerate(rig.chain_frames(), 1):       # maillons au repos, un seul maillage partagé
    c = bpy.data.objects.new(f"chain_link_{k:02d}", link.data)
    c.parent = tree["mast"]
    c.matrix_local = Matrix.Translation(-kit.ORIGIN["mast"] * .001) @ Matrix(m)
    sc.collection.objects.link(c)
bpy.data.objects.remove(link)

bpy.ops.export_scene.gltf(
    filepath=str(OUT), export_format="GLB", export_apply=True, export_yup=True, export_animations=False,
    export_image_format="AUTO", export_vertex_color="MATERIAL", export_tangents=False, export_extras=False)
log(f"export : {OUT.stat().st_size / 1e6:.1f} Mo")
