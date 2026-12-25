"""Schreibt schwebebahn.json: Achse, Schienenhöhe, Stützen. Rechnet aus DOM1/DGM1 (GeoSN) und der OSM-Achse.

Aufruf: python sb_masse.py <ordner mit geo.py> <ausgabe.json>. geo.py liefert dom(x, z) und ter(x, z) in Spielkoordinaten.
Die Achse ist eine Gerade mit angesetztem Kreisbogen (R 130 m) und kurzer Geraden in der Talstation. t = Grundrissweg ab Bogenende.
"""
import json
import sys

import numpy as np

sys.path.insert(0, sys.argv[1])
from geo import dom, ter  # noqa: E402

A = np.array([6104.17, -279.06])
U = np.array([0.95340829, -0.30168301])
N0 = np.array([-U[1], U[0]])
R, TB, QUER, WINKEL = 130.0, -2.0, 0.2, np.radians(17.4)
ABSTAND = 2.75          # Fahrbahnmitte zur Achse
FREI = [-34.5, -26.7, -19.0, -8.6, -0.22, 8.26, 16.75, 24.92, 33.17, 41.15, 49.22, 57.93, 65.75, 74.11, 82.04, 90.26, 98.41, 106.75, 114.75,
        122.38, 131.04, 139.14, 147.21, 154.93, 163.13, 171.08]


def punkt(t):
    if t >= TB:
        return A + U * t + N0 * QUER
    a = np.arctan2(U[1], U[0])
    d = TB - t
    m = min(d, R * WINKEL)
    al = m / R
    x = A + U * TB + N0 * QUER + R * np.array([np.sin(a - al) - np.sin(a), -np.cos(a - al) + np.cos(a)])
    return x - np.array([np.cos(a - al), np.sin(a - al)]) * (d - m)


t = np.arange(-72.0, 212.01, 0.5)
P = np.array([punkt(a) for a in t])
E = np.gradient(P, axis=0)
E /= np.hypot(*E.T)[:, None]
N = np.c_[-E[:, 1], E[:, 0]]
# Hüllkurve der Trägeroberkante aus beiden Fahrbahnen: Quantil 75 % eines Ausgleichs dritten Grades
T, Y = [], []
for i in range(len(t)):
    if -40.5 < t[i] < 174:
        for q in (-ABSTAND, ABSTAND):
            m = max(dom(*(P[i] + N[i] * (q + d))) for d in (-0.3, 0, 0.3))
            if m - ter(*(P[i] + N[i] * q)) > 2.5:
                T.append(t[i] / 100)
                Y.append(m)
V, Y, w = np.vander(np.array(T), 4), np.array(Y), np.ones(len(T))
for _ in range(120):
    p = np.linalg.lstsq(V * w[:, None] ** 0.5, Y * w ** 0.5, rcond=None)[0]
    e = Y - V @ p
    w = np.where(e > 0, 0.75, 0.25) / np.maximum(abs(e), 0.04)
so = np.polyval(p, t / 100) + 0.05
joche = []
for a in FREI:
    c = punkt(a)
    i = int(round((a - t[0]) / 0.5))
    joche.append({"t": a, "boden": [round(ter(*(c + N[i] * q)), 2) for q in (-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5)]})
k = slice(0, None, 2)
json.dump({"quelle": "DOM1/DGM1 GeoSN (dl-de/by-2-0), Achse OpenStreetMap (ODbL)", "t0": float(t[0]), "schritt": 1.0, "abstand": ABSTAND,
           "achse": [[round(float(x), 3), round(float(y), 3), round(float(z), 3)] for (x, z), y in zip(P[k], so[k])], "joche": joche,
           "halt_tal": -52.0, "halt_berg": 188.5, "fahrzeit": 270.0, "tempo": 1.1, "abfahrt_minuten": [6, 21, 36, 51], "betrieb": [9.5, 20.0]},
          open(sys.argv[2], "w"), separators=(",", ":"))
print(len(P[k]), "Punkte, Stützen", len(joche), "SO", so[0].round(2), so[-1].round(2))
