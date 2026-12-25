"""Die beiden Flügel der Gläsernen Manufaktur mit dem Riegel an der Straße. Der Bau ist an der Diagonale z = -x gespiegelt, deshalb
beschreibt dieses Modul den Nordflügel in (u, v) = (x, z); für den Südflügel gilt (u, v) = (-z, -x).

Gemessen: Glasreihen, Scheibenbreiten, Oberlichtband mit Kuppeln, Felder der Blechwand über den Flügeln (Luftbild 2024), Treppenhäuser an
den Enden. Angenommen: Räume und Technik hinter dem Glas, Lage der Wagen im Riegel, Sockel an der Südostseite."""
from vwlib import *

UW = -140.46                               # Westwand des Nordflügels
UE = -147.96                               # Ende des Riegels
VS = 60.49                                 # Südwand
LICHT = (-124.3, 26.5, 45.0)               # Oberlichtband: Westgiebel, beide Längswände
TRAUFE, FIRST = 26.65, 27.90
HALLE_V = 51.4                             # hier beginnt das höhere Hallendach
GRUND = -2.6


class Fl:
    def __init__(self, g, sued):
        self.g, self.s = g, sued

    def p(self, u, v):
        return (-v, -u) if self.s else (u, v)

    def wand(self, a, b):
        """a -> b liest sich im Nordflügel von außen von links nach rechts; gespiegelt dreht sich die Reihenfolge um"""
        a, b = self.p(*a), self.p(*b)
        return Wand([b, a] if self.s else [a, b])

    def lauf(self, w, s0, s1):
        """Abschnitt in Laufmetern ab dem Punkt a"""
        return (w.L - s1, w.L - s0) if self.s else (s0, s1)

    def feld(self, u0, u1, v0, v1):
        return (-v1, -v0, -u1, -u0) if self.s else (u0, u1, v0, v1)

    def flaeche(self, mat, u0, u1, v0, v1, y, oben=True, weite=3.0, **k):
        flaeche(self.g, mat, *self.feld(u0, u1, v0, v1), y, oben, weite, **k)

    def boden(self, u0, u1, v0, v1, y, **k):
        boden(self.g, *self.feld(u0, u1, v0, v1), y, **k)

    def quader(self, mat, u0, u1, v0, v1, y0, y1, **k):
        quader(self.g, mat, *self.feld(u0, u1, v0, v1), y0, y1, **k)

    def balken(self, a, b, br, h, mat='VIStahl', **k):
        (x0, z0), (x1, z1) = self.p(a[0], a[2]), self.p(b[0], b[2])
        balken(self.g, (x0, a[1], z0), (x1, b[1], z1), br, h, mat, **k)

    def stange(self, a, b, r, mat='VIStahl', segs=4):
        (x0, z0), (x1, z1) = self.p(a[0], a[2]), self.p(b[0], b[2])
        stange(self.g, (x0, a[1], z0), (x1, b[1], z1), r, mat, segs)

    def stuetze(self, u, v, r, y0, y1, mat='VWeiss', segs=12):
        stuetze(self.g, *self.p(u, v), r, y0, y1, mat, segs)

    def wagen(self, u, v, y, du, dv, farbe, form=0):
        x, z = self.p(u, v)
        a, b = self.p(du, dv)
        wagen(self.g, x, y, z, math.atan2(b, a), farbe, form)


# ---------------------------------------------------------------- Riegel an der Straße
def riegel_(f):
    g = f.g
    w = f.wand((0.0, 0.0), (UE, 0.0))
    u_ende = -141.95                                            # bis hier reicht das Treppenhaus
    glasfront(g, w, 0, w.L, REIHEN_R, 2.0, fern='VGlasRiegel', qb=.09)
    we = f.wand((UE, 0.0), (UE, TIEFE))
    glasfront(g, we, 0, we.L, REIHEN_R, 2.0, fern='VGlasRiegel', qb=.12)
    wr = f.wand((UE, TIEFE), (u_ende, TIEFE))
    glasfront(g, wr, 0, wr.L, REIHEN_R, 2.0, fern='VGlasRiegel', qb=.12)
    # Blechecke zwischen Treppenhaus und Flügel, dahinter die Wand bis zum Boden
    for a, b in (((u_ende, TIEFE), (UW, TIEFE)),):
        q = f.wand(a, b)
        g.rect(q, 0, q.L, REIHEN_R[0], R_OBEN, -.02, 'VWand', dy=3.0, age=.2, ash=0)
    # Sockel bis unter das Gelände, an der Südostseite liegt die Straße tiefer
    for q in (w, we, wr):
        g.rect(q, 0, q.L, GRUND, REIHEN_R[0], .02, 'VPlinthe', age=.45, ash=0)
    # Dach mit Randblech
    f.flaeche('VDachbahn', UE + .3, -.3 if not f.s else -.3, .3, TIEFE - .1, R_OBEN - .10, weite=6.0, age=.35, ash=0)
    P = [f.p(*q) for q in ((UE, TIEFE), (UE, 0), (0, 0))]
    P = P if not f.s else P[::-1]
    # Rand: außen Glas, oben ein helles Blech
    for q in (w, we, wr):
        g.box(q, 0, q.L, R_OBEN - .02, R_OBEN + .07, -.42, .05, 'VKante', faces='ftb', age=.2, ash=0)
        wangen(g, q, 0, q.L, R_OBEN - .10, R_OBEN + .07, -.42, -.42, 'VKante', 't', **N0)
    if not lmlib.FLACH:
        for u in ((-143.4, -139.0, -110.2, -97.0, -84.3, -73.5, -65.4, -46.0, -37.8, -21.4) if not f.s else (-143.6, -139.2, -123.0, -114.9, -101.4, -85.6, -77.5, -61.2, -45.2, -37.2, -29.5, -21.4)):
            f.quader('VBlende', u - .85, u + .85, 7.6, 9.1, R_OBEN - .10, R_OBEN + .28)
            if not lmlib.GROB:
                f.quader('VKuppel', u - .74, u + .74, 7.71, 8.99, R_OBEN + .28, R_OBEN + .36)
    innenwand(f)
    if lmlib.GROB:
        return
    # Hinter dem Glas: ein Stahlregal über die ganze Länge, auf jeder Reihe ein Gitterrost, darauf fertige Wagen
    rnd = random.Random(7 if f.s else 5)
    f.quader('VIWand', u_ende, -TIEFE, TIEFE - .25, TIEFE - .2, REIHEN_R[0], R_OBEN - .3, oben=False)
    for i, y in enumerate(REIHEN_R[:-1]):
        f.flaeche('VIDunkel', u_ende, -.4, .55, TIEFE - .25, y + .02, True, 4.0)
        f.flaeche('VIUnten', u_ende, -.4, .55, TIEFE - .25, y - .16, False, 4.0)
        wv = f.wand((-.4, .55), (u_ende, .55))
        g.rect(wv, 0, wv.L, y - .16, y + .02, 0, 'VIStahl', **N0)
        # Leuchten unter jeder zweiten Decke
        if i % 2:
            for u in rasten(-6.0, -138.0, 8.0):
                f.flaeche('VILicht', u - .75, u + .75, 5.2, 5.36, y - .18, False, 9)
        if 1 <= i <= 8:
            for u in rasten(-9.0, -136.0, 5.6):
                if rnd.random() < (.30 if 2 <= i <= 6 else .12):
                    f.wagen(u + rnd.uniform(-.3, .3), 2.35, y + .02, 1.0 if rnd.random() < .5 else -1.0, 0, rnd.choice(FARBEN), int(rnd.random() < .4))
    # Stützen alle acht Meter, Auskreuzung in jedem dritten Feld
    U = rasten(-2.6, u_ende + .6, 8.0)
    for u in U:
        f.stuetze(u, 1.15, .19, REIHEN_R[0], R_OBEN - .3, 'VIHell', 12)
        f.stuetze(u, 10.6, .15, REIHEN_R[0], R_OBEN - .3, 'VIHell', 8)
    for a, b in list(zip(U[:-1], U[1:]))[::3]:
        for i in range(0, 10, 2):
            y0, y1 = REIHEN_R[i], REIHEN_R[min(i + 2, 10)] - .2
            f.stange((a, y0, 1.0), (b, y1, 1.0), .035)
            f.stange((b, y0, 1.0), (a, y1, 1.0), .035)
    treppenhaus(f, u_ende)


def treppenhaus(f, u_ende):
    """Verglastes Ende des Riegels: zweiläufige Treppe, zur Halle hin eine mattierte Wand"""
    g = f.g
    k0, k1 = u_ende + .05, -140.2
    f.quader('VMatt', u_ende, u_ende + .06, .6, TIEFE - .3, REIHEN_R[0], R_OBEN - .3, oben=False)
    g.rect(f.wand((UE + 3.6, TIEFE - .35), (u_ende, TIEFE - .35)), 0, u_ende - UE - 3.6, REIHEN_R[1], R_OBEN - .3, 0, 'VMatt', dy=3.0, **N0)
    for i in range(0, 10, 2):
        y0, ym, y1 = REIHEN_R[i], REIHEN_R[i + 1], REIHEN_R[i + 2]
        # Podeste an beiden Enden, dazwischen die Läufe
        for v0, v1, y in ((.8, 2.9, y0), (8.9, 11.0, ym)):
            f.boden(UE + .7, UE + 5.2, v0, v1, y + .02, dick=.22, mat='VIBlech', unter='VIDecke')
        for u, va, vb, ya, yb in ((UE + 1.75, 2.9, 8.9, y0, ym), (UE + 4.15, 8.9, 2.9, ym, y1)):
            if yb < R_OBEN - 1:
                lauf(f, u, va, vb, ya, yb)
    f.stuetze(UE + 1.0, 1.0, .19, REIHEN_R[0], R_OBEN - .2, 'VIHell', 14)
    f.stuetze(UE + 1.0, TIEFE - 1.0, .19, REIHEN_R[0], R_OBEN - .2, 'VIHell', 14)


def lauf(f, u, va, vb, ya, yb, br=1.5):
    """Treppenlauf quer zum Riegel: Stufen, Untersicht, Wangen und Handlauf"""
    n = 15
    h, t = (yb - ya) / n, (vb - va) / n
    for i in range(n):
        v, y = va + i * t, ya + (i + 1) * h
        a, b = sorted((v, v + t))
        f.flaeche('VIBlech', u - br / 2, u + br / 2, a, b, y, True, 9)
        w = f.wand((u - br / 2, v), (u + br / 2, v)) if t < 0 else f.wand((u + br / 2, v), (u - br / 2, v))
        f.g.rect(w, 0, w.L, y - h, y, 0, 'VIBlech', **N0)
    for q in (-1, 1):
        f.balken((u + q * br / 2, ya + .10, va), (u + q * br / 2, yb + .10, vb), .05, .34, 'VIHell', oben=True)
        f.stange((u + q * br / 2, ya + 1.0, va), (u + q * br / 2, yb + 1.0, vb), .022)
        for i in range(0, n + 1, 3):
            y, v = ya + (yb - ya) * i / n, va + (vb - va) * i / n
            f.stange((u + q * br / 2, y, v), (u + q * br / 2, y + 1.0, v), .012, segs=3)


def innenwand(f):
    """Blechwand des Riegels über den Flügeln: senkrechte Bahnen, Stöße, Lüftungsfelder, Türen"""
    g = f.g
    w = f.wand((UW, TIEFE), (-TIEFE, TIEFE))
    y0, y1 = B_OBEN - .3, R_OBEN - .10
    g.rect(w, 0, w.L, y0, y1, 0, 'VWand', age=.15, ash=0)
    g.box(w, 0, w.L, R_OBEN - .02, R_OBEN + .07, -.35, .06, 'VKante', faces='ftb', age=.2, ash=0)
    if lmlib.FLACH:
        return
    for a, b in ((29.6, 33.7), (37.6, 41.5), (49.7, 53.5), (86.4, 90.3), (109.6, 111.3)):
        s0, s1 = f.lauf(w, a, b)
        g.box(w, s0, s1, y0 + .55, y1 - .12, 0, .035, 'VLamelle', faces='flrtb', **N0)
    if lmlib.GROB:
        return
    for s in rasten(1.0, w.L - 1.0, 8.05):
        s0, s1 = f.lauf(w, s - .05, s + .05)
        g.box(w, s0, s1, y0, y1, 0, .03, 'VRahmen', faces='flr', **N0)
    for a in (54.7, 78.0, 118.0):
        s0, s1 = f.lauf(w, a, a + 1.05)
        g.box(w, s0, s1, B_OBEN - .1, B_OBEN + 2.05, 0, .05, 'VTuer', faces='flrt', **N0)
    for a in (91.0, 96.4, 101.6, 118.6, 122.8, 127.0):
        s0, s1 = f.lauf(w, a, a + .5)
        g.box(w, s0, s1, B_OBEN + 1.7, B_OBEN + 2.6, 0, .03, 'MGlasDunkel', faces='flrtb', **N0)


# ---------------------------------------------------------------- Flügel
def fluegel(f, laenge, grau, u1):
    """laenge: Länge der Südwand ab der Westecke; grau: Westwand aus bedruckten Scheiben; u1: Dach reicht bis u1"""
    g = f.g
    w = f.wand((UW, TIEFE), (UW, VS))
    if grau:
        offen = ((14, 7),)
        if lmlib.GROB:
            g.rect(w, 0, w.L, REIHEN_B[1], B_OBEN, 0, 'VGlasGrauF', **N0)
            g.rect(w, 0, w.L, REIHEN_B[0], REIHEN_B[1], -.02, 'VGlasBlock', uvo=(0, -REIHEN_B[0]), age=0, ash=himmel(w) / 4 + .05)
        else:
            glasfront(g, w, 0, w.L, REIHEN_B[1:], 2.02, mat='VGrau', lb=.05, qb=.16, offen=offen)
            a, b = f.lauf(w, 0, w.L)
            glasfront(g, w, 0, w.L, REIHEN_B[:2], 2.02, lb=.05, qb=.10, d=-.05)
            # ausgestellte Scheibe
            h0, h1 = REIHEN_B[7] + .08, REIHEN_B[8] - .08
            s = 14 * w.L / 24
            V, N = w.map(np.array([[s + .05, s + .05], [s + 1.97, s + 1.97]]), np.array([[h0, h1]] * 2), np.array([[.62, .02]] * 2), np.tile([0, .2, .98], (2, 2, 1)))
            g.grid('VGlasGrauF', V, N, np.zeros((2, 2, 2)), **N0)
            g.rect(w, s, s + 2.02, h0, h1, -.5, 'VIDunkel', **N0)
    else:
        glasfront(g, w, 0, w.L, REIHEN_B, 2.02, lb=.05, qb=.13, steg=.62)
    ws = f.wand((UW, VS), (UW + laenge, VS))
    if lmlib.GROB:
        glasfront(g, ws, 0, ws.L, REIHEN_B[2:], 2.02)
        g.rect(ws, 0, ws.L, DECK - .4, REIHEN_B[2], 0, 'VMatt', **N0)
    else:
        glasfront(g, ws, 0, ws.L, REIHEN_B[2:], 2.02, lb=.05, qb=.13, steg=.62)
        # Erdgeschoss zum Platz: mattierte Felder zwischen Lisenen
        n = int(round(ws.L / 2.02))
        for i in range(n):
            a, b = ws.L * i / n, ws.L * (i + 1) / n
            g.rect(ws, a + .035, b - .035, REIHEN_B[1] + .10, REIHEN_B[2] - .10, -.03, 'VMatt', **N0)
        for i in range(n + 1):
            a = ws.L * i / n
            g.box(ws, max(0, a - .035), min(ws.L, a + .035), DECK - .3, REIHEN_B[2], -.08, .02, 'VRahmen', faces='flr', **N0)
        g.box(ws, 0, ws.L, DECK - .3, REIHEN_B[1] + .10, -.1, .03, 'VRahmen', faces='ft', **N0)
    g.rect(w, 0, w.L, GRUND, REIHEN_B[0], .05, 'VPlinthe', age=.35, ash=0)
    if not lmlib.GROB:
        wangen(g, w, 0, w.L, REIHEN_B[0] - .1, REIHEN_B[0], -.1, .05, 'VPlinthe', 't', **N0)
    # Dach und Randblech
    y = B_OBEN - .16
    f.flaeche('VDachbahn', UW + .3, u1, TIEFE, HALLE_V, y, weite=5.0, age=.4, ash=0)
    f.flaeche('VDachbahn', UW + .3, UW + laenge, HALLE_V, VS - .3, y, weite=5.0, age=.4, ash=0)
    for q in (w, ws):
        g.box(q, 0, q.L, B_OBEN - .04, B_OBEN + .06, -.65, .06, 'VKante', faces='ftb', age=.15, ash=0)
        if not lmlib.GROB:
            wq = Wand([q.xz(q.L, -.65), q.xz(0, -.65)])
            g.rect(wq, 0, wq.L, y - .02, B_OBEN + .06, 0, 'VKante', **N0)
    if lmlib.GROB:
        return
    # Seilsicherung und Rohre auf dem Dach
    for a, b in (((UW + 1.6, TIEFE + 2), (UW + 1.6, VS - 1.6)), ((UW + 1.6, VS - 1.6), (UW + laenge, VS - 1.6))):
        f.stange((a[0], B_OBEN + .18, a[1]), (b[0], B_OBEN + .18, b[1]), .03, 'VStahl')
    raeume(f, laenge, grau)


def raeume(f, laenge, grau):
    """Montagehallen hinter dem Glas: Böden, Stützen im Achtmeterraster, Dachbinder, Leuchtbänder, Montagelinie"""
    g = f.g
    u0, v1 = UW + (.25 if grau else 1.0), VS - 1.0
    ue = UW + max(laenge, 24.2) - .2
    rnd = random.Random(3 if f.s else 9)
    Bo = BODEN_B
    for i, y in enumerate(Bo):
        f.boden(u0, ue, TIEFE + .3, v1, y + .02, dick=.42, mat='VIStein' if i == 0 else 'VIParkett', unter='VIDecke', weite=4.0)
    f.flaeche('VIDecke', u0, ue, TIEFE + .3, v1, B_OBEN - .75, False, 4.0)
    f.quader('VIWand', ue, ue + .1, TIEFE + .3, VS - .3, DECK - .4, B_OBEN - .7, oben=False)
    f.quader('VIWand', u0, ue, TIEFE + .25, TIEFE + .3, REIHEN_B[0], B_OBEN - .7, oben=False)
    U, V_ = [UW + 1.7 + 8.08 * k for k in range(3) if UW + 1.7 + 8.08 * k < ue - 1], [VS - 1.75 - 8.08 * k for k in range(6)]
    for u in U:
        for v in V_:
            f.stuetze(u, v, .27, REIHEN_B[0], B_OBEN - .75, 'VIHell', 14)
    # Binder unter dem Dach: Untergurt und Streben, nachts im Gegenlicht der Leuchten zu sehen
    for v in V_:
        f.balken((u0, B_OBEN - 2.35, v), (ue, B_OBEN - 2.35, v), .16, .16, 'VIHell')
        m = int((ue - u0) / 2.02)
        for k in range(m):
            a, b = u0 + 2.02 * k, u0 + 2.02 * (k + 1)
            ya, yb = (B_OBEN - 2.4, B_OBEN - .8) if k % 2 else (B_OBEN - .8, B_OBEN - 2.4)
            f.stange((a, ya, v), (b, yb, v), .05, 'VIHell')
    for y in (Bo[1] - .43, Bo[2] - .43, B_OBEN - .80):
        for u in rasten(u0 + 2.2, ue - 1.6, 4.0):
            for v in rasten(TIEFE + 4.0, v1 - 2.0, 5.4):
                f.flaeche('VILicht', u - .09, u + .09, v - 1.35, v + 1.35, y, False, 9)
    # Montagelinie: Wagen auf dem Schuppenband, daneben Regale und Werkbänke
    for y, vv in ((Bo[1], VS - 6.0), (Bo[2], VS - 6.4), (Bo[2], VS - 20.5)):
        for u in rasten(u0 + 3.6, ue - 3.2, 6.3):
            f.wagen(u, vv, y + .34, -1.0, 0, rnd.choice(FARBEN), 0)
        f.quader('VIBlech', u0 + 1.0, ue - .6, vv - 1.5, vv + 1.5, y + .03, y + .32)
    for i in range(26):
        y = rnd.choice(Bo)
        u, v = rnd.uniform(u0 + 2.4, ue - 2), rnd.choice((rnd.uniform(VS - 14.5, VS - 9.5), rnd.uniform(TIEFE + 3, VS - 25)))
        a, b, h = rnd.choice(((1.6, .8, .95), (.6, 1.9, 1.95), (1.2, 1.2, 1.45), (2.2, .7, 1.1)))
        f.quader(rnd.choice(('VIHell', 'VIBlech', 'VIStahl', 'VGelb')), u, u + a, v, v + b, y + .02, y + .02 + h)


def rohdach(f):
    """Oberlichtband: flach gewölbtes Dach auf einem Fensterband, runde Lichtkuppeln, auf der Diagonale auf Gehrung"""
    g = f.g
    ua, v0, v1 = LICHT
    n = 3 if lmlib.FLACH else 5 if lmlib.GROB else 12
    a0, a1 = v0 - .35, v1 + .35
    T = np.linspace(0, 1, n + 1)
    V_ = a0 + (a1 - a0) * T
    H = lambda v: TRAUFE + (FIRST - TRAUFE) * (1 - (2 * (v - a0) / (a1 - a0) - 1) ** 2)
    Un = lambda v: ua - .5 - 2.0 * (1 - (2 * (v - a0) / (a1 - a0) - 1) ** 2)      # Vordach, im Grundriss gewölbt
    m = 2 if lmlib.GROB else 14
    P, N, UV = np.zeros((m + 1, n + 1, 3)), np.zeros((m + 1, n + 1, 3)), np.zeros((m + 1, n + 1, 2))
    for i in range(m + 1):
        for j, v in enumerate(V_):
            u = Un(v) + (-v - Un(v)) * i / m
            x, z = f.p(u, v)
            P[i, j] = (x, H(v), z)
            st = -(FIRST - TRAUFE) * 4 * (2 * (v - a0) / (a1 - a0) - 1) / (a1 - a0)
            nx, nz = f.p(0.0, -st)
            nr = np.array([nx, 1.0, nz])
            N[i, j] = nr / np.linalg.norm(nr)
            UV[i, j] = (v, u)
    g.grid('VBlechdach', P, N, UV, age=.25, ash=0)
    Q = P - np.array([0, .16, 0])
    if not lmlib.FLACH:
        g.grid('VIDecke', Q, -N, UV, **N0)
        # Dachkanten
        for j in (0, n):
            R = np.stack([Q[:, j], P[:, j]], 1)
            nx, nz = f.p(0, -1 if j == 0 else 1)
            g.grid('VKante', R, np.tile([nx, 0, nz], (m + 1, 2, 1)), UV[:, :2], **N0)
        R = np.stack([Q[0], P[0]], 1)
        nx, nz = f.p(-1, 0)
        g.grid('VKante', R, np.tile([nx, 0, nz], (n + 1, 2, 1)), np.zeros((n + 1, 2, 2)), **N0)
    y0, yb = B_OBEN - .16, B_OBEN + .16
    # Fensterband zur Halle: zehn Felder zu fünf Scheiben
    w = f.wand((ua, v1), (-v1, v1))
    ri = himmel(w)
    g.box(w, 0, w.L, y0, yb, -.12, .10, 'VBlende', faces='ft', age=.3, ash=0)
    if lmlib.GROB:
        g.rect(w, 0, w.L, yb, H(v1) - .1, 0, 'VGlasBlock', uvo=(0, 3.0), age=0, ash=ri / 4 + .05)
    else:
        for i in range(50):
            a, b = w.L * i / 50, w.L * (i + 1) / 50
            g.scheibe_klar(w, a + .03, b - .03, yb, H(v1) - .14, 0, ri)
            g.box(w, a - .03, a + .03, yb, H(v1) - .1, -.06, .02, 'VRahmen', faces='flr', **N0)
        for i in range(11):
            s = min(max(w.L * i / 10, .12), w.L - .12)
            g.box(w, s - .12, s + .12, yb, H(v1) - .1, -.12, .09, 'VBlende', faces='flr', **N0)
    # Rückseite zum Riegel: geschlossene Bleche
    wr = f.wand((-v0, v0), (ua, v0))
    g.rect(wr, 0, wr.L, y0, H(v0) - .05, 0, 'VWand', age=.2, ash=0)
    # Giebel: Scheiben bis unter die Wölbung
    wg = f.wand((ua, v0), (ua, v1))
    rg = himmel(wg)
    g.box(wg, 0, wg.L, y0, yb, -.12, .10, 'VBlende', faces='ft', age=.3, ash=0)
    vs = lambda s: (v1 - s) if f.s else (v0 + s)
    if lmlib.GROB:
        g.rect(wg, 0, wg.L, yb, TRAUFE + .3, 0, 'VGlasBlock', uvo=(0, 3.0), age=0, ash=rg / 4 + .05)
    else:
        for i in range(10):
            a, b = wg.L * i / 10, wg.L * (i + 1) / 10
            vor, g.grp, g.raum = g.grp, 'glas', rg
            s = np.array([a + .03, b - .03])
            g.between(wg, s, np.full(2, yb), np.array([H(vs(q)) - .16 for q in s]), 0, 'GlasHaus', age=0, ash=0)
            g.ch.setdefault(('glas', 'GlasKlar'), []).append(g.ch[('glas', 'GlasHaus')].pop())
            del g.ch[('glas', 'GlasHaus')]
            g.grp, g.raum = vor, 0
            g.box(wg, max(0, a - .03), a + .03, yb, H(vs(a)) - .1, -.08, .03, 'VRahmen', faces='flr', **N0)
        # Boden des Lichtbands: oben offen zur Halle darunter
        f.flaeche('VIBlech', ua + .1, -v1, v0 + .1, v1 - .1, B_OBEN - .1, True, 5.0)
        for u in rasten(ua + 3, -v1 - 1, 7.9):
            f.balken((u, H(v0) - .2, v0), (u, H(v1) - .2, v1), .12, .22, 'VIHell')
            f.flaeche('VILicht', u + 3.5, u + 3.7, v0 + 6, v0 + 12, TRAUFE + .12, False, 9)
    # Lichtkuppeln in zwei Reihen
    if not lmlib.FLACH:
        for v in (30.0, 36.3):
            for k in range(12):
                u = -117.5 + 8.12 * k
                if u < -v - 2.0:
                    y = float(H(v))
                    c = f.p(u, v)
                    if lmlib.GROB:
                        g.lathe('VKuppel', c, [(1.0, y - .05), (1.0, y + .2), (.02, y + .45)], 8, **N0)
                    else:
                        g.lathe('VBlende', c, [(1.06, y - .15), (1.02, y + .20)], 16, **N0)
                        g.lathe('VKuppel', c, [(1.02, y + .20), (.86, y + .36), (.5, y + .47), (.02, y + .51)], 16, **N0)


def technik(f):
    """Rückkühler und Leitungen zwischen Riegel und Oberlichtband"""
    if lmlib.FLACH:
        return
    y = B_OBEN - .16
    u0, u1 = (-75.8, -60.8) if not f.s else (-104.0, -92.0)
    f.quader('VBlech', u0, u1, 13.2, 15.6, y + .5, y + 1.25)
    if lmlib.GROB:
        return
    n = 6
    for i in range(n):
        u = u0 + (u1 - u0) * (i + .5) / n
        c = f.p(u, 14.4)
        f.g.lathe('VBlende', c, [(.78, y + 1.25), (.78, y + 1.5), (.70, y + 1.5)], 14, **N0)
        f.g.lathe('VIDunkel', c, [(.70, y + 1.40), (.02, y + 1.40)], 14, **N0)
        for a in (.4, -.4):
            f.quader('VStahl', u + a - .04, u + a + .04, 13.3, 13.4, y, y + .5, oben=False)
            f.quader('VStahl', u + a - .04, u + a + .04, 15.4, 15.5, y, y + .5, oben=False)
    for v, r, h in ((12.9, .11, .35), (13.0, .08, .62), (17.4, .09, .22)):
        f.stange((UW + 12, y + h, v), (-34.0, y + h, v), r, 'VStahl', 6)


def lampen(f_sued, laenge):
    """Leuchten der Montagehallen und des Riegels für das gebackene Licht"""
    f = Fl(None, f_sued)
    L = []
    for y in (BODEN_B[1] - 1.0, BODEN_B[2] - 1.0, B_OBEN - 2.6):
        for u in (UW + 4.0, UW + 11.5, UW + 19.0):
            for v in np.arange(VS - 4.5, TIEFE + 3, -8.0):
                x, z = f.p(u, v)
                L.append(((x, y, z), 230.0))
    for i in (3, 5, 7, 9):
        for u in np.arange(-10.0, -140.0, -16.0):
            x, z = f.p(u, 4.6)
            L.append(((x, REIHEN_R[i] - .9, z), 110.0))
    for i in (1, 3, 5, 7, 9):
        x, z = f.p(UE + 3.0, 6.0)
        L.append(((x, REIHEN_R[i] + 1.6, z), 150.0))
    return L


def kollision(f, laenge):
    g = f.g
    def ringe(P, y0, y1):
        P = [f.p(*q) for q in P]
        g.kol(P if not f.s else P[::-1], y0, y1)
    ringe([(UE, 0), (0, 0), (0, TIEFE), (UE, TIEFE)][::-1], GRUND, R_OBEN)
    ringe([(UW, TIEFE), (UW + laenge, TIEFE), (UW + laenge, VS), (UW, VS)][::-1], GRUND, B_OBEN)
    ringe([(UW + laenge, TIEFE), (-TIEFE, TIEFE), (-TIEFE, HALLE_V), (UW + laenge, HALLE_V)][::-1], GRUND, B_OBEN)
