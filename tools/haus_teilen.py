#!/usr/bin/env python3
"""Häuser mit flachem Hofanbau richtig aufteilen.

Die Vermessung (LoD2) zieht das Steildach mancher Häuser über einen flachen Anbau im Hof hinweg: Die Hofwand steht dann mehrere
Geschosse zu hoch, die Traufe gilt als zu niedrig. Hier wird der Grundriss an der gemessenen Kante geteilt. Das Vorderhaus behält
sein Dach bis zur Kante, der Anbau bekommt die Höhe aus dem Oberflächenmodell (DOM1).

Aufruf (shapely nötig):
  haus_teilen.py <Kartenordner tiles>                 die beiden von Hand abgelesenen Häuser (CUTS), Ergebnis ins Projekt
  haus_teilen.py auto <tiles> <facade> <ordner mit *.npy> <ausgabe> [--ohne <datei> ...] <kachel> [...]
        sucht alle Häuser mit flachem Anbau selbst (siehe search) und schreibt nur nach <ausgabe>
"""
import json
import os
import re
import sys

import numpy as np
from shapely.geometry import LineString, Point, Polygon

from speicher import store

# hof: Punkt nahe der Hofwand, tief: Tiefe des Anbaus ab dieser Wand, hoch: Dachhöhe über dem Kartennull; alles im DOM1 abgelesen
CUTS = [
    # Seestraße 12 und Nachbarhaus: Traufe beidseits 25 m, First 31 m, Ladenanbau im Hof 8 m
    {"k": "410_5654", "gid": "DESNATPU1000GX6G", "hof": (423.0, 260.0), "tief": 6.6, "hoch": 8.0},
    {"k": "410_5654", "gid": "DESNATPU1000GFY1", "hof": (421.2, 280.0), "tief": 6.5, "hoch": 8.0},
]


KEEP = ("church", "chapel", "cathedral", "monastery", "tower")      # Umrisse mit Türmen und Chören, die ein gerader Schnitt verdirbt


def height(tri, x, z):
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = tri
    d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
    p = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d
    q = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d
    return p * ay + q * by + (1 - p - q) * cy


def flat(p, z):
    """Konvexe Fläche als Dreiecke im Umlaufsinn der Kartendaten; z = Höhe oder Funktion der Lage"""
    pts = list(Polygon(p).exterior.coords)[:-1]
    if not Polygon(pts).exterior.is_ccw:
        pts.reverse()
    out = []
    for i in range(1, len(pts) - 1):
        for q in (pts[0], pts[i], pts[i + 1]):
            out += [round(q[0], 2), round(z(*q) if callable(z) else z, 2), round(q[1], 2)]
    return out


def whole(g):
    """Ein Stück; Splitter bis 4 m² an verwinkelten Wänden fallen weg"""
    big = [q for q in getattr(g, "geoms", [g]) if q.area > 4.0]
    if len(big) != 1 or big[0].geom_type != "Polygon" or big[0].interiors:
        raise ValueError("Schnitt ergibt mehrere Stücke")
    return big[0]


def split(b, cut, first=900):
    ring = [tuple(q) for q in b["rings"][0]]
    plan = Polygon(ring)
    edges = list(zip(ring, ring[1:] + ring[:1]))
    a, c = min(edges, key=lambda e: LineString(e).distance(Point(cut["hof"])))
    yard = LineString([a, c])
    ux, uz = (c[0] - a[0]) / yard.length, (c[1] - a[1]) / yard.length
    nx, nz = -uz, ux
    if not plan.contains(Point((a[0] + c[0]) / 2 + nx, (a[1] + c[1]) / 2 + nz)):
        nx, nz = -nx, -nz
    far, d = 100.0, cut["tief"]
    p, q = (a[0] - ux * far, a[1] - uz * far), (c[0] + ux * far, c[1] + uz * far)
    low = whole(plan.intersection(Polygon([p, q, (q[0] + nx * d, q[1] + nz * d), (p[0] + nx * d, p[1] + nz * d)])))
    high = whole(plan.difference(low.buffer(1e-6)))
    party = [e for e in edges if any(abs(m[0] - (e[0][0] + e[1][0]) / 2) < 0.08 and abs(m[1] - (e[0][1] + e[1][1]) / 2) < 0.08 for m in b["pw"])]
    tris = [[b["roof"][i + 3 * k:i + 3 * k + 3] for k in range(3)] for i in range(0, len(b["roof"]) - 8, 9)]

    def ring_of(poly):
        pts = [(round(x, 2), round(z, 2)) for x, z in poly.simplify(0.02).exterior.coords[:-1]]
        return pts if (Polygon(pts).exterior.is_ccw == plan.exterior.is_ccw) else pts[::-1]

    def walls_shared(pts):
        out = []
        for e in zip(pts, pts[1:] + pts[:1]):
            if any(LineString(o).distance(Point(e[0])) < 0.05 and LineString(o).distance(Point(e[1])) < 0.05 for o in party):
                out.append([round((e[0][0] + e[1][0]) / 2, 2), round((e[0][1] + e[1][1]) / 2, 2)])
        return out

    # Vorderhaus: Dachflächen an der Kante abschneiden, senkrechte Flächen zwischen Traufe und Dachrand neu aufbauen
    roof, planes = [], []
    for t in tris:
        flat_t = Polygon([(v[0], v[2]) for v in t])
        if flat_t.area < 0.01:
            continue
        g = flat_t.intersection(high)
        if g.geom_type == "Polygon" and g.area > 0.01:
            planes.append((flat_t, t))
            roof += flat(g.simplify(0.001), lambda x, z, t=t: height(t, x, z))
    pts = ring_of(high)

    def edge_top(x, z):
        return max(height(t, x, z) for f, t in planes if f.distance(Point(x, z)) < 0.06)
    lines = []
    for e in zip(pts, pts[1:] + pts[:1]):
        ln = LineString(e)
        stops = {0.0, ln.length}
        for f, _ in planes:
            g = ln.buffer(0.03).intersection(f.exterior)
            for h in getattr(g, "geoms", [g]):
                stops |= {round(ln.project(Point(v)), 2) for v in h.coords}
        s = [v for i, v in enumerate(sorted(stops)) if i == 0 or v - sorted(stops)[i - 1] > 0.08]
        lines.append((e, [(ln.interpolate(v).x, edge_top(ln.interpolate(v).x, ln.interpolate(v).y), ln.interpolate(v).y) for v in s]))
    eave = min(v[1] for _, prof in lines for v in prof)
    gables = []
    for (p, q), prof in lines:
        n = ((q[1] - p[1]), -(q[0] - p[0]))
        k = (n[0] ** 2 + n[1] ** 2) ** 0.5
        n = (n[0] / k, n[1] / k)
        if high.contains(Point((p[0] + q[0]) / 2 + n[0] * 0.1, (p[1] + q[1]) / 2 + n[1] * 0.1)):
            n = (-n[0], -n[1])
        for u, v in zip(prof, prof[1:]):
            for t in ([(u[0], eave, u[2]), (v[0], eave, v[2]), v], [(u[0], eave, u[2]), v, u]):
                if max(w[1] for w in t) - eave > 0.03:
                    gables += [round(n[0], 3), round(n[1], 3)] + [round(w, 2) for r in t for w in r]
    ref = b["ref"]
    front = dict(b, id=f"{b['gid']}_{first}", rings=[[list(q) for q in pts]], eave=round(eave, 2), roof=roof, gables=gables, pw=walls_shared(pts), rinfo=None,
                 levels=max(1, round(eave / 3.6)), pos=[round(high.centroid.x, 2), round(high.centroid.y, 2)])
    pts2 = ring_of(low)
    h = round(cut["hoch"] - ref, 2)
    back = dict(b, id=f"{b['gid']}_{first + 1}", rings=[[list(q) for q in pts2]], eave=h, roof=flat(Polygon(pts2), h), gables=[], pw=walls_shared(pts2), rinfo=None,
                levels=max(1, round(h / 3.6)), pos=[round(low.centroid.x, 2), round(low.centroid.y, 2)], hn="", name="")
    return [front, back]


def lowered(b, d):
    """Teil mit eingerechneter Höhentabelle: Die neuen Teile haben eigene Kennungen, für sie gäbe es dort keinen Eintrag"""
    if not d:
        return b
    roof = [round(v - d, 2) if i % 3 == 1 else v for i, v in enumerate(b["roof"])]
    return dict(b, eave=round(b["eave"] - d, 2), roof=roof)


def search(b, x, z, dom, top):
    """Beste Teilung eines Hausteils. x, z: Lage der Bildpunkte, dom: gemessene, top: bisherige Höhe über dem Kartennull.
    Geprüft werden Schnitte gleichlaufend zu jeder Außenwand in Schritten von 0,5 m. Gezählt wird, wie viele Bildpunkte danach
    höchstens 1 m neben der Messung liegen."""
    ring = [tuple(q) for q in b["rings"][0]]
    plan = Polygon(ring)
    fit = np.abs(dom - top) <= 1.0
    best = None
    for a, c in zip(ring, ring[1:] + ring[:1]):
        ln = ((c[0] - a[0]) ** 2 + (c[1] - a[1]) ** 2) ** 0.5
        if ln < 5.0:
            continue
        nx, nz = -(c[1] - a[1]) / ln, (c[0] - a[0]) / ln
        if not plan.contains(Point((a[0] + c[0]) / 2 + nx * 0.5, (a[1] + c[1]) / 2 + nz * 0.5)):
            nx, nz = -nx, -nz
        t = (x - a[0]) * nx + (z - a[1]) * nz
        for d in np.arange(2.5, t.max() - 2.5, 0.5):
            m = (t < d) & (t > -0.5)
            if m.sum() < 36 or (t < -0.5).any():
                continue                            # Wand springt zurück: kein sauberer Schnitt
            h = float(np.median(dom[m]))
            near = np.abs(dom[m] - h) <= 1.0
            if np.median(top[m]) - h < 3.0 or h - b["ref"] < 2.3 or near.mean() < 0.55:
                continue
            gain = int(near.sum()) - int(fit[m].sum())
            if best is None or gain > best[0]:
                best = (gain, {"hof": ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2), "tief": float(d), "hoch": round(h, 2)}, float(np.median(top[m])),
                        float((np.abs(dom - top).sum() - np.abs(dom[m] - top[m]).sum() + np.abs(dom[m] - h).sum()) / len(dom)))
    return best, int(fit.sum())


def auto(args):
    import dom_heights as dh
    tiles, facade, dom_dir, out = args[:4]
    skip, keys = set(), []
    rest = iter(args[4:])
    for a in rest:
        if a == "--ohne":
            skip |= set(re.findall(r"DESNAT[0-9A-Za-z]{10}", open(next(rest), encoding="utf-8").read()))
        else:
            keys.append(a)
    os.makedirs(out, exist_ok=True)
    os.environ["MIT_BLOCKS"] = "1"
    for key in keys:
        raster = f"{dom_dir}/{key}.npy"
        if not os.path.exists(raster):
            continue
        dom = np.load(raster).astype(np.float32) - dh.BASE
        top, _, _, prt, parts = dh.surface(tiles, facade, key)
        x0, z0 = dh.corner(key)
        done = {b["gid"] for b in dh.load(f"{facade}/dom_blocks/{key}.json").get("teile", [])}
        mine = {}
        count = {}
        for b, d in dh.parts_of(tiles, facade, key):
            gid = b.get("gid", b["id"])
            if not b["id"].startswith("DESNAT") or gid in done or gid in skip or b.get("stacked") or b.get("elev") or len(b["rings"]) != 1 or b.get("kind") in KEEP:
                continue
            mine[b["id"]] = (b, d)
        res, gone, log = [], [], []
        low = (dom - top < -3.0) & (dom > -200) & (prt > 0)
        n_low = np.bincount(prt[low], minlength=len(parts))
        for i in np.flatnonzero(n_low >= 36):
            bid = parts[i][0]
            if bid not in mine:
                continue
            b, d = mine[bid]
            rr, cc = np.nonzero(prt == i)
            v = dom[rr, cc]
            ok = v > -200
            rr, cc, v = rr[ok], cc[ok], v[ok]
            if len(v) < 80 or len(v) < 0.6 * Polygon(b["rings"][0]).area:
                continue                            # zum großen Teil von anderen Teilen des Hauses verdeckt
            t = top[rr, cc]
            if ((v - b["ref"]) < 2.0).mean() > 0.35:
                continue                            # abgerissen oder nur ein Dach über freiem Boden, kein Anbau
            hit, before = search(b, cc + x0 + 0.5, rr + z0 + 0.5, v, t)
            if hit is None or hit[0] < 30:
                continue
            gain, cut, was, err = hit
            nr = count.get(b["gid"], 0)
            try:
                new = split(lowered(b, d), cut, 900 + 2 * nr)
            except Exception as e:                  # verwinkelter Grundriss: Schnitt ergibt mehrere Stücke
                log.append({"id": bid, "k": key, "grund": f"{type(e).__name__}: {e}"[:80]})
                continue
            area = [Polygon(p["rings"][0]).area for p in new]
            if area[1] < 40.0 or area[0] < 30.0 or new[0]["eave"] < 2.2:
                continue
            count[b["gid"]] = nr + 1
            gone.append(bid)
            res += new
            log.append({"id": bid, "k": key, "pos": b["pos"], "m2": [round(q) for q in area], "n": len(v), "vor": before, "nach": before + gain, "alt": round(was - b["ref"], 1),
                        "neu": round(cut["hoch"] - b["ref"], 1), "fehler": [round(float(np.abs(v - t).mean()), 2), round(err, 2)], "name": b.get("name", ""), "kind": b.get("kind", "")})
        with open(f"{out}/{key}.json", "w", encoding="utf-8") as f:
            json.dump({"weg": gone, "teile": res, "log": log}, f, ensure_ascii=False, separators=(",", ":"))
        print(f"{key}: {len(gone)} geteilt, {sum('grund' in q for q in log)} nicht teilbar", flush=True)


def adopt(src, facade):
    """Funde aus auto() in dom_blocks eintragen, aber nur, wo mehr Dachfläche innerhalb 1 m liegt und auch der mittlere Fehler sinkt"""
    good = bad = 0
    for name in sorted(os.listdir(src)):
        found = json.load(open(os.path.join(src, name), encoding="utf-8"))
        log = [q for q in found["log"] if "grund" not in q]
        assert len(log) == len(found["weg"]) and len(found["teile"]) == 2 * len(log), name
        path = os.path.join(facade, "dom_blocks", name)
        blk = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"weg": [], "teile": []}
        extra = os.path.join(facade, "lod2_parts", name)
        ids = {b["id"] for b in blk["teile"]} | ({b["id"] for b in json.load(open(extra, encoding="utf-8")).get("teile", [])} if os.path.exists(extra) else set())
        n = 0
        for i, q in enumerate(log):
            pair = found["teile"][2 * i:2 * i + 2]
            if q["nach"] <= q["vor"] or q["fehler"][1] >= q["fehler"][0] or q["id"] in blk["weg"]:
                bad += 1
                continue
            assert not ids & {b["id"] for b in pair}, (name, q["id"])
            blk["weg"].append(q["id"])
            blk["teile"] += pair
            n += 1
        good += n
        if n:
            with open(path + ".neu", "w", encoding="utf-8") as f:
                json.dump(blk, f, ensure_ascii=False, separators=(",", ":"))
            os.replace(path + ".neu", path)
    print(good, "Teile übernommen,", bad, "ausgelassen")


def main():
    if sys.argv[1] == "auto":
        return auto(sys.argv[2:])
    if sys.argv[1] == "uebernehmen":
        return adopt(sys.argv[2], sys.argv[3])
    city = {}
    for cut in CUTS:
        k = cut["k"]
        if k not in city:
            city[k] = json.load(open(os.path.join(sys.argv[1], k, "city.json"), encoding="utf-8"))["buildings"]
        old = [b for b in city[k] if b["gid"] == cut["gid"]]
        if len(old) != 1:
            raise SystemExit(f"{cut['gid']}: {len(old)} Teile, erwartet 1")
        parts = split(old[0], cut)
        store(k, cut["gid"], [old[0]["id"]], parts)
        print(cut["gid"], "Traufe %.1f, First %.1f, Anbau %.1f m über Bezug, Flächen %s" % (parts[0]["eave"], max(parts[0]["roof"][1::3]), parts[1]["eave"], [round(Polygon(p["rings"][0]).area) for p in parts]))


if __name__ == "__main__":
    main()
