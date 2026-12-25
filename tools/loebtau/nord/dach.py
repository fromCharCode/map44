"""Walmdächer aus Grundrissstreifen neu setzen, wo das LoD2 sie falsch führt (fehlende Walme, Risalite ohne eigenes Dach). Aufruf aus den Hausmodulen."""
import numpy as np
import shapely
from shapely.geometry import Polygon, box

from kessel import innen


def _halb(P, a, b, c):
    """Teil von P mit a·x + b·y + c >= 0"""
    k = list(P.exterior.coords)[:-1] if not P.is_empty and P.geom_type == "Polygon" else []
    w, aus = [a * x + b * y + c for x, y in k], []
    for (p, u), (q, v) in zip(zip(k, w), list(zip(k, w))[1:] + list(zip(k, w))[:1]):
        if u >= 0:
            aus.append(p)
        if u * v < 0:
            f = u / (u - v)
            aus.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f))
    return Polygon(aus).buffer(0) if len(aus) > 2 else Polygon()


def walmdach(h, f, T, koerper, deckel, behalten=()):
    """koerper: [(a0, a1, t0, t1, (Anstieg an a0, a1, t0, t1))] längs und quer zur Front f, None: dort keine Dachfläche. Alle Traufen liegen auf T, über deckel
    ist das Dach flach. Sichtbar bleibt jeweils der höchste Körper. Setzt Dach und Traufhöhe aller Bauteile; behalten: Nummern der Bauteile mit LoD2-Dach"""
    flaechen = []                                 # je Körper: Grundriss und Ebenen (a, b, c) mit y = a·x + b·t + c
    for a0, a1, t0, t1, (s0, s1, s2, s3) in koerper:
        E = [e_ for s, e_ in ((s0, (s0 or 0, 0.0, T - (s0 or 0) * a0)), (s1, (-(s1 or 0), 0.0, T + (s1 or 0) * a1)), (s2, (0.0, s2 or 0, T - (s2 or 0) * t0)), (s3, (0.0, -(s3 or 0), T + (s3 or 0) * t1))) if s]
        flaechen.append((box(a0, t0, a1, t1), E + [(0.0, 0.0, deckel)]))
    D = []
    for i, (G, E) in enumerate(flaechen):
        for j, e in enumerate(E):
            P = G
            for g in E[:j] + E[j + 1:]:
                P = _halb(P, *(np.subtract(g, e) + (0, 0, 1e-9)))
            for k, (G2, E2) in enumerate(flaechen):
                if k != i and not P.is_empty:
                    Q = G2
                    for g in E2:
                        Q = _halb(Q, *(np.subtract(g, e) + (0, 0, -1e-6 if k > i else 1e-6)))
                    P = P.difference(Q) if not Q.is_empty else P
            for V in getattr(P, "geoms", [P]):
                if V.geom_type != "Polygon" or V.area < 1e-3:
                    continue
                for d in shapely.constrained_delaunay_triangles(V.simplify(1e-4)).geoms:
                    for x, t in list(d.exterior.coords)[:3]:
                        w = innen(f, x, t)
                        D += [w[0], e[0] * x + e[1] * t + e[2], w[1]]
    for i, b in enumerate(h.teile):
        if i not in behalten:
            b["eave"] = T + h.ref - b["ref"]
            b["roof"], b["gables"] = (D if b is h.haupt else []), []
