"""Margon Arena (Bodenbacher Straße), nur außen.
Aufruf: python margon.py <ausgabeordner>

Achsenkreuz: s quer zur Halle nach Osten, t längs nach Süden, im Spiel um 32,82 Grad gedreht bei (5452.2, 3171.2), y = Spielhöhe. Grundriss aus dem
städtischen Luftbild, Dachhöhen aus dem LoD2-Dach der Stadt (First 16,1 m, Ostwand 8,3 m, Westdach 10,1 m, Südbauten 9,0 bis 9,9 m), Fassaden nach Fotos
auf Wikimedia Commons. Angenommen: Höhe der Schornsteine, Fensterteilung der Ostseite, Türen. Innen ist nichts gebaut: Das Gelände der Karte steigt im
Haus von 0,8 auf 4,4 m, ein Hallenboden läge darunter.
"""
import sys

import numpy as np

from ballsport import zu
from eishalle import fenster, gelaender
from netz import Netz, eins, festkoerper, schreibe

ORANGE, GELB, ROT = (0.70, 0.30, 0.15), (0.76, 0.59, 0.36), (0.66, 0.11, 0.15)
FLIESE, WEISS, METALL = (0.74, 0.735, 0.72), (0.78, 0.78, 0.77), (0.66, 0.68, 0.69)
DUNKEL, STAHL, BETON, KIES = (0.16, 0.165, 0.175), (0.50, 0.51, 0.52), (0.60, 0.59, 0.57), (0.33, 0.315, 0.30)
OST, WEST, LANG = 33.2, -19.0, 64.0
R = 45.6                     # Radius des Hallendachs, Scheitel bei s = 8


def dach(s):
    s = np.asarray(s, float)
    return 16.1 - (R - np.sqrt(R * R - (s - 8.0) ** 2))


def reihum(p):
    p = np.asarray(p, float)
    x, z = p[:, 0], p[:, 1]
    return p[::-1] if (x * np.roll(z, -1) - np.roll(x, -1) * z).sum() > 0 else p


def versetzt(p, d):
    """Umriss um d nach innen versetzt (Laufrichtung aus reihum: außen liegt rechts)"""
    m = len(p)
    v = [eins(p[(i + 1) % m] - p[i]) for i in range(m)]
    o = [p[i] + np.array([v[i][1], -v[i][0]]) * d for i in range(m)]
    aus = []
    for i in range(m):
        a, u, b, w = o[i - 1], v[i - 1], o[i], v[i]
        k = u[0] * w[1] - u[1] * w[0]
        aus.append(b if abs(k) < 1e-3 else a + u * (((b - a)[0] * w[1] - (b - a)[1] * w[0]) / k))
    return np.array(aus)


def block(n, p, y0, y1, farbe, art, dachfarbe, dachart, oeffnungen=None, attika=0.45):
    """Flachbau über einem Umriss mit Attika. oeffnungen: {Seite: [(a0, a1, y0, y1)]} bleiben offen"""
    p = reihum(p)
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        n.lochwand(a, b - a, np.hypot(*(b - a)), y0, y1, (oeffnungen or {}).get(i, []), farbe, art, koll=True)
    innen = versetzt(p, 0.35)
    m = len(p)
    ring = [(i, (i + 1) % m) for i in range(m)]
    n.viele([zu([(p[i][0], y1, p[i][1]), (p[j][0], y1, p[j][1]), (innen[j][0], y1, innen[j][1]), (innen[i][0], y1, innen[i][1])], (0, 1, 0)) for i, j in ring], WEISS, 0)
    n.viele([[(innen[j][0], y1 - attika, innen[j][1]), (innen[i][0], y1 - attika, innen[i][1]), (innen[i][0], y1, innen[i][1]), (innen[j][0], y1, innen[j][1])] for i, j in ring], WEISS, 0)
    n.prisma(innen, y1 - attika - 0.1, y1 - attika, dachfarbe, dachart, seiten=False, koll=True)
    return p


def giebel(n, t, vz, fein):
    """Stirnseite der gewölbten Halle (vz -1 Nord, 1 Süd): Blende, im Norden Fensterband unter dem Dachrand, darunter orange Tafeln"""
    s = np.linspace(0, OST, 23)
    o = dach(s)
    lagen = [(0.0, 0.45, WEISS, 0), (0.45, 1.45, DUNKEL, 10), (1.45, None, ORANGE, 11)] if vz < 0 else [(0.0, 0.45, WEISS, 0), (0.45, None, ORANGE, 11)]
    for a, b, f, art in lagen:
        Q = []
        for i in range(len(s) - 1):
            u = (o[i] - b, o[i + 1] - b) if b else (4.0, 4.0)
            Q.append(zu([(s[i], min(u[0], o[i] - a), t), (s[i + 1], min(u[1], o[i + 1] - a), t), (s[i + 1], o[i + 1] - a, t), (s[i], o[i] - a, t)], (0, 0, vz)))
        n.viele(Q, f, art, koll=True)
    if fein and vz < 0:
        x = np.arange(0.0, OST, 1.11)
        n.balken([(v, dach(v) - 1.45, t + vz * 0.03) for v in x], [(v, dach(v) - 0.45, t + vz * 0.03) for v in x], 0.09, 0.08, WEISS, 0)
    if vz > 0:
        for a in (5.0, 9.0, 13.0, 17.0, 21.0):          # schräge Fenster
            q = [(a, 11.3, t + 0.03), (a + 0.9, 11.3, t + 0.03), (a + 1.9, 13.0 - a * 0.05, t + 0.03), (a + 1.0, 13.0 - a * 0.05, t + 0.03)]
            n.viele([q], DUNKEL, 10)
            if fein:
                n.balken([q[i] for i in range(4)], [q[(i + 1) % 4] for i in range(4)], 0.10, 0.10, WEISS, 0, oben=(0, 0, 1))


def halle(n, fein):
    # Dach: zehn Felder, jedes steigt nach Norden um einen Meter an und endet dort in einem Oberlicht
    s = np.linspace(-0.4, OST + 0.6, 24 if fein else 9)
    y = dach(s)
    h = 1.0 * np.clip((s - 0.6) / 1.5, 0, 1) * np.clip((31.5 - s) / 4.0, 0, 1)
    feld = LANG / 10
    D, V, L = [], [], []
    for k in range(10):
        a, b = k * feld, (k + 1) * feld
        for i in range(len(s) - 1):
            D.append([(s[i], y[i], b), (s[i + 1], y[i + 1], b), (s[i + 1], y[i + 1] + h[i + 1], a), (s[i], y[i] + h[i], a)])
            V.append([(b, s[i]), (b, s[i + 1]), (a, s[i + 1]), (a, s[i])])
            if max(h[i], h[i + 1]) > 0.02:
                L.append(((s[i] + s[i + 1]) / 2 < 25, zu([(s[i], y[i], a), (s[i + 1], y[i + 1], a), (s[i + 1], y[i + 1] + h[i + 1], a), (s[i], y[i] + h[i], a)], (0, 0, -1))))
    n.viele(D, METALL, 6, uv=V, koll=True)
    n.viele([q for g, q in L if g], (0.30, 0.35, 0.39), 10)
    n.viele([q for g, q in L if not g], METALL, 0)
    for t, vz in ((-1.5, -1), (LANG + 1.5, 1)):          # Dachüberstand an den Giebeln
        g = 0.0 if vz < 0 else LANG
        i = range(len(s) - 1)
        n.viele([zu([(s[j], y[j], g), (s[j + 1], y[j + 1], g), (s[j + 1], y[j + 1], t), (s[j], y[j], t)], (0, 1, 0)) for j in i], METALL, 0)
        n.viele([zu([(s[j], y[j] - 0.3, g), (s[j + 1], y[j + 1] - 0.3, g), (s[j + 1], y[j + 1] - 0.3, t), (s[j], y[j] - 0.3, t)], (0, -1, 0)) for j in i], WEISS, 0)
        n.viele([zu([(s[j], y[j] - 0.3, t), (s[j + 1], y[j + 1] - 0.3, t), (s[j + 1], y[j + 1], t), (s[j], y[j], t)], (0, 0, vz)) for j in i], STAHL, 0)
    giebel(n, 0.0, -1, fein)
    giebel(n, LANG, 1, fein)
    # Ostwand über der Böschung: weiße Tafeln, Fensterband mit roten Rahmen
    oben = float(dach(OST))
    n.lochwand((OST, LANG), (0, -1), LANG, 1.5, oben, [(1.5, LANG - 1.5, 5.9, 7.5)], WEISS, 4, koll=True)
    fenster(n, (OST - 0.12, LANG - 1.5), (0, -1), LANG - 3.0, 5.9, 7.5, 2.03, 0)
    if fein:
        x = np.linspace(1.5, LANG - 1.5, 31)
        n.balken([(OST - 0.02, 5.9, v) for v in x], [(OST - 0.02, 7.5, v) for v in x], 0.12, 0.12, ROT, 0)
        for v in (5.9, 7.5):
            n.balken([(OST, v, 1.5)], [(OST, v, LANG - 1.5)], 0.14, 0.14, ROT, 0)
    # First: Kappe, geneigtes Glas nach Westen, Westdach
    f0, f1, w0 = (-0.4, float(dach(-0.4))), (-4.7, 11.75), (WEST - 2.3, 10.15)
    a, b = -1.5, LANG + 1.5
    flaeche = lambda p, q, c, d: zu([(p[0], p[1], c), (p[0], p[1], d), (q[0], q[1], d), (q[0], q[1], c)], (0, 1, 0))
    n.viele([flaeche((f0[0], f0[1] + 0.02), (-1.1, 14.95), a, b)], STAHL, 0, koll=True)
    n.viele([flaeche((-1.1, 14.95), f1, a, b)], (0.27, 0.33, 0.37), 10, koll=True)
    if fein:
        t = np.linspace(a, b, 46)
        n.balken([(-1.1, 14.99, v) for v in t], [(f1[0], f1[1] + 0.04, v) for v in t], 0.07, 0.07, WEISS, 0)
        for k in (0.33, 0.66):
            p = (-1.1 + (f1[0] + 1.1) * k, 14.98 + (f1[1] - 14.95) * k)
            n.balken([(p[0], p[1], a)], [(p[0], p[1], b)], 0.06, 0.06, WEISS, 0)
    n.viele([flaeche(f1, w0, a, b)], (0.66, 0.71, 0.69), 6, uv=[[(a, f1[0]), (b, f1[0]), (b, w0[0]), (a, w0[0])]], koll=True)
    n.viele([zu([(f1[0], f1[1] - 0.35, a), (f1[0], f1[1] - 0.35, b), (w0[0], w0[1] - 0.35, b), (w0[0], w0[1] - 0.35, a)], (0, -1, 0))], (0.45, 0.45, 0.45), 0)
    n.viele([zu([(w0[0], w0[1] - 0.35, a), (w0[0], w0[1] - 0.35, b), (w0[0], w0[1], b), (w0[0], w0[1], a)], (-1, 0, 0))], STAHL, 0)
    for t, vz in ((0.0, -1), (LANG, 1)):          # Stirnseiten unter Westdach und Glas
        q = [(WEST, 3.0), (0.0, 3.0), (0.0, f0[1]), (-1.1, 14.95), f1, (WEST, 10.35)]
        n.viele([zu([(x, v, t) for x, v in r], (0, 0, vz)) for r in ([q[0], q[1], (0.0, 11.5), (WEST, 10.3)], [(WEST, 10.3), (0.0, 11.5), (f1[0], 11.7), (f1[0], 11.7)])], GELB, 11, koll=True)
        n.viele([zu([(x, v, t) for x, v in r], (0, 0, vz)) for r in ([(f1[0], 11.7), (0.0, 11.5), (0.0, f0[1]), (-1.1, 14.95)],)], (0.27, 0.33, 0.37), 10)
        n.viele([zu([(x, v, t + vz * 1.5) for x, v in r], (0, 0, vz)) for r in ([(w0[0], w0[1] - 0.35), (f1[0], f1[1] - 0.35), f1, w0],)], STAHL, 0)
    # Rote Rahmen am First
    for g, vz in ((0.0, -1), (LANG, 1)):
        z = g + vz * 2.6
        u = 8.9 if vz < 0 else 9.3
        P = [((-1.6, u, z), (-1.6, 17.0, z)), ((0.1, u, z), (0.1, 17.0, z)), ((-1.75, 16.9, z), (0.25, 16.9, z)), ((-1.6, u + 0.1, z), (0.1, 13.0, z)), ((0.1, 13.0, z), (-1.6, 16.8, z)),
             ((-1.6, 16.9, z), (-1.6, 16.9, g)), ((0.1, 16.9, z), (0.1, 16.9, g)), ((0.1, u, z), (0.1, 16.8, g))]
        n.balken([p[0] for p in P], [p[1] for p in P], 0.32, 0.32, ROT, 0, enden=True)


def westseite(n, fein):
    """Seite zum Stadion: unten Fliesen, Fensterband, orange Tafeln unter dem Dachüberstand, in der Mitte ein hohes Glasfeld. Davor die Ebene über der Tribüne"""
    loch = [(1.5, 24.0, 6.0, 7.0), (25.5, 38.5, 5.05, 9.6), (40.0, LANG - 1.5, 6.0, 7.0)]
    n.lochwand((WEST, 0.0), (0, 1), LANG, 0.3, 7.0, loch, FLIESE, 3, koll=True)
    n.lochwand((WEST, 0.0), (0, 1), LANG, 7.0, 10.3, loch, ORANGE, 11, koll=True)
    for a, b, c, d in loch:
        fenster(n, (WEST + 0.12, a), (0, 1), b - a, c, d, 1.3, 0)
    if fein:
        for v in np.arange(3.2, LANG, 6.4):          # Konsolen unter dem Dachrand
            n.viele([q for z, r in ((v - 0.15, -1), (v + 0.15, 1)) for q in [zu([(WEST, 9.0, z), (WEST, 10.0, z), (WEST - 2.0, 9.8, z), (WEST - 2.0, 9.55, z)], (0, 0, r))]], DUNKEL, 0)
            n.viele([zu([(WEST, 9.0, v - 0.15), (WEST, 9.0, v + 0.15), (WEST - 2.0, 9.55, v + 0.15), (WEST - 2.0, 9.55, v - 0.15)], (0, -1, 0))], DUNKEL, 0)
        for y in (6.2, 7.35, 8.5):
            n.balken([(WEST + 0.04, y, 25.5)], [(WEST + 0.04, y, 38.5)], 0.08, 0.08, WEISS, 0)
    n.kasten((-23.9, 4.75, 1.0), (WEST, 5.0, 63.0), BETON, 8, koll=True)
    n.lochwand((-23.9, 1.0), (0, 1), 62.0, 0.3, 4.75, [], FLIESE, 3, koll=True)
    if fein:
        for z in (1.1, 62.9):
            gelaender(n, [(-23.8, 5.0, z), (WEST, 5.0, z)])


def nordbau(n, fein):
    a = [(-21.3, -17.5), (-2.0, -17.4), (-1.0, -13.2), (6.9, -15.4), (7.0, -13.7), (0.0, -1.0), (-21.6, -3.6)]
    b = [(7.0, -14.2), (30.3, -22.8), (32.4, -0.3), (0.0, -0.3), (0.0, -6.0)]
    hell = (0.56, 0.55, 0.53)
    # Vorbau West: zwei Geschosse, dunkles Glas in hellem Rahmen
    p = reihum(a)
    def seite(u, v):
        return next(i for i in range(len(p)) if np.allclose(p[i], u) and np.allclose(p[(i + 1) % len(p)], v))
    nord, ein = seite((-2.0, -17.4), (-21.3, -17.5)), seite((6.9, -15.4), (-1.0, -13.2))
    l1 = np.hypot(7.9, 2.2)
    block(n, a, 0.3, 9.9, FLIESE, 3, hell, 1, {nord: [(0.8, 18.5, 1.9, 4.9), (0.8, 18.5, 5.6, 8.9)], ein: [(0.5, l1 - 0.5, 4.5, 7.8), (0.5, l1 - 0.5, 8.1, 9.2)]})
    for c, d in ((1.9, 4.9), (5.6, 8.9)):
        fenster(n, (-2.8, -17.27), (-1, 0), 17.7, c, d, 1.48, 2 / 16)
    u = eins(np.array([-7.9, 2.2]))
    o = np.array([6.9, -15.4]) + u * 0.5 + np.array([0.26, 0.96]) * 0.15
    fenster(n, o, u, l1 - 1.0, 4.5, 7.8, 1.0, 2 / 16)
    fenster(n, o, u, l1 - 1.0, 8.1, 9.2, 1.0, 0)
    # Ostteil: weiße Fliesen mit kleinen quadratischen Fenstern
    p = reihum(b)
    k = seite((30.3, -22.8), (7.0, -14.2))
    l2 = np.hypot(23.3, 8.6)
    lo = [(x, x + 1.3, 5.6, 6.9) for x in (3.0, 7.0, 11.0, 15.0, 19.0)]
    o2 = seite((32.4, -0.3), (30.3, -22.8))
    lp = [(x, x + 1.3, 5.6, 6.9) for x in (4.0, 9.0, 14.0)]
    block(n, b, 1.5, 8.9, FLIESE, 3, hell, 1, {k: lo, o2: lp})
    for start, ende, ll in (((30.3, -22.8), (7.0, -14.2), lo), ((32.4, -0.3), (30.3, -22.8), lp)):
        s0, v = np.array(start), eins(np.array(ende) - np.array(start))
        nach = np.array([-v[1], v[0]])              # Außenseite rechts der Laufrichtung
        for x0, x1, c, d in ll:
            q = s0 + v * x0 - nach * 0.14
            fenster(n, q, v, x1 - x0, c, d, 1.3, 0)
            if fein:
                w = [s0 + v * x + nach * 0.03 for x in (x0, x1)]
                e = [(w[0][0], c, w[0][1]), (w[1][0], c, w[1][1]), (w[1][0], d, w[1][1]), (w[0][0], d, w[0][1])]
                n.balken(e, e[1:] + e[:1], 0.16, 0.16, WEISS, 0)
    # Freitreppe zum Eingang auf 4,5 m
    oben, unten = np.array([(0.4, -16.6), (5.9, -20.1)]), np.array([(-3.6, -24.7), (1.4, -27.9)])
    n.prisma([(-1.0, -13.3), (6.9, -15.5), oben[1], oben[0]], 1.5, 4.5, BETON, 8, koll=True)
    st = 15
    for i in range(st):
        f = (i + 1) / st
        n.prisma([oben[0], oben[1], oben[1] + (unten[1] - oben[1]) * f, oben[0] + (unten[0] - oben[0]) * f], 1.5, 4.5 - 2.2 * f + 0.0, BETON, 8, koll=True)
    if fein:
        for q in (0, 1):
            g = [(oben[q][0] + (unten[q][0] - oben[q][0]) * f, 4.5 - 2.2 * f, oben[q][1] + (unten[q][1] - oben[q][1]) * f) for f in (0.0, 1.0)]
            gelaender(n, g)
        m0, m1 = oben.mean(0), unten.mean(0)
        gelaender(n, [(m0[0], 4.5, m0[1]), (m1[0], 2.3, m1[1])])
    n.balken([(6.6, 9.3, -19.2)], [(2.1, 2.2, -28.6)], 0.35, 0.5, ROT, 0, enden=True)


def suedbauten(n, fein):
    for p, y in (([(-11.6, 67.3), (-0.9, 66.6), (-0.5, 78.0), (-10.8, 78.6)], 9.9), ([(1.1, 65.8), (15.6, 64.9), (16.1, 80.5), (1.8, 80.7)], 9.7), ([(17.9, 65.7), (33.6, 64.9), (32.7, 82.3), (18.2, 82.0)], 9.0)):
        q = reihum(p)
        m = q.mean(0)
        loch = {}
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]
            if (a[1] + b[1]) / 2 > 77:                # Südseiten: ein Fensterband
                l = np.hypot(*(b - a))
                loch[i] = [(1.5, l - 1.5, 5.6, 7.1)]
                v = eins(b - a)
                fenster(n, a + v * 1.5 + np.array([v[1], -v[0]]) * 0.14, v, l - 3.0, 5.6, 7.1, 1.4, 0)
        block(n, p, 0.5, y, FLIESE, 3, KIES, 5, loch)
        n.kasten((m[0] - 1.0, y - 0.5, m[1] - 2.0), (m[0] + 1.0, y + 1.3, m[1] + 2.0), WEISS, 0)
    # Verbindung zwischen Halle und Südbauten
    n.kasten((WEST, 0.5, LANG), (OST - 0.5, 8.2, 66.0), FLIESE, 3, koll=True)


def technik(n, fein):
    """Östlich der Halle: Stützmauer der Böschung, zwei Abgasrohre, zwei Lüftungstrommeln"""
    n.balken([(34.0, 3.4, -14.0)], [(39.0, 3.4, 42.4)], 0.35, 3.6, WEISS, 5, enden=True, koll=True)
    k = 12 if fein else 6
    for x, z in ((40.3, 23.2), (41.4, 22.5)):
        n.rohr([(x, 1.5, z)], [(x, 25.0, z)], 0.38, METALL, 0, n=k, deckel=True, koll=True)
    if fein:
        n.balken([(40.9, 2.0, 23.5), (41.2, 2.0, 23.3)], [(40.9, 24.5, 23.5), (41.2, 24.5, 23.3)], 0.05, 0.05, STAHL, 0)
        y = np.arange(2.4, 24.5, 0.6)
        n.balken([(40.9, v, 23.5) for v in y], [(41.2, v, 23.3) for v in y], 0.03, 0.03, STAHL, 0)
    for x, z in ((38.9, 27.0), (38.9, 29.8)):
        n.rohr([(x, 1.5, z)], [(x, 5.6, z)], 1.15, (0.62, 0.63, 0.64), 2, n=2 * k, deckel=True, koll=True)


def bauen(fein):
    n = Netz()
    n.mat = "Huelle"
    for f in (halle, westseite, nordbau, suedbauten, technik):
        f(n, fein)
    return n


if __name__ == "__main__":
    h, f = bauen(True), bauen(False)
    schreibe(sys.argv[1] + "/margon.glb", {"nah": h, "fern": f, "kollision": festkoerper(h)})
