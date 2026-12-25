"""Bauen ohne Blender: Verdeckung je Eckpunkt, GLB-Ausgabe und Vorschaubilder für Netze aus bruecken/kit.py.

ersatz() muss vor "import kit" laufen, es legt leere Module bpy und mathutils an. Den Strahlenrechner strahl.c übersetzt laden() beim
ersten Aufruf (cc). Ausgabe wie Kit.build und kit.export: Punkte (t, y, -s), UV und UV2 unverändert, Farbe als RGBA mit 16 Bit.
"""
import ctypes as ct
import hashlib
import json
import math
import os
import struct
import subprocess
import sys
import types

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
_L = {}


def ersatz():
    if "bpy" in sys.modules:
        return
    b, m, v = types.ModuleType("bpy"), types.ModuleType("mathutils"), types.ModuleType("mathutils.bvhtree")
    b.STUB = True
    m.Vector, v.BVHTree, m.bvhtree = list, None, v
    sys.modules.update({"bpy": b, "mathutils": m, "mathutils.bvhtree": v})


def laden(datei="strahl.c"):
    if datei not in _L:
        q = os.path.join(HIER, datei)
        ziel = os.path.join(HIER, "__pycache__", "%s_%s.dylib" % (datei[:-2], hashlib.sha1(open(q, "rb").read()).hexdigest()[:12]))
        if not os.path.exists(ziel):
            os.makedirs(os.path.dirname(ziel), exist_ok=True)
            subprocess.run(["cc", "-O3", "-ffast-math", "-shared", "-fPIC", "-o", ziel + ".neu", q, "-lm"], check=True)
            os.replace(ziel + ".neu", ziel)
        _L[datei] = ct.CDLL(ziel)
        if datei == "strahl.c":
            _L[datei].baue.restype = ct.c_void_p
    return _L[datei]


def z(a, art=np.float32):
    a = np.ascontiguousarray(a, art)
    return a, a.ctypes.data_as(ct.c_void_p)


def felder(kit_, mats=None):
    """alle Dreiecke eines Kits als Felder: p, n (3n, 3), uv, uv2 (3n, 2), c (3n, 4), m (Stoffnamen je Dreieck)"""
    o = {q: [] for q in ("p", "n", "uv", "uv2", "c")}
    m = []
    for (mat, _), b in sorted(kit_.b.items()):
        if mats is not None and mat not in mats:
            continue
        for q in o:
            o[q].append(np.asarray(b[q], np.float32))
        m += [mat] * (len(b["p"]) // 3)
    r = {q: np.concatenate(v) if v else np.zeros((0, {"uv": 2, "uv2": 2, "c": 4}.get(q, 3)), np.float32) for q, v in o.items()}
    r["m"] = np.array(m)
    return r


def verdeckung(kit_, strahlen=16, weit=5.0, ohne=(), dazu=()):
    """Kit.bake_ao ohne Blender. ohne: Stoffe, die nichts verdecken (Glas). dazu: Felder weiterer Netze, die nur verdecken"""
    L = laden()
    f = [felder(kit_)] + list(dazu)
    P = np.concatenate([x["p"][np.repeat(~np.isin(x["m"], ohne), 3)] for x in f])
    N = np.concatenate([x["n"][np.repeat(~np.isin(x["m"], ohne), 3)] for x in f])[::3]
    a, ap = z(P)
    n_, np_ = z(N)
    B = ct.c_void_p(L.baue(ap, len(P) // 3))
    for b in kit_.b.values():
        p, n = np.asarray(b["p"], np.float32), np.asarray(b["n"], np.float32)
        m = np.repeat(p.reshape(-1, 3, 3).mean(1), 3, 0)
        _, i, inv = np.unique(np.c_[np.round(p, 2), np.round(n, 1)], axis=0, return_index=True, return_inverse=True)
        (_, x), (_, y), (_, w) = q = z(p[i]), z(n[i]), z(m[i])
        aus = np.zeros(len(i), np.float32)
        L.verdeckung(B, np_, x, y, w, len(i), strahlen, ct.c_float(weit), aus.ctypes.data_as(ct.c_void_p))
        c = np.array(b["c"], np.float32)
        c[:, 0] = np.maximum(aus[inv.reshape(-1)], 0.05)
        b["c"] = c
    L.frei(B)


def schweissen(p, n, u, u2, tol):
    """UV benachbarter Dreiecke an gemeinsamen Ecken angleichen, wenn sie weniger als tol (m) auseinanderliegen; spart doppelte Ecken"""
    _, g = np.unique(np.hstack([np.round(p * 2000), np.round(n * 30)]).astype(np.int32), axis=0, return_inverse=True)
    g = g.reshape(-1)
    u, u2 = u.copy(), u2.copy()
    for a, w in ((u, tol), (u2, tol)):
        offen = np.arange(len(p))
        for _ in range(4):                                     # je Durchgang eine Gruppe um den ersten offenen Wert der Ecke
            if not len(offen):
                break
            q, erst, inv = np.unique(g[offen], return_index=True, return_inverse=True)
            kern = a[offen[erst]][inv.reshape(-1)]
            nah = np.abs(a[offen] - kern).max(1) < w
            inv = inv.reshape(-1)[nah]
            z = np.maximum(np.bincount(inv, minlength=len(q)), 1)
            m = np.stack([np.bincount(inv, a[offen[nah], j], len(q)) / z for j in range(2)], 1)
            a[offen[nah]] = m[inv]
            offen = offen[~nah]
    return u, u2


def glb(datei, netze, mats, tol=(), ohne_uv=()):
    """netze: [(Vorsilbe, Kit)]. Ein Knoten je Stoff und Abschnitt, Name wie in Kit.build. ohne_uv: Stoffe, die im Raum gemustert werden"""
    g = {"asset": {"version": "2.0", "generator": "map44"}, "extensionsUsed": ["KHR_mesh_quantization"], "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "materials": [], "accessors": [], "bufferViews": [], "buffers": [{}]}
    puffer, stoffe = bytearray(), {}

    def akz(a, typ, art, ziel, schritt=0, **mehr):
        puffer.extend(b"\0" * (-len(puffer) % 4))
        g["bufferViews"].append({"buffer": 0, "byteOffset": len(puffer), "byteLength": a.nbytes, "target": ziel, **({"byteStride": schritt} if schritt else {})})
        puffer.extend(a.tobytes())
        g["accessors"].append({"bufferView": len(g["bufferViews"]) - 1, "componentType": art, "count": len(a), "type": typ, **mehr})
        return len(g["accessors"]) - 1

    zahl = {}
    for vor, k in netze:
        for (m, ci), b in sorted(k.b.items()):
            p, n, u, u2, c = (np.asarray(b[q], np.float32) for q in ("p", "n", "uv", "uv2", "c"))
            if not len(p):
                continue
            w = dict(tol).get(vor.split("_")[-2] if "_" in vor else "", 0.0) * (1 if "stein" in m or "platten" in m else 12)     # nur Stein und Platten tragen ein Fugenbild
            if m in ohne_uv:
                u, u2 = u * 0, u2 * 0
            elif w:
                u, u2 = schweissen(p, n, u, u2, w)
            p, n = p[:, [1, 2, 0]] * (1, 1, -1), n[:, [1, 2, 0]] * (1, 1, -1)
            key = np.hstack([np.round(p * 4000), np.round(n * (30 if w else 200)), np.round(u * 1000), np.round(u2 * 100), np.round(c * 255)]).astype(np.int32)
            _, i, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
            t = inv.reshape(-1, 3)
            t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
            if not len(t):
                continue
            # Ecken in der Reihenfolge ihres Auftretens, sonst springt der Zugriff im Puffer
            _, erst, um = np.unique(t.ravel(), return_index=True, return_inverse=True)
            ord_ = np.argsort(erst)
            rang = np.empty_like(ord_)
            rang[ord_] = np.arange(len(ord_))
            i = i[np.unique(t.ravel())[ord_]]
            t = rang[um.reshape(-1)]
            if m not in stoffe:
                h, rau, met = mats.get(m, ("#999999", .6, 0.0))[:3]
                stoffe[m] = len(g["materials"])
                g["materials"].append({"name": m, "pbrMetallicRoughness": {"baseColorFactor": [*linear(h), 1.0], "metallicFactor": met, "roughnessFactor": rau}})
            name = "%s%s_%+03d" % (vor, m, ci)
            kurz = len(i) < 65535
            prim = {"attributes": {"POSITION": akz(p[i].astype("<f4"), "VEC3", 5126, 34962, min=p[i].min(0).tolist(), max=p[i].max(0).tolist()), "NORMAL": akz(np.c_[np.round(n[i] * 127), np.zeros(len(i))].astype("i1"), "VEC3", 5120, 34962, schritt=4, normalized=True),
                                   **({} if m in ohne_uv else {"TEXCOORD_0": akz(u[i].astype("<f4"), "VEC2", 5126, 34962), "TEXCOORD_1": akz(u2[i].astype("<f4"), "VEC2", 5126, 34962)}),
                                   "COLOR_0": akz(np.clip(np.round(c[i] * 255), 0, 255).astype("u1"), "VEC4", 5121, 34962, normalized=True)},
                    "indices": akz(t.astype("<u2" if kurz else "<u4").reshape(-1, 1), "SCALAR", 5123 if kurz else 5125, 34963), "material": stoffe[m]}
            g["meshes"].append({"name": name, "primitives": [prim]})
            g["nodes"].append({"name": name, "mesh": len(g["meshes"]) - 1})
            g["scenes"][0]["nodes"].append(len(g["nodes"]) - 1)
            zahl[vor] = zahl.get(vor, 0) + len(t) // 3
    puffer.extend(b"\0" * (-len(puffer) % 4))
    g["buffers"][0]["byteLength"] = len(puffer)
    j = json.dumps(g, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    with open(datei, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(puffer)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(puffer), 0x004E4942) + bytes(puffer))
    print("%s %.2f MB, Dreiecke %s" % (os.path.basename(datei), (28 + len(j) + len(puffer)) / 1e6, zahl))


def linear(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]


# --------------------------------------------------------------------------------------------------------- Vorschau
def stellen(f, plaetze):
    """Einzelteil an Plätze [s, t, y, Grad, Länge, Anstieg] kopieren; Drehung von s nach t, Länge und Anstieg (m auf 2,68 m) längs +x"""
    o = {q: [] for q in f}
    for s, t, y, grad, l, h in plaetze:
        w = math.radians(grad)
        R = np.array([[math.cos(w), math.sin(w), 0], [-math.sin(w), math.cos(w), 0], [0, 0, 1]], np.float32)
        p = f["p"]
        if l != 1.0 or h:
            p = p * np.array([l, 1, 1], np.float32)
            p[:, 2] += p[:, 0] * h / (2.68 * l)
        for q in f:
            o[q].append(p @ R + np.array([s, t, y], np.float32) if q == "p" else (f[q] @ R if q == "n" else f[q]))
    return {q: np.concatenate(v) for q, v in o.items()}


def ebene(mat, s0, s1, t0, t1, y):
    p = np.array([(s0, t0, y), (s0, t1, y), (s1, t1, y), (s0, t0, y), (s1, t1, y), (s1, t0, y)], np.float32)
    return {"p": p, "n": np.tile(np.array([0, 0, 1], np.float32), (6, 1)), "uv": p[:, :2], "uv2": np.full((6, 2), 9, np.float32), "c": np.tile(np.array([1, 0, 1, 0], np.float32), (6, 1)), "m": np.array([mat] * 2)}


class Szene:
    ART = {"stein": 1, "wasser": 2, "boden": 3}

    def __init__(self, teile, mats, hoehen=(.95, .66, .48, .6, 1.35, .95, .6)):
        f = {q: np.concatenate([t[q] for t in teile]) for q in teile[0]}
        self.L = laden()
        namen, ma = np.unique(f["m"], return_inverse=True)
        St = []
        for n in namen:
            h, rau, met, *mehr = mats.get(n, ("#999999", .6, 0.0))
            St.append([*linear(h), rau, met, self.ART.get(mehr[0] if mehr else "", 0), mehr[1] if len(mehr) > 1 else 0, 0])
        klar = np.isin(f["m"], [n for n in namen if n.startswith("laternenglas")]).astype(np.uint8)
        self.halt = [z(f["n"]), z(f["uv"]), z(f["uv2"]), z(f["c"]), z(ma, np.int32), z(St), z(klar, np.uint8)]
        self.H = z(np.array(hoehen))
        self.B = ct.c_void_p(self.L.baue(z(f["p"])[1], len(ma)))
        self.n = len(ma)

    def bild(self, kam, proben=6, faktor=1.0):
        """Kamera: "p" [s, t, y, Gier, Nick, Roll, f] oder "from", "to", "fov"; "sun" [Azimut, Höhe] im Modellsystem (0 = längs, 90 = Ost)"""
        b, h = (int(v * faktor) for v in kam.get("size", [1280, 800]))
        if "p" in kam:
            s, t, y, g, n, r, f = kam["p"]
            o, d = np.array([s, t, y]), np.array([math.cos(g) * math.cos(n), math.sin(g) * math.cos(n), math.sin(n)])
            f *= faktor
        else:
            o = np.array(kam["from"], float)
            d = np.array(kam["to"], float) - o
            d /= np.linalg.norm(d)
            r, f = 0.0, b / 2 / math.tan(math.radians(kam.get("fov", 50)) / 2)
        re = np.array([-d[1], d[0], 0])
        re /= np.linalg.norm(re)
        # s nach vorn, t nach rechts, y nach oben: rechts x vorn zeigt in diesem linkshändigen System nach oben
        up = np.array([-d[2] * re[1], d[2] * re[0], re[1] * d[0] - re[0] * d[1]])
        up = up if up[2] > 0 else -up
        rr, uu = re * math.cos(r) + up * math.sin(r), up * math.cos(r) - re * math.sin(r)
        a, e = (math.radians(v) for v in kam.get("sun", [150, 42]))
        aus = np.zeros((h, b, 3), np.float32)
        self.L.bild(self.B, *(x[1] for x in self.halt), z(np.r_[o, d, rr, uu])[1], ct.c_float(f), b, h, z(np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]))[1],
                    ct.c_float(kam.get("himmel", .9)), proben, self.H[1], aus.ctypes.data_as(ct.c_void_p))
        x = np.maximum(aus * kam.get("licht", .72), 0)
        x = np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1)
        return np.round(np.where(x <= .0031308, 12.92 * x, 1.055 * x ** (1 / 2.4) - .055) * 255).astype(np.uint8)
