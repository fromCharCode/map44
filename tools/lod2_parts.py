"""Ergänzt Gebäudeteile, die in bereits gebauten Karten fehlen, und schreibt im selben Durchgang die Höhentabellen.

  python3 tools/lod2_parts.py verzeichnis <kartendaten/tiles> <arbeitsordner>
  python3 tools/lod2_parts.py sammeln <ordner_mit_lod2_zips> <kartendaten/tiles> <arbeitsordner> [--ohne datei ...] kachel ...
  python3 tools/lod2_parts.py bauen <kartendaten/tiles> <arbeitsordner> [--ohne datei ...]
  python3 tools/lod2_parts.py bericht <arbeitsordner>
  python3 tools/lod2_parts.py pruefen <kartendaten/tiles> <arbeitsordner> <landmarks.gd> [altstadt.gd ...]

Warum etwas fehlt: Ein Gebäude steht nur in einer LoD2-Kacheldatei, auch wenn es über deren Rand ragt. Bis Datenstand v20 las
build_city.py nur die Datei der eigenen Kachel und behielt nur Teile mit Lage in dieser Kachel. Teile jenseits der Grenze
baute deshalb niemand. Neue Karten brauchen die Ergänzung nicht (lod2.read_area liest die Nachbarn mit).

"verzeichnis" merkt sich die Kennungen aller Kacheln. "sammeln" liest LoD2-Kacheln einzeln (danach löschbar), nennt je
fehlendem Teil den Grund und hebt die Flächen echter Verluste auf. "bauen" erzeugt daraus Einträge mit denselben Feldern wie
city["buildings"] in godot/assets/models/facade/lod2_parts/<kachel>.json:
  {"stand": Datenstand, "teile": [Gebäudeteile], "frei": [Umrisse mit Höfen, in denen Bäume und Möbel verschwinden müssen],
   "durchfahrten": [wie city["passages"]: Fahrwege der Karte, die durch ein ergänztes Haus führen],
   "boden": [je ergänztem Teil auf dem Boden, das diese Kachel berührt, Außenring und Höfe, für Bodeneinteilung und Bewuchs]}
Ein Teil liegt in der Kachel, in der die übrigen Teile seines Hauses liegen. So bekommt das Haus im Spiel ein gemeinsames
Fassadenraster, und Aufsätze finden ihr Untergeschoss. Farbe, Stil und Baujahr kommen vom Haus selbst, bei ganz fehlenden
Häusern vom ähnlichsten Nachbarn.
Höhen: Die vorhandenen Teile eines Hauses stehen ohne Höhentabelle um deren Wert zu hoch. Ergänzte Teile solcher Häuser werden
genauso gespeichert und in die Tabelle eingetragen. Das Haus passt damit zusammen, ob die Tabelle gilt oder nicht.
--ohne nennt Dateien mit Kennungen, an deren Stelle eigene Modelle stehen, weitere stehen in overrides.json unter
"own_model_gid". Beim Bauen gilt eine Kennung mit Teilnummer für das ganze Haus: Ein fehlendes Teil trägt eine Nummer, die
in keiner dieser Listen stehen kann. "pruefen" sucht danach ergänzte Teile im Umkreis von 3 m um die Modelle und nennt
ausgelassene Teile, die kein Modell abdeckt.
"""
import array
import hashlib
import json
import math
import os
import re
import statistics
import struct
import sys

import lod2
import lod2_heights

BASE_HEIGHT = 112.77
ORIGIN_E, ORIGIN_N = 411000.0, 5656200.0
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "godot", "assets", "models", "facade", "lod2_parts")
# wie in build_city.py
SHAPE = {1000: "flat", 2100: "skillion", 3100: "gabled", 3200: "hipped", 3300: "hipped", 3400: "mansard", 3500: "mansard",
         3600: "hipped", 3700: "pyramidal", 3800: "hipped", 3900: "gabled", 4000: "hipped"}
BRIDGE, MAST = ("53001_1800", "51009_1700"), ("51002_1251", "51002_1260")
ROAD_KEYS = ("roads", "rails")
# Fahrwege auf den oberen Parkdecks des Einkaufszentrums an der Peschelstraße (OpenStreetMap: layer 1 und 2). Die Karte legt sie auf
# Straßenhöhe, dort gibt es keine Durchfahrt.
UPPER = {207467304, 207467306, 207467307, 207467314, 207467319, 207467321, 207467322, 207467324, 207882596, 207882597, 207882599, 207882600,
         207882601, 207882602, 207882603, 207882604, 207882605, 207467315, 207467320, 207882598}


def gid_of(pid):
    a, _, b = pid.rpartition("_")
    return a if a and b.isdigit() else pid


def rand(key):
    return int(hashlib.md5(key.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


# ---- Flächen in der Ebene ------------------------------------------------------------------------------------------------
def area(r):
    return sum(r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1] for i in range(len(r))) * 0.5


def inside(p, ring):
    x, y = p[0], p[1]
    hit = False
    for i in range(len(ring)):
        a, b = ring[i - 1], ring[i]
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]:
            hit = not hit
    return hit


def in_foot(p, rings):
    return inside(p, rings[0]) and not any(inside(p, h) for h in rings[1:])


def box(r):
    xs, ys = [p[0] for p in r], [p[1] for p in r]
    return min(xs), min(ys), max(xs), max(ys)


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy or 1.0)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def near_foot(p, rings, d):
    return in_foot(p, rings) or any(seg_dist(p, r[i - 1], r[i]) <= d for r in rings for i in range(len(r)))


def union(polys):
    """Grundfläche eines Teils: Gemeinsame Kanten benachbarter Flächen heben sich auf, der Rest wird zu Ringen verkettet.
    Bleibt etwas offen, gilt die größte Einzelfläche."""
    polys = [(e, h) for e, h in polys if len(e) >= 3 and abs(area(e)) > 0.05]
    if not polys:
        return None
    big = max(polys, key=lambda q: abs(area(q[0])))
    if len(polys) > 1:
        edges = {}
        for e, holes in polys:
            for r, sign in [(e, 1)] + [(h, -1) for h in holes]:
                r = [(round(p[0], 2), round(p[1], 2)) for p in r]
                if (area(r) > 0) != (sign > 0):
                    r.reverse()
                for i in range(len(r)):
                    a, b = r[i - 1], r[i]
                    if a == b:
                        continue
                    if (b, a) in edges:
                        del edges[(b, a)]
                    else:
                        edges[(a, b)] = True
        nxt, ok = {}, True
        for a, b in edges:
            ok = ok and a not in nxt
            nxt[a] = b
        rings = []
        while ok and nxt:
            s, c = nxt.popitem()
            r = [s]
            while c != s and c in nxt:
                r.append(c)
                c = nxt.pop(c)
            ok = c == s
            rings.append(r)
        outer = [r for r in rings if len(r) >= 3 and area(r) > 0]
        if ok and outer:
            e = max(outer, key=area)
            big = (e, [h for h in rings if len(h) >= 3 and area(h) < -0.3 and inside(h[0], e)])
    e, holes = big
    e = simplify(e)
    if len(e) < 3:
        return None
    # Außenring gegen, Höfe mit dem Uhrzeigersinn (Ost, Nord), wird unten beim Spiegeln nach z = -Nord passend gedreht
    e = e if area(e) > 0 else e[::-1]
    holes = [simplify(h) for h in holes]
    return [e] + [h if area(h) < 0 else h[::-1] for h in holes if len(h) >= 3 and abs(area(h)) > 0.3]


def simplify(ring, tol=0.1):
    r = [(p[0], p[1]) for i, p in enumerate(ring) if math.hypot(p[0] - ring[i - 1][0], p[1] - ring[i - 1][1]) > 0.01]
    if len(r) < 4:
        return r

    def dp(lst):
        if len(lst) < 3:
            return lst[:-1]
        k = max(range(1, len(lst) - 1), key=lambda i: seg_dist(lst[i], lst[0], lst[-1]))
        if seg_dist(lst[k], lst[0], lst[-1]) <= tol:
            return lst[:1]
        return dp(lst[:k + 1]) + dp(lst[k:])
    far = max(range(len(r)), key=lambda i: math.hypot(r[i][0] - r[0][0], r[i][1] - r[0][1]))
    return dp(r[:far + 1]) + dp(r[far:] + r[:1])


def center(rings):
    """Punkt sicher innerhalb der Fläche: Mitte des längsten Abschnitts auf waagerechten Schnitten."""
    x0, y0, x1, y1 = box(rings[0])
    best = (-1.0, ((x0 + x1) * 0.5, (y0 + y1) * 0.5))
    for f in (0.5, 0.35, 0.65, 0.2, 0.8):
        y = y0 + (y1 - y0) * f + 0.0007
        xs = sorted((b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0] for r in rings for a, b in zip(r, r[1:] + r[:1]) if (a[1] > y) != (b[1] > y))
        for a, b in zip(xs[0::2], xs[1::2]):
            if b - a > best[0] * (1.0 if f == 0.5 else 1.3):
                best = (b - a, ((a + b) * 0.5, y))
    return best[1]


def samples(rings):
    """Prüfpunkte in der Fläche, 20 bis 60 Stück."""
    x0, y0, x1, y1 = box(rings[0])
    st = max(0.25, math.sqrt(max(abs(area(rings[0])), 0.1) / 40.0))
    res, y = [], y0 + st * 0.5
    while y < y1:
        x = x0 + st * 0.5
        while x < x1:
            if in_foot((x, y), rings):
                res.append((x, y))
            x += st
        y += st
    return res or [center(rings)]


def triangulate(ext, holes):
    """Ohren abschneiden, Höfe vorher über eine Brücke anschließen. Liefert Punkttripel (3D) und die Flächennormale."""
    n = [0.0, 0.0, 0.0]
    for i in range(len(ext)):
        a, b = ext[i - 1], ext[i]
        n[0] += (a[1] - b[1]) * (a[2] + b[2])
        n[1] += (a[2] - b[2]) * (a[0] + b[0])
        n[2] += (a[0] - b[0]) * (a[1] + b[1])
    ax = max(range(3), key=lambda i: abs(n[i]))
    if abs(n[ax]) < 1e-6:
        return [], n
    u, v = [i for i in range(3) if i != ax]

    def cross(a, b, c):
        return (b[u] - a[u]) * (c[v] - a[v]) - (b[v] - a[v]) * (c[u] - a[u])

    def flat(r):
        return sum(r[i - 1][u] * r[i][v] - r[i][u] * r[i - 1][v] for i in range(len(r)))
    r = [tuple(p) for p in ext]
    if flat(r) < 0:
        r.reverse()
    for h in sorted(([tuple(p) for p in h] for h in holes if len(h) >= 3), key=lambda h: -max(p[u] for p in h)):
        if flat(h) > 0:
            h.reverse()
        i = max(range(len(h)), key=lambda i: h[i][u])
        cand = sorted(range(len(r)), key=lambda j: (r[j][u] - h[i][u]) ** 2 + (r[j][v] - h[i][v]) ** 2)

        def free(j):
            a, b = h[i], r[j]
            for q in (r, h):
                for k in range(len(q)):
                    c, d = q[k - 1], q[k]
                    if a in (c, d) or b in (c, d):
                        continue
                    if cross(a, b, c) * cross(a, b, d) < 0 and cross(c, d, a) * cross(c, d, b) < 0:
                        return False
            return True
        j = next((j for j in cand if free(j)), cand[0])
        r = r[:j + 1] + h[i:] + h[:i + 1] + r[j:]
    out, idx, guard = [], list(range(len(r))), 0
    while len(idx) > 3 and guard < len(idx):
        k = guard
        a, b, c = r[idx[k - 1]], r[idx[k]], r[idx[(k + 1) % len(idx)]]
        w = cross(a, b, c)
        ear = w > 1e-9 and not any(cross(a, b, p) > -1e-9 and cross(b, c, p) > -1e-9 and cross(c, a, p) > -1e-9
                                   for p in (r[q] for q in idx) if p not in (a, b, c))
        if ear or abs(w) <= 1e-9:
            if ear:
                out.append((a, b, c))
            idx.pop(k)
            guard = 0
        else:
            guard += 1
    if len(idx) == 3 and abs(cross(*(r[q] for q in idx))) > 1e-9:
        out.append(tuple(r[q] for q in idx))
    return out, n


def clip_above(poly, z):
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        if a[2] >= z:
            out.append(tuple(a))
        if (a[2] >= z) != (b[2] >= z):
            t = (z - a[2]) / (b[2] - a[2])
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z))
    return out


# ---- Verzeichnis und Sammeln -----------------------------------------------------------------------------------------------
def tile_of(e, n):
    return f"{int(e // 2000) * 2}_{int(n // 2000) * 2}"


def cmd_index(tiles, work):
    ids, double, marked = {}, [], 0
    for key in sorted(os.listdir(tiles)):
        txt = open(os.path.join(tiles, key, "city.json"), encoding="utf-8").read()
        txt = txt[txt.index('"buildings"'):txt.index('"roads"')]
        marked += txt.count('"open"')
        for pid in re.findall(r'"id": ?"(DESNAT\w+)"', txt):
            if pid in ids:
                double.append(pid)
            ids[pid] = key
    json.dump(ids, open(os.path.join(work, "verzeichnis.json"), "w"), separators=(",", ":"))
    print(f"{len(ids)} Teile in {len(set(ids.values()))} Kacheln, {len(double)} doppelt, Merkmal neuer Daten: {marked}")


def z_ref(p):
    zg = [q[2] for e, _ in p["ground"] for q in e]
    zw = [q[2] for e, _ in p["walls"] for q in e]
    zr = [q[2] for e, _ in p["roofs"] for q in e]
    return statistics.median(zg) if zg else (min(zw) if zw else (min(zr) if zr else None))


def houses(path):
    """Teile einer LoD2-Kachel, hausweise."""
    cur, lst = None, []
    for p in lod2.iter_tile(path):
        g = gid_of(p["id"])
        if g != cur and lst:
            yield cur, lst
            lst = []
        cur = g
        lst.append(p)
    if lst:
        yield cur, lst


def reason(p, foot, lift, key, tiles):
    """Warum ein Teil fehlt, und wo es liegt."""
    t = tile_of(*center(foot)) if foot else key
    e, n = (int(v) * 1000.0 for v in key.split("_"))
    bb = box(foot[0]) if foot else (e, n, e, n)
    cross = bb[0] < e or bb[1] < n or bb[2] > e + 2000.0 or bb[3] > n + 2000.0
    place = ("auf der Grenze" if cross else "innen") if t == key else "jenseits der Grenze" if t in tiles else "außerhalb der Karte"
    fn = p.get("function") or ""
    if fn.startswith(BRIDGE):
        return "Brücke", place
    if fn.startswith(MAST):
        return "Mast", place
    if not p["roofs"]:
        return "ohne Dach", place
    if foot is None or abs(area(foot[0])) < (1.0 if lift > 1.0 else 4.0):
        return "zu klein", place
    return "Verlust", place


def cmd_collect(zips, tiles, work, keys, skip):
    ids = json.load(open(os.path.join(work, "verzeichnis.json")))
    have, gids = set(os.listdir(tiles)), {gid_of(i) for i in ids}
    for key in keys:
        path = os.path.join(zips, f"lod2_33{key}_2_sn_citygml.zip")
        if not os.path.exists(path):
            print(key, "keine LoD2-Datei", flush=True)
            continue
        low, lost, why, count, partial = {}, [], {}, 0, set()
        for gid, lst in houses(path):
            count += len(lst)
            zs = {p["id"]: z_ref(p) for p in lst}
            low.update({k: v for k, v in zs.items() if v is not None})
            miss = [p for p in lst if p["id"] not in ids]
            if not miss:
                continue
            g0 = min((z for p in lst if (z := zs[p["id"]]) is not None and not (p.get("function") or "").startswith(BRIDGE)), default=0.0)
            low_id = min(((z, p["id"]) for p in lst if (z := zs[p["id"]]) is not None and not (p.get("function") or "").startswith(BRIDGE)), default=(0.0, ""))[1]
            feet = {p["id"]: union(p["ground"] or p["roofs"]) for p in lst}
            for p in miss:
                foot, z = feet[p["id"]], zs[p["id"]]
                lift = (z or 0.0) - g0
                w, place = why[p["id"]] = reason(p, foot, lift, key, have)
                if w != "Verlust" or place == "außerhalb der Karte":
                    continue
                cov = 1.0
                if lift > 1.0:
                    under = [feet[q["id"]] for q in lst if zs[q["id"]] is not None and zs[q["id"]] < z - 0.5 and feet[q["id"]]]
                    pts = samples(foot)
                    cov = sum(any(in_foot(s, f) for f in under) for s in pts) / len(pts)
                partial.add(gid)
                lost.append({"id": p["id"], "fn": p.get("function") or "", "st": p.get("storeys"), "rt": p["roof_type"], "z": round(z, 2),
                             "lift": round(lift, 2), "z0": round(g0, 2), "low": low_id, "cov": round(cov, 2), "foot": [[[round(v, 2) for v in q] for q in r] for r in foot],
                             "roofs": [[[[round(v, 2) for v in q] for q in r] for r in [e] + h] for e, h in p["roofs"]],
                             "walls": [[[round(v, 2) for v in q] for q in e] for e, _ in p["walls"]]})
        known = {k: v for k, v in why.items() if gid_of(k) in gids}
        json.dump({"teile": count, "gesehen": sorted(k for k in low if "_" in k and gid_of(k) in gids), "grund": why, "fehlt": lost},
                  open(os.path.join(work, key + ".json"), "w"), separators=(",", ":"))
        # Häuser mit ergänzten Teilen kommen immer in die Höhentabelle, sonst stünden Alt und Neu um bis zu 0,6 m versetzt
        lod2_heights.table(key, low, tiles, skip, {g for g in partial if g in gids})
        print(f"{key}: {count} Teile, {len(why)} fehlen, davon {len(known)} an vorhandenen Häusern, {len(lost)} echte Verluste", flush=True)


# ---- Bauen -----------------------------------------------------------------------------------------------------------------
class Map:
    """Kartendaten der gerade gebrauchten Kacheln, höchstens vier zugleich im Speicher."""

    def __init__(self, tiles):
        self.tiles, self.city, self.dem = tiles, {}, {}

    def get(self, key):
        if key not in self.city:
            path = os.path.join(self.tiles, key, "city.json")
            if not os.path.exists(path):
                return None
            while len(self.city) >= 4:
                self.city.pop(next(iter(self.city)))
            c = json.load(open(path, encoding="utf-8"))
            blds = [b for b in c["buildings"] if b["rings"] and len(b["rings"][0]) >= 3]
            for b in blds:
                b["_bb"] = box(b["rings"][0])
            roads = [[(p[0], p[1]) for p in r["pts"]] for k in ROAD_KEYS for r in c.get(k, []) if isinstance(r, dict) and r.get("pts")]
            drive = [(r["pts"], r["width"]) for r in c["roads"] if not r.get("bridge") and len(r["pts"]) > 1 and r["id"] not in UPPER]
            objs = {k: [(o[0], o[1]) for o in c.get(k, [])] for k in ("trees", "lamps", "props", "parked", "tram_poles", "signals")}
            for k, i in (("furniture", 1), ("signs", 2), ("litter", 1), ("boards", 1)):
                objs[k] = [(o[i], o[i + 1]) for o in c.get("life", {}).get(k, [])]
            self.city[key] = {"blds": blds, "roads": roads, "drive": drive, "objs": objs}
        return self.city[key]

    def ground(self, x, z):
        e, n = x + ORIGIN_E, ORIGIN_N - z
        key = tile_of(e, n)
        if key not in self.dem:
            path = os.path.join(self.tiles, key, "terrain.f32")
            if not os.path.exists(path):
                return None
            while len(self.dem) >= 3:
                self.dem.pop(next(iter(self.dem)))
            a = array.array("f")
            with open(path, "rb") as f:
                a.frombytes(f.read())
            self.dem[key] = a
        a, (te, tn) = self.dem[key], (int(v) * 1000.0 for v in key.split("_"))
        w = int(math.isqrt(len(a)))
        c, r = min(max(e - te - 0.5, 0.0), w - 1.001), min(max(tn + 2000.0 - n - 0.5, 0.0), w - 1.001)
        c0, r0 = int(c), int(r)
        i, fc, fr = r0 * w + c0, c - c0, r - r0
        return (a[i] * (1 - fc) + a[i + 1] * fc) * (1 - fr) + (a[i + w] * (1 - fc) + a[i + w + 1] * fc) * fr


def pitched(b):
    ys = b["roof"][1::3]
    return bool(ys) and max(ys) - min(ys) > 1.0


def grown(bb, d):
    return bb[0] - d, bb[1] - d, bb[2] + d, bb[3] + d


def cut(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def build(m, p, house, around):
    """Ein Teil mit den Feldern aus build_city.build_buildings_lod2. house = vorhandene Teile desselben Hauses, around = alle
    Teile der Umgebung. Koordinaten ab hier x = Ost, z = -Nord."""
    def loc(q):
        return round(q[0] - ORIGIN_E, 2), round(ORIGIN_N - q[1], 2)
    foot = [[loc(q) for q in r] for r in p["foot"]]
    # Spiegeln dreht den Umlauf. In den Kartendaten liegt der Außenring dort positiv, Höfe negativ
    foot = [r if (area(r) > 0) == (i == 0) else r[::-1] for i, r in enumerate(foot)]
    ring, mid = foot[0], center(foot)
    pts = []
    for i in range(len(ring)):
        a, b = ring[i - 1], ring[i]
        k = min(max(int(math.ceil(math.dist(a, b) / 6.0)), 2), 40)
        pts += [(a[0] + (b[0] - a[0]) * t / k, a[1] + (b[1] - a[1]) * t / k) for t in range(k)]
    gr = [g for q in pts if (g := m.ground(*q)) is not None]
    corner = [g for q in ring + [mid] if (g := m.ground(*q)) is not None]
    if not gr or not corner:
        return None, "ohne Gelände"
    gmin, gmed, gmax = min(gr), statistics.median(corner), max(gr)
    zref = p["z"]
    zs = [q[2] for r in p["roofs"] for q in r[0]]
    roof_min, roof_max = min(zs), max(zs)
    eave, ridge = max(2.4, roof_min - zref), roof_max - roof_min
    shape = SHAPE.get(p["rt"], "gabled" if ridge > 1.5 else "flat") if ridge >= 1.0 else "flat"

    def way():
        bb = box(ring)
        for key in {tile_of(q[0] + ORIGIN_E, ORIGIN_N - q[1]) for q in ring}:
            for line in (m.get(key) or {"roads": []})["roads"]:
                for a, b in zip(line, line[1:]):
                    if not cut((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]) + 0.01, max(a[1], b[1]) + 0.01), bb):
                        continue
                    k = max(int(math.dist(a, b)), 1)
                    if any(in_foot((a[0] + (b[0] - a[0]) * t / k, a[1] + (b[1] - a[1]) * t / k), foot) for t in range(k + 1)):
                        return True
        return False
    stacked, elevated = p["lift"] > 1.0, False
    ref, base, top_z = gmed, gmin - 0.4, zref - BASE_HEIGHT
    if stacked:
        ref = base = top_z
        if p["cov"] < 0.5:
            elevated = top_z - gmax >= 2.6 and way()
            if not elevated:
                stacked, base = False, gmin - 0.4      # wie build_city.py: Wände bis zum Boden statt schwebend
    elif top_z >= gmax + 2.6 and way():
        elevated, ref, base = True, top_z, top_z
    elif top_z > gmed + 1.0 and any(not b["stacked"] and abs(b["ref"] - top_z) < 0.4 for b in house):
        ref = top_z                                    # Terrasse, die im Gelände fehlt
    zrel = ref + BASE_HEIGHT
    if abs(zrel - zref) > 8.0 or eave + zref - zrel < 2.0:
        zrel = zref
    eave += zref - zrel

    tris = []
    for r in p["roofs"]:
        ts, n = triangulate(r[0], r[1:])
        nl = (n[0], n[2], -n[1])
        if nl[1] < -0.05 * math.hypot(*nl):
            nl = tuple(-v for v in nl)
        for t in ts:
            a, b, c = ((loc(q)[0], q[2] - zrel, loc(q)[1]) for q in t)
            u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
            cr = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
            if -sum(cr[i] * nl[i] for i in range(3)) < 0:
                b, c = c, b
            for q in (a, b, c):
                tris += [q[0], round(q[1], 2), q[2]]
    if len(tris) < 9:
        return None, "ohne Dach"
    if elevated:
        for a, b, c in triangulate([(q[0], q[1], 0.0) for q in ring], [])[0]:
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0:
                b, c = c, b
            for q in (a, b, c):
                tris += [q[0], 0.0, q[1]]
    gables = []
    zc = zrel + eave + 0.05
    for w in p["walls"]:
        if max(q[2] for q in w) <= zc + 0.1:
            continue
        cl = clip_above(w, zc)
        ts, n = triangulate(cl, []) if len(cl) >= 3 else ([], (0, 0, 0))
        ln = math.hypot(n[0], n[1])
        if ln < 1e-6:
            continue
        for t in ts:
            gables += [round(n[0] / ln, 3), round(-n[1] / ln, 3)]
            for q in t:
                gables += [loc(q)[0], round(q[2] - zrel, 2), loc(q)[1]]

    # Brandwände: Kante, vor der zur Hälfte ein bodenstehendes Teil steht (0,3 m davor, 0,35 m Fangweite)
    party = []
    if not stacked and not elevated:
        near = [b for b in around if not b["stacked"] and not b["elev"] and b["id"] != p["id"] and (b["eave"] >= 2.5 or pitched(b)) and cut(grown(b["_bb"], 1.0), box(ring))]
        for i in range(len(ring)):
            a, b = ring[i], ring[(i + 1) % len(ring)]
            ln = math.dist(a, b)
            if ln < 2.0:
                continue
            nx, nz = (b[1] - a[1]) / ln * 0.3, -(b[0] - a[0]) / ln * 0.3
            q = [(a[0] + (b[0] - a[0]) * (t + 0.5) / 12 + nx, a[1] + (b[1] - a[1]) * (t + 0.5) / 12 + nz) for t in range(12)]
            if sum(any(near_foot(s, o["rings"], 0.35) for o in near) for s in q) >= 6:
                party.append([round((a[0] + b[0]) * 0.5, 2), round((a[1] + b[1]) * 0.5, 2)])

    rinfo, size = None, abs(area(ring))
    w, h, c, u = min_rect(ring)
    if shape in ("gabled", "hipped") and size > 0.72 * w * h and ridge >= 2.0 and size >= 12:
        rinfo = {"c": [round(v, 2) for v in c], "u": [round(v, 3) for v in u], "L": round(w, 2), "S": round(h, 2), "rh": round(ridge, 2), "shape": shape}

    # Aussehen: vom Haus selbst, sonst vom ähnlichsten Nachbarn
    if house:
        like = min(house, key=lambda b: (b["stacked"] != stacked, math.dist(b["pos"], mid)))
    else:
        cand = [b for b in around if not b["stacked"] and not b["elev"] and not b["dk"] and not b["name"]]
        like = min(cand, default=None, key=lambda b: abs(math.log(max(b["eave"], 1) / eave)) * 3 + abs(math.log(max(abs(area(b["rings"][0])), 1) / size)) + math.dist(b["pos"], mid) / 60 + 2 * (pitched(b) != (shape != "flat")))
        if like is None:
            return None, "ohne Vorbild"
    key, flat = p["id"], shape == "flat"
    roofs = [b["roof_col"] for b in house if pitched(b) != flat]
    if roofs:
        roof_col = max(sorted(set(roofs)), key=roofs.count)
    elif flat:
        g = 0.30 + 0.16 * rand(key + "r")
        roof_col = "#%02x%02x%02x" % (int(g * 255), int(g * 252), int(g * 247))
    else:
        near = [b["roof_col"] for b in sorted(around, key=lambda b: math.dist(b["pos"], mid)) if pitched(b)]
        roof_col = near[0] if near else "#7a4a3a"
    kind = like["kind"] if house else ("commercial" if p["fn"].startswith("31001_2") else "public" if p["fn"].startswith("31001_3") else "yes")
    b = {"id": key, "rings": [[list(q) for q in r] for r in foot], "base": round(base, 2), "ref": round(ref, 2), "elev": elevated, "stacked": stacked,
         "gid": gid_of(key), "eave": round(eave, 2), "min_h": 0.0, "levels": int(p["st"] or 0) or max(1, round(eave / 3.2)), "wall": like["wall"],
         "roof_col": roof_col, "roof": tris, "top": [], "kind": kind, "style": like["style"], "rinfo": rinfo, "lod2": True, "gables": gables,
         "name": like["name"] if house else "", "pos": [round(v, 2) for v in mid], "hn": "", "pw": party, "dk": like["dk"] if house else None,
         "era": like.get("era", 0), "yr": like.get("yr", 0)}
    for k in ("wall_osm", "plain"):
        if house and like.get(k):
            b[k] = True
    if elevated:
        b["open"] = True               # geprüfter Überbau: BuildingFix lässt ihn unten offen
    return b, ""


def as_stored(b, p, house, shifts):
    """Ein Teil so ablegen, wie die Karte seine Geschwister führt: um den Fehler der Höhentabelle zu hoch. Liefert den Fehler in m."""
    if p["lift"] > 1.0:
        # Aufsätze stehen in der Karte auf der Bezugshöhe des untersten Teils und teilen dessen Fehler
        low = next((o for o in house if o["id"] == p["low"]), None)
        err = low["ref"] - (p["z0"] - BASE_HEIGHT) if low else shifts.get(p["low"], 0.0)
    else:
        # Die Karte misst die Traufe ab der Unterkante. build() hat das berichtigt, wo ein Raum übrig bleibt
        err = max(2.4, min(q[2] for r in p["roofs"] for q in r[0]) - p["z"]) - b["eave"]
    if not 0.02 <= abs(err) <= lod2_heights.MAX_ERR:
        return 0.0
    if b["stacked"]:
        b["ref"], b["base"] = round(b["ref"] + err, 2), round(b["base"] + err, 2)
        return err
    if b["eave"] < 2.2:
        return 0.0                 # BuildingFix._heights lässt so niedrige Teile stehen
    b["eave"] = round(b["eave"] + err, 2)
    b["roof"][1::3] = [round(v + err, 2) for v in b["roof"][1::3]]
    for i in range(0, len(b["gables"]) - 10, 11):
        for k in (3, 6, 9):
            b["gables"][i + k] = round(b["gables"][i + k] + err, 2)
    return err


def drive_throughs(m, parts):
    """Durchfahrten durch ergänzte Häuser, Regel wie in build_city.build_passages für Wege ohne Kennzeichnung: Ein Fahrweg, der
    mindestens 2 m weit durch den Baukörper läuft, bekommt eine Öffnung. Sonst führen Autos und Zufahrten in die Wand."""
    res, seen, groups = [], set(), {}
    for b in parts:
        if not b["stacked"] and not b["elev"]:
            groups.setdefault(b["gid"], []).append(b)
    for lst in groups.values():
        bbs = [b["_bb"] for b in lst]
        bb = min(v[0] for v in bbs), min(v[1] for v in bbs), max(v[2] for v in bbs), max(v[3] for v in bbs)

        def within(q):
            return any(in_foot(q, b["rings"]) for b in lst)

        def edge(out, ins):
            for _ in range(5):
                c = [(u + v) * 0.5 for u, v in zip(out, ins)]
                out, ins = (out, c) if within(c) else (c, ins)
            return ins
        for key in sorted({tile_of(q[0] + ORIGIN_E, ORIGIN_N - q[1]) for b in lst for q in b["rings"][0]}):
            for line, width in (m.get(key) or {"drive": []})["drive"]:
                if not cut(box(line), bb):
                    continue
                pts = []                                       # Stützpunkte alle 0,5 m, Knicke des Wegs mit Merkmal
                for a, b in zip(line, line[1:]):
                    k = max(int(math.dist(a[:2], b[:2]) / 0.5), 1)
                    pts += [([a[i] + (b[i] - a[i]) * t / k for i in range(3)], t == 0) for t in range(k)]
                pts.append((list(line[-1][:3]), True))
                on = [within(q) for q, _ in pts]
                i = 0
                while i < len(pts):
                    if not on[i]:
                        i += 1
                        continue
                    j = i
                    while j + 1 < len(pts) and on[j + 1]:
                        j += 1
                    first = edge(pts[i - 1][0], pts[i][0]) if i else pts[i][0]
                    last = edge(pts[j + 1][0], pts[j][0]) if j + 1 < len(pts) else pts[j][0]
                    way = [first] + [q for q, corner in pts[i + 1:j] if corner] + [last]
                    ln = sum(math.dist(a[:2], b[:2]) for a, b in zip(way, way[1:]))
                    mark = tuple(sorted((round(q[0]), round(q[1])) for q in (first, last)))
                    ramp = ln > 20.0 and math.dist(first[:2], last[:2]) < 1.0         # Wendelrampe im Parkhaus, kein Weg hindurch
                    if ln >= 2.0 and mark not in seen and not ramp:
                        seen.add(mark)
                        crossed = [b for b in lst if any(near_foot(q, b["rings"], 0.6) for q, _ in pts[i:j + 1])]
                        eave = max(b["eave"] for b in crossed)
                        mid = pts[(i + j) // 2][0]
                        owner = next((b["id"] for b in crossed if in_foot(mid, b["rings"])), crossed[0]["id"])
                        h = min(max(4.2, min(0.2 * eave, 6.0)), max(eave - 1.0, 2.2))
                        res.append({"b": owner, "bs": [b["id"] for b in crossed], "w": round(min(max(width, 2.4), 7.5), 2), "h": round(h, 2),
                                    "pts": [[round(q[0], 2), round(q[1], 2), round(g if (g := m.ground(q[0], q[1])) is not None else q[2], 2)] for q in way]})
                    i = j + 1
    # Wege sind an der Kachelgrenze geteilt: Stücke, die sich berühren, zu einer Durchfahrt verbinden
    i = 0
    while i < len(res):
        a = res[i]
        for b in res[i + 1:]:
            if gid_of(a["b"]) != gid_of(b["b"]) or a["w"] != b["w"]:
                continue
            pa, pb = min(((u, v) for u in (a["pts"], a["pts"][::-1]) for v in (b["pts"], b["pts"][::-1])), key=lambda q: math.dist(q[0][-1][:2], q[1][0][:2]))
            if math.dist(pa[-1][:2], pb[0][:2]) < 0.3:
                a["pts"], a["bs"], a["h"] = pa + pb[1:], sorted(set(a["bs"] + b["bs"])), min(a["h"], b["h"])
                res.remove(b)
                break
        else:
            i += 1
    return res


def cmd_ways(tiles, keys):
    """Durchfahrten einzelner Kacheln neu bestimmen, ohne die Teile neu zu bauen"""
    m = Map(tiles)
    for key in keys:
        path = os.path.join(OUT, key + ".json")
        d = json.load(open(path, encoding="utf-8"))
        for b in d["teile"]:
            b["_bb"] = box(b["rings"][0])
        old, d["durchfahrten"] = len(d["durchfahrten"]), drive_throughs(m, d["teile"])
        for b in d["teile"]:
            del b["_bb"]
        with open(path + ".neu", "w", encoding="utf-8") as f:
            f.write(json.dumps(d, ensure_ascii=False, separators=(",", ":")))
        os.replace(path + ".neu", path)
        print(f"{key}: {old} -> {len(d['durchfahrten'])} Durchfahrten, zusammen {sum(math.dist(a[:2], b[:2]) for w in d['durchfahrten'] for a, b in zip(w['pts'], w['pts'][1:])):.0f} m")


def min_rect(ring):
    """Kleinstes umschließendes Rechteck: lange Seite, kurze Seite, Mitte, Richtung der langen Seite."""
    best = None
    for i in range(len(ring)):
        a, b = ring[i - 1], ring[i]
        ln = math.dist(a, b)
        if ln < 0.05:
            continue
        ux, uz = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
        s, t = [p[0] * ux + p[1] * uz for p in ring], [-p[0] * uz + p[1] * ux for p in ring]
        w, h = max(s) - min(s), max(t) - min(t)
        if best is None or w * h < best[0]:
            cs, ct = (max(s) + min(s)) * 0.5, (max(t) + min(t)) * 0.5
            c, u = (cs * ux - ct * uz, cs * uz + ct * ux), (ux, uz)
            best = (w * h, w, h, c, u) if w >= h else (w * h, h, w, c, (-uz, ux))
    return best[1:]


def cmd_build(tiles, work, skip):
    ov = os.path.join(os.path.dirname(os.path.abspath(__file__)), "overrides.json")
    own_model = set(json.load(open(ov, encoding="utf-8")).get("own_model_gid", []))
    skip = {gid_of(k) for k in skip}
    ids = json.load(open(os.path.join(work, "verzeichnis.json")))
    home = {}
    for i, t in ids.items():
        home.setdefault(gid_of(i), t)
    stand = "data-v20"
    ver = os.path.join(os.path.dirname(os.path.normpath(tiles)), "VERSION")
    if os.path.exists(ver):
        stand = open(ver).read().strip()
    todo, notes = {}, {}
    for f in sorted(os.listdir(work)):
        if not re.fullmatch(r"\d+_\d+\.json", f):
            continue
        for p in json.load(open(os.path.join(work, f)))["fehlt"]:
            g = gid_of(p["id"])
            # Ganz fehlende Häuser kommen auch dann dazu, wenn ein Modell vorgesehen ist: Bis es steht, vertritt der vermessene
            # Baukörper es, danach blendet Landmarks.filter_buildings ihn über remove_gid aus
            if g in own_model or g in skip and g in home:
                notes[p["id"]] = "eigenes Modell"
            elif p["id"] in ids:
                notes[p["id"]] = "schon vorhanden (Kennung)"
            else:
                c = center(p["foot"])
                todo.setdefault(home.get(g) or tile_of(*c), {})[p["id"]] = p
    m, out, free, soil, stats, shifts = Map(tiles), {}, {}, {}, {}, {}

    def ground_plan(rings, keys):
        """Umriss in jede berührte Kachel eintragen und zählen, was dort im Haus stünde."""
        for k in sorted(keys):
            c = m.get(k)
            if not c:
                continue
            soil.setdefault(k, []).append(rings)
            n = {a: v for a, lst in c["objs"].items() if (v := sum(in_foot(o, rings) for o in lst))}
            if n:
                free.setdefault(k, []).append(rings)
                for a, v in n.items():
                    stats[a] = stats.get(a, 0) + v
    for key in sorted(todo):
        # unterstes Teil zuerst: Aufsätze übernehmen dessen Höhenfehler
        for pid, p in sorted(todo[key].items(), key=lambda q: (gid_of(q[0]), q[1]["lift"])):
            c = center(p["foot"])
            x, z = c[0] - ORIGIN_E, ORIGIN_N - c[1]
            keys = {key, tile_of(*c)} | {tile_of(q[0], q[1]) for q in p["foot"][0]}
            bb = grown(box([(q[0] - ORIGIN_E, ORIGIN_N - q[1]) for q in p["foot"][0]]), 60.0)
            around = [b for k in sorted(keys) if m.get(k) for b in m.get(k)["blds"] if cut(b["_bb"], bb)]
            own = (m.get(key) or {"blds": []})["blds"]
            house = [b for b in own if b["gid"] == gid_of(pid)]
            around = around or own
            b, why = build(m, p, house, around)
            if b is None:
                notes[pid] = why
                continue
            err = as_stored(b, p, house, shifts) if house else 0.0
            # Doppelt? Anderes Haus auf derselben Fläche, oder ein Teil desselben Hauses mit gleicher Fläche und Höhe
            pts = samples(b["rings"])
            top, clash = b["ref"] + b["eave"], None
            for o in around:
                if o["stacked"] != b["stacked"] or not cut(o["_bb"], box(b["rings"][0])):
                    continue
                part = sum(in_foot(s, o["rings"]) for s in pts) / len(pts)
                if part > (0.3 if o["gid"] != b["gid"] else 0.6) and (o["gid"] != b["gid"] or abs(o["ref"] + o["eave"] - top) < 1.0):
                    clash = o["id"]
                    break
            if clash:
                notes[pid] = "schon vorhanden (Grundriss von %s)" % clash
                continue
            notes[pid] = "ergänzt" if house else "ergänzt (ganzes Haus)"
            if err:
                shifts[pid] = err
            out.setdefault(key, []).append(b)
            b["_bb"] = box(b["rings"][0])
            if not b["stacked"] and not b["elev"]:
                ground_plan(b["rings"], keys)
    ways = {key: drive_throughs(m, lst) for key, lst in sorted(out.items())}
    # Brandwände der ergänzten Teile untereinander kennt der Lauf oben nicht: _edges in building_fix.gd rechnet sie je Haus
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        os.remove(os.path.join(OUT, f))
    size = 0
    for key in sorted(set(out) | set(soil)):
        lst = [{k: v for k, v in b.items() if k != "_bb"} for b in out.get(key, [])]
        txt = json.dumps({"stand": stand, "teile": lst, "frei": free.get(key, []), "durchfahrten": ways.get(key, []), "boden": soil.get(key, [])}, ensure_ascii=False, separators=(",", ":"))
        open(os.path.join(OUT, key + ".json"), "w", encoding="utf-8").write(txt)
        size += len(txt)
        # Fehler der ergänzten Teile in die Höhentabelle der Kachel, damit sie mit ihren Geschwistern geschaltet werden
        add = {b["id"].removeprefix("DESNAT"): round(shifts[b["id"]] * 100) for b in lst if b["id"] in shifts}
        path = os.path.join(lod2_heights.OUT, key + ".json")
        if add:
            tab = json.load(open(path)) if os.path.exists(path) else {}
            os.makedirs(lod2_heights.OUT, exist_ok=True)
            json.dump(tab | add, open(path, "w"), separators=(",", ":"), sort_keys=True)
    json.dump(notes, open(os.path.join(work, "ergebnis.txt"), "w"), ensure_ascii=False, indent=0, sort_keys=True)
    print(f"{sum(map(len, out.values()))} Teile in {len(out)} Kacheln ergänzt, {size / 1e6:.1f} MB, {sum(map(len, ways.values()))} Durchfahrten, in den Umrissen standen: {stats or 'nichts'}")


def cmd_report(work):
    """Unvollständige Häuser vorher und nachher, die Fälle im Kachelinneren einzeln mit Grund."""
    ids = json.load(open(os.path.join(work, "verzeichnis.json")))
    done = json.load(open(os.path.join(work, "ergebnis.txt"))) if os.path.exists(os.path.join(work, "ergebnis.txt")) else {}
    gids, why, seen, art, read = {}, {}, set(), {}, set()
    for i in ids:
        gids.setdefault(gid_of(i), []).append(i)
    for f in os.listdir(work):
        if re.fullmatch(r"\d+_\d+\.json", f):
            d = json.load(open(os.path.join(work, f)))
            why.update(d["grund"])
            seen.update(d["gesehen"])
            read.add(f[:-5])
    before, after, inner, gaps = set(), set(), {}, {}
    for i, w in why.items():
        g, (w, place) = gid_of(i), w
        k = (w, place, "Haus teilweise da" if g in gids else "Haus fehlt ganz")
        art[k] = art.get(k, 0) + 1
        if g in gids and w == "Verlust" and place != "außerhalb der Karte":
            before.add(g)
            if not done.get(i, "").startswith("ergänzt"):
                after.add(g)
        if g in gids and place == "innen":
            inner.setdefault(g, []).append((i, w))
    for g, lst in gids.items():
        if ids[lst[0]] not in read:
            continue
        no = {int(i.rsplit("_", 1)[1]) for i in lst if i != g}
        for k in set(range(max(no) + 1)) - no if no else ():
            i = f"{g}_{k}"
            if i not in why:
                gaps[i] = "Lücke in der Zählung" if i not in seen else "ungeklärt"
    print("Fehlende Teile nach Grund:", *(f"\n  {n:5d}  " + ", ".join(k) for k, n in sorted(art.items(), key=lambda q: -q[1])))
    print(f"Unvollständige Häuser: vorher {len(before)}, nachher {len(after)}")
    print("Ergebnis:", {k: sum(re.sub(r" von \S+", "", v) == k for v in done.values()) for k in {re.sub(r" von \S+", "", v) for v in done.values()}})
    print(f"Lücken in der Nummerierung ohne Eintrag oben: {len(gaps)}", {v: list(gaps.values()).count(v) for v in set(gaps.values())})
    print("Kachelinneres, Häuser mit fehlenden Teilen:")
    for g, lst in sorted(inner.items()):
        print(" ", g, ids[gids[g][0]], ", ".join(f"{i[len(g):] or 'Hauptteil'} {w}{' -> ' + done[i] if i in done else ''}" for i, w in lst))


    high = {}
    for f in sorted(os.listdir(work)):
        for p in json.load(open(os.path.join(work, f)))["fehlt"] if re.fullmatch(r"\d+_\d+\.json", f) else ():
            c, top = center(p["foot"]), max(q[2] for r in p["roofs"] for q in r[0]) - p["z0"]
            h = high.setdefault(gid_of(p["id"]), [0.0, c, 0, set()])
            h[0], h[1], h[2] = max(h[0], top), c if top > h[0] else h[1], h[2] + 1
            h[3].add(done.get(p["id"], "nicht gebaut"))
    print("Fehlende Teile über 30 m Höhe, gemessen ab dem Fuß des Hauses (Lage des höchsten Teils):")
    for g, (top, c, n, how) in sorted(high.items(), key=lambda q: -q[1][0]):
        if top > 30:
            print(f"  {g}: {top:.1f} m, {n} Teile, x {c[0] - ORIGIN_E:.0f} z {ORIGIN_N - c[1]:.0f}, {', '.join(sorted(how))}")
    whole = {}
    for f in sorted(os.listdir(OUT)) if os.path.isdir(OUT) else ():
        for b in json.load(open(os.path.join(OUT, f), encoding="utf-8"))["teile"]:
            if done.get(b["id"]) == "ergänzt (ganzes Haus)":
                h = whole.setdefault(b["gid"], {"m2": 0.0, "teile": 0, "fuß": b["ref"], "oben": -1e9, "pos": b["pos"], "kachel": f[:-5]})
                h["teile"] += 1
                h["m2"] += 0.0 if b["stacked"] else abs(area(b["rings"][0]))
                h["fuß"], h["oben"] = min(h["fuß"], b["ref"]), max(h["oben"], b["ref"] + max(b["roof"][1::3]))
                h["hoch"] = h["oben"] - h["fuß"]          # Aufsätze zählen mit: Türme bestehen aus gestapelten Teilen
    print(f"Ganz fehlende Häuser, jetzt ergänzt: {len(whole)}, davon {sum(h['m2'] > 1000 or h['hoch'] > 15 for h in whole.values())} über 1000 m² oder über 15 m. Die größten (Lage im Spiel x, z und in UTM33 Ost, Nord):")
    for n, (g, h) in enumerate(sorted(whole.items(), key=lambda q: -q[1]["m2"])):
        x, z = h["pos"]
        if n == 5:
            print("Alle weiteren über 1000 m² oder über 15 m Höhe:")
        if n < 5 or h["m2"] > 1000 or h["hoch"] > 15:
            print(f"  {g} in {h['kachel']}: {h['m2']:.0f} m², {h['hoch']:.1f} m hoch, {h['teile']} Teile, x {x:.0f} z {z:.0f}, {x + ORIGIN_E:.0f} {ORIGIN_N - z:.0f}")


# ---- Gegenprobe an den eigenen Modellen ------------------------------------------------------------------------------------
def entries(script):
    """Modelle eines Einbauskripts: Datei, Lage, Drehung und die Kennungen, die sie ersetzen."""
    txt = open(script, encoding="utf-8").read()
    for name, val in re.findall(r'const (\w+) := "(DESNAT\w+)"', txt):
        txt = re.sub(rf"\b{name}\b", f'"{val}"', txt)
    models = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(script))), "assets", "models")
    for name, body in re.findall(r'"file":\s*"([^"]+\.glb)"(.*?)(?="file":|\n\])', txt, re.S):
        v = {k: re.search(rf'"{k}":\s*(-?[\d.]+)', body) for k in ("x", "z", "yaw")}
        if not (v["x"] and v["z"]):
            continue
        path = next((q for d in ("landmarks", "altstadt", "neustadt", "moderne") if os.path.exists(q := os.path.join(models, d, name))), None)
        yield {"file": name, "path": path, "x": float(v["x"][1]), "z": float(v["z"][1]), "yaw": math.radians(float(v["yaw"][1]) if v["yaw"] else 0.0),
               "gids": {gid_of(g) for g in re.findall(r"DESNAT\w+", body)}}


CELL = 0.5
STEPS = sorted((max(0.0, math.hypot(x, z) - 0.5) * CELL, x, z) for x in range(-7, 8) for z in range(-7, 8))


def cell(x, z):
    return math.floor(x / CELL) * 100000 + math.floor(z / CELL)


def footprint(e):
    """Belegte Rasterfelder (0,5 m) eines Modells von oben gesehen, in Spielkoordinaten."""
    f = open(e["path"], "rb")
    n = struct.unpack("<I", f.read(20)[12:16])[0]
    j, start = json.loads(f.read(n)), 20 + n + 8

    def read(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        code, num = {5126: "f", 5125: "I", 5123: "H", 5121: "B"}[a["componentType"]], {"SCALAR": 1, "VEC3": 3}[a["type"]]
        size = struct.calcsize(code) * num
        step = v.get("byteStride") or size
        f.seek(start + v.get("byteOffset", 0) + a.get("byteOffset", 0))
        raw = f.read(step * (a["count"] - 1) + size)
        out = array.array(code)
        out.frombytes(raw if step == size else b"".join(raw[k:k + size] for k in range(0, len(raw), step)))
        return out
    names = [d.get("name", "") for d in j["nodes"]]
    # Kleinteile und Ersatzstufen für die Ferne ändern am Grundriss nichts, sofern es den Hauptkörper gibt
    skip = ("nah_", "grob_", "weit_") if any(q.startswith("haupt_") for q in names) else ("LampLight",)
    c, s = math.cos(e["yaw"]) / CELL, math.sin(e["yaw"]) / CELL
    ox, oz, out = e["x"] / CELL, e["z"] / CELL, set()

    def walk(i, m):
        d = j["nodes"][i]
        m = mul(m, d["matrix"] if "matrix" in d else trs(d))
        if "mesh" in d and not names[i].startswith(skip):
            for q in j["meshes"][d["mesh"]]["primitives"]:
                p = read(q["attributes"]["POSITION"])
                a = [m[k] * c + m[k + 2] * s for k in (0, 4, 8, 12)]      # Zeile für x nach Drehung um die Hochachse
                b = [m[k + 2] * c - m[k] * s for k in (0, 4, 8, 12)]
                xs = [a[0] * x + a[1] * y + a[2] * z + a[3] + ox for x, y, z in zip(p[0::3], p[1::3], p[2::3])]
                zs = [b[0] * x + b[1] * y + b[2] * z + b[3] + oz for x, y, z in zip(p[0::3], p[1::3], p[2::3])]
                out.update(math.floor(x) * 100000 + math.floor(z) for x, z in zip(xs, zs))
                idx = read(q["indices"]) if "indices" in q else range(len(xs))
                for ia, ib, ic in zip(idx[0::3], idx[1::3], idx[2::3]):
                    x0, x1, x2, z0, z1, z2 = xs[ia], xs[ib], xs[ic], zs[ia], zs[ib], zs[ic]
                    if abs(x0 - x1) < 1 and abs(x0 - x2) < 1 and abs(z0 - z1) < 1 and abs(z0 - z2) < 1:
                        continue
                    fill(out, ((x0, z0), (x1, z1), (x2, z2)))
        for k in d.get("children", ()):
            walk(k, m)
    for i in j["scenes"][j.get("scene", 0)]["nodes"]:
        walk(i, (1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1))
    return out


def fill(out, t):
    """Dreieck ins Raster: Kanten in halben Feldern, Fläche zeilenweise."""
    for k in range(3):
        a, b = t[k - 1], t[k]
        n = int(max(abs(a[0] - b[0]), abs(a[1] - b[1])) * 2) + 1
        for i in range(n):
            out.add(math.floor(a[0] + (b[0] - a[0]) * i / n) * 100000 + math.floor(a[1] + (b[1] - a[1]) * i / n))
    for row in range(math.floor(min(q[1] for q in t)), math.floor(max(q[1] for q in t)) + 1):
        y = row + 0.5
        x = [(b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0] for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])) if (a[1] > y) != (b[1] > y)]
        if x:
            out.update(k * 100000 + row for k in range(math.floor(min(x)), math.floor(max(x)) + 1))


def reach(cells, q, d):
    """Abstand eines Punkts zum nächsten Modell (auf ein Rasterfeld genau, eher zu klein) und dessen Name."""
    k = cell(*q)
    for w, x, z in STEPS:
        if w >= d:
            break
        name = cells.get(k + x * 100000 + z)
        if name:
            return w, name
    return d, ""


def trs(d):
    x, y, z, w = d.get("rotation", (0, 0, 0, 1))
    a, b, c = d.get("scale", (1, 1, 1))
    t = d.get("translation", (0, 0, 0))
    return (a * (1 - 2 * (y * y + z * z)), a * 2 * (x * y + z * w), a * 2 * (x * z - y * w), 0, b * 2 * (x * y - z * w), b * (1 - 2 * (x * x + z * z)), b * 2 * (y * z + x * w), 0,
            c * 2 * (x * z + y * w), c * 2 * (y * z - x * w), c * (1 - 2 * (x * x + y * y)), 0, t[0], t[1], t[2], 1)


def mul(a, b):
    return tuple(sum(a[k * 4 + r] * b[c * 4 + k] for k in range(4)) for c in range(4) for r in range(4))


def probe(rings):
    """Prüfpunkte im Raster von höchstens 2 m, dazu der Umriss alle Meter."""
    x0, y0, x1, y1 = box(rings[0])
    res = samples(rings) + [q for i in range(int((x1 - x0) / 2) + 1) for k in range(int((y1 - y0) / 2) + 1) if in_foot(q := (x0 + 2 * i + 0.01, y0 + 2 * k + 0.01), rings)]
    for a, b in zip(rings[0], rings[0][1:] + rings[0][:1]):
        k = max(int(math.dist(a, b)), 1)
        res += [(a[0] + (b[0] - a[0]) * t / k, a[1] + (b[1] - a[1]) * t / k) for t in range(k)]
    return res


def cmd_check(tiles, work, scripts, d=3.0):
    cells, seen, gone, late, mine, gives = {}, set(), set(), set(), set(), set()
    for f in scripts:
        for e in entries(f):
            gone |= e["gids"]
            if e["path"]:
                mine |= e["gids"]
            if e["path"] and e["file"] not in seen:
                seen.add(e["file"])
                for k in footprint(e):
                    cells.setdefault(k, e["file"])
            elif not e["path"]:
                late.add(e["file"])
    late -= seen
    print(f"{len(seen)} Modelle gelesen, {len(cells) * CELL * CELL:.0f} m² Grundriss. Noch nicht gebaut: {len(late)}", *sorted(late))
    # Umrisse der ersetzten Häuser vertreten Modelle, die es noch nicht gibt. Zugleich Probe der Lage: Über ihnen muss ein Modell stehen
    m, feet, per, ids = Map(tiles), [], {}, json.load(open(os.path.join(work, "verzeichnis.json")))
    for key in sorted({t for i, t in ids.items() if gid_of(i) in gone}):
        feet += [b for b in m.get(key)["blds"] if b["gid"] in gone]
    for b in feet:
        pts = samples(b["rings"])
        c = per.setdefault(b["gid"], [0, 0])
        c[0] += len(pts)
        c[1] += sum(reach(cells, q, 0.6)[1] != "" for q in pts)
    print("Probe der Lage, Anteil der ersetzten Häuser unter einem Modell:", *(f"{g[8:]} {100 * v // n} %" for g, (n, v) in sorted(per.items())))
    bad = count = 0
    for f in sorted(os.listdir(OUT)) if os.path.isdir(OUT) else ():
        for b in json.load(open(os.path.join(OUT, f), encoding="utf-8"))["teile"]:
            count += 1
            if b["gid"] in mine:
                gives.add(b["gid"])            # Das Modell nennt die Kennung, im Spiel verschwindet dieses Teil
                continue
            pts, bb = probe(b["rings"]), grown(box(b["rings"][0]), d)
            near = [reach(cells, q, d) for q in pts]
            for o in feet:
                if cut(o["_bb"], bb):
                    near.append((min(0.0 if in_foot(q, o["rings"]) else min(seg_dist(q, r[i - 1], r[i]) for r in o["rings"] for i in range(len(r))) for q in pts), "Umriss von " + o["id"]))
            w = min(near)
            if w[0] < d:
                bad += 1
                print(f"  ZU NAH: {b['id']} in {f[:-5]} bei x {b['pos'][0]:.0f} z {b['pos'][1]:.0f}, {abs(area(b['rings'][0])):.0f} m², {w[0]:.1f} m bis {w[1]}")
    print(f"Ergänzte Teile: {count}, davon näher als {d:.0f} m an einem Modell: {bad}. Weichen einem gebauten Modell:", *(sorted(gives) or ["keine"]))
    # Beim Bauen ausgelassene Teile: Steht wirklich ein Modell darüber? Sonst fehlt dort weiter etwas
    done, left = json.load(open(os.path.join(work, "ergebnis.txt"))), {}
    for f in sorted(os.listdir(work)):
        for p in json.load(open(os.path.join(work, f)))["fehlt"] if re.fullmatch(r"\d+_\d+\.json", f) else ():
            if done.get(p["id"]) == "eigenes Modell":
                rings = [[(q[0] - ORIGIN_E, ORIGIN_N - q[1]) for q in r] for r in p["foot"]]
                pts = samples(rings)
                left.setdefault(gid_of(p["id"]), []).append((p["id"], abs(area(rings[0])), center(rings), sum(reach(cells, q, 0.6)[1] != "" for q in pts) / len(pts)))
    print("Ausgelassen, weil dort ein eigenes Modell steht oder vorgesehen ist:", "" if left else "nichts")
    for g, lst in sorted(left.items()):
        n, v = per.get(g, (1, 0))
        built = v / n > 0.15
        print(f"  {g}: {len(lst)} Teile, {sum(q[1] for q in lst):.0f} m²,", "Modell vorhanden" if built else "Modell noch nicht gebaut")
        for i, a, c, part in lst:
            if built and part < 0.5:
                print(f"    OHNE MODELL DARÜBER: {i}, {a:.0f} m², x {c[0]:.0f} z {c[1]:.0f}, nur zu {part * 100:.0f} % gedeckt")


def main():
    a, skip = sys.argv[1:], set()
    while "--ohne" in a:
        i = a.index("--ohne")
        skip |= set(re.findall(r"DESNAT\w+", open(a[i + 1], encoding="utf-8").read()))
        del a[i:i + 2]
    {"verzeichnis": lambda: cmd_index(*a[1:3]), "sammeln": lambda: cmd_collect(a[1], a[2], a[3], a[4:], skip),
     "bauen": lambda: cmd_build(a[1], a[2], skip), "bericht": lambda: cmd_report(a[1]),
     "wege": lambda: cmd_ways(a[1], a[2:]), "pruefen": lambda: cmd_check(a[1], a[2], a[3:])}[a[0]]()


if __name__ == "__main__":
    main()
