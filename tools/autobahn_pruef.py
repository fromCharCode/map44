#!/usr/bin/env python3
"""Prüft assets/strasse/autobahn/*.json ohne Spiel: Planken und Pfosten auf der Fahrbahn, Lücken im Mittelstreifen, Knicke der
Netzkanten, Sprünge der Fahrstreifen an Knoten, Ein- und Ausfahrten außerhalb des Üblichen. Aufruf: autobahn_pruef.py [Bericht.json aus autobahn_bau.py]"""
import json, os, sys, glob, math, collections
import numpy as np, shapely
from shapely.strtree import STRtree
HIER = os.path.dirname(os.path.abspath(__file__))
D = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(HIER + "/../godot/assets/strasse/autobahn/*.json")}
fl, fy = [], []
for o in D.values():
    for q in o.get("decke", []):
        fl.append(shapely.Polygon([(q[2], q[3]), (q[4], q[5]), (q[14], q[15]), (q[12], q[13])])); fy.append((q[10] + q[11]) / 2)
fl = [p if p.is_valid else p.buffer(0) for p in fl]
T = STRtree(fl); fy = np.array(fy)
def tief(x, y, z):
    """wie weit liegt der Punkt innerhalb der Decke (m)"""
    m = 0.0
    for i in T.query(shapely.Point(x, z), predicate="intersects"):
        if abs(fy[i] - y) < 2.5: m = max(m, fl[i].boundary.distance(shapely.Point(x, z)), 0.01)
    return m
z = collections.Counter(); aus = collections.defaultdict(list)
for k, o in D.items():
    for q in o.get("planke", []):
        P = np.array(q[5:]).reshape(-1, 3); z["planke_m"] += np.hypot(*np.diff(P[:, :2], axis=0).T).sum()
        z["planke_stuecke"] += 1; z["absenkungen"] += q[2] + q[3]
        for p in P[:: max(len(P) // 4, 1)]:
            if tief(p[0], p[2], p[1]) > 0.12: aus["planke_auf_fahrbahn"].append((k, q[0], round(p[0]), round(p[1])))
        s = np.abs(np.diff(P[:, 2])) / np.maximum(np.hypot(*np.diff(P[:, :2], axis=0).T), 0.1)
        if s.max() > 0.16: aus["planke_steil"].append((k, q[0], round(P[s.argmax(), 0]), round(P[s.argmax(), 1]), round(float(s.max()), 2)))
        w = np.diff(P[:, :2], axis=0); w = np.unwrap(np.arctan2(w[:, 1], w[:, 0]))
        if len(w) > 1 and np.abs(np.diff(w)).max() > 0.22: aus["planke_knick"].append((k, q[0], round(P[len(P) // 2, 0]), round(P[len(P) // 2, 1]), round(float(np.degrees(np.abs(np.diff(w)).max())))))
    for q in o.get("pfosten", []):
        z["leitpfosten"] += 1
        if tief(q[0], q[2], q[1]) > 0.1: aus["pfosten_auf_fahrbahn"].append((k, round(q[0]), round(q[1])))
    for a in ("notruf", "daempfer", "wand", "busch", "refl", "sperr", "linie", "decke", "bankett"): z[a] += len(o.get(a, []))
# Fahrstreifen an Knoten: Mitte des rechten Streifens der ankommenden Kante gegen den nächsten Streifen der abgehenden
an, ab = collections.defaultdict(list), collections.defaultdict(list)
for k, o in D.items():
    for q in o.get("wege", []):
        p = np.array(q[8])
        d = np.diff(p[:, :2], axis=0); l = np.hypot(*d.T); z["wege_m"] += l.sum()
        w = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
        if len(w) > 1:
            kr = np.abs(np.diff(w)) / np.maximum((l[1:] + l[:-1]) / 2, 0.5)
            if kr.max() > 1 / 12: aus["weg_knick"].append((k, q[1], round(p[kr.argmax() + 1, 0]), round(p[kr.argmax() + 1, 1]), round(1 / kr.max(), 1)))
        br, pl, pr, ml, lw, mr = q[2:8]; n = max(int(round((br - ml - mr) / lw)), 1)
        for ende, i, j in ((ab, 0, 1), (an, -1, -2)):
            t = (p[1, :2] - p[0, :2]) if i == 0 else (p[-1, :2] - p[-2, :2]); t /= max(np.hypot(*t), 1e-6)
            m = [p[i, :2] + np.array([-t[1], t[0]]) * (-br / 2 + pl + ml + lw * (s + 0.5)) for s in range(n)]
            ende[(round(p[i, 0] / 25), round(p[i, 1] / 25))].append((p[i], t, m, q[1], k))
sprung = []
B = [b for v in ab.values() for b in v]; bx = np.array([b[0][:2] for b in B])
for v in an.values():
    for p, t, m, i, k in v:
        d = np.hypot(*(bx - p[:2]).T); c = [B[c] for c in np.nonzero(d < 14)[0] if B[c][1] @ t > 0.8 and abs(B[c][0][2] - p[2]) < 2]
        if not c: continue
        s = max(min(np.abs((q - w) @ np.array([-t[1], t[0]])) for b in c for w in b[2]) for q in m)
        sprung.append(s)
        if s > 1.0: aus["streifen_ohne_fortsetzung"].append((k, i, round(p[0]), round(p[1]), round(float(s), 1)))
print({a: round(float(b)) for a, b in z.items()})
print("Knoten", len(sprung), "Streifenversatz Median %.2f, 90 %% unter %.2f m" % (np.median(sprung), np.percentile(sprung, 90)))
for a, b in aus.items(): print(a, len(b), b[:9])
if len(sys.argv) > 1:
    b = json.load(open(sys.argv[1])); r = b["rampen"]
    print("Rampen", len(r), collections.Counter(q["art"] for q in r), "Sperrfläche m", np.percentile([q["sperrflaeche_m"] for q in r], [0, 10, 50, 90, 100]).round().tolist())
    f = [q[1] for q in b["fs_laenge"]]
    print("Ein-/Ausfädelungsstreifen", len(f), "Länge m", np.percentile(f, [0, 10, 50, 90, 100]).round().tolist(), "kürzer als 100 m:", sum(v < 100 for v in f), "ohne eigenen Streifen:", len(b["ohne_streifen"]))
