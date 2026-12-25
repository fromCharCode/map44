"""Marienstraße 11 bis 15 und Wallstraße 10 bis 14: zwei Häuserzeilen aus grauem Putz mit goldenen Balkontürmen aus Lochblech, dazwischen ein Gartenhof.

Rechnet in Hauskoordinaten: u von der Westfront nach Osten (0 bis 44,97), s von der Nordfront nach Süden (0 bis 82,18), y = Spielhöhe.
Gemessen: Grundriss aus dem Kataster; Westfront aus einem entzerrten Frontalfoto (Fehler wenige Zentimeter); Südfront aus einem Schrägfoto, an Stufen der
Laserdaten und Fensterhöhen angepasst; Westteil der Südfront und die Nordgiebel aus zwei weiteren Fotos; Dachkanten, Hofterrassen, Balkone im Hof, Türme der
Ostseite und Bäume aus Laserdaten und Luftbild; Erdgeschoss der Ostseite bis zum ersten Hauseingang aus einem Foto entlang der Wand.
Angenommen: Fensterachsen der Ostseite und Erdgeschoss dort nördlich des ersten Eingangs, Nordseite des Zwischenbaus, Fenster und Trennwände im Hof, Innenräume.
"""
import pflanzen
from amlib import *
import awlib

O_ = np.array((190.21, 129.85))
EU = np.array((234.18 - 190.21, 120.36 - 129.85))
ES = np.array((207.58 - 190.21, 210.17 - 129.85))
EU, ES = EU / np.hypot(*EU), ES / np.hypot(*ES)
BR, LA = 44.97, 82.18

STOCK, FO, FH, FB = 2.874, 22.12, 2.30, 19.70                                        # Geschosshöhe, Fenstersturz, Fensterhöhe und Fußboden der obersten Reihe
TB = 22.20                                                                           # Oberkante der obersten Balkonöffnung
VOR = 1.43                                                                           # Ausladung der Türme
DACH, KANTE = 22.92, 23.12
SO = -.95                                                                            # Unterkante der Wände im Boden
HOF = 5.33
EG = 4.05                                                                            # Goldsockel der Läden
ST2 = dict(age=.30, ash=0)


def p(u, s):
    x = O_ + u * EU + s * ES
    return (float(x[0]), float(x[1]))


def W(a, b):
    return Wand([p(*a), p(*b)])


def p3(u, s, y):
    x, z = p(u, s)
    return (x, float(y), z)


WW, WS, WO, WN = W((0, 0), (0, LA)), W((0, LA), (BR, LA)), W((BR, LA), (BR, 0)), W((BR, 0), (0, 0))


def sturz(k):
    return FO - STOCK * k


def etage(k):
    return FB - STOCK * k


def platz(g, mat, P, y, oben=True, **k):
    """waagerechte Fläche in Hauskoordinaten"""
    g.poly(mat, [p3(u, s, y) for u, s in P], n=(0, 1 if oben else -1, 0), **{**ST2, **k})


def felder_(g, w, s0, s1, y0, y1, ops, d=0.0, mat='QPutz'):
    felder(g, w, s0, s1, y0, y1, [] if lmlib.FLACH else ops, d, mat, **ST2)


def uv(g, mat, f, du=0.0, ku=1.0, dv=0.0):
    """f() zeichnet Bleche, danach liegen Stöße und Nietreihen auf dem Maß der Tafel"""
    vor = {k: len(v) for k, v in g.ch.items()}
    f()
    for k, L in g.ch.items():
        if k[1] == mat:
            for t in L[vor.get(k, 0):]:
                t[2][:, 0] = (t[2][:, 0] - du) * ku
                t[2][:, 1] -= dv


# ---------------------------------------------------------------- Fenster
def rahmen(g, w, a, b, u, o, d, r=.055, vor=.055, mat='QRahmen'):
    kasten(g, w, a, a + r, u, o, d, d + vor, mat, 'flr')
    kasten(g, w, b - r, b, u, o, d, d + vor, mat, 'flr')
    kasten(g, w, a + r, b - r, u, u + r, d, d + vor, mat, 'ft')
    kasten(g, w, a + r, b - r, o - r, o, d, d + vor, mat, 'fb')


def fluegel(g, w, a, b, u, o, d, n=None, mat='QRahmen'):
    """Blendrahmen mit einem oder zwei Flügeln"""
    n = n or (2 if b - a > 1.1 else 1)
    rahmen(g, w, a, b, u, o, d, .045, .045, mat)
    X = np.linspace(a + .04, b - .04, n + 1)
    for x0, x1 in zip(X, X[1:]):
        rahmen(g, w, x0 + .004, x1 - .004, u + .04, o - .04, d, .058, .075, mat)


def fenster(g, w, a, b, u, o, zu=False, bruest=True, putz='QPutz', d=0.0, raum=3, mat='QRahmen'):
    """Fenstertür mit Glasbrüstung; zu = heruntergelassener gelbgrüner Textilbehang"""
    if lmlib.FLACH:
        if zu:
            g.rect(w, a, b, u, o, d + .03, 'QTextil', **N0)
        else:
            g.scheibe_raum(w, a, b, u, o, d + .03, raum)
        return
    t = d - .21
    leibung(g, w, a, b, u, o, t, d, putz, 'lrt', **ST2)
    kasten(g, w, a - .035, b + .035, u - .035, u, t, d + .05, 'QBlech', 'flrtb' if not lmlib.GROB else 'ft')
    if zu:
        g.rect(w, a + .015, b - .015, u + .02, o - .10, d - .085, 'QTextil', **N0)
        if not lmlib.GROB:
            kasten(g, w, a, b, o - .11, o, d - .16, d - .06, 'QRahmen', 'fb')
            kasten(g, w, a + .01, b - .01, u + .01, u + .04, d - .10, d - .07, 'QRahmen', 'ftb')
            for x in (a, b - .018):
                kasten(g, w, x, x + .018, u, o - .11, d - .10, d - .068, 'QRahmen', 'flr')
        return
    g.scheibe_raum(w, a, b, u, o, t, raum)
    if lmlib.GROB:
        m = (a + b) / 2
        if b - a > 1.1:
            g.rect(w, m - .06, m + .06, u, o, t + .03, mat, **N0)
        return
    fluegel(g, w, a, b, u, o, t, mat=mat)
    kasten(g, w, a, b, o - .07, o, d - .15, d - .06, 'QRahmen', 'fb')                 # Kasten des Behangs
    if bruest:
        for x in (a + .004, b - .026):
            kasten(g, w, x, x + .022, u, u + 1.04, d - .055, d - .015, 'QRahmen', 'flrt')
        g.rect(w, a + .026, b - .026, u + .05, u + 1.03, d - .034, 'QBruestung', **N0)
        kasten(g, w, a + .026, b - .026, u + 1.02, u + 1.04, d - .044, d - .024, 'QRahmen', 'ftb')


def reihe(g, w, L, putz='QPutz', **k):
    """L: [(a, b, Reihen, Reihen mit Behang)], zeichnet die Fenster und liefert ihre Öffnungen"""
    ops = []
    for a, b, R, Z in L:
        for r in R:
            o = sturz(r)
            ops.append((a, b, o - FH, o))
            fenster(g, w, a, b, o - FH, o, r in Z, putz=putz, **k)
    return ops


# ---------------------------------------------------------------- Balkontürme
def hell(k):
    """Unter- und Oberkante der Balkonöffnung; die drei oberen Geschosse haben eine höhere Brüstung"""
    o = TB - STOCK * k
    return o - (1.24 if k <= 2 else 1.38), o


def zug(s0, s1, rl=0.0, rr=0.0, e=0.0):
    """Umriss eines Turms in (s, d): von der Wand links um die Vorderseite zur Wand rechts, e = Einzug"""
    a, b, v = s0 + e, s1 - e, VOR - e
    P = [(a, 0.0)]
    for r, c, w0 in ((rl, a, 180), (rr, b, 90)):
        q = r - e
        if q > .02:
            n = 3 if lmlib.FLACH else 5 if lmlib.GROB else 9
            cx = c + q if w0 == 180 else c - q
            P += [(cx + q * math.cos(math.radians(w0 - 90 * i / n)), v - q + q * math.sin(math.radians(w0 - 90 * i / n))) for i in range(n + 1)]
        else:
            P.append((c, v))
    return P + [(b, 0.0)]


def blechkante(g, w, Z, y, vor=.028, hoch=.045):
    """aufgesetzter Winkel entlang des Umrisses"""
    if not lmlib.GROB:
        g.sweep('QGoldKante', Z, [(0, y), (vor, y), (vor, y + hoch), (0, y + hoch)], w=w, smooth=False, **N0)


def fuge(g, w, s0, s1, y, d):
    if not lmlib.GROB and s1 - s0 > .02:
        g.rect(w, s0, s1, y - .003, y + .003, d + .0015, 'QFuge', **N0)


def turm(g, w, s0, s1, a, b, ko, ku, unten, r=(0.0, 0.0), oben=None, saat=0, tueren=None, wo=None):
    """Turm von Reihe ko (oben) bis ku; ko > 0: Die Reihe ko ist eine offene Terrasse hinter der Blechbrüstung. Liefert die Türöffnungen der Hauswand.
    tueren: Lagen (von, bis) der Balkontüren; wo: Reihen mit Türen"""
    rl, rr = r
    offen = ko > 0
    oben = oben or (22.62 if not offen else etage(ko) + (1.24 if ko < 3 else 1.17))
    R = range(ko + 1 if offen else 0, ku + 1)
    Z = zug(s0, s1, rl, rr)
    L = s1 - rr - s0 - rl
    n = max(1, round(L / .98))
    ku_, dv = n * .98 / L, unten
    ops = [(a, b, *hell(k)) for k in R]
    vs, ve = s0 + rl, s1 - rr
    uv(g, 'QGold', lambda: felder(g, w, vs, ve, unten, oben, [] if lmlib.FLACH else ops, VOR, 'QGold', **N0), vs, ku_, dv)
    if lmlib.FLACH:
        for o in ops:
            g.rect(w, o[0], o[1], o[2], o[3], VOR + .03, 'QLoch', **N0)
    lw, rw = Wand([w.xz(s0, 0), w.xz(s0, VOR - rl)]), Wand([w.xz(s1, VOR - rr), w.xz(s1, 0)])
    for v, m in ((lw, rl), (rw, rr)):
        uv(g, 'QGold', lambda: g.rect(v, 0, v.L, unten, oben, 0, 'QGold', **N0), v.L / 2 - .98, 1.0, dv)
        if m:
            B = [q for q in Z[1:-1] if (q[0] <= vs + 1e-6 if v is lw else q[0] >= ve - 1e-6)]
            c = Wand([w.xz(*q) for q in B], glatt=True, ds=.25)
            uv(g, 'QGold', lambda: g.rect(c, 0, c.L, unten, oben, 0, 'QGold', **N0), 0, 2 * .98 / c.L, dv)
    # Untersicht und Deckel
    I = zug(s0, s1, rl, rr)
    f = lambda P, y: [(*w.xz(*q)[:1], float(y), w.xz(*q)[1]) for q in P]
    g.poly('QGold', f(I, unten), n=(0, -1, 0), **N0)
    if offen:
        g.poly('QBeton', f(I, etage(ko)), n=(0, 1, 0), **ST2)
        if not lmlib.GROB:
            g.sweep('QGoldKante', I, [(.012, oben - .05), (.012, oben + .012), (-.055, oben + .012), (-.055, oben - .05)], w=w, smooth=False, **N0)
    else:
        g.poly('QBlech', f(I, oben), n=(0, 1, 0), **ST2)
        if not lmlib.GROB:
            g.sweep('QGoldKante', I, [(0, oben - .06), (.03, oben - .06), (.03, oben + .02), (-.05, oben + .02)], w=w, smooth=False, **N0)
    if lmlib.FLACH:
        return []
    # Geschossdecken, Leibungen, Stöße
    E = zug(s0, s1, rl, rr, .07)
    tueren = tueren or [((s0 + s1) / 2 - .80, (s0 + s1) / 2 + .80)]
    aus = []
    for k in R:
        u, o = hell(k)
        y = etage(k)
        g.poly('QBeton', f(E, y), n=(0, 1, 0), **ST2)
        g.poly('QPutz', f(E, y + STOCK - .22), n=(0, -1, 0), **ST2)
        for x0, x1 in tueren:
            aus.append((x0, x1, y + .02, y + 2.15))
            fenster(g, w, x0, x1, y + .02, y + 2.15, bruest=False)
        if lmlib.GROB:
            continue
        leibung(g, w, a, b, u, o, VOR - .075, VOR, 'QGoldKante', 'lrtb', **N0)
        blechkante(g, w, Z, o)
        for q in (u,) + ((unten + .85,) if k == ku else ()):
            fuge(g, w, vs, a if q == u else ve, q, VOR)
            if q == u:
                fuge(g, w, b, ve, q, VOR)
            for v in (lw, rw):
                fuge(g, v, 0, v.L, q, 0)
        m = (s0 + s1) / 2
        an = 'QLeuchte' if random.Random(saat * 17 + k * 5).random() < .22 else 'QLampe'        # abends brennt nur auf wenigen Balkonen Licht
        if b - a > 4:
            g.scheibe(w, m - .28, y + 2.17, [(.165, 0), (.165, .05), (.13, .085), (0, .10)], 14, an, **N0)
            g.tube('QStahl', [f3(w, m + .10, .06, y), f3(w, m + .10, .06, y + STOCK - .22)], .024, 7, **N0)
        else:
            q = tueren[0][1] + .28
            if q + .15 < s1 - .1:
                g.scheibe(w, q, y + 2.0, [(.13, 0), (.13, .05), (.10, .075), (0, .085)], 12, an, **N0)
            g.tube('QStahl', [f3(w, s0 + .14, .08, y), f3(w, s0 + .14, .08, y + STOCK - .22)], .024, 7, **N0)
        # Blumenkasten oder Stuhl hinter der Brüstung
        z = random.Random(saat * 31 + k)
        if z.random() < .45:
            x = z.uniform(a + .3, b - .9)
            gruen(g, w, x, min(b - .1, x + z.uniform(.5, 1.1)), VOR - .22, u - .10, z, .28)
    return aus


f3 = awlib.f3


def gruen(g, w, s0, s1, d, y, z, h=.3, kasten_=True):
    """bepflanzter Kasten"""
    if lmlib.GROB:
        return
    if kasten_:
        kasten(g, w, s0, s1, y - .16, y + .02, d - .09, d + .09, 'QStahl', 'flrt')
    n = max(1, round((s1 - s0) / .34))
    for i in range(n):
        x0, z0 = w.xz(s0 + (s1 - s0) * (i + .5) / n, d)
        pflanzen.setze('strauch_b', x0, y - .03, z0, h * (1.05 + .25 * ((i * 7 + int(s0 * 10)) % 3)), .21)


def blaetter(g, P, z, a=(.05, .10)):
    """kleine Blattflächen um die genannten Punkte"""
    vor, g.grp = g.grp, 'nah'
    for c in P:
        c = np.array(c)
        u = np.array([z.gauss(0, 1) for _ in range(3)])
        u /= np.linalg.norm(u)
        t = np.cross(u, [z.gauss(0, 1) for _ in range(3)])
        t /= np.linalg.norm(t)
        l = z.uniform(*a)
        u, t = u * l, t * l * .6
        g.poly('GLaub', [tuple(c - u), tuple(c - t), tuple(c + u), tuple(c + t)], **N0)
    g.grp = vor


# ---------------------------------------------------------------- Wände und Kanten
def kappe(g, w, s0, s1, y, tief=.32, rueck='QWeissputz', yr=None):
    """helles Abdeckblech auf der Mauerkrone, dahinter die Rückseite der Brüstung bis yr"""
    if lmlib.GROB:
        g.rect(w, s0, s1, y - .05, y + .03, .03, 'QKappe', **N0)
    else:
        kasten(g, w, s0, s1, y - .05, y + .03, -tief, .035, 'QKappe', 'flrtb')
    wangen(g, w, s0, s1, y - .5, y + (.028 if lmlib.GROB else 0), -tief, 0, 'QKappe', 't', **N0)
    if yr is not None and not lmlib.FLACH:
        v = Wand([w.xz(s1, -tief), w.xz(s0, -tief)])
        g.rect(v, 0, v.L, yr, y, 0, rueck, **ST2)


def fallrohr(g, w, s, y0, y1, d=.09, r=.048, mat='QGoldKante'):
    if lmlib.FLACH:
        return
    g.tube(mat, [f3(w, s, d, y0), f3(w, s, d, y1)], r, 10, **N0)
    if lmlib.GROB:
        return
    y = y0 + 1.2
    while y < y1:
        g.lathe('QGoldKante' if mat == 'QGoldKante' else mat, w.xz(s, d), [(r, y - .02), (r + .012, y - .02), (r + .012, y + .02), (r, y + .02)], 10, **N0)
        kasten(g, w, s - .012, s + .012, y - .012, y + .012, 0, d - r + .01, 'QStahl', 'lrtb')
        y += 2.4


def tafeln(g, w, X, y0, y1, d=0.0, quer=2.34, mat='QGoldTafel'):
    """glatte Goldbleche mit offenen Stößen an den Lagen X"""
    if lmlib.GROB:
        g.rect(w, X[0], X[-1], y0, y1, d, mat, **N0)
        return
    Y = [y0] + [q for q in (quer,) if y0 + .2 < q < y1 - .2] + [y1]
    for i, (a, b) in enumerate(zip(X, X[1:])):
        for u, o in zip(Y, Y[1:]):
            g.rect(w, a + (.004 if i else 0), b - (.004 if i < len(X) - 2 else 0), u + (.004 if u > y0 else 0), o - (.004 if o < y1 else 0), d, mat, **N0)
    for x in X[1:-1]:                                                                # breiter als der Stoß, damit man auch schräg nicht hindurchsieht
        g.rect(w, x - .05, x + .05, y0, y1, d - .012, 'QFuge', **N0)
    for y in Y[1:-1]:
        g.rect(w, X[0], X[-1], y - .05, y + .05, d - .012, 'QFuge', **N0)


def tuer(g, w, a, b, u, o, mat='QTuer', putz='QPutz', tief=-.16, teilung=1):
    """glattes Stahlblatt in der Leibung"""
    if lmlib.FLACH:
        g.rect(w, a, b, u, o, .03, mat, **N0)
        return
    leibung(g, w, a, b, u, o, tief, 0, putz, 'lrtb', **ST2)
    g.rect(w, a, b, u, o, tief, mat, **N0)
    if lmlib.GROB:
        return
    rahmen(g, w, a, b, u, o, tief, .05, .02, mat)
    for i in range(1, teilung):
        x = a + (b - a) * i / teilung
        g.rect(w, x - .004, x + .004, u, o, tief + .021, 'QFuge', **N0)
    x = b - .16
    kasten(g, w, x - .02, x + .02, u + .95, u + 1.13, tief, tief + .012, 'QStahl', 'flrtb')
    kasten(g, w, x - .12, x + .01, u + 1.05, u + 1.07, tief + .035, tief + .055, 'QStahl', 'flrtb')


def lueftung(g, w, a, b, u, o, mat='QStahl'):
    """Lamellengitter bündig in der Wand"""
    if lmlib.GROB:
        g.rect(w, a, b, u, o, .01, mat, **N0)
        return
    rahmen(g, w, a, b, u, o, 0, .03, .015, mat)
    g.rect(w, a, b, u, o, .002, 'QFuge', **N0)
    n = int((o - u - .06) / .05)
    for i in range(n):
        y = u + .03 + (o - u - .06) * i / n
        g.sweep(mat, [(a + .03, 0), (b - .03, 0)], [(.012, y + .004), (.004, y + .034)], w=w, smooth=False, **N0)


def laden(g, w, a, b, X, u, o, quer=2.30, tueren=(), saat=0, folie=1.45, innen=True, art='waren', lampen=None):
    """Schaufenster im Goldrahmen; X Pfosten, tueren = Nummern der Felder mit Tür; folie = Höhe des dunklen Streifens über dem Boden"""
    if lmlib.FLACH:
        g.scheibe_raum(w, a, b, max(u, -.6), o, .03, 4)
        return
    t = -.13
    leibung(g, w, a, b, u, o, t, 0, 'QGoldKante', 'lrtb', **N0)
    if lmlib.GROB:
        g.scheibe_raum(w, a, b, u, o, t, 4)
        for x in X[1:-1]:
            g.rect(w, x - .035, x + .035, u, o, t + .03, 'QGoldKante', **N0)
        g.rect(w, a, b, quer - .04, quer + .04, t + .03, 'QGoldKante', **N0)
        return
    r = .035
    for x in X:
        x = min(max(x, a + r), b - r)
        kasten(g, w, x - r, x + r, u, o, t - .05, t + .05, 'QGoldKante', 'flr')
    for y in (u + r, quer, o - r):
        kasten(g, w, a, b, y - r, y + r, t - .05, t + .045, 'QGoldKante', 'ftb')
    ri = himmel(w)
    for i, (x0, x1) in enumerate(zip(X, X[1:])):
        if i in tueren:
            rahmen(g, w, x0 + r, x1 - r, u + 2 * r, quer - r, t, .06, .06, 'QGoldKante')
            kasten(g, w, x1 - .17, x1 - .145, u + .75, u + 1.45, t + .10, t + .125, 'QStahl', 'flrtb')
        for y0, y1 in ((u + r, quer - r), (quer + r, o - r)):
            g.scheibe_klar(w, x0 + r, x1 - r, y0, y1, t, ri)
        if folie:
            g.rect(w, x0 + r, x1 - r, u + r, u + folie, t - .012, 'QFolie', **N0)
            g.rect(w, x0 + r, x1 - r, u + folie, u + folie + .012, t - .012, 'QKappe', **N0)
    if innen:
        awlib.ladenraum(g, w, a - .3, b + .3, art, saat, U=u + .02, vorn=t - .08, tiefe=4.2, oben=o - .12)
    if lampen is not None:
        q = f3(w, (a + b) / 2, t - 1.7, o - .45)
        lampen.append((q, 45.0))


def tor(g, w, a, b, u, o, tief=-1.15, wange=('QPutz', 'QPutz'), lampen=None):
    """Rolltor hinter der Wandflucht"""
    if lmlib.FLACH:
        g.rect(w, a, b, max(u, -.6), o, .03, 'QTor', **N0)
        return
    for f, m in zip('lr', wange):
        leibung(g, w, a, b, u, o, tief, 0, m, f, **ST2)
    leibung(g, w, a, b, u, o, tief, 0, 'QPutz', 't', **ST2)
    platte = [w.xz(a, tief), w.xz(b, tief), w.xz(b, 0), w.xz(a, 0)]
    g.poly('QPlatten', [(x, -.40, z) for x, z in platte], n=(0, 1, 0), **ST2)
    g.rect(w, a, b, -.42, o, tief, 'QTor', **N0)
    if lmlib.GROB:
        return
    for x in (a, b - .09):
        kasten(g, w, x, x + .09, -.42, o, tief, tief + .07, 'QStahl', 'flr')
    kasten(g, w, a, b, -.42, -.34, tief, tief + .05, 'QTuer', 'ft')
    n = int((o + .34) / .095)
    for i in range(n):                                                               # gewölbte Lamellen des Panzers
        y = -.34 + .095 * i
        g.sweep('QTor', [(a + .09, 0), (b - .09, 0)], [(tief + .002, y), (tief + .016, y + .02), (tief + .016, y + .07), (tief + .002, y + .092)], w=w, smooth=True, **N0)
    g.lathe('QLeuchte', w.xz((a + b) / 2, tief / 2), [(0, o - .06), (.11, o - .055), (.12, o - .01)], 14, **N0)
    if lampen is not None:
        lampen.append((f3(w, (a + b) / 2, tief / 2, o - .30), 30.0))


# ---------------------------------------------------------------- Hofseiten
def schiebefenster(g, w, a, b, u, o, zu=False):
    """breites Hoffenster aus zwei Feldern in dunklem Rahmen"""
    if lmlib.FLACH:
        g.scheibe_raum(w, a, b, u, o, .03, 3)
        return
    t = -.18
    leibung(g, w, a, b, u, o, t, 0, 'QWeissputz', 'lrt', **ST2)
    kasten(g, w, a - .03, b + .03, u - .03, u, t, .04, 'QKappe', 'ft')
    g.scheibe_raum(w, a, b, u, o, t, 3)
    if lmlib.GROB:
        return
    m = a + (b - a) * .5
    rahmen(g, w, a, b, u, o, t, .05, .05, 'QRahmenW')
    for x0, x1, v in ((a + .04, m + .04, .05), (m - .04, b - .04, .085)):
        rahmen(g, w, x0, x1, u + .04, o - .04, t, .065, v, 'QRahmenW')
    if zu:
        g.rect(w, a + .02, b - .02, u + .9, o - .02, -.05, 'QTextil', **N0)


def balkonkasten(g, w, s0, s1, y, tief=2.05, saat=0):
    """auskragender Balkon im Hof: graue Platte, Brüstung aus weißem Lochblech an drei Seiten"""
    P = [(s0, 0), (s0, tief), (s1, tief), (s1, 0)]
    f = lambda h: [f3(w, s, d, h) for s, d in P]
    g.poly('QBeton', f(y), n=(0, 1, 0), **ST2)
    g.poly('QBetonD', f(y - .20), n=(0, -1, 0), **ST2)
    u, o = y - .30, y + 1.08
    if lmlib.GROB:
        g.sweep('QWeiss', P, [(0, u), (0, o)], w=w, smooth=False, **N0)
        return
    for v in (Wand([w.xz(s0, 0), w.xz(s0, tief)]), Wand([w.xz(s0, tief), w.xz(s1, tief)]), Wand([w.xz(s1, tief), w.xz(s1, 0)])):
        n = max(1, round(v.L / .98))
        uv(g, 'QWeiss', lambda: g.rect(v, 0, v.L, u, o, 0, 'QWeiss', **N0), 0, n * .98 / v.L, u)
    g.sweep('QKappe', P, [(.012, o - .03), (.012, o + .01), (-.05, o + .01), (-.05, o - .03)], w=w, smooth=False, **N0)
    z = random.Random(saat)
    if z.random() < .6:
        x = z.uniform(s0 + .2, s1 - 1.6)
        gruen(g, w, x, x + z.uniform(.7, 1.4), tief - .14, o - .12, z, .30)
    if z.random() < .7:                                                              # Tisch und Stuhl
        q = w.xz(z.uniform(s0 + .8, s1 - .8), tief * .55)
        g.lathe('QStahl', q, [(.20, y), (.20, y + .02), (.025, y + .04), (.025, y + .70)], 8, **N0)
        g.lathe('QBeton', q, [(.36, y + .70), (.36, y + .73), (0, y + .731)], 14, **N0)


def hofwand(g, P, ks, y0, y1, versatz_=0.0, balkone=(), saat=0, feld=5.9):
    """weiße Hofwand entlang des Zugs P (Hauskoordinaten, von außen links nach rechts); ks Reihen, balkone (s von, s bis, Reihe) in Lagen des Hauses"""
    z = random.Random(saat)
    for i, (a, b) in enumerate(zip(P, P[1:])):
        w = W(a, b)
        if abs(a[0] - b[0]) > .1:                                                    # Stirn eines Versprungs
            g.rect(w, 0, w.L, y0, y1, 0, 'QWeissputz', **ST2)
            continue
        q = (lambda s: s - a[1]) if b[1] > a[1] else (lambda s: a[1] - s)
        B = [(min(q(c), q(d)), max(q(c), q(d)), k) for c, d, k in balkone]
        B = [(max(c, .15), min(d, w.L - .15), k) for c, d, k in B if d > 1.0 and c < w.L - 1.0]
        n = max(1, round(w.L / feld))
        ops = []
        for k in ks:
            y = etage(k)
            for j in range(n):
                m = w.L * (j + .5) / n
                br = 1.45
                x = m - br + z.uniform(-.35, .10)
                ops.append((x, x + 2 * br, y + .04, y + 2.25))
                schiebefenster(g, w, *ops[-1], zu=z.random() < .10)
                if j % 2 == saat % 2 and x + 2 * br + 1.9 < w.L * (j + 1) / n + .8:
                    x = x + 2 * br + .75
                    if x + 1.0 < w.L - .2:
                        ops.append((x, x + .95, y + .85, y + 2.25))
                        schiebefenster(g, w, *ops[-1])
        felder_(g, w, 0, w.L, y0, y1, ops, 0, 'QWeissputz')
        if lmlib.FLACH:
            continue
        for c, d, k in B:
            if d - c > .8:
                balkonkasten(g, w, c, d, etage(k), saat=int(c * 7) + k + saat)
        if not lmlib.GROB:
            for j in range(1, n):
                fallrohr(g, w, w.L * j / n, y0, y1 - .3, .07, .042, 'QKappe')


def terrassenrand(g, P, y, saat=0, tief=.42):
    """Pflanztrog aus weißem Lochblech vor dem Rand einer Terrasse, läuft über die Kante der Wand darunter vor"""
    z = random.Random(saat)
    for a, b in zip(P, P[1:]):
        w = W(a, b)
        stirn = abs(a[0] - b[0]) > .1
        if stirn and w.L < 1:
            continue
        kasten(g, w, 0, w.L, y - .40, y + 1.05, -.03, tief - .03, 'QWeiss', 'flrtb', **{})
        if lmlib.GROB:
            continue
        v = Wand([w.xz(w.L, -.03), w.xz(0, -.03)])
        g.rect(v, 0, v.L, y, y + 1.05, 0, 'QWeissputz', **ST2)
        kasten(g, w, 0, w.L, y + 1.03, y + 1.06, -.05, tief, 'QKappe', 'flrtb')
        x = .8
        while x < w.L - 2:
            l = z.uniform(.8, 2.6)
            if z.random() < .45:
                gruen(g, w, x, min(w.L - .3, x + l), tief / 2, y + 1.05, z, z.uniform(.15, .45), kasten_=False)
            x += l + z.uniform(.4, 2.5)


def trennwaende(g, P, y, tief, feld=5.9, h=1.95):
    """Sichtschutz zwischen den Terrassen zweier Wohnungen"""
    if lmlib.FLACH:
        return
    for a, b in zip(P, P[1:]):
        if abs(a[0] - b[0]) > .1:
            continue
        w = W(a, b)
        n = max(1, round(w.L / feld))
        for j in range(1, n):
            s = w.L * j / n
            if lmlib.GROB:
                v = Wand([w.xz(s, 0), w.xz(s, tief)])
                g.rect(v, 0, v.L, y, y + h, 0, 'QWeissputz', **ST2)
                r = Wand([w.xz(s, tief), w.xz(s, 0)])
                g.rect(r, 0, r.L, y, y + h, 0, 'QWeissputz', **ST2)
                continue
            kasten(g, w, s - .06, s + .06, y, y + h, 0, tief, 'QWeissputz', 'flrt', **ST2)
            kasten(g, w, s - .08, s + .08, y + h, y + h + .03, 0, tief + .02, 'QKappe', 'flrt')


# ---------------------------------------------------------------- Dach
def dachaufbau(g, u, s, h, a=.9, b=.9, art='kasten', y=DACH):
    if lmlib.FLACH:
        return
    q = [(u - a, s + b), (u + a, s + b), (u + a, s - b), (u - a, s - b)]
    for i in range(4):
        v = W(q[i], q[(i + 1) % 4])
        g.rect(v, 0, v.L, y - .02, y + h, 0, 'ZAlu' if art == 'kasten' else 'QWeissputz', **N0)
    platz(g, 'ZAlu', q, y + h, **N0)


def luefter(g, u, s, h=.6, r=.16, y=DACH):
    if not lmlib.GROB:
        g.lathe('ZAlu', p(u, s), [(r, y - .02), (r, y + h), (r * 1.6, y + h + .03), (r * 1.6, y + h + .14), (0, y + h + .2)], 12, **N0)


def kuppel(g, u, s, a=.6, y=DACH):
    if lmlib.GROB:
        return
    q = [(u - a, s + a), (u + a, s + a), (u + a, s - a), (u - a, s - a)]
    for i in range(4):
        v = W(q[i], q[(i + 1) % 4])
        g.rect(v, 0, v.L, y, y + .30, 0, 'ZAlu', **N0)
    g.lathe('YKuppel', p(u, s), [(a * 1.35, y + .30), (a * 1.2, y + .44), (a * .75, y + .56), (0, y + .60)], 12, **N0)


def baum(g, u, s, y, h, r, z):
    """kleiner Hofbaum, nahe der Kamera aus dem Bestand des Spiels"""
    x0, z0 = p(u, s)
    if lmlib.FLACH:
        g.lathe('GLaub', (x0, z0), [(r * .5, y + h * .35), (r, y + h * .62), (r * .55, y + h * .9), (0, y + h)], 7, **N0)
        return
    if lmlib.GROB:
        g.tube('QRinde', [(x0, y, z0), (x0 + .05, y + h * .3, z0 + .03), (x0, y + h * .75, z0)], [.075, .06, .025], 7, **N0)
        g.lathe('GLaub', (x0, z0), [(r * .45, y + h * .35), (r * .95, y + h * .6), (r * .6, y + h * .88), (0, y + h)], 8, **N0)
        return
    pflanzen.setze('obst_a' if h > 3.6 else 'obst_b', x0, y - .05, z0, h, r * 1.15)


def bueschel(g, u, s, y, r, h, n, z):
    if lmlib.GROB:
        g.lathe('GLaub', p(u, s), [(r * .9, y), (r, y + h * .5), (0, y + h)], 7, **N0)
        return
    x0, z0 = p(u, s)
    pflanzen.setze('strauch_b', x0, y - .04, z0, h * 1.25, r)
