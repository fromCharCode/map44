"""Palais im Großen Garten (Johann Georg Starcke, 1678 bis 1683): gemeinsame Achsen, Maße und Bauglieder.

Der Bau ist zu beiden Achsen symmetrisch. U läuft entlang der Hauptallee nach Südosten, V quer dazu nach Südwesten, der Ursprung liegt in
der Mitte des Baus. Modelliert sind ein Flügel (V > 0) und eine Hälfte des Mittelbaus (U > 0), das Spiel setzt beide ein zweites Mal um 180 Grad
gedreht. Umriss LoD2, Höhen und Achsen aus der eingemessenen Südwestfront und dem Südostfoto; das Oberflächenmodell zeigt nur das Gerüst von 2024.
"""
from jhlib import *
from jhlib import _r
from albertinumlib import rautengitter

W0 = math.radians(33.056)
EU, EV, O_ = np.array([math.cos(W0), math.sin(W0)]), np.array([-math.sin(W0), math.cos(W0)]), np.array([2261.992, 1438.377])
SU, SO_, RA, RG, DA = 'SteinPalaisUnten', 'SteinPalais', 'RahmenOliv', 'TuerOliv', 'BlechPalais'
FU, SL, GU, GO, BZ, FO, KA, AR, FR, ZS, GK, AT, AO, TR = .35, 1.44, 6.72, 7.20, 8.45, 11.20, 12.70, 13.05, 13.40, 13.90, 14.25, 14.62, 17.05, 17.35
# Fuß, Sockel, Gurtgesims, Brüstung, Fenstersturz, Kapitelle, Architrav, Fries, Kranzgesims, Attikasockel, Attikagesims, Traufe
QH = .48                                                           # Schichthöhe der Rustika, Sockel und Gurt liegen auf dem Raster
DO, DA_ = -.05, -.11                                               # Rücksprung von Obergeschoss und Attika
KW, KP, KG = dict(age=.24, ash=1.0), dict(age=.34, ash=0), dict(age=.52, ash=0)
KD = dict(age=.80, ash=0)                                          # vom Regen geschwärzte Kleinteile


class Geo(Geo):
    """Baukasten mit eigenem Sandstein: g.st gilt für alles, was die gemeinsamen Bauglieder als 'Stone' anlegen"""
    st = SO_

    def add(self, mat, *a, **k):
        super().add(self.st if mat == 'Stone' else mat, *a, **k)

    def fig(self, name, x, y, z, yaw, scale=1.0, mat=None):
        super().fig(name, x, y, z, yaw, scale, mat or self.st)


def netz(ox, oz):
    """Umrechnung Gebäudeachsen -> Modellmeter"""
    def H(u, v):
        p = O_ + u * EU + v * EV
        return float(p[0] - ox), float(p[1] - oz)
    return H


def figur(g, name, w, s, y, d, sk=1.0, mat=None, yaw=0.0):
    x, _, z = _r(w, s, y, d)
    g.fig(name, x, y, z, w.yaw(s) + yaw, sk, mat)


def ringzug(H, P):
    """geschlossener Umriss in Modellmetern mit außen liegender Normale"""
    R = [H(*p) for p in P]
    return R if flaeche2(R) < 0 else R[::-1]


# ---------------------------------------------------------------- Steine
def stein(g, w, P, d0, d1, fase=.025, **k):
    """einzelner Werkstein: Vieleck P in der Wandebene (Uhrzeigersinn), vorstehend von d0 bis d1, Kanten gefast"""
    k = k or KP
    P = [tuple(map(float, p)) for p in P]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0:
        P = P[::-1]
    n = len(P)
    inn = []
    for i in range(n):                                             # Kanten um die Fase nach innen versetzen
        a, b, c = np.array(P[i - 1]), np.array(P[i]), np.array(P[(i + 1) % n])
        e, f = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b)
        m, q = np.array([e[1], -e[0]]), np.array([f[1], -f[0]])
        h = m + q
        inn.append(tuple(b + h * fase / max(.35, 1 + m @ q)))
    g.sweep('Stone', P, [(0, d0), (0, d1 - fase), (-fase, d1)], w=w, plane='v', closed=True, fest=True, **k)
    V, N = w.map(np.array([p[0] for p in inn]), np.array([p[1] for p in inn]), np.full(n, d1), np.repeat([[0, 0, 1.0]], n, 0))
    g.add('Stone', V, N, np.array(inn), [(0, i, i + 1) for i in range(1, n - 1)], **k)


def faecher(g, w, c, yk, r, oben, d=.05, n=5, von=36, aussen=1.75, breit=1.0):
    """Keilsteine über einem Bogen bis unter das Gurtgesims; der mittlere ist breiter, steht weiter vor und reicht bis oben"""
    A = np.linspace(von, 180 - von, n + 1)
    A = 90 + (A - 90) * (1 + .10 * np.cos(np.radians(A - 90) * 2))
    for i in range(n):
        a0, a1 = math.radians(A[i] + .9), math.radians(A[i + 1] - .9)
        mitte = i == n // 2
        R = r * aussen * (1.35 if abs(i - n // 2) == 1 else 1.0)

        def P(a, q):
            f = min(q, (oben - yk) / max(.05, math.sin(a))) if q > r else r
            return c - f * math.cos(a) * breit, yk + f * math.sin(a)
        R = 9.0 if mitte or abs(i - n // 2) == 1 else R
        Q = [P(a0, r), P(a0, R), P(a1, R), P(a1, r)]
        if a1 - a0 > .3 and r > .8:
            Q.append(P((a0 + a1) / 2, r))
        stein(g, w, Q, -.02, d + (.09 if mitte else .02), **KP)


def bossen(g, w, s0, s1, frei=(), y0=SL, y1=GU, vor=.05, enden=(0, 0)):
    """Bandrustika: Schichten mit tiefen Lagerfugen; frei = [(Mitte, f(y) -> halbe Breite)] spart Öffnungen samt Keilsteinen aus"""
    if lmlib.GROB:
        return
    n = int(round((y1 - y0) / QH))
    for i in range(n):
        u, o = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        T = [(s0, s1)]
        for c, f in frei:
            h = max(f(u + .05), f((u + o) / 2), f(o - .05))
            if h <= 0:
                continue
            T = [t for a, b in T for t in ((a, min(b, c - h)), (max(a, c + h), b)) if t[1] - t[0] > .06]
        for a, b in T:
            m = [(a + .30, 0), (b - .30, 0)] if b - a > 1.2 else []       # Randstreifen: gebackene Verschattung an Hausecken bleibt schmal
            g.sweep('Stone', [(a, 0)] + m + [(b, 0)], [(0, u + .012), (vor - .022, u + .016), (vor, u + .040), (vor, o - .040), (vor - .022, o - .016), (0, o - .012)], w=w, caps=True, smooth=False, uvy=True, **KW)


def muschelfeld(g, w, c, y, r, h, d, mat='Stone', rippen=11):
    """flache Muschel im Bogenfeld über den Erdgeschossfenstern: Rippen strahlen vom Schloss nach oben"""
    m = rippen * (2 if lmlib.GROB else 4)
    a, q = np.linspace(0, math.pi, m + 1), np.array([.10, .35, .62, .86, 1.0])
    A, Q = np.meshgrid(a, q, indexing='ij')
    we = np.cos(A * rippen)
    S, Y = c - r * np.cos(A) * Q, y + h * np.sin(A) * Q
    D = d + .16 * Q ** 1.6 + .035 * we * Q
    P = w.map(S, Y, D, np.broadcast_to([0, 0, 1.0], S.shape + (3,)))[0]
    da, dq = np.gradient(P, axis=0), np.gradient(P, axis=1)
    N = np.cross(da, dq)
    N /= np.maximum(1e-9, np.linalg.norm(N, axis=-1, keepdims=True))
    v = w.map(np.array([c]), np.array([y]), np.zeros(1), np.array([[0, 0, 1.0]]))[1][0]
    N *= np.sign((N @ v).sum())
    g.grid(mat, P, N, np.stack([S, Y], -1), age=.40, ash=0)
    g.scheibe(w, c, y + .02, [(.12, d + .02), (.10, d + .10), (0, d + .14)], 9, mat, age=.4, ash=0)


# ---------------------------------------------------------------- Balustraden
def docken(g, w, s0, s1, y0, y1, d, n, r=.088, tief=.26):
    """Brüstung vor einem Fenster: Fußplatte, Docken, Handlauf"""
    g.box(w, s0, s1, y0, y0 + .10, d - tief / 2, d + tief / 2, faces='ft', **KP)
    g.box(w, s0, s1, y1 - .13, y1, d - tief / 2 - .02, d + tief / 2 + .03, faces='ftb', **KG)
    if lmlib.GROB:
        g.rect(w, s0, s1, y0 + .1, y1 - .13, d - .05, 'Stone', **KG)
        return
    v = g.grp
    for grp, sg in (('nah', 8), ('fern', 4)):
        g.grp = grp
        for i in range(n):
            x, z = w.xz(s0 + (s1 - s0) * (i + .5) / n, d)
            if sg == 8:
                g.baluster(x, z, y0 + .10, y1 - y0 - .23, r, 8, 'Stone', **KP)
            else:
                g.lathe('Stone', (x, z), [(r * .8, y0 + .1), (r * .9, y0 + (y1 - y0) * .42), (r * .5, y1 - .13)], 4, **KP)
    g.grp = v


# ---------------------------------------------------------------- Ordnungen
def ionkapitell(g, w, s, b, d0, d1, y0, y1, rund=False):
    """ionisches Kapitell mit schweren Voluten und Tuchbogen dazwischen; b = Schaftbreite, d1 = Vorderkante des Schafts"""
    h = y1 - y0
    if rund:
        m = (d0 + d1) / 2
        g.lathe('Stone', (s, m), [(b * .46, y0), (b * .52, y0 + .10 * h), (b * .46, y0 + .16 * h), (b * .47, y0 + .42 * h), (b * .60, y0 + .66 * h), (b * .60, y0 + .76 * h)], 16, w=w, **KG)
        g.box(w, s - b * .62, s + b * .62, y0 + .74 * h, y1, d0 - b * .10, d1 + b * .12, c=.02, **KG)
    else:
        g.box(w, s - b * .56, s + b * .56, y0 + .02 * h, y0 + .14 * h, d0, d1 + .025, faces='flrtb', **KG)
        g.box(w, s - b * .52, s + b * .52, y0 + .52 * h, y0 + .76 * h, d0, d1 + .05, faces='flrtb', **KG)
        g.box(w, s - b * .62, s + b * .62, y0 + .74 * h, y1, d0, d1 + .10, faces='flrtb', c=.02, **KG)
    if lmlib.GROB:
        return
    v, g.grp = g.grp, 'nah'
    r = min(.15, .42 * h)
    for q in (-1, 1):
        c = s + q * (b * .56)
        g.scheibe(w, c, y0 + .50 * h, [(r, d1 - .10), (r, d1 + .075), (r * .78, d1 + .095), (r * .66, d1 + .050), (r * .40, d1 + .060), (r * .30, d1 + .110), (0, d1 + .12)], 12, **KG)
        if rund:
            g.scheibe(w, c, y0 + .50 * h, [(r, d1 - .10), (r, d0 + .06)], 12, **KG)
    T = np.linspace(-1, 1, 7)
    g.tube('Stone', [_r(w, s + t * b * .40, y0 + h * (.40 - .34 * (1 - t * t)), d1 + .045) for t in T], [.018 + .022 * (1 - t * t) for t in T], 6, **KG)
    g.scheibe(w, s, y0 + .84 * h, [(.055, d1 + .08), (.045, d1 + .13), (0, d1 + .145)], 7, **KG)
    g.grp = v


def pilaster(g, w, s0, s1, d=DO, vor=.12, y0=BZ, y1=AR):
    """Pilaster auf hohem Postament, attische Basis, ionisches Kapitell"""
    s, b = (s0 + s1) / 2, s1 - s0
    a, e = s0 - .07, s1 + .07
    # Postament mit Fuß- und Deckprofil
    g.sweep('Stone', [(a, d - .02), (a, d + vor + .05), (e, d + vor + .05), (e, d - .02)], [(.05, GO - .02), (.05, GO + .20), (0, GO + .26), (0, y0 - .20), (.045, y0 - .14), (.055, y0 - .03), (0, y0)], w=w, **KP)
    g.box(w, a, e, y0 - .01, y0, d, d + vor + .05, faces='t', **KG)
    g.pilaster(w, s, b, d + vor, y0, KA + .02, hb=.22, hc=.01, cap=False, **KP)
    ionkapitell(g, w, s, b, d, d + vor, KA, y1)


def pilasterpaar(g, w, s0, s1, br, d=DO, schnur=True, vor=.12):
    """zwei Pilaster, dazwischen ein Streifen mit Fruchtschnüren in Unter- und Oberfeld"""
    pilaster(g, w, s0, s0 + br, d, vor)
    pilaster(g, w, s1 - br, s1, d, vor)
    m, k = (s0 + s1) / 2, s1 - s0 - 2 * br
    if schnur and k > .3:
        sk = min(1.0, k / .52)
        figur(g, 'pg_schnur', w, m, 11.22, d, sk)
        figur(g, 'pg_schnur_s', w, m, 12.72, d, sk * .95)
        figur(g, 'pg_schnur_s', w, m, 8.32, d, sk * .72)


def saeule(g, w, s, d, r, y0, y1, hk=.38):
    """freistehende Säule mit attischer Basis und ionischem Kapitell"""
    g.box(w, s - r * 1.4, s + r * 1.4, y0, y0 + .12, d - r * 1.4, d + r * 1.4, faces='flrtb', **KP)
    g.box(w, s - r * 1.4, s + r * 1.4, y0, y0 + .12, d - r * 1.4, d - r * 1.4 + .001, faces='l', **KP)
    g.column((s, d), r, y0 + .12, y1 - hk + .03, w=w, hb=r * .80, hc=.01, cap=False, segs=20, trommel=1.6, **KP)
    ionkapitell(g, w, s, r * 1.80, d - r * .88, d + r * .88, y1 - hk, y1, True)


# ---------------------------------------------------------------- Fenster
FASCHE = [(.17, 0), (.17, .045), (.12, .060), (.05, .045), (.02, .055), (0, .035)]


def fenster(g, w, s, br, y0, y1, d, art='rect', cols=2, rows=5, tief=.34, frame=FASCHE, raum=2, rise=None, bank=False, ohren=False):
    """Fenster mit profiliertem Gewände; gibt die Öffnung für die Wand zurück"""
    o = Op(s, br, y0, y1, art, rise)
    g.raum = raum
    g.fenster(w, o, tief, d=d, frame=frame, glas='GlasHaus', cols=cols, rows=rows, bar=.034, rahmen=.075, holz=RA, sill=False, **KP)
    g.raum = 0
    if bank:
        g.box(w, o.a - .20, o.b + .20, y0 - .10, y0, d - .02, d + .10, faces='flrtb', c=.015, **KG)
    return o


def tuerblatt(g, w, s, br, y0, y1, d, mat=RG):
    """zweiflügelige Tür mit je drei Füllungen"""
    tuer(g, w, s, br, y0, y1, d, 2, 3, mat)


def gurtprofil(y0=GU, y1=GO, aus=.30):
    h = y1 - y0
    return [(.0, y0), (.03, y0), (.03, y0 + .22 * h), (.09, y0 + .30 * h), (.12, y0 + .40 * h), (aus - .03, y0 + .46 * h), (aus - .03, y0 + .72 * h), (aus, y0 + .80 * h), (aus, y0 + .90 * h), (aus - .04, y0 + .92 * h), (DO, y1)]


def kranzprofil(aus=.55):
    """Architrav mit zwei Faszien, glatter Fries, Zahnschnitt und Kranzplatte"""
    d = DO + .10
    return [(DO, AR), (d, AR), (d, AR + .14), (d + .03, AR + .15), (d + .03, FR - .07), (d + .08, FR - .04), (d + .08, FR), (d - .02, FR + .01), (d - .02, ZS - .03), (d + .04, ZS), (d + .04, ZS + .13), (d + .13, ZS + .15), (d + .14, ZS + .19),
            (aus - .07, ZS + .20), (aus - .07, ZS + .28), (aus, GK - .03), (aus, GK - .005), (aus - .05, GK + .02), (DA_, GK + .07)]


def attikaprofil(aus=.38):
    return [(DA_, 16.62), (DA_ + .05, 16.63), (DA_ + .05, 16.72), (DA_ + .13, 16.78), (aus - .10, 16.84), (aus - .10, 16.94), (aus, 17.02), (aus, AO), (aus + .02, AO + .02)]


RINNE = [(.34, AO + .02), (.52, AO + .03), (.54, AO + .15), (.50, AO + .17), (.40, AO + .10), (.30, TR)]


def zahnschnitt(g, w, s0, s1, d=DO + .14, step=.19):
    if lmlib.GROB:
        return
    v, g.grp = g.grp, 'nah'
    n = max(1, round((s1 - s0) / step))
    for i in range(n):
        s = s0 + (s1 - s0) * (i + .5) / n
        g.box(w, s - .058, s + .058, ZS + .015, ZS + .135, d, d + .075, faces='flrb', **KG)
    g.grp = v


def simse(g, w, s0=0.0, s1=None, caps=False, vor=0.0, ranken_=True, was=(0, 1, 2, 3, 4)):
    """alle durchlaufenden Gesimse eines Wandzugs, an den Ecken auf Gehrung; Zahnschnitt und Ranken je gerader Strecke"""
    s1 = w.L if s1 is None else s1
    T = ((gurtprofil(), 'Stone', KG), (kranzprofil(), 'Stone', KG), (attikaprofil(), 'Stone', KG), ([(DA_, GK + .05), (DA_ + .06, GK + .06), (DA_ + .06, AT - .06), (DA_, AT)], 'Stone', KG), (RINNE, 'BlechDunkel', N0))
    for prof, mat, k in (T[i] for i in was):
        zugleiste(g, mat, w, s0, s1, vor, prof, caps, **k)
    K = [s0] + [float(c) for c in w.c[1:-1] if s0 < c < s1] + [s1]
    for a, b in zip(K, K[1:]) if 1 in was else ():
        zahnschnitt(g, w, a + .02, b - .02, vor + DO + .14)
        if ranken_ and b - a > 1.2:
            ranke(g, w, a + .10, b - .10, FR + .04, ZS - .06, vor + DO + .08)


# ---------------------------------------------------------------- Fassadenabschnitt
def attika_nische(g, w, s, y, r, d, bueste, tuch=True, mat='Stone'):
    """runde Nische mit Brustbild, von einem gerafften Tuch gerahmt; gibt die Öffnung zurück"""
    o = Op(s, 2 * r, y - r, y + r, 'oval')
    n = 14 if lmlib.GROB else 26
    a, q = np.linspace(0, 2 * math.pi, n + 1), np.linspace(0, 1, 3 if lmlib.GROB else 6) * math.pi / 2
    A, Q = np.meshgrid(a, q, indexing='ij')
    tief = r * .62
    S, Y, D = s + r * np.cos(A) * np.cos(Q), y + r * np.sin(A) * np.cos(Q), d - tief * np.sin(Q)
    N = np.stack([-np.cos(A) * np.cos(Q) * tief, -np.sin(A) * np.cos(Q) * tief, np.sin(Q) * r], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    V, M = w.map(S, Y, D, N)
    g.grid(mat, V, M, np.stack([S, Y], -1), **KP)
    g.sweep(mat, [(s + r * math.cos(t), y + r * math.sin(t)) for t in a[:-1]][::-1], [(.13, d), (.13, d + .05), (.07, d + .075), (.02, d + .05), (0, d + .02), (0, d - .03)], w=w, plane='v', closed=True, fest=True, **KP)
    k = r / .84
    if tuch:
        figur(g, 'pg_tuch', w, s, y, d + .02, k)
    figur(g, bueste, w, s, y - r * .92, d - .06, 1.18 * k)
    return o


def og_achse(g, w, s, d=DO, kopf='pg_kopf_a'):
    """mittleres Bogenfenster mit Balustrade, Kopf mit Tuch über dem Scheitel und Fruchtschnüren an den Gewänden"""
    o = fenster(g, w, s, 1.50, GO + .06, 11.45, d, 'arch', cols=3, rows=6, tief=.46, frame=[(.12, 0), (.12, .05), (.03, .06), (0, .03)])
    docken(g, w, o.a, o.b, GO + .06, 8.38, d - .14, 5)
    for q in (-1, 1):
        a, b = sorted((s + q * .80, s + q * 1.24))
        g.box(w, a, b, BZ, 12.12, d - .02, d + .05, faces='flrt', c=.012, **KP)
        g.box(w, a - .02, b + .02, GO + .02, BZ - .02, d - .02, d + .10, faces='flrt', c=.015, **KP)
        figur(g, 'pg_schnur', w, (a + b) / 2, 11.05, d + .05, .92)
    figur(g, kopf, w, s, 12.30, d + .04, .93)
    return o


def kopf(g, w, a, art, bue=0, d=0.0, breite=10.1):
    """Fassadenabschnitt von 10,1 m: Rustika, Pilasterpaare an den Seiten, drei Fenster, Attika mit Büste.
    art = 'stirn' (Tür), 'seite' (vergitterte Fenster und Nischenfigur) oder 'hof' (nur Keilsteine)"""
    m, e = a + breite / 2, a + breite
    st, g.st = g.st, SU
    ops, frei = [], []
    if art == 'seite':
        for q in (-1, 1):
            c = m + q * 2.20
            o = Op(c, 1.56, FU, 4.95, 'arch', .80)
            g.fenster(w, o, .50, d=d, frame=[(.10, 0), (.10, .045), (0, .045)], glas=None, sill=False, **KP)
            ops.append(o)
            g.raum = 2
            g.fenster(w, Op(c, 1.56, 1.98, 4.93), .46, d=d, glas='GlasHaus', cols=2, rows=5, bar=.034, rahmen=.075, holz=RA, sill=False, **KP)
            g.raum = 0
            rautengitter(g, w, Op(c, 1.54, 2.02, 4.92), d - .20, step=.24, mat='Eisen')
            g.box(w, o.a, o.b, 4.90, 4.99, d - .52, d - .06, faces='ftb', **KG)
            muschelfeld(g, w, c, 4.99, .77, .74, d - .36)
            g.rect(w, o.a, o.b, FU, 1.98, d - .47, 'Stone', **KG)
            g.box(w, o.a, o.b, FU, 1.12, d - .5, d + .04, faces='ft', **KP)
            docken(g, w, o.a, o.b, 1.12, 1.98, d - .16, 5, .080)
            faecher(g, w, c, 4.95, .90, GU, d + .05)
            frei.append((c, lambda y: .80 if y < 4.95 else .95 + (y - 4.95) * .62))
        n = Op(m, 1.24, FU, 4.85, 'arch')
        ops.append(n)
        g.nische(w, n, .60, d=d, segs=8, **KP)
        frei.append((m, lambda y: .64 if y < 4.85 else .75 + (y - 4.85) * .60))
        faecher(g, w, m, 4.85, .68, GU, d + .05, von=40)
        muschelfeld(g, w, m, 4.86, .60, .60, d - .50, rippen=9)
        g.sweep('Stone', [(m - .36, d - .52), (m - .36, d + .16), (m + .36, d + .16), (m + .36, d - .52)], [(.06, FU), (.06, 1.18), (0, 1.26), (0, 1.90), (.05, 1.96), (.05, 2.08)], w=w, caps=False, **KP)
        g.box(w, m - .41, m + .41, 2.07, 2.08, d - .5, d + .21, faces='t', **KG)
        figur(g, ('ariadne', 'bacchus')[bue % 2], w, m, 2.08, d - .12, 1.92)
    elif art == 'stirn':
        o = Op(m, 1.30, .80, 3.92)
        ops.append(o)
        g.fenster(w, o, .42, d=d, frame=[(.30, 0), (.30, .13), (.24, .17), (.10, .15), (.06, .10), (0, .10)], glas=None, sill=False, **KP)
        tuerblatt(g, w, m, 1.30, .92, 3.92, d - .36)
        g.box(w, m - 1.0, m + 1.0, FU, .92, d - .4, d + .16, faces='flrt', c=.02, **KP)
        # Dreiecksgiebel auf Kragsteinen
        for q in (-1, 1):
            lmlib.konsole(g, w, m + q * .84, 3.86, 4.58, .22, .26, base=d, **KP)
        g.box(w, m - .72, m + .72, 4.20, 4.60, d - .02, d + .10, faces='flrb', **KP)
        g.sweep('Stone', [(m - 1.12, d - .02), (m - 1.12, d + .12), (m + 1.12, d + .12), (m + 1.12, d - .02)], [(0, 4.56), (.04, 4.60), (.14, 4.64), (.16, 4.70), (.02, 4.74)], w=w, caps=True, **KG)
        lmlib.haube(g, w, m, 4.74, 2.44, 'drei', .56, .15, .30, base=d, **KG)
        giebelfeld(g, w, m, 4.72, 2.30, .60, d + .10)
        stein(g, w, [(m - .13, 4.60), (m - .19, 5.42), (m + .19, 5.42), (m + .13, 4.60)], d, d + .22, **KP)
        frei += [(m, lambda y: 1.0 if y < 4.55 else 1.30 if y < 4.9 else 1.0 if y < 5.4 else .92 + (y - 5.4) * .45)]
        faecher(g, w, m, 4.62, .86, GU, d + .05, von=42)
    else:
        frei.append((m, lambda y: 0 if y < 5.05 else .55 + (y - 5.05) * .52))
        faecher(g, w, m, 4.55, .62, GU, d + .05, von=42)
        stein(g, w, [(m - .30, 5.05), (m - .42, 5.20), (m + .42, 5.20), (m + .30, 5.05)], d - .01, d + .06, **KP)
    wandstreifen(g, w, a, e, FU, GU + .05, ops, d, **KW)
    bossen(g, w, a, e, frei, vor=d + .05)
    sockelzug(g, w, a, e, [(o.a, o.b) for o in ops if o.y0 < SL], d)
    g.st = st
    # Obergeschoss
    ops = [og_achse(g, w, m, d + DO, ('pg_kopf_a', 'pg_kopf_b')[bue % 2])]
    for q in (-1, 1):
        c = m + q * 2.175
        ops.append(fenster(g, w, c, 1.36, BZ + .03, FO, d + DO, cols=2, rows=5, bank=True))
        figur(g, 'pg_feston', w, c, 12.55, d + DO, .95)
        putzfeld_(g, w, c, 1.46, GO + .30, BZ - .22, d + DO)
        figur(g, 'pg_brust', w, c, 7.86, d + DO, .92)
    wandstreifen(g, w, a, e, GO - .01, AR + .02, ops, d + DO, **KW)
    for q in (-1, 1):
        s0, s1 = sorted((m + q * 5.05 - q * .12, m + q * 3.12))
        pilaster(g, w, *sorted((m + q * 4.93, m + q * 4.24)), d + DO)
        pilaster(g, w, *sorted((m + q * 3.66, m + q * 3.16)), d + DO, .08)
        c = m + q * 3.95
        figur(g, 'pg_schnur', w, c, 11.22, d + DO, .95)
        figur(g, 'pg_schnur_s', w, c, 12.70, d + DO, .92)
        figur(g, 'pg_schnur_s', w, c, 8.30, d + DO, .66)
    attika(g, w, a, e, m, 2.175, d, ('pg_bueste_a', 'pg_bueste_b', 'pg_bueste_c')[bue % 3])


def attika(g, w, a, e, m, x, d, bueste, r=.84, br=1.30, lisenen=(4.93, 4.24, 3.66, 3.16), schnuere=True):
    """Attikageschoss: Fenster zu beiden Seiten der Rundnische, Lisenen mit Fruchtschnüren an den Enden"""
    D = d + DA_
    ops = [attika_nische(g, w, m, 15.58, r, D, bueste)]
    for q in (-1, 1):
        c = m + q * x
        ops.append(fenster(g, w, c, br, 14.90, 16.20, D, cols=2, rows=3, bank=True, frame=[(.12, 0), (.12, .035), (.04, .045), (0, .02)]))
        figur(g, 'pg_brust', w, c, 16.44, D, .78)
        L = lisenen
        for i, j in zip(L[::2], L[1::2]):
            s0, s1 = sorted((m + q * i, m + q * j))
            g.box(w, s0, s1, AT - .02, 16.64, D - .02, D + .06, faces='flrt', c=.012, **KP)
        if schnuere and len(L) > 2:
            figur(g, 'pg_schnur_k', w, m + q * (L[1] + L[2]) / 2, 16.36, D, .92)
    wandstreifen(g, w, a, e, AT - .02, 16.68, ops, D, **KW)


def putzfeld_(g, w, s, br, y0, y1, d):
    """vertieft wirkendes Feld mit schmaler Leiste"""
    g.sweep('Stone', [(s - br / 2, y0), (s - br / 2, y1), (s + br / 2, y1), (s + br / 2, y0)], [(.05, 0), (.05, .025), (.02, .035), (0, .012), (0, 0)], w=w, plane='v', closed=True, base=d, **KP)


def wandstreifen(g, w, a, e, y0, y1, ops, d, rand=.28, **k):
    """Lochwand mit schmalen Randstreifen, aus demselben Grund wie bei der Rustika"""
    lochwand(g, w, a + rand, e - rand, y0, y1, ops, d=d, **k)
    for s0, s1 in ((a, a + rand), (e - rand, e)):
        g.rect(w, s0, s1, y0, y1, d, 'Stone', **k)


def sockelzug(g, w, s0, s1, luecken=(), d=0.0):
    a = s0
    for u, o in sorted(luecken) + [(s1, s1)]:
        if u - a > .05:
            g.sweep('Stone', [(a, d), (u, d)], [(.10, FU), (.10, SL - .12), (.07, SL - .06), (.0, SL + .02)], w=w, caps=True, **KG)
        a = o


# ---------------------------------------------------------------- Dach
def dachband(g, H, A, B, ya, yb, mat=DA, alt=.45):
    """Dachfläche zwischen zwei Kantenzügen in Gebäudeachsen (offene Züge gleicher Punktzahl)"""
    for a, b, c, e in zip(A, A[1:], B, B[1:]):
        P = [(*H(*a), ya), (*H(*b), ya), (*H(*c), yb), (*H(*e), yb)]
        P = [(x, y, z) for x, z, y in P]
        if math.hypot(P[0][0] - P[1][0], P[0][2] - P[1][2]) < .01:
            continue
        dachflaeche(g, P[0], P[1], P[2], P[3], mat, 3, alt)


def gratleiste(g, H, *P, mat=DA, r=.055):
    """Blechwulst auf First und Graten: P = [(u, v, y)]"""
    if lmlib.FLACH:
        return
    Q = []
    for a, b in zip(P, P[1:]):
        n = max(1, int(math.dist(a, b) / 2.5))
        Q += [tuple(np.array(a) + (np.array(b) - np.array(a)) * i / n) for i in range(n)]
    Q.append(P[-1])
    g.tube(mat, [(H(u, v)[0], y, H(u, v)[1]) for u, v, y in Q], r, 6, age=.5, ash=0)


def kleine_gaube(g, w, s, y, tief, mat='Stone', holz=RA):
    """steinerne Gaube mit Dreiecksgiebel und Kugel; Vorderkante bei d = 0, läuft ins Dach"""
    b, h = 1.0, 1.25
    o = Op(s, .62, y + .28, y + 1.08)
    g.raum = 2
    g.fenster(w, o, .14, d=0, frame=[(.08, 0), (.08, .03), (0, .02)], glas='GlasHaus', cols=2, rows=2, bar=.03, rahmen=.05, holz=holz, sill=False, **KP)
    g.raum = 0
    g.panel(w, s - b / 2, s + b / 2, y, y + h, [o], d=0, mat=mat, **KP)
    for q in (-1, 1):
        x = s + q * b / 2
        P = [_r(w, x, y, 0), _r(w, x, y + h, 0), _r(w, x, y + h, -tief), _r(w, x, y, -tief)]
        n = w.at(np.array([s]))[1][0]
        g.poly(mat, P, n=(-n[1] * -q, 0, n[0] * -q) if False else tuple(np.array(_r(w, s + q, 0, 0)) - np.array(_r(w, s, 0, 0))), **KP)
    g.sweep(mat, [(s - b / 2 - .06, -.3), (s - b / 2 - .06, .04), (s + b / 2 + .06, .04), (s + b / 2 + .06, -.3)], [(0, y + h - .04), (.05, y + h), (.12, y + h + .05), (.12, y + h + .11), (0, y + h + .13)], w=w, caps=True, **KG)
    lmlib.haube(g, w, s, y + h + .12, b + .34, 'drei', .34, .10, .16, **KG)
    giebelfeld(g, w, s, y + h + .10, b + .2, .34, .03)
    e = y + h + .56
    for q in (-1, 1):
        g.dach(DA, [_r(w, s + q * (b / 2 + .18), y + h + .20, .16), _r(w, s, e, .16), _r(w, s, e, -tief - .5), _r(w, s + q * (b / 2 + .18), y + h + .20, -tief - .5)], age=.45, ash=1.0)
    x, z = w.xz(s, -.02)
    g.lathe(mat, (x, z), [(.10, e - .05), (.07, e + .08), (.055, e + .13), (.13, e + .22), (.165, e + .33), (.13, e + .44), (.03, e + .50), (.0, e + .52)], 6 if lmlib.GROB else 12, **KD)


def giebelgaube(g, w, s, y, tief, mat='Stone'):
    """große Gaube über den Stirnseiten: Fenster zwischen Voluten, geschweifter Giebel mit Muschel und Aufsatz; Vorderkante d = 0"""
    b, h = 1.62, 2.05
    o = Op(s, 1.06, y + .40, y + 1.52, 'seg', .16)
    g.raum = 2
    g.fenster(w, o, .20, d=0, frame=[(.12, 0), (.12, .05), (.03, .06), (0, .03)], glas='GlasHaus', cols=3, rows=3, bar=.034, rahmen=.055, holz=RA, sill=False, **KP)
    g.raum = 0
    g.panel(w, s - b / 2, s + b / 2, y, y + h, [o], d=0, mat=mat, **KP)
    ri = np.array(_r(w, s + 1, 0, 0)) - np.array(_r(w, s, 0, 0))
    for q in (-1, 1):
        x = s + q * b / 2
        g.poly(mat, [_r(w, x, y, 0), _r(w, x, y + h, 0), _r(w, x, y + h, -tief), _r(w, x, y, -tief)], n=tuple(ri * q), **KP)
        # seitliche Volutenwange, in der Ansicht S-förmig
        P = [(s + q * (b / 2 - .02), y + 1.92), (s + q * (b / 2 + .10), y + 1.80), (s + q * (b / 2 + .12), y + 1.45), (s + q * (b / 2 + .24), y + 1.00), (s + q * (b / 2 + .48), y + .62), (s + q * (b / 2 + .62), y + .34), (s + q * (b / 2 + .56), y + .08), (s + q * (b / 2 - .02), y + .02)]
        wange(g, w, P, -.24, .06, mat)
        g.scheibe(w, s + q * (b / 2 + .38), y + .32, [(.23, .04), (.22, .11), (.14, .08), (.09, .10), (0, .15)], 12, mat, **KG)
        g.scheibe(w, s + q * (b / 2 + .04), y + 1.74, [(.13, .04), (.12, .10), (.06, .09), (0, .13)], 10, mat, **KG)
    # geschweiftes Gesims
    t = np.linspace(-1, 1, 9 if lmlib.GROB else 21)
    B = b / 2 + .24
    P = [(s + B * u, y + h + .06 + .34 * (.5 + .5 * math.cos(math.pi * u)) ** 1.2) for u in t]
    g.sweep(mat, P, [(.18, 0), (.18, .24), (.13, .24), (.10, .16), (.05, .13), (0, .07), (0, 0)], w=w, plane='v', caps=True, **KG)
    V, N = w.map(np.array([p[0] for p in P] + [s + B, s - B]), np.array([p[1] + .03 for p in P] + [y + h - .06] * 2), np.full(len(P) + 2, .02), np.repeat([[0, 0, 1.0]], len(P) + 2, 0))
    g.add(mat, V, N, np.array([(p[0], p[1]) for p in P] + [(s + B, y + h), (s - B, y + h)]), ear_clip([(p[0], p[1]) for p in P] + [(s + B, y + h - .06), (s - B, y + h - .06)]), **KP)
    figur(g, 'ta_kart_muschel', w, s, y + h - .32, .05, .62)
    # Aufsatz
    e = y + h + .50
    g.box(w, s - .34, s + .34, e - .10, e + .36, -.34, .10, mat, c=.03, **KG)
    g.sweep(mat, [(s - .34, -.3), (s - .34, .10), (s + .34, .10), (s + .34, -.3)], [(0, e + .28), (.09, e + .34), (.12, e + .42), (0, e + .46)], w=w, caps=True, **KG)
    for q in (-1, 1):
        g.scheibe(w, s + q * .40, e + .10, [(.17, -.10), (.17, .08), (.10, .06), (0, .11)], 10, mat, **KG)
    x, z = w.xz(s, -.10)
    g.lathe(mat, (x, z), [(.34, e + .44), (.30, e + .52), (.20, e + .62), (.09, e + .70), (.05, e + .78), (.07, e + .84), (0, e + .92)], 8 if lmlib.GROB else 14, **KD)
    # Satteldach der Gaube läuft in das Walmdach
    for q in (-1, 1):
        g.dach(DA, [_r(w, s + q * B, y + h + .16, .02), _r(w, s, y + h + .52, .02), _r(w, s, y + h + .52, -tief - .8), _r(w, s + q * B, y + h + .16, -tief - .4)], age=.45, ash=1.0)
        g.poly(mat, [_r(w, s + q * B, y + h, .02), _r(w, s + q * B, y + h + .16, .02), _r(w, s + q * B, y + h + .16, -tief), _r(w, s + q * B, y + h, -tief)], n=tuple(ri * q), **KG)
        g.poly(mat, [_r(w, s + q * B, y + h, .02), _r(w, s + q * b / 2, y + h, .02), _r(w, s + q * b / 2, y + h, -tief), _r(w, s + q * B, y + h, -tief)], n=(0, -1, 0), **KG)


def wange(g, w, P, d0, d1, mat='Stone'):
    """ausgeschnittene Steinplatte: Umriss P in der Wandebene, vorn und hinten geschlossen"""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0:
        P = P[::-1]
    g.sweep(mat, P, [(0, d0), (0, d1 - .02), (-.02, d1)], w=w, plane='v', closed=True, fest=True, **KG)
    T = ear_clip(P)
    for d, q in ((d1, 1.0), (d0, -1.0)):
        V, N = w.map(np.array([p[0] for p in P]), np.array([p[1] for p in P]), np.full(len(P), d), np.repeat([[0, 0, q]], len(P), 0))
        g.add(mat, V, N, np.array(P), T, **KG)


def gelaender(g, P, h=1.0, step=.32, pfosten=1.6):
    """schmiedeeisernes Treppengeländer entlang des Zugs P [(x, y, z)]: Handlauf, zwei Gurte, Stäbe, Pfosten mit Kugel"""
    if lmlib.FLACH:
        return
    P = [np.array(p, float) for p in P]
    for a, b in zip(P, P[1:]):
        L = np.linalg.norm(b - a)
        up = np.array([0, 1.0, 0])
        for y, r in ((h, .024), (h - .16, .012), (.16, .014)):
            g.tube('Eisen', [tuple(a + up * y), tuple(b + up * y)], r, 5, **N0)
        v, g.grp = g.grp, 'nah'
        n = max(1, round(L / step))
        for i in range(n + 1):
            p = a + (b - a) * i / n
            g.tube('Eisen', [tuple(p + up * .02), tuple(p + up * h)], .010, 4, **N0)
        g.grp = v
        n = max(1, round(L / pfosten))
        for i in range(n + 1):
            p = a + (b - a) * i / n
            g.tube('Eisen', [tuple(p - up * .05), tuple(p + up * (h + .06))], .022, 5, **N0)
            if not lmlib.GROB:
                g.lathe('Eisen', (p[0], p[2]), [(.0, p[1] + h + .05), (.038, p[1] + h + .09), (.0, p[1] + h + .13)], 6, **N0)
