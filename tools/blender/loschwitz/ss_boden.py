"""Geländeeingriffe der Standseilbahn als Zellenliste in standseilbahn.json: Trasse, Hangmauern, Tunnelmünder, Graben unter dem Viadukt.

Aufruf: python ss_boden.py <terrain.f32 der Kachel 416_5656> [prüfbild.npy]. Je Zelle (1 m, Mitte auf halben Metern) steht dort [x, z, Höhe in cm]
als Folge: x-Anfang, z, Anzahl, Höhen. Das Spiel setzt die Werte im Raster ein (loschwitz.gd, _flicken).
"""
import json
import os
import sys

import numpy as np

from ss_achse import D, NULL, TUNNEL, bahn, VIADUKT, WEG, ZIEL, ausweiche, boden, offen, seite, so

X0, Z0 = 5000, -1800
roh = np.fromfile(sys.argv[1], "<f4").reshape(2000, 2000)
A = np.array(D["achse"])
P = A[:, [0, 2]]
E = np.gradient(P, axis=0)
E /= np.hypot(*E.T)[:, None]
N = np.c_[-E[:, 1], E[:, 0]]
T0 = D["t0"]


def lagen():
    """Alle Zellen bis 9 m neben der Achse: (Zeile, Spalte, t, q)"""
    aus = {}
    for i in range(0, len(P)):
        for z in range(int(P[i, 1]) - 10, int(P[i, 1]) + 11):
            for x in range(int(P[i, 0]) - 10, int(P[i, 0]) + 11):
                d = (x + 0.5 - P[i, 0]) ** 2 + (z + 0.5 - P[i, 1]) ** 2
                if d < 90 and d < aus.get((z, x), (1e9,))[0]:
                    aus[z, x] = (d, i)
    for (z, x), (_, i) in aus.items():
        e = np.array([x + 0.5, z + 0.5]) - P[i]
        yield z, x, T0 + i + float(e @ E[i]), float(e @ N[i])


def hoehe(t, q, h):
    a = abs(q)
    s = 1 if q > 0 else -1
    y = so(t)
    w = ausweiche(t)
    for k, (u, o) in enumerate(TUNNEL):
        # Hinter der Stirnmauer steht der Hang, sonst sähe man über den Mund hinweg in ein Loch
        for m, r in ((u, 1), (o, -1)):
            d = (t - m) * r
            if 0 <= d <= 0.9 and a < 3.2:
                return y - 0.32          # die Stufe im Gelände liegt hinter der Stirnmauer
            if 0.9 < d < 8 and a < 5.6:
                oben = {17.0: 5.4, 100.8: 5.6, 471.5: 5.6, 519.3: 5.3}[m]
                h = max(h, so(m) + oben - (0 if d < 5 else (d - 5) * 1.5))
    if VIADUKT[0] < t < VIADUKT[1]:
        if 317.5 < t and a < 4.6:
            b = (q + 5) / 10
            return boden(t, -5) * (1 - b) + boden(t, 5) * b - 0.05
        return h
    if t > 532.6:                                           # Bergstation: Halle und Bahnsteig
        return min(h, so(min(t, 550.0)) - 0.35) if t < 560.6 and -5.3 < q < 3.2 else h
    if WEG[0] < t < WEG[1] or not (offen(t) or t < 17.3 or t > 519.0) or t < -6.2:
        return h
    if t < 17.3:                                            # Talhalle zwischen Hangmauer und rechter Brüstung
        return min(h, y - 0.30) if -5.3 < q < 3.6 else h
    g = seite(t, s)
    if g > 0.6:
        return y - 0.32 if a < 3.2 else max(h, y + g - 0.15) if a < 4.3 else h
    if g < -0.7:
        return y - 0.32 if a < 1.2 else min(h, y + g + 0.25) if a < 3.4 else h
    return y - 0.32 if a < 1.8 else min(h, y - 0.10 + (a - 1.8) * 0.4) if a < 3.0 else h


neu = {}
hoch = tief = 0.0
for z, x, t, q in lagen():
    h = float(roh[z - Z0, x - X0])
    w = hoehe(t, q, h)
    if abs(w - h) > 0.03:
        neu[z, x] = w
        hoch, tief = max(hoch, w - h), min(tief, w - h)
folge = []
for z in sorted({k[0] for k in neu}):
    xs = sorted(k[1] for k in neu if k[0] == z)
    lauf = [xs[0]]
    for x in xs[1:] + [None]:
        if x is not None and x == lauf[-1] + 1:
            lauf.append(x)
            continue
        folge += [lauf[0], z, len(lauf)] + [round(neu[z, i] * 100) for i in lauf]
        lauf = [x]
d = json.load(open(os.path.join(ZIEL, "standseilbahn.json")))
d["gelaende"] = folge
d["tunnel"] = [[a, b, 2.15] for a, b in TUNNEL]
# Betriebslicht: [x, y, z, Reichweite, Stärke]
LICHT = [(-3.5, 0.0, 4.2, 9, 1.0), (4.0, -1.0, 4.4, 9, 1.0), (11.5, -1.0, 4.4, 9, 1.0), (537.5, -1.5, 4.3, 9, 1.0), (545.0, -1.5, 4.3, 9, 1.0), (554.0, -1.5, 3.4, 9, 0.9), (551.5, -15.2, 3.0, 8, 0.8)]
LICHT += [(t, 0.0, 2.6, 10, 0.55) for t in (24.0, 41.0, 58.0, 75.0, 92.0, 480.0, 497.0, 511.0)]
d["lichter"] = [[round(float(c), 2) for c in bahn(t, q, 0) + NULL + [0, h, 0]] + [r, k] for t, q, h, r, k in LICHT]
d["wagenlicht"] = 2.5
# Freihalten: Abstand der Kronen von der Achse, so tief darf ein Wipfel unter der Schiene enden, Streifen ohne Gras [von, bis, halbe Breite]
d["schneise"], d["tief"] = 3.9, 1.5
d["kahl"] = [[-8, 17.5, 6], [100, 212, 2.6], [225, 234, 2.6], [333, 472, 2.6], [519, 561, 6]]
d["uhren"] = False
d["wagen"] = {"datei": "ss_wagen", "neigung": 0.18, "drehzapfen": 2.9}
json.dump(d, open(os.path.join(ZIEL, "standseilbahn.json"), "w"), separators=(",", ":"))
print(len(neu), "Zellen, höchstens %.1f m angehoben und %.1f m abgesenkt," % (hoch, -tief), len(json.dumps(folge)) // 1000, "kB")
if len(sys.argv) > 2:
    for (z, x), w in neu.items():
        roh[z - Z0, x - X0] = w
    np.save(sys.argv[2], roh[-900 - Z0:-300 - Z0, 5900 - X0:6300 - X0])
