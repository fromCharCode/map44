"""Ecken und Flächen von Bus, Bahn und Lkw für die Teilung an der Trefferstelle (scripts/damage_fine.gd). Reines Python, wird von
bus_glass.py aufgerufen.

Diese Fahrzeuge beulen über ihr Originalnetz. An einer Buswand haben drei Viertel der Lackfläche Kanten über einen halben Meter, und
verschoben werden nur Ecken: Eine Beule fiele dazwischen. Das Spiel teilt deshalb beim Treffer nach. Es braucht dafür die Netzdaten im
Hauptspeicher. Aus der Grafikkarte zurückgelesen kämen sie nur mit einem Halt des Hauptfadens.

Geschrieben wird je Fahrzeug oder Bahnabschnitt damage/fine/<Name>.json: Aufbau im Klartext, Zahlen gepackt (zlib, base64). JSON, weil
der Export des Spiels nur diese Endung mitnimmt. Je Fläche stehen Lage, Normale, UV, Ecken der Dreiecke und je halbem Meter Länge die
Dreiecke, die dort liegen. Aufgeführt sind alle, auch hoch oben und tief im Wagen: Bliebe eines weg, dessen Nachbar geteilt wird, klaffte
an der gemeinsamen Kante ein Spalt."""
import base64
import json
import os
import struct
import zlib

CELL = 0.5                                                   # Länge einer Zelle (m), damage_fine.gd rechnet mit demselben Wert
TOP = 2.3                                                    # so hoch trifft ein Pkw oder ein anderer Bus (m)
DEEP = 0.75                                                  # so weit hinter der Außenwand verformt sich noch etwas (m)
SKIP = ("Wheel", "Rim", "Tire", "Bogie", "Bellows", "Hoses", "Contact", "Display", "Far")


def reader(js, data):
    def acc(i):
        a = js["accessors"][i]
        v = js["bufferViews"][a["bufferView"]]
        fmt = "<%d%s" % ({"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]], {5126: "f", 5123: "H", 5125: "I", 5121: "B"}[a["componentType"]])
        at = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        step = v.get("byteStride") or struct.calcsize(fmt)
        return [struct.unpack_from(fmt, data, at + k * step) for k in range(a["count"])]
    return acc


def write(js, data, name, ziel, root, half):
    """root: Knoten, unter dem das Fahrzeugteil in eigenen Koordinaten steht (Bus: Wurzel, Bahn: Abschnitt); half: halbe Breite (m)"""
    acc = reader(js, data)
    todo, take = [(root, [0.0] * 3)], []
    while todo:
        i, off = todo.pop()
        node = js["nodes"][i]
        if i != root:
            if node["name"].startswith(SKIP) or "rotation" in node or "matrix" in node or "scale" in node:
                continue
            off = [a + b for a, b in zip(off, node.get("translation", [0, 0, 0]))]
        todo += [(c, off) for c in node.get("children", [])]
        if "mesh" in node:
            take.append((i, off))
    ends = [js["accessors"][p["attributes"]["POSITION"]][m][2] + off[2] for i, off in take if "Body" in js["nodes"][i]["name"]
            for p in js["meshes"][js["nodes"][i]["mesh"]]["primitives"] for m in ("min", "max")]
    z0, z1 = min(ends), max(ends)
    cells = int((z1 - z0) / CELL) + 1
    raw, nodes, count = bytearray(), {}, 0
    for i, off in take:
        surf, near = [], 0
        for p in js["meshes"][js["nodes"][i]["mesh"]]["primitives"]:
            at = p["attributes"]
            P, N = acc(at["POSITION"]), acc(at["NORMAL"])
            U = acc(at["TEXCOORD_0"]) if "TEXCOORD_0" in at else []
            I = [t[0] for t in acc(p["indices"])]
            for t in range(0, len(I), 3):                        # Godot zählt andersherum als glTF
                I[t], I[t + 2] = I[t + 2], I[t]
            tab = [[] for _ in range(cells)]
            for t in range(0, len(I), 3):
                q = [[P[k][a] + off[a] for a in range(3)] for k in I[t:t + 3]]
                lo, hi = [min(v[a] for v in q) for a in range(3)], [max(v[a] for v in q) for a in range(3)]
                near += lo[1] < TOP and (max(-lo[0], hi[0]) > half - DEEP or lo[2] < z0 + DEEP or hi[2] > z1 - DEEP)
                # was über den Wagenkasten hinausragt (Kupplung, Boden am Gelenk), gehört zur ersten oder letzten Zelle
                first, last = (min(max(int((v - z0) / CELL), 0), cells - 1) for v in (lo[2], hi[2]))
                for c in range(first, last + 1):
                    tab[c].append(t // 3)
            for rows, code in ((P, "f"), (N, "f"), (U, "f"), ([(k,) for k in I], "i"), ([(k,) for c in tab for k in c], "i")):
                raw.extend(struct.pack("<%d%s" % (sum(len(r) for r in rows), code), *(v for r in rows for v in r)))
            surf.append([len(P), len(U), len(I), [len(c) for c in tab]])
            count += len(I) // 3
        if near:
            nodes[js["nodes"][i]["name"]] = {"off": off, "surf": surf}
        else:                                                    # liegt außerhalb der Reichweite, etwa ein Dachaufbau
            size = sum((s[0] * 6 + s[1] * 2 + s[2] + sum(s[3])) * 4 for s in surf)
            del raw[len(raw) - size:]
    out = {"z0": z0, "cells": cells, "size": len(raw), "nodes": nodes, "data": base64.b64encode(zlib.compress(bytes(raw), 9)).decode()}
    os.makedirs(ziel, exist_ok=True)
    path = os.path.join(ziel, name + ".json")
    json.dump(out, open(path, "w"), separators=(",", ":"))
    print("  %s: %d Netze, %d Dreiecke, %.2f MB" % (name, len(nodes), count, os.path.getsize(path) / 1e6))
