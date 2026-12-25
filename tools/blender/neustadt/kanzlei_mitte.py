"""Sächsische Staatskanzlei, Mittelbau zur Elbe: Portal, Nischenfenster, Schweifgiebel mit Relief und die beiden Ecktürme."""
from kanzleilib import *
from akademielib import schrift

INFO = info("kanzlei_mitte.glb", "Sächsische Staatskanzlei, Mittelbau der Elbfront mit Portal, Giebel und Ecktürmen. Achsen und Höhen aus zwei gelösten Kameras, Bauplastik nach Fotos vereinfacht.")
VF, HB = 29.40, 12.2                                        # Flucht der Seitenachsen, halbe Breite
VM, MB = .32, 7.45                                          # Vorsprung und halbe Breite der Mitte
TA, TI, TVN, TVS = 17.8, 11.4, 20.2, 26.43                  # Eckturm: außen, innen, Nord- und Südflucht
SEI, NEB = 8.85, 5.55                                       # Seitenachsen, Nebenachsen mit Gehänge
TM = 14.42                                                  # Achse der Eckturmhaube


def front(g, alt):
    w = sued(-HB, HB, VF)
    m = HB
    x = [m - SEI, m + SEI]
    klein = []
    for k in (-1, 1):                                        # vergitterte Schlitzfenster neben dem Portal
        o = Op(m + k * NEB, .62, 8.22, 9.50)
        fenster2(g, w, o, d=VM, dep=.40, alt=alt, hz=False)
        korbgitter(g, w, o, VM - .04, .13)
        klein.append(Loch(o, 9.50, oben=.44, zone=EGZ))
    p = 3.72
    U = [ug_fenster(g, w, s, 1.40, 3.95, 5.12, .36, alt=alt + .06) for s in x]
    E = [eg_fenster(g, w, s, 1.66, 7.60, 9.98, .42, alt=alt, kopf='sk_maske_a' if s < m else 'sk_maske_b') for s in x]
    for a, b, i in ((0, m - MB, 0), (m + MB, w.L, 1)):
        quader(g, w, a, b, [U[i]], UGZ, alt + .10, 300 + i, (a, b))
        quader(g, w, a, b, [E[i]], EGZ, alt, 302 + i, (a, b))
    vw = sued(-MB, MB, VF + VM)
    kl = [Loch(Op(l.op.c - (m - MB), .62, 8.22, 9.50), 9.50, oben=.44, zone=EGZ) for l in klein]
    e = MB - p
    for a, b, i in ((0, e, 0), (vw.L - e, vw.L, 1)):
        quader(g, vw, a, b, [], UGZ, alt + .10, 304 + i, (a, b))
        quader(g, vw, a, b, [kl[i]], EGZ, alt, 306 + i, (a, b))
    for s in (m - MB, m + MB):
        g.box(w, s - .001, s + .001, FUSS, 26.32, -.1, VM, 'Stone', faces='lr', age=alt, ash=1)
    # Seitenwände bis zu den Ecktürmen
    for k in (-1, 1):
        sw = kopfwand(k, TVS - .3, VF, HB)
        quader(g, sw, 0, sw.L, [], UGZ, alt + .10, 310 + k, (0, sw.L))
        quader(g, sw, 0, sw.L, [], EGZ, alt, 312 + k, (0, sw.L))
        c = sw.L / 2 - .1
        ops = [fenster2(g, sw, Op(c, .70, a, b), dep=.28, frame=FASG, alt=alt, sp=2) for a, b in ((13.2, 15.4), (18.6, 21.0))]
        feld(g, sw, 0, sw.L, GO, 27.0, ops, alt=alt)
    U_ = [(-HB, TVS - .3), (-HB, VF), (-MB, VF), (-MB, VF + VM), (MB, VF + VM), (MB, VF), (HB, VF), (HB, TVS - .3)]
    li, re = U_[:4] + [(-p, VF + VM)], [(p, VF + VM)] + U_[4:]
    for pr in (SOCKEL, SBAND, GURT):
        for P in (li, re):
            zug(g, P, pr, alt=alt + .14)
    for P in (li, re):
        zug(g, P, [(0, 11.5), (.08, 11.52), (.08, 11.66), (0, 11.74)], alt=alt + .08)
    obergeschosse(g, w, m, alt)
    giebel(g, w, m, alt, U_)
    portal(g, w, m, VM + 1.30, alt=alt - .10)
    stufen(g, w, m, VM + 1.62, y1=3.2, n=8, br=4.3, h=.16, y0=1.2)
    for k in (-1, 1):                                        # Handläufe beiderseits der Stufen
        P = [(k * 2.55, 4.12, VF + VM + 1.75), (k * 2.55, 4.12, VF + VM + 2.35), (k * 2.55, 2.86, VF + VM + 5.0), (k * 2.55, 2.10, VF + VM + 5.05)]
        if not lmlib.GROB:
            g.tube('EisenHell', P, .024, 6, age=.3, ash=0)
            for a, b, c in ((3.2, 4.12, 1.80), (2.4, 3.55, 3.55)):
                g.tube('EisenHell', [(k * 2.55, a - .3, VF + VM + c), (k * 2.55, b, VF + VM + c)], .020, 6, age=.3, ash=0)


def obergeschosse(g, w, m, alt):
    # Seitenachsen: vertieft zwischen Eckvorlage und Mitte
    ops, o_ = [], []
    for k in (-1, 1):
        s = m + k * SEI
        ops.append(og_fenster(g, w, s, 1.65, 13.0, 16.1, '', alt=alt))
        ops.append(og_fenster(g, w, s, 1.65, 18.45, 21.5, 'gerade', alt=alt))
        o = Op(s, .82, 23.72, 24.32)
        ops.append(fenster2(g, w, o, dep=.26, alt=alt, kp=.99, sp=2, ob=1, un=()))
        x, z = w.xz(s, .02)
        g.fig('sk_relief', x, 22.66, z, w.yaw(s), 1.0)
        a, b = sorted((m + k * (HB - 1.25), m + k * HB))
        lisene(g, w, a, b, GO, 25.0, d=.20, alt=alt + .03)
        lisene(g, w, a + .2, b - .2, 12.4, 24.2, d=.05, d0=.20, alt=alt)
        block(g, w, s - 1.5, s + 1.5, 12.0, 12.75, 0, .08, alt)
    for a, b, i in ((0, m - MB, 0), (m + MB, w.L, 3)):
        feld(g, w, a, b, GO, 26.4, ops[i:i + 3], alt=alt)
    # Mitte
    d, F = VM, 2.95
    N_ = Op(m, 2 * F, 13.10, 19.95, 'seg', 2.90, n=22)
    ring_ = [(.66, 0), (.66, .12), (.56, .18), (.48, .16), (.44, .08), (.14, .06), (.10, .14), (0, .10)]
    dt = .46
    g.fenster(w, N_, dt, d=d, frame=ring_, glas=None, holz=None, sill=False, age=alt - .06, ash=0)
    klein = []
    for k in (-1, 1):
        klein.append(fenster2(g, w, Op(m + k * NEB, .62, 13.60, 15.15), d=d, dep=.30, frame=FASG, alt=alt, kp=.6, sp=2, ob=1, un=()))
        schlitze(g, w, m + k * 5.52, 1.92, 11.66, 13.12, d, alt)
        gehaenge_(g, w, m + k * NEB, 16.55, 23.9, d, alt)
        a, b = sorted((m + k * 6.45, m + k * MB))
        lisene(g, w, a, b, 13.2, 24.6, d=.09, d0=d, alt=alt)
        a, b = sorted((m + k * 3.75, m + k * 4.65))
        lisene(g, w, a, b, 13.2, 24.6, d=.09, d0=d, alt=alt)
    g_ = [Op(m, 2 * F, 13.10, 19.95, 'seg', 2.90, n=22)] + klein
    g.panel(w, m - MB, m + MB, GO, 23.4, sorted(g_, key=lambda o: o.c), d=d, age=alt, ash=1)
    g.panel(w, m - MB, m + MB, 23.4, 26.4, [], d=d, age=alt - .04, ash=1)
    # Füllung der Nische
    zz = d - dt
    hell = alt - .10
    mw = fenster2(g, w, Op(m, 2.30, 13.20, 15.95, 'seg', .66, n=10), d=zz, dep=.30, frame=FASG, alt=hell, kp=.66, sp=6, ob=2, un=(.24,), raum=1)
    sw = [fenster2(g, w, Op(m + k * 2.40, 1.0, 13.20, 16.10), d=zz, dep=.30, alt=hell, sp=2, raum=1) for k in (-1, 1)]
    if not lmlib.FLACH:
        lochwand(g, w, m - F - .05, m + F + .05, 13.1, 18.42, [mw] + sw, d=zz, age=hell, ash=0)
    th = thermenfenster(g, w, m, 2 * F - .06, 18.42, 19.95, 2.88, (1.28, 1.76), d=zz, dep=.34, alt=hell, sp=(4, 6))
    block(g, w, m - F, m + F, 18.22, 18.44, zz, zz + .22, hell + .2, faces='ftb')
    for k in (-1, 1):                                        # Pfeiler, Konsolen und Giebel mit Kartusche
        x = m + k * 1.52
        block(g, w, x - .26, x + .26, 13.2, 16.2, zz, zz + .16, hell, faces='flr')
        konsole(g, w, x, 15.95, 17.18, .44, .62, age=hell + .08)
    haube(g, w, m, 17.18, 4.10, 'drei', rise=1.12, dick=.30, aus=zz + .98, age=hell + .16)
    x, z = w.xz(m, zz + .30)
    g.fig('sk_kartusche', x, 16.10, z, w.yaw(m), 1.0)
    pfahl(g, w, m, zz + .36, .42, .28, 18.40, 18.92, hell + .2)
    x, z = w.xz(m, zz + .36)
    g.fig('sk_krone', x, 18.90, z, w.yaw(m), .82)
    x, z = w.xz(m, d + .04)
    g.fig('sk_schlusskopf', x, 22.72, z, w.yaw(m), 1.0)
    x, z = w.xz(m, d + .12)
    g.fig('sk_bogenstab', x, 19.95, z, w.yaw(m), 1.0)
    # Inschrift
    schrift(g, w, m, 25.42, .46, "KOENIGLICHES", d + .02, spat=.17, dick=.20)
    schrift(g, w, m, 24.88, .46, "MINISTERIUM DES INNERN", d + .02, spat=.17, dick=.20)


def schlitze(g, w, s, br, y0, y1, d, alt):
    """Brüstungsblock mit fünf Schlitzen und Deckplatte"""
    a, b = s - br, s + br
    e = d + .42
    if lmlib.GROB:
        block(g, w, a, b, y0, y1, d, e, alt)
        return
    block(g, w, a, b, y0, y0 + .34, d, e, alt)
    block(g, w, a, b, y1 - .40, y1 - .18, d, e, alt, faces='flrb')
    n = 5
    q = .19
    x = np.linspace(a + .55, b - .55, 2 * n)
    st = [a] + list(x) + [b]
    for i in range(0, len(st), 2):
        block(g, w, st[i], st[i + 1], y0 + .34, y1 - .40, d, e, alt, faces='flr')
    block(g, w, a, b, y0 + .34, y1 - .40, d, d + .06, .6, 'Eisen', faces='f')  # dahinter liegt der Altan im Schatten
    block(g, w, a - .08, b + .08, y1 - .18, y1, d, e + .12, alt + .14, faces='flrtb', c=.03)


def gehaenge_(g, w, s, y0, y1, d, alt):
    block(g, w, s - .36, s + .36, y0, y1, d, d + .05, alt + .08)
    n = int(round((y1 - y0 - .3) / 1.42))
    h = (y1 - y0 - .3) / n
    for i in range(n):
        x, z = w.xz(s, d + .04)
        g.fig('sk_gehaenge', x, y0 + .1 + i * h, z, w.yaw(s), h / 1.42)
    block(g, w, s - .40, s + .40, y1 - .22, y1, d, d + .20, alt + .10, faces='flrtb')


GIE = [(12.62, 26.55), (11.6, 26.60), (10.4, 26.95), (9.2, 27.75), (7.5, 29.30), (5.8, 30.62), (4.0, 31.45), (2.0, 31.95)]


def giebel(g, w, m, alt, U_):
    """Hauptgesims, das über der Mitte zum breiten Schweifgiebel ansteigt; dahinter die dunkle Attika mit Kupferaufsätzen"""
    P = schwung([(m - a, b) for a, b in GIE] + [(m, 32.12)] + [(m + a, b) for a, b in GIE[::-1]], 5)
    d = .06
    zug(g, U_, [(0, 26.02), (.08, 26.06), (.12, 26.16), (.12, 26.34), (0, 26.42)], alt=alt + .10)
    Q = [p for p in P if .02 < p[0] < 2 * m - .02]
    Q = [(0, 26.7)] + Q + [(2 * m, 26.7)]
    o = Op(m, 3.90, 27.88, 30.16, 'oval')
    r0, g.raum = g.raum, 1
    g.fenster(w, o, .42, d=d, frame=[(.34, 0), (.34, .10), (.26, .16), (.14, .16), (.09, .08), (0, .06)], cols=1, rows=1, rahmen=.10, glas='GlasHaus', holz=WEISS, age=alt, ash=0)
    g.raum = r0
    ovalsprossen(g, w, o, d - .40)
    stirnwand(g, w, Q, 26.4, o, d=d, tief=.6, alt=alt)
    block(g, w, m - MB, m + MB, 26.30, 26.46, 0, VM + .06, alt + .16, faces='flrt')      # Abdeckung des vortretenden Mittelfelds
    # eingetieftes Relieffeld
    if not lmlib.FLACH:
        rf = [(m - 3.5, 27.42), (m - 3.5, 30.3), (m - 3.1, 31.0), (m, 31.32), (m + 3.1, 31.0), (m + 3.5, 30.3), (m + 3.5, 27.42)]
        g.sweep('Stone', rf, [(.12, 0), (.10, .07), (.02, .07), (0, .02)], w=w, plane='v', base=d, closed=True, age=alt + .1, ash=0)
        for k in (-1, 1):
            pf = [(m + k * a, b) for a, b in ((4.1, 27.0), (4.1, 30.55), (6.0, 29.2), (7.9, 27.55), (8.6, 27.0))]
            g.sweep('Stone', pf[::k], [(.05, 0), (.05, .06), (-.05, .06), (-.05, 0)], w=w, plane='v', base=d, closed=True, age=alt + .1, ash=0)
    x, z = w.xz(m, d + .02)
    g.fig('sk_giebelrelief', x, 27.44, z, w.yaw(m), 1.0)
    gp = [(.56, -.9), (.56, .78), (.44, .80), (.36, .64), (.22, .54), (.16, .26), (.0, .16), (0, 0)]
    g.sweep('Stone', P, gp, w=w, plane='v', base=d, caps=True, age=alt + .14, ash=0)
    g.sweep(GRUEN, P, [(.575, -.95), (.59, .82), (.50, .84)], w=w, plane='v', base=d, caps=False, age=.38, ash=0)
    for k in (-1, 1):                                        # das Gesims kehrt an den Seiten um die Ecke
        E = [(k * HB, TVS - .1), (k * HB, VF + .06), (k * (HB - .45), VF + .06)]
        E = E if k < 0 else E[::-1]
        zug(g, E, heb(KRANZ, 26.72), alt=alt + .14)
        zug(g, E, [(.745, 27.24), (.79, 27.28), (.79, 27.36), (-.6, 27.42)], alt=.38, mat=GRUEN)
    # Attika hinter dem Giebel
    A = [(-11.7, TVS), (-11.7, VF - .75), (11.7, VF - .75), (11.7, TVS)]
    g.sweep('Stone', A, [(0, 26.6), (0, 30.45), (.08, 30.5), (.18, 30.72), (.20, 30.9), (-.5, 30.95)], age=.72, ash=0)
    g.sweep(GRUEN, A, [(.21, 30.86), (.24, 31.02), (-.6, 31.25)], age=.4, ash=0)
    aw = sued(-11.7, 11.7, VF - .75)
    c = 11.7
    for k in (-1, 1):
        for x_ in (4.82, 6.62):
            s = c + k * x_
            pfahl(g, aw, s, -.35, .80, .62, 30.6, 32.62, .78)
            x, z = aw.xz(s, .02)
            g.fig('sk_aufsatz', x, 32.60, z, aw.yaw(s), 1.0, GRUEN)
            pfahl(g, aw, s, -.40, .74, .56, 32.6, 33.05, .4, GRUEN)
        if not lmlib.GROB:                                   # Kupferbehang zwischen den beiden Aufsätzen
            for z_, r_ in ((.36, .10), (.10, .13), (-.20, .13), (-.62, .10)):
                P = [(c + k * (5.72 + .42 * t), 33.42 - .42 * (1 - t * t)) for t in np.linspace(-1, 1, 7)]
                g.tube(GRUEN, [(aw.xz(a, z_)[0], b, aw.xz(a, z_)[1]) for a, b in P], r_, 7, age=.4, ash=0)
    # flacher Mittelbogen der Attika zwischen den Sockeln
    B = schwung([(c - 4.05, 32.42), (c - 2.6, 32.72), (c, 33.0), (c + 2.6, 32.72), (c + 4.05, 32.42)], 5)
    stirnwand(g, aw, B, 30.4, None, d=.05, tief=.6, alt=.72, ash=0)
    giebelgesims(g, aw, B, d=.05, tief=.7, dick=.32, aus=.30, alt=.7)
    zug(g, [aw.xz(c - 4.05, .05), aw.xz(c + 4.05, .05)], [(0, 32.05), (.08, 32.08), (.08, 32.2), (0, 32.25)], alt=.75)


def ovalsprossen(g, w, o, d):
    """Sprossenwerk des Giebelfensters: inneres Oval mit Strahlen"""
    if lmlib.FLACH:
        return
    a, b, cy = o.w / 2, (o.y1 - o.y0) / 2, (o.y0 + o.y1) / 2
    f = lambda t, k: (o.c + a * k * math.cos(t), cy + b * k * math.sin(t))
    for k, r in ((.34, .045), (.68, .025)):
        P = [f(t, k) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
        g.sweep(WEISS, P[::-1], [(r, 0), (r, .06), (-r, .06), (-r, 0)], w=w, plane='v', base=d, closed=True, **N0)
    for i in range(12):
        t = i * math.pi / 6
        r = .045 if i % 3 == 0 else .022
        P = [f(t, .98), f(t, .34)]
        g.sweep(WEISS, P, [(r, 0), (r, .055), (-r, .055), (-r, 0)], w=w, plane='v', base=d, **N0)


# ---------------------------------------------------------------- Ecktürme
def eckturm(g, q, alt):
    w = sued(q * TI, q * TA, TVS)
    s = sn(w, q * TM)
    fr = (0, w.L)
    U = ug_fenster(g, w, s, 1.36, 3.95, 5.12, .34, alt=alt + .06)
    E = eg_fenster(g, w, s, 1.62, 7.60, 9.98, .40, alt=alt)
    quader(g, w, 0, w.L, [U], UGZ, alt + .10, 320 + q, fr)
    quader(g, w, 0, w.L, [E], EGZ, alt, 322 + q, fr)
    ops = [og_fenster(g, w, s, 1.65, 13.0, 16.1, 'schweif', alt=alt), og_fenster(g, w, s, 1.65, 18.45, 21.5, '', alt=alt)]
    ops.append(fenster2(g, w, Op(s, .92, 23.66, 24.24), dep=.26, frame=FASG, alt=alt, kp=.99, sp=2, ob=1, un=()))
    feld(g, w, 0, w.L, GO, 26.4, ops, alt=alt)
    a, b = sorted((sn(w, q * TA), sn(w, q * (TA - 1.05))))
    lisene(g, w, a, b, GO, 25.6, d=.12, alt=alt + .03)
    sw = kopfwand(q, TVN, TVS, TA)
    quader(g, sw, 0, sw.L, [], UGZ, alt + .10, 324 + q, (0, sw.L))
    quader(g, sw, 0, sw.L, [], EGZ, alt, 326 + q, (0, sw.L))
    feld(g, sw, 0, sw.L, GO, 26.4, [], alt=alt)
    bw = nord(q * TI, q * TA, TVN)
    feld(g, bw, 0, bw.L, 14.0, 26.4, [], alt=alt)
    U_ = [(q * TI, TVS), (q * TA, TVS), (q * TA, TVN), (q * TI, TVN)]
    U_ = U_ if q > 0 else U_[::-1]
    for pr in (SOCKEL, SBAND, GURT):
        zug(g, U_[:3] if q > 0 else U_[1:], pr, alt=alt + .14)
    zug(g, U_, [(0, 22.6), (.08, 22.64), (.08, 22.80), (0, 22.86)], alt=alt + .08)
    zug(g, U_, heb(KRANZ, 26.72), alt=alt + .14)
    zug(g, U_, [(.745, 27.24), (.79, 27.28), (.79, 27.36), (-.9, 27.44)], alt=.38, mat=GRUEN)
    # Aufsatz über dem Gesims
    cx, cz, h = q * TM, 23.3, 3.02
    A = [(cx - h, cz - h), (cx - h, cz + h), (cx + h, cz + h), (cx + h, cz - h)]
    R_ = Ring(A)
    for i in range(4):
        v = R_.w[i]
        o = Op(h, 1.34, 27.62, 28.46, 'seg', .44, n=8)
        fenster2(g, v, o, dep=.30, frame=FASG, alt=alt + .06, kp=.58, sp=4, ob=1, un=())
        g.panel(v, 0, v.L, 27.2, 30.32, [o], age=alt + .08, ash=1)
        haube(g, v, h, 29.02, 2.3, 'seg', rise=.36, dick=.20, aus=.22, age=alt + .2)
        schlussstein(g, v, h, 28.82, 29.5, .44, .32, d=.26, alt=alt + .14)
        for e in (0, v.L - .95):
            lisene(g, v, e, e + .95, 27.2, 30.0, d=.10, alt=alt + .06)
        # Lukenfenster in der dunklen Haube
        n = Op(h, .80, 32.48, 33.22, 'oval', n=12)
        dz = -.16
        g.fenster(v, n, .05, d=dz, frame=[(.17, -.30), (.17, .0), (.12, .04), (0, .02)], cols=2, rows=1, bar=.03, rahmen=.05, glas='GlasHaus', holz=WEISS, age=.9, ash=0)
        schlussstein(g, v, h, 33.26, 34.24, .66, .42, d=.20, alt=.90, d0=dz - .16)
        block(g, v, h - .34, h + .34, 31.86, 32.26, -.35, .02, .55, faces='flrtb', c=.03)
    zug(g, A, [(0, 30.0), (.06, 30.04), (.12, 30.2), (.26, 30.28), (.28, 30.42), (.10, 30.5)], alt=alt + .24, closed=True, caps=False)
    k = .3
    B = [(cx - k, cz - k), (cx - k, cz + k), (cx + k, cz + k), (cx + k, cz - k)]
    D = dict(closed=True, caps=False)
    pr = lambda P: [(r - k, y) for r, y in P]
    zug(g, B, pr([(3.22, 30.5), (3.19, 31.1), (3.08, 31.5), (2.92, 32.0), (2.80, 32.5), (2.71, 33.1), (2.66, 33.8), (2.66, 34.26)]), alt=.97, **D)
    zug(g, B, pr([(2.66, 34.26), (2.74, 34.32), (2.82, 34.46), (2.98, 34.54), (3.02, 34.62), (3.02, 34.78), (2.62, 34.88)]), alt=.86, **D)
    zug(g, B, pr([(3.03, 34.72), (3.06, 34.82), (2.6, 34.94)]), alt=.4, mat=GRUEN, **D)
    # Haube aus Steinschichten, jede Lage springt an der Lagerfuge etwas zurück
    H = [(2.66, 34.88), (2.62, 35.30), (2.60, 35.55), (2.50, 35.59), (2.44, 36.06), (2.37, 36.10), (2.24, 36.50), (2.18, 36.53), (2.03, 37.06), (1.97, 37.09), (1.88, 37.56), (1.72, 37.61), (1.68, 37.80),
         (1.50, 38.18), (1.45, 38.21), (1.24, 38.54), (1.14, 38.60), (.98, 38.90), (.91, 38.94), (.78, 39.34), (.70, 39.38), (.60, 39.72), (.0, 39.74)]
    zug(g, B, pr(H if not lmlib.GROB else H[::3] + H[-1:]), alt=.97, smooth=False, **D)
    # Fugen der Haubensteine
    if not lmlib.GROB:
        for i in range(4):
            v = R_.w[i]
            for k_, ((r0_, y0), (r1_, y1)) in enumerate(((H[0], H[2]), (H[3], H[4]), (H[5], H[6]), (H[7], H[8]), (H[9], H[10]), (H[12], H[13]))):
                m_ = max(2, int(round(r0_ * 2 / .95)))
                for e in range(1, m_ + (k_ % 2)):
                    c = (e - .5 * (k_ % 2)) / m_ * 2 - 1
                    g.tube('Eisen', [tuple(v.map(np.array(h + c * r_), np.array(y), np.array(r_ - h - .008))) for r_, y in ((r0_, y0 + .02), (r1_, y1 - .02))], .012, 3, age=1, ash=0)
    # Kragen mit vier Voluten, Kugel und kleines Kreuz
    s_ = 8 if lmlib.GROB else 16
    g.lathe('Stone', (cx, cz), [(.50, 39.68), (.60, 39.74), (.60, 39.90), (.48, 40.02), (.40, 40.18), (.42, 40.28), (.34, 40.36), (.22, 40.42)], s_, age=.96, ash=0)
    if not lmlib.GROB:
        for i in range(4):
            v = R_.w[i]
            for e in (-.46, .46):
                g.scheibe(v, h + e, 39.86, [(.17, .44 - h), (.17, .60 - h), (.10, .64 - h), (.05, .60 - h), (0, .66 - h)], 12, age=.95, ash=0)
    g.lathe('Stone', (cx, cz), [(.22, 40.40), (.34, 40.56), (.39, 40.80), (.35, 40.99), (.22, 41.13), (.09, 41.19)], s_, age=.96, ash=0)
    vv = sued(cx - 1, cx + 1, cz)
    pfahl(g, vv, 1, 0, .055, .055, 41.15, 41.82, .95)
    pfahl(g, vv, 1, 0, .19, .055, 41.46, 41.58, .95, unten=True)


def bau():
    g = Geo()
    al = ALT - .02
    front(g, al)
    for q in (1, -1):
        eckturm(g, q, al + .02)
        rohr_(g, sued(q * TI, q * TA, TVS), sn(sued(q * TI, q * TA, TVS), q * (HB + .35)), 26.0, stufen=((GU, .36), (6.2, .24)))
        a, b = sorted((q * TI, q * TA))
        kasten_(g, a, TVN, b, TVS, -1, 30.4)
        kasten_(g, q * TM - 2.6, 20.7, q * TM + 2.6, 25.9, 30.3, 35.0)
        kasten_(g, q * TM - 1.6, 21.7, q * TM + 1.6, 24.9, 35.0, 38.0)
    kasten_(g, -HB, 18.0, HB, VF + VM, -1, 26.9)
    kasten_(g, -8.6, VF - 1.4, 8.6, VF + .3, 26, 29.0)
    kasten_(g, -5.0, VF - 1.4, 5.0, VF + .3, 26, 32.6)
    kasten_(g, -3.7, VF, 3.7, VF + VM + 1.30, -1, 12.4)
    for i in range(8):
        kasten_(g, -4.3 - i * .36, VF + 1.5, 4.3 + i * .36, VF + VM + 2.2 + i * .36, .8, 3.2 - i * .16)
    return g


ANSICHTEN = {
    'elbe': ansicht((0, 1.7, 78), (0, 18, 29), 52, (190, 38)), 'schraeg': ansicht((-22, 1.7, 56), (0, 16, 29), 62, (215, 38)), 'portal': ansicht((3, 1.7, 44), (0, 8, 30), 64, (200, 38)),
    'giebel': ansicht((6, 30, 58), (0, 28, 29), 34, (200, 40)), 'turm': ansicht((30, 30, 48), (14.4, 32, 23.3), 36, (170, 40)),
}
