"""Haltestellenanlage Postplatz: zwei Pylone, abgehängtes Glasdach, Rahmen und Glasdächer an Wallstraße und Wilsdruffer Straße.

    python daecher.py

Belege: Umriss, Trägerlagen und Höhen aus DOM1 und Orthophoto (um die Kippung des Luftbilds berichtigt), Aufbau nach frei lizenzierten Fotos 2008 bis 2025.
Das Glasdach ist spiegelgleich zur Achse der beiden Pylone, die genau unter 45 Grad verläuft. Deshalb wird nur die Hälfte an der Wilsdruffer Straße
beschrieben und die andere gespiegelt. Nullpunkt: Pylon 2, Höhen wie in der Karte (Platz bei -0,6).
Annahme: Querschnitte der Stäbe (aus Fotos geschätzt), Ausstattung der Bahnsteige.
"""
from grund import *  # noqa: F403
from grund import UP, ZIEL, Netz, band, dreh, eins, f, np, schreibe, v

O = np.array([229.5, -36.7])                 # Pylon 2
BODEN = -0.62
P1 = np.array([211.9, -54.6]) - O
S45 = np.sqrt(0.5)

# Umriss der Dachhälfte an der Wilsdruffer Straße, Lage zu Pylon 2, Höhe
N_, E1, E2, INNEN, M0 = (14.7, -7.9, 8.6), (41.0, -2.0, 8.6), (33.6, 2.0, 8.9), (13.35, 13.45, 7.6), (3.4, 3.4, 8.8)
FELDER, SPROSSEN = 9, 14


def mische(a, b, t):
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def dachpunkt(t, w):
    """t: 0 Platzkante bis 1 Ende des Flügels, w: 0 Außenkante bis 1 Achse oder Innenkante"""
    a = mische(N_, E1, t)
    b = mische(M0, INNEN, t / 0.62) if t < 0.62 else mische(INNEN, E2, (t - 0.62) / 0.38)
    wr = 0.434 + 0.066 * t
    p = mische(a, b, w)
    first = 9.5 + 0.6 * min(t / 0.2, 1.0)
    y = a[2] + (first - a[2]) * w / wr if w < wr else first + (b[2] - first) * (w - wr) / (1 - wr)
    return np.array([p[0], y, p[1]])


def spiegel(p):
    return np.array([p[2], p[1], p[0]])


STAHL, STAHLH, GLAS = "Dachstahl", "Dachstahl", "Dachglas"


def kasten(n, a, b, br, ho, stufe, mat=STAHL, hoch=UP, ohne=(), farbe=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    if L < 1e-3:
        return
    u = eins(b - a)
    h = eins(np.asarray(hoch, float) - u * (np.asarray(hoch, float) @ u))
    n.quader(mat, (a + b) / 2, (L, ho, br), u, h, farbe or f(0.9, 0.3, 0.25), ohne)


def seil(n, a, b, r, stufe):
    n.rohr("Dachseil", [a, b], r, {0: 6, 1: 4, 2: 3}[stufe], enden=False, farbe=f(1, 0.2, 0.1))


def glas(n, a, b, c, d, matt=0.0):
    """Glastafel, von oben und unten sichtbar (Werkstoff ohne Rückseitenausblendung)"""
    p = [np.asarray(x, float) for x in (a, b, c, d)]
    m = np.cross(p[1] - p[0], p[2] - p[0])
    if m[1] < 0:
        p = p[::-1]
    k = np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[3] - p[0])
    n.vieleck(GLAS, p, (1, matt, 0.5, 1), [(0, 0), (k[0], 0), (k[0], k[1]), (0, k[1])])


def glasdach(stufe):
    n = Netz()
    for sp in (lambda p: p, spiegel):
        T = np.arange(FELDER + 1) / FELDER
        W = np.arange(SPROSSEN + 1) / SPROSSEN
        G = [[sp(dachpunkt(t, w)) for w in W] for t in T]
        F = [[sp(dachpunkt(t, w)) for w in (0.0, 0.434 + 0.066 * t, 1.0)] for t in T]
        # Glas liegt auf den Sprossen, je Hauptfeld eine Tafelreihe. Fern genügen zwei geneigte Flächen je Feld
        if stufe == 0:
            for i in range(FELDER):
                for j in range(SPROSSEN):
                    q = [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]]
                    m = sum(q) / 4
                    glas(n, *[m + (x - m) * 0.992 + UP * 0.09 for x in q])
        else:
            for i in range(FELDER):
                for j in range(2):
                    glas(n, *[x + UP * 0.09 for x in (F[i][j], F[i + 1][j], F[i + 1][j + 1], F[i][j + 1])])
        # Sprossen längs des Flügels
        for j in range(0, SPROSSEN + 1, 1 if stufe < 2 else 7):
            for i in range(FELDER):
                a, b = G[i][j], G[i + 1][j]
                if stufe == 2 and j in (0, SPROSSEN):
                    continue
                kasten(n, a + UP * 0.03, b + UP * 0.03, 0.06, 0.10, stufe, ohne=("+x", "-x") + (("+y",) if stufe else ()))
        # Hauptträger quer: vorn und hinten bis zum Knick, darunter hängen die Stiele zu den Langträgern
        for i in range(FELDER + 1):
            for a, b in ((F[i][0], F[i][1]), (F[i][1], F[i][2])):
                kasten(n, a - UP * 0.20, b - UP * 0.20, 0.16, 0.34, stufe, ohne=() if stufe == 0 else ("+x", "-x"))
        # Rand und First
        for j in range(3):
            for i in range(FELDER):
                if j == 2 and i / FELDER < 0.6:
                    continue
                kasten(n, F[i][j] - UP * 0.16, F[i + 1][j] - UP * 0.16, 0.20, 0.42, stufe, ohne=("+x", "-x"))
        # Untergurte: zweite Lage aus flacheren Trägern, die von Stielen gehalten wird
        if stufe < 2:
            for w in (0.22, 0.74):
                K = [sp(dachpunkt(t, w)) for t in T]
                for i in range(FELDER):
                    kasten(n, K[i] - UP * 1.25, K[i + 1] - UP * 1.25, 0.14, 0.26, stufe, ohne=("+x", "-x"))
                for i in range(FELDER + 1):
                    kasten(n, K[i] - UP * 1.2, K[i] - UP * 0.36, 0.09, 0.09, stufe, hoch=(1, 0, 0), ohne=("+x", "-x"))
                    if stufe == 0 and i % 2 == 0 and i < FELDER:
                        kasten(n, K[i] - UP * 1.2, K[i + 1] - UP * 0.36, 0.06, 0.06, stufe, ohne=("+x", "-x"))
        # Seile vom Pylon 2 zu drei Hauptträgern
        kopf = v(0, 14.0, 0)
        for k, (t, w) in enumerate(((1 / 9, 0.30), (2 / 9, 0.44), (4 / 9, 0.45), (5 / 9, 0.70), (3 / 9, 0.80))):
            z = sp(dachpunkt(t, w))
            seil(n, kopf + UP * (0.35 * (k % 3) - 0.3), z + UP * 0.12, 0.028, stufe)
            if stufe == 0:
                n.quader(STAHL, z + UP * 0.10, (0.24, 0.30, 0.05), eins(v(z[0], 0, z[2])), UP, f())
        # Stiele vom Langträger des Flügels zum Dach
        for t in (0.12, 0.42, 0.72, 0.97):
            a = sp(dachpunkt(t, 0.03))
            g = sp(traeger(a if sp is not spiegel else spiegel(a)))
            kasten(n, g, a - UP * 0.2, 0.11, 0.11, stufe, hoch=(1, 0, 0), ohne=("+x", "-x"))
    # Diagonaler Träger durch beide Pylone, an der Spitze unten abgeschrägt
    d = v(S45, 0, S45)
    q = v(S45, 0, -S45)
    spitze, ende = -35.6, 21.0
    y1, y0 = 5.45, 4.85
    A = [d * (spitze + 0.0) + UP * y1, d * (spitze + 5.5) + UP * y0, d * ende + UP * y0, d * ende + UP * y1]
    A[0] = d * spitze + UP * (y1 - 0.02)
    prof = [d * spitze + UP * (y1 - 0.10), d * (spitze + 6.0) + UP * y0, d * ende + UP * y0, d * ende + UP * y1, d * spitze + UP * y1]
    for vz in (-1, 1):
        p = [x + q * 0.27 * vz for x in prof]
        nn = q * vz
        n.vieleck(STAHL, p if np.cross(p[1] - p[0], p[2] - p[0]) @ nn > 0 else p[::-1], f(0.95, 0.3, 0.3), None, nn)
    for i in range(5):
        a, b = prof[i], prof[(i + 1) % 5]
        p = [a - q * 0.27, b - q * 0.27, b + q * 0.27, a + q * 0.27]
        m = np.mean(prof, axis=0)
        nn = np.cross(p[1] - p[0], p[2] - p[0])
        n.vieleck(STAHL, p if nn @ ((a + b) / 2 - m) > 0 else p[::-1], f(0.9, 0.3, 0.3))
    for s, w in ((4.8, None), (9.5, None), (14.5, None), (18.9, None)):         # Stiele zur Dachkehle
        y = np.interp(s, [4.8, 18.9], [8.8, 7.6])
        kasten(n, d * s + UP * y1, d * s + UP * (y - 0.2), 0.14, 0.14, stufe, hoch=(1, 0, 0), ohne=("+x", "-x"))
    # Regenfallrohr am Trägerende: gegliedertes Rohr, das über einer runden Ablaufplatte endet. Im Freien fällt das Wasser an einer Kette herab
    r = {0: 16, 1: 10, 2: 6}[stufe]
    fuss = (20.0 * S45, 20.0 * S45)
    dreh(n, "Banksitz", fuss, [(0.02, 0.62), (0.21, 0.62), (0.22, y0)], r, f(1, 0.3, 0.1))
    if stufe < 2:
        for y in np.linspace(0.70, y0 - 0.12, 8):
            dreh(n, "Banksitz", fuss, [(0.215, y - 0.03), (0.245, y - 0.02), (0.245, y + 0.02), (0.215, y + 0.03)], r, f(0.9, 0.3, 0.1))
        dreh(n, STAHL, fuss, [(0.55, BODEN - 0.05), (0.55, BODEN + 0.035), (0.02, BODEN + 0.035)], r, f(0.8, 0.5, 0.1))
        seil(n, v(fuss[0], 0.65, fuss[1]), v(fuss[0], BODEN + 0.03, fuss[1]), 0.02, stufe)
    seil(n, v(0, 14.2, 0), d * -9.5 + UP * y1, 0.03, stufe)
    seil(n, v(0, 13.6, 0), d * -17.0 + UP * y1, 0.03, stufe)
    # Pylon 2: schlanker Mast, oben schräg geschnitten, mit Seilkragen
    seg = {0: 20, 1: 12, 2: 8}[stufe]
    dreh(n, "Pylonstahl", (0, 0), [(0.40, BODEN - 0.3), (0.40, 20.0), (0.34, 33.0)], seg, f(1, 0.3, 0.15))
    w = np.arange(seg) * 2 * np.pi / seg
    n_oben = [v(0.34 * np.cos(x), 33.0 + 0.7 * (0.5 + 0.5 * np.cos(x - 0.8)), -0.34 * np.sin(x)) for x in w]
    unten = [v(0.34 * np.cos(x), 33.0, -0.34 * np.sin(x)) for x in w]
    for i in range(seg):
        j = (i + 1) % seg
        n.vieleck("Pylonstahl", [unten[i], unten[j], n_oben[j], n_oben[i]], f(1, 0.3, 0.1))
    n.vieleck("Pylonstahl", n_oben, f(1, 0.4, 0.1), None, None)
    if stufe < 2:
        for y in (13.2, 14.6):
            dreh(n, STAHL, (0, 0), [(0.40, y - 0.18), (0.56, y - 0.12), (0.56, y + 0.12), (0.40, y + 0.18)], seg, f(0.9, 0.3, 0.2))
        dreh(n, STAHL, (0, 0), [(0.62, BODEN), (0.62, BODEN + 0.06), (0.41, BODEN + 0.10)], seg, f(0.9, 0.5, 0.1))
    # Pylon 1: zwei Scheiben, der Träger läuft durch den Spalt. Breitseiten in Blech, Schmalseiten als Lichtband
    m = v(P1[0], 0, P1[1])
    for vz in (-1, 1):
        c = m + q * vz * 0.60
        ob = [31.35, 30.75]
        P = lambda a, b, y: c + d * a + q * b + UP * y                                              # noqa: E731
        la, lb = 1.22, 0.37
        for b in (-lb, lb):
            p = [P(-la, b, BODEN - 0.2), P(la, b, BODEN - 0.2), P(la, b, ob[1]), P(-la, b, ob[0])]
            nn = q * np.sign(b)
            n.vieleck("Pylonblech", p if np.cross(p[1] - p[0], p[2] - p[0]) @ nn > 0 else p[::-1], f(0.62 if np.sign(b) != vz else 1, 0.25, 0.15), None, nn)
        n.vieleck("Pylonblech", [P(-la, -lb, ob[0]), P(la, -lb, ob[1]), P(la, lb, ob[1]), P(-la, lb, ob[0])][::-1], f(1, 0.4, 0))
        for a, o in ((-la, ob[0]), (la, ob[1])):
            # Lichtband in Feldern von 3 m, unten ein Blechsockel
            nn = d * np.sign(a)
            H = np.arange(0, 11) / 10 * (o - 0.1 - (BODEN + 0.5)) + BODEN + 0.5
            for y_, z_ in zip(H[:-1], H[1:]) if stufe < 2 else [(H[0], H[-1])]:
                g = 0.02 if stufe < 2 else 0
                p = [P(a, -lb + 0.04, y_ + g), P(a, lb - 0.04, y_ + g), P(a, lb - 0.04, z_ - g), P(a, -lb + 0.04, z_ - g)]
                p = [x + nn * 0.012 for x in p]
                n.vieleck("Pylonlicht", p if np.cross(p[1] - p[0], p[2] - p[0]) @ nn > 0 else p[::-1], f(1, 0.0, 0.0), None, nn)
            p = [P(a, -lb, BODEN - 0.2), P(a, lb, BODEN - 0.2), P(a, lb, o), P(a, -lb, o)]
            n.vieleck("Pylonblech", p if np.cross(p[1] - p[0], p[2] - p[0]) @ nn > 0 else p[::-1], f(1, 0.3, 0.2), None, nn)
    return n


# Flügel: Gleisachse, Richtung, Mitte zwischen den Außenträgern. u nach außen
WILS = {"o": np.array([280.0, -30.0]), "d": np.array([0.9744, 0.2249]), "mitte": -1.5, "erst": -13.4, "zahl": 7}
WALL = {"o": np.array([233.0, 0.0]), "d": np.array([0.2119, 0.9773]), "mitte": 2.4, "erst": 1.2, "zahl": 8}
RAHMEN, HALB = 12.72, 6.5
# Aushangkasten: Abstand seiner Mitte von der Gleisachse und Breite. Er steht gleisseitig neben der Stütze (5,85 bis 6,15), zum Leitstreifen bleibt Platz
KASTEN, KASTENBREIT = 5.27, 1.10


def fluegelpunkt(F, s, u, y):
    """s längs ab o, u quer ab Mitte (positiv: rechts der Laufrichtung d, von oben gesehen Süd bzw. West)"""
    q = np.array([-F["d"][1], F["d"][0]])
    p = F["o"] + F["d"] * s + q * (u + F["mitte"]) - O
    return v(p[0], y, p[1])


def traeger(p):
    """Punkt auf dem nördlichen Außenträger der Wilsdruffer Straße unter dem Dachpunkt p"""
    q = np.array([-WILS["d"][1], WILS["d"][0]])
    s = (np.array([p[0], p[2]]) + O - WILS["o"]) @ WILS["d"]
    return fluegelpunkt(WILS, s, -HALB, 5.3)


def fluegel(F, stufe, kopfseite):
    """kopfseite: Seite (-1 oder 1), deren Außenträger unter dem Glasdach bis zur Platzkante weiterläuft"""
    n = Netz()
    s = [F["erst"] + RAHMEN * i for i in range(F["zahl"])]
    a0, a1 = s[0] - 1.6, s[-1] + 1.6
    P = lambda x, u, y: fluegelpunkt(F, x, u, y)                                                   # noqa: E731
    dd = v(F["d"][0], 0, F["d"][1])
    qq = v(-F["d"][1], 0, F["d"][0])
    for vz in (-1, 1):
        lang0 = a0 - (22.5 if vz == kopfseite else 0.0)
        kasten(n, P(lang0, vz * HALB, 5.18), P(a1, vz * HALB, 5.18), 0.30, 0.44, stufe)
        # Glas: außen tief, zum Gleis ansteigend, leicht über den Stützen
        ua, ui, ya, yi = 7.9, 3.15, 3.10, 3.98
        felder = int(round((a1 - a0) / 1.59))
        x = np.linspace(a0, a1, felder + 1)
        yg = lambda u: ya + (yi - ya) * (ua - u) / (ua - ui)                                        # noqa: E731
        if stufe == 0:
            um = (ua + ui) / 2
            for i in range(felder):
                for u0, u1 in ((ua, um), (um, ui)):
                    glas(n, P(x[i] + 0.008, vz * u0, yg(u0)), P(x[i + 1] - 0.008, vz * u0, yg(u0)), P(x[i + 1] - 0.008, vz * (u1 + 0.006), yg(u1)), P(x[i] + 0.008, vz * (u1 + 0.006), yg(u1)))
        else:
            glas(n, P(a0, vz * ua, ya), P(a1, vz * ua, ya), P(a1, vz * ui, yi), P(a0, vz * ui, yi))
        for u, b, h in ((ua - 0.10, 0.10, 0.16), (6.35, 0.10, 0.18), (4.2, 0.08, 0.14)):
            kasten(n, P(a0, vz * u, yg(u) - 0.11), P(a1, vz * u, yg(u) - 0.11), b, h, stufe, ohne=("+x", "-x"))
        if stufe == 0:                                              # Kragarme unter dem Glas mit spitzem Ende
            for i in range(0, felder + 1, 2):
                kasten(n, P(x[i], vz * (ua - 0.1), yg(ua - 0.1) - 0.10), P(x[i], vz * (ui + 0.35), yg(ui + 0.35) - 0.07), 0.05, 0.12, stufe)
        # Fachwerk aus schrägen Blechen zwischen Außenträger und Glasrand
        zahl = 6 * (F["zahl"] - 1)
        t = np.linspace(s[0], s[-1], zahl + 1)
        for i in range(zahl):
            if stufe == 2 and i % 2:
                continue
            m = (t[i] + t[i + 1]) / 2
            for e in (t[i], t[i + 1]):
                kasten(n, P(e * 0.86 + m * 0.14, vz * (ua - 0.12), yg(ua - 0.12) - 0.02), P(m * 0.80 + e * 0.20, vz * (HALB + 0.05), 5.02), 0.06 if stufe < 2 else 0.12, 0.17, stufe, hoch=dd, ohne=("+x", "-x"))
        for i, e in enumerate(s):
            # Stütze: unten senkrecht, ab 2,7 m nach außen geneigt bis unter den Außenträger
            for a, b in ((P(e, vz * 6.0, BODEN - 0.1), P(e, vz * 6.0, 2.55)), (P(e, vz * 6.0, 2.50), P(e, vz * (HALB - 0.02), 5.0))):
                kasten(n, a, b, 0.20, 0.30, stufe, hoch=qq, ohne=("+x", "-x"))
            # Querriegel in zwei Hälften mit Gelenk über der Gleisachse, je Seite eine Hälfte
            kasten(n, P(e, vz * (HALB - 0.1), 5.20), P(e, vz * 0.16, 5.92), 0.18, 0.34, stufe)
            if stufe < 2:
                kasten(n, P(e, vz * 0.18, 5.94), P(e, 0, 5.94), 0.07, 0.10, stufe, mat="Dachseil", ohne=("+x",))
            if stufe == 0:
                kasten(n, P(e, vz * 6.0, BODEN), P(e, vz * 6.0, BODEN + 0.05), 0.42, 0.52, stufe, hoch=qq)
        # Lichtleiste unter dem mittleren Träger, je Feld zwei Leuchten
        for i in range(2 * (F["zahl"] - 1)):
            m = s[0] + RAHMEN * (i + 0.5) / 2
            u = 5.2
            y = yg(u) - 0.20
            if stufe < 2:
                n.quader(STAHL, P(m, vz * u, y + 0.05), (2.4, 0.09, 0.16), dd, UP, f(), ("-y",))
            n.vieleck("Dachlicht", [P(m - 1.18, vz * (u - 0.07), y), P(m + 1.18, vz * (u - 0.07), y), P(m + 1.18, vz * (u + 0.07), y), P(m - 1.18, vz * (u + 0.07), y)][::vz], f(1, 0, 0), None, v(0, -1, 0))
        if stufe < 2:
            ausstattung(n, F, P, s, vz, dd, qq, stufe)
    return n


ECKEN = ((-0.47, 0.52), (0.47, 0.52), (0.47, 1.92), (-0.47, 1.92))              # Aushang im Kasten, Seitenverhältnis wie im Bild


def ausstattung(n, F, P, s, vz, dd, qq, stufe):
    """Je Feld ein Aushangkasten neben der Stütze, eine Bankreihe, dazwischen Papierkörbe"""
    for i in range(F["zahl"] - 1):
        e = s[i]
        # Aushangkasten quer zum Bahnsteig, dunkler Rahmen. Auf den Fotos steht er neben der Stütze, davor oder dahinter verdeckte sie ihn
        m = P(e, vz * KASTEN, 0)
        n.quader("Dachstahl", m + UP * (BODEN + 0.20 + 1.05), (0.16, 2.1, KASTENBREIT), dd, UP, f(0.9, 0.2, 0.2))
        for a in (-1, 1):
            p = [m + dd * a * 0.085 + qq * x + UP * (BODEN + 0.20 + y) for x, y in ECKEN]
            nn = dd * a
            # vier Aushänge nebeneinander im Bild (aushang.py), von Kasten zu Kasten wechselnd, die Abfahrten zum Bahnsteig passend
            rechts = float(np.sign(qq @ np.cross(-nn, UP)))
            k = (0, 1 if F is WALL else 2, 3)[(i + (a > 0) + (vz > 0)) % 3]
            uv = [((k + 0.5 + rechts * x / 0.94) / 4, 1 - (y - 0.52) / 1.40) for x, y in ECKEN]
            vorn = np.cross(p[1] - p[0], p[2] - p[0]) @ nn > 0
            n.vieleck("Aushang", p if vorn else p[::-1], f(1, 0, 0), uv if vorn else uv[::-1], nn)
        # Bank: vier Sitze auf Träger, Lehne zum Gehweg
        c = s[i] + RAHMEN * 0.5
        yb = BODEN + 0.20
        n.quader("Dachstahl", P(c, vz * 6.0, yb + 0.36), (2.6, 0.07, 0.09), dd, UP, f(0.7, 0.3))
        for x in (-1.0, 1.0):
            n.quader("Dachstahl", P(c + x, vz * 6.0, yb + 0.17), (0.08, 0.36, 0.08), dd, UP, f(0.6, 0.4), ("+y", "-y"))
        for x in (-0.96, -0.32, 0.32, 0.96):
            n.quader("Banksitz", P(c + x, vz * 5.93, yb + 0.43), (0.50, 0.035, 0.42), dd, UP, f(1, 0.2))
            n.quader("Banksitz", P(c + x, vz * 6.16, yb + 0.66), (0.50, 0.38, 0.03), dd, UP, f(1, 0.2))
        g = P(s[i] + RAHMEN * 0.72, vz * 6.0, 0)
        dreh(n, "Dachstahl", (g[0], g[2]), [(0.19, yb), (0.21, yb + 0.05), (0.21, yb + 0.82), (0.13, yb + 0.86)], 12 if stufe == 0 else 7, f(0.85, 0.3))


def koll_dach():
    n = Netz()
    m = v(P1[0], 0, P1[1])
    d, q = v(S45, 0, S45), v(S45, 0, -S45)
    for vz in (-1, 1):
        n.quader("K", m + q * vz * 0.6 + UP * 15, (2.44, 32, 0.74), d, UP)
    n.quader("K", v(0, 16.5, 0), (0.76, 35, 0.76))
    n.quader("K", d * -7.3 + UP * 5.15, (56.6, 0.6, 0.54), d, UP)
    for sp in (lambda p: p, spiegel):
        F = [[sp(dachpunkt(t, w)) for w in (0.0, 0.434 + 0.066 * t, 1.0)] for t in (0, 1 / 3, 0.62, 1)]
        for i in range(3):
            for j in range(2):
                n.vieleck("K", [F[i][j], F[i + 1][j], F[i + 1][j + 1]])
                n.vieleck("K", [F[i][j], F[i + 1][j + 1], F[i][j + 1]])
    return n


def koll_fluegel(F):
    n = Netz()
    P = lambda x, u, y: fluegelpunkt(F, x, u, y)                                                   # noqa: E731
    dd = v(F["d"][0], 0, F["d"][1])
    s = [F["erst"] + RAHMEN * i for i in range(F["zahl"])]
    for vz in (-1, 1):
        n.vieleck("K", [P(s[0] - 1.6, vz * 7.9, 3.1), P(s[-1] + 1.6, vz * 7.9, 3.1), P(s[-1] + 1.6, vz * 3.15, 3.98), P(s[0] - 1.6, vz * 3.15, 3.98)])
        for i, e in enumerate(s):
            n.quader("K", P(e, vz * 6.0, 2.0), (0.24, 5.4, 0.34), dd, UP)
            if i < F["zahl"] - 1:
                n.quader("K", P(e, vz * KASTEN, BODEN + 1.2), (0.16, 2.2, KASTENBREIT), dd, UP)
                n.quader("K", P(e + RAHMEN * 0.5, vz * 6.0, BODEN + 0.45), (2.6, 0.5, 0.45), dd, UP)
    return n


if __name__ == "__main__":
    k = {}
    for i, s in enumerate(("nah", "mittel", "fern")):
        k["glasdach_" + s] = glasdach(i)
        k["wilsdruffer_" + s] = fluegel(WILS, i, -1)
        k["wallstrasse_" + s] = fluegel(WALL, i, 1)
    k["glasdach_kollision"], k["wilsdruffer_kollision"], k["wallstrasse_kollision"] = koll_dach(), koll_fluegel(WILS), koll_fluegel(WALL)
    schreibe(str(ZIEL / "haltestelle.glb"), k)
