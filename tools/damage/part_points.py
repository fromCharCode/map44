"""Eckpunkte der abfallenden Teile: python3 tools/damage/part_points.py [Wagen ...]
Sucht in jedem Teil „Part_<Nummer>“ einer Schadensfassung die äußersten Punkte in 26 Richtungen, dazu weitere, bis kein Netzpunkt mehr
als GAP von einem davon entfernt ist, und schreibt sie als „pts“ zu dem Teil in damage/<Wagen>.json. Die äußersten allein genügten nicht:
Eine geknickte Haube liegt auf dem Knick, und der war im heilen Zustand mitten im Blech. Sie sank 11 cm in die Straße. Das Spiel verschiebt sie wie das Blech und legt daraus den Körper des Trümmerteils an. Ein Quader um das heile
Teil passte nach dem Aufprall nicht mehr: Stoßfänger blieben eine Handbreit über der Straße liegen.
build.py ruft das am Ende selbst auf. Kommt ohne Blender aus."""
import json
import os
import struct
import sys

DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "godot", "assets", "models", "cars", "damage"))
GAP = 0.16          # m, das Verschiebungsgitter hat 13 cm Weite
MOST = 56           # Punkte je Teil, jeder kostet beim Abfallen einige Mikrosekunden
WAYS = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]


def points(js, data, mesh):
    out = []
    for p in js["meshes"][mesh]["primitives"]:
        a = js["accessors"][p["attributes"]["POSITION"]]
        v = js["bufferViews"][a["bufferView"]]
        at = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        step = v.get("byteStride") or 12
        out += [struct.unpack_from("<3f", data, at + k * step) for k in range(a["count"])]
    return out


def add(folder, name):
    raw = open(os.path.join(folder, name + ".glb"), "rb").read()
    n = struct.unpack("<I", raw[12:16])[0]
    js, data = json.loads(raw[20:20 + n]), raw[28 + n:]
    path = os.path.join(folder, name + ".json")
    with open(path) as f:
        meta = json.load(f)
    done = 0
    for node in js["nodes"]:
        key = node.get("name", "")[5:]
        if not node.get("name", "").startswith("Part_") or "mesh" not in node or key not in meta["parts"]:
            continue
        pts = points(js, data, node["mesh"])
        far = list({max(pts, key=lambda p: p[0] * w[0] + p[1] * w[1] + p[2] * w[2]) for w in WAYS})
        some = pts[::max(1, len(pts) // 2500)]
        gap = [min((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2 for q in far) for p in some]
        while len(far) < MOST and max(gap) > GAP * GAP:
            q = some[gap.index(max(gap))]
            far.append(q)
            gap = [min(g, (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2) for g, p in zip(gap, some)]
        meta["parts"][key]["pts"] = sorted([round(c, 3) for c in p] for p in far)
        done += 1
    with open(path, "w") as f:
        json.dump(meta, f, ensure_ascii=False, separators=(",", ":"))
    return done


if __name__ == "__main__":
    for car in sys.argv[1:] or sorted(f[:-4] for f in os.listdir(DIR) if f.endswith(".glb")):
        print(car, add(DIR, car), "Teile")
