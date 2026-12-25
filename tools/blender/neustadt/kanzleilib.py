"""Sächsische Staatskanzlei: gemeinsame Maße, Geschosszonen, Fenster, Giebel, Dächer und Portale der sechs Teilmodelle.

Rahmen: Ursprung in der Mitte des Mittelbaus, x = u (nach Osten längs der Elbfront), z = v (zur Elbe), y = Höhe im Spiel.
Grundriss aus LoD2 (DESNATP1Ak0000Ug, DESNATP1iT0000MD), der dort fehlende Westkopf aus dem Orthofoto. Achsen und Höhen aus vier
gelösten Kameras (Elbfront, Mittelbau, Westkopf, Nordseite), am Mittelbau und Westkopf rund ±0,15 m, an den Höfen nur aus dem Luftbild.
"""
import dreikoeniglib
from dreikoeniglib import *

OX, OZ, YAW = 1277.015, -715.406, 20.166
ALT = .40                                                   # Grundton der Patina: der Bau ist deutlich dunkler als die Kirche
FUSS, SP = .6, 3.45                                         # Unterkante im Boden, Oberkante des glatten Sockels
UGZ, EGZ = (3.45, 6.00, 5), (6.30, 11.10, 10)               # Quaderzonen: Unterkante, Oberkante, Schichten
GU, GO = 11.10, 11.52                                       # Gurt über dem Erdgeschoss
TRF, FIF = 24.72, 29.10                                     # Elbflügel: Dachfuß und First
WEISS, ROT, GRUEN = 'SprosseWeiss', 'Biber', 'Kupfer'
AMT, KELLER_ = 0, 2                                         # Räume hinter den Fenstern

SOCKEL = [(.36, FUSS), (.34, 2.70), (.30, 2.80), (.20, 3.10), (.13, 3.40), (.10, 3.45), (-.08, 3.46)]
SBAND = [(-.08, 5.98), (.03, 6.00), (.05, 6.05), (.12, 6.09), (.12, 6.20), (.05, 6.29), (-.08, 6.31)]
GURT = [(-.08, 11.08), (.03, 11.10), (.06, 11.17), (.07, 11.26), (.20, 11.31), (.25, 11.35), (.25, 11.45), (.06, 11.55), (-.02, 11.56)]
KRANZ = [(.0, -1.00), (.05, -.98), (.05, -.86), (.0, -.82), (.0, -.42), (.05, -.38), (.11, -.27), (.20, -.21), (.20, -.09), (.52, -.03), (.56, .0), (.56, .20),
         (.62, .26), (.70, .37), (.74, .47), (.74, .53), (-.10, .58)]              # Hauptgesims, Höhe 0 = Unterkante der Hängeplatte


def info(datei, notiz, **k):
    return dict({"file": datei, "x": OX, "z": OZ, "y": 0.0, "yaw": YAW, "teilhoehe": 60.0, "zelle": 34.0, "boden": -.2, "flutref": 60.0, "notes": notiz}, **k)


def elbstrahler(front, u1, schritt):
    """Anstrahlung der Elbfront nach zwei Nachtfotos (2013): vom Fuß bis zum Hauptgesims fast gleichmäßig, die Dächer bleiben dunkel. Eine Reihe
    am Boden gibt die Streiflichter, zwei gedachte Reihen vor den Geschossen stehen für die nach oben gerichteten Fluter. Höher oder weiter
    vorn gesetzt träfen sie auch die Dächer"""
    n = int(2 * u1 / schritt) + 1
    U = np.linspace(-u1, u1, n)
    return [((u, 1.2, front(u) + 8.0), 1000.0) for u in U] + [((u, 9.0, front(u) + 9.0), 1700.0) for u in U] + [((u + schritt / 2, 18.0, front(u) + 8.0), 2100.0) for u in U[:-1]]


def strahler():
    return elbstrahler(lambda u: 31.5 if abs(u) < 14 else 25.7 if abs(u) < 57 else 27.4, 82, 11)


def ansicht(kam, ziel, fov=60, sonne=(200, 35)):
    a, b = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))
    w = lambda p: (OX + a * p[0] + b * p[2], p[1], OZ - b * p[0] + a * p[2])
    return (w(kam), w(ziel), fov, sonne)


# ---------------------------------------------------------------- Wände
def sued(u0, u1, v):
    return Wand([(min(u0, u1), v), (max(u0, u1), v)])


def nord(u0, u1, v):
    return Wand([(max(u0, u1), v), (min(u0, u1), v)])


def west(v0, v1, u):
    return Wand([(u, min(v0, v1)), (u, max(v0, v1))])


def ost(v0, v1, u):
    return Wand([(u, max(v0, v1)), (u, min(v0, v1))])


def kopfwand(q, v0, v1, a):
    """Wand quer zur Elbfront mit Außenseite nach Westen (q = -1) oder Osten (q = 1)"""
    return ost(v0, v1, a) if q > 0 else west(v0, v1, -a)


def sn(w, c):
    """Lage auf der Wand zu einer Koordinate (u bei Süd- und Nordwänden, v bei Kopfwänden)"""
    d = w.p[1] - w.p[0]
    i = 0 if abs(d[0]) > abs(d[1]) else 1
    return float(abs(c - w.p[0][i]))


def heb(prof, y):
    return [(a, b + y) for a, b in prof]


def zug(g, P, prof, y=0.0, alt=None, mat='Stone', **k):
    """umlaufendes Glied"""
    k.setdefault('caps', True)
    g.sweep(mat, P, heb(prof, y), age=ALT + .12 if alt is None else alt, ash=0, **k)


def block(g, w, s0, s1, y0, y1, d0, d1, alt=ALT, mat='Stone', faces='flrt', c=0.0, **k):
    g.box(w, s0, s1, y0, y1, d0, d1, mat, faces=faces, c=c, age=alt, ash=0, **k)


def pfahl(g, w, s, d, a, b, y0, y1, alt=ALT, mat='Stone', deckel=True, unten=False):
    """freistehender Quader mit vier Seiten: Mitte (s, d), halbe Breite a, halbe Tiefe b"""
    P = [w.xz(s - a, d - b), w.xz(s - a, d + b), w.xz(s + a, d + b), w.xz(s + a, d - b)]
    pr = [(0, y0), (0, y1)] + ([(-min(a, b), y1)] if deckel else [])
    if unten:
        pr = [(-min(a, b), y0)] + pr
    g.sweep(mat, P, pr, closed=True, smooth=False, age=alt, ash=0)


def nah(fn):
    """Kleinteile, die nur aus der Nähe zu sehen sind"""
    def f(g, *a, **k):
        if lmlib.GROB:
            return
        vor, g.grp = g.grp, 'nah'
        fn(g, *a, **k)
        g.grp = vor
    return f


# ---------------------------------------------------------------- Fenster
def holz(g, w, o, zz, kp=.71, sp=4, ob=2, un=(.20,), mat=WEISS, stab=.030, raster=0):
    """weißer Kreuzstock: Mittelpfosten, Kämpfer, oben kleine Scheiben, unten eine tiefe Quersprosse; raster = Scheibenreihen auch im unteren Teil"""
    if lmlib.FLACH or mat is None:
        return
    y0, y1 = o.y0, o.top
    yk = y0 + (y1 - y0) * kp
    h = o.half(yk)
    b = lambda a0, a1, b0, b1, t, f: g.box(w, a0, a1, b0, b1, zz, zz + t, mat, faces=f, **N0)
    b(o.c - .065, o.c + .065, y0, y1 - .02, .075, 'flr')
    b(o.c - h, o.c + h, yk - .065, yk + .065, .095, 'ftb')
    for j in range(1, ob):
        y = yk + (y1 - yk) * j / ob
        q = o.half(y)
        b(o.c - q, o.c + q, y - stab / 2, y + stab / 2, .035, 'ftb')
    for f in un:
        y = y0 + (y1 - y0) * f
        b(o.a, o.b, y - .035, y + .035, .055, 'ftb')
    for i in range(1, sp):
        if 2 * i == sp:
            continue
        x = o.a + o.w * i / sp
        b(x - stab / 2, x + stab / 2, y0 if raster else yk, float(o.hi(x)), .035, 'flr')
    for j in range(1, raster):
        y = y0 + (yk - y0) * j / raster
        b(o.a, o.b, y - stab / 2, y + stab / 2, .035, 'ftb')


def fenster2(g, w, o, d=0.0, dep=.34, frame=None, raum=AMT, alt=ALT, hz=True, **k):
    r0, g.raum = g.raum, raum
    g.fenster(w, o, dep, d=d, frame=frame, cols=1, rows=1, rahmen=.085, glas='GlasHaus', holz=WEISS, age=alt, ash=0)
    g.raum = r0
    if hz:
        holz(g, w, o, d - dep + .02, **k)
    return o


FAS2 = [(.24, 0), (.24, .07), (.19, .09), (.17, .05), (.06, .04), (.04, .06), (0, .05)]
FASQ = [(.045, -.035), (.045, .0), (0, .0)]                  # Steinkante zwischen Quaderfuge und Laibung
FASG = [(.17, 0), (.17, .04), (.15, .05), (.0, .05)]


@nah
def korbgitter(g, w, o, d=.05, step=.15):
    """Kellergitter: senkrechte Stäbe, drei Querstäbe"""
    n = int(round(o.w / step))
    for i in range(1, n):
        x = o.a + o.w * i / n
        a, b = w.xz(x, d)
        g.tube('Eisen', [(a, o.y0 - .05, b), (a, float(o.hi(x)) - .02, b)], .011, 4, **N0)
    for f in (.12, .48, .80):
        y = o.y0 + (o.top - o.y0) * f
        h = o.half(y) + .05
        a, b = w.xz(o.c - h, d + .01), w.xz(o.c + h, d + .01)
        g.tube('Eisen', [(a[0], y, a[1]), (b[0], y, b[1])], .012, 4, **N0)


def ug_fenster(g, w, s, br=1.35, y0=3.68, y1=4.80, rise=.32, alt=ALT, gitter=True):
    o = Op(s, br, y0, y1, 'seg', rise, n=6)
    fenster2(g, w, o, dep=.36, frame=FASQ, raum=KELLER_, alt=alt, kp=.55, ob=2, un=())
    if gitter:
        korbgitter(g, w, o)
    return Loch(o, y1, oben=br / 2 + .42, zone=UGZ)


def eg_fenster(g, w, s, br=1.62, y0=7.35, y1=9.72, rise=.40, alt=ALT, kopf=None, bank=True):
    """Stichbogenfenster im Quaderwerk mit Sohlbank auf zwei Klötzen und hohem Schlussstein; kopf = Name der Maske am Schlussstein"""
    o = Op(s, br, y0, y1, 'seg', rise, n=7)
    fenster2(g, w, o, dep=.36, frame=FASQ, alt=alt)
    if bank:
        block(g, w, s - br / 2 - .34, s + br / 2 + .34, y0 - .22, y0 - .02, -.05, .20, alt + .16, faces='flrtb', c=.02)
        if not lmlib.GROB:
            for q in (-1, 1):
                x = s + q * (br / 2 + .10)
                block(g, w, x - .13, x + .13, y0 - .46, y0 - .22, -.05, .12, alt + .08, faces='flrb')
    schlussstein(g, w, s, o.top - .08, EGZ[1] + (.25 if kopf else .06), .70 if kopf else .56, .40 if kopf else .34, d=.20 if kopf else .16, alt=alt + .06)
    if kopf:
        x, z = w.xz(s, .16)
        g.fig(kopf, x, o.top - .02, z, w.yaw(s), 1.0)
    return Loch(o, y1, oben=br / 2 + .62, zone=EGZ)


def quader(g, w, s0, s1, loecher, zone, alt=ALT, seed=0, rand=()):
    quaderwand(g, w, s0, s1, loecher, alt=alt, seed=seed, rand=rand, tief=.065, zone=zone, laenge=1.28, zier=False, fase=.030, fug=.008)


def unterbau(g, w, s0, s1, ug, eg, alt=ALT, seed=0, rand=(), ganz=(), kopf=None, brg=1.62, bru=1.35, y=(7.35, 9.72, .40)):
    """Unter- und Erdgeschoss eines Wandstücks aus einzelnen Quadern; ganz = Felder ohne Quader (Portal)"""
    U = [ug_fenster(g, w, s, bru, alt=alt + .06) for s in ug]
    E = [eg_fenster(g, w, s, brg, y[0], y[1], y[2], alt=alt, kopf=kopf) for s in eg]
    quader(g, w, s0, s1, U + [Loch(ganz=q, zone=UGZ) for q in ganz], UGZ, alt + .10, seed, rand)
    quader(g, w, s0, s1, E + [Loch(ganz=q, zone=EGZ) for q in ganz], EGZ, alt, seed + 50, rand)


def og_fenster(g, w, s, br, y0, y1, art='', d=0.0, alt=ALT, bank=True, frame=FAS2, raum=AMT):
    """Rechteckfenster der Obergeschosse. art: stein (Schlussstein mit Deckplatte), giebel (Dreieck auf Konsolen), gerade, schweif, kart"""
    o = fenster2(g, w, Op(s, br, y0, y1), d=d, frame=frame, raum=raum, alt=alt)
    b, f = br / 2, frame[0][0]
    if bank:
        block(g, w, s - b - f - .06, s + b + f + .06, y0 - .20, y0, d - .05, d + .17, alt + .16, faces='flrtb', c=.02)
    if art == 'stein':
        schlussstein(g, w, s, y1 + f - .02, y1 + .86, .46, .32, d=.13, alt=alt + .08, d0=d)
        block(g, w, s - .32, s + .32, y1 + .86, y1 + .97, d - .02, d + .22, alt + .16, faces='flrtb', c=.02)
    elif art in ('giebel', 'gerade', 'schweif'):
        yk = y1 + .72
        block(g, w, s - b - f, s + b + f, y1 + f, yk, d, d + .06, alt, faces='flr')
        for q in (-1, 1):
            konsole(g, w, s + q * (b + f + .06), y1 - .10, yk, .26, d + .34, age=alt + .06)
            if not lmlib.GROB:
                x = s + q * (b + f + .06)
                block(g, w, x - .13, x + .13, y0, y1 - .10, d, d + .05, alt, faces='flrb')
        haube(g, w, s, yk, br + 2 * f + .84, {'giebel': 'drei', 'gerade': 'gerade', 'schweif': 'schweif'}[art], rise={'giebel': .82, 'schweif': .42}.get(art, 0), dick=.26, aus=d + .46, age=alt + .14)
        if art == 'giebel':
            giebelfeld(g, w, s, yk, br + 2 * f + .5, .78, d + .10, alt=alt)
    elif art == 'kart':
        x, z = w.xz(s, d + .02)
        g.fig('sk_fensterkart', x, y1 + .26, z, w.yaw(s), 1.0)
    return o


def feld(g, w, s0, s1, y0, y1, ops, d=0.0, alt=ALT, **k):
    """glattes Quadermauerwerk der Obergeschosse, Fugen zeichnet der Shader"""
    lochwand(g, w, s0, s1, y0, y1, ops, d=d, age=alt, ash=1, **k)


def lisene(g, w, a, b, y0, y1, d=.10, d0=0.0, alt=ALT, ash=1, faces='flr', uvs=None):
    """flache Wandvorlage zwischen den Achsen"""
    g.box(w, a, b, y0, y1, d0, d0 + d, 'Stone', faces=faces, age=alt, ash=ash)


def rohr_(g, w, s, y1, stufen=((GU, .33), (6.2, .20)), d=.16, y0=2.2):
    """Fallrohr mit Rinnenkasten, an den Gurten vorgezogen"""
    P = [(y1, d)]
    for y, e in stufen:
        P += [(y + .55, d), (y + .25, e), (y - .15, e), (y - .45, d)]
    P += [(y0, d)]
    p = [(w.xz(s, e)[0], y, w.xz(s, e)[1]) for y, e in P]
    g.tube('BlechDunkel', p, .065, 7, age=.6, ash=0)
    if lmlib.GROB:
        return
    block(g, w, s - .17, s + .17, y1 - .1, y1 + .32, 0, .34, .7, 'BlechDunkel', faces='flrtb')
    vor, g.grp = g.grp, 'nah'
    for y in np.arange(y0 + .6, y1 - .4, 1.95):
        if all(abs(y - q[0]) > .7 for q in stufen):
            x, z = w.xz(s, d)
            g.lathe('BlechDunkel', (x, z), [(.066, y), (.085, y + .01), (.085, y + .06), (.066, y + .07)], 7, age=.7, ash=0)
    g.grp = vor


# ---------------------------------------------------------------- geschweifte Stirnwände
def schwung(P, n=7):
    """weicher Zug durch die Stützpunkte; ein doppelter Punkt bleibt eine Ecke"""
    out, T = [], [P[0]]
    for a in P[1:]:
        if a == T[-1]:
            out += glatt_(T, n)
            T = [a]
        else:
            T.append(a)
    out += glatt_(T, n)
    R = [out[0]]
    for q in out[1:]:
        if q[0] > R[-1][0] + 1e-4 or abs(q[1] - R[-1][1]) > 1e-4:
            R.append(q)
    return R


def glatt_(P, n):
    if len(P) < 3:
        return [tuple(map(float, p)) for p in P]
    P = np.array(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    n = max(2, n // 3) if lmlib.GROB else n
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for u in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)))
    return out + [tuple(P[-1])]


def stirnwand(g, w, P, y0, o=None, d=0.0, tief=.4, alt=ALT, mat='Stone', ash=1, hinten=True):
    """Wand mit geschweifter Oberkante P [(s, y)] über y0, mit einer Öffnung, dazu Rückseite und Wangen"""
    px, py = np.array(P, float).T
    px = px + np.arange(len(px)) * 1e-7
    K = dict(age=alt, ash=ash)
    f = lambda s: np.interp(s, px, py)
    def stueck(a, b, unten, oben, e=d):
        s = np.unique(np.concatenate([[a, b], px[(px > a) & (px < b)], np.linspace(a, b, max(2, int((b - a) / .8)))]))
        g.between(w, s, unten(s), np.maximum(oben(s), unten(s)), e, mat, **K)
    k = lambda y: (lambda s: np.full(len(s), float(y)))
    if o is None or lmlib.FLACH:
        stueck(px[0], px[-1], k(y0), f)
    else:
        stueck(px[0], o.a, k(y0), f)
        stueck(o.b, px[-1], k(y0), f)
        if o.y0 > y0 + .01 or o.kind == 'oval':
            stueck(o.a, o.b, k(y0), (lambda s: o.lo(s)) if o.kind == 'oval' else k(o.y0))
        s = np.unique(np.concatenate([o.ss(w.ds), px[(px > o.a) & (px < o.b)]]))
        g.between(w, s, o.hi(s), f(s), d, mat, **K)
    if hinten and not lmlib.FLACH:
        r = Wand([w.xz(w.L, 0), w.xz(0, 0)])                 # Rückseite über die umgekehrte Wand, sonst zeigt sie nach innen
        s = np.unique(np.concatenate([px, np.linspace(px[0], px[-1], max(2, int((px[-1] - px[0]) / .8)))]))
        g.between(r, (w.L - s)[::-1], np.full(len(s), float(y0)), np.maximum(f(s), y0)[::-1], tief - d, mat, **K)
    if not lmlib.GROB:                                       # Oberseite und Wangen entlang des Umrisses
        U = [p for i, p in enumerate(P) if i == 0 or math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]) > .004]
        g.sweep(mat, U, [(0, -tief), (0, 0)], w=w, plane='v', base=d, caps=False, age=alt + .1, ash=0)
    for x in (px[0], px[-1]):
        if f(x) > y0 + .02:
            g.box(w, x - .001, x + .001, y0, float(f(x)), d - tief, d, mat, faces='lr', **K)


def giebelgesims(g, w, P, d=0.0, tief=.4, dick=.34, aus=.42, alt=ALT + .14, mat='Stone', blech=GRUEN):
    """Gesims entlang einer geschweiften Oberkante mit Blechabdeckung bis zur Rückseite"""
    pr = [(dick, -tief - .05), (dick, aus), (dick * .72, aus + .01), (dick * .60, aus * .78), (dick * .36, aus * .62), (dick * .30, aus * .32), (0, aus * .22), (0, 0), (0, -tief)]
    g.sweep(mat, P, pr, w=w, plane='v', base=d, caps=True, age=alt, ash=0)
    if blech:
        g.sweep(blech, P, [(dick + .015, -tief - .08), (dick + .025, aus + .03), (dick - .05, aus + .04)], w=w, plane='v', base=d, caps=False, age=.45, ash=0)


def kugel(g, w, s, y, d=0.0, r=.30, kreuz=True, sockel=.42, alt=.75, mat='Stone', smat=None):
    """Steinkugel auf Postament, auf Wunsch als Reichsapfel mit Kreuz"""
    x, z = w.xz(s, d)
    if sockel:
        pfahl(g, w, s, d, r * 1.05, r * 1.05, y - .02, y + sockel, alt if smat is None else .4, smat or mat)
        y += sockel
    p = [(r * .62, y), (r * .66, y + .05), (r * .40, y + .10)] + [(r * math.cos(t), y + .06 + r * (1 + math.sin(t))) for t in np.linspace(-1.1, 1.45, 5 if lmlib.GROB else 9)] + [(0, y + .06 + 2 * r)]
    g.lathe(mat, (x, z), p, 8 if lmlib.GROB else 14, age=alt, ash=0)
    if lmlib.GROB:
        return
    g.lathe(mat, (x, z), [(r * 1.0, y + .06 + r - .035), (r * 1.09, y + .06 + r - .02), (r * 1.09, y + .06 + r + .02), (r * 1.0, y + .06 + r + .035)], 14, age=alt, ash=0)
    if kreuz:
        h = y + .05 + 2 * r
        t = r * .19
        pfahl(g, w, s, d, t, t, h - .02, h + r * 1.35, alt, mat)
        pfahl(g, w, s, d, r * .5, t, h + r * .62, h + r * .62 + 2 * t, alt, mat, unten=True)


# ---------------------------------------------------------------- Dächer
def first(g, P, Q, r=.14, mat=ROT, dy=.03, **k):
    """Grat- oder Firstziegel"""
    P, Q = np.array(P, float), np.array(Q, float)
    n = 1 if lmlib.GROB else max(1, int(np.linalg.norm(Q - P) / 2.5))
    k.setdefault('age', .42)
    g.tube(mat, [tuple(P + (Q - P) * t + np.array([0, dy, 0])) for t in np.linspace(0, 1, n + 1)], r, 6, ash=0, **k)
    if n > 1 or r > .1 and not lmlib.GROB:                     # Stirn des ersten und letzten Ziegels
        d = (Q - P) / np.linalg.norm(Q - P)
        a = np.cross([0, 1.0, 0], d) / max(1e-6, float(np.linalg.norm(np.cross([0, 1.0, 0], d))))
        b = np.cross(d, a)
        for M, v in ((P, -d), (Q, d)):
            g.poly(mat, [tuple(M + np.array([0, dy, 0]) + r * (a * math.cos(w) + b * math.sin(w))) for w in np.arange(6) * math.pi / 3], n=tuple(v), ash=0, **k)


def dachteil(g, P, alt=.36, mat=ROT, ash=1, unter=False):
    """ebene Dachfläche; unter = Untersicht dazu, wo das Dach frei über die Wand steht"""
    flaeche(g, mat, P, age=alt, ash=ash)
    if unter and not lmlib.FLACH:
        flaeche(g, 'TuerDunkel', [(x, y - .03, z) for x, y, z in P[::-1]], unten=True, age=.6, ash=0)


@nah
def schneefang(g, a, b, h=.30, gap=1.1):
    """Gitter über der Traufe von a nach b (x, y, z)"""
    a, b = np.array(a, float), np.array(b, float)
    n = max(1, int(np.linalg.norm(b - a) / gap))
    for t in np.linspace(0, 1, n + 1):
        p = a + (b - a) * t
        g.tube('Zink', [tuple(p), tuple(p + np.array([0, h, 0]))], .016, 4, **N0)
    for f in (.40, .68, .95):
        g.tube('Zink', [tuple(a + np.array([0, h * f, 0])), tuple(b + np.array([0, h * f, 0]))], .013, 4, **N0)


def mansarde(g, r0, y0, r1, y1, r2, y2, alt=.36, knick=True, grate=True, band=.56):
    """Walmdach mit Knick: r = (x0, z0, x1, z1) je Stufe; r2 darf eine Linie sein (First)"""
    e = lambda r, y: [(r[0], y, r[3]), (r[2], y, r[3]), (r[2], y, r[1]), (r[0], y, r[1])]         # SW, SO, NO, NW
    st = [(e(r0, y0), e(r1, y1))] if r0 else []              # r0 = None: nur Knickgesims und oberes Dach
    v = .16 if knick else 0.0
    ob = (r1[0] - v, r1[1] - v, r1[2] + v, r1[3] + v)
    st.append((e(ob, y1 + (band - .04 if knick else 0)), e(r2, y2)))
    for P, Q in st:
        for i in range(4):
            j = (i + 1) % 4
            dachteil(g, [P[i], P[j], Q[j], Q[i]], alt)
            if grate:
                first(g, P[i], Q[i], .12)
    if abs(r2[0] - r2[2]) + abs(r2[1] - r2[3]) > .3:
        first(g, (r2[0], y2, r2[1]), (r2[2], y2, r2[3]), .15)
    if knick:
        k = [(p[0], p[2]) for p in e(r1, 0)]
        g.sweep('BlechDunkel', k, [(-.05, y1 - .10), (.10, y1 - .02)] + [(a, y1 + b * band) for a, b in ((.18, .25), (.20, .57), (.30, .71), (.32, .93), (.05, 1.0))], closed=True, age=.55, ash=0)


def schornstein_(g, x, z, y0, y1, bx=.52, bz=.42, alt=.8):
    """Schornstein mit grünem Kupferfuß, dunklem Schaft, offener Haube und Deckblech; y0 im Dach, y1 Oberkante"""
    w = Wand([(x - 1, z), (x + 1, z)])
    k = lambda a, b, y, h, mat, al, i=0.0, j=0.0, u=False: pfahl(g, w, 1 + i, j, a, b, y, y + h, al, mat, unten=u)
    f = y1 - 1.55
    k(bx + .06, bz + .06, y0, f - y0, GRUEN, .35)
    k(bx - .04, bz - .04, f, .62, 'Stone', alt)
    k(bx + .04, bz + .04, f + .62, .09, 'Stone', alt, u=True)
    if lmlib.FLACH:
        k(bx - .06, bz - .06, f + .71, .5, 'Stone', alt)
    else:
        for i in (-1, 0, 1):
            for j in (-1, 1):
                k(.07, .07, f + .71, .5, 'Stone', alt, i * (bx - .12), j * (bz - .12))
        k(bx - .20, bz - .20, f + .71, .5, 'Eisen', 0)
    k(bx + .06, bz + .06, f + 1.21, .13, 'Stone', alt, u=True)
    k(bx - .16, bz - .16, f + 1.34, .21, 'BlechDunkel', .6)


def fledermaus(g, w, s, yf, dach, br=5.4, h=.92, alt=.36, mat=ROT, raum=KELLER_, blech=GRUEN):
    """Fledermausgaube: die Ziegel laufen als Welle über ein kleines Bogenfenster. dach(y) = Abstand der Dachfläche nach innen"""
    n = 8 if lmlib.GROB else 22
    S_ = np.linspace(-1, 1, n + 1)
    Y = yf + h * np.cos(S_ * math.pi / 2) ** 2.2
    S_ = s + S_ * br / 2
    d0 = -dach(yf) + .10
    m = 4
    f0 = d0 + .14 - .25 * (1 - np.clip((Y - yf) / .16, 0, 1))        # vorn Überstand, an den Ausläufern taucht die Welle in die Dachfläche
    D = np.stack([f0 + (np.array([-dach(y) for y in Y]) - .02 - f0) * i / m for i in range(m + 1)], 1)
    q = np.linspace(0, 1, m + 1)[None]
    YY = Y[:, None] + .10 * np.sin(q * math.pi) * (Y[:, None] - yf) + .02
    SS = np.repeat(S_[:, None], m + 1, 1)
    V = np.stack([SS, YY, D], -1)
    ts, td = np.gradient(V, axis=0), np.gradient(V, axis=1)
    N = np.cross(td, ts)
    N /= np.maximum(1e-9, np.linalg.norm(N, axis=-1, keepdims=True))
    N = np.where(N[..., 1:2] < 0, -N, N)
    V, N = w.map(SS, YY, D, N)
    g.grid(mat, V, N, np.stack([SS, D * 1.1], -1), age=alt, ash=1)
    if lmlib.FLACH:
        return
    if not lmlib.GROB:                                       # Stirn und Untersicht des Überstands
        u = lambda k, h, c: w.map(S_, Y + .02 - h, D[:, 0] * (1 - k) + (d0 - .02) * k, np.broadcast_to(c, (n + 1, 3)).copy())
        for (k0, h0), (k1, h1), c in (((0, .05), (0, 0), (0., 0., 1.)), ((1, .05), (0, .05), (0., -1., 0.))):
            a, b = u(k0, h0, c), u(k1, h1, c)
            g.grid(blech, np.stack([a[0], b[0]], 1), np.stack([a[1], b[1]], 1), np.stack([np.stack([S_, S_ * 0], -1), np.stack([S_, S_ * 0 + .1], -1)], 1), age=.5, ash=0)
    o = Op(s, 1.00, yf + .06, yf + .36, 'seg', .30, n=6)
    x = np.unique(np.concatenate([S_, o.ss(1e9)]))
    t = np.interp(x, S_, Y)
    x = np.unique(np.concatenate([x, [s - .86, s + .86]]))
    t = np.interp(x, S_, Y)
    for k, m_, e in ((x <= s - .86 + 1e-6, mat, 0), (x >= s + .86 - 1e-6, mat, 0), ((x >= s - .86 - 1e-6) & (x <= o.a + 1e-6), blech, .02), ((x >= o.b - 1e-6) & (x <= s + .86 + 1e-6), blech, .02)):
        g.between(w, x[k], np.full(k.sum(), yf - .10), t[k] + .02, d0 + e, m_, age=.45, ash=0)
    k = (x >= o.a - 1e-6) & (x <= o.b + 1e-6)
    g.between(w, x[k], o.hi(x[k]), t[k] + .02, d0, blech, age=.45, ash=0)
    g.rect(w, o.a, o.b, yf - .10, o.y0, d0, blech, age=.45, ash=0)
    r0, g.raum = g.raum, raum
    g.fenster(w, o, .10, d=d0, cols=2, rows=2, bar=.035, rahmen=.05, glas='GlasHaus', holz=WEISS, mat=blech, age=.4, ash=0)
    g.raum = r0


# ---------------------------------------------------------------- Portal
PORT = [(1.02, 0), (1.02, .07), (.94, .10), (.62, .10), (.58, .02), (.55, -.24), (.34, -.27), (.31, -.52), (.10, -.55), (.07, -.50), (.0, -.54)]


def portalbogen(g, w, s, d, tief=.98, y0=3.2, yk=8.86, alt=ALT - .10, wappen=True):
    """gestuftes Gewände mit Rundbogen, darin Tor mit Korbbogen, Tympanon mit Wappen und vergitterte Lünette"""
    o = Op(s, 3.10, y0, yk, 'seg', 1.50, n=16)
    g.fenster(w, o, tief, d=d, frame=PORT, glas=None, holz=None, sill=False, age=alt, ash=0)
    zz = d - tief
    t = Op(s, 2.58, y0, 6.55, 'seg', .72, n=12)
    l = Op(s, 2.96, 8.10, yk, 'seg', 1.42, n=14)
    lochwand(g, w, s - 1.62, s + 1.62, y0 - .2, 10.45, [t, l], d=zz, age=alt, ash=0)
    if lmlib.FLACH:
        g.rect(w, t.a, t.b, y0, 7.1, zz + .02, 'TuerGrau', age=0, ash=0)
        g.rect(w, l.a, l.b, 8.1, 10.2, zz + .02, 'GlasHaus', age=0, ash=0)
        return
    # eisenbeschlagenes Tor mit Ornamentrand und Bogenfeld
    g.fenster(w, t, .16, d=zz, frame=[(.20, 0), (.20, .06), (.10, .08), (0, .04)], glas=None, holz=None, sill=False, age=alt, ash=0)
    td = zz - .15
    x = t.ss()
    g.between(w, x, np.full_like(x, y0), t.hi(x), td, 'TuerGrau', age=0, ash=0)
    g.sweep('TuerGrau', t.contour(), [(0, .10), (-.05, .11), (-.12, .09), (-.17, .11), (-.22, .02)], w=w, plane='v', base=td, **N0)
    for q in (-1, 1):
        a, b = sorted((s + q * .035, s + q * 1.05))
        for ya, yb in ((y0 + .10, 4.45), (4.55, 5.86)):
            g.box(w, a + .05, b - .05, ya, yb, td, td + .045, 'TuerGrau', faces='flrtb', c=.02, **N0)
        niete(g, w, a + .05, b - .05, y0 + .10, 5.86, td + .045)
        block(g, w, s + q * .22 - .05, s + q * .22 + .05, 4.35, 4.72, td + .04, td + .09, 0, 'Messing', faces='flrtb')
    g.box(w, s - 1.1, s + 1.1, 5.92, 6.05, td, td + .09, 'TuerGrau', faces='ftb', **N0)
    g.box(w, s - .03, s + .03, y0, 5.95, td, td + .075, 'TuerGrau', faces='flr', **N0)
    x, z = w.xz(s, td + .02)
    g.fig('sk_torfeld', x, 6.10, z, w.yaw(s), 1.0, 'TuerGrau')
    # Lünette
    r0, g.raum = g.raum, 1
    g.fenster(w, l, .30, d=zz, cols=6, rows=3, bar=.035, rahmen=.06, glas='GlasHaus', holz='Eisen', age=alt, ash=0)
    g.raum = r0
    luengitter(g, w, l, zz - .06)
    if wappen:
        x, z = w.xz(s, zz + .02)
        g.fig('sk_wappen', x, 7.16, z, w.yaw(s), 1.0)


@nah
def niete(g, w, a, b, y0, y1, d):
    for y in np.linspace(y0 + .08, y1 - .08, 14):
        for x in (a + .05, b - .05):
            g.scheibe(w, x, y, [(.018, d), (.012, d + .012), (0, d + .016)], 5, 'TuerGrau', **N0)


@nah
def luengitter(g, w, o, d):
    """geschmiedetes Gitter der Lünette: Stäbe mit drei Reihen Blattrosetten"""
    for x in np.linspace(o.a, o.b, 23)[1:-1]:
        a, b = w.xz(x, d)
        g.tube('Eisen', [(a, o.y0, b), (a, float(o.hi(x)) - .02, b)], .013, 4, **N0)
    for y, n, r in ((8.52, 3, .15), (8.98, 4, .15), (9.44, 3, .14), (9.88, 1, .14)):
        for i in range(n):
            x = o.c + (i - (n - 1) / 2) * .74
            for k in range(5):
                t = math.pi / 2 + (k - 2) * .62
                P = [(x, y - .10), (x + r * .5 * math.cos(t), y - .02 + r * .6 * math.sin(t)), (x + r * math.cos(t), y + r * math.sin(t))]
                g.tube('Eisen', [(w.xz(p, d + .025)[0], q, w.xz(p, d + .025)[1]) for p, q in P], .016, 4, **N0)
            g.scheibe(w, x, y - .06, [(.045, d + .02), (.03, d + .05), (0, d + .055)], 7, 'Eisen', **N0)


def portal(g, w, s, dv, alt=ALT - .08, loewe=True, y0=3.2):
    """Portalvorbau: Pfeiler mit Löwenköpfen, Schwunggiebel mit Kupferdach, hoher Schlussstein. dv = Vorsprung vor der Wand"""
    B = 3.66
    K = dict(age=alt, ash=0)
    aussen = Op(s, 3.10 + 2 * 1.02, FUSS, 8.86, 'seg', 1.50 + 1.02, n=16)
    # Stirn bis unter den Schwung, seitliche Wangen
    P = schwung([(s - 4.16, 11.06), (s - 3.55, 11.08), (s - 2.55, 11.42), (s - 1.35, 12.12), (s, 12.42), (s + 1.35, 12.12), (s + 2.55, 11.42), (s + 3.55, 11.08), (s + 4.16, 11.06)], 5)
    Q = [p for p in P if s - B <= p[0] <= s + B]
    Q = [(s - B, 11.06)] + Q + [(s + B, 11.06)]
    stirnwand(g, w, Q, FUSS, aussen, d=dv, tief=.5, alt=alt, hinten=False)
    for q in (-1, 1):
        x = s + q * B
        g.box(w, x - .001, x + .001, FUSS, 11.08, 0, dv, 'Stone', faces='lr', age=alt + .06, ash=1)
        a, b = sorted((s + q * 2.66, s + q * B))
        block(g, w, a - .05, b + .05, FUSS, 4.15, 0, dv + .20, alt + .12, faces='flrt', c=.02)              # Postament
        block(g, w, a, b, 4.15, 8.80, dv, dv + .13, alt, faces='flr')
        m = (a + b) / 2
        block(g, w, a - .04, b + .04, 8.80, 8.98, dv, dv + .24, alt + .10, faces='flrtb', c=.02)
        if loewe:
            zahnleiste(g, w, m, 8.66, .74, dv + .13, alt)
            x, z = w.xz(m, dv + .10)
            g.fig('sk_loewe', x, 8.86, z, w.yaw(m), 1.0)
        block(g, w, a, b, 8.98, 10.34, dv, dv + .13, alt, faces='flr')
        g.sweep('Stone', kropf(w, [(m, b - a, dv + .13)], a, b), [(0, 10.34), (.04, 10.38), (.06, 10.50), (.18, 10.62), (.20, 10.78), (.36, 10.88), (.40, 11.02), (.40, 11.08), (0, 11.10)], caps=True, age=alt + .14, ash=0)
    portalbogen(g, w, s, dv, alt=alt, y0=y0)
    # Schwunggiebel
    pr = [(.36, -dv + .02), (.36, .62), (.27, .64), (.22, .52), (.13, .46), (.10, .22), (0, .16), (0, 0), (0, -dv + .02)]      # die Enden stehen über die Wangen hinaus und brauchen eine Unterseite
    g.sweep('Stone', P, pr, w=w, plane='v', base=dv, caps=True, age=alt + .14, ash=0)
    g.sweep(GRUEN, P, [(.375, -dv + .02), (.385, .66), (.31, .67)], w=w, plane='v', base=dv, caps=False, age=.4, ash=0)
    # Schlussstein in zwei Lagen, vorn gespitzte Fläche
    schlussstein(g, w, s, 10.20, 12.06, 1.16, .70, d=.34, alt=alt, d0=dv)
    schlussstein(g, w, s, 10.36, 11.92, .78, .46, d=.50, alt=alt + .05, d0=dv)
    block(g, w, s - .66, s + .66, 12.04, 12.28, dv, dv + .56, alt + .12, faces='flrtb', c=.02)
    # Brüstungsblock hinter dem Giebel
    block(g, w, s - 3.40, s + 3.40, 11.0, 13.02, 0, max(.5, dv - .75), alt + .14, faces='flrt', c=.04)


@nah
def zahnleiste(g, w, s, y, br, d, alt):
    n = 6
    for i in range(n):
        x = s - br / 2 + br * (i + .5) / n
        block(g, w, x - br / n * .36, x + br / n * .36, y - .26, y + .12, d, d + .13, alt + .05, faces='flrb', c=.015)


def stufen(g, w, s, d, y1=3.2, n=5, br=4.3, h=.15, t=.36, alt=.42, y0=None):
    """Freitreppe mit an den Ecken gerundeten Stufen vor der Wand"""
    k = lambda e: schwung([(s - br - e, 0.0), (s - br - e, 0.0), (s - br - e, d + e * .55), (s - br + 1.1, d + e + .55), (s - 1.0, d + e + .7), (s + 1.0, d + e + .7), (s + br - 1.1, d + e + .55), (s + br + e, d + e * .55), (s + br + e, 0.0), (s + br + e, 0.0)], 4)
    for i in range(n):
        y = y1 - i * h
        P = [w.xz(a, b) for a, b in k(i * t)]
        unten = y - h if i < n - 1 else (y0 if y0 is not None else y - 1.2)
        g.sweep('Platten', P, [(0, unten), (0, y - .03), (-.02, y), (-t - .06 if i else -.5, y)], age=alt, ash=0)
        if i == 0:
            g.poly('Platten', [(a, y, b) for a, b in P], n=(0, 1, 0), age=alt, ash=0)


# ---------------------------------------------------------------- Bogengruppe der Risalite
def thermenfenster(g, w, s, br, y0, yk, rise, pf, d=0.0, dep=.55, alt=ALT, sp=(4, 6), raum=1, frame=None, mat='Stone', holz_=WEISS):
    """dreiteiliges Bogenfenster: pf = (innen, außen) der beiden steinernen Pfosten"""
    o = Op(s, br, y0, yk, 'seg', rise, n=20)
    r0, g.raum = g.raum, raum
    g.fenster(w, o, dep, d=d, frame=frame, cols=1, rows=1, rahmen=.09, glas='GlasHaus', holz=holz_, mat=mat, age=alt, ash=0)
    g.raum = r0
    if lmlib.FLACH:
        return o
    zz = d - dep + .02
    for q in (-1, 1):
        a, b = sorted((s + q * pf[0], s + q * pf[1]))
        x = np.linspace(a, b, 4)
        g.between(w, x, np.full(4, y0), o.hi(x), d - .16, mat, age=alt, ash=0)
        g.box(w, a, b, y0, float(o.hi(b if q > 0 else a)), zz, d - .16, mat, faces='lr', age=alt, ash=0)
    if holz_ is None:
        return o
    F = [(s - pf[0], s + pf[0], sp[1]), (o.a, s - pf[1], sp[0]), (s + pf[1], o.b, sp[0])]
    n = int(round((o.top - y0) / .40))
    for a, b, c in F:
        for i in range(0, c + 1):
            x = a + (b - a) * i / c
            e = .10 if i in (0, c) or 2 * i == c else .032
            g.box(w, x - e / 2, x + e / 2, y0, float(o.hi(min(max(x, o.a), o.b))), zz, zz + (.07 if e > .05 else .035), holz_, faces='flr', **N0)
        for j in range(n):
            y = y0 + (o.top - y0) * j / n
            h = o.half(y)
            u, v = max(a, s - h), min(b, s + h)
            if v > u + .05:
                e = .10 if j in (0, n // 2) else .032
                g.box(w, u, v, y - e / 2, y + e / 2, zz, zz + (.075 if e > .05 else .035), holz_, faces='ftb', **N0)
    return o
