"""Landhaus (Stadtmuseum), Teil 1: Straßenfront mit Säulenvorbau und Giebel, Ostseite, Mansarddach der Flügel.

Die Gartenseite mit dem Mitteltrakt steht in landhaus_garten.py, die gemeinsamen Bauglieder in landhauslib.py.
"""
from landhauslib import *
from landhauslib import _r
from akademielib import schrift
from johanneum import volutenkonsole
from kanzleihaus import first, wandlaterne

INFO = {"file": "landhaus.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 24.0, "boden": .4,
        "notes": "Landhaus, Straßenfront, Ostseite und Dach: Grundriss LoD2, Achsen und Höhen aus fünf gemeinsam gelösten Fotos."}
SF, OF, WF = Wand([E_(AO, BS), E_(AW, BS)]), Wand([E_(AO, 0), E_(AO, BS)]), Wand([E_(AW, BS), E_(AW, 0)])
SM = AO                                                            # Wandkoordinate der Mitte an der Straße
RIS, RT, P0 = 8.80, .36, .12                                       # halbe Breite und Tiefe des Risalits, Vorsprung der Pilaster
SX = (11.375, 14.585, 17.56, 20.54, 23.515, 26.50, 29.44)          # Fensterachsen je Flügel, von der Mitte aus
PX = (9.65, 13.10, 16.07, 19.05, 22.03, 25.00, 28.00, 30.88)       # Pilaster
CX = (2.30, 5.15, 8.17)                                            # Säulen
FX = (3.78, 6.76)                                                  # Fensterachsen im Risalit neben der Mitte
VD, VK = 1.40, 1.86                                                # Säulenachse und Stirn des Gebälks vor der Straßenfront
S2, S1, SE, SM_ = (14.72, 16.52), (9.85, 12.92), (1.42, 3.70), (5.42, 7.84)      # Straßenfenster
ANSICHTEN = {
    'foto20': ((908.6, 1.9, 33.6), (900.5, 10.5, 44.2), 88, (75, 42)), 'foto3': ((957.9, 2.4, 66.4), (900, 8.0, 54), 52, (150, 40)), 'foto51': ((1006, 2.1, 83.6), (912, 11, 66), 26, (165, 35)),
    'foto9': ((921.0, 2.0, 45.5), (902, 9.0, 45.5), 72, (70, 40)), 'portikus': ((914, 2.2, 44), (902.5, 5.5, 46.5), 66, (70, 40)), 'fenster': ((925, 9.5, 52), (917, 11.0, 57.4), 62, (75, 40)),
    'giebel': ((909, 18, 32), (900.3, 20.6, 44), 50, (75, 40)), 'kapitell': ((917, 15.5, 46), (909.5, 16.3, 51.5), 46, (75, 40)), 'eg': ((922, 2.0, 54.0), (914, 3.6, 55.2), 72, (75, 40)),
    'luft': ((945, 48, 20), (893, 12, 52), 50, (120, 45)), 'luft_w': ((862, 46, 4), (893, 12, 52), 50, (120, 45)), 'gaube': ((932, 22, 86), (919, 21.5, 70), 40, (165, 40)), 'ost': ((944, 5, 88), (920, 10, 71), 60, (165, 40)),
}


def sa(a):
    return SM - a


# ---------------------------------------------------------------- Flügel an der Straße
def sockelstein(g, w, s0, s1, ops, d, y1=1.42, vor=.10):
    """Sockel aus dunklem Sandstein mit Kellerfenstern, oben abgeschrägt"""
    g.panel(w, s0, s1, FUSS, y1, ops, d + vor, STR, **KS)
    g.sweep(STR, [(s0, d), (s1, d)], [(vor, y1 - .001), (0, y1 + .05)], w=w, **KS)
    wangen(g, w, s0, s1, FUSS, y1, d, d + vor, STR, faces='lr', **KS)


def kellerfenster(g, w, s, br, y0, y1, d):
    o = Op(s, br, y0, y1)
    g.raum = 2
    g.fenster(w, o, .24, d=d, frame=None, mat=STR, cols=1, rows=1, bar=.02, rahmen=.03, glas='GlasHaus', holz='Eisen', **KS)
    g.raum = 0
    gitter_(g, w, o, d - .06, .14)
    return o


def strassenfluegel(g, q):
    """ein Flügel der Straßenfront, q = 1 Osten, -1 Westen"""
    w = SF
    X = [sa(q * a) for a in SX]
    s0, s1 = sorted((sa(q * RIS), sa(q * (AO if q > 0 else -AW))))
    eg = [fen_l(g, w, s, SE, 0, 'seg', 1.30, .20, fas=.16, vorn=.06, raum=0) for s in X]
    me = [fen_l(g, w, s, SM_, 0, 'seg', 1.30, .18, fas=.16, vorn=.05, raum=0) for s in X]
    for o in eg:
        gitter_(g, w, o, .03, .16)
    ke = [kellerfenster(g, w, s, .95, .52, .92, .10) for s in X]
    lochwand(g, w, s0, s1, 1.40, 8.60, eg + me, d=0, mat=CR, **KW)
    sockelstein(g, w, s0, s1, ke, 0)
    o1 = [fen_l(g, w, s, S1, 0, br=1.30, raum=5, fas=.17, vorn=.05, reihen=(3, 2)) for s in X]
    o2 = [fen_l(g, w, s, S2, 0, br=1.30, raum=0, fas=.16, vorn=.05, reihen=(2, 2), kaempfer=.52) for s in X]
    lochwand(g, w, s0, s1, 8.90, 16.90, o1 + o2, d=0, mat=GE, **KW)
    # genutete Pfeiler zwischen den Fensterfeldern
    E = [s0] + [e for s in sorted(X) for e in (s - .99, s + .99)] + [s1]
    for a, b in zip(E[::2], E[1::2]):
        quader(g, w, a, b, 1.47, 8.32, 14, 0, .06, (a < .01, 0))
    flaeche(g, w, s0 - (.06 if s0 < .01 else 0), s1, 8.32, 8.60, 0, .06, KW, 'flrb', CR)
    for i, s in enumerate(X):
        o = eg[i]
        bogendach(g, w, s, .92, 4.16, 4.42, .20, 0)                 # flache Segmentverdachung über dem vergitterten Fenster
        flaeche(g, w, s - .82, s + .82, 3.98, 4.12, 0, .035, KP, 'flrtb', CR)
        flaeche(g, w, s - .90, s + .90, 5.22, 5.36, 0, .07, KG, 'flrtb', CR)      # Sohlbank
        flaeche(g, w, s - .80, s + .80, 4.62, 5.20, 0, .025, KP, 'flrtb', CR)
        keil(g, w, s, 7.86, 8.30, .34, .24, 0, .08)
        # Obergeschosse
        mitte = i == 3
        spiegel_(g, w, s, 1.42, 9.06, 9.60, 0)
        flaeche(g, w, s - .87, s + .87, 12.99, 13.42, 0, .03, KP, 'flrtb', CR)
        if mitte:
            verdachung(g, w, s, 1.98, 13.44, 13.70, .30, 0)
            P = [(s - 1.02, 13.72), (s, 14.24), (s + 1.02, 13.72)]
            g.sweep(CR, P, [(.10, 0), (.10, .32), (.05, .30), (.02, .24), (-.03, .22), (-.05, .10), (-.09, .06), (-.09, 0)], w=w, plane='v', caps=True, **KG)
            g.poly(CR, [_r(w, x, y, .05) for x, y in ((s - .99, 13.70), (s, 14.20), (s + .99, 13.70))], n=(w.n[0][0], 0, w.n[0][1]), **KP)
            verdachung(g, w, s, 1.90, 14.50, 14.70, .26, 0)
            for e in (-1, 1):
                volutenkonsole(g, w, s + e * .74, 14.06, 14.51, .17, .20, 0, CR, KP)
        else:
            verdachung(g, w, s, 1.84, 13.42, 13.66, .24, 0)
            spiegel_(g, w, s, 1.46, 13.88, 14.42, 0)
        flaeche(g, w, s - .87, s + .87, 14.55 if not mitte else 14.70, 14.66 if not mitte else 14.72, 0, .06, KP, 'flrtb', CR)
    # Pilasterreihe mit Postamenten
    for a in PX:
        s, wd = sa(q * a), .84
        flaeche(g, w, s - .50, s + .50, 8.93, 10.42, 0, P0 + .05, KW, 'flr', CR)
        g.sweep(CR, [(s - .50, 0), (s - .50, P0 + .05), (s + .50, P0 + .05), (s + .50, 0)], [(0, 10.36), (.03, 10.40), (.05, 10.48), (.05, 10.54), (-.05, 10.58)], w=w, **KG)
        ionisch(g, w, s, wd, P0, 10.56, 16.84)


# ---------------------------------------------------------------- Risalit
def risalit(g):
    w, d = SF, RT
    s0, s1 = sa(RIS), sa(-RIS)
    A = [0.0] + [q * a for a in FX for q in (-1, 1)]
    # Erdgeschoss hinter den Säulen: vergitterte Fenster, darüber Rundfenster
    eg, au = [], []
    for a in A[1:]:
        s = sa(a)
        o = fen_l(g, w, s, (1.30, 4.02), d, 'seg', 1.36, .20, fas=.18, vorn=.06, raum=0)
        gitter_(g, w, o, d + .03, .16)
        eg.append(o)
        keil(g, w, s, 4.02, 4.46, .34, .24, d, .09)
        verdachung(g, w, s, 2.06, 4.52, 4.82, .22, d)
        r = .72
        g.raum = 5
        k = Op(s, 2 * r, 6.12 - r, 6.12 + r, 'oval', n=26)
        g.fenster(w, k, .26, d=d, frame=[(.30, 0), (.30, .05), (.24, .07), (.10, .07), (.07, .045), (0, .03)], mat=CR, cols=2, rows=2, bar=.045, rahmen=.055, glas='GlasHaus', holz=HF, **KP)
        g.raum = 0
        vor, g.grp = g.grp, 'nah'
        z = d - .24
        I = Op(s, .62, 6.12 - .31, 6.12 + .31, 'oval', n=16)
        g.sweep(HF, I.contour(), [(.013, z), (.013, z + .03), (-.013, z + .03), (-.013, z)], w=w, plane='v', closed=True, **N0)
        for t in range(4):
            c, e = math.cos(math.pi / 4 + t * math.pi / 2), math.sin(math.pi / 4 + t * math.pi / 2)
            g.tube(HF, [_r(w, s + u * c, 6.12 + u * e, z + .015) for u in (.31, r)], .013, 4, **N0)
        g.grp = vor
        au.append(k)
        # geschweifter Fuß unter dem Rundfenster
        P = [(s - .96, 4.86), (s - .80, 4.98), (s - .74, 5.20), (s - .78, 5.44)]
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            g.poly(CR, [_r(w, x, y, d + .045) for x, y in ((x0, y0), (x1, y1), (2 * s - x1, y1), (2 * s - x0, y0))], n=(w.n[0][0], 0, w.n[0][1]), **KP)
        for e in (-1, 1):
            g.sweep(CR, [(s + e * (x - s), y) for x, y in (P if e > 0 else P[::-1])], [(0, d), (0, d + .045)], w=w, plane='v', **KP)
        keil(g, w, s, 6.96, 7.18, .30, .22, d, .09)
    br, ys, r = 2.82, 4.80, 1.41
    t = Op(SM, br, FUSS, ys, 'arch', n=22)
    g.fenster(w, t, .55, d=d, frame=[(.44, 0), (.44, .10), (.38, .12), (.30, .075), (.16, .075), (.13, .05), (0, .05)], mat=CR, glas=None, holz=None, **KP)
    kf = [kellerfenster(g, w, sa(a), 1.0, .50, .88, d + .10) for a in A[1:]]
    for a, b in ((s0, t.a - .30), (t.a - .30, t.b + .30), (t.b + .30, s1)):      # Tor und Fensterachsen getrennt lochen, ihre Höhen überschneiden sich
        lochwand(g, w, a, b, 1.40, 7.30, [ab(o, 1.40) for o in eg + au + [t] if a < o.c < b], d=d, mat=GE, **KW)
    for a, b in ((s0, s0 + .5), (s1 - .5, s1)):                   # neben dem Architrav des Portikus bleibt die Kante sonst 13 cm breit offen
        g.rect(w, a, b, 7.28, 8.7, d, CR, **KW)
    for a, b in ((s0, t.a - .44), (t.b + .44, s1)):
        sockelstein(g, w, a, b, [k for k in kf if a < k.c < b], d, 1.20, .08)
        g.rect(w, a, b, 1.18, 1.42, d, GE, **KW)
    portaltuer(g, w, SM, br, FUSS + .10, ys, d - .50, 'TuerRot')
    g.box(w, t.a, t.b, FUSS, FUSS + .11, d - .55, d + .04, 'Granit', faces='ft', **N0)
    for e in (-1, 1):                                              # Kämpfer und Portalpfeiler
        s = SM + e * (r + .22)
        g.sweep(CR, [(s - .24, d), (s - .24, d + .10), (s + .24, d + .10), (s + .24, d)], [(0, 4.52), (.03, 4.56), (.04, 4.64), (.11, 4.70), (.12, 4.80), (0, 4.84)], w=w, **KG)
        flaeche(g, w, s - .22, s + .22, FUSS, 1.0, d, d + .14, KT, 'flrt', CR)
    # großer Scheitelstein als Doppelvolute
    volutenkonsole(g, w, SM, 6.16, 7.24, .74, .62, d, CR, KG)
    x, z = w.xz(SM, d + .36)
    g.leaf((x, 6.42, z), (w.n[0][0], 0, w.n[0][1]), (0, 1, 0), .62, .46, .24, CR, nu=3, nv=5, **KP)
    for a in CX:                                                   # Wandpfeiler hinter den Säulen
        for q in (-1, 1):
            s = sa(q * a)
            flaeche(g, w, s - .43, s + .43, 1.88, 6.70, d, d + .16, KW, 'flr', CR)
            pf = [(s - .43, d), (s - .43, d + .16), (s + .43, d + .16), (s + .43, d)]
            g.sweep(CR, pf, [(.07, 1.88), (.07, 2.00), (.03, 2.06), (.04, 2.12), (0, 2.18)], w=w, **KP)
            g.sweep(CR, pf, [(0, 6.56), (.03, 6.60), (.0, 6.66), (0, 6.86), (.04, 6.90), (.09, 7.02), (.10, 7.12), (.10, 7.24)], w=w, **KG)
    # erstes Obergeschoss: Bogenfenster unter Segmentgiebeln
    og = []
    for a in A:
        s, m = sa(a), a == 0
        br = 1.64 if m else 1.48
        o = bogenfen(g, w, s, br, 9.16, 13.50, d, fas=.19, reihen=5)
        og.append(o)
        if m:
            for e in (-1, 1):
                flaeche(g, w, *sorted((s + e * 1.06, s + e * 1.40)), 9.0, 13.02, d, d + .05, KP, 'flr', CR)
                volutenkonsole(g, w, s + e * 1.23, 12.96, 13.72, .28, .26, d, CR, KP)
            bogendach(g, w, s, 1.16, 13.74, 14.34, .34, d, .34)
        else:
            bogendach(g, w, s, 1.09, 13.72, 14.34, .28, d)
            for e in (-1, 1):
                flaeche(g, w, *sorted((s + e * .96, s + e * 1.06)), 12.98, 13.66, d, d + .045, KP, 'flrb', CR)
        volutenkonsole(g, w, s, 13.52, 14.10, .26, .20, d, CR, KP)
        # zweites Obergeschoss: Stichbogenfenster auf Konsolbank
        u = fen_l(g, w, s, (14.86, 16.62), d, 'seg', 1.34, .20, fas=.17, vorn=.055, raum=5, reihen=(2, 2), kaempfer=.50, bank=False)
        og.append(u)
        verdachung(g, w, s, 2.34 if m else 1.94, 14.60, 14.82, .24, d)
        for e in (-1, 1):
            if not m:
                volutenkonsole(g, w, s + e * .72, 14.24, 14.61, .18, .16, d, CR, KP)
            else:
                flaeche(g, w, *sorted((s + e * 1.02, s + e * 1.38)), 14.84, 16.82, d, d + .05, KP, 'flr', CR)
        keil(g, w, s, 16.60, 16.86, .22, .17, d, .10)
    lochwand(g, w, s0, s1, 8.90, 16.90, og, d=d, mat=GE, **KW)
    for a in (2.30, 5.27, 8.36):
        for q in (-1, 1):
            ionisch(g, w, sa(q * a), .86, P0, 9.20, 16.84, d)
            s = sa(q * a)
            flaeche(g, w, s - .50, s + .50, 8.93, 9.21, d, d + P0 + .07, KW, 'flrt', CR)
    wangen(g, w, s0, s1, FUSS, 8.60, 0, d, CR, faces='lr', **KW)
    wangen(g, w, s0, s1, 8.60, 16.90, 0, d, GE, faces='lr', **KW)


def portaltuer(g, w, s, br, y0, ys, z, mat, rund=True):
    """zweiflügeliges Bogentor: Kassetten, geschweifter Kämpfer, Oberlicht mit Mittelkreis und Speichen"""
    r = br / 2
    yk = ys - .10
    # Kämpfer hängt in der Mitte durch, das Rundfenster steht darauf
    X = np.linspace(-r, r, 17)
    K = yk + .02 - .30 * np.cos(X / r * math.pi / 2) ** 2
    g.between(w, s + X, np.full(17, y0), K + .02, z, mat, **N0)
    g.raum = 2
    o = Op(s, br, yk, ys, 'arch', n=24)
    ss = s + X
    g.between(w, ss, K, o.hi(ss), z + .02, 'GlasHaus', **N0)
    g.raum = 0
    g.sweep(mat, [(float(a), float(b)) for a, b in zip(ss, K)], [(.07, z), (.07, z + .10), (.03, z + .13), (-.05, z + .13), (-.10, z + .08), (-.10, z)], w=w, plane='v', **N0)
    g.sweep(mat, [(s + r * math.cos(a), ys + r * math.sin(a)) for a in np.linspace(math.pi, 0, 25)], [(0, z + .10), (-.09, z + .10), (-.09, z + .02)], w=w, plane='v', **N0)
    rc, yc = r * .60, ys + r * .33
    vor, g.grp = g.grp, 'nah'
    for R, b in ((rc, .045), (rc * .52, .018), (rc * .20, .016)):
        g.sweep(mat, [(s + R * math.cos(a), yc + R * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 29)[:-1]][::-1], [(b, z + .02), (b, z + .08), (-b, z + .08), (-b, z + .02)], w=w, plane='v', closed=True, **N0)
    for i in range(12):
        a = i * math.pi / 6
        g.tube(mat, [_r(w, s + e * math.cos(a), yc + e * math.sin(a), z + .04) for e in ((rc * .20 if i % 3 == 0 else rc * .52), rc)], .012, 4, **N0)
    for e in (-1, 1):                                              # Zwickelstäbe
        for a in (.35, .75):
            b = math.pi / 2 - e * (math.pi / 2 - a)
            g.tube(mat, [_r(w, s + rc * math.cos(b) * .98, yc + rc * math.sin(b) * .60, z + .04), _r(w, s + r * .95 * math.cos(b), ys + r * .95 * math.sin(b), z + .04)], .013, 4, **N0)
    g.grp = vor
    H = ys - y0
    for e in (-1, 1):
        a, b = sorted((s + e * .13, s + e * (r - .13)))
        xm = (a + b) / 2
        for u, v in ((.10, .24), (.27, .66)):
            ku.fuellung(g, w, [(a, y0 + H * u - .22), (a, y0 + H * v), (b, y0 + H * v), (b, y0 + H * u - .22)], z, mat)
        kt = lambda x: float(np.interp(x - s, X, K)) - .16
        Q = np.linspace(a, b, 5)
        ku.fuellung(g, w, [(a, y0 + H * .70)] + [(float(x), kt(x)) for x in Q] + [(b, y0 + H * .70)], z, mat)
        ym = y0 + H * .80
        g.sweep(mat, [(xm + .15 * math.cos(t), ym + .19 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 15)[:-1]][::-1], [(.035, z + .05), (.02, z + .10), (-.02, z + .10), (-.035, z + .05)], w=w, plane='v', closed=True, **N0)      # Kranz
        yq = y0 + H * .56
        for k in range(4):                                         # hängender Zierrat auf der Hauptfüllung
            g.scheibe(w, xm, yq - .16 * k, [(.075 - .012 * k, z + .05), (.05, z + .10), (0, z + .11)], 8, mat, sq=(1, 1.3), **N0)
        g.scheibe(w, s + e * .30, y0 + H * .255, [(.055, z + .02), (.05, z + .06), (.02, z + .09), (0, z + .10)], 9, 'Messing', **N0)
    g.box(w, s - .055, s + .055, y0, float(K.min()) - .06, z, z + .11, mat, faces='flr', **N0)


# ---------------------------------------------------------------- Säulenvorbau
def portikus(g):
    w = SF
    a1 = CX[-1] + .50
    for a in CX:
        for q in (-1, 1):
            s = sa(q * a)
            P = [w.xz(s - .60, RT), w.xz(s - .60, VK + .16), w.xz(s + .60, VK + .16), w.xz(s + .60, RT)]
            g.sweep(STR, P, [(.03, FUSS), (.03, .92), (.0, .95), (0, 1.86)], **KS)
            g.poly(STR, [(x, 1.86, z) for x, z in P], n=(0, 1, 0), **KS)
            toskana(g, w, s, VD, .50, 1.86, 7.20)
    # Gebälk: Architrav, Fries mit Inschrift, weit ausladendes Gesims
    s0, s1 = sa(a1), sa(-a1)
    P = [(s0, RT), (s0, VK), (s1, VK), (s1, RT)]
    g.sweep(CR, P, [(0, 7.20), (0, 7.42), (.03, 7.43), (.03, 7.62), (.07, 7.66), (.08, 7.72), (.0, 7.74), (0, 8.26), (.05, 8.28), (.09, 8.38), (.16, 8.44), (.42, 8.47), (.44, 8.66), (.48, 8.69), (.54, 8.78), (.64, 8.86), (.66, 8.93), (0, 8.97)], w=w, **KG)
    g.poly(CR, [(x, 7.20, z) for x, z in [w.xz(*p) for p in P]], n=(0, -1, 0), age=.36, ash=0)
    g.poly('Granit', [(x, 8.965, z) for x, z in [w.xz(*p) for p in P]], n=(0, 1, 0), **N0)
    g.sweep('RohrBraun', [(s0 - .67, RT - .30), (s0 - .67, VK + .67), (s1 + .67, VK + .67), (s1 + .67, RT - .30)], [(0, 8.93), (.02, 8.93), (.02, 8.965), (-.60, 8.985)], w=w, **N0)
    schrift(g, w, SM, 7.86, .27, 'CVRIA . ORDD . SAX . FRID . AVG . EL . P . P . FAC . CVRAV . MDCCLXXV', VK + .012, 'Gold', .15, .245)
    # Balustrade: gedrehte Docken aus Sandstein zwischen verputzten Pfosten
    y, h, dk = 8.97, .92, .30
    e = VK - .06
    KB = dict(age=.55, ash=0)
    Z = sorted([sa(q * a) for a in CX for q in (-1, 1)])
    for s in Z:
        g.pfosten(w, s, .86, y, h, dk + .10, e - dk / 2, CR, age=.42, ash=0)
    for a, b in zip(Z, Z[1:]):
        g.balustrade(w, a + .43, b - .43, y, h - .02, dk, e - dk / 2, .205, STR, .078, **KB)
    for q in (-1, 1):
        s = SM - q * (a1 - .20)
        r = Wand([w.xz(s, RT), w.xz(s, e - .32)]) if q > 0 else Wand([w.xz(s, e - .32), w.xz(s, RT)])
        g.balustrade(r, .0, r.L, y, h - .02, dk, 0, .205, STR, .078, **KB)
    for s in (SM - 1.6, SM - 6.6, SM + 1.7, SM + 6.6):              # Strahler unter dem Gebälk und an der Brüstung
        g.box(w, s - .07, s + .07, 6.98, 7.20, VD - .75, VD - .60, 'EisenHell', faces='flrb', **N0)


# ---------------------------------------------------------------- Gebälk, Giebel
def zahnschnitt(g, w, s0, s1, y0, y1, d, aus=.12, step=.198, br=.118):
    vor, g.grp = g.grp, 'nah'
    n = max(1, int(round((s1 - s0) / step)))
    for i in range(n):
        s = s0 + (s1 - s0) * (i + .5) / n
        g.box(w, s - br / 2, s + br / 2, y0, y1, d, d + aus, CR, faces='flrb', **KP)
    g.grp = vor


def gebaelk(g):
    w = SF
    s0, s1 = sa(RIS + .04), sa(-RIS - .04)
    P = [(0, P0), (s0, P0), (s0, RT + P0), (s1, RT + P0), (s1, P0), (w.L, P0)]
    PR = [(-P0, 16.84), (.03, 16.84), (.03, 17.02), (.06, 17.03), (.06, 17.22), (.09, 17.23), (.09, 17.32), (.14, 17.37), (.15, 17.43), (0, 17.45), (0, 17.82), (.05, 17.84), (.06, 17.88), (.05, 17.90), (.05, 18.10)]
    g.sweep(CR, P, PR, w=w, caps=True, **KG)
    zahnschnitt(g, w, .05, s0 - .30, 17.90, 18.06, P0 + .05)
    zahnschnitt(g, w, s0 - .02, s1 + .02, 17.90, 18.06, RT + P0 + .05)
    zahnschnitt(g, w, s1 + .30, w.L - .02, 17.90, 18.06, P0 + .05)
    # Eckstücke: das Straßengebälk kehrt an der Ostseite kurz um
    g.sweep(CR, [OF.xz(OF.L - .55, 0), OF.xz(OF.L - .55, P0), OF.xz(OF.L, P0)], PR, caps=True, **KG)


def giebel(g):
    w, d = SF, RT + P0
    b, yb, yt = RIS + .62, 18.86, 22.42
    f = (yt - yb) / b
    P = [(SM - b, yb), (SM, yt), (SM + b, yb)]
    k = math.hypot(1, f)
    g.sweep(CR, P, [(.62, d - .3), (.62, d + .58), (.56, d + .56), (.48, d + .48), (.44, d + .40), (.28, d + .40), (.26, d + .35), (.24, d + .18), (.16, d + .12), (.14, d + .06), (0, d + .05), (-.04, d + .02), (-.04, d - .06)], w=w, plane='v', caps=True, **KG)
    g.sweep('RohrBraun', P, [(.625, d - .3), (.645, d - .3), (.645, d + .60), (.61, d + .60)], w=w, plane='v', caps=True, **N0)
    vor, g.grp = g.grp, 'nah'
    n = int(b * k / .205)
    for q in (-1, 1):
        for i in range(2, n - 1):                                  # Zahnschnitt steigt mit dem Gesims
            s = SM + q * b * (i + .5) / n
            t = .059
            ya, yb_ = yt - abs(s - t - SM) * f, yt - abs(s + t - SM) * f
            V = [(s - t, ya + .02), (s - t, ya + .14 * k), (s + t, yb_ + .14 * k), (s + t, yb_ + .02)]
            g.sweep(CR, V, [(0, d), (0, d + .16)], w=w, plane='v', closed=True, smooth=False, **KP)
            g.poly(CR, [_r(w, x, y_, d + .16) for x, y_ in V], n=(w.n[0][0], 0, w.n[0][1]), **KP)
    g.grp = vor
    ym = 20.30
    o = Op(SM, 1.06, ym - .62, ym + .62, 'oval', n=26)
    g.raum = 2
    g.fenster(w, o, .36, d=d - .05, frame=[(.27, 0), (.27, .06), (.20, .09), (.14, .06), (.04, .06), (0, .03)], mat=CR, cols=2, rows=2, bar=.045, rahmen=.05, glas='GlasHaus', holz=HF, **KP)
    g.raum = 0
    # Giebelfeld: gelbe Fläche mit heller Randleiste
    e = d - .05
    x1 = lambda y: max(0.0, (yt - y) / f)
    nn = (w.n[0][0], 0, w.n[0][1])
    ys = np.concatenate([[yb - .02], np.linspace(ym - .62, ym + .62, 13), [yt]])
    for u, v in zip(ys, ys[1:]):
        for q in (-1, 1):
            iu, iv = o.half(u) if abs(u - ym) < .62 else 0, o.half(v) if abs(v - ym) < .62 else 0
            g.poly(GE, [_r(w, SM + x, y, e) for x, y in ((q * iu, u), (q * x1(u), u), (q * x1(v), v), (q * iv, v))][:4 if v < yt else 3], n=nn, **KW)
    for q in (-1, 1):
        t = [(SM + q * (b - .15), yb + .02), (SM + q * .0, yt - .02)]
        t = t if q < 0 else t[::-1]
        g.sweep(CR, t, [(-.18, e), (-.18, e + .03), (0, e + .03)], w=w, plane='v', **KP)
    g.box(w, SM - b + .4, SM + b - .4, yb - .02, yb + .16, e, e + .035, CR, faces='ft', **KP)
    keil(g, w, SM, ym + .84, ym + 1.12, .30, .22, e, .16)
    x, z = w.xz(SM, e + .01)
    g.fig('lh_giebel', x, ym - .08, z, w.yaw(SM), 1.0, CR)
    # Schieferdach bis in die Mansarde
    for q in (-1, 1):
        s = SM + q * (b + .02)
        y0, y1 = yb + .60 * k * .98, yt + .62 * k
        dl = lambda y: md(min(y, 22.94))
        N = 5
        L = [(s + (SM - s) * i / N, y0 + (y1 - y0) * i / N) for i in range(N + 1)]
        for (sa_, ya), (sb_, yb_) in zip(L, L[1:]):
            P4 = [_r(w, sa_, ya, d + .60), _r(w, sb_, yb_, d + .60), _r(w, sb_, yb_, dl(yb_) - .4), _r(w, sa_, ya, dl(ya) - .4)]
            g.dach('Schiefer', P4, age=.35, ash=1)
    first_blech(g, _r(w, SM, yt + .62 * k + .02, d + .60), _r(w, SM, yt + .62 * k + .02, -2.4))


def first_blech(g, a, b, mat='Zink', r=.05):
    g.tube(mat, [a, b], r, 6, **N0)


# ---------------------------------------------------------------- Ostseite, Westgiebel
def ostseite(g):
    w = OF
    X = (2.38, 5.54, 8.69, 11.91, 15.16)
    eg, me, o1, o2, ke = [], [], [], [], []
    for i, s in enumerate(X):
        if i == 2:
            continue
        o = fen_l(g, w, s, EG, 0, 'seg', BR, .20, raum=0)
        gitter_(g, w, o, -.04, .16)
        eg.append(o)
        me.append(fen_l(g, w, s, ME, 0, 'seg', BR, .20, raum=0))
        o1.append(fen_l(g, w, s, OG1, 0, raum=5))
        o2.append(fen_l(g, w, s, OG2, 0, raum=0))
        k = Op(s, 1.18, .66, .92)
        g.fenster(w, k, .2, d=.03, frame=None, mat=CR, glas='GlasHaus', cols=1, rows=1, rahmen=.03, holz='Eisen', **KT)
        gitter_(g, w, k, .0, .12)
        ke.append(k)
        fluegelzier(g, w, s, False)
    # Mittelachse: Fluchttüren aus dunklem Holz, sie führen auf die Podeste der Außentreppe
    s = X[2]
    T = [(1.66, .42, 3.88, 'seg'), (1.34, 4.84, 7.92, 'seg'), (1.34, 9.06, 12.94, 'rect'), (1.34, 13.94, 17.22, 'rect')]
    tn = []
    for br, y0, y1, k in T:
        rise = .20 if k == 'seg' else None
        o = Op(s, br, y0, y1 - (rise or 0), k, rise)
        g.fenster(w, o, .20, frame=[(.15, 0), (.15, .05), (.02, .05), (0, .03)], mat=CR, glas=None, holz=None, **KP)
        ss = o.ss(.3)
        g.between(w, ss, np.full(len(ss), y0), o.hi(ss), -.18, 'TuerGrau', **N0)
        g.box(w, s - .035, s + .035, y0, o.top - .02, -.18, -.13, 'TuerGrau', faces='flr', **N0)
        for q in (-1, 1):
            a, b = sorted((s + q * .10, s + q * (br / 2 - .08)))
            for u, v in ((.06, .46), (.50, .93)):
                ku_rahmen(g, w, a, b, y0 + (y1 - y0) * u, y0 + (y1 - y0) * v, -.18, .05, .035, 'TuerGrau', N0)
        tn.append(o)
    fluegelzier(g, w, s, True, tuer=True)
    s0, s1 = 0, w.L
    # Türen reichen über die Bänder der Nachbarfenster: links und rechts der Mittelachse getrennt lochen
    m0, m1 = s - 1.45, s + 1.45
    for a, b, f in ((s0, m0, lambda o: o.c < s - 1), (m1, s1, lambda o: o.c > s + 1), (m0, m1, lambda o: abs(o.c - s) < 1)):
        A = [o for o in ke + eg + me + tn[:2] if f(o)]
        B = [o for o in o1 + o2 + tn[2:] if f(o)]
        lochwand(g, w, a, b, FUSS, 8.60, A, d=0, mat=CR, **KW)
        lochwand(g, w, a, b, 8.90, 18.10, B, d=0, mat=GE, **KW)
    nutung(g, w, X, s0, s1, (0, 0), s)
    schrift(g, w, .75, 3.10, .13, 'MUSEUM', .08, 'Messing', .16, .3)


def fluegelzier(g, w, s, mitte, tuer=False, d=0.0):
    """Putzspiegel der Obergeschosse an Garten- und Ostseite; die mittlere Achse trägt eine helle Rahmung mit Verdachung und Muschel"""
    b = BR / 2 + .15
    if mitte:
        for q in (-1, 1):
            flaeche(g, w, *sorted((s + q * (b + .0), s + q * 1.12)), 9.0, 18.08, d, d + .055, KP, 'flr', CR)
        flaeche(g, w, s - b, s + b, 17.37, 18.08, d, d + .055, KP, 'fb', CR)
        flaeche(g, w, s - b, s + b, 13.09, 14.64 if not tuer else 13.80, d, d + .055, KP, 'ftb', CR)
        if not tuer:
            verdachung(g, w, s, 2.34, 14.12, 14.36, .24, d + .02)
            ku_rahmen(g, w, s - b, s + b, 13.36, 14.02, d + .055, .05, .025)
            flaeche(g, w, s - b, s + b, 9.0, 9.76, d, d + .055, KP, 'f', CR)
            spiegel_(g, w, s, 1.40, 9.12, 9.56, d + .055)
        keil(g, w, s, 12.98, 13.34, .28, .20, d + .055, .09)
        if not tuer:
            x, z = w.xz(s, d + .05)
            g.fig('lh_muschel', x, 17.40, z, w.yaw(s), 1.0, CR)
    else:
        flaeche(g, w, s - .72, s + .72, 17.62, 17.95, d, d + .03, KP, 'flrtb', CR)
        ohrenfeld(g, w, s, 1.62, 13.38, 14.46, d)
        spiegel_(g, w, s, 1.44, 9.12, 9.56, d)


def nutung(g, w, X, s0, s1, ecke, ohne=None, d=0.0, y0=1.34):
    """feine Lagerfugen im Sockelgeschoss der Garten- und Ostseite; über den Stichbögen Fächerfugen"""
    vor, g.grp = g.grp, 'nah'
    KN = dict(age=.62, ash=0)
    Y = np.arange(y0 + .50, 8.5, .505)
    f = .018
    for y in Y:
        E = [s0]
        for s in sorted(X):
            for u, v, b in ((EG[0] - .1, EG[1] + .16, .84), (ME[0] - .1, 8.42, .84)):
                if u < y < v:
                    E += [s - b, s + b]
        E.append(s1)
        for a, b in zip(E[::2], E[1::2]):
            if b - a > .08:
                g.box(w, a, b, y - f / 2, y + f / 2, d, d + .003, 'PutzDunkel', faces='f', **KN)
    for s in X:                                                    # Keilfugen über dem Fenster des Halbgeschosses
        for t in (-.62, -.33, .33, .62):
            P = [(s + t * .92, 8.06), (s + t * 1.35, 8.46)]
            q = np.array([P[1][0] - P[0][0], P[1][1] - P[0][1]])
            q = np.array([-q[1], q[0]]) / np.linalg.norm(q) * f / 2
            g.poly('PutzDunkel', [_r(w, x + e * q[0], y + e * q[1], d + .003) for (x, y), e in ((P[0], -1), (P[1], -1), (P[1], 1), (P[0], 1))], n=(w.n[0][0], 0, w.n[0][1]), **KN)
    g.grp = vor


def westgiebel(g):
    """Brandwand über dem Dach des Nachbarhauses und das kurze freie Stück zur Straße"""
    w = WF
    g.rect(w, 0, w.L, FUSS, 8.60, 0, CR, **KW)
    g.rect(w, 0, w.L, 8.60, 18.10, 0, GE, **KW)


# ---------------------------------------------------------------- Dach der Flügel
def mansarde(g):
    A0, A1, B1, B0 = AW, AO, 0.0, BS
    R = lambda e: [(A1 + e, B1 + e), (A1 + e, B0 - e), (A0 - e, B0 - e), (A0 - e, B1 + e)]
    D, Y = MA
    al = .34
    fl = [(e, y) for e, y in zip(D, Y)]
    for (e, y), (f, z) in zip(fl, fl[1:]):
        m = 1 if abs(f - e) < .8 else 3
        P, Q = R(e), R(f)
        for i in range(3):                                         # Ost, Straße, West
            patch(g, h_(*P[i], y), h_(*P[i + 1], y), h_(*Q[i], z), h_(*Q[i + 1], z), m=m, alt=al)
        for q in (-1, 1):                                          # Gartenseite nur neben dem Mitteltrakt
            pa, qa = (P[3], Q[3]) if q < 0 else (P[0], Q[0])
            u, v = h_(q * 9.6, B1 + e, y), h_(q * 9.6, B1 + f, z)
            patch(g, h_(*pa, y), u, h_(*qa, z), v, m=m, alt=al)
    # Traufe: Rinne vor dem weißen Gesims
    d0 = MA[0][0]
    c = [E_(*p) for p in R(0)]
    ring = lambda P: g.sweep('RohrBraun', [E_(*p) for p in P], [(.50, 18.84), (.62, 18.84), (.68, 18.90), (.69, 18.99), (.66, 18.99), (.62, 18.92), (.50, 18.92)], caps=True, **N0)
    ring([(16.6, 0), (AO, 0), (AO, BS), (RIS + .95, BS)])
    ring([(-RIS - .95, BS), (AW, BS), (AW, 0), (-16.6, 0)])
    # weißes Gesims am Knick
    e = -2.25
    K = R(e)
    knickgesims(g, [(9.6, e), K[0], K[1], K[2], K[3], (-9.6, e)], caps=True)
    # Oberdach
    (e, y), (f, z) = KNICK, FIRST
    P = R(e)
    k0, k1 = h_(A0 - f, (B0 + B1) / 2, z), h_(A1 + f, (B0 + B1) / 2, z)
    pts = [h_(*p, y) for p in P]
    patch(g, pts[1], pts[2], k1, k0, m=6, alt=al)
    patch(g, pts[3], pts[0], k0, k1, m=6, alt=al)
    patch(g, pts[0], pts[1], k1, k1, m=6, n=4, alt=al)
    patch(g, pts[2], pts[3], k0, k0, m=6, n=4, alt=al)
    up = lambda p, d=.02: (p[0], p[1] + d, p[2])
    first(g, up(k0), up(k1))
    for p, k in zip(pts, (k1, k1, k0, k0)):
        first(g, up(p), up(k))
    lo = [(D[i], Y[i]) for i in range(4)]
    for i in range(4):
        for (e0, y0), (e1, y1) in zip(lo, lo[1:]):
            first(g, up(h_(*R(e0)[i], y0)), up(h_(*R(e1)[i], y1)))
    # Schneefang über dem Knick
    q = -2.45
    yq = y + (e - q) * (z - y) / (e - f)
    S = R(q)
    for a, b in ((S[0], S[1]), (S[1], S[2]), (S[2], S[3]), (S[3], (-10.6, q)), ((10.6, q), S[0])):
        fang(g, h_(*a, yq), h_(*b, yq))


def gauben(g):
    D = -.62
    for q in (-1, 1):
        for i in (1, 3, 5):
            gaube_l(g, SF, sa(q * SX[i]), D, knauf=i == 3)
        ovalgaube(g, SF, sa(q * 10.35), -.40, 19.10, 1.3, False, .92)
        for a in (24.6, 19.2, 13.8, 8.4, 2.9):
            rundgaube(g, SF, sa(q * a), -2.95, 24.30)
    for i, s in enumerate((5.54, 8.69, 11.91)):
        gaube_l(g, OF, s, D, knauf=i == 1)
    rundgaube(g, OF, 8.66, -2.95, 24.30)
    W = Wand([E_(AW, BS), E_(AW, 0)])
    rundgaube(g, W, 9.2, -2.95, 24.30)


def hauptgesimse(g):
    """Gurt und Kranzgesims der Flügel; der Mitteltrakt hat eigene"""
    P = [(15.78, 0), (AO, 0), (AO, BS), (RIS, BS), (RIS, BS - RT), (-RIS, BS - RT), (-RIS, BS), (AW, BS), (AW, 0), (-15.78, 0)]
    Q = [E_(*p) for p in P]
    g.sweep(CR, Q, KRANZ, caps=True, **KG)
    for q in (Q[:4], Q[6:]):
        g.sweep(CR, q, GURT, caps=True, **KG)
        g.sweep('RohrBraun', q, [(.0, 8.985), (.26, 8.925), (.27, 8.94), (0, 9.01)], **N0)
    for q in (Q[:3], [Q[7], Q[8], Q[9]]):
        g.sweep(CR, q, FRIES, caps=True, **KG)


def rohre(g):
    for q in (-1, 1):
        s = sa(q * (RIS + .14))
        x = [_r(SF, s, 18.85, .60), _r(SF, s, 18.0, .56), _r(SF, s, 17.3, .24), _r(SF, s, 9.2, .16), _r(SF, s, 8.7, .42), _r(SF, s, 8.2, .16), _r(SF, s, .5, .16)]
        g.tube('RohrBraun', x, .062, 7, **N0)
    for w, s in ((SF, .10), (OF, .16)):
        x = [_r(w, s, 18.85, .60), _r(w, s, 18.05, .50), _r(w, s, 17.5, .30), _r(w, s, 9.2, .30), _r(w, s, 8.75, .40), _r(w, s, 8.3, .24), _r(w, s, .5, .24)]
        g.tube('RohrBraun', x, .062, 7, **N0)
    vor, g.grp = g.grp, 'nah'
    for w, s, d in ((SF, sa(RIS + .14), .16), (SF, sa(-RIS - .14), .16), (SF, .10, .24), (OF, .16, .24)):
        for y in (1.9, 4.2, 6.6, 10.5, 13.0, 15.6):
            g.lathe('RohrBraun', w.xz(s, d if y < 8.5 or w is SF and s > 1 else .30), [(.078, y), (.078, y + .05)], 7, **N0)
    g.grp = vor


def kollision(g):
    g.kol([E_(AO, 0), E_(AO, BS), E_(RIS, BS), E_(RIS, BS - RT), E_(-RIS, BS - RT), E_(-RIS, BS), E_(AW, BS), E_(AW, 0)], -.5, 18.9)
    for a in CX:
        for q in (-1, 1):
            s = sa(q * a)
            g.kol([SF.xz(s - .62, RT), SF.xz(s - .62, VK + .18), SF.xz(s + .62, VK + .18), SF.xz(s + .62, RT)], -.5, 7.2)
    a = CX[-1] + 1.1
    g.kol([SF.xz(sa(a), RT), SF.xz(sa(a), VK + .6), SF.xz(sa(-a), VK + .6), SF.xz(sa(-a), RT)], 7.2, 8.97)
    e = -2.2
    g.kol([E_(AO + e, e), E_(AO + e, BS - e), E_(AW - e, BS - e), E_(AW - e, e)], 18.9, 26.0)


TEILE = (lambda g: strassenfluegel(g, 1), lambda g: strassenfluegel(g, -1), risalit, portikus, gebaelk, giebel, ostseite, westgiebel, mansarde, gauben, hauptgesimse, rohre, kollision)


def bau():
    g = Geo()
    for f in TEILE:
        f(g)
    return g


def strahler():
    """Nachts leuchten die kleinen Strahler unter dem Gebälk des Vorbaus"""
    out = []
    for o in (-6.6, -1.6, 1.7, 6.6):
        x, z = SF.xz(SM + o, VD - .7)
        out.append(((x, 6.9, z), 70))
    return out
