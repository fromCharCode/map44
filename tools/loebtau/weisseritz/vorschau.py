"""Vorschau der Bauten im Gelände der Karte, ohne das Spiel: Höhenraster mit Senkungsflächen, Decks und Stützmauern der Karte, Modelle.

Aufruf: blender -b -P vorschau.py -- <modellordner> <kameras.json> <ausgabe.jpg> [spalten] [breite je Bild]
kameras.json: Liste {"von": [x, y, z], "nach": [x, y, z], "fov": 60, "name": "..."} in Spielkoordinaten. Alle Bilder kommen in eine Tafel.
"""
import json
import math
import os
import re
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

A = sys.argv[sys.argv.index("--") + 1:]
ORDNER, KAMERAS, ZIEL = A[0], json.load(open(A[1])), A[2]
SP, BR = int(A[3]) if len(A) > 3 else 2, int(A[4]) if len(A) > 4 else 1200
HO = BR * 9 // 16
DATA = os.path.expanduser("~/Library/Application Support/Godot/app_userdata/Dresden/data/tiles/")
GD = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "godot", "scripts", "loebtau_weisseritz.gd")).read()
FARBEN = dict(re.findall(r'"(\w+)": \("(#\w{6})"', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bauten.py")).read()))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def stoff(name, col, rauh=.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rauh
    return m


def netz(name, v, f, mat, glatt=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(p[0], -p[2], p[1]) for p in v], [], f)
    me.materials.append(mat)
    if glatt:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)


R = np.concatenate([np.fromfile(DATA + k + "/terrain.f32", np.float32).reshape(2000, 2000) for k in ("408_5654", "408_5652")]).copy()
Xz, Zz = np.meshgrid(np.arange(2000) - 3000 + .5, np.arange(4000) + 200 + .5)
city = json.load(open(DATA + "408_5654/city.json"))
bauten = [f[:-5] for f in sorted(os.listdir(ORDNER)) if f.endswith(".json") and os.path.exists(os.path.join(ORDNER, f[:-5] + ".glb"))]
orte = [np.array(c["nach"]) for c in KAMERAS]
weg = set()
for b in bauten:
    M = json.load(open(os.path.join(ORDNER, b + ".json")))
    w = math.radians(M["yaw_deg"])
    ax, n = np.array([-math.sin(w), -math.cos(w)]), np.array([math.cos(w), -math.sin(w)])
    o = np.array([M["x"], M["z"]])
    zeile = re.search(r'\{"file": "%s".*?"field"' % b, GD, re.S)
    caps = json.loads("[" + re.search(r'"caps": \[(.*?)\],\n', zeile.group(0), re.S).group(1) + "]") if zeile and '"caps"' in zeile.group(0) else []
    weg |= set(re.findall(r'DESNAT\w+', zeile.group(0))) if zeile else set()
    for c in caps:
        P = np.array([o + ax * p[0] + n * p[1] for p in c[:-1]])
        drin = np.ones(R.shape, bool)
        a0, z0, a1, z1 = P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max()
        sl = (slice(int(z0 - 200) - 1, int(z1 - 200) + 2), slice(int(a0 + 3000) - 1, int(a1 + 3000) + 2))
        q = np.stack([Xz[sl], Zz[sl]], -1)
        s = sum(np.cross(P[i] - P[i - 1], P[(i + 1) % len(P)] - P[i]) for i in range(len(P)))
        m = np.ones(q.shape[:2], bool)
        for i in range(len(P)):
            d = P[(i + 1) % len(P)] - P[i]
            m &= ((d[0] * (q[..., 1] - P[i][1]) - d[1] * (q[..., 0] - P[i][0])) * np.sign(s)) >= 0
        R[sl] = np.where(m, np.minimum(R[sl], c[-1]), R[sl])
    if not any(np.hypot(*(o - k[[0, 2]])) < 160 for k in orte):
        continue
    vor = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ORDNER, b + ".glb"))
    T = Matrix(((n[0], ax[0], 0, o[0]), (-n[1], -ax[1], 0, -o[1]), (0, 0, 1, 0), (0, 0, 0, 1)))
    feld = []
    for ob in [x for x in sc.objects if x not in vor]:
        if ob.name.startswith(("KOL_", "FERN_", "FELD_gelaender_fern")):
            bpy.data.objects.remove(ob)
        elif ob.name.startswith("FELD_"):
            feld.append(ob)
            ob.hide_render = True
        else:
            ob.matrix_world = T @ ob.matrix_world
    for sg, a, wa, ya, e, wb, yb in M.get("feld", []):
        p0, p1 = Vector((sg * wa, a, ya)), Vector((sg * wb, e, yb))
        p0, p1 = (p1, p0) if sg > 0 else (p0, p1)
        d = p1 - p0
        K = Matrix.Identity(4)
        K.col[0][:3], K.col[1][:3], K.col[2][:3], K.col[3][:3] = (-sg, 0, 0), d / 2.25, (0, 0, 1), p0
        for f in feld:
            x = bpy.data.objects.new(f.name + "_i", f.data)
            x.matrix_world = T @ K
            sc.collection.objects.link(x)
for mt in bpy.data.materials:                              # Eckfarben tragen Daten, keine Farbe
    b = mt.node_tree.nodes.get("Principled BSDF") if mt.use_nodes else None
    for l in list(b.inputs["Base Color"].links) if b else []:
        mt.node_tree.links.remove(l)
    h = FARBEN.get(mt.name.split(".")[0])
    if b and h:
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        b.inputs["Base Color"].default_value = (*[x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c], 1)
gras, strasse, geh, mauer = stoff("gras", (.10, .13, .05)), stoff("strasse", (.09, .09, .09)), stoff("geh", (.26, .25, .23)), stoff("mauer", (.20, .16, .11))
wasser = stoff("wasser", (.02, .035, .03), .08)
fertig = []
for i, k in enumerate(orte):
    if any(np.hypot(*(k - j)[[0, 2]]) < 60 for j in fertig):
        continue
    fertig.append(k)
    x0, z0 = int(k[0]) - 75, int(k[2]) - 75
    # Eckpunkte wie im Spiel: Mittel der vier Zellen ringsum
    s = R[z0 - 201:z0 - 200 + 151, x0 + 2999:x0 + 3000 + 151]
    h = (s[:-1, :-1] + s[1:, :-1] + s[:-1, 1:] + s[1:, 1:]) / 4
    v = [(x0 + b, float(h[a, b]), z0 + a) for a in range(151) for b in range(151)]
    netz("boden%d" % i, v, [(a * 151 + b, a * 151 + 151 + b, a * 151 + 152 + b, a * 151 + 1 + b) for a in range(150) for b in range(150)], gras, True)
    y = float(np.percentile(h[55:95, 55:95], 3)) + .22
    netz("wasser%d" % i, [(k[0] + a, y, k[2] + b) for a, b in ((-40, -40), (40, -40), (40, 40), (-40, 40))], [(0, 3, 2, 1)], wasser)
    for m in city["bridge_meshes"]:
        for q, mat in (("top", strasse), ("top_walk", geh), ("top_conc", geh), ("curb", geh)) + ((() if m["id"] in weg else (("side", geh), ("bot", geh)))):
            t = np.array(m.get(q, [])).reshape(-1, 3)
            if len(t) and np.hypot(*(t.mean(0) - k)[[0, 2]]) < 70:
                netz(m["id"] + q, t.tolist(), [(a, a + 1, a + 2) for a in range(0, len(t), 3)], mat)
    for w in city["barriers"]:
        if w["kind"] != "retaining_wall":
            continue
        P = [p for p in w["pts"] if np.hypot(p[0] - k[0], p[1] - k[2]) < 74]
        v = []
        for p in P:
            c = R[int(p[1] - 200) - 2:int(p[1] - 200) + 3, int(p[0] + 3000) - 2:int(p[0] + 3000) + 3]
            v += [(p[0], float(c.min()) - .3, p[1]), (p[0], float(c.max()) + .1, p[1])]
        if len(v) > 2:
            netz("mauer", v, [(a, a + 1, a + 3, a + 2) for a in range(0, len(v) - 2, 2)], mauer)
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.50, .62, .80, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = .8
so = bpy.data.objects.new("sonne", bpy.data.lights.new("sonne", "SUN"))
so.data.energy, so.data.angle = 3.6, .01
az, el = math.radians(215), math.radians(42)
so.rotation_euler = Vector((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), -math.sin(el))).to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(so)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.clip_end, cam.data.clip_start = 900, .05
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.engine = "BLENDER_EEVEE_NEXT"
sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = "AgX"
sc.render.resolution_x, sc.render.resolution_y = BR, HO
sc.render.image_settings.file_format = "PNG"
tafel = np.zeros((HO * -(-len(KAMERAS) // SP), BR * SP, 4), np.float32)
tafel[..., 3] = 1
for i, c in enumerate(KAMERAS):
    p, q = Vector((c["von"][0], -c["von"][2], c["von"][1])), Vector((c["nach"][0], -c["nach"][2], c["nach"][1]))
    cam.location = p
    cam.rotation_euler = (q - p).to_track_quat("-Z", "Y").to_euler()
    cam.data.angle = math.radians(c.get("fov", 60))
    f = os.path.join(bpy.app.tempdir, "v%d.png" % i)
    sc.render.filepath = f
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f)
    a = np.empty(BR * HO * 4, np.float32)
    im.pixels.foreach_get(a)
    z, s = i // SP, i % SP
    tafel[(tafel.shape[0] // HO - 1 - z) * HO:(tafel.shape[0] // HO - z) * HO, s * BR:(s + 1) * BR] = a.reshape(HO, BR, 4)
aus = bpy.data.images.new("tafel", tafel.shape[1], tafel.shape[0])
aus.pixels.foreach_set(tafel.ravel())
aus.filepath_raw = ZIEL
aus.file_format = "JPEG"
aus.save()
print("Tafel", ZIEL, tafel.shape[1], "x", tafel.shape[0])
