"""Alte Wache am Schlosseingang: weißer zweigeschossiger Putzbau mit abgeschrägten Vorderecken und dorischem Vorbau aus vier Sandsteinsäulen.
Rahmen: +z blickt nach Südwesten zum Vorplatz. Umriss, Traufe und First aus dem Stadtmodell (dort ab Gebäudefuß 0,97 gezählt), Höhen des Vorbaus aus DOM1 und zwei Fotos.
Angenommen: Rückseite, südöstliche Schmalseite nach dem Muster der sichtbaren"""
from pillib import *

INFO = info('pk_wache.glb', 'Alte Wache am Schloss Pillnitz', x=9875.3, z=4820.7, yaw=-45.0, boden=1.0, flut=.25)
XM, H = -.55, 7.5                                                # Mitte und halbe Länge
ZF, ZR, SCH = 3.7, -6.9, 2.2                                     # Vorderfront, Rückwand, Schräge der Ecken
YG, YS, YT = 1.0, 1.85, 7.50                                     # Fuß, Sockel, Traufe
PV, PX, PY = 5.95, 2.55, 1.66                                    # Säulenachse vorn, äußere Säulen, Standfläche des Vorbaus
WEISS, STEIN = 'PiWeiss', 'PiSandGrau'
R = [(XM - H, ZF - SCH), (XM - H + SCH, ZF), (XM + H - SCH, ZF), (XM + H, ZF - SCH), (XM + H, ZR), (XM - H, ZR)]


def oben(g, w, s, br=.78):
    return fenster(g, w, s, br, 5.48, 6.25, fasche=(WEISS, .05), dep=.16, cols=2, rows=1, holz='PiRahmenHell')


def unten(g, w, s, br=.92, laden=True, seiten=(-1, 1)):
    return fenster(g, w, s, br, 2.35, 3.72, fasche=(STEIN, .07), dep=.16, cols=2, rows=3, holz='PiRahmenHell', laden='offen' if laden else None, aussen='PiLadenGrau', innen='PiLadenGrau', seiten=seiten)


def wand(g, P, ops, sockel=True):
    w = Wand(P)
    ops = ops(w)
    lochwand(g, w, 0, w.L, YG, YT - .1, ops, mat=WEISS, age=.25, ash=0)
    tueren = [o for o in ops if o.y0 < YS]
    k = [0] + [q for o in sorted(tueren, key=lambda o: o.a) for q in (o.a - .12, o.b + .12)] + [w.L]
    for a, b in zip(k[::2], k[1::2]):
        g.sweep('PiStein', [(a, 0), (b, 0)], [(.06, YG), (.06, YS - .04), (0, YS)], w=w, age=.55, ash=.2)
    return w


def tuer_(g, w, s, br, y1, mat):
    """Seitentür mit Oberlicht im schmalen Sandsteingewände"""
    o = Op(s, br, 1.35, y1)
    g.fenster(w, o, .18, frame=[(.12, 0), (.12, .03), (0, .03)], mat=STEIN, glas='GlasHaus', holz='PiRahmenHell', cols=2, rows=4, bar=.03, rahmen=.05, sill=False, age=.4, ash=0)
    tuerblatt(g, w, o, -.13, mat, y1 - .42)
    return o


def vorbau(g):
    m = dict(age=.4, ash=0)
    for y, a in ((PY, .0), (PY - .15, .32)):                      # Standfläche und Stufe
        w = Wand([(XM - PX - .55 - a, ZF), (XM - PX - .55 - a, PV + .55 + a), (XM + PX + .55 + a, PV + .55 + a), (XM + PX + .55 + a, ZF)])
        P = [w.xz(0), (XM - PX - .55 - a, PV + .55 + a), (XM + PX + .55 + a, PV + .55 + a), w.xz(w.L)]
        g.sweep('PiStein', P, [(-.02, YG), (-.02, y - .06), (0, y - .05), (0, y)], smooth=False, age=.55, ash=0)
        g.poly('PiPlatten', [(x, y, z) for x, z in P], n=(0, 1, 0), age=.5, ash=0)
    for i in range(4):
        x = XM - PX + 2 * PX * i / 3
        r = .275
        g.lathe(STEIN, (x, PV), [(r, PY), (r * .985, PY + 1.0), (r * .93, PY + 2.1), (r * .84, PY + 3.02), (r * .84, PY + 3.05), (r * .90, PY + 3.07), (r * .90, PY + 3.10), (r * 1.22, PY + 3.20)], 8 if lmlib.GROB else 18, age=.5, ash=0)
        q = Wand([(x - .36, PV), (x + .36, PV)])
        g.box(q, 0, .72, PY + 3.20, PY + 3.36, -.36, .36, STEIN, faces='flrtb', **m)
    for q in (-1, 1):                                            # Wandvorlagen
        x = XM + q * PX
        w = Wand([(x - .26, ZF), (x + .26, ZF)])
        g.box(w, 0, .52, PY, PY + 3.36, 0, .18, STEIN, faces='flr', **m)
    b, zf = PX + .30, PV + .30
    P = [(XM - b, ZF), (XM - b, zf), (XM + b, zf), (XM + b, ZF)]
    y0 = PY + 3.36
    g.sweep(STEIN, P, [(-.60, y0), (0, y0), (0, y0 + .26), (.03, y0 + .27), (.03, y0 + .33), (0, y0 + .35), (0, y0 + .52), (.08, y0 + .56), (.24, y0 + .60), (.26, y0 + .72), (0, y0 + .74)], age=.45, ash=0)
    g.poly(WEISS, [(XM - b + .5, y0 + .02, ZF), (XM + b - .5, y0 + .02, ZF), (XM + b - .5, y0 + .02, zf - .5), (XM - b + .5, y0 + .02, zf - .5)], n=(0, -1, 0), age=.3, ash=0)
    # Giebel und Satteldach
    ye, yf = y0 + .72, 6.98
    f = Wand([(XM - b, zf), (XM + b, zf)])
    t = f.L / 2
    g.poly(WEISS, [(XM - b, ye, zf - .04), (XM + b, ye, zf - .04), (XM, yf - .16, zf - .04)], n=(0, 0, 1), age=.3, ash=0)
    g.sweep(STEIN, [(-.26, ye + .02), (t, yf - .06), (f.L + .26, ye + .02)], [(-.22, -.04), (-.22, .06), (-.06, .20), (0, .24), (.06, .24), (.06, -.1)], w=f, plane='v', smooth=False, **m)
    for q in (-1, 1):
        D = [(XM + q * (b + .28), ye + .06, zf + .24), (XM, yf + .05, zf + .24), (XM, yf + .05, ZF), (XM + q * (b + .28), ye + .06, ZF)]
        g.dach('PiSchiefer', D, age=.4, ash=0)
        g.tube('BlechDunkel', [(XM + q * (b + .32), ye + .03, zf + .22), (XM + q * (b + .32), ye + .03, ZF)], .06, 5, **N0)


def dach(g):
    A = 10.94
    F0, F1 = (-2.74, A, -1.75), (1.81, A, -1.75)
    m = np.array(R).mean(0)
    e = .32
    E = []
    for i in range(6):
        a, b, c = np.array(R[i - 1]), np.array(R[i]), np.array(R[(i + 1) % 6])
        n = [np.array([-(q[1]), q[0]]) / np.linalg.norm(q) for q in (b - a, c - b)]
        v = (n[0] + n[1]) / (1 + n[0] @ n[1])
        v = v if v @ (b - m) > 0 else -v
        E.append((float(b[0] + v[0] * e), YT + .12, float(b[1] + v[1] * e)))
    for D in ((E[1], E[2], F1, F0), (E[0], E[1], F0), (E[2], E[3], F1), (E[3], E[4], F1), (E[4], E[5], F0, F1), (E[5], E[0], F0)):
        g.dach('PiSchiefer', D, age=.35, ash=0)
    if not lmlib.GROB:
        for a, b in ((E[0], F0), (E[1], F0), (E[2], F1), (E[3], F1), (E[4], F1), (E[5], F0), (F0, F1)):
            g.tube('PiSchiefer', [a, b], .05, 5, age=.5, ash=0)
    g.sweep(WEISS, R, [(0, YT - .32), (.05, YT - .30), (.05, YT - .14), (.14, YT - .04), (.24, YT), (.24, YT + .06)], closed=True, age=.3, ash=0)
    g.sweep('BlechDunkel', R, [(.24, YT + .02), (.38, YT + .02), (.42, YT + .12), (.30, YT + .14)], closed=True, **N0)
    for x, z in ((-2.7, -2.1), (1.0, -.5)):                       # zwei weiß geputzte Schornsteine
        P = [(x - .42, z + .42), (x + .42, z + .42), (x + .42, z - .42), (x - .42, z - .42)]
        g.sweep(WEISS, P, [(0, 9.5), (0, 11.98), (.07, 12.0), (.07, 12.10), (-.1, 12.12)], closed=True, smooth=False, age=.35, ash=0)
        g.poly('BlechDunkel', [(a, 12.12, b) for a, b in P], n=(0, 1, 0), **N0)


def bau():
    g = Geo()
    g.raum = MUSEUM
    # Vorderfront: Mittelfeld hinter dem Vorbau mit Putzfugen
    def front(w):
        c = w.L / 2
        o = Op(c, 1.35, PY, 4.05)
        g.fenster(w, o, .22, frame=[(.06, 0), (.06, .04), (0, .04)], mat=WEISS, glas='GlasHaus', holz='PiTuer', cols=2, rows=4, sill=False, age=.3, ash=0)
        return [o] + [unten(g, w, c + q * 4.55, .80, seiten=(q,)) for q in (-1, 1)] + [oben(g, w, c + q * 4.55, .62) for q in (-1, 1)]
    f = wand(g, [R[1], R[2]], front)
    c = f.L / 2
    if not lmlib.GROB:
        nuten(g, f, c - 3.75, c + 3.75, YS + .05, YT - .55, ops=(Op(c, 1.6, PY, 4.15),), h=.44, br=.03, mat='PiSandGrau')
    for P in ([R[0], R[1]], [R[2], R[3]]):
        wand(g, P, lambda w: [unten(g, w, w.L / 2, 1.05), oben(g, w, w.L / 2, 1.02)])
    # Schmalseiten: drei kleine Fenster oben, unten zwei Türen und ein schmales Fenster
    for P, q in (([R[5], R[0]], 1), ([R[3], R[4]], -1)):
        def seite(w):
            p = lambda s: s if q > 0 else w.L - s
            L = [oben(g, w, p(s)) for s in (1.5, 4.0, 6.7)]
            return L + [tuer_(g, w, p(3.75), .95, 3.95, 'PiRahmenHell'), tuer_(g, w, p(6.7), .98, 3.95, 'PiLadenGrau'), fenster(g, w, p(1.4), .62, 3.20, 3.88, fasche=(STEIN, .06), dep=.14, cols=2, rows=1, holz='PiRahmenHell')]
        wand(g, P, seite)
    wand(g, [R[4], R[5]], lambda w: [k(g, w, s) for s in (1.9, 5.6, 9.4, 13.1) for k in (oben, unten)])
    g.sweep(WEISS, R, [(0, 4.40), (.05, 4.42), (.05, 4.64), (0, 4.68)], closed=True, age=.3, ash=0)
    if not lmlib.GROB:                                           # Fallrohre neben dem Mittelfeld
        for q in (-1, 1):
            g.tube('BlechDunkel', [(XM + q * 3.95, YT + .02, ZF + .30), (XM + q * 3.95, YT - .45, ZF + .09), (XM + q * 3.95, 1.4, ZF + .09)], .05, 6, **N0)
    vorbau(g)
    dach(g)
    g.kol(R, .5, 9)
    g.kol([(XM - PX - .5, ZF), (XM - PX - .5, PV + .5), (XM + PX + .5, PV + .5), (XM + PX + .5, ZF)], .5, PY)
    for i in range(4):
        x = XM - PX + 2 * PX * i / 3
        g.kol([(x - .25, PV - .25), (x - .25, PV + .25), (x + .25, PV + .25), (x + .25, PV - .25)], PY, 5)
    return entdoppeln(g)


def strahler():
    return [((XM + x, 1.6, 7.6), 70) for x in (-5, 5)]
