"""Dinglingerhaus an der Frauenstraße (gelb, dreigeschossiger Erker mit Reliefs) und Frauenstraße 5 mit Torbogen.

Grundriss LoD2, Achsen und Höhen aus entzerrten Schrägfotos, Dächer nach dem Oberflächenmodell.
"""
from vilib import *
from vilib import _r

OX, OZ, OY = 669.0, -55.0, 0.0
INFO = {"file": "quartier6_e.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .06,
        "notes": "Dinglingerhaus Frauenstraße und Frauenstraße 5: Grundriss LoD2, Gliederung aus entzerrten Schrägfotos, Dächer nach dem Oberflächenmodell."}
ANSICHTEN = {}
E_ = ortsnetz(OX, OZ)
WS, GE, GC, FH = 'PutzKur', 'PutzLand', 'PutzHell', 'RahmenGrau'
FD, F5 = Wand([E_(punkt(SW, KS, 21.3)), E_(KS)]), Wand([E_(KS), E_(F35)])
TD, T5 = 15.3, 13.4
PD = Profil((-.30, 19.70), (1.40, 24.40), (2.50, 24.90), (6.70, 28.20), (11.0, 25.40), (13.2, 24.60), (TD, 20.40))
P5 = Profil((-.30, 19.55), (1.50, 23.70), (4.50, 25.75), (10.8, 25.50), (T5, 20.0))


def holztor(g, w, s, br, y1, st, d=-.34, n=2, ys=.30):
    """zweiflügeliges Holztor im Stichbogen, darüber verglastes Oberlicht"""
    o = Op(s, br, -.4, y1 - st, 'seg', st)
    g.fenster(w, o, .38, frame=None, mat=WS, glas=None, sill=False, **KP)
    tuer(g, w, s, br - .02, ys, 2.72, d, n, 3, 'TuerHolz')
    g.box(w, o.a, o.b, 2.70, 2.86, d - .04, d + .10, 'TuerHolz', faces='ftb', **N0)
    g.raum = 3
    g.fenster(w, Op(s, br, 2.86, y1 - st, 'seg', st), -d, frame=None, mat='TuerHolz', cols=6, rows=1, bar=.04, rahmen=.07, glas='GlasHaus', holz='TuerHolz', sill=False, **N0)
    g.raum = 0
    g.box(w, o.a, o.b, -.5, ys, -.40, .02, 'SteinHell', faces='ft', **N0)
    return o


def dingling(g):
    w = FD
    og = ((5.60, 7.90), (9.80, 12.0), (13.50, 15.30), (16.70, 18.0))
    ops = [fenster(g, w, s, 1.10, y0, y1, 0, 'glatt', FH, 3, WS, .21, spal=2, reihen=(2, 2) if y1 - y0 > 1.5 else (1, 2), quer=.60, tief=.17) for s in (1.70, 6.72) for y0, y1 in og]
    m = 4.28
    ops.append(fenster(g, w, m, 1.45, 17.0, 18.05, 0, 'ohne', FH, 3, WS, spal=2, reihen=(1, 1), quer=.7, tief=.17))
    lochwand(g, w, 0, w.L, 4.6, 18.6, ops, mat=GE, **KW)
    for a, e in ((0, .92), (w.L - .92, w.L)):
        eckquader(g, w, a, e, 4.82, 18.50, .56, WS, vor=.035)
    gurt(g, w, .92, w.L - .92, 9.10, 0, WS, .38, .10)
    # Erker: drei Geschosse, im Brüstungsfeld Putten mit Kartusche, darüber Rankenwerk
    e3 = [dict(u=4.86, o=9.42, f0=5.95, f1=8.25, br=2.22, art='bogen', ges=(.56, .30), kap=8.62),
          dict(u=9.42, o=13.62, f0=10.30, f1=12.40, br=2.22, art='bogen', ges=(.72, .30), kap=12.62, zier=('ta_ranke', 9.62, 10.08, 1.5)),
          dict(u=13.62, o=17.28, f0=14.12, f1=16.02, br=2.22, art='bogen', ges=(.58, .30), kap=16.40)]
    erkerkasten(g, w, m, 2.90, .72, e3, WS, WS, FH, .30)
    f = Wand([w.xz(m - 1.45, .72), w.xz(m + 1.45, .72)])
    if not lmlib.FLACH:
        zier(g, f, 'ta_kart_muschel', 1.45, 5.12, 5.74, .015, .8, WS)
        for q, k in ((-1, 'sc_knabe_a'), (1, 'sc_knabe_b')):
            figur(g, k, f, 1.45 + q * .56, 5.12, .01, .60, WS)
            figur(g, 'ta_muschel', f, 1.45 + q * .52, 9.70, .01, .34, WS)
    dockenbruest(g, w, m, 2.36, .62, 17.30, .46, WS, 8, .14)
    erkerplatte(g, w, m, 2.94, .72, 4.36, 4.92, .62, WS)
    # Erdgeschoss
    lad = [bogenladen(g, w, 1.62, 2.12, 3.62, .30, FH, n=3, yk=2.90, rahmen=WS, rb=0, tuer=1),
           bogenladen(g, w, m + .12, 1.36, 3.56, .22, FH, n=2, yk=2.90, rahmen=WS, rb=0, tuer=0)]
    lad.append(holztor(g, w, 6.98, 2.0, 3.62, .30))
    lochwand(g, w, 0, w.L, -.8, 4.62, lad, mat=WS, **KW)
    sockel(g, w, 0, w.L, lad, y=.76, rand=0)
    for x in (m - 1.10, m + 1.32):                                 # Pfeiler unter der Erkerplatte
        g.sweep(WS, [(x - .24, 0), (x + .24, 0)], [(0, -.6), (.36, -.6), (.36, .66), (.30, .76), (.26, .84), (.26, 3.96), (.34, 4.06), (.44, 4.22), (.46, 4.38), (0, 4.40)], w=w, caps=True, **KP)
    for o in lad:
        flaeche(g, w, o.c - .17, o.c + .17, 3.60, 4.24, 0, .11, KP, 'flrtb', WS)
    gurt(g, w, 0, w.L, 4.80, 0, WS, .40, .16)
    traufe(g, w, 0, w.L, 19.68, 0, WS, 1.12, .46)
    rohr(g, w, w.L - .10, .5, 18.9, .10, .05)
    dach(g, w, .16, w.L - .16, PD, 'BiberNeu')
    for x in (.12, w.L - .12):
        brandwand(g, w, x, PD, .22, .20, WS, 'Zink', 8.0)
    for s in (1.65, 3.30, 4.92, 6.62):
        giebelgaube(g, w, s, .04, 20.56, .98, 1.34, 1.9, WS, FH, 'Zink', .22, .34, 2)
    for s in (2.42, 4.13, 5.85):
        giebelgaube(g, w, s, -.62, 22.42, .98, 1.18, 1.9, WS, FH, 'Zink', .20, .34, 2)
    for s in (1.6, 4.1, 6.6):                                      # Dachflächenfenster der Hofseite
        t = 9.0
        y = 28.2 - (t - 6.7) * 2.8 / 4.3
        P = [_r(w, s + a, y + b * .651 + .07, -t + b) for a, b in ((-.45, -.6), (.45, -.6), (.45, .6), (-.45, .6))]
        poly(g, 'GlasDach', P, **N0)
    hofwand(g, [innen(w, w.L, TD - .15), innen(w, 0, TD - .15)], .1, 20.6, [(1.3, 3.2), (5.6, 7.6), (9.8, 11.8), (13.5, 15.1), (16.7, 18.2)], WS, 2.6, 1.15)
    seitenwand(g, w, 0, PD, WS, -1, 17.0)
    seitenwand(g, w, w.L, PD, WS, 1, 19.0)
    kasten(g, [w.xz(0), w.xz(w.L), innen(w, w.L, TD), innen(w, 0, TD)], -.4, 22.0)
    kasten(g, [w.xz(m - 1.45, 0), w.xz(m - 1.45, .72), w.xz(m + 1.45, .72), w.xz(m + 1.45, 0)], 4.4, 17.7)


def haus5(g):
    w, m = F5, 2.92
    XS = (1.09, 4.75)
    og = ((6.40, 8.30), (10.20, 11.95), (13.75, 15.30), (17.05, 18.20))
    ops = [fenster(g, w, s, .85, y0, y1, 0, 'glatt', HW, 3, WS, .17, spal=2, reihen=(2, 2) if y1 - y0 > 1.3 else (1, 2), quer=.60, tief=.17) for s in XS for y0, y1 in og]
    ops.append(fenster(g, w, m, 1.30, 17.32, 18.25, 0, 'ohne', HW, 3, WS, spal=2, reihen=(1, 1), quer=.7, tief=.17))
    lochwand(g, w, 0, w.L, 4.6, 18.7, ops, mat=GC, **KW)
    for y, h in ((5.35, .45), (9.40, .40), (12.95, .35), (16.20, .50)):
        for a, e in ((0, m - 1.25), (m + 1.25, w.L)):
            gurt(g, w, a, e, y, 0, WS, h, .12)
    for x in (.19, w.L - .19):                                     # Randpilaster mit Kapitell
        flaeche(g, w, x - .17, x + .17, 5.35, 8.62, 0, .05, KP, 'flrt', WS)
        zier(g, w, 'jo_palmette', x, 8.22, 8.58, .05, .34, WS)
        for y0, y1 in ((9.40, 12.60), (12.95, 15.70), (16.20, 18.55)):
            flaeche(g, w, x - .17, x + .17, y0, y1, 0, .04, KP, 'flrt', WS)
    for s in XS:                                                   # Keilsteine unter den Gurten
        for y in (8.52, 12.14, 15.44):
            flaeche(g, w, s - .13, s + .13, y, y + .46, 0, .08, KP, 'flrb', WS)
        for y0, y1 in ((5.52, 6.16), (9.52, 9.98), (13.06, 13.52)):
            flaeche(g, w, s - .46, s + .46, y0, y1, 0, .025, KP, 'flrtb', WS)
    g3 = [dict(u=5.30, o=9.42, f0=6.25, f1=8.18, br=1.86, art='bogen', seite=.33, ges=(.42, .22), kap=8.86, zier=('ta_ranke', 5.52, 5.94, 1.3), fries=('ta_kart_muschel', 8.24, 8.96, 1.2)),
          dict(u=9.42, o=12.98, f0=10.15, f1=11.90, br=1.86, art='bogen', seite=.33, ges=(.38, .20), kap=12.52, fries=('ta_kart_muschel', 11.94, 12.58, 1.1), feld=(9.56, 9.98, 1.7)),
          dict(u=12.98, o=16.92, f0=13.72, f1=15.36, br=1.86, art='bogen', seite=.33, ges=(.52, .26), kap=16.0, fries=('ta_kart_muschel', 15.42, 16.18, 1.2), feld=(13.12, 13.56, 1.7))]
    erkerkasten(g, w, m, 2.50, .55, g3, WS, WS, HW, .30, True)
    dockenbruest(g, w, m, 2.34, .56, 16.94, .86, WS, 7, .16)
    erkerplatte(g, w, m, 2.56, .55, 4.52, 5.36, .28, WS)
    o = holztor(g, w, m, 3.0, 3.92, .62, ys=.38)
    S = np.linspace(o.a, o.b, 11)
    g.sweep(WS, [(o.a, -.4)] + [(float(x), float(y)) for x, y in zip(S, o.hi(S))] + [(o.b, -.4)], [(.24, 0), (.24, .06), (.17, .07), (.16, .035), (.02, .03), (0, 0), (0, -.03)], w=w, plane='v', caps=False, **KG)
    lochwand(g, w, 0, w.L, -.8, 4.62, [o], mat=GC, **KW)
    sockel(g, w, 0, w.L, [o], y=.84, rand=.24)
    volutenkonsole_(g, w, m)
    gurt(g, w, 0, m - 1.0, 4.80, 0, WS, .24, .12)
    gurt(g, w, m + 1.0, w.L, 4.80, 0, WS, .24, .12)
    for x in (.62, w.L - .62):
        spiegelrahmen(g, w, x, .62, 1.2, 4.20, WS, .07)
    traufe(g, w, 0, w.L, 19.55, 0, WS, .95, .42)
    dach(g, w, .02, w.L - .02, P5, 'BiberNeu')
    # breiter Dachkasten mit drei Fenstern, dahinter zwei Bogengauben
    a, e, y1, d = 1.40, 5.36, 21.50, .22
    fo = []
    for i in range(3):
        fo.append(fenster(g, w, a + (e - a) * (i + .5) / 3, .92, 19.98, 21.05, d, 'ohne', HW, 3, WS, spal=2, reihen=(1, 1), quer=.66, tief=.14))
    g.panel(w, a, e, 19.55, y1, fo, d, WS, **KP)
    tb = P5.t(y1) + .1
    for q, x in ((-1, a), (1, e)):
        g.poly(WS, [_r(w, x, 19.55, d), _r(w, x, y1, d), _r(w, x, y1, -tb), _r(w, x, 19.55, -tb)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KW)
    L = Wand([w.xz(a, -tb), w.xz(a, d), w.xz(e, d), w.xz(e, -tb)])
    zugleiste(g, 'Zink', L, 0, L.L, 0, [(0, y1 - .10), (.12, y1 - .06), (.16, y1 + .04), (0, y1 + .06)], False, **N0)
    g.poly('Zink', [_r(w, a, y1 + .05, d), _r(w, e, y1 + .05, d), _r(w, e, y1 + .10, -tb), _r(w, a, y1 + .10, -tb)], n=(0, 1, 0), **N0)
    for s in (2.2, 4.4):
        bogengaube(g, w, s, -.98, 22.0, .86, 1.62, 2.0, .20, .16, WS, HW, 'Zink', False, .22, 0, 2)
    hofwand(g, [innen(w, w.L, T5 - .15), innen(w, 0, T5 - .15)], .1, 20.2, [(1.3, 3.2), (6.2, 8.1), (10.1, 11.9), (13.7, 15.3), (16.9, 18.2)], WS, 2.6, 1.05)
    kasten(g, [w.xz(0), w.xz(w.L), innen(w, w.L, T5), innen(w, 0, T5)], -.4, 21.0)
    kasten(g, [w.xz(m - 1.25, 0), w.xz(m - 1.25, .55), w.xz(m + 1.25, .55), w.xz(m + 1.25, 0)], 4.6, 17.7)


def volutenkonsole_(g, w, s):
    """Schlussstein des Torbogens als Volute unter der Erkerplatte"""
    from johanneum import volutenkonsole
    volutenkonsole(g, w, s, 3.72, 4.54, .36, .34, 0, WS, KP)


def bau():
    g = Geo()
    dingling(g)
    haus5(g)
    return g


def strahler():
    return []
