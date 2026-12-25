"""Christuskirche Strehlen (Schilling & Graebner, 1903 bis 1905): Zentralraum mit zwei Seitenkonchen, gebogene Westfront zwischen zwei
Laternentürmchen, im Osten zwei 65 m hohe Türme mit großem Bogen dazwischen.

Rahmen: Mitte des Grundrisses im Stadtmodell (DESNATPU1000Ilku), x nach Osten längs der Kirche, z nach Süden, y über 15,76.
Grundriss aus LoD2, Dachformen aus DOM1, Höhen der Gliederung aus sechs gemeinsam gelösten Fotokameras (±0,2 bis 0,4 m).
Nicht belegt: Wortlaut der Inschrift im Ostbogen, Fenster an der Rückseite der Türmchen. Sie fehlen im Modell.
"""
import kirchenlib
from kirchenlib import *

INFO = {"file": "strehlen.glb", "x": 2410.819, "z": 2613.355, "y": 15.76, "yaw": 12.692, "teilhoehe": 29.0, "zelle": 80.0, "boden": -.1, "glied": .10,
        "notes": "Christuskirche Strehlen: Westfront mit Portal und Christusnische, Seitenkonchen, Türmchen, Osttürme, Ostbogen, Pavillons"}
M, DACH, CU, GL = 'SteinStrehlen', 'BiberKirche', 'KupferRinne', 'GlasKirche'
UK = -1.6                                                    # Unterkante im Boden
SO0, SO = 1.38, 1.92                                         # Sockelschräge
AR, ZF, GS, AT, RI = 11.45, 12.05, 12.40, 13.45, 14.85       # Architravband, Zahnfries, Gesimsband, Attikafuß, Rinne
FX, FR = -17.35, 10.56                                       # Westfront: Mitte und Halbmesser des Bogens
KZ, KR = 6.0, 10.30                                          # Seitenkonche
TC, TA = (-20.87, 9.0), 2.62                                 # Westtürmchen: Achse, halbe Breite
OT, OA = (18.18, 9.45), 3.46                                 # Osttürme
WAND = dict(ash=1.0, age=.49)
DUNKEL = dict(ash=1.0, age=.97)
HELL = dict(ash=0.0, age=.34)


def zaehne(g, pfad, y0, y1, d, aus, teil=.36):
    """Zahnfries als Würfelreihe, nur in der Nähe"""
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    w = Wand(pfad)
    for i in range(len(w.t)):
        L = w.c[i + 1] - w.c[i]
        n = max(1, int(round(L / teil)))
        for j in range(n):
            s = w.c[i] + (j + .5) * L / n
            g.box(w, s - .095, s + .095, y0, y1, d, d + aus, M, faces='flrb', ash=0, age=.55)
    g.grp = gr


def gebaelk(g, pfad, rinne=True, caps=True, koepfe=()):
    """umlaufende Gliederung: helles Band, Zahnfries, Gesimsband mit Kupferkante, schwarze Attika, Kupferrinne"""
    g.sweep(M, pfad, [(0, AR), (.07, AR + .01), (.07, ZF)], caps=caps, **HELL)
    g.sweep(M, pfad, [(.07, ZF), (.10, ZF + .01), (.10, GS - .02), (.24, GS)], caps=caps, ash=0, age=.62)
    g.sweep(M, pfad, [(.24, GS), (.30, GS + .04), (.30, AT - .26), (.38, AT - .22), (.38, AT - .10)], caps=caps, ash=1.0, age=.80, uvy=True)
    g.sweep(CU, pfad, [(.40, AT - .13), (.40, AT - .07), (-.06, AT + .05)], caps=caps, ash=0, age=.2)
    zaehne(g, pfad, ZF + .06, GS - .04, .10, .10)
    w = Wand(pfad)
    if not rinne:
        g.sweep(M, pfad, [(-.06, AT), (-.06, 14.50)], caps=caps, uvy=True, **DUNKEL)
        g.sweep(CU, pfad, [(.02, 14.46), (.02, 14.60), (-.34, 14.62), (-.40, 14.50)], caps=caps, ash=0, age=.2)
    else:
        g.sweep(M, pfad, [(-.06, AT), (-.06, RI - .3)], caps=caps, uvy=True, **DUNKEL)
        g.sweep(CU, pfad, [(-.06, RI - .32), (.10, RI - .30), (.20, RI - .20), (.30, RI - .17), (.30, RI), (-.1, RI + .02)], caps=caps, ash=0, age=.2)
        for s in koepfe:
            kopf(g, w, s, AT + .68, .17, .42, M, age=.95)


def sockel(g, pfad, aus=.40, caps=True):
    g.sweep(M, pfad, [(aus, UK), (aus, SO0), (.05, SO), (0, SO + .02)], caps=caps, uvy=True, ash=1.0, age=.80)


def bogenpfad(cx, cz, r, a0, a1, n=20):
    return bogen(cx, cz, r, a0, a1, n)


# ---------------------------------------------------------------- Westfront
def rohsteine(g, w, spannen, lagen, n, seed):
    """einzelne grob stehen gelassene Quader, etwas vor der Flucht; lagen = Schichtnummern zu 0,43 m"""
    if lmlib.GROB:
        return
    z = np.random.default_rng(seed)
    gr, g.grp = g.grp, 'nah'
    for y in sorted(z.choice(np.arange(*lagen), min(n, lagen[1] - lagen[0]), replace=False)):
        a, b = spannen[int(z.integers(len(spannen)))]
        t = float(z.uniform(a, b))
        g.box(w, t - .46, t + .46, .43 * y + .03, .43 * y + .41, 0, .08, M, c=.03, ash=0, age=.95)
    g.grp = gr


def westfront(g):
    a = math.degrees(math.asin(5.34 / FR))
    W = Wand(bogen(FX, 0, FR, 180 + a, 180 - a, 24), glatt=True, ds=1.0)
    c = W.L / 2
    front = [(-23.2, -7.33), (-26.46, -7.33), (-26.46, -5.40)] + bogen(FX, 0, FR, 180 + a, 180 - a, 16) + [(-26.46, 5.40), (-26.46, 7.33), (-23.2, 7.33)]
    for q in ([(-23.2, -7.33), (-26.46, -7.33), (-26.46, -5.33)], [(-26.46, 5.33), (-26.46, 7.33), (-23.2, 7.33)]):
        w = Wand(q)
        g.rect(w, 0, w.L, SO, AR, 0, M, **WAND)
    nische = Op(c, 4.94, 7.43, AR)
    tuer = Op(c, 3.4, .3, 5.2)
    felder = [Op(c + q * 4.36, 1.74, 2.95, 11.25) for q in (-1, 1)]
    for o in felder:
        feld(g, W, o, .15, M, **dict(WAND, age=.55))
    g.panel(W, 0, W.L, SO, AR, [nische, tuer] + felder, 0, M, **WAND)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for o in felder:                                     # Riefenstreifen über den Rücklagen
            for i in range(12):
                s = o.a + (i + .5) * o.w / 12
                g.box(W, s - .045, s + .045, 10.80, 11.22, -.15, -.09, M, faces='flrtb', ash=0, age=.45)
        g.grp = gr
    # Der Eingang zerschneidet den Sockel
    e = math.degrees(math.asin(2.62 / FR))
    sockel(g, front[:3] + bogen(FX, 0, FR, 180 + a, 180 + e, 8))
    sockel(g, bogen(FX, 0, FR, 180 - e, 180 - a, 8) + front[-3:])
    w = Wand(front)
    gebaelk(g, front, koepfe=[w.L / 2 + q for q in (-3.9, -1.95, 0, 1.95, 3.9)] + [4.25, w.L - 4.25])
    christusnische(g, W, nische)
    portal(g)


def christusnische(g, W, o):
    x0, z0 = W.xz(o.a)
    B = Wand(bogen(x0 + .15, 0, 1.62, -90, 90, 14, rz=2.38), glatt=True, ds=.7)
    g.rect(B, 0, B.L, o.y0, o.y1, 0, 'Mosaik', age=.62, ash=0)
    for s, q, e in ((o.a, B.xz(0), 1), (o.b, B.xz(B.L), -1)):  # Wangen
        p = W.xz(s)
        g.poly(M, [(p[0], o.y0, p[1]), (q[0], o.y0, q[1]), (q[0], o.y1, q[1]), (p[0], o.y1, p[1])], n=(0, 0, e), ash=0, age=.45)
    for y, n in ((o.y0, 1), (o.y1, -1)):
        P = [W.xz(s) for s in np.linspace(o.a, o.b, 7)] + [B.xz(s) for s in np.linspace(B.L, 0, 12)]
        P = [p for i, p in enumerate(P) if math.dist(p, P[i - 1]) > .02]
        g.poly(M, [(x, y, z) for x, z in P], n=(0, n, 0), ash=0, age=.30 if n < 0 else .8)
    if not lmlib.GROB:                                       # Strahlensonne an der Decke
        for i in range(24):
            t = 2 * math.pi * i / 24
            g.tube('Gold', [(-27.0 + r * math.cos(t), o.y1 - .03, r * math.sin(t)) for r in (.14, .62)], .018, 4, age=0, ash=0)
    for z, x, r in ((-2.10, -27.42, .27), (2.10, -27.42, .27), (-.98, -26.75, .21), (.98, -26.75, .21)):
        k = dict(ash=0, age=.62 if r > .25 else .25)
        g.lathe(M, (x, z), [(r * 1.35, 7.43), (r * 1.35, 7.60), (r * 1.08, 7.72), (r, 7.80), (r * .92, 10.72), (r * 1.12, 10.76), (r * 1.12, 10.84), (r * .98, 10.88)], 12, **k)
        v = Wand([(x, z - 5), (x, z + 5)])
        if not lmlib.FLACH:                                  # Vogelkapitell: Block mit eingezogenen Ecken, oben breiter
            g.sweep(M, [(5 - r, -r), (5 - r, r), (5 + r, r), (5 + r, -r)], [(0, 10.86), (.03, 11.0), (-.02, 11.12), (.10, 11.30), (.10, AR)], w=v, closed=True, **k)
            kopf(g, v, 5, 11.12, r * .55, r * 1.45, M, age=k['age'])
    # Sockelstufen unter der Nische und Thronblock
    v = Wand([(-28.02, -2.55), (-28.02, 2.55)])
    g.box(v, 0, 5.1, 6.92, 7.43, -1.2, 0, M, ash=0, age=.86)
    g.box(v, .8, 4.3, 6.36, 6.95, -.8, .34, M, ash=0, age=.88)
    g.box(v, 1.75, 3.35, 7.43, 7.95, -1.3, -.14, M, ash=0, age=.9)
    g.fig('ki_christus', -27.28, 7.93, 0, math.radians(90), 3.0, M)


def portal(g):
    x = -28.72
    w = Wand([(x, -2.6), (x, 2.6)])
    y0 = .62
    g.panel(w, 0, 5.2, y0, 6.30, [Op(2.6, 3.36, y0, 4.98)], 0, M, ash=0, age=.80)
    for q in ([(-27.0, -2.6), (x, -2.6)], [(x, 2.6), (-27.0, 2.6)]):
        v = Wand(q)
        g.rect(v, 0, v.L, y0, 6.30, 0, M, ash=1.0, age=.8)
    g.box(w, -.06, 5.26, 6.30, 6.36, -1.6, .06, CU, ash=0, age=.35)
    for s0, s1 in ((0, .92), (4.28, 5.2)):                    # Sockel der Pfeiler, abgeschrägt
        g.sweep(M, [(s0, -1.6), (s0, 0), (s1, 0), (s1, -1.0)], [(.30, UK), (.30, 1.42), (.04, SO), (0, SO + .02)], w=w, ash=0, age=.88)
    # heller Rahmen mit Rankenfries, darin die Tür
    r = dict(ash=0, age=.10)
    g.sweep(M, [(.92, y0), (.92, 4.98), (4.28, 4.98), (4.28, y0)], [(0, 0), (0, -.20)], w=w, plane='v', **dict(r, age=.4))
    d = -.20
    g.panel(w, .92, 4.28, y0, 4.98, [Op(2.6, 2.52, y0, 4.26)], d, M, **r)
    g.sweep(M, [(1.34, y0), (1.34, 4.26), (3.86, 4.26), (3.86, y0)], [(0, d), (0, d - .62)], w=w, plane='v', **r)
    t = d - .55
    K = dict(age=0, ash=0)
    g.rect(w, 1.34, 3.86, y0, 3.14, t, 'TuerGruen', **K)
    g.rect(w, 1.34, 3.86, 3.30, 4.26, t - .05, GL, **K)
    g.box(w, 1.34, 3.86, 3.12, 3.32, t - .05, t + .12, 'TuerGruen', faces='ftb', **K)
    if not lmlib.GROB:
        g.box(w, 2.57, 2.63, y0, 3.12, t, t + .05, 'TuerGruen', faces='flr', **K)
        for s in (1.98, 3.22):
            g.scheibe(w, s, 2.35, [(1.0, t), (1.0, t + .035), (.84, t + .035), (.80, t + .015), (0, t + .02)], 18, 'TuerGruen', sq=(.23, .42), **K)
            g.scheibe(w, s, 2.33, [(1.0, t + .02), (.7, t + .05), (0, t + .06)], 8, 'TuerGruen', sq=(.07, .30), **K)
        for i in range(1, 12):
            s = 1.34 + 2.52 * i / 12
            g.box(w, s - .022, s + .022, 3.32, 4.26, t - .04, t + .02, 'Eisen', faces='flr', **K)
        for y in (3.62, 3.94):
            g.box(w, 1.34, 3.86, y - .02, y + .02, t - .04, t + .03, 'Eisen', faces='ftb', **K)
        g.box(w, 2.42, 2.78, 3.92, 4.22, d + .02, d + .40, 'Eisen', **K)
        # Rankenfries: Ringe und Blätter als flaches Relief
        gr, g.grp = g.grp, 'nah'
        for i in range(9):
            s = 1.12 + i * 2.96 / 8
            g.scheibe(w, s, 4.63, [(.17, d), (.17, d + .045), (.12, d + .045), (.11, d), ], 10, M, **r)
            g.scheibe(w, s, 4.63, [(.07, d), (.05, d + .05), (0, d + .06)], 6, M, **r)
        for s in (1.13, 4.07):
            for i in range(12):
                g.scheibe(w, s, .95 + i * .28, [(.10, d), (.09, d + .04), (.05, d + .045), (0, d + .02)], 6, M, **r)
        g.grp = gr
    schrift(g, w, 2.6, 5.90, .27, 'JESUS CHRISTUS', breite=2.15, d=.025)
    schrift(g, w, 2.6, 5.52, .26, 'GESTERN.UND.HEUTE.UND.DERSELBE', breite=3.30, d=.025)
    schrift(g, w, 2.6, 5.14, .26, 'AUCH.IN.EWIGKEIT', breite=1.78, d=.025)
    g.fig('ki_engel_l', x + .10, 2.95, -2.16, math.radians(90), 3.02, M)
    g.fig('ki_engel_r', x + .10, 2.95, 2.16, math.radians(90), 3.02, M)
    # Podest und Stufen
    k = dict(ash=0, age=.45)
    for i in range(5):
        y, a = y0 - .155 * i, i * .36
        v = Wand([(-27.0, -3.1 - a), (-30.9 - a, -3.1 - a), (-30.9 - a, 3.1 + a), (-27.0, 3.1 + a)])
        g.rect(v, 0, v.L, y - (.155 if i < 4 else 1.2), y, 0, 'StufenSand', **k)
        g.poly('StufenSand', [(-26.9, y, -3.1 - a), (-30.9 - a, y, -3.1 - a), (-30.9 - a, y, 3.1 + a), (-26.9, y, 3.1 + a)], n=(0, 1, 0), **k)
    if not lmlib.GROB:
        for q in (-1, 1):
            g.tube('Eisen', [(-29.1, 1.62, q * 2.35), (-29.35, 1.62, q * 2.5), (-31.6, .95, q * 3.55), (-31.6, .30, q * 3.55)], .028, 6, age=0, ash=0)


# ---------------------------------------------------------------- eine Hälfte (Süden), die andere ist gespiegelt
def tuermchen(g):
    R = quadrat(*TC, TA)
    S, O, N, W = seiten(R)
    y1 = 15.0
    kw = dict(mat=M, ash=0, age=.7)
    fs = [Op(TA, 1.06, 6.45, 9.0), Op(TA, .74, 12.9, 14.3)]
    fw = [Op(TA - .2, .52, 13.1, 14.2)]
    for w, ops in ((S, fs), (W, fw), (O, []), (N, [])):
        for o in ops:
            g.fenster(w, o, dep=.38, glas=GL, holz=None if lmlib.GROB else 'SprosseHell', cols=2, rows=4, rahmen=.05, bar=.03, **kw)
            if o.y0 < 9:
                g.box(w, o.a - .45, o.b + .45, o.y1 + .32, o.y1 + .82, 0, .13, M, c=.04, ash=0, age=.7)
                g.sweep(M, [(o.a - .42, 0), (o.b + .42, 0)], [(0, 5.95), (.20, 6.0), (.20, 6.08), (0, 6.45)], w=w, caps=True, ash=0, age=.75)
        g.panel(w, 0, w.L, UK if w is not N else 12.0, y1, ops + ([Op(TA, 2.86, .35, 2.98, 'arch', n=20)] if w is S else []), 0, M, **DUNKEL)
    sockel(g, [R[3], R[0], (TC[0] - 1.84, R[0][1])], .42)
    sockel(g, [(TC[0] + 1.84, R[0][1]), R[1], (R[1][0], 10.3)], .42)
    tuermchenportal(g, S, TA)
    g.poly(M, [(x, y1 - .01, z) for x, z in R], n=(0, 1, 0), ash=0, age=1)
    for w in (S, W, O):
        for s in (TA - 1.45, TA + 1.45):
            kopf(g, w, s, 14.75, .24, .58, M, age=1)
    laterne(g, TC, dict(rt=2.32, rp=2.62, bp=.45, br=.86, y0=y1 - .1, y1=17.50, y2=17.50, y3=19.65, y4=20.55, bs=1.02, saeule=(.86, .20), kappe=(.05, 19.70, 20.95), bandkopf=True,
                        kuppel=[(2.36, 20.55), (2.24, 20.95), (2.05, 21.38), (1.80, 21.80), (1.50, 22.22), (1.15, 22.64), (.82, 23.0), (.60, 23.32)],
                        schulter=(TA, y1 - .05, 16.6), schulter_b=1.75), M, ash=1.0, age=.95)
    # Bekrönung: gedrungener Zapfen, unten vier Rollen, oben Schuppen
    k = dict(ash=0, age=.95)
    if lmlib.FLACH:
        fernprofil(g, M, TC, [(.75, 23.25), (.62, 24.45), (0, 24.90)], **k)
    else:
        g.lathe(M, TC, [(.62, 23.25), (.56, 23.5), (.50, 23.75), (.60, 23.95), (.60, 24.45), (.46, 24.78), (.24, 24.88), (0, 24.90)], 8, **k)
        for f in range(45, 360, 90):
            rolle(g, M, TC, f, .58, 23.62, .24, .62, **k)
    if not lmlib.GROB:
        for i in range(8):
            for e in (0, 1):
                rolle(g, M, TC, i * 45 + 22.5 * e, .55 - .08 * e, 24.12 + .32 * e, .15, .34, **k)


def tuermchenportal(g, S, c):
    """Rundbogenportal in der Außenseite des Türmchens: glatter Block mit schrägem Wasserschlag, trichterförmiges Gewände, Fächerfenster"""
    k = dict(ash=0, age=.50)
    b, y0, yk, d = 1.45, .35, 2.98, .14                       # äußerer Halbmesser, Schwelle, Kämpfer, Vorsprung des Blocks
    o = Op(c, 2 * b, y0, yk, 'arch', n=20)
    g.panel(S, c - 1.83, c + 1.83, 0, 4.52, [o], d, M, ash=1.0, age=.60)
    for s, n in ((c - 1.83, -1), (c + 1.83, 1)):
        q = Wand([S.xz(s, 0), S.xz(s, d)] if n < 0 else [S.xz(s, d), S.xz(s, 0)])
        g.rect(q, 0, q.L, 0, 4.52, 0, M, ash=0, age=.6)
    g.sweep(M, [(c - 1.88, 0), (c + 1.88, 0)], [(d, 4.48), (d + .07, 4.50), (d + .07, 4.60), (0, 4.98)], w=S, caps=True, ash=0, age=.85)
    ko = o.contour(S.ds)
    if lmlib.FLACH:
        g.fenster(S, o, dep=.3, d=d, mat=M, glas='TuerGruen', holz=None, **k)
        return
    g.sweep(M, ko, [(0, d), (-.05, d + .05), (-.13, d + .05), (-.17, d - .02), (-.70, d - .52)], w=S, plane='v', ash=0, age=.30)
    ri, t = b - .70, d - .52
    i = Op(c, 2 * ri, y0, yk, 'arch', n=20)
    s = i.ss()
    g.rect(S, i.a, i.b, y0, 2.44, t - .16, 'TuerBraun', age=0, ash=0)
    g.box(S, i.a - .03, i.b + .03, 2.44, 2.985, t - .3, t - .004, M, faces='ftb', **k)
    g.between(S, s, np.full_like(s, 2.98), np.maximum(i.hi(s), 2.985), t - .2, GL, age=0, ash=0)
    g.sweep(M, [(i.a, y0), (i.a, 2.44)], [(0, t), (0, t - .16)], w=S, plane='v', **k)
    g.sweep(M, [(i.b, 2.44), (i.b, y0)], [(0, t), (0, t - .16)], w=S, plane='v', **k)
    g.sweep(M, [(x, y) for x, y in i.contour(S.ds) if y >= 2.98], [(0, t), (0, t - .2)], w=S, plane='v', **k)
    if not lmlib.GROB:
        g.box(S, c - .02, c + .02, y0, 2.44, t - .16, t - .13, 'Eisen', faces='flr', age=0, ash=0)
        for a in np.linspace(12, 168, 11):
            a = math.radians(a)
            P = [tuple(S.map(np.array([c + r_ * math.cos(a)]), np.array([2.99 + r_ * math.sin(a)]), np.array([t - .17]))[0]) for r_ in (.16, ri - .02)]
            g.tube('SprosseHell', P, .016, 4, age=0, ash=0)
        for r_ in (.16, .46):
            g.tube('SprosseHell', [tuple(S.map(np.array([c + r_ * math.cos(a)]), np.array([2.99 + r_ * math.sin(a)]), np.array([t - .17]))[0]) for a in np.linspace(0, math.pi, 11)], .016, 4, age=0, ash=0)
    # Podest mit Stufen nach Osten, Eisengeländer
    x0, z0 = S.xz(c - 1.95, 0)
    a = dict(ash=0, age=.6)
    for n in range(4):
        y, e = y0 - .15 * n, .32 * n
        v = Wand([(x0, z0), (x0, z0 + 1.5), (x0 + 3.9 + e, z0 + 1.5), (x0 + 3.9 + e, z0)])
        g.rect(v, 0, v.L, y - (.15 if n < 3 else 1.2), y, 0, 'StufenSand', **a)
        r = .3 if n else .9                                  # oberste Fläche reicht als Schwelle bis unter das Türblatt
        g.poly('StufenSand', [(x0, y, z0 - r), (x0, y, z0 + 1.5), (x0 + 3.9 + e, y, z0 + 1.5), (x0 + 3.9 + e, y, z0 - r)], n=(0, 1, 0), **a)
    if not lmlib.GROB:
        z = z0 + 1.42
        g.tube('Eisen', [(x0 + .08, .0, z), (x0 + .08, 1.25, z), (x0 + 3.7, 1.25, z), (x0 + 5.0, .75, z), (x0 + 5.0, -.1, z)], .026, 6, age=0, ash=0)
        g.tube('Eisen', [(x0 + .08, .80, z), (x0 + 3.7, .80, z)], .016, 5, age=0, ash=0)
        for x in (x0 + 1.3, x0 + 2.5, x0 + 3.7):
            g.tube('Eisen', [(x, .3, z), (x, 1.25, z)], .02, 5, age=0, ash=0)


def schiffswand(g):
    """Joche zwischen Türmchen und Pfeiler (zwei Achsen) sowie zwischen Pfeiler und Ostturm (eine Achse mit Tür)"""
    kw = dict(mat=M, ash=0, age=.32)
    for x0, x1, z, fx, tx in ((-18.3, -10.5, 10.22, (-15.87, -12.92), None), (10.2, 14.8, 10.82, (12.40,), 12.40)):
        w = Wand([(x0, z), (x1, z)])
        ops = []
        for f in fx:
            o = Op(f - x0, 1.30, 6.05, 9.85)
            ops.append(o)
            q = [(o, 9)]
            if tx is None:
                u = Op(f - x0, 1.26, 1.62, 3.42)
                ops.append(u)
                q.append((u, 4))
            for p, n in q:
                g.fenster(w, p, dep=.42, frame=[(0, 0), (-.10, -.10), (-.14, -.10), (-.19, -.17)], glas=GL, holz=None if lmlib.GROB else 'SprosseHell', cols=3, rows=n, rahmen=.05, bar=.022, sill=.25, **kw)
            g.box(w, o.c - 1.30, o.c + 1.30, 10.33, 10.86, 0, .13, M, c=.04, ash=0, age=.62)     # Sturzplatte mit Riefen
            if not lmlib.GROB:
                gr, g.grp = g.grp, 'nah'
                for i in range(18):
                    s = o.c - 1.2 + 2.4 * (i + .5) / 18
                    g.box(w, s - .04, s + .04, 10.40, 10.80, .13, .165, M, faces='flrtb', ash=0, age=.45)
                g.grp = gr
        if tx is not None:
            t = Op(tx - x0, 1.42, .1, 3.05, 'arch', n=10)
            g.fenster(w, t, dep=.55, frame=[(.34, 0), (.34, .10), (.24, .16), (.10, .12), (0, .02)], glas='TuerBraun', holz=None, **kw)
            ops.append(t)
            sockel(g, [(x0, z), (x0 + t.a - .4, z)], .34)
            sockel(g, [(x0 + t.b + .4, z), (x1, z)], .34)
            if not lmlib.GROB:
                g.box(w, t.a, t.b, 2.62, 2.80, -.55, -.40, faces='ftb', **kw)
        else:
            g.sweep(M, [(x0, z), (x1, z)], [(.30, UK), (.30, .95), (.04, 1.35), (0, 1.36)], uvy=True, ash=1.0, age=.85)
        g.panel(w, 0, w.L, UK, AR, ops, 0, M, ash=1.0, age=.30)
        rohsteine(g, w, [(.6, 1.4), (w.L * .47, w.L * .53)] if tx is None else [(.5, 1.0), (3.4, 3.9)], (9, 24), 5, int(z * 7))
        gebaelk(g, [(x0, z), (x1, z)], rinne=False, caps=False)
        g.poly(CU, [(x0, 14.5, z - .3), (x1, 14.5, z - .3), (x1, 14.75, 7.6), (x0, 14.75, 7.6)], n=(0, 1, 0), ash=0, age=.5)
    if not lmlib.GROB:                                       # Fallrohre neben den Pfeilern
        for x, z in ((-10.72, 10.40), (10.45, 11.0)):
            g.tube('KupferGruen', [(x, 14.3, z - .1), (x, 13.7, z + .32), (x, 12.3, z + .34), (x, 11.8, z + .02), (x, .2, z + .02)], .065, 6, age=.95, ash=0)


def pfeiler(g, x0, x1):
    """Eckpfeiler der Vierung neben der Konche: Mauerwerk mit Kupferkante, darüber ein geschlossener Block, davor ein Adler in flacher Nische"""
    z = 11.97
    P = [(x0, 10.0), (x0, z), (x1, z), (x1, 10.6)]
    w = Wand(P)
    g.rect(w, 0, w.L, SO, 13.2, 0, M, ash=1.0, age=.5)
    sockel(g, P, .34)
    g.sweep(CU, P, [(0, 13.18), (.10, 13.22), (.10, 13.30), (-.15, 13.36)], ash=0, age=.25)
    m = (x0 + x1) / 2
    a, b, zf = x0 + .12, x1 - .12, z - .14
    B = Wand([(a, 9.9), (a, zf), (b, zf), (b, 9.9)])
    n = Op(B.c[1] + (b - a) / 2, .98, 14.35, 15.95)
    if lmlib.FLACH:
        g.rect(B, 0, B.L, 13.3, 15.9, 0, M, **DUNKEL)
    else:
        g.rect(B, 0, B.c[1], 13.3, 15.9, 0, M, **DUNKEL)
        g.rect(B, B.c[2], B.L, 13.3, 15.9, 0, M, **DUNKEL)
        V = Wand([(a, zf), (b, zf)])
        e = (b - a) / 2 - .49
        for s0, s1, u, o in ((0, b - a, 13.3, 14.35), (0, e, 14.35, 15.9), (b - a - e, b - a, 14.35, 15.9)):
            g.rect(V, s0, s1, u, o, 0, M, **DUNKEL)
        for s, q in ((e, 1), (b - a - e, -1)):                # Wangen und Grund der Nische
            p, r_ = V.xz(s, 0), V.xz(s, -.55)
            g.poly(M, [(p[0], 14.35, p[1]), (r_[0], 14.35, r_[1]), (r_[0], 15.9, r_[1]), (p[0], 15.9, p[1])], n=(q, 0, 0), ash=0, age=1)
        g.rect(V, e, b - a - e, 14.35, 15.9, -.55, M, ash=0, age=1)
        for y, q in ((14.35, 1), (15.9, -1)):                 # Sohle und Decke
            g.poly(M, [(a + e, y, zf), (b - e, y, zf), (b - e, y, zf - .55), (a + e, y, zf - .55)], n=(0, q, 0), ash=0, age=1)
        g.fig('ki_adler', m, 14.35, zf - .16, math.pi, 2.15, M)
    g.sweep(M, [(a, 9.9), (a, zf), (b, zf), (b, 9.9)], [(0, 15.9), (-.55, 15.95), (-.62, 16.1), (-.62, 16.75), (-1.2, 16.8)], ash=0, age=1.0)


def konche(g):
    a = 54.6
    W = Wand(bogen(0, KZ, KR, 90 + a, 90 - a, 40), glatt=True, ds=.9)
    c = W.L / 2
    g8 = KR * math.radians(12.4)                            # Achsmaß der sieben Fenster
    ops, kl = [], []
    b = g8 - .70
    for i in range(-3, 4):
        s = c + i * g8
        o = Op(s, b, 4.55, 11.12)
        g.fenster(W, o, dep=.30, mat=M, glas='GlasMilch', holz=None if lmlib.GROB else 'Eisen', cols=1, rows=9, bar=.05, rahmen=.05, ash=0, age=.4)
        ops.append(o)
        for q in (-1, 1):
            u = Op(s + q * .36, .52, 2.38, 3.46)
            g.fenster(W, u, dep=.28, mat=M, glas='GlasMilch', holz=None if lmlib.GROB else 'Eisen', cols=1, rows=2, bar=.03, rahmen=.04, ash=0, age=.6)
            kl.append(u)
        g.sweep(M, [(s - b / 2, 0), (s + b / 2, 0)], [(0, 1.75), (.24, 1.78), (.24, 1.86), (0, 2.36)], w=W, ash=0, age=.9)     # schräge Sohlbank
        g.box(W, s - b / 2, s + b / 2, 3.52, 3.72, 0, .10, M, faces='ftb', ash=0, age=.75)
        g.box(W, s - b / 2, s + b / 2, 4.32, 4.55, 0, .10, M, faces='ftb', ash=0, age=.75)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for j in range(5):                               # Fächerrelief der Brüstung
                g.scheibe(W, s - b / 2 + b * (j + .5) / 5, 3.80, [(.15, 0), (.13, .06), (.05, .07), (0, .03)], 8, M, sq=(1, 2.6), ash=0, age=.8)
            for j in range(9):                               # Muschelkranz über den Fenstern
                g.scheibe(W, s - b / 2 + b * (j + .5) / 9, 11.28, [(.085, 0), (.07, .05), (0, .07)], 6, M, sq=(1, 1.7), ash=0, age=.4)
            g.grp = gr
    g.panel(W, 0, W.L, SO, AR, ops + kl, 0, M, **dict(WAND, age=.48))
    for i in range(8):                                       # Dreiviertelsäulen, unten ringförmig gebändert
        s = c + (i - 3.5) * g8
        k = dict(ash=0, age=.42)
        g.lathe(M, (s, .06), [(.40, 1.6), (.40, 2.95), (.37, 3.0), (.43, 3.1), (.36, 3.2), (.43, 3.35), (.36, 3.5), (.33, 3.7), (.30, 10.45)], 12, 0, 180, w=W, **k)
        if not lmlib.FLACH:
            g.box(W, s - .46, s + .46, 10.72, 11.12, -.02, .62, M, c=.08, ash=0, age=.85)
            if not lmlib.GROB:
                for q in (-1, 1):
                    g.scheibe(W, s + q * .25, 10.72, [(.20, .02), (.20, .56), (.13, .62), (0, .60)], 10, M, ash=0, age=.85)
            else:
                g.box(W, s - .40, s + .40, 10.45, 10.72, 0, .50, M, ash=0, age=.85)
    bg = bogen(0, KZ, KR, 90 + a, 90 - a, 26)
    sockel(g, bg, .42)
    w = Wand(bg)
    gebaelk(g, bg, koepfe=[w.L * (i + .5) / 9 for i in range(9)])
    if not lmlib.GROB:                                       # Fallrohre in den Winkeln neben den Pfeilern
        for x, z in ((-8.25, 12.45), (8.02, 12.45)):
            g.tube('KupferGruen', [(x, 14.6, z), (x, 14.1, z - .02), (x, .2, z)], .07, 6, age=.95, ash=0)


def ostturm(g, sued):
    cx, cz = OT
    R = quadrat(cx, cz, OA)
    S, O, N, W = seiten(R)
    top = 43.5
    k = dict(mat=M, ash=0, age=.8)
    for nm, w in (('S', S), ('O', O), ('N', N), ('W', W)):
        ops, s = [], OA
        innen = nm == 'N'                                   # Seite zum anderen Turm
        ops += schallfenster(g, w, s, 26.75 if not innen else 27.3, 31.05, 1.40, M, age=.85)
        ops += doppelfenster(g, w, s, 41.9, 43.35, .60, .40, **k)
        if not innen:
            ops += doppelfenster(g, w, s, 22.35, 24.15, .62, .42, **k)
            if nm != 'S' or sued:
                kragkasten(g, w, s, 24.3, 26.7, 2.72, .74, M, age=.95)
            if not lmlib.GROB:
                kopf(g, w, s, 22.2, .22, .55, M, age=1)
        if nm == 'O':
            o = Op(s + .22, .72, 19.05, 21.05)
            g.fenster(w, o, dep=.4, glas=GL, holz=None, **k)
            ops.append(o)
        y0 = {'S': UK, 'O': UK, 'N': 4.5, 'W': UK}[nm]
        g.panel(w, 0, w.L, y0, top, ops, 0, M, ash=1.0, age={'O': .55, 'W': .98}.get(nm, .92))
        for q in (-2.1, 2.1):
            kopf(g, w, s + q, 40.7, .30, .80, M, age=1)
        if sued:
            uhr(g, w, s, 37.3, 1.30, M, zeit=(10.25, 2.6), age=1)
        elif nm == 'O' and not lmlib.GROB:                   # kleine Figur statt der Uhr
            g.box(w, s - .42, s + .42, 35.6, 35.95, 0, .52, M, c=.1, ash=0, age=1)
            g.fig('ki_heiliger', w.xz(s, .24)[0], 35.95, w.xz(s, .24)[1], w.yaw(s), 2.0, M)
        rohsteine(g, w, [(.55, 1.9), (5.0, 6.35)], (12 if nm in 'SO' else 40, 98), 15 if nm in 'SO' else 9, ord(nm) + 7 * sued)
        if nm == 'O':
            kopf(g, w, 4.65, 14.4, .52, 1.0, M, age=.9)      # Kopfkonsole neben dem großen Bogen
    g.poly(M, [(x, top - .01, z) for x, z in R], n=(0, 1, 0), ash=0, age=1)
    sockel(g, [(R[0][0], 10.7), R[0], R[1], (R[1][0], 6.0)], .26)
    laterne(g, OT, dict(rt=3.25, rp=3.50, bp=.70, br=1.05, y0=top - .05, y1=45.55, y2=46.55, y3=50.5, y4=51.75, bs=1.22, saeule=(1.14, .27), koepfe=49.95, kopfaus=.95, kappe=(.12, 52.0, 52.85),
                        kuppel=[(3.18, 51.75), (3.12, 52.3), (2.99, 52.85), (2.78, 53.4), (2.50, 53.95), (2.17, 54.5), (1.80, 55.05), (1.40, 55.6), (1.05, 56.1), (.88, 56.45)],
                        schulter=(OA, top - .02, 45.1), schulter_b=1.75), M, ash=1.0, age=.98)
    if not lmlib.GROB:                                       # Reliefstreifen über den Zwillingsfenstern
        gr, g.grp = g.grp, 'nah'
        for f in (0, 90, 180, 270):
            w = Wand(bogen(*OT, 3.25, f + 34, f - 34, 6), glatt=True, ds=.8)
            for i in range(9):
                s = w.L * (i + .5) / 9
                g.box(w, s - .14, s + .14, 43.62, 44.25, 0, .05, M, faces='flrtb', ash=0, age=1)
        g.grp = gr
    # Knauf: Schaft mit vier ausladenden Rollen auf den Achsen, darüber vier kleinere auf den Diagonalen, darauf das Kreuz
    q = dict(ash=0, age=1.0)
    if lmlib.FLACH:
        fernprofil(g, M, OT, [(.95, 56.45), (.95, 58.0), (1.12, 58.7), (.62, 59.5), (.74, 60.5), (.2, 61.0)], **q)
    else:
        g.lathe(M, OT, [(.92, 56.35), (.84, 56.7), (.78, 57.6), (.64, 58.6), (.60, 59.3), (.50, 59.7), (.52, 60.2), (.56, 60.8), (.34, 60.98)], 8, **q)
        for f in (0, 90, 180, 270):
            rippe(g, M, OT, f, [(.70, 57.6), (.92, 58.2), (1.12, 58.55), (1.12, 59.0), (.60, 59.15)], .50, innen=.4, **q)
            rolle(g, M, OT, f, 1.14, 58.80, .33, .62, **q)
            rippe(g, M, OT, f + 45, [(.52, 59.5), (.66, 60.2), (.74, 60.7), (.40, 60.85)], .34, innen=.3, **q)
            rolle(g, M, OT, f + 45, .74, 60.50, .26, .44, **q)
    kreuz(g, OT, 60.95, 65.2, .87, 63.95, .42, .34)


def pavillon(g):
    """Sakristei mit Fensterband und steinernem Zeltdach vor dem Ostturm"""
    x0, x1, z0, z1 = 21.4, 24.78, 5.88, 10.72
    P = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
    S, O, N = (Wand([P[i], P[i + 1]]) for i in range(3))
    k = dict(mat=M, ash=0, age=.6)
    for w in (S, O, N):
        ops = []
        if w is not N:
            n = 4 if w is O else 2
            m = w.L - 1.95 if w is O else 1.9
            for i in range(n):
                ops.append(Op(m + (i - (n - 1) / 2) * .78 + (0 if w is O else 0), .46, 7.15, 8.5))
            ops.append(Op(w.L - 2.0 if w is O else 1.9, .98, 1.95, 4.15))
        for o in ops:
            g.fenster(w, o, dep=.34, glas=GL, holz=None if lmlib.GROB else 'Eisen', cols=1 if o.w < .5 else 3, rows=3 if o.w < .5 else 5, rahmen=.04, bar=.025, **k)
        g.panel(w, 0, w.L, UK, 8.62, ops, 0, M, **WAND)
        if not lmlib.GROB and w is O:
            for i in range(5):
                s = m + (i - 2) * .78
                g.lathe(M, (s, 0), [(.15, 7.1), (.13, 7.3), (.12, 8.3), (.17, 8.55)], 8, 0, 180, w=w, ash=0, age=.5)
    pf = P
    g.sweep(M, pf, [(0, 5.0), (.12, 5.05), (.12, 5.22), (0, 5.32)], ash=0, age=.8)
    g.sweep(M, pf, [(.10, UK), (.10, 1.55), (0, 1.75)], uvy=True, ash=1.0, age=.8)
    g.sweep(M, pf, [(0, 8.6), (.10, 8.66), (.10, 8.95), (.36, 9.12), (.38, 9.45), (.30, 9.52), (-.3, 9.55)], ash=0, age=.7)
    a, b, c, d = x0, x1 + .30, z0 - .30, z1 + .30
    q = lambda e, f, h, i: [(a, d - i), (b - f, d - i), (b - f, c + h), (a, c + h)]
    ringe = [(q(0, 0, 0, 0), 9.5), (q(0, .42, .42, .42), 10.35), (q(0, 1.02, 1.0, 1.05), 11.5), (q(0, 1.55, 1.65, 1.75), 12.45), (q(0, 2.1, 2.35, 2.5), 13.05)]
    if lmlib.FLACH:
        ringe = [ringe[0], ringe[2], ringe[4]]
    dach_ring(g, M, ringe, ash=1.0, age=.98)
    A, y = ringe[-1]
    g.poly(M, [(p[0], y, p[1]) for p in A], n=(0, 1, 0), ash=0, age=1)
    if not lmlib.GROB:                                       # Grate des Steindachs
        for i in (1, 2):
            g.tube(M, [(r[i][0], h, r[i][1]) for r, h in ringe], .09, 5, ash=0, age=1)


# ---------------------------------------------------------------- Mitte: Vierung, Dächer, Ostbogen, Apsis
def daecher(g):
    k = dict(ash=0, age=.35)
    r = Wand(quadrat(0, 0, 10.45) + [quadrat(0, 0, 10.45)[0]])
    g.rect(r, 0, r.L, 12.8, 16.8, 0, M, **DUNKEL)
    e = quadrat(0, 0, 10.45)
    g.sweep(CU, e, [(0, 16.75), (.16, 16.8), (.32, 16.92), (.42, 16.96), (.42, 17.18), (0, 17.22)], closed=True, ash=0, age=.2)
    dach_ring(g, DACH, [(quadrat(0, 0, 10.85), 17.18), (quadrat(0, 0, 3.6), 26.35), ([(0, 0)], 28.65)], **k)
    if not lmlib.GROB:                                       # Fensterband der Vierung über den Seitendächern, Fallrohr daneben
        for x, q in ((-10.45, -1), (10.45, 1)):
            for s in (-1, 1):
                e = sorted((s * 6.4, s * 9.4), reverse=q > 0)
                v = Wand([(x, e[0]), (x, e[1])])
                for i in range(5):
                    g.box(v, .42 + i * .43, .73 + i * .43, 14.8, 16.35, 0, .03, GL, faces='flrtb', age=0, ash=0)
                    g.box(v, .73 + i * .43, .85 + i * .43, 14.8, 16.4, 0, .10, M, faces='flr', ash=0, age=.9)
                g.box(v, .25, 2.75, 16.35, 16.5, 0, .14, M, faces='flrtb', ash=0, age=1)
                a, b = v.xz(2.86 if (s > 0) == (q < 0) else .14, .10)
                g.tube('KupferGruen', [(a, 14.8, b), (a, 16.8, b)], .06, 6, age=.95, ash=0)
    # Langhaus mit Westwalm, Dachfuß flacher
    for q in (-1, 1):
        g.dach(DACH, [(-22.6, 15.0, q * 8.3), (14.85, 15.0, q * 8.3), (14.85, 24.95, 0), (-15.2, 24.95, 0)], **k)
        g.dach(DACH, [(-18.4, 14.82, q * 10.05), (9.0, 14.82, q * 10.05), (9.0, 15.0, q * 8.3), (-18.4, 15.0, q * 8.3)], **k)
        g.dach(DACH, [(9.0, 14.82, q * 10.7), (14.85, 14.82, q * 10.7), (14.85, 15.0, q * 8.3), (9.0, 15.0, q * 8.3)], **k)
        t = [(-18.4, q * 10.05), (9.0, q * 10.05), (9.0, q * 10.7), (14.85, q * 10.7)]
        t = Wand(t if q > 0 else t[::-1])                    # Traufbrett bis auf das flache Dach hinter der Attika
        g.rect(t, 0, t.L, 14.3, 14.82, 0, M, **DUNKEL)
    g.dach(DACH, [(-22.6, 15.0, 8.3), (-15.2, 24.95, 0), (-22.6, 15.0, -8.3)], **k)
    # Westdach: halber Kegel über der gebogenen Front, kurzer First bis zum Langhauswalm
    sp = np.array([-20.75, 23.3, 0])
    a = math.degrees(math.asin(5.3 / (FR + .15)))
    n = 6 if lmlib.FLACH else 16
    E = [(-16.2, RI, -7.5), (-26.62, RI, -7.5)] + [(x, RI, z) for x, z in bogen(FX, 0, FR + .15, 180 + a, 180 - a, n)] + [(-26.62, RI, 7.5), (-16.2, RI, 7.5)]
    E = np.array(E)
    fuss = lambda p, f, y: np.column_stack([sp[0] + (p[:, 0] - sp[0]) * f, np.full(len(p), y), p[:, 2] * f])
    I = fuss(E[1:-1], .72, 16.75)
    regel(g, DACH, E[1:-1], I, **k)
    regel(g, DACH, I, np.repeat(sp[None], len(I), 0), teile=1 if lmlib.FLACH else 3, **k)
    for q in (0, -1):
        s = -1 if q == 0 else 1
        i = I[q]
        g.dach(DACH, [tuple(E[q]), tuple(E[1 if q == 0 else -2]), tuple(i), (-16.2, 16.75, s * 5.4)], **k)
        g.dach(DACH, [(-16.2, 16.75, s * 5.4), tuple(i), tuple(sp), (-16.2, 23.0, 0)], **k)
    # Querdächer mit Kegel über den Konchen
    for q in (-1, 1):
        a = 53.5
        B = np.array([(x, RI, q * z) for x, z in bogen(0, KZ, KR + .22, 90 + a, 90 - a, 8 if lmlib.FLACH else 24)])
        sp2 = np.array([0, 24.5, q * 9.1])
        J = np.column_stack([B[:, 0] * .78, np.full(len(B), 15.95), sp2[2] + (B[:, 2] - sp2[2]) * .78])
        regel(g, DACH, B, J, **k)
        regel(g, DACH, J, np.repeat(sp2[None], len(J), 0), teile=1 if lmlib.FLACH else 3, **k)
        for s, i in ((-1, 0), (1, -1)):
            g.dach(DACH, [tuple(J[i]), tuple(sp2), (0, 24.5, q * 3.5), (s * 7.4, 15.95, q * 3.5)], **k)
    if not lmlib.GROB:                                       # Grate und Firste aus Hohlziegeln
        L = [[(0, 28.7, 0), (x * 3.6, 26.4, z * 3.6), (x * 10.85, 17.24, z * 10.85)] for x in (-1, 1) for z in (-1, 1)]
        L += [[(-15.2, 25.0, 0), (-3.9, 25.0, 0)], [(3.9, 25.0, 0), (14.8, 25.0, 0)], [(-20.75, 23.35, 0), (-16.4, 23.05, 0)], [(0, 24.55, 5.2), (0, 24.55, 9.1)], [(0, 24.55, -9.1), (0, 24.55, -5.2)]]
        L += [[tuple(sp + [0, .05, 0]), tuple(I[q] + [0, .05, 0]), tuple(E[1:-1][q] + [0, .05, 0])] for q in (0, -1)]
        L += [[(-15.2, 25.0, 0), (-22.6, 15.05, s * 8.3)] for s in (-1, 1)]
        for p in L:
            g.tube(DACH, p, .10, 6, ash=0, age=.45)
            for a_, b_ in ((p[1], p[0]), (p[-2], p[-1])):
                rohrende(g, DACH, a_, b_, .10, ash=0, age=.45)


def ostwand(g):
    """Mauer zwischen den Türmen: große Bogennische, Fensterreihe und Brüstung"""
    X, H = 21.63, 6.03
    w = Wand([(X, H), (X, -H)])
    bg = Op(H, 11.90, 4.6, 14.40, 'arch', n=28)
    ops = [bg]
    for i in range(-2, 3):
        o = Op(H + i * 1.46, .84, 23.15, 24.85)
        g.fenster(w, o, dep=.45, mat=M, glas=GL, holz=None if lmlib.GROB else 'Eisen', cols=2, rows=4, rahmen=.04, bar=.025, ash=0, age=.6)
        ops.append(o)
    g.panel(w, 0, 2 * H, 4.6, 25.1, ops, 0, M, ash=1.0, age=.70)
    rohsteine(g, w, [(.7, 2.4), (9.6, 11.3)], (30, 47), 9, 5)
    rohsteine(g, w, [(1.2, 10.9)], (49, 52), 4, 6)
    v = Wand([(14.74, -H), (14.74, H)])
    g.rect(v, 0, 2 * H, 14.0, 25.1, 0, M, **DUNKEL)
    k = dict(ash=0, age=.95)
    for u in (w, v):
        for i in range(6):
            konsole(g, u, H + (i - 2.5) * 1.46, 24.0, 25.1, .42, .50, M, **k)
        g.sweep(M, [(0, 0), (2 * H, 0)], [(0, 25.05), (.46, 25.1), (.52, 25.3), (.30, 25.42), (.30, 27.0), (.36, 27.02), (.36, 27.15), (-.12, 27.15), (-.12, 26.3)], w=u, caps=True, **k)
        if not lmlib.GROB:
            for i in range(9):                               # Schlitze und Reliefs der Brüstung
                s = H + (i - 4) * 1.28
                g.box(u, s - .43, s + .43, 25.75, 26.75, .30, .37, M, **k)
                for q in (-.55, .55):
                    if 0 < s + q < 2 * H:
                        g.box(u, s + q - .05, s + q + .05, 25.5, 26.95, .30, .42, M, **k)
    g.poly(M, [(14.6, 26.3, -H), (X, 26.3, -H), (X, 26.3, H), (14.6, 26.3, H)], n=(0, 1, 0), ash=0, age=.7)
    # Schornstein hinter der Brüstung
    c = Wand(quadrat(18.2, 1.9, .62, .88) + [quadrat(18.2, 1.9, .62, .88)[0]])
    g.rect(c, 0, c.L, 26.2, 28.3, 0, M, **k)
    g.sweep(M, quadrat(18.2, 1.9, .62, .88), [(0, 28.3), (.22, 28.55), (.22, 29.1), (-.6, 29.15)], closed=True, **k)
    # trichterförmige Nische
    xb, r0, r1, yk = 19.0, 5.95, 4.66, 14.40
    t = np.linspace(0, math.pi, 7 if lmlib.FLACH else 25)
    kur = lambda r: np.array([(r, 4.6), (r, 9.5)] + [(r * math.cos(q), yk + r * math.sin(q)) for q in t] + [(-r, 9.5), (-r, 4.6)])
    A, B = kur(r0), kur(r1)
    V = np.stack([np.column_stack([np.full(len(A), X), A[:, 1], A[:, 0]]), np.column_stack([np.full(len(B), xb), B[:, 1], B[:, 0]])], 1)
    nr = np.array([(1.0, 0), (1.0, 0)] + [(math.cos(q), math.sin(q)) for q in t] + [(-1.0, 0), (-1.0, 0)])
    ga = math.atan((r0 - r1) / (X - xb))
    N = np.stack([np.column_stack([np.full(len(nr), math.sin(ga)), -math.cos(ga) * nr[:, 1], -math.cos(ga) * nr[:, 0]])] * 2, 1)
    u = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(A, axis=0).T))])
    g.grid(M, V, N, np.stack([np.stack([u * 0, u * 0 + 3.04], 1), np.stack([u, u], 1)], -1), ash=1.0, age=.28)
    # Rückwand mit Fächerfenster und Ornamentring
    q = Wand([(xb, r1), (xb, -r1)])
    f = Op(r1, 6.4, 14.5, 14.5001, 'arch', n=24)
    g.rect(q, 0, 2 * r1, 4.6, 14.5, 0, M, ash=1.0, age=.4)
    s = np.linspace(0, 2 * r1, 9 if lmlib.FLACH else 29)
    oben = 14.4 + np.sqrt(np.maximum(0, r1 ** 2 - (s - r1) ** 2))
    if lmlib.GROB:
        g.between(q, s, np.full_like(s, 14.4), np.maximum(oben, 14.41), 0, M, ash=0, age=.3)
        z = f.ss()
        g.between(q, z, f.lo(z), f.hi(z), .06, GL, age=0, ash=0)
    else:
        ring = [(r1 - r1 * math.cos(a), 14.45 + r1 * math.sin(a)) for a in np.linspace(0, math.pi, 29)]
        g.sweep(M, ring, [(0, 0), (-.08, .16), (-.35, .06), (-.55, .16), (-.80, .05), (-1.05, .16), (-1.30, .14), (-1.42, 0), (-1.42, -.4)], w=q, plane='v', ash=0, age=.18)
        z = f.ss()
        g.between(q, z, f.lo(z), f.hi(z), -.34, GL, age=0, ash=0)
        g.poly(M, [(xb, 14.5, 3.2), (xb, 14.5, -3.2), (xb - .4, 14.5, -3.2), (xb - .4, 14.5, 3.2)], n=(0, 1, 0), ash=0, age=.6)
        P = lambda a, b: (xb - .28, b, r1 - a)
        for i in range(1, 9):                                # geschwungene Fächersprossen
            a = math.pi * i / 9
            g.tube(M, [P(r1 - math.cos(a + .35 * (1 - f_) * (1 if a < math.pi / 2 else -1)) * 3.25 * f_, 14.5 + math.sin(a + .35 * (1 - f_) * (1 if a < math.pi / 2 else -1)) * 3.25 * f_) for f_ in (.24, .5, .75, 1.0)], .075, 5, ash=0, age=.5)
        g.tube(M, [P(r1 - .80 * math.cos(a), 14.5 + .80 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], .08, 5, ash=0, age=.5)
    altartrommel(g)


def altartrommel(g):
    """halbrunder Vorbau in der Nische mit Inschriftbrüstung, darauf Kreuz und Lamm"""
    c, r = (20.75, 0.0), 2.6
    k = dict(ash=0, age=.35)
    W = Wand(bogen(*c, r, 90, -90, 16), glatt=True, ds=.9)
    g.sweep(M, W.teil(0, W.L), [(0, 12.3), (.05, 12.35), (.05, 13.85), (.13, 13.92), (.13, 14.12), (-r, 14.16)] if lmlib.FLACH else [(0, 12.3), (.05, 12.35), (.05, 13.85), (.13, 13.92), (.13, 14.12), (-.5, 14.16)], **k)
    if not lmlib.FLACH:
        g.lathe(M, c, [(r - .4, 14.15), (0, 14.16)], 16, -90, 90, **k)
    g.sweep(M, W.teil(0, W.L), [(-.7, 11.75), (.0, 11.75), (.10, 11.9), (.10, 12.2), (0, 12.3)], ash=0, age=.6)
    I = Wand(bogen(*c, r - .75, 90, -90, 10), glatt=True, ds=.9)
    g.rect(I, 0, I.L, 9.0, 11.8, 0, GL, age=0, ash=0)
    if not lmlib.FLACH:
        for i in range(6):
            s = W.L * (i + .5) / 6
            x, z = W.xz(s, -.36)
            g.lathe(M, (x, z), [(.28, 9.0), (.24, 9.15), (.21, 9.3), (.19, 11.2)], 8, **k)
            g.box(W, s - .34, s + .34, 11.2, 11.76, -.72, .04, M, c=.05, ash=0, age=.7)
    g.sweep(M, W.teil(0, W.L), [(.42, 6.6), (.30, 7.4), (.12, 8.7), (.05, 9.0), (-.9, 9.02)], ash=1.0, age=.75, uvy=True)
    kreuz(g, (20.55, 0.0), 14.1, 19.5, 1.05, 18.55, .42, .36, mat=M)
    g.box(Wand([(22.5, 1.0), (22.5, -1.0)]), 0, 2.0, 14.1, 14.42, -.9, 0, M, **k)
    g.fig('panther_a', 22.05, 14.42, .1, 0.0, 1.9, M)     # schreitendes Tier mit langem Schweif, vermutlich ein Löwe; Vereinfachung


def apsis(g):
    cx, r, h = 23.1, 4.82, 4.0
    a = math.degrees(math.asin(h / r))
    P = [(24.6, 5.92), (25.78, 5.92), (25.78, h)] + bogen(cx, 0, r, a, -a, 16)[1:-1] + [(25.78, -h), (25.78, -5.92), (24.6, -5.92)]
    W = Wand(bogen(cx, 0, r, a, -a, 20), glatt=True, ds=.8)
    k = dict(mat=M, ash=0, age=.55)
    ops = []
    for i in range(6):
        o = Op(W.L / 2 + (i - 2.5) * r * math.radians(17.5), .74, 2.3, 4.0)
        g.fenster(W, o, dep=.30, glas=GL, holz=None if lmlib.GROB else 'SprosseHell', cols=2, rows=3, rahmen=.07, bar=.035, **k)
        ops.append(o)
    g.panel(W, 0, W.L, UK, 4.6, ops, 0, M, **WAND)
    for q in ([(24.6, 5.92), (25.78, 5.92), (25.78, h)], [(25.78, -h), (25.78, -5.92), (24.6, -5.92)]):
        w = Wand(q)
        g.rect(w, 0, w.L, UK, 4.6, 0, M, **WAND)
    g.sweep(M, P, [(.16, UK), (.16, 1.3), (.02, 1.5)], uvy=True, ash=1.0, age=.8)
    g.sweep(M, P, [(0, 2.05), (.10, 2.1), (.10, 2.26), (0, 2.3)], ash=0, age=.75)
    g.sweep(M, P, [(0, 4.55), (.08, 4.6), (.10, 4.85), (.30, 5.0), (.32, 5.16), (.32, 5.21), (-.1, 5.21)], ash=0, age=.7)
    if not lmlib.GROB:
        for i in range(7):
            kopf(g, W, W.L / 2 + (i - 3) * r * math.radians(17.5), 4.72, .15, .34, M, age=.6)
    E = np.array([(25.6, 5.2, 6.2), (26.1, 5.2, 6.2), (26.1, 5.2, 4.25)] + [(x, 5.2, z) for x, z in bogen(cx, 0, r + .32, a, -a, 6 if lmlib.FLACH else 16)] + [(26.1, 5.2, -4.25), (26.1, 5.2, -6.2), (25.6, 5.2, -6.2)])
    n = len(E)
    f = np.linspace(2.5, -2.5, n)
    B = np.column_stack([24.25 - .06 * f ** 2, np.full(n, 8.0), f])
    regel(g, DACH, E, B, ash=0, age=.35)
    g.dach(DACH, [(22.6, 8.0, -2.5), (22.6, 8.0, 2.5)] + [tuple(p) for p in B[:: 3 if lmlib.FLACH else 1]], ash=0, age=.35)
    for q in (0, -1):                                        # Flanken zu den Pavillons
        g.dach(DACH, [tuple(E[q]), tuple(B[q]), (22.6, 8.0, B[q][2]), (22.6, 5.2 + .8, E[q][2])], ash=0, age=.35)


def kollision(g):
    a = math.degrees(math.asin(5.34 / FR))
    g.kol([(-18.0, -7.33), (-26.5, -7.33)] + bogen(FX, 0, FR, 180 + a, 180 - a, 6) + [(-26.5, 7.33), (-18.0, 7.33)], UK, 16.0)
    g.kol(quadrat(-3.9, 0, 18.6, 10.3), UK, 16.0)
    for q in (-1, 1):
        g.kol([(x, q * z) for x, z in quadrat(*TC, TA)][::q], UK, 21.0)
        g.kol([(x, q * z) for x, z in [(-10.5, 6), (-10.5, 11.97)] + bogen(0, KZ, KR, 144, 36, 8) + [(10.25, 11.97), (10.25, 6)]][::q], UK, 15.0)
        g.kol([(x, q * z) for x, z in quadrat(*OT, OA)][::q], UK, 52.0)
        g.kol([(x, q * z) for x, z in quadrat(23.1, 8.3, 1.7, 2.42)][::q], UK, 11.0)
    g.kol(quadrat(18.2, 0, 3.5, 6.0), 20.4, 26.3)
    g.kol([(19.0, 6), (25.78, 6)] + bogen(23.1, 0, 4.82, 56, -56, 6) + [(25.78, -6), (19.0, -6)], UK, 7.0)
    for i in range(5):
        y, b = .62 - .155 * i, i * .36
        g.boden([(-26.9, -3.1 - b), (-30.9 - b, -3.1 - b), (-30.9 - b, 3.1 + b), (-26.9, 3.1 + b)], y)


def steinbild(P, N):
    """Aus den Fotos gemessen: Osttürme nach Osten mittelbraun bis in die Laterne, übrige Seiten schwarz; Konchen und Schiff unten heller"""
    x, y, a = P[:, 0], P[:, 1], np.abs(P[:, 2])
    d = np.where((x > 14) & (a > 5.4) & (y > 43), -.26 * np.clip(N[:, 0], 0, 1), 0.0)
    d += np.where((x < -18) & (a > 6.5) & (y > 21.2) & (y < 22.9) & (N[:, 1] > .35), -.38, 0.0)      # helle Schichten der Türmchenkuppeln
    # Südseite unterhalb der Attika hell (Foto vom 8.12.2017): Türmchenschaft und Schiffswand; dieselben Pfeiler sind nach Westen schwarz
    t = np.clip((15.5 - y) / 2, 0, 1) * np.clip((y - 1.2) / 1.5, 0, 1) * (P[:, 2] > 6)
    d -= np.where((x < -12) & (N[:, 2] > .6), .46, np.where((x >= -12) & (x < 13) & (N[:, 2] > .3), .10, 0.0)) * t
    return d + np.where((np.abs(x) < 9) & (a > 10) & (y < 13), np.interp(y, [1.4, 3, 8, 12.5], [-.10, -.14, -.06, 0]), 0.0)


def bau():
    g = Geo()
    westfront(g)
    daecher(g)
    ostwand(g)
    apsis(g)
    h = Geo()
    tuermchen(h)
    altersverlauf(h, M, [(0, -.15), (1.6, -.42), (11.5, -.50), (13.5, -.15), (15.0, 0)])
    schiffswand(h)
    pfeiler(h, -10.52, -8.35)
    pfeiler(h, 8.12, 10.28)
    konche(h)
    pavillon(h)
    anfuegen(g, h)
    spiegeln(g, h)
    s, n = Geo(), Geo()
    ostturm(s, True)
    ostturm(n, False)
    anfuegen(g, s)
    spiegeln(g, n)
    farbbild(g, M, steinbild)
    if not lmlib.GROB:
        kollision(g)
    return g


def umriss():
    """Umrissstufe ab 600 m: geschlossene Körper, Öffnungen nur als dunkle Felder"""
    g = Geo()
    k, d = dict(ash=0, age=.80), dict(ash=0, age=.35)

    def koerper(P, y0, y1, **q):
        for w in seiten(P):
            g.rect(w, 0, w.L, y0, y1, 0, M, **(q or k))
    a = math.degrees(math.asin(5.34 / FR))
    koerper([(-18.0, -7.33), (-26.5, -7.33)] + bogen(FX, 0, FR, 180 + a, 180 - a, 6) + [(-26.5, 7.33), (-18.0, 7.33)], UK, RI, ash=0, age=.54)
    koerper(quadrat(-1.8, 0, 16.5, 10.2), UK, RI, ash=0, age=.40)
    w = Wand([(-28.0, -2.5), (-28.0, 2.5)])                  # Portalachse: Nische, Vorbau, Tür
    g.rect(w, .1, 4.9, 7.4, 11.4, 0, 'Mosaik', age=.5, ash=0)
    g.rect(w, 1.7, 3.3, 7.4, 10.2, .1, M, ash=0, age=.95)
    koerper([(-27.0, 2.6), (-27.0, -2.6), (-28.72, -2.6), (-28.72, 2.6)], -.2, 6.5, ash=0, age=.85)
    g.poly(M, [(-28.72, 6.5, 2.6), (-27.0, 6.5, 2.6), (-27.0, 6.5, -2.6), (-28.72, 6.5, -2.6)], n=(0, 1, 0), ash=0, age=1)
    w = Wand([(-28.72, -2.6), (-28.72, 2.6)])
    g.rect(w, 1.0, 4.2, .6, 4.9, .05, M, ash=0, age=.1)
    g.rect(w, 1.34, 3.86, .6, 4.2, .10, 'TuerGruen', age=0, ash=0)
    e = [(-20.0, -7.6), (-26.7, -7.6)] + bogen(FX, 0, FR + .3, 180 + a, 180 - a, 6) + [(-26.7, 7.6), (-20.0, 7.6)]
    g.sweep(CU, e, [(0, RI - .3), (.05, RI + .02), (-.3, RI + .04)], ash=0, age=.2)
    dach_ring(g, DACH, [(quadrat(0, 0, 10.85), 17.18), (quadrat(0, 0, 3.6), 26.35), ([(0, 0)], 28.65)], **d)
    for q in (-1, 1):
        g.dach(DACH, [(-22.6, 14.85, q * 10.0), (14.85, 14.85, q * 10.0), (14.85, 24.95, 0), (-15.2, 24.95, 0)], **d)
    g.dach(DACH, [(-22.6, 14.85, 10.0), (-15.2, 24.95, 0), (-22.6, 14.85, -10.0)], **d)
    E = np.array([(-16.2, RI, -7.5), (-26.6, RI, -7.5)] + [(x, RI, z) for x, z in bogen(FX, 0, FR + .15, 180 + a, 180 - a, 6)] + [(-26.6, RI, 7.5), (-16.2, RI, 7.5)])
    regel(g, DACH, E, np.array([(-16.5, 23.0, 0)] + [(-20.75, 23.3, 0)] * (len(E) - 2) + [(-16.5, 23.0, 0)]), **d)
    g.lathe(M, (20.75, 0), [(2.6, 9.0), (2.7, 14.1), (0, 14.15)], 6, -90, 90, ash=0, age=.4)
    w = Wand([(21.76, 6.0), (21.76, -6.0)])
    bg = Op(6, 11.9, 6.0, 14.4, 'arch', n=10)
    g.panel(w, 0, 12, UK, 27.1, [bg], 0, M, **k)
    v = Wand([(14.72, -6.0), (14.72, 6.0)])
    g.rect(v, 0, 12, 14, 27.1, 0, M, **k)
    g.poly(M, [(14.7, 27.1, -6), (21.8, 27.1, -6), (21.8, 27.1, 6), (14.7, 27.1, 6)], n=(0, 1, 0), **k)
    b = Wand([(19.0, 6.0), (19.0, -6.0)])
    g.rect(b, 0, 12, 6, 23, 0, M, ash=0, age=.32)
    z = Op(6, 6.4, 14.5, 14.5001, 'arch', n=8)
    s = z.ss()
    g.between(b, s, z.lo(s), z.hi(s), .1, GL, age=0, ash=0)
    P = [(24.6, 5.92), (25.78, 5.92)] + bogen(23.1, 0, 4.82, 56, -56, 5) + [(25.78, -5.92), (24.6, -5.92)]
    koerper(P, UK, 5.2)
    dach_ring(g, DACH, [(P, 5.2), ([(min(x, 24.2) - .8 * (abs(q) > 5), max(-2.5, min(2.5, q))) for x, q in P], 8.0), ([(23.4, 0)], 8.05)], **d)
    for q in (-1, 1):
        h = Geo()
        c = bogen(0, KZ, KR, 144, 36, 9)
        w = Wand(c)
        g_ = h
        g_.rect(w, 0, w.L, UK, RI, 0, M, ash=0, age=.52)
        for i in range(-3, 4):
            o = w.L / 2 + i * KR * math.radians(12.4)
            g_.rect(w, o - .7, o + .7, 4.5, 11.1, .16, 'GlasMilch', age=0, ash=0)
        B = np.array([(x, RI, z_) for x, z_ in bogen(0, KZ, KR + .22, 144, 36, 9)])
        regel(g_, DACH, B, np.repeat([[0, 24.5, 9.1]], len(B), 0), **d)
        g_.sweep(CU, bogen(0, KZ, KR + .25, 144, 36, 9), [(0, RI - .3), (.05, RI + .02), (-.3, RI + .04)], ash=0, age=.2)
        for s_, i in ((-1, 0), (1, -1)):
            g_.dach(DACH, [tuple(B[i]), (0, 24.5, 9.1), (0, 24.5, 3.5), (s_ * 8.6, RI, 3.5)], **d)
        for x in (-9.43, 9.2):
            for w in seiten(quadrat(x, 11.0, 1.1, .97))[:4]:
                g_.rect(w, 0, w.L, UK, 15.8, 0, M, **k)
        # Türmchen und Osttürme mit offener Laterne
        for C, A, y0, y1, rt, ob, ku in ((TC, TA, UK, 15.2, 2.5, (17.5, 19.65, 20.55), [(2.45, 20.6), (1.95, 21.7), (.75, 23.2), (.62, 24.6), (0, 24.9)]),
                                         (OT, OA, UK, 43.7, 3.35, (46.2, 50.5, 51.75), [(3.35, 51.8), (2.95, 53.2), (2.2, 54.6), (.95, 56.45), (1.05, 58.7), (.62, 59.6), (.75, 60.5), (.2, 61.0)])):
            for i, w in enumerate(seiten(quadrat(*C, A))):  # Türmchen unten hell, Osttürme nach Osten mittelbraun
                if C is TC:
                    g_.rect(w, 0, w.L, y0, 12.5, 0, M, ash=0, age=.44)
                    g_.rect(w, 0, w.L, 12.5, y1, 0, M, ash=0, age=.90)
                else:
                    g_.rect(w, 0, w.L, y0, y1, 0, M, ash=0, age=(.92, .55, .92, .98)[i])
            g_.poly(M, [(x, y1, z) for x, z in quadrat(*C, A)], n=(0, 1, 0), ash=0, age=1)
            g_.lathe(M, C, [(A * 1.2, y1), (rt * 1.02, y1 + 1.5), (rt, ob[0])], 8, 22.5, 382.5, ash=0, age=1)
            for y, q_ in ((ob[0], 1), (ob[1], -1)):          # Boden und Untersicht der offenen Laterne
                g_.poly(M, [(C[0] + rt * math.cos(a_), y, C[1] + rt * math.sin(a_)) for a_ in np.radians(np.arange(8) * 45 + 22.5)], n=(0, q_, 0), ash=0, age=1)
            for f in (45, 135, 225, 315):                    # Eckpfeiler, dazwischen Himmel
                f_ = math.radians(f)
                o, e, b = np.array([math.cos(f_), math.sin(f_)]), np.array([-math.sin(f_), math.cos(f_)]), rt * .22
                P = [tuple(np.array(C) + o * a_ + e * b_) for a_, b_ in ((rt * .7, b), (rt * 1.05, b), (rt * 1.05, -b), (rt * .7, -b))]
                for k_ in range(4):
                    v = Wand([P[k_], P[(k_ + 1) % 4]])
                    g_.rect(v, 0, v.L, ob[0], ob[1], 0, M, ash=0, age=.88)
            for v in seiten(quadrat(*C, rt * .9)):           # Säulen als schmale Felder, sonst steht der Himmel in der Laterne
                for s_ in (-1, 1):
                    g_.rect(v, v.L / 2 + s_ * rt * .355 - rt * .085, v.L / 2 + s_ * rt * .355 + rt * .085, ob[0], ob[1], 0, M, ash=0, age=1)
            g_.lathe(M, C, [(rt, ob[1])] + ku, 8, 22.5, 382.5, ash=0, age=.95)
            if C is OT:
                for w in seiten(quadrat(*C, A)):
                    g_.rect(w, A - .7, A + .7, 26.8, 31.0, .05, 'LadenBraun', age=.5, ash=0)
                    if q == 1:
                        g_.scheibe(w, A, 37.3, [(1.3, .08), (0, .081)], 8, 'Zifferblatt', age=0, ash=0)
                alt, lmlib.GROB = lmlib.GROB, .3
                kreuz(g_, C, 60.95, 65.2, .87, 63.95, .46, .40)
                lmlib.GROB = alt
        R = quadrat(23.1, 8.3, 1.7, 2.42)
        for w in seiten(R):
            g_.rect(w, 0, w.L, UK, 9.5, 0, M, ash=0, age=.65)
        dach_ring(g_, M, [(quadrat(23.2, 8.3, 1.95, 2.72), 9.5), (quadrat(22.9, 8.2, 1.2, 1.7), 11.5), ([(22.7, 7.9)], 13.05)], ash=0, age=.98)
        if q == 1:
            anfuegen(g, h)
        else:
            spiegeln(g, h)
    farbbild(g, M, steinbild)
    return g
