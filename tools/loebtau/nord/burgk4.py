"""Burgkstraße 4: Wohnhaus, zwischen 2018 und 2021 gebaut.

Belege: DOM1 (Baukörper, Attika 13,2 m, Staffelgeschoss 15,6 m, Anbau 6,3 m, Balkone), Orthophotos 2021 und 2025 mit lesbarer Südseite, Umriss OpenStreetMap.
Das LoD2 der Karte steht rund 3 m zu weit östlich und wird ersetzt. Alle Maße in Hauskoordinaten: x von der Südwestecke nach Osten, y nach Norden.
"""
from haus import UP, flaeche, kiste
from modern import gelaender
from neuhaus import F, raster

W, DIELE = "Putzweiss", "Diele"
SW, SO, TIEF = (-2233.3, 601.95), (-2216.68, 598.15), 13.0


def burgk4(h):
    """Burgkstraße 4 (Neubau zwischen 2018 und 2021): vier weiße Geschosse, begrüntes Staffelgeschoss mit umlaufender Dachterrasse, zweigeschossiger Anbau mit Terrasse im Osten.
    Belegt: Baukörper und Höhen, Südseite mit geschlossener Wandscheibe, gerilltem Feld über der eingezogenen Gartenterrasse, Balkonen und Fensterachse, Balkone der Straßenseite, Lage des Aufzugskopfs.
    ANNAHME: Fenster der Nord-, Ost- und Westseite, Haustür im Norden am Ende des Zugangswegs, Geländerform, Holzton des Staffelgeschosses nur nach der Farbe im Orthophoto"""
    AT, T = 13.25, 15.6
    h.koerper(SW, SO, TIEF, AT)
    L, D, G, y0 = h.L, h.D, 3.05, 0.12
    fl = [y0 + G * g for g in range(5)]
    xa, xb, xc, xd, tl = 4.15, 6.70, 9.40, 13.10, 1.7                    # Südseite: Wandscheibe, gerilltes Feld, Pfeiler, Balkone, Fensterachse
    AX0, AX1, AY0, AY1, AH = L, L + 3.25, 4.6, 10.4, 6.35                # Anbau im Osten
    WY0, WY1, WT = 1.0, 7.1, 1.35                                        # Balkone der Straßenseite
    s0, s1, r0, r1 = 1.60, L - 0.95, 0.95, D - 0.45                      # Staffelgeschoss
    tuer_ = lambda x, b, g, hoch=2.30: (x, b, fl[g] + 0.04, fl[g] + hoch, "tuer")              # noqa: E731
    fen = lambda x, b, g, br=0.90, fh=1.45: (x, b, fl[g] + br, fl[g] + br + fh, "zwei")        # noqa: E731

    def zaun(s, P, y, hoch=0.98):
        gelaender(h, s, [h.ort_(*p) for p in P], y, hoch=hoch, abstand=0.11)

    def balkon(s, x0, x1, a, b, y, P):
        """Weiße Platte mit Dielenboden und Stabgeländer entlang P"""
        h.quader(s, "Attika", x0, x1, a, b, y - 0.24, y - 0.03)
        h.dachflaeche(s, DIELE, x0 + 0.06, x1 - 0.06, a + 0.06, b, y)
        for q in ((x0, x1, a, a + 0.06), (x0, x0 + 0.06, a, b), (x1 - 0.06, x1, a, b)):
            h.quader(s, "Attika", *q, y - 0.03, y + 0.05)
        zaun(s, P, y)

    def bau(h, s):
        n = h.netze[s]
        # Süden
        h.mauer(s, (0, 0), (xa, 0), W, AT)
        h.mauer(s, (xa, 0), (xb, 0), W, AT, unten=fl[1] - 0.35)
        h.mauer(s, (xb, 0), (xc, 0), W, AT)
        h.mauer(s, (xc, 0), (xd, 0), W, fl[4], [tuer_((xd - xc) / 2, 2.9, g) for g in range(4)])
        h.mauer(s, (xd, 0), (L, 0), W, AT, [fen(1.62, 1.15, g) for g in range(4)])
        # eingezogene Gartenterrasse unter dem gerillten Feld
        h.mauer(s, (xa, 0), (xa, tl), W, fl[1])
        h.mauer(s, (xa, tl), (xb, tl), W, fl[1], [tuer_((xb - xa) / 2, 1.9, 0)])
        h.mauer(s, (xb, tl), (xb, 0), W, fl[1])
        flaeche(n, W, [h.q3(*w, fl[1] - 0.35) for w in ((xa, 0), (xb, 0), (xb, tl), (xa, tl))], F, -UP)
        h.dachflaeche(s, DIELE, xa, xb, -0.05, tl, y0)
        if s < 2:                                                        # waagerechte Rillen, zwei je Geschoss
            R = h.rahmen((xa, 0), (xb, 0))
            for i in range(1, 7):
                y = fl[1] + (i - 0.5) * G / 2
                kiste(n, "Putzgrau", R, 0.04, xb - xa - 0.04, y - 0.05, y + 0.05, -0.012, 0.0, F)
        for g in (1, 2, 3):
            balkon(s, xc, xd, -1.0, 0.0, fl[g], [(xc + 0.04, 0.0), (xc + 0.04, -0.96), (xd - 0.04, -0.96), (xd - 0.04, 0.0)])
        # Osten mit Anbau
        h.mauer(s, (L, 0), (L, AY0), W, AT, [fen(2.3, 1.15, g) for g in range(4)])
        h.mauer(s, (L, AY0), (L, AY1), W, AT, [fen(3.9, 1.15, g) for g in (2, 3)] + [tuer_(1.7, 1.9, 2)], unten=fl[2] - 0.05)
        h.mauer(s, (L, AY1), (L, D), W, AT, [fen(1.3, 0.95, g) for g in range(4)])
        h.mauer(s, (AX0, AY0), (AX1, AY0), W, AH, [tuer_(1.62, 2.1, g) for g in range(1)] + [fen(1.62, 1.8, 1)])
        h.mauer(s, (AX1, AY0), (AX1, AY1), W, AH, [fen(2.9, 1.8, g) for g in range(2)])
        h.mauer(s, (AX1, AY1), (AX0, AY1), W, AH)
        h.dachflaeche(s, DIELE, AX0, AX1 - 0.25, AY0 + 0.25, AY1 - 0.25, fl[2] - 0.02)
        for q in ((AX0, AX1, AY0, AY0 + 0.25), (AX1 - 0.25, AX1, AY0 + 0.25, AY1 - 0.25), (AX0, AX1, AY1 - 0.25, AY1)):
            h.quader(s, "Attika", *q, fl[2] - 0.05, AH + 0.02)
        zaun(s, [(AX0, AY0 + 0.12), (AX1 - 0.12, AY0 + 0.12), (AX1 - 0.12, AY1 - 0.12), (AX0, AY1 - 0.12)], AH, 0.75)
        # Norden und Straßenseite
        nord = [q for q in raster(L, 1.15, y0, 5, G, range(4)) if abs(q[0] - (L - 3.4)) > 2.0]
        h.mauer(s, (L, D), (0, D), W, AT, nord + [(L - 3.4, 1.15, fl[g] + 0.90, fl[g] + 2.35, "zwei") for g in (1, 2, 3)], tueren=[(L - 3.4, 1.25, y0, y0 + 2.2)])
        west = [fen(D - y, 1.15, g) for y in (11.2, 8.7) for g in range(4)] + [tuer_(D - y, 2.0, g) for y in (5.6, 2.5) for g in range(4)]
        h.mauer(s, (0, D), (0, 0), W, AT, west)
        for g in (1, 2, 3):
            x0, x1, y = -WT, 0.0, fl[g]
            h.quader(s, "Attika", x0, x1, WY0, WY1, y - 0.24, y - 0.03)
            h.dachflaeche(s, DIELE, x0 + 0.06, x1, WY0 + 0.06, WY1 - 0.06, y)
            for q in ((x0, x0 + 0.06, WY0, WY1), (x0 + 0.06, x1, WY0, WY0 + 0.06), (x0 + 0.06, x1, WY1 - 0.06, WY1)):
                h.quader(s, "Attika", *q, y - 0.03, y + 0.05)
            zaun(s, [(0.0, WY1 - 0.04), (x0 + 0.04, WY1 - 0.04), (x0 + 0.04, WY0 + 0.04), (0.0, WY0 + 0.04)], y)
        # Dachterrasse: Attika innen, im Süden über den Balkonen offen
        a = 0.30
        for q in ((0, xc, 0, a), (xd, L, 0, a), (0, a, a, D - a), (L - a, L, a, D - a), (0, L, D - a, D)):
            h.quader(s, W, *[v_ + d for v_, d in zip(q, (0.004, -0.004, 0.004, -0.004))], fl[4] - 0.03, AT - 0.05)
        for q in ((0, xc, 0, a), (xd, L, 0, a), (0, a, a, D - a), (L - a, L, a, D - a), (0, L, D - a, D)):
            h.quader(s, "Attika", q[0] - (0.03 if q[0] == 0 else 0), q[1] + (0.03 if q[1] == L else 0), q[2] - (0.03 if q[2] == 0 else 0), q[3] + (0.03 if q[3] == D else 0), AT - 0.05, AT + 0.01)
        h.dachflaeche(s, DIELE, a, L - a, a, D - a, fl[4])
        balkon(s, xc, xd, -1.0, a, fl[4], [(xc + 0.04, 0.0), (xc + 0.04, -0.96), (xd - 0.04, -0.96), (xd - 0.04, 0.0)])
        # Staffelgeschoss
        S_ = s1 - s0
        h.mauer(s, (s0, r0), (s1, r0), DIELE, T - 0.42, [tuer_(2.2, 2.4, 4), tuer_(6.2, 2.4, 4), tuer_(xc + 1.85 - s0, 2.9, 4), tuer_(S_ - 1.6, 1.8, 4)], unten=fl[4])
        h.mauer(s, (s1, r0), (s1, r1), DIELE, T - 0.42, [tuer_(2.6, 1.9, 4), fen(6.8, 1.15, 4)], unten=fl[4])
        h.mauer(s, (s1, r1), (s0, r1), W, T - 0.42, [fen(x, 1.15, 4) for x in (2.4, 5.4, 11.8)], unten=fl[4])
        h.mauer(s, (s0, r1), (s0, r0), DIELE, T - 0.42, [fen(3.2, 1.15, 4), tuer_(7.6, 1.9, 4)], unten=fl[4])
        u = 0.22
        h.quader(s, "Attika", s0 - u, s1 + u, r0 - u, r1 + u, T - 0.42, T - 0.12)
        for q in ((s0 - u, s1 + u, r0 - u, r0 + 0.08), (s0 - u, s1 + u, r1 - 0.08, r1 + u), (s0 - u, s0 + 0.08, r0 + 0.08, r1 - 0.08), (s1 - 0.08, s1 + u, r0 + 0.08, r1 - 0.08)):
            h.quader(s, "Attika", *q, T - 0.12, T)
        h.dachflaeche(s, "Gruendach", s0 + 0.08, s1 - 0.08, r0 + 0.08, r1 - 0.08, T - 0.06)
        h.quader(s, "Attika", 9.9, 12.1, 9.5, 11.7, T - 0.13, T + 0.80)          # Aufzugskopf mit Rauchabzug
        h.quader(s, "GlasHaus", 10.5, 11.2, 10.1, 11.2, T + 0.80, T + 0.90)
    return dict(bau=bau)


B4 = {"burgk4": (["DESNATP1cN0000gG"], "408_5654", burgk4)}
