"""Schauspielhaus, Rückseite: Rundbau der Hinterbühne auf Konsolen, Nordflügel, flacher Anbau, Bühnenhaus mit Mansarddach."""
from schaulib import *
from schaulib import _r, _nor
from schau_sued import BOGEN, _an
import gelaende

INFO = {"file": "schau_hinten.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 44.0, "zelle": 26.0, "boden": -1.7, "flut": .7,
        "notes": "Schauspielhaus, Rundbau und Bühnenhaus nach gelösten Fotos; Nordflügel und Anbau nach LoD2, Achsen sinngemäß."}
ZR, RR = (.80, -22.60), 27.50                                      # Mittelpunkt und Halbmesser des Rundbaus
PH = 35.80                                                         # halber Öffnungswinkel bis zu den Flügeln
EGR = 1.02                                                         # Rücksprung der Erdgeschosswand
TS, TN, TV, TH = -16.70, 16.00, -24.30, -41.20                     # Bühnenhaus: Süd, Nord, vorn, hinten
SP = lambda P: [(2 * ZR[0] - a, b) for a, b in P[::-1]]            # Spiegelung an der Achse des Rundbaus
UN = [(25.30, -6.27), (29.60, -6.27), (29.60, -17.80), (27.80, -20.70), (27.20, -45.60)] + SP(BOGEN)
UNO = versatz([(25.30, -14.0), (25.30, -20.70)] + UN[3:], -.15)      # Obergeschosse: die Ecke am Vorbau springt bis zur Wand des Vorderhauses zurück
UNO[-1] = UN[-1]                                                   # Anschluss an den Rundbau auf der unteren Flucht

ANSICHTEN = {
    'rund': _an((6, -74, .4), (1, -50, 7), 66, (230, 45)), 'foto26': _an((-61.9, -111, -.4), (-8, -45, 15), 40, (230, 45)), 'konsole': _an((-14, -60, .1), (-5, -49.5, 2.2), 58, (230, 45)),
    'foto74': _an((-95, -79, .5), (-20, -38, 14), 42, (230, 45)), 'turm': _an((-70, 25, 20), (-2, -30, 28), 34), 'turm_h': _an((-20, -92, 26), (-2, -42, 27), 40, (230, 45)),
    'nordwest': _an((60, -78, 22), (12, -40, 10), 50, (270, 45)), 'nordost': _an((66, 18, 16), (20, -24, 10), 48, (80, 45)), 'oben': _an((-30, -110, 80), (0, -26, 12), 46, (230, 45)),
    'schmal': _an((-34, -30, 24), (-17, -32.7, 29.6), 44), 'spalt': _an((-9, -62, .1), (-15, -45, 2), 40, (230, 45)), 'anbau': _an((14, -68, 2), (17, -50, 5), 60, (230, 45)),
    'ganz': _an((-110, 70, 40), (-6, -22, 14), 40),
}


def kr(phi, r):
    p = math.radians(phi)
    return (ZR[0] + r * math.sin(p), ZR[1] - r * math.cos(p))


def zug(r, p0=PH, p1=-PH, n=49):
    return [kr(p, r) for p in np.linspace(p0, p1, n)]


# ---------------------------------------------------------------- Rundbau
def rundbau(g):
    o = W_(*zug(RR), glatt=True)
    u = W_(*zug(RR - EGR), glatt=True)
    so, su = lambda p: math.radians(PH - p) * RR, lambda p: math.radians(PH - p) * (RR - EGR)
    phi = [3.2 + 6.4 * k for k in range(-5, 5)]
    V, U = [], []
    for p in phi:
        s = so(p)
        V.append(fz(g, o, s, 4.52, 5.95, br=.92, fas=.03, reihen=5, bank=None, tief=.26))
        V.append(fz(g, o, s, 7.68, 9.12, br=.92, fas=.03, reihen=5, bank=None, tief=.26))
        blendbogen(g, o, s, 9.42, .62, 0, ohr=.02)
        V.append(fz(g, o, s, 11.12, 12.62, br=1.52, fas=.03, reihen=5, spal=6, bank=None, tief=.26))
        g.box(o, s - .10, s + .10, 11.12, 12.62, -.20, -.03, PW, faces='flr', **KP)
        for y0, y1 in ((3.20, 4.30), (6.16, 7.44)):
            putzfeld(g, o, s, 1.18, y0, y1, 0)
        for q in (-1, 1):
            x0, x1 = sorted((s + q * .62, s + q * .66))
            flaeche(g, o, x0, x1, 3.20, 9.42, 0, .035, KP, 'flr')
        for y, b in ((4.52, .46), (7.68, .46), (11.12, .76)):
            g.box(o, s - b - .05, s + b + .05, y - .05, y + .01, -.12, .06, RB, faces='flrtb', **N0)
        U.append(kellerbogen(g, u, su(p), -1.12, -.08, 1.05, tief=.36))
    wandfelder(g, o, 0, o.L, V, 0)
    for p0, p1 in ((PH + .4, PH), (-PH, -PH - .4)):                # bis hinter die Flügelwände, dort blieben 4 cm offen
        z = W_(*zug(RR, p0, p1, 2))
        wandfelder(g, z, 0, z.L, [], 0)
    wandfelder(g, u, 0, u.L, U, 0, FUSS, 1.30)
    yb = min(gelaende.belag(*(np.array(u.xz(s, .4)) + (OX, OZ))) for s in np.linspace(.5, u.L - .5, 9))
    sockel(g, u, 0, u.L, yb + .38, 0, U)
    # drei mächtige Wülste tragen die Auskragung zwischen den Konsolen
    P = [E_(*p) for p in zug(RR - EGR)]
    prof = [(0, 1.26), (.03, 1.30)]
    for k in range(3):
        c, y, r = .08 + .30 * k, 1.54 + .43 * k, .205
        prof += [(c + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(-1.25, 1.35, 8)]
        prof.append((c + .20, y + .235))
    prof += [(EGR - .06, 2.66), (EGR, 2.72)]
    g.sweep(PW, P, prof, caps=False, **KP)
    for k in range(-6, 5):
        konsole(g, u, su(6.4 * k + 6.4))
    for a, b in (((-15.3, -44.85), kr(-PH, RR - EGR)), (kr(PH, RR - EGR), (16.9, -44.85))):
        w = W_(b, a)                    # Wange am Fuß der Auskragung zu den Flügeln
        g.rect(w, 0, w.L, FUSS, 3.10, 0, PW, **KP)
    weissgurt(g, zug(RR))
    traufe(g, zug(RR - .02))


def konsole(g, w, s, b=.44):
    """große Kragkonsole: flacher Wandpfeiler, der sich nach oben vorwölbt, mit Block unter dem Gurt"""
    K = [(FUSS, .10), (.45, .10), (.95, .14), (1.38, .27), (1.76, .50), (2.04, .78), (2.16, .92)]
    a, e = s - b / 2, s + b / 2
    y = np.array([p[0] for p in K])
    d = np.array([p[1] for p in K])
    for i in range(len(K) - 1):
        (y0, d0), (y1, d1) = K[i], K[i + 1]
        l = math.hypot(y1 - y0, d1 - d0)
        no, up = (y1 - y0) / l, -(d1 - d0) / l
        n = np.array(_nor(w, s)) * no + np.array([0, up, 0])
        g.poly(PW, [_r(w, a, y0, d0), _r(w, e, y0, d0), _r(w, e, y1, d1), _r(w, a, y1, d1)], n=tuple(n), **KP)
        for x, q in ((a, -1), (e, 1)):
            t = w.t[int(np.clip(np.searchsorted(w.c, s) - 1, 0, len(w.t) - 1))]
            g.poly(PW, [_r(w, x, y0, -.02), _r(w, x, y0, d0), _r(w, x, y1, d1), _r(w, x, y1, -.02)], n=(t[0] * q, 0, t[1] * q), **KP)
    g.box(w, a - .05, e + .05, 2.16, 2.70, -.02, .99, PW, faces='flrb', **KP)
    g.box(w, a - .10, e + .10, 2.56, 2.72, -.02, 1.05, PW, faces='flrb', **KG)


def ringdach(g, prof, p0, p1, alt=.36, n=40):
    """gekrümmte Ziegelfläche über dem Rundbau, Profil (Halbmesser, Höhe) von unten nach oben"""
    R, Y = np.array([p[0] for p in prof], float), np.array([p[1] for p in prof], float)
    l = np.concatenate([[0], np.cumsum(np.hypot(np.diff(R), np.diff(Y)))])
    q = np.linspace(0, l[-1], max(3, int(l[-1] / .75) + 1))
    q = np.array(sorted(set(np.round(np.concatenate([q, l]), 3))))
    R, Y = np.interp(q, l, R), np.interp(q, l, Y)
    dr, dy = np.gradient(R, q), np.gradient(Y, q)
    A = np.linspace(p0, p1, n + 1)
    V, N, U = np.zeros((n + 1, len(q), 3)), np.zeros((n + 1, len(q), 3)), np.zeros((n + 1, len(q), 2))
    for i, p in enumerate(A):
        o = np.array(h_(*kr(p, 1.0), 0)) - np.array(h_(*ZR, 0))
        for j in range(len(q)):
            V[i, j] = h_(*kr(p, R[j]), Y[j])
            m = o * dy[j] + np.array([0, -dr[j], 0])
            N[i, j] = m / np.linalg.norm(m)
            U[i, j] = (math.radians(p0 - p) * RR, q[j])
    g.grid('Biber', V, N, U, age=alt, ash=1.0)


def rundbaudach(g):
    r = RR - .02
    ringdach(g, [(r + d, y) for d, y in zip(MA[0], MA[1])][:-1] + [(26.55, 16.64)], PH + 3, -PH - 3)
    ringdach(g, [(26.86, 16.72), (26.30, 17.15), (23.80, 20.46)], PH + 5, -PH - 5)
    ringdach(g, [(24.10, 20.56), (23.50, 20.95), (22.75, 21.75), (22.0, 22.85), (21.0, 23.80), (20.0, 24.30), (18.0, 24.68)], 37.5, -37.5)
    for r0, y in ((26.55, 16.62), (23.80, 20.46)):                 # dunkle Blechsimse unter den Absätzen
        g.sweep(RB, [E_(*p) for p in zug(r0, PH + 2, -PH - 2)], [(-.05, y - .12), (.10, y - .08), (.34, y + .04), (.36, y + .12), (.05, y + .16)], caps=False, **N0)
    for rr, y in ((26.98, 14.60), (25.95, 17.62), (23.30, 21.16)):
        P = [h_(*kr(p, rr + .10), y) for p in np.linspace(34, -34, 25)]
        for a, b in zip(P, P[1:]):
            fang(g, np.array(a), np.array(b), .20)


# ---------------------------------------------------------------- Nordflügel und Anbau
def nordfluegel(g):
    weissgurt(g, UN[:5])
    ku_ = [W_(*UN[i:i + 2]) for i in range(4)]
    X = [(27.45, -6.27)], [(29.6, b) for b in (-8.45, -12.0, -15.55)], [], [(27.7 - .0242 * k * 2.95, -22.75 - 2.95 * k) for k in range(8)]
    for i, u in enumerate(ku_):
        U = []
        for a, b in X[i]:
            q = lage(u, a, b)
            U.append(fz(g, u, q, 1.10, 2.42, reihen=4, bank='breit'))
            if i == 3:
                U.append(kellerbogen(g, u, q))
        yb = min(gelaende.belag(*(np.array(u.xz(s, .4)) + (OX, OZ))) for s in (.3, u.L / 2, u.L - .3)) + .32
        wandfelder(g, u, 0, u.L, U, 0, FUSS, 2.80)
        sockel(g, u, 0, u.L, yb, 0, U)
    # Vorbau nur erdgeschosshoch, sein flaches Dach stößt an die Seitenwand (Befliegung: 3,2 m)
    deckel(g, [(25.10, -6.40), (29.55, -6.40), (29.55, -17.75), (27.80, -20.60), (25.10, -20.90)], 3.17)
    ko_ = [W_(*UNO[i:i + 2]) for i in range(3)]
    for o, A in zip(ko_, ([(25.15, -17.4)], [], X[3])):
        wandfelder(g, o, 0, o.L, [e for p in A for e in fluegelachse(g, o, lage(o, *p))], 0)
    fallrohr(g, ko_[0], ko_[0].L - .25, y0=3.2, gurt_=None)
    fallrohr(g, ko_[2], ko_[2].L - .25)
    # Rückseite über dem Anbau, Treppenhausbogen gespiegelt
    r = W_(*UNO[3:5])
    V = [fz(g, r, lage(r, a, -45.6), *FS[3], reihen=5) for a in (25.95,)]
    wandfelder(g, r, 0, r.L, V, 0, 3.1)
    b = W_(*UNO[4:], glatt=True)
    V = [fz(g, b, b.L * q, y0, y1, br=.98, reihen=n) for q, y0, y1, n in ((.49, 11.38, 12.86, 5), (.86, 4.6, 6.1, 5), (.86, 7.7, 9.2, 5))]
    wandfelder(g, b, 0, b.L, V, 0, 3.1)
    u = W_(*UN[5:], glatt=True)
    wandfelder(g, u, 0, u.L, [], 0, FUSS, 3.18)
    fallrohr(g, b, b.L - .30, 0)
    anbau(g)


def anbau(g):
    """zweigeschossiger Anbau mit flachem Dach hinter dem Nordflügel"""
    P = [(27.18, -45.4), (27.17, -53.21), (11.07, -50.72), (10.05, -46.95)]
    q = [W_(*P[i:i + 2]) for i in range(3)]
    for i, w in enumerate(q):
        ops = []
        n = (2, 5, 0)[i]
        for k in range(n):
            s = w.L * (k + .5) / n
            for y0, y1, r in ((-.75, .15, 2), (.95, 2.35, 4), (4.55, 6.15, 5), (7.45, 9.05, 5)):
                if i == 1 and k == 2 and y1 < 3:
                    continue
                ops.append(fz(g, w, s, y0, y1, br=1.02, reihen=r, bank='schmal'))
        if i == 1:
            s = w.L / 2
            x, z = w.xz(s, .4)
            y = gelaende.belag(x + OX, z + OZ)
            ops.append(haustuer(g, w, s, 1.20, y + .12, 1.35))
        if i == 1:                                                 # Tür und Fensterreihen haben verschiedene Höhen, daher getrennte Felder
            k = [0, w.L * .4, w.L * .6, w.L]
            for u, v in zip(k, k[1:]):
                wandfelder(g, w, u, v, [o for o in ops if u < o.c < v], 0, FUSS, 10.55)
        else:
            wandfelder(g, w, 0, w.L, ops, 0, FUSS, 10.55)
        yb = min(gelaende.belag(*(np.array(w.xz(s, .4)) + (OX, OZ))) for s in (.3, w.L / 2, w.L - .3)) + .32
        sockel(g, w, 0, w.L, yb, 0, ops)
    s = W_((26.80, -45.4), (27.18, -45.4))                         # Stirn: Der Anbau steht zwei Handbreit vor der Flügelwand
    g.rect(s, 0, s.L, 2.9, 10.55, 0, PW, **KW)
    weissgurt(g, P)
    Q = [E_(*p) for p in P]
    g.sweep(PW, Q, [(0, 10.12), (.05, 10.16), (.05, 10.26), (.16, 10.40), (.20, 10.42), (.20, 10.54)], **KG)
    g.sweep(RB, Q, [(.14, 10.52), (.27, 10.52), (.30, 10.58), (.30, 10.68), (-.35, 10.74), (-.35, 10.6)], **N0)
    deckel(g, P + [(16.0, -44.0), (27.0, -44.0)], 10.62)
    fallrohr(g, q[1], q[1].L - .3, 0, y1=10.0)
    for a, b, l, k, h in ((23.0, -48.8, .9, .6, .9), (17.0, -48.6, .5, .5, 1.1)):
        R = [E_(a + i * l, b + j * k) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        R = R if flaeche2(R) < 0 else R[::-1]
        g.sweep('Zink', R, [(0, 10.6), (0, 10.6 + h)], closed=True, **N0)
        g.poly('Zink', [(x, 10.6 + h, z) for x, z in R], n=(0, 1, 0), **N0)


def norddach(g):
    """Mansarde und Pultdach, das bis an die Nordwand des Bühnenhauses ansteigt; hinten endet es an einer Giebelwand (Befliegung)"""
    traufe(g, UNO)
    R = [(16.0, UNO[2][1])] + UNO[2:] + [(14.2, -43.0)]
    k = steil(g, R)
    y0, y1, y2, y3 = KNICK + .07, 19.50, 20.47, 23.65
    a0, a1 = 16.0, k[1][0]
    b1, b2, b3, bg = k[1][1] - 2.45, -25.50, -28.70, -42.40
    p1, p2 = a1 - 3.17, 22.0
    f = lambda q, y: h_(*q, y)
    V = [((a0, k[1][1]), k[1], y0), ((a0, b1), (p1, b1), y1), ((a0, b2), (p2, b2), y2), ((a0, b3), (a0 + .02, b3), y3)]
    for (a, b, u), (c, d, v) in zip(V, V[1:]):                       # zur Dachterrasse geneigt
        patch(g, f(a, u), f(b, u), f(c, v), f(d, v), m=4, alt=.36)
    q1, q2 = (p1 - .42, bg), (p2 - .42, bg)
    for (a, b, u), (c, d, v) in zip([(k[1], k[2], y0), ((p1, b1), q1, y1), ((p2, b2), q2, y2)], [((p1, b1), q1, y1), ((p2, b2), q2, y2), ((a0, b3), (a0, bg), y3)]):
        patch(g, f(a, u), f(b, u), f(c, v), f(d, v), m=8, alt=.34)
    z = lambda p: (min(max(p[0], 14.2), q1[0]), bg)
    for i in range(2, len(k) - 1):                                  # hintere Schräge
        patch(g, f(k[i], y0), f(k[i + 1], y0), f(z(k[i]), y1), f(z(k[i + 1]), y1), m=3, alt=.38)
    g.poly(PW, [f(q1, y1 - .3), f((a0, bg), y1 - .3), f((a0, bg), y3), f(q2, y2), f(q1, y1)], n=(-N_[0], 0, -N_[1]), age=.4, ash=0)
    g.poly(PW, [f((a0, TH + .4), y1 - 1.2), f((a0, bg), y1 - 1.2), f((a0, bg), y3), f((a0, TH + .4), y3)], n=(-T_[0], 0, -T_[1]), age=.4, ash=0)      # freie Seite hinter dem Bühnenhaus
    for a, b, u, v in ((q1, q2, y1, y2), (q2, (a0, bg), y2, y3)):
        g.tube(RB, [f(a, u + .03), f(b, v + .03)], .09, 6, **N0)
    for a, b, u, v in ((k[1], (p1, b1), y0, y1), ((p1, b1), (p2, b2), y1, y2), ((p2, b2), (a0, b3), y2, y3), (k[2], q1, y0, y1)):
        first(g, f(a, u + .02), f(b, v + .02))
    zwischentrakt(g, 1, -25.95)
    w = W_(*UNO[2:4])
    for q in range(4):
        schleppgaube(g, w, 3.6 + 5.9 * q)
    schleppgaube(g, W_(*UNO[3:5]), 1.55)
    x, _, z = h_(18.8, -42.3, 0)                                    # Lüfterrohr an der Giebelwand
    g.lathe('Zink', (x, z), [(.62, 17.5), (.62, 23.9), (.70, 23.9), (.70, 24.05), (0, 24.15)], 16, **N0)


# ---------------------------------------------------------------- Bühnenhaus
TU = [(TS, TV), (TN, TV), (TN, TH), (TS, TH)]                      # von oben im Umlaufsinn der Hauptfront
YS, YE, YK, YF = 28.20, 30.80, 34.55, 39.80                        # Laufsteg, Traufe, Knick, First


def turm(g):
    W4 = [W_(TU[i], TU[(i + 1) % 4]) for i in range(4)]            # vorn, Nord, hinten, Süd
    for i, w in enumerate(W4):
        schmal = i % 2 == 1
        g.panel(w, 0, w.L, 16.9, YS - .10, [], 0, PW, dy=3.0, **KW)
        m = w.L / 2
        ax = [m + 4.4 * k for k in (-1, 0, 1)] if schmal else [m + 4.0 * k for k in range(-3, 4)]
        d = -.32 if schmal else -.10
        ops = []
        for s in ax:
            o = Op(s, 1.30, 28.72, 29.66, 'oval', n=22)
            g.raum = 2
            g.fenster(w, o, .22, d=d, frame=[(.27, 0), (.27, .05), (.20, .08), (.10, .05), (.03, .05), (0, .03)], mat=PW, cols=4, rows=3, bar=.035, rahmen=.05, glas='GlasHaus', holz=HF, **KG)
            g.raum = 0
            ops.append(o)
        g.panel(w, -d if schmal else 0, w.L + (d if schmal else 0), YS - .1, YE + .05, ops, d, PW, **KW)
        # gerahmte Felder und flache Pfeiler zwischen den Fenstern
        g_ = (ax[1] - ax[0]) / 2
        for s in ax:
            a, b = s - g_ + .55, s + g_ - .55
            g.sweep(PW, [(a, 28.42), (a, 30.02), (b, 30.02), (b, 28.42)], [(.05, d), (.05, d + .04), (0, d + .04), (0, d)], w=w, plane='v', closed=True, **KP)
        for s in [ax[0] - g_] + [x + g_ for x in ax]:
            q0, q1 = max(-d if schmal else 0, s - .38), min(w.L + (d if schmal else 0), s + .38)
            if q1 > q0:
                flaeche(g, w, q0, q1, YS, 30.20, d, d + .07, KP, 'flr')
                flaeche(g, w, q0 - .04, q1 + .04, 30.05, 30.20, d + .02, d + .12, KG, 'flrtb')
        if schmal:                                                 # Laufsteg mit Geländer
            q = [_r(w, x, YS + 1.02, .30) for x in np.linspace(.05, w.L - .05, 9)]
            g.tube('Eisen', q, .022, 5, **N0)
            g.tube('Eisen', [p - np.array([0, .82, 0]) for p in map(np.array, q)], .015, 5, **N0)
            vor, g.grp = g.grp, 'nah'
            for x in np.linspace(.05, w.L - .05, int(w.L / .14)):
                g.tube('Eisen', [_r(w, x, YS + .20, .30), _r(w, x, YS + 1.02, .30)], .009, 4, **N0)
            g.grp = vor
            for x in np.linspace(.05, w.L - .05, 9):
                g.tube('Eisen', [_r(w, x, YS, .30), _r(w, x, YS + 1.02, .30)], .02, 5, **N0)
            for x in (.05, w.L - .05):
                g.tube('Eisen', [_r(w, x, YS + 1.02, .30), _r(w, x, YS + 1.02, d)], .02, 5, **N0)
    Q = [E_(*p) for p in TU]
    g.sweep(PW, Q, [(0, 27.50), (.05, 27.54), (.05, 27.72), (.10, 27.76), (.10, 27.92), (.24, 27.98), (.38, 28.02), (.40, 28.06), (.40, 28.16)], closed=True, **KG)
    g.sweep('Zink', Q, [(.42, 28.13), (.42, 28.17), (-.46, 28.22)], closed=True, **N0)
    g.sweep(PW, Q, [(0, 30.18), (.04, 30.20), (.04, 30.34), (.12, 30.44), (.30, 30.52), (.34, 30.56), (.34, 30.68), (.42, 30.74), (.46, 30.80), (-.3, 30.84)], closed=True, **KG)
    for i in (1, 3):                                               # Schließt den Rücksprung hinter dem Laufsteg nach oben
        w = W4[i]
        g.box(w, 0, w.L, 30.16, 30.24, -.46, .02, PW, faces='b', **KG)
        for x, q in ((0, 'r'), (w.L, 'l')):
            g.box(w, x - (.0 if x == 0 else .45), x + (.45 if x == 0 else 0), YS, 30.2, -.46, 0, PW, faces='f' + q, **KW)
    # Dach: geschweifte Mansarde, Knick mit Blechsims, Walmdach
    ma = ([.56, .20, -.34, -1.02, -1.62], [30.82, 31.20, 32.05, 33.30, YK])
    g.sweep('Biber', [E_(*p) for p in versatz(TU, .56, True)], [(-.10, 30.80), (.02, 30.81), (.02, 30.88)], closed=True, age=.5, ash=0)
    g.sweep(RB, [E_(*p) for p in versatz(TU, .56, True)], [(-.16, 31.06), (-.04, 31.01), (.03, 31.04), (.05, 31.14), (.02, 31.14), (-.04, 31.07), (-.18, 31.14)], closed=True, **N0)
    k = steil(g, TU, ma, True)
    k = versatz(TU, -1.50, True)
    y0 = YK + .07
    U, V = (-9.0, -32.75), (8.3, -32.75)
    for a, b, c, d in ((k[0], k[1], U, V), (k[1], k[2], V, V), (k[2], k[3], V, U), (k[3], k[0], U, U)):
        patch(g, h_(*a, y0), h_(*b, y0), h_(*c, YF), h_(*d, YF), m=8, alt=.34)
    for a, c in ((k[0], U), (k[1], V), (k[2], V), (k[3], U)):
        first(g, h_(*a, y0 + .02), h_(*c, YF + .02))
    first(g, h_(*U, YF + .03), h_(*V, YF + .03))
    # weißer Fensterkasten der Rückseite
    w = W4[2]
    s0, s1 = lage(w, 8.0, TH), lage(w, -10.3, TH)
    g.box(w, s0, s1, 31.7, 35.25, -3.4, .02, PW, faces='flr', **KP)
    n = 7
    for i in range(n):
        a = s0 + (s1 - s0) * (i + .5) / n
        g.rect(w, a - .85, a + .85, 32.75, 34.45, .03, SH, **KG)
        g.sweep(PW, [(a - .85, 32.75), (a - .85, 34.45), (a + .85, 34.45), (a + .85, 32.75)], [(.07, .02), (.07, .06), (0, .06), (0, .03)], w=w, plane='v', closed=True, **KP)
    g.sweep(RB, [(s0, -3.4), (s0, .02), (s1, .02), (s1, -3.4)], [(-.02, 35.10), (.12, 35.16), (.12, 35.28), (-.4, 35.36)], w=w, **N0)
    g.poly(RB, [_r(w, s0, 35.33, 0), _r(w, s1, 35.33, 0), _r(w, s1, 36.6, -3.9), _r(w, s0, 36.6, -3.9)], n=(0, 1, 0), **N0)
    # Fahnenmasten, Fallrohre, Leiter
    for i, (a, b) in enumerate(((TS - .15, TV + .15), (TN + .15, TV + .15), (TN + .15, TH - .15), (TS - .15, TH - .15))):
        x, z = E_(a, b)
        g.tube(HF, [(x, YS, z), (x, 37.2, z)], .045, 7, **N0)
        g.lathe('Gold', (x, z), [(0, 37.15), (.08, 37.24), (0, 37.34)], 8, **N0)
        fahne(g, x, z, 35.0, 37.0, i)
    for w, s in ((W4[0], .45), (W4[0], W4[0].L - .45), (W4[2], .45), (W4[2], W4[2].L - .45)):
        fallrohr(g, w, s, 0, y1=30.0, y0=17.3, gurt_=YS - .02, aus=.48)
    w = W4[3]
    s = lage(w, TS, -38.6)
    for q in (-.24, .24):
        g.tube('Zink', [_r(w, s + q, 17.6, .20), _r(w, s + q, 29.2, .20)], .022, 5, **N0)
    vor, g.grp = g.grp, 'nah'
    for y in np.arange(17.9, 29.0, .30):
        g.tube('Zink', [_r(w, s - .24, y, .20), _r(w, s + .24, y, .20)], .012, 4, **N0)
    for y in np.arange(20.0, 29.0, .95):
        g.tube('Zink', [_r(w, s - .24, y, .20)] + [_r(w, s - .36 * math.cos(t), y, .36 + .42 * math.sin(t)) for t in np.linspace(.2, math.pi - .2, 8)] + [_r(w, s + .24, y, .20)], .012, 4, **N0)
    for q in (-.3, 0, .3):
        g.tube('Zink', [_r(w, s + q, 20.0, .78 - abs(q) * .4), _r(w, s + q, 28.9, .78 - abs(q) * .4)], .010, 4, **N0)
    g.grp = vor


def fahne(g, x, z, y0, y1, k):
    """schmale gelbe Fahne, leicht im Wind"""
    d = np.array([math.cos(.6 + .15 * k), math.sin(.6 + .15 * k)])
    U, Y = np.linspace(0, .95, 7), np.linspace(y0, y1, 6)
    V = np.array([[(x + d[0] * u - d[1] * .13 * math.sin(4.5 * u + .6 * y + k) * u, y - .16 * u, z + d[1] * u + d[0] * .13 * math.sin(4.5 * u + .6 * y + k) * u) for y in Y] for u in U])
    N = np.broadcast_to(np.array([-d[1], 0, d[0]]), V.shape)
    uv = np.stack(np.meshgrid(U, Y, indexing='ij'), -1)
    g.grid('BannerGelb', V, N, uv, age=.2, ash=0)
    g.grid('BannerGelb', V[::-1], -N, uv, age=.2, ash=0)


def flachdaecher(g):
    """Lüftungszentrale auf dem nördlichen Flachdach: langer weißer Kasten mit zwei Reihen Ventilatoren"""
    def kiste(a0, a1, b0, b1, y0, y1, mat=PW):
        P = ring((a0, b0), (a1, b0), (a1, b1), (a0, b1))
        P = P if flaeche2(P) < 0 else P[::-1]
        g.sweep(mat, P, [(0, y0), (0, y1)], closed=True, **N0)
        g.poly(mat, [(x, y1, z) for x, z in P], n=(0, 1, 0), **N0)
    kiste(11.6, 14.4, -22.7, -10.8, FD - .1, 22.45)
    for i in range(6):
        for a in (12.35, 13.65):
            x, _, z = h_(a, -11.8 - 1.98 * i, 0)
            g.lathe('Eisen', (x, z), [(.50, 22.45), (.50, 22.57), (.44, 22.57), (.44, 22.48), (0, 22.48)], 12, **N0)


def kollision(g):
    g.kol(ring(*zug(RR - EGR, n=15), (-15.3, -24), (16.9, -24)), -3, 2.7)
    g.kol(ring(*zug(RR, n=15), (-15.3, -24), (16.9, -24)), 2.7, 17)
    g.kol(ring(*UN[:4], (25.3, -20.7)), -3, 3.2)
    g.kol(ring((25.3, -14.0), (25.3, -20.7), *UN[3:], (16.9, -14.0)), -3, 17)
    g.kol(ring((27.18, -45.4), (27.17, -53.21), (11.07, -50.72), (10.3, -47.9), (16.0, -44)), -3, 10.7)
    g.kol(ring(*TU), 16, 35)


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(-1.2, 0), (16.0, .6), (20.8, .55), (28.2, 1.0), (34.55, 1.3), (39.8, 1.4)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    rundbau(g)
    rundbaudach(g)
    nordfluegel(g)
    norddach(g)
    turm(g)
    flachdaecher(g)
    kollision(g)
    return g


@gehoben(HOEHEN)
def strahler():
    """Nachts bleibt die Rückseite dunkel; nur die Südseite des Bühnenhauses ist angestrahlt"""
    return [((*h_(-24.0, b, 17.9),), 320.0) for b in (-28.5, -36.5)]
