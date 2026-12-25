"""Marienstraße 5: niedriger Nordflügel mit der Eingangsnische, seine Stufen zum Hof, der Gartenhof über der Garage und dessen Wand nach Süden"""
from nblib import *

MITTE = p(20.0, 31.7)
INFO = info('nb_nord.glb', MITTE, ao_weite=6.0, teilhoehe=6.0, notes='Marienstraße 5, Nordflügel und Gartenhof')
LAMPEN = []
UW, UE = 9.30, 25.50


def nordfront(g):
    w, f = WN, lambda u: BR - u
    F = [(8.80, 10.30, (2, 3, 4, 5, 6), (2, 3)), (12.0, 13.45, (2, 3), (3,)), (11.35, 13.45, (4, 5, 6), (4, 6)), (16.05, 18.20, (2, 3, 4, 5), ()), (20.60, 22.10, (2, 3, 4, 5), (4,)), (23.30, 24.80, (2, 3, 4, 5), ())]
    ops = reihe(g, w, [(*an(f, a, b), R, Z) for a, b, R, Z in F])
    a, b = an(f, UW, UE)
    n0, n1 = an(f, 14.65, 20.80)
    tuer(g, w, *an(f, 10.2, 11.75), -.50, 1.85, teilung=2)
    ops += [(n0, n1, SO, EG), (*an(f, 10.2, 11.75), -.50, 1.85), (*an(f, 23.2, 24.6), -.50, 1.85)]
    tuer(g, w, *an(f, 23.2, 24.6), -.50, 1.85, teilung=2)
    putz(g, w, a, b, SO, NIEDER, ops)
    kappe(g, w, a, b, NIEDER, yr=Y2)
    haustuer(g, w, n0, n1, 5, LAMPEN, links=False)
    if not lmlib.FLACH:
        g.rect(w, f(14.42), f(13.98), -.5, 18.15, .004, 'QFuge', **N0)
    for u in (14.08, 14.32):
        fallrohr(g, w, f(u), -.55, 17.0)


def stufen(g):
    hofzug(g, [(12.30, 8.7), (UE, 8.7)], (2,), Y3 - .02, Y2, saat=41)
    hofzug(g, [(12.30, 10.8), (UE, 10.8)], (3,), Y4 - .02, Y3, saat=42)
    hofzug(g, [(15.40, 12.6), (22.7, 12.6)], (4, 5), HOF - .2, Y4, saat=43, balkone=[(0, 16.6, 21.4, 4)])
    # Tröge am Rand; an den Innenecken beginnen sie hinter denen der Nachbarzeilen
    for a, b, s, y in ((12.75, UE - .45, 8.7, Y2), (12.35, UE - .05, 10.8, Y3), (15.85, 22.25, 12.6, Y4)):
        terrassenrand(g, [(a, s), (b, s)], y, saat=int(y) + 3)
    platz(g, 'QTerrasse', [(UW - .05, .3), (UE + .05, .3), (UE + .05, 8.73), (12.27, 8.73), (12.27, 8.6), (UW - .05, 8.6)], Y2)
    platz(g, 'QTerrasse', [(12.25, 8.65), (UE + .05, 8.65), (UE + .05, 10.83), (12.25, 10.83)], Y3)
    platz(g, 'QTerrasse', [(12.25, 10.75), (UE + .05, 10.75), (UE + .05, 12.2), (22.73, 12.2), (22.73, 12.63), (12.25, 12.63)], Y4)
    dachaufbau(g, 19.6, 4.2, 1.0, 1.3, .8, y=Y2)
    scheiben(g, (12.75, 8.7), (UE - .45, 8.7), Y3, 1.75, 1)
    for u, s in ((12.0, 5.0), (15.5, 3.0), (22.8, 4.6)):
        luefter(g, u, s, .5, y=Y2)


def suedwand(g):
    """Mauer des Hofs über der Garage: Einfahrt, Nebentür, Goldtafeln und Lamellentor"""
    w = WS
    a, b = 15.40, 27.90
    E, T, L = (15.60, 20.20), (21.15, 21.95), (22.80, 24.50)
    putz(g, w, a, b, EG, HOFWAND, [])
    kappe(g, w, a, b, HOFWAND, yr=HOF)
    g.rect(w, a, E[0], SO, EG, 0, 'QPutz', **ST2)
    tor(g, w, *E, SO, EG, wange=('QPutz', 'QGoldTafel'), lampen=LAMPEN)
    tafeln(g, w, [E[1], T[0]], SO, EG, .015)
    tafeln(g, w, [T[1], L[0]], SO, EG, .015)
    tafeln(g, w, list(np.linspace(L[1], b, 4)), SO, EG, .015)
    if lmlib.FLACH:
        g.rect(w, T[0], T[1], SO, EG, .015, 'QLoch', **N0)
        g.rect(w, L[0], L[1], SO, EG, .015, 'QGoldTafel', **N0)
        return
    leibung(g, w, *T, -.45, EG, -.14, .015, 'QGoldKante', 'lrtb', **N0)
    g.scheibe_raum(w, *T, -.45, EG, -.14, 2)
    g.rect(w, *L, SO, EG, -.02, 'QFuge', **N0)
    if lmlib.GROB:
        g.rect(w, *L, SO, EG, .012, 'QGoldTafel', **N0)
        return
    rahmen(g, w, *T, -.45, EG, -.14, .07, .06, 'QGoldKante')
    kasten(g, w, *T, 2.20, 2.30, -.14, -.06, 'QGoldKante', 'ftb')
    n = int((EG + .45) / .16)
    for i in range(n):                                                               # waagerechte Lamellen des Müllraums
        y = -.42 + (EG + .42) * i / n
        kasten(g, w, L[0] + .02, L[1] - .02, y, y + .125, -.01, .025, 'QGoldKante', 'ftb')


def hof(g):
    z = random.Random(9)
    platz(g, 'QRasen', [(15.4, 12.6), (22.7, 12.6), (22.7, 16.0), (25.6, 16.0), (25.6, 19.4), (27.9, 19.4), (27.9, LA - .3), (15.4, LA - .3)], HOF)
    # gewundener Weg aus Platten durch die Mitte, Sandplatz an seiner breitesten Stelle
    M = [(21.0, 15.2), (21.9, 22.0), (20.4, 29.5), (22.6, 37.5), (21.2, 45.5), (22.3, 53.0), (21.2, 61.0)]
    S = np.linspace(M[0][1], M[-1][1], 25)
    X = np.interp(S, [m[1] for m in M], [m[0] for m in M])
    X = np.convolve(np.pad(X, 2, 'edge'), np.ones(5) / 5, 'valid')
    platz(g, 'QTerrasse', [(x - .75, s) for x, s in zip(X, S)] + [(x + .75, s) for x, s in list(zip(X, S))[::-1]], HOF + .035)
    kreis = lambda u, s, r, n=20: [(u + r * math.cos(2 * math.pi * i / n), s + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    platz(g, 'QSand', kreis(24.9, 40.8, 1.9), HOF + .03)
    for u, s, r in ((18.4, 17.0, 1.5), (24.2, 23.6, 1.6), (18.3, 28.2, 1.7), (19.0, 38.0, 1.4), (24.9, 47.5, 1.6), (18.6, 52.8, 1.8), (24.6, 58.4, 1.6)):
        c = p(u, s)
        if lmlib.FLACH:
            g.lathe('QErde', c, [(r, HOF), (r, HOF + .42), (0, HOF + .42)], 10, **N0)
            continue
        g.lathe('QStahlD', c, [(r, HOF - .05), (r, HOF + .42), (r - .06, HOF + .42), (r - .06, HOF + .32)], 28, **N0)
        g.lathe('QErde', c, [(r - .05, HOF + .34), (0, HOF + .38)], 28, **N0)
        for _ in range(7):
            a, k = z.uniform(0, 6.28), r * .62 * math.sqrt(z.random())
            bueschel(g, u + k * math.cos(a), s + k * math.sin(a), HOF + .37, .55, z.uniform(.4, .8), 60, z)
    for u, s, h in ((18.4, 17.0, 9.0), (24.2, 23.6, 8.2), (18.3, 28.2, 9.6), (18.6, 52.8, 9.4), (24.6, 58.4, 9.0), (24.9, 47.5, 5.0), (19.0, 38.0, 4.6)):
        hofbaum(g, u, s, HOF + (.38 if h else 0), h, h * .31, z)
    # Mietergärten: Platten vor den Wohnungen, dahinter Hecken
    for P in (((15.5, LA - .4), (15.5, 13.0)), ((25.5, 16.3), (25.5, 19.3)), ((27.8, 19.8), (27.8, LA - .4))):
        w = W(*P)
        vor = 2.0
        g.poly('QTerrasse', [f3(w, s, d, HOF + .04) for s, d in ((.1, 0), (w.L - .1, 0), (w.L - .1, vor), (.1, vor))], n=(0, 1, 0), **ST2)
        if lmlib.FLACH or w.L < 5:
            continue
        x = .4
        while x < w.L - 1.0:
            l = min(z.uniform(2.2, 4.6), w.L - .4 - x)
            h = z.uniform(.8, 1.15)
            if lmlib.GROB:
                kasten(g, w, x, x + l, HOF, HOF + h, vor + .15, vor + .65, 'GLaub', 'flrt', **N0)
            else:
                pflanzen.hecke(w, x, x + l, vor + .40, HOF - .03, h)
            x += l + z.uniform(.5, 1.6)


def kollision(g):
    f = lambda u0, u1, a, b, y0, y1: g.kol([p(u0, a), p(u0, b), p(u1, b), p(u1, a)], y0, y1)
    f(12.30, 14.65, 0, 8.7, SO, Y2)
    f(20.80, UE, 0, 8.7, SO, Y2)
    f(14.65, 20.80, 1.45, 8.7, SO, Y2)
    f(14.65, 20.80, 0, 1.45, EG, Y2)
    f(12.30, UE, 8.7, 10.8, SO, Y3)
    f(12.30, 22.7, 10.8, 12.6, SO, Y4)
    f(15.40, 27.90, 12.6, LA - 1.15, SO, HOF)
    f(15.40, 15.60, LA - 1.2, LA, SO, HOFWAND)
    f(20.20, 27.90, LA - 1.2, LA, SO, HOF)
    f(15.40, 27.90, LA - .32, LA, HOF - .5, HOFWAND)
    f(15.60, 20.20, LA - 1.2, LA, EG, HOF)


def bau():
    g = Geo()
    LAMPEN.clear()
    nordfront(g)
    stufen(g)
    suedwand(g)
    hof(g)
    kollision(g)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
