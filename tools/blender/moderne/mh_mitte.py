"""Mitteltrakt des Militärhistorischen Museums mit dem Triumphbogen über dem Eingang"""
from mhlib import *
from mhlib import _rand, _sauber
from oslib import kreuzgewoelbe

MITTE = (0.0, -8.0)
INFO = info('mh_mitte.glb', MITTE, notes='Militärhistorisches Museum, Mittelbau')
C0 = -.10                                                   # Mitte des Risalits
RA, RB, RP = 15.33, 10.28, 3.38                             # Kanten: äußere Teile, Säulenteile, Portalfeld
VA, VB, VP = 4.99, 6.34, 5.20                               # ihre Fluchten
AX_A, AX_B = 12.2, 6.9
PAARE = ((8.18, 10.28), (3.76, 5.86))                       # Postamente der Säulenpaare
SAEULEN = (9.62, 8.53, 5.23, 4.12)
VS, VG = 5.70, 6.16                                         # Säulenachse und Front des Gebälks darüber
LOG_S, LOG_V = 3.70, .05                                    # Seitenwand und Rückwand der Loggia
BOG, KAEMPFER = 2.58, 16.51
AK, AO = 20.46, 21.45                                       # Attika: Unterkante des Kranzes, Oberkante
ATT = 9.87
ENDE_W, ENDE_O = -35.85, 35.65                              # hier übernehmen die Flügel


def wand(a, b):
    return Wand([a, b])


def hauptfront(g):
    """Front zu beiden Seiten des Risalits"""
    for sg in (-1, 1):
        a, b = (ENDE_W, C0 - RA) if sg < 0 else (C0 + RA, ENDE_O)
        w = wand((a, 0), (b, 0))
        achsen = [C0 + sg * (17.14 + A * i) - a for i in range(4)]
        pil = [C0 + sg * (19.66 + A * i) - a for i in range(4)]
        if sg < 0:
            achsen, pil = achsen[::-1], pil[::-1]
        x = achsen[::-1] if sg < 0 else achsen
        t = erdgeschoss(g, w, 0, w.L, achsen)
        arten = {c: ('seg', 'drei')[i % 2] for i, c in enumerate(x)}
        ops = []
        for i, c in enumerate(achsen):
            ops.append(grossfenster(g, w, c, arten[c], 2 if i == 2 else 5))
            ops += doppelfenster(g, w, c, raum=2 if i == 2 else 5)
        lochwand(g, w, 0, w.L, GK1, AR, ops, mat=PUTZ, **P)
        if not lmlib.GROB:
            g.sweep(PUTZ, [(0, 0), (w.L, 0)], [(0, FB - .14), (.05, FB - .11), (.05, FB - .02), (0, FB)], w=w, smooth=False, **PS)
        for s in pil:
            pilaster(g, w, s)
        gesimse(g, w, 0, w.L, tueren=t)
        for i, c in enumerate(achsen):
            lueftung(g, w, c + sg * .15)
        fallrohr(g, w, (w.L - .33) if sg < 0 else .33)
        rinne(g, (a, 0), (b, 0))


def risalit_aussen(g, sg):
    """äußerer Teil des Risalits mit seiner Seitenwand"""
    q = lambda s: C0 + sg * s
    # Erdgeschoss vorn, Seitenwand, Rücksprung zum Säulenteil
    a, b = sorted((q(RB), q(RA)))
    w = wand((a, VA), (b, VA))
    c = q(AX_A) - a
    erdgeschoss(g, w, 0, w.L, [c])
    e = (True, False) if sg < 0 else (False, True)
    s = wand((q(RA), 0), (q(RA), VA)) if sg < 0 else wand((q(RA), VA), (q(RA), 0))
    cs = 2.24 if sg < 0 else VA - 2.24
    erdgeschoss(g, s, 0, s.L, [cs])
    p = q(14.72) - a
    ops = [grossfenster(g, w, c, 'drei')] + doppelfenster(g, w, c)
    lochwand(g, w, 0, w.L, GK1, AR, ops, mat=PUTZ, **P)
    ops = [grossfenster(g, s, cs, 'seg')] + doppelfenster(g, s, cs)
    lochwand(g, s, 0, s.L, GK1, AR, ops, mat=PUTZ, **P)
    # Eckpilaster: ein Körper um die Ecke, deshalb auf beiden Wänden mit derselben Kante
    pilaster(g, w, p)
    pilaster(g, s, .42 if sg > 0 else s.L - .42)
    pilaster(g, s, .30 if sg < 0 else s.L - .30, b=.52)
    # Sockel und Gurt laufen um die Ecke
    Q = [(q(RB), VA), (q(RA), VA), (q(RA), 0)]
    Q = Q if sg > 0 else Q[::-1]
    unten_um(g, Q)
    if not lmlib.GROB:
        g.sweep(PUTZ, Q, [(0, FB - .14), (.05, FB - .11), (.05, FB - .02), (0, FB)], smooth=False, **PS)
        lueftung(g, s, cs + (.4 if sg < 0 else -.4))


def unten_um(g, Q, tueren=()):
    """Sockel und Gurtgesims entlang eines Grundrisszugs"""
    g.sweep(SOCKEL, Q, SOCKELPROFIL[:4], smooth=False, age=.5, ash=0)
    g.sweep(PUTZ, Q, SOCKELPROFIL[3:], smooth=False, **PS)
    g.sweep(PUTZ, Q, GURT, smooth=False, **PS)


def saeulenteil(g, sg):
    """vorgezogenes Erdgeschoss unter den Säulen, darüber Säulenpaare vor der zurückliegenden Wand"""
    q = lambda s: C0 + sg * s
    a, b = sorted((q(RP), q(RB)))
    w = wand((a, VB), (b, VB))
    c = q(AX_B) - a
    erdgeschoss(g, w, 0, w.L, [c])
    # schmale Rücksprünge außen und zum Portal
    for s, v in ((RB, VA), (RP, VP)):
        an, bis = (v, VB) if (sg < 0) == (s == RB) else (VB, v)
        r = wand((q(s), an), (q(s), bis))
        g.rect(r, 0, r.L, SO, GU0 + .02, 0, PUTZ, **P)
        if not lmlib.GROB:
            quaderung(g, r, 0, r.L, [])
    Q = [(q(RP), VP), (q(RP), VB), (q(RB), VB), (q(RB), VA)]
    unten_um(g, Q if sg > 0 else Q[::-1])
    # Wand dahinter
    a, b = sorted((q(LOG_S), q(RB)))
    o = wand((a, VA), (b, VA))
    c = q(AX_B) - a
    ops = [grossfenster(g, o, c, 'seg', 3, schlicht=True)] + doppelfenster(g, o, c)
    lochwand(g, o, 0, o.L, GK1, AR, ops, mat=PUTZ, **P)
    x0, x1 = sorted((q(RP), q(RB)))
    deckel(g, PUTZ, eck(x0, x1, VA, VB), GK1 + .02, **PS)   # Oberseite des Gurtgesimses
    for u, o_ in PAARE:
        s0, s1 = sorted((q(u), q(o_)))
        z = wand((s0, VA), (s1, VA))
        L = z.L
        t = VG + .14 - VA
        prof = [(.03, GK1), (.03, GK1 + .08), (0, GK1 + .10), (0, 7.24), (.04, 7.28), (.04, 7.40), (0, 7.43)]
        g.sweep(PUTZ, [(0, 0), (0, t), (L, t), (L, 0)], prof if not lmlib.GROB else [(0, GK1), (0, 7.43)], w=z, smooth=False, **P)
        deckel(g, PUTZ, eck(s0, s1, VA, VA + t), 7.43, **PS)
        if not lmlib.GROB:                                  # Pilasterstreifen hinter den Säulen
            g.box(z, .10, L - .10, 7.43, AR, 0, .07, PUTZ, faces='flr', **P)
            g.sweep(PUTZ, [(.10, 0), (.10, .07), (L - .10, .07), (L - .10, 0)], [(0, 13.42), (.05, 13.45), (.05, 13.52), (0, 13.55)], w=z, smooth=False, **PS)
        for s in SAEULEN:
            if u < s < o_:
                saeule(g, (q(s) - s0, VS - VA), z)
        # Unterseite des Gebälks über den Säulen
        deckel(g, PUTZ, eck(s0, s1, VA, VG), AR, False, **P)
        # Postament der Attika
        t = 5.98 - VA
        g.sweep(PUTZ, [(.02, 0), (.02, t), (L - .02, t), (L - .02, 0)], [(.02, KR1), (.02, KR1 + .10), (0, KR1 + .12), (0, 16.44), (.04, 16.47), (.04, 16.54), (0, 16.57)] if not lmlib.GROB else [(0, KR1), (0, 16.57)], w=z, smooth=False, **PS)
        deckel(g, PUTZ, eck(s0 + .02, s1 - .02, VA - .3, VA + t), 16.57, **PS)


def gebaelk(g):
    """Gebälk: läuft über Risalit und Säulenpaare und um die Loggia herum"""
    re = [(LOG_BO, LOG_V), (LOG_BO, 5.25), (PAARE[1][0], 5.25), (PAARE[1][0], VG), (PAARE[1][1], VG), (PAARE[1][1], VA), (PAARE[0][0], VA), (PAARE[0][0], VG),
          (PAARE[0][1], VG), (PAARE[0][1], VA), (RA, VA), (RA, 0)]
    li = [(-s, v) for s, v in re][::-1]
    Q = [(C0 + s, v) for s, v in li + re]
    g.sweep(PUTZ, Q, KRANZ, smooth=False, **PS)
    # Oberseite zwischen Kranz und Attika
    for sg in (-1, 1):
        for u, o, v in ((LOG_BO, PAARE[1][0], 5.25), (PAARE[1][1], PAARE[0][0], VA)):
            s0, s1 = sorted((C0 + sg * u, C0 + sg * o))
            deckel(g, PUTZ, eck(s0, s1, v - .5, v), KR1 + .04, **PS)
        # Attikaband der äußeren Teile
        s0, s1 = sorted((C0 + sg * ATT, C0 + sg * (RA - .10)))
        w = wand((s0, VA - .10), (s1, VA - .10))
        g.rect(w, 0, w.L, KR1, AT, 0, PUTZ, **P)
        e = C0 + sg * (RA - .10)
        w = wand((e, 0), (e, VA - .10)) if sg < 0 else wand((e, VA - .10), (e, 0))
        g.rect(w, 0, w.L, KR1, AT, 0, PUTZ, **P)
        lueftung(g, Wand([(p[0], p[1]) for p in ([(e, 0), (e, VA - .10)] if sg < 0 else [(e, VA - .10), (e, 0)])]), 2.6 if sg < 0 else w.L - 2.6)
        a, b = (C0 + sg * RA, 0), (C0 + sg * RA, VA)
        rinne(g, *((a, b) if sg < 0 else (b, a)))
        a, b = (C0 + sg * (ATT + .02), VA), (C0 + sg * RA, VA)
        rinne(g, *((b, a) if sg < 0 else (a, b)))


KONS = [(0, 19.88), (.06, 19.89), (.13, 19.97), (.12, 20.08), (.20, 20.20), (.36, 20.28), (.42, 20.36), (.42, AK), (0, AK)]
LOG_BO = 2.60                                               # Innenkante des Gebälks in der Loggia


def attika(g):
    """hohe Attika mit dem Bogen, Kränzen und Konsolgesims"""
    w = wand((C0 - ATT, VA), (C0 + ATT, VA))
    m = ATT
    bogen_ = Op(m, 2 * BOG, KAEMPFER, KAEMPFER + .001, 'arch')
    ys, ye = KR1 + .02, AK + .3
    unten = Op(m, 2 * BOG, ys, KAEMPFER, 'rect')
    # Wand um den Bogen herum
    for a, b in ((0, m - BOG), (m + BOG, 2 * m)):
        g.rect(w, a, b, ys, ye, 0, PUTZ, **P)
    t = np.linspace(-1, 1, 25 if not lmlib.GROB else 11)
    s = m + BOG * np.sin(t * math.pi / 2)
    g.between(w, s, KAEMPFER + np.sqrt(np.maximum(0, BOG ** 2 - (s - m) ** 2)), np.full(len(s), ye), 0, PUTZ, **P)
    pfeiler = [(m + x0, m + x1) for x0, x1 in ((-ATT, -8.18), (-5.48, -3.86), (3.86, 5.48), (8.18, ATT))]
    tief = .12
    for a, b in pfeiler:
        if not lmlib.FLACH:
            g.box(w, a, b, ys, 19.82, 0, tief, PUTZ, faces='flr', **P)
    if not lmlib.GROB:
        for a, b in ((m - 8.02, m - 5.64), (m + 5.64, m + 8.02)):
            feld(g, w, a + .12, b - .12, 16.62, 19.52, tief=.03, br=.05)
            feld(g, w, a + .30, b - .30, 16.80, 19.34)
    # Gesimse: Halsprofil, Konsolen, Kranz; über den Pfeilern verkröpft
    lauf = [(0, 0)]
    for a, b in pfeiler:
        lauf += [(a, 0), (a, tief), (b, tief), (b, 0)]
    lauf = lauf[1:-1] if not lmlib.GROB else [(0, 0), (2 * ATT, 0)]
    um = [(0, -1.35)] + lauf + [(2 * ATT, -1.35)]
    um = [p for i, p in enumerate(um) if i == 0 or math.dist(p, um[i - 1]) > 1e-4]
    if not lmlib.GROB:
        g.sweep(PUTZ, um, [(0, 19.70), (.05, 19.72), (.05, 19.79), (0, 19.82)], w=w, smooth=False, **PS)
        g.sweep(PUTZ, um, [(0, 19.84), (.05, 19.85), (.07, 19.89), (.07, AK), (0, AK)], w=w, smooth=False, **PS)
        n = 29
        for i in range(n):
            s = .33 + (2 * ATT - .66) * i / (n - 1)
            v = tief if any(a - .05 < s < b + .05 for a, b in pfeiler) else 0
            g.sweep(PUTZ, [(s - .11, v + .05), (s + .11, v + .05)], KONS, w=w, caps=True, smooth=False, **PS)
        for sg in (0, 1):                                   # Konsolen an den Schmalseiten
            r = wand((C0 - ATT, VA - 1.35), (C0 - ATT, VA)) if sg == 0 else wand((C0 + ATT, VA), (C0 + ATT, VA - 1.35))
            for s in (.30, .97):
                s = r.L - s if sg == 0 else s
                g.sweep(PUTZ, [(s - .11, .05), (s + .11, .05)], KONS, w=r, caps=True, smooth=False, **PS)
    g.sweep(PUTZ, um, [(0, AK), (.50, AK), (.50, AK + .20), (.54, AK + .24), (.58, AK + .34), (.58, AK + .40), (.02, AK + .50), (.02, AO - .16), (-.25, AO - .14)] if not lmlib.GROB else [(0, AK - .6), (.5, AK), (.5, AK + .4), (0, AK + .5), (0, AO - .15)], w=w, smooth=False, **PS)
    deckel(g, 'MhZink', eck(C0 - ATT, C0 + ATT, VA - 1.35, VA + .05), AO - .14)
    for a, b in pfeiler:                                    # niedrige Aufsätze über den Pfeilern
        if not lmlib.FLACH:
            g.box(w, a + .05, b - .05, AO - .16, AO, -.55, .12, PUTZ, faces='flrt', **PS)
            r = rueckwand(w, a + .05, b - .05, -.55)
            g.rect(r, 0, r.L, AO - .16, AO, 0, PUTZ, **PS)
    # Schmalseiten und Rückwand über dem Dach
    for a, b in (((C0 - ATT, VA - 1.35), (C0 - ATT, VA)), ((C0 + ATT, VA), (C0 + ATT, VA - 1.35))):
        r = wand(a, b)
        g.rect(r, 0, r.L, KR1, AK + .5, 0, PUTZ, **P)
    r = wand((C0 + ATT, VA - 1.35), (C0 - ATT, VA - 1.35))      # Rückwand nur über dem Dach, darunter liegt die Tonne
    s = np.array([0, ATT, 2 * ATT])
    g.between(r, s, 20.36 - .232 * np.abs(s - ATT), np.full(3, AO - .14), 0, PUTZ, **P)
    schmuck(g, w, m)


def rueckwand(w, s0, s1, d):
    return Wand([w.xz(s1, d), w.xz(s0, d)])


def schmuck(g, w, m):
    """Archivolte, Schlussstein, Kränze mit Bändern"""
    n = 28 if not lmlib.GROB else 10
    bog = [(m - BOG * math.cos(math.pi * i / n), KAEMPFER + BOG * math.sin(math.pi * i / n)) for i in range(n + 1)]
    pfad = [(m - BOG, 16.62)] + bog[1:-1] + [(m + BOG, 16.62)]
    for sg in (-1, 1):                                      # Sockelstück, auf dem die Archivolte aufsitzt
        a, b = sorted((m + sg * BOG, m + sg * (BOG + .62)))
        g.box(w, a, b, KR1, 16.62, 0, .16, PUTZ, faces='flrt', **PS)
    if lmlib.GROB:
        if not lmlib.FLACH:
            g.sweep(PUTZ, pfad, [(.46, 0), (.46, .10), (0, .10)], w=w, plane='v', **P)
        return
    g.sweep(PUTZ, pfad, [(.46, 0), (.46, .06), (.41, .12), (.35, .12), (.32, .07), (.20, .06), (.18, .10), (.07, .09), (.04, .13), (0, .13), (0, 0)], w=w, plane='v', **PS)
    g.box(w, m - .22, m + .22, KAEMPFER + BOG - .10, 19.52, 0, .24, PUTZ, faces='flrtb', **PS)
    konsole(g, w, m, KAEMPFER + BOG - .06, 19.48, .28, .36, PUTZ, **PS)
    vor, g.grp = g.grp, 'nah'
    rnd = random.Random(7)
    nn = w.n[0]
    tt = w.t[0]
    for sg in (-1, 1):
        c, y, R = m + sg * 3.06, 18.83, .40
        ring = [(*w.xz(c + R * math.cos(a), .09),) for a in np.linspace(0, 2 * math.pi, 25)]
        g.tube(PUTZ, [(x, y + R * math.sin(a), z) for (x, z), a in zip(ring, np.linspace(0, 2 * math.pi, 25))], .095, 7, **PS)
        for i in range(34):                                 # Blätter des Kranzes
            a = 2 * math.pi * i / 34
            r = R + (.05 if i % 2 else -.04)
            o = f3(w, c + r * math.cos(a), .13, y + r * math.sin(a))
            v = a + math.pi / 2 + (.5 if i % 2 else -.5)
            up = np.array([tt[0] * math.cos(v), math.sin(v), tt[1] * math.cos(v)])
            g.leaf(o, (nn[0], 0, nn[1]), up, .19, .12, .07, PUTZ, nu=3, nv=3, lobes=False, **PS)
        # Bänder: zwei lose Schleifen unter dem Kranz und zur Mitte hin
        for x0, y0, dx, dy in ((.0, -.50, .16 * sg, -1.15), (0, -.50, -.10 * sg, -.85), (-sg * .42, .22, -sg * .85, .30), (-sg * .42, .22, -sg * .62, .12)):
            pts = []
            for t in np.linspace(0, 1, 9):
                pts.append((c + x0 + dx * t + .10 * math.sin(t * 9), y + y0 + dy * t + (.05 * math.sin(t * 12) if abs(dx) > abs(dy) else 0)))
            quer = dy and abs(dy) > abs(dx)
            V = []
            for k_, (a, b) in enumerate(pts):
                br = .11 * (1 - .35 * k_ / 8) * (.75 + .45 * abs(math.sin(k_ * 1.1)))
                d = .07 + .06 * math.sin(k_ * 1.7)
                V.append([f3(w, a + (f * br if quer else 0), d + h_, b + (0 if quer else f * br)) for f, h_ in ((-1, -.05), (0, .06), (1, -.01))])
            V = np.array(V)
            N = np.cross(np.gradient(V, axis=0), np.gradient(V, axis=1))
            N *= np.sign(N @ np.array([nn[0], 0, nn[1]]))[..., None]
            N /= np.linalg.norm(N, axis=-1, keepdims=True)
            g.grid(PUTZ, V, N, np.stack(np.meshgrid(np.arange(9) * .1, [0, .1, .2], indexing='ij'), -1), **PS)
    g.grp = vor


def loggia(g):
    """offene Halle über dem Eingang mit Kassettentonne"""
    boden_y = GK1 + .02
    r = wand((C0 - LOG_S, LOG_V), (C0 + LOG_S, LOG_V))
    ops = [grossfenster(g, r, LOG_S, 'drei')]
    lochwand(g, r, 0, r.L, boden_y, AR, ops, mat=PUTZ, **P)
    deckel(g, 'MhPlatten', eck(C0 - LOG_S, C0 + LOG_S, LOG_V, VP), boden_y, age=.5, ash=0)
    t = wand((C0 - LOG_BO, LOG_V), (C0 + LOG_BO, LOG_V))
    # Bogenfeld
    s = np.linspace(0, t.L, 21 if not lmlib.GROB else 9)
    g.between(t, s, np.full(len(s), KR1), KAEMPFER + np.sqrt(np.maximum(0, LOG_BO ** 2 - (s - LOG_BO) ** 2)), 0, PUTZ, **P)
    if not lmlib.GROB:
        feld(g, t, LOG_BO - .62, LOG_BO + .62, 16.25, KAEMPFER + 2.1)
        for sg in (-1, 1):
            a, b = sorted((LOG_BO + sg * .85, LOG_BO + sg * 1.85))
            feld(g, t, a, b, 16.25, KAEMPFER + 1.45)
    for sg in (-1, 1):
        q = lambda s: C0 + sg * s
        l = wand((q(LOG_S), VA), (q(LOG_S), LOG_V)) if sg < 0 else wand((q(LOG_S), LOG_V), (q(LOG_S), VA))
        g.rect(l, 0, l.L, boden_y, AR, 0, PUTZ, **P)
        # Unterseite des seitlichen Gebälks, Säulen vorn und hinten, Pilaster dahinter
        s0, s1 = sorted((q(LOG_BO), q(LOG_S)))
        deckel(g, PUTZ, eck(s0, s1, LOG_V, 5.25), AR, False, **P)
        f = wand((s0, VA), (s1, VA))
        for v in (4.74, .62):
            saeule(g, (q(3.05) - s0, v - VA), f, y0=GK1 + .87)
            x = q(3.05) - s0
            g.box(f, x - .40, x + .40, boden_y, GK1 + .87, v - VA - .40, v - VA + .40, PUTZ, faces='flrt', **P)
            if not lmlib.GROB:
                x0 = (VA - v) if sg < 0 else (v - LOG_V)
                g.box(l, x0 - .30, x0 + .30, boden_y, AR, 0, .06, PUTZ, faces='flr', **P)
    # Balkonbrüstung
    b = wand((C0 - RP, VP), (C0 + RP, VP))
    d = -.16
    y = boden_y
    if lmlib.GROB:
        g.box(b, .2, b.L - .2, y, 7.26, d - .1, d + .1, PUTZ, faces='ft', **P)
        return tonne(g)
    m = b.L / 2
    for x in (m - 2.72, m - .98, m + .98, m + 2.72):
        g.box(b, x - .17, x + .17, y, 7.24, d - .14, d + .14, PUTZ, faces='flr', **P)
    g.sweep(PUTZ, [(0, d + .16), (b.L, d + .16)], [(-.02, 7.12), (.02, 7.14), (.05, 7.18), (.05, 7.26), (-.02, 7.29), (-.30, 7.29), (-.37, 7.26), (-.37, 7.18), (-.32, 7.12)], w=b, smooth=False, **PS)
    g.box(b, 0, b.L, y, y + .12, d - .15, d + .15, PUTZ, faces='ft', **PS)
    for x0, x1 in ((m - 2.55, m - 1.15), (m - .81, m + .81), (m + 1.15, m + 2.55)):
        n = int(round((x1 - x0) / .205))
        for i in range(n):
            x, z = b.xz(x0 + (x1 - x0) * (i + .5) / n, d)
            g.baluster(x, z, y + .12, 7.13 - y - .12, .072, 8, PUTZ, **PS)
    tonne(g)


def tonne(g):
    """Tonnengewölbe mit Kassetten, Blick von unten"""
    m, n, v0, v1 = 11, 6, LOG_V, VA
    if lmlib.GROB:
        m, n = 5, 1
    R, tief = LOG_BO, .10
    pt = lambda a, v, r: np.array([C0 - r * math.cos(a), KAEMPFER + r * math.sin(a), v])
    # lotrechter Streifen zwischen Gebälk und Kämpfer
    for sg in (-1, 1):
        x = C0 + sg * R
        w = wand((x, v1), (x, v0)) if sg < 0 else wand((x, v0), (x, v1))
        g.rect(w, 0, w.L, KR1, KAEMPFER, 0, PUTZ, **P)
    for i in range(m):
        a0, a1 = math.pi * i / m, math.pi * (i + 1) / m
        for j in range(n):
            z0, z1 = v0 + (v1 - v0) * j / n, v0 + (v1 - v0) * (j + 1) / n
            mitte = -np.array([-math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0])
            if lmlib.GROB:
                g.poly(PUTZ, [pt(a0, z0, R), pt(a1, z0, R), pt(a1, z1, R), pt(a0, z1, R)], uv=[[0, 0], [1, 0], [1, 1], [0, 1]], n=mitte, **P)
                continue
            b, c = (a1 - a0) * .12, (z1 - z0) * .11
            A4 = [(a0, z0), (a1, z0), (a1, z1), (a0, z1)]
            I4 = [(a0 + b, z0 + c), (a1 - b, z0 + c), (a1 - b, z1 - c), (a0 + b, z1 - c)]
            J4 = [(a0 + b * 1.5, z0 + c * 1.5), (a1 - b * 1.5, z0 + c * 1.5), (a1 - b * 1.5, z1 - c * 1.5), (a0 + b * 1.5, z1 - c * 1.5)]
            for k in range(4):
                l = (k + 1) % 4
                g.poly(PUTZ, [pt(*A4[k], R), pt(*A4[l], R), pt(*I4[l], R), pt(*I4[k], R)], n=mitte, **P)
                innen = pt((a0 + a1) / 2, (z0 + z1) / 2, R + tief / 2) - (pt(*I4[k], R + tief / 2) + pt(*I4[l], R + tief / 2)) / 2
                V = [pt(*I4[k], R), pt(*I4[l], R), pt(*J4[l], R + tief), pt(*J4[k], R + tief)]
                nn = np.cross(np.subtract(V[1], V[0]), np.subtract(V[3], V[0]))
                nn = nn * np.sign(nn @ innen) / np.linalg.norm(nn)
                g.poly(PUTZ, V, n=nn, **PS)
            g.poly(PUTZ, [pt(*q, R + tief) for q in J4], n=mitte, **PS)


def portal(g):
    """Eingang: Bossenbogen aus Sandstein, dahinter die verglaste Tür und das Foyer"""
    w = wand((C0 - RP, VP), (C0 + RP, VP))
    m = RP
    r, y1 = 1.72, 3.10
    op = Op(m, 2 * r, .02, y1, 'arch')
    lochwand(g, w, 0, w.L, TIEF, GU0 + .02, [op] if not lmlib.FLACH else [], mat=PUTZ, **P)
    dep = 1.35
    g.rect(w, m - r, m + r, TIEF, .02, 0, SOCKEL, age=.6, ash=0)
    if lmlib.FLACH:
        s = op.ss()
        g.between(w, s, op.lo(s), op.hi(s), .06, 'MhLuft', **N0)
    else:
        g.sweep('MhStein', op.contour(), [(.12, 0), (.10, .045), (0, .045), (0, -.22)] if not lmlib.GROB else [(.6, 0), (.6, .12), (0, .12), (0, -dep)], w=w, plane='v', age=.55, ash=0)
    if not lmlib.GROB:
        portalquader(g, w, m)
        q = lambda a, h: (m - h * math.cos(math.radians(a)), y1 + h * math.sin(math.radians(a)))
        K = [[(1.84, 1.43), (1.84, 2.02), (2.89, 2.02), (2.89, 1.43)], [(1.84, 2.02), (1.84, 2.62), (2.42, 2.62), (2.42, 2.02)], [(1.84, 2.62), (1.84, 3.21), (2.89, 3.21), (2.89, 2.62)]]
        bo = lambda h, a0, a1, n: [(h * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y1 + h * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
        K.append([(1.84, 3.21)] + bo(1.84, 6, 37, 5) + bo(2.38, 34.5, 2.7, 5))
        K.append(bo(1.84, 37, 57, 4) + [(1.31, 5.08), (1.97, 5.08), (1.97, 4.44)])
        K.append(bo(1.84, 57, 83, 5) + bo(2.38, 84.5, 56.5, 5))
        for sg in (-1, 1):
            for k in K:
                k = [(m + sg * a, b) for a, b in k]
                _facette(g, w, k if inhalt(k) < 0 else k[::-1], .17)
        # Schlussstein mit Maske
        g.box(w, m - .21, m + .21, y1 + r - .02, 5.64, 0, .20, 'MhStein', faces='flrtb', age=.5, ash=0)
        maske(g, w, m, 5.36, .20)
        for a, b in ((0, m - r - .06), (m + r + .06, w.L)):
            g.sweep(SOCKEL, [(a, 0), (b, 0)], SOCKELPROFIL[:4], w=w, smooth=False, age=.5, ash=0)
            g.sweep(PUTZ, [(a, 0), (b, 0)], SOCKELPROFIL[3:], w=w, smooth=False, **PS)
    g.sweep(PUTZ, [(0, 0), (w.L, 0)], GURT, w=w, smooth=False, **PS)
    if lmlib.FLACH:
        return
    # verglaste Tür: Bogenfeld, Kämpfer, vier Flügel
    d = -dep + .10
    e = senkrecht(g, w, PUTZ, [])
    k = 2.72
    B = [(m - r, k), (m + r, k), (m + r, y1)] + [(m + r * math.cos(a), y1 + r * math.sin(a)) for a in np.linspace(0, math.pi, 19)[1:]]
    if lmlib.GROB:
        s = op.ss()
        g.between(w, s, op.lo(s), op.hi(s), d, 'GlasHaus', age=0, ash=0)
        return
    e.scheibe(g, B, 'MhGlas', d)
    for i in range(4):
        x = m - r + 2 * r * i / 4
        g.scheibe_klar(w, x + .03, x + 2 * r / 4 - .03, .05, k - .05, d - (.0 if i in (0, 3) else .02), SUED, 'MhGlas')
        g.box(w, x - .03, x + .03, .02, k, d - .04, d + .04, 'MhStahl', faces='flrb', **N0)
        if i in (1, 2):
            q = w.xz(m + (.10 if i == 2 else -.10), d + .08)
            g.tube('MhEdel', [(q[0], .85, q[1]), (q[0], 1.95, q[1])], .016, 6, **N0)
    g.box(w, m - r, m + r, k - .05, k + .05, d - .06, d + .06, 'MhStahl', faces='ftbb', **N0)
    g.box(w, m - .03, m + .03, k, y1 + r - .02, d - .04, d + .04, 'MhStahl', faces='flr', **N0)
    # dunkle Stahlzarge in der Laibung
    g.sweep('MhStahl', op.contour(), [(0, -.20), (-.16, -.20), (-.16, d + .06)], w=w, plane='v', **N0)
    foyer(g)


def portalquader(g, w, m, li=None, re=None):
    """Putzquader des Portalfelds, an den Bossen ausgeschnitten. li, re: Achse des nächsten Bogenfensters, sonst reicht das Feld bis zur Ecke"""
    innen = [2.92, 2.45, 2.92]
    for k in range(7):
        u, o = FUGEN[k], FUGEN[k + 1]
        if k < 3:
            R = [(innen[k], u), (innen[k], o)]
        elif k < 5:
            R = [(2.41 * math.cos(a), 3.10 + 2.41 * math.sin(a)) for a in np.linspace(math.asin((u - 3.10) / 2.41), math.asin(min(1.36, o - 3.10) / 2.41), 5)]
        elif k == 5:
            R = [(2.0, u), (2.0, o)]
        else:
            R = [(1.30, u), (.95, 5.29), (.55, 5.45), (.28, 5.50), (.28, o)]
        for sg in (-1, 1):
            c = li if sg < 0 else re
            K = [(m + sg * a, b) for a, b in R]
            K = _sauber(K + (_rand(c, -sg, k)[::-1] if c is not None else [(m + sg * RP, o), (m + sg * RP, u)]))
            quader(g, w, K if inhalt(K) < 0 else K[::-1])


def _facette(g, w, K, d, mat='MhStein'):
    """Diamantquader: schräge Flächen steigen von einem kurzen Rand zu einem schmalen Spiegel an"""
    a = np.array(gehrung(K, -.012))
    t = min(.21, .8 * abs(inhalt(K)) / sum(math.dist(K[i], K[i - 1]) for i in range(len(K))) * 1.6)
    b = np.array(gehrung(K, -t))
    n = len(a)
    aus = np.array([w.n[0][0], 0, w.n[0][1]])
    m = np.array(f3(w, *(lambda q: (q[0], 0, q[1]))(a.mean(0))))
    for i in range(n):
        j = (i + 1) % n
        for p, q, dp, dq in ((a, a, 0.0, .04), (a, b, .04, d)):
            V = np.array([f3(w, p[i][0], dp, p[i][1]), f3(w, p[j][0], dp, p[j][1]), f3(w, q[j][0], dq, q[j][1]), f3(w, q[i][0], dq, q[i][1])], float)
            nn = np.cross(V[1] - V[0], V[2] - V[1])
            if np.linalg.norm(nn) < 1e-7:
                continue
            h = (V[0] + V[1]) / 2 - m
            nn = nn / np.linalg.norm(nn)
            nn = nn * (1 if (nn @ aus if p is b or dq > .05 else nn @ h) > 0 else -1)
            g.poly(mat, V, uv=[p[i], p[j], q[j], q[i]], n=nn, age=.5, ash=0)
    g.add(mat, np.array([f3(w, u, d, v) for u, v in b]), np.repeat([aus], n, 0), b, lmlib.ear_clip([tuple(q) for q in b]), age=.4, ash=0)


def maske(g, w, s, y, d, h=.46):
    """Löwenkopf am Schlussstein: Kopf, Mähne, Schnauze"""
    k = dict(age=.55, ash=0)
    g.scheibe(w, s, y, [(h * .42, d), (h * .40, d + .07), (h * .28, d + .15), (0, d + .19)], 14, 'MhStein', sq=(1.0, 1.15), **k)
    g.scheibe(w, s, y - h * .12, [(h * .18, d + .13), (h * .16, d + .22), (0, d + .25)], 10, 'MhStein', **k)
    nn = w.n[0]
    t = w.t[0]
    for i in range(16):
        a = 2 * math.pi * i / 16
        up = np.array([t[0] * math.cos(a), math.sin(a), t[1] * math.cos(a)])
        g.leaf(f3(w, s + h * .32 * math.cos(a), d + .05, y + h * .36 * math.sin(a)), (nn[0], 0, nn[1]), up, h * .34, h * .22, .05, 'MhStein', nu=3, nv=3, lobes=False, **k)


def foyer(g):
    """Eingangshalle mit weißem Kreuzgratgewölbe, durch die Tür zu sehen"""
    x0, x1, z0, z1 = C0 - 7.2, C0 + 7.2, -9.8, 4.2
    w = wand((x0, z1), (x1, z1))
    vor, g.grp = g.grp, 'nah'
    deckel(g, 'MhIBoden', eck(x0, x1, z0, z1), .02)
    for a, b in (((x0, z0), (x1, z0)), ((x0, z1), (x0, z0)), ((x1, z0), (x1, z1))):
        q = wand(a, b)
        g.rect(q, 0, q.L, .02, 5.0, 0, 'MhIWand', **N0)
    d = [0, -4.67, -9.33, -14.0]
    X = [0, 4.8, 9.6, 14.4]
    for i in range(3):
        for j in range(3):
            kreuzgewoelbe(g, w, X[i], X[i + 1], d[j + 1], d[j], 3.0, 1.9, 'MhIWand', n=7)
    for i in (1, 2):
        for j in (1, 2):
            a = w.xz(X[i], d[j])
            for q in waende_um(a[0] - .30, a[0] + .30, a[1] - .30, a[1] + .30):
                g.rect(q, 0, q.L, .02, 3.05, 0, 'MhIStein', **N0)
    for i in range(3):
        for j in range(3):
            a = w.xz((X[i] + X[i + 1]) / 2, (d[j] + d[j + 1]) / 2)
            g.lathe('MhILicht', a, [(0, 4.05), (.20, 4.05), (.20, 4.13), (0, 4.13)], 12, **N0)
    lampe(C0 - 2.6, 3.6, 1.4, 70)
    lampe(C0 + 2.6, 3.6, -3.2, 70)
    # schwarzer Tresen
    for a, b in ((C0 - 6.2, C0 - 3.4), (C0 + 3.4, C0 + 6.2)):
        for q in waende_um(a, b, -4.6, -3.8):
            g.rect(q, 0, q.L, .02, 1.08, 0, 'MhISchwarz', **N0)
        deckel(g, 'MhISchwarz', eck(a, b, -4.6, -3.8), 1.08)
    g.grp = vor


def daecher(g):
    """Satteldach des Mitteltrakts und des Risalits; unter dem Keil bleiben die Flächen weg"""
    fr = lambda s, v: 20.40 - .232 * abs(s - C0)
    for sg in (-1, 1):
        # Risalitdach: eine Hälfte, dahinter in das Hauptdach laufend
        q = lambda s, v: (C0 + sg * s, v)
        k = lambda s: -(fr(C0 + s, 0) - 17.0) / NEIG        # Kehle zum Hauptdach
        P0 = [q(0, VA - 1.3), q(0, -14.0), q(3.0, k(3.0)), q(RA + .16, k(RA + .16)), q(RA + .16, VA + .1), q(ATT, VA - RA + ATT - .05), q(ATT, VA - 1.3)]
        P0[1:2] = [q(0, -13.3), q((20.40 - 19.95) / .232, -13.3)]
        ff = lambda s, v, sg=sg: 20.40 - .232 * sg * (s - C0)
        P0 = P0 if sg > 0 else P0[::-1]
        for T in konvexe(P0):
            dach_ausserhalb(g, T, ff)
        e = VA + .16
        F = [q(ATT, e), q(RA + .16, e), q(ATT, e - (RA + .16 - ATT))]
        dachplan(g, F if sg > 0 else F[::-1], lambda s, v: 16.84 + (e - v) * .232)
        # vordere Fläche des Hauptdachs
        s0 = RA + .16
        V = [q(s0, .16), q(34.45, .16), q(34.45, -13.25), q(1.94, -13.25), q(s0, k(s0))]
        for T in konvexe(V if sg > 0 else V[::-1]):
            dach_ausserhalb(g, T, lambda s, v: 17.0 - v * NEIG)
        H = [q(0, -13.25), q(34.45, -13.25), q(34.45, HOFWAND - .16), q(0, HOFWAND - .16)]
        for T in konvexe(H if sg > 0 else H[::-1]):
            dach_ausserhalb(g, T, hof_h)
        if lmlib.GROB:
            continue
        for s in (18.4, 28.6):                              # Lüfter nach dem Luftbild
            if sg > 0:
                aufbau(g, C0 + s, -8.2, 17.0 + 8.2 * NEIG)


def dach_ausserhalb(g, Q, f):
    a = ausserhalb(Q, f, VF)
    dachplan(g, a, f)
    dachplan(g, ausserhalb(Q, f, VW), f)


def hof(g):
    """Rückwände des Mitteltrakts beiderseits des Keils"""
    w = wand((34.35, HOFWAND), (8.0, HOFWAND))
    hofwand(g, w, 0, w.L, [34.35 - (C0 + 32.29 - A * i) for i in range(5)])
    rinne(g, (34.35, HOFWAND), (12.0, HOFWAND))
    w = wand((-26.0, HOFWAND), (W1, HOFWAND))
    hofwand(g, w, 0, w.L, [-26.0 - (C0 - 27.24 - A * i) for i in range(2)][1:])
    rinne(g, (-26.0, HOFWAND), (W1, HOFWAND))


def strahler():
    return lampen_ort(LAMPEN, MITTE)


def bau():
    LAMPEN.clear()
    g = Geo()
    hauptfront(g)
    for sg in (-1, 1):
        risalit_aussen(g, sg)
        saeulenteil(g, sg)
    portal(g)
    gebaelk(g)
    attika(g)
    loggia(g)
    daecher(g)
    hof(g)
    if not lmlib.GROB:
        kollision(g)
    return an_ort(g, MITTE)


def kollision(g):
    R = [(ENDE_W, 0), (C0 - RA, 0), (C0 - RA, VA), (C0 - RB, VA), (C0 - RB, VB), (C0 - RP, VB), (C0 - RP, VP), (C0 - 1.72, VP), (C0 - 1.72, VP - .9), (C0 + 1.72, VP - .9), (C0 + 1.72, VP), (C0 + RP, VP),
         (C0 + RP, VB), (C0 + RB, VB), (C0 + RB, VA), (C0 + RA, VA), (C0 + RA, 0), (ENDE_O, 0), (34.35, HOFWAND), (W1, HOFWAND)]
    g.kol(R, TIEF, AT)
    g.boden(R, AT)
