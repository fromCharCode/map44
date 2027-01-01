"""Gemeinsames für die Bauten am Postplatz: Pfade, Farben je Eckpunkt, gebogene Wände und runde Platten.

Das Netzwerkzeug (reines Python mit numpy, ohne Blender) kommt aus tools/blender/stadtteile. Achsen wie im Spiel: x Ost, y oben, z Süd, Meter.
COLOR für shaders/landmark_stone.gdshader: r Verdeckung, g Fugen, b Alter, a gebackenes Lampenlicht bei Nacht.
"""
import sys
from pathlib import Path

import numpy as np

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "stadtteile"))
ZIEL = HIER / "../../../godot/assets/models/postplatz"

from lib import Netz, eins, schreibe, v  # noqa: E402,F401
from bau import dreh, fenster  # noqa: E402,F401

UP = v(0, 1, 0)


def f(ao=1.0, alter=0.35, licht=0.0, fugen=0.0):
    return (ao, fugen, alter, licht)


def schaufenster(n, R, loch, t, rahmen, glas, senk, br, spr, stufe, rng, hoch=3.05):
    """Hohe Ladenfront: unten die Scheibe mit dem Raum dahinter, über dem Kämpfer dunkles Oberlicht. Die gerechneten Räume haben ihren Fußboden
    höchstens 3,1 m unter der Oberkante der Scheibe, bei einer einzigen 5 m hohen Scheibe schwebten die Möbel über einer leeren Fläche.
    Mehrere Scheiben gehören zu einem Laden und zeigen denselben Raum, höchstens 15 m breit."""
    if not loch:
        return
    a = lambda i: loch[i]["oben"][0][0]                                                         # noqa: E731
    b = lambda i: loch[i]["oben"][-1][0]                                                        # noqa: E731
    teile = np.array_split(np.arange(len(loch)), int(np.ceil((b(-1) - a(0)) / 15.0)))
    for j, teil in enumerate(teile):
        x0, x1 = a(teil[0]), b(teil[-1])
        art = (4, 2, 4, 1)[(j + int(x1 - x0)) % 4]
        licht = float(rng.uniform(0.25, 0.9))
        for i in teil:
            o = loch[i]
            k = o["yb"] + hoch
            unten = {"oben": [(a(i), k), (b(i), k)], "yb": o["yb"]}
            fenster(n, R, unten, t, rahmen, glas, senk, (), br, spr, stufe, licht, art, (x0 + x1) / 2, (x1 - x0) / 2 + 0.2)
            # Oberkante unter der Scheibe: für den Shader das Zeichen, dass kein Raum dahinter liegt. Licht wie im Laden darunter
            fenster(n, R, {"oben": o["oben"], "yb": k}, t, rahmen, glas, senk, (), br, spr, stufe, 0.05 if art < 3 else licht, 0, None, None, o["yb"] - 1.0)


def richtung(w):
    """Einheitsvektor zur Himmelsrichtung w in Grad: 0 Ost, 90 Süd (x, z)"""
    a = np.radians(w)
    return np.array([np.cos(a), np.sin(a)])


def band(n, mat, unten, oben, farbe_u, farbe_o=None, nach_innen=False, uv=None):
    """Fläche zwischen zwei gleich langen Linienzügen aus Raumpunkten, weiche Normalen. Außenseite zeigt nach links der Laufrichtung von oben gesehen"""
    U, O = np.asarray(unten, float), np.asarray(oben, float)
    farbe_o = farbe_o or farbe_u
    m = len(U)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff((U + O) / 2, axis=0), axis=1))]
    h = np.r_[0, np.linalg.norm(O - U, axis=1)[:1]]
    N = []
    for i in range(m):
        a, b = max(i - 1, 0), min(i + 1, m - 1)
        t = (U[b] + O[b]) - (U[a] + O[a])
        N.append(eins(np.cross(t, O[i] - U[i])))
    N = np.array(N)
    if nach_innen:
        N = -N
    for i in range(m - 1):
        j = i + 1
        q, nn = [U[i], U[j], O[j], O[i]], [N[i], N[j], N[j], N[i]]
        w = [(s[i], U[i][1]), (s[j], U[j][1]), (s[j], O[j][1]), (s[i], O[i][1])] if uv is None else [(s[i], 0), (s[j], 0), (s[j], h[1]), (s[i], h[1])]
        c = [farbe_u, farbe_u, farbe_o, farbe_o]
        if nach_innen:
            q, nn, w, c = q[::-1], nn[::-1], w[::-1], c[::-1]
        if np.linalg.norm(q[0] - q[1]) < 1e-6 and np.linalg.norm(q[2] - q[3]) < 1e-6:
            continue
        k = [x for x in range(4) if np.linalg.norm(q[x] - q[x - 1]) > 1e-6]
        n.vieleck(mat, [q[x] for x in k], np.array([c[x] for x in k]), [w[x] for x in k], np.array([nn[x] for x in k]))


def kreis(r, y, seg, mitte=(0, 0), von=0.0, bis=360.0):
    """Punkte auf einem Kreis, Winkel wie in richtung(), Lauf im Uhrzeigersinn von oben gesehen"""
    a = np.radians(np.linspace(von, bis, seg + 1))
    return np.c_[mitte[0] + r * np.cos(a), np.full(seg + 1, y), mitte[1] + r * np.sin(a)]


def ringe(n, mat, profil, seg, farben, mitte=(0, 0), innen=False, hart=True):
    """Rotationsfläche aus Kreisringen: profil [(Halbmesser, Höhe)]. Außenseite bei steigender Höhe außen, bei fallendem Halbmesser oben"""
    for k in range(len(profil) - 1):
        (r0, y0), (r1, y1) = profil[k], profil[k + 1]
        band(n, mat, kreis(r0, y0, seg, mitte)[::-1], kreis(r1, y1, seg, mitte)[::-1], farben[k], farben[k + 1], innen)


def flaeche(n, mat, pts, y, farbe, unten=False):
    """Waagerechte konvexe Fläche aus (x, z)"""
    p = np.array([(a, y, b) for a, b in pts])
    nn = v(0, -1, 0) if unten else UP
    if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), nn) < 0:
        p = p[::-1]
    n.vieleck(mat, p, farbe, [(q[0], q[2]) for q in p], nn)
