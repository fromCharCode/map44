"""Taschenbergpalais, Höfe: Einfriedungen mit Schmiedegittern, Pfeilern und Puttenlaternen, Grottenbrunnen, Pflaster, Bepflanzung,
Pförtnerhaus und Fahnenmasten. Lage der Pfeiler aus einem gelösten Foto, Zaunflucht aus OSM."""
from taschenlib import *
from landhauslib import _r
from terrassenlib import schirm, tisch, stab
from akademielib import schrift

INFO = {"file": "taschen_hof.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 10.0, "zelle": 26.0, "boden": -1.5,
        "notes": "Taschenbergpalais, Hofeinfriedungen und Ausstattung nach Fotos."}
ZB = -.40                                                          # Achse der Einfriedung
HW, HE, HI = -1.47, -1.49, -1.55                                   # Pflasterhöhen Westhof, Osthof, Innenhof
ST = 'Stone'
SW, SM, SN = dict(age=.92, ash=0), dict(age=.80, ash=0), dict(age=.66, ash=0)
MAU, KAPPE = -.92, 1.50                                            # Oberkante Sockelmauer, Pfeilerkappe
ANSICHTEN = {
    'zaun_w': ((370.5, .3, -206), (365.5, .6, -191), 52, (330, 40)), 'zaun_o': ((436.5, .2, -184), (430.5, .5, -172), 60, (340, 40)), 'pfeiler': ((371.8, .6, -198.0), (366.9, 1.0, -191.2), 44, (330, 40)),
    'grotte': ((364.6, .2, -186), (371.8, -.3, -190.2), 58, (150, 50)), 'osthof': ((424, 7.5, -159), (433, -1.4, -169), 66, (30, 50)), 'tor': ((431.8, .1, -178.4), (430.0, .1, -172), 52, (340, 40)),
    'westhof': ((366.6, .1, -194), (365.2, .3, -177), 66, (340, 50)), 'mast': ((382, .5, -214), (362, 3.5, -200), 60, (330, 40)), 'innenhof': ((378, 8.5, -166), (393, -1.5, -150), 70, (330, 50)), 'cafe': ((318, .8, -160), (330, .0, -140), 60, (250, 40)),
}


# ---------------------------------------------------------------- Schmiedeeisen
def zug(g, w, d, P, r, segs=5, mat='Eisen'):
    g.tube(mat, [_r(w, s, y, d) for s, y in P], r, segs, **N0)


def volute(s, y, r, a0, um, seite=1, n=11):
    """Spirale von außen nach innen: Mittelpunkt (s, y), Radius r, Anfangswinkel a0, um Umdrehungen"""
    return [(s + r * (1 - .82 * t) * math.cos(a0 + seite * 2 * math.pi * um * t), y + r * (1 - .82 * t) * math.sin(a0 + seite * 2 * math.pi * um * t)) for t in np.linspace(0, 1, n)]


def zierrat(g, w, d, s, y0, y1, br):
    """Mittelstück eines Gitterfelds: gegenständige Voluten zwischen zwei Stäben, oben die Krone mit Blattwerk"""
    vor, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        zug(g, w, d, [(s + q * br, y0), (s + q * br, y1 - .28), (s + q * br * .80, y1 - .10), (s + q * br * .25, y1 + .02), (s, y1 + .03)], .014)
        h = (y1 - y0 - .30) / 4
        for i in range(4):
            y = y0 + .02 + h * i
            zug(g, w, d, [(s, y + .03)] + [(s + q * br * .55, y + h * .10), (s + q * br * .88, y + h * .42)] + volute(s + q * br * .50, y + h * .56, br * .42, 0 if q > 0 else math.pi, .95, q), .011)
            zug(g, w, d, [(s, y + h * .95), (s + q * br * .30, y + h * .72), (s + q * br * .22, y + h * .48), (s, y + h * .30)], .009, 4)
        zug(g, w, d, [(s + q * br, y1 - .34)] + volute(s + q * (br + .10), y1 - .26, .10, math.pi if q > 0 else 0, 1.0, -q), .012)
    g.grp = vor
    figur(g, 'ta_eisenkrone', w, s, y1 - .06, d + .02, 1.0, 'Eisen')
    figur(g, 'ta_eisenlaub', w, s, y0 + (y1 - y0) * .42, d + .02, .8, 'Eisen')


def gitterfeld(g, w, s0, s1, y0, d, hoch, mitte=True, dell=.55, tief=.26, krone=.24):
    """Gitterfeld aus Rundstäben: Oberholm fällt von den Enden zur Delle und steigt zur Mitte, unten ein Band aus Voluten.
    hoch = Höhe an den Enden, dell = Lage der Delle (0 Mitte, 1 Ende)"""
    m, b = (s0 + s1) / 2, (s1 - s0) / 2
    T = [0, .10, .24, dell, .84, .95, 1.0]
    H = [krone, krone - .02, krone * .35 - tief * .4, -tief, -tief * .25, 0, -.03] if mitte else [-tief, -tief, -tief * .98, -tief * .72, -.05, 0, -.03]
    xs = np.linspace(0, 1, 40)
    hs = np.interp(xs, T, H)
    for _ in range(3):
        hs[1:-1] = (hs[:-2] + 2 * hs[1:-1] + hs[2:]) / 4
    ob = lambda s: hoch + float(np.interp(abs(s - m) / b, xs, hs))
    bm = .19 if mitte else 0.0
    for q in (-1, 1):
        S = [m + q * (bm + (b - bm) * t) for t in np.linspace(0, 1, 15)]
        zug(g, w, d, [(s, y0 + ob(s)) for s in S], .021, 6)
        vor, g.grp = g.grp, 'nah'
        if mitte:
            zug(g, w, d, volute(m + q * (bm + .02), y0 + ob(m + q * bm) - .10, .10, math.pi / 2, .9, q), .014)
        zug(g, w, d, volute(m + q * (b - .02), y0 + ob(m + q * b) - .13, .13, math.pi / 2, .9, -q), .016)
        g.grp = vor
        figur(g, 'ta_eisenlaub', w, m + q * b * dell, y0 + ob(m + q * b * dell) - .10, d + .02, 1.0, 'Eisen')
    for y, r in ((.05, .014), (.27, .010)):
        zug(g, w, d, [(s0, y0 + y), (s1, y0 + y)], r, 4)
    vor, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        n = max(2, round((b - bm - .06) / .27))                    # Stabpaare, oben durch einen Rundbogen verbunden
        c = (b - bm - .06) / n
        for i in range(n):
            s = m + q * (bm + .03 + c * (i + .5))
            h = min(ob(s - c / 4), ob(s + c / 4)) - .05
            r = c / 4
            zug(g, w, d, [(s - r, y0 + .05), (s - r, y0 + h - r)] + [(s - r * math.cos(a), y0 + h - r + r * math.sin(a)) for a in np.linspace(.5, math.pi - .5, 5)] + [(s + r, y0 + h - r), (s + r, y0 + .05)], .0105, 5)
            for e in (-1, 1):                                      # Fußvoluten
                zug(g, w, d, [(s, y0 + .06), (s + e * r * .5, y0 + .10)] + volute(s + e * r * .95, y0 + .17, r * .80, -math.pi / 2, .8, e, 8), .009, 4)
    g.grp = vor
    for s in (s0 + .012, s1 - .012):
        zug(g, w, d, [(s, y0), (s, y0 + ob(s) - .05)], .018, 5)
    if mitte:
        zierrat(g, w, d, m, y0 + .05, y0 + hoch + krone, bm)
    return ob


def torfluegel(g, w, s0, s1, y0, d, hoch):
    """Torflügel: unten eine Füllung mit Rosette und Palmetten, darüber Stäbe wie im Zaun"""
    b = s1 - s0
    for s in (s0 + .02, s1 - .02):
        zug(g, w, d, [(s, y0), (s, y0 + hoch - .16)], .022, 6)
    for y in (.03, .56, .62):
        zug(g, w, d, [(s0, y0 + y), (s1, y0 + y)], .014, 4)
    vor, g.grp = g.grp, 'nah'
    m, y = (s0 + s1) / 2, y0 + .30
    zug(g, w, d, [(m + .13 * math.cos(a), y + .13 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)], .010, 4)
    for q in (-1, 1):
        for v in (-1, 1):
            zug(g, w, d, [(m + q * .13, y), (m + q * .26, y + v * .05)] + volute(m + q * .36, y + v * .11, .10, math.pi if q > 0 else 0, .85, -q * v), .010, 4)
            zug(g, w, d, [(m + q * (b / 2 - .06), y + v * .22), (m + q * .30, y + v * .235), (m + q * .10, y + v * .20)], .010, 4)
        zug(g, w, d, [(m + q * .30, y), (m + q * (b / 2 - .05), y)], .009, 4)
    for i in range(8):
        a = i * math.pi / 4
        zug(g, w, d, [(m, y), (m + .13 * math.cos(a), y + .13 * math.sin(a))], .008, 4)
    g.grp = vor
    figur(g, 'ta_eisenlaub', w, m, y - .11, d + .015, .62, 'Eisen')


def tor(g, w, s0, s1, y0, d, hoch):
    """geschlossenes zweiflügeliges Tor zwischen den Pfeilern, Oberholm hängt zur Mitte durch"""
    m = (s0 + s1) / 2
    torfluegel(g, w, s0 + .04, m - .02, y0, d, .75)
    torfluegel(g, w, m + .02, s1 - .04, y0, d, .75)
    gitterfeld(g, w, s0 + .04, s1 - .04, y0 + .62, d, hoch - .62, False, .72, .30)
    g.box(w, m - .035, m + .035, y0, y0 + hoch - .30, d - .02, d + .03, 'Eisen', faces='flrtb', **N0)
    figur(g, 'ta_eisenkrone', w, m, y0 + hoch - .52, d + .03, 1.15, 'Eisen')
    g.box(w, m - .20, m + .20, y0 + 1.05, y0 + 1.22, d - .015, d + .035, 'Eisen', faces='flrtb', **N0)


# ---------------------------------------------------------------- Steinteile
def pfeiler(g, w, s, br=1.06, tiefe=.92):
    """Sandsteinpfeiler mit doppelter Lisene, Karniesgesims und Plinthe; darauf das Puttenpaar mit der Laterne"""
    b, t = br / 2, tiefe / 2
    R = [w.xz(s - b, t), w.xz(s + b, t), w.xz(s + b, -t), w.xz(s - b, -t)]
    g.sweep(ST, R, [(.10, FUSS), (.10, -1.02), (.06, -.95), (.02, -.90), (0, -.86), (0, 1.02), (.03, 1.04), (.03, 1.10), (.05, 1.13), (.10, 1.20), (.10, 1.24), (.14, 1.27), (.15, 1.40), (.12, 1.43), (-.06, KAPPE)], closed=True, **SW)
    g.poly(ST, [(x, KAPPE, z) for x, z in gehrung(R, -.06)], n=(0, 1, 0), **SW)
    for q in (-1, 1):
        for e in (t, -t):
            v = 1 if e > 0 else -1
            f = w if v > 0 else Wand([w.xz(s + b, -t), w.xz(s - b, -t)])
            c, d0 = (s + q * b * .50, t) if v > 0 else (b + q * b * .50, 0)
            g.box(f, c - b * .36, c + b * .36, -.86, 1.02, d0, d0 + .045, ST, faces='flr', c=.02, **SM)
    P = [w.xz(s - .42, .33), w.xz(s + .42, .33), w.xz(s + .42, -.33), w.xz(s - .42, -.33)]
    g.sweep(ST, P, [(.03, KAPPE - .02), (.03, KAPPE + .13), (0, KAPPE + .17), (-.05, KAPPE + .17)], closed=True, **SW)
    g.poly(ST, [(x, KAPPE + .17, z) for x, z in gehrung(P, -.05)], n=(0, 1, 0), **SW)


def puttenlaterne(g, w, s, name):
    y = KAPPE + .165
    figur(g, name, w, s, y, 0, .96, 'Patina')
    x = w.xz(s + (-.02 if name == 'ta_paar' else .02), -.06)
    yl = y + .90
    g.lathe('Eisen', x, [(.05, yl), (.035, yl + .05), (.075, yl + .08), (.10, yl + .10), (.095, yl + .13)], 12, **N0)
    g.lathe('Milchglas', x, [(.085, yl + .12), (.135, yl + .22), (.155, yl + .34), (.140, yl + .46)], 14, **N0)
    g.lathe('Eisen', x, [(.15, yl + .44), (.175, yl + .46), (.17, yl + .50), (.13, yl + .56), (.075, yl + .60), (.06, yl + .64), (.07, yl + .66), (.02, yl + .69), (.045, yl + .73), (.04, yl + .77), (0, yl + .79)], 14, **N0)


def fluegelmauer(g, w, s0, s1, links, paar):
    """Mauerstück an der Hausecke: gerahmtes Feld, Gesims, geschweifter Aufsatz mit Volute und sitzenden Putten; links = Haus liegt links"""
    L = s1 - s0
    t = .30
    for f, a, b, dd in ((w, s0, s1, t), (Wand([w.xz(s1, -t), w.xz(s0, -t)]), 0, L, 0)):
        g.rect(f, a, b, FUSS, 1.14, dd, ST, **SW)
        g.box(f, a, b, FUSS, -.98, dd, dd + .08, ST, faces='ftlr', **SW)
        e = .16
        g.sweep(ST, [(a + e, -.78), (a + e, .92), (b - e, .92), (b - e, -.78)], [(.05, dd), (.05, dd + .035), (0, dd + .05), (-.05, dd + .02), (-.06, dd)], w=f, plane='v', closed=True, **SM)
    for x, q in ((s0, 0), (s1, 1)):
        P = [w.xz(x, -t), w.xz(x, t)]
        g.rect(Wand(P if q == 0 else P[::-1]), 0, 2 * t, FUSS, 1.14, 0, ST, **SW)
    R = [w.xz(s0 + .02, t), w.xz(s1, t), w.xz(s1, -t), w.xz(s0 + .02, -t)]
    g.sweep(ST, R, [(0, 1.12), (.03, 1.15), (.05, 1.22), (.12, 1.28), (.13, 1.38), (.10, 1.42), (-.08, 1.45)], closed=True, **SW)
    g.poly(ST, [(x, 1.45, z) for x, z in gehrung(R, -.08)], n=(0, 1, 0), **SW)
    q = 1 if links else -1
    h = s0 if links else s1                                        # Hausseite
    K = [(h + q * .02, 2.30), (h + q * .10, 2.38), (h + q * .22, 2.36), (h + q * .28, 2.24), (h + q * .22, 2.12), (h + q * .16, 2.00), (h + q * .22, 1.86), (h + q * .42, 1.74), (h + q * .72, 1.66), (h + q * 1.02, 1.63)]
    K = [tuple(p) for p in lh_kurve(K, 3)]
    unten = [(h + q * 1.02, 1.44), (h + q * .02, 1.44)]
    for d_, nn in ((t - .05, 1), (-t + .05, -1)):
        g.poly(ST, [_r(w, a, b, d_) for a, b in K + unten], n=(w.n[0][0] * nn, 0, w.n[0][1] * nn), **SW)
    P = [w.xz(h + q * .02, -t + .05), w.xz(h + q * .02, t - .05)]     # Stirn des Aufsatzes zum Haus hin
    g.rect(Wand(P if q > 0 else P[::-1]), 0, 2 * t - .10, 1.42, 2.31, 0, ST, **SW)
    Q = K if q > 0 else K[::-1]
    g.sweep(ST, Q, [(0, -t + .03), (.05, -t + .02), (.05, t - .02), (0, t - .03)], w=w, plane='v', caps=True, **SW)
    x = h + q * 1.16
    g.scheibe(w, x, 1.66, [(.21, -t + .02), (.21, t - .02), (.15, t + .01), (.10, t - .03), (.06, t + .02), (0, t + .03)], 16, ST, **SW)
    figur(g, 'ta_sitz' if links else 'ta_sitz_r', w, x - q * .02, 1.80, -.02, .92, 'Patina')
    if paar:
        figur(g, 'ta_sitz_r' if links else 'ta_sitz', w, h + q * .66, 1.66, -.04, .66, 'Patina')


def einfriedung(g, a0, a1, mitte, licht, offen, west):
    """ganze Hofeinfriedung von der Straße gesehen: Flügelmauer, Gitter, Pfeiler, Tor, Pfeiler, Gitter, Flügelmauer"""
    w = W_((a0, ZB), (a1, ZB))
    m = mitte - a0
    p = 1.06
    f = 1.86
    pl, pr = m - licht / 2 - p / 2, m + licht / 2 + p / 2
    fluegelmauer(g, w, 0.0, f, True, west)
    fluegelmauer(g, w, w.L - f, w.L, False, west)
    for s0, s1 in ((f, pl - p / 2), (pr + p / 2, w.L - f)):
        R = [w.xz(s0 - .02, .20), w.xz(s1 + .02, .20), w.xz(s1 + .02, -.20), w.xz(s0 - .02, -.20)]
        g.sweep(ST, R, [(.06, FUSS), (.06, -1.22), (.02, -1.18), (0, -1.16), (0, -1.06), (.04, -1.03), (.05, -.96), (.03, MAU), (-.10, MAU + .01)], closed=True, **SW)
        g.poly(ST, [(x, MAU + .01, z) for x, z in gehrung(R, -.10)], n=(0, 1, 0), **SW)
        gitterfeld(g, w, s0 + .04, s1 - .04, MAU + .01, 0, 2.12)
    for s, n in ((pl, 'ta_paar'), (pr, 'ta_paar_r')):
        pfeiler(g, w, s)
        puttenlaterne(g, w, s, n)
    y = -1.46
    if offen:                                                      # Flügel stehen nach innen geöffnet
        for q, s in ((-1, pl + p / 2 + .06), (1, pr - p / 2 - .06)):
            x0, x1 = w.xz(s, -.34), w.xz(s, -.34 - licht / 2)
            v = Wand([x0, x1])
            torfluegel(g, v, 0, licht / 2, y + .02, 0, .75)
            gitterfeld(g, v, .0, licht / 2, y + .64, 0, 1.90, False, .5, .22)
    else:
        tor(g, w, pl + p / 2, pr - p / 2, y + .02, 0, 2.62)
        g.box(w, pl + p / 2, pr - p / 2, FUSS, y, -.45, .30, 'Platten', faces='ftb', **KT)
    return w, pl, pr


# ---------------------------------------------------------------- Ausstattung
def pflaster(g, ring, y, band=None):
    g.poly('Platten', [h_(a, b, y) for a, b in ring], n=(0, 1, 0), **KT)
    if band:
        for r in band:
            g.poly('Pflaster', [h_(a, b, y + .008) for a, b in r], n=(0, 1, 0), **KT)


def kegelbaum(g, x, z, y, rng, h=1.75, r=.46):
    """Eibenkegel im Holzkasten"""
    e = .36
    Q = [(x - e, z - e), (x + e, z - e), (x + e, z + e), (x - e, z + e)]
    Q = Q if flaeche2(Q) < 0 else Q[::-1]
    g.sweep('TuerHolz', Q, [(0, y + .05), (0, y + .62), (.03, y + .63), (.03, y + .69), (-.05, y + .69), (-.06, y + .60)], closed=True, **N0)
    for a, b in Q:
        g.lathe('Eisen', (a, b), [(.035, y), (.035, y + .72), (.05, y + .74), (.03, y + .80), (0, y + .81)], 6, **N0)
    g.poly('Erde', [(a, y + .62, b) for a, b in gehrung(Q, -.05)], n=(0, 1, 0), **N0)
    k = y + .64
    g.lathe('Laub', (x, z), [(0, k), (r * .8, k + .02), (r * .92, k + .16), (r * .60, k + h * .5), (r * .22, k + h * .86), (0, k + h)], 14, **N0)
    vor, g.grp = g.grp, 'nah'
    n = 520
    t = 1 - np.sqrt(rng.uniform(0, 1, n))
    a = rng.uniform(0, 2 * math.pi, n)
    q = r * (1 - t) * rng.uniform(.94, 1.06, n) + .01
    blaetter(g, np.stack([x + q * np.cos(a), k + .06 + t * (h - .06), z + q * np.sin(a)], 1), np.stack([np.cos(a), np.full(n, .28), np.sin(a)], 1), rng, .10, .030)
    g.grp = vor


def blaetter(g, c, v, rng, lang, breit, mat='Laub'):
    n = len(c)
    v = v / np.linalg.norm(v, axis=1)[:, None]
    t = v * .6 + rng.normal(0, .6, (n, 3))
    t /= np.linalg.norm(t, axis=1)[:, None]
    q = np.cross(t, v)
    q /= np.maximum(1e-6, np.linalg.norm(q, axis=1))[:, None]
    L = lang * rng.uniform(.8, 1.3, n)[:, None]
    V = np.stack([c - t * L * .5, c + q * breit, c + t * L * .5, c - q * breit], 1).reshape(-1, 3)
    g.add(mat, V, np.repeat(v, 4, 0), np.zeros((4 * n, 2)), [f for i in range(0, 4 * n, 4) for f in ((i, i + 1, i + 2), (i, i + 2, i + 3))], **N0)


def strauch(g, x, z, y, rng, r=.55, h=.95, topf=True, bluete=None):
    """runder Rhododendron, im Terrakottakübel oder in der Rabatte"""
    k = y
    if topf:
        g.lathe('Ton', (x, z), [(.17, y), (.24, y + .34), (.27, y + .35), (.27, y + .41), (.22, y + .41), (.20, y + .36)], 14, **N0)
        g.lathe('Erde', (x, z), [(.21, y + .375), (0, y + .38)], 10, **N0)
        k = y + .34
    g.lathe('Laub', (x, z), [(r * .3, k), (r * .84, k + h * .30), (r * .86, k + h * .55), (r * .55, k + h * .84), (0, k + h * .92)], 12, **N0)
    vor, g.grp = g.grp, 'nah'
    v = rng.normal(size=(300, 3))
    v[:, 1] = np.abs(v[:, 1]) - .25
    v /= np.linalg.norm(v, axis=1)[:, None]
    c = np.array([x, k + h * .45, z]) + v * np.array([r, h * .5, r]) * rng.uniform(.88, 1.08, 300)[:, None]
    blaetter(g, c, v, rng, .15, .032)
    if bluete:
        blaetter(g, c[:46] + v[:46] * .03, v[:46], rng, .11, .05, bluete)
    g.grp = vor


def grotte(g, w, s, q):
    """Grottenbrunnen an der Hofseite der Flügelmauer mit geschweiftem Beckenrand"""
    figur(g, 'ta_grotte' if q > 0 else 'ta_grotte_r', w, s, -1.55, .02, 1.0, 'Stone')
    P = [(s - q * 1.15, .10), (s - q * 1.12, .62), (s - q * .75, .98), (s - q * .25, 1.02), (s + q * .10, .94), (s + q * .45, 1.06), (s + q * .85, 1.30), (s + q * 1.35, 1.25), (s + q * 1.95, .92), (s + q * 2.55, .45), (s + q * 2.75, .08)]
    P = [tuple(p) for p in lh_kurve(P, 3)]
    P = P if q > 0 else P[::-1]
    F = [w.xz(a, b) for a, b in P]
    g.poly('Wasser', [(x, HW + .13, z) for x, z in F], n=(0, 1, 0), **N0)
    for prof in ([(-.12, HW - .2), (.12, HW - .2), (.12, HW + .06), (.15, HW + .10), (.15, HW + .17), (.12, HW + .22), (.05, HW + .25), (-.08, HW + .25), (-.13, HW + .20), (-.13, HW + .08)],):
        g.sweep(ST, F[::-1] if flaeche2(F + [F[0]]) > 0 else F, prof, caps=True, **SM)


def haeuschen(g, a, b, y):
    """blau-weißes Wachhäuschen des Portiers vor dem Zaun"""
    e = .56
    P = [h_(a + i * e, b + j * e, 0) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    P = [(p[0], p[2]) for p in P]
    g.poly('Zink', [(x, y + .05, z) for x, z in P], n=(0, 1, 0), **N0)
    for x, z in P:
        g.lathe('SchriftBlau', (x, z), [(.055, y), (.055, y + 2.06)], 4, a0=45, a1=405, **N0)
    for i in (0, 1, 3):
        f = Wand([P[i], P[(i + 1) % 4]])
        if f.n[0] @ (np.array(f.p[0]) + np.array(f.p[1]) - np.mean(P, 0) * 2) < 0:
            f = Wand([P[(i + 1) % 4], P[i]])
        g.rect(f, .05, f.L - .05, y + .04, y + .95, -.02, CR, **KP)
        g.rect(f, .05, f.L - .05, y + 1.0, y + 1.95, -.03, 'GlasHaus', **N0)
        for h in (.95, 1.95):
            g.box(f, 0, f.L, y + h, y + h + .06, -.05, .02, 'SchriftBlau', faces='flrtb', **N0)
    R = P if flaeche2(P) < 0 else P[::-1]
    g.sweep('Zink', R, [(.0, y + 2.02), (.13, y + 2.03), (.14, y + 2.10)], closed=True, **N0)
    s = gehrung(R, .14)
    k = np.mean(s, 0)
    for i in range(4):
        g.dach('Zink', [(s[i][0], y + 2.10, s[i][1]), (s[(i + 1) % 4][0], y + 2.10, s[(i + 1) % 4][1]), (k[0], y + 2.50, k[1])], **N0)
    g.lathe('Zink', tuple(k), [(.03, y + 2.46), (.04, y + 2.52), (0, y + 2.56)], 8, **N0)


def mast(g, a, b, y, farben, rng):
    """Fahnenmast, Tuch hängt in Falten am Mast herab; farben = Werkstoffe der senkrechten Bahnen"""
    x, _, z = h_(a, b, 0)
    g.lathe('Edelstahl', (x, z), [(.075, y - .2), (.07, y + .4), (.045, y + 8.3)], 10, **N0)
    g.lathe('Gold', (x, z), [(.02, y + 8.28), (.08, y + 8.36), (.06, y + 8.44), (0, y + 8.50)], 10, **N0)
    V = 15
    t = np.array([-.9623788, -.27171134])
    n = np.array([.27171134, -.9623788])
    U = 6 * len(farben) + 1
    P = np.zeros((V, U, 3))
    for i, v in enumerate(np.linspace(0, 1, V)):
        for j, u in enumerate(np.linspace(0, 1, U)):
            l = .06 + u * (.16 + .46 * v ** .7)                    # oben am Mast gerafft, unten ausgestellt
            f = .085 * math.sin(u * 15 + v * 2.2) * (.35 + .65 * v)
            P[i, j] = (x + t[0] * l + n[0] * f, y + 8.15 - 3.55 * v - .55 * u * (1 - v * .5), z + t[1] * l + n[1] * f)
    k = 6
    for i, m in enumerate(farben):
        q = P[:, i * k:(i + 1) * k + 1]
        du, dv = np.gradient(q, axis=1), np.gradient(q, axis=0)
        N = np.cross(dv, du)
        N /= np.maximum(1e-6, np.linalg.norm(N, axis=2))[:, :, None]
        uv = np.stack(np.meshgrid(np.arange(k + 1) * .1, np.arange(V) * .25), -1)
        g.grid(m, q, N, uv, **N0)
        g.grid(m, q[:, ::-1], -N[:, ::-1], uv, **N0)


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(-1.3, 0), (18.0, -.45), (23.8, -.95), (28.6, -1.2)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    rng = np.random.default_rng(1705)
    # Westhof: offenes Tor mit rotem Läufer
    w, pl, pr = einfriedung(g, 24.585, 42.56, 33.60, 2.84, True, True)
    pflaster(g, [(24.6, .15), (42.55, .10), (42.52, -13.3), (40.4, -14.0), (38.7, -16.2), (38.0, -18.0), (29.1, -18.0), (28.4, -16.2), (26.7, -14.0), (24.6, -13.3)], HW,
             [[(31.0, -18.0), (30.6, -1.2), (30.9, -1.2), (31.3, -18.0)], [(36.1, -18.0), (36.5, -1.2), (36.2, -1.2), (35.8, -18.0)]])
    g.poly('BannerRot', [h_(a, b, HW + .02) for a, b in ((32.8, 1.6), (34.4, 1.6), (34.4, -17.7), (32.8, -17.7))], n=(0, 1, 0), **N0)
    hof = Wand([E_(42.56, ZB - .30), E_(24.585, ZB - .30)])         # Hofseite der Einfriedung, von innen gesehen
    grotte(g, hof, 1.12, 1)
    grotte(g, hof, hof.L - 1.12, -1)
    for a, b in ((31.3, -17.0), (35.9, -17.0), (32.0, -3.4), (35.3, -3.4)):
        x, _, z = h_(a, b, 0)
        kegelbaum(g, x, z, HW, rng)
    haeuschen(g, 30.35, .72, -1.47)
    for a, b, f in ((33.4, 10.2, ('FlaggeSchwarz', 'FlaggeGelb')), (36.0, 10.8, ('FlaggeWeiss', 'FlaggeGruen')), (38.6, 11.3, ('FlaggeWeiss',))):
        mast(g, a, b, -1.46, f, rng)
    # Osthof: geschlossenes Tor, Holztische, zusammengelegte Schirme, Kübel
    einfriedung(g, -43.43, -24.585, -34.0, 2.50, False, False)
    pflaster(g, [(-43.42, .10), (-24.6, .25), (-24.6, -12.8), (-26.7, -13.5), (-28.5, -15.4), (-29.3, -17.0), (-38.4, -17.0), (-39.3, -15.4), (-41.1, -13.5), (-43.3, -12.9)], HE,
             [[(-43.2, -12.2), (-24.7, -12.2), (-24.7, -11.7), (-43.2, -11.7)]])
    tb = {'Holz': [(-37.5, -8.2), (-37.6, -5.4), (-31.0, -8.0), (-30.8, -5.2), (-40.6, -7.0)]}
    for i, (a, b) in enumerate(tb['Holz']):
        x, _, z = h_(a, b, 0)
        holztisch(g, a, b, HE, 1.7 if i % 2 else 1.1)
        if i in (0, 3, 4):
            schirm(g, *(lambda p: (p[0], p[2]))(h_(a + 1.15, b + .2, 0)), HE, 1.75, True)
    for a, b, bl in ((-35.9, -2.4, None), (-32.1, -2.4, None), (-40.9, -1.6, 'BluetenRosa'), (-39.6, -1.5, None), (-38.2, -1.6, 'BluetenRosa'), (-29.8, -1.5, None), (-28.4, -1.6, 'BluetenRosa'), (-27.2, -1.5, None), (-36.3, -15.2, None), (-31.6, -15.2, None)):
        x, _, z = h_(a, b, 0)
        strauch(g, x, z, HE, rng, .52 + rng.uniform(0, .14), .95 + rng.uniform(0, .25), True, bl)
    # Innenhof: Plattenbelag mit Pflasterkreuz, Kübel vor dem Risalit
    pflaster(g, [(16.05, -18.05), (-16.85, -18.05), (-18.4, -33.6), (-18.6, -40.0), (-15.9, -42.8), (12.9, -43.0), (16.05, -40.3), (17.05, -34.5)], HI,
             [[(-1.0, -18.1), (-1.0, -42.4), (-2.0, -42.4), (-2.0, -18.1)], [(16.4, -30.0), (-17.9, -30.0), (-18.0, -31.0), (16.5, -31.0)]])
    for a in (-9.0, -7.9, 4.9, 6.0):
        x, _, z = h_(a, -41.6, 0)
        kegelbaum(g, x, z, HI, rng)
    for a, b in ((-12.5, -23.5), (-12.5, -37.0), (9.5, -37.0), (10.5, -22.0), (-7.0, -37.5), (4.5, -37.5)):
        x, _, z = h_(a, b, 0)
        tisch(g, x, z, HI, rng)
        schirm(g, x + 1.0, z + .3, HI, 1.7, False, 'SchirmHell')
    for q in (-1, 1):                                              # Doppelhermen beiderseits der Durchfahrt
        v = W_((16.1, -18.0), (-16.9, -18.0))
        figur(g, 'ta_herme', v, 16.5 + q * 2.05, -1.50, .30, 1.9, 'Patina')
    # Café an der Sophienstraße
    for a, b in ((60.4, -36.5), (60.6, -41.5), (60.5, -46.5), (60.6, -51.5)):
        x, _, z = h_(a, b, 0)
        y = -1.10
        schirm(g, x, z, y, 2.0, False, 'SchirmHell')
        for i, j in ((-1.0, -1.1), (1.0, 1.1), (.9, -1.2)):
            p = h_(a + i, b + j, 0)
            tisch(g, p[0], p[2], y, rng)
    ring = lambda *P: [E_(*p) for p in P]
    m = 33.60
    for a, b in ((24.585, m - 1.42), (m + 1.42, 42.56), (-43.43, -24.585)):
        g.kol(ring((b, ZB + .3), (a, ZB + .3), (a, ZB - .3), (b, ZB - .3))[::-1], -2.0, 1.4)
    return g


def holztisch(g, a, b, y, l):
    """Hartholztisch mit Stühlen aus Holz und dunklem Geflecht"""
    q = lambda i, j: (lambda p: (p[0], p[2]))(h_(a + i, b + j, 0))
    e, f = l / 2, .38
    R = [q(-e, f), q(e, f), q(e, -f), q(-e, -f)]
    R = R if flaeche2(R) < 0 else R[::-1]
    g.sweep('TuerHolz', R, [(-.02, y + .69), (0, y + .69), (0, y + .73), (-.05, y + .735)], closed=True, **N0)
    g.poly('TuerHolz', [(x, y + .735, z) for x, z in gehrung(R, -.05)], n=(0, 1, 0), **N0)
    for i in (-e + .08, e - .08):
        for j in (-f + .07, f - .07):
            g.lathe('TuerHolz', q(i, j), [(.032, y), (.032, y + .69)], 4, a0=45, a1=405, **N0)
    n = max(1, round(l / .75))
    for k in range(n):
        for s in (-1, 1):
            c, d = -e + l * (k + .5) / n, s * (f + .28)
            S = [q(c - .23, d - .22), q(c + .23, d - .22), q(c + .23, d + .22), q(c - .23, d + .22)]
            S = S if flaeche2(S) < 0 else S[::-1]
            g.sweep('Kuebel', S, [(0, y + .36), (0, y + .45), (-.03, y + .46)], closed=True, **N0)
            g.poly('Kuebel', [(x, y + .46, z) for x, z in gehrung(S, -.03)], n=(0, 1, 0), **N0)
            for i in (-.2, .2):
                for j in (-.19, .19):
                    hoch = .88 if j * s > 0 else .40
                    g.tube('Kuebel', [(*q(c + i, d + j)[:1], y, q(c + i, d + j)[1]), (q(c + i, d + j)[0], y + hoch, q(c + i, d + j)[1])], .014, 4, **N0)
            u = Wand([q(c - .2, d + .19 * s), q(c + .2, d + .19 * s)])
            for v in (u, Wand([u.p[1], u.p[0]])):
                g.rect(v, 0, v.L, y + .56, y + .88, .004, 'Kuebel', **N0)


@gehoben(HOEHEN)
def strahler():
    """die sechs Laternen auf den Pfeilern leuchten warm in Höfe und Straße"""
    out = []
    for a in (31.65, 35.55, -35.78, -32.22):
        x, z = E_(a, ZB)
        out.append(((x, 2.8, z), 55.0))
    return out
