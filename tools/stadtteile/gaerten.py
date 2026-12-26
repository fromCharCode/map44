"""Vorgärten je Kachel: Lage und Art der Einfriedung an der Grenze zwischen Gehweg und Grundstück.

    python gaerten.py <Zwischenordner> <Ordner der Stadtteilgrenzen> <Kachelordner> <DOM1-Packdateien> [Kachel ...]

Lage: Kante der öffentlichen Fläche (Fahrbahn, Gehweg, Platz) aus splat0.png der Kachel, 0,5 m Raster. Wege und Zufahrten unterbrechen sie.
Welches Haus eine Einfriedung bekommt, in dieser Folge:
  1. belegt: Die Denkmalliste nennt eine Einfriedung (denkmale.json), und vor dem Haus sind mindestens 2 m frei.
  2. gemessen: Entlang der Grenze steht im DOM1 über mehr als die Hälfte der Länge etwas von 0,9 bis 3,2 m Höhe, also eine Hecke.
  3. erschlossen: Wohnhaus der Epochen 5, 7, 8, 9 oder 13, 3 bis 12 m Streifen, und mindestens die Hälfte der nächsten fünf Denkmale der Straße ist eingefriedet.
     Bei freistehenden Häusern ohne Denkmale in der Nähe: mindestens zwei der nächsten fünf Häuser der Straße haben eine gemessene Hecke.
Nie bei Grundstücken, die ein eigenes Modul gestaltet (tools/blasewitz/raum/aussparen.json).
Nie bei Läden im Erdgeschoss und nie bei Häusern mit eigenem Aussehen. Ausgabe: godot/assets/stadtteile/gaerten/<kachel>.json, gelesen von vorgarten.gd.
Eintrag: [Kennung des Hauses, Art, Heckenhöhe in dm oder 0, Tiefe des Streifens in dm, [x0, z0, x1, z1, ...]], der Garten liegt in Laufrichtung links.
"""
import collections
import json
import pickle
import sys
import zlib
from pathlib import Path

import cv2
import numpy as np
import shapely
from scipy.spatial import cKDTree

import tabelle
from tabelle import M, WOHNEN

HIER = Path(__file__).resolve().parent
AUS = HIER / "../../godot/assets/stadtteile/gaerten"
SCHRITT = 0.5
EISEN, LATTEN, MAUER, HECKE, ZAUN = 1, 2, 3, 4, 5            # ZAUN: niedriger Gartenzaun, Bauart nicht belegt, das Spiel lost sie je Grundstück


def flaechen(ordner, strassen):
    """Öffentliche Fläche entlang der Straßen: (roh, bereinigt), 4000 x 4000 Punkte zu 0,5 m"""
    s = cv2.imread(str(ordner / "splat0.png"), cv2.IMREAD_UNCHANGED)
    roh = (s.max(axis=2) > 127).astype(np.uint8)
    zone, kern = np.zeros_like(roh), np.zeros_like(roh)
    for p, b in strassen:
        cv2.polylines(zone, [p], False, 1, int(round((b + 18.0) * 2)))
        cv2.polylines(kern, [p], False, 1, int(round((b + 1.0) * 2)))
    # Baumscheiben und Inseln unter 60 m² gehören zum Gehweg. Als Loch bekam sonst jeder Straßenbaum seinen eigenen Zaun
    _, bild, st, _ = cv2.connectedComponentsWithStats(1 - roh, connectivity=4)
    klein = st[:, cv2.CC_STAT_AREA] < 240
    klein[0] = False
    m = (roh | klein[bild]) & zone
    offen = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    return roh, offen | (kern & (roh | klein[bild]))


def grenzen(m):
    """Kanten der Fläche als gerade Stücke: Punkte im Abstand SCHRITT mit Stücknummer und Normale vom Gehweg weg, in Metern ab Kachelecke"""
    g = cv2.GaussianBlur(m * 255, (0, 0), 1.6)
    g = cv2.resize(g, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR)
    k, _ = cv2.findContours((g > 127).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    P, N, Z = [], [], []
    nr = 0
    for c in k:
        if len(c) < 60:
            continue
        q = cv2.approxPolyDP(c, 1.8, True)[:, 0].astype(float) * 0.25 + 0.125
        for a, b in zip(q, np.roll(q, -1, axis=0)):
            d = b - a
            l = float(np.hypot(*d))
            nr += 1
            if l < 0.3 or min(a.min(), b.min()) < 0.6 or max(a.max(), b.max()) > 1999.4:
                nr += 1
                continue
            t = np.arange(SCHRITT / 2, l, SCHRITT) if l > SCHRITT else np.array([l / 2])
            p = a + d / l * t[:, None]
            n = np.array([-d[1], d[0]]) / l
            i = np.clip(((p[len(p) // 2] + n) * 2).astype(int), 0, 3999)
            if m[i[1], i[0]]:
                n = -n
            P.append(p)
            N.append(np.repeat(n[None], len(p), 0))
            Z.append(np.full(len(p), nr))
        nr += 2                                     # Lücke zwischen zwei Linienzügen
    return np.concatenate(P), np.concatenate(N), np.concatenate(Z)


def kachel(name, ordner, dom, L, baum, U):
    e, n = map(int, name.split("_"))
    x0, z0 = e * 1000 - 411000, 5656200 - (n + 2) * 1000
    city = json.load(open(ordner / "city.json", encoding="utf-8"))
    st = [(np.round((np.array([q[:2] for q in r["pts"]]) - (x0, z0)) * 2).astype(np.int32), r["width"] + r.get("pl", 0) + r.get("pr", 0)) for r in city["roads"] if r["cls"] != "service" and not r["bridge"] and not r["nomv"]]
    if not st:
        return
    roh, m = flaechen(ordner, st)
    P, N, Z = grenzen(m)
    W = P + (x0, z0)
    pk = shapely.points(W)
    i, j = baum.query(pk, predicate="dwithin", distance=16.0)
    d = shapely.distance(pk[i], U[j])
    o = np.lexsort((d, i))
    i, j, d = i[o], j[o], d[o]
    e1 = np.r_[True, i[1:] != i[:-1]] if len(i) else np.zeros(0, bool)
    i, j, d = i[e1], j[e1], d[e1]
    v = shapely.get_coordinates(shapely.shortest_line(pk[i], U[j]))[1::2] - W[i]
    tief = np.einsum("ij,ij->i", v, N[i])
    quer = np.sqrt(np.maximum(d * d - tief * tief, 0))
    ok = (tief > 1.0) & (quer < 9.0)
    # frei: 1 m hinter der Grenze liegt weder Weg noch Zufahrt
    innen = ((P[i] + N[i] * 1.0) * 2).astype(int).clip(0, 3999)
    offen = roh[innen[:, 1], innen[:, 0]] > 0
    # Höhe über Gelände dicht hinter der Grenze
    h1 = np.cumsum(np.frombuffer(zlib.decompress((dom / name).read_bytes()), "<i2").reshape(2000, 2000), 1, dtype=np.int16) * 0.1 - 112.77
    g1 = np.fromfile(ordner / "terrain.f32", "<f4").reshape(2000, 2000)
    q = np.stack([(P[i] + N[i] * a).astype(int).clip(0, 1999) for a in (0.3, 0.8, 1.3)])
    hoch = (h1 - g1)[q[..., 1], q[..., 0]].max(axis=0)
    # Mauern und Zäune der Karte gehen vor
    zaun = [shapely.linestrings([q[:2] for q in b["pts"]]) for b in city["barriers"] if len(b["pts"]) > 1]
    if zaun:
        offen |= shapely.distance(pk[i], shapely.union_all(zaun)) < 2.5
    laden = {s[0] for s in city.get("life", {}).get("shops", [])}
    T = collections.defaultdict(list)
    for a in np.flatnonzero(ok):
        T[int(j[a])].append(a)
    for k, a in T.items():
        h = L[k]
        if h["fest"] or h["stil"] in (2, 4, 5) or h["flaeche"] < 60:
            continue
        a = np.array(a)
        a = a[np.argsort(i[a], kind="stable")]
        h["streifen"] = min(h.get("streifen", 99.0), float(np.percentile(tief[a], 5)))
        b = a[~offen[a]]
        if len(b) < 8:
            continue
        w = hoch[b]
        sicht = w < 3.4
        hecke = (w >= 0.9) & (w <= 3.2)
        h.setdefault("rand", []).append(dict(kachel=name, i=i[b], p=W[i[b]], z=Z[i[b]], tief=tief[b], n=N[i[b]]))
        h["hs"] = h.get("hs", 0) + int(sicht.sum())
        h["hh"] = h.get("hh", []) + w[hecke].tolist()
        h["laden"] = h["gid"] in laden


def art(h, nd, nh):
    """(Art, Heckenhöhe in dm, Herkunft) oder None"""
    m, s = h["m"], h["streifen"]
    hecke = len(h["hh"]) >= 8 and len(h["hh"]) > 0.55 * max(h["hs"], 1)
    hd = int(round(np.clip(np.median(h["hh"]), 0.9, 2.2) * 10)) if hecke else 0
    beleg = bool(m & M["Einfriedung"])
    if s < 2.0 or h.get("laden") and not beleg:
        return None
    alt = h["era"] in (3, 4, 5, 6, 7, 13)
    if beleg:
        if m & M["Hecke"]:
            return HECKE, hd or 14, "belegt"
        if m & M["Zaun aus Holz"]:
            return LATTEN, hd, "belegt"
        if m & M["Einfriedungsmauer"] and not m & M["Zaun aus Eisen"]:
            return MAUER, hd, "belegt"
        return (EISEN if alt or m & M["Zaun aus Eisen"] or h["stil"] != 3 else ZAUN), hd, "belegt"
    if h["art"] not in WOHNEN or s > 14.0:
        return None
    if h["era"] in (5, 7, 8, 9, 13) and 3.0 <= s <= 12.0 and nd >= 0.5:
        return (EISEN if alt else ZAUN), hd, "erschlossen"
    if hecke:
        return HECKE, hd, "gemessen"
    if h["frei"] and h["g"] <= 3 and 2.0 <= s <= 12.0 and h["era"] not in (1, 2, 12, 15) and nd < 0 and nh >= 2:
        return (EISEN if alt else ZAUN), 0, "erschlossen"
    return None


def main():
    cache, geo, tiles, dom = (Path(a) for a in sys.argv[1:5])
    L, F, T, P = tabelle.lade(cache, geo)
    D = json.loads((HIER / "denkmale.json").read_text(encoding="utf-8"))["haus"]
    G, NA = tabelle.geschuetzt([cache / "building_fix_geb.gd"])
    neu = {}
    for f in (HIER / "../../godot/assets/stadtteile").glob("*_*.json"):
        neu.update(json.loads(f.read_text(encoding="utf-8"))["h"])
    for h in L:
        e = D.get(h["gid"].removeprefix("DESNAT"))
        h["m"] = e[5] if e else 0
        h["dkm"] = e is not None
        h["fest"] = h["gid"] in G or h["name"] in NA
        t = neu.get(h["gid"])
        if isinstance(t, list):
            h["stil"] = t[1] if len(t) > 1 and t[1] >= 0 else h["stil"]
            h["era"] = t[2] if len(t) > 2 and t[2] >= 0 else h["era"]
    L = [h for h in L if h["flaeche"] >= 45 and h["first"] >= 4.0]
    U = np.array([h["umriss"] for h in L], object)
    baum = shapely.STRtree(U)
    namen = sys.argv[5:] or sorted(p.name for p in tiles.iterdir() if (p / "city.json").exists())
    fremd = {g for w in json.loads((HIER / "../blasewitz/raum/aussparen.json").read_text(encoding="utf-8")).values() for g in w["gid"]}
    zahl = collections.Counter()
    for k in namen:
        kachel(k, tiles / k, dom, L, baum, U)
    # Straße je Haus und die nächsten Nachbarn an derselben Straße
    S = pickle.load(open(cache / "teile.pkl", "rb"))["strassen"]
    ln, lg = zip(*[(s, shapely.linestrings(l)) for s, a in S.items() for l in a if len(l) > 1])
    R = [h for h in L if "rand" in h]
    X = np.array([(h["x"], h["z"]) for h in R])
    q = shapely.STRtree(lg).query_nearest([h["umriss"] for h in R], all_matches=False)
    for a, b in zip(*q):
        R[a]["strasse"] = ln[b]
    je = collections.defaultdict(list)
    for a, h in enumerate(R):
        je[h.get("strasse", "")].append(a)
    XD, ID = X, [a for a, h in enumerate(R) if h["dkm"]]
    baumd = cKDTree(X[ID] if ID else np.zeros((1, 2)) - 1e9)
    aus = collections.defaultdict(list)
    for s, l in je.items():
        l = np.array(l)
        for a in l:
            r = np.hypot(*(X[l] - X[a]).T)
            o = l[np.argsort(r)]
            o = [b for b in o if b != a and np.hypot(*(X[b] - X[a])) < 150]
            dk = [b for b in o if R[b]["dkm"]][:5]
            if len(dk) < 2:                                  # zu wenige in der Straße: die nächsten fünf im Umkreis von 200 m
                dk = [b for b in (ID[c] for c in baumd.query(XD[a], k=6, distance_upper_bound=200.0)[1] if c < len(ID)) if b != a][:5]
            nd = np.mean([bool(R[b]["m"] & M["Einfriedung"]) for b in dk]) if len(dk) >= 2 else -1
            nh = sum(len(R[b]["hh"]) >= 8 and len(R[b]["hh"]) > 0.55 * R[b]["hs"] for b in o[:5])
            h = R[a]
            w = art(h, nd, nh)
            if not w or h["gid"] in fremd:
                zahl["ohne"] += 1
                continue
            zahl[w[2], ("", "Eisen", "Latten", "Mauer", "Hecke", "Zaun")[w[0]]] += 1
            zahl["mit Hecke"] += w[1] > 0
            stadt = h["stadtteil"]
            zahl["Stadtteil", stadt] += 1
            for g in h["rand"]:
                # zusammenhängende Läufe: aufeinanderfolgende Randpunkte, Knicke bleiben als Punkte erhalten
                i, p, z = g["i"], g["p"], g["z"]
                nach = np.flatnonzero((np.diff(i) != 1) | (np.diff(z) > 1) | (np.hypot(*np.diff(p, axis=0).T) > 1.2)) + 1
                for u in np.split(np.arange(len(i)), nach):
                    if len(u) < 3:
                        continue
                    c = [p[u[0]]] + [p[b] for x, b in zip(u[:-1], u[1:]) if z[x] != z[b]] + [p[u[-1]]]
                    c = np.round(shapely.get_coordinates(shapely.LineString(c).simplify(0.12)), 2)
                    lang = float(np.hypot(*np.diff(c, axis=0).T).sum())
                    if lang < 2.5:
                        continue
                    if (c[1] - c[0]) @ np.array([-g["n"][u[0]][1], g["n"][u[0]][0]]) < 0:      # Garten immer auf derselben Seite der Laufrichtung
                        c = c[::-1]
                    zahl["Meter", ("", "Eisen", "Latten", "Mauer", "Hecke", "Zaun")[w[0]]] += lang
                    aus[g["kachel"]].append([h["gid"], w[0], w[1], int(h["streifen"] * 10), c.ravel().tolist()])
    AUS.mkdir(parents=True, exist_ok=True)
    for k in namen:
        z = AUS / (k + ".json")
        z.unlink(missing_ok=True)
        if aus[k]:
            z.write_text("[\n" + ",\n".join(json.dumps(a, separators=(",", ":")) for a in sorted(aus[k], key=lambda a: a[0])) + "\n]\n", encoding="utf-8")
    print(len(namen), "Kacheln,", sum(map(len, aus.values())), "Züge,", sum((AUS / (k + ".json")).stat().st_size for k in namen if aus[k]) // 1024, "KB")
    for k, v in sorted(zahl.items(), key=str):
        print(k, round(v))


if __name__ == "__main__":
    main()
