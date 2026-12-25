"""Achse und Geländeprofil der Standseilbahn. Der Import stellt die Bauteile aus sb_strecke.py und sb_tal.py auf diese Bahn um.

t: Weg im Grundriss ab dem unteren Gleisende, q: quer nach rechts (bergwärts gesehen). Nullpunkt der Modelle: NULL.
"""
import json
import os

import numpy as np

import sb_strecke as sb
from lib import v

ORDNER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(ORDNER, "../../../godot/assets/models/loschwitz")
D = json.load(open(os.path.join(ZIEL, "standseilbahn.json")))
BAU = json.load(open(os.path.join(ORDNER, "ss_bau.json")))
NULL = v(6100.0, 0, -570.0)
sb.D, sb.NULL, sb.T0, sb.AB = D, NULL, D["t0"], D["abstand"]
sb.ACHSE = np.array(D["achse"]) - NULL
lage, bahn = sb.lage, sb.bahn
PROFIL = np.array(BAU["profil"])
TUNNEL, VIADUKT, WEG = BAU["tunnel"], BAU["viadukt"], BAU["weg"]
W0, W1, W2, W3 = D["weichen"]


def so(t):
    return float(lage(t)[0][1])


def boden(t, q):
    """Geländehöhe der Karte neben der Bahn"""
    a, b = np.clip(t - BAU["t0"], 0, len(PROFIL) - 1.001), np.clip(q - BAU["q0"], 0, PROFIL.shape[1] - 1.001)
    i, j = int(a), int(b)
    a, b = a - i, b - j
    return float((PROFIL[i, j] * (1 - b) + PROFIL[i, j + 1] * b) * (1 - a) + (PROFIL[i + 1, j] * (1 - b) + PROFIL[i + 1, j + 1] * b) * a)


def ausweiche(t):
    """Abstand der Gleismitten von der Achse, 0 auf der eingleisigen Strecke"""
    a, b = np.clip((t - W0) / (W1 - W0), 0, 1), np.clip((W3 - t) / (W3 - W2), 0, 1)
    k = min(a, b)
    return float(sb.AB * k * k * (3 - 2 * k))


def im_tunnel(t):
    return any(a < t < b for a, b in TUNNEL)


def seite(t, s):
    """Geländehöhe über dem Gleis hinter der Seitenmauer: > 0,6 Hangmauer, < -0,7 Stützmauer, sonst Böschung"""
    return float(np.mean([boden(t + d, s * 3.4) for d in (-1, 0, 1)])) - so(t)


def offen(t):
    """Strecke auf dem Boden, weder Tunnel noch Brücke"""
    return not im_tunnel(t) and not VIADUKT[0] < t < VIADUKT[1] and not WEG[0] < t < WEG[1]
