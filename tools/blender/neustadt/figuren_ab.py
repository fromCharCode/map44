"""Figurengruppen der beiden Brunnen am Albertplatz (Robert Diez, 1894) als Abstandsfelder, in Metern.

Belegt: Anordnung, Haltung und Größe. Die Gelenkpunkte stammen aus einem Rundgang mit acht bis vierzehn Fotos je Brunnen, deren Standorte
gemeinsam gelöst wurden (Restfehler im Mittel etwa 3 cm). Ursprung ist die Brunnenmitte in Platzhöhe, x Osten, -z Norden.
Angenommen: verdeckte Gliedmaßen, die Rückseiten zum Schalenhals hin, Zahl und Lauf der Haarsträhnen, kleines Getier am Plattenrand.
Abweichung vom Original: Frauen und Kinder tragen ein geschlossenes Gewand, Männer ein Tuch um die Hüfte.
"""
import math
import numpy as np
from figuren import V3, smin, smax, grat
from leiblib import *

FIG = {}


def pol(r, az, y):
    """Punkt aus Halbmesser, Himmelsrichtung (Grad von Norden über Osten) und Höhe"""
    a = math.radians(az)
    return V3(r * math.sin(a), y, -r * math.cos(a))


def boden(r):
    """Oberfläche des Wellenhügels über der Bronzeplatte"""
    return np.interp(r, [0, .62, .72, .90, 1.20, 1.60, 1.86, 2.0], [2.40, 2.36, 1.90, 1.52, 1.22, 1.04, .955, .90])


class Huegel:
    """Wellen, auf denen die Gruppen liegen: Strudel, die sich um den Schalenhals hochdrehen"""

    def __init__(self, seed, sturm):
        self.ph, self.st = np.random.default_rng(seed).uniform(0, 6.28, 8), sturm
        self.lo, self.hi = V3(-1.96, .90, -1.96), V3(1.96, 2.42, 1.96)

    def __call__(self, p):
        r, a, ph = np.hypot(p[:, 0], p[:, 2]), np.arctan2(p[:, 0], -p[:, 2]), self.ph
        w = a * 7 + 9 * np.log(np.maximum(r, .3)) * (1 if self.st else .6) + ph[0]
        f = grat(w + .8 * np.sin(3 * a + ph[1])) * .55 + grat(w * 2.0 + 14 * r + ph[2]) * .30 + grat(a * 23 - 11 * r + ph[3]) * .15
        ab = np.clip((1.93 - r) / .25, 0, 1) * np.clip((2.42 - p[:, 1]) / .1, 0, 1)
        h = boden(r) + (.10 if self.st else .06) * f * ab
        d = (p[:, 1] - h) * .62
        return np.maximum(np.maximum(d, r - 1.90), .905 - p[:, 1])


def unter(p):
    """alles, was tief im Hügel steckt, fällt weg"""
    r = np.hypot(p[:, 0], p[:, 2])
    return np.where(r < 1.88, (boden(r) - .10 - p[:, 1]) * .6, -1.0)


def muschel_(p, a, b, R, rippen=9, welle=.10):
    """gedrehtes Schneckenhaus von der Mündung a zur Spitze b"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    e = b - a
    l = np.linalg.norm(e)
    t = np.clip((p - a) @ e / (l * l), 0, 1)
    v = p - a - t[:, None] * e
    r = np.interp(t, np.linspace(0, 1, len(R)), R)
    x = eins(np.cross(e, UP))
    w = np.arctan2(v @ x, v @ np.cross(x, e / l))
    st = np.abs(((t ** .8 * rippen + w / 6.283) % 1) - .5) * 2
    return (np.linalg.norm(v, axis=1) - r * (1 + welle * (1 - st ** 3) - welle * .5)) * .8


def ellipse(p, c, A, r):
    """Ellipsoid mit Achsen A (Zeilen)"""
    return ell((p - np.asarray(c, float)) @ np.asarray(A).T, V3(0, 0, 0), V3(*r))


def bein(p, hu, kn, an, ze, G):
    d = smin(kapsel(p, hu, kn, .070 * G, .046 * G), ell(p, np.asarray(kn, float), V3(.045, .045, .045) * G), .02 * G)
    d = smin(d, kapsel(p, kn, an, .044 * G, .025 * G), .018 * G)
    return smin(d, fuss(p, an, ze, G), .010 * G)


def stachelkranz(p, R, c, g, n=17, seed=0, lang=.050):
    """Kranz aus spitzen Blättern um den Kopf c mit Achsen R; die Blätter stehen kreuz und quer, nicht wie Kronenzacken"""
    q = (p - np.asarray(c, float)) @ R.T / g
    rng = np.random.default_rng(seed)
    d = np.full(len(p), 9.0)
    for i in range(n):
        a = 6.283 * i / n + rng.uniform(-.2, .2)
        o = V3(.056 * math.sin(a), .030 + rng.uniform(-.008, .012), -.054 * math.cos(a) + .006)
        b = a + rng.uniform(-.9, .9)
        e = o + eins(V3(math.sin(b), rng.uniform(-.1, 1.1), -math.cos(b))) * lang * rng.uniform(.7, 1.25)
        m = (o + e) / 2
        d = smin(d, np.minimum(kapsel(q, o, m, .010, .0135), kapsel(q, m, e, .0135, .004)), .006)
    return d * g


# ================================================================ Stürmische Wogen
def _hornblaeser():
    """Triton mit Schneckenhorn, den Arm vor den Augen; neben ihm steigt ein großer Fisch auf, davor kauert ein Meerkind"""
    N = V3(-.53, 2.77, 1.35)
    T = Leib(1, 1.95, (-.42, 2.18, 1.29), (-.76, 2.79, 1.32), (-.31, 2.77, 1.38), (-.43, 2.87, 1.60), (-.16, -.75, .80), oben=(0, .8, .6),
             armr=((-1.09, 2.80, 1.21), (-1.17, 2.52, 1.35)), arml=((.0, 2.84, 1.56), (-.30, 2.78, 1.80)), kleid='schurz', bauch=.02, ruecken=((-.4, .2, .9), (.1, .9, .5)))
    fi, zae = [(.07, 2.50, 1.30), (.09, 2.23, 1.23), (.19, 1.87, 1.20), (.05, 1.50, 1.28), (-.42, 1.36, 1.02), (-.80, 1.42, .80)], []
    oz, uz = V3(.07, 2.60, 1.40), V3(-.25, 2.46, 1.34)

    def fisch(p):
        d = schweif(p, fi, [.15, .26, .235, .21, .16, .09], .085, .008, .8)
        d = smin(d, kapsel(p, V3(.10, 2.32, 1.27), oz, .19, .055), .05)
        d = smin(d, kapsel(p, V3(.02, 2.26, 1.28), uz, .17, .050), .05)
        d = smax(d, -kapsel(p, V3(.02, 2.36, 1.32), (oz + uz) / 2 + V3(0, .10, .03), .030, .135), .02)
        for i in range(7):                                       # Zähne auf beiden Kieferrändern
            t = i / 6
            for e, s in ((oz, -1), (uz, 1)):
                a = V3(.02, 2.38, 1.40) * (1 - t) + (e + V3(0, .02, .02)) * t
                d = smin(d, kapsel(p, a, a + V3(-.035 * -s, .035, .0), .012, .002), .004)
        for s, z in ((1, 1.0), (-1, 0)):                         # Auge
            if z:
                d = smin(d, ell(p, V3(.10, 2.41, 1.475), V3(.045, .045, .030)), .012)
                d = smax(d, -ell(p, V3(.10, 2.41, 1.515), V3(.018, .018, .02)), .006)
        k = V3(.22, 2.10, 1.43)
        d = smin(d, faecher(p, k, [(.02, 1.92, 1.52), (.05, 1.78, 1.50), (.14, 1.72, 1.47)]), .012)
        return smin(d, faecher(p, V3(.40, 2.0, 1.18), [(.50, 2.22, 1.10), (.58, 2.0, 1.12), (.52, 1.8, 1.18)]), .012)
    horn = lambda p: smin(muschel_(p, (-1.20, 2.40, 1.37), (-.54, 2.27, 1.51), [.10, .155, .150, .115, .080, .050, .026, .010], 8), haut(p, [(-1.32, 2.52, 1.30), (-1.36, 2.40, 1.40), (-1.24, 2.27, 1.44)], [(-1.12, 2.50, 1.34), (-1.12, 2.40, 1.45), (-1.08, 2.30, 1.42)], .020), .03)
    K = Leib(2, 1.42, (-.72, 1.40, 1.36), (-.55, 1.36, 1.77), (-.31, 1.36, 1.55), (-.32, 1.27, 1.84), (.30, -.85, .45), oben=(.5, .5, .7), armr=((-.52, 1.18, 1.82), (-.39, 1.07, 1.72)), arml=((-.10, 1.28, 1.56), (.08, 1.22, 1.52)),
             beinr=((-.80, 1.14, 1.44), (-1.02, 1.10, 1.18), (-1.12, 1.08, 1.08)), beinl=((-.55, 1.15, 1.22), (-.78, 1.12, 1.0)), art='kind', kleid='kittel', kopfg=1.35, haende=(False, False), beckenx=(-.74, 0, .67), saum=.75)
    return Szene([
        teil(T, .02), zug([(-.42, 2.14, 1.30), (-.27, 1.85, 1.40), (-.12, 1.58, 1.40), (-.45, 1.48, 1.12), (-.85, 1.50, .92)], [.165, .205, .215, .17, .08], .04, schuppe=.0),
        flaeche_(lambda p: faecher(p, V3(-.34, 2.08, 1.47), [(-.36, 1.60, 1.60), (-.25, 1.58, 1.66), (-.14, 1.63, 1.68), (-.04, 1.72, 1.67)], .018, .022), [(-.36, 1.58, 1.4), (.0, 2.1, 1.7)], .015),
        flaeche_(fisch, [(-.95, 1.2, .7), (.6, 2.72, 1.6)], .008, .1), flaeche_(horn, [(-1.36, 2.2, 1.25), (-.5, 2.6, 1.6)], .006, .08),
        teil(K, .02),
        flaeche_(lambda p: haut(p, [(-.62, 1.86, 1.0), (-.85, 1.80, 1.0), (-1.05, 1.62, .95)], [(-.55, 1.55, 1.15), (-.75, 1.45, 1.2), (-.95, 1.38, 1.15)], .018, .020), [(-1.1, 1.35, .9), (-.5, 1.9, 1.25)], .015),
        flaeche_(lambda p: schopf(p, T.R, T.ko, 2.15, .02, 1.0, .016), [T.ko - .16, T.ko + .16], .01),
        flaeche_(lambda p: straehnen(p, [[V3(-.43, 2.97, 1.62) + V3(math.sin(a) * .07, 0, math.cos(a) * .07), V3(-.43, 2.90, 1.65) + V3(math.sin(a) * .15, 0, math.cos(a) * .13), V3(-.43, 2.76, 1.68) + V3(math.sin(a) * .15, 0, math.cos(a) * .12)] for a in (-1.6, .8, 1.6)], .026, .008), [(-.6, 2.7, 1.45), (-.25, 3.0, 1.82)], .012),
    ], unter)


def _seereiter():
    """Reiter mit Muschelhelm auf dem Seepferd, unter dessen Schwimmhufen ein gestürzter Triton liegt; Rochen, Krake und Meerkind"""
    R = Leib(3, 1.95, (-.95, 2.36, -.83), (-1.30, 2.79, -.70), (-1.18, 2.83, -.20), (-1.37, 3.08, -.36), (-.55, -.10, .83), armr=((-.98, 2.62, -1.11), (-.74, 2.48, -1.36)), arml=((-.98, 2.66, .07), (-1.17, 2.55, -.04)),
             beinr=((-1.46, 1.95, -.85), (-1.06, 1.70, -1.24), (-1.08, 1.48, -1.32)), beinl=((-.45, 2.16, -1.12), (-.05, 2.10, -1.44), (.13, 1.98, -1.59)), beckenx=(-.5, 0, -.86), ruecken=((-.6, .6, -.4), (-.5, .8, 0)), haar='lang')
    ko = R.ko
    L = Leib(4, 2.0, (-1.36, 1.46, .02), (-1.50, 1.56, .76), (-1.04, 1.66, .83), (-1.13, 1.58, 1.04), (.05, -.55, .83), oben=(0, .8, .5), armr=((-1.40, 1.33, 1.02), (-1.0, 1.52, 1.32)), arml=((-.80, 1.55, 1.0),), kleid='schurz', bauch=-.02)

    def pferd(p):
        q = (p - V3(0, 0, 0))
        d = schlauch(p, [(-1.42, 1.90, .02), (-1.30, 1.88, -.30), (-1.0, 1.80, -.80), (-.52, 1.66, -1.10), (.0, 1.45, -1.02)], [.27, .34, .41, .37, .22])[0]
        d = d - .005 * np.sin(q[:, 0] * 46 + 5 * np.sin(q[:, 2] * 9)) * np.sin(q[:, 1] * 60 + 6 * np.sin(q[:, 0] * 11)) * np.sin(q[:, 2] * 38)
        ha, s, u, v = schlauch(p, [(-1.20, 2.02, -.30), (-1.32, 2.22, .02), (-1.40, 2.40, .36)], [.30, .225, .145])
        d = smin(d, ha, .10)
        a, b = V3(-1.40, 2.40, .44), V3(-1.55, 2.22, 1.02)       # Kopf
        k = smin(ell(p, a + (b - a) * .12, V3(.105, .140, .150)), kapsel(p, a + (b - a) * .20, a + (b - a) * .84, .112, .084), .05)
        k = smin(k, ell(p, V3(-1.41, 2.255, .56), V3(.088, .135, .125)), .04)                                 # Ganasche
        k = smin(k, kapsel(p, V3(-1.45, 2.21, .62), V3(-1.525, 2.120, .95), .078, .052), .03)           # Unterkiefer
        k = smin(k, ell(p, V3(-1.545, 2.232, 1.00), V3(.080, .078, .085)), .05)                               # Nüstern und Oberlippe
        k = smin(k, kapsel(p, a + V3(-.02, .06, .06), b + V3(0, .035, -.10), .038, .026), .04)               # Nasenrücken
        k = smax(k, -kapsel(p, V3(-1.62, 2.165, .84), V3(-1.60, 2.150, 1.12), .008, .020), .010)          # Maulspalte
        for s in (-1, 1):
            n = eins(np.cross(b - a, UP)) * s
            k = smax(k, -ell(p, V3(-1.560, 2.262, 1.055) + n * .052, V3(.022, .020, .024)), .010)
            k = smin(k, np.maximum(ell(p, V3(-1.560, 2.262, 1.050) + n * .050, V3(.034, .032, .034)), -ell(p, V3(-1.563, 2.262, 1.060) + n * .054, V3(.024, .022, .028))), .008)
            e = V3(-1.445, 2.40, .60) + n * .092
            k = smax(k, -ell(p, e + n * .02, V3(.040, .030, .046)), .015)
            k = smin(k, ell(p, e, V3(.030, .026, .034)), .008)
            k = smin(k, kapsel(p, e + V3(.01, .044, -.04), e + V3(-.02, .030, .05), .020, .014), .012)
            k = smin(k, kapsel(p, V3(-1.45, 2.32, .66) + n * .075, V3(-1.53, 2.24, .92) + n * .05, .016, .012), .02)
            o = V3(-1.38, 2.49, .38) + n * .060
            k = smin(k, np.minimum(kapsel(p, o, o + V3(.0, .075, -.03) + n * .02, .030, .036), kapsel(p, o + V3(.0, .075, -.03) + n * .02, o + V3(-.01, .165, -.03) + n * .03, .036, .006)), .014)
        d = smin(d, k, .05)
        for A, r in (([(-1.40, 1.86, -.02), (-1.62, 1.75, .24), (-1.74, 1.58, .58)], [.17, .105, .062]), ([(-1.12, 1.96, .10), (-1.20, 2.0, .60), (-1.17, 2.05, 1.0)], [.15, .095, .055])):
            d = smin(d, schlauch(p, A, r)[0], .05)
        return d
    maehne = []
    for i in range(26):
        t = (i + .5) / 26
        a = V3(-1.40, 2.42, .38) * (1 - t) + V3(-1.21, 2.06, -.28) * t
        r = .150 * (1 - t) + .285 * t
        ob, au, zu = eins(V3(.05, .85, -.52)), eins(V3(-1, .10, .10)), eins(V3(.2, -.45, -.85))
        l = 1.0 + .35 * math.sin(i * 2.4)
        P = [a + ob * (r + .02)]
        for j, w in enumerate((.75, 1.35, 1.85, 2.2)):
            w *= l * (.85 if i % 2 else 1.05)
            P.append(a + (ob * math.cos(w) + au * math.sin(w)) * (r + .035 + .012 * j * (i % 3)) + zu * (.05 + .085 * j * j ** .4))
        maehne.append(P)
    maehne += [[V3(-1.40, 2.55, .42), V3(-1.50, 2.52, .52), V3(-1.55, 2.42, .56), V3(-1.55, 2.28, .55)], [V3(-1.38, 2.55, .44), V3(-1.45, 2.55, .58), V3(-1.50, 2.48, .68)]]

    def helm(p):
        q = (p - ko) @ R.R.T / 2.05
        d = np.maximum(ell(q, V3(0, .030, .006), V3(.066, .060, .074)), .012 - q[:, 1] - .15 * q[:, 2])
        a = np.arctan2(q[:, 0], -q[:, 2])
        r = np.hypot(q[:, 0], q[:, 2])
        kr = np.maximum(np.abs(q[:, 1] - .022 - .012 * np.cos(4 * a) - .25 * np.maximum(0, r - .06)) - .006, r - .098 - .010 * np.cos(4 * a + 1))
        d = smin(d, kr, .008)
        for i, (x, y, z, l) in enumerate(((0, .085, 0, .055), (.035, .078, -.02, .035), (-.035, .078, -.015, .035), (.02, .078, .04, .04), (-.03, .075, .045, .035), (.0, .072, -.05, .025))):
            d = smin(d, kapsel(q, V3(x, y - .012, z), V3(x * 1.6, y + l, z * 1.5), .020, .004), .014)
        return d * 2.05
    haar = [[ko + V3(math.sin(a) * .11, -.02, math.cos(a) * .11), ko + V3(math.sin(a) * .18, -.10, math.cos(a) * .17), ko + V3(math.sin(a + .3) * .19, -.17, math.cos(a + .3) * .17), ko + V3(math.sin(a + .2) * .24, -.20, math.cos(a + .2) * .22)] for a in (.2, .9, 1.6, 2.2, 2.9, 5.6)]
    umh = lambda p: haut(p, [(-1.22, 2.90, -.58), (-.98, 2.90, -.90), (-.70, 2.82, -1.14), (-.34, 2.67, -1.38)], [(-1.02, 2.80, -.34), (-.76, 2.62, -.62), (-.66, 2.48, -.92), (-.40, 2.40, -1.18)], .024, .024)
    schlange = [[V3(-.80, 2.50, -1.30), V3(-.66, 2.46, -1.42), V3(-.52, 2.52, -1.50), V3(-.40, 2.44, -1.56), V3(-.26, 2.46, -1.60)], [V3(-.72, 2.42, -1.40), V3(-.60, 2.36, -1.50), V3(-.44, 2.38, -1.52), V3(-.36, 2.32, -1.60)], [V3(-.78, 2.55, -1.34), V3(-.66, 2.62, -1.42), V3(-.54, 2.60, -1.46), V3(-.50, 2.70, -1.46)]]
    rng = np.random.default_rng(5)

    def krake(p):
        c = V3(-1.60, 1.16, .66)
        d = ell(p, c, V3(.11, .10, .16)) - .008 * np.sin(p[:, 0] * 70) * np.sin(p[:, 2] * 70)
        for i, w in enumerate((-2.7, -2.0, -1.45, -.95, -.35, .3, 1.0, 1.9)):
            P = [c]
            r0, a0 = 1.72, math.atan2(-c[0], c[2])               # Winkel um die Brunnenmitte: Süden 0, Westen 90 Grad
            for j in range(1, 7):
                l = j * .082
                q = c + V3(-math.cos(w) * l * .75, 0, math.sin(w) * l * 1.2) + V3(math.sin(w), 0, math.cos(w)) * .055 * math.sin(j * 1.6 + i)
                r = math.hypot(q[0], q[2])
                P.append(V3(q[0], (float(boden(r)) if r < 1.93 else max(.90 - (r - 1.93) * 2.4, .74)) + .035, q[2]) * V3(min(1, 2.03 / r), 1, min(1, 2.03 / r)))
            d = smin(d, schlauch(p, P, [.055, .045, .038, .032, .026, .018, .010])[0] - .006 * np.abs(np.sin(p[:, 0] * 60 + p[:, 2] * 60)), .015)
        return d
    O = Leib(6, 1.12, (-1.62, 1.16, .62), (-1.76, 1.16, .30), (-1.56, 1.24, .28), (-1.66, 1.21, .13), (-.75, -.45, -.3), oben=(0, .4, -.9), armr=((-1.86, 1.06, .42), (-1.84, 1.03, .60)), arml=((-1.45, 1.22, .40),), art='kind', kleid='kittel', kopfg=1.4)

    def rochen(p):
        c = V3(-1.84, 1.02, -.30)
        d = np.full(len(p), 9.0)
        E = [V3(-2.21, .83, -.38), V3(-2.02, .93, -.02), V3(-1.88, 1.0, .12), V3(-1.62, 1.12, -.20), V3(-1.60, 1.13, -.42), V3(-1.84, 1.0, -.76), V3(-2.02, .92, -.66)]
        for i in range(len(E)):
            d = np.minimum(d, dreieck(p, c, E[i], E[(i + 1) % len(E)]))
        d = d - .020 - .004 * grat(np.arctan2(p[:, 0] - c[0], p[:, 2] - c[2]) * 13)
        d = smin(d, kapsel(p, c, V3(-2.12, .90, -.36), .055, .030), .05)
        for z in (-.42, -.30):
            d = smin(d, ell(p, V3(-2.05, .985, z), V3(.026, .024, .026)), .012)
        return smin(d, kapsel(p, V3(-1.62, 1.13, -.30), V3(-1.42, 1.30, -.24), .024, .010), .02)
    fremd = lambda p: bein(p, (-.52, 1.72, .85), (-.98, 2.0, 1.10), (-1.26, 1.62, 1.18), (-1.32, 1.50, 1.33), 1.95)
    return Szene([
        teil(R, .015), flaeche_(pferd, [(-1.75, 1.3, -1.35), (.1, 2.7, 1.15)], .03, .12), flaeche_(lambda p: straehnen(p, maehne, .044, .012, .018, .012), [q for l in maehne for q in l], .015),
        flaeche_(helm, [ko - .2, ko + .32], .006, .02), flaeche_(lambda p: straehnen(p, haar, .028, .010), [q for l in haar for q in l], .012), flaeche_(umh, [(-1.25, 2.38, -1.4), (-.3, 2.92, -.3)], .012), flaeche_(lambda p: straehnen(p, schlange, .024, .012, .008, .003), [q for l in schlange for q in l], .008),
        flaeche_(lambda p: faecher(p, V3(-1.73, 1.60, .56), [(-1.99, 1.38, .66), (-2.0, 1.31, .84), (-1.93, 1.29, .99), (-1.78, 1.36, 1.10)], .016, .024), [(-2.05, 1.25, .5), (-1.7, 1.65, 1.15)], .02),
        flaeche_(lambda p: faecher(p, V3(-1.18, 2.05, .98), [(-1.42, 2.08, 1.22), (-1.28, 2.09, 1.38), (-1.08, 2.10, 1.38), (-.92, 2.10, 1.24)], .016, .022), [(-1.45, 2.0, .9), (-.9, 2.15, 1.4)], .02),
        teil(L, .02), zug([(-1.36, 1.44, .06), (-1.47, 1.42, -.30), (-1.55, 1.36, -.66), (-1.38, 1.30, -1.02), (-1.02, 1.30, -1.12), (-.80, 1.25, -.95)], [.17, .235, .245, .21, .17, .10], .05, schuppe=.12, tief=.014, ab=.5),
        flaeche_(lambda p: faecher(p, V3(-1.72, 1.32, -.30), [(-1.78, 1.12, .02), (-1.86, 1.10, .0), (-1.93, 1.12, -.10)], .019, .024), [(-2.0, 1.05, -.35), (-1.7, 1.4, .1)], .02),
        flaeche_(lambda p: straehnen(p, [[L.ko + V3(math.sin(a) * .09, .06, math.cos(a) * .08), L.ko + V3(math.sin(a) * .18, .0, math.cos(a) * .16), L.ko + V3(math.sin(a + .4) * .22, -.14, math.cos(a + .4) * .2)] for a in np.linspace(-2, 2.4, 8)], .034, .012), [L.ko - .25, L.ko + .25], .015),
        flaeche_(fremd, [(-1.45, 1.45, .8), (-.5, 2.1, 1.4)], .01, .12), flaeche_(krake, [(-2.15, .55, -.1), (-1.0, 1.4, 1.4)], .01, .05), teil(O, .015), flaeche_(rochen, [(-2.25, .8, -.8), (-1.4, 1.35, .15)], .01),
    ], unter)


def _muscheltraeger():
    """bärtiger Triton hebt eine Stachelmuschel; ein großer Fisch schießt herab, vorn treibt eine Ertrunkene, Reiher mit offenen Schwingen"""
    N = Leib(7, 2.12, (.68, 1.90, -.84), (.84, 2.37, -1.18), (.26, 2.39, -1.34), (.54, 2.60, -1.42), (-.12, -.18, -1), armr=((1.24, 2.45, -1.27), (.99, 2.80, -1.27)), arml=((-.04, 2.60, -1.58), (.30, 2.88, -1.70)),
             haar='bart', kleid=None, bauch=.04, ruecken=((.7, .2, .4), (-.7, .3, 0)), haende=(False, False), kraft=1.06)
    k = N.ko
    bart = [[k + V3(x, -.10, -.15), k + V3(x * 1.5, -.24, -.20), k + V3(x * 1.8 + .02 * math.sin(i), -.38, -.17), k + V3(x * 2.0 + .05 * math.cos(i * 2), -.52 + .5 * abs(x), -.12)] for i, x in enumerate(np.linspace(-.10, .12, 9))]
    bart += [[k + V3(math.sin(a) * .12, .06, math.cos(a) * .12), k + V3(math.sin(a) * .21, -.02, math.cos(a) * .20), k + V3(math.sin(a + .3) * .22, -.17, math.cos(a + .3) * .21), k + V3(math.sin(a) * .30, -.28, math.cos(a) * .26)] for a in (-2.3, -1.8, -1.2, -.6, 0, .6, 1.2, 1.8, 2.4)]
    ml, mr = V3(1.10, 2.83, -1.26), V3(.27, 2.96, -1.80)

    def muschel(p):
        e = eins(mr - ml)
        q = eins(np.cross(e, UP))
        A = np.stack([e, np.cross(q, e), q])
        d = ellipse(p, (.68, 2.86, -1.46), A, (.40, .155, .175)) - .008 * np.sin((p @ q) * 30)
        d = smin(d, kapsel(p, (.80, 2.84, -1.42), ml, .10, .020), .06)
        obe = [ml + V3(.02, .02, 0), V3(.88, 3.00, -1.36), V3(.66, 3.03, -1.48), V3(.44, 3.04, -1.62), mr + V3(0, .02, 0)]
        d = smin(d, haut(p, [o + q * .16 + V3(0, .03 * (-1) ** i, 0) for i, o in enumerate(obe)], [o - q * .15 - V3(0, .02 * (-1) ** i, 0) for i, o in enumerate(obe)], .021), .03)
        for i, o in enumerate(obe[:-1]):
            for t in (.2, .7):
                a = o + (obe[i + 1] - o) * t + q * .12
                d = smin(d, kapsel(p, a, a + V3(.02 * math.sin(i), .13 if t < .5 else .09, 0) + q * .05, .030, .006), .022)
        return d
    fi = [(-.42, 1.49, -1.78), (-.10, 1.60, -1.62), (.0, 1.80, -1.38), (.22, 1.94, -1.16), (.50, 1.90, -.82), (.75, 1.70, -.55)]

    def fisch(p):
        d = schlauch(p, fi, [.050, .150, .225, .225, .17, .10])[0]
        d = smin(d, ell(p, V3(-.16, 1.70, -1.76), V3(.034, .034, .03)), .012)
        d = smax(d, -kapsel(p, V3(-.44, 1.44, -1.84), V3(-.22, 1.50, -1.80), .014, .008), .010)
        L = [[V3(-.36, 1.52, -1.80), V3(-.30, 1.62 + .08 * s, -1.88), V3(-.42 - .06 * s, 1.68, -1.92)] for s in (-1, 0, 1)] + [[V3(-.36, 1.45, -1.82), V3(-.40, 1.34, -1.90), V3(-.52, 1.32, -1.90)], [V3(-.2, 1.5, -1.80), V3(-.05, 1.46, -1.90), V3(.05, 1.52, -1.92)]]
        d = smin(d, straehnen(p, L, .018, .006, .008, .002), .01)
        return smin(d, haut(p, [(-.12, 1.95, -1.42), (.05, 2.10, -1.22), (.25, 2.20, -1.0)], [(-.05, 1.85, -1.38), (.10, 2.0, -1.2), (.3, 2.05, -1.0)], .018, .019), .02)
    D = Leib(8, 1.72, (.50, 1.42, -1.47), (.96, 1.16, -1.58), (.99, 1.36, -1.32), (1.19, 1.20, -1.48), (.30, .55, -.78), oben=(.85, -.5, -.1), armr=((.88, 1.01, -1.78), (.77, .86, -2.08)), arml=((.96, 1.55, -1.22), (.78, 1.52, -1.30)),
             art='frau', kleid='kittel', haar='lang', haende=(False, False), bauch=-.02)
    dk = D.ko
    dh = [[dk + V3(.04, .02, 0) + V3(0, .07 * math.cos(a), .08 * math.sin(a)), dk + V3(.14, -.04, 0) + V3(0, .06 * math.cos(a), .14 * math.sin(a)), V3(dk[0] + .22 + .04 * math.sin(3 * a), 1.08 - .02 * math.cos(a), dk[2] + .22 * math.sin(a)), V3(dk[0] + .30, .99, dk[2] + .30 * math.sin(a) - .05)] for a in np.linspace(-1.6, 1.6, 9)]

    def tang(p):
        rng = np.random.default_rng(11)
        d = np.full(len(p), 9.0)
        for i in range(16):
            az = math.radians(8 + i * 4.2 + rng.uniform(-2, 2))
            P = []
            for j in range(5):
                r = 1.66 + j * .083
                a = az + .05 * math.sin(j * 2 + i)
                P.append(V3(r * math.sin(a), (float(boden(r)) if r < 1.94 else 1.0 - (r - 1.94) * 2.6) + .02, -r * math.cos(a)))
            d = smin(d, straehnen(p, [P], .024, .015, .008, .0), .01)
            for j in range(1, 5):                                # gelappte Blätter
                for s in (-1, 1):
                    q = P[j] + V3(math.cos(az) * s, -.1, math.sin(az) * s) * .045
                    d = smin(d, ell(p, q, V3(.044, .020, .044)), .010)
        return d

    def reiher(p):
        d = kapsel(p, V3(-.60, 1.36, -1.60), V3(-.88, 1.28, -1.62), .115, .06)
        d = smin(d, schlauch(p, [(-.62, 1.40, -1.66), (-.60, 1.50, -1.80), (-.76, 1.44, -1.86), (-.86, 1.54, -1.76), (-.78, 1.64, -1.66)], [.065, .048, .042, .038, .036])[0], .03)
        d = smin(d, ell(p, V3(-.75, 1.645, -1.65), V3(.062, .044, .044)), .02)
        d = smin(d, kapsel(p, V3(-.70, 1.655, -1.66), V3(-.48, 1.725, -1.71), .022, .004), .008)
        A, B = [V3(-.62, 1.38, -1.52), V3(-.50, 1.70, -1.40), V3(-.54, 1.98, -1.28), V3(-.62, 2.18, -1.20)], [V3(-.90, 1.40, -1.44), V3(-.84, 1.66, -1.30), V3(-.76, 1.94, -1.20), V3(-.66, 2.14, -1.18)]
        d = smin(d, haut(p, A, B, .013, 0, .013, 6), .012)
        return smin(d, haut(p, [(-.62, 1.26, -1.72), (-.95, 1.16, -1.82), (-1.20, 1.08, -1.90), (-1.40, 1.05, -1.95)], [(-.55, 1.05, -1.92), (-.85, 1.0, -2.02), (-1.12, .98, -2.06), (-1.36, 1.0, -2.02)], .026, .022, .010, 7), .012)
    schal = lambda p: haut(p, [(.45, 1.66, -1.20), (.80, 1.62, -1.14), (1.15, 1.42, -1.12), (1.42, 1.20, -1.14), (1.66, 1.04, -1.12)], [(.50, 1.40, -1.36), (.90, 1.34, -1.30), (1.24, 1.16, -1.30), (1.48, 1.04, -1.28), (1.68, .98, -1.18)], .034, 0, .024, 4, 1, True)
    return Szene([
        teil(N, .015), flaeche_(lambda p: straehnen(p, bart, .030, .010, .014, .012), [q for l in bart for q in l], .014), flaeche_(muschel, [(.2, 2.65, -2.0), (1.15, 3.25, -1.2)], .008, .08),
        zug([(.68, 1.92, -.84), (.90, 1.72, -.68), (1.12, 1.52, -.42), (1.20, 1.36, -.10)], [.185, .20, .17, .09], .05, schuppe=.10, ab=.6), zug([(.66, 1.90, -.86), (.42, 1.72, -1.08), (.38, 1.50, -1.20)], [.18, .19, .12], .05, schuppe=0),
        flaeche_(fisch, [(-.6, 1.25, -1.95), (.85, 2.25, -.45)], .012, .1), teil(D, .015), flaeche_(lambda p: straehnen(p, dh, .028, .010), [q for l in dh for q in l], .012),
        zug([(.52, 1.43, -1.48), (.34, 1.54, -1.60), (.17, 1.47, -1.76), (.18, 1.28, -1.84), (.38, 1.19, -1.76), (.62, 1.16, -1.68)], [.135, .150, .140, .115, .085, .035], .04, schuppe=.09, ab=.4),
        flaeche_(tang, [(.1, .6, -2.1), (2.05, 1.2, -.2)], .008), flaeche_(reiher, [(-1.45, .95, -2.1), (-.4, 2.25, -1.1)], .01), flaeche_(schal, [(.4, .95, -1.4), (1.7, 1.7, -1.05)], .015),
    ], unter)


def _ringer():
    """zwei ringende Tritonen, zwischen ihnen gleitet ein bekränzter Jüngling herab; Kröte am Plattenrand"""
    J = Leib(9, 1.92, (1.0, 2.44, .78), (1.26, 2.91, .76), (1.25, 2.87, .28), (1.35, 3.15, .40), (.93, .28, .22), armr=((1.34, 2.65, .90), (1.46, 2.48, .84)), arml=((1.27, 2.74, -.14), (1.32, 2.54, -.46)),
             beinr=((1.24, 2.34, 1.28), (.84, 2.04, 1.44), (.62, 1.88, 1.50)), beinl=((1.12, 2.14, 1.14), (.78, 1.80, 1.52), (.60, 1.68, 1.66)), beckenx=(.55, 0, .83), haar='locken', haende=(False, False), kraft=.92, ruecken=((.8, .5, 0), (.7, .6, 0)))
    G = Leib(10, 2.05, (.90, 1.68, .90), (1.56, 2.04, .66), (1.14, 2.24, .52), (1.62, 2.31, .76), (.35, .35, -.85), oben=(.7, .6, .3), armr=((1.80, 1.72, .38), (1.66, 2.08, .50)), arml=((1.04, 2.36, .20), (1.30, 2.34, -.02)), haar='kahl', kleid=None, bauch=-.03, ruecken=((.9, 0, .3), (.5, .8, 0)))
    W = Leib(11, 2.05, (1.45, 1.38, .12), (1.34, 1.99, -.50), (1.66, 1.78, -.08), (1.66, 2.06, -.34), (-.15, .10, .98), armr=((1.12, 2.40, -.42), (1.36, 2.74, -.20)), arml=((1.80, 1.76, .28), (1.68, 2.17, .44)), haar='lang', kleid=None, bauch=.03, ruecken=((.3, .8, -.4), (.9, .2, 0)), kraft=1.05)
    w = W.ko
    nass = [[w + V3(math.sin(a) * .07, .10, math.cos(a) * .07), w + V3(math.sin(a) * .135, .02, math.cos(a) * .135), w + V3(math.sin(a) * .15, -.13, math.cos(a) * .15), w + V3(math.sin(a) * .17, -.28 - .05 * math.sin(5 * a), math.cos(a) * .17)] for a in np.linspace(.9, 5.0, 12)]

    def kroete(p):
        d = kapsel(p, V3(1.80, 1.07, .16), V3(2.08, 1.02, -.06), .105, .085)
        d = smin(d, ell(p, V3(2.14, .985, -.10), V3(.080, .055, .085)), .03)
        for s in (-1, 1):
            d = smin(d, ell(p, V3(2.11 - .02 * s, 1.055, -.09 + .055 * s), V3(.024, .024, .024)), .010)
        d = smin(d, schlauch(p, [(2.05, .98, -.12), (2.08, .84, -.20), (2.05, .70, -.18)], [.045, .032, .020])[0], .02)
        d = smin(d, faecher(p, V3(2.05, .72, -.18), [(2.03, .62, -.27), (2.06, .60, -.20), (2.06, .61, -.12)], .008, .010), .008)
        d = smin(d, schlauch(p, [(1.80, 1.06, .20), (1.90, 1.10, .34), (1.98, .98, .26), (2.02, .93, .34)], [.06, .05, .032, .02])[0], .02)
        return d - .005 * np.sin(p[:, 0] * 90) * np.sin(p[:, 1] * 85) * np.sin(p[:, 2] * 90)
    return Szene([
        teil(J, .015), flaeche_(lambda p: stachelkranz(p, J.R, J.ko, 2.03, 13, 3), [J.ko - .15, J.ko + .32], .008), teil(G, .02), teil(W, .02), flaeche_(lambda p: straehnen(p, nass, .030, .010), [q for l in nass for q in l], .014),
        zug([(.92, 1.70, .90), (.76, 1.46, 1.16), (.63, 1.24, 1.48), (.46, 1.13, 1.78), (.10, 1.06, 1.92), (-.28, 1.03, 1.93), (-.50, .97, 1.93)], [.18, .225, .205, .15, .125, .085, .05], .05, schuppe=.085, tief=.012, ab=2.0),
        flaeche_(lambda p: faecher(p, V3(-.46, .98, 1.93), [(-.82, .93, 1.80), (-.98, .84, 1.90), (-.96, .78, 2.02), (-.76, .80, 2.12)], .019, .024), [(-1.0, .75, 1.75), (-.4, 1.0, 2.15)], .02),
        flaeche_(lambda p: faecher(p, V3(.56, 1.52, 1.34), [(.10, 1.30, 1.70), (.12, 1.18, 1.78), (.24, 1.12, 1.84), (.36, 1.14, 1.84)], .018, .021), [(.05, 1.1, 1.3), (.6, 1.55, 1.9)], .015),
        zug([(1.45, 1.40, .14), (1.32, 1.26, .46), (1.08, 1.24, .92), (.82, 1.24, 1.40), (.68, 1.16, 1.72)], [.18, .19, .17, .12, .06], .05, schuppe=.09, ab=.5),
        flaeche_(lambda p: faecher(p, V3(.68, 1.18, 1.70), [(.62, .96, 2.10), (.80, .82, 2.20), (1.0, .77, 2.20), (1.16, .92, 2.04)], .019, .024), [(.6, .75, 1.7), (1.2, 1.2, 2.25)], .02),
        flaeche_(lambda p: faecher(p, V3(1.62, 1.40, .10), [(1.86, 1.42, .30), (1.88, 1.26, .34), (1.84, 1.12, .32), (1.76, 1.04, .22)], .018, .021), [(1.6, 1.0, .05), (1.92, 1.45, .4)], .02),
        flaeche_(kroete, [(1.7, .55, -.3), (2.25, 1.2, .4)], .01),
        zug([(1.02, 2.62, -.42), (.92, 2.32, -.50), (.76, 2.12, -.66), (.52, 2.06, -.82)], [.03, .115, .15, .12], .03, schuppe=0),
        flaeche_(lambda p: haut(p, [(.95, 2.10, .95), (.78, 2.16, 1.02), (.62, 2.10, 1.06)], [(1.0, 1.85, 1.1), (.72, 1.86, 1.25), (.52, 1.95, 1.22)], .019, .024), [(.5, 1.8, .9), (1.05, 2.2, 1.3)], .015),
    ], unter)


# ================================================================ Stilles Wasser
def fransen(c, ach, r, l, n=14, seed=0, bis=6.283, ab=0.0):
    """Flossensaum an der Hüfte: Zungen, die am Leib herabhängen; c Ansatz, ach Richtung nach unten"""
    c, ach = np.asarray(c, float), eins(ach)
    x = eins(np.cross(ach, V3(.3, .1, .9)))
    y = np.cross(ach, x)
    rng = np.random.default_rng(seed)
    L = []
    for i in range(n):
        a = ab + bis * i / n
        o = x * math.cos(a) + y * math.sin(a)
        m = l * rng.uniform(.65, 1.2)
        L.append([c + o * r, c + o * (r + .030) + ach * m * .5, c + o * (r + .020) + ach * m])
    return L


def blatt3(p, o, e, br, q, dick=.018):
    """Flügelblatt oder Laub von o nach e, größte Breite br in Richtung q"""
    o, e, q = np.asarray(o, float), np.asarray(e, float), eins(q)
    t = (0, .25, .6, .88, 1)
    w = (.12, .7, 1, .7, .1)
    return haut(p, [o + (e - o) * a + q * br * b for a, b in zip(t, w)], [o + (e - o) * a - q * br * b for a, b in zip(t, w)], dick, .020)


def _saengerin():
    """Singende Wasserfrau mit Leier aus Schildkrötenpanzer und Korallenästen, das Tuch fließt über den Plattenrand"""
    S_ = Leib(31, 1.95, (.675, 1.80, -1.36), (.85, 2.50, -1.43), (.46, 2.50, -1.21), (.64, 2.90, -1.36), (.22, .22, -.95), armr=((.75, 2.27, -1.74), (.24, 2.24, -1.79)), arml=((.22, 2.26, -1.20), (-.06, 2.36, -1.50)),
              art='frau', kleid='kittel', haar='lang', haende=(False, False), rock=((.76, 1.48, -1.38), (.92, 1.16, -1.36), (1.02, 1.0, -1.32)), rockr=(.092, .125, .190, .20), ruecken=((0, .3, -1), (0, .4, -1)), kopfg=1.10)
    k = S_.ko
    haar = [[k + V3(.02, .10, .04) + V3(math.sin(a) * .07, 0, math.cos(a) * .07), k + V3(math.sin(a) * .15, -.06, math.cos(a) * .13), k + V3(.16 + math.sin(a) * .12, -.32, .20 + math.cos(a) * .10), V3(.98 + math.sin(a) * .14, 2.28, -1.02 + math.cos(a) * .10), V3(1.06 + math.sin(a) * .18, 1.98, -.92 + math.cos(a) * .12), V3(1.10 + math.sin(2 * a) * .22, 1.72 + .1 * math.sin(3 * a), -.84 + math.cos(a) * .15)] for a in np.linspace(-1.9, 2.0, 12)]

    def tuch(p):
        d = haut(p, [(1.05, 1.16, -1.62), (1.34, 1.02, -1.46), (1.58, .95, -1.22), (1.74, .91, -1.02), (1.84, .80, -.96)], [(1.12, 1.24, -1.14), (1.36, 1.12, -.98), (1.60, 1.0, -.78), (1.80, .92, -.64), (1.90, .77, -.66)], .040, 0, .026, 5, 1, True)
        w = schlauch(p, [(.42, 1.80, -1.56), (.70, 1.70, -1.60), (.96, 1.80, -1.34), (.94, 1.92, -1.14)], [.05, .062, .060, .05])[0]          # Wulst um die Hüfte
        d = smin(d, w - .014 * grat(p[:, 0] * 50 + p[:, 1] * 60 + p[:, 2] * 20), .03)
        return smin(d, haut(p, [(.38, 1.82, -1.56), (.42, 1.62, -1.64), (.52, 1.42, -1.70)], [(.62, 1.74, -1.60), (.68, 1.56, -1.70), (.78, 1.38, -1.74)], .032, 0, .018, 3, 2, True), .03)
    y0 = V3(.13, 1.97, -1.47)

    def leier(p):
        q = p - y0
        e = eins(V3(.965, 0, -.26))                             # quer zur Blickrichtung
        x, z = q @ e, q @ np.cross(e, UP)
        r = np.stack([x, q[:, 1], z], 1)
        d = ell(r, V3(0, 0, 0), V3(.165, .235, .080)) - .004 * (np.abs(np.sin(x * 34)) + np.abs(np.sin(q[:, 1] * 24)))
        for s, t in ((1, V3(.208, 2.648, -1.469)), (-1, V3(-.276, 2.765, -1.644))):
            P = [y0 + e * s * .09 + V3(0, .16, 0), y0 + e * s * .18 + V3(0, .34, 0), (y0 + e * s * .165 + V3(0, .54, 0)) * .7 + t * .3, t]
            a = schlauch(p, P, [.046, .042, .038, .022])[0]
            d = smin(d, a - .010 * np.sin(p[:, 0] * 95) * np.sin(p[:, 1] * 80) * np.sin(p[:, 2] * 90), .02)
            for i, w in enumerate((.35, .5, .65, .8, .92)):       # Korallenästchen
                b = np.asarray(P[2]) * (1 - w) + t * w
                d = smin(d, kapsel(p, b, b + e * s * .055 * (1 if i % 2 else -.4) + V3(0, .05, 0), .015, .007), .010)
        return smin(d, kapsel(p, y0 + e * .17 + V3(0, .55, 0), y0 - e * .19 + V3(0, .57, 0), .020, .020), .014)
    return Szene([
        teil(S_, .015), flaeche_(lambda p: straehnen(p, haar, .034, .014, .008, .018), [q for l in haar for q in l], .014), flaeche_(tuch, [(.4, .75, -1.7), (1.95, 1.95, -.6)], .02), flaeche_(leier, [(-.32, 1.7, -1.7), (.36, 2.85, -1.35)], .008),
        zug([(.86, 1.34, -1.26), (1.04, 1.18, -1.10), (1.20, 1.18, -.92), (1.10, 1.34, -.78), (.86, 1.48, -.84)], [.19, .165, .135, .10, .05], .04, schuppe=.09),
        flaeche_(lambda p: faecher(p, V3(.88, 1.47, -.84), [(.80, 1.72, -.80), (.68, 1.70, -.88), (.62, 1.58, -.94)]), [(.6, 1.4, -1.0), (.9, 1.75, -.75)], .015),
    ], unter)


def _libelle():
    """Libellenwesen beugt sich zu einer Sitzenden mit gesenktem Haupt; davor schläft ein Fischkind"""
    F = Leib(32, 1.80, (-.45, 2.03, -1.36), (-.94, 2.24, -1.32), (-.84, 2.32, -1.00), (-1.14, 2.42, -1.17), (-.62, -.62, .48), armr=((-1.10, 1.96, -1.06), (-1.30, 2.09, -.82)), arml=((-1.05, 2.22, -.74), (-1.22, 2.26, -.60)),
             beinr=((-.28, 1.66, -1.47), (.14, 1.33, -1.72), (.26, 1.17, -1.80)), beinl=((-.22, 1.78, -1.20), (-.02, 1.62, -1.42), (.10, 1.54, -1.50)), beckenx=(-.35, .1, -.95), art='frau', kleid='kittel', haende=(False, False), saum=.80)
    H = Leib(33, 1.95, (-1.16, 1.46, -.70), (-1.09, 2.10, -.90), (-1.33, 2.13, -.55), (-1.34, 2.31, -.93), (-.42, -.78, -.42), oben=(-.5, .6, -.4), armr=((-.98, 1.80, -1.08), (-1.03, 1.86, -1.27)), arml=((-1.45, 1.73, -.33), (-1.52, 1.30, -.36)),
             beinr=((-1.02, 1.32, -1.32), (-1.38, 1.12, -1.22), (-1.52, 1.08, -1.18)), beinl=((-1.36, 1.24, -1.10), (-1.80, .93, -.86), (-1.96, .82, -.76)), art='frau', kleid='kittel', haar='lang', haende=(False, False), saum=.96, ruecken=((0, .3, -1), (-1, .2, 0)))
    K = Leib(34, 1.35, (-.42, 1.17, -1.56), (-.49, 1.42, -1.27), (-.73, 1.30, -1.34), (-.84, 1.50, -1.26), (-.55, -.15, -.80), oben=(-.75, .65, .1), armr=((-.35, 1.37, -1.40), (-.50, 1.29, -1.55)), arml=((-.87, 1.14, -1.40), (-.72, 1.07, -1.62)),
             art='kind', kleid='kittel', haar='lang', haende=(False, False), kopfg=1.34)
    hk, fk = H.ko, F.ko
    hh = [[hk + V3(.10, .10, .06), hk + V3(.10 + math.sin(a) * .10, .04, .10 + math.cos(a) * .10), hk + V3(.10 + math.sin(a) * .14, -.14, .22 + math.cos(a) * .12), V3(-1.16 + math.sin(a) * .16, 1.92, -.52 + math.cos(a) * .12), V3(-1.12 + math.sin(a) * .2, 1.66, -.46 + math.cos(a) * .14)] for a in np.linspace(-1.6, 1.8, 10)]
    w0, w1 = V3(-.80, 2.40, -1.28), V3(-.84, 2.33, -1.36)
    q0 = V3(.55, .55, -.62)

    def fluegel(p):
        d = np.minimum(blatt3(p, w0, (-.506, 2.777, -1.117), .062, (.6, -.4, -.6)), blatt3(p, w0, (-.718, 2.800, -1.317), .062, (.7, .2, -.6)))
        d = np.minimum(d, blatt3(p, w1, (-1.207, 2.482, -1.64), .058, (.2, .9, .1)))
        return np.minimum(d, blatt3(p, w1, (-1.121, 2.311, -1.714), .058, (.2, .9, .1)))
    blueten = lambda p: stachelkranz(p, F.R, fk + V3(.03, .06, -.02), 1.7, 12, 9, .042)

    def ente(p):                                                 # Schwimmvogel und Seerosen am Rand
        d = ell(p, V3(-1.66, 1.01, -1.10), V3(.09, .055, .06))
        for i, (a, r) in enumerate(((318, 1.80), (283, 1.72), (276, 1.80), (279, 1.62), (296, 1.86))):
            c = pol(r, a, float(boden(r)) + .045)
            for j in range(6):
                w = j * 1.047
                d = smin(d, kapsel(p, c, c + V3(math.cos(w) * .060, .045, math.sin(w) * .060), .020, .012), .006)
        for a, r, g in ((288, 1.80, .13), (272, 1.78, .12), (324, 1.78, .12), (280, 1.86, .11)):
            c = pol(r, a, float(boden(r)) + .015)
            q = p - c
            d = smin(d, np.maximum(np.hypot(q[:, 0], q[:, 2]) - g, np.abs(q[:, 1] - .25 * (1.8 - np.hypot(p[:, 0], p[:, 2]))) - .014), .006)
        return d
    return Szene([
        teil(F, .012), flaeche_(lambda p: schopf(p, F.R, fk, 2.0, .01, .7, .013), [fk - .17, fk + .17], .01), teil(H, .015), teil(K, .012), flaeche_(lambda p: straehnen(p, hh, .034, .012), [q for l in hh for q in l], .014), flaeche_(fluegel, [(-1.25, 2.2, -1.8), (-.45, 2.85, -1.05)], .006), flaeche_(blueten, [fk - .1, fk + .24], .008),
        zug([(-.42, 1.17, -1.56), (-.18, 1.09, -1.66), (.05, 1.02, -1.75), (.20, .93, -1.90)], [.115, .115, .080, .035], .03, schuppe=.075, tief=.008, ab=.5), zug([(-.44, 1.15, -1.58), (-.40, 1.06, -1.74), (-.56, 1.02, -1.80), (-.74, 1.02, -1.74)], [.11, .125, .105, .05], .03, schuppe=.075, tief=.008, ab=.5),
        flaeche_(lambda p: faecher(p, V3(.17, .95, -1.87), [(.06, .84, -2.06), (.18, .76, -2.09), (.30, .76, -2.05), (.38, .88, -1.92)]), [(.0, .7, -2.12), (.4, 1.0, -1.8)], .015),
        flaeche_(ente, [(-1.95, .85, -1.5), (-.9, 1.2, .1)], .008),
        flaeche_(lambda p: haut(p, [(-1.30, 1.55, -.95), (-1.55, 1.30, -1.0), (-1.72, 1.04, -.96)], [(-1.42, 1.50, -.55), (-1.62, 1.28, -.62), (-1.78, 1.0, -.66)], .034, 0, .022, 4, 1, True), [(-1.8, .95, -1.05), (-1.25, 1.6, -.5)], .02),
    ], unter)


def _knabe():
    """geflügeltes Kind auf dem Fels, darunter ein Triton, der zum Tuch der Meerfrau hinaufgreift; sie steht mit dem Rücken nach außen"""
    P = Leib(35, 1.38, (-1.17, 2.41, -.38), (-1.17, 2.76, -.62), (-1.20, 2.77, -.27), (-1.33, 3.00, -.47), (-.72, -.38, .58), armr=((-1.22, 2.58, -.76), (-1.12, 2.40, -.62)), arml=((-1.25, 2.71, -.06), (-1.25, 2.65, .10)),
             beinr=((-1.39, 2.34, -.26), (-1.24, 2.09, -.18), (-1.30, 2.02, -.13)), beinl=((-1.12, 2.41, -.08), (-1.04, 2.18, .10), (-1.10, 2.10, .16)), beckenx=(.1, 0, -1), art='kind', kleid='kittel', haende=(False, False), kopfg=1.34, saum=.8)
    pk = P.ko
    M = Leib(36, 1.98, (-.73, 1.98, 1.13), (-.65, 2.57, 1.29), (-.86, 2.55, .91), (-.70, 2.90, 1.03), (-.25, -.30, -.92), armr=((-.24, 2.34, 1.53), (.27, 2.46, 1.41)), arml=((-1.0, 2.11, .77), (-.97, 2.47, .63)), art='frau', kleid='kittel', haende=(True, False),
             ruecken=((0, .6, .8), (-.8, 0, .5)), kopfg=1.10)
    mk = M.ko
    T = Leib(37, 1.95, (-1.30, 1.48, .40), (-1.34, 2.02, .14), (-1.56, 1.74, -.05), (-1.68, 2.02, .09), (-.62, -.10, .78), armr=((-1.14, 2.14, .39), (-1.02, 2.40, .52)), arml=((-1.63, 1.35, -.11), (-1.75, 1.38, .25)), kleid=None, haende=(False, False), ruecken=((-.8, .3, .4), (-.3, .9, 0)), kraft=.92)
    tk = T.ko
    laub = [[tk + V3(math.sin(a) * .04, .12, math.cos(a) * .04), tk + V3(math.sin(a) * .13, .07, math.cos(a) * .13), tk + V3(math.sin(a) * .16, -.05, math.cos(a) * .16), tk + V3(math.sin(a + .2) * .17, -.13, math.cos(a + .2) * .17)] for a in np.linspace(2.0, 5.6, 6)]
    fr = fransen((-.74, 1.92, 1.16), (-.12, -.9, .16), .19, .42, 18, 4)

    def tuch(p):
        d = haut(p, [(.28, 2.46, 1.42), (.34, 2.12, 1.24), (.24, 1.82, 1.12), (.02, 1.66, 1.16)], [(-.20, 2.20, 1.22), (-.22, 1.94, 1.10), (-.32, 1.76, 1.08), (-.44, 1.66, 1.16)], .036, 0, .026, 4, 1, True)
        d = smin(d, haut(p, [(-.97, 2.48, .60), (-1.04, 2.10, .58), (-.98, 1.78, .72)], [(-.72, 2.36, .74), (-.74, 1.96, .80), (-.78, 1.76, .92)], .036, 0, .026, 3, 2, True), .02)
        return smin(d, schlauch(p, [mk + V3(.10, -.02, .10), mk + V3(.04, -.17, .14), mk + V3(-.08, -.24, .08)], [.05, .065, .05])[0] - .010 * grat(p[:, 1] * 60 + p[:, 0] * 30), .02)
    kranz = lambda p: np.minimum(stachelkranz(p, M.R, mk + V3(0, .02, 0), 2.1, 16, 5, .045), smin(ell(p, mk + V3(.02, .03, .12), V3(.05, .05, .05)), ell(p, mk + V3(-.05, .05, .12), V3(.045, .045, .045)), .01))
    return Szene([
        teil(P, .012), flaeche_(lambda p: schopf(p, P.R, pk, 1.95, 0, 2.0, .017), [pk - .15, pk + .17], .01),
        flaeche_(lambda p: np.minimum(blatt3(p, (-1.05, 2.70, -.50), (-.88, 2.99, -.66), .075, (.3, .2, .9)), blatt3(p, (-1.05, 2.70, -.36), (-.88, 2.99, -.20), .075, (.3, .2, -.9))), [(-1.15, 2.6, -.75), (-.8, 3.05, -.1)], .008),
        flaeche_(lambda p: smin(kapsel(p, (-1.12, 2.28, -.38), (-.70, 2.05, -.25), .16, .22), kapsel(p, (-.90, 2.1, -.3), (-1.0, 1.4, -.2), .20, .30), .1) - .022 * grat(np.arctan2(p[:, 0] + .9, p[:, 2] + .25) * 9 + 3 * p[:, 1]), [(-1.35, 1.2, -.7), (-.45, 2.45, .15)], .05),
        teil(M, .015), flaeche_(kranz, [mk - .2, mk + .28], .008), flaeche_(lambda p: schopf(p, M.R, mk, 2.12, 0, 3.0, .012), [mk - .18, mk + .18], .01), flaeche_(tuch, [(-1.1, 1.6, .5), (.4, 2.9, 1.5)], .015), flaeche_(lambda p: straehnen(p, fr, .046, .010, .006, .0), [q for l in fr for q in l], .012),
        zug([(-.73, 1.96, 1.13), (-.82, 1.70, 1.25), (-.88, 1.45, 1.33), (-.98, 1.18, 1.36), (-1.05, 1.02, 1.42)], [.165, .185, .165, .125, .07], .04, schuppe=.095, tief=.012, ab=.6),
        flaeche_(lambda p: faecher(p, V3(-.86, 1.42, 1.46), [(-1.02, 1.08, 1.56), (-.92, 1.03, 1.60), (-.80, 1.04, 1.60), (-.70, 1.12, 1.56)]), [(-1.05, 1.0, 1.4), (-.65, 1.5, 1.65)], .015),
        teil(T, .015), flaeche_(lambda p: np.minimum(schopf(p, T.R, tk, 2.2, .03, .5, .018), np.minimum(straehnen(p, laub, .030, .014, .014, .014), stachelkranz(p, T.R, tk, 2.1, 9, 6, .036))), [q for l in laub for q in l], .012),
        zug([(-1.30, 1.50, .42), (-1.27, 1.58, .66), (-1.27, 1.52, .88), (-1.36, 1.32, .98), (-1.42, 1.22, .92)], [.155, .185, .18, .12, .06], .04, schuppe=.085, tief=.010, ab=.6), zug([(-1.32, 1.46, .40), (-1.40, 1.26, .55), (-1.44, 1.16, .76), (-1.56, 1.10, .62)], [.15, .165, .125, .06], .04, schuppe=.085, tief=.010, ab=.5),
        flaeche_(lambda p: faecher(p, V3(-1.42, 1.22, .92), [(-1.62, 1.32, 1.02), (-1.58, 1.22, 1.20), (-1.44, 1.24, 1.30), (-1.30, 1.34, 1.24)]), [(-1.7, 1.1, .85), (-1.2, 1.4, 1.35)], .015),
        flaeche_(lambda p: faecher(p, V3(-1.56, 1.12, .60), [(-1.72, 1.20, .40), (-1.86, 1.05, .32), (-1.92, .97, .46), (-1.84, .99, .62)]), [(-1.95, .9, .25), (-1.5, 1.25, .7)], .015),
        flaeche_(lambda p: np.minimum(blatt3(p, (-1.10, 1.6, .15), (-.86, 2.16, .05), .10, (.3, .1, .9)), blatt3(p, (-.95, 1.5, .55), (-.82, 2.0, .45), .09, (.3, .1, .9))), [(-1.2, 1.4, -.1), (-.7, 2.2, .7)], .02),
    ], unter)


def _lauscherin():
    """Kniende hält eine Muschel ans Ohr, vor ihr ein Meerkind und zwei Hechte; darüber ein Mädchen, daneben eine Sitzende mit Seerosen"""
    C = Leib(38, 1.38, (.02, 1.20, 1.34), (-.07, 1.55, 1.54), (.22, 1.55, 1.50), (.06, 1.76, 1.72), (-.25, -.12, .95), armr=((-.22, 1.42, 1.56), (-.45, 1.33, 1.44)), arml=((.33, 1.38, 1.60), (.20, 1.33, 1.70)), beinr=((-.10, 1.16, 1.62), (-.22, 1.04, 1.40)), beinl=((.18, 1.14, 1.60), (.24, 1.02, 1.36)),
             art='kind', kleid='kittel', haar='lang', haende=(False, False), kopfg=1.34, saum=1.0)
    ck = C.ko
    ch = [[ck + V3(0, .12, 0), ck + V3(math.sin(a) * .13, .05, math.cos(a) * .12), ck + V3(math.sin(a) * .15, -.08, math.cos(a) * .13), ck + V3(math.sin(a) * .16, -.22, math.cos(a) * .12)] for a in np.linspace(1.0, 5.3, 11)]
    N = Leib(39, 1.95, (.62, 1.60, 1.04), (1.19, 2.07, 1.22), (1.22, 2.12, .84), (1.46, 2.30, 1.12), (.86, -.42, .25), armr=((1.37, 1.73, 1.02), (1.60, 2.14, 1.04)), arml=((1.46, 1.80, .78), (1.62, 2.16, .94)), beinr=((1.10, 1.14, 1.32), (.50, 1.07, 1.56), (.32, 1.03, 1.65)), beinl=((1.28, 1.46, 1.08), (1.20, 1.06, .96), (1.36, 1.02, 1.0)),
             beckenx=(-.1, 0, 1), art='frau', kleid='kittel', saum=.96, bauch=-.03, kopfg=1.08, haar='lang', rock=((.92, 1.36, 1.14), (.98, 1.12, 1.24)), rockr=(.095, .135, .150))
    nk = N.ko
    trauben = [nk + V3(-.10 + .05 * math.cos(i * 1.9), -.13 + .035 * i, .03 + .09 * math.sin(i * 1.9)) for i in range(8)]
    B = Leib(40, 1.95, (1.33, 1.42, -.38), (1.23, 2.07, -.28), (1.26, 2.07, -.72), (1.30, 2.38, -.50), (.72, -.06, .69), armr=((1.20, 1.80, -.06), (1.36, 2.04, .06)), arml=((1.32, 1.66, -.98), (1.46, 1.24, -.96)), beinr=((1.62, 1.70, .20), (1.52, 1.24, .82), (1.60, 1.10, .92)), beinl=((1.66, 1.34, .28), (1.66, 1.05, .90), (1.70, .94, 1.08)),
             beckenx=(-.45, 0, .89), art='frau', kleid='kittel', haar='lang', saum=.96, haende=(True, False), kopfg=1.08)
    bk = B.ko
    zopf = [[bk + V3(-.05, .06, -.06), bk + V3(-.10, -.12, -.12), V3(1.12, 2.06, -.74), V3(1.10, 1.80, -.86), V3(1.12, 1.56, -.90)], [bk + V3(-.02, .08, .02), bk + V3(-.10, -.10, .10), bk + V3(-.12, -.24, .16)], [bk + V3(0, .08, -.02), bk + V3(.03, .02, -.13), bk + V3(.02, -.14, -.14), bk + V3(.04, -.26, -.14)]]
    G = Leib(41, 1.45, (1.27, 2.36, .50), (1.19, 2.74, .77), (1.37, 2.74, .50), (1.33, 2.97, .63), (.82, -.10, .56), armr=((1.28, 2.55, .86), (1.49, 2.55, .66)), arml=((1.40, 2.50, .32), (1.30, 2.36, .16)), beinr=((1.50, 2.22, .66), (1.46, 1.82, .60), (1.54, 1.70, .64)), beinl=((1.50, 2.25, .48), (1.45, 1.88, .42), (1.53, 1.77, .44)),
             beckenx=(-.56, 0, .82), art='kind', kleid='kittel', haar='lang', haende=(True, False), kopfg=1.28, saum=.9)
    gk = G.ko
    gh = [[gk + V3(0, .12, 0), gk + V3(-.06 + math.sin(a) * .10, .05, math.cos(a) * .12), gk + V3(-.09 + math.sin(a) * .10, -.12, math.cos(a) * .13), gk + V3(-.12 + math.sin(a) * .11, -.32, math.cos(a) * .13), gk + V3(-.12 + math.sin(a) * .12, -.48, math.cos(a) * .15)] for a in np.linspace(-3.1, .1, 11)]

    def hecht(p, P, R):
        d = schlauch(p, P, R)[0]
        P = np.asarray(P, float)
        e = eins(P[0] - P[1])
        d = smin(d, ell(p, P[0] + (P[1] - P[0]) * .35 + V3(0, .055, 0), V3(.018, .018, .018)), .006)
        return smin(d, faecher(p, P[-1], [P[-1] - e * .16 + V3(.0, .09, .06), P[-1] - e * .20, P[-1] - e * .16 + V3(.0, -.02, -.07)]), .012)
    fische = lambda p: np.minimum(hecht(p, [(-.03, .89, 2.15), (-.12, .97, 2.00), (-.27, 1.04, 1.78), (-.42, 1.10, 1.56), (-.48, 1.14, 1.36)], [.030, .075, .088, .070, .030]), hecht(p, [(-.62, 1.02, 1.80), (-.52, 1.06, 1.66), (-.38, 1.10, 1.44)], [.055, .085, .045]))

    def seerosen(p):
        h = V3(1.36, 2.04, .06)
        d = np.full(len(p), 9.0)
        for i, (x, y, z) in enumerate(((.00, .46, -.02), (.08, .40, .12), (-.10, .38, .05), (.05, .52, .08), (-.04, .30, -.14), (.12, .30, -.02))):
            e = h + V3(x, y, z)
            d = smin(d, kapsel(p, h - V3(x, y, z) * .6, e, .014, .012), .006)
            for j in range(5):
                w = j * 1.257 + i
                d = smin(d, kapsel(p, e, e + V3(math.cos(w) * .050, .060, math.sin(w) * .050), .020, .010), .005)
        return d

    def muschel(p):
        c, a = V3(1.70, 1.16, -.78), eins(V3(.55, .82, -.15))
        q = p - c
        h = q @ a
        w = q - h[:, None] * a
        r = np.sqrt((w * w).sum(1))
        x = eins(np.cross(a, V3(0, 0, 1)))
        f = .012 * grat(np.arctan2(w @ x, w @ np.cross(a, x)) * 11)
        au = np.sqrt((r / .36) ** 2 + ((h - .04) / .20) ** 2) - 1
        return np.maximum(np.maximum((np.abs(au) * .20 - .028 - f), h - .06 - f), -h - .22)

    def schildkroete(p):
        c = V3(1.80, 1.06, -.05)
        d = np.maximum(ell(p, c, V3(.215, .105, .175)), c[1] - .035 - p[:, 1]) - .006 * (np.abs(np.sin(p[:, 0] * 30 + 1)) + np.abs(np.sin(p[:, 2] * 30)))
        d = smin(d, schlauch(p, [(1.95, 1.0, -.07), (2.07, .92, -.09), (2.13, .83, -.10)], [.045, .036, .046])[0], .012)
        for a, b in (((1.92, 1.0, .08), (2.03, .88, .16)), ((1.90, 1.0, -.20), (2.00, .88, -.26)), ((1.68, 1.05, .10), (1.66, 1.02, .22))):
            d = smin(d, kapsel(p, a, b, .040, .024), .014)
        return d
    schleppe = lambda p: haut(p, [(1.02, 1.44, 1.38), (.92, 1.12, 1.62), (.78, .97, 1.80), (.62, .82, 2.00)], [(.58, 1.62, 1.22), (.42, 1.12, 1.55), (.34, .98, 1.82), (.24, .82, 2.04)], .040, 0, .028, 4, 1, True)
    return Szene([
        teil(C, .012), flaeche_(lambda p: straehnen(p, ch, .034, .012), [q for l in ch for q in l], .012), flaeche_(fische, [(-.75, .8, 1.15), (.1, 1.3, 2.25)], .008), teil(N, .015), flaeche_(lambda p: schopf(p, N.R, nk, 2.14, .03, 1.7, .012), [nk - .2, nk + .18], .01), flaeche_(schleppe, [(.2, .78, 1.2), (1.1, 1.65, 2.1)], .02), flaeche_(lambda p: stachelkranz(p, N.R, nk, 2.1, 14, 8, .035), [nk - .2, nk + .25], .008),
        flaeche_(lambda p: np.min([np.linalg.norm(p - t, axis=1) - .034 for t in trauben], 0), trauben, .012), flaeche_(lambda p: smin(ell(p, (1.60, 2.23, 1.0), V3(.07, .075, .085)), ell(p, (1.56, 2.27, 1.02), V3(.05, .05, .07)), .02) - .006 * grat(p[:, 2] * 90), [(1.5, 2.15, .9), (1.7, 2.35, 1.1)], .008),
        teil(B, .015), flaeche_(lambda p: straehnen(p, zopf, .042, .028, .012, .020), [q for l in zopf for q in l], .012), flaeche_(lambda p: stachelkranz(p, B.R, bk, 2.05, 13, 2, .040), [bk - .2, bk + .25], .008), flaeche_(seerosen, [(1.15, 1.75, -.15), (1.55, 2.65, .3)], .008),
        teil(G, .012), flaeche_(lambda p: straehnen(p, gh, .034, .014, .016, .010), [q for l in gh for q in l], .012), flaeche_(lambda p: smin(kapsel(p, (1.20, 2.20, .46), (.70, 2.0, .28), .15, .20), kapsel(p, (.95, 2.1, .36), (1.02, 1.3, .30), .16, .28), .1) - .022 * grat(np.arctan2(p[:, 0] - .95, p[:, 2] - .34) * 9 + 3 * p[:, 1]), [(.45, 1.1, .0), (1.4, 2.4, .7)], .05),
        flaeche_(muschel, [(1.4, .95, -1.1), (2.0, 1.4, -.45)], .008), flaeche_(schildkroete, [(1.6, .8, -.3), (2.2, 1.2, .25)], .008),
    ], unter)


# ================================================================ Büschel unter dem Schalenrand
def _unterseite(r):
    return np.interp(r, (1.47, 1.90, 2.15, 2.265, 2.30), (3.862, 3.925, 3.975, 4.025, 4.065))


class Randbueschel:
    """hängendes Büschel unter dem Schalenrand, im Norden gebaut und zehnmal um die Achse gesetzt: Seerosen mit Blättern oder Muscheln mit Tang"""
    lo, hi = V3(-.46, 3.68, -2.30), V3(.46, 4.03, -1.50)

    def __init__(self, sturm):
        self.sturm = sturm

    def __call__(self, p):
        r, a = np.hypot(p[:, 0], p[:, 2]), np.arctan2(p[:, 0], -p[:, 2])
        u = _unterseite(r)
        x = a * 1.95
        dick = np.where(self.sturm, .034, .032) * (1 + .8 * np.sin(x * 21 + 9 * r) * np.sin(r * 33 - 7 * x))
        umriss = (np.abs(x) / .42) ** 2 + ((r - 1.93) / (.23 + .05 * np.sin(x * 17))) ** 2
        d = np.maximum(u - dick * np.sqrt(np.maximum(0, 1 - umriss)) - p[:, 1], (umriss - 1) * .10)         # Polster aus Laub
        for i, (w, q, g) in enumerate(((-.25, 1.97, 1.1), (.02, 2.05, 1.3), (.27, 1.93, 1.15), (-.10, 1.79, .8), (.16, 1.77, .8))):
            c = V3(q * math.sin(w / 1.95), float(_unterseite(q)) - .035 * g, -q * math.cos(w / 1.95))
            if self.sturm and i in (0, 2):                       # Muschelschale mit Rippen
                e = p - c
                d = smin(d, ell(e, V3(0, -.02, 0), V3(.105, .060, .085) * g) - .006 * np.cos(np.arctan2(e[:, 0], e[:, 2] + .09) * 22), .012)
            elif self.sturm:                                     # Seestern und Tangknollen
                for j in range(5):
                    t = 2 * math.pi * j / 5 + i
                    d = smin(d, kapsel(p, c - V3(0, .025, 0), c + V3(math.sin(t) * .12 * g, -.015, math.cos(t) * .12 * g), .032 * g, .010), .012)
            elif i < 3:                                          # offene Seerose, hängt nach unten: breite Blätter um einen Knopf
                e = p - c
                w = np.arctan2(e[:, 0], e[:, 2])
                q_ = np.hypot(e[:, 0], e[:, 2])
                rand_ = (.098 + .022 * np.cos(6 * w + i)) * g
                kelch = np.maximum(np.abs(e[:, 1] + .010 + .75 * q_ - 2.6 * q_ * q_ / g) - .016, q_ - rand_)
                d = smin(d, np.minimum(kelch * .8, ell(e, V3(0, -.045 * g, 0), V3(.034, .040, .034) * g)), .010)
            else:                                                # Schwimmblatt, schräg angelegt
                e = p - c
                d = smin(d, np.maximum(np.abs(e[:, 1] + .02 + .25 * e[:, 0]) - .014, np.hypot(e[:, 0], e[:, 2]) - .125), .010)
        return np.maximum(d, p[:, 1] - u - .012)


def _dazu(name, f, tris, nz):
    f.tris, f.nz = tris, nz
    FIG[name] = f


_dazu('ab_wogen_grund', Huegel(21, True), 3000, 96)
_dazu('ab_wogen_a', _hornblaeser(), 8000, 200)
_dazu('ab_wogen_b', _seereiter(), 10400, 200)
_dazu('ab_wogen_c', _muscheltraeger(), 10000, 200)
_dazu('ab_wogen_d', _ringer(), 9000, 200)
_dazu('ab_stilles_grund', Huegel(22, False), 3000, 96)
_dazu('ab_stilles_a', _saengerin(), 7600, 200)
_dazu('ab_stilles_b', _libelle(), 10000, 200)
_dazu('ab_stilles_c', _knabe(), 10200, 200)
_dazu('ab_stilles_d', _lauscherin(), 10200, 200)
_dazu('ab_rand_wogen', Randbueschel(True), 420, 44)
_dazu('ab_rand_wasser', Randbueschel(False), 440, 44)
