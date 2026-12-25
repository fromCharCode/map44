"""Einebnung des Geländes an der Brücke (Vorlage für Carola.level im Spiel) und Lage im Modellsystem.

Zonen in Stationen s und Querabstand t: Rampe, Durchlass, Treppenfuß und Bastion in der Altstadt, Vorhof und Platzkante in der Neustadt.
"""
import math
import os

import numpy as np

import achse as A

DATEN = os.path.expanduser("~/Library/Application Support/Godot/app_userdata/Dresden/data/tiles/412_5656/terrain.f32")
H = np.fromfile(DATEN, np.float32).reshape(2000, 2000) if os.path.exists(DATEN) else None
MX, MZ, MA = A.ort(A.MITTE)
GEH = .11
PLATZ = 2.86                                 # heutige Höhe des Carolaplatzes hinter dem Damm


def roh(x, z):
    fx, fz = min(max(x - 1000, 0), 1998.99), min(max(z + 1800, 0), 1998.99)
    i, j = int(fz), int(fx)
    u, v = fx - j, fz - i
    return float((H[i, j] * (1 - u) + H[i, j + 1] * u) * (1 - v) + (H[i + 1, j] * (1 - u) + H[i + 1, j + 1] * u) * v)


def weich(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def rampenboden(s):
    return float(np.interp(s, [0, 106, 112, 118, 126, 132, 164], [2.2, 2.9, 1.6, -.6, -1.7, -2.4, -2.6]))


def hoehe(s, t, y):
    """neue Geländehöhe an (s, t), y ist die heutige"""
    q = abs(t)
    if -17 <= s < 114:                               # Damm: unter der Fahrbahn 0,6 m tiefer, neben der Brüstung auf Gehweghöhe
        ziel = A.fahrbahn(s) + GEH
        if s < -.8:                                  # vor dem Modell liegt die Straße auf dem Boden, am Plattenende mit deren Quergefälle
            rand = .012 * min(q, 4.8) * weich(-8, -2, s) + (.006 if s < -2 else .012)
            d = y + (A.fahrbahn(s) - rand - y) * (1 - weich(8.5, 20.0, q)) * weich(-17, -8, s)
        elif q < 7.9:
            d = ziel - .62
        else:
            d = y + (ziel - .06 - y) * (1 - weich(10.5, 24.0, q))
        if s < 104:
            return d
    if 104 <= s < 163.6:                             # Rampenmauer: davor das heutige Gelände, geglättet; innen hohl
        f = rampenboden(s)
        if q < 7.6 and not 136.6 < s < 141.4:
            v = min(y, f - .5)
        else:
            g = f if s < 132 else -2.45 - .15 * weich(150, 164, s)
            v = y + (g - y) * (1 - weich(13.5, 24.0, q))
        return v if s >= 114 else d + (v - d) * weich(104, 114, s)
    # Eine Rasterzelle reicht 1,19 m längs der Brücke: Zellen am Plattenende (s 500, seitlich 500,6) brauchen alle Eckpunkte oben
    if 478 <= s < (498.8 if q < 7.9 else 499.4):     # Vorhof der Neustädter Treppen auf -1,5; bis 2,4 m hinter die Mauer, dort deckt das Modell ab
        if s >= 497 and q < 7.9:
            return A.fahrbahn(s) + GEH - .62
        return y + (-1.5 - y) * weich(478, 488, s) * (1 - weich(29.6 if s < 497 else 28.5, 34 if s < 497 else 30, q))
    if 498.8 <= s < 546:                             # Der Damm von 1971 entfällt, die Straße steigt mit 1 % auf die Höhe des Carolaplatzes
        grund = A.fahrbahn(min(s, 500.6)) + (PLATZ - A.fahrbahn(500.6)) * weich(500, 532, s)
        if q < 7.9:
            ziel = grund - .012 * min(q, 4.8) * (1 - weich(500, 507, s)) - (.012 if s < 500 else .006)
        else:
            platz = A.fahrbahn(497) - (A.fahrbahn(497) - grund) * (1 - weich(8, 12, q) * (1 - weich(501, 510, s)))
            ziel = platz + GEH * (1 - weich(504, 514, s)) - .012
        return y + (ziel - y) * (1 - weich(29.5, 36, q)) * (1 - weich(526, 546, s))
    return y


def neu(x, z):
    """neue Höhe an der Weltstelle"""
    s, t = station(x, z)
    return hoehe(s, t, roh(x, z))


def punkt(a, b):
    """Rasterpunkt (a, b) des Modellsystems mit neuer Höhe"""
    x, z = MX + a * math.sin(MA) + b * math.cos(MA), MZ - a * math.cos(MA) + b * math.sin(MA)
    s, t = station(x, z)
    return a, b, hoehe(s, t, roh(x, z))


_TAB = np.array([(A.ort(s)[0], A.ort(s)[1], A.ort(s)[2]) for s in np.arange(-20, 620, 1.0)])


def station(x, z):
    """(s, t) des nächsten Achspunkts"""
    d = (_TAB[:, 0] - x) ** 2 + (_TAB[:, 1] - z) ** 2
    i = int(d.argmin())
    dx, dz, a = x - _TAB[i, 0], z - _TAB[i, 1], _TAB[i, 2]
    return i - 20 + dx * math.sin(a) - dz * math.cos(a), dx * math.cos(a) + dz * math.sin(a)
