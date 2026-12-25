"""Hotel Altmarkt 7 (An der Kreuzkirche 2): Sandsteinplatten im wilden Verband, bündige Festverglasung neben tief sitzenden Flügeln, Holztafeln, Ziegeldach mit Blechgauben.

Gemessen: Nordfront aus einem entzerrten Foto (Kamera über das vermessene Haus Altmarkt 10 gelöst, dazu die eigenen Waagerechten; Höhen am Nachbarhaus geprüft),
Ostfront bis Achse 6 aus einem Foto mit parallelen Senkrechten, Maßstab über die Gauben; Westfront aus einem Schrägfoto von Süden (Passpunkte Gauben, Reste unter
2,5 Bildpunkten); alle Gauben, Dachneigung, First, Lage der Attika, Innenhof und Nordostflügel aus den Laserdaten, Grundriss aus dem Kataster.
Angenommen: Ostfront ab Achse 7 (Reihe fortgesetzt), Südfront unter der Traufe, Hofwände, Innenräume, Teilung der Halle unter dem Nordostflügel, Neigung des Vordachs.
Schriftzüge neutral.
"""
import awlib
from awlib import *
from stadtlib import mit_loechern
from amlib import ST

MITTE = (555.0, 194.0)
INFO = info('a7.glb', MITTE, ao_weite=6.0, teilhoehe=6.5, notes='Hotel Altmarkt 7')

F0, KN, NW, SW, SE, IN, F1 = (586.77, 163.61), (543.79, 163.96), (528.33, 163.23), (530.02, 218.23), (568.54, 227.82), (577.58, 176.70), (587.20, 176.37)
A_NE, A_NW, A_SW, A_SE = (579.16, 165.78), (528.76, 163.67), (530.43, 217.90), (568.27, 227.32)     # Attika, im Norden schräg zur Front
WA, WB, WW, WS, WE, FS, FO = (Wand([a, b]) for a, b in ((F0, KN), (KN, NW), (NW, SW), (SW, SE), (SE, IN), (IN, F1), (F1, F0)))
DN, DW, DS, DO = (Wand([a, b]) for a, b in ((A_NE, A_NW), (A_NW, A_SW), (A_SW, A_SE), (A_SE, A_NE)))
KRANZ = [A_NE, A_NW, A_SW, A_SE]

U, SO, LO, PT = .92, 1.24, 7.60, -.70                                                # Boden, Granitsockel, Sturz des Erdgeschosses, Pfeilertiefe
REIHEN = [(9.13 + 3 * i, 11.12 + 3 * i) for i in range(4)]
SIMS, ATT, TRAUFE = (21.05, 21.28), (21.36, 23.18), (23.72, 23.92)
FIRST, NEIG = 30.72, 1.42
TIEF = (FIRST - TRAUFE[1]) / NEIG                                                    # Lage des Firstes hinter der Attikawand
FLACH_Y = 30.55
SCHICHT, NULL = 1 / 3, .13                                                           # drei Schichten je Meter, eine Fuge auf jeder Fensterkante
VORDACH = (13.0, 5.30, 5.70, 3.0)
GANG = -3.40                                                                         # Glaswand im Gang der Ostseite, Deckenleuchten im Foto 1,7 m hinter der Front

# Fensterachsen: (von, bis, Art); n bündig, t Holztafel links, d tief, e breite Öffnung mit Holztafel rechts
NA = [(.55, 2.45, 'n'), (3.50, 6.30, 't')] + [(a, b, 't') for a, b in ((7.45, 10.32), (11.38, 14.28), (15.35, 18.22), (19.30, 22.18), (23.25, 26.12), (27.20, 30.08), (31.12, 34.00), (35.02, 37.90), (38.94, 41.80))]
NB = [(.35, 2.23, 'n'), (4.22, 6.12, 'n'), (8.09, 9.98, 'n'), (11.95, 13.83, 'n')]
CE = [2.46 + 3.90 * k for k in range(13)]
CW = [3.77 + 3.70 * k for k in range(14)]
CS = [3.27 + 3.75 * k for k in range(10)]
TIEF_W = {(3, 5), (3, 10), (2, 2), (2, 7), (1, 12), (0, 4), (0, 9)}                  # (Reihe von unten, Achse), aus dem Foto
TIEF_O = {(3, 1), (3, 6), (3, 10)}
TIEF_S = {(3, 3), (2, 7), (1, 1), (0, 5), (3, 8)}
HOLZ_N = [(6.30, 7.45, 1), (30.08, 31.12, 2), (14.28, 15.35, 3)]                     # Tafeln anstelle eines Pfeilers: von, bis, Reihe

ECKE = 12.40                                                                         # Nordwand der offenen Ecke im Südosten (Ostfront, von Süden)

LAMPEN = []
RAND = 'YRahmen'


def st(g, f):
    """f() zeichnet Stein; danach liegen die Lagerfugen im Schichtmaß auf den Fensterkanten"""
    vor = {k: len(v) for k, v in g.ch.items()}
    f()
    for k, L in g.ch.items():
        if k[1] == 'YStein':
            for t in L[vor.get(k, 0):]:
                t[2][:, 1] -= NULL


def stein(g, w, s0, s1, y0, y1, ops, d=0.0):
    st(g, lambda: felder(g, w, s0, s1, y0, y1, ops, d, 'YStein'))


def laibung(g, w, a, b, u, o, d0, d1, f):
    st(g, lambda: leibung(g, w, a, b, u, o, d0, d1, 'YStein', f, **ST))


# ---------------------------------------------------------------- Fenster
def rahmen(g, w, a, b, u, o, d, r=.055, vor=.055, mat=RAND):
    kasten(g, w, a, a + r, u, o, d, d + vor, mat, 'flr')
    kasten(g, w, b - r, b, u, o, d, d + vor, mat, 'flr')
    kasten(g, w, a + r, b - r, u, u + r, d, d + vor, mat, 'ft')
    kasten(g, w, a + r, b - r, o - r, o, d, d + vor, mat, 'fb')


def holz(g, w, a, b, u, o, d=-.035):
    """Eichentafel aus senkrechten Brettern"""
    if lmlib.GROB:
        g.rect(w, a, b, u, o, d + .045 if lmlib.FLACH else d, 'YHolz', **N0)
        return
    n = max(2, int(round((b - a) / .16)))
    for i in range(n):
        x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        g.rect(w, x0, x1 - .006, u, o, d, 'YHolz', uvo=(i * .37, i * .81), **ST)
        g.rect(w, x1 - .006, x1, u, o, d - .012, RAND, **N0)


def fenster(g, w, a, b, u, o, art, d=0.0, raum=3):
    if lmlib.FLACH:
        g.scheibe_raum(w, a, b, u, o, d + .03, raum)
        return
    fl = .62                                                                         # Breite des tief sitzenden Lüftungsflügels
    if art in 'de':
        t = d - .36
        e = b - .80 if art == 'e' else b
        laibung(g, w, a, b, u, o, t, d, 'lrt')
        kasten(g, w, a, b, u - .02, u + .015, t, d + .04, RAND, 'ft')
        if art == 'e':
            holz(g, w, e, b, u + .015, o, d - .035)
            wangen(g, w, e, b, u + .015, o, t, d - .035, 'YHolz', 'l', **ST)
        m = a + fl + .10
        for x0, x1 in ((a, m), (m, e)):
            g.scheibe_raum(w, x0, x1, u + .015, o, t, raum)
            if not lmlib.GROB:
                rahmen(g, w, x0, x1, u + .015, o, t, vor=.085 if x0 == a else .055)
        return
    x = a
    if art == 't':
        x = a + .35
        holz(g, w, a, x, u, o, d - .02)
        laibung(g, w, a, x, u, o, d - .02, d, 'lt')
    m, t = b - fl, d - .26
    g.scheibe_raum(w, x, m, u, o, d + .005, raum)                                    # Festverglasung bündig mit dem Stein
    g.scheibe_raum(w, m, b, u + .015, o, t, raum)
    laibung(g, w, m, b, u, o, t, d, 'rt')
    kasten(g, w, a - .01, b + .01, u - .02, u + .015, t, d + .045, RAND, 'flrtb' if not lmlib.GROB else 'f')
    wangen(g, w, x, m, u, o, t, d + .035, RAND, 'r', **N0)
    if not lmlib.GROB:
        rahmen(g, w, x, m, u + .015, o, d + .003, .045, .032)
        rahmen(g, w, m, b, u + .015, o, t, .05, .05)


def attikafenster(g, w, a, b, gross):
    u, o = ATT
    if lmlib.FLACH:
        g.scheibe_raum(w, a, b, u, o, .03, 3)
        return
    laibung(g, w, a, b, u, o, -.24, 0, 'lrt')
    kasten(g, w, a, b, u - .02, u + .012, -.24, .04, RAND, 'ft')
    g.scheibe_raum(w, a, b, u, o, -.24, 3)
    if lmlib.GROB:
        return
    X = [a, a + .52, b - .52, b] if gross else [a, b - .55, b]
    for x0, x1 in zip(X, X[1:]):
        rahmen(g, w, x0, x1, u, o, -.24, .045, .06 if x1 - x0 < .6 else .045)


# ---------------------------------------------------------------- Hauptwand
def front(g, w, F, unten, saat, s0=0.0, s1=None, tafeln=(), oben=SIMS[0], raum=3):
    """F: je Reihe eine Liste (von, bis, Art); unten: Öffnungen des Erdgeschosses (von, bis)"""
    s1 = w.L if s1 is None else s1
    ops = [(a, b, *REIHEN[r]) for r, R in enumerate(F) for a, b, _ in R] + [(a, b, *REIHEN[r]) for a, b, r in tafeln]
    if unten is None:
        stein(g, w, s0, s1, LO, oben, ops)
    else:
        stein(g, w, s0, s1, SO, oben, ops + [(a, b, SO, LO) for a, b in unten])
        felder(g, w, s0, s1, U - .5, SO, [(a, b, U - .5, SO) for a, b in unten], 0, 'YGranit')
    for r, R in enumerate(F):
        for a, b, art in R:
            fenster(g, w, a, b, *REIHEN[r], art, raum=raum)
    for a, b, r in tafeln:
        holz(g, w, a, b, *REIHEN[r], -.02)
        if not lmlib.GROB:
            kasten(g, w, a, b, REIHEN[r][0] - .02, REIHEN[r][0] + .015, -.02, .045, RAND, 'ftb')


def sims(g, w, s0=0.0, s1=None, d0=0.0, d1=0.0):
    """Metallgesims auf der Mauerkrone; d0, d1 verlängern es über die Ecken"""
    s1 = w.L if s1 is None else s1
    if lmlib.GROB:
        g.rect(w, s0, s1, SIMS[0], SIMS[1], .06, 'YBlech', **N0)
        return
    g.sweep('YBlech', [(s0 - d0, 0), (s1 + d1, 0)], [(0, SIMS[0]), (.03, SIMS[0]), (.03, SIMS[0] + .07), (.09, SIMS[0] + .10), (.09, SIMS[1]), (-.10, SIMS[1] + .01)], w=w, smooth=False, caps=True, **N0)


def erdgeschoss(g, w, a, b, saat, art=None, tief=-.45, tuer=False, text=None, farbe='ZSchrift', raum=True, oben_raum=3):
    """hohe Öffnung über zwei Geschosse: unten Schaufenster, dunkles Brüstungsblech, oben Festfeld und Flügel"""
    if lmlib.FLACH:
        g.scheibe_raum(w, a, b, U, 4.0, .03, 4)
        g.rect(w, a, b, 4.0, 4.85, .03, 'YTafel', **N0)
        g.scheibe_raum(w, a, b, 4.85, LO, .03, oben_raum)
        return
    laibung(g, w, a, b, SO, LO, tief, 0, 'lrt')
    leibung(g, w, a, b, U - .3, SO, tief, 0, 'YGranit', 'lr', **ST)
    wangen(g, w, a, b, U - 1, U, tief, 0, 'ZGranitBoden', 't', **ST)
    m = b - .78
    if lmlib.GROB:
        g.scheibe_raum(w, a, b, U, 4.0, tief, 4)
        g.rect(w, a, b, 4.0, 4.85, tief + .02, 'YTafel', **N0)
        g.scheibe_raum(w, a, b, 4.85, LO, tief, oben_raum)
        return
    ri = himmel(w)
    M = (a + b) / 2
    for x0, x1 in ((a, M), (M, b)):                                                  # Schaufenster
        if raum:
            g.scheibe_klar(w, x0 + .04, x1 - .04, U + .1, 3.96, tief, ri)
        else:
            g.scheibe_raum(w, x0 + .04, x1 - .04, U + .1, 3.96, tief, 4)
        rahmen(g, w, x0, x1, U, 4.0, tief - .02, .045, .07)
    if raum:
        ladenraum(g, w, a + .02, b - .02, art or ('mode', 'cafe', 'buch', 'waren')[saat % 4], saat, U, tief - .05, 3.6, 4.1)
        LAMPEN.append((f3(w, M, tief - 1.5, 3.6), 150.0))
    kasten(g, w, a, b, 4.0, 4.85, tief - .02, tief + .06, 'YTafel', 'ftb')
    if text:
        br = sum(ABC[c][0] + .24 for c in text) - .24
        h = min(.32, (b - a) * .8 / br)
        schrift(g, w, M, 4.42 - h / 2, h, text, tief + .085, farbe, dick=.17)
    if tuer:
        x0, x1 = (a, M) if saat % 2 else (M, b)
        kasten(g, w, x0 + .045, x1 - .045, U + .04, U + .18, tief - .02, tief + .06, RAND, 'ft')
        kasten(g, w, x0 + .045, x1 - .045, 3.02, 3.10, tief - .02, tief + .055, RAND, 'ftb')
        p, q = w.xz(x1 - .18, tief + .13), w.xz(x1 - .18, tief + .04)
        g.tube('ZEdelstahl', [(p[0], U + .5, p[1]), (p[0], U + 1.8, p[1])], .016, 7, **N0)
        for y in (U + .65, U + 1.65):
            g.tube('ZEdelstahl', [(q[0], y, q[1]), (p[0], y, p[1])], .009, 5, **N0)
    g.scheibe_raum(w, a, m, 4.85, LO, tief, oben_raum)
    g.scheibe_raum(w, m, b, 4.85, LO, tief, oben_raum)
    rahmen(g, w, a, m, 4.85, LO, tief, .05, .05)
    rahmen(g, w, m, b, 5.42, LO, tief, .055, .085)
    rahmen(g, w, m, b, 4.85, 5.44, tief, .05, .05)


def pfeiler_rueck(g, w, S, s0, s1, dicke=PT, oben=LO):
    """offene Stützenreihe: Laibungen und Rückseiten der Pfeiler"""
    if lmlib.FLACH:
        return
    x = s0
    for a, b in S + [(s1, s1)]:
        if a - x > .05:
            v = Wand([w.xz(a, dicke), w.xz(x, dicke)])
            stein(g, v, 0, v.L, SO, oben, [])
            g.rect(v, 0, v.L, U - .3, SO, 0, 'YGranit', **ST)
        x = b
    for a, b in S:
        laibung(g, w, a, b, SO, oben, dicke, 0, 'lrt')
        leibung(g, w, a, b, U - .3, SO, dicke, 0, 'YGranit', 'lr', **ST)


def deckenlicht(g, p, y=LO, lampe=0):
    if not lmlib.GROB:
        g.lathe('ZLicht', p, [(0, y - .012), (.10, y - .010)], 14, **N0)
        g.lathe('ZLeiste', p, [(.10, y - .020), (.135, y - .016), (.135, y)], 14, **N0)
    if lampe:
        LAMPEN.append(((p[0], y - .7, p[1]), float(lampe)))


def flaeche(g, mat, P, y, oben=True, **k):
    g.poly(mat, [(x, y, z) for x, z in P], n=(0, 1 if oben else -1, 0), **(k or ST))


def glaswand(g, w, s0, s1, S, Y, raum, klar=(), mat=RAND, tueren=()):
    """raumhohe Pfosten-Riegel-Wand"""
    if lmlib.GROB:
        g.scheibe_raum(w, s0, s1, Y[0], Y[-1], 0, raum)
        return
    ri = himmel(w)
    for i, (a, b) in enumerate(zip(S, S[1:])):
        for j, (u, o) in enumerate(zip(Y, Y[1:])):
            if j in klar:
                g.scheibe_klar(w, a + .03, b - .03, u + .03, o - .03, -.01, ri)
            else:
                g.scheibe_raum(w, a + .03, b - .03, u + .03, o - .03, -.01, raum)
    for s in S:
        x = min(max(s, S[0] + .03), S[-1] - .03)
        kasten(g, w, x - .03, x + .03, Y[0], Y[-1], -.08, .06, mat, 'flr')
    for y in Y:
        x = min(max(y, Y[0] + .03), Y[-1] - .03)
        kasten(g, w, S[0], S[-1], x - .03, x + .03, -.08, .05, mat, 'ftb')
    for i in tueren:
        a, b = S[i] + .03, S[i + 1] - .03
        for x in ((a + b) / 2 - .1, (a + b) / 2 + .1):
            p = w.xz(x, .12)
            g.tube('ZEdelstahl', [(p[0], U + .3, p[1]), (p[0], U + 2.0, p[1])], .018, 7, **N0)
        kasten(g, w, (a + b) / 2 - .03, (a + b) / 2 + .03, Y[0], Y[1], -.06, .05, mat, 'flr')


# ---------------------------------------------------------------- Fronten
E_N = [(.55, 2.40), (3.80, 6.40), (7.75, 10.35)] + [(11.55 + 3.915 * k, 14.22 + 3.915 * k) for k in range(8)]
E_B = [(.02 + 3.87 * k, 2.68 + 3.87 * k) for k in range(4)]
E_O = [(1.24 + 3.893 * k, 4.03 + 3.893 * k) for k in range(13)]
E_W = [(c - .95, c + .95) for c in CW]
E_S = [(c - 1.32, c + 1.32) for c in CS]
HALLE_O = [(.85, 3.65), (4.95, 7.75), (9.05, 11.85)]                                 # Ostseite des Flügels, von Süden
HALLE_S = [(1.45, 4.45), (5.55, 8.65)]


def nordfront(g):
    oben = [(.55, 6.30, 'n')]                                                        # oberstes Geschoss des Flügels: ein Fensterband
    F = [list(NA) for _ in range(4)]
    F[3] = oben + NA[2:]
    front(g, WA, F, E_N, 1, tafeln=HOLZ_N)
    front(g, WB, [NB] * 4, [(max(a, .02), b) for a, b in E_B], 2, tafeln=[(9.98, 10.50, 0)])
    sims(g, WA)
    sims(g, WB, d1=.09)
    pfeiler_rueck(g, WA, E_N[:3], 0, 10.95)
    T = {3: 'WEINE', 5: 'BANK', 7: None, 8: 'BLUMEN', 10: None}
    for i, (a, b) in enumerate(E_N[3:], 3):
        erdgeschoss(g, WA, a, b, i, ('waren', 'mode', 'buch', 'waren')[i % 4], tuer=i in (4, 6, 9), text=T.get(i), raum=i > 3)
    for i, (a, b) in enumerate(E_B):
        erdgeschoss(g, WB, max(a, .02), b, 20 + i, 'cafe', tuer=i == 1, text='KAFFEE' if i in (0, 2) else None, farbe='YSchriftGruen')
    if not lmlib.GROB:
        schrift(g, WA, 5.05, 8.14, .44, 'HOTEL', .07, 'YSchrift', dick=.15)
        for w, S in ((WA, (10.95, 22.72, 34.45)), (WB, (.0, 10.99))):                # Leuchten an den Pfeilern
            for s in S:
                kasten(g, w, s - .06, s + .06, 3.5, 3.85, 0, .14, 'YTafel', 'flrtb')
                g.rect(w, s - .05, s + .05, 3.5, 3.85, .142, 'YTafel', **N0)
        kasten(g, WA, WA.L - .27, WA.L - .25, SO, SIMS[0], -.01, .004, RAND, 'f')     # Dehnfuge


def ostfront(g):
    w = WE
    schmal = lambda c: (c - .95, c + .95)
    F = []
    for r in range(4):
        R = []
        for k, c in enumerate(CE):
            if k < 3 or r == 3:
                R.append((*schmal(c), 'd' if (r, k) in TIEF_O else 'n'))
            else:
                R.append((c - 1.49, c + 1.63, 'e'))
        F.append(R)
    front(g, w, F, E_O, 3)
    sims(g, w, d0=.09)
    pfeiler_rueck(g, w, E_O, 0, w.L)
    gang(g)
    if not lmlib.GROB:
        schrift(g, w, 24.4, 8.06, .72, 'HOTEL AM ALTMARKT', .10, 'YSchrift', dick=.13)
        for s in (12.37, 16.26, 20.16, 27.94, 35.73, 43.52):
            kasten(g, w, s - .10, s + .10, 3.70, 3.86, 0, .22, 'YTafel', 'flrt')
            g.rect(w, s - .10, s + .10, 3.70, 3.86, .221, 'YTafel', **N0)
            LAMPEN.append((f3(w, s, .5, 3.6), 45.0))
        kasten(g, w, 19.86, 20.46, 2.05, 2.55, 0, .03, 'ZEdelstahl', 'flrtb')
    vordach(g)


def gang(g):
    """offener Gang hinter den Pfeilern der Ostseite, von der Halle unter dem Flügel bis zur offenen Ecke im Südosten"""
    w = WE
    P = [w.xz(ECKE, 0), w.xz(w.L, 0), w.xz(w.L, GANG), w.xz(ECKE, GANG)]
    flaeche(g, 'ZGranitBoden', P, U)
    v = Wand([w.xz(ECKE, GANG), w.xz(w.L, GANG)])
    if lmlib.FLACH:
        g.scheibe_raum(v, 0, v.L, U, LO, 0, 4)
        return
    flaeche(g, 'ZDecke', P, LO, False)
    S = [v.L * i / 30 for i in range(31)]
    glaswand(g, v, 0, v.L, S, [U, 3.10, 4.90, LO], 4, klar=(0,), tueren=(8, 9, 22))
    if lmlib.GROB:
        return
    n = 6
    for i in range(n):                                                               # Gaststätte im Süden, Hotelhalle im Norden
        a, b = v.L * i / n, v.L * (i + 1) / n
        ladenraum(g, v, a + .01, b - .01, 'cafe' if i != 1 else 'buch', 30 + i, U, -.10, 4.2, 4.6)
        LAMPEN.append((f3(v, (a + b) / 2, -1.8, 3.4), 150.0))
    for i in range(10):
        s = ECKE + 2.0 + 3.893 * i
        for q in (-.8, .8):
            if s + q < w.L - .4:
                deckenlicht(g, w.xz(s + q, -1.7), lampe=80 if q < 0 and i % 2 == 0 else 0)


def westfront(g):
    F = [[(c - .95, c + .95, 'd' if (r, k) in TIEF_W else 'n') for k, c in enumerate(CW)] for r in range(4)]
    front(g, WW, F, E_W, 4)
    sims(g, WW, d0=.09, d1=.09)
    for k, (a, b) in enumerate(E_W):
        erdgeschoss(g, WW, a, b, 50 + k, 'cafe' if k in (1, 2) else 'waren', tief=-.10 if k < 13 else PT, tuer=k in (2, 5, 9), raum=0 < k < 8, oben_raum=3)


def suedfront(g):
    F = [[(c - .95, c + .95, 'd' if (r, k) in TIEF_S else 'n') for k, c in enumerate(CS)] for r in range(4)]
    front(g, WS, F, E_S, 5)
    sims(g, WS, d0=.09, d1=.09)
    pfeiler_rueck(g, WS, E_S[8:], WS.L - 9.0, WS.L)
    for k, (a, b) in enumerate(E_S[:8]):
        erdgeschoss(g, WS, a, b, 70 + k, 'waren', tuer=k in (3,), raum=False)


def fluegelbau(g):
    """Nordostflügel: vier Geschosse über einer offenen Halle, oben eine Loggia nach Osten"""
    w = FO
    R = [(a, b, 'd') for a, b in HALLE_O]
    lo = (1.0, 11.85)
    front(g, w, [R, R, R, []], HALLE_O, 6, tafeln=())
    # Loggia: die Wand der obersten Reihe wird durch Pfosten und Brüstungsglas ersetzt, daher eigene Öffnung
    u, o = REIHEN[3]
    if lmlib.FLACH:
        g.scheibe_raum(w, *lo, u, o, .03, 3)
    else:
        n = 6
        S = [lo[0] + (lo[1] - lo[0]) * i / n for i in range(n + 1)]
        for a, b in zip(S, S[1:]):
            g.scheibe_raum(w, a, b, u, o, .022, 3)
            if not lmlib.GROB:
                rahmen(g, w, a, b, u, o, .02, .05, .06)
        if not lmlib.GROB:
            rohr(g, w, *lo, u + 1.0, .12, .02, 'ZEdelstahl', 6)
    sims(g, w, d0=.09, d1=.09)
    pfeiler_rueck(g, w, HALLE_O, 0, w.L)
    w = FS
    R = [(a + .5, b - .5, 'd') for a, b in HALLE_S]
    front(g, w, [R] * 4, HALLE_S, 7)
    sims(g, w, d1=.09)
    pfeiler_rueck(g, w, HALLE_S, 0, w.L)
    # Halle: Boden, Decke, Glaswand zur Hotelhalle
    P0 = WA.xz(10.95, PT)
    P1 = WE.xz(WE.L, GANG)
    H = [F0, F1, IN, P1, P0, WA.xz(10.95, 0)]
    flaeche(g, 'ZGranitBoden', H, U)
    if lmlib.FLACH:
        return
    flaeche(g, 'ZDecke', H, LO, False)
    v = Wand([P1, P0])
    if lmlib.GROB:
        g.scheibe_raum(v, 0, v.L, U, LO, 0, 4)
    else:
        S = [v.L * i / 7 for i in range(8)]
        glaswand(g, v, 0, v.L, S, [U, 3.10, 4.90, LO], 4, klar=(0,), tueren=(3,))
        raumkasten(g, v, .05, v.L - .05, U + .01, 4.4, -.12, -5.0, 'GIWand', 'GIBoden')
        kasten(g, v, 2.0, 6.2, U, U + 1.12, -4.4, -3.7, 'YHolz', 'flrt', **ST)       # Empfang
        kasten(g, v, 7.6, 9.6, U, U + .45, -3.4, -2.5, 'GKleidB', 'flrt', **ST)
        schrift(g, v, v.L / 2, 3.42, .34, 'HOTEL', .09, 'YSchrift', dick=.15)
    for s in (2.4, 6.4, 10.4):
        for d in (2.2, 5.2, 8.2):
            deckenlicht(g, v.xz(s, d), lampe=120 if (s, d) in ((2.4, 5.2), (10.4, 5.2), (6.4, 2.2)) else 0)


def ecke_so(g):
    """offene Ecke am Durchgang zur Schreibergasse: drei Felder nach Osten, zwei nach Süden"""
    t = 8.4
    A, B = WE.xz(ECKE, 0), WE.xz(ECKE, -t)
    C = WS.xz(WS.L - 9.0, 0)
    H = [SE, A, B, C]
    flaeche(g, 'ZGranitBoden', H, U)
    if lmlib.FLACH:
        return
    flaeche(g, 'ZDecke', H, LO, False)
    v = Wand([A, B])                                                                 # Nordwand der Ecke, blickt nach Süden
    v = v if (np.array(SE) - np.array(A)) @ v.n[0] > 0 else Wand([B, A])
    glaswand(g, v, 0, v.L, [v.L * i / 5 for i in range(6)], [U, 3.10, 4.90, LO], 4, tueren=(2,))
    v = Wand([C, B])
    v = v if (np.array(SE) - np.array(C)) @ v.n[0] > 0 else Wand([B, C])
    holz(g, v, 0, v.L, U, LO, 0)
    for s in (2.8, 6.6, 10.5):
        for d in (-2.4, -5.8):
            deckenlicht(g, WE.xz(s, d), lampe=110 if d == -2.4 and s != 6.6 else 0)


def vordach(g):
    """gläsernes Vordach vor dem Hoteleingang, am Nordende bis unter den Flügel verbreitert"""
    s0, y0, y1, t = VORDACH
    w = WE
    n = 10
    X = [s0 + (w.L - .4 - s0) * i / n for i in range(n + 1)]
    t1 = 3.8
    T = lambda s: t + (t1 - t) * (s - s0) / (w.L - s0)
    if lmlib.FLACH:
        g.poly('YVordach', [f3(w, X[0], .02, y0), f3(w, X[-1], .02, y0), f3(w, X[-1], t1, y1), f3(w, X[0], t, y1)], n=(0, 1, 0), **N0)
        return
    for a, b in zip(X, X[1:]):
        P = [f3(w, a + .01, .03, y0), f3(w, b - .01, .03, y0), f3(w, b - .01, T(b), y1), f3(w, a + .01, T(a), y1)]
        g.poly('YVordach', [(x, y + .02, z) for x, y, z in P], n=(0, 1, 0), **N0)
        g.poly('YVordach', P, n=(0, -1, 0), **N0)
    L = [(579.84, 176.55), (585.71, 176.42), (586.36, 179.78), (580.66, 180.86)]     # Anbau an den Flügel nach dem Kataster
    g.poly('YVordach', [(x, y1 + .02, z) for x, z in L], n=(0, 1, 0), **N0)
    g.poly('YVordach', [(x, y1, z) for x, z in L], n=(0, -1, 0), **N0)
    if lmlib.GROB:
        return
    a, b = f3(w, X[0], t, y1), f3(w, X[-1], t1, y1)
    g.tube('YTafel', [a, b], .035, 6, **N0)
    for i, s in enumerate(X):
        g.tube('YTafel', [f3(w, s, .0, y0 - .04), f3(w, s, T(s), y1 - .04)], .028, 6, **N0)
        if 0 < i < n:
            g.tube('ZEdelstahl', [f3(w, s, .0, 7.35), f3(w, s, T(s) - .35, y1)], .010, 5, **N0)
    for p, q in zip(L, L[1:] + L[:1]):
        g.tube('YTafel', [(p[0], y1, p[1]), (q[0], y1, q[1])], .035, 6, **N0)


# ---------------------------------------------------------------- Attika und Dach
AT_N = [(1.41, 3.84), (5.24, 7.66), (8.54, 11.53), (12.39, 15.37), (16.80, 19.20), (20.07, 23.01), (23.86, 26.87), (27.65, 30.64), (32.02, 34.43), (35.49, 37.88), (38.73, 41.62), (42.48, 45.42), (46.82, 49.21)]
GA_N = [6.30 + 3.80 * k for k in range(11)]
AT_O = [(.68, 3.19), (4.15, 7.12), (8.03, 11.05), (12.53, 14.98), (15.80, 18.84), (19.74, 22.80), (24.30, 26.75), (27.62, 30.62), (31.52, 34.54), (36.05, 38.50), (39.37, 42.37), (43.27, 46.29), (47.80, 50.25), (51.12, 54.12), (55.02, 58.02), (58.95, 61.20)]
GA_O = [6.20 + 3.917 * k for k in range(14)]
AT_W = [(c - (1.42 if k in (1, 3, 5, 6, 8, 10, 11, 13) else 1.15), c + (1.42 if k in (1, 3, 5, 6, 8, 10, 11, 13) else 1.15)) for k, c in enumerate((2.23, 5.78, 9.83, 13.25, 17.33, 20.80, 24.50, 28.50, 31.90, 35.94, 39.40, 43.05, 47.04, 51.00))]
GA_W = [7.03 + 3.727 * k for k in range(12)]
AT_S = [(c - (1.42 if k % 3 else 1.15) - .32, c + (1.42 if k % 3 else 1.15) - .32) for k, c in enumerate(CS)]
GA_S = [6.70 + 3.75 * k for k in range(8)]
GAUBE = (.55, .81, 26.78)                                                            # Front hinter der Attikawand, halbe Breite, Oberkante


def dachgaube(g, w, c):
    """Blechkasten mit vorstehendem Rahmen, Scheibe zurückgesetzt, flaches Dach"""
    d, h, o, r = -GAUBE[0], GAUBE[1], GAUBE[2], .11
    a, b = c - h, c + h
    u = TRAUFE[1] + (-d) * NEIG
    hinten = -(o - TRAUFE[1]) / NEIG - .15
    if lmlib.FLACH:
        kasten(g, w, a, b, u - .3, o, hinten, d, 'YGaube', 'lrt')
        g.scheibe_raum(w, a + .15, b - .15, u + .1, o - .15, d + .02, 3)
        return
    kasten(g, w, a, b, u - .6, o, hinten, d - .30, 'YGaube', 'lrt')
    kasten(g, w, a, a + r, u - .3, o, d - .30, d, 'YGaube', 'flr')
    kasten(g, w, b - r, b, u - .3, o, d - .30, d, 'YGaube', 'flr')
    kasten(g, w, a, b, o - .14, o, d - .30, d, 'YGaube', 'ftb')
    kasten(g, w, a + r, b - r, u - .1, u + .10, d - .30, d - .05, 'YGaube', 'ft')
    m = b - r - .52
    for x0, x1 in ((a + r, m), (m, b - r)):
        g.scheibe_raum(w, x0, x1, u + .10, o - .14, d - .26, 3)
        if not lmlib.GROB:
            rahmen(g, w, x0, x1, u + .10, o - .14, d - .26, .045, .06 if x0 == m else .045, 'YGaube')
    if not lmlib.GROB:
        kasten(g, w, a - .03, b + .03, o, o + .035, hinten, d + .03, 'YGaube', 'flrtb')
        kasten(g, w, a - .10, b + .10, u - .03, u + .03, d, d + .22, 'YBlei', 'ftlr')


def attikawand(g, w, A, G):
    felderops = [(a, b, *ATT) for a, b in A]
    gross = lambda a, b: b - a > 2.7
    stein(g, w, 0, w.L, SIMS[1] - .1, TRAUFE[0], felderops)
    for a, b in A:
        attikafenster(g, w, a, b, gross(a, b))
    for c in G:
        dachgaube(g, w, c)
    if lmlib.GROB:
        g.rect(w, 0, w.L, *TRAUFE, .06, 'YBlech', **N0)
        return
    g.sweep('YBlech', [(0, 0), (w.L, 0)], [(0, TRAUFE[0]), (.05, TRAUFE[0]), (.13, TRAUFE[0] + .06), (.13, TRAUFE[1] - .02), (.11, TRAUFE[1]), (.09, TRAUFE[1] - .05), (.0, TRAUFE[1] - .05)], w=w, smooth=False, caps=True, **N0)
    X = [1.0] + [q for c in G for q in (c - .92, c + .92)] + [w.L - 1.0]
    y = TRAUFE[1] + .72                                                              # Schneefang zwischen den Gauben, im Foto als feine Reihe zu sehen
    d = -(y - TRAUFE[1]) / NEIG + .10
    for a, b in zip(X[::2], X[1::2]):
        if b - a > .5:
            for q in (0, .11):
                p0, p1 = f3(w, a, d, y + q), f3(w, b, d, y + q)
                g.tube('YBlech', [p0, p1], .011, 4, **N0)
            k = max(2, int((b - a) / .8))
            for i in range(k + 1):
                s = a + (b - a) * i / k
                g.tube('YBlech', [f3(w, s, d - .14, y + .0), f3(w, s, d, y + .15)], .010, 4, **N0)


def ziegelseite(g, w, p, q, G):
    """eine Dachseite zwischen Traufe und First p, q (links, rechts von außen gesehen), unter den Gauben ausgeschnitten"""
    A = np.array(w.xz(0, 0))
    l, m = [float((np.array(x) - A) @ w.t[0]) for x in (p, q)]
    lang = math.hypot(1, NEIG)
    n = np.array([w.n[0][0] * NEIG, 1.0, w.n[0][1] * NEIG]) / lang
    f, h = GAUBE[0], GAUBE[1]
    z = (GAUBE[2] - TRAUFE[1]) / NEIG

    def stueck(S):
        for k in (lambda q: q[0] - l * q[1] / TIEF, lambda q: w.L - (w.L - m) * q[1] / TIEF - q[0]):    # an den Graten abschneiden
            R = []
            for a, b in zip(S, S[1:] + S[:1]):
                u, v = k(a), k(b)
                if u >= 0:
                    R.append(a)
                if u * v < 0:
                    R.append((a[0] + (b[0] - a[0]) * u / (u - v), a[1] + (b[1] - a[1]) * u / (u - v)))
            S = R
        S = [b for a, b in zip(S[-1:] + S, S) if abs(a[0] - b[0]) + abs(a[1] - b[1]) > .01]
        if len(S) < 3:
            return
        g.poly('YZiegel', [f3(w, s, -d, TRAUFE[1] - .03 + (FIRST - TRAUFE[1] + .03) * d / TIEF) for s, d in S], n=n, uv=np.array([[s, d * lang] for s, d in S]), **ST)
    if lmlib.FLACH:
        stueck([(0, 0), (w.L, 0), (m, TIEF), (l, TIEF)])
        return
    X = [(c - h, c + h) for c in G]
    stueck([(0, 0), (X[0][0], 0), (X[0][0], TIEF), (0, TIEF)])
    stueck([(X[-1][1], 0), (w.L, 0), (w.L, TIEF), (X[-1][1], TIEF)])
    for (_, a), (b, _) in zip(X, X[1:]):
        stueck([(a, 0), (b, 0), (b, TIEF), (a, TIEF)])
    for a, b in X:
        stueck([(a, 0), (b, 0), (b, f + .02), (a, f + .02)])
        stueck([(a, z), (b, z), (b, TIEF), (a, TIEF)])


def dach(g):
    g_ = versatz(KRANZ, TIEF)
    for i, w in enumerate((DN, DW, DS, DO)):
        attikawand(g, w, (AT_N, AT_W, AT_S, AT_O)[i], (GA_N, GA_W, GA_S, GA_O)[i])
        a, b, c, d = KRANZ[i], KRANZ[(i + 1) % 4], g_[(i + 1) % 4], g_[i]
        y0, y1 = TRAUFE[1] - .03, FIRST
        ziegelseite(g, w, d, c, (GA_N, GA_W, GA_S, GA_O)[i])
        if not lmlib.GROB:                                                           # Grat- und Firstziegel
            g.tube('YZiegelgrat', [(b[0], y0 + .02, b[1]), (c[0], y1 + .02, c[1])], .095, 7, **ST)
            g.tube('YZiegelgrat', [(d[0], y1 + .01, d[1]), (c[0], y1 + .01, c[1])], .10, 7, **ST)
    # Dachfläche mit Innenhof
    innen = versatz(KRANZ, TIEF + .35)
    ringflaeche(g, 'YBlech', g_, innen, FIRST, FLACH_Y, **ST)
    T = [(543.8, 178.0), (562.0, 178.0), (562.0, 182.6), (560.9, 184.6), (558.7, 188.3), (557.5, 205.0), (557.0, 206.6), (548.5, 205.0), (543.8, 203.8)]
    flaeche(g, 'YBahn', mit_loechern(innen, [T]), FLACH_Y)
    flachdach(g, innen, T)
    hof(g, T)
    # Dachrand hinter dem Gesims und Dach des Flügels
    flaeche(g, 'ZKies', [F0, WA.xz(7.6, 0), A_NE, (577.93, 176.69), IN, F1], SIMS[0] + .03)
    flaeche(g, 'YBlech', [WA.xz(7.6, 0), KN, NW, A_NW, A_NE], SIMS[1] + .008)
    for P in ([NW, SW, A_SW, A_NW], [SW, SE, A_SE, A_SW], [SE, IN, (577.93, 176.69), A_SE]):
        flaeche(g, 'YBlech', P, SIMS[1] + .008)
    if lmlib.GROB:
        return
    for w, s0, s1 in ((WA, 0, 7.6), (FO, 0, FO.L), (FS, 0.4, FS.L)):                  # Rückseite der Brüstung am Flügeldach
        v = Wand([w.xz(s1, -.30), w.xz(s0, -.30)])
        g.rect(v, 0, v.L, SIMS[0], SIMS[1] + .01, 0, 'YBlech', **N0)
        wangen(g, w, s0, s1, SIMS[0], SIMS[1] + .01, -.30, 0, 'YBlech', 't', **N0)
    # Aufbauten: Lichtkuppeln, Lüfter, Blitzschutz (Lage der höheren Punkte aus den Laserdaten)
    for x, z in ((541.4, 179.9), (542.2, 185.7), (541.0, 190.2), (568.5, 178.5), (552.5, 208.6)):
        q = [(x - .6, z + .6), (x + .6, z + .6), (x + .6, z - .6), (x - .6, z - .6)]
        for i in range(4):
            v = Wand([q[i], q[(i + 1) % 4]])
            g.rect(v, 0, v.L, FLACH_Y, FLACH_Y + .28, 0, 'ZAlu', **N0)
        g.lathe('YKuppel', (x, z), [(.80, FLACH_Y + .28), (.72, FLACH_Y + .42), (.45, FLACH_Y + .54), (0, FLACH_Y + .58)], 12, **N0)
    for x, z, h, r in ((562.5, 172.5, 1.75, .30), (571.5, 171.5, .8, .22), (536.6, 199.0, .5, .25), (556.5, 212.5, .6, .25)):
        g.lathe('ZAlu', (x, z), [(r, FLACH_Y - .02), (r, FLACH_Y + h - .12), (r * 1.5, FLACH_Y + h - .08), (r * 1.5, FLACH_Y + h), (0, FLACH_Y + h + .05)], 14, **N0)
    for x, z in g_ + [((g_[i][0] + g_[(i + 1) % 4][0]) / 2, (g_[i][1] + g_[(i + 1) % 4][1]) / 2) for i in range(4)]:
        g.tube('ZEdelstahl', [(x, FIRST, z), (x, FIRST + 1.0, z)], .010, 5, **N0)


def flachdach(g, innen, T):
    """Flachdach nach Turmfoto 2014 und Luftbild: Bahnen rundum, Kies nur neben dem Hof, helle Randstreifen, im Westen ein Kiesblock mit Lichtkuppeln"""
    y = FLACH_Y
    U = versatz(T, .42)
    U = U if min(p[0] for p in U) < min(p[0] for p in T) else versatz(T, -.42)
    ringflaeche(g, 'YRandblech', T, U, y + .17, y + .17, **N0)
    n = len(T)
    if not lmlib.FLACH:
        for i in range(n):                                                           # Außenseite der Hofbrüstung
            q = [U[i], U[(i + 1) % n]]
            for f in (q, q[::-1]):
                v = Wand(f)
                if g_aussen(v, T):
                    g.rect(v, 0, v.L, y, y + .17, 0, 'YRandblech', **N0)
    FELD = ([(543.35, 178.6), (538.55, 178.6), (538.95, 192.0), (543.35, 192.0)], [(566.6, 186.6), (560.3, 186.6), (559.0, 191.4), (566.2, 191.4)],
            [(555.4, 207.4), (546.3, 205.6), (545.7, 209.0), (554.8, 210.8)])
    for q in FELD:
        flaeche(g, 'ZKies', q, y + .035)
        if lmlib.GROB:
            continue
        for a, b in zip(q, q[1:] + q[:1]):                                           # Kiesfang
            g.tube('ZAlu', [(a[0], y + .04, a[1]), (b[0], y + .04, b[1])], .035, 4, **N0)
    # Laufstreifen aus hellem Blech teilen die Bahnen
    xw = lambda z: innen[1][0] + (z - innen[1][1]) * (innen[2][0] - innen[1][0]) / (innen[2][1] - innen[1][1])
    xo = lambda z: innen[0][0] + (z - innen[0][1]) * (innen[3][0] - innen[0][0]) / (innen[3][1] - innen[0][1])
    for z, a, b in ((178.0, xw(178.0), 543.4), (192.5, xw(192.5), 543.4), (186.0, 560.6, xo(186.0)), (191.9, 558.8, xo(191.9))):
        flaeche(g, 'YRandblech', [(b, z - .24), (a, z - .24), (a, z + .24), (b, z + .24)], y + .05, **N0)
    if lmlib.FLACH:
        return
    def block(q, h, seite, oben):
        for i in range(4):
            v = Wand([q[(i + 1) % 4], q[i]])
            v = v if g_aussen(v, q) else Wand([q[i], q[(i + 1) % 4]])
            g.rect(v, 0, v.L, y, y + h, 0, seite, **ST)
        flaeche(g, oben, q, y + h)
    block([(541.0, 180.6), (538.8, 180.6), (538.95, 186.4), (541.15, 186.4)], .62, 'YBahn', 'ZKies')          # Überfahrt des Aufzugs
    if lmlib.GROB:
        return
    block([(542.9, 187.2), (541.0, 187.2), (541.05, 188.6), (542.95, 188.6)], .46, 'ZAlu', 'ZAlu')
    g.tube('ZAlu', [(540.6, y + .30, 189.0), (540.9, y + .30, 196.4), (540.9, y + .02, 196.6)], .07, 8, **N0)
    for x, z in ((546.5, 171.6), (556.4, 173.9), (564.8, 174.6), (537.2, 176.2), (537.4, 205.5), (565.4, 201.0), (549.0, 211.4)):     # Entlüftungsrohre
        g.lathe('YRohr', (x, z), [(.09, y), (.09, y + .34), (.14, y + .36), (.14, y + .44), (0, y + .47)], 10, **N0)


def g_aussen(v, P):
    """zeigt die Wand v vom Vieleck P weg?"""
    a, b = np.array(v.xz(v.L / 2, .0)), np.array(v.xz(v.L / 2, .1))
    m = np.array(P, float).mean(0)
    return np.linalg.norm(b - m) > np.linalg.norm(a - m)


def hof(g, T):
    """Innenhof: helle Putzwände, im Norden ein Absatz mit Terrasse, Boden auf dem Dach des Erdgeschosses"""
    HB, TY = 9.75, 24.85
    B = [(543.8, 181.6), (562.0, 181.6)] + T[2:]
    n = len(B)

    def wand(p, q, y0, y1, reihen):
        w = Wand([p, q])
        k = int(w.L / 3.5)
        F = [(w.L * (i + .5) / k - .75, w.L * (i + .5) / k + .75) for i in range(k)] if w.L > 3.2 and not lmlib.FLACH else []
        R = [r for r in reihen if r[0] > y0 and r[1] < y1]
        felder(g, w, 0, w.L, y0, y1, [(a, b, *r) for a, b in F for r in R], 0, 'ZPutzHof')
        for a, b in F:
            for r in R:
                if lmlib.GROB:
                    g.scheibe_raum(w, a, b, *r, .01, 3)
                    continue
                leibung(g, w, a, b, *r, -.18, 0, 'ZPutzHof', 'lrtb', **ST)
                g.scheibe_raum(w, a, b, *r, -.18, 3)
                rahmen(g, w, a, b, *r, -.18, .06, .05)
                kasten(g, w, (a + b) / 2 - .04, (a + b) / 2 + .04, *r, -.18, -.12, RAND, 'flr')
    R = [(9.85, 11.12)] + REIHEN[1:] + [(21.4, 23.3), (24.9, 27.1), (27.6, 29.6)]
    for i in range(n):                                                               # Wände blicken in den Hof
        p, q = B[i], B[(i + 1) % n]
        wand(p, q, HB, TY + 1.0 if i == 0 else FLACH_Y + .15, R)
    wand(T[0], T[1], TY, FLACH_Y + .15, [(24.9, 27.4)])
    for p, q in ((T[1], B[1]), (B[0], T[0])):
        v = Wand([p, q])
        g.rect(v, 0, v.L, TY, FLACH_Y + .15, 0, 'ZPutzHof', **ST)
    flaeche(g, 'ZGranitBoden', [T[0], T[1], B[1], B[0]], TY)
    if not lmlib.GROB:
        v = Wand([(562.0, 181.45), (543.8, 181.45)])
        g.rect(v, 0, v.L, TY, TY + 1.0, 0, 'ZPutzHof', **ST)
        wangen(g, v, 0, v.L, TY, TY + 1.0, -.15, 0, 'YBlech', 't', **N0)
    flaeche(g, 'ZKies', B, HB)
    Q = [(547.6, 199.2), (555.3, 199.2), (556.6, 186.4), (547.6, 186.4)]             # Oberlicht über der Hotelhalle
    for i in range(4):
        v = Wand([Q[i], Q[(i + 1) % 4]])
        g.rect(v, 0, v.L, HB, HB + .55, 0, 'ZAlu', **N0)
    flaeche(g, 'ZDachglas', Q, HB + .72, **N0) if lmlib.GROB else None
    if lmlib.GROB:
        return
    m = [((Q[0][0] + Q[1][0]) / 2, 199.2), ((Q[2][0] + Q[3][0]) / 2, 186.4)]
    for a, b, s in ((Q[3], Q[0], 1), (Q[1], Q[2], -1)):
        P = [(a[0], HB + .55, a[1]), (b[0], HB + .55, b[1]), (m[0][0], HB + .95, 199.2), (m[1][0], HB + .95, 186.4)] if s > 0 else [(a[0], HB + .55, a[1]), (b[0], HB + .55, b[1]), (m[1][0], HB + .95, 186.4), (m[0][0], HB + .95, 199.2)]
        schraege(g, 'ZDachglas', P, **N0)
        for i in range(9):
            t = i / 8
            u = [P[0][k] + (P[1][k] - P[0][k]) * t for k in range(3)]
            v = [P[3][k] + (P[2][k] - P[3][k]) * t for k in range(3)]
            g.tube('ZAlu', [tuple(u), tuple(v)], .03, 5, **N0)


# ---------------------------------------------------------------- Kollision
def kollision(g):
    def reihe(w, S, s0, s1, tief=PT):
        x = s0
        for a, b in S + [(s1, s1)]:
            if a - x > .05:
                g.kol([w.xz(x, 0), w.xz(a, 0), w.xz(a, tief), w.xz(x, tief)], -.6, LO)
            x = b
    reihe(WA, E_N[:3], 0, 10.95)
    reihe(FO, HALLE_O, 0, FO.L)
    reihe(FS, HALLE_S, 0, FS.L)
    reihe(WE, E_O, 0, WE.L)
    reihe(WS, E_S[8:], WS.L - 9.0, WS.L)
    # Erdgeschoss ohne die beiden offenen Bereiche, in gewölbten Stücken
    a = WE.xz(ECKE, -8.4)
    c = WS.xz(WS.L - 9.0, 0)
    e = WE.xz(ECKE, GANG)
    m = WE.xz(39.0, GANG)                                                            # auf Höhe von z = 188
    n0, n1 = WA.xz(10.95, 0), WE.xz(WE.L, GANG)
    g.kol([NW, n0, n1, m, (529.10, 188.0)], -.6, LO)
    g.kol([(529.10, 188.0), m, e, a, c, SW], -.6, LO)
    hf = [(543.8, 178.0), (562.0, 178.0), (557.5, 205.0), (543.8, 203.8)]
    aussen = [KN, IN, SE, SW, NW]
    # Obergeschosse als Ring um den Hof
    g.kol([F0, F1, IN, WA.xz(7.2, 0)], LO, SIMS[1])
    for y0, y1, R in ((LO, SIMS[1], [WA.xz(7.2, 0), NW, SW, SE]), (SIMS[1], 26.5, versatz(KRANZ, .6)), (26.5, FLACH_Y, versatz(KRANZ, 3.4))):
        for i in range(4):
            j = (i + 1) % 4
            H = [hf[1], hf[0], hf[3], hf[2]]
            g.kol([R[i], R[j], H[j], H[i]], y0, y1)


def bau():
    g = Geo()
    LAMPEN.clear()
    nordfront(g)
    ostfront(g)
    westfront(g)
    suedfront(g)
    fluegelbau(g)
    ecke_so(g)
    dach(g)
    kollision(g)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
