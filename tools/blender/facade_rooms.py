"""Innenräume hinter Fenstern und Schaufenstern: 24 Räume in Cycles rechnen und als Texturfeld (6 x 4) ablegen.

  Blender -b -P tools/blender/facade_rooms.py -- <ordner_mit_modellen> <arbeitsordner> [nummern ...]

Möbel und Waren: Poly Haven (CC0, https://polyhaven.com, glTF 1K je Modell in <ordner>/<name>/<name>.gltf), dazu einfache
gerechnete Einbauten (Küchenzeile, Ladenregale, Kleiderständer, Theken).

Jeder Raum wird genau so aufgenommen, wie ihn der Fassadenshader zurückrechnet ("vorprojizierter Innenraum"): Die Kamera
steht eine Raumtiefe vor der Fensterebene, die Raumöffnung füllt das Bild, die Rückwand erscheint halb so groß. Der
Shader schneidet den Blickstrahl mit dem Raumkasten und findet über 1 / (1 + Tiefe) den passenden Bildpunkt; das ergibt
echte Parallaxe aus einem einzigen Bild.

Hülle und Einrichtung werden getrennt aufgenommen: Stünden die Möbel im Bild der Hülle, lägen sie bei schrägem Blick
langgezogen auf dem Fußboden. Der Shader sucht sie stattdessen entlang des Blickstrahls über ihre Tiefe.
Die Wände sind neutral, ihre Farbe wählt der Shader je Raum.

Ausgabe in godot/assets/textures/facade, Felder 768 x 512:
  rooms.jpg      leere Hülle mit Licht und Schatten der Einrichtung
  rooms_fg.png   Einrichtung; Alpha = Tiefe * 0,9 (0 an der Fensterebene, 0,9 an der Rückwand), 1 = nichts
  rooms_depth.png  dieselbe Tiefe allein, wird ohne Kompression eingelesen
Räume:
  0-3 Wohnzimmer, 4-5 Schlafzimmer, 6-7 Küche/Essen, 8 Arbeitszimmer, 9-12 Büro, 13 Bäckerei/Lebensmittel, 14 Supermarkt,
  15 Mode, 16 Dienstleistung, 17 Wohnen/Deko, 18 Gastronomie, 19 Bank/Praxis, 20 Bücher/Kunst, 21 Hotelhalle,
  22 leerer Laden, 23 Saal (Schloss, Museum)
"""
import math
import os
import random
import sys

import bpy
import numpy as np
import OpenImageIO as oiio
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "godot", "assets", "textures", "facade")
A = sys.argv[sys.argv.index("--") + 1:]
MODELS, WORK = A[0], A[1]
ONLY = [int(a) for a in A[2:]]
CW, CH = 768, 512
W, H, D = 5.4, 3.5, 5.0          # Raum: zwei Fensterachsen breit, ein Geschoss hoch
HULL = 0.9                       # Alphawert der Rückwand, darüber beginnt „nichts“
rnd = random.Random(1)
_cache = {}


def hull(o):
    """Teil der Raumhülle: liegt an Wand, Decke oder Boden an und braucht keine eigene Tiefe."""
    o["hull"] = 1
    return o


def reset(seed):
    global rnd
    rnd = random.Random(seed)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _cache.clear()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        pr.compute_device_type = "METAL"
        pr.get_devices()
        for d in pr.devices:
            d.use = True
        sc.cycles.device = "GPU"
    except Exception:
        pass
    sc.cycles.samples = 72
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"      # linear, damit helle Räume nicht ausbrennen; mit Tiefe
    sc.render.image_settings.color_depth = "32"
    sc.view_layers[0].use_pass_z = True
    sc.render.resolution_x, sc.render.resolution_y = int(CH * W / H), CH
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.6, 0.7, 0.85, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.15
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.location = (0, -D, H * 0.5)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.angle = 2 * math.atan(W * 0.5 / D)


def mat(name, col, rough=0.7, metal=0.0, emit=0.0, wood=False, planks=False, noise=0.0, cloth=False):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Base Color"].default_value = (*col, 1)
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = emit
    if wood or noise or planks or cloth:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        nt.links.new(tc.outputs["Object"], mp.inputs[0])
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Detail"].default_value = 6
        if wood or planks:
            mp.inputs["Scale"].default_value = (14, 1.2, 14) if planks else (1.2, 14, 14)
            ns.inputs["Scale"].default_value = 2.5
        else:
            ns.inputs["Scale"].default_value = 3.0 if not cloth else 60.0
        nt.links.new(mp.outputs[0], ns.inputs["Vector"])
        ra = nt.nodes.new("ShaderNodeValToRGB")
        k = 0.45 if (wood or planks) else (noise or 0.25)
        ra.color_ramp.elements[0].position, ra.color_ramp.elements[1].position = 0.3, 0.72
        ra.color_ramp.elements[0].color = (*[c * (1 - k) for c in col], 1)
        ra.color_ramp.elements[1].color = (*[min(c * (1 + k * 0.6), 1) for c in col], 1)
        nt.links.new(ns.outputs["Fac"], ra.inputs[0])
        out = ra.outputs[0]
        if planks:
            br = nt.nodes.new("ShaderNodeTexBrick")
            br.inputs["Scale"].default_value = 1.0
            br.inputs["Mortar Size"].default_value = 0.004
            br.inputs["Brick Width"].default_value = 1.4
            br.inputs["Row Height"].default_value = 0.13
            br.inputs["Color1"].default_value = (0.75, 0.75, 0.75, 1)
            br.inputs["Color2"].default_value = (1.1, 1.1, 1.1, 1)
            br.inputs["Mortar"].default_value = (0.25, 0.25, 0.25, 1)
            m2 = nt.nodes.new("ShaderNodeMapping")
            m2.inputs["Rotation"].default_value = (0, 0, math.pi / 2)
            nt.links.new(tc.outputs["Object"], m2.inputs[0])
            nt.links.new(m2.outputs[0], br.inputs["Vector"])
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            mx.blend_type = "MULTIPLY"
            mx.inputs[0].default_value = 1.0
            nt.links.new(out, mx.inputs[6])
            nt.links.new(br.outputs["Color"], mx.inputs[7])
            out = mx.outputs[2]
        nt.links.new(out, b.inputs["Base Color"])
    return m


def box(x0, x1, y0, y1, z0, z1, m, bevel=0.0):
    me = bpy.data.meshes.new("b")
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me.from_pydata([Vector(p) - c for p in v], [], f)
    me.materials.append(m)
    o = bpy.data.objects.new("b", me)
    o.location = c
    bpy.context.scene.collection.objects.link(o)
    if bevel:
        md = o.modifiers.new("bv", "BEVEL")
        md.width = bevel
        md.segments = 3
    return o


_batch = {}


def bbox(x0, x1, y0, y1, z0, z1, m):
    """Quader für Massenware: erst sammeln, dann je Material ein Netz (tausende Einzelobjekte sind in Blender sehr langsam)."""
    _batch.setdefault(m.name, (m, [], []))
    _, v, f = _batch[m.name]
    o = len(v)
    v += [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    f += [tuple(o + i for i in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]


def bcyl(x, y, z0, z1, r, m, seg=12):
    _batch.setdefault(m.name, (m, [], []))
    _, v, f = _batch[m.name]
    o = len(v)
    for i in range(seg):
        a = math.tau * i / seg
        v += [(x + r * math.cos(a), y + r * math.sin(a), z0), (x + r * math.cos(a), y + r * math.sin(a), z1)]
    for i in range(seg):
        j = (i + 1) % seg
        f.append((o + 2 * i, o + 2 * j, o + 2 * j + 1, o + 2 * i + 1))
    f.append(tuple(o + 2 * i + 1 for i in range(seg)))


def flush():
    for m, v, f in _batch.values():
        me = bpy.data.meshes.new("ware")
        me.from_pydata(v, [], f)
        me.materials.append(m)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("ware", me))
    _batch.clear()


def cyl(x, y, z0, z1, r, m, r2=None, seg=24, rot=None):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=z1 - z0)
    me = bpy.data.meshes.new("c")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = len(p.vertices) == 4
    me.materials.append(m)
    o = bpy.data.objects.new("c", me)
    o.location = (x, y, (z0 + z1) / 2)
    if rot:
        o.rotation_euler = rot
    bpy.context.scene.collection.objects.link(o)
    return o


def put(name, x, y, z=0.0, rot=0.0, s=1.0, pick=None):
    """Modell aufstellen: Grundfläche mittig auf (x, y), Unterkante auf z. pick = nur diese Teile (Namensteil)."""
    if name not in _cache:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, name, name + ".gltf"))
        new = [o for o in bpy.data.objects if o not in before]
        col = bpy.data.collections.new(name)
        lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
        bpy.context.view_layer.update()
        for o in new:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
            if o.type == "MESH":
                for c in o.bound_box:
                    w = o.matrix_world @ Vector(c)
                    lo = Vector(map(min, lo, w))
                    hi = Vector(map(max, hi, w))
        _cache[name] = (col, lo, hi)
    col, lo, hi = _cache[name]
    e = bpy.data.objects.new(name, None)
    e.instance_type = "COLLECTION"
    e.instance_collection = col
    c = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    e.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation(-c)
    bpy.context.scene.collection.objects.link(e)
    return hi - lo


def hang(name, x, z, s=1.0, side=None):
    """Bild/Uhr an die Rückwand (side None) oder Seitenwand (-1 links, 1 rechts, x = dann Tiefe) hängen; z = Mitte."""
    put(name, 50, 50)
    lo, hi = _cache[name][1:]
    h = (hi.z - lo.z) * s
    t = (hi.y - lo.y) * s
    if side is None:
        put(name, x, D - t / 2 - 0.01, z - h / 2, 0, s)
    elif side < 0:
        put(name, -W / 2 + t / 2 + 0.01, x, z - h / 2, 90, s)
    else:
        put(name, W / 2 - t / 2 - 0.01, x, z - h / 2, -90, s)


def lamp(x, y, z, watt, size=0.4, col=(1, 0.93, 0.84)):
    li = bpy.data.lights.new("l", "AREA")
    li.shape = "DISK"
    li.size = size
    li.energy = watt
    li.color = col
    o = bpy.data.objects.new("l", li)
    o.location = (x, y, z)
    bpy.context.scene.collection.objects.link(o)
    return o


def shell(wall=(0.74, 0.735, 0.72), floor="wood", ceil=(0.82, 0.81, 0.79), day=150.0, skirting=True, wood=(0.36, 0.22, 0.12)):
    mw = ms = mat("wall", wall, 0.9, noise=0.05)
    mc = mat("ceil", ceil, 0.95)
    if floor == "wood":
        mf = mat("floor", wood, 0.38, planks=True)
    elif floor == "tile":
        mf = mat("floor", (0.55, 0.53, 0.5), 0.25, noise=0.12)
    elif floor == "stone":
        mf = mat("floor", (0.34, 0.31, 0.27), 0.2, noise=0.35)
    else:
        mf = mat("floor", floor, 0.95, cloth=True)
    t = 0.1
    hull(box(-W / 2 - t, W / 2 + t, 0, D + t, -t, 0, mf))
    hull(box(-W / 2 - t, W / 2 + t, 0, D + t, H, H + t, mc))
    hull(box(-W / 2 - t, W / 2 + t, D, D + t, 0, H, mw))
    hull(box(-W / 2 - t, -W / 2, 0, D, 0, H, ms))
    hull(box(W / 2, W / 2 + t, 0, D, 0, H, ms))
    if skirting:
        sk = mat("skirt", (0.75, 0.74, 0.71), 0.5)
        hull(box(-W / 2, W / 2, D - 0.02, D, 0, 0.1, sk))
        hull(box(-W / 2, -W / 2 + 0.02, 0, D, 0, 0.1, sk))
        hull(box(W / 2 - 0.02, W / 2, 0, D, 0, 0.1, sk))
    # Tageslicht durch die Fensterebene
    li = bpy.data.lights.new("day", "AREA")
    li.shape = "RECTANGLE"
    li.size, li.size_y = W * 0.8, H * 0.7
    li.energy = day
    li.color = (0.88, 0.94, 1.0)
    o = bpy.data.objects.new("day", li)
    o.location = (0, -0.3, H * 0.55)
    o.rotation_euler = (math.pi / 2, 0, 0)
    o.visible_camera = False
    bpy.context.scene.collection.objects.link(o)


def door(x, m=(0.78, 0.76, 0.72), w=0.95, h=2.15, side=None):
    dm, fr = mat("door%s" % (m,), m, 0.4), mat("doorf", (0.7, 0.69, 0.66), 0.5)
    if side is None:
        box(x - w / 2 - 0.09, x + w / 2 + 0.09, D - 0.05, D, 0, h + 0.09, fr)
        box(x - w / 2, x + w / 2, D - 0.07, D, 0, h, dm)
        for z0, z1 in ((0.2, 0.95), (1.1, h - 0.18)):
            box(x - w / 2 + 0.14, x + w / 2 - 0.14, D - 0.085, D, z0, z1, dm, 0.01)
        cyl(x + w / 2 - 0.1, D - 0.1, 1.0, 1.12, 0.014, mat("griff", (0.6, 0.6, 0.6), 0.25, 1.0), rot=(0, math.pi / 2, 0))


def rug(x, y, w, d, col, ang=0):
    o = hull(box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, 0.0, 0.015, mat("rug%s" % (col,), col, 0.95, cloth=True, noise=0.3)))
    o.rotation_euler.z = math.radians(ang)


def ceiling_lamp(kind, x, y, watt):
    if kind == "kugel":
        cyl(x, y, H - 0.55, H, 0.008, mat("kabel", (0.05, 0.05, 0.05)))
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.2)
        me = bpy.data.meshes.new("k")
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(mat("kugel", (1, 0.95, 0.87), 0.4, emit=7.0))
        o = bpy.data.objects.new("k", me)
        o.location = (x, y, H - 0.7)
        bpy.context.scene.collection.objects.link(o)
        lamp(x, y, H - 0.95, watt, 0.35)
    elif kind == "schirm":
        cyl(x, y, H - 0.6, H, 0.008, mat("kabel", (0.05, 0.05, 0.05)))
        cyl(x, y, H - 0.85, H - 0.6, 0.26, mat("schirm", (0.95, 0.85, 0.7), 0.8, emit=2.2), 0.17)
        lamp(x, y, H - 0.9, watt, 0.4)
    elif kind == "panel":
        hull(box(x - 0.6, x + 0.6, y - 0.3, y + 0.3, H - 0.03, H - 0.005, mat("panel", (1, 1, 1), 0.5, emit=6.0)))
        li = lamp(x, y, H - 0.06, watt, 0.6, (0.98, 1.0, 1.0))
    elif kind == "strahler":
        box(x - 0.9, x + 0.9, y - 0.02, y + 0.02, H - 0.06, H - 0.02, mat("schiene", (0.03, 0.03, 0.03), 0.4))
        for i in range(4):
            xx = x - 0.75 + 0.5 * i
            cyl(xx, y, H - 0.22, H - 0.06, 0.045, mat("schiene", (0.03, 0.03, 0.03), 0.4), rot=(0.5, 0, 0))
            cyl(xx, y + 0.045, H - 0.23, H - 0.215, 0.038, mat("spot", (1, 0.95, 0.88), 0.4, emit=14.0), rot=(0.5, 0, 0))
        lamp(x, y, H - 0.3, watt, 0.9)
    else:                          # Kronleuchter aus der Bibliothek
        hi = put(kind, 60, 60)
        put(kind, x, y, H - hi.z)
        lamp(x, y, H - hi.z - 0.1, watt, 0.6)


def goods(x0, x1, y, z, depth, hmax, pal, seed, flat=False):
    """Eine Regalreihe Ware: Schachteln, Dosen und Flaschen verschiedener Breite; gleiche Artikel stehen nebeneinander."""
    r = random.Random(seed)
    x = x0 + 0.02
    while x < x1 - 0.05:
        w = r.uniform(0.05, 0.16)
        h = min(r.uniform(0.35, 0.95) * hmax, hmax)
        n = r.randint(1, 5)
        c = r.choice(pal)
        k = r.choice((0.6, 0.85, 1.1))
        col = tuple(min(v * k, 1.0) for v in c)
        col2 = r.choice(pal)
        m, m2 = mat("g%.2f%.2f%.2f" % col, col, 0.45), mat("g2%.2f%.2f%.2f" % col2, col2, 0.5)
        kind = r.random()
        for _ in range(n):
            if x + w > x1 - 0.02:
                break
            if kind < 0.6 or flat:
                bbox(x, x + w * 0.96, y, y + depth * 0.7, z, z + h, m)
                bbox(x + w * 0.12, x + w * 0.84, y - 0.004, y + 0.01, z + h * 0.35, z + h * 0.72, m2)
            else:
                bcyl(x + w * 0.5, y + w * 0.5, z, z + h * 0.8, w * 0.42, m, seg=14)
                bcyl(x + w * 0.5, y + w * 0.5, z + h * 0.8, z + h, w * 0.18, m2, seg=10)
                bbox(x + w * 0.1, x + w * 0.9, y + w * 0.06, y + 0.02, z + h * 0.2, z + h * 0.55, m2)
            x += w
        x += r.uniform(0.0, 0.03)


BUNT = [(0.7, 0.08, 0.06), (0.85, 0.6, 0.08), (0.1, 0.3, 0.6), (0.12, 0.42, 0.16), (0.85, 0.83, 0.78), (0.6, 0.25, 0.08), (0.45, 0.1, 0.3), (0.9, 0.4, 0.1), (0.2, 0.55, 0.6)]
WARM = [(0.55, 0.3, 0.12), (0.75, 0.5, 0.22), (0.85, 0.78, 0.62), (0.35, 0.17, 0.08), (0.6, 0.12, 0.08), (0.2, 0.28, 0.14)]
STOFF = [(0.06, 0.07, 0.11), (0.62, 0.57, 0.5), (0.4, 0.08, 0.12), (0.1, 0.18, 0.3), (0.75, 0.73, 0.7), (0.25, 0.27, 0.22), (0.5, 0.36, 0.24), (0.03, 0.03, 0.03), (0.55, 0.3, 0.32)]
BUCH = [(0.5, 0.1, 0.08), (0.1, 0.2, 0.4), (0.8, 0.75, 0.6), (0.12, 0.3, 0.2), (0.7, 0.45, 0.12), (0.05, 0.05, 0.06), (0.75, 0.75, 0.75), (0.4, 0.15, 0.3)]


def shelf(x0, x1, y, z0, z1, n, pal, frame=(0.8, 0.8, 0.79), depth=0.4, seed=0, books=False):
    """Wandregal mit Ware, Vorderkante bei y (Rückwand bei y + depth)."""
    m = mat("rahmen%s" % (frame,), frame, 0.45)
    bbox(x0, x1, y + depth - 0.02, y + depth, z0, z1, m)
    for x in (x0, x1 - 0.03):
        bbox(x, x + 0.03, y, y + depth, z0, z1, m)
    st = (z1 - z0) / n
    for i in range(n + 1):
        bbox(x0, x1, y, y + depth, z0 + i * st - 0.015, z0 + i * st + 0.015, m)
        if i < n:
            if books:
                r = random.Random(seed * 31 + i)
                x = x0 + 0.04
                while x < x1 - 0.08:
                    if r.random() < 0.04:
                        x += r.uniform(0.08, 0.25)
                        continue
                    w, h = r.uniform(0.018, 0.045), st * r.uniform(0.55, 0.85)
                    c = r.choice(pal)
                    bbox(x, x + w, y + 0.03, y + depth * 0.8, z0 + i * st + 0.015, z0 + i * st + h, mat("b%s" % (c,), c, 0.6))
                    x += w + 0.002
            else:
                goods(x0 + 0.03, x1 - 0.03, y + 0.02, z0 + i * st + 0.016, depth, st * 0.86, pal, seed * 17 + i)


def rack(x, y, w, seed, rot=0):
    """Kleiderstange mit hängender Ware."""
    r = random.Random(seed)
    mt = mat("stange", (0.7, 0.7, 0.7), 0.2, 1.0)
    R = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    objs = [box(-w / 2, -w / 2 + 0.03, -0.015, 0.015, 0, 1.45, mt), box(w / 2 - 0.03, w / 2, -0.015, 0.015, 0, 1.45, mt), box(-w / 2, w / 2, -0.012, 0.012, 1.42, 1.45, mt),
            box(-w / 2, -w / 2 + 0.03, -0.25, 0.25, 0, 0.03, mt), box(w / 2 - 0.03, w / 2, -0.25, 0.25, 0, 0.03, mt)]
    px = -w / 2 + 0.08
    while px < w / 2 - 0.08:
        c = r.choice(STOFF)
        for _ in range(r.randint(2, 5)):
            if px > w / 2 - 0.08:
                break
            ln = r.uniform(0.7, 1.0)
            o = box(px, px + 0.028, -0.23, 0.23, 1.4 - ln, 1.38, mat("st%s" % (c,), c, 0.9, cloth=True), 0.012)
            o.rotation_euler = (r.uniform(-0.04, 0.04), r.uniform(-0.05, 0.05), r.uniform(-0.2, 0.2))
            objs.append(o)
            px += r.uniform(0.035, 0.05)
    bpy.context.view_layer.update()
    for o in objs:
        o.matrix_world = R @ o.matrix_world


def mannequin(x, y, col, col2, rot=0.0):
    """Schaufensterfigur (kopflos, auf Glasplatte) mit Oberteil und Hose bzw. Rock."""
    skin, top, bot = mat("figur", (0.8, 0.78, 0.75), 0.35), mat("mt%s" % (col,), col, 0.9, cloth=True), mat("mb%s" % (col2,), col2, 0.9, cloth=True)
    base = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    objs = [cyl(0, 0, 0, 0.02, 0.19, mat("glasplatte", (0.7, 0.75, 0.75), 0.1))]
    for s in (-1, 1):
        objs.append(cyl(s * 0.085, 0, 0.05, 0.92, 0.055, bot, 0.095))
        a = cyl(s * 0.235, 0.0, 0.88, 1.42, 0.036, top, 0.05)
        a.rotation_euler = (0, s * 0.13, 0)
        objs.append(a)
    for z0, z1, r0, r1, m in ((0.88, 1.02, 0.165, 0.175, bot), (1.0, 1.18, 0.165, 0.135, top), (1.18, 1.38, 0.135, 0.185, top), (1.38, 1.48, 0.185, 0.07, top), (1.48, 1.6, 0.05, 0.05, skin)):
        o = cyl(0, 0, z0, z1, r0, m, r1)
        o.scale.y = 0.66
        objs.append(o)
    bpy.context.view_layer.update()
    for o in objs:
        o.matrix_world = base @ o.matrix_world


def kitchen(x0, x1, col, top=(0.12, 0.11, 0.1)):
    m, t, g = mat("front", col, 0.35), mat("platte", top, 0.25, noise=0.2), mat("griff", (0.6, 0.6, 0.6), 0.25, 1.0)
    n = int(round((x1 - x0) / 0.6))
    w = (x1 - x0) / n
    box(x0, x1, D - 0.62, D, 0.1, 0.87, m)
    box(x0, x1, D - 0.65, D, 0.87, 0.91, t)
    box(x0, x1, D - 0.02, D, 0.91, 1.45, mat("fliesen", (0.72, 0.74, 0.72), 0.15, noise=0.08))
    box(x0, x1, D - 0.36, D, 1.45, 2.2, m)
    for i in range(n):
        x = x0 + i * w
        for (y, z0, z1) in ((D - 0.64, 0.12, 0.85), (D - 0.38, 1.47, 2.18)):
            box(x + 0.006, x + w - 0.006, y, y + 0.02, z0, z1, m, 0.004)
            box(x + w * 0.3, x + w * 0.7, y - 0.025, y - 0.012, (z1 - 0.07) if z0 < 1 else z0 + 0.05, (z1 - 0.055) if z0 < 1 else z0 + 0.065, g)
    return D - 0.65


def desk_set(x, y, rot=0, screen=(0.25, 0.4, 0.6)):
    top, leg, blk = mat("tisch", (0.75, 0.73, 0.7), 0.4), mat("bein", (0.3, 0.3, 0.31), 0.4, 0.6), mat("monitor", (0.02, 0.02, 0.022), 0.35)
    objs = [box(-0.8, 0.8, -0.4, 0.4, 0.72, 0.75, top)]
    for sx in (-0.74, 0.7):
        for sy in (-0.36, 0.32):
            objs.append(box(sx, sx + 0.04, sy, sy + 0.04, 0, 0.72, leg))
    objs += [box(-0.3, 0.3, 0.12, 0.15, 0.88, 1.24, blk, 0.006), box(-0.28, 0.28, 0.115, 0.121, 0.9, 1.22, mat("schirm%s" % (screen,), screen, 0.3, emit=0.9)),
             box(-0.03, 0.03, 0.14, 0.17, 0.75, 0.95, blk), box(-0.12, 0.12, 0.08, 0.24, 0.75, 0.765, blk), box(-0.22, 0.22, -0.18, -0.04, 0.75, 0.77, blk)]
    if rnd.random() < 0.7:
        objs.append(box(0.42, 0.63, -0.2, 0.1, 0.75, 0.75 + rnd.uniform(0.02, 0.12), mat("papier", (0.85, 0.84, 0.8), 0.9)))
    # Drehstuhl
    objs += [box(-0.24, 0.24, -0.95, -0.5, 0.45, 0.53, blk, 0.03), box(-0.22, 0.22, -1.0, -0.94, 0.6, 1.1, blk, 0.03), cyl(0, -0.72, 0.08, 0.45, 0.025, leg), cyl(0, -0.72, 0.04, 0.08, 0.3, leg, 0.05, 5)]
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    bpy.context.view_layer.update()
    for o in objs:
        o.matrix_world = M @ o.matrix_world


def curtain(side, col):
    """Seitlicher Vorhang nahe der Fensterebene, gewellt."""
    me = bpy.data.meshes.new("v")
    n = 40
    x0 = -W / 2 + 0.02 if side < 0 else W / 2 - 0.42
    v, f = [], []
    for i in range(n + 1):
        x = x0 + 0.4 * i / n
        y = 0.12 + 0.035 * math.sin(i * 1.25)
        v += [(x, y, 0.03), (x, y, H - 0.15)]
    for i in range(n):
        f.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    me.from_pydata(v, [], f)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat("vorh%s" % (col,), col, 0.95, cloth=True))
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("v", me))


# --- Räume --------------------------------------------------------------------------------------------------------------
def r0():
    shell()
    rug(-0.2, 2.7, 2.6, 1.9, (0.4, 0.12, 0.1))
    put("sofa_03", -0.4, 4.2)
    put("modern_coffee_table_01", -0.4, 2.8, rot=90)
    put("mid_century_lounge_chair", 1.6, 2.7, rot=-60)
    put("potted_plant_01", 2.15, 4.4)
    hang("fancy_picture_frame_01", -0.9, 1.85, 1.5)
    hang("fancy_picture_frame_02", 0.2, 1.9, 1.2)
    put("wooden_bookshelf_worn", -2.4, 2.2, rot=90)
    ceiling_lamp("schirm", -0.2, 2.7, 110)


def r1():
    shell(wood=(0.5, 0.36, 0.22))
    put("modern_wooden_cabinet", 0.4, 4.7)
    box(-0.35, 1.15, D - 0.12, D - 0.07, 0.95, 1.8, mat("tv", (0.012, 0.012, 0.014), 0.12), 0.01)
    put("sofa_02", -1.9, 2.6, rot=90)
    rug(-0.3, 2.6, 1.9, 2.4, (0.5, 0.48, 0.44))
    put("coffee_table_round_01", -0.5, 2.6)
    put("potted_plant_02", 2.2, 4.4)
    put("ceramic_vase_01", 1.5, 4.7, 0.68)
    put("modern_arm_chair_01", 1.7, 2.3, rot=-80)
    hang("hanging_picture_frame_02", 2.6, 1.8, 1.4, -1)
    hang("hanging_picture_frame_01", 3.4, 1.8, 1.0, 1)
    ceiling_lamp("kugel", 0, 2.6, 110)


def r2():
    shell(wood=(0.28, 0.15, 0.08))
    put("vintage_cabinet_01", -1.2, 4.6)
    put("Sofa_01", 1.2, 4.35)
    put("vintage_grandfather_clock_01", 0.15, 4.7)
    put("round_wooden_table_02", 1.1, 3.1)
    put("ArmChair_01", -0.6, 2.6, rot=160)
    put("GreenChair_01", 2.0, 2.4, rot=-70)
    rug(0.4, 2.8, 2.8, 2.0, (0.32, 0.1, 0.09))
    hang("fancy_picture_frame_02", 1.2, 1.95, 1.4)
    hang("ornate_mirror_01", 2.8, 1.8, 1.3, -1)
    ceiling_lamp("Chandelier_01", 0.2, 2.7, 120)


def r3():
    shell(wood=(0.55, 0.42, 0.28))
    shelf(-2.5, 0.2, D - 0.33, 0.05, 2.5, 6, BUCH, (0.85, 0.85, 0.84), 0.32, 3, True)
    put("vintage_day_bed", 1.3, 4.3)
    put("throw_pillows_01", 1.3, 4.25, 0.42, s=0.8)
    put("side_table_01", 2.4, 3.2)
    put("ceramic_vase_03", 2.4, 3.2, 0.55)
    put("modern_coffee_table_02", 0.9, 2.8)
    put("Ottoman_01", -1.4, 2.6)
    put("potted_plant_01", -2.2, 3.3, s=0.9)
    hang("hanging_picture_frame_02", 1.4, 1.8, 1.6)
    ceiling_lamp("schirm", 0.3, 2.6, 110)


def r4():
    shell(floor=(0.42, 0.38, 0.33))
    put("GothicBed_01", -0.6, 3.75, rot=0, s=1.1)
    put("ClassicNightstand_01", 0.75, 4.6)
    put("mantel_clock_01", 0.75, 4.6, 0.7)
    box(1.35, 2.65, D - 0.62, D, 0, 2.35, mat("schrank", (0.7, 0.66, 0.58), 0.45), 0.01)
    for x in (1.36, 2.005):
        box(x, x + 0.635, D - 0.645, D - 0.62, 0.05, 2.3, mat("schrank", (0.7, 0.66, 0.58), 0.45), 0.005)
    put("GreenChair_01", 1.8, 2.7, rot=-50)
    hang("hanging_picture_frame_02", -0.6, 1.95, 1.4)
    curtain(-1, (0.5, 0.46, 0.4))
    curtain(1, (0.5, 0.46, 0.4))
    ceiling_lamp("kugel", 0.2, 2.6, 90)


def r5():
    shell()
    m, s = mat("bett", (0.75, 0.74, 0.72), 0.9, cloth=True), mat("gestell", (0.4, 0.26, 0.15), 0.5, wood=True)
    box(-1.5, 0.3, 2.85, 4.95, 0.12, 0.35, s)
    box(-1.5, 0.3, 4.9, 4.98, 0.12, 1.1, s)
    box(-1.45, 0.25, 2.88, 4.88, 0.35, 0.6, m, 0.08)
    box(-1.48, 0.28, 2.84, 4.2, 0.45, 0.68, mat("decke", (0.2, 0.28, 0.36), 0.95, cloth=True), 0.09)
    for x in (-1.0, -0.2):
        box(x - 0.34, x + 0.34, 4.3, 4.78, 0.6, 0.76, m, 0.07)
    put("side_table_tall_01", 0.6, 4.7)
    put("painted_wooden_cabinet", 1.8, 4.65)
    put("ornate_mirror_01", 1.8, 4.93, 1.3, s=1.2)
    put("potted_plant_04", 2.2, 4.6, 1.18)
    door(-2.15)
    ceiling_lamp("schirm", 0, 2.7, 95)


def r6():
    shell(floor="tile")
    kitchen(-2.6, 1.0, (0.78, 0.77, 0.74))
    put("electric_stove", 1.4, 4.65, s=1.05)
    box(1.95, 2.6, D - 0.65, D, 0, 1.9, mat("kuehl", (0.8, 0.81, 0.82), 0.25), 0.02)
    put("dining_table", 0.3, 2.6)
    for x, r in ((-0.35, 180), (0.85, 180)):
        put("painted_wooden_chair_01", x, 1.75, rot=r)
    put("painted_wooden_chair_01", 0.3, 3.5)
    put("tea_set_01", 0.2, 2.6, 0.87)
    hang("wall_clock", 2.0, 2.3, 1.2)
    ceiling_lamp("schirm", 0.3, 2.6, 120)


def r7():
    shell(wood=(0.45, 0.31, 0.18))
    kitchen(-0.6, 2.6, (0.16, 0.24, 0.3), (0.55, 0.42, 0.28))
    put("round_wooden_table_01", -1.3, 3.0, s=0.95)
    for a in (20, 140, 260):
        put("dining_chair_02", -1.3 + 0.95 * math.sin(math.radians(a)), 3.0 - 0.95 * math.cos(math.radians(a)), rot=a + 180)
    put("ceramic_vase_02", -1.3, 3.0, 0.95)
    put("Shelf_01", -2.1, 4.85, s=0.95)
    hang("hanging_picture_frame_01", 2.6, 1.8, 1.0, -1)
    ceiling_lamp("kugel", -1.2, 2.9, 60)
    ceiling_lamp("kugel", 1.2, 2.9, 60)


def r8():
    shell(wood=(0.34, 0.2, 0.11))
    shelf(-2.6, -0.2, D - 0.33, 0.05, 2.7, 7, BUCH, (0.32, 0.2, 0.12), 0.32, 9, True)
    shelf(0.9, 2.6, D - 0.33, 0.05, 2.7, 7, BUCH, (0.32, 0.2, 0.12), 0.32, 12, True)
    put("WoodenTable_01", 0.6, 2.9, s=1.25)
    put("desk_lamp_arm_01", 1.3, 2.95, 0.69)
    put("classic_laptop", 0.4, 2.9, 0.69, rot=180, s=0.6)
    put("modern_arm_chair_01", 0.4, 3.75)
    put("ArmChair_01", -1.6, 2.7, rot=60)
    rug(0.2, 3.0, 3.0, 2.0, (0.28, 0.2, 0.16))
    ceiling_lamp("kugel", 0, 2.6, 110)


def office(seed, floor):
    rnd.seed(seed)
    shell(floor=floor)
    for y in (1.5, 3.4):
        for x in (-1.35, 1.35):
            ceiling_lamp("panel", x, y, 60)
    m = mat("raster", (0.7, 0.7, 0.69), 0.8)
    for i in range(1, 9):
        hull(box(-W / 2 + i * 0.6 - 0.008, -W / 2 + i * 0.6 + 0.008, 0, D, H - 0.012, H, m))
    for i in range(1, 9):
        hull(box(-W / 2, W / 2, i * 0.6 - 0.008, i * 0.6 + 0.008, H - 0.012, H, m))


def r9():
    office(3, (0.2, 0.22, 0.25))
    desk_set(-1.4, 2.6, 180)
    desk_set(1.3, 2.7, 160, (0.6, 0.6, 0.58))
    desk_set(-0.3, 4.3, 180)
    shelf(1.2, 2.6, D - 0.4, 0, 2.0, 5, [(0.1, 0.2, 0.4), (0.7, 0.7, 0.7), (0.05, 0.05, 0.05), (0.6, 0.1, 0.1)], (0.75, 0.75, 0.74), 0.38, 4, True)
    put("potted_plant_01", -2.2, 4.3)


def r10():
    office(5, (0.3, 0.29, 0.27))
    box(-1.4, 1.4, 2.2, 3.5, 0.71, 0.75, mat("konf", (0.4, 0.26, 0.15), 0.3, wood=True), 0.01)
    box(-0.9, 0.9, 2.7, 3.0, 0, 0.71, mat("bein", (0.3, 0.3, 0.31), 0.4, 0.6))
    for x in (-0.95, 0, 0.95):
        put("SchoolChair_01", x, 3.95)
        put("SchoolChair_01", x, 1.8, rot=180)
    box(-1.2, 1.2, D - 0.06, D - 0.02, 1.0, 2.35, mat("tafel", (0.9, 0.9, 0.9), 0.2, emit=0.25), 0.01)
    put("potted_plant_02", 2.2, 4.4, s=1.3)


def r11():
    office(8, (0.16, 0.17, 0.18))
    for x in (-1.6, 0.1, 1.8):
        desk_set(x, 3.6, 180, rnd.choice([(0.25, 0.4, 0.6), (0.7, 0.7, 0.7), (0.15, 0.3, 0.2)]))
        desk_set(x, 1.9, 0, (0.4, 0.45, 0.5))
    box(-2.6, 2.6, D - 0.45, D - 0.05, 0, 1.2, mat("sideb", (0.72, 0.72, 0.71), 0.4))
    put("potted_plant_02", 1.6, 4.7, 1.2, s=0.8)


def r12():
    office(11, (0.25, 0.24, 0.24))
    put("metal_office_desk", 0.3, 3.0, rot=180)
    put("classic_laptop", 0.2, 3.0, 0.79, rot=180, s=0.65)
    put("mid_century_lounge_chair", 0.3, 4.0)
    shelf(-2.6, -1.0, D - 0.4, 0, 2.3, 6, BUCH, (0.6, 0.6, 0.6), 0.38, 5, True)
    put("drawer_cabinet", 1.9, 4.7)
    put("SchoolChair_01", -0.6, 1.9, rot=160)
    hang("hanging_picture_frame_01", 0.5, 1.9, 1.2)


def r13():          # Bäckerei / Lebensmittel
    shell(floor="tile")
    w, g = mat("theke", (0.45, 0.28, 0.15), 0.4, wood=True), mat("glast", (0.75, 0.82, 0.82), 0.05)
    box(-2.3, 1.5, 2.75, 3.35, 0, 0.85, w)
    box(-2.35, 1.55, 2.7, 3.4, 1.3, 1.34, w)
    for z in (0.87, 1.08):
        box(-2.3, 1.5, 2.8, 3.3, z, z + 0.012, g)
        r = random.Random(int(z * 100))
        x = -2.2
        while x < 1.4:
            n = r.choice(["croissant", "croissant", "carrot_cake", "strawberry_chocolate_cake", "brot", "brot"])
            if n == "brot":
                for j in range(2):
                    o = box(x - 0.09, x + 0.09, 2.86 + j * 0.2, 3.02 + j * 0.2, z + 0.012, z + 0.1, mat("brot", (0.45, 0.24, 0.09), 0.8, noise=0.4), 0.045)
            else:
                for j in range(2):
                    put(n, x, 2.92 + 0.2 * j, z + 0.012, rot=r.uniform(-30, 30))
            x += 0.24
    put("CashRegister_01", 1.95, 3.0, 0.9, rot=0, s=0.8)
    box(1.55, 2.4, 2.75, 3.35, 0, 0.9, w)
    for i, z in enumerate((1.3, 1.75, 2.2)):
        box(-2.3, 1.5, D - 0.4, D - 0.02, z - 0.02, z + 0.02, w)
        r = random.Random(i)
        x = -2.15
        while x < 1.35:
            c = r.choice([(0.5, 0.27, 0.1), (0.38, 0.19, 0.08), (0.62, 0.4, 0.18), (0.25, 0.13, 0.06)])
            o = box(x - 0.13, x + 0.13, D - 0.36, D - 0.16, z + 0.02, z + 0.17, mat("br%s" % (c,), c, 0.8, noise=0.35), 0.06)
            x += r.uniform(0.27, 0.34)
    put("wicker_basket_01", 2.1, 4.6, 1.0, s=1.4)
    for x in (-1.6, -0.2, 1.2):
        ceiling_lamp("schirm", x, 2.9, 55)


def r14():          # Supermarkt
    shell(floor="tile", skirting=False)
    shelf(-2.68, 2.68, D - 0.45, 0.1, 2.3, 6, BUNT, (0.85, 0.85, 0.85), 0.44, 21)
    for x in (-1.45, 1.05):          # Gondeln in Blickrichtung
        n = 5
        for i in range(n + 1):
            z = 0.1 + i * 0.32
            bbox(x, x + 0.42, 1.0, 3.7, z - 0.012, z + 0.012, mat("reg", (0.82, 0.82, 0.82), 0.4))
        bbox(x + 0.2, x + 0.22, 1.0, 3.7, 0.1, 1.8, mat("reg", (0.82, 0.82, 0.82), 0.4))
        r = random.Random(int(x * 10))
        for i in range(n):
            for s in (0, 1):
                y = 1.03
                while y < 3.5:
                    c = r.choice(BUNT)
                    k = r.choice((0.6, 0.85, 1.1))
                    c = tuple(min(1, v * k) for v in c)
                    w, h = r.uniform(0.07, 0.15), r.uniform(0.14, 0.27)
                    for _ in range(r.randint(1, 4)):
                        if y + w > 3.67:
                            break
                        z = 0.112 + i * 0.32
                        bbox(x + (0.03 if s == 0 else 0.24), x + (0.18 if s == 0 else 0.39), y, y + w * 0.95, z, z + h, mat("g%.2f%.2f%.2f" % c, c, 0.45))
                        y += w
        shelf(x, x + 0.42, 0.95, 0.1, 1.7, 5, BUNT, (0.85, 0.85, 0.85), 0.05, 7)
    for y in (1.2, 2.6, 4.0):
        for x in (-1.6, 0, 1.6):
            ceiling_lamp("panel", x, y, 55)


def r15():          # Mode
    shell(wood=(0.52, 0.4, 0.27))
    mannequin(-1.75, 0.8, STOFF[2], STOFF[0], 15)
    mannequin(-1.05, 1.0, STOFF[4], STOFF[3], -10)
    mannequin(1.75, 0.85, STOFF[6], STOFF[7], -15)
    rack(-1.7, 3.0, 1.5, 3, 80)
    rack(1.8, 3.0, 1.5, 4, 95)
    rack(-1.3, 4.5, 2.2, 6)
    rack(1.5, 4.5, 1.9, 8)
    t = mat("tischh", (0.6, 0.45, 0.3), 0.4, wood=True)
    box(-0.65, 0.65, 2.4, 3.3, 0.72, 0.77, t)
    for x in (-0.6, 0.55):
        for y in (2.45, 3.2):
            box(x, x + 0.05, y, y + 0.05, 0, 0.72, t)
    r = random.Random(5)
    for x in (-0.42, 0.0, 0.42):
        for y in (2.62, 3.05):
            z = 0.77
            for _ in range(r.randint(3, 6)):
                c = r.choice(STOFF)
                box(x - 0.16, x + 0.16, y - 0.13, y + 0.13, z, z + 0.035, mat("st%s" % (c,), c, 0.9, cloth=True), 0.012)
                z += 0.036
    box(-0.5, 0.5, D - 0.04, D - 0.01, 2.2, 2.55, mat("logo", (0.05, 0.05, 0.05), 0.5))
    for y in (1.2, 3.2):
        for x in (-1.3, 1.3):
            ceiling_lamp("strahler", x, y, 85)


def r16():          # Dienstleistung (Agentur, Reisebüro, Versicherung)
    shell(floor=(0.3, 0.31, 0.33))
    desk_set(-1.2, 3.3, 180)
    desk_set(1.3, 3.3, 180, (0.6, 0.62, 0.65))
    for x in (-1.5, -0.9, 1.0, 1.6):
        put("SchoolChair_01", x, 2.2, rot=180)
    shelf(-2.6, -0.9, D - 0.36, 0.0, 2.2, 6, BUNT, (0.8, 0.8, 0.8), 0.34, 41, True)
    for x in (0.0, 1.0, 2.0):
        c = [(0.1, 0.35, 0.55), (0.8, 0.55, 0.15), (0.15, 0.45, 0.35)][int(x)]
        box(x - 0.35, x + 0.35, D - 0.04, D - 0.01, 1.2, 2.2, mat("plakat%d" % x, c, 0.4, noise=0.6))
    put("potted_plant_01", 2.25, 1.4)
    for y in (1.5, 3.5):
        for x in (-1.3, 1.3):
            ceiling_lamp("panel", x, y, 65)


def r17():          # Wohnen, Deko, Blumen
    shell(wood=(0.4, 0.27, 0.16))
    put("steel_frame_shelves_03", -1.3, 4.6)
    put("steel_frame_shelves_03", 1.5, 4.6, rot=180)
    r = random.Random(3)
    ns = ["ceramic_vase_01", "ceramic_vase_02", "ceramic_vase_03", "brass_vase_01", "potted_plant_04", "horse_statue_01", "wicker_basket_01", "mantel_clock_01"]
    for cx in (-1.3, 1.5):
        for z in (0.5, 1.05, 1.6, 2.3):
            for i in range(5):
                put(r.choice(ns), cx - 0.9 + 0.42 * i, 4.5, z, rot=r.uniform(-30, 30), s=0.8)
    put("painted_wooden_sofa", -1.2, 2.6, rot=20)
    put("throw_pillows_01", -1.2, 2.6, 0.5, rot=20)
    put("coffee_table_round_01", 0.8, 2.5)
    put("tea_set_01", 0.8, 2.5, 0.49)
    put("potted_plant_01", 2.1, 1.5)
    put("potted_plant_02", -2.2, 1.2)
    put("ArmChair_01", 1.9, 3.1, rot=-40)
    put("wooden_display_shelves_01", 0.1, 1.2, rot=90, s=0.7)
    for i in range(3):
        put(ns[i], -0.2 + 0.3 * i, 1.2, 1.09, s=0.8)
    for y in (1.6, 3.4):
        ceiling_lamp("strahler", 0, y, 110)
    ceiling_lamp("Chandelier_03", 1.6, 2.4, 40)


def r18():          # Gastronomie
    shell(ceil=(0.6, 0.56, 0.5), wood=(0.24, 0.13, 0.07))
    w = mat("bar", (0.22, 0.11, 0.06), 0.3, wood=True)
    box(-2.6, 1.4, D - 1.35, D - 0.85, 0, 1.05, w)
    box(-2.65, 1.45, D - 1.42, D - 0.8, 1.05, 1.1, mat("barp", (0.1, 0.06, 0.04), 0.15))
    for i, z in enumerate((1.35, 1.75, 2.15)):
        box(-2.5, 1.3, D - 0.28, D - 0.02, z - 0.015, z + 0.015, w)
        r = random.Random(i)
        for k in range(26):
            x = -2.4 + k * 0.14
            c = r.choice([(0.05, 0.12, 0.05), (0.3, 0.14, 0.03), (0.6, 0.6, 0.55), (0.35, 0.05, 0.04), (0.5, 0.35, 0.1)])
            bcyl(x, D - 0.16, z + 0.015, z + 0.2, 0.035, mat("fl%s" % (c,), c, 0.1), seg=12)
            bcyl(x, D - 0.16, z + 0.2, z + 0.29, 0.013, mat("fl%s" % (c,), c, 0.1), seg=8)
    box(-2.5, 1.3, D - 0.03, D - 0.01, 1.2, 2.5, mat("spiegel", (0.7, 0.66, 0.58), 0.05, 0.9))
    for x in (-1.9, -1.1, -0.3, 0.5):
        put("bar_chair_round_01", x, 3.35)
    for x, y in ((-1.6, 1.6), (0.3, 2.0), (1.9, 1.4), (2.0, 3.3)):
        put("round_wooden_table_02", x, y)
        put("gallinera_chair", x - 0.62, y + 0.1, rot=90, s=0.92)
        put("gallinera_chair", x + 0.62, y - 0.05, rot=-90, s=0.92)
        cyl(x, y, 0.75, 0.83, 0.04, mat("kerze", (1.0, 0.75, 0.4), 0.5, emit=6))
    hang("fancy_picture_frame_01", 3.4, 1.9, 1.3, 1)
    hang("fancy_picture_frame_02", 2.4, 1.9, 1.1, -1)
    for x, y in ((-1.6, 1.6), (0.3, 2.0), (1.9, 1.4), (-0.6, 3.8)):
        ceiling_lamp("schirm", x, y, 38)


def r19():          # Bank, Praxis, Apotheke
    shell(floor="tile")
    m = mat("empfang", (0.8, 0.8, 0.79), 0.25)
    box(-1.6, 1.0, 3.0, 3.5, 0, 1.1, m, 0.02)
    box(-1.65, 1.05, 2.92, 3.55, 1.1, 1.14, mat("eplatte", (0.35, 0.24, 0.15), 0.3, wood=True))
    shelf(-2.6, 1.2, D - 0.32, 0.6, 2.4, 6, [(0.85, 0.86, 0.87), (0.3, 0.5, 0.65), (0.2, 0.5, 0.35), (0.75, 0.2, 0.18), (0.8, 0.8, 0.75)], (0.88, 0.88, 0.87), 0.3, 51)
    for y in (1.2, 1.8, 2.4):
        put("SchoolChair_01", 2.2, y, rot=-90)
    door(1.95)
    put("potted_plant_02", -2.2, 1.6, s=1.4)
    for y in (1.2, 2.9):
        for x in (-1.3, 1.3):
            ceiling_lamp("panel", x, y, 75)


def r20():          # Bücher, Kunst
    shell(wood=(0.36, 0.23, 0.14))
    shelf(-2.68, 2.68, D - 0.34, 0.0, 2.8, 8, BUCH, (0.45, 0.3, 0.18), 0.33, 61, True)
    t = mat("bt", (0.5, 0.34, 0.2), 0.4, wood=True)
    for x, y in ((-1.4, 2.4), (1.3, 2.6), (0.0, 1.0)):
        bbox(x - 0.6, x + 0.6, y - 0.4, y + 0.4, 0.0, 0.7, t)
        r = random.Random(int(x * 10))
        for i in range(5):
            for j in range(3):
                z = 0.7
                c = r.choice(BUCH)
                for _ in range(r.randint(1, 7)):
                    bbox(x - 0.52 + i * 0.22, x - 0.36 + i * 0.22, y - 0.36 + j * 0.25, y - 0.14 + j * 0.25, z, z + 0.024, mat("b%s" % (c,), c, 0.5))
                    z += 0.026
    put("book_encyclopedia_set_01", 0.0, 1.0, 0.78)
    put("ArmChair_01", 2.1, 3.9, rot=-30)
    for y in (1.4, 3.3):
        ceiling_lamp("strahler", -1.2, y, 75)
        ceiling_lamp("strahler", 1.2, y, 75)


def r21():          # Hotelhalle
    shell(floor="stone")
    box(-1.9, 0.9, 3.7, 4.2, 0, 1.12, mat("rez", (0.3, 0.17, 0.09), 0.25, wood=True), 0.02)
    box(-1.95, 0.95, 3.6, 4.25, 1.12, 1.16, mat("marm", (0.75, 0.72, 0.66), 0.12, noise=0.3))
    put("mantel_clock_01", 0.5, 3.9, 1.16)
    put("sofa_02", 1.5, 2.6, rot=-20)
    put("coffee_table_round_01", 0.9, 1.6)
    put("ArmChair_01", -0.4, 1.7, rot=70)
    put("ArmChair_01", -1.7, 2.3, rot=40)
    put("potted_plant_01", 2.2, 4.4, s=1.2)
    put("marble_bust_01", -2.3, 4.4, 1.0)
    box(-2.5, -2.1, 4.2, 4.6, 0, 1.0, mat("marm", (0.75, 0.72, 0.66), 0.12, noise=0.3))
    hang("fancy_picture_frame_02", -0.5, 2.1, 1.8)
    ceiling_lamp("Chandelier_01", 0.2, 2.4, 170)


def r22():          # leerer Laden
    shell(floor=(0.32, 0.31, 0.29), day=170)
    door(1.6, (0.5, 0.48, 0.45))
    put("cardboard_box_01", -1.6, 4.3, s=1.2)
    put("cardboard_box_01", -1.1, 4.4, rot=30, s=1.1)
    put("cardboard_box_01", -1.4, 4.35, 0.4, rot=10)
    box(0.0, 0.9, 4.0, 4.4, 0, 0.8, mat("bock", (0.45, 0.32, 0.2), 0.8, wood=True))
    lamp(0, 2.5, H - 0.1, 25, 0.3)


def r23():          # Saal
    shell((0.24, 0.27, 0.21), ceil=(0.78, 0.74, 0.64), wood=(0.38, 0.22, 0.11))
    g = mat("gold", (0.75, 0.55, 0.22), 0.35, 0.8)
    st = mat("stuck", (0.78, 0.74, 0.66), 0.7)
    hull(box(-W / 2, W / 2, D - 0.06, D, 0, 0.9, st))
    hull(box(-W / 2, W / 2, D - 0.12, D, H - 0.35, H, st, 0.03))
    for s in (-1, 1):
        x = s * W / 2
        hull(box(min(x, x - s * 0.06), max(x, x - s * 0.06), 0, D, 0, 0.9, st))
        hull(box(min(x, x - s * 0.12), max(x, x - s * 0.12), 0, D, H - 0.35, H, st, 0.03))
    for x, sc in ((-1.6, 2.2), (0.0, 2.7), (1.6, 2.2)):
        hang("fancy_picture_frame_02" if x else "fancy_picture_frame_01", x, 2.0, sc)
    for y in (1.6, 3.3):
        hang("fancy_picture_frame_01", y, 2.0, 2.0, -1)
        hang("fancy_picture_frame_02", y, 2.0, 1.8, 1)
    for x in (-0.9, 0.9):
        box(x - 0.2, x + 0.2, 3.9, 4.3, 0, 1.1, mat("marm", (0.7, 0.67, 0.6), 0.15, noise=0.3))
        put("marble_bust_01", x, 4.1, 1.1)
    ceiling_lamp("Chandelier_03", 0, 2.5, 190)


ROOMS = [r0, r1, r2, r3, r4, r5, r6, r7, r8, r9, r10, r11, r12, r13, r14, r15, r16, r17, r18, r19, r20, r21, r22, r23]


def layers(path):
    """Farbe mit Deckung und Tiefe aus der Blender-Datei lesen."""
    b = oiio.ImageBuf(path)
    n = b.spec().channelnames
    a = np.asarray(b.get_pixels(oiio.FLOAT)).reshape(b.spec().height, b.spec().width, len(n))
    ix = [next(i for i, c in enumerate(n) if c.endswith("Combined." + k)) for k in "RGBA"]
    z = next(i for i, c in enumerate(n) if c.endswith("Depth.Z"))
    return a[:, :, ix], a[:, :, z]


def scaled(a):
    a = np.ascontiguousarray(a if a.ndim == 3 else a[:, :, None], np.float32)
    b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], oiio.FLOAT))
    b.set_pixels(oiio.ROI(), a)
    r = oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, CW, 0, CH, 0, 1, 0, a.shape[2]))
    return np.asarray(r.get_pixels(oiio.FLOAT)).reshape(CH, CW, a.shape[2])


def dilate(c, m, n=24):
    """Farbe der Einrichtung über ihren Rand hinausziehen, sonst entstehen beim Verkleinern dunkle Säume."""
    c, m = c * m[:, :, None], m.astype(np.float32)
    for _ in range(n):
        s, w = np.zeros_like(c), np.zeros_like(m)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            s += np.roll(c, (dy, dx), (0, 1))
            w += np.roll(m, (dy, dx), (0, 1))
        f = (m < 0.5) & (w > 0)
        c[f] = s[f] / w[f][:, None]
        m[f] = 1.0
    mean = c[m > 0.5].mean(axis=0) if (m > 0.5).any() else np.zeros(3)
    c[m < 0.5] = mean
    return c


os.makedirs(WORK, exist_ok=True)
for i, fn in enumerate(ROOMS):
    if ONLY and i not in ONLY or not ONLY and all(os.path.exists(os.path.join(WORK, f"{t}_{i:02d}.exr")) for t in ("huelle", "moebel")):
        continue                   # fertige Räume bleiben liegen, ein abgebrochener Lauf setzt fort
    reset(100 + i)
    fn()
    flush()
    sc = bpy.context.scene
    obs = [o for o in sc.objects if o.type in ("MESH", "EMPTY")]
    for o in sc.objects:
        if o.type == "LIGHT":
            o.visible_camera = False
    for part, film in (("huelle", False), ("moebel", True)):
        for o in obs:
            o.visible_camera = bool(o.get("hull")) != film
        sc.render.film_transparent = film
        sc.render.filepath = os.path.join(WORK, f"{part}_{i:02d}.exr")
        bpy.ops.render.render(write_still=True)
    print("RAUM", i, "fertig", flush=True)

# --- Bogen zusammensetzen (6 x 4), Helligkeit je Raum angleichen ---------------------------------------------------------
files = [(os.path.join(WORK, f"huelle_{i:02d}.exr"), os.path.join(WORK, f"moebel_{i:02d}.exr")) for i in range(24)]
if all(os.path.exists(f) for q in files for f in q):
    big = np.zeros((4 * CH, 6 * CW, 3), np.float32)
    fg = np.zeros((4 * CH, 6 * CW, 4), np.float32)
    for i, (fh, fm) in enumerate(files):
        a = np.maximum(scaled(layers(fh)[0][:, :, :3]), 0)
        rgba, z = layers(fm)
        solid = rgba[:, :, 3] > 0.5
        c = np.where(solid[:, :, None], rgba[:, :, :3] / np.maximum(rgba[:, :, 3:], 1e-3), 0)
        d = np.where(solid, np.clip((z - D) / D, 0, 1) * HULL, 1.0)
        # Tiefe nicht mitteln: Zwischenwerte zwischen Stuhl und Rückwand wären Flächen, die es nicht gibt
        yy = (np.arange(CH) + 0.5) * d.shape[0] / CH
        xx = (np.arange(CW) + 0.5) * d.shape[1] / CW
        d = d[yy.astype(int)][:, xx.astype(int)]
        c = np.maximum(scaled(dilate(c, solid)), 0)
        k = (0.13 if i == 22 else 0.22) / float(np.median(a.mean(axis=2)))
        y, x = (i // 6) * CH, (i % 6) * CW
        for q, dst in ((a * k, big), (c * k, fg)):
            lum = q.mean(axis=2, keepdims=True)
            q = q * np.where(lum > 0.45, 0.45 + 0.55 * (1 - np.exp(-(lum - 0.45) / 0.55)), lum) / np.maximum(lum, 1e-4)      # Lampen weich begrenzen
            dst[y:y + CH, x:x + CW, :3] = np.clip(q, 0, 1) ** (1 / 2.2)
        fg[y:y + CH, x:x + CW, 3] = d
    os.makedirs(OUT, exist_ok=True)
    for name, img in (("rooms.jpg", big), ("rooms_fg.png", fg), ("rooms_depth.png", fg[:, :, 3:])):
        spec = oiio.ImageSpec(img.shape[1], img.shape[0], img.shape[2], oiio.UINT8)
        spec.attribute("CompressionQuality", 92)
        spec.attribute("oiio:UnassociatedAlpha", 1)      # Alpha ist hier Tiefe, die Farbe darf nicht damit multipliziert werden
        o = oiio.ImageOutput.create(os.path.join(OUT, name))
        o.open(os.path.join(OUT, name), spec)
        o.write_image(np.ascontiguousarray(img))
        o.close()
        print(name, "geschrieben")
