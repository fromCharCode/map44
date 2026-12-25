"""Finanzministerium: Mittelbau der Elbfront mit korinthischem Portikus, Giebelbild, Attikageschoss, Haubendach und Elbterrasse

Belegt: Achsen, Säulen, Höhen, Giebelbild und Inschrift rechts nach Fotos. Angenommen: Jahreszahl links (der Giebel verdeckt den Schluss,
Baubeginn 1890 laut Literatur), Krümmung der beiden Freitreppen, Stufenzahl.
"""
from finanzlib import *

INFO = info('finanz_mitte.glb', 'Mittelbau des Finanzministeriums mit Portikus und Giebelbild (Entwurf Anton Dietrich, 1833 bis 1904, hier eigene Nachzeichnung), Freitreppen im Grundriss nach Fotos geschätzt')
MI, PF = 19.35, 13.90                                       # halbe Breite von Mittelbau und Portikus
FV, MV, PV = 32.10, 35.45, 37.35                            # Flucht der Flügel, des Mittelbaus und des Portikus
LV = 35.45                                                  # Rückwand der Säulenhalle
SX, SR = (-7.47, -2.49, 2.49, 7.47), .56                    # Säulenachsen und Halbmesser
SV_ = PV - .50                                              # Säulenmitte
EP = 11.97                                                  # Innenkante der Eckpfeiler
HU = 22.06                                                  # Halsfeld der Eckpfeiler
KU, KO, AO, FO, GE = 22.09, 23.39, 24.26, 25.03, 26.02      # Kapitell, Architrav, Fries, Hauptgesims des Portikus
NEI = .432                                                  # Neigung des Giebels
SPITZE = 32.45
AV, AU = 34.95, 18.80                                       # Flucht des Attikageschosses
HV0 = 24.10                                                 # Rückseite des Attikageschosses

P_ARCHI = [(-.3, KO), (.0, KO), (.0, KO + .24), (.04, KO + .26), (.04, KO + .50), (.08, KO + .52), (.08, KO + .70), (.15, KO + .78), (.18, KO + .81), (.18, KO + .87), (.0, KO + .90), (.0, FO)]
P_KRANZ = [(.0, FO - .02), (.05, FO + .01), (.06, FO + .06), (.18, FO + .22), (.21, FO + .27), (.21, FO + .33), (.25, FO + .34), (.25, FO + .70), (.98, FO + .72), (.98, FO + .92), (1.02, FO + .95), (1.02, GE), (-.4, GE + .03)]


def portikus(g):
    F = Front([(-PF, MV), (-PF, PV), (PF, PV), (PF, MV)])
    w = F.wand(1)
    m = w.L / 2
    # Eckpfeiler aus Quadern, tief bis an die Hallenwand
    for q in (-1, 1):
        a, b = sorted((q * EP, q * PF))
        quaderpfeiler(g, F, 1, a, b, d=0, y0=13.20, y1=KU, alt=DUNKEL - .06, seed=31 + q, kap=False, ecke=(q < 0, q > 0))
        i = 0 if q < 0 else 2
        quaderpfeiler(g, F, i, MV, PV, d=0, y0=13.20, y1=KU, alt=DUNKEL, seed=41 + q, kap=False, ecke=(q > 0, q < 0))
        wi = kopfwand(1, LV, PV, -EP) if q < 0 else kopfwand(-1, LV, PV, -EP)
        g.box(wi, 0, wi.L, 12.35, KO + .02, -.1, 0, faces='f', age=WAND, ash=1)
        P = [(q * EP, LV), (q * EP, PV), (q * PF, PV), (q * PF, MV)]
        P = P[::-1] if q > 0 else P
        if q < 0:
            P = P[::-1]
            P = [(-PF, MV), (-PF, PV), (-EP, PV), (-EP, LV)]
        else:
            P = [(EP, LV), (EP, PV), (PF, PV), (PF, MV)]
        zug(g, P, [(.12, 12.36), (.12, 13.00), (.16, 13.05), (.16, 13.18), (.08, 13.22), (.10, 13.30), (.10, 13.38), (.04, 13.42), (.06, 13.50), (.0, 13.56)], alt=DUNKEL)
        # Halsfeld mit zwei Ranken, darüber das Kapitell der Säulenordnung in ganzer Pfeilerbreite
        zug(g, P, [(.0, HU - .03), (.04, HU), (.04, HU + .06), (.015, HU + .08), (.015, HU + .37), (.04, HU + .39), (.04, HU + .44), (.0, HU + .47), (.0, 22.60)], alt=HELL + .06)
        for wx, s, br in ((w, m + q * (EP + PF) / 2, PF - EP), (F.wand(i), F.wand(i).L / 2, PV - LV)):
            x, z = wx.xz(s, .0)
            g.fig('fm_kapitell', x, 22.52, z, wx.yaw(s), 1.0)
            g.fig('fm_halsranke', x, HU + .08, z, wx.yaw(s), 1.0)
            g.box(wx, s - br / 2, s + br / 2, 22.5, KO + .02, -.1, 0, faces='f', age=HELL, ash=0)
        zug(g, P, [(.0, KO - .16), (.12, KO - .13), (.16, KO - .10), (.16, KO - .02), (-.1, KO)], alt=HELL + .06)
    # Säulen auf den Postamenten der Brüstung
    for x in SX:
        s = m + x
        g.pfosten(w, s, 1.36, 12.36, .92, 1.20, -.50, age=.28)
        g.column((s, -.50), SR, 13.28, KU + .02, w=w, hb=.52, hc=.02, segs=28, cap=False, trommel=1.25, age=HELL + .04, ash=1.0)
        g.capital(w, s, KU, KO - KU, SR * 1.72, -.50, rund=True, age=HELL)
    gr = [-EP] + [v for x in SX for v in (x - .68, x + .68)] + [EP]
    for a, b in zip(gr[::2], gr[1::2]):
        g.balustrade(w, m + a, m + b, 12.36, .86, .30, -.26, .30, r=.085, age=.26)
    # Halle: Boden, Rückwand mit Wandpfeilern, Fenster
    flaeche(g, 'Platten', [(-EP, 12.37, PV - .1), (EP, 12.37, PV - .1), (EP, 12.37, LV), (-EP, 12.37, LV)], age=.4, ash=0)
    h = sued(-EP, EP, LV)
    c = h.L / 2
    ops = []
    for x in (-9.96, -4.98, 0, 4.98, 9.96):
        o = Op(c + x, 1.60, 12.75, F1[1])
        scheibe_(g, h, o, dep=.30, frame=[(.26, 0), (.26, .05), (.21, .08), (.17, .05), (.05, .05), (0, .07)], alt=HELL, un=(.38,), kp=.70)
        ops.append(o)
        ops += gruppe(g, h, c + x, 1.27, .31, 2, (19.06, 21.42), .22, kp=.68)
        if not lmlib.GROB:                                   # vertiefte Rundfelder über den Fenstern
            g.scheibe(h, c + x, 23.25, [(.52, .0), (.50, .04), (.44, .04), (.40, .0)], 20, sq=(2.6, 1.0), age=HELL, ash=0)
    feld(g, h, 0, h.L, 12.36, 24.05, ops, alt=HELL + .04)
    for x in SX:
        g.box(h, c + x - .58, c + x + .58, 12.36, 24.05, 0, .16, faces='flr', age=HELL + .08, ash=1)
        zug(g, [h.xz(c + x - .58, 0), h.xz(c + x - .58, .16), h.xz(c + x + .58, .16), h.xz(c + x + .58, 0)], [(0, 22.02), (.05, 22.06), (.05, 22.14), (0, 22.18), (0, 22.32), (.07, 22.42), (.09, 22.52), (-.05, 22.54)], alt=HELL)
    kan = [-EP] + [v for x in SX for v in (x - .58, x + .58)] + [EP]
    for a, b in zip(kan[::2], kan[1::2]):
        zug(g, [h.xz(c + a, 0), h.xz(c + b, 0)], [(0, 18.56), (.05, 18.60), (.05, 18.76), (.13, 18.86), (.13, 18.97), (.0, 19.0)], alt=HELL + .1)
        zug(g, [h.xz(c + a, 0), h.xz(c + b, 0)], [(0, 22.34), (.04, 22.36), (.10, 22.46), (.10, 22.54), (0, 22.58)], alt=HELL + .06)
    # Decke mit Unterzügen und Leuchten
    flaeche(g, 'PutzCreme', [(-EP, 24.02, LV), (EP, 24.02, LV), (EP, 24.02, PV - .2), (-EP, 24.02, PV - .2)], unten=True, age=.25, ash=0)
    if not lmlib.FLACH:
        for x in SX:
            w2 = sued(x - .55, x + .55, SV_ - .45)
            block(g, w2, 0, w2.L, 23.42, 24.02, LV - SV_ + .45, 0, HELL + .1, faces='b')
            for q in (-1, 1):
                w3 = kopfwand(q, LV, SV_, q * (x + q * .55))
                g.box(w3, 0, w3.L, 23.42, 24.02, -.05, 0, faces='f', age=HELL + .1, ash=0)
        for x in (-9.96, -4.98, 0, 4.98, 9.96):
            for e in (-.8, .8):
                g.lathe('Eisen', (x + e, 36.35), [(0, 23.66), (.13, 23.70), (.17, 23.80), (.10, 23.86), (.04, 23.88), (.04, 24.02)], 9, **N0)
    # Gebälk: Vorderseite, Untersicht, Innenseite
    L = [F.P]
    g.sweep('Stone', F.P, P_ARCHI, age=HELL + .04, ash=0, caps=True)
    g.sweep('Stone', F.P, P_KRANZ, age=.42, ash=0, caps=True)
    flaeche(g, 'Stone', [(-PF, KO, PV - 1.06), (PF, KO, PV - 1.06), (PF, KO, PV), (-PF, KO, PV)], unten=True, age=HELL + .1, ash=0)
    wi = nord(-EP, EP, PV - 1.06)
    g.rect(wi, 0, wi.L, KO, 24.05, 0, age=HELL + .1, ash=0)
    Q = versetzt(F.P, .25)
    modillons(g, Q, FO + .36, FO + .71, 0, .66, .83, .34, .45, rand=.28)
    eier(g, versetzt(F.P, .06), FO + .17, 0, alt=.34)


def giebel(g):
    """Dreiecksgiebel mit schrägem Kragsteingesims, darin das Majolikabild"""
    w = sued(-PF, PF, PV)
    m = w.L / 2
    aus = 1.02
    e = PF + aus                                             # Traufspitze
    top = lambda x: SPITZE - abs(x) * NEI
    # Tympanon
    ti = -.50
    ub = GE + .02
    b0 = (SPITZE - .72 - ub) / NEI
    giebelfeld(g, w, m, ub, 2 * b0, SPITZE - .72 - ub, ti, alt=.30)
    zug(g, [w.xz(m - b0, ti), w.xz(m + b0, ti)], [(.16, GE), (.16, GE + .26), (.12, GE + .30), (.10, GE + .42), (.02, GE + .46)], alt=.30)
    # Bildfeld mit Rahmenleiste
    y0, hb = 26.56, 9.32
    yo = y0 + hb * NEI
    P = [(m - hb, y0), (m, yo), (m + hb, y0)]
    V, N = w.map(np.array([p[0] for p in P]), np.array([p[1] for p in P]), np.full(3, ti + .035), np.repeat([[0, 0, 1.0]], 3, 0))
    g.add('Majolika', V, N, np.array([[0, 1], [.5, 0], [1, 1]], float) / getattr(g, 'uvs', 1.0), [(0, 1, 2)], age=0, ash=0)
    g.sweep('Stone', P, [(.16, ti), (.16, ti + .07), (.10, ti + .10), (.03, ti + .06), (.0, ti + .035)], w=w, plane='v', closed=True, age=.28, ash=0)
    # Schräggesims: Profil quer zur Dachlinie, von oben nach unten
    B = lambda k: [(m - e, top(e) - k), (m, SPITZE - k), (m + e, top(e) - k)]
    pr = [(0, -.6), (0, aus), (-.06, aus), (-.13, aus - .07), (-.17, aus - .10), (-.40, aus - .10), (-.42, .27), (-.74, .25), (-.76, .20), (-.82, .19), (-.98, .05), (-1.03, .03), (-1.05, ti + .02), (-1.42, ti + .02), (-1.44, ti)]
    g.sweep('Stone', B(0), pr, w=w, plane='v', caps=True, age=.60, ash=0)
    if not lmlib.GROB:                                       # Kragsteine senkrecht unter der schrägen Platte, dazu der Eierstab
        k = 1 / math.cos(math.atan(NEI))
        for q in (-1, 1):
            for i in range(16):
                x = .42 + i * .83
                yo_ = lambda s: top(s) - .42 * k
                if yo_(x + .17) - .40 < ub + .1:
                    continue
                S = [x - .17, x + .17]
                for d0, d1 in ((.25, .86),):
                    a, b = [m + q * s for s in S]
                    ya, yb = yo_(S[0]), yo_(S[1])
                    if q < 0:
                        a, b, ya, yb = b, a, yb, ya
                    sch = lambda s0, y0_, y1_, da, db: [(s0, y0_, da), (s0, y0_, db), (s0, y1_, db), (s0, y1_, da)]
                    f = lambda *R: g.poly('Stone', [(w.xz(s, d)[0], y, w.xz(s, d)[1]) for s, y, d in R], age=.62, ash=0)
                    f((a, ya - .34, d1 - .10), (b, yb - .34, d1 - .10), (b, yb, d1), (a, ya, d1))
                    f((a, ya - .34, d0), (b, yb - .34, d0), (b, yb - .34, d1 - .10), (a, ya - .34, d1 - .10))
                    f((a, ya - .34, d0), (a, ya - .34, d1 - .10), (a, ya, d1), (a, ya, d0))
                    f((b, yb - .34, d1 - .10), (b, yb - .34, d0), (b, yb, d0), (b, yb, d1))
        vor, g.grp = g.grp, 'nah'
        for q in (-1, 1):
            L_ = (e - 1.6) / math.cos(math.atan(NEI))
            n = int(L_ / .40)
            co, si = math.cos(math.atan(NEI)), math.sin(math.atan(NEI))
            K = np.array([[0, 0, 1.0], [-1, 0, .12], [0, 1, .12], [1, 0, .12], [0, -1, .02], [-.7, .75, .1], [.7, .75, .1]])
            for i in range(n):
                l = .30 + i * .40
                cx, cy = l * co + .90 * -si * 1, 0
                X = l * co
                Y = SPITZE - l * si - .90 / co
                if Y < ub + .15:
                    break
                A = K[:, 0] * .13
                H = K[:, 1] * .13
                S = m + q * (X + A * co + H * 0)
                YY = Y - A * si + H
                V, N = w.map(S, YY, .06 + K[:, 2] * .15, K / np.linalg.norm(K, axis=1)[:, None])
                g.add('Stone', V, N, np.stack([S, YY], 1), [(0, 2, 5), (0, 5, 1), (0, 6, 2), (0, 3, 6), (0, 1, 4), (0, 4, 3)], age=.4, ash=0)
        g.grp = vor
    # Blechdach bis an das Attikageschoss
    for q in (-1, 1):
        P = [(q * (e + .02), top(e) + .03, PV + aus + .02), (0, SPITZE + .03, PV + aus + .02), (0, SPITZE + .03, AV - .05), (q * (e + .02), top(e) + .03, AV - .05)]
        flaeche(g, 'KupferBraun', P if q < 0 else P[::-1], age=.35, ash=0)
        w4 = kopfwand(q, AV, PV + aus, e)
        g.box(w4, 0, w4.L, GE, top(e) + .03, -.05, 0, BLECH, faces='f', age=.5, ash=0)
    g.tube(BLECH, [(0, SPITZE + .06, PV + aus), (0, SPITZE + .06, AV)], .07, 6, age=.5, ash=0)


def seitenachsen(g):
    P = [(-MI, FV - .3), (-MI, MV), (-PF, MV), (-PF, PV), (PF, PV), (PF, MV), (MI, MV), (MI, FV - .3)]
    F = Front(P)
    al = .46
    ax = 15.95
    a9 = (-9.96, dict(br=2.13, ringe=True, luenette=True, n=11))
    por = [(x, dict(br=2.13, ringe=x != 0, luenette=True, n=11, tuer_=x == 0, y0=7.02 if x == 0 else 7.96, hell=.55)) for x in (-9.96, -4.98, 0, 4.98, 9.96)]
    sei = lambda x: [(x, dict(br=1.80, ringe=True, luenette=True, n=9, hell=.5))]
    for i, ug, eg in ((0, [], []), (1, [-ax], sei(-ax)), (2, [], []), (3, [-9.96, 9.96], por), (4, [], []), (5, [ax], sei(ax)), (6, [], [])):
        unterbau_(g, F, i, ug, eg, alt=al, seed=100 + 7 * i, hellq=.20)
    L = [F.P]
    glied(g, L, SOCKEL, .62, 'Bossen')
    glied(g, L, SBAND, .52)
    glied(g, L, GURT, .42)
    # Obergeschosse der Seitenachsen
    for q in (-1, 1):
        i = 1 if q < 0 else 5
        w = F.wand(i)
        s = sn(w, q * ax)
        ops = og1_gerade(g, w, s) + gruppe(g, w, s, .98, .40, sturz=.30)
        og_wand(g, F, i, ops)
        a, b = sorted((q * 17.75, q * MI))
        quaderpfeiler(g, F, i, a, b, d=.14, seed=61 + q, ecke=(q < 0, q > 0))
        j = 0 if q < 0 else 6
        ws = F.wand(j)
        quaderpfeiler(g, F, j, MV - 1.6, MV, d=.14, seed=71 + q, ecke=(q > 0, q < 0))
        og_wand(g, F, j, [])
        a, b = sorted((q * PF, q * 17.75))
        glied(g, [[(a, MV), (b, MV)]], GURT2, .34)
        LP = [[(-MI, FV - .3), (-MI, MV), (-PF, MV)] if q < 0 else [(PF, MV), (MI, MV), (MI, FV - .3)]]
        hauptgesims(g, LP, alt=.55)
        rohr_(g, w, sn(w, q * (PF + .22)), 24.1, stufen=((23.6, .42), (18.75, .30), (12.1, .52), (6.85, .50)), d=.14, y0=2.0)


def tafel(g, w, s, y, br, ho, zeilen):
    """gerahmte Inschrifttafel mit vergoldeten Buchstaben"""
    a, b = s - br / 2, s + br / 2
    g.sweep('Stone', [(a, y), (a, y + ho), (b, y + ho), (b, y)], [(.30, 0), (.30, .10), (.24, .15), (.14, .10), (.06, .12), (0, .04)], w=w, plane='v', closed=True, age=.55, ash=0)
    g.rect(w, a, b, y, y + ho, .04, age=.62, ash=0)
    if lmlib.GROB:
        return
    n = len(zeilen)
    for i, t in enumerate(zeilen):
        schrift(g, w, s, y + ho - (i + 1) * ho / n + .17, .37 if i != 1 else .31, t, .075, dick=.20, spat=.17)


def attikageschoss(g):
    P = [(-AU, HV0), (-AU, AV), (AU, AV), (AU, HV0)]
    F = Front(P + [])
    G = Front(P, zu=True)
    y0, y1 = 24.2, 29.35
    glied(g, [P], [(.42, y0), (.42, 24.98), (.36, 25.06), (.16, 25.16), (.10, 25.30), (.10, 25.42), (-.02, 25.50)], SCHWARZ, zu=True)
    for i in range(4):
        w = G.wand(i)
        feld(g, w, 0, w.L, 25.4, y1 + .1, [], alt=SCHWARZ - .08)
    # Eckpfeiler und Pfeiler neben dem Giebel
    for q in (-1, 1):
        w = G.wand(1)
        m = w.L / 2
        for a, b in ((AU - 1.55, AU), (12.6, 14.1)):
            s = sorted((m + q * a, m + q * b))
            quaderwand(g, Wand([w.xz(s[0], .16), w.xz(s[1], .16)]), 0, s[1] - s[0], [], alt=.72, seed=int(a * 10) + q, tief=.02, zone=(25.42, y1, 9), laenge=.9, zier=False, streu=.12, hell=.10, fase=.012, fug=.005)
            wange(g, w, s[0], s[1], 25.42, y1, -.01, .14, .74)
        j = 0 if q < 0 else 2
        ws = G.wand(j)
        for c in (AV - .78, AV - 5.0, HV0 + .8):
            s = sn(ws, c)
            block(g, ws, max(0, s - .78), min(ws.L, s + .78), 25.42, y1, -.01, .15, .78, faces='flr')
        tafel(g, w, m + q * 15.62, 26.62, 2.62, 1.98, ('VOLLENDET', 'IM JAHRE', 'MDCCCXCVI') if q > 0 else ('BEGONNEN', 'IM JAHRE', 'MDCCCXC'))
    pr = [(.0, y1 - .52), (.06, y1 - .50), (.06, y1 - .36), (.0, y1 - .32), (.0, y1), (.10, y1 + .04), (.12, y1 + .10), (.18, y1 + .26), (.21, y1 + .30), (.38, y1 + .34), (.38, y1 + .52), (.42, y1 + .56), (.50, y1 + .70), (.50, y1 + .75), (.0, y1 + .86), (-.12, y1 + .87), (-.12, y1 + 1.24), (-.8, y1 + 1.27)]
    g.sweep('Stone', P, [(a + .12, b) for a, b in pr], closed=True, age=SCHWARZ - .06, ash=0)


def haube_(g):
    y0, y1 = 30.58, 37.08
    r0 = (-AU + .30, HV0 + .30, AU - .30, AV - .30)
    r1 = (-14.5, 27.35, 14.5, 31.85)
    g.sweep(BLECH, [(r0[0], r0[3]), (r0[2], r0[3]), (r0[2], r0[1]), (r0[0], r0[1])], [(-.25, y0 - .02), (.0, y0), (.03, y0 + .04), (.03, y0 + .14), (.0, y0 + .18)], closed=True, age=.5, ash=0)
    P = [(.0, 0), (.055, .02), (.105, .055), (.145, .11), (.165, .20), (.180, .32), (.205, .44), (.245, .56), (.31, .675), (.40, .775), (.52, .86), (.68, .93), (.84, .975), (1.0, 1.0)]
    haubendach(g, r0, r1, [(t, y0 + .16 + (y1 - y0 - .16) * h) for t, h in P])
    K = [(r1[0], r1[3]), (r1[2], r1[3]), (r1[2], r1[1]), (r1[0], r1[1])]
    g.sweep(BLECH, K, [(-.05, y1 - .06), (.12, y1), (.14, y1 + .10), (.30, y1 + .26), (.34, y1 + .32), (.34, y1 + .46), (-.10, y1 + .56), (-2.0, y1 + .60)], closed=True, age=.5, ash=0)
    flachdach(g, r1, y1 + .58)
    # Gitter mit Urnenpfosten auf der Plattform
    v = (r1[1] + r1[3]) / 2
    firstgitter(g, [(r1[0] + .3, r1[3] - .15), (r1[2] - .3, r1[3] - .15), (r1[2] - .3, r1[1] + .15), (r1[0] + .3, r1[1] + .15), (r1[0] + .3, r1[3] - .15)], y1 + .56, h=.72, step=.46)
    for x in (-12.7, 0, 12.7):
        g.lathe('Zink', (x, r1[3] - .15), [(.30, y1 + .5), (.30, y1 + .72), (.20, y1 + .80), (.17, y1 + .95), (.17, y1 + 1.35), (.24, y1 + 1.42), (.24, y1 + 1.50), (.12, y1 + 1.56), (.10, y1 + 1.64), (.24, y1 + 1.80), (.27, y1 + 1.98), (.18, y1 + 2.10),
                                          (.10, y1 + 2.16), (.13, y1 + 2.26), (.05, y1 + 2.40), (.03, y1 + 2.62), (0, y1 + 2.66)], 12, age=.55, ash=0)
    # Reihe kleiner Lüftungsluken an den Schmalseiten
    for q in (-1, 1):
        w = kopfwand(q, r0[1], r0[3], AU - .30 - .62)
        for i in range(6):
            s = w.L / 2 + (i - 2.5) * .98
            block(g, w, s - .34, s + .34, y0 + .85, y0 + 1.72, -.6, .16, .4, 'KupferBraun', faces='flrtb')
            if not lmlib.GROB:
                g.rect(w, s - .27, s + .27, y0 + .92, y0 + 1.65, .17, 'TuerDunkel', **N0)
                for k in range(4):
                    block(g, w, s - .27, s + .27, y0 + 1.0 + k * .17, y0 + 1.05 + k * .17, .17, .20, 0, 'KupferBraun')
            else:
                g.rect(w, s - .30, s + .30, y0 + .90, y0 + 1.68, .18, 'TuerDunkel', **N0)


# ---------------------------------------------------------------- Elbterrasse
TV, TB = 44.60, 2.55                                        # Flucht und halbe Breite der geraden Terrassenfront
TY, TU = 7.0, 1.6                                           # Podest, Unterkante im Boden
RX, RZ = 1.95, 4.0                                          # Halbachsen der gerundeten Ecken
TRB = 2.05                                                  # Breite der Treppen


def bogenlinie(q, d=0.0, n=17):
    """gerundete Ecke von der Front bis zum Podest, um d nach außen versetzt; Punkte von vorn nach hinten"""
    t = np.linspace(0, math.pi / 2, n)
    x, z = TB + RX * np.sin(t), TV - RZ + RZ * np.cos(t)
    nx, nz = np.sin(t) / RX, np.cos(t) / RZ
    l = np.hypot(nx, nz)
    return np.stack([q * (x + nx / l * d), z + nz / l * d], 1)


def terrasse(g):
    front = Wand([(-TB, TV), (TB, TV)])
    m = TB
    qa = dict(tief=.045, zier=False, streu=.12, hell=.05, fase=.024, fug=.007)
    zo = (TU, 6.55, 10)
    sch = (zo[1] - zo[0]) / 10
    o = Op(m, 2.0, 2.0, zo[0] + 5 * sch, 'arch', n=16)
    l = Bogenloch(o, zone=zo, seit=.55, hoch=1.9, n=9, hell=.8)
    quaderwand(g, front, 0, 2 * TB, [l], alt=.62, seed=5, laenge=1.0, zone=zo, rand=(0, 2 * TB), **qa)
    g.sweep('Stone', o.contour(), [(0, -.028), (0, -1.4)], w=front, plane='v', age=.7, ash=1)
    x = o.ss()
    g.between(front, x, np.full_like(x, 2.0), o.hi(x), -1.4, 'PutzCreme', age=.75, ash=0)
    p, z = front.xz(m, .10)
    g.fig('fm_loewenkopf', p, o.top - .02, z, front.yaw(m), 1.0)
    # gerundete Ecken und Wangen
    kr = [(.0, 6.50), (.14, 6.58), (.16, 6.66), (.16, 6.80), (.04, 6.92), (.0, 7.0)]
    for q in (-1, 1):
        B = [tuple(b) for b in bogenlinie(q)] + [(q * (TB + RX), PV + 1.6)]
        W = Wand(B if q > 0 else B[::-1], glatt=False)
        n = 7
        Lk = W.L
        for i in range(len(B) - 1):
            a, b = (B[i], B[i + 1]) if q > 0 else (B[i + 1], B[i])
            wi = Wand([a, b])
            g.rect(wi, 0, wi.L, TU, 6.55, 0, age=.66, ash=1)
        vorn = [(0 - TB, TV)] if q > 0 else []
        zug(g, B if q > 0 else B[::-1], kr, alt=.62)
        # Brüstung mit Steinringen
        C = B if q > 0 else B[::-1]
        wb = Wand([(a[0], a[1]) for a in C], glatt=True)
        brues(g, wb, 0, wb.L - 0 if q > 0 else wb.L, q)
        treppe(g, q)
        pfeilerbau(g, q)
    zug(g, [(-TB, TV), (TB, TV)], kr, alt=.60)
    brues(g, front, 0, 2 * TB, 0)
    # Podest
    R = [tuple(b) for b in bogenlinie(1)] + [(TB + RX, PV + 1.7), (8.55, PV + 1.7), (8.55, PV - .1)]
    ring = R + [(-x_, z_) for x_, z_ in R[::-1]]
    g.poly('Platten', [(x_, TY, z_) for x_, z_ in ring], n=(0, 1, 0), age=.45, ash=0)


def brues(g, w, s0, s1, q, y=TY, h=.98):
    """Brüstung: Sockel, Ringband, schwere Deckplatte; Postamente an den Enden"""
    a, b = -.34, -.02
    W2 = Wand([w.xz(s, a) for s in ([s0, s1] if len(w.p) == 2 else list(np.linspace(s0, s1, 12)))][::-1], glatt=len(w.p) > 2)
    mitten = None
    for v, d in ((w, b), (W2, 0.0)):
        L = v.L
        t0, t1 = (s0, s1) if v is w else (0, L)
        P = v.teil(t0, t1, d)
        zug(g, P, [(.02, y - .02), (.02, y + .14), (.0, y + .18)], alt=.66)
        zug(g, P, [(.0, y + h - .24), (.05, y + h - .20), (.08, y + h - .17), (.08, y + h - .02), (.06, y + h), (-.18, y + h + .01)], alt=.70)
        if mitten:                                           # Löcher der Rückseite hinter die der Vorderseite setzen
            fein = np.linspace(0, L, 400)
            X = np.array([v.xz(f, 0) for f in fein])
            mitten = sorted(float(fein[np.argmin(np.hypot(*(X - np.array(w.xz(m, a))).T))]) for m in mitten)
        mitten = ringband(g, v, t0, t1, y + .18, y + h - .24, d, .60, tief=.16, mitten=mitten)
    for s in (s0 + .24, s1 - .24):
        block(g, w, s - .26, s + .26, y - .02, y + h - .02, a - .04, b + .05, .62, faces='flr')


def treppe(g, q):
    """gekrümmte Freitreppe zwischen Terrasse und gestufter Außenwange"""
    I, A = bogenlinie(q, .02, 61), bogenlinie(q, TRB, 61)
    I, A = np.vstack([I, [[I[-1][0], PV + 1.6]]]), np.vstack([A, [[A[-1][0], PV + 1.6]]])
    M = (I + A) / 2
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(M, axis=0).T))])
    n, y0 = 30, 2.05
    st = (TY - y0) / n
    T = np.linspace(0, L[-1], n + 1)
    p = lambda K, t: np.array([np.interp(t, L, K[:, 0]), np.interp(t, L, K[:, 1])])
    kz = 1 if not lmlib.GROB else 3 if not lmlib.FLACH else 6
    for i in range(0, n, kz):
        y = y0 + st * (i + kz)
        a, b, c, d = p(I, T[i]), p(A, T[i]), p(A, T[min(n, i + kz)]), p(I, T[min(n, i + kz)])
        Q = [(v[0], v[1]) for v in (a, b, c, d)]
        nv = np.array([(a + b - c - d)[0], 0, (a + b - c - d)[1]])
        nv /= np.linalg.norm(nv)
        g.poly('Stone', [(Q[0][0], y - st * kz, Q[0][1]), (Q[1][0], y - st * kz, Q[1][1]), (Q[1][0], y, Q[1][1]), (Q[0][0], y, Q[0][1])], n=tuple(nv), age=.62, ash=0)
        g.poly('Stone', [(v[0], y, v[1]) for v in Q], n=(0, 1, 0), age=.5, ash=0)
    # Außenwange in fünf Stufen aus Quadern
    k = 5
    N = 6
    for j in range(k):
        t = np.linspace(L[-1] * j / k, L[-1] * (j + 1) / k, N)
        yo = y0 + (TY - y0) * (j + 1) / k + .42
        yo = min(yo, TY + .55)
        au = [tuple(p(bogen_aus(A, q, .55), s)) for s in t]
        ii = [tuple(p(A, s)) for s in t]
        for a, b in zip(range(N - 1), range(1, N)):
            u, v = (au[a], au[b]) if q > 0 else (au[b], au[a])
            w = Wand([u, v])
            g.rect(w, 0, w.L, TU, yo, 0, age=.64, ash=1)
            u, v = (ii[b], ii[a]) if q > 0 else (ii[a], ii[b])
            w = Wand([u, v])
            g.rect(w, 0, w.L, TU, yo, 0, age=.6, ash=1)
        R = au + ii[::-1]
        if lmlib.GROB:
            g.poly('Stone', [(x, yo, z) for x, z in R], n=(0, 1, 0), age=.72, ash=0)
        else:                                                # Deckplatte mit kleinem Überstand
            g.sweep('Stone', R if q > 0 else R[::-1], [(.0, yo - .15), (.05, yo - .135), (.05, yo - .02), (.03, yo)], closed=True, age=.70, ash=0)
            g.poly('Stone', [(x + nx_, yo, z + nz_) for (x, z), (nx_, nz_) in zip(R, rand_(R, .03))], n=(0, 1, 0), age=.72, ash=0)
        a, b = np.array(au[0]), np.array(ii[0])              # Stirn der Stufe zur Elbe
        nv = np.array(ii[0]) - np.array(ii[1])
        g.poly('Stone', [(a[0], TU, a[1]), (b[0], TU, b[1]), (b[0], yo, b[1]), (a[0], yo, a[1])], n=(nv[0], 0, nv[1]), age=.62, ash=0)


def rand_(R, d):
    """Versatz jedes Eckpunkts eines Rings um d nach außen (auf Gehrung, gleich welche Laufrichtung)"""
    P = np.array(R, float)
    e = np.roll(P, -1, 0) - P
    e /= np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]
    x, z = P.T
    um = np.sign((x * np.roll(z, -1) - np.roll(x, -1) * z).sum())
    n = np.stack([e[:, 1], -e[:, 0]], 1) * um
    m = n + np.roll(n, 1, 0)
    return m * d / np.maximum((m * n).sum(1), .3)[:, None]


def bogen_aus(A, q, d):
    """Linie um d weiter nach außen"""
    t = np.gradient(A, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    return A + np.stack([-t[:, 1], t[:, 0]], 1) * d * q


def pfeilerbau(g, q):
    """Anbauten neben den Treppen: Bossenpfeiler mit kleinem Durchgang unter dem Podest, oben Brüstung"""
    a, b = TB + RX + TRB - .05, 8.60
    v = PV + 1.75
    P = [(a, PV), (a, v), (b, v), (b, PV - .2)]
    if q < 0:
        P = [(-x, z) for x, z in P[::-1]]
    F = Front(P)
    zo = (TU, 6.55, 10)
    sch = (zo[1] - zo[0]) / 10
    for i in range(3):
        w = F.wand(i)
        L = []
        if i == 1:
            o = Op(w.L / 2, 1.15, 1.9, zo[0] + 5 * sch, 'arch', n=12)
            g.sweep('Stone', o.contour(), [(0, -.028), (0, -1.2)], w=w, plane='v', age=.75, ash=1)
            x = o.ss()
            g.between(w, x, np.full_like(x, 1.9), o.hi(x), -1.2, 'TuerDunkel', age=0, ash=0)
            L = [Bogenloch(o, zone=zo, seit=.40, hoch=1.5, n=7, hell=.9)]
        quaderwand(g, w, 0, w.L, L, alt=.66, seed=17 + i + 3 * q, laenge=.95, zone=zo, rand=(0, w.L), tief=.045, zier=False, streu=.12, hell=.04, fase=.024, fug=.007)
    zug(g, P, [(.0, 6.50), (.14, 6.58), (.16, 6.66), (.16, 6.80), (.04, 6.92), (.0, 7.0)], alt=.66)
    brues(g, F.wand(1), 0, F.wand(1).L, q)
    w = F.wand(2 if q > 0 else 0)
    brues(g, w, 0, w.L - .2 if q > 0 else w.L, q)


def masten(g):
    """drei Fahnenmasten vor der rechten Hälfte, ohne Fahnen"""
    for u in (5.2, 9.4, 13.6):
        g.lathe('Zink', (u, 47.4), [(.13, 2.0), (.13, 2.35), (.075, 2.40), (.070, 7.5), (.048, 13.4), (.08, 13.46), (.08, 13.54), (0, 13.60)], 10, age=.1, ash=0)


def bau():
    g = Geo()
    seitenachsen(g)
    portikus(g)
    giebel(g)
    attikageschoss(g)
    haube_(g)
    terrasse(g)
    masten(g)
    kollision(g)
    return g


def kollision(g):
    k = lambda *a: kasten_(g, *a)
    k(-MI, 23.7, MI, MV, -1.0, 30.6)
    k(-14.5, 27.3, 14.5, 31.9, 30.6, 37.6)
    k(-PF, LV, PF, PV, -1.0, 12.37)
    k(-PF, LV, PF, PV, KO, 26.0)
    for q in (-1, 1):
        a, b = sorted((q * EP, q * PF))
        k(a, LV, b, PV, 12.3, KO)
        a, b = sorted((q * (TB + RX + TRB), q * 8.6))
        k(a, PV, b, PV + 1.75, -1.0, 7.0)
        A = bogenlinie(q, TRB + .25, 9)
        for i, (p, r) in enumerate(zip(A[:-1], A[1:])):      # Wangen der Treppen
            w = Wand([tuple(p), tuple(r)])
            g.kol([w.xz(0, -.25), w.xz(w.L, -.25), w.xz(w.L, .25), w.xz(0, .25)], 0, 3.5 + 4.0 * (i + 1) / 8)
        rampe_(g, q)
        a, b = sorted((q * 9.0, q * PF))
        k(a, PV + .05, b, PV + .15, 12.3, 13.2)
    for x in SX:
        k(x - .5, SV_ - .5, x + .5, SV_ + .5, 12.3, KO)
    k(-EP, PV - .45, EP, PV - .15, 12.3, 13.2)
    R = [tuple(b) for b in bogenlinie(1, 0, 7)] + [(TB + RX, PV)]
    g.kol(R + [(-x, z) for x, z in R[::-1]], -1.0, TY)
    k(-TB, TV - .4, TB, TV, TY, TY + .98)


def rampe_(g, q):
    """begehbare Schräge auf den Treppenstufen, stückweise zwischen den Wangen"""
    I, A = bogenlinie(q, 0, 9), bogenlinie(q, TRB, 9)
    I, A = np.vstack([I, [[I[-1][0], PV + 1.6]]]), np.vstack([A, [[A[-1][0], PV + 1.6]]])
    M = (I + A) / 2
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(M, axis=0).T))])
    y = 2.05 + (TY - 2.05) * L / L[-1]
    for i in range(len(I) - 1):
        P = [(I[i], y[i]), (A[i], y[i]), (A[i + 1], y[i + 1]), (I[i + 1], y[i + 1])]
        Q = [(float(p[0]), float(h), float(p[1])) for p, h in P]
        g.col += [Q[0], Q[1], Q[2], Q[0], Q[2], Q[3]]


ANSICHTEN = {
    'elbe': ansicht((0, 1.8, 88), (0, 18, 36), 46, (190, 38)), 'schraeg': ansicht((22, 3.0, 66), (4, 16, 36), 62, (170, 38)), 'halle': ansicht((-9, 14, 48), (-5, 18.5, 35.5), 66, (190, 35)),
    'treppe': ansicht((13, 4.2, 56), (2, 5.5, 40), 58, (170, 40)), 'dach': ansicht((40, 42, 70), (4, 30, 32), 40, (160, 40)),
}
