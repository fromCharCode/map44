"""Vorschau einer Brücke aus Fotokameras oder freien Blickpunkten (EEVEE).

Aufruf: blender -b -P render_preview.py -- <modell.glb> <kameras.json> <ausgabeordner> [breite]
kameras.json: Liste {"name", "size": [W, H], "p": [s, t, y, yaw, pitch, roll, f_px, cx, cy]} aus der Kamerarückrechnung oder
{"name", "from": [s, t, y], "to": [s, t, y], "fov": 60}, dazu wahlweise "sun": [Azimut von Nord, Höhe].
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

A = sys.argv[sys.argv.index("--") + 1:]
GLB, CAMS, OUT = A[0], A[1], A[2]
WID = int(A[3]) if len(A) > 3 else 1280
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene
field = [o for o in sc.objects if o.name.startswith("FELD_")]
for o in list(sc.objects):
    if o.name.startswith("KOL_") or o.name.startswith("FELD_gelaender_fern"):
        bpy.data.objects.remove(o)
field = [o for o in sc.objects if o.name.startswith("FELD_")]
for m in bpy.data.materials:                               # Eckfarben tragen Daten (AO, Bauart), keine Farbe
    if m.use_nodes:
        b = m.node_tree.nodes.get("Principled BSDF")
        if b:
            for l in list(b.inputs["Base Color"].links):
                m.node_tree.links.remove(l)
js = os.path.splitext(GLB)[0] + ".json"
if os.path.exists(js) and field:
    for q in json.load(open(js))["feld"]:
        sg, a, wa, ya, b, wb, yb = q
        p0, p1 = Vector((sg * wa, a, ya)), Vector((sg * wb, b, yb))
        if sg > 0:                                         # Ostseite: gedreht statt gespiegelt
            p0, p1 = p1, p0
        d = p1 - p0
        L = d.length
        ey = d / L                                         # Feldlänge
        ex = Vector((-sg, 0, 0))                           # nach innen
        M = Matrix.Identity(4)
        # Netz: lokale Länge liegt auf Blender-Y, quer nach innen auf X
        M.col[0][:3], M.col[1][:3], M.col[2][:3], M.col[3][:3] = ex, ey * L / 2.5, (0, 0, 1), p0
        for f in field:
            o = bpy.data.objects.new(f.name + "_i", f.data)
            o.matrix_world = M
            sc.collection.objects.link(o)
    for f in field:
        f.hide_render = True
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.58, 0.82, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
gm = bpy.data.meshes.new("boden")
gm.from_pydata([(-900, -900, -7.4), (900, -900, -7.4), (900, 900, -7.4), (-900, 900, -7.4)], [], [(0, 1, 2, 3)])
go = bpy.data.objects.new("boden", gm)
sc.collection.objects.link(go)
gmat = bpy.data.materials.new("b")
gmat.use_nodes = True
gmat.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.10, 0.12, 0.07, 1)
gm.materials.append(gmat)
sun = bpy.data.objects.new("sonne", bpy.data.lights.new("sonne", "SUN"))
sun.data.energy = 4.0
sun.data.angle = 0.01
sc.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.clip_end = 3000
cam.data.clip_start = 0.05
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.engine = "BLENDER_EEVEE_NEXT"
sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = "AgX"
sc.render.image_settings.file_format = "JPEG"
os.makedirs(OUT, exist_ok=True)
for c in json.load(open(CAMS)):
    az, el = c.get("sun", [200, 40])
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    sun.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    if "p" in c:
        s, t, y, yaw, pit, rol, f, cx, cy = c["p"]
        W, H = c["size"]
        cyw, syw, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pit), math.sin(pit)
        fw = Vector((syw * cp, cyw * cp, sp))
        r = Vector((cyw, -syw, 0))
        u = Vector((-syw * sp, -cyw * sp, cp))
        rr = r * math.cos(rol) + u * math.sin(rol)
        uu = u * math.cos(rol) - r * math.sin(rol)
        cam.matrix_world = Matrix(((rr.x, uu.x, -fw.x, t), (rr.y, uu.y, -fw.y, s), (rr.z, uu.z, -fw.z, y), (0, 0, 0, 1)))
        cam.data.sensor_fit = "HORIZONTAL"
        cam.data.lens = f / W * cam.data.sensor_width
        cam.data.shift_x = (W / 2 - cx) / W
        cam.data.shift_y = (cy - H / 2) / W
    else:
        W, H = c.get("size", [1280, 720])
        p, q = c["from"], c["to"]
        cam.location = (p[1], p[0], p[2])
        cam.rotation_euler = (Vector((q[1], q[0], q[2])) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.sensor_fit = "HORIZONTAL"
        cam.data.angle = math.radians(c.get("fov", 60))
        cam.data.shift_x = cam.data.shift_y = 0
    sc.render.resolution_x, sc.render.resolution_y = WID, int(WID * H / W)
    sc.render.filepath = os.path.join(OUT, c["name"] + ".jpg")
    bpy.ops.render.render(write_still=True)
    print("Bild", sc.render.filepath)
