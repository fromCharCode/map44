"""Gohliser Straße 20: Wohnhaus der 1990er Jahre mit vier Geschossen und ausgebautem Mansarddach.

Belege: drei freie Straßenbilder von KartaView (15.05.2017, Süd- und Westfront, zwei davon eingemessen mit 3,0 und 1,4 px Restfehler bei 1.600 px Breite),
LoD2 (Umriss mit Seitenflügeln, Treppenhaus und östlichem Anbau), DOM1 (Dachknick, First, flaches Treppenhausdach), Orthophotos 2009 bis 2025 (Nordfront, Gauben, Balkone im Hof).
Hauskoordinaten: x von der Südwestecke nach Osten, y nach Norden, Höhen ab dem Hausfuß der Karte.
"""
import math

from haus import UP, eck, flaeche, kiste, leibung, scheibe, st, wand
from neuhaus import F

W, ROT, BLECH, ZIEGEL = "Putzweiss", "Fensterrot", "Blechgrau", "Ziegeldach"
SW, SO, TIEF = (-2403.99, 414.44), (-2388.43, 410.74), 17.62
G, Y0 = 2.72, 0.14                      # Geschosshöhe und Fußboden im Erdgeschoss
E, K, IN = 10.62, 14.45, 1.28           # Traufe, Dachknick und dessen Abstand von der Wand
XR = 1.24                               # Rücksprung der Westwand zwischen den Flügeln


def go20(h):
    """Gohliser Straße 20: weißer Putzbau, dunkelrote Fensterflügel in weißen Rahmen, rotes Ziegeldach mit Blechgauben, Balkone mit weißen Feldern und roten Stützen, flach gedecktes Treppenhaus in der Mitte der Straßenseite.
    Belegt: Fensterachsen und Höhen der Süd- und Westfront, Balkone dieser Fronten, Nische und Eingangsvorbau im Süden, Dachform, vier kleine Fensterachsen und Nische im Norden.
    ANNAHME: Fenster und Balkontüren der Ostseite, Brüstungshöhen im Norden, Tür des Vorbaus, Breite der Gauben im Norden und Osten"""
    h.koerper(SW, SO, TIEF, E)
    h.rahmenstoff = ROT
    L, D = h.L, h.D
    boden = [Y0 + G * g for g in range(5)]
    steil = (K - E) / IN
    S0, S1, N0, N1 = 7.60, 9.75, L - 5.50, L - 3.00                 # Nischen im Süden und Norden
    AX, A0, A1, AI = L + 3.02, 5.11, 12.50, 1.2                     # östlicher Anbau
    XF, F0, F1, FH = 8.14, 7.52, 9.67, 18.05                        # First

    def rand(s, p, q, fenster):
        """weiße Fasche um die Fenster, nur in der Nähe"""
        if s:
            return
        R = h.rahmen(p, q)
        for x, b, y0, y1, art in fenster:
            l, r, m = x - b / 2, x + b / 2, 0.11
            for w in ((l - m, l, y0, y1), (r, r + m, y0, y1), (l - m, r + m, y1, y1 + m)):
                kiste(h.netze[s], "Attika", R, *w, -0.025, 0.0, F)
            if art == "zwei" and b > 1.2:
                kiste(h.netze[s], "Attika", R, x - 0.07, x + 0.07, y0, y1, 0.03, 0.15, F)

    def mauer(s, p, q, oben, fenster=(), unten=None, stoff=W):
        h.mauer(s, p, q, stoff, oben, fenster, unten)
        rand(s, p, q, fenster)

    def achse(x, b, stock=range(4), br=0.74, fh=1.42):
        return [(x, b, boden[g] + br, boden[g] + br + fh, "zwei" if b > 1.05 else "einfach") for g in stock]

    def tueren(x, b, stock):
        return [(x, b, boden[g] + 0.06, boden[g] + 2.16, "tuer") for g in stock]

    def gelaender(s, p, q, y):
        """Brüstung eines Balkons: rote Stützen und Rohre, weiße Felder mit Kreuz"""
        n, R, B = h.netze[s], h.rahmen(p, q), math.dist(p, q)
        if s == 2:
            return flaeche(n, "Attika", [R.p(0, y + 0.1), R.p(B, y + 0.1), R.p(B, y + 0.9), R.p(0, y + 0.9)], F, R.a)
        feld = max(1, round(B / 1.15))
        for i in range(feld + 1):
            x = min(max(B * i / feld, 0.03), B - 0.03)
            kiste(n, ROT, R, x - 0.03, x + 0.03, y - 0.16, y + 1.04, -0.05, 0.0, F)
        kiste(n, ROT, R, 0.0, B, y + 1.0, y + 1.04, -0.045, -0.005, F)
        kiste(n, ROT, R, 0.0, B, y + 0.88, y + 0.905, -0.035, -0.012, F)
        for i in range(feld):
            a, b, u, o = B * i / feld + 0.05, B * (i + 1) / feld - 0.05, y + 0.10, y + 0.80
            kiste(n, "Attika", R, a, b, u, o, -0.034, -0.016, F)
            if s == 0:
                for v0, v1 in ((u, o), (o, u)):
                    d = 0.012 * math.hypot(b - a, o - u) / (b - a)
                    P = [R.p(a, v0 - d, -0.038), R.p(b, v1 - d, -0.038), R.p(b, v1 + d, -0.038), R.p(a, v0 + d, -0.038)]
                    flaeche(n, "Eisengrau", P, F, R.a)

    def balkon(s, x0, x1, y0, y1, stock, seiten):
        for g in stock:
            h.quader(s, "Attika", x0, x1, y0, y1, boden[g] - 0.20, boden[g] - 0.01)
            for w in seiten:
                p, q = {"S": ((x0, y0), (x1, y0)), "O": ((x1, y0), (x1, y1)), "N": ((x1, y1), (x0, y1)), "W": ((x0, y1), (x0, y0))}[w]
                gelaender(s, p, q, boden[g])

    def hang(s, p, q, li=True, re=True, neben=(0, 0)):
        """steile Dachfläche über der Wand p nach q mit Überstand; li und re: Grat statt Ortgang"""
        n, R, B = h.netze[s], h.rahmen(p, q), math.dist(p, q)
        ue = 0.42
        a, b = -ue if li else 0.0, B + ue if re else B
        c, d = IN if li else 0.0, B - IN if re else B
        y = E - 0.12
        m = R.a * steil + UP
        P = [R.p(a, y, -ue), R.p(b, y, -ue), R.p(d, K, IN), R.p(c, K, IN)]
        flaeche(n, ZIEGEL, P, F, m)
        flaeche(n, "Holzbraun", [R.p(a, y - 0.03, -ue), R.p(b, y - 0.03, -ue), R.p(b if not re else B, y - 0.03, 0.0), R.p(a if not li else 0.0, y - 0.03, 0.0)], F, -UP)
        if s < 2:
            kiste(n, "Rinne", R, a, b, y - 0.10, y + 0.03, -ue - 0.11, -ue + 0.01, F)
        else:
            flaeche(n, "Rinne", [R.p(a, y - 0.10, -ue), R.p(b, y - 0.10, -ue), R.p(b, y + 0.03, -ue), R.p(a, y + 0.03, -ue)], F, R.a)
        for x, grat, vz in ((0.0, li, -1), (B, re, 1)):            # Wange unter dem Ortgang neben einer Nische
            if not grat:
                t = (E - y) / (K - y) * (IN + ue) - ue
                flaeche(n, W, [R.p(x, E, 0.0), R.p(x, E, IN), R.p(x, K, IN), R.p(x, E + (0.0 - t) * (K - y) / (IN + ue), 0.0)], F, R.u * vz)
                if s < 2:
                    flaeche(n, "Attika", [R.p(x, y - 0.03, -ue), R.p(x, y - 0.03, 0.0), R.p(x, K - 0.10, IN), R.p(x, K, IN), R.p(x, y, -ue)], F, R.u * vz)

    def gaube(s, p, q, x, b, tief=-0.28):
        """Blechgaube mit Fenstertür und Gitter, flaches Zeltdach"""
        n, R = h.netze[s], h.rahmen(p, q)
        l, r, oben = x - b / 2, x + b / 2, boden[4] + 2.62
        yu = E - 0.12 + (tief + 0.42) * (K - E + 0.12) / (IN + 0.42)
        o = eck(x - 0.80, x + 0.80, boden[4] + 0.12, boden[4] + 2.14)
        t0 = 0.0 if s == 2 else 0.12
        wand(n, BLECH, R, [(l, yu), (r, yu)], [(l, oben), (r, oben)], [o], F, tief)
        if s < 2:
            leibung(n, BLECH, R, o, 0.12, F, tief)
        scheibe(n, R, o, s, "Attika", (x, p[0], p[1]), "zwei", 0, tief + (t0 or -0.004))
        for vz, w in ((-1, l), (1, r)):
            flaeche(n, BLECH, [R.p(w, yu, tief), R.p(w, oben, tief), R.p(w, oben, (oben - E + 0.12) * (IN + 0.42) / (K - E + 0.12) - 0.42)], F, R.u * vz)
        kiste(n, BLECH, R, l - 0.07, r + 0.07, oben, oben + 0.10, tief - 0.12, IN, F)
        s0, s1, t1, t2, y = l - 0.02, r + 0.02, tief - 0.06, IN + 0.9, oben + 0.10
        sp, hi = R.p(x, y + 0.42, tief + b / 2), R.p(x, y + 0.42, t2)
        flaeche(n, BLECH, [R.p(s0, y, t1), R.p(s1, y, t1), sp], F, R.a + UP)
        flaeche(n, BLECH, [R.p(s1, y, t1), R.p(s1, y, t2), hi, sp], F, R.u + UP)
        flaeche(n, BLECH, [R.p(s0, y, t2), R.p(s0, y, t1), sp, hi], F, -R.u + UP)
        if s < 2:
            for yy in (0.95, 0.70, 0.45):
                kiste(n, "Eisengrau", R, x - 0.86, x + 0.86, boden[4] + yy, boden[4] + yy + 0.03, tief - 0.10, tief - 0.07, F)

    def bau(h, s):
        n = h.netze[s]
        # Südfront
        a, b = (0, 0), (S0, 0)
        mauer(s, a, b, E, achse(1.96, 1.42) + achse(6.33, 1.42))
        mauer(s, (S0, 0), (S0, IN), E)
        mauer(s, (S0, IN), (S1, IN), K, [])
        mauer(s, (S1, IN), (S1, 0), E)
        mauer(s, (S1, 0), (L, 0), E, tueren(11.95 - S1, 1.7, range(1, 4)) + achse(11.95 - S1, 1.7, (0,)) + achse(14.55 - S1, 0.9))
        # Ostseite mit Anbau
        mauer(s, (L, 0), (L, A0), E, tueren(3.3, 1.7, range(4)))
        mauer(s, (L, A0), (AX, A0), E, achse(1.55, 1.1))
        mauer(s, (AX, A0), (AX, A1), E, achse(1.9, 1.42) + achse(A1 - A0 - 1.9, 1.42))
        mauer(s, (AX, A1), (L, A1), E, achse(1.55, 1.1))
        mauer(s, (L, A1), (L, D), E, tueren(D - A1 - 3.3, 1.7, range(4)))
        # Nordfront: Nische und kleine Fenster
        mauer(s, (L, D), (N1, D), E)
        mauer(s, (N1, D), (N1, D - IN), E)
        mauer(s, (N1, D - IN), (N0, D - IN), K, tueren(1.25, 1.7, range(1, 4)) + achse(1.25, 1.7, (0,)))
        mauer(s, (N0, D - IN), (N0, D), E)
        klein = [q for x in (6.05, 7.5, 9.0) for q in achse(N0 - L + x, 0.78, br=1.0, fh=1.15)]
        mauer(s, (N0, D), (0, D), E, klein + achse(N0 - L + 11.6, 1.1))
        # Westfront: zwei Flügel, Nischen mit Balkonen, Treppenhaus
        SF, T0, T1, NF, xt, TH = 5.25, 7.10, 10.49, 12.34, -0.52, 14.30
        mauer(s, (0, D), (0, NF), E, achse(D - 14.2, 2.35))
        mauer(s, (0, NF), (XR, NF), E)
        mauer(s, (XR, NF), (XR, T1), K, tueren((NF - T1) / 2, 1.5, range(5)))
        mauer(s, (IN + 0.4, T1), (xt, T1), TH)
        mauer(s, (xt, T1), (xt, T0), TH, [(1.3, 0.72, boden[g] + 0.40, boden[g] + 2.10, "einfach") for g in range(5)])
        mauer(s, (xt, T0), (IN + 0.4, T0), TH)
        mauer(s, (XR, T0), (XR, SF), K, tueren((T0 - SF) / 2, 1.5, range(5)))
        mauer(s, (XR, SF), (0, SF), E)
        mauer(s, (0, SF), (0, 0), E, achse(SF - 3.2, 2.35))
        h.dachflaeche(s, "Dachbahn", xt, IN + 0.4, T0, T1, TH - 0.02)
        for w in ((xt - 0.06, IN + 0.3, T0 - 0.06, T0 + 0.14), (xt - 0.06, IN + 0.3, T1 - 0.14, T1 + 0.06), (xt - 0.06, xt + 0.14, T0 + 0.14, T1 - 0.14)):
            h.quader(s, BLECH, *w, TH - 0.10, TH + 0.08)
        # Balkone
        balkon(s, -1.15, XR, SF + 0.02, T0 - 0.01, range(1, 5), "WS")
        balkon(s, -1.15, XR, T1 + 0.01, NF - 0.02, range(1, 5), "WN")
        for y0, y1, w in ((T0 - 0.01, T0 + 0.42, "W"), (T1 - 0.42, T1 + 0.01, "W")):     # die Platten greifen ein Stück vor das Treppenhaus
            balkon(s, -1.15, xt, y0, y1, range(1, 5), w)
        balkon(s, 10.90, 13.05, -1.10, 0.0, range(1, 5), "SOW")
        balkon(s, N0 + 0.02, N1 - 0.02, D - IN, D + 0.95, range(1, 5), "NOW")
        balkon(s, L, L + 1.05, 2.15, 4.45, range(1, 5), "SON")
        balkon(s, L, L + 1.05, 13.20, 15.50, range(1, 5), "SON")
        # steile Dachflächen
        hang(s, (0, 0), (S0, 0), True, False)
        hang(s, (S1, 0), (L, 0), False, True)
        hang(s, (L, 0), (L, D))
        hang(s, (L, D), (N1, D), True, False)
        hang(s, (N0, D), (0, D), False, True)
        hang(s, (0, D), (0, NF), True, False)
        hang(s, (0, SF), (0, 0), False, True)
        hang(s, (AX, A0), (AX, A1))
        for p, q, li in (((L - IN, A0), (AX, A0), False), ((AX, A1), (L - IN, A1), True)):
            hang(s, p, q, li, not li)
        # oberes Dach: Walm mit kurzem First, dazu der Rücken des Anbaus
        i = IN
        eckp = [(i, i), (L - i, i), (L - i, D - i), (i, D - i)]
        q3 = lambda x, y, z: h.q3(x, y, z)
        Rs = h.R
        a_, b_ = (XF, F0), (XF, F1)
        for f, P in (("S", [(*eckp[0], K), (*eckp[1], K), (*a_, FH)]), ("O", [(*eckp[1], K), (*eckp[2], K), (*b_, FH), (*a_, FH)]), ("N", [(*eckp[2], K), (*eckp[3], K), (*b_, FH)]), ("W", [(*eckp[3], K), (*eckp[0], K), (*a_, FH), (*b_, FH)])):
            Q = [q3(*p) for p in P]
            flaeche(n, ZIEGEL, Q, F, Rs[f].a * 0.5 + UP)
            if s == 0:
                flaeche(h.kollision, "Putz", Q, st(), Rs[f].a * 0.5 + UP)
        ym, fa, xe = (A0 + A1) / 2, 16.05, AX - IN
        m = (FH - K) / (L - i - XF)
        xi = L - i - (fa - K) / m
        y0, y1 = A0 + i, A1 - i
        flaeche(n, ZIEGEL, [q3(L - i, y0, K), q3(xe, y0, K), q3(xe - 1.7, ym, fa), q3(xi, ym, fa)], F, Rs["S"].a * 0.5 + UP)
        flaeche(n, ZIEGEL, [q3(xe, y1, K), q3(L - i, y1, K), q3(xi, ym, fa), q3(xe - 1.7, ym, fa)], F, Rs["N"].a * 0.5 + UP)
        flaeche(n, ZIEGEL, [q3(xe, y0, K), q3(xe, y1, K), q3(xe - 1.7, ym, fa)], F, Rs["O"].a * 0.5 + UP)
        # Gauben und Dachfenster
        gaube(s, (0, 0), (L, 0), 6.40, 2.15)
        gaube(s, (0, 0), (L, 0), 11.98, 2.25)
        gaube(s, (0, D), (0, 0), D - 1.55 - 2.10, 2.15)
        gaube(s, (0, D), (0, 0), 1.55 + 2.10, 2.15)
        gaube(s, (L, D), (0, D), 8.10, 2.10)
        gaube(s, (L, 0), (L, D), 3.30, 2.20)
        gaube(s, (L, 0), (L, D), 14.35, 2.20)
        # Anbau vor der Eingangsnische mit Pultdach
        X0, X1, Y, ho, hu = S0 + 0.12, 10.51, -1.84, 4.38, 3.52
        u = h.grund(SW, SO) - 0.5
        wand(n, W, h.rahmen((X0, Y), (X1, Y)), [(0, u), (X1 - X0, u)], [(0, hu), (X1 - X0, hu)], [eck(0.55, 2.0, Y0, Y0 + 2.25)], F)
        R, o = h.rahmen((X0, Y), (X1, Y)), eck(0.55, 2.0, Y0, Y0 + 2.25)
        if s < 2:
            leibung(n, W, R, o, 0.12, F, sohle=False)
        scheibe(n, R, o, s, ROT, (1, 2, 3), "zwei", 0, 0.12 if s < 2 else -0.004)
        for p, q, l, r in (((X0, 0), (X0, Y), ho, hu), ((X1, Y), (X1, 0), hu, ho)):
            wand(n, W, h.rahmen(p, q), [(0, u), (-Y, u)], [(0, l), (-Y, r)], [], F)
        g = (ho - hu) / -Y
        P = [(X0 - 0.12, Y - 0.35, hu - 0.35 * g + 0.10), (X1 + 0.12, Y - 0.35, hu - 0.35 * g + 0.10), (X1 + 0.12, 0.0, ho + 0.10), (X0 - 0.12, 0.0, ho + 0.10)]
        flaeche(n, ZIEGEL, [q3(*p) for p in P], F, Rs["S"].a * g + UP)
        flaeche(n, "Attika", [q3(x, y, z - 0.10) for x, y, z in P], F, -UP)
        for x, vz in ((X0 - 0.12, -1), (X1 + 0.12, 1)):
            flaeche(n, "Attika", [q3(x, Y - 0.35, P[0][2] - 0.14), q3(x, 0.0, P[2][2] - 0.14), q3(x, 0.0, P[2][2]), q3(x, Y - 0.35, P[0][2])], F, Rs["S"].u * vz)
        flaeche(n, ZIEGEL, [q3(*w) for w in ((S0 + 0.01, 0.0, ho + 0.10), (S1 - 0.01, 0.0, ho + 0.10), (S1 - 0.01, IN, ho + 0.10 + IN * g), (S0 + 0.01, IN, ho + 0.10 + IN * g))], F, Rs["S"].a * g + UP)
        # Schornsteine
        for x, y in ((7.4, 6.5), (9.6, 10.3)):
            h.quader(s, BLECH, x - 0.42, x + 0.42, y - 0.32, y + 0.32, 16.6, FH + 0.75)
        if s < 2:                       # Dachfenster und Fallrohre der Straßenseiten
            for f, x, t in (("S", 2.2, 0.62), ("S", 3.75, 0.62), ("N", L - 1.9, 0.62), ("N", L - 3.4, 0.62)):
                R = Rs[f]
                y = lambda t: E - 0.12 + (t + 0.42) * (K - E + 0.12) / (IN + 0.42) + 0.05
                P = [R.p(x - 0.45, y(0.42), 0.42), R.p(x + 0.45, y(0.42), 0.42), R.p(x + 0.45, y(0.98), 0.98), R.p(x - 0.45, y(0.98), 0.98)]
                flaeche(n, "GlasHaus", P, F, R.a * steil + UP)
                for l, r in ((x - 0.53, x - 0.45), (x + 0.45, x + 0.53)):
                    flaeche(n, BLECH, [R.p(l, y(0.36) + 0.02, 0.36), R.p(r, y(0.36) + 0.02, 0.36), R.p(r, y(1.03) + 0.02, 1.03), R.p(l, y(1.03) + 0.02, 1.03)], F, R.a * steil + UP)
            for p, q, x in (((0, 0), (L, 0), S0 - 0.12), ((0, D), (0, 0), D - SF + 0.10), ((0, D), (0, 0), D - NF - 0.10), ((0, 0), (L, 0), S1 + 0.12)):
                kiste(n, "Rinne", h.rahmen(p, q), x - 0.05, x + 0.05, u, E - 0.2, -0.13, -0.03, F)
    return dict(bau=bau)


G20 = {"go20": (["JPnR"], "408_5654", go20)}
