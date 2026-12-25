"""Geschäftshaus Altmarkt 10: Sandsteinplatten, dunkle Tropfleisten zwischen den Fenstern, gestuftes Ziegeldach, zwei gläserne Kastenerker.

Gemessen: Nordfront aus einem entzerrten Foto (Kamera aus Ecken und Waagerechten gelöst, Dachhöhen aus den Laserdaten als Zwang, Reste unter
15 cm), Achsen der Westfront aus einem Schrägfoto (Fluchtpunktfolge, Reste unter 0,4 Bildpunkten), Gauben, Dachstufen, Turmstreifen und Lichthof aus den Laserdaten,
Grundriss aus dem Kataster, Ostfront aus einem Foto von 2006 (Achsen, Schaufenster, Gauben).
Angenommen: Südfront und Fassade des niedrigen Südflügels nach derselben Ordnung, Gang und Schaufenster dort, Wände des Lichthofs, Räume.
Schriftzüge neutral bis auf die Hausnummer über dem Eingang.
"""
import awlib
from awlib import *
from stadtlib import mit_loechern
from amlib import ST

MITTE = (495.5, 182.0)
INFO = info('a10.glb', MITTE, ao_weite=6.0, teilhoehe=6.5, notes='Geschäftshaus Altmarkt 10')

NE, NW, SW, SE = (522.31, 162.57), (473.33, 157.51), (468.69, 199.14), (518.03, 204.24)
K0, K1, K2 = (473.24, 199.96), (516.45, 210.70), (517.13, 204.16)                    # niedriger Südflügel: Südwest, Südost, Nordost
ECKEN = [NE, NW, SW, SE]
WN, WW, WS, WE = Wand([NE, NW]), Wand([NW, SW]), Wand([SW, SE]), Wand([SE, NE])
KS, KO = Wand([K0, K1]), Wand([K1, K2])
LN, LW, LS, LE = WN.L, WW.L, WS.L, WE.L
_a, _b = (np.array(NE) - NW) / LN, (np.array(SW) - NW) / LW

U, SO, LO = .74, 1.55, 7.85                                                         # Boden, Oberkante Granitsockel, Schaufensteröffnungen
REIHEN = [(9.40, 11.48), (12.90, 14.98), (16.41, 18.48)]
GESIMS, ATTIKA, TOP, RUECK = (19.83, 19.96), (20.02, 22.02), 23.53, .50
SCHICHT, NULL = .701, .287                                                          # Plattenhöhe und Lage der ersten Fuge
STUFE, TRITT, RAND = .613, .42, 1.06                                                # Dachstufen: Steigung, Auftritt, erste Kante hinter der Wand
FLACH_Y, TURM_Y = 23.57 + 10 * STUFE, 23.57 + 13 * STUFE
TURM_O = 10.54                                                                      # Ostkante der untersten Stufe des erhöhten Streifens
KASTEN_W = 11.3                                                                     # Westkante des nordwestlichen Eckkastens am Lichthof
KT, KD = 16.50, 16.12                                                               # Südflügel: Brüstung und Dach
GANG = -3.66                                                                        # Ladenfront im Gang der Westseite
LAUBE_O = 7.72                                                                      # Decke des Gangs
P0, P1 = 18.98, 21.88                                                               # Durchfahrt in der Nordfront (s von Osten)
S0, S1 = 25.4, 28.3                                                                 # Hofdurchgang nach Süden (u)


def P(u, v):
    """Hauskoordinaten: u entlang der Nordfront von West nach Ost, v nach Süden"""
    p = np.array(NW) + _a * u + _b * v
    return float(p[0]), float(p[1])


def P3(u, y, v):
    x, z = P(u, v)
    return x, y, z


paar = lambda c: [(c - 1.165, c - .22), (c + .22, c + 1.165)]
AN = [[(1.78, 2.72)], [(4.40, 5.33), (5.77, 6.70)], [(8.40, 9.33), (9.77, 10.70)], [(12.40, 13.35), (13.80, 14.72)], [(16.48, 17.42)],
      [(19.15, 20.10), (20.55, 21.50)], [(23.25, 24.20)], [(25.92, 26.85), (27.30, 28.25)], [(30.02, 30.95), (31.42, 32.35)],
      [(34.63, 35.55), (36.02, 36.95)], [(40.05, 40.95), (41.43, 42.37)], [(45.45, 46.40), (46.85, 47.80)]]
CW = [5.39 + 4.01 * k for k in range(9)]
AW = [[(1.62, 2.55)]] + [paar(c) for c in CW]
CE = [LE - 2.64 - 4.01 * k for k in range(10)][::-1]                                 # von Süden nach Norden
AE = [paar(c) for c in CE]
CS = [6.80 + 4.01 * k for k in range(10)]
AS = [paar(c) for c in CS]
CK = [2.20 + 4.01 * k for k in range(11)]
AK = [paar(c) for c in CK]
XT = lambda c: [c - 1.165, c - .22, c + .22, c + 1.165]                              # Teilung der dreiteiligen Gauben

LAMPEN = []
TEXTE = ['BÄCKER', 'REISEN', 'BANK', 'KAFFEE', 'WEINE', 'TEE', 'MODE', 'OPTIK', 'SCHUHE', 'BÜCHER', 'TASCHEN', 'SCHMUCK', 'SPIELE', 'KUNST']


# ---------------------------------------------------------------- Fugenbild
def verfugt(g, f, kanten=None, du=.5):
    """f() zeichnet Steinflächen; danach liegen die senkrechten Fugen genau auf den Fensterkanten und die waagerechten im Schichtmaß.
    kanten = None: Laibungen, ohne senkrechte Fuge"""
    vor = {k: len(v) for k, v in g.ch.items()}
    f()
    for k, L in g.ch.items():
        if k[1] == 'ZStein':
            for t in L[vor.get(k, 0):]:
                uv = t[2]
                uv[:, 1] -= NULL
                if kanten is None:
                    uv[:, 0] += du
                else:
                    uv[:, 0] = np.interp(uv[:, 0], kanten, np.arange(len(kanten), dtype=float))


def kanten(L, A, zusatz=()):
    """Stützstellen der Fugen: Fensterkanten, dazu eine Mittelfuge in breiten Pfeilern"""
    K = sorted({0.0, L} | {x for a in A for q in a for x in q} | set(zusatz))
    out = [K[0]]
    for a, b in zip(K, K[1:]):
        n = max(1, int(round((b - a) / 1.9))) if b - a > 2.1 else 1
        out += [a + (b - a) * (i + 1) / n for i in range(n)]
    return [out[0] - 1.0] + out + [out[-1] + 1.0]


def st_leibung(g, w, s0, s1, y0, y1, d0, d1, f='lrtb', mat='ZStein'):
    verfugt(g, lambda: leibung(g, w, s0, s1, y0, y1, d0, d1, mat, f, **ST), du=.75)


# ---------------------------------------------------------------- Fenster und Leisten
def leiste(g, w, s0, s1, y, d=0.0, vor=.045, h=.030):
    """Tropfleiste aus dunklem Blech in der Lagerfuge"""
    kasten(g, w, s0, s1, y - h / 2, y + h / 2, d, d + vor, 'ZLeiste', 'flrtb')


def fenster(g, w, s0, s1, y0, y1, d=0.0, raum=0, tief=.34, z=random):
    """stehendes Fenster: tiefe Steinlaibung, dunkler Rahmen, Kämpfer oben, festes Feld unten, manchmal heruntergelassener Behang"""
    t = d - tief
    if lmlib.GROB:
        if not lmlib.FLACH:
            leibung(g, w, s0, s1, y0, y1, t, d, 'ZStein', 'lrtb', **ST)
        g.scheibe_raum(w, s0, s1, y0, y1, t if not lmlib.FLACH else d + .03, raum)
        return
    st_leibung(g, w, s0, s1, y0, y1, t, d, 'lrt')
    kasten(g, w, s0, s1, y0 - .02, y0 + .02, t, d + .035, 'ZLeiste', 'ft')
    g.scheibe_raum(w, s0, s1, y0 + .02, y1, t, raum)
    f, r = t + .065, .062
    for a, b in ((s0, s0 + r), (s1 - r, s1)):
        kasten(g, w, a, b, y0 + .02, y1, t, f, 'ZRahmen', 'flr')
    for a, b in ((y0 + .02, y0 + .09), (y0 + .30, y0 + .37), (y1 - .43, y1 - .36), (y1 - r, y1)):
        kasten(g, w, s0 + r, s1 - r, a, b, t, f, 'ZRahmen', 'ftb')
    for a, b in ((s0 + r, s0 + r + .035), (s1 - r - .035, s1 - r)):                  # Flügelrahmen des Hauptfeldes
        kasten(g, w, a, b, y0 + .37, y1 - .43, t, f + .012, 'ZRahmen', 'flr')
    q = z.random()
    if q < .17:                                                                      # Raffstore vor der Scheibe
        u = y1 - r - (y1 - y0) * (.28 + 3.9 * q)
        g.rect(w, s0 + r + .005, s1 - r - .005, u, y1 - r, f + .035, 'ZBehang', **N0)
        kasten(g, w, s0 + r, s1 - r, u - .035, u, f + .02, f + .05, 'ZLeiste', 'ftb')


def wandflaeche(g, w, L, A, ops, y0, y1, d=0.0, mat='ZStein', s0=0.0, zusatz=()):
    verfugt(g, lambda: felder(g, w, s0, L, y0, y1, ops, d, mat), kanten(w.L, A, zusatz))


def hauptwand(g, w, A, unten, y0, saat, reihen=REIHEN, L=None, s0=0.0, zusatz=(), oben=GESIMS[0], ohne=()):
    """Steinwand vom Boden bis zum Gesims: Schaufensteröffnungen, drei Fensterreihen, Tropfleisten zwischen den Fenstern"""
    L = L or w.L
    F = [q for i, a in enumerate(A) for q in a if q[0] > s0 and q[1] < L]
    ops = [(a, b, u, o) for a, b in F for u, o in reihen] + [(a, b, max(u, y0), o) for a, b, u, o in unten]
    wandflaeche(g, w, L, A, ops, max(y0, SO), oben, s0=s0, zusatz=zusatz)
    if y0 < SO:
        felder(g, w, s0 - .012, L + .012, y0, SO, [(a, b, u, o) for a, b, u, o in unten if u < SO], .012, 'ZGranit')
        if not lmlib.GROB:
            x = s0                                                                   # schmaler Absatz auf dem Sockel, nur vor der Wand
            for a, b in sorted((q[0], q[1]) for q in unten if q[2] < SO) + [(L, L)]:
                if a - x > .01:
                    wangen(g, w, x, a, SO - 1, SO, 0, .012, 'ZGranit', 't', **ST)
                x = max(x, b)
    z = random.Random(saat)
    for a, b in F:
        for u, o in reihen:
            fenster(g, w, a, b, u, o, z=z)
        if lmlib.FLACH:
            continue
        Y = [9.05] + [o + q for _, o in reihen for q in (.37, .72, 1.07) if o + q < oben - .1]
        if lmlib.GROB:
            for y in Y:
                g.rect(w, a, b, y - .03, y + .03, .012, 'ZLeiste', **N0)
        else:
            for y in Y:
                leiste(g, w, a - .012, b + .012, y)


def baender(g, w, s0, s1, gesims=True, d=0.0):
    """Rundstab über dem Erdgeschoss und das dunkle Gesims unter der Attika"""
    if lmlib.GROB:
        g.rect(w, s0, s1, 8.56, 8.72, d + .02, 'ZLeiste', **N0)
        if gesims:
            g.rect(w, s0, s1, *GESIMS, d + .05, 'ZLeiste', **N0)
        return
    pr = [(0, 8.56), (.018, 8.56), (.018, 8.585)] + [(.018 + .055 * math.sin(a), 8.64 - .055 * math.cos(a)) for a in np.linspace(0, math.pi, 7)] + [(.018, 8.72), (0, 8.72)]
    g.sweep('ZLeiste', [(s0, d), (s1, d)], pr, w=w, **N0)
    if gesims:
        g.sweep('ZLeiste', [(s0, d), (s1, d)], [(0, GESIMS[0]), (.05, GESIMS[0]), (.075, GESIMS[0] + .03), (.075, GESIMS[1] - .02), (.055, GESIMS[1]), (0, GESIMS[1])], w=w, smooth=False, caps=True, **N0)


# ---------------------------------------------------------------- Verglasung in Pfosten und Riegeln
def raster(g, w, S, Y, d, platte=(), raum=0, r=.034, mat='ZRahmen', klar=(), vor=.05, ganz=False):
    """S, Y: Achsen; platte: Reihen mit dunkler Tafel; klar: Reihen mit durchsichtigem Glas; ganz: ein Raum je Geschoss statt einer je Scheibe"""
    if ganz:
        frei = [j for j in range(len(Y) - 1) if j not in platte]
        for j in frei:
            if j - 1 in frei:
                continue
            k = j
            while k + 1 in frei:
                k += 1
            g.scheibe_raum(w, S[0], S[-1], Y[j], Y[k + 1], d - .01 * (not lmlib.GROB), raum)
    if lmlib.GROB:
        for j, (u, v) in enumerate(zip(Y, Y[1:])):
            if j in platte:
                g.rect(w, S[0], S[-1], u, v, d, 'ZTafel', **N0)
            elif not ganz:
                g.scheibe_raum(w, S[0], S[-1], u, v, d, raum)
        if not lmlib.FLACH:
            for s in S:
                g.rect(w, s - .04, s + .04, Y[0], Y[-1], d + .02, mat, **N0)
        return
    ri = himmel(w)
    for j, (u, v) in enumerate(zip(Y, Y[1:])):
        for a, b in zip(S, S[1:]):
            q = (a + r, b - r, u + r, v - r)
            if j in platte:
                g.rect(w, *q, d - .01, 'ZTafel', **N0)
            elif j in klar:
                g.scheibe_klar(w, *q, d - .01, ri)
            elif not ganz:
                g.scheibe_raum(w, *q, d - .01, raum)
    for s in S:
        x = min(max(s, S[0] + r), S[-1] - r)
        kasten(g, w, x - r, x + r, Y[0], Y[-1], d - .06, d + vor, mat, 'flr')
    for y in Y:
        x = min(max(y, Y[0] + r), Y[-1] - r)
        kasten(g, w, S[0], S[-1], x - r, x + r, d - .06, d + vor - .012, mat, 'ftb')


def blechdach(g, w, s0, s1, d0, d1, y, mat, falz=.42):
    """flaches Blech mit Stehfalzen quer zur Front"""
    kasten(g, w, s0, s1, y - .10, y, d0, d1, mat, 'flrt')
    if lmlib.GROB:
        return
    n = max(2, int(round((s1 - s0) / falz)))
    for i in range(1, n):
        s = s0 + (s1 - s0) * i / n
        kasten(g, w, s - .010, s + .010, y, y + .028, d0, d1 - .04, mat, 'flrt')


def gaube(g, w, X, durch=True, hell=False, kappe=False):
    """Dachgaube bündig mit der Attika. durch: Das Glas läuft durch Attika und Brüstung bis auf das Gesims. hell: Gauben mit Aluminiumrahmen von 2014"""
    m, rm = ('ZZinkHell', 'ZAlu') if hell else ('ZZink', 'ZZink')
    d, r, o = -RUECK, .15, 26.47
    a, b = X[0], X[-1]
    Y = [20.02, 22.03, 22.90, 23.82, 25.55, 26.32] if durch else [22.92, 23.82, 25.55, 26.32]
    raster(g, w, X, Y, d - .02, (1, 4) if durch else (2,), 0, ganz=True)
    hinten = -(RAND + 4 * TRITT + .06)
    if lmlib.FLACH:
        g.rect(w, a - r, b + r, 26.3, o, d + .02, m, **N0)
        kasten(g, w, a - r, b + r, TOP, o, hinten, d, m, 'lrt')
        return
    kasten(g, w, a - r, b + r, TOP - .05, o - .02, hinten, d - .10, m, 'lr')          # Wangen
    if not lmlib.GROB:
        for i in range(1, 5):                                                        # Stehfalze der Wangen
            x = d - .10 + (hinten - d + .10) * i / 5
            for s0, s1 in ((a - r - .026, a - r), (b + r, b + r + .026)):
                kasten(g, w, s0, s1, 24.0, o - .1, x - .010, x + .010, m, 'flr')
                v = Wand([w.xz(s1, x - .01), w.xz(s0, x - .01)])
                g.rect(v, 0, v.L, 24.0, o - .1, 0, m, **N0)
    blechdach(g, w, a - r - .03, b + r + .03, hinten, d + .05, o + .03, m)
    for s0, s1 in ((a - r, a), (b, b + r)):                                          # Rahmen um die Front, steht vor dem Glas
        kasten(g, w, s0, s1, TOP - .02, 26.32, d - .12, d + .06, rm, 'flr')
    kasten(g, w, a - r, b + r, 26.32, o, d - .12, d + .06, rm, 'flrb')
    if lmlib.GROB:
        return
    st_leibung(g, w, a, b, Y[0], TOP, d - .10, d, 'lr')
    kasten(g, w, a, b, Y[0] - .03, Y[0] + .01, d - .10, d + .04, 'ZLeiste', 'ftb')
    for p, q in zip(X, X[1:]):                                                       # Absturzstangen vor den Flügeln
        if q - p > .7:
            for y in (24.12, 24.34) + ((20.32,) if durch else ()):
                rohr(g, w, p + .05, q - .05, y, d + .07, .011, 'ZEdelstahl', 5)
    if kappe:                                                                        # Westseite: runder Querstab vor der Brüstung
        rohr(g, w, a - .06, b + .06, 22.98, d + .12, .06, 'ZLeiste', 8)
        rohr(g, w, a - r - .06, b + r + .06, 26.42, d + .12, .06, 'ZLeiste', 8)


def attika(g, w, A, gauben, saat, s0=RUECK, s1=None):
    """zurückgesetztes Geschoss mit kleineren Fenstern, dunklem Band und Mauerkrone. gauben: Achse -> (durch, hell, Teilung)"""
    s1 = s1 or w.L - RUECK
    d = -RUECK
    ops, F = [], []
    for i, a in enumerate(A):
        G = gauben.get(i)
        if G and G[0]:
            ops.append((G[2][0], G[2][-1], ATTIKA[0], TOP))
            continue
        if G:
            ops.append((G[2][0], G[2][-1], 22.92, TOP))
        F += a
    ops += [(a, b, *ATTIKA) for a, b in F]
    wandflaeche(g, w, s1, A, ops, GESIMS[1], TOP, d, s0=s0)
    z = random.Random(saat)
    for a, b in F:
        fenster(g, w, a, b, *ATTIKA, d, z=z)
        if not lmlib.GROB:
            leiste(g, w, a - .012, b + .012, 22.44, d)
    x = s0                                                                           # Band und Krone laufen zwischen den Gauben
    for a, b in sorted((G[2][0], G[2][-1]) for G in gauben.values()) + [(s1, s1)]:
        if a - x > .02:
            if lmlib.GROB:
                g.rect(w, x, a, 22.83, 22.92, d + .02, 'ZLeiste', **N0)
                g.rect(w, x, a, TOP - .06, TOP, d + .02, 'ZLeiste', **N0)
            else:
                g.sweep('ZLeiste', [(x, d), (a, d)], [(0, 22.83), (.045, 22.83), (.055, 22.86), (.055, 22.90), (.04, 22.92), (0, 22.92)], w=w, smooth=False, caps=True, **N0)
                g.sweep('ZLeiste', [(x, d), (a, d)], [(0, TOP - .045), (.045, TOP - .045), (.045, TOP + .012), (-RAND + RUECK - .05, TOP + .035)], w=w, smooth=False, caps=True, **N0)
        x = max(x, b)
    for i, (durch, hell, X) in gauben.items():
        gaube(g, w, X, durch, hell, w is WW)


# ---------------------------------------------------------------- Kastenerker
def erker(g, w, X, D, Y, tafeln, unten, oben, saat, text=None):
    """gläserner Kasten vor der Wand mit Austritt und Geländer darauf"""
    a, b = X[0], X[-1]
    raster(g, w, X, Y, D, tafeln, 2, .030, vor=.03, ganz=True)
    for s, f in ((a, -1), (b, 1)):
        v = Wand([w.xz(s, 0), w.xz(s, D)] if f < 0 else [w.xz(s, D), w.xz(s, 0)])
        T = [0, v.L] if v.L < .9 else [0, v.L * .5, v.L]
        raster(g, v, T, Y, 0, tafeln, 2, .030, vor=.03, ganz=True)
    kasten(g, w, a - .04, b + .04, unten, Y[0], 0, D + .05, 'ZRahmen', 'flrb')
    kasten(g, w, a - .05, b + .05, oben - .05, oben, 0, D + .07, 'ZRahmen', 'flrtb')
    kasten(g, w, a - .01, b + .01, Y[-1], oben - .05, 0, D + .01, 'ZZinkHell', 'flr')  # helle Blechtafeln am oberen Rand
    if not lmlib.GROB:
        for x in X:
            q = min(max(x, a + .03), b - .03)
            kasten(g, w, q - .03, q + .03, Y[-1], oben - .05, D, D + .035, 'ZRahmen', 'flr')
    if text and not lmlib.GROB:
        schrift(g, w, (a + b) / 2, 4.54, .34, text, D + .055, 'ZSchrift', dick=.16)
    if lmlib.FLACH:
        return
    e, h = .18, 1.12                                                                 # Geländer lädt aus, die Enden sind nach außen gebogen
    H = [(a - e, .10), (a - e, D + e * .6), (b + e, D + e * .6), (b + e, .10)]
    Q = [(*w.xz(*p),) for p in H]
    zeilen = (h,) if lmlib.GROB else [.18 + (h - .18) * i / 7 for i in range(8)]
    for y in zeilen:
        g.tube('ZEdelstahl', [(x, oben + y, z) for x, z in Q], .022 if lmlib.GROB else .009 + .006 * (y == h), 5, **N0)
    pf = [(a - e, D * .5), (b + e, D * .5)] + [(a - e + (b - a + 2 * e) * i / max(2, round((b - a) / .75)), D + e * .6) for i in range(max(2, round((b - a) / .75)) + 1)]
    if not lmlib.GROB:
        for s, d in pf:
            x, z = w.xz(s, d)
            g.tube('ZEdelstahl', [(x, oben - .02, z), (x, oben + h, z)], .016, 5, **N0)


# ---------------------------------------------------------------- Läden
ARTEN = ['waren', 'mode', 'buch', 'cafe']


def laden(g, w, s0, s1, S, d, saat, text=None, tuer=None, art=None, oben=7.80, band=(4.45, 5.10), raum=True, unten=U, farbe='ZSchrift', kante=.85):
    """dunkel gerahmtes Schaufenster über zwei Geschosse: unten offener Verkaufsraum, Schildband, oben die Galerie. tuer: Nummer des Feldes"""
    Y = [unten, 3.25, band[0], band[1], 6.40, oben]
    z = random.Random(saat)
    art = art or z.choice(ARTEN)
    if lmlib.GROB:
        g.scheibe_raum(w, s0, s1, unten, band[0], d, 4)
        g.rect(w, s0, s1, *band, d + .02, 'ZTafel', **N0)
        g.scheibe_raum(w, s0, s1, band[1], oben, d, 4)
        return
    r = .036
    raster(g, w, S, Y, d, (2,), 4, r, klar=(0, 1) if raum else ())
    kasten(g, w, s0, s1, band[0], band[1], d, d + .075, 'ZTafel', 'flrtb')
    if raum:
        ladenraum(g, w, s0 + .02, s1 - .02, art, saat, unten, d - .07, 3.6, band[0])
        LAMPEN.append((f3(w, (s0 + s1) / 2, d - 1.5, 3.7), 150.0))
    if text:
        b = sum(ABC[c][0] + .24 for c in text) - .24
        h = min(.34, (s1 - s0) * .74 / b)
        schrift(g, w, (s0 + s1) / 2, (band[0] + band[1]) / 2 - h / 2, h, text, d + .095, farbe, dick=.17)
    if tuer is not None:
        a, b = S[tuer] + r, S[tuer + 1] - r
        kasten(g, w, a, b, unten, unten + .16, d - .03, d + .06, 'ZRahmen', 'ftb')    # Sockelprofil
        zwei = b - a > 1.3
        for x in ([(a + b) / 2] if zwei else []):
            kasten(g, w, x - .035, x + .035, unten, 3.25, d - .03, d + .06, 'ZRahmen', 'flr')
        for x in ([(a + b) / 2 - .12, (a + b) / 2 + .12] if zwei else [b - .12]):     # Stoßgriffe
            p = w.xz(x, d + .13)
            g.tube('ZEdelstahl', [(p[0], unten + .55, p[1]), (p[0], unten + 1.75, p[1])], .016, 7, **N0)
            for y in (unten + .7, unten + 1.6):
                q = w.xz(x, d + .04)
                g.tube('ZEdelstahl', [(q[0], y, q[1]), (p[0], y, p[1])], .009, 5, **N0)


def schaufenster(g, w, q, saat, text, tuer=False, tief=-.40, **k):
    """Laden in einer Wandöffnung von der Breite eines Fensterpaares"""
    a, b = q
    if not lmlib.FLACH:
        st_leibung(g, w, a, b, SO, LO, tief, 0, 'lrt')
        leibung(g, w, a, b, U - .2, SO, tief, .012, 'ZGranit', 'lr', **ST)
        wangen(g, w, a, b, U - 1, U, tief, .012, 'ZGranitBoden', 't', **ST)
    m = (a + b) / 2
    laden(g, w, a, b, [a, m, b], tief if not lmlib.FLACH else .03, saat, text, None if not tuer else 0 if saat % 2 else 1, oben=LO, **k)


# ---------------------------------------------------------------- Eingang der Nordfront mit Durchgang zum Hof
def eingang(g):
    w = WN
    a, b = 16.53, 24.27
    if lmlib.FLACH:
        g.rect(w, a, b, U, LO, .02, 'ZTafel', **N0)
        g.scheibe_raum(w, P0, P1, 4.95, 7.5, .04, 4)
        return
    links, rechts = [a, 17.40, 18.18, P0], [b, 23.45, 22.65, P1]
    T = [0, -.55, -1.10, -1.65, -2.0]
    for S, f in ((links, 'r'), (rechts, 'l')):                                       # drei Pfeilerstufen, dazwischen schmale Lichtschlitze
        for i in range(3):
            d0, d1 = T[i + 1], T[i]
            x, y = sorted((S[i], S[i + 1]))
            verfugt(g, lambda: g.rect(w, x, y, SO, LO, d0, 'ZStein', **ST), [x - 1, x, y, y + 1])
            g.rect(w, x, y, U - .2, SO, d0 + .012, 'ZGranit', **ST)
            verfugt(g, lambda: leibung(g, w, *((S[i], S[i] + 9) if f == 'r' else (S[i] - 9, S[i])), SO, LO, d0, d1, 'ZStein', 'l' if f == 'r' else 'r', **ST), du=.75)
            leibung(g, w, *((S[i], S[i] + 9) if f == 'r' else (S[i] - 9, S[i])), U - .2, SO, d0 + .012, d1 + .012, 'ZGranit', 'l' if f == 'r' else 'r', **ST)
            if not lmlib.GROB:                                                       # Lichtschlitz in der inneren Ecke, abgerundete Pfeilerkante
                q = 1 if f == 'r' else -1
                s0, s1 = sorted((S[i], S[i] + q * .13))
                kasten(g, w, s0, s1, U, LO, d0 - .02, d0 + .03, 'ZRahmen', 'flr')
                s0, s1 = sorted((S[i] + q * .02, S[i] + q * .11))
                g.scheibe_raum(w, s0, s1, U + .1, LO - .1, d0 + .035, 4)
                p = w.xz(S[i + 1] - q * .055, d0 - .045)
                g.lathe('ZRundstab', p, [(.075, SO), (.075, LO)], 12, **ST)
    leibung(g, w, P0, P1, U - .2, LO, T[4], T[3], 'ZRahmen', 'lr', **N0)
    f = lambda s, d, y: f3(w, s, d, y)
    for i, (S0, S1) in enumerate(zip([a] + links[1:], [b] + rechts[1:])):            # Decke und Boden der Nische
        d1, d0 = T[i], T[i + 1]
        g.poly('ZDecke', [f(S0, d1, LO), f(S1, d1, LO), f(S1, d0, LO), f(S0, d0, LO)], n=(0, -1, 0), **ST)
        g.poly('ZGranitBoden', [f(S0, d1, U), f(S1, d1, U), f(S1, d0, U), f(S0, d0, U)], n=(0, 1, 0), **ST)
    # Mittelfeld: Galerie, Hausnummer, Gitter
    d, yt = T[4] + .05, 3.95
    raster(g, w, [P0, (P0 + P1) / 2, P1], [4.92, 5.35, 6.05, 6.75, LO], d, (), 4)
    g.rect(w, P0, P1, yt, 4.92, d + .05, 'ZTafel', **N0)
    wangen(g, w, P0, P1, yt, yt + 1, d - .3, d + .05, 'ZTafel', 'b', **N0)
    if not lmlib.GROB:
        schrift(g, w, (P0 + P1) / 2, 4.32, .285, 'ALTMARKT 10', d + .10, 'ZNummer', dick=.17)
        for s, dd in ((17.1, -.3), (23.7, -.3), (18.05, -1.2), (22.75, -1.2), (P0 + .4, -1.7), (P1 - .4, -1.7)):
            p = w.xz(s, dd)
            g.lathe('ZLicht', p, [(0, LO - .012), (.085, LO - .010)], 14, **N0)
            g.lathe('ZEdelstahl', p, [(.085, LO - .016), (.110, LO - .014), (.110, LO)], 14, **N0)
        for s, dd in ((16.9, .12), (23.9, .12), (17.8, -.45), (23.0, -.45)):         # Bodenstrahler vor den Pfeilern
            p = w.xz(s, dd)
            g.lathe('ZLicht', p, [(.075, U + .012), (0, U + .014)], 12, **N0)
            g.lathe('ZEdelstahl', p, [(.105, U + .002), (.10, U + .012), (.075, U + .013)], 12, **N0)
        for s in (17.8, 23.0):
            LAMPEN.append((f3(w, s, -.75, LO - .5), 170.0))
        for s, q in ((P0 + .05, 1), (P1 - .05, -1)):                                 # offene Gitterflügel, nach innen geklappt
            o = np.array(w.xz(s, d - .1))
            t = -w.n[0] * math.cos(.18) + w.t[0] * q * math.sin(.18)
            e = o + t * 1.38
            v = Wand([tuple(o), tuple(e)] if q > 0 else [tuple(e), tuple(o)])
            for x0, x1 in ((0, .05), (v.L - .05, v.L)):
                kasten(g, v, x0, x1, U + .04, 3.7, -.025, .025, 'ZRahmen', 'flr')
            r = Wand([v.xz(v.L, -.025), v.xz(0, -.025)])
            for i in range(23):
                y = U + .06 + i * .127
                kasten(g, v, .05, v.L - .05, y, y + .05, -.02, .02, 'ZRahmen', 'ftb')
                g.rect(r, .05, v.L - .05, y, y + .05, -.005, 'ZRahmen', **N0)
    # Durchgang: Wände, Decke und Boden bis zum Lichthof
    tunnel(g, w, P0 + .02, P1 - .02, d, -14.8, yt, 3)


def tunnel(g, w, s0, s1, d0, d1, o, n):
    """Durchgang im Erdgeschoss mit Schaufenstern in den Seitenwänden, Blick entlang -d"""
    f = lambda s, d, y: f3(w, s, d, y)
    g.poly('ZGranitBoden', [f(s0, d0, U), f(s1, d0, U), f(s1, d1, U), f(s0, d1, U)], n=(0, 1, 0), **ST)
    g.poly('ZDecke', [f(s0, d0, o), f(s1, d0, o), f(s1, d1, o), f(s0, d1, o)], n=(0, -1, 0), **ST)
    for s, q in ((s0, 1), (s1, -1)):
        v = Wand([w.xz(s, d1), w.xz(s, d0)] if q > 0 else [w.xz(s, d0), w.xz(s, d1)])
        F = [(v.L * (i + .18) / n, v.L * (i + .82) / n) for i in range(n)]
        felder(g, v, 0, v.L, U - .2, o, [(a, b, U + .45, 3.35) for a, b in F], 0, 'ZPutzHell')
        for a, b in F:
            if lmlib.GROB:
                g.scheibe_raum(v, a, b, U + .45, 3.35, .01, 4)
                continue
            leibung(g, v, a, b, U + .45, 3.35, -.14, 0, 'ZPutzHell', 'lrtb', **ST)
            raster(g, v, [a, (a + b) / 2, b], [U + .45, 3.35], -.10, (), 4)
        if not lmlib.GROB:
            kasten(g, v, 0, v.L, U, U + .14, 0, .018, 'ZGranit', 'ft', **ST)
    if lmlib.GROB:
        return
    m = max(3, int(abs(d1 - d0) / 2.2))
    for i in range(m):
        d = d0 + (d1 - d0) * (i + .5) / m
        for s in (s0 + .55, s1 - .55):
            p = w.xz(s, d)
            g.lathe('ZLicht', p, [(0, o - .012), (.09, o - .010)], 12, **N0)
            g.lathe('ZEdelstahl', p, [(.09, o - .016), (.115, o - .014), (.115, o)], 12, **N0)
        if i % 2 == 0:
            LAMPEN.append((f3(w, (s0 + s1) / 2, d, o - .5), 110.0))


# ---------------------------------------------------------------- Fronten
GAUBEN_N = {2: (False, True, [8.40, 9.33, 9.77, 10.70]), 3: (False, True, [12.40, 13.35, 13.80, 14.72]), 4: (True, False, [16.48, 17.42]), 5: (True, False, [19.15, 20.10, 20.55, 21.50]),
            6: (True, False, [23.25, 24.20]), 7: (False, True, [25.92, 26.85, 27.30, 28.25]), 8: (False, True, [30.02, 30.95, 31.42, 32.35]), 10: (True, False, [39.20, 40.10, 41.02, 41.55, 42.45, 43.40])}


def nordfront(g):
    w = WN
    lad = [(4.40, 6.70), (8.40, 10.70), (12.40, 14.72), (25.92, 28.25), (30.02, 32.35), (34.63, 36.95)]
    unten = [(a, b, U, LO) for a, b in lad] + [(1.62, 2.98, U, 4.30), (16.53, 24.27, U, LO), (39.13, 43.25, U, 4.30), (45.45, 47.80, U, LO)]
    hauptwand(g, w, AN, unten, -.6, 11, zusatz=(16.53, 24.27))
    baender(g, w, 0, 1.27)
    baender(g, w, 3.32, 38.30)
    baender(g, w, 44.03, LN)
    if not lmlib.FLACH:                                                              # Gesims läuft hinter den Erkern durch
        for a, b in ((1.27, 3.32), (38.30, 44.03)):
            kasten(g, w, a, b, *GESIMS, 0, .07, 'ZLeiste', 'ftb')
    attika(g, w, AN, GAUBEN_N, 12)
    TX = ['BANK', 'BANK', 'BANK', 'KAFFEE', 'WEINE', 'TEE']
    for i, q in enumerate(lad):
        schaufenster(g, w, q, 21 + i, TX[i], tuer=i in (0, 2, 3, 5), art=['waren', 'buch', 'waren', 'cafe', 'cafe', 'waren'][i])
    eingang(g)
    if not lmlib.GROB:                                                               # Dehnfuge neben der neunten Achse
        kasten(g, w, 33.36, 33.39, SO, GESIMS[0], 0, .010, 'ZFuge', 'flr')
        kasten(g, w, 33.36, 33.39, GESIMS[1], TOP - .05, -RUECK, -RUECK + .010, 'ZFuge', 'flr')
    # Laden unter dem großen Erker, schmales Feld unter dem kleinen
    if not lmlib.FLACH:
        st_leibung(g, w, 39.13, 43.25, SO, 4.30, -.40, 0, 'lrt')
    d = -.40 if not lmlib.FLACH else .03
    raster(g, w, [39.13, 40.50, 41.88, 43.25], [U, 3.25, 4.30], d, (), 4, klar=(0, 1))
    if not lmlib.GROB:
        ladenraum(g, w, 39.15, 43.23, 'waren', 32, U, d - .07, 3.6, 4.30)
        LAMPEN.append((f3(w, 41.2, d - 1.4, 3.7), 190.0))
        wangen(g, w, 39.13, 43.25, U - 1, U, d, .012, 'ZGranitBoden', 't', **ST)
        st_leibung(g, w, 1.62, 2.98, SO, 4.30, -.34, 0, 'lrt')
    raster(g, w, [1.62, 2.30, 2.98], [U, 3.20, 4.30], -.34 if not lmlib.FLACH else .03, (), 4)
    erker(g, w, [38.30, 39.13, 40.05, 40.93, 41.42, 42.35, 43.25, 44.03], 1.55, [4.35, 5.05, 6.00, 7.88, 8.34, 8.66, 9.40, 11.46, 11.84, 12.18, 13.00, 14.96, 15.36], (0, 3, 4, 7, 8), 4.27, 15.90, 41, 'SCHMUCK UND UHREN')
    erker(g, w, [1.27, 1.87, 2.73, 3.32], .60, [4.40, 5.90, 8.00, 8.40, 8.75, 9.45, 11.50, 11.90, 12.25, 12.95, 15.00, 15.40], (2, 3, 6, 7), 4.30, 15.93, 42)
    # Durchgang an der Westecke in den Gang
    if not lmlib.FLACH:
        durchbruch(g, w, 45.45, 47.80)
    else:
        g.rect(w, 45.45, 47.80, U, LO, .01, 'ZTafel', **N0)


def durchbruch(g, w, a, b, dick=.60):
    """Öffnung vom Platz in den Gang samt Rückseite der Wand"""
    st_leibung(g, w, a, b, SO, LO, -dick, 0, 'lrt')
    leibung(g, w, a, b, U - .2, SO, -dick, .012, 'ZGranit', 'lr', **ST)
    v = Wand([w.xz(b + .6, -dick), w.xz(a - 1.5, -dick)])
    x0, x1 = .6, .6 + b - a
    verfugt(g, lambda: felder(g, v, 0, v.L, SO, LO, [(x0, x1, U, LO)], 0, 'ZStein'), [-1, 0, x0, x1, v.L, v.L + 1])
    felder(g, v, 0, v.L, U - .2, SO, [(x0, x1, U, LO)], .012, 'ZGranit')


def westfront(g):
    w = WW
    offen = [(a[0][0], a[-1][1]) for a in AW]
    hauptwand(g, w, AW, [(a, b, U, LO) for a, b in offen], -.6, 13)
    baender(g, w, 0, LW)
    attika(g, w, AW, {i: (True, False, XT(CW[i - 1])) for i in (1, 2, 4, 5, 7, 8)}, 14)
    t = .60
    if lmlib.FLACH:
        for a, b in offen:
            g.scheibe_raum(w, a, b, U, LO, .02, 4)
        return
    for a, b in offen:                                                               # Pfeilerseiten und Sturz
        st_leibung(g, w, a, b, SO, LO, -t, 0, 'lrt')
        leibung(g, w, a, b, U - .2, SO, -t, .012, 'ZGranit', 'lr', **ST)
    # Rückseiten der Pfeiler, Balken über den Öffnungen
    v = Wand([w.xz(LW - .6, -t), w.xz(.6, -t)])
    ops = sorted((LW - .6 - b, LW - .6 - a) for a, b in offen)
    verfugt(g, lambda: felder(g, v, 0, v.L, SO, LO, [(a, b, U, LO) for a, b in ops], 0, 'ZStein'), kanten(v.L, [[q] for q in ops]))
    felder(g, v, 0, v.L, U - .2, SO, [(a, b, U, LO) for a, b in ops], .012, 'ZGranit')
    # Decke, Boden
    f = lambda s, d, y: f3(w, s, d, y)
    g.poly('ZDecke', [f(.6, -t, LAUBE_O), f(LW - .6, -t, LAUBE_O), f(LW - .6, GANG, LAUBE_O), f(.6, GANG, LAUBE_O)], n=(0, -1, 0), **ST)
    g.rect(v, 0, v.L, LAUBE_O, LO, 0, 'ZDecke', **ST)
    n = 12
    for i in range(n):
        a, b = LW * i / n, LW * (i + 1) / n
        g.poly('ZGranitBoden', [f(a, .02, U), f(b, .02, U), f(b, GANG, U), f(a, GANG, U)], n=(0, 1, 0), **ST)
    g.rect(w, 0, LW, -.5, U, .02, 'ZGranitBoden', **ST)
    # Ladenfront hinter dem Gang: durchlaufend dunkel gerahmt
    X = [.6] + [(a + b) / 2 for a, b in zip([c for c in CW], CW[1:])] + [LW - .6]
    X = [.6, 3.40] + X[1:]
    F = list(zip(X, X[1:]))
    TX = ['SCHMUCK', 'UHREN', 'MODE', None, 'SCHUHE', 'REISEN', None, 'BÜCHER', 'KUNST', 'OPTIK']
    AR = ['waren', 'waren', 'mode', 'mode', 'waren', 'buch', 'mode', 'buch', 'waren', 'waren']
    for i, (a, b) in enumerate(F):
        m = (b - a) / 4
        S = [a, a + m, b - m, b] if b - a > 3 else [a, (a + b) / 2, b]
        laden(g, w, a + .04, b - .04, [a + .04] + S[1:-1] + [b - .04], GANG, 51 + i, TX[i], 1 if i in (1, 2, 4, 5, 7, 8) else None, AR[i], oben=LAUBE_O, band=(4.62, 5.20), raum=b - a > 2.0)
        if not lmlib.GROB:
            kasten(g, w, a - .05, a + .05, U, LAUBE_O, GANG - .05, GANG + .09, 'ZRahmen', 'flr')
    if lmlib.GROB:
        return
    for i, c in enumerate([2.08] + CW):                                              # runde Deckenleuchten
        for d in (-1.35, -2.75):
            p = w.xz(c, d)
            g.lathe('ZLicht', p, [(0, LAUBE_O - .012), (.10, LAUBE_O - .010)], 14, **N0)
            g.lathe('ZLeiste', p, [(.10, LAUBE_O - .020), (.135, LAUBE_O - .016), (.135, LAUBE_O)], 14, **N0)
        if i % 2:
            LAMPEN.append((f3(w, c, -2.0, LAUBE_O - .7), 190.0))


def ostfront(g):
    w = WE
    lad = [(a[0][0], a[1][1]) for a in AE]
    hauptwand(g, w, AE, [(a, b, U, LO) for a, b in lad], -.6, 15)
    baender(g, w, 0, LE)
    attika(g, w, AE, {i: (True, False, XT(CE[i])) for i in (1, 2, 4, 5, 7, 8)}, 16)
    TX = ['WEIN', None, 'REISEN', 'KUNST', None, 'TEE', 'MODE', None, 'BANK', 'BANK']
    for i, q in enumerate(lad):
        schaufenster(g, w, q, 71 + i, TX[i], tuer=i in (0, 3, 6, 9), art=['cafe', 'cafe', 'buch', 'waren', 'waren', 'waren', 'mode', 'mode', 'buch', 'waren'][i])


def suedfront(g):
    """über dem Südflügel zwei Fensterreihen; darunter nur die Teile, die man vom Gang und aus dem Durchgang sieht"""
    w = WS
    A = AS
    # Mündung des Gangs
    unten = [(.60, 3.66, U, LO), (S0, S1, U, 3.95)]
    hauptwand(g, w, A, unten, -.6, 17, reihen=[REIHEN[2]], zusatz=(.6, 3.66))
    baender(g, w, 0, 4.65)
    if not lmlib.GROB:
        g.sweep('ZLeiste', [(4.65, 0), (LS, 0)], [(0, GESIMS[0]), (.05, GESIMS[0]), (.075, GESIMS[0] + .03), (.075, GESIMS[1] - .02), (0, GESIMS[1])], w=w, smooth=False, **N0)
    attika(g, w, A, {i: (True, False, XT(CS[i])) for i in (0, 1, 7, 9)}, 18)
    if lmlib.FLACH:
        g.rect(w, .60, 3.66, U, LO, .01, 'ZTafel', **N0)
        return
    st_leibung(g, w, .60, 3.66, SO, LO, -.6, 0, 'lrt')
    leibung(g, w, .60, 3.66, U - .2, SO, -.6, .012, 'ZGranit', 'lr', **ST)
    v = Wand([w.xz(3.66, -.6), w.xz(.0, -.6)])
    verfugt(g, lambda: felder(g, v, 0, 3.66, SO, LO, [(0, 3.06, U, LO)], 0, 'ZStein'), [-1, 0, 3.06, 3.66, 5])


# ---------------------------------------------------------------- niedriger Südflügel
def abstand_s(s):
    """Tiefe des Südflügels: Abstand von seiner Front bis knapp vor die Südwand des Hauptbaus"""
    p = np.array(KS.xz(s, 0.0))
    n = WS.n[0]
    return float(((p - np.array(SW)) @ n) / (KS.n[0] @ n)) - .03


def suedfluegel(g):
    w = KS
    L = w.L
    f = lambda s, d, y: f3(w, s, d, y)
    offen = [3, 4, 5, 6]                                                              # Gang zum Hofdurchgang
    unten = [(c - 1.165, c + 1.165, U, LO) for c in CK]
    hauptwand(g, w, AK, unten, -.6, 19, reihen=REIHEN[:2], oben=KT)
    baender(g, w, 0, L, False)
    v = KO
    c = 3.55
    hauptwand(g, v, [paar(c)], [(c - 1.165, c + 1.165, U, LO)], -.6, 20, reihen=REIHEN[:2], oben=KT)
    baender(g, v, 0, v.L, False)
    schaufenster(g, v, (c - 1.165, c + 1.165), 91, 'WEIN', art='cafe')
    TX = [None, 'BLUMEN', 'TEE', '', '', '', '', 'KAFFEE', None, 'REISEN', 'WEIN']
    for i, c in enumerate(CK):
        a, b = c - 1.165, c + 1.165
        if i not in offen:
            schaufenster(g, w, (a, b), 92 + i, TX[i], tuer=i in (2, 8, 10), raum=i > 6, art=['cafe', 'waren'][i % 2])
        elif lmlib.FLACH:
            g.rect(w, a, b, U, LO, .01, 'ZTafel', **N0)
        else:
            st_leibung(g, w, a, b, SO, LO, -.6, 0, 'lrt')
            leibung(g, w, a, b, U - .2, SO, -.6, .012, 'ZGranit', 'lr', **ST)
    # Krone, Dach
    for q, l in ((w, L), (v, v.L)):
        if lmlib.GROB:
            g.rect(q, 0, l, KT - .08, KT, .02, 'ZLeiste', **N0)
        else:
            g.sweep('ZLeiste', [(0, 0), (l, 0)], [(0, KT - .05), (.045, KT - .05), (.045, KT + .01), (-.42, KT + .03), (-.42, KT - .05)], w=q, smooth=False, caps=True, **N0)
            r = Wand([q.xz(l, -.40), q.xz(0, -.40)])
            g.rect(r, 0, r.L, KD - .1, KT, 0, 'ZBahn', **ST)
    ring = [K0, K1, K2, SE, WS.xz(4.6)]
    g.poly('ZKies', [(x, KD, z) for x, z in ring], n=(0, 1, 0), **ST)
    if lmlib.FLACH:
        return
    for s in (26.0, 32.0, 38.0):                                                     # Lichtkuppeln auf dem Kiesdach
        kasten(g, w, s, s + 1.3, KD, KD + .30, -3.6, -2.3, 'ZPutzHell', 'flrt')
        r = Wand([w.xz(s + 1.3, -3.6), w.xz(s, -3.6)])
        g.rect(r, 0, 1.3, KD, KD + .30, 0, 'ZPutzHell', **N0)
        g.rect(Wand([w.xz(s + .05, -2.35), w.xz(s + 1.25, -2.35)]), 0, 1.2, KD + .30, KD + .34, 0, 'ZDachglas', **N0)
        g.poly('ZDachglas', [f(s + .05, -2.35, KD + .34), f(s + 1.25, -2.35, KD + .34), f(s + 1.25, -3.55, KD + .34), f(s + .05, -3.55, KD + .34)], n=(0, 1, 0), **N0)
    # Gang: Decke, Boden, Rückwand mit Schaufenstern und Durchgang zum Hof
    a, b = 13.0 - .45, 27.50 + .45
    tiefe = abstand_s
    T = [(a, -.6), (b, -.6), (b, -tiefe(b)), (a, -tiefe(a))]
    g.poly('ZDecke', [f(s, d, LAUBE_O) for s, d in T], n=(0, -1, 0), **ST)
    T[0], T[1] = (a, .02), (b, .02)
    g.poly('ZGranitBoden', [f(s, d, U) for s, d in T], n=(0, 1, 0), **ST)
    r = Wand([w.xz(b, -.6), w.xz(a, -.6)])
    ops = sorted((b - CK[i] - 1.165, b - CK[i] + 1.165, U, LO) for i in offen)
    verfugt(g, lambda: felder(g, r, 0, r.L, SO, LAUBE_O, ops, 0, 'ZStein'), kanten(r.L, [[(p, q)] for p, q, _, _ in ops]))
    felder(g, r, 0, r.L, U - .2, SO, [(p, q, U, LO) for p, q, _, _ in ops], .012, 'ZGranit')
    for s, k in ((a, 1), (b, -1)):
        q = Wand([w.xz(s, -tiefe(s)), w.xz(s, -.6)] if k > 0 else [w.xz(s, -.6), w.xz(s, -tiefe(s))])
        g.rect(q, 0, q.L, U - .2, LAUBE_O, 0, 'ZPutzHell', **ST)
    z = Wand([w.xz(a, -tiefe(a)), w.xz(b, -tiefe(b))])
    o0, o1 = ((np.array(P(u, LW)) - z.xz(0)) @ z.t[0] for u in (S0, S1))              # Mündung des Hofdurchgangs
    F = [(1.0, 5.2), (o0, o1), (o1 + .6, z.L - .15)]
    felder(g, z, 0, z.L, U - .2, LAUBE_O, [(p, q, U, 3.95 if i == 1 else 6.9) for i, (p, q) in enumerate(F)], 0, 'ZPutzHell')
    for i in (0, 2):
        p, q = F[i]
        if q - p > .8:
            raster(g, z, [p, (p + q) / 2, q], [U, 3.25, 4.45, 5.10, 6.9], .02, (2,), 4)
    if not lmlib.GROB:
        for i in offen:
            p = w.xz(CK[i], -(.6 + tiefe(CK[i])) / 2)
            g.lathe('ZLicht', p, [(0, LAUBE_O - .012), (.10, LAUBE_O - .010)], 14, **N0)
            g.lathe('ZLeiste', p, [(.10, LAUBE_O - .020), (.135, LAUBE_O - .016), (.135, LAUBE_O)], 14, **N0)
        LAMPEN.append((f3(w, 20.2, -2.0, LAUBE_O - .7), 180.0))


# ---------------------------------------------------------------- Dach
def ringe(k):
    return versatz(ECKEN, RAND + TRITT * (k - 1))


def dach(g):
    """Ziegelstufen: jede Stufe drei Reihen vorgehängter Ziegelplatten, darüber begehbar gefliest"""
    if lmlib.FLACH:
        ringflaeche(g, 'ZZiegel', versatz(ECKEN, RAND - .2), ringe(10), 23.55, FLACH_Y, **ST)
    else:
        for k in range(1, 11):
            A, B = ringe(k), ringe(k + 1)
            y0, y1 = 23.57 + STUFE * (k - 1), 23.57 + STUFE * k
            if k == 1:
                y0 -= .06
            for i in range(4):
                j = (i + 1) % 4
                v = Wand([A[i], A[j]])
                g.rect(v, 0, v.L, y0, y1, 0, 'ZZiegel', uvo=(0, -y0 + (.06 if k == 1 else 0)), **ST)
            if k < 10:
                ringflaeche(g, 'ZZiegelBoden', A, B, y1, y1, **ST)
    # begehbare Fläche mit Lichthof und Turmstreifen
    O = [(18.6, 12.9), (33.3, 12.9), (33.3, 17.5), (36.8, 17.5), (36.8, 28.0), (33.3, 28.0), (33.3, 32.0), (18.6, 32.0), (18.6, 28.0), (13.5, 28.0), (13.5, 17.5), (18.6, 17.5)]
    R = ringe(10)
    P_ = mit_loechern(R, [[P(*q) for q in O]])
    g.poly('ZZiegelBoden', [(x, FLACH_Y, z) for x, z in P_], n=(0, 1, 0), **ST)
    # Turmstreifen im Westen: drei weitere Stufen auf allen vier Seiten, auch nach Osten zur Dachfläche hin
    for k in ((11, 12, 13) if not lmlib.FLACH else (12,)):
        e = RAND + TRITT * (k - 1)
        y0, y1 = 23.57 + STUFE * (k - 1), 23.57 + STUFE * k
        if lmlib.FLACH:
            y0, y1 = FLACH_Y, TURM_Y
        o = TURM_O - TRITT * (k - 11)
        q = [(o, e), (e, e), (e, LW - e), (o, LW - e)]
        for i in range(4):
            v = Wand([P(*q[i]), P(*q[(i + 1) % 4])])
            g.rect(v, 0, v.L, y0, y1, 0, 'ZZiegel', uvo=(0, -y0), **ST)
        g.poly('ZZiegelBoden', [P3(u, y1, v) for u, v in q], n=(0, 1, 0), **ST)
    lichthof(g, O)
    if lmlib.FLACH:
        return
    # Dachfenster auf dem Turmstreifen und auf der Fläche
    for u, v, b, t, y in ((7.9, 10.0, 1.1, 2.6, TURM_Y), (7.9, 14.6, 1.1, 2.6, TURM_Y), (7.9, 26.0, 1.1, 2.2, TURM_Y), (7.9, 30.4, 1.1, 2.2, TURM_Y), (22.0, 7.4, 1.5, 1.1, FLACH_Y), (41.5, 24.5, 1.1, 2.0, FLACH_Y)):
        q = [(u - b / 2, v + t / 2), (u + b / 2, v + t / 2), (u + b / 2, v - t / 2), (u - b / 2, v - t / 2)]
        for i in range(4):
            w = Wand([P(*q[i]), P(*q[(i + 1) % 4])])
            g.rect(w, 0, w.L, y, y + .16, 0, 'ZAlu', **N0)
        g.poly('ZAlu', [P3(a, y + .16, c) for a, c in q], n=(0, 1, 0), **N0)
        g.poly('ZDachglas', [P3(u + (a - u) * .86, y + .17, v + (c - v) * .92) for a, c in q], n=(0, 1, 0), **N0)
    # Entlüfter auf der Nordostecke, Blitzschutzstangen
    if not lmlib.GROB:
        x, z = P(39.4, 11.2)
        g.lathe('ZAlu', (x, z), [(.22, 30.2), (.22, 30.95), (.34, 31.0), (.34, 31.25), (0, 31.35)], 14, **N0)
        for u, v, y in ((6.4, 6.4, TURM_Y), (6.4, 35.4, TURM_Y), (44.0, 5.1, FLACH_Y), (44.0, 36.8, FLACH_Y), (26.0, 5.1, FLACH_Y)):
            x, z = P(u, v)
            g.tube('ZEdelstahl', [(x, y, z), (x, y + 1.1, z)], .012, 5, **N0)


def lichthof(g, O):
    """kreuzförmiger Hof: weiße Putzwände mit Fensterreihen, vier Eckkästen mit Pappdach, Absätze in 24 und 10 m Höhe"""
    N = [(18.6, 14.8), (33.3, 14.8), (33.3, 17.5), (35.2, 17.5), (35.2, 28.0), (33.3, 28.0), (33.3, 30.2), (18.6, 30.2), (18.6, 28.0), (16.5, 28.0), (16.5, 17.5), (18.6, 17.5)]
    B = [(18.6, 14.8), (33.3, 14.8), (33.3, 30.2), (18.6, 30.2)]
    ho = 30.20

    def wand(p, q, y0, y1, reihen, tor=()):
        w = Wand([P(*p), P(*q)])
        n = int(w.L / 3.4)
        F = [] if n < 1 or w.L < 4 else [(w.L * (i + .5) / n - 1.0, w.L * (i + .5) / n + 1.0) for i in range(n)]
        R = [(u, o) for u, o in reihen if u > y0 and o < y1]
        if lmlib.FLACH:
            g.rect(w, 0, w.L, y0, y1, 0, 'ZPutzHof', **ST)
            return
        felder(g, w, 0, w.L, y0, y1, [(a, b, u, o) for a, b in F for u, o in R] + [(*x, U, 3.95) for x in tor], 0, 'ZPutzHof')
        for a, b in F:
            for u, o in R:
                if lmlib.GROB:
                    g.scheibe_raum(w, a, b, u, o, .01, 0)
                    continue
                leibung(g, w, a, b, u, o, -.16, 0, 'ZPutzHof', 'lrtb', **ST)
                raster(g, w, [a, (a + b) / 2, b], [u, o], -.12, (), 0)
    H = REIHEN + [(5.9, 7.9), ATTIKA]
    for i in range(12):
        wand(O[i], O[(i + 1) % 12], 24.0, ho if i in (1, 2, 4, 5, 7, 8, 10, 11) else FLACH_Y, [(24.9, 27.2)])
        wand(N[i], N[(i + 1) % 12], 10.0 if i in (1, 2, 3, 4, 5, 7, 8, 9, 10, 11) else U, 24.0, H, {0: [(LN - P1 - 18.6, LN - P0 - 18.6)], 6: [(33.3 - S1, 33.3 - S0)]}.get(i, ()))
    for i in (1, 3):
        w = Wand([P(*B[i]), P(*B[(i + 1) % 4])])
        g.rect(w, 0, w.L, U - .2, 10.0, 0, 'ZPutzHof', **ST)
    for u0, u1, v0, v1 in ((18.6, 33.3, 12.9, 14.8), (18.6, 33.3, 30.2, 32.0), (13.5, 16.5, 17.5, 28.0), (35.2, 36.8, 17.5, 28.0)):
        g.poly('ZBahn', [P3(a, 24.0, c) for a, c in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], n=(0, 1, 0), **ST)
    for u0, u1 in ((16.5, 18.6), (33.3, 35.2)):
        g.poly('ZBahn', [P3(a, 10.0, c) for a, c in ((u0, 17.5), (u1, 17.5), (u1, 28.0), (u0, 28.0))], n=(0, 1, 0), **ST)
    g.poly('ZGranitBoden', [P3(a, U, c) for a, c in B], n=(0, 1, 0), **ST)
    # Eckkästen
    for u0, u1, v0, v1 in ((KASTEN_W, 18.6, 10.0, 17.5), (33.3, 40.4, 10.0, 17.5), (KASTEN_W + .7, 18.6, 28.0, 35.2), (33.3, 40.4, 28.0, 35.2)):
        q = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]
        for i in range(4):
            w = Wand([P(*q[i]), P(*q[(i + 1) % 4])])
            g.rect(w, 0, w.L, FLACH_Y, ho, 0, 'ZZink', **ST)
            if not lmlib.GROB:
                g.sweep('ZAlu', [(0, 0), (w.L, 0)], [(0, ho - .10), (.03, ho - .10), (.03, ho + .04), (-.12, ho + .04), (-.12, ho)], w=w, smooth=False, **N0)
        g.poly('ZBahn', [P3(a, ho, c) for a, c in q], n=(0, 1, 0), **ST)


def boden_decken(g):
    """Attikarinne hinter dem Gesims und Rand hinter der Mauerkrone"""
    ringflaeche(g, 'ZBahn', versatz(ECKEN, 0), versatz(ECKEN, RUECK + .02), GESIMS[1] - .005, GESIMS[1] - .005, **ST)
    ringflaeche(g, 'ZBahn', versatz(ECKEN, RUECK), versatz(ECKEN, RAND + .1), TOP + .02, TOP + .02, **ST)


# ---------------------------------------------------------------- Kollision
def kollision(g):
    k = lambda u0, u1, v0, v1, y0, y1: g.kol([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], y0, y1)
    n0, n1, d0, d1 = LN - 24.27, LN - 16.53, LN - P1, LN - P0
    for a, b in [(0, 1.62)] + list(zip([a[-1][1] for a in AW], [a[0][0] for a in AW[1:]])) + [(AW[-1][-1][1], LW)]:
        k(0, .6, a, b, -.6, LO)
    k(3.79, n0, 0, 14.8, -.6, LO)
    k(1.44, 1.45, 0, .6, -.6, LO)
    k(n1, LN, 0, 14.8, -.6, LO)
    k(n0, d0, 1.7, 14.8, -.6, LO)
    k(d1, n1, 1.7, 14.8, -.6, LO)
    k(-GANG, 18.6, 14.8, 30.2, -.6, LO)
    k(33.3, LN, 14.8, 30.2, -.6, LO)
    k(-GANG, S0, 30.2, LW, -.6, LO)
    k(S1, LN, 30.2, LW, -.6, LO)
    k(d0, d1, 2.0, 14.8, 3.95, LO)
    k(S0, S1, 30.2, LW, 3.95, LO)
    for u0, u1, v0, v1 in ((0, LN, 0, 14.8), (0, 18.6, 14.8, 30.2), (33.3, LN, 14.8, 30.2), (0, LN, 30.2, LW)):
        k(u0, u1, v0, v1, LO, TOP)
    for e, y0, y1 in ((2.4, TOP, 26.0), (4.8, 26.0, FLACH_Y)):
        for u0, u1, v0, v1 in ((e, LN - e, e, 14.8), (e, 18.6, 14.8, 30.2), (33.3, LN - e, 14.8, 30.2), (e, LN - e, 30.2, LW - e)):
            k(u0, u1, v0, v1, y0, y1)
    k(5.7, TURM_O - TRITT, 5.7, LW - 5.7, FLACH_Y, TURM_Y)
    # Erker
    for a, b, d, y0, y1 in ((38.3, 44.03, 1.58, 4.27, 15.9), (1.27, 3.32, .63, 4.3, 15.93)):
        g.kol([WN.xz(a, d), WN.xz(b, d), WN.xz(b, 0), WN.xz(a, 0)], y0, y1)
    # Südflügel
    w = KS
    t = lambda s: -abstand_s(s)
    q = lambda a, b, y0, y1: g.kol([w.xz(a, 0), w.xz(b, 0), w.xz(b, t(b)), w.xz(a, t(a))], y0, y1)
    q(0, 12.55, -.6, KT)
    q(27.95, w.L, -.6, KT)
    q(12.55, 27.95, LAUBE_O, KT)
    for a, b in ((12.55, CK[3] - 1.165), (CK[3] + 1.165, CK[4] - 1.165), (CK[4] + 1.165, CK[5] - 1.165), (CK[5] + 1.165, CK[6] - 1.165), (CK[6] + 1.165, 27.95)):
        g.kol([w.xz(a, 0), w.xz(b, 0), w.xz(b, -.6), w.xz(a, -.6)], -.6, LAUBE_O)


def bau():
    g = Geo()
    LAMPEN.clear()
    nordfront(g)
    westfront(g)
    ostfront(g)
    suedfront(g)
    suedfluegel(g)
    boden_decken(g)
    dach(g)
    if not lmlib.FLACH:
        tunnel(g, Wand([P(LN, 30.2), P(0, 30.2)]), LN - S1, LN - S0, 0, -(LW - 30.2) - .1, 3.95, 3)
    kollision(g)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
