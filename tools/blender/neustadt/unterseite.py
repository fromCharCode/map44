"""Vorsprünge von unten schließen.

Gesimse, Postamente und Quader sind als Profil an der Wand gezogen. Beginnt das Profil mit Ausladung, fehlt die Fläche zurück zur Wand:
von der Straße aus sieht man dann durch den Spalt in das hohle Bauteil. Der Zusatz ergänzt sie für alle Bauten der Neustadt an einer Stelle.
"""
import numpy as np

import lmlib

STEIN = ('Stone', 'Stein', 'Putz', 'Bossen')
_sweep, _box = lmlib.Geo.sweep, lmlib.Geo.box


def _tiefe(path, zu):
    """so weit reicht die Unterseite nach innen: bei Postamenten und Säulenplatten über die ganze Grundfläche"""
    P = np.asarray(path, float)
    if len(P) != 4:
        return 0.0
    a, b, c = P[1] - P[0], P[2] - P[1], P[3] - P[2]
    la, lb = float(np.hypot(*a)), float(np.hypot(*b))
    if a @ c > -.9 * la * float(np.hypot(*c)):
        return 0.0
    return .98 * min(la / 2 if zu else la, lb / 2, 1.0)


def sweep(self, mat, path, prof, w=None, plane='h', **k):
    if plane == 'h' and not lmlib.GROB and len(prof) > 1 and prof[0][0] > .025 and prof[1][1] >= prof[0][1] - 1e-6:
        prof = [(-_tiefe(path, k.get('closed')), prof[0][1])] + list(prof)
    return _sweep(self, mat, path, prof, w=w, plane=plane, **k)


def box(self, w, s0, s1, y0, y1, d0, d1, mat='Stone', faces='flrtb', **k):
    if not lmlib.GROB and set('flr') <= set(faces) and 'b' not in faces and d1 - d0 > .04 and mat.startswith(STEIN):
        faces += 'b'
    return _box(self, w, s0, s1, y0, y1, d0, d1, mat, faces, **k)


lmlib.Geo.sweep, lmlib.Geo.box = sweep, box
