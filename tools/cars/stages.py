#!/usr/bin/env python3
"""Einfache Stufen der Pkw für geparkte Autos und fernen Verkehr. Reines Python 3, ohne Blender und ohne Zusatzpakete.

  python3 tools/cars/stages.py teil <modell> …     rechnet einzelne Modelle in den Zwischenspeicher (je einige Sekunden)
  python3 tools/cars/stages.py schreiben           fügt alle Modelle zu stages.glb und zwei Atlasbildern zusammen
  python3 tools/cars/stages.py bild <ziel.png> <modell> …   Vergleich Fernmodell / Mittelstufe in Seitenansicht

Quelle ist der Knoten „Far“ jedes Modells (tools/blender/cars_build.py). Daraus entstehen:
  Mid_<modell>    rund 4400 Dreiecke, eine Fläche. Ausgedünnt durch Zusammenziehen von Kanten nach Fehlerquadriken. Jede Ecke
                  bleibt eine Ecke des Ausgangsnetzes und behält dessen Normale, deshalb laufen Spiegelungen unverändert ruhig.
  Hull_<modell>   Hülle aus 15 Querschnitten, unter 300 Dreiecke, dazu eine Bodenplatte für den dunklen Fleck unter dem Wagen.
                  Alle Modelle haben dieselbe Eckenzahl und dieselben Dreiecke: Ein einziges MultiMesh zeichnet alle Modelle,
                  die Lage der Ecken holt der Shader je Instanz aus einer Datentextur (car_stages.gd).
  Shade_<modell>  Schattenkörper, unter 100 Dreiecke, ebenfalls für alle gleich aufgebaut, etwas kleiner als der Wagen.
  stages_color.png    Atlas der vier Ansichten: Farbe der Teile ohne Lack, Alpha = Lackanteil
  stages_surface.png  Normale in der Bildebene (Rot, Grün), Glanz (Blau), Alpha 0 = Lücke, 0,5 = Wagen, 1 = Leuchte
"""
import heapq
import json
import math
import os
import pickle
import struct
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
CARS = os.path.abspath(os.path.join(HERE, "..", "..", "godot", "assets", "models", "cars"))
OUT = os.path.join(CARS, "stages")
TMP = os.environ.get("STAGES_TMP", os.path.join(tempfile.gettempdir(), "stages"))
# Reihenfolge = Zeile in der Datentextur und Feld im Atlas, gleich wie CarStages.ORDER. Zahl = halbe Breite ohne Spiegel
MODELS = [("kompakt_modern", 0.905), ("kleinwagen_modern", 0.89), ("suv_kompakt", 0.935), ("kombi_nord", 0.955), ("limousine_ober", 0.955),
          ("suv_gross", 0.99), ("elektro_limo", 0.935), ("transporter_modern", 0.98), ("taxi_limousine", 0.955)]
MID_TRIS = 4400
# Kennzahl je Fläche (UV.x): 0 Lack, 1 + Teil (CarDetail), 40 + Glasart, 60 + Leuchtenart
DETAIL, GLASS, LAMP = 1, 40, 60
DROP = {DETAIL + k for k in (5, 6, 14, 15, 20, 21, 22, 23)}        # Innenraum: hinter dunklen Scheiben unsichtbar
PLATE = DETAIL + 3
ALB = [(.022, .022, .023), (.008, .008, .009), (.62, .62, .63), (.72, .72, .69), (.02, .06, .30), (.030, .030, .032), (.036, .035, .036),
       (.50, .51, .53), (.34, .33, .32), (.018, .018, .018), (.012, .012, .012), (.80, .80, .80), (.24, .010, .010), (.42, .43, .44),
       (.26, .25, .235), (.72, .74, .76), (.16, .16, .17), (.010, .010, .011), (.035, .036, .040), (.45, .44, .43)]
ROUGH = [.52, .06, .09, .42, .42, .72, .86, .24, .30, .82, .94, .10, .16, .34, .92, .03, .50, .30, .20, .22]
LAMP_ALB = [(.16, .17, .18), (.34, .30, .25), (.17, .010, .009), (.17, .010, .009), (.45, .46, .47), (.45, .45, .45), (.55, .38, .03)]
# Atlas: 48 Bildpunkte je Meter. Feld je Modell 256 x 288: Seite (z waagerecht), darunter Draufsicht, darunter Bug und Heck
PPM, SS = 48, 2
ZR, XR, YR = 256 / PPM, 96 / PPM, 96 / PPM
COLS, FW, FH, AW, AH = 4, 256, 288, 1024, 1024
STATIONS, RING = 15, 5


# ---------------------------------------------------------------------------------------------- GLB lesen und schreiben
def read_far(name):
    """Fernmodell als Flächenliste: P (verschweißte Lagen), F [(a, b, c, Kennzahl)], W je Ecke {Kennzahl: [(Normale, u, v, Verdeckung)]}"""
    b = open(os.path.join(CARS, name + ".glb"), "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    o = 20 + n + 8

    def acc(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        c = {5126: "f", 5125: "I", 5123: "H", 5121: "B"}[a["componentType"]]
        q = struct.unpack_from("<%d%s" % (a["count"] * k, c), b, o + v.get("byteOffset", 0) + a.get("byteOffset", 0))
        return q if k == 1 else [q[i:i + k] for i in range(0, len(q), k)]
    nd = next(x for x in j["nodes"] if x["name"] == "Far")
    P, F, W, idx = [], [], [], {}
    for p in j["meshes"][nd["mesh"]]["primitives"]:
        m = j["materials"][p["material"]]["name"]
        base = {"CarPaint": 0, "CarDetail": DETAIL, "Glass": GLASS, "LampEmit": LAMP}[m]
        A = p["attributes"]
        pos, nrm, uv, sh, I = acc(A["POSITION"]), acc(A["NORMAL"]), acc(A["TEXCOORD_0"]), acc(A["TEXCOORD_1"]), acc(p["indices"])
        for t in range(0, len(I), 3):
            u0 = 0 if base == 0 else uv[I[t]][0]
            code = base + int(math.floor(u0 + 0.01))
            if code in DROP:
                continue
            f = []
            for i in I[t:t + 3]:
                k = tuple(int(round(c * 10000)) for c in pos[i])
                v = idx.get(k)
                if v is None:
                    v = idx[k] = len(P)
                    P.append(tuple(pos[i]))
                    W.append({})
                l = W[v].setdefault(code, [])
                w = (tuple(nrm[i]), base + (0.0 if base == 0 else uv[i][0]), uv[i][1], sh[i][0])
                if w not in l:
                    l.append(w)
                f.append(v)
            if f[0] != f[1] and f[1] != f[2] and f[0] != f[2]:
                F.append((f[0], f[1], f[2], code))
    return P, F, W


def write_glb(path, meshes):
    """meshes: [(Name, {Attribut: [Tupel]}, Indizes)]. Ein gemeinsames Material, das Spiel setzt eigene."""
    bufs, views, accs, ms, nodes = [], [], [], [], []
    off = 0

    def push(raw, target):
        nonlocal off
        raw += b"\0" * (-len(raw) % 4)
        views.append({"buffer": 0, "byteOffset": off, "byteLength": len(raw), "target": target})
        bufs.append(raw)
        off += len(raw)
        return len(views) - 1
    for name, at, I in meshes:
        attr = {}
        for k, l in at.items():
            w = len(l[0])
            a = {"bufferView": push(struct.pack("<%df" % (w * len(l)), *[c for q in l for c in q]), 34962), "componentType": 5126,
                 "count": len(l), "type": "VEC%d" % w}
            if k == "POSITION":
                a["min"] = [min(q[c] for q in l) for c in range(3)]
                a["max"] = [max(q[c] for q in l) for c in range(3)]
            accs.append(a)
            attr[k] = len(accs) - 1
        accs.append({"bufferView": push(struct.pack("<%dH" % len(I), *I), 34963), "componentType": 5123, "count": len(I), "type": "SCALAR"})
        ms.append({"name": name, "primitives": [{"attributes": attr, "indices": len(accs) - 1, "material": 0}]})
        nodes.append({"name": name, "mesh": len(ms) - 1})
    j = {"asset": {"version": "2.0", "generator": "tools/cars/stages.py"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes,
         "meshes": ms, "materials": [{"name": "CarStage"}], "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": off}]}
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    with open(path, "wb") as fh:
        fh.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + off) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", off, 0x004E4942))
        for r in bufs:
            fh.write(r)


def write_png(path, w, h, rgba):
    rows = b"".join(b"\0" + bytes(rgba[y * w * 4:(y + 1) * w * 4]) for y in range(h))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


# ---------------------------------------------------------------------------------------------- Vektoren
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def unit(a):
    l = math.sqrt(dot(a, a))
    return (a[0] / l, a[1] / l, a[2] / l) if l > 1e-12 else (0.0, 1.0, 0.0)
def lin2s(c): return 12.92 * c if c < 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


# ---------------------------------------------------------------------------------------------- Ausdünnen
def decimate(P, F, W, target):
    F = [list(f) for f in F]
    alive = [True] * len(F)
    VF = [set() for _ in P]
    for i, f in enumerate(F):
        for v in f[:3]:
            VF[v].add(i)
    Q = [[0.0] * 10 for _ in P]

    def plane(v, n, d, w):
        q = Q[v]
        a, b, c = n
        for k, x in enumerate((a * a, a * b, a * c, a * d, b * b, b * c, b * d, c * c, c * d, d * d)):
            q[k] += w * x
    edges = {}
    for f in F:
        a, b, c, code = f
        n = cross(sub(P[b], P[a]), sub(P[c], P[a]))
        ar = math.sqrt(dot(n, n)) * 0.5
        n = unit(n)
        # Leuchten, Lack und Glas prägen das Bild, Unterboden und Radhäuser kaum
        w = ar * (3.0 if code >= LAMP else 1.0 if code == 0 or code >= GLASS else 0.12 if code == DETAIL + 10 else 0.6)
        for v in (a, b, c):
            plane(v, n, -dot(n, P[a]), w)
        for u, v in ((a, b), (b, c), (c, a)):
            edges.setdefault((min(u, v), max(u, v)), []).append((n, code))
    border = set()
    for (u, v), l in edges.items():
        if len(l) != 2 or l[0][1] != l[1][1]:
            e = sub(P[v], P[u])
            ln = math.sqrt(dot(e, e))
            for n, code in l:                                    # Ränder und Farbgrenzen: senkrechte Ebene durch die Kante
                m = unit(cross(e, n))
                w = ln * ln * (1.2 if len(l) == 1 else 0.7)
                plane(u, m, -dot(m, P[u]), w)
                plane(v, m, -dot(m, P[u]), w)
            if len(l) == 1:
                border.update((u, v))
    open_e = {k for k, l in edges.items() if len(l) == 1}
    lock = {v for v in range(len(P)) if PLATE in W[v]}
    ver = [0] * len(P)

    def cost(u, v):
        q, r = Q[u], Q[v]
        x, y, z = P[v]
        s = [q[k] + r[k] for k in range(10)]
        e = s[0] * x * x + 2 * s[1] * x * y + 2 * s[2] * x * z + 2 * s[3] * x + s[4] * y * y + 2 * s[5] * y * z + 2 * s[6] * y + s[7] * z * z + 2 * s[8] * z + s[9]
        d = sub(P[u], P[v])
        l2 = dot(d, d)
        # Normalen müssen zueinander passen, sonst wandert die Spiegelung
        t = 0.0
        a = 0.0
        for c, l in W[u].items():
            if c in W[v]:
                t = max(t, 1.0 - max(dot(l[0][0], w[0]) for w in W[v][c]))
                if c == 0:                                       # Türfugen sind nur 4 mm breit, aber dunkel und weithin sichtbar
                    a = max(a, abs(max(w[3] for w in l) - max(w[3] for w in W[v][c])), abs(min(w[3] for w in l) - min(w[3] for w in W[v][c])))
        # Fugenstreifen liegen lose auf dem Blech: über die kurze Stirnkante fielen sie zur Linie zusammen
        s = 2e-5 if l2 < 6.4e-5 and u in border and v in border and (DETAIL in W[u] or DETAIL + 1 in W[u]) else 0.0
        return max(e, 0.0) + l2 * l2 * 2e-4 + l2 * t * t * 0.02 + max(a - 0.12, 0.0) * 8e-6 + s

    def nb(u):
        s = set()
        for f in VF[u]:
            s.update(F[f][:3])
        s.discard(u)
        return s
    heap = []

    def push(u):
        if u in lock:
            return
        best = None
        for v in nb(u):
            if u in border and (min(u, v), max(u, v)) not in open_e:
                continue
            c = cost(u, v)
            if best is None or c < best[0]:
                best = (c, v)
        if best:
            heapq.heappush(heap, (best[0], ver[u], u, best[1]))

    def ok(u, v):
        for f in VF[u]:
            t = F[f]
            if v in t[:3]:
                continue
            a, b, c = (P[i] for i in t[:3])
            n0 = unit(cross(sub(b, a), sub(c, a)))
            a, b, c = (P[v if i == u else i] for i in t[:3])
            n1 = cross(sub(b, a), sub(c, a))
            if dot(n1, n1) < 1e-13 or dot(n0, unit(n1)) < 0.5:
                return False
        return len(nb(u) & nb(v)) <= 2
    for u in range(len(P)):
        push(u)
    left = len(F)
    last = 0.0
    while left > target and heap:
        c, vr, u, v = heapq.heappop(heap)
        if vr != ver[u] or not VF[u] or not VF[v]:
            continue
        if not ok(u, v):
            # nächstbesten Nachbarn suchen
            l = sorted((cost(u, x), x) for x in nb(u) if not (u in border and (min(u, x), max(u, x)) not in open_e))
            l = [q for q in l if q[1] != v and q[0] > c and ok(u, q[1])]
            ver[u] += 1
            if l:
                heapq.heappush(heap, (l[0][0], ver[u], u, l[0][1]))
            continue
        last = c
        ring = nb(u)
        for f in list(VF[u]):
            t = F[f]
            if v in t[:3]:
                alive[f] = False
                left -= 1
                for x in t[:3]:
                    VF[x].discard(f)
            else:
                for k in range(3):
                    if t[k] == u:
                        t[k] = v
                VF[v].add(f)
        VF[u] = set()
        for k in range(10):
            Q[v][k] += Q[u][k]
        for code, l in W[u].items():
            W[v].setdefault(code, l)
        for x in ring:
            e = (min(u, x), max(u, x))
            if e in open_e:
                open_e.discard(e)
                if x != v:
                    open_e.add((min(v, x), max(v, x)))
        for x in ring | {v}:
            if VF[x]:
                ver[x] += 1
                push(x)
    return [tuple(f) for i, f in enumerate(F) if alive[i]], last


def corners(P, F, W):
    """Ecken mit Merkmalen: je Dreiecksecke das Merkmal des Ausgangsnetzes, dessen Normale am besten zur Fläche passt"""
    out, idx, I = [], {}, []
    for a, b, c, code in F:
        fn = unit(cross(sub(P[b], P[a]), sub(P[c], P[a])))
        for v in (a, b, c):
            w = max(W[v].get(code) or next(iter(W[v].values())), key=lambda q: dot(q[0], fn))
            n = w[0] if dot(w[0], fn) > 0.2 else fn
            k = (v, tuple(round(x, 2) for x in n), round(w[1], 3), round(w[2], 2))
            i = idx.get(k)
            if i is None:
                i = idx[k] = len(out)
                out.append((P[v], n, (w[1] if int(w[1] + 0.01) == code else float(code), w[2]), (w[3], 0.0)))
            I.append(i)
    return out, I


# ---------------------------------------------------------------------------------------------- Ansichten rastern
def views():
    """Ansicht: (Breite, Höhe, Projektion -> (u, v, Tiefe) in Metern, Blickrichtung nach außen)"""
    return {"side": (ZR, YR, lambda p: (p[2] + ZR / 2, p[1], p[0]), (1, 0, 0)),
            "top": (ZR, XR, lambda p: (p[2] + ZR / 2, p[0] + XR / 2, p[1]), (0, 1, 0)),
            "front": (XR, YR, lambda p: (p[0] + XR / 2, p[1], -p[2]), (0, 0, -1)),
            "rear": (XR, YR, lambda p: (p[0] + XR / 2, p[1], p[2]), (0, 0, 1))}


def raster(view, C, I, ppm, clip=None):
    """Größte Tiefe je Bildpunkt: Tiefe, Dreieck, Gewichte. clip: Punkte weiter außen (Spiegel) weglassen"""
    w, h, pr, out = view
    W, H = int(round(w * ppm)), int(round(h * ppm))
    Z, T, B = [-1e9] * (W * H), [-1] * (W * H), [None] * (W * H)
    q = [pr(c[0]) for c in C]
    for t in range(0, len(I), 3):
        a, b, c = q[I[t]], q[I[t + 1]], q[I[t + 2]]
        p0, p1, p2 = C[I[t]][0], C[I[t + 1]][0], C[I[t + 2]][0]
        if dot(cross(sub(p1, p0), sub(p2, p0)), out) <= 0:
            continue
        ax, ay, bx, by, cx, cy = a[0] * ppm, a[1] * ppm, b[0] * ppm, b[1] * ppm, c[0] * ppm, c[1] * ppm
        d = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(d) < 1e-9:
            continue
        x0, x1 = max(0, int(math.ceil(min(ax, bx, cx) - 0.5))), min(W - 1, int(math.floor(max(ax, bx, cx) - 0.5)))
        y0, y1 = max(0, int(math.ceil(min(ay, by, cy) - 0.5))), min(H - 1, int(math.floor(max(ay, by, cy) - 0.5)))
        for y in range(y0, y1 + 1):
            py = y + 0.5 - ay
            for x in range(x0, x1 + 1):
                px = x + 0.5 - ax
                s = (px * (cy - ay) - (cx - ax) * py) / d
                r = ((bx - ax) * py - px * (by - ay)) / d
                if s < -1e-6 or r < -1e-6 or s + r > 1.000001:
                    continue
                z = a[2] + s * (b[2] - a[2]) + r * (c[2] - a[2])
                k = y * W + x
                if z > Z[k] and (clip is None or z < clip):
                    Z[k], T[k], B[k] = z, t, (s, r)
    return W, H, Z, T, B


def look(code):
    """(Farbe ohne Lack, Lackanteil, Glanz, Leuchte)"""
    if code == 0:
        return (0, 0, 0), 1.0, 0.95, 0.0
    if code >= LAMP:
        return LAMP_ALB[min(code - LAMP, 6)], 0.0, 0.9, 1.0
    if code >= GLASS:
        return (.020, .022, .024), 0.0, 1.0, 0.0
    return ALB[code - DETAIL], 0.0, 1.0 - ROUGH[code - DETAIL], 0.0


def shade(name, C, I, R):
    """Atlasfelder einer Ansicht, von SS-facher Auflösung heruntergerechnet: je Bildpunkt acht Werte 0..1 oder None"""
    W, H, Z, T, B = R
    w, h = W // SS, H // SS
    out = [None] * (w * h)
    ax = {"side": (2, 1), "top": (0, 2), "front": (0, 1), "rear": (0, 1)}[name]
    for y in range(h):
        for x in range(w):
            s = [0.0] * 8
            n = 0
            for dy in range(SS):
                for dx in range(SS):
                    k = (y * SS + dy) * W + x * SS + dx
                    t = T[k]
                    if t < 0:
                        continue
                    n += 1
                    c0, c1, c2 = C[I[t]], C[I[t + 1]], C[I[t + 2]]
                    b1, b2 = B[k]
                    b0 = 1 - b1 - b2
                    col, pk, gl, la = look(int(c0[2][0] + 0.01))
                    ao = c0[3][0] * b0 + c1[3][0] * b1 + c2[3][0] * b2
                    ao = 0.35 + 0.65 * ao
                    nx = c0[1][ax[0]] * b0 + c1[1][ax[0]] * b1 + c2[1][ax[0]] * b2
                    ny = c0[1][ax[1]] * b0 + c1[1][ax[1]] * b1 + c2[1][ax[1]] * b2
                    for q, v in enumerate((col[0] * ao, col[1] * ao, col[2] * ao, pk * ao, nx, ny, gl, la)):
                        s[q] += v
            if n:
                out[y * w + x] = [v / n for v in s] + [n / (SS * SS)]
    return w, h, out


def dilate(w, h, px, keep):
    """Leere Bildpunkte mit den Nachbarwerten füllen. keep(x, y): hier bleibt die Lücke erhalten (Boden zwischen den Rädern)"""
    gap = [p is None and keep(i % w, i // w) for i, p in enumerate(px)]
    todo = [i for i, p in enumerate(px) if p is None]
    while todo:
        new = {}
        for i in todo:
            x, y = i % w, i // w
            l = [px[j] for j in (i - 1 if x else -1, i + 1 if x < w - 1 else -1, i - w, i + w if y < h - 1 else -1) if j >= 0 and px[j] is not None]
            if l:
                new[i] = [sum(q[k] for q in l) / len(l) for k in range(9)]
        if not new:
            break
        for i, v in new.items():
            px[i] = v
        todo = [i for i in todo if i not in new]
    return gap


# ---------------------------------------------------------------------------------------------- Hülle und Schattenkörper
def hull(name, half, C, I, V):
    side, top = V["side"], V["top"]
    ppm = PPM * SS
    zs = [c[0][2] for c in C]
    z0, z1 = min(zs), max(zs)

    def col(z): return min(max(int((z + ZR / 2) * ppm), 0), side[0] - 1)

    def ytop(z):
        """Höhe der Mittelachse, ohne Antenne und Dachreling: Median über 0,6 m Breite"""
        l = sorted(top[2][int((x + XR / 2) * ppm) * top[0] + col(z)] for x in [i * 0.05 for i in range(-6, 7)])
        l = [q for q in l if q > 0]
        return l[len(l) // 2] if l else 0.5

    def xtop(z, y):
        """halbe Breite des Dachs bzw. der Haube: soweit die Fläche höchstens 6 cm unter der Mitte liegt"""
        r = 0.3
        for i in range(30, 100):
            x = i * 0.01
            if top[2][min(int((x + XR / 2) * ppm), top[1] - 1) * top[0] + col(z)] > y - 0.06:
                r = x
        return min(r, half - 0.06)

    def xside(z, y, reach=2):
        c = col(z)
        r = min(max(int(y * ppm), 0), side[1] - 1)
        l = [side[2][rr * side[0] + cc] for rr in range(max(r - 2, 0), min(r + 3, side[1])) for cc in range(max(c - reach, 0), min(c + reach + 1, side[0]))]
        l = [q for q in l if q > 0.05]
        return min(max(l), half) if l else 0.0
    prof = [(z0 + 0.3 + (z1 - z0 - 0.6) * i / 120, 0) for i in range(121)]
    prof = [(z, ytop(z)) for z, _ in prof]

    def pick(n):
        s = [0, 120]
        while len(s) < n:
            best = (-1, 0)
            for a, b in zip(s, s[1:]):
                for i in range(a + 3, b - 2):
                    t = (prof[i][0] - prof[a][0]) / (prof[b][0] - prof[a][0])
                    e = abs(prof[i][1] - prof[a][1] * (1 - t) - prof[b][1] * t) + 0.004 * min(i - a, b - i) / 10
                    best = max(best, (e, i))
            s = sorted(s + [best[1]])
        return [prof[i][0] for i in s]

    def ring(z, ts, ybot, inset=0.0, zz=None):
        y = ytop(z)
        r = []
        # Unten über 60 cm mitteln: Zwischen Reifen und Radlauf klafft sonst eine Delle. An den Enden zählt die Rundung im Grundriss
        reach = int(0.3 * ppm) if z0 + 0.7 < z < z1 - 0.7 else 2
        for k, t in enumerate(ts):
            h = ybot + (y - ybot) * t
            if k == len(ts) - 1:
                x = xtop(z, y)
            else:
                x = xside(z, max(h, 0.30), reach if h < 0.75 else 2)
                x = x if x > 0 else xside(z, y * 0.7)
            r.append((max(x - inset, 0.05), h - (inset if t > 0.5 else 0.0), z if zz is None else zz))
        # nach oben nie breiter werden als der breiteste Punkt darunter, sonst klappt die Fläche um
        for k in range(1, len(r)):
            r[k] = (min(r[k][0], max(q[0] for q in r[:k])), r[k][1], r[k][2])
        return r
    S = [z0 + 0.02, z0 + 0.11] + pick(STATIONS - 4) + [z1 - 0.11, z1 - 0.02]
    rings = [ring(z, (0.0, 0.34, 0.62, 0.86, 1.0), 0.0, 0.0, z0 if i == 0 else z1 if i == STATIONS - 1 else None) for i, z in enumerate(S)]
    # Zuerst der Bodenfleck: Der Shader liest seine Ecken 0 und 1 als Maß des Wagens
    X = [(half + 0.22, 0.015, z0 - 0.22), (half + 0.22, 0.015, z1 + 0.22), (-half - 0.22, 0.015, z1 + 0.22), (-half - 0.22, 0.015, z0 - 0.22)]
    A = [5] * 4
    # Ecken je Querschnitt: rechts unten..oben, links oben..unten (Ansicht Seite), dann rechts/links oben (Draufsicht)
    for r in rings:
        X += r + [(-x, y, z) for x, y, z in reversed(r)] + [r[-1], (-r[-1][0], r[-1][1], r[-1][2])]
        A += [0] * 5 + [1] * 5 + [2, 2]
    T = [(0, 2, 1), (0, 3, 2)]
    n = 12
    for i in range(STATIONS - 1):
        a, b = 4 + i * n, 4 + (i + 1) * n
        for k in (0, 1, 2, 3, 5, 6, 7, 8, 10):
            if k == 10 and i in (0, STATIONS - 2):
                # Die äußersten Streifen fallen steil ab, die Draufsicht wäre dort verzerrt: Bild von vorn bzw. hinten
                o = len(X)
                X += [X[a + 10], X[a + 11], X[b + 10], X[b + 11]]
                A += [3 if i == 0 else 4] * 4
                T += [(o, o + 1, o + 3), (o, o + 3, o + 2)]
            else:
                T += [(a + k, a + k + 1, b + k + 1), (a + k, b + k + 1, b + k)]
    for e, vw in ((0, 3), (STATIONS - 1, 4)):
        o = len(X)
        X += X[4 + e * n:4 + e * n + 10]
        A += [vw] * 10
        for k in range(1, 9):
            T.append((o, o + k + 1, o + k) if e == 0 else (o, o + k, o + k + 1))
    # Schattenkörper
    ps = [z0 + 0.05] + pick(7)[1:-1] + [z1 - 0.05]
    SX, ST = [], []
    for z in ps:
        r = ring(z, (0.0, 0.55, 1.0), 0.20, 0.03)
        SX += r + [(-x, y, q) for x, y, q in reversed(r)]
    for i in range(len(ps) - 1):
        a, b = i * 6, (i + 1) * 6
        for k in range(5):
            ST += [(a + k, a + k + 1, b + k + 1), (a + k, b + k + 1, b + k)]
    for e in (0, len(ps) - 1):
        o = e * 6
        for k in range(1, 5):
            ST.append((o, o + k + 1, o + k) if e == 0 else (o, o + k, o + k + 1))
    # Räder: je eine Scheibe längs und eine quer, zweiseitig gezeichnet
    tire = [c[0] for c in C if int(c[2][0] + 0.01) == DETAIL + 9]
    for sx in (1, -1):
        for sz in (-1, 1):
            l = [p for p in tire if p[0] * sx > 0 and p[2] * sz > 0]
            cz = (min(p[2] for p in l) + max(p[2] for p in l)) / 2
            r = max(p[1] for p in l) / 2 * 0.92
            x = max(abs(p[0]) for p in l)
            o = len(SX)
            SX += [(sx * (x - 0.03), 0.0, cz - r), (sx * (x - 0.03), 0.0, cz + r), (sx * (x - 0.03), 2 * r, cz + r * 0.7), (sx * (x - 0.03), 2 * r, cz - r * 0.7),
                   (sx * (x - 0.22), 0.0, cz), (sx * (x - 0.02), 0.0, cz), (sx * (x - 0.02), 2 * r, cz), (sx * (x - 0.22), 2 * r, cz)]
            for k in (0, 4):
                ST += [(o + k, o + k + 1, o + k + 2), (o + k, o + k + 2, o + k + 3)]
    return X, A, T, SX, ST


# ---------------------------------------------------------------------------------------------- Ablauf
def part(name, half):
    P, F, W = read_far(name)
    full, FI = corners(P, F, W)
    V = {k: raster(v, full, FI, PPM * SS, half + 0.012 if k == "side" else None) for k, v in views().items()}
    X, A, T, SX, ST = hull(name, half, full, FI, V)
    for k in ("front", "rear"):                                 # Räder und Unterboden liegen weit hinter dem Stoßfänger: Lücke lassen
        W1, H1, Z, T1, _ = V[k]
        deep = max(Z) - 0.45
        for i in range(int(0.42 * PPM * SS) * W1):
            if Z[i] < deep:
                T1[i] = -1
    atlas = {}
    for k in V:
        w, h, px = shade(k, full, FI, V[k])
        low = (lambda x, y: y < 0.42 * PPM) if k != "top" else (lambda x, y: False)
        atlas[k] = (w, h, px, dilate(w, h, px, low))
    n0 = len(F)
    M, err = decimate(P, F, W, MID_TRIS)
    C, I = corners(P, M, W)
    os.makedirs(TMP, exist_ok=True)
    pickle.dump({"mid": (C, I), "hull": (X, A, T), "shade": (SX, ST), "atlas": atlas}, open(os.path.join(TMP, name + ".pkl"), "wb"))
    print("%-20s Fernmodell %d -> Mitte %d Dreiecke, %d Ecken, letzter Fehler %.4f | Hülle %d Dreiecke %d Ecken | Schatten %d Dreiecke %d Ecken"
          % (name, n0, len(I) // 3, len(C), math.sqrt(err), len(T), len(X), len(ST), len(SX)))


def write():
    os.makedirs(OUT, exist_ok=True)
    col, srf = bytearray(AW * AH * 4), bytearray(AW * AH * 4)
    meshes = []
    b8 = lambda v: max(0, min(255, int(round(v * 255))))
    ref = None
    for m, (name, half) in enumerate(MODELS):
        d = pickle.load(open(os.path.join(TMP, name + ".pkl"), "rb"))
        C, I = d["mid"]
        meshes.append(("Mid_" + name, {"POSITION": [c[0] for c in C], "NORMAL": [c[1] for c in C], "TEXCOORD_0": [c[2] for c in C], "TEXCOORD_1": [c[3] for c in C]}, I))
        X, A, T = d["hull"]
        SX, ST = d["shade"]
        ref = ref or (T, A, ST, len(X), len(SX))
        assert ref == (T, A, ST, len(X), len(SX)), "Aufbau der Hülle weicht ab: " + name
        # UV.x = Nummer der Ecke, UV.y = Ansicht (0 rechts, 1 links, 2 oben, 3 Bug, 4 Heck, 5 Bodenfleck)
        meshes.append(("Hull_" + name, {"POSITION": X, "NORMAL": [(0, 1, 0)] * len(X), "TEXCOORD_0": [(float(i), float(a)) for i, a in enumerate(A)]}, [i for t in T for i in t]))
        meshes.append(("Shade_" + name, {"POSITION": SX, "NORMAL": [(0, 1, 0)] * len(SX), "TEXCOORD_0": [(float(i), 0.0) for i in range(len(SX))]}, [i for t in ST for i in t]))
        ox, oy = (m % COLS) * FW, (m // COLS) * FH
        for k, dx, dy in (("side", 0, 0), ("top", 0, 96), ("front", 0, 192), ("rear", 96, 192)):
            w, h, px, gap = d["atlas"][k]
            for y in range(h):
                for x in range(w):
                    p = px[y * w + x]
                    # Höhe zeigt im Bild nach oben, in der Draufsicht läuft x nach unten
                    o = ((oy + dy + (h - 1 - y if k != "top" else y)) * AW + ox + dx + x) * 4
                    for c in range(3):
                        col[o + c] = b8(lin2s(max(p[c], 0.0)))
                    col[o + 3] = b8(p[3])
                    srf[o] = b8(p[4] * 0.5 + 0.5)
                    srf[o + 1] = b8(p[5] * 0.5 + 0.5)
                    srf[o + 2] = b8(p[6])
                    srf[o + 3] = 0 if gap[y * w + x] else b8(0.5 + 0.5 * p[7])
    write_glb(os.path.join(OUT, "stages.glb"), meshes)
    write_png(os.path.join(OUT, "stages_color.png"), AW, AH, col)
    write_png(os.path.join(OUT, "stages_surface.png"), AW, AH, srf)
    man = {"quelle": "Knoten Far der Pkw, gerechnet mit tools/cars/stages.py", "modelle": [m[0] for m in MODELS],
           "dreiecke": {n: len(i) // 3 for n, _, i in meshes}, "atlas": {"punkte_je_meter": PPM, "feld": [FW, FH], "spalten": COLS}}
    json.dump(man, open(os.path.join(OUT, "MANIFEST.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("geschrieben:", {f: os.path.getsize(os.path.join(OUT, f)) // 1024 for f in sorted(os.listdir(OUT)) if not f.endswith(".import")}, "kB,", len(meshes), "Netze")


def picture(path, names):
    """Kontrollbild: oben Fernmodell, darunter Mittelstufe, dann Atlas auf der Hülle nur als Umriss; einfache Beleuchtung"""
    ppm, rows, W0 = 110, [], int(round(ZR * 110))
    sun = unit((0.75, 0.6, -0.35))
    for name in names:
        d = pickle.load(open(os.path.join(TMP, name + ".pkl"), "rb"))
        P, F, W = read_far(name)
        X, A, T = d["hull"]
        hc = [(p, (0, 1, 0), (0.0, 0.0), (1.0, 0.0)) for p in X]
        for C, I, flat in ((*corners(P, F, W), False), (*d["mid"], False), (hc, [i for t in T[:-2] for i in t], True)):
            w, h, Z, B3, B = raster(views()["side"], C, I, ppm)
            for y in range(h - 1, -1, -1):
                r = bytearray()
                for x in range(w):
                    k = y * w + x
                    t = B3[k]
                    if t < 0:
                        r += b"\xc8\xcc\xd0\xff"
                        continue
                    c = [C[i] for i in I[t:t + 3]]
                    b = (1 - B[k][0] - B[k][1], *B[k])
                    n = unit(cross(sub(c[1][0], c[0][0]), sub(c[2][0], c[0][0]))) if flat else unit(tuple(sum(b[i] * c[i][1][q] for i in range(3)) for q in range(3)))
                    col, pk, gl, la = look(int(c[0][2][0] + 0.01))
                    # Spiegelung eines Horizonts: zeigt Unruhe in den Normalen sofort
                    ry = 2 * n[0] * n[1]
                    env = 0.75 if ry > 0.02 else 0.12
                    l = 0.25 + 0.75 * max(dot(n, sun), 0)
                    ao = sum(b[i] * c[i][3][0] for i in range(3))
                    for q in range(3):
                        v = (col[q] + pk * (0.10, 0.16, 0.34)[q]) * l * (0.4 + 0.6 * ao) + 0.12 * gl * env
                        r.append(max(0, min(255, int(255 * lin2s(min(v, 1.0))))))
                    r.append(255)
                rows.append(bytes(r))
    write_png(path, W0, len(rows), b"".join(rows))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["teil"]:
        for n, hw in MODELS:
            if n in a[1:]:
                part(n, hw)
    elif a[:1] == ["schreiben"]:
        write()
    elif a[:1] == ["bild"]:
        picture(a[1], a[2:])
    else:
        print(__doc__)
