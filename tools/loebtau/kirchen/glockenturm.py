"""Glockenturm der Hoffnungskirche Dresden-Löbtau im Garten östlich der Kirche: verputzter Unterbau, offenes Fachwerkgitter mit Glockenstuhl, Zeltdach.

Fehlt im Stadtmodell. Lage aus DOM1 und Luftbild (±0,3 m), Maße aus zwei gemeinsam gelösten Fotokameras, Traufe und Spitze aus DOM1.
Rahmen: Turmmitte, x nach Osten, z nach Süden (Türseite), y über 23,9. Zahl und Lage der Glocken nach den Fotos, Größen geschätzt.
"""
from putzbau import *

INFO = {"file": "glockenturm.glb", "x": -2501.6, "z": 1310.7, "y": 23.9, "yaw": 3.992, "teilhoehe": 40.0, "zelle": 40.0, "boden": -.1, "glied": .08,
        "notes": "Glockenturm der Hoffnungskirche Löbtau: Putzunterbau, offenes Balkengitter, Glocken, Zeltdach"}
PT, HO = 'PutzTurm', 'BalkenTurm'
R, G, B, HK, HG, HT, HP = 2.45, 2.15, 1.90, 3.65, 3.95, 10.62, 13.2
W = dict(ash=0, age=.4)


def balken(g, a, b, br, ho, mat=HO):
    """Kantholz zwischen zwei Punkten gleicher Höhe oder lotrecht; br waagerecht quer, ho in der anderen Querrichtung"""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    q = np.array([1.0, 0, 0]) if abs(d[1]) > .9 else np.cross(d, [0, 1.0, 0]) / np.linalg.norm(np.cross(d, [0, 1.0, 0]))
    o = np.cross(q, d)
    e = [(q * s * br + o * t * ho) / 2 for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        u, v = e[i], e[(i + 1) % 4]
        g.poly(mat, [a + u, a + v, b + v, b + u], n=(u + v), ash=0, age=.35)
    for p, n in ((a, -d), (b, d)):
        g.poly(mat, [p + x for x in e], n=n, ash=0, age=.5)


def glocke(g, x, y, z, r):
    """Glocke mit Schlagring, y = Unterkante, r = Radius am Schlagring"""
    P = [(r * .93, y + .02 * r), (r, y), (r * .97, y + .16 * r), (r * .76, y + .48 * r), (r * .63, y + .95 * r), (r * .56, y + 1.35 * r), (r * .48, y + 1.52 * r), (r * .15, y + 1.60 * r), (0, y + 1.61 * r)]
    g.lathe('Bronze', (x, z), P, 18, ash=0, age=.3)
    g.lathe('Bronze', (x, z), [(0, y + 1.3 * r), (r * .42, y + 1.25 * r), (r * .66, y + .48 * r), (r * .88, y + .12 * r), (r * .93, y + .02 * r)], 18, ash=0, age=.7)
    g.tube('Eisen', [(x, y + 1.2 * r, z), (x, y - .06, z)], .035, 6, ash=0, age=.4)
    g.box(Wand([(x - r * .9, z), (x + r * .9, z)]), 0, r * 1.8, y + 1.62 * r, y + 1.62 * r + .16, -.08, .08, 'Eisen', faces='flrtb', ash=0, age=.4)
    g.rect(Wand([(x + r * .9, z), (x - r * .9, z)]), 0, r * 1.8, y + 1.62 * r, y + 1.62 * r + .16, .08, 'Eisen', ash=0, age=.4)


def bau():
    g = Geo()
    for i, w in enumerate(seiten(quadrat(0, 0, B, B))):
        s0 = w.L / 2
        nx, nz = w.n[0]
        ops = []
        if nz > .9:                                          # Südseite: Rundbogentür mit zwei Stufen
            o = Op(s0 + .05, .86, .16, 1.87, 'arch', n=10)
            ops.append(o)
            g.fenster(w, o, dep=.30, mat=PT, glas='TuerHoffnung', holz=None, ash=0, age=.5)
            g.box(w, s0 - .55, s0 + .65, -1, .16, 0, .55, 'Beton', faces='flrt', **W)
            g.box(w, s0 - .1, s0 + 1.1, -1, .05, .45, .95, 'Beton', faces='flrt', **W)
            if not lmlib.GROB:
                g.box(w, s0 + .38, s0 + .42, 1.10, 1.24, -.30, -.26, 'Eisen', faces='flrtb', **W)
        elif nx > .9:                                        # Ostseite: schmales Fenster
            ops.append(fenster(g, w, s0 + .05, 2.05, 2.86, .36, PT, cols=1, rows=2, dep=.12, rahmen=.05))
        g.panel(w, 0, w.L, -1, HK, ops, 0, PT, **W)
        for x in (-1.72, -.60, .60, 1.72):                   # Kragsteine unter der Schwelle
            g.box(w, s0 + x - .12, s0 + x + .12, HK - .36, HK, -.05, .30, 'Beton', faces='flrb', ash=0, age=.45)
    q = lambda r: quadrat(0, 0, r, r)
    g.sweep('BlechDunkel', q(G), [(-.25, HK), (.16, HK), (.18, HK + .05), (.18, HK + .10), (.05, HK + .16)], closed=True, ash=0, age=.4)
    g.sweep(HO, q(G), [(.05, HK + .12), (.05, HG), (-.18, HG)], closed=True, ash=0, age=.4)
    g.poly('BlechDunkel', [(x, HG - .02, z) for x, z in q(G - .1)], n=(0, 1, 0), ash=0, age=.6)
    # Gitter: fünf Felder je Seite, sieben Riegellagen
    o = HT - .36
    P = [(-2.05 + i * .82) for i in range(6)]
    c = 2.05
    lagen = [HG + .82 + i * .88 for i in range(7)]
    for i, x in enumerate(P):
        for z in (-c, c):
            balken(g, (x, HG, z), (x, o, z), .17, .19)
            if 0 < i < 5:
                balken(g, (z, HG, x), (z, o, x), .19, .17)
    for y in lagen:
        if y > o - .3:
            continue
        for z in (-c, c):
            balken(g, (-c, y, z), (c, y, z), .10, .12)
            balken(g, (z, y, -c), (z, y, c), .10, .12)
    g.sweep(HO, q(c), [(-.12, o), (.12, o), (.12, o + .26), (.40, HT - .06), (R - c, HT - .06)], closed=True, ash=0, age=.45)
    g.poly(HO, [(x, o + .05, z) for x, z in q(c)], n=(0, -1, 0), ash=0, age=.8)
    # Glockenstuhl aus Stahl mit vier Glocken
    gr, g.grp = g.grp, 'nah'
    for x in (-1.25, 1.25):
        for z in (-1.0, 1.0):
            balken(g, (x, HG, z), (x, 9.1, z), .10, .10, 'EisenGrau')
        for y in (6.65, 9.1):
            balken(g, (x, y, -1.05), (x, y, 1.05), .10, .12, 'EisenGrau')
        for a, b in ((HG, 6.6), (6.7, 9.05)):
            g.tube('EisenGrau', [(x, a, -1.0), (x, b, 1.0)], .035, 5, **W)
            g.tube('EisenGrau', [(x, a, 1.0), (x, b, -1.0)], .035, 5, **W)
    for y in (6.65, 9.1):
        for z in (-1.0, 1.0):
            balken(g, (-1.25, y, z), (1.25, y, z), .10, .12, 'EisenGrau')
    g.grp = gr
    for x, y, z, r in ((.45, 5.35, .15, .68), (-.80, 5.60, -.1, .46), (.52, 7.95, .1, .50), (-.62, 8.05, .0, .40)):
        glocke(g, x, y, z, r)
        balken(g, (x, y + 1.62 * r + .20, -1.0), (x, y + 1.62 * r + .20, 1.0), .09, .10, 'EisenGrau')
    walm(g, -R, R, -R, R, HT, HP, -.02, .02, 0, fuss=.55, steig=.72, first=True)
    g.sweep('BlechDunkel', q(R), [(-.06, HT - .10), (.02, HT - .10), (.02, HT + .02)], closed=True, ash=0, age=.4)
    g.tube('Eisen', [(0, HP, 0), (0, HP + .75, 0)], .018, 5, **W)
    g.lathe('Zink', (0, 0), [(.16, HP - .12), (.12, HP + .06), (.03, HP + .16)], 8, **W)
    if not lmlib.GROB:
        g.kol(q(B), -1, HK)
        g.kol(q(c + .1), HK, HT)
    return g


def umriss():
    g = Geo()
    k = dict(ash=0, age=.4)
    for w in seiten(quadrat(0, 0, B, B)):
        g.rect(w, 0, w.L, -1, HK, 0, PT, **k)
    for i in range(6):
        x = -2.05 + i * .82
        for z in (-2.05, 2.05):
            for a, b in (((x, z), 'x'), ((z, x), 'z')):
                u = Wand([(a[0] - .09, a[1]), (a[0] + .09, a[1])] if b == 'x' else [(a[0], a[1] + .09), (a[0], a[1] - .09)])
                g.rect(u, 0, u.L, HG - .3, HT - .3, 0, HO, **k)
                v = Wand([p for p in ([(a[0] + .09, a[1]), (a[0] - .09, a[1])] if b == 'x' else [(a[0], a[1] - .09), (a[0], a[1] + .09)])])
                g.rect(v, 0, v.L, HG - .3, HT - .3, 0, HO, **k)
    for j in range(7):
        for w in seiten(quadrat(0, 0, 2.05, 2.05)):
            g.rect(w, 0, w.L, HG + .76 + j * .88, HG + .88 + j * .88, 0, HO, **k)
    for w in seiten(quadrat(0, 0, 2.1, 2.1)):
        g.rect(w, 0, w.L, HK, HG, 0, HO, **k)
        g.rect(w, 0, w.L, HT - .36, HT, 0, HO, **k)
    for x, y, z, r in ((.45, 5.35, .15, .68), (.52, 7.95, .1, .50), (-.7, 5.6, -.1, .46)):
        g.lathe('Bronze', (x, z), [(r, y), (r * .6, y + r), (.05, y + 1.6 * r)], 7, **k)
    alt, lmlib.GROB = lmlib.GROB, .3
    walm(g, -R, R, -R, R, HT, HP, -.02, .02, 0, ash=0, age=.35)
    lmlib.GROB = alt
    return g
