"""Sächsische Staatskanzlei, Dach des Mittelbaus und Kuppelturm mit Laterne, Zwiebelhaube und vergoldeter Krone."""
from kanzleilib import *

INFO = info("kanzlei_turm.glb", "Sächsische Staatskanzlei, Kuppelturm mit vergoldeter Krone und Dach des Mittelbaus. Höhen aus der Mittelbaukamera, auf die Tiefe des Turms umgerechnet, Spitze gegen LoD2 geprüft (66,9 zu 66,5 m).")
CV = 6.63                                                   # Turmmitte quer zur Elbfront
WAND, HAUT = 'KupferBraun', 'KupferGrau'                   # Blechwände braunschwarz, Dachflächen graugrün angelaufen
HT, RE = 6.55, 1.75                                         # halbe Breite des Fenstergeschosses, Eckradius


def eckring(h, r, n=6):
    """Quadrat mit gerundeten Ecken, Mitte im Turm; Laufrichtung West, Süd, Ost, Nord"""
    n = 2 if lmlib.GROB else n
    P = []
    for sx, sz, a0 in ((-1, 1, 180), (1, 1, 90), (1, -1, 0), (-1, -1, -90)):
        for i in range(n + 1):
            a = math.radians(a0 - 90 * i / n)
            P.append((sx * (h - r) + r * math.cos(a), CV + sz * (h - r) + r * math.sin(a)))
    return P


def turmzug(g, h, r, pr, mat=WAND, alt=.55, offen=False, **k):
    """umlaufendes Profil um den Turmgrundriss (Halbmaß h, Eckradius r); offen = nur die vier Ecken, die Fensterfelder bleiben frei"""
    P = eckring(h, r)
    if not offen:
        g.sweep(mat, P, pr, closed=True, age=alt, ash=0, **k)
        return
    m, f = len(P) // 4, 3.70
    for i in range(4):
        a = [(-h, CV + f), (f, CV + h), (h, CV - f), (-f, CV - h)][i]
        e = [(-f, CV + h), (h, CV + f), (f, CV - h), (-h, CV - f)][i]
        g.sweep(mat, [a] + P[i * m:(i + 1) * m] + [e], pr, caps=False, age=alt, ash=0, **k)


def mantel(g, mat, A, ya, B, yb, n=1, alt=.6, bauch=0.0):
    """Mantelfläche zwischen zwei gleich langen Ringen, auf Wunsch leicht eingezogen"""
    A, B = np.array(A), np.array(B)
    A, B = np.vstack([A, A[:1]]), np.vstack([B, B[:1]])
    t = np.linspace(0, 1, n + 1)[None, :, None]
    XZ = A[:, None] * (1 - t) + B[:, None] * t
    c = np.array([0, CV])
    XZ = c + (XZ - c) * (1 - bauch * np.sin(t * math.pi))
    Y = np.broadcast_to(ya + (yb - ya) * t[..., 0], XZ.shape[:2])
    V = np.stack([XZ[..., 0], Y, XZ[..., 1]], -1)
    # Normalen je Feld in Umfangsrichtung getrennt, damit die Grate scharf bleiben
    for i in range(len(A) - 1):
        a, b, d = V[i, 0], V[i + 1, 0], V[i, -1]
        if np.linalg.norm(b - a) < 1e-6 and np.linalg.norm(V[i + 1, -1] - d) < 1e-6:
            continue
        nn = np.cross(V[i, -1] - V[i + 1, 0], V[i + 1, -1] - V[i, 0])
        nn /= np.linalg.norm(nn)
        if nn[1] < 0:
            nn = -nn
        W = V[i:i + 2]
        l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(V[i], axis=0), axis=1))])
        u = [np.dot(W[k, j] - a, (b - a) / max(1e-6, np.linalg.norm(b - a))) for k in (0, 1) for j in range(n + 1)]
        g.grid(mat, W, np.broadcast_to(nn, W.shape), np.stack([np.array(u).reshape(2, n + 1), np.broadcast_to(l, (2, n + 1))], -1), age=alt, ash=0)


def turmwand(i, d=0.0):
    """Seite des Turms: 0 Süd, 1 Ost, 2 Nord, 3 West; Mitte bei s = 10"""
    h = HT + d
    return [Wand([(-10, CV + h), (10, CV + h)]), Wand([(h, CV + 10), (h, CV - 10)]), Wand([(10, CV - h), (-10, CV - h)]), Wand([(-h, CV - 10), (-h, CV + 10)])][i]


DY0, DY1, DH = 47.25, 52.15, 2.36                           # Turmdach: Fuß, Ansatz der Laterne und deren halbe Breite


def einzug(y):
    """Abstand der Dachfläche von der Turmflucht in Höhe y"""
    t = np.clip((y - DY0) / (DY1 - DY0), 0, 1)
    return (HT - DH) * t


def turm(g):
    # Schaft: glatter Fuß, Leiste, ausschwingender Mantel, Band
    turmzug(g, 7.05, 1.5, [(0, 33.0), (0, 38.55), (.10, 38.62), (.14, 38.75), (.06, 38.86), (.0, 38.92)], alt=.6)
    turmzug(g, 6.5, RE, [(.62, 38.9), (.60, 40.2), (.52, 41.3), (.36, 42.3), (.14, 43.1), (.04, 43.42)], alt=.55)
    turmzug(g, 6.5, RE, [(.04, 43.40), (.16, 43.46), (.22, 43.58), (.22, 43.90), (.14, 44.06), (.02, 44.14)], alt=.65)
    turmzug(g, HT - .06, RE, [(0, 44.1), (0, 46.72)], alt=.5, offen=True)
    turmzug(g, HT - .06, RE, [(0, 46.70), (.05, 46.74), (.08, 46.86), (.24, 46.96), (.30, 47.06), (.32, 47.22), (.20, 47.32), (-.2, 47.40)], alt=.7, offen=True)
    rippen(g)
    for i in range(4):
        fenstergiebel(g, i)
    # Dach zwischen den Giebeln
    n = 6
    A = eckring(HT - .06, RE, n)
    B = []
    m = len(A) // 4
    for k, (sx, sz) in enumerate(((-1, 1), (1, 1), (1, -1), (-1, -1))):
        B += [(sx * DH, CV + sz * DH)] * m
    mantel(g, HAUT, A, DY0 + .08, B, DY1, 1 if lmlib.GROB else 4, alt=.55, bauch=.035)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for i in range(4):                                       # Stehfalze
        w = turmwand(i)
        for x in np.arange(-4.65, 4.66, .62):
            y1 = DY0 + (HT - max(DH, abs(x))) / (HT - DH) * (DY1 - DY0) if abs(x) > DH else DY1
            y0 = DY0 + .1
            if y1 - y0 < .4:
                continue
            P = []
            for y in np.linspace(y0, y1, 4):
                f = .035 * math.sin(math.pi * (y - DY0) / (DY1 - DY0))
                e = -(einzug(y) + f * (HT - einzug(y)))
                P.append((w.xz(10 + x * (1 - f), e)[0], y + .03, w.xz(10 + x * (1 - f), e)[1]))
            g.tube(HAUT, P, .022, 3, age=.7, ash=0)
    g.grp = vor


@nah
def rippen(g):
    """senkrechte Blechfalze am ausschwingenden Mantel und am Schaft"""
    for i in range(4):
        w = turmwand(i, -.05)
        for x in np.arange(-4.75, 4.76, .59):
            P = [(38.95, .62), (40.2, .60), (41.3, .52), (42.3, .36), (43.1, .14), (43.4, .04)]
            g.tube(WAND, [(w.xz(10 + x, d + .01)[0], y, w.xz(10 + x, d + .01)[1]) for y, d in P], .018, 3, age=.7, ash=0)
            P = [(35.6, .55), (38.55, .55)]
            g.tube(WAND, [(w.xz(10 + x, d + .01)[0], y, w.xz(10 + x, d + .01)[1]) for y, d in P], .018, 3, age=.7, ash=0)


def fenstergiebel(g, i):
    """vorstehendes Feld mit dreiteiligem Bogenfenster und geschweiftem Blechgiebel, der als Tonne ins Dach läuft"""
    w = turmwand(i)
    m, d = 10.0, .26
    K = dict(age=.5, ash=0)
    o = Op(m, 5.64, 44.42, 45.75, 'seg', 2.62, n=20)
    r0, g.raum = g.raum, 1
    thermenfenster(g, w, m, 5.64, 44.42, 45.75, 2.62, (1.26, 1.72), d=d, dep=.30, alt=.5, sp=(4, 6), mat=WAND, frame=[(.16, 0), (.16, .05), (.0, .04)])
    g.raum = r0
    P = schwung([(m - 4.05, 47.42), (m - 3.55, 47.50), (m - 2.9, 47.95), (m - 2.0, 48.78), (m - 1.0, 49.28), (m, 49.44), (m + 1.0, 49.28), (m + 2.0, 48.78), (m + 2.9, 47.95), (m + 3.55, 47.50), (m + 4.05, 47.42)], 5)
    Q = [p for p in P if m - 3.82 <= p[0] <= m + 3.82]
    Q = [(m - 3.82, 47.42)] + Q + [(m + 3.82, 47.42)]
    stirnwand(g, w, Q, 44.1, o, d=d, tief=.6, alt=.5, mat=WAND, ash=0, hinten=False)
    # Pfeiler beiderseits mit gewulstetem Kämpfer, äußere Keilform des Bogens
    for k in (-1, 1):
        x = m + k * 3.38
        block(g, w, x - .44, x + .44, 44.1, 46.55, d, d + .08, .5, WAND)
        for y in (46.10, 46.24, 46.38):
            block(g, w, x - .47, x + .47, y, y + .09, d, d + .13, .65, WAND, faces='flrtb')
        for ya, yb in ((44.1, 44.62),):
            block(g, w, x - .50, x + .50, ya, yb, d, d + .13, .6, WAND)
    if not lmlib.FLACH:
        R_ = [(m + (a - m) * 1.17, 45.75 + (b - 45.75) * 1.23) for a, b in o.contour(1e9) if b > 45.7]
        g.sweep(WAND, R_, [(.05, 0), (.05, .06), (-.05, .06), (-.05, 0)], w=w, plane='v', base=d, age=.65, ash=0)
    block(g, w, m - 3.9, m + 3.9, 43.96, 44.16, 0, d + .16, .7, WAND, faces='flrtb')
    schlussstein(g, w, m, 48.42, 49.56, .74, .50, d=.34, alt=.6, mat=WAND, d0=d)
    schlussstein(g, w, m, 48.60, 49.40, .40, .24, d=.42, alt=.35, mat=WAND, d0=d)
    pr = [(.46, -.3), (.46, .58), (.36, .60), (.30, .46), (.16, .36), (.12, .14), (0, .10), (0, 0)]
    g.sweep(WAND, P, pr, w=w, plane='v', base=d, caps=True, age=.6, ash=0)
    if not lmlib.GROB:
        g.sweep(WAND, P, [(.50, .50), (.56, .55), (.50, .60), (.44, .55)], w=w, plane='v', base=d, closed=False, age=.75, ash=0)
    # Tonnendach
    x, y = np.array(P).T
    y = y + .47
    SS = np.stack([x, x, x], 1)
    e = np.maximum(einzug(y) + .035 * HT, .0) + .12
    DD = np.stack([np.full(len(x), d + .5), -e * .45, -e], 1)
    YY = np.stack([y, y, y], 1)
    N = np.zeros(SS.shape + (3,))
    N[..., 0], N[..., 1] = -np.gradient(y, x + np.arange(len(x)) * 1e-7)[:, None], 1
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    V, N = w.map(SS, YY, DD, N)
    g.grid(HAUT, V, N, np.stack([SS, DD], -1), age=.55, ash=0)
    if not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        for j in range(2, len(P) - 2, 3):
            q = [w.xz(P[j][0], .7), w.xz(P[j][0], -e[j])]
            g.tube(HAUT, [(a, y[j] + .02, b) for a, b in q], .02, 3, age=.7, ash=0)
        g.grp = vor


# ---------------------------------------------------------------- Laterne
def laterne_(g):
    q = lambda h: [(-h, CV - h), (-h, CV + h), (h, CV + h), (h, CV - h)]
    def z(h, pr, mat=WAND, alt=.55, **k):
        g.sweep(mat, q(h), pr, closed=True, smooth=False, age=alt, ash=0, **k)
    z(2.30, [(.12, 51.9), (.12, 52.10), (.20, 52.16), (.20, 52.44), (.12, 52.50), (.16, 52.62), (.10, 52.76), (0, 52.84)], alt=.65)
    z(2.28, [(0, 52.8), (0, 55.0)], alt=.5)
    for i in range(4):
        w = [Wand([(-2.28, CV + 2.28), (2.28, CV + 2.28)]), Wand([(2.28, CV + 2.28), (2.28, CV - 2.28)]), Wand([(2.28, CV - 2.28), (-2.28, CV - 2.28)]), Wand([(-2.28, CV - 2.28), (-2.28, CV + 2.28)])][i]
        m = 2.28
        o = Op(m, 1.08, 53.42, 54.16, 'oval')
        if not lmlib.FLACH:
            r0, g.raum = g.raum, 1
            g.fenster(w, o, .10, d=.12, frame=[(.16, -.12), (.16, .06), (.10, .10), (.02, .06), (0, .02)], cols=1, rows=1, rahmen=.05, glas='GlasHaus', holz='Zink', mat=WAND, age=.6, ash=0)
            g.raum = r0
            for t in (50, 75, 105, 130):
                a = math.radians(t)
                g.sweep('Zink', [(m + .5 * math.cos(a), 53.79 + .34 * math.sin(a)), (m + .12 * math.cos(a), 53.44)], [(.014, 0), (.014, .03), (-.014, .03), (-.014, 0)], w=w, plane='v', base=.04, **N0)
        # Wellengesims
        P = schwung([(-.10, 54.78), (.75, 54.80), (1.35, 54.95), (m, 55.14), (3.21, 54.95), (3.81, 54.80), (4.66, 54.78)], 5)
        g.sweep(WAND, P, [(.34, -.2), (.34, .26), (.26, .28), (.20, .18), (.08, .14), (0, .05), (0, 0)], w=w, plane='v', caps=False, age=.65, ash=0)
        s = np.array([p[0] for p in P if 0 <= p[0] <= 4.56])
        g.between(w, s, np.full(len(s), 54.6), np.interp(s, *np.array(P).T) + .05, 0, WAND, age=.5, ash=0)
        # zurückgesetztes Mittelfeld mit Leiste
        g.rect(w, .8, 3.76, 55.0, 57.05, -.34, WAND, age=.5, ash=0)
        block(g, w, .9, 3.66, 56.92, 57.12, -.5, -.14, .65, WAND, faces='flrtb')
    # Dachschräge des Kerns bis zum Zwiebelfuß
    z(1.0, [(.98, 57.05), (.62, 57.8), (.42, 58.42)], alt=.55)
    z(1.0, [(.42, 58.40), (.50, 58.44), (.50, 58.58), (.30, 58.66), (-.2, 58.70)], alt=.7)
    # Eckpfeiler mit gewölbter Haube, seitlich offen, und goldener Spitze
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = (sx * 1.80, CV + sz * 1.80)
            v = Wand([(c[0] - 1, c[1]), (c[0] + 1, c[1])])
            pfahl(g, v, 1, 0, .47, .47, 55.0, 56.95, .5, WAND)
            pfahl(g, v, 1, 0, .53, .53, 56.90, 57.06, .7, WAND, unten=True)
            if not lmlib.GROB:                               # helle Blechkalotte in der offenen Haube
                g.lathe('Zink', c, [(.30, 57.04), (.28, 57.20), (.18, 57.34), (0, 57.40)], 10, age=.3, ash=0)
            for u in (-1, 1):
                pfahl(g, v, 1 + u * .40, 0, .09, .46, 57.0, 57.34, .55, WAND)
            if lmlib.FLACH:
                pfahl(g, v, 1, 0, .5, .5, 57.0, 57.75, .6, WAND)
                g.lathe('Gold', c, [(.2, 57.8), (.1, 58.1), (0, 58.7)], 6, **N0)
                continue
            t = np.linspace(0, math.pi, 5 if lmlib.GROB else 11)
            pf = [(-.52 * math.cos(a), 57.30 + .52 * math.sin(a)) for a in t]
            for e, nz_ in ((-.52, -1), (.52, 1)):            # Stirnbogen
                x = np.array([p[0] for p in pf]) + 1
                yo = np.array([p[1] for p in pf])
                g.between(v, x, np.where(np.abs(x - 1) < .30, 57.30 + np.sqrt(np.maximum(0, .30 ** 2 - (x - 1) ** 2)), 57.3), yo, e, WAND, age=.6, ash=0)
            V = np.array([[(c[0] + a, b, c[1] - .54), (c[0] + a, b, c[1] + .54)] for a, b in pf])
            N = np.array([[(a, b - 57.30, 0)] * 2 for a, b in pf]) / .52
            g.grid(HAUT, V, N, np.stack([V[..., 0], V[..., 2]], -1), age=.55, ash=0)
            g.lathe('Gold', c, [(.40, 57.72), (.44, 57.78), (.36, 57.92), (.18, 58.02), (.10, 58.08), (.12, 58.16), (.07, 58.26), (.13, 58.46), (.14, 58.56), (.06, 58.66), (0, 58.78)], 8 if lmlib.GROB else 14, **N0)


ZW = [(1.24, 58.62), (1.30, 58.72), (1.40, 58.90), (1.44, 59.12), (1.44, 59.40), (1.38, 59.75), (1.24, 60.20), (1.06, 60.70), (.90, 61.2), (.76, 61.7), (.66, 62.2), (.60, 62.7), (.58, 63.05)]
LAMB = [(63.0, .35), (62.0, .37), (61.0, .41), (60.42, .455), (60.36, .455), (60.35, .40), (60.18, .37), (60.02, .25), (59.95, .06)]


def achteck(h, f):
    """Quadrat mit abgeschrägten Ecken: Halbmaß h, halbe Breite der Hauptseiten f; Umlauf West, Süd, Ost, Nord"""
    return [(-h, CV - f), (-h, CV + f), (-f, CV + h), (f, CV + h), (h, CV + f), (h, CV - f), (f, CV - h), (-f, CV - h)]


def zwiebel(g):
    """Blechhaube über abgeschrägtem Quadrat mit vier vergoldeten Behängen, darüber Hals, Goldvoluten und Krone"""
    c = (0, CV)
    P = achteck(1.0, .66)
    pr = [(a - 1.0, b) for a, b in (ZW[::3] + [ZW[-1]] if lmlib.FLACH else ZW[::2] if lmlib.GROB else ZW)]
    g.sweep(WAND, P, pr, closed=True, age=.5, ash=0)
    r = lambda y: np.interp(y, [b for a, b in ZW], [a for a, b in ZW])
    if not lmlib.GROB:                                       # Wülste auf den acht Graten
        vor, g.grp = g.grp, 'nah'
        for i, (x, z) in enumerate(P):
            q, s = P[i - 1], P[(i + 1) % 8]
            na = np.array([-(z - q[1]), x - q[0]])
            nb = np.array([-(s[1] - z), s[0] - x])
            na, nb = na / np.linalg.norm(na), nb / np.linalg.norm(nb)
            if na @ np.array([x, z - CV]) < 0:
                na, nb = -na, -nb
            v = (na + nb) / (1 + na @ nb)
            g.tube(WAND, [(x + v[0] * (a - 1), y, z + v[1] * (a - 1)) for a, y in ZW], .022, 4, age=.7, ash=0)
        g.grp = vor
    for i in range(4):
        a0 = i * math.pi / 2
        nx, nz = math.cos(a0), math.sin(a0)
        tx, tz = -nz, nx
        L_ = [LAMB[j] for j in (0, 2, 5, 8)] if lmlib.GROB else LAMB
        yy = np.array([p[0] for p in L_])
        if not lmlib.GROB:                                   # der Rundung der Haube folgen
            yy = np.unique(np.concatenate([yy, np.linspace(59.95, 63.0, 15)]))[::-1]
        bb = np.interp(yy, [p[0] for p in L_][::-1], [p[1] for p in L_][::-1])
        steig = np.gradient(r(yy), yy)
        for e, k, mat in ((.05, 1.0, 'Gold'), (.08, .74, 'Messing')):
            if k < 1 and lmlib.GROB:
                continue
            V, N = [], []
            for y, b, s in zip(yy, bb, steig):
                R_ = float(r(y)) + e
                V.append([(nx * R_ + tx * q * b * k, y, CV + nz * R_ + tz * q * b * k) for q in (-1, 0, 1)])
                n = np.array([nx, -s, nz]) / math.sqrt(1 + s * s)
                N.append([n] * 3)
            V, N = np.array(V), np.array(N)
            g.grid(mat, V, N, np.stack([V[..., 0] + V[..., 2], V[..., 1]], -1), **N0)
        if lmlib.GROB:
            continue
        for q in (-1, 1):                                    # aufgebogener Rand
            g.tube('Gold', [(nx * (float(r(y)) + .06) + tx * q * b, y, CV + nz * (float(r(y)) + .06) + tz * q * b) for y, b in zip(yy, bb)], .03, 5, **N0)
        # Ring und Quaste am unteren Ende
        R_ = float(r(59.75)) + .10
        x, z = nx * R_, CV + nz * R_
        g.tube('Gold', [(x + .13 * math.cos(u) * tx, 59.80 + .13 * math.sin(u), z + .13 * math.cos(u) * tz) for u in np.linspace(0, 2 * math.pi, 13)], .038, 6, **N0)
        x, z = nx * (R_ + .05), CV + nz * (R_ + .05)
        g.lathe('Gold', (x, z), [(0, 59.08), (.10, 59.10), (.13, 59.14), (.12, 59.44), (.05, 59.50), (.07, 59.56), (.06, 59.66), (0, 59.68)], 9, **N0)
    s = 8 if lmlib.GROB else 20
    g.lathe('Gold', c, [(.60, 62.70), (.70, 62.74), (.72, 62.86), (.64, 62.92), (.60, 63.02)], s, **N0)
    q = lambda h: [(-h, CV - h), (-h, CV + h), (h, CV + h), (h, CV - h)]
    Z = dict(closed=True, smooth=False)
    g.sweep(WAND, q(.50), [(0, 62.9), (0, 63.9)], age=.3, ash=0, **Z)
    g.sweep('Gold', q(.52), [(0, 62.88), (0, 63.10), (.05, 63.14), (.05, 63.22), (0, 63.26), (-.1, 63.27)], **Z, **N0)
    g.sweep('Gold', q(.52), [(-.1, 63.58), (0, 63.60), (.06, 63.66), (.06, 63.74), (-.3, 63.76)], **Z, **N0)
    for i in range(4):
        a = i * math.pi / 2
        x, z = math.cos(a), math.sin(a)
        v = Wand([(.52 * x - z, CV + .52 * z + x), (.52 * x + z, CV + .52 * z - x)])
        if lmlib.GROB:
            continue
        for u in (.56, 1.44):                                # goldene Stäbe vor dem dunklen Hals
            g.box(v, u - .05, u + .05, 63.24, 63.62, -.02, .03, 'Gold', faces='flr', **N0)
        # gefältelte Goldtücher auf den abgeschrägten Ecken der Haube
        b = math.radians(45 + 90 * i)
        nx, nz = math.cos(b), math.sin(b)
        for j in range(5):
            o = (j - 2) * .075
            g.tube('Gold', [(nx * e - nz * o * k, y, CV + nz * e + nx * o * k) for e, y, k in ((.66, 62.92, .7), (.72, 62.62, 1.0), (.80, 62.30, 1.2), (.88, 62.10 + .05 * abs(j - 2), 1.3))], .045, 6, **N0)
        # muschelförmiges Kopfstück des Behangs, Schrifttäfelchen darüber
        g.scheibe(v, 1, 62.62, [(.42, .16), (.42, .24), (.34, .30), (.22, .27), (.16, .34), (0, .36)], 16, 'Gold', **N0)
        g.box(v, .68, 1.32, 63.32, 63.58, 0, .05, 'Gold', faces='flrtb', **N0)
        g.box(v, .74, 1.26, 63.37, 63.53, .05, .08, 'Messing', faces='flrtb', **N0)
        # große Volutenkonsolen unter dem Kronreif
        g.scheibe(v, .66, 64.02, [(.22, 0), (.22, .20), (.16, .26), (.10, .20), (0, .28)], 14, 'Gold', **N0)
        g.scheibe(v, 1.34, 64.02, [(.22, 0), (.22, .20), (.16, .26), (.10, .20), (0, .28)], 14, 'Gold', **N0)
        g.box(v, .62, 1.38, 63.74, 64.06, 0, .12, 'Gold', faces='flrtb', **N0)
        # seitlich ausladende Schnecken an den Kanten des Halses
        b = math.radians(45 + 90 * i)
        nx, nz = math.cos(b), math.sin(b)
        P = [(.70 + .02 * j + (.17 - .012 * j) * math.cos(u), 63.30 + (.17 - .012 * j) * math.sin(u)) for j, u in enumerate(np.linspace(-2.4, 5.2, 14))]
        P = [(.62, 62.70), (.60, 62.95)] + P
        g.tube('Gold', [(nx * e, y, CV + nz * e) for e, y in P], .055, 6, **N0)
    g.lathe('Gold', c, [(.50, 63.72), (.60, 63.78), (.62, 64.10), (.66, 64.16), (.66, 64.24), (.3, 64.26)], s, **N0)
    g.fig('sk_turmkrone', 0.0, 64.22, CV, 0.0, 1.0, 'Gold')


# ---------------------------------------------------------------- Dach
def dach(g):
    alt = .36
    # untere Dachflächen einzeln: neben den Ecktürmen endet die Südseite an der Attika, der Grat läuft erst darüber frei
    ku, kv, ko = 12.75, 28.45, 30.35                         # Traufe: seitlich, zur Elbe, Höhe
    f = (ku - 11.62) / (ku - 8.3)
    e = (11.62, ko + 5.0 * f, kv - 3.25 * f)                 # Schnitt des Grats mit der Attikaflucht
    o = [(-8.3, 35.35, 25.2), (8.3, 35.35, 25.2), (8.3, 35.35, -12.0), (-8.3, 35.35, -12.0)]
    e_ = (-e[0], e[1], e[2])
    dachteil(g, [(-11.62, ko, kv), (11.62, ko, kv), e, e_], alt)
    dachteil(g, [e_, e, o[1], o[0]], alt)
    dachteil(g, [(ku, ko, 26.3), (ku, ko, -15.9), o[2], o[1]], alt)
    dachteil(g, [(ku, ko, -15.9), (-ku, ko, -15.9), o[3], o[2]], alt)
    dachteil(g, [(-ku, ko, -15.9), (-ku, ko, 26.3), o[0], o[3]], alt)
    # vor den Ecktürmen endet das Dach in der Flucht der Attika, darunter schließt ein Mauerstück
    for q in (-1, 1):
        A, B = (q * ku, ko, 26.3), (q * 11.62, e[1], 26.3)
        E, O = (e, o[1]) if q > 0 else (e_, o[0])
        for D in ([B, A, O, O], [E, B, O, O]):
            dachteil(g, D if q > 0 else [D[1], D[0], O, O], alt)
        g.poly('Stone', [(q * 11.62, 30.8, 26.3), (q * 11.62, 30.8, e[2]), (q * 11.62, e[1], e[2]), B][::q], n=(q, 0, 0), age=.7, ash=0)
    for q in (-1, 1):
        first(g, (q * e[0], e[1], e[2]), (q * 8.3, 35.35, 25.2), .12)
        first(g, (q * ku, ko, -15.9), (q * 8.3, 35.35, -12.0), .12)
    mansarde(g, None, 0, (-8.3, -12.0, 8.3, 25.2), 35.35, (0, -4.4, 0, 17.0), 42.85, alt=alt, band=.30)
    # Seitenwände des Mittelbaus über den Verbindungsbauten
    for q in (-1, 1):
        w = kopfwand(q, -15.4, 20.4, 12.35)
        g.panel(w, 0, w.L, 20.0, 30.3, [], age=.5, ash=1)
        zug(g, [w.xz(0, 0), w.xz(w.L, 0)], [(0, 29.7), (.08, 29.75), (.32, 30.0), (.36, 30.18), (-.1, 30.3)], alt=.55)
        d = lambda y: -.40 + (y - 30.35) * 4.45 / 5.0
        for v in (1.0, 5.95, 10.9):
            fledermaus(g, w, sn(w, v), 33.05, d, br=4.2, h=.80, blech='Zink')
        # nördlicher Querbau: gewalmtes Mansarddach mit Schornstein
        a, b = sorted((q * 8.5, q * 17.7))
        k0 = (a, -12.65, b, -.45)
        a, b = sorted((q * 6.0, q * 14.9))
        k1 = (a, -10.5, b, -3.2)
        a, b = sorted((q * 5.0, q * 11.4))
        mansarde(g, k0, 25.9, k1, 29.35, (a, -6.85, b, -6.85), 33.0, alt=alt, band=.24)
        schornstein_(g, q * 13.4, -8.6, 30.0, 33.6, .5, .5)
        # südlicher Querbau: Satteldach mit kleinem Walm über der Giebelwand im Hof
        a = q * 17.55
        y0, fy = 23.6, 30.7
        for v, s in ((1.2, -1), (12.1, 1)):
            P = [(q * 8, y0, v), (a, y0, v), (a, 28.5, 6.65 + s * 1.5), (q * 15.7, fy, 6.65), (q * 8, fy, 6.65)]
            P = P if q * s > 0 else P[::-1]
            i = [P.index(p) for p in ((q * 8, y0, v), (a, y0, v))]
            g.dach(ROT, P, age=alt, ash=1)
        g.dach(ROT, [(a, 28.5, 6.65 + q * 1.5), (a, 28.5, 6.65 - q * 1.5), (q * 15.7, fy, 6.65)], age=alt, ash=1)
        first(g, (q * 8, fy, 6.65), (q * 15.7, fy, 6.65), .14)
        for s in (-1, 1):
            first(g, (q * 15.7, fy, 6.65), (a, 28.5, 6.65 + s * 1.5), .12)
    # Nordwand über den Risaliten bis unter die Traufe
    for q in (-1, 1):
        a, b = sorted((q * 7.40, q * 12.38))
        w = nord(a, b, -15.4)
        g.panel(w, 0, w.L, 24.0, 30.3, [], age=.5, ash=1)
        zug(g, [w.xz(0, 0), w.xz(w.L, 0)], [(0, 29.60), (.05, 29.85), (.16, 30.00), (.48, 30.1), (.54, 30.18), (.54, 30.35), (-.6, 30.45)], alt=.55)
    # Fledermausgauben über dem Rundbau
    w = nord(-12.6, 12.6, -15.9)
    d = lambda y: (y - 30.35) * 3.9 / 5.0
    for u in (4.75, 0, -4.75):
        fledermaus(g, w, sn(w, u), 32.55, d, br=4.6, h=.86, blech='Zink')
    schneefang(g, (11.9, 31.35, -15.15), (-11.9, 31.35, -15.15))
    schneefang(g, (-7.6, 36.25, 24.7), (7.6, 36.25, 24.7))
    schneefang(g, (7.6, 36.25, -11.5), (-7.6, 36.25, -11.5))


def bau():
    g = Geo()
    dach(g)
    turm(g)
    laterne_(g)
    zwiebel(g)
    kasten_(g, -12.3, -15.4, 12.3, 27.6, 24, 30.6)
    kasten_(g, -10.6, -13.8, 10.6, 26.8, 30.6, 33.0)
    kasten_(g, -8.6, -12.0, 8.6, 25.0, 33.0, 35.8)
    kasten_(g, -5.0, -8.0, 5.0, 20.5, 35.8, 39.0)
    kasten_(g, -7.0, CV - 7.0, 7.0, CV + 7.0, 30, 47.4)
    kasten_(g, -4.4, CV - 4.4, 4.4, CV + 4.4, 47.4, 49.8)
    kasten_(g, -2.4, CV - 2.4, 2.4, CV + 2.4, 49.8, 57.5)
    kasten_(g, -1.3, CV - 1.3, 1.3, CV + 1.3, 57.5, 61.0)
    kasten_(g, -.8, CV - .8, .8, CV + .8, 61.0, 66.0)
    for q in (-1, 1):
        a, b = sorted((q * 9, q * 17.5))
        kasten_(g, a, -12.4, b, -.6, 20, 27.5)
        kasten_(g, a, -9.6, b - 1.5 * (q > 0), -4.0, 27.5, 31.5)
        kasten_(g, a, 2.2, b, 11.0, 20, 26.4)
    return g


strahler = lambda: []                                         # nur die Elbfront ist angestrahlt
ANSICHTEN = {
    'elbe': ansicht((-14, 1.7, 96), (0, 44, 8), 42, (210, 38)), 'laterne': ansicht((13, 57, 26), (0, 57, 6.6), 40, (200, 40)), 'krone': ansicht((5, 62, 17), (0, 63, 6.6), 38, (200, 40)),
    'dach': ansicht((42, 58, 46), (0, 40, 7), 50, (170, 45)), 'nord': ansicht((-10, 8, -70), (0, 42, 0), 44, (330, 30)),
}
