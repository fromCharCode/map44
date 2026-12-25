"""Zu niedrig vermessene Häuser aus dem Oberflächenmodell DOM1 aufbauen (nach dom_heights.py).

LoD2 kennt Neubauten oft nur als Klotz von 3 m Höhe über dem ganzen Grundstück. Das DOM1 zeigt, was dort steht: Dieses Skript zerlegt
den Umriss in Flächen gleicher Höhe (Baukörper, Staffelgeschoss, niedriger Sockel, Hof) und legt je Fläche einen Körper an. Alle Kanten
folgen der Hauptrichtung des Hauses, Außenkanten bleiben die vermessenen.

  dom_blocks.py zerlegen <dom_heights-ausgabe> <karte/tiles> <facade-ordner> <ausgabe.json> [--ohne datei ...] [--bild ordner] [--nur kennung]

  dom_blocks.py bauen <ausgabe.json> <karte/tiles> <facade-ordner> [--ohne datei ...] [--bild ordner] [--nur kennung]

bauen macht daraus Gebäudeteile im Kartenformat (facade/dom_blocks/<kachel>.json): "weg" nennt die ersetzten Teile, "teile" die neuen.
Schrägen erkennt das Skript daran, dass die Höhe mit dem Abstand von den freien Kanten steigt. Steht eine Fläche ganz auf einer
anderen, wird sie ein Aufsatz.
Läuft mit einem Python, das numpy, scipy und shapely hat. Quelle: © GeoSN, DOM1 und LoD2, Datenlizenz Deutschland Namensnennung 2.0.
"""
import base64
import json
import math
import os
import re
import sys
import zlib

import numpy as np
from scipy import ndimage as nd
from shapely import affinity, contains_xy, points
from shapely import distance as shapely_distance
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dom_heights as dh  # noqa: E402
import lod2_parts as lp  # noqa: E402

EXTRA = dh.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dom_extra.json"))
GROUND = 2.2         # darunter ist es Hof oder Tiefgaragendecke
JUMP = 0.75          # größter Höhenunterschied benachbarter Felder derselben Fläche
SAME = 1.4           # Flächen mit weniger Unterschied gelten als eine
MIN = 22             # kleinste Fläche in m²
JOG = 1.4            # kleinere Vorsprünge glätten


def polys(g):
    return [p for p in getattr(g, "geoms", [g]) if isinstance(p, Polygon) and p.area > 0.5] if not g.is_empty else []


def direction(foot):
    """Hauptrichtung der Umrisskanten, gewichtet mit der Länge (Bogenmaß, modulo 90 Grad)"""
    s = c = 0.0
    for p in polys(foot):
        q = np.asarray(p.exterior.coords)
        d = np.diff(q, axis=0)
        ln, a = np.hypot(d[:, 0], d[:, 1]), np.arctan2(d[:, 1], d[:, 0])
        s += float((ln * np.sin(4 * a)).sum())
        c += float((ln * np.cos(4 * a)).sum())
    return math.atan2(s, c) / 4


def tidy(g, d):
    """Kleine Zacken und Einschnitte entfernen, Ecken bleiben rechtwinklig"""
    k = dict(join_style="mitre", mitre_limit=3)
    return g.buffer(-d, **k).buffer(2 * d, **k).buffer(-d, **k)


def square(p, dirs, tol=1.0):
    """Treppenlinien des Rasters begradigen: Kanten vereinfachen und auf die nächste Richtung des Umrisses (bis 9 Grad) drehen"""
    def ring(co):
        q = np.asarray(Polygon(co).simplify(tol).exterior.coords)[:-1]
        if len(q) < 4:
            return None
        lines = []
        for i in range(len(q)):
            a, b = q[i], q[(i + 1) % len(q)]
            d = b - a
            ln = math.hypot(*d)
            w = math.atan2(d[1], d[0])
            if ln > 3.0:
                k = min(dirs, key=lambda t: abs((w - t + math.pi / 4) % (math.pi / 2) - math.pi / 4))
                e = (w - k + math.pi / 4) % (math.pi / 2) - math.pi / 4
                if abs(e) < 0.16:
                    w -= e
            m = (a + b) / 2
            if lines and abs(math.sin(w - lines[-1][1])) < 0.05 and abs(np.dot(m - lines[-1][0], (-math.sin(w), math.cos(w)))) < 1.0:
                continue                               # Fortsetzung derselben Flucht
            lines.append((m, w))
        out = []
        for i in range(len(lines)):
            (m, w), (n, u) = lines[i - 1], lines[i]
            det = math.sin(u - w)
            if abs(det) < 0.2:                         # fast parallel: Versatz quer verbinden
                c = (m + n) / 2
                for o, t in ((m, w), (n, u)):
                    out.append(o + np.dot(c - o, (math.cos(t), math.sin(t))) * np.array((math.cos(t), math.sin(t))))
                continue
            t = ((n[0] - m[0]) * math.sin(u) - (n[1] - m[1]) * math.cos(u)) / det
            out.append(m + t * np.array((math.cos(w), math.sin(w))))
        return out if len(out) >= 3 else None
    e = ring(p.exterior.coords)
    if e is None:
        return p
    g = Polygon(e, [h for q in p.interiors if Polygon(q).area > MIN * 0.5 and (h := ring(q.coords))])
    # Verwirft das Ergebnis, wenn es die Fläche verfehlt
    if not g.is_valid:
        g = g.buffer(0)
    return g if g.symmetric_difference(p).area < 0.12 * p.area + 6 else p


def headings(foot):
    """Richtungen der längeren Umrisskanten, die wichtigsten zuerst"""
    w = {}
    for p in polys(foot):
        for q in [p.exterior, *p.interiors]:
            c = np.asarray(q.coords)
            for d in np.diff(c, axis=0):
                k = round(math.degrees(math.atan2(d[1], d[0])) % 90) % 90
                w.setdefault(k, []).append((math.hypot(*d), math.atan2(d[1], d[0]) % (math.pi / 2)))
    best = sorted(w.values(), key=lambda q: -sum(a for a, _ in q))
    return [max(q)[1] for q in best if sum(a for a, _ in q) > 6][:8] or [0.0]


def regions(foot, dom, ref):
    """Zerlegt den Umriss (shapely, Spielkoordinaten). dom = Liste von Ausschnitten. Liefert [(Fläche, Traufe, Höchstes, Anteil sicher)]"""
    turn = direction(foot)
    o = (foot.centroid.x, foot.centroid.y)
    f = affinity.rotate(foot, -turn, origin=o, use_radians=True)
    x0, z0, x1, z1 = f.bounds
    x0, z0 = x0 - 4, z0 - 4
    w, h = int(x1 - x0 + 5), int(z1 - z0 + 5)
    cx, cz = np.meshgrid(x0 + np.arange(w) + 0.5, z0 + np.arange(h) + 0.5)
    ux = o[0] + (cx - o[0]) * math.cos(turn) - (cz - o[1]) * math.sin(turn)
    uz = o[1] + (cx - o[0]) * math.sin(turn) + (cz - o[1]) * math.cos(turn)
    y = np.full((h, w), np.nan)
    for px, pz, pw, ph, raw in dom:
        a = np.frombuffer(zlib.decompress(base64.b64decode(raw)), "<i2").reshape(ph, pw) * 0.1
        c, r = np.floor(ux - px).astype(int), np.floor(uz - pz).astype(int)
        m = (c >= 0) & (r >= 0) & (c < pw) & (r < ph)
        y[m] = a[r[m], c[m]]
    inside = contains_xy(f, cx.ravel(), cz.ravel()).reshape(h, w)
    core = contains_xy(f.buffer(-0.8), cx.ravel(), cz.ravel()).reshape(h, w) & np.isfinite(y)
    if core.sum() < 12 or np.isfinite(y[inside]).mean() < 0.9:
        return [], turn
    v = np.where(core, y - ref, np.nan)
    v = np.where(core, nd.generic_filter(v, np.nanmedian, 3, mode="constant", cval=np.nan), np.nan)
    # Zusammenhängende Flächen: Nachbarn mit kleinem Höhensprung
    lab = np.arange(h * w).reshape(h, w)
    lab[~core] = -1
    idx = np.flatnonzero(core)
    parent = np.arange(h * w)

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    vf = v.ravel()
    for step in (1, w):
        a = idx[np.isin(idx + step, idx, assume_unique=True)]
        for i in a[np.abs(vf[a] - vf[a + step]) < JUMP]:
            p, q = root(i), root(i + step)
            if p != q:
                parent[q] = p
    for i in idx:
        lab.flat[i] = root(i)
    ids, cnt = np.unique(lab[core], return_counts=True)
    keep = [(i, float(np.median(v[lab == i]))) for i, c in zip(ids, cnt) if c >= MIN]
    if not keep:
        return [], turn
    # Hof und Tiefgaragendecke bilden eine Klasse, Flächen fast gleicher Höhe ebenfalls, wenn sie sich berühren
    new = np.full((h, w), 0)
    level = {}
    ground = 0
    for n, (i, m) in enumerate(sorted(keep, key=lambda q: q[1]), 1):
        if m < GROUND:
            ground = ground or n
            new[lab == i] = ground
            level[ground] = 0.0
        else:
            new[lab == i] = n
            level[n] = m
    sure = new > 0
    # Unklare Felder (Bäume, Kanten) und ein Rand außerhalb übernehmen die nächste Fläche
    at = nd.distance_transform_edt(new == 0, return_distances=False, return_indices=True)
    new = new[at[0], at[1]]
    ch = True
    while ch:
        ch = False
        for a in sorted(level, key=lambda q: (new == q).sum()):
            m = nd.binary_dilation(new == a) & (new != a)
            for b in np.unique(new[m]):
                if b != a and level[a] and level.get(b) and abs(level[a] - level[b]) < SAME:
                    na, nb = (new == a).sum(), (new == b).sum()
                    new[new == a] = b
                    level[b] = (level[a] * na + level[b] * nb) / (na + nb)
                    del level[a]
                    ch = True
                    break
            if ch:
                break
    spread = {k: np.nanpercentile(v[(new == k) & core], (10, 90)) if ((new == k) & core).any() else (0, 0) for k in level}
    for a in sorted((k for k in level if level[k]), key=lambda q: (new == q).sum()):
        m = new[nd.binary_dilation(new == a) & (new != a) & inside]
        near = np.bincount(m).argmax() if m.size else 0
        if level.get(near) and (new == a).sum() < 0.2 * (new == near).sum() and spread[near][1] - spread[near][0] > 1.9 and spread[near][0] - 1.6 < level[a] < spread[near][1] + 0.6:
            new[new == a] = near
            del level[a]
    for _ in range(2):          # Mehrheit im Umkreis glättet ausgefranste Grenzen
        best = max(level)
        votes = np.stack([nd.uniform_filter((new == k).astype(float), 5) for k in range(best + 1)])
        new = votes.argmax(0)
    out, used, dirs = [], None, headings(f)
    order = sorted((k for k in level if (new == k).any()), key=lambda k: -level[k])
    for k in order:
        cells = unary_union([box(x0 + a, z0 + r, x0 + b, z0 + r + 1) for r in range(h) for a, b in runs(new[r] == k)])
        g = unary_union([square(p, dirs) for p in polys(tidy(cells, JOG))]).intersection(f)
        if used is not None:
            g = g.difference(used)
        g = unary_union([p for p in polys(tidy(g, 0.3).intersection(f)) if p.area >= MIN * 0.7])
        if g.is_empty:
            continue
        used = g if used is None else used.union(g)
        out.append([k, g])
    # Reste zwischen den Flächen der Nachbarfläche mit der längsten gemeinsamen Kante zuschlagen
    for p in polys(f.difference(used)) if used is not None else []:
        if p.area < 0.5:
            continue
        near = max(out, key=lambda q: q[1].buffer(0.05).intersection(p).area)
        near[1] = near[1].union(p.buffer(0.02, join_style="mitre")).buffer(0)
    body = [[level[k], p] for k, g in out if level[k] for p in polys(g.simplify(0.25))]
    # Schmale Streifen dem Nachbarn mit der längsten gemeinsamen Kante geben
    for q in [q for q in body if q[1].buffer(-1.2).is_empty]:
        near = max((o for o in body if o is not q), default=None, key=lambda o: o[1].buffer(0.1).intersection(q[1]).area)
        if near and near[1].buffer(0.1).intersection(q[1]).area > 0.05:
            near[1] = max(polys(near[1].union(q[1].buffer(0.05, join_style="mitre"))), key=lambda g: g.area)
        body.remove(q)
    # Was ringsum auf einer niedrigeren Fläche steht, wird Aufsatz, die Fläche darunter läuft durch
    base = {}
    body.sort(key=lambda q: -q[0])
    for i, (hi, p) in enumerate(body):
        rim = p.exterior.length
        for j in range(i + 1, len(body)):
            if hi - body[j][0] > 1.5 and p.exterior.buffer(0.3).intersection(body[j][1]).area > 0.24 * rim and p.exterior.distance(f.exterior if f.geom_type == "Polygon" else f.boundary) > 0.4:
                whole = body[j][1].union(p.buffer(0.3, join_style="mitre")).buffer(0)
                if whole.geom_type == "Polygon":
                    body[j][1] = whole
                    base[i] = j
                    break
    res = []
    at = {}
    for i, (_, p) in enumerate(body):
        part = shape_of(p, v, y - ref, core, cx, cz)
        if part is None:
            continue
        at[i] = len(res)
        part["sicher"] = round(float(sure[contains_xy(p, cx.ravel(), cz.ravel()).reshape(h, w) & core].mean()), 2)
        part["poly"] = affinity.rotate(p, turn, origin=o, use_radians=True)
        part["fest"] = [[round(float(c), 2) for c in affinity.rotate(Point(q), turn, origin=o, use_radians=True).coords[0]] for q in part["fest"]]
        part["auf"] = base.get(i)
        res.append(part)
    for part in res:
        part["auf"] = at.get(part["auf"], -1) if part["auf"] is not None else -1
    return res, turn


def shape_of(p, v, y, core, cx, cz):
    """Höhen einer Fläche: Mitte, Traufe und bei Schrägen First und Breite der Schräge; "fest" = Kanten, an denen angebaut ist"""
    size = cx.shape
    mask = contains_xy(p, cx.ravel(), cz.ravel()).reshape(size) & core
    if mask.sum() < 6:
        return None
    q = np.nanpercentile(v[mask], (10, 50, 90))
    free, fast = [], []
    for i, ring in enumerate([p.exterior, *p.interiors]):
        c = np.asarray(ring.coords)
        ccw = ring.is_ccw == (i == 0)                      # Innenseite links der Laufrichtung
        for a, b in zip(c, c[1:]):
            d = b - a
            ln = math.hypot(*d)
            if ln < 0.3:
                continue
            n = np.array((d[1], -d[0])) / ln * (1.6 if ccw else -1.6)
            t = [a + d * (k + 0.5) / max(int(ln), 1) + n for k in range(max(int(ln), 1))]
            col = [(int(e[0] - cx[0, 0] + 0.5), int(e[1] - cz[0, 0] + 0.5)) for e in t]
            hs = np.array([y[r, k] if 0 <= r < size[0] and 0 <= k < size[1] else np.nan for k, r in col])
            if ln >= 3.0 and np.nanmean(hs > q[0] - 1.2) > 0.6:
                fast.append(((a + b) / 2).tolist())
            else:
                free.append(LineString([a, b]))
    res = {"q": [round(float(a), 1) for a in q], "h": round(float(q[1]), 2), "fest": fast}
    if q[2] - q[0] < 1.6 or not free:
        return res
    edge = unary_union(free)
    d = np.asarray(shapely_distance(edge, points(cx[mask], cz[mask])))
    z = v[mask]
    prof = [(k + 0.5, float(np.median(z[(d >= k) & (d < k + 1)]))) for k in range(1, int(d.max()) + 1) if ((d >= k) & (d < k + 1)).sum() >= 5]
    if len(prof) < 3:
        return res
    top = max(a for _, a in prof[1:])
    slope = float(np.clip((prof[1][1] - prof[0][1]) / (prof[1][0] - prof[0][0]), 0, 1.6))
    eave = prof[0][1] - slope * prof[0][0]
    if top - eave < 1.8 or slope < 0.12:
        return res
    wide = next(t for t, a in prof if a >= top - 0.12 * (top - eave))
    if wide < 2.9:
        return res                                         # nur die unscharfe Dachkante
    res.update(traufe=round(eave, 2), first=round(top, 2), schraege=round(max(wide, 1.0), 2))
    return res


def runs(row):
    d = np.flatnonzero(np.diff(np.concatenate(([0], row.astype(int), [0]))))
    return [(int(a), int(b)) for a, b in zip(d[::2], d[1::2])]


def picture(path, foot, dom, ref, reg):
    import cv2
    x0, z0, x1, z1 = foot.bounds
    s = min(8, 900 / max(x1 - x0 + 8, z1 - z0 + 8))
    w, h = int((x1 - x0 + 8) * s), int((z1 - z0 + 8) * s)
    im = np.zeros((h, w), np.float32)
    for px, pz, pw, ph, raw in dom:
        a = (np.frombuffer(zlib.decompress(base64.b64decode(raw)), "<i2").reshape(ph, pw) * 0.1 - ref).astype(np.float32)
        xx, zz = np.meshgrid(((np.arange(w) + 0.5) / s + x0 - 4 - px - 0.5).astype(np.float32), ((np.arange(h) + 0.5) / s + z0 - 4 - pz - 0.5).astype(np.float32))
        b = cv2.remap(a, xx[:h, :w], zz[:h, :w], cv2.INTER_NEAREST, borderValue=-99)
        im = np.where(b > -90, b, im)
    im = cv2.applyColorMap(np.clip(im * 8 + 10, 0, 255).astype(np.uint8), cv2.COLORMAP_BONE)

    def pts(r):
        return np.round((np.asarray(r.coords) - (x0 - 4, z0 - 4)) * s).astype(np.int32)
    for p in polys(foot):
        cv2.polylines(im, [pts(p.exterior)], True, (0, 160, 0), 1)
    for r in reg:
        p = r["poly"]
        for q in [p.exterior, *p.interiors]:
            cv2.polylines(im, [pts(q)], True, (0, 80, 255), 2)
        for a in r["fest"]:
            cv2.circle(im, tuple(int(q) for q in (np.asarray(a) - (x0 - 4, z0 - 4)) * s), 4, (255, 200, 0), -1)
        c = p.representative_point()
        cv2.putText(im, (f"{r['traufe']:.0f}/{r['first']:.0f}~{r['schraege']:.0f}" if "first" in r else f"{r['h']:.0f}") + (f" auf {r['auf']}" if r["auf"] >= 0 else "") + f" #{reg.index(r)}", (int((c.x - x0 + 4) * s) - 40, int((c.y - z0 + 4) * s)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
    cv2.imwrite(path, im, [cv2.IMWRITE_JPEG_QUALITY, 80])


def skipped(files):
    """Häuser mit eigenem Modell oder handgesetztem Dach"""
    skip = set()
    for f in files:
        skip |= set(re.findall(r"DESNAT\w{10}", open(f, encoding="utf-8").read()))
    fix = open(os.path.join(os.path.dirname(lp.OUT), "..", "..", "..", "scripts", "building_fix.gd"), encoding="utf-8").read()
    return skip | set(re.findall(r"DESNAT\w{10}", fix[fix.index("const MANSARD_GID"):fix.index("const LOT_TONES")])) - set(EXTRA["immer"])


def footprint(b):
    p = Polygon(b["rings"][0], b["rings"][1:])
    return p if p.is_valid else p.buffer(0)


def cut_up(work, tiles, facade, out, opt):
    skip, todo = skipped(opt["--ohne"]), {}
    always = set(EXTRA["immer"]) | (set(EXTRA["flach"]) - skip)
    houses = dh.merged(work)
    dh.table_checked(work, facade)
    for h in houses.values():
        if h["gid"] in always and "dom" in h:
            todo.setdefault(h["k"], []).append(h | {"d": 0.0})
            continue
        if h["eben"] < 20 or h["eben"] / h["n"] < 0.35 or "dom" not in h or h["gid"] in skip:
            continue
        d = dh.quantile(h["diff"], 0.5)
        if d > 2.5 and (not opt["--nur"] or any(h["gid"].endswith(q) for q in opt["--nur"])):
            todo.setdefault(h["k"], []).append(h | {"d": d})
    res = {}
    for key in sorted(todo):
        parts = {}
        for b, d in dh.parts_of(tiles, facade, key):
            parts.setdefault(b.get("gid", b["id"]), []).append(b)
        # Manche Anlage ist unter zwei Kennungen vermessen. Wo die andere zum DOM1 passt (Hängedach der Schwimmhalle), bleibt sie stehen
        # und wird aus dem Umriss geschnitten, sonst läge ein flacher Körper im richtigen Haus.
        mine = {h["gid"] for h in todo[key]}
        right = [footprint(b) for g, lst in parts.items() if g not in mine and houses.get(g, {}).get("eben", 0) >= 20 and abs(dh.quantile(houses[g]["diff"], 0.5)) < 1.5
                 for b in lst if b["eave"] > 4.0 and not b.get("elev")]
        tree = STRtree(right)
        for h in todo[key]:
            low = [b for b in parts[h["gid"]] if not b.get("stacked") and not b.get("elev")]
            foot = unary_union([Polygon(b["rings"][0], b["rings"][1:]).buffer(0.02, join_style="mitre") for b in low]).buffer(-0.02, join_style="mitre") if low else Polygon()
            if h["gid"] not in always:
                over = [right[i] for i in tree.query(foot) if right[i].intersection(foot).area > 30]
                if over:
                    foot = foot.difference(unary_union(over)).buffer(-0.6, join_style="mitre").buffer(0.6, join_style="mitre")
            if foot.area < 40:
                continue
            dom = [h["dom"], *h.get("dom2", [])]
            reg, turn = regions(foot, dom, h["ref"])
            if h["gid"] in EXTRA["flach"] and sum(r["poly"].area for r in reg if r["auf"] < 0) < 0.7 * foot.area:
                print("  zu viel offener Boden, bleibt:", h["gid"], round(foot.area))
                continue
            res[h["gid"]] = {"k": key, "ref": h["ref"], "m2": round(foot.area), "d": h["d"], "alt": [b["id"] for b in parts[h["gid"]]],
                             "teile": [{**{k: v for k, v in r.items() if k != "poly"}, "ringe": [[[round(x, 2), round(z, 2)] for x, z in q.coords[:-1]] for q in [r["poly"].exterior, *r["poly"].interiors]]} for r in reg]}
            if opt["--bild"]:
                picture(f"{opt['--bild'][0]}/{round(foot.area):05d}_{h['gid'][6:]}.jpg", foot, dom, h["ref"], reg)
    json.dump(res, open(out, "w"), separators=(",", ":"))
    print(len(res), "Häuser zerlegt in", sum(len(r["teile"]) for r in res.values()), "Körper, ohne Ergebnis:", sum(not r["teile"] for r in res.values()))


def offset(rings, fast, wide):
    """Je Ring die nach innen gerückten Ecken: freie Kanten um wide, angebaute gar nicht. None, wenn sich etwas überschlägt"""
    res = []
    for ri, r in enumerate(rings):
        q = np.asarray(r, float)
        n = len(q)
        area = float(np.dot(q[:, 0], np.roll(q[:, 1], -1)) - np.dot(q[:, 1], np.roll(q[:, 0], -1)))
        side = 1.0 if (area > 0) == (ri == 0) else -1.0
        e = []
        for i in range(n):
            a, d = q[i], q[(i + 1) % n] - q[i]
            ln = math.hypot(*d)
            if ln < 0.05:
                return None
            nrm = np.array((-d[1], d[0])) / ln * side
            hold = any(math.hypot(*(a + d / 2 - f)) < 0.3 for f in fast)
            e.append((a + nrm * (0.0 if hold else wide), d / ln, ln))
        out = []
        for i in range(n):
            (a, u, _), (b, w, _) = e[i - 1], e[i]
            det = u[0] * w[1] - u[1] * w[0]
            if abs(det) < 0.05:
                out.append(b if np.allclose(a - q[i], b - q[i], atol=0.3) or math.hypot(*(a - q[i])) >= math.hypot(*(b - q[i])) else a + u * float(np.dot(q[i] - a, u)))
                continue
            t = ((b[0] - a[0]) * w[1] - (b[1] - a[1]) * w[0]) / det
            out.append(a + u * t)
        for i in range(n):
            if np.dot(out[(i + 1) % n] - out[i], e[i][1]) < 0.02:
                return None
        res.append(out)
    g = Polygon(res[0], res[1:])
    return res if g.is_valid and g.area > 1.0 else None


def as_part(pid, h, t, low):
    """Eine Fläche als LoD2-Teil, wie lod2_parts.build es erwartet (UTM, Höhe über NHN)"""
    def utm(q, z):
        return [q[0] + lp.ORIGIN_E, lp.ORIGIN_N - q[1], z + h["ref"] + lp.BASE_HEIGHT]
    rings, z0 = t["ringe"], low["h"] if low else 0.0
    inner = None
    if "first" in t and t["traufe"] > z0 + 1.5:
        wide = t["schraege"]
        for _ in range(9):
            inner = offset(rings, [np.array(q) for q in t["fest"]], wide)
            if inner or wide < 1.2:
                break
            wide *= 0.85
    walls, roofs = [], []
    if inner:
        eave, top = t["traufe"], t["first"]
        for r, s in zip(rings, inner):
            for i in range(len(r)):
                a, b, c, d = r[i], r[(i + 1) % len(r)], s[(i + 1) % len(r)], s[i]
                on = all(abs((b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])) < 0.05 * math.dist(a, b) for q in (c, d))
                if on:
                    walls.append([utm(a, z0), utm(b, z0), utm(b, eave), utm(c, top), utm(d, top), utm(a, eave)])
                else:
                    roofs.append([[utm(a, eave), utm(b, eave), utm(c, top), utm(d, top)]])
        roofs.append([[utm(q, top) for q in s] for s in inner])
    else:
        z = t["h"]
        roofs.append([[utm(q, z) for q in r] for r in rings])
    return {"id": pid, "fn": "", "st": None, "rt": 3400 if inner else 1000, "z": z0 + h["ref"] + lp.BASE_HEIGHT, "lift": z0, "z0": h["ref"] + lp.BASE_HEIGHT,
            "low": "", "cov": 1.0, "foot": [[utm(q, 0)[:2] for q in r] for r in rings], "roofs": roofs, "walls": walls}


def build(src, tiles, facade, opt):
    data, skip = json.load(open(src)), skipped(opt["--ohne"])
    m, todo = lp.Map(tiles), {}
    for gid, h in data.items():
        if gid not in skip and h["teile"]:
            todo.setdefault(h["k"], {})[gid] = h
    home = {}
    for key in sorted(os.listdir(tiles)):
        for b in dh.load(f"{facade}/lod2_parts/{key}.json").get("teile", []):
            home.setdefault(b["gid"], (key, b["ref"]))
    # Einzelne gemessene Körper (Schornstein) kommen zu ihrem Haus dazu, ohne dass es selbst ersetzt wird
    for i, z in enumerate(EXTRA["zusatz"]):
        if z["gid"] in skip or z["gid"] not in home:
            continue
        key, ref = home[z["gid"]]
        ring = [[z["m"][0] + z["r"] * math.cos(k * math.pi / 6), z["m"][1] + z["r"] * math.sin(k * math.pi / 6)] for k in range(12)]
        h = todo.setdefault(key, {}).setdefault(z["gid"], {"k": key, "ref": ref, "alt": [], "teile": []})
        h["teile"].append({"ringe": [ring], "h": z["hoch"], "fest": [], "auf": -1, "q": [z["hoch"]] * 3, "nr": 950 + i})
    made, notes = {}, []
    for step in (0, 1):                  # im zweiten Durchgang kennen die Häuser ihre neuen Nachbarn (Brandwände)
        fresh = {}
        for key in sorted(todo):
            own = {}
            for b in (m.get(key) or {"blds": []})["blds"] + dh.load(f"{facade}/lod2_parts/{key}.json").get("teile", []):
                own.setdefault(b["gid"], []).append(b)
            for gid, h in todo[key].items():
                old = [dict(b, stacked=False) for b in own.get(gid, [])]
                pts = [q for t in h["teile"] for q in t["ringe"][0]]
                bb = lp.grown(lp.box(pts), 40.0)
                keys = {key} | {lp.tile_of(q[0] + lp.ORIGIN_E, lp.ORIGIN_N - q[1]) for q in pts}
                around = [b for k in sorted(keys) if m.get(k) for b in m.get(k)["blds"] if lp.cut(b["_bb"], bb) and b["gid"] != gid and b["gid"] not in data]
                around += [b for k in sorted(keys) for b in made.get(k, []) if lp.cut(b["_bb"], bb)]
                for i, t in enumerate(h["teile"]):
                    p = as_part(f"{gid}_{t.get('nr', 900 + i)}", h, t, h["teile"][t["auf"]] if t["auf"] >= 0 else None)
                    b, why = lp.build(m, p, old, around)
                    if b is None:
                        notes.append((p["id"], why))
                        continue
                    b["levels"] = max(1, round((b["eave"] + (p["lift"] if b["stacked"] else 0)) / 3.2))
                    if p["rt"] == 3400:
                        b["rinfo"] = None
                    # Neubau, den die Karte nach seiner 3-m-Höhe oder der Umgebung als Platte oder Halle einstuft
                    if not b["dk"] and (b["yr"] or 0) >= 1995 and b["style"] in (2, 3, 5) and b["kind"] in ("apartments", "residential", "yes", "house", "dormitory", "terrace") and b["eave"] > 6:
                        b["style"], b["era"] = 0, 12
                    b.update(EXTRA["angaben"].get(gid, {}))
                    b["_bb"] = lp.box(b["rings"][0])
                    fresh.setdefault(key, []).append(b)
        made = fresh
    # Vorgänger, die ganz im Neubau stecken (Garagen, Schuppen, Reste der alten Bebauung), entfallen
    cover, gone = {}, {}
    for lst in made.values():
        for b in lst:
            if not b.get("stacked"):
                p = footprint(b)
                for k in {lp.tile_of(q[0] + lp.ORIGIN_E, lp.ORIGIN_N - q[1]) for q in b["rings"][0]}:
                    cover.setdefault(k, []).append((p, b["eave"] + b["ref"]))
    for key, lst in cover.items():
        tree = STRtree([p for p, _ in lst])
        for b in (m.get(key) or {"blds": []})["blds"] + dh.load(f"{facade}/lod2_parts/{key}.json").get("teile", []):
            if b["gid"] in data or b["gid"] in skip or b.get("elev"):
                continue
            p = footprint(b)
            on = [lst[i][0] for i in tree.query(p) if lst[i][1] > b["eave"] + b["ref"] + 1.0]
            if on and p.area > 0 and unary_union(on).intersection(p).area > 0.6 * p.area:
                gone.setdefault(key, []).append(b["id"])
    # Von Hand vermessene Baukörper (speicher.py) ersetzen ihr Haus als Ganzes
    ready = dh.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dom_fertig.json"))
    for key, d in ready.items():
        for gid in sorted({b["gid"] for b in d["teile"]} - set(skip)):
            made[key] = [b for b in made.get(key, []) if b["gid"] != gid] + [b for b in d["teile"] if b["gid"] == gid]
            todo.setdefault(key, {})[gid] = {"alt": [i for i in d["weg"] if i.startswith(gid)]}
    out = os.path.join(facade, "dom_blocks")
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    size = 0
    for key in sorted(set(made) | set(gone)):
        lst = made.get(key, [])
        done = {b["gid"] for b in lst}
        txt = json.dumps({"weg": [i for g, h in todo.get(key, {}).items() if g in done for i in h["alt"]] + gone.get(key, []), "teile": [{k: v for k, v in b.items() if k != "_bb"} for b in lst]}, ensure_ascii=False, separators=(",", ":"))
        open(os.path.join(out, key + ".json"), "w", encoding="utf-8").write(txt)
        size += len(txt)
    print(f"{sum(len(v) for v in todo.values())} Häuser, {sum(map(len, made.values()))} Teile in {len(made)} Kacheln, {size / 1e6:.2f} MB, {sum(map(len, gone.values()))} überbaute Vorgänger entfernt, ausgelassen: {notes[:10]}")


def main():
    opt = {k: [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == k] for k in ("--ohne", "--bild", "--nur")}
    if sys.argv[1] == "zerlegen":
        cut_up(*sys.argv[2:6], opt)
    else:
        build(*sys.argv[2:5], opt)


if __name__ == "__main__":
    main()
