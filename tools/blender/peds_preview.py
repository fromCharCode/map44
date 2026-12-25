"""Vorschau der Fußgänger (EEVEE, klein): Formkontrolle ohne Spielstart.

  Blender -b -P tools/blender/peds_preview.py -- <Ziel.jpg> <vorn|seite|hinten|kopf|gang> name name …
"""
from __future__ import annotations

import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
PEDS = os.path.abspath(os.path.join(HERE, "..", "..", "godot", "assets", "models", "peds"))
COL = [(.62, .38, .27), (.06, .035, .02), (.10, .14, .20), (.05, .07, .12), (.05, .035, .025), (.16, .09, .05), (.5, .5, .5), (.55, .55, .53)]
TOPS = [(.10, .14, .20), (.16, .17, .12), (.25, .06, .05), (.30, .24, .16), (.05, .05, .055), (.10, .20, .20), (.35, .34, .32)]


def main():
    out, view, *names = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 24
    sc.eevee.use_raytracing = True
    sc.view_settings.view_transform = "AgX"
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .68, .9, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    su = bpy.data.objects.new("S", bpy.data.lights.new("S", "SUN"))
    su.data.energy, su.data.angle = 3.6, 0.03
    su.rotation_euler = (math.radians(-48), math.radians(24), 0)
    sc.collection.objects.link(su)
    mat = bpy.data.materials.new("P")
    mat.use_nodes = True
    nt = mat.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = 0.75
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_name = "Farbe"
    nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
    dist = 0.34 if view == "kopf" else 0.80
    for i, nm in enumerate(names):
        old = set(sc.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(PEDS, "ped_" + nm + ".glb"))
        new = [o for o in sc.objects if o not in old]
        for o in new:
            if o.type == "ARMATURE":
                H = float(o.get("height", 1.75))
                o.location.x = (i - (len(names) - 1) / 2) * dist
                if view == "kopf":
                    o.location.z = 1.75 - H
                o.rotation_mode = "XYZ"
                o.rotation_euler.z = math.radians({"seite": 90, "hinten": 180, "gang": 35}.get(view, -14 if i % 2 else 22))
                if o.animation_data:
                    for t in o.animation_data.nla_tracks:
                        t.mute = not (view == "gang" and "Walk" in t.name)
            if o.type != "MESH" or not o.data.uv_layers:
                continue
            me = o.data
            n = len(me.loops)
            uv = np.empty(n * 2)
            me.uv_layers[0].data.foreach_get("uv", uv)
            uv = uv.reshape(-1, 2)
            part = np.clip((uv[:, 0] * 8).astype(int), 0, 7)
            c = np.array(COL)[part] * (uv[:, 1:2] * 2)
            c[part == 2] = np.array(TOPS[i % len(TOPS)]) * (uv[part == 2][:, 1:2] * 2)
            ca = me.color_attributes.new("Farbe", "FLOAT_COLOR", "CORNER")
            ca.data.foreach_set("color", np.concatenate([c, np.ones((n, 1))], 1).astype(np.float32).ravel())
            me.materials.clear()
            me.materials.append(mat)
    if view == "gang":
        sc.frame_set(7)
    bpy.ops.mesh.primitive_plane_add(size=30)
    g = bpy.context.object
    gm = bpy.data.materials.new("G")
    gm.use_nodes = True
    next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.22, .22, .21, 1)
    g.data.materials.append(gm)
    cam = bpy.data.objects.new("C", bpy.data.cameras.new("C"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    wd = len(names) * dist
    if view == "kopf":
        sc.render.resolution_x, sc.render.resolution_y = 1280, int(1280 * 0.42 / wd)
        cam.location, tgt, cam.data.lens = (0, 2.4, 1.64), Vector((0, 0, 1.60)), 36 * 2.4 / wd
    else:
        sc.render.resolution_x, sc.render.resolution_y = 1280, min(int(1280 * 2.05 / wd), 1280)
        cam.location, tgt, cam.data.lens = (0, 7.0, 1.35), Vector((0, 0, 0.93)), 36 * 7.0 / wd * 0.98
        if 2.05 / wd > 1:
            cam.data.lens = 36 * 7.0 / 2.1
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 90
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


main()
