"""Militärhistorisches Museum: der Keil von Daniel Libeskind (2011) samt Hofanbau und geneigter Nordfläche.

Alle Flächen des Keils sind Ebenen, ihre Ecken entstehen aus Schnitten. Dach aus dem Höhenmodell (Rest unter 0,13 m), Vorder-, West- und
Rückfläche aus gemeinsam ausgerichteten Fotos (rund 0,2 m). Lamellen, Sprossen und Verbinder rechnet der Shader moderne_lamelle: UV.x
zählt quer zu den Lamellen mit der Lamellenmitte bei Vielfachen der Teilung, UV.y läuft an ihnen aufwärts. Schnur und Teilung der
Stoßreihen gibt werte() aus, sie stehen gleichlautend in scripts/moderne_mhm.gd.
Gemessen: Stahlgerippe der Vorderfläche aus zwei Baufotos, Sichtband, Lamellenraster, Oberlichter. Geschätzt: Tiefe der Plattform,
Träger der Westfläche auf einen halben Meter, verdeckte Teile des Anbaus.
"""
import mhlib
from mhlib import *

INFO = info('mh_spitze.glb', (-2.0, -30.0), zelle=200.0, teilhoehe=200.0, notes='Militärhistorisches Museum, offene Spitze des Keils')
LAMPEN_K = []
PQ = mhlib.P                                                # P heißen hier die Ecken des Keils
BODEN = -.35                                                # so weit laufen die Flächen in den Boden
HOF = 16.90                                                 # Dach des Anbaus
ENDE = 34.35                                                # Hofwand des Ostflügels
STUFE_V = -.9                                               # dahinter ist der Keil geschlossen
PLATT = 20.20                                               # Fußboden der Aussichtsplattform


def a3(s, v, h):
    return np.array([s, h, v], float)


def eb(n, o):
    """Ebene aus Normale und Punkt, beide als (s, v, h)"""
    e = Ebene.__new__(Ebene)
    n = a3(*n)
    e.n = n / np.linalg.norm(n)
    a = np.array([e.n[2], 0, -e.n[0]]) if math.hypot(e.n[0], e.n[2]) > .2 else np.array([1.0, 0, 0]) - e.n * e.n[0]
    e.a = a / np.linalg.norm(a)
    e.b = np.cross(e.n, e.a)
    e.o = a3(*o)
    e.seite = (SUED if e.n[2] > 0 else NORD) if abs(e.n[2]) >= abs(e.n[0]) else (OST if e.n[0] > 0 else WEST)
    return e


def durch(P, aussen):
    Q = [a3(*p) for p in P]
    return Ebene(Q, a3(*aussen))


def lot(a, b, aussen):
    t = np.array([b[0] - a[0], b[1] - a[1]])
    n = np.array([t[1], -t[0], 0]) / np.hypot(*t)
    return eb(n if n @ np.array([*aussen, 0]) > 0 else -n, (*a, 0))


def ecke(*E):
    """Schnittpunkt dreier Ebenen"""
    return np.linalg.solve(np.array([e.n for e in E]), np.array([e.n @ e.o for e in E]))


SCH = (-35.0, 6.8, 0.0)                                     # Fuß der Schneide
F, W = eb((.5718, .7560, -.3187), SCH), eb((-.9732, -.2246, .0487), SCH)
R = eb((.11352, -.10193, 1), (0, 0, 23.561))
H = durch([(-14.5, -79.7, 17.1), (-18.4, -67.9, 0), (-.9, -67.4, 16.8)], (.5, -.6, -.5))
KEHLE = (-13.6, -16.75)
I = lot(KEHLE, (-1.4, -67.7), (1, 0))                       # Hofseite des Westarms
O = lot(KEHLE, (11.25, -39.25), (0, -1))                    # Hofseite des Ostarms
S1 = durch([(10, -44.4, 0), (26.3, -56.7, 0), (11.25, -39.25, 18.28)], (-.5, -.7, .3))
S2 = durch([(26.3, -56.7, 0), (34.3, -58.5, 0), (33.1, -46.2, 15.09), (11.25, -39.25, 18.28)], (-.2, -.7, .6))
G0, HO = eb((0, 0, 1), (0, 0, BODEN)), eb((0, 0, 1), (0, 0, HOF - .25))
OST_W, ANB_O, ANB_N = eb((1, 0, 0), (ENDE, 0, 0)), eb((1, 0, 0), (10.0, 0, 0)), eb((0, -1, 0), (0, -53.0, 0))

P = {'L': ecke(F, W, G0), 'T': ecke(F, W, R), 'FR': ecke(F, R, OST_W), 'FG': ecke(F, G0, OST_W), 'K': ecke(W, H, G0), 'B': ecke(W, H, R),
     'N': ecke(H, I, R), 'J': ecke(H, I, G0), 'V': ecke(I, O, R), 'VH': ecke(I, O, HO), 'IH': ecke(I, ANB_N, HO), 'IG': ecke(I, ANB_N, G0),
     'M': ecke(S1, S2, R), 'S1A': ecke(S1, ANB_O, G0), 'SF': ecke(S1, S2, G0), 'S1O': ecke(S1, ANB_O, O), 'S2E': ecke(S2, OST_W, G0), 'S2R': ecke(S2, OST_W, R),
     'OH': ecke(O, ANB_O, HO), 'OR': ecke(O, S1, R)}


def poly(e, *namen):
    return [e.uv(P[n]) for n in namen]


def halb(e, Q, n, c):
    """Vieleck (u, v) an der Raumebene n (s, v, h) * p <= c abschneiden"""
    n = a3(*n)
    return schneide(Q, float(n @ e.a), float(n @ e.b), float(c - n @ e.o))


class Lamellen:
    """Lamellenraster einer Fläche: Richtung der Lamellen, eine Lücke, Teilung, Richtung und Abstand der Stoßreihen, alles in (u, v)"""

    def __init__(self, e, t, luecke, teilung, reihe, punkt, naechste):
        self.e, self.p = e, teilung
        self.r = np.array(t, float) / np.hypot(*t)
        self.q = np.array([self.r[1], -self.r[0]])
        d = np.array(reihe, float)
        if d @ self.q < 0:
            d = -d
        self.m = float(d @ self.r / (d @ self.q))
        n = np.array(naechste, float)
        self.P = float(abs(n @ self.r - self.m * (n @ self.q)))
        self.q0 = float(self.q @ np.array(luecke, float)) - teilung / 2
        p = np.array(punkt, float)
        self.r0 = float(p @ self.r - self.m * (p @ self.q - self.q0))

    def uv(self, u, v):
        x = np.array([u, v])
        return [float(x @ self.q) - self.q0, float(x @ self.r) - self.r0]

    def ort(self, q, r):
        return self.q * (q + self.q0) + self.r * (r + self.r0)

    def achsen(self):
        e = self.e
        return e.a * self.q[0] + e.b * self.q[1], e.a * self.r[0] + e.b * self.r[1]


LF = Lamellen(F, (.16, 1), (.2, 0), .395, (1, -.32), (5, 3.5), (0, 2.35))
LW = Lamellen(W, (-.12, 1), (-.2, 0), .397, (-1, -.285), (-75, 10.6), (0, 2.42))


def _nord():
    """Die Lamellen der beiden Nordflächen treffen sich am Knick Stück für Stück; auf S1 liegen sie in Ebenen quer zum Haus"""
    f = P['M'] - P['SF']
    f = f / f[2] * .408                                     # je Lamelle 0,408 m in v
    d2 = lambda e, x: np.array([x @ e.a, x @ e.b])
    g = P['SF'] + f * .5
    t1 = np.cross(S1.n, (0, 0, 1.0))
    t1 = t1 if t1[1] > 0 else -t1
    zeile = np.cross(S1.n, np.cross((0, .32, 1.0), (1.0, 0, 0)))    # steigt je Meter nach Süden um 0,32 m
    zeile = zeile / zeile[2]
    q = lambda t: np.array([t[1], -t[0]]) / np.hypot(*t)
    a, b = d2(S1, t1), d2(S2, P['S2R'] - P['S2E'])
    p = S1.uv(a3(0, -44.6, 1.5) + np.array([1.0, 0, 0]) * ((S1.o - a3(0, -44.6, 1.5)) @ S1.n / S1.n[0]))
    A = Lamellen(S1, a, S1.uv(g), abs(q(a) @ d2(S1, f)), d2(S1, zeile), p, d2(S1, t1 / t1[1] * 2.34))
    B = Lamellen(S2, b, S2.uv(g), abs(q(b) @ d2(S2, f)), (1, 0), (0, 0), (0, 60.0))
    return A, B


LS, LN = _nord()


def werte():
    """Vorgaben für den Shader: Teilung, Steigung und Abstand der Stoßreihen, Achsen quer und längs"""
    for n, l in (('MhLamF', LF), ('MhLamW', LW), ('MhLamS', LS), ('MhLamN', LN)):
        a, b = l.achsen()
        print(n, 'teilung %.4f reihe (%.4f, %.4f)' % (l.p, l.m, l.P), 'quer', a.round(4).tolist(), 'laengs', b.round(4).tolist())


# ---------------------------------------------------------------- Haut
def haut(g, l, Q, mat, d=0.0):
    """Lamellenfläche als eine einzige Scheibe je Vieleck. Sie ist durchscheinend, darf also weder Licht noch Verdeckung rechnen"""
    vor, g.grp = g.grp, 'glas'
    if lmlib.FLACH:
        mat = 'MhKeilF'
    l.e.flaeche(g, mat, Q, d, None, lambda q, u, v: l.uv(u, v))
    g.grp = vor


BAND = [(-5.5, 23.32), (-5.5, 27.95), (15.0, 21.28), (14.7, 16.86)]                             # Sichtband, Kanten entlang der Stoßreihen


def ausstanzen(Q, L):
    """konvexes Vieleck ohne ein konvexes Loch, als Liste konvexer Stücke"""
    aus = []
    if inhalt(L) < 0:
        L = L[::-1]
    for i in range(len(L)):
        (x0, y0), (x1, y1) = L[i], L[(i + 1) % len(L)]
        a, b = y1 - y0, -(x1 - x0)                          # innen: a x + b y <= c
        c = a * x0 + b * y0
        S = schneide(Q, -a, -b, -c)
        if len(S) > 2:
            aus.append(S)
        Q = schneide(Q, a, b, c)
    return aus


def sichtband(g):
    """Vor der Plattform stehen die Lamellen um 57 Grad gedreht: Von Westen blickt man hindurch, von Osten schließen sie sich"""
    c, s = math.cos(math.radians(57)), math.sin(math.radians(57))
    q = [LF.uv(*p) for p in BAND]
    vor, g.grp = g.grp, 'glas'
    for i in range(math.ceil(min(p[0] for p in q) / LF.p), math.floor(max(p[0] for p in q) / LF.p) + 1):
        x = i * LF.p
        S = schneide(schneide(q, 1, 0, x + .01), -1, 0, -x + .01)
        if len(S) < 3:
            continue
        r0, r1 = min(p[1] for p in S), max(p[1] for p in S)
        if r1 - r0 < .3:
            continue
        E = [F.p(*LF.ort(x + k * .145 * c, r), -k * .145 * s) for k, r in ((-1, r0), (1, r0), (1, r1), (-1, r1))]
        n = np.cross(E[1] - E[0], E[3] - E[0])
        n /= np.linalg.norm(n)
        g.poly('MhLamD', E, uv=[(-.145, r0), (.145, r0), (.145, r1), (-.145, r1)], n=n if n @ F.n > 0 else -n, **N0)
    g.grp = vor
    for i in range(4):
        F.stab(g, 'MhKante', BAND[i], BAND[(i + 1) % 4], .035, -.05, .004, 'flrb')


def huelle(g):
    """Vorder-, West- und Nordflächen mit dem dunklen Bauch dahinter; nur die Spitze vor der alten Fassade ist offen"""
    QF, QW = poly(F, 'L', 'FG', 'FR', 'T'), poly(W, 'K', 'L', 'T', 'B')
    if lmlib.FLACH:
        haut(g, LF, QF, 'MhLamF')
    else:
        for T in ausstanzen(QF, BAND):
            haut(g, LF, T, 'MhLamF')
        sichtband(g)
    haut(g, LW, QW, 'MhLamW')
    QS, QN = poly(S1, 'S1A', 'SF', 'M', 'S1O'), poly(S2, 'SF', 'S2E', 'S2R', 'M')
    haut(g, LS, QS, 'MhLamS')
    haut(g, LN, QN, 'MhLamN')
    if lmlib.FLACH:
        return
    for e, Q, d in ((F, QF, -.35), (W, QW, -.35)):
        e.flaeche(g, 'MhDunkel', halb(e, Q, (0, 1, 0), STUFE_V), d, None if lmlib.GROB else 4.0)
        # Wirft den Schatten der Spitze, selbst nicht zu sehen: Ohne ihn stünden die Träger hinter den Lamellen in der vollen Sonne
        e.flaeche(g, 'MhWurf', halb(e, Q, (0, -1, 0), -STUFE_V), -.12, None)
    for e, Q in ((S1, QS), (S2, QN)):
        e.flaeche(g, 'MhDunkel', Q, -.10, None if lmlib.GROB else 4.0)


def geschlossen(g):
    """glatte Lochbleche: überhängende Rückseite und die Hofseiten beider Arme"""
    k = dict(weite=None if lmlib.GROB else 2.4)
    H.flaeche(g, 'MhFein', poly(H, 'K', 'J', 'N', 'B'), 0, **k)
    I.flaeche(g, 'MhFein', poly(I, 'J', 'N', 'V', 'VH', 'IH', 'IG'), 0, **k)
    O.flaeche(g, 'MhFein', poly(O, 'VH', 'V', 'OR', 'S1O', 'OH'), 0, **k)


def kanten(g):
    """gekantete Randbleche an allen Ecken des Keils"""
    if lmlib.FLACH:
        return
    for e, a, b, br in ((F, 'L', 'T', .16), (W, 'L', 'T', .16), (F, 'T', 'FR', .12), (W, 'T', 'B', .12), (W, 'K', 'B', .16), (H, 'K', 'B', .10), (H, 'B', 'N', .10), (H, 'J', 'N', .10),
                        (S1, 'S1A', 'S1O', .08), (S1, 'SF', 'M', .05), (S2, 'S2E', 'S2R', .10), (S2, 'M', 'S2R', .10), (I, 'J', 'N', .10)):
        p, q = np.array(e.uv(P[a])), np.array(e.uv(P[b]))
        t = (q - p) / np.linalg.norm(q - p)
        s = np.array([-t[1], t[0]])
        m = np.mean([e.uv(P[x]) for x in {'F': ('L', 'FG', 'FR', 'T'), 'W': ('K', 'L', 'T', 'B'), 'H': ('K', 'J', 'N', 'B'), 'S1': ('S1A', 'SF', 'M', 'S1O'), 'S2': ('SF', 'S2E', 'S2R', 'M'),
                                          'I': ('J', 'N', 'V')}[{id(F): 'F', id(W): 'W', id(H): 'H', id(S1): 'S1', id(S2): 'S2', id(I): 'I'}[id(e)]]], 0)
        s = s * (br / 2) * (1 if (m - p) @ s > 0 else -1)
        e.stab(g, 'MhKante', p + s, q + s, br, -.06, .012, 'flrb')


def tueren(g):
    """Türen in den Lamellen: nur eine feine Fuge und der Griffholm verraten sie"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    x = lambda u, w: (-u, w)
    a, b, c, d = x(66.75, .1), x(66.75, 4.45), x(70.8, 4.28), x(70.8, .1)
    for p, q, br in ((a, b, .035), (c, d, .035)):
        W.stab(g, 'MhDunkel', p, q, br, 0, .010, 'flr')
    W.stab(g, 'MhKante', b, c, .09, -.02, .07, 'flrbe')
    A, B = P['S2E'], P['SF']
    t = (B - A) / np.linalg.norm(B - A)
    k = (P['S2R'] - P['S2E']) / np.linalg.norm(P['S2R'] - P['S2E'])
    u = lambda s, l: S2.uv(A + t * s + k * (l - BODEN))
    for p, q, br, m in ((u(1.7, 0), u(1.7, 2.6), .03, 'MhDunkel'), (u(4.25, 0), u(4.25, 2.6), .03, 'MhDunkel'), (u(1.7, 2.6), u(4.25, 2.6), .05, 'MhKante')):
        S2.stab(g, m, p, q, br, 0, .02, 'flr')
    g.grp = vor


# ---------------------------------------------------------------- Gerippe und Plattform
TRAG_F = [((-10, 30.7), (0, 1.7)), ((-10, 30.7), (18.1, 25.7)), ((-7.2, 23.7), (0, 13.2)), ((0, 13.2), (8.2, 0)), ((-4.6, 29.5), (2, 19.2)), ((2, 19.2), (11.5, 4)),
          ((1.75, 28.6), (7, 20)), ((7, 20), (13.5, 9.5)), ((8.2, 27.4), (12.5, 20)), ((12.5, 20), (16, 15)), ((14.6, 26.2), (18, 20.4)),
          ((-7, 23.2), (-.6, 28.9)), ((-2.75, 12.1), (3, 17.5)), ((3, 17.5), (7, 20.7)), ((7, 20.7), (13.25, 26.5)), ((2, 2.3), (9, 8)), ((9, 8), (16, 14.5)),
          ((-5.1, 18.3), (18, 20.4)), ((-1, 6.3), (13, 7.5)), ((11.25, 3.6), (16, 15)), ((16, 15), (18.9, 21))]
TRAG_W = [((-14, 29.2), (7.5, 26.4)), ((-7.6, 28), (-3, 21.2)), ((-3, 21.2), (1.3, 15)), ((0, 26.8), (2, 22.5)), ((2, 22.5), (4, 19)), ((4, 19), (7, 15.5)), ((7, 15.5), (7, 3)), ((5.2, 26.2), (7.6, 23)),
          ((-6.5, 18), (-2.7, 12)), ((-2.7, 12), (0, 8)), ((0, 8), (3, 2.6)), ((-8, 22), (-2.5, 27.3)), ((1.3, 15), (5, 18.8)), ((-2.7, 11.6), (1, 14.5)), ((-1.8, 8.8), (7, 10.3)), ((-9, 19.6), (7, 19.6))]


def gerippe(g):
    """Hohlkästen hinter den Lamellen; sie enden an der Nachbarfläche, sonst ragten sie an der spitzen Schneide ins Freie"""
    if lmlib.FLACH:
        return
    for e, L, k, nachbar in ((F, TRAG_F[1:], 1, W), (W, TRAG_W, -1, F)):
        for p, q in L:
            p, q = np.array((p[0] * k, p[1]), float), np.array((q[0] * k, q[1]), float)
            for f in (nachbar, R):
                w = lambda x: float((e.p(*x, -.75) - f.o) @ f.n) + .72
                a, b = w(p), w(q)
                if a > 0 and b > 0:
                    break
                if a > 0:
                    p = q + (p - q) * b / (b - a)
                elif b > 0:
                    q = p + (q - p) * a / (a - b)
            else:
                e.stab(g, 'MhTraeger', p, q, .46, -1.0, -.52, 'flrb')
        x = lambda u: (u, float((R.n @ R.o - .80 - R.n @ e.p(u, 0, -.75)) / (R.n @ e.b)))
        u0, u1 = (-8.9, 18.5) if e is F else (-8.0, 13.0)
        e.stab(g, 'MhTraeger', x(u0), x(u1), .46, -1.0, -.52, 'flrb')
    # Träger der Schneide, sein Querschnitt liegt mittig zwischen beiden Flächen
    m = [np.linalg.solve(np.array([F.n, W.n, (0, 1.0, 0)]), np.array([F.n @ F.o - .62, W.n @ W.o - .62, y])) for y in (.02, 28.9)]
    e = Ebene.__new__(Ebene)
    e.n = (F.n + W.n) / np.linalg.norm(F.n + W.n)
    e.b = (m[1] - m[0]) / np.linalg.norm(m[1] - m[0])
    e.n = e.n - e.b * (e.n @ e.b)
    e.n /= np.linalg.norm(e.n)
    e.a, e.o = np.cross(e.b, e.n), m[0]
    e.stab(g, 'MhTraeger', (0, 0), (0, np.linalg.norm(m[1] - m[0])), .50, -.25, .25, 'flrb')


def quer(v, h, d=0.0):
    """linker und rechter Rand des Innenraums in der Tiefe v und Höhe h, um d hinter den Lamellen"""
    s = [float((e.o @ e.n - d - e.n[2] * v - e.n[1] * h) / e.n[0]) for e in (W, F)]
    return s


def raum(g):
    """Abschluss über der alten Fassade, Aussichtsplattform mit gläserner Brüstung, geschlossene helle Decke"""
    if lmlib.FLACH:
        return
    w = Wand([(-60, STUFE_V), (40, STUFE_V)])
    x = lambda s: s + 60
    dach = lambda s, v: 23.561 - .11352 * s + .10193 * v
    U, D = 16.3, PLATT
    a0, b0 = quer(STUFE_V, U, .3)
    a1, b1 = quer(STUFE_V, D, .3)
    ga, gb, go = -31.2, -16.2, D + 2.85
    a2, b2 = quer(STUFE_V, go, .3)
    a3_, b3 = quer(STUFE_V, 27.0, .3)
    senkrecht(g, w, 'MhDunkel', [(x(a0), U), (x(b0), U), (x(b1), D), (x(a1), D)], 0, 4.0)
    senkrecht(g, w, 'MhDunkel', [(x(a1), D), (x(ga), D), (x(ga), go), (x(a2), go)], 0, 4.0)
    senkrecht(g, w, 'MhDunkel', [(x(gb), D), (x(b1), D), (x(b2), go), (x(gb), go)], 0, 4.0)
    senkrecht(g, w, 'MhDunkel', [(x(a2), go), (x(b2), go), (x(b3), dach(b3, STUFE_V) - .1), (x(a3_), dach(a3_, STUFE_V) - .1)], 0, 4.0)
    g.scheibe_raum(w, x(ga), x(gb), D, go, -.12, 5)
    if not lmlib.GROB:
        n = 8
        for i in range(n + 1):
            s = x(ga) + (gb - ga) * i / n
            g.box(w, s - .035, s + .035, D, go, -.12, .03, 'MhStahl', faces='flr', **N0)
        for y in (D + .04, D + 2.25, go - .04):
            g.box(w, x(ga), x(gb), y - .04, y + .04, -.12, .035, 'MhStahl', faces='ftb', **N0)
        leibung(g, w, x(ga), x(gb), D, go, -.12, 0, 'MhStahl', **N0)
    # Fußboden der Plattform: läuft mit 1,2 m Abstand an beiden Lamellenwänden entlang
    v1 = 13.0
    l0, r0 = quer(STUFE_V, D, 1.25)
    l1, r1 = quer(v1, D, 1.25)
    Q = [(l0, STUFE_V), (r0, STUFE_V), (r1, v1), (l1, v1)]
    platte(g, 'MhIBoden', Q, D - .32, D, 'MhDunkel', 'MhStahl')
    if not lmlib.GROB:
        for a, b in ((Q[0], Q[1]), (Q[3], Q[0]), (Q[1], Q[2])):
            balken(g, (a[0], D - .32, a[1]), (b[0], D - .32, b[1]), .30, .42, 'MhTraeger')
        for v in (3.0, 7.5):
            a, b = quer(v, D, 1.4)
            balken(g, (a, D - .32, v), (b, D - .32, v), .24, .36, 'MhTraeger')
        for a, b in ((Q[3], Q[0]), (Q[2], Q[3]), (Q[1], Q[2])):
            k = Wand([a, b])
            n = max(1, round(k.L / 1.6))
            for i in range(n):
                g.scheibe_klar(k, k.L * i / n + .01, k.L * (i + 1) / n - .01, D + .03, D + 1.08, -.05, himmel(k), 'MhGlas')
            g.tube('MhEdel', [(*k.xz(0, -.05),)[:1] + (D + 1.12,) + (k.xz(0, -.05)[1],), (k.xz(k.L, -.05)[0], D + 1.12, k.xz(k.L, -.05)[1])], .024, 8, **N0)
            g.box(k, 0, k.L, D, D + .06, -.09, -.01, 'MhStahl', faces='ftb', **N0)
    # Decke und Dachunterseite
    T = halb(R, [R.uv(P['T']), R.uv(ecke(F, R, eb((0, 1, 0), (0, STUFE_V, 0)))), R.uv(ecke(W, R, eb((0, 1, 0), (0, STUFE_V, 0))))], (0, -1, 0), -STUFE_V)
    R.flaeche(g, 'MhDunkel', T, -.18, 3.0, hinten=True)
    n = lambda e: (e.n[0], e.n[2], e.n[1])
    C = halb(R, halb(R, T, n(W), float(W.n @ W.o) - .75), n(F), float(F.n @ F.o) - .75)
    R.flaeche(g, 'MhIDecke', C, -.95, 1.5, hinten=True)
    if not lmlib.GROB:
        for i in range(len(C)):                             # Randblende der abgehängten Decke
            R.stab(g, 'MhIDecke', C[i], C[(i + 1) % len(C)], .05, -.95, -.18, 'lr')
        for v0 in (.8, 3.6, 6.4, 9.2):
            a, b = quer(v0, dach(-26, v0) - 1, 1.6)
            q = [R.uv(a3(s, v0, dach(s, v0))) for s in (a, b)]
            R.stab(g, 'MhLicht', q[0], q[1], .10, -.965, -.95, 'blr')
            m = (a + b) / 2
            LAMPEN_K.append(((m, dach(m, v0) - 1.3, v0), 50.0 + 12 * (b - a)))
    # Boden im Fuß der Spitze, unter den Lamellen durchgehend gepflastert
    V0 = eb((0, 1, 0), (0, -.05, 0))
    B = eb((0, 0, 1), (0, 0, .03))
    q = [ecke(F, W, B), ecke(F, V0, B), ecke(W, V0, B)]
    vieleck(g, 'MhPlatten', q, (0, 1, 0), 2.4)


# ---------------------------------------------------------------- Dach, Hofanbau, Kleinteile
def einziehen(Q, d):
    return [tuple(p) for p in gehrung(Q, -d if inhalt(Q) < 0 else d)]


def dach_keil(g):
    """graue Dachbahn mit breitem hellem Randblech, Oberlichtschlitzen und Lüftern nach dem Luftbild"""
    Q = poly(R, 'T', 'FR', 'S2R', 'M', 'V', 'N', 'B')
    if lmlib.FLACH:
        R.flaeche(g, 'MhDachbahn', Q, 0, None)
        return
    q = einziehen(Q, .8)
    if abs(inhalt(q)) > abs(inhalt(Q)):
        q = einziehen(Q, -.8)
    R.flaeche(g, 'MhDachbahn', q, 0, None if lmlib.GROB else 3.0)
    for i in range(len(Q)):
        j = (i + 1) % len(Q)
        R.flaeche(g, 'MhRandblech', [Q[i], Q[j], q[j], q[i]], .10, None if lmlib.GROB else 3.0)
        if lmlib.GROB:
            continue
        for (a, b), r in (((Q[i], Q[j]), 1), ((q[i], q[j]), -1)):
            t = np.subtract(b, a)
            t = t / np.linalg.norm(t)
            n = np.array([t[1], -t[0]]) * r * (1 if inhalt(Q) > 0 else -1)
            u = -.14 if r > 0 else 0
            g.poly('MhRandblech', [R.p(*a, u), R.p(*b, u), R.p(*b, .10), R.p(*a, .10)], n=R.a * n[0] + R.b * n[1], **N0)
    z = lambda s, v: R.uv(a3(s, v, 23.561 - .11352 * s + .10193 * v))
    for a, b in (((-13.9, -65.7), (-8.4, -46.1)), ((-20.4, -52.9), (-15.6, -52.0)), ((-22.4, -40.5), (-18.2, -22)), ((7.8, -33.6), (20, -37)), ((4, -25.8), (5.5, -19.3)), ((-19.7, -10.8), (-.3, -15.2))):
        p, q_ = np.array(z(*a)), np.array(z(*b))
        R.stab(g, 'MhRandblech', p, q_, 1.35, 0, .26, 'flre')
        R.stab(g, 'MhOberlicht', p, q_, 1.05, .26, .275, 'flre')
        if not lmlib.GROB:
            t = (q_ - p) / np.linalg.norm(q_ - p)
            s = np.array([-t[1], t[0]]) * .52
            for k in np.arange(1.3, np.linalg.norm(q_ - p) - .4, 1.3):
                R.stab(g, 'MhRandblech', p + t * k - s, p + t * k + s, .05, .27, .30, 'flr')
    for s, v, b, t, h in ((-10.7, -67.7, 1.5, 1.3, 1.2), (-14.9, -45.5, 1.5, 1.3, 1.2), (10.9, -30.2, 1.5, 1.3, 1.2), (25, -39, 1.5, 1.3, 1.2), (-23.6, -2.4, 1.5, 1.3, 1.2), (-13.7, -74.5, 2.4, 2.2, .7)):
        y = 23.561 - .11352 * s + .10193 * v
        kiste(g, s, v, b, t, y - .3, y + h, 'MhRandblech')
    if not lmlib.GROB:                                      # Fangstangen des Blitzschutzes an der Vorderkante
        vor, g.grp = g.grp, 'nah'
        a, b = P['T'], P['FR']
        L = np.linalg.norm(b - a)
        for x in np.arange(1.2, 62, 2.35):
            o = a + (b - a) * x / L
            g.tube('MhKante', [o + (0, .08, -.05), o + (0, .34, -.05)], .012, 4, **N0)
        g.grp = vor


def kiste(g, s, v, b, t, y0, y1, mat):
    for w in waende_um(s - b / 2, s + b / 2, v - t / 2, v + t / 2):
        g.rect(w, 0, w.L, y0, y1, 0, mat, **N0)
    deckel(g, mat, eck(s - b / 2, s + b / 2, v - t / 2, v + t / 2), y1)


def anbau(g):
    """Rest des alten Nordtrakts zwischen den Armen: Putzfassade nach Norden, flaches Dach mit Technikkasten"""
    w = Wand([(10.0, -53.0), (-6.0, -53.0)])
    c = 10 - 7.1                                            # Achse der sichtbaren Fenster, vom Osteck gezählt
    tuer = Op(c, 1.34, 0, 1.62, 'arch')
    gross = Op(c, 1.60, 3.62, 6.70)
    halb_ = [Op(c - .49, .66, 8.45, 9.85), Op(c + .49, .66, 8.45, 9.85)]
    ops = [tuer, gross] + halb_
    if lmlib.GROB:
        ops = []
    lochwand(g, w, 0, w.L, SO, HOF + .05, ops, mat=PUTZ, **PQ)
    if not lmlib.GROB:
        for o in [gross] + halb_:
            leibung(g, w, o.a, o.b, o.y0, o.y1, -.30, 0, PUTZ, **PQ)
        holz(g, w, gross.a, gross.b, gross.y0, gross.y1, -.30, 2, 5.55, (4.6,), raum=2)
        for o in halb_:
            holz(g, w, o.a, o.b, o.y0, o.y1, -.30, 1, None, (9.15,), raum=2)
        # Faschen und gerade Verdachung
        g.sweep(PUTZ, [(gross.a, 3.40), (gross.a, 6.70), (gross.b, 6.70), (gross.b, 3.40)], [(.26, 0), (.26, .05), (.05, .05), (.05, .03), (0, .03), (0, -.02)], w=w, plane='v', smooth=False, **PS)
        g.box(w, gross.a - .34, gross.b + .34, 3.40, 3.62, 0, .12, PUTZ, faces='flrtb', **PS)
        g.sweep(PUTZ, [(gross.a - .30, -.02), (gross.a - .30, 0), (gross.b + .30, 0), (gross.b + .30, -.02)], [(0, 7.02), (.05, 7.05), (.07, 7.20), (.20, 7.26), (.24, 7.40), (0, 7.46)], w=w, smooth=False, **PS)
        g.box(w, gross.a - .22, gross.b + .22, 6.98, 7.04, 0, .06, PUTZ, faces='flrb', **PS)
        g.sweep(PUTZ, [(halb_[0].a, 8.45), (halb_[0].a, 9.85), (halb_[1].b, 9.85), (halb_[1].b, 8.45)], [(.16, 0), (.16, .045), (0, .045), (0, -.02)], w=w, plane='v', closed=True, smooth=False, **PS)
        g.sweep('MhStein', tuer.contour(), [(.20, 0), (.20, .05), (0, .05), (0, -.22)], w=w, plane='v', smooth=False, **PS)
        g.between(w, tuer.ss(), tuer.lo(tuer.ss()), tuer.hi(tuer.ss()), -.20, 'MhTorgrau', **N0)
        g.box(w, c - .012, c + .012, 0, 2.28, -.20, -.185, 'MhDunkel', faces='flr', **N0)
        g.box(w, c - .75, c + .75, -.3, .05, -.24, .30, 'MhStein', faces='flrt', **PS)
        for a, b in ((.03, .46), (6.75, 7.15)):              # Lisenen
            g.box(w, a, b, SO, HOF - .3, 0, .07, PUTZ, faces='flr', **PQ)
        fallrohr(g, w, 7.55, y1=HOF - .3)
        for a, b in ((0, tuer.a - .22), (tuer.b + .22, w.L)):
            g.sweep(SOCKEL, [(a, 0), (b, 0)], [(.10, TIEF), (.10, SO), (0, SO + .04)], w=w, smooth=False, age=.5, ash=0)
            g.sweep(PUTZ, [(a, 0), (b, 0)], [(0, 1.10), (.09, 1.12), (.09, 1.24), (.05, 1.28), (0, 1.28)], w=w, smooth=False, **PS)
        g.sweep('MhRandblech', [(0, 0), (w.L, 0)], [(0, HOF - .12), (.06, HOF - .12), (.06, HOF + .10), (-.30, HOF + .12)], w=w, smooth=False, **N0)
    else:
        g.rect(w, 0, w.L, TIEF, SO, 0, SOCKEL, age=.5, ash=0)
    o = Wand([(10.0, -37.0), (10.0, -53.0)])
    g.rect(o, 0, o.L, TIEF, HOF + .05, 0, PUTZ, **PQ)
    if not lmlib.GROB:
        g.sweep('MhRandblech', [(0, 0), (o.L, 0)], [(0, HOF - .25), (.05, HOF - .25), (.05, HOF + .16), (-.75, HOF + .16), (-.75, HOF - .1)], w=o, smooth=False, **N0)
        fallrohr(g, o, o.L - .35, y1=HOF - .3)
    dach_ = [(KEHLE[0], KEHLE[1]), (10.0, -38.1), (10.0, -53.0), (-5.0, -53.0)]
    platte(g, 'MhDachbahn', dach_, HOF - .2, HOF, weite=3.0)
    if lmlib.FLACH:
        return
    kiste(g, .4, -37.8, 12.6, 3.3, HOF - .1, 19.72, 'MhTechnik')
    for s, v, b, t, h in ((1.2, -46.8, 1.5, 1.3, 1.3), (-6.6, -30.2, 1.6, 4.4, 2.6), (-4.0, -33.0, 1.3, 1.1, 1.4), (1.4, -34.3, 1.6, 1.0, 1.0), (-7.2, -25.0, 1.4, 1.4, 1.6)):
        kiste(g, s, v, b, t, HOF - .1, HOF + h, 'MhRandblech' if h < 2 else 'MhTechnik')


def beton_(g):
    """Fußschwelle vor der Lamellenwand und der Betonblock unter dem Überhang"""
    if lmlib.FLACH:
        return
    w = Wand([F.p(*p)[[0, 2]] for p in ((0, 0), (11, 0))])
    for a, b in ((.5, 3.3), (3.6, 6.2), (6.5, 8.6)):
        g.box(w, a, b, -.3, .35, .16, .56, 'MhBeton', faces='flrtb', c=.02 if not lmlib.GROB else 0, **N0)
    k, j = P['K'][[0, 2]], P['J'][[0, 2]]
    e = (j - k) / np.linalg.norm(j - k)
    o = np.array([e[1], -e[0]])
    o = o if o @ np.array([H.n[0], H.n[2]]) > 0 else -o
    a = k + e * 2.0 + o * 3.1
    b = a + e * 4.4
    w = Wand([a, b])
    g.box(w, 0, w.L, -.3, .46, -.24, .24, 'MhBeton', faces='flrtb', c=.02 if not lmlib.GROB else 0, **N0)
    if not lmlib.GROB:
        g.kol([tuple(w.xz(s, d)) for s, d in ((0, -.24), (0, .24), (w.L, .24), (w.L, -.24))], -.3, .46)


def kollision(g):
    for e, n in ((F, ('L', 'FG', 'FR', 'T')), (W, ('K', 'L', 'T', 'B')), (H, ('K', 'J', 'N', 'B')), (I, ('J', 'N', 'V', 'VH', 'IH', 'IG')), (S1, ('S1A', 'SF', 'M', 'S1O')), (S2, ('SF', 'S2E', 'S2R', 'M')),
                 (O, ('VH', 'V', 'M', 'S1O', 'OH'))):
        Q = [e.uv(P[x]) for x in n]
        for t in lmlib.ear_clip(Q):
            g.col += [tuple(e.p(*Q[i])) for i in t]
    Q = poly(R, 'T', 'FR', 'S2R', 'M', 'V', 'N', 'B')
    for t in lmlib.ear_clip(Q):
        g.col += [tuple(R.p(*Q[i])) for i in t]
    g.kol([(10.0, -37.0), (10.0, -53.0), (-5.0, -53.0), KEHLE], TIEF, HOF)


def strahler():
    return lampen_ort(LAMPEN_K, INFO['mitte'])


def bau():
    LAMPEN_K.clear()
    g = Geo()
    huelle(g)
    geschlossen(g)
    kanten(g)
    tueren(g)
    gerippe(g)
    raum(g)
    dach_keil(g)
    anbau(g)
    beton_(g)
    if not lmlib.GROB:
        kollision(g)
    return an_ort(g, INFO['mitte'])


if __name__ == '__main__':
    werte()
