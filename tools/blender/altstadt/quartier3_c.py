"""Neumarkt 4 und 5: Eckhaus mit den Hausinschriften und das orangefarbene Nachbarhaus.

Das Eckhaus zeigt an beiden Platzseiten gekuppelte Rundbogenfenster zwischen flachen Pilastern, die Ecke ist abgeschrägt. Grundriss LoD2,
Achsen und Höhen aus entzerrten Fotos, Dachprofile aus dem Oberflächenmodell.
"""
from barocklib import *
from barocklib import _r
from akademielib import schrift

OX, OZ, OY = 778.0, -76.0, 0.0
INFO = {"file": "quartier3_c.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 32.0, "zelle": 26.0, "boden": .35,
        "notes": "Neumarkt 4 und 5: Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos, Dächer nach dem Oberflächenmodell."}
ANSICHTEN = {}


def E_(x, z):
    return (x - OX, z - OZ)


def auf_(a, b, s):
    l = math.dist(a, b)
    return (a[0] + (b[0] - a[0]) * s / l, a[1] + (b[1] - a[1]) * s / l)


K3, K4, W1 = E_(784.65, -93.16), E_(768.97, -79.64), E_(791.82, -59.43)
NA, NB = auf_(K4, K3, 13.53), auf_(K4, K3, 1.2)
WA, WB, WC = auf_(K4, W1, 1.2), auf_(K4, W1, 14.9), auf_(K4, W1, 21.2)
HN, HE, HWE, H5 = Wand([NA, NB]), Wand([NB, WA]), Wand([WA, WB]), Wand([WB, WC])
ALLE = Wand([NA, NB, WA, WB])
SW, SO = 'SteinHell', 'SteinOcker'                               # Putz und Gliederung des Eckhauses
BO = lambda w: lambda s: float(np.interp(w.xz(s)[1] + OZ, (-92.0, -79.6, -70.0, -60.0), (.54, .46, .37, .20)))
OG = [(5.85, 7.90), (9.60, 11.62), (13.20, 15.22), (16.82, 18.50)]
# Dach: am Schrägstück der Ecke läuft die schmale Mittelfläche spitz zu
TS = HE.L / (schnitt_s(HE, HN, 1.0) + HE.L - schnitt_s(HE, HWE, 1.0))
P4 = Profil((-.42, 19.97), (TS, 21.20), (9.5, 25.10), (9.55, 24.3))
P5 = Profil((-.42, 18.27), (1.1, 20.2), (5.4, 24.6), (9.5, 24.3))


def paare(g, w, M, a, br, bal, erste=1):
    """gekuppelte Rundbogenfenster aller Obergeschosse: M = Mitten der Paare, a = halber Achsabstand"""
    ops = []
    for f, (y0, y1) in enumerate(OG):
        yk = y1 - br / 2
        for i, m in enumerate(M):
            for q in (-1, 1):
                o = Op(m + q * a, br, y0, yk, 'arch')
                g.raum = 3
                g.fenster(w, o, .24, frame=[(.23, 0), (.23, .055), (.17, .075), (.13, .045), (.05, .04), (0, .015)], mat=SW, cols=2, rows=3, bar=.035, rahmen=.055, glas='GlasHaus', holz='FensterBraun', **KP)
                g.raum = 0
                ops.append(o)
                g.scheibe(w, m + q * a, y1 + .42, [(.085, 0), (.08, .03), (.03, .045), (0, .05)], 10, SO, **KP)
            # Kämpferprofil zwischen und neben den Bögen
            for u, v in ((m - a - br / 2 - .42, m - a - br / 2 - .03), (m - a + br / 2 + .03, m + a - br / 2 - .03), (m + a + br / 2 + .03, m + a + br / 2 + .42)):
                g.sweep(SO, [(u, 0), (v, 0)], [(0, yk - .15), (.045, yk - .13), (.05, yk - .06), (.085, yk - .03), (.085, yk + .02), (0, yk + .035)], w=w, caps=True, **KG)
            if f == 0 and i >= erste:                              # Balusterbrüstung unter den Fenstern des ersten Obergeschosses
                b = a + br / 2 + .16
                g.box(w, m - b, m + b, 4.98, 5.08, 0, .20, SW, faces='flrt', **KP)
                g.box(w, m - b, m + b, 5.66, 5.80, 0, .20, SW, faces='flrtb', **KP)
                vor, g.grp = g.grp, 'nah'
                n = int(2 * b / .235)
                for j in range(n):
                    x, z = w.xz(m - b + 2 * b * (j + .5) / n, .11)
                    g.baluster(x, z, 5.08, .58, r=.062, segs=6, mat=SW, **KP)
                g.grp = vor
                for x in (m - b + .02, m, m + b - .02):
                    g.box(w, x - .07, x + .07, 5.08, 5.66, 0, .17, SW, faces='flr', **KP)
            elif f:
                flaeche(g, w, m - a - br / 2 - .05, m + a + br / 2 + .05, y0 - .52, y0 - .20, 0, .02, KP, 'flrtb', SW)
    return ops


def eck_eg(g, w, L, liste, w0=None):
    """Ladenzone: Rundbogenschaufenster mit Korbmarkisen über Quaderputz"""
    b, ops = BO(w), []
    for s, br, y1 in liste:
        o = ladenglas(g, w, s, br, b(s) + .34, y1, .26, 1 if br < 1 else 2, 2, 'TuerDunkel', SW, 'arch')
        ops.append(o)
        g.sweep(SW, o.contour(w.ds), [(.17, 0), (.17, .05), (.04, .06), (0, .02)], w=w, plane='v', **KP)
        korbmarkise(g, w, s, br, y1 - br / 2 - .04)
    return ops


def ecke(g):
    """Neumarkt 4"""
    for w, M, a, br in ((HN, (2.40, 6.22, 10.04), .70, .90), (HWE, (1.42, 4.95, 8.42, 11.90), .57, .82)):
        w_ops = paare(g, w, M, a, br, True, 1 if w is HN else 0)
        lochwand(g, w, 0, w.L, 4.75, 19.35, w_ops, mat=SW, **KW)
        # flache Pilaster mit Blattkapitellen
        k = [(M[i] + M[i + 1]) / 2 for i in range(len(M) - 1)]
        for f, (y0, y1) in enumerate(((4.92, 8.30), (8.90, 12.02), (12.72, 15.50), (16.72, 19.28))):
            for s, b in [(.26, .38)] + [(q, .40) for q in k] + [(w.L - .30, .50)]:
                lisene(g, w, s - b / 2, s + b / 2, y0, y1, 0, SW, .05, kapitell=True)
    g.rect(HE, 0, HE.L, -.6, 19.35, 0, SW, **KW)
    for y0, y1 in ((4.92, 8.30), (8.90, 12.02), (12.72, 15.50), (16.72, 19.28)):
        for s in (.20, HE.L - .20):
            lisene(g, HE, s - .16, s + .16, y0, y1, 0, SW, .05, kapitell=True)
    w, L = ALLE, ALLE.L
    for y, h, m, zahn in ((4.92, .34, SW, 0), (8.86, .52, SW, 0), (12.68, .52, SO, 0), (16.70, .60, SO, 1)):
        gurt(g, w, 0, L, y, 0, m, h, .30 if zahn else .22)
        if zahn:                                                   # Konsolreihe unter dem oberen Gurt
            vor, g.grp = g.grp, 'nah'
            for v, x0 in ((HN, 0), (HE, 0), (HWE, 0)):
                n = max(2, int(v.L / .34))
                for i in range(n):
                    x = v.L * (i + .5) / n
                    flaeche(g, v, x - .08, x + .08, 16.16, 16.34, 0, .17, KG, 'flrb', SO)
            g.grp = vor
        zugleiste(g, SW, w, 0, L, 0, [(0, y + .28), (.04, y + .29), (.05, y + .36), (0, y + .40)], **KG)
    schrift(g, HN, 6.15, 15.72, .30, 'AN GOTTES SEGEN IST ALLES GELEGEN', .012, 'Gold')
    schrift(g, HWE, 6.75, 15.72, .30, 'WER GOTT VERTRAUT HAT WOHL GEBAUT', .012, 'Gold')
    traufe(g, w, 0, L, 19.95, 0, SO, .72, .46)
    # Erdgeschoss Nord: Portal mit Dreiecksgiebel, vier Schaufenster
    w, b = HN, BO(HN)
    G = eck_eg(g, w, w.L, [(5.50, 1.10, 3.62), (7.02, 1.10, 3.62), (9.30, 1.10, 3.62), (10.82, 1.10, 3.62)])
    m = 2.45
    p = Op(m, 1.62, b(m) - .25, 2.85, 'arch')
    g.fenster(w, p, .45, frame=[(.20, 0), (.20, .07), (.05, .09), (0, .03)], mat=SW, glas=None, **KP)
    tuer(g, w, m, 1.58, b(m) + .04, 2.72, -.45, 2, 3, 'TuerHolz')
    S_ = p.ss(w.ds)
    g.raum = 2
    g.between(w, S_, np.full(len(S_), 2.72), p.hi(S_), -.42, 'GlasHaus', age=0, ash=0)
    g.raum = 0
    lochwand(g, w, 0, w.L, -.6, 4.75, G + [p], mat=SW, **KW)
    for q in (-1, 1):
        flaeche(g, w, *sorted((m + q * 1.20, m + q * 1.56)), -.4, 4.35, 0, .14, KP, 'flrt', SW)
        flaeche(g, w, *sorted((m + q * 1.15, m + q * 1.61)), 4.10, 4.35, 0, .19, KP, 'flrtb', SW)
    gesimszug(g, w, [(m - 1.85, 4.62), (m, 5.42), (m + 1.85, 4.62)], .28, .5, .05, SW)
    gesimszug(g, w, [(m - 1.85, 4.62), (m + 1.85, 4.62)], .28, .5, .05, SW)
    g.poly(SW, [_r(w, m - 1.6, 4.6, .06), _r(w, m + 1.6, 4.6, .06), _r(w, m, 5.3, .06)], n=(w.n[0][0], 0, w.n[0][1]), **KP)
    # Erdgeschoss West: Eingangsnische mit Säulen zwischen den Schaufenstern
    w, b = HWE, BO(HWE)
    G = eck_eg(g, w, w.L, [(.85, 1.02, 3.45), (2.12, 1.02, 3.45), (7.72, 1.02, 3.40), (9.02, 1.02, 3.40), (11.28, 1.02, 3.36), (12.55, 1.02, 3.36)])
    m = 4.95
    o = Op(m, 2.25, b(m) - .25, 4.05)
    g.fenster(w, o, .60, frame=[(.16, 0), (.16, .05), (0, .05)], mat=SW, glas=None, **KP)
    r = Wand([w.xz(m - 1.125, -.60), w.xz(m + 1.125, -.60)])
    q = ladenglas(g, r, r.L / 2, 1.10, b(m) + .06, 3.42, .15, 2, 2, 'TuerDunkel', SW, 'arch')
    lochwand(g, r, 0, r.L, b(m) - .25, 4.05, [q], mat=SW, **KW)
    for s in (m - .86, m + .86):
        x, z = w.xz(s, -.30)
        g.column((x, z), .13, b(m) + .02, 4.0, mat=SW, hb=.16, hc=.30, segs=14, full=False, **KP)
    lochwand(g, w, 0, w.L, -.7, 4.75, G + [o], mat=SW, **KW)
    # Dach: beide Seiten auf Grat, davor die kleine Fläche über der Schräge
    q = schnitt_s
    e = lambda v, a, c: lambda t: q(v, a, t) if t < TS - .001 else q(v, c, t)
    dach(g, HN, 0, HN.L, P4, rechts=e(HN, HE, HWE))
    dach(g, HWE, 0, HWE.L, P4, links=e(HWE, HE, HN))
    dach(g, HE, 0, HE.L, Profil(*P4.P[:2]), links=lambda t: q(HE, HN, t), rechts=lambda t: q(HE, HWE, t))
    a, c = _r(HN, q(HN, HWE, TS), P4.y(TS) + .02, -TS), _r(HN, q(HN, HWE, 9.5), 25.12, -9.5)
    first(g, a, c)
    for w, M in ((HN, (2.3, 6.1, 9.6)), (HWE, (2.0, 5.2, 8.5, 11.8))):
        for i, s in enumerate(M):
            schmal = (w is HN and i == 2) or (w is HWE and i == 0)
            spitzgaube(g, w, s, .10 - P4.t(20.25), 20.25, .85 if schmal else 1.62, 1.75, 3.2, SO, 'FensterBraun', not schmal)
    kamin(g, HWE, 12.4, 6.5, 23.0, 25.6)
    for s in (.10,):
        rohr(g, HN, s, .9, 19.2, .10, .055)
    rohr(g, HWE, HWE.L - .10, .8, 19.2, .10, .055)
    brandwand(g, HWE, HWE.L, P4, mat='PutzWeiss', unten=2.4)


def haus5(g):
    """Neumarkt 5: drei Achsen, die mittlere mit Verdachungen, eingezogene Putzspiegel"""
    w, L = H5, H5.L
    X = (1.05, 2.95, 4.80)
    og = [(6.00, 8.00), (9.70, 11.80), (13.40, 14.90), (16.05, 17.30)]
    front(g, w, X, og, 1.02, 5.02, 18.25, 'PutzOrange', mitte=(1,), fas=.14, ecke=.12, feld='PutzCreme', mat='PutzCreme', traufhoch=.60, weg=BO(w), bogen={2: .12, 3: .16}, schmuck=(
        dict(art='seg', orn='ta_kart_muschel', h=1.12, b=.88), dict(art='giebel', orn='ta_kart', h=1.05, b=.88), dict(orn='ta_kart', h=.7), dict(orn=None)),
          eg=[('b', 1.12, 1.45, 3.90), ('g', 3.10, 1.40, 3.90), ('b', 5.10, 1.45, 3.90)], eg_mat='PutzCreme', eg_holz='TuerDunkel', holz='FensterBraun', eg_rahmen='PutzCreme')
    zugleiste(g, 'PutzCreme', w, 0, L, 0, [(0, 15.12), (.04, 15.14), (.05, 15.26), (.15, 15.32), (.16, 15.42), (0, 15.46)], **KG)
    dach(g, w, 0, L, P5)
    for s in (1.6, 4.25):
        spitzgaube(g, w, s, .10 - P5.t(18.65), 18.65, .95, 1.55, mat='PutzCreme')
    for s in (2.2, 3.95):
        kamin(g, w, s, 5.8, 24.2, 26.2)
    brandwand(g, w, L, P5, unten=.6)
    rohr(g, w, L - .12, .8, 17.6, .10, .055)


def bau():
    g = Geo()
    ecke(g)
    haus5(g)
    kasten(g, [NA, NB, WA, WC, H5.xz(H5.L, -9.5), HN.xz(schnitt_s(HN, HWE, 9.5), -9.5), HN.xz(0, -9.5)], -.6, 23)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []
