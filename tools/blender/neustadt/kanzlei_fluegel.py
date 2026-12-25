"""Sächsische Staatskanzlei, Flügel: Elbflügel mit Steingauben, Nordflügel, Höfe mit Verbindungsgang und Aufzug."""
from kanzleilib import *

INFO = info("kanzlei_fluegel.glb", "Sächsische Staatskanzlei, Elb- und Nordflügel mit Höfen. Elbfront nach entzerrten Fotos, Nordflügel nach zwei Schrägfotos, Höfe nur nach dem Luftbild.")
FA, FE, VS, VH = 17.6, 58.3, 25.30, 12.85                   # Elbflügel: Anfang, Ende, Elbfront, Hofseite
AX = (19.7, 23.7, 27.9, 31.9, 35.9, 40.0, 44.0, 48.1, 52.05, 56.0)
BET = (27.9, 48.1)                                          # betonte Achsen mit Giebel, Kartusche und Steingaube
NA, NV, NH = 13.2, -12.2, -.60                              # Nordflügel: Anfang, Nordfront, Hofseite
NVA = -13.35                                                 # Anschlussbau vor dem Ostkopf: Flucht aus LoD2, Achse und Gliederung wie nebenan angenommen
NE_ = {1: 53.6, -1: 58.12}                                  # Ende am Kopfbau: der Westkopf steht weiter außen
NTR, NFI, NFV = 26.05, 29.95, -6.3


def dach_s(y):
    """Abstand der südlichen Dachfläche nach innen"""
    return -.55 + (y - TRF) * (VS - 19.0 + .55) / (FIF - TRF)


def achse(g, w, s, bet, alt):
    """Rahmenwerk einer Achse in den Obergeschossen"""
    a = og_fenster(g, w, s, 1.65, 12.85, 15.95, 'giebel' if bet else 'stein', alt=alt)
    b = og_fenster(g, w, s, 1.65, 18.30, 21.35, 'kart' if bet else '', alt=alt)
    if not lmlib.GROB:
        for q in (-1, 1):                                    # Ohren am oberen Fenster
            x = s + q * (.825 + .30)
            block(g, w, x - .08, x + .08, 20.9, 21.59, 0, .07, alt, faces='flrb')
        f = [(s - 1.36, 11.9), (s - 1.36, 22.02), (s + 1.36, 22.02), (s + 1.36, 11.9)]     # vertieftes Feld um beide Fenster
        g.sweep('Stone', f, [(.05, .0), (.05, .07), (.0, .07), (-.06, .05), (-.08, .0)], w=w, plane='v', age=alt + .08, ash=0)
    return [a, b]


def steingaube_(g, w, s, alt=.55):
    """Dachgaube mit Schweifgiebel, seitlichen Voluten und drei Steinkugeln"""
    y0 = 24.70
    o = Op(s, 1.02, 25.12, 26.02, 'seg', .24, n=6)
    P = schwung([(s - 2.08, 25.16), (s - 1.60, 25.22), (s - 1.24, 25.62), (s - 1.13, 26.16), (s - 1.13, 26.16), (s - 1.12, 26.62), (s - 1.12, 26.62), (s - .82, 26.64), (s - .42, 26.94), (s, 27.06),
                 (s + .42, 26.94), (s + .82, 26.64), (s + 1.12, 26.62), (s + 1.12, 26.62), (s + 1.13, 26.16), (s + 1.13, 26.16), (s + 1.24, 25.62), (s + 1.60, 25.22), (s + 2.08, 25.16)], 5)
    fenster2(g, w, o, d=.10, dep=.26, frame=FASG, raum=KELLER_, alt=alt, kp=.62, ob=1, un=(.33,))
    stirnwand(g, w, P, y0, o, d=.10, tief=.42, alt=alt, ash=0)
    kr = schwung([(s - 1.36, 26.60), (s - .95, 26.62), (s - .45, 26.93), (s, 27.06), (s + .45, 26.93), (s + .95, 26.62), (s + 1.36, 26.60)], 5)
    giebelgesims(g, w, kr, d=.10, tief=1.0, dick=.24, aus=.24, alt=alt + .1)
    schlussstein(g, w, s, 26.20, 26.98, .44, .30, d=.12, alt=alt + .05, d0=.10)
    for q in (-1, 1):
        kugel(g, w, s + q * 1.74, 25.18, d=-.08, r=.25, kreuz=False, sockel=.07, alt=.8)
        if not lmlib.GROB:                                   # Volute am Anlauf
            g.scheibe(w, s + q * 1.34, 25.36, [(.17, .10), (.17, .17), (.10, .20), (.05, .16), (0, .22)], 12, age=alt + .1, ash=0)
    kugel(g, w, s, 27.26, d=-.05, r=.27, kreuz=False, sockel=.16, alt=.8, smat=GRUEN)
    # Dach der Gaube läuft als kleiner Sattel in die Ziegelfläche
    yy, d1 = 26.98, -dach_s(26.98) - .3
    for q in (-1, 1):
        a = [w.map(np.array(x), np.array(y), np.array(d)) for x, y, d in ((s + q * 1.12, 26.55, -.3), (s + q * 1.12, 26.55, -dach_s(26.55)), (s, 27.1, -dach_s(27.1)), (s, 27.1, -.3))]
        g.dach(ROT, a, age=.4, ash=1)
        g.poly(GRUEN, [w.map(np.array(s + q * 1.10), np.array(y), np.array(d)) for y, d in ((24.7, -.3), (26.6, -.3), (26.6, -dach_s(26.6) - .1), (24.7, -.35))], n=(w.t[0][0] * q, 0, w.t[0][1] * q), age=.45, ash=0)


def elbflügel(g, q, alt):
    w = sued(q * FA, q * FE, VS)
    s = [sn(w, q * a) for a in AX]
    be = [sn(w, q * a) for a in BET]
    unterbau(g, w, 0, w.L, s, s, alt=alt, seed=11 + q)
    P = [w.xz(0, 0), w.xz(w.L, 0)]
    for pr in (SOCKEL, SBAND, GURT):
        zug(g, P, pr, alt=alt + (.16 if pr is SOCKEL else .12))
    ops = []
    for x in s:
        ops += achse(g, w, x, min(abs(x - b) for b in be) < .1, alt)
    feld(g, w, 0, w.L, GO, 23.4, ops, alt=alt)
    # Lisenen zwischen den Achsen, darüber waagerechtes Band
    x = sorted(s)
    for a, b in zip([0] + [v + 1.44 for v in x], [v - 1.44 for v in x] + [w.L]):
        if b - a > .15:
            lisene(g, w, a, b, GO, 22.10, d=.09, alt=alt)
            lisene(g, w, a + .10, b - .10, 12.0, 21.9, d=.05, d0=.09, alt=alt) if b - a > .8 else None
    zug(g, P, [(.0, 22.05), (.10, 22.10), (.10, 22.22), (.13, 22.25), (.13, 22.40), (0, 22.45)], alt=alt + .08)
    zug(g, P, KRANZ, 24.0, alt=alt + .14)
    zug(g, P, [(.745, 24.52), (.78, 24.56), (.78, 24.66), (.72, 24.70), (-.7, 24.80)], alt=.4, mat=GRUEN)
    for u in (21.8, 54.1):
        rohr_(g, w, sn(w, q * u), 23.6, stufen=((GU, .36), (6.2, .24)))
    # Dach
    a, b = sorted((q * (FA - 4.4), q * (FE + 4)))
    dachteil(g, [(a, TRF, VS + .55), (b, TRF, VS + .55), (b, FIF, 19.0), (a, FIF, 19.0)])
    dachteil(g, [(b, TRF, VH - .45), (a, TRF, VH - .45), (a, FIF, 19.0), (b, FIF, 19.0)])
    first(g, (a, FIF, 19.0), (b, FIF, 19.0), .15)
    a, b = sorted((q * (FA + .3), q * (FE - .3)))
    schneefang(g, (a, 25.0, VS + .15), (b, 25.0, VS + .15))
    for x in be:
        steingaube_(g, w, x)
    # Fahnenmasten auf dem Rasenstreifen
    for u in (25.8, 33.9, 42.0, 50.1):
        x, z = q * u, VS + 4.6
        g.tube('EisenHell', [(x, 1.6, z), (x, 11.6, z)], .055, 8, age=.2, ash=0)
        if not lmlib.GROB:
            g.lathe('EisenHell', (x, z), [(.16, 1.6), (.16, 2.05), (.07, 2.12)], 10, age=.3, ash=0)
            g.lathe('Messing', (x, z), [(.0, 11.58), (.09, 11.66), (.09, 11.72), (0, 11.80)], 8, **N0)
    hofwand(g, nord(q * FA, q * FE, VH), [2.6 + 4.0 * i for i in range(10)], alt=.40, y1=24.4)


def hofwand(g, w, s, alt, y1, hell=20.4, bogen=False):
    """Hofseite: gelblicher Putz, Fensterreihen; am Nordflügel oben das zurückgesetzte weiße Dachgeschoss"""
    K = dict(age=alt, ash=0)
    ops = []
    s = [x for x in s if .9 < x < w.L - .9]
    for x in s:
        for ya, yb in ((3.3, 5.0), (7.4, 10.0), (12.0, 14.6)):
            ops.append(fenster2(g, w, Op(x, 1.45, ya, yb), dep=.24, frame=FASG, alt=.35))
        if bogen:
            ops.append(fenster2(g, w, Op(x, 2.55, 16.0, 17.35, 'seg', .92, n=8), dep=.26, frame=FAS2, alt=.32, kp=.52, sp=6, ob=2, un=(.27,), raum=1))
        else:
            ops.append(fenster2(g, w, Op(x, 1.45, 17.0, 19.6), dep=.24, frame=FASG, alt=.35))
            ops.append(fenster2(g, w, Op(x, 1.30, 21.4, 23.3), dep=.24, frame=FASG, alt=.35))
    top = 19.6 if bogen else y1
    lochwand(g, w, 0, w.L, FUSS, top, ops, mat='PutzCreme', **K)
    P = [w.xz(0, 0), w.xz(w.L, 0)]
    for y in (6.2, 11.2) + ((15.3,) if bogen else (16.1,)):
        zug(g, P, [(0, y - .12), (.10, y - .08), (.13, y + .04), (0, y + .10)], alt=.35)
    if bogen:
        zug(g, P, [(0, 19.2), (.10, 19.26), (.22, 19.46), (.24, 19.6), (-.75, 19.62)], alt=.35)
        a, b = w.xz(0, .30), w.xz(w.L, .30)
        c, d = w.xz(w.L, -.70), w.xz(0, -.70)
        dachteil(g, [(a[0], 19.6, a[1]), (b[0], 19.6, b[1]), (c[0], 20.4, c[1]), (d[0], 20.4, d[1])])
        o2 = [fenster2(g, w, Op(x, 1.0, 21.75, 23.35), d=-.70, dep=.18, alt=.2, kp=.66, ob=2, un=(), raum=AMT) for x in s]
        lochwand(g, w, 0, w.L, 19.6, y1, o2, d=-.70, mat='PutzWeiss', age=.18, ash=0)
        for x in s:
            block(g, w, x - .62, x + .62, 21.62, 21.75, -.70, -.58, .3, faces='flrtb')
    else:
        zug(g, P, [(0, y1 - .5), (.08, y1 - .46), (.30, y1 - .12), (.32, y1), (-.1, y1 + .02)], alt=.4)
        zug(g, P, [(.33, y1), (.47, y1 + .14), (.47, y1 + .24), (-.3, y1 + .30)], alt=.5, mat='Zink')


def nordflügel(g, q, alt):
    e = NE_[q]
    w = nord(q * NA, q * e, NV)
    s = [sn(w, q * a) for a in ((15.4, 19.7, 23.7, 27.9, 31.9, 35.9, 40.0, 44.0, 48.1, 52.0) if q > 0 else (15.4, 19.7, 23.7, 27.9, 31.9, 35.9, 40.0, 44.0, 48.1, 52.05, 56.0))]
    W, P = [(w, s)], [w.xz(0, 0), w.xz(w.L, 0)]
    if q > 0:
        v = nord(e, 58.12, NVA)
        W.append((v, [sn(v, 55.87)]))
        P = [v.xz(0, 0), v.xz(v.L, 0)] + P
        g.rect(Wand([(e, NVA), (e, NV)]), 0, NV - NVA, FUSS, 25.4, 0, age=alt, ash=1)
    for pr in (SOCKEL, SBAND, GURT):
        zug(g, P, pr, alt=alt + (.16 if pr is SOCKEL else .12))
    zug(g, P, [(0, 22.4), (.10, 22.44), (.10, 22.6), (.0, 22.66), (0, 22.95), (.10, 23.0), (.30, 23.12), (.34, 23.2), (.34, 23.34), (.40, 23.46), (-.05, 23.56)], alt=alt + .14)
    zug(g, P, [(0, 25.36), (.06, 25.42), (.12, 25.55), (.38, 25.66), (.42, 25.72), (.42, 25.92), (-.1, 25.96)], alt=alt + .14)
    zug(g, P, [(.42, 25.92), (.52, 26.0), (.54, 26.12), (-.5, 26.2)], alt=.45, mat=GRUEN)
    for k, (v, x) in enumerate(W):
        unterbau(g, v, 0, v.L, x, x, alt=alt, seed=31 + q + 9 * k)
        ops = []
        for c in x:
            ops.append(og_fenster(g, v, c, 1.65, 13.0, 16.1, 'stein', alt=alt))
            ops.append(og_fenster(g, v, c, 1.65, 18.45, 21.5, '', alt=alt))
        feld(g, v, 0, v.L, GO, 23.55, ops, alt=alt)
        x = sorted(x)
        for a, b in zip([0] + [c + 1.44 for c in x], [c - 1.44 for c in x] + [v.L]):
            if b - a > .15:
                lisene(g, v, a, b, GO, 22.4, d=.09, alt=alt)
        # niedriges Dachgeschoss: je Achse drei schmale Fenster zwischen Pfeilern
        o3 = [fenster2(g, v, Op(c + i * .84, .62, 23.85, 25.15), dep=.24, alt=alt, kp=.99, sp=2, ob=1, un=(.5,)) for c in x for i in (-1, 0, 1)]
        g.panel(v, 0, v.L, 23.55, 25.40, o3, age=alt, ash=1)
    for u in (17.6, 38.0, e - 2.2):
        rohr_(g, w, sn(w, q * u), 25.2, stufen=((23.3, .46), (GU, .36), (6.2, .24)))
    a, b = sorted((q * 9.0, q * (e + 5)))
    dachteil(g, [(b, NTR, NV - .40), (a, NTR, NV - .40), (a, NFI, NFV), (b, NFI, NFV)])
    if q > 0:
        dachteil(g, [(b, NTR, NVA - .40), (e - .1, NTR, NVA - .40), (e - .1, NFI, NFV), (b, NFI, NFV)])
        g.poly(ROT, [(e - .1, NTR, NVA - .40), (e - .1, NTR, NV - .40), (e - .1, NFI, NFV)], n=(-1, 0, 0), age=.36, ash=1)
    dachteil(g, [(a, 27.55, NH - 2.3), (b, 27.55, NH - 2.3), (b, NFI, NFV), (a, NFI, NFV)])
    first(g, (a, NFI, NFV), (b, NFI, NFV), .15)
    # flacher Blechstreifen über dem weißen Dachgeschoss
    a, b = sorted((q * NA, q * 58.15))                       # die Hofwand reicht bis an den Kopfbau, die Nordfront endet früher
    dachteil(g, [(a, 24.95, NH - .70 + .35), (b, 24.95, NH - .35), (b, 27.60, NH - 2.45), (a, 27.60, NH - 2.45)], .55, 'Schiefer')
    flaeche(g, 'PutzWeiss', [(a, 24.95, NH - .75), (b, 24.95, NH - .75), (b, 24.95, NH - .35), (a, 24.95, NH - .35)], unten=True, age=.3, ash=0)    # Traufuntersicht
    a, b = sorted((q * NA, q * e))
    schneefang(g, (b, 26.35, NV - .02), (a, 26.35, NV - .02))
    h = sued(q * NA, q * 58.15, NH)
    hofwand(g, h, [sn(h, q * (NA + 9.4 + 4.55 * i)) for i in range(8)], .30, 24.95, bogen=True)


def hofbau(g, q):
    """Verbindungsbau am Mittelbau, halbrunder Vorbau und gläserner Aufzug mit Brücke"""
    K = dict(age=.32, ash=0)
    w = kopfwand(q, NH, VH, 20.4)
    ops = []
    for x in (2.6, 6.7, 10.8):
        for ya, yb in ((3.3, 5.0), (7.4, 10.0), (12.0, 14.6)):
            ops.append(fenster2(g, w, Op(x, 1.45, ya, yb), dep=.24, frame=FASG, alt=.35))
    lochwand(g, w, 0, w.L, FUSS, 16.4, ops, mat='PutzCreme', **K)
    P = [w.xz(0, 0), w.xz(w.L, 0)]
    zug(g, P, [(0, 16.0), (.10, 16.05), (.28, 16.3), (.30, 16.45), (-3.2, 17.0)], alt=.5, mat='BlechDunkel')
    # Giebelwand des Querdachs: zwei hohe Bogenfenster unter flachem Bogen
    w2 = kopfwand(q, 1.3, 12.0, 17.45)
    m = w2.L / 2
    o = [fenster2(g, w2, Op(m + i * 1.55, 2.0, 18.4, 22.4, 'seg', .8, n=8), dep=.24, frame=FAS2, alt=.32, sp=4, ob=2, un=(.2, .4)) for i in (-1, 1)]
    B = schwung([(0, 23.7), (m * .28, 25.7), (m * .62, 27.6), (m, 28.35), (m * 1.38, 27.6), (m * 1.72, 25.7), (w2.L, 23.7)], 5)
    lochwand(g, w2, 0, w2.L, 16.4, 23.72, o, mat='PutzCreme', **K)
    stirnwand(g, w2, B, 23.7, None, tief=.3, alt=.32, mat='PutzCreme', ash=0, hinten=False)
    giebelgesims(g, w2, B, tief=.3, dick=.18, aus=.30, blech=None)
    # Rundbau zwischen den Flügeln, Bleidach
    c = (q * 23.6, 6.2)
    bg = [(c[0] + q * 5.6 * math.sin(t), c[1] - 6.35 * math.cos(t)) for t in np.linspace(0, math.pi, 25)]
    wr = Wand(bg if q < 0 else bg[::-1], glatt=True)
    ops = [fenster2(g, wr, Op(wr.L * (i + .5) / 6, 1.9, 13.6, 16.6, 'seg', .55, n=6), dep=.24, frame=FAS2, alt=.32, sp=4, ob=2, un=(.3,), raum=1) for i in range(6)]
    ops += [fenster2(g, wr, Op(wr.L * (i + .5) / 6, 1.45, 7.6, 10.0), dep=.24, frame=FASG, alt=.32) for i in range(6)]
    lochwand(g, wr, 0, wr.L, FUSS, 18.6, ops, mat='PutzCreme', **K)
    pr = [(0, 18.2), (.10, 18.25), (.34, 18.5), (.36, 18.66), (-1.6, 19.2), (-3.6, 19.52), (-5.2, 19.6)]
    g.sweep('BlechDunkel', wr.teil(0, wr.L), pr, age=.6, ash=0)
    # verglaster Gang vom Nord- zum Elbflügel, daneben der Aufzugsturm
    def glaskasten(u0, u1, v0, v1, y0, y1, felder):
        x = sorted((q * u0, q * u1))
        v = Wand([(x[0], (v0 + v1) / 2), (x[1], (v0 + v1) / 2)])
        a, b = (x[1] - x[0]) / 2, (v1 - v0) / 2
        pfahl(g, v, a, 0, a - .04, b - .04, y0, y1 - .1, 0, 'GlasHaus', unten=True)
        for y in np.linspace(y0, y1 - .12, 4):
            pfahl(g, v, a, 0, a, b, y, y + .12, .4, 'BlechDunkel', unten=True)
        for i in range(felder + 1):
            pfahl(g, v, a, -b + .05 + (2 * b - .1) * i / felder, a + .02, .05, y0, y1 + .02, .4, 'BlechDunkel')
        pfahl(g, v, a, 0, .05, b, y1 - .1, y1 + .04, .4, 'BlechDunkel')
    glaskasten(17.5, 20.4, NH, VH, 19.6, 24.9, 7)
    glaskasten(20.9, 23.6, 3.6, 6.4, 18.8, 24.6, 2)
    x, z = q * 24.6, .1
    g.lathe('Zink', (x, z), [(.32, 18.0), (.32, 25.5), (.36, 25.54), (.36, 25.62), (0, 25.66)], 10, age=.5, ash=0)


def bau():
    g = Geo()
    for q in (1, -1):
        elbflügel(g, q, ALT)
        nordflügel(g, q, ALT + .04)
        hofbau(g, q)
        kollision(g, q)
    return g


def kollision(g, q):
    def k(a, b, c, d, y):
        x = sorted((q * a, q * b))
        kasten_(g, x[0], c, x[1], d, -1.0, y)
    k(FA, FE, VH, VS, TRF)
    k(FA, FE, 16.2, 22.0, 27.0)
    k(NA, NE_[q], NV, NH, 25.2)
    if q > 0:
        k(NE_[q] - .1, 58.12, NVA, NV + .1, 25.2)
    k(NA, NE_[q], -9.4, -3.2, 28.3)
    k(12, 20.4, NH, VH, 24.9)
    k(20.4, 28.6, 0.4, 12.0, 19.2)


ANSICHTEN = {
    'elbe': ansicht((38, 1.7, 62), (38, 14, 25), 58, (170, 38)), 'nah': ansicht((26, 1.7, 33), (29.5, 9, 25.3), 74, (170, 38)), 'gaube': ansicht((31, 24, 37), (28.2, 25.4, 25), 32, (150, 35)),
    'nord': ansicht((36, 1.7, -44), (36, 13, -12), 60, (300, 25)), 'hof': ansicht((40, 34, 9), (22, 14, 2), 66, (160, 50)),
}
