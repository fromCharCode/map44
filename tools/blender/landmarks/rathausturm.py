"""Turm des Neuen Rathauses Dresden, Karl Roth 1910. Achteckradien nach LoD2, Höhen nach der amtlichen Befliegung und einem Foto vom
Kreuzkirchturm, dessen Kamera an sieben Höhen des Turms und drei Dachfirsten davor und dahinter eingemessen ist (Rest unter 0,6 m).

Der Turm steht im Block; das Modell reicht vom Hof bis zum Goldenen Mann und ersetzt nur die Turmteile des LoD2-Gebäudes.
"""
import math
import numpy as np
import reiter
from figuren import V3, ell, kapsel, rot_x, rot_y, smax, smin
from figuren_fein import falte, hand, kopf, leib, straehne
from lmlib import *

INFO = {"file": "rathausturm.glb", "x": 745.9, "z": 280.25, "yaw": 15.5, "teilhoehe": 44.0, "zelle": 60.0,
        "notes": "Rathausturm: Radien nach LoD2, Höhen nach Befliegung und Foto; mit Goldenem Mann."}
FUSS = 1.4                                                 # Geländehöhe des Eintrags in landmarks.gd
# Dachhöhen der Anbauten des Ostflügels über der Spielnull (tools/blender/altstadt/rathaus_ost.py, zwischenbau): Turmseite, von, bis (Anteil
# der Seitenlänge), Höhe. Dahinter bekommt der Schaft keine Fenster, ein Blechanschluss deckt die Fuge zwischen Dach und Turmwand
ANBAU = [(0, 0.0, 1.0, 20.27), (1, 0.0, 1.0, 21.96), (2, 0.0, .19, 21.96), (2, .17, 1.0, 20.46)]


ECKTURM = (3, 6)                                          # runde Treppentürme an den Ecken 3/4 und 6/7, vom Kreuzkirchturm aus links und rechts
PB, PR = 2.65, 10.52                                       # Eckpfeiler: Breite und Abstand der Stirn von der Turmachse
GESIMS = 18.9                                              # Oberkante des Hauptgesimses, bündig mit den Rundanbauten des Ostflügels
# Berichtigung nach der amtlichen Befliegung: (Höhe im Bauplan über der Spielnull, Verschiebung). Der Bauplan hing an den LoD2-Höhen, die ab
# der Gebäudeunterkante zählen. Bis 23,7 m dieselben Werte wie am übrigen Rathaus (rathauslib.py), sonst passen Dächer und Gesimse nicht an.
# Darüber bleibt die Verschiebung fast gleich, damit Fenster und Uhren nicht länglich werden
HOEHEN = [(1.4, 0), (6.4, .35), (14.7, .75), (23.7, 1.25), (54.3, .9)]


def heben(y):
    X, S = np.array(HOEHEN).T
    return y + np.interp(np.asarray(y, float) + FUSS, X, S)


def strecken(g):
    """bringt den fertigen Turm auf die berichtigten Höhen; Figuren wandern mit ihrem Stand und behalten ihre Größe"""
    X, S = np.array(HOEHEN).T
    k = np.concatenate([[1.0], 1 + np.diff(S) / np.diff(X), [1.0]])
    for L in g.ch.values():
        for i, (V, N, U, C, F) in enumerate(L):
            V, N = V.copy(), N.copy()
            N[:, 1] /= k[np.searchsorted(X, V[:, 1] + FUSS)]
            N /= np.maximum(1e-9, np.linalg.norm(N, axis=1, keepdims=True))
            V[:, 1] = heben(V[:, 1])
            L[i] = (V, N, U, C, F)
    g.inst[:] = [(n, (o[0], float(heben(o[1])), o[2]), *rest) for n, o, *rest in g.inst]
    g.col[:] = [(q[0], float(heben(q[1])), q[2]) for q in g.col]


class Rathausmann:
    """Goldener Rathausmann (Richard Guhr, 1910) nach Fotos aus der Nähe von 2006: bärtiger Herkules mit Mauerkrone, der rechte Arm weist über die
    Stadt, die linke Hand liegt am gestürzten Füllhorn, aus dem Trauben quellen, der linke Fuß steht dahinter auf den Früchten. Das Hüfttuch ist
    Zutat des Modells. Körpermaß 1 bis zum Scheitel, mit Krone 1,10; Blick nach blick, gemessen am Foto vom Kreuzkirchturm"""
    def __init__(self, gross=4.5, blick=(.870, .492)):
        self.s, self.f = gross, blick
        self.lo, self.hi = V3(-.47, -.115, -.47) * gross, V3(.47, 1.125, .47) * gross
        n = 96                                                                      # Beeren gleichmäßig über den Haufen verteilt
        i = np.arange(n) + .5
        y = 1 - 1.75 * i / n
        w, ro = i * 2.39996, np.sqrt(1 - y * y) * (1 + .12 * np.clip(-y, 0, 1)) * (1 + .05 * np.sin(i * 5.1))
        q = np.stack([ro * np.cos(w), y, ro * np.sin(w)], 1)
        self.hm, self.hr = V3(-.135, .045, .055), V3(.108, .110, .128)
        self.beeren = self.hm + q * self.hr
        self.achse = q / self.hr / np.linalg.norm(q / self.hr, axis=1)[:, None]

    def __call__(self, p):
        fx, fz = self.f
        p = p / self.s
        return self.figur(np.stack([p[:, 2] * fx - p[:, 0] * fz, p[:, 1], -(p[:, 0] * fx + p[:, 2] * fz)], 1)) * self.s

    def horn(self, p):
        """Mittellinie und Radius als glatte Kurve über der Höhe, von der Spitze (.735) bis zur Mündung (.165)"""
        y = np.clip(p[:, 1], .165, .735)
        K = np.array([(.165, -.180, .030, .068), (.230, -.200, .036, .061), (.300, -.219, .044, .056), (.400, -.241, .062, .052), (.500, -.257, .086, .046),
                      (.600, -.267, .116, .037), (.680, -.268, .140, .025), (.735, -.262, .156, .009)])
        f = lambda s: sum(np.interp(y + o, K[:, 0], K[:, s]) for o in (-.045, -.0225, 0, .0225, .045)) / 5
        cx, cz, ra = f(1), f(2), f(3)
        u, v = p[:, 0] - cx, p[:, 2] - cz
        rr = np.hypot(u, v)
        rille = np.clip(np.cos(np.arctan2(u, v) * 14) * 2.0 - .7, 0, 1) * np.clip((.405 - p[:, 1]) / .03, 0, 1) * np.clip((p[:, 1] - .185) / .03, 0, 1)
        d = smax((rr - ra) * .93 + .0032 * rille, np.maximum(p[:, 1] - .735, .150 - p[:, 1]), .012)
        o, e = V3(-.180, .165, .030), V3(.22, -.96, -.08)
        e = e / np.linalg.norm(e)
        h = (p - o) @ e
        rr = np.linalg.norm(p - o - h[:, None] * e, axis=1)
        k = np.clip((h + .085) / .090, 0, 1)
        d = smin(d, np.maximum(rr - .058 - .044 * k * k, np.abs(h + .040) - .046), .012)   # ausgestellte Mündung
        return smin(d, np.hypot(np.clip(rr - .098, 0, None), h - .003) - .0075, .004)

    def trauben(self, p):
        d = ell(p, self.hm, self.hr * .93)
        nah = d < .06
        if nah.any():
            q = p[nah]
            D = np.linalg.norm(q[:, None] - self.beeren[None], axis=2)
            i = D.argmin(1)
            b = D[np.arange(len(q)), i] - .0208
            l = (q - self.beeren[i])
            h = (l * self.achse[i]).sum(1)
            w = np.sqrt(np.clip((l * l).sum(1) - h * h, 0, None))
            b = b + np.where(h > 0, .0055 * np.exp(-(w / .0050) ** 2), 0)          # Nabel jeder Beere
            d[nah] = smin(d[nah], b, .003)
        return d

    def figur(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        d = smax(leib(p, 1), y - .905 + .30 * m[:, 0], .020)
        # Muskeln kräftiger als beim gewöhnlichen Körper: Brustplatte, Bauch mit Furchen, Sägemuskeln, Flanken
        # sie folgen der Seitneigung des Rumpfs aus leib()
        pt = np.stack([x - .0246 * np.sin((2.5 * y - 1.105) * 1.7), y, z], 1)
        mt = np.stack([np.abs(pt[:, 0]), y, z], 1)
        d = smin(d, ell(mt, V3(.064, .782, -.070), V3(.072, .052, .040)), .020)
        d = smin(d, ell(mt, V3(.030, .640, -.066), V3(.044, .105, .034)), .018)
        for a in (.698, .652, .606):
            d = smax(d, -kapsel(mt, V3(0, a, -.110), V3(.050, a + .006, -.094), .0055, .0035), .016)
        d = smax(d, -kapsel(pt, V3(0, .800, -.112), V3(0, .575, -.106), .0065, .0055), .014)
        d = smax(d, -kapsel(mt, V3(.012, .735, -.108), V3(.082, .690, -.073), .0065, .0045), .018)      # Rippenbogen
        d = smax(d, -kapsel(mt, V3(.068, .690, -.086), V3(.066, .580, -.084), .0055, .0045), .014)
        for i in range(3):
            d = smin(d, ell(mt, V3(.104 - .005 * i, .716 - .026 * i, -.044 + .003 * i), V3(.014, .010, .022)), .014)
        d = smin(d, ell(mt, V3(.080, .588, -.024), V3(.036, .030, .056)), .018)
        d = smin(d, ell(pt, V3(0, .552, -.052), V3(.052, .042, .036)), .018)
        d = smin(d, ell(mt, V3(.075, .760, .070), V3(.060, .080, .035)), .020)        # Rückenmuskeln
        d = smax(d, -kapsel(pt, V3(0, .840, .118), V3(0, .570, .092), .006), .016)
        d = smin(d, ell(m, V3(.046, .505, .062), V3(.050, .050, .046)), .012)
        # Standbein rechts, linkes Bein nach hinten angewinkelt
        for sx, hue, kn, fu, zeh in ((1, V3(.056, .500, .0), V3(.066, .277, -.016), V3(.050, .045, .020), V3(.018, 0, -.062)),
                                     (-1, V3(-.056, .500, .0), V3(-.092, .300, -.078), V3(-.112, .185, .110), V3(-.026, -.012, -.050))):
            d = smin(d, kapsel(p, hue, kn, .072, .038), .025)
            d = smin(d, ell(p, hue * .55 + kn * .45 + V3(sx * .012, 0, -.020), V3(.048, .100, .044)), .018)
            d = smin(d, ell(p, kn + V3(-sx * .014, .036, -.012), V3(.019, .030, .024)), .016)
            d = smin(d, ell(p, kn + V3(0, -.002, -.026), V3(.019, .024, .020)), .014)
            d = smin(d, kapsel(p, kn, fu, .037, .023), .020)
            w = V3(0, 0, .024) if sx > 0 else V3(0, -.026, .004)
            for q in (-1, 1):
                d = smin(d, ell(p, kn * .66 + fu * .34 + w + V3(q * .014, 0, 0), V3(.026, .058, .030) if sx > 0 else V3(.026, .036, .052)), .012)
            d = smin(d, kapsel(p, fu + V3(0, -.020, .006), fu + zeh * .55 + V3(0, -.024, 0), .023, .022), .012)
            d = smin(d, ell(p, fu + zeh + V3(0, -.033, 0), V3(.030, .013, .034)), .010)
            for i in range(5):
                c = fu + zeh * (1.42 - .06 * i) + V3(sx * (-.020 + .011 * i), -.035, .003 * i)
                d = smin(d, ell(p, c, V3(.0075 - .0007 * i, .0085, .013)), .003)
        # Hüfttuch
        th = np.arctan2(x, -z)
        q = y - .12 * x
        tu = (np.hypot(x / (.118 + .10 * (.54 - y)), (z - .004) / (.100 + .12 * (.54 - y))) - 1) * .10 - .0065 * falte(11 * th + 30 * y) - .003 * falte(23 * th - 16 * y)
        d = smin(d, np.maximum(tu, np.maximum(q - .545, .432 + .018 * np.sin(th * 2 + 1) - q)), .008)
        # Arme: rechts waagerecht nach vorn rechts, links zum Füllhorn hinab
        for sx, sh, el, ha, ri, ru, gr in ((1, V3(.142, .815, -.004), V3(.246, .782, -.125), V3(.318, .826, -.262), V3(.42, .22, -.80), V3(.15, .95, .15), .06),
                                           (-1, V3(-.146, .808, .006), V3(-.226, .655, .060), V3(-.303, .555, .100), V3(.02, -1, -.10), V3(-1, -.05, .12), .12)):
            d = smin(d, ell(p, sh, V3(.056, .060, .056)), .022)
            d = smin(d, kapsel(p, sh, el, .040, .030), .024)
            d = smin(d, ell(p, (sh + el) / 2 + V3(0, .010, -.012), V3(.036, .040, .036)), .026)
            d = smin(d, kapsel(p, el, el + (ha - el) * .35, .031, .033), .020)
            d = smin(d, kapsel(p, el + (ha - el) * .30, ha, .032, .0185), .016)
            d = smin(d, hand(p / 1.18, ha / 1.18, ri, ru, sx, gr) * 1.18, .004)
        # Kopf: leicht nach rechts gewandt, voller gelockter Bart, Haar bis in den Nacken
        hc = V3(.006, .940, -.026)
        d = smin(d, kapsel(p, V3(0, .815, .004), hc + V3(0, -.035, .012), .046, .042), .022)
        d = smin(d, kapsel(m, V3(.022, .895, .022), V3(.110, .838, .024), .022, .020), .024)
        h = rot_y(p - hc, .22) / 1.06
        a = np.arctan2(h[:, 0], -h[:, 2])
        lock = straehne(14 * a + 5 * np.sin(h[:, 1] * 95)) * .0042 + straehne(h[:, 1] * 260 + 5 * np.sin(a * 6)) * .0030
        k = kopf(h, 'apostel', .7)
        k = smin(k, ell(h, V3(0, -.066, -.036), V3(.040, .052, .030)) - lock, .008)
        k = smin(k, ell(h, V3(0, .004, .034), V3(.064, .058, .046)) - lock, .006)
        k = smin(k, np.maximum(np.hypot(np.hypot(h[:, 0], h[:, 2] - .004) - .054, h[:, 1] - .046) - .013, -h[:, 1]) - lock * .8, .005)
        d = smin(d, k * 1.06, .008)
        # Mauerkrone: Reif, leicht ausgestellte Mauer mit Fugen und acht Zinnen
        rr, yk = np.hypot(h[:, 0], h[:, 2] - .008), h[:, 1] - .056
        ra = .0530 + .10 * np.clip(yk, 0, .06)
        k = np.maximum(np.abs(rr - ra + .0050) - .0052, np.maximum(-yk, yk - .058))
        zinne = np.abs((a * 4 / math.pi + .5) % 1 - .5) * math.pi / 4 * ra           # Bogenabstand von der Scharte
        k = np.maximum(k, np.minimum(yk - .036, .0048 - zinne) * .9)
        k = np.minimum(k, np.maximum(rr - ra, np.abs(yk - .010) - .010))
        k = k + .0016 * np.exp(-((yk - .033) / .0014) ** 2)
        d = np.minimum(d, k * 1.06)
        d = np.minimum(d, self.horn(p))
        return np.minimum(d, self.trauben(p))


reiter.NETZE['rathausmann'] = [(Rathausmann(), .0125, 30000)]


def pfeiler(i, R, b=PB):
    """Stirnwand eines Pfeilers vor der Ecke zwischen den Seiten i und i + 1, quer zur Eckrichtung"""
    e = np.array(seiten(achteck(1.0))[i % 8].xz(2 * math.tan(math.pi / 8), 0))
    o = e / np.linalg.norm(e)
    q = np.array([o[1], -o[0]])
    return Wand([tuple(o * R - q * b / 2), tuple(o * R + q * b / 2)])


def eckweg(i, a, R, b=PB):
    """Weg um einen Eckpfeiler: aus der Achteckseite im Abstand a heraus, über die Stirn und wieder zurück"""
    w = pfeiler(i, R, b)
    d = (a - b / 2 * math.sin(math.pi / 8)) / math.cos(math.pi / 8) - R
    return [w.xz(0, d), w.xz(0, 0), w.xz(b, 0), w.xz(b, d)]


def zugweg(sn, a=9.75, R=PR, b=PB):
    """Weg eines Gesimses über mehrere Seiten: um die Eckpfeiler verkröpft, an den Treppentürmen endet er in deren Wand"""
    W = seiten(achteck(a))
    aus = [W[sn[0] % 8].xz(.75, 0)] if (sn[0] - 1) % 8 in ECKTURM else eckweg(sn[0] - 1, a, R, b)
    for i in sn:
        w = W[i % 8]
        aus += [w.xz(w.L - .75, 0)] if i % 8 in ECKTURM else eckweg(i, a, R, b)
    return aus


def umlauf(a, R, b=PB):
    """geschlossener Weg um das ganze Achteck mit allen acht Eckpfeilern"""
    return sum((eckweg(i, a, R, b) for i in range(8)), [])


def eckturm(g, i):
    """runder Treppenturm vor der Ecke zwischen den Seiten i und i + 1: Fuß in zwei Absätzen, Fensterchen im Lauf der Wendeltreppe, Kupferhaube"""
    W = seiten(achteck(9.75))
    e = np.array(W[i].xz(W[i].L, 0))
    o = e / np.linalg.norm(e)
    c = o * 11.25
    q = np.array([-o[1], o[0]])
    if np.dot(np.array(W[i + 1].xz(1, 0)) - e, q) < 0:      # Umlauf wie bei den Achteckseiten
        q = -q
    ring = lambda r, a0=-152, a1=152, n=33: [tuple(c + r * (o * math.cos(a) + q * math.sin(a))) for a in np.radians(np.linspace(a0, a1, n))]
    K = dict(ash=0, age=.92)
    for r, y0, y1, fe in ((1.72, -2, 6.4, [(3.6, .60, .80)]), (1.55, 6.4, 19.5, [(8.6, .62, .85), (13.0, .58, .72), (17.0, .55, .65)]),
                          (1.42, 19.5, 50.7, [(22.3, .52, .62), (27.0, .52, .62), (31.7, .52, .62), (36.4, .52, .62), (41.1, .52, .62), (45.8, .52, .62)])):
        w = Wand(ring(r), glatt=True)
        ops = []
        for y, b, h in fe:
            for k, dy in ((-1, 0.0), (1, -1.1)):            # die Fenster folgen dem Anstieg der Treppe
                p = Op(w.L / 2 + k * r * .72, b, y + dy, y + dy + h)
                g.fenster(w, p, .30, frame=[(.17, 0), (.17, .06), (.04, .07), (0, .02)], cols=1, rows=1, age=.85, ash=0)
                ops.append(p)
        if y1 > 49:
            for a in (-66, -22, 22, 66):
                p = Op(w.L / 2 + r * math.radians(a), .46, 49.45, 50.35)
                g.fenster(w, p, .22, frame=[(.05, 0), (0, .02)], cols=2, rows=2, bar=.035, sill=False, age=.85, ash=0)
                ops.append(p)
        g.panel(w, 0, w.L, y0, y1, ops, age=.86, ash=1.0)
    R = ring(0.0001)
    zug = lambda r, prof, **k: g.sweep('Stone', ring(r), prof, age=.93, ash=0, **k)
    zug(1.72, [(.0, 5.9), (.07, 5.95), (.09, 6.2), (.02, 6.35), (-.20, 6.55)])
    zug(1.55, [(0, 19.2), (.10, 19.3), (.16, 19.5), (.16, 19.62), (.02, 19.72), (-.02, 20.0), (-.16, 20.12)])
    for y in (24.6, 34.05, 48.25):
        zug(1.42, [(0, y - .13), (.05, y - .11), (.06, y + .09), (0, y + .13)])
    zug(1.42, [(0, 50.5), (.05, 50.55), (.12, 50.67), (.12, 50.79), (-.02, 50.83)])
    g.sweep('CopperGreen', ring(.001, -180, 180, 33), [(1.56 * math.cos(a), 50.81 + 1.66 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 9)], age=.2, ash=0)
    # Zwickelwände schließen den Turm an die Achteckseiten an
    for w, s, a in ((W[i], W[i].L - 1.5, -112), (W[i + 1], 1.5, 112)):
        z = tuple(c + 1.40 * (o * math.cos(math.radians(a)) + q * math.sin(math.radians(a))))
        v = Wand([w.xz(s, 0), z] if a < 0 else [z, w.xz(s, 0)])
        g.rect(v, 0, v.L, -2, 52.4, 0, age=.90, ash=1.0)
    g.kol(ring(1.5, -180, 157, 16), -2, 51)


def bau():
    g = Geo()
    g.age = .86
    K = dict(ash=0)
    # ----- Schaft
    A = 9.75
    RAHMEN = [(.38, 0), (.38, .12), (.24, .15), (.06, .08), (0, .03)]
    for i, w in enumerate(seiten(achteck(A))):
        m, ops = w.L / 2, []
        dach = max([h - FUSS for s, _, _, h in ANBAU if s == i], default=-9)
        frei = dach < 0
        for y in (21.05, 26.6, 31.3, 40.95):
            if y - 1.05 < dach + .8:
                continue
            p = Op(m, 1.6, y - 1.05, y + 1.05)
            g.fenster(w, p, .5, frame=RAHMEN, cols=4, rows=4, bar=.045, age=.85, ash=0)
            g.box(w, m - 1.32, m + 1.32, y + 1.43, y + 1.60, 0, .30, c=.03, age=.94, ash=0)
            ops.append(p)
        o = Op(m, 1.75, 49.5, 51.5)
        g.fenster(w, o, .5, frame=RAHMEN, cols=4, rows=4, bar=.045, age=.85, ash=0)
        g.box(w, m - 1.40, m + 1.40, 51.88, 52.06, 0, .30, c=.03, age=.94, ash=0)
        if frei:
            # Hofgeschosse: Rundbogentür oder -fenster, darüber der hohe Saal mit Bogenfenster unter geschwungener Verdachung
            p = Op(m, 2.0, 2.0, 4.3, 'arch')
            g.fenster(w, p, .5, frame=[(.30, 0), (.30, .08), (.05, .10), (0, .03)], cols=4, rows=6, bar=.045, holz='FrameWhite', age=.84, ash=0)
            ops.append(p)
            p = Op(m, 2.6, 8.0, 11.6, 'arch')
            g.fenster(w, p, .60, frame=[(.42, 0), (.42, .10), (.30, .16), (.22, .10), (.10, .12), (0, .04)], cols=6, rows=10, bar=.045, holz='FrameWhite', sill=False, age=.84, ash=0)
            ops.append(p)
            haube(g, w, m, 13.35, 4.3, 'seg', .72, .40, .58, age=.93)
            g.box(w, m - .30, m + .30, 12.72, 14.06, 0, .52, c=.05, age=.90, ash=0)
            for s in (-1, 1):
                g.box(w, m + s * 2.0 - .28, m + s * 2.0 + .28, 7.75, 11.55, 0, .16, faces='flr', c=.02, age=.86, ash=1.0)
                g.box(w, m + s * 2.0 - .36, m + s * 2.0 + .36, 11.55, 11.86, 0, .26, c=.04, age=.93, ash=0)
                konsole(g, w, m + s * 1.75, 6.75, 7.34, .52, .42, age=.90)
            g.box(w, m - 2.45, m + 2.45, 7.34, 7.75, 0, .50, c=.05, age=.94, ash=0)
            p = Op(m, 1.5, 15.15, 15.95)
            g.fenster(w, p, .4, frame=[(.26, 0), (.26, .07), (.05, .09), (0, .03)], cols=4, rows=2, bar=.045, age=.84, ash=0)
            ops.append(p)
        g.panel(w, 0, w.L, -2, 45.8, ops, age=.84, ash=1.0)
        g.panel(w, 0, w.L, 45.8, 53.8, [o], age=.86, ash=1.0)
        if i not in ECKTURM:
            g.box(pfeiler(i, PR), 0, PB, -2, 52.4, -.75, 0, faces='flr', c=.03, age=.88, ash=1.0)
        for s, a, b, h in ANBAU:
            if s == i:
                y = h - FUSS
                e = (eckweg(i - 1, A, PR)[1:] if a == 0 else [w.xz(w.L * a, 0)]) + (eckweg(i, A, PR)[:3] if b == 1 else [w.xz(w.L * b, 0)])
                g.sweep('RoofMetal', e, [(0, y - .15), (.36, y - .13), (.36, y + .02), (.30, y + .06), (.28, y + .26), (0, y + .28)], caps=True, age=.6, **K)
    for i in ECKTURM:
        eckturm(g, i)
    # Bänder zwischen den Fenstern, sie laufen über die Eckpfeiler
    for y in (24.6, 29.35, 34.05, 38.7, 43.5, 48.25):
        for sn in ((4, 5, 6), (7, 8, 9, 10, 11)):
            g.sweep('Stone', zugweg(sn), [(0, y - .16), (.07, y - .14), (.09, y + .10), (0, y + .16)], age=.92, **K)
    # Hauptgesims und Sockel nur an den freien Seiten, dahinter stehen die Anbauten
    for sn in ((3,), (4, 5, 6), (7,)):
        g.sweep('Stone', zugweg(sn), profil_gebaelk(GESIMS - 1.35, GESIMS, .72)[:-1] + [(-.2, GESIMS + .12)], caps=True, age=.93, **K)
        g.sweep('Stone', zugweg(sn), [(0, 6.05), (.10, 6.1), (.12, 6.38), (0, 6.48)], caps=True, age=.92, **K)
        g.sweep('Stone', zugweg(sn), [(.16, -2), (.16, 1.0), (.05, 1.18), (0, 1.2)], caps=True, age=.93, ash=1.0)
    g.sweep('Stone', umlauf(A, PR), [(0, 52.35), (.06, 52.42), (.12, 52.55), (.34, 52.66), (.34, 52.82), (.1, 52.9), (-.6, 52.95)], closed=True, age=.93, **K)
    for i in range(8):                                     # Fußboden des Säulengeschosses über den Pfeilern
        g.poly('Stone', [(x, 52.94, z) for x, z in eckweg(i, A - 1.0, PR)], n=(0, 1, 0), age=.8, ash=1.0)
    # ----- Säulengeschoss: Säulenpaare auf Postamenten quer vor den Ecken, dahinter die Wand
    B = 9.0
    for i, w in enumerate(seiten(achteck(B))):
        m = w.L / 2
        o1, o2 = Op(m, 2.3, 53.9, 58.4), Op(m, 1.7, 59.8, 60.85)
        g.fenster(w, o1, .55, frame=[(.4, 0), (.4, .16), (.25, .2), (.06, .1), (0, .04)], cols=4, rows=8, bar=.05, age=.8, ash=0)
        g.fenster(w, o2, .5, frame=[(.28, 0), (.28, .14), (.05, .1), (0, .04)], cols=4, rows=3, bar=.05, age=.8, ash=0)
        haube(g, w, m, 59.12, 4.8, 'gerade', 0, .26, .50, age=.92)
        g.box(w, m - .34, m + .34, 58.35, 59.2, 0, .40, c=.05, age=.9, ash=0)      # Schlussstein trägt die Verdachung
        for s in (m - 1.75, m + 1.75):
            konsole(g, w, s, 58.45, 59.12, .40, .40, age=.9)
        g.panel(w, 0, w.L, 52.9, 59.0, [o1], age=.80, ash=1.0)
        g.panel(w, 0, w.L, 59.0, 62.6, [o2], age=.84, ash=1.0)
        g.balustrade(w, 1.18, w.L - 1.18, 52.9, 1.25, .34, d=.6, step=.36, age=.88)
        e = pfeiler(i, 9.9)
        g.pfosten(e, PB / 2, PB, 52.9, 1.35, 1.65, age=.9)
        g.box(e, PB / 2 - 1.15, PB / 2 + 1.15, 54.0, 61.6, -1.0, -.18, faces='flr', age=.88, ash=1.0)
        for s in (-.68, .68):
            g.column((PB / 2 + s, .08), .49, 54.25, 61.6, w=e, hb=.42, hc=.85, segs=18, full=False, age=.84, ash=1.0)
    g.sweep('Stone', umlauf(B + .12, 10.35, 2.2), profil_gebaelk(61.6, 63.2, .65)[:-1], closed=True, age=.93, **K)
    g.sweep('RoofCopper', umlauf(B + .12, 10.35, 2.2), [(.68, 63.18), (.64, 63.26), (.36, 63.42), (.12, 63.72), (-.06, 64.12)], closed=True, age=.35, **K)
    g.sweep('RoofCopper', achteck(B), [(.08, 64.10), (-.5, 64.12)], closed=True, age=.35, **K)
    for i in range(8):
        e = eckweg(i, B + .12, 10.35, 2.2)
        g.poly('RoofCopper', [(e[0][0], 64.11, e[0][1]), (e[1][0], 64.11, e[1][1]), (e[2][0], 64.11, e[2][1]), (e[3][0], 64.11, e[3][1])], n=(0, 1, 0), age=.35, **K)
    # ----- Attika mit Ovalfenstern, an den Ecken Postamente mit je zwei Figuren
    C = 8.95
    for i, w in enumerate(seiten(achteck(C))):
        m = w.L / 2
        o = Op(m, 1.05, 64.9, 66.3, 'oval')
        g.fenster(w, o, .4, frame=[(.28, 0), (.28, .16), (.12, .2), (0, .05)], cols=2, rows=2, bar=.06, age=.85, ash=0)
        g.panel(w, 0, w.L, 63.2, 67.2, [o], age=.85, ash=1.0)
        g.balustrade(w, 1.27, w.L - 1.27, 67.1, 1.15, .32, d=-.1, step=.36, age=.88)
        e = pfeiler(i, 9.85, 2.3)
        g.box(e, 0, 2.3, 63.4, 67.0, -1.0, 0, faces='flr', c=.04, age=.92, ash=1.0)
        g.sweep('Stone', eckweg(i, C, 9.85, 2.3), [(.34, 63.4), (.34, 63.75), (.22, 63.95), (.08, 64.35), (0, 64.6)], age=.92, **K)       # geschwungener Fuß
        relief_ = [(.42, 0), (.36, .15), (.2, .09), (0, .25)]
        for s in (.62, 1.68):
            g.scheibe(e, s, 65.55, relief_, 10, sq=(.9, 1.4), age=.9, ash=0)
        for s, nm in ((.60, 'heil_c' if i % 2 else 'heil_h'), (1.70, 'heil_d' if i % 2 else 'heil_a')):
            x, z = e.xz(s, -.48)
            g.fig(nm, x, 67.2, z, e.yaw(s), 2.5)
    g.sweep('Stone', umlauf(C, 9.85, 2.3), [(0, 66.8), (.12, 66.92), (.16, 67.15), (-.3, 67.18)], closed=True, age=.92, **K)
    for i in range(8):
        g.poly('Stone', [(x, 67.17, z) for x, z in eckweg(i, C - .6, 9.85, 2.3)], n=(0, 1, 0), age=.9, **K)
    g.poly('Stone', [(x, 67.12, z) for x, z in achteck(C)], n=(0, 1, 0), age=.8, ash=1.0)
    # ----- Uhrengeschoss
    D = 7.65
    for i, w in enumerate(seiten(achteck(D))):
        m = w.L / 2
        uhr = i % 2 == 1                                   # ein Zifferblatt blickt genau zum Kreuzkirchturm (Seite 5)
        ops = []
        if not uhr:
            o = Op(m, 1.5, 70.9, 73.2)
            g.fenster(w, o, .45, frame=[(.3, 0), (.3, .14), (.05, .1), (0, .04)], cols=3, rows=4, bar=.06, age=.8, ash=0)
            haube(g, w, m, 73.62, 2.7, 'gerade', 0, .2, .4, age=.9)
            t = Op(m, 1.2, 67.2, 69.35)                     # Tür auf den Umgang
            g.fenster(w, t, .4, frame=[(.2, 0), (.2, .08), (0, .03)], cols=2, rows=3, bar=.06, sill=False, age=.8, ash=0)
            ops = [t, o]
        g.panel(w, 0, w.L, 67.0, 74.7, ops, age=.80, ash=1.0)
        for s in () if uhr else (.5, w.L - .5):
            g.pilaster(w, s, .85, .24, 67.2, 74.4, hb=.4, hc=.6, full=False, age=.86, ash=1.0)
        if uhr:
            # vorgezogenes Uhrenhaus mit Rundgiebel, es nimmt fast die ganze Seite ein
            h = 3.0
            wu = Wand([w.xz(m - h, .85), w.xz(m + h, .85)])
            pth = [(h - h * 1.05 * math.cos(t), 75.4 + 2.45 * math.sin(t)) for t in np.linspace(0, math.pi, 21)]
            ss = np.array([p[0] for p in pth]); yy = np.array([p[1] for p in pth])
            g.between(wu, np.clip(ss, 0, 2 * h), np.full(21, 67.1), yy + .05, 0, age=.82, ash=1.0)
            # die Verdachung schwingt an beiden Enden nach außen
            links = [(-.66, 75.30), (-.44, 75.50), (-.28, 75.82)]
            pth = links + [(h - h * 1.06 * math.cos(t), 75.4 + 2.45 * math.sin(t)) for t in np.linspace(.30, math.pi - .30, 19)] + [(2 * h - s, y) for s, y in links[::-1]]
            ss = np.array([p[0] for p in pth]); yy = np.array([p[1] for p in pth])
            for a, b in (((0, -.9), (0, 0)), ((2 * h, 0), (2 * h, -.9))):
                g.sweep('Stone', [wu.xz(*a), wu.xz(*b)], [(0, 67.1), (0, 75.5)], age=.85, ash=1.0)
            g.sweep('Stone', pth, [(.62, -.3), (.62, .62), (.48, .70), (.36, .55), (.2, .3), (0, .2), (0, 0)], w=wu, plane='v', caps=True, age=.92, ash=0)
            SS, DD = np.meshgrid(ss, [.62, -4.6], indexing='ij')
            tx, ty = np.gradient(ss), np.gradient(yy)
            N = np.stack([-ty, tx, np.zeros(len(ss))], 1) / np.hypot(tx, ty)[:, None]
            V, N = wu.map(h + (SS - h) * 1.20, np.repeat(yy[:, None] + .63, 2, 1), DD, np.repeat(N[:, None], 2, 1))
            g.grid('RoofMetal', V, N, np.stack([DD, SS], -1), age=.8, ash=0)
            zifferblatt(g, wu, h, 74.65, 1.92, .12, 'Marmor', 'Gold', zeit=(1.6, 7.6))      # helles Milchglas, goldene Striche
            g.scheibe(wu, h, 74.65, [(2.36, 0), (2.36, .22), (2.17, .28), (2.02, .1)], 32, age=.9, ash=0)
            x, z = wu.xz(h, .05)
            g.fig('kartusche', x, 69.2, z, wu.yaw(h), 2.9)
            for s in (.35, 2 * h - .35):
                g.pilaster(wu, s, .6, .18, 67.2, 73.6, hb=.35, hc=.6, full=False, age=.86, ash=1.0)
    # Das Gesims endet beiderseits an den Uhrenhäusern
    for w in seiten(achteck(D))[0::2]:
        g.sweep('Stone', kropf(w, [(.5, 1.0, .24), (w.L - .5, 1.0, .24)], -.1, w.L + .1), profil_gebaelk(74.4, 75.4, .7)[:-1], caps=True, age=.93, **K)
    # ----- Mansarde aus dunklem Blech in zwei Stufen, Ovalgauben
    E = 7.6
    g.sweep('RoofMetal', achteck(E), [(1.0, 75.4), (.95, 75.5), (.45, 75.9), (0, 76.7), (-.30, 77.5), (-.52, 78.15), (-.64, 78.75), (-.73, 79.5), (-.76, 79.8)], closed=True, age=.85, **K)
    g.sweep('RoofMetal', achteck(E), [(-.76, 79.8), (-.62, 79.88), (-.60, 80.1), (-.72, 80.28), (-1.0, 80.42), (-1.05, 80.64), (-1.27, 81.92), (-1.40, 83.1), (-1.42, 83.35), (-1.28, 83.42), (-1.28, 83.55), (-1.45, 83.62)], closed=True, age=.8, **K)
    for y, a in ((77.87, E - .38), (81.63, E - 1.21)):
        for i, w in enumerate(seiten(achteck(a))):
            if y < 78 and i % 2 == 1:
                continue
            m = w.L / 2
            g.scheibe(w, m, y, [(.72, -.6), (.72, .12), (.6, .22), (.46, .16), (.42, .02)], 16, 'CopperGreen', sq=(1, 1.05), age=.25, ash=0)
            g.box(w, m - .20, m + .20, y - 1.25, y - .66, -.4, .30, 'CopperGreen', c=.03, age=.25, ash=0)
            bo = [(m - 1.02, y - .02), (m - .78, y - .02)] + [(m - .78 * math.cos(a), y + .80 * math.sin(a)) for a in np.linspace(.15, math.pi - .15, 13)] + [(m + .78, y - .02), (m + 1.02, y - .02)]
            g.sweep('CopperGreen', bo, [(-.02, -.7), (.16, -.7), (.18, .34), (.10, .42), (-.02, .40)], w=w, plane='v', caps=True, age=.2, ash=0)
            g.scheibe(w, m, y, [(.42, .02), (0, .021)], 16, 'Glass', age=0, ash=0)
    # ----- welsche Haube in Kupfer
    # Umriss am Foto vom Kreuzkirchturm abgemessen: unten bauchig, auf halber Höhe eingezogen, oben noch einmal gewölbt, darauf ein schlanker Hals
    H = weich([(6.17, 83.60), (5.93, 84.45), (5.80, 85.15), (5.70, 85.78), (5.54, 86.46), (5.22, 87.10), (4.68, 87.77), (4.00, 88.45), (3.53, 89.10), (3.32, 89.75),
               (3.14, 90.42), (2.85, 90.98), (2.20, 91.35), (1.50, 91.60), (1.34, 91.80), (1.28, 92.25), (1.05, 92.60), (.84, 92.95), (.80, 93.55)], 3)
    g.sweep('RoofCopper', achteck(1.0), [(r - 1.0, y) for r, y in H], closed=True, age=.16, **K)
    g.sweep('CopperGreen', achteck(1.0), [(-.20, 93.40), (-.06, 93.46), (-.06, 93.66), (-.12, 93.74), (-1.0, 93.80)], closed=True, age=.2, **K)
    g.lathe('Gold', (0, 0), [(.90, 93.72), (.90, 93.82), (.86, 93.95), (.74, 94.08), (.54, 94.17), (.28, 94.23), (0, 94.25)], 24, age=0, ash=0)
    g.kol(achteck(A), -2, 53)
    g.kol(achteck(B), 53, 91)
    strecken(g)
    reiter.standbild(g, 'rathausmann', (0, float(heben(94.20)), 0), 'Gold', 0)      # in seiner wahren Größe, ohne Streckung
    return g


def strahler():
    L = []
    for i in range(16):
        a = math.radians(22.5 * i + 11)
        L.append(((18 * math.cos(a), 33.0, 18 * math.sin(a)), 4500.0))
    for i in range(8):
        a = math.radians(45 * i)
        L.append(((9.9 * math.cos(a), 53.6, 9.9 * math.sin(a)), 260.0))
        L.append(((8.7 * math.cos(a), 67.6, 8.7 * math.sin(a)), 300.0))
        L.append(((9.4 * math.cos(a), 78.0, 9.4 * math.sin(a)), 420.0))
    return [((q[0], float(heben(q[1])), q[2]), w) for q, w in L]
