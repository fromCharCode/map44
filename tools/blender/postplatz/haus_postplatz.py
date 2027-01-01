"""Haus Postplatz: Wohn- und Geschäftshaus von 2022 an der Südseite des Platzes, gerundete Ecken, heller strukturierter Klinker.

    python haus_postplatz.py

Belege: Grundriss und Höhen aus LoD2 und DOM1 (Wand 22,0, Staffelgeschoss 25,6, Hof 13,2 über Bezugshöhe), Aufteilung nach frei lizenzierten Fotos 2025:
fünf Fensterreihen über zweigeschossigen Ladenfenstern, Achsmaß rund 2,9 m, runde Uhr im obersten Geschoss der Platzseite.
Annahme: Süd- und Westseite wie die belegten Seiten zum Platz und zur Wallstraße, Hofseiten vereinfacht. Keine Ladennamen.
"""
from grund import *  # noqa: F403
from grund import UP, ZIEL, Netz, f, np, schreibe, v

from hof import dach as dachflaeche, hofwaende, links  # noqa: E402
from bau import Rahmen, eck, fenster, leibung, umlauf, wand  # noqa: E402  (Pfad setzt grund.py)

O = np.array([190.0, 3.0])
BODEN, WAND, STAFFEL, HOF = -0.9, 22.0, 25.6, 13.2
RING = np.array([[166.5, -37.01], [207.99, -27.07], [210.07, -26.02], [211.8, -24.45], [212.76, -23.04], [213.43, -21.47], [224.81, 32.4], [171.7, 44.07], [152.91, -3.43], [152.46, -5.44], [152.49, -6.66], [156.71, -30.6],
                 [157.17, -31.9], [157.86, -33.16], [158.74, -34.28], [159.78, -35.25], [160.98, -36.03], [162.28, -36.61], [163.66, -36.97], [165.08, -37.11]]) - O
AUF = np.array([[160.99, 10.9], [157.55, 2.76], [155.34, -7.74], [158.91, -28.04], [162.02, -32.32], [174.18, -30.29], [192.51, -25.9], [195.79, -25.88], [201.11, -23.44], [207.88, -22.24], [210.55, -19.65], [216.08, -5.68],
                [214.73, -5.11], [220.9, 24.1], [220.85, 30.15], [211.83, 32.06], [208.73, 29.82], [200.23, -10.42], [194.52, -13.82], [179.85, -16.4], [175.54, -18.7], [171.64, -17.88], [170.33, -16.07], [168.99, -8.47], [170.72, -0.26],
                [173.92, 3.55], [175.74, 12.19], [178.45, 15.97], [180.13, 23.91], [183.91, 26.63], [185.68, 36.32], [183.1, 38.7], [175.06, 40.4], [172.05, 36.81], [166.49, 22.75], [165.13, 21.77], [163.17, 12.48]]) - O
# Hof aus dem DOM. An der Südseite stößt er dort an die Außenwand, sie bekommt hier 1,1 m Stärke
HOFRING = np.array([[173.92, 3.55], [170.72, -0.26], [168.99, -8.47], [170.33, -16.07], [171.64, -17.88], [175.54, -18.7], [179.86, -16.42], [194.48, -13.85], [200.23, -10.42], [207.92, 25.88], [205.17, 26.31], [206.95, 35.15],
                    [190.9, 38.65], [190.28, 35.14], [187.5, 28.09], [184.2, 28.62], [183.89, 26.64], [180.13, 23.91], [178.45, 15.97], [175.74, 12.19]]) - O
KLINKER, RAHMEN, GLAS = "Hausklinker", "Hausrahmen", "GlasHaus"
ACHSE = 2.9
SOHLEN = [6.0 + 3.18 * k for k in range(5)]
FH = 2.34


def flaechen():
    """Außenseiten als (Anfang, Ende, Art) in der Laufrichtung des Rings, also von außen gesehen rechts nach links"""
    def bogen(i, j, teile):
        p = RING[i:j + 1] if j >= i else np.vstack([RING[i:], RING[:j + 1]])
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        t = np.linspace(0, s[-1], teile + 1)
        return [np.array([np.interp(x, s, p[:, 0]), np.interp(x, s, p[:, 1])]) for x in t]
    r = []
    r.append((RING[0], RING[1], "platz"))
    b = bogen(1, 5, 3)
    r += [(b[i], b[i + 1], "bogen") for i in range(3)]
    r += [(RING[5], RING[6], "wall"), (RING[6], RING[7], "sued"), (RING[7], RING[8], "west")]
    b = bogen(8, 10, 1)
    r += [(b[0], b[1], "bogen")]
    r += [(RING[10], RING[11], "nordwest")]
    b = bogen(11, 0, 4)
    r += [(b[i], b[i + 1], "bogen") for i in range(4)]
    return r


def fassade(n, stufe):
    ring = []
    rng = np.random.default_rng(11)
    for a, b, art in flaechen():
        ring.append(a)
        L = float(np.hypot(*(b - a)))
        R = Rahmen(a, b - a)                                         # von außen gesehen links nach rechts, sonst umdrehen
        if R.a @ v(*np.insert((a + b) / 2, 1, 0)) < 0:
            R = Rahmen(b, a - b)
        zahl = max(1, int(round(L / ACHSE))) if L > 2.2 else 0
        weit = L / zahl if zahl else L
        loch, laden = [], []
        for i in range(zahl):
            m = weit * (i + 0.5)
            for k, y in enumerate(SOHLEN):
                if art == "platz" and k == 4 and i == int(25.0 / weit):
                    continue                                          # hier sitzt die Uhr
                br = 0.75 if weit > 2.4 else 0.62
                loch.append((eck(m - br, m + br, y, y + FH), k, i))
        # Ladenfenster über je zwei Achsen, dazwischen Pfeiler. In den Rundungen eine Achse
        j = 0
        while j < zahl:
            z = 2 if (zahl - j) >= 2 and art != "bogen" else 1
            laden.append((eck(weit * j + 0.62, weit * (j + z) - 0.62, -0.55, 5.05), j))
            j += z
        alle = [x[0] for x in loch] + [x[0] for x in laden]
        wand(n, KLINKER, R, [(0, BODEN), (L, BODEN)], [(0, WAND), (L, WAND)], alle, lambda x, y: f(0.80 if y < 0.5 else 1.0, 0.42 if y < 0.6 else (0.40 if y > 21 else 0.30), 0.0, 1.0))
        for o, k, i in loch:
            if stufe < 2:
                leibung(n, KLINKER, R, o, 0.22, f(0.72, 0.4, 0.0, 0.0))
            fenster(n, R, o, 0.22 if stufe < 2 else 0.10, RAHMEN, GLAS, (0.5,), (), 0.065, 0.05, stufe, float(rng.uniform(0.02, 0.98)), 0, None, ACHSE * 0.62)
            if stufe == 0:                                            # Fensterbank aus Blech
                (x0, _), (x1, _) = o["oben"]
                n.quader(RAHMEN, R.p((x0 + x1) / 2, o["yb"] + 0.01, 0.07), (x1 - x0, 0.03, 0.34), R.u, UP, f(0.9, 0.2), ("-z",))
        for o, i in laden:
            if stufe < 2:
                leibung(n, KLINKER, R, o, 0.35, f(0.62, 0.45, 0.0, 0.0), sohle=False)
            (x0, y1), (x1, _) = o["oben"]
            li = float(rng.uniform(0.3, 0.95))
            # dunkles Band zwischen unterem und oberem Ladengeschoss
            unten, oben = eck(x0, x1, -0.55, 2.75), eck(x0, x1, 3.35, y1)
            t = 0.35 if stufe < 2 else 0.12
            for q in (unten, oben):
                fenster(n, R, q, t, RAHMEN, GLAS, (0.25, 0.5, 0.75) if x1 - x0 > 3 else (0.5,), (), 0.05, 0.05, stufe, li, 1, (x0 + x1) / 2, (x1 - x0) / 2 + 0.4)
            n.vieleck(RAHMEN, [R.p(x0, 2.75, t - 0.03), R.p(x1, 2.75, t - 0.03), R.p(x1, 3.35, t - 0.03), R.p(x0, 3.35, t - 0.03)], f(0.8, 0.2), None, R.a)
        if art == "platz":
            uhr(n, R, weit * (int(25.0 / weit) + 0.5), 19.9, stufe)
    ring = np.array(ring)
    aus = links(ring)
    # Gesimse: feines Band über den Läden, Abdeckblech auf der Attika
    if stufe < 2:
        umlauf(n, KLINKER, aus, [(0.0, 5.42), (0.05, 5.44), (0.05, 5.58), (0.0, 5.60)], f(0.9, 0.35, 0.0, 0.0))
    umlauf(n, RAHMEN, aus, [(0.0, WAND - 0.02), (0.07, WAND), (0.07, WAND + 0.10), (-0.42, WAND + 0.12), (-0.42, WAND - 0.35)], f(1, 0.3))
    dachflaeche(n, "Hausdach", ring, HOFRING, WAND - 0.35, f(0.9, 0.5))
    return n


def uhr(n, R, x, y, stufe):
    """Große Uhr ohne Zifferblattfläche: Ring, zwölf Striche, zwei Zeiger vor dem Klinker"""
    seg = {0: 32, 1: 20, 2: 12}[stufe]
    w = np.linspace(0, 2 * np.pi, seg + 1)
    r = 1.12
    for a, b in zip(w[:-1], w[1:]):
        for r0, r1 in ((r, r + 0.10),):
            n.vieleck(RAHMEN, [R.p(x + np.cos(q) * s, y + np.sin(q) * s, -0.09) for q, s in ((a, r0), (a, r1), (b, r1), (b, r0))], f(1, 0.2), None, R.a)
            if stufe == 0:
                n.vieleck(RAHMEN, [R.p(x + np.cos(q) * r1, y + np.sin(q) * r1, t) for q, t in ((a, 0.0), (b, 0.0), (b, -0.09), (a, -0.09))], f(0.8, 0.2))
    if stufe == 2:
        return
    def strich(w_, r0, r1, br):
        d, q = np.array([np.sin(w_), np.cos(w_)]), np.array([np.cos(w_), -np.sin(w_)])
        n.vieleck(RAHMEN, [R.p(*(np.array([x, y]) + d * s + q * c), -0.09) for s, c in ((r0, -br), (r0, br), (r1, br), (r1, -br))][::1], f(1, 0.2), None, R.a)
    for i in range(12):
        strich(i * np.pi / 6, 0.78, 0.98, 0.055 if i % 3 == 0 else 0.03)
    strich(np.radians(80), -0.1, 0.58, 0.05)
    strich(np.radians(150), -0.14, 0.86, 0.035)


def aufbau(n, stufe):
    """Staffelgeschoss: dunkle Metallfassade mit raumhohen Fenstern, darüber flaches Dach mit Hof"""
    p = links(AUF)
    rng = np.random.default_rng(5)
    for a, b in zip(p, np.roll(p, -1, axis=0)):
        L = float(np.hypot(*(b - a)))
        R = Rahmen(b, a - b)
        d = (b - a) / L
        if R.a @ v(-d[1], 0, d[0]) < 0:
            R = Rahmen(a, b - a)
        n.vieleck("Hausmetall", [R.p(0, WAND - 0.4), R.p(L, WAND - 0.4), R.p(L, STAFFEL), R.p(0, STAFFEL)], f(0.85, 0.35), [(0, 0), (L, 0), (L, 4), (0, 4)], R.a)
        z = int(L / 2.9)
        for i in range(z):
            m = L * (i + 0.5) / z
            fenster(n, R, eck(m - 0.95, m + 0.95, WAND + 0.15, WAND + 2.55), -0.02, RAHMEN, GLAS, (0.5,), (), 0.05, 0.04, max(stufe, 1), float(rng.uniform(0, 1)), 0, None, 1.8)
    umlauf(n, RAHMEN, p, [(0.0, STAFFEL - 0.05), (0.35, STAFFEL - 0.02), (0.35, STAFFEL + 0.16), (-0.3, STAFFEL + 0.18)], f(1, 0.3))
    dachflaeche(n, "Hausdach", p, None, STAFFEL + 0.12, f(1, 0.4))
    hofwaende(n, "Dachputz", HOFRING, BODEN, WAND - 0.35, 1.4, 1.9, 3.35, 6, stufe, rng, RAHMEN, GLAS)


def haus(stufe):
    n = Netz()
    fassade(n, stufe)
    aufbau(n, stufe)
    return n


def kollision():
    n = Netz()
    p = links(RING)
    for a, b in zip(p, np.roll(p, -1, axis=0)):
        n.vieleck("K", [v(a[0], BODEN, a[1]), v(b[0], BODEN, b[1]), v(b[0], WAND, b[1]), v(a[0], WAND, a[1])])
    n.vieleck("K", [v(q[0], WAND, q[1]) for q in p], f(), None, UP)
    return n


if __name__ == "__main__":
    schreibe(str(ZIEL / "haus_postplatz.glb"), {"hauspostplatz_nah": haus(0), "hauspostplatz_mittel": haus(1), "hauspostplatz_fern": haus(2), "hauspostplatz_kollision": kollision()})
