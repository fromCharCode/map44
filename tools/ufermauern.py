#!/usr/bin/env python3
"""Betonmauern am Unterlauf der Weißeritz, die in der Karte fehlen -> godot/assets/bruecken/ufermauern.json

Zwischen der Brücke an der Mündung und der Hamburger Straße steht das Gerinne zwischen zwei senkrechten Betonmauern (Commons-Fotos
„Brücke Hamburger Straße 011“ vom 2.5.2025 und „Elbtal Dresden 042“ vom 12.5.2024). Die Karte führt sie nicht, das Höhenraster zeigt
sie als Absatz von 4 bis 6 m auf 1,5 m Breite. Gemessen wird alle 0,5 m quer zum Lauf: Mauerkante auf halber Höhe, Krone dahinter, Fuß davor.

Aufruf: ufermauern.py <Datenordner>
"""
import json, sys, pathlib
import numpy as np
from scipy.ndimage import map_coordinates, median_filter, uniform_filter1d

DATA = pathlib.Path(sys.argv[1]) / "tiles"
OUT = pathlib.Path(__file__).resolve().parent.parent / "godot/assets/bruecken/ufermauern.json"
# Achse des Laufs, Strecke je Ufer (Brückenkanten im Luftbild vom Frühjahr 2025), Seite (+1 = West), Zaun
A, B = np.array([-2992.0, -1445.0]), np.array([-2972.0, -1333.5])
LAUF = [("Ost", -1, 2.0, 100.5), ("West", 1, 11.0, 91.0)]
FEST = {"West": 1}      # so viele Felder am südlichen Ende grenzen an den Gehweg der Hamburger Straße


def tile(key):
    e, n = map(int, key.split("_"))
    h = np.fromfile(DATA / key / "terrain.f32", "<f4").reshape(2000, 2000).astype(float)
    return h, e * 1000 - 411000, 5656200 - (n * 1000 + 2000)


w, _, z0 = tile("406_5656")
o, x1, _ = tile("408_5656")
H = np.concatenate([w[:, 1900:], o[:, :120]], 1)                    # beide Kacheln: Die Westmauer kreuzt x = -3000
X0 = x1 - 100


def boden(p):
    return map_coordinates(H, [p[..., 1] - z0 - 0.5, p[..., 0] - X0 - 0.5], order=1)


d = (B - A) / np.hypot(*(B - A))
n = np.array([-d[1], d[0]])                                         # zeigt nach Westen
res = []
for name, seite, s0, s1 in LAUF:
    s = np.arange(s0, s1 + 0.01, 0.5)
    t = np.arange(0.0, 27.0, 0.25)
    p = A + d * s[:, None, None] + n * (seite * t)[None, :, None]
    y = boden(p)
    kante, krone, fuss = [], [], []
    for r in y:
        stieg = r[4:] - r[:-4]                                      # auf 1 m
        k = int(np.argmax(stieg)) + 2
        lo, hi = r[max(k - 14, 0):k - 5].min(), np.median(r[k + 10:k + 18])
        mitte = (lo + hi) / 2
        j = k
        while j > 0 and r[j] > mitte:
            j -= 1
        while r[j + 1] < mitte:
            j += 1
        kante.append(t[j] + 0.25 * (mitte - r[j]) / max(r[j + 1] - r[j], 0.01))
        krone.append(hi)
        fuss.append(lo)
    glatt = lambda v, a, b: uniform_filter1d(median_filter(np.array(v), a, mode="nearest"), b, mode="nearest")
    kante, krone, fuss = glatt(kante, 15, 9), glatt(krone, 21, 17), glatt(fuss, 21, 17)
    q = A + d * s[:, None] + n * (seite * kante)[:, None]
    # auf wenige Punkte: alle 5 m, die Mauer besteht aus geraden Feldern
    ix = sorted(set(list(range(0, len(s), 10)) + [len(s) - 1]))
    if len(ix) > 2 and s[ix[-1]] - s[ix[-2]] < 2.0:
        ix.pop(-2)
    pts = [[round(float(q[i][0]), 2), round(float(q[i][1]), 2), round(float(krone[i]), 2), round(float(fuss[i]), 2)] for i in ix]
    # Wasserseite: vom Ufer zur Achse
    res.append({"name": name, "wasser": [round(float(-seite * n[0]), 4), round(float(-seite * n[1]), 4)], "fest": FEST.get(name, 0), "p": pts})
    print(name, len(pts), "Punkte, Krone %.1f bis %.1f, Fuß %.1f bis %.1f, Höhe %.1f bis %.1f m" % (krone.min(), krone.max(), fuss.min(), fuss.max(), (krone - fuss).min(), (krone - fuss).max()))
    for r in pts:
        print("   ", r)
OUT.write_text(json.dumps(res, separators=(",", ":")) + "\n")
