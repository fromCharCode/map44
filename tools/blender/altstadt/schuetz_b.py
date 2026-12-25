"""Köhlersches Haus, Frauenstraße 14 Ecke Galeriestraße: gelbes Barockhaus mit Weinbergportal, dreigeschossigem Eckerker und fünfzehnachsiger Westfront.

Grundriss LoD2, Gliederung der Westfront aus einer Frontalaufnahme, Frauenstraße aus der Kameraanpassung für das Nachbarhaus, Erker und Portal nach
Detailfotos, Dach nach dem Oberflächenmodell. Die Südseite ist ohne Foto nach dem Raster der Westfront ergänzt.
"""
from barocklib import *
from barocklib import _r
from johanneum import volutenkonsole
from coselpalais import docken
import schuetz_a as ha

OX, OZ, OY = 688.0, -24.0, 0.0
INFO = {"file": "schuetz_b.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .05,
        "notes": "Köhlersches Haus, Frauenstraße 14: Grundriss LoD2, Gliederung aus Frontalfotos, Dach nach dem Oberflächenmodell, Reliefs nach Detailfotos."}
ANSICHTEN = {}
GB, HW, GR = 'PutzGewand', 'SprosseWeiss', 'SteinHell'

E_ = lambda p: (float(p[0] - OX), float(p[1] - OZ))
B_, R_, R2, SW, SO = E_(ha._K + ha._b * 8.87), E_(ha._R), E_((683.4, -38.0)), E_((680.0, -7.5)), E_((690.6, -6.4))
QN, QE, QW, QS = Wand([B_, R_]), Wand([R_, R2]), Wand([R2, SW]), Wand([SW, SO])
EW = Wand([B_, R_, R2, SW])
XN = [1.63, 3.46, 5.15, 6.83, 8.50]
XW = [1.49 + 2.02 * i for i in range(15)]
XS = [1.5, 3.4, 5.3, 7.2, 9.1]
PM = 4.31                                                          # Achse des Portals zwischen den Fenstern 2 und 3
HH = ((5.45, 7.65), (9.60, 11.50), (13.30, 14.85), (16.65, 18.0))  # Fensterhöhen der vier Obergeschosse
PU, PO = Profil((-.42, 18.80), (1.20, 23.40)), Profil((1.30, 23.90), (5.50, 28.20))
YT, YW = 9.4, 10.2                                                 # Tiefe des Nord- und des Westflügels
HS = 21.3                                                          # Länge der Westflügel-Hofseite, dahinter schließt der Südflügel an
f_ = lambda w, s, t: tuple(float(v) for v in w.xz(s, -t))


def fen(g, w, s, i, art='glatt', holz=HW, fas=.17):
    u, o = HH[i]
    return fenster(g, w, s, 1.0, u, o, 0, art, holz, 3, WE, fas, bogen=.20 if i == 3 else 0, spal=2, reihen=(2, 2), quer=.52, tief=.20)


def felder(g, w, s):
    for u, o in ((7.95, 9.30), (11.80, 13.0), (15.15, 16.35)):
        rahmenfeld(g, w, s, 1.34, u, o, 0, GB, WE, .11)


def westfront(g):
    for w, X in ((QW, XW), (QS, XS)):
        ops = [fen(g, w, s, i) for s in X for i in range(4)]
        lochwand(g, w, 0, w.L, 4.3, 18.3, ops, mat=GB, **KW)
        for s in X:
            felder(g, w, s)
        eg = []
        for i, s in enumerate(X):
            if w is QW and i in (4, 6, 12):                        # Stichbogentüren mit Oberlicht
                o = Op(s, 1.16, -.3, 3.30, 'seg', .22)
                g.raum = 3
                g.fenster(w, o, .30, frame=[(.20, 0), (.20, .05), (.03, .05), (0, .03)], mat=WE, glas=None, sill=False, **KP)
                g.raum = 0
                tuer(g, w, s, 1.14, .08, 2.42, -.28, 2, 2, 'SprosseWeiss', stab=False)
                oben = Op(s, 1.14, 2.46, 3.30, 'seg', .22)
                g.raum = 3
                g.fenster(w, oben, .26, frame=None, mat=WE, glas='GlasHaus', cols=2, rows=1, bar=.03, rahmen=.05, holz=HW, sill=False, **KP)
                g.raum = 0
                flaeche(g, w, s - .80, s + .80, -.6, .05, 0, .32, KT, 'flrt', 'SteinHell')
                eg.append(o)
            else:
                eg.append(fenster(g, w, s, 1.06, 1.22, 3.36, 0, 'glatt', HW, 3, WE, .17, spal=2, reihen=(2, 2), quer=.55, tief=.24))
        lochwand(g, w, 0, w.L, -.8, 4.35, eg, mat=GB, **KW)
        putzquader(g, w, eg, .02, w.L - .02, .72, 4.02, .47, GB, fuge=.035)
        frei = [0] + [q for o in sorted((o for o in eg if o.y0 < .5), key=lambda o: o.c) for q in (o.a - .22, o.b + .22)] + [w.L]
        for a, e in zip(frei[::2], frei[1::2]):
            zugleiste(g, 'SteinHell', w, a, e, 0, [(0, -.8), (.07, -.8), (.07, .62), (.045, .68), (0, .70)], True, **KT)
    rohr(g, QW, (XW[3] + XW[4]) / 2, .6, 18.2, .10, .055)
    rohr(g, QW, QW.L - .18, .6, 18.2, .10, .055)


def nordfront(g):
    ops = []
    for j, s in enumerate(XN):
        ris = j in (1, 2, 3)
        for i in range(4):
            ops.append(fen(g, QN, s, i, 'profil' if ris else 'glatt'))
        if not ris:
            felder(g, QN, s)
            continue
        u, o = HH[0]
        verdachung(g, QN, s, 1.0, o + .02, 'seg', None if j != 2 else 'ta_kart_muschel', 1.15 if j == 2 else .92, .86, .30, 0, WE, .36, .6)
        verdachung(g, QN, s, 1.0, HH[1][1] + .02, 'seg' if j == 2 else 'giebel', 'ta_kart_muschel' if j == 2 else None, 1.10 if j == 2 else .86, .84, .28, 0, WE, .36, .6)
        verdachung(g, QN, s, 1.0, HH[2][1] + .02, 'gerade', None, .30, .80, .18, 0, WE, 0, .5)
        for i in (1, 2):                                           # Gehänge unter den Sohlbänken
            zier(g, QN, 'ta_ranke', s, HH[i][0] - .72, HH[i][0] - .22, .01, 1.46, WE)
        zier(g, QN, 'co_hoch_m' if j == 2 else 'ta_kart_portal', s, 15.28, 16.42, .01, 1.30, WE)
        zier(g, QN, 'ta_muschel', s, 18.02, 18.26, .02, .72, WE)
        for i in range(3):                                         # Sohlbänke
            y = HH[i][0]
            g.sweep(WE, [(s - .74, 0), (s + .74, 0)], [(0, y - .20), (.06, y - .19), (.09, y - .10), (.17, y - .08), (.17, y - .01), (0, y + .01)], w=QN, caps=True, **KG)
    lochwand(g, QN, 0, QN.L, 4.3, 18.3, ops, mat=GB, **KW)
    rohr(g, QN, .10, .6, 18.2, .10, .055)
    portal(g)


def portal(g):
    """Korbbogentor mit breitem Gewände, geschwungener Verdachung und dem Relief des Weinbergs mit segnender Gewandfigur"""
    w, m = QN, PM
    a = [fenster(g, w, XN[0], .96, 1.22, 3.30, 0, 'glatt', HW, 3, WE, .15, spal=2, reihen=(2, 2), quer=.55, tief=.24),
         fenster(g, w, XN[3], .96, 1.22, 3.30, 0, 'glatt', HW, 3, WE, .15, spal=2, reihen=(2, 2), quer=.55, tief=.24),
         fenster(g, w, XN[4], .96, 1.22, 3.30, 0, 'glatt', HW, 3, WE, .15, spal=2, reihen=(2, 2), quer=.55, tief=.24)]
    t = Op(m, 2.60, -.3, 2.80, 'seg', .88, n=12)
    lochwand(g, w, 0, w.L, -.8, 4.35, a + [t], mat=GB, **KW)
    putzquader(g, w, a + [Op(m, 4.2, -.3, 4.35)], .02, w.L - .02, .72, 4.02, .47, GB, fuge=.035)
    for u, o in ((0, m - 1.80), (m + 1.80, w.L)):
        zugleiste(g, 'SteinHell', w, u, o, 0, [(0, -.8), (.07, -.8), (.07, .62), (.045, .68), (0, .70)], True, **KT)
    S = np.linspace(t.a, t.b, 17)
    K = [(t.a, -.3)] + [(float(x), float(y)) for x, y in zip(S, t.hi(S))] + [(t.b, -.3)]
    g.sweep(WE, K, [(.46, 0), (.46, .13), (.40, .17), (.36, .17), (.33, .13), (.20, .13), (.18, .19), (.10, .21), (.04, .19), (0, .13), (0, -.42)], w=w, plane='v', caps=False, **KG)
    # Holztor, Kämpfer mit geschnitzter Kartusche
    tuer(g, w, m, 2.56, .06, 2.72, -.40, 2, 3, 'TuerHolz')
    g.between(w, S, np.full(17, 2.72), t.hi(S), -.38, 'TuerHolz', age=.2, ash=0)
    g.sweep('TuerHolz', [(m - 1.3, 2.80), (m - .7, 2.84), (m - .25, 2.98), (m, 3.02), (m + .25, 2.98), (m + .7, 2.84), (m + 1.3, 2.80)], [(.07, -.38), (.07, -.28), (0, -.24), (-.08, -.29), (-.08, -.38)], w=w, plane='v', **N0)
    figur(g, 'ta_kart_muschel', w, m, 2.42, -.36, .52, 'TuerHolz')
    g.box(w, t.a, t.b, -.5, .06, -.42, .02, 'Granit', faces='ft', **N0)
    # Bogenfeld und geschwungene Verdachung
    L = [(-2.24, 4.50), (-1.95, 4.53), (-1.62, 4.62), (-1.30, 4.78), (-1.02, 4.98), (-.76, 5.14), (-.50, 5.24), (-.30, 5.25), (-.14, 5.20), (0, 5.19)]
    P = [(m + x, y) for x, y in L] + [(m - x, y) for x, y in L[-2::-1]]
    X = [q[0] for q in P]
    Q = np.linspace(m - 1.92, m + 1.92, 33)
    unten = np.where((Q > t.a) & (Q < t.b), t.hi(np.clip(Q, t.a, t.b)) + .30, 2.95)
    g.between(w, Q, unten, np.interp(Q, X, [q[1] for q in P]) - .18, .10, WE, **KP)
    for q, e in ((m - 1.92, 'l'), (m + 1.92, 'r')):
        g.box(w, q - .001, q + .001, 2.95, 4.5, 0, .10, WE, faces=e, **KP)
    gesimszug(g, w, P[:7], .44, 1.15, .06, WE)
    gesimszug(g, w, P[-7:], .44, 1.15, .06, WE)
    gesimszug(g, w, P[6:-6], .34, .70, .06, WE)
    for q in (-1, 1):                                              # eingerollte Enden mit hängenden Trauben
        g.scheibe(w, m + q * .47, 5.02, [(.13, .06), (.13, .46), (.08, .49), (.05, .45), (0, .50)], 12, WE, **KP)
        figur(g, 'hs_traube', w, m + q * .47, 4.80, .30, .80, WE)
        figur(g, 'jo_ranke', w, m + q * 1.92, 2.72, .12, 1.22, WE, 0)
    figur(g, 'lh_muschel', w, m, 4.86, .12, .36, WE)
    figur(g, 'hs_weinberg', w, m - .16, 4.02, .10, 1.02, WE)
    figur(g, 'hs_weinberg_r', w, m + .16, 4.02, .10, 1.02, WE)
    figur(g, 'heil_b', w, m, 3.98, .22, .88, WE)
    figur(g, 'sh_kartusche', w, m, 3.26, .20, .66, WE)
    g.scheibe(w, m, 3.60, [(.17, .32), (.15, .335), (0, .34)], 14, 'FassBlau', sq=(1.15, .80), **N0)
    n = g.grp                                                      # goldener Schlüssel und Stab
    g.grp = 'nah'
    p = lambda s, y, d: _r(w, s, y, d)
    g.tube('Gold', [p(m - .30, 4.28, .36), p(m - .30, 4.56, .36)], .014, 5, **N0)
    g.scheibe(w, m - .30, 4.25, [(.055, .345), (.055, .375), (.028, .375), (.028, .345)], 10, 'Gold', **N0)
    g.box(w, m - .30, m - .23, 4.50, 4.56, .35, .37, 'Gold', **N0)
    g.tube('Gold', [p(m + .26, 4.28, .36), p(m + .22, 4.70, .34)], .012, 5, **N0)
    g.grp = n


HB_ = 1.10                                                         # halbe Breite des Eckerkers
AUS = .58                                                          # Abstand seiner Front von der Schräge


def eckerker(g):
    """dreigeschossiger Kastenerker auf der abgeschrägten Ecke, darunter die Ladentür zwischen Volutenkonsolen mit Trauben"""
    m = QE.L / 2
    q = lambda s, d: tuple(float(v) for v in QE.xz(s, d))
    tief = -.24
    F = Wand([q(m - HB_, AUS), q(m + HB_, AUS)])
    KA = Wand([q(m - HB_, tief), q(m - HB_, AUS), q(m + HB_, AUS), q(m + HB_, tief)])
    M = F.L / 2
    # Erdgeschoss der Schräge mit Ladentür und Maske
    t = Op(m, 1.24, -.3, 2.98, 'seg', .26)
    lochwand(g, QE, 0, QE.L, -.8, 4.35, [t], mat=GB, **KW)
    g.raum = 3
    g.fenster(QE, t, .30, frame=None, mat=WE, glas=None, sill=False, **KP)
    g.fenster(QE, Op(m, 1.22, .10, 2.26), .26, frame=None, mat=WE, glas='GlasHaus', cols=2, rows=1, bar=.05, rahmen=.09, holz=HW, sill=False, **KP)
    g.fenster(QE, Op(m, 1.22, 2.32, 2.98, 'seg', .26), .26, frame=None, mat=WE, glas='GlasHaus', cols=2, rows=1, bar=.04, rahmen=.06, holz=HW, sill=False, **KP)
    g.raum = 0
    g.box(QE, t.a, t.b, -.5, .10, -.32, .04, 'Granit', faces='ft', **N0)
    S = np.linspace(t.a, t.b, 9)
    g.sweep(WE, [(t.a, -.3)] + [(float(x), float(y)) for x, y in zip(S, t.hi(S))] + [(t.b, -.3)], [(.26, 0), (.26, .06), (.20, .09), (.05, .09), (0, .05), (0, -.05)], w=QE, plane='v', caps=False, **KG)
    figur(g, 'ta_maske_a', QE, m, 3.62, .08, .92, WE)
    for e in (-1, 1):
        x = m + e * .80
        flaeche(g, QE, x - .20, x + .20, -.8, 4.2, 0, .05, KP, 'flr', WE)
        volutenkonsole(g, QE, x, 3.40, 4.44, .32, .52, .05, WE, KP)
        volutenkonsole(g, QE, x, 2.55, 3.36, .26, .26, .05, WE, KP)
        figur(g, 'hs_traube', QE, x, 4.12, .54, .85, WE)
        figur(g, 'hs_traube', QE, x, 3.02, .28, .70, WE)
    # Bodenplatte
    deck_ = [q(m - HB_ - .30, -.35), q(m + HB_ + .30, -.35), q(m + HB_ + .30, AUS + .22), q(m - HB_ - .30, AUS + .22)]
    g.poly(WE, [(x, 4.44, z) for x, z in deck_], n=(0, -1, 0), **KG)
    zugleiste(g, WE, KA, 0, KA.L, 0, [(.24, 4.43), (.24, 4.50), (.31, 4.54), (.32, 4.64), (.36, 4.66), (.36, 4.74), (.10, 4.86), (.05, 4.98), (0, 5.02)], False, **KG)
    zugleiste(g, 'Zink', KA, 0, KA.L, 0, [(.375, 4.70), (.375, 4.755), (.12, 4.88)], False, **N0)
    # Geschosse: (Fuß, Feld, Fenster unten, oben, Gebälk)
    ST = ((4.98, 5.08, 5.84, 7.78, 8.72, 'hs_fass_a', 'co_hoch_m'), (8.92, 9.02, 9.78, 11.52, 12.42, 'hs_fass_b', 'ta_maske_b'), (12.62, 12.70, 13.40, 14.84, 15.66, 'hs_fass_b', 'ta_kart_muschel'))
    for y0, f0, u, o, y1, unten, oben in ST:
        w1 = fenster(g, F, M, 1.50, u, o, 0, 'ohne', HW, 3, WE, .1, spal=3, reihen=(2, 2), quer=.52, tief=.16)
        lochwand(g, F, 0, F.L, y0, y1, [w1], mat=WE, **KW)
        for a, b in ((0, 1), (2, 3)):
            v = Wand([KA.xz(KA.c[a]), KA.xz(KA.c[b])])
            g.rect(v, 0, v.L, y0, y1, 0, WE, **KW)
        for e in (-1, 1):                                          # Eckpilaster mit Blattgehänge statt Kapitell
            x = M + e * (HB_ - .16)
            flaeche(g, F, x - .15, x + .15, y0, y1 - .42, 0, .06, KP, 'flr', WE)
            flaeche(g, F, x - .18, x + .18, y0, y0 + .14, 0, .09, KP, 'flrt', WE)
            flaeche(g, F, x - .18, x + .18, o + .06, o + .16, 0, .10, KP, 'flrtb', WE)
            figur(g, 'hs_traube', F, x, o - .08, .07, 1.05, WE)
            figur(g, 'jo_palmette', F, x, o - .30, .06, .34, WE)
        rahmenfeld(g, F, M, 1.52, f0 + .02, u - .10, 0, GR, WE, .06)
        figur(g, unten, F, M, f0 + .08, .03, .80, WE)
        zier(g, F, oben, M, o + .10, y1 - .16, .01, 1.36, WE)
        g.sweep(WE, [(M - .80, 0), (M + .80, 0)], [(0, u - .12), (.06, u - .11), (.10, u - .05), (.10, u), (0, u + .01)], w=F, caps=True, **KG)
        zugleiste(g, WE, KA, 0, KA.L, 0, [(0, y1 - .10), (.06, y1 - .08), (.08, y1), (.20, y1 + .06), (.24, y1 + .09), (.24, y1 + .16), (.06, y1 + .24), (0, y1 + .26)], False, **KG)
        zugleiste(g, 'Zink', KA, 0, KA.L, 0, [(.255, y1 + .12), (.255, y1 + .175), (.07, y1 + .255)], False, **N0)
    # Brüstung des obersten Austritts mit durchbrochenem Kinderfeld
    y = 15.90
    g.poly('Zink', [(x, y + .02, z) for x, z in (KA.xz(KA.c[i]) for i in range(4))], n=(0, 1, 0), **N0)
    zugleiste(g, WE, KA, 0, KA.L, 0, [(0, y), (0, y + .10), (-.18, y + .10)], False, **KP)
    for w, a, e in ((F, 0, .30), (F, F.L - .30, F.L)):
        flaeche(g, w, a, e, y + .08, y + .72, -.18, .02, KP, 'flr', WE)
        g.rect(Wand([w.xz(e, -.18), w.xz(a, -.18)]), 0, e - a, y + .08, y + .72, 0, WE, **KP)
    figur(g, 'hs_fass_b', F, M, y + .08, -.04, .78, WE)
    figur(g, 'jo_ranke_breit', F, M, y + .06, -.07, .62, WE)
    for i in (0, 2):
        v = Wand([KA.xz(KA.c[i]), KA.xz(KA.c[i + 1])])
        docken(g, v, 0, v.L, y + .06, 0, .66, .14, True, WE, dict(age=.2, ash=0))
    zugleiste(g, WE, KA, 0, KA.L, 0, [(.04, y + .70), (.08, y + .74), (.08, y + .82), (-.18, y + .84), (-.22, y + .80), (-.22, y + .74), (-.18, y + .70), (.04, y + .70)], False, **KG)
    # Schräge hinter dem Erker: Austrittstür und Rocaille bis zur Traufe
    d = Op(m, .96, 15.95, 17.72, 'seg', .20)
    g.raum = 3
    g.fenster(QE, d, .20, frame=[(.15, 0), (.15, .04), (.02, .04), (0, .02)], mat=WE, glas='GlasHaus', cols=2, rows=3, bar=.03, rahmen=.05, holz=HW, sill=False, **KP)
    g.raum = 0
    lochwand(g, QE, 0, QE.L, 4.3, 18.3, [d], mat=GB, **KW)
    zier(g, QE, 'ta_kart_muschel', m, 17.80, 18.40, .02, .92, WE)


def dach_(g):
    traufe(g, EW, 0, EW.L, 18.80, 0, WE, .66, .42)
    dachzug(g, EW, PU, 'Biber')
    g.sweep(WE, EW.teil(0, EW.L, -1.20), [(-.02, 23.32), (.05, 23.36), (.06, 23.50), (.14, 23.62), (.16, 23.76), (.02, 23.84)], caps=True, **KG)
    g.sweep('Zink', EW.teil(0, EW.L, -1.20), [(.18, 23.74), (.18, 23.79), (-.10, 23.92)], caps=False, **N0)
    # obere Fläche: die Ecke über der Schräge läuft zu einem Grat zusammen
    y = lambda t: 23.90 + (t - 1.30) * 4.30 / 4.20
    tc = 1.30 + math.dist(treff(QN, 1.3, QE, 1.3), treff(QE, 1.3, QW, 1.3)) / (2 * math.tan(math.radians(19.12)))
    e = lambda p, t: (p[0], y(t), p[1])
    a, b = e(treff(QN, 1.3, QE, 1.3), 1.3), e(treff(QE, 1.3, QW, 1.3), 1.3)
    T, G_ = e(treff(QN, tc, QW, tc), tc), e(treff(QN, 5.5, QW, 5.5), 5.5)
    N0_, N1 = e(f_(QN, 0, 1.3), 1.3), e(f_(QN, 0, 5.5), 5.5)
    W0, W1 = e(f_(QW, QW.L, 1.3), 1.3), e(f_(QW, QW.L, 5.5), 5.5)
    yb, yw = 24.3, 23.5
    ih = treff(QN, YT, QW, YT)
    I, NB, WB = (ih[0], yb, ih[1]), (lambda p: (p[0], yb, p[1]))(f_(QN, 0, YT)), (lambda p: (p[0], yw, p[1]))(f_(QW, QW.L - .2, YW))
    W2 = e(f_(QW, QW.L - .2, 5.5), 5.5)                             # hinter dem Südgiebel, sonst flimmerten beide in einer Ebene
    ke = treff(QN, YT, QW, YW)
    KE = (ke[0], yw, ke[1])
    for P in ([N0_, a, T, G_, N1], [a, b, T], [b, W0, W1, G_, T], [N1, G_, I, NB], [G_, W2, WB, KE, I]):
        n = np.cross(np.array(P[1]) - P[0], np.array(P[2]) - P[0])
        n = n / np.linalg.norm(n) * (1 if n[1] > 0 else -1)
        g.poly('Biber', P, n=tuple(n), age=.34, ash=1.0)
    for p, q in ((a, T), (b, T), (T, G_)):                         # Gratziegel
        g.tube('Biber', [tuple(np.array(p) + (0, .03, 0)), tuple(np.array(q) + (0, .03, 0))], .10, 6, age=.34, ash=1.0)
    for p, q in ((N1, G_), (G_, W1)):
        g.tube('Biber', [tuple(np.array(p) + (0, .02, 0)), tuple(np.array(q) + (0, .02, 0))], .12, 6, age=.34, ash=1.0)
    # Gauben: zwei Reihen in der steilen Fläche, darüber einzelne im oberen Dach
    for w, X, Y in ((QW, XW, (4.8, 8.5, 11.3, 15.9, 19.5, 23.2, 26.9)), (QN, XN, (2.5, 5.2, 7.6)), (QE, [QE.L / 2], ())):
        for s in X:
            schmal = w is QE
            bogengaube(g, w, s, .20, 19.42, .92, 2.02, 1.7, .22, .20, WE, HW, 'Zink', False, .22, .14 if schmal else 0, 2)
            bogengaube(g, w, s, -.60, 21.72, .74 if schmal else .86, 1.62, 1.6, .20, .19, WE, HW, 'Zink', False, .20, 0, 2)
        for s in Y:
            bogengaube(g, w, s, -1.80, 24.35, .80, 1.35, 1.7, .20, .18, WE, HW, 'Zink', False, .20, 0, 2)
    for w, s in ((QW, 6.5), (QW, 11.5), (QW, 17.0), (QW, 22.3), (QN, 1.7), (QN, 4.4)):
        kamin(g, w, s, 5.5, 27.6, 29.6, .56, .40, WE)
    if not lmlib.GROB:                                             # Schneefang über der Traufe und auf dem Band
        for t, h in ((-.02, 19.02), (-1.38, 24.06)):
            q = EW.teil(0, EW.L, t)
            for k in (0, .12):
                g.sweep('EisenHell', q, [(0, h + k), (.015, h + k), (.015, h + k + .02), (0, h + k + .02)], caps=False, **N0)
    # Brandgiebel zum Schütz-Haus und nach Süden, Hofwände
    voll = Profil((-.42, 18.80), (1.20, 23.65), (5.50, 28.20), (YT, yb))
    brandwand(g, QN, .13, voll, .24, .26, WE, 'Zink', 1.0)
    n = (-QN.t[0][0], 0, -QN.t[0][1])
    Z = [(-.02, 18.6), (1.20, 23.5), (5.5, 28.15), (YT, yb - .05)]
    for (t0, y0), (t1, y1) in zip(Z, Z[1:]):
        g.poly(WE, [_r(QN, 0, 15.5, -t0), _r(QN, 0, y0, -t0), _r(QN, 0, y1, -t1), _r(QN, 0, 15.5, -t1)], n=n, **KW)
    # Südgiebel: steigt mit dem Westdach bis 28,2 und bleibt dort über dem Neubau flach
    G0 = [(0, 18.25), (1.20, 23.5), (5.5, 28.2), (QS.L, 28.2)]
    m = (QS.n[0][0], 0, QS.n[0][1])
    for (s0, y0), (s1, y1) in zip(G0, G0[1:]):
        g.poly(GB, [_r(QS, s0, 18.25, 0), _r(QS, s1, 18.25, 0), _r(QS, s1, y1, 0), _r(QS, s0, y0, 0)], n=m, **KW)
    g.sweep('Zink', [(s, y_ + .04) for s, y_ in [(-.42, 18.86)] + G0[1:]], [(.10, .10), (.10, -.24), (0, -.24), (0, .10)], w=QS, plane='v', caps=True, **N0)
    # Hofwände: der Nordflügel endet am Westflügel, der etwas tiefer ist
    for a, b, y in ((f_(QN, 0, YT), ke, yb), (ke, f_(QW, HS, YW), yw)):
        p = Wand([b, a])
        hofwand(g, [b, a], .4, y, [(1.4, 3.2), (5.4, 7.2), (9.4, 11.1), (13.1, 14.7), (16.5, 18.0), (20.0, 21.6)], WE, 2.7, 1.05)
        g.sweep('Zink', [(0, 0), (p.L, 0)], [(-.02, y - .12), (.10, y - .12), (.16, y - .05), (.16, y + .03), (0, y + .04)], w=p, caps=True, **N0)


def bau():
    g = Geo()
    westfront(g)
    nordfront(g)
    eckerker(g)
    dach_(g)
    W3 = Wand([B_, R_, R2, SW, SO])
    gurt(g, W3, 0, QN.L - .10, 4.42, 0, WE, .30, .16)
    gurt(g, W3, QN.L + QE.L + .10, W3.L, 4.42, 0, WE, .30, .16)
    kasten(g, [B_, R_, R2, SW, SO, f_(QW, HS, YW), treff(QN, YT, QW, YW), f_(QN, 0, YT)], -.4, 22)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []
