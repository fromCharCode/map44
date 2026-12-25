"""Bauteile der verputzten Kirchen und Gemeindehäuser in Löbtau: Sprossenfenster, Walmdächer mit Aufschiebling, Gauben, Rinnen"""
from kirchenlib import *
import lmlib

GL, WS = 'GlasHaus', 'SprosseWeiss'
ZI, ZN = 'ZiegelLoebtau', 'Zink'


def fenster(g, w, c, y0, y1, br, putz, cols=2, rows=2, dep=.16, glas=GL, holz=WS, bank='BlechDunkel', art='rect', bar=.045, rahmen=.065, faschen=0.0, n=None, laibung=.35):
    """Holzfenster in glatter Putzlaibung mit Blechbank; liefert die Öffnung für panel"""
    o = Op(c, br, y0, y1, art, n=n) if n else Op(c, br, y0, y1, art)
    fr = [(faschen, 0), (faschen, .025), (0, .025)] if faschen else None
    g.fenster(w, o, dep=dep, mat=putz, glas=glas, holz=holz, cols=cols, rows=rows, bar=bar, rahmen=rahmen, frame=fr, ash=0, age=laibung)
    if bank and not lmlib.FLACH:
        g.box(w, o.a - .04, o.b + .04, y0 - .05, y0 + .01, -.02, .07, bank, faces='flrt', ash=0, age=.4)
    return o


def rinne(g, a, b, y, r=.07, mat=ZN, caps=True):
    """vorgehängte halbrunde Rinne entlang a nach b, y = Traufkante"""
    w = Wand([a, b])
    if lmlib.GROB:
        g.box(w, 0, w.L, y - .12, y + .03, 0, .14, mat, faces='fbt', ash=0, age=.3)
        return
    P = [(r + r * math.cos(t), y + .01 + r * math.sin(t)) for t in np.radians(np.linspace(180, 360, 6))]
    g.sweep(mat, [(0, 0), (w.L, 0)], P + [(2 * r - .012, y + .012), (.012, y + .012)], w=w, caps=caps, ash=0, age=.3)


def fallrohr(g, w, s, y1, y0, aus=.10, trauf=.40, mat=ZN, r=.045):
    """Regenrohr vor der Wand w an der Stelle s, mit Schwanenhals von der Traufe"""
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    g.tube(mat, [punkt(w, s, y1, trauf), punkt(w, s, y1 - .14, trauf), punkt(w, s, y1 - .14 - max(.1, trauf - aus) * .9, aus), punkt(w, s, y0 + .12, aus), punkt(w, s, y0, aus + .08)], r, 7, ash=0, age=.3)
    for y in np.arange(y0 + 1.4, y1 - .8, 2.2):
        g.lathe(mat, w.xz(s, aus), [(r, y), (r + .015, y + .005), (r + .015, y + .04), (r, y + .045)], 7, ash=0, age=.4)
    g.grp = gr


def walm(g, x0, x1, z0, z1, yt, yf, fa, fb, zf, mat=ZI, fuss=.9, steig=.80, laengs=True, first=True, **k):
    """Walmdach über der Traufe x0..x1, z0..z1 auf Höhe yt, First von fa bis fb bei zf auf Höhe yf; fuss = Breite des flacheren Aufschieblings,
    steig = dessen Neigung. laengs=False vertauscht die Achsen (First läuft dann entlang z)"""
    k = k or dict(ash=1, age=.35)
    t = (lambda x, y, z: (x, y, z)) if laengs else (lambda x, y, z: (z, y, x))
    yk = yt + fuss * steig
    if lmlib.GROB > .2:
        fuss, yk = 0, yt
    a, b, c, d = x0 + fuss * .75, x1 - fuss * .75, z0 + fuss, z1 - fuss
    if fuss:
        for q in ([(x0, yt, z1), (x1, yt, z1), (b, yk, d), (a, yk, d)], [(x1, yt, z0), (x0, yt, z0), (a, yk, c), (b, yk, c)],
                  [(x0, yt, z0), (x0, yt, z1), (a, yk, d), (a, yk, c)], [(x1, yt, z1), (x1, yt, z0), (b, yk, c), (b, yk, d)]):
            g.dach(mat, [t(*p) for p in q], **k)
    A, B_ = (fa, yf, zf), (fb, yf, zf)
    for q in ([(a, yk, d), (b, yk, d), B_, A], [(b, yk, c), (a, yk, c), A, B_], [(a, yk, c), (a, yk, d), A], [(b, yk, d), (b, yk, c), B_]):
        g.dach(mat, [t(*p) for p in q], **k)
    if first and not lmlib.GROB:
        kk = dict(ash=0, age=.45)
        g.tube(mat, [t(*A), t(*B_)], .10, 6, **kk)
        for p, e in (((a, yk, d), A), ((a, yk, c), A), ((b, yk, d), B_), ((b, yk, c), B_)):
            g.tube(mat, [t(*p), t(*e)], .085, 5, **kk)


def traufkasten(g, P, yt, aus, putz, y0=None, closed=True, mat=None):
    """Untersicht und Putzkehle zwischen Wand und Traufkante, P = Wandgrundriss gegen den Uhrzeigersinn"""
    g.sweep(putz, P, [(0, yt - .42), (.03, yt - .40), (.08, yt - .26), (.10, yt - .12), (aus, yt - .10), (aus, yt + .01)], closed=closed, caps=not closed, ash=0, age=.45)


def flachgaube(g, w, s, y0, y1, br, tief, n, putz='SchieferGaube', fb=.95, fh=1.25, dach='BlechDunkel', ueber=.12):
    """Schleppgaube mit schiefergedeckten Wangen und n Fenstern; w = Wandlinie der Gaubenfront, y0 Fuß, y1 Dachkante, tief = Tiefe bis ins Dach"""
    ops = []
    for i in range(n):
        c = s + (i - (n - 1) / 2) * br / n
        ops.append(fenster(g, w, c, y0 + .12, y0 + .12 + fh, fb, putz, rows=2, dep=.10))
    g.panel(w, s - br / 2, s + br / 2, y0, y1, ops, 0, putz, ash=1, age=.4)
    q = lambda e, y, d: punkt(w, e, y, d)
    for e, r in ((s - br / 2, -1), (s + br / 2, 1)):
        v = Wand([w.xz(e, -tief), w.xz(e, 0)] if r < 0 else [w.xz(e, 0), w.xz(e, -tief)])
        g.rect(v, 0, v.L, y0 - .4, y1, 0, putz, ash=1, age=.45)
    u = ueber
    g.dach(dach, [q(s - br / 2 - u, y1 + .02, u + .08), q(s + br / 2 + u, y1 + .02, u + .08), q(s + br / 2 + u, y1 + .10 + tief * .10, -tief), q(s - br / 2 - u, y1 + .10 + tief * .10, -tief)], ash=0, age=.35)
    for a, b, c, d in ((s - br / 2 - u, u + .08, s + br / 2 + u, u + .08), (s + br / 2 + u, u + .08, s + br / 2 + u, -tief), (s - br / 2 - u, -tief, s - br / 2 - u, u + .08)):
        v = Wand([w.xz(a, b), w.xz(c, d)])
        g.rect(v, 0, v.L, y1 - .12, y1 + .03, 0, dach, ash=0, age=.4)
    g.poly(dach, [q(s - br / 2 - u, y1 - .12, u + .08), q(s + br / 2 + u, y1 - .12, u + .08), q(s + br / 2 + u, y1 - .12, 0), q(s - br / 2 - u, y1 - .12, 0)], n=(0, -1, 0), ash=0, age=.7)
