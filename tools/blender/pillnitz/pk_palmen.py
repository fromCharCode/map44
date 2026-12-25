"""Palmenhaus im Schlosspark (1859 bis 1861, Eisen und Glas): achteckige Mittelhalle, beiderseits ein Vorbau mit geputzter Giebelwand, lange Flügel.
Rahmen: Mitte der Mittelhalle in x, +z blickt nach Südsüdost zum Park. Maße aus drei gemeinsam gelösten Fotos (Rest 5 Bildpunkte), geeicht am
Umriss und am DOM1 (Spitze 24,8, Traufe der Halle 21,2, Firste 20,7 und 18,55). Der Ostflügel steht auf 90 cm höherem Sockel als der Westflügel.
Angenommen: Rückseite (niedriger Wirtschaftsstreifen), Bepflanzung, östliche Giebelwand als Spiegelbild"""
from pillib import *

INFO = info('pk_palmen.glb', 'Palmenhaus im Schlosspark Pillnitz', x=9874.3, z=4470.4, yaw=26.2, boden=12.0, flut=.3)
R, ZC = 7.23, 4.8                                                # Innenkreis und Mitte des Achtecks
HK = R * math.tan(math.pi / 8)
YS, YB0, YB1, YT = 13.45, 18.28, 18.55, 21.0                     # Sockel, Band, Unterkante Traufe
XG, XP = 14.6, 13.45                                             # Giebelwand des Vorbaus außen, innere Pfeilerkante
XF, XE = 46.3, 46.9                                              # Ende des Flügels: Glas, Giebelwand außen
ZV, ZF = 6.32, 4.5                                               # Glasfront Vorbau, Flügel
FIRST, HINTEN, STREIF = (2.15, 20.70), (-2.6, 18.30), (-6.35, 17.85)
FFIRST, FHINTEN, FSTREIF = (1.45, 18.55), (-2.0, 16.90), (-4.9, 16.50)
YV, YF = 18.62, 16.85                                            # Traufen Vorbau, Flügel
WEISS, PUTZ, STEIN, INNEN = 'PiRahmenHell', 'PiBeige', 'PiStein', 'PiMauerDunkel'


def glas(g, pts, n, fern='PiGlasFern'):
    """Scheibe; eigene Gruppe, damit sie beim Backen kein Licht wegnimmt"""
    alt, g.grp = g.grp, 'glas'
    g.poly(fern if lmlib.FLACH else 'PiGlasKlar', [tuple(p) for p in pts], n=tuple(n), **N0)
    g.grp = alt


def leiste(g, P, Q, n, b, h, unten=True, mat=WEISS):
    """Sprosse von P nach Q auf einer Glasfläche mit Normale n"""
    P, Q, n = (np.array(q, float) for q in (P, Q, n))
    t = Q - P
    if np.linalg.norm(t) < .05:
        return
    s = np.cross(n, t / np.linalg.norm(t)) * b / 2
    o = n * h
    g.poly(mat, [tuple(q) for q in (P - s + o, Q - s + o, Q + s + o, P + s + o)], n=tuple(n), **N0)
    if lmlib.GROB:
        return
    m = s / (b / 2)
    for k in (-1, 1):
        g.poly(mat, [tuple(q) for q in (P + k * s, Q + k * s, Q + k * s + o, P + k * s + o)], n=tuple(k * m), **N0)
    if unten:
        g.poly(mat, [tuple(q) for q in (P - s - o * .4, Q - s - o * .4, Q + s - o * .4, P + s - o * .4)], n=tuple(-n), **N0)


def feldwand(g, w, a, b, y0, y1, felder, teile, riegel, pf=.13, innen=False, luecke=None, enden=True):
    """Glaswand zwischen a und b: Pfosten an den Feldgrenzen, dazwischen Sprossen und durchlaufende Riegel. luecke = (s0, s1, y) für eine Tür"""
    r = Wand([w.xz(w.L), w.xz(0)])

    def stab(s0, s1, u0, u1, d0, d1, f):
        g.box(w, s0, s1, u0, u1, d0, d1, WEISS, faces=f, **N0)
        if innen and not lmlib.GROB:
            g.rect(r, w.L - s1, w.L - s0, u0, u1, -d0, WEISS, **N0)

    L = luecke or (1e9, 1e9, 0)
    for u, v, q0 in ((a, min(b, L[0]), y0), (L[0], L[1], L[2]), (L[1], b, y0)) if luecke else ((a, b, y0),):
        P, N = w.map(np.array([u, v, v, u]), np.array([q0, q0, y1, y1]), np.zeros(4), np.tile([0, 0, 1.0], (4, 1)))
        glas(g, P, N[0])
    br = (b - a) / felder
    for i in range(felder + 1):
        s = a + br * i
        if enden or 0 < i < felder:
            if lmlib.FLACH:                                      # so schmale Kästen lässt die Weitstufe weg, die Pfosten prägen aber das Bild
                P, N = w.map(np.array([s, s]), np.array([y0, y1]), np.array([.03, .03]), np.tile([0, 0, 1.0], (2, 1)))
                leiste(g, P[0], P[1], N[0], pf * 1.6, 0)
                continue
            stab(s - pf / 2, s + pf / 2, y0, y1, -.08, .06, 'flr')
    if lmlib.FLACH:
        return
    k = 2 if lmlib.GROB else 1                                   # Mittelstufe: halb so viele Sprossen, doppelt so breit
    for i in range(felder):
        for j in range(k, teile, k):
            s = a + br * (i + j / teile)
            stab(s - .017 * k, s + .017 * k, L[2] if L[0] < s < L[1] else y0, y1, -.03, .025, 'flr')
    for y in riegel[::k]:
        for u, v in ((a, L[0]), (L[1], b)) if luecke and y < L[2] else ((a, b),):
            stab(u, v, y - .022 * k, y + .022 * k, -.035, .03, 'ftb')


def dachfeld(g, T, F, n, je=.42, quer=6, rand=True):
    """verglaste Dachfläche: T = Traufpunkte (links, rechts), F = Firstpunkte (links, rechts), Sprossen in der Falllinie"""
    T, F = np.array(T, float), np.array(F, float)
    n = np.array(n, float) / np.linalg.norm(n)
    glas(g, [T[0], T[1], F[1], F[0]] if np.linalg.norm(F[1] - F[0]) > .01 else [T[0], T[1], F[0]], n)
    if lmlib.FLACH:
        return
    k = 2 if lmlib.GROB else 1
    L = np.linalg.norm(T[1] - T[0])
    m = max(1, int(round(L / je)))
    for i in range(k if rand else 0, m + (0 if rand else 1), k):
        leiste(g, T[0] + (T[1] - T[0]) * i / m, F[0] + (F[1] - F[0]) * i / m, n, .034 * k, .03)
    if not lmlib.GROB:
        for i in range(1, quer):                                  # überlappende Scheiben
            leiste(g, T[0] + (F[0] - T[0]) * i / quer, T[1] + (F[1] - T[1]) * i / quer, n, .022, .012, False, 'PiZink')


def ecken(r, y=None):
    """Eckpunkte des Achtecks mit Innenkreis r, im Grundriss oder auf Höhe y; Reihenfolge wie bei den Wänden (Süd zuerst, gegen den Uhrzeigersinn)"""
    q = r / math.cos(math.pi / 8)
    P = [(q * math.sin(a), ZC + q * math.cos(a)) for a in (math.radians(-22.5 + 45 * i) for i in range(8))]
    return P if y is None else [np.array([x, y, z]) for x, z in P]


def halle(g):
    E = ecken(R)
    unten = [14.23, 15.03, 15.85, 16.66, 17.50]
    for i in range(8):
        w = Wand([E[i], E[(i + 1) % 8]])
        L = w.L
        voll = i in (0, 1, 7)
        if voll:
            feldwand(g, w, 0, L, YS, YB0, 3, 5, unten, innen=True, luecke=(L / 2 - .93, L / 2 + .93, 16.0) if i == 0 else None)
        elif i in (2, 6):                                        # bis zur Front des Vorbaus
            k = E[2][1] - ZV
            a, b = (0, k) if i == 2 else (L - k, L)
            feldwand(g, w, a, b, YS, YB0, 1, 4, unten, innen=True)
        feldwand(g, w, 0, L, YB1, YT, 3, 5, [19.45, 19.86], innen=True)
        if not lmlib.GROB:                                       # Rundbögen unter der Traufe
            br = L / 15
            for j in range(15):
                c = br * (j + .5)
                t = np.linspace(0, math.pi, 7)
                s, y = c - (br / 2 - .01) * np.cos(t), YT - .22 + (br / 2 - .01) * np.sin(t)
                S = np.stack([s, s], 1)
                Y = np.stack([y, np.full(7, YT + .02)], 1)
                V, N = w.map(S.ravel(), Y.ravel(), np.full(14, .028), np.tile([0, 0, 1.0], (14, 1)))
                g.grid(WEISS, V.reshape(7, 2, 3), N.reshape(7, 2, 3), np.stack([S, Y], -1), **N0)
        # Eckpfeiler mit Kapitell, am Band und unter der Traufe
        for a, b in ((0, .17), (L - .17, L)):
            u = YS if voll or (i == 2 and a == 0) or (i == 6 and a > 0) else YB0
            g.box(w, a, b, u, YT, -.08, .085, WEISS, faces='flr', **N0)
            if not lmlib.GROB:
                for y0, y1, d in ((YS, YS + .18, .11), (YB0 - .30, YB0, .12), (YB1, YB1 + .12, .11), (YT - .62, YT - .56, .11), (YT - .20, YT, .13)):
                    if y0 >= u:
                        g.box(w, a, b, y0, y1, .08, d, WEISS, faces='flrtb', **N0)
    P = [tuple(p) for p in E]
    g.sweep(WEISS, P, [(.05, YB0 - .02), (.10, YB0 + .03), (.10, YB1 - .10), (.17, YB1 - .05), (.17, YB1), (.02, YB1 + .02)], closed=True, **N0)
    g.sweep(WEISS, P, [(.03, YT - .02), (.08, YT + .02), (.08, YT + .10), (.20, YT + .18), (.24, YT + .24), (.24, YT + .32), (.10, YT + .32), (.10, YT + .24)], closed=True, **N0)
    if not lmlib.GROB:
        for x, z in ecken(R + .05):
            g.tube(WEISS, [(x, YS, z), (x, YT, z)], .05, 5, **N0)
    # Zeltdach: der obere Teil liegt etwas höher über den Lüftungsklappen
    stuf = [(R + .12, YT + .26, 2.55, 23.50), (2.65, 23.62, .55, 24.80)]
    for r0, y0, r1, y1 in stuf:
        A, B = ecken(r0, y0), ecken(r1, y1)
        for i in range(8):
            j = (i + 1) % 8
            a = math.radians(45 * i)
            n = np.array([math.sin(a) * (y1 - y0), r0 - r1, math.cos(a) * (y1 - y0)])
            n /= np.linalg.norm(n)
            dachdreieck(g, A[i], A[j], B[i], B[j], n)
            leiste(g, A[i], B[i], (n + [0, 1, 0]) / np.linalg.norm(n + [0, 1, 0]), .09, .06)
    if not lmlib.FLACH:
        g.sweep(WEISS, [tuple(p) for p in ecken(2.6)], [(0, 23.46), (.05, 23.48), (.05, 23.62), (0, 23.64)], closed=True, **N0)
    g.sweep('PiZink', [tuple(p) for p in ecken(.5)], [(.08, 24.74), (.12, 24.80), (.12, 24.86), (-.44, 24.95)], closed=True, **N0)
    zier(g)
    tuer(g, Wand([E[0], E[1]]))
    if not lmlib.GROB:                                           # Laufgeländer der Dachpflege auf der Traufe
        for i in range(8):
            a, b = (np.array(q) for q in (ecken(R + .16)[i], ecken(R + .16)[(i + 1) % 8]))
            for t in (0, 1 / 3, 2 / 3):
                p = a + (b - a) * t
                g.tube('PiZink', [(p[0], YT + .28, p[1]), (p[0], YT + 1.16, p[1])], .018, 4, **N0)
            g.tube('PiZink', [(a[0], YT + 1.05, a[1]), (b[0], YT + 1.05, b[1])], .012, 4, **N0)


def dachdreieck(g, a0, a1, b0, b1, n):
    """trapezförmige Dachfläche des Zeltdachs, Sprossen in der Falllinie laufen gegen die Grate"""
    glas(g, [a0, a1, b1, b0], n)
    if lmlib.FLACH:
        return
    k = 2 if lmlib.GROB else 1
    u = (a1 - a0) / np.linalg.norm(a1 - a0)
    ma, mb = (a0 + a1) / 2, (b0 + b1) / 2
    ha, hb = np.linalg.norm(a1 - a0) / 2, np.linalg.norm(b1 - b0) / 2
    m = int(ha / .5)
    for j in range(-m, m + 1):
        x = j * .5
        if j % k or abs(x) > ha - .08:
            continue
        t = 1.0 if abs(x) <= hb else (ha - abs(x)) / (ha - hb)
        leiste(g, ma + u * x, ma + u * x + (mb - ma) * t, n, (.055 if j % 3 == 0 else .032) * k, .03)
    if not lmlib.GROB:
        q = max(2, int(round(np.linalg.norm(mb - ma) / .75)))
        for i in range(1, q):
            f = i / q
            leiste(g, a0 + (b0 - a0) * f, a1 + (b1 - a1) * f, n, .022, .012, False, 'PiZink')


def zier(g):
    """schmiedeeiserne Spitze: Stab, in zwei Ebenen je drei Voluten auf beiden Seiten"""
    y0 = 24.92
    g.lathe(WEISS, (0, ZC), [(.07, y0), (.05, y0 + .10), (.022, y0 + .16), (.022, y0 + 1.0), (.06, y0 + 1.05), (.022, y0 + 1.11), (.010, y0 + 1.5), (0, y0 + 1.52)], 6, **N0)
    if lmlib.FLACH:
        return
    for k in range(4):
        a = math.radians(45 + 90 * k)
        p = lambda r, y: (r * math.sin(a), y0 + y, ZC + r * math.cos(a))
        for (r, y, q, dreh, weit) in ((.25, .22, .15, 1, 1.0), (.17, .55, .11, -1, 1.0), (.12, .84, .085, 1, 1.0)):
            n = 5 if lmlib.GROB else 15
            T = np.linspace(0, 1, n)
            W = math.pi * (-.5 if dreh > 0 else .5) + dreh * T * 2 * math.pi * 1.35
            g.tube(WEISS, [p(r + q * (1 - .72 * t) * math.cos(v), y + q * (1 - .72 * t) * math.sin(v)) for t, v in zip(T, W)], .024 if lmlib.GROB else .013, 3 if lmlib.GROB else 4, **N0)
        if not lmlib.GROB:
            g.tube(WEISS, [p(.02, .06), p(.12, .05), p(.25, .07)], .013, 4, **N0)
            g.tube(WEISS, [p(.38, .28), p(.30, .44), p(.17, .44)], .013, 4, **N0)
            g.tube(WEISS, [p(.27, .60), p(.20, .74), p(.12, .755)], .012, 4, **N0)


def tuer(g, w):
    """zweiflüglige Tür im mittleren Feld mit Rahmen, Verdachung und Voluten, davor zwei Stufen"""
    c, y0, y1 = w.L / 2, 12.88, 15.82
    for q in (-1, 1):
        a, b = sorted((c + q * .80, c + q * 1.02))
        g.box(w, a, b, y0 - .1, 16.05, -.10, .20, WEISS, faces='flr', **N0)
        if not lmlib.GROB:
            g.sweep(WEISS, [(c + q * .92 - .08, 0), (c + q * .92 + .08, 0)], [(.06, 16.22), (.24, 16.24), (.26, 16.36), (.17, 16.50), (.12, 16.66), (.06, 16.74)], w=w, caps=True, **N0)
    g.sweep(WEISS, [(c - 1.04, 0), (c + 1.04, 0)], [(-.05, 15.80), (.12, 15.84), (.12, 15.98), (.22, 16.06), (.28, 16.10), (.28, 16.18), (0, 16.24)], w=w, caps=True, **N0)
    g.box(w, c - .82, c + .82, y0, 13.42, -.06, .02, WEISS, faces='f', **N0)
    P, N = w.map(np.array([c - .8, c + .8, c + .8, c - .8]), np.array([13.4, 13.4, y1, y1]), np.zeros(4) - .02, np.tile([0, 0, 1.0], (4, 1)))
    glas(g, P, N[0])
    if not lmlib.FLACH:
        for s, b in ((c, .05), (c - .77, .06), (c + .77, .06)) + (() if lmlib.GROB else ((c - .39, .018), (c + .39, .018))):
            g.box(w, s - b, s + b, 13.40, y1, -.05, .035, WEISS, faces='flr', **N0)
        for y, b in ((14.28, .06), (15.05, .018), (y1 - .04, .05)):
            g.box(w, c - .8, c + .8, y - b, y + b, -.05, .03, WEISS, faces='ftb', **N0)
    if not lmlib.GROB:
        for q in (-1, 1):                                        # achteckiges Relief der Türfüllung
            m = c + q * .40
            g.sweep(WEISS, [(m + .19 * math.cos(t) * 1.08, 13.14 + .19 * math.sin(t) * 1.08) for t in np.radians(np.arange(22.5, 382, 45))], [(.02, .02), (.01, .035), (-.01, .035), (-.02, .02)], w=w, plane='v', closed=True, **N0)
    for y, d, b in ((12.84, .62, 1.05), (12.76, 1.0, 1.35)):
        g.box(w, c - b, c + b, 12.5, y, 0, d, 'PiStein', faces='flrt', age=.6, ash=.3)
    g.kol([w.xz(c - 1.05, .62), w.xz(c + 1.05, .62), w.xz(c + 1.05, 0), w.xz(c - 1.05, 0)], 12.5, 12.84)


def sockel(g, w, a, b, y0, y1, d=.20, klappen=()):
    g.sweep(STEIN, [(a, 0), (b, 0)], [(d, y0), (d, y1 - .20), (d + .05, y1 - .17), (d + .05, y1 - .04), (d + .02, y1), (-.12, y1 + .01)], w=w, age=.55, ash=.3)
    if not lmlib.GROB:
        for s in klappen:
            g.box(w, s - .20, s + .20, y1 - .62, y1 - .28, d, d + .03, WEISS, faces='flrtb', **N0)


def giebelwand(g, x0, x1, vorn, hinten, first, traufe, y0, pf, dick_vorn, rund=None, vase=.72):
    """geputzte Wand quer zum Haus (Außenseite x1 nach Osten): Umriss über dem Dach, Pfeiler am First mit Schalenaufsatz, Blechabdeckung"""
    zf, yf = first
    ho = lambda z: yf + .27 - (z - zf) * (yf - traufe) / (vorn - zf) if z >= zf else yf + .27 + (z - zf) * .49
    zh, yh = hinten
    U = [(vorn, y0), (vorn, traufe + .10), (vorn - dick_vorn, traufe + .10), (vorn - dick_vorn, ho(vorn - dick_vorn)), (zf + .63, ho(zf + .63)), (zf + .63, yf + .30), (zf - .63, yf + .30), (zf - .63, ho(zf - .63)), (zh, yh + .22), (STREIF[0] if rund else FSTREIF[0], yh - .15), (STREIF[0] if rund else FSTREIF[0], y0)]
    for x, n in ((x1, 1), (x0, -1)):
        g.poly(PUTZ, [(x, y, z) for z, y in U], uv=[(n * z, y) for z, y in U], n=(n, 0, 0), age=.35, ash=0)
    # Stirnseiten vorn und oben
    for (z0, u0), (z1, u1) in zip(U[:-2], U[1:-1]):
        t = np.array([0, u1 - u0, z1 - z0])
        n = np.array([0, -t[2], t[1]]) / np.linalg.norm(t)
        g.poly('PiBlech' if n[1] > .3 else PUTZ, [(x0, u0, z0), (x1, u0, z0), (x1, u1, z1), (x0, u1, z1)], n=tuple(n), age=.35, ash=0)
    # Abdeckung als überstehendes Blech, auf dem Eckpfeiler und dem First kleine Gesimsplatten
    def platte_(z0, z1, y, h=.14, ue=.07, a=x0, b=x1):
        g.sweep('PiBlech', [(a, z1), (b, z1), (b, z0), (a, z0)], [(0, y - h), (ue, y - h + .04), (ue, y), (-.05, y + .02)], closed=True, **N0)
        g.poly('PiBlech', [(a, y + .02, z1), (b, y + .02, z1), (b, y + .02, z0), (a, y + .02, z0)], n=(0, 1, 0), **N0)
    platte_(vorn - dick_vorn, vorn, traufe + .26, a=pf)
    platte_(zf - .63, zf + .63, yf + .40)
    if not lmlib.FLACH:
        for a, b in ((vorn - dick_vorn, zf + .63), (zf - .63, zh)):
            A, B = np.array([0, ho(a) if a != zh else yh + .22, a]), np.array([0, ho(b) if b != zh else yh + .22, b])
            t = (B - A) / np.linalg.norm(B - A)
            n = np.array([0, abs(t[2]), -t[1] * np.sign(t[2])])
            for x, k in ((x1, 1), (x0, -1)):
                e = np.array([k * .06, 0, 0])
                X = np.array([x, 0, 0])
                g.poly(PUTZ, [tuple(q) for q in (A + X + e - n * .16, B + X + e - n * .16, B + X + e, A + X + e)], n=(k, 0, 0), age=.4, ash=0)
                g.poly(PUTZ, [tuple(q) for q in (A + X + e - n * .16, B + X + e - n * .16, B + X - n * .18, A + X - n * .18)], n=tuple(-n), age=.4, ash=0)
                e = e * 1.5
                g.poly('PiBlech', [tuple(q) for q in (A + X + e, B + X + e, B + X + e + n * .035, A + X + e + n * .035)], n=(k, 0, 0), **N0)
                g.poly('PiBlech', [tuple(q) for q in (A + X + e + n * .035, B + X + e + n * .035, B + X + n * .035, A + X + n * .035)], n=tuple(n), **N0)
    # Schale auf dem First (Lüfterhaube aus Zink)
    y = yf + .42
    f = vase / .72
    g.lathe('PiZinkGrau', ((x0 + x1) / 2, zf), [(r_, y + h_ * f) for r_, h_ in ((.13, 0), (.13, .10), (.30, .18), (.34, .24), (.10, .33), (.10, .44), (.50, .55), (.52, .61), (.18, .69), (0, .71))], 8 if lmlib.GROB else 16, **N0)
    if pf < x0:                                                  # Pfeiler an der Glasfront, breiter als die Wand
        q = Wand([(pf, vorn), (x0, vorn)])
        g.rect(q, 0, q.L, y0, traufe + .12, 0, PUTZ, age=.35, ash=0)
        q = Wand([(pf, vorn - dick_vorn), (pf, vorn)])
        g.rect(q, 0, q.L, y0, traufe + .12, 0, PUTZ, age=.35, ash=0)
        q = Wand([(x0, vorn - dick_vorn), (pf, vorn - dick_vorn)])
        g.rect(q, 0, q.L, y0, traufe + .12, 0, PUTZ, age=.35, ash=0)
    if rund:
        w = Wand([(x1, vorn), (x1, zh)])
        s = vorn - rund[0]
        g.scheibe(w, s, rund[1], [(.52, 0), (.52, .03), (.44, .05), (.42, .01)], 10 if lmlib.GROB else 20, PUTZ, age=.4, ash=0)
        g.scheibe(w, s, rund[1], [(.42, .012), (0, .014)], 10 if lmlib.GROB else 20, 'BlechDunkel', **N0)
        if not lmlib.GROB:
            g.scheibe(w, s, rund[1], [(.20, 0), (.20, .30), (.17, .30), (.17, .05), (0, .05)], 12, 'PiZinkGrau', **N0)


def fluegel(g, ys, yb):
    """rechte Hälfte: Vorbau und Flügel. ys = Sockeloberkante des Flügels, yb = Fußboden darin"""
    # Vorbau
    x2 = ecken(R)[2][0]
    v = Wand([(x2, ZV), (XP, ZV)])
    feldwand(g, v, 0, v.L, YS, YV - .10, 3, 5, [14.23, 15.03, 15.85, 16.66, 17.50, 18.05], enden=False)
    sockel(g, v, .1, v.L, 12.2, YS, klappen=(1.0, 3.1, 5.2))
    giebelwand(g, XG - .55, XG, ZV + .08, HINTEN, FIRST, YV - .05, 12.0, XP, .52, rund=(2.04, 19.85))
    n = np.array([0, ZV - FIRST[0], FIRST[1] - YV])
    dachfeld(g, [(x2 + .02, YV, ZV), (XG - .55, YV, ZV)], [(x2 + .02, FIRST[1], FIRST[0]), (XG - .55, FIRST[1], FIRST[0])], n, .44, 7)
    # Rückseite des Vorbaudachs läuft gegen die Schräge des Achtecks
    m = np.array([0, FIRST[0] - HINTEN[0], -(FIRST[1] - HINTEN[1])])
    m /= np.linalg.norm(m)
    hy = lambda z: HINTEN[1] + (z - HINTEN[0]) * (FIRST[1] - HINTEN[1]) / (FIRST[0] - HINTEN[0])
    D = [(XG - .55, HINTEN[0]), (0, HINTEN[0]), (0, ZC - R), (HK, ZC - R), (R, ZC - HK), (R, FIRST[0]), (XG - .55, FIRST[0])]
    glas(g, [(x, hy(z), z) for x, z in D], m)
    if not lmlib.FLACH:
        k = 2 if lmlib.GROB else 1
        for x in np.arange(.44, XG - .6, .44 * k):
            z = ZC - R if x < HK else ZC - R + (x - HK) if x < R else FIRST[0]
            leiste(g, (x, hy(HINTEN[0]), HINTEN[0]), (x, hy(z), z), m, .034 * k, .03)
    leiste(g, (R, FIRST[1], FIRST[0]), (XG - .55, FIRST[1], FIRST[0]), (0, 1, 0), .16, .07, mat='PiZink')
    g.sweep(WEISS, [(x2 + .1, ZV), (XP, ZV)], [(-.05, YV - .14), (.06, YV - .10), (.06, YV - .02), (.18, YV + .02), (.20, YV + .10), (.08, YV + .10), (.08, YV + .02)], **N0)
    streifen(g, 0, XG, HINTEN, STREIF, 12.0)
    # Flügel
    w = Wand([(XG, ZF), (XF, ZF)])
    feldwand(g, w, 0, w.L, ys, YF - .08, 15, 6, [q for q in (13.30, 13.95, 14.60, 15.30, 15.77, 16.35) if q > ys + .2])
    sockel(g, w, 0, w.L, 11.6, ys, .16, [w.L * (i + .5) / 15 for i in range(15)])
    # Tür im vierten Feld neben dem Vorbau, nur eine Blechtafel im Sockel und ein kräftigerer Rahmen
    s, b = w.L * 3.5 / 15, .62
    g.box(w, s - b, s + b, ys - .85, ys + .02, .10, .22, WEISS, faces='flrt', **N0)
    if not lmlib.FLACH:
        for a in (s - b, s + b - .08):
            g.box(w, a, a + .08, ys, 15.0, -.04, .05, WEISS, faces='flr', **N0)
        g.box(w, s - b, s + b, 14.92, 15.0, -.04, .05, WEISS, faces='ftb', **N0)
    n = np.array([0, ZF - FFIRST[0], FFIRST[1] - YF])
    dachfeld(g, [(XG, YF, ZF), (XF, YF, ZF)], [(XG, FFIRST[1], FFIRST[0]), (XF, FFIRST[1], FFIRST[0])], n, (XF - XG) / 75, 6)
    m = np.array([0, FFIRST[0] - FHINTEN[0], -(FFIRST[1] - FHINTEN[1])])
    dachfeld(g, [(XF, FHINTEN[1], FHINTEN[0]), (XG, FHINTEN[1], FHINTEN[0])], [(XF, FFIRST[1], FFIRST[0]), (XG, FFIRST[1], FFIRST[0])], m, (XF - XG) / 75, 5)
    leiste(g, (XG, FFIRST[1], FFIRST[0]), (XF, FFIRST[1], FFIRST[0]), (0, 1, 0), .16, .07, mat='PiZink')
    g.sweep(WEISS, [(XG, ZF), (XF, ZF)], [(-.05, YF - .12), (.06, YF - .08), (.06, YF - .02), (.16, YF + .02), (.18, YF + .09), (.07, YF + .09), (.07, YF + .02)], **N0)
    if not lmlib.GROB:                                           # Laufstange der Dachpflege
        for i in range(0, 16):
            x = min(XF - .05, XG + .05 + (XF - XG) / 15 * i)
            g.tube('PiZink', [(x, YF + .05, ZF + .12), (x, YF + .62, ZF + .12)], .015, 4, **N0)
        g.tube('PiZink', [(XG, YF + .60, ZF + .12), (XF, YF + .60, ZF + .12)], .011, 4, **N0)
    giebelwand(g, XF, XE, ZF + .14, FHINTEN, FFIRST, YF - .02, 11.6, XF, .50, vase=.60)
    streifen(g, XG, XE, FHINTEN, FSTREIF, 11.6)
    portal(g, ys)
    # Böden und Rückwände innen
    g.poly('PiPlatten', [(XG, yb, ZF), (XF, yb, ZF), (XF, yb, FHINTEN[0]), (XG, yb, FHINTEN[0])], n=(0, 1, 0), age=.5, ash=0)
    g.poly('PiPlatten', [(0, 12.78, ZV), (XG - .55, 12.78, ZV), (XG - .55, 12.78, HINTEN[0]), (0, 12.78, HINTEN[0])], n=(0, 1, 0), age=.5, ash=0)
    for x0, x1, (z, y1), y0 in ((0, XG - .55, HINTEN, 12.7), (XG, XF, FHINTEN, yb - .05)):
        r = Wand([(x0, z), (x1, z)])
        g.rect(r, 0, r.L, y0, y1, 0, INNEN, age=.5, ash=0)
    if not lmlib.FLACH:
        rng = np.random.default_rng(7)
        for i in range(9):
            busch(g, XG + 2.0 + i * 3.4 + rng.uniform(-.4, .4), 1.2 + rng.uniform(-.5, .5), yb, rng.uniform(1.3, 2.2), i)
        for x, z, h in ((9.4, 2.6, 2.6), (12.0, 1.0, 2.9), (12.2, 4.3, 1.8)):
            busch(g, x, z, 12.78, h, int(x))


def streifen(g, x0, x1, oben, unten, y0):
    """niedriger Wirtschaftsstreifen an der Bergseite mit flach geneigtem Blechdach"""
    (za, ya), (zb, yb) = oben, unten
    g.poly('PiBlech', [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], uv=[(x0, 0), (x1, 0), (x1, za - zb), (x0, za - zb)], n=(0, za - zb, ya - yb), **N0)
    w = Wand([(x1, zb), (x0, zb)])
    ops = []
    if not lmlib.FLACH:
        n = max(1, int((x1 - x0) / 4.2))
        ops = [fenster(g, w, w.L * (i + .5) / n, 1.0, yb - 1.55, yb - .55, 'rect', fasche=(STEIN, .12), cols=2, rows=2, holz=WEISS) for i in range(n)]
    lochwand(g, w, 0, w.L, y0, yb, ops, mat=PUTZ, age=.45, ash=0)
    g.sweep('PiZink', [w.xz(0), w.xz(w.L)], [(0, yb - .10), (.14, yb - .08), (.16, yb + .02), (0, yb + .03)], **N0)


def portal(g, ys):
    """Eingang in der Giebelwand des Flügels: verglaster Windfang, darüber geschweifter Giebel auf Voluten"""
    w = Wand([(XE, ZF + .14), (XE, FSTREIF[0])])
    c = ZF + .14 - .2
    y0 = ys - .85
    a, b, h = c - .85, c + .85, y0 + 2.75
    F = Wand([w.xz(a, 1.35), w.xz(b, 1.35)])
    feldwand(g, F, 0, F.L, y0 + .75, h, 2, 2, [y0 + 1.5], pf=.10)
    g.box(F, 0, F.L, y0, y0 + .75, -.05, .04, WEISS, faces='f', **N0)
    for P in ([w.xz(a, 0), w.xz(a, 1.35)], [w.xz(b, 1.35), w.xz(b, 0)]):
        q = Wand(P)
        feldwand(g, q, 0, q.L, y0 + .75, h, 1, 3, [y0 + 1.5], pf=.10)
        g.rect(q, 0, q.L, y0, y0 + .75, .03, WEISS, **N0)
    D = [w.xz(a - .08, 0), w.xz(a - .08, 1.45), w.xz(b + .08, 1.45), w.xz(b + .08, 0)]
    g.sweep('PiZink', D, [(0, h - .02), (.05, h + .02), (.05, h + .10), (0, h + .12)], **N0)
    g.poly('PiZink', [(x, h + .12, z) for x, z in D], n=(0, 1, 0), **N0)
    if lmlib.FLACH:
        return
    y = h + .30
    P = [(c - 1.15, y), (c - 1.12, y + .30), (c - .82, y + .42), (c - .62, y + .80), (c - .30, y + 1.02), (c, y + 1.08)]
    P += [(2 * c - s, q) for s, q in P[-2::-1]]
    S, Y = np.array(P).T
    V, _ = w.map(S, Y, S * 0 + .08, np.tile([0, 0, 1.0], (len(S), 1)))
    g.poly(STEIN, [tuple(v) for v in V], uv=P, n=(1, 0, 0), age=.4, ash=0)
    g.sweep(STEIN, P, [(.05, 0), (.05, .20), (-.02, .24), (-.06, .16), (-.06, .08)], w=w, plane='v', age=.5, ash=0)
    for q in (-1, 1):
        konsole_(g, w, c + q * .98, y - .85, y, .26, .30, STEIN)


def terrasse(g):
    """Vorplatz vor Mittelhalle und Vorbauten mit niedriger Stützmauer; Treppe vor der Tür und am westlichen Vorbau"""
    y1, k = 12.68, .28
    U = [(-14.4, 7.95), (-9.45, 7.95), (-3.65, 13.75), (3.65, 13.75), (9.45, 7.95), (14.4, 7.95)]
    A = U + [(14.4, 5.8), (-14.4, 5.8)]
    g.poly('PiPlatten', [(x, y1, z) for x, z in A], n=(0, 1, 0), age=.55, ash=0)
    lauf = ((-1.55, 1.05, 13.75, 4), (-14.0, -12.2, 7.95, 4))
    teile = [[U[0], (-14.0, 7.95)], [(-12.2, 7.95), U[1], U[2], (-1.55, 13.75)], [(1.05, 13.75), U[3], U[4], U[5]]]
    for P in teile:
        g.sweep(STEIN, P, [(0, 11.3), (0, 12.58), (.05, 12.60), (.05, 12.74), (-k, 12.75), (-k, 12.66)], age=.6, ash=.3)
    for a, b, z, n in lauf:
        w = Wand([(a, z), (b, z)])
        h = (y1 - 11.88) / n
        for i in range(1, n + 1):
            d = .36 * i
            if lmlib.FLACH and i > 1:
                break
            g.box(w, 0, w.L, 11.4, y1 - h * i, d - .36 if i > 1 else 0, d, 'PiPlatten', faces='ft', age=.6, ash=0)
        for q in (-.42, w.L):                                     # Wangen
            g.box(w, q, q + .42, 11.4, y1 + .07, -.1, .36 * n - .15, STEIN, faces='flrt', age=.6, ash=.3)
        g.col += [(a, y1, z), (a, 11.88, z + .36 * n), (b, 11.88, z + .36 * n), (a, y1, z), (b, 11.88, z + .36 * n), (b, y1, z)]
    P = [(x, y1, z) for x, z in A]
    for i in range(1, len(P) - 1):
        g.col += [P[0], P[i], P[i + 1]]


def wedel(g, o, a, L, heb, mat):
    """Palmwedel: gefalteter, überhängender Blattstreifen"""
    n = 3 if lmlib.GROB else 5
    T = np.linspace(0, 1, n + 1)
    c, s = math.sin(a), math.cos(a)
    M = [np.array([o[0] + c * L * t * (1 - .15 * t), o[1] + L * (heb * t - 1.05 * t * t), o[2] + s * L * t * (1 - .15 * t)]) for t in T]
    q = np.array([s, 0, -c])
    b = [.05 + .30 * math.sin(math.pi * min(1, t * .85 + .12)) for t in T]
    for k in (-1, 1):
        V = np.array([[m, m + q * k * u + np.array([0, -u * .45, 0])] for m, u in zip(M, b)])
        nn = np.cross(V[1:, 0] - V[:-1, 0], V[:-1, 1] - V[:-1, 0])
        nn = np.concatenate([nn, nn[-1:]])
        nn /= np.maximum(1e-9, np.linalg.norm(nn, axis=1, keepdims=True))
        nn = np.where(nn[:, 1:2] < 0, -nn, nn)
        g.grid(mat, V, np.stack([nn, nn], 1), V[..., [0, 2]], **N0)


def palme(g, x, z, y0, h, L, i):
    rng = np.random.default_rng(100 + i)
    g.lathe('PiStamm', (x, z), [(.17, y0), (.13, y0 + h * .4), (.12, y0 + h * .9), (.16, y0 + h)], 5 if lmlib.GROB else 7, **N0)
    n = 7 if lmlib.GROB else 13
    for k in range(n):
        wedel(g, (x, y0 + h, z), 2 * math.pi * k / n * 2.4 + rng.uniform(-.2, .2), L * rng.uniform(.8, 1.05), rng.uniform(.35, 1.15), 'PiBlatt' if k % 3 else 'PiBlattHell')


def busch(g, x, z, y0, h, i):
    """Kübelpflanze: Schopf überhängender Blätter auf kurzem Stamm"""
    rng = np.random.default_rng(400 + i)
    n = 5 if lmlib.GROB else 8
    for k in range(n):
        wedel(g, (x, y0 + h * .45, z), 2 * math.pi * k / n + rng.uniform(-.3, .3), h * rng.uniform(.45, .7), rng.uniform(.9, 1.7), 'PiBlatt' if k % 2 else 'PiBlattHell')
    g.lathe('PiZiegel', (x, z), [(.22, y0), (.28, y0 + .42), (.24, y0 + .42)], 6, age=.4, ash=0)


def bau():
    g = Geo()
    g.raum = MUSEUM
    # Flügel liegen verschieden hoch, deshalb nicht spiegeln, sondern links getrennt bauen
    for ys, yb, links in ((13.72, 13.25, False), (12.86, 12.45, True)):
        h = Geo()
        h.raum = MUSEUM
        fluegel(h, ys, yb)
        if links:
            t = Geo()
            t.raum = MUSEUM
            spiegeln(t, h)
            h = t
        dazu(g, h)
    halle(g)
    E = ecken(R)
    g.sweep(STEIN, [(-R, ZV), E[7], E[0], (-1.02, E[0][1])], SOCKEL, age=.55, ash=.3)
    g.sweep(STEIN, [(1.02, E[1][1]), E[1], E[2], (R, ZV)], SOCKEL, age=.55, ash=.3)
    g.poly('PiPlatten', [(x, 12.79, z) for x, z in E], n=(0, 1, 0), age=.5, ash=0)
    if not lmlib.FLACH:
        for i, (x, z, h, L) in enumerate(((0, 4.6, 5.2, 2.9), (-3.6, 6.6, 3.0, 2.3), (3.7, 6.4, 3.4, 2.4), (-3.9, 2.0, 3.9, 2.4), (3.6, 1.6, 3.2, 2.4), (0.2, .4, 4.4, 2.5))):
            palme(g, x, z, 12.79, h, L, i)
    terrasse(g)
    for q in (-1, 1):
        P = [(q * XG, STREIF[0]), (q * XG, ZV + .1), (0, ZV + .1), (0, STREIF[0])]
        g.kol(P if q < 0 else P[::-1], 11, 19)
        P = [(q * XE, FSTREIF[0]), (q * XE, ZF + .2), (q * XG, ZF + .2), (q * XG, FSTREIF[0])]
        g.kol(P if q < 0 else P[::-1], 11, 17)
    g.kol(E, 11, 21.3)
    return entdoppeln(g)


SOCKEL = [(.22, 12.2), (.22, YS - .20), (.28, YS - .17), (.28, YS - .04), (.25, YS), (-.12, YS + .01)]


def strahler():
    return [((x, 12.9, 6.6), 90) for x in (-40, -32, -24, 24, 32, 40)] + [((x, 13.0, 14.6), 120) for x in (-6, 6)]
