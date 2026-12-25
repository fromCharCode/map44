"""Hoffnungskirche Dresden-Löbtau, Clara-Zetkin-Straße 30 (Rudolf Kolbe, 1935 bis 1936): verputzter Saalbau mit Walmdach, Bogenvorhalle im Westen,
halbrundem Ostschluss und dem Verwaltungsflügel am Hof.

Rahmen: Mitte des Grundrisses im Stadtmodell (DESNATPU1000ChyG), x längs nach Osten, z nach Süden, y über 24,0.
Gliederung aus drei Fotos: Südseite und Ostschluss aus gelöster Kamera (±0,1 m), Westfront aus der Frontalaufnahme, Hofseite aus gelöster Kamera.
Dachformen aus DOM1 und Luftbild. Annahme: Die Nordseite des Saals trägt dieselben Fenstergruppen wie die Südseite, belegt ist nur, dass beide
Seiten breite Fensterwände haben. Die Nordseite des Verwaltungsflügels ist nicht belegt und bleibt bis auf die im Luftbild sichtbaren Gauben schlicht.
"""
from putzbau import *

BO = 24.0
INFO = {"file": "hoffnung.glb", "x": -2547.848, "z": 1326.814, "y": BO, "yaw": 3.992, "teilhoehe": 40.0, "zelle": 80.0, "boden": -.1, "glied": .10,
        "notes": "Hoffnungskirche Löbtau: Saalbau mit Bogenvorhalle, Fenstergruppen, Ostrundung, Dachgauben, Verwaltungsflügel mit Hof"}
H = lambda h: h - BO
P_, SO, SK = 'PutzHoffnung', 'SandHoffnung', 'BruchHoffnung'
GK = 'GlasKirche'
UK = -1.4
X0, X1, Z0, Z1 = -11.35, 24.79, -.45, 14.05                  # Saalbau
TR, WO = H(34.25), H(34.35)                                  # Traufe, Wandoberkante
FL = H(26.2)                                                 # Boden der Vorhalle
W = dict(ash=0, age=.35)
GRUPPEN = (-1.48, .28, 2.04, 4.81, 6.57, 8.33, 11.18, 12.93, 14.68)      # Achsen der Saalfenster


def sockel(g, P, y, closed=False, caps=True):
    g.sweep(SK, P, [(.05, UK), (.05, y - .05), (0, y)], closed=closed, caps=caps, ash=1, age=.45, uvy=True)


def saalfenster(g, w, c):
    return fenster(g, w, c, H(27.13), H(32.12), 1.2, P_, cols=4, rows=9, dep=.24, glas=GK, art='arch', bar=.05, rahmen=.08, n=12)


# ---------------------------------------------------------------- Westfront
def westfront(g):
    w = Wand([(X0, Z0), (X0, Z1)])
    v = lambda z: z - Z0
    achsen = (3.99, 6.80, 9.62)
    ops = []
    for y0, y1 in ((H(26.8), H(28.25)), (H(29.7), H(31.12))):
        ops.append(fenster(g, w, v(1.20), y0, y1, 1.06, P_, rows=3))
    ops.append(fenster(g, w, v(1.25), H(25.42), H(25.72), .7, P_, cols=2, rows=1, bank=None))
    for z in achsen:
        o = Op(v(z), .96, H(31.52), H(32.48), 'oval', n=24)
        g.fenster(w, o, dep=.16, mat=P_, glas=GK, holz=WS, cols=2, rows=2, bar=.05, rahmen=.07, frame=[(.09, 0), (.09, .025), (0, .025)], **W)
        ops.append(o)
    # Vorhalle: drei Rundbögen auf Sandsteinpfeilern mit Reliefkapitellen
    ky, r = H(28.30), 1.12
    bo = [Op(v(z), 2 * r, UK, ky, 'arch', n=18) for z in achsen]
    tief = 2.2
    for o in bo:
        g.sweep(P_, Op(o.c, o.w, ky, ky, 'arch', n=18).contour(), [(.0, 0), (0, -.62)], w=w, plane='v', ash=0, age=.45)
    g.panel(w, 0, w.L, UK, WO, ops + bo, 0, P_, **W)
    a0, a1 = v(achsen[0]) - r, v(achsen[2]) + r
    for z in (sum(achsen[:2]) / 2, sum(achsen[1:]) / 2):
        s = v(z)
        g.box(w, s - .285, s + .285, UK, H(27.52), -.60, .0, SO, faces='flr', ash=1, age=.35)
        g.box(w, s - .32, s + .32, FL - .3, FL + .22, -.64, .03, SO, faces='flrt', ash=0, age=.5)
        kapitell(g, w, s, H(27.52), ky, .60)
    for s, q in ((a0, -1), (a1, 1)):                          # Wangen der Vorhalle
        u = Wand([w.xz(s, -.0), w.xz(s, -tief)] if q < 0 else [w.xz(s, -tief), w.xz(s, 0)])
        g.rect(u, 0, u.L, UK, H(29.7), 0, P_, ash=0, age=.5)
    i = Wand([w.xz(a0, -tief), w.xz(a1, -tief)])
    tore = []
    for z in achsen:
        s = z - achsen[0] + r
        o = Op(s, 1.62, FL, H(28.3))
        tore.append(o)
        g.fenster(i, o, dep=.12, mat=P_, glas='TuerHoffnung', holz='TuerHoffnung', cols=2, rows=1, bar=.07, rahmen=.09, ash=0, age=.5)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for q in (-1, 1):
                for k in range(4):
                    a, b = sorted((s + q * .08, s + q * .72))
                    g.box(i, a, b, FL + .14 + k * .50, FL + .56 + k * .50, -.11, -.07, 'TuerHoffnung', faces='flrtb', ash=0, age=.2)
                g.tube('Messing', [punkt(i, s + q * .10, FL + .95, -.03), punkt(i, s + q * .10, FL + 1.2, -.03)], .013, 5, ash=0, age=.2)
            g.grp = gr
    g.panel(i, 0, i.L, FL - .3, H(29.7), tore, 0, P_, ash=0, age=.5)
    c = lambda s, y, d: punkt(w, s, y, d)
    g.poly(P_, [c(a0, H(29.62), 0), c(a1, H(29.62), 0), c(a1, H(29.62), -tief), c(a0, H(29.62), -tief)], n=(0, -1, 0), ash=0, age=.6)
    g.poly('Platten', [c(a0, FL, 0), c(a1, FL, 0), c(a1, FL, -tief), c(a0, FL, -tief)], n=(0, 1, 0), ash=1, age=.4)
    # Freitreppe zwischen Sandsteinwangen, davor die Rampe mit gelben Holmen
    n, st, au = 4, .155, .34
    m0, m1 = a0 - .55, a1 + .55
    for k in range(n):
        g.box(w, m0 if k else a0 - .55, m1, UK if k == n - 1 else FL - st * (k + 1) - .02, FL - st * k, -.02 if k == 0 else au * k, au * (k + 1), SO, faces='flrt', ash=0, age=.35)
    g.box(w, a0, a1, UK, FL - .001, -.05, .0, SO, faces='f', ash=0, age=.4)
    for s in (a0 - .30, a1 + .30):
        g.box(w, s - .30, s + .30, FL - .05, FL + .16, 0, .52, SO, faces='flrt', ash=0, age=.45)
        g.box(w, s - .30, s + .30, UK, FL - .05, 0, au * 1.5, SO, faces='flrt', ash=0, age=.45)
        if not lmlib.GROB:
            q = -1 if s < v(6) else 1
            g.tube('Eisen', [punkt(w, s + q * .28, FL + .75, .03), punkt(w, s + q * .28, FL + .75, .12), punkt(w, s + q * .75, FL + .22, .12), punkt(w, s + q * .75, FL + .22, .03)], .018, 5, **W)
    ra, rb = v(5.0), v(6.05)
    P = [(FL + .01, .05), (FL - st * n + .02, 3.6)]
    g.dach('BlechHell', [c(ra, *P[0]), c(rb, *P[0]), c(rb, *P[1]), c(ra, *P[1])], ash=0, age=.4)
    for s in (ra, rb):
        g.poly('BlechHell', [c(s, *P[0]), c(s, *P[1]), c(s, P[1][0] - .10, P[1][1]), c(s, P[0][0] - .16, P[0][1])], n=(0, 0, 1 if s == rb else -1), ash=0, age=.5)
        if not lmlib.GROB:
            for t in (.02, .5, .98):
                y, d = P[0][0] + (P[1][0] - P[0][0]) * t, P[0][1] + (P[1][1] - P[0][1]) * t
                g.tube('HolmGelb', [punkt(w, s, y - .03, d), punkt(w, s, y + .95, d)], .024, 6, **W)
            for h in (.5, .95):
                g.tube('HolmGelb', [punkt(w, s, P[0][0] + h, P[0][1]), punkt(w, s, P[1][0] + h, P[1][1])], .024, 6, **W)
    # Wandkreuz vor dem mittleren Rundfenster, Laternen
    s = v(6.80)
    g.box(w, s - .035, s + .035, H(29.95), H(32.68), .16, .21, 'Gold', faces='flrtb', **W)
    g.box(w, s - .76, s + .76, H(32.06), H(32.12), .16, .21, 'Gold', faces='flrtb', **W)
    if not lmlib.GROB:
        for a in (45, 135):
            e = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) * .22
            g.tube('Gold', [punkt(w, s - e[0], H(32.09) - e[1], .185), punkt(w, s + e[0], H(32.09) + e[1], .185)], .016, 4, **W)
        for y in (H(30.3), H(32.5)):
            g.tube('Eisen', [punkt(w, s, y, 0), punkt(w, s, y, .17)], .012, 4, **W)
    for z in (2.22, 11.42):
        s = v(z)
        g.box(w, s - .12, s + .12, H(27.72), H(28.25), .08, .30, 'Milchglas', faces='flrb', **W)
        g.box(w, s - .15, s + .15, H(28.25), H(28.34), .0, .33, 'Eisen', faces='flrtb', **W)
        g.box(w, s - .13, s + .13, H(27.64), H(27.72), .06, .31, 'Eisen', faces='flrtb', **W)
    fallrohr(g, w, v(.28), TR, H(25.5), .09, .38)


def kapitell(g, w, s, y0, y1, br):
    """Würfelkapitell mit flachem Figurenrelief (Menschen bei der Arbeit, nur in Umrissen angelegt)"""
    d0, d1, h = -.62, .06, y1 - y0
    g.box(w, s - br / 2, s + br / 2, y0, y0 + .07, d0 - .02, d1 + .02, SO, faces='flrtb', ash=0, age=.4)
    g.box(w, s - br / 2, s + br / 2, y0 + .07, y1 - .07, d0, d1 - .03, SO, faces='flr', ash=0, age=.4)
    g.box(w, s - br / 2 - .02, s + br / 2 + .02, y1 - .07, y1, d0 - .02, d1 + .03, SO, faces='flrtb', ash=0, age=.4)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    r = np.random.default_rng(int(s * 10))
    for k in range(3):                                       # drei Gestalten nebeneinander: Rumpf, Kopf, Arm mit Werkzeug
        x = s + (k - 1) * .185
        hh = h - .20
        b = y0 + .08
        flaeche(g, w, [(x - .065, b), (x + .065, b), (x + .075, b + hh * .45), (x + .05, b + hh * .70), (x - .05, b + hh * .70), (x - .075, b + hh * .45)], d1, SO, ash=0, age=.25)
        g.sweep(SO, [(x - .065, b), (x + .065, b), (x + .075, b + hh * .45), (x + .05, b + hh * .70), (x - .05, b + hh * .70), (x - .075, b + hh * .45)], [(0, d1 - .03), (0, d1)], w=w, plane='v', closed=True, ash=0, age=.5)
        g.scheibe(w, x, b + hh * .84, [(.052, d1 - .03), (.045, d1 + .005), (0, d1 + .015)], 9, SO, ash=0, age=.25)
        q = 1 if r.random() > .5 else -1
        g.tube(SO, [punkt(w, x + q * .04, b + hh * .62, d1), punkt(w, x + q * .10, b + hh * .45, d1 + .01), punkt(w, x + q * .03, b + hh * .30, d1 + .015)], .020, 5, ash=0, age=.25)
    g.grp = gr


# ---------------------------------------------------------------- Langseiten und Ostschluss
def suedseite(g):
    w = Wand([(X0, Z1), (X1, Z1)])
    u = lambda x: x - X0
    ops = [saalfenster(g, w, u(x)) for x in GRUPPEN]
    for x, y0, y1, br in ((-10.0, H(30.85), H(32.05), 1.0), (-8.55, H(30.85), H(32.05), 1.0), (-9.4, H(28.1), H(29.2), .9), (21.65, H(30.87), H(32.13), 1.02), (23.2, H(30.87), H(32.13), 1.02), (23.2, H(28.13), H(29.28), 1.05)):
        ops.append(fenster(g, w, u(x), y0, y1, br, P_, cols=2, rows=2))
    for x, br in ((-4.75, 1.25), (18.35, 1.15)):
        ops.append(fenster(g, w, u(x), H(27.1), H(27.7), br, P_, cols=2, rows=1))
    for x in (11.18, 12.93, 4.81, 6.57):                     # Kellerfenster im Sandsteinsockel
        o = Op(u(x), .95, H(25.32), H(25.72))
        ops.append(o)
        g.fenster(w, o, dep=.15, mat=SK, glas=GK, holz=WS, cols=2, rows=1, bar=.05, rahmen=.06, ash=0, age=.4)
    g.panel(w, 0, w.L, H(25.92), WO, [o for o in ops if o.y0 > H(25.92)], 0, P_, **W)
    g.panel(w, 0, w.L, UK, H(25.92), [o for o in ops if o.y0 < H(25.92)], .04, SK, ash=1, age=.45)
    g.poly(SK, [punkt(w, 0, H(25.92), .04), punkt(w, w.L, H(25.92), .04), punkt(w, w.L, H(25.92), 0), punkt(w, 0, H(25.92), 0)], n=(0, 1, 0), ash=0, age=.5)
    for x in (-3.17, 15.8):
        fallrohr(g, w, u(x), TR, H(25.4), .09, .38)


APSIS = [(24.79, 11.37), (26.30, 11.39)] + bogen(26.30, 6.73, 4.66, 90, -90, 22)[1:-1] + [(26.30, 2.07), (24.79, 2.10)]


def ostseite(g):
    w = Wand([(X1, Z1), (X1, 11.37)])
    v = lambda z: Z1 - z
    ops = [fenster(g, w, v(12.45), H(31.48), H(32.52), .86, P_), fenster(g, w, v(12.45), H(28.2), H(29.25), 1.0, P_)]
    t = Op(v(12.55), 1.05, UK, H(26.40), 'arch', n=10)
    ops.append(t)
    g.fenster(w, t, dep=.30, mat=P_, glas='TuerHoffnung', holz=None, ash=0, age=.5)
    g.panel(w, 0, w.L, UK, WO, ops, 0, P_, **W)
    kugel(g, w.xz(v(12.45), .16), H(27.28), .12, 'Milchglas', 10, **W)
    a = Wand(APSIS, glatt=True, ds=.7)
    s_ = lambda x, z: s_bei(a, x, z)
    ops = [fenster(g, a, s_(26.05, 11.39), H(31.42), H(32.62), 1.0, P_)]
    for k in range(-2, 3):
        r = math.radians(12.5 * k)
        ops.append(fenster(g, a, s_(26.30 + 4.66 * math.cos(r), 6.73 + 4.66 * math.sin(r)), H(27.55), H(29.42), .62, P_, cols=1, rows=4, dep=.22))
    g.panel(a, 0, a.L, UK, WO, ops, 0, P_, **W)
    g.sweep(SK, APSIS, [(.05, UK), (.05, H(25.3)), (0, H(25.36))], ash=1, age=.45, uvy=True)
    n = Wand([(X1, 2.10), (X1, Z0)])
    g.rect(n, 0, n.L, UK, WO, 0, P_, **W)
    fallrohr(g, w, w.L - .10, TR, H(25.0), .10, .30)


def nordseite(g):
    w = Wand([(X1, Z0), (X0, Z0)])
    u = lambda x: X1 - x
    ops = [saalfenster(g, w, u(x)) for x in GRUPPEN[3:]]
    g.panel(w, 0, w.L, UK, WO, ops, 0, P_, **W)
    for x in (2.6, 16.6):
        fallrohr(g, w, u(x), TR, H(24.2), .09, .38)
    sockel(g, [(X1, Z0), (.5, Z0)], H(25.0))


# ---------------------------------------------------------------- Dächer
FA, FB, FZ, FH = -5.75, 20.55, 6.85, H(43.05)


def dach(g):
    """Hauptdach mit Schleppgauben, Ostkegel, Kollektorreihe, Schornstein"""
    x0, x1, z0, z1 = X0 - .42, X1 + .42, Z0 - .42, Z1 + .42
    walm(g, x0, x1, z0, z1, TR, FH, FA, FB, FZ)
    R = [(X0, Z1), (X1, Z1), (X1, 11.37)]
    traufkasten(g, [(X1, 2.10), (X1, Z0), (X0, Z0), (X0, Z1), (X1, Z1), (X1, 11.37)], TR, .42, P_, closed=False)
    rinne(g, (x0, z1), (x1, z1), TR)
    rinne(g, (x1, z0), (x0, z0), TR)
    rinne(g, (x0, z0), (x0, z1), TR)
    rinne(g, (x1, z1), (x1, 11.8), TR)
    # Ostrundung: Sattel, der in einen halben Kegel ausläuft
    yo, r = H(40.1), 4.66 + .42
    cx, cz, xe = 26.30, 6.73, 28.0
    k = dict(ash=1, age=.35)
    rund = bogen(cx, cz, r, 90, -90, 22)
    unten = [(X1 - .8, cz + r)] + rund + [(X1 - .8, cz - r)]
    yk, f = TR + .55, .72
    innen = lambda p: (p[0] + (cx - p[0]) * (f / r) if p[0] > cx else p[0], cz + (p[1] - cz) * (1 - f / r))
    mitte = [innen(p) for p in unten]
    regel(g, ZI, [(x, TR, z) for x, z in unten], [(x, yk, z) for x, z in mitte], **k)
    oben = [(20.9, yo, cz)] + [(xe, yo, cz)] * len(rund) + [(20.9, yo, cz)]
    m2 = [(20.9, yk, mitte[0][1])] + [(x, yk, z) for x, z in mitte[1:-1]] + [(20.9, yk, mitte[-1][1])]
    regel(g, ZI, m2, oben, teile=4, **k)
    a = Wand(APSIS, glatt=True, ds=.7)
    g.sweep(P_, APSIS, [(0, TR - .42), (.03, TR - .40), (.08, TR - .26), (.10, TR - .12), (.42, TR - .10), (.42, TR + .01)], ash=0, age=.45)
    if not lmlib.GROB:
        g.tube(ZI, [(21.4, yo + .02, cz), (xe, yo + .02, cz)], .10, 6, ash=0, age=.45)
        for p, q in zip(unten[:-1], unten[1:]):
            rinne(g, p, q, TR, caps=False)
    kreuz(g, (27.5, cz), yo + .05, yo + .95, .20, yo + .62, .06, .05, mat='RostEisen', quer='z')
    # Westgaube mit vier Fenstern
    w = Wand([(-11.2, 3.10), (-11.2, 10.60)])
    ops = [fenster(g, w, z - 3.10, H(34.88), H(35.95), 1.02, P_, rows=2, dep=.12) for z in (4.15, 5.95, 7.75, 9.55)]
    yg = H(36.42)
    g.panel(w, 0, w.L, H(34.4), yg, ops, 0, P_, **W)
    schlepp(g, w, H(34.4), yg, H(37.12), 1.62)
    # Südgaube über den Saalfenstern: lang gestreckt, die Enden laufen schräg ins Dach
    w = Wand([(-2.9, 13.30), (15.5, 13.30)])
    ops = [fenster(g, w, x + 2.9, H(35.12), H(37.1), 1.15, P_, cols=2, rows=3, dep=.12) for x in GRUPPEN]
    yg = H(37.62)
    g.panel(w, 0, w.L, H(34.6), yg, ops, 0, P_, **W)
    c = lambda s, y, d: punkt(w, s, y, d)
    g.dach('BlechGaube', [c(-.15, yg, .28), c(w.L + .15, yg, .28), c(w.L + .15, H(39.35), -3.35), c(-.15, H(39.35), -3.35)], ash=0, age=.35)
    v = Wand([w.xz(-.15, .28), w.xz(w.L + .15, .28)])
    g.rect(v, 0, v.L, yg - .16, yg + .01, 0, 'BlechGaube', ash=0, age=.5)
    g.poly(P_, [c(-.15, yg - .16, .28), c(w.L + .15, yg - .16, .28), c(w.L + .15, yg - .16, 0), c(-.15, yg - .16, 0)], n=(0, -1, 0), ash=0, age=.6)
    for s, q in ((-.15, -1), (w.L + .15, 1)):                # schräge Enden
        e = s + q * 4.2
        g.dach('BlechGaube', [c(s, yg, .28), c(e, H(35.55), -.10), c(s, H(39.35), -3.35)], ash=0, age=.4)
        n = 1
        g.poly(P_, [c(s, H(34.7), .02), c(s, yg - .02, .02), c(e, H(35.5), -.12), c(e, H(35.0), -.1)], n=(0, 0, 1), **W)
    # Nordgauben (nur aus dem Luftbild)
    w = Wand([(X1, .55), (X0, .55)])
    for x in (-5.2, 5.9, 18.2):
        flachgaube(g, w, X1 - x, H(35.05), H(36.75), 3.6, 2.2, 2, putz=P_, fb=1.0, fh=1.2)
    # Kollektoren unter dem First, Schornstein, Dachfenster
    f = (FH - (TR + .72)) / ((Z1 + .42 - .9) - FZ)
    y = lambda z: FH - (z - FZ) * f
    for i in range(24):
        a = -6.0 + i * 1.05
        if a > 18.4:
            break
        g.dach('TafelBlau', [(a, y(9.35) + .07, 9.35), (a + .92, y(9.35) + .07, 9.35), (a + .92, y(8.42) + .07, 8.42), (a, y(8.42) + .07, 8.42)], ash=0, age=.1)
    for q in seiten(quadrat(-4.5, 6.5, .42, .62)):
        g.rect(q, 0, q.L, H(41.5), H(44.55), 0, 'ZiegelSchlot', ash=1, age=.5)
    g.sweep('BlechGaube', quadrat(-4.5, 6.5, .42, .62), [(0, H(44.5)), (.08, H(44.52)), (.08, H(44.62)), (-.4, H(44.66))], closed=True, ash=0, age=.5)
    g.dach(GK, [(24.7, H(36.05), 10.80), (25.45, H(36.05), 10.80), (25.45, H(37.0), 10.0), (24.7, H(37.0), 10.0)], ash=0, age=0)


def schlepp(g, w, y0, y1, yh, tief, ueber=.22, mat='BlechGaube'):
    """Dach und Wangen einer Schleppgaube, yh = Höhe des Anschlusses ans Hauptdach"""
    c = lambda s, y, d: punkt(w, s, y, d)
    L = w.L
    g.dach(mat, [c(-.18, y1, ueber), c(L + .18, y1, ueber), c(L + .18, yh, -tief), c(-.18, yh, -tief)], ash=0, age=.35)
    for a, b in (((-.18, ueber), (L + .18, ueber)), ((L + .18, ueber), (L + .18, -tief)), ((-.18, -tief), (-.18, ueber))):
        v = Wand([w.xz(*a), w.xz(*b)])
        ya, yb = (y1, y1) if a[1] == b[1] else ((y1, yh) if a[1] > b[1] else (yh, y1))
        g.poly(mat, [punkt(v, 0, ya - .16), punkt(v, v.L, yb - .16), punkt(v, v.L, yb), punkt(v, 0, ya)], n=(v.n[0][0], 0, v.n[0][1]), ash=0, age=.5)
    g.poly('PutzHoffnung', [c(-.18, y1 - .16, ueber), c(L + .18, y1 - .16, ueber), c(L + .18, y1 - .16, 0), c(-.18, y1 - .16, 0)], n=(0, -1, 0), ash=0, age=.6)
    for s, q in ((0, -1), (L, 1)):
        v = Wand([w.xz(0, -tief), w.xz(0, 0)] if q < 0 else [w.xz(L, 0), w.xz(L, -tief)])
        g.poly('PutzHoffnung', [punkt(v, 0, y0), punkt(v, v.L, y0), punkt(v, v.L, (y1 if q < 0 else yh) - .02), punkt(v, 0, (yh if q < 0 else y1) - .02)], n=(v.n[0][0], 0, v.n[0][1]), **W)


# ---------------------------------------------------------------- Verwaltungsflügel
FT, FF = H(29.55), H(33.95)


def fluegel(g):
    zs, zn, xw = -2.81, -10.82, -30.9
    # Hofwand nach Süden
    w = Wand([(xw, zs), (-11.2, zs)])
    u = lambda x: x - xw
    ops = [fenster(g, w, u(x), H(26.7), H(28.78), 1.28, P_, cols=2, rows=4) for x in (-28.4, -26.12, -23.85, -21.6, -19.35)]
    ops.append(fenster(g, w, u(-12.9), H(26.8), H(28.22), .95, P_, cols=2, rows=3))
    g.panel(w, 0, w.L, UK, FT, ops, 0, P_, **W)
    fallrohr(g, w, u(-14.55), FT, H(25.7), .09, .38)
    sockel(g, [(xw, zn), (xw, zs), (-11.35, zs), (-11.35, Z0)], H(26.02))
    # Verbinder: Stirn neben der Westfront
    w = Wand([(-11.35, zs), (-11.35, Z0)])
    o = fenster(g, w, 1.15, H(26.07), H(26.47), .85, P_, cols=2, rows=1, bank=None)
    g.panel(w, 0, w.L, UK, FT, [o], 0, P_, **W)
    # Westgiebel, Nordwand, Ostwand des Verbinders
    w = Wand([(xw, zn), (xw, zs)])
    g.rect(w, 0, w.L, UK, FT, 0, P_, **W)
    w = Wand([(-2.15, zn), (xw, zn)])
    g.rect(w, 0, w.L, UK, FT, 0, P_, **W)
    w = Wand([(-2.15, Z0), (-2.15, zn)])
    g.rect(w, 0, w.L, UK, FT, 0, P_, **W)
    k = dict(ash=1, age=.35)
    # Dach: Längsflügel mit steilem Westwalm, Querdach zum Saalbau, beide mit gleichem First
    zf, ue = -6.82, .42
    a, b, c, d = xw - ue, zs + ue, zn - ue, -29.0
    e, xq, ea = -2.15 + ue, -6.75, -11.35 - ue
    K1, K2 = (xq, FF, zf), (d, FF, zf)
    fs = (FF - FT) / (b - zf)
    g.dach(ZI, [(a, FT, b), (ea, FT, b), K1, K2], **k)                               # Hofseite
    g.dach(ZI, [(a, FT, c), (a, FT, b), K2], **k)
    g.dach(ZI, [(e, FT, c), (a, FT, c), K2, K1], **k)
    g.dach(ZI, [(e, FT, Z0), (e, FT, c), K1, (xq, FF, Z0)], **k)
    g.dach(ZI, [(ea, FT, b), (ea, FT, Z0), (xq, FF, Z0), K1], **k)                    # Kehle zum Hof
    if not lmlib.GROB:
        for p, q in ((K1, K2), (K1, (xq, FF, Z0)), ((a, FT, b), K2), ((a, FT, c), K2), ((e, FT, c), K1)):
            g.tube(ZI, [p, q], .09, 6, ash=0, age=.45)
        g.tube(ZN, [(ea, FT + .02, b), K1], .05, 4, ash=0, age=.4)
    g.sweep(P_, [(-2.15, Z0), (-2.15, zn), (xw, zn), (xw, zs), (-11.35, zs), (-11.35, Z0)], [(0, FT - .36), (.04, FT - .30), (.08, FT - .11), (ue, FT - .10), (ue, FT + .01)], caps=True, ash=0, age=.45)
    for p, q in (((a, b), (ea, b)), ((ea, b), (ea, Z0)), ((a, c), (a, b)), ((e, c), (a, c)), ((e, Z0), (e, c))):
        rinne(g, p, q, FT)
    # Gauben zum Hof: zwei Paare und eine einzelne, eine weitere über der Stirn des Verbinders
    w = Wand([(xw, -3.72), (-11.2, -3.72)])
    for x in (-26.85, -24.6, -20.45, -18.22):
        flachgaube(g, w, u(x), H(30.42), H(32.25), 1.42, 2.6, 1, fb=1.02, fh=1.36)
    flachgaube(g, w, u(-12.6), H(30.3), H(31.5), 1.25, 1.9, 1, fb=.88, fh=.92)
    w = Wand([(-10.75, zs), (-10.75, Z0)])
    flachgaube(g, w, 1.25, H(29.95), H(31.22), 1.2, 1.7, 1, fb=.84, fh=.95)
    # Nordgauben und Anbauten nur nach Luftbild und Stadtmodell
    w = Wand([(-2.15, zn + .85), (xw, zn + .85)])
    for x in (-26.6, -24.7, -20.7, -18.8):
        flachgaube(g, w, -2.15 - x, H(30.3), H(32.0), 1.42, 2.4, 1, fb=1.0, fh=1.3)
    for P, y in (([(-27.85, zn), (-16.92, zn), (-16.92, -14.1), (-27.85, -14.1)], (H(29.8), H(29.05))), ([(.46, Z0), (.45, -10.92), (-2.15, -10.92), (-2.15, Z0)], (H(29.4), H(29.4)))):
        for q in seiten(P):
            g.rect(q, 0, q.L, UK, y[1] - .1, 0, P_, **W)
        zz = [p[1] for p in P]
        hoch = lambda p: y[0] if p[1] == max(zz) else y[1]
        g.poly('BlechGaube', [(p[0], hoch(p), p[1]) for p in P], n=(0, 1, 0), ash=0, age=.4)
        if y[0] != y[1]:
            for x, n in ((-27.85, -1), (-16.92, 1)):
                g.poly(P_, [(x, y[1] - .15, -14.1), (x, y[1] - .15, zn), (x, y[0], zn), (x, y[1], -14.1)], n=(n, 0, 0), **W)
        g.sweep('BlechGaube', [P[2], P[3]] if y[0] != y[1] else [P[0], P[1], P[2]], [(.02, y[1] - .16), (.12, y[1] - .12), (.12, y[1] + .02), (0, y[1] + .03)], caps=True, ash=0, age=.5)


def kollision(g):
    g.kol([(X0, Z1), (X1, Z1), (X1, 11.4), (26.3, 11.4), (29.6, 10.0), (30.95, 6.73), (29.6, 3.4), (26.3, 2.07), (X1, 2.07), (X1, Z0), (X0, Z0), (X0, 2.85), (X0 + 2.2, 2.85), (X0 + 2.2, 10.75), (X0, 10.75)], UK, TR)
    g.kol([(X0 + .5, 12.5), (X1 - .5, 12.5), (X1 - .5, 1.2), (X0 + .5, 1.2)], TR, H(39.0))
    g.kol([(-30.9, -2.81), (-11.35, -2.81), (-11.35, Z0), (.46, Z0), (.46, -10.9), (-30.9, -10.9)], UK, H(31.5))
    g.kol([(-27.85, -10.8), (-16.92, -10.8), (-16.92, -14.1), (-27.85, -14.1)], UK, H(29.4))
    g.boden([(X0, 2.85), (X0, 10.75), (X0 + 2.2, 10.75), (X0 + 2.2, 2.85)], FL)
    p = [(X0 - 1.5, 2.4), (X0 - 1.5, 11.2), (X0, 11.2), (X0, 2.4)]
    V = [(p[0][0], FL - .62, p[0][1]), (p[1][0], FL - .62, p[1][1]), (p[2][0], FL, p[2][1]), (p[3][0], FL, p[3][1])]
    g.col += [V[0], V[1], V[2], V[0], V[2], V[3]]
    for z in (5.395, 8.21):
        g.kol([(X0, z + .3), (X0 + .6, z + .3), (X0 + .6, z - .3), (X0, z - .3)], FL, H(28.3))


def bau():
    g = Geo()
    westfront(g)
    suedseite(g)
    ostseite(g)
    nordseite(g)
    dach(g)
    fluegel(g)
    if not lmlib.GROB:
        kollision(g)
    return g


def umriss():
    g = Geo()
    k, d = dict(ash=0, age=.35), dict(ash=0, age=.35)

    def koerper(P, y0, y1, mat, deckel=False):
        for w in seiten(P):
            g.rect(w, 0, w.L, y0, y1, 0, mat, **k)
        if deckel:
            g.poly('BlechGaube', [(x, y1, z) for x, z in P], n=(0, 1, 0), **k)
    koerper([(X0, Z1), (X1, Z1), (X1, Z0), (X0, Z0)], UK, TR, P_)
    alt, lmlib.GROB = lmlib.GROB, .3
    walm(g, X0 - .42, X1 + .42, Z0 - .42, Z1 + .42, TR, FH, FA, FB, FZ, ash=0, age=.35)
    lmlib.GROB = alt
    rund = bogen(26.30, 6.73, 4.66, 90, -90, 8)
    P = [(X1, 11.39)] + rund + [(X1, 2.07)]
    for a, b in zip(P[:-1], P[1:]):
        w = Wand([a, b])
        g.rect(w, 0, w.L, UK, TR, 0, P_, **k)
        o = lambda p: (21.2 if p[0] < 25 else 28.0, H(40.1), 6.73)
        q = [(a[0], TR, a[1]), (b[0], TR, b[1]), o(b), o(a)]
        g.dach(ZI, q if o(a) != o(b) else q[:3], **d)
    w = Wand([(X0, Z1), (X1, Z1)])
    for x in GRUPPEN:
        g.rect(w, x - X0 - .6, x - X0 + .6, H(27.13), H(32.6), .05, GK, ash=0, age=0)
    w = Wand([(X0, Z0), (X0, Z1)])
    for z in (3.99, 6.80, 9.62):
        o = Op(z - Z0, 2.24, FL, H(28.3), 'arch', n=8)
        s = o.ss()
        g.between(w, s, o.lo(s), o.hi(s), .05, 'TuerHoffnung', ash=0, age=.4)
        g.scheibe(w, z - Z0, H(32.0), [(.48, .05), (0, .051)], 8, GK, ash=0, age=0)
    for a, b, z, y0, y1, yh, tief in ((-2.9, 15.5, 13.3, H(34.6), H(37.6), H(39.35), 3.35),):
        w = Wand([(a, z), (b, z)])
        g.rect(w, 0, w.L, y0, y1, 0, P_, **k)
        c = lambda s, y, t: punkt(w, s, y, t)
        g.dach('BlechGaube', [c(0, y1, .2), c(w.L, y1, .2), c(w.L, yh, -tief), c(0, yh, -tief)], **d)
        for s, q in ((0, -1), (w.L, 1)):
            g.dach('BlechGaube', [c(s, y1, .2), c(s + q * 4.2, H(35.55), 0), c(s, yh, -tief)], **d)
    w = Wand([(-11.2, 3.10), (-11.2, 10.60)])
    g.rect(w, 0, w.L, H(34.4), H(36.4), 0, P_, **k)
    schlepp(g, w, H(34.4), H(36.42), H(37.12), 1.62)
    koerper([(-30.9, -2.81), (-2.15, -2.81), (-2.15, -10.82), (-30.9, -10.82)], UK, FT, P_)
    koerper([(-11.35, Z0), (-2.15, Z0), (-2.15, -2.9), (-11.35, -2.9)], UK, FT, P_)
    koerper([(-27.85, -10.8), (-16.92, -10.8), (-16.92, -14.1), (-27.85, -14.1)], UK, H(29.4), P_, True)
    koerper([(-2.15, Z0), (.46, Z0), (.45, -10.92), (-2.15, -10.92)], UK, H(29.4), P_, True)
    a, b, c, e, ea = -31.32, -2.39, -11.24, -1.73, -11.77
    K1, K2 = (-6.75, FF, -6.82), (-29.0, FF, -6.82)
    for q in ([(a, FT, b), (ea, FT, b), K1, K2], [(a, FT, c), (a, FT, b), K2], [(e, FT, c), (a, FT, c), K2, K1], [(e, FT, Z0), (e, FT, c), K1, (-6.75, FF, Z0)], [(ea, FT, b), (ea, FT, Z0), (-6.75, FF, Z0), K1]):
        g.dach(ZI, q, **d)
    koerper(quadrat(-4.5, 6.5, .42, .62), H(41.5), H(44.6), 'ZiegelSchlot')
    return g
