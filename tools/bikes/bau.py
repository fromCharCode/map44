"""Setzt eine Figur der Fußgängerreihe auf ein Fahrrad und schreibt das fertige Modell (reines Python 3).

    python3 tools/bikes/bau.py <Ordner mit den Rohmodellen aus rad_build.py> [--ziel <Ordner>] [Namen]

Die Figur kommt unverändert aus godot/assets/models/peds (oder PEDS_DIR): Netze, Stufen, Gewichte und Texturnamen bleiben, nur die
Finger legen sich um den Griff und das Haar unter den Helm. Ein neuer Stand der Figur braucht also nur einen neuen Lauf.

    Bike (extras: Maße)
      Body, Lights, Wheel_R, Fork{Bar, Lights_F, Wheel_F}, Crank{Pedal_L, Pedal_R}, Shade, Far, Far_Rider
      Armature (extras: Texturen der Figur){<Figur>, _mid, _far, _min, Hips...}
        Helm hängt am Knochen Head

Bewegungen: Ride (genau eine Umdrehung der Kurbel, nahtlos), Coast (rollt, Pedale waagerecht), Stand (linker Fuß am Boden).
Laufräder und Lenkung dreht das Spiel, siehe godot/scripts/bike_model.gd.
"""
from __future__ import annotations

import json
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import haltung as H  # noqa: E402
from haltung import add, mm, mt, mul, mv, norm, quat, rx, sub  # noqa: E402

RIDE_N, STILL_N = 24, 16             # Stützstellen je Umdrehung bzw. je Atemzug
RIDE_T, COAST_T, STAND_T = 1.0, 3.6, 5.0


class Schreiber:
    """Sammelt Puffer für eine neue GLB"""

    def __init__(self):
        self.bufs, self.views, self.accs, self.off = [], [], [], 0

    def push(self, raw, target=None):
        raw += b"\0" * (-len(raw) % 4)
        v = {"buffer": 0, "byteOffset": self.off, "byteLength": len(raw)}
        if target:
            v["target"] = target
        self.views.append(v)
        self.bufs.append(raw)
        self.off += len(raw)
        return len(self.views) - 1

    def acc(self, raw, comp, typ, count, target=None, **k):
        self.accs.append({"bufferView": self.push(raw, target), "componentType": comp, "count": count, "type": typ, **k})
        return len(self.accs) - 1

    def floats(self, rows, typ, target=None, grenzen=False):
        rows = [r if isinstance(r, tuple) else (r,) for r in rows]
        k = {}
        if grenzen:
            k = {"min": [min(r[c] for r in rows) for c in range(len(rows[0]))], "max": [max(r[c] for r in rows) for c in range(len(rows[0]))]}
        return self.acc(struct.pack("<%df" % (len(rows) * len(rows[0])), *[c for r in rows for c in r]), 5126, typ, len(rows), target, **k)

    def kopie(self, g, i, target=None):
        a = g.j["accessors"][i]
        return self.acc(g.raw(i), a["componentType"], a["type"], a["count"], target, **{k: a[k] for k in ("min", "max", "normalized") if k in a})

    def netz(self, V, I, mat, namen=None):
        """Teilnetz aus Ecken (Ort, Normale, UV, UV2, Gewichte); namen = Knochenliste oder None für ein starres Netz"""
        at = {"POSITION": self.floats([tuple(v[0]) for v in V], "VEC3", 34962, True), "NORMAL": self.floats([tuple(v[1]) for v in V], "VEC3", 34962),
              "TEXCOORD_0": self.floats([v[2] for v in V], "VEC2", 34962), "TEXCOORD_1": self.floats([v[3] for v in V], "VEC2", 34962)}
        if namen:
            jo, we = [], []
            for v in V:
                l = sorted(v[4].items(), key=lambda z: -z[1])[:4]
                s = sum(x for _, x in l)
                w = [int(x / s * 65535 + 0.5) for _, x in l]
                w[0] += 65535 - sum(w)
                jo += [namen.index(b) for b, _ in l] + [0] * (4 - len(l))
                we += w + [0] * (4 - len(l))
            at["JOINTS_0"] = self.acc(bytes(jo), 5121, "VEC4", len(V), 34962)
            at["WEIGHTS_0"] = self.acc(struct.pack("<%dH" % len(we), *we), 5123, "VEC4", len(V), 34962, normalized=True)
        return {"attributes": at, "indices": self.acc(struct.pack("<%dH" % len(I), *I), 5123, "SCALAR", len(I), 34963), "material": mat}

    def schreiben(self, path, j):
        j = {"asset": {"version": "2.0", "generator": "tools/bikes/bau.py"}, **j, "accessors": self.accs, "bufferViews": self.views, "buffers": [{"byteLength": self.off}]}
        js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode()
        js += b" " * (-len(js) % 4)
        with open(path, "wb") as fh:
            fh.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + self.off) + struct.pack("<II", len(js), 0x4E4F534A) + js
                     + struct.pack("<II", self.off, 0x004E4942) + b"".join(self.bufs))
        return 28 + len(js) + self.off


# ---------------------------------------------------------------------------------------------- Bewegungen
def bilder(R):
    """{Name: (Zeiten, [(Haltung, Kurbelwinkel, Fußneigung links, rechts)])}"""
    tau = 2 * math.pi
    out = {}
    B = []
    for i in range(RIDE_N + 1):
        a = tau * i / RIDE_N
        psi = 90.0 + 360.0 * i / RIDE_N
        # Das Becken neigt sich zur Seite des drückenden Beins, der Kopf nickt kaum merklich im doppelten Takt
        B.append((R.pose(psi, math.sin(math.radians(psi)), kopf=0.5 * math.sin(2 * a))[0], psi, R.neigung(psi, "L"), R.neigung(psi, "R")))
    out["Ride"] = ([RIDE_T * i / RIDE_N for i in range(RIDE_N + 1)], B)
    B = []
    for i in range(STILL_N + 1):
        a = tau * i / STILL_N
        # Die Kurbel pendelt leicht. Stünde sie genau in der Ruhelage, ließe Godots Import die Spuren der Beine weg, und sie
        # blieben nach dem Losfahren in der Haltung aus Stand
        psi = 90.0 + 2.0 * math.sin(a)
        B.append((R.pose(psi, 0.0, atem=math.sin(a), kopf=0.6 * math.sin(a), blick=2.0 * math.sin(a + 1.0))[0], psi, R.neigung(psi, "L"), R.neigung(psi, "R")))
    out["Coast"] = ([COAST_T * i / STILL_N for i in range(STILL_N + 1)], B)
    B = []
    for i in range(STILL_N + 1):
        a = tau * i / STILL_N
        B.append((R.pose(60.0, 0.0, True, atem=math.sin(a), blick=9.0 * math.sin(a) + 4.0 * math.sin(2 * a + 0.6))[0], 60.0, 6.0, 6.0))
    out["Stand"] = ([STAND_T * i / STILL_N for i in range(STILL_N + 1)], B)
    return out


def stetig(Q):
    """Vorzeichen der Quaternionen so wählen, dass benachbarte auf dem kürzeren Weg liegen"""
    out = [Q[0]]
    for q in Q[1:]:
        out.append(q if sum(a * b for a, b in zip(q, out[-1])) >= 0 else tuple(-x for x in q))
    return out


# ---------------------------------------------------------------------------------------------- Zusammenbau
def zusammen(name, roh, ziel):
    R = H.Rad(name)
    f = R.f
    zopf = R.figur == "frau1"
    g = H.Glb(os.path.join(roh, name + "_roh.glb"))
    w = Schreiber()
    j = g.j
    nodes = [dict(n) for n in j["nodes"]]
    idx = {n["name"]: i for i, n in enumerate(nodes)}
    mats = [{"name": m["name"], "doubleSided": m.get("doubleSided", False)} for m in j["materials"]]
    meshes = []
    for m in j["meshes"]:
        meshes.append({"name": m["name"], "primitives": [{"attributes": {k: w.kopie(g, a, 34962) for k, a in p["attributes"].items()}, "indices": w.kopie(g, p["indices"], 34963),
                                                          "material": p["material"]} for p in m["primitives"]]})
    ped = {}
    for m, extra in (("Ped", {}), ("PedHair", {"alphaMode": "MASK"})):
        ped[m] = len(mats)
        mats.append({"name": m, "doubleSided": True, **extra})
    root = nodes[idx["Bike"]]
    # Figur: Knochen in Ruhe schon in Fahrhaltung, damit das Modell auch ohne Bewegung richtig sitzt
    ruhe, _ = R.pose(90.0)
    rot, hips = R.lokal(ruhe)
    n0 = len(nodes)
    knochen = {n: n0 + k for k, n in enumerate(f.names)}
    fig = f.g.j
    for n in f.names:
        alt = fig["nodes"][f.joints[f.names.index(n)]]
        q = {"name": n, "rotation": list(rot[n]), "translation": list(hips) if n == "Hips" else alt.get("translation", [0, 0, 0])}
        kids = [knochen[c] for c in f.names if f.parent[c] == n]
        if n == "Head" and "Helm" in idx:
            kids.append(idx["Helm"])
            root["children"].remove(idx["Helm"])
        if kids:
            q["children"] = kids
        nodes.append(q)
    skin = {"inverseBindMatrices": w.acc(f.g.raw(fig["skins"][0]["inverseBindMatrices"]), 5126, "MAT4", len(f.names)), "joints": [knochen[n] for n in f.names], "skeleton": knochen["Hips"]}
    arm = {"name": "Armature", "children": [knochen["Hips"]], "extras": next(n for n in fig["nodes"] if n.get("name") == "Armature")["extras"]}
    stufen = [m["name"] for m in fig["meshes"]]
    fern = None
    for k, nm in enumerate(stufen):
        prims = []
        for mat, V, I in f.mesh(k):
            V = H.greifen(f, V)
            if R.helm:
                V = H.unter_helm(f, V, zopf)
            prims.append((mat, V, I))
        meshes.append({"name": nm, "primitives": [w.netz(V, I, ped[mat], f.names) for mat, V, I in prims]})
        nodes.append({"name": nm, "mesh": len(meshes) - 1, "skin": 0})
        arm["children"].append(len(nodes) - 1)
        fern = prims
    # Fernmodell der Person: gröbste Stufe, in der Fahrhaltung erstarrt. Eigenes Netz, weil sich die Farben der Figur und die
    # Werte der Fahrzeugshader die Plätze der Instanz-Uniforms teilen
    pr = []
    for mat, V, I in fern:
        Q = H.verformt(f, ruhe, V)
        pr.append(w.netz([(p, n, v[2], v[3]) for (p, n), v in zip(Q, V)], I, ped[mat]))
    meshes.append({"name": "Far_Rider", "primitives": pr})
    nodes.append({"name": "Far_Rider", "mesh": len(meshes) - 1})
    root["children"].append(len(nodes) - 1)
    nodes.append(arm)
    root["children"].append(len(nodes) - 1)
    # Bewegungen
    anims = []
    kurbel = {"Crank": idx["Crank"], "Pedal_L": idx["Pedal_L"], "Pedal_R": idx["Pedal_R"]}
    for nm, (T, B) in bilder(R).items():
        ch, sa = [], []
        ti = w.floats(T, "SCALAR", grenzen=True)

        def spur(knoten, art, werte):
            sa.append({"input": ti, "output": w.floats(werte, "VEC4" if art == "rotation" else "VEC3"), "interpolation": "LINEAR"})
            ch.append({"sampler": len(sa) - 1, "target": {"node": knoten, "path": art}})
        lok = [R.lokal(b[0]) for b in B]
        for n in f.names:
            spur(knochen[n], "rotation", stetig([l[0][n] for l in lok]))
        spur(knochen["Hips"], "translation", [l[1] for l in lok])
        # Kurbel dreht vorwärts um -X, die Pedale halten dagegen die Neigung des Fußes
        spur(kurbel["Crank"], "rotation", stetig([quat(rx(-b[1])) for b in B]))
        for sd, c in (("L", 2), ("R", 3)):
            spur(kurbel["Pedal_" + sd], "rotation", stetig([quat(rx(b[1] - b[c])) for b in B]))
        anims.append({"name": nm, "channels": ch, "samplers": sa})
    nodes[idx["Crank"]]["rotation"] = list(quat(rx(-90.0)))
    for sd in "LR":
        nodes[idx["Pedal_" + sd]]["rotation"] = list(quat(rx(90.0 - R.neigung(90.0, sd))))
    root["extras"] = {"figur": R.figur, "wheel_radius": R.r, "wheelbase": R.wb, "development": round(R.development, 4), "steer_origin": list(R.lenk0), "steer_axis": list(R.achse),
                      "stand_foot": "L"}
    os.makedirs(ziel, exist_ok=True)
    path = os.path.join(ziel, name + ".glb")
    n = w.schreiben(path, {"scene": 0, "scenes": [{"name": "Scene", "nodes": [idx["Bike"]]}], "nodes": nodes, "meshes": meshes, "skins": [skin], "materials": mats, "animations": anims})
    pruefen(R)
    man = os.path.join(ziel, "MANIFEST.json")
    d = json.load(open(man, encoding="utf-8")) if os.path.exists(man) else {}
    e = json.load(open(os.path.join(roh, name + ".json"), encoding="utf-8")) if os.path.exists(os.path.join(roh, name + ".json")) else {}
    d[name + ".glb"] = {**e, "size_bytes": n, "animations": {"Ride": RIDE_T, "Coast": COAST_T, "Stand": STAND_T}}
    json.dump(d, open(man, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("[rad] %s: %d kB" % (path, n // 1024))


def pruefen(R):
    """Sitzt die Figur auf dem Sattel, stehen die Sohlen auf den Pedalen und auf dem Boden? Maße in mm, über die ganze Umdrehung"""
    f = R.f
    V = [v for m, vs, _ in f.mesh() if m == "Ped" for v in vs]
    Vg = H.greifen(f, V)
    s = R.sattel
    sitz, sohle, griff = [], [], []
    for psi in range(0, 360, 45):
        w, _ = R.pose(psi, math.sin(math.radians(psi)))
        Q = [p for p, _ in H.verformt(f, w, Vg)]
        u = [p[1] for p, v in zip(Q, V) if abs(p[0]) < 0.075 and abs(p[2] - s[2]) < 0.06 and int(v[3][0] + 0.5) == 3 and v[4].get("Hips", 0) > 0.25]
        if u:
            sitz.append((min(u) - s[1]) * 1000)
        for sd in "LR":
            c = R.pedal(sd, psi)
            n = R.neigung(psi, sd)
            up = mv(rx(-n), (0.0, 1.0, 0.0))
            vor = mv(rx(-n), (0.0, 0.0, -1.0))
            d = [H.dot(sub(p, c), up) for p, v in zip(Q, V) if v[4].get("Foot_" + sd, 0) > 0.6 and abs(H.dot(sub(p, c), vor)) < 0.034]
            sohle.append((min(d) - H.PEDAL_H) * 1000)
            c = (R.griff[0] * (1 if sd == "R" else -1), R.griff[1], R.griff[2])
            ax = R.griffachse(sd)
            d = [norm(H.cross(sub(p, c), ax)) for p, v in zip(Q, V) if v[4].get("Hand_" + sd, 0) > 0.6 and abs(H.dot(sub(p, c), ax)) < 0.06]
            griff.append((min(d) - H.GRIFF_R) * 1000)
    w, _ = R.pose(60.0, stand=True)
    boden = min(p[1] for p, _ in H.verformt(f, w, V)) * 1000
    print("[rad] %s  Hose über Sattel %.0f..%.0f  Sohle über Pedal %.0f..%.0f  Hand am Griff %.0f..%.0f  Sohle im Stand %.0f mm"
          % (R.name, min(sitz or [999]), max(sitz or [999]), min(sohle), max(sohle), min(griff), max(griff), boden))


def main():
    a = sys.argv[1:]
    ziel = H.BIKES
    if "--ziel" in a:
        k = a.index("--ziel")
        ziel = a[k + 1]
        del a[k:k + 2]
    if a and a[0] == "pruefen":
        for n in a[1:] or list(H.RAEDER):
            pruefen(H.Rad(n))
        return
    roh, namen = a[0], a[1:] or list(H.RAEDER)
    for n in namen:
        zusammen(n, roh, ziel)


if __name__ == "__main__":
    main()
