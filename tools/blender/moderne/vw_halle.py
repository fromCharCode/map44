"""Mittelbau der Gläsernen Manufaktur: Halle mit auskragendem Dach, beide Glasfronten, Kegel mit Restaurant, Kapsel auf schrägen Stützen,
Verbindungsbau zum Südflügel.

Gemessen: Dachkante aus Luftbild und einem Foto vom Steg (Schnitt beider Sichtlinien), Kegel als Regelfläche zwischen zwei Ellipsen
(Fuß aus dem Stadtmodell, Rand aus der Karte), Profil und Fenster der Kapsel in der Ebene x = -127. Angenommen: Möblierung, Galerien der
Halle, Maße der Innenkugel (nach Innenaufnahmen geschätzt)."""
from vwlib import *
from synlib import patch
from stadtlib import deck
from akademielib import schrift

MITTE = (-93.0, 88.0)
INFO = info('vw_halle.glb', MITTE, ao_weite=4.0, teilhoehe=12.0, notes='Dachkante, Kegel und Kapsel aus zwei Fotos gemessen, Innenraum angenommen')

XD, ZD = -122.2, 121.8                     # Dachkante
DU, DK, DO = 26.00, 26.15, 26.62           # Unterkante und Oberkante am Rand, Dachfläche
YG = 24.66                                 # Oberkante der Glasfronten, zugleich Hallendecke
XG, ZG = -118.0, 119.0                     # Westfront; Innenkante der Untersicht im Süden
HN, HO = 51.4, -51.4                       # Nord- und Ostrand des Hallendachs
REIHEN_H = [DECK + .02] + [B_OBEN - B_REIHE * k for k in range(6, -1, -1)] + [YG]     # 4,72 7,62 10,38 bis 24,16 24,66
# Kegel: Mitte, Halbachsen, Drehung am Fuß und am Rand
K_FUSS = dict(c=(-116.27, 103.30), a=14.10, b=9.55, t=-.45)
K_RAND = dict(c=(-116.63, 103.14), a=15.37, b=11.16, t=-.54)
KY0, KY1 = DECK, 24.0
PLATTE_H = B_REIHE / 2
BAND = (16.20, 18.65, 119.5, 252.0, [138.5, 149.5, 162.0, 176.5, 191.5, 206.0, 217.5, 229.0, 240.5])
FEN2 = (11.95, 13.30, 190.0, 242.0, [198.0, 210.0, 221.0, 231.5])
FEN3 = (11.05, 13.75, 98.5, 111.5, [])
TOR = (DECK, 9.10, 138.2, 188.5, [147.5, 164.5, 172.5])
STUETZEN = [(-119.5, 59.7), (-119.5, 71.6), (-119.5, 83.55), (-114.0, 119.6), (-102.1, 119.6)]
KORB = [(-119.5, 95.5), (-114.0, 111.6)]
DREH = (-119.4, 89.2)
DREH_S = (-103.9, 113.2)


# ---------------------------------------------------------------- Dach
# Westkante: x, z, Überhöhung. Sie steigt nach Norden um knapp einen halben Meter und weicht dabei leicht zurück (Schnitt der Sichtlinien
# aus Luftbild und Wegfoto an acht Stellen); innen die Linie, an der das Randblech auf die Dachbahn trifft
W_AUSSEN = [(-121.50, 57.4, .46), (-121.72, 70.0, .30), (-121.95, 80.0, .15), (-122.15, 97.0, .0), (-122.15, ZD, .0)]
W_INNEN = [(-117.90, 55.6), (-119.15, 71.0), (-119.55, 81.0), (-119.95, 97.0), (-119.75, ZD - 2.5)]


def dachkante():
    """Umriss der Dachfläche innerhalb des Randblechs, im Osten umfährt er den Turm"""
    P = W_INNEN + [(-97.9, ZD - 2.5)]
    a = [math.radians(q) for q in np.linspace(172.0, 364.0, 19)]
    P = P + [(TURM[0] + 15.62 * math.cos(q), TURM[1] + 15.62 * math.sin(q)) for q in a]
    return P + [(-60.6, 120.0), (HO, 120.0), (HO, 53.4)]


def dach(g):
    P = dachkante()
    deck(g, 'VDachbahn', P, DO, age=.45, ash=0)
    # breite Blechrinne vor dem Lichtband des Nordflügels
    g.poly('VBlechdach', [(x, DO - .22, z) for x, z in ((HO, 53.4), W_INNEN[0], (-116.6, HN), (HO, HN))], n=(0, 1, 0), **N0)
    w = Wand([W_INNEN[0], (HO, 53.4)][::-1])
    g.rect(w, 0, w.L, DO - .22, DO + .10, 0, 'VBlende', **N0)
    # breites Randblech im Westen und Süden, nach außen leicht fallend, mit dünner Kante
    A = [(x, DK + h, z) for x, z, h in W_AUSSEN] + [(-96.6, DK, ZD)]
    I = [(x, DO + .05 + h * .3, z) for (x, z), (_, _, h) in zip(W_INNEN, W_AUSSEN)] + [(-97.9, DO + .05, ZD - 2.5)]
    lauf = 0.0
    for a, b, c, d in zip(A[:-1], A[1:], I[1:], I[:-1]):
        V = np.array([a, b, c, d], float)
        n = np.cross(V[1] - V[0], V[3] - V[0])
        n /= np.linalg.norm(n) * (1 if n[1] > 0 else -1)
        L = math.hypot(b[0] - a[0], b[2] - a[2])
        g.add('VKante', V, np.tile(n, (4, 1)), [(lauf, 0), (lauf + L, 0), (lauf + L, 2.3), (lauf, 2.3)], [(0, 1, 2), (0, 2, 3)], age=.2, ash=0)
        # Stirn der Kante und der schmale Absatz zur Dachbahn
        nx, nz = (-1.0, 0.0) if abs(b[2] - a[2]) > abs(b[0] - a[0]) else (0.0, 1.0)
        s_ = DK - DU
        g.poly('VBlende', [(a[0], a[1] - s_, a[2]), (b[0], b[1] - s_, b[2]), b, a], n=(nx, 0, nz), **N0)
        g.poly('VKante', [(d[0], DO, d[2]), (c[0], DO, c[2]), c, d], n=(-nx, 0, -nz), **N0)
        lauf += L
    a, d = A[0], I[0]                                          # schräges Ende über dem Nordflügel
    g.poly('VBlende', [(a[0], a[1] - .15, a[2]), (d[0], d[1] - .15, d[2]), d, a], n=(-.4, 0, -.9), **N0)
    if not lmlib.GROB:
        for a, b in zip(I[:-1], I[1:]):
            stange(g, (a[0], a[1] + .04, a[2]), (b[0], b[1] + .04, b[2]), .05, 'VKante', 5)
    # Untersicht: dunkle Tafeln steigen vom Glas zur Kante, im Süden bis an den Turm
    def unter(a, b, c, d, n):
        U, W_ = np.meshgrid(np.linspace(0, 1, 2 if lmlib.GROB else n + 1), np.linspace(0, 1, 2 if lmlib.GROB else 4), indexing='ij')
        A, B, C, D_ = (np.array(p, float) for p in (a, b, c, d))
        Q = A * ((1 - U) * (1 - W_))[..., None] + B * (U * (1 - W_))[..., None] + C * (U * W_)[..., None] + D_ * ((1 - U) * W_)[..., None]
        nr = np.cross(B - A, D_ - A)
        nr /= np.linalg.norm(nr) * (-1 if nr[1] > 0 else 1)
        g.grid('VUnter', Q, np.tile(nr, U.shape + (1,)), np.stack([Q[..., 2] if abs(B[2] - A[2]) > 5 else Q[..., 0], W_ * 4.7], -1), **N0)
    zg = ZD - 4.4
    for a, b in zip(A[:-2], A[1:-1]):
        za, zb = min(a[2], zg), min(b[2], zg)
        unter((a[0], a[1] - .15, a[2]), (b[0], b[1] - .15, b[2]), (XG, YG, zb), (XG, YG, za), max(1, int((b[2] - a[2]) / 3)))
    unter((A[-2][0], DU, ZD), (-96.6, DU, ZD), (-97.4, YG, zg), (XG, YG, zg), 10)
    # Hallendecke, sie läuft als Untersicht über Kegel und Vorplatz weiter
    for a in ((XG, -97.4, HN, zg), (-97.4, HO, HN, 103.2)):
        flaeche(g, 'VIDecke' if not lmlib.GROB else 'VUnter', *a, YG + .01, False, 6.0)
    flaeche(g, 'VIDecke', -67.2, HO, 103.2, 120.0, YG + .01, False, 6.0)
    # Stirn über den niedrigeren Flügeldächern
    for a, b in (((HO, HN), (-116.6, HN)), ((HO, 120.0), (HO, HN)), ((-116.6, HN), W_INNEN[0]), (W_INNEN[0], (XG, 60.2))):
        w = Wand([a, b])
        g.rect(w, 0, w.L, B_OBEN - .3, DO + .04, 0, 'VWand', age=.2, ash=0)
    if lmlib.FLACH:
        return
    aufbauten(g)


def kasten(g, c, lx, lz, y0, y1, grad, mat, kappe=None):
    """gedrehter Quader"""
    a = math.radians(grad)
    e, f = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    P = [np.array(c) + e * u * lx / 2 + f * v * lz / 2 for u, v in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    for i in range(4):
        w = Wand([P[i], P[(i + 1) % 4]])
        g.rect(w, 0, w.L, y0, y1, 0, mat, **N0)
    g.poly(kappe or mat, [(p[0], y1, p[1]) for p in P], n=(0, 1, 0), **N0)


def aufbauten(g):
    # Lichtbänder in Reihen, Lage aus dem Luftbild
    for x, z in ((-106.2, 73.4), (-94.1, 73.4), (-100.4, 79.6), (-106.6, 85.9), (-75.9, 67.2), (-81.9, 73.1), (-88.2, 79.4), (-94.3, 85.6), (-69.8, 72.9), (-76.1, 79.3),
                 (-82.1, 85.3), (-94.7, 97.9), (-87.5, 96.8), (-89.5, 98.7), (-70.1, 85.3), (-82.7, 98.0)):
        kasten(g, (x, z), 3.0, .85, DO, DO + .42, 50, 'VBlende', 'VKuppel')
    kasten(g, (-93.8, 61.6), 6.6, 3.4, DO, DO + 2.3, 0, 'VBlech')
    kasten(g, (-88.6, 58.6), 2.2, 1.7, DO, DO + 2.9, 0, 'VBlech')
    kasten(g, (-69.6, 70.2), 8.8, 1.9, DO + .25, DO + 1.55, 32, 'VBlende')
    if lmlib.GROB:
        return
    g.lathe('VBlende', (-85.6, 57.4), [(.45, DO), (.45, DO + 1.8), (.55, DO + 1.85), (.5, DO + 2.1), (.02, DO + 2.15)], 12, **N0)
    for x, z in ((-101.5, 110.2), (-99.0, 107.6), (-107.0, 104.0), (-112.0, 92.0), (-98.2, 111.9), (-109.4, 62.0), (-64.0, 62.5)):
        g.lathe('VBlende', (x, z), [(.16, DO), (.16, DO + .55), (.24, DO + .6), (.02, DO + .72)], 8, **N0)


# ---------------------------------------------------------------- Glasfronten
def front(g):
    w = Wand([(XG, VS_), (XG, 93.72)])
    ws = Wand([(-108.37, 109.53), (-97.05, 113.80)])
    for q, n, tuer in ((w, 11, 8.7), (ws, 4, 1.45)):
        ri = himmel(q)
        if lmlib.GROB:
            g.rect(q, 0, q.L, REIHEN_H[0], REIHEN_H[-1], 0, 'VGlasHalle', uvo=(0, -REIHEN_H[0]), age=0, ash=ri / 4 + .05)
            continue
        S = [q.L * i / n for i in range(n + 1)]
        for j, (a, b) in enumerate(zip(REIHEN_H[:-1], REIHEN_H[1:])):
            for i in range(n):
                g.scheibe_klar(q, S[i] + .02, S[i + 1] - .02, a + .05, b - .05, 0, ri)
        for i, s in enumerate(S):
            g.box(q, max(0, s - .03), min(q.L, s + .03), REIHEN_H[0], REIHEN_H[-1], -.10, .015, 'VRahmenD', faces='flr', **N0)
            if i % 2 == 0:                                     # Schwerter dahinter
                g.box(q, max(0, s - .05), min(q.L, s + .05), REIHEN_H[0], REIHEN_H[-1], -.75, -.10, 'VIStahl', faces='flr', **N0)
                wangen(g, q, max(0, s - .05), min(q.L, s + .05), REIHEN_H[0], REIHEN_H[-1], -.75, -.75, 'VIStahl', 'lr', **N0)
        for y in REIHEN_H:
            g.box(q, 0, q.L, max(REIHEN_H[0], y - .055), min(YG, y + .055), -.16, .05, 'VWeiss', faces='ftb', **N0)
        g.box(q, 0, q.L, REIHEN_H[1] + .50, REIHEN_H[1] + .60, -.10, .05, 'VWeiss', faces='ftb', **N0)
    if lmlib.GROB:
        return
    # Drehtür im Westen, Flügeltür im Süden, Name des Hauses in weißen Buchstaben
    for x, z in (DREH, DREH_S):
        drehtuer(g, x, z)
    schrift(g, ws, ws.L / 2, 9.35, .60, 'DIE GLÄSERNE MANUFAKTUR', .10, mat='VSchrift', dick=.17, spat=.20)


def drehtuer(g, x, z):
    y0, y1, r, m = DECK, DECK + 2.75, 1.62, 'VRahmen'
    g.lathe(m, (x, z), [(r - .04, y1), (r, y1), (r, y1 + .32), (r - .04, y1 + .32), (.02, y1 + .34)], 28, **N0)
    g.lathe(m, (x, z), [(r + .02, y0), (r + .02, y0 + .06), (.02, y0 + .061)], 28, **N0)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        stange(g, (x + r * math.cos(a), y0, z + r * math.sin(a)), (x + r * math.cos(a), y1, z + r * math.sin(a)), .035, m, 6)
    wr = Wand(bogen(x, z, r - .02, 360, 0, 16))
    for i in range(16):
        if i not in (0, 1, 7, 8, 14, 15):
            g.scheibe_klar(wr, wr.c[i], wr.c[i + 1], y0 + .07, y1, 0, WEST)
    for k in range(4):
        a = math.radians(20 + 90 * k)
        wf = Wand([(x, z), (x + 1.5 * math.cos(a), z + 1.5 * math.sin(a))])
        g.scheibe_klar(wf, .08, 1.42, y0 + .1, y1 - .06, 0, WEST)
        g.box(wf, 1.40, 1.46, y0 + .08, y1 - .02, -.02, .02, m, faces='flr', **N0)
        g.box(wf, .04, 1.46, y1 - .10, y1 - .02, -.02, .02, m, faces='ftb', **N0)


VS_ = 60.49


# ---------------------------------------------------------------- Kegel
def kpunkt(th, y, innen=0.0):
    k = (y - KY0) / (KY1 - KY0)
    P = []
    for e in (K_FUSS, K_RAND):
        c, s = math.cos(e['t']), math.sin(e['t'])
        u, v = (e['a'] - innen) * math.cos(th), (e['b'] - innen) * math.sin(th)
        P.append(np.array([e['c'][0] + u * c - v * s, e['c'][1] + u * s + v * c]))
    return P[0] * (1 - k) + P[1] * k


def _bogenmass():
    T = np.radians(np.linspace(0, 360, 721))
    Q = np.array([kpunkt(t, 14.0) for t in T])
    return T, np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))])


_KT, _KS = _bogenmass()


def _winkel(a0, a1, schritt):
    """Rasterwinkel zwischen a0 und a1. Jede Reihe nutzt dieselben Winkel samt allen Öffnungskanten, sonst klaffen an den Höhenstufen
    Haarrisse zwischen verschieden geteilten Sehnen"""
    fest = [a for o in (BAND, FEN2, FEN3, TOR) for a in o[2:4]]
    R = sorted({*np.arange(0, 720 + 1e-6, schritt).tolist(), *fest, *[f + 360 for f in fest]})
    return [a0] + [r for r in R if a0 + 1e-6 < r < a1 - 1e-6] + [a1]


def kflaeche(g, mat, a0, a1, y0, y1, innen=0.0, schritt=5.0, reihen=1, nach_innen=False, **k):
    """Stück der Kegelfläche zwischen zwei Winkeln (Grad) und Höhen; UV: Bogenlänge in halber Höhe, Höhe ab dem Fuß"""
    if lmlib.GROB:
        schritt = 24.0 if lmlib.FLACH else 12.0
        reihen = 1
    A = np.radians(_winkel(a0, a1, schritt))
    n = len(A) - 1
    Y = np.linspace(y0, y1, reihen + 1)
    P, N, U = (np.zeros((n + 1, reihen + 1, m)) for m in (3, 3, 2))
    for i, t in enumerate(A):
        for j, y in enumerate(Y):
            p = kpunkt(t, y, innen)
            dt, dy = (kpunkt(t + .01, y, innen) - kpunkt(t - .01, y, innen)) / .02, kpunkt(t, y + .1, innen) - p
            nr = np.cross([dt[0], 0, dt[1]], [dy[0], .1, dy[1]])
            nr = nr / np.linalg.norm(nr)
            if nr[0] * (p[0] + 116.4) + nr[2] * (p[1] - 103.2) < 0:
                nr = -nr
            P[i, j], N[i, j] = (p[0], y, p[1]), -nr if nach_innen else nr
            U[i, j] = (np.interp(t % (2 * math.pi), _KT, _KS), y - REIHEN_B[1])
    if a1 > 360:
        U[A >= 2 * math.pi - 1e-9, :, 0] += _KS[-1]
    g.grid(mat, P, N, U, **{**N0, **k})


def kegel(g):
    ope = [BAND, FEN2, FEN3, TOR]
    ys = sorted({KY0, KY1, *[q for o in ope for q in o[:2]]})
    for y0, y1 in zip(ys[:-1], ys[1:]):
        L = sorted((o[2], o[3]) for o in ope if o[0] <= y0 + 1e-6 and o[1] >= y1 - 1e-6)
        a = 0.0
        for p, q in L:
            kflaeche(g, 'VKegel', a, p, y0, y1, reihen=max(1, int((y1 - y0) / 2.5)))
            a = q
        kflaeche(g, 'VKegel', a, 360.0, y0, y1, reihen=max(1, int((y1 - y0) / 2.5)))
    for o in (BAND, FEN2, FEN3):
        kfenster(g, *o)
    # Tor: vier hohe Flügel, um die Laibung zurückgesetzt
    y0, y1, a0, a1, T = TOR
    rahmen_oeffnung(g, a0, a1, y0, y1, .28)
    K = [a0] + T + [a1]
    for a, b in zip(K[:-1], K[1:]):
        kflaeche(g, 'VTuer', a + .25, b - .25, y0 + .02, y1 - .03, innen=.26)
    if not lmlib.GROB:
        kflaeche(g, 'MFuge', a0, a1, y0, y1, innen=.285)
    # Rand, Innenseite der Brüstung und Dachterrasse mit Kiesflächen
    n = 15 if lmlib.FLACH else 30 if lmlib.GROB else 90
    A = np.linspace(0, 2 * math.pi, n + 1)
    for i0, i1, ya, yb, nn in ((0.0, .42, KY1, KY1, (0, 1.0, 0)),):
        P = np.array([[(*kpunkt(t, KY1, q)[:1], KY1, kpunkt(t, KY1, q)[1]) for q in (i0, i1)] for t in A])
        g.grid('VKante', P, np.tile(nn, (n + 1, 2, 1)), np.stack([np.tile(A[:, None] * 12, (1, 2)), np.tile([i0, i1], (n + 1, 1))], -1), **N0)
    kflaeche(g, 'VBlech', 0, 360, 22.35, KY1, innen=.42, nach_innen=True)
    g.poly('VBohlen', [(p[0], 22.36, p[1]) for p in (kpunkt(t, 22.4, .42) for t in A[:-1])], n=(0, 1, 0), age=.5, ash=0)
    # Lüftungszentrale auf der Terrasse
    kasten(g, (-119.7, 103.6), 3.8, 11.8, 22.36, 24.35, 8, 'VBlende')
    if not lmlib.GROB:
        kasten(g, (-121.9, 104.2), 1.5, 12.6, 22.36, 23.45, 8, 'VBlende')
        g.lathe('VBlech', (-116.4, 110.2), [(1.25, 22.36), (1.25, 23.3), (.1, 23.4)], 20, sq=(1.35, .8), **N0)
        for x, z in KORB:
            stuetze(g, x, z, .30, 22.36, 25.3, 'VWeiss', 16)
    if not lmlib.GROB:
        gastraum(g)


def rahmen_oeffnung(g, a0, a1, y0, y1, tief, mat='VRahmen'):
    """Laibungen einer Öffnung in der Kegelfläche"""
    if lmlib.GROB:
        return
    n = max(1, int(math.ceil((a1 - a0) / 6)))
    A = np.radians(np.linspace(a0, a1, n + 1))
    for y, ny in ((y0, 1.0), (y1, -1.0)):
        P = np.array([[(kpunkt(t, y, q)[0], y, kpunkt(t, y, q)[1]) for q in (0.0, tief)] for t in A])
        g.grid(mat, P, np.tile([0, ny, 0], (n + 1, 2, 1)), np.stack([np.tile(A[:, None] * 12, (1, 2)), np.tile([0, tief], (n + 1, 1))], -1), **N0)
    for t, r in ((A[0], 1), (A[-1], -1)):
        P = np.array([[(kpunkt(t, y, q)[0], y, kpunkt(t, y, q)[1]) for q in (0.0, tief)] for y in (y0, y1)])
        e = kpunkt(t + .01 * r, y0) - kpunkt(t, y0)
        e = e / np.linalg.norm(e)
        g.grid(mat, P, np.tile([e[0], 0, e[1]], (2, 2, 1)), np.array([[[0, y0], [tief, y0]], [[0, y1], [tief, y1]]]), **N0)


def kfenster(g, y0, y1, a0, a1, teilung):
    rahmen_oeffnung(g, a0, a1, y0, y1, .16)
    if lmlib.GROB:
        kflaeche(g, 'VGlasGast', a0, a1, y0, y1, innen=.02)
        return
    K = [a0] + list(teilung) + [a1]
    for a, b in zip(K[:-1], K[1:]):
        # ebene Scheibe zwischen den Pfosten
        p0, q0, p1, q1 = (kpunkt(math.radians(t), y, .12) for y in (y0, y1) for t in (a, b))
        V = np.array([(p0[0], y0, p0[1]), (q0[0], y0, q0[1]), (q1[0], y1, q1[1]), (p1[0], y1, p1[1])])
        nr = np.cross(V[1] - V[0], V[3] - V[0])
        nr /= np.linalg.norm(nr)
        m = V.mean(0)
        if nr[0] * (m[0] + 116.4) + nr[2] * (m[2] - 103.2) < 0:
            nr = -nr
        br, ho = np.linalg.norm(V[1] - V[0]), y1 - y0
        ri = (SUED if nr[2] > 0 else NORD) if abs(nr[2]) >= abs(nr[0]) else (OST if nr[0] > 0 else WEST)
        kn = int(a * 7) % 128
        vor, g.grp = g.grp, 'glas'
        g.add('GlasKlar', V, np.tile(nr, (4, 1)), np.array([(br / 2, 0), (-br / 2, 0), (-br / 2, ho), (br / 2, ho)]) + [64.0 * kn, 64.0 * ri], [(0, 1, 2), (0, 2, 3)], age=min(1, ho / 12), ash=min(1, br / 8))
        g.grp = vor
    for t in K:
        p, q = kpunkt(math.radians(t), y0, .10), kpunkt(math.radians(t), y1, .10)
        stange(g, (p[0], y0, p[1]), (q[0], y1, q[1]), .045, 'VRahmen', 6)
    for y in (y0 + .03, y1 - .03):
        A = np.linspace(a0, a1, max(2, int((a1 - a0) / 5)))
        g.tube('VRahmen', [(kpunkt(math.radians(t), y, .10)[0], y, kpunkt(math.radians(t), y, .10)[1]) for t in A], .035, 5, **N0)


def gastraum(g):
    """Restaurant hinter dem Fensterband und ein Büro darunter"""
    n = 40
    A = np.linspace(0, 2 * math.pi, n + 1)[:-1]
    for y, mat, ob in ((15.35, 'VIParkett', True), (19.3, 'VGDecke', False), (11.2, 'VIParkett', True), (14.6, 'VGDecke', False)):
        P = [kpunkt(t, y, .30) for t in A]
        c = np.mean(P, 0)
        # Fächer mit Zwischenring, damit das gebackene Licht nicht nur am Rand liegt
        R = np.array([[(c[0] + (p[0] - c[0]) * f, y, c[1] + (p[1] - c[1]) * f) for f in (.05, .4, .75, 1.0)] for p in P + P[:1]])
        g.grid(mat, R, np.tile([0, 1.0 if ob else -1.0, 0], R.shape[:2] + (1,)), R[..., [0, 2]], **N0)
    for y0, y1, a0, a1 in ((15.35, 16.2, 0, 360), (18.65, 19.3, 0, 360), (16.2, 18.65, -108, 119.5), (11.2, 14.6, 243, 458), (11.2, 11.95, 98.5, 242), (13.75, 14.6, 98.5, 242), (11.2, 14.6, 111.5, 190)):
        if a0 < 0:
            kflaeche(g, 'VGWand', a0 + 360, 360, y0, y1, innen=.30, nach_innen=True)
            a0 = 0
        kflaeche(g, 'VGWand', a0, a1, y0, y1, innen=.30, nach_innen=True)
    # Kernwand hinter den Tischen, Säulen, Pendelleuchten
    wk = Wand([(-110.5, 94.5), (-117.0, 99.5), (-113.0, 109.0)])
    g.rect(wk, 0, wk.L, 15.35, 19.3, 0, 'VIHolz', dy=1.5, **N0)
    g.rect(Wand(wk.p[::-1]), 0, wk.L, 15.35, 19.3, 0, 'VIHolz', dy=1.5, **N0)
    for t in (128, 156, 184, 212, 236):
        p = kpunkt(math.radians(t), 16.5, 1.5)
        stuetze(g, p[0], p[1], .16, 15.35, 19.3, 'VIHell', 12)
    rnd = random.Random(4)
    for t in range(124, 246, 13):
        for r in (3.0, 6.0):
            p = kpunkt(math.radians(t + (5 if r > 4 else 0)), 16.5, r)
            g.lathe('VIHell', p, [(.55, 16.08), (.56, 16.12), (.02, 16.125)], 14, **N0)
            stange(g, (p[0], 15.36, p[1]), (p[0], 16.09, p[1]), .04, 'VIStahl', 6)
            g.lathe('VGLicht', p, [(.17, 17.25), (.12, 17.55), (.02, 17.56)], 10, **N0)
            stange(g, (p[0], 17.5, p[1]), (p[0], 19.3, p[1]), .008, 'VIStahl', 3)
            for k in range(4):
                a = math.radians(90 * k + rnd.uniform(0, 60))
                stuhl(g, p[0] + .85 * math.cos(a), p[1] + .85 * math.sin(a), 15.36, a)
    for t in range(126, 246, 10):
        p = kpunkt(math.radians(t), 19, 1.0)
        g.lathe('VGLicht', p, [(.11, 19.28), (.02, 19.279)], 8, **N0)


def stuhl(g, x, z, y, blick, mat='VIHell'):
    """Sitzschale auf vier Beinen, Lehne auf der vom Tisch abgewandten Seite"""
    kasten(g, (x, z), .46, .46, y + .42, y + .47, math.degrees(blick), mat)
    c, s = math.cos(blick), math.sin(blick)
    kasten(g, (x + .22 * c, z + .22 * s), .04, .44, y + .45, y + .84, math.degrees(blick), mat)
    for u in (-.19, .19):
        for v in (-.19, .19):
            stange(g, (x + u * c - v * s, y, z + u * s + v * c), (x + u * c - v * s, y + .42, z + u * s + v * c), .013, 'VIStahl', 3)


# ---------------------------------------------------------------- Kapsel
# Profil in der Ebene x = -127 (z, y), gegen den Uhrzeigersinn vom Fuß der Nordkante
KAP = [(63.10, 11.38), (62.62, 11.72), (62.40, 12.25), (62.40, 22.30), (62.56, 22.85), (62.95, 23.32), (63.55, 23.66), (64.25, 23.83), (65.0, 23.84), (74.7, 23.02), (75.6, 22.72), (76.4, 22.18),
       (77.1, 21.35), (77.55, 20.4), (77.74, 19.4), (77.66, 18.45), (77.3, 17.35), (76.6, 16.05), (75.6, 14.5), (74.7, 13.35), (73.7, 12.35), (72.6, 11.58), (71.4, 11.05), (70.1, 10.86), (68.5, 10.92), (63.7, 11.28)]
XK0, XK1 = -127.0, -117.2


def zy_am(y):
    """z der Südflanke auf Höhe y"""
    P = [p for p in KAP[9:22]]
    ys, zs = [p[1] for p in P][::-1], [p[0] for p in P][::-1]
    return float(np.interp(y, ys, zs))


KFEN = ((16.3, 18.7, -124.6, -119.6, [-122.27]), (13.4, 14.45, -124.3, -119.5, []))


def _mit_kanten(P):
    """Profil mit zusätzlichen Punkten auf den Fensterhöhen der Südflanke, damit die Haut dort sauber endet"""
    Q = []
    for a, b in zip(P, P[1:] + P[:1]):
        Q.append(a)
        if a[0] > 72 and b[0] > 72 and b[1] < a[1]:
            for y in sorted((y for f in KFEN for y in f[:2] if b[1] + 1e-3 < y < a[1] - 1e-3), reverse=True):
                Q.append((a[0] + (b[0] - a[0]) * (a[1] - y) / (a[1] - b[1]), y))
    return Q


def kapsel(g):
    P = _mit_kanten(KAP) if not lmlib.GROB else (KAP[::2] if not lmlib.FLACH else [KAP[i] for i in (1, 3, 8, 9, 12, 14, 17, 20, 23)])
    n = len(P)
    K = np.array(P)
    # Stirn mit Fenstern: Streifen zwischen den Fensterhöhen, aus dem Vieleck geschnitten
    ops = [(66.47, 77.29, 16.30, 18.70), (66.43, 74.04, 13.38, 14.45)]
    w = Wand([(XK0, 62.40), (XK0, 77.74)])                     # s = z - 62,40
    zs = lambda y: (62.40 if 12.25 <= y <= 22.3 else float(np.interp(y, [11.28, 11.38, 11.72, 12.25], [63.7, 63.1, 62.62, 62.4])) if y < 12.25 else
                    float(np.interp(y, [22.3, 22.85, 23.32, 23.66, 23.83], [62.4, 62.56, 62.95, 63.55, 64.25])))
    lin = [(10.86, 13.38), (13.38, 14.45), (14.45, 16.30), (16.30, 18.70), (18.70, 23.84)]
    q = [(XK0, y, z) for z, y in P]
    if lmlib.GROB:
        g.poly('VKapsel', q, uv=[(z - 62.4, y - REIHEN_B[1]) for z, y in P], n=(-1, 0, 0), **N0)
        for z0, z1, y0, y1 in ops:
            g.rect(w, z0 - 62.4, z1 - 62.4, y0, y1, .02, 'VGlasGast', **N0)
    else:
        from lmlib import ear_clip
        for y0, y1 in lin:
            # Vieleck auf das Höhenband beschneiden
            Q = _band(P, y0, y1)
            op = [o for o in ops if abs(o[2] - y0) < 1e-6]
            stk = [Q] if not op else [_links(Q, op[0][0]), _rechts(Q, op[0][1] if op[0][1] < 77 else None, op[0])]
            for s_ in stk:
                if s_ is not None and len(s_) > 2:
                    g.poly('VKapsel', [(XK0, y, z) for z, y in s_], uv=[(z - 62.4 - 4.07, y - REIHEN_B[1]) for z, y in s_], n=(-1, 0, 0), **N0)
    # Mantel mit weichen Normalen
    m = 1 if lmlib.GROB else 3
    X = np.linspace(XK0, XK1, m + 1)
    e = np.roll(K, -1, 0) - K
    nf = np.stack([e[:, 1], -e[:, 0]], 1)
    nf /= np.linalg.norm(nf, axis=1)[:, None]
    mitte = np.array([69.5, 17.0])
    lauf = np.concatenate([[0], np.cumsum(np.hypot(e[:, 0], e[:, 1]))])
    for i in range(n):
        a, b = K[i], K[(i + 1) % n]
        f = nf[i] if nf[i] @ ((a + b) / 2 - mitte) > 0 else -nf[i]
        def weich_(j):
            v = nf[j] if nf[j] @ ((K[j] + K[(j + 1) % n]) / 2 - mitte) > 0 else -nf[j]
            return v
        na, nb = f + weich_(i - 1), f + weich_((i + 1) % n)
        na, nb = (na / np.linalg.norm(na) if f @ weich_(i - 1) > .55 else f), (nb / np.linalg.norm(nb) if f @ weich_((i + 1) % n) > .55 else f)
        oben = f[1] > .9 and abs(b[0] - a[0]) > 4
        off = [f_ for f_ in KFEN if not lmlib.GROB and min(a[0], b[0]) > 72 and f_[0] - 1e-3 <= min(a[1], b[1]) and max(a[1], b[1]) <= f_[1] + 1e-3]
        for X_ in ([X] if not off else [np.array([XK0, off[0][2]]), np.array([off[0][3], XK1])]):
            V = np.zeros((len(X_), 2, 3))
            N = np.zeros_like(V)
            U = np.zeros((len(X_), 2, 2))
            for j, (p, nn) in enumerate(((a, na), (b, nb))):
                V[:, j] = np.stack([X_, np.full(len(X_), p[1]), np.full(len(X_), p[0])], 1)
                N[:, j] = (0, nn[1], nn[0])
                U[:, j] = np.stack([X_ - XK0, np.full(len(X_), lauf[i + j])], 1)
            g.grid('VDachbahn' if oben else 'VKapsel', V, N, U, **N0)
    fenster_kapsel(g, w, ops)
    # Dachaufbau
    if not lmlib.FLACH:
        yd = 23.5
        kasten(g, (-124.4, 66.3), 1.7, 3.2, yd, yd + .75, 0, 'VBlende')
        kasten(g, (-122.3, 70.2), 1.1, 3.6, yd - .3, yd + .35, 0, 'VBlende')
    # Tragwerk: weißer Treppenkern, vier lotrechte und zwei geneigte Rohre
    sg = 6 if lmlib.GROB else 24
    g.lathe('VPutz', (-122.6, 65.1), [(1.75, y) for y in np.linspace(DECK, 11.6, 4)], sg, sq=(1.0, 1.25), **N0)
    for x, z in ((-125.0, 71.0), (-124.3, 64.1), (-119.0, 70.8)):
        stuetze(g, x, z, .17, DECK, 11.6, 'VWeiss', 5 if lmlib.GROB else 14)
    for x in (-125.1, -119.1):
        g.tube('VWeiss', [(x, DECK, 77.1), (x, 9.2, 76.0), (x, 13.9, 74.86)], .19, 5 if lmlib.GROB else 14, **N0)
        if not lmlib.GROB:
            g.lathe('VWeiss', (x, 77.1), [(.32, DECK), (.32, DECK + .04), (.02, DECK + .041)], 14, **N0)
    pavillon(g)


def _band(P, y0, y1):
    """Vieleck zwischen zwei Höhen (Sutherland-Hodgman)"""
    for grenze, s in ((y0, 1), (y1, -1)):
        Q = []
        for i in range(len(P)):
            a, b = P[i - 1], P[i]
            ia, ib = (a[1] - grenze) * s >= -1e-9, (b[1] - grenze) * s >= -1e-9
            if ia != ib:
                t = (grenze - a[1]) / (b[1] - a[1])
                Q.append((a[0] + (b[0] - a[0]) * t, grenze))
            if ib:
                Q.append(b)
        P = [q for i, q in enumerate(Q) if i == 0 or math.hypot(q[0] - Q[i - 1][0], q[1] - Q[i - 1][1]) > 1e-6]
    return P


def _links(P, z):
    return [(min(a, z), y) for a, y in P] if P else None


def _rechts(P, z, o):
    """Rest rechts der Öffnung; beim oberen Band folgt die Scheibe der Rundung bis auf einen schmalen Rahmen"""
    y0, y1 = o[2], o[3]
    if z is None or z > 76.5:
        return [(zy_am(y0) - .42, y0), (zy_am(y0), y0), (zy_am((y0 + y1) / 2), (y0 + y1) / 2), (zy_am(y1), y1), (zy_am(y1) - .42, y1)]
    Q = [(max(a, z), y) for a, y in P]
    R = []
    for q in Q:
        if not R or math.hypot(q[0] - R[-1][0], q[1] - R[-1][1]) > 1e-6:
            R.append(q)
    return R


def fenster_kapsel(g, w, ops):
    if lmlib.GROB:
        for y0, y1, x0, x1 in ((16.3, 18.7, -124.6, -119.6), (13.4, 14.45, -124.3, -119.5)):
            z0, z1 = zy_am(y0) + .03, zy_am(y1) + .03
            g.poly('VGlasGast', [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], n=(0, .0, 1.0), **N0)
        return
    # Stirn: ebene Scheiben mit Pfosten
    for (z0, z1, y0, y1), T in zip(ops, ([67.88, 70.25, 74.30], [67.8, 70.15])):
        K = [z0] + T + [min(z1, zy_am(y0) - .42)]
        leibung(g, w, z0 - 62.4, K[-1] - 62.4, y0, y1, -.16, 0, 'VRahmen', 'lrtb' if z1 < 76 else 'ltb', **N0)
        for a, b in zip(K[:-1], K[1:]):
            g.scheibe_klar(w, a - 62.4 + .03, b - 62.4 - .03, y0 + .03, y1 - .03, -.10, WEST)
        if z1 > 76:                                            # schräger Zwickel zur Rundung
            a, b0, b1 = K[-1], zy_am(y0) - .42, zy_am(y1) - .42
            vor, g.grp = g.grp, 'glas'
            V = np.array([(XK0 + .1, y0, a), (XK0 + .1, y1, b1), (XK0 + .1, y1, a)])
            g.add('GlasKlar', V, np.tile([-1.0, 0, 0], (3, 1)), np.array([(0, 0), (.6, 2.4), (0, 2.4)]) + [64.0 * 9, 64.0 * WEST], [(0, 1, 2)], age=.2, ash=.2)
            g.grp = vor
        for s in K:
            g.box(w, s - 62.4 - .035, s - 62.4 + .035, y0, y1, -.14, -.03, 'VRahmen', faces='flr', **N0)
        for y in (y0 + .03, y1 - .03):
            g.box(w, z0 - 62.4, K[-1] - 62.4, y - .035, y + .035, -.14, -.03, 'VRahmen', faces='ftb', **N0)
    # Südflanke: ebene Scheiben in der Sehne der gewölbten Haut, der Raum liegt dahinter im Shader
    for y0, y1, x0, x1, T in KFEN:
        z0, z1 = zy_am(y0), zy_am(y1)
        v = np.array([0, y1 - y0, z1 - z0])
        nr = np.array([0, -(z1 - z0), y1 - y0]) / math.hypot(y1 - y0, z1 - z0)
        for (a, b) in zip([x0] + T, T + [x1]):
            P = np.array([(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)]) - nr * .04
            br, ho = b - a, float(np.linalg.norm(v))
            kn = int(abs(a) * 7) % 128
            g.add('GlasHaus', P, np.tile(nr, (4, 1)), np.array([(-br / 2, 0), (br / 2, 0), (br / 2, ho), (-br / 2, ho)]) + [64.0 * kn, 0], [(0, 1, 2), (0, 2, 3)], age=min(1, ho / 12), ash=min(1, br / 8))
        bo = [(zy_am(y), y) for y in np.linspace(y0, y1, 7)]
        for a, n_ in ((x0, 1.0), (x1, -1.0)):
            g.poly('VRahmen', [(a, y, z) for z, y in bo] + [(a, y1 - nr[1] * .06, z1 - nr[2] * .06), (a, y0 - nr[1] * .06, z0 - nr[2] * .06)], n=(n_, 0, 0), **N0)
        for a in [x0] + T + [x1]:
            stange(g, (a, y0, z0), (a, y1, z1), .05, 'VRahmen', 6)
        for y, z in ((y0, z0), (y1, z1)):
            stange(g, (x0, y, z), (x1, y, z), .055, 'VRahmen', 6)
    # Räume hinter der Stirn
    for y0, y1 in ((12.7, 15.0), (15.6, 19.6)):
        z1 = min(76.0, zy_am(y0) - .3)
        flaeche(g, 'VIParkett', XK0 + .2, -121.5, 63.0, z1, y0, True, 3.0)
        flaeche(g, 'VGDecke', XK0 + .2, -121.5, 63.0, min(77.3, zy_am(y1)) - .2, y1, False, 3.0)
        g.rect(Wand([(-121.5, 63.0), (-121.5, z1 + .8)]), 0, z1 + .8 - 63.0, y0, y1, 0, 'VGWand', **N0)
        g.rect(Wand([(XK0 + .2, 63.0), (-121.5, 63.0)]), 0, 5.3, y0, y1, 0, 'VGWand', **N0)
        for z in (65.5, 68.4, 71.3, 74.0):
            flaeche(g, 'VGLicht', -124.6, -124.0, z - .12, z + .12, y1 - .02, False, 9)
        for z in (66.8, 69.9, 72.9):
            if z < z1 - 1.5:
                quader(g, 'VIHell', -125.6, -124.6, z, z + 1.6, y0 + .70, y0 + .75, unten=True)
                quader(g, 'VIStahl', -125.2, -125.0, z + .7, z + .9, y0, y0 + .70)
                stuhl(g, -123.9, z + .8, y0, 0.0)


def pavillon(g):
    """mattierter Glaskasten der Bar unter der Kapsel"""
    P = [(-125.7, 63.2), (-125.7, 68.1), (-122.3, 68.75), (-118.1, 67.6)]
    y1 = 7.85
    for a, b in zip(P[:-1], P[1:]):
        w = Wand([a, b])
        if w.at(np.array([.1]))[1][0] @ (np.array(a) - [-120.5, 65.0]) < 0:
            w = Wand([b, a])
        n = 1 if lmlib.GROB else max(2, int(round(w.L / 1.35)))
        for i in range(n):
            g.rect(w, w.L * i / n + .015, w.L * (i + 1) / n - .015, DECK + .06, y1 - .06, 0, 'VMatt', **N0)
        if not lmlib.GROB:
            for i in range(n + 1):
                s = w.L * i / n
                g.box(w, max(0, s - .02), min(w.L, s + .02), DECK, y1, -.06, .02, 'VRahmen', faces='flr', **N0)
            for y in (DECK + .04, DECK + 1.6, y1 - .03):
                g.box(w, 0, w.L, y - .025, y + .025, -.05, .025, 'VRahmen', faces='ftb', **N0)
    g.poly('VBlech', [(x, y1, z) for x, z in P + [(-118.1, 63.2)]], n=(0, 1, 0), **N0)


# ---------------------------------------------------------------- Halle
def halle(g):
    y = DECK + .02
    for x0, x1, z0, z1 in ((XG + .1, -98.5, HN + .3, 93.7), (-98.5, -60.6, HN + .3, 103.4), (-108.0, -98.5, 93.7, 110.0)):
        flaeche(g, 'VIStein', x0, x1, z0, z1, y, True, 3.0)
    # Galerien auf der Nord- und Ostseite: Decken mit weißer Stirn, Glasbrüstung, dahinter helle Rückwand mit Türen und Leuchten
    for yb in BODEN_B[1:] + [21.4]:
        boden(g, XG + .3, -60.6, HN + .3, 57.4, yb, dick=.55, mat='VIParkett', unter='VIDecke', rand='VIWand', weite=3.0)
        boden(g, -66.6, -60.6, 57.4, 103.4, yb, dick=.55, mat='VIParkett', unter='VIDecke', rand='VIWand', weite=3.0)
        for w in (Wand([(XG + .4, 57.35), (-66.6, 57.35)]), Wand([(-66.55, 57.4), (-66.55, 103.3)])):
            n = int(w.L / 2.4)
            for i in range(n):
                g.scheibe_klar(w, w.L * i / n + .02, w.L * (i + 1) / n - .02, yb + .05, yb + 1.02, 0, SUED)
            a, b = w.xz(0), w.xz(w.L)
            stange(g, (a[0], yb + 1.06, a[1]), (b[0], yb + 1.06, b[1]), .025, 'VIStahl', 6)
    g.rect(Wand([(XG + .1, HN + .3), (-60.6, HN + .3)]), 0, 57.3, DECK, YG, 0, 'VIWand', dy=2.7, **N0)
    g.rect(Wand([(-60.6, HN + .3), (-60.6, 120.0)]), 0, 68.3, DECK, YG, 0, 'VIWand', dy=2.7, **N0)
    for yb in [DECK] + BODEN_B[1:] + [21.4]:
        for x in rasten(-114.0, -66.0, 6.0):
            flaeche(g, 'VILicht', x - 1.2, x + 1.2, 54.2, 54.36, min(yb + 4.9, YG - .02) if yb > 5 and yb < 20 else (9.80 if yb < 5 else YG - .02), False, 9)
        for x in rasten(-112.0, -70.0, 8.4):
            g.box(Wand([(x, HN + .3), (x + 2.4, HN + .3)]), 0, 2.4, yb + .02, yb + 2.5, 0, .03, 'VIDunkel', faces='flrt', **N0)
    for x in (-108.0, -96.0, -84.0, -72.0):
        for z in (59.6, 71.6, 83.6, 95.6):
            if math.hypot(x + 90.5, z - 79.5) > 7.5 and math.hypot(x - TURM[0], z - TURM[1]) > 16.5 and not (x < -106 and z > 90):
                stuetze(g, x, z, .32, y, YG, 'VIHell', 18)
    # weiße Kugel, runder Aufzugskern, Freitreppe zur ersten Galerie
    k = (-90.5, 79.5)
    T = np.linspace(-1.12, math.pi / 2, 15)
    g.lathe('VKugel', k, [(max(.02, 5.9 * math.cos(t)), y + 5.3 + 5.9 * math.sin(t)) for t in T], 40, **N0)
    g.lathe('VIHell', k, [(2.75, y), (2.75, y + .14), (2.5, y + .16)], 40, **N0)
    g.lathe('VIWand', (-104.5, 66.0), [(1.75, q) for q in np.linspace(y, YG, 12)], 28, **N0)
    treppe(g, (-99.0, 67.4), (-99.0, 57.4), 2.4, y, 10.38, dick=.35, stufe='VIHolz', wange='VIHolz')
    # Empfangstheken, Ausstellungspodeste
    for x, z, a, b, gr in ((-110.0, 80.5, 5.5, 1.1, 90), (-101.5, 104.0, 4.4, 1.0, 20), (-76.0, 68.0, 6.0, 1.2, 0)):
        kasten(g, (x, z), a, b, y, y + 1.08, gr, 'VIHolz', 'VIHell')
    for x, z in PODESTE:
        g.lathe('VIHell', (x, z), [(3.1, y), (3.1, y + .16), (.02, y + .161)], 40, **N0)
    # Leuchten in der Decke, Traversen
    for x in rasten(-115.0, -64.0, 4.2):
        for z in rasten(60.0, 101.0, 4.2):
            if math.hypot(x - TURM[0], z - TURM[1]) > 16.2:
                flaeche(g, 'VILicht', x - .16, x + .16, z - .16, z + .16, YG - .02, False, 9)
    for z in (66.0, 88.0):
        for dy, dz in ((0, 0), (-.35, .2), (-.35, -.2)):
            stange(g, (-112.0, 21.6 + dy, z + dz), (-68.0, 21.6 + dy, z + dz), .03, 'VIStahl', 4)
        for i in range(30):
            x = -111.0 + 1.44 * i
            stange(g, (x, 21.6, z), (x + .7, 21.25, z + (.2 if i % 2 else -.2)), .015, 'VIStahl', 3)


PODESTE = [(-112.8, 74.6), (-103.6, 86.6)]


def verbindung(g):
    """niedriger Bau zwischen Turm und Südflügel: Flachdach auf einem mattierten Glasband, davor der weiße Mast"""
    y1 = 10.42
    A, B = (-73.9, 131.0), (-60.5, 129.95)
    P = [A, B, (-60.5, 120.0), (-68.0, 120.0)]
    g.poly('VPlatte', [(x, y1, z) for x, z in P], n=(0, 1, 0), age=.4, ash=0)
    w = Wand([A, B])
    g.rect(w, 0, w.L, y1 - .28, y1 + .06, .05, 'VKante', **N0)
    if lmlib.GROB:
        g.rect(w, 0, w.L, DECK, y1 - .28, 0, 'VMatt', **N0)
    else:
        n = 9
        for i in range(n):
            a, b = w.L * i / n, w.L * (i + 1) / n
            g.rect(w, a + .03, b - .03, DECK + .10, 7.55, -.02, 'VMatt', **N0)
            g.scheibe_klar(w, a + .03, b - .03, 7.68, y1 - .3, -.02, SUED)
            g.box(w, max(0, a - .035), a + .035, DECK, y1 - .28, -.10, .02, 'VRahmen', faces='flr', **N0)
        g.box(w, 0, w.L, 7.55, 7.68, -.1, .03, 'VRahmen', faces='ftb', **N0)
        flaeche(g, 'VIParkett', -72.0, -60.6, 121.0, 129.8, 7.6, True, 3.0)
        flaeche(g, 'VIDecke', -72.0, -60.6, 121.0, 129.8, y1 - .3, False, 3.0)
    g.box(Wand([(-74.35, 132.0), (-73.45, 132.0)]), 0, .9, DECK, y1 + .15, -.5, 0, 'VWeiss', faces='flrt', **N0)
    ww = Wand([(-73.45, 131.5), (-74.35, 131.5)])
    g.rect(ww, 0, .9, DECK, y1 + .15, 0, 'VWeiss', **N0)


def bau():
    g = Geo()
    dach(g)
    front(g)
    kegel(g)
    kapsel(g)
    for x, z in STUETZEN:
        t = max(0.0, XG - x) if z < 100 else max(0.0, z - (ZD - 4.4))
        stuetze(g, x, z, .30, DECK, YG + .30 + .30 * t, 'VWeiss', 5 if lmlib.GROB else 18)
        if not lmlib.GROB:
            g.lathe('VWeiss', (x, z), [(.46, DECK), (.46, DECK + .05), (.30, DECK + .055)], 18, **N0)
    if not lmlib.GROB:
        halle(g)
    verbindung(g)
    # Physik
    A = np.linspace(0, 2 * math.pi, 25)[:-1]
    fuss, kopf = [tuple(kpunkt(t, KY0)) for t in A], [tuple(kpunkt(t, KY1)) for t in A]
    g.band(fuss, DECK - .2, kopf, KY1)
    g.boden(kopf, KY1 - .1)
    def wand_(a, b, y0, y1):
        q = [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]
        g.col.extend([q[0], q[1], q[2], q[0], q[2], q[3]])
    wand_((XG, VS_), (XG, 93.7), DECK - .2, YG)
    wand_((-108.4, 109.5), (-97.1, 113.8), DECK - .2, YG)
    wand_((-73.9, 131.0), (-60.5, 129.95), DECK - .2, 10.4)
    g.boden(dachkante(), DO)
    g.boden([(XD, 57.5), (XD, ZD), (-96.6, ZD), (-97.4, ZD - 4.4), (XG, ZD - 4.4), (XG, 57.5)], 25.4)
    g.kol([(XK0, 62.4), (XK1, 62.4), (XK1, 77.7), (XK0, 77.7)][::-1], 11.6, 23.4)
    g.boden([(XK0, 62.4), (XK1, 62.4), (XK1, 73.0), (XK0, 73.0)], 11.2)
    g.kol([(-124.7, 63.2), (-120.6, 63.2), (-120.6, 67.4), (-124.7, 67.4)][::-1], DECK - .2, 11.4)
    g.kol([(-125.7, 63.2), (-118.1, 63.2), (-118.1, 67.6), (-122.3, 68.75), (-125.7, 68.1)][::-1], DECK - .2, 7.85)
    for x, z in STUETZEN + [(-125.0, 71.0), (-124.3, 64.1), (-119.0, 70.8), (-125.1, 77.0), (-119.1, 77.0)]:
        r = .3
        g.kol([(x - r, z - r), (x + r, z - r), (x + r, z + r), (x - r, z + r)][::-1], DECK - .2, 11.0)
    g.kol([(DREH[0] + 1.65 * math.cos(t), DREH[1] + 1.65 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)[:-1]][::-1], DECK - .2, 7.8)
    return an_ort(g, MITTE)


def strahler():
    L = []
    for x in rasten(-112.0, -70.0, 8.4):
        for z in rasten(63.0, 97.0, 8.5):
            if math.hypot(x - TURM[0], z - TURM[1]) > 17:
                L.append(((x, 20.5, z), 700.0))
        for yb in (9.3, 14.9, 20.4, 24.0):
            L.append(((x, yb, 54.6), 90.0))
    for z in rasten(62.0, 100.0, 9.5):
        for yb in (9.3, 14.9, 20.4, 24.0):
            L.append(((-63.4, yb, z), 90.0))
    # Restaurant warm und kräftig, Büro und Kapsel
    for t in range(126, 250, 22):
        for y, w, r in ((18.6, 120.0, 3.2), (14.1, 60.0, 2.6)):
            p = kpunkt(math.radians(t), 16.5, r)
            L.append(((p[0], y, p[1]), w))
    for z in (65.6, 69.6, 73.4):
        L += [((-124.2, 19.1, z), 70.0), ((-124.2, 14.7, min(z, 72.2)), 45.0)]
    # Bodenstrahler vor Kegel und Kapsel, Lichter in der Untersicht
    for t in (112, 140, 168, 196, 224):
        e, m = kpunkt(math.radians(t), KY0), np.array(K_FUSS['c'])
        p = e + (e - m) / np.linalg.norm(e - m) * 3.0
        L.append(((p[0], DECK + .4, p[1]), 520.0))
    for z in (66.0, 74.0):
        L.append(((-129.4, DECK + .4, z), 380.0))
    for z in (81.0, 87.5):
        L.append(((-120.4, 24.2, z), 260.0))
    for x in (-112.0, -104.0):
        L.append(((x, 24.2, 117.6), 260.0))
    return lampen_ort(L, MITTE)
