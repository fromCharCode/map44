"""Bauglieder für Hallen: geneigte Dachflächen mit Oberlichtern, Binder aus Stäben, Industriefenster, Warnstreifen, Rillenschienen.

Grundrissmaße (u, v): u entlang der Halle nach Nordnordost, v quer nach Ostsüdost. Im Modell liegt x = v und z = -u.
"""
from wagenlib import *
from modlib import flaeche


def P(u, v):
    return (v, -u)


def wand(u0, v0, u1, v1):
    """von außen gesehen von links nach rechts"""
    return Wand([P(u0, v0), P(u1, v1)])


def quad(g, mat, A, n, uv=None):
    g.poly(mat, A, uv=None if uv is None else np.array(uv, float), n=n, **N0)


def kasten(g, mat, u0, u1, v0, v1, y0, y1):
    klotz(g, mat, *sorted((v0, v1)), y0, y1, *sorted((-u0, -u1)))


def schraege(g, mat, p0, es, L, et, T, loch=(), innen=None, dick=.16, rand=None, weite=5.5, glas=None, rahmen='TmRahmen'):
    """Dachfläche ab p0 (u, v, y) an der Traufe: es Richtung der Traufe (du, dv), et Richtung zum First (du, dv, dy), T schräge Länge.
    loch [(s0, s1, t0, t1)] Oberlichter; innen: Werkstoff der Untersicht im Abstand dick"""
    es, et = np.array([*es, 0.0]), np.array(et, float)
    et = et / np.linalg.norm(et)
    w = weite if not lmlib.GROB else 18.0
    S = sorted({0.0, L} | {float(q) for l in loch for q in l[:2]} | {float(q) for q in np.arange(w, L - .5, w)})
    Tt = sorted({0.0, T} | {float(q) for l in loch for q in l[2:]})
    X = lambda s, t, d=0.0: np.array(p0, float) + es * s + et * t + nn * d
    nn = np.cross(es, et)
    R = lambda q: (q[1], q[2], -q[0])                          # (u, v, y) ins Modell
    nn = nn if nn[2] > 0 else -nn
    nm = (nn[1], nn[2], -nn[0])
    for a, b in zip(S, S[1:]):
        for c, d in zip(Tt, Tt[1:]):
            if any(l[0] - 1e-6 <= a and b <= l[1] + 1e-6 and l[2] - 1e-6 <= c and d <= l[3] + 1e-6 for l in loch):
                continue
            uv = [(a, c), (b, c), (b, d), (a, d)]
            g.poly(mat, [R(X(*q)) for q in uv], uv=np.array(uv), n=nm, **N0)
            if innen and not lmlib.GROB:
                g.poly(innen, [R(X(*q, -dick)) for q in uv], uv=np.array(uv), n=tuple(-np.array(nm)), **N0)
    if lmlib.GROB:
        return
    for a, b, c, d in loch:
        E = [(a, c), (b, c), (b, d), (a, d)]
        m = np.array([(a + b) / 2, (c + d) / 2])
        for i in range(4):
            p, q = E[i], E[(i + 1) % 4]
            r = (es * (m[0] - (p[0] + q[0]) / 2) + et * (m[1] - (p[1] + q[1]) / 2))
            r = np.array([r[1], r[2], -r[0]])
            g.poly(rahmen, [R(X(*p, .10)), R(X(*q, .10)), R(X(*q, -dick)), R(X(*p, -dick))], n=tuple(r), **N0)
            g.poly(rahmen, [R(X(*p, .10)), R(X(*q, .10)), R(X(*q, 0)), R(X(*p, 0))], n=tuple(-r), **N0)
        vor, g.grp = g.grp, 'glas'
        g.poly(glas or 'TmOberlicht', [R(X(*q, .07)) for q in E], n=nm, **N0)
        g.grp = vor
        for k in range(1, 3):
            s = a + (b - a) * k / 3
            stab(g, rahmen, R(X(s, c, .07)), R(X(s, d, .07)), .05, .05)


def stab(g, mat, a, b, br, h, enden=True):
    """Balken zwischen zwei Raumpunkten, br waagerecht, h in der Höhe"""
    if lmlib.GROB:
        return
    a, b = np.array(a, float), np.array(b, float)
    t = (b - a) / np.linalg.norm(b - a)
    q = np.cross(t, [0, 1.0, 0])
    q = q / np.linalg.norm(q) if np.linalg.norm(q) > 1e-3 else np.array([1.0, 0, 0])
    o = np.cross(q, t)
    k = max(1, int(np.linalg.norm(b - a) / 3.0 + .5))
    Q = [a + (b - a) * i / k for i in range(k + 1)]
    for n, m, x, y in ((q, o, br / 2, h / 2), (-q, o, br / 2, h / 2), (o, q, h / 2, br / 2), (-o, q, h / 2, br / 2)):
        for c, d in zip(Q, Q[1:]):
            g.poly(mat, [c + n * x - m * y, d + n * x - m * y, d + n * x + m * y, c + n * x + m * y], n=tuple(n), **N0)
    if enden:
        for c, n in ((a, -t), (b, t)):
            g.poly(mat, [c - q * br / 2 - o * h / 2, c + q * br / 2 - o * h / 2, c + q * br / 2 + o * h / 2, c - q * br / 2 + o * h / 2], n=tuple(n), **N0)


def industriefenster(g, w, a, b, y0, y1, cols, rows, rise=0.0, tief=.14, dick=.40, mat='TmPutz', innen='TmWand', glas='TmGlas', rahmen='TmRahmen', fluegel=True):
    """Stahlfenster mit Sprossen; gibt die Öffnung für die Wandfläche zurück"""
    o = Oef(w, a, b, y0, y1, r=0, rise=rise)
    if lmlib.GROB:
        g.rect(w, a, b, y0, y1 - rise * .5, .03, 'TmFensterFern', **N0)
        return o
    fenster(g, w, o, mat, tief=tief, br=.01, innen=innen, glas=glas, dick=dick)
    d = -tief
    for i in range(0, cols + 1):
        x = a + .03 + (b - a - .06) * i / cols
        h = float(o.hi(np.array([x]))[0])
        g.box(w, x - .018, x + .018, y0, h, d - .02, d + .02, rahmen, faces='flr', **N0)
    for j in range(0, rows + 1):
        y = y0 + .03 + (y1 - rise - y0 - .06) * j / rows
        g.box(w, a, b, y - .018, y + .018, d - .02, d + .02, rahmen, faces='ftb', **N0)
    if fluegel:
        m = a + (b - a) * (cols // 2 if cols % 2 else cols / 2 - 1) / cols
        p = y0 + .03 + (y1 - rise - y0 - .06) * 1 / rows
        q = y0 + .03 + (y1 - rise - y0 - .06) * 2 / rows
        for s0, s1, t0, t1 in ((m, m + (b - a) / cols, p - .03, p + .03), (m, m + (b - a) / cols, q - .03, q + .03)):
            g.box(w, s0, s1, t0, t1, d - .03, d + .035, rahmen, faces='ftb', **N0)
    g.box(w, a - .04, b + .04, y0 - .05, y0 + .01, -tief, .06, 'TmBlech', faces='ftblr', **N0)
    return o


def zweischalig(g, w, s0, s1, y0, y1, ops, mat, innen=None, dick=.40):
    """Mauer mit beiden Ansichtsseiten"""
    O = [o for o in ops if o.a >= s0 - 1e-3 and o.b <= s1 + 1e-3 and o.y0 < y1 - 1e-3 and o.y1 > y0 + 1e-3]
    if lmlib.GROB:
        O = [o for o in O if getattr(o, 'durchgang', False)]
    g.panel(w, s0, s1, y0, y1, O, mat=mat, **N0)
    if innen and not lmlib.GROB:
        t = Geo()
        t.panel(w, s0, s1, y0, y1, O, d=-dick, mat=innen, **N0)
        kehr(g, t)


def durchgang(g, w, a, b, y0, y1, dick=.40, mat='TmPutz'):
    """offene Tür: Öffnung mit Leibung"""
    o = Oef(w, a, b, y0, y1, r=0)
    o.durchgang = True
    for s, n in ((a, 1.0), (b, -1.0)):
        V, N = w.map(np.full((2, 2), s), np.array([[y0, y0], [y1, y1]]), np.array([[0, -dick], [0, -dick]]), np.broadcast_to(np.array([n, 0, 0]), (2, 2, 3)))
        g.grid(mat, V, N, np.array([[[0, y0], [dick, y0]], [[0, y1], [dick, y1]]]), **N0)
    V, N = w.map(np.array([[a, a], [b, b]]), np.full((2, 2), y1), np.array([[0, -dick], [0, -dick]]), np.broadcast_to(np.array([0, -1.0, 0]), (2, 2, 3)))
    g.grid(mat, V, N, np.array([[[a, 0], [a, dick]], [[b, 0], [b, dick]]]), **N0)
    return o


def winkelstreifen(g, w, s0, s1, y0, y1, t=.13, d=.004):
    """schwarze Winkel auf gelbem Grund"""
    if lmlib.GROB:
        return
    m, h = (s0 + s1) / 2, (s1 - s0) / 2
    y = y0 - h
    while y < y1:
        for q in (1, -1):
            A = [(m, y + h), (m + q * h, y), (m + q * h, y + t), (m, y + h + t)]
            A = [(s, min(max(v, y0), y1)) for s, v in A]
            if max(v for _, v in A) - min(v for _, v in A) > .02:
                g.poly('TmSchwarz', [tuple(w.map(np.array([s]), np.array([v]), np.array([d]))[0]) for s, v in A], n=(w.n[0][0], 0, w.n[0][1]), **N0)
        y += 2 * t


def schraegstreifen(g, u0, u1, v, br, y=.006, t=.16):
    """gelb-schwarze Kante am Boden entlang der Grube"""
    if lmlib.GROB:
        return
    g.poly('TmGelb', [(v, y - .003, -u0), (v + br, y - .003, -u0), (v + br, y - .003, -u1), (v, y - .003, -u1)], n=(0, 1, 0), **N0)
    n = int((u1 - u0 - br) / (2 * t))
    for i in range(n):
        u = u0 + .05 + i * 2 * t
        g.poly('TmSchwarz', [(v, y, -u), (v, y, -u - t), (v + br, y, -u - t - br * .9), (v + br, y, -u - br * .9)], n=(0, 1, 0), **N0)


def schiene(g, L, y=0.0, mat='TmSchiene', nut='TmNut', spur=1.45, hoch=.010):
    """Rillenschienen entlang einer Linie L [(u, v)] im ebenen Boden"""
    if lmlib.GROB:
        return
    Q = np.array([P(*q) for q in L], float)
    t = np.gradient(Q, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    for a, b, m, h in ((spur / 2, spur / 2 + .056, mat, hoch), (spur / 2 - .038, spur / 2, nut, hoch * .5), (spur / 2 - .052, spur / 2 - .038, mat, hoch)):
        for q in (1, -1):
            A, B = Q + n * q * a, Q + n * q * b
            for i in range(len(Q) - 1):
                k = max(1, int(np.linalg.norm(Q[i + 1] - Q[i]) / 6))
                for j in range(k):
                    f, e = j / k, (j + 1) / k
                    p = [A[i] + (A[i + 1] - A[i]) * f, A[i] + (A[i + 1] - A[i]) * e, B[i] + (B[i + 1] - B[i]) * e, B[i] + (B[i + 1] - B[i]) * f]
                    g.poly(m, [(r[0], y + h, r[1]) for r in p], n=(0, 1, 0), **N0)


def bogenring(g, w, o, br, d, mat):
    """gemauerter Bogen über einer Öffnung mit Stichbogen"""
    if lmlib.GROB:
        return
    s = np.linspace(o.a, o.b, 9)
    y = o.hi(s)
    m = np.array([o.c, o.y1 - o.bogen - 1.1 * o.w])
    Q = np.stack([s, y], 1)
    R = Q + (Q - m) / np.linalg.norm(Q - m, axis=1, keepdims=True) * br
    for i in range(8):
        S = np.array([Q[i, 0], Q[i + 1, 0], R[i + 1, 0], R[i, 0]])
        Y = np.array([Q[i, 1], Q[i + 1, 1], R[i + 1, 1], R[i, 1]])
        V, N = w.map(S, Y, np.full(4, d), np.broadcast_to(np.array([0, 0, 1.0]), (4, 3)))
        l = i * o.w / 8
        g.add(mat, V, N, [(0, l), (0, l + o.w / 8), (br, l + o.w / 8), (br, l)], [[0, 1, 2], [0, 2, 3]], **N0)
    V = [tuple(w.map(np.array([q[0]]), np.array([q[1]]), np.array([d]))[0]) for q in R]
    X = [tuple(w.map(np.array([q[0]]), np.array([q[1]]), np.array([0.0]))[0]) for q in R]
    for i in range(8):
        g.poly(mat, [V[i], V[i + 1], X[i + 1], X[i]], n=(0, 1, 0), **N0)


def stuetze(g, u, v, y1, r=.115, sockel=True):
    """runde Stahlstütze mit gelb-schwarz markiertem Sockel"""
    x, z = P(u, v)
    g.lathe('TmStahl', (x, z), [(r + .05, .74), (r + .05, .84), (r, .90), (r, y1 - .35), (r + .03, y1 - .30), (r + .03, y1 - .24), (r, y1 - .20), (r + .10, y1)], 14, **N0)
    if sockel:
        a = .24
        kasten(g, 'TmGelb', u - a, u + a, v - a, v + a, 0, .74)
        for w in (Wand([(x - a, z + a), (x + a, z + a)]), Wand([(x + a, z + a), (x + a, z - a)]), Wand([(x + a, z - a), (x - a, z - a)]), Wand([(x - a, z - a), (x - a, z + a)])):
            winkelstreifen(g, w, 0, 2 * a, .02, .72)
    g.kol([(x - .25, z - .25), (x + .25, z - .25), (x + .25, z + .25), (x - .25, z + .25)], 0, y1)


def versetzt(g, h, ort, gier=0.0):
    """hängt das Teilmodell h um gier Grad gedreht an der Stelle ort (x, y, z) an"""
    a = math.radians(gier)
    R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    for k, L in h.ch.items():
        for V, N, U, C, F in L:
            g.ch.setdefault(k, []).append((V @ R.T + np.array(ort), N @ R.T, U, C, F))
    g.col += [tuple(R @ np.array(p) + np.array(ort)) for p in h.col]
