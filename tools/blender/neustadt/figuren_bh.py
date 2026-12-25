"""Bildhauerarbeiten des Blockhauses: drei Waffenreliefs über den Bögen, Doppelwappen im Marktgiebel, Rüstung, Trophäe und Vase.

Blick nach -z, Wand bei z = 0. Nullpunkt der Waffenreliefs ist die Kämpfermitte des Bogens, des Wappens die Mitte der Giebelunterkante.
Belegt: Umrisse, Größen und Hauptstücke nach Fotos (Schild, Helm, Fahnen, Federn, Köcher, Kanonenrohre, Krone mit Kreuz, Schärpe und
Speerspitzen der Trophäe). Angenommen: Verteilung der drei Reliefs auf die 20 Achsen, das Laubwerk im Einzelnen, die Rückseiten. Die
Wappenschilde bleiben glatt mit angedeuteter Teilung, weil ihre Bilder auf keinem Foto lesbar sind.
"""
import math
import numpy as np
from figuren import V3, smin, smax, grat
from leiblib import kapsel, ell, eins, lauf, glatt_, haut, schau

RB = 2.02                                                   # Halbmesser, auf dem das Laub der Reliefs sitzt


def dreh(p, c, w, neig=0.0):
    """Ortskoordinaten eines Stücks am Punkt c, um w in der Wandebene gedreht: x längs, y quer, z Tiefe"""
    q = p - np.asarray(c, float)
    a, b = math.cos(w), math.sin(w)
    x, y = q[:, 0] * a + q[:, 1] * b, -q[:, 0] * b + q[:, 1] * a
    if neig:
        c_, s_ = math.cos(neig), math.sin(neig)
        x, z = x * c_ - q[:, 2] * s_, x * s_ + q[:, 2] * c_
        return np.stack([x, y, z], 1)
    return np.stack([x, y, q[:, 2]], 1)


def blatt(p, c, w, l, b, dick=.045, lappen=3, neig=.25):
    """gelapptes Blatt, das sich zur Spitze von der Wand hebt; w = Richtung, l = Länge, b = halbe Breite"""
    q = dreh(p, c, w, neig)
    t = np.clip(q[:, 0] / l, 0, 1)
    br = b * (np.sin(math.pi * np.clip(t, .03, 1) ** .8) ** .7 + .06) * (1 - .30 * np.abs(np.sin(t * math.pi * lappen)))
    d = np.sqrt(np.maximum(0, np.abs(q[:, 1]) - br) ** 2 + np.maximum(0, np.maximum(-q[:, 0], q[:, 0] - l)) ** 2 + (q[:, 2] + .5 * np.abs(q[:, 1])) ** 2)
    return (d - dick * (.55 + .45 * (1 - t)) + .012 * np.exp(-(q[:, 1] / .010) ** 2)) * .75


def strang(p, P, r0, r1, flach=1.7, rille=.0, n=4):
    """flach gedrückter Zug entlang der geglätteten Linie: Feder, Band, Ranke"""
    f = V3(1, 1, flach)
    G = glatt_(np.asarray(P, float) * f, n)
    d, s, u, v = lauf(p * f, G)
    d = d - (r0 + (r1 - r0) * u / (len(G) - 1))
    if rille:
        d = d - rille * grat(s * 34)
    return d / flach ** .5


def feder(p, P, b, dick=.030, fiedern=.012, kraus=0.0):
    """breite Straußenfeder oder Tuchbahn entlang einer Linie: gewölbt, Kiel in der Mitte, schräge Fiedern; kraus = Falten längs statt Fiedern"""
    G = glatt_(np.asarray(P, float), 5)
    d, s, u, v = lauf(p, G)
    lat = np.hypot(v[:, 0], v[:, 1])
    t = u / (len(G) - 1)
    B = b * (.42 + .58 * np.sin(math.pi * np.clip(t * .86 + .10, 0, 1)) ** .8)
    if kraus:
        q = lat * np.sign(v[:, 0] * .7 + v[:, 1])
        z = v[:, 2] + kraus * np.cos(q / b * 7.5 + 3 * t)
        o = .010 * grat(q / b * 11)
    else:
        z = v[:, 2] + .55 * lat
        o = fiedern * grat(s * 46 - lat * 40) * np.clip(lat / b * 2, 0, 1) - .010 * np.exp(-(lat / .012) ** 2)
    return (np.sqrt(np.maximum(0, lat - B) ** 2 + z * z) - dick + o) * .7


def wedel(p, o, w, l, n, spreiz, biege, b=.085, z=-.07):
    """Büschel gebogener Federn aus einem Punkt, die Spitzen rollen sich ein"""
    d = np.full(len(p), 9.0)
    for i in range(n):
        t = i / max(1, n - 1) - .5
        a = w + spreiz * t
        L = l * (1 - .30 * abs(t) - .10 * (i % 2))
        e, q = V3(math.cos(a), math.sin(a), 0), V3(-math.sin(a), math.cos(a), 0)
        k = biege * (.7 + .6 * abs(t))
        h = z * (.7 + .5 * (i % 2))
        P = [o, o + e * L * .45 + q * k * L * .10 + V3(0, 0, h), o + e * L * .82 - q * k * L * .02 + V3(0, 0, h * 1.5), o + e * L * .98 - q * k * L * .20 + V3(0, 0, h * 1.7), o + e * L * .90 - q * k * L * .34 + V3(0, 0, h * 2.0)]
        d = np.minimum(d, feder(p, P, b))
    return d


def fahne(p, o, w, l, b, seite, ph=0.0):
    """Fahne: Stange mit Spitze, das Tuch fällt in tiefen Falten von ihr herab"""
    e = V3(math.cos(w), math.sin(w), -.05)
    sp = o + e * l
    d = kapsel(p, o, sp, .020, .017)
    q = dreh(p, sp, w)
    d = np.minimum(d, (np.abs(q[:, 0] - .06) * .5 + np.abs(q[:, 1]) + np.abs(q[:, 2]) - .042) * .6)
    a, c = o + e * l * .96, o + e * l * .28
    A = [a, a + V3(seite * .05, -b * .30, -.09), a + V3(seite * .01, -b * .64, -.06), a + V3(-seite * .09, -b, -.09)]
    B = [c, c + V3(-seite * .02, -b * .20, -.10), c + V3(-seite * .05, -b * .42, -.07), c + V3(-seite * .02, -b * .62, -.10)]
    return np.minimum(d, haut(p, A, B, .036, falten=.040, dichte=2.6, ph=ph, laengs=True) * .75)


def rohr(p, a, b, r):
    """Geschützrohr oder Köcher mit Reifen und Mündung bei b"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    e = eins(b - a)
    l = np.linalg.norm(b - a)
    t = (p - a) @ e
    rr = np.linalg.norm(p - a - t[:, None] * e, axis=1)
    R = r * (.86 + .14 * np.abs(2 * t / l - 1)) + .014 * sum(np.exp(-((t / l - m) / .035) ** 2) for m in (.08, .42, .90)) + r * .16 * np.exp(-((t - l) / .03) ** 2)
    d = np.maximum(rr - R, np.maximum(-t, t - l))
    return np.maximum(d, -np.maximum(rr - r * .55, l - .06 - t)) * .85


def laub(p, von, bis, seite, n, ph, hoch=.40):
    """dichtes Laub auf dem Bogenrücken: geschlossene Masse, darüber drei Reihen Blätter, zu den Enden kleiner"""
    r = np.random.default_rng(int(ph * 10) + (7 if seite > 0 else 0))
    R, th = np.hypot(p[:, 0], p[:, 1]), np.arctan2(seite * p[:, 0], p[:, 1])
    t = np.clip((th - von) / (bis - von), 0, 1)
    h = hoch * (1 - .72 * t)
    d = np.maximum(np.maximum(np.abs(R - RB - h * .42) - h * .42, np.maximum(von - .12 - th, th - bis) * RB), np.abs(p[:, 2] + .01) - .035 - .02 * np.sin(th * 40 + ph) * np.sin(R * 38)) * .8
    for i in range(n):
        t = i / (n - 1)
        a = von + (bis - von) * t
        for k in (0, 1, 2):
            if k == 2 and i % 2:
                continue
            q = RB + .02 + hoch * (1 - .72 * t) * (.10 + .36 * k)
            c = V3(seite * q * math.sin(a), q * math.cos(a), -.035 - .012 * k - .02 * (i % 2))
            w = math.pi / 2 - seite * a + seite * (-1.25 + .85 * k) + float(r.uniform(-.40, .40))
            g = (1 - .42 * t) * float(r.uniform(.85, 1.15))
            d = np.minimum(d, blatt(p, c, w, .33 * g, .110 * g, .036, 2 + (i + k) % 2, .30))
    return d


def schnecke(p, c, r, dreh_=1, n=1.4, dick=.030, z=-.05):
    """Volute"""
    t = np.linspace(0, 1, 16)
    a = t * n * 2 * math.pi * dreh_
    q = r * (1 - .80 * t)
    P = np.stack([c[0] + q * np.cos(a), c[1] + q * np.sin(a), z - .05 * t], 1)
    d, s, u, v = lauf(p, P)
    return d - dick * (1 - .35 * u / 15)


def helm(p, c, g, w=0.0):
    """antiker Helm mit offenem Visier und Federbusch; g = Kopfmaß"""
    q = dreh(p, c, w) / g
    d = ell(q, V3(0, .02, .02), V3(.125, .145, .150))
    d = smax(d, -ell(q, V3(0, -.075, -.13), V3(.080, .095, .110)), .015)                          # Gesichtsausschnitt
    s = np.abs(q[:, 1] - .015 - .30 * np.maximum(0, -q[:, 2] - .06)) - .014                          # aufgeschlagenes Visier
    d = smin(d, np.maximum(ell(q, V3(0, .02, .0), V3(.148, .20, .175)), s), .012)
    d = smin(d, kapsel(q, V3(0, .15, -.10), V3(0, .165, .10), .020), .015)
    for k, x in enumerate((-.075, 0, .075)):                                                      # drei Reihen Straußenfedern rollen nach vorn
        P = [V3(x * .3, .13, .15), V3(x * .8, .27, .15), V3(x * 1.1, .37 - .03 * abs(k - 1), .04), V3(x * 1.2, .35 - .03 * abs(k - 1), -.10), V3(x * 1.1, .25, -.17)]
        f, u = lauf(q, glatt_(P, 4))[0], q[:, 1] * 70 - q[:, 2] * 60
        d = smin(d, f - .062 - .010 * np.sin(u + k * 2), .014)
    for x in (-1, 1):                                                                             # Wangenklappen
        d = smin(d, ell(q, V3(x * .108, -.115, -.035), V3(.026, .075, .055)), .015)
    return d * g


# ---------------------------------------------------------------- Waffenreliefs
def _kasten(p, d, x=1.62):
    """alles bleibt über dem Bogenrücken und steckt hinten ein wenig in der Wand"""
    r = np.hypot(p[:, 0], p[:, 1])
    d = np.maximum(d, RB - .06 - r)
    d = np.maximum(d, p[:, 1] - 2.83)                        # Gurtband darüber
    return np.maximum(d, p[:, 2] - .03)


def _waffen_a(p):
    d = laub(p, .20, .79, 1, 8, 1.3)
    d = np.minimum(d, laub(p, .18, .79, -1, 8, 2.1))
    d = np.minimum(d, wedel(p, V3(-.28, 2.34, -.02), math.pi - .17, 1.18, 5, .66, -.9, .090))
    d = np.minimum(d, kapsel(p, V3(.20, 2.38, -.05), V3(1.22, 2.80, -.07), .030, .020))
    d = np.minimum(d, fahne(p, V3(.10, 2.30, -.05), .36, 1.16, .46, 1, .5))
    d = np.minimum(d, wedel(p, V3(.40, 2.22, -.02), -.08, .90, 4, .60, .9, .085))
    m = smin(ell(p, V3(-.04, 2.36, .02), V3(.46, .30, .15)), ell(p, V3(-.10, 2.30, -.06), V3(.26, .22, .13)), .05)       # Kartusche mit Rollwerk, darin ein Helm
    for c, r, w in ((V3(.26, 2.20, 0), .15, 1), (V3(-.40, 2.26, 0), .15, -1), (V3(.30, 2.56, 0), .13, -1), (V3(-.36, 2.58, 0), .13, 1), (V3(-.10, 2.12, 0), .11, 1)):
        m = smin(m, schnecke(p, c, r, w, 1.3, .044, -.12), .015)
    m = smin(m, helm(p, V3(-.04, 2.38, -.14), 1.18, -.30), .015)
    return _kasten(p, np.minimum(d, m))


def _maske(q):
    """Löwenmaske mit Strähnenmähne"""
    m = ell(q, V3(0, 0, 0), V3(.13, .15, .10))
    for x in (-1, 1):
        m = smin(m, ell(q, V3(x * .055, -.055, -.085), V3(.050, .040, .040)), .02)
        m = smin(m, ell(q, V3(x * .060, .065, -.070), V3(.050, .022, .030)), .015)
        m = smax(m, -ell(q, V3(x * .055, .028, -.105), V3(.026, .016, .030)), .008)
    m = smin(m, kapsel(q, V3(0, .06, -.085), V3(0, -.03, -.125), .022, .032), .015)
    m = smax(m, -ell(q, V3(0, -.115, -.09), V3(.055, .028, .05)), .010)
    for i in range(22):
        a = i / 22 * 2 * math.pi
        e = V3(math.cos(a), math.sin(a), 0)
        t = V3(e[1], -e[0], 0)
        k = .24 + .06 * (i % 2)
        m = smin(m, strang(q, [e * .10 + V3(0, 0, -.02), e * .18 + t * .035 + V3(0, 0, -.05), e * k - t * .025 + V3(0, 0, -.01 - .03 * (i % 2))], .040, .018, 1.2, n=3), .008)
    return m


def _waffen_b(p):
    d = laub(p, .22, .79, 1, 8, 3.4)
    d = np.minimum(d, laub(p, .22, .79, -1, 8, 4.6))
    d = np.minimum(d, wedel(p, V3(.22, 2.36, -.02), .17, 1.18, 5, .66, .9, .090))
    d = np.minimum(d, wedel(p, V3(-.30, 2.22, -.02), math.pi + .10, .94, 4, .62, -.9, .086))
    d = np.minimum(d, rohr(p, V3(-.26, 2.42, -.07), V3(-1.05, 2.68, -.11), .125))                    # Köcher mit Pfeilen
    for i in range(6):
        o = V3(-1.00, 2.66 + .036 * (i - 2.5), -.10 - .03 * (i % 2))
        d = np.minimum(d, kapsel(p, o, o + V3(-.25, .075 + .024 * (i - 2.5), 0), .018, .034))
    m = ell(p, V3(0, 2.32, .02), V3(.44, .28, .13))
    for c, r, w in ((V3(.34, 2.18, 0), .14, 1), (V3(-.34, 2.18, 0), .14, -1), (V3(.34, 2.58, 0), .12, -1), (V3(-.34, 2.60, 0), .12, 1)):
        m = smin(m, schnecke(p, c, r, w, 1.3, .042, -.10), .015)
    m = smin(m, _maske((p - V3(0, 2.40, -.10)) / 1.28) * 1.28, .015)
    return _kasten(p, np.minimum(d, m))


def _waffen_c(p):
    d = laub(p, .24, .79, 1, 8, 5.2)
    d = np.minimum(d, laub(p, .24, .79, -1, 8, 6.6))
    d = np.minimum(d, wedel(p, V3(.36, 2.40, -.02), .20, 1.04, 4, .46, .9, .090))
    d = np.minimum(d, wedel(p, V3(.40, 2.26, -.02), -.18, .92, 4, .46, .9, .085))
    P = [V3(-.42, 2.50, -.08), V3(-.72, 2.58, -.13), V3(-1.02, 2.70, -.13), V3(-1.26, 2.84, -.08)]   # Krummschwert
    d = np.minimum(d, strang(p, P, .060, .030, 1.6))
    d = np.minimum(d, kapsel(p, V3(-.56, 2.43, -.12), V3(-.49, 2.67, -.12), .026))
    d = np.minimum(d, wedel(p, V3(-.44, 2.28, -.02), math.pi + .06, .96, 5, .80, -.9, .088))
    q = dreh(p, V3(0, 2.40, 0), .08)                                                                # ovaler Buckelschild
    r = np.hypot(q[:, 0] / .56, q[:, 1] / .41)
    s = np.abs(q[:, 2] + .07 + .10 * np.clip(1 - r * r, 0, 1)) - .035
    s = np.maximum(s, (r - 1) * .40)
    s = smin(s, np.hypot((r - .93) * .44, q[:, 2] + .09) - .036, .012)
    s = smin(s, ell(q, V3(0, .02, -.17), V3(.150, .150, .12)), .02)
    w = np.arctan2(q[:, 1], q[:, 0])
    s = s - .016 * np.maximum(0, np.cos(9 * w)) * np.clip((r - .34) * 6, 0, 1) * np.clip((.84 - r) * 8, 0, 1)
    s = np.minimum(s, ell(q, V3(0, 0, .02), V3(.52, .37, .09)))
    d = np.minimum(d, s * .8)
    for x in (-1, 1):
        d = smin(d, schnecke(p, V3(x * .24, 2.74, 0), .10, -x, 1.3, .038, -.12), .015)
        d = np.minimum(d, blatt(p, V3(x * .04, 2.72, -.14), math.pi / 2 - x * 1.0, .24, .08, .036))
    return _kasten(p, d)


for f in (_waffen_a, _waffen_b, _waffen_c):
    f.lo, f.hi, f.tris, f.nz = V3(-1.70, 1.26, -.50), V3(1.70, 2.86, .04), 4200, 240


# ---------------------------------------------------------------- Doppelwappen
def _wappen(p):
    s = np.where(p[:, 0] < 0, -1.0, 1.0)
    a = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
    # Schilde: gewölbtes Oval, leicht nach außen geneigt, im Rollwerkrahmen
    q = dreh(a, V3(.64, .56, 0), -.20)
    r = np.hypot(q[:, 0] / .33, q[:, 1] / .42)
    d = np.maximum(np.abs(q[:, 2] + .07 + .07 * np.clip(1 - r * r, 0, 1)) - .035, (r - 1) * .33)
    d = np.minimum(d, ell(q, V3(0, 0, .02), V3(.40, .48, .10)))
    d = smin(d, np.hypot((r - 1.07) * .37, q[:, 2] + .09) - .042, .015)
    t = np.where(s > 0, q[:, 1] - .35 * q[:, 0], q[:, 0])                                          # angedeutete Teilung der Schilde
    d = np.where(r < .9, d - .005 * np.exp(-(t / .012) ** 2), d)
    for c, R, w in ((V3(.36, 1.00, 0), .15, 1), (V3(.86, 1.02, 0), .12, -1), (V3(1.06, .30, 0), .14, 1), (V3(.32, .20, 0), .15, -1), (V3(.60, .08, 0), .10, 1)):
        d = smin(d, schnecke(a, c, R, w, 1.3, .040, -.10), .015)
    P = [V3(.30, .98, -.06), V3(.52, 1.10, -.11), V3(.80, 1.10, -.11), V3(1.00, .92, -.08), V3(1.08, .62, -.06), V3(1.10, .36, -.06)]
    d = smin(d, strang(a, P, .050, .040, 1.2, .006), .02)
    for i in range(5):                                                                            # Blattkranz am Rahmen
        w = .25 + i * .42
        d = smin(d, blatt(a, V3(.66 + .40 * math.cos(w), .58 + .47 * math.sin(w), -.05), w + .5, .20, .055, .032), .012)
    # Mitte: Akanthusknauf, kleine Vase, Krone mit Kreuz
    d = smin(d, ell(a, V3(0, .52, -.06), V3(.17, .20, .12)), .03)
    for i in range(4):
        w = -.6 + i * .62
        d = smin(d, blatt(a, V3(.06, .52, -.12), w, .26, .07, .036), .012)
    m = np.hypot(p[:, 0], p[:, 2] + .06)
    th = np.arctan2(p[:, 0], -(p[:, 2] + .06))
    R = np.interp(p[:, 1], [.66, .72, .78, .90, 1.02, 1.08, 1.12, 1.16], [.10, .14, .10, .19, .22, .17, .23, .23])
    v = np.maximum(m - R - .012 * np.cos(9 * th) * np.clip((1.05 - p[:, 1]) * 10, 0, 1), np.maximum(.64 - p[:, 1], p[:, 1] - 1.16))
    d = smin(d, v * .7, .012)
    kr = np.maximum(np.abs(m - .27) - .030, np.abs(p[:, 1] - 1.22) - .050)
    kr = np.minimum(kr, np.maximum(m - .25, np.abs(p[:, 1] - 1.20) - .03))
    for i in range(8):                                                                            # Kronenblätter und Bügel
        w = i * math.pi / 4
        e = V3(math.sin(w), 0, -math.cos(w))
        o = V3(0, 0, -.06)
        kr = smin(kr, ell(p, o + e * .29 + V3(0, 1.33, 0), V3(.055, .075, .045)), .012)
        kr = smin(kr, lauf(p, glatt_([o + e * .28 + V3(0, 1.28, 0), o + e * .30 + V3(0, 1.45, 0), o + e * .17 + V3(0, 1.56, 0), o + V3(0, 1.55, 0)], 3))[0] - .024, .010)
    kr = smin(kr, ell(p, V3(0, 1.60, -.06), V3(.055, .055, .055)), .012)
    kr = np.minimum(kr, np.maximum(np.maximum(np.abs(p[:, 0]) - .018, np.abs(p[:, 1] - 1.72) - .09), np.abs(p[:, 2] + .06) - .018))
    kr = np.minimum(kr, np.maximum(np.maximum(np.abs(p[:, 0]) - .060, np.abs(p[:, 1] - 1.74) - .018), np.abs(p[:, 2] + .06) - .018))
    d = np.minimum(d, kr)
    # Fahnen, Geschützrohre, Boden
    d = smin(d, fahne(a, V3(1.02, .26, -.02), .92, .84, .86, 1, .3), .012)
    d = smin(d, fahne(a, V3(1.26, .14, -.03), .72, .96, .72, 1, 1.9), .012)
    li = s < 0
    d = np.where(li, np.minimum(d, rohr(a, V3(1.50, .16, -.03), V3(2.32, .16, -.05), .115)), np.minimum(d, rohr(a, V3(1.50, .15, -.03), V3(2.12, .15, -.05), .105)))
    g = np.minimum(kapsel(a, V3(2.12, .15, -.05), V3(2.52, .15, -.05), .022), kapsel(a, V3(2.24, .03, -.05), V3(2.24, .29, -.05), .030))
    d = np.where(li, d, np.minimum(d, g))
    for i in range(4):
        d = smin(d, blatt(a, V3(.10 + .30 * i, .04, -.05), .75 + .1 * i, .28, .06, .036), .012)
    d = smin(d, ell(a, V3(0, .10, -.05), V3(.17, .10, .09)), .02)
    return np.maximum(np.maximum(d, p[:, 2] - .04), -p[:, 1] - .02)


_wappen.lo, _wappen.hi, _wappen.tris, _wappen.nz = V3(-2.62, -.02, -.42), V3(2.62, 1.86, .05), 15000, 330


# ---------------------------------------------------------------- freie Stücke auf den Giebeln
def _panzer(q, breit=1.0):
    """Muskelpanzer: Taille bei y = 0, Schulterhöhe .62"""
    x = np.stack([q[:, 0] / breit, q[:, 1], q[:, 2]], 1)
    d = ell(x, V3(0, .36, 0), V3(.265, .30, .185))
    d = smin(d, ell(x, V3(0, .04, 0), V3(.205, .20, .155)), .08)
    d = smin(d, kapsel(x, V3(-.23, .54, .01), V3(.23, .54, .01), .095), .07)
    for s in (-1, 1):
        d = smin(d, ell(x, V3(s * .105, .42, -.135), V3(.115, .085, .055)), .025)
        for i in range(3):
            d = smin(d, ell(x, V3(s * .050, .26 - .085 * i, -.150 + .010 * i), V3(.048, .042, .026)), .018)
        d = smin(d, ell(x, V3(s * .10, .42, .13), V3(.10, .13, .05)), .03)
    d = smax(d, -kapsel(x, V3(0, .50, -.215), V3(0, .06, -.185), .014), .02)
    return d


def _streifen(q, c, r0, r1, l, n, ph=0.0):
    """Kranz aus Lederstreifen (Schurz, Ärmelsaum): Achse nach unten ab c"""
    x = q - np.asarray(c, float)
    t = -x[:, 1] / l
    th = np.arctan2(x[:, 0], -x[:, 2])
    r = np.hypot(x[:, 0], x[:, 2] * 1.25)
    R = r0 + (r1 - r0) * np.clip(t, 0, 1)
    f = np.cos(n * th + ph)
    d = np.maximum(np.abs(r - R - .012 * np.maximum(0, f)) - .024, np.maximum(-t, t - 1 - .06 * f) * l)
    return np.maximum(d, -(np.abs(f + 1) * .05 - .010) * np.where(t > .10, 1, -1)) * .7


def _ruestung(p):
    d = np.maximum(np.maximum(np.abs(p[:, 0]) - .30, np.abs(p[:, 2]) - .23), np.abs(p[:, 1] - .05) - .09)
    q = p - V3(0, .62, 0)
    d = smin(d, _panzer(q, 1.10), .02)
    d = np.minimum(d, _streifen(p, V3(0, .66, 0), .225, .36, .40, 13))
    d = np.minimum(d, _streifen(p, V3(0, .60, 0), .20, .32, .48, 13, 3.1))
    d = smin(d, ell(p, V3(0, .32, 0), V3(.25, .32, .18)), .03)
    d = smin(d, np.hypot(np.hypot(p[:, 0], p[:, 2] * 1.3) - .235, p[:, 1] - .66) - .030, .015)             # Gürtel
    for s in (-1, 1):                                                                               # Armstümpfe mit Streifen
        o = V3(s * .345, 1.14, 0)
        w = np.stack([(p[:, 0] - o[0]) * .86 + (p[:, 1] - o[1]) * .5 * s, -(p[:, 0] - o[0]) * .5 * s + (p[:, 1] - o[1]) * .86, p[:, 2]], 1)
        d = smin(d, ell(w, V3(0, 0, 0), V3(.135, .125, .130)), .03)
        d = np.minimum(d, _streifen(w, V3(s * .02, .0, 0), .115, .165, .22, 9))
        d = smin(d, kapsel(w, V3(s * .02, -.02, 0), V3(s * .03, -.17, 0), .095), .02)
    d = smin(d, kapsel(p, V3(0, 1.18, 0), V3(0, 1.36, .01), .115, .095), .05)                       # Hals und Helm
    d = smin(d, helm(p, V3(0, 1.46, -.01), 1.22), .015)
    # Mantel hinten und ovaler Schild an der linken Seite
    A = [V3(-.30, 1.16, .12), V3(-.10, 1.20, .19), V3(.12, 1.20, .19), V3(.30, 1.14, .12)]
    B = [V3(-.40, .12, .20), V3(-.14, .10, .27), V3(.14, .10, .27), V3(.40, .14, .20)]
    d = smin(d, haut(p, A, B, .036, falten=.026, dichte=4.0, ph=.8) * .85, .02)
    k = dreh(p, V3(.50, .52, .05), 1.35)
    r = np.hypot(k[:, 0] / .44, k[:, 1] / .22)
    d = np.minimum(d, np.maximum(np.abs(k[:, 2] + .05 * np.clip(1 - r * r, 0, 1)) - .035, (r - 1) * .22))
    d = smin(d, np.hypot((r - .95) * .25, k[:, 2]) - .034, .012)
    d = smin(d, kapsel(p, V3(-.42, .95, .02), V3(-.52, .62, .04), .050, .075), .02)
    return d


_ruestung.lo, _ruestung.hi, _ruestung.tris, _ruestung.nz = V3(-.80, -.05, -.42), V3(.84, 2.06, .40), 9000, 230


def _loewe(p, c, g, w):
    """liegender Löwenkopf mit Mähne"""
    q = dreh(p, c, w) / g
    m = ell(q, V3(0, 0, 0), V3(.15, .15, .15))
    m = smin(m, ell(q, V3(0, -.05, -.13), V3(.085, .065, .085)), .03)
    for x in (-1, 1):
        m = smax(m, -ell(q, V3(x * .060, .035, -.145), V3(.028, .018, .03)), .01)
        m = smin(m, ell(q, V3(x * .062, .075, -.115), V3(.050, .022, .035)), .012)
    m = smax(m, -ell(q, V3(0, -.105, -.17), V3(.060, .022, .06)), .01)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        e = V3(math.cos(a), math.sin(a), 0)
        m = smin(m, kapsel(q, e * .12 + V3(0, 0, .02), e * .25 + V3(0, 0, .02 + .03 * (i % 2)), .055, .030), .016)
    return m * g


def _trophaee(p):
    q = p - V3(0, .34, .02)
    d = _panzer(q, 1.28)
    d = smin(d, ell(p, V3(0, .24, .02), V3(.34, .34, .24)), .05)
    # Schärpe quer über den Leib, Tuch um den Hals
    P = [V3(-.36, .92, -.06), V3(-.16, .82, -.24), V3(.10, .62, -.26), V3(.32, .42, -.16), V3(.42, .20, -.10)]
    d = smin(d, strang(p, P, .060, .055, 1.4, .008), .012)
    for y, r in ((1.06, .20), (1.13, .17), (1.19, .14)):
        d = smin(d, np.hypot(np.hypot(p[:, 0], (p[:, 2] - .01) * 1.15) - r, p[:, 1] - y - .10 * p[:, 2]) - .050 - .010 * np.sin(9 * np.arctan2(p[:, 0], p[:, 2]) + y * 20), .02)
    d = smin(d, kapsel(p, V3(0, 1.10, .02), V3(0, 1.30, .02), .15, .13), .03)
    d = smin(d, helm(p, V3(0, 1.46, 0), 1.72), .02)
    for s in (-1, 1):                                                                               # kurze Ärmel in Falten
        a, b = V3(s * .36, .94, .02), V3(s * .56, .62, .02)
        t = (p - a) @ eins(b - a)
        d = smin(d, kapsel(p, a, b, .135, .150) - .014 * grat(t * 30 + 3 * p[:, 2]), .03)
    # Speere hinter der Rüstung, darunter Schilde, Köcher, Helm und Löwenhaupt
    for a, b in ((V3(.05, .20, .14), V3(.46, 1.34, .16)), (V3(-.05, .20, .14), V3(-.46, 1.34, .16)), (V3(.20, .10, .10), V3(.98, .86, .06)), (V3(-.20, .10, .10), V3(-.98, .86, .06))):
        e = eins(b - a)
        d = np.minimum(d, kapsel(p, a, b - e * .16, .024))
        t = (p - b) @ e
        r = np.linalg.norm(p - b - t[:, None] * e, axis=1)
        d = np.minimum(d, np.maximum(r - .075 * np.clip(np.where(t < -.11, (t + .19) / .08, -t / .11), 0, 1), np.maximum(-t - .19, t)) * .7)
    for s, w in ((1, .62), (-1, -.62)):
        k = dreh(p, V3(s * .62, .30, .10), math.pi / 2 - w)
        r = np.hypot(k[:, 0] / .46, k[:, 1] / .28)
        d = smin(d, np.maximum(np.abs(k[:, 2] + .08 * np.clip(1 - r * r, 0, 1)) - .040, (r - 1) * .28), .012)
        d = smin(d, np.hypot((r - .95) * .30, k[:, 2]) - .036, .012)
    d = np.minimum(d, rohr(p, V3(.40, .30, -.08), V3(.78, .62, -.08), .085))
    d = smin(d, _loewe(p, V3(-.80, .16, -.08), .95, -.35), .015)
    d = smin(d, helm(p, V3(.80, .10, -.06), .95, -.5), .015)
    d = smin(d, wedel(p, V3(-.92, .16, -.02), math.pi - .75, .34, 5, 1.0, 1.0, .040), .012)
    # Sockel folgt der Giebelschräge
    y = .30 - .52 * np.abs(p[:, 0])
    return np.minimum(d, np.maximum(np.maximum(p[:, 1] - y, -.42 - p[:, 1]), np.maximum(np.abs(p[:, 2]) - .22, np.abs(p[:, 0]) - 1.0)) * .8)


_trophaee.lo, _trophaee.hi, _trophaee.tris, _trophaee.nz = V3(-1.32, -.46, -.46), V3(1.20, 2.24, .46), 13000, 250


def _vase(p):
    r, y, th = np.hypot(p[:, 0], p[:, 2]), p[:, 1], np.arctan2(p[:, 0], -p[:, 2])
    R = np.interp(y, [0, .04, .07, .13, .20, .24, .30, .42, .52, .58, .66, .80, .88, .92, .96, .99], [.17, .17, .13, .075, .065, .10, .17, .215, .205, .175, .185, .235, .31, .36, .36, .30])
    k = np.clip((y - .24) * 12, 0, 1) * np.clip((.54 - y) * 12, 0, 1)                                 # gebuckelter Bauch
    a = np.clip((y - .60) * 12, 0, 1) * np.clip((.90 - y) * 12, 0, 1)                                 # Blattkranz am Hals
    d = np.maximum(r - R - k * .020 * np.abs(np.cos(8 * th)) - a * .030 * np.maximum(0, np.cos(6 * th)) * np.sin(np.clip((y - .60) / .30, 0, 1) * math.pi), np.maximum(-y, y - .99)) * .7
    q = p - V3(0, 1.17, 0)
    b = ell(q, V3(0, 0, 0), V3(.17, .19, .17)) - .020 * np.sin(q[:, 0] * 34) * np.sin(q[:, 1] * 31 + 1) * np.sin(q[:, 2] * 34)
    return np.minimum(d, b * .8)


_vase.lo, _vase.hi, _vase.tris, _vase.nz = V3(-.42, -.02, -.42), V3(.42, 1.40, .42), 3600, 130

FIG = {'bh_waffen_a': _waffen_a, 'bh_waffen_b': _waffen_b, 'bh_waffen_c': _waffen_c, 'bh_wappen': _wappen, 'bh_ruestung': _ruestung, 'bh_trophaee': _trophaee, 'bh_vase': _vase}
