"""Marienstraße 5, 7, 9 mit der Zeile an der Wallstraße: der nördliche Nachbar von Marienstraße 11 bis 15, vom selben Entwurf. Blockrand um einen
Gartenhof, grauer Putz mit goldenen Balkontürmen aus Lochblech, an der Wallstraße statt der Türme flache goldene Rahmen vor Loggien.

Rechnet wie malib in Hauskoordinaten: u von der Westfront nach Osten (0 bis 44,98), s von der Nordfront nach Süden (0 bis 63,46), y = Spielhöhe.
Gemessen: Grundriss aus dem Kataster; Westfront, Südfront, Nordwestecke und Wallstraße aus acht Fotos, deren Kameras gemeinsam gelöst sind (Reste um
.1 bis .2 m); Dachkanten, Stufen zum Hof, Höhe des Hofs, Dachaufbauten und Bäume aus den Laserdaten.
Angenommen: Obergeschosse der Wallstraße oberhalb des zweiten Stocks (Bäume verdecken sie, die Achsen setzen sich fort), Nordfront östlich von u = 21
(Haus Postplatz verdeckt sie, die beiden Türme dort stehen in den Laserdaten), Hausnummern, Fenster und Trennwände im Hof, Innenräume.
"""
import importlib.util
import os

# Eigene Fassung von malib: Deren Funktionen rechnen mit den Achsen des Nachbarhauses, die hier andere sind
_s = importlib.util.spec_from_file_location('malib_nb', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'malib.py'))
ma = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ma)
ma.O_ = ma.np.array((173.87, 54.13))
ma.EU, ma.ES = ma.np.array((.97749, -.21097)), ma.np.array((.21097, .97749))
ma.BR, ma.LA = 44.98, 63.46
globals().update({k: v for k, v in vars(ma).items() if not k.startswith('__')})
WW, WS, WO, WN = W((0, 0), (0, LA)), W((0, LA), (BR, LA)), W((BR, LA), (BR, 0)), W((BR, 0), (0, 0))

UNTEN = 2.05                                                                         # Unterkante der Türme im Westen
UO = 4.15                                                                            # und der Rahmen über den Läden
Y1, Y2, Y3, Y4 = etage(0), etage(1) + .16, etage(2) + .15, etage(3) + .14
NIEDER = 18.28                                                                       # Brüstung der beiden niedrigen Enden der Westzeile
S0, S1 = 4.27, 58.30                                                                 # der hohe Teil der Westzeile
# Kanten der Dächer und Terrassen zum Hof, im Uhrzeigersinn von Südwest über Nord nach Südost; die Außenseite liegt rechts der Laufrichtung
WEST_0 = [(9.30, S1), (9.30, S0)]
OST_0 = [(25.5, 0), (25.5, 8.5), (28.5, 8.5), (28.5, 12.0), (31.6, 12.0), (31.6, 16.2), (34.1, 16.2), (34.1, LA)]
KANTE_2 = [(12.30, LA), (12.30, 10.8), (12.30, 8.7), (25.5, 8.7), (25.5, 10.8), (25.5, 12.2), (28.6, 12.2), (28.6, 16.0), (31.0, 16.0), (31.0, LA)]
KANTE_4 = [(15.40, LA), (15.40, 12.6), (22.7, 12.6), (22.7, 16.0), (25.6, 16.0), (25.6, 19.4), (27.9, 19.4), (27.9, LA)]
HOFWAND = 6.22                                                                       # Mauer des Hofs über der Garage


def an(q, a, b):
    """Lage (von, bis) auf einer Wand, die q aus der Hauskoordinate rechnet"""
    return tuple(sorted((q(a), q(b))))


def schmal(L):
    return [(a, b, u, o) for a, b, u, o in L if b - a > .01 and o - u > .01]


def putz(g, w, a, b, y0, y1, ops, d=0.0, mat='QPutz'):
    """Putzfläche mit den Öffnungen, die in ihren Bereich fallen"""
    felder_(g, w, a, b, y0, y1, [(max(c, a), min(e, b), u, o) for c, e, u, o in ops if e > a + .01 and c < b - .01 and u < y1 and o > y0], d, mat)


def hofzug(g, P, ks, y0, y1, saat=0, feld=5.9, balkone=(), ohne=()):
    """weiße Hofwand entlang P; Seiten unter 4 m bleiben geschlossen. balkone: (Nummer der Seite, von, bis, Reihe) in der laufenden Hauskoordinate;
    ohne: Nummern der Seiten, die hier nicht gezeichnet werden"""
    z = random.Random(saat)
    for i, (a, b) in enumerate(zip(P, P[1:])):
        if i in ohne:
            continue
        w = W(a, b)
        if w.L < 4:
            g.rect(w, 0, w.L, y0, y1, 0, 'QWeissputz', **ST2)
            continue
        j_ = 1 if abs(a[0] - b[0]) < .1 else 0
        q = lambda x: abs(x - a[j_])
        n = max(1, round(w.L / feld))
        ops = []
        for k in ks:
            y = etage(k)
            for j in range(n):
                br = 1.45
                x = w.L * (j + .5) / n - br + z.uniform(-.35, .10)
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
        for s, c, d, k in balkone:
            if s == i:
                c, d = an(q, c, d)
                balkonkasten(g, w, max(c, .15), min(d, w.L - .15), etage(k), saat=int(c * 7) + k + saat)
        if not lmlib.GROB:
            for j in range(1, n):
                fallrohr(g, w, w.L * j / n, y0, y1 - .3, .07, .042, 'QKappe')


def scheiben(g, a, b, y, tief, n, h=1.95):
    """n Sichtschutzwände quer zur Hofwand von a nach b"""
    if lmlib.FLACH:
        return
    w = W(a, b)
    for j in range(1, n + 1):
        s = w.L * j / (n + 1)
        if lmlib.GROB:
            for v in (Wand([w.xz(s, 0), w.xz(s, tief)]), Wand([w.xz(s, tief), w.xz(s, 0)])):
                g.rect(v, 0, v.L, y, y + h, 0, 'QWeissputz', **ST2)
            continue
        kasten(g, w, s - .06, s + .06, y, y + h, 0, tief, 'QWeissputz', 'flrt', **ST2)
        kasten(g, w, s - .08, s + .08, y + h, y + h + .03, 0, tief + .02, 'QKappe', 'flrt')


def loggia(g, w, s0, s1, a, b, R, unten, oben, pfosten=None, saat=0, vor=.22, tief=1.50):
    """Goldener Rahmen aus Lochblech, .22 m vor der Wand, davor geschlossene Brüstungen und dahinter in das Haus eingezogene Balkone.
    a, b = Öffnung, R = Reihen, pfosten = Lage einer schmalen Stütze. Liefert die Öffnungen der Hauswand"""
    n = max(1, round((s1 - s0) / .98))
    ops = [(a, b, *hell(k)) for k in R]
    uv(g, 'QGold', lambda: felder(g, w, s0, s1, unten, oben, [] if lmlib.FLACH else ops, vor, 'QGold', **N0), s0, n * .98 / (s1 - s0), unten)
    for x0, x1 in (((s0, 0), (s0, vor)), ((s1, vor), (s1, 0))):
        v = Wand([w.xz(*x0), w.xz(*x1)])
        g.rect(v, 0, v.L, unten, oben, 0, 'QGoldTafel', **N0)
    f = lambda y, d0, d1, x0, x1: [f3(w, *q, y) for q in ((x0, d0), (x1, d0), (x1, d1), (x0, d1))]
    g.poly('QGoldTafel', f(unten, 0, vor, s0, s1), n=(0, -1, 0), **N0)
    g.poly('QBlech', f(oben, 0, vor, s0, s1), n=(0, 1, 0), **ST2)
    if lmlib.FLACH:
        for o in ops:
            g.rect(w, *o, vor + .03, 'QLoch', **N0)
        return []
    if not lmlib.GROB:
        kasten(g, w, s0 - .02, s1 + .02, oben - .05, oben + .02, 0, vor + .03, 'QGoldKante', 'flrtb')
    aus = []
    i0, i1 = s0 + .25, s1 - .25
    for k in R:
        y, (u, o) = etage(k), hell(k)
        yo = y + STOCK - .24
        aus.append((i0, i1, y, yo))
        v = Wand([w.xz(i0, -tief), w.xz(i1, -tief)])
        g.poly('QBeton', f(y, -tief, vor - .05, i0, i1), n=(0, 1, 0), **ST2)
        g.poly('QWeissputz', f(yo, -tief, vor - .05, i0, i1), n=(0, -1, 0), **ST2)
        for x0, x1 in (((i0, vor - .05), (i0, -tief)), ((i1, -tief), (i1, vor - .05))):       # Seitenwände, nach innen gewandt
            c = Wand([w.xz(*x0), w.xz(*x1)])
            g.rect(c, 0, c.L, y, yo, 0, 'QPutz', **ST2)
        L = v.L
        T = [(.45, 1.95), (L - 1.95, L - .45)] if L > 5 else [(L / 2 - .75, L / 2 + .75)]
        for c, d in T:
            fenster(g, v, c, d, y + .02, y + 2.20, bruest=False)
        felder(g, v, 0, L, y, yo, [(c, d, y + .02, y + 2.20) for c, d in T], 0, 'QPutz', **ST2)
        r = Wand([w.xz(s1, vor - .05), w.xz(s0, vor - .05)])                                  # Rückseite des Blechs
        felder(g, r, s1 - i1, s1 - i0, y, yo, [(s1 - b, s1 - a, u, min(o, yo - .001))], 0, 'QGoldTafel', **N0)
        if lmlib.GROB:
            continue
        leibung(g, w, a, b, u, o, vor - .06, vor, 'QGoldKante', 'lrtb', **N0)
        blechkante(g, w, [(s0, 0), (s0, vor), (s1, vor), (s1, 0)], o)
        for x0, x1 in ((s0, a), (b, s1)):
            fuge(g, w, x0, x1, u, vor)
        if k == R[-1]:
            fuge(g, w, s0, s1, unten + .85, vor)
        if pfosten:
            kasten(g, w, pfosten - .06, pfosten + .06, y, yo, -.05, .09, 'QWeissputz', 'flr', **ST2)
        z = random.Random(saat * 13 + k)
        g.lathe('QLeuchte' if z.random() < .22 else 'QLampe', w.xz((s0 + s1) / 2, -tief / 2), [(0, yo - .08), (.11, yo - .07), (.13, yo)], 12, **N0)
        if z.random() < .45:
            x = z.uniform(a + .2, b - .9)
            gruen(g, w, x, min(b - .1, x + z.uniform(.5, 1.1)), vor - .22, u - .10, z, .28)
    return aus


def hofbaum(g, u, s, y, h, r, z):
    """Baum im Hof, nahe der Kamera aus dem Bestand des Spiels"""
    x0, z0 = p(u, s)
    if lmlib.FLACH:
        g.lathe('GLaub', (x0, z0), [(r * .5, y + h * .28), (r, y + h * .52), (r * .8, y + h * .78), (0, y + h)], 7, **N0)
        return
    if lmlib.GROB:
        g.tube('QRinde', [(x0, y - .1, z0), (x0 + .06, y + h * .25, z0 + .04), (x0 - .03, y + h * .6, z0), (x0, y + h * .92, z0)], [.13, .11, .06, .015], 8, **N0)
        g.lathe('GLaub', (x0, z0), [(r * .35, y + h * .26), (r * .92, y + h * .48), (r * .85, y + h * .70), (r * .45, y + h * .92), (0, y + h)], 9, **N0)
        return
    pflanzen.setze('obst_b' if h < 6 else ('ahorn_b', 'linde_b')[int(s) % 2], x0, y - .05, z0, h, r)


def ladenzone(g, w, a, b, L, saat, lampen, fuss=-.42, oben=EG):
    """Goldsockel zwischen a und b mit den Schaufenstern L [(von, bis, Pfostenlagen, Nummern der Türfelder, Raum)]. Raum: (von, bis) des
    Verkaufsraums oder leer, wenn an der Hausecke schon der Raum der anderen Front dahinter liegt; ohne Angabe 30 cm breiter als das Fenster"""
    L = sorted((q + (None,))[:5] for q in L)
    x = a
    for i, (c, d, X, T, raum) in enumerate(L + [(b, b, None, None, None)]):
        if c - x > .02:
            n = max(1, round((c - x) / 1.15))
            tafeln(g, w, list(np.linspace(x, c, n + 1)), SO, oben, .015)
        if X is None:
            break
        g.rect(w, c, d, SO, fuss, .015, 'QGoldTafel', **N0)
        art = 'waren' if (saat + i) % 3 else 'cafe'
        laden(g, w, c, d, X, fuss, oben - .02, tueren=T, saat=saat + i, art=art, lampen=None if raum == () else lampen, folie=0, innen=raum is None)
        if raum and not lmlib.GROB and not lmlib.FLACH:
            ecke = (raum[0] < .6, raum[1] > w.L - .6)                                # am Hauseck schaut man durch das Fenster der anderen Front in denselben Raum
            awlib.ladenraum(g, w, *raum, art, saat + i, U=fuss + .02, vorn=-.21, tiefe=4.2, oben=oben - .14, offen=ecke)
        x = d
    g.rect(w, a, b, oben - .02, oben, .015, 'QGoldTafel', **N0)
    if not lmlib.GROB:
        wangen(g, w, a, b, oben - .1, oben, 0, .015, 'QGoldKante', 't', **N0)
        g.rect(w, a, b, oben, oben + .012, .002, 'QFuge', **N0)


def haustuer(g, w, a, b, nr, lampen, boden=-.42, t=-1.45, o=EG, links=True):
    """Hauseingang in einer goldenen Nische von a bis b: zwei Türen, Klingeltafel, Briefkästen, Hausnummer"""
    if lmlib.FLACH:
        g.rect(w, a, b, -.6, o, .03, 'QLoch', **N0)
        return
    for x0, x1 in (((a, 0), (a, t)), ((b, t), (b, 0))):
        v = Wand([w.xz(*x0), w.xz(*x1)])
        tafeln(g, v, [0, v.L], SO, o, 0, quer=2.34)
    f = lambda y: [f3(w, s, d, y) for s, d in ((a, t), (b, t), (b, .015), (a, .015))]
    g.poly('QGoldTafel', f(o), n=(0, -1, 0), **N0)
    g.poly('QPlatten', f(boden), n=(0, 1, 0), **ST2)
    s = (lambda x: a + x) if links else (lambda x: b - x)
    L = b - a
    m = L * .52                                                                      # Mitte des Türpaars
    T = [tuple(sorted((s(m - 1.16), s(m - .06)))), tuple(sorted((s(m + .06), s(m + 1.16))))]
    x0, x1 = min(T[0][0], T[1][0]) - .08, max(T[0][1], T[1][1]) + .08
    for c, d in ((a, x0), (x1, b)):
        n = max(1, round((d - c) / 1.1))
        tafeln(g, w, list(np.linspace(c, d, n + 1)), SO, o, t)
    h = boden + 2.62
    felder(g, w, x0, x1, SO, o, [(c, d, boden, h) for c, d in T], t, 'QGoldTafel', **N0)
    for c, d in T:
        leibung(g, w, c, d, boden, h, t - .10, t, 'QGoldKante', 'lrtb', **N0)
        g.scheibe_raum(w, c, d, boden, h, t - .10, 1)
        if not lmlib.GROB:
            rahmen(g, w, c, d, boden, h, t - .10, .075, .06, 'QGoldKante')
            kasten(g, w, d - .16, d - .13, boden + .8, boden + 1.7, t - .02, t + .01, 'QStahl', 'flrtb')
    if lmlib.GROB:
        return
    v = Wand([w.xz(0, t), w.xz(w.L, t)])
    q = (x1 + b) / 2 if links else (a + x0) / 2                                      # Tafel mit Nummer und Klingeln neben den Türen
    schrift(g, v, q + .35, boden + 1.65, .50, str(nr), .012, 'QZahl', dick=.15)
    kasten(g, v, q - .45, q - .15, boden + .95, boden + 1.80, 0, .02, 'QStahl', 'flrtb')
    for i in range(9):
        for j in (-1, 1):
            kasten(g, v, q - .30 + j * .07 - .035, q - .30 + j * .07 + .035, boden + 1.03 + .07 * i, boden + 1.07 + .07 * i, .02, .028, 'QKappe', 'flrtb')
    q = (a + x0) / 2 if links else (x1 + b) / 2
    n = min(4, int((abs(x0 - a) if links else abs(b - x1)) / .36))
    for i in range(n):
        for j in range(7):
            x, y = q - n * .165 + .33 * i, boden + .30 + .22 * j
            kasten(g, v, x + .004, x + .326, y + .004, y + .216, 0, .03, 'QGoldKante', 'flrtb')
            g.rect(v, x + .05, x + .28, y + .155, y + .185, .032, 'QFuge', **N0)
    for x in (a + 1.1, (a + b) / 2, b - 1.1):
        g.lathe('QLeuchte', w.xz(x, t / 2), [(0, o - .012), (.085, o - .010), (.09, o)], 14, **N0)
        lampen.append((f3(w, x, t / 2, o - .3), 24.0))
