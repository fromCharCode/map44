"""Lichteinfall im Cockpit einbacken: Anteil der Strahlen je Ecke, die durch die Fenster ins Freie finden, als UV2.x.

  blender -b -P tools/blender/cars_cockpit.py -- [name]          (Standard: taxi_limousine)

Ersetzt vorher Lenkrad und Mantelrohr (cars_wheel.py). Läuft nach interior_build.py und cars_build.py und überschreibt interior/<name>_cockpit.glb. Mehrfaches Ausführen
ändert nichts, weil UV2 jedes Mal neu entsteht. Knoten, Materialnamen, UV und Lage bleiben unverändert.
"""
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cars_wheel  # noqa: E402
CARS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "godot", "assets", "models", "cars")
RAYS = 48


def soup(obs):
    """Alle Dreiecke der Objekte in Weltkoordinaten für die Strahlsuche."""
    v, f = [], []
    for ob in obs:
        ob.data.calc_loop_triangles()
        o = len(v)
        v += [ob.matrix_world @ q.co for q in ob.data.vertices]
        f += [tuple(o + i for i in t.vertices) for t in ob.data.loop_triangles]
    return BVHTree.FromPolygons(v, f)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    name = argv[0] if argv else "taxi_limousine"
    path = os.path.join(CARS, "interior", name + "_cockpit.glb")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    cars_wheel.rebuild()
    cockpit = [o for o in bpy.data.objects if o.type == "MESH"]
    bpy.ops.import_scene.gltf(filepath=os.path.join(CARS, name + ".glb"))
    shell = [o for o in bpy.data.objects if o.type == "MESH" and o not in cockpit and o.name.split(".")[0] == "Body"
             and not o.name.startswith("Far")]
    bpy.context.view_layer.update()
    bvh = soup(cockpit + shell)
    rng = np.random.default_rng(3)
    u1, u2 = (np.arange(RAYS) + 0.5) / RAYS, np.mod(np.arange(RAYS) * 0.6180339887, 1.0)
    r, ph = np.sqrt(u1), 2 * np.pi * u2
    loc = np.stack([r * np.cos(ph), r * np.sin(ph), np.sqrt(1 - u1)], 1)
    for ob in cockpit:
        me = ob.data
        mw = ob.matrix_world
        nm = mw.to_3x3()
        val = {}
        out = np.empty(len(me.loops) * 2, np.float32)
        cn = me.corner_normals
        for li, lp in enumerate(me.loops):
            p = mw @ me.vertices[lp.vertex_index].co
            n = (nm @ cn[li].vector).normalized()
            key = tuple(round(x, 3) for x in (*p, *(n * 4).to_tuple()))
            if key not in val:
                t = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
                a = rng.random() * 6.283
                b1 = t.cross(n).normalized()
                b2 = n.cross(b1)
                c1 = b1 * np.cos(a) + b2 * np.sin(a)
                c2 = b2 * np.cos(a) - b1 * np.sin(a)
                o = p + n * 0.004
                s = 0.0
                for d in loc:
                    dv = c1 * d[0] + c2 * d[1] + n * d[2]
                    hit = bvh.ray_cast(o, dv, 6.0)
                    if hit[0] is None:
                        # Himmel hell, Straße halb so hell
                        s += 1.0 if dv.z > 0.0 else 0.45
                    else:
                        s += 0.10 * min(1.0, hit[3] / 0.5)      # Streulicht von den Verkleidungen
                val[key] = min(1.0, 1.7 * s / RAYS)             # 1,7: eine freie Fläche am Fenster erreicht so rund 1
            out[li * 2] = val[key]
            out[li * 2 + 1] = 0.0
        while len(me.uv_layers) > 1:
            me.uv_layers.remove(me.uv_layers[-1])
        if not me.uv_layers:
            me.uv_layers.new(name="UVMap")
        me.uv_layers.new(name="Licht").data.foreach_set("uv", out)
        me.uv_layers.active_index = 0
        v = np.fromiter(val.values(), float)
        print("[cockpit] %s: %d Punkte, Licht %.2f bis %.2f, Mittel %.2f" % (ob.name, len(v), v.min(), v.max(), v.mean()))
    for o in list(bpy.data.objects):
        if o not in cockpit:
            bpy.data.objects.remove(o)
    for ob in cockpit:
        for i, m in enumerate(ob.data.materials):
            m.name = m.name.split(".")[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True, export_yup=True,
                              export_normals=True, export_texcoords=True, export_materials="EXPORT")
    print("[cockpit] geschrieben", path, os.path.getsize(path) // 1024, "kB")


main()
