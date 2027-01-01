"""Neubauten der Freiberger Straße mit eigenem Modell: Kontorhaus Nr. 67 bis 69 (1990er) und die beiden Riegel des Gewerbehofs Nr. 114 (2019).
Aufruf: python strasse.py <Ausgabeordner>

Grundriss des Kontorhauses aus LoD2, der östliche Gewerberiegel fehlt in den Landesdaten und ist am Orthophoto 2025/26 abgenommen. Gliederung nach
freien Fotos auf Wikimedia Commons. Vom westlichen Riegel gibt es kein Foto, er bekommt dieselbe Fassade (Annahme nach dem Orthophoto).
"""
import math
import sys

import numpy as np

from wandbau import Stufe, Wand, schreibe, versetzt, zufall


def verfeinert(P, schritt, rund=()):
    """Linienzug in Stücke von etwa schritt Metern teilen; Abschnitte in rund (Punktnummern) laufen als weicher Bogen"""
    P = [np.array(p, float) for p in P]
    aus = [P[0]]
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        n = max(1, int(round(np.hypot(*(b - a)) / schritt)))
        if i in rund:
            l, r = P[max(i - 1, 0)], P[min(i + 2, len(P) - 1)]
            for k in range(1, n + 1):
                t = k / n
                aus.append(0.5 * (2 * a + (b - l) * t + (2 * l - 5 * a + 4 * b - r) * t * t + (3 * a - l - 3 * b + r) * t ** 3))
        else:
            aus += [a + (b - a) * k / n for k in range(1, n + 1)]
    return aus


# ---------------------------------------------------------------- Kontorhaus, Ursprung (-1090, 0, 335)

KO = np.array([-1090.0, 335.0])
G = 4.00                                     # Gelände


def ko(*p):
    return [np.array(q, float) - KO for q in p]


def achse(st, a, b, nr, erste, letzte):
    """Eine Achse der Straßenfront: Laden, grünes Glasgeschoss, zwei Reihen Paneele mit Fensterpaaren, grünes Dachgeschoss"""
    w = Wand(st, a, b, 31000 + nr)
    L = w.L
    w.recht("Granit", 0, L, G - 1.2, G + 0.35, 0.03)
    pf = 0.34 if nr % 2 == 0 else 0.0
    w.glasfeld(pf, L, [G + 0.35, G + 2.9, G + 3.75], 1.35, -0.12, 1, "Bueroglas", 2, 1, 0.07, 0.08, [1, 1])
    if pf:
        w.leiste("Paneel", 0, pf, G + 0.35, 7.45, -0.12, 0.04, "lr")
    w.leiste("Paneel", 0, L, 7.30, 7.55, -0.12, 0.05, "ou")
    w.leiste("Gruenblech", 0, L, 7.55, 8.5, 0, 0.08, "ou")
    w.glasfeld(0, L, [8.5, 11.0], 0.95, -0.02, 0, "Gruenglas", 3, 2, 0.06, 0.07)
    w.leiste("Gruenblech", 0, L, 11.0, 11.35, 0, 0.10, "ou")
    m = L / 2
    b1 = min(0.44, L * 0.17)
    o = [(m + s * (b1 + 0.17) - b1, m + s * (b1 + 0.17) + b1, y, y + 1.85) for y in (12.35, 15.70) for s in (-1, 1)]
    w.flaeche("Paneel", 11.35, 18.35, o)
    for k, q in enumerate(o):
        w.fenster(*q, "Paneel", 1, False, 0, k // 2, tief=0.14)
    w.leiste("Gruenblech", 0, L, 18.35, 19.15, 0, 0.06, "ou")
    w.glasfeld(0, L, [19.15, 20.95], 0.95, -0.05, 0, "Gruenglas", 3, 5, 0.07, 0.08)
    w.leiste("Paneel", 0, L, 20.95, 21.95, -0.05, 0.12, "ou")


def rueck(st, a, b):
    """Hof- und Giebelseite: Putz in Paneelfarbe, schlichte Fensterreihen (keine Fotos, Annahme)"""
    w = Wand(st, a, b)
    n = max(1, int(round(w.L / 3.2)))
    o, k = [], 0
    for y in (4.6, 8.4, 12.2, 15.6, 18.9):
        for i in range(n):
            m = w.L * (i + 0.5) / n
            o.append((m - 0.8, m + 0.8, y, y + 1.55))
    w.flaeche("Paneel", G - 1.2, 21.95, o, col=(1, 0, 0.5, 0))
    for k, q in enumerate(o):
        w.fenster(*q, "Paneel", 2, False, 0, k, tief=0.15)


def turm(st, m, r, y1, von, bis, glas="Gruenglas"):
    """Gläserner Treppenturm mit weißem Kranz; von, bis: Winkel in Grad (Osten 0, gegen den Uhrzeigersinn)"""
    n = 10
    W = [math.radians(von + (bis - von) * i / n) for i in range(n + 1)]
    K = [m + r * np.array([math.cos(a), -math.sin(a)]) for a in W]
    ys = [G + 0.2] + [y for y in np.arange(7.5, y1 - 1.0, 3.45)] + [y1 - 1.1]
    for i in range(n):
        w = Wand(st, K[i], K[i + 1], 31500)
        w.recht("Granit", 0, w.L, G - 1.2, G + 0.2, 0.02)
        w.glasfeld(0, w.L, ys, w.L, 0, 2, glas, 1, i // 3, 0.07, 0.07)
        if st.s < 2:
            for y in ys[1:-1]:
                w.recht("Gruenblech", 0, w.L, y - 0.28, y + 0.12, 0.06)


def kranz(st, P, y0, y1, vor=0.35):
    """Weißer Dachrand um einen Aufbau"""
    A = versetzt(P, [vor] * len(P))
    for i in range(len(A)):
        a, b = A[i], A[(i + 1) % len(A)]
        Wand(st, a, b).recht("Paneel", 0, float(np.hypot(*(b - a))), y0, y1, 0, (1, 0, 0.5, 0))
    st.flaeche("Paneel", [tuple(p) for p in A], y0, (0.6, 0, 0.5, 0), False)
    st.flaeche("Kies", [tuple(p) for p in A], y1 - 0.02, (0.9, 0, 0.5, 0))


def kontor(st):
    # Front an der Freiberger Straße, Umlauf von der Ecke nach Südwesten
    F = verfeinert(ko((-1074.6, 302.6), (-1077.6, 303.7), (-1080.5, 305.8), (-1092.0, 317.4)), 2.75, (0, 1))
    for i in range(len(F) - 1):
        achse(st, F[i], F[i + 1], i, i == 0, i == len(F) - 2)
    F2 = verfeinert(ko((-1095.6, 321.2), (-1111.6, 337.4)), 2.75)
    for i in range(len(F2) - 1):
        achse(st, F2[i], F2[i + 1], 40 + i, False, False)
    F3 = verfeinert(ko((-1115.2, 342.1), (-1132.0, 359.1)), 2.75)
    for i in range(len(F3) - 1):
        achse(st, F3[i], F3[i + 1], 60 + i, False, False)
    # gebogene Front an der Seitenstraße
    E = verfeinert(ko((-1056.2, 320.4), (-1058.6, 314.6), (-1062.4, 308.4), (-1067.0, 304.0)), 2.6, (0, 1, 2))
    for i in range(len(E) - 1):
        achse(st, E[i], E[i + 1], 80 + i, False, False)
    H = ko((-1132.0, 359.1), (-1123.0, 367.9), (-1075.6, 318.5), (-1070.8, 319.2), (-1067.4, 326.3), (-1056.2, 320.4))
    for a, b in zip(H[:-1], H[1:]):
        rueck(st, a, b)
    # Ecke: runder Glasturm, daneben Glassteinfelder mit grünem Aufsatz
    m = ko((-1071.0, 304.4))[0]
    turm(st, m, 2.15, 26.6, -10, 190)
    for a, b in ((m + np.array([-2.0, 0.3]), F[0]), (E[-1], m + np.array([2.1, 0.2]))):
        w = Wand(st, a, b, 31700)
        w.recht("Glasstein", 0, w.L, G - 1.0, 20.6)
        for y in (7.4, 11.1, 14.6, 18.0):
            w.leiste("Gruenblech", 0, w.L, y, y + 0.45, 0, 0.05, "ou")
        if st.s < 2 and w.L > 1.6:
            for y in (9.0, 12.6, 16.1):
                w.leiste("Gruenblech", w.L / 2 - 0.5, w.L / 2 + 0.5, y - 0.12, y + 0.92, 0, 0.05)
                w.scheibe("Gruenglas", w.L / 2 - 0.38, w.L / 2 + 0.38, y, y + 0.8, 0.06, w.L / 2, 1.2, 2, zufall(int(y)))
        w.glasfeld(0, w.L, [20.6, 22.4, 24.2], 1.1, 0.0, 2, "Gruenglas", 2, 9, 0.09, 0.08)
    # Aufbau hinter dem Eckturm, oben mit weißem Kranz (im Orthophoto ein langgestrecktes Rund)
    s, e = m, ko((-1072.6, 315.4))[0]
    d = (e - s) / np.hypot(*(e - s))
    q = np.array([-d[1], d[0]])
    P = [s + (math.cos(a) * -q - math.sin(a) * d) * 2.15 for a in np.linspace(0, math.pi, 8)] + [e + (math.cos(a) * q + math.sin(a) * d) * 2.15 for a in np.linspace(0, math.pi, 8)]
    if sum(P[i][0] * P[(i + 1) % 16][1] - P[(i + 1) % 16][0] * P[i][1] for i in range(16)) > 0:
        P = P[::-1]
    for i in range(16):
        a, b = P[i], P[(i + 1) % 16]
        Wand(st, a, b).recht("Gruenblech", 0, float(np.hypot(*(b - a))), 21.5, 25.5, -0.05, (1, 0, 0.5, 0))
    kranz(st, P, 25.5, 26.7)
    for v in (-1, 1):
        a = s - q * 2.0 * v + d * 0.6
        K = [a, a + d * 8.0, a + d * 8.0 - q * 2.6 * v, a - q * 2.6 * v]
        if v < 0:
            K = K[::-1]
        if sum(K[i][0] * K[(i + 1) % 4][1] - K[(i + 1) % 4][0] * K[i][1] for i in range(4)) > 0:
            K = K[::-1]
        for i in range(4):
            Wand(st, K[i], K[(i + 1) % 4]).recht("Gruenblech", 0, float(np.hypot(*(K[(i + 1) % 4] - K[i]))), 21.5, 24.2, 0, (1, 0, 0.5, 0))
        st.flaeche("Dachblech", [tuple(p) for p in K], 24.2)
    # Treppentürme in der Straßenfront
    n = np.array([-0.707, -0.707])
    t = np.array([-0.707, 0.707])
    for c, a, b in ((ko((-1093.7, 319.4))[0], F[-1], F2[0]), (ko((-1113.3, 339.9))[0], F2[-1], F3[0])):
        turm(st, c + n * 0.5, 1.75, 26.0, 45, 225)
        for x, y in ((a, c + n * 0.5 - t * 1.75), (c + n * 0.5 + t * 1.75, b)):
            w = Wand(st, x, y)
            w.recht("Gruenblech", 0, w.L, G - 1.0, 21.95)
        K = [c + n * 1.6 + t * -2.0, c + n * 1.6 + t * 2.0, c + n * 0.2 + t * 2.6, c - n * 6.0 + t * 2.6, c - n * 6.0 - t * 2.6, c + n * 0.2 - t * 2.6]
        if sum(K[i][0] * K[(i + 1) % 6][1] - K[(i + 1) % 6][0] * K[i][1] for i in range(6)) > 0:
            K = K[::-1]
        for i in range(6):
            Wand(st, K[i], K[(i + 1) % 6]).recht("Paneel", 0, float(np.hypot(*(K[(i + 1) % 6] - K[i]))), 21.6, 25.0, -0.4 if i in (0, 5) else 0, (1, 0, 0.5, 0))
        kranz(st, K, 25.0, 25.8, 0.2)
    U = [tuple(p) for p in ko((-1071.0, 303.0), (-1074.6, 302.6), (-1077.6, 303.7), (-1080.5, 305.8), (-1132.0, 359.1), (-1123.0, 367.9), (-1075.6, 318.5), (-1070.8, 319.2), (-1067.4, 326.3), (-1056.2, 320.4), (-1058.6, 314.6), (-1062.4, 308.4), (-1067.0, 304.0))]
    st.flaeche("Kies", U, 21.6, (0.92, 0, 0.5, 0))


def kontor_koll():
    st = Stufe(0)
    U = ko((-1071.0, 302.3), (-1074.6, 302.6), (-1077.6, 303.7), (-1080.5, 305.8), (-1132.0, 359.1), (-1123.0, 367.9), (-1075.6, 318.5), (-1070.8, 319.2), (-1067.4, 326.3), (-1056.2, 320.4), (-1058.6, 314.6), (-1062.4, 308.4), (-1067.0, 304.0))
    for i in range(len(U)):
        a, b = U[i], U[(i + 1) % len(U)]
        Wand(st, a, b).recht("K", 0, float(np.hypot(*(b - a))), G - 1.5, 21.6)
    st.flaeche("K", [tuple(p) for p in U], 21.6)
    n, t = np.array([-0.707, -0.707]), np.array([-0.707, 0.707])
    a, b = ko((-1080.5, 305.8), (-1132.0, 359.1))          # Brüstungen und Sockel stehen vor dem Umriss der Karte
    Wand(st, a + n * 0.35, b + n * 0.35).recht("K", 0, float(np.hypot(*(b - a))), G - 1.5, 21.6)
    for c in ko((-1093.7, 319.4), (-1113.3, 339.9)):       # runde Treppentürme, sonst liefe man durch ihr Glas
        P = [c + n * 0.5 + (n * math.sin(w) - t * math.cos(w)) * 1.8 for w in np.linspace(0, math.pi, 9)]
        for x, y in zip(P[:-1], P[1:]):
            Wand(st, x, y).recht("K", 0, float(np.hypot(*(y - x))), G - 1.5, 21.6)
    return st


# ---------------------------------------------------------------- Gewerbehof: x entlang der Straße nach Osten, z = 0 ist die Straßenfront

def band(w, L, y0, y1, felder, seed, stein="Ziegelorange"):
    """Fensterreihe mit schrägen Enden. felder: [(unten links, unten rechts, oben links, oben rechts)]"""
    st = w.st
    tief = 0.22
    lu, lo = 0.0, 0.0
    c = (1, 1, 0.5, 0)
    q = lambda u, y, d=0.0: w.p(u, y, d)          # noqa: E731
    for ul, ur, ol, or_ in felder + [(L, L, L, L)]:
        if st.s < 2 and min(ul - lu, ol - lo) > 0.02:
            st.quad(stein, [q(lu, y0), q(ul, y0), q(ol, y1), q(lo, y1)], w.n, [(lu, y0), (ul, y0), (ol, y1), (lo, y1)], c)
        lu, lo = ur, or_
    if st.s == 2:
        w.recht(stein, 0, L, y0, y1)
    for i, (ul, ur, ol, or_) in enumerate(felder):
        d = 0.05 if st.s == 2 else -tief
        z = zufall(seed, i)
        m = (min(ul, ol) + max(ur, or_)) / 2
        hb = (max(ur, or_) - min(ul, ol)) / 2
        teile = max(1, int(round(2 * hb / 4.0)))       # je Büro ein Raum
        for k in range(teile):
            f0, f1 = k / teile, (k + 1) / teile
            a, b, e, f = ul + (ur - ul) * f0, ul + (ur - ul) * f1, ol + (or_ - ol) * f1, ol + (or_ - ol) * f0
            um = (a + b + e + f) / 4
            st.quad("Bueroglas", [q(a, y0, d), q(b, y0, d), q(e, y1, d), q(f, y1, d)], w.n, [(a - um, y0 - y1), (b - um, y0 - y1), (e - um, 0), (f - um, 0)],
                    (1, 0, zufall(seed, i, k), min(hb / teile / 8, 1)))
        if st.s == 2:
            continue
        R = [(ul, y0), (ur, y0), (or_, y1), (ol, y1)]
        for k in range(4):                    # Leibung und vorstehender heller Blechrahmen
            a, b = R[k], R[(k + 1) % 4]
            st.eck("Stahl", [q(*b, 0.05), q(*a, 0.05), q(*a, -tief), q(*b, -tief)][::-1], (0.8, 0, 0.5, 0))
            v = np.array(b) - np.array(a)
            nn = np.array([v[1], -v[0]]) / np.hypot(*v) * 0.13
            if st.s == 0:
                st.eck("Stahl", [q(a[0] + nn[0], a[1] + nn[1], 0.05), q(b[0] + nn[0], b[1] + nn[1], 0.05), q(*b, 0.05), q(*a, 0.05)], (1, 0, 0.5, 0))
        a, b = max(ul, ol), min(ur, or_)
        n = max(1, int(round((b - a) / 1.25)))
        for k in range(n + 1):
            u = a + (b - a) * k / n
            if st.s == 0:
                w.leiste("Rahmen", u - 0.04, u + 0.04, y0, y1, -tief, -tief + 0.09, "lr", (0.9, 0, 0.5, 0))
            else:
                w.recht("Rahmen", u - 0.045, u + 0.045, y0, y1, -tief + 0.04)
        if st.s == 0:
            for y in (y0, y1 - 0.08):
                w.leiste("Rahmen", min(ul, ol) if y == y0 and ul < ol or y > y0 and ol < ul else max(ul, ol), min(ur, or_), y, y + 0.08, -tief, -tief + 0.09, "ou", (0.9, 0, 0.5, 0))


def gewerbehof(st, L, BT, HT, g, seed):
    """L Länge, BT Tiefe des Büroriegels, HT Tiefe der Halle, g Geländehöhe"""
    H = g + 11.9
    reihen = [(g + 1.0, g + 2.95), (g + 4.75, g + 6.70), (g + 8.50, g + 10.45)]
    f = L / 76.0
    s = 0.62
    front = [
        [(0.0, 7.2, 0.0, 6.6), (11.5, 20.5, 12.1, 21.1), (24.5, 32.0, 23.9, 32.6), (45.0, 52.0, 45.6, 51.4), (56.0, 64.5, 55.4, 65.1), (69.0, 76.0, 69.6, 76.0)],
        [(2.8, 16.2, 2.8, 17.0), (20.0, 28.4, 20.6, 29.0), (31.8, 42.0, 31.2, 41.4), (45.6, 52.4, 46.2, 53.0), (56.4, 63.0, 55.8, 63.6), (66.2, 73.6, 66.8, 73.0)],
        [(0.0, 9.0, 0.0, 9.8), (13.4, 22.8, 12.8, 23.4), (26.2, 34.4, 26.8, 33.8), (37.4, 44.8, 36.8, 45.4), (48.6, 55.2, 49.2, 55.8), (58.8, 65.2, 58.2, 64.6), (68.6, 76.0, 69.2, 76.0)],
    ]
    w = Wand(st, (0, 0), (L, 0), seed)
    w.recht("Granit", 0, L, g - 1.5, g + 0.25, 0.0, (1, 0, 0.5, 0))
    y = g + 0.25
    for (a, b), F in zip(reihen, front):
        w.recht("Ziegelorange", 0, L, y, a)
        band(w, L, a, b, [tuple(q * f for q in r) for r in F], seed + int(a))
        y = b
    w.recht("Ziegelorange", 0, L, y, H)
    # Eingang mit Vordach
    x = 36.4 * f
    if st.s < 2:
        w.leiste("Rahmen", x - 1.6, x + 1.6, g + 0.1, g + 2.95, 0, 0.04)
    w.glasfeld(x - 1.5, x + 1.5, [g + 0.15, g + 2.3, g + 2.9], 1.0, 0.07, 1, "Bueroglas", 3, 7)
    w.leiste("Stahl", x - 2.4, x + 2.4, g + 3.05, g + 3.25, 0, 1.6, "lrou")
    # Stirnseiten: Fensterbänder laufen um die Ecke, dazu ein einzelnes quadratisches Fenster
    for A, E, links in (((0, -BT), (0, 0), False), ((L, 0), (L, -BT), True)):
        w = Wand(st, A, E, seed + 50 + links)
        w.recht("Granit", 0, BT, g - 1.5, g + 0.25, 0.0, (1, 0, 0.5, 0))
        y = g + 0.25
        eck = [(0.0, 5.2, 0.0, 4.5)] if links else [(BT - 5.2, BT, BT - 4.5, BT)]
        mitte = [(BT * 0.62, BT * 0.62 + 1.9, BT * 0.62, BT * 0.62 + 1.9)] if links else [(BT * 0.38 - 1.9, BT * 0.38, BT * 0.38 - 1.9, BT * 0.38)]
        for (a, b), F in zip(reihen, [eck, mitte, eck]):
            w.recht("Ziegelorange", 0, BT, y, a)
            band(w, BT, a, b, F, seed + 90 + int(a) + links)
            y = b
        w.recht("Ziegelorange", 0, BT, y, H)
    HH = g + 8.9
    Wand(st, (L, -BT), (0, -BT)).recht("Ziegelorange", 0, L, HH - 0.2, H)
    for i, (a, b) in enumerate((((0, 0), (L, 0)), ((L, 0), (L, -BT)), ((L, -BT), (0, -BT)), ((0, -BT), (0, 0)))):
        Wand(st, a, b).leiste("Stahl", -0.04, math.dist(a, b) + 0.04, H, H + 0.14, -0.35, 0.05, "lrou", (1, 0, 0.5, 0))
    st.flaeche("Gruendach", [(0, -BT), (0, 0), (L, 0), (L, -BT)], H - 0.05, (0.95, 0, 0.5, 0))
    for k in range(6):
        x = L * (k + 0.7) / 6.5
        st.kasten("Stahl", x - 1.4, x + 1.4, H, H + 0.9, -BT + 1.2, -BT + 2.6)
    # Halle
    T = BT + HT
    for a, b in (((L, -BT), (L, -T)), ((L, -T), (0, -T)), ((0, -T), (0, -BT))):
        w = Wand(st, a, b, seed + 200)
        l = math.dist(a, b)
        w.recht("Beton", 0, l, g - 1.5, g + 0.7)
        w.recht("Hallenblech", 0, l, g + 0.7, HH)
        w.leiste("Stahl", 0, l, HH, HH + 0.35, -0.3, 0.05, "lrou", (1, 0, 0.5, 0))
        if l > 40:
            for k in range(8):                # Rolltore und Oberlichter an der Hofseite
                x = l * (k + 0.5) / 8
                w.leiste("Rahmen", x - 1.9, x + 1.9, g + 0.05, g + 4.0, 0, 0.05)
                w.glasfeld(x - 1.9, x + 1.9, [g + 5.3, g + 6.6], 1.3, 0.05, 2, "Bueroglas", 3, 11 + k)
        else:
            w.glasfeld(3.0, l - 3.0, [g + 5.3, g + 6.6], 1.4, 0.05, 2, "Bueroglas", 4, 31)
    st.flaeche("Dachbahn", [(0, -T), (0, -BT), (L, -BT), (L, -T)], HH + 0.1, (0.97, 0, 0.5, 0))
    for k in range(10):                      # gewölbte Lichtbänder
        x = L * (k + 0.5) / 10
        z0, z1 = -T + 5.0, -T + 11.0
        for a, b, h0, h1 in ((-1.0, -0.5, 0.1, 0.55), (-0.5, 0.5, 0.55, 0.55), (0.5, 1.0, 0.55, 0.1)):
            st.eck("Weiss", [(x + a, HH + h0, z1), (x + b, HH + h1, z1), (x + b, HH + h1, z0), (x + a, HH + h0, z0)], (1, 0, 0.5, 0.12))
        for z, v in ((z1, 1), (z0, -1)):
            P = [(x - 1.0, HH + 0.1, z), (x + 1.0, HH + 0.1, z), (x + 0.5, HH + 0.55, z), (x - 0.5, HH + 0.55, z)]
            st.eck("Weiss", P if v > 0 else P[::-1], (0.9, 0, 0.5, 0))


def gewerbe_koll(L, BT, HT, g):
    st = Stufe(0)
    for z0, z1, h in ((-BT, 0.0, g + 11.9), (-BT - HT, -BT, g + 8.9)):
        P = [(0, z0), (0, z1), (L, z1), (L, z0)]
        for i in range(4):
            Wand(st, P[i], P[(i + 1) % 4]).recht("K", 0, math.dist(P[i], P[(i + 1) % 4]), g - 1.5, h)
        st.flaeche("K", P, h)
    return st


BAUTEN = {
    "kontor": (kontor, kontor_koll),
    "gewerbe_ost": (lambda st: gewerbehof(st, 76.0, 11.0, 20.5, 5.62, 40000), lambda: gewerbe_koll(76.0, 11.0, 20.5, 5.62)),
    "gewerbe_west": (lambda st: gewerbehof(st, 81.9, 10.0, 17.6, 6.42, 42000), lambda: gewerbe_koll(81.9, 10.0, 17.6, 6.42)),
}


def main(ziel):
    for name, (bau, koll) in BAUTEN.items():
        knoten = {}
        for i, s in enumerate(("nah", "mittel", "fern")):
            st = Stufe(i)
            bau(st)
            knoten["x_" + s] = st.n
        k = koll().n
        k.teile = {"K": [q for l in k.teile.values() for q in l]}
        knoten["x_kollision"] = k
        schreibe("%s/%s.glb" % (ziel, name), knoten)


if __name__ == "__main__":
    main(sys.argv[1])
