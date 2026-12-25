"""Finanzministerium: zwei Höfe aus rotem Klinker mit Terrakottagliederung, Querflügel und gläserne Tonne über dem Lichthof

Belegt: Grundriss und Dachhöhen aus LoD2, Wandaufbau, Fensterformen und Achsabstand (4,2 m) nach fünf Hoffotos, Tonne nach einem Innenfoto.
Angenommen: Verteilung der Achsen auf die vier Hofseiten, Fenster des Treppenturms am Westkopf, Abschlüsse der Tonne.
"""
from finanzlib import *

INFO = info('finanz_hof.glb', 'Höfe des Finanzministeriums, Wandaufbau und Fenster nach Hoffotos, Achsverteilung und Treppenturm angenommen, Glastonne nach Innenfoto')
KL, TK = 'KlinkerRot', 'Terrakotta'
HI, HA, HV = 20.0, 50.90, 19.60                              # Hof: innere und äußere Flucht, halbe Tiefe
OBEN = 22.25                                                 # Oberkante der Klinkerwand


def bogen(g, w, o, aus=.05, br=.26, alt=.35, fries=True):
    """Bogenrahmen aus Formsteinen mit Rundstab"""
    P = [p for p in o.contour() if p[1] >= o.y1 - .01]
    g.sweep(TK, P, [(br, 0), (br, aus), (br - .06, aus + .03), (br - .09, aus), (0, aus), (0, -.02)], w=w, plane='v', caps=True, age=alt, ash=0)


def fenster_(g, w, s, br, y0, y1, dep=.30, kp=.62, raum=AMT, rahmen=True):
    o = Op(s, br, y0, y1, 'arch', n=12 if br > 1.2 else 8)
    r0, g.raum = g.raum, raum
    g.fenster(w, o, dep, mat=TK, cols=1, rows=1, rahmen=.075, glas='GlasHaus', holz='FensterBraun', age=.4, ash=0)
    g.raum = r0
    kreuz(g, w, o, -dep + .02, mat='FensterBraun', kp=kp)
    if rahmen:
        bogen(g, w, o)
    return o


def band(g, w, a, b, y, h, aus=.06, alt=.4):
    zug(g, [w.xz(a, 0), w.xz(b, 0)], [(0, y), (aus * .5, y + .02), (aus, y + h * .3), (aus, y + h * .6), (aus * 1.6, y + h * .75), (aus * 1.6, y + h * .9), (0, y + h)], mat=TK, alt=alt)


@nah
def felder(g, w, s, br, y, h, n=5):
    """Brüstungsfries aus Terrakottaplatten unter den Fenstern des zweiten Obergeschosses"""
    b = br / n
    for i in range(n):
        c = s - br / 2 + b * (i + .5)
        g.sweep(TK, [(c - b * .44, y), (c - b * .44, y + h), (c + b * .44, y + h), (c + b * .44, y)], [(0, 0), (0, .05), (-.05, .05)], w=w, plane='v', closed=True, age=.3, ash=0)
        g.scheibe(w, c, y + h / 2, [(b * .27, .005), (0, .05)], 6, TK, age=.25, ash=0)


@nah
def rauten(g, w, s, y, r=.16):
    g.scheibe(w, s, y, [(r, .0), (r, .025), (r * .55, .04), (r * .5, .015), (0, .035)], 4, TK, age=.3, ash=0)


def bogenfries(g, w, a, b, y=21.52):
    """Rundbogenfries auf kleinen Konsolen und Klinkergesims mit Rinne"""
    P = [w.xz(a, 0), w.xz(b, 0)]
    zug(g, P, [(0, y + .34), (.10, y + .36), (.10, y + .52), (.14, y + .54), (.14, y + .60), (.24, y + .66), (.24, OBEN), (.30, OBEN + .02), (.36, OBEN + .14), (.34, OBEN + .15), (-.2, OBEN + .16)], mat=TK, alt=.4)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    n = max(1, int(round((b - a) / .60)))
    d = (b - a) / n
    for i in range(n + 1):
        c = a + d * i
        g.sweep(TK, [(c - .07, y - .10), (c - .07, y + .10), (c + .07, y + .10), (c + .07, y - .10)], [(0, 0), (0, .10), (-.07, .10)], w=w, plane='v', closed=True, age=.35, ash=0)
    x = np.linspace(-1, 1, 7)
    for i in range(n):
        c, r = a + d * (i + .5), d / 2 - .07
        s = c + x * d / 2
        u = y + .10 + np.sqrt(np.maximum(0, 1 - (np.clip(x * d / 2 / r, -1, 1)) ** 2)) * r
        g.between(w, s, u, np.full(7, y + .36), .10, TK, age=.35, ash=0)
    g.grp = vor


def wand_(g, P, ax, br=2.10, treppe=(), dach=True, alt=.42, seed=0):
    """eine Hofwand: ax = Fensterachsen, treppe = Achsen der schmalen Treppenfenster"""
    w = Wand(P)
    L = w.L
    ug, eg, o1, o2 = [], [], [], []
    for s in ax:
        o = Op(s, 1.45, 2.55, 4.15, 'seg', .22, n=8)
        g.fenster(w, o, .32, mat=TK, cols=1, rows=1, rahmen=.075, glas='GlasHaus', holz='FensterBraun', age=.5, ash=0)
        kreuz(g, w, o, -.30, mat='FensterBraun')
        ug.append(o)
        eg.append(fenster_(g, w, s, br * .94, 6.35, 8.35))
        o1.append(fenster_(g, w, s, br, 11.35, 13.95))
        for e in (-1, 1):
            o2.append(fenster_(g, w, s + e * .62, .92, 17.05, 19.20, kp=.60, rahmen=False))
        for e in (-1, 1):
            bogen(g, w, o2[-1 if e > 0 else -2], br=.16)
        g.lathe(TK, (s, .05), [(.15, 17.06), (.15, 17.16), (.10, 17.24), (.085, 17.30), (.085, 18.86), (.12, 18.92), (.16, 19.10), (.17, 19.18)], 10, w=w, age=.3, ash=0)
        felder(g, w, s, 2.45, 16.32, .42)
        block(g, w, s - 1.30, s + 1.30, 16.88, 17.05, -.02, .12, .45, TK, faces='flrtb')
        block(g, w, s - br / 2 - .22, s + br / 2 + .22, 11.18, 11.35, -.02, .12, .45, TK, faces='flrtb')
        block(g, w, s - br / 2 - .18, s + br / 2 + .18, 6.18, 6.35, -.02, .12, .5, TK, faces='flrtb')
    for a, b in zip(ax, ax[1:]):
        for y in (15.55, 10.05):
            rauten(g, w, (a + b) / 2, y)
    tr = []
    for s in treppe:                                         # Treppenhaus: gekuppelte kleine Bogenfenster auf halber Höhe
        for y in (4.0, 7.2, 9.3, 12.4, 14.6, 17.8, 20.1):
            for e in (-1, 1):
                tr.append(fenster_(g, w, s + e * .42, .60, y, y + .85, dep=.24, rahmen=False))
                bogen(g, w, tr[-1], br=.12)
    g.panel(w, 0, L, .55, 2.30, [], mat=TK, age=.75, ash=0)
    g.rect(w, 0, L, -1.0, .56, .06, age=.6, ash=1)
    m = 2.4 if tr else 0                                     # das Treppenfeld hat eigene Fensterhöhen
    if tr:
        lochwand(g, w, 0, m, 2.30, OBEN, tr, mat=KL, age=alt, ash=1)
    lochwand(g, w, m, L, 2.30, OBEN, ug + eg + o1 + o2, mat=KL, age=alt, ash=1)
    band(g, w, 0, L, 2.22, .22, .07, .6)
    band(g, w, 0, L, 5.15, .30, .08, .5)
    band(g, w, 0, L, 10.45, .34, .08)
    bogenfries(g, w, 0, L)
    return w


def schiefergeschoss(g, w, ax, ein=.12, y1=24.75):
    """senkrecht verschiefertes Geschoss mit Rechteckfenstern über der Traufe"""
    v = Wand([w.xz(0, -ein), w.xz(w.L, -ein)])
    ops = []
    for s in ax:
        o = Op(s, 1.32, 22.82, 24.32)
        g.fenster(v, o, .16, frame=[(.09, 0), (.09, .03), (0, .03)], mat='Zink', cols=1, rows=1, rahmen=.07, glas='GlasHaus', holz='FensterBraun', age=.3, ash=0)
        kreuz(g, v, o, -.14, mat='FensterBraun', kp=.9)
        ops.append(o)
    g.panel(v, 0, v.L, OBEN + .05, y1, ops, mat=SCHIEFER, age=.3, ash=1)
    zug(g, [v.xz(0, 0), v.xz(v.L, 0)], [(0, y1 - .04), (.05, y1 - .02), (.05, y1 + .05), (-.1, y1 + .08)], mat='Zink', alt=.4)
    return v


def schraege(g, v, ax, tief, y0=24.78, y1=28.95, l=0.0, r=0.0):
    """Dachfläche über dem Schiefergeschoss mit gekuppelten Dachfenstern; l, r = Verlängerung der Oberkante an den Kehlen"""
    p = lambda s, d, y: (v.xz(s, d)[0], y, v.xz(s, d)[1])
    flaeche(g, SCHIEFER, [p(0, 0, y0), p(v.L, 0, y0), p(v.L + r, -tief, y1), p(-l, -tief, y1)], age=.33, ash=1)
    dachkante(g, [v.xz(-l, -tief), v.xz(v.L + r, -tief)], y1 + .02, k=.6)
    nei = lambda y: (y - y0) / (y1 - y0) * tief
    for s in ax:
        for e in (-.50, .50):
            dachfenster(g, v, s + e, 25.55, nei, br=.80, h=1.05, mat='Zink')


def hof(g, q):
    a, b = (HI, HA) if q > 0 else (-HA, -HI)
    lang = [2 * HV * .5 + 4.2 * (i - 4) for i in range(9)]   # neun Achsen auf den langen Seiten
    kurz = [(HA - HI) / 2 + 4.2 * (i - 2.5) for i in range(6)]
    # Nordflügel (Blick nach Süden), Südflügel, Seite im Westen und im Osten des Hofs
    seiten = {'n': [(a, -HV), (b, -HV)], 's': [(b, HV), (a, HV)], 'w': [(a, HV), (a, -HV)], 'o': [(b, -HV), (b, HV)]}
    for k, P in seiten.items():
        ax = kurz if k in 'ns' else lang
        kopf = (k == 'o') == (q > 0) and k in 'wo'           # Seite des Kopfbaus: dort liegt dessen Dach schon darüber
        A = ax
        if k == 'w' and q < 0:                               # Treppenturm am Westkopf verdeckt die mittlere Achse
            A = [s for i, s in enumerate(ax) if i != 4]
        w = wand_(g, P, A, treppe=(1.30,) if k in 'ns' else ())
        if kopf:
            v = Wand([w.xz(0, -.12), w.xz(w.L, -.12)])
            g.rect(v, 0, v.L, OBEN + .05, 25.05, 0, SCHIEFER, age=.3, ash=1)
            f = lambda s, d, y: (w.xz(s, d)[0], y, w.xz(s, d)[1])
            flaeche(g, BLECH, [f(0, -.10, 25.04), f(w.L, -.10, 25.04), f(w.L, -1.1, 25.08), f(0, -1.1, 25.08)], age=.5, ash=0)
            continue
        v = schiefergeschoss(g, w, A)
        t = 2.75
        schraege(g, v, A, t, l=t, r=t)
    for s in (a + .22, b - .22):                             # Fallrohre in den Ecken
        for z in (-HV + .14, HV - .14):
            g.tube('KupferBraun', [(s, .6, z), (s, 21.6, z)], .055, 8, age=.4, ash=0)


def treppenturm(g):
    """Vorbau in der Mitte der Hofseite des Westkopfs, ragt als Dachhaus über die Traufe"""
    x, v, y1 = -49.20, 4.40, 28.05
    P = [(-HA - .1, v), (x, v), (x, -v), (-HA - .1, -v)]
    F = Front(P)
    for i in range(3):
        w = F.wand(i)
        ops = []
        if i == 1:
            for s in (w.L / 2 - 2.6, w.L / 2, w.L / 2 + 2.6):
                for y in (3.2, 7.6, 12.0, 16.4, 20.2):
                    ops.append(fenster_(g, w, s, 1.25, y, y + 1.7, kp=.6))
            for s in (w.L / 2 - 2.6, w.L / 2, w.L / 2 + 2.6):
                o = Op(s, 1.3, 24.0, 25.7)
                g.fenster(w, o, .2, frame=[(.09, 0), (.09, .03), (0, .03)], mat='Zink', cols=1, rows=1, rahmen=.07, glas='GlasHaus', holz='FensterBraun', age=.3, ash=0)
                ops.append(o)
        lochwand(g, w, 0, w.L, -1.0, OBEN, [o for o in ops if o.y1 < OBEN], mat=KL, age=.42, ash=1)
        bogenfries(g, w, 0, w.L)
    x0 = -57.5
    G = Front([(x0, v), (x, v), (x, -v), (x0, -v)])
    for i in range(3):
        w = G.wand(i)
        o = [Op(s, 1.3, 24.0, 25.7) for s in (w.L / 2 - 2.6, w.L / 2, w.L / 2 + 2.6)] if i == 1 else []
        g.panel(w, 0, w.L, OBEN + .1, y1, o, d=-.02, mat=SCHIEFER, age=.32, ash=1)
    zug(g, G.P, [(0, y1 - .2), (.10, y1 - .14), (.22, y1 - .02), (.22, y1 + .08), (-.3, y1 + .12)], mat='Zink', alt=.4)
    p = [(x0, y1 + .1, v), (x, y1 + .1, v), (x, y1 + .1, -v), (x0, y1 + .1, -v)]
    f0, f1 = (x0, 29.90, 0), (x - 3.2, 29.90, 0)
    flaeche(g, 'KupferGrau', [p[0], p[1], f1, f0], age=.5, ash=0)
    flaeche(g, 'KupferGrau', [p[2], p[3], f0, f1], age=.5, ash=0)
    g.poly('KupferGrau', [p[1], p[2], f1], n=(.6, .8, 0), age=.5, ash=0)


def querfluegel(g):
    """Dächer beiderseits des Lichthofs und die Wände über der Traufe der Glastonne"""
    for q in (-1, 1):
        a, b = sorted((q * 7.35, q * 17.15))
        flaeche(g, SCHIEFER, [(a, 29.02, 24.2), (b, 29.02, 24.2), (b, 29.02, -23.0), (a, 29.02, -23.0)], age=.5, ash=0)
        w = Wand([(q * 7.35, -18.3), (q * 7.35, 18.3)] if q > 0 else [(q * 7.35, 18.3), (q * 7.35, -18.3)])
        g.rect(w, 0, w.L, 21.4, 29.04, 0, 'Zink', age=.4, ash=0)
        for z in (-12.0, -4.0, 4.0, 12.0):
            lichtkuppel(g, q * 12.3, z, 29.04, a=1.1, b=1.1)
    for z, s in ((18.3, 1), (-18.3, -1)):                    # Anschlüsse vor Mittelbau und Nordbau
        a, b = (18.2, 24.3) if s > 0 else (-23.0, -18.2)
        flaeche(g, SCHIEFER, [(-7.4, 29.02, b), (7.4, 29.02, b), (7.4, 29.02, a), (-7.4, 29.02, a)], age=.5, ash=0)
        w = Wand([(7.4, z), (-7.4, z)] if s > 0 else [(-7.4, z), (7.4, z)])
        g.rect(w, 0, w.L, 21.4, 29.04, 0, 'PutzWeiss', age=.3, ash=0)


def tonne(g):
    """Stahl-Glas-Tonne über dem Lichthof: zwölf Binder, Sprossenraster, Laufsteg am First"""
    R0, R1, H, zl = 7.30, 21.75, 6.05, 18.28
    r = (R0 * R0 + H * H) / (2 * H)                          # Segmentbogen durch Kämpfer und Scheitel
    yc = R1 + H - r
    w0 = math.asin(R0 / r)
    n = 6 if lmlib.GROB else 14
    A = np.linspace(-w0, w0, n + 1)
    Z = np.linspace(-zl, zl, 2 if lmlib.GROB else 25)
    P = lambda a, z, d=0.0: ((r + d) * math.sin(a), yc + (r + d) * math.cos(a), z)
    V = np.array([[P(a, z) for z in Z[::-1]] for a in A])
    N = np.array([[(math.sin(a), math.cos(a), 0) for z in Z] for a in A])
    UV = np.array([[(r * a, z) for z in Z[::-1]] for a in A])
    g.grid('GlasHaus', V, N, UV, age=0, ash=0)
    for z in np.linspace(-zl, zl, 5 if lmlib.GROB else 13):
        g.tube('Zink', [P(a, z, .03) for a in A], .07, 5, age=.3, ash=0)
    if not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        for z in Z[1::2]:
            g.tube('Zink', [P(a, z, .02) for a in A], .035, 4, age=.3, ash=0)
        g.grp = vor
        for a in A:
            g.tube('Zink', [P(a, -zl, .02), P(a, zl, .02)], .03, 4, age=.3, ash=0)
    for q in (-1, 1):                                        # Rinnen am Fuß der Tonne
        g.box(Wand([(q * 7.0, zl), (q * 7.0, -zl)] if q < 0 else [(q * 7.0, -zl), (q * 7.0, zl)]), 0, 2 * zl, 21.5, 21.95, -.35, .30, 'Zink', faces='flrt', age=.4, ash=0)


def bau():
    g = Geo()
    for q in (1, -1):
        hof(g, q)
    treppenturm(g)
    querfluegel(g)
    tonne(g)
    kasten_(g, -HI, -19.6, HI, 23.8, -1.0, 22.2)
    for q in (-1, 1):
        a, b = sorted((q * 7.3, q * (HI - .1)))
        kasten_(g, a, -19.6, b, 23.8, 22.2, 24.8)
        a, b = sorted((q * 7.3, q * 17.2))
        kasten_(g, a, -23.0, b, 24.2, 24.8, 29.0)
    kasten_(g, -7.3, -18.3, 7.3, 18.3, 22.2, 26.5)
    kasten_(g, -HA, -4.4, -49.2, 4.4, -1.0, 28.1)
    return g


strahler = lambda: []                                         # nur die Elbfront ist angestrahlt
ANSICHTEN = {
    'hof': ansicht((24, 14, 15), (44, 13, -10), 68, (190, 50)), 'luft': ansicht((70, 75, 90), (0, 20, 0), 46, (160, 45)), 'tonne': ansicht((2, 42, 44), (0, 25, 0), 50, (150, 45)),
}
