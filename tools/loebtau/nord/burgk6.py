"""Burgkstraße 6 und 10 (Altbau): zwei eingeschossige Häuser in Gärten auf der Ostseite, tiefer gelegen als die Straße.

Belege: LoD2 und DOM1 (Umriss, Höhen: Dachkante Nr. 6 bei 16,15 m, Traufe Nr. 10 bei 16,4 m und First bei 17,1 m über dem Meer), Orthophotos 2009 bis 2025 (Dachformen, Farben, Schornsteine).
Kein Straßenbild: Wandfarbe, Fenster und Türen sind ANNAHME. Hauskoordinaten: x von der Südwestecke nach Osten, y nach Norden.
"""
from haus import UP, flaeche, kiste
from neuhaus import F

W = "PutzHell"


def burgk6(h):
    """Burgkstraße 6: eingeschossiger Flachbau mit dunkler Dachbahn, heller Blechkante zur Straße, heller ausgebesserter Fläche und zwei Oberlichtern, Zustand bis 2021. Im Orthophoto von 2025 ist das Haus ohne Dach
    im Umbau, der Zustand danach ist nicht belegt. Belegt: Umriss, Höhe, Dach. ANNAHME: Wandfarbe, Fenster, Türen"""
    T = 2.85
    h.koerper((-2238.0, 569.5), (-2227.0, 567.0), 11.3, T)
    L, D = h.L, h.D

    def bau(h, s):
        fe = lambda xs, u=1.05: [(x, 1.25, u, 2.35, "zwei") for x in xs]                      # noqa: E731
        h.mauer(s, (0, 0), (L, 0), W, T, ())
        h.mauer(s, (L, 0), (L, D), W, T, fe((3.0, 9.2), 0.75), tueren=[(6.2, 1.0, -0.20, 2.0)])
        h.mauer(s, (L, D), (0, D), W, T, fe((2.6, 6.0)))
        h.mauer(s, (0, D), (0, 0), W, T, fe((2.4, 5.6, 8.8), 1.25))
        h.quader(s, "Sockelstein", L - 0.32, L + 0.60, 5.55, 6.85, -0.9, -0.20)                 # Stufe vor der Hoftür
        h.dachflaeche(s, "Eisengrau", -0.25, L + 0.25, 0.02, D + 0.25, T + 0.10)
        for x0, x1, y0, y1, stoff in ((-0.32, -0.25, 0.02, D + 0.32, "Dachhell"), (L + 0.25, L + 0.32, 0.02, D + 0.32, "Eisengrau"), (-0.32, L + 0.32, D + 0.25, D + 0.32, "Eisengrau")):
            h.quader(s, stoff, x0, x1, y0, y1, T - 0.12, T + 0.16)
        h.quader(s, "Eisengrau", -0.25, L + 0.25, 0.02, D + 0.25, T - 0.02, T + 0.04)          # Untersicht des Überstands
        h.dachflaeche(s, "Dachhell", 5.6, 9.6, 4.2, 8.4, T + 0.13)
        if s < 2:
            for x, y in ((5.0, 5.3), (7.2, 1.4)):
                h.quader(s, "Dachhell", x - 0.75, x + 0.75, y - 0.75, y + 0.75, T + 0.09, T + 0.26)
                h.dachflaeche(s, "GlasHaus", x - 0.65, x + 0.65, y - 0.65, y + 0.65, T + 0.29)
    return dict(bau=bau)


def burgk10alt(h):
    """Burgkstraße 10, kleines Haus an der Straße: ein Geschoss unter flachem grauem Walmdach mit zwei hellen Schornsteinen, Windfang zur Straße, Glasdach an der Ostseite. Belegt: Umriss samt Windfang, Höhen, Dach, Schornsteine, Glasdach.
    ANNAHME: Wandfarbe, Fenster, Türen"""
    T, FI = 3.40, 4.10
    h.koerper((-2236.1, 577.9), (-2225.0, 575.4), 8.65, T)
    L, D, ue = h.L, h.D, 0.30
    x0, x1, ym = 3.3, L - 2.4, 4.3

    def bau(h, s):
        n = h.netze[s]
        fe = lambda xs, u=1.35: [(x, 1.25, u, 2.75, "zwei") for x in xs]                      # noqa: E731
        h.mauer(s, (0, 0), (L, 0), W, T, fe((1.9, 5.2, 8.6), 1.2))
        h.mauer(s, (L, 0), (L, D), W, T, fe((6.3,), 1.1), tueren=[(3.2, 1.0, 0.05, 2.25)])
        h.mauer(s, (L, D), (0, D), W, T, ())
        h.mauer(s, (0, D), (0, 0), W, T, fe((2.2, 6.6), 1.60))
        h.quader(s, "Sockelstein", L - 0.32, L + 0.60, 2.55, 3.85, -0.9, 0.05)                  # Stufe vor der Hoftür
        # Windfang an der Straßenseite
        h.mauer(s, (-1.55, 5.35), (-1.55, 3.25), W, 3.12, (), tueren=[(1.05, 1.0, 1.10, 2.95)])
        h.mauer(s, (0, 5.35), (-1.55, 5.35), W, 3.12, ())
        h.mauer(s, (-1.55, 3.25), (0, 3.25), W, 3.12, ())
        h.quader(s, "Dachhell", -1.72, 0.05, 3.08, 5.52, 3.10, 3.22)
        h.quader(s, "Sockelstein", -2.05, -1.23, 3.60, 5.00, 0.3, 1.10)
        E = [(-ue, -ue), (L + ue, -ue), (L + ue, D + 0.05), (-ue, D + 0.05)]
        t = T + 0.08
        for P in ([(*E[0], t), (*E[1], t), (x1, ym, FI), (x0, ym, FI)], [(*E[1], t), (*E[2], t), (x1, ym, FI)], [(*E[2], t), (*E[3], t), (x0, ym, FI), (x1, ym, FI)], [(*E[3], t), (*E[0], t), (x0, ym, FI)]):
            flaeche(n, "Dachhell", [h.q3(*p) for p in P], F, UP)
        h.quader(s, "Attikagrau", -ue + 0.02, L + ue - 0.02, -ue + 0.02, D + 0.03, T - 0.06, T + 0.05)      # Traufkasten
        for x, y in ((2.6, 6.2), (9.7, 7.4)):
            h.quader(s, "Dachhell", x - 0.25, x + 0.25, y - 0.25, y + 0.25, T, FI + 0.95)
        # Glasdach vor der Osttür
        R = h.R["O"]
        flaeche(n, "GlasHaus", [R.p(1.2, 2.62, 0.0), R.p(1.2, 2.45, -1.45), R.p(5.0, 2.45, -1.45), R.p(5.0, 2.62, 0.0)], F, UP)
        if s < 2:
            for x in (1.2, 2.47, 3.73, 5.0):
                kiste(n, "Fensterweiss", R, x - 0.03, x + 0.03, 2.40, 2.47, -1.45, 0.0, F)
            for x in (1.2, 5.0):
                kiste(n, "Fensterweiss", R, x - 0.05, x + 0.05, -0.6, 2.42, -1.45, -1.35, F)
    return dict(bau=bau)


B6 = {"burgk6": (["E1FG"], "408_5654", burgk6), "burgk10alt": (["DHn9", "CZkM"], "408_5654", burgk10alt)}
