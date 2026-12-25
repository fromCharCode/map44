"""Bauplastik des Stallhofs: Rollwerkkartusche der Wappen, Steinbockgehörn, Aufsätze der Ringstechsäulen.

Abstandsfunktionen wie in figuren.py: Höhe 1, Blick nach -z, die Wand liegt bei z = 0.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, kasten, grat, maske
from figuren_nm import linie, spirale, R_


def _wappenkartusche(p):
    """dunkle Rollwerkkartusche mit eingetieftem Oval für das gemalte Schild (Mitte y = .50, Halbachsen .250/.330), oben eine Maske"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = np.stack([np.abs(x), y, z], 1)
    o = np.hypot(x / .30, (y - .50) / .385)
    d = np.maximum((o - 1.12) * .30, np.abs(z) - .10)
    d = smin(d, np.maximum(np.abs((o - 1.02) * .30) - .034, np.abs(z + .075) - .075), .015)
    d = smax(d, -np.maximum((o - .88) * .30, -(z + .085)), .010)          # Feld für das Schild
    for cx, cy, r, t in ((.345, .80, .085, .10), (.385, .50, .075, .08), (.325, .20, .090, .10), (.13, .055, .070, .10)):
        rr = np.hypot(m[:, 0] - cx, y - cy)
        d = smin(d, np.maximum(np.abs(rr - r * .66) - r * .34, np.abs(z + .05) - t), .018)
        d = smin(d, np.maximum(rr - r * .30, np.abs(z + .06) - t - .02), .008)
    for a, b in (((.30, .90), (.13, .97)), ((.39, .59), (.38, .72)), ((.38, .41), (.36, .30)), ((.27, .12), (.18, .05))):
        d = smin(d, kapsel(m, V3(*a, -.06), V3(*b, -.06), .036, .030), .02)
    d = smin(d, maske(p - V3(0, .84, -.045), .23), .02)
    d = smin(d, kapsel(p, V3(0, .10, -.06), V3(0, -.005, -.05), .050, .012), .02)
    return np.maximum(d, z - .02)


class Steinbock:
    """Steinbockkopf auf Rollwerkschild, zwei weit ausschwingende geringelte Hörner"""

    def __init__(self):
        self.lo, self.hi = V3(-.62, -.02, -.44), V3(.62, 1.06, .04)
        P = np.array([(.045, .55, -.09), (.080, .70, -.12), (.150, .84, -.15), (.265, .925, -.16), (.385, .905, -.15), (.475, .80, -.13), (.500, .665, -.11)])
        u = np.linspace(0, 6, 13)
        self.B = np.stack([np.interp(u, range(7), P[:, i]) for i in range(3)], 1)
        self.B[1:-1] = self.B[1:-1] * .5 + (self.B[:-2] + self.B[2:]) * .25
        self.R = np.linspace(.048, .013, 13)

    def __call__(self, p):
        m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
        d = ell(p, V3(0, .24, .0), V3(.165, .26, .10))
        for cx, cy, r in ((.14, .09, .050), (.16, .36, .050)):
            rr = np.hypot(m[:, 0] - cx, m[:, 1] - cy)
            d = smin(d, np.maximum(np.abs(rr - r * .7) - r * .3, np.abs(m[:, 2] + .06) - .055), .012)
        d = smin(d, kapsel(p, V3(0, .20, -.04), V3(0, .48, -.12), .110, .076) - .006 * grat(p[:, 0] * 90), .04)
        d = smin(d, kapsel(p, V3(0, .54, -.13), V3(0, .37, -.29), .078, .046), .025)
        d = smin(d, kapsel(p, V3(0, .32, -.26), V3(0, .20, -.25), .030, .008) - .004 * grat(p[:, 0] * 150), .02)      # Bart
        d = smax(d, -ell(m, V3(.060, .515, -.185), V3(.018, .014, .020)), .006)
        d = smin(d, kapsel(m, V3(.066, .540, -.09), V3(.200, .500, -.08), .024, .012), .012)
        s = 0.0
        for a, b, r0, r1 in zip(self.B, self.B[1:], self.R, self.R[1:]):
            h = np.clip(((m - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
            L = np.linalg.norm(b - a)
            d = smin(d, np.linalg.norm(m - a - h[:, None] * (b - a), axis=1) - (r0 + (r1 - r0) * h) * (1 + .13 * np.sin((s + h * L) * 95)), .010)
            s += L
        return np.maximum(d, p[:, 2] - .02)


FIG = {
    'sh_kartusche': R_((-.50, -.04, -.30), (.50, 1.10, .04), _wappenkartusche),
    'sh_steinbock': Steinbock(),
}
