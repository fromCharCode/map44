"""Kopfbauten des Finanzministeriums, gemeinsame Teile für den Carolaplatz (Ost, q = 1) und die Seite zur Staatskanzlei (West, q = -1).

Belegt: Grundriss und Firsthöhen aus LoD2, Achsen und Höhen aus der gelösten Kamera am Carolaplatz (rund ±0,15 m), Ostportal nach einem
frontalen Nahfoto, Westseite nach drei Schrägfotos hinter Bäumen. Angenommen: Westportal unter dem Zwillingsfenster in den Einzelheiten,
Nordrisalite wie an der Elbseite, wo Bäume sie auf den Fotos verdecken, Form der Eckzier.
"""
from finanzlib import *

KI, KA, KV = 51.30, 69.90, 33.65                            # innere und äußere Flucht, Flucht der Schmalseiten
RM, RB, RV = 60.50, 4.05, 35.10                             # Giebelrisalite: Mitte, halbe Breite, Flucht
TO, TW, TB = 74.85, 72.15, 8.80                             # Seitenrisalit: Flucht Ost und West, halbe Breite
EIN, EP = .55, 6.85                                         # Rücksprung zwischen den Eckpfeilern des Seitenrisalits, deren Innenkante
VS, VN = 32.10, -31.90                                      # Anschluss an Süd- und Nordflügel
AX = [30.5 - 4.06 * i for i in range(6)]
SA, SR = 5.95, 5.40                                         # Seitenachsen neben den Giebelrisaliten und im Seitenrisalit
GE = 24.25                                                  # Oberkante Hauptgesims
DV = .50                                                    # Vorsprung des Ostportals vor das Erdgeschoss


def front(q):
    T = TO if q > 0 else TW
    P = [(KI, VS), (KI, KV), (RM - RB, KV), (RM - RB, RV), (RM + RB, RV), (RM + RB, KV), (KA, KV), (KA, TB), (T, TB), (T, -TB), (KA, -TB), (KA, -KV),
         (RM + RB, -KV), (RM + RB, -RV), (RM - RB, -RV), (RM - RB, -KV), (KI, -KV), (KI, VN)]
    return Front(P if q > 0 else [(-u, v) for u, v in P[::-1]])


def unterfront(F):
    """Umriss von Unter- und Erdgeschoss am Carolaplatz: der Risalit springt zwischen den Eckpfeilern zurück"""
    P = F.P
    return Front(P[:9] + [(TO, EP), (TO - EIN, EP), (TO - EIN, -EP), (TO, -EP)] + P[9:])


def stirn(q):
    """Umriss ohne die Giebelrisalite: Wandflucht der Obergeschosse"""
    T = TO if q > 0 else TW
    P = [(KI, VS), (KI, KV), (KA, KV), (KA, TB), (T, TB), (T, -TB), (KA, -TB), (KA, -KV), (KI, -KV), (KI, VN)]
    return Front(P if q > 0 else [(-u, v) for u, v in P[::-1]])


# ---------------------------------------------------------------- Unterbau
def sockelzone(g, q, F, alt, ost):
    if ost:
        F = unterfront(F)
    n = F.n
    i_ = lambda i: (i if i < 8 else i + 4 if i > 8 else 10) if ost else n - 1 - i
    z = lambda c: (q * c, dict(br=.62, kl=.62))
    for i, ug, eg in ((0, [], []), (1, [RM - SA], [RM - SA]), (2, [], []), (3, None, None), (4, [], []), (5, [RM + SA], [RM + SA]),
                      (11, [RM + SA], [RM + SA]), (12, [], []), (13, None, None), (14, [], []), (15, [RM - SA], [RM - SA]), (16, [], [])):
        if ug is None:
            ug_, eg_ = [z(RM - .72), z(RM + .72)], [(q * RM, {}, zwilling)]
        else:
            ug_, eg_ = [q * c for c in ug], [q * c for c in eg]
        unterbau_(g, F, i_(i), ug_, eg_, alt=alt, seed=200 + 9 * i + q)
    for i, v in ((6, 1), (10, -1)):
        A = [v * a for a in AX]
        unterbau_(g, F, i_(i), A, A, alt=alt, seed=300 + i + q)
    for i in (7, 9):
        unterbau_(g, F, i_(i), [], [], alt=alt, seed=320 + i + q)
    j = i_(8)
    if ost:
        G = [(-6.42, -4.42), (-PA + .02, PA - .02), (4.42, 6.42)]
        unterbau_(g, F, j, [], [], ganz=G, alt=alt, seed=340)
        for i in (8, 9, 11, 12):
            unterbau_(g, F, i, [], [], alt=alt, seed=342 + i)
        L = F.teile([(j, -PA, PA)])
        glied(g, L, SOCKEL, .62, 'Bossen')
        glied(g, F.teile([(j, -6.42, -4.42), (j, -PA, PA), (j, 4.42, 6.42)]), SBAND, .50)
        glied(g, [F.P], GURT, .45)
        ostportal(g, F, j, alt)
    else:
        unterbau_(g, F, j, [-SR, SR], [-SR, SR, (0, {}, zwilling)], ganz=[], alt=alt, seed=341)
        L = F.teile([(j, -1.95, 1.95)])
        glied(g, L, SOCKEL, .66, 'Bossen')
        glied(g, F.teile([(j, -2.05, 2.05)]), SBAND, .55)
        glied(g, [F.P], GURT, .50)
        westportal(g, F, j, alt)


# ---------------------------------------------------------------- Obergeschosse
def obergeschosse(g, q, F, D, dk):
    n = F.n
    i_ = lambda i: i if q > 0 else n - 1 - i                # Seiten des vollen Umrisses
    d_ = lambda i: i if q > 0 else D.n - 1 - i              # Seiten ohne Giebelrisalite
    du, wa, he = DUNKEL + dk * 1.9, WAND + dk * 2.0, HELL + dk * .6
    pi = he + .06 if q > 0 else .66                         # Pilaster und Säulen der Westseite sind fast schwarz
    # Schmalseiten zur Elbe und zur Straße
    for k, j in ((1, 3), (7, 13)):
        w = D.wand(d_(k))
        m = sn(w, q * RM)
        ops = []
        for e in (-1, 1):
            s = sn(w, q * (RM + e * SA))
            ops += og1_gerade(g, w, s, 1.58, alt=he)
            ops += gruppe(g, w, s, .98, .40, alt=he, sturz=.30, bank=.14)
            a, b = sorted((sn(w, q * (RM + e * 2.86)), sn(w, q * (RM + e * 4.22))))
            quaderstreifen(g, w, a, b, .10, alt=wa + .05, seed=int(40 + e + k))
        ops += gruppe(g, w, m, 1.44, .36, 3, F1, .18, alt=he, bank=.12)
        ops += gruppe(g, w, m, 1.06, .44, 3, F2, .25, alt=he, bank=.14)
        entlastung(g, w, m, 2.55)
        og_wand(g, D, d_(k), ops, alt=wa)
        for c, f in ((KI, (True, False)), (KA, (False, True))):
            a, b = sorted((q * c, q * (c + (2.05 if c == KI else -2.05))))
            quaderpfeiler(g, D, d_(k), a, b, alt=du, seed=int(c) + k, ecke=f if q > 0 and k == 1 or q < 0 and k == 7 else f[::-1])
        wf = F.wand(i_(j))
        for e in (-1, 1):
            ion_saeule(g, wf, sn(wf, q * (RM + e * 3.42)), -.56, alt=he + .05 + dk)
        # Untersicht des Gebälks mit kleinen Rundleuchten
        v = 1 if k == 1 else -1
        P = [wf.xz(0, 0), wf.xz(wf.L, 0), wf.xz(wf.L, -(RV - KV)), wf.xz(0, -(RV - KV))]
        flaeche(g, 'Stone', [(P[i][0], AR, P[i][1]) for i in (3, 2, 1, 0)], unten=True, age=he + .1, ash=0)
        flaeche(g, 'Stone', [(p[0], OG0 - .01, p[1]) for p in P], age=.5, ash=0)
        if not lmlib.GROB:
            for i in range(5):
                x, z = wf.xz(wf.L / 2 + (i - 2) * 1.05, -.95)
                g.lathe('Eisen', (x, z), [(0, AR - .10), (.10, AR - .09), (.13, AR - .03), (.13, AR + .01)], 10, **N0)
    # kurze Anschlüsse an die Flügel
    for k in (0, 8):
        og_wand(g, D, d_(k), [], alt=wa)
        w = D.wand(d_(k))
        quaderpfeiler(g, D, d_(k), *((v_ := (KV if k == 0 else -KV)), v_ - math.copysign(1.2, v_)), alt=du, seed=70 + k, ecke=((False, True) if q > 0 else (True, False)) if k == 0 else ((True, False) if q > 0 else (False, True)))
    # Längsseiten mit sechs Achsen und ionischen Pilastern
    for k, v in ((2, 1), (6, -1)):
        w = D.wand(d_(k))
        ops = []
        for a in AX:
            s = sn(w, v * a)
            ops += og1_gerade(g, w, s, 1.53, alt=he)
            ops += gruppe(g, w, s, alt=he, sturz=.28)
        og_wand(g, D, d_(k), ops, alt=wa)
        for a, b in zip(AX, AX[1:]):
            ion_pilaster(g, w, sn(w, v * (a + b) / 2), alt=pi)
        a, b = sorted((v * KV, v * (KV - 1.92)))
        links = (v > 0) == (q > 0)
        quaderpfeiler(g, D, d_(k), a, b, alt=du, seed=80 + k, ecke=(links, not links))
        g2 = [v * KV - v * 1.92] + [x for a, b in zip(AX, AX[1:]) for x in (v * (a + b) / 2 + v * .5, v * (a + b) / 2 - v * .5)] + [v * TB]
        for a, b in zip(g2[::2], g2[1::2]):
            a, b = sorted((sn(w, a), sn(w, b)))
            zug(g, [w.xz(a, 0), w.xz(b, 0)], GURT2, alt=.34 + dk)
        rohr_(g, w, sn(w, v * (TB + .28)), 24.1, stufen=((23.6, .42), (18.75, .30), (12.1, .52), (6.85, .50)), d=.14, y0=1.2)
    # Seitenrisalit
    T = TO if q > 0 else TW
    w = D.wand(d_(4))
    ein = -EIN
    ops = []
    for e in (-1, 1):
        s = sn(w, e * SR)
        ops += gruppe(g, w, s, 1.46, .4, 1, F1, .26, d=ein, alt=he, kp=.66)
        ops += gruppe(g, w, s, .82, .36, 2, F2, .24, d=ein, alt=he, sturz=.24, bank=.14)
    ops += gruppe(g, w, sn(w, 0), 1.12, .52, 3, F1, .20, d=ein, alt=he, bank=.12)
    ops += gruppe(g, w, sn(w, 0), .95, .56, 3, F2, .24, d=ein, alt=he, bank=.14, sturz=.24)
    og_wand(g, D, d_(4), ops, alt=HELL + .06 + dk * 2.2, a=-EP, b=EP, d=ein)
    for e in (-1, 1):
        a, b = sorted((e * TB, e * EP))
        links = (e > 0) == (q > 0)
        quaderpfeiler(g, D, d_(4), a, b, alt=du - .06, seed=90 + e, ecke=(links, not links))
        if q > 0:
            wr = D.wand(d_(4), ein)
            pilaster_(g, wr, sn(wr, e * 3.33), 1.44, .58, alt=HELL + .08)
        else:
            ion_saeule(g, w, sn(w, e * 3.35), -.42, alt=pi)
        a, b = sorted((sn(w, e * EP), sn(w, e * (EP + .02))))
        wange(g, w, a, b, OG0, AR, ein, .16, du, 'r' if a < w.L / 2 else 'l', ash=1)
    if ein:
        a, b = 0.6, w.L - .6
        p = lambda s, d, y: (w.xz(s, d)[0], y, w.xz(s, d)[1])
        flaeche(g, 'Stone', [p(a, ein, AR), p(b, ein, AR), p(b, .05, AR), p(a, .05, AR)], unten=True, age=.45, ash=0)
        if q < 0:                                            # im Osten springt der Gurt mit zurück und schließt oben selbst ab
            flaeche(g, 'Stone', [p(a, .05, OG0 - .01), p(b, .05, OG0 - .01), p(b, ein, OG0 - .01), p(a, ein, OG0 - .01)], age=.6, ash=0)
    for k in (3, 5):
        w = D.wand(d_(k))
        og_wand(g, D, d_(k), [], alt=wa)
        vorn = (k == 3) == (q > 0)                           # freie Ecke rechts oder links
        a, b = sorted((q * T, q * (T - 1.62)))
        quaderpfeiler(g, D, d_(k), a, b, alt=du, seed=95 + k, ecke=(not vorn, vorn))


# ---------------------------------------------------------------- Dach
def dach(g, q, F, D, dk):
    hauptgesims(g, [F.P], alt=.48 + dk)
    ecken = [(q * KI, KV), (q * KA, KV), (q * KA, -KV), (q * KI, -KV)]
    U = ecken if q > 0 else ecken[::-1]                      # Südfront von links nach rechts beginnend, für West rückwärts
    if q < 0:
        U = [(q * KA, KV), (q * KI, KV), (q * KI, -KV), (q * KA, -KV)]
    R = Front(U, zu=True)
    posten = []
    for i in range(4):
        w = R.wand(i)
        if abs(w.L - (KA - KI)) < .1:
            posten += [(w, sn(w, q * (RM + e * 4.9))) for e in (-1, 1)]
    g.sweep('Stone', U, ATTIKA, age=SCHWARZ - .10, ash=0, closed=True)
    for w, s in posten:
        block(g, w, s - .55, s + .55, 24.32, 25.12, -.6, -.08, SCHWARZ - .2, faces='flrt')
    palmetten(g, versetzt(U, -.62, True) + [versetzt(U, -.62, True)[0]], 25.06)
    x0, x1 = sorted((q * (KI + .60), q * (KA - .60)))
    r0 = (x0, -KV + .60, x1, KV - .60)
    y0, y1, y2 = 25.02, 32.05, 33.35
    e0 = 5.2
    a, b = sorted((q * (KI + e0), q * (KA - e0)))
    r1 = (a, -KV + e0, b, KV - e0)
    walm(g, r0, y0, r1, y1)
    K = [(r1[0], r1[3]), (r1[2], r1[3]), (r1[2], r1[1]), (r1[0], r1[1])]
    dachkante(g, K, y1 + .05, zu=True)
    a, b = sorted((q * (KI + e0 + 3.4), q * (KA - e0 - 3.4)))
    r2 = (a, -KV + e0 + 3.4, b, KV - e0 - 3.4)
    walm(g, (r1[0] + .3, r1[1] + .3, r1[2] - .3, r1[3] - .3), y1 + .22, r2, y2, mat=SCHIEFER, alt=.5, grat=False)
    flachdach(g, r2, y2)
    G = [(x - math.copysign(.12, x - q * RM), z - math.copysign(.12, z)) for x, z in K]
    firstgitter(g, G + [G[0]], y1 + .20, h=.85)
    zg = abs(G[0][1])
    for x in sorted({p[0] for p in G}):
        for v in (0, 3.6, zg - 8.8, zg - 4.4, zg):
            for e in ((1, -1) if v else (1,)):
                gitterpfosten(g, x, v * e, y1 + .18, gross=v == 0)
    for e in (-1, 1):
        gitterpfosten(g, (G[0][0] + G[1][0]) / 2, e * zg, y1 + .18, gross=True)
    # Zierkamm auf den Graten
    for c, d in zip([(r0[0], r0[3]), (r0[2], r0[3]), (r0[2], r0[1]), (r0[0], r0[1])], K):
        kamm(g, (c[0], y0, c[1]), (d[0], y1, d[1]))
    # Dachflächenfenster paarweise je Achse
    nei = lambda y: .60 + (y - y0) / (y1 - y0) * (e0 - .60)
    for i in range(4):
        w = R.wand(i)
        if abs(w.L - 2 * KV) < .1 and abs(abs(w.xz(0, 0)[0]) - KA) < .1:
            for v in (1, -1):
                for a in AX:
                    for e in (-.56, .56):
                        dachfenster(g, w, sn(w, v * a + e), 27.45, nei)
    # Giebel
    n = F.n
    i_ = lambda i: i if q > 0 else n - 1 - i
    lauf = lambda y: nei(y)
    for i in (3, 13):
        w = F.wand(i_(i))
        schraeggiebel(g, w, w.L / 2, RB, GE, 27.0, k=.62, hinten=(RV - KV + lauf(27.0) + .1, RV - KV + .75), alt=.55 + dk)
        if not lmlib.GROB:                                   # gerahmtes leeres Giebelfeld
            m, y, h = w.L / 2, GE + .24, 1.30
            b_ = h / ((27.0 - GE) / (RB + 1.12))
            g.sweep('Stone', [(m - b_, y), (m, y + h), (m + b_, y)], [(.0, -.28), (.0, -.21), (-.08, -.19), (-.12, -.27)], w=w, plane='v', closed=True, age=HELL + .1, ash=0)
    w = F.wand(i_(8))
    T = TO if q > 0 else TW
    sp = 28.55
    schraeggiebel(g, w, w.L / 2, TB, GE, sp, k=.95, hinten=(T - KA + lauf(sp) + .1, T - KA + .75), konsolen=False, alt=.55 + dk)
    x, z = w.xz(w.L / 2, -.28)
    g.fig('fm_wappen', x, GE + .10, z, w.yaw(w.L / 2), 1.0)
    # Eckzier
    for u, v in ((KI, KV), (KA, KV), (KA, -KV), (KI, -KV)):
        cx, cz = q * (u + (.42 if u == KI else -.42)), v - math.copysign(.42, v)
        nx, nz = q * (-1 if u == KI else 1), math.copysign(1, v)
        g.fig('fm_eckzier', cx, 24.28, cz, math.atan2(-nx, -nz), 1.0)


@nah
def kamm(g, a, b, step=.34):
    """kleine Blechblätter auf dem Dachgrat"""
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a)
    t = (b - a) / L
    q = np.cross(t, [0, 1.0, 0])
    q /= np.linalg.norm(q)
    h = np.cross(q, t)
    n = int(L / step)
    for i in range(n):
        p = a + t * L * (i + .5) / n + h * .05
        V = np.array([p - t * .11, p + t * .11, p + t * .07 + h * .17, p + h * .24, p - t * .07 + h * .17])
        for v in (1, -1):                                    # von beiden Seiten sichtbar
            g.add(BLECH, V, np.repeat(q[None] * v, 5, 0), V[:, :2], [(0, 1, 2), (0, 2, 4), (4, 2, 3)], age=.5, ash=0)


# ---------------------------------------------------------------- Portal am Carolaplatz
def ranken(g, w, cx, cy, d, P, mat='Eisen', n=15, seg=4):
    """Schnecken aus Rundeisen: P = [(x, y, Halbmesser, Anfangswinkel, Drehung, Stärke)] rechts der Mitte, links gespiegelt"""
    for q in (-1, 1):
        for x, y, R, a0, dr, r in P:
            t = np.linspace(0, 1, n)
            K = []
            for u in t:
                a, ra = math.radians(a0 + dr * 500 * u), R * (1 - .80 * u)
                X, Z = w.xz(cx + q * (x + ra * math.cos(a)), d)
                K.append((X, cy + y + ra * math.sin(a), Z))
            g.tube(mat, K, [r * (1 - .45 * u) for u in t], seg, **N0)


def rosette(g, w, s, y, r, d, mat='Stone', alt=.3, blaetter=12):
    g.scheibe(w, s, y, [(r, d), (r, d + r * .12), (r * .86, d + r * .24), (r * .66, d + r * .10), (r * .60, d + r * .16), (r * .52, d + r * .10), (r * .26, d + r * .08), (r * .22, d + r * .24), (0, d + r * .30)], 24, mat, age=alt, ash=0)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for i in range(blaetter):
        a = 2 * math.pi * (i + .5) / blaetter
        g.box(w, s + math.cos(a) * r * .84 - r * .05, s + math.cos(a) * r * .84 + r * .05, y + math.sin(a) * r * .84 - r * .05, y + math.sin(a) * r * .84 + r * .05, d, d + r * .30, mat, faces='flrtb', age=alt, ash=0)
    g.grp = vor


def rundgitter(g, w, s, y, r, d):
    """Eisenrosette vor dem Rundfenster: zwei Reifen, Speichen mit Spitzen, Schnecken"""
    k = dict(N0)
    kreis = lambda ra, e, m=30: [(w.xz(s + ra * math.cos(a), e)[0], y + ra * math.sin(a), w.xz(s + ra * math.cos(a), e)[1]) for a in np.linspace(0, 2 * math.pi, m + 1)]
    for ra, e, st in ((r, d, .030), (r * .84, d + .04, .018), (r * .30, d + .10, .014)):
        g.tube('Eisen', kreis(ra, e), st, 5, **k)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for i in range(24):
        a = 2 * math.pi * i / 24
        p = lambda ra, e: (w.xz(s + ra * math.cos(a), e)[0], y + ra * math.sin(a), w.xz(s + ra * math.cos(a), e)[1])
        g.tube('Eisen', [p(r * .84, d + .04), p(r, d + .02), p(r * 1.16, d - .02)], [.012, .016, .004], 4, **k)
    for i in range(8):
        a = 2 * math.pi * i / 8
        for v in (-1, 1):
            t = np.linspace(0, 1, 13)
            c = s + r * .58 * math.cos(a + v * .2), y + r * .58 * math.sin(a + v * .2)
            for m_, gr in ((c, .22), ((s + r * .30 * math.cos(a + v * .22), y + r * .30 * math.sin(a + v * .22)), .13), ((s + r * .74 * math.cos(a + v * .30), y + r * .74 * math.sin(a + v * .30)), .11)):
                K = [(m_[0] + r * gr * (1 - .8 * u) * math.cos(a + v * (1.2 + 7.5 * u)), m_[1] + r * gr * (1 - .8 * u) * math.sin(a + v * (1.2 + 7.5 * u))) for u in t]
                g.tube('Eisen', [(w.xz(x, d + .06)[0], z, w.xz(x, d + .06)[1]) for x, z in K], .014, 3, **k)
        p = lambda ra, e: (w.xz(s + ra * math.cos(a), e)[0], y + ra * math.sin(a), w.xz(s + ra * math.cos(a), e)[1])
        g.tube('Eisen', [p(r * .1, d + .16), p(r * .30, d + .10), p(r * .84, d + .04)], .010, 3, **k)
    g.scheibe(w, s, y, [(.10, d + .12), (.09, d + .17), (.0, d + .21)], 10, 'Eisen', **k)
    g.grp = vor


def korb(g, w, s, br, y0, y1, d):
    """bauchiges Fenstergitter: oben gerade Stäbe mit Bogenabschluss, Brüstungsband aus Rosetten, unten ausschwingender Korb"""
    k = dict(N0)
    b = br / 2
    ym, yr = y0 + (y1 - y0) * .46, y0 + (y1 - y0) * .56
    prof = [(y1 + .12, .10), (y1 - .25, .13), (yr, .22), (ym, .32), (y0 + .75, .52), (y0 + .42, .60), (y0 + .18, .54), (y0 + .02, .34), (y0 - .02, .05)]
    p = lambda x, y, e: (w.xz(x, d + e)[0], y, w.xz(x, d + e)[1])
    aus = lambda y: float(np.interp(y, [q[0] for q in prof[::-1]], [q[1] for q in prof[::-1]]))
    wei = lambda y: 1 + .10 * (aus(y) - .13)
    if lmlib.GROB:
        for x in np.linspace(-b, b, 7):
            g.tube('Eisen', [p(s + x * wei(y), y, e) for y, e in prof[::2]], .024, 3, **k)
        return
    vor, g.grp = g.grp, 'nah'
    n = 12
    for i in range(n + 1):
        x = -b + br * i / n
        h = .20 * (1 - (x / b) ** 2)
        g.tube('Eisen', [p(s + x, y1 + h + .10, .06), p(s + x, y1 + h, .10)] + [p(s + x * wei(y), y, e) for y, e in prof[1:]], [.008, .019] + [.019] * 8, 4, **k)
    bogen = [p(s + x, y1 + .20 * (1 - (x / b) ** 2) - .06, .11) for x in np.linspace(-b, b, 13)]
    g.tube('Eisen', bogen, .022, 5, **k)
    for y in (y1 - .55, yr + .02, ym - .02, y0 + .95, y0 + .40, y0 + .08):
        e = aus(y)
        X = wei(y) * b
        g.tube('Eisen', [p(s - X, y, 0), p(s - X, y, e + .015), p(s + X, y, e + .015), p(s + X, y, 0)], .018, 4, **k)
    for i in range(4):
        x = s + (i - 1.5) * br / 4
        for y, r in (((yr + ym) / 2, .13), (y0 + .62, .17)):
            e = aus(y) + .02
            g.scheibe(w, x, y, [(r, d + e), (r * .9, d + e + .03), (r * .62, d + e + .02), (r * .5, d + e + .05), (r * .18, d + e + .03), (0, d + e + .08)], 12, 'Eisen', **k)
        t = np.linspace(0, 1, 11)
        for v in (-1, 1):
            K = [(x + v * (.10 + .085 * (1 - .8 * u) * math.cos(1.0 + 7 * u)), ym - .16 + .085 * (1 - .8 * u) * math.sin(1.0 + 7 * u)) for u in t]
            g.tube('Eisen', [p(a, y, aus(y) + .02) for a, y in K], .014, 3, **k)
            K = [(x + v * .10 * math.sin(math.pi * u), y0 + .10 + .26 * u) for u in t]
            g.tube('Eisen', [p(a, y, aus(y) + .02) for a, y in K], .014, 3, **k)
            for cy, ra, a0, dr in ((y0 + .98, .088, 2.2, 1), (y0 + .84, .070, -.6, -1), (y0 + .22, .080, 1.2, 1), (yr + .26, .080, 2.0, -1), (y1 - .30, .085, .6, 1)):
                K = [(x + v * (.10 + ra * (1 - .8 * u) * math.cos(a0 + dr * 7 * u)), cy + ra * (1 - .8 * u) * math.sin(a0 + dr * 7 * u)) for u in t]
                g.tube('Eisen', [p(a, y, aus(y) + .02) for a, y in K], .013, 3, **k)
    for e in (-1, 1):                                        # Wangen
        for y in np.linspace(y0 + .2, ym, 4):
            g.tube('Eisen', [p(s + e * b * wei(y), y, 0), p(s + e * b * wei(y), y, aus(y))], .010, 3, **k)
    g.grp = vor


def laterne(g, w, s, y, d):
    """Wandlaterne auf Konsole"""
    k = dict(N0)
    x, z = w.xz(s, d + .42)
    g.lathe('Eisen', (x, z), [(.02, y - .28), (.05, y - .20), (.03, y - .10), (.10, y), (.13, y + .03)], 8, **k)
    g.lathe('Milchglas', (x, z), [(.12, y + .03), (.21, y + .60)], 6, **k)
    g.lathe('Eisen', (x, z), [(.23, y + .59), (.24, y + .63), (.15, y + .80), (.05, y + .86), (.05, y + .92), (.09, y + .97), (.02, y + 1.06), (0, y + 1.10)], 6, **k)
    a = [w.xz(s, e) for e in (d, d + .16, d + .34, d + .42)]
    g.tube('Eisen', [(a[0][0], y - .62, a[0][1]), (a[1][0], y - .60, a[1][1]), (a[2][0], y - .42, a[2][1]), (a[3][0], y - .26, a[3][1])], .035, 6, **k)
    block(g, w, s - .06, s + .06, y - .80, y - .40, d, d + .04, 0, 'Eisen')


def holztor(g, w, s, b, y0, yk, d):
    """zweiflügliges Eichentor mit schmalen Seitenfeldern, Rund- und Ovalfenstern und schwerem Kämpfer"""
    M = 'TuerHolz'
    k = dict(N0)
    H = yk - y0
    y = lambda f: y0 + H * f
    g.rect(w, s - b, s + b, y0, yk, d, M, **k)
    u0 = b * .688                                            # Achse der Trennpfosten
    f1, f2 = .80, .565                                       # Oberkante der Flügel, Querholz unter den Rundfenstern
    # Kämpfer mit Kragsteinen
    zug(g, [w.xz(s - b, d), w.xz(s + b, d)], [(0, y(.925)), (.03, y(.93)), (.03, y(.945)), (.12, y(.96)), (.16, y(.968)), (.16, y(.985)), (.20, yk), (-.1, yk + .01)], mat=M, alt=0)
    zug(g, [w.xz(s - b, d), w.xz(s + b, d)], [(0, y(f1 - .005)), (.05, y(f1)), (.05, y(f1 + .012)), (0, y(f1 + .02))], mat=M, alt=0)
    if lmlib.GROB:
        for q in (-1, 1):
            g.scheibe(w, s + q * b * .30, y(.665), [(b * .19, d + .02), (b * .18, d + .03)], 16, 'TuerDunkel', **k)
        return
    vor, g.grp = g.grp, 'nah'
    r = lambda a, c, u, o, h=.03, f=.05: g.sweep(M, [(a, u), (a, o), (c, o), (c, u)], [(0, d), (0, d + h), (-f * .5, d + h + .012), (-f, d + h * .5), (-f - .02, d)], w=w, plane='v', closed=True, **k)
    for i in range(5):
        x = s + (i - 2) * b * .222
        block(g, w, x - .05, x + .05, y(.868), y(.930), d, d + .10, 0, M, faces='flrb')
        block(g, w, x - .035, x + .035, y(.850), y(.870), d, d + .06, 0, M, faces='flrb')
    r(s - u0 + .12, s + u0 - .12, y(.822), y(.852) + .10, .03, .05)
    g.scheibe(w, s, y(.852), [(.17, d), (.17, d + .05), (.12, d + .09), (0, d + .13)], 14, M, sq=(.85, 1.25), **k)
    for q in (-1, 1):                                        # Trennpfosten mit Maskenkonsole und Sockel
        x = s + q * u0
        block(g, w, x - .085, x + .085, y0, y(.94), d, d + .07, 0, M)
        block(g, w, x - .13, x + .13, y0, y(.075), d, d + .11, 0, M, c=.015)
        block(g, w, x - .10, x + .10, y(.795), y(.955), d, d + .16, 0, M, c=.02)
        g.scheibe(w, x, y(1.005), [(.16, d + .10), (.17, d + .18), (.12, d + .26), (.0, d + .32)], 14, M, sq=(.85, 1.5), **k)
    block(g, w, s - .035, s + .035, y0, y(f1), d, d + .06, 0, M)
    for q in (-1, 1):
        c = s + q * (u0 - .085 + .035) / 2
        h = (u0 - .085 - .035) / 2 - .05
        # Rundfenster in quadratischem Rahmen
        ym, R = y(.665), min(h * .74, .40)
        r(c - h + .02, c + h - .02, y(.582), y(.775))
        g.scheibe(w, c, ym, [(R * 1.28, d), (R * 1.28, d + .06), (R * 1.18, d + .085), (R * 1.06, d + .05), (R, d + .02), (R, d - .02)], 24, M, **k)
        g.scheibe(w, c, ym, [(R, d + .012), (0, d + .012)], 20, 'GlasHaus', **k)
        for a in np.linspace(-.66, .66, 5) * R:
            e = math.sqrt(R * R - a * a)
            for v in (-1, 1):
                P = [w.xz(c + (a - e) * .7071, d + .03), w.xz(c + (a + e) * .7071, d + .03)]
                g.tube('Eisen', [(P[0][0], ym + v * (-a - e) * .7071, P[0][1]), (P[1][0], ym + v * (-a + e) * .7071, P[1][1])], .010, 3, **k)
        zug(g, [w.xz(c - h, d), w.xz(c + h, d)], [(0, y(f2 - .014)), (.06, y(f2 - .006)), (.07, y(f2 + .004)), (0, y(f2 + .012))], mat=M, alt=0)
        g.scheibe(w, c, y(f2), [(.09, d + .05), (.09, d + .10), (0, d + .16)], 10, M, sq=(.8, 1.4), **k)
        # hohe Füllung mit Segmentbogen und Knopf
        o = Op(c, 2 * h * .74, y(.225), y(.50), 'seg', .16, n=10)
        g.sweep(M, o.contour(), [(.09, d), (.09, d + .045), (.05, d + .06), (.02, d + .035), (0, d + .03), (-.05, d)], w=w, plane='v', **k)
        block(g, w, c - h * .92, c + h * .92, y(.200), y(.222), d, d + .06, 0, M, faces='flrtb')
        g.scheibe(w, c, y(.36), [(.085, d), (.085, d + .02), (.05, d + .05), (0, d + .06)], 14, M, **k)
        # Diamantquader und Sockelbrett
        spiegel(g, w, c - h * .72, c + h * .72, y(.095), y(.185), d, .07, M)
        block(g, w, c - h, c + h, y0, y(.062), d, d + .035, 0, M)
        g.tube('Messing', [(w.xz(s + q * .13, d + .10)[0], y(.23 + .012 * i), w.xz(s + q * .13, d + .10)[1]) for i in range(5)], .018, 6, **k)
        block(g, w, s + q * .13 - .03, s + q * .13 + .03, y(.215), y(.30), d, d + .05, 0, 'Messing')
        # Seitenfelder
        x0, x1 = sorted((s + q * (u0 + .085), s + q * b))
        c, h = (x0 + x1) / 2, (x1 - x0) / 2 - .05
        o = Op(c, 2 * h * .80, y(.60), y(.71), 'oval', n=18)
        g.sweep(M, o.contour(), [(.06, d), (.06, d + .05), (.02, d + .06), (0, d + .02)], w=w, plane='v', closed=True, **k)
        g.scheibe(w, c, y(.655), [(h * .80, d + .012), (0, d + .012)], 18, 'GlasHaus', sq=(1, (y(.71) - y(.60)) / (1.6 * h)), **k)
        for a in (-.3, 0, .3):
            P = w.xz(c + a * h, d + .03)
            g.tube('Eisen', [(P[0], y(.608), P[1]), (P[0], y(.702), P[1])], .009, 3, **k)
        r(x0 + .04, x1 - .04, y(.225), y(.545))
        spiegel(g, w, c - h * .8, c + h * .8, y(.095), y(.185), d, .07, M)
        block(g, w, x0, x1, y(.200), y(.222), d, d + .05, 0, M, faces='ftb')
    g.grp = vor


def spiegel(g, w, a, b, u, o, d, h, mat):
    """Diamantspiegel"""
    c, y = (a + b) / 2, (u + o) / 2
    e = min(b - a, o - u) / 2
    p = lambda s, v, t: (w.xz(s, t)[0], v, w.xz(s, t)[1])
    L, R = p(a + e, y, d + h), p(b - e, y, d + h)
    A = [p(a, u, d + .01), p(b, u, d + .01), p(b, o, d + .01), p(a, o, d + .01)]
    flaeche(g, mat, [A[0], A[1], R, L], unten=True, age=0, ash=0)
    flaeche(g, mat, [A[2], A[3], L, R], age=0, ash=0)
    g.poly(mat, [A[1], A[2], R], n=nrm(A[1], A[2], R), age=0, ash=0)
    g.poly(mat, [A[3], A[0], L], n=nrm(A[3], A[0], L), age=0, ash=0)


def nrm(a, b, c):
    a, b, c = map(np.array, (a, b, c))
    n = np.cross(b - a, c - a)
    return tuple(n / np.linalg.norm(n))


def stufe(g, w, s, b, d, y0, y1, r=.5, alt=.45):
    """vorspringende Stufe mit gerundeten Ecken: b halbe Breite, d Tiefe vor der Wand"""
    t = np.linspace(0, math.pi / 2, 5 if not lmlib.GROB else 2)
    P = [(s - b, 0)] + [(s - b + r - r * math.cos(a), d - r + r * math.sin(a)) for a in t] + [(s + b - r + r * math.sin(a), d - r + r * math.cos(a)) for a in t] + [(s + b, 0)]
    zug(g, [w.xz(*p) for p in P], [(0, y0), (0, y1 - .04), (.03, y1 - .03), (.03, y1)], alt=alt + .15)
    x = np.array([p[0] for p in P])
    e = np.array([p[1] for p in P]) + .02
    V = np.stack([[(w.xz(a, z)[0], y1, w.xz(a, z)[1]) for a, z in zip(x, z_)] for z_ in (e, e * 0)], 0)
    g.grid('Stone', V.transpose(1, 0, 2), np.tile([0, 1.0, 0], (len(x), 2, 1)), np.stack([np.stack([x, e], -1), np.stack([x, e * 0], -1)], 1), age=alt, ash=0)


PI_, PA = 2.42, 4.00                                        # Portalpfeiler am Carolaplatz, innen und außen


def ostportal(g, F, j, alt):
    w = F.wand(j, EV)                                        # Flucht des Erdgeschosses
    s = sn(w, 0)
    y0, yk, br = 3.46, 8.22, 3.68
    # glatte Felder mit Rund- und Rechteckfenster
    for e in (-1, 1):
        a, b = sorted((sn(w, e * 4.40), sn(w, e * 6.44)))
        c = sn(w, e * SR)
        t = -.24
        re = Op(c, 1.42, 5.15, 8.30, 'seg', .20, n=12)
        ru = Op(c, 1.42, 9.90 - .71, 9.90 + .71, 'oval', n=24)
        scheibe_(g, w, re, d=t, dep=.32, frame=[(.12, 0), (.12, .03), (.04, .04), (0, .04)], alt=HELL + .12, kp=.62, un=(.25,))
        scheibe_(g, w, ru, d=t, dep=.32, frame=[(.12, 0), (.12, .04), (.04, .05), (0, .05)], alt=HELL + .12, hz=False)
        kreuz(g, w, ru, t - .30, kp=.5)
        feld(g, w, a, b, 5.04, 10.80, [re, ru], d=t, alt=HELL + .14)
        schlussstein(g, w, c, 8.45, 9.12, .44, .30, d=t + .08, alt=.3, d0=t)
        wu = F.wand(j, UV)
        aa, bb = sorted((sn(wu, e * 4.42), sn(wu, e * 6.42)))
        quaderwand(g, Wand([wu.xz(aa, 0), wu.xz(bb, 0)]), 0, bb - aa, [], alt=alt + .24, seed=351 + e, tief=.05, zone=(4.25, 5.06, 2), laenge=1.0, zier=False, streu=.13, hell=.04, fase=.028, fug=.008, mat='Bossen', kissen=.05)
        block(g, w, a, b, 5.0, 5.10, t - .02, .14, alt + .2, faces='ft')
        x = np.linspace(-1, 1, 6)
        for u, v in zip(x[:-1], x[1:]):                      # scheitrechter Sturz aus fünf Keilsteinen
            stein(g, w, [(c + u * .66, 10.82), (c + v * .66, 10.82), (c + v * .92, 11.80), (c + u * .92, 11.80)], -.07, .02 + (.05 if abs(u + v) < .1 else 0), fase=.02, fug=.007, age=HELL + .10 if abs(u + v) < .1 else alt - .08)
        g.rect(w, a, b, 10.78, 11.84, -.06, age=alt + .1, ash=0)
        block(g, w, a, b, 10.79, 10.83, t, .0, alt, faces='b')
        for x, fa in ((a, 'r'), (b, 'l')):                    # Laibung des vertieften Feldes
            wange(g, w, x - .02, x + .02, 5.0, 11.84, t, .0, alt, fa)
        rundgitter(g, w, c, 9.90, .84, t + .10)
        korb(g, w, c, 1.72, 4.98, 8.36, t + .02)
    # Wand hinter dem Portal, damit neben den Pfeilern nichts offen bleibt
    v = F.wand(j, EV + DV)
    s = sn(v, 0)
    zo = (4.85, 9.86, 12)
    for e in (-1, 1):
        a, b = sorted((s + e * PI_, s + e * PA))
        quaderwand(g, Wand([v.xz(a, 0), v.xz(b, 0)]), 0, b - a, [], alt=alt - .08, seed=361 + e, rand=(0, b - a), tief=.05, zone=zo, laenge=.86, zier=False, streu=.13, hell=.12, fase=.024, fug=.007)
        for x, fa in ((a, 'l'), (b, 'r')):
            wange(g, v, a, b, 3.9, 10.75, -DV - .1, .0, alt, fa)
        P = [v.xz(a, -DV - .05), v.xz(a, 0), v.xz(b, 0), v.xz(b, -DV - .05)]
        zug(g, P, [(.26, FUSS), (.26, 3.30), (.20, 3.36), (.20, 4.12), (.14, 4.20), (.16, 4.28), (.19, 4.40), (.17, 4.52), (.10, 4.58), (.05, 4.64), (.02, 4.86), (-.05, 4.87)], alt=alt + .12)
        zug(g, P, [(-.04, 9.84), (.04, 9.86), (.07, 9.92), (.04, 10.0), (.0, 10.02), (.0, 10.32), (.05, 10.36), (.14, 10.48), (.17, 10.54), (.17, 10.68), (-.2, 10.72)], alt=alt - .06)
        laterne(g, v, (a + b) / 2, 6.70, 0)
    # Bogenfeld zwischen den Pfeilern
    t = -.26
    o = Op(s, br, y0, yk, 'arch', n=26)
    a, b = s - PI_ - .02, s + PI_ + .02
    g.panel(v, a, b, 3.2, 10.76, [o], d=t, age=HELL + .16, ash=0)
    g.sweep('Stone', o.contour(), [(0, t), (0, t - .64)], w=v, plane='v', age=HELL + .24, ash=1)
    # Archivolte mit Blattstab und Kämpfer
    A = o.contour()
    A = [p for p in A if p[1] >= yk - .01]
    g.sweep('Stone', A, [(.50, t), (.50, t + .05), (.46, t + .09), (.40, t + .09), (.38, t + .05), (.24, t + .05), (.22, t + .10), (.12, t + .10), (.10, t + .05), (.0, t + .04), (.0, t)], w=v, plane='v', caps=True, age=HELL + .14, ash=0)
    if not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        for ra, n, hw, d in ((br / 2 + .31, 46, .042, .13), (br / 2 + .06, 34, .075, .075)):
            for i in range(n):
                th = math.pi * (i + .5) / n
                if abs(th - math.pi / 2) < .17:
                    continue
                c, y = s + ra * math.cos(th), yk + ra * math.sin(th)
                g.scheibe(v, c, y, [(hw, t + .04), (hw * .9, t + d), (0, t + d + .015)], 6, age=HELL + .2, ash=0)
        g.grp = vor
    for e in (-1, 1):
        c = s + e * (br / 2 + .30)
        zug(g, [v.xz(c - .30, t - .4), v.xz(c - .30, t + .05), v.xz(c + .30, t + .05), v.xz(c + .30, t - .4)], [(0, yk - .42), (.03, yk - .40), (.03, yk - .30), (.06, yk - .24), (.13, yk - .16), (.13, yk - .01), (-.2, yk)], alt=HELL + .2)
        block(g, v, c - .30, c + .30, 4.2, yk - .40, t - .02, t + .05, HELL + .18)
        block(g, v, c - .32, c + .32, y0 - .3, 4.22, t - .02, t + .09, alt + .05)
        # Kette kleiner Steine an der Laibung
        for i in range(0 if lmlib.GROB else 13):
            y = 4.55 + i * .235
            block(g, v, s + e * (br / 2 + .10) - .055, s + e * (br / 2 + .10) + .055, y, y + .21, t + .05, t + .085, HELL + .1, faces='flrtb')
        rosette(g, v, s + e * 1.97, 10.14, .40, t, alt=HELL + .16)
    schlussstein(g, v, s, o.top - .10, 10.74, .86, .62, d=t + .30, alt=HELL + .12, d0=t)
    x, z = v.xz(s, t + .30)
    g.fig('fm_loewenkopf', x, o.top - .04, z, v.yaw(s), .66)
    # Lünette und Tor
    d = t - .62
    holztor(g, v, s, br / 2, y0, yk, d + .06)
    X = o.ss()
    X = X[(X > o.a + .001) & (X < o.b - .001)]
    g.between(v, X, np.full_like(X, yk), o.hi(X), d - .06, 'GlasHaus', **N0)
    bogen = lambda R, e: [(v.xz(s + R * math.cos(u), e)[0], yk + R * math.sin(u), v.xz(s + R * math.cos(u), e)[1]) for u in np.linspace(math.pi, 0, 25)]
    R = br / 2
    for ra, st in ((R - .05, .04), (R * .80, .022), (R * .76, .014), (R * .46, .018)):
        g.tube('Eisen', bogen(ra, d + .04), st, 5, **N0)
    if not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        ranken(g, v, s, yk + .02, d + .05, [(.34, .28, .24, 200, 1, .018), (.92, .26, .22, 340, -1, .018), (.26, .74, .20, 90, -1, .016), (.68, .66, .20, 250, 1, .016), (1.36, .24, .20, 200, 1, .018), (1.22, .62, .15, 20, -1, .014),
                                            (.98, 1.02, .15, 300, 1, .014), (.60, 1.24, .15, 200, -1, .014), (.22, 1.36, .15, 30, 1, .014), (1.72, .20, .13, 90, 1, .014), (1.60, .72, .13, 20, -1, .012), (1.36, 1.12, .13, 60, 1, .012), (.92, 1.48, .13, 90, -1, .012), (.42, 1.70, .13, 120, 1, .012),
                                            (.62, .10, .12, 30, 1, .014), (.62, .42, .11, 200, -1, .014), (.12, .52, .11, 60, 1, .014), (.46, .92, .12, 320, 1, .014), (.94, .66, .12, 160, 1, .014), (1.14, .12, .10, 60, -1, .012), (.14, 1.08, .11, 10, -1, .014), (.86, .86, .10, 0, 1, .012),
                                            (1.50, .46, .12, 200, 1, .014), (1.12, .86, .11, 200, -1, .012), (.76, 1.14, .11, 80, 1, .012), (.40, 1.50, .11, 260, -1, .012), (.10, 1.76, .09, 0, 1, .012), (1.72, .50, .10, 120, -1, .012), (1.18, 1.28, .11, 200, 1, .012), (.66, 1.62, .10, 0, 1, .012)])
        for i in range(17):
            th = math.pi * (i + .5) / 17
            p = lambda ra: (v.xz(s + ra * math.cos(th), d + .04)[0], yk + ra * math.sin(th), v.xz(s + ra * math.cos(th), d + .04)[1])
            g.tube('Eisen', [p(R * .80), p(R * .97)], .010, 3, **N0)
        for q_, y in ((-.95, .60), (.95, .60), (0, .42), (0, 1.60)):
            g.scheibe(v, s + q_, yk + y, [(.13, d + .05), (.12, d + .10), (.06, d + .08), (0, d + .15)], 10, 'Eisen', **N0)
        g.grp = vor
    # Gebälk des Vorbaus
    G = [v.xz(s - PA, -DV - .05), v.xz(s - PA, 0), v.xz(s + PA, 0), v.xz(s + PA, -DV - .05)]
    zug(g, G, [(-.4, 10.70), (.0, 10.71), (.0, 10.88), (.03, 10.90), (.05, 10.94), (.03, 10.98), (.0, 11.0), (.0, 11.34), (.05, 11.38), (.12, 11.54), (.14, 11.57), (.14, 11.60), (.36, 11.62), (.36, 11.75), (.40, 11.78), (.47, 11.89), (.47, 11.95), (-1.0, 12.20)], alt=.34)
    eier(g, versetzt(G[1:3], .02), 11.47, 0, h=.17, step=.225, br=.17, aus=.11, alt=.34)
    block(g, v, s - PI_, s + PI_, 10.69, 10.72, t - .1, 0, HELL + .3, faces='b')
    if not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        for i in range(56):
            c = s - PA + .1 + (2 * PA - .2) * (i + .5) / 56
            g.scheibe(v, c, 10.94, [(.045 if i % 2 else .07, .02), (.04, .06), (0, .075)], 6, sq=(1, .6), age=.3, ash=0)
        g.grp = vor
    # Freitreppe
    h = .155
    n = 8
    for i in range(n):
        y = y0 - i * h
        if i < 2:
            block(g, v, s - PI_ + .1, s + PI_ - .1, y - h - .02, y, -DV - 1.0, -.10 + .32 * i, .45, faces='ft')
        else:
            stufe(g, Wand([v.xz(s - 5, 0), v.xz(s + 5, 0)]), 5, 2.35 + .25 * (i - 1), .22 + .33 * (i - 1), y - h - (.6 if i == n - 1 else .02), y, r=.34)
    block(g, v, s - br / 2, s + br / 2, y0 - .02, y0 + .001, -1.5, -.05, .4, faces='t')
    for e in (-1, 1):                                        # Handläufe
        P = [(e * 2.10, 4.38, -.1), (e * 2.20, 4.32, .24), (e * 2.42, 3.95, .72), (e * 2.56, 3.55, 1.16)]
        g.tube('Zink', [(v.xz(s + a, c)[0], y, v.xz(s + a, c)[1]) for a, y, c in P], .028, 6, **N0)
        p = v.xz(s + e * 2.48, .92)
        g.tube('Eisen', [(p[0], 2.6, p[1]), (p[0], 3.77, p[1])], .022, 5, **N0)


# ---------------------------------------------------------------- Portal der Westseite
def westportal(g, F, j, alt):
    """Tür im Sockelgeschoss unter dem Zwillingsfenster: glatte Pfeiler, Gebälk mit Konsolen, dunkles Holztor"""
    w = F.wand(j, UV)
    s = sn(w, 0)
    dv, y0, y1, br = .50, 2.05, 5.55, 1.78
    v = F.wand(j, UV + dv)
    s = sn(v, 0)
    o = Op(s, br, y0, y1)
    a, b = s - 1.90, s + 1.90
    block(g, v, a, b, FUSS, y0, -dv - .2, 0, alt + .25, faces='flr')
    g.panel(v, a, b, y0 - .02, 6.42, [o], d=0, age=HELL + .16, ash=1)
    wange(g, v, a, b, y0 - .02, 6.42, -dv - .2, 0, HELL + .2)
    g.sweep('Stone', o.contour(), [(.22, 0), (.22, .06), (.17, .09), (.06, .05), (0, .05), (0, -.42)], w=v, plane='v', age=HELL + .14, ash=0)
    g.rect(v, o.a, o.b, y0, y1, -.42, 'TuerDunkel', **N0)
    holzfuell(g, v, s, br / 2, y0, y1, -.41)
    for e in (-1, 1):
        x = s + e * 1.52
        zug(g, [v.xz(x - .26, 0), v.xz(x - .26, .12), v.xz(x + .26, .12), v.xz(x + .26, 0)], [(.06, y0 - .3), (.06, 2.62), (.0, 2.70), (.0, 5.90), (.04, 5.94), (.04, 6.02), (.0, 6.06), (.0, 6.30), (.05, 6.42)], alt=HELL + .16, caps=False)
    zug(g, [v.xz(a - .02, -dv - .1), v.xz(a - .02, .12), v.xz(b + .02, .12), v.xz(b + .02, -dv - .1)], [(-.3, 6.40), (.0, 6.41), (.0, 6.60), (.03, 6.62), (.10, 6.72), (.12, 6.75), (.30, 6.77), (.30, 6.88), (.36, 6.97), (.36, 7.02), (-.6, 7.12)], alt=.46)
    zahnleiste(g, v, s, 6.63, 3.7, .13, .3, h=.09, step=.16)
    for i in range(4):
        stufe(g, Wand([v.xz(s - 5, 0), v.xz(s + 5, 0)]), 5, 1.35 + .30 * i, .75 + .32 * i, y0 - (i + 1) * .15 - (.9 if i == 3 else .02), y0 - i * .15, r=.10)
    block(g, v, s - br / 2, s + br / 2, y0 - .02, y0 + .001, -.6, .3, .4, faces='t')


@nah
def holzfuell(g, w, s, b, y0, y1, d, mat='TuerDunkel'):
    """dunkles Tor: Mittelleiste, je Flügel drei Füllungen, Oberlicht mit Sprossen"""
    yk = y0 + (y1 - y0) * .78
    block(g, w, s - b, s + b, yk - .06, yk + .06, d, d + .08, 0, mat, faces='ftb')
    block(g, w, s - .04, s + .04, y0, yk, d, d + .06, 0, mat)
    g.rect(w, s - b + .08, s + b - .08, yk + .10, y1 - .08, d + .01, 'GlasHaus', **N0)
    for q in (-1, 1):
        a, c = sorted((s + q * .08, s + q * (b - .08)))
        for u, o in ((.04, .20), (.24, .60), (.64, .96)):
            u, o = y0 + (yk - y0) * u, y0 + (yk - y0) * o
            g.sweep(mat, [(a, u), (a, o), (c, o), (c, u)], [(0, d), (0, d + .04), (-.05, d + .045), (-.08, d + .01)], w=w, plane='v', closed=True, **N0)
        block(g, w, s + q * b * .5 - .02, s + q * b * .5 + .02, yk + .1, y1 - .06, d, d + .05, 0, mat)


# ---------------------------------------------------------------- Kollision und Zusammenbau
def kollision(g, q):
    T = TO if q > 0 else TW
    k = lambda u0, v0, u1, v1, y0, y1: kasten_(g, min(q * u0, q * u1), v0, max(q * u0, q * u1), v1, y0, y1)
    k(KI, -KV - EV, KA + EV, KV + EV, -1.0, 25.1)
    k(KA, -TB - EV, T + EV, TB + EV, -1.0, 24.9)
    k(KI + 2.6, -KV + 2.6, KA - 2.6, KV - 2.6, 25.1, 28.6)
    k(KI + 5.2, -KV + 5.2, KA - 5.2, KV - 5.2, 28.6, 33.2)
    for v in (1, -1):
        a, b = sorted((v * KV, v * (RV + EV)))
        k(RM - RB - EV, a, RM + RB + EV, b, -1.0, 12.4)
        k(RM - RB, a, RM + RB, b, 21.7, 25.0)
        for e in (-1, 1):
            c = RM + e * 3.42
            a_, b_ = sorted((v * (RV - 1.1), v * (RV - .05)))
            k(c - .5, a_, c + .5, b_, 12.4, 21.7)
    if q > 0:
        for e in (-1, 1):
            a, b = sorted((e * PI_, e * (PA + .2)))
            k(T - .3, a, T + EV + .2, b, -1.0, 12.4)


def bauen(q):
    g = Geo()
    dk = 0.0 if q > 0 else .13                               # die Westseite ist deutlich dunkler verwittert
    F, D = front(q), stirn(q)
    sockelzone(g, q, F, .42 + dk * .7, q > 0)
    obergeschosse(g, q, F, D, dk)
    dach(g, q, F, D, dk)
    kollision(g, q)
    return g
