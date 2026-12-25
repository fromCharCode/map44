"""Ausstattung des Lustgartens: Fontänenbecken, weiße Parkbänke und Kübelpflanzen vor den Palais.
Rahmen: Beckenmitte, Achsen wie die Karte (x Ost, z Süd).
Das Becken ist ein Vierpass mit vier rechtwinkligen Spitzen. Der Umriss der Karte (OSM 297553211) geht darin auf wenige Zentimeter auf:
vier Halbkreise mit 4,14 m Radius, 7,96 m von der Mitte, das Ganze um 2 Grad gedreht (Abstand zur Karte im Mittel 5 cm). Im Luftbild des GeoSN dieselbe Form.
Höhen aus dem DOM1: Rasen 3,2 bis 3,3, Fassung 3,4, Strahl bis 8,3. Bänke: Lage aus der Karte, Bauart und Farbe nach Fotos.
Vor dem Wasserpalais stehen Palmen (Foto 2024), vor dem Bergpalais Orangenbäume, vor dem Neuen Palais Palmen (Foto 2010).
Angenommen: Wasserstand (das Luftbild zeigt das Becken leer), genaue Plätze der Palmenkübel (nach Sommerfotos geschätzt). Orangenbäume: Lage und Größe aus dem Südfoto des Bergpalais gemessen"""
from pillib import *
from pk_palmen import wedel

MX, MZ = 9733.3, 4776.85
INFO = info('pk_garten.glb', 'Fontänenbecken, Bänke und Kübelpflanzen im Lustgarten Pillnitz', x=MX, z=MZ, yaw=0.0, boden=3.1, flut=.3)
DREH, RL, ML, SP = -2.0, 4.142, 7.958, 11.25                        # Drehung, Radius und Abstand der Bögen, Spitze
Y0, YR, YW, YB = 2.55, 3.50, 3.29, 2.93                          # Fuß der Fassung, Oberkante, Wasser, Beckenboden
BREITE = .46

# Bänke der Karte im Lustgarten [x, z, Geländehöhe] und der Punkt, auf den sie blicken
BAENKE = [
    ((9731.6, 4718.0), [(9734.86, 4718.38, 3.04), (9734.16, 4715.45, 3.04), (9730.89, 4713.44, 3.04), (9727.48, 4714.79, 3.03)]),
    ((9676.0, 4776.6), [(9673.58, 4780.79, 3.06), (9670.88, 4779.05, 3.07), (9672.27, 4774.01, 3.07), (9670.36, 4776.32, 3.06)]),
    ((9785.8, 4775.6), [(9786.66, 4771.17, 3.00), (9791.20, 4775.26, 2.97), (9789.66, 4771.78, 2.95), (9790.03, 4778.44, 2.98)]),
    ((9735.0, 4830.6), [(9736.16, 4835.99, 2.97), (9731.94, 4835.17, 2.99), (9730.95, 4832.25, 2.96), (9739.02, 4833.69, 2.98)]),
    ((9772.9, 4814.0), [(9780.71, 4809.27, 2.90), (9777.36, 4806.39, 2.92), (9768.85, 4821.47, 2.91), (9765.61, 4818.05, 2.92)]),
    ((9654.4, 4702.0), [(9662.08, 4702.14, 3.15), (9655.94, 4709.95, 3.15), (9653.27, 4693.76, 3.11), (9646.39, 4701.34, 3.12)]),
    ((9697.0, 4712.0), [(9700.72, 4694.33, 3.07), (9687.39, 4697.05, 3.10), (9682.35, 4699.23, 3.10)]),
]
N = dict(age=0, ash=0)


def umriss():
    """Außenkante der Fassung, Umlauf wie die übrigen Grundrisse (von +z nach +x)"""
    P = []
    n = 4 if lmlib.FLACH else 8 if lmlib.GROB else 18
    for k in range(4):
        a = math.radians(90 * k + 45 - DREH)
        c = np.array([math.sin(a), math.cos(a)]) * ML
        for i in range(n + 1):
            t = a + math.radians(-90 + 180 * i / n)
            P.append(tuple(c + np.array([math.sin(t), math.cos(t)]) * RL))
        s = a + math.pi / 4
        P.append((math.sin(s) * SP, math.cos(s) * SP))
    return P


def becken(g):
    P = umriss()
    g.sweep('PiSandAlt', P, [(-.07, Y0), (-.07, YR - .15), (-.03, YR - .12), (.0, YR - .08), (.0, YR - .025), (-.03, YR), (-BREITE + .03, YR), (-BREITE, YR - .03), (-BREITE, YR - .11), (-BREITE + .06, YR - .14), (-BREITE + .06, YB)],
            closed=True, age=.55, ash=.2)
    I = schrumpfen(P, BREITE - .06)
    g.poly('PiMauerDunkel', [(x, YB, z) for x, z in I], n=(0, 1, 0), age=.6, ash=0)
    g.poly('PiTeich', [(x, YW, z) for x, z in I], n=(0, 1, 0), **N)
    # Man kann über die Fassung ins flache Wasser steigen
    A = schrumpfen(P, .02)
    g.band(A, Y0, A, YR)
    g.band(A, YR, I, YR)
    g.band(I, YR, I, YB)
    g.boden(I, YB)
    if not lmlib.GROB:
        g.lathe('PiMauerDunkel', (0, 0), [(.42, YB), (.40, YW - .04), (.24, YW + .06), (.10, YW + .09), (.07, YW + .20), (0, YW + .20)], 10, age=.6, ash=0)
    if lmlib.FLACH:
        return
    # Strahl schmal bis zur Spitze, das fallende Wasser breitet sich erst im unteren Drittel aus (Foto 2010). Eigene Gruppe, sie nimmt beim Backen kein Licht weg
    alt, g.grp = g.grp, 'glas'
    f, h = YW + .18, 8.30 - YW
    for prof, n in (([(.035, 0), (.045, .3), (.06, .6), (.07, .85), (.015, 1.02)], 7), ([(.05, 0), (.17, .15), (.24, .32), (.20, .55), (.12, .78), (.03, .97)], 9), ([(.07, 0), (.30, .10), (.56, .22), (.60, .32), (.46, .48), (.28, .68), (.10, .90)], 14)):
        g.lathe('PiFontaene', (0, 0), [(r, f + h * t * .96) for r, t in prof], n, **N)
    g.grp = alt


def schrumpfen(P, d):
    """Umriss um d nach innen, Ecken auf Gehrung"""
    P = np.array(P)
    v, n = np.roll(P, 1, 0), np.roll(P, -1, 0)
    a, b = P - v, n - P
    a, b = a / np.linalg.norm(a, axis=1, keepdims=True), b / np.linalg.norm(b, axis=1, keepdims=True)
    na, nb = np.stack([-a[:, 1], a[:, 0]], 1), np.stack([-b[:, 1], b[:, 0]], 1)
    m = (na + nb) / np.maximum(.35, 1 + (na * nb).sum(1, keepdims=True))
    innen = P - m * d
    return [tuple(q) for q in innen] if np.hypot(*innen.T).sum() < np.hypot(*P.T).sum() else [tuple(q) for q in P + m * d]


def schwertlilie(g, x, z, i):
    """aufrechter Schopf schmaler Blätter im flachen Wasser"""
    if lmlib.FLACH:
        return
    rng = np.random.default_rng(700 + i)
    n = 16 if lmlib.GROB else 84
    for k in range(n):
        a, r = rng.uniform(0, 2 * math.pi), .42 * math.sqrt(rng.uniform(0, 1))
        h, b, kipp = rng.uniform(.60, 1.20), rng.uniform(.010, .018) * (3 if lmlib.GROB else 1), rng.uniform(.10, .62)
        c, s = math.sin(a), math.cos(a)
        o = np.array([x + c * r, YW - .05, z + s * r])
        q = np.array([s, 0, -c])
        M = [o + np.array([c * kipp * t * t, h * t - .12 * kipp * t * t, s * kipp * t * t]) for t in (0, .5, .85, 1)]
        V = np.array([[m - q * b * w, m + q * b * w] for m, w in zip(M, (.8, 1, .6, .05))])
        nn = np.tile(np.array([c, .35, s]) / math.hypot(1, .35), (4, 2, 1))
        g.grid('PiBlattHell' if k % 3 else 'PiBlatt', V, nn, V[..., [0, 1]], **N)


def _bank(g):
    """weiß gestrichene Holzbank, 2 m lang, Blick nach +z"""
    M = 'PiRahmenHell'
    v, h = Wand([(-1.0, 0), (1.0, 0)]), None
    if lmlib.GROB:
        g.box(v, 0, 2, .38, .45, -.22, .27, M, faces='flrtb', **N)
        g.box(v, 0, 2, .52, .88, -.29, -.25, M, faces='flrtb', **N)
        if not lmlib.FLACH:
            for s in (.1, 1.9):
                g.box(v, s - .04, s + .04, 0, .40, -.24, .24, M, faces='flr', **N)
        return
    for d in (-.20, -.085, .03, .145):
        g.box(v, 0, 2, .425, .455, d, d + .095, M, **N)
    for y in (.53, .655, .78):
        g.box(v, 0, 2, y, y + .095, -.285, -.26, M, **N)
    for s in (.12, 1.0, 1.88):
        g.box(v, s - .03, s + .03, 0, .42, .17, .225, M, faces='flrb', **N)
        g.box(v, s - .03, s + .03, 0, .90, -.315, -.255, M, faces='flrtb', **N)
        g.box(v, s - .025, s + .025, .35, .425, -.26, .20, M, faces='lrb', **N)
        if s != 1.0:
            g.box(v, s - .035, s + .035, .64, .67, -.26, .24, M, **N)
            g.box(v, s - .025, s + .025, .42, .64, .17, .215, M, faces='flrb', **N)


def _fass(g, r, h):
    """Eichenkübel mit zwei Reifen, Erde obenauf"""
    n = 8 if lmlib.GROB else 16
    g.lathe('PiTuerBraun', (0, 0), [(r * .86, 0), (r, h), (r * .90, h), (r * .88, h - .06)], n, **N)
    g.lathe('PiStamm', (0, 0), [(r * .90, h - .06), (0, h - .02)], n, **N)
    if not lmlib.GROB:
        for t in (.18, .78):
            q = r * (.86 + .14 * t)
            g.lathe('PiBlech', (0, 0), [(q + .002, h * t), (q + .012, h * t + .005), (q + .013, h * t + .045), (q + .004, h * t + .05)], n, **N)


def fiederwedel(g, o, a, L, heb, mat, rng):
    """Wedel einer Dattelpalme: gebogene Mittelrippe, beiderseits schmale Fiederblätter, je Blatt ein Dreieck"""
    c, s = math.sin(a), math.cos(a)
    P = lambda t: np.array([o[0] + c * L * t * (1 - .18 * t), o[1] + L * (heb * t - (.55 + .45 * heb) * t * t), o[2] + s * L * t * (1 - .18 * t)])
    q = np.array([s, 0, -c])
    g.tube(mat, [tuple(P(t)) for t in (0, .35, .7, 1)], [.022, .016, .010, .004], 3, **N)
    V, NN = [], []
    m = 15
    for i in range(m):
        t = .14 + .86 * i / (m - 1)
        r = P(min(1, t + .02)) - P(t - .02)
        r /= np.linalg.norm(r)
        l = .46 * math.sin(math.pi * (.16 + .78 * t)) * L / 1.7
        for k in (-1, 1):
            d = q * k * .80 + r * .62 + np.array([0, .12 - .34 * t + rng.uniform(-.08, .08), 0])
            d /= np.linalg.norm(d)
            n = np.cross(d, r) * k
            n = n / np.linalg.norm(n) * (1 if n[1] > 0 else -1)
            b = P(t)
            V += [b - r * .028, b + r * .028, b + d * l]
            NN += [n] * 3
    V, NN = np.array(V), np.array(NN)
    g.add(mat, V, NN, V[:, [0, 2]], np.arange(len(V)).reshape(-1, 3), **N)


def _kuebelpalme(g):
    _fass(g, .62, .86)
    if lmlib.FLACH:
        g.lathe('PiBlatt', (0, 0), [(.1, .9), (1.4, 2.0), (1.2, 2.9), (0, 3.6)], 6, **N)
        return
    rng = np.random.default_rng(77)
    g.lathe('PiStamm', (0, 0), [(.24, .8), (.20, 1.2), (.25, 1.85)], 6 if lmlib.GROB else 9, **N)
    n = 13 if lmlib.GROB else 36
    for k in range(n):
        w, l, h, mat = k * 2.399 + rng.uniform(-.1, .1), rng.uniform(1.6, 2.05), .25 + 1.7 * k / n, 'PiBlatt' if k % 3 else 'PiBlattHell'
        if lmlib.GROB:
            wedel(g, (0, 1.82, 0), w, l, h, mat)
        else:
            fiederwedel(g, (0, 1.82, 0), w, l, h, mat, rng)


def _kugelbaum(g):
    """Orangenbaum als Hochstamm, Maße aus dem Südfoto des Bergpalais: Kübel 1,4 m breit und 0,8 m hoch, Krone 2,8 m breit, 4,1 m Gesamthöhe"""
    _fass(g, .70, .80)
    y, r, f = 2.95, 1.38, .80
    g.lathe('PiStamm', (0, 0), [(.10, .7), (.075, 1.4), (.06, y - .6)], 5 if lmlib.GROB else 7, **N)
    k = [(r * .74 * math.cos(t), y + r * f * .72 * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 5 if lmlib.GROB else 9)]
    g.lathe('PiBlatt', (0, 0), k, 7 if lmlib.GROB else 14, **N)
    if lmlib.GROB:
        return
    rng = np.random.default_rng(78)
    m = 1600
    for i in range(m):                                            # Laub steht als kleine Blätter über der unruhigen Krone
        t, h = i * 2.39996, 1 - 2 * (i + .5) / m
        n = np.array([math.cos(t) * math.sqrt(1 - h * h), h, math.sin(t) * math.sqrt(1 - h * h)])
        beule = 1 + .09 * math.sin(3 * t % 6.2832 + 2.1 * h) * math.cos(2.7 * h * 3 + 1.3)
        o = np.array([0, y, 0]) + n * r * beule * rng.uniform(.72, 1.05) * [1, f, 1]
        a = np.cross(n, rng.normal(size=3))
        a /= np.linalg.norm(a)
        b = np.cross(n, a) + n * rng.uniform(-.9, 1.1)
        b /= np.linalg.norm(b)
        P = [o - b * .11, o + a * .058, o + b * .11, o - a * .058]
        g.poly('PiBlatt' if i % 4 else 'PiBlattHell', [tuple(q) for q in P], n=tuple(n), **N)


def welt(rahmen, x, z):
    """Hausrahmen -> Rahmen dieses Modells"""
    x0, z0, yaw = rahmen
    a = math.radians(-yaw)
    return x0 + math.cos(a) * x - math.sin(a) * z - MX, z0 + math.sin(a) * x + math.cos(a) * z - MZ


def bau():
    g = Geo()
    becken(g)
    i = 0
    for k in range(4):                                            # je Bogen drei Schöpfe, Abstände aus dem Südfoto des Bergpalais
        a = math.radians(90 * k + 45 - DREH)
        for q in (-1, 0, 1):
            t, r = a + q * .90, 2.7 if q else 3.1
            schwertlilie(g, math.sin(a) * ML + math.sin(t) * r, math.cos(a) * ML + math.cos(t) * r, i)
            i += 1
    b = teil('gartenbank', _bank)
    for (zx, zz), L in BAENKE:
        for x, z, y in L:
            w = math.degrees(math.atan2(zx - x, zz - z))
            setze(g, b, x - MX, y - .02, z - MZ, w)
            u, v = np.array([math.cos(math.radians(w)), -math.sin(math.radians(w))]), np.array([math.sin(math.radians(w)), math.cos(math.radians(w))])
            m = np.array([x - MX, z - MZ])
            g.kol([tuple(m + u * s * .98 + v * d) for s, d in ((-1, .25), (1, .25), (1, -.3), (-1, -.3))], y - .1, y + .46)
    NP, BP, WP = (9795.97, 4835.66, -133.3713), (9792.50, 4711.20, -224.61), (9674.52, 4842.66, -41.6834)
    for art, r, L in ((teil('kuebelpalme', _kuebelpalme), .6, [(NP, q * x, z, 2.99) for q in (-1, 1) for x, z in ((15.6, 7.4), (22.5, 4.6))] + [(WP, q * x, -24.2, 3.02) for q in (-1, 1) for x in (14.5, 25.5)]),
                      (teil('kugelbaum', _kugelbaum), .68, [(BP, q * x, -24.0, 3.17) for q in (-1, 1) for x in (9.7, 17.6)])):
        for h, x, z, y in L:
            X, Z = welt(h, x, z)
            setze(g, art, X, y, Z, (x * 37) % 360)
            g.kol([(X + r * math.sin(t), Z + r * math.cos(t)) for t in np.arange(8) * math.pi / 4], y - .1, y + .62)
    return g


def strahler():
    return []
