"""Vorplatz des Kulturpalasts an der Wilsdruffer Straße: Granitplatten in Streifen, Schlitzrinnen, drei Brunnenbecken, zwei Bänke.

Gemessen: Lage der Streifen, Rinnen, Becken und Bänke im entzerrten amtlichen Luftbild (20 cm je Bildpunkt), Plattenmaß aus den
Fluchtpunkten eines Fotos von 2024 (alle Platten quadratisch, das Muster wiederholt sich nach 8 2/3 Platten = 8,97 m, das passt zur
Teilung der Fassade), Höhen aus dem Geländemodell: Der Platz fällt vom Haus zur Rinne und steigt bis zur Straße wieder an.
Angenommen: graue Platten unter dem Balkon (Turmfoto vor dem Umbau), Breite der hellen Randzone bis zum Bord des Spiels, Schachtdeckel.
Fehlt mit Absicht: Grundwasserleitungen, Pflanzkübel und andere Dinge auf Zeit. platz(v) steht gleichlautend in scripts/moderne_palast.gd.
x nach Osten und z nach Süden in den Achsen des Hauses, y ist die Höhe im Spiel.
"""
import math
import numpy as np
import lmlib
from modlib import *
from uflib import vieleck

MITTE = 47.0                                                # der Ursprung liegt mitten auf dem Platz, sonst zählt die Entfernung ab dem Haus
_a = math.radians(-12.47)
INFO = dict(file='kp_platz.glb', x=round(571.2 + MITTE * math.sin(_a), 3), y=0.0, z=round(-45.75 + MITTE * math.cos(_a), 3), yaw=-12.47, ao_weite=2.2,
            teilhoehe=99.0, notes='Vorplatz des Kulturpalasts mit drei Brunnenbecken, nach Luftbild und Fotos')
P_ = 1.035                                                  # Kantenlänge der Platten
PER = P_ * 26 / 3                                           # ein Streifenpaar
C0 = 4.335                                                  # Mitte des ersten hellen Streifens östlich der Hausmitte
# Spalten je Wiederholung, gemessen von der Streifenmitte
SPALTEN = [(-P_ * 5 / 6, -P_ / 2, 'KpRand'), (-P_ / 2, P_ / 2, 'KpGrau'), (P_ / 2, P_ * 5 / 6, 'KpRand'), (P_ * 5 / 6, P_ * 11 / 6, 'KpRot'), (P_ * 11 / 6, P_ * 17 / 6, 'KpBand')]
SPALTEN += [(P_ * (17 / 6 + i), P_ * (23 / 6 + i), 'KpRot') for i in range(5)]
Z0, ZR, Z1, ZB, ZE = 33.04, 45.75, 45.75 + 10 * P_, 60.70, 61.0     # Fassade, Rinne, Ende der roten Felder, Bordstein innen und außen
PROFIL = [(33.0, .700), (36.0, .695), (40.0, .655), (45.75, .560), (52.0, .630), (57.0, .645), (61.0, .595)]
BECKEN = [(C0 + PER * (2 * i + .5), 51.18) for i in range(3)]
BX, BZ, RAND, TOP = 3.45, 3.53, .56, 1.12
BAENKE = [C0 + PER * 1.5, C0 + PER * 3.5]
SAUM = .75                                                  # Breite der auslaufenden Ränder im Westen und Osten
BK = (.66, 47.0, 53.9, 1.09)                                # halbe Breite, Anfang, Ende, Oberkante


def platz(v):
    return float(np.interp(v, *zip(*PROFIL)))


def x_rand(k):
    return C0 + PER * k - P_ * 5 / 6


X0, X1 = x_rand(-6), C0 + PER * 5 + P_ * 5 / 6


def zelle(g, mat, a, b, c, d, uvo=(0.0, 0.0), heb=0.0, **k):
    """Plattenstück, das dem Gefälle folgt; UV zählt ab dem Rand seines Feldes, damit die Fugen auf dem Raster liegen"""
    if b - a < 1e-3 or d - c < 1e-3:
        return
    ya, yb = platz(c) + heb, platz(d) + heb
    n = np.array([0, d - c, ya - yb]) / math.hypot(d - c, ya - yb)
    g.poly(mat, [(a, ya, c), (b, ya, c), (b, yb, d), (a, yb, d)], uv=[(x - uvo[0], z - uvo[1]) for x, z in ((a, c), (b, c), (b, d), (a, d))], n=n, **(k or N0))


LOCH = [(x - BX + .03, x + BX - .03, z - BZ + .03, z + BZ - .03) for x, z in BECKEN] + [(x - BK[0] + .03, x + BK[0] - .03, BK[1] + .03, BK[2] - .03) for x in BAENKE]


def feld(g, mat, a, b, c, d, uvo):
    """eine Platte; an Becken und Bänken geteilt, damit deren Verdeckung nicht über die ganze Platte verläuft"""
    if lmlib.GROB:
        zelle(g, mat, a, b, c, d, uvo)
        return
    xs, zs = {a, b}, {c, d}
    for x0, x1, z0, z1 in LOCH:
        if a < x1 + .3 and b > x0 - .3 and c < z1 + .3 and d > z0 - .3:
            xs |= {q for q in (x0, x1, x0 - .3, x1 + .3) if a < q < b}
            zs |= {q for q in (z0, z1, z0 - .3, z1 + .3) if c < q < d}
    xs, zs = sorted(xs), sorted(zs)
    for x0, x1 in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            m, q = (x0 + x1) / 2, (z0 + z1) / 2
            if not any(l[0] < m < l[1] and l[2] < q < l[3] for l in LOCH):
                zelle(g, mat, x0, x1, z0, z1, uvo)


def belag(g):
    reihen = [Z0] + [ZR + P_ * j for j in range(-12, 11)]
    if lmlib.GROB:
        reihen = [Z0, 36.44, 40.575, ZR, 52.0, Z1] if not lmlib.FLACH else [Z0, 36.44, ZR, Z1]
    for k in range(-6, 6):
        c = C0 + PER * k
        for a, b, mat in SPALTEN:
            if c + a > X1 - .01:
                continue
            for z0, z1 in zip(reihen, reihen[1:]):
                m = 'KpBand' if z1 < 36.45 and mat == 'KpRot' else mat          # grauer Gang unter dem Balkon
                feld(g, m, c + a, c + b, z0, z1, (c + a, ZR))
    # helle Randzone zur Straße
    n = 1 if lmlib.GROB else int((X1 - X0) / P_)
    zs = [Z1, ZB] if lmlib.GROB else [Z1, Z1 + P_, Z1 + 2 * P_, Z1 + 3 * P_, ZB]
    for i in range(n):
        a, b = X0 + (X1 - X0) * i / n, X0 + (X1 - X0) * (i + 1) / n
        for z0, z1 in zip(zs, zs[1:]):
            zelle(g, 'KpHell', a, b, z0, z1, (X0, Z1))
    # Bordstein und Stirnen
    w = Wand([(X0, ZE), (X1, ZE)])
    m = max(1, int((X1 - X0) / 1.0)) if not lmlib.GROB else 1
    y = platz(ZE)
    for i in range(m):
        a, b = X0 + (X1 - X0) * i / m, X0 + (X1 - X0) * (i + 1) / m
        f = .004 if m > 1 else 0
        zelle(g, 'KpGranit', a + f, b - f, ZB + f, ZE - .015 * bool(f), (a, 0), heb=.002)
        if f:
            vieleck(g, 'KpGranit', [(a + f, y - .012, ZE), (b - f, y - .012, ZE), (b - f, y + .002, ZE - .015), (a + f, y + .002, ZE - .015)], (0, 1, 1), 99.0, **N0)
    g.rect(w, 0, w.L, y - .30, y - (.012 if m > 1 else -.002), 0, 'KpGranit', **N0)
    for q, x in ((((X0, Z0), (X0, ZE)), X0), (((X1, ZE), (X1, Z0)), X1)):       # Ränder nach Westen und Osten
        v = [z for z, _ in PROFIL if Z0 < z < ZE]
        s = [Z0] + v + [ZE]
        for a, b in zip(s, s[1:]):
            # Das Gelände liegt etwas tiefer als der Belag. Ein flach auslaufender Streifen nimmt den Absatz auf, eine senkrechte Stirn
            # stünde als schwarze Linie im Bild
            u = x + (-SAUM if x < 0 else SAUM)
            vieleck(g, 'KpRand', [(u, platz(a) - .10, a), (u, platz(b) - .10, b), (x, platz(b), b), (x, platz(a), a)], (0, 1, 0), 99.0, **N0)


def rinnen(g):
    """gusseiserne Roste, je drei Platten lang, in jedem roten Feld; dazu ein Schachtdeckel"""
    if lmlib.GROB:
        return
    for k in range(-6, 6):
        a = C0 + PER * k + P_ * 17 / 6
        if a + 3 * P_ > X1:
            continue
        for i in range(3):
            q = a + P_ * i
            zelle(g, 'KpFuge', q, q + P_, ZR - .13, ZR + .13, heb=.003)
            zelle(g, 'KpRost', q + .012, q + P_ - .012, ZR - .118, ZR + .118, (q, ZR), heb=.006)
    for x, z in ((C0 - 3 * PER - P_ * 5 / 6 - .5, 41.6), (C0 + PER * 5 - P_ * 5 / 6 - .5, 58.1)):
        zelle(g, 'KpFuge', x - .46, x + .46, z - .46, z + .46, heb=.003)
        zelle(g, 'KpDeckel', x - .44, x + .44, z - .44, z + .44, (x, z), heb=.006)


def ringpunkte(cx, cz, hx, hz):
    return [(a + cx, b + cz) for a, b in ring(hx, hz)]


def becken(g, i):
    """niedriges Becken aus Granitblöcken, das Wasser steht eine Handbreit unter der Krone"""
    cx, cz = BECKEN[i]
    R = ringpunkte(cx, cz, BX, BZ)
    y0 = platz(cz - BZ) - .15
    yw = TOP - .13
    if lmlib.GROB:
        for a, b in zip(R, R[1:] + R[:1]):
            w = Wand([a, b])
            g.rect(w, 0, w.L, y0, TOP, 0, 'KpGranit', **N0)
        rahmen = ringpunkte(cx, cz, BX - RAND, BZ - RAND)
        for j in range(4):
            k = (j + 1) % 4
            vieleck(g, 'KpGranit', [(*R[j][:1], TOP, R[j][1]), (R[k][0], TOP, R[k][1]), (rahmen[k][0], TOP, rahmen[k][1]), (rahmen[j][0], TOP, rahmen[j][1])], (0, 1, 0), 99.0, **N0)
    else:
        fuss = max(platz(cz - BZ), platz(cz + BZ)) + .045
        g.sweep('KpGranit', R, [(-.03, y0), (-.03, fuss), (0, fuss), (0, TOP - .012), (-.012, TOP), (-RAND + .012, TOP), (-RAND, TOP - .012), (-RAND, TOP - .06)], closed=True, smooth=False, **N0)
        g.sweep('KpGranitNass', R, [(-RAND, TOP - .06), (-RAND, yw - .30)], closed=True, smooth=False, age=.8, ash=0)
        for a, b in zip(R, R[1:] + R[:1]):                  # Stöße der Blöcke
            w = Wand([a, b])
            n = 5
            for j in range(1, n):
                s = w.L * j / n
                g.rect(w, s - .004, s + .004, fuss + .003, TOP - .012, .0015, 'KpFuge', **N0)
                p, q = w.xz(s - .004, -.012), w.xz(s + .004, -.012)
                r, t = w.xz(s + .004, -RAND + .012), w.xz(s - .004, -RAND + .012)
                if RAND < s < w.L - RAND:
                    vieleck(g, 'KpFuge', [(p[0], TOP + .0015, p[1]), (q[0], TOP + .0015, q[1]), (r[0], TOP + .0015, r[1]), (t[0], TOP + .0015, t[1])], (0, 1, 0), 99.0, **N0)
        w = Wand([R[3], R[0]])                              # Westseite: Hinweis am Eck, ohne Zeichen
        g.scheibe(w, .32, TOP - .20, [(.075, 0), (.075, .004), (0, .005)], 20, 'KpSchild', **N0)
    hx, hz = BX - RAND + .005, BZ - RAND + .005
    n = 1 if lmlib.GROB else 6
    X, Z = np.linspace(-hx, hx, n + 1), np.linspace(-hz, hz, n + 1)
    V = np.array([[(cx + a, yw, cz + b) for b in Z] for a in X])
    uv = np.array([[(a, b) for b in Z] for a in X])
    g.grid('KpWasser', V, np.broadcast_to([0., 1., 0.], V.shape), uv, **N0)
    # Fontäne: eine Düse in der Mitte, sechs im Kreis; im mittleren Becken dazu niedrige Strahlen am Rand
    vor, g.grp = g.grp, 'glas' if not lmlib.GROB else g.grp
    D = [(0.0, 0.0, 1.45, 1.0)] + [(.80 * math.cos(math.radians(60 * j + 17 * i)), .80 * math.sin(math.radians(60 * j + 17 * i)), 1.18 + .07 * ((j * 5 + i) % 4), .9) for j in range(6)]
    klein = [(q * 2.45, 2.53 * (2 * j / 5 - 1)) for q in (-1, 1) for j in range(6)] + [(2.45 * (2 * j / 5 - 1), q * 2.53) for q in (-1, 1) for j in range(1, 5)]
    if i == 1 and not lmlib.GROB:
        D += [(a, b, .38, .45) for a, b in klein]
    for nr, (a, b, h, d) in enumerate(D):
        if lmlib.FLACH:
            continue
        # Nach Fotos von 2018 und 2023: Der Strahl reißt nach oben auf und fällt an sich selbst zurück, deshalb ist er am Fuß am dicksten.
        # Innen der dichte Kern, außen eine Hülle aus Tropfen. Der Shader unterscheidet beide am Takt (Hülle ab 0,5)
        kern = [(.100, 0), (.106, 0.05), (.092, 0.14), (.083, 0.25), (.075, 0.37), (.068, 0.49), (.060, 0.6), (.052, 0.71), (.044, 0.8), (.035, 0.88), (.026, 0.95), (.013, 1.0), (.0, 1.02)]
        huelle = [(.150, 0), (.158, 0.06), (.134, 0.18), (.118, 0.32), (.104, 0.47), (.090, 0.62), (.076, 0.76), (.060, 0.88), (.036, 0.97), (.0, 1.03)]
        for s, prof in enumerate((kern, huelle)):
            if s and (lmlib.GROB or h < 1):
                continue
            prof = [(r * d, t * h) for r, t in prof]
            seg = 12 if h > 1 else 7
            if lmlib.GROB:
                seg, prof = 5, [prof[0], prof[6], prof[-1]]
            th = np.linspace(0, 2 * np.pi, seg + 1)
            V = np.array([[(cx + a + r * math.cos(t), yw + y, cz + b + r * math.sin(t)) for t in th] for r, y in prof])
            N = np.array([[(math.cos(t), .22, math.sin(t)) for t in th] for _ in prof])
            U = np.array([[(t * .11 + a * 3.1 + b * 1.7, y) for t in th] for r, y in prof])
            takt = .5 * ((nr * .381 + i * .17) % .98) + .5 * s
            g.grid('KpStrahl', V, N / np.linalg.norm(N, axis=-1, keepdims=True), U, age=h / 2.0, ash=takt)     # Höhe und Takt für den Shader
    g.grp = vor
    if not lmlib.GROB:
        for a, b in klein:                                  # Düsenköpfe
            g.lathe('KpDuese', (cx + a, cz + b), [(.022, yw - .02), (.022, yw + .030), (.042, yw + .038), (.042, yw + .060), (0, yw + .064)], 8, **N0)
    g.kol(R, y0, TOP)


def bank(g, x):
    """Granitblock mit Sitzbrettern zu beiden Seiten einer keilförmigen Lehne"""
    b, z0, z1, y1 = BK
    y0 = platz(z0) - .15
    zm = (z0 + z1) / 2
    R = ringpunkte(x, zm, b, (z1 - z0) / 2)
    if lmlib.GROB:
        for p, q in zip(R, R[1:] + R[:1]):
            w = Wand([p, q])
            g.rect(w, 0, w.L, y0, y1, 0, 'KpGranit', **N0)
        vieleck(g, 'KpGranit', [(p[0], y1, p[1]) for p in R], (0, 1, 0), 99.0, **N0)
    else:
        fuss = platz(zm) + .05
        g.sweep('KpGranit', R, [(-.03, y0), (-.03, fuss), (0, fuss), (0, y1 - .012), (-.012, y1)], closed=True, smooth=False, **N0)
        flaeche(g, 'KpGranit', x - b + .012, x + b - .012, z0 + .012, z1 - .012, y1, True, 1.2, **N0)
        for z in (z0 + 2.3, z0 + 4.6):
            for w in (Wand([(x + b, z1), (x + b, z0)]), Wand([(x - b, z0), (x - b, z1)])):
                s = z1 - z if w.xz(0, 0)[0] > x else z - z0
                g.rect(w, s - .004, s + .004, fuss + .003, y1 - .012, .0015, 'KpFuge', **N0)
        w = Wand([(x + b, z0), (x - b, z0)])                # Lüftungsgitter in der Nordseite
        g.rect(w, b - .20, b + .20, y1 - .34, y1 - .16, .002, 'KpRost', **N0)
    s0, s1 = z0 + 2.0, z1 - .35                             # Sitzbretter, dazwischen die Lehne
    ys = y1 + .045
    for q in (-1, 1):
        a, c = sorted((x + q * .20, x + q * (b + .07)))
        n = 1 if lmlib.GROB else 5
        br = (c - a) / n
        for i in range(n):
            f = .003 if n > 1 else 0
            koerper_holz(g, a + br * i + f, a + br * (i + 1) - f, s0, s1, y1 + .008, ys, i + 7 * (q > 0))
    u, o, h = .20, .085, .46
    s0, s1 = s0 + .30, s1 - .30
    for q in (-1, 1):
        n = 1 if lmlib.GROB else 4
        for i in range(n):                                  # Lehne aus breiten Tafeln
            a, c = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
            f = .003 if n > 1 else 0
            Q = [(x + q * u, ys, a + f), (x + q * u, ys, c - f), (x + q * o, ys + h, c - f), (x + q * o, ys + h, a + f)]
            m = np.array([q * h, u - o, 0]) / math.hypot(h, u - o)
            g.poly('KpHolz', Q, uv=[(0 + i * .7, p[2]) for p in Q[:2]] + [(h + i * .7, p[2]) for p in Q[2:]], n=m, age=.3, ash=0)
    for z, q in ((s0, -1), (s1, 1)):                        # Stirnbleche und Deckel
        vieleck(g, 'KpStahl', [(x - u, ys, z), (x + u, ys, z), (x + o, ys + h, z), (x - o, ys + h, z)], (0, 0, q), 99.0, **N0)
    vieleck(g, 'KpStahl', [(x - o, ys + h, s0), (x + o, ys + h, s0), (x + o, ys + h, s1), (x - o, ys + h, s1)], (0, 1, 0), 99.0, **N0)
    g.kol(R, y0, y1)
    g.kol(ringpunkte(x, (s0 + s1) / 2, u, (s1 - s0) / 2), y1, ys + h)


def koerper_holz(g, x0, x1, z0, z1, y0, y1, nr):
    """ein Brett, die Maserung läuft in z"""
    uv = lambda P, i, j: [(p[i] + nr * .37, p[j]) for p in P]
    Q = [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]
    g.poly('KpHolz', Q, uv=uv(Q, 0, 2), n=(0, 1, 0), age=.3, ash=0)
    for x, n in ((x0, -1), (x1, 1)):
        Q = [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)]
        g.poly('KpHolz', Q, uv=uv(Q, 1, 2), n=(n, 0, 0), age=.4, ash=0)
    for z, n in ((z0, -1), (z1, 1)):
        Q = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
        g.poly('KpHolz', Q, uv=uv(Q, 1, 0), n=(0, 0, n), age=.4, ash=0)


def bau():
    g = Geo()
    belag(g)
    rinnen(g)
    for i in range(3):
        becken(g, i)
    for x in BAENKE:
        bank(g, x)
    # begehbar genau auf dem Belag, das Gelände liegt darunter
    s = [z for z, _ in PROFIL]
    s = [Z0] + [z for z in s if Z0 < z < ZE] + [ZE]
    for a, b in zip(s, s[1:]):
        ya, yb = platz(a), platz(b)
        g.col += [(X0, ya, a), (X1, ya, a), (X1, yb, b), (X0, ya, a), (X1, yb, b), (X0, yb, b)]
    o = np.array([0.0, INFO['y'], MITTE])
    for L in g.ch.values():
        for i, (V, N, U, C, F) in enumerate(L):
            L[i] = (V - o, N, U, C, F)
    g.col = [(x, y - o[1], z - o[2]) for x, y, z in g.col]
    return g


def strahler():
    return []
