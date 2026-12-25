"""Deutsches Hygiene-Museum: Hochbau mit Pfeilerhalle, beide Kopfbauten, Ehrenhof mit Rampe und Freitreppe zum Lingnerplatz.

Glaswand vier Meter hinter der Front, dazwischen vier freistehende Pfeiler. Die Teilung der Kopfbauten (11, 22 und 9 Achsen) ist aus Fotos gezählt
und eingemessen; nur die Hofseiten der vier kleinen Lichthöfe sind sinngemäß ergänzt.
"""
from hyglib import *
from hyglib import _r

OX, OZ, OY = 1150.0, 710.0, 0.0
INFO = {"file": "hygiene_a.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 34.0, "boden": .06,
        "notes": "Deutsches Hygiene-Museum, Hochbau und Kopfbauten: Umriss LoD2, Dächer Oberflächenmodell, Fassaden aus eingemessenen Fotos."}
H = netz(OX, OZ)
UW, UO, AI, AA = -11.8, 49.0, 19.15, 50.65                         # Kopfbau: West- und Ostkante, Innen- und Außenabstand
UL, AL = 22.7, 15.6                                                # Verbindungsbau
UR, UV, UM, AH = -21.3, 15.8, 20.0, 25.1                           # Hochbau: Rückwand, Seitenfront, Mittelfront, halbe Breite
PI_, PA, PU, PH = 13.85, 16.65, 20.3, 14.4                         # Pylone: innen, außen, vorn, hinten
UG = 16.0                                                          # Glaswand der Halle
SCHLITZ = (38.0, 40.7)                                             # gläserner Einschnitt im südlichen Kopfbau
FELDER = [-10.84, -5.42, 0.0, 5.42, 10.84]
XL = [1.38 + 2.764 * i for i in range(22)]                         # 22 Achsen der Langseite
XF = [1.90 + 2.77 * i for i in range(11)]                          # 11 Achsen am Platz
XH = [UO - 47.66 + 2.79 * i for i in range(9)]                     # 9 Achsen im Ehrenhof, vom Platz her
ANSICHTEN = {}
WF = Wand([H(UM, PI_), H(UM, -PI_)])                               # Mittelfront, s = PI_ - V
sv = lambda v: PI_ - v


# ---------------------------------------------------------------- Kopfbauten
def kopfbau(g, q):
    sued = q > 0
    lang, platz, hofw = zug(H, q, (UW, AA), (UO, AA)), zug(H, q, (UO, AA), (UO, AI)), zug(H, q, (UO, AI), (UL, AI))
    vorn, seit, west = zug(H, q, (UL, AI), (UL, AL)), zug(H, q, (UL, AL), (PU - .05, AL)), zug(H, q, (UW, 35.4), (UW, AA))
    L = lambda w, X: [lage(w, q, x) for x in X]
    kopfwand(g, lang, L(lang, XL))
    kopfwand(g, platz, L(platz, [platz.L - x for x in XF]))
    kopfwand(g, west, L(west, [west.L * (i + .5) / 5 for i in range(5)]))
    # Hofseite: im Süden liegt in der vierten Achse ein gläserner Einschnitt
    if sued:
        a, e = UO - SCHLITZ[1], UO - SCHLITZ[0]
        for s0, s1, X in ((0, a, XH[:3]), (e, hofw.L, XH[4:])):
            t = Wand([hofw.xz(s0, 0), hofw.xz(s1, 0)])
            kopfwand(g, t, [x - s0 for x in X])
        einschnitt(g, hofw, a, e)
    else:
        kopfwand(g, hofw, L(hofw, XH))
    kopfwand(g, vorn, [vorn.L / 2], 1.7, oben=False)
    steinband(g, vorn, [vorn.L / 2], 1.9)
    kopfwand(g, seit, [], oben=False)
    steinband(g, seit, [seit.L / 2], .95)
    # Sockel, Gesims und Geländer laufen um die Ecken
    P = [(UW, 35.4), (UW, AA), (UO, AA), (UO, AI), (UL, AI), (UL, AL), (PU, AL)]
    zuege = [P] if not sued else [P[:4] + [(SCHLITZ[1], AI)], [(SCHLITZ[0], AI)] + P[4:]]
    for z in zuege:
        w = zug(H, q, *z)
        sockelzug(g, w, 0, w.L)
        gesimszug_(g, w, 0, w.L)
        for i in range(len(z) - 1):
            v = zug(H, q, z[i], z[i + 1])
            dachgelaender(g, v, .2, v.L - .2)
    # Dach mit Lichthöfen
    R = [(UW, AA), (UO, AA), (UO, AI), (UL, AI), (UL, AL), (UV, AL), (UV, AH), (14.2, AH), (14.2, 41.4), (-2.2, 41.4), (-2.2, AH), (-8.9, AH), (-8.9, 35.4), (UW, 35.4)]
    hof2 = [(23.0, 28.3), (39.5, 28.3), (39.5, 41.3), (23.0, 41.3)]
    deck(g, 'Platten' if sued else 'Dachbahn', ring(H, q, R), 10.07, [ring(H, q, hof2)], age=.35, ash=0)
    for a, b in (((14.2, 41.4), (-2.2, 41.4)), ((14.2, AH), (14.2, 41.4)), ((-2.2, 41.4), (-2.2, AH))):
        lichthof(g, q, a, b, -.6)
    if sued:
        saaldach(g)
    else:
        for i in range(4):
            lichthof(g, q, *((hof2[0], hof2[1]), (hof2[2], hof2[3]), (hof2[3], hof2[0]), (hof2[1], hof2[2]))[i], .4)
        quader(g, H, 1.0, 7.4, -28.0, -36.6, -.4, 3.2, WS)          # Technikbau im nördlichen Lichthof
    kasten(g, ring(H, q, [(UW, 35.4), (UW, AA), (UO, AA), (UO, AI), (UL, AI), (UL, AL), (UV, AL), (UV, 41.4), (-8.9, 41.4), (-8.9, 35.4)]), -.8, 10.1)


def lichthof(g, q, a, b, y0):
    p, r = H(a[0], q * a[1]), H(b[0], q * b[1])
    w = hofwand(g, [p, r] if q > 0 else [r, p], y0, GU, ((SO, 3.7), (6.4, 8.35)), WS, 2.9, 1.7)
    zugleiste(g, 'Zink', w, 0, w.L, 0, [(0, GU - .05), (.10, GU), (.10, 10.12), (-.25, 10.14), (-.25, 10.0)], True, **N0)


def einschnitt(g, w, a, e):
    """verglaster Treppenaufgang zwischen den beiden Hälften der Hoffront"""
    d = -.55
    for s, t in ((a, 1), (e, -1)):
        c = Wand([w.xz(s, 0), w.xz(s, -1.2)] if t > 0 else [w.xz(s, -1.2), w.xz(s, 0)])
        g.rect(c, 0, c.L, -.5, GO, 0, WS, **KT)
    glasband(g, w, a, e, 1.25, GO - .1, 0, 1.35, 1.35, d)
    for y in (3.75, 6.6, 9.0):
        g.box(w, a, e, y - .06, y + .06, d, d + .09, RG, faces='ftb', **N0)
    g.box(w, a, e, -.4, 1.25, d - .2, 0, 'Granit', faces='ft', **KT)
    g.box(w, a, e, GO - .12, GO + .02, d - .6, d + .12, 'Zink', faces='ftb', **N0)
    platte(g, 'GlasDach', H, [(36.8, AI + .5, 10.13), (39.2, AI + .5, 10.13), (39.2, 27.9, 10.16), (36.8, 27.9, 10.16)], age=0, ash=0)
    for u in (36.8, 39.2):
        quader(g, H, u - .06, u + .06, AI + .5, 27.9, 10.05, 10.24, 'Zink', **N0)


def saaldach(g):
    """Pultdach über dem Festsaal: helle Bahnen, hohe Glasfront nach Norden, Dreiecke an den Seiten"""
    u0, u1, v0, v1, yo, yu = 22.4, 39.7, 28.1, 42.3, 12.35, 10.12
    platte(g, 'BlechWeiss', H, [(u0, v0 - .3, yo + .05), (u1, v0 - .3, yo + .05), (u1, v1, yu + .06), (u0, v1, yu + .06)], age=.1, ash=0)
    n = 7
    for i in range(n + 1):                                         # Falze der Bahnen
        u = u0 + (u1 - u0) * i / n
        p, r = H(u, v0 - .3), H(u, v1)
        g.tube('Zink', [(p[0], yo + .07, p[1]), (r[0], yu + .08, r[1])], .035, 4, **N0)
    w = Wand([H(u1, v0), H(u0, v0)])
    glasband(g, w, 0, w.L, 10.1, yo, 0, 2.5, 1.25)
    for u, t in ((u0, -1), (u1, 1)):
        p, r = H(u, v0), H(u, v1)
        nn = (float(EU[0]) * t, 0, float(EU[1]) * t)
        g.poly('GlasGruen', [(p[0], 10.05, p[1]), (r[0], 10.05, r[1]), (r[0], yu, r[1]), (p[0], yo, p[1])], n=nn, **N0)
        for i in range(1, 8):
            v = v0 + (v1 - v0) * i / 8
            x, z = H(u + t * .03, v)
            g.tube('Edelstahl', [(x, 10.05, z), (x, yo + (yu - yo) * i / 8, z)], .03, 4, **N0)


# ---------------------------------------------------------------- Hochbau
def attika(g, w, s0, s1, caps=True):
    """Hauptgesims: gekehlte Platte in Muschelkalk unter dünnem Blech"""
    zugleiste(g, ST, w, s0, s1, 0, [(0, HA - .66), (.06, HA - .62), (.10, HA - .48), (.20, HA - .38), (.28, HA - .34), (.30, HA - .08)], caps, **KG)
    zugleiste(g, 'Zink', w, s0, s1, 0, [(.30, HA - .08), (.34, HA - .08), (.34, HA), (-.35, HA + .02), (-.35, HA - .9)], caps, **N0)


def hochbau(g):
    for q in (1, -1):
        s = zug(H, q, (UR, AH), (UV, AH))
        t = treppenfenster(g, s, q)
        lochwand(g, s, t[0].a - 1.2, t[0].b + 1.2, 9.9, HA - .62, t, mat=WS, **KW)
        for s0, s1 in ((0, t[0].a - 1.2), (t[0].b + 1.2, s.L)):
            wandfeld(g, s, s0, s1, 9.9, HA - .62)
        f = zug(H, q, (UV, AH), (UV, PA))
        ops = []
        if q > 0:
            for x, br in ((AH - 20.5, .85), (AH - 18.15, 1.3)):    # zwei Lüftungsgitter, nur auf der Südhälfte zu sehen
                o = Op(x, br, 11.2, 11.62)
                g.fenster(f, o, .12, frame=None, mat=WS, glas='BlechDunkel', holz=None, sill=False, **KP)
                ops.append(o)
        lochwand(g, f, 0, f.L, 10.8, 12.1, ops, mat=WS, **KW)
        g.rect(f, 0, f.L, 9.9, 10.8, 0, WS, **KW)
        wandfeld(g, f, 0, f.L, 12.1, HA - .62)
        g.rect(zug(H, q, (-8.9, AH), (UV, AH)), 0, UV + 8.9, -.6, 9.95, 0, WS, **KT)
        pylon(g, q)
        zw = zug(H, q, (UR, 7.4), (UR, AH), (UV, AH), (UV, PA))
        attika(g, zw, 0, zw.L)
    rueckwand(g)
    # Mittelfeld über der Halle
    wandfeld(g, WF, 0, WF.L, 21.18, HA - .62)
    attika(g, WF, 0, WF.L, False)
    dach(g)
    R = [H(*p) for p in ((UR, -AH), (UV, -AH), (UV, -PA), (PU, -PA), (PU, -PI_), (UG, -PI_), (UG, PI_), (PU, PI_), (PU, PA), (UV, PA), (UV, AH), (UR, AH))]
    kasten(g, R, -.8, HA)
    kasten(g, [H(UG, PI_), H(PU, PI_), H(PU, -PI_), H(UG, -PI_)], 19.7, HA)


def treppenfenster(g, w, q):
    """hohes, rostbraunes Lamellenfenster des Treppenhauses"""
    o = Op(lage(w, q, 10.7 - UR), 2.0, 14.15, 20.2)
    g.fenster(w, o, .16, frame=[(.05, 0), (.05, .03), (0, .03)], mat='RostEisen', glas='BlechDunkel', holz=None, **KP)
    n = 3 if lmlib.GROB else 22
    for i in range(n):
        y = o.y0 + (o.y1 - o.y0) * (i + .5) / n
        g.box(w, o.a, o.b, y - .05, y + .05, -.14, -.05, 'RostEisen', faces='ftb', **KT)
    return [o]


def pylon(g, q):
    """Mauerpfeiler neben der Mittelfront, überragt die Attika"""
    R = ring(H, q, [(PH, PI_), (PU, PI_), (PU, PA), (PH, PA)])
    g.sweep(WS, R, [(0, HALLE - .9), (0, HP - .10)], closed=True, smooth=False, **KW)
    g.sweep('Zink', R, [(0, HP - .10), (.05, HP - .10), (.05, HP), (-.3, HP + .02)], closed=True, **N0)
    g.poly('Zink', [(x, HP + .015, z) for x, z in R], n=(0, 1, 0), **N0)
    w = zug(H, q, (PU, PA), (PU, PI_))
    g.rect(w, 0, w.L, .6, HALLE - .2, .05, ST, **KG)


def rueckwand(g):
    """Rückseite zum großen Hof: zwei weiße Flügel mit Fenstern und Treppenschlitzen, dazwischen zurückgesetzt die Glaswand"""
    for q in (1, -1):
        w = zug(H, q, (UR, 7.4), (UR, AH))
        ops = []
        for y0, y1 in ((6.3, 8.15), (10.8, 12.6), (15.1, 17.05), (19.7, 21.5)):
            ops += fensterreihe(g, w, [lage(w, q, a - 7.4) for a in (11.35, 14.5)], 1.75, y0, y1, .2)
        t = Op(lage(w, q, 21.55 - 7.4), 1.3, 7.8, 21.6)
        g.raum = 2
        g.fenster(w, t, .25, frame=None, mat=WS, cols=1, rows=8, bar=.12, rahmen=.07, glas='GlasHaus', holz='Edelstahl', **KP)
        g.raum = 0
        wand_mit_schlitz(g, w, ops, t)
        c = zug(H, q, (-16.4, 7.4), (UR, 7.4))
        c = c if float(np.array(c.n[0]) @ EV) * q < 0 else Wand([c.xz(c.L, 0), c.xz(0, 0)])
        g.rect(c, 0, c.L, 10.2, HA - .3, 0, WS, **KW)
        zugleiste(g, 'Zink', c, 0, c.L, 0, [(0, HA - .35), (.06, HA - .35), (.06, HA), (-.35, HA + .02)], True, **N0)
    w = Wand([H(-16.4, -7.4), H(-16.4, 7.4)])
    glasband(g, w, 0, w.L, 10.33, 26.5, 0, 3.7, 1.23)
    for y in (13.7, 16.9, 20.1, 23.3):
        g.box(w, 0, w.L, y - .05, y + .05, 0, .09, 'Edelstahl', faces='ftb', **N0)
    g.rect(w, 0, w.L, 26.5, 27.1, 0, 'BlechDunkel', **N0)
    zugleiste(g, 'Zink', w, 0, w.L, 0, [(0, 27.1), (.12, 27.1), (.12, 27.2), (-.4, 27.22), (-.4, 26.2)], False, **N0)
    # niedriger Vorbau
    v = Wand([H(UR, -7.4), H(-23.3, -7.4), H(-23.3, 7.4), H(UR, 7.4)])
    P = [H(UR, -7.4), H(-23.3, -7.4), H(-23.3, 7.4), H(UR, 7.4)]
    for a, b in zip(P, P[1:]):
        c = Wand([a, b])
        gross = c.L > 5
        ops = fensterreihe(g, c, [c.L * (i + .5) / 5 for i in range(5)] if gross else [], 2.4, 2.3, 5.6, .25, cols=2)
        ops += fensterreihe(g, c, [c.L * (i + .5) / 5 for i in range(5)] if gross else [], 2.4, 6.6, 9.3, .25, cols=2)
        lochwand(g, c, 0, c.L, 1.6, 10.2, ops, mat=WS, **KW)
    zugleiste(g, 'Zink', v, 0, v.L, 0, [(0, 10.15), (.08, 10.15), (.08, 10.36), (-.3, 10.38), (-.3, 10.2)], True, **N0)
    deck(g, 'Dachbahn', [H(-16.4, -7.4), H(-23.3, -7.4), H(-23.3, 7.4), H(-16.4, 7.4)], 10.3, age=.4, ash=0)
    kasten(g, P[:], -.6, 10.3)


def wand_mit_schlitz(g, w, ops, t):
    """Wand mit Fensterreihen und einem Schlitz, der über alle Geschosse geht"""
    lochwand(g, w, 0, t.a, 1.6, 22.1, [o for o in ops if o.b < t.a], mat=WS, **KW)
    lochwand(g, w, t.b, w.L, 1.6, 22.1, [o for o in ops if o.a > t.b], mat=WS, **KW)
    g.rect(w, t.a, t.b, 1.6, t.y0, 0, WS, **KW)
    g.rect(w, t.a, t.b, t.y1, 22.1, 0, WS, **KW)
    wandfeld(g, w, 0, w.L, 22.1, HA - .62)


def dach(g):
    """zwei schwach geneigte Dachflächen, Oberlichter und Aufbauten nach dem Oberflächenmodell"""
    k = dict(age=.4, ash=0)
    for q in (1, -1):
        platte(g, 'Dachbahn', H, [(UR, q * 7.4, 26.15), (-16.4, q * 7.4, 26.3), (-16.4, q * AH, 26.3), (UR, q * AH, 26.15)], **k)
        platte(g, 'Dachbahn', H, [(UV - .1, q * PI_, 27.2), (UV - .1, q * AH, 27.2), (8.0, q * AH, 27.2), (8.0, q * PI_, 27.2)], **k)
        platte(g, 'Dachbahn', H, [(8.0, q * AH, 27.2), (-16.4, q * AH, 26.3), (-16.4, q * PI_, 26.3), (8.0, q * PI_, 27.2)], **k)
    platte(g, 'Dachbahn', H, [(8.0, PI_, 27.2), (-16.4, PI_, 26.3), (-16.4, -PI_, 26.3), (8.0, -PI_, 27.2)], **k)
    platte(g, 'Dachbahn', H, [(UM - .2, PI_, 27.25), (8.0, PI_, 27.2), (8.0, -PI_, 27.2), (UM - .2, -PI_, 27.25)], **k)
    # langes Satteloberlicht quer über der Mitte
    P = [H(-3.9, -5.4), H(-.7, -5.4), H(-.7, 12.8), H(-3.9, 12.8)]
    f0, f1 = H(-2.3, -5.4), H(-2.3, 12.8)
    quader(g, H, -3.9, -.7, -5.4, 12.8, 26.4, 27.2, 'BlechWeiss', False, **KT)
    F0_, F1_ = (f0[0], 28.25, f0[1]), (f1[0], 28.25, f1[1])
    e = lambda p, y=27.2: (p[0], y, p[1])
    poly(g, 'Milchglas', [e(P[0]), e(P[3]), F1_, F0_], age=.1, ash=0)
    poly(g, 'Milchglas', [e(P[1]), e(P[2]), F1_, F0_], age=.1, ash=0)
    for a, b, f, t in ((P[0], P[1], F0_, -1), (P[2], P[3], F1_, 1)):
        g.poly('BlechWeiss', [e(a), e(b), f], n=(float(EV[0]) * t, 0, float(EV[1]) * t), **KT)
    # Glaspult im Südwesten
    quader(g, H, -10.2, 2.6, 17.0, 21.3, 26.4, 27.0, 'Zink', False, **KT)
    p = lambda u, v, y: (H(u, v)[0], y, H(u, v)[1])
    poly(g, 'GlasGruen', [p(-10.2, 17.0, 28.1), p(2.6, 17.0, 28.1), p(2.6, 21.3, 27.0), p(-10.2, 21.3, 27.0)], **N0)
    w = Wand([H(2.6, 17.0), H(-10.2, 17.0)])
    g.rect(w, 0, w.L, 27.0, 28.1, 0, 'Zink', **N0)
    for u, t in ((-10.2, -1), (2.6, 1)):
        g.poly('Zink', [p(u, 17.0, 27.0), p(u, 21.3, 27.0), p(u, 17.0, 28.1)], n=(float(EU[0]) * t, 0, float(EU[1]) * t), **N0)
    for i in range(1, 9):
        u = -10.2 + 12.8 * i / 9
        g.tube('Edelstahl', [p(u, 17.0, 28.12), p(u, 21.3, 27.02)], .03, 4, **N0)
    for u0, u1, v0, v1, y in ((-20.5, -15.3, 15.2, 24.2, 29.35), (-20.6, -16.0, -21.0, -15.5, 27.75), (-20.8, -19.0, -13.6, -8.4, 27.95), (13.4, 16.2, -16.4 + 1.2, -12.7, 28.9), (12.9, 15.0, 3.6, 5.8, 28.3)):
        quader(g, H, u0, u1, v0, v1, 26.1, y, 'BlechWeiss', **KT)


# ---------------------------------------------------------------- Pfeilerhalle
def halle(g):
    """Steinrahmen mit vier freistehenden Pfeilern, dahinter der Gang mit blaugrauer Rückwand und fünf verglasten Feldern"""
    w, tief = WF, 1.5
    a0, a1, hb, yo, yr = sv(12.95), sv(-12.95), .60, 19.7, 21.1
    d = .06
    g.rect(w, 0, w.L, yo, yr, d, ST, **KP)
    zugleiste(g, ST, w, 0, w.L, 0, [(d, yr - .02), (d + .07, yr), (d + .07, yr + .07), (0, yr + .10)], False, **KG)
    for q in (1, -1):                                              # seitliche Rahmenpfosten, Laibung vorn Stein, hinten blaugrau
        s0, s1 = strecke(w, 1, sv(q * PI_), sv(q * 12.95))
        g.rect(w, s0, s1, HALLE - .9, yo, d, ST, **KP)
        c = Wand([H(UM + d, q * 12.95), H(UG, q * 12.95)] if q > 0 else [H(UG, q * 12.95), H(UM + d, q * 12.95)])
        x = lambda t: t if q > 0 else c.L - t
        for t0, t1, u, o, m in ((0, tief, HALLE - .1, yo, ST), (tief, c.L, HALLE - .1, 3.72, ST), (tief, c.L, 3.72, yo + .1, BL)):
            i, j = sorted((x(t0), x(t1)))
            g.rect(c, i, j, u, o, 0, m, **KT)
    for v in (-8.13, -2.71, 2.71, 8.13):                           # Pfeiler
        R = [H(UM - tief, v - hb), H(UM + d, v - hb), H(UM + d, v + hb), H(UM - tief, v + hb)]
        R = R if flaeche2(R) < 0 else R[::-1]
        g.sweep(ST, R, [(0, HALLE - .1), (0, yo)], closed=True, smooth=False, **KP)
        g.kol(R, HALLE - .2, yo)
    # Untersicht: Steinbalken zwischen den Pfeilern, dahinter dunkle Decke
    unten = lambda u0, u1, y, m: g.poly(m, [(H(u, v)[0], y, H(u, v)[1]) for u, v in ((u0, -12.95), (u1, -12.95), (u1, 12.95), (u0, 12.95))], n=(0, -1, 0), **KT)
    unten(UM - tief, UM + d, yo, ST)
    unten(UG, UM - tief, yo + .1, BL)
    r = Wand([H(UM - tief, -12.95), H(UM - tief, 12.95)])
    g.rect(r, 0, r.L, yo, yo + .1, 0, ST, **KT)
    # Rückwand
    b = Wand([H(UG, 12.95), H(UG, -12.95)])
    X = [12.95 - v for v in FELDER[::-1]]
    kanten = [0] + [x + t * 2.2 for x in X for t in (-1, 1)] + [b.L]
    for s0, s1 in zip(kanten[::2], kanten[1::2]):
        if s1 - s0 > .02:
            g.rect(b, s0, s1, HALLE - .1, yo + .1, 0, BL, **KT)
    for i, x in enumerate(X):
        feld(g, b, x, i)
    boden(g)


def feld(g, w, x, nr):
    """ein Feld der Eingangswand: Doppeltür, Fenster, Balkon, darüber die hohe Verglasung in einem Steinrahmen"""
    d, a, e = .28, x - 2.2, x + 2.2
    gl = Op(x, 3.9, 9.72, 19.2)
    fe = Op(x, 2.4, 6.85, 8.45)
    tu = Op(x, 2.9, HALLE - .05, 5.84)
    g.panel(w, a, e, 9.2, 19.8, [gl], d, ST, **KP)
    g.panel(w, a, e, 6.3, 9.2, [fe], d, ST, **KP)
    g.panel(w, a, e, HALLE - .1, 6.3, [tu], d, ST, **KP)
    for s, t in ((a, -1), (e, 1)):                                 # Seiten des Rahmens
        n = (w.t[0][0] * t, 0, w.t[0][1] * t)
        g.poly(ST, [_r(w, s, HALLE - .1, 0), _r(w, s, HALLE - .1, d), _r(w, s, 19.8, d), _r(w, s, 19.8, 0)], n=n, **KT)
    g.raum = 2
    g.fenster(w, gl, .30, d=d, frame=None, mat='RostEisen', cols=3, rows=1, bar=.045, rahmen=.07, glas='GlasHaus', holz='Edelstahl', **KP)
    z = d - .28
    for y in (12.9, 16.03):
        g.box(w, gl.a, gl.b, y - .035, y + .035, z, z + .06, 'Edelstahl', faces='ftb', **N0)
    for s in (x - .62, x + .62):                                   # Balkontür
        g.box(w, s - .035, s + .035, 9.75, 12.88, z, z + .075, 'Edelstahl', faces='flr', **N0)
    g.fenster(w, fe, .42, d=d, frame=None, mat=ST, cols=4, rows=1, bar=.06, rahmen=.07, glas='GlasHaus', holz='Edelstahl', **KP)
    g.raum = 4
    g.fenster(w, tu, .55, d=d, frame=None, mat=ST, cols=4, rows=1, bar=.09, rahmen=.09, glas='GlasHaus', holz='Edelstahl', sill=False, **KP)
    g.raum = 0
    zt = d - .53
    g.box(w, tu.a, tu.b, 4.86, 4.98, zt, zt + .08, 'Edelstahl', faces='ftb', **N0)
    vor, g.grp = g.grp, 'nah'
    for s in (x - .82, x - .62, x + .62, x + .82):                 # Griffstangen
        g.tube('Edelstahl', [_r(w, s, 3.1, zt + .12), _r(w, s, 4.5, zt + .12)], .018, 5, **N0)
    g.grp = vor
    g.box(w, tu.a - .02, tu.b + .02, 5.98, 6.62, d, d + .09, ST, faces='flrtb', **KG)
    # Sohlbank über die ganze Feldbreite, darauf der halbrunde Balkon
    zugleiste(g, ST, w, a, e, d, [(0, 9.28), (.10, 9.31), (.14, 9.40), (.14, 9.62), (.10, 9.68), (-.28, 9.70)], True, **KG)
    balkon_(g, w, x, d)


def balkon_(g, w, x, d):
    """halbrunde Kanzel mit flach gewölbter Unterseite und Stabgeländer"""
    r, t = 1.04, .92
    n = 5 if lmlib.GROB else 14
    A = [math.pi * i / n for i in range(n + 1)]
    P = [(-math.cos(a) * r, math.sin(a) * t) for a in A]
    prof = [(.10, 8.80), (.62, 8.92), (.90, 9.12), (1.0, 9.32), (1.03, 9.36), (1.03, 9.60), (1.0, 9.66)]
    V = np.empty((len(prof), n + 1, 3))
    N = np.empty_like(V)
    for i, (k, y) in enumerate(prof):
        for j, (s, o) in enumerate(P):
            V[i, j] = _r(w, x + s * k, y, d + o * k)
    du, dv = np.gradient(V, axis=1), np.gradient(V, axis=0)
    N = np.cross(du, dv)
    N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
    m = np.array(_r(w, x, 9.3, d - .2))
    N *= np.sign(((V - m) * N).sum(2, keepdims=True) + 1e-9)
    g.grid(ST, V, N, np.stack(np.meshgrid(np.linspace(0, 1, len(prof)), np.linspace(0, 3.2, n + 1), indexing='ij'), -1), **KP)
    g.poly(ST, [_r(w, x + s, 9.665, d + o) for s, o in P], n=(0, 1, 0), **KT)
    Q = [_r(w, x + s * .93, 0, d + o * .93) for s, o in P]
    hoch = lambda y: [(p[0], y, p[2]) for p in Q]
    for y, k in ((9.80, .012), (10.62, .02)):
        g.tube('EisenHell', hoch(y), k, 5, **N0)
    for s in (-1, 1):                                              # das Geländer läuft vor der Verglasung bis zum Rahmen weiter
        for y, k in ((9.80, .012), (10.62, .02)):
            stange(g, w, *sorted((x + s * .97, x + s * 1.95)), y, d + .06, k)
    vor, g.grp = g.grp, 'nah'
    for y in (9.96, 10.12, 10.28, 10.44):
        g.tube('EisenHell', hoch(y), .007, 4, **N0)
        for s in (-1, 1):
            stange(g, w, *sorted((x + s * .97, x + s * 1.95)), y, d + .06, .007, n=4)
    for p in Q[::1]:
        g.tube('EisenHell', [(p[0], 9.66, p[2]), (p[0], 10.62, p[2])], .009, 4, **N0)
    g.grp = vor


# ---------------------------------------------------------------- Ehrenhof
GEF = ((22.4, 1.47), (26.0, 1.42), (30.0, 1.325), (40.0, 1.185), (48.0, 1.15), (51.0, 1.15))      # Gefälle des Plattenbelags nach dem Geländemodell


def hofhoehe(u):
    return float(np.interp(u, [p[0] for p in GEF], [p[1] for p in GEF]))


def boden(g):
    """Hallenboden mit fünf Stufen, Rampe, Plattenbelag und Freitreppe"""
    k = dict(age=.3, ash=0)
    u0, n, tr = 20.85, 5, .34
    yb = hofhoehe(u0 + (n - 1) * tr)
    platte(g, 'Platten', H, [(UG - .6, -12.95, HALLE), (u0, -12.95, HALLE), (u0, 12.95, HALLE), (UG - .6, 12.95, HALLE)], **k)
    R0, R1 = -4.9, -7.1                                            # Rampe
    for q in (1, -1):
        platte(g, 'Platten', H, [(PU, q * 12.95, HALLE), (u0, q * 12.95, HALLE), (u0, q * AL, HALLE), (PU, q * AL, HALLE)], **k)
    for v0, v1 in ((R0, AL), (-AL, R1)):
        w = Wand([H(u0, v1), H(u0, v0)])
        for i in range(n):
            y1 = HALLE - (HALLE - yb) * i / n
            y0 = HALLE - (HALLE - yb) * (i + 1) / n
            dd = i * tr
            g.sweep(ST, [(0, dd), (w.L, dd)], [(-.05, y0 - .05), (-.03, y1 - .06), (0, y1 - .045), (.012, y1 - .025), (0, y1), (-tr - .06, y1 + .002)], w=w, caps=True, smooth=False, **KG)
        kasten(g, [H(UG, v0), H(u0 + .3, v0), H(u0 + .3, v1), H(UG, v1)], .8, HALLE)
    # Rampe mit seitlichen Wangen und Geländern
    ue = 48.2
    platte(g, 'Platten', H, [(u0 - .02, R1, HALLE), (ue, R1, hofhoehe(ue) + .02), (ue, R0, hofhoehe(ue) + .02), (u0 - .02, R0, HALLE)], **k)
    for v, t in ((R0, 1), (R1, -1)):
        p, r = H(u0, v), H(ue, v)
        g.poly('BetonHell', [(p[0], .9, p[1]), (r[0], .9, r[1]), (r[0], hofhoehe(ue) + .02, r[1]), (p[0], HALLE, p[1])], n=(float(EV[0]) * t, 0, float(EV[1]) * t), **KG)
        w = Wand([H(u0, v), H(ue, v)])
        dachgelaender(g, w, .1, w.L - .1, HALLE, 0, .92, hofhoehe(ue) + .02, RG)
    # Plattenbelag
    for (a, ya), (b, yb_) in zip(GEF, GEF[1:]):
        x = a - .4 if a == GEF[0][0] else a
        for v0, v1 in ((R0, AI), (-AI, R1)):
            m0, m1 = (v0, v1) if a >= UL else (max(v0, -AL), min(v1, AL))
            platte(g, 'Platten', H, [(x, m0, ya + .02), (b, m0, yb_ + .02), (b, m1, yb_ + .02), (x, m1, ya + .02)], **k)
    # Freitreppe zum Platz: vier Stufen, Podest, drei Stufen, zwischen niedrigen Wangen (Lage und Höhen aus dem Oberflächenmodell)
    um, v0, v1 = 60.75, -17.6, 17.0
    w = Wand([H(um, v1), H(um, v0)])
    y0, st = 1.165, .15
    T = [0, .35, .70, 1.05, 5.0, 5.35, 5.70]
    for i, dd in enumerate(T):
        yo, yu = y0 - st * i, y0 - st * (i + 1)
        hinten = (T[i] - T[i - 1]) if i else .8
        g.sweep(ST, [(0, dd), (w.L, dd)], [(-.05, yu - .05), (-.03, yo - .05), (0, yo - .035), (.01, yo - .02), (0, yo), (-hinten - .02, yo + .002)], w=w, caps=True, smooth=False, **KG)
    for v in (v0 - .35, v1 + .35):
        quader(g, H, um - .3, um + 6.2, v - .35, v + .35, -.5, 1.25, ST, **KG)
        g.kol([H(um - .3, v - .35), H(um + 6.2, v - .35), H(um + 6.2, v + .35), H(um - .3, v + .35)], -.5, 1.25)
    moebel(g)


def moebel(g):
    """Werbeturm aus drei Tafelwänden, Bänke, drei Schirme des Cafés"""
    M, k = (44.6, -10.8), 1.75
    E = [(M[0] + k * math.cos(a), M[1] + k * math.sin(a)) for a in (math.radians(60), math.radians(180), math.radians(300))]
    F = ('TafelRot', 'TafelBlau', 'PutzWeiss')
    y0, y1 = 4.2, 12.75
    for u, v in E:
        x, z = H(u, v)
        g.tube(RG, [(x, .8, z), (x, y1 + .1, z)], .10, 6, **KT)
    R = [H(*p) for p in E]
    R = R if flaeche2(R) < 0 else R[::-1]
    hz = (y1 - y0) / 3
    for i in range(3):
        w = Wand([R[i], R[(i + 1) % 3]])
        for j in range(3):
            a, o = y0 + hz * j, y0 + hz * (j + 1)
            g.rect(w, .10, w.L - .10, a + .10, o - .10, .02, F[(i + j) % 3], **KT)
        for j in range(4):
            y = y0 + hz * j
            g.box(w, 0, w.L, y - .09, y + .09, -.05, .07, RG, faces='ftb', **KT)
    g.poly('Zink', [(x, y1 + .1, z) for x, z in R], n=(0, 1, 0), **KT)
    g.kol(R, 1.0, 1.2)
    # Bänke: Standorte der Karte, sie decken sich mit den Fotos; vorn quer zur Achse, an der Südseite längs
    for u, v, quer in [(48.0, v, True) for v in (-15.6, -12.1, -2.3, 2.0, 5.7, 11.1)] + [(u, 16.0, False) for u in (24.9, 28.3, 32.4, 42.5, 46.3)]:
        y = hofhoehe(u) + .02
        for a0, a1, y0_, y1_, mat in ((-1.3, 1.3, .38, .46, 'HolzLaerche'), (-1.04, -.96, -.05, .38, RG), (.96, 1.04, -.05, .38, RG)):
            b_ = .24 if mat != RG else .22
            e = (u - b_, u + b_, v + a0, v + a1) if quer else (u + a0, u + a1, v - b_, v + b_)
            quader(g, H, *e, y + y0_, y + y1_, mat, mat != RG, **KT)
    rng = np.random.default_rng(11)
    for u, v in ((29.0, 4.4), (29.4, 8.6), (33.0, 6.4)):
        x, z = H(u, v)
        schirm(g, x, z, hofhoehe(u) + .02, 1.9, False, 'SchirmHell')
        if not lmlib.GROB:
            alt, g.grp = g.grp, 'nah'
            for du, dv in ((-1.0, -.5), (.9, .8)):
                x, z = H(u + du, v + dv)
                tisch(g, x, z, hofhoehe(u + du) + .02, rng)
            g.grp = alt


def bau():
    g = Geo()
    kopfbau(g, 1)
    kopfbau(g, -1)
    hochbau(g)
    halle(g)
    return g


def strahler():
    return []
