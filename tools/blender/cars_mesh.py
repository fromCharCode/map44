"""Gesammelte Dreiecke -> Blender-Netze -> GLB, mit eingebackener Verdeckung in UV2.x."""
from __future__ import annotations

import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import cars_skin as K

MATS = {"CarPaint": (0.45, 0.47, 0.50), "CarDetail": (0.05, 0.05, 0.05), "Glass": (0.05, 0.07, 0.08), "LampEmit": (0.8, 0.8, 0.8)}


def materials(paint=None):
    out = {}
    for n, c in MATS.items():
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*(paint if paint and n == "CarPaint" else c), 1.0)
        b.inputs["Roughness"].default_value = 0.35
        m.use_backface_culling = True
        out[n] = m
    return out


def weld(P, N, kd, v):
    """Ecken mit gleicher Lage, Normale und UV zusammenfassen -> (Ecken, Normalen, kind, v, Dreiecke)"""
    P, N, kd, v = P.reshape(-1, 3), N.reshape(-1, 3), kd.reshape(-1), v.reshape(-1)
    N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    key = np.concatenate([np.round(P * 20000), np.round(N * 60), np.round(kd * 1000)[:, None], np.round(v * 1000)[:, None]], 1).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    n = np.zeros((len(first), 3))
    np.add.at(n, inv, N)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    t = inv.reshape(-1, 3)
    ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
    return P[first], n, kd[first], v[first], t[ok]


def occluders(bag, extra=()):
    """BVH aller undurchsichtigen Dreiecke (beidseitig)"""
    V, F = [], []
    o = 0
    for (n, m), l in bag.d.items():
        if m == "Glass":
            continue
        for P, *_ in l:
            q = P.reshape(-1, 3)
            V.append(q)
            F.append(np.arange(len(q)).reshape(-1, 3) + o)
            o += len(q)
    for P in extra:
        q = np.asarray(P).reshape(-1, 3)
        V.append(q)
        F.append(np.arange(len(q)).reshape(-1, 3) + o)
        o += len(q)
    return BVHTree.FromPolygons([tuple(p) for p in np.concatenate(V)], [tuple(int(i) for i in f) for f in np.concatenate(F)])


def build(name, bag, node, mats, bvh=None, ao=True, nray=20, dist=0.7, sym=True, ground=True):
    """Ein Blender-Objekt je Knoten, eine Fläche je Material"""
    arr = bag.arrays(node)
    V, NN, UV, UV2, F, MI, names = [], [], [], [], [], [], []
    o = 0
    for m in ("CarPaint", "CarDetail", "LampEmit", "Glass", "Spokes"):      # Speichen nur an den Fahrrädern (rad_build.py)
        if m not in arr:
            continue
        P, N, kd, v, T = weld(*arr[m])
        a = np.ones(len(P))
        if ao and m in ("CarPaint", "CarDetail") and bvh is not None:
            if sym:                                              # nur eine Hälfte rechnen, Spiegelpunkte nachschlagen
                half = P[:, 0] >= -1e-6
                a[half] = K.bake_ao(P[half], N[half], bvh, nray, dist, ground)
                key = {tuple(np.round(np.concatenate([p, n]) * 500).astype(int)): x for p, n, x in zip(P[half], N[half], a[half])}
                rest = np.nonzero(~half)[0]
                miss = []
                s = np.array([-1, 1, 1])
                for i in rest:
                    k = key.get(tuple(np.round(np.concatenate([P[i] * s, N[i] * s]) * 500).astype(int)))
                    if k is None:
                        miss.append(i)
                    else:
                        a[i] = k
                if miss:
                    a[miss] = K.bake_ao(P[miss], N[miss], bvh, nray, dist, ground)
            else:
                a = K.bake_ao(P, N, bvh, nray, dist, ground)
        V.append(P)
        NN.append(N)
        UV.append(np.stack([kd, v], 1))
        UV2.append(np.stack([a, np.zeros(len(P))], 1))
        F.append(T + o)
        MI.append(np.full(len(T), len(names)))
        names.append(m)
        o += len(P)
    V, NN, UV, UV2, F, MI = [np.concatenate(q) for q in (V, NN, UV, UV2, F, MI)]
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3, dtype=np.int32))
    me.polygons.foreach_set("material_index", MI.astype(np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    for nm, q in (("UVMap", UV), ("Shade", UV2)):
        l = me.uv_layers.new(name=nm)
        w = q[F.ravel()].copy()
        w[:, 1] = 1.0 - w[:, 1]                                  # glTF spiegelt v
        l.data.foreach_set("uv", w.ravel())
    me.update()
    me.validate(clean_customdata=False)
    me.normals_split_custom_set_from_vertices([tuple(n) for n in NN])
    for n in names:
        me.materials.append(mats[n])
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob, len(F)


def export(path, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                              export_texcoords=True, export_normals=True, export_materials="EXPORT", export_image_format="NONE",
                              export_animations=False, export_cameras=False, export_lights=False)
    return os.path.getsize(path)
