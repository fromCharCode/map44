"""Dach mit Bindern, Außenbau, Fassade an der Lennéstraße, Umgang, Freitreppen und Spielfeldausstattung des Rudolf-Harbig-Stadions"""
import numpy as np

from ring import *  # noqa: F401,F403
from ring import H, N, NO, NW, S, SO, SW, W
import ring as R
from schuessel import OBEN, PORTALE, RUECK, TASCHE, TIEF, U1, UMGANG, WANDR, EINHEIT, gelaender, grad, lage, rr, ry

# --- Dach -------------------------------------------------------------------------------------------------------------------------------------------------
# Höhe der Dachhaut nach dem Abstand d von der Innenkante, gemittelt aus dem DOM1 (über Spielnull)
HOEHE = [(0, 30.0), (8, 29.9), (10, 29.8), (12, 29.5), (14, 29.3), (16, 29.1), (18, 28.8), (20, 28.5), (22, 28.1), (24, 27.7), (26, 27.1), (28, 26.6), (30, 26.0), (32, 25.3),
         (34, 24.5), (36, 23.8), (38.6, 22.9)]
TIEFE = 38.6
KLAR = 12.0                             # so weit ist die Haut lichtdurchlässig
FELDER = {W: 13, SW: 6, S: 8, SO: 6, H: 13, NO: 6, N: 8, NW: 6}
UNTEN = [(0, 0.45), (3, 1.2), (8, 2.2), (14, 2.9), (20, 3.1), (26, 2.7), (31, 1.9), (35.5, 0.9)]      # Bauhöhe der Binder
VORN, RD = -1.4, 34.4                   # r der Innenkante, d der Stützen (r = 33)


def dach_y(d):
    return float(np.interp(d, *zip(*HOEHE)))


def _achsen():
    """66 Binderachsen: Punkt an der Innen- und an der Außenkante. Eckpunkte des Dachrands im Luftbild gegengeprüft"""
    aus, art = [], []
    for t in range(8):
        n0, n1 = R._N[t // 2], R._N[(t // 2 + 1) % 4]
        lauf = np.cross(UP, n0)
        for k in range(FELDER[t]):
            w = k / FELDER[t]
            if t % 2 == 0:
                hi, ha = (51.2, 53.5) if t in (W, H) else (31.0, 33.0)
                ti, ta = (39.6, 78.0) if t in (W, H) else (59.8, 98.5)
                aus.append((lauf * hi * (2 * w - 1) + n0 * ti, lauf * ha * (2 * w - 1) + n0 * ta))
            else:
                n = n0 * np.cos(w * np.pi / 2) + n1 * np.sin(w * np.pi / 2)
                vz = np.sign(n0 + n1)
                aus.append((v(51.2 * vz[0], 0, 31.0 * vz[2]) + n * 8.6, v(53.5 * vz[0], 0, 33.0 * vz[2]) + n * 45.0))
            art.append((t, k))
    return aus, art


ACHSEN, ART = _achsen()
ANZAHL = len(ACHSEN)


def dp(i, d, y=None):
    a, b = ACHSEN[i % ANZAHL]
    p = a + (b - a) * (d / TIEFE)
    return p + UP * (dach_y(d) if y is None else y)


def richtung(i):
    a, b = ACHSEN[i % ANZAHL]
    return eins(b - a)


def feld_haut(n, i, d0, d1, dy, farbe, oben, mat=R.MAT):
    p = [dp(i, d0) + UP * dy, dp(i, d1) + UP * dy, dp(i + 1, d1) + UP * dy, dp(i + 1, d0) + UP * dy]
    b0, b1 = np.linalg.norm(p[3] - p[0]), np.linalg.norm(p[2] - p[1])
    uv = [(-b0 / 2, d0), (-b1 / 2, d1), (b1 / 2, d1), (b0 / 2, d0)]
    m = 0.5 * (b0 + b1)
    for q, u in (([p[0], p[1], p[2]], [uv[0], uv[1], uv[2]]), ([p[0], p[2], p[3]], [uv[0], uv[2], uv[3]])):
        R.fl(n, mat, q, farbe, UP * (1 if oben else -1), [(a + m * i, b) for a, b in u])


# Zwei Felder sind auch innen geschlossen (weiße Streifen im Luftbild, Südwest- und Nordostecke)
ZU = [sum(FELDER[t] for t in range(1)) + 2, sum(FELDER[t] for t in range(5)) + 2]


def dach(b):
    n, bi = b.netz("dach_immer"), b.netz("binder_mittel")
    hell, naht, blech = R.f((0.60, 0.605, 0.59), R.DACH), R.f((0.12, 0.12, 0.12), R.LACK), R.f((0.105, 0.108, 0.105), R.TRAPEZ, 5)
    stahl, stahl2 = R.f(R.STAHL, R.LACK, 8), R.f((0.31, 0.30, 0.265), R.LACK, 8)
    stufen = [d for d, _ in HOEHE if d >= KLAR]
    pfetten = [0.15, 1.5, 3.0, 4.5, 6.0, 7.5, 9.0, 10.5, 12.0, 15.2, 18.4, 21.6, 24.8, 28.0, 31.2]
    for i in range(ANZAHL):
        t, k = ART[i]
        # Haut: oben helle Bahnen, unten dunkles Trapezblech, innen durchscheinende Platten
        for d0, d1 in zip(stufen[:-1], stufen[1:]):
            feld_haut(n, i, d0, d1, 0.10, hell, True)
            feld_haut(n, i, d0, d1, -0.12, blech, False)
        for d in (24.9, 32.9):
            feld_haut(n, i, d, d + 0.32, 0.125, naht, True)
        for d0, d1 in ((0.0, 8.0), (8.0, 12.0)):
            if i in ZU:
                feld_haut(n, i, d0, d1, 0.10, hell, True)
                feld_haut(n, i, d0, d1, -0.12, blech, False)
            else:
                feld_haut(n, i, d0, d1, 0.06, (1, 0, 0, 1), True, "DynamoLicht")
        # Randträger innen und runde Dachkante außen
        q = [dp(i, 0.0), dp(i + 1, 0.0)]
        R.fl(n, R.MAT, [q[0] - UP * 0.45, q[1] - UP * 0.45, q[1] + UP * 0.12, q[0] + UP * 0.12], R.f((0.42, 0.42, 0.40), R.LACK, 6), -richtung(i))
        rund = []
        for w in np.radians([110, 60, 10, -40, -90, -140]):
            rund.append((TIEFE - 0.12 + 0.36 * np.cos(w), 22.72 + 0.36 * np.sin(w)))
        for (d0, y0), (d1, y1) in zip(rund[:-1], rund[1:]):
            R.fl(n, R.MAT, [dp(i, d0, y0), dp(i + 1, d0, y0), dp(i + 1, d1, y1), dp(i, d1, y1)], R.f((0.50, 0.51, 0.51), R.LACK), richtung(i) * np.cos(np.radians(35)) + UP * (y0 + y1 - 45.44))
        # Pfetten
        for d in pfetten:
            h = 0.12 if d <= KLAR else 0.22
            R.balken(bi, dp(i, d) - UP * (0.06 + h / 2), dp(i + 1, d) - UP * (0.06 + h / 2), 0.09, h, stahl2)
        # Verbände: jedes dritte Feld ein Kreuz in der Dachebene
        if i % 3 == 0:
            for d0, d1 in ((12, 21.6), (21.6, 31.2)):
                R.balken(bi, dp(i, d0) - UP * 0.4, dp(i + 1, d1) - UP * 0.4, 0.08, 0.08, stahl2)
                R.balken(bi, dp(i + 1, d0) - UP * 0.4, dp(i, d1) - UP * 0.4, 0.08, 0.08, stahl2)
        binder(bi, i, stahl)
    # Steg für die Flutlichter: zwei Rohre rundum
    for i in range(ANZAHL):
        for d, dy in ((5.4, 1.55), (6.2, 1.55)):
            R.balken(bi, dp(i, d) - UP * dy, dp(i + 1, d) - UP * dy, 0.06, 0.06, stahl2)
    licht(b, bi)


def binder(n, i, farbe):
    """Fachwerkbinder: Obergurt unter der Haut, bauchiger Untergurt, Pfosten und Streben"""
    ober_ = [0.1, 6, 12, 18, 24, 29, 34.0, 37.4]
    P = [dp(i, d) - UP * 0.42 for d in ober_]
    for a, b in zip(P[:-1], P[1:]):
        R.balken(n, a, b, 0.20, 0.22, farbe)
    d_u = [0.1, 4, 8, 12, 16, 20, 24, 28, 31.6, RD]
    tief = lambda d: float(np.interp(d, *zip(*UNTEN)))                    # noqa: E731
    U = [dp(i, d) - UP * (tief(d) + 0.3) for d in d_u]
    for a, b in zip(U[:-1], U[1:]):
        R.balken(n, a, b, 0.17, 0.18, farbe)
    for k, d in enumerate(d_u[1:-1]):
        o = dp(i, d) - UP * 0.42
        R.balken(n, U[k + 1], o, 0.09, 0.09, farbe, richtung(i))
        dn = d_u[k + 2]
        R.balken(n, U[k + 1], dp(i, dn) - UP * 0.42, 0.10, 0.10, farbe, richtung(i))
    # Räumliche Streben vom Untergurt zu den Nachbarbindern
    if ART[i][0] % 2 == 0:
        for d in (12, 24):
            R.balken(n, dp(i, d) - UP * (tief(d) + 0.3), dp(i + 1, d) - UP * 0.4, 0.08, 0.08, farbe, richtung(i))


def licht(b, n):
    """184 Strahler in 23 Reihen zu acht Stück an den Längsseiten, dazu Lautsprecher an jedem zweiten Binder"""
    schwarz, lampe = R.f((0.03, 0.03, 0.032), R.LACK, 2), R.f((0.80, 0.84, 0.90), R.LEUCHTE, 15)
    west, ost = [i for i in range(ANZAHL) if ART[i][0] == W], [i for i in range(ANZAHL) if ART[i][0] == H]
    for i in west[:12] + ost[1:12]:
        a, c = dp(i, 5.8) - UP * 1.75, dp(i + 1, 5.8) - UP * 1.75
        ri = richtung(i)
        for k in range(8):
            m = a + (c - a) * (0.14 + 0.72 * k / 7)
            vorn = eins(-ri * 0.75 - UP * 0.66)
            quer = eins(c - a)
            hoch = np.cross(vorn, quer)
            n.quader(R.MAT, m, (0.44, 0.40, 0.22), quer, hoch, schwarz)
            z = 1 if np.cross(quer, hoch) @ vorn > 0 else -1
            o = m + vorn * 0.115
            R.fl(n, R.MAT, [o - quer * 0.19 - hoch * 0.17, o + quer * 0.19 - hoch * 0.17, o + quer * 0.19 + hoch * 0.17, o - quer * 0.19 + hoch * 0.17], lampe, vorn)
            del z
        R.balken(n, a + UP * 0.3, c + UP * 0.3, 0.07, 0.07, schwarz)
    for i in range(0, ANZAHL, 2):
        m = dp(i, 2.6) - UP * 1.5
        R.quader(n, m, (0.62, 0.9, 0.62), schwarz, np.cross(UP, richtung(i)))
    # zwei Anzeigetafeln zu 42 m²: die nordwestliche zeigt das Foto, die zweite steht vermutlich gegenüber
    for i in (sum(FELDER[t] for t in range(7)) + 3, sum(FELDER[t] for t in range(3)) + 3):
        m = dp(i, 13.5, 0) + UP * 22.6
        vorn = eins(-richtung(i) - UP * 0.14)
        quer = eins(np.cross(UP, vorn))
        hoch = np.cross(vorn, quer)
        n.quader(R.MAT, m, (8.6, 5.1, 0.5), quer, hoch, schwarz)
        o = m + vorn * 0.27
        R.fl(n, R.MAT, [o - quer * 4.15 - hoch * 2.4, o + quer * 4.15 - hoch * 2.4, o + quer * 4.15 + hoch * 2.4, o - quer * 4.15 + hoch * 2.4], R.f((0.012, 0.014, 0.018), R.LACK, 0), vorn)
        s = b.netz("schrift_tafel_mittel")
        for wort, y, g in (("RUDOLF-HARBIG-STADION", 1.35, 0.62), ("DRESDEN", -0.75, 1.35)):
            R.text(s, wort, o + vorn * 0.02 + hoch * y, quer, hoch, g, (0.85, 0.62, 0.05) if g > 1 else (0.8, 0.8, 0.78), 1.0, mitte=True)
        for x in (-3.4, 3.4):
            R.balken(n, m + quer * x + hoch * 2.5, dp(i, 13.5) - UP * 0.4 + quer * x, 0.12, 0.12, schwarz, vorn)


# --- Tragwerk und Untersicht außen --------------------------------------------------------------------------------------------------------------------------
GLAS_A = 62.5                            # halbe Länge der Glasfassade: 15 Felder zu 8,33 m


def an_fassade(i):
    a = ACHSEN[i % ANZAHL][1]
    return a[2] < 0 and abs(a[0]) < GLAS_A


def aussen(b):
    n = b.netz("aussen_immer")
    beton, balkenf, stahl = R.f((0.33, 0.32, 0.295), R.BETON), R.f((0.27, 0.262, 0.24), R.BETON), R.f(R.BLAUGRAU, R.LACK)
    blech = R.f((0.255, 0.262, 0.265), R.TRAPEZ)
    k = b.netz("aussen_kollision")
    for i in range(ANZAHL):
        ri, j = richtung(i), i + 1
        # Untersicht vom Stützenkopf zur Dachkante, an der Fassade bis zum Glas
        d0, y0 = (35.0, 18.0) if an_fassade(i) or an_fassade(j) else (RD - 0.35, 18.35)
        for hin in (1, -1):
            R.fl(n, R.MAT, [dp(i, d0, y0), dp(j, d0, y0), dp(j, TIEFE - 0.25, 22.4), dp(i, TIEFE - 0.25, 22.4)], blech, (ri - UP * 0.8) * hin,
                 [(8.2 * i, 0), (8.2 * j, 0), (8.2 * j, 5.7), (8.2 * i, 5.7)])
        if an_fassade(i):
            continue
        quer = np.cross(UP, ri)
        # Rundstütze, Kopf, Zahnbalken und kurze Stütze an der Kioskwand
        s = dp(i, RD, 0)
        R.saeule(n, [s + UP * 4.4, s + UP * 16.7], 0.44, beton)
        R.quader(n, s + UP * 17.55, (0.95, 1.75, 0.95), beton, quer)
        if i % 2:                                                     # jede zweite Stütze ist in Schwarz und Gelb beklebt, hier ohne die Motive
            for y0, y1, fa in ((5.7, 6.55, R.SCHWARZ), (6.55, 7.0, R.GELB), (7.0, 8.1, R.SCHWARZ)):
                R.saeule(n, [s + UP * y0, s + UP * y1], 0.446, R.f(fa, R.TUCH))
        R.quader(k, s + UP * 6.5, (0.8, 4.2, 0.8), beton, quer, mat="Kollision")
        d1 = WANDR + 0.3 - VORN
        n.stab(R.MAT, dp(i, RD - 0.2, 17.3), dp(i, d1, 9.35), R_profil(0.55, 1.15), UP, enden=False, farbe=balkenf)
        R.quader(n, dp(i, d1 + 0.2, 6.9), (0.5, 4.8, 0.5), beton, quer)
        # schräge Stahlstrebe zur Dachkante, dunkler Fuß, Zugseile zu den Nachbarn
        f0, kopf = dp(i, RD + 0.75, 4.5), dp(i, 37.5, 22.0)
        R.rohr(n, [f0, kopf], 0.17, stahl, 8)
        R.quader(n, (s + f0) / 2 + UP * 3.0, (0.5, 1.1, 1.5), R.f((0.05, 0.058, 0.072), R.LACK), quer)
        for m in (i - 1, i + 1):
            if not an_fassade(m):
                R.balken(n, kopf - UP * 0.4, dp(m, RD + 0.75, 5.0), 0.035, 0.035, R.f((0.06, 0.065, 0.07), R.LACK))
    # Untersicht der Ränge aus Fertigteilen, sichtbar vom Umgang
    dunkel = R.f((0.20, 0.195, 0.18), R.BETON, 0)
    for a, c in ((G(NO, 0), G(NW, grad(90))), (G(W, 0), G(W, 102)), (G(SW, 0), G(SO, grad(90)))):
        pr = [(WANDR - 0.4, ry(8 + 12) - 0.62)] + [(rr(q) - 0.1, ry(q) - 0.55) for q in range(22, 38, 2)] + [(RUECK + 0.3, OBEN - 0.6)]
        for p, q in zip(pr[:-1], pr[1:]):
            R.band(n, a, c, p, q, dunkel, -1)
        R.band(n, a, c, (RUECK + 0.3, OBEN - 0.6), (RUECK + 0.3, OBEN + 1.35), R.f(R.B_MITTEL, R.BETON), -1)
        n2 = b.netz("aussen_mittel")
        for q in range(23, 37, 3):                                  # Lichtleisten an der Untersicht
            if q % 2:
                P, Q, L = R.zug(a, c, rr(q))
                for s in np.arange(6.0, L[-1], 16.4):
                    m = v(*[np.interp(s, L, P[:, x]) for x in range(3)]) + UP * (ry(q) - 0.75)
                    e = np.array([np.interp(s, L, Q[:, x]) for x in range(3)])
                    R.quader(n2, m, (1.5, 0.07, 0.12), R.f((0.8, 0.78, 0.7), R.LEUCHTE, 0), np.cross(UP, e))
    kioske(b)


def R_profil(b_, h):
    return [(-b_ / 2, -h / 2), (b_ / 2, -h / 2), (b_ / 2, h / 2), (-b_ / 2, h / 2)]


WINKEL_T = 57.6                          # hier endet der Umgang über dem Kassenplatz und beginnen die Freitreppen
STR_NO, STR_SO = (GX(NO, GLAS_A), G(NO, grad(WINKEL_T))), (G(SO, grad(90 - WINKEL_T)), GX(SO, GLAS_A))
RUND = [(G(NO, grad(WINKEL_T)), G(NW, grad(90))), (G(W, 0), G(W, 102)), (G(SW, 0), G(SO, grad(90 - WINKEL_T)))]
AUSSEN_R, KANTE_R = 36.0, 34.6           # drei Meter vor den Stützen endet der Plattenbelag bündig am Asphalt
PODEST_R, PODEST_T = 40.3, 66.0          # oben an den Freitreppen reicht er weiter hinaus, bis zu diesem Winkel


BELAG = R.f((0.27, 0.238, 0.20), R.BETON)      # auf dem Schrägluftbild ein glatter, warm getönter Belag mit weiten Fugen, keine kleinen Platten


def _flaeche(n, m, breit, r, y0, y1, farbe):
    """Tafel vor einer Wand des Umgangs, m: Mitte"""
    g0, g1 = m.plus(-breit / 2), m.plus(breit / 2)
    R.fl(n, R.MAT, [g0.p(r, UMGANG + y0), g1.p(r, UMGANG + y0), g1.p(r, UMGANG + y1), g0.p(r, UMGANG + y1)], farbe, R.ort(m.teil, m.at(r), r)[1])


def _laenge(a, c, r):
    return float(R.zug(a, c, r)[2][-1])


def _auf(a, s, r=WANDR):
    """Stelle s Meter hinter der Grenze a entlang der Wand, auch über das Ende einer Rundung hinweg (plus() bliebe auf deren Kreis)"""
    t, q = a.teil, a.at(r)
    while True:
        m = 1.0 if t % 2 == 0 else R.R0 + r
        rest = ((R.LANG[t] if t % 2 == 0 else np.pi / 2) - q) * m
        if s <= rest:
            return G(t, q + s / m)
        s, t, q = s - rest, (t + 1) % 8, 0.0


def ausgabe(b, a, c):
    """Verkaufsstand: gelbe Brüstung mit Theke, zurückliegende Rollläden zwischen gelben Pfosten, darüber ein dunkles Band für die Tafeln"""
    n, k = b.netz("aussen_immer"), b.netz("aussen_kollision")
    gelb, dunkel = R.f(R.GELB, R.LACK), R.f((0.030, 0.030, 0.033), R.TAFELN)
    R.kasten(n, a, c, WANDR, WANDR + 0.62, UMGANG, UMGANG + 1.06, gelb, k, enden=True)
    R.kasten(n, a, c, WANDR, WANDR + 0.78, UMGANG + 1.06, UMGANG + 1.11, R.f(R.ZINK, R.LACK), unten=True, enden=True)
    R.kasten(n, a, c, WANDR, WANDR + 0.90, UMGANG + 2.16, UMGANG + 2.92, dunkel, unten=True, enden=True)
    for y in (2.14, 2.94):
        R.kasten(n, a, c, WANDR, WANDR + 0.93, UMGANG + y - 0.03, UMGANG + y + 0.03, gelb, enden=True)
    l = _laenge(a, c, WANDR)
    m = max(1, int(round(l / 3.3)))
    for i in range(m + 1):
        g = _auf(a, 0.12 + (l - 0.24) * i / m)
        p, hin = R.ort(g.teil, g.at(WANDR + 0.3), WANDR + 0.3)
        R.quader(n, p + UP * (UMGANG + 1.62), (0.24, 1.06, 0.55), gelb, np.cross(UP, hin), ohne=("+y", "-y"))
        if i < m:
            _flaeche(n, _auf(a, 0.12 + (l - 0.24) * (i + 0.5) / m), (l - 0.24) / m - 0.26, WANDR + 0.12, 1.1, 2.14, R.f((0.13, 0.135, 0.14), R.LAMELLE))


def einbau(b, a, c):
    """Gelbe Einbauten mit Flügeltüren, dazwischen eine Nische"""
    n, k = b.netz("aussen_immer"), b.netz("aussen_kollision")
    gelb, tuer, papier = R.f(R.GELB, R.LACK), R.f((0.045, 0.048, 0.052), R.LACK), R.f((0.42, 0.42, 0.41), R.TUCH)
    l = _laenge(a, c, WANDR)
    m = max(1, int(round(l / 6.6)))
    w, tief = l / m, WANDR + 1.35
    for i in range(m):
        g0, g1 = _auf(a, w * i + (0.0 if i == 0 else 0.55)), _auf(a, w * (i + 1) - (0.01 if i == m - 1 else 0.55))
        R.kasten(n, g0, g1, WANDR, tief, UMGANG, UMGANG + 2.62, gelb, k, enden=True)
        mi = _auf(a, w * (i + 0.5))
        _flaeche(n, mi, 1.86, tief + 0.012, 0.0, 2.16, R.f((0.20, 0.205, 0.21), R.LACK))
        for s in (-0.45, 0.45):
            _flaeche(n, mi.plus(s), 0.84, tief + 0.022, 0.03, 2.10, tuer)
            _flaeche(n, mi.plus(s * 0.9), 0.30, tief + 0.030, 1.35, 1.72, papier)
            _flaeche(n, mi.plus(s * 0.22), 0.035, tief + 0.034, 0.95, 1.20, R.f(R.ZINK, R.LACK))
        if w > 5.5:
            _flaeche(n, _auf(a, w * (i + 0.80)), 0.8, tief + 0.012, 1.25, 2.05, R.f((0.030, 0.030, 0.033), R.TUCH))


def kioske(b):
    """Wand unter den Rängen: gelbe Kioskfront mit dunklen Tafeln, darüber dunkle Lamellen; Umgang aus Platten"""
    n, k = b.netz("aussen_immer"), b.netz("aussen_kollision")
    gelb, lam, dunkel = R.f(R.GELB, R.LACK), R.f((0.050, 0.056, 0.066), R.LAMELLE), R.f((0.04, 0.04, 0.043), R.TAFELN)
    mund = sorted([g for g in EINHEIT], key=lage)
    knick = G(NO, grad(PODEST_T)), G(SO, grad(90 - PODEST_T))
    alle, stueck = [STR_NO, *RUND, STR_SO], 0
    for a, c in alle:
        R.band(n, a, c, (WANDR, 7.05), (WANDR, 9.6), lam, -1)
        # Wandstücke zwischen den Durchgängen
        l = [a]
        for g in mund:
            if lage(a) < lage(g.plus(-1.2)) and lage(g.plus(1.2)) < lage(c):
                l += [g.plus(-1.2), g.plus(1.2)]
        l.append(c)
        for p, q in zip(l[0::2], l[1::2]):
            R.band(n, p, q, (WANDR, UMGANG), (WANDR, 7.05), gelb, -1, koll=k)
            stueck += 1
            if stueck % 2:
                ausgabe(b, p.plus(0.5), q.plus(-0.5))
            else:
                einbau(b, p.plus(0.35), q.plus(-0.35))
        for p, q in zip(l[1:-1:2], l[2:-1:2]):
            R.band(n, p, q, (WANDR, UMGANG + 2.35), (WANDR, 7.05), gelb, -1)
        ar = KANTE_R - 0.2 if (a, c) in (STR_NO, STR_SO) else AUSSEN_R
        R.band(n, a, c, (WANDR, UMGANG), (ar, UMGANG), BELAG, 1, koll=k)
    for a, c in ((RUND[0][0], knick[0]), (knick[1], RUND[2][1])):
        R.band(n, a, c, (AUSSEN_R, UMGANG), (PODEST_R, UMGANG), BELAG, 1, koll=k)
    # Blockbezeichnungen in Gelb auf den Lamellen
    s = b.netz("schrift_aussen_mittel")
    for g, w in list(zip(EINHEIT, ("M", "N", "O", "P", "R", "S", "A", "B", "C", "D1 - D4", "J1 - J4", "K1", "K3", "K5", "L"))) + [(G(SO, grad(68)), "E1 - E5")]:
        p, nn = R.ort(g.teil, g.at(WANDR), WANDR + 0.09)
        R.text(s, w, p + UP * 7.75, np.cross(UP, nn), UP, 0.95, (0.66, 0.42, 0.02), 0.25, mitte=True)
    # Stirnseite des breiten Umgangs zum Kassenplatz hin, darauf ein Geländer
    for g, vz in ((G(NO, grad(WINKEL_T)), -1), (G(SO, grad(90 - WINKEL_T)), 1)):
        q = [g.p(KANTE_R - 0.2, 0.4), g.p(PODEST_R + 0.05, 0.4), g.p(PODEST_R + 0.05, UMGANG), g.p(KANTE_R - 0.2, UMGANG)]
        R.fl(n, R.MAT, q, R.f(R.B_HELL, R.BETON), g.quer() * vz)
        k.vieleck("Kollision", q)
        e = [g.p(KANTE_R, UMGANG + 0.06), g.p(PODEST_R - 0.9, UMGANG + 0.06), g.p(PODEST_R - 0.9, UMGANG + 1.05), g.p(KANTE_R, UMGANG + 1.05)]
        k.vieleck("Kollision", e)
        b.netz("fassade_fein").vieleck(R.STAB, e, (1, 0, 0, 1), [(0, 0.06), (4.8, 0.06), (4.8, 1.05), (0, 1.05)])
        R.rohr(b.netz("fassade_fein"), [e[3], e[2]], 0.026, R.f(R.ZINK, R.LACK))
    # Außenkante: Betonstirn, davor eine flache Rinne. Der Asphalt liegt bündig an, im Westen wie im Norden und Süden ohne Geländer
    stirn, rinne = R.f(R.B_HELL, R.BETON), R.f((0.105, 0.102, 0.095), R.LACK)
    for a, c, r in ((RUND[0][0], knick[0], PODEST_R), (knick[0], RUND[0][1], AUSSEN_R), (*RUND[1], AUSSEN_R), (RUND[2][0], knick[1], AUSSEN_R), (knick[1], RUND[2][1], PODEST_R)):
        R.band(n, a, c, (r, 3.0), (r, UMGANG), stirn, -1, koll=k)
        if r == AUSSEN_R:
            R.band(n, a, c, (r - 0.16, UMGANG + 0.006), (r + 0.02, UMGANG + 0.006), rinne, 1)
    for g, vz in ((knick[0], 1), (knick[1], -1)):
        q = [g.p(AUSSEN_R, 3.0), g.p(PODEST_R, 3.0), g.p(PODEST_R, UMGANG), g.p(AUSSEN_R, UMGANG)]
        R.fl(n, R.MAT, q, stirn, g.quer() * vz)
        k.vieleck("Kollision", q)
    # Palettenstapel an der Kioskwand im Westen
    for x in (41.5, 42.8, 44.1):
        p = R.ort(W, x, WANDR + 2.0)[0]
        for y in range(8 if x < 44 else 5):
            R.quader(b.netz("aussen_mittel"), p + UP * (UMGANG + 0.075 + 0.15 * y), (1.2, 0.1, 0.8), R.f((0.23 - 0.02 * (y % 3), 0.16, 0.09), R.TUCH))
        R.quader(k, p + UP * (UMGANG + 0.5), (1.2, 1.0, 0.8), stirn, mat="Kollision")


# --- Lennéstraße: Fassade, Durchfahrt, Kassen ----------------------------------------------------------------------------------------------------------------
GU, GO = (-72.9, 4.3), (-74.8, 17.9)     # Glas unten und oben (z, y)
TOR = (-62.5, -54.2)                     # Durchfahrt am Nordende
STR = 0.72                               # Gehweghöhe an der Fassade


def fahrbahn(z):
    """Höhe der Durchfahrt zwischen Straße und Spielfeld"""
    return float(np.interp(-z, [42.0, 76.0], [0.05, STR]))


def fassade(b):
    n, k = b.netz("fassade_immer"), b.netz("fassade_kollision")
    dunkel, beton, stahl = R.f((0.040, 0.040, 0.044), R.TAFELN), R.f((0.40, 0.39, 0.36), R.BETON), R.f(R.BLAUGRAU, R.LACK)
    # Glas in einem Stück, Teilung und Räume rechnet der Shader (UV in Metern, u = 0 auf einem Pfosten)
    l = float(np.hypot(GO[0] - GU[0], GO[1] - GU[1]))
    q = [v(GLAS_A, GU[1], GU[0]), v(-GLAS_A, GU[1], GU[0]), v(-GLAS_A, GO[1], GO[0]), v(GLAS_A, GO[1], GO[0])]
    n.vieleck("DynamoGlas", q, (1, 0.8, 0.5, 1), [(0, 0), (125, 0), (125, l), (0, l)])
    hin = v(0, 0.14, -1)
    # vorstehende Riegel fangen Licht, das gibt der Fassade aus der Nähe Tiefe
    fe = b.netz("fassade_mittel")
    for i in range(11):
        w = i / 10
        p = v(0, GU[1] + (GO[1] - GU[1]) * w, GU[0] + (GO[0] - GU[0]) * w - 0.05)
        R.balken(fe, p + v(GLAS_A, 0, 0), p - v(GLAS_A, 0, 0), 0.10, 0.05, R.f((0.12, 0.13, 0.14), R.LACK))
    for a in np.linspace(-GLAS_A, GLAS_A, 16):
        R.balken(fe, v(a, GU[1], GU[0] - 0.03), v(a, GO[1], GO[0] - 0.03), 0.09, 0.06, R.f((0.12, 0.13, 0.14), R.LACK), (0, 0, 1))
    # Einzelne Klappflügel in der obersten und der dritten Reihe von unten
    for a in np.arange(-54.0, 60.0, 16.67):
        for w in (0.86, 0.26):
            o = v(a, GU[1] + (GO[1] - GU[1]) * w, GU[0] + (GO[0] - GU[0]) * w - 0.07)
            h = eins(v(0, GO[1] - GU[1], GO[0] - GU[0]))
            for p, r in ((o - v(1, 0, 0) - h * 0.6, o + v(1, 0, 0) - h * 0.6), (o - v(1, 0, 0) + h * 0.6, o + v(1, 0, 0) + h * 0.6), (o - v(1, 0, 0) - h * 0.6, o - v(1, 0, 0) + h * 0.6), (o + v(1, 0, 0) - h * 0.6, o + v(1, 0, 0) + h * 0.6)):
                R.balken(fe, p, r, 0.06, 0.05, R.f((0.05, 0.055, 0.06), R.LACK), (0, 0, 1))
    # Schriftzug, gemessen an der Pfostenteilung im Foto: von x = -4,1 bis -33,3, 1,95 m hohe Buchstaben
    w = (12.05 - GU[1]) / (GO[1] - GU[1])
    R.text(b.netz("schrift_fassade_weit"), "RUDOLF-HARBIG-STADION", v(-4.1, 12.05, GU[0] + (GO[0] - GU[0]) * w - 0.16), v(-1, 0, 0), v(0, GO[1] - GU[1], GO[0] - GU[0]), 1.95, (0.72, 0.72, 0.70), 0.55, 29.2)
    # Seitlicher Abschluss und Deckenkante
    for x in (GLAS_A, -GLAS_A):
        R.fl(n, R.MAT, [v(x, 4.3, -70.4), v(x, 4.3, GU[0]), v(x, 17.9, GO[0]), v(x, 17.9, -70.4)], R.f((0.10, 0.11, 0.12), R.TAFELN), v(np.sign(x), 0, 0))
        R.rohr(n, [v(x * 1.004, 0.6, -73.3), v(x * 1.004, 22.0, -76.7)], 0.17, stahl, 8)
    zf, zg = -73.0, -69.6                 # Deckenkante, zurückgesetzte Verglasung im Erdgeschoss
    x0, x1 = TOR[1], GLAS_A
    R.fl(n, R.MAT, [v(-GLAS_A, 3.9, zf), v(x1, 3.9, zf), v(x1, 4.3, zf), v(-GLAS_A, 4.3, zf)], beton, v(0, 0, -1))
    R.fl(n, R.MAT, [v(-GLAS_A, 3.9, zf), v(x1, 3.9, zf), v(x1, 3.9, zg), v(-GLAS_A, 3.9, zg)], R.f((0.30, 0.29, 0.27), R.BETON), v(0, -1, 0))
    tx = x1 - 8.33                        # südliche Zufahrt, geschlossen
    n.vieleck("DynamoGlasUnten", [v(tx, 0.75, zg), v(x0, 0.75, zg), v(x0, 3.9, zg), v(tx, 3.9, zg)], (1, 0.8, 0.5, 1), [(0, 0), (tx - x0, 0), (tx - x0, 3.15), (0, 3.15)])
    R.fl(n, R.MAT, [v(tx, 0.4, zg - 0.02), v(x0, 0.4, zg - 0.02), v(x0, 0.95, zg - 0.02), v(tx, 0.95, zg - 0.02)], R.f((0.10, 0.11, 0.12), R.LACK), v(0, 0, -1))
    R.fl(n, R.MAT, [v(x1, 0.5, zf + 0.5), v(tx, 0.5, zf + 0.5), v(tx, 3.9, zf + 0.5), v(x1, 3.9, zf + 0.5)], R.f((0.075, 0.08, 0.085), R.LAMELLE), v(0, 0, -1))
    k.vieleck("Kollision", [v(x1, 0, zg), v(x0, 0, zg), v(x0, 6, zg), v(x1, 6, zg)])
    for x in np.arange(tx, x0 - 0.1, -8.33):
        R.saeule(n, [v(x, 0.4, zf + 0.6), v(x, 3.9, zf + 0.6)], 0.26, beton)
        R.quader(k, v(x, 2.0, zf + 0.6), (0.5, 3.4, 0.5), beton, mat="Kollision")
    R.quader(n, v(-1.0, 2.2, zg - 1.3), (5.4, 3.4, 2.6), dunkel, ohne=("+y", "-y"))      # geschlossener dunkler Block neben dem Eingang
    R.quader(k, v(-1.0, 2.2, zg - 1.3), (5.4, 3.4, 2.6), dunkel, mat="Kollision")
    for a in (6.2, -7.0, -22.0, 30.0):                                                 # Eingangstüren mit neutralem Schild darüber
        R.quader(n, v(a, 3.45, zg - 0.12), (3.2, 0.5, 0.1), R.f((0.16, 0.165, 0.17), R.TUCH))
        R.text(b.netz("schrift_fassade_fein"), "EINGANG", v(a, 3.32, zg - 0.19), v(-1, 0, 0), UP, 0.24, (0.75, 0.75, 0.73), 0.4, mitte=True)
        for x in (-1.5, -0.5, 0.5, 1.5):
            R.quader(n, v(a + x, 1.95, zg - 0.05), (0.09, 2.5, 0.10), R.f((0.05, 0.055, 0.06), R.LACK))
    durchfahrt(b, n, k)
    for (a, c), nord in ((STR_NO, True), (STR_SO, False)):
        kassen(b, a, c, nord)


def durchfahrt(b, n, k):
    """Offenes Tor am Nordende der Fassade: eben von der Lennéstraße bis zum Spielfeld"""
    x0, x1 = TOR
    wand, asphalt = R.f((0.055, 0.055, 0.058), R.TAFELN), R.f((0.115, 0.115, 0.112), R.ASPHALT)
    p0, p1 = -57.9, -54.2                 # Portal im Rang
    zi = -(R.HZ + R.R0 + 9.0)             # hier stößt der Gang an die Rückseite des Portals
    zs = [-76.0, -66.0, -58.0, zi]
    for za, zb in zip(zs[:-1], zs[1:]):
        ya, yb = fahrbahn(za), fahrbahn(zb)
        q = [v(x0, ya, za), v(x1, ya, za), v(x1, yb, zb), v(x0, yb, zb)]
        R.fl(n, R.MAT, q, asphalt, UP)
        k.vieleck("Kollision", q)
    q = [v(x0, fahrbahn(zi), zi), v(x1, fahrbahn(zi), zi), v(x1, 0.05, -34.0), v(x0, 0.05, -34.0)]
    k.vieleck("Kollision", q)
    R.fl(n, R.MAT, [v(p0 - 0.3, fahrbahn(zi), zi), v(p1 + 0.3, fahrbahn(zi), zi), v(p1 + 0.3, 0.055, -39.5), v(p0 - 0.3, 0.055, -35.0)], asphalt, UP)
    z1 = -72.6
    for x, vz in ((x0, 1), (x1, -1)):
        for za, zb in ((z1, zi),):
            q = [v(x, -0.1, za), v(x, -0.1, zb), v(x, 4.0, zb), v(x, 4.0, za)]
            R.fl(n, R.MAT, q, wand, v(vz, 0, 0))
            k.vieleck("Kollision", q)
    R.fl(n, R.MAT, [v(x0, 3.95, z1), v(x1, 3.95, z1), v(x1, 3.95, zi), v(x0, 3.95, zi)], R.f((0.16, 0.155, 0.15), R.BETON), -UP)
    for xa, xb, ya in ((x0, p0, -0.1), (p1, x1, -0.1), (p0, p1, 3.35)):
        if xb - xa > 0.05:
            q = [v(xa, ya, zi), v(xb, ya, zi), v(xb, 4.0, zi), v(xa, 4.0, zi)]
            R.fl(n, R.MAT, q, wand, v(0, 0, -1))
            k.vieleck("Kollision", q)
    for z in (-69.0, -62.0, -55.0):
        R.quader(n, v(-58.3, 3.88, z), (1.6, 0.08, 0.16), R.f((0.8, 0.8, 0.75), R.LEUCHTE, 0))
    # Torflügel stehen offen an den Wänden
    fe = b.netz("fassade_fein")
    for x in (x0 + 0.12, x1 - 0.12):
        fe.vieleck(R.STAB, [v(x, 0.8, z1 + 0.2), v(x, 0.7, z1 + 4.2), v(x, 3.0, z1 + 4.2), v(x, 3.0, z1 + 0.2)], (1, 0, 0, 1), [(0, 0), (4, 0), (4, 2.3), (0, 2.3)])
        for z in (z1 + 0.2, z1 + 4.2):
            R.balken(fe, v(x, 0.7, z), v(x, 3.05, z), 0.07, 0.07, R.f(R.BLAUGRAU, R.LACK), (1, 0, 0))


def kassen(b, a, c, nord):
    """Dunkle Wand unter dem Umgang mit Betonbrüstung und Geländer; im Norden vier Kassenfenster mit gelben Schildern"""
    n, k = b.netz("fassade_immer"), b.netz("fassade_kollision")
    dunkel, beton = R.f((0.036, 0.035, 0.039), R.TAFELN), R.f((0.38, 0.37, 0.34), R.BETON)
    R.band(n, a, c, (KANTE_R - 0.15, 0.4), (KANTE_R - 0.15, 4.0), dunkel, -1, koll=k)
    R.band(n, a, c, (KANTE_R - 0.13, 0.4), (KANTE_R - 0.13, 0.95), R.f((0.33, 0.32, 0.30), R.BETON), -1)
    R.kasten(n, a, c, KANTE_R - 0.2, KANTE_R + 0.02, 3.95, 5.0, beton, k, True)
    gelaender(b.netz("fassade_fein"), a, c, KANTE_R - 0.1, 5.0, 0.95, 0, k)
    s = b.netz("schrift_fassade_fein")

    def tafel(m, br, y0, y1, farbe, vor=0.03):
        g0, g1 = m.plus(-br / 2), m.plus(br / 2)
        r = KANTE_R - 0.13 + vor
        p = [g0.p(r, y0), g1.p(r, y0), g1.p(r, y1), g0.p(r, y1)]
        R.fl(n, R.MAT, p, farbe, R.ort(m.teil, m.at(r), r)[1])

    def wort(m, w, y, g, farbe):
        p, nn = R.ort(m.teil, m.at(KANTE_R), KANTE_R - 0.04)
        R.text(s, w, p + UP * y, np.cross(UP, nn), UP, g, farbe, 0.4, mitte=True)

    gelb, glas = R.f((0.62, 0.50, 0.05), R.TUCH), R.f((0.04, 0.045, 0.05), R.FENSTER)
    if nord:
        for i, d in enumerate((14.6, 11.6, 7.2, 4.4)):
            m = a.plus(d)
            tafel(m, 1.25, 1.35, 3.25, gelb)
            tafel(m, 1.05, 1.45, 2.25, glas, 0.05)
            tafel(m, 1.05, 2.62, 3.15, glas, 0.05)
            wort(m, "KASSE %d" % (i + 1), 2.33, 0.17, (0.02, 0.02, 0.02))
        tafel(a.plus(4.6), 2.6, 3.45, 3.80, gelb)
        wort(a.plus(4.6), "KASSEN", 3.52, 0.21, (0.02, 0.02, 0.02))
        for d in (19.5, 24.5):
            tafel(a.plus(d), 1.3, 0.85, 2.95, R.f((0.17, 0.18, 0.20), R.LACK))
    else:
        for d in (-4.0, -7.5, -11.0, -16.0, -19.5, -23.0):
            tafel(c.plus(d), 0.85, 1.5, 3.6, glas)
        tafel(c.plus(-13.6), 1.3, 1.0, 3.2, R.f((0.17, 0.18, 0.20), R.LACK))
    # vier Fahnenmasten vor der Brüstung
    for d in (6.0, 9.5, 13.0, 16.5):
        g = a.plus(d + 3.0) if nord else c.plus(-d - 3.0)
        p = R.ort(g.teil, g.at(KANTE_R + 2.6), KANTE_R + 2.6)[0]
        R.rohr(b.netz("fassade_mittel"), [p + UP * 0.6, p + UP * 9.5], 0.05, R.f((0.55, 0.56, 0.56), R.LACK), 6)


# --- Freitreppen --------------------------------------------------------------------------------------------------------------------------------------------
# Unten links/rechts, oben links/rechts (x, z), Höhen unten und oben, Läufe zu vier Stufen. Umrisse aus dem Luftbild, Höhen aus dem Geländemodell
TREPPEN = {
    "nord": [(-115.0, -76.5), (-85.8, -76.5), (-107.0, -58.0), (-89.6, -58.0), 0.92, 4.35, 5],
    "sued": [(87.6, -76.5), (113.0, -76.5), (91.6, -58.0), (106.0, -58.0), 1.78, 4.32, 4],
}


def treppe(b, name):
    ul, ur, ol, or_, y0, y1, laeufe = TREPPEN[name]
    n, k, fe = b.netz("vorplatz_immer"), b.netz("vorplatz_kollision"), b.netz("vorplatz_fein")
    ul, ur, ol, or_ = (v(p[0], 0, p[1]) for p in (ul, ur, ol, or_))
    li, re = (lambda w: ul + (ol - ul) * w), (lambda w: ur + (or_ - ur) * w)
    tief = 18.5
    podest = tief + 7.5                                               # bis unter die Kante des Umgangs, vorher blieb eine Lücke, in der man hängen blieb
    stufen, h = laeufe * 4, (y1 - y0) / (laeufe * 4)
    tritt, stirn = R.f((0.40, 0.385, 0.35), R.BETON), R.f((0.24, 0.23, 0.21), R.BETON)
    zink = R.f(R.ZINK, R.LACK)
    z = 0.4
    kanten = []                                                       # (Anteil der Tiefe, Höhe danach)
    for a in range(laeufe):
        for s in range(4):
            kanten.append((z + 0.36 * s, y0 + h * (a * 4 + s + 1)))
        z += tief / laeufe
    fl2 = lambda p, hin, c: (R.fl(n, R.MAT, p, c, hin))               # noqa: E731
    vor, y = -0.3, y0
    for i, (t, yn) in enumerate(kanten + [(podest, y1)]):
        w0, w1 = vor / tief, t / tief
        q = [li(w0) + UP * y, re(w0) + UP * y, re(w1) + UP * y, li(w1) + UP * y]
        if i:
            fl2(q, UP, tritt)
            k.vieleck("Kollision", q)
        if i < stufen:
            q = [li(w1) + UP * y, re(w1) + UP * y, re(w1) + UP * yn, li(w1) + UP * yn]
            fl2(q, v(0, 0, -1), stirn)
            k.vieleck("Kollision", q)
        vor, y = t, yn
    w = podest / tief
    q = [re(w) + UP * (y1 - 0.9), li(w) + UP * (y1 - 0.9), li(w) + UP * y1, re(w) + UP * y1]
    fl2(q, v(0, 0, 1), stirn)
    k.vieleck("Kollision", q)
    # Wangen mit Geländer
    for seite, vz in ((li, -1), (re, 1)):
        p, q = seite(-0.02), seite(1.0)
        aus = v(vz, 0, 0)
        oben_ = lambda w: y0 + 0.45 + (y1 - y0 + 0.1) * w             # noqa: E731
        for d, s in ((0.0, -vz), (0.32, vz)):
            e = [p + aus * d - UP * 0.2, q + aus * d - UP * 0.2, q + aus * d + UP * oben_(1), p + aus * d + UP * oben_(0)]
            e[0][1] = e[1][1] = y0 - 0.6
            fl2(e, v(s, 0, 0), tritt)
            k.vieleck("Kollision", e)
        fl2([p + UP * oben_(0), q + UP * oben_(1), q + aus * 0.32 + UP * oben_(1), p + aus * 0.32 + UP * oben_(0)], UP, tritt)
        e = [p + aus * 0.16 + UP * (oben_(0) + 0.05), q + aus * 0.16 + UP * (oben_(1) + 0.05), q + aus * 0.16 + UP * (oben_(1) + 0.95), p + aus * 0.16 + UP * (oben_(0) + 0.95)]
        L = float(np.linalg.norm(q - p))
        fe.vieleck(R.STAB, e, (1, 0, 0, 1), [(0, 0.05), (L, 0.05), (L, 0.95), (0, 0.95)])
        R.rohr(fe, [e[3], e[2]], 0.028, zink)
        for w in np.linspace(0, 1, 9):
            a = e[0] + (e[1] - e[0]) * w
            R.balken(fe, a, a + UP * 0.9, 0.05, 0.05, zink, (1, 0, 0))
    # Handläufe versetzt auf jedem Lauf
    for a in range(laeufe):
        t = 0.4 + tief / laeufe * a
        ya = y0 + h * a * 4
        m = 7 if a < 3 else 6
        for i in range(m):
            w = (i + (0.35 if a % 2 else 0.75)) / m
            p, q = [(li(x / tief) * (1 - w) + re(x / tief) * w) for x in (t - 0.35, t + 1.5)]
            R.rohr(fe, [p + UP * ya, p + UP * (ya + 0.92), q + UP * (ya + h * 4 + 0.92), q + UP * (ya + h * 4)], 0.024, zink)
    drehkreuze(b, li(1.09), re(1.09), y1, "KKKKKKKKK" if name == "nord" else "SABCD")


def drehkreuze(b, p, q, y, zeichen):
    """Zugang oben an der Treppe: Felder mit Stabtoren, darüber Tafeln mit Buchstaben. Zwei Felder stehen offen"""
    n, fe, k = b.netz("vorplatz_mittel"), b.netz("vorplatz_fein"), b.netz("vorplatz_kollision")
    l = float(np.linalg.norm(q - p))
    m = max(6, int(l / 1.95))
    u = (q - p) / l
    zink, hell = R.f((0.42, 0.44, 0.45), R.LACK), R.f((0.50, 0.515, 0.52), R.LACK)
    offen = (m // 2, m // 2 + 1)
    s = b.netz("schrift_vorplatz_fein")
    for i in range(m + 1):
        o = p + u * (l * i / m)
        R.quader(n, o + UP * (y + 1.35), (0.12, 2.7, 0.12), zink, u)
        if i == m:
            break
        o2, mi = p + u * (l * (i + 1) / m), p + u * (l * (i + 0.5) / m)
        R.quader(n, mi + UP * (y + 2.55), (l / m - 0.14, 0.46, 0.14), hell, u)
        if zeichen[i % len(zeichen)]:
            R.text(s, zeichen[i % len(zeichen)] if len(zeichen) > 5 else zeichen[min(i * len(zeichen) // m, len(zeichen) - 1)], mi + UP * (y + 2.42) + v(0, 0, -0.09), -u if u[0] > 0 else u, UP, 0.27, (0.03, 0.03, 0.03), 0.0, mitte=True)
        if i in offen:
            continue
        e = [o + UP * (y + 0.1), o2 + UP * (y + 0.1), o2 + UP * (y + 2.3), o + UP * (y + 2.3)]
        fe.vieleck(R.STAB, e, (1, 0, 0, 1), [(0, 0.1), (l / m, 0.1), (l / m, 2.3), (0, 2.3)])
        k.vieleck("Kollision", [o + UP * y, o2 + UP * y, o2 + UP * (y + 2.4), o + UP * (y + 2.4)])
        if i % 2 == 0:
            R.quader(fe, mi + UP * (y + 0.55) + v(0, 0, 0.9), (0.30, 1.1, 1.3), R.f(R.GELB, R.LACK), u)
    if len(zeichen) == 5:
        # dunkle Tafel mit dem Namen des Stadions über dem südlichen Zugang, ohne die Zeichen der Geldgeber
        mi = p + u * (l * 0.62) + UP * (y + 3.75)
        R.quader(n, mi, (4.2, 1.9, 0.16), R.f((0.022, 0.022, 0.026), R.TUCH), u)
        for w, h, g in (("RUDOLF-HARBIG-", 0.12, 0.44), ("STADION", -0.56, 0.44)):
            R.text(b.netz("schrift_vorplatz_fein"), w, mi + UP * h + v(0, 0, -0.1), v(-1, 0, 0), UP, g, (0.72, 0.72, 0.70), 0.5, mitte=True)
        for x in (-1.6, 1.6):
            R.balken(n, mi + u * x - UP * 1.1, mi + u * x, 0.1, 0.1, zink, u)


def gehweg(b):
    """Anlehnbügel zwischen den Bäumen an der Bordkante und Poller an der Durchfahrt"""
    n, k = b.netz("vorplatz_fein"), b.netz("vorplatz_kollision")
    zink = R.f(R.ZINK, R.LACK)
    for a in (-112, -99, -91, -82, -73, 69, 78, 83, 92, 100):
        y = 0.72 if a < 0 else float(np.interp(a, [60, 100], [1.0, 1.55]))
        for d in (1.6, 3.0):
            o = v(a + d, y - 0.1, -82.6)
            R.rohr(n, [o, o + v(0.28, 0.98, 0), o + v(0.48, 0.98, 0), o + v(0.76, 0, 0)], 0.026, zink)
    for a in (-63.3, -53.4):
        o = v(a, 0.6, -75.2)
        R.rohr(n, [o, o + UP * 0.95], 0.09, R.f((0.40, 0.39, 0.37), R.BETON), 8)
        R.quader(k, o + UP * 0.5, (0.18, 1.0, 0.18), zink, mat="Kollision")


# --- Spielfeld ------------------------------------------------------------------------------------------------------------------------------------------------
FELD_Y = 0.05


def spielfeld(b):
    n, k, fe = b.netz("feld_immer"), b.netz("feld_kollision"), b.netz("feld_fein")
    q = [v(-55.5, FELD_Y, -36), v(55.5, FELD_Y, -36), v(55.5, FELD_Y, 36), v(-55.5, FELD_Y, 36)]
    R.fl(n, "DynamoRasen", q, (1, 1, 1, 1), UP, [(p[0], p[2]) for p in q])
    g = [v(-61, FELD_Y, -41.5), v(61, FELD_Y, -41.5), v(61, FELD_Y, 41.5), v(-61, FELD_Y, 41.5)]
    k.vieleck("Kollision", g[::-1])
    # befestigter Streifen zwischen Rasen und Vorderwand
    belag = R.f((0.20, 0.198, 0.19), R.ASPHALT, 13)
    for a, c in ((G(W, 0), G(W, 102)), (G(SW, 0), G(SO, grad(90))), (G(H, 0), G(H, 102)), (G(NO, 0), G(NW, grad(90)))):
        P, _, _ = R.zug(a, c, 0.0)
        I = np.c_[np.clip(P[:, 0], -55.5, 55.5), np.zeros(len(P)), np.clip(P[:, 2], -36, 36)]
        for i in range(len(P) - 1):
            e = [I[i], P[i], P[i + 1], I[i + 1]]
            if np.linalg.norm(I[i + 1] - I[i]) < 1e-6:
                e = e[:3]
            e = [p + UP * FELD_Y for p in e]
            R.fl(n, R.MAT, e, belag, UP, [(p[0], p[2]) for p in e])
    weiss, alu = R.f((0.68, 0.68, 0.67), R.LACK, 14), R.f(R.ZINK, R.LACK, 13)
    netz = (1, 0, 14 / 15, 1)
    for vz in (-1, 1):
        x = 52.5 * vz
        t = [v(x, FELD_Y, -3.72), v(x, FELD_Y + 2.5, -3.72), v(x, FELD_Y + 2.5, 3.72), v(x, FELD_Y, 3.72)]
        R.rohr(fe, t, 0.06, weiss, 8)
        h = x + 2.0 * vz                                              # Netz an zwei Stangen hinter dem Tor
        hi = [v(h, FELD_Y, -3.72), v(h, FELD_Y + 2.35, -3.72), v(h, FELD_Y + 2.35, 3.72), v(h, FELD_Y, 3.72)]
        fe.vieleck(R.NETZ, hi, netz, [(0, 0), (0, 2.35), (7.44, 2.35), (7.44, 0)])
        fe.vieleck(R.NETZ, [t[1], hi[1], hi[2], t[2]], netz, [(0, 0), (0, 2), (7.44, 2), (7.44, 0)])
        for i, j in ((0, 1), (3, 2)):
            fe.vieleck(R.NETZ, [t[i], hi[i], hi[j], t[j]], netz, [(0, 0), (2, 0), (2, 2.4), (0, 2.4)])
        for z in (-3.72, 3.72):
            q = v(h + 0.9 * vz, FELD_Y, z)
            R.rohr(fe, [q, q + UP * 2.6, v(h, FELD_Y + 2.35, z)], 0.035, alu)
            k.vieleck("Kollision", [v(x, 0, z), v(h, 0, z), v(h, 2.4, z), v(x, 2.4, z)])
        # Fangnetz an sieben Masten zwischen Tor und Rang
        m = 58.9 * vz
        ma = b.netz("feld_mittel")
        for z in np.linspace(-25.5, 25.5, 7):
            R.rohr(ma, [v(m, 0, z), v(m, 7.8, z)], 0.07, alu, 6)
        fe.vieleck(R.NETZ, [v(m, 1.9, -25.5), v(m, 1.9, 25.5), v(m, 7.6, 25.5), v(m, 7.6, -25.5)], (1, 0, 3 / 15, 1), [(0, 0), (51, 0), (51, 5.7), (0, 5.7)])
        R.balken(ma, v(m, 7.65, -25.5), v(m, 7.65, 25.5), 0.02, 0.02, alu)
        for z in (-34, 34):
            R.rohr(fe, [v(x, FELD_Y, z), v(x, 1.55, z)], 0.015, R.f((0.65, 0.5, 0.03), R.LACK, 14))
            R.fl(fe, R.MAT, [v(x, 1.2, z), v(x - 0.4 * vz, 1.2, z), v(x - 0.4 * vz, 1.52, z), v(x, 1.52, z)], R.f((0.62, 0.42, 0.02), R.TUCH, 14), v(0, 0, -np.sign(z)))
            R.fl(fe, R.MAT, [v(x, 1.2, z), v(x - 0.4 * vz, 1.2, z), v(x - 0.4 * vz, 1.52, z), v(x, 1.52, z)], R.f((0.62, 0.42, 0.02), R.TUCH, 14), v(0, 0, np.sign(z)))
    for x0, x1 in ((-15.5, -3.5), (4.5, 14.5)):
        bank(b, x0, x1)


def bank(b, x0, x1):
    """Trainerbank vor der Haupttribüne: zwei Stufen, Schalensitze, schmales Dach auf Konsolen"""
    n, k = b.netz("feld_mittel"), b.netz("feld_kollision")
    z = -40.55
    dunkel, kante = R.f((0.030, 0.031, 0.034), R.LACK, 11), R.f((0.45, 0.45, 0.44), R.LACK, 12)
    m = (x0 + x1) / 2
    for t, y0, y1 in ((2.05, FELD_Y, 0.27), (1.55, 0.27, 0.50)):
        R.quader(n, v(m, (y0 + y1) / 2, z + t / 2), (x1 - x0, y1 - y0, t), dunkel, ohne=("-y", "-z"))
        R.quader(n, v(m, y1 - 0.02, z + t), (x1 - x0, 0.05, 0.03), kante)
        R.quader(k, v(m, y1 / 2, z + t / 2), (x1 - x0, y1, t), dunkel, mat="Kollision")
    R.fl(n, R.MAT, [v(x0, 0.5, z + 0.02), v(x1, 0.5, z + 0.02), v(x1, 2.35, z + 0.02), v(x0, 2.35, z + 0.02)], R.f((0.018, 0.048, 0.036), R.TUCH, 11), v(0, 0, 1))
    R.fl(n, R.MAT, [v(x0, 2.38, z), v(x1, 2.38, z), v(x1, 2.22, z + 1.35), v(x0, 2.22, z + 1.35)], R.f((0.40, 0.42, 0.41), R.TRAPEZ, 12), UP)
    R.fl(n, R.MAT, [v(x0, 2.36, z), v(x1, 2.36, z), v(x1, 2.20, z + 1.35), v(x0, 2.20, z + 1.35)], R.f((0.10, 0.12, 0.11), R.LACK, 8), -UP)
    R.quader(n, v(m, 2.16, z + 1.35), (x1 - x0, 0.22, 0.05), R.f((0.45, 0.45, 0.44), R.TUCH, 12))
    gelb = R.f((0.62, 0.30, 0.02), R.TUCH, 12)
    for x in np.arange(x0 + 0.5, x1 - 0.3, 0.56):
        R.quader(n, v(x, 0.98, z + 0.62), (0.48, 0.07, 0.46), gelb)
        n.quader(R.MAT, v(x, 1.36, z + 0.36), (0.48, 0.72, 0.06), (1, 0, 0), eins(v(0, 1, -0.22)), gelb)
        R.quader(n, v(x, 0.72, z + 0.60), (0.05, 0.44, 0.05), kante)


def bauen(b):
    dach(b)
    aussen(b)
    fassade(b)
    treppe(b, "nord")
    treppe(b, "sued")
    gehweg(b)
    spielfeld(b)
    return b
