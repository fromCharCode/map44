"""Goldener Reiter (August der Starke, Neustädter Markt) und König-Johann-Denkmal (Theaterplatz).

Pferd und Reiter sind als weich verschmolzene Körper geformt (figuren.py), die Gelenkpunkte nach Fotos vermessen. Vorn = -z.
Gebaut werden sie wie die übrigen Wahrzeichen über die Module reiter_gold.py und reiter_johann.py mit build.py.
"""
import math
import os
import sys

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import figuren
import figuren_fein
import lmlib
from figuren import V3, ell, kapsel, kasten, rot_x, rot_y, smax, smin
from figuren_fein import kopf as gesicht
from lmlib import *


def kette(d, p, P, r, k=.05):
    for i in range(len(P) - 1):
        d = smin(d, kapsel(p, P[i], P[i + 1], r[i], r[i + 1]), k)
    return d


def rohr(p, VO, HI, BV, BH, n=2.3, kappe=(.05, .05)):
    """Körper zwischen zwei Umrisslinien in der Mittelebene (z, y): VO und HI sind die beiden Kanten Station für Station, BV und BH die
    halben Breiten nahe der jeweiligen Kante. Die Lage zwischen den Kanten kommt aus den Abständen zu beiden Linien, damit dürfen die
    Stationen auch schräg zueinander liegen. Der Querschnitt ist eine leicht eckige Ellipse, die Enden sind gerundet"""
    m = len(VO)
    t = np.linspace(0, m - 1, 6 * (m - 1) + 1)

    def weich(P):
        P = np.asarray(P, float)
        P = P[:, None] if P.ndim == 1 else P
        Q = np.vstack([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]])
        j = np.minimum(t.astype(int), m - 2)
        f = (t - j)[:, None]
        a, b, c, e = Q[j], Q[j + 1], Q[j + 2], Q[j + 3]
        return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - e) * f * f + (3 * b - a - 3 * c + e) * f ** 3)

    X = p[:, 2:0:-1]                                     # (z, y)
    K = []
    for P, G in ((weich(VO), weich(HI)), (weich(HI), weich(VO))):
        best, wo, d = np.full(len(p), 1e9), np.zeros(len(p)), np.zeros(len(p))
        for i in range(len(t) - 1):
            u = P[i + 1] - P[i]
            L = math.sqrt(u @ u) + 1e-9
            nn = np.array([-u[1], u[0]]) / L
            nn = nn if nn @ (G[i] + G[i + 1] - P[i] - P[i + 1]) > 0 else -nn      # zeigt zur anderen Kante, also nach innen
            r = X - P[i]
            f = np.clip((r @ u) / (L * L), 0, 1)
            q = r - f[:, None] * u
            e = (q * q).sum(1)
            b = e < best
            best[b], wo[b] = e[b], (t[i] + f * (t[i + 1] - t[i]))[b]
            d[b] = (np.sqrt(e) * np.where(r @ nn > 0, 1, -1))[b]
        K.append((d, wo))
    (dv, tv), (dh, th) = K
    hoch = np.maximum(dv + dh, .02)
    a = (dh - dv) / hoch
    c = np.clip((a + 1) / 2, 0, 1)
    ts = tv * c + th * (1 - c)
    b = np.interp(ts, range(m), BV) * c + np.interp(ts, range(m), BH) * (1 - c)
    # über die Enden hinaus: Abstand von der Verbindungslinie der letzten Punkte
    ue = np.zeros(len(p))
    for (A, B, I), k in (((VO[0], HI[0], VO[1]), kappe[0]), ((VO[-1], HI[-1], VO[-2]), kappe[1])):
        A, B, I = np.array(A), np.array(B), np.array(I)
        u = (B - A) / np.linalg.norm(B - A)
        nn = np.array([-u[1], u[0]])
        nn = -nn if nn @ (I - A) > 0 else nn
        ue = np.maximum(ue, ((X - A) @ nn) / k)
    rr = (np.abs(a) ** n + np.abs(p[:, 0] / b) ** n + np.maximum(ue, 0) ** n) ** (1 / n)
    return (rr - 1) * np.minimum(hoch / 2, b) * .85


class Flink:
    """rechnet eine Abstandsfunktion nur in Oberflächennähe genau: weit entfernte Würfel bekommen den Wert ihrer Mitte"""

    def __init__(self, fn, kante):
        self.fn, self.k, self.lo, self.hi = fn, kante, fn.lo, fn.hi

    def __call__(self, p):
        q = np.floor((p - self.lo) / self.k).astype(np.int64) + 8
        _, i, r = np.unique((q[:, 0] * 4096 + q[:, 1]) * 4096 + q[:, 2], return_index=True, return_inverse=True)
        r = r.ravel()
        d = self.fn((q[i] - 7.5) * self.k + self.lo)
        nah = (np.abs(d) < 1.25 * self.k + .03)[r]
        out = d[r]
        if nah.any():
            out[nah] = self.fn(p[nah])
        return out


def netz(fn, zelle):
    """Oberfläche mit fester Zellgröße in Metern"""
    f = Flink(fn, 6 * zelle)
    V, _, F = figuren.netz(f, int(math.ceil((fn.hi[1] - fn.lo[1]) / zelle)))
    return V, figuren.normalen(fn, V), F


class Ross:
    """Pferd mit Reiter; J enthält die Gelenkpunkte in Metern"""

    def __init__(self, J, lo, hi):
        self.J, self.lo, self.hi, self.mit_kopf = J, V3(*lo), V3(*hi), False

    def pferd(self, p):
        """Die Glieder sind für ein Pferd von rund 1,9 m Widerrist bemessen, „mass“ vergrößert es samt allen Einzelheiten"""
        s = self.J.get('mass', 1.0)
        if s == 1.0:
            return self.koerper(p, self.J)
        J = {k: [tuple(c / s for c in q) for q in v] if isinstance(v, list) and isinstance(v[0], tuple) else tuple(c / s for c in v) if isinstance(v, tuple) and k != 'maehne_lr' else v for k, v in self.J.items()}
        J['reiter'] = dict(hand_l=tuple(c / s for c in self.J['reiter']['hand_l']))
        return self.koerper(p / s, J) * s

    def koerper(self, p, J):
        P = {k: [V3(*q) for q in v] if isinstance(v, list) else V3(*v) for k, v in J.items() if isinstance(v, (list, tuple)) and k not in ('furchen', 'rh', 'profil', 'saum')}
        # Rumpf: Kruppe, Bauch, Brust; quer etwas schmaler als hoch
        q = p * V3(1.14, 1, 1)
        rk = J.get('rk', .42)                           # Halbmesser der Kruppe, in der Levade tief gesetzt und breit
        d = kapsel(q, P['kruppe'], P['bauch'], rk, .47)
        d = smin(d, kapsel(q, P['bauch'], P['brust'], .47, .42), .12)
        for sx in (-1, 1):
            d = smin(d, ell(p, P['kruppe'] + V3(sx * .19, .02, .02), V3(.25, .42, .40) * (rk / .42)), .07)
            d = smin(d, ell(p, P['brust'] + V3(sx * .20, .06, .10), V3(.20, .44, .24)), .06)
            d = smin(d, ell(p, P['brust'] + V3(sx * .13, -.10, -.26), V3(.15, .24, .18)), .04)
        # Muskelfurchen an Schulter, Flanke und Keule
        a = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
        for Q, br, ti in J.get('furchen', ()):
            Q = [V3(*q) for q in Q]
            k = np.minimum.reduce([kapsel(a, u, v, 0.0) for u, v in zip(Q, Q[1:])])
            d = d + ti * np.exp(-(k / br) ** 2)
        d = self.kopf_hals(p, d) if 'profil' in J else self.hals_kopf(p, d, P, J)
        # Beine: Muskel, Röhrbein mit Sehne, Fessel, Huf mit ebener Sohle
        for nm in ('vr', 'vl', 'hr', 'hl'):
            L = P[nm]
            v = nm[0] == 'v'
            r = [.185, .086, .060] if v else J.get('rh', [.29, .165, .080, .058])
            b = kapsel(p, L[0], L[1], r[0], r[1])
            b = kette(b, p, L[1:-1], r[1:], .04)
            if not v:
                b = smin(b, kapsel(p, L[1] * .8 + L[2] * .2 + V3(0, .02, .06), L[2] + V3(0, .03, .06), .085, .035), .05)   # Achillessehne
            else:
                b = smin(b, kapsel(p, L[0] * .55 + L[1] * .45, L[1] * .85 + L[0] * .15, .125, .070), .05)
            kn = L[1] if v else L[2]
            if not v and 'keule' in J:
                # Oberschenkel in zwei Muskelbäuchen, Fersenbein steht als Höcker nach hinten oben heraus
                sx = 1 if L[0][0] > 0 else -1
                b = smin(b, ell(p, L[0] * .62 + L[1] * .38 + V3(sx * .06, .06, -.09), V3(.19, .33, .20)), .05)
                b = smin(b, ell(p, L[1] * .74 + L[2] * .26 + V3(sx * .03, .0, -.02), V3(.115, .22, .13)), .04)
                b = smin(b, kapsel(p, L[2], L[2] + V3(0, .09, .075), .060, .042), .03)
            b = smin(b, ell(p, kn, V3(.078, .105, .092)), .03)
            fe, hu = L[-2], L[-1]
            b = smin(b, ell(p, fe + V3(0, 0, .015), V3(.070, .076, .082)), .025)
            z = (hu - fe) / np.linalg.norm(hu - fe)
            steht = hu[1] < .12
            so = V3(0, -1, 0) if steht else z
            b = smin(b, kapsel(p, fe, hu - z * .02, .058, .064), .02)
            h = smax(kapsel(p, hu - z * .045, hu + z * .09, .072, .112), (p - hu) @ so - (.066 if steht else .045), .012)
            b = smin(b, h, .012)
            d = smin(d, b, .075)
        if 'profil' not in J:
            d = self.maehne(p, d, P, J)
        # Schweif mit Haarsträhnen
        S = P['schweif']
        vo = J.get('voll', 0.0)                         # voller Schweif, der sich erst kurz vor der Spitze verjüngt
        s = kette(kapsel(p, S[0], S[1], .10, .15), p, S[1:], [.15, .19 + vo * .6, .14 + vo, .03 + vo * .4][:len(S) - 1], .08)
        wi = np.arctan2(p[:, 0], p[:, 2] - np.interp(p[:, 1], [q[1] for q in S[::-1]], [q[2] for q in S[::-1]]))
        s = s + (.016 + vo * .14) * np.sin(wi * 9 + p[:, 1] * 5 + 9 * vo * np.sin(p[:, 1] * 11)) + .008 * np.sin(wi * 17 - p[:, 1] * 9)
        d = smin(d, s, .06)
        return d

    def hals_kopf(self, p, d, P, J):
        # Hals: hoch und schmal, mit Kammlinie und Kehlrinne
        H = P['hals']
        q = p * V3(1.45, 1, 1)
        d = smin(d, kette(kapsel(q, H[0], H[1], .42, .30), q, H[1:], [.30, .205], .10) / 1.15, .12)
        # Kopf: Nasenrücken und Kinnlade getrennt, dazwischen die flache Wange
        t = P['maul'] - H[-1]
        t = t / np.linalg.norm(t)
        n = V3(0, -t[2], t[1])
        n = n if n[2] < 0 else -n                       # zeigt zur Stirn
        o, m = H[-1] + n * .03, P['maul']
        k = kapsel(p, o, m + n * .015 - t * .03, .125, .066)
        k = smin(k, ell(p, P['ganasche'], V3(.098, .175, .165)), .05)
        k = smin(k, kapsel(p, P['ganasche'] - n * .02, m - n * .055 - t * .05, .085, .046), .05)
        k = smin(k, kapsel(p, m + n * .02 - t * .06, m + n * .012 + t * .035, .074, .060), .03)
        k = smin(k, ell(p, m - n * .070 + t * .0, V3(.045, .045, .045)), .025)
        for sx in (-1, 1):
            e = o * .66 + m * .34
            k = smin(k, kapsel(p, e + V3(sx * .088, 0, 0) + n * .035 - t * .04, e + V3(sx * .070, 0, 0) - n * .01 + t * .22, .030, .016), .025)   # Jochbein
            k = smax(k, -ell(p, e + V3(sx * .125, 0, 0) + n * .012 + t * .025, V3(.032, .036, .036)), .018)
            k = smin(k, ell(p, e + V3(sx * .100, 0, 0) + n * .014 + t * .022, V3(.026, .032, .032)), .008)
            k = smax(k, -ell(p, m + V3(sx * .066, 0, 0) + n * .030 + t * .035, V3(.024, .026, .026)), .012)
            k = smax(k, -kapsel(p, m + V3(sx * .075, 0, 0) - n * .046 - t * .10, m + V3(sx * .045, 0, 0) - n * .046 + t * .07, .010), .010)
            r = P['ohr']
            oh = kapsel(p, r + V3(sx * .055, -.24, .02), r + V3(sx * .070, -.09, 0), .046, .044)
            oh = smin(oh, kapsel(p, r + V3(sx * .070, -.09, 0), r + V3(sx * .062, .02, -.01), .044, .008), .02)
            k = smin(k, smax(oh, -kapsel(p, r + V3(sx * .078, -.13, -.055), r + V3(sx * .068, 0, -.035), .026, .006), .008), .025)
        # Zaumzeug als aufliegende Riemen
        l = (p - m) @ t
        for w in (-.20, -.50):
            k = k - .011 * np.clip(1.6 - np.abs(l - w) / .014, 0, 1)
        d = smin(d, k, .055)
        return d

    def maehne(self, p, d, P, J):
        H = P['hals']
        t = P['maul'] - H[-1]
        t = t / np.linalg.norm(t)
        n = V3(0, -t[2], t[1])
        n = n if n[2] < 0 else -n
        o, m = H[-1] + n * .03, P['maul']
        # Mähne: Locken vom Kamm am Hals herab, auf der rechten Seite länger
        T = (H[-1] - H[0]) / np.linalg.norm(H[-1] - H[0])
        ruck = V3(0, -T[2], T[1])
        ruck = ruck if ruck[2] > 0 else -ruck
        for i in range(24):
            f = i / 23.0
            c = H[0] * (1 - f) ** 2 + H[1] * 2 * f * (1 - f) + H[-1] * f * f
            r = np.interp(f, [0, .5, 1], [.40, .31, .20])
            c = c + ruck * r * .97 + T * .06
            for sx in (-1, 1):
                l = J.get('maehne_lr', (.72, 1.0))[sx > 0] * (.88 + .22 * math.sin(i * 1.9 + sx))
                if l < .15:
                    # Seite ohne Mähne: nur die Büschel auf dem Kamm wehen nach hinten
                    d = smin(d, kapsel(p, c + V3(sx * .02, 0, 0), c + ruck * (.05 + .03 * math.sin(i * 2.3)) - T * .10 + V3(sx * .045, 0, 0), .046, .014), .012)
                    continue
                br = r / 1.45
                q0 = c + V3(sx * .02, .015, 0)
                q1 = c - ruck * r * .40 * l + V3(sx * (br * .86 + .02), -.03, 0)
                q2 = c - ruck * r * .92 * l + V3(sx * (br * 1.04 + .03 + .02 * math.sin(i * 2.7)), -.13 * l, .05 * math.sin(i * 2.2))
                q3 = c - ruck * r * 1.30 * l + V3(sx * (br * 1.0 + .035), -.26 * l, .06 * math.sin(i * 1.3 + 1))
                g = kette(kapsel(p, q0, q1, .046, .050), p, [q1, q2, q3], [.050, .042, .012], .03)
                d = smin(d, g, .010)
        for j in (-1, 0, 1):
            d = smin(d, kette(kapsel(p, o - t * .06 + V3(j * .03, 0, 0), o + n * .12 + t * .04 + V3(j * .035, 0, 0), .040, .036), p, [o + n * .12 + t * .04 + V3(j * .035, 0, 0), o + n * .115 + t * .20 + V3(j * .05, 0, 0)], [.036, .010], .02), .012)
        # Zügel vom Gebiss am Hals entlang zur Hand
        ha = V3(*J['reiter']['hand_l'])
        for sx in (-1, 1):
            z0 = m + V3(sx * .078, 0, 0) - t * .10 - n * .03
            z1 = H[1] * .6 + H[0] * .4 + V3(sx * (.27 if 'keule' not in J else .245), 0, -.04)
            for u, v in ((z0, z1), (z1, V3(sx * .10, ha[1] - .02, ha[2] - .03))):
                d = smin(d, kapsel(p, u, v, .017), .008)
        return d

    def kopf_hals(self, p, d):
        """Hals und Kopf aus den Umrisslinien des Seitenfotos: Stationen vom Widerrist zum Genick und vom Genick zu den Lippen,
        dazu Jochbein, Kinnbacken, Nüstern, Ohren, Zaumzeug und die lange Mähne auf der linken Seite"""
        J = self.J
        # Der Hals biegt sich leicht nach rechts, der Kopf steht damit eine Handbreit neben der Mitte
        q = p - np.stack([.11 * np.clip((-1.25 - p[:, 2]) / .55, 0, 1.2), 0 * p[:, 0], 0 * p[:, 0]], 1)
        a = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1)
        h = rohr(q, *J['profil']['hals'])
        for Q, br, ti in (([(.15, 2.86, -1.55), (.20, 2.55, -1.62), (.26, 2.18, -1.66)], .035, .016), ([(.13, 3.02, -1.36), (.20, 2.76, -1.24), (.27, 2.46, -1.16)], .06, .012)):
            k = np.minimum.reduce([kapsel(a, V3(*u), V3(*v), 0.0) for u, v in zip(Q, Q[1:])])
            h = h + ti * np.exp(-(k / br) ** 2)
        # Falten hinter dem Kinnbacken, wo der Hals sich beugt
        h = h - .007 * figuren_fein.straehne((a[:, 2] + .55 * a[:, 1]) * 95) * np.exp(-((a[:, 1] - 2.95) / .11) ** 2 - ((a[:, 2] + 1.42) / .06) ** 2)
        d = smin(d, h, .10)
        k = rohr(q, *J['profil']['kopf'])
        t, n = V3(0, -.887, -.463), V3(0, .463, -.887)          # längs des Nasenrückens, zur Stirn
        k = smin(k, ell(a, V3(.088, 2.945, -1.545), V3(.040, .135, .112)), .035)                                    # Kinnbacken
        k = smin(k, kapsel(a, V3(.112, 2.955, -1.690), V3(.070, 2.730, -1.800), .020, .009), .022)                  # Jochleiste
        k = smax(k, -ell(a, V3(.135, 3.115, -1.620), V3(.034, .040, .045)), .035)                                   # Schläfengrube
        k = smax(k, -kapsel(a, V3(.095, 2.86, -1.795), V3(.072, 2.70, -1.875), .022, .012), .030)                   # flache Seite des Nasenbeins
        k = smin(k, ell(a, V3(.112, 3.055, -1.672), V3(.028, .026, .050)), .020)                                    # Augenbogen
        k = smax(k, -ell(a, V3(.134, 3.012, -1.678), V3(.026, .026, .034)), .014)
        k = smin(k, ell(a, V3(.112, 3.013, -1.678), V3(.024, .024, .030)), .005)
        k = smin(k, kapsel(a, V3(.120, 2.985, -1.650), V3(.118, 2.988, -1.705), .010, .008), .010)                  # Unterlid
        k = smin(k, ell(a, V3(.056, 2.622, -1.900), V3(.032, .050, .040)), .022)                                    # Nüster
        k = smax(k, -kapsel(a, V3(.086, 2.640, -1.905), V3(.080, 2.600, -1.893), .019, .013), .010)
        k = smax(k, -kapsel(a, V3(.072, 2.592, -1.765), V3(.026, 2.500, -1.915), .009, .007), .009)                 # Maulspalte
        k = smin(k, ell(a, V3(0, 2.487, -1.800), V3(.040, .032, .050)), .02)
        # Zaumzeug: Nasenriemen, Stirnriemen, Backenstück liegen als flache Bänder auf
        l = (a - V3(0, 3.19, -1.50)) @ t
        b = np.minimum(np.abs(l - .47), np.abs(l - .105))
        c = np.minimum(kapsel(a * V3(0, 1, 1), V3(0, 3.20, -1.50), V3(0, 2.80, -1.690), 0.0), kapsel(a * V3(0, 1, 1), V3(0, 2.80, -1.690), V3(0, 2.585, -1.785), 0.0))
        k = k - .009 * np.clip((.019 - np.minimum(b, c)) / .006, 0, 1)
        k = smin(k, ell(a, V3(.078, 2.585, -1.785), V3(.018, .034, .034)), .006)                                    # Gebissbuckel
        # Ohren: schmale Tüten, nach vorn offen
        oh = kapsel(a, V3(.058, 3.200, -1.535), V3(.074, 3.300, -1.530), .034, .037)
        oh = smin(oh, kapsel(a, V3(.074, 3.300, -1.530), V3(.064, 3.400, -1.512), .035, .004), .02)
        k = smin(k, smax(oh, -kapsel(a, V3(.080, 3.255, -1.572), V3(.068, 3.385, -1.540), .024, .003), .006), .018)
        d = smin(d, k, .035)
        # Stirnschopf und Mähne
        for i in range(7):
            x = -.055 + .018 * i
            u = [V3(x * .5, 3.255, -1.53), V3(x, 3.235 + .01 * math.sin(i * 2), -1.655), V3(x * 1.25 + .012 * math.sin(i * 3), 3.10 - .03 * (i % 3), -1.775 + .02 * (i % 2)), V3(x * 1.1 + .02 * math.cos(i * 2.1), 2.985 - .035 * ((i * 2) % 3), -1.838)]
            d = smin(d, kette(kapsel(q, u[0], u[1], .026, .027), q, u[1:], [.027, .020, .006], .02), .006)
        F, R = J['profil']['hals'][0], J['profil']['hals'][1]
        for lage in range(2):
            m = 27 if lage == 0 else 23
            for i in range(m):
                f = (i + .5 * lage) / m * (len(F) - 1.001)
                j = int(f)
                z, y = ((1 - f + j) * np.array(F[j]) + (f - j) * np.array(F[j + 1]))
                w = float(np.interp(f, range(len(R)), J['profil']['hals'][3]))
                l_ = (.86 + .20 * math.sin(i * 1.7 + lage)) * (.80 + .20 * math.sin(math.pi * min(1, f / 4.6)))
                s1, s2 = math.sin(i * 2.3 + lage), math.sin(i * 1.3 + 1 + 2 * lage)
                v = 1.0 - .25 * lage
                u = [V3(.01, y - .010, z), V3(-.55 * w - .040, y - .085, z - .035 + .02 * s1), V3(-.95 * w - .055 + .015 * s2, y - .235 * l_, z - .045 + .055 * s2),
                     V3(-1.03 * w - .060 - .02 * s1, y - .385 * l_, z + .005 - .055 * s1), V3(-1.05 * w - .050, y - .50 * l_, z + .015 + .055 * s2)]
                d = smin(d, kette(kapsel(q, u[0], u[1], .030, .034 * v), q, u[1:], [.034 * v, .032 * v, .024 * v, .005], .02), .004)
                if lage == 0 and i % 3 != 1:
                    # Büschel, die über den Kamm nach rechts und hinten fallen
                    u = [V3(0, y - .015, z), V3(.055, y - .025, z + .030), V3(.085 + .02 * s1, y - .100, z + .075 + .03 * s2), V3(.085, y - .190, z + .075 + .04 * s1)]
                    d = smin(d, kette(kapsel(q, u[0], u[1], .034, .030), q, u[1:], [.026, .019, .004], .02), .004)
        # Zügel: schmale Riemen, die vom Gebiss in leichtem Bogen zur linken Hand hängen
        ha = V3(*J['reiter']['hand_l'])
        for sx in (-1, 1):
            u = [V3(.11 + sx * .085, 2.575, -1.77), V3(.06 + sx * .225, 2.455, -1.55), V3(sx * .290, 2.395, -1.28), V3(sx * .235, 2.41, -1.00), ha + V3(sx * .03, -.03, -.05)]
            d = smin(d, kette(kapsel(p, u[0], u[1], .013), p, u[1:], [.013] * 4, .02), .005)
        return d

    def mensch(self, p):
        J = self.J
        P = {k: V3(*v) for k, v in J['reiter'].items() if not isinstance(v, (list, str, bool))}
        hu, br, na, ko = P['huefte'], P['brust'], P['nacken'], P['kopf']
        d = kapsel(p, hu, br, .27, .29)
        d = smin(d, ell(p, br + V3(0, .02, -.04), V3(.33, .27, .235)), .08)
        d = smin(d, ell(p, br + V3(0, .17, .02), V3(.40, .13, .17)), .08)
        d = kette(d, p, [na - V3(0, .10, 0), na + V3(0, .08, 0)], [.13, .105], .05)
        if J['reiter'].get('art') == 'imperator' and not self.mit_kopf:
            d = kapsel(p, hu + V3(0, .20, 0), br, .245, .280)
            d = smin(d, ell(p, br + V3(0, .02, -.04), V3(.33, .27, .235)), .08)
            d = smin(d, ell(p, br + V3(0, .17, .02), V3(.40, .13, .17)), .08)
            d = kette(d, p, [na - V3(0, .10, 0), na + V3(0, .08, 0)], [.13, .105], .05)
            return self.arme_beine(p, self.schuppen(p, d, hu, br), P, hu, br)
        k = ell(p, ko, V3(.135, .185, .165))
        k = smin(k, ell(p, ko + V3(0, -.07, -.045), V3(.100, .120, .120)), .04)
        k = smin(k, kapsel(p, ko + V3(0, .035, -.155), ko + V3(0, -.035, -.190), .016, .026), .02)
        k = smin(k, ell(p, ko + V3(0, -.135, -.115), V3(.05, .035, .045)), .02)
        for sx in (-1, 1):
            k = smin(k, kapsel(p, ko + V3(sx * .02, .045, -.150), ko + V3(sx * .085, .04, -.125), .014), .015)
            k = smax(k, -ell(p, ko + V3(sx * .052, .012, -.165), V3(.030, .017, .022)), .015)
        d = smin(d, k, .03)
        if J['reiter'].get('peruecke'):
            # Allongeperücke: Locken bis auf die Schultern
            w = smin(ell(p, ko + V3(0, .045, .045), V3(.165, .175, .160)), ell(p, ko + V3(0, -.17, .11), V3(.19, .21, .11)), .06)
            for i in range(74):
                a = i * 2.39996
                y = .205 - .62 * (i / 73.0)
                r = .165 * math.sqrt(max(0, 1 - ((y - .03) / .20) ** 2)) if y > .06 else .165 + .05 * min(1, (.06 - y) / .3)
                q = ko + V3(math.sin(a) * r, y, .045 - math.cos(a) * r * (.95 if y > 0 else .8))
                if q[2] < ko[2] - .055 and y < .13:
                    continue
                w = smin(w, ell(p, q, V3(.040, .046, .040)) + .006 * np.sin((p[:, 1] - q[1]) * 150), .010)
            d = smin(d, smax(w, ko[2] - .125 - p[:, 2], .02), .012)
        else:
            w = ell(p, ko + V3(0, .055, .025), V3(.150, .160, .155)) + .007 * np.sin(p[:, 0] * 95) * np.sin(p[:, 1] * 80 + p[:, 2] * 60)
            d = smin(d, smax(w, ko[1] + .035 - (p[:, 2] - ko[2]) * .6 - p[:, 1], .02), .015)
            for sx in (-1, 1):
                d = smin(d, ell(p, ko + V3(sx * .125, -.02, -.02), V3(.03, .10, .05)), .02)
        return self.arme_beine(p, d, P, hu, br)

    def schuppen(self, p, d, hu, br):
        """Schuppenpanzer: runde Schuppen in versetzten Reihen, jede Reihe liegt auf der darunter"""
        a = np.arctan2(p[:, 0], -(p[:, 2] - br[2])) * 4.6
        v = (br[1] + .26 - p[:, 1]) / .072
        j = np.floor(v)
        fo, fu = ((a + .5 * (k % 2)) % 1 - .5 for k in (j - 1, j))
        oben = v < j + .55 * np.sqrt(np.maximum(0, 1 - (2 * fo) ** 2))
        f, s = np.where(oben, fo, fu), np.where(oben, v - j + 1, v - j)
        h = .25 + .75 * np.clip(s / 1.5, 0, 1) - .45 * np.clip((np.abs(f) - .38) / .12, 0, 1)
        m = np.clip((p[:, 1] - hu[1] - .28) / .03, 0, 1) * np.clip((br[1] + .23 - p[:, 1]) / .04, 0, 1)
        return d - .021 * m * np.clip(h, 0, 1)

    def streifen(self, p, o, r, u, r0, r1, n, tief, ph=0.0):
        """Kranz aus Lederstreifen um die Achse r ab o, u = Länge, r0 und r1 = Halbmesser oben und unten, unten ein Perlsaum"""
        r = r / np.linalg.norm(r)
        e = np.cross(r, V3(0, 0, 1.0))
        e = e / np.linalg.norm(e)
        q = p - o
        t = q @ r
        x, y = q @ e, q @ np.cross(r, e)
        w = np.arctan2(x, y) + ph
        f = np.clip(t / u, 0, 1.1)
        c = figuren_fein.straehne(w * n)
        rr = r0 + (r1 - r0) * f ** .8
        d = np.hypot(x, y) - rr - tief * (.4 + .6 * f) * c - .010 * np.clip(1 - ((t - u + .024) / .016) ** 2, 0, 1) * (.65 + .35 * np.cos(w * n * 3))
        return smax(smax(d, t - u - .010 * c, .010), -t - .06, .02)

    def arme_beine(self, p, d, P, hu, br):
        J = self.J
        for sx, el, ha in ((1, P['ell_r'], P['hand_r']), (-1, P['ell_l'], P['hand_l'])):
            sch = br + V3(sx * .37, .16, .02)
            d = smin(d, ell(p, sch, V3(.155, .15, .15)), .05)
            d = kette(d, p, [sch, el, ha], [.125, .090 if J['reiter'].get('art') == 'imperator' else .098, .066], .04)
            d = smin(d, ell(p, el * .72 + ha * .28, V3(.098, .098, .105)), .05)
            d = smin(d, ell(p, ha, V3(.062, .058, .072)), .02)
            for j in range(4):
                f = ha + V3(-sx * .02, .045 - .032 * j, -.055)
                d = smin(d, kette(kapsel(p, f, f + V3(-sx * .025, -.004, -.030), .021), p, [f + V3(-sx * .025, -.004, -.030), f + V3(-sx * .070, -.008, -.010)], [.021, .017], .01), .008)
            d = smin(d, kapsel(p, ha + V3(sx * .01, .05, -.02), ha + V3(-sx * .045, .065, -.055), .023, .018), .010)
        for sx in (-1, 1):
            # Die Beine dürfen verschieden stehen: „_l“ überschreibt die linke Seite
            kn, fe, sp = [P[q + '_l'] if sx < 0 and q + '_l' in P else P[q] * V3(sx, 1, 1) for q in ('knie', 'ferse', 'spitze')]
            d = kette(d, p, [hu + V3(sx * .20, -.04, -.05), kn], [.21, .150], .08)
            wa = kn * .62 + fe * .38 + V3(0, .0, .045)
            d = kette(d, p, [kn, wa, fe], [.128, .128, .072], .05)
            d = smin(d, ell(p, kn + V3(0, .02, -.05), V3(.105, .12, .10)), .03)
            d = kette(d, p, [fe + V3(0, -.03, .03), sp], [.078, .050], .03)
            if J['reiter'].get('art') == 'imperator':
                # antike Halbstiefel mit Streifenkranz unter dem Knie, der Reiter sitzt ohne Steigbügel
                a = fe - kn
                d = smin(d, self.streifen(p, kn + a * .20, a, .15, .118, .150, 11, .010), .010)
                d = smin(d, self.streifen(p, kn + a * .86, a, .035, .082, .090, 9, .003), .010)
                continue
            # Steigbügel
            d = smin(d, kasten(p, (fe + sp) / 2 + V3(0, -.085, -.02), (.10, .016, .06), .01), .012)
            d = smin(d, kapsel(p, (fe + sp) / 2 + V3(sx * .10, -.08, -.02), kn + V3(sx * .05, -.05, .06), .013), .01)
        return d

    def zeug(self, p, d):
        """Kleidung, Sattel, Waffen je nach Reiter"""
        J, R = self.J, self.J['reiter']
        P = {k: V3(*v) for k, v in R.items() if not isinstance(v, (list, str, bool))}
        hu, br = P['huefte'], P['brust']
        if R['art'] == 'imperator':
            # Faltenschurz: weitet sich von der Hüfte über Sattel und Oberschenkel, seitlich tiefer als vorn und hinten
            x, y, z = p[:, 0], p[:, 1], p[:, 2]
            yo = hu[1] + .34
            t = np.clip((yo - y) / .62, 0, 1.3)
            rx, rz, cz = .265 + .320 * t ** .75, .255 + .470 * t ** .80, hu[2] - .03 - .03 * t
            w = np.arctan2(x / rx, -(z - cz) / rz)
            rr = np.hypot(x / rx, (z - cz) / rz)
            yu = hu[1] - .29 + .17 * np.cos(w) ** 2 + .016 * np.abs(np.sin(w * 15))
            m = np.minimum(rx, rz) * .85
            # breite Lederstreifen, dazwischen tiefe Kerben, jeder mit Mittelrippe und Falten am Ansatz
            sw = np.abs(np.sin(w * 15 + .25 * np.sin(y * 7 + 3 * w)))
            fa = (.010 + .034 * t) * (np.clip(sw / .45, 0, 1) - .75) + .006 * np.clip((sw - .86) / .10, 0, 1) + .005 * figuren_fein.straehne(w * 45 + 2 * np.sin(y * 9))
            saum = .013 * np.clip(1 - ((y - yu - .030) / .020) ** 2, 0, 1) * (.65 + .35 * np.cos(w * 114)) + .006 * np.clip(1 - ((y - yu - .062) / .010) ** 2, 0, 1)
            sk = smax(smax((rr - 1) * m - fa - saum, yu - y, .014), y - yo, .02)
            d = smin(d, sk, .012)
            # kurzer Kranz über den Falten, Gürtel mit Schließe
            yk = hu[1] + .185 + .012 * np.cos(w * 20)
            kr = smax(smax((rr - 1) * m - .022 - .008 * figuren_fein.straehne(w * 20) - .008 * np.clip(1 - ((y - yk - .02) / .014) ** 2, 0, 1), yk - y, .010), y - yo, .015)
            d = smin(d, kr, .008)
            gu = smax((np.hypot(x / .285, (z - hu[2] - .02) / .275) - 1) * .27, np.abs(y - yo - .01) - .030, .012) - .003 * np.cos(w * 40)
            d = smin(d, gu, .008)
            # Schulterklappe und zwei Lagen Lederstreifen über den Oberarmen
            for sx, el in ((1, P['ell_r']), (-1, P['ell_l'])):
                o = br + V3(sx * .355, .175, .02)
                r = el - o
                d = smin(d, self.streifen(p, o, r, .285, .150, .200, 13, .013), .010)
                d = smin(d, self.streifen(p, o, r, .150, .165, .198, 9, .010, .3), .008)
                w_ = np.arctan2(p[:, 2] - o[2], p[:, 1] - o[1] + .10)
                d = smin(d, ell(p, o + V3(sx * .010, .035, 0), V3(.165, .125, .170)) - .010 * figuren_fein.straehne(w_ * 13) * np.clip((np.abs(p[:, 0]) - .30) / .10, 0, 1), .012)
            # Kommandostab rechts, Degen links
            h = P['hand_r']
            d = smin(d, kapsel(p, h + V3(.03, -.22, .44), h + V3(-.03, .06, -.33), .030, .034), .012)
            g = hu + V3(-.44, .14, .24)
            v = V3(-.15, -1.00, .12)
            q = p - g
            s = np.clip((q @ v) / (v @ v), 0, 1)
            q = q - s[:, None] * v
            d = np.minimum(d, np.sqrt((q[:, 0] / .55) ** 2 + q[:, 1] ** 2 + q[:, 2] ** 2) - (.030 - .014 * s))                       # flache Scheide
            d = smin(d, kapsel(p, g + V3(-.01, .02, -.11), g + V3(-.03, .02, .11), .019), .010)           # Parierstange
            d = smin(d, kapsel(p, g, g + V3(.02, .17, .02), .019, .022), .008)
            d = smin(d, ell(p, g + V3(.022, .20, .022), V3(.034, .038, .034)), .008)
            # Raubtierfell unter dem Sattel: die Pranken hängen auf die Kruppe; vorn die Pistolenhalfter
            for sx in (-1, 1):
                a, b = V3(sx * .485, 1.98, -.16), V3(sx * .52, 1.44, -.02)
                mi = (a + b) / 2 + V3(sx * .03, 0, .045)
                fe = .006 * figuren_fein.straehne(p[:, 1] * 150 + p[:, 2] * 60)
                d = smin(d, kette(kapsel(p, a, mi, .046, .032), p, [mi, b], [.032, .050], .02) - fe, .015)
                q = V3(sx * .515, 1.56, -.24)
                d = smin(d, kapsel(p, V3(sx * .47, 1.84, -.40), q, .036, .014) - fe, .015)
                for j in range(4):
                    f = b + V3(sx * .012, .0, -.066 + .044 * j)
                    d = smin(d, kapsel(p, f, f + V3(0, -.105, -.012 + .012 * j), .021, .010), .008)
                d = smin(d, kapsel(p, V3(sx * .35, 2.09, -1.02), V3(sx * .37, 2.12, -1.28), .058, .050), .015)
                for o, y, z in ((.395, 2.125, -1.36), (.385, 2.185, -1.30), (.385, 2.060, -1.31)):
                    w_ = np.hypot(p[:, 1] - y, p[:, 2] - z)
                    d = smin(d, ell(p, V3(sx * o, y, z), V3(.042, .062, .062)) - .007 * np.cos(np.clip(w_ / .062, 0, 1.3) * 9), .008)
        else:
            # Krönungsmantel über Rücken und Kruppe, Hermelinkragen, Zepter
            z0 = np.interp(p[:, 1], [hu[1] - .95, hu[1] - .30, hu[1] + .10, br[1] + .20], [.98, .74, .34, .16])
            br_ = np.interp(p[:, 1], [hu[1] - .95, hu[1] - .30, hu[1] + .10, br[1] + .20], [.60, .58, .47, .40])
            q = np.sqrt((p[:, 0] / br_) ** 2 + ((p[:, 2] - br[2] - .02) / z0) ** 2)
            w = np.arctan2(p[:, 0] / br_, (p[:, 2] - br[2] - .02) / z0)
            tief = np.clip((br[1] + .15 - p[:, 1]) / .9, .15, 1)
            ma = (q - 1) * np.minimum(br_, z0) * .8 + tief * (.034 * np.sin(w * 11 + 1.5 * np.sin(p[:, 1] * 2.1)) + .014 * np.sin(w * 23 + p[:, 1] * 3))
            ma = smax(smax(ma, p[:, 1] - br[1] - .22, .08), hu[1] - .92 - p[:, 1] + .10 * np.abs(p[:, 0]), .03)
            ma = smax(ma, br[2] - .02 - p[:, 2] + .16 * np.clip(hu[1] - p[:, 1], 0, 1), .10)
            d = smin(d, ma, .04)
            # Hermelinkragen und Mantelärmel über den Oberarmen
            kr = ell(p, br + V3(0, .13, .03), V3(.50, .20, .29)) + .008 * np.sin(p[:, 0] * 46) * np.sin(p[:, 1] * 46) * np.sin(p[:, 2] * 46)
            d = smin(d, kr, .015)
            for sx in (-1, 1):
                q = br + V3(sx * .47, -.12, .06)
                d = smin(d, smax(ell(p, q, V3(.175, .34, .21)) + .014 * np.sin(np.arctan2(p[:, 2] - q[2], (p[:, 0] - q[0])) * 8), q[1] - .22 - p[:, 1], .03), .03)
            d = smin(d, ell(p, hu + V3(0, -.05, -.02), V3(.42, .22, .40)), .06)
            h = P['hand_r']
            d = smin(d, kapsel(p, h + V3(-.02, -.14, -.06), h + V3(.10, .92, .30), .024, .020), .012)
            d = smin(d, ell(p, h + V3(.105, .97, .315), V3(.062, .085, .062)), .015)
            d = smin(d, ell(p, h + V3(.095, .86, .285), V3(.045, .022, .045)), .01)
        return d

    def __call__(self, p):
        return smin(self.tier(p), self.reiter(p), .035)

    def reiter(self, p):
        if self.J['reiter']['art'] == 'koenig':
            return Koenig(self.J['reiter'])(p)
        return self.zeug(p, self.mensch(p))

    def tier(self, p):
        """Pferd mit Decke"""
        a = self.pferd(p)
        if self.J['reiter']['art'] == 'koenig':
            return np.minimum(a, Koenig(self.J['reiter']).decke(p, a))
        c = V3(*self.J['decke'])
        if 'fell' in self.J:
            # Decke mit Kordelsaum und Perlreihe, darunter hängt das Fell mit gezacktem Rand und Haarstrich hervor, davor der Sattelgurt
            z, y = p[:, 2], p[:, 1]
            u = np.interp(z, [q[0] for q in self.J['saum']], [q[1] for q in self.J['saum']])
            # oben endet die Decke unter dem Schurz, sonst liefe sie den Hals hinauf
            seite = np.maximum(np.maximum(z - .29, -1.18 - z), y - np.interp(z, [-1.18, -.80, -.30], [1.92, 2.20, 2.55]))
            f = u - .085 + .032 * np.sin(z * 31) + .020 * np.sin(z * 77 + 1)
            fe = figuren_fein.straehne(z * 150 + 9 * np.sin(y * 14)) * .010
            r = np.minimum(a, smax(smax(a - .022 - fe, f - y, .014), seite + .04, .02))
            k = .012 * np.clip(1 - ((y - u - .020) / .016) ** 2, 0, 1) + .010 * np.clip(1 - ((y - u - .062) / .018) ** 2, 0, 1) * (.55 + .45 * np.cos(z * 150))
            r = np.minimum(r, smax(smax(a - .034 - k, u - y, .010), seite, .015))
            return np.minimum(r, smax(smax(a - .014, np.abs(z + 1.10 + .10 * (y - 1.6)) - .040, .010), y - 1.75, .01))
        # Schabracke: angehobene Schale auf dem Pferdekörper
        n = self.J.get('neigung', 0.0)
        y = p[:, 1] - c[1] + (p[:, 2] - c[2]) * n
        m = np.minimum(.52 - np.abs(p[:, 2] - c[2]), y + .62)
        return np.minimum(a, smax(a - .040, -m, .02))


def linie(x, P):
    """Kennlinie aus Stützpunkten"""
    return np.interp(x, [q[0] for q in P], [q[1] for q in P])


class Koenig:
    """König Johann zu Pferd: Rock unter dem weiten Krönungsmantel mit Schulterkragen, Zepter, Säbel, darunter die bestickte Decke.
    Umrisse nach dem Seitenfoto (140 Bildpunkte je Meter), der Mantel fällt auf jeder Seite in zwei Bögen: über das Knie und hinter dem Sattel"""

    VORN = [(1.60, -.79), (2.16, -.79), (2.37, -.80), (2.66, -.73), (2.80, -.68), (2.94, -.59), (3.23, -.39), (3.62, -.33), (3.9, -.22)]
    HINTEN = [(1.60, .84), (2.37, .84), (2.66, .82), (2.80, .72), (2.94, .54), (3.23, .43), (3.62, .22), (3.9, .10)]
    BREIT = [(1.60, .77), (2.00, .755), (2.37, .72), (2.66, .65), (2.80, .59), (2.94, .54), (3.23, .47), (3.62, .38), (3.9, .22)]
    MANTEL = [(-.80, 2.20), (-.57, 1.96), (-.29, 1.86), (-.11, 2.01), (-.03, 2.23), (0, 2.30), (.14, 2.12), (.32, 1.87), (.46, 1.70), (.61, 1.84), (.75, 2.23), (.84, 2.72)]
    DECKE = [(-1.12, 2.13), (-1.0, 1.87), (-.79, 1.77), (-.50, 1.66), (-.29, 1.64), (-.06, 1.87), (.04, 1.94), (.21, 1.66), (.39, 1.48), (.51, 1.46), (.68, 1.62), (.89, 2.12), (1.10, 2.62), (1.14, 2.75)]

    def __init__(self, R):
        self.R = R
        self.P = {k: V3(*v) for k, v in R.items() if not isinstance(v, (list, str, bool))}

    def schenkel(self, p, dick):
        """Bein unter dem Stoff: Mantel und Decke spannen sich über Knie und Wade"""
        q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
        P = self.P
        return kette(kapsel(q, P['huefte'] + V3(.28, -.05, -.05), P['knie'], .25, .16 + dick), p=q, P=[P['knie'], P['ferse']], r=[.16 + dick, .12 + dick], k=.06)

    def decke(self, p, pferd):
        """Schabracke auf dem Pferd mit breitem gesticktem Rand zwischen zwei Kordeln"""
        y, z = p[:, 1], p[:, 2]
        u = y - linie(z, self.DECKE)
        vorn = linie(y, [(2.0, -1.10), (2.45, -1.02), (2.80, -.80), (3.2, -.70)])
        m = np.minimum(np.minimum(u * .8, z - vorn), 1.13 - z)
        k = .012 * (np.clip(1 - ((u - .025) / .018) ** 2, 0, 1) + np.clip(1 - ((u - .165) / .014) ** 2, 0, 1)) * (.7 + .3 * np.sin((z + y) * 130))
        ran = .010 * np.clip(np.sin(z * 34 + 2.2 * np.sin(u * 40)) * np.cos((u - .095) * 26), 0, 1) * (np.abs(u - .095) < .06)
        falt = .012 * np.sin(z * 9 + y * 5) * np.clip(1 - u / .5, 0, 1)
        # vorn liegt die Decke mit unter dem Mantel über dem Bein, nur der Stiefel schaut heraus
        zv, zh, rx = linie(y, self.VORN), linie(y, self.HINTEN), linie(y, self.BREIT)
        rr = (np.abs(p[:, 0] / rx) ** 3.4 + np.abs((z - (zv + zh) / 2) / ((zh - zv) / 2)) ** 3.4) ** (1 / 3.4)
        bein = smin((rr - 1) * np.minimum(rx, (zh - zv) / 2) * .85 + .012, self.schenkel(p, .035), .10)
        bein = np.maximum(bein, np.maximum(z - .10, y - 2.7))
        return smax(np.minimum(pferd - .045, bein) - falt - k - ran, -m, .016)

    def mantel(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        zv, zh, rx = linie(y, self.VORN), linie(y, self.HINTEN), linie(y, self.BREIT)
        zm, rz = (zv + zh) / 2, (zh - zv) / 2
        # fast rechteckiger Querschnitt: Der Stoff liegt über dem Knie weit vorn noch breit auf
        rr = (np.abs(x / rx) ** 3.4 + np.abs((z - zm) / rz) ** 3.4) ** (1 / 3.4)
        u = y - linie(z, self.MANTEL)
        hint = 1 / (1 + np.exp(-np.clip((z - .01) / .012, -40, 40)))         # hinter dem Schlitz liegt der Mantel über dem vorderen Teil
        # hinten fallen die Falten strahlenförmig von der Schulter, vorn hängen sie in Bögen über dem Knie
        th = np.arctan2(z - .06, np.maximum(3.80 - y, .05))
        f1 = figuren_fein.straehne(th * 38 + 1.2 * np.sin(y * 3 + 2 * np.sign(x))) * (.008 + .030 * np.clip((3.55 - y) / 1.3, 0, 1))
        f2 = figuren_fein.straehne(u * 30 - 2.5 * z + .8 * np.sin(z * 7 + np.sign(x))) * .017 * np.clip((3.05 - y) / .25, 0, 1)
        f2 = f2 + figuren_fein.straehne(x * 24 + y * 5) * .008 * np.clip((y - 2.9) / .2, 0, 1)
        saum = np.clip(1 - u / .15, 0, 1) * hint
        st = .010 * (np.clip(1 - ((u - .02) / .014) ** 2, 0, 1) + np.clip(1 - ((u - .135) / .012) ** 2, 0, 1)) + .009 * np.clip(np.sin((z * .7 + y) * 44) * np.cos((u - .078) * 34), 0, 1) * (np.abs(u - .078) < .045)
        falten = (f1 * hint + f2 * (1 - hint)) * (1 - .75 * saum) + st * hint
        d = smin((rr - 1) * np.minimum(rx, rz) * .85, self.schenkel(p, .045), .12) - falten - .045 * hint * np.clip((3.6 - y) / .1, 0, 1)
        return smax(smax(d, -u * .8, .02), y - 3.72, .05)

    def kragen(self, p):
        """Schulterkragen: vorn und seitlich kurz, hinten bis zwischen die Schulterblätter, oben der stehende Pelzkragen"""
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        t = np.clip((3.88 - y) / .62, 0, 1.1)
        rx, rz = .175 + .445 * t ** .62, .165 + .315 * t ** .62
        w = np.arctan2(x / rx, -(z - .07) / rz)
        rr = np.hypot(x / rx, (z - .07) / rz)
        yu = 3.55 - .26 * np.clip(-np.cos(w), 0, 1) ** 1.2 + .05 * np.cos(w * 2) + .012 * np.cos(w * 14)
        f = figuren_fein.straehne(w * 15 + 1.5 * np.sin(w * 3)) * .013 * np.clip(t * 1.6, 0, 1)
        r = .010 * np.clip(1 - ((y - yu - .022) / .016) ** 2, 0, 1)
        d = smax(smax((rr - 1) * np.minimum(rx, rz) * .85 - f - r, yu - y, .016), y - 3.86, .03)
        q = np.hypot(np.hypot(x / 1.05, z - .03) - .165, y - 3.84 - .10 * (z - .03)) - .052
        return smin(d, q - .008 * np.sin(x * 60) * np.sin(y * 55) * np.sin(z * 58), .015)

    def __call__(self, p):
        P, R = self.P, self.R
        br, na = P['brust'], P['nacken']
        d = smin(kapsel(p, P['huefte'], br, .33, .30), ell(p, br + V3(0, .02, -.05), V3(.38, .32, .27)), .08)
        d = smin(d, kapsel(p, br, na, .20, .13), .08)
        for sx, s in ((1, 'r'), (-1, 'l')):
            sch, el, ha = V3(sx * .45, 3.54, .02), P['ell_' + s], P['hand_' + s]
            a = kette(ell(p, sch, V3(.185, .19, .19)), p, [sch, el, ha], [.165, .150, .100], .05)
            lang = ((p - el) @ (ha - el)) / ((ha - el) @ (ha - el))
            a = a - .010 * figuren_fein.straehne(p[:, 1] * 34 + p[:, 2] * 22 * sx) * np.clip(1.0 - lang, 0, 1)
            # Ärmelaufschlag mit Stickerei, dann der Handschuh um die Zügel
            q = el * .24 + ha * .76
            ma = kapsel(p, q, el * .06 + ha * .94, .132, .122) - .006 * np.cos(p[:, 1] * 90) * np.cos(p[:, 0] * 80 + p[:, 2] * 80)
            a = smin(a, smax(ma, np.abs(lang - .84) * np.linalg.norm(ha - el) - .075, .012), .008)
            v = (ha - el) / np.linalg.norm(ha - el)
            h = ell(p, ha + v * .06, V3(.074, .070, .088))
            for j in range(4):
                f = ha + v * .10 + V3(-sx * .02, .050 - .036 * j, 0)
                h = smin(h, kette(kapsel(p, f, f + V3(-sx * .040, -.004, -.030), .025), p, [f + V3(-sx * .040, -.004, -.030), f + V3(-sx * .085, -.010, .005)], [.024, .019], .01), .008)
            d = smin(d, smin(a, h, .02), .03)
            # Stiefel: Schaft unter dem Mantel, Fuß im Bügel, Sporn
            kn, fe, sp = (P[k] * V3(sx, 1, 1) for k in ('knie', 'ferse', 'spitze'))
            b = kette(kapsel(p, P['huefte'] + V3(sx * .28, -.05, -.05), kn, .24, .17), p, [kn, fe], [.150, .098], .04)
            b = smin(b, kette(kapsel(p, fe + V3(0, -.03, -.02), (fe + sp) / 2 + V3(0, .0, 0), .090, .088), p, [(fe + sp) / 2, sp], [.086, .062], .03), .03)
            b = smin(b, kasten(p, fe + V3(0, -.105, -.02), (.055, .030, .080), .01), .012)
            b = smin(b, kapsel(p, fe + V3(0, -.01, .08), fe + V3(0, .0, .22), .013), .010)
            b = np.minimum(b, ell(p, fe + V3(0, .0, .235), V3(.012, .038, .038)))
            m = (fe + sp) / 2 + V3(0, -.10, -.06)
            b = np.minimum(b, kasten(p, m, (.105, .014, .055), .008))
            for q in (-1, 1):
                b = np.minimum(b, kapsel(p, m + V3(q * .100, 0, 0), m + V3(0, .34, .03), .013))
            d = np.minimum(d, b)
        d = np.minimum(d, self.mantel(p))
        # Halsbinde und Ordensband vorn, darüber der Kragen
        d = smin(d, ell(p, V3(0, 3.62, -.32), V3(.13, .10, .075)), .02)
        for sx in (-1, 1):
            d = smin(d, ell(p, V3(sx * .12, 3.56, -.33), V3(.10, .055, .05)), .015)
        d = np.minimum(d, self.kragen(p))
        # Zepter in der rechten Hand, über die Schulter gelehnt
        h, k = P['hand_r'], P['hand_r'] + V3(.24, 1.14, .66)
        d = np.minimum(d, kapsel(p, h + V3(-.04, -.20, -.12), k, .028, .022))
        for y, r in ((.0, .05), (.05, .034), (.13, .058), (.21, .03)):
            d = smin(d, ell(p, k + V3(.02, .09, .05) / .09 * y * .8, V3(r, r * .8, r)), .012)
        # Säbel links: Korb vor dem Schlitz, die Scheide kommt unter der Decke wieder hervor
        a, b = V3(-.66, 2.96, -.12), V3(-.83, 1.07, .23)
        d = np.minimum(d, kapsel(p, a, b, .026, .021))
        d = smin(d, kapsel(p, a, a + V3(.015, .15, -.05), .024, .026), .01)
        d = smin(d, kette(kapsel(p, a + V3(0, .15, -.05), a + V3(-.02, .09, -.13), .013), p, [a + V3(-.02, .09, -.13), a + V3(-.01, -.01, -.07)], [.013, .013], .01), .008)
        return d


class Teil:
    """Ausschnitt eines Denkmals als eigenes Netz: Der Reiter braucht feinere Zellen als das Pferd"""

    def __init__(self, fn, lo, hi):
        self.fn, self.lo, self.hi = fn, V3(*lo), V3(*hi)

    def __call__(self, p):
        return self.fn(p)


class Haupt:
    """Kopf des Reiters als eigenes, feiner gerastertes Netz: Gesicht, Haar, Halsansatz"""

    def __init__(self, art, ko, gross=2.6, neig=0.0, gier=0.0):
        self.art, self.ko, self.s, self.neig, self.gier = art, V3(*ko), gross, neig, gier
        self.lo, self.hi = self.ko + V3(-.30, -.50, -.26), self.ko + V3(.30, .26, .34)

    def __call__(self, p):
        h = rot_y(rot_x(p - self.ko, self.neig), self.gier) / self.s
        d = gesicht(h, self.art, 1.3)
        d = smin(d, kapsel(h, V3(0, -.03, .010), V3(0, -.12, .012), .036, .040), .008)
        return d * self.s


# Gelenke aus zwei Fotos (rechte Seite 2020, von links vorn 2023), deren Kameras gemeinsam mit den Sockelmaßen ausgeglichen sind;
# geprüft als Umriss über beiden Fotos
GOLD = dict(
    rk=.53, maehne_lr=(1.15, .10), rh=[.29, .172, .080, .049], keule=True,
    kruppe=(0, 1.42, .25), bauch=(0, 1.49, -.70), brust=(0, 1.90, -1.44),
    hals=[(0, 2.28, -1.36), (.02, 2.75, -1.31), (.07, 3.06, -1.53)], ganasche=(.08, 2.88, -1.60), maul=(.11, 2.55, -1.90), ohr=(.07, 3.37, -1.54),
    vl=[(-.24, 1.78, -1.50), (-.25, 1.85, -2.03), (-.25, 1.37, -1.99), (-.25, 1.19, -1.80)],
    vr=[(.24, 1.72, -1.54), (.25, 1.78, -2.09), (.25, 1.33, -2.15), (.25, 1.16, -1.96)],
    hl=[(-.24, 1.22, .14), (-.30, 1.05, -.20), (-.29, .43, .32), (-.29, .16, -.24), (-.29, .075, -.45)],
    hr=[(.24, 1.22, .10), (.30, 1.07, -.25), (.29, .43, .27), (.29, .16, -.33), (.29, .075, -.54)],
    schweif=[(0, 1.54, .76), (0, 1.51, .97), (0, .95, 1.06), (0, .42, 1.27), (0, .07, 1.84)], voll=.05,
    furchen=[([(.33, 2.34, -1.06), (.45, 1.90, -1.10), (.42, 1.58, -1.30)], .045, .030), ([(.46, 1.86, -.10), (.49, 1.45, -.17), (.40, 1.13, -.42)], .060, .042),
             ([(.34, 1.74, .50), (.45, 1.40, .36), (.40, 1.08, .16)], .060, .016), ([(.20, 2.12, -1.62), (.30, 1.84, -1.62)], .045, .026),
             ([(.12, 2.02, -1.84), (.12, 1.70, -1.82)], .05, .020), ([(.36, .98, -.04), (.36, .66, .16)], .026, .018)],
    profil=dict(
        hals=([(-.965, 2.420), (-.945, 2.625), (-1.015, 2.860), (-1.140, 3.055), (-1.315, 3.170), (-1.490, 3.215)],
              [(-1.836, 1.915), (-1.766, 2.171), (-1.689, 2.427), (-1.612, 2.665), (-1.545, 2.839), (-1.545, 2.980)],
              [.200, .135, .090, .068, .060, .060], [.330, .285, .215, .165, .130, .110], 2.1, (.20, .05)),
        kopf=([(-1.595, 3.262), (-1.747, 3.164), (-1.804, 3.056), (-1.854, 2.936), (-1.893, 2.819), (-1.924, 2.690), (-1.944, 2.591), (-1.925, 2.530)],
              [(-1.410, 3.130), (-1.440, 2.945), (-1.515, 2.800), (-1.622, 2.728), (-1.674, 2.650), (-1.713, 2.550), (-1.745, 2.492), (-1.795, 2.470)],
              [.075, .108, .114, .080, .064, .062, .056, .042], [.085, .100, .092, .062, .050, .048, .044, .038], 2.4, (.05, .035))),
    decke=(0, 2.0, -.62), neigung=.35, fell=1.80, saum=[(-1.20, 1.58), (-.88, 1.71), (-.41, 1.755), (.02, 1.815), (.28, 1.915), (.42, 2.12)],
    reiter=dict(art='imperator', peruecke=True, huefte=(0, 2.12, -.50), brust=(0, 2.90, -.41), nacken=(-.05, 3.28, -.33), kopf=(-.09, 3.58, -.32),
                ell_l=(-.66, 2.72, -.30), hand_l=(-.20, 2.52, -.72), ell_r=(.55, 2.67, -.29), hand_r=(.44, 2.27, -.62),
                knie=(.50, 1.74, -1.09), ferse=(.54, 1.15, -1.45), spitze=(.58, 1.12, -1.80),
                knie_l=(-.50, 1.78, -.98), ferse_l=(-.54, 1.09, -1.06), spitze_l=(-.58, 1.04, -1.42)))

# nach dem Seitenfoto der linken Seite, 140 Bildpunkte je Meter; das Pferd ist um 1,35 größer als das des Goldenen Reiters
JOHANN = dict(
    mass=1.35, rk=.43, maehne_lr=(1.25, .25),
    kruppe=(0, 2.03, .96), bauch=(0, 2.05, -.14), brust=(0, 2.09, -1.25),
    hals=[(0, 2.44, -1.32), (0, 3.12, -1.50), (0, 3.38, -2.03)], ganasche=(0, 3.14, -2.02), maul=(0, 2.71, -2.30), ohr=(0, 3.87, -2.18),
    vl=[(-.32, 1.73, -1.21), (-.30, .93, -1.00), (-.30, .23, -.87), (-.30, .07, -.91)],
    vr=[(.32, 1.48, -1.36), (.32, 1.05, -2.25), (.31, .44, -2.30), (.31, .17, -2.33)],
    hl=[(-.32, 2.01, .82), (-.38, 1.41, .79), (-.36, .93, 1.13), (-.36, .39, .47), (-.36, .12, .37)],
    hr=[(.32, 1.94, 1.14), (.38, 1.30, 1.20), (.36, .76, 1.71), (.36, .17, 1.79), (.36, .07, 1.77)],
    schweif=[(0, 2.44, 1.48), (0, 2.27, 1.90), (0, 1.78, 2.20), (0, 1.16, 2.42), (0, .73, 2.64)],
    reiter=dict(art='koenig', huefte=(0, 2.51, 0), brust=(0, 3.44, 0), nacken=(0, 3.84, -.05), kopf=(0, 4.03, -.17),
                ell_l=(-.63, 3.17, -.20), hand_l=(-.16, 3.00, -.76), ell_r=(.63, 3.15, -.26), hand_r=(.30, 2.95, -.74),
                knie=(.585, 2.24, -.58), ferse=(.69, 1.55, -.29), spitze=(.75, 1.61, -.84)))

FIG = {'gold': Ross(GOLD, (-.92, -.01, -2.55), (.92, 3.60, 2.05)), 'johann': Ross(JOHANN, (-1.0, -.01, -2.65), (1.0, 4.40, 3.0))}

KOPF = {'gold': Haupt('august', GOLD['reiter']['kopf'], neig=-.17, gier=-.42), 'johann': Haupt('johann', JOHANN['reiter']['kopf'], 3.15)}
# Netze je Denkmal: (Funktion, Zelle in Metern, Dreiecke nach dem Ausdünnen)
NETZE = {'gold': [(Teil(FIG['gold'].tier, (-.80, -.01, -2.55), (.80, 3.50, 2.05)), .0115, 56000),
                  (Teil(FIG['gold'].reiter, (-.92, .84, -2.05), (.92, 3.45, .45)), .0095, 46000),
                  (KOPF['gold'], .0062, 16000)],
         'johann': [(Teil(FIG['johann'].tier, (-1.0, -.01, -2.65), (1.0, 4.0, 3.0)), .0155, 40000),
                    (Teil(FIG['johann'].reiter, (-1.02, .98, -1.12), (1.02, 4.32, 1.02)), .0115, 52000),
                    (KOPF['johann'], .0072, 14000)]}


def rolle(g, w, s0, s1, d, y, r, mat, **k):
    """liegende Volutenrolle: Walze quer zur Wand mit Schneckenscheiben an beiden Enden, vorn eine Perlenreihe"""
    n = 9 if lmlib.GROB else 21
    a = np.linspace(-2.2, 2.6, n)
    # Mantel mit umlaufenden Wülsten zu beiden Seiten der Perlenrinne
    m, h = (s0 + s1) / 2, (s1 - s0) / 2
    q = [(-h, 0), (h, 0)]
    if not lmlib.GROB:
        t = [(0, -.012), (.045, -.012), (.055, .012), (.085, .020), (.115, .012), (.125, -.010), (.140, -.010), (.150, .008), (.185, .016), (.220, .008), (.230, -.010), (h - .09, -.010), (h - .08, .012), (h - .03, .018), (h, .0)]
        q = [(-u, v) for u, v in t[:0:-1]] + t
    SU, RU = np.array([u for u, v in q]), r + np.array([v for u, v in q])
    for (u0, r0), (u1, r1) in zip(zip(SU, RU), zip(SU[1:], RU[1:])):
        nn = np.array([r0 - r1, u1 - u0]) / math.hypot(r1 - r0, u1 - u0)
        S = np.repeat(m + np.array([[u0, u1]]), n, 0)
        R = np.repeat(np.array([[r0, r1]]), n, 0)
        A_ = a[:, None].repeat(2, 1)
        N = np.stack([np.full(S.shape, nn[0]), np.sin(A_) * nn[1], np.cos(A_) * nn[1]], -1)
        V, N = w.map(S, y + R * np.sin(A_), d + R * np.cos(A_), N)
        g.grid(mat, V, N, np.stack([S, A_ * r], -1), **k)
    if lmlib.GROB:
        prof = [(1, 0), (0, 0)]
    else:
        prof = [(1, 0), (1, .035), (.86, .045), (.80, .010), (.60, .008), (.56, .050), (.46, .060), (.40, .020), (.34, .020), (.32, .075), (.24, .095), (0, .10)]
    b = np.linspace(0, 2 * math.pi, 9 if lmlib.GROB else 25)
    for s, e in ((s0, -1), (s1, 1)):
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
            R, H = np.array([r0, r1]) * r, np.array([h0, h1])
            q = np.array([H[1] - H[0], R[0] - R[1]])        # Normale im Schnitt: (radial, achsial)
            q = q / max(np.linalg.norm(q), 1e-9)
            B, RR = np.meshgrid(b, R, indexing='ij')
            HH = np.repeat(H[None], len(b), 0)
            N = np.stack([np.full(B.shape, e * q[1]), np.sin(B) * q[0], np.cos(B) * q[0]], -1)
            V, N = w.map(s + e * HH, y + RR * np.sin(B), d + RR * np.cos(B), N)
            g.grid(mat, V, N, np.stack([B * r, RR], -1), **k)
    if not lmlib.GROB:
        m = (s0 + s1) / 2
        for i, c in enumerate(np.linspace(-.9, 1.25, 8)):
            x, z = w.xz(m, d + (r + .012) * math.cos(c))
            f = .8 + .4 * math.sin(math.pi * (i + .5) / 8)
            g.lathe(mat, (x, z), [(0, y + (r + .012) * math.sin(c) - .040 * f), (.038 * f, y + (r + .012) * math.sin(c)), (0, y + (r + .012) * math.sin(c) + .040 * f)], 7, **k)


class Blattwerk:
    """Akanthus der Konsolen als geformter Körper: x entlang der Wand, y über der Platte, z aus der Wand heraus. Hinten ein hohes
    Mittelblatt, davor nach außen gefächert immer kürzere Paare, jedes Blatt mit eingerollten Fingern und überhängender Spitze"""

    lo, hi = V3(-.46, -.03, -.22), V3(.46, .82, .42)
    # Fuß x, Neigung nach außen, Höhe, Breite, Ausladung der Spitze, Fuß z
    BLATT = ((0, 0, .78, .25, .17, .0), (.095, .13, .66, .23, .17, .02), (.165, .30, .50, .21, .16, .035), (.215, .52, .33, .18, .13, .05), (.07, .04, .37, .19, .14, .085))

    def __call__(self, p):
        q = p.copy()
        q[:, 0] = np.abs(q[:, 0])
        d = ell(q, V3(0, .02, -.02), V3(.30, .05, .10))
        for u, nei, h, wd, bo, d0 in self.BLATT:
            hoch = V3(nei, 1.0, -.22)
            hoch = hoch / np.linalg.norm(hoch)
            quer = np.cross(hoch, V3(0, 0, 1.0))
            quer = quer / np.linalg.norm(quer)
            o = V3(u, 0, d0)
            R = lambda t: o + hoch * (h * (t - .9 * max(0, t - .86))) + V3(0, 0, bo * (.08 + .92 * t ** 2.4))
            T = [0, .25, .5, .72, .88, 1.0, 1.08]
            P = [R(t) for t in T[:-1]] + [R(1.0) + V3(0, -.050, .012)]
            e = kette(kapsel(q, P[0], P[1], .034, .030), q, P[1:], [.030, .027, .026, .027, .022, .012], .01)
            # dünne Blattfläche hinter den Fingern, damit das Laub geschlossen wirkt
            v = q - o
            hd, qd = np.clip(v @ hoch / h, 0, 1), np.abs(v @ quer)
            fl = v[:, 2] - (hoch[2] * hd * h + bo * (.08 + .92 * hd ** 2.4))
            e = smin(e, np.maximum(np.maximum(qd - wd * .34 * np.sin(np.clip(hd * 1.15 + .25, 0, 1) * math.pi) ** .6, np.abs(fl) - .007), np.abs(v @ hoch - .4 * h) - .42 * h) * .8, .014)
            for i, t in enumerate((.08, .24, .40, .56, .72)):
                L = wd * (.50, .62, .62, .52, .38)[i]
                for s in (-1, 1):
                    a = R(t)
                    ri = hoch * .78 + quer * s * .63
                    m1, m2 = a + ri * L * .45 + V3(0, 0, L * .08), a + ri * L * .86 + V3(0, 0, L * .26)
                    m3 = m2 + quer * s * L * .16 - hoch * L * .10 + V3(0, 0, L * .10)
                    e = smin(e, kette(kapsel(q, a, m1, .017, .023), q, [m1, m2, m3], [.023, .021, .011], .008), .012)
            d = smin(d, e, .008)
        return d


BLATTNETZ = {}


def blattwerk(g, w, s, y, d, mat, **k):
    if lmlib.GROB:
        return
    if not BLATTNETZ:
        from stufen import ausduennen
        fn = Blattwerk()
        V, N, F = netz(fn, .0085)
        V, F = ausduennen(V, F, 7000)
        BLATTNETZ['a'] = (V, figuren.normalen(fn, V), F)
    V, N, F = BLATTNETZ['a']
    Q, M = w.map(s + V[:, 0], y + V[:, 1], d + V[:, 2], N)
    k_ = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]])
    um = (k_ * M[F].sum(1)).sum() < 0
    g.add(mat, Q, M, np.zeros((len(Q), 2)), F[:, ::-1] if um else F, **k)


def konsole(g, w, s, br, mat, **k):
    """Volutenkonsole an den Langseiten: Löwenkopf, geschuppter Schaft zwischen Randstegen, Akanthus auf einer Platte, unten die
    große Rolle auf einer Reihe von Knospen. Breiten und Höhen aus beiden ausgeglichenen Aufnahmen"""
    P = [(.30, 4.02), (.33, 3.86), (.31, 3.66), (.24, 3.46), (.17, 3.20), (.145, 2.92), (.155, 2.64), (.20, 2.40), (.28, 2.20), (.33, 2.08)]
    b2 = .25
    a, b = s - b2, s + b2
    D, Y = np.array([p[0] for p in P]), np.array([p[1] for p in P])
    T = np.stack([np.gradient(D), np.gradient(Y)], 1)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N0 = np.stack([0 * D, T[:, 0], -T[:, 1]], 1)[:, None].repeat(2, 1)

    def band(u0, u1, dd):
        SS = np.repeat(np.array([[u0, u1]]), len(P), 0)
        V, N = w.map(SS, np.repeat(Y[:, None], 2, 1), np.repeat(D[:, None] + dd, 2, 1), N0)
        g.grid(mat, V, N, np.stack([SS, np.repeat(Y[:, None], 2, 1)], -1), **k)
    x0, z0 = w.xz(0, 0)
    x1, z1 = w.xz(1, 0)
    rs, st = .035, .085                                     # Randstege stehen vor, dazwischen liegt das Schuppenfeld vertieft
    band(a, b, 0) if lmlib.GROB else (band(a + st, b - st, 0), band(a, a + st, rs), band(b - st, b, rs))
    for e, q in ((a, -1), (b, 1)):
        R = [(0, Y[0])] + [(d + (0 if lmlib.GROB else rs), y) for d, y in P] + [(.20, 1.62), (0, 1.62)]
        g.poly(mat, [(w.xz(e, d)[0], y, w.xz(e, d)[1]) for d, y in R], n=(q * (x1 - x0), 0, q * (z1 - z0)), **k)
        if not lmlib.GROB:
            # Innenkante des Stegs zum Schuppenfeld
            for (d0, y0), (d1, y1) in zip(P, P[1:]):
                e1 = e - q * st
                g.poly(mat, [(w.xz(e1, d)[0], y, w.xz(e1, d)[1]) for d, y in ((d0, y0), (d0 + rs, y0), (d1 + rs, y1), (d1, y1))], n=(-q * (x1 - x0), 0, -q * (z1 - z0)), **k)
            # der Steg endet oben neben dem Löwenkopf in einer kleinen Schnecke
            c = np.linspace(1.2, -4.6, 12)
            sch = [(w.xz(e + q * .012, .17 + .10 * (1 - i / 14) * math.cos(t))[0], 3.90 + .10 * (1 - i / 14) * math.sin(t), w.xz(e + q * .012, .17 + .10 * (1 - i / 14) * math.cos(t))[1]) for i, t in enumerate(c)]
            g.tube(mat, sch, .020, 5, **k)
    rolle(g, w, s - .37, s + .37, .27, 1.88, .25, mat, **k)
    if lmlib.GROB:
        return
    dd = np.array(w.xz(0, 1)) - np.array(w.xz(0, 0))
    aus = np.array([dd[0], 0, dd[1]])
    ls = np.array(w.xz(1, 0)) - np.array(w.xz(0, 0))
    seit = np.array([ls[0], 0, ls[1]])
    tief = lambda y: float(np.interp(y, Y[::-1], D[::-1]))
    # Schuppen: Reihen um eine halbe Breite versetzt, jede liegt über der nächsten
    for j in range(13):
        y = 3.46 - .064 * j
        for i in range(4 - (j % 2)):
            u = s + (i - (1.5 if j % 2 == 0 else 1.0)) * .080
            x, z = w.xz(u, tief(y) + .003)
            g.leaf((x, y, z), aus, np.array([0, -1.0, 0]), .098, .090, .024, mat, nu=4, nv=4, lobes=False, **k)
    # Platte über der Rolle, darauf das Blattwerk
    g.box(w, s - .34, s + .34, 2.12, 2.22, .02, .35, mat, c=.012, faces='flrtb', **k)
    blattwerk(g, w, s, 2.21, .22, mat, **k)
    # Knospenreihe unter der Rolle
    for i in range(6):
        x, z = w.xz(s + (i - 2.5) * .105, .37)
        g.lathe(mat, (x, z), [(0, 1.590), (.040, 1.605), (.054, 1.640), (.046, 1.680), (0, 1.705)], 8, **k)
    x, z = w.xz(s, .27)
    g.fig('maske', x, 3.44, z, w.yaw(s), .60, mat)


def kartusche(g, w, m, y, mat, **k):
    """Inschrifttafel mit aufgerollten Ohren, Umriss nach dem Foto der Inschrift (636 Bildpunkte je Meter)"""
    H = [(0, .74), (.24, .73), (.43, .64), (.65, .555), (.69, .50), (.76, .465), (.87, .47), (.895, .16), (.92, -.146), (.77, -.185), (.75, -.30), (.66, -.45), (.51, -.555), (.30, -.68), (.14, -.735), (0, -.75)]
    U = [(m + u, y + v) for u, v in H] + [(m - u, y + v) for u, v in H[-2:0:-1]]
    # Umriss im Uhrzeigersinn, sonst zeigen die Kanten nach innen
    g.sweep(mat, U, [(.0, 0), (.0, .10), (-.012, .115), (-.035, .100)], w=w, plane='v', closed=True, **k)
    P = np.array(U)
    V, N = w.map(P[:, 0], P[:, 1], np.full(len(P), .100), np.repeat([[0, 0, 1.0]], len(P), 0))
    g.poly(mat, V, n=N[0], **k)
    for q in (-1, 1):
        g.scheibe(w, m + q * .165, y + .665, [(.082, 0), (.082, .17), (.060, .185), (.045, .15), (.030, .19), (0, .20)], 14, mat, **k)
        g.scheibe(w, m + q * .165, y - .555, [(.060, 0), (.060, .16), (.042, .17), (.030, .14), (0, .165)], 12, mat, **k)
        # Ohren: stehende Röllchen
        g.scheibe(w, m + q * .800, y + .500, [(.066, 0), (.066, .15), (.046, .16), (.034, .13), (0, .15)], 12, mat, **k)
        g.box(w, m + q * .20 - .03, m + q * .20 + .03, y + .60, y + .73, 0, .15, mat, faces='flrtb', c=.02, **k)
    g.box(w, m - .11, m + .11, y + .60, y + .75, 0, .15, mat, faces='flrtb', c=.05, **k)
    g.box(w, m - .11, m + .11, y - .62, y - .51, 0, .14, mat, faces='flrtb', c=.05, **k)


def punkt(w, s, y, d):
    x, z = w.xz(s, d)
    return (x, y, z)


def krone(g, w, s, y, d, r, mat, **k):
    """Königskrone als Hochrelief: Reif, Laubzinken, Bügel, Reichsapfel"""
    bog = np.linspace(-1.35, 1.35, 9)
    for yy, rr, st in ((y, r, .030), (y + .12, r * 1.02, .024)):
        g.tube(mat, [punkt(w, s + rr * math.sin(a), yy, d + rr * .55 * math.cos(a)) for a in bog], st, 5, **k)
    g.tube(mat, [punkt(w, s + r * .97 * math.sin(a), y + .06, d + r * .53 * math.cos(a)) for a in bog], .042, 5, **k)
    for a in (-1.25, -.65, 0, .65, 1.25):
        o = punkt(w, s + r * 1.02 * math.sin(a), y + .12, d + r * .56 * math.cos(a))
        nn = np.array(w.xz(s, 1.0)) - np.array(w.xz(s, 0.0))
        g.leaf(o, np.array([nn[0], 0, nn[1]]), np.array([0, 1.0, 0]), .17, .15, .03, mat, rueck=True, **k)
        t = np.linspace(0, 1, 7)
        g.tube(mat, [punkt(w, s + r * math.sin(a) * (1.02 + .22 * math.sin(math.pi * q * .8)) * (1 - q ** 2.2), y + .14 + .30 * math.sin(math.pi / 2 * q) , d + (r * .56 * math.cos(a)) * (1 - q ** 2.2) + .04 * q) for q in t], .020, 5, **k)
    x, z = w.xz(s, d + .04)
    g.lathe(mat, (x, z), [(0, y + .42), (.045, y + .455), (.045, y + .485), (0, y + .52)], 8, **k)
    g.box(w, s - .012, s + .012, y + .50, y + .62, d + .02, d + .05, mat, faces='flrt', **k)
    g.box(w, s - .040, s + .040, y + .555, y + .580, d + .02, d + .05, mat, faces='flrtb', **k)


def lorbeer(g, w, s, y, d, q, mat, **k):
    """Lorbeerzweig neben dem Schild, q = Seite"""
    t = np.linspace(0, 1, 9)
    X = lambda f: s + q * (.04 + .66 * math.sin(f * 1.75))
    Y = lambda f: y + 1.20 * f ** .9
    g.tube(mat, [punkt(w, X(f), Y(f), d + .03) for f in t], [.026 * (1 - .6 * f) for f in t], 5, **k)
    nn = np.array(w.xz(s, 1.0)) - np.array(w.xz(s, 0.0))
    ls = np.array(w.xz(s + 1, 0.0)) - np.array(w.xz(s, 0.0))
    aus = np.array([nn[0], 0, nn[1]])
    for i in range(20):
        f = .10 + .90 * i / 19
        tx, ty = X(f + .02) - X(f - .02), Y(f + .02) - Y(f - .02)
        a = math.atan2(ty, tx) + (.75 if i % 2 else -.75) * (1 - .35 * f)
        auf = np.array([ls[0] * math.cos(a), math.sin(a), ls[1] * math.cos(a)])
        g.leaf(punkt(w, X(f), Y(f), d + .035 + .012 * (i % 3)), aus, auf, .23 - .05 * f, .085, .045, mat, nu=4, nv=5, lobes=False, rueck=True, **k)


def monogramm(g, w, s, y, d):
    """verschlungenes AR in Gold, nach dem Foto der Initialen"""
    k = dict(age=0, ash=0)
    zug = [
        [(.05, .33), (-.02, .20), (-.08, .02), (-.15, -.14), (-.24, -.22), (-.31, -.16), (-.28, -.08), (-.22, -.10)],      # A links
        [(.05, .33), (.08, .16), (.12, -.04), (.17, -.22), (.25, -.33), (.33, -.28), (.31, -.20)],                        # A rechts
        [(-.27, .04), (-.18, .10), (-.05, .04), (.08, .00), (.22, .05), (.29, .00), (.25, -.06)],                         # Querstrich
        [(-.27, .24), (-.21, .33), (-.08, .36), (.06, .33), (.18, .37), (.28, .31), (.27, .23), (.20, .24)],               # Kopfschwung
        [(-.04, .27), (-.05, .08), (-.04, -.12), (-.07, -.27), (-.16, -.33), (-.21, -.27)],                               # R Stamm
        [(-.05, .25), (.08, .27), (.17, .19), (.14, .08), (.03, .04), (-.04, .05)],                                       # R Bogen
        [(.02, .04), (.09, -.08), (.13, -.20), (.09, -.34), (.17, -.42), (.24, -.38)],                                    # R Bein
        [(-.27, .24), (-.33, .19), (-.29, .13), (-.24, .17)], [(-.30, -.02), (-.34, -.08), (-.29, -.12)]]
    for i, z in enumerate(zug):
        P = np.array(z)
        t, u = np.arange(len(P)), np.linspace(0, len(P) - 1, 4 * len(P))
        # weiche Kurve durch die Punkte (Catmull-Rom)
        Q = np.vstack([P[:1], P, P[-1:]])
        K = []
        for v in u:
            j = min(int(v), len(P) - 2)
            f = v - j
            a, b, c, e = Q[j], Q[j + 1], Q[j + 2], Q[j + 3]
            K.append(.5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - e) * f * f + (3 * b - a - 3 * c + e) * f ** 3))
        n = len(K)
        r = [.009 + .013 * math.sin(math.pi * (j + .5) / n) for j in range(n)]
        g.tube('Blattgold', [punkt(w, s + p[0], y + p[1], d + .012 * (i % 3)) for p in K], r, 6, **k)
        for e in (K[0], K[-1]):
            g.scheibe(w, s + e[0], y + e[1], [(.022, d - .02), (.020, d + .02), (0, d + .03)], 8, 'Blattgold', **k)


def quaste(g, w, s, y, d, mat, **k):
    x, z = w.xz(s, d)
    g.lathe(mat, (x, z), [(0, y - .12), (.060, y - .12), (.066, y - .10), (.050, y + .07), (.060, y + .10), (.040, y + .13), (.055, y + .17), (.022, y + .20), (.018, y + .26), (0, y + .27)], 10, **k)


def sockel_gold():
    """Postament von Constantin Lipsius 1884, nach Fotos beider Lang- und Schmalseiten: Stufen mit breiten Schrägen, Unterbau mit
    Blöcken unter den Konsolen, an den Langseiten Volutenkonsolen und Inschriften, vorn das Wappen unter dem Mantel, hinten das
    goldene Monogramm zwischen Lorbeerzweigen, darüber Gesims und zurückgesetzte Platte. Grundmaße aus zwei gemeinsam ausgeglichenen
    Aufnahmen (schräg von beiden Langseiten, Restfehler 2 Bildpunkte)"""
    g = Geo()
    M = 'SteinReiter'
    st = lambda a, b: [(-a, b), (a, b), (a, -b), (-a, -b)]
    k = dict(age=.62, ash=0)
    hell = dict(age=.40, ash=0)
    for i in range(3):
        t = .42 * (2 - i)
        a, b, y, c = 3.40 + t, 4.31 + t, .16 * i, .90 + .586 * t
        R = [(-a + c, b), (a - c, b), (a, b - c), (a, -b + c), (a - c, -b), (-a + c, -b), (-a, -b + c), (-a, b - c)]
        # Die Tritte tragen Fugen: Blockstufen von gut anderthalb Metern Länge
        g.sweep(M, R, [(0, y - .9 if i == 0 else y - .02), (0, y + .125), (-.012, y + .150), (-.035, y + .16)], closed=True, age=.42, ash=1)
        g.sweep(M, R, [(-.035, y + .16), (-.62, y + .16)], closed=True, age=.36, ash=1)
        g.kol(R, y - (.9 if i == 0 else .02), y + .16)
    y0 = .48
    g.poly(M, [(x, y0 - .002, z) for x, z in st(2.82, 3.73)], n=(0, 1, 0), age=.40, ash=1)
    # Unterbau: Kern und vier Blöcke unter den Konsolen, an den Stirnseiten bündig
    A, B = 1.03, 2.27
    KZ, KB = 1.865, .54                                    # Achse der Konsolen von der Mitte, Breite
    kern = st(1.27, 2.315)
    pr = lambda o: [(o, y0), (o, y0 + .95), (o - .015, y0 + .975), (o - .05, y0 + 1.02), (o - .08, y0 + 1.08), (o - .08, y0 + 1.13)]
    g.sweep(M, kern, pr(0), closed=True, age=.60, ash=0)
    g.poly(M, [(x, y0 + 1.13, z) for x, z in st(1.19, 2.235)], n=(0, 1, 0), **k)
    for sx in (-1, 1):
        for sz in (-1, 1):
            q = [(sx * 1.0, sz * 1.41), (sx * 1.63, sz * 1.41), (sx * 1.63, sz * 2.32), (sx * 1.0, sz * 2.32)]
            q = q if sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(q, q[1:] + q[:1])) < 0 else q[::-1]
            g.sweep(M, q, pr(0), closed=True, age=.62, ash=0)
            g.poly(M, [(sx * x, y0 + 1.13, sz * z) for x, z in ((1.0, 1.49), (1.55, 1.49), (1.55, 2.24), (1.0, 2.24))], n=(0, 1, 0), **k)
        # an den Stirnseiten springt der Unterbau in der Mitte vor, unter Wappen und Monogramm
        q = [(-.72, sx * 2.0), (.72, sx * 2.0), (.72, sx * 2.43), (-.72, sx * 2.43)]
        q = q if sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(q, q[1:] + q[:1])) < 0 else q[::-1]
        g.sweep(M, q, pr(0), closed=True, age=.60, ash=0)
        g.poly(M, [(x, y0 + 1.13, sx * z) for x, z in ((-.64, 2.08), (.64, 2.08), (.64, 2.35), (-.64, 2.35))], n=(0, 1, 0), **k)
    g.kol(st(1.63, 2.32), y0 - .1, y0 + 1.1)
    # Wandkörper
    g.sweep(M, st(A, B), [(.05, y0 + 1.08), (.05, y0 + 1.16), (.0, y0 + 1.22), (0, 4.05)], closed=True, age=.46, ash=0)
    g.kol(st(A + .1, B), 1.5, 4.97)
    texte = []
    for w in seiten(st(A, B)):
        m, lang = w.L / 2, w.L > 3.5
        nz = (np.array(w.xz(m, 1)) - np.array(w.xz(m, 0)))
        if lang:
            for e in (-1, 1):
                konsole(g, w, m + e * KZ, KB, M, **k)
            # Rücklage hinter der Tafel: schlichter Rahmen zwischen den Konsolen
            # unten sitzen in den Ecken Viertelscheiben, die Rahmenleiste läuft im Bogen um sie herum
            f, u, v, rr = 1.37, 1.72, 3.66, .40
            bo = np.linspace(0, math.pi / 2, 7)
            R = [(m - f, u + rr)] + [(m - f, v), (m + f, v), (m + f, u + rr)] + [(m + f - rr * math.sin(t), u + rr * math.cos(t)) for t in bo[1:]] + [(m - f + rr * math.cos(t), u + rr * math.sin(t)) for t in bo[:-1]]
            g.sweep(M, R, [(.06, 0), (.06, .035), (.0, .045), (-.02, .0)], w=w, plane='v', closed=True, **hell)
            g.sweep(M, [(m - f - .10, v + .13), (m + f + .10, v + .13)], [(0, -.04), (.05, -.03), (.07, .02), (0, .05)], w=w, caps=True, **k)
            if not lmlib.GROB:
                for e in (-1, 1):
                    g.scheibe(w, m + e * (f + .02), u, [(rr - .05, 0), (rr - .05, .05), (rr - .09, .065), (rr - .11, .04), (.09, .04), (.07, .07), (0, .075)], 24, M, **k)
            kartusche(g, w, m, 2.82, M, age=.55, ash=0)
            recht = nz[0] > 0
            Z = ([('FRID. AVGVSTVS I.', .404, .140, 1.21), ('DVX SAXONIAE  S.R.I. PRINCEPS', .215, .088, 1.525), ('ELECTOR ARCHIMARESCHALCVS', .090, .088, 1.54),
                  ('IDEMQVE REX POLONIAE', -.044, .088, 1.167), ('AVGVSTVS II.', -.237, .134, .813)] if recht else
                 [('FRID. AVGVSTI II', .390, .140, 1.17), ('DVCIS SAXON. S.R.I. ELECTORIS', .185, .088, 1.45), ('NEC NON REGIS POLONIAE CVRA', .060, .088, 1.42),
                  ('PATRI ET ANTECESSORI', -.075, .088, 1.08), ('POSITVM.', -.210, .080, .41), ('A.D. MDCCXXXVI.', -.380, .112, .95)])
            texte += [(t, w, m, 2.82 + v - h / 2, .104, h, 'Blattgold', None, b * 1.09) for t, v, h, b in Z]
            continue
        # Schmalseiten: Rahmen mit Zahnleiste, darin das Hochrelief
        f, u0, u1 = .86, 1.90, 3.84
        ecke = [(m - f, u0), (m - f, u1), (m + f, u1), (m + f, u0)]
        g.sweep(M, ecke, [(.13, 0), (.13, .05), (.10, .06), (.0, .035), (-.03, .0)], w=w, plane='v', closed=True, **hell)
        if not lmlib.GROB:
            for a, b in ((u0, u1),):
                for i in range(18):
                    y = a + .06 + (b - a - .12) * i / 17
                    for e in (-1, 1):
                        g.box(w, m + e * (f + .05) - .035, m + e * (f + .05) + .035, y - .028, y + .028, .04, .068, M, faces='flrtb', **hell)
            for i in range(16):
                s = m - f + .06 + (2 * f - .12) * i / 15
                for y in (u0 - .05, u1 + .05):
                    g.box(w, s - .028, s + .028, y - .035, y + .035, .04, .068, M, faces='flrtb', **hell)
        if nz[1] < 0:
            # vorn: Wappen unter der Krone, der Mantel fällt in Falten herab, drei Quasten
            x, z = w.xz(m, .02)
            g.fig('wappen', x, 2.12, z, w.yaw(m), 1.50, M)
            for e in (-1, 1):
                for j, (o, u, r) in enumerate(((.40, .0, .075), (.52, .06, .065), (.63, .14, .055))):
                    t = np.linspace(0, 1, 9)
                    g.tube(M, [punkt(w, m + e * (.14 + (o - .14) * math.sin(q * 1.9)), 3.52 - (1.36 - u) * q ** 1.15, .03 + .05 * math.sin(math.pi * q)) for q in t], [r * (.45 + .75 * q) for q in t], 7, **k)
                quaste(g, w, m + e * .70, 2.72, .09, M, **k)
            quaste(g, w, m, 2.02, .09, M, **k)
        else:
            # hinten: Schild mit goldenem Monogramm, Krone, Lorbeer
            sch = [(.0, .52), (.22, .50), (.33, .54), (.36, .42), (.33, .20), (.36, -.05), (.30, -.32), (.16, -.50), (0, -.58)]
            U = [(m + a, 2.80 + b) for a, b in sch] + [(m - a, 2.80 + b) for a, b in sch[-2:0:-1]]
            g.sweep(M, U, [(0, 0), (0, .07), (-.03, .09), (-.05, .06)], w=w, plane='v', closed=True, **k)
            Q = np.array(U)
            V, N = w.map(Q[:, 0], Q[:, 1], np.full(len(Q), .06), np.repeat([[0, 0, 1.0]], len(Q), 0))
            g.poly(M, V, n=N[0], age=.50, ash=0)
            krone(g, w, m, 3.36, .03, .20, M, **k)
            for e in (-1, 1):
                lorbeer(g, w, m, 2.10, .02, e, M, **k)
                g.tube(M, [punkt(w, m + e * (.02 + .10 * q), 2.14 - .20 * q + .03 * math.sin(q * 9), .05) for q in np.linspace(0, 1, 6)], .030, 5, **k)
            monogramm(g, w, m, 2.80, .085)
    # Gesims, über den Konsolen verkröpft, darüber die zurückgesetzte Platte
    ring = []
    for w in seiten(st(A, B)):
        ring += kropf(w, [(w.L / 2 - KZ, KB + .07, .16), (w.L / 2 + KZ, KB + .07, .16)]) if w.L > 3.5 else [w.xz(0, 0), w.xz(w.L, 0)]
    r2 = []
    for p in ring:
        if not r2 or math.hypot(p[0] - r2[-1][0], p[1] - r2[-1][1]) > 1e-4:
            r2.append(p)
    g.sweep(M, r2, [(.03, 3.96), (.03, 4.10), (.07, 4.14), (.07, 4.20), (.15, 4.27), (.15, 4.31), (.25, 4.38), (.30, 4.42), (.30, 4.50), (.26, 4.53), (-.30, 4.57)], closed=True, **k)
    # Unterseite der Verkröpfungen über den Konsolen, von unten zu sehen
    for w in seiten(st(A, B)):
        for s in ((w.L / 2 - KZ, w.L / 2 + KZ) if w.L > 3.5 else ()):
            g.poly(M, [(x, 3.96, z) for x, z in (w.xz(s - KB / 2 - .06, -.03), w.xz(s + KB / 2 + .06, -.03), w.xz(s + KB / 2 + .06, .19), w.xz(s - KB / 2 - .06, .19))], n=(0, -1, 0), age=.7, ash=0)
    g.sweep(M, st(1.13, 2.29), [(0, 4.52), (0, 4.935), (-.015, 4.96), (-.04, 4.975), (-1.1, 4.975)], closed=True, age=.66, ash=0)
    g.poly(M, [(x, 4.974, z) for x, z in st(A, B - .03)], n=(0, 1, 0), age=.6, ash=0)
    standbild(g, 'gold', (0, 4.97, .28), 'Blattgold', .30)
    schrift(g, texte)
    return g


def stadion(r, l, n=16):
    """langgestreckter Rundsockel: zwei Halbkreise, Laufrichtung wie Wand"""
    a = np.linspace(math.pi, 0, n + 1)
    v = [(r * math.cos(t), l + r * math.sin(t)) for t in a]
    return v + [(-x, -z) for x, z in v]


def stufenring(o, bauch):
    """Grundriss einer Stufe: vorspringende Eckblöcke, dazwischen nach kleinem Rücksprung ein flacher Bogen"""
    a, b, c, r = 2.38 + o, 2.90 + o, 1.22 + .55 * o, .12
    def seite(l, f):                                       # von +l nach -l an der Front f
        t = np.linspace(-1, 1, 15)
        x, s = l - c, (bauch + r)
        return [(l, f), (l - c, f)] + [(-q * x, f - r + s * (1 - q * q)) for q in t] + [(c - l, f)]
    oben = [(x, z) for x, z in seite(a, b)][::-1]
    rechts = [(z, -x) for x, z in seite(b, a)][::-1]
    P = [(-a, b)] + oben[:-1] + [(a, b)]
    P += rechts[:-1] + [(a, -b)]
    P += [(-x, -z) for x, z in P]
    out = []
    for q in P:
        if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > 1e-4:
            out.append(q)
    return out[:-1] if math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < 1e-4 else out


def mittelbau(o=0.0):
    """Wand zwischen den Eckpfeilern: an den Langseiten nach innen gebogen, an den Stirnseiten ein runder Vorbau zwischen ebenen Rücklagen"""
    x1, x0, z1, zv, h = 1.86 + o, 1.58 + o, 2.36 + o, 2.72 + o, .86 + o * .6
    t = np.linspace(-1, 1, 13)
    lang = [(x0 + (x1 - x0) * q * q, -q * 1.70) for q in t]
    stirn = [(x1, 2.0), (1.28, z1)] + [(-q * h, z1 + (zv - z1) * math.sqrt(max(0, 1 - q * q)) ** 1.2) for q in np.sin(t * math.pi / 2)] + [(-1.28, z1), (-x1, 2.0)]
    P = [(x, z) for x, z in stirn[::-1]] + lang
    return P + [(-x, -z) for x, z in P]


def granitblock(g, R, k):
    g.sweep('Granit', R, [(0, 1.70), (0, 2.27), (-.018, 2.285), (-.022, 2.31), (-.035, 2.36), (-.085, 2.45), (-.105, 2.52), (-.105, 2.545), (-.080, 2.555), (-.080, 2.62)], closed=True, **k)
    g.poly('Granit', [(x * .97, 2.619, z * .97) if max(abs(x), abs(z)) > 0 else (x, 2.619, z) for x, z in R], n=(0, 1, 0), **k)


def girlande(g, w, s0, s1, y, tief, d, k):
    """Fruchtgirlande zwischen zwei Schleifen"""
    t = np.linspace(0, 1, 15)
    P = [punkt(w, s0 + (s1 - s0) * q, y - tief * 4 * q * (1 - q), d + .05 * math.sin(math.pi * q)) for q in t]
    g.tube('Bronze', P, [.030 + .055 * math.sin(math.pi * q) for q in t], 7, **k)
    if lmlib.GROB:
        return
    nn = np.array(w.xz(0, 1)) - np.array(w.xz(0, 0))
    rg = np.random.default_rng(3)
    for i, q in enumerate(np.linspace(.04, .96, 26)):
        o = np.array(punkt(w, s0 + (s1 - s0) * q, y - tief * 4 * q * (1 - q), d + .05 * math.sin(math.pi * q)))
        r = .030 + .055 * math.sin(math.pi * q)
        a = rg.uniform(-.9, .9)
        l = np.array([nn[0] * .5, math.sin(a), nn[1] * .5]) + rg.uniform(-.3, .3, 3)
        g.leaf(o + np.array([nn[0], .2 * math.sin(a), nn[1]]) * r * .7, np.array([nn[0], .3, nn[1]]), l / np.linalg.norm(l), .13, .075, .04, 'Bronze', nu=3, nv=4, lobes=False, rueck=True, **k)


def sockel_johann():
    """Schillings Unterbau, nach Fotos aller Seiten vermessen: Bordstufe und drei Granitstufen, Granitsockel mit Eckblöcken, darüber
    die Bronze: vier runde Eckpfeiler mit Figuren und Flammenschalen, Reliefwände, Trommel mit Mittelblock und Blattgesims"""
    g = Geo()
    B = 'Bronze'
    k, gr = dict(age=.55, ash=0), dict(age=.45, ash=1)
    # Stufen mit Schattenfuge am Fuß. Die unterste reicht tief in den Boden, weil der Platz zur Hofkirche hin leicht fällt
    for i, (o, bauch, y0, y1) in enumerate(((2.45, .42, 0, .24), (1.30, .32, .24, .86), (.88, .22, .86, 1.29), (.44, .14, 1.29, 1.72))):
        R = stufenring(o, bauch)
        fuss = [(0, -.9)] if i == 0 else [(-.07, y0 - .02), (-.07, y0 + .05), (0, y0 + .055)]
        g.sweep('Granit', R, fuss + [(0, y1 - .018), (-.006, y1 - .006), (-.018, y1)], closed=True, uvy=True, **gr)
        g.poly('Granit', [(x, y1 - .0005, z) for x, z in stufenring(o - .017, bauch)], n=(0, 1, 0), **gr)
        g.kol(R, y0 - (.9 if i == 0 else .02), y1)
    # Granitsockel: vier Eckblöcke und die Wand dazwischen
    gl = dict(age=.40, ash=0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx, cz = sx * 1.77, sz * 2.29
            granitblock(g, [(cx - .61, cz + .61), (cx + .61, cz + .61), (cx + .61, cz - .61), (cx - .61, cz - .61)], gl)
    M = mittelbau(.12)
    g.sweep('Granit', M, [(0, 1.70), (0, 2.27), (-.018, 2.285), (-.022, 2.31), (-.035, 2.36), (-.085, 2.45), (-.105, 2.52), (-.105, 2.545), (-.080, 2.555), (-.080, 2.62), (-.40, 2.625)], closed=True, **gl)
    g.kol([(-2.38, 2.90), (2.38, 2.90), (2.38, -2.90), (-2.38, -2.90)], 1.5, 4.28)
    # Bronze zwischen den Pfeilern
    M = mittelbau()
    g.sweep(B, M, [(.05, 2.61), (.05, 2.70), (.0, 2.74), (-.01, 2.80), (-.06, 2.88), (-.05, 2.93), (-.09, 2.96), (-.09, 4.02), (-.05, 4.05), (-.04, 4.10), (.02, 4.15), (.03, 4.24), (.0, 4.28), (-.45, 4.30)], closed=True, **k)
    g.poly(B, [(x, 4.279, z) for x, z in mittelbau(-.1)], n=(0, 1, 0), **k)
    heilige = ('heil_c', 'heil_h', 'heil_a', 'heil_d', 'heil_f', 'heil_g', 'heil_e')
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = (sx * 1.77, sz * 2.29)
            # Blattfuß auf dem Granitblock, runder Kern, Ringgesims, Aufsatz mit Tierfries, Schaft und Schale
            g.lathe(B, c, [(.66, 2.62), (.66, 2.69), (.60, 2.72), (.535, 2.80), (.50, 2.88), (.525, 2.91), (.50, 2.95), (.41, 2.965), (.40, 3.0), (.40, 3.98), (.45, 4.02), (.48, 4.08), (.535, 4.12), (.545, 4.24), (.52, 4.28),
                           (.47, 4.31), (.43, 4.38), (.435, 4.42), (.375, 4.46), (.35, 4.56), (.34, 4.78), (.385, 4.82), (.405, 4.86), (.395, 4.90), (.30, 4.98), (.22, 5.06), (.185, 5.10), (.225, 5.15), (.215, 5.19),
                           (.17, 5.24), (.175, 5.32), (.145, 5.64), (.155, 5.68), (.185, 5.72), (.16, 5.76), (.20, 5.79), (.32, 5.85), (.39, 5.92), (.405, 5.97), (.395, 5.99), (.36, 5.985), (.20, 5.95), (0, 5.94)], 28, **k)
            if not lmlib.GROB:
                for j in range(8):                         # liegende Blätter am Fuß, vier breite an den Ecken
                    b = math.pi / 4 * j
                    n_ = np.array([math.cos(b), 0, math.sin(b)])
                    r = .60 if j % 2 == 0 else .70
                    g.leaf(np.array([c[0], 2.88, c[1]]) + n_ * .50, np.array([n_[0] * .55, .83, n_[2] * .55]), np.array([n_[0] * .83, -.45, n_[2] * .83]), r * .42, .30, -.03, B, rueck=True, **k)
                for j in range(18):                        # Blattkelch am Schaft
                    b = 2 * math.pi * j / 9 + (.35 if j > 8 else 0)
                    n_ = np.array([math.cos(b), 0, math.sin(b)])
                    g.leaf(np.array([c[0], 5.22 if j < 9 else 5.36, c[1]]) + n_ * (.172 if j < 9 else .160), n_, np.array([-n_[0] * .06, 1.0, -n_[2] * .06]), .24, .115, .045, B, nu=4, nv=4, rueck=True, **k)
                for j in range(24):                        # Pfeifen unter der Schale
                    b = 2 * math.pi * j / 24
                    g.tube(B, [(c[0] + r * math.cos(b), y, c[1] + r * math.sin(b)) for r, y in ((.20, 5.795), (.32, 5.855), (.392, 5.925))], [.012, .020, .024], 4, **k)
                for j in range(4):                         # Tierfries: Löwe und Adler im Wechsel
                    b = math.pi / 2 * j + math.atan2(sz, sx)
                    g.fig('adler' if j % 2 else 'maske', c[0] + .33 * math.cos(b), 4.47, c[1] + .33 * math.sin(b), math.atan2(-math.cos(b), -math.sin(b)), .30, B)
            # Flamme aus gedrehten Zungen
            for j in range(9):
                b, r, h = j * 2 * math.pi / 5 + (.6 if j > 4 else 0), .125 if j < 5 else .055, .30 if j < 5 else .47
                P = [(c[0] + r * (1 - q) ** .7 * math.cos(b + 1.3 * q), 5.95 + h * q, c[1] + r * (1 - q) ** .7 * math.sin(b + 1.3 * q)) for q in (0, .3, .6, .85, 1)]
                g.tube(B, P, [.050, .056, .042, .022, .004], 6, **k)
            for j in range(5):
                b = math.atan2(sz, sx) + (j - 2) * .74
                n_ = (math.cos(b), math.sin(b))
                g.fig(heilige[(j + (sx > 0) * 2 + (sz > 0) * 3) % 7], c[0] + n_[0] * .37, 2.97, c[1] + n_[1] * .37, math.atan2(-n_[0], -n_[1]), 1.0, B)
    # Reliefzüge der Langseiten: zwei Reihen Figuren, die hintere tief in der Wand
    for sx in (-1, 1):
        for j in range(17):
            vor = j % 2 == 0
            z = -1.52 + 3.04 * j / 16
            x = 1.58 + .28 * (z / 1.70) ** 2 - .09 - (.015 if vor else .10)
            nei = math.atan(2 * .28 * z / 1.70 ** 2)
            g.fig(heilige[(j * 3 + (2 if sx > 0 else 0)) % 7], sx * x, 2.965, z, -sx * (math.pi / 2 + nei) + .55 * math.sin(j * 2.3), .97 - (.05 if vor else -.02) * (1 + math.sin(j * 1.7)) * .6, B)
    for w in (Wand([(1.28, 2.36), (-1.28, 2.36)]), Wand([(-1.28, -2.36), (1.28, -2.36)])):
        if (np.array(w.xz(0, 1)) - np.array(w.xz(0, 0)))[1] * w.xz(0, 0)[1] < 0:
            w = Wand([w.xz(w.L, 0), w.xz(0, 0)])
        m = w.L / 2
        x, z = w.xz(m, .30)
        g.fig('wappen', x, 2.92, z, w.yaw(m), 1.20, B)
        for e in (-1, 1):
            girlande(g, w, m + e * .24, m + e * 1.02, 3.72, .20, .22 if e else 0, k)
            quaste(g, w, m + e * 1.04, 3.50, .03, B, **k)
    # Trommel: zwei Halbrunde an den Enden, an den Langseiten der vortretende Mittelblock
    unten = [(.46, 4.27), (.46, 4.36), (.42, 4.40), (.40, 4.46), (.30, 4.62), (.26, 4.76), (.30, 4.80), (.31, 4.86), (.27, 4.90), (.25, 5.02), (.17, 5.10), (.18, 5.16), (.10, 5.22), (.09, 5.28), (.03, 5.33), (0, 5.40)]
    oben = [(0, 6.72), (.045, 6.75), (.045, 6.79), (.02, 6.82), (.10, 6.88), (.22, 6.94), (.32, 6.965), (.335, 7.0), (.335, 7.06), (.30, 7.09), (.24, 7.14), (.245, 7.18), (.20, 7.22), (.16, 7.32), (.08, 7.46), (.06, 7.53), (.08, 7.56), (.08, 7.60)]
    rund, block = stadion(.81, 1.09, 20), [(-1.02, 1.12), (1.02, 1.12), (1.02, -1.12), (-1.02, -1.12)]
    for R, h in ((rund, 0), (block, .012)):
        g.sweep(B, R, [(d, y + (h if y > 7 else 0)) for d, y in unten + oben] + [(-.3, 7.60 + h)], closed=True, **k)
        g.poly(B, [(x, 7.599 + h, z) for x, z in R], n=(0, 1, 0), **k)
    g.kol([(-1.35, 2.1), (1.35, 2.1), (1.35, -2.1), (-1.35, -2.1)], 4.0, 7.6)
    if not lmlib.GROB:
        # Blattstab am Gesims und Zungen an der unteren Kehle, rings um Rundung und Block
        umriss = []
        for P in (rund, block):
            Q = P + P[:1]
            for a, b in zip(Q, Q[1:]):
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                if L > 1e-6:
                    umriss.append((a, b, L, P is block))
        for schritt, y, d0, n_y, hoehe, breite, curl in ((.155, 7.21, .20, (.55, .83), .30, .145, .03), (.085, 4.885, .27, (.0, -1.0), .20, .070, .035)):
            rest = 0.0
            for a, b, L, ist_block in umriss:
                e = np.array([(b[0] - a[0]) / L, (b[1] - a[1]) / L])
                nn = np.array([-e[1], e[0]])
                if nn @ ((np.array(a) + np.array(b)) / 2) < 0:
                    nn = -nn
                lang = L + (2 * d0 if ist_block else 0)
                n = max(1, int(round((L + (2 * d0 if ist_block else d0 * L / .81)) / schritt)))
                for j in range(n):
                    q = np.array(a) + e * ((j + .5) / n * lang - (d0 if ist_block else 0)) + nn * d0
                    im_block = not ist_block and abs(q[0]) < 1.02 + d0 and abs(q[1]) < 1.12 + d0
                    im_rund = ist_block and math.hypot(q[0], max(0, abs(q[1]) - 1.09)) < .81 + d0 - .02
                    if im_block or im_rund:
                        continue
                    if n_y[1] > 0:                         # stehende Akanthusblätter, dem Gesims nach innen folgend
                        g.leaf((q[0], y, q[1]), np.array([nn[0] * .85, .5, nn[1] * .85]), np.array([-nn[0] * .42, .91, -nn[1] * .42]), hoehe, breite, curl, B, nu=4, nv=4, rueck=True, **k)
                    else:
                        g.tube(B, [(q[0], 4.88, q[1]), (q[0] + nn[0] * .0, 4.78, q[1] + nn[1] * .0), (q[0] + nn[0] * .10, 4.64, q[1] + nn[1] * .10)], [.030, .026, .010], 4, **k)
    # Genien mit der Schrifttafel auf den Langseiten
    for w in seiten(block):
        if w.L < 2.1:
            continue
        m = w.L / 2
        g.box(w, m - .36, m + .36, 6.02, 6.36, 0, .05, B, faces='flrtb', c=.012, **k)
        g.box(w, m - .32, m + .32, 6.06, 6.32, .05, .058, B, faces='f', **k)
        for e, nm in ((-1, 'heil_h'), (1, 'heil_c')):
            x, z = w.xz(m + e * .52, .02)
            g.fig(nm, x, 5.48, z, w.yaw(m) - e * .9, 1.10, B)
            for j in range(9):                             # wehende Gewandenden
                t = np.linspace(0, 1, 6)
                g.tube(B, [punkt(w, m + e * (.56 + (.16 + .042 * j) * q ** .8), 5.95 - .05 * j - (.36 - .012 * j) * q + .035 * math.sin(5 * q + j), .06 - .03 * q) for q in t], [.055 * (1 - .75 * q) + .006 for q in t], 5, **k)
    # Krone und Name an der vorderen Rundung, darunter der Kranz
    f = Wand([(math.sin(a) * -.81, -1.09 - math.cos(a) * .81) for a in np.linspace(-1.3, 1.3, 25)])
    if (np.array(f.xz(f.L / 2, 1)) - np.array(f.xz(f.L / 2, 0)))[1] > 0:
        f = Wand([(math.sin(a) * .81, -1.09 - math.cos(a) * .81) for a in np.linspace(-1.3, 1.3, 25)])
    krone(g, f, f.L / 2, 6.12, .0, .17, B, **k)
    t = np.linspace(0, 2 * math.pi, 25)
    P = [punkt(f, f.L / 2 + .46 * math.cos(q), 5.00 + .15 * math.sin(q), .30 - .10 * math.sin(q)) for q in t]
    g.tube(B, P, .048, 6, **k)
    if not lmlib.GROB:
        for i, q in enumerate(np.linspace(0, 2 * math.pi, 45)[:-1]):
            o = punkt(f, f.L / 2 + .46 * math.cos(q), 5.00 + .15 * math.sin(q), .325 - .10 * math.sin(q))
            nn = np.array(f.xz(f.L / 2, 1)) - np.array(f.xz(f.L / 2, 0))
            r = -math.sin(q) + .6 * (-1) ** i * math.cos(q), .5 * math.cos(q) + .6 * (-1) ** i * math.sin(q)
            l = np.array([r[0], r[1], nn[1] * .35])
            g.leaf(o, np.array([nn[0], .2, nn[1]]), l / np.linalg.norm(l), .12, .055, .03, B, nu=3, nv=4, lobes=False, rueck=True, **k)
    standbild(g, 'johann', (0, 7.605, .02), B, .50)
    schrift(g, [('JOHANN', None, 0, 5.84, .004, .165, B, ('rund', .81, 1.09), .80)])
    return g


NETZ_CACHE = {}


def standbild(g, n, st, mat, age):
    """Pferd, Reiter und Kopf als ausgedünnte Netze auf den Sockel stellen; die Fernstufen nehmen dieselben Netze gröber"""
    try:
        from stufen import ausduennen
    except ImportError:                                    # Prüfung ohne Blender: nur grob gerastert
        ausduennen = None
    for i, (fn, zelle, ziel) in enumerate(NETZE[n]):
        if (n, i) not in NETZ_CACHE:
            NETZ_CACHE[n, i] = netz(fn, zelle if ausduennen else zelle * 2.4)
        V, N, F = NETZ_CACHE[n, i]
        if ausduennen:
            V, F = ausduennen(V, F, ziel // 60 if lmlib.FLACH else ziel // 14 if lmlib.GROB else ziel)
            N = figuren.normalen(fn, V)
        g.add(mat, V + np.array(st), N, np.zeros((len(V), 2)), F, age=age, ash=0)


SCHRIFTART = os.path.join(HIER, '..', '..', '..', 'godot', 'assets', 'fonts', 'NotoSans-CondensedSemiBold.ttf')


def buchstaben(t, hoch, tief=.016, px=420):
    """Schriftzug als Körper ohne Blender: groß gezeichnet, Umrisse geglättet, dazwischen Dreiecke -> (Punkte, Dreiecke), x längs, y ab Grundlinie"""
    import cv2
    import shapely
    from PIL import Image, ImageDraw, ImageFont
    art = ImageFont.truetype(SCHRIFTART, round(px / .714))
    x0, y0, x1, y1 = art.getbbox(t, anchor='ls')
    bild = Image.new('L', (x1 - x0 + 40, y1 - y0 + 40))
    ImageDraw.Draw(bild).text((20 - x0, 20 - y0), t, 255, font=art, anchor='ls')
    U, stufe = cv2.findContours((np.asarray(bild) > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    U = [cv2.approxPolyDP(u, 1.6, True)[:, 0].astype(float) for u in U]
    s, Ps, Fs, n = hoch / px, [], [], 0
    for k, u in enumerate(U):
        if stufe[0][k][3] >= 0 or len(u) < 3:
            continue
        loch, m = [], stufe[0][k][2]
        while m >= 0:
            if len(U[m]) > 2:
                loch.append(U[m])
            m = stufe[0][m][0]
        gl = shapely.Polygon(u, loch).buffer(0)
        for q in shapely.constrained_delaunay_triangles(gl).geoms:
            c = np.array(q.exterior.coords)[:3]
            c = np.stack([c[:, 0] * s, -(c[:, 1] - 20 + y0) * s], 1)
            if (c[1, 0] - c[0, 0]) * (c[2, 1] - c[0, 1]) - (c[1, 1] - c[0, 1]) * (c[2, 0] - c[0, 0]) < 0:
                c = c[::-1]
            Ps.append(np.column_stack([c, np.full(3, tief)]))
            Fs.append([n, n + 1, n + 2])
            n += 3
        for nr, ring in enumerate([gl.exterior, *gl.interiors]):  # Seitenflächen, außen gegen und innen mit dem Uhrzeigersinn
            c = np.array(ring.coords)
            c = np.stack([c[:, 0] * s, -(c[:, 1] - 20 + y0) * s], 1)
            fl = (c[:-1, 0] * c[1:, 1] - c[1:, 0] * c[:-1, 1]).sum()
            if (fl > 0) != (nr == 0):
                c = c[::-1]
            for a, b in zip(c[:-1], c[1:]):
                Ps.append(np.array([(*a, -tief), (*b, -tief), (*b, tief), (*a, tief)]))
                Fs += [[n, n + 1, n + 2], [n, n + 2, n + 3]]
                n += 4
    return np.concatenate(Ps), np.array(Fs)


def buchstaben_blender(bpy, t, hoch):
    art = bpy.data.fonts.load(SCHRIFTART, check_existing=True)
    cu = bpy.data.curves.new('t', 'FONT')
    cu.font = art
    cu.body, cu.size, cu.extrude, cu.align_x, cu.resolution_u = t, hoch / .714, .016, 'CENTER', 3
    ob = bpy.data.objects.new('t', cu)
    bpy.context.scene.collection.objects.link(ob)
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    me.calc_loop_triangles()
    P = np.array([v.co[:] for v in me.vertices])
    F = np.array([q.vertices[:] for q in me.loop_triangles])
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    return P, F


def schrift(g, texte):
    """aufgesetzte Buchstaben, je Zeile auf die am Foto gemessene Breite gebracht; in den Fernstufen entfallen sie"""
    if lmlib.GROB:
        return
    try:
        import bpy
    except ImportError:
        bpy = None
    for t, w, s0, y, d, h, m, rund, breit in texte:
        P, F = buchstaben_blender(bpy, t, h) if hasattr(bpy, 'data') else buchstaben(t, h)
        P[:, 0] = (P[:, 0] - (P[:, 0].min() + P[:, 0].max()) / 2) * breit / np.ptp(P[:, 0])
        q = P[F].reshape(-1, 3)                            # harte Kanten: je Dreieck eigene Eckpunkte
        nf = np.cross(q[1::3] - q[0::3], q[2::3] - q[0::3])
        nf = np.repeat(nf / np.maximum(1e-12, np.linalg.norm(nf, axis=1, keepdims=True)), 3, 0)
        if rund:
            _, r, l = rund
            a = q[:, 0] / r
            # von außen gesehen läuft die Schrift an der Stirnseite -z zu wachsendem -x
            V = np.stack([-(r + d + q[:, 2]) * np.sin(a), y + q[:, 1], -l - (r + d + q[:, 2]) * np.cos(a)], 1)
            N = np.stack([-nf[:, 0] * np.cos(a) - nf[:, 2] * np.sin(a), nf[:, 1], nf[:, 0] * np.sin(a) - nf[:, 2] * np.cos(a)], 1)
        else:
            V, N = w.map(s0 + q[:, 0], y + q[:, 1], d + q[:, 2], nf)
        g.add(m, V, N, np.zeros((len(q), 2)), np.arange(len(q)).reshape(-1, 3), age=.1, ash=0)


def spots(r, h, watt):
    """Strahler auf Masten und am Boden rund um das Denkmal, für die gebackene Anstrahlung"""
    return [((r * math.cos(a), h, r * math.sin(a)), watt) for a in np.linspace(0, 2 * math.pi, 9)[:-1] + .39]
