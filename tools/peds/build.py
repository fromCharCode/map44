#!/usr/bin/env python3
"""Fußgänger mit fotografischer Haut, Haarkarten und genähter Kleidung bauen (reines Python 3, kein Blender).

    PEDS_SRC=<Ordner mit mpfb/repo und mhsys/auszug> PEDS_TMP=<Zwischenordner> python3 tools/peds/build.py bau frau1 mann1
    ... python3 tools/peds/build.py bild <ausgabe.bmp> <figur> <stufe> <kamera> [Walk@0.25]   Vorschau, nur bekleidete Figuren

Ergebnis in godot/assets/models/peds/: ped_<name>.glb (vier Stufen <name>, _mid, _far, _min an einer Armatur) und die Texturen
ped_<name>_skin.png (Haut, Augen, Schuhe; Alpha = Brauen), ped_cloth_<vorlage>.png (Normale xy, Verdeckung, Muster) und
ped_hair_<vorlage>.png (Strähnen, Wimpern, Alpha). Kleidung und Haar teilen sich mehrere Figuren.
Armatur, Knochennamen und alle Bewegungen kommen Byte für Byte aus der vorhandenen Figur gleichen Namens.
Quellen und Lizenzen: godot/assets/textures/LICENSES.md, Abschnitt Fußgänger.

Eckdaten: UV = Atlas, UV2.x = Teil (0 Haut, 1 Haar, 2 Oberteil, 3 Hose, 4 Schuhe, 5 Zubehör, 6 Auge, 7 Zweitfarbe), UV2.y = Verdeckung.
"""
import bisect
import heapq
import json
import math
import os
import pickle
import struct
import subprocess
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from koerper import *  # noqa: E402,F403
from haar import HeadMap, fringe, volume  # noqa: E402
from koerper import Asset, Base, PACK, Pose, slim_arms  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "godot/assets/models/peds")
TMP = os.environ.get("PEDS_TMP", "/tmp/peds")
SKIN, HAIR, TOP, BOTTOM, SHOES, ACC, EYE, TOP2 = range(8)
N = 1024


# Gesichter sind Mischungen aus drei Herkunftsformen und mehreren kleinen Zielen, damit keine Figur eine Person abbildet
def macro(sex, old, cau, asi, afr, weight=0.0, muscle=0.0, tall=0.0):
    s = {}
    for age, a in (("young", 1.0 - old), ("old", old)):
        for r, w in (("caucasian", cau), ("asian", asi), ("african", afr)):
            s["macrodetails/%s-%s-%s" % (r, sex, age)] = w * a
        s["macrodetails/universal-%s-%s-averagemuscle-%sweight" % (sex, age, "max" if weight > 0 else "min")] = abs(weight) * a
        if muscle:
            s["macrodetails/universal-%s-%s-%smuscle-averageweight" % (sex, age, "max" if muscle > 0 else "min")] = abs(muscle) * a
    if tall:
        s["macrodetails/height/%s-young-averagemuscle-averageweight-%sheight" % (sex, "max" if tall > 0 else "min")] = abs(tall)
    s["macrodetails/proportions/%s-young-averagemuscle-averageweight-idealproportions" % sex] = 0.35
    return {k: v for k, v in s.items() if v}


def both(name, w, folder="eyes"):
    """Zielpaar für linke und rechte Körperseite"""
    return {"%s/%s-%s" % (folder, s, name): w for s in "lr"}


FIGS = {
    "frau1": dict(sex="f", H=1.68, head=0.1335, shape={**macro("female", 0.46, 0.62, 0.22, 0.16, weight=-0.25), **both("eye-scale-decr", 0.35), **both("eye-height2-decr", 0.45),
                  **both("cheek-bones-incr", 0.30, "cheek"), **both("cheek-volume-decr", 0.25, "cheek"), **both("hand-fingers-distance-decr", 0.5, "hands"),
                  "head/head-oval": 0.35, "head/head-scale-vert-incr": 0.20, "head/head-scale-horiz-decr": 0.18, "forehead/forehead-scale-vert-decr": 0.45,
                  "nose/nose-hump-incr": 0.12, "nose/nose-scale-vert-incr": 0.20, "mouth/mouth-scale-horiz-incr": 0.22, "mouth/mouth-angles-up": 0.45,
                  "chin/chin-height-incr": 0.35, "eyebrows/eyebrows-angle-up": 0.15}, skins=[("young_caucasian_female2/young_lightskinned_female_diffuse2", 0.55),
                  ("middleage_caucasian_female/middleage_lightskinned_female_diffuse", 0.45)], cloth="clothes/male_casualsuit05", shoes="clothes/shoes01", hair="hair/ponytail01",
                  brow="eyebrows/eyebrow002", bag=True, lash="eyelashes/eyelashes01", eye="brown_eye", iris=(100, 66, 44), wide=0.95, shoulder=0.90, sleeve=(0.84, 0.88), lift=0.016, rough=0.0016),
    "mann1": dict(sex="m", H=1.81, head=0.131, shape={**macro("male", 0.42, 0.60, 0.18, 0.22, weight=0.12), **both("eye-scale-decr", 0.25), **both("eye-height2-decr", 0.45),
                  **both("hand-fingers-distance-decr", 0.5, "hands"), "mouth/mouth-angles-up": 0.35, "forehead/forehead-scale-vert-decr": 0.25, "head/head-rectangular": 0.25, "nose/nose-scale-vert-incr": 0.12,
                  "nose/nose-width2-incr": 0.15, "chin/chin-prominent-incr": 0.15, "mouth/mouth-scale-horiz-incr": 0.12, "eyebrows/eyebrows-trans-down": 0.10,
                  "forehead/forehead-temple-decr": 0.15}, skins=[("middleage_caucasian_male/middleage_lightskinned_male_diffuse", 0.6),
                  ("young_caucasian_male2/young_lightskinned_male_diffuse2", 0.4)], cloth="clothes/male_casualsuit01", shoes="clothes/shoes01", hair="hair/short02", puff=0.85,
                  brow="eyebrows/eyebrow001", lash="eyelashes/eyelashes01", eye="green_eye", iris=(84, 96, 82), wide=1.0, lift=0.013, rough=0.0030),
}
# Dreiecke je Teil und Stufe: Kopf und Hals, Hände, Augen, Kleidung, Schuhe, Haare, Wimpern
BUDGET = {"": dict(head=4250, hand=1700, eye=172, cloth=4650, shoe=820, hair=2460, lash=100, fringe=640, bag=150, strap=276),
          "_mid": dict(head=900, hand=360, eye=60, cloth=1450, shoe=220, hair=900, lash=0, fringe=0, bag=50, strap=60),
          "_far": dict(head=190, hand=70, eye=0, cloth=430, shoe=60, hair=110, lash=0, fringe=0, bag=30, strap=0),
          "_min": dict(head=70, hand=16, eye=0, cloth=200, shoe=24, hair=24, lash=0, fringe=0, bag=12, strap=0)}


# ---------------------------------------------------------------------------------------------- Bilder
class Img:
    """32-Bit-BMP aus sips: Zeilen von oben, Zugriff in Texturkoordinaten"""

    def __init__(self, png, size=0):
        os.makedirs(TMP, exist_ok=True)
        f = os.path.join(TMP, os.path.basename(png)[:-4] + "_%d.bmp" % size)
        if not os.path.exists(f):
            subprocess.run(["sips", "-s", "format", "bmp"] + (["-Z", str(size)] if size else []) + [png, "--out", f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        b = open(f, "rb").read()
        self.o, = struct.unpack_from("<I", b, 10)
        self.w, h = struct.unpack_from("<ii", b, 18)
        self.h = abs(h)
        self.up = h > 0
        self.n = struct.unpack_from("<H", b, 28)[0] // 8
        self.st = (self.w * self.n + 3) // 4 * 4
        self.b = b

    def px(self, x, y):
        x = min(max(x, 0), self.w - 1)
        y = min(max(y, 0), self.h - 1)
        i = self.o + (self.h - 1 - y if self.up else y) * self.st + x * self.n
        b = self.b
        return b[i + 2], b[i + 1], b[i], b[i + 3] if self.n == 4 else 255

    def at(self, u, v):
        x, y = u * self.w - 0.5, (1.0 - v) * self.h - 0.5
        i, j = int(math.floor(x)), int(math.floor(y))
        f, g = x - i, y - j
        a, b, c, d = self.px(i, j), self.px(i + 1, j), self.px(i, j + 1), self.px(i + 1, j + 1)
        return [(a[k] * (1 - f) + b[k] * f) * (1 - g) + (c[k] * (1 - f) + d[k] * f) * g for k in range(4)]


class Atlas:
    def __init__(self, fill):
        self.p = bytearray(bytes(fill) * (N * N))
        self.set = bytearray(N * N)

    def tris(self, T, S, fn):
        """T: Dreiecke in Atlaspunkten, S: beliebige Eckwerte dazu, fn(Werte) -> 4 Bytes. Rand 1,2 Punkte mit"""
        for t, s in zip(T, S):
            (ax, ay), (bx, by), (cx, cy) = t
            d = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(d) < 1e-9:
                continue
            m = 1.2 * max(math.hypot(bx - ax, by - ay), math.hypot(cx - bx, cy - by), math.hypot(ax - cx, ay - cy)) / abs(d)
            x0, x1 = max(int(min(ax, bx, cx) - 1.5), 0), min(int(max(ax, bx, cx) + 1.5), N - 1)
            for y in range(max(int(min(ay, by, cy) - 1.5), 0), min(int(max(ay, by, cy) + 1.5), N - 1) + 1):
                for x in range(x0, x1 + 1):
                    px, py = x + 0.5, y + 0.5
                    v = ((px - ax) * (cy - ay) - (cx - ax) * (py - ay)) / d
                    w = ((bx - ax) * (py - ay) - (px - ax) * (by - ay)) / d
                    u = 1.0 - v - w
                    lo = min(u, v, w)
                    k = y * N + x
                    if lo < -m or (lo < 0.0 and self.set[k]):
                        continue
                    self.p[k * 4:k * 4 + 4] = bytes(min(max(int(q + 0.5), 0), 255) for q in fn([u * a + v * b + w * c for a, b, c in zip(*s)]))
                    self.set[k] = 2 if lo >= 0.0 else 1

    def spread(self, steps, alpha=None):
        """Ränder nach außen ziehen, damit Mipmaps keine Fremdfarbe einmischen"""
        S, P = self.set, self.p
        front = [k for k in range(N * N) if S[k]]
        for _ in range(steps):
            new = []
            for k in front:
                x = k % N
                for q in ((k - 1) if x else -1, (k + 1) if x < N - 1 else -1, k - N, k + N):
                    if 0 <= q < N * N and not S[q]:
                        S[q] = 1
                        P[q * 4:q * 4 + 4] = P[k * 4:k * 4 + 4]
                        if alpha is not None:
                            P[q * 4 + 3] = alpha
                        new.append(q)
            front = new

    def save(self, path):
        rows = b"".join(b"\0" + bytes(self.p[y * N * 4:(y + 1) * N * 4]) for y in range(N))

        def chunk(t, d):
            return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
        with open(path, "wb") as fh:
            fh.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


# ---------------------------------------------------------------------------------------------- Netz
def normals(P, F):
    A = [[0.0, 0.0, 0.0] for _ in P]
    for f in F:
        n = cross(sub(P[f[1]], P[f[0]]), sub(P[f[2]], P[f[0]]))
        for i in f[:3]:
            a = A[i]
            a[0] += n[0]
            a[1] += n[1]
            a[2] += n[2]
    return [unit(a) for a in A]


def decimate(P, F, wt, target):
    """Kanten auf vorhandene Ecken zusammenziehen (Fehlerquadriken). F: [v0, v1, v2, t0, t1, t2]; an UV-Nähten nur entlang der Naht"""
    F = [list(f) for f in F]
    alive = [True] * len(F)
    VF = {}
    for i, f in enumerate(F):
        for v in f[:3]:
            VF.setdefault(v, set()).add(i)
    Q = {v: [0.0] * 10 for v in VF}

    def plane(v, n, d, w):
        q = Q[v]
        a, b, c = n
        for k, x in enumerate((a * a, a * b, a * c, a * d, b * b, b * c, b * d, c * c, c * d, d * d)):
            q[k] += w * x
    E = {}
    for i, f in enumerate(F):
        a, b, c = f[:3]
        n = cross(sub(P[b], P[a]), sub(P[c], P[a]))
        ar = norm(n) * 0.5
        n = unit(n)
        for v in (a, b, c):
            plane(v, n, -dot(n, P[a]), ar * wt[v])
        for k in range(3):
            u, v = f[k], f[(k + 1) % 3]
            E.setdefault((min(u, v), max(u, v)), []).append((n, f[3 + k] if u < v else f[3 + (k + 1) % 3], f[3 + (k + 1) % 3] if u < v else f[3 + k]))
    border = set()
    open_e = set()
    for (u, v), l in E.items():
        if len(l) == 1 or l[0][1:] != l[1][1:]:
            e = sub(P[v], P[u])
            for n, _, _ in l:
                m = unit(cross(e, n))
                w = dot(e, e) * (1.0 if len(l) == 1 else 0.25) * max(wt[u], wt[v])
                plane(u, m, -dot(m, P[u]), w)
                plane(v, m, -dot(m, P[u]), w)
            if len(l) == 1:
                border.update((u, v))
                open_e.add((u, v))
    ver = dict.fromkeys(VF, 0)

    def nb(u):
        s = set()
        for f in VF[u]:
            s.update(F[f][:3])
        s.discard(u)
        return s

    def cost(u, v):
        q, r = Q[u], Q[v]
        x, y, z = P[v]
        s = [q[k] + r[k] for k in range(10)]
        e = s[0] * x * x + 2 * s[1] * x * y + 2 * s[2] * x * z + 2 * s[3] * x + s[4] * y * y + 2 * s[5] * y * z + 2 * s[6] * y + s[7] * z * z + 2 * s[8] * z + s[9]
        d = sub(P[u], P[v])
        l2 = dot(d, d)
        return max(e, 0.0) + l2 * l2 * 1.5e-3 * wt[u]

    def tmap(u, v):
        """UV-Ecken von u auf die von v abbilden; None, wenn eine Insel keinen Gegenpart hat"""
        m, a = {}, set()
        for f in VF[u]:
            t = F[f]
            k = t.index(u)
            a.add(t[3 + k])
            if v in t[:3]:
                m[t[3 + k]] = t[3 + t.index(v)]
        return m if len(m) == len(a) else None

    def ok(u, v):
        if tmap(u, v) is None:
            return False
        for f in VF[u]:
            t = F[f]
            if v in t[:3]:
                continue
            a, b, c = (P[i] for i in t[:3])
            n0 = unit(cross(sub(b, a), sub(c, a)))
            a, b, c = (P[v if i == u else i] for i in t[:3])
            n1 = cross(sub(b, a), sub(c, a))
            if dot(n1, n1) < 1e-15 or dot(n0, unit(n1)) < 0.35:
                return False
        return len(nb(u) & nb(v)) <= 2
    heap = []

    def push(u, after=-1.0):
        best = None
        for v in nb(u):
            if u in border and (min(u, v), max(u, v)) not in open_e:
                continue
            c = cost(u, v)
            if c > after and (best is None or c < best[0]) and (after < 0.0 or ok(u, v)):
                best = (c, v)
        if best:
            heapq.heappush(heap, (best[0], ver[u], u, best[1]))
    for u in VF:
        push(u)
    left = len(F)
    while left > target and heap:
        c, vr, u, v = heapq.heappop(heap)
        if vr != ver[u] or not VF[u] or not VF[v]:
            continue
        if not ok(u, v):
            ver[u] += 1
            push(u, c)
            continue
        ring = nb(u)
        m = tmap(u, v)
        for f in list(VF[u]):
            t = F[f]
            if v in t[:3]:
                alive[f] = False
                left -= 1
                for x in t[:3]:
                    VF[x].discard(f)
            else:
                k = t.index(u)
                t[3 + k] = m[t[3 + k]]
                t[k] = v
                VF[v].add(f)
        VF[u] = set()
        for k in range(10):
            Q[v][k] += Q[u][k]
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
    return [tuple(f) for i, f in enumerate(F) if alive[i]]


class Part:
    """Netzteil: P Orte, G Gewichte je Ecke, T Atlas-UV, F Flächen [v v v t t t], kind je Fläche, wt Wichtigkeit"""

    def __init__(self, name, kind):
        self.name, self.kind = name, kind
        self.P, self.G, self.T, self.F, self.wt = [], [], [], [], []


def tri(Q):
    """Vierecke teilen: [v v v t t t]"""
    o = []
    for q in Q:
        for k in range(1, len(q) - 1):
            a, b, c = q[0], q[k], q[k + 1]
            o.append((a[0], b[0], c[0], a[1], b[1], c[1]))
    return o


def islands(Q):
    p = {}

    def f(a):
        p.setdefault(a, a)
        while p[a] != a:
            p[a] = p[p[a]]
            a = p[a]
        return a
    for q in Q:
        for _, t in q[1:]:
            p[f(t)] = f(q[0][1])
    G = {}
    for q in Q:
        G.setdefault(f(q[0][1]), []).append(q)
    return G.values()


def compact(part, P, G, T, F, wt):
    vi, ti = {}, {}
    for f in F:
        for v in f[:3]:
            vi.setdefault(v, len(vi))
        for t in f[3:6]:
            ti.setdefault(t, len(ti))
    part.P = [P[v] for v in vi]
    part.G = [G[v] for v in vi]
    part.wt = [wt(v) for v in vi]
    part.T = [T[t] for t in ti]
    part.F = [tuple(vi[v] for v in f[:3]) + tuple(ti[t] for t in f[3:6]) for f in F]
    return part


# ---------------------------------------------------------------------------------------------- vorhandene Figur
class Rig:
    def __init__(self, name):
        b = open(os.path.join(OUT, "ped_%s.glb" % name), "rb").read()
        n = struct.unpack_from("<I", b, 12)[0]
        self.j = json.loads(b[20:20 + n])
        self.b = b[28 + n:]
        j = self.j
        self.names = [j["nodes"][i]["name"] for i in j["skins"][0]["joints"]]
        o = self.view(j["skins"][0]["inverseBindMatrices"])
        self.J = {}
        for k, q in enumerate(self.names):
            m = struct.unpack_from("<16f", o, 64 * k)
            t = m[12:15]
            self.J[q] = tuple(-sum(m[4 * r + c] * t[c] for c in range(3)) for r in range(3))

    def view(self, i):
        a = self.j["accessors"][i]
        v = self.j["bufferViews"][a["bufferView"]]
        s = {5126: 4, 5123: 2, 5121: 1, 5125: 4}[a["componentType"]] * {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        return self.b[o:o + s * a["count"]]


def write_glb(path, rig, meshes, tex):
    """meshes: [(Name, [(Material, Ecken, Indizes)])]; Ecke = (Ort, Normale, UV, UV2, {Knochen: Gewicht})"""
    old = rig.j
    bufs, views, accs = [], [], []
    off = 0

    def push(raw, target=None):
        nonlocal off
        raw += b"\0" * (-len(raw) % 4)
        v = {"buffer": 0, "byteOffset": off, "byteLength": len(raw)}
        if target:
            v["target"] = target
        views.append(v)
        bufs.append(raw)
        off += len(raw)
        return len(views) - 1
    keep = {}

    def carry(i):
        if i not in keep:
            a = {k: v for k, v in old["accessors"][i].items() if k not in ("bufferView", "byteOffset")}
            a["bufferView"] = push(rig.view(i))
            accs.append(a)
            keep[i] = len(accs) - 1
        return keep[i]
    skin = dict(old["skins"][0])
    skin["inverseBindMatrices"] = carry(skin["inverseBindMatrices"])
    anims = []
    for a in old["animations"]:
        anims.append({"name": a["name"], "channels": a["channels"], "samplers": [{**s, "input": carry(s["input"]), "output": carry(s["output"])} for s in a["samplers"]]})
    nodes = [dict(n) for n in old["nodes"]]
    for q in nodes:
        if q.get("name") == "Armature":                            # Schrittlängen bleiben, dazu die Namen der Texturen für peds.gd
            q["extras"] = {**q.get("extras", {}), **tex}
    first, *extra = [i for i, n in enumerate(nodes) if "mesh" in n]
    if extra:                                                      # Figur war schon einmal gebaut: die Stufen hängen hinten an und werden ersetzt
        assert extra == list(range(extra[0], len(nodes)))
        nodes = nodes[:extra[0]]
        for q in nodes:
            if "children" in q:
                q["children"] = [c for c in q["children"] if c < extra[0]]
    up = [n for n in nodes if first in n.get("children", [])]
    ms = []
    mats = ["Ped", "PedHair"]
    for m, (name, prims) in enumerate(meshes):
        pr = []
        for mat, V, I in prims:
            at = {}
            for key, col, fmt, comp, typ in (("POSITION", [v[0] for v in V], "f", 5126, "VEC3"), ("NORMAL", [v[1] for v in V], "f", 5126, "VEC3"),
                                             ("TEXCOORD_0", [v[2] for v in V], "f", 5126, "VEC2"), ("TEXCOORD_1", [v[3] for v in V], "f", 5126, "VEC2")):
                a = {"bufferView": push(struct.pack("<%d%s" % (len(col) * len(col[0]), fmt), *[c for q in col for c in q]), 34962), "componentType": comp, "count": len(col), "type": typ}
                if key == "POSITION":
                    a["min"] = [min(q[c] for q in col) for c in range(3)]
                    a["max"] = [max(q[c] for q in col) for c in range(3)]
                accs.append(a)
                at[key] = len(accs) - 1
            jo, we = [], []
            for v in V:
                l = sorted(v[4].items(), key=lambda z: -z[1])[:4]
                w = [int(x * 65535 + 0.5) for _, x in l]
                w[0] += 65535 - sum(w)
                jo += [rig.names.index(b) for b, _ in l] + [0] * (4 - len(l))
                we += w + [0] * (4 - len(l))
            accs.append({"bufferView": push(bytes(jo), 34962), "componentType": 5121, "count": len(V), "type": "VEC4"})
            at["JOINTS_0"] = len(accs) - 1
            accs.append({"bufferView": push(struct.pack("<%dH" % len(we), *we), 34962), "componentType": 5123, "normalized": True, "count": len(V), "type": "VEC4"})
            at["WEIGHTS_0"] = len(accs) - 1
            accs.append({"bufferView": push(struct.pack("<%dH" % len(I), *I), 34963), "componentType": 5123, "count": len(I), "type": "SCALAR"})
            pr.append({"attributes": at, "indices": len(accs) - 1, "material": mats.index(mat)})
        ms.append({"name": name, "primitives": pr})
        node = {"name": name, "mesh": m, "skin": 0}
        if m == 0:
            nodes[first] = node
        else:
            nodes.append(node)
            (up[0]["children"] if up else old["scenes"][0]["nodes"]).append(len(nodes) - 1)
    j = {"asset": {"version": "2.0", "generator": "tools/peds/build.py"}, "scene": 0, "scenes": old["scenes"], "nodes": nodes, "meshes": ms, "skins": [skin],
         "materials": [{"name": "Ped", "doubleSided": True}, {"name": "PedHair", "doubleSided": True, "alphaMode": "MASK"}], "animations": anims, "accessors": accs,
         "bufferViews": views, "buffers": [{"byteLength": off}]}
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    with open(path, "wb") as fh:
        fh.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + off) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", off, 0x004E4942) + b"".join(bufs))


# ---------------------------------------------------------------------------------------------- Figur zusammensetzen
def place_all(pose, V, C, F):
    P, G = {}, {}
    for f in F:
        for v in f[:3]:
            if v not in P:
                P[v], G[v] = pose.place(V[v], C(v))
    return P, G


def assemble(name):
    fig = FIGS[name]
    rig = Rig(name)
    base = Base(fig["shape"])
    pose = Pose(base, rig.J, fig["H"], fig)
    cloth, shoes, hair = Asset(base, fig["cloth"]), Asset(base, fig["shoes"]), Asset(base, fig["hair"], fig.get("puff", 1.0))
    brow, lash, eye = Asset(base, fig["brow"]), Asset(base, fig["lash"], 0.55), Asset(base, "eyes/low-poly")
    parts = []
    HEADC = [1.0, 0, 0, 0, 0, 0]
    # --- Haut
    F = tri(base.visible(cloth.hidden | shoes.hidden))
    P, G = place_all(pose, base.V, base.class_of, F)
    J = base.J
    neckuv = [base.T[t] for f in F for v, t in zip(f[:3], f[3:6]) if base.T[t][0] < 0.63 and base.V[v][1] > J["neck"][1] - 2.0]
    nb = (min(u for u, _ in neckuv), min(v for _, v in neckuv), max(u for u, _ in neckuv), max(v for _, v in neckuv)) if neckuv else (0, 0, 1, 1)
    ns = min(496.0 / max(nb[2] - nb[0], 1e-6), 250.0 / max(nb[3] - nb[1], 1e-6), 1500.0)

    def skin_uv(t, hand):
        u, v = base.T[t]
        if u > 0.63 and v > 0.14 and not hand:
            return (v - 0.145) / 0.68 * (N - 4) + 2, (u - 0.635) / 0.363 * 545 + 2
        if hand and v < 0.21:
            return (u - 0.355) / 0.41 * 512, 553 + (1.0 - (v - 0.005) / 0.2) * 250
        return 524 + (u - nb[0]) * ns, 555 + (nb[3] - v) * ns
    hands, heads, wristuv = [], [], []
    for f in F:
        (hands if base.V[f[0]][1] < J["l-elbow"][1] else heads).append(f)

    def face_wt(v):
        x, y, z = base.V[v]
        e = J["l-eye"]
        w = 1.0
        if z > e[2] - 0.45 and abs(x) < 0.75 and y > J["jaw"][1] - 0.1 and y < e[1] + 0.35:
            w = 5.0
            if min(math.hypot(abs(x) - e[0], (y - e[1]) * 1.3), math.hypot(x * 0.8, y - J["mouth"][1])) < 0.24:
                w = 14.0
        elif y > e[1] + 0.75 or z < e[2] - 1.35:
            w = 0.4                                                # Kopfhaut unter dem Haar
        return w
    for l, nm in ((heads, "head"), (hands, "hand")):
        T = {t: skin_uv(t, nm == "hand") for f in l for t in f[3:6]}
        if nm == "hand":                                           # Handgelenk liegt auf der Rumpfinsel: eigener Streifen
            wristuv = [t for t in T if base.T[t][1] >= 0.21]
        parts.append(compact(Part(nm, SKIN), P, G, T, l, face_wt if nm == "head" else (lambda v: 1.0)))
        parts[-1].src = [None] * len(parts[-1].T)
        ti = {}
        for f in l:
            for t in f[3:6]:
                ti.setdefault(t, len(ti))
        for t, i in ti.items():
            parts[-1].src[i] = base.T[t]
    # --- Augen
    F = tri(eye.F)
    P, G = place_all(pose, eye.V, lambda v: HEADC, F)
    pt = compact(Part("eye", EYE), P, G, {t: (2 + eye.T[t][0] * 206, 814 + (1 - eye.T[t][1]) * 206) for f in F for t in f[3:6]}, F, lambda v: 4.0)
    ti = list(dict.fromkeys(t for f in F for t in f[3:6]))
    pt.src = [eye.T[t] for t in ti]
    parts.append(pt)
    # --- Kleidung
    cloth_v = slim_arms(base, cloth.V, cloth.C, *fig.get("sleeve", (1.0, 1.0)))
    for k, q in enumerate(cloth.pieces()):
        groups = {}
        if fig["cloth"].endswith("05"):
            groups[(TOP, BOTTOM, TOP2, TOP)[min(k, 3)]] = q        # Jacke, Hose, Hemd, Kragen
        else:
            for l in islands(q):                                   # ein Netz: nach UV-Inseln trennen, die Hose liegt unter dem Bauchnabel
                I = {i for f in l for i, _ in f}
                y = sum(sum(w * base.V[b][1] for b, w in zip(*cloth.refs[i][:2])) for i in I) / len(I)
                groups.setdefault(BOTTOM if y < base.J["l-upper-leg"][1] + 0.6 else TOP, []).extend(l)
        for kind, l in groups.items():
            F = tri(l)
            P, G = place_all(pose, cloth_v, lambda v: cloth.C[v], F)
            pt = compact(Part("cloth", kind), P, G, {t: (cloth.T[t][0] * N, (1 - cloth.T[t][1]) * N) for f in F for t in f[3:6]}, F, lambda v: 1.0)
            pt.src = [cloth.T[t] for t in dict.fromkeys(t for f in F for t in f[3:6])]
            parts.append(pt)
    # --- Schuhe (die Socken stecken in der Hose)
    F = tri([q for l in shoes.pieces()[:2] for q in l])
    P, G = place_all(pose, shoes.V, lambda v: shoes.C[v], F)
    pt = compact(Part("shoe", SHOES), P, G, {t: (218 + shoes.T[t][0] * 400, 814 + (1 - shoes.T[t][1]) * 206) for f in F for t in f[3:6]}, F, lambda v: 1.0)
    pt.src = [shoes.T[t] for t in dict.fromkeys(t for f in F for t in f[3:6])]
    parts.append(pt)
    # --- Haare und Wimpern. Ein Pferdeschwanz weicht erst nach hinten aus und fällt dann im Bogen, in der Mitte am dicksten
    tail = set()
    for l in hair.pieces():
        I = {i for q in l for i, _ in q}
        if max(hair.V[i][1] for i in I) - min(hair.V[i][1] for i in I) > 2.0 and max(hair.V[i][2] for i in I) < base.J["head"][2] - 0.3:
            tail |= I
    if tail:
        y1, y0 = max(hair.V[i][1] for i in tail), min(hair.V[i][1] for i in tail)
        for i in tail:
            x, y, z = hair.V[i]
            t = (y1 - y) / (y1 - y0)
            b = math.sin(math.pi * t ** 0.62)
            hair.V[i] = (x * (1.0 + 0.30 * b), y, z - 0.42 * b)
    for a, nm in ((hair, "hair"), (lash, "lash")):
        F = tri(a.F)
        if nm == "lash":                                           # nur der obere Wimpernkranz, der untere ist aus 1,5 m nicht zu sehen
            height = lambda l: sum(a.V[i][1] for q in l for i, _ in q) / sum(len(q) for q in l)
            F = tri([q for l in sorted(a.pieces(), key=height)[-2:] for q in l])
        P, G = place_all(pose, a.V, (lambda v: a.C[v]) if nm == "hair" else (lambda v: HEADC), F)
        s = (lambda t: (a.T[t][0] * N, (1 - a.T[t][1]) * 896)) if nm == "hair" else (lambda t: (a.T[t][0] * 512, 900 + (1 - a.T[t][1]) * 122))
        pt = compact(Part(nm, HAIR), P, G, {t: s(t) for f in F for t in f[3:6]}, F, lambda v: 1.0)
        pt.src = [a.T[t] for t in dict.fromkeys(t for f in F for t in f[3:6])]
        parts.append(pt)
    if fig.get("bag"):
        parts.extend(satchel(parts))
    # Sohle auf den Boden
    low = min(p[1] for pt in parts if pt.name == "shoe" for p in pt.P)
    top = max(p[1] for pt in parts for p in pt.P)
    F = tri(brow.F)
    P, _ = place_all(pose, brow.V, lambda v: HEADC, F)
    print("%s: Sohle %+.3f m, Scheitel mit Haar %.3f m" % (name, low, top))
    for pt in parts:
        if pt.name == "shoe":
            pt.P = [(x, y - low * smooth(y, 0.10, 0.0), z) for x, y, z in pt.P]
    return fig, rig, pose, parts, (F, P, brow), (cloth, shoes, hair, lash)


def vnoise(x, y):
    """Weiches Rauschen 0..1"""
    i, j = math.floor(x), math.floor(y)
    f, g = x - i, y - j
    h = lambda a, b: ((a * 374761393 + b * 668265263) ^ (a * 1274126177 + b * 97)) * 1103515245 % 65521 / 65520.0
    return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g


def satchel(parts):
    """Umhängetasche: Der Gurt liegt als gespannte Hülle auf der Jacke (rechte Schulter, linke Hüfte), die Tasche hängt hinter der
    Hüfte im Kreuz, damit der schwingende Arm nicht hindurchgeht"""
    pt = Part("strap", ACC)
    arms = ("UpperArm", "LowerArm", "Hand")
    top = [q for q in parts if q.kind == TOP]
    free = lambda g: sum(w for b, w in g.items() if b.startswith(arms)) < 0.25
    sh = max(p[1] for q in top for p, g in zip(q.P, q.G) if 0.09 < p[0] < 0.12 and free(g))
    a, b = (0.104, sh, -0.005), (-0.115, sh - 0.47, 0.125)
    d = unit(sub(b, a))
    n = unit(cross(d, (0.0, 0.0, 1.0)))
    e = cross(n, d)
    pts = []
    for q in top:
        for f in q.F:
            if not all(free(q.G[i]) for i in f[:3]):
                continue
            h = [dot(sub(q.P[i], a), n) for i in f[:3]]
            for k, w in ((k, w) for k in range(3) for w in (-0.018, 0.0, 0.018)):      # über die ganze Gurtbreite anliegen
                x, y = h[k] - w, h[(k + 1) % 3] - w
                if x * y < 0:
                    c = lerp3(q.P[f[k]], q.P[f[(k + 1) % 3]], x / (x - y))
                    pts.append((dot(sub(c, a), d), dot(sub(c, a), e)))
    pts = sorted(set(p for p in pts if p[0] < norm(sub(b, a)) + 0.02))

    def half(P):
        o = []
        for p in P:
            while len(o) > 1 and (o[-1][0] - o[-2][0]) * (p[1] - o[-2][1]) - (o[-1][1] - o[-2][1]) * (p[0] - o[-2][0]) <= 0:
                o.pop()
            o.append(p)
        return o
    lo, hi = half(pts), half(pts[::-1])
    path = lo[::-1] + hi[::-1][1:]                                 # von der Hüfte über die Schulter zurück zur Hüfte
    L = [0.0]
    for p, q in zip(path, path[1:]):
        L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    m = 46
    C = []
    for i in range(m + 1):
        s = L[-1] * i / m
        k = min(max(bisect.bisect(L, s), 1), len(L) - 1)
        t = (s - L[k - 1]) / max(L[k] - L[k - 1], 1e-9)
        C.append([path[k - 1][c] + (path[k][c] - path[k - 1][c]) * t for c in (0, 1)])
    for _ in range(3):                                             # Knicke der Hülle ausrunden
        C = [C[0]] + [[(x[c] + 2 * y[c] + z[c]) / 4 for c in (0, 1)] for x, y, z in zip(C, C[1:], C[2:])] + [C[-1]]
    mid = [sum(c[k] for c in C) / len(C) for k in (0, 1)]
    cloth = [(p, g) for q in top for p, g in zip(q.P, q.G) if free(g)]

    def vert(p, uv, g=None):
        if g is None:
            g = min(cloth, key=lambda z: norm(sub(z[0], p)))[1]
            g = {b: w for b, w in g.items() if not b.startswith(arms)}
            w = sum(g.values())
            g = {b: v / w for b, v in g.items()}
        pt.P.append(p)
        pt.G.append(g)
        pt.T.append((640 + uv[0] * 330, 822 + uv[1] * 330))
        return len(pt.P) - 1

    def quad(a, b, c, d):
        pt.F.extend([(a, b, c, a, b, c), (a, c, d, a, c, d)])
    rows = []
    for i, c in enumerate(C):
        x, y = C[max(i - 1, 0)], C[min(i + 1, m)]
        t = (y[0] - x[0], y[1] - x[1])
        o = (t[1], -t[0])
        l = math.hypot(*o)
        o = (o[0] / l, o[1] / l)
        if o[0] * (c[0] - mid[0]) + o[1] * (c[1] - mid[1]) < 0:
            o = (-o[0], -o[1])
        on = add(mul(d, o[0]), mul(e, o[1]))
        base = add(a, add(mul(d, c[0]), mul(e, c[1])))
        rows.append([vert(add(add(base, mul(on, h)), mul(n, w)), (L[-1] * i / m, w + 0.03)) for h, w in ((0.003, -0.019), (0.0085, -0.018), (0.0085, 0.018), (0.003, 0.019))])
    for x, y in zip(rows, rows[1:]):
        for k in range(3):
            quad(x[k], x[k + 1], y[k + 1], y[k])
    # Tasche: abgerundeter Quader mit Überschlag, leicht zur linken Hüfte gedreht
    strap = pt
    pt = Part("bag", ACC)
    hip = {"Hips": 0.8, "Spine1": 0.2}
    behind = max(p[2] for q in parts if q.kind in (TOP, BOTTOM) for p, g in zip(q.P, q.G) if abs(p[1] - b[1] + 0.07) < 0.10 and abs(p[0]) < 0.12 and free(g))
    cen = (-0.012, b[1] - 0.075, behind + 0.034)
    ya = math.radians(-9.0)
    ax, az = (math.cos(ya), 0.0, -math.sin(ya)), (math.sin(ya), 0.0, math.cos(ya))

    def shell(w, dp, levels, back):
        ring = []
        for y, inset in levels:
            R = []
            for k in range(16):
                u = 2 * math.pi * k / 16
                cx, cz = math.cos(u), math.sin(u)
                sx = math.copysign(abs(cx) ** 0.35, cx) * (w / 2 - inset)
                sz = max(math.copysign(abs(cz) ** 0.45, cz) * (dp / 2 - inset * 0.8), back)
                R.append(vert(add(cen, add(add(mul(ax, sx), mul(az, sz)), (0.0, y, 0.0))), (0.3 + sx, 0.25 + y + sz), hip))
            ring.append(R)
        for x, y in zip(ring, ring[1:]):
            for k in range(16):
                quad(x[k], y[k], y[(k + 1) % 16], x[(k + 1) % 16])
        return ring
    R = shell(0.265, 0.075, [(-0.105, 0.016), (-0.096, 0.003), (-0.04, 0.0), (0.085, 0.004), (0.098, 0.018)], -1.0)
    for r, turn in ((R[0], False), (R[-1], True)):
        for k in range(1, 15):
            f = (r[0], r[k + 1], r[k]) if turn else (r[0], r[k], r[k + 1])
            pt.F.append(f + f)
    F2 = shell(0.274, 0.086, [(-0.045, 0.004), (-0.040, 0.0), (0.090, 0.001), (0.104, 0.014)], 0.0)
    for k in range(1, 15):
        f = (F2[-1][0], F2[-1][k + 1], F2[-1][k])
        pt.F.append(f + f)
    for q in (strap, pt):
        q.wt = [1.0] * len(q.P)
    return strap, pt


def textures(name, fig, parts, brow, assets, hm, ear):
    cloth, shoes, hair, lash = assets
    px = {}
    for pt in parts:
        px.setdefault(pt.name, []).append(pt)

    def bake(A, pt, fn):
        A.tris([[pt.T[t] for t in f[3:6]] for f in pt.F], [[pt.src[t] for t in f[3:6]] for f in pt.F], fn)
    # Haut: Mischung zweier Fotos, dazu Augen und Schuhe
    im = [(Img(os.path.join(PACK, "skins", f + ".png")), w) for f, w in fig["skins"]]

    def skin(uv):
        c = [0.0] * 3
        for i, w in im:
            q = i.at(*uv)
            for k in range(3):
                c[k] += q[k] * w
        # Im Spiel gibt c_skin die mittlere Hautfarbe vor, die Textur trägt nur die Abweichung davon (0,5 linear = Mittel)
        return [255.0 * min(0.5 * (q / 255.0) ** 2.2 / m, 1.0) ** (1 / 2.2) for q, m in zip(c, mean)] + [0.0]
    def average(uvs):
        raw = [[sum(i.at(*t)[k] * w for i, w in im) / 255.0 for k in range(3)] for t in uvs]
        return [sum(q[k] ** 2.2 for q in raw) / len(raw) for k in range(3)]
    hd, ha = px["head"][0], px["hand"][0]
    face = average([hd.src[t] for f in hd.F for v, t in zip(f[:3], f[3:6]) if hd.wt[v] >= 5.0][::7])      # ohne die dunklere Kopfhaut
    hands = average(ha.src[::3])
    means = {"head": face, "hand": [a * 0.3 + b * 0.7 for a, b in zip(face, hands)]}      # Hände im Foto heller: weitgehend angleichen
    A = Atlas([186, 186, 186, 0])
    for pt in (hd, ha):
        mean = means[pt.name]
        if pt is ha:
            bake(A, pt, skin)
            continue

        def with_place(v):
            c, p = skin(v[:2]), v[2:]
            e = ear(p)
            if e > 0.0:                                            # Ohren sind im Foto stark gerötet: an die Wange angleichen
                l = 0.3 * c[0] + 0.55 * c[1] + 0.15 * c[2]
                c = [q + (l * g - q) * 0.90 * e for q, g in zip(c, (1.01, 0.99, 0.985))] + [0.0]
            d = hm.at(p)
            if d < 0.011 and e < 0.12:                              # Haaransatz: kurze Härchen, die zur Stirn hin auslaufen
                x, y, _ = hm.angle(p)
                a = 1.0 if d < -0.004 else max(1.0 - (d + 0.004) / 0.015, 0.0) ** 1.6
                c[3] = 255.0 * min(a * (0.40 + 1.1 * vnoise(x * 1.7, y * 1.7)) if a < 1.0 else 1.0, 1.0)
            return c
        A.tris([[pt.T[t] for t in f[3:6]] for f in pt.F], [[tuple(pt.src[t]) + tuple(pt.P[v]) for v, t in zip(f[:3], f[3:6])] for f in pt.F], with_place)
    ei = Img(os.path.join(PACK, "eyes/materials", fig["eye"] + ".png"), 512)

    ey = px["eye"][0]
    sat = lambda c: (max(c) - min(c)) / max(max(c), 1.0)
    lum = lambda c: 0.3 * c[0] + 0.55 * c[1] + 0.15 * c[2]
    ring = [c for c in (ei.at((i + 0.5) / 96, (j + 0.5) / 96)[:3] for i in range(96) for j in range(96)) if sat(c) > 0.40 and lum(c) > 12]
    shine = sum(map(lum, ring)) / len(ring)
    mid = {}
    for sd in (-1, 1):
        q = [p for p in ey.P if p[0] * sd > 0]
        mid[sd] = [(min(p[k] for p in q) + max(p[k] for p in q)) / 2 for k in (0, 1)]

    def iris(v):
        # Vorlage ist zu bunt: Regenbogenhaut behält ihre Zeichnung und bekommt die Farbe der Figur, Lederhaut leicht grau
        c = ei.at(*v[:2])[:3]
        l = lum(c)
        st = min(max(sat(c) - 0.12, 0.0) * 3.2, 1.0)
        m = mid[1 if v[2] > 0 else -1]
        x, y = v[2] - m[0], v[3] - m[1]
        c = [(l + (q - l) * 0.5) * 0.80 * (1.0 - st) + i * min((l / shine) ** 0.9, 1.7) * st for q, i in zip(c, fig["iris"])]
        lid = 1.0 - 0.50 * smooth(y, 0.0004, 0.0050)               # Schatten des Oberlids
        c = [q * lid for q in c]
        g = 1.0 - smooth(math.hypot(x - 0.0016, y - 0.0018), 0.0005, 0.0011)      # Spiegelung des Himmels auf der Hornhaut
        return [q + (235.0 - q) * g for q in c] + [0.0]
    A.tris([[ey.T[t] for t in f[3:6]] for f in ey.F], [[tuple(ey.src[t]) + tuple(ey.P[v]) for v, t in zip(f[:3], f[3:6])] for f in ey.F], iris)
    si = Img(shoes.dir + "/" + os.path.basename(shoes.dir) + "_diffuse.png", 512)
    sm = max(sum(sum(si.at(*q)[:3]) / 765.0 for q in px["shoe"][0].src[::5]) / len(px["shoe"][0].src[::5]), 0.02)
    bake(A, px["shoe"][0], lambda uv: [min(186.0 * (sum(si.at(*uv)[:3]) / 765.0 / sm) ** 0.8, 255.0)] * 3 + [0.0])
    # Brauen: Haarkarten auf die Stirn projizieren, sie stehen im Alpha und nehmen im Spiel die Haarfarbe an
    F, P, br = brow
    head = px["head"][0]
    cand = [f for f in head.F if head.P[f[0]][2] < -0.04]
    cen = [mul(add(add(head.P[f[0]], head.P[f[1]]), head.P[f[2]]), 1 / 3) for f in cand]
    at = {}
    for v, p in P.items():
        best = None
        for i in sorted(range(len(cand)), key=lambda i: norm(sub(cen[i], p)))[:8]:
            f = cand[i]
            a, b, c = (head.P[k] for k in f[:3])
            n = cross(sub(b, a), sub(c, a))
            d = dot(n, n)
            q = sub(p, a)
            w2 = dot(cross(sub(b, a), q), n) / d
            w1 = dot(cross(q, sub(c, a)), n) / d
            w0 = 1 - w1 - w2
            e = -min(w0, w1, w2)
            if best is None or e < best[0]:
                ta, tb, tc = (head.T[k] for k in f[3:6])
                best = (e, (w0 * ta[0] + w1 * tb[0] + w2 * tc[0], w0 * ta[1] + w1 * tb[1] + w2 * tc[1]))
        at[v] = best[1]
    bi = Img(br.dir + "/" + os.path.basename(br.dir) + ".png")
    B = Atlas([0, 0, 0, 0])
    B.tris([[at[v] for v in f[:3]] for f in F], [[br.T[t] for t in f[3:6]] for f in F], lambda uv: [0, 0, 0, bi.at(*uv)[3]])
    for k in range(3, N * N * 4, 4):
        if B.p[k] > A.p[k]:
            A.p[k] = B.p[k]
    A.spread(6, 0)
    # Kleidung: nur Falten, Verdeckung und Helligkeitsmuster. Farbe und Aufdrucke der Vorlage bleiben draußen
    b = cloth.dir + "/" + os.path.basename(cloth.dir)
    ni, oi, di = Img(b + "_normal.png", N), Img(b + "_ao.png", N), Img(b + "_diffuse.png", N)
    C = Atlas([128, 128, 255, 128])
    for pt in px["cloth"]:
        s = n = 0.0
        for q in pt.src[::7]:
            s += sum(x * y for x, y in zip(di.at(*q)[:3], (0.3, 0.55, 0.15)))
            n += 1
        m = max(s / n, 4.0)

        def fn(uv):
            q = ni.at(*uv)
            l = sum(x * y for x, y in zip(di.at(*uv)[:3], (0.3, 0.55, 0.15))) / m
            return [q[0], q[1], oi.at(*uv)[0], 128.0 * l]
        bake(C, pt, fn)
    C.spread(6)
    # Haar: Strähnen in Grau, die Farbe kommt je Figur; Wimpern auf dem Streifen darunter
    hi = Img(hair.dir + "/" + os.path.basename(hair.dir) + "_diffuse.png", N)
    li = Img(lash.dir + "/" + os.path.basename(lash.dir) + ".png")
    s = n = 0.0
    for q in px["hair"][0].src[::5]:
        c = hi.at(*q)
        if c[3] > 200:
            s += sum(c[:3]) / 3.0
            n += 1
    m = s / max(n, 1.0)
    D = Atlas([128, 128, 128, 0])

    def hf(uv):
        c = hi.at(*uv)
        return [min(sum(c[:3]) / 3.0 / m * 128.0, 255.0) if c[3] > 60 else 105.0] * 3 + [c[3]]
    bake(D, px["hair"][0], hf)
    bake(D, px["lash"][0], lambda uv: [20.0] * 3 + [li.at(*uv)[3]])
    D.spread(4, 0)
    return {name + "_skin": A, "cloth_" + os.path.basename(cloth.dir): C, "hair_" + os.path.basename(hair.dir): D}


def ambient(parts, dirs=42, res=150):
    """Verdeckung je Ecke: aus vielen Richtungen eine Tiefenkarte der ganzen Figur, gezählt wird der sichtbare Anteil"""
    tris = [[pt.P[i] for i in f[:3]] for pt in parts if pt.name != "lash" for f in pt.F]
    acc = [[[0.0, 0.0] for _ in pt.P] for pt in parts]
    NR = [pt.N for pt in parts]
    for d in range(dirs):
        z = 1.0 - (2.0 * d + 1.0) / dirs
        a = d * 2.399963
        r = math.sqrt(1.0 - z * z)
        L = (r * math.cos(a), z, r * math.sin(a))
        if z < -0.55:
            continue
        U = unit(cross((0.0, 0.0, 1.0) if abs(L[1]) > 0.9 else (0.0, 1.0, 0.0), L))
        W = cross(L, U)
        ppm = res / 1.0
        B = {}
        for t in tris:
            q = [(dot(p, U) * ppm, dot(p, W) * ppm, dot(p, L)) for p in t]
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = q
            D = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(D) < 1e-6:
                continue
            for y in range(math.floor(min(ay, by, cy)), math.ceil(max(ay, by, cy)) + 1):
                for x in range(math.floor(min(ax, bx, cx)), math.ceil(max(ax, bx, cx)) + 1):
                    v = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) / D
                    w = ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) / D
                    if v < -0.02 or w < -0.02 or v + w > 1.02:
                        continue
                    h = az + v * (bz - az) + w * (cz - az)
                    if h > B.get((x, y), -9.0):
                        B[x, y] = h
        for pt, A, NN in zip(parts, acc, NR):
            for i, p in enumerate(pt.P):
                c = dot(NN[i], L)
                if c <= 0.05:
                    continue
                q = add(p, mul(NN[i], 0.010))
                A[i][1] += c
                if B.get((round(dot(q, U) * ppm), round(dot(q, W) * ppm)), -9.0) < dot(q, L) + 0.012:
                    A[i][0] += c
    for pt, A in zip(parts, acc):
        pt.vis = [s / t if t else 0.5 for s, t in A]
        pt.ao = [min(0.12 + (s / t if t else 0.5) ** 0.8, 1.0) for s, t in A]


def build(name):
    fig, rig, pose, parts, brow, assets = assemble(name)
    hd = parts[0]
    hp = next(q for q in parts if q.name == "hair")
    c = (0.0, pose.zchin + 0.10, 0.012)
    cheek = max(abs(p[0]) for p in hd.P if p[2] < c[2] - 0.055 and p[1] > pose.zchin)

    def ear(p):
        return smooth(abs(p[0]), cheek * 0.97, cheek * 1.05) * smooth(p[1], pose.zchin + 0.035, pose.zchin + 0.050) * smooth(p[1], pose.zchin + 0.162, pose.zchin + 0.150)
    hi = Img(os.path.join(assets[2].dir, os.path.basename(assets[2].dir) + "_diffuse.png"), N)
    hm = HeadMap(c)
    hm.set_skin(hd)
    hm.set_hair(hp, lambda uv: hi.at(*uv)[3])
    volume(hp, hm, max(p[1] for p in hd.P), fig["lift"], fig["rough"], name)
    hm.set_hair(hp, lambda uv: hi.at(*uv)[3])
    for pt in parts:
        pt.N = normals(pt.P, pt.F)
        if pt.name in ("hair", "lash"):                            # Haarkarten: Normalen vom Kopf weg, sonst flackert jede Karte für sich
            o = []
            for p, n in zip(pt.P, pt.N):
                r = unit(sub(p, c))
                n = n if dot(n, r) > 0 else mul(n, -1.0)
                o.append(unit(lerp3(n, r, 0.55)))
            pt.N = o
    # Haut unter Kragen und Ärmeln, die nach dem Ausdünnen durchstoßen könnte, ein wenig zurücknehmen
    ambient(parts)
    tex = textures(name, fig, parts, brow, assets, hm, ear)
    # Kopfhaut unter der Frisur bekommt die Haarfarbe: keine hellen Lücken zwischen den Karten, keine Glatze in der Ferne
    fr = Part("fringe", HAIR)
    k = fringe(fr, hm, list(tex.values())[2], (516, 902, 1020, 1022), name, lambda p: abs(p[0]) > cheek * 0.94 and p[1] < pose.zchin + 0.165)
    fr.N = [unit(sub(p, c)) for p in fr.P]
    fr.ao, fr.vis = [0.95] * len(fr.P), [1.0] * len(fr.P)
    parts.append(fr)
    print("  Ansatz: %d Strähnenbündel, Haar deckt bis %.1f cm" % (k, -100 * min(hm.dist)))
    scalp, under = set(), set()                                    # großzügig für die Fernstufen, streng (rundum verdeckt) für die Nähe
    for i, p in enumerate(hd.P):
        d = hm.at(p)
        if ear(p) < 0.3 and p[1] > pose.zchin + 0.03:
            if d < 0.004 or p[2] > 0.025 and p[1] > pose.zchin + 0.06:
                scalp.add(i)
            if d < -0.010:
                under.add(i)
    stages = {}
    cur = {id(pt): pt.F for pt in parts}
    for st, bud in BUDGET.items():
        cnt = {}
        for pt in parts:
            cnt[pt.name] = cnt.get(pt.name, 0) + len(cur[id(pt)])
        out = []
        for pt in parts:
            t = bud[pt.name] * len(cur[id(pt)]) / max(cnt[pt.name], 1)
            if pt.kind in (TOP, TOP2, BOTTOM) and st:              # verdeckte Lagen fallen in den Fernstufen weg, sie stießen sonst durch die Jacke
                lim = 0.0 if st == "_mid" or pt.kind == TOP else 0.16
                cur[id(pt)] = [f for f in cur[id(pt)] if max(pt.vis[i] for i in f[:3]) > lim]
            F = [] if t < 4 else cur[id(pt)] if len(cur[id(pt)]) <= t else decimate(pt.P, cur[id(pt)], pt.wt, int(t))
            if F:
                cur[id(pt)] = F
            out.append((pt, F))
        stages[st] = out
        print("  Stufe %-5s %5d Dreiecke" % (st or "nah", sum(len(F) for _, F in out)), {pt.name + str(pt.kind): len(F) for pt, F in out})
    meshes = []
    for st, out in stages.items():
        prims = []
        for mat, sel in (("Ped", lambda p: p.name not in ("hair", "lash", "fringe")), ("PedHair", lambda p: p.name in ("hair", "lash", "fringe"))) if st in ("", "_mid") else (("Ped", lambda p: True),):
            V, I, idx = [], [], {}
            for pt, F in out:
                if not sel(pt):
                    continue
                for f in F:
                    hairy = pt is hd and (sum(v in scalp for v in f[:3]) > 1 if st in ("_far", "_min") else all(v in under for v in f[:3]))
                    kind = HAIR if hairy else pt.kind
                    # Fernstufen: Hemd unter die Jacke zurücknehmen; die Kopfhaut trägt dort das Haar und wird wie die Karten beleuchtet
                    far = st not in ("", "_mid")
                    off = -0.015 if far and pt.kind == TOP2 else 0.0
                    for v, t in zip((f[0], f[1], f[2]), f[3:6]):
                        k = (id(pt), v, t, kind)
                        if k not in idx:
                            idx[k] = len(V)
                            n = unit(lerp3(pt.N[v], unit(sub(pt.P[v], (0.0, pose.zchin + 0.10, 0.012))), 0.55)) if hairy else pt.N[v]
                            V.append((add(pt.P[v], mul(n, off)), n, (pt.T[t][0] / N, pt.T[t][1] / N), (float(kind), 1.0 if hairy and far else pt.ao[v]), pt.G[v]))
                        I.append(idx[k])
            if I:
                prims.append((mat, V, I))
        meshes.append((name + st, prims))
    os.makedirs(TMP, exist_ok=True)
    with open(os.path.join(TMP, name + ".pkl"), "wb") as fh:
        pickle.dump((meshes, {q: bytes(a.p) for q, a in zip(("skin", "cloth", "hair"), tex.values())}, rig.names, rig.J), fh)
    for k, a in tex.items():
        a.save(os.path.join(TMP, "ped_%s.png" % k))
    write_glb(os.path.join(TMP, "ped_%s.glb" % name), rig, meshes, dict(zip(("skin", "cloth", "hair"), ("ped_" + k for k in tex))))
    print("  Ecken nah", sum(len(v) for _, v, _ in meshes[0][1]), "GLB %d kB" % (os.path.getsize(os.path.join(TMP, "ped_%s.glb" % name)) // 1024))


IMPORT = """[remap]

importer="texture"
type="CompressedTexture2D"

[deps]

source_file="res://assets/models/peds/%s"

[params]

compress/mode=2
compress/high_quality=true
compress/normal_map=2
compress/channel_pack=0
mipmaps/generate=true
mipmaps/limit=-1
roughness/mode=0
process/fix_alpha_border=false
process/premult_alpha=false
process/size_limit=0
detect_3d/compress_to=0
"""


def publish(names):
    """Fertige Dateien aus dem Zwischenordner ins Projekt legen"""
    for n in names:
        g = "ped_%s.glb" % n
        b = open(os.path.join(TMP, g), "rb").read()
        ex = next(q["extras"] for q in json.loads(b[20:20 + struct.unpack_from("<I", b, 12)[0]])["nodes"] if q.get("name") == "Armature")
        open(os.path.join(OUT, g), "wb").write(b)
        i = os.path.join(OUT, g + ".import")
        s = open(i).read().replace("meshes/generate_lods=true", "meshes/generate_lods=false")      # die Stufen sind schon gerechnet
        open(i, "w").write(s)
        for k in ("skin", "cloth", "hair"):
            t = ex[k] + ".png"
            open(os.path.join(OUT, t), "wb").write(open(os.path.join(TMP, t), "rb").read())
            if not os.path.exists(os.path.join(OUT, t + ".import")):
                open(os.path.join(OUT, t + ".import"), "w").write(IMPORT % t)
        print(n, ex)


# ---------------------------------------------------------------------------------------------- Vorschau
COL = {"frau1": {SKIN: (0.50, 0.29, 0.20), HAIR: (0.16, 0.09, 0.05), TOP: (0.10, 0.13, 0.08), BOTTOM: (0.05, 0.08, 0.16), SHOES: (0.12, 0.06, 0.03), ACC: (0.1, 0.06, 0.03), TOP2: (0.45, 0.43, 0.40)},
       "mann1": {SKIN: (0.42, 0.24, 0.16), HAIR: (0.05, 0.035, 0.025), TOP: (0.07, 0.10, 0.17), BOTTOM: (0.045, 0.045, 0.05), SHOES: (0.03, 0.02, 0.015), ACC: (0.10, 0.05, 0.02), TOP2: (0.5, 0.5, 0.5)}}


def posed(name, clip, t):
    """Knochenmatrizen (3 x 4, zeilenweise) aus der Armatur im Projekt für Bewegung und Zeitpunkt (Anteil der Länge)"""
    rig = Rig(name)
    j = rig.j
    tr = {i: [list(n.get("translation", (0, 0, 0))), list(n.get("rotation", (0, 0, 0, 1)))] for i, n in enumerate(j["nodes"])}
    a = next(a for a in j["animations"] if a["name"] == clip)
    for c in a["channels"]:
        k = {"translation": (0, 3), "rotation": (1, 4)}.get(c["target"]["path"])
        if not k:
            continue
        s = a["samplers"][c["sampler"]]
        T = struct.unpack("<%df" % j["accessors"][s["input"]]["count"], rig.view(s["input"]))
        W = struct.unpack("<%df" % (len(T) * k[1]), rig.view(s["output"]))
        q = t * T[-1]
        i = max(min(sum(1 for x in T if x <= q) - 1, len(T) - 2), 0)
        f = min(max((q - T[i]) / (T[i + 1] - T[i]), 0.0), 1.0) if len(T) > 1 else 0.0
        A, B = W[i * k[1]:(i + 1) * k[1]], W[(i + 1) * k[1]:(i + 2) * k[1]] if len(T) > 1 else W[:k[1]]
        g = -1.0 if k[1] == 4 and sum(x * y for x, y in zip(A, B)) < 0 else 1.0
        v = [x * (1 - f) + g * y * f for x, y in zip(A, B)]
        if k[1] == 4:
            l = math.sqrt(sum(x * x for x in v))
            v = [x / l for x in v]
        tr[c["target"]["node"]][k[0]] = v
    up = {c: i for i, n in enumerate(j["nodes"]) for c in n.get("children", [])}

    def world(i):
        (x, y, z, w), t = tr[i][1], tr[i][0]
        M = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), t[0]], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), t[1]],
             [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y), t[2]]]
        if i in up:
            P = world(up[i])
            M = [[sum(P[r][k] * M[k][c] for k in range(3)) + (P[r][3] if c == 3 else 0.0) for c in range(4)] for r in range(3)]
        return M
    ib = rig.view(j["skins"][0]["inverseBindMatrices"])
    out = {}
    for k, (n, i) in enumerate(zip(rig.names, j["skins"][0]["joints"])):
        m = struct.unpack_from("<16f", ib, 64 * k)
        W = world(i)
        out[n] = [[sum(W[r][q] * m[4 * c + q] for q in range(3)) + (W[r][3] if c == 3 else 0.0) for c in range(4)] for r in range(3)]
    return out


def picture(path, name, stage, cam, clip="", w=470, h=760, ss=2):
    """cam: Auge x y z, Ziel x y z, Bildwinkel. Grobe Annäherung an ped_real.gdshader: Sonne von vorn rechts, Himmelslicht, Verdeckung"""
    meshes, tex, _, _ = pickle.load(open(os.path.join(TMP, name + ".pkl"), "rb"))
    prims = dict(meshes)[name + stage]
    eye, tgt, fov = cam[:3], cam[3:6], cam[6]
    w, h = w * ss, h * ss
    if clip:
        M = posed(name, *(lambda q: (q[0], float(q[1])))(clip.split("@")))

        def move(v):
            m = [[sum(M[b][r][c] * x for b, x in v[4].items()) for c in range(4)] for r in range(3)]
            return (tuple(sum(m[r][c] * v[0][c] for c in range(3)) + m[r][3] for r in range(3)), unit([sum(m[r][c] * v[1][c] for c in range(3)) for r in range(3)])) + tuple(v[2:])
        prims = [(mat, [move(v) for v in V], I) for mat, V, I in prims]
    f = unit(sub(tgt, eye))
    r = unit(cross(f, (0.0, 1.0, 0.0)))
    u = cross(r, f)
    k = h / 2 / math.tan(math.radians(fov) / 2)
    Z = [9e9] * (w * h)
    B = bytearray(bytes((176, 170, 160)) * (w * h))
    sun = unit((0.5, 0.75, -0.65))
    lin = [(i / 255.0) ** 2.2 for i in range(256)]
    C = COL[name]
    for mat, V, I in prims:
        S = []
        for v in V:
            d = sub(v[0], eye)
            z = dot(d, f)
            S.append((w / 2 + dot(d, r) / z * k, h / 2 - dot(d, u) / z * k, z) if z > 0.05 else None)
        for t in range(0, len(I), 3):
            T = I[t:t + 3]
            q = [S[i] for i in T]
            if None in q:
                continue
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = q
            D = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(D) < 1e-7:
                continue
            a, b, c = (V[i] for i in T)
            part = int(a[3][0] + 0.5)
            e1, e2 = sub(b[0], a[0]), sub(c[0], a[0])
            du1, dv1, du2, dv2 = b[2][0] - a[2][0], b[2][1] - a[2][1], c[2][0] - a[2][0], c[2][1] - a[2][1]
            dt = du1 * dv2 - du2 * dv1
            tan = unit(mul(sub(mul(e1, dv2), mul(e2, dv1)), 1.0 / dt)) if abs(dt) > 1e-12 else (1.0, 0.0, 0.0)
            bit = unit(mul(sub(mul(e2, du1), mul(e1, du2)), 1.0 / dt)) if abs(dt) > 1e-12 else (0.0, 1.0, 0.0)
            for y in range(max(int(min(ay, by, cy)), 0), min(int(max(ay, by, cy)) + 1, h)):
                for x in range(max(int(min(ax, bx, cx)), 0), min(int(max(ax, bx, cx)) + 1, w)):
                    px, py = x + 0.5, y + 0.5
                    v = ((px - ax) * (cy - ay) - (cx - ax) * (py - ay)) / D
                    g = ((bx - ax) * (py - ay) - (px - ax) * (by - ay)) / D
                    e = 1.0 - v - g
                    if v < 0 or g < 0 or e < 0:
                        continue
                    iz = e / az + v / bz + g / cz
                    z = 1.0 / iz
                    if z >= Z[y * w + x]:
                        continue
                    e, v, g = e / az * z, v / bz * z, g / cz * z
                    uv = (e * a[2][0] + v * b[2][0] + g * c[2][0], e * a[2][1] + v * b[2][1] + g * c[2][1])
                    o = (min(max(int(uv[1] * N), 0), N - 1) * N + min(max(int(uv[0] * N), 0), N - 1)) * 4
                    n = unit([e * a[1][m] + v * b[1][m] + g * c[1][m] for m in range(3)])
                    ao = e * a[3][1] + v * b[3][1] + g * c[3][1]
                    if part in (SKIN, EYE, SHOES):
                        s = tex["skin"]
                        col = [lin[s[o + m]] for m in range(3)]
                        if part != EYE:
                            col = [q_ * 2.0 * l for q_, l in zip(C[part], col)]
                        br = s[o + 3] / 255.0 * 0.85
                        col = [m * (1 - br) + l * 0.7 * br for m, l in zip(col, C[HAIR])]
                    elif part == HAIR:
                        s = tex["hair"]
                        if mat == "PedHair" and s[o + 3] < 100:
                            continue
                        col = [l * ((s[o] / 128.0) ** 1.6 if mat == "PedHair" else 0.8) for l in C[HAIR]] if mat == "Ped" or uv[1] < 0.876 or uv[0] > 0.5 else [0.02] * 3
                    elif part == ACC:
                        col = C[ACC]
                    else:
                        s = tex["cloth"]
                        nx, ny = s[o] / 127.5 - 1.0, s[o + 1] / 127.5 - 1.0
                        n = unit(add(add(mul(tan, nx), mul(bit, -ny)), n))
                        ao *= 0.35 + 0.65 * s[o + 2] / 255.0
                        col = [l * (0.25 + 0.75 * (s[o + 3] / 128.0) ** 1.4) for l in C[part]]
                    if dot(n, f) > 0.0 and part not in (SKIN, EYE):
                        n = mul(n, -1.0)
                    li = max(dot(n, sun), 0.0) * 1.7 * min(ao * 1.6, 1.0) + ao * (0.55 + 0.30 * n[1])
                    Z[y * w + x] = z
                    B[(y * w + x) * 3:(y * w + x) * 3 + 3] = bytes(int(255 * min(max(m * li, 0.0), 1.0) ** (1 / 2.2)) for m in (col[2], col[1], col[0]))
    if ss == 2:                                                    # Kantenglättung: vier Bildpunkte mitteln
        w, h = w // 2, h // 2
        L = w * 6
        B = bytes((B[y * 2 * L + x * 6 + k] + B[y * 2 * L + x * 6 + 3 + k] + B[(y * 2 + 1) * L + x * 6 + k] + B[(y * 2 + 1) * L + x * 6 + 3 + k]) // 4
                  for y in range(h) for x in range(w) for k in range(3))
    st = w * 3 + (-w * 3 % 4)
    rows = b"".join(bytes(B[y * w * 3:(y + 1) * w * 3]) + b"\0" * (st - w * 3) for y in range(h - 1, -1, -1))
    open(path, "wb").write(b"BM" + struct.pack("<IHHI", 54 + len(rows), 0, 0, 54) + struct.pack("<IiiHHIIiiII", 40, w, h, 1, 24, 0, len(rows), 2835, 2835, 0, 0) + rows)


if __name__ == "__main__":
    if sys.argv[1] == "bau":
        for q in sys.argv[2:]:
            build(q)
    elif sys.argv[1] == "ablegen":
        publish(sys.argv[2:])
    else:
        picture(sys.argv[2], sys.argv[3], sys.argv[4] if sys.argv[4] != "nah" else "", list(map(float, sys.argv[5].split(","))), sys.argv[6] if len(sys.argv) > 6 else "")
