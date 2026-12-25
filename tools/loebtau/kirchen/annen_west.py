"""Eingangsanlage des Neuen Annenfriedhofs in Löbtau, westliche Hälfte: Spiegelbild von annen_ost.py an der Mittelachse"""
import annen_ost as O
from kirchenlib import Geo

INFO = dict(O.INFO, file="annen_west.glb", notes="Neuer Annenfriedhof, westliche Arkaden: Spiegelbild der östlichen Hälfte")


def _spiegeln(h):
    """x -> -x; Dreiecke umdrehen, UV waagerecht spiegeln"""
    z = Geo()
    for k, L in h.ch.items():
        for V, N, U, C, F in L:
            z.ch.setdefault(k, []).append((V * [-1, 1, 1], N * [-1, 1, 1], U * [-1, 1], C.copy(), F[:, ::-1]))
    for i, (nm, p, yaw, s) in enumerate(h.inst):
        if i in h.figmat:
            z.figmat[len(z.inst)] = h.figmat[i]
        z.inst.append((nm, (-p[0], p[1], p[2]), -yaw, s))
    for i in range(0, len(h.col), 3):
        z.col += [(-p[0], p[1], p[2]) for p in (h.col[i], h.col[i + 2], h.col[i + 1])]
    return z


def bau():
    return _spiegeln(O.bau())


def umriss():
    return _spiegeln(O.umriss())
