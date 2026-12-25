"""Busscheiben und Außenhaut von Bus und Bahn: python3 tools/damage/bus_glass.py
Schreibt assets/models/cars/damage/glass_bus.json. Busse beulen über ihr Originalnetz ein, dort gibt es keine Scheibennummern.
Jede Scheibe ist aber ein eigenes Netzstück, Ort und halbe Maße genügen dem Shader, um sie einzeln zerfallen zu lassen.
Dazu die Hülle: Lage der Außenhaut je Ansicht auf einem groben Raster. Ohne sie nähme das Spiel den umschließenden Quader,
und der reicht bis zu den Außenspiegeln: Die Beule säße 30 cm vor der Wand. „body“ ist der Umriss des Aufbaus, daran erkennt
das Spiel den Wagen (Bahnabschnitte heißen in jedem Modell gleich).
Dazu schreibt es über mesh_data.py die Netzdaten nach damage/fine, mit denen das Spiel die Trefferstelle feiner teilt.
Nach jeder Änderung an den Modellen neu laufen lassen, „source“ ist der SHA-1 des Ausgangsmodells. Kommt ohne Blender aus."""
import hashlib
import json
import math
import os
import struct

import mesh_data

HERE = os.path.dirname(os.path.abspath(__file__))
CARS = os.path.abspath(os.path.join(HERE, "..", "..", "godot", "assets", "models", "cars"))
PROPS = os.path.join(CARS, "..", "props")
FINE = os.path.join(CARS, "damage", "fine")
SKIP = ("Wheel", "Rim", "Tire", "Interior", "Bogie", "Bellows", "Hoses", "Display", "Far", "DoorShade")
STEP = 0.08                                                  # Abstand der Punkte auf großen Flächen, enger als das Raster (m)
DEEP = 0.6                                                   # so weit darf die Haut hinter dem Umriss der Ansicht liegen (m)
VIEWS = (("front", 2, 1, 0, 1, 14, 10), ("rear", 2, -1, 0, 1, 14, 10), ("left", 0, 1, 2, 1, 48, 10), ("right", 0, -1, 2, 1, 48, 10),
         ("top", 1, -1, 2, 0, 48, 10))                       # Ansicht, Achse, Richtung nach innen, quer, hoch, Raster
TYPES = {5126: "f", 5123: "H", 5125: "I", 5121: "B"}


def read(path):
    raw = open(path, "rb").read()
    n = struct.unpack("<I", raw[12:16])[0]
    return json.loads(raw[20:20 + n]), raw[28 + n:], hashlib.sha1(raw).hexdigest()


def accessor(js, data, i):
    a = js["accessors"][i]
    v = js["bufferViews"][a["bufferView"]]
    fmt = "<%d%s" % ({"SCALAR": 1, "VEC3": 3}[a["type"]], TYPES[a["componentType"]])
    at = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    step = v.get("byteStride") or struct.calcsize(fmt)
    return [struct.unpack_from(fmt, data, at + k * step) for k in range(a["count"])]


def pieces(points, index):
    """zusammenhängende Netzstücke als [unten, oben]; gleiche Orte gelten als derselbe Punkt"""
    known = {}
    ids = [known.setdefault(tuple(round(c * 500) for c in p), len(known)) for p in points]
    up = list(range(len(known)))

    def top(a):
        while up[a] != a:
            up[a] = up[up[a]]
            a = up[a]
        return a

    for t in range(0, len(index), 3):
        a = top(ids[index[t]])
        up[top(ids[index[t + 1]])] = a
        up[top(ids[index[t + 2]])] = a
    box = {}
    for p, i in zip(points, ids):
        lo, hi = box.setdefault(top(i), ([9e9] * 3, [-9e9] * 3))
        for k in range(3):
            lo[k] = min(lo[k], p[k])
            hi[k] = max(hi[k], p[k])
    return box.values()


def offset(js, parent, i, stop=None):
    off = [0.0] * 3
    while i is not None and i != stop:
        off = [a + b for a, b in zip(off, js["nodes"][i].get("translation", [0, 0, 0]))]
        i = parent.get(i)
    return off


def windows(js, data, parent, root):
    """Fenster eines Bahnabschnitts als [Mitte, halbe Maße]. Das Verbundglas bleibt dort stehen, die Risse enden an der Dichtung"""
    out = []
    for i, node in enumerate(js["nodes"]):
        up = i
        while up is not None and up != root:
            up = parent.get(up)
        if up is None or "mesh" not in node:
            continue
        off = offset(js, parent, i, root)
        for p in js["meshes"][node["mesh"]]["primitives"]:
            if js["materials"][p["material"]]["name"] not in ("TramWindow", "TramWindscreen"):
                continue
            idx = [t[0] for t in accessor(js, data, p["indices"])]
            for lo, hi in pieces(accessor(js, data, p["attributes"]["POSITION"]), idx):
                out.append([[round((a + b) / 2 + o, 3) for a, b, o in zip(lo, hi, off)], [round((b - a) / 2, 3) for a, b in zip(lo, hi)]])
    return sorted(out)


def skin(js, data, parent, root, size=None):
    """Punkte der Außenhaut unterhalb von root, ohne Spiegel und Stromabnehmer; dazu der Umriss des Aufbaus. size ist der
    Eintrag aus dem MANIFEST: Am Lkw ist nur das Fahrerhaus lackiert, der Koffer ist breiter und höher"""
    pts, body = [], None
    half, high = (size["width"] / 2, size["height"] + 0.05) if size else (0.0, 3.6)
    todo, take = [root], []
    while todo:
        i = todo.pop()
        node = js["nodes"][i]
        if node["name"].startswith(SKIP) or node["name"].endswith(("Interior", "Shade")):
            continue
        todo += node.get("children", [])
        if "mesh" in node:
            take.append(i)
    for i in take:
        node = js["nodes"][i]
        prims = js["meshes"][node["mesh"]]["primitives"]
        if "Body" in node["name"] and not node["name"].startswith("Rear"):
            box = [js["accessors"][p["attributes"]["POSITION"]] for p in prims]
            body = [[round(min(b["min"][k] for b in box), 3) for k in range(3)], [round(max(b["max"][k] for b in box), 3) for k in range(3)]]
        if "Body" in node["name"]:
            for p in prims:
                if js["materials"][p["material"]]["name"] in ("CarPaint", "TramPaint"):
                    half = max(half, js["accessors"][p["attributes"]["POSITION"]]["max"][0])
    for i in take:
        node = js["nodes"][i]
        off = offset(js, parent, i, root)
        for p in js["meshes"][node["mesh"]]["primitives"]:
            if js["materials"][p["material"]]["name"] == "Bellows":
                continue                                     # der Balg ragt an der Kuppelseite über den Wagen hinaus
            v = [[a + b for a, b in zip(q, off)] for q in accessor(js, data, p["attributes"]["POSITION"])]
            idx = [t[0] for t in accessor(js, data, p["indices"])]
            for t in range(0, len(idx), 3):
                a, b, c = v[idx[t]], v[idx[t + 1]], v[idx[t + 2]]
                if max(abs(a[0]), abs(b[0]), abs(c[0])) > half + 0.03 or max(a[1], b[1], c[1]) > high:
                    continue
                n = min(int(max(math.dist(a, b), math.dist(b, c), math.dist(c, a)) / STEP) + 1, 170)
                for r in range(n + 1):
                    for s in range(n + 1 - r):
                        f, g = r / n, s / n
                        pts.append([a[k] + (b[k] - a[k]) * f + (c[k] - a[k]) * g for k in range(3)])
    return pts, body


def hull(pts, truck=False):
    """Lage der Außenhaut je Ansicht. Am Lkw liegt in „front“, „rear“ und „top“ auch weit hinter dem Umriss echtes Blech:
    das Fahrerhausdach unter dem Koffer, die Stirnwand über dem Fahrerhaus"""
    lo = [min(p[k] for p in pts) for k in range(3)]
    hi = [max(p[k] for p in pts) for k in range(3)]
    out = {}
    for name, a, sg, u, v, nu, nv in VIEWS:
        g = [[None] * nu for _ in range(nv)]
        fu, fv = nu / (hi[u] - lo[u]), nv / (hi[v] - lo[v])
        for p in pts:
            i, j = min(int((p[u] - lo[u]) * fu), nu - 1), min(int((p[v] - lo[v]) * fv), nv - 1)
            d = p[a] * sg
            if g[j][i] is None or d < g[j][i]:
                g[j][i] = d
        # Durch offene Balgenden, Fenster und Radhäuser sieht man bis zur Gegenseite. Das ist nicht die Haut
        if not truck or name in ("left", "right"):
            top = min(d for row in g for d in row if d is not None)
            g = [[None if d is None or d > top + DEEP else d for d in row] for row in g]
        while any(d is None for row in g for d in row):         # Lücken aus den Nachbarn füllen
            new = [row[:] for row in g]
            for j in range(nv):
                for i in range(nu):
                    if g[j][i] is None:
                        near = [g[y][x] for y, x in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)) if 0 <= y < nv and 0 <= x < nu and g[y][x] is not None]
                        if near:
                            new[j][i] = sum(near) / len(near)
            g = new
        out[name] = {"nu": nu, "nv": nv, "u0": round(lo[u], 3), "u1": round(hi[u], 3), "v0": round(lo[v], 3), "v1": round(hi[v], 3),
                     "d": [round(d * sg, 3) for row in g for d in row]}
    return out


def main():
    out = {}
    with open(os.path.join(CARS, "MANIFEST.json")) as f:
        sizes = json.load(f)
    for name in ("bus_solo.glb", "bus_articulated.glb", "lkw_koffer_12t.glb", "lkw_sattelzug.glb"):
        if not os.path.exists(os.path.join(CARS, name)):
            print(name, "fehlt, ausgelassen")
            continue
        js, data, sha = read(os.path.join(CARS, name))
        parent = {c: i for i, n in enumerate(js["nodes"]) for c in n.get("children", [])}
        panes = []
        for i, node in enumerate(js["nodes"]):
            if "mesh" not in node or not node["name"].endswith("Glass"):
                continue                                   # Türen bewegen sich, ihre Scheiben bleiben ganz
            off = offset(js, parent, i)
            for p in js["meshes"][node["mesh"]]["primitives"]:
                idx = [t[0] for t in accessor(js, data, p["indices"])]
                for lo, hi in pieces(accessor(js, data, p["attributes"]["POSITION"]), idx):
                    c = [round((a + b) / 2 + o, 3) for a, b, o in zip(lo, hi, off)]
                    s = [round((b - a) / 2, 3) for a, b in zip(lo, hi)]
                    panes.append({"c": c, "s": s, "kind": "rear" if s[0] > 0.5 else "side"})
        first = min((q["c"][2] for q in panes), default=0.0)
        for q in panes:
            if q["kind"] == "rear" and q["c"][2] < first + 0.6:
                q["kind"] = "front"
        panes.sort(key=lambda q: (q["kind"], q["c"][0], q["c"][2]))
        pts, body = skin(js, data, parent, next(i for i in range(len(js["nodes"])) if i not in parent), sizes[name])
        out[name] = {"source": sha, "panes": panes, "body": body, "hull": hull(pts, name.startswith("lkw_"))}
        print(name, len(panes), "Scheiben", {k: sum(q["kind"] == k for q in panes) for k in ("front", "side", "rear")})
        root = next(i for i in range(len(js["nodes"])) if i not in parent)
        mesh_data.write(js, data, name[:-4], FINE, root, sizes[name]["width"] / 2 if name.startswith("lkw_") else 1.27)
    for name in ("tram_sections.glb", "tram_dxdd.glb"):
        js, data, sha = read(os.path.join(PROPS, name))
        parent = {c: i for i, n in enumerate(js["nodes"]) for c in n.get("children", [])}
        for i, node in enumerate(js["nodes"]):
            if node["name"].startswith("Section_"):
                pts, body = skin(js, data, parent, i)
                out["%s:%s" % (name, node["name"])] = {"source": sha, "body": body, "glass": windows(js, data, parent, i), "hull": hull(pts)}
        for i, n in enumerate(js["nodes"]):
            if n["name"].startswith("Section_"):
                mesh_data.write(js, data, "%s_%s" % (name[:-4], n["name"]), FINE, i, 1.30)
    for k in out:
        h = out[k]["hull"]
        mid = len(h["left"]["d"]) // 2 + 24
        print("%-34s Umriss %s bis %s, Seitenwand %.2f / %.2f" % (k, out[k]["body"][0], out[k]["body"][1], h["left"]["d"][mid], h["right"]["d"][mid]))
    path = os.path.join(CARS, "damage", "glass_bus.json")
    with open(path, "w") as f:
        f.write("{\n" + ",\n".join('"%s": %s' % (k, json.dumps(out[k])) for k in out) + "\n}\n")


if __name__ == "__main__":
    main()
