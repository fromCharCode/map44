"""Gemeinsames für das Lingnerschloss (Villa Stockhausen, Adolph Lohse 1850 bis 1853): Achsenkreuz, Höhen, Fenster, Giebel, Brüstungen.

Grundriss aus dem amtlichen Stadtmodell (2 cm), Höhen aus der Befliegung und aus Fotos der Elbseite, die über die bekannten Breiten
entzerrt sind. Örtliches Kreuz: x läuft an der Elbfront von links nach rechts, z zeigt zur Elbe, Nullpunkt Mitte der Front, y = 0 ist die
Schlossterrasse (43,95 m über der Spielnull).
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from johanneum import volutenkonsole

GRAD = 26.45                                                       # Richtung der Elbfront im Lageplan
OX, OZ, OY = 4748.90, -1433.72, 43.95
B, BI, BA, M, ZB = 12.80, 7.25, 11.10, 6.10, 1.0                   # halbe Hausbreite, Erker innen und außen, Mittelrisalit, Vorsprung
ZC, XR, ZN = -9.60, 11.43, -20.55                                  # Ende der Eckblöcke, zurückgesetzte Seite, Nordwand
TX, TZ, TA, TO = 9.42, -21.80, 3.62, 3.0                           # Türme: Mitte, Inkreis unten und oben
SO, GU, GO, BR, HA, HG = 2.70, 6.90, 7.64, 8.82, 14.35, 16.20      # Sockel, Gurtgesims unten und oben, Brüstung, Hauptgebälk, Oberkante Gesims
AT, HL = 17.13, 17.95                                              # Oberkante Attikasockel und Handlauf
ST, NU = 'Stone', 'Bossen'
RG, LG = 'RahmenGruen', 'LadenGruen'
k = lambda a=.42, f=0: dict(age=a, ash=f)
FL = [(.20, 0), (.20, .06), (.15, .085), (.12, .05), (.03, .05), (0, .02)]
W2 = math.sqrt(2) - 1


def okt(cx, cz, a):
    """Achteck mit Inkreis a, Seiten parallel zu den Achsen, in Laufrichtung der Wände; erste Seite zeigt zur Elbe"""
    e = a * W2
    return [(cx + x, cz + z) for x, z in ((-e, a), (e, a), (a, e), (a, -e), (e, -a), (-e, -a), (-a, -e), (-a, e))]


def seiten(P):
    return [Wand([p, q]) for p, q in zip(P, P[1:] + P[:1])]


def _wand(q, a, b):
    """Wand von a nach b für die Ostseite (q = 1); im Westen gespiegelt und umgekehrt durchlaufen, damit sie weiter nach außen zeigt"""
    return Wand([a, b]) if q > 0 else Wand([(-b[0], b[1]), (-a[0], a[1])])


def raum(w, s, y, d=0.0):
    x, z = w.xz(s, d)
    return (x, y, z)


def fe(g, w, s, br, y0, y1, kind='rect', dep=.26, cols=2, rows=3, frame=FL, d=0.0, alt=.36, bank=True, laden=0.0, glas='GlasHaus', kasten=0.0):
    """Fenster mit graugrünem Rahmen; laden = Höhe des herabgelassenen Rollladens, kasten = Höhe des Rollladenkastens"""
    o = Op(s, br, y0, y1, kind)
    g.fenster(w, o, dep, d=d, frame=frame, cols=cols, rows=rows, bar=.045, rahmen=.075, glas=glas, holz=RG, age=alt, ash=0)
    if laden and not lmlib.FLACH:
        g.box(w, o.a, o.b, o.top - laden, o.top, d - dep + .02, d - dep + .09, LG, faces='fb', **k(0))
        for i in range(int(laden / .055)):
            g.box(w, o.a, o.b, o.top - laden + .055 * i, o.top - laden + .055 * i + .012, d - dep + .09, d - dep + .10, LG, faces='fb', **k(0))
    if kasten and not lmlib.FLACH:
        g.box(w, o.a, o.b, o.top - kasten, o.top, d - dep + .02, d - .05, RG, faces='fb', **k(0))
        g.box(w, o.a, o.b, o.top - kasten - .05, o.top - kasten, d - dep + .02, d - dep + .10, RG, faces='fb', **k(0))
    if bank and kind == 'rect':
        g.box(w, o.a - .28, o.b + .28, y0 - .16, y0, d, d + .16, age=alt + .2, ash=0)
    return o


def verdachung(g, w, s, br, y, d=0.0, alt=.4):
    """gerades Gesims auf zwei Volutenkonsolen über einem Fenster, y = Fensterkopf"""
    h = br / 2 + .20
    g.box(w, s - h, s + h, y + .20, y + .52, d, d + .06, **k(alt))
    g.sweep(ST, [(s - h - .22, 0), (s + h + .22, 0)], [(d + .06, y + .52), (d + .10, y + .55), (d + .12, y + .60), (d + .30, y + .63), (d + .30, y + .71), (d + .34, y + .78), (d, y + .82)], w=w, caps=True, **k(alt + .12))
    if lmlib.FLACH:
        return
    for q in (-1, 1):
        volutenkonsole(g, w, s + q * (h + .08), y - .22, y + .62, .15, .26, d=d, mat=ST, k=k(alt + .1))
    if not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        g.scheibe(w, s, y + .36, [(.075, d + .06), (.065, d + .10), (.03, d + .085), (0, d + .11)], 10, **k(.6))
        for q in (-1, 1):
            g.tube(ST, [raum(w, s + q * (.12 + .05 * i), y + .36 + .035 * math.sin(i * 1.3), d + .075) for i in range(9)], .013, 4, **k(.6))
        g.grp = vor


def zahnreihe(g, w, s0, s1, y0, y1, d0, d1, teilung=.13, alt=.5):
    if lmlib.GROB:
        g.rect(w, s0, s1, y0, y1, (d0 + d1) / 2, ST, **k(alt + .2))
        return
    n = max(1, int(round((s1 - s0) / teilung)))
    vor, g.grp = g.grp, 'nah'
    for i in range(n):
        c = s0 + (s1 - s0) * (i + .5) / n
        g.box(w, c - teilung * .31, c + teilung * .31, y0, y1, d0, d1, faces='flrb', **k(alt))
    g.grp = vor


GURT = [(0, 6.58), (.035, 6.585), (.035, GU + .02), (.055, GU + .035), (.055, GU + .235), (.05, GU + .24), (.05, GU + .375), (.15, GU + .39), (.17, GU + .43), (.36, GU + .47), (.36, GU + .56), (.40, GU + .60), (.43, GU + .67), (.0, GO)]


def gurtgesims(g, P, geschlossen=False, zaehne=True):
    g.sweep(ST, P, GURT, closed=geschlossen, smooth=False, caps=not geschlossen, **k(.5))
    if zaehne:
        for p, q in zip(P, P[1:] + (P[:1] if geschlossen else [])):
            w = Wand([p, q])
            zahnreihe(g, w, 0, w.L, GU + .25, GU + .37, .05, .135)


def giebel(g, w, s, br, y, aus=.36, h=.62, d=0.0, tief=1.0, alt=.42, kranz=True, akro=1.0, hoch=0.0):
    """Dreiecksgiebel einer Ädikula: Gebälk unten bei y, waagerechtes Geison, Schräggesims, Kranzrelief, Palmetten. tief = Dachtiefe, hoch = zusätzliche Frieshöhe"""
    a = br / 2
    e = y + .60 + hoch
    bahn = [(s - a, -tief), (s - a, d), (s + a, d), (s + a, -tief)]
    g.sweep(ST, bahn, [(0, y), (0, y + .13), (.018, y + .135), (.018, y + .27), (.05, y + .31), (.0, y + .33), (0, e - .04), (.03, e - .02), (.03, e + .09), (.10, e + .10), (.12, e + .13), (aus, e + .16), (aus, e + .25), (0, e + .27)], w=w, smooth=False, **k(alt))
    zahnreihe(g, w, s - a - .08, s + a + .08, e, e + .085, d + .03, d + .095, .10)
    f = e + .25
    A, S_, C = (s - a - aus, f), (s, f + h), (s + a + aus, f)
    g.sweep(ST, [A, S_, C], [(.17, .0), (.17, aus + .05), (.13, aus + .04), (.09, aus), (.02, aus), (.0, aus - .02), (-.0, .10), (-.05, .06), (-.09, .0)], w=w, plane='v', base=d, caps=True, **k(alt + .12))
    V = [raum(w, s - a, f, d), raum(w, s + a, f, d), raum(w, s, f + h * a / (a + aus), d)]
    g.poly(ST, V, n=(w.n[0][0], 0, w.n[0][1]), **k(alt))
    c = math.hypot(a + aus, h)
    u = .17 * c / (a + aus)
    g.poly(ST, [raum(w, s - a, y, -tief), raum(w, s + a, y, -tief), raum(w, s + a, y, d), raum(w, s - a, y, d)], n=(0, -1, 0), **k(alt + .1))      # Untersicht des Gebälks
    for q in (-1, 1):                                              # Traufseite zwischen Geison und Dachblech
        x = s + q * (a + aus)
        g.poly(ST, [raum(w, x, f - .01, d + aus), raum(w, x, f - .01, -tief), raum(w, x, f + u - .02, -tief), raum(w, x, f + u - .02, d + aus)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **k(alt + .12))
    for q in (-1, 1):
        g.dach('ZinkDach', [raum(w, s + q * (a + aus), f + u - .02, d + aus), raum(w, s, f + h + u - .02, d + aus), raum(w, s, f + h + u - .02, -tief), raum(w, s + q * (a + aus), f + u - .02, -tief)], **k(.4))
    if kranz and not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        yk = f + h * .36
        r = h * .17
        g.tube(ST, [raum(w, s + r * math.cos(t), yk + r * math.sin(t), d + .035) for t in np.linspace(0, 2 * math.pi, 13)], r * .30, 6, **k(.55))
        for q in (-1, 1):
            g.tube(ST, [raum(w, s + q * (r * 1.3 + t * a * .52), yk + h * (.10 * math.sin(t * 9.4) - .12 * t), d + .03) for t in np.linspace(0, 1, 12)], [.045 * (1 - .7 * t) for t in np.linspace(0, 1, 12)], 5, **k(.55))
            for t in (.15, .4, .62):
                g.scheibe(w, s + q * (r * 1.3 + t * a * .52), yk - h * .12 * t, [(.075, d + .01), (.06, d + .05), (0, d + .065)], 7, sq=(1.3, .8), **k(.55))
        g.grp = vor
    if akro:
        yw = w.yaw(s)
        for x, yy, m in ((s, f + h + u - .03, .52), (s - a - aus + .20, f + u - .04, .40), (s + a + aus - .20, f + u - .04, .40)):
            g.fig('li_palmette', *raum(w, x, yy, d + aus - .16), yw, m * akro)


def zierbruestung(g, w, s0, s1, y0, y1, posten, felder, dick=.30, d=0.0, alt=.42, pb=.62):
    """Balkonbrüstung mit Relieffeldern zwischen Postamenten; posten = Achsen, felder = Zahl der Felder zwischen zwei Posten"""
    g.box(w, s0, s1, y0, y1 - .12, d - dick, d, faces='ftlr', **k(alt))
    r = Wand([w.xz(s1, d - dick), w.xz(s0, d - dick)])
    g.rect(r, 0, r.L, y0, y1 - .12, 0, ST, **k(alt))
    ende = [(s0, d - dick), (s0, d), (s1, d), (s1, d - dick)]
    g.sweep(ST, ende, [(0, y0), (.05, y0 + .02), (.05, y0 + .10), (0, y0 + .15)], w=w, smooth=False, **k(alt + .1))
    g.sweep(ST, ende, [(0, y1 - .16), (.05, y1 - .12), (.07, y1 - .03), (.05, y1), (-dick / 2, y1)], w=w, smooth=False, closed=True, **k(alt + .15))
    for p in posten:
        a, b = max(s0, p - pb / 2), min(s1, p + pb / 2)
        g.box(w, a, b, y0, y1 + .01, d, d + .06, faces='flrt', **k(alt))
        g.sweep(ST, [(a, d), (a, d + .06), (b, d + .06), (b, d)], [(0, y1 - .16), (.05, y1 - .12), (.07, y1 - .03), (.05, y1 + .012)], w=w, smooth=False, **k(alt + .15))
        if not lmlib.GROB:
            rahmenfeld(g, w, p, (y0 + y1) / 2 + .02, (b - a) * .56, (y1 - y0) * .50, d + .06)
    for p, q in zip(posten, posten[1:]):
        L = q - p - pb
        for i in range(felder):
            c = p + pb / 2 + L * (i + .5) / felder
            h = (y1 - y0) * .42
            rahmenfeld(g, w, c, (y0 + y1) / 2 + .02, L / felder * .80, h, d, relief=True)


def rahmenfeld(g, w, s, y, br, h, d, relief=False, alt=.55):
    if lmlib.FLACH:
        return
    P = [(s - br / 2, y - h / 2), (s - br / 2, y + h / 2), (s + br / 2, y + h / 2), (s + br / 2, y - h / 2)]
    g.sweep(ST, P, [(.045, d + .002), (.04, d + .03), (.01, d + .03), (0, d + .004)], w=w, plane='v', closed=True, **k(alt))
    if relief and not lmlib.GROB:
        g.rect(w, s - br / 2, s + br / 2, y - h / 2, y + h / 2, d + .004, ST, **k(.78))
        vor, g.grp = g.grp, 'nah'
        r = h * .26
        g.scheibe(w, s, y, [(r * .9, d + .01), (r * .75, d + .05), (r * .35, d + .035), (0, d + .06)], 9, **k(.5))
        for q in (-1, 1):
            c = s + q * br * .30
            t = np.linspace(0, 1, 13)
            g.tube(ST, [raum(w, c + r * (1 - .75 * v) * math.cos(4.6 * v * q + (0 if q > 0 else math.pi)), y + r * (1 - .75 * v) * math.sin(4.6 * v * q) * -q, d + .03) for v in t], [h * .055 * (1 - .4 * v) for v in t], 5, **k(.5))
            for u in (-1, 1):
                g.scheibe(w, s + q * br * .15, y + u * h * .28, [(h * .13, d + .004), (h * .09, d + .045), (0, d + .05)], 6, sq=(1.3, .7), **k(.5))
                g.scheibe(w, s + q * br * .43, y + u * h * .26, [(h * .11, d + .004), (h * .07, d + .045), (0, d + .05)], 6, sq=(1.1, .8), **k(.5))
        g.grp = vor


def rosettenfries(g, w, s0, s1, y, d, teilung=.67, r=.10):
    if lmlib.GROB:
        return
    n = max(1, int(round((s1 - s0) / teilung)))
    vor, g.grp = g.grp, 'nah'
    for i in range(n):
        g.scheibe(w, s0 + (s1 - s0) * (i + .5) / n, y, [(r, d), (r, d + .03), (r * .7, d + .055), (r * .45, d + .035), (0, d + .06)], 10, **k(.72))
    g.grp = vor


def kanneluren(g, c, ru, ro, y0, y1, n=20, tief=.10, alt=.45, mat=ST):
    """kannelierter Schaft um die Achse c = (x, z), in der Fernstufe glatt"""
    phi, t = [], []
    for i in range(n):
        for u, v in ((0, 0), (.20, 0), (.38, .75), (.60, 1.0), (.82, .75)):
            phi.append((i + u) / n * 2 * math.pi)
            t.append(v)
    phi, t = np.array(phi + [2 * math.pi]), np.array(t + [0.0])
    h = y1 - y0
    ys, ein = np.array([0, .015, .05, .5, .95, .985, 1.0]) * h + y0, np.array([0, .7, 1, 1, 1, .7, 0])
    if lmlib.GROB:
        phi = np.linspace(0, 2 * math.pi, 7 if lmlib.FLACH else 11)
        t, ys, ein = np.full(len(phi), .5), np.array([y0, y1]), np.array([1, 1])
    r = ru - (ru - ro) * ((ys - y0) / h) ** 1.6
    R = r[None] * (1 - tief * t[:, None] * ein[None])
    P, Y = np.meshgrid(phi, ys, indexing='ij')
    V = np.stack([c[0] + R * np.cos(P), Y, c[1] + R * np.sin(P)], -1)
    N = np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0))
    N /= np.maximum(1e-9, np.linalg.norm(N, axis=-1, keepdims=True))
    N[(N[..., 0] * np.cos(P) + N[..., 2] * np.sin(P)) < 0] *= -1
    g.grid(mat, V, N, np.stack([P * ru, Y], -1), age=alt, ash=0)


def wandsaeule(g, w, s, d, r, y0, y1, alt=.45, halsband=True, plinthe=True, n=20):
    """schlanke Säule der Seitenflügel: attischer Fuß, Kanneluren, Hals mit Rosetten, Wulst und quadratische Platte"""
    c = w.xz(s, d)
    p = r * 1.42
    hb = r * .95
    u = y0
    if plinthe:
        g.box(w, s - p, s + p, y0, y0 + r * .32, d - p, d + p, faces='flrtk'.replace('k', ''), **k(alt + .3))
        rk = Wand([w.xz(s + p, d - p), w.xz(s - p, d - p)])
        g.rect(rk, 0, rk.L, y0, y0 + r * .32, 0, ST, **k(alt + .3))
        u += r * .32
    g.lathe(ST, c, [(r * 1.36, u), (r * 1.40, u + hb * .16), (r * 1.32, u + hb * .32), (r * 1.14, u + hb * .40), (r * 1.12, u + hb * .55), (r * 1.24, u + hb * .66), (r * 1.22, u + hb * .82), (r * 1.06, u + hb * .92), (r * 1.03, u + hb)], 20, **k(alt + .25))
    ro = r * .84
    hc = r * 1.55
    kanneluren(g, c, r, ro, u + hb, y1 - hc, n, alt=alt)
    b = y1 - hc
    g.lathe(ST, c, [(ro, b), (ro * 1.10, b + hc * .04), (ro * 1.10, b + hc * .10), (ro * .99, b + hc * .13), (ro * .99, b + hc * .46), (ro * 1.08, b + hc * .50), (ro * 1.10, b + hc * .55), (ro * 1.36, b + hc * .74), (ro * 1.40, b + hc * .80)], 20, **k(alt + .1))
    t = ro * 1.52
    for ww, L in ((w, 1), (Wand([w.xz(s + 1, d), w.xz(s - 1, d)]), 0)):
        x, e = (s, d) if L else (1.0, 0.0)
        g.box(ww, x - t, x + t, b + hc * .78, y1, e, e + t, faces='flrtb', **k(alt + .15))
    if halsband and not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        for i in range(8):
            a = i * math.pi / 4
            q = Wand([(c[0] - math.sin(a) * -.1, c[1] - math.cos(a) * .1), (c[0] + math.sin(a) * -.1, c[1] + math.cos(a) * .1)])
            g.scheibe(q, .1, b + hc * .30, [(hc * .13, ro * .97), (hc * .10, ro * 1.09), (0, ro * 1.12)], 7, **k(alt + .2))
        g.grp = vor


def vase(g, x, z, y, yaw=0.0):
    g.fig('li_vase', x, y, z, yaw, 1.62)


def urne(g, x, z, y, h=.62):
    """kleine gerippte Deckelurne auf den Turmbalustraden"""
    q = [(.17, 0), (.17, .06), (.07, .12), (.08, .18), (.23, .34), (.27, .46), (.29, .49), (.24, .53), (.12, .60), (.10, .66), (.12, .70), (.07, .84), (0, 1.0)]
    g.lathe(ST, (x, z), [(a * h * 1.05, y + b * h) for a, b in q], 12, **k(.85))


def bogenring_(g, w, o, br=.22, d=0.0, alt=.45, schluss=True):
    """profilierte Archivolte auf Kämpfern mit Schlussstein"""
    r = o.w / 2
    P = [(o.c + (r + br) * math.cos(a), o.y1 + (r + br) * math.sin(a)) for a in np.linspace(math.pi, 0, 9 if lmlib.GROB else 19)]
    g.sweep(ST, P, [(0, d), (0, d + .06), (-.04, d + .075), (-.07, d + .045), (-br * .62, d + .045), (-br * .70, d + .03), (-br, d + .03), (-br, d)], w=w, plane='v', **k(alt + .1))
    for q in (-1, 1):
        a = o.c + q * r
        b = o.c + q * (r + br + .03)
        g.sweep(ST, [(min(a, b), 0), (max(a, b), 0)], [(d, o.y1 - .22), (d + .05, o.y1 - .19), (d + .05, o.y1 - .10), (d + .10, o.y1 - .06), (d + .10, o.y1), (d, o.y1 + .01)], w=w, caps=True, smooth=False, **k(alt + .15))
    if schluss:
        schlussstein(g, w, o.c, o.top - .02, o.top + br + .05, .24, .17, d=d + .15, alt=alt + .15, d0=d)


def ionisch_k(g, w, s, d, r, y0, y1, alt=.42):
    """kannelierte ionische Säule der Eingangshalle: attischer Fuß, Schaft mit 20 Kehlen, Volutenkapitell"""
    c = w.xz(s, d)
    hb, hc = r * .95, r * 1.10
    kanneluren(g, c, r, r * .86, y0 + hb, y1 - hc, 20, alt=alt)
    g.lathe(ST, c, [(r * 1.36, y0), (r * 1.40, y0 + hb * .16), (r * 1.33, y0 + hb * .32), (r * 1.14, y0 + hb * .42), (r * 1.12, y0 + hb * .56), (r * 1.23, y0 + hb * .68), (r * 1.20, y0 + hb * .84), (r * 1.02, y0 + hb)], 20, **k(alt + .2))
    e = y1 - hc
    g.lathe(ST, c, [(r * .86, e), (r * .95, e + r * .03), (r * .95, e + r * .10), (r * .88, e + r * .14), (r * 1.10, e + r * .52)], 20, **k(alt + .1))
    g.box(w, s - r * 1.2, s + r * 1.2, e + r * .46, e + r * .84, d - r * .98, d + r * .98, faces='flrtb', **k(alt))
    h = Wand([w.xz(s + 3, d), w.xz(s - 3, d)])
    g.rect(h, 3 - r * 1.2, 3 + r * 1.2, e + r * .46, e + r * .84, r * .98, ST, **k(alt))
    for ww, x in ((w, s), (h, 3.0)):
        q = d if ww is w else 0.0
        g.box(ww, x - r * 1.36, x + r * 1.36, e + r * .84, y1, q, q + r * 1.2, faces='flrb', **k(alt + .1))
        for v in (-1, 1):
            g.scheibe(ww, x + v * r * 1.10, e + r * .36, [(r * .46, q + r * .1), (r * .46, q + r * .98), (r * .36, q + r * 1.04), (r * .32, q + r * .97), (r * .20, q + r * .99), (r * .15, q + r * 1.08), (0, q + r * 1.1)], 14, **k(alt + .15))
