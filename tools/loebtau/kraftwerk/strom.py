"""Kraftwerk Mitte, Nordostseite: Stromwerk mit Trafovorbauten, Schlitzturm, Schaltanlage und Trafohalle.

Maße: Umrisse aus LoD2, Dächer und Vorbauten aus dem Laserscan (der nördliche Vorbau des Stromwerks, beide Vorbauten der Schaltanlage und die
Zellen vor der Trafohalle stehen nicht im LoD2 oder dort falsch hoch). Fassaden aus vier Fotos: Stromwerk von Südwesten 2008 (unverhüllt),
Kreuzung und Nordseite der Schaltanlage 2026 (Stromwerk eingerüstet), Südseite der Schaltanlage hinter der Villa um 2020, Trafohalle aus der
Broschüre des Geländes 2020.
Angenommen: Nordwand des Stromwerks wie die Südwand, Fenster im nördlichen Vorbau wie im südlichen, die 2008 weiß verschlossenen Trafotore als
graue Stahltore. Die Ostfront der Schaltanlage zum Wettiner Platz ist auf keinem Foto zu sehen und bleibt deshalb geschlossen.
Schriften und Wandbild fehlen mit Absicht.

Netz: s läuft entlang der Südwand des Stromwerks von der Könneritzstraße nach Osten, q quer dazu nach Süden, Nullpunkt an der Südwestecke.
"""
import kwlib
from kwlib import *
from mitte import fen, sims, traufe, rohr

MITTE = (-520.0, -362.0)
INFO = dict(file='strom.glb', x=MITTE[0], y=0.0, z=MITTE[1], yaw=0, boden=-1.6, ao_weite=6.0, zelle=60.0, teilhoehe=400.0, notes='Kraftwerk Mitte, Stromwerk, Schaltanlage, Trafohalle')
NULL, U = (-565.5, -377.7), (.89723, .44156)
ERDE = -2.4
Z, B_, G = 'KZiegelM', 'KKlinkerB', 'KRahmenG'


def Q(s, q):
    return (NULL[0] + U[0] * s - U[1] * q, NULL[1] + U[1] * s + U[0] * q)


def W(*P):
    return wand(*(Q(*p) for p in P))


def P3(s, y, q):
    x, z = punkt(Q(s, q))
    return (x, y, z)


def flachdach(g, P, y, mat='KDach'):
    g.poly(mat, [P3(s, y, q) for s, q in P], n=(0, 1, 0), **N0)


def kappe(g, w, s0, s1, y, d=.14):
    """dunkle Rollschicht und Blechkante als oberer Abschluss, dahinter die Rückseite der Brüstung"""
    g.box(w, s0, s1, y - .36, y - .12, 0, .05, B_, faces='flrtb', **N0)
    quader(g, w, s0, s1, y - .12, y + .04, -.32, d, 'KBlechG')


def sockel(g, w, s0, s1, y1, frei=()):
    """dunkler Klinkersockel mit vorstehenden Lagen, unterbrochen von den Toren (Kante links, Kante rechts)"""
    x = s0
    for a, b in sorted(frei) + [(s1, s1)]:
        if a > x:
            g.box(w, x, a, ERDE, y1, 0, .07, B_, faces='flrt', **N0)
            if not lmlib.GROB:
                for y in np.arange(y1 - .22, -1.6, -.44):
                    g.box(w, x, a, y, y + .15, .07, .10, B_, faces='flrtb', **N0)
        x = max(x, b)


def band(g, w, C, b, y0, y1, dep=.30, sprossen=5, sturz=True):
    """Fensterband: schmale Fenster zwischen Klinkerpfeilern, durchlaufender dunkler Sturz und Sohlbank"""
    O = [fen(g, w, c, b, y0, y1, cols=1, rows=sprossen, dep=dep, mat=Z, holz=G) for c in C]
    if sturz and len(C):
        a, e = min(C) - b / 2 - .30, max(C) + b / 2 + .30
        g.box(w, a, e, y1 + .02, y1 + .25, 0, .035, B_, faces='flrtb', **N0)
        g.box(w, a, e, y0 - .16, y0 - .02, 0, .05, B_, faces='flrtb', **N0)
    return O


def rauten(g, w, c, y, n=4, t=.17):
    """Dreieck aus vorstehenden Klinkerköpfen über den kleinen Trafotoren"""
    if lmlib.GROB:
        return
    for k in range(n):
        for i in range(n - k):
            m = c + (i - (n - k - 1) / 2) * t
            g.box(w, m - .055, m + .055, y + k * t, y + k * t + .10, 0, .05, B_, faces='flrtb', **N0)


# ---------------------------------------------------------------- Stromwerk
KRONE, VOR_S, VOR_N = 12.75, 8.05, 6.75
FENSTER = [3.96 + 1.45 * i for i in range(26)]


def stromwerk(g):
    # Westfront zur Könneritzstraße: neun Schlitze über fast die ganze Höhe
    w = W((2.05, -19.84), (0, 0))
    O = [fen(g, w, w.L / 2 + 1.52 * (i - 4), .86, 1.55, 10.1, cols=1, rows=16, dep=.26, mat=Z, holz=G) for i in range(9)]
    g.panel(w, 0, w.L, ERDE, KRONE, O, 0, Z, **N0)
    sockel(g, w, 0, w.L, 1.5)
    kappe(g, w, 0, w.L, KRONE)
    # Südwand mit Fensterband und Einfahrt
    s = W((0, 0), (44, 0))
    ein = loch(2.6, 6.2, ERDE, 3.6, tief=False)
    g.panel(s, 0, s.L, ERDE, KRONE, band(g, s, FENSTER, .58, 8.42, 10.08) + [ein], 0, Z, **N0)
    tor(g, s, 2.6, 6.2, ERDE, 3.6, 'KTorG', t=.35)
    if not lmlib.FLACH:
        for a, b in ((2.6, 3.15), (5.65, 6.2)):                          # abgeschrägte obere Torecken
            y = np.array([2.2, 3.6]) if a < 4 else np.array([3.6, 2.2])
            g.between(s, np.array([a, b]), y, np.full(2, 3.6), -.02, B_, **N0)
    for a, b, u, o, d in ((2.05, 6.75, 3.6, 4.05, .12), (2.05, 2.6, ERDE, 3.6, .10), (6.2, 6.75, ERDE, 3.6, .10), (1.7, 2.05, 1.85, 2.35, .10), (6.75, 7.1, 1.85, 2.35, .10)):
        g.box(s, a, b, u, o, 0, d, B_, faces='flrtb', **N0)
    sockel(g, s, 0, 8.19, 1.4, [(2.05, 6.75)])
    kappe(g, s, 0, s.L, KRONE)
    rohr(g, s, .45, KRONE - .1)
    leiter(g, s, 10.3, VOR_S, KRONE + .9, korb=False)
    n = W((44, -20), (2.05, -19.9))
    g.panel(n, 0, n.L, ERDE, KRONE, band(g, n, [44 - c for c in FENSTER], .58, 8.42, 10.08), 0, Z, **N0)
    sockel(g, n, 35.8, n.L, 1.5)
    kappe(g, n, 0, n.L, KRONE)
    rohr(g, n, n.L - .45, KRONE - .1)
    # Dach steigt nach dem Scan zur Mitte hin um etwa 0,7 m
    m = -10.0
    g.dach('KDach', [P3(0.2, KRONE - .1, -.3), P3(44, KRONE - .1, -.3), P3(44, 13.45, m), P3(1.2, 13.0, m)], **N0)
    g.dach('KDach', [P3(1.2, 13.0, m), P3(44, 13.45, m), P3(44, KRONE - .1, -19.7), P3(2.2, KRONE - .1, -19.6)], **N0)
    # südlicher Trafovorbau
    v = W((8.19, 0), (8.19, 6))
    g.panel(v, 0, v.L, ERDE, VOR_S, band(g, v, [1.02, 2.62], .72, 4.45, 6.0, dep=.25, sturz=False), 0, Z, **N0)
    for c in (1.02, 2.62):
        for a, b, u, o in ((c - .5, c - .36, 4.3, 6.2), (c + .36, c + .5, 4.3, 6.2), (c - .5, c + .5, 6.0, 6.22), (c - .5, c + .5, 4.28, 4.45)):
            g.box(v, a, b, u, o, 0, .04, B_, faces='flrtb', **N0)
    sockel(g, v, 0, v.L, 1.4)
    kappe(g, v, 0, v.L, VOR_S)
    rohr(g, v, 5.2, VOR_S - .1)
    v = W((8.19, 6), (43.96, 6))
    klein = [(1.05, 2.48), (3.05, 4.49), (5.03, 6.44), (11.02, 12.48)] + [(21.15 + 2.03 * i, 22.60 + 2.03 * i) for i in range(7)]
    gross = [(7.41, 10.13), (13.40, 16.19), (17.39, 20.23)]
    T = [(a, b, 2.0) for a, b in klein] + [(a, b, 3.02) for a, b in gross]
    g.panel(v, 0, v.L, ERDE, VOR_S, band(g, v, [17.88 + 2.015 * (i - 8) for i in range(17)], .62, 4.40, 5.98, dep=.27) + [loch(a, b, ERDE, o, tief=False) for a, b, o in T], 0, Z, **N0)
    for a, b, o in T:
        tor(g, v, a, b, ERDE, o, 'KTorG', t=.20)
    for a, b, o in ((.53, 6.65, 2.0), (6.65, 10.85, 3.02), (10.85, 12.69, 2.0), (12.69, 21.0, 3.02), (21.0, 35.5, 2.0)):       # dunkle Rahmen der Torgruppen
        g.box(v, a, b, o, o + .28, 0, .10, B_, faces='flrtb', **N0)
    x = .53
    for a, b, o in sorted(T):
        g.box(v, x, a, ERDE, o, 0, .06, B_, faces='flrt', **N0)
        x = b
    g.box(v, x, 35.5, ERDE, 2.0, 0, .06, B_, faces='flrt', **N0)
    for a, b in klein:
        rauten(g, v, (a + b) / 2, 2.42)
    kappe(g, v, 0, v.L, VOR_S)
    e = W((43.96, 6), (43.96, 2.2))
    g.rect(e, 0, e.L, ERDE, VOR_S, 0, Z, **N0)
    kappe(g, e, 0, e.L, VOR_S)
    flachdach(g, [(8.19, 0), (8.19, 6), (43.96, 6), (43.96, 0)], VOR_S - .1)
    for a in (22.3, 26.6):                                                # zwei Lüfteraufbauten
        block(g, [(a, 1.0), (a, 3.6), (a + 2.5, 3.6), (a + 2.5, 1.0)], VOR_S - .1, 8.95, 'KLamelleT', 'KDunkel')
        block(g, [(a - .25, .75), (a - .25, 3.85), (a + 2.75, 3.85), (a + 2.75, .75)], 8.95, 9.2, 'KDunkel', 'KDunkel', unten=True)
    # nördlicher Vorbau zur Straße
    v = W((44, -26.2), (8.2, -26.3))
    g.panel(v, 0, v.L, ERDE, VOR_N, band(g, v, [17.88 + 2.015 * (i - 8) for i in range(17)], .62, 3.6, 5.18, dep=.27), 0, Z, **N0)
    sockel(g, v, 0, v.L, 1.2)
    kappe(g, v, 0, v.L, VOR_N)
    for a, b in (((8.2, -26.3), (8.2, -19.9)), ((44, -20.9), (44, -26.2))):
        w = W(a, b)
        g.rect(w, 0, w.L, ERDE, VOR_N, 0, Z, **N0)
        sockel(g, w, 0, w.L, 1.2)
        kappe(g, w, 0, w.L, VOR_N)
    flachdach(g, [(8.2, -19.9), (44, -20), (44, -26.2), (8.2, -26.3)], VOR_N - .1)
    # niedriger Klinkeranbau in der Ecke zur Kreuzung mit zwei Abluftrohren
    P = [(3.0, -19.9), (8.2, -19.9), (8.2, -25.6), (3.0, -25.6)]
    block(g, P, ERDE, 1.05, B_, 'KDach')
    for s_, q_, r, y in ((5.0, -22.6, .26, 2.6), (7.2, -21.6, .18, 2.3)):
        c = punkt(Q(s_, q_))
        g.lathe('KStahl', c, [(r, 1.05), (r, y), (r * 1.25, y + .02), (r * 1.25, y + .14), (0, y + .2)], 12, **N0)
    if not lmlib.GROB:
        g.kol([punkt(Q(*p)) for p in ((0, 0), (44, 0), (44, -20), (2.05, -19.84))], ERDE, KRONE)
        g.kol([punkt(Q(*p)) for p in ((8.19, 0), (8.19, 6), (43.96, 6), (43.96, 0))], ERDE, VOR_S)
        g.kol([punkt(Q(*p)) for p in ((8.2, -26.3), (8.2, -19.9), (44, -20), (44, -26.2))], ERDE, VOR_N)
        g.kol([punkt(Q(*p)) for p in P], ERDE, 1.05)


def block(g, R, y0, y1, mat, dach, unten=False):
    """Quader über einem Ring, der von außen gesehen von links nach rechts läuft"""
    for a, b in zip(R, R[1:] + R[:1]):
        w = W(a, b)
        g.rect(w, 0, w.L, y0, y1, 0, mat, **N0)
    flachdach(g, R, y1, dach)
    if unten:
        g.poly(mat, [P3(s, y0, q) for s, q in R], n=(0, -1, 0), **N0)


# ---------------------------------------------------------------- Schlitzturm zwischen den beiden Häusern
def turm(g):
    s0, s1, q0, q1, T = 44.0, 49.0, -20.95, 2.25, 16.35
    for a, b in (((s0, q1), (s1, q1)), ((s1, q0), (s0, q0))):
        w = W(a, b)
        O = [fen(g, w, c, .70, 8.4, 14.1, cols=1, rows=11, dep=.35, mat=Z, holz='KRahmenW') for c in (1.80, 3.20)]
        g.panel(w, 0, w.L, ERDE, T, O, 0, Z, **N0)
        kappe(g, w, 0, w.L, T)
    w = W((s0, q0), (s0, q1))
    k = 20.6                                                               # über dem Dach des Stromwerks hell geputzt, 2008 mit einem Wandbild
    g.rect(w, 0, k, 11.8, T, 0, 'KPutzS', **N0)
    g.rect(w, 0, 1.0, ERDE, 11.8, 0, Z, **N0)
    g.rect(w, k, w.L, ERDE, T, 0, Z, **N0)
    kappe(g, w, 0, w.L, T)
    rohr(g, w, k + .15, T - .1, KRONE)
    w = W((s1, q1), (s1, q0))
    g.rect(w, 0, w.L, ERDE, T, 0, Z, **N0)
    kappe(g, w, 0, w.L, T)
    flachdach(g, [(s0, q0), (s0, -9.5), (s1, -9.5), (s1, q0)], 16.0)
    flachdach(g, [(s0, -9.5), (s0, q1), (s1, q1), (s1, -9.5)], 14.0)
    for a, b, mat in (((s0 + .3, -9.5), (s1 - .3, -9.5), 'KPutzS'), ((s0 + .3, q1 - .3), (s0 + .3, -9.5), None), ((s1 - .3, -9.5), (s1 - .3, q1 - .3), None), ((s1 - .3, q1 - .3), (s0 + .3, q1 - .3), None)):
        w = W(a, b)                                                        # Innenseiten der tiefer liegenden Dachfläche
        g.rect(w, 0, w.L, 14.0, 16.0 if mat else 16.3, 0, mat or 'KBlechG', **N0)
    for q in (-7.4, -2.6):                                                 # Rückkühler, im Luftbild von 2025 zu sehen
        block(g, [(s0 + 1.1, q - 1.7), (s0 + 1.1, q + 1.7), (s1 - 1.1, q + 1.7), (s1 - 1.1, q - 1.7)], 14.35, 15.7, 'KBlech', 'KStahlD')
    if not lmlib.GROB:
        g.kol([punkt(Q(*p)) for p in ((s0, q0), (s0, q1), (s1, q1), (s1, q0))], ERDE, 16.0)


# ---------------------------------------------------------------- Schaltanlage
def schaltanlage(g):
    T, K = 14.0, 14.15
    s0, s1, s2 = 49.0, 91.3, 95.0
    qn, qs = -16.9, -4.9
    C = [1.3 + 1.32 * i for i in range(31)]
    s = W((s0, qs), (s1, qs))
    g.panel(s, 0, s.L, 7.0, T, band(g, s, C, .60, 9.75, 12.35, sprossen=6), 0, Z, **N0)
    kappe(g, s, 0, s.L, T)
    n = W((s1, qn), (s0, qn))
    g.panel(n, 0, n.L, 7.0, T, band(g, n, C, .60, 9.75, 12.35, sprossen=6), 0, Z, **N0)
    kappe(g, n, 0, n.L, T)
    for x in (9.9, 24.4):
        rohr(g, n, x, T - .1, 8.4)
    flachdach(g, [(s0, qs), (s0, qn), (s1, qn), (s1, qs)], T - .1)
    for a in (55.2, 82.5):                                                 # zwei Oberlichter der Sanierung
        block(g, [(a - 2.4, -10.2), (a - 2.4, -6.8), (a + 2.4, -6.8), (a + 2.4, -10.2)], T - .1, 14.55, 'KBlech', 'KGlasD')
    # Kopfbau zum Wettiner Platz: ohne Beleg geschlossen
    P = [(s1, -19.6), (s1, -1.95), (s2, -1.95), (s2, -19.6)]
    for a, b in zip(P, P[1:] + P[:1]):
        w = W(a, b)
        g.rect(w, 0, w.L, ERDE, K, 0, Z, **N0)
        if a != P[0]:
            sockel(g, w, 0, w.L, .9)
        kappe(g, w, 0, w.L, K)
    rohr(g, W(P[1], P[2]), 3.3, K - .1)
    flachdach(g, P, K - .1)
    # nördlicher Vorbau mit runder Ecke, darüber das helle Traufblech
    r, q = 3.4, -20.6
    ecke = [(s1 - r + r * math.sin(t) + .0, q + r - r * math.cos(t)) for t in np.linspace(math.pi / 2, 0, 7)]
    v = wand(*[Q(*p) for p in [(s1, -16.9)] + ecke], glatt=True)
    g.rect(v, 0, v.L, ERDE, 8.35, 0, Z, **N0)
    v2 = W(ecke[-1], (s0, q))
    O = band(g, v2, [1.0 + 1.32 * i for i in range(28)], .60, 5.45, 7.45, sprossen=5, sturz=False)
    g.panel(v2, 0, v2.L, ERDE, 8.35, O, 0, Z, **N0)
    for w in (v, v2):
        sims(g, w, 0, w.L, 8.0, 8.28, .10, 'KBlech')
        quader(g, w, 0, w.L, 8.28, 8.42, -.3, .22, 'KBlechG')
        if w is v2:
            sockel(g, w, 0, w.L, .9)
    for x in (12.0, 26.5):
        rohr(g, v2, x, 8.2)
    flachdach(g, [(s1, -16.9)] + ecke + [(s0, q), (s0, -16.9)], 8.36)
    # südlicher Vorbau; östlich der Trafohalle frei zum Hof mit großen Sprossenfenstern
    v = W((s0, -1.9), (s1, -1.9))
    O = [fen(g, v, c, 2.3, 3.7, 6.2, cols=5, rows=4, dep=.25, mat=Z, holz=G) for c in (34.6, 39.4)]
    T_ = [(33.2, 36.0), (38.0, 40.8)]
    g.panel(v, 0, v.L, ERDE, 8.6, O + [loch(a, b, ERDE, 1.7, tief=False) for a, b in T_], 0, Z, **N0)
    for a, b in T_:
        tor(g, v, a, b, ERDE, 1.7, 'KTorD', t=.25)
    kappe(g, v, 0, v.L, 8.6)
    flachdach(g, [(s0, -4.9), (s0, -1.9), (s1, -1.9), (s1, -4.9)], 8.5)
    if not lmlib.GROB:
        g.kol([punkt(Q(*p)) for p in ((s0, -20.6), (s0, -1.9), (s1, -1.9), (s1, -17.2), (s1 - 3.4, -20.6))], ERDE, 8.4)
        g.kol([punkt(Q(*p)) for p in ((s0, qn), (s0, qs), (s1, qs), (s1, qn))], 8.4, T)
        g.kol([punkt(Q(*p)) for p in P], ERDE, K)


# ---------------------------------------------------------------- Trafohalle
def trafohalle(g):
    a, b, q0, q1, T = 48.7, 81.25, 1.87, 6.65, 6.85
    s = W((a, q1), (b, q1))
    F = [(1.25, 4.35), (4.65, 7.6), (8.85, 13.35), (14.35, 17.65), (18.35, 21.6), (22.3, 25.6), (28.2, 31.7)]
    O = []
    for u, o in F:
        m, k = (u + o) / 2, 4 if o - u > 4 else 2
        O += band(g, s, [m + (i - (k - 1) / 2) * 1.02 for i in range(k)], .50, 5.45, 6.45, sprossen=1, dep=.2, sturz=False)
        t = Op(m, o - u, -.95, 3.95)
        g.fenster(s, t, .45, mat=Z, glas='GlasHaus', cols=5 if k == 4 else 4, rows=1, bar=.09, rahmen=.10, holz='KStahlF', sill=False, **N0)
        O.append(t)
        g.box(s, u - .05, o + .05, 3.95, 4.42, -.02, .06, 'KStahlP', faces='flrtb', **N0)          # Stahlsturz
        sims(g, s, u - .1, o + .1, 4.42, 4.68, .03, B_)
    g.panel(s, 0, s.L, ERDE, T, O, 0, Z, **N0)
    kappe(g, s, 0, s.L, T, .22)
    for x in (.35, 13.75, 26.9):
        rohr(g, s, x, T - .1)
    for P in (((b, q1), (b, q0)), ((a, q0), (a, q1))):
        w = W(*P)
        g.rect(w, 0, w.L, ERDE, T, 0, Z, **N0)
        for i in range(5):                                                  # vorstehende Rollschichten am Fuß der Stirnwand
            g.box(w, 0, w.L, -.95 + .44 * i, -.70 + .44 * i, 0, .035, Z, faces='flrtb', **N0)
        kappe(g, w, 0, w.L, T, .22)
    rohr(g, W((b, q1), (b, q0)), .55, T - .1)
    n = W((b, q0), (a, q0))
    g.rect(n, 0, n.L, ERDE, T, 0, Z, **N0)
    kappe(g, n, 0, n.L, T, .10)
    flachdach(g, [(a, q0), (a, q1), (b, q1), (b, q0)], T - .08, 'KDachW')
    # Zellen zwischen Vorbau und Halle
    block(g, [(49.0, -1.9), (49.0, q0), (52.9, q0), (52.9, -1.9)], ERDE, 7.85, Z, 'KDach')
    for x in (57.0, 61.0, 65.0, 69.0, 73.0, 77.0, 81.0):
        block(g, [(x - .15, -1.9), (x - .15, q0), (x + .15, q0), (x + .15, -1.9)], ERDE, 5.6, Z, 'KBlechG')
    # Rampe mit Geländer und Vordach am Eingang
    block(g, [(a + 21.5, q1), (a + 21.5, q1 + 1.6), (a + 31.9, q1 + 1.6), (a + 31.9, q1)], ERDE, -.95, 'KBeton', 'KBeton')
    w = W((a + 21.5, q1 + 1.6), (a + 31.9, q1 + 1.6))
    reling(g, w, .1, w.L - .1, -.95, -.08, h=.95, pf=1.3, holme=(.95, .55, .25))
    quader(g, s, 17.7, 21.9, 2.95, 3.15, .02, 1.7, 'KStahlP')
    if not lmlib.GROB:
        g.kol([punkt(Q(*p)) for p in ((a, q0), (a, q1), (b, q1), (b, q0))], ERDE, T)
        g.kol([punkt(Q(*p)) for p in ((a + 21.5, q1), (a + 21.5, q1 + 1.6), (a + 31.9, q1 + 1.6), (a + 31.9, q1))], ERDE, -.95)


def bau():
    kwlib.ORT[:] = MITTE
    g = Geo()
    g.raum = 2                                                             # dunkle Technikräume, keine Gardinen
    stromwerk(g)
    turm(g)
    schaltanlage(g)
    g.raum = 1                                                             # die Trafohalle ist ein großer Raum
    trafohalle(g)
    return g
