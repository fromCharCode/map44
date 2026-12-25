"""Bemalung: einzelne Motive aus dem Bogen (make_graffiti.py) auf Pfeilerflächen setzen, jedes für sich mit eigener Größe,
Höhe und Neigung. Vier Lagen übereinander: überrollte Stellen, Silberbuchstaben, bunte Stücke, Kürzel. Der Bau bricht ab,
wenn ein Motiv über den Rand der Fläche ragt oder zwei Motive derselben Lage sich überschneiden."""
import json
import math
import os

import numpy as np

from kit import V, unit

MOTIVE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "motive.json")))
LAGE = {"P": 0, "S": 1, "B": 2, "W": 2, "K": 3}
LAGEN = ("graffiti", "graffiti_1", "graffiti_2", "graffiti_3", "graffiti_stein", "graffiti_stein_1", "graffiti_stein_2", "graffiti_stein_3")
MATS = {n: ("#d0a0c0", 0.6, 0) for n in LAGEN}
ABSTAND = 0.012                                            # vor der Fläche, der Shader zieht den Rest zum Auge hin


def rechteck(m, u, v, mass, neigung):
    """Ecken des Motivs auf der Fläche, unten links beginnend"""
    mx, my = mass if isinstance(mass, tuple) else (mass, mass)
    w, h = MOTIVE[m][4] * mx / 2, MOTIVE[m][5] * my / 2
    c, s = math.cos(math.radians(neigung)), math.sin(math.radians(neigung))
    return [(u + a * w * c - b * h * s, v + a * w * s + b * h * c) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def getrennt(A, B):
    """zwei konvexe Vielecke ohne Überschneidung (trennende Achse), 3 cm dürfen sie sich berühren"""
    for P in (A, B):
        for i in range(len(P)):
            (x0, y0), (x1, y1) = P[i], P[(i + 1) % len(P)]
            n = math.hypot(x1 - x0, y1 - y0) or 1.0
            nx, ny = (y1 - y0) / n, (x0 - x1) / n
            a = [x * nx + y * ny for x, y in A]
            b = [x * nx + y * ny for x, y in B]
            if max(a) <= min(b) + 0.03 or max(b) <= min(a) + 0.03:
                return True
    return False


def innen(P, feld):
    """alle Punkte im konvexen Feld (Umlauf beliebig)"""
    f = [(feld[i], feld[(i + 1) % len(feld)]) for i in range(len(feld))]
    um = sum(a[0] * b[1] - a[1] * b[0] for a, b in f)
    for x, y in P:
        for a, b in f:
            l = math.hypot(b[0] - a[0], b[1] - a[1])
            if l > 1e-6 and ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / l * math.copysign(1, um) < -0.005:
                return False
    return True


def setzen(k, punkt, feld, liste, mat="graffiti", teil=1.5, ort=""):
    """punkt(u, v) -> (Ort, Normale, Koordinaten der Oberfläche darunter): u von vorn gesehen nach rechts, v nach oben, in Metern.
    feld: (u0, u1, v0, v1) oder konvexes Vieleck [(u, v)]. liste: (Motiv, u, v der Mitte, Maßstab oder (breit, hoch), Neigung in Grad)"""
    if len(feld) == 4 and not isinstance(feld[0], (tuple, list)):
        a, b, c, d = feld
        feld = [(a, c), (b, c), (b, d), (a, d)]
    belegt = {}
    if k.grob:
        teil *= 3
    for m, u, v, mass, neigung in liste:
        R = rechteck(m, u, v, mass, neigung)
        if not innen(R, feld):
            raise ValueError("Bemalung %s: %s ragt über die Fläche %s: %s" % (ort, m, [(round(x, 2), round(y, 2)) for x, y in feld], [(round(x, 2), round(y, 2)) for x, y in R]))
        l = LAGE[m[0]]
        for n, Q in belegt.get(l, ()):
            if not getrennt(R, Q):
                raise ValueError("Bemalung %s: %s und %s liegen in derselben Lage übereinander" % (ort, m, n))
        belegt.setdefault(l, []).append((m, R))
        u0, v0, u1, v1, w, h = MOTIVE[m]
        nu = max(math.ceil(math.dist(R[0], R[1]) / teil), 1)
        nv = max(math.ceil(math.dist(R[0], R[3]) / max(teil, 1.0)), 1)

        def ecke(i, j):
            f, g = i / nu, j / nv
            x, y = (R[0][z] + (R[1][z] - R[0][z]) * f + (R[3][z] - R[0][z]) * g for z in (0, 1))
            p, n, t = punkt(x, y)
            return np.asarray(p, float) + unit(n) * ABSTAND, unit(n), (u0 + (u1 - u0) * f, v1 + (v0 - v1) * g), t
        name = mat + ("_%d" % l if l else "")
        for i in range(nu):
            for j in range(nv):
                E = [ecke(i, j), ecke(i + 1, j), ecke(i + 1, j + 1), ecke(i, j + 1)]
                k.quad(name, *[x[0] for x in E], [x[1] for x in E], [x[2] for x in E], uv2=[x[3] for x in E])


def stirn(s, e, tm, x_of, y0, h, stein=None):
    """Abbildung für Pfeilerstirn und Widerlager: x_of(y) Abstand der Fläche von s, e Blickrichtung, u = 0 bei t = tm, v = 0 bei y0"""
    n = unit(V(e * h, 0, x_of(y0) - x_of(y0 + h)))

    def punkt(u, v):
        t, y = tm - e * u, y0 + v
        return V(s + e * x_of(y), t, y), n, stein(t, y) if stein else (u, v)
    return punkt


def eben(q, n):
    """ebenes Vieleck q mit Normale n: Abbildung und Feld, Ursprung in der Mitte"""
    n = unit(np.asarray(n, float))
    r = unit(np.cross(n, V(0, 0, 1)))                      # von vorn gesehen nach rechts
    h = np.cross(r, n)
    q = [np.asarray(p, float) for p in q]
    c = sum(q) / len(q)
    return (lambda u, v: (c + r * u + h * v, n, (u, v))), [(float((p - c) @ r), float((p - c) @ h)) for p in q]


def ueber(feld, v0):
    """Teil des konvexen Felds oberhalb von v0"""
    o = []
    for i in range(len(feld)):
        a, b = feld[i], feld[(i + 1) % len(feld)]
        if a[1] >= v0:
            o.append(a)
        if (a[1] - v0) * (b[1] - v0) < 0:
            f = (v0 - a[1]) / (b[1] - a[1])
            o.append((a[0] + (b[0] - a[0]) * f, v0))
    return o
