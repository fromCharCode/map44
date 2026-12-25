"""Vorschau der gebauten Pkw (EEVEE, klein): Formkontrolle ohne Spielstart.

  Blender -b -P tools/blender/cars_preview.py -- <Zielordner> name[:ansicht,…] …

Ansichten: vorn, heck, seite, licht, rlicht, rad, innen, innenheck, spiegel, fern, schatten, schattenheck (nur der Schattenkörper).
Lastwagen (LKW unten) zusätzlich: front, zwilling, tuer, unten, zug, sattel, achsen, knick, knickoben, fernheck; „knick“ dreht den Auflieger um 45 Grad.
Die Farben der Teile entsprechen car_detail.gdshader. CARS_ORDNER = anderer Ordner mit den GLB-Dateien, etwa vom Schnellbau.
"""
from __future__ import annotations

import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
CARS = os.environ.get("CARS_ORDNER") or os.path.abspath(os.path.join(HERE, "..", "..", "godot", "assets", "models", "cars"))
# Farbe, Rauheit, Metall je Teilnummer (Reihenfolge PART in cars_skin.py)
PARTS = [(.022, .022, .023, .5, 0), (.008, .008, .009, .06, 0), (.62, .62, .63, .09, 1), (.72, .72, .69, .4, 0), (.02, .06, .3, .4, 0),
         (.016, .016, .017, .7, 0), (.045, .046, .05, .85, 0), (.5, .51, .53, .24, .85), (.34, .33, .32, .3, .9), (.018, .018, .018, .8, 0),
         (.012, .012, .012, .9, 0), (.8, .8, .8, .1, 1), (.24, .01, .01, .16, 0), (.42, .43, .44, .34, .9), (.26, .25, .235, .9, 0),
         (.72, .74, .76, .03, 1), (.16, .16, .17, .5, .5), (.01, .01, .011, .3, 0), (.035, .036, .04, .2, .3), (.45, .44, .43, .22, .95),
         (.014, .014, .0145, .5, 0), (.01, .02, .03, .1, 0), (.02, .02, .025, .1, 0), (.018, .018, .018, .6, 0),
         (.6, .6, .58, .34, 0), (.62, .62, .61, .3, 0), (.034, .035, .037, .58, 0), (.3, .31, .32, .44, 0),
         (.18, .11, .06, .7, 0)]
LAMPS = [(.9, .9, .85), (.8, .4, .1), (.45, .01, .01), (.6, .02, .02), (.85, .87, .9), (.7, .7, .7), (.9, .7, .1), (.9, .9, .85), (.8, .4, .1)]
VIEWS = {"vorn": ((3.6, -1.0, 1.55), (0.1, 0.0, .62), 32), "heck": ((-3.5, 1.2, 1.55), (-0.1, 0.0, .68), 32), "seite": ((7.2, 0, 1.05), (0, 0, .72), 40),
         "licht": ((1.7, 0.0, .95), (.42, 0.25, .66), 35), "rlicht": ((-1.6, 0.0, 1.05), (-.42, 0.25, .82), 35), "rad": ((2.6, 0, .62), (.8, 0, .36), 42),
         "innen": ((-1.25, -1.6, 1.75), (-.25, 0, .85), 40), "innenheck": ((-1.35, -3.2, 1.45), (-.1, 0, .85), 40), "spiegel": ((1.75, -.75, 1.25), (1.02, 0, 1.03), 24)}
VIEWS.update(schatten=VIEWS["vorn"], schattenheck=VIEWS["heck"])
# Lastwagen: Ort und Ziel als (x, Abstand vor dem Bug bzw. hinter dem Heck, z), dritte Angabe = Bezug (1 Bug, -1 Heck, 0 Mitte)
LKW = {"vorn": ((5.2, 4.6, 1.75), (.2, -2.4, 1.65), 1, 40), "heck": ((-5.4, 4.8, 1.75), (-.2, -2.2, 1.75), -1, 40), "seite": ((14.0, 0, 1.75), (0, 0, 1.75), 0, 42),
       "licht": ((1.9, 1.5, 1.1), (.65, 0, .80), 1, 38), "front": ((.6, 4.4, 1.7), (0, 0, 1.45), 1, 38), "rlicht": ((-1.7, 1.7, 1.2), (-.75, 0, .85), -1, 38),
       "rad": ((3.4, -1.0, .9), (1.0, -1.32, .55), 1, 34), "zwilling": ((3.4, 2.2, .9), (.9, 2.9, .5), -1, 34), "tuer": ((3.4, -.2, 1.8), (1.0, -1.0, 1.55), 1, 40),
       "innen": ((-2.3, -1.0, 2.05), (.2, -1.0, 1.75), 1, 50), "unten": ((3.0, -4.2, .45), (0, -4.6, .75), 1, 60), "spiegel": ((2.2, 1.6, 2.1), (1.2, -.4, 1.95), 1, 34)}
LKW.update(zug=((13.6, 9.0, 3.2), (0, -7.4, 1.7), 1, 52), sattel=((4.6, -3.9, 2.6), (0, -3.6, 1.25), 1, 52), achsen=((4.2, 6.4, 1.0), (.6, 4.4, .55), -1, 52),
           knick=((-9.0, 6.0, 3.4), (.4, -4.2, 1.6), 1, 48), knickoben=((-.6, -4.0, 9.5), (-.5, -4.5, 0), 1, 52))
LKW.update(schatten=LKW["vorn"], schattenheck=LKW["heck"], fern=LKW["vorn"], fernheck=LKW["heck"])


def mat(paint):
    def m(name, col=None, rough=.05, metal=0.0, alpha=1.0, attr=False):
        x = bpy.data.materials.new(name)
        x.use_nodes = True
        nt = x.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        if attr:
            a = nt.nodes.new("ShaderNodeAttribute")
            a.attribute_name = "Teil"
            nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
            c = nt.nodes.new("ShaderNodeAttribute")
            c.attribute_name = "Art"
            s = nt.nodes.new("ShaderNodeSeparateColor")
            nt.links.new(c.outputs["Color"], s.inputs[0])
            nt.links.new(s.outputs[0], b.inputs["Roughness"])
            nt.links.new(s.outputs[1], b.inputs["Metallic"])
        else:
            b.inputs["Base Color"].default_value = (*col, 1)
        if alpha < 1:
            b.inputs["Alpha"].default_value = alpha
            x.surface_render_method = "BLENDED"
        x.use_backface_culling = True
        return x
    p = m("CarPaint", paint, .28)
    b = next(n for n in p.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = .03
    return {"CarPaint": p, "CarDetail": m("CarDetail", attr=True), "LampEmit": m("LampEmit", attr=True), "Glass": m("Glass", (.01, .012, .014), .02, 0, .30)}


def shot(sc, cam, p, t, f, path):
    cam.location = p
    cam.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
    cam.data.angle = math.radians(f)
    cam.data.clip_start = .05
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("[vorschau]", path)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    out = argv[0]
    os.makedirs(out, exist_ok=True)
    for job in argv[1:]:
        name, _, vs = job.partition(":")
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.engine = "BLENDER_EEVEE_NEXT"
        sc.eevee.taa_render_samples = 24
        sc.eevee.use_raytracing = True
        sc.render.resolution_x, sc.render.resolution_y = 1120, 630
        sc.view_settings.view_transform = "AgX"
        w = bpy.data.worlds.new("W")
        sc.world = w
        w.use_nodes = True
        nt = w.node_tree
        sky = nt.nodes.new("ShaderNodeTexSky")
        sky.sky_type = "HOSEK_WILKIE"
        sky.sun_direction = Vector((.6, .5, .6)).normalized()
        nt.links.new(sky.outputs[0], nt.nodes["Background"].inputs[0])
        nt.nodes["Background"].inputs[1].default_value = 0.8
        su = bpy.data.objects.new("S", bpy.data.lights.new("S", "SUN"))
        su.data.energy, su.data.angle = 3.0, 0.02
        su.rotation_euler = (math.radians(38), math.radians(28), 0)
        sc.collection.objects.link(su)
        bpy.ops.mesh.primitive_plane_add(size=60)
        g = bpy.context.object
        gm = bpy.data.materials.new("G")
        gm.use_nodes = True
        gm.node_tree.nodes[0].inputs["Base Color"].default_value = (.09, .09, .09, 1)
        gm.node_tree.nodes[0].inputs["Roughness"].default_value = .8
        g.data.materials.append(gm)
        # Häuserzeile als Spiegelbild in den Flanken
        for sx in (-1, 1):
            for i in range(9):
                bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * 13, -40 + i * 10, 6))
                o = bpy.context.object
                o.scale = (6, 9.4, 11 + (i * 7 % 4))
                hm = bpy.data.materials.new("H")
                hm.use_nodes = True
                hm.node_tree.nodes[0].inputs["Base Color"].default_value = (.42 - .05 * (i % 3), .37 - .04 * (i % 2), .28, 1)
                o.data.materials.append(hm)
        bpy.ops.import_scene.gltf(filepath=os.path.join(CARS, name + ".glb"))
        bpy.context.view_layer.update()
        ys = [(o.matrix_world @ Vector(c)).y for o in sc.objects if o.name.split(".")[0] in ("Body", "Rear_Body") for c in o.bound_box]
        L = max(ys) - min(ys)
        if L > 6.5:                                              # Platz für die Kamera neben dem Wagen
            for o in sc.objects:
                if o.name.startswith("Cube"):
                    o.location.x *= 1.6
        paint = next((m for m in bpy.data.materials if m.name.startswith("CarPaint")), None)
        col = tuple(next(n for n in paint.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value)[:3]
        M = mat(col)
        SM = bpy.data.materials.new("Schattenkörper")
        SM.use_nodes = True
        SM.node_tree.nodes[0].inputs["Base Color"].default_value = (.35, .37, .40, 1)
        done = set()
        for o in list(sc.objects):
            if o.type != "MESH" or o.name in ("Plane",) or o.name.startswith("Cube"):
                continue
            me = o.data
            if me.name in done:
                continue
            done.add(me.name)
            if "Shade" in o.name:
                me.materials[0] = SM
                continue
            uv = np.empty(len(me.loops) * 2, np.float32)
            me.uv_layers[0].data.foreach_get("uv", uv)
            k = np.floor(uv[0::2] + .01).astype(int)
            mi = np.empty(len(me.polygons), np.int32)
            me.polygons.foreach_get("material_index", mi)
            names = [m.name.split(".")[0] for m in me.materials]
            lm = np.repeat(np.array([n == "LampEmit" for n in names])[mi], 3)
            P = np.array(PARTS)[np.clip(k, 0, len(PARTS) - 1)]
            Lc = np.array(LAMPS)[np.clip(k, 0, len(LAMPS) - 1)]
            c = np.ones((len(k), 4), np.float32)
            c[:, :3] = np.where(lm[:, None], Lc, P[:, :3])
            r = np.ones((len(k), 4), np.float32)
            r[:, 0] = np.where(lm, .12, P[:, 3])
            r[:, 1] = np.where(lm, 0, P[:, 4])
            for nm, q in (("Teil", c), ("Art", r)):
                a = me.color_attributes.new(nm, "FLOAT_COLOR", "CORNER")
                a.data.foreach_set("color", q.ravel())
            for i, n in enumerate(names):
                me.materials[i] = M.get(n, M["CarDetail"])
        far = [o for o in sc.objects if o.name.startswith("Far")]
        shade = [o for o in sc.objects if "Shade" in o.name]
        cam = bpy.data.objects.new("C", bpy.data.cameras.new("C"))
        sc.collection.objects.link(cam)
        sc.camera = cam
        for v in (vs.split(",") if vs else ["vorn", "heck"]):
            fern = v.startswith("fern")
            for o in sc.objects:
                if o.type == "MESH" and o.name != "Plane" and not o.name.startswith("Cube"):
                    o.hide_render = (o not in shade) if v.startswith("schatten") else (o in shade or (o in far) != fern)
            if L > 6.5:
                a, b, ref, f = LKW[v]
                rear = bpy.data.objects.get("Rear")
                if rear is not None:
                    rear.rotation_mode = "XYZ"
                    rear.rotation_euler = (0, 0, math.radians(45 if v.startswith("knick") else 0))
                y0, sg = (max(ys), 1) if ref > 0 else (min(ys), -1) if ref < 0 else (0.5 * (max(ys) + min(ys)), 1)
                shot(sc, cam, Vector((a[0], y0 + sg * a[1], a[2])), Vector((b[0], y0 + sg * b[1], b[2])), f, os.path.join(out, "%s_%s.png" % (name, v)))
                continue
            (px, py, pz), (tx, ty, tz), f = VIEWS["vorn" if fern else v]
            y0 = L / 2 if v in ("vorn", "licht", "fern", "rad", "schatten") else (-L / 2 if v in ("heck", "rlicht", "schattenheck") else 0)
            sg = 1 if y0 >= 0 else -1
            if v == "rad":
                y0 = next(o for o in sc.objects if o.name.startswith("Wheel_FR")).location.y
                p, t = Vector((px, y0 + .35, pz)), Vector((tx, y0, tz))
            elif v == "seite":
                p, t = Vector((px, 0, pz)), Vector((tx, 0, tz))
            else:
                p = Vector((px, y0 + sg * (2.3 if v in ("vorn", "heck", "fern", "schatten", "schattenheck") else 1.25), pz))
                t = Vector((tx, y0 - sg * (1.35 if v in ("vorn", "heck", "fern", "schatten", "schattenheck") else .2), tz))
            shot(sc, cam, p, t, f, os.path.join(out, "%s_%s.png" % (name, v)))


main()
