"""Gläserner Kristall des UFA-Kristallpalasts: fünf geneigte Glasflächen, Glasdach, Eingang mit gefaltetem Vordach, Innenraum (Coop Himmelb(l)au, 1998).

Belegt: gläserne Eingangshalle, rund 30 m hoch, mit Treppen, Brücken und Aufzugsturm. Gemessen aus zwölf angepassten Fotos: alle Kanten,
Pfosten- und Riegelraster jeder Fläche auf entzerrten Bildern, Glasdach mit seiner Teilung, Vordach, Plakatband, Türen. Angenommen: Lage und
Form der Einbauten in der Halle (Turm, Treppenturm, Brücken, Ringnetz) nach zwei Nachtaufnahmen, Rückseiten, Möbel.
"""
from uflib import *

MITTE = (18.0, -31.0)
INFO = info('uf_kristall.glb', MITTE, ao_weite=4.0, teilhoehe=9.0, notes='Kanten, Raster, Vordach aus angepassten Fotos, Einbauten der Halle angenommen')
Y0 = 1.80                                                    # Fußboden der Halle
S1 = (17.10, 10.36, -33.65)
BE = (0.0, 9.10, -18.60)
W = Ebene([K1, K2, K8, P3, K3, K7], (-1, 0, -1))
N = Ebene([K4, K3, F1, F2, K7], (0, 0, -1))
NO = Ebene([K5, K4, F2, B1], (1, 0, -1))
C = Ebene([F1, F3, K8, K7], (-1, -1, -1))
D = Ebene([K4, K5, K2, K3], (0, 1, 0))
O = Ebene([K5, B1, BG], (1, 0, 1))
BAND = Ebene([B1, BG, E1], (1, 0, -1))
K6 = (20.40, 28.15, -19.02)
OF = tuple(O.bei(y=1.72, z=-18.62))                         # Fuß der Ostfläche am Riegel
RF, X = (32.30, 9.15, -39.0), tuple(NO.bei(y=9.30, z=-33.0))
B2 = tuple(NO.bei(y=4.48, z=-36.03))                        # hier trifft das schräge Sockelband die Eingangsnische
QL, QR = tuple(NO.bei(y=6.80, z=-34.62)), tuple(NO.bei(y=6.19, z=-38.40))
FG = tuple(NO.bei(x=35.55, y=1.72))
# Vordach und Plakatband
TL, TR, UL, UR = (41.31, 9.64, -35.68), (33.86, 9.42, -41.79), (39.10, 6.84, -35.59), (36.50, 6.62, -39.69)
PTL, PTR = (41.70, 5.46, -37.12), (34.99, 5.44, -40.72)
_v = Ebene([TL, TR, UR, UL], (1, -1, -1))
TL, TR, UL, UR = [tuple(_v.p(*_v.uv(p))) for p in (TL, TR, UL, UR)]    # genau in eine Ebene gerückt
DL, DR = (36.95, 1.72, -34.60), (34.55, 1.72, -38.35)         # Türebene
HAUS = [(0, -18.6), (21.3, -37.35), (32.05, -43.0), (35.0, -41.3), DR[::2], DL[::2], (40.25, -35.3), (46.47, -26.48), (42.07, -18.6)]


def uv(e, *P):
    return [e.uv(p) for p in P]


def gitter():
    """Raster der Flächen in (u, v), abgelesen auf den entzerrten Fotos"""
    kante = np.array(NO.uv(B1)) / 12
    return dict(
        W=Gitter(W, ((-.51, -1), (-26.1, 0), (1.62, 0)), ((1, -.04), (-2, -5.5), (0, -2.52))),
        N=Gitter(N, ((-23.03, -32.66), (0, 0), (1.85, 0)), ((-1, .355), (-4.72, -6.69), (-1.566, -2.221))),
        NO=Gitter(NO, (tuple(kante), (0, 0), (20 / 12, 0)), ((-1, .4557), (0, 0), tuple(kante))),
        C=Gitter(C, ((-.52, -1), (11.8, 0), (-1.82, 0)), ((-1, .22), (14.6, 11.26), (0, -2.64))),
        O=Gitter(O, (tuple(np.array(O.uv(B1)) / 12), (0, 0), (1.66, 0)), ((1, 0), (0, 0), tuple(np.array(O.uv(B1)) / 12))),
        BAND=Gitter(BAND, (tuple(BAND.uv(BG)), (0, 0), tuple((np.array(BAND.uv(E1)) - BAND.uv(BG)) / 8)), (tuple(np.array(BAND.uv(E1)) - BAND.uv(BG)), tuple(np.array(BAND.uv(BG)) * .60), (0, -9.0))))


def huelle(g):
    R = gitter()
    dritte = lambda f, i: i % 3 == 0
    nur1 = lambda f, i: f == 1 and i % 3 == 0
    glashaut(g, W, R['W'], uv(W, K1, K2, K3, K7, K8, P3), 'UGlasW', stark=nur1)
    glashaut(g, N, R['N'], uv(N, K4, K3, K7, F1, F2), 'UGlasN', stark=nur1)
    glashaut(g, NO, R['NO'], uv(NO, K5, B1, B2, QL, X, RF, QR, FG, F2, K4), 'UGlasN', stark=dritte)
    glashaut(g, C, R['C'], uv(C, K7, K8, F3, F1), 'UGlasN', pf=(.10, -.36, .02), stark=lambda f, i: False)
    glashaut(g, O, R['O'], uv(O, K5, K6, OF, BG, B1), 'UGlasN', stark=nur1)
    glashaut(g, BAND, R['BAND'], uv(BAND, B1, BG, E1, B2), 'UGlasN', pf=(.07, -.16, .03))
    if not lmlib.GROB:
        q, r = [np.array(BAND.uv(p)) for p in (BG, E1)], [np.array(BAND.uv(p)) for p in (B1, B2)]
        for i in range(4):
            a, b = (i + .1) / 4, (i + .95) / 4
            for u, v in (((q, a), (r, b)), ((q, b), (r, a))):
                A, B = [m[0][0] * (1 - m[1]) + m[0][1] * m[1] for m in (u, v)]
                g.tube('UStahl', [tuple(BAND.p(*A, -.42)), tuple(BAND.p(*B, -.42))], .045, 8, **N0)
        for f in np.linspace(.04, .96, 5):                      # Hauptträger knicken hinter dem Band ab und stehen auf dem Boden
            a = v3(B1) * (1 - f) + v3(B2) * f - NO.n * .40
            b = v3(BG) * (1 - f) + v3(E1) * f - BAND.n * .75
            b[1] = Y0
            balken(g, tuple(a), tuple(b), .18, .34, 'UStahl', True, True)
    # Stirnseite unter K8: lotrechtes Dreieck und die Glaswand des Erdgeschosses
    w = Wand([(0, -18.6), (21.3, -37.35)])
    su = lambda s: 9.10 + s * .0548
    s1 = math.hypot(17.10, 15.05)
    erdgeschoss(g, w, s1, su)
    e = Ebene([K8, S1, F3], (-1, 0, -1))
    P = uv(e, K8, S1, F3)
    if lmlib.GROB:
        e.flaeche(g, 'UGlasN', P, ash=e.seite / 4 + .05)
    else:
        e.scheibe(g, P, 'UGlas')
        randstab(g, e, 'UStahl', P, .09, -.12, .03)
    # verglaste Untersicht zwischen Westfläche und Glaswand
    u = Ebene([P3, K8, BE], (0, -1, 0))
    P = uv(u, P3, K8, S1, BE)
    if lmlib.GROB:
        u.flaeche(g, 'UGlasDunkel', P)
    else:
        a, b, c, d = [np.array(p) for p in P]
        n = 14
        for i in range(n):
            q = [a + (b - a) * i / n, a + (b - a) * (i + 1) / n, d + (c - d) * (i + 1) / n, d + (c - d) * i / n]
            u.scheibe(g, [tuple(p) for p in q], 'UGlas')
            u.stab(g, 'UStahl', q[0], q[3], .06, -.10, .02)
        for f in (1 / 3, 2 / 3):
            u.stab(g, 'UStahl', a + (d - a) * f, b + (c - b) * f, .06, -.10, .02)
        randstab(g, u, 'UStahl', [tuple(p) for p in P], .09, -.12, .03)


def kanten(g):
    """Randprofile und Grate: schwere Rohre an den Falten, helle Blechleisten an den freien Rändern"""
    def leiste(e, a, b, br, d0, d1, mat='UKante', faces='flrbe'):
        e.stab(g, mat, e.uv(a), e.uv(b), br, d0, d1, faces)
    leiste(W, P3, K8, .30, -.30, .07)
    leiste(W, K1, P3, .26, -.34, .07)
    leiste(W, K1, K2, .34, -.40, .08)
    leiste(W, K2, K3, .24, -.30, .07)
    leiste(W, K3, K7, .20, -.26, .06)
    leiste(W, K7, K8, .16, -.22, .06)
    leiste(N, K3, K7, .16, -.20, .05)
    leiste(N, K4, F2, .20, -.10, .10, 'UFalte')
    leiste(NO, K4, F2, .20, -.10, .10, 'UFalte')
    leiste(N, K3, K4, .20, -.25, .06)
    leiste(NO, K4, K5, .20, -.25, .06)
    leiste(NO, K5, B1, .18, -.30, .06)
    leiste(O, K5, B1, .14, -.20, .05)
    leiste(NO, B1, B2, .20, -.24, .08)
    leiste(BAND, B1, B2, .16, -.20, .05)
    leiste(BAND, B1, BG, .12, -.16, .05)
    leiste(NO, X, RF, .16, -.20, .05)
    leiste(NO, RF, QR, .12, -.16, .04)
    leiste(NO, QR, FG, .15, -.20, .08)
    leiste(NO, QL, B2, .12, -.16, .05)
    leiste(BAND, E1, B2, .13, -.18, .06)
    leiste(N, F1, F2, .14, -.10, .06)
    leiste(C, F1, F3, .14, -.10, .06)
    leiste(BAND, BG, E1, .14, -.10, .06)
    leiste(O, K6, OF, .16, -.10, .10)
    # Zugrohr von K7 zum Boden und die verkleidete Strebe daneben
    g.tube('UFalte', [K7, tuple(v3(F1) + (0, .05, 0))], .20, 12, **N0)
    leiste(C, K8, F3, .42, -.10, .22)


def erdgeschoss(g, w, s1, su):
    """lotrechte Glaswand unter dem Kristall: hohe Scheiben, darüber drei Reihen weiß gerahmter Fenster, Türen am Strebenfuß"""
    L = w.L
    oben = lambda s: su(s) if s <= s1 else su(s1) + (1.72 - su(s1)) * (s - s1) / (L - s1)
    P = [(0, 1.72), (L, 1.72), (s1, su(s1)), (0, 9.10)]
    if lmlib.GROB:
        senkrecht(g, w, 'UGlasN', P, ash=himmel(w) / 4 + .05)
        return
    e = senkrecht(g, w, 'UGlas', [])
    n = int(round(L / 1.56))
    S = [L * i / n for i in range(n + 1)]
    R = [1.72, 4.10, 4.92, 5.74, 6.56, 8.30, 12.0]
    for a, b in zip(S[:-1], S[1:]):
        for u, v in zip(R[:-1], R[1:]):
            Z = schneide(schneide(schneide(schneide(P, 1, 0, b), -1, 0, -a), 0, 1, v), 0, -1, -u)
            if len(Z) > 2:
                e.scheibe(g, Z, 'UGlas')
                if 4.0 < u < 6.6 and len(Z) == 4 and a > .5:
                    g.sweep('URahmenHell', [(a + .07, u + .06), (a + .07, v - .06), (b - .07, v - .06), (b - .07, u + .06)], [(0, -.03), (0, .045), (-.07, .045), (-.07, -.03)], w=w, plane='v', closed=True, smooth=False, **N0)
    for s in S[1:-1]:
        g.box(w, s - .03, s + .03, 1.72, oben(s), -.11, .03, 'UStahl', faces='flr', **N0)
        g.rect(Wand([w.xz(L, 0), w.xz(0, 0)]), L - s - .03, L - s + .03, 1.72, oben(s), .11, 'UStahl', **N0)
    for v in R[1:-1]:
        b = L if v < 1.8 else min(L, s1 + (L - s1) * (su(s1) - v) / (su(s1) - 1.72)) if v < su(s1) else L
        g.box(w, 0, b, v - .035, v + .035, -.08, .04, 'UStahl', faces='ftb', **N0)
    i = n - 4                                                # Türen nahe dem Strebenfuß
    for k in (0, 1):
        a, b = S[i + k], S[i + k + 1]
        for p, q in ((a + .05, (a + b) / 2 - .01), ((a + b) / 2 + .01, b - .05)):
            g.sweep('URahmenHell', [(p, 1.80), (p, 4.02), (q, 4.02), (q, 1.80)], [(0, -.03), (0, .05), (-.09, .05), (-.09, -.03)], w=w, plane='v', closed=True, smooth=False, **N0)


def dach(g):
    # Glasdach: weiße Doppelsprossen in 12 Feldern zu 1,667 m, Reihen zu 1,047 m
    git = Gitter(D, ((0, 1), (0, 0), (20 / 12, 0)), ((1, 0), (0, 0), (0, -1.047)))
    P = uv(D, K4, K5, K6, K2, K3)
    if lmlib.GROB:
        D.flaeche(g, 'UDachglasF', [p for p in P])
        if not lmlib.FLACH:
            for f in (0, 1):
                for i, (a, b) in git.linien(f, P):
                    D.stab(g, 'USprosse', a, b, .13, 0, .02, 'f')
    else:
        for i, j, Z in git.zellen(P):
            D.scheibe(g, Z, 'UGlasDach')
        for i, (a, b) in git.linien(0, P):
            for q in (-.055, .055):
                D.stab(g, 'USprosse', (a[0] + q, a[1]), (b[0] + q, b[1]), .055, -.10, .045, 'flrb')
        for i, (a, b) in git.linien(1, P):
            D.stab(g, 'USprosse', a, b, .10, -.10, .035, 'flrb')
        for i, (a, b) in git.linien(0, P):                    # Träger darunter
            if i % 2 == 0:
                D.stab(g, 'UStahl', a, b, .10, -.62, -.16, 'flrb')
        randstab(g, D, 'UKante', P, .20, -.14, .06)
    # Blechdach zwischen Glasdach und Riegel, Traufblech über dem Betondach
    vieleck(g, 'UDachblech', [K1, K2, K6], (0, 1, 0))
    vieleck(g, 'UUntersicht', [tuple(v3(p) - (0, .5, 0)) for p in (K1, K2, K6)], (0, -1, 0))
    a, b = v3(K1), v3(K6)
    h = 27.20
    vieleck(g, 'UTraufe', [a, b, (b[0], h, b[2]), (a[0] + .55, h, a[2])], (0, 0, 1))
    if not lmlib.GROB:
        vieleck(g, 'UTraufe', [(a[0] + .4, h + .02, -19.05), (b[0], h + .02, -19.05), (b[0], h + .02, -18.55), (a[0] + .7, h + .02, -18.55)], (0, 1, 0))
        v = (v3(K2) - a) / np.linalg.norm(v3(K2) - a)          # Laufschiene der Dachreinigung
        for p, q in ((v3(K2) + (1.2, .22, 1.0), v3(K6) + (-1.0, .22, -1.2)), (v3(K2) + (1.2, .22, 1.0), a + (3.0, .10, -1.0))):
            g.tube('UStahl', [p, q], .05, 6, **N0)
    # Blechstreifen in der Fuge zwischen Beton und Westfläche
    vieleck(g, 'UTraufe', [K1, P2, P3], (-1, -.4, -.4))


def vordach(g):
    """gefaltetes dunkles Blech über dem Eingang: Trapez nach vorn geneigt, seitlich zur Glasfläche zurückgeführt"""
    blech(g, 'UBlechD', [TL, TR, UR, UL], (1, 0, -1), .06)
    blech(g, 'UBlechD', [TR, RF, UR], (-1, 0, -1), .06)
    blech(g, 'UBlechD', [TL, UL, QL, X], (1, 0, 1), .06)
    vieleck(g, 'UBlechD', [TL, TR, RF, X], (0, 1, 0))
    # Trichter zu den Türen: graues Blech bis zum Plakatband, darin links ein offenes Dreieck; dahinter kupferbraun beschichtete Flächen
    band = lambda f: tuple(v3(PTL) * (1 - f) + v3(PTR) * f + (-.12, 0, .22))
    dl, dr, vorn = (DL[0], 4.35, DL[2]), (DR[0], 4.35, DR[2]), (.5, -.5, -.8)
    for Q in ([UL, UR, band(.823), band(.549)], [UL, band(.315), band(.22)], [UR, QR, band(.855), band(.823)], [UR, RF, QR]):
        doppelt(g, 'UBlechD', Q, vorn)
    doppelt(g, 'UTrichter', [band(.22), band(.855), dr, dl], (0, -1, 0))
    doppelt(g, 'UTrichter', [band(.855), QR, dr], (-.6, -.6, -.3))
    doppelt(g, 'UTrichter', [E1, B2, dl, DL], (-.8, 0, -.6))
    doppelt(g, 'UTrichter', [B2, band(.22), dl], (-.6, -.6, -.3))
    doppelt(g, 'UTrichter', [B2, QL, UL, band(.22)], (-.8, 0, -.6))
    doppelt(g, 'UTrichter', [FG, QR, dr, DR], (.9, 0, .3))
    q = Wand([DL[::2], DR[::2]])                              # zwei Lichtleisten an der Decke vor den Türen
    for f in (.12, .56):
        a = v3(dl) * (1 - f) + v3(dr) * f
        b = a * .55 + v3(band(.30 + .5 * f)) * .45
        w = Wand([(b[0], b[2]), (b[0] + q.t[0][0], b[2] + q.t[0][1])])
        g.box(w, 0, 1.35, b[1] - .16, b[1] - .09, -.06, .06, 'UHandlicht', faces='flrtb', **N0)
        g.rect(Wand([w.xz(1.35, -.06), w.xz(0, -.06)]), 0, 1.35, b[1] - .16, b[1] - .09, 0, 'UHandlicht', **N0)
    # Plakatband: zehn Leuchtkästen an zwei Rohren
    w = Wand([PTR[::2], PTL[::2]])
    if w.n[0][0] - w.n[0][1] < 0:
        w = Wand([PTL[::2], PTR[::2]])
    y0, y1, n = 4.47, 5.46, 10
    kasten_reihe(g, w, 0, w.L, y0, y1, n)
    if not lmlib.GROB:
        for s in (1.0, w.L - 1.0):
            x, z = w.xz(s, -.15)
            g.tube('UStahl', [(x, 5.4, z), (x - .6, 6.7, z + .5)], .035, 6, **N0)
    # Türen: vier weiß gerahmte Flügel, Oberlicht
    t = Wand([DL[::2], DR[::2]])
    if t.n[0][0] - t.n[0][1] < 0:
        t = Wand([DR[::2], DL[::2]])
    tuerfront(g, t, 0, t.L, 1.80, 4.02, 4.35, 4)


def kasten_reihe(g, w, s0, s1, y0, y1, n, nr=11, d=0.0):
    """Leuchtkästen für Filmplakate nebeneinander"""
    g.box(w, s0, s1, y0, y1, d - .24, d, 'UBlechD', faces='flrtb', **N0)
    if lmlib.GROB == 0:
        g.rect(Wand([w.xz(s1, d - .24), w.xz(s0, d - .24)]), 0, s1 - s0, y0, y1, 0, 'UBlechD', **N0)
    b = (s1 - s0) / n
    for i in range(n):
        a = s0 + b * i
        plakat(g, w, a + .05, a + b - .05, y0 + .06, y1 - .06, d + .008, nr + i * 4, True)


FARBEN = ['UPRot', 'UPBlau', 'UPGelb', 'UPNacht', 'UPTuerkis', 'UPSand', 'UPViolett', 'UPOrange']


def plakat(g, w, s0, s1, y0, y1, d, nr, leuchtet=False):
    """erfundenes Filmplakat aus Farbflächen: Himmel, Gestirn, Hügel oder Stadt, Titelzeilen. Leuchtkästen tragen eigene Werkstoffe"""
    L = 'L' if leuchtet else ''
    rng = np.random.default_rng(nr * 7919 + 13)
    f = rng.permutation(FARBEN)
    b, h = s1 - s0, y1 - y0
    g.rect(w, s0, s1, y0, y1, d, f[0] + L, **N0)
    if lmlib.FLACH or (lmlib.GROB and h < 3):
        return
    k = .004 if h < 3 else .012
    e = senkrecht(g, w, 'UPWeiss' + L, [])
    X = lambda u, v: (s0 + b * u, y0 + h * v)
    def form(P, mat, i):
        q = P
        for a, c, z in ((1, 0, s1 - .01), (-1, 0, -s0 - .01), (0, 1, y1 - .01), (0, -1, -y0 - .01)):
            q = schneide(q, a, c, z)
        if len(q) > 2:
            for T in konvexe(q):
                e._poly(g, mat + L, T, d + k * (i + 1), e.n, (0, 0), N0)
    r = b * rng.uniform(.16, .34)
    c = X(rng.uniform(.25, .75), rng.uniform(.55, .78))
    form([(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 23)[:-1]], f[1], 0)
    art = nr % 3
    if art == 0:                                              # Bergkette
        for j in range(2):
            p = [X(0, 0)] + [X(1, 0)] + [X(1 - i / 5, (.42 - .15 * j) + rng.uniform(-.08, .10)) for i in range(6)]
            form(p, f[2 + j], 1 + j)
    elif art == 1:                                            # Häuserzeile
        x = 0
        while x < 1:
            q = x + rng.uniform(.10, .22)
            v = rng.uniform(.28, .56)
            form([X(x, 0), X(q, 0), X(q, v), X(x, v)], f[2 + int(rng.integers(2))], 1)
            x = q
    else:                                                     # Strahlen und eine schreitende Figur aus drei Flächen
        for j in range(5):
            t = -.2 + j * .35
            form([X(.5, .35), X(t, 1.1), X(t + .16, 1.1)], f[2], 1)
        form([X(.42, .12), X(.60, .12), X(.55, .50), X(.47, .50)], 'UPNacht', 2)
        form([X(.51 + .045 * math.cos(t), .555 + .045 * b / h * math.sin(t)) for t in np.linspace(0, 6.283, 11)[:-1]], 'UPNacht', 2)
    for j, (br, hh) in enumerate(((.72, .055), (.50, .030))):   # Titelbalken aus einzelnen Blöcken statt lesbarer Schrift
        n = int(rng.integers(5, 9))
        y = .16 - .075 * j
        for i in range(n):
            u = .5 - br / 2 + br * i / n
            form([X(u, y), X(u + br / n * .72, y), X(u + br / n * .72, y + hh), X(u, y + hh)], 'UPWeiss', 3)


def tuerfront(g, w, s0, s1, y0, y1, yo, n, d=0.0, mat='URahmenHell'):
    """Türflügel in hellen Rahmen mit Griffen, darüber Oberlicht"""
    if lmlib.GROB:
        g.rect(w, s0, s1, y0 - .05, yo, d, 'UGlasN', uvo=(-s0, -y0), ash=himmel(w) / 4 + .05)
        for i in range(n + 1):
            s = s0 + (s1 - s0) * i / n
            g.rect(w, max(s0, s - .07), min(s1, s + .07), y0, y1, d + .03, mat, **N0)
        return
    ri = himmel(w)
    b = (s1 - s0) / n
    for i in range(n):
        p, q = s0 + b * i + .012, s0 + b * (i + 1) - .012
        g.scheibe_klar(w, p + .03, q - .03, y0 + .03, y1 - .03, d, ri, 'UGlas')
        g.sweep(mat, [(p, y0), (p, y1), (q, y1), (q, y0)], [(0, d - .035), (0, d + .035), (-.085, d + .035), (-.085, d - .035)], w=w, plane='v', closed=True, smooth=False, **N0)
        s = q - .15 if i % 2 == 0 else p + .15
        x, z = w.xz(s, d + .10)
        g.tube('UStahl', [(x, y0 + .75, z), (x, y0 + 1.35, z)], .016, 6, **N0)
        for y in (y0 + .80, y0 + 1.30):
            a = w.xz(s, d + .03)
            g.tube('UStahl', [(a[0], y, a[1]), (x, y, z)], .010, 4, **N0)
        if yo > y1 + .1:
            g.scheibe_klar(w, p, q, y1 + .03, yo - .03, d, ri, 'UGlas')
    for y in ([y1 + .015, yo] if yo > y1 + .1 else [y1 + .015]):
        g.box(w, s0, s1, y - .035, y + .035, d - .06, d + .05, mat, faces='ftb', **N0)


def innen(g):
    """Halle: Betonturm mit Aufzug, geneigter Treppenturm, Galerien vor den Sälen, Treppen, Ringnetz, Lamellen unter dem Dach"""
    platte(g, 'UBoden', HAUS[:-1] + [(42.07, -18.62), (0, -18.62)], 1.5, Y0)
    if lmlib.GROB:
        return
    # Aufzugsturm
    tx, tz, a = 20.6, -29.6, 1.35
    for w in waende_um(tx - a, tx + a, tz - a, tz + a):
        g.rect(w, 0, w.L, 1.72, 29.6, 0, 'UBetonI', dy=2.6, **N0)
        for y in (Y0, 7.0, 11.8, 16.6):
            if w.n[0][1] > .5:
                g.box(w, .55, 2.15, y, y + 2.25, 0, .03, 'UKante', faces='flrt', **N0)
    deckel(g, 'UBetonI', eck(tx - a, tx + a, tz - a, tz + a), 29.6)
    # gefalteter Treppenturm vor der Saalwand: lehnt sich nach Westen, vorn ein Grat, darin orangerote Felder und Öffnungen
    ring = lambda a, m, b, c, d, z: [(a, z), (m, z - 1.7), (b, z + .1), (c, -18.75), (d, -18.75)]
    U0, U1, U2 = ring(25.2, 28.6, 31.8, 32.6, 24.4, -25.0), ring(21.4, 25.6, 29.4, 27.0, 20.6, -24.9), ring(17.6, 20.8, 23.4, 21.2, 17.0, -24.6)
    koerper(g, 'UBetonI', U0, 1.72, U1, 14.0, oben=False)
    koerper(g, 'UBetonI', U1, 14.0, U2, 25.2)
    felder = (((U0, 1.72), (U1, 14.0), ((1, [(.55, .52), (.98, .50), (.94, .97), (.40, .90)], 'UOrange'), (0, [(.06, .30), (.42, .26), (.48, .60), (.12, .66)], 'UOrange'), (1, [(.30, .08), (.62, .08), (.62, .24), (.30, .24)], 'UINacht'))),
              ((U1, 14.0), (U2, 25.2), ((0, [(.10, .14), (.86, .24), (.80, .66), (.22, .72)], 'UOrange'), (1, [(.12, .74), (.92, .70), (.90, .96), (.14, .97)], 'UOrange'), (0, [(.24, .78), (.62, .80), (.62, .92), (.24, .92)], 'UINacht'), (1, [(.20, .10), (.52, .12), (.52, .30), (.20, .30)], 'UINacht'))))
    for (A, ya), (B, yb), F in felder:
        for s, Q, m in F:
            a, b, c, d = v3((A[s][0], ya, A[s][1])), v3((A[s + 1][0], ya, A[s + 1][1])), v3((B[s + 1][0], yb, B[s + 1][1])), v3((B[s][0], yb, B[s][1]))
            n = np.cross(b - a, d - a)
            n = n / np.linalg.norm(n) * (1 if n[2] < 0 else -1)
            vieleck(g, m, [(a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v + n * .07 for u, v in Q], n, None)
    sw = Wand([(48.0, -18.63), (-9.0, -18.63)])                # Saalwand, blickt in die Halle; oben mit Wellblech verkleidet
    for s, b, y, h, m in ((35.5, 5.0, 12.0, 4.6, 'UOrange'), (40.0, 3.2, 17.2, 3.0, 'UOrange'), (43.0, 3.0, 7.2, 2.6, 'UINacht')):
        g.box(sw, s, s + b, y, y + h, 0, .06, m, faces='flrt', **N0)
    for a, b in ((33.0, 45.0), (45.0, 55.6)):
        g.rect(sw, a, b, 21.0, 27.15, .10, 'UWelle', dy=3.0, **N0)
    g.box(sw, 33.0, 56.6, 20.85, 21.0, 0, .14, 'UStahl', faces='flrtb', **N0)
    # Galerien vor den Sälen
    for x0, x1, t, y in ((5.5, 24.2, 3.0, 7.6), (2.4, 21.0, 2.8, 13.1), (-1.6, 20.4, 2.6, 18.2)):
        galerie(g, eck(x0, x1, -18.65 - t, -18.65), y, offen_z=-18.65)
    # großer Blechsteg: aus der Halle hinauf, vom Treppenturm quer durch den Kristall und weiter unter die Spitze
    treppe_blech(g, (37.2, -21.2), (31.9, -30.2), 1.9, Y0, 7.6, hoch=1.25, unten='UBetonI')
    S = [(28.8, -26.4), (31.6, -26.0), (32.9, -30.9), (31.3, -32.9), (24.6, -34.9), (23.9, -33.0), (29.4, -30.9)]
    platte(g, 'UBoden', S, 7.22, 7.6, 'UBetonI', 'UBetonI')
    for i in (1, 3, 5, 6):
        a, b = S[i], S[(i + 1) % len(S)]
        n = np.array([b[1] - a[1], a[0] - b[0]], float)
        m = (np.array(a) + b) / 2 - np.mean(S, 0)
        n = n if n @ m > 0 else -n
        blech(g, 'UBlech', [(a[0], 7.05, a[1]), (b[0], 7.05, b[1]), (b[0], 9.0, b[1]), (a[0], 9.0, a[1])], (n[0], 0, n[1]), .05)
    treppe_blech(g, (24.3, -33.95), (14.6, -37.4), 2.0, 7.6, 13.1, hoch=1.35, unten='UBetonI', dick=.42)
    P = [(14.9, -38.3), (14.2, -36.3), (11.8, -34.2), (5.4, -21.4), (3.0, -21.4), (12.2, -37.0), (13.4, -38.6)]
    platte(g, 'UBoden', P, 12.75, 13.1, 'UBetonI', 'UBetonI')
    for i in (1, 2, 4, 5):
        a, b = P[i], P[i + 1]
        n = (np.array([b[1] - a[1], a[0] - b[0]]) if i > 2 else np.array([a[1] - b[1], b[0] - a[0]])) * 1.0
        n = n if (n[0] > 0) == (i < 3) else -n
        blech(g, 'UBlech', [(a[0], 12.6, a[1]), (b[0], 12.6, b[1]), (b[0], 14.4, b[1]), (a[0], 14.4, a[1])], (n[0], 0, n[1]), .05)
    treppe_blech(g, (17.8, -20.0), (7.6, -20.0), 1.7, 7.6, 13.1, unten='UBetonI', seiten=(True, True))
    treppe_blech(g, (13.4, -20.0), (4.0, -20.0), 1.6, 13.1, 18.2, unten='UBetonI', seiten=(True, True))
    for x0, x1, z0, z1, y in ((19.4, 21.8, -28.25, -21.65, 7.6), (18.6, 20.6, -28.25, -21.45, 13.1)):
        galerie(g, eck(x0, x1, z0, z1), y, seiten='x')
    ringnetz(g)
    # Lamellen unter dem Glasdach und hinter der Ostfläche
    P = uv(D, K4, K5, K6, K2, K3)
    P = [(p[0] * .94 + .5, p[1] * .90 - .45) for p in P]
    ql = Gitter(D, ((1, 0), (0, 0), (0, -.42)), ((0, 1), (0, 0), (3.333, 0)))
    for i, (a, b) in ql.linien(0, P):
        D.stab(g, 'ULamelle', a, b, .20, -1.62, -1.60, 'f')
    for i, (a, b) in ql.linien(1, P):
        D.stab(g, 'ULamelle', a, b, .06, -1.70, -1.62, 'flrb')
        for t in (.2, .5, .8):
            q = np.array(a) + (np.array(b) - a) * t
            g.tube('ULamelle', [D.p(*q, -.60), D.p(*q, -1.62)], .022, 5, **N0)
    P = uv(O, K5, K6, OF, BG, B1)
    c = np.mean(P, 0)
    P = [tuple(c + (np.array(p) - c) * .90) for p in P]
    P = schneide(P, 0, -1, -O.uv(O.bei(y=9.5, z=-20))[1])
    ql = Gitter(O, ((1, 0), (0, 0), (0, -.36)), ((np.array(O.uv(B1))[0], np.array(O.uv(B1))[1]), (0, 0), (2.6, 0)))
    for i, (a, b) in ql.linien(0, P):
        O.stab(g, 'ULamelle', a, b, .17, -.92, -.90, 'f')
    for i, (a, b) in ql.linien(1, P):
        O.stab(g, 'UStahl', a, b, .10, -1.10, -.94, 'flrb')
    # Rohrstützen hinter Nord- und Nordostfläche
    for a, b in (((22.4, 1.72, -34.6), D.p(4.0, -2.2, -.7)), ((27.4, 1.72, -36.2), NO.p(7.6, -14.8, -.5)), ((31.0, 1.72, -30.8), NO.p(2.6, -8.2, -.5)), ((tx + .4, 17.0, tz - 1.4), N.p(-8.2, -12.6, -.5)), ((tx - .6, 17.0, tz - 1.4), N.p(-3.4, -11.2, -.5))):
        g.tube('UStahl', [a, tuple(b)], .14, 10, **N0)
    # runder Kiosk, weißer Technikkasten hinter dem Sockelband
    g.lathe('UTheke', (24.6, -36.6), [(1.15, Y0), (1.15, Y0 + 1.1)], 24, **N0)
    g.lathe('USchirm', (24.6, -36.6), [(1.0, Y0 + 2.2), (1.0, Y0 + 2.75)], 24, **N0)
    for a in range(6):
        x, z = 24.6 + .95 * math.cos(1.047 * a), -36.6 + .95 * math.sin(1.047 * a)
        g.tube('UKante', [(x, Y0, z), (x, Y0 + 2.2, z)], .03, 6, **N0)
    deckel(g, 'UKante', [(24.6 + 1.15 * math.cos(6.2832 * a / 20), -36.6 + 1.15 * math.sin(6.2832 * a / 20)) for a in range(20)], Y0 + 1.1)
    deckel(g, 'UKante', [(24.6 + math.cos(6.2832 * a / 20), -36.6 + math.sin(6.2832 * a / 20)) for a in range(20)], Y0 + 2.75)
    tk = Wand([(38.6, -28.6), (41.2, -24.4)])
    tk = tk if tk.n[0][0] > 0 else Wand([(41.2, -24.4), (38.6, -28.6)])
    g.box(tk, 0, tk.L, Y0, Y0 + 2.5, -1.2, 0, 'URahmenHell', faces='flrt', **N0)
    for i in range(1, 4):
        g.box(tk, tk.L * i / 4 - .02, tk.L * i / 4 + .02, Y0 + .1, Y0 + 2.4, 0, .012, 'UKante', faces='flrt', **N0)
    # Kasse, Theke, Tische, Aufsteller
    for x0, x1, z0, z1, h in ((21.6, 22.4, -29.6, -24.0, 1.10), (8.0, 14.5, -21.6, -20.8, 1.12)):
        quader(g, 'UTheke', x0, x1, z0, z1, Y0, Y0 + h, True, weite=99)
        quader(g, 'UKante', x0 - .06, x1 + .06, z0 - .06, z1 + .06, Y0 + h, Y0 + h + .04, True, True, weite=99)
    kw = Wand([(15.0, -19.3), (7.6, -19.3)])
    for i in range(5):
        g.box(kw, .3 + 1.4 * i, 1.55 + 1.4 * i, 4.2, 4.95, -.10, 0, 'USchirm', faces='flrtb', **N0)
    g.rect(kw, 0, kw.L, Y0, 4.0, .02, 'UTheke', **N0)
    g.grp = 'nah'
    for i, (x, z) in enumerate(((5.6, -21.0), (7.0, -22.6), (8.8, -24.2), (10.6, -25.8), (12.4, -27.4), (9.6, -22.6), (12.4, -24.0), (14.6, -26.0))):
        bistro(g, x, z, Y0, i)
    g.grp = 'main'
    q = Wand([(33.0, -31.0), (33.0, -35.4)])
    for a in (0, 2.3):
        kasten_reihe(g, q, a, a + 1.4, Y0 + .3, Y0 + 2.5, 1, 31 + int(a * 3))


def bistro(g, x, z, y, i):
    g.lathe('UKante', (x, z), [(.24, y + .02), (.03, y + .05), (.03, y + .72), (.33, y + .73), (.33, y + .76), (0, y + .76)], 14, **N0)
    for k in range(3):
        a = i * 1.1 + k * 2.09
        sx, sz = x + .66 * math.cos(a), z + .66 * math.sin(a)
        quader(g, 'USitz', sx - .20, sx + .20, sz - .20, sz + .20, y + .43, y + .47, True, True, weite=99)
        r = (sx + .20 * math.cos(a), sz + .20 * math.sin(a))
        g.tube('USitz', [(r[0] - .14 * math.sin(a), y + .80, r[1] + .14 * math.cos(a)), (r[0] + .14 * math.sin(a), y + .80, r[1] - .14 * math.cos(a))], .03, 5, **N0)
        for p, q in ((-.17, -.17), (.17, -.17), (-.17, .17), (.17, .17)):
            g.tube('UStahl', [(sx + p, y, sz + q), (sx + p * .9, y + .44, sz + q * .9)], .011, 4, **N0)


def galerie(g, R, y, offen_z=None, seiten='xz', dick=.38):
    """Betonplatte mit Blechbrüstung an den freien Rändern; offen_z: diese Kante liegt an der Wand"""
    platte(g, 'UBoden', R, y - dick, y, 'UBetonI', 'UBetonI')
    x0, x1, z0, z1 = min(p[0] for p in R), max(p[0] for p in R), min(p[1] for p in R), max(p[1] for p in R)
    for a, b, n in (((x0, z0), (x1, z0), (0, -1)), ((x0, z1), (x1, z1), (0, 1)), ((x0, z0), (x0, z1), (-1, 0)), ((x1, z0), (x1, z1), (1, 0))):
        if offen_z is not None and a[1] == b[1] == offen_z:
            continue
        if (n[0] and 'x' not in seiten) or (n[1] and 'z' not in seiten):
            continue
        blech(g, 'UBlech', [(a[0], y - dick - .05, a[1]), (b[0], y - dick - .05, b[1]), (b[0] + n[0] * .10, y + 1.08, b[1] + n[1] * .10), (a[0] + n[0] * .10, y + 1.08, a[1] + n[1] * .10)], (n[0], 0, n[1]), .05)


def ringnetz(g):
    """hängendes Seilnetz zwischen zwei Ringen mit der runden Plattform darin"""
    cx, cz, yo, yu, ro, ru = 12.0, -34.0, 20.6, 15.0, 3.25, 1.75
    kreis = lambda r, y, n=40, k=0: [(cx + r * math.cos(k + 6.28319 * i / n), y, cz + r * math.sin(k + 6.28319 * i / n)) for i in range(n + 1)]
    g.tube('ULamelle', kreis(ro, yo), .07, 8, **N0)
    g.tube('ULamelle', kreis(ru, yu), .06, 8, **N0)
    g.tube('ULamelle', kreis(ro * .93, yo - 1.2), .025, 5, **N0)
    for i in range(24):
        a, b = 6.28319 * i / 24, 6.28319 * (i + 1.5) / 24
        g.tube('ULamelle', [(cx + ro * math.cos(a), yo, cz + ro * math.sin(a)), (cx + ru * math.cos(b), yu, cz + ru * math.sin(b))], .010, 4, **N0)
        g.tube('ULamelle', [(cx + ro * math.cos(a), yo, cz + ro * math.sin(a)), (cx + ru * math.cos(2 * a - b), yu, cz + ru * math.sin(2 * a - b))], .010, 4, **N0)
    for i in range(6):
        a = 6.28319 * i / 6
        x, z = cx + ro * math.cos(a), cz + ro * math.sin(a)
        g.tube('ULamelle', [(x, yo, z), (cx + .6 * math.cos(a) + 2.4, 26.6, cz + .6 * math.sin(a) + 2.6)], .014, 4, **N0)
    R = [(p[0], p[2]) for p in kreis(ru - .05, 0, 24)[:-1]]
    platte(g, 'UBoden', R, yu - .10, yu + .02, 'UBlech', None)


def kellertreppe(g):
    """niedriger Kasten über der Treppe zu den unteren Sälen: Stahlrahmen mit Gittertüren, geneigtes Blechdach"""
    A, B, Cc, Dd = (46.47, -26.48), (47.82, -24.12), (45.09, -21.68), (42.07, -18.72)
    hy = {A: 4.15, B: 3.95, Cc: 4.05, Dd: 4.30}
    ring = [A, B, Cc, Dd, (36.0, -18.72), (44.6, -27.0)]
    ho = [4.15, 3.95, 4.05, 4.30, 4.75, 4.55]
    vieleck(g, 'UBlechD', [(p[0], h, p[1]) for p, h in zip(ring[:4], ho[:4])], (0, 1, 0))
    blech(g, 'UBlechD', [(Dd[0], 4.30, Dd[1]), (36.4, 5.0, -18.72), (45.2, 5.0, -27.2), (A[0], 4.15, A[1])], (.3, 1, 0), .08)
    for p, q in ((A, B), (B, Cc), (Cc, Dd)):
        w = Wand([p, q])
        if w.n[0][0] < 0 or (abs(w.n[0][0]) < .2 and w.n[0][1] < 0):
            w = Wand([q, p])
            p, q = q, p
        e = senkrecht(g, w, 'UBlechD', [(0, hy[p] - .30), (w.L, hy[q] - .30), (w.L, hy[q]), (0, hy[p])], .04)
        gittertor(g, w, .06, w.L - .06, 1.80, min(hy[p], hy[q]) - .30, 2 if w.L > 3 else 1)
    if not lmlib.GROB:
        g.tube('UHandlicht', [(42.4, 3.55, -19.6), (37.6, 1.9, -19.4)], .04, 6, **N0)      # beleuchteter Handlauf der Treppe


def gittertor(g, w, s0, s1, y0, y1, n, d=0.0, mat='UStahl'):
    """Tore aus Stahlrahmen mit Drahtgeflecht"""
    if lmlib.GROB:
        g.rect(w, s0, s1, y0, y1, d, 'UMasche', **N0)
        return
    b = (s1 - s0) / n
    for i in range(n):
        p, q = s0 + b * i + .01, s0 + b * (i + 1) - .01
        g.sweep(mat, [(p, y0 + .05), (p, y1), (q, y1), (q, y0 + .05)], [(0, d - .03), (0, d + .03), (-.06, d + .03), (-.06, d - .03)], w=w, plane='v', closed=True, smooth=False, **N0)
        vor, g.grp = g.grp, 'glas'
        g.rect(w, p + .05, q - .05, y0 + .10, y1 - .05, d, 'UMasche', **N0)
        g.grp = vor


def bau():
    g = Geo()
    huelle(g)
    kanten(g)
    dach(g)
    vordach(g)
    innen(g)
    kellertreppe(g)
    R = [(0, -18.6), (21.3, -37.35), (32.05, -43.0), (35.0, -41.3), DR[::2], DL[::2], (40.25, -35.3), (46.47, -26.48), (47.82, -24.12), (45.09, -21.68), (42.07, -18.6)]
    g.kol(R, TIEF, 9.0)
    fest = lambda *P: [g.col.extend([tuple(P[0]), tuple(P[i]), tuple(P[i + 1])]) for i in range(1, len(P) - 1)]
    fest(K1, K2, K3, K7, K8, P3)
    fest(K4, K3, K7, F1, F2)
    fest(K5, K4, F2, FG, RF, X, B2, B1)
    fest(K7, K8, F3, F1)
    fest(K4, K5, K6, K2, K3)
    fest(K1, K2, K6)
    fest(K5, B1, BG, OF, K6)
    fest(TL, TR, RF, X)
    fest(TL, TR, UR, UL)
    return fertig(g, MITTE)


def strahler():
    L = [((x, 6.2, z), 90) for x, z in ((7, -21.5), (13, -21.5), (19, -21.5), (9, -25.0), (15, -28.5), (24, -34.5), (28, -36.5), (24, -29.0), (30, -32.5), (36, -28.0), (40, -25.0))]
    L += [((x, y, z), 130) for x, y, z in ((9, 11.0, -20.6), (15, 11.0, -20.6), (21.5, 13.5, -26.8), (12, 15.8, -22.6), (8, 15.8, -20.6), (18, 19.5, -31.5), (26, 16.0, -28.0), (14, 20.0, -31.0), (30, 11.0, -30.5), (24, 21.0, -28.0), (14, 25.0, -28.0), (20, 26.0, -33.0))]
    L += [((37.2, 4.0, -37.0), 60), ((38.6, 5.6, -36.6), 50), ((35.6, 5.2, -39.4), 40), ((38.4, 3.9, -38.6), 40)]
    return lampen(L, MITTE)
