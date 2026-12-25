"""St. Antonius Dresden-Löbtau, Bünaustraße 10 (Umbau 1922 bis 1923 durch Rudolf Zacek): rot verputzter Saal mit steilem Schieferdach,
Glockenerker im Ostgiebel, drei Spitzbogentüren zum Schillingplatz.

Rahmen: Mitte des Grundrisses im Stadtmodell (DESNATPU1000FgnX), x längs nach Osten (Eingangsfront), z nach Süden, y über 16,55.
Südseite und Ostfront aus drei gelösten Fotokameras (±0,15 m), Dach aus DOM1. Annahmen: Die Nordseite wiederholt die Südseite, der niedrige
Westanbau trägt keine Gliederung, weil es für beide keine Aufnahme gibt.
"""
from putzbau import *

BO = 16.55
INFO = {"file": "antonius.glb", "x": -2250.87, "z": 842.225, "y": BO, "yaw": 3.927, "teilhoehe": 40.0, "zelle": 80.0, "boden": -.1, "glied": .10,
        "notes": "St. Antonius Löbtau: roter Putzbau, Schieferdach mit Dreiecksgauben, Glockenerker im Ostgiebel, Spitzbogentüren"}
H = lambda h: h - BO
R_, GS, SC, FG = 'PutzRot', 'GesimsAntonius', 'Schiefer', 'SprosseHell'
GK = 'GlasKirche'
UK = -1.3
XW, XN, XO = -9.64, 9.68, 12.36                               # Westwand, Naht zum Vorbau, Ostfront
ZS, ZV = 5.95, 5.45                                           # halbe Breite Saal und Vorbau
BA, GU, TR = H(17.86), H(20.90), H(22.65)
FI, FV = H(33.35), H(32.95)                                   # First Saal und Vorbau
FO = H(16.95)                                                 # Schwelle der Türen
AU = .45
W = dict(ash=0, age=.35)


def flachbogen(c, w, y0, y1):
    """Fenster mit gedrücktem Bogen, y1 = Scheitel"""
    return Op(c, w, y0, y1 - w * .26, 'kiel', w * .26, n=10)


def gurt(g, w, s0, s1, konsolen=()):
    """Putzgesims in Brüstungshöhe mit kleinen Tropfen unter den Fenstern"""
    g.sweep(GS, [(s0, 0), (s1, 0)], [(0, GU - .06), (.05, GU - .05), (.07, GU + .02), (.14, GU + .05), (.14, GU + .10), (0, GU + .15)], w=w, caps=True, **W)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for s in konsolen:
            g.box(w, s - .06, s + .06, GU - .18, GU - .04, 0, .09, GS, faces='flrb', **W)
        g.grp = gr


def bank(g, w, s0, s1):
    g.sweep(GS, [(s0, 0), (s1, 0)], [(0, BA - .10), (.05, BA - .10), (.08, BA - .04), (.08, BA), (0, BA + .04)], w=w, caps=True, **W)


def oben(g, w, c, F):
    """Fensterfeld im Obergeschoss: Rücklage zwischen Lisenen, Fenster mit gedrücktem Bogen"""
    f = Op(c, 1.36, GU + .10, H(22.32))
    feld_offen(g, w, f, .12)
    o = flachbogen(c, .80, H(21.02), H(22.24))
    g.fenster(w, o, dep=.16, d=-.12, mat=R_, glas='GlasBlei', holz=FG, cols=2, rows=2, bar=.05, rahmen=.075, ash=0, age=.45)
    g.panel(w, f.a, f.b, f.y0, f.y1, [o], -.12, R_, ash=0, age=.45)
    if not lmlib.FLACH:
        g.box(w, c - .46, c + .46, H(20.98), H(21.03), -.14, .02, GS, faces='flrt', **W)
    F.append(f)


def feld_offen(g, w, f, tief):
    """nur die Laibung eines Feldes, der Grund kommt mit eigenen Öffnungen dahinter"""
    if lmlib.FLACH:
        return
    P = f.contour(w.ds)
    g.sweep(R_, P + [P[0]], [(0, 0), (0, -tief)], w=w, plane='v', ash=0, age=.5)


def hoch(g, w, c, F):
    """hohes Kirchenfenster in durchlaufender Rücklage vom Sohlbankgesims bis unter die Traufe"""
    f = Op(c, 1.24, BA, H(22.32))
    feld_offen(g, w, f, .16)
    o = flachbogen(c, .72, BA + .06, H(22.24))
    g.fenster(w, o, dep=.16, d=-.16, mat=R_, glas='GlasBlei', holz=FG, cols=1, rows=4, bar=.07, rahmen=.07, ash=0, age=.45)
    g.panel(w, f.a, f.b, f.y0, f.y1, [o], -.16, R_, ash=0, age=.45)
    F.append(f)


def blende(g, w, c, F, br=1.42):
    """spitzbogige Blende mit kleinem Rundfenster"""
    o = Spitz(c, br, BA, H(18.30), q=.95, n=14)
    if lmlib.FLACH:
        return
    P = o.contour(w.ds)
    g.sweep(R_, P, [(0, 0), (0, -.22)], w=w, plane='v', ash=0, age=.5)
    r = Op(c + .02, .56, H(18.64), H(19.20), 'oval', n=16)
    g.fenster(w, r, dep=.14, d=-.22, mat=R_, glas='GlasBlei', holz=FG, cols=2, rows=2, bar=.03, rahmen=.06, ash=0, age=.45)
    B = [o.a, r.a, r.b, o.b]
    s = np.array(sorted(set(np.round(np.concatenate([o.ss(w.ds), r.ss(w.ds)]), 5))))
    lo = np.full_like(s, BA)
    hi = np.interp(s, o.ss(w.ds), o.hi(o.ss(w.ds)))
    for a, b in zip(B[:-1], B[1:]):
        m = (s >= a - 1e-6) & (s <= b + 1e-6)
        q = s[m]
        if a == r.a:
            rs = r.ss(w.ds)
            g.between(w, q, lo[m], np.interp(q, rs, r.lo(rs)), -.22, R_, ash=0, age=.45)
            g.between(w, q, np.interp(q, rs, r.hi(rs)), hi[m], -.22, R_, ash=0, age=.45)
        else:
            g.between(w, q, lo[m], hi[m], -.22, R_, ash=0, age=.45)
    F.append(o)


def tuer(g, w, c, F):
    """zweiflügelige graue Spitzbogentür mit dreieckigen Oberlichtern und schwarzen Bändern"""
    o = Spitz(c, 1.22, FO, H(18.42), q=.95, n=14)
    F.append(o)
    g.fenster(w, o, dep=.16, mat=R_, glas='TuerGrauHell', holz=None, ash=0, age=.45)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    k = dict(ash=0, age=.25)
    d = -.135
    for q in (-1, 1):
        a = c + q * .035
        for i in range(4):                                   # Bretter
            x = c + q * (.10 + i * .135)
            top = min(H(18.18), float(o.hi(np.array([x + q * .06]))[0]) - .1)
            g.box(w, min(x - .062, x + .062), max(x - .062, x + .062), FO + .02, top, d - .02, d, 'TuerGrauHell', faces='flrt', **k)
        P = [(c + q * .07, H(18.34)), (c + q * .40, H(18.34)), (c + q * .07, H(18.98))]
        flaeche(g, w, P if q > 0 else [P[1], P[0], P[2]], d + .004, 'GlasBlei', **k)
        g.tube('TuerGrauHell', [punkt(w, s, y, d + .01) for s, y in P + [P[0]]], .022, 4, **k)
        for y in (FO + .38, H(18.24)):
            g.box(w, *sorted((c + q * .12, c + q * .58)), y, y + .05, d, d + .02, 'Eisen', faces='flrtb', **k)
    g.box(w, c - .03, c + .03, FO, o.top - .12, d, d + .025, 'TuerGrauHell', faces='flr', **k)
    g.box(w, c + .06, c + .11, FO + .95, FO + 1.20, d, d + .03, 'Eisen', faces='flrtb', **k)
    g.grp = gr


def wand(g, P, obere, hohe=(), blenden=(), tueren=(), bankteile=None, ueber=0):
    w = Wand(P)
    F = []
    for c in obere:
        oben(g, w, c, F)
    for c in hohe:
        hoch(g, w, c, F)
    for c in blenden:
        blende(g, w, c, F)
    for c in tueren:
        tuer(g, w, c, F)
    if lmlib.FLACH:
        F = []
    g.panel(w, 0, w.L, UK, H(22.45), F, 0, R_, **W)
    x = 0.0
    for c in sorted(hohe):
        gurt(g, w, x, c - .62, [q for q in np.concatenate([[c0 - .42, c0 + .42] for c0 in obere]) if x < q < c - .62] if len(obere) else ())
        x = c + .62
    gurt(g, w, x, w.L, [q for c0 in obere for q in (c0 - .42, c0 + .42) if q > x])
    for a, b in (bankteile or [(0, w.L)]):
        bank(g, w, a, b)
    return w


# ---------------------------------------------------------------- Dach
def dach(g):
    k = dict(ash=1, age=.35)
    zs, zv = ZS + AU, ZV + AU
    fu = .95                                                 # Breite des Aufschieblings
    n = 1.73
    ks, kv = FI - n * (zs - fu), FV - n * (zv - fu)          # Knickhöhen
    x0, xe, xo = XW - AU, XN + AU * .4, XO + AU
    a, e = -3.35, 4.05                                       # First des Saals
    kw = (x0 + fu * .95, ks)
    ke = xe - fu * .95
    for q in (-1, 1):
        g.dach(SC, [(x0, TR, q * zs), (xe, TR, q * zs), (ke, ks, q * (zs - fu)), (kw[0], ks, q * (zs - fu))], **k)
        g.dach(SC, [(kw[0], ks, q * (zs - fu)), (ke, ks, q * (zs - fu)), (e, FI, 0), (a, FI, 0)], **k)
        # Stirn des höheren Saaldachs über dem Vorbau: geschwungener Schieferwulst
        g.dach(SC, [(ke, ks, q * (zs - fu)), (e, FI, 0), (e + .55, FV - .02, 0), (ke + .50, ks - .55, q * (zs - fu - .15))], **k)
        g.dach(SC, [(xe, TR, q * zs), (ke, ks, q * (zs - fu)), (ke + .50, ks - .55, q * (zs - fu - .15)), (xe + .35, TR, q * (zs - .5))], **k)
    g.dach(SC, [(x0, TR, -zs), (x0, TR, zs), (kw[0], ks, zs - fu), (kw[0], ks, -(zs - fu))], **k)
    g.dach(SC, [(kw[0], ks, -(zs - fu)), (kw[0], ks, zs - fu), (a, FI, 0)], **k)
    # Vorbau: Satteldach bis zum Giebel, davor der Walm zur Ostfront
    ug, zg = 9.30, 2.62                                      # Giebelebene, halbe Breite am Fuß
    yg = FV - n * zg
    ko = (xo - fu * .95, kv)
    for q in (-1, 1):
        g.dach(SC, [(XN - .6, TR, q * zv), (xo, TR, q * zv), (ko[0], kv, q * (zv - fu)), (XN - 1.4, kv, q * (zv - fu))], **k)
        g.dach(SC, [(4.0, kv, q * (zv - fu)), (ko[0], kv, q * (zv - fu)), (ug, yg, q * zg), (4.0, yg, q * zg)], **k)
        g.dach(SC, [(4.0, yg, q * zg), (ug + .22, yg, q * zg), (ug + .22, FV, 0), (4.0, FV, 0)], **k)
    g.dach(SC, [(xo, TR, zv), (xo, TR, -zv), (ko[0], kv, -(zv - fu)), (ko[0], kv, zv - fu)], **k)
    g.dach(SC, [(ko[0], kv, zv - fu), (ko[0], kv, -(zv - fu)), (ug, yg, -zg), (ug, yg, zg)], **k)
    if not lmlib.GROB:
        kk = dict(ash=0, age=.45)
        g.tube(SC, [(a, FI + .01, 0), (e, FI + .01, 0)], .07, 5, **kk)
        g.tube(SC, [(e, FV + .01, 0), (ug + .22, FV + .01, 0)], .07, 5, **kk)
        for q in (-1, 1):
            g.tube('Zink', [(xo - .1, TR + .1, q * (zv - .1)), (ko[0], kv + .03, q * (zv - fu)), (ug, yg + .03, q * zg)], .018, 4, **kk)
            g.tube('Zink', [(ke, ks + .03, q * (zs - fu)), (e, FI + .03, 0)], .018, 4, **kk)
    # Traufkasten und Rinnen
    P = [(XN, ZV), (XO, ZV), (XO, -ZV), (XN, -ZV)]
    pr = [(0, H(22.20)), (.05, H(22.22)), (.09, H(22.34)), (.16, H(22.40)), (.30, H(22.44)), (.36, H(22.54)), (AU, H(22.56)), (AU, TR + .01)]
    g.sweep(GS, P, pr, caps=True, ash=0, age=.4)
    g.sweep(GS, [(XN, -ZS), (XW, -ZS), (XW, ZS), (XN, ZS)], pr, caps=True, ash=0, age=.4)
    for p, q in (((x0, zs), (xe, zs)), ((xe, -zs), (x0, -zs)), ((x0, -zs), (x0, zs)), ((XN + .3, zv), (xo, zv)), ((xo, zv), (xo, -zv)), ((xo, -zv), (XN + .3, -zv))):
        rinne(g, p, q, TR)
    # Dreiecksgauben mit Schalllamellen
    d = lambda z: FI - n * z if z < zs - fu else ks - (ks - TR) * (z - (zs - fu)) / fu
    for x in (-4.85, -2.25, .30, 2.88, 5.42):
        for q in (-1, 1):
            zf = zs - .98
            dreieckgaube(g, (x, zf * q), (0, q), d(zf) - .10, 1.18, 1.10, n)
    for z in (-2.85, 2.85):
        dreieckgaube(g, (ko[0] + .02, z), (1, 0), kv - .12, 1.18, 1.05, (yg - kv) / (ko[0] - ug))
    # Giebel und Glockenerker
    w = Wand([(ug, zg), (ug, -zg)])
    o = Spitz(zg, .40, H(29.25), H(30.10), q=1.0, n=10)
    g.fenster(w, o, dep=.18, mat=R_, glas='LadenBraun', holz=None, ash=0, age=.5)
    giebelwand(g, w, [(0, yg), (zg, FV), (2 * zg, yg)], yg - .5, [o], 0, R_, **W)
    giebelkante(g, w, [(-.12, yg - .20), (zg, FV + .02), (2 * zg + .12, yg - .20)], .16, .24, .05, 'Schiefer', age=.4)
    xf, bf, bb = 11.0, 1.32, 2.28                            # Erkerfront, halbe Breite vorn und hinten
    yd = H(27.95)
    E = [(ug, bb), (xf, bf), (xf, -bf), (ug, -bb)]
    for i, (p, q) in enumerate(zip(E[:-1], E[1:])):
        w = Wand([p, q])
        o = flachbogen(w.L / 2, 1.0 if i == 1 else 1.05, H(26.35) if i == 1 else H(26.75), H(27.72))
        if i == 1:
            g.fenster(w, o, dep=.22, mat=R_, glas='Dunkel', holz=None, ash=0, age=.5)
            if not lmlib.GROB:
                gr, g.grp = g.grp, 'nah'
                for x in np.linspace(o.a + .12, o.b - .12, 6):
                    g.tube('Eisen', [punkt(w, x, o.y0, -.08), punkt(w, x, o.top - .04, -.08)], .014, 4, **W)
                for y in (H(26.7), H(27.1), H(27.45)):
                    g.tube('Eisen', [punkt(w, o.a, y, -.08), punkt(w, o.b, y, -.08)], .014, 4, **W)
                g.grp = gr
        else:
            g.fenster(w, o, dep=.22, mat=R_, glas='Dunkel', holz=None, ash=0, age=.5)
            pass
        g.panel(w, 0, w.L, kv, yd, [o], 0, R_, **W)
    T = [(ug - .02, bb + .42), (xf + .42, bf + .22), (xf + .42, -bf - .22), (ug - .02, -bb - .42)]
    g.sweep(GS, T, [(-.44, yd - .06), (-.05, yd - .06), (0, yd - .02), (0, yd + .10)], ash=0, age=.45)
    yh = H(28.95)
    g.dach('Zink', [(T[0][0], yd + .10, T[0][1]), (T[1][0], yd + .10, T[1][1]), (ug, yh, .9), (ug, yd + .42, bb)], ash=0, age=.45)
    g.dach('Zink', [(T[1][0], yd + .10, T[1][1]), (T[2][0], yd + .10, T[2][1]), (ug, yh, -.9), (ug, yh, .9)], ash=0, age=.45)
    g.dach('Zink', [(T[2][0], yd + .10, T[2][1]), (T[3][0], yd + .10, T[3][1]), (ug, yd + .42, -bb), (ug, yh, -.9)], ash=0, age=.45)
    # Kreuz auf vier geschwungenen Eisen
    c = (ug - .15, 0)
    kreuz(g, c, FV + .45, FV + 1.35, .20, FV + 1.05, .035, .03, mat='Eisen', quer='z')
    if not lmlib.GROB:
        for ax, az in ((.35, .22), (-.35, .22), (.35, -.22), (-.35, -.22)):
            g.tube('Eisen', [(c[0] + ax, FV - abs(az) * n + .02, az), (c[0] + ax * .75, FV + .28, az * .7), (c[0] + ax * .2, FV + .42, az * .2), (c[0], FV + .52, 0)], .018, 4, **W)
    # Solarfeld auf der Südseite
    p = lambda x, z: (x, FI - n * z + .10, z)
    for i in range(4):
        a_, b_ = .50 + i * .54, .50 + i * .54 + .50
        g.dach('TafelBlau', [p(-3.0, b_), p(3.3, b_), p(3.3, a_), p(-3.0, a_)], ash=0, age=.1)
    # Westanbau mit eigenem Walm
    t, ff = H(21.2), H(26.9)
    xa, za = -12.36, 4.06
    xt, zt = xa - .38, za + .38
    fx = -10.95
    for q in (-1, 1):
        g.dach(SC, [(xt, t, q * zt), (XW + .1, t, q * zt), (XW + 1.6, ff, 0), (fx, ff, 0)], **k)
    g.dach(SC, [(xt, t, -zt), (xt, t, zt), (fx, ff, 0)], **k)
    g.sweep(GS, [(XW, -za), (xa, -za), (xa, za), (XW, za)], [(0, t - .34), (.06, t - .32), (.12, t - .14), (.38, t - .10), (.38, t + .01)], caps=True, ash=0, age=.45)
    for a_, b_ in (((XW, -zt), (xt, -zt)), ((xt, -zt), (xt, zt)), ((xt, zt), (XW, zt))):
        rinne(g, a_, b_, t)
    for p_, q_ in (((XW, -za), (xa, -za)), ((xa, -za), (xa, za)), ((xa, za), (XW, za))):
        w = Wand([p_, q_])
        g.rect(w, 0, w.L, UK, t - .1, 0, R_, **W)


def dreieckgaube(g, c, n, y, br, ho, neig):
    """kleine Dreiecksgaube mit weißem Rahmen; c = Lage der Front, n = Richtung nach außen, neig = Dachneigung"""
    c, n = np.array(c, float), np.array(n, float)
    t = np.array([-n[1], n[0]])
    w = Wand([tuple(c - t * br / 2 * 1), tuple(c + t * br / 2 * 1)])
    if w.n[0] @ n < 0:
        w = Wand([tuple(c + t * br / 2), tuple(c - t * br / 2)])
    m, hi = br / 2, ho / neig
    k = dict(ash=0, age=.4)
    p = lambda s, h, d: punkt(w, s, y + h, d)
    for q in (-1, 1):
        g.dach(SC, [p(m + q * (m + .12), -.12, .10), p(m, ho + .06, .10), p(m, ho + .06, -hi - .25), p(m + q * (m + .12), -.12, -.05)], ash=1, age=.4)
        if not lmlib.GROB:                                   # Untersicht und Stirn des kleinen Überstands
            a, b = np.array(p(m + q * (m + .12), -.12, .10)), np.array(p(m, ho + .06, .10))
            v = np.array(p(0, 0, 0)) - np.array(p(0, 0, .14))
            ab = np.array([0, -.035, 0])
            g.poly(SC, [a + ab, b + ab, b + ab + v, a + ab + v], n=(-q * (ho + .18) * w.t[0][0], -m - .12, -q * (ho + .18) * w.t[0][1]), ash=0, age=.6)
            g.poly(SC, [a, b, b + ab, a + ab], n=(n[0], 0, n[1]), ash=0, age=.5)
    if lmlib.GROB:
        flaeche(g, w, [(0, y), (br, y), (m, y + ho)], .02, 'LadenHell', **k)
        return
    flaeche(g, w, [(0, y), (br, y), (m, y + ho)], 0, 'LadenHell', **k)
    gr, g.grp = g.grp, 'nah'
    f = .10
    for a, b in (((0, y), (m, y + ho)), ((m, y + ho), (br, y)), ((br, y), (0, y))):
        a, b = np.array(a), np.array(b)
        e = (b - a) / np.linalg.norm(b - a)
        i = np.array([e[1], -e[0]])
        ctr = np.array([m, y + ho * .33])
        if (ctr - a) @ i < 0:
            i = -i
        Q = [a, b, b - e * f * 1.6 + i * f, a + e * f * 1.6 + i * f]
        s = sum(Q[j][0] * Q[(j + 1) % 4][1] - Q[(j + 1) % 4][0] * Q[j][1] for j in range(4))
        flaeche(g, w, [tuple(x) for x in (Q if s > 0 else Q[::-1])], .05, 'SprosseWeiss', **k)
    for j in range(1, 6):
        h = ho * j / 7
        hb = m * (1 - h / ho) - .10
        if hb > .05:
            g.dach('Zink', [p(m - hb, h, .045), p(m + hb, h, .045), p(m + hb, h + .07, .005), p(m - hb, h + .07, .005)], ash=0, age=.4)
    g.grp = gr


def bau():
    g = Geo()
    S = [-8.3, -3.70, -1.15, 8.60]
    wand(g, [(XW, ZS), (XN, ZS)], [x - XW for x in S], [x - XW for x in (1.35, 3.82, 6.28)], [8.45 - XW])
    wand(g, [(XN, -ZS), (XW, -ZS)], [XN - x for x in S], [XN - x for x in (1.35, 3.82, 6.28)], [XN - 8.45])
    wand(g, [(XN, ZV), (XO, ZV)], [11.18 - XN], (), [11.06 - XN])
    wand(g, [(XO, -ZV), (XN, -ZV)], [XO - 11.18], (), [XO - 11.06])
    s = lambda z: ZV - z
    A = [-.03 + 2.07 * i for i in (2, 1, 0, -1, -2)]
    w = wand(g, [(XO, ZV), (XO, -ZV)], [s(z) for z in A], (), [s(A[0]), s(A[4])], [s(z) for z in A[1:4]], [(0, s(A[1]) - .66), (s(A[3]) + .66, 2 * ZV)])
    for z in (ZV, -ZV):                                      # Versprung zwischen Saal und Vorbau
        q = 1 if z > 0 else -1
        v = Wand([(XN, ZS), (XN, ZV)] if q > 0 else [(XN, -ZV), (XN, -ZS)])
        g.rect(v, 0, v.L, UK, H(22.45), 0, R_, **W)
    v = Wand([(XW, -ZS), (XW, ZS)])
    g.rect(v, 0, v.L, UK, H(22.45), 0, R_, **W)
    v = Wand([(XN, ZV), (XO, ZV)])
    fallrohr(g, v, .14, TR - .02, 0, .10, .34)
    v = Wand([(XO, -ZV), (XN, -ZV)])
    fallrohr(g, v, v.L - .14, TR - .02, 0, .10, .34)
    # Stufen vor den Türen
    for i, t in enumerate((.95, .60)):
        g.box(w, s(3.25) + (0 if i == 0 else .35), s(-3.30) - (0 if i == 0 else .35), UK, FO - .27 + i * .135, 0, t, 'Granit', faces='flrt', **W)
    g.box(w, s(2.75), s(-2.80), UK, FO - .01, 0, .28, 'Granit', faces='flrt', **W)
    if not lmlib.GROB:
        for z in (1.02, -1.08):               # Kugelleuchten auf Stäben
            g.tube('Zink', [punkt(w, s(z), -.1, 1.75), punkt(w, s(z), 1.0, 1.75)], .025, 6, **W)
            kugel(g, w.xz(s(z), 1.75), 1.12, .17, 'Milchglas', 12, **W)
    dach(g)
    if not lmlib.GROB:
        g.kol([(XW, ZS), (XN, ZS), (XN, ZV), (XO, ZV), (XO, -ZV), (XN, -ZV), (XN, -ZS), (XW, -ZS)], UK, TR)
        g.kol([(XW, 3.2), (10.6, 3.2), (10.6, -3.2), (XW, -3.2)], TR, H(28.0))
        g.kol([(-12.36, 4.06), (XW, 4.06), (XW, -4.06), (-12.36, -4.06)], UK, H(22.5))
        a, b = s(3.25), s(-3.30)
        p = [w.xz(a, .95), w.xz(b, .95), w.xz(b, .0), w.xz(a, .0)]
        V = [(p[0][0], 0.0, p[0][1]), (p[1][0], 0.0, p[1][1]), (p[2][0], FO, p[2][1]), (p[3][0], FO, p[3][1])]
        g.col += [V[0], V[1], V[2], V[0], V[2], V[3]]
    return g


def umriss():
    g = Geo()
    alt, lmlib.GROB = lmlib.GROB, .3
    k = dict(ash=0, age=.35)
    P = [(XW, ZS), (XN, ZS), (XN, ZV), (XO, ZV), (XO, -ZV), (XN, -ZV), (XN, -ZS), (XW, -ZS)]
    for w in seiten(P):
        g.rect(w, 0, w.L, UK, H(22.45), 0, R_, **k)
    for a, b in (((XW, ZS), (XN, ZS)), ((XN, -ZS), (XW, -ZS)), ((XO, ZV), (XO, -ZV))):
        w = Wand([a, b])
        g.rect(w, 0, w.L, GU - .05, GU + .12, .06, GS, **k)
        if a[0] != b[0]:
            u = (lambda x: x - XW) if b[0] > a[0] else (lambda x: XN - x)
            for x in (1.35, 3.82, 6.28):
                g.rect(w, u(x) - .36, u(x) + .36, BA, H(22.2), .05, 'GlasBlei', **k)
            for x in (-8.3, -3.7, -1.15, 8.6):
                g.rect(w, u(x) - .4, u(x) + .4, H(21.02), H(22.15), .05, 'GlasBlei', **k)
        else:
            for i in range(-2, 3):
                z = ZV - (-.03 + 2.07 * i)
                g.rect(w, z - .4, z + .4, H(21.02), H(22.15), .05, 'GlasBlei', **k)
                if abs(i) < 2:
                    o = Spitz(z, 1.22, FO, H(18.42), q=.95, n=8)
                    q = o.ss()
                    g.between(w, q, o.lo(q), o.hi(q), .05, 'TuerGrauHell', **k)
    dach(g)
    lmlib.GROB = alt
    return g
