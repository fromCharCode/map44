"""Altmarkt 25, Eckhaus an der Wilsdruffer Straße (Teil des früheren Centrum-Warenhauses, 1950er Jahre), heute Kopf der Altmarkt-Galerie.

Beide Schauseiten sind aus Fotos entzerrt (Ostfront 2012er Frontalfoto, Nordfront Foto vom 25.06.2006), Höhen mit Laserdaten abgeglichen:
Hauptgesims 28,8, Brüstung 30,4, Giebelscheitel 32,1, Dachplatte 36,6 m. Angenommen: Läden hinter der Arkade, Süd- und Westseite,
Einzelheiten der Reliefs. Die Bildhauerarbeiten (Wappen mit Löwen, Schmuckfelder) sind vereinfachte eigene Formen ohne Inschrift.
"""
from amlib import *

MITTE = (463.0, 39.0)
INFO = info('am25.glb', MITTE, ao_weite=3.0, teilhoehe=9.0, notes='Ost- und Nordfront nach entzerrten Fotos, Höhen nach Laserdaten, Arkadenläden, Süd- und Westseite angenommen')
R = Riss((471.16, 55.76), (477.58, 27.8))
LE, LN = 28.69, 23.40
LAMPEN = []
U, KA, RA = .60, 4.95, 1.50                                                          # Boden, Kämpfer, Bogenradius
FELD_U, FELD = -.16, -.28                                                            # Rücksprung der Felder unten und oben
TP, TG = 1.16, 5.40                                                                  # Pfeilertiefe, Rückwand der Arkade
# Achsen: (Mitte, Feld von, Feld bis)
OST = [(4.295, 2.45, 6.15), (9.445, 7.65, 11.28), (14.345, 12.50, 16.19), (19.245, 17.41, 21.04), (24.395, 22.54, 26.24)]
NORD = [(4.10, 2.30, 5.90), (11.70, 7.35, 16.05), (19.30, 17.50, 21.10)]
NBOGEN = [4.10, 9.55, 13.85, 19.30]


def zug(felder_, L, tief):
    """Grundrisslinie einer Front mit vorstehenden Pfeilern, Ecken ausgespart"""
    P = []
    for _, a, b in felder_:
        P += [(a, 0), (a, tief), (b, tief), (b, 0)]
    return P


def umlauf(tief, ende=2.45):
    """Linienzug Süd (nur Eckpfeiler), Ost, Nord in Weltkoordinaten"""
    E, N = R.w, NW
    P = [SW.xz(SW.L - ende, 0)]
    P += [E.xz(0, 0)] + [E.xz(s, d) for s, d in zug(OST, LE, tief)] + [E.xz(LE, 0)]
    P += [N.xz(s, d) for s, d in zug(NORD, LN, tief)] + [N.xz(LN, 0)]
    return [tuple(p) for p in P]


NW = R.wand((LE, 0), (LE, LN))
SW = R.wand((0, 23.0), (0, 0))
WW = R.wand((LE, LN), (0, 23.0))


def pfeiler(g, w, L, F, y0, y1, d, mat='ASandstein'):
    """Pfeilervorlagen zwischen den Feldern samt schmaler Rücklage an den breiten Pfeilern"""
    S = [0] + [q for _, a, b in F for q in (a, b)] + [L]
    for i, (a, b) in enumerate(zip(S[::2], S[1::2])):
        g.rect(w, a, b, y0, y1, 0, mat, **ST)
        wangen(g, w, a, b, y0, y1, d, 0, mat, ('' if i == 0 else 'l') + ('' if b == L else 'r'), **ST)
        if b - a > 1.4 and not lmlib.GROB:                                           # Stufe an der Feldseite
            for q, s in ((a, 1), (b, -1)):
                if q in (0, L):
                    continue
                p0, p1 = sorted((q, q - s * .20))
                g.rect(w, p0, p1, y0, y1, d * .5, mat, **ST)
                wangen(g, w, p0, p1, y0, y1, d, d * .5, mat, 'l' if s > 0 else 'r', **ST)


def doppelfenster(g, w, c, y0, y1, d, zier=False):
    H = [(c - 1.07, c - .13, y0, y1), (c + .13, c + 1.07, y0, y1)]
    t = steinrahmen(g, w, c - 1.33, c + 1.33, y0 - .24, y1 + .27, H, d)
    for a, b, u, v in H:
        fluegel(g, w, a, b, u, v, t, 2, (.46,), 0)
    if not lmlib.GROB:
        kasten(g, w, c - 1.38, c + 1.38, y1 + .27, y1 + .33, d, d + .14, 'ASims', 'flrtb', **ST)
        kasten(g, w, c - 1.36, c + 1.36, y0 - .30, y0 - .22, d, d + .12, 'ASims', 'flrtb', **ST)


def tuerfenster(g, w, c, d, haube_):
    """bodentiefes Fenster des Hauptgeschosses: Mittelfeld mit Kopfstück und Verdachung, zwei schmale Seitenlichter, Eisengitter"""
    y0, y1 = 10.52, 14.02
    seiten_ = [(c - 1.32, c - .96, y0, y1), (c + .96, c + 1.32, y0, y1)]
    t = steinrahmen(g, w, c - 1.50, c + 1.50, y0 - .04, y1 + .14, seiten_ + [(c - .68, c + .68, y0, y1)], d, kante=False)
    for a, b, u, v in seiten_:
        fluegel(g, w, a, b, u, v, t, 1, (.60,), 0)
        gitter(g, w, a, b, y0, 11.55, d + .02)
    e = .34 if haube_ else .14                                                       # mittleres Feld steht bei den drei Mittelachsen als Kasten vor
    if not lmlib.FLACH:
        felder(g, w, c - .92, c + .92, y0 - .04, 14.48, [(c - .68, c + .68, y0, y1)], d + e, 'ASims')
        wangen(g, w, c - .92, c + .92, y0 - .04, 14.48, d + .05, d + e, 'ASims', 'lrt', **ST)
        leibung(g, w, c - .68, c + .68, y0, y1, d + e - .36, d + e, 'ASims', 'lrtb', **ST)
    fluegel(g, w, c - .68, c + .68, y0, y1, d + e - .34 if not lmlib.GROB else d + e + .02, 2, (.62,), 0)
    gitter(g, w, c - .68, c + .68, y0, 11.55, d + e - .03, 1)
    if lmlib.FLACH:
        return
    relief(g, w, c, 14.24, 1.05, .24, d + e + .03, int(c * 10))
    g.sweep('ASims', [(c - .92, d), (c - .92, d + e), (c + .92, d + e), (c + .92, d)], [(0, 14.46), (.05, 14.46), (.09, 14.54), (.24, 14.62), (.26, 14.70), (.26, 14.76), (-.25, 14.80)], w=w, **ST)
    if haube_:
        for q in (-1, 1):
            g.sweep('ASims', [(c + q * .80 - .09, 0), (c + q * .80 + .09, 0)], [(FELD_U, 9.60), (.02, 9.62), (.12, 9.72), (.14, 9.80), (.14, 9.92), (FELD_U, 9.92)], w=w, caps=True, **ST)
        kasten(g, w, c - 1.02, c + 1.02, 10.40, 10.56, d, d + e + .06, 'ASims', 'flrt', **ST)
        # geschweifte Bleihaube
        P = [(1.16, d + e + .22, 14.77), (1.02, d + e + .06, 14.86), (.88, d + e - .10, 15.10), (.82, d + e - .18, 15.36)]
        for (a, da, ya), (b, db, yb) in zip(P[:-1], P[1:]):
            f = lambda s, dd, y: (w.xz(s, dd)[0], y, w.xz(s, dd)[1])
            n = np.array([w.n[0][0], .8, w.n[0][1]])
            for q, nn in (([f(c - a, da, ya), f(c + a, da, ya), f(c + b, db, yb), f(c - b, db, yb)], n),
                          ([f(c - a, d, ya), f(c - a, da, ya), f(c - b, db, yb), f(c - b, d, yb)], np.array([-w.t[0][0], .6, -w.t[0][1]])),
                          ([f(c + a, da, ya), f(c + a, d, ya), f(c + b, d, yb), f(c + b, db, yb)], np.array([w.t[0][0], .6, w.t[0][1]]))):
                g.poly('ABlei', q, n=tuple(nn / np.linalg.norm(nn)), **N0)
        wangen(g, w, c - .82, c + .82, 14, 15.36, d, d + e - .18, 'ABlei', 't', **N0)


def attikafenster(g, w, c, d, n=3):
    y0, y1 = (24.62, 26.80) if n == 3 else (25.20, 26.80)
    gl, po = (.68, .25) if n == 3 else (.68, .27)
    b = n * gl + (n - 1) * po
    H = [(c - b / 2 + i * (gl + po), c - b / 2 + i * (gl + po) + gl, y0, y1) for i in range(n)]
    t = steinrahmen(g, w, c - b / 2 - .20, c + b / 2 + .20, y0 - .06, y1 + .22, H, d, tief=.20)
    for a, e, u, v in H:
        fluegel(g, w, a, e, u, v, t, 1, (), 0)
        if n == 3:
            gitter(g, w, a, e, y0, 25.30, d + .02)


def front(g, w, L, F, bogen_, mezz):
    """eine Schauseite: Arkade, Mezzanin, drei Geschosse, Attikageschoss"""
    N, u = len(F), -.6
    # Erdgeschoss
    for i, (c, a, b) in enumerate(F):
        B = [(q, RA, KA) for q in bogen_ if a < q < b]
        ops = []
        yb = 7.60
        bogenwand(g, w, a, b, u, yb, B, FELD_U)
        if c in mezz:
            H = [(c - .62, c - .10, 8.12, 9.42), (c + .10, c + .62, 8.12, 9.42)]
            felder(g, w, a, b, yb, 9.85, [(c - .76, c + .76, 7.90, 9.56)], FELD_U, 'ASandstein')
            t = steinrahmen(g, w, c - .76, c + .76, 7.90, 9.56, H, FELD_U, vor=.03, tief=.24, kante=False)
            for p, q, v0, v1 in H:
                fluegel(g, w, p, q, v0, v1, t, 1, (), 0)
            if not lmlib.GROB:
                kasten(g, w, c - .82, c + .82, 7.83, 7.92, FELD_U, FELD_U + .09, 'ASims', 'flrtb', **ST)
        else:
            felder(g, w, a, b, yb, 9.85, ops, FELD_U, 'ASandstein')
        for q, r, y in B:
            bogenrand(g, w, q, r, y, -TP, FELD_U)
            keilring(g, w, q, r + .22, y, FELD_U)
            pfeilerseiten(g, w, q, r, u, y, -TP, FELD_U)
    pfeiler(g, w, L, F, u, 9.85, FELD_U)
    # Rückseite der Pfeilerwand
    v = Wand([w.xz(L - TP + .0, -TP), w.xz(TP if w is not NW else TP, -TP)])
    l0 = L - TP
    bogenwand(g, v, 0, v.L, u, 7.0, [(l0 - q, RA, KA) for q in bogen_[::-1]], 0)
    # Granitsockel
    if not lmlib.FLACH:
        S = [0] + [q for c in bogen_ for q in (c - RA, c + RA)] + [L]
        for a, b in zip(S[::2], S[1::2]):
            e = .09
            kasten(g, w, a - (e if a > 0 else 0), b + (e if b < L else 0), u, 1.24, -TP - e, e + .02, 'AGranit', 'flrt', **ST)
            if not lmlib.GROB:                                                       # zweiter Stein nur unter den Pfeilervorlagen
                for p, q in zip([0] + [f[2] for f in F], [f[1] for f in F] + [L]):
                    if a - .3 < (p + q) / 2 < b + .3 and p >= a - .3 and q <= b + .5:
                        kasten(g, w, max(a, p) - (.03 if p > 0 else 0), min(b, q) + (.03 if q < L else 0), 1.24, 1.74, FELD_U, .045, 'AGranit', 'flrt', **ST)
    # Obergeschosse
    for i, (c, a, b) in enumerate(F):
        felder(g, w, a, b, 9.85, 27.75, OEFF[(w is NW, i)], FELD, 'APutz')
        if b - a > 6:
            attikafenster(g, w, c, FELD, 5)
        else:
            tuerfenster(g, w, c, FELD, w is R.w and 0 < i < N - 1)
            doppelfenster(g, w, c, 15.90, 18.50, FELD)
            doppelfenster(g, w, c, 20.15, 22.72, FELD)
            attikafenster(g, w, c, FELD)
            if w is R.w and 0 < i < N - 1:
                rosette(g, w, c, 19.35, .31, FELD)
        kragsteine(g, w, a + .1, b - .1, 27.42, 27.80, FELD, .55)
    pfeiler(g, w, L, F, 9.85, 27.75, FELD)
    # Fußgesimse der Pfeiler
    S = [0] + [q for _, a, b in F for q in (a, b)] + [L]
    for y in (11.50, 25.10):
        if lmlib.GROB:
            break
        for j, (a, b) in enumerate(zip(S[::2], S[1::2])):
            pth = ([(a, FELD)] if j else []) + [(a, 0), (b, 0)] + ([(b, FELD)] if b < L else [])
            g.sweep('ASims', pth, FUSS(y), w=w, **ST)
            strahlerkasten(g, w, (a + b) / 2, 10.53 if y < 20 else 24.58, .28)
            if y < 20:
                strahlerkasten(g, w, (a + b) / 2, 9.48, .12)
            x = w.xz((a + b) / 2, .50)
            LAMPEN.append(((x[0], 10.9 if y < 20 else 24.95, x[1]), 38.0))


# Öffnungen im Putz: die Steinrahmen sitzen davor, dahinter wird nur das Glasfeld ausgespart
OEFF = {}


def _oeff():
    if lmlib.FLACH:
        OEFF.update({(k, i): [] for k in (False, True) for i in range(5)})
        return
    for k, F in ((False, OST), (True, NORD)):
        for i, (c, a, b) in enumerate(F):
            if b - a > 6:
                b5 = 5 * .68 + 4 * .27
                OEFF[(k, i)] = [(c - b5 / 2, c + b5 / 2, 25.20, 26.80)]
            else:
                OEFF[(k, i)] = [(c - 1.32, c + 1.32, 10.52, 14.02), (c - 1.07, c + 1.07, 15.90, 18.50), (c - 1.07, c + 1.07, 20.15, 22.72), (c - 1.27, c + 1.27, 24.62, 26.80)]


def gesimse(g):
    P = umlauf(FELD_U)
    g.sweep('ASims', P, GURT(9.83), age=.55, ash=0)
    P = umlauf(FELD)
    g.sweep('ASims', P, GURT(23.90), age=.55, ash=0)
    K = [tuple(q) for q in (SW.xz(0, 0), SW.xz(SW.L, 0), R.w.xz(LE, 0), NW.xz(LN, 0), WW.xz(WW.L - .05, 0))]
    # Hauptgesims an den Seiten; unter dem Giebel liegt nur die niedrigere Hängeplatte mit der hellen Abdeckleiste
    g0, g1 = LE / 2 - 8.86, LE / 2 + 8.86
    g.sweep('ASims', K[:2] + [tuple(R.w.xz(g0, 0))], KRANZ(27.62), caps=True, age=.55, ash=0)
    g.sweep('ASims', [tuple(R.w.xz(g1, 0))] + K[2:4], KRANZ(27.62), caps=True, age=.55, ash=0)
    g.sweep('ASims', [(g0, 0), (g1, 0)], [(0, 27.62), (.06, 27.62), (.10, 27.80), (.40, 27.86), (.76, 27.90), (.76, 28.28), (.70, 28.33), (.60, 28.35), (.60, 28.42)], w=R.w, caps=False, age=.55, ash=0)
    g.sweep('ALeiste', [(g0 + 1.06, 0), (g1 - 1.06, 0)], [(.60, 28.38), (.66, 28.38), (.66, 28.53), (-.14, 28.56)], w=R.w, **N0)
    wangen(g, R.w, g0, g0 + 1.05, 28.0, 28.42, -.1, .62, 'ASims', 't', **ST)
    wangen(g, R.w, g1 - 1.05, g1, 28.0, 28.42, -.1, .62, 'ASims', 't', **ST)


def bruestung(g):
    """Attikabrüstung mit Postamenten, Schlitzen und den drei Eckaufsätzen"""
    y0, y1 = 28.78, 30.08
    def lauf(w, L, F, ecken=(True, True)):
        """F: Felder mit Schlitzen (von, bis, Zahl)"""
        x = 0.0
        for a, b, n in F + [(L, L, 0)]:
            if n < 0:                                                                # hier steht der Giebel
                x = b
                continue
            if a > x + .01:                                                          # Postament
                g.rect(w, x, a, y0, y1, 0, 'ASandstein', **ST)
                wangen(g, w, x, a, y0, y1, -.12, 0, 'ASandstein', ('l' if x > 0 else '') + ('r' if a < L else ''), **ST)
                v = Wand([w.xz(a, -.42), w.xz(x, -.42)])
                g.rect(v, 0, v.L, y0, y1, 0, 'ASandstein', **ST)
            if b > a:
                schlitzwand(g, w, a, b, y0, y1, n, -.10, br=.20)
            x = b
    lauf(R.w, LE, [(2.45, 5.75, 7), (5.75, 6.85, 0), (6.85, LE - 6.85, -1), (LE - 6.85, 22.94, 0), (22.94, 26.24, 7)])
    lauf(NW, LN, [(2.30, 5.90, 6), (7.35, 16.05, 16), (17.50, 21.10, 6)])
    lauf(SW, SW.L, [])
    g.sweep('ASims', [tuple(q) for q in (SW.xz(0, 0), SW.xz(SW.L, 0), R.w.xz(7.45, 0))], PLATTE(y1), age=.55, ash=0)
    g.sweep('ASims', [tuple(q) for q in (R.w.xz(LE - 7.45, 0), R.w.xz(LE, 0), NW.xz(LN, 0))], PLATTE(y1), age=.55, ash=0)
    for s, d in ((1.30, 1.30), (LE - 1.30, 1.30), (LE - 1.30, LN - 1.30)):
        r = .72
        Q = [R.p(s - r, d - r), R.p(s + r, d - r), R.p(s + r, d + r), R.p(s - r, d + r)]
        g.sweep('ABlei', Q, [(.32, 30.38), (.32, 30.44), (.16, 30.48), (.16, 30.56), (.02, 30.60)], closed=True, **N0)
        g.sweep('APutzHell', Q, [(0, 30.5), (0, 31.82)], closed=True, **ST)
        g.sweep('ASims', Q, [(0, 31.80), (.10, 31.86), (.12, 31.98), (-.10, 32.02), (-.14, 32.10), (-r + .02, 32.14)], closed=True, **ST)
        if not lmlib.GROB:
            for i in range(4):
                a, b = Q[i], Q[(i + 1) % 4]
                v = Wand([a, b])
                for q in ((.16, .20, 30.72, 31.66), (v.L - .20, v.L - .16, 30.72, 31.66), (.16, v.L - .16, 30.72, 30.76), (.16, v.L - .16, 31.62, 31.66)):
                    g.rect(v, *q, .006, 'ASims', **ST)


def loewe(g, w, c, q):
    """aufgerichteter Löwe neben dem Wappenschild, q = -1 links, 1 rechts; Lage nach dem Teleobjektivfoto, Form frei vereinfacht"""
    d = -.12

    def T(P, r):
        if not lmlib.GROB:                                                           # weiche Übergänge zwischen den Stützpunkten
            Q = np.array(lmlib.weich([(*p, a) for p, a in zip(P, r)], 3))
            P, r = Q[:, :3], np.maximum(Q[:, 3], .008)
        g.tube('AFigur', [(w.xz(c + q * u, d + z)[0], y, w.xz(c + q * u, d + z)[1]) for u, y, z in P], list(r), 6 if lmlib.GROB else 10, **ST)

    T([(3.42, 29.60, .04), (3.20, 29.66, .10), (2.85, 29.74, .12), (2.48, 29.88, .14), (2.20, 30.12, .16), (2.08, 30.46, .14)], [.20, .35, .31, .32, .38, .30])
    T([(3.28, 29.55, .16), (3.05, 29.18, .22), (3.33, 28.92, .20), (3.30, 28.72, .20), (3.02, 28.68, .22)], [.33, .24, .14, .10, .09])
    T([(2.98, 29.52, .10), (2.58, 29.26, .16), (2.50, 28.98, .16), (2.22, 28.74, .16), (1.98, 28.70, .18)], [.26, .19, .12, .10, .09])
    T([(2.25, 30.02, .24), (1.78, 29.95, .30), (1.42, 29.87, .30), (1.10, 29.85, .28)], [.22, .16, .12, .12])
    T([(2.12, 30.22, .22), (1.72, 30.18, .28), (1.46, 30.14, .28), (1.28, 30.34, .26)], [.20, .15, .11, .12])
    if lmlib.FLACH:
        return
    T([(3.46, 29.52, .06), (3.58, 29.72, .08), (3.36, 30.02, .08), (3.24, 30.30, .08), (3.36, 30.52, .08), (3.62, 30.56, .08)], [.07, .06, .055, .05, .06, .11])
    # Tuch und Voluten unter dem Löwen
    T([(4.38, 28.72, .03), (3.95, 28.98, .05), (3.55, 28.78, .06), (2.80, 28.64, .08), (2.05, 28.64, .08), (1.62, 28.84, .08), (1.28, 28.80, .08), (1.06, 28.98, .08), (1.22, 29.16, .07), (1.38, 29.04, .06)], [.05, .11, .10, .09, .09, .11, .09, .07, .06, .05])
    s, y = c + q * 2.10, 30.68
    g.scheibe(w, s, y, [(.48, d), (.45, d + .18), (.33, d + .32), (0, d + .37)], 16, 'AFigur', **ST)                # Mähne
    g.scheibe(w, s - q * .17, y - .02, [(.25, d + .22), (.22, d + .42), (.12, d + .49), (0, d + .50)], 12, 'AFigur', sq=(.95, 1.1), **ST)
    g.scheibe(w, s - q * .30, y - .10, [(.12, d + .30), (.10, d + .52), (0, d + .56)], 10, 'AFigur', sq=(1.1, .8), **ST)
    if not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        for i in range(16):
            a = math.pi * 2 * i / 16
            T([(2.10 + r * math.cos(a + v), y + r * math.sin(a + v), z) for r, v, z in ((.27, 0, .32), (.40, .16, .24), (.50, .05, .10), (.57, .16, .03))], [.05, .075, .06, .015])
        for u, v in ((1.83, 30.76), (1.99, 30.78)):
            g.scheibe(w, c + q * u, v, [(.035, d + .44), (0, d + .52)], 6, 'AFigur', **ST)
        for u, v in ((1.06, 29.80), (1.05, 29.88), (1.25, 30.40), (1.32, 30.42), (2.98, 28.66), (1.93, 28.68)):      # Tatzen
            T([(u + .05, v, .27), (u - .05, v - .02, .24)], [.05, .03])
        g.grp = vor


def giebel25(g):
    """Segmentgiebel über den drei Mittelachsen der Ostfront, Maße nach dem Teleobjektivfoto"""
    w, c = R.w, LE / 2
    y0, dick = 28.55, .92
    hi, fi = 7.80, 2.92                                                              # innere Bogenlinie: halbe Sehne und Stich
    r = (hi * hi + fi * fi) / (2 * fi)
    ym = y0 + fi - r
    a0 = math.asin(hi / r)
    n = 10 if lmlib.FLACH else 16 if lmlib.GROB else 40
    ra = r + dick
    aa = math.acos(min(1, (28.42 - ym) / ra))                                        # Fuß läuft bis auf das Gesims hinunter und ist dort waagerecht geschnitten
    A = np.linspace(-aa, aa, n + 1)
    if not lmlib.GROB:
        A = np.concatenate([np.linspace(-aa, -a0 + .03, 8), np.linspace(-a0 + .03, a0 - .03, n)[1:-1], np.linspace(a0 - .03, aa, 8)])
    pth = [(c + r * math.sin(a), ym + r * math.cos(a)) for a in A]
    pr = [(dick + .04, -.55), (dick + .02, .82), (dick - .05, .90), (dick - .13, .90), (dick - .19, .80), (dick - .30, .70), (dick - .36, .66), (dick - .58, .64), (dick - .62, .54), (.12, .50), (.08, .40), (0, .38), (0, -.14)]
    g.sweep('ASims', pth, pr, w=w, plane='v', age=.55, ash=0)
    V, *rest = g.ch[(g.grp, 'ASims')][-1]
    g.ch[(g.grp, 'ASims')][-1] = (np.column_stack([V[:, 0], np.maximum(V[:, 1], 28.42), V[:, 2]]), *rest)
    B = np.linspace(-a0, a0, n + 1)
    S = c + r * np.sin(B)
    g.between(w, S, np.full_like(S, y0 - .05), ym + r * np.cos(B), -.13, 'AGiebelfeld', **ST)
    B = np.linspace(-aa, aa, n + 1)
    S = c + ra * np.sin(B)
    h = float(S[-1] - c)
    v = Wand([w.xz(c + h, -.55), w.xz(c - h, -.55)])
    g.between(v, h - (S - c)[::-1], np.full_like(S, 28.42), (ym + ra * np.cos(B))[::-1], 0, 'ASandstein', **ST)
    # Wappenschild mit Rosetten und Löwen
    P = [(-.95, 30.82), (-.62, 30.74), (0, 30.80), (.62, 30.74), (.95, 30.82), (.97, 29.70), (.84, 29.16), (.50, 28.76), (0, 28.60), (-.50, 28.76), (-.84, 29.16), (-.97, 29.70)]
    P = [(c + s, y) for s, y in P]
    g.sweep('AFigur', P, [(0, -.14), (0, .16), (-.05, .20), (-.11, .20), (-.13, .15)], w=w, plane='v', closed=True, **ST)
    m = np.array(P)
    q = m + (np.array([c, 29.8]) - m) * .12
    V, N = w.map(q[:, 0], q[:, 1], np.full(len(q), .15), np.repeat([[0, 0, 1.0]], len(q), 0))
    g.add('AFigur', np.vstack([V, V.mean(0)]), np.vstack([N, N[:1]]), np.vstack([q, q.mean(0)]), [(i, (i + 1) % len(q), len(q)) for i in range(len(q))], **ST)
    if not lmlib.GROB:
        for i in range(4):                                                           # Zierreihen anstelle der Jahreszahlen
            for j in range(-2, 3):
                if abs(j) == 2:                                                      # Blätter am Rand
                    g.scheibe(w, c + j * .34, 30.50 - i * .36, [(.12, .15), (.07, .20), (0, .21)], 8, 'AFigur', sq=(1.2, .55), **ST)
                else:
                    g.scheibe(w, c + j * .30, 30.48 - i * .36, [(.12, .15), (.115, .18), (.07, .18), (.06, .16), (0, .16)], 10, 'AFigur', sq=(.75, 1.15), **ST)
        for x in (-.41, 0, .41):
            rosette(g, w, c + x, 31.04 - abs(x) * .08, .19, -.02, 'AFigur')
    for x in (-1, 1):
        loewe(g, w, c, x)


def erker(g):
    """Steinerker der Nordfront über drei Geschosse mit Balkonbrüstung"""
    a, b, t = 8.60, 14.80, 1.10
    c = (a + b) / 2
    F = R.wand((LE + t, a), (LE + t, b))
    SE = [R.wand((LE, a), (LE + t, a)), R.wand((LE + t, b), (LE, b))]
    y0, y1 = 10.45, 23.95
    G = [(10.62, 13.85, 11.60, .62), (15.50, 18.40, 15.88, .58), (19.75, 22.75, 20.08, .57)]
    m = F.L / 2
    H = [(m + (i - 1) * 1.64 - .51, m + (i - 1) * 1.64 + .51, u, o) for u, o, _, _ in G for i in range(3)]
    felder(g, F, 0, F.L, y0, y1, [] if lmlib.FLACH else H, 0, 'ASandstein')
    for (s0, s1, u, o), (_, _, gi, ri) in zip(H, [q for q in G for _ in range(3)]):
        if not lmlib.GROB:
            leibung(g, F, s0, s1, u, o, -.24, 0, 'ASandstein', 'lrtb', **ST)
        fluegel(g, F, s0, s1, u, o, .02 if lmlib.GROB else -.23, 2, (ri,), 0)
        gitter(g, F, s0, s1, u, gi, -.03, 1 if gi - u > .9 and abs(s0 + .51 - m) < .1 else 0)
    for i in range(3):
        relief(g, F, m + (i - 1) * 1.64, 14.72, 1.10, .66, .0, 40 + i)
        relief(g, F, m + (i - 1) * 1.64, 19.10, 1.10, .38, .0, 50 + i)
    if not lmlib.GROB:                                                               # Lisenen und Leisten der Vorderseite
        for s in (.42, F.L - .42):
            kasten(g, F, s - .07, s + .07, y0, 23.2, 0, .06, 'ASims', 'flr', **ST)
        for i in (-.5, .5):
            kasten(g, F, m + i * 1.64 - .10, m + i * 1.64 + .10, y0, 23.2, 0, .045, 'ASandstein', 'flr', **ST)
        for x in ((a, t), (b, t)):                                                   # Rundstab an den Ecken
            q = R.p(LE + x[1], x[0])
            g.lathe('ASims', q, [(.10, y0), (.10, 23.2)], 12, **ST)
    for w in SE:
        s = w.L / 2
        L3 = [(s - .19, s + .19, u, o) for u, o, _, _ in G]
        felder(g, w, 0, w.L, y0, y1, [] if lmlib.FLACH else L3, 0, 'ASandstein')
        for (p, q, u, o), (_, _, gi, ri) in zip(L3, G):
            if not lmlib.GROB:
                leibung(g, w, p, q, u, o, -.20, 0, 'ASandstein', 'lrtb', **ST)
            fluegel(g, w, p, q, u, o, .02 if lmlib.GROB else -.19, 1, (ri,), 0)
            gitter(g, w, p, q, u, gi, -.03)
    N = NW
    pth = [(a, 0), (a, t), (b, t), (b, 0)]
    unten = [(-.02, 9.72), (.10, 9.74), (.13, 9.86), (.30, 9.98), (.30, 10.12), (.42, 10.36), (.42, 10.46), (-.2, 10.50)]
    g.sweep('ASims', pth, unten, w=N, age=.55, ash=0)
    g.sweep('ASims', pth, [(0, 23.10), (.06, 23.12), (.10, 23.20), (.10, 23.26), (0, 23.30)], w=N, **ST)
    g.sweep('ASims', pth, [(0, 23.90), (.08, 23.94), (.12, 24.06), (.34, 24.14), (.36, 24.26), (.48, 24.44), (.48, 24.52), (-.3, 24.56)], w=N, age=.55, ash=0)
    f3 = lambda s, d, y: (N.xz(s, d)[0], y, N.xz(s, d)[1])
    g.poly('ASims', [f3(a, -.2, 9.72), f3(b, -.2, 9.72), f3(b, t, 9.72), f3(a, t, 9.72)], n=(0, -1, 0), **ST)
    g.poly('GDeck', [f3(a, -.2, 24.50), f3(b, -.2, 24.50), f3(b, t, 24.50), f3(a, t, 24.50)], n=(0, 1, 0), **ST)
    # Brüstung
    for w, n in ((SE[0], 3), (F, 18), (SE[1], 3)):
        schlitzwand(g, w, 0, w.L, 24.52, 25.10, n, -.02, .18, .15)
    g.sweep('ASims', pth, [(0, 25.08), (.06, 25.10), (.08, 25.16), (.08, 25.22), (-.26, 25.24), (-.26, 25.10), (-.18, 25.08)], w=N, **ST)
    # fünf Kragsteine
    if not lmlib.FLACH:
        for i in range(5):
            s = a + .32 + (b - a - .64) * i / 4
            g.sweep('ASims', [(s - .21, 0), (s + .21, 0)], [(FELD_U, 8.62), (.12, 8.66), (.34, 8.86), (.52, 9.14), (.80, 9.36), (1.02, 9.46), (1.06, 9.60), (1.06, 9.73), (FELD_U, 9.73)], w=N, caps=True, **ST)
    # Rundbild und Schmuckfeld am Mittelpfeiler
    rosette(g, N, 11.70, 7.45, .56, FELD_U)
    if not lmlib.GROB:
        for i in range(3):
            for j in range(2):
                relief(g, N, 11.70 + (j - .5) * .50, 2.65 + i * .82, .42, .70, FELD_U + .03, 70 + i * 2 + j)


def arkade25(g):
    """Laubengang hinter den Bögen: Gurtbögen, helle Decke, Läden und der Galerieeingang"""
    q = [(0, TP), (LE - TP, TP), (LE - TP, LN), (LE - TG, LN), (LE - TG, TG), (0, TG)]
    q0 = [(0, 0), (LE, 0), (LE, LN), (LE - TG, LN), (LE - TG, TG), (0, TG)]
    R.decke(g, 'APutzHell', q, 6.98, oben=False)
    R.decke(g, 'GPlatten', q0, U)
    for w in (R.w, NW, SW, WW):                                                      # Kante zum Gehweg
        g.rect(w, 0, w.L, -.4, U, .002, 'GPlatten', **ST)
    i1, i2 = R.wand((0, TG), (LE - TG, TG)), R.wand((LE - TG, TG), (LE - TG, LN))
    E = [(OST[i][0], i in (1, 2)) for i in range(4)]
    N = [(q - TG, False) for q in NBOGEN[1:]]
    for w, A, z in ((i1, E, 0), (i2, N, 1)):
        ops = [(c - 1.55, c + 1.55, U, 4.55) for c, _ in A]
        felder(g, w, 0, w.L, -.6, 7.0, ops, 0, 'ASandstein')
        for j, ((c, offen), o) in enumerate(zip(A, ops)):
            leibung(g, w, *o, -.25, 0, 'ASims', 'lrt', **ST)
            Y = [U, 2.95, 4.55]
            glasfeld(g, w, [o[0], c - .62, c + .62, o[1]], Y, -.22, (), 4, offen=(0, 1), mat='GRahmenS')
            if lmlib.GROB:
                continue
            raumkasten(g, w, o[0], o[1], U + .01, 4.5, -.2, -2.75 if not offen else -9.0, ('GIWand', 'GIWandG', 'GIWandR')[(j + z) % 3], 'GIBoden')
            p = w.xz(c, -1.5)
            LAMPEN.append(((p[0], 3.8, p[1]), 170.0))
            if not offen:
                for x in (-1.1, 1.1):
                    puppe(g, w, c + x, -.9, U + .02, kleid=('GKleid', 'GKleidB', 'GKleidR', 'GKleidH')[(j * 2 + z + int(x > 0)) % 4])
            for x in (-.10, .10):
                p = w.xz(c + x, -.14)
                g.tube('GChrom', [(p[0], U + .75, p[1]), (p[0], U + 1.6, p[1])], .016, 6, **N0)
    # Gurtbögen quer zum Gang in den Pfeilerachsen
    r = (TG - TP) / 2 - .32
    c = (TP + TG) / 2
    quer = [((s, TG), (s, TP)) for s in (6.9, 11.89, 16.8, 21.79)] + [((LE - TP, d), (LE - TG, d)) for d in (6.6, 11.70, 16.8)]
    for a, b in quer:
        a, b = np.array(a), np.array(b)
        t = (b - a) / np.linalg.norm(b - a)
        n = np.array([t[1], -t[0]]) * .30
        for x0, x1 in ((a - n, b - n), (b + n, a + n)):
            v = R.wand(tuple(x0), tuple(x1))
            k = v.L / 2
            if v.n[0] @ (np.array(R.p(*((a + b) / 2))) - np.array(v.xz(k))) > 0:
                v = R.wand(tuple(x1), tuple(x0))
            bogenwand(g, v, 0, v.L, -.6, 7.0, [(k, r, KA)], 0)
            if v.n[0] @ (np.array(v.xz(k)) - np.array(R.p(*((a + b) / 2)))) > 0 and x0 is not None and np.allclose(x0, a - n):
                bogenrand(g, v, k, r, KA, -.60, 0, .16, .03)
                pfeilerseiten(g, v, k, r, -.6, KA, -.60, 0)
    # offene Enden nach Süden und Westen
    if not lmlib.GROB:
        for s, d in [(c0, 3.3) for c0, _, _ in OST[:4]] + [(LE - 3.3, d0) for d0 in NBOGEN] + [(LE - 3.3, 1.9)]:
            p = R.p(s, d)
            leuchte(g, p[0], p[1], 6.98, .16, False, 'GILicht')
            LAMPEN.append(((p[0], 6.4, p[1]), 130.0))
    # Leuchtschrift in den beiden Eingangsbögen
    for i in (1, 2):
        m = OST[i][0]
        if not lmlib.GROB:
            for y in (4.12, 4.28, 5.14, 5.30):
                rohr(g, R.w, m - RA + .02, m + RA - .02, y, -.62, .022)
        galerie_schrift(g, R.w, m, 4.30, .56, -.56)


def seiten25(g):
    """Süd- und Westseite: Eckpfeiler, sonst glatter Putz; Bögen an den Enden des Laubengangs"""
    c = (TP + TG) / 2
    for w, L, m in ((SW, SW.L, SW.L - c), (WW, WW.L, c)):
        ecke_ = (L - 2.45, L) if w is SW else (0, 0)
        B = [(m, 1.75, 4.70)]
        bogenwand(g, w, 0, L, -.6, 7.4, B, 0 if w is SW else 0)
        bogenrand(g, w, m, 1.75, 4.70, -.6, 0)
        pfeilerseiten(g, w, m, 1.75, -.6, 4.70, -.6, 0)
        g.rect(w, 0, L, 7.4, 9.85, 0, 'ASandstein', **ST)
        y1 = 27.75 if w is SW else 30.40
        if w is SW:
            g.rect(w, 0, ecke_[0], 9.85, y1, -.10, 'APutz', **ST)
            g.rect(w, *ecke_, 9.85, y1, 0, 'ASandstein', **ST)
            wangen(g, w, *ecke_, 9.85, y1, -.10, 0, 'ASandstein', 'l', **ST)
            wangen(g, w, 0, L, 9.0, 9.85, -.12, 0, 'ASims', 't', **ST)
        else:
            H = [(s - .55, s + .55, y, y + 1.9) for s in (6.0, 11.5, 17.0) for y in (24.4, 27.4)]
            felder(g, w, 0, L, 9.85, y1, [] if lmlib.FLACH else H, 0, 'APutz')
            for a, b, u, o in H:
                if not lmlib.GROB:
                    leibung(g, w, a, b, u, o, -.18, 0, 'APutz', 'lrtb', **ST)
                fluegel(g, w, a, b, u, o, .02 if lmlib.GROB else -.17, 2, (.6,), 0)
            g.sweep('GKappe', [(0, 0), (L, 0)], [(0, y1 - .02), (.06, y1 - .02), (.06, y1 + .05), (-.45, y1 + .07)], w=w, smooth=False, **N0)


def dach25(g):
    q3 = lambda s, d, y: (R.p(s, d)[0], y, R.p(s, d)[1])
    R.decke(g, 'GRinne', [(.3, .3), (LE - .3, .3), (LE - .3, LN - .2), (.3, 23.0)], 30.05)
    a, b, c, d = 1.55, LE - 1.55, 1.50, 21.6
    A, B, C, D = 7.15, 21.45, 7.0, 15.95
    y0, y1 = 30.10, 36.55
    E = {'so': (a, c), 'no': (b, c), 'nw': (b, d), 'sw': (a, d)}
    I = {'so': (A, C), 'no': (B, C), 'nw': (B, D), 'sw': (A, D)}
    for p, q in (('so', 'no'), ('no', 'nw'), ('nw', 'sw'), ('sw', 'so')):
        schraege(g, 'AZiegel', [q3(*E[p], y0), q3(*E[q], y0), q3(*I[q], y1), q3(*I[p], y1)])
        if not lmlib.GROB:
            g.tube('GFirst', [q3(*E[p], y0 + .03), q3(*I[p], y1 + .03)], .12, 6, **N0)
    R.decke(g, 'GKies', [I[k] for k in ('so', 'no', 'nw', 'sw')], y1)
    g.sweep('GMetallDunkel', [R.p(*I[k]) for k in ('so', 'no', 'nw', 'sw')], [(-.02, y1 - .10), (.14, y1 - .08), (.14, y1 + .16), (-.12, y1 + .18), (-.12, y1)], closed=True, **N0)
    K = [(8.2, 8.9), (17.4, 8.9), (17.4, 14.2), (8.2, 14.2)]                          # Lamellenaufbau
    Q = [R.p(*k) for k in K]
    if lmlib.GROB:
        g.sweep('GMetallH', Q, [(0, y1), (0, 37.6)], closed=True, smooth=False, **N0)
    else:
        for i in range(5):
            y = y1 + .18 + i * .18
            g.sweep('GMetallH', Q, [(0, y), (.09, y + .02), (.09, y + .06), (0, y + .12)], closed=True, smooth=False, **N0)
        g.sweep('GMetallDunkel', Q, [(-.03, y1), (-.03, 37.55)], closed=True, smooth=False, **N0)
    R.decke(g, 'GMetallH', K, 37.58)
    K = [(4.2, 18.6), (18.6, 18.6), (18.6, 22.85), (4.2, 22.85)]                      # flacher Aufbau an der Westseite
    g.sweep('APutz', [R.p(*k) for k in K], [(0, 30.0), (0, 33.05)], closed=True, smooth=False, **ST)
    g.sweep('GKappe', [R.p(*k) for k in K], [(0, 33.0), (.06, 33.0), (.06, 33.12), (-.4, 33.14)], closed=True, smooth=False, **N0)
    R.decke(g, 'GKies', K, 33.06)


def bau():
    g = Geo()
    LAMPEN.clear()
    OEFF.clear()
    _oeff()
    front(g, R.w, LE, OST, [q[0] for q in OST], [q[0] for q in OST])
    front(g, NW, LN, NORD, NBOGEN, [4.10, 19.30])
    gesimse(g)
    bruestung(g)
    giebel25(g)
    erker(g)
    arkade25(g)
    seiten25(g)
    dach25(g)
    # Kollision: Kern hinter der Arkade, einzelne Pfeiler, geschlossener Körper darüber
    g.kol([R.p(*q) for q in ((0, TG), (LE - TG, TG), (LE - TG, LN), (0, 23.0))], -.6, 7.0)
    for A, f in (([q[0] for q in OST], lambda s, d: (s, d)), (NBOGEN, lambda s, d: (LE - d, s))):
        L = LE if A[0] == OST[0][0] else LN
        S = [0] + [q for c in A for q in (c - RA, c + RA)] + [L]
        for a, b in zip(S[::2], S[1::2]):
            Q = [f(a, 0), f(b, 0), f(b, TP), f(a, TP)]
            g.kol([R.p(*q) for q in Q], -.6, 7.0)
    g.kol([R.p(*q) for q in ((0, 0), (LE, 0), (LE, LN), (0, 23.0))], 6.9, 30.4)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
