"""Runde Bauten: Wände werden eben gebaut (x längs, y Höhe, z nach außen) und dann um die Senkrechte gebogen."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../loschwitz"))
from bau import Rahmen, st, wand          # noqa: E402
from lib import Netz, eins, v          # noqa: E402

ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/models/reick")
AUSSEN = Rahmen((0.0, 0.0), (1.0, 0.0))          # p(x, y, t) = (x, y, -t)


def innen(t):
    """Rahmen der Innenseite in der Tiefe t. Längs läuft er rückwärts: x = -x außen"""
    return Rahmen(v(0, 0, -t), v(-1, 0, 0))


def achsen(w):
    """Quer nach rechts (von außen gesehen) und nach außen beim Winkel w (0 = Osten, 90 Grad = Süden)"""
    return v(np.sin(w), 0, -np.cos(w)), v(np.cos(w), 0, np.sin(w))


def biege(n, r0, w0):
    """Ebenes Netz auf den Halbmesser r0 biegen, x = 0 liegt beim Winkel w0 (Bogenmaß), nach rechts fällt der Winkel"""
    aus = Netz()
    for mat, l in n.teile.items():
        for P, N, U, C in l:
            w, r = w0 - P[:, 0] / r0, r0 + P[:, 2]
            s, c = np.sin(w), np.cos(w)
            aus._rein(mat, np.c_[r * c, P[:, 1], r * s], np.c_[N[:, 0] * s + N[:, 2] * c, N[:, 1], -N[:, 0] * c + N[:, 2] * s], U, C)
    return aus


def drehe(ziel, n, w):
    """Eben gebautes Teil (x quer, z Abstand von der Mitte) beim Winkel w einsetzen"""
    q, a = achsen(w)
    ziel.fuege(n, np.array([q, [0, 1, 0], a]).T)


def feld(n, mat, R, xs, y0, y1, loecher=(), farbe=st(), t=0.0):
    """Wandstreifen zwischen zwei Höhen, an den Stellen xs geteilt, damit er sich biegen lässt"""
    wand(n, mat, R, [(x, y0) for x in xs], [(x, y1) for x in xs], loecher, farbe, t)


def leiste(n, mat, xs, profil, farbe=st(0.3, 0.0), enden=False):
    """Waagerechtes Profil [(Ausladung, Höhe)] von unten nach oben entlang xs"""
    for (a0, y0), (a1, y1) in zip(profil[:-1], profil[1:]):
        nn = eins(v(0, a0 - a1, y1 - y0))
        for x0, x1 in zip(xs[:-1], xs[1:]):
            n.vieleck(mat, [v(x0, y0, a0), v(x1, y0, a0), v(x1, y1, a1), v(x0, y1, a1)], farbe, [(x0, y0), (x1, y0), (x1, y1 + abs(a1 - a0)), (x0, y1 + abs(a1 - a0))], nn)
    if enden:
        p = profil + [(min(a for a, _ in profil), profil[-1][1]), (min(a for a, _ in profil), profil[0][1])]
        for x, vz in ((xs[0], -1), (xs[-1], 1)):
            q = [v(x, y, a) for a, y in p]
            n.vieleck(mat, q if vz < 0 else q[::-1], farbe, None, v(vz, 0, 0))


def teile(a, b, schritt, fest=()):
    """Stützstellen von a bis b, höchstens schritt weit auseinander, dazu die festen"""
    l = sorted({round(x, 5) for x in [a, b, *fest] if a - 1e-6 <= x <= b + 1e-6})
    aus = [l[0]]
    for x in l[1:]:
        m = max(1, int(np.ceil((x - aus[-1]) / schritt - 1e-6)))
        aus += [round(aus[-1] + (x - aus[-1]) * k / m, 5) for k in range(1, m)] + [x]
    return aus


def flach(n, mat, pts, y, farbe=st(0.5, 0.0), hoch=True):
    """Waagerechte Fläche aus [(x, z)]"""
    q = [v(x, y, z) for x, z in pts]
    fl = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    if (fl > 0) == hoch:          # von oben gesehen im Uhrzeigersinn (z zeigt nach Süden)
        q = q[::-1]
    n.vieleck(mat, q, farbe, None, v(0, 1 if hoch else -1, 0))
