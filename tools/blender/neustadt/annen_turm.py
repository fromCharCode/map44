"""Annenkirche, Turm: Front mit Hauptportal, genuteter Halbbogenstock mit Dreiecksgiebel, Uhrgeschoss, Glockengeschoss, Kupferhaube.

Belegt: Front und Südostseite nach sieben Fotos. Angenommen: Nordwestseite spiegelbildlich, Rückseite über dem Dach wie die Seiten.
"""
from annenlib import *
from finanzlib import Bogenloch

OX, OZ, YAW = -199.24, 184.08, 49.72
INFO = dict(info("annen_turm.glb", "Annenkirche, Turm mit Hauptportal, Uhr- und Glockengeschoss und Kupferhaube. Turmhöhen auf rund 0,3 m genau; Rückseite wie die Seiten angenommen."), x=OX, z=OZ, yaw=YAW)
ZM = 18.18                                                  # Achse der oberen Geschosse in x
HOLZR, HAUBE_ = 'FensterRot', 'KupferBraun'
SCHW = .90


def quadrat(x0, x1, z):
    """vier Wände eines Geschosses: Süden, Osten (Front), Norden, Westen (Dachseite)"""
    P = [(x0, z), (x1, z), (x1, -z), (x0, -z)]
    return [Wand([P[i], P[(i + 1) % 4]]) for i in range(4)], P


def ring_(P):
    return P


# ---------------------------------------------------------------- unterstes Geschoss
def unten(g):
    F = U.wand('OF')
    c = F.L / 2
    augen = [('VS', U.s('VS', 18.42), 1.45, 14.84), ('OF', c, 1.52, 15.12), ('VN', U.s('VN', 18.42), 1.45, 14.84)]
    glieder(g, 'turm', [('OF', c - 1.51, c + 1.51)], augen)
    for n, m, r, yk in augen:
        fries(g, n, 0.0, U.wand(n).L, [(m, r - .02, yk)], seed=len(n) + int(yk * 9) + (n == 'VN') * 5, hell=.34)
    P = U.zug(('VS', 0.0), ('VN', U.wand('VN').L), BLOCK)
    modillons(g, P, FR + .18, FR + .32, .12, .22, step=.21, br=.12, alt=.5, rand=.05)
    # Front
    y0 = SOK + .36
    feldwand(g, 'OF', c - 2.05, c + 2.05, [], [c], y0=y0, oy=(10.7, 15.12), extra=[(c, 2.8, y0, 7.0), (c, 1.9, 7.0, 8.9)])
    for q in (-1, 1):
        a, b = sorted((c + q * 1.4, c + q * .95))
        putz(g, 'OF', a, b, 7.0, 8.9)
        a, b = sorted((c + q * 3.0, c + q * 3.7))
        putz(g, 'OF', a, b, y0, AR + .02, d=.081)
    oberfenster(g, F, c, .62, br=1.60, y0=11.10, y1=15.12, bank=True)
    hauptportal(g, F, c)
    for q in (-1, 1):
        laterne4(g, F, c + q * 2.50, 5.32, .22)
    # Seiten
    for n, q in (('VS', 1), ('VN', -1)):
        w = U.wand(n)
        m = U.s(n, 18.42)
        a, b = sorted((U.s(n, 17.15), U.s(n, 20.0)))
        w_ = Wand([w.xz(a - 1.0), w.xz(b + .0)])
        al = dunkel(n) + .2
        o = Op(m, 1.42, 6.0, 7.92, 'oval', n=22)
        for u, v, L in ((y0, 5.0, []), (5.0, 9.0, [o]), (9.0, 10.42, [])):
            if n == 'VS' and u == y0:
                t = U.s(n, 17.78)
                putz(g, n, a, t - .45, u, v)
                putz(g, n, t + .45, b, u, v)
                pforte(g, w, t)
            else:
                g.panel(w, a, b, u, v, L, mat=PUTZ, age=.34, ash=1, uvo=(0, -BA))
        for u, v, k in ((10.42, 14.84, .85), (14.84, AR + .02, 1.0)):
            putz(g, n, a, m - k, u, v)
            putz(g, n, m + k, b, u, v)
        r0, g.raum = g.raum, FOYER
        g.fenster(w, o, .36, frame=[(.29, 0), (.29, .09), (.24, .12), (.17, .12), (.13, .07), (.05, .065), (.03, .10), (0, .10)], glas='GlasHaus', holz=HOLZ, cols=2, rows=3, bar=.05, rahmen=.06, age=al + .06, ash=0)
        g.raum = r0
        oberfenster(g, w, m, al, br=1.50, y0=10.65, y1=14.84, unten=.30, ohren=False)


def pforte(g, w, s):
    """schmale rundbogige Tür neben dem Turm, darüber eine kleine Leuchte"""
    o = Op(s, .74, 3.10, 4.62, 'arch', n=12)
    y0 = SOK + .36
    x = np.concatenate([[s - .45], o.ss(), [s + .45]])
    g.between(w, x, np.where(np.abs(x - s) <= .3701, o.hi(np.clip(x, o.a, o.b)), 4.62), np.full_like(x, 5.0), 0, PUTZ, age=.34, ash=0)
    for q in (-1, 1):
        a, b = sorted((s + q * .37, s + q * .45))
        g.rect(w, a, b, y0, 4.62, 0, PUTZ, age=.34, ash=0)
    g.fenster(w, o, .30, frame=[(.12, 0), (.12, .16), (.02, .17), (0, .14)], glas=None, holz=None, age=.8, ash=0)
    x = o.ss()
    g.between(w, x, np.full_like(x, 3.10), o.hi(x), -.24, 'NstTuerBraun', age=0, ash=0)
    if not lmlib.GROB:
        g.box(w, s - .10, s + .10, 5.35, 5.62, 0, .16, 'Eisen', **N0)


def laterne4(g, w, s, y, d):
    """vierseitige Wandlaterne mit Zeltdach auf geschmiedetem Arm"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    x, z = w.xz(s, d + .42)
    a = -w.yaw(s)
    R4 = lambda r: [(x + r * math.sqrt(2) * math.cos(a + math.radians(45 + 90 * i)), z + r * math.sqrt(2) * math.sin(a + math.radians(45 + 90 * i))) for i in range(4)]
    kn = lambda r, yy: [(p[0], yy, p[1]) for p in R4(r)]
    u, o = kn(.115, y + .28), kn(.165, y + .86)
    for i in range(4):
        j = (i + 1) % 4
        m = np.cross(np.array(o[i]) - np.array(u[i]), np.array(u[j]) - np.array(u[i]))
        mi = (np.array(u[i]) + np.array(u[j])) / 2 - np.array([x, y + .28, z])
        m = m / np.linalg.norm(m)
        m = m if m @ mi > 0 else -m
        g.poly('Milchglas', [u[i], u[j], o[j], o[i]], n=m, age=0, ash=0)
        g.tube('Zink', [u[i], o[i]], .014, 4, **N0)
        for t in (0, .36, .72, 1):
            p, q = [tuple(np.array(e[0]) + (np.array(e[1]) - np.array(e[0])) * t) for e in ((u[i], o[i]), (u[j], o[j]))]
            g.tube('Zink', [p, q], .010 if 0 < t < 1 else .016, 4, **N0)
    for r0, y0, r1, y1 in ((.215, y + .85, .045, y + 1.06), (.05, y + 1.06, .05, y + 1.12)):
        A, B = kn(r0, y0), kn(r1, y1)
        for i in range(4):
            j = (i + 1) % 4
            m = np.cross(np.array(B[i]) - np.array(A[i]), np.array(A[j]) - np.array(A[i]))
            m = m / np.linalg.norm(m)
            mi = (np.array(A[i]) + np.array(A[j])) / 2 - np.array([x, y0, z])
            g.poly('Zink', [A[i], A[j], B[j], B[i]], n=m if m @ mi > 0 or m[1] > .5 else -m, age=.4, ash=0)
    g.poly('Zink', kn(.215, y + .85), n=(0, -1, 0), age=.4, ash=0)
    g.poly('Zink', kn(.05, y + 1.12)[::-1], n=(0, 1, 0), age=.4, ash=0)
    g.poly('Eisen', kn(.13, y + .27), n=(0, -1, 0), age=.4, ash=0)
    p = lambda q: [(w.xz(s, d + e)[0], yy, w.xz(s, d + e)[1]) for e, yy in q]
    g.tube('Eisen', p([(.42, y + .27), (.42, y + .18), (.10, y + .12), (.02, y + .12)]), .022, 6, **N0)
    g.tube('Eisen', p([(.02, y - .16), (.12, y - .10), (.22, y + .04), (.36, y + .16)]), .018, 6, **N0)
    g.box(w, s - .05, s + .05, y - .22, y + .20, d, d + .03, 'Eisen', **N0)
    g.grp = vor


def hauptportal(g, w, s):
    """Portal A: Rundbogen mit seitlichen Ohren, darüber die weiße Inschrifttafel unter flacher Segmentverdachung"""
    yb, yk, R = 3.38, 6.36, .95
    K = dict(age=.72, ash=0)
    o = Op(s, 2 * R, yb, yk, 'arch', n=22)
    F = [(.54, 0), (.54, .15), (.49, .19), (.42, .19), (.38, .13), (.29, .12), (.25, .17), (.18, .18), (.13, .11), (.04, .10), (0, .07)]
    g.fenster(w, o, .80, frame=F, glas=None, holz=None, **K)
    for q in (-1, 1):
        a, b = sorted((s + q * (R - .01), s + q * 1.53))
        g.box(w, a, b, FUSS, 3.80, -.2, .24, faces='flrt', c=.02, age=.9, ash=0)
        # Ohren in Höhe des Kämpfers
        P = [(s + q * x, y) for x, y in ((1.44, 6.02), (1.56, 6.06), (1.58, 6.40), (1.70, 6.58), (1.67, 6.80), (1.52, 6.88), (1.46, 7.02), (1.32, 7.06))]
        P = P if q < 0 else P[::-1]
        g.sweep('Stone', P, [(0, 0), (0, .10), (-.05, .13), (-.30, .13)], w=w, plane='v', age=.85, ash=0)
    # Tafel mit eingezogenen Seiten
    li = [(-1.36, 6.98), (-1.22, 7.12), (-1.06, 7.36), (-.99, 7.58), (-.97, 7.90), (-1.01, 8.20), (-1.10, 8.52), (-1.16, 8.66)]
    r = (1.62 ** 2 + .47 ** 2) / (2 * .47)
    ob = lambda u: 9.18 - r + math.sqrt(r * r - u * u)
    xx = np.linspace(-1.16, 1.16, 13)
    P = [(s + x, y) for x, y in li] + [(s + x, ob(x) - .30) for x in xx] + [(s - x, y) for x, y in li[::-1]]
    bo = [(s + 1.33 * math.cos(t), yk + 1.33 * math.sin(t)) for t in np.linspace(math.radians(28), math.radians(152), 15)]
    V = [tuple(w.map(np.array(p[0]), np.array(p[1]), np.array(.09))) for p in P + bo]
    n = _n(w, s)
    g.poly('SteinHell', V, n=n, age=.12, ash=0)
    g.sweep('SteinHell', P[1:7], [(0, 0), (0, .09), (-.05, .115), (-.07, .115), (-.09, .09)], w=w, plane='v', age=.2, ash=0)
    g.sweep('SteinHell', P[-7:-1], [(0, 0), (0, .09), (-.05, .115), (-.07, .115), (-.09, .09)], w=w, plane='v', age=.2, ash=0)
    # Verdachung
    B = [(s + u, ob(u)) for u in np.linspace(-1.62, 1.62, 7 if lmlib.GROB else 19)]
    g.sweep('Stone', B, [(0, 0), (0, .52), (-.05, .53), (-.10, .48), (-.16, .42), (-.19, .40), (-.29, .39), (-.31, .24), (-.37, .20), (-.42, .11), (-.46, .09)], w=w, plane='v', caps=True, age=.42, ash=0)
    g.sweep(RINNE, B, [(.03, 0), (.03, .55), (-.015, .555)], w=w, plane='v', age=.7, ash=0)
    if not lmlib.GROB:
        for i, (t, h) in enumerate((('TEMPLI BELLO DESTRVCTI', .088), ('REAEDIFICATIO', .080), ('REDDITA PACE ANNO MDCCLXIII COEPTA', .066), ('DIVINA OPE', .080), ('ANNO MDCCLXIX ABSOLVTA', .088), ('GLORIA DEO', .100))):
            schrift(g, w, s, 8.50 - i * .108 - (.02 if i == 5 else 0), h, t, .094, mat='Stone', dick=.15, spat=.17 if i == 2 else .22, alt=.95)
    # Tür
    zz = -.74
    tuer(g, w, s, 2 * R, yb, 5.76, zz, 2, 3, 'NstTuerBraun')
    g.box(w, s - R, s + R, 5.76, 6.02, zz, zz + .13, 'NstTuerBraun', faces='ftb', **N0)
    ol = Op(s, 2 * R, 6.02, yk, 'arch', n=22)
    r0, g.raum = g.raum, FOYER
    x = ol.ss()
    g.between(w, x, np.full_like(x, 6.02), ol.hi(x), zz + .02, 'GlasHaus', age=0, ash=0)
    g.raum = r0
    g.sweep('NstTuerBraun', ol.contour(), [(0, .08), (-.08, .08), (-.08, 0)], w=w, plane='v', base=zz + .02, **N0)
    for e in (-.55, -.28, 0, .28, .55):
        g.box(w, s + e - .02, s + e + .02, 6.02, float(ol.hi(s + e)), zz, zz + (.06 if e else .10), 'NstTuerBraun', faces='flr', **N0)
    for y in (6.38, 6.76):
        g.box(w, s - ol.half(y), s + ol.half(y), y - .02, y + .02, zz, zz + .06, 'NstTuerBraun', faces='ftb', **N0)
    g.box(w, s - 1.62, s + 1.62, FUSS, yb, -.80, .46, age=.3, ash=0, c=.02)
    if lmlib.GROB:
        return
    ziergitter(g, w, s, .02, yb + .05, R - .02)
    for q in (-1, 1):
        buchstabe(g, w, s + q * 1.73, 5.68, 'A')


def _n(w, s):
    n = w.at(np.array([s]))[1][0]
    return float(n[0]), 0.0, float(n[1])


# ---------------------------------------------------------------- Halbbogenstock
Z1 = (18.25, 23.86, 13)                                     # Quaderzone: Unterkante, Oberkante, Schichten


def stock2(g):
    x0, x1, h = 14.66, 21.70, 4.90
    ws, P = quadrat(x0, x1, h)
    # Abdeckung des unteren Kranzgesimses
    g.sweep(RINNE, U.zug(('VS', 0.0), ('VN', U.wand('VN').L), BLOCK), [(.88, TR - .01), (.90, TR + .02), (.0, TR + .16), (-.35, TR + .22)], age=.65, ash=0)
    kw = dict(zier=False, streu=.09, hell=.10, laenge=1.15, tief=.035, fase=.022, fug=.008)
    for i, w in enumerate(ws):
        if i == 3:
            g.rect(w, 0, w.L, 22.5, 25.15, 0, age=SCHW, ash=1)
            continue
        front = i == 1
        ba = 1.62                                              # Eckpilaster
        for a in (0.0, w.L - ba) if front else ((w.L - ba,) if i == 0 else (0.0,)):
            W = Wand([w.xz(a - (0 if a > 0 and not front else 0), .14), w.xz(a + ba, .14)])
            e0, e1 = (.14 if a < .01 else 0), (.14 if a > w.L - ba - .01 else 0)
            W = Wand([w.xz(a - e0, .14), w.xz(a + ba + e1, .14)])
            quaderwand(g, W, 0, W.L, [], alt=.86, seed=100 + i * 3 + (a > 1), rand=(0, W.L), zone=Z1, **kw)
            for e, k in ((a, 1), (a + ba, -1)):
                if .01 < e < w.L - .01:
                    q = [w.xz(e, 0), w.xz(e, .14)]
                    g.rect(Wand(q if k > 0 else q[::-1]), 0, .14, Z1[0], Z1[1], 0, age=.9, ash=0)
            blattkapitell(g, W, 0, W.L, 23.86, 24.56, .6)
        a, b = (ba - .02, w.L - ba + .02) if front else ((.4, w.L - ba + .02) if i == 0 else (ba - .02, w.L - .4))
        if front:
            c = w.L / 2
            o = Op(c, 3.50, 18.42, 20.52, 'arch', n=30)
            quaderwand(g, w, a, b, [Bogenloch(o, Z1, 1.18, 3.12, 17, .5)], alt=.60, seed=111, rand=(a, b), zone=Z1, **dict(kw, hell=.16, streu=.13, tief=.02))
            halbbogen(g, w, o)
            schrift(g, w, c, 22.99, .47, 'ANNEN KIRCHE', .05, mat='Gold', dick=.15, spat=.22)
        else:
            c = abs(18.35 - (x0 if i == 0 else x1))
            o = Op(c, 1.65, 19.34, 21.98, 'arch', n=18)
            quaderwand(g, w, a, b, [Bogenloch(o, Z1, .55, 1.40, 11, .6)], alt=.80, seed=112 + i, rand=(a, b), zone=Z1, **kw)
            r0, g.raum = g.raum, DACHBODEN
            g.fenster(w, o, .50, frame=[(.10, 0), (.10, .05), (0, .05)], glas='GlasHaus', holz=HOLZR, cols=3, rows=5, bar=.05, rahmen=.07, age=.7, ash=0)
            g.raum = r0
        # Architrav, Kragsteine und Hauptgesims
        g.box(w, a if front else (0 if i == 0 else ba), b if front else (w.L - ba if i == 0 else w.L), 23.86, 24.04, 0, .10, faces='ftb', age=.7, ash=0)
        g.rect(w, 0, w.L, 24.0, 24.72, 0, age=.62, ash=0)
        n_ = 7 if front else 5
        u0, u1 = (ba + .55, w.L - ba - .55) if front else ((1.0, w.L - ba - .4) if i == 0 else (ba + .4, w.L - 1.0))
        for u in np.linspace(u0, u1, n_):
            g.box(w, u - .15, u + .15, 24.18, 24.70, -.01, .46, faces='flrtb', c=.02, age=.30, ash=0)
    K = [(0, 24.62), (.06, 24.64), (.12, 24.70), (.50, 24.72), (.54, 24.74), (.54, 24.90), (.60, 24.94), (.66, 25.02), (.68, 25.06)]
    U_ = [(x0 - .5, h + .14), (x1 + .14, h + .14), (x1 + .14, -h - .14), (x0 - .5, -h - .14)]
    g.sweep('Stone', U_, [(-.16, 24.62)] + K + [(.0, 25.10)], age=.86, ash=0, caps=True)
    g.sweep(RINNE, U_, [(.66, 25.06), (.70, 25.06), (.70, 25.09), (-.45, 25.22)], age=.7, ash=0)
    # Attika mit Umgang
    A = [(x0 + .05, 4.55), (21.35, 4.55), (21.35, -4.55), (x0 + .05, -4.55)]
    g.sweep('Stone', A, [(0, 25.0), (0, 25.92), (.05, 25.96), (.05, 26.08), (-.05, 26.10)], closed=True, smooth=False, age=.92, ash=1)
    g.poly('Platten', [(p[0], 26.10, p[1]) for p in A[::-1]], n=(0, 1, 0), age=.6, ash=0)
    giebel(g, ws[1], 5.42, 25.04, 26.42, .60)
    gelaender(g, [(21.30, 3.25), (21.30, 4.50), (x0 + .1, 4.50)], 26.1)
    gelaender(g, [(21.30, -3.25), (21.30, -4.50), (x0 + .1, -4.50)], 26.1)
    gelaender(g, [(x0 + .1, 4.50), (x0 + .1, -4.50)], 26.1)


def blattkapitell(g, W, a, b, y0, y1, alt):
    """niedriges Kapitell der Eckpilaster: Halsring, Blattreihe, Deckplatte"""
    K = dict(age=alt, ash=0)
    P = [(a, 0), (b, 0)]
    g.sweep('Stone', P, [(0, y0), (.03, y0 + .02), (.03, y0 + .07), (.0, y0 + .09), (.0, y0 + .30), (.06, y0 + .46), (.10, y0 + .50), (.10, y0 + .56), (.13, y0 + .60), (.13, y1), (-.1, y1 + .01)], w=W, **K)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    n = int(round((b - a) / .21))
    pos, nn = W.at(np.array([.1]))
    out = np.array([nn[0, 0], 0, nn[0, 1]])
    for i in range(n):
        s = a + (b - a) * (i + .5) / n
        x, z = W.xz(s, .004)
        g.leaf((x, y0 + .09, z), out, np.array([0, 1.0, 0]), .40 if i % 2 else .34, .20, .11, 'Stone', 5, 6, **K)
    g.grp = vor


def halbbogen(g, w, o):
    """großes Halbkreisfenster: zwei Pfosten, Kämpferriegel, innerer Bogen und strahlige Sprossen, davor ein niedriges Gitter"""
    r0, g.raum = g.raum, DACHBODEN
    g.fenster(w, o, .55, frame=None, glas='GlasHaus', holz=None, age=.55, ash=0)
    g.raum = r0
    zz, M, c, yk, R = -.53, HOLZR, o.c, o.y1, o.w / 2
    if lmlib.FLACH:
        return
    b = lambda P, br, d: g.sweep(M, P, [(br / 2, 0), (br / 2, d), (-br / 2, d), (-br / 2, 0)], w=w, plane='v', base=zz, **N0)
    g.sweep(M, o.contour(), [(0, .08), (-.09, .08), (-.09, 0)], w=w, plane='v', base=zz, **N0)
    b([(o.a, yk), (o.b, yk)], .13, .10)
    for q in (-1, 1):
        b([(c + q * .60, o.y0), (c + q * .60, yk)], .11, .10)
    bo = lambda r, n=17: [(c - r * math.cos(t), yk + r * math.sin(t)) for t in np.linspace(0, math.pi, n)]
    b(bo(.60), .10, .10)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for r in (.98, 1.36):
        b(bo(r, 23), .028, .05)
    for i in range(1, 16):
        t = math.pi * i / 16
        b([(c - .62 * math.cos(t), yk + .62 * math.sin(t)), (c - R * math.cos(t), yk + R * math.sin(t))], .028, .05)
    for i in range(1, 7):
        t = math.pi * i / 7
        b([(c - .14 * math.cos(t), yk + .14 * math.sin(t)), (c - .58 * math.cos(t), yk + .58 * math.sin(t))], .022, .05)
    for u in (-1.37, -.98, 0, .98, 1.37):
        b([(c + u, o.y0), (c + u, yk)], .028, .05)
    for y in (19.12, 19.82):
        b([(o.a, y), (o.b, y)], .028, .05)
    # Gitter vor dem Fenster
    p = lambda u, y, d=.05: (w.xz(c + u, d)[0], y, w.xz(c + u, d)[1])
    for y in (18.52, 18.88, 19.02):
        g.tube('GitterBlau', [p(-R, y), p(R, y)], .016, 5, **N0)
    for u in np.arange(-R + .08, R, .145):
        g.tube('GitterBlau', [p(u, 18.42), p(u, 19.02)], .009, 4, **N0)
    g.grp = vor


def giebel(g, w, b, y0, y1, aus, feld=True):
    """Dreiecksgiebel der Front mit Kreuz und Ranken im Feld"""
    c = w.L / 2
    h = y1 - y0
    P = [(c - b, y0), (c, y1), (c + b, y0)]
    g.sweep('Stone', P, [(0, .08), (0, aus + .12), (-.05, aus + .12), (-.10, aus + .06), (-.15, aus), (-.27, aus - .02), (-.29, .24), (-.35, .20), (-.42, .14), (-.42, .10)], w=w, plane='v', caps=True, age=.84, ash=0)
    g.sweep(RINNE, P, [(.03, -1.0), (.03, aus + .15), (-.02, aus + .155)], w=w, plane='v', age=.7, ash=0)
    V, N = w.map(np.array([c - b + .3, c + b - .3, c]), np.array([y0, y0, y1 - .10]), np.full(3, .10), np.repeat([[0, 0, 1.0]], 3, 0))
    g.add('Stone', V, N, np.array([[0, 0], [2 * b, 0], [b, h]]), [(0, 1, 2)], age=.45, ash=0)
    if not lmlib.GROB:
        x, z = w.xz(c, .10)
        g.fig('ak_giebel', x, y0 + .06, z, w.yaw(c), 1.0)


def gelaender(g, L, y, h=1.05):
    """schlichtes Eisengeländer"""
    M = 'EisenHell'
    P = [np.array((p[0], 0, p[1])) for p in L]
    if lmlib.GROB:
        for a, b in zip(P[:-1], P[1:]):
            g.sweep(M, [(a[0], a[2]), (b[0], b[2])], [(0, y + h - .05), (0, y + h)], **N0)
        return
    vor, g.grp = g.grp, 'nah'
    for a, b in zip(P[:-1], P[1:]):
        l = float(np.linalg.norm(b - a))
        e = lambda t, yy: tuple(a + (b - a) * t + np.array([0, yy, 0]))
        for yy, r in ((y + .10, .012), (y + h - .16, .012), (y + h, .020)):
            g.tube(M, [e(0, yy), e(1, yy)], r, 5, **N0)
        n = max(2, int(l / .15))
        for i in range(n + 1):
            g.tube(M, [e(i / n, y + (0 if i % 10 == 0 else .10)), e(i / n, y + h)], .018 if i % 10 == 0 else .007, 4, **N0)
    g.grp = vor


# ---------------------------------------------------------------- Uhrgeschoss
def uhrgeschoss(g):
    x0, x1, h = 15.02, 21.36, 3.17
    ws, P = quadrat(x0, x1, h)
    zone = (26.05, 31.62, 13)
    for i, w in enumerate(ws):
        c = w.L / 2
        kw = dict(zone=zone, zier=False, streu=.10, tief=.02, fase=.014, fug=.005, laenge=.95)
        for a, b in ((0, c - .92), (c + .92, w.L)):
            quaderwand(g, w, a, b, [], alt=.86, seed=130 + i * 2 + (a > 1), rand=(a, b), hell=.12, **kw)
        W = Wand([w.xz(c - .92, -.10), w.xz(c + .92, -.10)])
        quaderwand(g, W, 0, W.L, [], alt=.66, seed=140 + i, rand=(0, W.L), hell=.10, **kw)
        for e, k in ((c - .92, -1), (c + .92, 1)):
            q = [w.xz(e, 0), w.xz(e, -.10)]
            g.rect(Wand(q if k < 0 else q[::-1]), 0, .10, zone[0], zone[1], 0, age=.8, ash=0)
        uhr(g, w, c, 30.42, .84)
        # Band mit vertieften Mäanderquadraten
        g.rect(w, 0, w.L, 31.62, 32.42, .0, age=.72, ash=0)
        g.box(w, c - .92, c + .92, 31.60, 31.66, -.10, .0, faces='b', age=.8, ash=0)
        g.box(w, -.03, w.L + .03, 31.62, 31.72, 0, .035, faces='ftb', age=.7, ash=0)
        if not lmlib.GROB:
            vor, g.grp = g.grp, 'nah'
            for u in np.linspace(.42, w.L - .42, 9):
                for a, b, y, v in ((-.24, .24, 32.13, 32.19), (-.24, -.18, 31.80, 32.13), (-.12, .24, 31.80, 31.86), (.18, .24, 31.86, 32.02), (-.06, .18, 31.96, 32.02)):
                    g.box(w, u + a, u + b, y, v, 0, .035, faces='flrtb', age=.55, ash=0)
            g.grp = vor
    g.sweep('Stone', P, [(0, 32.28), (.05, 32.30), (.09, 32.38), (.30, 32.42), (.33, 32.46), (.33, 32.62), (.38, 32.67), (.42, 32.74), (.42, 32.80), (-.05, 32.86)], closed=True, age=.88, ash=0)
    Q = quadrat(x0 + .06, x1 - .06, h - .06)[0]
    for i, w in enumerate(Q):
        quaderwand(g, w, 0, w.L, [], alt=.86, seed=150 + i, rand=(0, w.L), hell=.2, zone=(32.84, 33.56, 2), zier=False, streu=.08, tief=.015, fase=.012, fug=.004, laenge=.9)
    p = quadrat(x0 + .06, x1 - .06, h - .06)[1]
    g.poly('Platten', [(q[0], 33.56, q[1]) for q in p[::-1]], n=(0, 1, 0), age=.8, ash=0)


def uhr(g, w, s, y, R, stunde=4.33):
    """weißes Zifferblatt mit schmalem dunklem Rand, römischen Ziffern und kräftigen Zeigern (20 nach 4)"""
    g.scheibe(w, s, y, [(R, .0), (0, .001)], 40, 'SprosseWeiss', **N0)
    g.scheibe(w, s, y, [(R + .025, -.10), (R + .025, .02), (R - .012, .025), (R - .012, .0)], 40, 'Eisen', **N0)
    roemisch(g, w, s, y, R, .008)
    for a, L in ((math.radians(30 * stunde), [(-.10, .02), (.0, .035), (.30, .030), (.36, .060), (.46, .055), (.60, .0)]), (math.radians(360 * (stunde % 1)), [(-.16, .025), (.0, .032), (.80, .020), (.90, .0)])):
        e, q = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
        P = np.array([[s, y] + e * r * R + q * b * k * R for k, F in ((-1, L), (1, L[::-1])) for r, b in F])
        V, N = w.map(P[:, 0], P[:, 1], np.full(len(P), .035), np.repeat([[0, 0, 1.0]], len(P), 0))
        n = len(P)
        g.add('Eisen', V, N, np.zeros((n, 2)), [t for i in range(len(L) - 1) for t in ((i, n - 2 - i, i + 1), (i, n - 1 - i, n - 2 - i))], **N0)
    g.scheibe(w, s, y, [(.05, .0), (.05, .045), (0, .05)], 10, 'Eisen', **N0)


def roemisch(g, w, s, y, R, d):
    """römische Ziffern des Zifferblatts als kurze Strichgruppen, dem Mittelpunkt zugewandt"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    Z = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
    br = {'I': .030, 'V': .075, 'X': .075}
    for i, t in enumerate(Z):
        a = math.radians(30 * i)
        e, f = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])      # nach außen, nach rechts
        x = -sum(br[c] + .012 for c in t) / 2
        for c in t:
            b = br[c]
            for (u0, v0), (u1, v1) in {'I': [((b / 2, 0), (b / 2, 1))], 'V': [((b / 2, 0), (0, 1)), ((b / 2, 0), (b, 1))], 'X': [((0, 0), (b, 1)), ((b, 0), (0, 1))]}[c]:
                p = lambda u, v: np.array([s, y]) + e * R * (.70 + .22 * v) + f * (x + u)
                A, B = p(u0, v0), p(u1, v1)
                q = np.array([-(B - A)[1], (B - A)[0]])
                q = q / np.linalg.norm(q) * .009
                L = [A - q, A + q, B + q, B - q]
                V, N = w.map(np.array([k[0] for k in L]), np.array([k[1] for k in L]), np.full(4, d), np.repeat([[0, 0, 1.0]], 4, 0))
                g.add('Eisen', V, N, np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], **N0)
            x += b + .012
    g.grp = vor


# ---------------------------------------------------------------- Glockengeschoss
def glockengeschoss(g):
    h = 2.88
    x0, x1 = ZM - h, ZM + h
    ws, P = quadrat(x0, x1, h)
    zone = (33.56, 39.15, 13)
    for i, w in enumerate(ws):
        c = w.L / 2
        kw = dict(zone=zone, zier=False, streu=.12, tief=.015, fase=.012, fug=.004, laenge=.72)
        for k, (a, b) in enumerate(((0, c - 1.70), (c + 1.70, w.L))):
            quaderwand(g, w, a, b, [], alt=.82, seed=160 + i * 2 + k, rand=(a, b), hell=.66, **kw)
            e = b if k == 0 else a
            q = [w.xz(e, 0), w.xz(e, -.95)]
            L = Wand(q if k == 0 else q[::-1])
            quaderwand(g, L, 0, .95, [], alt=.80, seed=180 + i * 2 + k, rand=(0, .95), hell=.45, **kw)
        # Rückwand der Nische mit Schallläden
        g.rect(w, c - 1.72, c + 1.72, 33.5, 39.2, -.95, age=.72, ash=1)
        g.box(w, c - 1.70, c + 1.70, 38.05, 39.15, -.95, -.62, faces='fb', age=.62, ash=0)
        lamellen(g, w, c, 1.86, 33.70, 38.05, -.92)
        for q in (-1, 1):
            dorisch(g, w, c + q * 1.30, -.42, .335, 33.56, 39.15, alt=.84, segs=20, trommel=1.1)
        g.poly('Stone', [(*w.xz(s_, d)[:1], 39.16, w.xz(s_, d)[1]) for s_, d in ((c - 1.72, 0), (c + 1.72, 0), (c + 1.72, -.95), (c - 1.72, -.95))], n=(0, -1, 0), age=.7, ash=0)
        if not lmlib.GROB:
            vor, g.grp = g.grp, 'nah'
            p = lambda u, y: (w.xz(c + u, -.40)[0], y, w.xz(c + u, -.40)[1])
            for y in (33.72, 34.28, 34.42):
                g.tube('EisenHell', [p(-.95, y), p(.95, y)], .014, 5, **N0)
            for u in np.arange(-.90, .95, .12):
                g.tube('EisenHell', [p(u, 33.72), p(u, 34.42)], .008, 4, **N0)
            g.grp = vor
        if not lmlib.GROB and i < 3:                           # Strahler an den Ecken des Umgangs
            g.box(w, .10, .32, 33.56, 33.80, .02, .16, 'Eisen', **N0)
        # Architrav, Fries und Kragsteinchen
        quaderwand(g, w, 0, w.L, [], alt=.70, seed=190 + i, rand=(0, w.L), hell=.5, **dict(kw, zone=(39.15, 39.62, 1)))
        g.rect(w, 0, w.L, 39.70, 40.30, 0, age=.35, ash=0)
        for u in np.linspace(.35, w.L - .35, 8):
            g.box(w, u - .09, u + .09, 40.02, 40.24, 0, .24, faces='flrtb', c=.01, age=.30, ash=0)
        # Giebel
        b = 3.42
        gp = [(c - b, 40.52), (c, 41.62), (c + b, 40.52)]
        g.sweep('Stone', gp, [(0, .05), (0, .54), (-.05, .54), (-.09, .49), (-.13, .45), (-.23, .44), (-.25, .16), (-.31, .12), (-.33, .06)], w=w, plane='v', caps=True, age=.78, ash=0)
        g.sweep(RINNE, gp, [(.025, -1.2), (.025, .565), (-.02, .57)], w=w, plane='v', age=.7, ash=0)
        V, N = w.map(np.array([c - b + .3, c + b - .3, c]), np.array([40.52, 40.52, 41.52]), np.full(3, .07), np.repeat([[0, 0, 1.0]], 3, 0))
        g.add('Stone', V, N, np.array([[0, 0], [6, 0], [3, 1]]), [(0, 1, 2)], age=.40, ash=0)
    g.sweep('Stone', P, [(0, 39.60), (.04, 39.62), (.07, 39.68), (.07, 39.74), (.0, 39.78)], closed=True, age=.80, ash=0)
    g.sweep('Stone', P, [(0, 40.18), (.05, 40.22), (.08, 40.27), (.38, 40.29), (.40, 40.31), (.40, 40.44), (.46, 40.50), (.50, 40.57), (-.2, 40.62)], closed=True, age=.80, ash=0)


def lamellen(g, w, c, br, y0, y1, d):
    """braune Schallläden aus schrägen Brettern mit Mittelpfosten"""
    M = 'FensterBraun'
    if lmlib.GROB:
        g.rect(w, c - br / 2, c + br / 2, y0, y1, d + .06, M, **N0)
        return
    g.rect(w, c - br / 2, c + br / 2, y0, y1, d + .01, 'Eisen', **N0)
    n = int((y1 - y0) / .155)
    for i in range(n):
        y = y0 + (y1 - y0) * (i + .1) / n
        S_ = np.array([[c - br / 2, c - br / 2], [c + br / 2, c + br / 2]])
        Y = np.array([[y + .15, y], [y + .15, y]])
        D = np.array([[d + .03, d + .17], [d + .03, d + .17]])
        N = np.zeros((2, 2, 3))
        N[..., 1], N[..., 2] = .7, .7
        V, N = w.map(S_, Y, D, N)
        g.grid('TuerHolz', V, N, np.stack([S_, Y], -1), age=.85, ash=0)
        g.box(w, c - br / 2, c + br / 2, y - .022, y, d + .13, d + .17, 'TuerHolz', faces='fb', age=.85, ash=0)
    for u in (-br / 2, 0, br / 2):
        g.box(w, c + u - .05, c + u + .05, y0, y1, d, d + .20, 'TuerHolz', faces='flr', age=.8, ash=0)
    g.box(w, c - br / 2, c + br / 2, y1 - .09, y1, d, d + .20, 'TuerHolz', faces='fb', age=.8, ash=0)


# ---------------------------------------------------------------- Kupferhaube
def vierkant(g, prof, mat=HAUBE_, alt=.45, falz=0, n=5):
    """vierseitiger Körper um die Turmachse: prof = [(halbe Breite, y)] von unten nach oben, falz = Zahl der Stehfalze je Seite"""
    pr = np.array(prof, float)
    if lmlib.GROB:
        pr = lmlib._strecken(pr, lmlib.GROB * .5)
        n = 2
    t = np.gradient(pr, axis=0)
    N2 = np.stack([t[:, 1], -t[:, 0]], 1)
    N2 /= np.maximum(1e-9, np.linalg.norm(N2, axis=1))[:, None]
    v = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pr, axis=0).T))])
    for i in range(4):
        a = math.pi / 2 * i
        e, q = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        u = np.linspace(-1, 1, n)
        X = ZM + e[0] * pr[None, :, 0] + q[0] * u[:, None] * pr[None, :, 0]
        Z = e[1] * pr[None, :, 0] + q[1] * u[:, None] * pr[None, :, 0]
        V = np.stack([X, np.broadcast_to(pr[None, :, 1], X.shape), Z], -1)
        N = np.stack([np.broadcast_to(e[0] * N2[None, :, 0], X.shape), np.broadcast_to(N2[None, :, 1], X.shape), np.broadcast_to(e[1] * N2[None, :, 0], X.shape)], -1)
        g.grid(mat, V, N, np.stack([u[:, None] * pr[None, :, 0], np.broadcast_to(v[None], X.shape)], -1), age=alt, ash=0)
        if lmlib.GROB or not falz:
            continue
        vor, g.grp = g.grp, 'nah'
        for k in range(falz):
            c = (k + .5) / falz * 2 - 1
            r0 = c * pr[:, 0].max()                          # die Falze laufen senkrecht und enden am Grat
            K = [(ZM + e[0] * r + q[0] * r0, y, e[1] * r + q[1] * r0) for r, y in pr if abs(r0) < r - .02]
            if len(K) > 1:
                g.tube(mat, K, .022, 4, age=alt + .25, ash=0)
        g.grp = vor
    for i in range(4):                                         # Gratfalz
        a = math.pi / 4 + math.pi / 2 * i
        g.tube(mat, [(ZM + r * math.sqrt(2) * math.cos(a), y, r * math.sqrt(2) * math.sin(a)) for r, y in pr], .028 if pr[:, 0].max() > .8 else .02, 5, age=alt + .2, ash=0)


def haube_oben(g):
    # Dachhaube, gegen das Schrägbild von Nordwesten eingemessen
    vierkant(g, [(2.70, 40.55), (2.78, 41.20), (2.81, 41.80), (2.80, 42.15), (2.74, 42.60), (2.60, 43.08), (2.38, 43.55), (2.10, 44.00), (1.80, 44.42), (1.50, 44.82), (1.24, 45.14)], falz=9)
    vierkant(g, [(1.24, 45.10), (1.24, 45.30), (1.14, 45.42), (1.10, 45.46)], alt=.5)
    # offene Laterne
    h = 1.08
    ws, P = quadrat(ZM - h, ZM + h, h)
    for w in ws:
        o = Op(h, .54, 45.80, 47.34, 'arch', n=12)
        g.panel(w, 0, 2 * h, 45.40, 47.92, [o], mat=HAUBE_, age=.55, ash=0)
        g.sweep(HAUBE_, o.contour(), [(.06, 0), (.06, .03), (0, .03), (0, -.30)], w=w, plane='v', age=.5, ash=0)
        g.rect(w, .30, 2 * h - .30, 45.7, 47.9, -.30, 'Eisen', **N0)
        g.poly(HAUBE_, [(w.xz(s, d)[0], 45.80, w.xz(s, d)[1]) for s, d in ((o.a, .02), (o.b, .02), (o.b, -.3), (o.a, -.3))], n=(0, 1, 0), age=.7, ash=0)
    g.sweep(HAUBE_, P, [(0, 47.72), (.05, 47.76), (.09, 47.84), (.29, 47.94), (.33, 47.98), (.33, 48.08), (.27, 48.12)], closed=True, age=.6, ash=0)
    vierkant(g, [(1.40, 48.09), (1.16, 48.30), (1.02, 48.56), (.90, 48.96), (.80, 49.50), (.71, 50.15), (.58, 50.95), (.46, 51.75), (.35, 52.75), (.26, 53.80), (.19, 54.75), (.14, 55.70)], alt=.5, falz=0, n=3)
    K = dict(age=.1, ash=0)
    g.lathe('Gold', (ZM, 0), [(.12, 55.62), (.20, 55.70), (.20, 55.78), (.13, 55.86), (.13, 55.92)], 12, **K)
    g.lathe('Gold', (ZM, 0), [(.0, 55.90)] + [(.54 * math.sin(t), 56.44 - .54 * math.cos(t)) for t in np.linspace(.2, math.pi - .1, 13)] + [(.0, 56.98)], 22, **K)
    f = Wand([(ZM, 2), (ZM, -2)])
    g.box(f, 1.955, 2.045, 56.95, 58.70, -.03, .03, 'Gold', **K)
    g.box(f, 1.56, 2.44, 57.92, 58.01, -.03, .03, 'Gold', **K)


def bau():
    g = Geo()
    unten(g)
    stock2(g)
    uhrgeschoss(g)
    glockengeschoss(g)
    haube_oben(g)
    kollision(g)
    return g


def kollision(g):
    kasten_(g, 14.0, -5.0, 22.0, 5.0, 0.0, 18.2)
    kasten_(g, 14.66, -5.0, 21.8, 5.0, 18.2, 26.1)
    kasten_(g, 15.0, -3.2, 21.4, 3.2, 26.1, 33.6)
    kasten_(g, 15.3, -2.9, 21.1, 2.9, 33.6, 41.4)
    kasten_(g, 16.2, -2.0, 20.2, 2.0, 41.4, 44.0)
    kasten_(g, 17.2, -1.0, 19.2, 1.0, 44.0, 52.0)


ANSICHTEN = {
    'front': ansicht((50, 4.9, 3), (18, 26, 0), 68, (80, 38)), 'portal': ansicht((30, 4.9, 1.5), (22, 7.2, 0), 60, (80, 38)),
    'suedost': ansicht((44, 4.9, 30), (17, 25, 0), 66, (100, 38)), 'uhr': ansicht((44, 33, 16), (19, 33, 0), 44, (100, 35)), 'haube': ansicht((38, 47, 12), (18, 48, 0), 40, (100, 35)),
}
