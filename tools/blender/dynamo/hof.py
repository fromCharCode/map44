"""Höfe rund um das Stadion: Zäune und Tore, Verkaufsanhänger, Container, Lagergut, gelbe Markierungen.

Lage und Maße jedes Stücks sind im Orthofoto und im Oberflächenmodell abgelesen, Aussehen nach Schrägluftbildern von 2024. Aufschriften gibt es dort
fast überall, hier bleiben die Flächen leer. Was im Luftbild nicht zu erkennen war, steht auch hier nicht.
"""
import json
import os

import numpy as np

import ring as R
from ring import UP, v

ZAUN, MATTE = "DynamoZaun", "DynamoMatte"      # Doppelstabmatten grün und verzinkt, Werkstoffe in scripts/dynamo.gd
_d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hof_boden.json")))
_cm = np.array(_d["cm"], float) / 100.0

GRUEN = (0.022, 0.060, 0.038)
ZINK, DUNKEL = R.f((0.34, 0.35, 0.35), R.LACK), R.f((0.030, 0.031, 0.034), R.LACK)
HELL, GELB, ROT, BRAUN = (0.37, 0.37, 0.355), (0.50, 0.33, 0.02), (0.24, 0.018, 0.015), (0.075, 0.035, 0.018)
MARKE = R.f((0.44, 0.29, 0.025), R.LACK)


def boden(x, z):
    """Höhe des Geländes im Modell, Raster aus dem DGM1"""
    a = np.clip((x - _d["x0"]) / _d["teilung"], 0, _cm.shape[1] - 1.001)
    c = np.clip((z - _d["z0"]) / _d["teilung"], 0, _cm.shape[0] - 1.001)
    i, k = int(a), int(c)
    f, g = a - i, c - k
    y = (_cm[k, i] * (1 - f) + _cm[k, i + 1] * f) * (1 - g) + (_cm[k + 1, i] * (1 - f) + _cm[k + 1, i + 1] * f) * g
    # neben dem Umgang ist der Hof auf dessen Höhe gezogen, wie _soll in scripts/dynamo.gd
    q = np.maximum(np.abs([x, z]) - np.array([R.HX, R.HZ]), 0.0)
    return max(y, 4.46) if float(np.hypot(*q)) - R.R0 < 40.6 and z < 81.6 else y


def auf(x, z, h=0.0):
    return v(x, boden(x, z) + h, z)


def zaun(n, k, punkte, hoch, mat, farbe, teilung=2.5, fuss=0.05, sperre=None):
    """Gitterzaun entlang eines Linienzugs, folgt dem Gelände. punkte: (x, z)"""
    for a, b in zip(punkte[:-1], punkte[1:]):
        a, b = np.array(a, float), np.array(b, float)
        l = float(np.linalg.norm(b - a))
        m = max(1, int(round(l / teilung)))
        P = [auf(*(a + (b - a) * i / m)) for i in range(m + 1)]
        quer = v(b[0] - a[0], 0, b[1] - a[1]) / l
        for i, p in enumerate(P):
            R.balken(n, p - UP * 0.15, p + UP * (hoch + 0.06), 0.06, 0.06, farbe, quer)
            if i:
                o, u = P[i - 1], ((i - 1) * l / m, i * l / m)
                n.vieleck(mat, [o + UP * fuss, p + UP * fuss, p + UP * hoch, o + UP * hoch], (1, 0, 0, 1), [(u[0], fuss), (u[1], fuss), (u[1], hoch), (u[0], hoch)])
        R.rohr(n, [p + UP * hoch for p in P], 0.022, farbe)
        h = min(hoch, sperre or 2.6)
        k.vieleck("Kollision", [P[0] - UP * 0.3, P[-1] - UP * 0.3, P[-1] + UP * h, P[0] + UP * h])


def fluegel(n, k, a, b, hoch, farbe, mat):
    """Torflügel: Rahmen mit Strebe und Gitter, 12 cm über dem Boden"""
    p, q = auf(*a, 0.12), auf(*b, 0.12)
    q[1] = p[1]
    l = float(np.linalg.norm(q - p))
    o = UP * (hoch - 0.12)
    for x, y in ((p, q), (p + o, q + o), (p, p + o), (q, q + o), (p, q + o)):
        R.rohr(n, [x, y], 0.03, farbe)
    n.vieleck(mat, [p, q, q + o, p + o], (1, 0, 0, 1), [(0, 0), (l, 0), (l, hoch), (0, hoch)])
    k.vieleck("Kollision", [p, q, q + o, p + o])


def _achsen(gier):
    c, s = np.cos(gier), np.sin(gier)
    return v(c, 0, s), v(-s, 0, c)


def container(n, fe, k, x, z, l, b, farbe, h=2.6, gier=0.0, tuer=1, y=None):
    """Stahlcontainer: senkrechte Sicken, Rahmen aus Eckpfosten und Gurten, an einer Stirnseite Türen mit Verschlussstangen"""
    a, c = _achsen(gier)
    o = auf(x, z, 0.04)
    if y is not None:
        o[1] += y
    wand, rahmen = R.f(farbe, R.TRAPEZ), R.f(np.array(farbe) * 0.80, R.LACK)
    for hin, r, hl, hb in ((c, a, l / 2, b / 2), (-c, a, l / 2, b / 2), (a, c, b / 2, l / 2), (-a, c, b / 2, l / 2)):
        q = [o + hin * (hb - 0.05) - r * hl + UP * 0.1, o + hin * (hb - 0.05) + r * hl + UP * 0.1, o + hin * (hb - 0.05) + r * hl + UP * (h - 0.05), o + hin * (hb - 0.05) - r * hl + UP * (h - 0.05)]
        R.fl(n, R.MAT, q, wand, hin, [(0.1, 0), (0.1, 2 * hl), (h, 2 * hl), (h, 0)])
        for y0 in (0.07, h - 0.07):
            R.balken(n, o + hin * (hb - 0.03) - r * hl + UP * y0, o + hin * (hb - 0.03) + r * hl + UP * y0, 0.07, 0.14, rahmen)
    q = [o + a * sx * l / 2 + c * sz * b / 2 + UP * (h - 0.03) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    R.fl(n, R.MAT, q, R.f(np.array(farbe) * 0.92, R.TRAPEZ), UP, [(0, 0), (0, l), (b, l), (b, 0)])
    for sx in (-1, 1):
        for sz in (-1, 1):
            R.quader(n, o + a * sx * (l / 2 - 0.07) + c * sz * (b / 2 - 0.07) + UP * h / 2, (0.15, h, 0.15), rahmen, a, ohne=("-y",))
    if tuer:
        e = o + a * tuer * (l / 2 + 0.01)
        R.fl(n, R.MAT, [e + c * s * (b / 2 - 0.15) + UP * w for s, w in ((-1, 0.14), (1, 0.14), (1, h - 0.14), (-1, h - 0.14))], R.f(np.array(farbe) * 0.95, R.LACK), a * tuer)
        R.balken(fe, e + UP * 0.14, e + UP * (h - 0.14), 0.03, 0.02, DUNKEL, a)
        for w in (-0.34, -0.14, 0.14, 0.34):
            R.rohr(fe, [e + a * tuer * 0.04 + c * w * b + UP * 0.16, e + a * tuer * 0.04 + c * w * b + UP * (h - 0.16)], 0.02, ZINK)
    R.quader(k, o + UP * h / 2, (l, h, b), ZINK, a, mat="Kollision")


def anhaenger(n, fe, k, x, z, l, b, farbe, gier=0.0, front=1, tafel=None, h=2.45, deichsel=1):
    """Geschlossener Verkaufsanhänger: Kasten auf einer Achse, lange Klappe über der Theke, Deichsel mit Stützrad. front: Seite der Klappe"""
    a, c = _achsen(gier)
    o = auf(x, z)
    lack = R.f(farbe, R.LACK)
    R.quader(n, o + UP * (0.50 + h) / 2, (l, h - 0.50, b), lack, a)
    R.quader(n, o + UP * (h + 0.03), (l + 0.10, 0.07, b + 0.10), R.f((0.33, 0.33, 0.32), R.LACK), a)
    R.quader(n, o + UP * 0.45, (l - 0.1, 0.12, b - 0.16), DUNKEL, a, ohne=("+y",))
    s = o + c * front * (b / 2 + 0.012)
    L = l * 0.40
    fe_ = R.f(tafel if tafel is not None else np.array(farbe) * 0.86, R.LACK)
    R.fl(n, R.MAT, [s - a * L + UP * 1.18, s + a * L + UP * 1.18, s + a * L + UP * 2.22, s - a * L + UP * 2.22], fe_, c * front)
    for p, q in ((-L, L),):
        for y in (1.18, 2.22):
            R.balken(fe, s + a * p + UP * y, s + a * q + UP * y, 0.03, 0.035, ZINK)
        for x_ in (p, q):
            R.balken(fe, s + a * x_ + UP * 1.18, s + a * x_ + UP * 2.22, 0.035, 0.03, ZINK, a)
    R.quader(n, s + c * front * 0.11 + UP * 1.10, (2 * L, 0.035, 0.24), R.f((0.42, 0.42, 0.41), R.LACK), a)
    for x_ in (-0.8 * L, 0.8 * L):                                     # Drehriegel
        R.quader(fe, s + a * x_ + c * front * 0.02 + UP * 1.26, (0.10, 0.05, 0.04), DUNKEL, a)
    # Tür auf der anderen Seite oder an der Stirn, Räder und Radkästen
    e = o - a * deichsel * (l / 2 + 0.012)
    R.fl(fe, R.MAT, [e + c * w + UP * y for w, y in ((-0.36, 0.56), (0.36, 0.56), (0.36, 2.3), (-0.36, 2.3))], R.f(np.array(farbe) * 0.90, R.LACK), -a * deichsel)
    for w in (-b / 2 + 0.12, b / 2 - 0.12):
        R.quader(fe, e + c * w - a * deichsel * 0.02 + UP * 0.72, (0.05, 0.30, 0.14), R.f((0.30, 0.012, 0.010), R.LACK), a)
    for sz in (-1, 1):
        m = o + c * sz * (b / 2 - 0.02) - a * deichsel * l * 0.06
        n.rohr(R.MAT, [m - c * 0.10 + UP * 0.33, m + c * 0.07 + UP * 0.33], 0.33, 12, farbe=R.f((0.022, 0.022, 0.023), R.LACK))
        n.rohr(R.MAT, [m + c * sz * 0.02 + UP * 0.33, m + c * sz * 0.085 + UP * 0.33], 0.17, 8, farbe=ZINK)
        R.quader(n, m + UP * 0.70, (0.92, 0.10, 0.26), DUNKEL, a)
    d = o + a * deichsel * (l / 2)
    for sz in (-1, 1):
        R.balken(n, d + c * sz * b * 0.32 + UP * 0.46, d + a * deichsel * 1.15 + UP * 0.46, 0.07, 0.09, ZINK)
    R.rohr(n, [d + a * deichsel * 1.0 + UP * 0.02, d + a * deichsel * 1.0 + UP * 0.85], 0.035, ZINK)
    R.quader(k, o + UP * h / 2, (l, h, b), ZINK, a, mat="Kollision")


def stapel(n, k, x, z, l, b, lagen, farbe, h=0.145, luft=0.05, gier=0.0):
    """Lagen mit Luft dazwischen: Paletten, Podestplatten"""
    a, c = _achsen(gier)
    o = auf(x, z)
    for i in range(lagen):
        R.quader(n, o + UP * (i * h + h * 0.5 + 0.02), (l, h - luft, b), R.f(np.array(farbe) * (0.85 + 0.3 * ((i * 7) % 5) / 5), R.TUCH), a, ohne=("-y",) if i == 0 else ())
    R.quader(n, o + UP * lagen * h / 2, (l - 0.25, lagen * h - 0.06, b - 0.25), R.f(np.array(farbe) * 0.35, R.LACK), a, ohne=("+y", "-y"))
    R.quader(k, o + UP * lagen * h / 2, (l, lagen * h, b), ZINK, a, mat="Kollision")


def mulde(n, k, x, z, l, b, farbe, gier=0.0, h=1.35):
    a, c = _achsen(gier)
    o = auf(x, z, 0.02)
    u = [o + a * sx * l * 0.34 + c * sz * b * 0.42 + UP * 0.1 for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    t = [o + a * sx * l * 0.5 + c * sz * b * 0.5 + UP * h for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    fa = R.f(farbe, R.LACK)
    for i in range(4):
        j = (i + 1) % 4
        m = (u[i] + u[j] + t[i] + t[j]) / 4 - o - UP * 0.6
        R.fl(n, R.MAT, [u[i], u[j], t[j], t[i]], fa, m)
        R.fl(n, R.MAT, [u[i], u[j], t[j], t[i]], R.f(np.array(farbe) * 0.5, R.LACK), -m)
        R.balken(n, t[i], t[j], 0.08, 0.10, fa)
    q = [(p * 0.45 + r * 0.55) for p, r in zip(u, t)]
    R.fl(n, R.MAT, q, R.f((0.13, 0.115, 0.095), R.ASPHALT), UP, [(p[0], p[2]) for p in q])
    R.quader(k, o + UP * h / 2, (l, h, b), ZINK, a, mat="Kollision")


def linie(n, punkte, breit=0.12):
    """Gelbe Markierung auf dem Asphalt, knapp darüber"""
    for a, b in zip(punkte[:-1], punkte[1:]):
        a, b = np.array(a, float), np.array(b, float)
        l = float(np.linalg.norm(b - a))
        t = (b - a) / l
        q = np.array([-t[1], t[0]]) * breit / 2
        m = max(1, int(np.ceil(l / 2.0)))
        for i in range(m):
            e, g = a + t * (l * i / m), a + t * (l * (i + 1) / m)
            p = [auf(*w, 0.075) for w in (e - q, e + q, g + q, g - q)]
            R.fl(n, R.MAT, p, MARKE, UP, [(w[0], w[2]) for w in p])


def drehkreuze(n, fe, k, a, b, farbe, offen=()):
    """Reihe mannshoher Drehkreuze: je Feld Pfosten, Sturz und ein Kreuz aus Armen"""
    a, b = np.array(a, float), np.array(b, float)
    l = float(np.linalg.norm(b - a))
    m = max(2, int(round(l / 1.75)))
    u = v(b[0] - a[0], 0, b[1] - a[1]) / l
    q = np.cross(UP, u)
    w = l / m
    for i in range(m + 1):
        p = auf(*(a + (b - a) * i / m))
        R.quader(n, p + UP * 1.25, (0.12, 2.5, 0.12), farbe, u)
        if i == m:
            break
        mi = auf(*(a + (b - a) * (i + 0.5) / m))
        R.quader(n, mi + UP * 2.42, (w, 0.16, 0.9), farbe, u)
        if i in offen:
            continue
        R.rohr(fe, [mi + UP * 0.05, mi + UP * 2.34], 0.04, ZINK, 6)
        for h in np.linspace(0.35, 2.1, 7):
            for g in (0.5, 0.5 + 2 * np.pi / 3, 0.5 + 4 * np.pi / 3):
                R.balken(fe, mi + UP * h, mi + UP * h + (u * np.cos(g) + q * np.sin(g)) * (w / 2 - 0.12), 0.035, 0.035, ZINK)
        k.vieleck("Kollision", [mi - u * w / 2, mi + u * w / 2, mi + u * w / 2 + UP * 2.4, mi - u * w / 2 + UP * 2.4])


def mauer(n, k, a, b, unten, oben, dick, farbe):
    """Gerade Stützwand mit waagerechter Krone. unten, oben: Höhen über Spielnull"""
    m, t = v((a[0] + b[0]) / 2, (unten + oben) / 2, (a[1] + b[1]) / 2), v(b[0] - a[0], 0, b[1] - a[1])
    l = float(np.linalg.norm(t))
    R.quader(n, m, (l, oben - unten, dick), farbe, t / l, ohne=("-y",))
    R.quader(k, m, (l, oben - unten, dick), farbe, t / l, mat="Kollision")


def nord(b):
    """Zwischen Dach und Arnholdbad: Stellplätze der Anhänger am Zaun, Lager am Hofrand, Tor zur Lennéstraße"""
    n, fe, k = b.netz("hofnord_mittel"), b.netz("hofnord_fein"), b.netz("hofnord_kollision")
    grau = R.f((0.26, 0.27, 0.27), R.LACK)
    zaun(n, k, [(-104.6, 81.4), (-104.6, 77.6)], 2.2, MATTE, grau)
    fluegel(n, k, (-104.6, 77.4), (-108.6, 75.2), 2.2, grau, MATTE)
    zaun(n, k, [(-104.6, 72.6), (-104.6, -24.0)], 2.2, MATTE, grau)
    # Anhänger am Zaun, in der Reihenfolge des Luftbilds von West nach Ost
    for z, l, br, farbe, tafel in ((37.5, 4.6, 2.4, HELL, None), (22.0, 4.6, 2.4, HELL, (0.45, 0.10, 0.02)), (-14.5, 4.6, 2.4, HELL, (0.025, 0.025, 0.028)), (-21.3, 3.4, 2.2, HELL, None)):
        anhaenger(n, fe, k, -102.7, z, l, br, farbe, np.pi / 2, -1, tafel)
    container(n, fe, k, -102.7, 12.2, 6.2, 2.5, (0.16, 0.17, 0.17), 2.5, np.pi / 2)
    container(n, fe, k, -102.7, 2.2, 9.3, 2.5, GELB, 2.7, np.pi / 2)
    container(n, fe, k, -102.7, -7.3, 6.1, 2.45, GELB, 2.6, np.pi / 2, -1)
    anhaenger(n, fe, k, -100.8, 55.5, 4.1, 2.4, BRAUN, 0.0, -1, (0.40, 0.12, 0.02))
    for x in (-101.4, -99.9):
        stapel(n, k, x, 64.5, 1.25, 6.0, 4, (0.115, 0.118, 0.12))
    for z in (67.5, 60.5):
        anhaenger(n, fe, k, -106.2, z, 3.8, 1.7, (0.40, 0.40, 0.39) if z > 65 else (0.20, 0.21, 0.21), np.pi / 2, 1, None, 1.9, -1)
    # Hofrand
    container(n, fe, k, -116.5, 77.5, 6.1, 3.1, HELL, 2.75, 0.0, 1)
    mulde(n, k, -117.3, 69.5, 4.3, 2.1, (0.20, 0.035, 0.018))
    for i, (x, z) in enumerate(((-118.0, 66.5), (-116.9, 66.0), (-115.6, 65.6), (-117.6, 65.1), (-118.1, 63.9), (-117.0, 63.7))):
        p = auf(x, z, 0.02)
        n.rohr(R.MAT, [p, p + UP * 1.0], 0.55, 14, farbe=R.f((0.33, 0.32, 0.30), R.BETON))
        R.quader(k, p + UP * 0.5, (0.9, 1.0, 0.9), ZINK, mat="Kollision")
    for i in range(4):                                                # Sitzstufen von Fahrbahntribünen, gestapelt
        for x in (-118.2, -116.0):
            stapel(n, k, x, 46.3 + 3.3 * i, 2.1, 3.0, 5 if i % 2 else 4, (0.12, 0.125, 0.128), 0.26, 0.12)
    container(n, fe, k, -119.2, -32.5, 6.3, 3.4, HELL, 2.8, np.pi / 2)
    beton = R.f(R.B_MITTEL, R.BETON)
    mauer(n, k, (-120.0, 82.0), (-111.5, 82.0), 1.9, 4.02, 0.25, beton)
    mauer(n, k, (-111.5, 82.0), (-102.6, 82.0), 2.6, 4.32, 0.25, beton)
    zaun(n, k, [(-120.0, 81.8), (-104.6, 81.8)], 1.6, MATTE, grau)
    mauer(n, k, (-120.1, 82.0), (-120.1, -29.0), 2.8, 4.15, 0.22, beton)
    # Hoftor: fester Zaun zum Bad hin, der große Flügel steht offen am Zaun
    gruen = R.f(GRUEN, R.LACK)
    zaun(n, k, [(-124.5, -37.5), (-111.6, -43.0)], 2.3, ZAUN, gruen)
    fluegel(n, k, (-111.4, -43.0), (-107.6, -31.0), 2.3, gruen, ZAUN)
    # Weg am Nebenplatz entlang nach Westen, am Ende die Drehkreuze zum Parkplatz
    zaun(n, k, [(-103.0, 129.5), (-103.0, 127.4)], 2.4, ZAUN, gruen)
    drehkreuze(n, fe, k, (-102.8, 128.5), (-90.4, 128.5), gruen, (6,))
    fluegel(n, k, (-90.2, 128.5), (-86.6, 128.5), 2.4, gruen, ZAUN)
    linie(n, [(-104.0, 48.5), (-98.4, 48.5), (-98.4, 31.0), (-98.9, -27.0), (-104.0, -27.0)])


def west(b):
    """Streifen zwischen Umgang und Nebenplatz: weiße Stützwand mit hohem Fangzaun, davor Anhänger; südlich der Platz mit den Lagercontainern"""
    n, fe, k = b.netz("hofwest_mittel"), b.netz("hofwest_fein"), b.netz("hofwest_kollision")
    gruen = R.f(GRUEN, R.LACK)
    weiss = R.f((0.33, 0.325, 0.31), R.BETON)
    x0, x1, z0 = -86.0, 17.4, 81.75
    mauer(n, k, (x0, z0), (x1, z0), 3.3, 4.95, 0.24, weiss)
    P = np.linspace(x0, x1, 22)
    for a in P:
        R.rohr(n, [v(a, 4.9, z0), v(a, 9.6, z0)], 0.05, gruen, 6)
    for y in (4.97, 9.6):
        R.rohr(n, [v(x0, y, z0), v(x1, y, z0)], 0.025, gruen)
    for y0, y1, mat in ((4.97, 6.9, ZAUN), (6.9, 9.6, R.NETZ)):
        for a, c in zip(P[:-1:3], P[3::3]):
            n.vieleck(mat, [v(a, y0, z0), v(c, y0, z0), v(c, y1, z0), v(a, y1, z0)], (1, 0, 0, 1), [(a, y0), (c, y0), (c, y1), (a, y1)])
    k.vieleck("Kollision", [v(x0, 4.8, z0), v(x1, 4.8, z0), v(x1, 7.5, z0), v(x0, 7.5, z0)])
    # Stirnseiten des Nebenplatzes: Hinter den Toren steht der Ballfang aus sport_feld.gd, hier die Stücke bis zu den Ecken
    for x in (x0, x1):
        for z1, z2 in ((z0, 95.4), (135.8, 148.6)):
            zaun(n, k, [(x, z1), (x, z2)], 5.0, ZAUN, gruen, 4.5)
    z = 79.9
    container(n, fe, k, -81.0, z, 9.0, 2.45, GELB, 2.7)
    for x, l, farbe, tafel in ((-64.3, 2.5, HELL, None), (-56.8, 4.5, HELL, (0.30, 0.30, 0.29)), (-50.3, 3.6, ROT, None), (-32.3, 5.2, (0.045, 0.040, 0.038), (0.42, 0.13, 0.02)), (-21.3, 4.5, HELL, (0.028, 0.028, 0.030)),
                               (-13.5, 4.0, (0.42, 0.40, 0.38), ROT), (-6.0, 4.6, HELL, None), (0.9, 4.7, ROT, (0.45, 0.43, 0.40)), (34.2, 4.0, HELL, None), (40.5, 3.0, (0.06, 0.06, 0.063), None)):
        anhaenger(n, fe, k, x, z, l, 2.3, farbe, 0.0, -1, tafel)
    linie(n, [(-72.5, 77.9), (-62.0, 78.15), (17.0, 78.15), (19.5, 77.5), (27.0, 77.5), (30.0, 78.15), (58.0, 78.15), (64.0, 76.9)])
    # Zufahrt und Lager südlich des Nebenplatzes
    zaun(n, k, [(25.6, 81.6), (25.6, 114.0)], 2.2, ZAUN, gruen)
    zaun(n, k, [(26.0, 81.5), (64.0, 81.5)], 2.0, ZAUN, gruen)
    mauer(n, k, (26.0, 81.72), (64.2, 81.72), 2.9, 4.5, 0.2, R.f(R.B_MITTEL, R.BETON))
    for x, zz, l, farbe in ((27.3, 88.0, 12.2, (0.20, 0.29, 0.25)), (32.0, 88.1, 12.2, HELL), (37.6, 88.0, 12.1, (0.40, 0.41, 0.40)), (40.1, 88.0, 12.1, (0.43, 0.44, 0.43))):
        container(n, fe, k, x, zz, l, 2.44, farbe, 2.6, np.pi / 2)
    for x in (29.6, 34.6):
        container(n, fe, k, x, 85.0, 6.0, 2.0, (0.30, 0.31, 0.30), 2.3, np.pi / 2)
    container(n, fe, k, 51.1, 83.3, 12.2, 2.44, (0.040, 0.16, 0.24), 2.6, 0.0, -1)
    # Parkende Lagerboxen weiter westlich am Weg
    for zz in (109.8, 122.8):
        container(n, fe, k, 27.5, zz, 6.1, 4.6, (0.085, 0.17, 0.060), 2.5, np.pi / 2)


def sued(b):
    """Südwestlicher Zugang und Streifen zum Parkplatz"""
    n, fe, k = b.netz("hofsued_mittel"), b.netz("hofsued_fein"), b.netz("hofsued_kollision")
    gruen = R.f(GRUEN, R.LACK)
    # Zaun zum Parkplatz mit gelben und schwarzen Blenden
    zaun(n, k, [(98.3, 64.6), (98.3, 24.0)], 2.1, ZAUN, gruen)
    for i, z in enumerate(np.arange(62.0, 40.0, -3.4)):
        p, q = auf(98.22, z, 0.35), auf(98.22, z - 3.0, 0.35)
        R.fl(n, R.MAT, [p, q, q + UP * 1.5, p + UP * 1.5], R.f(GELB if i % 3 else (0.028, 0.028, 0.030), R.TUCH), v(-1, 0, 0))
        R.fl(n, R.MAT, [p + v(0.05, 0, 0), q + v(0.05, 0, 0), q + v(0.05, 1.5, 0), p + v(0.05, 1.5, 0)], R.f((0.33, 0.33, 0.32), R.TUCH), v(1, 0, 0))
    # Kassenhaus mit umlaufendem Dach und Fensterband
    o = auf(99.6, 67.5)
    R.quader(n, o + UP * 1.25, (3.0, 2.5, 3.4), R.f((0.055, 0.14, 0.12), R.TAFELN), ohne=("-y",))
    R.quader(n, o + UP * 2.58, (3.5, 0.16, 3.9), R.f((0.38, 0.39, 0.38), R.LACK))
    for hin, r, h_, br in ((v(-1, 0, 0), v(0, 0, 1), 1.51, 2.6), (v(0, 0, 1), v(1, 0, 0), 1.71, 2.2)):
        m = o + hin * h_ + UP * 1.55
        R.fl(n, R.MAT, [m - r * br / 2 - UP * 0.45, m + r * br / 2 - UP * 0.45, m + r * br / 2 + UP * 0.45, m - r * br / 2 + UP * 0.45], R.f((0.04, 0.045, 0.05), R.FENSTER), hin)
        R.quader(fe, m - UP * 0.5 + hin * 0.1, (0.26, 0.05, br) if abs(hin[0]) > 0.5 else (br, 0.05, 0.26), ZINK)
    R.quader(k, o + UP * 1.3, (3.0, 2.6, 3.4), ZINK, mat="Kollision")
    # Drehkreuze des Zugangs, dahinter der überdachte Gang
    drehkreuze(n, fe, k, (99.0, 70.6), (99.0, 79.4), gruen, (2,))
    zaun(n, k, [(99.0, 79.6), (64.5, 81.5)], 2.1, ZAUN, gruen)
    mauer(n, k, (99.1, 79.85), (64.2, 81.75), 2.6, 4.48, 0.22, R.f(R.B_MITTEL, R.BETON))
    # Feuerwehrfläche und Sperrfläche am Rand des Umgangs
    linie(n, [(75.2, 81.0), (75.2, 73.7), (87.6, 73.7), (87.6, 81.0), (75.2, 81.0)])
    s = b.netz("schrift_hofsued_mittel")
    p = auf(81.4, 77.3, 0.08)
    R.text(s, "FW", p + v(0, 0, 0.6), v(1, 0, 0), v(0, 0, -1), 1.2, (0.56, 0.38, 0.03), 0.0, mitte=True)
    linie(n, [(97.8, 61.0), (88.5, 61.0), (96.3, 46.5), (97.8, 46.5)])
    # Streifen am Dach entlang
    container(n, fe, k, 101.2, -21.5, 9.2, 2.6, GELB, 2.7, np.pi / 2)
    anhaenger(n, fe, k, 100.9, -3.4, 4.6, 2.4, HELL, np.pi / 2, -1, None)
    container(n, fe, k, 100.6, -10.5, 3.2, 2.3, (0.30, 0.31, 0.31), 2.2, np.pi / 2)
    container(n, fe, k, 100.1, 3.5, 4.0, 1.7, (0.13, 0.085, 0.055), 2.0, np.pi / 2, 0)
    zaun(n, k, [(98.9, 24.0), (102.9, 24.0), (102.9, 42.5), (98.9, 42.5)], 2.1, ZAUN, gruen)


def bauen(b):
    nord(b)
    west(b)
    sued(b)
    return b
