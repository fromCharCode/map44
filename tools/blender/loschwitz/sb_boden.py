"""Trägt in schwebebahn.json je Joch das gezeichnete Gelände unter dem Fundament ein: hoch und tief für q = -5,5 bis 5,5 m in halben Metern.

Aufruf: python sb_boden.py gelaende.f32. Die Datei schreibt sb_pruef.gd: Höhen nach der Absenkung in loschwitz.gd, 330 x 190 Zellen ab (6010, -390).
Das Spiel zeichnet ein Netz mit Punkten auf ganzen Metern, jeder ist das Mittel der vier Zellen ringsum.
"""
import json
import os
import sys

import numpy as np

DATEI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/models/loschwitz/schwebebahn.json")
D = json.load(open(DATEI))
A = np.array(D["achse"])[:, [0, 2]]
H = np.fromfile(sys.argv[1], "<f4").reshape(190, 330)
G = (H[:-1, :-1] + H[1:, :-1] + H[:-1, 1:] + H[1:, 1:]) / 4


def hoehe(p):
    u, v = p[0] - 6011, p[1] + 389
    i, j = int(u), int(v)
    a, b = u - i, v - j
    return (G[j, i] * (1 - a) + G[j, i + 1] * a) * (1 - b) + (G[j + 1, i] * (1 - a) + G[j + 1, i + 1] * a) * b


for joch in D["joche"]:
    a = joch["t"] - D["t0"]
    i = int(a)
    f = A[i + 1] - A[i]
    f /= np.hypot(*f)
    n = np.array([-f[1], f[0]])
    m = A[i] * (1 - a + i) + A[i + 1] * (a - i)
    y = np.array([[hoehe(m + n * q + f * s) for s in np.linspace(-0.34, 0.34, 5)] for q in np.arange(-5.5, 5.51, 0.5)])
    joch["hoch"] = [round(float(w), 2) for w in y.max(1)]
    joch["tief"] = [round(float(w), 2) for w in y.min(1)]
json.dump(D, open(DATEI, "w"), separators=(",", ":"))
print(len(D["joche"]), "Joche")
