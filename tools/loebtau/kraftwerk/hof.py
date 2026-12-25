"""Außenanlagen des Heizkraftwerks: Lärmschutzwand am Kühlturm, Fernwärmeleitungen mit Betongerüst, Nebengebäude, Zäune, Tore, Mauer.

Linien aus OSM, Höhen aus Laserscan und Geländemodell, Aussehen nach Fotos von der Fabrikstraße, der Hirschfelder Straße und vom Hof (2010
bis 2015). Fassaden der Nebengebäude sind nur aus der Ferne belegt: Farbe, Tore und Fensterbänder stimmen, ihre genaue Lage nicht.
"""
import hofplan as h
import kwlib
from kwlib import *

MITTE = (-1400.0, 760.0)
INFO = dict(file='hof.glb', x=MITTE[0], y=0.0, z=MITTE[1], yaw=0, boden=8.0, ao_weite=5.0, zelle=60.0, teilhoehe=400.0, notes='Außenanlagen am Heizkraftwerk Nossener Brücke')
kwlib.ORT[:] = MITTE


def strecke(P):
    """Punkte (x, z, y) -> Länge und Funktion Weg -> (x, z, y)"""
    Q = np.array(P, float)
    l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q[:, :2], axis=0).T))])
    return float(l[-1]), lambda s: tuple(float(np.interp(s, l, Q[:, i])) for i in range(3)), l


def zaun(g, P, h=2.0, feld_=2.5, mat='KZaun', pfosten='KStahlW'):
    """Stabgitterzaun auf Pfosten. Das Gitter rechnet der Shader, deshalb genügt eine Fläche je Feld"""
    Q = [(*punkt(p[:2]), p[2]) for p in P]
    for a, b in zip(Q[:-1], Q[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(round(L / feld_)))
        for i in range(n + 1):
            x, z, y = (a[k] + (b[k] - a[k]) * i / n for k in range(3))
            if i or a is Q[0]:
                if not lmlib.GROB:
                    g.tube(pfosten, [(x, y - .2, z), (x, y + h + .05, z)], .035, 4, **N0)
        w = Wand([a[:2], b[:2]])
        s = np.array([0, w.L])
        g.between(w, s, np.array([a[2], b[2]]) + .04, np.array([a[2], b[2]]) + h, 0, mat, **N0)


def laermwand(g, P, h=5.0, feld_=4.05):
    """Kassetten aus gelochtem Blech zwischen Stahlstützen, darunter ein Sockel aus Beton"""
    L, f, _ = strecke([(*punkt(p[:2]), p[2]) for p in P])
    n = int(round(L / feld_))
    top = [f(L * i / n)[2] + h for i in range(n + 1)]
    for i in range(n):
        a, b = f(L * i / n), f(L * (i + 1) / n)
        o = max(top[i], top[i + 1])
        for w in (Wand([a[:2], b[:2]]), Wand([b[:2], a[:2]])):
            d = .06 if not lmlib.FLACH else .03
            g.rect(w, 0, w.L, o - h + .45, o, d, 'KLaerm', uvo=(0, -o), **N0)
            g.rect(w, 0, w.L, min(a[2], b[2]) - .5, o - h + .45, d + .03, 'KBeton', **N0)
        if not lmlib.FLACH:
            t = np.array([b[0] - a[0], b[1] - a[1]]) / math.hypot(b[0] - a[0], b[1] - a[1])
            q = np.array([-t[1], t[0]]) * .08
            g.poly('KLaermT', [(a[0] + q[0], o, a[1] + q[1]), (b[0] + q[0], o, b[1] + q[1]), (b[0] - q[0], o, b[1] - q[1]), (a[0] - q[0], o, a[1] - q[1])], n=(0, 1, 0), **N0)
    for i in range(n + 1):
        a, b = f(max(0, L * i / n - .3)), f(min(L, L * i / n + .3))
        m = f(L * i / n)
        kasten(g, (m[0] + MITTE[0], m[1] + MITTE[1]), (b[0] - a[0], b[1] - a[1]), .16, .26, m[2] - .5, m[2] + h + .06, 'KStahlP')


def betongeruest(g, A, B, y0, felder, breite=4.0, oben=14.4):
    """Gerüst der früheren Kohleentladung: Querscheiben aus Beton, darüber Längsbalken und eine Platte"""
    a, b = np.array(A, float), np.array(B, float)
    L = float(np.hypot(*(b - a)))
    t = (b - a) / L
    q = np.array([-t[1], t[0]])
    P = lambda s, d: a + t * s + q * d
    ub = 12.9                                                         # Unterkante der Balken
    for i in range(felder + 1):
        s = L * i / felder
        m = tuple(P(s, 0))
        kasten(g, m, q, breite, .70, y0 - .8, oben, 'KBetonG', deckel=False)
        if not lmlib.FLACH:
            g.kol([punkt(tuple(P(s + e, d))) for e, d in ((-.35, -breite / 2), (.35, -breite / 2), (.35, breite / 2), (-.35, breite / 2))], y0 - .8, oben)
        if not lmlib.GROB:                                            # Konsolen unter dem Balken
            for d in (-breite / 2 + .3, breite / 2 - .3):
                kasten(g, tuple(P(s, d)), t, 1.5, .5, ub - .35, ub, 'KBetonG', deckel=False)
    for d in (-breite / 2 + .25, breite / 2 - .25):
        kasten(g, tuple(P(L / 2, d)), t, L, .42, ub, oben - .02, 'KBetonG', deckel=False)
        E = [punkt(tuple(P(s, d + e))) for s, e in ((0, -.21), (L, -.21), (L, .21), (0, .21))]
        if not lmlib.FLACH:
            g.poly('KBetonG', [(x, ub, z) for x, z in E], n=(0, -1, 0), **N0)
    E = [punkt(tuple(P(s, d))) for s, d in ((-.35, -breite / 2 - .1), (L + .35, -breite / 2 - .1), (L + .35, breite / 2 + .1), (-.35, breite / 2 + .1))]
    g.poly('KBetonG', [(x, oben, z) for x, z in E], n=(0, 1, 0), **N0)
    if not lmlib.GROB:
        g.poly('KBetonG', [(x, oben - .20, z) for x, z in E], n=(0, -1, 0), **N0)
        for i in range(4):
            w = Wand([E[i], E[(i + 1) % 4]])
            w = w if (np.array(w.xz(0, 1)) - np.mean(E, 0)) @ (np.array(w.xz(0, 1)) - np.array(w.xz(0, 0))) > 0 else Wand([E[(i + 1) % 4], E[i]])
            g.rect(w, 0, w.L, oben - .20, oben, 0, 'KBetonG', **N0)


def leitung(g, P, r=.45, abstand=1.25, bock=9.0, mat='KIsolier', bockmat='KBetonG', fuss=6.6):
    """zwei offene Fernwärmerohre auf Böcken, Bögen mit Halbmesser 1,5 m"""
    Q = [np.array([*punkt(p[:2]), p[2]]) for p in P]
    def rund(L_):
        o = [L_[0]]
        for u, v, w in zip(L_[:-2], L_[1:-1], L_[2:]):
            a, b = v - u, w - v
            la, lb = np.linalg.norm(a), np.linalg.norm(b)
            e = min(1.5, la * .45, lb * .45)
            p0, p2 = v - a / la * e, v + b / lb * e
            o += [p0 * (1 - k) ** 2 + v * 2 * k * (1 - k) + p2 * k * k for k in (0, .33, .67, 1.0)]
        return o + [L_[-1]]
    for d in (-abstand / 2, abstand / 2):
        V = []
        for i, p in enumerate(Q):                                     # Parallele im Grundriss
            t0 = Q[i] - Q[i - 1] if i else Q[1] - Q[0]
            t1 = Q[i + 1] - Q[i] if i + 1 < len(Q) else t0
            n0, n1 = (np.array([-t[1], t[0]]) / max(1e-6, math.hypot(t[0], t[1])) for t in (t0, t1))
            m = (n0 + n1) / max(.4, 1 + n0 @ n1)
            V.append(np.array([p[0] + m[0] * d, p[1] + m[1] * d, p[2]]))
        R = rund(V) if not lmlib.FLACH else V
        g.tube(mat, [(p[0], p[2], p[1]) for p in R], r, 6 if lmlib.GROB else 12, **N0)
    L, f, _ = strecke(Q)
    n = int(round(L / bock))
    for i in range(n + 1):
        s = L * (i + .5) / (n + 1)
        m, v = f(s), f(min(L, s + .2))
        t = np.array([v[0] - m[0], v[1] - m[1]])
        if not np.any(t):
            continue
        t /= np.hypot(*t)
        ort_ = (m[0] + kwlib.ORT[0], m[1] + kwlib.ORT[1])
        if not lmlib.FLACH:
            kasten(g, ort_, (-t[1], t[0]), 2.6, .45, m[2] - r - .45, m[2] - r, bockmat)
        g.lathe(bockmat, (m[0], m[1]), [(.34 if bockmat == 'KBetonG' else .16, fuss), (.34 if bockmat == 'KBetonG' else .16, m[2] - r - .4)], 6 if lmlib.GROB else 12, **N0)


def oeffnungen(g, w, L, mat_tor='KTorW'):
    """Einsätze zu den Ausschnitten einer Wand: (Art, von, bis, unten, oben)"""
    for art, s0, s1, u, v in L:
        if art == 'tor':
            tor(g, w, s0, s1, u, v, mat_tor)
            if not lmlib.GROB and s1 - s0 > 3:                        # zwei Reihen Lichtausschnitte in Augenhöhe
                n = max(2, int((s1 - s0) / 1.1))
                for k in range(2):
                    for i in range(n):
                        b = (s1 - s0) / n
                        g.rect(w, s0 + b * i + .10, s0 + b * (i + 1) - .10, u + 1.05 + .62 * k, u + 1.05 + .62 * k + .40, -.215, 'KGlasD', **N0)
        elif art == 'band':
            fenster(g, w, s0, s1, u, v, raum=0, rahmen='KStahlD', fluegel=max(2, int(round((s1 - s0) / 1.15))), kopf=0)
        elif art == 'klein':
            fenster(g, w, s0, s1, u, v, raum=0, rahmen='KStahlD', fluegel=1, kopf=0, t=.10)
        elif art == 'zu':                                             # mit gelben Steinen zugemauertes Fenster
            laibung(g, w, s0, s1, u, v, .05, 'KPutzH')
            g.rect(w, s0, s1, u, v, -.05 if not lmlib.FLACH else .02, 'KZiegelG', **N0)


def halle_(g, R, y0, yo, mat, offen=(), attika_=.35, dach='KDach', kuppeln=()):
    """Flachdachhalle. R beginnt mit der Schauseite, von außen gesehen von links nach rechts; offen: (Seite, Art, von, bis, unten, oben)"""
    E = [punkt(p) for p in R]
    n = len(E)
    for i in range(n):
        w = Wand([E[i], E[(i + 1) % n]])
        L = [o[1:] for o in offen if o[0] == i]
        feld(g, w, 0, w.L, y0, yo, mat, ops=[loch(*o[1:], tief=False) for o in L])
        oeffnungen(g, w, L)
        if not lmlib.GROB and w.L > 9:                                # Fallrohre
            for s in (.35, w.L - .35):
                x, z = w.xz(s, .08)
                stab(g, (x, y0, z), (x, yo - .3, z), .05, 'KStahl', 6)
    attika(g, np.array(E), yo, yo - attika_)
    g.dach(dach, [(x, yo - attika_ if not lmlib.FLACH else yo - .02, z) for x, z in E], **N0)
    a = np.array(R[1], float) - np.array(R[0], float)
    for f, q in kuppeln:                                              # Lichtkuppeln, Anteil der Länge und Tiefe
        m = np.array(R[0]) + a * f + (np.array(R[-1]) - np.array(R[0])) * q
        kasten(g, tuple(m), a, 2.3, 1.5, yo - attika_, yo + .35, 'KWeiss')
    if not lmlib.GROB:
        g.kol(E, y0, yo)


def giebelhalle(g, R, y0, yt, yf, mat, giebel, dach, offen=(), ueber=.35, luken=()):
    """Halle mit flachem Satteldach, First gleichlaufend zur Schauseite R[0] nach R[1]"""
    E = [np.array(punkt(p)) for p in R]
    for i in range(4):
        w = Wand([tuple(E[i]), tuple(E[(i + 1) % 4])])
        m = mat if i % 2 == 0 else giebel
        L = [o[1:] for o in offen if o[0] == i]
        feld(g, w, 0, w.L, y0, yt, m, ops=[loch(*o[1:], tief=False) for o in L if o[4] <= yt])
        oeffnungen(g, w, [o for o in L if o[4] <= yt])
        if i % 2:
            g.between(w, np.array([0, w.L / 2, w.L]), np.full(3, yt), np.array([yt, yf, yt]), 0, m, **N0)
            for o in L:                                               # Öffnungen im Giebeldreieck liegen auf der Wand
                if o[4] > yt:
                    g.rect(w, o[1], o[2], o[3], o[4], .02, 'KZiegelG' if o[0] == 'zu' else 'KGlasD', **N0)
        elif not lmlib.GROB:
            for s in (.4, w.L / 3, w.L * 2 / 3, w.L - .4):
                x, z = w.xz(s, .10)
                stab(g, (x, y0, z), (x, yt - .1, z), .055, 'KStahl', 6)
    l, q = E[1] - E[0], E[3] - E[0]
    ll, lq = np.hypot(*l), np.hypot(*q)
    l, q = l / ll, q / lq
    fall = (yf - yt) / (lq / 2)
    A, B = E[0] - l * ueber, E[1] + l * ueber
    fa, fb = A + q * lq / 2, B + q * lq / 2
    for r in (-1, 1):
        u, v = fa + q * r * (lq / 2 + ueber), fb + q * r * (lq / 2 + ueber)
        yu = yt - fall * ueber
        g.dach(dach, [(u[0], yu + .10, u[1]), (v[0], yu + .10, v[1]), (fb[0], yf + .10, fb[1]), (fa[0], yf + .10, fa[1])], **N0)
        if lmlib.FLACH:
            continue
        w = Wand([tuple(u), tuple(v)] if r < 0 else [tuple(v), tuple(u)])
        g.rect(w, 0, w.L, yu - .12, yu + .10, 0, 'KBlechG', **N0)     # Traufbrett und Untersicht
        e, f = fa + q * r * lq / 2, fb + q * r * lq / 2
        g.poly('KBlechG', [(u[0], yu - .12, u[1]), (v[0], yu - .12, v[1]), (f[0], yt - .12, f[1]), (e[0], yt - .12, e[1])], n=(0, -1, 0), **N0)
        for p0, p1, s in ((u, fa, -1), (v, fb, 1)):                   # Ortgang
            o = Wand([tuple(p0), tuple(p1)] if r * s > 0 else [tuple(p1), tuple(p0)])
            h = np.array([yu, yf] if r * s > 0 else [yf, yu])
            g.between(o, np.array([0, o.L]), h - .14, h + .10, 0, 'KBlechG', **N0)
    for f, d, r in luken:                                             # Lichtfelder im Dach
        m = fa + l * (f * (ll + 2 * ueber)) + q * r * d * lq / 2
        k = yf - fall * d * lq / 2
        E4 = [m + l * a + q * r * b for a, b in ((-1.3, -.8), (1.3, -.8), (1.3, .8), (-1.3, .8))]
        g.dach('KWeiss', [(p[0], k - fall * b + .16, p[1]) for p, b in zip(E4, (-.8, -.8, .8, .8))], **N0)
    if not lmlib.GROB:
        g.kol([tuple(p) for p in E], y0, yt)


def schiebetor(g, a, b, y, h=1.95):
    """weißes Schiebetor: Laufholm, senkrechte Stäbe, Pfosten in den Drittelpunkten; am Anfang der breite Führungsbock"""
    a, b = np.array(a, float), np.array(b, float)
    L = float(np.hypot(*(b - a)))
    t = (b - a) / L
    m = tuple((a + b) / 2)
    kasten(g, m, t, L, .10, y + .10, y + .28, 'KWeiss')
    kasten(g, m, t, L, .07, y + h - .08, y + h, 'KWeiss')
    for i in range(4):
        kasten(g, tuple(a + t * (L * i / 3)), t, .09, .09, y + .28, y + h - .08, 'KWeiss', deckel=False)
    if lmlib.GROB:
        w = Wand([punkt(tuple(a)), punkt(tuple(b))])
        g.rect(w, 0, w.L, y + .28, y + h - .08, 0, 'KZaunW', **N0)
    else:
        n = int(L / .13)
        for i in range(1, n):
            kasten(g, tuple(a + t * (L * i / n)), t, .028, .028, y + .28, y + h - .08, 'KWeiss', deckel=False)
    for e in (-.35, .35):
        kasten(g, tuple(a + t * .1 + np.array([-t[1], t[0]]) * e), t, .16, .12, y - .2, y + h + .35, 'KWeiss')
    if not lmlib.GROB:
        g.kol([punkt(tuple(a + np.array([-t[1], t[0]]) * .08)), punkt(tuple(b + np.array([-t[1], t[0]]) * .08)), punkt(tuple(b - np.array([-t[1], t[0]]) * .08)), punkt(tuple(a - np.array([-t[1], t[0]]) * .08))], y, y + h)


def drehkreuz(g, m, t, y):
    """Fußgängerschleuse neben dem Tor: weißes Flachdach auf Stützen, Rückwand, Drehkreuz mit Sperrbügeln"""
    t = np.array(t, float) / np.hypot(*t)
    q = np.array([-t[1], t[0]])
    m = np.array(m, float)
    kasten(g, tuple(m), t, 3.4, 2.3, y + 2.45, y + 2.78, 'KWeiss')
    if not lmlib.FLACH:
        E = [punkt(tuple(m + t * a + q * b)) for a, b in ((-1.7, -1.15), (1.7, -1.15), (1.7, 1.15), (-1.7, 1.15))]
        g.poly('KWeiss', [(x, y + 2.45, z) for x, z in E], n=(0, -1, 0), **N0)
    for a in (-1.45, 1.45):
        for b in (-.9, .9):
            kasten(g, tuple(m + t * a + q * b), t, .10, .10, y - .1, y + 2.45, 'KWeiss', deckel=False)
    kasten(g, tuple(m + t * .95), t, .9, 1.7, y - .1, y + 2.45, 'KWeiss', deckel=False)
    if lmlib.GROB:
        return
    x, z = punkt(tuple(m - t * .45))
    stab(g, (x, y, z), (x, y + 2.4, z), .05, 'KStahl', 8)
    for k in range(3):
        w = 2 * math.pi * k / 3 + .4
        for h in np.arange(.25, 2.2, .17):
            stab(g, (x, y + h, z), (x + .72 * math.cos(w), y + h, z + .72 * math.sin(w)), .019, 'KStahl', 5)


def schranke(g, m, t, y, L=4.0):
    """Schranke mit rot-weißem Baum"""
    t = np.array(t, float) / np.hypot(*t)
    m = np.array(m, float)
    kasten(g, tuple(m), t, .36, .30, y - .1, y + 1.02, 'KWeiss')
    if lmlib.GROB:
        return
    n = int(L / .5)
    for i in range(n):
        kasten(g, tuple(m + t * (.25 + L * (i + .5) / n)), t, L / n, .06, y + .82, y + .92, 'KRot' if i % 2 else 'KWeiss', deckel=True)


def mauer(g, P, h=2.6, feld_=3.0):
    """Betonmauer an der Fabrikstraße aus Tafeln zwischen Pfosten, der Efeu davor kommt aus dem Pflanzenbestand des Spiels"""
    L, f, _ = strecke([(*punkt(p[:2]), p[2]) for p in P])
    n = int(round(L / feld_))
    for i in range(n):
        a, b = f(L * i / n), f(L * (i + 1) / n)
        y = max(a[2], b[2])
        t = np.array([b[0] - a[0], b[1] - a[1]])
        m = ((a[0] + b[0]) / 2 + MITTE[0], (a[1] + b[1]) / 2 + MITTE[1])
        kasten(g, m, t, float(np.hypot(*t)), .14, y - .8, y + h, 'KBeton')
        if not lmlib.GROB:
            kasten(g, (a[0] + MITTE[0], a[1] + MITTE[1]), t, .22, .22, y - .8, y + h + .06, 'KBeton')
        if not lmlib.GROB:
            q = np.array([-t[1], t[0]]) / np.hypot(*t) * .07
            g.kol([(a[0] + q[0], a[1] + q[1]), (b[0] + q[0], b[1] + q[1]), (b[0] - q[0], b[1] - q[1]), (a[0] - q[0], a[1] - q[1])], y - .8, y + h)


def bau():
    kwlib.ORT[:] = MITTE                             # gewerbe.py nutzt Bausteine dieser Datei mit eigener Mitte
    g = Geo()
    laermwand(g, h.LAERMWAND)
    betongeruest(g, *h.GERUEST)
    for l in h.LEITUNGEN:
        leitung(g, l)
    for z in h.ZAEUNE:
        zaun(g, z)
    mauer(g, h.MAUER)
    for b in h.HALLEN:
        halle_(g, **b)
    for b in h.GIEBELHALLEN:
        giebelhalle(g, **b)
    for a, b, s0, s1, y1, y0, t in h.VORDAECHER:
        w = wand(a, b)
        E = [(*w.xz(s, d), y) for s, d, y in ((s0, 0, y1), (s1, 0, y1), (s1, t, y0), (s0, t, y0))]
        g.dach('KCreme', [(x, y, z) for x, z, y in E], **N0)
        g.poly('KCreme', [(x, y - .06, z) for x, z, y in E], n=(0, -1, 0), **N0)
        for s in (s0 + .1, s1 - .1):
            (x0, z0), (x1, z1) = w.xz(s, .02), w.xz(s, t - .1)
            stab(g, (x1, y0, z1), (x1, 7.0, z1), .05, 'KStahl', 6)
    for b in h.TORE:
        schiebetor(g, *b)
    for b in h.DREHKREUZE:
        drehkreuz(g, *b)
    for b in h.SCHRANKEN:
        schranke(g, *b)
    return g
