"""Bauplastik des Lingnerschlosses: Maskenvase der Attika und stehende Palmette der Giebel und Traufen."""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, kasten, grat, rot_y
from figuren_rh import T_
from figuren_alt import kopf_


class Vase:
    """Deckelvase: Fuß auf Quader, kugeliger Bauch mit vier bärtigen Masken, darüber paarweise eingerollte Henkel, gerippter Deckel mit Zapfen"""
    lo, hi = V3(-.30, -.01, -.30), V3(.30, 1.01, .30)
    Y = np.array([0, .085, .09, .115, .15, .20, .235, .27, .33, .40, .47, .53, .58, .615, .625, .64, .655, .70, .75, .80, .815, .83, .85, .90, .95, 1.0])
    R = np.array([.14, .14, .125, .10, .072, .066, .10, .155, .205, .222, .215, .185, .135, .105, .20, .205, .19, .12, .072, .050, .060, .062, .044, .056, .046, .0])

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        r = np.hypot(x, z)
        th = np.arctan2(x, -z)
        rr = np.interp(y, self.Y, self.R)
        rr = rr - .006 * np.maximum(0, np.cos(th * 16)) * ((y > .62) & (y < .78)) - .005 * np.maximum(0, np.cos(th * 14)) * ((y > .22) & (y < .34))
        d = np.maximum((r - rr) * .55, np.abs(y - .5) - .5)
        # geschuppter Zapfen
        d = d - .003 * np.sin(th * 7 + y * 190) * np.sin(y * 240) * (y > .86) * (r > .01)
        d = np.minimum(d, kasten(p, V3(0, .045, 0), (.15, .045, .15), .004))
        # Bauch zwischen den Masken mit Akanthusranken
        d = d - .010 * np.maximum(0, grat(th * 4 + 9 * y)) * np.exp(-((y - .47) / .07) ** 2) * .55
        w = (np.round(th / (math.pi / 2))) * (math.pi / 2)
        c, s = np.cos(w), np.sin(w)
        q = np.stack([x * c + z * s, y, -x * s + z * c], 1)                                   # Maske blickt nach -z
        d = smin(d, kopf_(q, V3(0, .400, -.205), .10, 0, 0, 'bart', 1, .80), .012)
        for sx in (-1, 1):
            a, b, m = V3(sx * .020, .505, -.222), V3(sx * .055, .590, -.215), V3(sx * .075, .545, -.205)
            d = smin(d, smin(kapsel(q, a, b, .013), kapsel(q, b, m, .012, .015), .008), .006)
            d = smin(d, ell(q, m, V3(.021, .021, .018)), .004)
        return d


class Palmette:
    """Fächer aus neun Blättern über zwei Voluten, vorn gewölbt, Rücken flach; Höhe 1, steht auf y = 0"""
    lo, hi = V3(-.48, -.01, -.16), V3(.48, 1.02, .12)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        d = kasten(p, V3(0, .06, 0), (.40, .06, .10), .01)
        d = smin(d, kapsel(p, V3(0, .10, 0), V3(0, .30, -.02), .10, .06), .03)
        for i in range(-4, 5):
            a = i * .36
            l = .70 - .035 * abs(i) ** 1.35
            o, e = V3(.05 * math.sin(a), .28, -.01), V3(l * math.sin(a), .28 + l * math.cos(a), -.05 - .03 * math.cos(a))
            b = kapsel(p, o, e, .026, .058)
            d = smin(d, smax(b, np.abs(z + .03) - .062, .01), .006)
        for sx in (-1, 1):
            d = smin(d, smax(np.abs(np.hypot(x - sx * .27, y - .20) - .085) - .034, np.abs(z + .02) - .055, .01), .015)
            d = smin(d, ell(p, V3(sx * .27, .20, -.03), V3(.035, .035, .05)), .01)
        return d


_V, _P = Vase(), Palmette()
FIG = {'li_vase': T_(tuple(_V.lo), tuple(_V.hi), _V, 7000), 'li_palmette': T_(tuple(_P.lo), tuple(_P.hi), _P, 1100)}
