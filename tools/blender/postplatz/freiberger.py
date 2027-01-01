"""Freiberger Straße zwischen Postplatz und Postmeilensäule: Arkadenhaus auf der Südseite, Zwinger-Forum auf der Nordseite.

    python freiberger.py

Belege: Grundrisse und Höhen aus DOM1 und LoD2. Arkadenhaus nach frei lizenzierten Fotos 2021 (Betonpfeiler, zurückliegende Glasfront mit bronzefarbenen
Rahmen, darüber helles Raster aus großen Fenstern, oben schlanke Pfeiler), Zwinger-Forum nach Fotos 2013 und 2021 (dunklerer Sockel über zwei Geschosse
mit hohen Öffnungen, darüber helle Lochfassade). Annahme: Achsmaße und Geschosszahl des Arkadenhauses (auf den Fotos zum Teil hinter dem Gerüst),
Hofseiten beider Häuser.
"""
from grund import *  # noqa: F403
from grund import UP, ZIEL, Netz, f, np, schreibe, v

from hof import dach as dachflaeche, links  # noqa: E402
from bau import Rahmen, eck, fenster, leibung, umlauf, wand  # noqa: E402
from haeuser import gelaender, seiten  # noqa: E402

BRONZE, DUNKEL, GLAS = "Bronzerahmen", "Hausrahmen", "GlasHaus"

A_O = np.array([30.0, -20.0])
ARK = np.array([[-18.2, -36.4], [73.3, -41.9], [79.3, -16.2], [85.0, -3.8], [31.2, 25.6], [27.6, 9.2], [68.9, -10.5], [66.0, -20.0], [64.5, -27.0], [7.3, -24.1],
                [-11.4, -19.9], [-14.1, -28.9], [-17.5, -28.0]]) - A_O
# niedriger Hofbau mit Dachgarten
PODEST = np.array([[-11.4, -20.0], [7.3, -24.1], [64.5, -27.0], [66.0, -20.0], [-8.7, -10.0]]) - A_O
A_OBEN, A_SOCKEL, A_UNTEN, A_TIEF = 28.77, 5.35, -0.8, 2.7


def strassenseite(R, L):
    """Nord-, Ost- und Südostseite des Arkadenhauses liegen an der Straße, der Rest am Hof oder am Nachbarn"""
    return L > 12 and (R.a[2] < -0.6 or R.a[0] > 0.6 or (R.a[0] > 0.3 and R.a[2] > 0.3))


def arkadenhaus(stufe):
    n = Netz()
    rng = np.random.default_rng(31)
    for R, L in seiten(ARK):
        if not strassenseite(R, L):
            if L > 3 and not (R.a[0] < -0.6 and L < 12):
                z = int(L / 3.3)
                n.vieleck("Dachputz", [R.p(0, A_UNTEN), R.p(L, A_UNTEN), R.p(L, A_OBEN), R.p(0, A_OBEN)], f(0.85, 0.35), None, R.a)
                for i in range(z):
                    for k in range(7):
                        m, y = L * (i + 0.5) / z, 5.95 + 3.25 * k
                        fenster(n, R, eck(m - 0.9, m + 0.9, y, y + 2.2), -0.03, BRONZE, GLAS, (0.5,), (), 0.05, 0.04, max(stufe, 1), float(rng.uniform(0.02, 0.98)), 0, None, 1.8)
            continue
        ark = R.a[2] < -0.6                                              # nur zur Freiberger Straße hin ein offener Gang
        z = int(round(L / 3.3))
        z -= z % 2
        w = L / z
        loch = []
        for i in range(z):
            m = w * (i + 0.5)
            for k in range(7):
                b = 1.30 if k == 6 else 1.18
                loch.append(eck(m - b, m + b, 5.80 + 3.25 * k, 5.80 + 3.25 * k + (2.62 if k == 6 else 2.48)))
        wand(n, "Rasterstein", R, [(0, A_SOCKEL), (L, A_SOCKEL)], [(0, A_OBEN), (L, A_OBEN)], loch, f(1, 0.3, 0, 1.0))
        for o in loch:
            (x0, _), (x1, _) = o["oben"]
            if stufe < 2:
                leibung(n, "Rasterstein", R, o, 0.32, f(0.7, 0.35))
            fenster(n, R, o, 0.32 if stufe < 2 else 0.1, BRONZE, GLAS, (0.33, 0.67), (), 0.06, 0.055, stufe, float(rng.uniform(0.02, 0.98)), 0, None, 2.0)
            if o["yb"] > 6:
                gelaender(n, R, x0, x1, o["yb"], stufe)
        # Erdgeschoss: Pfeiler in jeder zweiten Achse, dahinter die Glasfront
        t = A_TIEF if ark else 0.55
        for i in range(0, z + 1, 2):
            x = min(max(w * i, 0.45), L - 0.45)
            n.quader("Sichtbeton", R.p(x, (A_UNTEN + A_SOCKEL) / 2, 0.45), (0.9, A_SOCKEL - A_UNTEN, 0.9), R.u, UP, f(0.95, 0.35), ("+y", "-y"))
        n.vieleck("Rasterstein", [R.p(0, A_SOCKEL, t), R.p(L, A_SOCKEL, t), R.p(L, A_SOCKEL, 0), R.p(0, A_SOCKEL, 0)], f(0.55, 0.3), None, v(0, -1, 0))
        n.vieleck(BRONZE, [R.p(0, A_UNTEN, t), R.p(L, A_UNTEN, t), R.p(L, A_SOCKEL, t), R.p(0, A_SOCKEL, t)], f(0.6, 0.3), None, R.a)
        schaufenster(n, R, [eck(w * i + 0.10, w * (i + 1) - 0.10, -0.25, A_SOCKEL - 0.2) for i in range(z)], t - 0.05, BRONZE, GLAS, (0.5,), 0.06, 0.05, stufe, rng)
        if stufe < 2 and ark:                                            # flache Leuchten in der Decke des Gangs
            for i in range(1, z, 2):
                n.quader("Dachlicht", R.p(w * i, A_SOCKEL - 0.02, t / 2), (0.9, 0.05, 0.12), R.u, UP, (1, 0.2, 0, 1), ("+y",))
    p = links(ARK)
    umlauf(n, "Rasterstein", p, [(0.0, A_OBEN - 0.45), (0.12, A_OBEN - 0.42), (0.12, A_OBEN), (-0.4, A_OBEN), (-0.4, A_OBEN - 0.5)], lambda s: f(1, 0.3))
    dachflaeche(n, "Hausdach", ARK, None, A_OBEN - 0.45, f(1, 0.4))
    # Hofbau
    for R, L in seiten(PODEST):
        n.vieleck("Dachputz", [R.p(0, A_UNTEN), R.p(L, A_UNTEN), R.p(L, 9.4), R.p(0, 9.4)], f(0.8, 0.35), None, R.a)
    dachflaeche(n, "Hausdach", PODEST, None, 9.35, f(0.9, 0.4))
    return n


F_O = np.array([74.0, -74.0])
FOR = np.array([[134.5, -72.8], [14.3, -61.6], [13.9, -69.5], [14.0, -76.6], [62.6, -81.2], [133.1, -87.5]]) - F_O
F_OBEN, F_SOCKEL, F_UNTEN = 23.12, 5.75, -1.03


def forum(stufe):
    n = Netz()
    rng = np.random.default_rng(17)
    for R, L in seiten(FOR):
        if L < 5:
            z = 2
        elif L < 9:
            z = 3
        else:
            z = int(round(L / 2.42))
        w = L / z
        loch, hoch = [], []
        for i in range(z):
            m = w * (i + 0.5) + (0.13 if i % 2 == 0 else -0.13)          # Fenster rücken paarweise zusammen
            for k in range(5):
                loch.append(eck(m - 0.68, m + 0.68, 6.75 + 3.33 * k, 6.75 + 3.33 * k + 1.92))
        wand(n, "Forumstein", R, [(0, F_SOCKEL), (L, F_SOCKEL)], [(0, F_OBEN), (L, F_OBEN)], loch, f(1, 0.3, 0, 1.0))
        for o in loch:
            if stufe < 2:
                leibung(n, "Forumstein", R, o, 0.24, f(0.7, 0.4))
            fenster(n, R, o, 0.24 if stufe < 2 else 0.08, DUNKEL, GLAS, (0.33,), (), 0.05, 0.045, stufe, float(rng.uniform(0.02, 0.98)), 0, None, 2.2)
        zs = max(1, int(round(L / 4.84)))
        ws = L / zs
        for i in range(zs):
            hoch.append(eck(ws * i + 0.62, ws * (i + 1) - 0.62, -0.35, 4.95))
        wand(n, "Forumsockel", R, [(0, F_UNTEN), (L, F_UNTEN)], [(0, F_SOCKEL), (L, F_SOCKEL)], hoch, lambda x, y: f(0.8 if y < 0 else 1.0, 0.45 if y < 0.5 else 0.3, 0, 1.0))
        for o in hoch:
            if stufe < 2:
                leibung(n, "Forumsockel", R, o, 0.70, f(0.65, 0.35))
        schaufenster(n, R, hoch, 0.70 if stufe < 2 else 0.2, DUNKEL, GLAS, (0.33, 0.67), 0.06, 0.05, stufe, rng)
    p = links(FOR)
    if stufe < 2:
        umlauf(n, "Forumstein", p, [(0.0, F_SOCKEL - 0.02), (0.06, F_SOCKEL), (0.06, F_SOCKEL + 0.22), (0.0, F_SOCKEL + 0.24)], lambda s: f(0.95, 0.3))
    umlauf(n, "Forumstein", p, [(0.0, F_OBEN - 0.30), (0.10, F_OBEN - 0.28), (0.10, F_OBEN), (-0.4, F_OBEN), (-0.4, F_OBEN - 0.5)], lambda s: f(1, 0.3))
    dachflaeche(n, "Hausdach", FOR, None, F_OBEN - 0.45, f(1, 0.4))
    for m, g in (((-40, 4.5), (9, 4)), ((2, 0.5), (14, 5)), ((38, -5), (8, 4))):       # Technik auf dem Dach
        n.quader("Hausmetall", v(m[0], F_OBEN + 0.7, m[1]), (g[0], 2.4, g[1]), v(0.9957, 0, -0.0925), UP, f(1, 0.3), ("-y",))
    return n


def koerper(ring, y0, y1, n=None):
    n = n or Netz()
    p = links(ring)
    for a, b in zip(p, np.roll(p, -1, axis=0)):
        n.vieleck("K", [v(a[0], y0, a[1]), v(b[0], y0, b[1]), v(b[0], y1, b[1]), v(a[0], y1, a[1])])
    dachflaeche(n, "K", p, None, y1, f())
    return n


def koll_arkade():
    n = koerper(ARK, 5.2, A_OBEN)
    k = ARK.copy()                                                       # unten springt nur die Nordseite zurück
    d = (k[1] - k[0]) / np.hypot(*(k[1] - k[0]))
    q = np.array([-d[1], d[0]]) * A_TIEF
    k[0], k[1] = k[0] + q, k[1] + q
    koerper(k, A_UNTEN, 5.2, n)
    koerper(PODEST, A_UNTEN, 9.4, n)
    for R, L in seiten(ARK):
        if strassenseite(R, L) and R.a[2] < -0.6:
            z = int(round(L / 3.3))
            z -= z % 2
            for i in range(0, z + 1, 2):
                x = min(max(L / z * i, 0.45), L - 0.45)
                n.quader("K", R.p(x, 2.2, 0.45), (0.9, 6.0, 0.9), R.u, UP)
    return n


if __name__ == "__main__":
    schreibe(str(ZIEL / "arkadenhaus.glb"), {"arkadenhaus_nah": arkadenhaus(0), "arkadenhaus_mittel": arkadenhaus(1), "arkadenhaus_fern": arkadenhaus(2), "arkadenhaus_kollision": koll_arkade()})
    schreibe(str(ZIEL / "forum.glb"), {"forum_nah": forum(0), "forum_mittel": forum(1), "forum_fern": forum(2), "forum_kollision": koerper(FOR, F_UNTEN, F_OBEN)})
