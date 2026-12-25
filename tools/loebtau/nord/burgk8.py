"""Burgkstraße 8: Gewerbehalle mit sehr flachem Satteldach.

Belege: LoD2 und DOM1 (Umriss, Traufe 5,9 m, First 6,7 m, Vordächer im Hof 4,8 und 5,5 m, freies Dach im Süden 4,3 m), Orthophotos 2012 bis 2025.
Hauskoordinaten: x von der Südwestecke nach Osten, y nach Norden.
"""
from haus import UP, eck, flaeche, kiste, leibung, scheibe, wand
from neuhaus import F

W, KANTE = "Attika", "Fensterblau"
SW, SO, TIEF = (-2246.7, 553.2), (-2228.8, 549.0), 37.25


def burgk8(h):
    """Burgkstraße 8: helle Gewerbehalle mit flachem Satteldach, das nördliche Zwei-Drittel weiß, das südliche hellgrau, dunkelblaue Dachkante, im Hof zwei angebaute Vordächer und ein freies Dach auf Stützen.
    Belegt: Umriss, Höhen, Dachfarben, Dachkante der Südseite, kleine hohe Fenster im Süden der Straßenseite (Orthophoto 2012).
    ANNAHME: Größe der Fenster, Rolltore zur Hofseite, Stützen der Vordächer"""
    E, FI, GR = 5.82, 6.72, 12.3
    h.koerper(SW, SO, TIEF, E)
    L, D, M = h.L, h.D, h.L / 2

    def feld(s, stoff, P, normal):
        flaeche(h.netze[s], stoff, [h.q3(*p) for p in P], F, normal)

    def tor(s, R, x, b, y0, y1):
        """Rolltor: waagerecht geteilte Fläche, etwas zurückgesetzt"""
        n, o = h.netze[s], eck(x - b / 2, x + b / 2, y0, y1)
        if s < 2:
            leibung(n, W, R, o, 0.18, F, sohle=False)
        t = 0.18 if s < 2 else -0.004
        flaeche(n, "Attikagrau", [R.p(x - b / 2, y0, t), R.p(x + b / 2, y0, t), R.p(x + b / 2, y1, t), R.p(x - b / 2, y1, t)], F, R.a)
        if s == 0:
            for i in range(1, 7):
                y = y0 + (y1 - y0) * i / 7
                kiste(n, "Blechgrau", R, x - b / 2, x + b / 2, y - 0.02, y + 0.02, t - 0.02, t, F)

    def bau(h, s):
        n, u = h.netze[s], h.grund(SW, SO) - 0.6
        for f in "SN":
            wand(n, W, h.R[f], [(0, u), (L, u)], [(0, E), (M, FI), (L, E)], [], F)
        # Straßenseite: Fensterband dicht unter der Traufe, nur im südlichen Drittel
        R, xs = h.R["W"], [D - 7.9 + 1.65 * i for i in range(5)]
        lo = [eck(x - 0.55, x + 0.55, 4.45, 5.20) for x in xs]
        wand(n, W, R, [(0, u), (D, u)], [(0, E), (D, E)], lo, F)
        for i, o in enumerate(lo):
            if s < 2:
                leibung(n, W, R, o, 0.12, F)
            scheibe(n, R, o, s, "Attikagrau", (i, 8, 0), "einfach", 0, 0.12 if s < 2 else -0.004)
        # Hofseite mit zwei Toren unter dem Vordach
        R, tore = h.R["O"], ((27.4, 3.4, 0.0, 3.6), (31.6, 3.4, 0.0, 3.6))
        wand(n, W, R, [(0, u), (D, u)], [(0, E), (D, E)], [eck(x - b / 2, x + b / 2, y0, y1) for x, b, y0, y1 in tore], F)
        for t in tore:
            tor(s, R, *t)
        # Dach
        steig, ue = (FI - E) / M, 0.12
        kante = E - steig * ue
        for a, c, stoff in ((-ue, GR, "Dachhell"), (GR, D + ue, "Putzweiss")):
            feld(s, stoff, [(-ue, a, kante + 0.06), (M, a, FI + 0.06), (M, c, FI + 0.06), (-ue, c, kante + 0.06)], UP)
            feld(s, stoff, [(M, a, FI + 0.06), (L + ue, a, kante + 0.06), (L + ue, c, kante + 0.06), (M, c, FI + 0.06)], UP)
        for f in "SN":                                # Kante an den Giebeln, folgt der Dachneigung
            R = h.R[f]
            for x0, x1, y0, y1 in ((-ue, M, kante, FI), (M, L + ue, FI, kante)):
                flaeche(n, KANTE, [R.p(x0, y0 - 0.42, -ue), R.p(x1, y1 - 0.42, -ue), R.p(x1, y1 + 0.06, -ue), R.p(x0, y0 + 0.06, -ue)], F, R.a)
                flaeche(n, KANTE, [R.p(x0, y0 - 0.42, -ue), R.p(x1, y1 - 0.42, -ue), R.p(x1, y1 - 0.42, 0.0), R.p(x0, y0 - 0.42, 0.0)], F, -UP)
        for f in "WO":
            kiste(n, KANTE, h.R[f], 0.0 - ue, D + ue, kante - 0.30, kante + 0.05, -ue, 0.0, F)
        # niedriger Zwischenbau zur Nachbarhalle
        h.quader(s, W, L - 0.05, L + 2.6, 0.5, 11.6, u, 3.40)
        h.quader(s, "Dachhell", L - 0.05, L + 2.7, 0.4, 11.7, 3.40, 3.52)
        # Vordächer im Hof
        for x1, a, c, y0, y1, stoff in ((L + 2.4, 13.6, 25.0, 5.62, 5.36, "Dachhell"), (L + 5.0, 25.0, 33.7, 4.66, 4.96, "Putzweiss")):
            P = [(L, a, y0), (x1, a, y1), (x1, c, y1), (L, c, y0)]
            feld(s, stoff, P, UP)
            feld(s, "Attikagrau", [(x, y, z - 0.20) for x, y, z in P], -UP)
            for p, q in zip(P, P[1:]):
                pq = h.q3(*q) - h.q3(*p)
                flaeche(n, "Attikagrau", [h.q3(p[0], p[1], p[2] - 0.20), h.q3(q[0], q[1], q[2] - 0.20), h.q3(*q), h.q3(*p)], F, (-pq[2], 0.0, pq[0]))
            for y in (a + 0.2, (a + c) / 2, c - 0.2):
                h.quader(s, "Blechgrau", x1 - 0.32, x1 - 0.14, y - 0.09, y + 0.09, u, y1 - 0.18)
        # freies Dach auf Stützen zwischen Halle und Nachbargrundstück
        for x0, x1, a, c in ((12.35, 20.6, -5.3, -0.25), (20.6, 25.5, -10.6, -0.25)):
            h.quader(s, "Dachhell", x0, x1, a, c, 4.05, 4.28)
            for x in (x0 + 0.3, x1 - 0.3):
                for y in (a + 0.3, c - 0.3):
                    h.quader(s, "Blechgrau", x - 0.08, x + 0.08, y - 0.08, y + 0.08, u, 4.05)
    return dict(bau=bau)


B8 = {"burgk8": (["JDtG"], "408_5654", burgk8)}
