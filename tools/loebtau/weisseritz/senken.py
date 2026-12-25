"""Ebene Bermen vor den Ufermauern der Weißeritz: Senkungsflächen für das Höhenraster.

Das Bodenmodell läuft vor den senkrechten Ufermauern als Rampe von bis zu 7 m Breite und 5 m Höhe aus, im Spiel steckten die Mauern
deshalb fast ganz im Boden. Das Oberflächenmodell (GeoSN, DOM1 vom 30.11.2024) zeigt die Bermen eben bis an die Mauer. Bäume und
Mauerkronen heben es stellenweise an, deshalb zählt je Abstand zur Mauer ein niedriger Wert aus mindestens 30 m Uferlänge.

Eingabe: Kachelordner (city.json, terrain.f32), Oberflächenmodell als Feld 2000 x 2000 in m NHN, bett.json. Ausgabe: senken.json mit
Flächen [[x, z], ..., Höhe] wie city["height_caps"].

Aufruf: python senken.py <Kachelordner> <dom.npy> <bett.json> <senken.json>
"""
import json
import sys

import numpy as np

ordner, dom, bett, aus = sys.argv[1:5]
X0, Z0, NN = -3000.0, 200.0, 112.77      # Kachel 408_5654, Bezugshöhe des Spiels
VON, BIS = 405.0, 2197.0
SCHRITT = 4.0
WEIT = 9                                 # so viele Meter vor der Mauer werden geprüft
LUFT = 0.45                              # Abstand der Senkung zur Mauerlinie
# Mittlere Berme über Wasser 1, 2, 3 m vor der Mauer in den baumfreien Strecken. Gilt als Annahme, wo Kronen den Boden ganz verdecken
BERME = [1.1, .8, .5, .35, .3, .3, .3, .3, .3]

city = json.load(open(ordner + "/city.json"))
R = np.fromfile(ordner + "/terrain.f32", "<f4").reshape(2000, 2000)
D = np.load(dom).astype(float)
if np.nanmedian(D) > 90:
    D = D - NN


def lesen(f, p):
    u, v = p[0] - X0 - .5, p[1] - Z0 - .5
    i, j = int(np.floor(u)), int(np.floor(v))
    if not (0 <= i < 1999 and 0 <= j < 1999):
        return np.nan
    a, b = u - i, v - j
    return (f[j, i] * (1 - a) + f[j, i + 1] * a) * (1 - b) + (f[j + 1, i] * (1 - a) + f[j + 1, i + 1] * a) * b


mauern = []
for m in city["barriers"]:
    if m["kind"] == "retaining_wall" and not m.get("bridge"):
        p = np.array([q[:2] for q in m["pts"]], float)
        mauern += [(p[i], p[i + 1]) for i in range(len(p) - 1)]


def mauer(o, d, weit=21.0):
    best = None
    for p, q in mauern:
        e = q - p
        n = d[0] * e[1] - d[1] * e[0]
        if abs(n) < 1e-9:
            continue
        w = p - o
        t, u = (w[0] * e[1] - w[1] * e[0]) / n, (w[0] * d[1] - w[1] * d[0]) / n
        if 2.0 < t < weit and 0 <= u <= 1 and (best is None or t < best):
            best = t
    return best


# Flussachse gleichmäßig teilen, Sohle geglättet als Bezug für das Längsgefälle
P = np.array([r[:2] for r in json.load(open(bett))], float)
s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
S = np.arange(0, s[-1], SCHRITT)
A = np.c_[np.interp(S, s, P[:, 0]), np.interp(S, s, P[:, 1])]
T = np.gradient(np.apply_along_axis(lambda v: np.convolve(np.pad(v, 2, "edge"), np.ones(5) / 5, "valid"), 0, A), axis=0)
T /= np.hypot(*T.T)[:, None]
sohle = np.array([lesen(R, a) for a in A])
sohle = np.convolve(np.pad(np.minimum(sohle, np.nanmedian(sohle) + 60), 6, "edge"), np.ones(13) / 13, "valid")

flaechen, weg = [], 0.0
for seite in (-1, 1):
    N = np.c_[-T[:, 1], T[:, 0]] * seite
    ort = [mauer(A[i], N[i]) if VON < A[i, 1] < BIS else None for i in range(len(A))]
    roh = np.full((len(A), WEIT), np.nan)
    for i, t in enumerate(ort):
        for k in range(WEIT):
            if t is not None and t - k - 1 > 1.0:
                roh[i, k] = lesen(D, A[i] + N[i] * (t - k - 1)) - sohle[i]
    soll = np.full_like(roh, np.nan)
    for i in range(len(A)):
        for k in range(WEIT):
            if ort[i] is None or ort[i] - k - 1 <= 1.0:
                continue
            ist = lesen(R, A[i] + N[i] * (ort[i] - k - 1)) - sohle[i]
            # Unter geschlossenen Kronen gibt es keine Lücke bis zum Boden, dann zählt die Berme weiter ober- und unterhalb. Liegen beide
            # Modelle gleich hoch, ist die Böschung echt
            for m in (15, 25, 40, 60):
                r = int(round(m / SCHRITT))
                v = roh[max(i - r, 0):i + r + 1, k]
                v = v[~np.isnan(v)]
                if len(v) > 2:
                    soll[i, k] = max(np.percentile(v, 20), 0.15)
                    if soll[i, k] < 1.0 or abs(soll[i, k] - ist) < 0.4:
                        break
            if np.isnan(soll[i, k]) or (soll[i, k] > BERME[k] and abs(soll[i, k] - ist) >= 0.4):
                soll[i, k] = BERME[k]
        # dicht an der Mauer mischt das 1-m-Raster schon die Krone hinein
        soll[i, 0] = np.nanmin([soll[i, 0], soll[i, 1] + 0.2]) if not np.isnan(soll[i, 1]) else soll[i, 0]
        for k in range(1, WEIT):
            if soll[i, k] > soll[i, k - 1] + 0.05:           # zur Mauer hin fällt keine Berme ab, höher heißt Baum oder Strauch
                soll[i, k] = soll[i, k - 1] + 0.05
    for i in range(len(A) - 1):
        if ort[i] is None or ort[i + 1] is None or abs(ort[i] - ort[i + 1]) > 3.0:
            continue
        a, b = A[i], A[i + 1]
        for von, bis in ((0, 3), (3, WEIT)):
            h = np.nanmean(soll[i:i + 2, von:bis]) if not np.all(np.isnan(soll[i:i + 2, von:bis])) else np.nan
            if np.isnan(h) or h > 3.0:
                continue
            y = h + (sohle[i] + sohle[i + 1]) / 2
            ist = [lesen(R, A[j] + N[j] * (ort[j] - k - 1)) for j in (i, i + 1) for k in range(von, bis) if ort[j] - k - 1 > 1.0]
            if not ist or max(ist) - y < 0.30:
                continue
            q = [a + N[i] * (ort[i] - LUFT - von), b + N[i + 1] * (ort[i + 1] - LUFT - von),
                 b + N[i + 1] * max(ort[i + 1] - LUFT - bis, 1.0), a + N[i] * max(ort[i] - LUFT - bis, 1.0)]
            flaechen.append([[round(float(c), 2) for c in e] for e in q] + [round(float(y), 2)])
            weg += sum(max(v - y, 0) for v in ist) / len(ist) * SCHRITT * (bis - von)
json.dump(flaechen, open(aus, "w"), separators=(",", ":"))
print(len(flaechen), "Flächen, abgetragen rund %d m³" % weg)
