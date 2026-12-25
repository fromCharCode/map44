"""Bauglieder der Brühlschen Terrasse: Futtermauern mit veränderlichem Fuß und Kopf, Eisengeländer, Blockstufen, Tonnengewölbe.

Höhen zählen ab BASE_HEIGHT des Spiels. Die Terrassenfläche selbst bleibt Gelände (altstadt.gd zieht sie glatt), die Modelle
liefern alles Senkrechte und einen Plattenstreifen an der Kante, unter dem die Stufe des 1-m-Höhenrasters verschwindet.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
import gelaende


LAMPEN = []              # Wandlaternen des gerade gebauten Moduls, ihr Lichtkegel wird in die Anstrahlung gebacken


def niveau(x):
    """Höhe der Terrassenfläche: oben an der Freitreppe 5,25, über der Brühlschen Gasse 5,75, ab der Sekundogenitur 4,7"""
    return float(np.interp(x, [630, 660, 704.5, 710.5, 930, 945], [5.25, 5.70, 5.75, 4.72, 4.72, 5.05]))


def schnitte(P, step):
    """Linienzug -> je Strecke (Punkt, Richtung, Normale, Gehrung am Anfang, Gehrung am Ende, Länge, Laufmeter am Anfang)"""
    P = np.array(P, float)
    T = np.diff(P, axis=0)
    L = np.hypot(T[:, 0], T[:, 1])
    T = T / L[:, None]
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    M = [N[0]]
    for a, b in zip(N[:-1], N[1:]):
        M.append((a + b) / max(.25, 1 + a @ b))
    M.append(N[-1])
    c = np.concatenate([[0], np.cumsum(L)])
    return [(P[i], T[i], N[i], M[i], M[i + 1], L[i], c[i], max(1, int(math.ceil(L[i] / step)))) for i in range(len(T))]


def _ausduennen(P, tol):
    """Linienzug ohne Punkte, die weniger als tol neben der Verbindung ihrer Nachbarn liegen (Douglas-Peucker)"""
    P = [tuple(map(float, p)) for p in P]
    if len(P) < 3:
        return P
    a, b = np.array(P[0]), np.array(P[-1])
    t = b - a
    l = np.hypot(*t)
    Q = np.array(P[1:-1]) - a
    d = np.abs(Q[:, 0] * t[1] - Q[:, 1] * t[0]) / l if l > 1e-6 else np.hypot(*Q.T)
    i = int(np.argmax(d))
    if d[i] < tol:
        return [P[0], P[-1]]
    return _ausduennen(P[:i + 2], tol)[:-1] + _ausduennen(P[i + 1:], tol)


def loft(g, mat, P, prof, step=3.0, nur=None, **k):
    """Profil prof(s, x, z) -> [(Abstand nach außen, Höhe)] von unten nach oben entlang der Linie P, Ecken auf Gehrung"""
    if lmlib.GROB:                                                # ferne Mauern brauchen weniger Stützstellen
        step = max(step, 7.0 if lmlib.FLACH else 4.5)
        if nur is None:
            P = _ausduennen(P, .15 if lmlib.FLACH else .04)
    for i, (p, t, n, m0, m1, L, s0, ns) in enumerate(schnitte(P, step)):
        if nur is not None and i not in nur:
            continue
        f = np.linspace(0, L, ns + 1)
        Q = p + t * f[:, None]
        O = np.repeat(n[None], ns + 1, 0)
        O[0], O[-1] = m0, m1
        A = np.array([prof(s0 + a, *q) for a, q in zip(f, Q)])          # (Strecke, Profilpunkt, 2)
        for j in range(A.shape[1] - 1):
            dd, dy = A[:, j + 1, 0] - A[:, j, 0], A[:, j + 1, 1] - A[:, j, 1]
            le = np.hypot(dd, dy)
            if le.max() < 1e-5:
                continue
            q = max(1, int(math.ceil(le.max() / 3.0)))
            V, N, U = [], [], []
            for i in range(q + 1):
                r = i / q
                d, y = A[:, j, 0] + dd * r, A[:, j, 1] + dy * r
                R = Q + O * d[:, None]
                V.append(np.stack([R[:, 0], y, R[:, 1]], 1))
                nd, ny = dy / np.maximum(le, 1e-6), -dd / np.maximum(le, 1e-6)
                N.append(np.stack([n[0] * nd, ny, n[1] * nd], 1))
                steil = abs(dy.mean()) > abs(dd.mean())
                U.append(np.stack([s0 + f, y if steil else -d], 1))
            g.grid(mat, np.stack(V, 1), np.stack(N, 1), np.stack(U, 1), **k)


def stab(g, a, b, r, segs=4, mat='Eisen'):
    g.tube(mat, [a, b], r, segs, **N0)


def balken(g, a, b, br, ho, mat='Eisen'):
    """Vierkant zwischen zwei Raumpunkten, br waagerecht quer, ho senkrecht"""
    a, b = np.array(a, float), np.array(b, float)
    t = b - a
    h = np.array([-t[2], 0, t[0]])
    h = h / (np.linalg.norm(h) + 1e-9) * br / 2
    u = np.array([0, ho / 2, 0])
    if lmlib.GROB:                                                # Fernstufe: zwei gekreuzte Bänder, aus 200 m nur starke Hölzer
        if lmlib.FLACH and max(br, ho) < .10:
            return
        for x, n in ((u, h), (h, np.array([0, 1.0, 0]))):
            n = n / (np.linalg.norm(n) + 1e-9)
            g.add(mat, [a - x, a + x, b + x, b - x], [n] * 4, [[0, 0], [.1, 0], [.1, 1], [0, 1]], [(0, 1, 2), (0, 2, 3)], **N0)
        return
    E = [h - u, h + u, -h + u, -h - u]
    for i in range(4):
        p, q = E[i], E[(i + 1) % 4]
        n = (p + q) / (np.linalg.norm(p + q) + 1e-9)
        g.add(mat, [a + p, a + q, b + q, b + p], [n] * 4, [[0, 0], [.1, 0], [.1, 1], [0, 1]], [(0, 1, 2), (0, 2, 3)], **N0)
    for c, s in ((a, -1), (b, 1)):
        n = t / np.linalg.norm(t) * s
        g.add(mat, [c + e for e in E], [n] * 4, [[0, 0]] * 4, [(0, 1, 2), (0, 2, 3)], **N0)


def feld(g, a, b, ho=1.02, schmuck=True, unten=None):
    """ein Geländerfeld zwischen zwei Fußpunkten: Doppelholm, Fußleiste, Rundstäbe, Ring- und Volutenschmuck"""
    a, b = np.array(a, float), np.array(b, float)
    ua = a if unten is None else np.array(unten[0], float)
    ub = b if unten is None else np.array(unten[1], float)
    L = math.hypot(b[0] - a[0], b[2] - a[2])
    e = np.array([0, 1.0, 0])
    if lmlib.FLACH:                                               # Weitstufe: vom Geländer bleibt der Holm als stehendes Band
        t = b - a
        n = np.array([-t[2], 0, t[0]]) / (np.hypot(t[0], t[2]) + 1e-9)
        g.add('Eisen', [a + e * (ho - .13), a + e * (ho + .02), b + e * (ho + .02), b + e * (ho - .13)], [n] * 4, [[0, 0], [.1, 0], [.1, 1], [0, 1]], [(0, 1, 2), (0, 2, 3)], **N0)
        return
    balken(g, a + e * ho, b + e * ho, .058, .030)
    balken(g, a + e * (ho - .13), b + e * (ho - .13), .030, .022)
    balken(g, ua + e * .10, ub + e * .10, .034, .024)
    vor = g.grp
    g.grp = 'nah'
    n = max(2, int(round(L / .125)))
    for i in range(1, n):
        p, q = ua + (ub - ua) * i / n, a + (b - a) * i / n
        stab(g, p + e * .10, q + e * (ho - .13), .0085)
        if schmuck and i % 2:
            stab(g, q + e * (ho - .13), q + e * (ho - .02), .0085)
    if schmuck:                      # Ringe zwischen den beiden Holmen
        t = (b - a) / np.linalg.norm(b - a)
        for i in range(0, n, 2):
            c = a + (b - a) * (i + .999) / n if i + 1 < n else None
            if c is None:
                continue
            m = (a + (b - a) * (i + .5 + .5) / n) + e * (ho - .073)
            w = np.linspace(0, 2 * math.pi, 9)
            g.tube('Eisen', [m + (t * math.cos(x) + e * math.sin(x)) * .046 for x in w], .0065, 4, **N0)
    g.grp = vor


def pfosten_eisen(g, p, ho=1.08, dick=.042):
    p = np.array(p, float)
    e = np.array([0, 1.0, 0])
    balken_h(g, p, ho, dick)
    vor = g.grp
    g.grp = 'nah'
    g.lathe('Eisen', (p[0], p[2]), [(.018, p[1] + ho), (.036, p[1] + ho + .025), (.038, p[1] + ho + .05), (.022, p[1] + ho + .08), (0, p[1] + ho + .09)], 8, **N0)
    g.lathe('Eisen', (p[0], p[2]), [(.055, p[1]), (.055, p[1] + .05), (.034, p[1] + .08)], 8, **N0)
    g.grp = vor


def balken_h(g, p, h, d, mat='Eisen'):
    if lmlib.FLACH and d < .10:
        return
    g.lathe(mat, (p[0], p[2]), [(d * .62, p[1]), (d * .62, p[1] + h)], 4, a0=45, a1=405, **N0)


def gelaender(g, P, y, d=0.0, step=2.0, ho=1.02, s0=0.0, s1=None, schmuck=True):
    """Eisengeländer entlang eines Linienzugs, y(x, z) = Fußhöhe, d = Abstand von der Linie nach außen"""
    w = Wand(P)
    s1 = w.L if s1 is None else s1
    S = [s0] + [c for c in w.c[1:-1] if s0 + .2 < c < s1 - .2] + [s1]
    vorige = None
    for a, b in zip(S, S[1:]):
        n = max(1, int(round((b - a) / step)))
        for i in range(n + (b == S[-1])):
            s = a + (b - a) * i / n
            x, z = w.xz(min(s, w.L - 1e-6), d)
            p = (x, y(x, z), z)
            pfosten_eisen(g, p, ho + .05)
            if vorige is not None:
                feld(g, vorige, p, ho, schmuck)
            vorige = p


def steinbalustrade(g, P, y, d=-.28, feld_=3.3, h=1.02, alt=.92, enden=(True, True)):
    """Sandsteinbalustrade auf dem Mauerkopf: Postamente im Abstand von feld_, dazwischen Docken; y(x, z) = Fußhöhe"""
    w = Wand(P)
    stellen = [0.0] + [c for c in w.c[1:-1]] + [w.L]
    S = []
    for a, b in zip(stellen, stellen[1:]):
        n = max(1, int(round((b - a) / feld_)))
        S += [a + (b - a) * i / n for i in range(n)]
    S.append(w.L)
    for i, s in enumerate(S):
        s_ = min(max(s, .24), w.L - .24)
        x, z = w.xz(s_, d)
        if (i > 0 or enden[0]) and (i < len(S) - 1 or enden[1]):
            g.pfosten(w, s_, .46, y(x, z), h + .05, .46, d, age=alt)
    for a, b in zip(S, S[1:]):
        if b - a < .75:
            continue
        x, z = w.xz((a + b) / 2, d)
        e0, e1 = max(a, .24) + .22, min(b, w.L - .24) - .22
        i = int(np.clip(np.searchsorted(w.c, (a + b) / 2, side='right') - 1, 0, len(w.t) - 1))
        q = Wand([w.xz(e0), w.xz(e1)]) if w.c[i] <= a + 1e-6 and b <= w.c[i + 1] + 1e-6 else w
        g.balustrade(q, 0, q.L, y(x, z), h, .32, d, .34, r=.105, age=alt)


def fussboden(x, z, n, weit=(2.5, 4.0, 5.5, 7.0)):
    """tiefster Boden vor der Mauer"""
    return min(gelaende.hoehe(x + n[0] * d, z + n[1] * d) for d in weit)


def futtermauer(g, P, krone, gurt=None, boesch=.10, fuss=None, alt=(.62, .80, .86), kante=2.9, step=3.0, tiefe=1.0, sims=.24, teile='wgs', kol=True, nur=None, belag=None, frei=False):
    """Terrassenmauer: geböschter Unterbau, Rundstab, senkrechter Oberbau, Decksims mit Plattenstreifen.
    krone(x, z) = Oberkante, gurt(x, z) = Höhe des Rundstabs oder None, nur = Strecken, die gebaut werden (Gehrung bleibt),
    belag(x, z) = Geländehöhe: der Plattenstreifen fällt vom Mauerkopf bis dorthin und schließt bündig an,
    frei = wo das Gelände dahinter tiefer liegt, endet die Mauer als freistehende Mauer von 45 cm Dicke statt mit Plattenstreifen"""
    w = Wand(P)
    innen = innenkante(w, krone, kante, belag, frei)
    S = np.linspace(0, w.L, max(3, int(w.L / 2)))
    FU = []
    for s in S:
        q, n = w.at(np.array([s]))
        FU.append(fussboden(q[0, 0], q[0, 1], n[0]) if fuss is None else fuss(*q[0]))
    fu = lambda s: float(np.interp(s, S, FU)) - tiefe
    k = lambda x, z: krone(x, z)
    if 'w' in teile and gurt:
        # dieselbe Gerade wie in portal(): Schon 1 % andere Neigung lässt an der gemeinsamen Kante eine Ritze offen
        b = lambda s, y1: .05 + boesch * max(0, y1 - .02 - fu(s))
        loft(g, 'Stone', P, lambda s, x, z: [(b(s, gurt(x, z)), fu(s)), (.05, gurt(x, z) - .02)], step, nur, age=alt[1], ash=1.0)
        loft(g, 'Stone', P, lambda s, x, z: [(q, gurt(x, z) + h) for q, h in ((.05, -.17), (.16, -.14), (.225, -.06), (.235, .02), (.20, .10), (.12, .16), (0, .19))], step, nur, age=alt[2], ash=0)
        loft(g, 'Stone', P, lambda s, x, z: [(0, gurt(x, z) + .19), (0, k(x, z) - .36)], step, nur, age=alt[0], ash=1.0)
    elif 'w' in teile:
        b = lambda s, y1: boesch * max(0, y1 - fu(s))
        loft(g, 'Stone', P, lambda s, x, z: [(b(s, k(x, z)), fu(s)), (0, k(x, z) - .36)], step, nur, age=alt[0], ash=1.0)
    loft(g, 'Stone', P, lambda s, x, z: [(q, k(x, z) + h) for q, h in ((0, -.36), (.05, -.35), (.05, -.28), (sims - .06, -.20), (sims, -.18), (sims, -.03), (sims - .03, 0))], step, nur, age=alt[2], ash=0)
    def streifen(s, x, z):
        y, h = k(x, z), innen(s)
        if y - h > .45:                                           # nur bei frei: Mauerkrone und lotrechte Rückseite
            return [(sims - .03, y), (-.45, y), (-.45, h + .02), (-.45, h - 2.5)]
        return [(sims - .03, y), (-min(.45, kante * .5), y), (-kante, h), (-kante, h - (2.5 if frei else .40))]
    loft(g, 'Platten', P, streifen, 1.5 if frei else step, nur, age=.55, ash=1.0)
    streifenkopf(g, P, streifen, nur)
    if 'w' in teile:
        stirnen(g, P, (lambda s, x, z: [(b(s, gurt(x, z)), fu(s)), (.05, gurt(x, z) - .02), (0, gurt(x, z) + .19), (0, k(x, z) - .3)]) if gurt else (lambda s, x, z: [(b(s, k(x, z)), fu(s)), (0, k(x, z) - .3)]), nur, 'Stone', alt[1], tief=.47 if frei else kante + .02)
        # Eckkerne: Beim Import werden Eckpunkte gerundet und Netze vereinfacht, an den Kanten entstehen haarfeine Ritzen
        c = np.concatenate([[0], np.cumsum([math.dist(a_, b_) for a_, b_ in zip(P, P[1:])])])
        for i in range(1, len(P) - 1):
            if nur is None or (i in nur and i - 1 in nur):
                fugenkern(g, P[i - 1], P[i], P[i + 1], fu(c[i]), k(*P[i]) - .40, .22)
    stirnen(g, P, lambda s, x, z: [(q, k(x, z) + h) for q, h in ((0, -.36), (.05, -.35), (.05, -.28), (sims - .06, -.20), (sims, -.18), (sims, -.03), (sims - .03, 0))], nur, 'Stone', alt[2])
    if not kol:
        return
    for i, (p, t, n, m0, m1, L, s0, ns) in enumerate(schnitte(P, 1e9)):        # Kollision: Wand, Deckstreifen, Brüstung
        if nur is not None and i not in nur:
            continue
        a, e = p, p + t * L
        ya, ye = k(*a), k(*e)
        A, E = a + m0 * .1, e + m1 * .1
        g.col += quad((A[0], fu(s0), A[1]), (E[0], fu(s0 + L), E[1]), (E[0], ye + 1.0, E[1]), (A[0], ya + 1.0, A[1]))
        ta, te = [.45 if frei and y - innen(s) > .45 else kante for y, s in ((ya, s0), (ye, s0 + L))]
        ha, he = [y if frei and y - innen(s) > .45 else innen(s) for y, s in ((ya, s0), (ye, s0 + L))]
        Ai, Ei = a - m0 * ta, e - m1 * te
        g.col += quad((A[0], ya, A[1]), (E[0], ye, E[1]), (Ei[0], he, Ei[1]), (Ai[0], ha, Ai[1]))


def streifenkopf(g, P, prof, nur=None):
    """schließt den Hohlraum unter dem Deckstreifen an den freien Enden eines Mauerzugs, bis zu dessen Hinterkante"""
    X = schnitte(P, 1e9)
    da = [i for i in range(len(X)) if nur is None or i in nur]
    for i in da:
        p, t, n, m0, m1, L, s0, _ = X[i]
        for ende, m, v in ((0, m0, -1), (1, m1, 1)):
            if (i + (1 if ende else -1)) in da:
                continue
            q = p + t * L * ende
            Q = [(d, y) for d, y in prof(s0 + L * ende, *q)][:3]
            u = min(y for _, y in Q) - .40
            E = [np.array([(q + m * d)[0], y, (q + m * d)[1]]) for d, y in [(-.30, u), (-.30, Q[0][1])] + Q[1:] + [(Q[-1][0], u)]]
            nn = np.array([t[0], 0, t[1]]) * v
            g.poly('Stone', [tuple(e) for e in E], n=tuple(nn), age=.85, ash=0)


def stirnen(g, P, prof, nur=None, mat='Stone', alt=.8, tief=.42):
    """Stirnseiten an den freien Enden eines Mauerzugs. Ohne sie blickt man an jeder Fuge zwischen zwei Bauteilen in den
    hohlen Mauerkörper, und die Sonne scheint durch den Schlitz"""
    X = schnitte(P, 1e9)
    da = [i for i in range(len(X)) if nur is None or i in nur]
    for i in da:
        p, t, n, m0, m1, L, s0, _ = X[i]
        for ende, m, v in ((0, m0, -1), (1, m1, 1)):
            if (i + (1 if ende else -1)) in da:
                continue
            q = p + t * L * ende
            Q = prof(s0 + L * ende, *q)
            nn = np.array([t[0], 0, t[1]]) * v
            for (d0, y0), (d1, y1) in zip(Q, Q[1:]):
                if y1 - y0 < 1e-4:
                    continue
                E = [np.array([*(q + m * d), y])[[0, 2, 1]] for d, y in ((d0, y0), (d1, y1), (-tief, y1), (-tief, y0))]
                if np.cross(E[1] - E[0], E[2] - E[0]) @ nn < 0:
                    E = E[::-1]
                g.poly(mat, [tuple(e) for e in E], n=tuple(nn), age=alt, ash=0)


def fugenkern(g, vor, p, nach, y0, y1, r=.38):
    """Steinpfeiler im hohlen Mauerkörper hinter einer Fuge zwischen zwei Bauteilen: Er überdeckt sie auf beiden
    Seiten, so sieht man durch eine haarfeine Ritze nur dunklen Stein statt Himmel. vor, nach = Nachbarpunkte der Linie"""
    a, b = np.array(p, float) - vor, np.array(nach, float) - p
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    n = np.array([-a[1], a[0]]) + np.array([-b[1], b[0]])
    c = np.linalg.norm(n) / 2                             # Kosinus des halben Knickwinkels
    q = np.array(p, float) - n / (2 * c) * (r + .05) / max(c, .5)
    g.lathe('Stone', tuple(q), [(r, y0), (r, y1)], 8, age=.95, ash=0)


def innenkante(w, krone, kante, belag, frei=False):
    """Höhe der inneren Plattenkante über dem Laufmeter der Mauer: höchster Geländepunkt im Umkreis der Kante"""
    if belag is None:
        return lambda s: krone(*w.xz(min(max(s, 0), w.L - 1e-6))) + .015

    def y(s):
        s = min(max(s, 1e-6), w.L - 1e-6)
        h = max(belag(*w.xz(min(max(s + a, 1e-6), w.L - 1e-6), -kante - b)) for a in (-.5, 0, .5) for b in (-.1, .35)) + .012
        # neben den Durchfahrten springt das Gelände ab: Der Streifen bleibt dort liegen, statt als steile Zunge in die Tiefe zu fallen
        return h if frei else max(h, krone(*w.xz(s)) - .42)
    return y


def auflage(P, krone, kante, belag):
    """Höhenfunktion für Zwickelplatten: am Mauerkopf krone, im Abstand kante das Gelände"""
    P = np.array(P, float)

    def y(x, z):
        q = np.array([x, z])
        d = 1e9
        for a, b in zip(P, P[1:]):
            if np.allclose(a, b):                         # zwei aneinandergesetzte Linienzüge teilen einen Punkt
                continue
            f = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            d = min(d, float(np.hypot(*(q - a - (b - a) * f))))
        f = np.clip((d - .45) / max(.1, kante - .45), 0, 1)
        # ein Eckpunkt knapp vor der Mauer läse sonst die Höhe des Ufers ab, die Platte hinge als Dreieck an der Wand herunter
        return (krone(x, z) * (1 - f) + max(belag(x, z) + .015, krone(x, z) - .4) * f) + .006
    return y


def platte(g, P, y, tief=.4):
    """einzelne Belagplatte mit senkrechtem Rand, schließt Zwickel zwischen zwei Plattenstreifen; y = Höhe oder y(x, z)"""
    if callable(y):
        P = P if flaeche2(P) < 0 else P[::-1]
        H = [y(*p) for p in P]
        g.poly('Platten', [(x, h, z) for (x, z), h in zip(P, H)], n=(0, 1, 0), age=.55, ash=1.0)
        for (a, ya), (b, yb) in zip(zip(P, H), list(zip(P[1:], H[1:])) + [(P[0], H[0])]):
            w = Wand([a, b])
            g.add('Platten', [(a[0], ya - tief, a[1]), (b[0], yb - tief, b[1]), (b[0], yb, b[1]), (a[0], ya, a[1])], np.repeat([[w.n[0][0], 0, w.n[0][1]]], 4, 0), [(0, 0), (w.L, 0), (w.L, tief), (0, tief)], [(0, 1, 2), (0, 2, 3)], age=.6, ash=0)
        return
    P = P if flaeche2(P) < 0 else P[::-1]
    g.poly('Platten', [(x, y, z) for x, z in P], n=(0, 1, 0), age=.55, ash=1.0)
    for a, b in zip(P, P[1:] + P[:1]):
        w = Wand([a, b])
        g.rect(w, 0, w.L, y - tief, y, 0, 'Platten', age=.6, ash=0)


def quad(a, b, c, d):
    return [tuple(map(float, p)) for p in (a, b, c, a, c, d)]


def tonne(g, a, b, o, ya, yb, alt=(.80, .93), dicke=0.0, gurte=0, mat='Stone'):
    """Tonnengewölbe zwischen zwei Portalmitten a, b (x, z); o = Bogenöffnung (Breite, Kämpfer- und Stichhöhe), Sohle ya -> yb.
    Wände bis zum Kämpfer mit Quaderfugen, Rundstab am Kämpfer, darüber die geschwärzte Tonne"""
    a, b = np.array(a, float), np.array(b, float)
    t = (b - a) / np.linalg.norm(b - a)
    L = float(np.linalg.norm(b - a))
    n = np.array([-t[1], t[0]])
    h = o.w / 2
    ns = max(2, int(L / (9 if lmlib.FLACH else 4.4 if lmlib.GROB else 2.2)))
    f = np.linspace(0, L, ns + 1)
    for q in (-1, 1):
        w = Wand([tuple(a + n * q * h), tuple(b + n * q * h)] if q < 0 else [tuple(b + n * q * h), tuple(a + n * q * h)])
        g.rect(w, 0, L, min(ya, yb) - .8, o.y1 - .16, 0, mat, age=alt[0], ash=1.0)
        g.sweep(mat, w.teil(0, L), [(0, o.y1 - .17), (.10, o.y1 - .15), (.17, o.y1 - .07), (.18, o.y1 + .01), (.13, o.y1 + .10), (0, o.y1 + .16)], caps=True, age=alt[1], ash=0)
    nt = 9 if lmlib.FLACH else 13 if lmlib.GROB else 21
    th = np.linspace(0, math.pi, nt)
    X, Y = -h * np.cos(th), o.y1 + o.rise * np.sin(th)
    bl = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(Y)))])
    V = np.empty((ns + 1, nt, 3)); N = np.empty_like(V); U = np.empty((ns + 1, nt, 2))
    nx, ny = np.cos(th) / h, -np.sin(th) / o.rise
    le = np.hypot(nx, ny)
    for i, s in enumerate(f):
        c = a + t * s
        V[i, :, 0], V[i, :, 1], V[i, :, 2] = c[0] + n[0] * X, Y, c[1] + n[1] * X
        N[i, :, 0], N[i, :, 1], N[i, :, 2] = n[0] * nx / le, ny / le, n[1] * nx / le
        U[i, :, 0], U[i, :, 1] = s, bl
    g.grid(mat, V, N, U, age=alt[1], ash=.8)


def bogenring(g, w, o, br=.85, vor=.10, n=21, schluss=.14, mat='Stone', alt=(.55, .85), tief=.6, d=0.0):
    """Keilsteinring um eine Bogenöffnung, Steine wechseln in Ton und Länge, Schlussstein tritt vor"""
    th = np.linspace(0, math.pi, n + 1)
    h = o.w / 2
    P = lambda a, r: (o.c - (h + r) * math.cos(a), o.y1 + (o.rise + r) * math.sin(a))
    rng = np.random.default_rng(int(o.c * 10) % 997)
    for i in range(n):
        a, b = th[i] + .0035, th[i + 1] - .0035
        k = (i == n // 2)
        l = br + (.28 if k else (.14 if i % 2 else 0))
        v = vor + (schluss if k else 0) + rng.uniform(-.012, .012)
        q = [P(a, 0), P(a, l), P(b, l), P(b, 0)]
        g.sweep(mat, q, [(0, d), (0, d + v - .02), (-.02, d + v)], w=w, plane='v', closed=True, age=rng.uniform(*alt), ash=0)
        V, N = w.map(np.array([p[0] for p in q]), np.array([p[1] for p in q]), np.full(4, d + v), np.repeat([[0, 0, 1.0]], 4, 0))
        g.add(mat, V, N, np.array(q), [(0, 1, 2), (0, 2, 3)], age=rng.uniform(*alt), ash=0)
    s = o.contour()
    g.sweep(mat, s, [(0, d + vor), (0, d - tief)], w=w, plane='v', age=.85, ash=0)


def blockstufe(g, p, t, n, q0, q1, y, rise, tread, rng, alt=.5, laenge=1.9, mat='Stone'):
    """eine Stufe aus einzelnen Blöcken: Setzstufe, gefaste Kante, Auftritt. p = Punkt auf der Vorderkante bei q = 0"""
    m = 1 if lmlib.GROB else max(1, int(round((q1 - q0) / laenge)))
    x = np.linspace(q0, q1, m + 1)
    if m > 1:
        x[1:-1] += rng.uniform(-.35, .35, m - 1)
    for a, b in zip(x[:-1], x[1:]):
        dy, ag = rng.uniform(-.004, .003), alt + rng.uniform(-.10, .12)
        r = [((0, -rise - .02), (-1, 0)), ((0, -.016), (-1, 0)), ((.016, 0), (-.6, .8)), ((.05, 0), (0, 1)), ((tread + .03, .002), (0, 1))]
        bl = [0, rise, rise + .02, rise + .05, rise + tread]
        if lmlib.GROB:                                            # Setzstufe und Auftritt, ohne Fase
            r, bl = [r[0], ((0, 0), (-.7, .7)), r[4]], [0, rise, rise + tread]
        V = [[(*(p + t * ds + n * q), 0) for (ds, _), _ in r] for q in (a + .003, b - .003)]
        V = np.array([[(v[0], y + dy + rr[0][1], v[1]) for v, rr in zip(row, r)] for row in V])
        N = np.array([[(t[0] * rr[1][0], rr[1][1], t[1] * rr[1][0]) for rr in r]] * 2)
        U = np.array([[(q, v) for v in bl] for q in (a, b)])
        g.grid(mat, V, N, U, age=ag, ash=0)


def postament(g, c, yaw, y0, y1, br, alt=.9, mat='Stone', sockel=.0):
    """Sockel einer Figurengruppe: Unterblock, zweiter Block, Karnies, Schaft, Deckplatte (Vier Tageszeiten)"""
    a, b = math.cos(yaw), math.sin(yaw)
    q = lambda h: [(c[0] + x * a + z * b, c[1] - x * b + z * a) for x, z in ((-h, h), (h, h), (h, -h), (-h, -h))]
    H = y1 - y0
    h = br / 2
    P = [(.17, y0 - sockel), (.17, y0 + H * .20), (.155, y0 + H * .215), (.075, y0 + H * .225), (.075, y0 + H * .50), (.055, y0 + H * .515)]
    K = [(.055, y0 + H * .515), (.03, y0 + H * .55), (-.03, y0 + H * .585), (-.05, y0 + H * .62), (-.02, y0 + H * .635), (-.02, y0 + H * .665), (-.07, y0 + H * .685), (-.09, y0 + H * .71)]
    D = [(-.09, y0 + H * .71), (-.09, y0 + H * .885), (-.06, y0 + H * .90), (0, y0 + H * .925), (.01, y0 + H * .935), (.01, y1 - .02), (-.01, y1), (-h * .98, y1 + .004)]
    for pr in (P, K, D):
        g.sweep(mat, q(h), pr, closed=True, age=alt, ash=0)
    k = h + .15
    g.kol(q(k), y0 - .5, y1)


def laterne(g, x, z, y, ho=4.1):
    """gusseiserner Kandelaber mit vierseitiger Laterne (die Leuchte selbst setzt das Spiel)"""
    g.lathe('Eisen', (x, z), [(.17, y), (.17, y + .10), (.12, y + .16), (.13, y + .62), (.15, y + .66), (.10, y + .74), (.055, y + .84), (.045, y + ho * .72), (.075, y + ho * .73), (.04, y + ho * .75), (.03, y + ho * .82)], 10, **N0)


def portal(g, P0, P1, c, breite, y1, rise, fuss, krone, ring=.85, alt=(.62, .80, .86), kante=2.9, tief=.7, gurt=True, pfeiler=.95, boesch=None, nachbar=(None, None), belag=None):
    """ebenes Mauerstück mit Bogendurchfahrt: Quaderwand, Pfeiler neben der Öffnung, Kämpfergurt, Keilsteinring, Sims.
    P0 -> P1 Grundlinie, c = Laufmeter der Bogenmitte. boesch und nachbar (Punkt vor P0, Punkt nach P1) führen den geböschten
    Fuß auf Gehrung in die Nachbarmauer, sonst klafft dort ein Keil. Gibt Öffnung und Wand zurück"""
    w = Wand([P0, P1])
    o = Op(c, breite, fuss, y1, 'arch', n=20)
    o.rise, o.top = rise, y1 + rise
    K = krone(*w.xz(c))
    g.panel(w, 0, w.L, y1 - .02, K - .36, [o], age=alt[0], ash=1.0)
    for a, b in ((0, o.a - pfeiler), (o.b + pfeiler, w.L)):
        if b - a > .15:
            Q = [w.xz(a), w.xz(b)]
            nur = None
            if a == 0 and nachbar[0]:
                Q, nur = [nachbar[0]] + Q, [1]
            elif b == w.L and nachbar[1]:
                Q, nur = Q + [nachbar[1]], [0]
            aus = .38 if boesch is None else .05 + boesch * (y1 - .02 - fuss + .6)
            loft(g, 'Stone', Q, lambda s, x, z: [(aus, fuss - .6), (.05, y1 - .02)], 3.0, nur, age=alt[1], ash=1.0)
            stirnen(g, Q, lambda s, x, z: [(aus, fuss - .6), (.05, y1 - .02)], nur, 'Stone', alt[1])
    for a, b, q in ((o.a - pfeiler, o.a, 1), (o.b, o.b + pfeiler, -1)):
        a, b = max(0, a), min(w.L, b)
        if b - a < .1:
            continue
        g.box(w, a, b, fuss - .6, y1 - .16, -tief, .42 if boesch is None else .50, faces='flr', c=.03, age=alt[1] - .1, ash=1.0)
    if gurt:
        pr = [(.05, y1 - .17), (.16, y1 - .14), (.225, y1 - .06), (.235, y1 + .02), (.20, y1 + .10), (.12, y1 + .16), (0, y1 + .19)]
        for a, b in ((0, o.a), (o.b, w.L)):
            if b - a > .1:
                pf = [p for p in ((o.a - pfeiler), (o.b + pfeiler)) if a < p < b]
                g.sweep('Stone', [(a, 0), (b, 0)], [(d + .02, y) for d, y in pr], w=w, base=.0, caps=True, age=alt[2], ash=0)
    bogenring(g, w, o, ring, .09, tief=tief)
    futtermauer(g, [P0, P1], krone, None, 0, lambda x, z: fuss, alt, kante, teile='s', kol=False, belag=belag)
    # Kollision: Wand beiderseits und über dem Bogen
    for a, b, y0 in ((0, o.a, fuss - 1), (o.b, w.L, fuss - 1), (o.a, o.b, o.top - .5)):
        p, q = w.xz(a), w.xz(b)
        if b - a > .05:
            g.col += quad((p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], K + 1, q[1]), (p[0], K + 1, p[1]))
    return o, w


def gasse(g, a, b, profil, breite, fahr=6.0, bord=.12):
    """Sohle einer Durchfahrt: Pflasterbahn, Granitborde und Gehsteigplatten. profil = [(Anteil, Höhe)]"""
    a, b = np.array(a, float), np.array(b, float)
    L = float(np.linalg.norm(b - a))
    t = (b - a) / L
    n = np.array([-t[1], t[0]])
    # vor beiden Portalen reicht die Sohle 65 cm hinaus (so genau trifft der Geländeausschnitt die Mauerflucht), dann taucht
    # sie unter das Gelände. Der Bordstein ist dort abgesenkt, sonst läge der Gehweg als Zunge auf dem Platz
    f = np.unique(np.concatenate([np.linspace(0, 1, int(L / 1.5) + 2), [p[0] for p in profil], [-.85 / L, -.65 / L, .6 / L, 1 - .6 / L, 1 + .65 / L, 1 + .85 / L]]))
    f = f[(f > -.86 / L) & (f < 1 + .86 / L)]
    y = np.interp(f, [p[0] for p in profil], [p[1] for p in profil])
    y[[0, -1]] -= .30
    hub = np.clip((np.minimum(f, 1 - f) * L + .65) / 1.25, .08, 1)
    h, k = breite / 2 + .15, fahr / 2
    Q = [(-h, bord, 'Gehweg'), (-k - .16, bord, 'Granit'), (-k, bord, 'Granit'), (-k, 0, 'Pflaster'), (0, .05, 'Pflaster'), (k, 0, 'Granit'), (k, bord, 'Granit'), (k + .16, bord, 'Gehweg'), (h, bord, None)]
    for (q0, h0, m), (q1, h1, _) in zip(Q, Q[1:]):
        V = np.stack([np.stack([a[0] + t[0] * L * f + n[0] * q, y + e * hub, a[1] + t[1] * L * f + n[1] * q], 1) for q, e in ((q0, h0), (q1, h1))], 1)
        N = np.array([n[0] * -(h1 - h0), abs(q1 - q0), n[1] * -(h1 - h0)]) if abs(q1 - q0) > 1e-6 else np.array([-n[0] * np.sign(h0 - h1) * -1, 0, -n[1] * np.sign(h0 - h1) * -1])
        N = N / np.linalg.norm(N)
        U = np.stack([np.stack([L * f, np.full_like(f, q)], 1) for q in (q0, q1 + (h1 - h0 if q0 == q1 else 0))], 1)
        g.grid(m, V, np.broadcast_to(N, V.shape).copy(), U, age=.6, ash=1.0)


def schirm(g, x, z, y, r=1.75, zu=False, mat='Schirm'):
    """Sonnenschirm, aufgespannt mit acht Bahnen und Volant oder zusammengelegt"""
    g.lathe('Zink', (x, z), [(.28, y), (.28, y + .07), (.03, y + .09), (.025, y + 2.55)], 8, **N0)
    if zu:
        g.lathe(mat, (x, z), [(.05, y + .95), (.15, y + 1.1), (.13, y + 1.6), (.09, y + 2.3), (.02, y + 2.65)], 8, **N0)
        return
    for i in range(8):
        a, b = math.radians(45 * i), math.radians(45 * i + 45)
        P = [(x, y + 2.75, z), (x + r * math.cos(a), y + 2.15, z + r * math.sin(a)), (x + r * math.cos(b), y + 2.15, z + r * math.sin(b))]
        g.dach(mat, P, **N0)
        g.poly(mat, [(p[0], p[1] - .015, p[2]) for p in P], n=(0, -1, 0), **N0)
        g.poly(mat, [P[1], P[2], (P[2][0], y + 1.98, P[2][2]), (P[1][0], y + 1.98, P[1][2])], n=(math.cos((a + b) / 2), 0, math.sin((a + b) / 2)), **N0)
        stab(g, (x, y + 2.25, z), (P[1][0], y + 2.13, P[1][2]), .011, mat='Zink')


def tisch(g, x, z, y, rng):
    """Bistrotisch mit zwei bis vier Stühlen"""
    g.lathe('Zink', (x, z), [(.22, y), (.22, y + .03), (.025, y + .05), (.025, y + .70), (.36, y + .71), (.36, y + .735), (0, y + .74)], 10, **N0)
    for i in range(int(rng.integers(2, 5))):
        a = rng.uniform(-.3, .3) + i * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        P = lambda u, v, h: (x + c * u - s * v, y + h, z + s * u + c * v)
        for u in (.52, .90):
            for v in (-.19, .19):
                stab(g, P(u, v, 0), P(u, v, .44 if u < .6 else .86), .011)
        g.poly('Rahmen', [P(.50, -.21, .45), P(.92, -.21, .45), P(.92, .21, .45), P(.50, .21, .45)], n=(0, 1, 0), **N0)
        g.poly('Rahmen', [P(.915, -.2, .62), P(.915, .2, .62), P(.93, .2, .86), P(.93, -.2, .86)], n=(-c, 0, -s), **N0)
        g.poly('Rahmen', [P(.925, -.2, .62), P(.925, .2, .62), P(.94, .2, .86), P(.94, -.2, .86)], n=(c, 0, s), **N0)


def kuebelbaum(g, x, z, y, rng, h=2.6, r=.72):
    """Olivenbäumchen im quadratischen Tonkübel; Krone aus einzelnen Blättern (nur in der Nähe)"""
    e = .27
    Q = [(x - e, z - e), (x + e, z - e), (x + e, z + e), (x - e, z + e)]
    Q = Q if flaeche2(Q) < 0 else Q[::-1]
    g.sweep('Ton', Q, [(-.07, y), (.0, y + .46), (.035, y + .47), (.035, y + .56), (-.02, y + .56), (-.03, y + .50)], closed=True, **N0)
    g.poly('Erde', [(a, y + .51, b) for a, b in gehrung(Q, -.02)], n=(0, 1, 0), **N0)
    vor = g.grp
    g.grp = 'nah'
    k = y + h - r * .8
    dx, dz = rng.normal(0, .05, 2)
    g.tube('Rinde', [(x, y + .5, z), (x + dx, y + 1.1, z + dz), (x - dx * .5, k, z - dz * .5)], [.036, .030, .020], 6, **N0)
    for i in range(9):
        a, b = rng.uniform(0, 2 * math.pi), rng.uniform(-.2, .9)
        q = (x + r * .75 * math.cos(a) * math.cos(b), k + r * .7 * math.sin(b), z + r * .75 * math.sin(a) * math.cos(b))
        g.tube('Rinde', [(x, k - .25, z), q], [.014, .004], 4, **N0)
    n = 950
    v = rng.normal(size=(n, 3))
    v /= np.linalg.norm(v, axis=1)[:, None]
    # Blätter sitzen zum Kronenrand hin dichter, einzelne Triebe ragen heraus
    c = np.array([x, k, z]) + v * (r * rng.uniform(.35, 1.0, n) ** .45 * (1 + .22 * np.sin(v[:, 0] * 7 + v[:, 2] * 5)))[:, None] * [1, .82, 1]
    t = v + rng.normal(0, .8, (n, 3))
    t /= np.linalg.norm(t, axis=1)[:, None]
    q = np.cross(t, rng.normal(size=(n, 3)))
    q /= np.linalg.norm(q, axis=1)[:, None]
    L, B = rng.uniform(.10, .17, n)[:, None], .026
    P = np.stack([c - t * L * .5, c + q * B, c + t * L * .5, c - q * B], 1).reshape(-1, 3)
    N = np.repeat(v * .8 + [0, .35, 0], 4, 0)
    N /= np.linalg.norm(N, axis=1)[:, None]
    F = [f for i in range(0, 4 * n, 4) for f in ((i, i + 1, i + 2), (i, i + 2, i + 3))]
    g.add('Laub', P, N, np.zeros((4 * n, 2)), F, **N0)
    g.grp = vor
