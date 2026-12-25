"""Altmarkt-Galerie, Block C südlich der Zahnsgasse mit Nordflügel, Flachbau, Haupteingang und Glasvordach auf dem Platz. Quellen in aglib.py.

Die Südseite ist aus einem Foto entzerrt (Vorbau, Läden, Loggia, Schriftschienen), das Glasvordach folgt dem Foto von 2003 und den
Laserdaten: Zähne wachsen von 9,9 m im Westen auf 12,5 m im Osten. Angenommen: Nordseite, Westseite über dem Flachbau, Rampenhaus.
"""
from aglib import *

MITTE = (366.0, 238.0)
INFO = info('ag_c.glb', MITTE, ao_weite=3.5, teilhoehe=9.0, notes='Südseite und Vordach nach Foto und Laserdaten, Nordseite und Einrichtung angenommen')

SW, SO, NO, NW = (345.72, 275.73), (407.43, 263.29), (395.58, 204.49), (333.87, 216.93)
P = [SW, SO, NO, NW]
LAMPEN = []


def windfang(g, w, s0, s1, r=2.62, oben=8.80):
    """runder gläserner Eingang, der als Trommel aus der Wand tritt"""
    m, u = (s0 + s1) / 2, BODEN
    n = 5 if lmlib.GROB else 9
    A = np.linspace(-math.pi / 2, math.pi / 2, n + 1)
    Q = [w.xz(m + r * math.sin(a), r * math.cos(a) * .96 - TIEF) for a in A]
    for i in range(n):
        v = Wand([Q[i], Q[i + 1]])
        ri, L = himmel(v), v.L
        if lmlib.GROB:
            g.rect(v, 0, L, u, oben, 0, 'GGlasF', uvo=(0, -u), age=0, ash=ri / 4 + .05)
            g.rect(v, 0, L, 4.17, 5.83, .02, 'GBruest', **N0)
            continue
        kasten(g, v, -.035, .035, u, oben, -.08, .04, 'GProfil', 'flr')
        g.rect(v, .035, L - .035, 4.2, 5.8, 0, 'GBruest', **N0)
        for y in (3.05, 4.17, 5.83, oben - .05):
            kasten(g, v, 0, L, y - .035, y + .035, -.06, .05, 'GProfil', 'ftb')
        g.scheibe_klar(v, .035, L - .035, 5.87, oben - .09, 0, ri)
        g.scheibe_klar(v, .035, L - .035, 3.09, 4.13, 0, ri)
        if i in (3, 4, 5):                                                          # Türflügel
            for a, b in ((0.035, .10), (L - .10, L - .035)):
                kasten(g, v, a, b, u, 3.02, -.05, .03, 'GMetallH')
            kasten(g, v, .035, L - .035, u + .01, u + .14, -.05, .03, 'GMetallH')
            g.scheibe_klar(v, .10, L - .10, u + .14, 3.0, 0, ri)
            x, z = v.xz(L - .2 if i % 2 else .2, .08)
            g.tube('GChrom', [(x, u + .75, z), (x, u + 1.6, z)], .016, 6, **N0)
        else:
            g.scheibe_klar(v, .035, L - .035, u + .05, 3.0, 0, ri)
    c = w.xz(m, -TIEF)
    for y, mat, ny in ((oben, 'GMetall', 1), (oben - .12, 'GSoffitW', -1), (4.6, 'GSoffitW', -1)):
        g.poly(mat, [(q[0], y, q[1]) for q in Q], n=(0, ny, 0), **N0)
    if not lmlib.GROB:
        for i in range(n):
            v = Wand([Q[i], Q[i + 1]])
            g.rect(v, 0, v.L, oben - .12, oben, .03, 'GMetall', **N0)
        for a in (-.9, -.3, .3, .9):
            x, z = w.xz(m + 1.4 * math.sin(a), 1.4 * math.cos(a) - TIEF)
            leuchte(g, x, z, 4.6, .12, False, 'GILicht')
        for y in (3.92, 4.22, 4.88, 5.18):                                          # Schriftzug an gebogenen Rohren
            R = [w.xz(m + 2.86 * math.sin(a), 2.86 * math.cos(a) * .96 - TIEF) for a in np.linspace(-1.35, .2, 9)]
            g.tube('GChrom', [(x, y, z) for x, z in R], .018, 5, **N0)
        q = Wand([w.xz(m - 2.35, 1.15), w.xz(m + .25, 2.22)])
        galerie_schrift(g, q, q.L / 2, 3.95, .72, .18)
    return c


def vordach(g):
    """Glasvordach vor dem Haupteingang: zwei Doppelträger auf Rohrbündeln, darauf gläserne Zähne, die nach Osten hin aufklappen"""
    yt = 9.90
    WK = [np.array(q) for q in ((380.2, 273.6), (380.9, 279.0), (381.9, 284.4), (383.0, 289.8), (384.2, 295.4))]
    E0, E1 = np.array((391.2, 269.3)), np.array((405.6, 299.0))
    e = lambda f: E0 + (E1 - E0) * f
    r3 = lambda p, y: np.array([p[0], y, p[1]])
    tal = [.04 + .176 * k for k in range(6)]

    def glas(a, b, c, streben):
        """dreieckige Glasfläche a (Spitze im Westen), b und c im Osten, mit Sprossen"""
        nn = np.cross(b - a, c - a)
        nn /= np.linalg.norm(nn)
        nn = nn if nn[1] > 0 else -nn
        if lmlib.GROB:
            g.poly('GDachglasF', [a, b, c], n=nn, **N0)
            return
        vor, g.grp = g.grp, 'glas'
        u = (b - a) / np.linalg.norm(b - a)
        v = np.cross(nn, u)
        g.poly('GDachglas', [a, b, c], n=nn, uv=np.array([[(q - a) @ u, (q - a) @ v] for q in (a, b, c)]), age=.24, ash=.3)
        g.grp = vor
        for k in range(streben):
            f = (k + 1) / streben
            g.tube('GTraeger', [a + (b - a) * f, a + (c - a) * f], .035 if f < 1 else .055, 4, **N0)
        for q in (b, c):
            g.tube('GTraeger', [a, q], .045, 4, **N0)

    for k in range(5):
        W_, a, b, c = WK[k], e(tal[k]), e(tal[k] + .135), e(tal[k + 1])
        A, V0, S, V1 = r3(W_, yt), r3(a, yt), r3(b, 12.45), r3(c, yt)
        glas(A, V0, S, 6)
        glas(A, S, V1, 6)
        if k < 4:
            glas(V1, A, r3(WK[k + 1], yt), 3)
        if not lmlib.GROB:                                                           # offene Stirn im Osten: Pfosten
            for f in (.35, .68):
                p = V0 + (S - V0) * f
                q = V0 + (V1 - V0) * (f * .77)
                g.tube('GTraeger', [p, q], .04, 4, **N0)
            for p in (V0, V1):                                                      # Querträger unter den Tälern, laufen im Westen zusammen
                balken(g, A - [0, .16, 0], p - [0, .16, 0], .14, .24, 'GMetallH')
    glas(r3(WK[4], yt), r3(e(tal[5]), yt), r3(e(1.0), yt), 6)
    glas(r3(WK[0], yt), r3(e(-.02), yt), r3(e(tal[0]), yt), 6)
    # Randträger, je zwei Walzprofile
    w0, w1 = np.array((379.7, 270.2)), np.array((384.9, 299.0))
    for (p, q), n in (((E0, E1), np.array((-.9, .436))), ((w0, w1), np.array((.98, -.178)))):
        for v, y in ((0, yt - .20), (.42, yt - .52)):
            a, b = p + n * v, q + n * v
            if lmlib.GROB:
                if v == 0:
                    balken(g, r3(a, y - .15), r3(b, y - .15), .16, .55, 'GMetallH')
                continue
            for dy in (-.13, .13):
                balken(g, r3(a, y + dy), r3(b, y + dy), .16, .03, 'GMetallH')
            balken(g, r3(a, y), r3(b, y), .03, .24, 'GMetallH')
    # Rohrbündel auf Betonkegeln
    for p, q, F, nr, auss in ((E0, E1, (.11, .32, .62, .93), 4, np.array((.9, -.436))), (w0, w1, (.13, .34, .55, .78), 2, np.array((-.98, .178)))):
        t = (q - p) / np.linalg.norm(q - p)
        for f in F:
            o = p + (q - p) * f - auss * .25
            x, z = o
            boden = .62 if z < 282 else .85
            g.lathe('GBeton', (x, z), [(.44, boden - .4), (.42, boden), (.33, boden + 1.10), (0, boden + 1.12)], 8 if lmlib.GROB else 24, age=.4, ash=0)
            for i in range(nr if not lmlib.GROB else 2):
                d = (i / (nr - 1) - .5) * (1.35 if nr == 4 else .95)
                s = (i % 2) * .42 - .21
                a = np.array([x + t[0] * d * .16, boden + 1.08, z + t[1] * d * .16])
                b = r3(p + (q - p) * f + t * d - auss * (.21 + s), yt - (.33 if s < 0 else .65))
                g.tube('GMetallH', [a, b], .085, 5 if lmlib.GROB else 12, **N0)
    if not lmlib.GROB:                                                               # Windverband aus dünnen Stäben
        for k in range(4):
            a, b = r3(WK[k], yt - .35), r3(e(tal[k + 1] + .176), yt - .35)
            g.tube('GChrom', [a, b], .012, 4, **N0)
            a, b = r3(WK[k + 1], yt - .35), r3(e(tal[k + 1]), yt - .35)
            g.tube('GChrom', [a, b], .012, 4, **N0)
        for f in (.12, .32, .52, .72, .92):
            p = (e(f) + (w0 + (w1 - w0) * f)) / 2
            g.lathe('GMetallH', p, [(0, yt - .95), (.10, yt - .95), (.10, yt - .55), (0, yt - .5)], 10, **N0)
            g.lathe('GStrahler', p, [(.09, yt - .952), (0, yt - .952)], 10, **N0)
            LAMPEN.append(((p[0], yt - 1.2, p[1]), 180.0))


def bau():
    g = Geo()
    LAMPEN.clear()
    # Ostseite am Herbert-Wehner-Platz
    f = ordnung(Front(g, SO, NO), 6, text=3, tafel='r')
    f.fertig()
    LAMPEN.extend(f.lampen)
    # Westseite: unten verdeckt durch Nordflügel und Flachbau
    f = Front(g, NW, SW)
    L = f.L
    f.streifen(1.0, 4.7, 'l')
    f.streifen(L - 4.7, L - 1.0, 'r')
    f.eingang(L - 9.1, L - 6.65)
    f.loggia(15.3, 44.7, 6)
    for i, (a, b) in enumerate(((19.0, 27.6), (28.85, 38.1), (39.35, 49.5))):
        f.laden(a, b, tuer=a + 2.0 + i, text=WORTE[i], saat=60 + i, kaesten=(0, 3, 0)[i])
    f.fertig(0, 17.0, 5.8)
    f.fertig(17.0, L)
    LAMPEN.extend(f.lampen)
    # Nordseite
    f = Front(g, NO, NW)
    f.streifen(1.0, 4.7, 'l', segel=False)
    f.fertig(0, 10.0)
    f.fertig(10.0, f.L, 15.8)
    LAMPEN.extend(f.lampen)
    # Südseite mit Haupteingang
    f = Front(g, SW, SO)
    w = f.w
    f.laden(47.85, 54.9, tuer=54.0, text='TECHNIK', saat=71)
    f.laden(32.7, 36.95, text=None, saat=72)
    f.laden(42.15, 46.55, tuer=43.4, text=None, saat=73)
    f.rahmen(36.95, 42.15, BODEN, LADEN_O + .05)
    if not lmlib.GROB:
        raumkasten(g, w, 36.95, 42.15, BODEN + .02, 4.6, -TIEF - .05, -9.0, 'GIWand', 'GIBoden')
        raumkasten(g, w, 36.95, 42.15, 5.75, LADEN_O + .05, -TIEF - .05, -6.0, 'GIWand', 'GIBoden')
        f.lampe(39.5, 3.8, -3.0, 260.0)
        f.lampe(39.5, 7.9, -2.6, 140.0)
    windfang(g, w, 36.95, 42.15)
    f.fenster(25.5, 31.5, 5.85, 8.75, 4, 3)
    f.fenster(40.0, 46.55, 10.7, 13.75, 0, 3)
    f.loggia(7.7, 55.25, 6)
    f.tafeln(56.2, 61.3, [4.7, 5.95, 7.2, 8.45], ['SCHUHE', 'SPORT', 'BÜCHER', 'MODE'], ['GSchriftWeiss', 'GSchriftOrange', 'GSchriftRot', 'GSchriftWeiss'])
    if not lmlib.GROB:
        for s in (13.0, 18.0, 23.0):                                                # kleine Wandstrahler über der Mauer
            strahlerarm(g, w, s, 9.4, 1.2)
    f.fertig()
    LAMPEN.extend(f.lampen)
    dachkranz(g, P)
    kuppel(g, (377.5, 239.0), oben=18.90)
    # Nordflügel, 16,0 m
    top = 16.10
    FL = [(382.46, 200.17), (341.07, 200.25), (341.22, 201.86), (311.22, 205.7), (314.55, 221.6), (333.9, 217.2)]
    strassenwand(g, FL[0], FL[1], text=1, laeden=(1.2, 40.2, 6.5), oben=(10.75, 13.80), lampen=LAMPEN, top=top)
    f = Front(g, FL[2], FL[3], top=top)                                             # Nordseite zur Zahnsgasse
    f.laden(2.0, 9.4, tuer=4.0, text='SPORT', saat=81)
    f.laden(10.65, 18.0, tuer=15.6, text='MODE', saat=82)
    f.streifen(20.2, 22.4, 'l', oben=14.4, treppe=False, segel=False)
    f.fertig()
    LAMPEN.extend(f.lampen)
    f = Front(g, FL[3], FL[4], boden=.10, top=top, fuss=-1.2)                       # Schriftwand zum Westen
    f.fertig()
    m = f.L / 2 - .6
    galerie_schrift(g, f.w, m, 12.35, 1.35, .22)
    f.tafeln(m - 3.4, m + 3.4, [6.4, 7.6, 8.8, 10.0, 11.15], ['SCHUHE', 'MODE', 'SPORT', 'BÜCHER', 'TECHNIK'], ['GSchriftRot', 'GSchriftWeiss', 'GSchriftOrange', 'GSchriftWeiss', 'GSchriftWeiss'])
    f = Front(g, FL[4], FL[5], top=top)
    f.fertig(u=5.8)
    f = Front(g, (385.85, 206.45), (384.58, 200.28), top=top)                       # Ostende neben dem Giebel
    f.fertig()
    f = Front(g, (384.58, 200.28), (382.46, 200.17), top=top)
    f.fertig()
    g.poly('GGruendach', [(x, top - .15, z) for x, z in ((385.4, 206.3), (384.2, 200.7), (341.5, 200.7), (341.6, 202.2), (311.8, 206.1), (315.0, 221.1), (333.9, 216.8))], n=(0, 1, 0), age=.4, ash=0)
    # Flachbau an der Westseite, 6,0 m
    FB = [(311.6, 222.3), (309.25, 229.96), (310.92, 237.98), (337.03, 232.67)]
    f = Front(g, (315.66, 227.82), FB[1], boden=.10, top=6.05, fuss=-1.2)
    f.fertig()
    f = Front(g, FB[1], FB[2], boden=.05, top=6.05, fuss=-1.2)
    f.rahmen(4.9, 6.1, .05, 2.45, .15, mat='GMetallDunkel')
    g.rect(f.w, 4.9, 6.1, .05, 2.45, -.15, 'GMetallDunkel', **N0)
    f.fertig()
    f = Front(g, FB[2], FB[3], boden=.35, top=6.05, fuss=-1.2)
    for i in range(4):
        s = 3.0 + 5.6 * i
        f.rahmen(s, s + 4.2, 3.6, 5.2, .20, 'lrtb', 'GMetallDunkel')
        g.rect(f.w, s, s + 4.2, 3.6, 5.2, -.20, 'GLamelle' if not lmlib.GROB else 'GLamelleF', **N0)
    f.fertig()
    f = Front(g, (314.55, 221.6), (315.66, 227.82), boden=.10, top=6.05, fuss=-1.2)
    f.fertig()
    g.poly('GRinne', [(x, 5.95, z) for x, z in ((315.0, 221.4), (316.0, 228.1), (309.7, 230.2), (311.3, 237.5), (336.9, 232.3), (333.9, 217.4))], n=(0, 1, 0), age=.5, ash=0)
    # Rampenhaus mit dunklen Steintafeln und Sitzstufe davor
    D = [(375.0, 271.3), (377.6, 287.2), (380.7, 286.7), (378.0, 270.7)]
    for i in range(4):
        a, b = D[i], D[(i + 1) % 4]
        v = Wand([a, b])
        g.rect(v, 0, v.L, .2, 5.2, 0, 'GMauer', age=.45, ash=0)
    g.poly('GRinne', [(x, 5.2, z) for x, z in D], n=(0, 1, 0), age=.4, ash=0)
    if not lmlib.GROB:
        v = Wand([D[2], D[3]])
        kasten(g, v, .4, v.L - .4, .2, 1.08, 0, .55, 'GBeton', 'flrt', age=.35)
        for i in range(4):
            a, b = D[i], D[(i + 1) % 4]
            v = Wand([a, b])
            g.sweep('GKappe', [(0, 0), (v.L, 0)], [(0, 5.12), (.03, 5.12), (.03, 5.24), (-.35, 5.24)], w=v, smooth=False, **N0)
    vordach(g)
    # Kollision
    g.kol(P, -1.0, 20.5)
    g.kol([FL[4], FL[3], FL[2], FL[1], FL[0], (384.58, 200.28), (385.85, 206.45), (360, 212)], -1.0, 16.0)
    g.kol([(315.0, 221.4), (315.8, 228.0), FB[1], FB[2], FB[3], (334.5, 218.5)], -1.2, 6.0)
    g.kol(D, -.5, 5.2)
    m = w.xz(39.5, 0)
    g.kol([(m[0] + 2.4 * math.cos(a), m[1] + 2.4 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], 0, 8.8)
    E0, E1, w0, w1 = np.array((391.2, 269.3)), np.array((405.6, 299.0)), np.array((379.7, 270.2)), np.array((384.9, 299.0))
    for p, q, F, a in ((E0, E1, (.11, .32, .62, .93), (.9, -.436)), (w0, w1, (.13, .34, .55, .78), (-.98, .178))):
        for f_ in F:
            x, z = p + (q - p) * f_ - np.array(a) * .25
            g.kol([(x - .4, z - .4), (x + .4, z - .4), (x + .4, z + .4), (x - .4, z + .4)], 0, 9.3)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
