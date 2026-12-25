"""Altmarkt-Galerie, Hofbau am Herbert-Wehner-Platz mit weißem Rasterturm und Glasdach der Webergasse. Quellen in aglib.py.

Turm: 15,8 x 16 m, Dachterrasse 21,4, Rahmen 25,0 (Laserdaten); vier Felder je Seite, Fenster 2,85 x 2,7 m (Fotos 2020 und 2022).
Glasdach: 10 m breit, 38 m lang, Rippen alle 3,8 m, Zugstäbe zum Turm alle 7,6 m. Angenommen: Ost- und Nordseite des Flachbaus.
"""
from aglib import *

MITTE = (419.0, 118.0)
INFO = info('ag_hof.glb', MITTE, ao_weite=3.0, teilhoehe=8.0, notes='Turm und Glasdach nach Fotos und Laserdaten, Ost- und Nordseite des Flachbaus angenommen')

TSW, TSO, TNO, TNW = (410.57, 136.67), (426.27, 138.5), (428.12, 122.62), (412.42, 120.79)
FLACH_O = 11.40
LAMPEN = []


def turmfenster(f, s0, s1, y0, y1, zu):
    """Bürofenster im weißen Raster: tiefe Laibung, schmaler Lüftungsflügel, zum Teil geschlossene Jalousie"""
    g, w = f.g, f.w
    f.ops.append((s0, s1, y0, y1))
    leibung(g, w, s0, s1, y0, y1, -.34, 0, 'GStein', 'lrtb', age=.3, ash=0)
    d = -.34
    if lmlib.GROB:
        g.scheibe_raum(w, s0, s1, y0, y1, d, 0)
        return
    m, h = s0 + (s1 - s0) * .34, y0 + .62
    if zu:
        g.rect(w, s0, s1, y0, y1, d - .02, 'GJalousie', **N0)
    else:
        for a, b, u, v in ((s0, m, y0, h), (s0, m, h, y1), (m, s1, y0, h), (m, s1, h, y1)):
            g.scheibe_raum(w, a + .04, b - .04, u + .04, v - .04, d, 0)
    for a, b, u, v in ((s0, s0 + .07, y0, y1), (s1 - .07, s1, y0, y1), (m - .035, m + .035, y0, y1), (s0, s1, y0, y0 + .07), (s0, s1, y1 - .07, y1), (s0, s1, h - .03, h + .03)):
        kasten(g, w, a, b, u, v, d - .04, d + .06, 'GProfil')


def vorhang(g, w, s0, s1, y0, y1, br=1.42, ho=2.05, raum=2):
    """glatte Glasfassade mit feinen Fugen"""
    if lmlib.GROB:
        g.rect(w, s0, s1, y0, y1, 0, 'GGlasF', uvo=(-s0, -y0), age=0, ash=himmel(w) / 4 + .05)
        return
    n, m = max(1, int(round((s1 - s0) / br))), max(1, int(round((y1 - y0) / ho)))
    S, Y = np.linspace(s0, s1, n + 1), np.linspace(y0, y1, m + 1)
    for u, v in zip(Y[:-1], Y[1:]):
        for a, b in zip(S[:-1], S[1:]):
            g.scheibe_raum(w, a + .012, b - .012, u + .012, v - .012, 0, raum if u > 3 else 4)
    g.rect(w, s0, s1, y0, y1, -.02, 'GProfil', **N0)
    for y in Y[1:-1]:
        kasten(g, w, s0, s1, y - .025, y + .025, -.02, .035, 'GProfil', 'ftb')


def turm(g):
    E = [TSW, TSO, TNO, TNW]
    r = random.Random(4)
    Z = [(11.30, 14.00), (14.68, 17.38), (18.06, 20.76)]
    for i in range(4):
        a, b = E[i], E[(i + 1) % 4]
        sued = i == 0
        f = Front(g, a, b, top=25.0, fuss=-.6 if sued else 10.8, kappe=False)
        L = f.L
        x = np.linspace(.45, L - .45, 5)
        for y0, y1 in Z:
            for k in range(4):
                turmfenster(f, x[k] + .44, x[k + 1] - .44, y0, y1, r.random() < .42)
        f.ops.append((.88, L - .88, 21.62, 24.30))                                  # offene Dachterrasse
        for k in (1, 2, 3):
            if not lmlib.FLACH:
                p = f.w.xz(x[k], -.36)
                g.lathe('GPutzWeiss', p, [(.15, 21.4), (.15, 24.32)], 6 if lmlib.GROB else 14, **N0)
        if sued:                                                                     # zwei Geschosse hohe Ladenfront
            f.laden(.95, 7.45, tuer=5.6, text='FISCH', farbe='GSchriftBlau', saat=91, puppen=False, plakat=False)
            f.laden(8.35, 14.85, tuer=10.1, text='', saat=92, puppen=False, plakat=False)
        if not lmlib.GROB:                                                           # Geländer aus Rohren
            for y in (21.95, 22.25, 22.55):
                rohr(g, f.w, .9, L - .9, y, -.30, .018 if y < 22.5 else .026, segs=5)
            for s in np.linspace(.95, L - .95, 13):
                kasten(g, f.w, s - .02, s + .02, 21.5, 22.55, -.33, -.27, 'GChrom')
        f.fertig()
        LAMPEN.extend(f.lampen)
    # Innenseite des Rahmens, Deckel, Dachterrasse
    I = versatz(E, .72)
    for i in range(4):
        w = Wand([I[(i + 1) % 4], I[i]])
        L = w.L
        g.rect(w, 0, L, 24.30, 25.0, 0, 'GStein', age=.35, ash=0)
        g.rect(w, 0, L, 21.38, 21.62, 0, 'GStein', age=.35, ash=0)
        for a, b in ((0, .16), (L - .16, L)):
            g.rect(w, a, b, 21.62, 24.30, 0, 'GStein', age=.35, ash=0)
        v = Wand([E[i], E[(i + 1) % 4]])
        q = v.L
        g.sweep('GStein', [(.72, 0), (q - .72, 0)], [(0, 24.30), (-.72, 24.30)][::-1], w=v, smooth=False, age=.3, ash=0)
        g.sweep('GStein', [(.72, 0), (q - .72, 0)], [(0, 21.62), (-.72, 21.62)], w=v, smooth=False, age=.3, ash=0)
        for s, k in ((.88, 'r'), (q - .88, 'l')):
            a, b = (s - 1, s) if k == 'r' else (s, s + 1)
            wangen(g, v, a, b, 21.62, 24.30, -.72, 0, 'GStein', k, age=.3, ash=0)
    ringflaeche(g, 'GKappe', E, I, 25.0, 25.02)
    g.poly('GPlatten', [(x, 21.4, z) for x, z in versatz(E, .7)], n=(0, 1, 0), age=.35, ash=0)
    if not lmlib.GROB:                                                               # Aufzugskopf und Pflanzkübel
        m = np.mean(E, 0)
        quader(g, 'GPutz', m[0] + 2.2, m[0] + 5.8, m[1] - 3.4, m[1] - .6, 21.4, 22.6)
        for x, z in ((m[0] - 5, m[1] + 5.2), (m[0] + 1, m[1] + 6), (m[0] - 5.4, m[1] - 1)):
            g.lathe('GKuebel', (x, z), [(.30, 21.4), (.38, 22.0), (.34, 22.0), (0, 21.95)], 12, **N0)


def glasdach_webergasse(g):
    """flaches Glasdach: Rippen quer, Pfetten längs, Glasplatten auf Punkthaltern, zwei Stützen am Ostende"""
    A, D = np.array((400.4, 140.95)), np.array((1.0, .1165))
    D = D / np.linalg.norm(D)
    Q = np.array([-D[1], D[0]])                                                      # nach Süden
    LAENGE, B, yt = 38.0, 10.0, 10.36
    p = lambda s, q: A + D * s + Q * q
    r3 = lambda s, q, y: np.array([p(s, q)[0], y, p(s, q)[1]])
    if lmlib.GROB:
        g.poly('GDachglasF', [r3(0, -B / 2, yt), r3(LAENGE, -B / 2, yt), r3(LAENGE, B / 2, yt), r3(0, B / 2, yt)], n=(0, 1, 0), **N0)
        g.poly('GDachglasF', [r3(0, -B / 2, yt - .03), r3(LAENGE, -B / 2, yt - .03), r3(LAENGE, B / 2, yt - .03), r3(0, B / 2, yt - .03)], n=(0, -1, 0), **N0)
        if lmlib.FLACH:
            return
    n = 10
    for i in range(n + 1):
        s = .35 + (LAENGE - .7) * i / n
        for q0, q1, h0, h1 in ((-.2, -B / 2 + .25, .34, .10), (.2, B / 2 - .25, .34, .10)):  # Rippen verjüngen sich zum Rand
            a, b = p(s, q0), p(s, q1)
            w = Wand([a, b])
            for dd, f in ((.035, 1), (-.035, -1)):
                V = np.array([[(w.xz(0, dd)[0], yt - .12 - h0, w.xz(0, dd)[1]), (w.xz(w.L, dd)[0], yt - .12 - h1, w.xz(w.L, dd)[1])],
                              [(w.xz(0, dd)[0], yt - .10, w.xz(0, dd)[1]), (w.xz(w.L, dd)[0], yt - .10, w.xz(w.L, dd)[1])]])
                N = np.broadcast_to([w.n[0][0] * f, 0, w.n[0][1] * f], V.shape)
                g.grid('GMetallH', V, N, np.zeros((2, 2, 2)), **N0)
            for y0, y1, ny in ((yt - .12 - h0, yt - .12 - h1, -1), (yt - .10, yt - .10, 1)):
                V = np.array([[(*w.xz(0, e)[:1], y0, w.xz(0, e)[1]), (*w.xz(w.L, e)[:1], y1, w.xz(w.L, e)[1])] for e in (-.06, .06)])
                g.grid('GMetallH', V, np.broadcast_to([0, float(ny), 0], V.shape), np.zeros((2, 2, 2)), **N0)
    g.tube('GMetallH', [r3(0, 0, yt - .34), r3(LAENGE, 0, yt - .34)], .15, 6 if lmlib.GROB else 16, **N0)
    g.tube('GMetallH', [r3(0, -B / 2 + .55, yt - .30), r3(LAENGE, -B / 2 + .55, yt - .30)], .09, 5 if lmlib.GROB else 10, **N0)
    if not lmlib.GROB:
        for q in (-3.6, -2.4, -1.2, 1.2, 2.4, 3.6, 4.75, -4.75):                    # Pfetten
            balken(g, r3(0, q, yt - .10), r3(LAENGE, q, yt - .10), .05, .10, 'GMetallH')
        vor = g.grp
        for i in range(n):
            s0, s1 = .35 + (LAENGE - .7) * i / n + .02, .35 + (LAENGE - .7) * (i + 1) / n - .02
            for k in range(8):
                q0, q1 = -B / 2 + B * k / 8 + .012, -B / 2 + B * (k + 1) / 8 - .012
                g.grp = 'glas'
                W_ = [r3(s0, q0, yt), r3(s1, q0, yt), r3(s1, q1, yt), r3(s0, q1, yt)]
                g.poly('GDachglas', W_, n=(0, 1, 0), uv=np.array([[0, 0], [s1 - s0, 0], [s1 - s0, 1.25], [0, 1.25]]), age=.24, ash=.3)
                g.grp = 'nah'
                for e in (.18, .82):
                    c = p(s0 + (s1 - s0) * e, (q0 + q1) / 2)
                    g.lathe('GChrom', c, [(0, yt - .10), (.02, yt - .10), (.02, yt - .01), (.05, yt), (.05, yt + .012), (0, yt + .02)], 7, **N0)
        g.grp = vor
        for i in range(n):                                                           # Strahler
            for q in (-2.9, 2.9):
                c = p(.35 + (LAENGE - .7) * (i + .5) / n, q)
                g.lathe('GMetallH', c, [(0, yt - .66), (.085, yt - .66), (.085, yt - .28), (0, yt - .24)], 10, **N0)
                g.lathe('GStrahler', c, [(.075, yt - .662), (0, yt - .662)], 10, **N0)
            if i % 2 == 0:
                c = p(.35 + (LAENGE - .7) * (i + .5) / n, 0)
                LAMPEN.append(((c[0], yt - .9, c[1]), 260.0))
    w = Wand([TSW, TSO])
    for s in (1.0, 5.3, 10.5, 14.8):                                                # Zugstäbe zum Turm
        a = w.xz(s, .02)
        k = (np.array(a) - A) @ D
        b = r3(k, 1.2, yt - .02)
        g.tube('GMetallH', [(a[0], 13.55, a[1]), tuple(b)], .035, 4 if lmlib.GROB else 8, **N0)
        kasten(g, w, s - .12, s + .12, 13.35, 13.75, 0, .05, 'GMetallH')
    for s, q in ((33.6, -3.0), (34.4, 4.2)):                                        # Stützen auf Steinkegeln
        c = p(s, q)
        k = 8 if lmlib.GROB else 24
        g.lathe('GBeton', c, [(.46, .3), (.44, .62), (.29, 1.50), (0, 1.52)], k, age=.4, ash=0)
        g.lathe('GMetallH', c, [(.215, 1.5), (.215, yt - .62), (.25, yt - .60), (.25, yt - .46), (0, yt - .44)], k, **N0)
        g.kol([(c[0] - .4, c[1] - .4), (c[0] + .4, c[1] - .4), (c[0] + .4, c[1] + .4), (c[0] - .4, c[1] + .4)], 0, 10)
    balken(g, r3(33.55, -4.3, yt - .48), r3(34.5, 4.75, yt - .48), .22, .22, 'GMetallH')


def bau():
    g = Geo()
    LAMPEN.clear()
    OS, ON, NW_ = (430.69, 134.46), (435.54, 92.83), (412.22, 90.15)
    f = Front(g, OS, ON, top=FLACH_O)                                                # Ostseite: Glasecke, dann Läden zwischen Steinpfeilern
    f.ops.append((0, 9.0, BODEN, FLACH_O - .55))
    vorhang(g, f.w, 0, 9.0, BODEN, FLACH_O - .55)
    f.laden(10.2, 17.6, tuer=12.0, text='KAFFEE', saat=93)
    f.laden(18.85, 26.2, tuer=24.4, text='MODE', saat=94)
    f.laden(27.45, 34.8, tuer=29.2, text='SCHMUCK', saat=95)
    f.eingang(36.4, 38.9)
    f.fertig()
    LAMPEN.extend(f.lampen)
    f = Front(g, (426.72, 134.0), OS, top=FLACH_O)
    f.ops.append((0, f.L, BODEN, FLACH_O - .55))
    vorhang(g, f.w, 0, f.L, BODEN, FLACH_O - .55)
    f.fertig()
    f = Front(g, ON, NW_, top=FLACH_O)
    for i in range(3):
        f.laden(2.2 + 7.1 * i, 7.9 + 7.1 * i, text=('SPIELE', 'TASCHEN', 'WÄSCHE')[i], saat=96 + i)
    f.fertig()
    LAMPEN.extend(f.lampen)
    f = Front(g, NW_, (412.08, 91.34), top=FLACH_O)
    f.fertig()
    f = Front(g, (412.08, 91.34), (409.75, 91.0), top=FLACH_O)
    f.fertig()
    f = Front(g, (405.15, 130.0), (411.32, 130.7), top=FLACH_O)
    f.fertig()
    # Turmseiten, die neben dem Flachbau bis zum Boden reichen
    f = Front(g, TSO, (426.79, 134.0), top=11.0, kappe=False)
    f.fertig()
    f = Front(g, (411.27, 130.7), TSW, top=11.0, kappe=False)
    f.fertig()
    g.poly('GGruendach', [(x, 11.0, z) for x, z in ((411.5, 91.6), (412.6, 90.7), (435.0, 93.3), (430.2, 134.0), (426.4, 133.6), (411.3, 130.3), (405.6, 129.6), (409.9, 91.4))], n=(0, 1, 0), age=.4, ash=0)
    if not lmlib.GROB:                                                               # Kiesrand und Lüfter
        for x, z, r, h in ((420, 100, .6, .9), (426, 108, .5, .7), (417, 112, .7, 1.1), (429, 118, .5, .8)):
            g.lathe('GKappe', (x, z), [(r, 11.0), (r, 11.0 + h), (0, 11.2 + h)], 16, **N0)
    turm(g)
    glasdach_webergasse(g)
    g.kol([(405.0, 130.0), (411.2, 130.8), TSW, TSO, (426.79, 134.0), OS, ON, NW_, (409.8, 91.0)], -1.0, 11.2)
    g.kol([TSW, TSO, TNO, TNW], 11.0, 25.0)
    A, D = np.array((400.4, 140.95)), np.array((.9933, .1157))
    Q = np.array([-D[1], D[0]])
    g.kol([tuple(A + D * s + Q * q) for s, q in ((0, -5), (38, -5), (38, 5), (0, 5))], 10.0, 10.4)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
