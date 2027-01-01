"""Häuser an der Ecke Freiberger Straße und Hertha-Lindner-Straße: Annenhöfe (Nordseite) und Kopfbau mit Arkade hinter der Postmeilensäule.

    python haeuser.py

Belege: Grundrisse und Höhen aus LoD2 und DOM1, Fassaden nach frei lizenzierten Fotos 2024 (Annenhöfe: Betonsockel mit Bögen und roten Laibungen, vier
Klinkergeschosse mit bodentiefen Fenstern und Stabgeländern, weißes Dachgeschoss, geneigter Blechrand; Kopfbau: Travertin im wilden Verband, Rundstützen,
Glaserker). Annahme: Hofseiten der Annenhöfe wie die Straßenseiten, Fensterteilung der Nordseite des Kopfbaus aus dem Luftbild.
"""
from grund import *  # noqa: F403
from grund import UP, ZIEL, Netz, dreh, f, np, schreibe, v

from hof import dach as dachflaeche, hofwaende, links, versatz  # noqa: E402
from bau import Rahmen, bogen, eck, fenster, leibung, umlauf, wand  # noqa: E402  (Pfad setzt grund.py)

RAHMEN, GLAS = "Hausrahmen", "GlasHaus"


def drin(p, ring):
    x, z = p
    r = False
    for (x0, z0), (x1, z1) in zip(ring, np.roll(ring, -1, axis=0)):
        if (z0 > z) != (z1 > z) and x < (x1 - x0) * (z - z0) / (z1 - z0) + x0:
            r = not r
    return r


def seiten(ring):
    """Seiten eines Grundrisses als Rahmen, von außen gesehen links nach rechts, samt Länge"""
    r = []
    for a, b in zip(ring, np.roll(ring, -1, axis=0)):
        L = float(np.hypot(*(b - a)))
        if L < 0.05:
            continue
        R = Rahmen(a, b - a)
        m = (a + b) / 2 + np.array([R.a[0], R.a[2]]) * 0.05
        r.append((Rahmen(b, a - b) if drin(m, ring) else R, L))
    return r


def gelaender(n, R, x0, x1, y, stufe):
    """Stabgeländer vor bodentiefen Fenstern"""
    if stufe == 0:
        for h in (0.06, 0.92):
            n.quader(RAHMEN, R.p((x0 + x1) / 2, y + h, -0.02), (x1 - x0, 0.035, 0.03), R.u, UP, f(1, 0.2))
        for x in np.linspace(x0 + 0.06, x1 - 0.06, 10):
            n.vieleck(RAHMEN, [R.p(x - 0.008, y + 0.06, -0.025), R.p(x + 0.008, y + 0.06, -0.025), R.p(x + 0.008, y + 0.92, -0.025), R.p(x - 0.008, y + 0.92, -0.025)], f(1, 0.2), None, R.a)
    elif stufe == 1:
        n.vieleck(RAHMEN, [R.p(x0, y + 0.88, -0.02), R.p(x1, y + 0.88, -0.02), R.p(x1, y + 0.95, -0.02), R.p(x0, y + 0.95, -0.02)], f(1, 0.2), None, R.a)


A_O = np.array([-34.0, -108.0])
ANNEN = np.array([[-52.2, -84.0], [-68.5, -82.1], [-74.0, -140.4], [-74.1, -157.2], [-73.2, -160.7], [-68.2, -163.2], [-63.8, -162.9], [1.8, -130.6], [16.2, -122.9], [10.5, -103.7], [7.0, -87.5], [5.9, -78.0], [6.4, -58.0], [-41.7, -52.9], [-45.1, -81.3],
                  [-45.3, -83.0]]) - A_O


HOF = np.array([[-11.3, -73.9], [-10.2, -88.2], [-7.5, -104.2], [-3.1, -116.6], [-56.3, -140.6], [-53.2, -98.6], [-46.2, -99.6], [-28.6, -100.5], [-25.9, -72.3]]) - A_O


def annenhoefe(stufe):
    n = Netz()
    rng = np.random.default_rng(21)
    unten, kante, weiss, dach = -2.1, 4.75, 17.35, 20.75
    for R, L in seiten(ANNEN):
        z = int(round(L / 2.9)) if L > 2.6 else 0
        z -= z % 2 if z > 2 else 0
        w = L / z if z else L
        boegen, reihen, oben = [], [], []
        for j in range(0, z, 2):
            m = w * (j + 1)
            if w * 2 > 4.4 and z >= 2:
                boegen.append(bogen(m, 3.4, 2.05, -0.75, None, 12 if stufe == 0 else (8 if stufe == 1 else 4)))
        for i in range(z):
            m = w * (i + 0.5)
            for k in range(4):
                reihen.append(eck(m - 0.62, m + 0.62, 5.05 + 3.07 * k, 5.05 + 3.07 * k + 2.30))
            oben.append(eck(m - 0.62, m + 0.62, 17.70, 19.95))
        g = 0.24 if stufe < 2 else 0.10
        wand(n, "Sichtbeton", R, [(0, unten), (L, unten)], [(0, kante), (L, kante)], boegen, lambda x, y: f(0.8 if y < 0 else 1.0, 0.45 if y < 0.5 else 0.3))
        wand(n, "Klinkerrotbraun", R, [(0, kante), (L, kante)], [(0, weiss), (L, weiss)], reihen, f(1, 0.3, 0, 1.0))
        wand(n, "Dachputz", R, [(0, weiss), (L, weiss)], [(0, dach), (L, dach)], oben, f(1, 0.3))
        for o in boegen:
            if stufe < 2:
                leibung(n, "Bogenrot", R, o, 0.75, f(0.7, 0.3), sohle=False)
        schaufenster(n, R, boegen, 0.75 if stufe < 2 else 0.2, RAHMEN, GLAS, (0.33, 0.67), 0.05, 0.05, stufe, rng, 2.75)
        for o, mat in [(o, "Klinkerrotbraun") for o in reihen] + [(o, "Dachputz") for o in oben]:
            (x0, _), (x1, _) = o["oben"]
            if stufe < 2:
                leibung(n, mat, R, o, g, f(0.7, 0.4))
                n.quader("Sichtbeton", R.p((x0 + x1) / 2, o["yb"] - 0.07, 0.02), (x1 - x0 + 0.24, 0.15, 0.20), R.u, UP, f(1, 0.3), ("-z",))
            fenster(n, R, o, g, RAHMEN, GLAS, (0.5,), (), 0.055, 0.05, stufe, float(rng.uniform(0.02, 0.98)), 0, None, 1.8)
            gelaender(n, R, x0, x1, o["yb"], stufe)
        if stufe == 0:                                                 # flache Lisenen zwischen den Klinkerachsen
            for i in range(0, z + 1, 2):
                x = min(max(w * i, 0.22), L - 0.22)
                n.quader("Klinkerrotbraun", R.p(x, (kante + weiss) / 2, -0.02), (0.44, weiss - kante, 0.08), R.u, UP, f(1, 0.3, 0, 1.0), ("-z", "+y", "-y"))
    p = links(ANNEN)
    umlauf(n, "Hausmetall", p, [(0.0, dach - 0.02), (0.16, dach), (0.16, dach + 0.14), (0.02, dach + 0.20), (-2.0, 23.2), (-2.6, 23.2)], lambda s: f(1, 0.3))
    dachflaeche(n, "Hausdach", versatz(p, -2.5), HOF, 23.1, f(1, 0.4))
    hofwaende(n, "Dachputz", HOF, unten, 23.1, 1.6, 2.1, 3.1, 7, stufe, rng, RAHMEN, GLAS)
    return n


K_O = np.array([-36.0, -29.0])
NORD = np.array([[-52.6, -33.3], [-18.2, -36.4], [-17.8, -31.0], [-52.0, -28.0]]) - K_O
WEST = np.array([[-51.9, -18.7], [-55.6, -27.7], [-52.0, -28.0], [-17.8, -31.0], [-17.5, -28.0]]) - K_O


def kopfbau(stufe):
    """Riegel an der Freiberger Straße auf Rundstützen, daneben der Glaserker zur Hertha-Lindner-Straße"""
    n = Netz()
    rng = np.random.default_rng(8)
    y0, y1 = 4.55, 25.66
    for R, L in seiten(NORD):
        lang = L > 20
        frei = lang and (R.a[2] < -0.5)
        loch = []
        if frei:
            z = 12
            w = L / z
            for i in range(z):
                for k in range(6):
                    m = w * (i + 0.5)
                    loch.append(eck(m - 1.05, m + 1.05, 5.45 + 3.38 * k, 5.45 + 3.38 * k + 1.95))
        wand(n, "Travertin", R, [(0, y0), (L, y0)], [(0, y1), (L, y1)], loch, f(1, 0.3, 0, 1.0))
        for o in loch:
            if stufe < 2:
                leibung(n, "Travertin", R, o, 0.20, f(0.7, 0.4))
            fenster(n, R, o, 0.20 if stufe < 2 else 0.08, "Fensteralu", GLAS, (0.33, 0.67), (), 0.06, 0.05, stufe, float(rng.uniform(0.02, 0.98)), 0, None, 2.2)
        n.vieleck("Hausmetall", [R.p(0, y0 - 0.28, -0.05), R.p(L, y0 - 0.28, -0.05), R.p(L, y0, -0.05), R.p(0, y0, -0.05)], f(0.9, 0.3), None, R.a)
    n.vieleck("Sichtbeton", [v(q[0], y0 - 0.2, q[1]) for q in links(NORD)[::-1]], f(0.55, 0.3), [(q[0], q[1]) for q in links(NORD)[::-1]], v(0, -1, 0))
    dachflaeche(n, "Hausdach", NORD, None, y1 - 0.1, f(1, 0.4))
    umlauf(n, "Hausmetall", links(NORD), [(0.0, y1 - 0.05), (0.05, y1), (0.05, y1 + 0.08), (-0.35, y1 + 0.08), (-0.35, y1 - 0.12)], f(1, 0.3))
    # Rundstützen entlang der Bordseite
    a, b = NORD[0], NORD[1]
    d = (b - a) / np.hypot(*(b - a))
    q = np.array([-d[1], d[0]])
    for i in range(7):
        m = a + d * (0.75 + i * (np.hypot(*(b - a)) - 1.5) / 6) + q * 0.75
        dreh(n, "Sichtbeton", m, [(0.34, -1.0), (0.34, y0 - 0.2)], {0: 20, 1: 10, 2: 6}[stufe], f(0.9, 0.35))
    # zurückliegende Ladenfront aus dunklem Glas unter dem Riegel
    R = Rahmen(NORD[2], NORD[3] - NORD[2]) if Rahmen(NORD[2], NORD[3] - NORD[2]).a[2] < 0 else Rahmen(NORD[3], NORD[2] - NORD[3])
    L = float(np.hypot(*(NORD[2] - NORD[3])))
    schaufenster(n, R, [eck(L * i / 12 + 0.04, L * (i + 1) / 12 - 0.04, -0.75, y0 - 0.25) for i in range(12)], -0.05, RAHMEN, GLAS, (0.5,), 0.04, 0.04, stufe, rng)
    n.vieleck(RAHMEN, [R.p(0, -1.0), R.p(L, -1.0), R.p(L, y0), R.p(0, y0)], f(0.6, 0.3), None, R.a)
    # Erker: Glasfront mit Geschossbändern
    for R, L in seiten(WEST):
        if R.a[0] > -0.5 and not (L < 5 and R.a[2] < -0.5):              # nur West und das freie Stück der Nordseite, der Rest stößt an Nachbarn
            continue
        z = max(2, int(round(L / 1.6)))
        n.vieleck(RAHMEN, [R.p(0, -1.0), R.p(L, -1.0), R.p(L, y1), R.p(0, y1)], f(0.8, 0.3), None, R.a)
        for k in range(7):
            ya, yb = (-0.75, 4.15) if k == 0 else (4.75 + 3.45 * (k - 1), 4.75 + 3.45 * (k - 1) + 3.0)
            li = float(rng.uniform(0.1, 0.9))
            felder = [eck(L * i / z + 0.03, L * (i + 1) / z - 0.03, ya, yb) for i in range(z)]
            if k == 0:
                schaufenster(n, R, felder, -0.06, "Fensteralu", GLAS, (), 0.035, 0.04, stufe, rng)
                continue
            for o in felder:
                fenster(n, R, o, -0.06, "Fensteralu", GLAS, (), (ya + 0.95,), 0.035, 0.04, stufe, li, 0, L / 2, L / 2)
    dachflaeche(n, "Hausdach", WEST, None, y1 - 0.1, f(1, 0.4))
    umlauf(n, "Hausmetall", links(WEST), [(0.0, y1 - 0.1), (0.08, y1 - 0.05), (0.08, y1 + 0.06), (-0.3, y1 + 0.06)], f(1, 0.3))
    return n


def koll(ring, y0, y1, stuetzen=()):
    n = Netz()
    ring = links(ring)
    for a, b in zip(ring, np.roll(ring, -1, axis=0)):
        n.vieleck("K", [v(a[0], y0, a[1]), v(b[0], y0, b[1]), v(b[0], y1, b[1]), v(a[0], y1, a[1])])
    n.vieleck("K", [v(q[0], y1, q[1]) for q in ring], f(), None, UP)
    return n


def koll_kopf():
    n = koll(NORD, 4.35, 25.66)
    n.fuege(koll(WEST, -1.0, 25.66))
    a, b = NORD[0], NORD[1]
    d = (b - a) / np.hypot(*(b - a))
    q = np.array([-d[1], d[0]])
    for i in range(7):
        m = a + d * (0.75 + i * (np.hypot(*(b - a)) - 1.5) / 6) + q * 0.75
        n.quader("K", v(m[0], 1.8, m[1]), (0.6, 5.4, 0.6))
    return n


if __name__ == "__main__":
    schreibe(str(ZIEL / "annenhoefe.glb"), {"annenhoefe_nah": annenhoefe(0), "annenhoefe_mittel": annenhoefe(1), "annenhoefe_fern": annenhoefe(2), "annenhoefe_kollision": koll(ANNEN, -2.1, 23.0)})
    schreibe(str(ZIEL / "kopfbau.glb"), {"kopfbau_nah": kopfbau(0), "kopfbau_mittel": kopfbau(1), "kopfbau_fern": kopfbau(2), "kopfbau_kollision": koll_kopf()})
