"""Dreikönigskirche, Stirnseiten: Hauptportal nach Osten mit Strahlengiebel, Westportal am Turm mit Kartusche und gesprengtem Giebel.

Belegt: Aufbau beider Portale, Gesimse und Öffnungen aus entzerrten Fotos (rund ±0,25 m), die Inschrift der Westkartusche (Joh. 1,17) nach Foto.
Angenommen: einzelne Gestalten im Strahlengiebel, die seitlichen Nebentüren und die Beschläge der Türblätter."""
from dreikoeniglib import *
from akademielib import schrift

INFO = info("dreikoenig_fronten.glb", "Dreikönigskirche, Ost- und Westfront mit Portalen und Giebelreliefs. Portalmaße aus entzerrten Fotos, Gruppen im Giebel frei nachgebildet.")
ALT = .20
PW, PO = 3.08, 2.50                                         # halbe Breite der Portalfelder ohne Quader: West, Ost
TUER = 'TuerRot'


# ---------------------------------------------------------------- Wandfelder
def fluegelfeld(g, i, q, seed):
    """Wand zwischen Risalit und Eckpfeiler: Tür und Fenster im Erdgeschoss, darüber zwei hohe Fenster"""
    w = R.w[i]
    a, b = sorted((s_(i, q * RB), s_(i, q * E1)))
    f = eg_fenster(g, w, s_(i, q * 11.35), alt=ALT)
    t = nebentuer(g, w, s_(i, q * 7.9), 1.45 if i in (OA, OE) else 1.30)
    quaderwand(g, w, a, b, [f, t], alt=ALT + .05, seed=seed, rand=(a, b))
    ops = [hohes_fenster(g, w, s_(i, q * v), hbr=3.20, alt=ALT) for v in (7.95, 11.45)]
    c, d = sorted((s_(i, q * RB), s_(i, q * (E1 + .05))))
    putzfeld(g, i, c, d, ops)
    regenrohr(g, w, s_(i, q * (RB + .34)))


def nebentuer(g, w, s, y0):
    """zweiflügelige Tür im Quaderwerk mit Oberlicht unter dem Stichbogen"""
    o = Op(s, 1.80, y0, 4.97, 'seg', SO + 7 * SCH - 4.97)
    g.fenster(w, o, .45, glas=None, holz=None, age=ALT + .05, ash=0)
    zz = -.43
    tuer(g, w, s, 1.80, y0, 4.10, zz, 2, 3, 'TuerDunkel')
    g.box(w, s - .90, s + .90, 4.10, 4.24, zz, zz + .10, 'TuerDunkel', faces='ftb', **N0)
    l = Op(s, 1.80, 4.24, 4.97, 'seg', o.rise)
    r0, g.raum = g.raum, FOYER
    x = l.ss()
    g.between(w, x, np.full_like(x, 4.24), l.hi(x), zz + .03, 'GlasHaus', age=0, ash=0)
    g.raum = r0
    for i in range(1, 4):
        q = l.a + 1.80 * i / 4
        g.box(w, q - .02, q + .02, 4.24, float(l.hi(q)), zz + .03, zz + .08, 'TuerDunkel', faces='flr', **N0)
    g.box(w, s - .95, s + .95, .5, y0, -.42, .22, faces='flrt', age=ALT + .3, ash=0)
    return Loch(o, 4.97, 1.62)


def risalit(g, i, seed, frei):
    """Mittelrisalit: Quaderfelder neben dem Portal, weißes Feld mit dem Mittelfenster, schmale Seiten"""
    w = R.w[i]
    c = s_(i, 0)
    quaderwand(g, w, 0, w.L, [Loch(ganz=(c - frei, c + frei))], alt=ALT + .05, seed=seed, rand=(0, w.L))
    for j in (i - 1, i + 1):
        quaderwand(g, R.w[j], 0, R.w[j].L, [], alt=ALT + .05, seed=seed + 1, rand=(0, R.w[j].L))
    o = hohes_fenster(g, w, c, br=1.90, y0=11.37, y1=14.80, rows=4, hbr=2.95, alt=ALT)
    lo = [Op(c, 3.10, GU - .01, 7.0, 'arch', n=16)] if i == OC else []       # Bogen des Ostportals reicht ins weiße Feld
    putzfeld(g, i, c - 2.76, c + 2.76, [o] + lo, y0=GU - .01)
    g.box(w, c - 1.46, c + 1.46, 10.97, 11.37, 0, .17, c=.02, age=ALT + .10, ash=0)
    g.box(w, c - 1.42, c + 1.42, 10.90, 10.97, 0, .11, faces='flrb', age=ALT + .10, ash=0)
    for j, s in tri_orte(True):
        if j == i:
            triglyph(g, w, s, PI2, ALT)


def giebel(g, i, tief, d=.18):
    """Dreiecksgiebel über dem Risalit; tief = Tiefe des Blechdachs dahinter"""
    w = R.w[i]
    c = s_(i, 0)
    P = [(c - 7.02, TR + .03), (c, 22.85), (c + 7.02, TR + .03)]
    g.sweep('Stone', P, [(0, -.2), (0, .62), (-.05, .60), (-.12, .52), (-.14, .47), (-.36, .46), (-.38, .42), (-.44, .17), (-.55, .11), (-.62, .04), (-.68, 0)], w=w, plane='v', base=d, caps=True, age=ALT + .14, ash=0)
    g.sweep(BLECH, P, [(.03, -tief), (.03, .65), (-.02, .655)], w=w, plane='v', base=d, age=.82, ash=0)
    s = np.array([c - 6.4, c, c + 6.4])
    V, N = w.map(np.array([c - 6.0, c + 6.0, c]), np.array([TR, TR, 22.32]), np.full(3, d), np.repeat([[0, 0, 1.0]], 3, 0))
    g.add('PutzWeiss', V, N, np.array([[0, 0], [12.0, 0], [6.0, 3.4]]), [(0, 1, 2)], age=.18, ash=0)
    # Rückseite unter dem Blechdach, von hohen Standorten über das Dach hinweg zu sehen
    V, N = w.map(np.array([c - 7.0, c, c + 7.0]), np.array([TR, 22.84, TR]), np.full(3, d - tief + .02), np.repeat([[0, 0, -1.0]], 3, 0))
    g.add(BLECH, V, N, np.array([[0, 0], [7.0, 3.9], [14.0, 0]]), [(0, 1, 2)], age=.82, ash=0)
    # Blechabdeckung auf dem waagerechten Gesims
    g.sweep(BLECH, R.zug(t_(i, -RB) if i == WC else t_(i, RB), t_(i, RB) if i == WC else t_(i, -RB), BLOCK), [(.68, TR), (.69, TR + .03), (-.1, TR + .09)], age=.82, ash=0)


# ---------------------------------------------------------------- Ostportal
def ostportal(g):
    w = R.w[OC]
    c = s_(OC, 0)
    al = ALT + .02
    K = dict(age=al, ash=0)
    X = lambda P: [(c + x, d) for x, d in P]
    yk, r = 7.0, 1.395
    o = Op(c, 2 * r, 1.45, yk, 'arch', n=20)
    dv, dt = .20, -.75                                          # Vorderfläche der Pfosten, Ebene der Tür
    g.fenster(w, o, dv - dt, d=dv, glas=None, holz=None, **K)
    # Wandfeld neben und über dem Portal bis unter die Verdachung
    g.panel(w, c - PO, c + PO, SO - .4, yk, [Op(c, 2 * r + .1, SO - .4, yk)], **K)
    S_ = np.linspace(c - 2.15, c + 2.15, 33)
    x_ = np.abs(S_ - c)
    g.between(w, S_, np.where(x_ < r + .30, yk + np.sqrt(np.maximum(0, (r + .30) ** 2 - x_ ** 2)), yk), np.full(33, 9.6), .06, **K)
    for q in (-1, 1):
        a, b = sorted((c + q * 2.15, c + q * PO))
        g.rect(w, a, b, yk, GU + .5, .02, **K)
        # Pfosten mit vertieftem Feld, daneben eine schmale Rücklage
        P = [(-2.14, 0), (-2.14, .10), (-1.965, .10), (-1.965, dv), (-r, dv)] if q < 0 else [(r, dv), (1.965, dv), (1.965, .10), (2.14, .10), (2.14, 0)]
        g.sweep('Stone', X(P), [(0, SO), (0, yk)], w=w, smooth=False, **K)
        P2 = P + [(-r, dt + .1)] if q < 0 else [(r, dt + .1)] + P
        g.sweep('Stone', X(P2), [(.09, FUSS), (.09, 1.62), (.05, 1.70), (.05, 1.80), (0, SO)], w=w, age=al + .15, ash=0)
        g.sweep('Stone', X(P2), [(0, 6.36), (.025, 6.38), (.025, 6.44), (0, 6.46), (0, 6.60), (.04, 6.63), (.06, 6.72), (.11, 6.78), (.11, 6.90), (.15, 6.94), (.15, 6.99), (0, yk)], w=w, age=al + .08, ash=0)
        m = c + q * 1.68
        g.sweep('Stone', [(m - .15, 2.05), (m - .15, 6.15), (m + .15, 6.15), (m + .15, 2.05)], [(.05, dv), (.05, dv + .02), (.02, dv + .03), (0, dv - .02)], w=w, plane='v', closed=True, age=al + .05, ash=0)
        a, b = sorted((c + q * (PO + .02), c + q * 2.10))
        g.box(w, a, b, FUSS, SO, 0, .10, faces='ft', age=al + .15, ash=0)
        g.sweep('Stone', [(a, 0), (b, 0)], [(0, 6.60), (.05, 6.68), (.09, 6.78), (.09, 6.92), (.12, 6.99), (0, yk)], w=w, age=al + .08, ash=0)
        g.fig('dk_ranke' + ('_l' if q < 0 else '_r'), *_ort(w, c + q * 2.12, 7.05, .06), w.yaw(c), 1.0)
    # Archivolte
    t = np.linspace(math.pi, 0, 29)
    B_ = [(c + r * math.cos(a), yk + r * math.sin(a)) for a in t]
    g.sweep('Stone', B_, [(.56, .06), (.56, .24), (.50, .26), (.46, .22), (.24, .21), (.22, .24), (.14, .25), (.12, .21), (0, dv)], w=w, plane='v', age=al + .04, ash=0)
    # Verdachung
    H = haubenlinie(c, 5.55, 8.72, 1.12, 21)
    g.sweep('Stone', H, [(.86, 0), (.86, 1.02), (.80, 1.01), (.74, .94), (.70, .90), (.46, .88), (.44, .84), (.38, .52), (.28, .44), (.20, .40), (.16, .26), (.06, .18), (0, .16), (0, 0)], w=w, plane='v', caps=True, age=al + .10, ash=0)
    blechhaube(g, w, H, .86, 1.02, 10.98, .74, mat=BLECH)
    g.fig('dk_portalschild', *_ort(w, c, 7.98, .06), w.yaw(c), 1.0)
    osttuer(g, w, c, dt)
    gitterfluegel(g, w, c)
    # Podest und Stufe
    g.box(w, c - 2.3, c + 2.3, .6, 1.45, dt - .1, .95, 'Platten', faces='flrt', age=.5, ash=0)
    g.box(w, c - 2.9, c + 2.9, .6, 1.31, 0, 1.45, 'Platten', faces='flrt', age=.5, ash=0)
    for q in (-1, 1):
        laterne(g, w, c + q * 3.15, 3.35, 0)


def laterne(*a):
    from dreikoenig_schiff import laterne as l_
    l_(*a)


def _ort(w, s, y, d):
    x, z = w.xz(s, d)
    return x, y, z


def platte(g, w, c, ring_, loecher, d, dick, mat):
    """Holzplatte mit Durchbrüchen in der Wandebene, Koordinaten (x, y) um die Mitte c"""
    P = mit_loechern(ring_, loecher)
    V = [w.map(np.array(c + x), np.array(y), np.array(d)) for x, y in P]
    t, nn = w.at(np.array(.05))
    g.poly(mat, V, n=(float(nn[0]), 0, float(nn[1])), **N0)
    if lmlib.GROB:
        return
    for l in loecher:
        q = l if flaeche2(l) < 0 else l[::-1]                  # im Uhrzeigersinn: Profil zeigt vom Loch weg nach außen
        g.sweep(mat, [(c + x, y) for x, y in q], [(.045, d), (.035, d + .022), (.010, d + .022), (0, d), (0, d - dick)], w=w, plane='v', closed=True, **N0)


def osttuer(g, w, c, d):
    """zweiflügelige Glastür mit Seitenlichtern, darüber Rundfenster und Fächeroberlicht in dunkelrotem Holz"""
    r = 1.395
    y0, ym, yk = 1.44, 6.83, 7.0
    bogen_ = lambda x0, x1, y, R_, n=9: [(x, y + math.sqrt(max(0, R_ * R_ - x * x)) - math.sqrt(max(0, R_ * R_ - .78 * .78))) for x in np.linspace(x0, x1, n)]
    unten = [(-r, y0), (r, y0), (r, 6.98), (.96, 6.98), (.84, 6.90), (.74, ym), (.46, ym)]
    unten += [(.46 * math.cos(t), ym + .46 * math.sin(t)) for t in np.linspace(0, -math.pi, 15)[1:]] + [(-.74, ym), (-.84, 6.90), (-.96, 6.98), (-r, 6.98)]
    L_ = []
    for q in (-1, 1):
        a, b = sorted((q * .08, q * .72))
        L_ += [[(a, 2.12), (b, 2.12), (b, 3.70), (a, 3.70)]]
        m = [(a, 3.98), (b, 3.98)] + bogen_(b, a, 5.02, 1.05)
        L_ += [m]
        a, b = sorted((q * .96, q * 1.27))
        L_ += [[(a, 2.12), (b, 2.12), (b, 3.70), (a, 3.70)], [(a, 3.98), (b, 3.98), (b, 5.06), (a, 5.06)]]
    platte(g, w, c, unten, L_ if not lmlib.FLACH else [], d + .06, .07, TUER)
    r0, g.raum = g.raum, FOYER
    o = Op(c, 2 * r, y0, yk, 'arch', n=16)
    s = o.ss()
    g.between(w, s, np.full_like(s, y0 + .1), o.hi(s), d + (.07 if lmlib.FLACH else .0), 'GlasHaus', age=0, ash=0) if not lmlib.FLACH else g.between(w, s, np.full_like(s, yk), o.hi(s), d + .07, 'GlasHaus', age=0, ash=0)
    g.raum = r0
    if lmlib.GROB:
        return
    N = N0
    # Sprossen der Türflügel, der Seitenlichter und des Oberlichts
    for q in (-1, 1):
        for x in (q * .40,):
            for u, v in ((2.12, 3.70), (3.98, 5.32)):
                g.box(w, c + x - .012, c + x + .012, u, v, d, d + .04, TUER, faces='flr', **N)
        for y in (2.64, 3.17, 4.40, 4.85):
            g.box(w, c + min(q * .08, q * .72), c + max(q * .08, q * .72), y - .012, y + .012, d, d + .04, TUER, faces='ftb', **N)
            g.box(w, c + min(q * .96, q * 1.27), c + max(q * .96, q * 1.27), y - .012, y + .012, d, d + .04, TUER, faces='ftb', **N)
        for u, v in ((1.58, 1.98),):                            # Sockelfelder
            a, b = sorted((c + q * .10, c + q * .70))
            g.sweep(TUER, [(a, u), (a, v), (b, v), (b, u)], [(0, d + .06), (0, d + .085), (-.03, d + .07)], w=w, plane='v', closed=True, **N)
        g.box(w, c + q * .84 - .035, c + q * .84 + .035, y0, 5.35, d + .06, d + .13, TUER, faces='flrt', c=.012, **N)
        g.tube('Messing', [(w.xz(c + q * .05, d + .10)[0], 2.62, w.xz(c + q * .05, d + .10)[1]), (w.xz(c + q * .16, d + .14)[0], 2.62, w.xz(c + q * .16, d + .14)[1])], .012, 6, **N)
    g.box(w, c - .03, c + .03, y0, 5.60, d + .06, d + .11, TUER, faces='flr', **N)
    g.box(w, c - r, c + r, 3.76, 3.90, d + .06, d + .12, TUER, faces='ftb', **N)
    # profilierte Bögen des Holzwerks
    A = [(-r, 5.30), (-.98, 5.30)] + [(x, 5.30 + .52 * math.cos(x / .98 * math.pi / 2) ** .9) for x in np.linspace(-.94, .94, 13)] + [(.98, 5.30), (r, 5.30)]
    g.sweep(TUER, [(c + x, y) for x, y in A], [(.06, d + .06), (.06, d + .10), (.03, d + .12), (0, d + .09), (-.02, d + .06)], w=w, plane='v', **N)
    A = [(-r, 6.72), (-.96, 6.72), (-.80, 6.60), (-.66, 6.58)] + [(.62 * math.cos(t), ym + .62 * math.sin(t)) for t in np.linspace(-2.62, -.52, 11)] + [(.66, 6.58), (.80, 6.60), (.96, 6.72), (r, 6.72)]
    g.sweep(TUER, [(c + x, y) for x, y in A], [(.05, d + .06), (.05, d + .10), (.02, d + .115), (0, d + .06)], w=w, plane='v', **N)
    g.scheibe(w, c, ym, [(.55, d), (.55, d + .10), (.51, d + .13), (.45, d + .11), (.43, d)], 28, TUER, **N)
    for y in (ym,):
        g.box(w, c - .43, c + .43, y - .011, y + .011, d, d + .05, TUER, faces='ftb', **N)
        g.box(w, c - .011, c + .011, y - .43, y + .43, d, d + .05, TUER, faces='flr', **N)
    kreis = lambda R_, a0=0, a1=180, n=25: [(c + R_ * math.cos(math.radians(t)), yk + R_ * math.sin(math.radians(t))) for t in np.linspace(a1, a0, n)]
    g.sweep(TUER, kreis(r), [(0, d + .10), (-.10, d + .10), (-.12, d)], w=w, plane='v', **N)
    g.sweep(TUER, kreis(.98), [(.014, d), (.014, d + .05), (-.014, d + .05), (-.014, d)], w=w, plane='v', **N)
    for t in (22, 48, 74, 106, 132, 158):
        k, q = math.cos(math.radians(t)), math.sin(math.radians(t))
        g.sweep(TUER, [(c + 1.33 * k, yk + 1.33 * q), (c + .5 * k, yk + .5 * q)], [(.014, d), (.014, d + .05), (-.014, d + .05), (-.014, d)], w=w, plane='v', **N)


def gitterfluegel(g, w, c):
    """aufgeschlagene schmiedeeiserne Gittertore vor den Portalpfosten, der südliche Pfosten trägt ein Kreuz"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    E_ = lambda P, r, n=5: g.tube('Eisen', [(w.xz(c + x, d)[0], y, w.xz(c + x, d)[1]) for x, y, d in P], r, n, **N0)
    for q in (-1, 1):
        d = .52
        a, b, e = 2.32 * q, 1.52 * q, 1.42 * q
        E_([(a, 1.45, d), (a, 5.35 if q < 0 else 5.55, d)], .038, 6)
        E_([(b, 1.45, d), (b, 4.45, d)], .028, 6)
        E_([(e, 1.45, d - .55), (e, 4.55, d - .55)], .026, 6)
        for y in (2.02, 2.22, 3.95, 4.15):
            E_([(a, y, d), (b, y, d)], .018)
            E_([(b, y, d), (e, y, d - .55)], .018)
        for y in (2.12, 4.05):
            for i in range(5):
                x = a + (b - a) * (i + .5) / 5
                ri = [(x + .062 * math.cos(t), y + .062 * math.sin(t), d) for t in np.linspace(0, 2 * math.pi, 11)]
                E_(ri, .010, 4)
        for i in range(1, 4):
            x = a + (b - a) * i / 4
            E_([(x, 1.55, d), (x, 4.0 - .1 * i, d)], .014)
            f = i / 4
            E_([(b + (e - b) * f, 1.55, d - .55 * f), (b + (e - b) * f, 4.0, d - .55 * f)], .012)
        # Krummstab und Ranken
        s_p = [(b, 4.15, d), (b - q * -.10, 4.55, d), (a - q * .36, 4.95, d), (a - q * .16, 5.28, d)]
        k = [(a - q * .22 + .20 * math.exp(-.16 * t) * math.cos(t) * q, 5.36 + .20 * math.exp(-.16 * t) * math.sin(t), d) for t in np.linspace(-.6, 8.2, 26)]
        E_(weich3(s_p) + k, .020)
        for (x, y, r_, z) in ((-.30, 4.42, .13, 1), (-.62, 4.62, .11, -1), (-.32, 3.42, .12, -1), (-.60, 2.86, .12, 1)):
            k = [(a + q * -abs(x) * 1.0 + r_ * math.exp(-.18 * t) * math.cos(t) * z * q, y + r_ * math.exp(-.18 * t) * math.sin(t), d) for t in np.linspace(0, 8.5, 22)]
            E_([(a - q * abs(x) + (.32 * z * q), y - .42, d), (a - q * abs(x) + (.22 * z * q), y - .18, d)] + k, .013, 4)
        if q > 0:
            E_([(a, 5.55, d), (a, 6.02, d)], .024, 6)
            E_([(a - .17, 5.80, d), (a + .17, 5.80, d)], .024, 6)
    g.grp = vor


def weich3(P, n=5):
    P = [np.array(p, float) for p in P]
    Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(P[-1])]


def strahlen(g):
    """vergoldetes Strahlenbündel hinter der Wolkengruppe des Ostgiebels"""
    w = R.w[OC]
    c = s_(OC, 0)
    y0, d = 19.70, .18
    rnd = np.random.default_rng(5)
    n = 33
    for i in range(n):
        t = math.radians(3 + 174 * i / (n - 1))
        k, q = math.cos(t), math.sin(t)
        # Länge bis kurz vor das Schräggesims
        weit = (22.02 - y0) / (q + .553 * abs(k)) - .10
        r1 = min(weit, 3.75) * (1 - .10 * (i % 2)) * (1 - .05 * rnd.random())
        for j, (o, h) in enumerate(((-1, .05), (0, .10), (1, .05))):
            b0, b1 = .030, .058
            m = np.array([-q, k])
            p0, p1 = np.array([c, y0]) + .8 * np.array([k, q]) + m * o * .058 * .5, np.array([c, y0]) + (r1 - abs(o) * .16) * np.array([k, q]) + m * o * .112
            e0, e1 = m * b0 * .5, m * b1
            if lmlib.GROB and o:
                continue
            f = 2.6 if lmlib.GROB else 1
            Q = [p1 + e1 * f, p1 - e1 * f, p0 - e0 * f, p0 + e0 * f]
            for (u, v), n_ in (((0, 1), (k, q)), ((1, 2), (q, -k)), ((3, 0), (-q, k))):
                S = [Q[u][0], Q[v][0], Q[v][0], Q[u][0]]
                Y = [Q[u][1], Q[v][1], Q[v][1], Q[u][1]]
                V, N = w.map(np.array(S), np.array(Y), np.array([d, d, d + h, d + h]), np.repeat([[n_[0], n_[1], 0.0]], 4, 0))
                g.add('Gold', V, N, np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], age=0, ash=0)
            V, N = w.map(np.array([a[0] for a in Q]), np.array([a[1] for a in Q]), np.full(4, d + h), np.repeat([[0, 0, 1.0]], 4, 0))
            g.add('Gold', V, N, np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], age=0, ash=0)


def dreieck(g):
    """Dreieck mit dem Gottesnamen in hebräischen Lettern vor kleinem Strahlenkranz"""
    w = R.w[OC]
    c, y0, d = s_(OC, 0), TR + .74, .52
    K = dict(age=ALT + .1, ash=0)
    P = [(c - .52, y0), (c, y0 + .62), (c + .52, y0)]
    g.sweep('Stone', P, [(0, d - .30), (0, d), (-.02, d + .02)], w=w, plane='v', closed=True, **K)
    V, N = w.map(np.array([c - .48, c + .48, c]), np.array([y0 + .02, y0 + .02, y0 + .59]), np.full(3, d + .02), np.repeat([[0, 0, 1.0]], 3, 0))
    g.add('Stone', V, N, np.array([[0, 0], [1, 0], [.5, .6]]), [(0, 1, 2)], **K)
    if lmlib.GROB:
        return
    m = y0 + .20
    for i in range(30):
        t = 2 * math.pi * i / 30
        k, q = math.cos(t), math.sin(t)
        r1 = .74 if i % 2 else .60
        g.sweep('Gold', [(c + .22 * k, m + .22 * q), (c + r1 * k, m + r1 * q)], [(.030, d - .16), (0, d - .10), (-.030, d - .16)], w=w, plane='v', **N0)
    vor, g.grp = g.grp, 'nah'
    B_ = lambda x, u, y, v: g.box(w, c + x, c + u, y0 + y, y0 + v, d + .02, d + .045, 'Gold', faces='flrtb', **N0)
    for x in (-.245, .03):                                     # He
        B_(x, x + .13, .225, .255), B_(x + .10, x + .13, .08, .225), B_(x, x + .028, .08, .185)
    B_(-.075, -.045, .08, .25), B_(-.095, -.075, .225, .255)   # Waw
    B_(.195, .225, .165, .25), B_(.175, .195, .225, .255)      # Jod
    g.grp = vor


INSCHRIFT = ('DAS GESETZ', 'IST DURCH MOSEN', 'GEGEBEN', 'DIE GNADE UND', 'WAHRHEIT IST', 'DURCH IESUM', 'CHRISTUM', 'WORDEN')


# ---------------------------------------------------------------- Westportal
def westportal(g):
    w = R.w[WC]
    c = s_(WC, 0)
    al = ALT + .04
    K = dict(age=al, ash=0)
    X = lambda P: [(c + x, d) for x, d in P]
    yk, r = 4.90, 1.40
    DR, DM, DP = .36, .76, 1.01                                 # Rücklage, Bogenwand, Pfeiler
    li = [(-PW, 0), (-PW, DR), (-2.45, DR), (-2.45, DP), (-1.70, DP), (-1.70, DM)]
    re = [(-x, d) for x, d in li[::-1]]
    for P in (li, re):
        g.sweep('Stone', X(P), [(0, SO), (0, 6.72)], w=w, smooth=False, **K)
    P1, P2 = li + [(-r, DM), (-r, DM - .30)], [(r, DM - .30), (r, DM)] + re
    for P in (P1, P2):
        g.sweep('Stone', X(P), [(.12, FUSS), (.12, 1.52), (.07, 1.62), (.07, 1.74), (.02, SO), (0, SO + .01)], w=w, age=al + .14, ash=0)
    for P in ([(-1.70, DM), (-r, DM), (-r, DM - .30)], [(r, DM - .30), (r, DM), (1.70, DM)]):
        g.sweep('Stone', X(P), [(0, 4.46), (.02, 4.48), (.02, 4.58), (.05, 4.62), (.05, 4.74), (.09, 4.79), (.09, 4.88), (0, yk)], w=w, age=al + .06, ash=0)
    o = Op(c, 2 * r, 1.30, yk, 'arch', n=20)
    g.fenster(w, o, .34, d=DM, glas=None, holz=None, **K)
    g.panel(w, c - 1.70, c + 1.70, SO, 6.74, [Op(c, 2 * r, SO, yk, 'arch', n=20)], d=DM, **K)
    # Gebälk läuft verkröpft durch
    G_ = li + re
    g.sweep('Stone', X(G_), [(0, 6.72), (.03, 6.73), (.03, 6.90), (.06, 6.92), (.06, 7.04), (.12, 7.10), (.13, 7.15), (0, 7.17)], w=w, age=al + .06, ash=0)
    g.sweep('Stone', X(G_), [(0, 7.17), (0, 7.80)], w=w, smooth=False, **K)
    ge = [(0, 7.80), (.05, 7.82), (.10, 7.90), (.13, 7.94), (.28, 7.96), (.30, 7.99), (.30, 8.09), (.34, 8.13), (.39, 8.19), (.40, 8.22), (0, 8.23)]
    g.sweep('Stone', X(G_), ge, w=w, age=al + .12, ash=0)
    g.sweep(BLECH, X(G_), [(.405, 8.20), (.415, 8.235), (0, 8.25)], w=w, age=.8, ash=0)
    for a, b, d0, d1 in ((-PW - .4, PW + .4, 0, DR + .02), (-2.85, 2.85, DR, DM + .02), (-2.85, -1.30, DM, DP + .4), (1.30, 2.85, DM, DP + .4), (-1.30, 1.30, DM, DM + .4)):
        g.box(w, c + a, c + b, 8.20, 8.245, d0, d1, BLECH, faces='t', age=.8, ash=0)
    # zwei Stücke des gesprengten Segmentgiebels
    R_, cx, cy = 2.606, .315, 7.615
    a0, a1 = math.atan2(8.22 - cy, 2.85 - cx), math.atan2(9.95 - cy, 1.47 - cx)
    pr = [(0, -DP), (0, .40), (-.05, .39), (-.11, .31), (-.13, .29), (-.24, .28), (-.26, .24), (-.32, .10), (-.42, .05), (-.44, 0)]
    for q in (-1, 1):
        t = np.linspace(a1, a0, 11)
        P = [(c + q * (cx + R_ * math.cos(a)), cy + R_ * math.sin(a)) for a in t]
        P = P if q > 0 else P[::-1]
        g.sweep('Stone', P, pr, w=w, plane='v', base=DP, caps=True, age=al + .10, ash=0)
        g.sweep(BLECH, P, [(.02, -DP), (.02, .415), (-.03, .42)], w=w, plane='v', base=DP, age=.8, ash=0)
        t = np.linspace(a1 - .10, a0, 9)                        # Feld darunter
        I = [(c + q * (cx + (R_ - .40) * math.cos(a)), cy + (R_ - .40) * math.sin(a)) for a in t]
        F_ = [(c + q * 1.78, 8.22), (c + q * 1.78, I[0][1])] + I + [(I[-1][0], 8.22)]
        t_n, nn = w.at(np.array(.05))
        g.poly('Stone', [w.map(np.array(s), np.array(y), np.array(DP - .04)) for s, y in F_], n=(float(nn[0]), 0, float(nn[1])), **K)
        # innere Stirn mit umlaufendem Gesims
        e = c + q * 1.78
        P = [(e, 0), (e, DP - .04)] if q > 0 else [(e, DP - .04), (e, 0)]
        g.sweep('Stone', P, [(0, 8.22), (0, 9.36)], w=w, **K)
        P = [(e, 0), (e, DP + .30)] if q > 0 else [(e, DP + .30), (e, 0)]
        g.sweep('Stone', P, [(0, 9.34), (.05, 9.40), (.09, 9.50), (.19, 9.54), (.21, 9.58), (.21, 9.70), (.26, 9.75), (.30, 9.84), (0, 9.90)], w=w, caps=True, age=al + .10, ash=0)
        a, b = sorted((c + q * 1.47, c + q * 1.80))
        g.box(w, a, b, 9.84, 9.90, 0, DP + .38, faces='b', age=al + .1, ash=0)                    # Unterseite am offenen Ende
        g.fig('dk_konsole', *_ort(w, c + q * 2.075, 5.55, DP), w.yaw(c), 1.0)
        laterne(g, w, c + q * 4.4, 3.25, .0)
    # Kartusche mit ovalem Fenster
    g.fig('dk_westkartusche', *_ort(w, c, 6.08, DM), w.yaw(c), 1.0)
    ov = Op(c, .92, 8.12 - .68, 8.12 + .68, 'oval')
    r0, g.raum = g.raum, FOYER
    s = ov.ss()
    dg = DM + .47
    g.between(w, s, ov.lo(s), ov.hi(s), dg, 'GlasHaus', age=0, ash=0)
    g.raum = r0
    if not lmlib.GROB:
        for i in range(8):
            t = math.pi * i / 4 + math.pi / 8 * 0
            k, q = math.cos(t), math.sin(t)
            g.sweep('Eisen', [(c + .46 * k, 8.12 + .68 * q), (c + .13 * k, 8.12 + .19 * q)], [(.012, dg), (.012, dg + .03), (-.012, dg + .03), (-.012, dg)], w=w, plane='v', **N0)
        g.scheibe(w, c, 8.12, [(.14, dg), (.14, dg + .04), (0, dg + .05)], 14, 'EisenHell', sq=(1.0, 1.3), **N0)
    westtuer(g, w, c, DM - .33)
    g.box(w, c - 2.6, c + 2.6, .5, 1.30, DM - .4, 1.62, 'Platten', faces='flrt', age=.5, ash=0)


def westtuer(g, w, c, d):
    """schwere Holztür, Kämpfer, Fächeroberlicht mit Nabe"""
    r = 1.40
    yk = 4.90
    M = 'TuerDunkel'
    tuer(g, w, c, 2 * r, 1.29, 4.42, d, 2, 3, M)
    g.box(w, c - r, c + r, 4.42, 4.86, d, d + .05, M, faces='ftb', **N0)
    g.sweep(M, [(c - r, d + .05), (c + r, d + .05)], [(0, 4.44), (.03, 4.46), (.03, 4.52), (0, 4.54), (0, 4.70), (.04, 4.73), (.09, 4.80), (.09, 4.90), (0, 4.92)], w=w, **N0)
    o = Op(c, 2 * r, yk, yk, 'arch', n=20)
    s = o.ss()
    r0, g.raum = g.raum, FOYER
    g.between(w, s, np.full_like(s, yk), o.hi(s), d + .02, 'GlasHaus', age=0, ash=0)
    g.raum = r0
    if lmlib.GROB:
        return
    B_ = lambda R_, n=21: [(c + R_ * math.cos(t), yk + R_ * math.sin(t)) for t in np.linspace(math.pi, 0, n)]
    g.sweep(M, B_(r), [(0, d + .10), (-.09, d + .10), (-.11, d)], w=w, plane='v', **N0)
    g.sweep(M, B_(.86), [(.018, d), (.018, d + .06), (-.018, d + .06), (-.018, d)], w=w, plane='v', **N0)
    g.scheibe(w, c, yk, [(.34, d), (.34, d + .08), (.29, d + .11), (.24, d + .08), (0, d + .09)], 24, M, **N0)
    for t in (22.5, 45, 67.5, 112.5, 135, 157.5):
        k, q = math.cos(math.radians(t)), math.sin(math.radians(t))
        g.sweep(M, [(c + 1.33 * k, yk + 1.33 * q), (c + .33 * k, yk + .33 * q)], [(.016, d), (.016, d + .06), (-.016, d + .06), (-.016, d)], w=w, plane='v', **N0)
    g.box(w, c - .07, c + .07, yk + .3, yk + r - .05, d, d + .11, M, faces='flr', c=.02, **N0)


def bau():
    g = Geo()
    for k, (i, q) in enumerate(((OA, 1), (OE, -1), (WA, -1), (WE, 1))):
        fluegelfeld(g, i, q, 20 + k)
    risalit(g, OC, 30, PO)
    risalit(g, WC, 40, PW)
    giebel(g, OC, 3.4)
    giebel(g, WC, .35)
    ostportal(g)
    westportal(g)
    strahlen(g)
    dreieck(g)
    if not lmlib.GROB:
        for k, z in enumerate(INSCHRIFT):
            schrift(g, R.w[WC], s_(WC, 0), TR + .05 + 1.62 - .158 * k, .092, z, .545, 'TuerDunkel', .15, .22)
    for i, d in ((OC, .20), (WC, .20)):
        w = R.w[i]
        c = s_(i, 0)
        g.fig('dk_ostgiebel' if i == OC else 'dk_westgiebel', *_ort(w, c, TR + .05, d), w.yaw(c), 1.0)
    L_ = [(t_(i, v) - .92, t_(i, v) + .92) for i, q in ((OA, 1), (OE, -1), (WA, -1), (WE, 1)) for v in (q * 7.9,)]
    PO_, PW_ = (t_(OC, 0) - PO, t_(OC, 0) + PO), (t_(WC, 0) - PW, t_(WC, 0) + PW)
    glieder(g, True, ALT, luecken=L_ + [PO_, PW_], gurtluecken=[PO_, PW_])
    kollision(g)
    return g


def kollision(g):
    for q, a, b in ((1, RIS, RIS + .3), (-1, -RIS - 1.1, -RIS)):
        for z0, z1 in ((-3.1, -1.4), (1.4, 3.1)):
            kasten_(g, a, z0, b, z1, .3, 8.2)
    kasten_(g, RIS, -2.9, RIS + 1.45, 2.9, .3, 1.40)
    kasten_(g, -RIS - 1.62, -2.6, -RIS, 2.6, .3, 1.30)


ANSICHTEN = {
    'ost': ansicht((60, 1.7, 9), (33, 11, 0), 56, (110, 40)), 'ostportal': ansicht((43.5, 1.7, 3.0), (34, 5.6, 0), 70, (110, 40)), 'west': ansicht((-64, 1.7, 8), (-33, 11, 0), 50, (240, 32)),
    'westportal': ansicht((-42, 1.7, 1.2), (-34, 6.6, 0), 74, (240, 32)), 'nah': ansicht((38.5, 1.7, 1.6), (33.4, 3.4, -.4), 74, (110, 40)),
}
