"""Seestraße 2 bis 8: Kopfbau mit offenem Pfeilergang (früheres Tanzcafé, 1950er Jahre) und die beiden zurückgesetzten Verbindungsbauten.

Gemessen: Ostfront aus einem entzerrten Foto (Kamera aus Waagerechten und Senkrechten gelöst, Reste unter 5 cm), Südfront und südlicher
Verbindungsbau aus zwei weiteren Fotos über vier Passpunkte, Grundriss aus dem Kataster, Dachflächen und Lichthof aus den Laserdaten.
Angenommen: Nordfront als Spiegelbild der Südfront (Foto von schräg bestätigt Achsen und Fensterarten), Westwand und Lichthof in den
Einzelheiten, Räume hinter dem Gang, Tiefe der Loggien. Fries und Pfeilerfelder sind eigene vereinfachte Formen, Schriftzüge neutral.
"""
import awlib
from awlib import *
from stadtlib import mit_loechern

MITTE = (446.0, 226.0)
INFO = info('cafe.glb', MITTE, ao_weite=6.0, teilhoehe=6.5, notes='Kopfbau Seestraße 2 bis 8 mit Verbindungsbauten')

PA, PB, PC, PD = (455.04, 245.27), (459.08, 209.30), (450.13, 208.34), (451.11, 199.38)   # Ecken: Südost, Nordost, Winkel Nord, Ende Nord
PE, PF = (446.13, 244.30), (445.07, 253.25)                                               # Winkel Süd, Ende Süd
WO, WN, WS, KN, KS = Wand([PA, PB]), Wand([PB, PC]), Wand([PE, PA]), Wand([PC, PD]), Wand([PF, PE])
LO, LN, LS, LK, LQ = WO.L, WN.L, WS.L, KN.L, KS.L
M, B = LO / 2, 4.205                                                                 # Mitte und Achsmaß der Ostfront
PFEILER = [M + B * k for k in range(-3, 4)]                                          # freistehende Pfeiler
FELDER = [M + B * (k - 3.5) for k in range(8)]                                       # Fensterfelder dazwischen
YG, YS, YF, YK, YT = 5.22, 6.44, 11.70, 13.20, 26.24                                 # Architrav, Gurt, Fries, Kranz des Sockels, Traufwand
DP, DW, DE = -.04, -6.90, 5.40                                                       # Putzfläche, Ladenwand und Decke des Gangs
NB, NV = -28.0, -31.5                                                                # Westwand und vorgelegter Steinbau in der Tiefe der Ostfront
EB, EH, KR, KP = .45, 26.90, 6.20, 4.55                                              # Traufkante; Tiefe des Firsts und der flachen Stücke
UNTEN = lambda d: EH + d + EB                                                        # Dachhöhe über dem Abstand zur Wand

GURT_C = [(0, 6.04), (.03, 6.04), (.05, 6.11), (.12, 6.20), (.16, 6.24), (.28, 6.26), (.30, 6.31), (.32, 6.36), (.32, 6.42), (-.02, 6.45)]
FUSS_C = [(0, 11.69), (.05, 11.69), (.05, 11.77), (.075, 11.79), (.075, 11.87), (.02, 11.96), (0, 11.98)]
KRANZ_C = [(0, 12.80), (.05, 12.80), (.07, 12.88), (.15, 12.98), (.20, 13.01), (.34, 13.03), (.36, 13.08), (.42, 13.11), (.42, 13.18), (-.06, 13.22)]
STOCK_C = [(-.05, 23.06), (.0, 23.07), (.03, 23.14), (.09, 23.20), (.13, 23.28), (.175, 23.31), (.175, 23.38), (-.06, 23.42)]
TRAUF_C = [(-.05, 26.20), (.02, 26.22), (.10, 26.31), (.22, 26.42), (.33, 26.50), (.357, 26.515), (.357, 26.66), (.40, 26.70), (.44, 26.80), (.485, 26.85), (.485, 26.92), (.36, 26.96)]


def p3(s, d, y):
    return f3(WO, s, d, y)


def umlauf(d=0.0):
    """Linie der Schauseite von Süd nach Nord, an beiden Enden ein Stück ums Haus"""
    a, b = np.array(PF), np.array(PD)
    u, v = -KS.n[0], -KN.n[0]
    return [tuple(a + u * 6.0), PF, PE, PA, PB, PC, PD, tuple(b + v * 6.2)]


# ---------------------------------------------------------------- kleine Teile
def riefen(g, w, s0, s1, y0, y1, d, n):
    """Pfeilerhals mit senkrechten Rillen: Stege vor der zurückliegenden Fläche"""
    if lmlib.GROB:
        g.rect(w, s0, s1, y0, y1, d, 'WSandstein', **ST)
        return
    t = d - .028
    g.rect(w, s0, s1, y0, y1, t, 'ASims', **ST)
    e = (s1 - s0) / n
    X = [(s0, s0 + e * .30)] + [(s0 + e * (i - .28), s0 + e * (i + .28)) for i in range(1, n)] + [(s1 - e * .30, s1)]
    for a, b in X:
        kasten(g, w, a, b, y0, y1, t, d, 'ASims', 'flr', **ST)
    wangen(g, w, s0, s1, y0 - 1, y0, t, d, 'ASims', 't', **ST)
    wangen(g, w, s0, s1, y1, y1 + 1, t, d, 'ASims', 'b', **ST)


def pfeiler(g, w, a, b, tief, links=True, rechts=True, hinten=True, d=0.0):
    """Pfeiler des Gangs, vier Seiten; der Hals mit Rillen, darüber eine flache Platte"""
    P = [w.xz(a, d), w.xz(b, d), w.xz(b, d - tief), w.xz(a, d - tief)]
    for i, ok in enumerate((True, rechts, hinten, links)):
        if not ok:
            continue
        v = Wand([P[i], P[(i + 1) % 4]])
        g.rect(v, 0, v.L, -.6, 4.40, 0, 'WSandstein', **ST)
        riefen(g, v, 0, v.L, 4.40, 5.02, 0, max(4, int(round(v.L / .097))))
        g.rect(v, 0, v.L, 5.02, YG, 0, 'WSandstein', **ST)
        if not lmlib.GROB:
            kasten(g, v, -.10, v.L + .10, 5.08, YG, 0, .10, 'ASims', 'flrb', **ST)
            if i % 2 and v.L > .6:                                                   # Fuge der vorderen Steinplatte an den Seiten
                q = .17 if i == 1 else v.L - .17
                kasten(g, v, q - .004, q + .004, .72, 5.0, 0, .002, 'ADunkel', 'f')


def wellengitter(g, w, a, b, y0, y1, d, weite=.27):
    """weißes Gitter aus gebogenem Flachstahl vor den bodentiefen Fenstern"""
    if lmlib.GROB:
        if not lmlib.FLACH:
            g.rect(w, a, b, y1 - .04, y1, d, 'AHolz', **N0)
        return
    for y in (y0, y1):
        kasten(g, w, a, b, y - .012, y + .012, d - .014, d + .014, 'AHolz', 'ftb')
    for s in (a, b):
        kasten(g, w, s - .012, s + .012, y0, y1, d - .012, d + .012, 'AHolz', 'flr')
    vor, g.grp = g.grp, 'nah'
    n = max(2, int(round((b - a) / weite)))
    e, P = (b - a - .06) / n, []
    for i in range(n):
        q = a + .03 + e * i
        for u, v in ((.06, .03), (.22, .55), (.32, .93), (.5, 1.0), (.68, .93), (.78, .55), (.94, .03)):
            P.append(f3(w, q + e * u, d, y0 + (y1 - y0 - .02) * v))
    g.tube('AHolz', P, .010, 5, **N0)
    g.grp = vor


def rautengitter(g, w, a, b, y0, y1, d):
    """niedriges Gitter mit gekreuzten Stäben vor den Fenstern über dem Gesims"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for y in (y0, y1):
        kasten(g, w, a, b, y - .010, y + .010, d - .010, d + .010, 'AHolz', 'ftb')
    n = max(4, int(round((b - a) / .17)))
    e = (b - a) / n
    for i in range(n):
        for q in (0, 1):
            g.tube('AHolz', [f3(w, a + e * (i + q), d, y0), f3(w, a + e * (i + .5), d, (y0 + y1) / 2), f3(w, a + e * (i + 1 - q), d, y1)], .007, 4, **N0)
    for s in (a, b):
        g.tube('AHolz', [f3(w, s, d, y0), f3(w, s, d, y1)], .009, 4, **N0)
    for s in (a, b):
        g.tube('AHolz', [f3(w, s, d, y1), f3(w, s, d - .16, y1)], .008, 4, **N0)
    g.grp = vor


_FELD = {}


def schmuckfeld(art):
    """rundes Zeichen im Fries (0 Wirbelblüte, 1 Ährenbund) und die Palmette über den Pfeilern (2)"""
    if art in _FELD:
        return _FELD[art]
    F = rellib.Feld(.80 if art < 2 else .54, .80 if art < 2 else .54, .008)
    if art == 0:
        for i in range(9):
            a = 2 * math.pi * i / 9
            P = [(r * math.cos(a + q), .40 + r * math.sin(a + q)) for r, q in ((.10, 0), (.21, .10), (.31, .38), (.36, .74))]
            F.kapsel(P, (.022, .036, .034, .016), 1.0)
        F.oval(0, .40, .10, .10, .050)
    elif art == 1:
        for q in (-1, 0, 1):
            F.aehre([(-q * .10, .06), (q * .02, .22), (q * .13, .40)], .011, .054)
        F.oval(0, .24, .13, .022, .055, eck=3)
        for q in (-1, 1):
            F.blatt(q * .05, .10, .30, .040, math.pi / 2 - q * 1.05, .032)
    else:
        for i in range(-3, 4):
            a = math.pi / 2 - i * .30
            F.blatt(.02 * i, .15, .33 - .012 * abs(i), .030, a, .026)
        F.kapsel([(0, .04), (0, .16)], (.018, .030), 1.0)
        for q in (-1, 1):
            F.kapsel([(0, .06), (q * .10, .05), (q * .16, .10), (q * .13, .15)], (.014, .014, .012, .007), 1.0)
    _FELD[art] = F
    return F


def maeander(g, w, s0, s1, marken, erst=0):
    """Fries: aufrecht laufendes Band mit kleinen Klötzen, dazwischen runde Zeichen"""
    g.rect(w, s0, s1, 11.70, YK, 0, 'WSandstein', **ST)
    if lmlib.FLACH:
        return
    X = [s0 + .03] + [q for m in sorted(marken) for q in (m - .40, m + .40)] + [s1 - .03]
    y0, y1, t, h = 12.13, 12.73, .042, .058
    for a, b in zip(X[::2], X[1::2]):
        if b - a < .2:
            continue
        if lmlib.GROB:
            g.rect(w, a, b, y0, y1, t, 'ASimsDunkel', **ST)
            continue
        n = max(1, int(round((b - a) / .345))) * 2
        e = (b - a) / n
        for i in range(n):
            m = a + e * (i + .5)
            kasten(g, w, m - h / 2, m + h / 2, y0, y1, 0, t, 'ASims', 'flr', **ST)
            if i == n - 1:
                break
            u, o = (y1 - h, y1) if i % 2 == 0 else (y0, y0 + h)                      # Verbindung zum nächsten Steg, oben und unten im Wechsel
            kasten(g, w, m + h / 2, m + e - h / 2, u, o, 0, t, 'ASims', 'ftb', **ST)
            k = (y1, y1 + .065) if i % 2 == 0 else (y0 - .075, y0)
            kasten(g, w, m + e / 2 - .045, m + e / 2 + .045, *k, 0, t + .012, 'ASims', 'flrtb', **ST)
    for i, m in enumerate(sorted(marken)):
        if lmlib.GROB:
            g.scheibe(w, m, 12.43, [(.33, .03), (0, .05)], 8, 'ASims', **ST)
        else:
            schmuckfeld((i + erst) % 2).netz(g, w, m, 12.03, .002, .030, 'ASims')


def gitterfenster(g, w, c, hb, mp, y0=YS, y1=YF, d=-.14, raum=4, tief=.50):
    """hohes Fenster über zwei Geschosse mit Steinpfosten und Kämpfer; hb = halbe Breite, mp = Abstand der Pfosten von der Mitte"""
    S = [c - hb, c - mp, c + mp, c + hb]
    ym = 9.17
    if lmlib.FLACH:
        g.scheibe_raum(w, c - hb, c + hb, y0, y1, .03, raum)
        for s in S[1:3]:
            g.rect(w, s - .07, s + .07, y0, y1, .06, 'ASims', **ST)
        return
    t = d - tief
    for s in S[1:3]:
        kasten(g, w, s - .068, s + .068, y0, y1, .02 if lmlib.GROB else t, d, 'ASims', 'f' if lmlib.GROB else 'flr', **ST)
    for a, b in zip(S[:-1], S[1:]):
        a, b = a + (.068 if a != S[0] else 0), b - (.068 if b != S[-1] else 0)
        if lmlib.GROB:
            g.rect(w, a, b, ym - .07, ym + .07, d, 'ASims', **ST)
            g.scheibe_raum(w, a, b, y0, y1, d - .02, raum)
            continue
        kasten(g, w, a, b, ym - .07, ym + .07, t, d, 'ASims', 'ftb', **ST)
        for u, v in ((y0, ym - .07), (ym + .07, y1)):
            g.scheibe_raum(w, a, b, u, v, t, raum)
            for p, q in ((a, a + .055), (b - .055, b)):
                kasten(g, w, p, q, u, v, t, t + .06, 'GMetallH', 'flr')
            for p, q in ((u, u + .07), (v - .055, v)):
                kasten(g, w, a, b, p, q, t, t + .06, 'GMetallH', 'ftb')
        wellengitter(g, w, a + .02, b - .02, y0 + .03, y0 + .52, d - .12)


def steinwand(g, w, s0, s1, F, vor=()):
    """Quaderfläche zwischen Gurt und Fries mit eingetieften Fenstern F = [(Mitte, halbe Breite, Pfostenabstand)]"""
    H = [(c - hb - .14, c + hb + .14, YS, YF) for c, hb, m in F]
    felder(g, w, s0, s1, 5.9, YF + .02, [] if lmlib.FLACH else H, 0, 'WSandstein')
    for (c, hb, m), (a, b, u, o) in zip(F, H):
        if not lmlib.GROB:
            leibung(g, w, a, b, u, o, -.14, 0, 'WSandstein', 'lrt', **ST)
            for p, q in ((a, c - hb), (c + hb, b)):                                  # schmaler Rücksprung neben dem Fenster
                g.rect(w, p, q, u, o, -.14, 'WSandstein', **ST)
            leibung(g, w, c - hb, c + hb, u, o, -.64, -.14, 'ASims', 'lrt', **ST)
            wangen(g, w, a, b, u - 1, u + .02, -.64, 0, 'ASims', 't', **ST)
        gitterfenster(g, w, c, hb, m)


def pilaster(g, w, c):
    """Wandvorlage mit eingetieftem Feld zwischen den hohen Fenstern"""
    if lmlib.GROB:
        kasten(g, w, c - .35, c + .35, YS, YF, 0, .05, 'WSandstein', 'f' if lmlib.FLACH else 'flr', **ST)
        return
    felder(g, w, c - .335, c + .335, 7.14, 11.58, [(c - .235, c + .235, 7.32, 11.42)], .05, 'WSandstein')
    wangen(g, w, c - .335, c + .335, 7.14, 11.58, 0, .05, 'WSandstein', 'lr', **ST)
    leibung(g, w, c - .235, c + .235, 7.32, 11.42, .015, .05, 'ASims', 'lrtb', **ST)
    g.rect(w, c - .235, c + .235, 7.32, 11.42, .015, 'ASims', **ST)
    for q in (-1, 1):                                                                # eingezogene Ecken des Felds
        for y, k in ((11.42, -1), (7.32, 1)):
            a, u = sorted((c + q * .235, c + q * .175)), sorted((y, y + k * .06))
            kasten(g, w, *a, *u, .015, .05, 'WSandstein', 'flrtb', **ST)
    kasten(g, w, c - .375, c + .375, YS - .02, 7.10, 0, .085, 'WSandstein', 'flrt', **ST)
    kasten(g, w, c - .355, c + .355, 7.10, 7.16, 0, .068, 'ASims', 'flrt', **ST)
    g.sweep('ASims', [(c - .335, 0), (c - .335, .05), (c + .335, .05), (c + .335, 0)], [(0, 11.52), (.02, 11.54), (.05, 11.60), (.08, 11.63), (.08, 11.70), (0, 11.71)], w=w, **ST)


# ---------------------------------------------------------------- Fenster im Putz
def rahmen(g, w, a, b, u, o, H, d=DP):
    """profilierter Steinrahmen um ein oder zwei Fenster"""
    t = steinrahmen(g, w, a, b, u, o, H, d, vor=.055, tief=.20, kante=False)
    if not lmlib.GROB:
        P = [(a, u), (a, o), (b, o), (b, u)]
        g.sweep('ASims', P, [(0, d + .05), (.012, d + .085), (-.045, d + .085), (-.065, d + .055)], w=w, plane='v', closed=True, **ST)
        Q = [(min(h[0] for h in H), H[0][2]), (min(h[0] for h in H), H[0][3]), (max(h[1] for h in H), H[0][3]), (max(h[1] for h in H), H[0][2])]
        g.sweep('ASims', Q, [(.075, d + .055), (.060, d + .078), (.015, d + .070), (0, d + .050)], w=w, plane='v', closed=True, **ST)
    return t


def einzel(g, w, c, y):
    """einfaches Fenster 1,15 x 1,90 m, y = Unterkante des Rahmens"""
    h = (c - .575, c + .575, y + .22, y + 2.11)
    t = rahmen(g, w, c - .80, c + .80, y, y + 2.33, [h])
    fluegel(g, w, *h, t, 2, (.50,), 3)


def doppel(g, w, c, y, hoehe=2.33, br=1.455, li=1.15, st=.17):
    """zwei Fenster in einem Rahmen"""
    H = [(c + q * (li + st) / 2 - li / 2, c + q * (li + st) / 2 + li / 2, y + .19, y + hoehe - .20) for q in (-1, 1)]
    t = rahmen(g, w, c - br, c + br, y, y + hoehe, H)
    for h in H:
        fluegel(g, w, *h, t, 2, (.50,), 3)


def hauptgeschoss(g, w, c, haube=False):
    """Fenster über dem Kranz: gerade Verdachung an der Ostfront, Segmentbogen an den übrigen Seiten"""
    h = (c - .575, c + .575, 13.86, 16.02)
    o = 16.46 if not haube else 16.66
    t = rahmen(g, w, c - .80, c + .80, 13.66, o, [h])
    fluegel(g, w, *h, t, 2, (.56,), 3)
    if lmlib.GROB:
        return
    if haube:
        segmenthaube(g, w, c, 2.0, o - .02, .02, stich=.27)
        X = np.linspace(-.80, .80, 9)
        g.between(w, c + X, np.full(9, o - .01), o + .03 + .21 * (1 - (X / 1.0) ** 2), .015, 'ASims', **ST)
    else:
        kasten(g, w, c - .56, c + .56, 16.13, 16.31, .015, .035, 'ASims', 'flrtb', **ST)
        P = [(c - .80, DP), (c - .80, .015), (c + .80, .015), (c + .80, DP)]
        g.sweep('ASims', P, [(0, 16.42), (.03, 16.43), (.05, 16.50), (.13, 16.56), (.17, 16.63), (.24, 16.66), (.24, 16.71), (-.06, 16.76)], w=w, **ST)
    kasten(g, w, c - .70, c + .70, 13.74, 13.82, .015, .13, 'ASims', 'flrtb', **ST)
    rautengitter(g, w, c - .53, c + .53, 13.88, 14.27, .09)


def loggia(g, w, c):
    """drei Loggien übereinander zwischen Steinvorlagen, darüber das Doppelfenster mit Ohren"""
    a, b, i0, i1 = c - 2.10, c + 2.10, c - 1.58, c + 1.58
    G = [(13.62, 16.20), (16.90, 19.48), (20.16, 22.80)]
    for p, q in ((a, i0), (i1, b)):
        kasten(g, w, p, q, YK - .02, 23.08, DP, .10, 'WSandstein', 'f' if lmlib.FLACH else 'flr', **ST)
    if lmlib.FLACH:
        g.rect(w, i0, i1, YK, 23.08, .02, 'ASims', **ST)
        for u, o in G:
            g.rect(w, i0, i1, u + .3, o, .05, 'ALoggia', **N0)
        return
    g.sweep('ASims', [(a, DP), (a, .10), (i0, .10), (i0, .04), (i1, .04), (i1, .10), (b, .10), (b, DP)],
            [(0, 22.84), (.03, 22.85), (.05, 22.90), (.05, 22.95), (0, 22.97)], w=w, **ST)
    g.sweep('ASims', [(a, -.05), (a, .10), (i0, .10), (i0, .04), (i1, .04), (i1, .10), (b, .10), (b, -.05)], STOCK_C, w=w, **EIS)
    felder(g, w, i0, i1, YK - .02, 23.10, [(i0, i1, u, o) for u, o in G], .04, 'ASims')
    for u, o in G:
        t = -1.55
        leibung(g, w, i0, i1, u, o, t, .10, 'APutzGelb', 'lr', **ST)
        leibung(g, w, i0, i1, u, o, t, .04, 'ALoggia', 't', **N0)
        leibung(g, w, i0, i1, u, o, t, .04, 'GPlatten', 'b', **N0)
        H = [(c - 1.15, c - .15, u + .02, u + 2.12), (c + .25, c + 1.30, u + .80, u + 2.12)]
        felder(g, w, i0, i1, u, o, H, t, 'APutzGelb')
        for h in H:
            if not lmlib.GROB:
                leibung(g, w, *h, t - .12, t, 'ASims', 'lrtb', **ST)
            fluegel(g, w, *h, t - (0 if lmlib.GROB else .12), 1 if h is H[0] else 2, (.62,) if h is H[0] else (), 3)
        for q in (-.85, .85):                                                        # Säulen mit Kopfplatte
            p = w.xz(c + q, -.10)
            if lmlib.GROB:
                g.lathe('ASims', p, [(.16, u), (.15, o)], 6, **ST)
                continue
            g.lathe('ASims', p, [(.19, u), (.19, u + .05), (.170, u + .07), (.168, u + .9), (.146, o - .34), (.146, o - .31), (.160, o - .30), (.160, o - .27), (.146, o - .26), (.150, o - .12), (.185, o - .06)], 20, **ST)
            kasten(g, w, c + q - .20, c + q + .20, o - .06, o, -.30, .06, 'ASims', 'flrb', **ST)
        X = [i0, c - .85, c + .85, i1]
        for k, (p, q) in enumerate(zip(X[:-1], X[1:])):
            wellengitter(g, w, p + (.17 if k else .02), q - (.17 if k < 2 else .02), u + .05, u + .68, -.02, .25)
        kasten(g, w, i0, i1, u - .06, u + .02, .04, .11, 'ASims', 'flrtb', **ST)
    if not lmlib.GROB:
        for u, o in ((16.20, 16.84), (19.48, 20.10)):                                # Brüstungsbänder mit kleinen Klötzen
            for i in range(14):
                s = i0 + .08 + (i1 - i0 - .16) * (i + .5) / 14
                kasten(g, w, s - .070, s + .070, u + .17, u + .43, .04, .058, 'ASims', 'flrtb', **ST)
    H = [(c + q * .66 - .575, c + q * .66 + .575, 24.22, 25.98) for q in (-1, 1)]
    t = rahmen(g, w, c - 1.62, c + 1.62, 24.02, 26.30, H, DP + .02)
    for h in H:
        fluegel(g, w, *h, t, 2, (.50,), 3)
    kasten(g, w, c - 1.62, c + 1.62, 23.40, 24.03, DP, DP + .075, 'ASims', 'flr', **ST)
    if not lmlib.GROB:
        for q in (-1, 1):                                                            # Anschwünge am Fuß
            P = [(c + q * 1.62, 24.08), (c + q * 1.70, 24.08), (c + q * 1.72, 23.96), (c + q * 1.80, 23.74), (c + q * 1.98, 23.58), (c + q * 2.10, 23.42), (c + q * 1.62, 23.42)]
            g.poly('ASims', [f3(w, s, DP + .075, y) for s, y in (P if q < 0 else P[::-1])], n=(w.n[0][0], 0, w.n[0][1]), **ST)
            g.sweep('ASims', (P[:-1][::-1] if q < 0 else P[:-1]), [(0, DP), (0, DP + .075)], w=w, plane='v', **ST)


def putz(g, w, s0, s1, F, y0=YK - .02, y1=YT + .05, mat='APutzGelb'):
    """Putzfläche mit den Ausschnitten hinter den Steinrahmen; F = [(s0, s1, y0, y1)]"""
    felder(g, w, s0, s1, y0, y1, [] if lmlib.FLACH else [(a + .08, b - .08, u + .08, o - .08) for a, b, u, o in F], DP, mat)


def streifen(g, w, a, b, y0=YK, y1=YT):
    """hellgrau gestrichene Lisenen der Verbindungsbauten"""
    for u, o in ((y0, 23.10), (23.36, y1)):
        kasten(g, w, a, b, u, o, DP, DP + .025, 'APutzGrau', 'f' if lmlib.GROB else 'flr', **ST)


# ---------------------------------------------------------------- Fronten
def ostfront(g):
    w = WO
    for s in PFEILER:
        pfeiler(g, w, s - .445, s + .445, 1.15)
    pfeiler(g, w, 0, 1.75, 1.41, links=False)
    pfeiler(g, w, LO - 1.75, LO, 1.41, rechts=False)
    g.rect(w, 0, LO, YG, 6.10, 0, 'WPlatten', **ST)
    if not lmlib.GROB:
        for s in PFEILER:
            kasten(g, w, s - .335, s + .335, 5.42, 6.02, 0, .075, 'ASims', 'flrtb', **ST)
            vor, g.grp = g.grp, 'nah'
            schmuckfeld(2).netz(g, w, s, 5.45, .076, .026, 'ASims')
            g.grp = vor
    steinwand(g, w, 0, LO, [(c, 1.62, .735) for c in FELDER])
    for s in PFEILER:
        pilaster(g, w, s)
    maeander(g, w, 0, LO, [M + B * k for k in range(-4, 5) if abs(k) < 4] + [1.42, LO - 1.42])
    # Wohngeschosse
    A = [M + 2.1 * (k + .5) for k in range(-8, 8)]
    lo = [M - 10.5, M + 10.5]
    A = [s for s in A if all(abs(s - q) > 2 for q in lo)]
    D = [M + q * k for k in (2.1, 6.3, 14.7) for q in (-1, 1)]
    F = [(s - .8, s + .8, y, y + h) for s in A for y, h in ((13.66, 2.80), (17.25, 2.33), (20.50, 2.33))]
    F += [(s - 1.455, s + 1.455, 24.0, 26.12) for s in D]
    F += [(q - 2.18, q + 2.18, YK - .1, 23.18) for q in lo] + [(q - 1.62, q + 1.62, 24.02, 26.30) for q in lo]
    putz(g, w, 0, LO, F)
    for s in A:
        hauptgeschoss(g, w, s)
        einzel(g, w, s, 17.25)
        einzel(g, w, s, 20.50)
    for s in D:
        doppel(g, w, s, 24.0, 2.12)
    for q in lo:
        loggia(g, w, q)


def seitenfront(g, w, X):
    """Süd- und Nordfront; X rechnet den Abstand vom Winkel in die Wandkoordinate um"""
    L = w.L
    sp = lambda a, b: tuple(sorted((X(a), X(b))))
    pfeiler(g, w, *sp(1.65, 2.52), .87)
    pfeiler(g, w, *sp(5.65, 6.52), .87)
    a, b = sp(0, .60)
    pfeiler(g, w, a, b, .87, links=X(0) > 1, rechts=X(0) < 1)
    a, b = sp(7.55, L)
    pfeiler(g, w, a, b, 1.75, links=X(L) > 1, rechts=X(L) < 1, hinten=False)
    g.rect(w, 0, L, YG, 6.10, 0, 'WPlatten', **ST)
    steinwand(g, w, 0, L, [(X(4.06), 1.42, .73)])
    for c in (2.05, 6.07):
        pilaster(g, w, X(c))
    maeander(g, w, 0, L, [X(2.05), X(6.07)], 0 if X(0) < 1 else 1)
    E, D = (2.83, 5.28), (2.13, 5.95)
    F = [(X(c) - .8, X(c) + .8, y, y + h) for c in E for y, h in ((13.66, 3.0), (17.25, 2.33), (20.50, 2.33))]
    F += [(X(c) - 1.455, X(c) + 1.455, 24.0, 26.12) for c in D]
    putz(g, w, 0, L, F)
    for c in E:
        hauptgeschoss(g, w, X(c), True)
        einzel(g, w, X(c), 17.25)
        einzel(g, w, X(c), 20.50)
    for c in D:
        doppel(g, w, X(c), 24.0, 2.12)


def verbindung(g, w, X, offen):
    """zurückgesetzter Bau mit zwei Achsen; offen: Bogengang wie am Altmarkt, sonst verglaste Bögen"""
    L, C = w.L, (3.12, 7.12)
    k = sorted(X(c) for c in C)
    B_ = [(c, 1.0 if not offen else 1.42, 4.0 if not offen else KA) for c in k]
    if lmlib.FLACH:
        g.rect(w, 0, L, -.4, 6.10, 0, 'WSandstein', **ST)
        for c, r, y in B_:
            g.scheibe_raum(w, c - r * .95, c + r * .95, U, y + .8, .03, 4)
    else:
        bogenwand(g, w, 0, L, -.6, 6.10, B_, 0, 'WSandstein')
        for c, r, y in B_:
            t = -.62 if offen else -.38
            bogenrand(g, w, c, r, y, t, 0, .24, .045, 'ASims')
            pfeilerseiten(g, w, c, r, -.6, y, t, 0, 'WSandstein', .18, .05)
            if not offen:
                bogenfenster(g, w, c, r, y, t + .06)
                LAMPEN.append((f3(w, c, -2.0, 4.3), 150.0))
    if offen:
        v = Wand([w.xz(L, -.62), w.xz(0, -.62)])
        if not lmlib.FLACH:
            bogenwand(g, v, 0, v.L, -.6, DECKE, [(L - c, r, y) for c, r, y in B_[::-1]], 0, 'WSandstein')
    steinwand(g, w, 0, L, [(c, 1.48, .735) for c in k])
    g.rect(w, 0, L, YF, YK, 0, 'WSandstein', **ST)
    F = [(c - .8, c + .8, 13.66, 16.66) for c in k] + [(c - br, c + br, y, y + h) for c in k for y, h, br in ((17.25, 2.36, 1.33), (20.50, 2.36, 1.33), (24.0, 2.12, 1.33))]
    putz(g, w, 0, L, F)
    for c in k:
        hauptgeschoss(g, w, c, True)
        for y, h in ((17.25, 2.36), (20.50, 2.36), (24.0, 2.12)):
            doppel(g, w, c, y, h, 1.33, 1.02, .19)
    for a, b in ((0, 1.36), (4.78, 5.46), (8.55, L)):
        streifen(g, w, *sorted((X(a), X(b))))


def bogenfenster(g, w, c, r, y, d):
    """rundbogiges Schaufenster mit dunklem Metallrahmen und Kämpfer"""
    if lmlib.GROB:
        g.scheibe_raum(w, c - r, c + r, U, y, d, 4)
        g.scheibe(w, c, y, [(r, d), (0, d)], 10, 'ADunkel', **N0)
        return
    A = np.linspace(math.pi, 0, 21)
    ri = himmel(w)
    g.scheibe_klar(w, c - r, c + r, U + .35, y, d, ri)
    P = [(c + r * math.cos(a), y + r * math.sin(a)) for a in A]
    g.scheibe_klar(w, c - r * .82, c + r * .82, y, y + r * .52, d, ri)
    g.sweep('GRahmenS', [(c - r, U)] + P + [(c + r, U)], [(0, d - .04), (0, d + .05), (-.06, d + .05), (-.06, d - .04)], w=w, plane='v', **N0)
    g.poly('ADunkel', [f3(w, s, d - .02, v) for s, v in P if v > y + r * .5], n=(w.n[0][0], 0, w.n[0][1]), **N0)
    for q in (-.34, .34):
        kasten(g, w, c + q - .025, c + q + .025, U, y + .9 * r, d - .03, d + .04, 'GRahmenS', 'flr')
    for u, o in ((y - .05, y + .05), (U + .30, U + .38)):
        kasten(g, w, c - r, c + r, u, o, d - .03, d + .05, 'GRahmenS', 'ftb')
    g.rect(w, c - r, c + r, U - .1, U + .31, d, 'GRahmenS', **N0)
    raumkasten(g, w, c - r - .4, c + r + .4, U, 5.05, d - .10, d - 3.6, 'GIWand', 'GIBoden')
    for i in range(3):
        puppe(g, w, c - .62 + .62 * i, d - .75, U + .35, kleid=('GKleid', 'GKleidH', 'GKleidB')[i], h=1.55)
    kasten(g, w, c - r, c + r, U, U + .35, d - 1.2, d - .12, 'GISockel', 'ft')


# ---------------------------------------------------------------- Gang unter der Ostfront
def gang(g):
    v = Wand([WO.xz(0, DW - TG), WO.xz(LO, DW - TG)])                                # so liegt die Ladenfront TG in der Tiefe DW
    a, b = .86, LO - .86
    L = [('cafe', 'KAFFEE', 0), ('cafe', '', 1), ('waren', 'MARKTHALLE', 0), ('cafe', '', 1), ('cafe', 'RESTAURANT', 1), ('waren', 'FEINKOST', 0), ('cafe', '', 1), ('cafe', 'EIS', 0)]
    ladenfront(g, v, a, b, FELDER, L)
    g.poly('GPlatten', [p3(0, 0, U), p3(LO, 0, U), p3(LO, -9.0, U), p3(0, -8.96, U)], n=(0, 1, 0), **ST)
    for w in (WO, WN, WS):
        g.rect(w, 0, w.L, -.5, U, 0, 'GPlatten', **ST)
    # Unterseite des Architravs und Decke
    t = -1.15
    if lmlib.FLACH:
        return
    for s0, s1, d0, d1 in ((0, LO, t, 0), (0, .87, DW, t), (LO - .87, LO, DW, t)):
        g.poly('WSandstein', [p3(s0, d0, YG), p3(s1, d0, YG), p3(s1, d1, YG), p3(s0, d1, YG)], n=(0, -1, 0), **ST)
    w = Wand([WO.xz(LO, t), WO.xz(0, t)])
    g.rect(w, .87, LO - .87, YG, DE + .3, 0, 'WSandstein', **ST)
    for w in (Wand([WO.xz(.87, 0), WO.xz(.87, DW)]), Wand([WO.xz(LO - .87, DW), WO.xz(LO - .87, 0)])):
        g.rect(w, 0, w.L, YG, DE + .3, 0, 'WSandstein', **ST)
    if lmlib.GROB:
        g.poly('ADecke', [p3(.87, DW, DE), p3(LO - .87, DW, DE), p3(LO - .87, t, DE), p3(.87, t, DE)], n=(0, -1, 0), **N0)
        return
    n = 16
    e = (LO - 1.74) / n
    m, h, r = (DW + t) / 2, 1.55, .62                                                # Mitte, halbe Länge der Geraden, Radius der Mulden

    def oval(s, r, h, k=9):
        A = np.linspace(-math.pi / 2, math.pi / 2, k)
        return [(s + r * math.sin(a), m + h + r * math.cos(a)) for a in A] + [(s - r * math.sin(a), m - h - r * math.cos(a)) for a in A]
    for i in range(n):
        s0 = .87 + e * i
        c = s0 + e / 2
        O = oval(c, r, h)
        R = mit_loechern([(s0, DW), (s0 + e, DW), (s0 + e, t), (s0, t)], [O])
        g.poly('ADecke', [p3(s, d, DE) for s, d in R], n=(0, -1, 0), **N0)
        # goldgelbe Mulde, in der Mitte der Schlitz mit Messingstäben
        K = [(oval(c, r, h), DE, 'ADeckeGelb'), (oval(c, r - .08, h), DE + .15, 'ADeckeGelb'), (oval(c, r - .20, h), DE + .20, 'ADecke'), (oval(c, r - .36, h - .1), DE + .20, 'ADunkel')]
        for (P, y0, mat), (Q, y1, _) in zip(K[:-1], K[1:]):
            for j in range(len(P)):
                k = (j + 1) % len(P)
                g.poly(mat, [p3(*P[j], y0), p3(*P[k], y0), p3(*Q[k], y1), p3(*Q[j], y1)], **N0)
        P = K[-1][0]
        g.poly('ADunkel', [p3(s, d, DE + .20) for s, d in P], n=(0, -1, 0), **N0)
        vor, g.grp = g.grp, 'nah'
        Z = oval(c, r - .30, h - .05, 9)
        for j in range(len(Z)):
            a_, b_ = np.array(Z[j]), np.array(Z[(j + 1) % len(Z)])
            k = max(1, int(np.hypot(*(b_ - a_)) / .085))
            for q in range(k):
                x = a_ + (b_ - a_) * (q + .5) / k
                y = np.array([c + (x[0] - c) * .30, x[1]])
                g.tube('AMessing', [p3(*x, DE + .185), p3(*y, DE + .165)], .009, 4, **N0)
        g.grp = vor
        if i % 2 == 0:
            LAMPEN.append((p3(c + e / 2, m, DE - .35), 170.0))
    # Eingangsnischen neben den Ladenwänden, vom Süd- und vom Nordende her offen
    for s0, s1, w in ((0, 1, WS), (0, 1, WN)):
        X = (lambda b: b) if w is WS else (lambda b: w.L - b)
        a, b = sorted((X(.60), X(1.65)))
        tief = -3.4
        for q, f in ((a, 'r'), (b, 'l')):
            k = (q - 1, q) if f == 'r' else (q, q + 1)
            wangen(g, w, *k, U, DECKE, tief, -.86, 'WSandstein', f, **ST)
        wangen(g, w, a, b, YG, YG + 1, tief, -.86, 'APutzHell', 'b', **N0)
        g.rect(w, a, b, U, YG, tief, 'GRahmenS', **N0)
        for y0, y1 in ((U + .10, 3.0), (3.12, 4.6)):
            g.scheibe_raum(w, a + .10, b - .10, y0, y1, tief + .02, 4)
        LAMPEN.append((f3(w, (a + b) / 2, -1.9, 4.6), 60.0))
    if not lmlib.GROB:                                                               # neutraler Schriftzug vor dem Architrav
        for q, mm in ((0, 'GSchriftRand'), (.04, 'AGold')):
            schrift(g, WO, FELDER[3], 5.42, .56, 'KAFFEEHAUS', .10 + q, mm, dick=.17 if q else .22)


# ---------------------------------------------------------------- Dach, Lichthof, Rückseite
def dach(g):
    z = 'AZiegelAlt'
    h = lambda a: EH + a + EB
    n0, s0 = LO + EB, -EB                                                            # Traufkanten Nord und Süd des Kopfbaus
    wn, ws = -9.0 + EB, NB - EB                                                      # Traufe der Verbindungsbauten im Osten, Westtraufe
    en, es = LO + LK + EB, -LQ - EB
    i, k = KR, KP
    F, P = h(i), h(k)
    R = [(LO - i, -i), (LO - i, NB + i), (i, NB + i), (i, -i)]                        # Firstkranz
    f = lambda Q: g.dach(z, [p3(*q) for q in Q], age=.35, ash=0)
    f([(s0, EB, EH), (n0, EB, EH), (LO - i, -i, F), (i, -i, F)])
    f([(n0, EB, EH), (n0, wn, EH), (LO - k, -9.0 - k, P), (LO - k, NB + k, P), (LO - i, NB + i, F), (LO - i, -i, F)])
    f([(s0, EB, EH), (i, -i, F), (i, NB + i, F), (k, NB + k, P), (k, -9.0 - k, P), (s0, wn, EH)])
    we = LO + LK                                                                     # hier beginnt die Altmarktzeile
    f([(we, ws, EH), (es, ws, EH), (es + EB + k, NB + k, P), (k, NB + k, P), (i, NB + i, F), (LO - i, NB + i, F), (LO - k, NB + k, P), (we, NB + k, P)])
    f([(es, ws, EH), (es, wn, EH), (es + EB + k, -9.0 - k, P), (es + EB + k, NB + k, P)])
    f([(es, wn, EH), (s0, wn, EH), (k, -9.0 - k, P), (es + EB + k, -9.0 - k, P)])
    # Nordende: Walm, in den das Dach der Altmarktzeile einschneidet
    en1, ye = en - EB - k, -15.2
    f([(n0, wn, EH), (en, wn, EH), (en1, -9.0 - k, P), (LO - k, -9.0 - k, P)])
    f([(en, wn, EH), (en, ye, EH), (en1, ye - k - EB, P), (en1, -9.0 - k, P)])
    if not lmlib.FLACH:
        f([(en, ye, EH), (en, -21.25, 32.92), (en1, ye - k - EB, P)])
        f([(en, -21.25, 32.92), (en1, -22.3, P), (en1, ye - k - EB, P)])
    for a, b in (((es + EB + k), k), (LO - k, we)):
        g.poly('GKies', [p3(a, NB + k, P), p3(b, NB + k, P), p3(b, -9.0 - k, P), p3(a, -9.0 - k, P)], n=(0, 1, 0), **ST)
    # Lichthof
    a0, a1, b0, b1, ys, yb = 10.0, LO - 10.0, -18.0, -10.0, 23.6, 13.3
    Y = h(i) - (10.0 - i)
    W = [(a1, b1), (a1, b0), (a0, b0), (a0, b1)]
    for (p, q), (u, v) in zip(list(zip(R, R[1:] + R[:1])), list(zip(W, W[1:] + W[:1]))):
        f([(*p, F), (*q, F), (*v, Y), (*u, Y)])
    if lmlib.FLACH:
        g.poly('ADunkel', [p3(s, d, 24.0) for s, d in W], n=(0, 1, 0), **N0)
        return
    X = [(a1, b1), (a1, b0), (a0, b0), (a0, b1)]
    for j in range(4):
        w = Wand([WO.xz(*X[j]), WO.xz(*X[(j + 1) % 4])])
        w = w if w.n[0] @ (np.array(WO.xz(LO / 2, -14)) - np.array(w.xz(w.L / 2))) > 0 else Wand([WO.xz(*X[(j + 1) % 4]), WO.xz(*X[j])])
        u = ys if j == 1 else yb
        N = max(1, int(w.L / 2.7))
        H = [(w.L * (q + .5) / N - .5, w.L * (q + .5) / N + .5, y, y + 1.6) for q in range(N) for y in (14.6, 17.8, 21.0, 24.4, 27.0) if y > u]
        felder(g, w, 0, w.L, u, Y + .05, [] if lmlib.GROB else H, 0, 'APutzHof')
        for r in H if not lmlib.GROB else ():
            leibung(g, w, *r, -.15, 0, 'APutzHof', 'lrtb', **ST)
            fluegel(g, w, *r, -.14, 2, (), 3)
    v = Wand([WO.xz(a0, b0 + 2.6), WO.xz(a1, b0 + 2.6)])
    g.rect(v, 0, v.L, yb, ys, 0, 'APutzHof', **ST)
    g.poly('GKies', [p3(a0, b0, ys), p3(a1, b0, ys), p3(a1, b0 + 2.6, ys), p3(a0, b0 + 2.6, ys)], n=(0, 1, 0), **ST)
    g.poly('GKies', [p3(a0, b0 + 2.6, yb), p3(a1, b0 + 2.6, yb), p3(a1, b1, yb), p3(a0, b1, yb)], n=(0, 1, 0), **ST)
    if not lmlib.GROB:
        for a, b, d in ((i, LO - i, -i), (i, LO - i, NB + i)):
            g.tube('GFirst', [p3(a, d, F + .03), p3(b, d, F + .03)], .12, 6, **N0)
        for s in (i, LO - i):
            g.tube('GFirst', [p3(s, -i, F + .03), p3(s, NB + i, F + .03)], .12, 6, **N0)
        for a, b in (((s0, EB, EH), (i, -i, F)), ((n0, EB, EH), (LO - i, -i, F)), ((es, wn, EH), (es + EB + k, -9.0 - k, P)), ((es, ws, EH), (es + EB + k, NB + k, P)), ((en, wn, EH), (en1, -9.0 - k, P))):
            g.tube('GFirst', [p3(*a), p3(*b)], .11, 6, **N0)
    for j in range(-2, 3):
        rundgaube(g, WO, M + 5.25 * j)
    w = Wand([WO.xz(we, NB), WO.xz(-LQ, NB)])
    for s in (4.0, 12.5, 21.0, 30.0, 38.5, 47.0):
        rundgaube(g, w, s)


def rundgaube(g, w, c, d=-.40, h=.56):
    """kleine Dachgaube mit Segmentdach dicht hinter der Traufe"""
    y0, y1, st = EH + .55, 28.70, .30
    t = lambda y: EB - (y - EH)
    X = np.linspace(-h, h, 9 if not lmlib.GROB else 5)
    Y = y1 + st * (1 - (X / h) ** 2)
    if lmlib.FLACH:
        g.rect(w, c - h, c + h, y0, y1 + .2, d, 'APutzHell', **ST)
        return
    if lmlib.GROB:
        g.rect(w, c - h, c + h, y0, y1, d, 'APutzHell', **ST)
        g.scheibe_raum(w, c - .36, c + .36, y0 + .22, y1 - .04, d + .02, 3)
    else:
        op = lmlib.Op(c, .76, y0 + .20, y1 - .24, 'seg', rise=.20, n=8)
        g.panel(w, c - h, c + h, y0, y1, [op], d=d, mat='APutzHell', **ST)
        g.sweep('AHolz', op.contour(), [(.08, d), (.08, d + .03), (0, d + .03), (0, d - .10)], w=w, plane='v', **N0)
        g.scheibe_raum(w, c - .38, c + .38, y0 + .20, y1 - .03, d - .09, 3)
        for p, q, u, o in ((-.025, .025, y0 + .2, y1 - .04), (-.38, .38, y0 + .74, y0 + .78), (-.38, .38, y0 + .2, y0 + .27), (-.38, -.33, y0 + .2, y1 - .2), (.33, .38, y0 + .2, y1 - .2)):
            kasten(g, w, c + p, c + q, u, o, d - .09, d - .05, 'AHolz', 'flrtb')
    g.between(w, c + X, np.full(len(X), y1 - .001), Y, d, 'APutzHell', **ST)
    P = [(c + x * 1.13, y) for x, y in zip(X, Y)]
    g.sweep('ABlei', P, [(.09, t(y1 + st) - .3), (.09, d + .16), (.02, d + .16), (0, d + .06), (0, d)], w=w, plane='v', **N0)
    for q in (-1, 1):
        s = c + q * h
        n = np.array(w.t[0]) * q
        g.poly('ABlei', [f3(w, s, d, y0 - .1), f3(w, s, d, y1), f3(w, s, t(y1), y1)], n=(n[0], 0, n[1]), **N0)


def rueckwand(g):
    """Westwand: vorn ein dreigeschossiger Steinbau mit Terrasse, darüber gelber Putz mit Fensterpaaren und einer Reihe Balkone.
    Gliederung nach Fotos von 2010 und 2013 (vor und beim Bau des Glasanbaus), Achsmaß angenommen"""
    a, b = -LQ, LO + LK
    w = Wand([WO.xz(b, NB), WO.xz(a, NB)])
    A = [2.6, 6.9] + [11.0 + 4.2 * i for i in range(8)] + [47.4, 51.7]
    Y = [(10.75, 2.16), (14.0, 2.16), (17.25, 2.33), (20.50, 2.33), (24.0, 2.12)]
    balkon = (1, 5, 10)
    F = [(s - 1.33, s + 1.33, y, y + h) for s in A for y, h in Y]
    putz(g, w, 0, w.L, F, TERR - .2)
    for i, s in enumerate(A):
        for y, h in Y:
            doppel(g, w, s, y, h, 1.33, 1.02, .19)
        if i in balkon and not lmlib.FLACH:
            for y in (13.7, 16.95, 20.2):
                kasten(g, w, s - 1.75, s + 1.75, y - .18, y, 0, 1.55, 'GMetallH', 'flrtb')
                g.rect(w, s - 1.75, s + 1.75, y + .05, y + 1.0, 1.54, 'GGlasF', uvo=(0, 0), age=0, ash=.3)
                if not lmlib.GROB:
                    rohr(g, w, s - 1.75, s + 1.75, y + 1.03, 1.54, .025)
                    for q in (-1.75, 0, 1.75):
                        kasten(g, w, s + q - .02, s + q + .02, y, y + 1.03, 1.52, 1.56, 'GChrom', 'flr')
    P = [WO.xz(b, NB), WO.xz(a, NB), WO.xz(a, -15.0)]
    for prof in (STOCK_C, TRAUF_C):
        g.sweep('ASims', P, prof, **EIS)
    # Steinbau bis unter die Terrasse
    q = [WO.xz(b, NV), WO.xz(a, NV), WO.xz(a, NB + .1)]
    for i, (u, v) in enumerate(zip(q[:-1], q[1:])):
        k = Wand([u, v])
        X = [k.L - 1.15 - 2.1 * j for j in range(4)] if i == 0 else [1.75]            # der Rest liegt hinter dem Glasanbau
        H = [(x - .55, x + .55, y, y + 1.85) for x in X for y in (1.40, 4.30, 7.30)]
        felder(g, k, 0, k.L, -.6, TERR, [] if lmlib.FLACH else H, 0, 'WSandstein')
        for h in H if not lmlib.FLACH else ():
            if not lmlib.GROB:
                leibung(g, k, *h, -.22, 0, 'ASims', 'lrtb', **ST)
                kasten(g, k, h[0] - .10, h[1] + .10, h[2] - .12, h[2], 0, .06, 'ASims', 'flrtb', **ST)
            fluegel(g, k, *h, .02 if lmlib.GROB else -.20, 2, (.62,), 0)
        g.sweep('ASims', [(0, 0), (k.L, 0)], [(0, y) if n == 0 else (d, y) for n, (d, y) in enumerate(TERR_W)], w=k, **EIS)
    g.poly('GPlatten', [p3(a, NV - .3, TERR), p3(b, NV - .3, TERR), p3(b, NB, TERR), p3(a, NB, TERR)], n=(0, 1, 0), **ST)
    if not lmlib.GROB:                                                               # Postamente und Geländer der Terrasse
        k = Wand([WO.xz(b, NV), WO.xz(a, NV)])
        X = [k.L - .32 - 4.2 * j for j in range(13)]
        for x in X:
            kasten(g, k, x - .32, x + .32, TERR - .05, TERR + .92, -.50, .02, 'WSandstein', 'flr', **ST)
            kasten(g, k, x - .37, x + .37, TERR + .92, TERR + 1.02, -.55, .07, 'ASims', 'flrtb', **ST)
            v = Wand([k.xz(x + .32, -.50), k.xz(x - .32, -.50)])
            g.rect(v, 0, .64, TERR, TERR + .92, 0, 'WSandstein', **ST)
        for y in (.30, .62, .95):
            rohr(g, k, X[-1], X[0], TERR + y, -.24, .018, 'GMetallDunkel')
    v = Wand([WO.xz(b, -20.8), WO.xz(b, NB)])                                        # Versatz gegen die Rückwand der Altmarktzeile
    g.poly('APutzGelb', [p3(b, NB, 5.0), p3(b, -26.0, 5.0), p3(b, -26.0, EH), p3(b, -20.8, EH), p3(b, -20.8, 31.9), p3(b, NB + KP, 31.9), p3(b, NB, EH)], n=(v.n[0][0], 0, v.n[0][1]), **ST)


def enden(g):
    """Schmalseiten der Verbindungsbauten über den Nachbardächern"""
    # Süd: Putz bis zur Westwand
    q = WO.xz(-LQ, NB)
    w = Wand([q, PF])
    g.rect(w, 0, w.L, -.6, YT + .05, DP, 'APutzGelb', **ST)
    g.rect(w, w.L - 1.0, w.L, -.6, YK, 0, 'WSandstein', **ST)
    streifen(g, w, w.L - .95, w.L + DP)
    # Nord: über der Terrasse bis an die Attika der Altmarktzeile
    w = Wand([PD, WO.xz(LO + LK, -17.0)])
    g.rect(w, 0, .72, -.6, TERR, 0, 'WSandstein', **ST)
    g.rect(w, 0, w.L, TERR - .4, YK, 0, 'WSandstein', **ST)
    g.rect(w, 0, w.L, YK - .02, YT + .05, DP, 'APutzGelb', **ST)
    streifen(g, w, -DP, 1.05)
    streifen(g, w, 4.15, 4.75)


def gesimse(g):
    P = umlauf()
    g.sweep('ASims', P[1:-1], GURT_C, **EIS)
    g.sweep('ALeiste', P[1:-1], [(.31, 6.40), (.335, 6.40), (.335, 6.44), (.0, 6.47)], **N0)
    g.sweep('ASims', P, KRANZ_C, **EIS)
    g.sweep('ALeiste', P, [(.41, 13.16), (.435, 13.16), (.435, 13.20), (-.02, 13.24)], **N0)
    g.sweep('ASims', P, STOCK_C, **EIS)
    g.sweep('ASims', P, TRAUF_C, **EIS)
    if lmlib.GROB:
        return
    g.sweep('ASims', P[2:-2], FUSS_C, **EIS)
    g.sweep('AKupfer', P, [(.48, 26.90), (.50, 26.90), (.50, 26.95), (.30, 26.98)], **N0)
    g.sweep('GMetallDunkel', P, [(.40, 26.94), (.44, 26.90), (.52, 26.92), (.56, 27.02), (.53, 27.02), (.50, 26.95), (.42, 26.98)], **N0)
    for w, s in ((KS, KS.L - .14), (KN, .14), (KS, -.10)):                           # Fallrohre in den Winkeln
        x = w.xz(s, .14)
        g.tube('AFallrohr', [(x[0], U, x[1]), (x[0], 26.5, x[1])], .062, 8, **N0)
        for y in np.arange(2.0, 26.0, 2.9):
            g.lathe('AFallrohr', x, [(.062, y), (.074, y + .01), (.074, y + .07), (.062, y + .08)], 8, **N0)


# ---------------------------------------------------------------- Zusammenbau
def bogengang_nord(g):
    """Fortsetzung des Bogengangs im nördlichen Verbindungsbau: Boden, Decke, Ladenfront, Übergang in den Pfeilergang"""
    w, L = KN, LK
    k = [L - 7.12, L - 3.12]
    ladenfront(g, w, 0, L, sorted(k), [('mode', '', 1), ('buch', 'BUCH', 0)])
    g.poly('GPlatten', [f3(w, 0, 0, U + .001), f3(w, L, 0, U + .001), f3(w, L, TG, U + .001), f3(w, 0, TG, U + .001)], n=(0, 1, 0), **ST)
    g.rect(w, 0, L, -.5, U, 0, 'GPlatten', **ST)
    g.poly('APutzHell', [f3(w, 0, TW, DECKE), f3(w, L, TW, DECKE), f3(w, L, TG, DECKE), f3(w, 0, TG, DECKE)], n=(0, -1, 0), **ST)
    gangdecke(g, w, 0, L, [sum(k) / 2], k)
    if not lmlib.FLACH:                                                              # Südende: Wand mit Tür zum Kopfbau
        v = Wand([w.xz(0, TG), w.xz(0, TW)])
        g.rect(v, 0, v.L, -.6, DECKE, 0, 'WSandstein', **ST)
        kasten(g, v, 1.2, 2.8, U, 3.6, 0, .05, 'GRahmenS', 'flrt')
        g.scheibe_raum(v, 1.3, 2.7, U + .1, 3.5, .06, 4)


def bau():
    g = Geo()
    LAMPEN.clear()
    ostfront(g)
    seitenfront(g, WS, lambda b: b)
    seitenfront(g, WN, lambda b: LN - b)
    verbindung(g, KS, lambda b: b, False)
    verbindung(g, KN, lambda b: LK - b, True)
    gang(g)
    bogengang_nord(g)
    gesimse(g)
    enden(g)
    rueckwand(g)
    dach(g)
    kollision(g)
    return an_ort(g, MITTE)


def kollision(g):
    k = lambda s0, s1, d0, d1, y0, y1: g.kol([WO.xz(s0, d1), WO.xz(s1, d1), WO.xz(s1, d0), WO.xz(s0, d0)], y0, y1)
    for s in PFEILER:
        k(s - .445, s + .445, -1.15, 0, -.6, YG)
    k(0, 1.75, -1.41, 0, -.6, YG)
    k(LO - 1.75, LO, -1.41, 0, -.6, YG)
    for s0, s1 in ((0, .87), (LO - .87, LO)):
        for b0, b1 in ((5.65, 6.52), (1.65, 2.52), (0, .60)):
            k(s0, s1, -9 + b0, -9 + b1, -.6, YG)
    k(.86, LO - .86, NB, DW, -.6, YG)
    k(0, LO, NB, 0, YG, EH)
    k(-LQ, LO + LK, NV, NB, -.6, TERR)
    k(-LQ, 0, NB, -9.0, -.6, EH)
    k(LO, LO + LK, NB, -9.0, DECKE, EH)
    k(LO, LO + LK, NB, -9.0 + TG, -.6, DECKE)
    for a, b in ((0, LK - 7.12 - 1.42), (LK - 7.12 + 1.42, LK - 3.12 - 1.42), (LK - 3.12 + 1.42, LK)):
        g.kol([KN.xz(a, 0), KN.xz(b, 0), KN.xz(b, TW), KN.xz(a, TW)], -.6, DECKE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
