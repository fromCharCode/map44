"""Japanisches Palais, Gartenflügel zur Elbe: südlicher und westlicher Eckpavillon, Rücklagen, Mittelrisalit mit gekuppelten Säulen und Kronenattika,
Kuppel, Freitreppe, Hofwand mit Hermen und Hoftreppe."""
from palaislib import *
from palais_platz import hof_og, hofgesims

INFO = info("palais_garten.glb", "Japanisches Palais, Gartenflügel mit Mittelrisalit, Kuppel und Hofwand. Säulenstellung und Attika aus zwei Fotos.")
AL, AW = .48, .52                                             # Gartenseite: stark nachgedunkelt
AS = .44
AX_P = (34.03, 30.60, 27.17)
AX_R = (22.90, 19.20, 15.45, 11.66)
PSI = 24.05                                                   # Innenkante der Pavillons an der Gartenseite
RX, RZ = 9.30, 30.45                                          # Mittelrisalit
S1, S2, SR, SD = 2.86, 4.38, .38, .74                         # Säulenachsen, Radius, Abstand vor der Wand
KM, KX, KZ = 21.55, 8.85, 8.05                                # Kuppel: Mitte und halbe Maße
AT = (18.10, 20.42)                                           # Attika
HOF = .36


def pavillon(g, sg):
    P = [(RA, PSH), (PA, PSH), (PA, PSV), (PSI, PSV), (PSI, RS)]
    P = [(x, z) for x, z in P[::-1]] if sg > 0 else [(-x, z) for x, z in P]
    R = ring(P, (1, 2, 3))
    for a, b in ((0, 6), (6, 11), (11, 17)):
        eckwand(g, R[a:b], AL)
    gurt(g, R, AL)
    gebaelk(g, R, AL)
    w1, w2 = Wand([P[1], P[2]]), Wand([P[2], P[3]])
    front, seite = (w1, w2) if sg > 0 else (w2, w1)
    for w, al, vorn in ((front, AW, True), (seite, AS, False)):
        if vorn:
            ax = sorted([(a - PSI) if sg > 0 else (PA - a) for a in AX_P])
        else:
            ax = [w.L / 2 + q * 3.73 for q in (-1, 0, 1)]
        sockelzone(g, w, .30, w.L - .30, ax, al)
        erdgeschoss(g, w, .30, w.L - .30, ax, al)
        og_pavillon(g, w, .30, w.L - .30, ax, al)
    a0, a1 = (PSI, PA) if sg > 0 else (-PA, -PSI)
    eckdach(g, a0, PSH, a1, PSV)
    T = Wand([(a0 - .7, PSV + .7), (a1 + .7, PSV + .7)])
    U = Wand([(PA + .7, PSV), (PA + .7, PSH)]) if sg > 0 else Wand([(-PA - .7, PSH), (-PA - .7, PSV)])
    for v in (T, U):
        for q in (-1.55, 1.55):
            schleppgaube(g, v, v.L / 2 + q, 19.15, 19.95, .98, 1.45, 1.1)


def ruecklage(g, sg):
    w = Wand([(RX, RS), (PSI, RS)]) if sg > 0 else Wand([(-PSI, RS), (-RX, RS)])
    ax = sorted([a - RX if sg > 0 else PSI - a for a in AX_R])
    sockelzone(g, w, 0, w.L, ax, AL, br=1.66)
    erdgeschoss(g, w, 0, w.L, ax, AL, 'seg', 1.66, 5.18, 2.20)
    og_ruecklage(g, w, 0, w.L, ax, AL, 'misch', 1.66, y1=(11.45, 15.0), y0=(7.75, 13.55), haube_=True, brust=True)
    P = [w.xz(0), w.xz(w.L)]
    gurt(g, P, AL)
    gebaelk(g, P, AL)
    fallrohr(g, w, .2 if sg > 0 else w.L - .2, y0=-.6)
    T = Wand([w.xz(0, .85), w.xz(w.L, .85)])
    for x in (.28, .72):
        schleppgaube(g, T, T.L * x, 18.80, 19.55, 1.0, 2.7, 3.2, steig=.15)


def saeule(g, w, s, d, y0, y1, alt, voll=True):
    """Säule der Hauptordnung mit Kompositkapitell, vor der Wand; hinter ihr ein flacher Pilaster"""
    g.column((s, d), SR, y0, y1, w=w, hb=.34, hc=.98, segs=24, trommel=1.6, age=alt, ash=1.0, kap=alt + .25)
    g.box(w, s - SR * 1.32, s + SR * 1.32, y0 - .10, y0 + .02, d - SR * 1.32, d + SR * 1.32, age=alt + .1, ash=0)


def risalit(g):
    al = .42
    w = Wand([(-RX, RZ), (RX, RZ)])
    c = RX
    fen_ = (-6.62, 0.0, 6.62)
    # Seitenflächen des Risalits
    for P in ([(-RX, RS), (-RX, RZ)], [(RX, RZ), (RX, RS)]):
        g.sweep('Stone', P, [(.12, FUSS), (.12, SK), (.0, SO), (0, AR)], age=al, ash=1)
    # Erdgeschoss: schwere Pfeilervorlagen unter den Säulen
    pf = [(c - 3.62, 2.62, 1.18), (c + 3.62, 2.62, 1.18), (c - 8.72, 1.16, .34), (c + 8.72, 1.16, .34)]
    ops = [bogenfenster(g, w, c + fen_[0], 1.80, 2.20, 4.62, frame=FAE, alt=al), bogenfenster(g, w, c + fen_[2], 1.80, 2.20, 4.62, frame=FAE, alt=al)]
    tuer_ = bogenfenster(g, w, c, 1.96, .86, 4.36, frame=[(.30, 0), (.30, .10), (.22, .14), (.16, .09), (.04, .08), (0, .05)], alt=al, tuer=True)
    for a, b in ((0, c - .98 - .30), (c + .98 + .30, w.L)):
        g.panel(w, a, b, FUSS, SO, [], d=.10, age=al + .2, ash=1)
        g.sweep('Stone', [(a, 0), (b, 0)], [(.10, SO - .1), (.13, SO - .06), (.13, SO), (-.02, SO + .05)], w=w, age=al + .15, ash=0)
        g.panel(w, a, b, SO, GV, [o for o in ops if a < o.c < b], age=al, ash=1)
    g.panel(w, c - 1.28, c + 1.28, FUSS, GV, [tuer_], age=al, ash=1)
    for s, br, v in pf:
        P = [(s - br / 2, 0), (s - br / 2, v), (s + br / 2, v), (s + br / 2, 0)]
        g.sweep('Stone', P, [(.14, FUSS), (.14, SK), (.08, SK + .06), (.08, SO - .06), (0, SO)], w=w, age=al + .2, ash=1)
        g.sweep('Stone', P, nutprofil(SO, GV), w=w, smooth=False, age=al + .02, ash=1)
        # Postamente der Säulen
        g.sweep('Stone', P, [(.02, GU), (.10, GU + .02), (.10, GU + .14), (.02, GU + .20), (0, GU + .22), (0, 7.62), (.05, 7.66), (.10, 7.74), (.10, 7.84), (-.05, 7.88)], w=w, age=al + .18, ash=0)
        g.box(w, s - br / 2 + .03, s + br / 2 - .03, 7.85, 7.87, 0, v - .03, faces='t', age=al + .3, ash=0)
    K = [(-RX, RS)] + kropf(w, pf) + [(RX, RS)]
    gurt(g, K, al)
    g.box(w, 0, w.L, GU - .03, GU, 0, .20, faces='t', age=al + .2, ash=0)
    # Obergeschoss
    ops = []
    for q in fen_:
        o = bogenfenster(g, w, c + q, 2.36, 7.92, 11.98, frame=[(.36, 0), (.36, .10), (.30, .14), (.22, .09), (.05, .09), (0, .05)], rows=5, alt=al)
        ops.append(o)
        # Kämpfergesims beiderseits des Bogens
        for a, b in ((o.a - 1.0 if q else o.a - .72, o.a), (o.b, o.b + 1.0 if q else o.b + .72)):
            g.sweep('Stone', [(a, 0), (a, .06), (b, .06), (b, 0)], [(0, 11.72), (.05, 11.75), (.05, 11.86), (.10, 11.92), (.10, 12.00), (-.04, 12.02)], w=w, age=al + .1, ash=0)
        # Brüstung im Fenster: kurze Docken zwischen den Postamenten
        a, b = (o.a - .28, o.b + .28) if q else (c - 2.28, c + 2.28)
        d = .16 if q else .62
        g.balustrade(w, a, b, GU + .12, h=1.0, dep=.26, d=d, step=.30, r=.085, age=al + .18)
        g.box(w, a, b, GU - .08, GU + .13, d - .13, d + .11, faces='f', age=al + .24, ash=0)      # Sockel bis auf das Gurtgesims
    g.panel(w, 0, w.L, GU, AR, ops, age=al, ash=1)
    # Balkonplatte der Mitte mit Maskenkonsole über der Tür
    g.sweep('Stone', [(c - 2.30, 0), (c - 2.30, .78), (c + 2.30, .78), (c + 2.30, 0)], [(-.7, 6.52), (-.12, 6.52), (-.08, 6.60), (0, 6.66), (.02, 6.80), (-.03, 6.88)], w=w, smooth=False, age=al + .2, ash=0)
    g.box(w, c - 2.3, c + 2.3, 6.87, 6.89, 0, .76, faces='t', age=al + .25, ash=0)
    x, z = w.xz(c, .08)
    g.fig('jp_tuermaske', x, 5.42, z, w.yaw(c), 1.0)
    for q in (-1, 1):                                              # Tafeln und Gesimsstücke über den Seitenfenstern
        s = c + q * 6.62
        g.box(w, s - 1.02, s + 1.02, 13.98, 14.52, 0, .035, faces='flrtb', age=al, ash=0)
        g.sweep('Stone', [(s - 1.30, 0), (s - 1.30, .05), (s + 1.30, .05), (s + 1.30, 0)], [(0, 14.72), (.05, 14.75), (.05, 14.86), (.10, 14.92), (.10, 15.02), (-.04, 15.04)], w=w, age=al + .1, ash=0)
    g.sweep('Stone', [(c - 1.55, 0), (c - 1.55, .05), (c + 1.55, .05), (c + 1.55, 0)], [(0, 14.92), (.05, 14.95), (.05, 15.06), (.10, 15.12), (.10, 15.22), (-.04, 15.24)], w=w, age=al + .1, ash=0)
    x, z = w.xz(c, .02)
    g.fig('jp_medaillon', x, 13.06, z, w.yaw(c), 1.0)
    # Ordnung
    for q in (-1, 1):
        for a in (S1, S2):
            saeule(g, w, c + q * a, SD, 7.88, 15.52, al)
            g.pilaster(w, c + q * a, .66, .10, 7.88, 15.52, hb=.34, hc=.98, full=False, age=al, ash=1)
        g.pilaster(w, c + q * 8.72, .80, .22, 7.88, 15.52, hb=.36, hc=.98, age=al, ash=1)
    # Gebälk mit Verkröpfung über den Säulenpaaren
    G = kropf(w, [(c - 3.62, 2.36, 1.10), (c + 3.62, 2.36, 1.10), (c - 8.72, .98, .24), (c + 8.72, .98, .24)])
    G = [(-RX, RS)] + G + [(RX, RS)]
    gebaelk(g, G, al, rinne=False, aus=.70)
    for q in (-1, 1):                                              # Untersicht des vorgekröpften Architravs
        g.box(w, c + q * 3.62 - 1.18, c + q * 3.62 + 1.18, AR, AR + .02, 0, 1.10, faces='b', age=al, ash=0)
    # Abdeckung des Gesimses in Kupfer, zur Attika ansteigend
    g.sweep(KU, [(-RX, RS - 1.0)] + G[1:-1] + [(RX, RS - 1.0)], [(.70, HG + .97), (.74, HG + .99), (.74, HG + 1.05), (.05, HG + 1.34), (-.10, HG + 1.36), (-1.0, HG + 1.38)], age=.42, ash=0)


def attika(g):
    """Attika rings um die Kuppel; zum Garten mit Trophäen und bekrönter Wappenkartusche"""
    al, u, o = .86, AT[0], AT[1]
    zv, zh, x = 30.05, HS + .15, 9.18
    F = Wand([(-x, zv), (x, zv)])
    c = x
    vor = [(c - 8.55, 1.26, .16), (c + 8.55, 1.26, .16), (c - 3.62, 2.10, .34), (c + 3.62, 2.10, .34)]
    K = [(-x, zh)] + kropf(F, vor) + [(x, zh)]
    prof = [(.12, u - .3), (.12, u + .28), (.04, u + .34), (0, u + .36), (0, o - .52), (.05, o - .48), (.08, o - .38), (.22, o - .32), (.24, o - .20), (.28, o - .10), (.28, o - .04), (-.40, o)]
    g.sweep('Stone', K, prof, age=al, ash=1)
    # Die Hofseite schließt niedriger ab als die Gartenseite
    H, oh = Wand([(x, zh), (-x, zh)]), 20.08
    ph = [(a, b if b < u + 1 else b - o + oh) for a, b in prof]
    g.sweep('Stone', kropf(H, [(1.0, 1.24, .07), (3.18, 1.24, .07), (2 * x - 3.18, 1.24, .07), (2 * x - 1.0, 1.24, .07)]), ph, age=.62, ash=1)
    for q in (-1, 1):                                                       # Stirn des höheren Seitenstücks
        g.box(H, x + q * x - (.40 if q > 0 else 0), x + q * x + (0 if q > 0 else .40), oh - .1, o - .02, -.40, .0, faces='flr', age=.7, ash=1)
    for i, s in enumerate((1.0, 3.18, 2 * x - 3.18, 2 * x - 1.0)):          # Trophäentafeln der Hofseite
        xx, zz = H.xz(s, .07)
        g.fig('jp_tafel_b' if i in (1, 2) else 'jp_tafel', xx, u + .42, zz, H.yaw(s), .92)
    for a, b in ((1.74, 2.44), (4.05, 7.1), (7.5, 2 * x - 7.5), (2 * x - 7.1, 2 * x - 4.05), (2 * x - 2.44, 2 * x - 1.74)):
        q = [(a, u + .50), (a, oh - .62), (b, oh - .62), (b, u + .50)]
        g.sweep('Stone', q, [(0, 0), (0, .05), (-.06, .05), (-.10, 0)], w=H, plane='v', closed=True, age=.66, ash=0)
    # Garten: Mittelfeld, seitliche Blendarkaden
    q = [(c - 2.42, u + .50), (c - 2.42, o - .62), (c + 2.42, o - .62), (c + 2.42, u + .50)]
    g.sweep('Stone', q, [(0, 0), (0, .06), (-.08, .06), (-.13, .0)], w=F, plane='v', closed=True, age=al, ash=0)
    g.rect(F, c - 2.29, c + 2.29, u + .63, o - .75, .015, age=.55, ash=1)
    for v in (-1, 1):
        for i in range(6):
            s = c + v * (5.10 + i * .50)
            p = Op(s, .30, u + .62, o - .86, 'arch')
            r = Op(s, .30, u + .50, o - .74, 'arch')
            g.sweep('Stone', p.contour() + [p.contour()[0]], [(.05, 0), (.05, .05), (0, .05), (-.02, 0)], w=F, plane='v', age=al, ash=0) if not lmlib.GROB else None
        xx, zz = F.xz(c + v * 3.62, .34)
        g.fig('jp_trophaee_l' if v < 0 else 'jp_trophaee_r', xx, u + .38, zz, F.yaw(c), 1.0, mat='Patina')
    # Podest und Kartusche
    g.sweep('Stone', [(c - 2.60, -.30), (c - 2.60, .10), (c + 2.60, .10), (c + 2.60, -.30)], [(0, o - .02), (0, o + .18), (.05, o + .22), (-.2, o + .26)], w=F, age=al, ash=0)
    xx, zz = F.xz(c, -.02)
    g.fig('jp_krone', xx, o + .22, zz, F.yaw(c), 1.0, mat='Patina')
    # Rinne zwischen Attika und Kuppelfuß
    g.poly(KU, [(-x, o - .35, zv), (x, o - .35, zv), (x, o - .35, zh), (-x, o - .35, zh)], n=(0, 1, 0), age=.7, ash=0)


def kuppel_(g):
    y = 20.90                                                         # Fuß der Kupferfelder, darunter ein niedriger Tambour
    g.poly(KU, [(x, y - .01, z) for x, z in rechteck(-KX, KM - KZ, KX, KM + KZ)], n=(0, 1, 0), age=.6, ash=0)    # Zwickel unter den Eckbändern
    kuppel(g, KX, KM, KZ, y, 26.05, mat=KU)
    g.sweep(KU, rechteck(-KX, KM - KZ, KX, KM + KZ), [(.0, 19.6), (.0, y - .06), (.05, y - .05), (.05, y + .01), (.0, y + .03)], closed=True, age=.62, ash=0)
    kuppelaufsatz(g, 2.95, KM, 2.95 + KZ - KX, 26.02)
    T = Wand([(KX, KM - KZ), (-KX, KM - KZ)])                         # zwei Luken auf der Hofseite
    for a in (-3.38, 3.38):
        schleppgaube(g, T, KX + a, 21.14, 21.90, 1.0, -.06, .9, alt=.5, steig=.12)


def hof_risalit(g, w, c, al):
    """Mittelfeld der Gartenseite im Hof: Lisenen zwischen vertieften Feldern. Über dem linken und dem mittleren Fenster stehen noch die rohen Bossen
    des Wiederaufbaus, nur das rechte Feld trägt das fertige Vogelrelief"""
    t, o, u = .10, 15.49, 7.05
    felder = ((c - 6.04, c - 2.91, 4.45, 1.82, 11.06), (c - 1.76, c + 1.70, 0, 2.18, 10.95), (c + 2.85, c + 6.01, -4.45, 1.82, 11.10))
    schmal = ((c - 7.93, c - 7.15), (c + 7.13, c + 7.90))
    k = [c - 9.35] + sorted(x for f in felder + schmal for x in f[:2]) + [c + 9.35]
    for a, b in zip(k[::2], k[1::2]):                                       # Lisenen
        g.box(w, a, b, GU, o, -t, 0, faces='flr', age=al, ash=1)
    g.box(w, c - 9.35, c + 9.35, o, AR + .2, -t, 0, faces='fb', age=al + .04, ash=1)
    g.panel(w, c - 9.35, c + 9.35, GV, GU, [], age=al, ash=1)
    for a, b in schmal:
        g.rect(w, a, b, GU, o, -t, age=al - .05, ash=1)
        g.sweep('Stone', [(a, GU), (a, o), (b, o), (b, GU)], [(0, 0), (-.04, 0), (-.06, -.03)], w=w, plane='v', base=-t + .03, age=al, ash=0)
    for i, (a, b, ax, br, yk) in enumerate(felder):
        s = c - ax
        T = bogenfenster(g, w, s, br, u, yk, d=-t, frame=[(.36, 0), (.36, .05), (.30, .07), (.27, .035), (.10, .035), (.08, .015), (0, .0)], alt=al)
        M = fenster_(g, w, s, br, 13.50, 14.76, 'seg', .26, rows=3, kaempfer=None, d=-t, alt=al, frame=[(.24, 0), (.24, .05), (.18, .06), (.15, .03), (.0, .0)])
        lochwand(g, w, a, b, GU, o, [T, M], d=-t, age=al, ash=1)
        # glatter Rahmen um das Mezzaninfenster, darüber der geschwungene Kämpfer
        q = br / 2 + .30
        g.sweep('Stone', [(s - q, 13.34), (s - q, 15.30), (s + q, 15.30), (s + q, 13.34)], [(.05, 0), (.05, .03), (0, .03), (-.01, 0)], w=w, plane='v', closed=True, base=-t, age=al, ash=0)
        B = [(s - q + .02 + (2 * q - .04) * x, 14.86 + .36 * (1 - (2 * x - 1) ** 2)) for x in np.linspace(0, 1, 13)]
        g.sweep('Stone', B, [(.09, 0), (.09, .10), (.05, .11), (.02, .06), (0, .04), (0, 0)], w=w, plane='v', base=-t, caps=True, age=al + .1, ash=0)
        if i == 2:
            g.box(w, s - q, s + q, 13.24, 13.36, -t, -t + .05, faces='flrtb', age=al + .1, ash=0)
            g.box(w, s - .15, s + .15, yk + br / 2 - .10, 12.40, -t, .06, faces='flrtb', c=.02, age=al + .1, ash=0)
            x, z = w.xz(s, -t)
            g.fig('jp_voegel', x, 12.36, z, w.yaw(s), 1.0)
            continue
        # roher Quader unter der Sohlbank, Bossenplatte mit Bogenausschnitt darunter
        m, e = i == 1, .01
        y0, y1 = (12.62, 13.36) if m else (12.70, 13.30)
        g.box(w, a + e, b - e, y0, y1, -t, .13 if m else .10, faces='flrtb', c=.03, age=al + .16, ash=1)
        if not m:
            g.box(w, s - .28, s + .28, 13.28, 13.56, -t, .08, faces='flrt', c=.02, age=al + .16, ash=1)
        yu = 11.06 if m else 11.15
        R = br / 2 + .37
        loch = Op(s, 2 * R, yu, yk if yk > yu else yu + .001, 'arch')
        loch.rise = yk + R - loch.y1
        loch.top = loch.y1 + loch.rise
        g.panel(w, a + e, b - e, yu, y0 + .01, [loch], d=.0, age=al + .10, ash=1)
        g.sweep('Stone', [(s - R * math.cos(v), loch.y1 + loch.rise * math.sin(v)) for v in np.linspace(0, math.pi, 15)], [(0, .0), (0, -t)], w=w, plane='v', age=al + .1, ash=0)
        for p, r in ((a + e, s - R), (s + R, b - e)):                       # Unterseite der Schultern
            if r - p > .03:
                g.box(w, p, r, yu, yu + .02, -t, 0, faces='b', age=al + .3, ash=0)
        if m:                                                               # stehen gebliebener Bossen im Scheitel
            g.box(w, s - .30, s + .30, yk + br / 2 + .10, y0, -t, .05, faces='flrb', c=.02, age=al + .14, ash=1)


def hof(g):
    P = [(HO, HS), (-HO, HS)]
    w = Wand(P)
    c = HO
    x3 = (-18.05, -14.15, -10.25, -4.45, 0, 4.45, 10.25, 14.15, 18.05)
    br = [1.80, 1.80, 1.80, 1.80, 2.16, 1.80, 1.80, 1.80, 1.80]
    he = (-20.0, -16.2, -12.25, -8.52, -6.62, -2.32, 2.32, 6.62, 8.52, 12.25, 16.2, 20.0)
    hermenwand(g, w, HO - HE, HO + HE, [c + a for a in x3], br, [c + a for a in he], HOF, tueren=(c - 4.45, c, c + 4.45), felder=(c - 7.57, c + 7.57), von=HO - HE + .62, bis=HO + HE - .62, start=2)
    for a, b, ax, bw in ((0, c - 9.35, [c - q for q in (22.75, 18.05, 14.15, 10.55)], 1.60), (c - 9.35, c + 9.35, [], 0), (c + 9.35, w.L, [c + q for q in (10.55, 14.15, 18.05, 22.75)], 1.60)):
        hof_og(g, w, a, b, ax, HOF, bw) if ax else hof_risalit(g, w, c, HOF)
    hofgesims(g, P, HOF)
    for s in (c - 9.45, c + 9.45):
        fallrohr(g, w, s, y1=16.6, y0=HB[1], d=.12)
    treppe(g, w, c, 12.5, 6, -.16, .84, 1.65)


def bau():
    g = Geo()
    for sg in (1, -1):
        pavillon(g, sg)
        ruecklage(g, sg)
        a, b = (6.0, 27.2) if sg > 0 else (-27.2, -6.0)
        satteldach(g, RS + .85, a, HS - .68, b, (RS + HS) / 2, laengs='a')
        schornstein(g, sg * 13.8, (RS + HS) / 2 + .6, ab=1.30)
    risalit(g)
    attika(g)
    kuppel_(g)
    w = Wand([(-RX, RZ), (RX, RZ)])
    treppe(g, w, RX, 3.9, 7, -.33, .84, 1.75, wangen_=False)
    hof(g)
    kollision(g)
    return g


def kollision(g):
    """Gartenflügel mit Pavillons, Säulenpostamenten, Freitreppen als Rampen, Hermenpfeilern und Balkon im Hof"""
    R = [(-36.60, PSV), (-PSI, PSV), (-PSI, RS), (-RX, RS), (-RX, RZ), (RX, RZ), (RX, RS), (PSI, RS), (PSI, PSV), (36.60, PSV), (36.60, PSH), (HO, PSH), (HO, HS), (-HO, HS), (-HO, PSH), (-36.60, PSH)]
    g.kol(R, -4.0, 17.8)
    for q in (-1, 1):
        x0, x1 = sorted((q * 2.25, q * 4.95))
        kasten_(g, x0, RZ, x1, RZ + 1.10, -4.0, 17.8)
        x0, x1 = sorted((q * 26.0, q * 35.0))
        kasten_(g, x0, 20.4, x1, 29.8, 17.7, 23.6)
        kasten_(g, q * 6.45 - .2, HS - 3.4, q * 6.45 + .2, HS, -.6, .5)
    kasten_(g, -26, HS + 3.0, 26, RS - 3.0, 17.7, 20.6)
    kasten_(g, -9.2, HS + .2, 9.2, 30.2, 17.7, 20.3)
    kasten_(g, -7.9, KM - 7.1, 7.9, KM + 7.1, 20.3, 23.5)
    kasten_(g, -5.6, KM - 4.8, 5.6, KM + 4.8, 23.5, 25.9)
    g.kol([(-1.95, RZ), (1.95, RZ), (1.95, RZ + 1.75), (-1.95, RZ + 1.75)], -1.0, .84)
    rampe(g, -1.95, 1.95, RZ + 1.75, .84, RZ + 1.75 + .34 * 7, -.36)
    g.kol([(-6.25, HS - 1.65), (6.25, HS - 1.65), (6.25, HS), (-6.25, HS)], -.6, .84)
    rampe(g, -6.25, 6.25, HS - 1.65, .84, HS - 1.65 - .34 * 6, -.19)
    for a in (-20.0, -16.2, -12.25, -8.52, -6.62, -2.32, 2.32, 6.62, 8.52, 12.25, 16.2, 20.0):
        kasten_(g, a - .5, HS - .62, a + .5, HS, -.6, HB[0])
    kasten_(g, -HE, HS - .95, HE, HS, HB[0], HB[2])


ANSICHTEN = {
    'garten': ansicht((0, 1.7, 88), (0, 10, 30), 46, (150, 38)), 'risalit': ansicht((-7, 1.5, 47), (0, 9.5, 30), 70, (150, 38)), 'krone': ansicht((0, 21, 44), (0, 21.6, 30), 48, (150, 40)),
    'nah': ansicht((5.5, 1.2, 37), (1.5, 5.5, 30.5), 78, (150, 38)), 'saeulen': ansicht((0, 11, 39), (-3.6, 12, 30.5), 60, (170, 40)), 'hof': ansicht((3.5, 2.1, -9.7), (.4, 9.0, 13), 62, (300, 50)),
    'hermen': ansicht((-5.0, 1.6, 7.4), (-7.6, 3.6, 12.6), 70, (300, 45)), 'attika_hof': ansicht((-4, 17.5, 1.5), (-4.5, 19.6, 13), 58, (300, 45)), 'pavillon': ansicht((-30, 1.6, 56), (-30, 9, 31), 62, (150, 38)),
}
