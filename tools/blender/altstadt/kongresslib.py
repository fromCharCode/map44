"""Internationales Congress Center (Storch Ehlers Partner, 2004): gemeinsame Achsen, Höhen und Bauteile.

Zwei Achsensysteme greifen ineinander: (s, t) gehört zum Unterbau mit der geneigten Terrasse, s läuft vom Marienbrückenende zur Freitreppe,
t von der Elbkante (0) zur Straße (-58). (u, v) gehört zu Saalgeschoss, Büroriegel und Straßenstützen und ist um 1,5 Grad dagegen verdreht.
Dachkanten und Neigung der Terrasse aus dem Oberflächenmodell (1 m), Decken, Stützen, Glasfluchten und Fluchttreppen aus sieben eingemessenen Fotos,
Oberlichter und Solarfeld aus dem Luftbild.
"""
from jhlib import *
from jhlib import _r

WA, WT = math.radians(31.91), math.radians(33.4)
OU, OT = (35.31, -969.56), (76.92, -1003.6)
OX, OZ, OY = 96.0, -905.0, 0.0
WB, SF, DP, GP, RG, SG = 'BetonWeiss', 'SoffitHell', 'PaneelDunkel', 'PaneelGruen', 'RahmenGrau', 'StuetzeGrau'
MO = 2.53                                                          # Fassadenmodul
YH, YS = 16.60, 15.92                                              # Dach des Saalgeschosses: Oberkante, Untersicht
YB, YU, YK = 12.81, 12.27, 12.12                                   # Büroriegel: Fußboden, Plattenkante unten, Untersicht
YR, YV = 20.05, 19.30                                              # Dach des Riegels: Oberkante, Untersicht
SK, S0, TS, TE = 150.3, .1, -58.4, .4                              # Plattenrand: Treppenkante, Nordwesten, Straße, Elbe
TW, TG = -56.2, -3.7                                               # Glas- und Wandfluchten des Unterbaus
PD = .80                                                           # Dicke der Terrassenplatte


def H(u, v):
    return OU[0] + u * math.sin(WA) + v * math.cos(WA) - OX, OU[1] + u * math.cos(WA) - v * math.sin(WA) - OZ


def T(s, t):
    return OT[0] + s * math.sin(WT) + t * math.cos(WT) - OX, OT[1] + s * math.cos(WT) - t * math.sin(WT) - OZ


def uv_st(u, v):
    x, z = H(u, v)
    x, z = x + OX - OT[0], z + OZ - OT[1]
    return x * math.sin(WT) + z * math.cos(WT), x * math.cos(WT) - z * math.sin(WT)


def st_uv(s, t):
    x, z = T(s, t)
    x, z = x + OX - OU[0], z + OZ - OU[1]
    return x * math.sin(WA) + z * math.cos(WA), x * math.cos(WA) - z * math.sin(WA)


def yT(s):
    """Oberkante der Terrasse: fällt vom Nordwestende mit 4,4 Prozent bis zur Freitreppe"""
    return 11.02 - .04375 * np.minimum(s, SK)


# geschwungene Elbkante des Saalgeschossdachs (u, v), Glasflucht 1,85 m dahinter
_K = [(-2.45, 36.4), (4, 36.7), (9, 36.5), (14, 36.2), (19, 35.7), (24, 35.1), (29, 34.4), (34, 33.5), (39, 32.4), (44, 31.1), (49, 29.7), (54, 28.2), (59, 26.7), (64, 25.2),
      (69, 23.8), (74, 22.6), (79, 21.5), (84, 20.5), (89, 19.7), (94, 19.1), (99, 18.6), (104, 18.3), (109, 18.2), (114, 18.2), (119, 18.35), (124, 18.65), (129, 19.1),
      (134, 19.7), (139, 20.4), (144, 21.3), (149, 22.35), (154, 23.5), (159, 24.75), (164, 26.1), (169, 27.5), (172.5, 28.5)]
_ku, _kv = np.array([p[0] for p in _K]), np.array([p[1] for p in _K])


def kante(u):
    """weiche Kurve durch die Messpunkte (kubisch nach Catmull-Rom)"""
    u = float(u)
    i = int(np.clip(np.searchsorted(_ku, u) - 1, 0, len(_ku) - 2))
    h = _ku[i + 1] - _ku[i]
    m = np.gradient(_kv, _ku)
    x = (u - _ku[i]) / h
    return float((2 * x ** 3 - 3 * x * x + 1) * _kv[i] + (x ** 3 - 2 * x * x + x) * h * m[i] + (3 * x * x - 2 * x ** 3) * _kv[i + 1] + (x ** 3 - x * x) * h * m[i + 1])


UA, UE, VS = -.60, 139.70, .80                                     # Saalgeschoss: Nordwest-, Südost- und Straßenflucht
glasv = lambda u: kante(u) - 1.85


def netzflaeche(g, mat, P, oben=True, **k):
    """Fläche aus einem Punktraster P[i][j] = (x, y, z), Normale nach oben oder unten; UV in Metern der Gebäudeachsen"""
    V = np.array(P, float)
    a, b = V[-1, 0] - V[0, 0], V[0, -1] - V[0, 0]
    n = np.cross(a, b)
    n = n / np.linalg.norm(n)
    if (n[1] > 0) != oben:
        n = -n
    c, s = math.cos(WT), math.sin(WT)
    U = np.stack([V[..., 0] * s + V[..., 2] * c, V[..., 0] * c - V[..., 2] * s], -1)
    g.grid(mat, V, np.broadcast_to(n, V.shape).copy(), U, **(k or N0))


def teile(a, b, w):
    n = max(1, int(math.ceil((b - a) / (w * (3 if lmlib.GROB else 1)) - 1e-6)))
    return [a + (b - a) * i / n for i in range(n + 1)]


def randteile(a, b, w, r=.35):
    """Teilung mit schmalen Randstreifen, damit die gebackene Verschattung am Rand bleibt"""
    if lmlib.GROB or b - a < 4 * r:
        return [a, b] if b - a < 3 * w else teile(a, b, w)
    return [a] + teile(a + r, b - r, w) + [b]


def scheibe_(g, w, a, b, y0, y1, d, raum=6, y2=None):
    """eine Scheibe mit Raum dahinter; y2 = Oberkante am Ende b, wenn sie schräg läuft"""
    y2 = y1 if y2 is None else y2
    if b - a < .05 or min(y1, y2) - y0 < .05:
        return
    g.raum = raum
    g.between(w, np.array([a, b]), np.array([y0, y0]), np.array([y1, y2]), d, 'GlasHaus', **N0)
    g.raum = 0


def pfosten_(g, w, s, y0, y1, d, br=.06, tief=.10, mat=RG):
    if y1 - y0 > .05:
        g.box(w, s - br / 2, s + br / 2, y0, y1, d, d + tief, mat, faces='flr', **N0)


def riegel_(g, w, s0, s1, y, d, hoch=.06, tief=.08, mat=RG):
    g.box(w, s0, s1, y - hoch / 2, y + hoch / 2, d, d + tief, mat, faces='ftblr', **N0)


def gelaender(g, w, s0, s1, y, d=0.0, hoch=1.05, y1=None, weit=1.27, mat='EisenHell'):
    """Stabgeländer: Pfosten, Ober- und Untergurt, senkrechte Flachstäbe nur in der Nahstufe; y1 = Höhe am Ende"""
    f = y if callable(y) else (lambda s: y + ((y if y1 is None else y1) - y) * (s - s0) / max(1e-6, s1 - s0))
    n = max(1, round((s1 - s0) / weit))
    X = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    if not lmlib.GROB:
        for s in X:
            q = _r(w, s, f(s), d)
            g.tube(mat, [(q[0], q[1] - .12, q[2]), (q[0], q[1] + hoch, q[2])], .022, 4, **N0)
    Z = X if callable(y) else [s0, s1]
    for h, r in ((hoch, .028), (.10, .016)):
        if h < .2 and lmlib.GROB:
            continue
        g.tube(mat, [_r(w, s, f(s) + h, d) for s in Z], r, 4 if lmlib.GROB else 6, **N0)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    m = max(1, round((s1 - s0) / .125))
    S = np.array([s0 + (s1 - s0) * (i + .5) / m for i in range(m)])
    F = np.array([f(s) for s in S])
    b = .010
    # Prisma mit drei Seiten je Stab, alle Stäbe in einem Netz
    ds, dd = np.array([-b, b, 0.0]), np.array([b * .6, b * .6, -b])
    for i in range(3):
        j = (i + 1) % 3
        ss = np.stack([S + ds[i], S + ds[i], S + ds[j], S + ds[j]], 1)
        yy = np.stack([F + .10, F + hoch, F + hoch, F + .10], 1)
        D = np.stack([np.full(m, d + dd[i]), np.full(m, d + dd[i]), np.full(m, d + dd[j]), np.full(m, d + dd[j])], 1)
        nn = np.array([dd[j] - dd[i], 0, ds[i] - ds[j]])
        nn = nn / np.linalg.norm(nn)
        if nn[0] * (ds[i] + ds[j]) + nn[2] * (dd[i] + dd[j]) < 0:
            nn = -nn
        V, N = w.map(ss, yy, D, np.broadcast_to(nn, ss.shape + (3,)).copy())
        V, N = V.reshape(-1, 3), N.reshape(-1, 3)
        q = np.arange(m) * 4
        F_ = np.concatenate([np.stack([q, q + 1, q + 2], 1), np.stack([q, q + 2, q + 3], 1)])
        g.add(mat, V, N, np.stack([ss.ravel(), yy.ravel()], 1), F_, **N0)
    g.grp = vor


def glaswand(g, w, X, yu, yo, d=0.0, baender=(), art=None, tief=.10, br=.055, raum=6, quer=(), mat=RG):
    """Pfosten-Riegel-Fassade: X = Pfostenlagen, yu/yo Funktionen von s oder Zahlen, baender = Höhen auskragender Lichtlenker, quer = Riegelhöhen,
    art(i, s) -> Werkstoff statt Glas oder None"""
    fu = yu if callable(yu) else (lambda s: yu)
    fo = yo if callable(yo) else (lambda s: yo)
    for i, (a, b) in enumerate(zip(X, X[1:])):
        m = (a + b) / 2
        st = art(i, m) if art else None
        u, o = fu(m), fo(m)
        if st:
            g.between(w, np.array([a, b]), np.array([fu(a), fu(b)]), np.array([fo(a), fo(b)]), d, st, **N0)
        else:
            scheibe_(g, w, a, b, min(fu(a), fu(b)), fo(a), d, raum, fo(b))
    if lmlib.FLACH:
        return
    for s in X:
        pfosten_(g, w, s, fu(s), fo(s), d, br, tief, mat)
    for y in quer:
        for a, b in _bereiche(w, X, fu, fo, y):
            riegel_(g, w, a, b, y, d, .055, tief, mat)
    for y in baender:
        for a, b in _bereiche(w, X, fu, fo, y):
            zugleiste(g, 'AluDunkel', w, a, b, d, [(0, y - .05), (.36, y - .035), (.36, y + .035), (0, y + .05)], True, **N0)
    for f, h in ((fu, .05), (fo, -.05)):
        for a, b in zip(X, X[1:]):
            g.between(w, np.array([a, b]), np.array([f(a), f(b)]) - (0 if h > 0 else .10), np.array([f(a), f(b)]) + (.10 if h > 0 else 0), d + tief * .8, mat, **N0)


def _bereiche(w, X, fu, fo, y):
    """zusammenhängende Strecken, auf denen die Höhe y frei in der Wand liegt"""
    L, a = [], None
    for s in X:
        gut = fu(s) + .35 < y < fo(s) - .35
        if gut and a is None:
            a = s
        if not gut and a is not None:
            if vor > a:
                L.append((a, vor))
            a = None
        vor = s
    if a is not None and X[-1] > a:
        L.append((a, X[-1]))
    return L


def doppeltuer(g, w, s, y, d, br=1.9, h=2.25, mat='AluHell', hell=False):
    """zweiflüglige Glastür in hellem Rahmen"""
    if hell:
        g.rect(w, s - br / 2, s + br / 2, y, y + h, d + .045, GP, **N0)
    else:
        scheibe_(g, w, s - br / 2, s + br / 2, y, y + h, d + .045, 2)
    if lmlib.FLACH:
        return
    for x in (-br / 2, 0, br / 2):
        pfosten_(g, w, s + x, y, y + h, d + .04, .075, .06, mat)
    for h_ in (.05, h - .04):
        riegel_(g, w, s - br / 2, s + br / 2, y + h_, d + .04, .09, .06, mat)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for x in (-.12, .12):
        g.tube('Edelstahl', [_r(w, s + x, y + .75, d + .15), _r(w, s + x, y + 1.55, d + .15)], .014, 5, **N0)
    g.grp = vor


def stuetze(g, fuss, kopf, r=.235, mat=SG, n=14):
    """Stahlrundstütze, lotrecht oder geneigt"""
    n = 8 if lmlib.GROB else n
    a, b = np.array(fuss, float), np.array(kopf, float)
    m = 1 if lmlib.GROB else 4
    g.tube(mat, [tuple(a + (b - a) * i / m) for i in range(m + 1)], r, n, **N0)


def fussringe(g, x, z, y, r=.235):
    """Anfahrschutz der Stützen am Lieferhof: drei Stahlringe auf Abstandhaltern"""
    if lmlib.GROB:
        return
    for h in (.30, .72, 1.14):
        g.lathe('EisenHell', (x, z), [(r + .02, y + h - .09), (r + .11, y + h - .07), (r + .11, y + h + .07), (r + .02, y + h + .09)], 14, **N0)
