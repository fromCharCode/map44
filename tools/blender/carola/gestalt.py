"""Bausteine der Figurengruppen als Abstandsfunktionen: bekleidete Person, Meerross, Fisch, Wasser, Tuchbahnen, Rollwerkschild; dazu Laub als Netz.

Maße in Metern, y nach oben, Ansicht von -z her: +x liegt vom Betrachter aus links. Grundfunktionen aus landmarks/figuren.py und figuren_fein.py.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "landmarks"))
import figuren                                                                                   # noqa: E402
from figuren import V3, ell, kapsel, kasten, rot_x, rot_y, rot_z, smax, smin                     # noqa: E402
from figuren_fein import falte, glatt, hand, kopf, straehne                                      # noqa: E402


def ein(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def kette(p, P, r, k=.05):
    d = None
    for i in range(len(P) - 1):
        e = kapsel(p, V3(*P[i]), V3(*P[i + 1]), r[i], r[i + 1])
        d = e if d is None else smin(d, e, k)
    return d


def achsnah(p, a, b, r):
    """0 auf der Achse a-b, 1 ab dem Abstand r: nimmt Falten dort weg, wo sie in einem Punkt zusammenliefen"""
    e = ein(b - a)
    q = p - a
    return glatt(.15 * r, r, np.linalg.norm(q - (q @ e)[:, None] * e, axis=1))


def laengs(p, a, b):
    """Anteil auf der Strecke a-b, Winkel um sie herum"""
    a, b = V3(*a), V3(*b)
    e = ein(b - a)
    u = np.cross(e, V3(0, 0, 1) if abs(e[2]) < .8 else V3(1, 0, 0))
    u /= np.linalg.norm(u)
    q = p - a
    return (q @ e) / np.linalg.norm(b - a), np.arctan2(q @ np.cross(e, u), q @ u)


def dazu(d, p, P, r, k, fn, rand=.16):
    """d um ein kleines Glied ergänzen, das nur in der Nähe seiner Punkte P (Halbmesser r) gerechnet wird"""
    P = np.asarray(P, float)
    m = ((p > P.min(0) - r - rand) & (p < P.max(0) + r + rand)).all(1)
    if m.any():
        d[m] = smin(d[m], fn(p[m]), k)
    return d


class Lage:
    """Teil verschieben, um y drehen (blick: Richtung, in die die Vorderseite zeigt, als Winkel von -z nach +x) und vergrößern"""

    def __init__(self, fn, o, blick, m, lo=None, hi=None):
        self.fn, self.o, self.a, self.m = fn, V3(*o), -blick, m
        lo, hi = (fn.lo, fn.hi) if lo is None else (V3(*lo), V3(*hi))
        E = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) * m
        E = rot_y(E, -self.a) + self.o
        self.lo, self.hi = E.min(0), E.max(0)

    def __call__(self, p):
        return self.fn(rot_y(p - self.o, self.a) / self.m) * self.m

    def punkt(self, q):
        return rot_y(V3(*q)[None] * self.m, -self.a)[0] + self.o


class Form:
    """Abstandsfunktion mit Kasten"""

    def __init__(self, fn, lo, hi):
        self.fn, self.lo, self.hi = fn, V3(*lo), V3(*hi)

    def __call__(self, p):
        return self.fn(p)


def person(L, zelle, ziel, kopfziel):
    """Netze einer Person: Körper im Gewand und Kopf"""
    return [(L, zelle, ziel), (Lage(L.fn.haupt(), L.o, -L.a, L.m), zelle * .52, kopfziel)]


def bahn(p, P, r, n=5, tief=.16, ph=0.0, k=.05):
    """Tuchbahn entlang P: Rohr mit Längsfalten, die sich leicht verdrehen"""
    d = kette(p, P, r, k)
    b, w = None, None
    for i in range(len(P) - 1):
        e = kapsel(p, V3(*P[i]), V3(*P[i + 1]), 0, 0)
        t, a = laengs(p, P[i], P[i + 1])
        f = falte(a * n + 2.2 * np.sin((i + np.clip(t, 0, 1)) * 1.7 + ph) + ph) * .7 + falte(a * (2 * n + 1) - 3 * (i + np.clip(t, 0, 1)) + ph * 2) * .3
        if b is None:
            b, w = e, f
        else:
            h = np.clip(.5 + .5 * (e - b) / k, 0, 1)
            w, b = f * (1 - h) + w * h, np.minimum(b, e)
    return d - w * tief * float(np.mean(r))


class Person:
    """Figur in gegürteter Tunika mit Ärmeln, Körpergröße 1, Blick nach -z. Gelenke frei; quer = Richtung zur rechten Schulter bzw. Hüfte.
    arme und beine: {1: rechts, -1: links}; Arm = (Ellbogen, Handgelenk, Fingerrichtung, Handrücken, Griff), Bein = (Knie, Knöchel, Fußrichtung).
    saum: Anteil des Schienbeins unter dem Rock (1 = bis zum Knöchel); weit: Zugabe der Rockweite; sitzt: Falten vom Knie herab"""

    def __init__(self, seed, becken, brust, arme, beine, haupt, art, quer=(1, 0, 0), querb=(1, 0, 0), k=1.0, kopfmass=1.0, saum=.55, weit=.0, sitzt=False, frau=False,
                 aermel=.92, mehr=None, blick=(0, 0, 0), kurz=1.0, bein=True):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 14)
        self.B, self.C = V3(*becken), V3(*brust)
        self.arme = {s: tuple(V3(*v) if np.ndim(v) else v for v in a) for s, a in arme.items()}
        self.beine = {s: tuple(V3(*v) for v in a) for s, a in beine.items()}
        self.K, self.art, self.blick, self.km = V3(*haupt), art, blick, kopfmass
        A = ein(self.C - self.B)
        self.R = [self.rahmen(A, quer), self.rahmen(A, querb)]
        self.k, self.saum, self.weit, self.sitzt, self.frau, self.aermel, self.mehr, self.kurz, self.bein = k, saum, weit, sitzt, frau, aermel, mehr, kurz, bein
        P = [self.B, self.C, self.K] + [v for a in self.arme.values() for v in a[:2]] + [v for a in self.beine.values() for v in a[:2]]
        self.lo, self.hi = np.min(P, 0) - .17 * max(1, k), np.max(P, 0) + .17 * max(1, k)

    @staticmethod
    def rahmen(A, quer):
        Q = V3(*quer)
        Q = ein(Q - A * (Q @ A))
        return np.stack([Q, A, -np.cross(A, Q)], 1)              # Spalten: rechts, hoch, nach hinten

    def rumpf(self, p):
        ph, k = self.ph, self.k
        t, b = (p - self.C) @ self.R[0], (p - self.B) @ self.R[1]
        m = np.stack([np.abs(t[:, 0]), t[:, 1], t[:, 2]], 1)
        l = self.kurz
        r = ell(t, V3(0, -.01 * l, 0), V3(.104 * k, .125 * l, .076 * k))
        r = smin(r, kapsel(m, V3(.02, .082 * l, .004), V3(.104 * k, .072 * l, .004), .046 * k, .046 * k), .045)
        if self.frau:
            r = smin(r, ell(m, V3(.041, .012, -.047), V3(.038, .040, .031)), .03)
        r = smin(r, ell(b, V3(0, .02, 0), V3(.092 * k, .095, .078 * k)), .06)
        y = t[:, 1]
        vorn = glatt(.03, -.02, t[:, 2])
        ob = glatt(-.115 * l, -.06 * l, y)
        bo = 118 * np.hypot(t[:, 0] * .85, y - .17 * l) + ph[0] + 1.6 * np.sin(t[:, 0] * 30 + ph[1]) + 9 * t[:, 0] * math.cos(ph[9])
        f = ((falte(bo) + 1) * (.55 + .45 * np.sin(t[:, 0] * 22 + 2.4 * np.floor(bo / 6.283 + .5) + ph[10])) - .8) * .0060 * vorn
        f = f + falte(t[:, 0] * 145 * (1 + 1.2 * np.clip(y + .1, -.1, .2)) + 2.2 * np.sin(y * 34 + ph[2])) * .0042
        r = r - f * ob
        a = np.arctan2(t[:, 0], -t[:, 2])
        # Bausch über dem Gürtel, Gürtel als glattes Band
        rx, rz = .100 * k, .082 * k
        ring = (np.hypot(t[:, 0] / rx, t[:, 2] / rz) - 1) * rz
        ba = np.hypot(ring + .004, (y + .105 * l + .006 * np.sin(a * 5 + ph[3])) * .75) - .017 - falte(a * 22 + ph[4]) * .0050
        r = smin(r, ba, .014)
        r = smin(r, np.maximum(np.abs(ring - .002) - .008, np.abs(y + .135 * l) - .011), .004)
        # Halsausschnitt als umgeschlagener Saum
        h = np.hypot(t[:, 0] / .062, (t[:, 2] + .004) / .056)
        return smin(r, np.hypot((h - 1) * .056, y - .118 * l + .30 * np.clip(-t[:, 2], 0, .06)) - .0085, .008)

    def rock(self, p):
        ph, k = self.ph, self.k
        G = []
        for s, (kn, an, _) in self.beine.items():
            h = self.B + self.R[1][:, 0] * s * .050 * k
            w = self.weit
            ende = kn + (an - kn) * self.saum
            G.append((h, kn, ende, smin(kapsel(p, h, kn, .078 * k + w * .3, .060 * k + w * .5), kapsel(p, kn, ende, .058 * k + w * .5, .062 * k + w), .03)))
        d = smin(G[0][3], G[1][3], .085 + self.weit)
        d = smin(d, ell((p - self.B) @ self.R[1], V3(0, 0, .004), V3(.104 * k, .080, .090 * k)), .05)
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        if self.sitzt:
            # Querzüge über den Schenkeln, darunter fächerförmig vom Knie fallende Röhrenfalten
            f, g = [], []
            for h, kn, ende, e in G:
                u, a = laengs(p, h, kn)
                v, c = laengs(p, kn, ende)
                nr = np.floor((c * 9 + 1.6 * np.sin(v * 4 + ph[5]) + ph[6]) / 6.283 + .5)
                lf = .45 + .55 * np.sin(nr * 2.4 + v * 2.5 + ph[9])                        # manche Falten laufen aus
                f1 = (falte(c * 9 + 1.6 * np.sin(v * 4 + ph[5]) + ph[6]) + 1) * lf + (falte(c * 19 - 4 * v + ph[7]) + 1) * .22 - .75
                f2 = falte(u * 13 + 2.4 * np.sin(a * 2 + ph[8]) + 1.6 * a) * .8
                t = glatt(-.10, .12, v)
                f.append(f1 * t * achsnah(p, kn, ende, .040) + f2 * (1 - t) * glatt(1.0, .82, u))
                g.append(.0075 + .0125 * glatt(-.05, .6, v))
            h = np.clip(.5 + .5 * (G[1][3] - G[0][3]) / .05, 0, 1)
            d = d - (f[0] * g[0] * h + f[1] * g[1] * (1 - h))
        else:
            c = (G[0][1] + G[1][1]) / 2
            a = np.arctan2(x - c[0], -(z - c[2]))
            w = np.sin(y * 13 + ph[5]) + .5 * np.sin(y * 31 + 3 * a + ph[6])
            f = falte(a * 19 + 1.1 * w + ph[7]) * .5 + falte(a * 11 - 7 * y + .7 * w + ph[8]) * .5
            t = np.clip((self.B[1] + .02 - y) / max(self.B[1] - min(G[0][2][1], G[1][2][1]), .05), 0, 1)
            d = d - f * (.0045 + .0125 * t)
        # Saum quer zum Schienbein
        s = np.minimum(*[(p - e[2]) @ ein(e[2] - e[1]) for e in G])
        d = smax(d, s - .006 * np.sin(x * 60 + ph[9]) - .006 * np.sin(z * 55 + ph[10]), .006)
        return smax(d, (p - self.C) @ self.R[0][:, 1] + .115 * self.kurz, .02)

    def __call__(self, p):
        ph, k = self.ph, self.k
        d = smin(self.rumpf(p), self.rock(p), .012)
        if self.bein:
            for s, (kn, an, fr) in self.beine.items():
                e = kapsel(p, kn, an, .044 * k, .025 * k)
                e = smin(e, ell(p, kn * .62 + an * .38 + ein(np.cross(an - kn, self.R[1][:, 0])) * -.012 * k, V3(.038, .062, .038) * k), .02)
                fr = ein(fr)
                f = kapsel(p, an - V3(0, .012, 0) * k, an + fr * .072 * k - V3(0, .026, 0) * k, .025 * k, .015 * k)
                q = ein(np.cross(fr, V3(0, 1, 0)))
                for i in range(5):
                    o = an + fr * (.092 - .006 * abs(i - 1)) * k + q * s * (-.018 + .0095 * i) * k - V3(0, .030, 0) * k
                    f = smin(f, kapsel(p, o - fr * .022 * k, o, (.0085 - .0008 * i) * k), .004)
                e = smin(e, f, .014)
                # Sandalenriemen
                l, _ = laengs(p, kn, an)
                e = e - .0035 * np.clip(1.5 - np.abs(np.mod(l * 6, 1) - .5) / .07, 0, 1) * glatt(.62, .66, l)
                d = smin(d, e, .004)
        for s, (el, ha, ri, ru, gr) in self.arme.items():
            sh = self.C + self.R[0] @ V3(s * .108 * k, .070 * self.kurz, .004)
            d = smin(d, kapsel(p, sh, el, .040 * k, .031 * k), .02)
            u, a = laengs(p, sh, el)
            ae = kapsel(p, sh, sh + (el - sh) * self.aermel, .049 * k, .051 * k)
            ae = ae - (falte(u * 15 + 2.4 * np.sin(a * 1.0 + ph[11]) + ph[12]) * .55 + falte(a * 9 + 3 * u + ph[13]) * .45) * .0085
            ae = smax(ae, (u - self.aermel) * float(np.linalg.norm(el - sh)) - .012, .006)
            d = smin(d, ae, .012)
            mi = el + (ha - el) * .32
            d = smin(d, kapsel(p, el, mi, .0310 * k, .0325 * k), .010)
            d = smin(d, kapsel(p, mi, ha, .0315 * k, .0175 * k), .010)
            d = smin(d, hand(p / k / 1.05, ha / k / 1.05, ri, ru, s, gr) * k * 1.05, .004)
        return smin(d, self.hals(p), .022)

    def hals(self, p):
        n = self.C + self.R[0] @ V3(0, .10 * self.kurz, .004)
        return kapsel(p, n, self.K + V3(0, -.03, .008) * self.km, .034 * self.k, .030 * self.km)

    def haupt(self):
        """Kopf als eigenes, feiner gerastertes Teil"""
        r = V3(.095, .125, .100) * self.km + (V3(.0, .075, .0) if self.mehr is flussbart else 0)
        return Form(self.gesicht, self.K - r, self.K + r * V3(1, .75, 1))

    def gesicht(self, p):
        ph = self.ph
        h = rot_z(rot_x(rot_y(p - self.K, self.blick[1]), self.blick[0]), self.blick[2]) / self.km
        q = kopf(h, self.art, ph[0])
        if self.mehr:
            q = self.mehr(h, q, ph)
        return smin(q * self.km, smax(self.hals(p), p[:, 1] - self.K[1] - .02, .01), .008)


def flussbart(h, d, ph):
    """nasses langes Haar und geteilter Bart"""
    m = np.stack([np.abs(h[:, 0]), h[:, 1], h[:, 2]], 1)
    s = straehne(h[:, 0] * 260 + 6 * np.sin(h[:, 1] * 50 + ph[1]))
    b = smin(kapsel(m, V3(.010, -.055, -.038), V3(.024, -.150, -.050), .029, .010), ell(h, V3(0, -.058, -.030), V3(.036, .040, .030)), .012) - .0045 * s
    n = kapsel(m, V3(.046, -.004, .016), V3(.066, -.140, .004), .022, .012) - .0050 * straehne(h[:, 1] * 160 + h[:, 2] * 190 + ph[2])
    n = smin(n, kapsel(h, V3(0, .0, .045), V3(0, -.130, .055), .040, .026) - .0045 * s, .015)
    return smin(smin(d, b, .006), n, .010)


def locken(h, d, ph):
    """kurze Kinderlocken bis in die Stirn"""
    r = ell(h, V3(0, .024, .010), V3(.056, .058, .064)) - .0065 * np.sin(h[:, 0] * 150 + ph[1]) * np.sin(h[:, 1] * 140 + ph[2]) * np.sin(h[:, 2] * 145 + ph[3])
    r = smax(r, -(h[:, 2] + .045 - 1.1 * (h[:, 1] - .022)), .006)
    m = np.stack([np.abs(h[:, 0]), h[:, 1], h[:, 2]], 1)
    d = smin(d, ell(m, V3(.025, -.020, -.032), V3(.019, .018, .016)), .012)
    return smin(d, r, .006)


# ------------------------------------------------------------------------------------------------------------------ Tiere und Wasser
class Meerross:
    """steigendes Pferd ohne Zaum, Vorderbeine angehoben, die Hinterhand geht in die Welle über; Blick nach -z. offen: Maul aufgerissen"""

    def __init__(self, seed, J, offen=0.0):
        self.J = {k: [V3(*q) for q in v] if isinstance(v, list) else V3(*v) for k, v in J.items()}
        self.offen, self.ph = offen, np.random.default_rng(seed).uniform(0, 6.28, 6)
        P = np.array([q for v in self.J.values() for q in (v if isinstance(v, list) else [v])])
        self.lo, self.hi = P.min(0) - V3(.34, .30, .30), P.max(0) + V3(.34, .20, .40)

    def __call__(self, p):
        P, ph = self.J, self.ph
        q = p * V3(1.14, 1, 1)
        d = kapsel(q, P["kruppe"], P["bauch"], .44, .45)
        d = smin(d, kapsel(q, P["bauch"], P["brust"], .45, .42), .12)
        T = ein(P["brust"] - P["bauch"])
        v = ein(np.cross(T, V3(-1, 0, 0)))                      # quer zum Rumpf, zur Bauchseite
        v = v if v @ (P["maul"] - P["brust"]) > 0 else -v
        for s in (-1, 1):
            d = smin(d, ell(p, P["brust"] + V3(s * .20, 0, 0) + T * .04, V3(.20, .36, .30)), .06)
            d = smin(d, ell(p, P["brust"] + V3(s * .13, 0, 0) + v * .28 - T * .06, V3(.15, .24, .19)), .04)
            for i in range(3):                                    # Rippen, nur angedeutet
                o = P["bauch"] * (.8 - .2 * i) + P["brust"] * (.2 + .2 * i)
                d = smin(d, kapsel(p, o + V3(s * .33, 0, 0) - v * .10, o + V3(s * .26, 0, 0) + v * .24, .045), .10)
        H = P["hals"]
        q = p * V3(1.45, 1, 1)
        d = smin(d, smin(kapsel(q, H[0], H[1], .46, .34), kapsel(q, H[1], H[2], .34, .225), .10) / 1.15, .12)
        for s in (-1, 1):                                         # Halsmuskel
            d = smin(d, kapsel(p, H[0] + V3(s * .20, -.05, 0) + v * .10, H[2] + V3(s * .085, -.10, 0), .070, .035), .06)
        t = P["maul"] - H[-1]
        L = np.linalg.norm(t)
        t = t / L
        n = V3(0, -t[2], t[1])
        n = n if n @ (P["ohr"] - H[-1]) > 0 else -n
        o, m = H[-1] + n * .03, P["maul"]
        k = kapsel(p, o, m + n * .012 - t * .03, .150, .082)
        k = smin(k, ell(p, P["ganasche"], V3(.110, .185, .185)), .06)
        w = self.offen                                            # Unterkiefer schwenkt vom Kiefergelenk weg
        kg = P["ganasche"] - n * .02
        ku = m - n * (.055 + .13 * w) - t * (.07 + .04 * w)
        k = smin(k, kapsel(p, kg, ku, .100, .056), .05)
        k = smin(k, ell(p, ku - n * .008, V3(.054, .046, .054)), .02)
        k = smin(k, kapsel(p, m + n * .024 - t * .06, m + n * .012 + t * .030, .088, .074), .03)
        if w:                                                     # Maulspalt mit Zähnen und Zunge
            sp = kapsel(p, m - n * (.045 + .05 * w) + t * .06, m - n * (.045 + .03 * w) - t * .26, .038 * w + .012, .012)
            k = smax(k, -np.maximum(sp, np.abs(p[:, 0]) - .075), .010)
            k = smin(k, kapsel(p, m - n * (.055 + .085 * w) - t * .03, m - n * (.050 + .05 * w) - t * .26, .022, .028), .01)
        for s in (-1, 1):
            e = o * .66 + m * .34
            k = smin(k, kapsel(p, e + V3(s * .088, 0, 0) + n * .035 - t * .04, e + V3(s * .070, 0, 0) - n * .01 + t * .22, .030, .016), .025)
            k = smax(k, -ell(p, e + V3(s * .150, 0, 0) + n * .040 + t * .0, V3(.050, .044, .062)), .016)
            k = smin(k, ell(p, e + V3(s * .118, 0, 0) + n * .040 + t * .0, V3(.034, .034, .040)), .004)
            k = smin(k, kapsel(p, e + V3(s * .126, 0, 0) + n * .088 - t * .05, e + V3(s * .124, 0, 0) + n * .080 + t * .05, .021), .012)
            k = smax(k, -ell(p, m + V3(s * .080, 0, 0) + n * .036 + t * .030, V3(.036, .036, .040)), .010)
            r, z = P["ohr"], ein(P["ohr"] - H[-1])
            oh = smin(kapsel(p, r + V3(s * .055, 0, 0) - z * .24, r + V3(s * .070, 0, 0) - z * .09, .046, .044), kapsel(p, r + V3(s * .070, 0, 0) - z * .09, r + V3(s * .062, 0, 0) + z * .02, .044, .008), .02)
            k = smin(k, smax(oh, -kapsel(p, r + V3(s * .074, 0, 0) - z * .13 + t * .055, r + V3(s * .066, 0, 0) + t * .035, .026, .006), .008), .025)
        d = smin(d, k, .055)
        for nm in ("vr", "vl"):
            A = P[nm]
            b = kapsel(p, A[0], A[1], .190, .088)
            b = smin(b, kapsel(p, A[1], A[2], .086, .058), .04)
            b = smin(b, kapsel(p, A[0] * .55 + A[1] * .45, A[1] * .85 + A[0] * .15, .125, .070), .05)
            b = smin(b, ell(p, A[1], V3(.080, .095, .095)), .03)
            fe, hu = A[2], A[3]
            z = ein(hu - fe)
            b = smin(b, ell(p, fe, V3(.070, .076, .078)), .025)
            b = smin(b, kapsel(p, fe, hu - z * .02, .056, .064), .02)
            # Schwimmhaut als gezackte Flosse hinter Fessel und Röhrbein, wie an den Vorbildern
            h = ein(np.cross(ein(A[2] - A[1]), V3(1, 0, 0)))
            h = h if h @ (P["bauch"] - A[1]) > 0 else -h
            for i in range(4):
                c = A[1] * (.75 - .25 * i) + fe * (.25 + .25 * i)
                b = smin(b, kapsel(p * V3(1.8, 1, 1), c * V3(1.8, 1, 1), (c + h * .13 + z * .12) * V3(1.8, 1, 1), .075, .022) / 1.4, .035)
            b = smin(b, smax(kapsel(p, hu - z * .045, hu + z * .09, .072, .112), (p - hu) @ z - .045, .012), .012)
            d = smin(d, b, .075)
        # Mähne: volle Büschel vom Kamm, sie fallen seitlich am Hals herab und schwingen nach hinten aus
        K = ein(H[2] - H[0])
        ru = V3(0, -K[2], K[1])
        ru = ru if ru @ v < 0 else -ru
        for i in range(15):
            f = i / 14.0
            c = H[0] * (1 - f) ** 2 + H[1] * 2 * f * (1 - f) + H[2] * f * f
            r = np.interp(f, [0, .5, 1], [.44, .34, .22])
            c = c + ru * r * .92
            for s in (-1, 1):
                l = (.90 + .22 * math.sin(i * 1.9 + s + ph[0])) * float(np.interp(f, [0, .5, .85, 1], [.75, .95, .62, .40]))
                br = r / 1.45
                w1, w2 = .05 * math.sin(i * 2.2 + ph[1]), .09 * math.sin(i * 1.3 + ph[2])
                a0, a1 = c + V3(s * .02, .03, 0), c + ru * .02 + V3(s * (br * .62 + .02), -.06 * l, 0)
                a2 = c - ru * (r * .30 + w1) + V3(s * (br * 1.02 + .04), -.23 * l, 0)
                a3 = c - ru * (r * .28 + w2) + V3(s * (br * 1.10 + .06), -.42 * l, 0)
                a4 = c - ru * (r * .12 + 1.6 * w2) + V3(s * (br * 1.14 + .08), -.54 * l, 0)

                def lock(e, A=(a0, a1, a2, a3, a4), i=i):
                    la, wi = laengs(e, A[1], A[3])
                    return kette(e, A, [.050, .062, .056, .036, .008], .03) - .010 * straehne(wi * 5 + 3 * la + i)
                d = dazu(d, p, (a0, a1, a2, a3, a4), .07, .010, lock)
        for j in (-1, 0, 1):
            d = smin(d, kette(p, [o - t * .06 + V3(j * .03, 0, 0), o + n * .13 + t * .04 + V3(j * .04, 0, 0), o + n * .11 + t * .20 + V3(j * .06, 0, 0)], [.042, .038, .010], .02), .012)
        return d


def schweif(p, P, r0, ph=0.0, flosse=.30, dreh=(0, 0, 1)):
    """Fischschwanz mit Schuppenreihen, Rückenkamm und zweiteiliger Flosse, entlang der Punkte P"""
    n = len(P) - 1
    d, u, w = None, None, None
    for i in range(n):
        ra, rb = r0 * (1 - .80 * i / n), r0 * (1 - .80 * (i + 1) / n)
        e = kapsel(p, V3(*P[i]), V3(*P[i + 1]), ra, rb)
        t, a = laengs(p, P[i], P[i + 1])
        t = i + np.clip(t, 0, 1)
        if d is None:
            d, u, w = e, t, a
        else:
            na = e < d
            u, w, d = np.where(na, t, u), np.where(na, a, w), smin(d, e, .05)
    z = u * 5.0
    ro = np.floor(z)
    sc = np.abs(np.mod(w * 1.6 + .5 * np.mod(ro, 2), 1) - .5) * 2
    d = d - .13 * r0 * np.clip(1.15 * np.mod(z, 1) - .8 * sc ** 2, 0, 1)
    e, t = V3(*P[-1]), ein(V3(*P[-1]) - V3(*P[-2]))
    q = ein(np.cross(t, V3(*dreh)))
    b = np.cross(t, q)
    for s in (-1, 1):
        ri = ein(t * .75 + q * s * .62)
        o = e + ri * flosse * .55
        l, x, y = (p - o) @ ri, (p - o) @ np.cross(b, ri), (p - o) @ b
        f = np.sqrt((l / (flosse * .62)) ** 2 + (x / (flosse * .30)) ** 2)
        y = y - .25 * flosse * np.clip(l / flosse, 0, 1) ** 2
        fl = np.maximum((f - 1) * flosse * .30, np.abs(y) - .10 * flosse * (1 - .55 * np.clip(f, 0, 1)) - .018 * flosse * np.sin(x / flosse * 46 + ph))
        d = smin(d, fl * .8, .02)
    return d


def fels(p, c, r, seed=0, h=1.0):
    ph = np.random.default_rng(seed).uniform(0, 6.28, 5)
    d = ell(p, V3(*c), V3(*r))
    x, y, z = p[:, 0] / h, p[:, 1] / h, p[:, 2] / h
    return d - h * (.050 * np.sin(x * 6.5 + ph[0]) * np.sin(y * 7 + ph[1]) * np.sin(z * 6 + ph[2]) + .030 * np.abs(np.sin(x * 9 + 6 * y + ph[3])) + .016 * np.abs(np.sin(y * 19 + 8 * z + ph[4])))


def woge(p, c, R, breite, sinn=1, ph=0.0):
    """überschlagende Welle: Walze um c in der xy-Ebene, Kamm rollt nach +x*sinn ein; tiefe Wasserzüge folgen der Krümmung"""
    x, y, z = (p[:, 0] - c[0]) * sinn, p[:, 1] - c[1], p[:, 2] - c[2]
    r, a = np.maximum(np.hypot(x, y), 1e-6), np.arctan2(y, x)
    a = (a + 2.2) % (2 * math.pi)                               # 0 = unten innen, wächst über außen nach oben
    kk = .20
    best = None
    for um in (0, 1):
        th = np.clip(a + 2 * math.pi * um, 0, 9.0)
        q = R * np.exp(-kk * th)
        dx, dy = r * np.cos(a) - q * np.cos(th), r * np.sin(a) - q * np.sin(th)
        e = np.hypot(dx, dy) - (.085 * R * 2 * np.exp(-kk * th) + .015)
        best = e if best is None else np.minimum(best, e)
    zz = z + .10 * R * np.sin(a * 1.5 + ph)
    best = best - .055 * R * falte(zz / R * 11 + 1.2 * np.sin(a + ph) + ph) * .7
    return smax(best, np.abs(z) - breite / 2 - .06 * R * np.sin(a * 2 + ph), .04)


# --------------------------------------------------------------------------------------------------------------------------- Laub
def kurve(P, n):
    """Catmull-Rom durch P, n Punkte in gleichem Abstand"""
    P = np.asarray(P, float)
    Q = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]
    o = []
    for i in range(1, len(Q) - 2):
        t = np.linspace(0, 1, 24, endpoint=i == len(Q) - 3)[:, None]
        a, b, c, d = Q[i - 1:i + 3]
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    o = np.concatenate(o)
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]
    return np.stack([np.interp(np.linspace(0, l[-1], n), l, o[:, i]) for i in range(3)], 1)


def blaetter(O, D, N, l, w, bogen=.18, rippe=.10, dick=.05):
    """geschlossene Blätter: O Ansatz, D Richtung, N Oberseite, l Länge, w halbe Breite. Gibt Ecken (n, 3, 3) und Normalen zurück"""
    n = len(O)
    l, w = np.broadcast_to(l, n)[:, None], np.broadcast_to(w, n)[:, None]
    D = D / np.linalg.norm(D, axis=1, keepdims=True)
    N = N - D * (N * D).sum(1, keepdims=True)
    N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    Q = np.cross(D, N)
    a = O
    li, re = O + D * l * .42 + Q * w, O + D * l * .42 - Q * w
    mi = O + D * l * .48 - N * l * rippe * .5
    sp = O + D * l - N * l * bogen
    un = mi - N * l * dick
    # eine Normale je Blatthälfte und eine für die Unterseite: 13 statt 24 Ecken je Blatt
    halb = []
    for x, y in ((li, mi), (mi, re)):
        g = np.cross(x - a, y - a) + np.cross(sp - x, sp - y) * -1.0
        g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12)
        g = g * np.where((g * N).sum(1) < 0, -1.0, 1.0)[:, None] * .6 + N * .4
        halb.append(g / np.linalg.norm(g, axis=1, keepdims=True))
    E, M = [], []
    for F, m in (((a, li, mi), halb[0]), ((li, sp, mi), halb[0]), ((a, mi, re), halb[1]), ((mi, sp, re), halb[1]), ((a, un, li), -N), ((li, un, sp), -N), ((a, re, un), -N), ((re, sp, un), -N)):
        F = np.stack(F, 1)
        f = (np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]) * m).sum(1) < 0
        F[f] = F[f][:, [0, 2, 1]]
        E.append(F)
        M.append(np.repeat(m[:, None], 3, 1))
    return np.concatenate(E), np.concatenate(M)


def gewinde(P, r, seed, dichte=150, l=.17, haengt=.35):
    """Laubgewinde entlang P: Blätter in Büscheln, nach außen und in Laufrichtung geneigt. r: Halbmesser je Stützpunkt"""
    g = np.random.default_rng(seed)
    n0 = 200
    K = kurve(P, n0)
    ges = np.linalg.norm(np.diff(K, axis=0), axis=1).sum()
    R = np.interp(np.linspace(0, 1, n0), np.linspace(0, 1, len(r)), r)
    T = np.gradient(K, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    b = max(int(ges * dichte / 4), 4)                          # Büschel zu vier Blättern
    i = np.minimum((np.sort(g.uniform(0, 1, b)) * n0).astype(int), n0 - 1)
    v = g.normal(size=(b, 3))
    v -= T[i] * (v * T[i]).sum(1, keepdims=True)
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    o = K[i] + v * R[i][:, None] * .55
    O, D, N, Lg = [], [], [], []
    q = np.cross(T[i], v)
    for j in range(4):
        w = (j - 1.5) * .55 + g.normal(0, .15, b)
        d = v * .75 + T[i] * (.55 * np.cos(w))[:, None] + q * (.95 * np.sin(w))[:, None] + V3(0, -haengt, 0) + g.normal(0, .12, (b, 3))
        O.append(o)
        D.append(d)
        N.append(v + T[i] * -.3 + g.normal(0, .15, (b, 3)))
        Lg.append(l * g.uniform(.75, 1.25, b))
    Lg = np.concatenate(Lg)
    return blaetter(np.concatenate(O), np.concatenate(D), np.concatenate(N), Lg, Lg * .24)


def netzflaeche(G, N, dick):
    """Ecken und Normalen einer geschlossenen dünnen Haut über dem Punktgitter G mit Außennormalen N; am Rand laufen beide Seiten zusammen"""
    a, b = G.shape[:2]
    r = lambda n: (1 - np.abs(np.linspace(-1, 1, n)) ** 8)
    h = (r(a)[:, None] * r(b)[None])[..., None] * dick
    E, M = [], []
    for s in (1, -1):
        Q = G + N * h * s * .5
        z = lambda X, i, j: X[i:a - 1 + i, j:b - 1 + j].reshape(-1, 3)
        for K in (((0, 0), (0, 1), (1, 1)), ((0, 0), (1, 1), (1, 0))):
            E.append(np.stack([z(Q, *c) for c in K], 1))
            M.append(np.stack([z(N * s, *c) for c in K], 1))
    return np.concatenate(E), np.concatenate(M)


def tuch(P, W, N0, f, n=5, amp=.07, ph=0.0, haeng=.05, m=(38, 32), dick=.024, auf=0.0):
    """Gewandbahn als Faltennetz entlang P: W halbe Breiten, N0 Außenrichtung je Stützpunkt, n Falten, amp Faltentiefe, haeng Abfall zu den Rändern,
    auf: Faltentiefe wächst längs der Bahn. f: Feinheit der Stufe"""
    z = {1: 1.0}.get(f, .52 if f > .3 else .27)
    a, b = max(int(m[0] * z), 6), max(int(m[1] * z), 6)
    K = kurve(P, a)
    u, s = np.linspace(0, 1, a), np.linspace(-1, 1, b)
    v = np.linspace(0, 1, len(P))
    w = np.interp(u, v, W)[:, None]
    o = np.stack([np.interp(u, v, np.asarray(N0, float)[:, i]) for i in range(3)], 1)
    T = np.gradient(K, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    q = np.cross(T, o)
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    o = np.cross(q, T)
    U, X = np.meshgrid(u, s, indexing="ij")
    # ungleiche Falten: Abstand wechselt quer, einzelne Falten laufen aus, andere gabeln sich; dazwischen bleibt Stoff glatt
    Y = X + .20 * np.sin(2.6 * X + ph) + .10 * np.sin(5.1 * X + 2 * ph) + (.16 * np.sin(U * 3.1 + ph) + .05 * np.sin(U * 8 + 2 * X + ph)) * (1 - X ** 2)
    f1 = math.pi * .5 * n * Y + ph
    nr = np.floor(f1 / math.pi + .5)
    lauf = .5 + .5 * np.sin(nr * 2.4 + ph * 3 + U * (2.2 + np.sin(nr * 1.7)))
    f2 = math.pi * .5 * (n * 1.7) * (Y + .22 * U * math.cos(ph)) + ph * 3
    grob = np.exp(-(np.sin(f1) / .42) ** 2) * (.45 + .85 * lauf)                     # schmale runde Rücken, weite Mulden
    fein = np.exp(-(np.sin(f2) / .35) ** 2) * (1 - lauf) * .45
    h = grob + fein - .35
    quer = .20 * np.sin(U * 13 + 3.5 * X + ph) * np.exp(-((X - .4 * math.sin(ph)) / .45) ** 2)       # Stauchfalten
    e = amp * (1 - auf + auf * 1.6 * U) * np.minimum(1, 2.6 * (1.04 - np.abs(X)))
    G = K[:, None] + q[:, None] * (w * (X + .05 * np.sin(2 * f1)))[..., None] + o[:, None] * (e * (h + quer) - haeng * X ** 2 * (w / max(W)))[..., None]
    N = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    if (N * o[:, None]).sum(2).mean() < 0:
        N = -N
    return netzflaeche(G, N, dick)


def laubkern(p, P, r, ph=0.0):
    """Zweigwerk im Inneren eines Gewindes, damit zwischen den Blättern keine Luft bleibt"""
    d = kette(p, P, [a * .62 for a in r], .05)
    return d - .030 * np.sin(p[:, 0] * 34 + ph) * np.sin(p[:, 1] * 31 + 1) * np.sin(p[:, 2] * 33 + 2)
