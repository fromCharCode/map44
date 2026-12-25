"""Hauptbahnhof, die drei Hallen: Membrandach mit Schlitzoberlichtern, genietete Bogenbinder, Gitterstützen, verglaste Stirnseiten,
dazu die Hochbahnsteige der Seitenhallen und die Kopfbahnsteige der Mittelhalle.

Zwei Hälften mit gemeinsamem Quelltext (hbf_dach_o, hbf_dach_w), geteilt zwischen den Bindern bei s = 9 und s = -1.
Belegt: Bogenformen und Scheitelhöhen, Lage der Binder und Gleise, Schlitzoberlichter, Folienkissen von 15 m, Glasschürzen.
Angenommen: Querschnitt der Gitterstützen, Bahnsteigmöbel, Treppen vom Querbahnsteig, Rückwände unter den Seitenhallen.
"""
from hbflib import *

TEIL = 4.0
BODEN = 1.98                    # Gelände in der Mittelhalle
KOPF = 35.5                     # Westrand des Querbahnsteigs
MITTELGLEISE = [-28.1, -18.1, -13.9, -4.4, -0.1, 10.6, 19.1]
KOPFSTEIGE = [(-32.3, -29.8), (-26.4, -19.8), (-12.2, -6.1), (1.6, 8.9), (12.3, 17.4), (20.8, 25.3)]
DECKN, DECKS = (-65.0, -33.0), (26.0, 57.0)
# Durchgänge unter den Seitenhallen zum Querbahnsteig
GANG_S = (47.4, 56.6)
GANG_SS = (50.1, 58.1)            # Südseite: mittig im Feld zwischen zwei Pylonen


def info_halb(ost):
    s = (OST + TEIL) / 2 if ost else (WEST + TEIL) / 2
    return info('hbf_dach_o.glb' if ost else 'hbf_dach_w.glb', s, -4.0, 'Hallen des Hauptbahnhofs, ' + ('Osthälfte' if ost else 'Westhälfte'), ao_weite=7.0)


def kissen(g, s, v, r=7.5):
    """rundes Folienkissen über dem Querbahnsteig: Stahlring, gewölbte Folie außen und innen"""
    P = quer_punkte(HAUT_M, 7)
    y = float(np.interp(v - MM, P[:, 0], P[:, 1]))
    k = 10 if lmlib.FLACH else 20 if lmlib.GROB else 40
    pr = [(r, y + .35), (r * .8, y + .95), (r * .5, y + 1.45), (r * .2, y + 1.70), (.01, y + 1.74)]
    g.lathe('HFolie', (s, v), pr if not lmlib.FLACH else [pr[0], pr[2], pr[4]], k, **N0)
    g.lathe('HDeckel', (s, v), [(r + .05, y - 1.0), (r + .30, y - .6), (r + .32, y + .30), (r, y + .42)], k, **N0)
    if not lmlib.GROB:
        a = np.linspace(0, 2 * math.pi, 49)
        g.tube('HStahl', [(s + (r + .1) * math.cos(q), y - .7, v + (r + .1) * math.sin(q)) for q in a], .16, 7, **N0)
        for q in a[:-1:4]:
            p0, p1 = (s + r * math.cos(q), y - .7, v + r * math.sin(q)), (s + 2.2 * math.cos(q), y - 2.3, v + 2.2 * math.sin(q))
            g.tube('HStahl', [p0, p1], .035, 5, **N0)
        g.lathe('HStahl', (s, v), [(2.2, y - 2.36), (2.3, y - 2.3), (2.2, y - 2.24)], 24, **N0)


def seitendeck(g, s0, s1, nord):
    """hochliegendes Deck einer Seitenhalle: Bahnsteige, Schotterbett, Stützwand zur Mittelhalle"""
    a, b = max(s0, WEST), min(s1, OST)
    su = not nord
    if nord:
        gl = [(-64.0, -60.35), (-51.75, -39.25)]          # 15 cm unter den Überstand der Kantensteine
        steige = [(-60.5, -51.6, a, b, (True, True)), (-39.4, -33.6, a, b, (True, False))]
        rand = (DECKN[0], -64.0)
    else:
        gl = [(33.75, 43.35), (51.65, 55.4)]
        steige = [(26.6, 33.9, a, min(b, 100.0), (False, True)), (26.6, 32.2, max(a, 100.0), b, (False, True)), (43.2, 51.8, a, b, (True, True))]
        rand = (55.4, 57.0)
    for v0, v1 in gl:
        streifen(g, 'HSchotter', a, b, v0, v1, -.03, su, age=.4)
    streifen(g, 'HBeton', a, b, rand[0], rand[1], .30, su)
    if nord:
        kante(g, 'HBeton', a, b, -64.0, 1, -.03, .30, su)
    else:
        kante(g, 'HBeton', a, b, 55.4, -1, -.03, .30, su)
    for v0, v1, p, q, k in steige:
        if q - p > 1:
            bahnsteig(g, p, q, v0, v1, su, k)
            if q - p > 20:
                m = (v0 + v1) / 2 if k[0] and k[1] else (v1 - 2.2 if nord else v0 + 2.2)
                n = int((q - p) / 15)
                for i in range(n):
                    s = p + (q - p) * (i + .5) / n
                    y = hoehe_gleis(s, su) + .72
                    leuchte(g, s, m, y)
                    if i % 2:
                        bank(g, s + 4.5, m, y)
                    if i % 3 == 1:
                        tafel(g, s - 5, m, y)
    # Wand unter der Stützenreihe zur Mittelhalle, mit Bogennischen; Lücken an den Treppen und Durchgängen
    v, bl = (SN + .75, 1) if nord else (SS - .75, -1)
    e = min(b, 64.0)
    wand(g, a, e, v, bl, su)
    if not lmlib.GROB:
        for p, q in ((a, min(e, 44.4)), (max(a, 47.2), e)):
            if q - p > 2 and p < OSTM:
                gelaender_laengs(g, p, q, v - .12 * bl, bl, su, .72)
        streifen(g, 'HKante', a, e, min(v, v - .75 * bl), max(v, v - .75 * bl), .72, su)


def wand(g, a, e, v, blick, sued):
    """verputzte Stützwand mit Sandsteinpfeilern, die Oberkante folgt der Gleislage"""
    A, B = GANG_SS if sued else GANG_S
    for p, q in ((a, min(e, A)), (max(a, B), e)):
        if q - p > .5:
            kante(g, 'HMauer', p, q, v, blick, BODEN - .5, .72, sued, fest=True, age=.45)
    if a < A < e:
        kante(g, 'HMauer', A, B, v, blick, 5.35, .72, sued, fest=True, age=.45)
    if lmlib.GROB:
        return
    for p in STUETZEN[SS if sued else SN]:
        if a < p < e and not A - .8 < p < B + .8:
            w = Wand([(p - .8, v), (p + .8, v)]) if blick > 0 else Wand([(p + .8, v), (p - .8, v)])
            y = hoehe_gleis(p, sued) + .60
            g.box(w, 0, 1.6, BODEN - .4, y, 0, .22, 'HSandstein', age=.5, ash=1.0)
            g.box(w, -.08, 1.68, y, y + .12, 0, .30, 'HSandstein', age=.5, ash=0)


def treppen(g):
    """Treppen vom Querbahnsteig auf die Bahnsteige der Seitenhallen"""
    for nord in (True, False):
        su = not nord
        v = -30.75 if nord else 23.75
        s0, s1 = 36.6, 44.8
        y = hoehe_gleis(46, su) + .72
        if lmlib.FLACH:
            continue
        treppe_stein(g, s0, s1, v, 2.6, FLUR, y)
        p0, p1 = (v - 1.3, SN + .2) if nord else (v + 1.3, SS - .2)
        a, b = (SN + .2, v + 1.3) if nord else (v - 1.3, SS - .2)
        quader(g, 'HMauer', s1, 47.0, a if nord else a, b, BODEN, y)
        g.col += [(s1, y, a), (47.0, y, a), (47.0, y, b), (s1, y, a), (47.0, y, b), (s1, y, b)]
        q = [(s0, FLUR, v - 1.3), (s1, y, v - 1.3), (s1, y, v + 1.3), (s0, FLUR, v + 1.3)]
        g.col += [q[0], q[1], q[2], q[0], q[2], q[3]]


def treppe_stein(g, s0, s1, v, br, y0, y1):
    n = int(round((y1 - y0) / .165)) if not lmlib.GROB else 6
    h, t = (y1 - y0) / n, (s1 - s0) / n
    for i in range(n):
        s, y = s0 + i * t, y0 + (i + 1) * h
        flaeche(g, 'HKante', s, s + t, v - br / 2, v + br / 2, y, True, 9)
        w = Wand([(s, v - br / 2), (s, v + br / 2)])
        g.rect(w, 0, br, y - h, y, 0, 'HKante', **N0)
    for q in (-1, 1):
        w = Wand([(s0, v + br / 2), (s1, v + br / 2)]) if q > 0 else Wand([(s1, v - br / 2), (s0, v - br / 2)])
        S = np.array([0, w.L])
        Y = np.array([y0, y1]) if q > 0 else np.array([y1, y0])
        g.between(w, S, np.full(2, y0 - .7), Y + .05, .02, 'HMauer', age=.4, ash=0)
        if lmlib.GROB:
            continue
        for hh in (.55, 1.0):
            g.tube('HMast', [(s0, y0 + hh, v + q * (br / 2 - .06)), (s1, y1 + hh, v + q * (br / 2 - .06))], .025, 6, **N0)
        for i in range(6):
            s = s0 + (s1 - s0) * i / 5
            y = y0 + (y1 - y0) * i / 5
            g.tube('HMast', [(s, y, v + q * (br / 2 - .06)), (s, y + 1.0, v + q * (br / 2 - .06))], .022, 5, **N0)


def kopfbahnhof(g, s0, s1):
    """Mittelhalle: Kopfbahnsteige, Prellböcke, Querbahnsteig mit Verkaufsständen"""
    a = max(s0, -128.0)
    b = min(s1, KOPF)
    if b - a > 1:
        for v0, v1 in KOPFSTEIGE:
            e = [v0 > -32, v1 < 25]
            flaeche(g, 'HBelag', a, b, v0 + (.45 if e[0] else 0), v1 - (.45 if e[1] else 0), FLUR, True, 5)
            for an, v, q in ((e[0], v0, -1), (e[1], v1, 1)):
                if not an:
                    continue
                w = Wand([(b, v), (a, v)]) if q < 0 else Wand([(a, v), (b, v)])
                p, r = (v, v + .45) if q < 0 else (v - .45, v)
                flaeche(g, 'HKante', a, b, p, r, FLUR, True, 8)
                g.rect(w, 0, w.L, FLUR - .14, FLUR, 0, 'HKante', **N0)
                g.rect(w, 0, w.L, BODEN - .4, FLUR - .14, -.10, 'HBeton', **N0)
                if not lmlib.GROB:
                    u = v - q * 1.05
                    flaeche(g, 'HLeit', a, b, u - .15, u + .15, FLUR + .004, True, 12)
            if s0 < WEST + 10:
                g.rect(Wand([(a, v0), (a, v1)]), 0, v1 - v0, BODEN - .4, FLUR, 0, 'HBeton', **N0)
            g.boden([(a, v0), (b, v0), (b, v1), (a, v1)], FLUR)
            if v1 - v0 > 4:
                n = int((b - a) / 16)
                for i in range(n):
                    s = a + (b - a) * (i + .5) / n
                    m = (v0 + v1) / 2
                    leuchte(g, s, m, FLUR)
                    if i % 2 == 0:
                        bank(g, s + 5, m, FLUR)
                    if i == n - 1 and s1 > KOPF:
                        tafel(g, KOPF - 2.5, m, FLUR, 3.0, .8)
    if s1 <= KOPF:
        return
    for v in MITTELGLEISE:
        prellbock(g, 33.6, v, BODEN)
    flaeche(g, 'HBoden', KOPF, OSTM, SN + .75, SS - .75, FLUR, True, 4)
    w = Wand([(KOPF, SN + .75), (KOPF, SS - .75)])
    g.rect(w, 0, w.L, BODEN - .4, FLUR, 0, 'HBeton', **N0)
    g.boden([(KOPF, SN + .75), (OSTM + .5, SN + .75), (OSTM + .5, SS - .75), (KOPF, SS - .75)], FLUR)
    # freistehende Verkaufsstände, niedrig, mit Glas und leuchtender Blende
    for s, v, a_, b_ in ((55.0, -19.0, 5.0, 7.0), (55.0, 11.5, 5.0, 7.0), (44.5, -10.5, 4.0, 5.0), (44.5, 3.5, 4.0, 5.0)):
        x0, x1, z0, z1 = s - a_ / 2, s + a_ / 2, v - b_ / 2, v + b_ / 2
        quader(g, 'HRahmen', x0 - .25, x1 + .25, z0 - .25, z1 + .25, FLUR + 2.75, FLUR + 3.25, unten=True)
        quader(g, 'HPutz', x0, x1, z0, z1, FLUR, FLUR + .9)
        if not lmlib.GROB:
            for w in (Wand([(x0, z1), (x1, z1)]), Wand([(x0, z0), (x0, z1)]), Wand([(x1, z0), (x0, z0)]), Wand([(x1, z1), (x1, z0)])):
                g.scheibe_raum(w, .06, w.L - .06, FLUR + .9, FLUR + 2.75, -.05, 4)
                for q in (0.03, w.L / 2, w.L - .03):
                    g.box(w, q - .03, q + .03, FLUR + .9, FLUR + 2.75, -.05, 0, 'MAlu', faces='flr', **N0)
                schild(g, w, w.L / 2, w.L * .6, .30, FLUR + 2.85, .27)
        g.kol([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], FLUR, FLUR + 3.2)


def deckphysik(g, s0, s1):
    """begehbare Bahnsteige der Seitenhallen und Wände darunter; der Zug fährt auf dem Schotterbett"""
    n = max(1, int((s1 - s0) / 20))
    for su, B in ((False, [(-65.0, -63.9, .30), (-60.5, -51.6, .72), (-39.4, -32.25, .72), (-63.9, -60.5, 0), (-51.6, -39.4, 0)]),
                  (True, [(25.25, 33.6, .72), (43.2, 51.8, .72), (33.6, 43.2, 0), (51.8, 57.0, 0)])):
        for v0, v1, h in B:
            for i in range(n):
                a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
                ya, yb = hoehe_gleis(a, su) + h, hoehe_gleis(b, su) + h
                q = [(a, ya, v0), (b, yb, v0), (b, yb, v1), (a, ya, v1)]
                g.col += [q[0], q[1], q[2], q[0], q[2], q[3]]
        v = -32.25 if not su else 25.25
        A, C = GANG_SS if su else GANG_S
        for p, q in ((s0, min(s1, A)), (max(s0, C), min(s1, OSTM))):
            if q - p > .5:
                e = [(p, 0, v), (q, 0, v), (q, hoehe_gleis(q, su) + .72, v), (p, hoehe_gleis(p, su) + .72, v)]
                g.col += [e[0], e[1], e[2], e[0], e[2], e[3]]


def bau_halb(ost):
    g = Geo()
    s0, s1 = (TEIL, OST) if ost else (WEST, TEIL)
    dach(g, s0, s1)
    tragwerk(g, s0, s1)
    for v in (SN, SS):
        stuetzenreihe(g, v, s0, s1)
    for nord in (True, False):
        seitendeck(g, s0, s1, nord)
    kopfbahnhof(g, s0, s1)
    e = 1 if ost else -1
    rand = OST if ost else WEST
    for m in (MN, MS):
        schuerze(g, rand - .35 * e, m, HAUT_S, STIRN_S, 15.5, e)
    if ost:
        kissen(g, 50.0, MM)
        schuerze(g, OSTM, MM, HAUT_M, STIRN_M, 16.6, 1)
        gang(g, *GANG_S, VN + .9, SN + .75, 1.85, FLUR, True)
        gang(g, *GANG_SS, SS - .75, 65.6, FLUR, 1.95, False)
        treppen(g)
        # Rückwand unter den Seitenhallen im Osten: Stirn der Decks zur Brücke
        for v0, v1, su in ((DECKN[0], DECKN[1], False), (DECKS[0], DECKS[1], True)):
            w = Wand([(OST, v1), (OST, v0)])
            g.rect(w, 0, w.L, .6, hoehe_gleis(OST, su) - .05, -.02, 'Stone', age=.6, ash=1.0)
    else:
        schuerze(g, WESTM, MM, HAUT_M, STIRN_M, 15.5, -1, unten=10.8)
        for v0, v1, su in ((DECKN[0], DECKN[1], False), (DECKS[0], DECKS[1], True)):
            w = Wand([(WEST, v0), (WEST, v1)])
            g.rect(w, 0, w.L, .6, hoehe_gleis(WEST, su) - .05, -.02, 'HMauer', age=.6, ash=1.0)
    deckphysik(g, s0, s1)
    return fertig(g, info_halb(ost))


def strahler_halb(ost):
    """Hallenlicht: Reihen von Strahlern an den Bindern, Lichtdecken der Durchgänge"""
    s, v = info_halb(ost)['lage']
    L = []
    for B, m, y in ((BINDER_N, MN, 18.0), (BINDER_S, MS, 18.0), (BINDER_M, MM - 9, 21.0), (BINDER_M, MM + 9, 21.0)):
        L += [((p - s, y, m - v), 2600.0) for p in B if (p >= TEIL) == ost]
    if ost:
        for q in (-1, 1):
            for i in range(3):
                z = (SN - 6 - 10 * i) if q < 0 else (SS + 6 + 12 * i)
                L.append((((sum(GANG_S) if q < 0 else sum(GANG_SS)) / 2 - s, 4.9, z - v), 420.0))
    return L
