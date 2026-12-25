"""Freiberger Platz vor der Schwimmhalle: Plattenbelag, Stufenanlage, Stützmauern der Beete, Bänke, Fahrradbügel, Lichtmasten, Stele.

Der Platz steigt von der Straße im Norden zum Eingang. Seine Ostkante bildet eine schräge Stufenanlage aus Blockstufen, die nach Norden
nacheinander im Gefälle verschwinden. platz(s, v) und die Kante stehen gleichlautend in scripts/moderne_schwimm.gd, dort formen sie das
Gelände. Höhen nach dem Geländemodell, Lage der Möbel nach Karte und Fotos. Geschätzt: Plattenformat, Profile der Bügel und Bänke.
"""
from shlib import *

MITTE = (70.0, 40.0)
INFO = info('sh_platz.glb', MITTE, zelle=36.0, teilhoehe=99.0, notes='Vorplatz mit Stufenanlage, Mauern, Masten und Bänken, nach zwei entzerrten Fotos eigen modelliert')
STUFE, AUFTRITT, ANZ = .165, .38, 8
# Beginn der Stufen 2 bis 8 am oberen Rand, abgelesen aus dem entzerrten Foto: Dort hat der Platz jeweils die Höhe der nächsten Stufe erreicht
BEGINN = [17.5, 21.3, 24.6, 28.7, 32.9, 37.7, 43.6, 49.5, 57.0]
UNT = [(16.0, -.12), (58, -.10), (76, -.04), (88, .02), (100, .10)]     # Straße am Fuß der Stufen
# Höhe des Platzes an der Fassade und an der oberen Stufenkante
PF_F = [(17.5, -.02), (22, .05), (24, .14), (26, .28), (28, .42), (34, .72), (40, 1.04), (46, 1.34), (50, 1.48), (54, 1.50), (58, 1.46), (76, 1.46), (82, 1.49), (96, 1.49)]
PF_K = [(v, -.12 + STUFE * k) for k, v in enumerate(BEGINN)] + [(66, 1.24), (90, 1.27), (96, 1.22)]
K0, KV, KD = 75.6, 29.0, .5175                              # Fuß der untersten Stufe: s = K0 + KD (v - KV)
LK = math.hypot(1, KD)
E_ = (KD / LK, 1 / LK)                                      # Richtung der Kante nach Südosten
N_ = (1 / LK, -KD / LK)                                     # quer dazu nach unten
BREIT = AUFTRITT * ANZ
STREIF = .50                                                # Kleinpflaster hinter der obersten Stufe


def ip(T, v):
    return float(np.interp(v, *zip(*T)))


# Der obere Rand läuft nicht parallel zur untersten Stufe: Mit jeder Stufe, die dazukommt, rückt er um einen Auftritt zurück
RAND = [((v + N_[1] * AUFTRITT * k - KV) / E_[1], AUFTRITT * k) for k, v in enumerate(BEGINN)]
T_A, T_E = RAND[0][0], 62.0                                 # Anfang und Ende, gemessen entlang der Kante ab (K0, KV)
KANTE = []


def ort(t, q):
    """Punkt an der Kante: t entlang, q quer nach oben (positiv zum Platz)"""
    return K0 + E_[0] * t - N_[0] * q, KV + E_[1] * t - N_[1] * q


def tiefe(t):
    return ip(RAND, t)


KANTE += [ort(t, tiefe(t) + STREIF)[::-1] for t in [T_A - 4] + [r[0] for r in RAND] + [T_E, T_E + 30]]


def kante(v):
    """s der Grenze zwischen Kleinpflaster und Platz"""
    return ip(KANTE, v)


def platz(s, v):
    a = min(1.0, max(0.0, (s - 66.0) / max(kante(v) - 66.0, 1.0)))
    return ip(PF_F, v) * (1 - a) + ip(PF_K, v) * a


def stufen(g):
    ts = sorted(set(np.round(list(np.arange(T_A, T_E, 1.5 if not lmlib.GROB else 8.0)) + [r[0] for r in RAND if not lmlib.GROB] + [T_E], 3)))
    h = lambda t: ip(PF_K, ort(t, tiefe(t))[1])
    u = lambda t: ip(UNT, ort(t, 0)[1])
    p = lambda t, q, y: (ort(t, q)[0], y, ort(t, q)[1])
    H = lambda k, t: u(t) if k < 0 else min(u(t) + STUFE * (k + 1), h(t))
    m = 'ShStufe'
    if lmlib.GROB:
        for a, b in zip(ts[:-1], ts[1:]):
            vieleck(g, m, [p(a, 0, u(a)), p(b, 0, u(b)), p(b, tiefe(b) + STREIF, h(b)), p(a, tiefe(a) + STREIF, h(a))], (N_[0] * .5, 1, N_[1] * .5), 99.0, age=.3, ash=0)
        return
    f = .012
    for a, b in zip(ts[:-1], ts[1:]):
        for k in range(ANZ):
            q0 = AUFTRITT * k
            if q0 >= min(tiefe(a), tiefe(b)) + 1e-3 and not (k == 0 or tiefe(b) > q0 + 1e-3):
                continue
            qa, qb = (max(q0, min(q0 + AUFTRITT, tiefe(t))) for t in (a, b))
            y = [H(k, a), H(k, b), H(k - 1, a), H(k - 1, b)]
            c = [min(f, (y[0] - y[2]) * .5), min(f, (y[1] - y[3]) * .5)]
            vieleck(g, m, [p(a, q0 + c[0], y[0]), p(b, q0 + c[1], y[1]), p(b, max(qb, q0 + c[1]), y[1]), p(a, max(qa, q0 + c[0]), y[0])], (0, 1, 0), 99.0, age=.22 + .06 * (k % 3), ash=0)
            if max(y[0] - y[2], y[1] - y[3]) > .004:
                tief = .12 if k == 0 else .0
                vieleck(g, m, [p(a, q0, y[2] - tief), p(b, q0, y[3] - tief), p(b, q0, y[1] - c[1]), p(a, q0, y[0] - c[0])], (N_[0], 0, N_[1]), 99.0, age=.35, ash=0)
                vieleck(g, m, [p(a, q0, y[0] - c[0]), p(b, q0, y[1] - c[1]), p(b, q0 + c[1], y[1]), p(a, q0 + c[0], y[0])], (N_[0], 1, N_[1]), 99.0, age=.15, ash=0)
        # oben und unten Kleinpflaster, unten dazu die Schlitzrinne
        yo = lambda t, q: h(t) + .006 if q < .1 else platz(*ort(t, tiefe(t) + q)) + .006
        for q0, q1, mm in ((0, STREIF, 'ShKlein'),):
            vieleck(g, mm, [p(a, tiefe(a) + q0, yo(a, q0)), p(b, tiefe(b) + q0, yo(b, q0)), p(b, tiefe(b) + q1, yo(b, q1)), p(a, tiefe(a) + q1, yo(a, q1))], (0, 1, 0), 99.0, age=.4, ash=0)
        for q0, q1, mm in ((-.56, 0, 'ShKlein'), (-.72, -.56, 'ShRinne'), (-1.25, -.72, 'ShKlein')):
            yu = lambda t, q: u(t) + (.035 if q > -1.2 else .0)
            vieleck(g, mm, [p(a, q0, yu(a, q0)), p(b, q0, yu(b, q0)), p(b, q1, yu(b, q1)), p(a, q1, yu(a, q1))], (0, 1, 0), 99.0, age=.4, ash=0)
    # Stirn am südlichen Ende, dort geht die Anlage in eine Schräge über
    for k in range(ANZ):
        q0 = AUFTRITT * k
        vieleck(g, m, [p(T_E, q0, u(T_E) - .3), p(T_E, q0 + AUFTRITT, u(T_E) - .3), p(T_E, q0 + AUFTRITT, H(k, T_E)), p(T_E, q0, H(k, T_E))], (E_[0], 0, E_[1]), 99.0, age=.35, ash=0)
    g.grp = 'nah'
    r = random.Random(5)
    for k in range(ANZ):                                    # Stöße der Blockstufen und Kontraststreifen auf den letzten Blöcken vor dem Auslaufen
        a = max(T_A, RAND[k][0]) + .1
        n = 0
        while a + 1.5 < T_E:
            y0, y1 = H(k - 1, a), H(k, a)
            if y1 - y0 > .03:
                q = AUFTRITT * k - .002
                vieleck(g, 'ShFuge', [p(a, q, y0), p(a + .010, q, y0), p(a + .010, q, y1), p(a, q, y1)], (N_[0], 0, N_[1]), 9.0, **N0)
                if tiefe(a) > AUFTRITT * (k + 1):
                    vieleck(g, 'ShFuge', [p(a, q, y1 + .001), p(a + .010, q, y1 + .001), p(a + .010, q + AUFTRITT, y1 + .001), p(a, q + AUFTRITT, y1 + .001)], (0, 1, 0), 9.0, **N0)
            if n < 3 or r.random() < .25:
                a_, b_ = a + .02, a + 1.48
                ya, yb = H(k, a_) + .002, H(k, b_) + .002
                if H(k, a_) - H(k - 1, a_) > .02 and tiefe(a_) > AUFTRITT * k + .08:
                    vieleck(g, 'ShKontrast', [p(a_, AUFTRITT * k + .014, ya), p(b_, AUFTRITT * k + .014, yb), p(b_, AUFTRITT * k + .07, yb), p(a_, AUFTRITT * k + .07, ya)], (0, 1, 0), 9.0, **N0)
            a += 1.5
            n += 1
    g.grp = 'main'
    # Handläufe quer über die Stufen, Lage nach der Karte
    for v in (40.8, 61.4, 81.1):
        t = (v - KV) / E_[1] + BREIT * .5 * N_[1] / E_[1]
        for dt in (0, 2.2):
            tt = min(t + dt, T_E - .3)
            q = tiefe(tt)
            P_ = [p(tt, a, y) for a, y in ((-.35, u(tt) + .90), (.05, u(tt) + .95), (q + .05, h(tt) + .92), (q + .45, h(tt) + .92))]
            g.tube('ShMast', P_, .021, 8)
            m_ = int(q / 2 / AUFTRITT)
            for a, y, bo in ((-.05, u(tt) + .94, u(tt)), (AUFTRITT * (m_ + .5), None, H(m_, tt)), (q + .1, h(tt) + .92, h(tt))):
                y = u(tt) + .95 + (h(tt) - u(tt) - .03) * (a - .05) / q if y is None else y
                g.tube('ShMast', [p(tt, a, bo - .05), p(tt, a, y)], .018, 6)


BAND = 2.45                                                 # Streifen entlang der Stufen mit gedrehtem Pflaster


def belag(g):
    """Betonpflaster zwischen Fassade, Stufenkante und Sprunghalle; entlang der Stufen läuft es mit der Kante"""
    w = 1.5 if not lmlib.GROB else 8.0
    if lmlib.FLACH:
        w = 20.0
    fest = [17.5, 33.2, 56.4, 83.35]
    V = sorted(set(fest) | set(np.arange(18.0, 84.0, w).round(3)) | {84.0})
    y = lambda s, v: platz(s, v)
    for v0, v1 in zip(V[:-1], V[1:]):
        m = (v0 + v1) / 2
        a = 66.62 if m < 33.2 else 64.10 if m < 56.4 else 66.72 if m < 83.35 else 85.2
        k0, k1 = kante(v0), kante(v1)
        c0, c1 = max(a, k0 - BAND * LK), max(a, k1 - BAND * LK)
        for (l0, l1), (r0, r1), mat in (((a, a), (c0 - .001, c1 - .001), 'ShPlatz'), ((c0, c1), (k0, k1), 'ShBand')):
            if max(r0 - l0, r1 - l1) < .05:
                continue
            n = max(1, int(math.ceil(max(r0 - l0, r1 - l1) / w)))
            for i in range(n):
                q = [(l0 + (r0 - l0) * i / n, v0), (l0 + (r0 - l0) * (i + 1) / n, v0), (l1 + (r1 - l1) * (i + 1) / n, v1), (l1 + (r1 - l1) * i / n, v1)]
                uv = [(s, v) for s, v in q] if mat == 'ShPlatz' else [((s - K0) * E_[0] + (v - KV) * E_[1], (s - K0) * N_[0] + (v - KV) * N_[1]) for s, v in q]
                g.poly(mat, [(s, y(s, v), v) for s, v in q], uv=uv, n=(0, 1, 0), age=.25, ash=1)
    if lmlib.GROB:
        return

    def liegt(mat, Q, heb=.004):                            # flacher Streifen auf dem Pflaster, folgt der Höhe
        g.poly(mat, [(s, y(s, v) + heb, v) for s, v in Q], n=(0, 1, 0), age=.3, ash=0)
    vs = [v for v in V if 19.0 <= v <= 83.3]
    for v0, v1 in zip(vs[:-1], vs[1:]):                     # Läuferreihe am Rand des Streifens
        c0, c1 = kante(v0) - BAND * LK, kante(v1) - BAND * LK
        if min(c0, c1) > 67.2:
            liegt('ShLaeufer', [(c0 - .19, v0), (c0 + .19, v0), (c1 + .19, v1), (c1 - .19, v1)])
    for v, dv, mat in ((24.9, -.28, 'ShRinne'), (32.3, 0, 'ShLaeufer'), (42.0, 0, 'ShLaeufer'), (51.9, 0, 'ShLaeufer'), (61.5, 0, 'ShLaeufer'), (71.2, 0, 'ShLaeufer')):
        k = kante(v)                                        # Querreihen im Streifen
        n = 3
        for i in range(n):
            a, b = k - BAND * LK * (i + 1) / n, k - BAND * LK * i / n
            if a > 66.8:
                da, db = -dv * (i + 1) / n, -dv * i / n
                br = .07 if mat == 'ShRinne' else .11
                liegt(mat, [(a, v + da - br), (b, v + db - br), (b, v + db + br), (a, v + da + br)], .006)
    for i in range(8):                                      # die Reihe bei v = 52 läuft bis zum Eingang durch
        a, b = 64.4 + 1.5 * i, 64.4 + 1.5 * (i + 1)
        if b < kante(51.9) - BAND * LK:
            liegt('ShLaeufer', [(a, 51.79), (b, 51.79), (b, 52.01), (a, 52.01)])
    for s, v in ((74.2, 32.9), (75.9, 52.2), (70.6, 47.0)):     # Schachtdeckel
        liegt('ShRinne', [(s - .30, v - .30), (s + .30, v - .30), (s + .30, v + .30), (s - .30, v + .30)], .007)
    for s, v in MASTEN:                                     # kleine Pflasterfelder um die Mastfüße
        if v > 30:
            liegt('ShKlein', [(s - .38, v - .38), (s + .38, v - .38), (s + .38, v + .38), (s - .38, v + .38)], .006)


def mauer(g, a, b, oben, unten, mat='ShMauer', dick=.22, feld=1.0):
    """niedrige Winkelstützmauer aus Fertigteilen von a nach b, Vorderseite rechts der Laufrichtung; Höhen oben und unten an beiden Enden"""
    w = Wand([a, b])
    n = max(1, round(w.L / feld)) if not lmlib.GROB else 1
    V = lambda s, y, d: (w.xz(s, d)[0], y, w.xz(s, d)[1])
    nx, nz = w.n[0]
    f = .005 if n > 1 else 0
    for i in range(n):
        s0, s1 = w.L * i / n + f, w.L * (i + 1) / n - f
        y0, y1 = (oben[0] + (oben[1] - oben[0]) * s / w.L for s in (s0, s1))
        u0, u1 = (unten[0] + (unten[1] - unten[0]) * s / w.L - .25 for s in (s0, s1))
        k = dict(age=.25 + .3 * ((i * 37) % 11) / 11, ash=0)
        vieleck(g, mat, [V(s0, u0, 0), V(s1, u1, 0), V(s1, y1, 0), V(s0, y0, 0)], (nx, 0, nz), 99.0, **k)
        vieleck(g, mat, [V(s0, y0, 0), V(s1, y1, 0), V(s1, y1, -dick), V(s0, y0, -dick)], (0, 1, 0), 99.0, **k)
        if not lmlib.GROB:
            vieleck(g, mat, [V(s0, y0 - .4, -dick), V(s1, y1 - .4, -dick), V(s1, y1, -dick), V(s0, y0, -dick)], (-nx, 0, -nz), 99.0, **k)
    if n > 1:
        vieleck(g, 'ShFuge', [V(0, unten[0] - .25, -.02), V(w.L, unten[1] - .25, -.02), V(w.L, oben[1] - .012, -.02), V(0, oben[0] - .012, -.02)], (nx, 0, nz), 99.0, **N0)
    for s, sg, y, u in ((0, -1, oben[0], unten[0]), (w.L, 1, oben[1], unten[1])):
        vieleck(g, mat, [V(s, u - .25, 0), V(s, u - .25, -dick), V(s, y, -dick), V(s, y, 0)], (w.t[0][0] * sg, 0, w.t[0][1] * sg), 99.0, age=.3, ash=0)


ERD = 1.02                                                  # Beete um die alte Halle
BEET_S = 2.02                                               # Hochbeet vor dem südlichen Foyer


def beete(g):
    MO, MN = 66.40, -5.90
    tr0, tr1 = 58.15, 56.40                                 # Lücke für die Treppe
    mauer(g, (MO, 22.6), (MO, MN), (1.12, 1.16), (-.03, -.06))
    mauer(g, (MO, 33.3), (MO, 22.6), (1.02, 1.12), (.70, -.03))
    mauer(g, (64.10, 33.3), (MO, 33.3), (1.02, 1.02), (.62, .66))
    mauer(g, (MO, MN), (tr0, MN), (1.16, 1.14), (-.06, -.02))
    mauer(g, (tr1, MN), (W0 - .1, MN), (1.14, 1.06), (.0, .15))
    # Erde im ganzen Beet, das Gelände liegt im Spiel darunter
    for q in ((O1 - .1, MO - .20, MN + .2, 33.1), (tr0, O1 - .1, MN + .2, -.40), (W0 - .1, tr1, MN + .2, -.40)):
        flaeche(g, 'ShErde', *q, ERD + .012, True, 3.0 if not lmlib.GROB else 99.0, age=.4, ash=0)
    # Hochbeet am Foyer
    mauer(g, (66.60, 83.30), (66.60, 56.50), (2.06, 2.06), (1.44, 1.44), feld=1.6)
    mauer(g, (66.60, 56.50), (64.10, 56.50), (2.06, 2.06), (1.44, 1.44), feld=1.25)
    flaeche(g, 'ShErde', 64.09, 66.40, 56.70, 83.30, BEET_S, True, 3.0 if not lmlib.GROB else 99.0, age=.4, ash=0)
    # Pflanzstreifen neben den Fahrradbügeln: Kies in einer Stahlkante
    s0, s1, v0, v1 = 80.3, 82.7, 63.8, 82.2
    st = lambda s, v: platz(s, v) + .03
    n = 6 if not lmlib.GROB else 1
    for i in range(n):
        a, b = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n
        vieleck(g, 'ShSplitt', [(s0, st(s0, a), a), (s1, st(s1, a), a), (s1, st(s1, b), b), (s0, st(s0, b), b)], (0, 1, 0), 99.0, age=.4, ash=0)
    if lmlib.GROB:
        return
    for w in waende_um(s0, s1, v0, v1):
        a, b = w.xz(0, 0), w.xz(w.L, 0)
        ya, yb = platz(*a), platz(*b)
        nx, nz = w.n[0]
        vieleck(g, 'ShMast', [(a[0], ya - .05, a[1]), (b[0], yb - .05, b[1]), (b[0], yb + .05, b[1]), (a[0], ya + .05, a[1])], (nx, 0, nz), 99.0, **N0)
        vieleck(g, 'ShMast', [(a[0], ya + .05, a[1]), (b[0], yb + .05, b[1]), (b[0] - nx * .012, yb + .05, b[1] - nz * .012), (a[0] - nx * .012, ya + .05, a[1] - nz * .012)], (0, 1, 0), 99.0, **N0)
    # Treppe durch die Nordmauer und Stufen zur goldenen Tür
    for i in range(6):
        quader(g, 'ShStufe', tr1, tr0, MN + .02 + .32 * i, MN + .02 + .32 * (i + 1), -.3, .0 + .17 * (i + 1), weite=9.0)
    flaeche(g, 'ShPlatz', tr1, tr0, MN + 1.94, -3.0, ERD + .02, True, 3.0, age=.3, ash=1)
    y1 = 1.70
    quader(g, 'ShStufe', 54.7, 59.0, -1.75, GN - .06, .6, y1, weite=3.0)
    for i in range(3):
        quader(g, 'ShStufe', 54.7, 58.4, -1.75 - .32 * (i + 1), -1.75 - .32 * i, .6, y1 - .17 * (i + 1), weite=9.0)
    for s in (54.95, 58.2):
        g.tube('ShMast', [(s, y1 + .92, -.75), (s, y1 + .92, -1.75), (s, y1 + .32, -2.95)], .021, 8)
        for v, y in ((-.80, y1), (-1.72, y1), (-2.85, y1 - .55)):
            g.tube('ShMast', [(s, y - .05, v), (s, y + .92, v)], .018, 6)


def bank(g, s, v, l=1.42):
    """Betonbank mit schrägen Wangen, auf einer Hälfte eine Holzauflage"""
    y = platz(s, v)
    a, t = l / 2, .27
    U = [(s - a + .13, v - t + .05), (s + a - .13, v - t + .05), (s + a - .13, v + t - .05), (s - a + .13, v + t - .05)]
    O = [(s - a, v - t), (s + a, v - t), (s + a, v + t), (s - a, v + t)]
    from uflib import koerper
    koerper(g, 'ShMauer', U, y - .06, O, y + .44, weite=9.0)
    if lmlib.GROB:
        return
    for i in range(4):
        q = v - t + .03 + i * .128
        quader(g, 'ShHolz', s - .02, s + a - .05, q, q + .105, y + .445, y + .485, weite=9.0)


def buegel(g, s, v, l=.78, h=.88):
    y = platz(s, v)
    b = .022
    for x in (s, s + l):
        w = Wand([(x - b, v + b), (x + b, v + b)])
        g.box(w, 0, 2 * b, y - .05, y + h, -2 * b, 0, 'ShMast', faces='flr', **N0)
        g.box(Wand([(x + b, v - b), (x - b, v - b)]), 0, 2 * b, y - .05, y + h, -.001, 0, 'ShMast', faces='f', **N0)
    quader(g, 'ShMast', s - b, s + l + b, v - b, v + b, y + h - .044, y + h, unten=True, weite=9.0)


def moebel(g):
    for i in range(7):
        bank(g, 71.2 + 1.883 * i, 59.6)
    if lmlib.FLACH:
        return
    sitzzug(g)
    if lmlib.GROB:
        for s in (67.5, 70.0, 73.6, 76.1):
            quader(g, 'ShMast', s, s + .78, 64.5, 78.0, platz(s, 70) + .84, platz(s, 70) + .88, weite=99.0)
    else:
        for s in (67.5, 70.0, 73.6, 76.1):
            for i in range(11):
                buegel(g, s, 64.5 + 1.35 * i)
        for s, v in ((82.0, 62.7), (83.3, 76.9), (74.6, 18.6)):
            y = platz(s, v) if v > 25 else -.10
            quader(g, 'ShMast', s - .22, s + .22, v - .22, v + .22, y - .05, y + .98, weite=9.0)
            quader(g, 'ShIDunkel', s - .14, s + .14, v - .14, v + .14, y + .981, y + .985, weite=9.0)
    # Stele neben dem Eingang: Hausnummer, Sprechstelle, Schaukasten
    s0, s1, v = 64.30, 67.25, 55.9
    y = platz(66, v)
    quader(g, 'ShMauer', s0, s1, v - .14, v + .14, y - .1, y + 2.05, weite=3.0)
    w = Wand([(s1, v - .14), (s0, v - .14)])
    g.box(w, 1.29, 2.80, y + .50, y + 1.86, 0, .05, 'ShMast', faces='flrtb', **N0)
    g.rect(w, 1.36, 2.73, y + .57, y + 1.79, .053, 'ShAushang', **N0)
    if not lmlib.GROB:
        g.grp = 'nah'
        for i in range(4):
            for j in range(3):
                g.rect(w, 1.42 + i * .325, 1.42 + i * .325 + .27, y + .63 + j * .38, y + .95 + j * .38, .055, ('ShIWand', 'ShIBlau', 'ShIWand', 'ShIGruen')[(i + 2 * j) % 4], **N0)
        schrift(g, w, .42, y + 1.60, .19, '1a', .02, 'ShStahl', dick=.14, spat=.22)
        g.box(w, .28, .70, y + 1.02, y + 1.25, 0, .03, 'ShMast', faces='flrtb', **N0)
        g.rect(w, .58, .67, y + 1.08, y + 1.19, .032, 'ShIWand', **N0)
        g.grp = 'main'
    if lmlib.GROB:
        return
    # Lichtmasten mit zwei flachen Leuchten, an der Straße ein höherer mit einer
    for s, v in MASTEN:
        mast(g, s, v, platz(s, v), 4.75, math.radians(15), 2, 1.0)
    mast(g, 66.75, 10.4, -.05, 8.1, 0.0, 1, .95)


def prisma(g, w, mat, S, d0, d1, **k):
    """Körper aus konvexen Seitenflächen S [(s, y)], zwischen den Tiefen d0 und d1; gemeinsame Kanten bekommen keine Fläche"""
    zurueck = Wand([w.xz(w.L, 0), w.xz(0, 0)])
    kanten = {}
    for P_ in S:
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P_, P_[1:] + P_[:1])) < 0:
            P_ = P_[::-1]
        senkrecht(g, w, mat, P_, d1, 9.0, **k)
        senkrecht(g, zurueck, mat, [(w.L - s, y) for s, y in P_[::-1]], -d0, 9.0, **k)
        for a, b in zip(P_, P_[1:] + P_[:1]):
            kanten[(a, b)] = True
    tx, tz = w.t[0]
    for a, b in kanten:
        if (b, a) in kanten or max(a[1], b[1]) < 0:
            continue
        n = (b[1] - a[1], -(b[0] - a[0]))                   # Umlauf gegen den Uhrzeiger, außen liegt rechts
        Q = [(w.xz(s, d)[0], y, w.xz(s, d)[1]) for (s, y), d in ((a, d1), (b, d1), (b, d0), (a, d0))]
        vieleck(g, mat, Q, (tx * n[0], n[1], tz * n[0]), 9.0, **k)


def sitzzug(g):
    """Sitzlandschaft aus Beton an der Straße: Platten, Liegen mit Holz und zwei hohe Keile mit dreieckigem Durchblick"""
    k = dict(age=.4, ash=0)

    def keil(w, s, b=1.36, h=1.50):
        e = lambda x: (s + x, 0.0)
        x0, x1 = .33 * .8 / h, b - .38 * .8 / h
        prisma(g, w, 'ShMauer', [[(s - .02, -.12), (s + .42, -.12), (s + .60, .80), (s + x0, .80)], [(s + .95, -.12), (s + b + .02, -.12), (s + x1, .80), (s + .68, .80)],
                                 [(s + x0, .80), (s + .60, .80), (s + .68, .80), (s + x1, .80), (s + b - .38, h), (s + .33, h)]], -.40, .40, **k)

    def platte_(w, a, b, h, d=.42, einzug=.10):
        prisma(g, w, 'ShMauer', [[(a + einzug, -.12), (b - einzug, -.12), (b, h), (a, h)]], -d, d, **k)

    def holz(w, a, b, h, d0, d1):
        n = 5 if not lmlib.GROB else 1
        for i in range(n):
            q = d0 + (d1 - d0) * i / n
            prisma(g, w, 'ShHolz', [[(a, h), (b, h), (b, h + .045), (a, h + .045)]], q, q + (d1 - d0) / n - (.012 if n > 1 else 0), age=.3, ash=0)

    w = Wand([(72.35, 18.95), (69.05, 11.35)])
    platte_(w, 0, 1.15, .22)
    keil(w, 1.15)
    platte_(w, 2.55, 4.90, .36)
    prisma(g, w, 'ShMauer', [[(3.0, .36), (4.0, .36), (3.8, .66), (3.2, .66)]], -.42, .42, **k)
    holz(w, 3.22, 3.78, .66, -.40, .40)
    platte_(w, 5.05, 6.35, .40)
    keil(w, 6.45, 1.45)
    w = Wand([(71.25, 9.35), (69.95, 7.05)])
    platte_(w, 0, w.L, .24, .50)
    platte_(w, .35, w.L - .35, .44, .48, .04)
    prisma(g, w, 'ShMauer', [[(.55, .44), (1.65, .44), (1.50, .70), (.70, .70)]], -.42, .42, **k)
    holz(w, .72, 1.48, .70, -.40, .40)


MASTEN = [(66.80, 21.7), (77.7, 49.6), (77.1, 65.3), (77.0, 78.5), (92.9, 74.3)]   # aus zwei Fotos geschnitten, der letzte nach der Karte


def bau():
    LAMPEN.clear()
    g = Geo()
    g.grp = 'main'
    belag(g)
    stufen(g)
    beete(g)
    moebel(g)
    g.kol(eck(69.2, 72.6, 7.0, 19.0), -.5, .42)
    # begehbar wie das Gelände des Spiels, fest sind Mauern, Stele und Bänke
    for a, b, c, d, y in ((66.18, 66.40, -5.9, 33.3, 1.12), (58.15, 66.4, -5.9, -5.68, 1.14), (W0 - .1, 56.4, -5.9, -5.68, 1.10), (66.38, 66.60, 56.5, 83.3, 2.06), (64.1, 66.6, 56.5, 56.72, 2.06), (64.3, 67.25, 55.76, 56.04, 3.5),
                          (70.5, 83.2, 59.33, 59.87, 1.86)):
        g.kol(eck(a, b, c, d), y - 1.6, y)
    ts = np.arange(T_A, T_E + .01, 4.0)                     # Stufen als Rampe
    for a, b in zip(ts[:-1], ts[1:]):
        P_ = [(*ort(t, q), y) for t, q, y in ((a, -.1, ip(UNT, ort(a, 0)[1])), (b, -.1, ip(UNT, ort(b, 0)[1])), (b, tiefe(b) + 1.0, platz(*ort(b, tiefe(b) + 1.0))), (a, tiefe(a) + 1.0, platz(*ort(a, tiefe(a) + 1.0))))]
        Q = [(s, y, v) for s, v, y in P_]
        for T in ((0, 1, 2), (0, 2, 3)):
            g.col += [Q[i] for i in T]
    return an_ort(g, MITTE)
