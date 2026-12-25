"""Westseite des Altmarkts (Altmarkt 13 bis 24) und Seestraße 2 bis 8: gemeinsame Bauteile einer Achse.

Achsen und Höhen stammen aus drei gemeinsam ausgerichteten Fotos (Turm der Kreuzkirche, zwei Platzfotos), abgeglichen mit Kataster und
Laserdaten. Alle Achsen haben 3,72 m Abstand; Bogen, Fensterpaar und Wohnungsfenster stehen übereinander.
Tiefen (d, negativ ins Haus): Bogenwand 0 bis -0,62, Ladenfront -4,60, Putzfront über der Terrasse -4,10, Attika -5,95, First -11,6.
Angenommen: Ladeneinrichtungen, Reliefs neben den Hauseingängen (vereinfachte eigene Formen), Einzelheiten der Rückseite.
"""
import pflanzen
from amlib import *
import rellib

KNICK, NORD, SUED = (464.19, 78.40), (469.45, 55.36), (450.49, 199.31)
WB, WA = Wand([SUED, KNICK]), Wand([KNICK, NORD])                                    # südlicher und nördlicher Abschnitt
LB, LA = WB.L, WA.L
LAMPEN = []
# Der Stein der Westseite ist auf allen Fotos grauer als der von Altmarkt 25 und bekommt eigene Werkstoffe
STEIN = {'ASandstein': 'WSandstein', 'ASims': 'WSims'}

U, KA, RA, ACHSE = .70, 3.80, 1.48, 3.72                                             # Boden, Kämpfer, Bogenradius, Achsmaß
TW, TG, TP = -.62, -4.60, .45                                                        # Rückseite der Bogenwand, Ladenfront, Vorsprung der Portaljoche
DECKE = 5.60
GU, GO = 5.98, 9.98                                                                  # Unterkanten von Gurt und Terrassengesims
TERR = 10.40
TD, TA, DT, DF, DR, DN = -4.10, -5.95, -5.55, -11.60, -17.30, -22.0                  # Putzfront, Attika, Traufe, First, Rückwand, Anbau hinten
TRAUFE, FIRST = 26.85, 32.90
EIS = dict(age=.55, ash=0)

GURT_W = [(0, GU), (.10, GU + .01), (.15, GU + .06), (.18, GU + .08), (.18, GU + .15), (.12, GU + .19), (-.05, GU + .21)]
TERR_W = [(0, GO), (.05, GO), (.08, GO + .10), (.20, GO + .16), (.24, GO + .26), (.34, GO + .30), (.34, GO + .37)]
HAUPT = [(0, 23.40), (.05, 23.41), (.08, 23.50), (.20, 23.56), (.24, 23.66), (.38, 23.70), (.42, 23.80), (.42, 23.87), (-.3, 23.90)]


def f3(w, s, d, y):
    x, z = w.xz(s, d)
    return (float(x), float(y), float(z))


def naht(d):
    """Schnitt der beiden Wandfluchten in der Tiefe d: Lage auf WB und auf WA"""
    a, b = np.array(WB.xz(0, d)), np.array(WB.xz(LB, d))
    p, q = np.array(WA.xz(0, d)), np.array(WA.xz(LA, d))
    t, u = (b - a) / LB, (q - p) / LA
    k = np.linalg.solve(np.array([t, -u]).T, p - a)
    return float(k[0]), float(k[1])


class Zug:
    """Hausflucht über den Knick hinweg: S läuft von Süd nach Nord, ab LB auf dem nördlichen Abschnitt"""

    def __init__(self, s0, s1):
        self.s0, self.s1 = s0, s1

    def teile(self, d, s0=None, s1=None):
        """(Wand, von, bis) in der Tiefe d, am Knick auf Gehrung"""
        s0, s1 = self.s0 if s0 is None else s0, self.s1 if s1 is None else s1
        kb, ka = naht(d)
        out = []
        if s0 < LB - .5:
            out.append((WB, s0, min(s1, kb) if s1 < LB - .5 else kb))
        if s1 > LB + .5:
            out.append((WA, max(s0 - LB, ka) if s0 > LB + .5 else ka, s1 - LB))
        return out

    def pfad(self, D):
        """Punkte (S, d) in Weltkoordinaten; kreuzt eine Strecke den Knick, kommt die Ecke dazu"""
        P = []
        for i, (s, d) in enumerate(D):
            if i and D[i - 1][0] < LB - .5 and s > LB + .5:
                P.append(tuple(WB.xz(naht(d)[0], d)))
            P.append(tuple(WB.xz(s, d) if s <= LB else WA.xz(s - LB, d)))
        return P


def ort(S):
    return (WB, S) if S <= LB else (WA, S - LB)


# ---------------------------------------------------------------- Bogengang
def saeule(g, w, s, y0=-.6):
    """runde Säule mit quadratischem Kämpferstein; steht auf einer niedrigen Platte"""
    c = w.xz(s, TW / 2)
    if lmlib.FLACH:
        g.lathe('ASandstein', c, [(.29, U), (.29, KA)], 5, **ST)
        return
    if lmlib.GROB:
        g.lathe('ASandstein', c, [(.30, U), (.28, KA - .18)], 8, **ST)
    else:
        kasten(g, w, s - .37, s + .37, y0, U + .14, TW / 2 - .37, TW / 2 + .37, 'AGranit', 'flrt', **ST)
        v = Wand([w.xz(s + .37, TW / 2 - .37), w.xz(s - .37, TW / 2 - .37)])
        g.rect(v, 0, v.L, y0, U + .14, 0, 'AGranit', **ST)
        g.lathe('ASandstein', c, [(.345, U + .14), (.345, U + .19), (.325, U + .23), (.305, U + .25), (.305, U + .30), (.303, 1.9), (.290, KA - .50)], 24, **ST)
        g.lathe('ASims', c, [(.290, KA - .50), (.315, KA - .48), (.315, KA - .43), (.292, KA - .41), (.292, KA - .32), (.32, KA - .27), (.355, KA - .21), (.365, KA - .18)], 24, **ST)
    for v, L in ((w, 0), (Wand([w.xz(s + 1, TW), w.xz(s - 1, TW)]), 1)):                 # Platte ringsum
        m = s if not L else 1.0
        kasten(g, v, m - .38, m + .38, KA - .18, KA, TW / 2 - .08, .07, 'ASims', 'flrtb', **ST)


def bogenreihe(g, w, s0, s1, A):
    """Bögen auf Säulen zwischen zwei Portaljochen, A = Achsen; links und rechts Halbpfeiler"""
    B = [(c, RA, KA) for c in A]
    if lmlib.FLACH:                                                                  # Bogenfelder dunkel auf der Wand, dazwischen die Säulen
        g.rect(w, s0, s1, 5.05, GU, 0, 'ASandstein', **ST)
        S = [s0] + [(a + b) / 2 for a, b in zip(A[:-1], A[1:])] + [s1]
        for i, s in enumerate(S):
            e = .30 if 0 < i < len(S) - 1 else .37
            a, b = max(s0, s - e), min(s1, s + e)
            g.rect(w, a, b, -.4, 5.05, 0, 'ASandstein', **ST)
            for q, r in ((a, -1), (b, 1)):
                if s0 < q < s1:
                    x = np.array([q, q + r * .95]) if r > 0 else np.array([q - .95, q])
                    ya = np.array([4.0, 5.05]) if r > 0 else np.array([5.05, 4.0])
                    g.between(w, x, ya, np.full(2, 5.05), 0, 'ASandstein', **ST)
        return
    bogenwand(g, w, s0, s1, KA, GU, B, 0)
    v = Wand([w.xz(s1, TW), w.xz(s0, TW)])
    bogenwand(g, v, 0, v.L, KA, DECKE, [(s1 - c, RA, KA) for c in A[::-1]], 0)
    for c in A:
        bogenrand(g, w, c, RA, KA, TW, 0, .36, .045, 'ASims')
        bogenrand(g, v, s1 - c, RA, KA, -.04, 0, .20, .03, 'ASims')
    for a, b in zip(A[:-1], A[1:]):
        saeule(g, w, (a + b) / 2)
    for a, b, q in ((s0, A[0] - RA, 1), (A[-1] + RA, s1, -1)):                       # Halbpfeiler an den Portaljochen
        g.rect(w, a, b, -.6, KA, 0, 'ASandstein', **ST)
        g.rect(v, s1 - b, s1 - a, -.6, KA, 0, 'ASandstein', **ST)
        wangen(g, w, a, b, -.6, KA, TW, 0, 'ASandstein', 'r' if q > 0 else 'l', **ST)
        kasten(g, w, a - (.0 if q > 0 else .07), b + (.07 if q > 0 else 0), KA - .18, KA, TW - .07, .07, 'ASims', 'flrtb', **ST)
        if not lmlib.GROB:
            kasten(g, w, a - (.0 if q > 0 else .04), b + (.04 if q > 0 else 0), -.6, U + .30, TW - .04, .04, 'AGranit', 'flrt', **ST)


def lisene(g, w, s, br=.60, vor=.10):
    """Wandvorlage über der Säule bis zum Gurt, darüber zwischen den Fensterpaaren"""
    for a, b in ((KA, GU + .02), (GU + .17, GO + .02)):
        kasten(g, w, s - br / 2, s + br / 2, a, b, 0, vor, 'ASandstein', 'flr', **ST)


def fensterpaare(g, w, s0, s1, A):
    """Obergeschoss über den Bögen: je Achse zwei Fenster mit Steinpfosten"""
    y0, y1 = 6.95, 9.45
    H = [(c + q * .75 - .60, c + q * .75 + .60, y0, y1) for c in A for q in (-1, 1)]
    felder(g, w, s0, s1, GU + .1, GO + .1, [] if lmlib.FLACH else H, 0, 'ASandstein')
    for a, b, u, v in H:
        if lmlib.FLACH:
            g.scheibe_raum(w, a, b, u, v, .03, 0)
            continue
        if not lmlib.GROB:
            leibung(g, w, a, b, u, v, -.24, 0, 'ASims', 'lrtb', **ST)
        fluegel(g, w, a, b, u, v, .02 if lmlib.GROB else -.22, 1, (.76,), 0, rahmen=.085)
    if lmlib.GROB:
        return
    for c in A:                                                                      # Sohlbank
        kasten(g, w, c - 1.43, c + 1.43, y0 - .11, y0, 0, .07, 'ASims', 'flrtb', **ST)


def goldgitter(g, w, c, br, y0, h, d):
    """vergoldetes Gitter vor dem Portalfenster: Kreise, Voluten und ein glatter Schild in der Mitte"""
    if lmlib.GROB:
        if not lmlib.FLACH:
            g.rect(w, c - br / 2, c + br / 2, y0, y0 + h, d, 'AGoldF', **N0)
        return
    a, b = c - br / 2, c + br / 2
    for y in (y0, y0 + h):
        kasten(g, w, a, b, y - .018, y + .018, d - .018, d + .018, 'AGold', 'ftb')
    for s in (a, b, c - .27, c + .27):
        kasten(g, w, s - .016, s + .016, y0, y0 + h + .05, d - .016, d + .016, 'AGold', 'flrt')
        g.lathe('AGold', w.xz(s, d), [(.0, y0 + h + .04), (.030, y0 + h + .06), (.038, y0 + h + .09), (.026, y0 + h + .12), (0, y0 + h + .135)], 8, **N0)
    for s in (a, b):                                                                 # Halter zur Wand
        g.tube('AGold', [f3(w, s, d, y0 + h), f3(w, s, d - .22, y0 + h)], .012, 5, **N0)
        g.tube('AGold', [f3(w, s, d, y0 + .02), f3(w, s, d - .22, y0 + .02)], .012, 5, **N0)
    vor, g.grp = g.grp, 'nah'
    for m0, m1 in ((a, c - .27), (c + .27, b)):
        n = 5
        for i in range(1, n):
            s = m0 + (m1 - m0) * i / n
            g.tube('AGold', [f3(w, s, d, y0), f3(w, s, d, y0 + h)], .007, 4, **N0)
        for i in range(n):
            s = m0 + (m1 - m0) * (i + .5) / n
            r = (m1 - m0) / n * .40
            for y in (y0 + r * 1.3, y0 + h - r * 1.3):
                g.tube('AGold', [f3(w, s + r * math.cos(t), d, y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)], .007, 4, **N0)
    P = [(-.17, .16), (.17, .16), (.18, -.02), (.12, -.15), (0, -.23), (-.12, -.15), (-.18, -.02)]
    m = y0 + h * .56
    Q = [(c + x, m + y) for x, y in P]
    g.sweep('AGold', Q[::-1], [(0, d - .015), (0, d + .02), (-.02, d + .03), (-.03, d + .022)], w=w, plane='v', closed=True, **N0)
    g.poly('AGold', [f3(w, s, d + .022, y) for s, y in Q[::-1]], n=(w.n[0][0], 0, w.n[0][1]), **N0)
    for q in (-1, 1):                                                                # Voluten um den Schild
        g.tube('AGold', [f3(w, c + q * x, d, m + y) for x, y in ((.05, .25), (.15, .27), (.22, .20), (.21, .06), (.23, -.08), (.17, -.22), (.05, -.27))], .012, 5, **N0)
    g.grp = vor


def blume(g, w, s, y, r, d, mat='AGold'):
    """vergoldete Blüte in den runden Öffnungen der Brüstung"""
    if lmlib.FLACH:
        return
    if lmlib.GROB:
        g.scheibe(w, s, y, [(r * .6, d), (0, d + .02)], 6, mat, **N0)
        return
    vor, g.grp = g.grp, 'nah'
    for i in range(6):
        a = math.pi * i / 3 + .52
        g.scheibe(w, s + r * .50 * math.cos(a), y + r * .50 * math.sin(a), [(r * .27, d), (r * .20, d + .02), (0, d + .012)], 8, mat, **N0)
        g.tube(mat, [f3(w, s + r * q * math.cos(a), d, y + r * q * math.sin(a)) for q in (.7, 1.0)], .010, 4, **N0)
    g.scheibe(w, s, y, [(r * .24, d), (r * .18, d + .035), (0, d + .04)], 10, mat, **N0)
    g.grp = vor


def portaljoch(g, w, sl, sr, c, r=1.42, pw=.90, tuer=True, hinten=0.0, saat=0, knick=0.0):
    """vorspringendes Joch über dem Hauseingang: Bogen, bodentiefes Fenster mit Goldgitter, Steinbrüstung mit runden Öffnungen"""
    a, b, D = sl + pw, sr - pw, TP
    e = D + .10
    # Untergeschoss
    if lmlib.FLACH:
        g.rect(w, sl, a, -.4, GO, e, 'ASandstein', **ST)
        g.rect(w, b, sr, -.4, GO, e, 'ASandstein', **ST)
        g.rect(w, a, b, 5.0, GO, D, 'ASandstein', **ST)
        for q, t in ((a, 1), (b, -1)):
            p = sorted((q, q + t * .37))
            g.rect(w, *p, -.4, 5.0, D, 'ASandstein', **ST)
    else:
        bogenwand(g, w, a, b, -.6, GU + .05, [(c, r, KA)], D)
        bogenrand(g, w, c, r, KA, TW, D, .36, .045, 'ASims')
        pfeilerseiten(g, w, c, r, -.6, KA, TW, D, 'ASims', .18)
        v = Wand([w.xz(sr, TW), w.xz(sl - knick, TW)])
        bogenwand(g, v, 0, v.L, -.6, DECKE, [(sr - c, r, KA)], 0)
        for q0, q1, k in ((sl, a, 'flr'), (b, sr, 'flr')):
            kasten(g, w, q0, q1, -.6, GU + .02, D, e, 'ASandstein', k, **ST)
            kasten(g, w, q0, q1, GU + .17, GO + .02, D, e, 'ASandstein', k, **ST)
            if not lmlib.GROB:
                kasten(g, w, q0 - .03, q1 + .03, -.6, U + .26, D, e + .03, 'AGranit', 'flrt', **ST)
        felder(g, w, a, b, GU + .1, GO + .1, [(c - 1.0, c + 1.0, 6.28, 9.60)], D, 'ASandstein')
    wangen(g, w, sl, sr, -.6, GO + .1, -.3 + hinten, D, 'ASandstein', 'lr', **ST)
    # bodentiefes Fenster in Steinrahmen mit Ohren
    S = [c - 1.0, c - .56, c + .56, c + 1.0]
    if lmlib.GROB:
        g.scheibe_raum(w, c - 1.0, c + 1.0, 6.28, 9.60, D + .02, 0)
        if not lmlib.FLACH:
            for s in S[1:3]:
                g.rect(w, s - .05, s + .05, 6.28, 9.60, D + .05, 'AHolz', **N0)
    else:
        leibung(g, w, c - 1.0, c + 1.0, 6.28, 9.60, D - .30, D + .06, 'ASims', 'lrtb', **ST)
        for i, (p, q) in enumerate(zip(S[:-1], S[1:])):
            fluegel(g, w, p, q, 6.28, 9.60, D - .28, 1, (.80,), 0, rahmen=.07)
        P = [(c - 1.0, 6.20), (c - 1.0, 9.60), (c + 1.0, 9.60), (c + 1.0, 6.20)]
        g.sweep('ASims', P, [(.26, D), (.26, D + .05), (.24, D + .06), (.05, D + .06), (.03, D + .04), (0, D + .04)], w=w, plane='v', caps=True, **ST)
        for q in (-1, 1):
            p = sorted((c + q * 1.24, c + q * 1.40))
            kasten(g, w, *p, 9.20, 9.90, D, D + .06, 'ASims', 'flrtb', **ST)
        kasten(g, w, c - 1.24, c + 1.24, 9.84, 9.90, D, D + .06, 'ASims', 'ftb', **ST)
    goldgitter(g, w, c, 2.16, GU + .24, .66, D + .22)
    # Steinbrüstung der Terrasse
    y0, y1 = TERR, 11.62
    M = [c + (i - 2) * .66 for i in range(5)]
    q0, q1 = c - 1.70, c + 1.70
    dv, dr = D + .02, D - .34
    if lmlib.GROB:
        g.rect(w, q0, q1, y0, y1, dv, 'ASimsDunkel', **ST)
        if not lmlib.FLACH:
            for s in M:
                g.scheibe(w, s, 11.12, [(.20, dv + .01), (0, dv + .012)], 8, 'ADunkel', **N0)
    else:
        L = [lmlib.Op(s, .40, 10.92, 11.32, 'oval', n=16) for s in M]
        g.panel(w, q0, q1, y0, y1, L, d=dv, mat='ASimsDunkel', **ST)
        v = Wand([w.xz(q1, dr), w.xz(q0, dr)])
        g.panel(v, 0, v.L, y0, y1, [lmlib.Op(q1 - s, .40, 10.92, 11.32, 'oval', n=16) for s in M[::-1]], d=0, mat='ASimsDunkel', **ST)
        for s, o in zip(M, L):
            P = [(s + .20 * math.cos(t), 11.12 + .20 * math.sin(t)) for t in np.linspace(math.pi, -math.pi, 17)[:-1]]
            g.sweep('ASimsDunkel', P, [(.055, dv), (.055, dv + .03), (.01, dv + .035), (0, dv + .02), (0, dr)], w=w, plane='v', closed=True, **ST)
            blume(g, w, s, 11.12, .19, D - .12)
        kasten(g, w, q0, q1, y0, y0 + .20, dv, dv + .05, 'ASimsDunkel', 'ftb', **ST)
    for p, q in ((sl - .02, q0), (q1, sr + .02)):                                    # Endblöcke
        kasten(g, w, p, q, y0 - .02, y1 + .05, D - .52, e, 'ASimsDunkel', 'flrt', **ST)
        v = Wand([w.xz(q, D - .52), w.xz(p, D - .52)])
        g.rect(v, 0, v.L, y0, y1 + .05, 0, 'ASimsDunkel', **ST)
    P = [(sl - .02, D - .52), (sl - .02, e), (q0, e), (q0, dv), (q1, dv), (q1, e), (sr + .02, e), (sr + .02, D - .52)]
    g.sweep('ASimsDunkel', P, [(0, y1), (.04, y1 + .02), (.10, y1 + .07), (.10, y1 + .16), (-.05, y1 + .19), (-.44, y1 + .19), (-.44, y1)], w=w, **EIS)
    # Hauseingang im Gang
    if tuer and not lmlib.FLACH:
        hauseingang(g, w, sl, sr, c, saat)


def terrassengitter(g, w, s0, s1, S, d=-.14):
    """Geländer der Terrasse: dunkle Steinpfeiler über den Säulen, dazwischen Rautengitter mit vergoldetem Rundschild"""
    y0, y1 = TERR + .12, TERR + 1.03
    for s in S:
        e = .31
        kasten(g, w, s - e, s + e, TERR - .02, 11.55, d - .30, d + .20, 'ASimsDunkel', 'flrt', **ST)
        v = Wand([w.xz(s + e, d - .30), w.xz(s - e, d - .30)])
        g.rect(v, 0, v.L, TERR, 11.55, 0, 'ASimsDunkel', **ST)
        if not lmlib.GROB:
            Q = [(s - e, d - .30), (s - e, d + .20), (s + e, d + .20), (s + e, d - .30)]
            g.sweep('ASimsDunkel', Q, [(0, 11.53), (.05, 11.56), (.07, 11.60), (.07, 11.66), (-.06, 11.70), (-.249, 11.74)], w=w, closed=True, **EIS)
    X = [s0] + [q for s in S for q in (s - .31, s + .31)] + [s1]
    for a, b in zip(X[::2], X[1::2]):
        if b - a < .4:
            continue
        if lmlib.GROB:
            g.rect(w, a, b, y0, y1, d, 'AGitterF', **N0)
            if not lmlib.FLACH:
                g.rect(w, a, b, y1 - .06, y1, d + .01, 'AEisen', **N0)
                g.scheibe(w, (a + b) / 2, (y0 + y1) / 2, [(.26, d + .02), (0, d + .03)], 8, 'AGold', **N0)
            continue
        m, h = (a + b) / 2, y1 - y0
        for y in (y0, y1):
            kasten(g, w, a, b, y - .020, y + .020, d - .020, d + .020, 'AEisen', 'ftb')
        zier = b - a > 1.6
        E = [(a, m - .33), (m + .33, b)] if zier else [(a, b)]
        for s in ([m - .33, m + .33] if zier else []):
            kasten(g, w, s - .016, s + .016, y0, y1, d - .016, d + .016, 'AEisen', 'flr')
        vor, g.grp = g.grp, 'nah'
        for p, q in E:                                                               # Rauten: zwei Scharen schräger Stäbe, am Rahmen gekappt
            n = max(2, int(round((q - p) / .19)))
            t = (q - p) / n
            k = h / max(1, round(h / (t * 1.15))) / t                                # Steigung, damit die Rauten oben und unten aufgehen
            for i in range(-int(h / (k * t)) - 1, n + 1):
                for r in (1, -1):
                    s = p + i * t if r > 0 else q - i * t
                    u0, u1 = 0.0, h / k
                    x0, x1 = s, s + r * u1
                    lo, hi = (max(p, x0), min(q, x1)) if r > 0 else (min(q, x0), max(p, x1))
                    if (hi - lo) * r < .02:
                        continue
                    g.tube('AEisen', [f3(w, lo, d + r * .004, y0 + abs(lo - x0) * k), f3(w, hi, d + r * .004, y0 + abs(hi - x0) * k)], .0065, 4, **N0)
        if zier:                                                                     # Rundschild: Kranz, Strahlen, Scheibe
            ym = (y0 + y1) / 2
            for rr, t in ((.27, .013), (.205, .009)):
                g.tube('AGold', [f3(w, m + rr * math.cos(x), d + .01, ym + rr * math.sin(x)) for x in np.linspace(0, 2 * math.pi, 21)], t, 5, **N0)
            for i in range(12):
                x = math.pi * i / 6
                g.tube('AGold', [f3(w, m + q * math.cos(x), d + .01, ym + q * math.sin(x)) for q in (.27, .325 if i % 3 else .40)], .010, 4, **N0)
            g.scheibe(w, m, ym, [(.15, d - .01), (.15, d + .015), (.11, d + .03), (.05, d + .025), (0, d + .045)], 14, 'AGold', **N0)
            v = Wand([w.xz(m + 1, d), w.xz(m - 1, d)])
            g.scheibe(v, 1, ym, [(.15, .01), (0, .02)], 14, 'AGold', **N0)
            for q in (-1, 1):
                for r in (-1, 1):
                    g.tube('AEisen', [f3(w, m + q * .33, d, ym + r * h / 2), f3(w, m + q * .19, d, ym + r * .19)], .008, 4, **N0)
        g.grp = vor


# ---------------------------------------------------------------- Laubengang
def hochrelief(g, w, s, y0, y1, br, d, saat=0):
    """hohes Relief neben dem Hauseingang: Blüten, Ähren und zwei Erntefiguren, eigener Entwurf; steht auf dem Stein vor der Wand"""
    m = 'ARelief'
    kasten(g, w, s - br / 2 - .03, s + br / 2 + .03, y0 - .03, y1 + .03, d, d + .03, m, 'flrtb', **ST)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    rellib.erntefeld(saat, br, y1 - y0).netz(g, w, s, y0, d + .03, mat=m)
    g.grp = vor


def hauseingang(g, w, sl, sr, c, saat=0):
    """Eingang zu den Wohnungen: Holztür mit Oberlicht in schräger Steinlaibung, daneben zwei hohe Reliefs"""
    d, y1, h, t = TG, 4.70, 1.30, .55                                                # halbe Türbreite, Tiefe der Nische
    g_a = 1.62                                                                       # Vorderkante der schrägen Laibung
    felder(g, w, sl, sr, -.6, DECKE, [(c - g_a, c + g_a, U, y1 + .10)], d, 'ASandstein')
    f = lambda s, dd, y: f3(w, s, dd, y)
    v = [Wand([w.xz(c - g_a, d), w.xz(c - h, d - t)]), Wand([w.xz(c + h, d - t), w.xz(c + g_a, d)])]
    for k in v:
        g.rect(k, 0, k.L, U, y1 + .1, 0, 'ASandstein', **ST)
    n = np.array([w.n[0][0] * .3, -1, w.n[0][1] * .3])
    g.poly('ASims', [f(c - g_a, d, y1 + .1), f(c + g_a, d, y1 + .1), f(c + h, d - t, y1), f(c - h, d - t, y1)], n=tuple(n / np.linalg.norm(n)), **ST)
    w2, m = w, 'AHolzRot'
    e = d - t
    if lmlib.GROB:
        g.rect(w, c - h, c + h, U, y1, e, m, **N0)
        g.scheibe_raum(w, c - .55, c + .55, 1.7, 4.55, e + .02, 2)
        return
    g.poly('GPlatten', [f(c - g_a, d, U), f(c + g_a, d, U), f(c + h, e, U), f(c - h, e, U)], n=(0, 1, 0), **ST)
    ym = 3.18                                                                        # Kämpfer
    for p, q, u, o in ((-h, -h + .11, U, y1), (h - .11, h, U, y1), (-h, h, y1 - .11, y1), (-h, h, ym - .07, ym + .07), (-.66, -.55, U, y1), (.55, .66, U, y1)):
        kasten(g, w, c + p, c + q, u, o, e, e + .13, m, 'flrtb')
    F = [(-h + .11, -.66), (-.55, .55), (.66, h - .11)]
    for i, (p, q) in enumerate(F):
        g.scheibe_raum(w, c + p, c + q, ym + .07, y1 - .11, e + .05, 2)
        if i != 1:                                                                   # Seitenfelder: oben Glas, unten Füllung
            g.scheibe_raum(w, c + p, c + q, 1.62, ym - .07, e + .05, 2)
            g.scheibe_raum(w, c + p, c + q, .98, 1.50, e + .05, 2)
            kasten(g, w, c + p, c + q, 1.50, 1.62, e, e + .10, m, 'ftb')
            kasten(g, w, c + p, c + q, U, .98, e, e + .09, m, 'ft')
    # Türblatt mit Eisengitter
    for p, q, u, o in ((-.55, -.42, U + .02, ym - .07), (.42, .55, U + .02, ym - .07), (-.42, .42, ym - .22, ym - .07), (-.42, .42, 1.38, 1.52), (-.42, .42, U + .02, .92)):
        kasten(g, w, c + p, c + q, u, o, e, e + .09, m, 'flrtb')
    g.scheibe_raum(w, c - .42, c + .42, 1.52, ym - .22, e + .03, 2)
    g.scheibe_raum(w, c - .42, c + .42, .92, 1.38, e + .03, 2)
    kasten(g, w, c - .55, c + .55, U + .02, U + .16, e + .09, e + .10, 'GMetallDunkel', 'ft')
    vor, g.grp = g.grp, 'nah'
    for u, o in ((1.52, ym - .22), (.92, 1.38)):
        n = max(1, int(round((o - u) / .21)))
        for i in range(5):                                                           # gewellte Stäbe, zusammen ein Netz aus Vierpässen
            s = c - .42 + .84 * i / 4
            P = [f(min(c + .42, max(c - .42, s + (.052 if (k // 2 + i) % 2 else -.052) * (k % 2))), e + .07, u + (o - u) * k / (2 * n)) for k in range(2 * n + 1)]
            g.tube('AEisen', P, .008, 4, **N0)
        for k in range(1, n):
            y = u + (o - u) * k / n
            g.tube('AEisen', [f(c - .42, e + .07, y), f(c + .42, e + .07, y)], .005, 4, **N0)
    g.tube('AMessing', [f(c - .47, e + .15, 1.66), f(c - .47, e + .15, 2.02)], .014, 6, **N0)
    kasten(g, w, c + h + .42 - .09, c + h + .42 + .09, 1.80, 2.15, d - .02, d + .02, 'GMetallDunkel', 'flrtb')
    g.grp = vor
    for i, q in enumerate((-1, 1)):
        m = c + q * (g_a + .16 + .36)
        if sl + .4 < m < sr - .4:
            kasten(g, w, m - .42, m + .42, -.6, 1.48, d, d + .05, 'ASandstein', 'flrt', **ST)
            hochrelief(g, w, m, 1.56, 4.42, .70, d + .012, saat * 2 + i)
    kasten(g, w, c - .5, c - .32, 4.86, 5.08, d, d + .16, 'GMetallDunkel', 'flrtb')
    LAMPEN.append((f(c, d + .6, 4.6), 90.0))


def ladenraum(g, w, s0, s1, art, saat, U=U, vorn=TG - .34, tiefe=3.86, oben=4.98, offen=(False, False)):
    """Verkaufsraum hinter dem Schaufenster; art: mode, buch, cafe, waren. U: Boden, vorn: Tiefe der Scheibe"""
    z = random.Random(saat)
    d0, d1 = vorn, vorn - tiefe
    raumkasten(g, w, s0, s1, U + .01, oben, d0, d1, dict(mode='GIWand', buch='GIWandG', cafe='GIWandR', waren='GIWandB')[art], 'GIBoden', offen=offen)
    b = s1 - s0
    if art == 'cafe':
        for i in range(max(1, int(b / 1.7))):
            s = s0 + b * (i + .5) / max(1, int(b / 1.7))
            for dd in (d0 - .8, d0 - 2.3):
                p = w.xz(s + z.uniform(-.1, .1), dd)
                g.lathe('GRahmenD', p, [(.22, U + .01), (.22, U + .03), (.03, U + .05), (.03, U + .72)], 8, **N0)
                g.lathe('GIRegal', p, [(.36, U + .72), (.36, U + .75), (0, U + .752)], 14, **N0)
                for q in (-.62, .62):
                    kasten(g, w, s + q - .20, s + q + .20, U + .42, U + .47, dd - .2, dd + .2, 'GIRegal', 'flrt')
                    kasten(g, w, s + q * 1.33 - .02, s + q * 1.33 + .02, U + .44, U + .88, dd - .2, dd + .2, 'GIRegal', 'flrt')
            p = f3(w, s, d0 - .8, 3.2)
            g.tube('GRahmenD', [p, (p[0], oben - .03, p[2])], .008, 4, **N0)
            g.lathe('GILicht', (p[0], p[2]), [(0, 2.98), (.09, 3.02), (.12, 3.12), (.07, 3.22), (0, 3.24)], 10, **N0)
        kasten(g, w, s0 + .3, s1 - .3, U, U + 1.08, d1 + .5, d1 + 1.1, 'GIRegal', 'flrt')
        return
    n = max(1, int((b - .2) / 1.1))
    for i in range(n):                                                               # Wandregale mit Ware
        a = s0 + .1 + (b - .2) * i / n
        e = a + (b - .2) / n - .06
        kasten(g, w, a, e, U, U + 2.5, d1 + .02, d1 + .40, 'GIRegal', 'lrt')
        for k in range(5):
            y = U + .25 + .46 * k
            kasten(g, w, a, e, y - .03, y, d1 + .02, d1 + .42, 'GIRegal', 'ft')
            x = a + .04
            while x < e - .1:
                v = z.uniform(.05, .10) if art == 'buch' else z.uniform(.14, .30)
                h = z.uniform(.24, .34) if art == 'buch' else z.uniform(.10, .30)
                if z.random() < .88:
                    kasten(g, w, x, min(e, x + v - .008), y, y + h, d1 + .08, d1 + .36, z.choice(['GKleid', 'GKleidR', 'GKleidB', 'GKleidH', 'GISockel']), 'ft')
                x += v
    kasten(g, w, s0 + .2, s1 - .2, U + .01, U + .52, d0 - 1.1, d0 - .22, 'GISockel', 'flrt')
    if art == 'mode':
        k = max(2, int(b / 1.0))
        for i in range(k):
            puppe(g, w, s0 + b * (i + .5) / k + z.uniform(-.1, .1), d0 - .62, U + .52, kleid=z.choice(['GKleid', 'GKleidR', 'GKleidH', 'GKleidB']))
    else:
        x = s0 + .35
        while x < s1 - .5:
            v, h = z.uniform(.22, .42), z.uniform(.12, .55) if art == 'waren' else .30
            kasten(g, w, x, x + v, U + .52, U + .52 + h, d0 - .85, d0 - .48, z.choice(['GKleid', 'GKleidR', 'GKleidB', 'GKleidH', 'GIRegal']), 'flrt')
            if art == 'buch':                                                        # schräg gestellte Bände
                kasten(g, w, x + .02, x + v - .02, U + .82, U + 1.10, d0 - .60, d0 - .57, z.choice(['GKleidR', 'GKleidB', 'GKleidH']), 'flrt')
            x += v + z.uniform(.12, .3)


def ladenfront(g, w, s0, s1, A, laeden):
    """Rückwand des Bogengangs mit Schaufenstern zwischen Steinpfeilern; laeden: Achsnummer -> (Art, Text, Tür)"""
    d, y0, y1, h = TG, U + .55, 4.95, 1.38
    if lmlib.FLACH:
        g.rect(w, s0, s1, U, 5.1, d, 'ADunkel', **N0)
        for c in A:
            g.scheibe_raum(w, c - h, c + h, U + .2, y1, d + .03, 4)
        return
    ops = [(c - h, c + h, U if laeden[i][2] else y0, y1) for i, c in enumerate(A)]
    felder(g, w, s0, s1, -.6, DECKE, ops, d, 'ASandstein')
    for i, (c, (a, b, u, o)) in enumerate(zip(A, ops)):
        art, text, tuer = laeden[i]
        if lmlib.GROB:
            g.scheibe_raum(w, a, b, u, o, d + .02, 4)
            continue
        leibung(g, w, a, b, u, o, d - .30, d, 'ASims', 'lrtb', **ST)
        S = [a, c - .56, c + .56, b]
        Y = [u, 3.55, o]
        glasfeld(g, w, S, Y, d - .24, (), 4, offen=(0, 1), mat='GRahmenS')
        ladenraum(g, w, a + .02, b - .02, art, int(c * 10))
        LAMPEN.append((f3(w, c, d - 1.7, 4.2), 175.0))
        if tuer:                                                                     # Tür im mittleren Feld
            for x in (-.045, .045):
                kasten(g, w, c + x - .02, c + x + .02, U, 3.52, d - .27, d - .19, 'GRahmenS', 'flr')
                p = w.xz(c + x * 3.2, d - .14)
                g.tube('GChrom', [(p[0], U + .8, p[1]), (p[0], U + 1.7, p[1])], .015, 6, **N0)
            kasten(g, w, a, b, U, U + .12, d - .28, d - .18, 'GRahmenS', 'ft')
        else:
            kasten(g, w, a, b, -.6, y0, d - .02, d + .06, 'AGranit', 'flrt', **ST)
        if text:
            k = sum(ABC[q][0] + .24 for q in text) - .24
            e = min(.34, (b - a) * .72 / k)
            for q, m in ((0, 'GSchriftRand'), (.03, 'GSchriftWeiss')):
                schrift(g, w, c, 4.06, e, text, d - .15 + q, m, dick=.20 if q else .25)
    if lmlib.GROB:
        return
    P = [(a + b) / 2 for a, b in zip(A[:-1], A[1:])]
    for s in P:                                                                      # Wandpfeiler gegenüber den Säulen
        kasten(g, w, s - .29, s + .29, U, DECKE - .28, d, d + .17, 'ASandstein', 'flr', **ST)
        kasten(g, w, s - .33, s + .33, -.6, U + .82, d, d + .22, 'AGranit', 'flrt', **ST)
    for a, b in ((s0, A[0] - h), (A[-1] + h, s1)):
        kasten(g, w, a, b, -.6, U + .82, d, d + .05, 'AGranit', 'ft', **ST)


def gangdecke(g, w, s0, s1, S, A):
    """Balken und Schalenleuchten der Gangdecke; S = Säulenachsen, A = Leuchten in den Feldern"""
    if lmlib.FLACH:
        return
    if lmlib.GROB:
        return
    for s in S:
        kasten(g, w, s - .19, s + .19, DECKE - .28, DECKE, TG, TW, 'APutzHell', 'lrb', **ST)
    for c in A:
        p = w.xz(c, (TW + TG) / 2)
        g.lathe('APutzHell', p, [(.045, DECKE - .02), (.045, DECKE - .10), (.10, DECKE - .13), (.25, DECKE - .10), (.27, DECKE - .07)][::-1], 20, **ST)
        g.lathe('GILicht', p, [(0, DECKE - .155), (.08, DECKE - .15), (.17, DECKE - .125), (.235, DECKE - .105)], 20, **N0)
        LAMPEN.append(((p[0], DECKE - .5, p[1]), 120.0))


def gangboden(g, zug, s0, s1):
    for w, a, b in zug.teile(0, s0, s1):
        q0, q1 = (s0, naht(TG)[0]) if w is WB else (naht(TG)[1], s1 - LB)
        if w is WB and s1 < LB:
            q1 = s1
        if w is WA and s0 > LB:
            q0 = s0 - LB
        g.poly('GPlatten', [f3(w, a, 0, U), f3(w, b, 0, U), f3(w, q1, TG, U), f3(w, q0, TG, U)], n=(0, 1, 0), **ST)
        g.rect(w, a, b, -.5, U, 0, 'GPlatten', **ST)


def querwand(g, w, s, dick=.45):
    """Querwand im Gang an den Hausgrenzen mit rechteckigem Durchgang"""
    if lmlib.FLACH:
        return
    y1, a, b = 4.75, TW - .62, TG + .62
    for p, q in (((s - dick / 2, TG), (s - dick / 2, TW)), ((s + dick / 2, TW), (s + dick / 2, TG))):
        v = Wand([w.xz(*p), w.xz(*q)])
        if v.n[0] @ (np.array(v.xz(0)) - np.array(w.xz(s, TG if p[1] == TG else TW))) < 0:
            v = Wand([w.xz(*q), w.xz(*p)])
        felder(g, v, 0, v.L, -.6, DECKE, [(.62, v.L - .62, U, y1)], 0, 'ASandstein')
        if not lmlib.GROB:
            for x0, x1 in ((0, .62), (v.L - .62, v.L)):
                kasten(g, v, x0, x1, -.6, U + .82, 0, .04, 'AGranit', 'flrt', **ST)
    for d, r in ((a, -1), (b, 1)):                                                   # Laibungen
        v = Wand([w.xz(s - dick / 2, d), w.xz(s + dick / 2, d)] if r > 0 else [w.xz(s + dick / 2, d), w.xz(s - dick / 2, d)])
        g.rect(v, 0, v.L, -.6, y1, 0, 'ASandstein', **ST)
    g.poly('ASims', [f3(w, s - dick / 2, a, y1), f3(w, s + dick / 2, a, y1), f3(w, s + dick / 2, b, y1), f3(w, s - dick / 2, b, y1)], n=(0, -1, 0), **ST)


# ---------------------------------------------------------------- Wohngeschosse über der Terrasse
def segmenthaube(g, w, c, br, y, d, stich=.25, aus=.20):
    """flach gewölbte Verdachung"""
    n = 4 if lmlib.GROB else 10
    X = np.linspace(-br / 2, br / 2, n + 1)
    r = (br * br / 4 + stich * stich) / (2 * stich)
    Y = y + stich - r + np.sqrt(r * r - X * X)
    if lmlib.GROB:
        return
    P = [(c + x, v) for x, v in zip(X, Y)]
    g.sweep('ASims', P, [(.13, d - .02), (.13, d + aus), (.09, d + aus), (.05, d + aus * .75), (.02, d + aus * .35), (0, d + aus * .3), (0, d - .02)], w=w, plane='v', caps=True, **ST)


def wohnfenster(g, w, c, y0, y1, br, d, art, saat=0, zier=False):
    """ein Fenster samt Steinrahmen; art: 0 Terrassentür, 1 mit Haube und Gitter, 2 schlicht"""
    r, ro = .31 if art == 1 else .18, {0: .42, 1: .50, 2: .20}[art]
    H = [(c - br / 2, c + br / 2, y0, y1)]
    a, b, u, o = c - br / 2 - r, c + br / 2 + r, y0 - (.02 if art == 0 else .17), y1 + ro
    if lmlib.FLACH:
        g.rect(w, a, b, u, o, d + .03, 'ASims', **ST)
        g.scheibe_raum(w, *H[0], d + .06, 3)
        return
    t = steinrahmen(g, w, a, b, u, o, H, d, vor=.05, tief=.20, kante=False)
    fluegel(g, w, *H[0], t, 4 if art == 0 else 2, (.68,) if art == 0 else (.52,), 3)
    if lmlib.GROB:
        return
    e = .05                                                                          # innere Profilleiste
    for p, q, v0, v1, k in ((H[0][0] - e, H[0][0], y0, y1 + e, 'fl'), (H[0][1], H[0][1] + e, y0, y1 + e, 'fr'), (H[0][0], H[0][1], y1, y1 + e, 'ft')):
        kasten(g, w, p, q, v0, v1, d + .05, d + .075, 'ASims', k, **ST)
    if art == 0:
        P = [(c - 1.15 + .12, d), (c - 1.15 + .12, d + .05), (c + 1.15 - .12, d + .05), (c + 1.15 - .12, d)]
        g.sweep('ASims', P, [(0, o - .02), (.03, o), (.07, o + .03), (.12, o + .05), (.12, o + .12), (-.10, o + .15)], w=w, **ST)
    if art == 1:
        segmenthaube(g, w, c, 1.96, o - .06, d + .05)
        X = np.linspace(-(b - a) / 2, (b - a) / 2, 9)                                # Steinfeld bis unter die Haube
        g.between(w, c + X, np.full(9, o - .01), o + .02 + .19 * (1 - (X / .98) ** 2), d + .05, 'ASims', **ST)
        kasten(g, w, a - .06, b + .06, u - .10, u, d, d + .17, 'ASims', 'flrtb', **ST)
        for q in (a + .12, b - .12):
            g.sweep('ASims', [(q - .06, 0), (q + .06, 0)], [(d, u - .25), (d + .04, u - .24), (d + .09, u - .17), (d + .11, u - .10), (d, u - .10)], w=w, caps=True, **ST)
        if zier:
            relief(g, w, c, o - .24, .95, .26, d + .06, saat)
        vor, g.grp = g.grp, 'nah'                                                    # niedriges weißes Gitter
        dd = d - .02
        for y in (y0 + .08, y0 + .42):
            kasten(g, w, *H[0][:2], y - .011, y + .011, dd - .011, dd + .011, 'AHolz', 'ftb')
        for i in range(1, 9):
            s = H[0][0] + br * i / 9
            g.tube('AHolz', [f3(w, s, dd, y0 + .08), f3(w, s, dd, y0 + .42)], .007, 4, **N0)
        g.grp = vor
    if art == 2:
        kasten(g, w, a, b, u - .05, u, d, d + .07, 'ASims', 'flrtb', **ST)


# Achse -> (Terrassentür, Haube, zwei schlichte Fenster)
STOCK = [(10.50, 12.95, 1.50, 0), (14.20, 16.30, 1.12, 1), (17.76, 19.62, 1.12, 2), (21.02, 22.90, 1.12, 2)]


def putzwand(g, w, s0, s1, A, doppel=(), zier=(), y1=23.45):
    """Putzfront über der Terrasse; A: Achsen, doppel: Achsen mit Fensterpaaren in den oberen Geschossen"""
    F = [(c + q, *st, c) for c in A for st in STOCK for q in ((-1.0, 1.0) if c in doppel and st[3] else (0,))]
    ops = [] if lmlib.FLACH else [(c - b / 2 - .1, c + b / 2 + .1, u - .02, o + .1) for c, u, o, b, k, m in F]
    felder(g, w, s0, s1, TERR - .1, y1, ops, TD, 'APutzGelb')
    for i, (c, u, o, b, k, m) in enumerate(F):
        wohnfenster(g, w, c, u, o, b, TD, k, i, zier=m in zier)


def erkerturm(g, w, c, hb=1.75, vor=1.0, X=(0.0,), saat=0, seite=True):
    """Steinerker über alle Wohngeschosse; X: Mitten der vierteiligen Fenster gegenüber der Achse"""
    d0, d1 = TD, TD + vor
    G = [(10.50, 13.12), (14.05, 16.45), (17.35, 19.62), (20.65, 23.00)]
    y1 = 23.45
    bf = 1.10
    H = [(c + x - bf, c + x + bf, u, o) for u, o in G for x in X]
    felder(g, w, c - hb, c + hb, TERR - .1, y1, [] if lmlib.FLACH else H, d1, 'ASandstein')
    for a, b, u, o in H:
        if lmlib.FLACH:
            g.scheibe_raum(w, a, b, u, o, d1 + .03, 3)
            continue
        if not lmlib.GROB:
            leibung(g, w, a, b, u, o, d1 - .20, d1, 'ASims', 'lrtb', **ST)
        fluegel(g, w, a, b, u, o, d1 + .02 if lmlib.GROB else d1 - .19, 1, (.62,), 3)
        k = 4
        for i in range(1, k):                                                        # kräftige Mittelpfosten der Holzfenster
            s = a + (b - a) * i / k
            if lmlib.GROB:
                g.rect(w, s - .045, s + .045, u, o, d1 + .04, 'AHolz', **N0)
            else:
                kasten(g, w, s - .055, s + .055, u, o, d1 - .19, d1 - .09, 'AHolz', 'flr')
        if u > 11 and not lmlib.GROB:                                                # weißes Gitter vor der Brüstung
            vv, g.grp = g.grp, 'nah'
            dd = d1 + .03
            for y in (u + .06, u + .46):
                kasten(g, w, a, b, y - .012, y + .012, dd - .012, dd + .012, 'AHolz', 'ftb')
            for i in range(17):
                s = a + (b - a) * i / 16
                g.tube('AHolz', [f3(w, s, dd, u + .06), f3(w, s, dd, u + .46)], .007, 4, **N0)
            for i in range(4):
                s = a + (b - a) * (i + .5) / 4
                g.tube('AHolz', [f3(w, s + .13 * math.cos(t), dd, u + .26 + .13 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)], .007, 4, **N0)
            g.grp = vv
    # Seiten mit schmalem Licht
    S = [Wand([w.xz(c - hb, d0), w.xz(c - hb, d1)]), Wand([w.xz(c + hb, d1), w.xz(c + hb, d0)])]
    for v in S:
        m = v.L / 2
        L = [(m - .24, m + .24, u, o) for u, o in G] if seite else []
        felder(g, v, 0, v.L, TERR - .1, y1, [] if lmlib.FLACH else L, 0, 'ASandstein')
        for a, b, u, o in L:
            if lmlib.FLACH:
                continue
            if not lmlib.GROB:
                leibung(g, v, a, b, u, o, -.18, 0, 'ASims', 'lrtb', **ST)
            fluegel(g, v, a, b, u, o, .02 if lmlib.GROB else -.17, 1, (.62,), 3)
    # Ecklisenen und Gurte
    P = [(c - hb, d0), (c - hb, d1), (c + hb, d1), (c + hb, d0)]
    if not lmlib.GROB:
        for a, b in ((TERR, 13.42), (13.88, 16.76), (17.22, 20.0), (20.46, 23.42)):
            for q in (-1, 1):
                p = sorted((c + q * hb, c + q * (hb - .30)))
                kasten(g, w, *p, a, b, d1, d1 + .05, 'ASandstein', 'flr', **ST)
            for v, q in zip(S, (1, -1)):
                p = (v.L - .22, v.L) if q > 0 else (0, .22)
                kasten(g, v, *p, a, b, 0, .05, 'ASandstein', 'flr', **ST)
            if len(X) == 2:
                kasten(g, w, c - .16, c + .16, a, b, d1, d1 + .05, 'ASandstein', 'flr', **ST)
    for y in (13.42, 16.76, 20.0):
        g.sweep('ASims', P, [(0, y), (.05, y + .01), (.07, y + .08), (.07, y + .16), (.13, y + .20), (.16, y + .30), (.24, y + .33), (.24, y + .41), (0, y + .46)], w=w, **EIS)
    # Brüstung mit Relieffeldern über dem durchlaufenden Hauptgesims
    a, b, dv = c - hb - .02, c + hb + .02, d1 + .02
    kasten(g, w, a, b, 23.85, 24.90, d0 - .35, dv, 'ASandstein', 'flr', **ST)
    v = Wand([w.xz(b, d0 - .35), w.xz(a, d0 - .35)])
    g.rect(v, 0, v.L, 23.85, 24.90, 0, 'ASandstein', **ST)
    for i, x in enumerate(X):
        if not lmlib.FLACH:
            relief(g, w, c + x, 24.40, 1.75 if len(X) == 1 else 1.5, .52, dv + .01, saat + i)
    g.sweep('ASimsDunkel', [(a, d0 - .35), (a, dv), (b, dv), (b, d0 - .35)], [(0, 24.86), (.05, 24.90), (.12, 24.95), (.12, 25.05), (0, 25.10), (-.60, 25.12)], w=w, **EIS)


def attikabruestung(g, w, s0, s1, S):
    """Steinbrüstung auf dem Hauptgesims: Postamente S, dazwischen schmale Schlitze"""
    y0, y1 = 23.86, 24.72
    X = [s0] + [q for s in S for q in (s - .32, s + .32)] + [s1]
    for i, (a, b) in enumerate(zip(X[:-1], X[1:])):
        if b - a < .05:
            continue
        if i % 2:
            kasten(g, w, a, b, y0, y1, TD - .16, TD + .16, 'ASandstein', 'flr', **ST)
            v = Wand([w.xz(b, TD - .16), w.xz(a, TD - .16)])
            g.rect(v, 0, v.L, y0, y1, 0, 'ASandstein', **ST)
        else:
            schlitzwand(g, w, a, b, y0, y1, 0 if lmlib.FLACH else max(1, int(round((b - a) / .335))), TD + .10, .20, .17)


def attika(g, w, s0, s1, A, einzeln=()):
    """zurückgesetztes Dachgeschoss mit Fensterpaaren, Traufe"""
    H = []
    for c in A:
        for q in ((0,) if c in einzeln else (-.62, .62)):
            H.append((c + q - .48, c + q + .48, 24.55, 26.22))
    felder(g, w, s0, s1, 23.88, TRAUFE - .05, [] if lmlib.FLACH else [(a - .05, b + .05, u, o + .05) for a, b, u, o in H], TA, 'APutzGelb')
    for c in A:
        L = [q for q in H if abs((q[0] + q[1]) / 2 - c) < 1.0]
        a, b = L[0][0] - .16, L[-1][1] + .16
        t = steinrahmen(g, w, a, b, 24.42, 26.40, L, TA, vor=.05, tief=.18, kante=False)
        for q in L:
            fluegel(g, w, *q, TA + .06 if lmlib.FLACH else t, 2, (), 3)


def dachflaeche(g, zug, s0, s1, loch=()):
    """Satteldach mit Traufrinne; loch: Bereiche ohne vordere Rinne (Giebel)"""
    g.sweep('GMetallDunkel', zug.pfad([(s0, TA), (s1, TA)]), [(0, TRAUFE - .20), (.30, TRAUFE - .16), (.30, TRAUFE - .04)], **N0)
    if not lmlib.GROB:
        g.sweep('GMetallDunkel', zug.pfad([(s0, DT), (s1, DT)]), [(-.02, TRAUFE - .06), (.07, TRAUFE - .10), (.14, TRAUFE - .05), (.16, TRAUFE + .02), (.12, TRAUFE + .02), (.07, TRAUFE - .04), (0, TRAUFE)], **N0)
        g.tube('GFirst', [(p[0], FIRST + .03, p[1]) for p in zug.pfad([(s0, DF), (s1, DF)])], .12, 6, **N0)
    for v, d0, d1, y0, y1 in ((0, DT, DF, TRAUFE, FIRST), (1, DR - .35, DF, TRAUFE, FIRST)):
        T0, T1 = zug.teile(d0, s0, s1), zug.teile(d1, s0, s1)
        for (w, a, b), (_, c, e) in zip(T0, T1):
            P = [f3(w, a, d0, y0), f3(w, b, d0, y0), f3(w, e, d1, y1), f3(w, c, d1, y1)]
            schraege(g, 'AZiegelAlt', P if v == 0 else [P[1], P[0], P[3], P[2]])


def dachhoehe(d):
    return TRAUFE + (DT - d) * (FIRST - TRAUFE) / (DT - DF)


def dachtiefe(y):
    return DT - (y - TRAUFE) * (DT - DF) / (FIRST - TRAUFE)


def gaube(g, w, c, hinten=False):
    """kleine Dachgaube mit rundbogigem Fenster und Satteldach"""
    y0, y1, yf, h = 27.15, 28.55, 29.05, .56
    d = dachtiefe(y0) + .02
    if hinten:
        d = 2 * DF - d
        w, c = Wand([w.xz(c + 5, d), w.xz(c - 5, d)]), 5.0
        T = lambda y: -(dachtiefe(y0) - dachtiefe(y))
        d = 0.0
    else:
        T = dachtiefe
    f = lambda s, dd, y: f3(w, s, dd, y)
    nl, nr, nv = (-w.t[0][0], 0, -w.t[0][1]), (w.t[0][0], 0, w.t[0][1]), (w.n[0][0], 0, w.n[0][1])
    k = dict(age=.4, ash=0)
    if lmlib.GROB:
        g.poly('APutzHell', [f(c - h, d, y0), f(c + h, d, y0), f(c + h, d, y1), f(c, d, yf), f(c - h, d, y1)], n=nv, **k)
        if not lmlib.FLACH:
            g.scheibe_raum(w, c - .34, c + .34, 27.40, 28.45, d + .02, 3)
    else:
        op = lmlib.Op(c, .72, 27.38, 28.22, 'seg', rise=.24, n=8)
        g.panel(w, c - h, c + h, y0, y1, [op], d=d, mat='APutzHell', **k)
        g.poly('APutzHell', [f(c - h, d, y1), f(c + h, d, y1), f(c, d, yf)], n=nv, **k)
        P = op.contour()
        g.sweep('AHolz', P, [(.07, d), (.07, d + .03), (0, d + .03), (0, d - .10)], w=w, plane='v', **N0)
        g.scheibe_raum(w, c - .36, c + .36, 27.38, 28.46, d - .09, 3)
        for p, q, u, o in ((-.025, .025, 27.38, 28.44), (-.36, .36, 27.88, 27.92), (-.36, .36, 27.38, 27.44), (-.36, -.31, 27.38, 28.3), (.31, .36, 27.38, 28.3)):
            kasten(g, w, c + p, c + q, u, o, d - .09, d - .05, 'AHolz', 'flrtb')
    for q, n in ((-1, nl), (1, nr)):                                                 # Wangen und Dachflächen
        P = [f(c + q * h, d, y0), f(c + q * h, d, y1), f(c + q * h, T(y1), y1)]
        g.poly('ABlei', P, n=n, **N0)
        e = h + .10
        a, b = f(c + q * e, d + .10, y1 - .09), f(c, d + .10, yf + .03)
        P = [a, b, f(c, T(yf) - .05, yf + .03), f(c + q * e, T(y1 - .09) - .05, y1 - .09)]
        m = np.array([n[0] * .5, .85, n[2] * .5])
        g.poly('AZiegelAlt', P, n=tuple(m / np.linalg.norm(m)), **N0)
        if not lmlib.GROB:                                                           # Ortgang
            g.tube('AZiegelAlt', [a, b], .040, 5, **N0)


def steingaube(g, w, c, y0=25.95):
    """große Dachgaube über den Erkern: Steinfront mit Voluten, Segmentdach aus Blech"""
    d, h, y1 = DT + .30, .74, 28.72
    f = lambda s, dd, y: f3(w, s, dd, y)
    nl, nr, nv = (-w.t[0][0], 0, -w.t[0][1]), (w.t[0][0], 0, w.t[0][1]), (w.n[0][0], 0, w.n[0][1])
    X = np.linspace(-h, h, 9 if not lmlib.GROB else 5)
    Y = y1 + .42 * (1 - (X / h) ** 2)
    op = lmlib.Op(c, .92, 27.35, 28.40, 'seg', rise=.26, n=8)
    if lmlib.GROB:
        g.rect(w, c - h, c + h, y0, y1, d, 'ASandstein', **ST)
        g.scheibe_raum(w, c - .44, c + .44, 27.35, 28.58, d + .03, 3)
    else:
        g.panel(w, c - h, c + h, y0, y1, [op], d=d, mat='ASandstein', **ST)
        g.sweep('ASims', op.contour(), [(.14, d), (.14, d + .05), (.02, d + .05), (0, d + .03), (0, d - .16)], w=w, plane='v', caps=True, **ST)
        g.scheibe_raum(w, c - .46, c + .46, 27.35, 28.66, d - .15, 3)
        for p, q, u, o in ((-.03, .03, 27.35, 28.64), (-.46, .46, 27.94, 27.99), (-.46, .46, 27.35, 27.42), (-.46, -.40, 27.35, 28.5), (.40, .46, 27.35, 28.5)):
            kasten(g, w, c + p, c + q, u, o, d - .15, d - .10, 'AHolz', 'flrtb')
        kasten(g, w, c - h - .06, c + h + .06, 27.12, 27.26, d, d + .12, 'ASims', 'flrtb', **ST)
    g.between(w, c + X, np.full(len(X), y1 - .001), Y, d, 'ASandstein', **ST)
    P = [(c + x, y) for x, y in zip(X * 1.10, Y)]
    g.sweep('ABlei', P, [(.10, d - 1.6 if lmlib.GROB else d - 2.2), (.10, d + .16), (.02, d + .16), (0, d + .08), (0, d)], w=w, plane='v', **N0)
    for q, n in ((-1, nl), (1, nr)):
        s = c + q * h
        g.poly('ASandstein', [f(s, d, y0), f(s, d, y1), f(s, dachtiefe(y1), y1), f(s, dachtiefe(TRAUFE) - .1, TRAUFE), f(s, TA, TRAUFE - .1), f(s, TA, y0)], n=n, **ST)
        if lmlib.FLACH:
            continue
        # Volute: geschweifte Seitenvorlage unter der Fensterbank
        V = [(0, 27.12), (.12, 27.06), (.17, 26.92), (.12, 26.76), (.10, 26.56), (.16, 26.36), (.30, 26.22), (.42, 26.10), (.44, y0), (0, y0)]
        P = [(c + q * (h + x), y) for x, y in V]
        g.poly('ASandstein', [f(a, d - .02, b) for a, b in (P if q < 0 else P[::-1])], n=nv, **ST)
        if not lmlib.GROB:
            L = P[:-1] if q > 0 else P[:-1][::-1]
            g.sweep('ASims', L, [(0, d - .42), (0, d + .05), (-.06, d + .05), (-.06, d - .02)], w=w, plane='v', **ST)
            g.scheibe(w, c + q * (h + .30), 26.16, [(.13, d - .02), (.12, d + .07), (.05, d + .05), (0, d + .08)], 12, 'ASims', **ST)


def luefter(g, w, s):
    if lmlib.GROB:
        return
    for q, br, u, o in ((.20, .34, -.25, .26), (.34, .46, .26, .34)):                 # flache Lüftungshauben auf dem First
        kasten(g, w, s - br, s + br, FIRST + u, FIRST + o, DF - q, DF + q, 'GMetallDunkel', 'flrtb')
        v = Wand([w.xz(s + br, DF - q), w.xz(s - br, DF - q)])
        g.rect(v, 0, v.L, FIRST + u, FIRST + o, 0, 'GMetallDunkel', **N0)


# ---------------------------------------------------------------- Rückseite
def rueckseite(g, zug, s0, s1, S, anbau, tor=None):
    """Hofseite: gelber Putz, Fensterpaare in schmalen Steinrahmen, angehängte Balkone, davor niedrige Steinbauten; anbau: [(von, bis, Höhe)] der niedrigen Bauten dahinter,
    tor: (von, bis, Höhe) bleibt im Sockelgeschoss offen"""
    for w, a, b in zug.teile(DR, s0, s1):
        off = 0 if w is WB else LB
        v = Wand([w.xz(b, DR), w.xz(a, DR)])
        X = [b + off - s for s in S if a + off + 1 < s < b + off - 1]
        H = [(x + q - .55, x + q + .55, y, y + 1.55) for x in X for q in (-.95, .95) for y in (11.9, 15.0, 18.3, 21.6, 24.6)]
        T = [(b + off - tor[1], b + off - tor[0], -.6, tor[2])] if tor and w is WB else []
        felder(g, v, 0, v.L, -.6, TRAUFE, T + ([] if lmlib.FLACH else H), 0, 'APutzGelb')
        for h in H:
            if not lmlib.GROB:
                leibung(g, v, *h, -.16, .04, 'ASims', 'lrtb', **ST)
                x0, x1, y0, y1 = h
                for k in ((x0 - .16, x0, y0 - .16, y1 + .16, 'flr'), (x1, x1 + .16, y0 - .16, y1 + .16, 'flr'), (x0, x1, y1, y1 + .16, 'ftb'), (x0, x1, y0 - .16, y0, 'ftb')):
                    kasten(g, v, *k[:4], 0, .04, 'ASims', k[4], **ST)
            fluegel(g, v, *h, .03 if lmlib.GROB else -.15, 2, (.52,), 3)
        for y in (23.06,):                                                           # Gurt unter dem Dachgeschoss
            g.sweep('ASims', [(0, 0), (v.L, 0)], [(0, y), (.04, y + .02), (.12, y + .14), (.17, y + .24), (.17, y + .32), (0, y + .36)], w=v, **EIS)
        for i, x in enumerate(X):                                                    # Balkone in senkrechten Reihen
            if i % 3 != 1 or lmlib.FLACH:
                continue
            for y in (14.4, 17.7, 21.0):
                kasten(g, v, x - 1.75, x + 1.75, y - .18, y, 0, 1.55, 'GMetallH', 'flrtb')
                g.rect(v, x - 1.75, x + 1.75, y + .05, y + 1.0, 1.54, 'GGlasF', uvo=(0, 0), age=0, ash=.3)
                if not lmlib.GROB:
                    rohr(g, v, x - 1.75, x + 1.75, y + 1.03, 1.54, .025)
                    for q in (-1.75, 0, 1.75):
                        kasten(g, v, x + q - .02, x + q + .02, y, y + 1.03, 1.52, 1.56, 'GChrom', 'flr')
            if not lmlib.GROB:
                for q in (-1.68, 1.68):
                    kasten(g, v, x + q - .05, x + q + .05, 11.0, 22.0, 1.40, 1.50, 'GMetallH', 'flr')
    for a, b, h in anbau:
        w = WB if (a + b) / 2 < LB else WA
        o = 0 if w is WB else LB
        a, b = a - o, b - o
        P = [w.xz(b, DR), w.xz(b, DN), w.xz(a, DN), w.xz(a, DR)]
        for i, (p, q) in enumerate(zip(P[:-1], P[1:])):
            v = Wand([p, q])
            T = [(x - 1.2, x + 1.2, U, U + 2.6) for x in np.arange(3.5, v.L - 3, 7.4)] if i == 1 else []
            X = [x for x in np.arange(1.3, v.L - .9, 2.1)]
            W = [(x - .55, x + .55, y, y + 1.75) for x in X for y in ((1.55, 4.55, 7.45) if h > 8 else (1.55, 3.45)) if y > 3.4 or not any(t[0] - .7 < x < t[1] + .7 for t in T)]
            felder(g, v, 0, v.L, -.6, h, [] if lmlib.FLACH else T + W, 0, 'ASandstein')
            for t in T:
                if not lmlib.GROB:
                    leibung(g, v, *t, -.2, 0, 'ASandstein', 'lrtb', **ST)
                g.rect(v, *t, .02 if lmlib.GROB else -.18, 'GTorGrau', **N0)
            for t in W if not lmlib.FLACH else ():
                if not lmlib.GROB:
                    leibung(g, v, *t, -.18, 0, 'ASims', 'lrtb', **ST)
                    kasten(g, v, t[0] - .10, t[1] + .10, t[2] - .12, t[2], 0, .06, 'ASims', 'flrtb', **ST)
                fluegel(g, v, *t, .02 if lmlib.GROB else -.17, 2, (.62,), 0)
            g.sweep('ASims', [(0, 0), (v.L, 0)], [(0, h - .42), (.05, h - .40), (.09, h - .28), (.22, h - .20), (.26, h - .06), (.26, h), (-.35, h + .03)], w=v, **EIS)
        g.poly('GKies', [f3(w, a, DR, h), f3(w, b, DR, h), f3(w, b, DN, h), f3(w, a, DN, h)], n=(0, 1, 0), **ST)


def stirnwand(g, w, s, rechts, y0=TERR, mat='APutzGelb'):
    """Giebelwand am Ende des Hauses, vom Terrassenboden bis unter das Dach"""
    n = np.array(w.t[0]) * (1 if rechts else -1)
    P = [f3(w, s, TD, y0), f3(w, s, TD, 23.9), f3(w, s, TA, 23.9), f3(w, s, TA, TRAUFE), f3(w, s, DF, FIRST), f3(w, s, DR, TRAUFE), f3(w, s, DR, y0)]
    g.poly(mat, P, n=(n[0], 0, n[1]), **ST)


# ---------------------------------------------------------------- ganze Abschnitte
def frontpfad(zug, portale, vor=.10):
    """Linie der Bogenfront um die Portaljoche herum; portale: (Wand, links, rechts, Pfeilerbreite, Vorsprung)"""
    P = []

    def bis(w, s, d):
        P.append(tuple(w.xz(s, d)))

    w0, s0 = ort(zug.s0)
    bis(w0, s0, 0)
    for w, sl, sr, pw, v in portale:
        e = v + vor
        if w is WA and sl < 0:                                                       # Joch am Knick: die Seite trifft die südliche Flucht
            t, n = np.array(WA.xz(sl, 0)), WA.n[0]
            k = ((np.array(KNICK) - t) @ WB.n[0]) / (n @ WB.n[0])
            P.append(tuple(t + n * k))
        else:
            bis(w, sl, 0)
        for s, d in ((sl, e), (sl + pw, e), (sl + pw, v), (sr - pw, v), (sr - pw, e), (sr, e), (sr, 0)):
            bis(w, s, d)
    w1, s1 = ort(zug.s1)
    bis(w1, s1, 0)
    return P


def flaechenpolygon(g, zug, s0, s1, d0, d1, y, mat, oben=True, **k):
    """waagerechte Fläche zwischen zwei Tiefen"""
    for (w, a, b), (_, c, e) in zip(zug.teile(d0, s0, s1), zug.teile(d1, s0, s1)):
        g.poly(mat, [f3(w, a, d0, y), f3(w, b, d0, y), f3(w, e, d1, y), f3(w, c, d1, y)], n=(0, 1 if oben else -1, 0), **{**ST, **k})


def kollision(g, zug, s0, s1, S, portale=(), erker=()):
    """Ladenblock hinter dem Gang, Säulen einzeln, geschlossene Körper darüber"""
    def prisma(d0, d1, y0, y1):
        for (w, a, b), (_, c, e) in zip(zug.teile(d0, s0, s1), zug.teile(d1, s0, s1)):
            g.kol([w.xz(a, d0), w.xz(b, d0), w.xz(e, d1), w.xz(c, d1)], y0, y1)
    prisma(TG, DR, -.6, DECKE)
    prisma(0, DR, DECKE, TERR)
    prisma(TD, DR, TERR, 23.9)
    prisma(TA, DR, 23.9, TRAUFE)
    for s in S:
        w, a = ort(s)
        g.kol([w.xz(a - .33, .03), w.xz(a + .33, .03), w.xz(a + .33, TW - .03), w.xz(a - .33, TW - .03)], -.6, DECKE)
    for w, sl, sr, pw, v, c, r in portale:
        for a, b in ((sl, c - r), (c + r, sr)):
            g.kol([w.xz(a, v + .1), w.xz(b, v + .1), w.xz(b, TW), w.xz(a, TW)], -.6, DECKE)
        g.kol([w.xz(sl, v + .1), w.xz(sr, v + .1), w.xz(sr, 0), w.xz(sl, 0)], DECKE, 11.7)
    for w, c, hb, v in erker:
        g.kol([w.xz(c - hb, TD + v), w.xz(c + hb, TD + v), w.xz(c + hb, TD), w.xz(c - hb, TD)], TERR, 25.0)


def terrassengruen(g, w, s0, s1, S, saat=0):
    """Pflanzkübel mit Büschen und einzelne Sonnenschirme hinter dem Geländer, Verteilung frei nach den Fotos"""
    if lmlib.FLACH:
        return
    z = random.Random(saat)
    X = [s0] + S + [s1]
    for a, b in zip(X[:-1], X[1:]):
        if b - a < 1.5 or z.random() < .22:
            continue
        for _ in range(z.choice((1, 2, 2))):
            s, br, h = z.uniform(a + .55, b - .55), z.uniform(.35, .55), z.uniform(.40, .95)
            d = -.62
            if lmlib.GROB:
                g.lathe('GLaub', w.xz(s, d), [(br * .5, TERR + .3), (br * .9, TERR + .3 + h * .6), (0, TERR + .4 + h)], 5, **N0)
                continue
            kasten(g, w, s - br, s + br, TERR, TERR + .38, d - .17, d + .17, 'GKuebel', 'flrt')
            v = Wand([w.xz(s + br, d - .17), w.xz(s - br, d - .17)])
            g.rect(v, 0, v.L, TERR, TERR + .38, 0, 'GKuebel', **N0)
            for q in (-.5, .5):
                x_, z_ = w.xz(s + br * q, d)
                pflanzen.setze('strauch_b', x_, TERR + .30, z_, h * 1.1, br * .75)


def schirm(g, w, s, d=-2.2, offen=True):
    """heller Sonnenschirm auf der Terrasse"""
    if lmlib.FLACH:
        return
    p, y = w.xz(s, d), TERR
    if not lmlib.GROB:
        g.lathe('GMetallH', p, [(.24, y), (.24, y + .06), (.022, y + .08), (.022, y + 2.55)], 8, **N0)
    P = [(1.55, y + 2.02), (1.55, y + 2.06), (.8, y + 2.36), (0, y + 2.62)] if offen else [(.05, y + 1.0), (.13, y + 1.1), (.10, y + 1.9), (0, y + 2.6)]
    g.lathe('GSegelOben', p, P, 8, **N0)
    if offen and not lmlib.GROB:
        g.lathe('GSegelOben', p, [(0, y + 2.58), (.8, y + 2.33), (1.55, y + 2.02)], 8, **N0)


_ag_ort = an_ort


def an_ort(g, mitte):
    for (grp, mat) in [q for q in g.ch if q[1] in STEIN]:
        L = g.ch.pop((grp, mat))
        g.ch.setdefault((grp, STEIN[mat]), []).extend(L)
    return _ag_ort(g, mitte)
