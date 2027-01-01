"""Verwaltung an der Ecke Messering und Zur Messe (Mansarddach, Schweifgiebel mit Medaillon, Dachtürmchen) und der Haltestellenpavillon mit Uhr.

Die Verwaltung steht schräg im Gelände und hat deshalb ein eigenes Raster: s längs der Straßenfront, t zur Straße. Umriss und Höhen aus LoD2 und
DOM1, Gliederung nach Fotos von 2019 und 2023. Der Pavillon liegt im Hallenraster. Aufruf: python amt.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kasten import (BODEN, FUSS, PUTZ, UP, Haus, bogen, eck, flachdach, kasten_profil, mauer, oeffnung, reihe, seite, st, v)  # noqa: E402

H = Haus()
LS, LT = 14.83, 6.90                                 # halbe Länge und Tiefe des Hauptbaus
TRAUFE, KNICK, FIRST = 6.95, 9.70, 15.90


def scheibe(n, mat, R, x, y, t, rx, ry, k=20):
    """Ovale Tafel vor der Wand"""
    w = [2 * np.pi * i / k for i in range(k)]
    n.vieleck(mat, [R.p(x + rx * np.cos(a), y + ry * np.sin(a), t) for a in w], (1, 0, 0.3, 1), None, R.a)


def laeden(n, stufe, R, o, breit=0.52):
    """Aufgeklappte grüne Fensterläden"""
    x0, x1, yb, yt = o["oben"][0][0], o["oben"][-1][0], o["yb"], max(y for _, y in o["oben"])
    for x in (x0 - breit / 2 - 0.05, x1 + breit / 2 + 0.05):
        if stufe == 0:
            n.quader("MesseGruen", R.p(x, (yb + yt) / 2, -0.035), (breit, yt - yb, 0.05), R.u, UP, (1, 0, 0.3, 1), ohne=("-z",))
        else:
            n.vieleck("MesseGruen", [R.p(x - breit / 2, yb, -0.03), R.p(x + breit / 2, yb, -0.03), R.p(x + breit / 2, yt, -0.03), R.p(x - breit / 2, yt, -0.03)], (1, 0, 0.3, 1), None, R.a)


def sprossen(n, R, o, t):
    """Weiße Felderteilung der Verwaltungsfenster mit grünem Setzholz und Kämpfer davor: vier Spalten, quadratische Felder. t: Tiefe"""
    x0, x1, yb, yt = o["oben"][0][0], o["oben"][-1][0], o["yb"], max(y for _, y in o["oben"])
    e = 0.075
    k = max(2, int(round((yt - yb) / 0.30)))
    senk, waag = [x0 + (x1 - x0) * i / 4 for i in range(1, 4)], [yb + (yt - yb) * i / k for i in range(1, k)]
    b = 0.022
    l = [(x - b, yb + e, x + b, yt - e) for x in senk] + [(x0 + e, y - b, x1 - e, y + b) for y in waag]
    l += [(x0 + e, yb + e, x0 + e + 0.05, yt - e), (x1 - e - 0.05, yb + e, x1 - e, yt - e), (x0 + e, yb + e, x1 - e, yb + e + 0.05), (x0 + e, yt - e - 0.05, x1 - e, yt - e)]
    for xa, ya, xb, y in l:
        n.vieleck("MesseWeiss", [R.p(xa, ya, t), R.p(xb, ya, t), R.p(xb, y, t), R.p(xa, y, t)], (1, 0, 0.3, 1), None, R.a)
    # grüner Kämpfer und Setzholz darüber
    m, ym = (x0 + x1) / 2, yb + (yt - yb) * (0.62 if yt - yb > 1.5 else 0.5)
    for xa, ya, xb, y in ((m - 0.035, yb, m + 0.035, yt),) + (((x0, ym - 0.035, x1, ym + 0.035),) if yt - yb > 1.5 else ()):
        n.vieleck("MesseGruen", [R.p(xa, ya, t - 0.012), R.p(xb, ya, t - 0.012), R.p(xb, y, t - 0.012), R.p(xa, y, t - 0.012)], (1, 0, 0.3, 1), None, R.a)


def amtfenster(n, stufe, R, o):
    """Fenster der Verwaltung: grüner Rahmen, weiße Sprossen, schmale helle Fasche. In der Ferne würden die Sprossen flimmern, dort geht ihre
    Fläche mit gemischter Farbe in den Rahmen ein"""
    if stufe:
        oeffnung(n, stufe, R, o, rahmen="MesseMisch", teilung=0.30, senk=(0.25, 0.5, 0.75), raum=5)
        return
    oeffnung(n, stufe, R, o, teilung=0, senk=(), raum=5)
    sprossen(n, R, o, 0.22 - 0.012)
    x0, x1, yb, yt = o["oben"][0][0], o["oben"][-1][0], o["yb"], max(y for _, y in o["oben"])
    for xa, ya, xb, y in ((x0 - 0.09, yb, x0, yt + 0.09), (x1, yb, x1 + 0.09, yt + 0.09), (x0, yt, x1, yt + 0.09)):
        n.quader("MesseWeiss", R.p((xa + xb) / 2, (ya + y) / 2, -0.008), (xb - xa, y - ya, 0.016), R.u, UP, (1, 0, 0.3, 1), ohne=("-z",))


def medaillon(n, stufe, R, x, y):
    """Ovales Relief im Giebel nach dem Foto von 2019: dunkle Platte mit hellem Ring, darauf eine schreitende Gestalt"""
    k = 28 if stufe == 0 else 16
    w = np.linspace(0, 2 * np.pi, k + 1)
    punkt = lambda a, f, t: R.p(x + f * 0.80 * np.cos(a), y + f * 1.14 * np.sin(a), t)      # noqa: E731
    for a, b in zip(w[:-1], w[1:]):
        for (f0, t0), (f1, t1) in (((1.16, 0.0), (1.13, -0.07)), ((1.13, -0.07), (1.02, -0.07)), ((1.02, -0.07), (0.99, -0.01))):
            n.vieleck("MesseWeiss", [punkt(a, f0, t0), punkt(b, f0, t0), punkt(b, f1, t1), punkt(a, f1, t1)], (1, 0, 0.3, 1), None, None, True)
    scheibe(n, "MesseRelief", R, x, y, -0.012, 0.80, 1.14, k)
    teile = [[(-0.30, 0.52), (-0.24, 0.44), (-0.10, 0.44), (-0.05, 0.56), (-0.09, 0.70), (-0.22, 0.73), (-0.31, 0.64)],             # Kopf
             [(-0.16, 0.44), (0.02, 0.46), (0.22, 0.34), (0.24, -0.06), (0.05, -0.16), (-0.12, -0.06), (-0.16, 0.18)],               # Rumpf
             [(-0.12, 0.34), (-0.14, 0.22), (-0.40, 0.12), (-0.47, 0.20), (-0.44, 0.27)],                                            # Arm
             [(0.06, -0.12), (-0.12, -0.06), (-0.22, -0.36), (-0.19, -0.72), (-0.34, -0.80), (-0.06, -0.80), (-0.05, -0.36)],        # Standbein
             [(0.24, -0.05), (0.04, -0.13), (0.22, -0.42), (0.34, -0.66), (0.28, -0.76), (0.50, -0.72), (0.40, -0.42)],             # Schwungbein
             [(-0.52, -0.80), (0.52, -0.74), (0.46, -0.86), (-0.44, -0.90)]]                                                         # Boden
    for l in teile:
        p = [(x + a, y + b) for a, b in l]
        f = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
        p = p if f > 0 else p[::-1]
        n.vieleck("MesseFigur", [R.p(a, b, -0.05) for a, b in p], (1, 0, 0.3, 1), None, R.a)
        if stufe == 0:
            for a, b in zip(p, p[1:] + p[:1]):
                n.vieleck("MesseRelief", [R.p(a[0], a[1], -0.012), R.p(b[0], b[1], -0.012), R.p(b[0], b[1], -0.05), R.p(a[0], a[1], -0.05)], (1, 0, 0.3, 1), None, None, True)


def dachring(n, stufe, q, stufen, mat="MesseZiegel", luecke=()):
    """Gewalmtes Dach aus Schrägen: stufen = (Einzug, Höhe) von der Traufe nach oben, negativ = Überstand. Läuft bis auf den First zusammen.
    luecke: halbe Breiten je Höhe, die auf der Südseite für einen Giebel in der Wandflucht frei bleiben"""
    for r in "NOSW":
        R, L = seite(r, *q)
        halb = min(q[2] - q[0], q[3] - q[1]) / 2
        frei = luecke if r == "S" else ()
        for i, ((e0, y0), (e1, y1)) in enumerate(zip(stufen, stufen[1:])):
            f = np.hypot(e1 - e0, y1 - y0)
            P = [(e0, y0, e0), (L - e0, y0, e0), (L - e1, y1, e1), (e1, y1, e1)]
            if L < 2 * halb + 0.01 and e1 >= halb - 0.01:
                P = [P[0], P[1], (L / 2, y1, e1)]
            teile = [P]
            if i + 1 < len(frei):
                b0, b1 = frei[i], frei[i + 1]
                teile = [[P[0], (L / 2 - b0, y0, e0), (L / 2 - b1, y1, e1), P[3]], [(L / 2 + b0, y0, e0), P[1], P[2], (L / 2 + b1, y1, e1)]]
            for T in teile:
                n.vieleck(mat, [R.p(*p) for p in T], st(0.35, 1.0), [(p[0], (p[1] - y1) / max(y1 - y0, 0.01) * f) for p in T])
            if stufe == 0:
                n.rohr("MesseFirst", [R.p(e0, y0, e0), R.p(e1, y1, e1)], 0.10, 5, farbe=st(0.3, 0.0))
                # Am Knick des Mansarddachs steht die obere Fläche als Ziegelkante vor
                for T in teile if i == 2 else ():
                    n.stab("MesseFirst", R.p(T[0][0], T[0][1] + 0.03, T[0][2] - 0.08), R.p(T[1][0], T[1][1] + 0.03, T[1][2] - 0.08), kasten_profil(0.22, 0.12), UP, farbe=st(0.3, 0.0))
        e, y = stufen[0]
        for a, b in (((e - 0.03, L / 2 - frei[0]), (L / 2 + frei[0], L - e + 0.03)) if frei else ((e - 0.03, L - e + 0.03),)):
            n.stab("MesseRinne", R.p(a, y - 0.03, e - 0.06), R.p(b, y - 0.03, e - 0.06), kasten_profil(0.12, 0.12), enden=stufe == 0)
            if e < 0:
                a_, b_ = max(a, 0.0), min(b, L)
                n.vieleck("MesseRand", [R.p(a_, y - 0.05, 0), R.p(b_, y - 0.05, 0), R.p(b, y - 0.05, e), R.p(a, y - 0.05, e)], (0.7, 0, 0.3, 1), None, -UP)


def gaube(n, stufe, R, x, y0, t0, breit=1.55, hoch=1.55, giebel=0.75, tief=3.0):
    """Giebelgaube mit weißer Stirn auf der steilen Dachschräge. t0: Lage der Stirn hinter der Wandflucht"""
    b, y1, y2 = breit / 2, y0 + hoch, y0 + hoch + giebel
    n.vieleck(PUTZ, [R.p(x - b, y0, t0), R.p(x + b, y0, t0), R.p(x + b, y1, t0), R.p(x, y2, t0), R.p(x - b, y1, t0)], st(0.3, 0.0), None, R.a)
    for sg in (-1, 1):
        q = [R.p(x + sg * b, y0, t0), R.p(x + sg * b, y0, t0 + tief), R.p(x + sg * b, y1, t0 + tief), R.p(x + sg * b, y1, t0)]
        n.vieleck(PUTZ, q if sg > 0 else q[::-1], st(0.3, 0.0), None, R.u * sg)
        e, yk = b + 0.12, y1 - 0.12 * giebel / b
        q = [R.p(x + sg * e, yk + 0.05, t0 - 0.1), R.p(x + sg * e, yk + 0.05, t0 + tief), R.p(x, y2 + 0.05, t0 + tief), R.p(x, y2 + 0.05, t0 - 0.1)]
        n.vieleck("MesseZiegel", q if sg > 0 else q[::-1], st(0.35, 1.0), None, None, True)
    F = eck(x - 0.45, x + 0.45, y0 + 0.2, y1 - 0.02)
    V = type("Stirn", (), {"p": staticmethod(lambda a, y, t, R=R: R.p(a, y, t + t0)), "u": R.u, "a": R.a, "o": R.o})
    if stufe:
        amtfenster(n, stufe, V, F)
    else:
        oeffnung(n, 1, V, F, teilung=0, senk=(), raum=5)
        sprossen(n, V, F, -0.060)                    # die flache Scheibe liegt 5 cm vor der Stirn


def auge(n, stufe, R, x, y, t, k, breit=3.6, hoch=0.7):
    """Fledermausgaube: flacher Bogen auf der oberen Dachfläche, k = Steigung der Fläche"""
    m = 10 if stufe == 0 else 6
    xs = np.linspace(-breit / 2, breit / 2, m + 1)
    h = hoch * np.cos(np.pi * xs / breit) ** 2 + 0.03
    vorn, hint = [R.p(x + a, y + b, t) for a, b in zip(xs, h)], [R.p(x + a, y + b, t + b / k) for a, b in zip(xs, h)]
    for i in range(m):
        n.vieleck("MesseZiegel", [vorn[i], vorn[i + 1], hint[i + 1], hint[i]], st(0.35, 1.0), None, None, True)
    n.vieleck("MesseRand", [R.p(x - breit / 2, y - 0.1, t + 0.01), R.p(x + breit / 2, y - 0.1, t + 0.01)] + [p + R.a * -0.0 for p in vorn[::-1]], (1, 0, 0.3, 1), None, R.a)
    n.vieleck("GlasHaus", [R.p(x - 0.6, y + 0.08, t - 0.03), R.p(x + 0.6, y + 0.08, t - 0.03), R.p(x + 0.5, y + 0.5, t - 0.03), R.p(x - 0.5, y + 0.5, t - 0.03)], (1, 5 / 16, 0.4, 0.2), None, R.a)


def verwaltung(n, stufe):
    q = (-LS, -LT, LS, LT)
    steil = 1.15                                     # waagerechter Lauf der unteren Dachschräge
    k = (FIRST - KNICK) / (LT - steil)
    X = lambda s: s + LS                              # noqa: E731  Achse auf der Straßenfront
    for r in "NOSW":
        R, L = seite(r, *q)
        if r == "S":
            unten = [eck(X(s) - 0.62, X(s) + 0.62, 0.2, 2.05) for s in (-1.9, 1.2, 4.5, 7.9)]
            mitte = [eck(X(s) - 0.62, X(s) + 0.62, 4.15, 5.95) for s in (-12.1, -5.6, -1.9, 1.2, 4.5, 7.9, 11.3)]
            tuer = eck(X(-8.8) - 0.6, X(-8.8) + 0.6, 3.5, 5.95)
            giebel = [eck(X(s) - 0.56, X(s) + 0.56, 7.6, 8.95) for s in (-4.35, -1.75, 0.85, 3.45)]
            portal = bogen(X(11.4), 2.4, 1.0, FUSS)
            keller = [eck(X(s) - 0.5, X(s) + 0.5, -1.55, -1.12) for s in (-1.9, 1.2, 4.5, 7.9)] if stufe == 0 else []
            m = LS
            oben = [(0, TRAUFE), (m - 6.35, TRAUFE), (m - 5.75, 8.2), (m - 5.25, 10.45), (m, 15.65), (m + 5.25, 10.45), (m + 5.75, 8.2), (m + 6.35, TRAUFE), (L, TRAUFE)]
            mauer(n, stufe, R, L, TRAUFE, unten + mitte + [tuer, portal] + giebel, oben, PUTZ, 1.05)
            for o in unten + mitte + [tuer] + giebel:
                amtfenster(n, stufe, R, o)
            for o in mitte + [tuer] + giebel:
                laeden(n, stufe, R, o)
            for o in keller:
                x = (o["oben"][0][0] + o["oben"][-1][0]) / 2
                n.quader("MesseDunkel", R.p(x, -1.33, -0.07), (1.0, 0.4, 0.03), R.u, UP, (1, 0, 0.3, 1), ohne=("-z",))
            # Portal: tiefer Bogen mit dunkler Tür
            t = 0.9 if stufe == 0 else -0.03
            if stufe == 0:
                from kasten import leibung
                leibung(n, PUTZ, R, portal, t, st(0.3, 0.0, 0.8))
            n.vieleck("MesseDunkel", [R.p(x, y, t) for x, y in [(portal["oben"][0][0], FUSS), (portal["oben"][-1][0], FUSS)] + portal["oben"][::-1]], (1, 0, 0.3, 1), None, R.a)
            medaillon(n, stufe, R, m, 12.0)
            # flache Blendbögen auf Kämpfern über den Erdgeschossfenstern
            if stufe == 0:
                for s in (-1.9, 1.2, 4.5, 7.9):
                    w = np.linspace(0, np.pi, 13)
                    n.zug(PUTZ, [R.p(X(s) + 1.45 * np.cos(a), 1.75 + 1.05 * np.sin(a), -0.02) for a in w], kasten_profil(0.10, 0.12), R.a, farbe=st(0.2, 0.0))
                for s in (-3.45, -0.35, 2.85, 6.2, 9.45):
                    n.quader(PUTZ, R.p(X(s), 1.66, -0.05), (0.62, 0.16, 0.14), R.u, UP, st(0.2, 0.0), ohne=("-z",))
            # Giebelschrägen: Ziegelflächen laufen nach hinten ins Hauptdach
            for sg in (-1, 1):
                l = [(6.40, TRAUFE - 0.05), (5.80, 8.22), (5.30, 10.50), (0.0, 15.72)]
                for (a, ya), (b, yb), hinten in zip(l, l[1:], (2.2, 3.4, 6.6)):
                    p = [R.p(m + sg * a, ya, -0.12), R.p(m + sg * a, ya, hinten), R.p(m + sg * b, yb, hinten), R.p(m + sg * b, yb, -0.12)]
                    n.vieleck("MesseZiegel", p if sg > 0 else p[::-1], st(0.35, 1.0), None, None, True)
            for s in (-12.1, -8.9, 7.9, 11.2):
                gaube(n, stufe, R, X(s), 7.35, 0.12)
            for s in (-8.7, 7.6):
                auge(n, stufe, R, X(s), 11.2, steil + (11.2 - KNICK) / k, k)
        else:
            zahl = 7 if r == "N" else 3
            lo = [eck(x - 0.6, x + 0.6, y, y + 1.8) for x in reihe(L, zahl, 1.2, 1.7) for y in (0.2, 4.15)]
            mauer(n, stufe, R, L, TRAUFE, lo, None, PUTZ, 1.05)
            for o in lo:
                amtfenster(n, stufe, R, o)
                if o["yb"] > 2:
                    laeden(n, stufe, R, o)
            for x in (reihe(L, 5, 1.2, 3.2) if r == "N" else reihe(L, 2, 1.2, 3.0)):
                gaube(n, stufe, R, x, 7.35, 0.12)
    dachring(n, stufe, q, [(-0.45, TRAUFE - 0.15), (0.15, 7.75), (steil, KNICK), (LT, FIRST)], luecke=(6.38, 6.0, 5.42))
    n.rohr("MesseFirst", [v(-LS + LT, FIRST - 0.02, 0), v(LS - LT, FIRST - 0.02, 0)], 0.13, 6 if stufe == 0 else 4, farbe=st(0.3, 0.0))
    # Erker mit Balkon und der niedrige Anbau an der Schmalseite, beide mit Brüstung
    for (s0, t0, s1, t1), seiten in (((-12.6, LT, -3.3, 9.4), "SWO"), ((LS, -6.9, 17.0, 0.7), "SNO")):
        for r in seiten:
            R, L = seite(r, s0, t0, s1, t1)
            lo = [eck(x - 0.55, x + 0.55, 0.2, 2.1) for x in reihe(L, 4 if L > 8 else 3 if L > 5 else 1, 1.1, 0.75)] if L > 1.9 else []
            mauer(n, stufe, R, L, 3.3, lo, None, PUTZ, 1.05)
            for o in lo:
                amtfenster(n, stufe, R, o)
            n.stab("MesseRand", R.p(-0.12, 3.25, -0.06), R.p(L + 0.12, 3.25, -0.06), kasten_profil(0.24, 0.20), UP, enden=False)
            n.stab("MesseRand", R.p(-0.05, 4.18, 0.10), R.p(L + 0.05, 4.18, 0.10), kasten_profil(0.26, 0.14), UP, enden=False)
            if stufe == 0:
                for x in np.linspace(0.12, L - 0.12, max(3, int(L / 0.32))):
                    n.quader("MesseRand", R.p(x, 3.72, 0.10), (0.13, 0.80, 0.13), R.u, UP, (1, 0, 0.3, 1), ohne=("-y", "+y"))
            else:
                n.vieleck("MesseRand", [R.p(0, 3.3, 0.10), R.p(L, 3.3, 0.10), R.p(L, 4.15, 0.10), R.p(0, 4.15, 0.10)], (1, 0, 0.3, 1), None, None, True)
        n.vieleck("MesseGrau", [v(s0, 3.32, t1), v(s1, 3.32, t1), v(s1, 3.32, t0), v(s0, 3.32, t0)], st(0.3, 0.0), None, UP)
    if stufe == 0:
        for s, t in ((-LS + 0.25, LT + 0.10), (LS - 0.25, LT + 0.10), (-LS + 0.25, -LT - 0.10), (LS - 0.25, -LT - 0.10)):
            n.stab("MesseRinne", v(s, TRAUFE - 0.2, t), v(s, FUSS, t), kasten_profil(0.10, 0.10), (1, 0, 0), enden=False)
    # Dachtürmchen mit Zeltdach
    b, c = 1.72, (-0.2, 0.15)
    q = (c[0] - b, c[1] - b, c[0] + b, c[1] + b)
    for r in "NOSW":
        R, L = seite(r, *q)
        o = eck(L / 2 - 0.38, L / 2 + 0.38, 16.25, 17.3)
        n.vieleck(PUTZ, [R.p(0, 13.4, 0), R.p(L, 13.4, 0), R.p(L, 18.1, 0), R.p(0, 18.1, 0)], st(0.3, 0.0), None, R.a)
        oeffnung(n, 1, R, o, teilung=0.4, senk=(0.5,))
    dachring(n, stufe, q, [(-0.35, 18.0), (b, 20.1)])
    n.quader("MesseZiegel", (5.4, 15.9, -0.9), (0.9, 1.6, 0.7), farbe=st(0.3, 0.0), ohne=("-y",))


def pavillon(n, stufe):
    """Wartehalle an der Haltestelle: gewalmtes Ziegeldach auf Steinpfeilern, Kabine in der Mitte, Uhrtürmchen mit Kupferhaube. Die Kabine endet
    bei -104,3, damit sie nicht in die 8,75 m breite Fahrbahn der Straße Zur Messe ragt"""
    dachring(n, stufe, (-110.7, 14.6, -106.3, 36.3), [(-0.25, 1.05), (2.2, 2.55)])
    n.rohr("MesseFirst", [v(-108.5, 2.55, 16.8), v(-108.5, 2.55, 34.1)], 0.12, 5, farbe=st(0.3, 0.0))
    # Quergiebel über der Kabine
    y0, y1 = 1.05, 2.50
    for a, b in (((-106.1, 28.4), (-103.8, 28.4)), ((-103.8, 23.5), (-106.1, 23.5))):
        m = 25.95
        p = [v(a[0], y0, a[1]), v(b[0], y0, b[1])]
        p += [v(-105.3, y1, m), v(-108.5, y1, m)] if a[0] < b[0] else [v(-108.5, y1, m), v(-105.3, y1, m)]
        n.vieleck("MesseZiegel", p, st(0.35, 1.0), None, None, True)
    n.vieleck("MesseZiegel", [v(-103.8, y0, 28.4), v(-103.8, y0, 23.5), v(-105.3, y1, 25.95)], st(0.35, 1.0), None, None, True)
    n.vieleck("MesseRand", [v(-103.8, 1.0, 23.5), v(-103.8, 1.0, 28.4), v(-106.4, 1.0, 28.4), v(-106.4, 1.0, 23.5)], (0.7, 0, 0.3, 1), None, -UP)
    n.vieleck("MesseRand", [v(-106.3, 0.99, 14.6), v(-106.3, 0.99, 36.3), v(-110.7, 0.99, 36.3), v(-110.7, 0.99, 14.6)], (0.7, 0, 0.3, 1), None, -UP)
    for r in "NOSW":
        R, L = seite(r, -109.7, 23.9, -104.3, 28.0)
        lo = [eck(x - 0.42, x + 0.42, -0.95, 0.45) for x in ((0.9, L - 0.9) if L < 5 else (0.9, 2.4, L - 1.2))]
        mauer(n, stufe, R, L, 1.02, lo, None, PUTZ, 0.85)
        for o in lo:
            oeffnung(n, stufe, R, o, teilung=0.4, senk=(0.5,), raum=5)
    for t in (15.3, 20.0, 31.0, 35.6):
        for s in (-110.0, -107.0):
            n.quader("MesseSockel", (s, -0.8, t), (0.55, 3.6, 0.55), farbe=st(0.35, 0.0), ohne=("-y", "+y"))
    q = (-109.0, 25.45, -108.0, 26.45)
    n.quader("MesseGruen", (-108.5, 2.95, 25.95), (1.0, 1.5, 1.0), farbe=(1, 0, 0.3, 1), ohne=("-y",))
    for r in "NOSW":
        R, L = seite(r, *q)
        scheibe(n, "MesseWeiss", R, L / 2, 3.12, -0.015, 0.41, 0.41, 16)
        for a, l, b in ((0.35, 0.33, 0.035), (2.2, 0.23, 0.05)):
            e = R.p(L / 2 + l * np.sin(a), 3.12 + l * np.cos(a), -0.03)
            n.stab("MesseDunkel", R.p(L / 2, 3.12, -0.03), e, kasten_profil(b, 0.012), R.a, enden=False)
        n.vieleck("MesseKupfer", [R.p(-0.2, 3.66, -0.2), R.p(L + 0.2, 3.66, -0.2), R.p(L / 2, 4.25, L / 2)], (1, 0, 0.3, 1), None, None, True)


H.bauen("verwaltung", verwaltung)
H.bauen("pavillon", pavillon)
for q in ((-LS, -LT, LS, LT, 12.0), (-12.6, LT, -3.3, 9.4, 4.2), (LS, -6.9, 17.0, 0.7, 4.2)):
    H.klotz("verwaltung", *q)
H.klotz("pavillon", -109.7, 23.9, -104.3, 28.0, 1.0)
H.klotz("pavillon", -110.9, 14.4, -106.1, 36.5, 2.5, 1.0)
for t in (15.3, 20.0, 31.0, 35.6):
    for s in (-110.0, -107.0):
        H.klotz("pavillon", s - 0.28, t - 0.28, s + 0.28, t + 0.28, 1.0)
H.schreiben("messe_amt.glb")
