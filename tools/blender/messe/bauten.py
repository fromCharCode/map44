"""Bauten des ehemaligen Vieh- und Schlachthofs rund um die Messe, im selben Hallenraster wie kern.py.

    python bauten.py

heizhaus: Altes Heizhaus mit Wasserturm, sanierter Zustand (Luftbild 2024: neue rote Ziegeldächer, der Anbau im Winkel ist erhalten, der im LoD2 noch
geführte Westflügel ist abgebrochen). Höhen aus dem DOM1: Turmschaft bis 19,5, Achteck bis 26,5, Dachknick 30,0, Laterne ab 33, Schornsteinkopf 45,4.
westnord und westsued: die beiden Markthallen am Messering westlich der Straßenbahn, Kreuzgrundriss mit vier Ecktürmchen und Glasaufsätzen (DOM1 und
Luftbild). Fassaden nach freien Fotos bei Wikimedia Commons (Zur Messe 5, DD-Ostra-Areal-1 und -3, Schlachthof Heizhaus 2019, Schlachthof Wasserturm).
"""
import numpy as np
from kasten import (BODEN, FUSS, GLAS, PUTZ, UP, Dach, Haus, bogen, eck, flachdach, glaswand, kasten_profil, mauer, oeffnung, reihe, seite, st, tafelwand,
                    tor, v, wand, zwischen)

H = Haus()
ALT = "MesseAltziegel"


def vieleck_wand(n, stufe, m, r, y0, y1, k=8, phase=np.pi / 8, mat=PUTZ, fenster=None):
    """Prisma über einem regelmäßigen Vieleck, fenster(R, L, i) liefert Öffnungen je Seite"""
    e = [(m[0] + r * np.cos(phase - 2 * np.pi * i / k), m[1] - r * np.sin(phase - 2 * np.pi * i / k)) for i in range(k + 1)]
    for i in range(k):
        R, L = zwischen(e[i + 1], e[i])
        R0, L0 = zwischen(e[i], e[i + 1])
        aussen = v(np.cos(phase - 2 * np.pi * (i + 0.5) / k), 0, -np.sin(phase - 2 * np.pi * (i + 0.5) / k))
        if R0.a @ aussen > 0:
            R, L = R0, L0
        lo = fenster(L, i) if fenster else []
        wand(n, mat, R, [(0, y0), (L, y0)], [(0, y1), (L, y1)], lo if stufe == 0 else [], st(0.3, 0.0))
        for o in lo:
            oeffnung(n, stufe, R, o, teilung=0.5, senk=(1 / 3, 2 / 3), raum=5)


def pyramide(n, stufe, m, r0, y0, r1, y1, k=8, phase=np.pi / 8, mat="MesseZiegel", grate=True):
    """Dachstück zwischen zwei Vielecken, r1 = 0 läuft spitz zu"""
    a = [phase + 2 * np.pi * i / k for i in range(k + 1)]
    P = lambda r, w, y: v(m[0] + r * np.cos(w), y, m[1] - r * np.sin(w))      # noqa: E731
    f = np.hypot((r0 - r1) * np.cos(np.pi / k), y1 - y0)
    b0, b1 = r0 * np.sin(np.pi / k), r1 * np.sin(np.pi / k)
    for i in range(k):
        q, uv = [P(r0, a[i], y0), P(r0, a[i + 1], y0)], [(-b0, -f), (b0, -f)]
        q, uv = (q + [P(r1, a[i + 1], y1), P(r1, a[i], y1)], uv + [(b1, 0), (-b1, 0)]) if r1 > 0.01 else (q + [P(0, 0, y1)], uv + [(0, 0)])
        n.vieleck(mat, q, st(0.35, 1.0), uv)
        if grate and stufe == 0:
            n.rohr("MesseFirst", [P(r0, a[i], y0), P(max(r1, 0.02), a[i], y1)], 0.10, 5, farbe=st(0.3, 0.0))


def heizhaus(n, stufe):
    # Kesselhaus: steiles Satteldach, Quergiebel zum Turm
    d = Dach(128.8, -28.6, 165.6, -6.4, 6.9, 17.7, "s", (("schopf", 14.2, 3.0), ("schopf", 14.2, 3.0)))
    d.bauen(n, stufe)
    for u in (142.0, 152.5):
        for sg in (-1, 1):
            if sg < 0 or u < 147:
                q = [d.auf(u - 3.6, d.vm + sg * 2.0, 0.06), d.auf(u + 3.6, d.vm + sg * 2.0, 0.06), d.auf(u + 3.6, d.vm + sg * 0.6, 0.06), d.auf(u - 3.6, d.vm + sg * 0.6, 0.06)]
                n.vieleck("MesseLicht", q if sg > 0 else q[::-1], (1, 0, 0.3, 1))
    e = Dach(151.0, -17.5, 164.6, -6.4, 9.6, 17.2, "t", (None, None), 0.0)
    e.bauen(n, stufe, False)
    for ende in (0, 1):
        L = 22.2
        lo = [bogen(x, 1.7, 3.2, -0.2) for x in reihe(L, 5, 1.7, 2.4)] + [eck(L / 2 + x - 0.6, L / 2 + x + 0.6, 6.6, 8.4) for x in (-4.4, -1.5, 1.5, 4.4)]
        lo += [eck(L / 2 + x - 0.5, L / 2 + x + 0.5, 10.6, 11.9) for x in (-1.6, 0, 1.6)]
        R, _ = d.giebelwand(n, stufe, ende, lo, 1.3)
        for o in lo:
            oeffnung(n, stufe, R, o, teilung=0.45, senk=(0.25, 0.5, 0.75))
    for r, a, b in (("N", 128.8, 165.6), ("S", 128.8, 150.2)):
        R, L = seite(r, a, -28.6, b, -6.4)
        lo = [bogen(x, 2.0, 3.0, -0.2) for x in reihe(L, 8 if r == "N" else 4, 2.0, 2.0)]
        mauer(n, stufe, R, L, 6.9, lo)
        for o in lo:
            oeffnung(n, stufe, R, o, teilung=0.5, senk=(0.25, 0.5, 0.75))
    # Anbau im Winkel zwischen Kesselhaus und Turm
    f = Dach(139.6, -4.0, 150.2, 9.4, 6.9, 13.6, "s", (("schopf", 10.8, 2.2), None))
    f.bauen(n, stufe)
    L = 13.4
    lo = [eck(x - 0.6, x + 0.6, 0.0, 2.0) for x in reihe(L, 4, 1.2, 1.6)] + [eck(L / 2 + x - 0.55, L / 2 + x + 0.55, 5.6, 7.2) for x in (-2.2, 0, 2.2)]
    R, _ = f.giebelwand(n, stufe, 0, lo, 1.3)
    for o in lo:
        oeffnung(n, stufe, R, o, teilung=0.45)
    R, L = seite("S", 139.6, -4.0, 150.2, 9.4)
    lo = [eck(x - 0.65, x + 0.65, 0.0, 2.2) for x in reihe(L, 3, 1.3, 1.5)] + [eck(x - 0.65, x + 0.65, 3.6, 5.2) for x in reihe(L, 3, 1.3, 1.5)]
    mauer(n, stufe, R, L, 6.9, lo)
    for o in lo:
        oeffnung(n, stufe, R, o, teilung=0.45)
    flachdach(n, stufe, 139.6, -6.4, 150.2, -4.0, 8.7, "MesseGrau", 0.1)
    R, L = seite("W", 139.6, -6.4, 150.2, -4.0)
    mauer(n, stufe, R, L, 8.7)

    # Wasserturm: glatter Schaft mit Lisenen, darüber Achteck, geknicktes Ziegeldach, Laterne und Schornsteinkopf
    q = (150.1, -6.9, 165.8, 9.3)
    m = (157.95, 1.2)
    for r in "NOSW":
        R, L = seite(r, *q)
        lo = [eck(L / 2 + x - 0.6, L / 2 + x + 0.6, 15.6, 17.0) for x in (-5.3, -1.9, 0, 1.9, 5.3)]
        lo += [eck(L / 2 + x - 0.65, L / 2 + x + 0.65, 11.0, 12.8) for x in (-1.9, 0, 1.9)]
        lo += [eck(L / 2 + x - 0.65, L / 2 + x + 0.65, y, y + 1.8) for x in (-5.0, 0.0, 5.0) for y in (2.4, 6.4)]
        tuer = r == "S"
        if tuer:
            lo.append(eck(L / 2 - 0.8, L / 2 + 0.8, FUSS, BODEN + 2.7))
        mauer(n, stufe, R, L, 19.4, lo)
        for o in lo:
            if o["yb"] > FUSS:
                oeffnung(n, stufe, R, o, teilung=0.5, raum=5)
        if tuer:
            tor(n, stufe, R, L / 2 - 0.8, L / 2 + 0.8, BODEN, BODEN + 2.7, "MesseGruen", 2)
        for x, b in ((0.45, 0.9), (L / 2 - 3.3, 0.5), (L / 2 + 3.3, 0.5), (L - 0.45, 0.9)):
            n.quader(PUTZ, R.p(x, 9.3, -0.06), (b, 20.0, 0.14), R.u, UP, st(0.35, 0.0), ohne=("-z", "-y", "+y"))
        for y, t in ((4.75, 0.10), (19.25, 0.34)):
            n.stab("MesseRand", R.p(-t, y, -t / 2), R.p(L + t, y, -t / 2), kasten_profil(t + 0.1, 0.30), UP, enden=False)
    # Ziegelkranz und Eckdächlein auf den Schultern
    ro = 7.55
    for r in "NOSW":
        R, L = seite(r, *q)
        n.vieleck("MesseZiegel", [R.p(-0.45, 19.35, -0.45), R.p(L + 0.45, 19.35, -0.45), R.p(L - 0.75, 20.3, 0.75), R.p(0.75, 20.3, 0.75)], st(0.35, 1.0))
        P0, P1, P2 = R.p(0.2, 19.7, 0.2), R.p(4.6, 20.1, 0.5), R.p(3.0, 22.0, 3.0)
        n.vieleck("MesseZiegel", [P0, P1, P2], st(0.35, 1.0))
        P0, P1, P2 = R.p(L - 4.6, 20.1, 0.5), R.p(L - 0.2, 19.7, 0.2), R.p(L - 3.0, 22.0, 3.0)
        n.vieleck("MesseZiegel", [P0, P1, P2], st(0.35, 1.0))
    vieleck_wand(n, stufe, m, ro, 19.6, 26.5, 8, np.pi / 8, PUTZ, lambda L, i: [eck(L / 2 - 0.85, L / 2 + 0.85, 22.4, 24.2)])
    pyramide(n, stufe, m, ro + 0.45, 26.3, 6.35, 30.1)
    pyramide(n, stufe, m, 6.35, 30.1, 2.35, 33.2)
    if stufe == 0:
        for i in range(8):
            w = 2 * np.pi * i / 8
            c, s = np.cos(w), np.sin(w)
            p = v(m[0] + 6.75 * c, 28.0, m[1] - 6.75 * s)
            n.quader("MesseGruen", p, (0.9, 0.7, 0.8), v(s, 0, c), UP, (1, 0, 0.3, 1))
            n.vieleck("MesseZiegel", [p + v(s, 0, c) * -0.6 + v(c, 0, -s) * 0.5 + UP * 0.36, p + v(s, 0, c) * 0.6 + v(c, 0, -s) * 0.5 + UP * 0.36, p + v(s, 0, c) * 0.6 - v(c, 0, -s) * 0.7 + UP * 0.75, p + v(s, 0, c) * -0.6 - v(c, 0, -s) * 0.7 + UP * 0.75], st(0.35, 1.0), None, None, True)
    vieleck_wand(n, stufe, m, 2.05, 32.8, 37.3, 8, np.pi / 8, PUTZ, lambda L, i: [eck(L / 2 - 0.45, L / 2 + 0.45, 34.6, 36.4)] if i % 2 == 0 else [])
    pyramide(n, stufe, m, 2.45, 37.1, 1.75, 39.2)
    pyramide(n, stufe, m, 1.75, 39.2, 1.0, 40.6)
    vieleck_wand(n, stufe, m, 1.05, 40.3, 45.2, 8, np.pi / 8)
    pyramide(n, stufe, m, 1.2, 45.1, 1.2, 45.4, mat="MesseRand", grate=False)
    n.vieleck("MesseDunkel", [v(m[0] + 1.2 * np.cos(w), 45.4, m[1] - 1.2 * np.sin(w)) for w in np.arange(8) * np.pi / 4 + np.pi / 8], (1, 0, 0.3, 1), None, UP)


def westhalle(n, stufe, t0, t1, l0, l1, park):
    """Markthalle auf Kreuzgrundriss: niedrige Seitendächer, höheres Längs- und Querschiff. park: Seite mit dem zweigeschossigen Mittelbau (N oder S)"""
    s0, s1, q0, q1 = -239.7, -123.1, -187.1, -175.8
    yt, yn = 2.75, 5.65
    # Außenwände mit hohen Sprossenfenstern zwischen Pfeilern
    for r in "NOSW":
        R, L = seite(r, s0, t0, s1, t1)
        if r in "NS":
            a, b = (q0 - s0, q1 - s0) if r == "S" else (s1 - q1, s1 - q0)
        else:
            a, b = (l0 - t0, l1 - t0) if r == "W" else (t1 - l1, t1 - l0)
        lo, tu = [], []
        for x0, x1 in ((5.6, a - 0.8), (b + 0.8, L - 5.6)):
            m = int((x1 - x0) // 3.9)
            for i in range(m):
                x = x0 + (x1 - x0) * (i + 0.5) / m
                if r in "NS" and i == m // 2 and x0 < 6:
                    tu.append((x - 0.8, x + 0.8, 2.6))
                else:
                    lo.append(eck(x - 0.85, x + 0.85, -0.65, 1.75))
        for x in ((1.5, 3.5) if r in "NS" else (2.5,)):
            for y in ((x, L - x)):
                if r in "NS" and stufe == 0:
                    lo.append(eck(y - 0.5, y + 0.5, -0.65, 1.75))
        mb = (a + b) / 2
        hoch = yn + 0.1
        if r in "NS":
            lo += [eck(mb + x - 1.0, mb + x + 1.0, yb, yb + h) for x in (-3.4, 0.0, 3.4) for yb, h in ((-0.75, 1.9), (2.3, 2.3)) if x or yb > 0]
            tu.append((mb - 1.0, mb + 1.0, 2.6))
        else:
            lo += [eck(mb + x - 0.45, mb + x + 0.45, 4.3, 5.3) for x in (-1.3, 0.0, 1.3)] + [eck(mb + x - 0.85, mb + x + 0.85, -0.65, 1.75) for x in ((-3.6, 3.6) if r == "O" else (-3.6, 0.0, 3.6))]
        ob = [(0, yt), (a, yt), (a + 1e-3, hoch), (b - 1e-3, hoch), (b, yt), (L, yt)]
        if r in "OW":
            ob = [(0, yt), (a, yt), (a + 1e-3, 4.3), (mb, 7.0), (b - 1e-3, 4.3), (b, yt), (L, yt)]
        lo = sorted({round(o["oben"][0][0], 2) + 1000 * o["yb"]: o for o in lo}.values(), key=lambda o: o["oben"][0][0])
        mauer(n, stufe, R, L, yt, lo + [eck(x, y, FUSS, BODEN + h) for x, y, h in tu], ob, PUTZ, 1.15)
        for o in lo:
            oeffnung(n, stufe, R, o, teilung=0.62, senk=(1 / 3, 2 / 3), raum=2)
        for x, y, h in tu:
            tor(n, stufe, R, x, y, BODEN, BODEN + h, "MesseGruen", 2, glas=True)
        # Ziegelband über dem Hauptgesims, dahinter die niedrige Blechattika
        for x0, x1 in ((-0.35, a), (b, L + 0.35)):
            n.vieleck(ALT, [R.p(x0, yt - 0.05, -0.42), R.p(x1, yt - 0.05, -0.42), R.p(x1, yt + 0.32, 0.25), R.p(x0, yt + 0.32, 0.25)], st(0.35, 1.0))
            n.stab("MesseRand", R.p(x0, yt - 0.10, -0.2), R.p(x1, yt - 0.10, -0.2), kasten_profil(0.44, 0.10), UP, enden=False)
            tafelwand(n, stufe, R, max(x0, 0.3), min(x1, L - 0.3), yt + 0.2, yt + 1.15, "MesseHell", 0.9)
        if r in "NS":
            n.vieleck("MesseZiegel", [R.p(a - 0.2, hoch, -0.35), R.p(b + 0.2, hoch, -0.35), R.p(b + 0.2, hoch + 0.42, 0.35), R.p(a - 0.2, hoch + 0.42, 0.35)], st(0.35, 1.0), None, None, True)
        else:
            for sg in (-1, 1):
                x = a if sg < 0 else b
                p = [R.p(x, 4.3, -0.15), R.p(mb, 7.0, -0.15), R.p(mb, 7.12, 0.6), R.p(x, 4.42, 0.6)]
                n.vieleck(ALT, p if sg < 0 else p[::-1], st(0.35, 1.0), None, None, True)
    # Dächer: Seitenschiffe steigen zum Längsschiff an
    for a0, a1 in ((s0, q0), (q1, s1)):
        for b0, b1, h0, h1 in ((t0, l0, yt + 0.35, 3.75), (l1, t1, 3.75, yt + 0.35)):
            n.vieleck("MesseGrau", [v(a0, h1, b1), v(a1, h1, b1), v(a1, h0, b0), v(a0, h0, b0)], st(0.3, 0.0))
    lm, qm = (l0 + l1) / 2, (q0 + q1) / 2
    n.vieleck("MesseGrau", [v(s0, 5.5, l1), v(s1, 5.5, l1), v(s1, 5.95, lm), v(s0, 5.95, lm)], st(0.3, 0.0))
    n.vieleck("MesseGrau", [v(s0, 5.95, lm), v(s1, 5.95, lm), v(s1, 5.5, l0), v(s0, 5.5, l0)], st(0.3, 0.0))
    for a, b, sg in ((q0, qm, -1), (qm, q1, 1)):
        for b0, b1 in ((t0, l0), (l1, t1)):
            y0, y1 = (5.45, 5.65) if sg < 0 else (5.65, 5.45)
            n.vieleck("MesseGrau", [v(a, y0, b1), v(b, y1, b1), v(b, y1, b0), v(a, y0, b0)], st(0.3, 0.0))
    for a0, a1 in ((s0, q0), (q1, s1)):
        for z, r in ((l0, "N"), (l1, "S")):
            R, L = seite(r, a0, l0, a1, l1)
            tafelwand(n, stufe, R, 0, L, 3.0, 5.5, "MesseHell")
            n.vieleck(GLAS, [R.p(1, 4.1, -0.03), R.p(L - 1, 4.1, -0.03), R.p(L - 1, 5.2, -0.03), R.p(1, 5.2, -0.03)], (1, 4 / 16, 0.55, 1.0), [(0, 0.6), (L, 0.6), (L, 1.7), (0, 1.7)], R.a)
    for b0, b1 in ((t0, l0), (l1, t1)):
        for r in "OW":
            R, L = seite(r, q0, b0, q1, b1)
            tafelwand(n, stufe, R, 0, L, 3.0, 5.45, "MesseHell")
    # Glasaufsätze auf dem östlichen Längsschiff und den Seitendächern, kleine Satteldächer
    auf = [(s, lm, 7.0, 4.2, 5.8, 7.5) for s in ((-164, -146.5, -129) if park == "S" else (-172, -157.5, -142.5, -129))]
    if park == "S":
        auf += [(s, t, 3.0, 6.0, 3.3, 5.0) for i, s in enumerate((-172, -163.4, -154.6, -145.8, -137, -128.4)) for t in ((-99.5 if i % 2 == 0 else -94.0), (-60.5 if i % 2 == 0 else -65.0))]
    else:
        auf += [(s, t, 7.5, 3.6, 3.3, 4.9) for s in (-164.5, -150.0, -135.4) for t in (37.8, 50.3, 80.0, 92.7)] + [(-181.6, t, 3.2, 6.0, 5.5, 7.0) for t in (44.0, 56.5, 74.0, 86.0)]
    for s, t, a, b, y0, y1 in auf:
        laengs = a > b
        k = min(a, b) / 2
        for sg in (-1, 1):
            if laengs:
                q = [v(s - a / 2, y0 + 0.5, t + sg * k), v(s + a / 2, y0 + 0.5, t + sg * k), v(s + a / 2, y1, t), v(s - a / 2, y1, t)]
                w = [v(s - a / 2, y0 - 0.4, t + sg * k), v(s + a / 2, y0 - 0.4, t + sg * k), q[1], q[0]]
            else:
                q = [v(s + sg * k, y0 + 0.5, t + b / 2), v(s + sg * k, y0 + 0.5, t - b / 2), v(s, y1, t - b / 2), v(s, y1, t + b / 2)]
                w = [v(s + sg * k, y0 - 0.4, t + b / 2), v(s + sg * k, y0 - 0.4, t - b / 2), q[1], q[0]]
            n.vieleck("MesseLicht", q if sg > 0 else q[::-1], (1, 0, 0.3, 1))
            n.vieleck("MesseProfil", w if sg > 0 else w[::-1], (1, 0, 0.3, 1))
            g = [q[0], w[0], None, None]
            if laengs:
                x = s + sg * a / 2
                g = [v(x, y0 - 0.4, t + k), v(x, y0 - 0.4, t - k), v(x, y0 + 0.5, t - k), v(x, y1, t), v(x, y0 + 0.5, t + k)]
            else:
                z = t + sg * b / 2
                g = [v(s - k, y0 - 0.4, z), v(s + k, y0 - 0.4, z), v(s + k, y0 + 0.5, z), v(s, y1, z), v(s - k, y0 + 0.5, z)]
            n.vieleck("MesseLicht", g if sg > 0 else g[::-1], (1, 0, 0.3, 1))
    # Ecktürmchen
    b = 5.0
    for a0, c0 in ((s0, t0), (s0, t1 - b), (s1 - b, t0), (s1 - b, t1 - b)):
        k = (a0 + 0.12, c0 + 0.12, a0 + b - 0.12, c0 + b - 0.12)
        for r in "NOSW":
            R, L = seite(r, *k)
            lo = [eck(L / 2 + x - 0.34, L / 2 + x + 0.34, 3.35, 4.0) for x in (-0.5, 0.5)]
            wand(n, PUTZ, R, [(0, yt - 0.1), (L, yt - 0.1)], [(0, 4.5), (L, 4.5)], lo if stufe == 0 else [], st(0.3, 0.0))
            for o in lo:
                oeffnung(n, stufe, R, o, teilung=0, senk=(), raum=5)
        Dach(k[0], k[1], k[2], k[3], 4.5, 6.6, "s", (("walm", 2.37), ("walm", 2.37)), 0.5, 0.14, ALT).bauen(n, stufe)
        if stufe == 0:
            n.stab("MesseProfil", v(a0 + b / 2, 6.5, c0 + b / 2), v(a0 + b / 2, 7.9, c0 + b / 2), kasten_profil(0.04, 0.04), (1, 0, 0))
    # Vorhalle an der Straßenbahn: zwei runde Vorbauten, dazwischen der Eingang, rotes Schleppdach
    R, L = zwischen((s1, l1), (s1, l0))
    for x0, x1 in ((0.0, 3.9), (L - 3.9, L)):
        k = 7 if stufe == 0 else 4
        xm, w = (x0 + x1) / 2, np.linspace(np.pi, 0, k + 1)
        p = [R.p(xm + 1.95 * np.cos(a), 0, -0.9 - 1.5 * np.sin(a)) for a in w]
        p = [R.p(x0, 0, 0)] + p + [R.p(x1, 0, 0)]
        for a, b_ in zip(p[:-1], p[1:]):
            Q, l = zwischen((a[0], a[2]), (b_[0], b_[2]))
            lo = [eck(l / 2 - 0.27, l / 2 + 0.27, 0.0, 1.3)] if l > 0.7 and stufe == 0 else []
            mauer(n, stufe, Q, l, 1.75, lo, sockel=1.15)
            for o in lo:
                oeffnung(n, stufe, Q, o, 0.14, teilung=0.4, senk=(), raum=5)
    Q, l = zwischen(tuple(R.p(3.9, 0, -0.9)[[0, 2]]), tuple(R.p(L - 3.9, 0, -0.9)[[0, 2]]))
    o = bogen(l / 2, 2.2, -0.2, FUSS, 0.8)
    mauer(n, stufe, Q, l, 1.75, [o])
    n.vieleck("MesseDunkel", [Q.p(x, y, 0.6 if stufe == 0 else -0.02) for x, y in [(l / 2 + 1.1, BODEN)] + o["oben"][::-1] + [(l / 2 - 1.1, BODEN)]], (1, 0, 0.3, 1), None, Q.a)
    q = [R.p(-0.4, 1.72, -2.9), R.p(L + 0.4, 1.72, -2.9), R.p(L - 0.6, 3.9, 0.0), R.p(0.6, 3.9, 0.0)]
    n.vieleck("MesseZiegel", q, st(0.35, 1.0), None, None, True)
    for x, xo in ((-0.4, 0.6), (L + 0.4, L - 0.6)):
        n.vieleck("MesseZiegel", [R.p(x, 1.72, -2.9), R.p(x, 1.72, 0.0), R.p(xo, 3.9, 0.0)], st(0.35, 1.0), None, None, True)


def _ort(x, z):
    """Kartenpunkt im Hallenraster"""
    w = np.radians(5.56)
    dx, dz = x + 960.0, z + 2180.0
    return dx * np.cos(w) + dz * np.sin(w), -dx * np.sin(w) + dz * np.cos(w)


def _haut(n, m, k, ringe, punkt):
    """Zeltbahn aus Ringen um m: punkt(i, j) liefert Halbmesser, Winkel und Höhe. Beidseitig sichtbar"""
    P = [[None] * (k + 1) for _ in range(ringe + 1)]
    for i in range(ringe + 1):
        for j in range(k + 1):
            r, w, y = punkt(i, j % k)
            P[i][j] = v(m[0] + r * np.cos(w), y, m[1] - r * np.sin(w))
    for i in range(ringe):
        for j in range(k):
            a, b, c, d = P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]
            for q in ((a, b, c), (a, c, d)) if i else ((a, b, c),):
                n.vieleck("MesseMembran", list(q), (1, 0, 0.3, 1), [(x[0], x[2]) for x in q], None, True)


def zelte(n, stufe):
    """Sternzelt Ostra-Dome mit zwölf Spitzen auf Fachwerkböcken und das Rundzelt daneben (Umriss, Spitzen und Höhen aus DOM1 und Luftbild)"""
    m = _ort(-1279.0, -2441.5)
    f = 4 if stufe == 0 else 2                 # Teilung zwischen Grat und Kehle
    k, ringe, w0 = 24 * f, 7 if stufe == 0 else 4, np.radians(83.0 + 5.56)

    def stern(i, j):
        q = 1.0 - abs((j / f) % 2.0 - 1.0)     # 0 am Grat, 1 in der Kehle
        a = 1.0 - q
        r = (i / ringe) * (17.2 + 6.9 * a ** 1.7)
        g = r / 24.1
        grat, kehle = 4.9 + 3.7 * g ** 2.3, 4.9 - 6.2 * (r / 17.2) ** 1.9
        return r, w0 + 2 * np.pi * j / k, max(kehle + (grat - kehle) * a ** 1.35, -1.6)
    _haut(n, m, k, ringe, stern)
    for i in range(12):
        w = w0 + np.pi * i / 6
        P = lambda r, a, y: v(m[0] + r * np.cos(a), y, m[1] - r * np.sin(a))      # noqa: E731
        spitze = P(24.3, w, 8.9)
        for sg in (-1, 1):
            n.stab("MesseStahl", P(25.6, w + sg * 0.135, -2.4), spitze, kasten_profil(0.34 if stufe == 0 else 0.26, 0.20), UP, enden=False)
        if stufe == 0:
            for y in (1.0, 4.0):
                g = (y + 2.4) / 11.3
                a, b = (P(25.6, w + sg * 0.135, -2.4) * (1 - g) + spitze * g for sg in (-1, 1))
                n.stab("MesseStahl", a, b, kasten_profil(0.10, 0.10), UP, enden=False)
            n.stab("MesseProfil", spitze, P(29.0, w, -2.2), kasten_profil(0.035, 0.035), UP, enden=False)
    m = _ort(-1155.0, -2421.5)
    k, hoehen = (32 if stufe == 0 else 16), ((0.0, 8.8), (5.0, 8.3), (8.0, 6.9), (12.0, 5.0), (16.0, 3.3), (20.0, 2.0), (20.05, -2.6))
    _haut(n, m, k, len(hoehen) - 1, lambda i, j: (hoehen[i][0], 2 * np.pi * j / k, hoehen[i][1]))
    for x, z, y in ((-1159.0, -2429.0, 12.8), (-1161.5, -2417.0, 13.3), (-1150.0, -2416.5, 11.6), (-1149.5, -2428.0, 11.4)):
        a, b = _ort(x, z)
        n.stab("MesseStahl", v(a, -2.4, b), v(a, y, b), kasten_profil(0.3, 0.3), (1, 0, 0))


H.bauen("zelte", zelte)
for P, N_, U, C in H.netz("zelte", 1).teile["MesseMembran"]:
    H.netz("zelte", 2)._rein("Kollision", P, N_, U, C)
H.bauen("heizhaus", heizhaus)
H.bauen("westnord", westhalle, -108.5, -50.0, -85.0, -73.5, "S")
H.bauen("westsued", westhalle, 27.7, 102.8, 60.0, 71.5, "N")
for q in ((128.8, -28.6, 165.6, -6.4, 12.0), (139.6, -6.4, 150.2, 9.4, 9.0), (150.1, -6.9, 165.8, 9.3, 27.0)):
    H.klotz("heizhaus", *q)
for t, a, b in (("westnord", -108.5, -50.0), ("westsued", 27.7, 102.8)):
    H.klotz(t, -239.7, a, -123.1, b, 4.0)
H.klotz("westnord", -123.1, -85.0, -120.6, -73.5, 2.0)
H.klotz("westsued", -123.1, 60.0, -120.6, 71.5, 2.0)
H.schreiben("messe_bauten.glb")
