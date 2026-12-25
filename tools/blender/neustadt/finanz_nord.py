"""Finanzministerium: Straßenfront im Norden mit zwei Flügeln, Mittelrisalit, Portal mit Balkon und hohem Schieferdach

Belegt: Grundriss und Dachhöhen aus LoD2, Achsen und Geschosse aus drei Schrägfotos von der Köpckestraße, Mitte aus einem scharfen Ausschnitt.
Angenommen: Türblatt und Kartusche des Portals (auf den Fotos hinter Masten), Dachneigung zum Hof.
"""
from finanzlib import *
from finanz_sued import AX, MI, KO
from finanz_kopf import ranken, laterne, kamm

INFO = info('finanz_nord.glb', 'Straßenfront des Finanzministeriums, Achsen und Geschosse aus Schrägfotos von der Straße, Türblatt und Kartusche angenommen')
FN, MN, RN, RI = -31.90, -32.75, -34.70, 13.30              # Flucht von Flügel, Mittelbau und Risalit, halbe Risalitbreite
DY = .65                                                     # der Mittelbau hat eine höhere Ordnung ohne Kragsteine
TOR = -AX[4]                                                 # Einfahrt im Sockel des Westflügels


def einfahrt(g, w, s, br=2.30, alt=.6):
    """niedriges Tor im Sockelgeschoss"""
    o = Op(s, br, 1.0, UGZ[0] + 3 * (UGZ[1] - UGZ[0]) / 4)
    g.sweep('Stone', o.contour(), [(0, 0), (0, -.62)], w=w, plane='v', base=0, age=alt, ash=1)
    d = -.60
    g.rect(w, o.a, o.b, o.y0, o.y1, d, 'TuerDunkel', **N0)
    if not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        for i in range(17):
            x = o.a + br * (i + .5) / 17
            block(g, w, x - .03, x + .03, o.y0, o.y1, d, d + .05, 0, 'TuerDunkel', faces='flr')
        for y in (2.0, 3.4, 4.8):
            block(g, w, o.a, o.b, y, y + .10, d, d + .07, 0, 'TuerDunkel', faces='ftb')
        g.grp = vor
    schlussstein(g, w, s, o.y1 - .05, UGZ[1] + .03, .46, .34, d=.10, alt=HELL + .06)
    return Sturzloch(o)


def fluegel(g, F, i, q, alt=.46):
    w = F.wand(i)
    ax = [q * a for a in AX]
    tor = q < 0
    unterbau_(g, F, i, [(a, {}, einfahrt) if tor and a == TOR else a for a in ax], ax, alt=alt, seed=411 + q)
    glied(g, F.teile([(i, TOR - 1.15, TOR + 1.15)] if tor else [], i, i + 1), SOCKEL, .70, 'Bossen')
    ops = []
    for a in ax:
        s = sn(w, a)
        ops += aedikula(g, w, s, .97, 'drei', n=2, saeule=False)
        ops += gruppe(g, w, s, sturz=.28)
    og_wand(g, F, i, ops, alt=WAND + .08)
    g2 = [sn(w, q * MI)] + [x for a, b in zip(ax, ax[1:]) for x in sorted((sn(w, (a + b) / 2) - .60, sn(w, (a + b) / 2) + .60), reverse=q > 0)] + [sn(w, q * KO)]
    for a, b in zip(g2[::2], g2[1::2]):
        a, b = sorted((a, b))
        zug(g, [w.xz(a, 0), w.xz(b, 0)], GURT2, alt=.42)
        quaderfeld(g, w, a + .02, b - .02, 17.75, 18.55, alt=WAND + .14, seed=int(a * 3) & 255)
    for a, b in zip(ax, ax[1:]):
        pilaster_(g, w, sn(w, (a + b) / 2), alt=.34)
    L = F.teile([], i, i + 1)
    hauptgesims(g, L, alt=.52)
    attika(g, L, [(w, sn(w, (a + b) / 2)) for a, b in zip(ax, ax[1:])])
    P = [w.xz(0, 0), w.xz(w.L, 0)]
    palmetten(g, versetzt(P, -.62), 25.06)
    a, b = sorted((q * (MI - .5), q * (KO + 6.0)))
    v = FN + .60
    flaeche(g, SCHIEFER, [(b, 25.02, v), (a, 25.02, v), (a, 28.80, -29.25), (b, 28.80, -29.25)], age=.35, ash=1)
    dachkante(g, [(b, -29.25), (a, -29.25)], 28.95, k=.8)
    a, b = sorted((q * (MI - 1.0), q * (KO + 4)))
    flaeche(g, SCHIEFER, [(b, 29.05, -29.25), (a, 29.05, -29.25), (a, 29.20, -22.4), (b, 29.20, -22.4)], age=.5, ash=0)
    nei = lambda y: .60 + (y - 25.02) / 3.78 * 2.05
    for a in ax:
        dachfenster(g, w, sn(w, a), 26.75, nei)
    rohr_(g, w, sn(w, q * (MI + .30)), 24.1, stufen=((23.6, .42), (18.75, .30), (12.1, .52), (6.85, .50)), d=.14, y0=1.0)


def portal(g, F, i, alt=.36):
    """Vorbau mit zwei gequaderten Pfeilern, tiefem Bogen, Kartusche und Balkon mit Eisengitter"""
    PA, PI_, DV = 4.62, 1.62, 1.05
    v = F.wand(i, EV + DV)
    s = sn(v, 0)
    y0, br = 3.10, 2.90
    zo = (4.25, 10.62, 13)
    sch = (zo[1] - zo[0]) / zo[2]
    yk = zo[0] + 9 * sch
    l = Bogenloch(Op(s, br, y0, yk, 'arch', n=22), zone=zo, seit=.62, hoch=2.55, n=11, hell=.5)
    quaderwand(g, v, s - 2.55, s + 2.55, [l], alt=alt, seed=431, tief=.05, zone=zo, laenge=.9, zier=False, streu=.12, hell=.10, fase=.026, fug=.007)
    o = l.op
    tief = 1.35
    g.sweep('Stone', o.contour(), [(0, 0), (0, -tief)], w=v, plane='v', base=0, age=alt + .12, ash=1)
    for e in (-1, 1):                                        # Pfeiler stehen vor der Bogenwand
        p = Wand([v.xz(s - 10, .22), v.xz(s + 10, .22)])
        a, b = sorted((10 + e * 2.55, 10 + e * PA))
        quaderwand(g, p, a, b, [], alt=alt - .04, seed=433 + e, rand=(a, b), tief=.05, zone=zo, laenge=.95, zier=False, streu=.12, hell=.12, fase=.026, fug=.007)
        x = Wand([v.xz(s + e * PA, .22), v.xz(s + e * PA, -DV - .1)][::e])
        quaderwand(g, x, 0, x.L, [], alt=alt + .05, seed=437 + e, rand=(0, x.L), tief=.05, zone=zo, laenge=.9, zier=False, streu=.12, hell=.1, fase=.026, fug=.007)
        x = Wand([v.xz(s + e * 2.55, -.06), v.xz(s + e * 2.55, .22)][::e])
        g.rect(x, 0, x.L, zo[0], zo[1], -.02, age=alt + .1, ash=1)
        A, B = s + min(e * 2.45, e * (PA + .02)), s + max(e * 2.45, e * (PA + .02))
        P = [v.xz(A, -DV - .1 if e < 0 else 0), v.xz(A, .24), v.xz(B, .24), v.xz(B, -DV - .1 if e > 0 else 0)]
        zug(g, P, [(.14, FUSS), (.14, 3.95), (.10, 4.02), (.12, 4.10), (.12, 4.20), (.02, 4.27), (-.05, 4.28)], alt=.62)
        laterne(g, Wand([v.xz(s - 10, .22), v.xz(s + 10, .22)]), 10 + e * 3.1, 6.6, 0)
    for a, b in ((s - 2.55, o.a), (o.b, s + 2.55)):
        g.rect(v, a, b, FUSS, zo[0] + .01, 0, QU, age=.6, ash=1)
    # Schlussstein mit Kartusche
    schlussstein(g, v, s, o.top - .04, 10.66, .80, .58, d=.20, alt=.28)
    x, z = v.xz(s, .22)
    g.fig('fm_eckzier', x, o.top - .10, z, v.yaw(s), .62)
    # Tor
    d = -tief
    rot = 'TuerRot'
    g.rect(v, o.a, o.b, y0, yk - .02, d, rot, **N0)
    X = o.ss()
    g.between(v, X, np.full_like(X, yk), o.hi(X), d - .02, 'GlasHaus', **N0)
    if not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        h = yk - y0
        zug(g, [v.xz(o.a, d), v.xz(o.b, d)], [(0, yk - .46), (.06, yk - .42), (.06, yk - .34), (.12, yk - .24), (.16, yk - .20), (.16, yk - .08), (.20, yk - .02), (0, yk)], mat=rot, alt=0)
        block(g, v, s - .06, s + .06, y0, yk - .44, d, d + .08, 0, rot)
        for e in (-1, 1):
            a, b = sorted((s + e * .10, s + e * (br / 2 - .12)))
            for u, f in ((.03, .17), (.21, .58), (.62, .89)):
                p, q = y0 + h * u, y0 + h * f
                g.sweep(rot, [(a + .06, p), (a + .06, q), (b - .06, q), (b - .06, p)], [(0, d), (0, d + .05), (-.05, d + .06), (-.09, d + .01)], w=v, plane='v', closed=True, **N0)
                m = (p + q) / 2
                g.scheibe(v, (a + b) / 2, m, [(.17, d), (.16, d + .05), (.10, d + .025), (.05, d + .06), (0, d + .08)], 14, rot, sq=(1, min(1.5, (q - p) / .6)), **N0)
        ranken(g, v, s, yk + .04, d + .04, [(.32, .30, .24, 200, 1, .016), (.84, .28, .22, 340, -1, .016), (.26, .78, .20, 90, -1, .014), (.70, .72, .19, 250, 1, .014), (1.16, .22, .14, 200, 1, .014), (1.06, .58, .12, 20, -1, .012), (.44, 1.12, .14, 40, 1, .012)])
        g.tube('Eisen', [(v.xz(a, d + .04)[0], float(y) - .05, v.xz(a, d + .04)[1]) for a, y in zip(X[1:-1], o.hi(X[1:-1]))], .03, 5, **N0)
        g.grp = vor
    # Gebälk und Balkonplatte auf Konsolen
    G = [v.xz(s - PA - .02, -DV - .1), v.xz(s - PA - .02, .24), v.xz(s + PA + .02, .24), v.xz(s + PA + .02, -DV - .1)]
    zug(g, G, [(-.4, 10.60), (.04, 10.62), (.08, 10.70), (.02, 10.80), (.0, 10.82), (.0, 11.32), (.05, 11.38), (.10, 11.46), (.10, 11.50), (.42, 11.86), (.46, 11.88), (.46, 12.06), (.52, 12.14), (.56, 12.20), (.56, 12.28), (-1.6, 12.32)], alt=.52)
    for k in range(13):
        c = s + (k - 6) * .74
        block(g, v, c - .13, c + .13, 11.50, 11.84, .24, .58, .5, faces='flrb')
    gitter(g, Wand([v.xz(s - 10, 0), v.xz(s + 10, 0)]), 10, PA + .42, .66, -DV, 12.30)
    # Freitreppe zwischen Wangen
    n, h = 10, .165
    for k in range(n):
        y = y0 - k * h
        block(g, v, s - 2.30, s + 2.30, y - h - (.7 if k == n - 1 else .02), y, -tief - .1 if k == 0 else .0 + .31 * (k - 1), .0 + .31 * k + .02, .5, faces='ft')
    for e in (-1, 1):
        a, b = sorted((s + e * 2.30, s + e * 2.86))
        block(g, v, a, b, FUSS - .6, 3.12, .0, 1.55, .62, faces='flrt')
        block(g, v, a, b, FUSS - .6, 1.75, 1.55, 2.95, .62, faces='flrt')
        for R in (0,):
            P = [(e * 2.18, y0 + .92, .05), (e * 2.18, y0 + .92 - 9 * h * .5, 1.42), (e * 2.18, y0 + .92 - 9 * h, 2.80)]
            g.tube('Eisen', [(v.xz(s + a_, c)[0], y, v.xz(s + a_, c)[1]) for a_, y, c in P], .026, 6, **N0)
            for a_, y, c in P:
                p = v.xz(s + a_, c)
                g.tube('Eisen', [(p[0], y - 1.0, p[1]), (p[0], y, p[1])], .02, 5, **N0)


def gitter(g, w, s, b, d, d0, y, h=.95):
    """Balkongitter: gebauchte Stäbe, Ringe im Sockelfeld, Handlauf"""
    P = [(s - b, d0), (s - b, d), (s + b, d), (s + b, d0)]
    r = lambda Q, q, n=4: g.tube('Eisen', [(w.xz(a, c)[0], e, w.xz(a, c)[1]) for a, e, c in Q], q, n, **N0)
    for e, q in ((y + .08, .018), (y + .30, .014), (y + h, .032)):
        for A, B in zip(P, P[1:]):
            r([(A[0], e, A[1]), (B[0], e, B[1])], q, 5)
    if lmlib.GROB:
        for k in range(24):
            a = s - b + 2 * b * k / 23
            r([(a, y, d), (a, y + h, d)], .02, 3)
        return
    vor, g.grp = g.grp, 'nah'
    for A, B in zip(P, P[1:]):
        L = math.hypot(B[0] - A[0], B[1] - A[1])
        n = max(2, int(L / .15))
        front_ = A[1] == B[1]
        for k in range(n + 1):
            t = k / n
            a, c = A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t
            o = (0, .07) if front_ else ((-.07 if A[0] < s else .07), 0)
            r([(a, y, c), (a + o[0] * .5, y + .30, c + o[1] * .5), (a + o[0], y + .50, c + o[1]), (a + o[0] * .3, y + .75, c + o[1] * .3), (a, y + h, c)], .0085 if k % 8 else .018, 4)
            if front_ and k % 2 == 0 and k < n:
                t2 = np.linspace(0, 2 * math.pi, 9)
                r([(a + .075 + .07 * math.cos(u), y + .19 + .10 * math.sin(u), c + .02) for u in t2], .008, 3)
    g.grp = vor


def mitte(g, F, alt=.48):
    G = [F.wand(i) for i in range(9)]
    he, wa, du = HELL, WAND + .06, DUNKEL + .06
    # Unterbau
    for i in (1, 3, 5, 7):
        unterbau_(g, F, i, [], [], alt=alt, seed=451 + i)
    for i, e in ((2, 1), (6, -1)):
        unterbau_(g, F, i, [e * 16.45], [e * 16.45], alt=alt, seed=451 + i)
    A = [-10.1, -6.1, 6.1, 10.1]
    unterbau_(g, F, 4, A, A, ganz=[(-4.55, 4.55)], alt=alt, seed=461)
    glied(g, F.teile([(4, -4.62, 4.62)], 1, 8), SOCKEL, .70, 'Bossen')
    glied(g, F.teile([(4, -4.62, 4.62)]), SBAND, .56)
    glied(g, [F.P], GURT, .52)
    portal(g, F, 4)
    # Seitenachsen
    for i, e in ((2, 1), (6, -1)):
        w = G[i]
        s = sn(w, e * 16.45)
        ops = gruppe(g, w, s, .97, .36, y=F1, rand=.22, alt=he, bank=.12)
        ops += gruppe(g, w, s, .92, .40, alt=he, sturz=.28, bank=.14)
        og_wand(g, F, i, ops, y1=AR + DY + .02, alt=wa)
        a, b = s - 1.45, s + 1.45
        quaderfeld(g, w, a, b, 16.62, 18.62, alt=wa + .14, seed=471 + e)
        quaderpfeiler(g, F, i, e * MI, e * (MI - 1.45), y1=21.20 + DY, alt=du, seed=473 + e, ecke=(e > 0, e < 0))
        quaderstreifen(g, w, *sorted((sn(w, e * (RI + .02)), sn(w, e * (RI + 1.45)))), d=.05, y1=AR + DY, alt=wa + .1, seed=475 + e)
    for i in (1, 3, 5, 7):
        og_wand(g, F, i, [], y1=AR + DY + .02, alt=wa + .1)
    for i, k in ((3, (False, True)), (5, (True, False))):
        w = G[i]
        z = [w.xz(0, 0)[1], w.xz(w.L, 0)[1]]
        quaderpfeiler(g, F, i, RN, RN + 1.5, y1=21.20 + DY, alt=du, seed=477 + i, ecke=k)
    for i, k in ((1, (False, True)), (7, (True, False))):
        quaderpfeiler(g, F, i, MN, MN + .8, y1=21.20 + DY, alt=du, seed=481 + i, ecke=k)
    # Risalit
    w = G[4]
    ops = []
    for e in (-1, 1):
        for a in (6.1, 10.1):
            s = sn(w, e * a)
            ops += gruppe(g, w, s, 1.55, .4, 1, F1, .26, alt=he, bank=.12)
            ops += gruppe(g, w, s, .92, .40, alt=he, sturz=.28, bank=.14)
            quaderfeld(g, w, s - 1.28, s + 1.28, 16.70, 18.62, alt=wa + (.16 if a > 8 else .05), seed=int(490 + e * a), hell=.3)
        quaderpfeiler(g, F, 4, e * RI, e * (RI - 1.95), y1=21.20 + DY, alt=du, seed=497 + e, ecke=(e > 0, e < 0))
        pilaster_(g, w, sn(w, e * 8.05), 1.15, .14, alt=.24, y1=AR + DY)
        feld_(g, w, sn(w, e * 8.05), 13.35, 14.55, .82, .14)
        a, b = sorted((sn(w, e * 2.80), sn(w, e * 4.55)))
        quaderstreifen(g, w, a, b, d=.12, y1=AR + DY - .62, alt=.24, seed=501 + e)
        zug(g, [w.xz(a, 0), w.xz(a, .12), w.xz(b, .12), w.xz(b, 0)], [(0, AR + DY - .62), (.04, AR + DY - .60), (.04, AR + DY - .52), (.0, AR + DY - .48), (.0, AR + DY - .28), (.10, AR + DY - .12), (.12, AR + DY)], alt=.24)
    s = sn(w, 0)
    ops += gruppe(g, w, s, 1.12, .40, 3, F1, .22, alt=he, bank=.10)
    ops += gruppe(g, w, s, .92, .44, 3, F2, .24, alt=he, sturz=.28, bank=.14)
    quaderfeld(g, w, s - 2.78, s + 2.78, 16.66, 18.62, alt=.22, seed=505, streu=.07)
    og_wand(g, F, 4, ops, y1=AR + DY + .02, alt=wa)
    # Gesims und Dach
    L = F.teile([], 1, 8)
    P = F.P[1:9]
    g.sweep('Stone', P, [(a, b + DY) for a, b in ARCHI], age=HELL + .06, ash=0, caps=True)
    g.sweep('Stone', P, [(0, 23.10 + DY), (.05, 23.16 + DY), (.08, 23.26 + DY), (.16, 23.44 + DY), (.30, 23.62 + DY), (.34, 23.66 + DY), (.34, 23.72 + DY), (.72, 23.76 + DY), (.72, 23.98 + DY), (.78, 24.02 + DY), (.90, 24.18 + DY), (.92, 24.26 + DY), (.92, 24.30 + DY), (-.7, 24.55 + DY)], age=.34, ash=0, caps=True)
    dach(g)
    kasten_(g, -MI - EV, MN - EV, MI + EV, -19.5, -1.0, 25.2)
    kasten_(g, -RI - EV, RN - EV, RI + EV, MN, -1.0, 25.2)
    kasten_(g, -MI + 2.8, MN + 2.8, MI - 2.8, -21.0, 25.2, 32.4)
    kasten_(g, -RI + 2.8, RN + 2.8, RI - 2.8, -28.0, 25.2, 32.4)
    kasten_(g, -4.9, RN - EV - 1.35, 4.9, RN, 3.0, 12.3)
    for e in (-1, 1):
        a, b = sorted((e * 1.55, e * 4.9))
        kasten_(g, a, RN - EV - 1.35, b, RN, -1.0, 3.0)
    n = 10
    for k in range(n):                                       # Stufen als niedrige Quader begehbar
        kasten_(g, -2.3, RN - EV - 1.05 - .02 - .31 * k, 2.3, RN - EV, -1.0, 3.10 - k * .165)


@nah
def feld_(g, w, s, y0, y1, br, d):
    """erhabenes Rahmenfeld im Sockel eines Pilasters"""
    b = br / 2
    g.sweep('Stone', [(s - b, y0), (s - b, y1), (s + b, y1), (s + b, y0)], [(0, d), (0, d + .05), (-.05, d + .06), (-.10, d + .015)], w=w, plane='v', closed=True, age=.3, ash=0)


def dach(g):
    """hohes Dach mit T-förmiger Plattform; zu den Flügeln hin endet es mit senkrechten Schieferwangen"""
    e, y0, y1 = 4.8, 24.55 + DY, 32.15
    a, b, c, d = MI - .30, MN + e + .6, RI - e - .6, RN + e + .6
    walm(g, (-a, MN + .62, a, -19.9), y0, (-a, b, a, -22.6), y1, offen='OW', grat=False)
    for q in (-1, 1):
        P = [(q * a, y0, MN + .62), (q * a, y1, b), (q * a, y1, -22.6), (q * a, y0, -19.9)]
        g.poly(SCHIEFER, P, n=(q, 0, 0), age=.35, ash=1)
        g.tube(BLECH, [(q * a, y0, MN + .62), (q * a, y1, b)], .07, 6, age=.5, ash=0)
    walm(g, (-RI + .62, RN + .62, RI - .62, -26.0), y0, (-c, d, c, -26.0), y1, offen='S')
    K = [(a, -22.6), (a, b), (c, b), (c, d), (-c, d), (-c, b), (-a, b), (-a, -22.6)]
    dachkante(g, K, y1 + .05, zu=True)
    flachdach(g, (-a, b - .02, a, -22.6), y1 + .22)
    flachdach(g, (-c, d, c, b), y1 + .22)
    P = [(MI, MN), (RI, MN), (RI, RN), (-RI, RN), (-RI, MN), (-MI, MN)]
    palmetten(g, versetzt(P, -.66), y0 + .04)
    firstgitter(g, [(c - .1, b), (c - .1, d + .12), (-c + .1, d + .12), (-c + .1, b)], y1 + .20, h=.8)
    for x, z in ((0, d + .12), (c - .1, d + .12), (-c + .1, d + .12)):
        gitterpfosten(g, x, z, y1 + .18, gross=x == 0)
    for q in (-1, 1):
        kamm(g, (q * (RI - .62), y0, RN + .62), (q * c, y1, d))
    w = Wand([(RI - .62, RN + .62), (-RI + .62, RN + .62)])
    nei = lambda y: (y - y0) / (y1 - y0) * e
    for k in range(4):
        dachfenster(g, w, w.L / 2 + (k - 1.5) * 1.02, 30.35, nei, br=.86, h=.95)


def bau():
    g = Geo()
    F = Front([(KO, FN), (MI, FN), (MI, MN), (RI, MN), (RI, RN), (-RI, RN), (-RI, MN), (-MI, MN), (-MI, FN), (-KO, FN)])
    fluegel(g, F, 0, 1)
    fluegel(g, F, 8, -1)
    mitte(g, F)
    for q in (1, -1):
        kasten_(g, min(q * MI, q * KO), FN - EV, max(q * MI, q * KO), -19.5, -1.0, 25.1)
        kasten_(g, min(q * MI, q * KO), FN + 1.6, max(q * MI, q * KO), -21.0, 25.1, 29.1)
    return g


strahler = lambda: []                                         # nur die Elbfront ist angestrahlt
ANSICHTEN = {
    'strasse': ansicht((-30, 2.4, -66), (-4, 14, -34), 60, (20, 40)), 'portal': ansicht((-7, 2.4, -50), (0, 8, -35), 58, (15, 45)), 'fluegel': ansicht((44, 2.4, -56), (34, 14, -32), 56, (330, 40)),
}
