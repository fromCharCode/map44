"""Villen an der Loschwitzer Straße in Blasewitz -> godot/assets/models/blasewitz/loschwitzer/<name>.glb

  haeuser.py <karte/tiles> [Name ...]

Baukörper und Dach: LoD2 des GeoSN. Ansichten: nach frei lizenzierten Fotos bei Wikimedia Commons (nur angesehen), je Haus genannt. Was das Foto nicht zeigt, ist ANNAHME und schlicht gehalten.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from villa import *  # noqa: E402,F401,F403

from haus import kappen  # noqa: E402
from haus import rahmen as rahmen_auf  # noqa: E402
from shapely.geometry import MultiLineString  # noqa: E402

V = Sammlung("loschwitzer")


# ---------------------------------------------------------------------- Bauteile, die nur an dieser Straße vorkommen
def loch(x, b, ab, bis, form="gerade", g=0):
    """Öffnung ohne Fenster, etwa die offene Seite einer Loggia"""
    return e(x, je={g: dict(art="loch", o=oeffnung(x, b, ab, bis, form), bau=lambda *_: None)})


def saeulen(h, s, f, xs, t, y0, y1, r=0.2, stoff=None):
    """Freie Säulen in der Tiefe t hinter der Front"""
    for x in xs:
        h.saeule(s, rahmen_auf(h, h.f(f)), x, t, y0, y1, r, stoff or h.fronten[0][2]["stein"])


def giebel_ab(h, y):
    """Giebelstücke des LoD2 erst ab der Höhe y behalten: Darunter liegen sie auf der eigenen Wand und verdecken deren Fenster, darüber schließen sie das Dach"""
    for b in h.teile:
        G, neu = b.get("gables") or [], []
        for k in range(0, len(G) - 10, 11):
            P = kappen(np.array(G[k + 2:k + 11], float).reshape(3, 3), [(np.array([0.0, -1.0, 0.0]), -(y + h.ref - b["ref"]))])
            for m in range(1, len(P) - 1):
                neu += [float(w) for w in (*G[k:k + 2], *P[0], *P[m], *P[m + 1])]
        b["gables"] = neu


def ringe(P, d_):
    """Vieleck (von außen links nach rechts) um d_ nach innen versetzt, Ecken auf Gehrung"""
    n, aus = len(P), []
    for i in range(n):
        a, b, c = (np.asarray(P[(i + k) % n], float) for k in (-1, 0, 1))
        u, w = (b - a) / math.dist(a, b), (c - b) / math.dist(b, c)
        nu, nw = np.array([u[1], -u[0]]), np.array([w[1], -w[0]])
        aus.append(b + (nu + nw) * d_ / max(1 + nu @ nw, 0.3))
    return aus


def stumpf(h, s, ring, y0, y1, einzug, stoff, oben="Blech", ueber=0.35, gitter_=False, unter="Fensterweiss"):
    """Gekapptes Walmdach oder Pyramidenstumpf über einem Vieleck, auf Wunsch mit Eisengitter um die Platte"""
    n = h.netze[s]
    A, B = [h.lokal(w) for w in ringe(ring, -ueber)], [h.lokal(w) for w in ringe(ring, einzug)]
    k = len(A)
    for i in range(k):
        j = (i + 1) % k
        flaeche(n, stoff, [v(A[i][0], y0, A[i][1]), v(A[j][0], y0, A[j][1]), v(B[j][0], y1, B[j][1]), v(B[i][0], y1, B[i][1])], st(0.42, 1.0), UP)
    n.vieleck(oben, [v(w[0], y1, w[1]) for w in B], st(0.45, 0.0), None, UP)
    n.vieleck(unter, [v(w[0], y0 - 0.02, w[1]) for w in A[::-1]], st(0.4, 0.0, 0.7), None, -UP)
    if gitter_ and s < 2:
        h.bruestung(s, ringe(ring, einzug + 0.05), y1, "gitter", None, 0.7, 0.0, True)


def steilfeld(h, s, f, x0, x1, y0, y1, vor_=0.35, stoff=None):
    """Steile Mansardfläche in der Flucht der Front: unten um vor_ vorgezogen"""
    R = rahmen_auf(h, h.f(f))
    flaeche(h.netze[s], stoff or h.a.get("dach", "Schiefer"), [R.p(x0, y0, -vor_), R.p(x1, y0, -vor_), R.p(x1, y1, 0.0), R.p(x0, y1, 0.0)], st(0.42, 1.0), R.a)
    flaeche(h.netze[s], h.fronten[0][2]["stein"], [R.p(x0, y0, -vor_), R.p(x1, y0, -vor_), R.p(x1, y0, 0.0), R.p(x0, y0, 0.0)], st(0.45, 0.0, 0.7), -UP)
    for x, r_ in ((x0, -R.u), (x1, R.u)):
        flaeche(h.netze[s], stoff or "Schiefer", [R.p(x, y0, -vor_), R.p(x, y0, 0.0), R.p(x, y1, 0.0)], st(0.42, 0.0), r_)


def klappladen(h, s, f, felder, stoff):
    """Geöffnete Fensterläden: (Mitte, Fensterbreite, Sohle, Oberkante)"""
    R = rahmen_auf(h, h.f(f))
    for x, b, u, o in felder:
        for vz in (-1, 1):
            m = x + vz * (b * 0.75 + 0.14)
            if s < 2:
                kiste(h.netze[s], stoff, R, m - b / 4, m + b / 4, u, o, -0.09, -0.02, st(0.45, 0.0))
            else:
                h.netze[2].vieleck(stoff, [R.p(m - b / 4, u, -0.03), R.p(m + b / 4, u, -0.03), R.p(m + b / 4, o, -0.03), R.p(m - b / 4, o, -0.03)], st(0.45, 0.0), None, R.a)


def portikus(h, s, f, x0, x1, y0, y1, tiefe, n_, r, giebel, stoff, unterbau):
    """Tempelfront: n_ Säulen, Gebälk von y1 - 1 bis y1, Giebeldreieck mit vertieftem Feld und schlichtem Relief, Satteldach bis an das Haus"""
    n, R, m = h.netze[s], rahmen_auf(h, h.f(f)), (x0 + x1) / 2
    fuss, u = h.grund(*h.f(f)) - 0.6, y1 - 1.0
    kiste(n, unterbau, R, x0 - 0.1, x1 + 0.1, fuss, y0, -tiefe - 0.1, 0.0)
    a, b = x0 + r * 1.5, x1 - r * 1.5
    for i in range(n_):
        h.saeule(s, R, a + (b - a) * i / (n_ - 1), -tiefe + r * 1.5, y0, u, r, stoff)
    for x in (a, b):
        kiste(n, stoff, R, x - r, x + r, y0, u, -0.12, 0.0)
    kiste(n, stoff, R, x0, x1, u, y1, -tiefe, -tiefe + r * 3)
    kiste(n, stoff, R, x0, x0 + r * 3, u, y1, -tiefe + r * 3, 0.0)
    kiste(n, stoff, R, x1 - r * 3, x1, u, y1, -tiefe + r * 3, 0.0)
    flaeche(n, "Putz", [R.p(x0, u + 0.4, 0), R.p(x0, u + 0.4, -tiefe), R.p(x1, u + 0.4, -tiefe), R.p(x1, u + 0.4, 0)], st(0.4, 0.0, 0.6), -UP)
    zug = [np.array([w[0], w[2]]) for w in (R.p(x0, 0, 0), R.p(x0, 0, -tiefe), R.p(x1, 0, -tiefe), R.p(x1, 0, 0))]
    umlauf(n, stoff, zug, [(0.0, y1 - 0.30), (0.10, y1 - 0.24), (0.34, y1 - 0.10), (0.34, y1 + 0.05), (-0.3, y1 + 0.05)] if s < 2 else [(0.0, y1 - 0.25), (0.34, y1), (-0.3, y1 + 0.05)], st(0.5, 0.0), offen=True)
    n.vieleck(stoff, [R.p(x0, y1, -tiefe + 0.12), R.p(x1, y1, -tiefe + 0.12), R.p(m, y1 + giebel - 0.1, -tiefe + 0.12)], st(0.4, 0.0, 0.85), None, R.a)
    for vz in (-1, 1):                                                    # Schräggesims und Dachfläche
        E, F, G = (x0 - 0.34 if vz < 0 else x1 + 0.34, y1 + 0.02), (m, y1 + giebel), 0.34
        o = [R.p(*E, -tiefe - 0.34), R.p(*F, -tiefe - 0.34), R.p(*F, 2.5), R.p(*E, 2.5)]
        flaeche(n, "Schiefer", [w + UP * 0.03 for w in o], st(0.42, 1.0), UP)
        flaeche(n, stoff, [R.p(*E, -tiefe - 0.34), R.p(*F, -tiefe - 0.34), R.p(F[0], F[1] - G, -tiefe - 0.34), R.p(E[0] - vz * 0.9, E[1], -tiefe - 0.34)], st(0.5, 0.0), R.a)
        flaeche(n, stoff, [R.p(E[0] - vz * 0.9, E[1], -tiefe - 0.34), R.p(F[0], F[1] - G, -tiefe - 0.34), R.p(F[0], F[1] - G, -tiefe + 0.12), R.p(E[0] - vz * 0.9, E[1], -tiefe + 0.12)], st(0.4, 0.0, 0.7), -UP)
    if s < 2:                                                             # Relief als ruhige, zur Mitte ansteigende Körper ohne Figuren
        w = (x1 - x0) / 2
        g = giebel - 0.75
        prisma(n, stoff, R, [(m - w * 0.72, y1 + 0.12), (m + w * 0.72, y1 + 0.12), (m, y1 + 0.12 + g * 0.80)], -tiefe - 0.02, -tiefe + 0.12, st(0.5, 0.0))
        for q, hh in ((-0.40, 0.30), (-0.20, 0.52), (0.0, 0.74), (0.20, 0.52), (0.40, 0.30)):
            kiste(n, stoff, R, m + q * w - 0.30, m + q * w + 0.30, y1 + 0.12, y1 + 0.12 + g * hh, -tiefe - 0.12, -tiefe, st(0.55, 0.0))


def bug(h, s, f, x0, x1, tief, y0, y1, loecher=(), stoff=None, k=9, oben=None, dach=None):
    """Gerundeter Vorbau über halber Ellipse von y0 bis y1. loecher: {Feld: (Breite, Sohle, Oberkante, Form)}, oben: Stoff der Deckfläche"""
    n, R, m, w = h.netze[s], rahmen_auf(h, h.f(f)), (x0 + x1) / 2, (x1 - x0) / 2
    k = k if s < 2 else 5
    P = [R.p(m - w * math.cos(math.pi * i / k), 0, -tief * math.sin(math.pi * i / k)) for i in range(k + 1)]
    P = [np.array([q[0], q[2]]) for q in P]
    A = h.fronten[0][2]
    stoff = stoff or A["reihen"][0]["stoff"]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        T, L = Rahmen(a, b - a), math.dist(a, b)
        lo = [oeffnung(L / 2, min(g[0], L - 0.2), g[1], g[2], *g[3:])] if s < 2 and (g := dict(loecher).get(i)) else []
        wand(n, stoff, T, [(0, y0), (L, y0)], [(0, y1), (L, y1)], lo, st(0.4))
        if lo:
            gewaende(n, T, lo, A["stein"], s, gw=0.12)
            leibung(n, stoff, T, lo[0], 0.16, st(0.4, 0.0, 0.8), -0.045)
            scheibe(n, T, lo[0], s, A["rahmen"], (i, m), "kreuz", tief=0.12)
    if oben:
        n.vieleck(oben, [v(q[0], y1 + 0.01, q[1]) for q in P], st(0.45, 0.0), None, UP)
        umlauf(n, A["stein"], P, [(0.0, y1 - 0.22), (0.12, y1 - 0.08), (0.12, y1 + 0.02), (-0.25, y1 + 0.03)] if s < 2 else [(0.0, y1 - 0.2), (0.12, y1), (-0.2, y1 + 0.02)], st(0.5, 0.0), offen=True)
    if dach:                                                              # (Stoff, Höhe innen, Tiefe innen): geschwungenes Dach, läuft in die Hauptfläche
        mat, yi, ti = dach
        Q = [R.p(m - w * 0.9 * math.cos(math.pi * i / k), yi, ti) for i in range(k + 1)]
        for i in range(k):
            a, b = P[i], P[i + 1]
            M_ = R.p(m, 0, 0)
            aus = [v(M_[0] + (c[0] - M_[0]) * 1.10, y1 - 0.05, M_[2] + (c[1] - M_[2]) * 1.10) for c in (a, b)]
            mitte = [aus[0] * 0.45 + Q[i] * 0.55 - UP * 0.35, aus[1] * 0.45 + Q[i + 1] * 0.55 - UP * 0.35]
            flaeche(n, mat, [aus[0], aus[1], mitte[1], mitte[0]], st(0.42, 1.0), UP)
            flaeche(n, mat, [mitte[0], mitte[1], Q[i + 1], Q[i]], st(0.42, 1.0), UP)


def fledermaus(h, s, f, x, b, t, y, hoch, neig, stoff="Ziegeldach", rahmen_="Holzbraun", glas=0.55):
    """Fledermausgaube: geschwungene Welle in der Dachfläche. t, y: Fußpunkt (Tiefe hinter der Front, Höhe), neig: Steigung der Dachfläche, glas: Anteil der verglasten Breite"""
    n, R = h.netze[s], rahmen_auf(h, h.f(f))
    k = (14, 8, 4)[s]
    xs = [x - b / 2 + b * i / k for i in range(k + 1)]
    w = lambda a: hoch * (0.5 + 0.5 * math.cos(2 * math.pi * (a - x) / b)) ** 1.15          # noqa: E731
    for a, c in zip(xs, xs[1:]):
        ha, hc = w(a), w(c)
        o = [R.p(a, y + ha + 0.03, t - 0.12), R.p(c, y + hc + 0.03, t - 0.12), R.p(c, y + hc + 0.03, t + hc / neig + 0.02), R.p(a, y + ha + 0.03, t + ha / neig + 0.02)]
        flaeche(n, stoff, o, st(0.42, 1.0), UP)
        n.vieleck("Sandsteingrau" if s else stoff, [R.p(a, y + ha - 0.09, t - 0.12), R.p(c, y + hc - 0.09, t - 0.12), o[1], o[0]], st(0.5, 0.0), None, R.a)
        innen_ = abs((a + c) / 2 - x) < b * glas / 2
        n.vieleck("GlasHaus" if innen_ else stoff, [R.p(a, y - 0.05, t), R.p(c, y - 0.05, t), R.p(c, y + hc, t), R.p(a, y + ha, t)], (1, 0.0, 0.3, 0.1) if innen_ else st(0.5, 0.0), [(a - x, -1.0), (c - x, -1.0), (c - x, hc - 1.0), (a - x, ha - 1.0)] if innen_ else None, R.a)
        if s < 2 and innen_:
            kiste(n, rahmen_, R, a - 0.03, a + 0.03, y, y + ha, t - 0.05, t)


def vase(h, s, ort, y, hoch, stoff):
    """Steinerner Dachaufsatz: Sockel und Vase"""
    if s < 2:
        c, q = h.lokal(ort), hoch
        h.netze[s].quader(stoff, (c[0], y + 0.12 * q, c[1]), (0.5 * q, 0.26 * q, 0.5 * q), (1, 0, 0), farbe=st(0.5, 0.0))
        dreh(h.netze[s], stoff, tuple(c), [(w * q, y + k * q) for w, k in ((0.14, 0.25), (0.10, 0.34), (0.26, 0.60), (0.27, 0.72), (0.17, 0.80), (0.20, 0.86), (0.05, 1.0), (0.0, 1.02))], 10 if s == 0 else 5)


def mansarde(h, s, zug, y0, y1, vor_=0.35, stoff=None, wangen=False):
    """Steile Dachfläche über einem Linienzug (h.zug), unten um vor_ vorgezogen, an den Hausecken auf Gehrung. wangen: Dreiecke an den beiden Enden"""
    umlauf(h.netze[s], stoff or h.a.get("dach", "Schiefer"), [h.lokal(p) for p in zug], [(0.0, y0), (vor_, y0), (0.0, y1)], st(0.42, 1.0), offen=True)
    for f, x, r_ in ((zug[:2], 0.0, -1), (zug[-2:], math.dist(*zug[-2:]), 1)) if wangen else ():
        R = rahmen_auf(h, tuple(np.asarray(p, float) for p in f))
        flaeche(h.netze[s], stoff or h.a.get("dach", "Schiefer"), [R.p(x, y0, -vor_), R.p(x, y0, 0.0), R.p(x, y1, 0.0)], st(0.42, 0.0), R.u * r_)


def holzerker(h, s, f, x0, x1, y0, y1, tief, felder, stoff, seiten=1, brust=0.9, sturz=0.35, rahmen=None, rand=0.14, dach="Blech", wange=(True, True)):
    """Verglaster Kasten vor der Front: felder Fenster vorn, seiten Fenster an jeder Schmalseite, darunter geschlossene Brüstung"""
    n, R = h.netze[s], rahmen_auf(h, h.f(f))
    for P, u, L, k in ((R.p(x0, 0, -tief), R.u, x1 - x0, felder), (R.p(x1, 0, -tief), -R.a, tief, seiten * wange[1]), (R.p(x0, 0, 0.0), R.a, tief, seiten * wange[0])):
        T, b = Rahmen(P, u), (L - rand) / max(k, 1) - rand
        lo = [oeffnung(rand + b / 2 + i * (b + rand), b, y0 + brust, y1 - sturz) for i in range(k)] if b > 0.25 else []
        wand(n, stoff, T, [(0, y0), (L, y0)], [(0, y1), (L, y1)], lo, st(0.4, 0.0))
        for i, o in enumerate(lo):
            if s < 2:
                leibung(n, stoff, T, o, 0.08, st(0.4, 0.0, 0.8))
            scheibe(n, T, o, s, rahmen or stoff, (i, x0), "kreuz", tief=0.07 if s < 2 else -0.004)
        for y in (y0, y0 + brust - 0.12) if s < 2 and L > 0.5 else ():
            kiste(n, stoff, T, 0.0, L, y, y + 0.12, -0.05, 0.0, st(0.45, 0.0))
    for y, w, m in ((y0, -UP, stoff), (y1, UP, dach)):
        flaeche(n, m, [R.p(x0, y, -tief), R.p(x1, y, -tief), R.p(x1, y, 0.0), R.p(x0, y, 0.0)], st(0.42, 0.0, 0.8), w)


def sattel(h, s, ecken, y0, y1, ueber=0.5, seite=0.4, stoff=None, holz="Holzbraun", dick=0.14):
    """Satteldach über einem Viereck: ecken[0] bis ecken[1] ist die vordere Traufe (von außen links nach rechts). Die Giebelwände kommen aus giebelwand"""
    n, stoff = h.netze[s], stoff or h.a.get("dach", "Schiefer")
    A, B, C, D = (np.asarray(h.lokal(p), float) for p in ecken)
    u = (B - A) / math.dist(A, B)
    M, N = (A + D) / 2 - u * seite, (B + C) / 2 + u * seite
    for P, Q, w in ((A - u * seite, B + u * seite, (A - D) / math.dist(A, D)), (C + u * seite, D - u * seite, (D - A) / math.dist(A, D))):
        fall = (y1 - y0) / (math.dist(A, D) / 2)
        P, Q = P + w * ueber, Q + w * ueber
        X, Y = (M, N) if w @ (A - D) > 0 else (N, M)
        yt = y0 - ueber * fall
        for d_, m, r in ((dick, stoff, UP), (0.0, holz, -UP)):
            flaeche(n, m, [v(P[0], yt + d_, P[1]), v(Q[0], yt + d_, Q[1]), v(Y[0], y1 + d_, Y[1]), v(X[0], y1 + d_, X[1])], st(0.42, 1.0) if d_ else st(0.4, 0.0, 0.7), r)
        flaeche(n, "Rinne" if s < 2 else stoff, [v(P[0], yt, P[1]), v(Q[0], yt, Q[1]), v(Q[0], yt + dick, Q[1]), v(P[0], yt + dick, P[1])], st(0.4, 0.0), v(w[0], 0, w[1]))
        ende = -u if w @ (A - D) > 0 else u                                                     # die hintere Dachfläche läuft in der Gegenrichtung
        for a, b, r in ((P, X, ende), (Q, Y, -ende)):
            flaeche(n, holz, [v(a[0], yt - 0.1, a[1]), v(b[0], y1 - 0.1, b[1]), v(b[0], y1 + dick, b[1]), v(a[0], yt + dick, a[1])], st(0.4, 0.0), v(r[0], 0, r[1]))


def konsolen(h, s, zug, y, tief, stoff, abst=1.1, hoch=0.55, b=0.16):
    """Hölzerne Knaggen unter einem weiten Dachüberstand längs eines Linienzugs (von außen links nach rechts), nur in der Nahstufe"""
    if s:
        return
    for p, q in zip(zug, zug[1:]):
        R, L = rahmen_auf(h, (p, q)), math.dist(p, q)
        k = max(int(L / abst), 1)
        for i in range(k):
            x = L * (i + 0.5) / k
            kiste(h.netze[s], stoff, R, x - b / 2, x + b / 2, y - hoch * 0.45, y, -tief * 0.85, 0.0, st(0.45, 0.0))
            kiste(h.netze[s], stoff, R, x - b / 2, x + b / 2, y - hoch, y - hoch * 0.45, -tief * 0.4, 0.0, st(0.45, 0.0))


def segmentgiebel(h, s, f, x, b, y, hoch, tief, stoff):
    """Flacher Bogengiebel als Werkstein über einem Portal oder einer Fenstergruppe"""
    k = 10 if s == 0 else 5
    P = [(x - b / 2, y), (x + b / 2, y)] + [(x + b / 2 * math.cos(math.pi * i / k), y + hoch * math.sin(math.pi * i / k)) for i in range(1, k)]
    prisma(h.netze[s], stoff, rahmen_auf(h, h.f(f)), P, -tief, 0.0, st(0.5, 0.0))


def blendbogen(h, s, f, x0, x1, unten, kaempfer, stich, umriss, stoff, vor_=0.07):
    """Wandfläche um ein vertieftes Bogenfeld von x0 bis x1: liegt um vor_ vor der Wand und reicht bis zur Linie umriss [(x, y)] von links nach rechts"""
    if s == 2:
        return
    n, R, k = h.netze[s], rahmen_auf(h, h.f(f)), (18, 9)[s]
    m, r = (x0 + x1) / 2, (x1 - x0) / 2
    B = [(x0, unten)] + [(m - r * math.cos(math.pi * i / k), kaempfer + stich * math.sin(math.pi * i / k)) for i in range(k + 1)] + [(x1, unten)]
    oben = lambda x: float(np.interp(x, *zip(*umriss)))                                        # noqa: E731
    xs = sorted({round(x, 3) for x, _ in B} | {round(x, 3) for x, _ in umriss})
    innen_ = lambda x: float(np.interp(x, *zip(*B[1:-1]))) if x0 <= x <= x1 else unten          # noqa: E731
    for a, b in zip(xs, xs[1:]):
        ua, ub = (unten, unten) if b <= x0 + 1e-3 or a >= x1 - 1e-3 else (innen_(a), innen_(b))
        flaeche(n, stoff, [R.p(a, ua, -vor_), R.p(b, ub, -vor_), R.p(b, oben(b), -vor_), R.p(a, oben(a), -vor_)], st(0.42, 0.0), R.a)
    for (xa, ya), (xb, yb) in zip(B, B[1:]):
        flaeche(n, stoff, [R.p(xa, ya, -vor_), R.p(xb, yb, -vor_), R.p(xb, yb, 0.0), R.p(xa, ya, 0.0)], st(0.42, 0.0, 0.8), R.u * (m - (xa + xb) / 2) - UP * 0.5)


def fenster(h, s, f, x, b, y0, y1, stein, rahmen_, form="rund", gw=0.16):
    """Einzelnes Fenster auf einer fertigen Wand: Gewände, Rahmen und Glas liegen knapp davor"""
    n, R = h.netze[s], rahmen_auf(h, h.f(f))
    kontur = lambda r, u: [(x - b / 2 - r, y0 - u), (x + b / 2 + r, y0 - u)] + ([(x + b / 2 + r, y1 + r), (x - b / 2 - r, y1 + r)] if form != "rund" else [(x + (b / 2 + r) * math.cos(math.pi * i / k), y1 - b / 2 + (b / 2 + r) * math.sin(math.pi * i / k)) for i in range(k + 1)])   # noqa: E731
    k = (10, 6, 4)[s]
    platte_ = lambda stoff, P, t, f_: n.vieleck(stoff, [R.p(a, c, -t) for a, c in P], f_, [(a - x, c - y0) for a, c in P] if stoff == "GlasHaus" else None, R.a)                                                                # noqa: E731
    if s < 2:
        prisma(n, stein, R, kontur(gw, 0.12), -0.09, 0.0, st(0.5, 0.0))
    else:
        platte_(stein, kontur(gw, 0.12), 0.04, st(0.5, 0.0))
    platte_(rahmen_, kontur(0.0, 0.0), 0.10 if s < 2 else 0.05, st(0.4, 0.0))
    platte_("GlasHaus", kontur(-0.07, -0.07), 0.105 if s < 2 else 0.06, (1, 0.0, 0.3, 0.1))
    if s == 0:
        kiste(n, rahmen_, R, x - 0.03, x + 0.03, y0, y1 - 0.02, -0.13, -0.10, st(0.4, 0.0))
        kiste(n, rahmen_, R, x - b / 2, x + b / 2, y1 - b / 2 - 0.03, y1 - b / 2 + 0.03, -0.13, -0.10, st(0.4, 0.0))


def ovalfenster(h, s, f, x, y, r, stein, rahmen_, ring=0.24):
    """Rundfenster mit breitem Steinring auf einer fertigen Wand. rahmen_ None: nur eine runde Kartusche"""
    n, R, k = h.netze[s], rahmen_auf(h, h.f(f)), (16, 10, 6)[s]
    kreis = lambda q: [(x + q * math.cos(2 * math.pi * i / k), y + q * math.sin(2 * math.pi * i / k)) for i in range(k)]                               # noqa: E731
    if s < 2:
        prisma(n, stein, R, kreis(r + (ring if rahmen_ else 0.0)), -0.12, 0.0, st(0.5, 0.0))
    if rahmen_:
        n.vieleck(rahmen_, [R.p(a, c, -0.13) for a, c in kreis(r)], st(0.4, 0.0), None, R.a)
        n.vieleck("GlasHaus", [R.p(a, c, -0.14) for a, c in kreis(r - 0.06)], (1, 0.0, 0.3, 0.1), [(a - x, c - y) for a, c in kreis(r - 0.06)], R.a)


def blendnische(h, s, f, felder, stein):
    """Flache Blendbögen auf der Wand: [(Mitte, Breite, unten, oben)], Steinrahmen mit heller Fläche"""
    if s == 2:
        return
    n, R, k = h.netze[s], rahmen_auf(h, h.f(f)), (12, 6)[s]
    for x, b, u, o in felder:
        B = lambda r: [(x - b / 2 - r, u)] + [(x - (b / 2 + r) * math.cos(math.pi * i / k), o - b / 2 + (b / 2 + r) * math.sin(math.pi * i / k)) for i in range(k + 1)] + [(x + b / 2 + r, u)]              # noqa: E731
        for (a, c), (a2, c2), (i_, j), (i2, j2) in zip(B(0.16), B(0.16)[1:], B(0.0), B(0.0)[1:]):
            flaeche(n, stein, [R.p(a, c, -0.06), R.p(a2, c2, -0.06), R.p(i2, j2, -0.06), R.p(i_, j, -0.06)], st(0.5, 0.0), R.a)
            flaeche(n, stein, [R.p(i_, j, -0.06), R.p(i2, j2, -0.06), R.p(i2, j2, 0.0), R.p(i_, j, 0.0)], st(0.45, 0.0, 0.8), R.p(x, (u + o) / 2, 0) - R.p((i_ + i2) / 2, (j + j2) / 2, 0))


def dachplatten(h, s, flaechen, stoff=None, unter="Holzbraun", dick=0.16, unten=True):
    """Eigene Dachflächen mit Dicke und Untersicht: je Fläche Eckpunkte (x, z, Höhe)"""
    n, stoff = h.netze[s], stoff or h.a.get("dach", "Schiefer")
    rund = lambda a, b: tuple(sorted(tuple(round(float(x) * 20) for x in w) for w in (a, b)))          # noqa: E731
    innen = [rund(a, b) for w in flaechen for a, b in zip(w, [*w[1:], w[0]])]
    for w in flaechen:
        P = [v(*h.lokal(q[:2])[:1], q[2], h.lokal(q[:2])[1]) for q in w]
        flaeche(n, stoff, P, st(0.42, 1.0), UP)
        if s == 2 or not unten:
            continue
        flaeche(n, unter, [q - UP * dick for q in P], st(0.4, 0.0, 0.7), -UP)
        m = sum(P) / len(P)
        for a, b, kante in zip(P, P[1:] + P[:1], [rund(a, b) for a, b in zip(w, [*w[1:], w[0]])]):
            if innen.count(kante) == 1:                                                         # freie Kanten: Traufe und Ortgang, am First und in der Kehle schließt die nächste Fläche an
                flaeche(n, unter, [a - UP * dick, b - UP * dick, b, a], st(0.4, 0.0), (a + b) / 2 - m)


def dockenaltan(h, s, zug, y, stoff, vor_=0.12, boden="Sockelstein"):
    """Terrasse mit Steindocken. In der mittleren Stufe stehen flache Docken in weiterem Abstand, in der Fernstufe eine glatte Fläche"""
    h.altan(s, zug, y, "steindocken" if s == 0 else None, stoff, vor_, boden)
    if s == 0:
        return
    n, st_, P = h.netze[s], altstein(stoff), [h.lokal(p) for p in zug]
    for a, b in zip(P, P[1:]):
        R, L = Rahmen(a, np.asarray(b) - np.asarray(a)), math.dist(a, b)
        u, o = y + 0.03, y + 0.98
        if s == 2:
            n.vieleck(st_, [R.p(x, w, 0.1) for x, w in ((0, u), (L, u), (L, o), (0, o))], st(0.45, 0.0, 0.8), None, R.a)
            continue
        kiste(n, st_, R, 0, L, o - 0.14, o, 0.0, 0.24)
        k = max(1, int(L / 0.46))
        for i in range(k + 1):
            x, w = L * i / k, 0.13 if i % 6 == 0 or i == k else 0.10
            for q in ((0.05, -1), (0.19, 1)):
                n.vieleck(st_, [R.p(x + c * w, z, q[0]) for c, z in ((-1, u), (1, u), (1, o - 0.14), (-1, o - 0.14))][::-q[1]], st(0.45, 0.0), None, R.a * -q[1])


def eckkasten(h, s, p, q, y0, y1, stoff, loecher, rahmen_):
    """Wandstück von p nach q zwischen zwei Höhen, etwa eine Seite eines aufgesetzten Eckturms. loecher: (x, Breite, Sohle, Oberkante) mit Rundbogen und dunkler Tiefe"""
    n, T, L = h.netze[s], rahmen_auf(h, (np.asarray(p), np.asarray(q))), math.dist(p, q)
    lo = [oeffnung(x, b, u, o, *(w or ["rund"])) for x, b, u, o, *w in loecher]
    wand(n, stoff, T, [(0, y0), (L, y0)], [(0, y1), (L, y1)], lo, st(0.4, 0.0))
    for i, o in enumerate(lo):
        if s < 2:
            leibung(n, stoff, T, o, 0.35, st(0.4, 0.0, 0.7))
        scheibe(n, T, o, s, rahmen_, (i, y0), "hoch", tief=0.33 if s < 2 else -0.004)


def kellerfenster(h, s, f, xs, y, stein):
    """Kellerfenster mit Steinrahmen im Sockel, in der mittleren Stufe als flache Felder, in der Ferne keine"""
    R = rahmen_auf(h, h.f(f))
    for x in xs if s < 2 else ():
        for b, u, o, w, stoff in ((0.42, y, y + 1.2, 0.05, stein), (0.28, y + 0.1, y + 1.05, 0.07, "Glatt#23262a")):
            if s == 0:
                kiste(h.netze[s], stoff, R, x - b, x + b, u, o, -w, 0.0, st(0.45, 0.0))
            else:
                h.netze[s].vieleck(stoff, [R.p(*k, -w) for k in ((x - b, u), (x + b, u), (x + b, o), (x - b, o))], st(0.45, 0.0), None, R.a)


def wand_bis_dach(h, s, f, y0, platten, stoff, dick=0.16):
    """Wandstück über der Front f von y0 bis unter schräge dachplatten: schließt den Keil, wo die Wand waagerecht endet und das Dach darüber ansteigt"""
    p, u = np.asarray(h.bei(f, 0.0), float), np.asarray(h._u(f))
    L, kontur = h.lang(f), []
    for x in np.linspace(0.0, L, max(2, int(L / 0.1) + 1)):
        y = y0
        for w in platten:
            if Polygon([q[:2] for q in w]).buffer(0.02).contains(Point(p + u * x)):
                A = np.array(w, float)
                a, b, c = np.linalg.lstsq(np.c_[A[:, :2] - A[0, :2], np.ones(len(A))], A[:, 2], rcond=None)[0]
                y = max(y, a * (p + u * x - A[0, :2])[0] + b * (p + u * x - A[0, :2])[1] + c - dick + 0.03)
        kontur.append((x, y))
    R = rahmen_auf(h, h.f(f))
    for w in getattr(g := Polygon([(0.0, y0 - 0.001), *kontur, (L, y0 - 0.001)]).buffer(0), "geoms", [g]):
        w = w.simplify(0.012)
        if w.area > 0.03:
            ecken = list(w.exterior.coords)[:-1]
            h.netze[s].vieleck(stoff, [R.p(x, y, 0.0) for x, y in (ecken if w.exterior.is_ccw else ecken[::-1])], st(0.45, 1.0), None, R.a)


def wandfeld(h, s, f, ecken, stoff):
    """Schlichtes Wandstück über der Front f, etwa ein Geschoss, das nur über einem Teil ihrer Länge steht. ecken: (x, Höhe)"""
    R = rahmen_auf(h, h.f(f))
    flaeche(h.netze[s], stoff, [R.p(x, y, 0.0) for x, y in ecken], st(0.45, 1.0), R.a)


def innenwand(h, s, f, x0, x1, y0, y1, loecher, stoff, t=0.25):
    """Innenseite und Leibung der Front f in einer offenen Loggia, mit denselben Öffnungen (x, Breite, Sohle, Oberkante, Form): Durch einen Bogen schräg gegen die andere Wand gesehen fehlte sie sonst"""
    if s == 2:
        return
    (p, q), L = h.f(f), h.lang(f)
    for w in loecher:
        leibung(h.netze[s], stoff, rahmen_auf(h, (p, q)), oeffnung(*w), t, st(0.4, 0.0, 0.8), 0.0)
    R = R0(Rahmen(h.lokal(q), np.asarray(p) - np.asarray(q)), -t)
    wand(h.netze[s], stoff, R, [(L - x1, y0), (L - x0, y0)], [(L - x1, y1), (L - x0, y1)], [oeffnung(L - x, *w) for x, *w in loecher], st(0.35, 0.0, 0.75))


def loggiaecke(h, s, f, g, tiefe, y0, y1, boden="Sockelstein", decke="Putzcreme"):
    """Boden und Decke zwischen zwei Loggien, die an der Ecke der Fronten f und g (g folgt auf f) ineinander übergehen. Rückgabe von eckmass: so weit bleiben beide von der Ecke weg"""
    a, L = eckmass(h, f, g, tiefe), h.lang(f)
    P = [h.bei(f, L - a), h.bei(f, L), h.bei(g, a), h.bei(f, L - a, tiefe)]
    for y, stoff, r in ((y0, boden, UP), (y1, decke, -UP)):
        flaeche(h.netze[s], stoff, [v(*(w := h.lokal(p))[:1], y, w[1]) for p in P], st(0.45, 0.0, 0.7), r)


def eckmass(h, f, g, tiefe):
    """Abstand von der Ecke, in dem sich die Rückwände zweier gleich tiefer Loggien treffen"""
    return tiefe * math.tan(math.acos(float(np.clip(np.asarray(h._u(f)) @ np.asarray(h._u(g)), -1, 1))) / 2)


def dachflaeche(h, s, ring, y, stoff):
    """Ebene Dachfläche über einem Vieleck"""
    h.netze[s].vieleck(stoff, [v(*(w := h.lokal(p))[:1], y, w[1]) for p in ring], st(0.45, 0.0), None, UP)


def kisten(h, s, f, felder):
    """Quader ohne Boden auf einem Dach: je Feld (längs von, bis, Tiefe von, bis, unten, oben, Stoff) im Rahmen der Front f"""
    R = rahmen_auf(h, h.f(f))
    for x0, x1, t0, t1, y0, y1, stoff in felder:
        E_ = [(x0, t0), (x1, t0), (x1, t1), (x0, t1)]
        flaeche(h.netze[s], stoff, [R.p(x, y1, t) for x, t in E_], st(0.45, 0.0), UP)
        for a, b in zip(E_, E_[1:] + E_[:1]):
            if s == 0 or math.dist(a, b) * (y1 - y0) > 0.7:                                    # Stirnseiten von Mauern und Attiken nur in der Nähe
                flaeche(h.netze[s], stoff, [R.p(a[0], y0, a[1]), R.p(b[0], y0, b[1]), R.p(b[0], y1, b[1]), R.p(a[0], y1, a[1])], st(0.45, 0.0), R.p(a[0] + b[0] - x0 - x1, 0, a[1] + b[1] - t0 - t1) - R.p(0, 0, 0))


def mauer(h, s, f, x0, x1, dick, hoch, stoff, deck, sockel=0.9):
    """Hohe Mauer in der Flucht der Front f, etwa vor der Lücke zum Nachbarn"""
    n, R = h.netze[s], rahmen_auf(h, h.f(f))
    kiste(n, stoff, R, x0, x1, -0.6, hoch - 0.2, 0.0, dick, st(0.35, 0.0))
    kiste(n, deck, R, x0, x1, hoch - 0.2, hoch, -0.10, dick, st(0.5, 0.0))
    kiste(n, "Sockelstein", R, x0, x1, -0.6, sockel, -0.03, 0.0, st(0.5, 0.0))


def vorsprung(h, f, x0, x1, t, A):
    """Flacher Risalit vor der Front f: baut die beiden Wangen und gibt seine Front zurück"""
    P = [h.bei(f, x0), h.bei(f, x0, -t), h.bei(f, x1, -t), h.bei(f, x1)]
    h.front(P[0], P[1], {**A, "achsen": []})
    h.front(P[2], P[3], {**A, "achsen": []})
    return P[1], P[2]


def lamellen(h, s, f, x0, x1, y0, y1, stoff, frei=(), teilung=0.2, vor_=0.06, ton_fern=None):
    """Waagerechte Lamellen gleichmäßig über ein Wandfeld. frei: Fenster (x0, x1, y0, y1). Mittel doppelte Teilung, fern eine glatte Fläche im Mittelton"""
    n, (p, q) = h.netze[s], h.f(f)
    R = Rahmen(h.lokal(p), q - p)
    if s == 2:
        stoff = ton_fern or stoff
        ys = sorted({y0, y1, *(y for w in frei for y in w[2:] if y0 < y < y1)})
        for u, o in zip(ys, ys[1:]):
            for a, b in frei_([(x0, x1)], [w[:2] for w in frei if w[2] < (u + o) / 2 < w[3]]):
                n.vieleck(stoff, [R.p(a, u, -vor_), R.p(b, u, -vor_), R.p(b, o, -vor_), R.p(a, o, -vor_)], st(0.42, 0.0), None, R.a)
        return
    z = round((y1 - y0) / (teilung * (1 + s)))
    d = (y1 - y0) / z
    for i in range(z):
        u, o = y0 + (i + 0.2) * d, y0 + (i + 0.85) * d
        for a, b in frei_([(x0, x1)], [w[:2] for w in frei if w[2] < o and w[3] > u]):
            kiste(n, stoff, R, a, b, u, o, -vor_, 0.0)


def stufe(h, s, stufen, name, *a, **k):
    """Bauteil nur in den genannten Stufen (0 nah, 1 mittel, 2 fern) bauen, etwa eine einfache Fläche für die Fernsicht"""
    if s in stufen:
        getattr(h, name)(s, *a, **k)


for f_ in (stufe, lamellen, vase, saeulen, stumpf, steilfeld, klappladen, portikus, bug, fledermaus, mansarde, holzerker, sattel, konsolen, segmentgiebel, blendbogen, mauer, fenster, ovalfenster, blendnische, dachflaeche, dachplatten, dockenaltan, eckkasten, kellerfenster, kisten, wand_bis_dach, wandfeld, innenwand, loggiaecke):
    setattr(Villa, f_.__name__, f_)


def _nur_erdgeschoss(tueren):
    """Balkontüren der oberen Geschosse zählen nicht als Hauseingang"""
    def neu(h, wege):
        alt = h.fronten
        h.fronten = [(p, q, {**a, "achsen": [{**{k: w for k, w in x.items() if k != "je"}, "je": {0: x["je"][0]} if 0 in x.get("je", {}) else {}} for x in a["achsen"]]}) for p, q, a in alt]
        try:
            return tueren(h, wege)
        finally:
            h.fronten = alt
    return neu


Villa.tueren = _nur_erdgeschoss(Villa.tueren)


def _fernfront(front):
    """Fernstufe langer Fronten: Achsen mit fernlos=True entfallen (etwa ein Fensterband, das dort schon die dunkle Wandreihe zeigt), mit fernje=n an der Front werden je n gleiche Achsen zu einer von gleicher Gesamtbreite"""
    def neu(h, s, p, q, a, nr):
        if s == 2:
            ax, n = [x for x in a["achsen"] if not x.get("fernlos")], a.get("fernje", 1)
            gleich, aus = {}, []
            for x in ax:
                gleich.setdefault(repr(sorted((k, repr(w)) for k, w in x.items() if k != "x")), []).append(x)
            for g in gleich.values():
                for i in range(0, len(g), n):
                    T, m = g[i:i + n], lambda w: {**w, "b": w["b"] * len(T)} if "b" in w else w       # noqa: B023, E731
                    aus.append({**m({"b": a["b"], **T[0]}), "x": sum(x["x"] for x in T) / len(T), "je": {k: m(w) for k, w in T[0].get("je", {}).items()}})
            a = {**a, "achsen": sorted(aus, key=lambda x: x["x"])} if n > 1 else {**a, "achsen": ax}
        front(h, s, p, q, a, nr)
    return neu


Villa._front = _fernfront(Villa._front)


# ---------------------------------------------------------------------- Häuser, Reihenfolge nach Hausnummern
@V.haus("Loschwitzer4", "JXv7", "414_5656")
def lo4(h):
    """Loschwitzer Straße 4 (1901). Fotos Loschwitzer Straße 4 10-2012.jpg und Dresden, Loschwitzer Straße 4, 17.6.2.40-090611.jpg von Norden. ANNAHME: Ost- und Südseite, linkes Stück der Nordfront (vom Baum verdeckt). Stuck als schlichte Felder"""
    P, S, D = "Putz#cdba8d", "Stein#c0af88", "Dach#8b4b3b"
    A = stil(P, [(2.0, 0.9, 2.2), (6.4, 0.9, 1.9)], sockel=1.8, stein=S, rahmen="Fensterweiss", b=1.2, sockelstoff=P)
    h.traufen({2: 10.9, (3, 4): 11.2, (5, 8): 10.1})
    M = ((4154.2, -288.8), (4139.5, -290.5))
    h.rundum(A, {0: [e(4.4, je={0: dict(b=1.35, form="korb", fh=2.5)})], 1: [], 2: [e(2.7, je={0: dict(art="-"), 1: dict(b=2.3, br=-0.6, fh=3.6, form="rund", teilung="drei")})], (3, 4): "weg", 24: [e(1.8, b=1.0)],
                 5: "weg", 6: [], 7: [], 8: [e(1.6), e(3.9), e(6.0)]})
    h.front((4138.2, -287.6), h.f(5)[1], {**A, "oben": 10.15, "achsen": []})
    h.front(h.bei(M, 3.54), h.bei(M, 4.6), {**A, "oben": 11.5, "achsen": []})
    h.front(h.bei(M, 4.6), h.f(2)[0], {**A, "oben": 10.9, "achsen": [e(1.0, je={0: dict(art="-"), 1: dict(b=1.5, teilung="drei")}), e(3.5, je={0: dict(art="-")})]})
    h.dazu("bruestung", [h.bei(25, 0.0), h.f(0)[0], h.f(0)[1], h.bei(1, 2.9)], 6.4, "gitter")
    h.dazu("dachflaeche", [h.bei(25, 0.0), h.f(0)[0], h.f(0)[1], h.bei(1, 2.9)], 6.3, "Sockelstein")
    G = [(4.6, 0.0), (4.6, 0.5), (6.6, 1.5), (8.7, 3.0), (9.15, 3.4), (9.0, 4.4), (9.3, 5.0), (9.9, 5.2), (10.5, 5.0), (10.8, 4.4), (10.65, 3.4), (11.1, 3.0), (13.2, 1.5), (15.1, 0.5), (15.1, 0.0)]
    h.dazu("giebelwand", M, G, P, [(9.9, 1.0, 1.0, 2.0, "auge")], y=10.9, first=(9.9, 3.2), tiefe=7.0, stein=S, kante=0.2)
    h.dazu("steinfeld", M, [(9.3, 10.5, 14.5, 15.7), (6.6, 8.6, 11.5, 11.75), (11.2, 13.2, 11.5, 11.75), (7.4, 8.9, 12.0, 12.6), (10.9, 12.4, 12.0, 12.6), (9.7, 10.1, 13.1, 14.0), (9.0, 9.25, 8.6, 10.7), (11.1, 11.35, 9.8, 10.7), (13.3, 13.55, 9.8, 10.7)], S, 0.07)
    h.dazu("gesims", 10.7, 0.3, 0.16, [h.bei(M, 4.6), M[1]], S)
    h.dazu("turm", (4139.6, -288.0), 2.42, 11.3, seiten=16, nach=5, reihen=[(2.9, 2.0, 0.6), (7.6, 1.5, 0.6, "auge")], wo=(325,), helm=[(0.98, 0.0), (0.80, 0.10), (0.84, 0.40), (0.76, 0.80), (0.50, 1.14), (0.18, 1.36), (0.02, 1.52)], helmstoff=D, spitze=3.0)
    h.dazu("arkade", 5, -1.0, 1.7, 1.6, 5.2, 1.9, 1, stoff=P, saeulen=S, oben=None, unterbau=P, fern=False)
    h.dazu("kamin", (4147.5, -281.5), 13.6, 17.0, f=2)
    h.dazu("giebelwand", 9, [(0.0, 0.0), (0.0, 0.95), (1.0, 3.1), (2.0, 1.3), (2.9, 1.9), (4.81, 2.8), (4.81, 0.0)], P, (), y=10.05, stein=P, kante=0.03, ersetzt=False)  # Lücke des LoD2 über der Südwand
    return dict(dach=D, giebelstoff=P, kranz_ohne=(0, 1, 2, 3, 25, *range(9, 19)), dachloch=[(M, 4.6, 15.6, 0.25)], kranz_dazu=[(11.47, [M[0], h.bei(M, 4.5)])])


@V.haus("Loschwitzer17", "Ekjz", "414_5656")
def lo17(h):
    """Loschwitzer Straße 17. Fotos Loschwitzer Straße 17 09-2012.jpg und Dresden, Loschwitzer Straße 17, 17.6.2.40-090708.jpg von Süden. ANNAHME: Nord-, Ost- und Westseite, rechtes Stück der Südfront (vom Baum verdeckt)"""
    P, S, D = "Putz#cba353", "Stein#a8935f", "Dach#8a4736"
    A = stil(P, [(1.9, 0.9, 2.0), (5.6, 0.9, 1.9), (9.4, 0.9, 1.5)], sockel=1.5, stein=S, rahmen="Fensterweiss", b=1.1, sockelstoff=P, baender=[(1.5, 0.14, 0.05)])
    h.traufen({(6, 9): 9.7, 0: 12.45, (10, 12): 13.1, 13: 12.45})
    ba = lambda y: dict(art="tuer", ab=y, bis=y + 2.6, b=1.0)
    h.rundum(A, {9: [e(2.3), e(6.7)], 10: [], 12: [], 13: [e(1.5)],
                 11: [e(1.5, b=0.95, je={2: dict(art="-")}), e(3.2, je={0: ba(1.9), 1: ba(5.6), 2: dict(b=1.9, teilung="drei")}), e(4.9, b=0.95, je={2: dict(art="-")})]})
    h.dazu("steinfeld", 9, [(x - 0.45, x + 0.45, 0.35, 1.05) for x in (2.3, 4.5, 6.7)], "Glatt#23262a", 0.012, fern=False)
    h.dazu("platte", 11, 3.2, 1.9, 1.85, "gitter", 0.9)
    h.dazu("platte", 11, 3.2, 1.9, 5.55, "gitter", 0.9)
    h.dazu("eckquader", (11, 12), S)
    h.dazu("gesims", 9.0, 0.22, 0.10, h.zug(10, 12), S)
    m = 3.215
    h.dazu("giebelwand", 11, schweif(m, [(m, 0.0), (m, 0.9), (m - 0.35, 1.5, 0.2), (2.35, 1.9, -0.12), (2.35, 3.3), (1.7, 3.5), (1.55, 4.2, 0.2), (0.95, 4.7, -0.12), (0.85, 5.3), (0.0, 6.0, 0.16)]), P, [(m - 0.45, 0.8, 1.3, 2.7), (m + 0.45, 0.8, 1.3, 2.7)], y=13.1, first=(m, 5.0), tiefe=5.0, stein=S, kante=0.18,
           kappe=((m - 2.5, 2.2, "kugel"), (m + 2.5, 2.2, "kugel"), (m - 1.75, 3.6, "zapfen"), (m + 1.75, 3.6, "zapfen")))
    h.dazu("gesims", 13.1, 0.26, 0.16, h.zug(10, 12), S)
    h.dazu("steinfeld", 11, [(0.9, 5.5, 16.3, 16.5), (m - 0.45, m + 0.45, 17.2, 18.4)], S, 0.10)
    h.dazu("turm", h.bei(11, m, 0.35), 0.46, 20.0, seiten=8, nach=193, y0=18.6, kragen=0.3, reihen=[(18.9, 0.8, 0.28, "rund")], helm=[(1.5, 0.0), (1.2, 0.3), (0.55, 1.6), (0.02, 3.6)], helmstoff="Schiefer", stoff=S, spitze=0.9, fern=False)
    h.dazu("zwerchhaus", 9, 3.3, 5.9, 10.4, 12.3, [(4.6, 1.8, 10.8, 12.1)], "walm", 2.2, 3.4, t=0.6, stoff="Holzbraun", stein="Holzbraun", ueber=0.4)
    h.dazu("bruestung", [h.bei(9, 3.3, 0.6), h.bei(9, 3.3, 0.1), h.bei(9, 5.9, 0.1), h.bei(9, 5.9, 0.6)], 10.2, "docken", "Holzbraun", 0.75, 0.0)
    for x in (1.7, 7.4):
        h.dazu("zwerchhaus", 9, x - 0.5, x + 0.5, 10.5, 11.6, [(x, 0.6, 10.8, 11.45)], "walm", 1.3, 2.0, t=0.45, stoff="Holzbraun", stein="Holzbraun", ueber=0.2, fern=False)
    for p, q in ((h.f(5)[1], h.f(3)[0]), (h.f(3)[0], h.f(5)[1])):                                  # Rückwand des Eckvorbaus über dem Hauptdach
        h.dazu("eckkasten", p, q, 9.4, 11.95, P, [], "Fensterweiss")
    for r, y0, y1, w, o in ((feld(h, 11, -6.8, 2.5, 1.75, 14.55), 9.75, 14.5, 3.5, "Blech"), (feld(h, 11, -9.1, -4.0, 1.75, 7.7), 9.75, 12.8, 2.25, D),
                            (punkte(h, 11, (-0.3, 1.0), (8.05, 1.0), (8.0, 15.3), (-0.3, 15.2)), 12.5, 17.4, 3.3, "Blech"), (punkte(h, 11, (-6.8, 13.4), (-1.8, 13.4), (-1.8, 14.5), (-3.3, 16.5), (-5.5, 16.4), (-6.8, 14.9)), 11.95, 13.6, 1.3, D)):
        h.dazu("stumpf", r, y0, y1, w, D, o, 0.35, False, S)
    h.dazu("eckkasten", *punkte(h, 11, (-0.3, 15.2), (-0.3, 1.0)), 9.4, 12.5, P, [], "Fensterweiss")
    vorbaudach(h, 13, 15, 12.45, D, S, tief=2.0, hoch=1.7)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(6)), ohnegiebel=tuple(range(6)), grate=False, saum=False, kranz_ohne=(10, 11, 12))


@V.haus("Loschwitzer18", "I7Pa", "414_5656")
def lo18(h):
    """Loschwitzer Straße 18 (um 1890). Foto Loschwitzerstraße18.jpg von Nordwesten. ANNAHME: Süd- und Ostseite"""
    P, S = "Putz#c4c2a0", "Stein#cbc4a8"
    A = stil(P, [(1.0, 0.8, 2.3), (5.0, 0.8, 2.2)], sockel=0.9, stein=S, rahmen="Glatt#5a2f28", b=1.1, sockelstoff=S, baender=[(4.7, 0.26, 0.10)])
    h.traufen({(2, 11): 12.1}, sonst=9.5)
    M = ((4380.6, -277.2), (4374.7, -273.5))
    m = h.lang(M) / 2
    gi = {1: dict(dach="dreieck")}
    h.rundum(A, {0: [e(1.8), e(4.7, je=gi), e(7.5)], 1: [], 2: [], 3: [], (4, 9): "weg", 10: [], 11: [], 12: [], 13: [e(1.6), e(4.3, je=gi), e(7.0)]})
    tief = {**A, "oben": 12.1, "reihen": A["reihen"] + [dict(y=9.0, stoff=P, br=0.75, fh=1.75)]}
    h.front(*M, {**tief, "achsen": [e(1.15, je={0: dict(form="rund", fh=2.6)}), e(m, je={0: dict(art="tuer", ab=1.0, bis=4.1, b=1.4, form="rund"), 1: dict(art="tuer", ab=5.0, bis=8.0, b=1.2), 2: dict(b=0.8, doppel=True)}), e(2 * m - 1.15, je={0: dict(form="rund", fh=2.6)})]})
    h.dazu("arkade", M, m - 1.25, m + 1.25, 0.95, 4.95, 1.0, 1, stoff=S, saeulen="Stein#c2a394", oben=None, unterbau=S, r=0.15, pfeiler=0.4)
    h.dazu("bruestung", [h.bei(M, m - 1.0, -0.0), h.bei(M, m - 1.0, -0.9), h.bei(M, m + 1.0, -0.9), h.bei(M, m + 1.0, 0.0)], 4.98, "gitter")
    h.dazu("steinfeld", M, [(a, a + 0.34, 5.0, 8.7) for a in (0.0, 1.95, m - 1.05, m + 0.71, 2 * m - 2.29, 2 * m - 0.34)] + [(m - 1.15, m + 1.15, 8.3, 8.7)], S, 0.10)
    h.dazu("gesims", 8.8, 0.32, 0.24, h.zug(2, 11), S)
    h.dazu("steinfeld", 0, [(3.4, 5.9, 4.95, 5.15)], S, 0.08)
    h.dazu("platte", 13, 4.3, 1.7, 4.95, "gitter", 0.6)
    h.dazu("eckquader", (0, 13), S)
    T = h.bei(M, m, 1.55)
    h.dazu("turm", T, 1.35, 15.5, seiten=4, nach=327, y0=12.2, kragen=0.05, reihen=[(14.45, 0.6, 0.6, "auge")], helm=[(1.12, 0.0), (0.92, 0.18), (0.72, 1.1), (0.02, 5.6)], stoff=S, helmstoff="Schiefer", spitze=1.6)
    for f, xs in ((0, (1.8, 4.7, 7.5)), (13, (1.6, 7.0))):
        for x in xs:
            h.dazu("dachgaube", f, x, 10.1, b=1.0, h=1.45, t=0.45, tief=2.0, rahmen="Glatt#5a2f28", fern=x != 4.7)
    h.dazu("zwerchhaus", 13, 3.2, 5.4, 9.9, 11.7, [(3.75, 0.6, 10.3, 11.5), (4.3, 0.36, 10.3, 11.5), (4.85, 0.6, 10.3, 11.5)], "segment", 0.45, 2.2, t=0.4, stoff=S, ueber=0.1)
    h.dazu("kamin", (4383.0, -270.5), 13.5, 17.2, f=0)
    return dict(dach="Schiefer", giebelstoff=P, kranz_dazu=[(12.1, [h.bei(3, 0.3), M[0], M[1], h.bei(10, 1.8)])])


@V.haus("Loschwitzer19", "Erva", "414_5656")
def lo19(h):
    """Loschwitzer Straße 19, Villa Freisleben. Foto Villa Freisleben Loschwitzer Straße 19 Dresden.JPG von Süden. ANNAHME: Nord-, Ost- und Westseite, Erdgeschoss links (hinter Büschen). Der Schriftzug über der Loggia fehlt"""
    P, S, D, G = "Putz#d3cab5", "Stein#bfb294", "Dach#a0533c", "Glatt#5f6b60"
    A = stil(P, [(0.0, 0.75, 1.2), (2.6, 1.0, 2.2), (6.4, 1.0, 1.9)], sockel=0.5, stein=P, rahmen="Fensterweiss", b=1.25, sockelstoff=P)
    h.traufen({(11, 15): 9.9, (1, 3): 9.9, (4, 5): 6.2, 6: 9.9}, sonst=10.2)
    F = ((4443.1, -317.0), (4460.5, -312.9))
    drei = {1: dict(b=1.25, drilling=True, b2=1.05)}
    h.rundum(A, {10: [e(1.7, je={0: dict(art="-")}), e(4.1, je={0: dict(art="-")})], (11, 15): "weg", 6: "weg",
                 16: [e(1.35, je={0: dict(art="-"), 1: dict(art="-")}), e(2.8, je={0: dict(b=1.0), 1: drei[1], 2: dict(art="-")}), e(4.3, je={0: dict(art="-"), 1: dict(art="-")})]})
    E6 = h.bei(6, 1.84)                                                                            # niedriger Anbau bis hier, dahinter der flache Westtrakt
    h.front(h.f(6)[0], E6, {**A, "oben": 6.2, "achsen": []})
    h.front(E6, h.f(6)[1], {**A, "oben": 9.9, "achsen": [e(1.25)]})
    h.dazu("dachflaeche", [h.f(1)[0], h.f(1)[1], h.f(2)[1], E6, h.f(6)[1]], 9.95, "Blech")
    h.dazu("dachplatten", [[raum(h, 0, h.lang(0), *w) for w in ((-0.45, 10.25), (0.02, 12.45), (0.3, 10.25))], [raum(h, 9, 0.0, *w) for w in ((-0.45, 10.25), (0.02, 12.45), (0.3, 10.25))]], D, D)
    a, b = 5.96, 12.22
    m = (a + b) / 2
    h.front(h.bei(F, a), h.bei(F, b), {**A, "oben": 10.2, "achsen": [e((b - a) / 2, je={0: dict(art="-"), 1: dict(art="-"), 2: dict(art="laden", ab=6.3, bis=9.0, b=3.6, teilung="drei")})]})
    h.dazu("klappladen", F, [(1.7, 1.25, 7.4, 9.3), (4.1, 1.25, 7.4, 9.3)], G)
    h.dazu("klappladen", 16, [(1.35, 1.25, 7.4, 9.3), (4.3, 1.25, 7.4, 9.3)], G)
    h.dazu("bug", F, a, b, 3.0, -0.6, 7.2, {3: (1.1, 2.7, 5.4, "rund"), 4: (1.1, 2.7, 5.4, "rund"), 5: (1.1, 2.7, 5.4, "rund")}, P, 9, "Sockelstein")
    h.dazu("bug", F, a, b, 3.0, 9.3, 10.1, (), P, 9, None, (D, 12.9, 1.5))
    w = (b - a) / 2 - 0.25
    for i in (0.6, 2.2, 3.7, 5.3, 6.8, 8.4):
        x, t = m - w * math.cos(math.pi * i / 9), -2.78 * math.sin(math.pi * i / 9)
        h.dazu("saeulen", F, (x,), t, 7.2, 9.32, 0.19, S)
    # Terrasse und Freitreppe nach rechts
    h.dazu("bug", F, a - 0.6, b + 0.6, 5.2, -0.6, 2.6, (), P, 9, "Sockelstein")
    h.dazu("treppe", F, b + 0.3, 1.5, 2.6, 13, "rechts", 2.2, "Sockelstein")
    h.dazu("zwerchhaus", F, m - 0.75, m + 0.75, 10.9, 12.5, [(m, 0.8, 11.3, 12.7, "rund")], "segment", 0.6, 3.0, t=-0.2, stoff=S, stein=S, dach=D, ueber=0.12)
    h.dazu("knauf", h.bei(F, m, -0.15), 13.1, 0.9, S, fern=False)
    for x in (2.9, 15.0):
        h.dazu("fledermaus", F, x, 3.4, -0.40, 10.75, 1.3, 3.0, D, "Fensterweiss", 0.42)
    h.dazu("kamin", (4457.5, -321.0), 15.0, 19.0, f=0)
    return dict(dach=D, giebelstoff=P, ohnedach=(0,), kranz_ohne=(1, 2, 3, 6, 11, 12, 13, 14, 15, (h.bei(F, a), h.bei(F, b))), kranz_dazu=[(9.9, [h.f(1)[0], h.f(1)[1], h.f(2)[1], E6, h.f(6)[1]]), (10.2, [h.bei(F, a - 0.08), h.bei(F, b + 0.08)])], kranz=dict(stein=P, vor_=0.5))


@V.haus("Loschwitzer21", "Fvqt", "414_5656")
def lo21(h):
    """Loschwitzer Straße 21, Villa St. Petersburg. Fotos Villa St. Petersburg Loschwitzer Straße 21 Dresden.JPG und Dresden, Loschwitzer Straße 21, 17.6.2.40-090710.jpg von Süden. ANNAHME: Nord-, Ost- und Westseite. Der Schriftzug an der Attika und die Standfigur fehlen"""
    P, S, RA = "Putz#d0cdc4", "Stein#a89c84", "Glatt#58302a"
    A = stil(P, [(1.5, 0.8, 2.5), (6.6, 0.8, 2.4)], sockel=1.4, stein=S, rahmen=RA, b=1.15, sockelstoff=S, baender=[(6.0, 0.30, 0.12), (10.3, 0.2, 0.08)])
    h.traufen({(15, 21): 15.5, (6, 12): 12.7, (1, 3): 11.6}, sonst=12.9)
    C = ((4498.8, -297.6), (4507.2, -295.7))
    L = h.lang(C)
    seg = {1: dict(dach="segment")}
    h.rundum(A, {12: [e(2.5, je={0: dict(art="tuer", ab=1.5, bis=4.8, b=1.6, form="rund")})], 13: [], 14: "weg", 15: [], (16, 20): "weg", 21: [], 22: [e(1.6, je=seg), e(4.4, je=seg)]})
    h.front(h.f(14)[0], h.bei(14, h.lang(14) + 0.4), {**A, "oben": 12.95, "achsen": [e(1.6, je=seg), e(4.3, je=seg)]})
    h.front(*C, {**A, "oben": 15.5, "reihen": A["reihen"] + [dict(y=12.2, stoff=S, br=0.6, fh=1.55)], "achsen": [e(x, je={0: dict(art="tuer", ab=1.5, bis=4.9, b=1.3) if i == 1 else dict(b=1.2), 1: dict(art="tuer", ab=6.6, bis=9.8, b=1.2) if i == 1 else dict(b=1.2)}) for i, x in enumerate((1.75, L / 2, L - 1.75))]})
    h.dazu("arkade", C, 0.75, L - 0.75, 1.5, 6.6, 2.64, 3, False, S, S, oben="gitter", r=0.25, pfeiler=0.55, gesims=0.35)
    h.dazu("treppe", C, L / 2, 2.4, 1.5, 6, "vor", 2.7, S)
    h.dazu("steinfeld", C, [(x, x + 0.4, 6.7, 11.9) for x in (0.0, 2.75, L - 3.15, L - 0.4)] + [(x, x + 0.3, 12.3, 15.0) for x in (0.05, 2.75, L - 3.05, L - 0.35)] + [(0.5 + 0.92 * i, 1.0 + 0.92 * i, 11.0, 11.7) for i in range(int(L / 0.92))], S, 0.09, fern=False)
    h.dazu("gesims", 11.9, 0.40, 0.34, [h.bei(15, 0.0), C[0], C[1], h.bei(21, 1.1)], S)
    h.dazu("bruestung", [h.bei(C, 0.1, 1.2), h.bei(C, 0.1, 0.1), h.bei(C, L - 0.1, 0.1), h.bei(C, L - 0.1, 1.2)], 15.6, "mauer", S, 0.85, 0.5)
    h.dazu("eckquader", (14, 22), S, fern=False)
    h.dazu("bruestung", [h.bei(12, 0.0, -2.2), h.bei(12, 4.9, -2.2)], 1.4, "steindocken", S, fern=False)
    h.dazu("podest", 12, 0.0, 4.9, 2.4, 1.4, S)
    h.dazu("kamin", (4501.0, -311.0), 15.5, 18.4, f=22)
    return dict(dach="Schiefer", giebelstoff=P, ohnedach=(3,), kranz_ohne=(14, 16, 17, 18, 19, 20), kranz_dazu=[(15.5, [C[0], C[1]]), (12.9, list(h.f(14)))])


@V.haus("Loschwitzer31", "BZ6z", "414_5656")
def lo31(h):
    """Loschwitzer Straße 31 (1889). Fotos Loschwitzer Straße 31 Dresden 1.JPG und Dresden, Loschwitzer Straße 31, 17.6.2.40-090714.jpg von Süden, Dach mit grünem Blech nach dem Stand der Fotos. ANNAHME: Nord-, Ost- und Westseite"""
    P, S, D = "Putz#cfccc2", "Stein#b1a184", "Glatt#77a287"
    A = stil(P, [(1.4, 0.8, 2.5), (5.75, 0.9, 2.2)], sockel=1.3, stein=S, rahmen="Fensterweiss", b=1.2, sockelstoff=S, baender=[(5.2, 0.30, 0.10), (1.25, 0.16, 0.06)])
    h.traufen({}, sonst=10.7)
    F = ((4715.8, -249.7), (4732.8, -245.8))
    L = h.lang(F)
    x0, x1 = 5.85, 11.6
    h.rundum(A, {(4, 15): "weg", 3: [e(2.0), e(6.1), e(10.0)], 16: [e(2.2), e(6.1), e(10.2)]})
    voll = dict(form="korb", b=1.7, teilung="drei", fh=2.6)
    h.front(F[0], h.bei(F, x0), {**A, "oben": 10.7, "achsen": [e(2.85, je={0: dict(art="-"), 1: dict(b=1.3, br=0.0, fh=2.9, dach="gerade")})]})
    h.front(h.bei(F, x1), F[1], {**A, "oben": 10.7, "achsen": [e(L - 2.85 - x1, je={0: dict(art="-"), 1: dict(b=1.3, br=0.0, fh=2.9, dach="gerade")})]})
    for k in (6, 13):                                                     # Vorbauten im Erdgeschoss, oben Balkon
        q = h.lang(k)
        h.front(*h.f(k), {**A, "oben": 5.6, "reihen": A["reihen"][:1], "achsen": [e(q / 2, je={0: voll})]})
        h.dazu("altan", h.zug(k - 1, k + 1), 5.6, "steindocken", S)
    for k in (5, 7, 12, 14):
        h.front(*h.f(k), {**A, "oben": 5.6, "achsen": []})
    M = (h.bei(F, x0), h.bei(F, x1))
    q = h.lang(M)
    h.front(*M, {**A, "oben": 10.7, "achsen": [loch(q / 2, q - 0.5, 1.4, 4.9), loch(q / 2, q - 0.5, 5.75, 9.6, g=1)]})
    for y, o in ((1.4, 4.95), (5.75, 9.65)):
        h.dazu("loggia", M, 0.05, q - 0.05, y, o, 2.0, [(1.15, 1.05, 0.7, 2.9), (q / 2, 1.05, 0.05, 2.9), (q - 1.15, 1.05, 0.7, 2.9)], P)
        h.dazu("saeulen", M, (q / 2 - 0.95, q / 2 + 0.95), 0.2, y, o - 0.05, 0.19, S)
        h.dazu("bruestung", [h.bei(M, 0.25, 0.2), h.bei(M, q - 0.25, 0.2)], y, "steindocken", S, 0.9)
    h.dazu("bug", M, q / 2 - 1.3, q / 2 + 1.3, 1.25, -0.5, 1.45, (), S, 7, "Sockelstein")
    c = lambda i: h.bei(M, q / 2 - 1.2 * math.cos(math.pi * i / 6), -1.12 * math.sin(math.pi * i / 6))
    h.dazu("bruestung", [c(i) for i in range(1, 6)], 1.45, "steindocken", S, 0.9, 0.2)
    h.dazu("steinfeld", F, [(a, a + 0.42, 5.8, 10.0) for a in (0.03, x0 - 0.45, x1 + 0.03, L - 0.45)] + [(a, a + 0.42, 1.4, 5.1) for a in (0.03, x0 - 0.45, x1 + 0.03, L - 0.45)] + [(0.0, x0, 9.75, 9.95), (x1, L, 9.75, 9.95)], S, 0.08)
    R_ = [(4735.9, -262.1), (4719.4, -265.9), (4715.8, -249.7), (4732.8, -245.8)]
    h.dazu("stumpf", R_, 10.8, 13.5, 4.2, D, "Blech", 0.55)
    h.dazu("kamin", (4722.0, -256.5), 12.0, 14.6, f=F)
    return dict(dach=D, giebelstoff=P, ohnedach=(0, 1), kranz_ohne=tuple(range(4, 16)), kranz_dazu=[(10.7, [F[0], F[1]])])


@V.haus("Loschwitzer41", "JcQH", "414_5656")
def lo41(h):
    """Loschwitzer Straße 41 (1894). Foto Loschwitzer Straße 41 10-2012.jpg von Süden. ANNAHME: Hofseiten. Die Ladentafel ist leer"""
    P, S, RA = "Putz#b9c5b1", "Stein#b3a585", "Glatt#5c2b2a"
    A = stil(P, [(0.6, 0.9, 1.9), (4.4, 0.7, 2.1), (8.0, 0.8, 1.8)], sockel=0.5, stein=S, rahmen=RA, b=1.05, sockelstoff=S, baender=[(4.15, 0.24, 0.10)])
    h.traufen({}, sonst=11.75)
    for b in h.teile:                                                     # Der First des LoD2 ist vom Turm hochgezogen, das Dach selbst liegt nach dem Foto flacher
        b["roof"] = [w if i % 3 != 1 else b["eave"] + (w - b["eave"]) * 0.44 for i, w in enumerate(b["roof"] or [])]
    gi = lambda **k: {1: dict(dach="dreieck", **k)}
    a, c = 11.3, 2.9
    F, G = h.f(3), h.f(5)
    h.rundum(A, {3: "weg", 4: "weg", 5: "weg"}, schlicht=dict(gewaende=None))
    h.front(F[0], h.bei(3, a), {**A, "oben": 11.8, "achsen": [e(1.7), e(4.6, je={0: dict(art="laden", ab=0.55, bis=3.3, b=2.7), **gi()}), e(7.2, je={0: dict(b=1.3)}), e(9.6, je=gi())]})
    h.front(h.bei(5, c), G[1], {**A, "oben": 11.8, "achsen": [e(1.3, je=gi()), e(3.7), e(6.1, je=gi()), e(8.9)]})
    ob = {**A, "oben": 15.0, "reihen": A["reihen"] + [dict(y=12.1, stoff=P, br=0.7, fh=1.4)]}
    h.front(h.bei(3, a), F[1], {**ob, "achsen": [e(1.25)]})
    h.front(*h.f(4), {**ob, "achsen": [e(1.18, je={1: dict(art="tuer", ab=4.4, bis=7.2, b=1.0, dach="dreieck")})]})
    h.front(G[0], h.bei(5, c), {**ob, "achsen": [e(1.5, je=gi())]})
    r = [h.bei(3, a), F[1], G[0], h.bei(5, c), h.bei(5, c, 4.6), h.bei(3, a, 4.6)]
    h.front(r[3], r[4], {**ob, "achsen": []})
    h.front(r[4], r[5], {**ob, "achsen": []})
    h.front(r[5], r[0], {**ob, "achsen": []})
    h.dazu("platte", 4, 1.18, 1.9, 4.35, "gitter", 0.8)
    h.dazu("gesims", 14.7, 0.45, 0.34, r + r[:1], S)
    h.dazu("stumpf", r, 15.1, 19.0, 1.15, "Schiefer", "Blech", 0.25, True)
    h.dazu("eckquader", (3,), S)
    for f, x in ((3, 8.8), (5, 5.2), (5, 9.6)):
        h.dazu("dachgaube", f, x, 12.3, b=1.1, h=1.5, t=1.0, tief=3.0, rahmen=RA)
    h.dazu("treppe", 3, 5.4, 1.4, 0.55, 3, "vor", 0.0, S, fern=False)
    h.dazu("kamin", h.bei(3, 5.0, 5.0), 13.5, 16.6, f=3)
    return dict(dach="Schiefer", giebelstoff=P, kranz_dazu=[(11.75, [F[0], F[1], G[0], G[1]])])


@V.haus("Loschwitzer50", "IyRm", "416_5656")
def lo50(h):
    """Loschwitzer Straße 50 (um 1895). Fotos Loschwitzer Straße 50 10-2012.jpg und Dresden, Loschwitzer Straße 50, 17.6.2.40-090739.jpg von Westen. ANNAHME: Nord-, Ost- und Südseite"""
    P, S = "Putz#c0beb6", "Stein#9d917c"
    EG = dict(y=0.5, stoff=S, br=0.7, fh=2.3)
    A = stil(P, [(0.5, 0.7, 2.3), (4.9, 0.8, 2.1), (8.9, 0.9, 1.9, dict(form="rund"))], sockel=0.5, stein=S, rahmen="Fensterweiss", b=1.15, eg=S, sockelstoff=S, baender=[(4.3, 0.34, 0.16), (8.6, 0.28, 0.12)])
    h.traufen({}, sonst=12.3)
    T = {**A, "reihen": [EG, dict(y=4.9, stoff=S, br=0.6, fh=2.5), dict(y=8.9, stoff=S, br=0.8, fh=2.1)]}
    gi = {1: dict(dach="dreieck")}
    voll = lambda x, b=1.15: e(x, je={1: dict(form="rund", b=b), 2: dict(b=b)})
    La = lambda x, b=2.3, je=None: e(x, je={0: dict(art="laden", ab=0.55, bis=3.4, b=b), **(je or {})})
    L7 = h.lang(7)
    h.rundum(A, {4: [e(1.4, je={0: dict(b=1.3)}), La(4.0, 2.2, gi), La(6.7, 2.2), e(9.2, je=gi)], 2: "weg", 6: "weg", 7: "weg", 0: [e(x, form="gerade", gewaende=None) for x in verteile(0.5, 17.0, 5)]}, schlicht=dict(gewaende=None))
    h.front(*h.f(6), {**T, "oben": 12.9, "achsen": [e(1.32, je={0: dict(art="tuer", ab=0.4, bis=3.6, b=1.5, form="rund"), 1: dict(b=1.45, form="rund"), 2: dict(b=1.45, form="rund")})]})
    h.front(*h.f(2), {**T, "oben": 12.9, "achsen": [e(1.3, je={0: dict(b=1.2), 1: dict(b=1.3, form="rund"), 2: dict(b=1.2, form="rund")})]})
    f1, f2, f3 = (h.bei(7, 0.0), h.bei(7, 2.9)), (h.bei(7, 2.9), h.bei(7, 10.0)), (h.bei(7, 10.0), h.f(7)[1])
    h.front(*f1, {**A, "oben": 12.35, "achsen": [voll(1.45)]})
    h.front(*f2, {**A, "oben": 8.9, "reihen": A["reihen"][:2], "achsen": [e(1.2), e(3.55, je=gi), e(5.9)]})
    h.front(*f3, {**A, "oben": 12.35, "achsen": [voll(h.lang(f3) / 2, 1.5)]})
    h.dazu("gesims", 8.62, 0.34, 0.42, list(f2), S)
    h.dazu("steilfeld", f2, 0.0, 7.1, 8.95, 12.75, 0.33, "Schieferschuppen")
    for x in (1.2, 3.55, 5.9):
        h.dazu("dachgaube", f2, x, 9.35, b=1.15, h=1.75, t=-0.5, tief=1.6)
    m = h.lang(f3) / 2
    h.dazu("giebelwand", f3, schweif(m, [(m, 0.0), (m, 0.5), (m - 0.45, 1.2, 0.15), (m - 0.6, 2.0, -0.12), (0.6, 2.2), (0.0, 2.8, 0.2)]), S, [(m, 0.7, 0.5, 1.5, "auge")], y=12.35, first=(m, 1.9), tiefe=4.0, kante=0.2, kappe=((m, 2.8, "zapfen"),))
    h.dazu("baenderung", 4, 5.2, 8.4, 4, 0.30, S, 0.03, [(0.7, 2.1), (3.3, 4.7), (6.0, 7.4), (8.5, 9.9)])
    h.dazu("baenderung", 4, 9.2, 11.8, 4, 0.30, S, 0.03, [(0.7, 2.1), (3.3, 4.7), (6.0, 7.4), (8.5, 9.9)])
    h.dazu("eckquader", (3, 5, 7), S)
    for f in (f1, f3):
        h.dazu("baenderung", f, 5.2, 11.8, 8, 0.30, S, 0.03, [(0.55, h.lang(f) - 0.55)])
    H1 = [(0.95, -0.02), (1.30, 0.0), (1.05, 0.14), (0.98, 0.5), (1.02, 0.55), (0.98, 0.95), (0.78, 1.45), (0.42, 1.75), (0.42, 1.95), (0.34, 2.0), (0.34, 2.75), (0.52, 2.85), (0.40, 3.15), (0.12, 3.45), (0.02, 3.7)]
    for k, t, r in ((6, 1.35, 1.45), (2, 1.3, 1.2)):
        c = h.bei(k, h.lang(k) / 2, t)
        n_ = 272 if k == 6 else 339
        h.dazu("turm", c, r, 14.2 if k == 6 else 13.7, seiten=4, nach=n_, y0=12.8, kragen=0.05, helm=None, stoff=S)
        h.dazu("helm", c, 14.2 if k == 6 else 13.7, [(w * r, y * r) for w, y in H1], 8, 90.0 - n_ + 22.5, "Schiefer", True, 1.4)
        q = h.f(k)
        h.dazu("gesims", 12.5, 0.42, 0.30, [h.bei(k - 1, 0.0), q[0], q[1], h.bei((k + 1) % 14, 0.4)], S)
    return dict(dach="Schiefer", giebelstoff="Schiefer", kranz_ohne=(1, 2, 3, 5, 6), kranz_dazu=[(12.3, [h.bei(7, 0.0), h.bei(7, 2.9)]), (12.3, [h.bei(7, 10.0), h.f(7)[1]])])


@V.haus("Loschwitzer2", "Eocb", "414_5656")
def lo2(h):
    """Loschwitzer Straße 2. Foto Loschwitzer Straße 2 05-2013.jpg von Südosten, Zuordnung nach der Lage. ANNAHME: Nord- und Westseite, Westseite wie die Ostseite"""
    P, S, H = "Putz#cdc9bc", "Stein#a69d88", "Glatt#33291f"
    A = stil(P, [(0.9, 0.9, 1.9), (4.5, 0.85, 1.8, dict(dach="gerade")), (8.0, 0.8, 1.5)], sockel=0.8, stein=S, rahmen=H, b=1.0, sockelstoff=P, baender=[(4.25, 0.2, 0.08), (7.7, 0.14, 0.06)])
    h.traufen({}, sonst=11.1)
    x5 = verteile(0.6, 16.3, 5)
    h.rundum(A, {0: [e(x) for x in x5], 6: [e(x) for x in x5], (1, 5): "weg", (7, 11): "weg"})
    Z = []
    for F in ((h.f(7)[0], h.f(11)[1]), (h.f(1)[0], h.f(5)[1])):
        L = h.lang(F)
        m, offen = L / 2, {1: dict(dach=None, br=0.05, fh=2.4)}
        h.front(*F, {**A, "oben": 11.1, "achsen": [e(2.7), e(L - 2.7)] + [e(m + d_, je=offen, b=0.95) for d_ in (-1.55, 0.0, 1.55)]})
        h.dazu("laube", F, m - 2.35, m + 2.35, 4.45, 1.5, 3.2, 3, "docken", H, None, buege=0.35, kragen=False)
        h.dazu("laube", F, m - 2.35, m + 2.35, 7.75, 1.5, 0.95, 3, "docken", H, None, buege=0, kragen=False, fern=False)
        h.dazu("saeulen", F, (m - 2.1, m - 0.75, m + 0.75, m + 2.1), -1.3, -0.3, 4.28, 0.17, S)
        h.dazu("giebelwand", F, [(m - 2.6, 0.0), (m, 1.15), (m + 2.6, 0.0)], P, [(m, 0.55, 0.3, 0.7, "auge")], y=11.1, first=(m, 1.1), tiefe=4.0, stein=S, kante=0.22)
        Z.append((11.1, [F[0], F[1]]))
    h.dazu("kamin", (4088.0, -289.5), 12.0, 15.2, f=0, stoff="Schiefer")
    return dict(dach="Schiefer", giebelstoff=P, ohnedach=(0, 2), kranz=dict(vor_=0.5, hoch=0.35), kranz_dazu=Z)


@V.haus("Loschwitzer5", "F6yc", "414_5656")
def lo5(h):
    """Loschwitzer Straße 5. Foto Loschwitzer Straße 5 10-2012.jpg von Südwesten. ANNAHME: Nord- und Ostseite, rechte Hälfte der Südfront (hinter Bäumen)"""
    P, S = "Putz#d0b388", "Stein#aba08a"
    A = stil(P, [(1.4, 0.9, 2.0, dict(dach="gerade")), (5.3, 0.9, 1.9)], sockel=1.2, stein=S, rahmen="Fensterweiss", b=1.1, sockelstoff=P, baender=[(5.0, 0.2, 0.08), (1.15, 0.14, 0.05)])
    hoch = {**A, "reihen": A["reihen"] + [dict(y=9.5, stoff=P, br=0.6, fh=1.4)]}
    ecke = lambda *a: dict(achsen=list(a), oben=9.2)
    h.traufen({}, sonst=12.4)
    h.rundum(A, {0: ecke(e(1.6), e(4.2)), 4: ecke(e(1.7), e(4.5)), 5: ecke(e(2.6)), 9: ecke(e(2.6)), 10: ecke(e(2.4)), 14: ecke(e(2.4)), 15: ecke(e(2.5)), 19: ecke(e(2.6)), 7: "weg", 12: "weg", 17: "weg", 2: "weg"})
    for k, xs in ((12, (1.6, 3.67, 5.75)), (7, (1.4, 3.5)), (17, (1.4, 3.5)), (2, (1.2, 3.1))):
        h.front(*h.f(k), {**hoch, "oben": 12.4, "achsen": [e(x) for x in xs]})
    for a, b in ((9, 10), (14, 15), (19, 0), (4, 5)):
        zug = [h.f(a)[0], h.f(a)[1], h.f(b)[1]]
        h.dazu("gesims", 8.75, 0.5, 0.45, zug, S)
        h.dazu("mansarde", zug, 9.25, 12.7, 0.38, "Schieferschuppen")
        for k in (a, b):
            x = h.lang(k) / 2
            h.dazu("zwerchhaus", k, x - 0.75, x + 0.75, 9.3, 10.9, [(x, 0.85, 9.75, 11.0, "korb")], "segment", 0.45, 1.9, t=-0.42, stoff=S, stein=S, ueber=0.12, fern=False)
    for k in (12, 7, 17, 2):
        h.dazu("gesims", 8.95, 0.32, 0.2, [h.bei(k - 1, 0.1), h.f(k)[0], h.f(k)[1], h.bei(k + 1, h.lang(k + 1) - 0.1)], S)
    h.dazu("platte", 12, 1.6, 1.8, 1.4, "gitter", 0.8)
    for o in ((4128.5, -341.0), (4132.5, -341.5)):
        h.dazu("kamin", o, 13.5, 16.8, f=12, stoff="Schiefer", kopf="Schiefer")
    return dict(dach="Schiefer", giebelstoff="Schieferschuppen", grate=False, kranz_ohne=(0, 4, 5, 9, 10, 14, 15, 19), kranz_dazu=[(12.4, [h.bei(k - 1, 0.0), *h.f(k), h.bei(k + 1, h.lang(k + 1))]) for k in (12, 7, 17, 2)], kranz=dict(vor_=0.35, hoch=0.35))


@V.haus("Loschwitzer13", "CwMt", "414_5656")
def lo13(h):
    """Loschwitzer Straße 13. Foto Loschwitzerstraße13.jpg von Süden. ANNAHME: Nord- und Ostseite"""
    P, S, H = "Putz#dccb9f", "Stein#cbbf9e", "Glatt#4b2427"
    A = stil(P, [(1.9, 0.6, 2.3, dict(dach="dreieck")), (5.9, 0.75, 2.0)], sockel=1.6, stein=S, rahmen="Glatt#463430", b=1.35, sockelstoff=P, baender=[(1.6, 0.16, 0.07), (5.65, 0.18, 0.10)])
    h.traufen({}, sonst=9.65)
    ohne = {0: dict(dach=None), 1: dict(art="-")}
    xs = (1.75, 4.05, 6.55, 8.5, 10.4, 13.0, 15.3)
    h.rundum(A, {8: [e(x, je=ohne if 5 < x < 12 else {}) for x in xs], 9: [e(x) for x in (2.2, 5.3, 8.4, 11.4)], 7: [e(2.7)], 6: [e(1.3, je={0: dict(art="tuer", ab=1.9, bis=4.4, b=1.2, dach=None), 1: dict(art="-")})]})
    h.dazu("steinfeld", 8, [(x - 0.7, x + 0.7, 0.45, 1.3) for x in xs[:4] + xs[4:5]], "Glatt#23262a", 0.012, fern=False)
    h.dazu("steinfeld", 8, [(a, b, y, y + 0.05) for y in (2.4, 2.9, 3.4, 3.9, 4.4, 4.9) for a, b in ((0.0, 0.85), (2.75, 3.05), (5.05, 5.6), (11.35, 12.0), (14.0, 14.3), (16.3, 16.97))], S, 0.03, fern=False)
    h.dazu("holzerker", 8, 5.35, 11.55, 5.75, 9.0, 1.15, 3, H, 1, 0.95, 0.3)
    for x in (5.7, 7.5, 9.4, 11.2):
        h.dazu("steinfeld", 8, [(x - 0.14, x + 0.14, 4.95, 5.75)], S, 0.5, fern=False)
        h.dazu("steinfeld", 8, [(x - 0.14, x + 0.14, 5.4, 5.75)], S, 0.95, fern=False)
    h.dazu("ueberstand", 1.1, 0.38, "Glatt#3d2c22", None, 0.9)
    h.dazu("zwerchhaus", 8, 7.2, 9.7, 10.2, 11.9, [(7.95, 0.85, 10.6, 11.6), (8.95, 0.85, 10.6, 11.6)], "dreieck", 0.9, 4.0, t=1.6, stoff=H, stein=H, rahmen=H, ueber=0.45)
    for x in (3.2, 13.8):
        h.dazu("zwerchhaus", 8, x - 0.6, x + 0.6, 10.35, 10.4, (), "dreieck", 0.8, 2.6, t=1.3, stoff=H, ueber=0.1, fern=False)
    h.dazu("treppe", 6, 1.3, 2.0, 1.9, 9, "vor", 1.2, "Sockelstein")
    h.dazu("laube", 6, 0.2, 2.4, 1.9, 1.3, 2.7, 1, "docken", "Glatt#6a4a36", ("pult", None, 0.5), unterbau=P)
    h.dazu("stumpf", feld(h, 0, 15.5, 19.5, 5.0, 8.1), 9.7, 10.35, 1.35, "Schiefer", "Schiefer", 0.3, False, "Glatt#3d2c22")
    return dict(dach="Schiefer", giebelstoff=P, ohnedach=(0,), saum=False)


@V.haus("Loschwitzer15", "Bvo4", "414_5656")
def lo15(h):
    """Loschwitzer Straße 15, Villa am Lothringer Weg. Fotos Loschwitzer Straße 15 10-2012.jpg und Dresden, Loschwitzer Straße 15, 17.6.2.40-090707.jpg von Süden. ANNAHME: Nord-, West- und Ostseite. Der Namenszug auf der Tafel fehlt"""
    P, S, RA, D, H = "Klinker#cba66c", "Stein#cdc3a8", "Glatt#7d97a5", "Glatt#8d999e", "Glatt#4a342c"
    A = stil(P, [(2.0, 0.1, 2.9), (6.9, 0.9, 1.9)], sockel=1.9, stein=S, rahmen=RA, b=1.25, sockelstoff=S, baender=[(1.8, 0.2, 0.08)])
    h.traufen({}, sonst=11.0)
    F = (h.bei(7, 6.26), h.f(10)[1])
    L, a, b = h.lang(F), 6.4, 11.36
    kein = {0: dict(art="-")}
    h.rundum(A, {7: "weg", 8: "weg", 9: "weg", 10: "weg", 11: [e(3.5, je={0: dict(b=2.4, form="rund", br=0.6), 1: dict(b=0.9, doppel=True)}), e(9.0), e(13.4)]})
    h.front(h.f(7)[0], F[0], {**A, "oben": 6.7, "achsen": [e(3.1)]})
    h.front(F[0], h.bei(F, a), {**A, "oben": 6.7, "achsen": [e(3.6, je={0: dict(art="tuer", ab=2.05, bis=5.0, b=1.3, tuer=RA, tuerglas=True)})]})
    h.front(h.bei(F, a), h.bei(F, b), {**A, "oben": 11.0, "achsen": [e(2.25, je={0: dict(b=3.3, teilung="drei", br=0.5, fh=2.6), 1: dict(b=0.85, doppel=True, gewaende=None)})]})
    h.front(h.bei(F, b), F[1], {**A, "oben": 11.0, "achsen": [e((L - b) / 2, je={0: dict(art="tuer", ab=2.1, bis=5.8, b=2.7, form="rund", tuer=RA, tuerglas=True), 1: dict(b=1.0, doppel=True)})]})
    zug = [h.f(7)[0], F[0], h.bei(F, a)]
    h.dazu("gesims", 6.35, 0.4, 0.4, zug, S)
    h.dazu("mansarde", zug, 6.75, 11.6, 0.45, D)
    h.dazu("zwerchhaus", F, 2.5, 4.5, 7.3, 9.0, [(3.5, 1.2, 7.6, 8.8)], "walm", 1.1, 2.4, t=-0.55, stoff=D, stein=D, rahmen=H, dach=D, ueber=0.35)
    h.dazu("steinfeld", (h.bei(F, a), h.bei(F, b)), [(x, x + 0.22, 6.75, 10.9) for x in (0.0, 1.05, 3.2, 4.0, 4.74)] + [(0.0, 4.96, y, y + 0.22) for y in (6.6, 7.5, 9.85, 10.7)], H, 0.05)
    T = (h.bei(F, b), F[1])
    h.dazu("gesims", 6.3, 0.4, 0.18, [h.bei(F, b), F[1], h.bei(11, 7.0)], S)
    h.dazu("gesims", 9.6, 1.4, 0.12, [h.bei(F, b), F[1], h.bei(11, 7.0)], S)
    h.dazu("steinfeld", T, [(x, x + 0.45, 6.7, 9.6) for x in (0.05, 1.35, 5.25, 6.55)] + [(0.05, 0.5, 1.9, 6.3), (6.55, 7.0, 1.9, 6.3)], S, 0.10)
    h.dazu("helm", h.bei(T, 3.53, 3.45), 11.1, [(4.15, 0.0), (3.55, 0.5), (2.3, 1.95), (1.1, 3.9), (0.12, 5.8)], 4, 90 - 142, D, True, 1.1)
    h.dazu("bruestung", [h.bei(T, 2.1, 0.0), h.bei(T, 2.1, -0.7), h.bei(T, 5.0, -0.7), h.bei(T, 5.0, 0.0)], 2.05, "gitter")
    h.dazu("steinfeld", T, [(2.0, 5.1, 1.75, 2.05)], S, 0.75)
    h.dazu("podest", F, 0.0, b, 2.2, 2.05, S)
    h.dazu("bruestung", [h.bei(F, 0.05, 0.0), h.bei(F, 0.05, -2.1), h.bei(F, b - 0.05, -2.1), h.bei(F, b - 0.05, 0.0)], 2.05, "gitter")
    h.dazu("kamin", (4335.0, -331.5), 13.0, 15.6, f=10)
    return dict(dach=D, giebelstoff=D, grate=False, ohnedach=(3,), kranz_dazu=[(11.05, [h.bei(F, a), F[1]])], kranz_ohne=(7, 8, 9, 10))


@V.haus("Loschwitzer16", "Gpim", "414_5656")
def lo16(h):
    """Loschwitzer Straße 16, Ecke Lene-Glatzer-Straße. Fotos Loschwitzerstraße16.jpg und Dresden, Loschwitzer Straße 16, 17.6.2.40-090706.jpg von Nordosten. ANNAHME: Süd- und Westseite"""
    P, S, RA, D = "Putz#ccaca0", "Stein#c6b49f", "Glatt#67302b", "Dach#9a4e3b"
    A = stil(P, [(1.5, 0.9, 2.1), (5.5, 0.9, 2.1)], sockel=1.3, stein=S, rahmen=RA, b=1.1, sockelstoff=S, baender=[(5.1, 0.22, 0.10), (1.25, 0.14, 0.06)])
    hoch = {**A, "reihen": A["reihen"] + [dict(y=9.9, stoff=P, br=0.35, fh=1.35)]}
    h.traufen({(12, 15): 11.9, (6, 11): 11.9, (18, 20): 13.5, (0, 1): 13.5}, sonst=9.8)
    paar = dict(b=0.72, doppel=True)
    h.rundum(hoch, {20: "weg", 3: dict(achsen=[e(1.3), e(3.6)], oben=9.8), 16: dict(achsen=[e(2.3)], oben=9.8), 2: [], 17: [], 4: "weg", 5: "weg", 6: "weg", 14: [e(2.7, je={0: dict(dach="dreieck", **paar), 1: paar, 2: paar})], 12: [e(1.8)]})
    h.front(*h.f(20), {**hoch, "oben": 13.5, "reihen": A["reihen"] + [dict(y=9.9, stoff=P, br=0.7, fh=1.7)], "achsen": [e(2.84, b=2.6, je={0: dict(teilung="drei"), 1: dict(teilung="drei", dach="segment"), 2: dict(teilung="drei")})]})
    G = (h.f(3)[1], h.bei(6, 2.55))
    h.front(*G, {**hoch, "oben": 11.9, "achsen": [e(3.2, je={0: dict(art="-"), 1: dict(art="tuer", ab=5.5, bis=8.2, b=1.7, tuerglas=True, tuer=RA), 2: dict(art="tuer", ab=9.0, bis=11.2, b=1.5, tuerglas=True, tuer=RA)})]})
    h.front(G[1], h.f(6)[1], {**hoch, "oben": 11.9, "achsen": [e(x) for x in (2.0, 5.2, 8.4, 11.2)]})
    vor = {**A, "reihen": A["reihen"][:1], "oben": 4.7, "baender": []}
    glas = lambda x, b: e(x, je={0: dict(art="laden", ab=1.6, bis=4.2, b=b)})
    h.front(*h.f(4), {**vor, "achsen": [glas(1.27, 1.7)]})
    h.front(*h.f(5), {**vor, "achsen": [glas(1.8, 2.3), glas(4.7, 2.3)]})
    h.front(h.f(6)[0], h.bei(6, 2.55), {**vor, "achsen": [glas(1.27, 1.7)]})
    h.dazu("mansarde", [h.f(4)[0], h.f(4)[1], h.f(5)[1], h.bei(6, 2.55)], 4.7, 5.35, 0.3, "Blech")
    h.dazu("altan", [h.f(4)[0], h.f(4)[1], h.f(5)[1], h.bei(6, 2.55)], 5.35, None, "Blech", 0.02, "Blech")
    for y, hh in ((5.45, 3.35), (8.85, 1.0)):
        h.dazu("laube", G, 0.6, 5.8, y, 1.9, hh, 3, "docken", RA, None, kragen=False, buege=0.5 if hh > 2 else 0)
    for a, b, x, k in ((2, 3, 3.6, 3), (16, 17, 2.3, 16)):
        zug = [h.f(a)[0], h.f(a)[1], h.f(b)[1]]
        h.dazu("gesims", 9.35, 0.45, 0.35, zug, S)
        h.dazu("mansarde", zug, 9.85, 12.4, 0.35, D)
        h.dazu("zwerchhaus", k, x - 0.75, x + 0.75, 9.9, 11.75, [(x, 0.95, 10.3, 11.6)], "dreieck", 0.35, 1.9, t=-0.4, stoff=S, stein=S, ueber=0.1, fern=False)
    h.dazu("gesims", 9.45, 0.35, 0.22, [h.bei(17, 1.0), h.f(18)[0], h.f(18)[1], h.f(19)[1], h.f(20)[1], h.f(0)[1], h.f(1)[1]], S)
    h.dazu("gesims", 9.45, 0.35, 0.22, [h.f(13)[0], h.f(13)[1], h.f(14)[1], h.f(15)[1]], S)
    h.dazu("gesims", 9.45, 0.35, 0.22, [G[0], G[1], h.f(6)[1]], S)
    h.dazu("giebelwand", 14, [(0.0, 0.0), (2.7, 1.05), (5.41, 0.0)], P, (), y=11.9, first=(2.7, 1.0), tiefe=4.0, stein=S, kante=0.22)
    h.dazu("giebelwand", G, [(0.9, 0.0), (3.2, 1.0), (5.5, 0.0)], P, (), y=11.9, first=(3.2, 0.95), tiefe=4.0, stein=S, kante=0.22)
    h.dazu("giebelwand", 20, schweif(2.84, [(2.35, 0.0), (2.35, 0.22), (1.75, 0.5, 0.2), (1.08, 0.85, -0.25), (0.98, 1.4), (1.2, 1.46), (1.2, 1.6), (0.0, 2.0)]), S, (), y=13.55, stein=S, kante=0.10)
    h.dazu("steinfeld", 20, [(2.84 - 0.62, 2.84 + 0.62, 14.15, 14.85), (2.84 - 0.3, 2.84 + 0.3, 14.0, 14.95)], "Stein#a8957c", 0.08, fern=False)
    h.dazu("eckquader", (14, 16, 20), S, fern=False)
    for f, x in ((6, 5.5), (6, 9.5), (11, 4.0), (11, 10.5)):
        h.dazu("dachgaube", f, x, 12.3, b=1.0, h=1.2, t=0.6, tief=2.0, rahmen=RA, fern=False)
    return dict(dach=D, giebelstoff=P, grate=False, ohnedach=(4,), kranz=dict(vor_=0.35, hoch=0.4), kranz_ohne=(2, 3, 4, 5, 6, 16, 17), kranz_dazu=[(11.9, [G[0], G[1], h.f(6)[1]]), (13.5, [h.f(19)[0], h.f(20)[0], h.f(20)[1], h.f(0)[1]])])


@V.haus("Loschwitzer20", "FIDW", "414_5656")
def lo20(h):
    """Loschwitzer Straße 20. Foto Loschwitzerstraße20.jpg von Norden. ANNAHME: Süd-, Ost- und Westseite, Erdgeschoss hinter der Hecke. Der Namenszug fehlt"""
    P, S = "Putz#cba887", "Stein#c8bb9d"
    ge = dict(dach="gerade")
    A = stil(P, [(0.6, 0.95, 2.15, ge), (4.25, 0.9, 2.2, ge)], sockel=0.5, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff=S, baender=[(3.95, 0.24, 0.09)])
    h.traufen({(1, 3): 9.5, (11, 12): 11.6}, sonst=9.6)
    m = h.lang(2) / 2
    h.rundum(A, {0: [e(2.2)], 1: [e(1.33, b=0.9)], 2: [e(m, je={0: dict(b=1.4, br=0.5, fh=2.3), 1: dict(art="tuer", ab=4.3, bis=7.4, b=1.35, dach="gerade", tuerglas=True, tuer="Fensterweiss")})], 3: [e(1.13, b=0.9)], 4: [e(1.9)]})
    h.dazu("platte", 2, m, 2.3, 4.25, "gitter", 1.0)
    F = (h.f(0)[0], h.f(4)[1])
    M = h.lang(F) / 2
    h.dazu("zwerchhaus", F, M - 3.55, M + 3.55, 9.5, 12.0, [(M, 2.3, 9.9, 11.8)], "dreieck", 1.15, 5.5, t=0.25, stoff=P, stein=S, ueber=0.12)
    for x, y, hh in ((M - 3.0, 12.25, 0.7), (M + 3.0, 12.25, 0.7), (M, 13.2, 1.0)):
        h.dazu("vase", h.bei(F, x, 0.4), y, hh, "Glatt#6f7f86", fern=False)
    h.dazu("bruestung", [h.f(1)[0], h.f(1)[1], h.f(2)[1], h.f(3)[1]], 9.6, "gitter")
    h.dazu("kamin", (4407.5, -260.5), 11.6, 14.4, f=10)
    return dict(dach="Schiefer", giebelstoff=P, kranz=dict(vor_=0.4, hoch=0.4))


@V.haus("Loschwitzer33", "Jcth", "414_5656")
def lo33(h):
    """Loschwitzer Straße 33. Foto Loschwitzer Straße 33 Dresden.JPG von Südwesten. ANNAHME: Nord- und Westseite, Erdgeschoss rechts (hinter Büschen)"""
    P, S, RA = "Klinker#d2b482", "Stein#d0c8b2", "Glatt#8aa39b"
    A = stil(P, [(2.6, 0.9, 1.9), (6.35, 0.9, 1.8)], sockel=2.4, stein=S, rahmen=RA, b=1.15, sockelstoff="Stein#cfcabc", baender=[(2.3, 0.18, 0.07), (5.95, 0.2, 0.08)])
    h.traufen({(1, 3): 3.6}, sonst=10.0)
    drei = {0: dict(b=2.5, teilung="drei", dach="segment"), 1: dict(b=2.0, teilung="drei", dach="gerade")}
    h.rundum(A, {6: [e(2.6, je=drei)], (7, 11): "weg", 12: [e(1.1)], 13: [e(2.7)], 15: [e(1.7), e(4.4)], 5: [e(2.3), e(6.2), e(10.0)], 2: [e(1.6, je={1: dict(art="-")}), e(4.7, je={1: dict(art="-")})]})
    h.front(h.f(10)[0], h.f(12)[0], {**A, "oben": 10.0, "achsen": []})
    T = h.bei(8, h.lang(8) / 2, 1.5)
    h.dazu("turm", T, 1.62, 10.6, seiten=8, nach=193, reihen=[(3.5, 1.9, 0.85), (7.2, 1.8, 0.85)], wo=(193, 148, 238), helm=[(1.24, 0.0), (0.98, 0.22), (0.66, 1.0), (0.02, 3.45)], helmstoff="Schieferschuppen", stoff=P, stein=S, baender=[(5.95, 0.2, 0.08), (2.3, 0.18, 0.07)], spitze=1.3, gw=0.16)
    h.dazu("steinfeld", 8, [(1.0, 1.9, 9.2, 9.9)], S, 0.16, fern=False)
    h.dazu("eckquader", (6, 13, 15), S)
    h.dazu("steinfeld", 6, [(5.1, 5.6, 2.5, 9.5)], S, 0.07)
    h.dazu("steinfeld", 6, [(0.12 + 0.3 * i, 0.27 + 0.3 * i, 9.45, 9.62) for i in range(18)], S, 0.14, fern=False)
    h.dazu("kamin", (4753.5, -251.5), 11.8, 14.4, f=6, stoff="Klinker#b99a68")
    vorbaudach(h, 14, 0, 10.0, "Schiefer", "Fensterweiss", hoch=1.2, bis=1.5)
    h.dazu("stumpf", feld(h, 0, 1.6, 13.7, 6.0, 12.4), 10.0, 11.5, 2.2, "Schiefer", "Schiefer", 0.1)
    return dict(dach="Schiefer", giebelstoff=P, ohnedach=(2, 3), kranz_ohne=(7, 8, 9, 10, 11), kranz_dazu=[(10.0, [h.f(10)[0], h.f(12)[0]])])


@V.haus("Loschwitzer34", "HmhO", "414_5656")
def lo34(h):
    """Loschwitzer Straße 34. Foto Loschwitzer Straße 34 05-2013.jpg von Nordosten. ANNAHME: Süd- und Westseite, Vorbau unter dem Balkon (hinter Büschen). Das Spruchband ist leer"""
    P, S, RA = "Putz#a8a997", "Stein#c6c5ba", "Glatt#74402d"
    A = stil(P, [(0.7, 0.9, 1.5), (4.0, 0.9, 1.55), (7.5, 0.95, 1.35)], sockel=0.5, stein=S, rahmen=RA, b=1.2, sockelstoff="Sockelstein", baender=[])
    h.traufen({}, sonst=11.0)
    F = (h.f(0)[0], h.f(4)[1])
    tuer = {1: dict(art="tuer", ab=4.05, bis=6.45, b=1.2, tuer=RA, tuerglas=True)}
    h.rundum(A, {(0, 4): "weg", 5: [e(x) for x in (2.3, 5.9, 9.5)], 7: [e(x) for x in (2.3, 5.9, 9.5)], 6: [e(x) for x in verteile(1.2, 17.5, 6)]})
    h.front(*F, {**A, "oben": 11.0, "achsen": [e(2.4), e(7.0), e(9.4, je=tuer), e(11.9), e(16.3)]})
    h.dazu("steinfeld", F, [(0.55, 18.2, 6.95, 7.4)] + [(a, a + 0.45, 0.5, 10.7) for a in (0.02, 18.24)], S, 0.03)
    h.dazu("steinfeld", 7, [(0.0, 11.8, 6.95, 7.4)] + [(a, a + 0.45, 0.5, 10.7) for a in (0.02, 11.33)], S, 0.03)
    h.dazu("laube", F, 5.7, 13.2, 4.0, 1.7, 0.95, 5, "brett", "Glatt#3b2d26", None, buege=0)
    h.dazu("laube", F, 9.0, 10.4, 8.2, 0.4, 0.55, 1, "brett", "Glatt#3b2d26", None, buege=0, bhoch=0.5, kragen=False, fern=False)
    D = "Glatt#6e6d69"
    h.dazu("sattel", [F[0], F[1], h.f(6)[0], h.f(6)[1]], 11.0, 14.1, 0.6, 0.35, D)
    for k in (5, 7):
        h.dazu("giebelwand", k, [(0.0, 0.0), (5.9, 3.1), (11.8, 0.0)], P, [(5.9, 0.9, 0.8, 1.9)], y=11.0, stein=P, kante=0.05, dicke=0.2)
    h.dazu("kamin", (4716.5, -197.0), 13.0, 15.3, f=6)
    return dict(dach=D, giebelstoff=P, ohnedach=(0,), kranz=False, grate=False)


@V.haus("Loschwitzer35", "BX8b", "414_5656")
def lo35(h):
    """Loschwitzer Straße 35. Foto Loschwitzer Straße 35 Dresden 1.JPG von Süden. ANNAHME: Nord-, Ost- und Westseite, Mitte des Risalits (hinter einer Fichte)"""
    P, S, RA = "Putz#d1d0c1", "Stein#bfb59b", "Glatt#74302b"
    A = stil(P, [(1.4, 0.05, 2.6, dict(dach="gerade"))], sockel=1.3, stein=S, rahmen=RA, b=1.15, sockelstoff=P, baender=[(1.25, 0.14, 0.06)])
    zwei = {**A, "reihen": A["reihen"] + [dict(y=5.4, stoff=P, br=0.7, fh=1.6)]}
    h.traufen({(7, 9): 8.6, (11, 15): 8.1, 0: 8.1}, sonst=8.3)
    unten = lambda *a: dict(achsen=list(a), oben=5.2)
    fen = dict(br=0.9, fh=1.9)
    h.rundum(zwei, {6: unten(e(2.3)), 10: unten(e(2.2)), 5: unten(*[e(x, je={0: fen}) for x in (2.2, 5.5, 8.9)]), 4: unten(e(2.2, je={0: fen})),
                    8: [e(1.5), e(4.0)], 12: [e(0.95, je={0: dict(art="tuer", ab=1.4, bis=4.2, b=1.5, tuer=RA, tuerglas=True, dach=None)}), e(2.45, je={0: dict(art="-")})], 11: [], 13: [e(1.7, je={0: fen}), e(3.8, je={0: fen})]})
    for zug, gauben_ in (([h.f(4)[0], h.f(4)[1], h.f(5)[1], h.f(6)[1]], ((6, 2.3), (5, 2.6), (5, 8.2), (4, 2.2))), ([h.f(10)[0], h.f(10)[1], h.bei(11, 0.6)], ((10, 2.2),))):
        h.dazu("gesims", 4.85, 0.4, 0.35, zug, S)
        h.dazu("mansarde", zug, 5.25, 8.7, 0.42, "Schieferschuppen")
        for k, x in gauben_:
            h.dazu("zwerchhaus", k, x - 0.8, x + 0.8, 5.35, 7.4, [(x, 0.95, 5.75, 7.15)], "pult", 0.25, 1.8, t=-0.5, stoff=S, stein=S, ueber=0.18)
    h.dazu("gesims", 4.85, 0.35, 0.22, [h.f(7)[0], h.f(7)[1], h.f(8)[1], h.f(9)[1]], S)
    h.dazu("gesims", 4.85, 0.35, 0.22, [h.f(12)[0], h.f(12)[1], h.f(13)[1]], S)
    h.dazu("giebelwand", 8, [(0.0, 0.0), (2.74, 1.35), (5.48, 0.0)], P, (), y=8.65, first=(2.74, 1.3), tiefe=5.0, stein=S, kante=0.24)
    F = (h.f(6)[0], h.f(10)[1])
    L = h.lang(F)
    h.dazu("podest", F, -0.4, L - 0.3, 3.1, 1.4, P, S)
    h.dazu("bruestung", [h.bei(F, 0.0, 0.0), h.bei(F, 0.0, -3.0), h.bei(F, L - 0.4, -3.0), h.bei(F, L - 0.4, 0.0)], 1.4, "steindocken", S)
    h.dazu("laube", 12, 0.05, 1.95, 1.4, 1.35, 2.75, 1, None, S, ("flach", "Blech", 0.22), buege=0, pfosten=0.24, unterbau=P, ueber=0.2)
    h.dazu("treppe", 12, 1.0, 1.6, 1.4, 8, "vor", 1.4, "Sockelstein")
    h.dazu("kamin", (4779.8, -231.0), 9.6, 11.6, f=8, stoff="Schiefer", kopf="Schiefer")
    return dict(dach="Schiefer", giebelstoff="Schiefer", kranz=dict(vor_=0.35, hoch=0.35), kranz_ohne=(4, 5, 6, 10))


@V.haus("Loschwitzer36", "Ih8I", "414_5656")
def lo36(h):
    """Loschwitzer Straße 36, Landhaus im Schweizerhausstil. Foto Loschwitzer Straße 36 05-2013.jpg von Norden. ANNAHME: Süd- und Westseite. Der Namenszug im Giebel fehlt"""
    P, S, H, RA = "Putz#d0d1cb", "Stein#bfc1be", "Glatt#2d4a3f", "Glatt#2f3532"
    A = stil(P, [(0.45, 0.95, 2.1, dict(dach="gerade")), (4.4, 0.95, 2.05, dict(dach="gerade"))], sockel=0.4, stein=S, rahmen=RA, b=0.98, sockelstoff=P, baender=[])
    h.traufen({(4, 6): 4.0}, sonst=9.4)
    paar = lambda x: e(x, doppel=True)
    tuer = lambda x: e(x, b=1.3, je={0: dict(art="tuer", ab=0.5, bis=3.0, b=1.3, tuer=RA, tuerglas=True, dach=None), 1: dict(art="tuer", ab=4.45, bis=7.1, b=1.3, tuer=RA, tuerglas=True, dach=None)})
    h.rundum(A, {0: [tuer(2.5)], 1: [], 2: [paar(2.35), paar(6.5)], 13: [e(1.7), e(5.0), e(8.2)], 3: [e(2.0), e(5.4)], (4, 6): "weg", 8: [e(2.3), e(6.4)], 10: [e(2.3)]})
    h.front(h.f(4)[0], h.f(7)[0], {**A, "oben": 9.4, "achsen": []})
    m = h.lang(2) / 2
    for f, x, w, y, k in ((2, m, m, 11.35, 0.3), (13, h.lang(13) / 2, h.lang(13) / 2, 11.35, 0.3), (8, 4.47, 4.47, 11.35, 0.3)):
        g = [(x - w, 0.0), (x, y - 9.45), (x + w, 0.0)]
        h.dazu("giebelwand", f, [(x - w, -0.45)] + g + [(x + w, -0.45)], P, [(x - 0.62, 0.85, -0.2, 0.95), (x + 0.62, 0.85, -0.2, 0.95)], y=9.45, stein=S, kante=0.05, dicke=0.2, first=(x, y - 9.47), tiefe=5.0)
        h.dazu("ortgang", f, g, 0.95, 9.45, None, H, 0.14, 0.34, False, 0.4, 0.0, 0.7)
        q = (y - 9.45) / w
        for vz in (-1, 1):                                                # Knaggen unter dem Dachüberstand
            for d_ in (0.9, 0.45, 0.08):
                h.dazu("steinfeld", f, [(x + vz * w * d_ - 0.09, x + vz * w * d_ + 0.09, 9.45 + w * (1 - d_) * q - 0.7, 9.45 + w * (1 - d_) * q - 0.1)], H, 0.55, fern=False)
    L0 = h.lang(0)
    for y, hh, d_ in ((0.45, 3.8, None), (4.4, 3.8, ("pult", None, 0.7))):
        h.dazu("laube", 0, 0.35, L0 - 0.05, y, 2.1, hh, 3, "docken", H, d_, buege=0.5, kragen=False, seiten=(True, False), unterbau="Sockelstein" if y < 1 else None, ueber=0.45)
    h.dazu("ueberstand", 0.75, 0.45, H, None, 0.9)
    h.dazu("kamin", (4757.6, -194.0), 10.2, 12.4, f=2, stoff="Schiefer", kopf="Schiefer")
    return dict(dach="Glatt#77756e", giebelstoff="Glatt#77756e", grate=False, tuer=[(0, 2.5, -2.1)])


@V.haus("Loschwitzer38", "E4ak", "414_5656")
def lo38(h):
    """Loschwitzer Straße 38. Foto Loschwitzer Straße 38 Dresden.JPG von Norden. ANNAHME: Süd-, Ost- und Westseite"""
    P, S, H, D = "Putz#d6c0ab", "Stein#c3b69d", "Glatt#2d2523", "Dach#7c4a3e"
    A = stil(P, [(2.1, 1.2, 2.3), (6.6, 1.0, 2.0)], sockel=2.0, stein=S, rahmen="Fensterweiss", b=1.1, sockelstoff=S, baender=[(1.9, 0.14, 0.06)])
    h.traufen({}, sonst=10.0)
    M = ((4848.23, -169.01), (4842.12, -170.4))
    L = h.lang(M)
    m = L / 2
    h.rundum(A, {(1, 7): "weg", 0: "weg", 22: "weg", 21: [], 10: [e(1.0, je={0: dict(art="tuer", ab=2.1, bis=5.5, b=1.4, tuer="Fensterweiss", tuerglas=True), 1: dict(b=0.6)}), e(3.05, je={0: dict(b=1.5, fh=2.6, br=0.8), 1: dict(b=1.6)})], 11: [e(1.7), e(4.5)], 20: [e(x) for x in (2.5, 6.0, 9.4, 12.6)]})
    for k, b, wo in ((0, 2.7, 1.83), (22, 2.2, 1.57)):                       # Bogenlaube, darüber der verglaste Holzkasten
        h.front(*h.f(k), {**A, "oben": 10.0, "achsen": [loch(wo, b, 2.1, 5.7, "korb")]})
        ecke = eckmass(h, 22, 0, 1.5)
        h.dazu("loggia", k, 0.05 if k else ecke, h.lang(k) - (ecke if k else 0.05), 2.1, 5.85, 1.5, [(wo, 1.0, 0.05, 2.9)], P, (not k, bool(k)))
        h.dazu("innenwand", k, 0.0, h.lang(k), 2.1, 5.85, [(wo, b, 2.1, 5.7, "korb")], P)
        h.dazu("holzerker", k, 0.02, h.lang(k) - 0.02, 6.2, 9.8, 0.12, 3 if k == 0 else 2, H, 0, 0.95, 0.3, "Fensterweiss")
    h.dazu("loggiaecke", 22, 0, 1.5, 2.1, 5.85)
    h.front(h.f(0)[1], M[0], {**A, "oben": 11.0, "achsen": []})
    h.front(*M, {**A, "oben": 11.0, "achsen": [e(m, je={0: dict(b=2.0, teilung="drei"), 1: dict(art="tuer", ab=6.8, bis=10.0, b=1.8, form="rund", tuer="Fensterweiss", tuerglas=True)})]})
    h.front(M[1], h.f(7)[1], {**A, "oben": 11.0, "achsen": [e(2.4, b=0.6)]})
    h.dazu("platte", M, m, 2.8, 6.75, "mauer", 0.8)
    h.dazu("giebelwand", M, schweif(m, [(m, 0.0), (m, 0.6), (m - 0.3, 0.85, 0.1), (m - 1.4, 1.6, -0.2), (1.1, 3.4, -0.15), (0.8, 3.75), (0.0, 4.0)]), P, [(m, 1.9, 0.6, 2.2, "segment")], y=11.0, first=(m, 3.6), tiefe=7.0, stein=S, kante=0.2, kappe=((m - 2.75, 0.85, "kugel"), (m + 2.75, 0.85, "kugel"), (m, 3.95, "zapfen")))
    h.dazu("steinfeld", M, [(a, a + 0.55, 2.1 + 0.62 * i, 2.52 + 0.62 * i) for i in range(14) for a in (0.0, L - 0.55)], P, 0.05, fern=False)
    B = h.lang(10)
    h.dazu("steinfeld", 10, [(0.0, B, 6.1, 6.9), (0.0, B, 9.0, 9.9)] + [(x, x + 0.2, 6.8, 9.1) for x in (0.0, 1.95, 3.95, B - 0.2)], H, 0.10)
    h.dazu("treppe", 10, 1.0, 1.7, 2.1, 12, "vor", 0.6, "Sockelstein")
    h.dazu("podest", 10, 0.1, 1.9, 0.6, 2.1, "Sockelstein", "Sockelstein")
    h.dazu("ueberstand", 0.75, 0.6, H, None, 0.85)
    h.dazu("eckquader", (20,), S, fern=False)
    return dict(dach=D, giebelstoff=P, tuer=[(10, 1.0, -4.2)])


@V.haus("Loschwitzer39", "DX4a", "414_5656")
def lo39(h):
    """Loschwitzer Straße 39. Foto Loschwitzer Straße 39 10-2012.jpg von Süden, Achsen auf die Breite des Grundrisses verteilt. ANNAHME: Nord-, Ost- und Westseite, Mitte teils hinter Bäumen"""
    P, S = "Putz#cbc6b3", "Stein#b3a88c"
    A = stil(P, [(1.8, 0.95, 2.0, dict(dach="gerade")), (6.0, 0.9, 2.1)], sockel=1.7, stein=S, rahmen="Glatt#8f9a96", b=1.1, sockelstoff=P, baender=[(1.65, 0.16, 0.07), (5.5, 0.26, 0.12)])
    h.traufen({(6, 10): 11.1, 2: 10.6, (3, 5): 8.8}, sonst=9.0)
    bo = {0: dict(b=1.75, form="korb", br=0.1, fh=2.8, dach=None), 1: dict(b=1.7, form="rund", br=0.1, fh=3.1)}
    xs = (1.9, 4.3)
    L = h.lang(9)
    h.rundum(A, {9: [e(x) for x in xs] + [e(L / 2 + d_, je=bo) for d_ in (-2.1, 0.0, 2.1)] + [e(L - x) for x in xs[::-1]], 8: [e(x) for x in (2.2, 5.2, 8.2, 11.2)], 11: [e(1.4)], 12: [e(x) for x in (2.2, 6.6, 11.0)]})
    h.dazu("steinfeld", 9, [(L / 2 + d_ - 0.14, L / 2 + d_ + 0.14, y, y + 2.1) for d_ in (-3.15, -1.05, 1.05, 3.15) for y in (1.9, 6.15)] + [(L / 2 + d_ - 0.2, L / 2 + d_ + 0.2, y, y + 0.2) for d_ in (-3.15, -1.05, 1.05, 3.15) for y in (3.8, 8.15)], S, 0.12)
    h.dazu("bruestung", [h.bei(9, L / 2 - 3.1, -0.12), h.bei(9, L / 2 + 3.1, -0.12)], 6.0, "gitter", fern=False)
    h.dazu("steinfeld", 9, [(x - 0.5, x + 0.5, 0.45, 1.1) for x in (1.9, 4.3, L - 4.3, L - 1.9)], "Glatt#23262a", 0.012, fern=False)
    h.dazu("eckquader", (9,), S, fern=False)
    return dict(dach="Blech", giebelstoff=P, kranz=dict(vor_=0.6, hoch=0.6))


@V.haus("Loschwitzer40", "EDXp", "414_5656")
def lo40(h):
    """Loschwitzer Straße 40. Foto Loschwitzerstraße40.jpg von Nordwesten. ANNAHME: Süd- und Ostseite"""
    P, S, H, D = "Putz#d3cfc3", "Stein#c3b99f", "Glatt#36262a", "Dach#7b4536"
    A = stil(P, [(1.0, 1.0, 2.4), (5.9, 0.95, 2.1)], sockel=0.9, stein=S, rahmen="Glatt#3b2d2a", b=1.1, sockelstoff=S, baender=[])
    h.traufen({(9, 15): 11.6, (3, 6): 10.3, (22, 24): 9.6, (16, 20): 9.6}, sonst=10.9)
    a, b = 8.35, h.lang(0)
    h.rundum(A, {0: "weg", 1: "weg", 2: [], 3: [e(1.45)], 4: [], 5: [], 25: [e(2.7)], 23: [e(1.8)]})
    h.front(h.f(0)[0], h.bei(0, a), {**A, "oben": 10.9, "achsen": [e(2.0, je={0: dict(art="-")}), e(6.1, je={0: dict(b=3.0, form="rund", br=0.9, fh=3.1, teilung="drei"), 1: dict(art="-")})] + [e(6.1 + d_, je={0: dict(art="-"), 1: dict(b=0.72, form="rund", fh=2.1)}) for d_ in (-0.98, 0.0, 0.98)]})
    h.front(h.bei(0, a), h.f(0)[1], {**A, "oben": 10.9, "achsen": [loch((b - a) / 2, b - a - 0.7, 1.0, 5.35)]})
    h.front(h.f(1)[0], h.bei(1, 2.3), {**A, "oben": 10.9, "achsen": [e(1.15, je={0: dict(art="laden", ab=1.0, bis=5.3, b=1.6), 1: dict(art="-")})]})
    h.front(h.bei(1, 2.3), h.f(1)[1], {**A, "oben": 10.9, "achsen": [e(1.9, b=1.0)]})
    F = (h.bei(0, a), h.f(0)[1])
    q = b - a
    h.dazu("loggia", F, 0.1, q - 0.3, 1.0, 5.4, 2.2, [(1.4, 1.2, 0.05, 3.2, "rund"), (3.4, 0.9, 0.8, 3.1, "rund")], P)
    for x, r in ((0.3, 0.2), (q / 2 + 0.2, 0.24)):
        h.dazu("saeulen", F, (x,), 0.25, 1.0, 5.35, r, S)
    h.dazu("steinfeld", F, [(q - 0.55, q, 0.9, 5.4), (0.0, q, 5.35, 5.9)], S, 0.06)
    h.dazu("bruestung", [h.bei(F, 0.4, 0.2), h.bei(F, q - 0.4, 0.2)], 1.0, "gitter")
    h.dazu("holzerker", F, 0.0, q + 0.16, 5.9, 10.6, 0.16, 4, H, 0, 1.0, 0.75, H)
    h.dazu("holzerker", 1, 0.0, 2.3, 5.9, 10.6, 0.16, 2, H, 0, 1.0, 0.75, H)
    h.dazu("gesims", 5.6, 0.2, 0.10, [h.bei(0, 4.2), h.bei(0, a)], S)
    for k in (3, 4, 5, 6):                                                  # Fachwerk des Vorbaus im Obergeschoss
        w = h.lang(k)
        h.dazu("steinfeld", k, [(x, min(x + 0.18, w), 5.5, 10.1) for x in (0.0, w - 0.18)] + [(0.0, w, y, y + 0.18) for y in (5.4, 6.7, 9.1, 10.0)], "Glatt#5a3230", 0.05, fern=k == 3)
    walmdach(h, 0, 0.0, 13.4, 0.0, 11.2, 10.95, 15.0, 1.0, D, H)
    walmdach(h, 0, 4.6, 12.4, 3.0, 14.6, 11.65, 14.7, 0.8, D, H, 3.0)
    walmdach(h, 0, 8.2, 11.4, 9.0, 16.4, 11.65, 13.6, 0.6, D, H, 1.5)
    for r, y0, y1, w in ((punkte(h, 0, (-0.7, 10.2), (5.5, 10.2), (5.5, 14.0), (0.5, 14.0), (-0.7, 12.4)), 9.65, 11.3, 1.5), (feld(h, 0, -1.8, 1.2, 5.5, 9.2), 9.65, 10.9, 1.2), (punkte(h, 0, (12.0, 6.1), (14.5, 6.1), (16.0, 9.1), (16.0, 10.8), (12.0, 10.8)), 10.35, 11.6, 1.3)):
        h.dazu("stumpf", r, y0, y1, w, D, D, 0.6, False, H)
    h.dazu("konsolen", h.zug(0, 1), 10.85, 0.8, H, 0.9, 0.35, 0.12)
    h.dazu("kamin", (4869.0, -166.5), 13.0, 15.6, f=0)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(5)), ohnegiebel=tuple(range(5)), saum=False, kranz=False, grate=False)


@V.haus("Loschwitzer44", "DN8S", "416_5656")
def lo44(h):
    """Loschwitzer Straße 44. Foto Loschwitzer Straße 44 05-2013.jpg von Nordosten, Traufe nach dem Foto (LoD2 führt das Dach zu flach). ANNAHME: Süd- und Westseite. Die Ladenfenster sind ohne Schrift"""
    P, S, RA, D = "Putz#b4b2a6", "Stein#cfccc2", "Glatt#4a2422", "Dach#7d4636"
    A = stil(P, [(0.2, 0.75, 1.3), (3.0, 0.85, 1.35)], sockel=0.3, stein=S, rahmen=RA, b=0.95, sockelstoff="Sockelstein", baender=[])
    h.traufen({(2, 4): 4.6}, sonst=6.0)
    ohne = lambda x: e(x, je={0: dict(art="-")})
    nur = lambda x, **k: e(x, je={0: k, 1: dict(art="-")})
    xs = (1.75, 4.35, 6.85, 9.2, 11.3)
    h.rundum(A, {0: [ohne(x) for x in xs[:3]] + [e(x) for x in xs[3:]] + [nur(1.95, art="laden", ab=0.35, bis=2.35, b=2.0), nur(4.75, art="tuer", ab=0.1, bis=2.35, b=1.3, tuer=RA), nur(7.05, art="laden", ab=0.35, bis=2.35, b=1.9)],
                 7: [e(3.0), e(5.8)], 6: [e(x) for x in (2.0, 4.8, 7.6, 10.4)], 2: [e(1.8, je={0: dict(art="tuer", ab=0.0, bis=2.5, b=2.2, form="rund", tuer=RA), 1: dict(b=1.6, br=0.3, fh=1.0)})], 1: [], 5: []})
    W = [h.f(0)[0], h.f(0)[1], h.f(6)[0], h.f(6)[1]]
    h.dazu("sattel", W, 6.0, 9.75, 0.45, 0.3, D)
    E = (h.f(1)[0], h.f(5)[1])
    for k in (7, E):
        w = h.lang(k)
        h.dazu("giebelwand", k, [(0.0, 0.0), (w / 2, 3.75), (w, 0.0)], P, [(w / 2 - 0.7, 0.75, 0.9, 1.95), (w / 2 + 0.7, 0.75, 0.9, 1.95)], y=6.0, stein=S, kante=0.05, dicke=0.2)
    h.dazu("zwerchhaus", 0, 3.4, 10.0, 6.15, 7.75, [(x, 0.9, 6.45, 7.5) for x in (4.35, 5.9, 7.5, 9.05)], "dreieck", 1.55, 4.6, t=0.12, stoff=P, stein=P, ueber=0.35)
    h.dazu("steinfeld", (h.bei(0, 0.0, 0.12), h.bei(0, 12.5, 0.12)), [(6.55, 6.85, 8.35, 8.65)], RA, 0.02, fern=False)
    h.dazu("eckkasten", h.f(1)[1], h.f(5)[0], 4.5, 6.02, P, [], RA)                               # Wand über dem niedrigen Anbau
    w = [h.f(2)[0], h.f(2)[1], h.f(4)[0], h.f(4)[1]]
    h.dazu("stumpf", w, 4.65, 6.4, 1.6, D, D, 0.35)
    h.dazu("kamin", h.bei(0, 6.0, 5.0), 8.8, 10.8, f=0)
    return dict(dach=D, giebelstoff=P, ohnedach=(0, 1), teiltraufe={i: 6.0 for i, b in enumerate(h.teile) if b["eave"] + b["ref"] - h.ref > 7.0}, kranz=False, grate=False)


# ---------------------------------------------------------------------- Seitenstraßen
@V.haus("Preller5", "HoYm", "414_5656")
def pr5(h):
    """Prellerstraße 5. Foto Prellerstraße 5 Dresden 2022-03-10.jpg von Nordwesten. ANNAHME: Nordost-, Südost- und Südwestseite, Giebelrelief als schlichte Fläche"""
    P, S = "Putz#c9bea9", "Stein#b3a88f"
    A = stil(P, [(1.5, 1.1, 2.0), (5.6, 0.95, 1.7)], sockel=1.4, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff=S, baender=[(5.75, 0.2, 0.08), (1.35, 0.14, 0.06)])
    h.traufen({(0, 1): 9.8, 15: 9.8}, sonst=9.3)
    h.rundum(A, {5: "weg"})
    F, x0, x1 = 5, 3.75, 9.2
    L, m = h.lang(5), (x1 - x0) / 2
    gi = {0: dict(dach="dreieck"), 1: dict(dach="gerade")}
    h.front(h.f(5)[0], h.bei(5, x0), {**A, "oben": 9.3, "achsen": [e(1.95, je=gi)]})
    h.front(h.bei(5, x1), h.f(5)[1], {**A, "oben": 9.3, "achsen": [e(L - x1 - 1.95, je=gi)]})
    M = vorsprung(h, F, x0, x1, 0.45, {**A, "oben": 9.3})
    h.front(*M, {**A, "oben": 9.3, "achsen": [e(m, je={0: dict(art="-"), 1: dict(b=1.1, drilling=True, b2=0.75, br=0.55, fh=2.3, dach="gerade")})]})
    h.dazu("bug", M, m - 1.95, m + 1.95, 1.15, -0.6, 5.7, {0: (0.85, 2.5, 4.9), 1: (1.15, 2.5, 4.9), 2: (0.85, 2.5, 4.9)}, S, 3, "Sockelstein")
    R = [(m - 1.95 * math.cos(math.pi * i / 3), -1.05 * math.sin(math.pi * i / 3)) for i in range(4)]
    h.dazu("bruestung", [h.bei(M, x, t) for x, t in R], 5.75, "steindocken", S)
    h.dazu("steinfeld", M, [(0.0, 0.5, 5.9, 9.0), (2 * m - 0.5, 2 * m, 5.9, 9.0)], S, 0.07)
    h.dazu("giebelwand", M, dreieck(-0.2, 2 * m + 0.2, 2.1), P, (), y=9.35, first=(m, 2.1), tiefe=6.0, stein=S, kante=0.3)
    h.dazu("steinfeld", M, [(m - 1.2, m + 1.2, 9.65, 10.1), (m - 0.6, m + 0.6, 10.1, 10.6)], S, 0.05, fern=False)
    h.dazu("gesims", 9.35, 0.4, 0.4, [h.bei(5, x0), M[0], M[1], h.bei(5, x1)], S)
    h.dazu("platte", 5, 1.9, 2.8, 1.6, "gitter", 1.4)
    return dict(dach="Schiefer", giebelstoff=P, grate=False, kranz_ohne=(5,), kranz_dazu=[(9.3, [h.f(5)[0], h.bei(5, x0)]), (9.3, [h.bei(5, x1), h.f(5)[1]])])


@V.haus("Preller9", "Hzao", "414_5656")
def pr9(h):
    """Prellerstraße 9. Foto Prellerstraße 9 Dresden.JPG von Nordwesten. ANNAHME: Nordost-, Südost- und Südwestseite, Schnitzwerk der Fensterrahmungen als schlichter Stein"""
    P, S, RA, D = "Putz#d4d5d6", "Stein#c6ba99", "Glatt#5a626c", "Dach#8a4a3a"
    A = stil(P, [(1.9, 0.6, 2.2), (5.75, 1.05, 2.2)], sockel=1.6, stein=S, rahmen=RA, b=1.35, sockelstoff=P)
    h.traufen({(0, 2): 11.2, (18, 19): 11.2, (5, 7): 10.7, (10, 12): 9.8}, sonst=10.1)
    m = 5.9
    kopf = {0: dict(dach="segment"), 1: dict(dach="gerade")}
    h.rundum(A, {6: [e(2.35, je=kopf), e(m, je={0: dict(art="tuer", ab=1.9, bis=4.9, b=1.6, tuerglas=True, tuer=RA), 1: dict(art="tuer", ab=5.8, bis=8.9, b=1.35, tuerglas=True, tuer=RA, dach="segment")}), e(9.5, je=kopf)]})
    h.dazu("steinfeld", 6, [(m - 1.6, m - 1.0, 1.9, 5.5), (m + 1.0, m + 1.6, 1.9, 5.5), (m - 1.6, m + 1.6, 5.1, 5.5), (m - 1.25, m - 0.85, 5.9, 9.3), (m + 0.85, m + 1.25, 5.9, 9.3)], S, 0.16)
    h.dazu("steinfeld", 6, [(x + a, x + a + 0.24, y, y + 0.36) for x in (2.35, 9.5) for a in (-1.02, 0.78) for y in (2.3, 3.15, 4.0)], S, 0.08, fern=False)
    h.dazu("steinfeld", 6, [(m - 1.6, m - 1.2, 4.9, 5.6), (m + 1.2, m + 1.6, 4.9, 5.6)], S, 0.75, fern=False)
    h.dazu("platte", 6, m, 3.9, 5.75, "baluster", 1.05, S)
    h.dazu("giebelwand", 6, schweif(m, [(2.8, 0.0), (1.95, 0.55, -0.15), (0.0, 2.35, 0.22)]), P, [(m, 1.2, 0.15, 1.35, "auge")], y=10.7, first=(m, 2.2), tiefe=5.0, stein=S, kante=0.2)
    h.dazu("vase", h.bei(6, m, 0.15), 13.0, 1.2, S)
    h.dazu("podest", 6, m - 3.1, m + 3.1, 2.1, 1.85, P, S)
    for a, b in ((m - 3.0, m - 1.0), (m + 3.0, m + 1.0)):
        zug = [h.bei(6, a, 0.0), h.bei(6, a, -2.0), h.bei(6, b, -2.0)]
        h.dazu("bruestung", zug if a < b else zug[::-1], 1.85, "mauer", P)
    h.dazu("treppe", 6, m, 1.8, 1.85, 6, "vor", 2.1, "Sockelstein")
    giebel_ab(h, 10.1)
    return dict(dach=D, giebelstoff=P, kranz_ohne=(6,), kranz_dazu=[(10.7, [h.f(6)[0], h.bei(6, m - 2.8)]), (10.7, [h.bei(6, m + 2.8), h.f(6)[1]])], kranz=dict(stein=S, vor_=0.45))


@V.haus("Preller10", "JVIq", "414_5656")
def pr10(h):
    """Prellerstraße 10. Foto Prellerstraße 10 Dresden 2.JPG von Südosten. ANNAHME: Nordost-, Nordwest- und Südwestseite, Firsthöhe (nach dem Quergiebel)"""
    P, S, H, D, G = "Putz#d1c296", "Stein#dad5c6", "Glatt#3b302b", "Dach#7a4031", "Glatt#6f7a6c"
    A = stil(P, [(2.6, 0.75, 1.9), (6.2, 0.9, 1.85)], sockel=2.2, stein=S, rahmen="Fensterweiss", b=1.1, sockelstoff=P, baender=[(5.75, 0.14, 0.05), (6.25, 0.12, 0.05), (9.3, 0.16, 0.05)])
    h.traufen({(0, 2): 4.8, (3, 4): 10.85}, sonst=10.7)
    ge = {1: dict(dach="gerade")}
    h.rundum(A, {7: [e(2.35)], 9: [e(1.58, je=ge), e(3.78, je=ge)], 11: [e(1.95)], 0: [], 1: [e(2.9, je={1: dict(art="-")})], 2: []})
    for f, xs in ((7, (2.35,)), (9, (1.58, 3.78)), (11, (1.95,))):
        h.dazu("klappladen", f, [(x, 0.96, 3.3, 5.3) for x in xs], G)
    for f, xs in ((7, (0.12, 0.38, 0.64, 0.9, 3.7, 3.96, 4.22, 4.48)), (9, (0.08, 0.3, 4.98, 5.2)), (11, (0.12, 0.38, 0.64, 3.2, 3.46, 3.72))):
        h.dazu("steinfeld", f, [(x, x + 0.06, 2.3, 5.6) for x in xs], "Glatt#b5a67c", 0.05, fern=False)
    L = h.lang(9)
    h.dazu("zwerchhaus", 9, 0.0, L, 10.6, 12.7, [(1.58, 1.0, 10.95, 12.3), (3.78, 1.0, 10.95, 12.3)], "dreieck", 1.5, 6.5, stoff=P, stein=S, rahmen="Fensterweiss", dach=D, ueber=0.7)
    h.dazu("ortgang", 9, dreieck(0.0, L, 1.5), 0.85, 12.72, D, H)
    for f, x in ((7, 2.45), (11, 1.75)):
        h.dazu("zwerchhaus", f, x - 0.6, x + 0.6, 10.6, 12.2, [(x, 0.72, 10.95, 12.0)], "dreieck", 0.7, 3.0, t=0.35, stoff=P, stein=S, rahmen="Fensterweiss", dach=D, ueber=0.4)
    walmdach(h, 9, -4.7, 9.8, 0.6, 10.6, 10.45, 14.2, 0.75, D, H)
    walmdach(h, 9, 0.0, 10.2, 4.5, 11.65, 10.6, 14.0, 0.75, D, H)
    h.dazu("stumpf", feld(h, 9, 4.4, 10.2, 11.5, 15.7), 4.85, 6.3, 1.9, D, D, 0.5, False, H)
    for w in (((10.2, 11.65), (4.4, 11.65)), ((10.2, 10.2), (10.2, 11.65))):
        h.dazu("eckkasten", *punkte(h, 9, *w), 4.7, 10.8, P, [], "Fensterweiss")
    return dict(dach=D, giebelstoff=P, rueckreihen=(2.6, 99.0), grate=False, kranz=False, saum=False, ohnedach=(0, 1, 2), ohnegiebel=(0, 1, 2))


@V.haus("Preller16", "BJON", "414_5656")
def pr16(h):
    """Prellerstraße 16, ehemaliges Waldparkhotel. Foto Prellerstraße 16 Dresden.JPG von Osten. Das LoD2 zieht das Dach über die Terrasse, deshalb hat das Modell eigene Dächer. ANNAHME: Nordwest- und Südwestseite, Maß des Rücksprungs"""
    P, E, S, H, D = "Putz#cdc7bc", "Putz#c4bcad", "Stein#b1a791", "Glatt#3a302a", "Schiefer#66686b"
    A = stil(P, [(1.8, 0.7, 2.5), (6.7, 0.6, 2.5), (11.5, 0.7, 1.6)], sockel=1.7, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff=S, eg=E, baender=[(6.4, 0.28, 0.12), (11.2, 0.2, 0.08), (1.6, 0.2, 0.08)])
    h.traufen({(0, 2): 15.3, (4, 6): 15.3, 3: 14.3})
    h.teile = [b for i, b in enumerate(h.teile) if i != 3]                                    # flacher Vorbau der Terrasse
    h.ohne.append((np.array([4841.1, -259.2]), np.array([4844.9, -263.7])))
    F = (h.f(7)[0], h.f(12)[1])
    L, w0, w1, r = h.lang(F), 6.52, 7.0, 2.6
    rund = {0: dict(form="rund", fh=2.7)}
    paar = lambda x, **k: e(x, je={**rund, **k})                                            # noqa: E731
    h.rundum(A, {**{k: "weg" for k in range(7, 13)}, 0: [paar(x) for x in (1.9, 4.6, 7.3)] + [e(11.2, je={**rund, 1: dict(art="tuer", ab=6.75, bis=9.8, b=1.2, tuerglas=True), 2: dict(art="tuer", ab=11.55, bis=13.9, b=1.1, tuerglas=True)})] + [e(x, gewaende=None) for x in (14.4, 17.0, 19.6)],
                 6: [e(x, gewaende=None) for x in verteile(0.4, h.lang(6) - 0.4, 7)], 3: [e(x, gewaende=None) for x in verteile(0.4, h.lang(3) - 0.4, 6)]})
    kopf = lambda w: e(w / 2, je={0: dict(b=1.5, form="rund", fh=3.0), 1: dict(art="tuer", ab=6.75, bis=10.5, b=1.6, form="rund", tuerglas=True), 2: dict(b=0.95, drilling=True, b2=0.8, form="rund", br=0.35, fh=2.7)})   # noqa: E731
    B, C, G = (F[0], h.bei(F, w0)), (h.bei(F, w0, r), h.bei(F, L - w1, r)), (h.bei(F, L - w1), F[1])
    for q, w in ((B, w0), (G, w1)):
        h.front(*q, {**A, "oben": 15.3, "achsen": [kopf(w)]})
        h.dazu("platte", q, w / 2, 2.6, 6.7, "gitter", 0.95, S)
        h.dazu("platte", q, w / 2, 3.2, 11.5, "gitter", 0.95, S, fern=False)
    h.front(B[1], C[0], {**A, "oben": 15.3, "achsen": []})
    h.front(C[1], G[0], {**A, "oben": 15.3, "achsen": []})
    l = h.lang(C)                                                                            # noqa: E741
    xs = verteile(0.3, l - 0.3, 8)
    tuer = {0: dict(art="tuer", ab=1.9, bis=5.0, b=1.7, form="rund"), 1: dict(art="tuer", ab=6.75, bis=9.8, b=1.2, tuerglas=True), 2: dict(art="tuer", ab=11.55, bis=13.7, b=1.1, tuerglas=True)}
    h.front(*C, {**A, "oben": 14.3, "achsen": [e(x, je=tuer) if i == 4 else paar(x) for i, x in enumerate(xs)]})
    for f, x in ((C, xs[4]), (0, 11.2)):
        h.dazu("platte", f, x, 2.4, 6.7, "gitter", 0.9, S, fern=False)
        h.dazu("platte", f, x, 2.2, 11.5, "gitter", 0.8, S, fern=False)
    for f in (B, G, 0):
        h.dazu("baenderung", f, 2.0, 6.0, 7, 0.05, "Stein#a2977f", 0.012, fern=False)
    # Terrasse mit Freitreppe
    h.dazu("podest", C, 0.0, l, r + 1.0, 1.9, "Sockelstein", S)
    t = r + 0.9
    for a, b in ((0.1, xs[4] - 1.9), (xs[4] + 1.9, l - 0.1)):
        h.dazu("bruestung", [h.bei(C, a, -t), h.bei(C, b, -t)], 1.9, "mauer", S, 0.8)
    h.dazu("treppe", C, xs[4], 3.6, 1.9, 7, "vor", r + 1.0, "Sockelstein")
    # Dächer: zwei höhere Flügel, dazwischen der niedrigere Mittelbau
    T0, T1 = h.lang(6), h.lang(0)
    q = lambda x0, x1, t0, t1: [h.bei(F, x0, t0), h.bei(F, x1, t0), h.bei(F, x1, t1), h.bei(F, x0, t1)]                                  # noqa: E731
    for ring, y, hoch, ein in ((q(0.0, w0, 0.0, T0), 15.3, 1.3, 2.9), (q(L - w1, L, 0.0, T1), 15.3, 1.4, 3.1)):
        h.dazu("stumpf", ring, y, y + hoch, ein, D, D, 1.25, False, H)
        h.dazu("konsolen", ring + ring[:1], y - 0.02, 1.2, H, 1.2)
    h.dazu("stumpf", q(w0 - 3.0, L - w1 + 3.0, r, T1 - h.lang(2)), 14.3, 17.0, 5.6, D, D, 0.8, False, H)
    h.dazu("stumpf", q(L - h.lang(1), L - w1 + 2.0, T1 - 8.0, T1), 15.2, 15.7, 1.5, D, D, 0.6, False, H)
    h.dazu("konsolen", [C[0], C[1]], 14.28, 0.75, H, 1.05)
    return dict(dach=D, giebelstoff=P, ohnedach=(0, 1, 2), kranz=False, saum=False)


@V.haus("Preller17", "AyyJ", "414_5656")
def pr17(h):
    """Prellerstraße 17, Ecke Loschwitzer Straße. Foto Prellerstraße 17 09-2012.jpg von Südwesten. ANNAHME: Nord- und Ostseite, Südfront rechts der Ecke (vom Baum verdeckt), Stuck als schlichte Felder"""
    P, S, W, D = "Putz#c5c7c9", "Stein#cbc7bd", "Glatt#d3d3cf", "Dach#6d463b"
    A = stil(P, [(1.5, 0.95, 2.2), (5.8, 1.1, 2.3)], sockel=1.35, stein=S, rahmen="Fensterweiss", b=1.1, sockelstoff=S, baender=[(5.35, 0.22, 0.09), (1.3, 0.16, 0.06)])
    h.traufen({}, sonst=10.3)
    h.rundum(A, {7: [d(7.7, b=1.05), e(11.4, b=1.25)], 8: [], 9: [d(1.35, b=0.85)], 10: [], 11: [], 12: [], 13: [d(2.3), d(6.4)]})
    h.dazu("steinfeld", 7, [(6.5, 8.9, 5.75, 6.7), (10.7, 12.1, 5.75, 6.7)], W, 0.05)
    for y0, y1 in ((1.4, 5.35), (5.5, 9.95)):
        h.dazu("holzerker", 7, 0.05, 4.9, y0, y1, 1.1, 3, W, 1, 1.05, 0.45)
    h.dazu("steinfeld", 7, [(0.05, 4.9, -0.6, 1.4)], S, 1.05)
    h.dazu("platte", 9, 1.35, 2.6, 5.75, "baluster", 0.8, S)
    h.dazu("zwerchhaus", 9, 0.3, 2.4, 10.3, 12.2, [(0.88, 0.78, 10.7, 12.0), (1.82, 0.78, 10.7, 12.0)], "segment", 0.65, 2.4, stoff=S, stein=S, rahmen="Fensterweiss", dach=D, ueber=0.15)
    for x, n_ in ((5.0, 2), (9.0, 3)):
        b = 0.42 * n_ + 0.18
        h.dazu("zwerchhaus", 7, x - b, x + b, 10.7, 12.1, [(x + (i - (n_ - 1) / 2) * 0.84, 0.7, 11.05, 11.95) for i in range(n_)], "walm", 0.75, 3.0, t=0.6, stoff=W, stein=W, rahmen="Fensterweiss", dach=D, ueber=0.4)
    h.dazu("zwerchhaus", 13, 3.3, 5.3, 10.7, 12.1, [(3.9, 0.7, 11.05, 11.95), (4.7, 0.7, 11.05, 11.95)], "walm", 0.75, 3.0, t=0.6, stoff=W, stein=W, rahmen="Fensterweiss", dach=D, ueber=0.4)
    h.dazu("ueberstand", 0.65, 0.5, W, None, 0.7)
    return dict(dach=D, giebelstoff=P, kranz=False)


@V.haus("Preller25", "HW9J", "414_5656")
def pr25(h):
    """Prellerstraße 25. Foto Prellerstraße 25 10-2012.jpg von Westen. ANNAHME: Nordost- und Südostseite"""
    P, S, H, D = "Putz#ccb679", "Stein#d3cab4", "Glatt#40302a", "Schiefer#4b5057"
    A = stil(P, [(1.7, 1.0, 2.2), (6.3, 1.05, 2.2)], sockel=1.5, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff=S, baender=[(5.9, 0.26, 0.10), (1.45, 0.14, 0.06)])
    h.traufen({(0, 2): 11.7, (21, 22): 11.8, 3: 11.9, 4: 11.9, (5, 7): 10.9, (8, 11): 11.7, (12, 15): 11.9, (16, 18): 10.2, (19, 20): 12.5})
    ge = {0: dict(dach="gerade")}
    h.rundum(A, {6: [e(1.6), e(4.0, je={1: dict(art="tuer", ab=6.35, bis=9.4, b=1.15, tuerglas=True)})], 7: [], 8: [e(2.0, je=ge)], 9: [], 10: [e(1.735, je={0: dict(b=1.0, doppel=True), 1: dict(b=1.0, doppel=True, dach="segment")})], 11: [],
                 12: [e(1.35, je=ge)], 14: [e(2.2, je=ge), e(4.9, je=ge)], 16: [e(1.7, je=ge)], 17: [e(2.5)]})
    h.dazu("eckquader", None, S)
    h.dazu("helm", h.bei(10, 1.735, 1.75), 11.75, [(3.2, 0.0), (2.55, 0.75), (1.35, 3.4), (0.1, 6.5)], 4, 90 - 264, D, True, 1.2)
    h.dazu("gesims", 11.7, 0.3, 0.3, [h.f(9)[0], h.f(9)[1], h.f(10)[1], h.f(11)[1]], H)
    g, m = h.lang(14), h.lang(14) / 2
    G = dreieck(0.1, g - 0.1, 3.7)
    h.dazu("giebelwand", 14, G, P, [(m, 1.7, 0.1, 1.7)], y=11.85, first=(m, 3.7), tiefe=6.0, stein=S, kante=0.0)
    h.dazu("ortgang", 14, G, 1.1, 11.85, D, H, sprengwerk=True)
    h.dazu("platte", 14, m, 3.6, 11.3, "kreuz", 1.0, H)
    q = h.lang(6) / 2
    h.dazu("ortgang", 6, dreieck(0.0, 2 * q, 2.7), 1.0, 10.95, D, H, sprengwerk=True)
    h.dazu("platte", 6, q, 3.0, 10.4, "kreuz", 0.95, H)
    h.dazu("platte", 6, 4.0, 2.4, 6.2, "gitter", 1.0, S)
    for y0, y1 in ((1.6, 5.4), (5.6, 9.6)):
        h.dazu("holzerker", 16, 3.6, 6.4, y0, y1, 0.9, 2, H, 1, 0.95, 0.3, "Fensterweiss")
    h.dazu("bruestung", [h.bei(16, 3.7, 0.0), h.bei(16, 3.7, -0.8), h.bei(16, 6.3, -0.8), h.bei(16, 6.3, 0.0)], 9.6, "kreuz", H, 0.8)
    h.dazu("zwerchhaus", 12, 0.6, 2.4, 12.3, 13.6, [(1.1, 0.65, 12.6, 13.45), (1.9, 0.65, 12.6, 13.45)], "dreieck", 0.8, 3.0, t=0.5, stoff=H, stein=H, rahmen="Fensterweiss", dach=D, ueber=0.45)
    h.dazu("ueberstand", 0.55, 0.6, H, None, 0.8)
    return dict(dach=D, giebelstoff=P, kranz=False, kranz_ohne=(9, 10, 11, 14))


@V.haus("Preller31", "H6CD", "414_5656")
def pr31(h):
    """Prellerstraße 31 (um 1875). Foto Prellerstraße 31 09-2012.jpg von Westen. ANNAHME: Nord-, Ost- und Südseite"""
    P, S, H, D = "Putz#bab4a8", "Stein#ccc7bc", "Glatt#74543f", "Schiefer#5a5c60"
    A = stil(P, [(1.4, 0.9, 2.1), (5.4, 0.95, 1.95)], sockel=1.2, stein=S, rahmen="Glatt#3a3532", b=1.25, sockelstoff=P)
    h.traufen({0: 8.9, 1: 9.4, 2: 9.6, 7: 9.7, (11, 16): 9.3}, sonst=9.5)
    kopf = {0: dict(dach="segment"), 1: dict(dach="dreieck")}
    h.rundum(A, {(3, 5): "weg", 6: [e(2.35, je=kopf), e(6.35, je=kopf)]})
    for k, x, b in ((3, 0.72, 0.75), (4, 1.66, 1.35), (5, 0.7, 0.75)):
        h.front(*h.f(k), {**A, "oben": 5.35, "reihen": A["reihen"][:1], "achsen": [e(x, b=b, je={0: dict(br=0.8, fh=2.2)})]})
    W = (h.f(3)[0], h.f(5)[1])
    m = h.lang(W) / 2
    h.front(*W, {**A, "oben": 9.6, "achsen": [e(m, je={0: dict(art="-"), 1: dict(art="tuer", ab=5.45, bis=8.3, b=1.3, tuerglas=True)})]})
    h.dazu("altan", h.zug(3, 5), 5.4, "docken", H, 0.12, "Sockelstein", (9.2, H, 0.2))
    h.dazu("gesims", 9.2, 0.35, 0.12, h.zug(3, 5), H)
    h.dazu("gesims", 5.35, 0.3, 0.14, h.zug(3, 5), S)
    h.dazu("helm", h.bei(W, m, -0.5), 9.05, [(2.6, 0.0), (1.45, 1.95), (0.08, 4.9)], 8, 90 - 329, D, False, 1.0)
    h.dazu("stumpf", [h.f(3)[0], h.f(4)[0], h.f(5)[0], h.f(5)[1]], 9.3, 9.6, 0.1, D, D, 0.4, False, H)
    h.dazu("ueberstand", 0.85, 0.35, H, None, 0.75)
    return dict(dach=D, giebelstoff=P, grate=False, kranz=False, kranz_ohne=(3, 4, 5))


@V.haus("Preller36", "HZr0", "414_5656")
def pr36(h):
    """Prellerstraße 36, Landhaus im Schweizerstil. Foto 2022113017 Villa Prellerstrasse 36 Zentralperspektive 2022.jpg von Osten. ANNAHME: Nord-, West- und Südseite, Muster der Holzverkleidung vereinfacht"""
    K, S, T, W, B = "Klinker#a5694f", "Stein#c7bb9e", "Glatt#44696a", "Glatt#b4bfc0", "Glatt#39484d"
    A = stil(K, [(3.1, 0.25, 2.9), (7.2, 0.25, 2.4, {"stoff": T})], sockel=2.9, stein=S, rahmen="Fensterweiss", b=1.2, sockelstoff=S, baender=[(6.85, 0.24, 0.10), (2.8, 0.18, 0.08)])
    h.traufen({2: 8.9, (3, 4): 8.9}, sonst=10.35)
    h.rundum(A, {7: [e(2.45)], 9: [e(1.72, b=0.95), e(2.87), e(4.02, b=0.95)], 11: [e(2.45)], 8: [], 10: []})
    h.dazu("eckquader", (7, 9, 10), S, 0.38, 0.52, 0.32, 0.035)
    for y in (3.0, 7.1):
        for f, x, b in ((7, 2.4, 4.3), (9, 2.87, 5.0), (11, 2.5, 4.6)):
            h.dazu("platte", f, x, b, y, "brett", 1.05 if f != 9 else 0.95, W)
            h.dazu("steinfeld", f, [(x + a * b * 0.4 - 0.1, x + a * b * 0.4 + 0.1, y - 0.6, y - 0.1) for a in (-1, 1)], T, 0.7, fern=False)
    felder = [(9, 0.1, 1.0), (9, 4.75, 5.65), (7, 0.3, 1.5), (7, 3.4, 4.6), (11, 0.3, 1.5), (11, 3.4, 4.7)]
    for f, a, b in felder:
        h.dazu("steinfeld", f, [(a, b, 9.3, 9.75), (a, b, 8.35, 8.55)], W, 0.03)
        h.dazu("steinfeld", f, [(a + 0.08 + i * 0.3, a + 0.24 + i * 0.3, 9.42, 9.62) for i in range(int((b - a) / 0.3))], B, 0.045, fern=False)
    L = h.lang(9)
    G = dreieck(-0.05, L + 0.05, 2.45)
    h.dazu("giebelwand", 9, G, T, (), y=10.35, first=(L / 2, 2.45), tiefe=8.0, stein=T, kante=0.0)
    h.dazu("steinfeld", 9, [(L / 2 + i * 0.42 - 0.03, L / 2 + i * 0.42 + 0.03, 10.4, 10.35 + 2.45 * (1 - abs(i) * 0.42 / (L / 2)) - 0.2) for i in range(-5, 6)], B, 0.03, fern=False)
    h.dazu("ortgang", 9, G, 1.1, 10.35, "Schiefer", T)
    h.dazu("ueberstand", 0.85, 0.25, T, None, 0.7)
    return dict(dach="Schiefer", giebelstoff=T, ohnedach=(1,), kranz=False, kranz_ohne=(8, 9, 10))


@V.haus("Preller14", "IOgC", "414_5656")
def pr14(h):
    """Prellerstraße 14. Foto Prellerstraße 14 Dresden.JPG von Süden. ANNAHME: Nordost- und Nordwestseite, hintere Hälfte der Südwestseite, Figurenschmuck am obersten Geschoss fehlt"""
    P, S, D = "Putz#beb8a9", "Stein#c6c0b1", "Dach#a0523a"
    A = stil(P, [(1.9, 1.0, 2.4), (6.9, 1.1, 2.1)], sockel=1.8, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff=P, baender=[(6.2, 0.14, 0.05), (10.7, 0.2, 0.06)])
    h.traufen({(4, 5): 12.2, (6, 7): 5.9, (8, 9): 11.75, (0, 1): 13.5, (10, 15): 13.7, 2: 10.8, 3: 10.8})
    drei = dict(b=1.0, drilling=True, b2=1.0)
    h.rundum(A, {8: "weg", 9: [e(2.6, je={0: drei})], 10: [], 6: [],
                 11: [e(1.65, je={0: dict(art="-"), 1: dict(b=0.95)}), e(2.6, je={0: {**drei, "dach": "segment"}, 1: dict(art="-")}), e(3.55, je={0: dict(art="-"), 1: dict(b=0.95)})], 12: [e(1.6)], 13: [e(2.0)]})
    c = 1.79                                                                # so weit steht der niedrige Anbau an der Westecke vor, erst dahinter beginnt das Obergeschoss
    h.front(h.f(8)[0], h.bei(8, c), {**A, "oben": 5.9, "achsen": []})
    h.dazu("wandfeld", 8, [(0.15, 5.88), (c, 5.88), (c, 6.95)], P)
    h.front(h.bei(8, c), h.f(8)[1], {**A, "oben": 11.75, "achsen": [e(x - c) for x in (2.75, 5.4, 8.6, 11.8)] + [e(15.9 - c, je={0: dict(art="-")})]})
    h.dazu("bug", 8, 14.2, 17.6, 1.1, -0.6, 5.7, {0: (0.85, 2.9, 5.2), 1: (1.1, 2.9, 5.2), 2: (0.85, 2.9, 5.2)}, P, 3, "Blech")
    h.dazu("bug", 11, 0.25, 4.95, 0.65, 10.9, 13.75, {1: (0.78, 12.0, 13.3), 2: (0.78, 12.0, 13.3), 3: (0.78, 12.0, 13.3), 4: (0.78, 12.0, 13.3)}, P, 6, None, (D, 15.0, 1.4))
    h.dazu("zwerchhaus", 9, 1.8, 3.4, 12.2, 13.8, [(2.6, 1.0, 12.5, 13.6)], "segment", 0.4, 3.0, t=0.5, stoff=P, stein=S, rahmen="Fensterweiss", dach=D, ueber=0.15)
    for x in (4.0, 9.0, 15.9):
        h.dazu("zwerchhaus", 8, x - 0.8, x + 0.8, 12.2, 13.8, [(x, 1.0, 12.5, 13.6)], "segment", 0.4, 3.0, t=0.5, stoff=P, stein=S, rahmen="Fensterweiss", dach=D, ueber=0.15, fern=x > 12)
    for o in ((4855.0, -298.0), (4858.5, -300.5)):
        h.dazu("kamin", o, 15.5, 19.6, f=9)
    return dict(dach=D, giebelstoff=P, grate=False, kranz=dict(stein=S, vor_=0.5), kranz_ohne=(11, 6, 7, (h.f(8)[0], h.bei(8, 4.3))), kranz_dazu=[(5.9, [h.f(6)[0], h.f(6)[1], h.f(8)[0], h.bei(8, c)])])


@V.haus("Justinen2", "CB6j", "416_5656")
def ju2(h):
    """Justinenstraße 2 (1895). Foto Justinenstraße 2 09-2012.jpg von Südosten. ANNAHME: Nordost-, Nordwest- und Südwestseite. Die Jahreszahl im Giebel fehlt"""
    P, S, R, W = "Putz#cecbc2", "Stein#b5ac96", "Glatt#74393a", "Glatt#6b463c"
    A = stil(P, [(1.6, 1.0, 1.9), (5.9, 0.5, 1.8)], sockel=1.4, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff=S, baender=[(5.8, 0.22, 0.08)])
    h.traufen({(6, 7): 4.1, (1, 3): 9.9}, sonst=9.4)
    L, m, g = h.lang(10), h.lang(10) / 2, {0: dict(dach="dreieck")}
    rot = {**A, "reihen": [{**A["reihen"][0], "stoff": R, "br": 0.4, "fh": 2.0}], "oben": 4.1, "baender": [], "sockel": 1.2}
    h.rundum(A, {8: "weg", 6: "weg", 7: "weg", 10: [e(1.95, je={0: dict(b=0.62, doppel=True), 1: dict(art="-")}), e(m, je={0: dict(art="-"), 1: dict(b=1.0, drilling=True, b2=0.75, br=-0.2, fh=2.5, dach="dreieck")}), e(L - 1.95, je={0: dict(b=0.62, doppel=True), 1: dict(art="-")})], 12: [e(1.85, je=g)]})
    h.front(*h.f(6), {**rot, "achsen": [e(0.9, b=0.9)]})
    h.front(*h.f(7), {**rot, "achsen": [e(1.2, b=1.3, form="rund"), e(3.2, b=1.3, form="rund")]})
    h.front(h.f(8)[0], h.bei(8, 1.8), {**rot, "achsen": [e(0.9, b=1.4, form="rund")]})
    h.front(h.bei(8, 1.8), h.f(8)[1], {**A, "oben": 9.4, "achsen": [e(2.45, je=g)]})
    h.dazu("gesims", 3.95, 0.3, 0.25, h.zug(6, 7) + [h.bei(8, 1.8)], R)
    h.dazu("platte", 10, m, 4.5, 5.6, "gitter", 0.95, S)
    G = [(0.0, 0.0), (0.0, 2.0), (2.1, 3.5), (2.1, 4.3), (2.5, 4.75), (L - 2.5, 4.75), (L - 2.1, 4.3), (L - 2.1, 3.5), (L, 2.0), (L, 0.0)]
    h.dazu("giebelwand", 10, G, P, [(m - 0.45, 0.75, 0.5, 1.9), (m + 0.45, 0.75, 0.5, 1.9)], y=9.4, first=(m, 3.4), tiefe=6.5, stein=S, kante=0.18, kappe=((0.25, 2.1, "kugel"), (L - 0.25, 2.1, "kugel")))
    h.dazu("steinfeld", 10, [(m - 1.15, m + 1.15, 11.4, 11.6), (2.2, L - 2.2, 12.9, 13.05), (2.45, L - 2.45, 13.2, 13.9), (0.0, 0.5, 9.7, 11.4), (L - 0.5, L, 9.7, 11.4)], S, 0.08)
    h.dazu("gesims", 9.35, 0.4, 0.3, h.zug(9, 11), S)
    h.dazu("eckquader", (10, 11, 13), S)
    for f, a, b in ((8, 3.7, 6.0), (12, 0.15, 2.45)):
        h.dazu("zwerchhaus", f, a, b, 9.9, 11.1, [(a + 0.62, 0.8, 10.15, 10.95), (b - 0.62, 0.8, 10.15, 10.95)], "pult", 0.2, 3.0, t=0.55, stoff=W, stein=W, rahmen=W, dach="Blech", ueber=0.2)
    h.dazu("stumpf", feld(h, 10, -6.2, -4.0, 0.55, 5.0), 4.2, 4.65, 0.9, "Blech", "Blech", 0.25, False, R)
    h.dazu("stumpf", feld(h, 10, -1.8, 3.7, 9.0, 13.7), 9.95, 11.6, 1.9, "Schiefer", "Schiefer", 0.4, False, S)
    return dict(dach="Schiefer", giebelstoff=P, grate=False, ohnedach=(0, 2), ohnegiebel=(0, 2), kranz_ohne=(8, 9, 10, 11), kranz_dazu=[(9.4, [h.bei(8, 1.8), h.f(8)[1]])], kranz=dict(stein=S, vor_=0.45))


@V.haus("Justinen5", ("Fi05", "FH6p"), "416_5656")
def ju5(h):
    """Justinenstraße 5 und 7, Doppelvilla (um 1895). Foto Justinenstraße 5-7 09-2012.jpg von Westen. ANNAHME: Nordost-, Südost- und Südwestseite, Erdgeschoss (hinter Büschen)"""
    K, S, D = "Klinker#8a4a3b", "Stein#bdb292", "Schiefer#50565e"
    A = stil(K, [(1.5, 0.9, 2.0), (5.6, 1.0, 1.9)], sockel=1.4, stein=S, rahmen="Fensterdunkel", b=1.2, sockelstoff=S, baender=[(5.05, 0.4, 0.10), (8.35, 0.35, 0.08)])
    h.traufen({(3, 4): 9.4, (5, 15): 9.2, (16, 18): 4.9, (19, 20): 9.2, (21, 25): 5.3, 26: 9.2, (27, 33): 4.4, (34, 35): 8.7, (0, 2): 8.7})
    gi = {0: dict(dach="dreieck")}
    h.rundum(A, {5: [], 6: [], 7: [e(0.92, b=1.15, je=gi)], 8: [], 9: [e(1.9), e(5.56), e(9.2)], 10: [], 11: [e(1.02, b=1.2, je=gi)], 12: [], 13: []})
    for i, j, o, xs in ((20, 26, 9.2, (0.5,)), (15, 19, 9.2, (0.5,)), (26, 34, 8.7, (0.28, 0.72))):   # Wände über den eingeschossigen Vorbauten
        O = (h.f(i)[1], h.f(j)[0])
        h.front(*O, {**A, "oben": o, "achsen": [e(math.dist(*O) * x, je={0: AUS}) for x in xs]})
    h.dazu("eckquader", (5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16), S)
    h.dazu("steinfeld", 9, [(x + a, x + a + 0.26, y, y + 0.36) for x in (1.9, 5.56, 9.2) for a in (-0.96, 0.70) for y in (2.45, 3.3, 4.1, 6.65, 7.5, 8.2)], S, 0.05, fern=False)
    for o in ((5037.85, -49.65), (5027.15, -39.0)):
        h.dazu("turm", o, 2.3, 11.5, seiten=8, nach=315, y0=9.2, kragen=0.05, reihen=[(9.75, 1.05, 0.95)], helm=[(1.18, 0.0), (1.06, 0.10), (1.0, 0.32), (0.80, 0.58), (0.45, 0.78), (0.34, 0.82)], helmstoff=D, stoff=K, stein=S, rahmen="Fensterdunkel", spitze=0.0, sockel=False)
        h.dazu("turm", o, 0.78, 14.9, seiten=8, nach=315, y0=13.3, kragen=0.05, reihen=[(13.6, 1.0, 0.36, "rund")], helm=[(1.35, 0.0), (1.1, 0.35), (0.6, 0.85), (0.1, 1.25)], helmstoff=D, stoff=S, stein=S, spitze=0.9, sockel=False, fern=False)
        h.dazu("knauf", o, 13.2, 2.8, S)
    return dict(dach=D, giebelstoff=K, grate=False, kranz=dict(stein=S, vor_=0.5), kranz_ohne=(20,))


@V.haus("Naumann3", "BCry", "416_5656")
def na3(h):
    """Naumannstraße 3, Villa Marienlust. Foto Naumannstraße 3 Villa Dresden.jpg von Südwesten. ANNAHME: Nordwest-, Südost- und Nordostseite, Reliefs als schlichte Kartuschen"""
    P, S, D, L, Q = "Putz#96897a", "Stein#a89a82", "Dach#9c4f3b", "Glatt#573a2c", "Stein#cbbd97"
    A = stil(P, [(0.0, 0.65, 1.35), (3.0, 0.6, 2.35), (7.3, 0.7, 1.4)], sockel=0.3, stein=S, rahmen="Fensterweiss", b=1.1, sockelstoff=S)
    h.traufen({(4, 14): 10.1, 0: 7.7, (18, 19): 7.7}, sonst=7.4)
    ru = {1: dict(form="rund")}
    h.teile = [b for i, b in enumerate(h.teile) if i != 1]                                    # zerstückeltes Dach des Vorbaus, unten neu
    h.ohne.append((np.asarray(h.f(3)[0]), np.asarray(h.f(15)[1])))
    tuer = {0: dict(art="tuer", ab=0.3, bis=2.45, b=1.5), 1: dict(form="rund")}
    h.rundum(A, {3: [e(2.95, je=ru), e(6.7, je=ru)], 15: [e(1.3, je=ru), e(5.05, je=ru)], 4: [], 5: [], 6: [], 7: [], 8: [e(0.84, b=0.95, je=ru)], 9: [], 10: [e(1.03, b=0.95, je=tuer)], 11: [], 12: [e(1.39, b=0.95, je=ru)], 13: [], 14: []})
    for f, w in ((3, ((2.95, 1.1), (6.7, 1.1))), (15, ((1.3, 1.1), (5.05, 1.1))), (8, ((0.84, 0.72),)), (10, ((1.03, 0.86),)), (12, ((1.39, 0.95),))):
        h.dazu("klappladen", f, [(x, b, 3.6, 5.75) for x, b in w], L)
    for f, x in ((8, 0.84), (10, 1.03), (12, 1.39)):
        h.dazu("steinfeld", f, [(x - 0.62, x + 0.62, 6.45, 7.05), (x - 0.4, x + 0.4, 6.3, 7.2)], Q, 0.05)
    h.dazu("steinfeld", 10, [(-0.7, 2.8, 2.6, 2.85)], S, 1.7)
    h.dazu("podest", 10, -3.6, 5.7, 2.4, 0.3, "Sockelstein")
    for f, xs in ((3, (2.95, 6.7)), (15, (1.3, 5.05)), (2, (3.0, 7.35, 11.7)), (16, (3.0, 7.35, 11.7))):
        for x in xs:
            h.dazu("zwerchhaus", f, x - 0.8, x + 0.8, 7.75, 9.55, [(x, 1.15, 8.0, 9.35)], "walm", 0.45, 2.6, t=-0.55, stoff=D, stein="Fensterweiss", rahmen="Fensterweiss", dach=D, ueber=0.2)
    for f, x in ((3, 6.9), (15, 1.2)):
        h.dazu("fledermaus", f, x, 3.0, 2.6, 11.65, 0.75, 0.55, D, "Fensterweiss", 0.5)
    Z, o = ringe(h.zug(4, 14), -0.45), h.bei(10, 1.03, 4.2)                                    # Zeltdach über dem gerundeten Vorbau
    h.dazu("dachstueck", [((*map(float, a), 10.12), (*map(float, b), 10.12), (*map(float, o), 12.6)) for a, b in zip(Z, Z[1:])])
    h.dazu("knauf", h.bei(10, 1.03, 9.8), 14.75, 1.5, "Sandstein")
    return dict(dach=D, mansardstoff=D, giebelstoff=D, grate=False, kranz=dict(stein=S, vor_=0.5), kranz_ohne=tuple(range(1, 18)), kranz_dazu=[(10.1, h.zug(4, 14)), (7.4, h.zug(1, 3)), (7.4, h.zug(15, 17))])


@V.haus("Alemannen6", "E6XB", "414_5656")
def al6(h):
    """Alemannenstraße 6 (um 1875). Foto Alemannenstraße 6 10-2012.jpg von Südosten. ANNAHME: Nord-, West- und Südseite, Erdgeschoss der Mitte (hinter Büschen)"""
    P, S, D = "Putz#cbcdce", "Stein#bab4a5", "Schiefer#464b52"
    A = stil(P, [(1.3, 0.9, 2.7), (6.0, 1.2, 2.5)], sockel=1.1, stein=S, rahmen="Fensterdunkel", b=1.25, sockelstoff=S, baender=[(5.65, 0.3, 0.10)])
    h.traufen({}, sonst=11.2)
    ge, m = {0: dict(dach="gerade"), 1: dict(dach="gerade")}, h.lang(9) / 2
    bo = {0: dict(form="rund", b=1.15, br=0.6, fh=2.9), 1: dict(form="rund", b=1.15)}
    h.rundum(A, {7: [e(2.1, je=ge)], 8: [], 9: [e(m - 0.95, je=bo), e(m + 0.95, je=bo)], 10: [], 11: [e(2.4, je=ge)], 2: [e(2.0)], 4: [e(2.25, je=ge)], 6: [e(2.25, je=ge)]})
    for y0, y1 in ((1.3, 5.1), (6.1, 10.0)):
        h.dazu("steinfeld", 9, [(a, a + 0.36, y0, y1) for a in (m - 2.0, m - 0.18, m + 1.64)], S, 0.14)
        h.dazu("steinfeld", 9, [(m - 2.15, m + 2.15, y1, y1 + 0.32)], S, 0.26)
    h.dazu("segmentgiebel", 9, m, 4.3, 5.42, 0.6, 0.26, S)
    h.dazu("stumpf", [k[0] for k in h.kanten], 11.3, 13.4, 1.05, D, "Blech", 0.5)
    h.dazu("zwerchhaus", 9, m - 1.35, m + 1.35, 11.3, 12.8, [(m - 0.62, 0.85, 11.6, 12.65), (m + 0.62, 0.85, 11.6, 12.65)], "segment", 0.55, 2.0, t=0.05, stoff=S, stein=S, rahmen="Fensterdunkel", dach="Blech", ueber=0.15)
    for f, x in ((7, 2.1), (11, 2.4), (4, 2.25), (6, 2.25), (1, 4.0), (1, 11.0)):
        h.dazu("zwerchhaus", f, x - 0.65, x + 0.65, 11.3, 12.6, [(x, 0.8, 11.6, 12.5)], "segment", 0.35, 1.8, t=0.05, stoff=S, stein=S, rahmen="Fensterdunkel", dach="Blech", ueber=0.12)
    return dict(dach=D, giebelstoff=P, ohnedach=(0,), grate=False, saum=False, kranz=dict(stein=S, vor_=0.5))


@V.haus("Schillerplatz10", ("F0Nf", "BomQ"), "416_5656")
def sp10(h):
    """Schillerplatz 10, Giebelhaus mit eingeschossigem Anbau (2. Hälfte 18. Jahrhundert). Fotos Schillerplatz 10 03-2013.jpg (Giebel) und DD-Schillerplatz-10.jpg (Giebel und Nordostseite). Schriften und Tafeln fehlen.
    ANNAHME: Südwest- und Südostseite, hinteres Ende des Anbaus, Lage des Schornsteins"""
    P, S, H, L, D = "Putz#d9b564", "Stein#dcd6c9", "Glatt#6e2c20", "Glatt#94402a", "Dach#9a5138"
    A = stil(P, [(0.35, 1.0, 1.5), (3.7, 1.05, 1.75)], sockel=0.9, stein=S, rahmen=H, b=0.8, sockelstoff="Stein#b5a887")
    g, m, T, q, E = h.lang(0), h.lang(0) / 2, 7.55, h.lang(3) - 11.62, 3.7
    tuer = dict(art="tuer", ab=0.35, bis=2.85, b=0.85, tuerglas=True, tuer=H)
    flach = {**A, "reihen": A["reihen"][:1], "oben": 4.0}
    haupt = {**A, "oben": T, "baender": [(3.5, 0.2, 0.10)]}
    h.rundum(A, {0: dict(oben=T, achsen=[e(2.0), e(m, je={0: tuer}), e(g - 2.0)], baender=[(3.5, 0.2, 0.10)]), 1: "weg", 2: dict(achsen=[e(2.4, je={1: dict(art="-")}), e(6.4, je={1: dict(art="-")})], oben=4.0, reihen=A["reihen"][:1]), 3: "weg"})
    h.ohne.clear()
    og = {0: dict(art="-")}
    h.front(h.bei(3, 0.0), h.bei(3, q), {**flach, "achsen": [e(1.4), e(3.6, je={0: dict(art="tuer", ab=0.2, bis=2.5, b=1.1, tuer=H)}), e(6.0), e(7.8)]})
    h.front(h.bei(3, q), h.f(3)[1], {**haupt, "achsen": [e(1.2, je={0: tuer, 1: dict(art="-")}), e(1.8, je=og), e(4.45), e(7.5), e(10.2)]})
    h.front(h.f(1)[0], h.bei(1, 11.65), {**haupt, "achsen": [e(5.8, je=og)]})
    h.front(h.bei(1, 11.65), h.f(1)[1], {**flach, "achsen": [e(4.6)]})
    laden = lambda xs: [(x, 0.8, 1.32, 2.88) for x in xs]                                       # noqa: E731
    h.dazu("klappladen", 0, laden((2.0, g - 2.0)), L)
    h.dazu("klappladen", 3, laden((1.4, 6.0, 7.8, q + 4.45, q + 7.5, q + 10.2)), L)
    # Giebel mit Schopfwalm, flachem Bogenfeld und Drillingsfenster
    f = (12.04 - T) / m
    k = 10.65
    w = (12.04 - k) / f
    U = [(0.0, T), (m - w, k), (m + w, k), (g, T)]
    h.dazu("giebelwand", 0, [(0.15, 0.0), (m - w, k - T - 0.15), (m + w, k - T - 0.15), (g - 0.15, 0.0)], P, [(m + i * 0.72, b, 1.2, 2.2) for i, b in ((-1, 0.42), (0, 0.6), (1, 0.42))], y=T, stein=S, kante=0.0)
    h.dazu("blendbogen", 0, m - 3.0, m + 3.0, 4.62, 7.15, 2.95, U, P, 0.10)
    h.dazu("ortgang", 0, [(x, y - T) for x, y in U], 0.28, T - 0.11, D, S, brett=0.32)
    h.dazu("steinfeld", 0, [(m - 3.1, m + 3.1, 4.58, 4.70), (m - 1.2, m + 1.2, 8.42, 8.54)], S, 0.13)
    h.dazu("steinfeld", 0, [(m + x - 0.06, m + x + 0.06, 8.28, 8.42) for x in (-1.05, -0.36, 0.36, 1.05)], S, 0.10, fern=False)
    for a, b in ((0.0, m - 3.0), (m + 3.0, g)):
        h.dazu("gesims", 7.13, 0.42, 0.28, [h.bei(0, a), h.bei(0, b)], S)
    fuss = lambda x, tief, y: (*h.bei(0, x, tief), y)                                             # noqa: E731
    h.dazu("dachstueck", [(fuss(m + i * w, -0.28, k), fuss(m + i * w, 0.02, k), fuss(m, (12.04 - k) / 1.2, 12.04)) for i in (-1, 1)])
    # Mauer zwischen dem Haus und Nr. 12
    h.dazu("mauer", 0, g, g + 0.95, 0.35, E, P, S)
    # Dachaufbauten: stehende Gauben mit roten Ziegelwangen
    for x, b, fe in ((q + 9.7, 1.05, 1), (q + 6.2, 1.95, 2), (q + 2.7, 1.05, 1)):
        h.dazu("zwerchhaus", 3, x - b / 2, x + b / 2, 7.9, 9.6, [(x + (i - (fe - 1) / 2) * 0.82, 0.72, 8.3, 9.45) for i in range(fe)], "walm", 0.75, 2.6, t=0.7, stoff=D, stein="Glatt#4a332b", rahmen=H, dach=D, ueber=0.18)
    h.dazu("zwerchhaus", 3, 6.6, 7.7, 4.5, 6.0, [(7.15, 0.75, 4.8, 5.85)], "walm", 0.7, 2.4, t=0.8, stoff=D, stein="Glatt#4a332b", rahmen=H, dach=D, ueber=0.18)
    h.dazu("kamin", h.bei(1, 4.6, 1.5), 8.0, 12.9, 0.9, 0.65, f=1)
    h.dazu("pult", 3, q + 0.45, q + 1.95, 0.9, 2.95, 3.2, 0.05, "Blech")
    return dict(dach=D, giebelstoff=P, rueckwand=P, grate=True, walm=[(0, k, 1.2, m - w, m + w, 12.04)], kranz=dict(stein=S, vor_=0.32, hoch=0.42), kranz_ohne=(0,), tuer=[(0, m, 0.0)], teiltraufe={0: 4.02, 1: T})


@V.haus("Mendelssohn34", "HrM1", "414_5656")
def me34(h):
    """Mendelssohnallee 34, Villa Rothermundt (1896-1897), heute Musikgymnasium. Fotos Mendelssohnallee 34 Dresden 2020-09 1.jpg (Straße und Nordostseite), Mendelssohnallee 34 Dresden Villa Rothermund.JPG (Garten von Süden),
    20060421016DR Dresden-Blasewitz Villa Rothermundt.jpg (Straßenfront), 20060421040DR Dresden-Blasewitz Villa Rothermundt.jpg (Gartenseite), 20060421045DR Dresden-Blasewitz Villa Rothermundt.jpg (Terrassentür).
    Das LoD2 kennt weder den Turm noch die offene Vorhalle, Baukörper und Dächer sind deshalb aus den Fotos auf dem Grundriss vermessen. ANNAHME: Südostseite des Nordostflügels. Bauplastik als schlichte Flächen"""
    P, S, H, D, W = "Putz#dcc48e", "Stein#a89c82", "Glatt#33241f", "Dach#a3503f", "Glatt#5a2a26"
    N0, U_, V_ = np.array([4608.8, -117.8]), np.array([-0.7558, 0.6548]), np.array([0.6548, 0.7558])
    O = lambda u, v_: tuple(N0 + U_ * u + V_ * v_)                                              # noqa: E731,E741  u längs der Straßenfront von Nordost nach Südwest, v_ in die Tiefe
    h.traufen({(0, 25): 11.6, 1: 14.2, 2: 14.2, (3, 7): 6.4, (9, 12): 6.9, (14, 17): 8.1, (23, 24): 7.0})
    h.teile = []
    eg, og, dg = (2.0, 0.9, 2.4), (6.5, 0.92, 2.5), (11.0, 0.9, 2.0)
    A = stil(P, [eg, og], sockel=1.9, stein=S, rahmen=H, b=1.0, sockelstoff=P, baender=[(1.88, 0.22, 0.10)])
    B = {**A, "reihen": A["reihen"][:1]}
    aus = {"art": "-"}
    rund = dict(form="rund", b=0.85)
    f = lambda a, b, oben, achsen, stil_=A, **k: (h.front(O(*a), O(*b), {**stil_, "oben": oben, "achsen": achsen, **k}), (O(*a), O(*b)))[1]   # noqa: E731
    keller = lambda q, xs, y=0.15: h.dazu("kellerfenster", q, xs, y, S)                            # noqa: E731
    # Straßenfront: hoher Giebelbau, daneben der niedrigere Teil mit Erker
    g = f((2.55, -1.0), (8.72, -1.0), 14.2, [e(1.85), e(4.43)])
    gs = f((2.55, 5.6), (2.55, -1.0), 14.8, [])
    f((8.72, -1.0), (8.72, -0.9), 14.2, [])
    f((8.72, -0.9), (8.72, 5.9), 14.8, [])
    c = f((8.72, -0.9), (16.0, -0.9), 11.7, [e(2.0, je={0: aus, 1: dict(art="tuer", ab=6.55, bis=9.5, b=1.0, tuerglas=True, tuer=H)}), e(5.6)])
    f((16.0, -0.9), (16.0, 5.9), 11.7, [])
    m = 3.085
    G = schweif(m, [(m, 0.0), (m, 0.85), (2.75, 0.95), (1.5, 2.35, -0.2), (1.42, 2.75), (0.7, 3.5, 0.18), (0.0, 3.6)])
    h.dazu("giebelwand", g, G, P, (), y=14.2, stein=S, kante=0.16, kappe=((0.1, 0.95, "kugel"), (6.07, 0.95, "kugel")))
    h.dazu("giebelwand", g, [(m - 0.62, 0.0), (m - 0.62, 0.95), (m - 0.85, 1.0), (m, 1.95), (m + 0.85, 1.0), (m + 0.62, 0.95), (m + 0.62, 0.0)], S, (), y=17.7, stein=S, kante=0.10, kappe=((m, 1.95, "kugel"),))
    for x in (m - 0.62, m + 0.62):
        h.dazu("fenster", g, x, 0.85, 12.15, 13.9, S, H)
    h.dazu("ovalfenster", g, m, 15.6, 0.62, S, H)
    for q, L in ((g, 6.17), (gs, 5.4)):
        h.dazu("steinfeld", q, [(0.12, L - 0.12, 10.65, 11.95)], "Putz#d2b67c", 0.05)
        h.dazu("steinfeld", q, [(0.12, L - 0.12, y, y + 0.09) for y in (10.6, 11.92)], "Putz#dcc48e", 0.09, fern=False)
    keller(g, (1.85, 4.43))
    # Vorhalle in der Ecke
    vo = (O(2.55, 5.6), O(2.55, 0.0))
    h.dazu("arkade", vo, 0.0, 5.6, 2.0, 6.1, 2.95, 2, True, P, S, None, None, None, P, 0.32, 0.2, 1, fern=False)
    for w in ((O(-0.4, 5.6), O(-0.4, 0.0)), (O(-0.4, 0.0), O(2.55, 0.0))):
        h.dazu("stufe", (2,), "eckkasten", *w, -0.5, 6.1, P, [], H)
    h.dazu("stumpf", [O(-0.4, 5.6), O(2.55, 5.6), O(2.55, 0.0), O(-0.4, 0.0)][::-1], 6.12, 7.4, 1.15, "Dach#5b4a45", "Dach#5b4a45", 0.35, False, S)
    h.dazu("treppe", vo, 4.25, 2.1, 2.0, 9, "vor", 2.95, "Stein#8f897c", False, fern=False)
    h.dazu("bruestung", [O(-0.25, 5.4), O(-0.25, 2.9)], 2.0, "mauer", S, 0.85, fern=False)
    h.dazu("stufe", (0,), "bruestung", [O(0.0, 0.15), O(2.5, 0.15)], 2.0, "mauer", S, 0.85)
    # Nordostflügel mit dem zweiten Giebel
    f((0.0, 5.6), (2.55, 5.6), 11.45, [])
    x = lambda w: 21.82 - w                                                                       # noqa: E731
    gross = dict(b=0.95, form="rund")
    n_ = f((0.0, 21.82), (0.0, 5.6), 11.45, [e(x(18.6), je={0: dict(b=0.8, form="rund", br=0.7, fh=2.5), 1: aus}), e(x(16.4), je={0: dict(b=0.8, form="rund", br=0.7, fh=2.5), 1: aus}), e(x(12.1), je={0: dict(b=0.7, br=0.7, fh=1.75), 1: aus}),
                                         e(x(13.1), je={0: aus, 1: dict(b=0.5, br=2.0, fh=1.3)}), e(x(7.55), je={0: dict(**gross, br=0.85, fh=2.3), 1: dict(**gross, br=0.9, fh=2.6)}), e(x(9.9), je={0: dict(art="tuer", ab=-0.35, bis=1.65, b=1.0, tuer=H), 1: aus})])
    keller(n_, (x(18.6), x(16.4)), -0.05)
    a = x(10.55)
    G2 = schweif(a, [(4.6, 0.0), (4.6, 0.75), (4.2, 0.85), (2.25, 2.9, -0.16), (2.05, 3.6), (1.6, 4.7, 0.06), (0.75, 5.9, 0.16), (0.0, 6.15, 0.05)])
    h.dazu("giebelwand", n_, G2, P, (), y=11.4, stein=S, kante=0.16, kappe=((a - 4.4, 0.85, "kugel"), (a + 4.4, 0.85, "kugel"), (a, 6.15, "kugel")))
    for i in (-0.6, 0.6):
        h.dazu("fenster", n_, a + i, 0.8, 11.95, 14.1, S, H)
    h.dazu("ovalfenster", n_, a, 16.0, 0.55, S, H)
    h.dazu("platte", n_, a, 3.1, 11.75, "steindocken", 0.75, S, fern=False)
    # niedriger Anbau mit Altan
    f((0.0, 24.74), (0.0, 21.82), 7.0, [], B)
    an = f((4.75, 24.74), (0.0, 24.74), 7.0, [e(2.6, je={0: dict(b=1.15, form="rund", br=0.65, fh=2.25)})], B)
    f((4.75, 21.82), (4.75, 24.74), 7.0, [], B)
    keller(an, (2.6,), 0.0)
    zu = [O(4.75, 21.82), O(4.75, 24.74), O(0.0, 24.74), O(0.0, 21.82)]
    h.dazu("stufe", (0,), "dockenaltan", zu, 7.0, S)
    for w in zip(zu, zu[1:]):
        h.dazu("stufe", (1,), "eckkasten", *w, 7.0, 7.95, S, [], H)
    h.dazu("stufe", (1, 2), "dachflaeche", zu, 7.0, "Sockelstein")
    f((8.72, 21.82), (0.0, 21.82), 11.45, [e(2.0), e(6.2, je={0: aus})])
    # Erker an der Straße
    for k in range(3, 8):
        L = h.lang(k)
        h.front(*h.f(k), {**B, "oben": 6.3, "achsen": [e(L / 2, b=min(L - 0.35, 1.15), br=0.9, fh=2.3)] if k in (4, 5, 6) else []})
    keller(5, (h.lang(5) / 2,))
    h.dazu("altan", h.zug(3, 7), 6.4, "mauer", S, 0.2, fern=False)
    h.dazu("stufe", (2,), "dachflaeche", h.zug(3, 7), 6.4, "Sockelstein")
    h.dazu("gesims", 5.6, 0.25, 0.12, h.zug(3, 7), S, fern=False)
    # Gartensaal im Westen: niedrig, Blendbögen, Glasdach
    h.front(O(16.0, -0.7), h.f(8)[1], {**B, "oben": 6.9, "achsen": []})
    h.dazu("blendnische", (O(16.0, -0.7), h.f(8)[1]), [(x_, 2.0, 2.6, 5.6) for x_ in (1.9, 5.2)], S)
    for k in range(9, 13):
        L = h.lang(k)
        h.front(*h.f(k), {**B, "oben": 6.9, "achsen": [e(L / 2, b=1.1, form="rund", br=0.8, fh=2.9)] if k in (9, 11) else []})
    h.dazu("blendnische", 10, [(h.lang(10) / 2, 1.5, 2.6, 5.6)], S)
    pa = [O(16.0, -0.7), h.f(9)[0], h.f(10)[0], h.f(11)[0], h.f(12)[0], h.f(12)[1], O(21.27, 5.9), O(16.0, 5.9)]
    h.dazu("dachflaeche", pa, 6.95, "Blech")
    h.dazu("gesims", 6.6, 0.4, 0.3, pa[:6], S, fern=False)
    h.dazu("stumpf", [h.bei(9, 0.35, 0.5), h.bei(10, 0.35, 0.5), h.bei(11, 0.35, 0.5), O(22.6, 5.0), O(19.0, 5.0), O(19.0, 0.2)], 7.15, 8.0, 1.5, "GlasHaus", "GlasHaus", 0.0, False, "Blech")
    # Südwestfront: Giebel mit Schopfwalm, Terrassentür
    f((16.0, 5.9), (21.27, 5.9), 11.9, [])
    s_ = f((21.27, 5.9), (21.27, 14.3), 11.9, [e(2.1, je={0: aus}), e(6.1, je={0: aus}), *[e(w, je={0: dict(b=0.95, form="rund", fh=2.2), 1: aus}) for w in (2.1, 4.1, 6.1)]])
    f((21.27, 14.3), (21.27, 26.6), 11.65, [e(2.85, je={0: dict(art="tuer", ab=2.0, bis=4.9, b=1.15, tuerglas=True, tuer=H, dach="dreieck"), 1: dict(b=0.95, doppel=True)}), e(1.2, je={0: dict(b=0.8), 1: aus}), e(4.5, je={0: dict(b=0.8), 1: aus}), e(8.6, je={0: aus, 1: dict(br=2.2, fh=1.7)})])
    keller(s_, (2.1, 4.1, 6.1))
    G3 = [(0.0, 0.0), (0.0, 0.05), (2.75, 3.66), (6.1, 3.66), (8.4, 0.75), (8.4, 0.0)]
    h.dazu("giebelwand", s_, G3, P, (), y=11.9, stein=S, kante=0.10)
    for i in range(4):
        h.dazu("fenster", s_, 4.2 + (i - 1.5) * 0.95, 0.68, 11.0, 12.9, S, H)
    h.dazu("platte", s_, 4.2, 4.0, 10.85, "steindocken", 0.7, S, fern=False)
    h.dazu("stufe", (0,), "ovalfenster", s_, 4.2, 14.35, 0.75, "Putz#d2b67c", None)
    h.dazu("podest", (O(21.27, 14.3), O(21.27, 19.95)), 1.6, 5.6, 1.7, 2.0, S, S, fern=False)
    h.dazu("treppe", (O(21.27, 14.3), O(21.27, 19.95)), 1.6, 1.7, 2.0, 9, "links", 0.0, "Stein#8f897c", fern=False)
    # Terrassenbau mit großen Bogenfenstern
    saal = {**B, "reihen": [dict(y=2.0, stoff=P, br=1.2, fh=3.2)], "baender": [(1.88, 0.24, 0.12), (3.0, 0.14, 0.05)]}
    te = [((21.27, 19.95), (27.1, 19.95), [e(2.9, b=1.4, form="rund")]), ((27.1, 19.95), (27.1, 28.9), [e(w, b=1.5, form="rund") for w in (2.1, 4.5, 6.9)]), ((27.1, 28.9), (16.85, 28.9), [e(w, b=b, form="rund") for w, b in ((1.75, 2.0), (4.5, 2.0), (8.2, 1.75))]), ((16.85, 28.9), (16.85, 26.6), [])]
    for p_, q_, ax in te:
        w = f(p_, q_, 8.1, ax, saal)
        keller(w, [z["x"] for z in ax])
    zu = [O(21.27, 19.95), O(27.1, 19.95), O(27.1, 28.9), O(16.85, 28.9), O(16.85, 26.6)]
    h.dazu("stufe", (0,), "dockenaltan", zu, 8.1, S, 0.3)
    for w in zip(zu, zu[1:]):
        h.dazu("stufe", (1,), "eckkasten", *w, 8.1, 9.05, S, [], H)
    h.dazu("stufe", (1, 2), "dachflaeche", [*zu, O(21.27, 26.6)], 8.1, "Sockelstein")
    f((21.27, 26.6), (13.62, 26.6), 11.65, [e(2.4, je={0: aus, 1: dict(br=2.2, fh=1.7)}), e(5.4, je={0: aus, 1: dict(art="tuer", ab=8.15, bis=10.6, b=1.0, tuerglas=True, tuer=H)})])
    # Turm
    lo = lambda L, k: [e(L / 2 + (i - (k - 1) / 2) * 1.05, je={0: aus, 1: aus, 2: dict(b=0.78, form="rund")}) for i in range(k)]                    # noqa: E731
    T = {**A, "reihen": [*A["reihen"], dict(y=17.0, stoff=P, br=0.55, fh=1.7)]}
    ecken = [(13.62, 21.82), (13.62, 27.13), (8.69, 27.13), (8.69, 21.82), (13.62, 21.82)]
    zug = [O(*w) for w in ecken]
    for i, (p_, q_) in enumerate(zip(ecken, ecken[1:])):
        L = math.dist(p_, q_)
        ax = lo(L, 3 if i % 2 == 0 else 2)
        if i == 1:
            ax += [e(L / 2 - 0.05, je={0: dict(art="tuer", ab=0.55, bis=3.4, b=1.2, form="rund", tuer="Glatt#6a2a22"), 1: dict(b=0.42, drilling=True, b2=0.42, br=-1.2, fh=2.1), 2: aus})]
        w = f(p_, q_, 20.1, ax, T)
        h.dazu("steinfeld", w, [(L * 0.5 + d_ - 0.09, L * 0.5 + d_ + 0.09, y, y + 2.0) for d_, y in ((1.35, 12.6), (-0.3, 9.6))], "Glatt#23262a", 0.012, fern=False)
        h.dazu("steinfeld", w, [(L / 2 - 1.7, L / 2 + 1.7, 16.95, 17.5)], S, 0.10, fern=False)
    h.dazu("gesims", 16.2, 0.75, 0.35, zug, S)
    h.dazu("gesims", 19.75, 0.4, 0.3, zug, S, fern=False)
    h.dazu("konsolen", zug, 16.35, 0.36, S, 0.55, 0.5, 0.2, fern=False)
    h.dazu("stumpf", zug[:4], 20.1, 25.7, 2.3, D, D, 0.5, False, H)
    h.dazu("zwerchhaus", (zug[1], zug[2]), 1.75, 3.2, 21.2, 22.7, [(2.47, 0.8, 21.4, 22.6, "rund")], "dreieck", 0.6, 1.6, t=0.35, stoff=W, stein=W, rahmen=H, dach=D, ueber=0.3)
    # Dächer
    R = lambda u0, u1, v0, v1: [O(u0, v0), O(u1, v0), O(u1, v1), O(u0, v1)]                        # noqa: E731
    h.dazu("sattel", [O(2.55, 10.4), O(2.55, -0.85), O(8.72, -0.85), O(8.72, 10.4)], 14.85, 17.25, 0.35, 0.0, D, S)
    d3 = lambda *w: (*O(*w[:2]), w[2])                                                             # noqa: E731
    F1, F2, s1, s2 = d3(0.02, 10.35, 17.2), d3(20.2, 10.35, 17.2), d3(21.5, 8.6, 15.65), d3(21.5, 12.1, 15.65)
    a1, a2, b1, b2 = d3(0.02, 5.4, 11.5), d3(21.5, 5.4, 11.5), d3(0.02, 15.3, 11.5), d3(21.5, 15.3, 11.5)
    h.dazu("dachplatten", [(a1, a2, s1, F2, F1), (b2, b1, F1, F2, s2), (s1, s2, F2)], unten=False)
    h.dazu("dachplatten", [(d3(8.72, -1.5, 11.4), d3(16.6, -1.5, 11.4), d3(11.9, 4.9, 16.6), d3(8.72, 4.9, 16.6)), (d3(16.6, -1.5, 11.4), d3(16.6, 11.3, 11.4), d3(11.9, 4.9, 16.6)), (d3(16.6, 11.3, 11.4), d3(8.72, 11.3, 11.4), d3(8.72, 4.9, 16.6), d3(11.9, 4.9, 16.6))], None, H)
    h.dazu("dachplatten", [(d3(22.4, 14.35, 11.2), d3(22.4, 27.75, 11.2), d3(15.0, 20.4, 15.6), d3(15.0, 11.4, 15.6)), (d3(22.4, 27.75, 11.2), d3(13.62, 27.75, 11.2), d3(13.62, 20.4, 15.6), d3(15.0, 20.4, 15.6)), (d3(8.7, 11.4, 11.9), d3(15.0, 11.4, 15.6), d3(15.0, 20.4, 15.6), d3(8.7, 26.0, 11.9))], None, H)
    h.dazu("dachplatten", [(d3(-0.35, 15.35, 11.4), d3(-0.35, 22.17, 11.4), d3(4.36, 17.4, 15.2), d3(4.36, 12.1, 15.2)), (d3(-0.35, 22.17, 11.4), d3(9.07, 22.17, 11.4), d3(4.36, 17.4, 15.2)), (d3(9.07, 22.17, 11.4), d3(9.07, 15.35, 11.4), d3(4.36, 12.1, 15.2), d3(4.36, 17.4, 15.2))], None, S)
    h.dazu("konsolen", [O(21.27, 14.4), O(21.27, 26.6), O(13.7, 26.6)], 11.22, 1.0, H, 0.9, fern=False)
    gb = dict(stoff=W, stein=W, rahmen=H, dach=D, ueber=0.4)
    h.dazu("zwerchhaus", c, 2.2, 4.6, 12.4, 14.2, [(3.4, 1.9, 12.7, 14.0)], "dreieck", 1.2, 4.0, t=0.7, **gb)
    h.dazu("zwerchhaus", (O(21.27, 14.3), O(21.27, 26.6)), 4.2, 6.4, 11.9, 13.5, [(5.3, 1.5, 12.1, 13.6, "rund")], "dreieck", 1.0, 4.0, t=0.7, **gb)
    h.dazu("zwerchhaus", (O(21.27, 26.6), O(13.62, 26.6)), 3.4, 5.5, 11.9, 13.4, [(4.45, 1.4, 12.1, 13.5, "rund")], "dreieck", 0.9, 4.0, t=0.7, **gb)
    h.dazu("kamin", O(15.2, 20.5), 15.0, 18.7, 1.0, 0.75, f=2)
    h.dazu("gesims", 14.45, 0.4, 0.28, [O(2.55, 5.6), O(2.55, -1.0)], S, fern=False)
    h.dazu("gesims", 11.1, 0.4, 0.25, [O(0.0, 21.82), O(0.0, 15.2)], S, fern=False)
    h.dazu("gesims", 11.1, 0.4, 0.25, [O(0.0, 5.95), O(0.0, 5.6), O(2.55, 5.6)], S, fern=False)
    return dict(dach=D, giebelstoff=P, rueckwand=P, grate=False, kranz=False, saum=False, tuer=[(vo, 4.25, -2.95)])


def hinten(h, f, n, von=0.6, **k):
    """Gleichmäßige schlichte Achsen einer Rückseite (ANNAHME)"""
    return [e(x, gewaende=None, **k) for x in verteile(von, h.lang(f) - von, n)]


@V.haus("Huebler4", "DbFS", "416_5656")
def hue4(h):
    """Hüblerstraße 4, Geschäftshaus mit Turmerker unter dunkler Blechhaube. Fotos Hüblerstraße 4 Dresden 2020-04-28 .jpg und Hüblerstraße 4 Dresden 2020-04-28 2.jpg von Süden und Westen. ANNAHME: Hofseite. Ohne Schriftzüge"""
    P, S, H, D, B = "Putz#d3dad8", "Stein#e2ddd0", "Glatt#33302e", "Dach#a85c42", "Glatt#3a3833"
    A = stil(P, [(0.0, 0.5, 3.0), (4.6, 0.75, 2.05), (7.9, 0.75, 2.05)], sockel=0.35, stein=S, rahmen=H, b=1.5, sockelstoff=S, eg=S, baender=[(4.15, 0.3, 0.14)])
    h.traufen({(0, 9): 14.6})
    h.rundum(A, {**{k: "weg" for k in range(4, 9)}, 0: hinten(h, 0, 3), 1: [], 2: hinten(h, 2, 3), 3: [], 9: []})
    F = (h.f(4)[0], h.f(8)[1])
    w = lambda x, b, l=None: e(x, b=b, je={0: dict(art="laden", ab=0.35, bis=3.7, b=l) if l else dict(art="-")})                       # noqa: E731
    h.front(*F, {**A, "oben": 11.0, "achsen": [w(1.75, 2.1), w(4.75, 1.5), e(3.2, je={0: dict(art="laden", ab=0.35, bis=3.7, b=4.6), 1: dict(art="-"), 2: dict(art="-")}), e(8.95, je={0: dict(art="tuer", ab=0.1, bis=3.2, b=2.2, tuerglas=True, tuer=H), 1: dict(art="-"), 2: dict(art="-")}),
                                                 w(13.0, 1.5), w(16.0, 2.1), e(14.6, je={0: dict(art="laden", ab=0.35, bis=3.7, b=4.4), 1: dict(art="-"), 2: dict(art="-")})]})
    h.dazu("baenderung", F, 0.5, 4.0, 9, 0.04, "Stein#b9b4a8", 0.012, frei=((0.8, 5.6), (7.7, 10.2), (12.3, 16.9)))
    for x0, x1 in ((3.35, 3.7), (14.35, 14.7)):
        h.dazu("steinfeld", F, [(x0, x1, 4.7, 10.7)], S, 0.05, fern=False)
    a, b = 6.6, 11.3
    for y0, y1 in ((4.35, 7.7), (7.7, 11.0), (11.0, 14.5)):
        h.dazu("holzerker", F, a, b, y0, y1, 1.9, 2, P, 1, 0.55, 0.45, H, 0.5, "Blech")
    h.dazu("holzerker", F, a + 0.35, b - 0.35, 4.0, 4.36, 1.5, 0, P, 0)
    T = [h.bei(F, a, 2.8), h.bei(F, a, -1.9), h.bei(F, b, -1.9), h.bei(F, b, 2.8)]
    h.front(T[0], h.bei(F, a), {**A, "oben": 14.5, "achsen": []})
    h.front(h.bei(F, b), T[3], {**A, "oben": 14.5, "achsen": []})
    h.dazu("stumpf", T, 14.5, 17.4, 0.75, B, B, 0.3, False, B)
    h.dazu("stumpf", ringe(T, 0.85), 17.4, 18.3, 0.95, B, B, 0.0, False, B)
    h.dazu("knauf", h.bei(F, (a + b) / 2, 0.45), 18.2, 1.4)
    for x, tt in ((a + 1.25, -1.35), (b - 1.25, -1.35)):
        h.dazu("zwerchhaus", F, x - 0.45, x + 0.45, 14.9, 16.0, [(x, 0.6, 15.0, 16.1, "rund")], "segment", 0.4, 1.0, t=tt, stoff=B, stein=B, rahmen=H, dach=B, ueber=0.08, fern=False)
    for x0, x1 in ((0.0, a), (b, 17.93)):
        z = [h.bei(F, x0), h.bei(F, min(x1, h.lang(F)))]
        h.dazu("mansarde", z, 11.15, 14.65, 0.4, D)
        h.dazu("gesims", 10.85, 0.32, 0.4, z, H)
    h.dazu("gesims", 14.3, 0.3, 0.3, h.zug(0, 2), H)
    for x in (1.7, 4.8, 13.0, 16.1):
        h.dazu("zwerchhaus", F, x - 0.75, x + 0.75, 11.6, 13.2, [(x, 1.2, 11.8, 13.05)], "pult", 0.35, 1.6, t=-0.52, stoff=B, stein=B, rahmen=H, dach=B, ueber=0.1)
    return dict(dach=D, giebelstoff=P, grate=False, saum=False, ohnedach=(1,), kranz=False, tuer=[(F, 8.95, 0.0)])


@V.haus("Huebler6", "JRYq", "416_5656")
def hue6(h):
    """Hüblerstraße 6, Geschäftshaus mit Klinkerstreifen, verglaster Ladenzone über zwei Geschosse und Glasaufbauten. Fotos Hüblerstraße 6 Dresden 2020-04-28 2.jpg und Hüblerstraße 6 Dresden 2021-01-21.jpg. Das LoD2 führt nur die unteren
    6 m, das Haus hat fünf Geschosse. ANNAHME: Hofseite, Tiefe des Hauptbaus nach dem Luftbild. Ohne Schriftzüge"""
    P, K, H = "Putz#dcd8ca", "Klinker#a4554a", "Glatt#3a3b3d"
    A = stil(P, [(0.0, 0.2, 3.0), (3.4, 0.1, 2.5), (6.3, 0.3, 2.35), (9.4, 0.3, 2.35), (12.5, 0.3, 2.35)], sockel=0.2, stein=P, rahmen=H, b=1.2, sockelstoff=P)
    h.traufen({(0, 11): 6.1})
    F, L, T = (h.f(6)[0], h.f(10)[1]), 0.0, 10.2
    L = h.lang(F)
    h.teile = []
    aus = {"art": "-"}
    glas = lambda x, b, oben=False: e(x, je={0: dict(art="laden", ab=0.25, bis=3.15, b=b), 1: dict(art="laden", ab=3.45, bis=6.0, b=b, form="segment"), 2: aus, 3: aus, 4: dict(art="laden", ab=12.75, bis=15.3, b=b) if oben else aus})   # noqa: E731
    f = lambda x, **k: e(x, je={0: aus, 1: aus, **k.pop("je", {})}, **k)                         # noqa: E731
    ax, feld = [], []
    for m in (lambda x: x, lambda x: L - x):
        ax += [glas(m(2.3), 3.7, True), glas(m(6.15), 2.9, True), glas(m(9.6), 2.5), f(m(2.3), je={4: aus}), f(m(6.15), je={4: aus}), f(m(9.75))]
        feld += [tuple(sorted((m(a), m(b)))) + ({2: K, 3: K, 4: K},) for a, b in ((8.25, 11.6),)]
    ax += [e(L / 2 - 1.1, je={0: dict(art="tuer", ab=0.1, bis=2.6, b=1.3, tuerglas=False, tuer="Holztuer"), **{i: aus for i in (1, 2, 3, 4)}}), e(L / 2, je={**{i: aus for i in (0, 1, 2, 3)}, 4: dict(art="laden", ab=13.0, bis=15.0, b=3.2)})]
    feld.sort(key=lambda w: w[0])
    alle, x = [], 0.0
    for a, b, w in feld:
        alle += [(x, a, {}), (a, b, w)]
        x = b
    h.front(*F, {**A, "oben": 15.75, "achsen": ax, "felder": [w for w in alle + [(x, L, {})] if w[1] - w[0] > 0.02]})
    for y0, y1 in ((3.3, 6.5), (6.5, 9.5), (9.5, 12.6)):
        h.dazu("holzerker", F, L / 2 - 2.45, L / 2 + 2.45, y0, y1, 0.65, 1, P, 0, 1.0, 0.6, H, 1.85, P)
    h.dazu("bruestung", [h.bei(F, L / 2 - 2.3, -0.5), h.bei(F, L / 2 + 2.3, -0.5)], 12.6, "gitter")
    h.dazu("steinfeld", F, [(m(a), m(b), 6.3, 12.5) for m, a, b in ((lambda x: x, 0.35, 1.55), (lambda x: x, 3.05, 4.25), (lambda x: L - x, 1.55, 0.35), (lambda x: L - x, 4.25, 3.05))], K, 0.04)
    for m in (2.3, L - 2.3):
        h.dazu("platte", F, m, 4.3, 6.35, "gitter", 1.15, P)
    for a, b in ((0.35, 7.75), (L - 7.75, L - 0.35)):
        h.dazu("steinfeld", F, [(a, b, 12.55, 12.75), (a, b, 15.3, 15.55), (a + 3.85, a + 4.15, 12.75, 15.3)], H, 0.12)
        h.dazu("steinfeld", F, [(a, b, 6.05, 6.25), (a, b, 3.18, 3.42)], H, 0.10)
    q = lambda x, z: h.bei(F, x, z)                                                                # noqa: E731
    h.front(q(0.0, T), F[0], {**A, "oben": 15.75, "achsen": []})
    h.front(F[1], q(L - 0.01, T), {**A, "oben": 15.75, "achsen": []})
    ruck = (q(L - 0.01, T), q(0.0, T))
    h.front(*ruck, {**A, "oben": 15.75, "achsen": [e(x, gewaende=None, je={0: aus, 1: aus}) for x in verteile(0.5, L - 0.5, 8)]})
    hof = [q(L - 0.01, T)] + h.zug(0, 4)[:-1] + [q(0.0, T)]
    for a, b in zip(hof, hof[1:]):
        if math.dist(a, b) > 0.3:
            h.front(a, b, {**A, "reihen": A["reihen"][:1], "oben": 6.1, "achsen": []})
    h.dazu("dachflaeche", hof, 6.1, "Putz#8d8a80")
    h.dazu("dachflaeche", [F[0], F[1], q(L - 0.01, T), q(0.0, T)], 15.45, "Blech")
    h.dazu("gesims", 15.6, 0.2, 0.06, [q(0.0, T), F[0], F[1], q(L - 0.01, T), q(0.0, T)], H, fern=False)
    return dict(dach="Blech", giebelstoff=P, grate=False, kranz=False, saum=False, tuer=[(F, L / 2 - 1.1, 0.0)])


@V.haus("Huebler8", ("FjdN", "00Pg"), "416_5656")
def hue8(h):
    """Hüblerstraße 8 und Loschwitzer Straße 52, Einkaufszentrum am Schillerplatz: Plattenverkleidung in Beige und Rosé, Lochfenster zur Straße, Ladenzone, Glasfront zum Vorplatz. Fotos Dresden, Hüblerstraße 8, 17.6.2.40-090807.jpg von Süden,
    Hüblerstraße 6 Dresden 2020-04-28 2.jpg, Dresden, Loschwitzer Straße 52, SchillerGalerie, 17.6.2.40-090743.jpg und 2017-06-02 Loschwitzer Straße, Dresden.jpg. An der Loschwitzer Straße drei Geschosse in Abschnitten von rund 12,5 m mit
    dunklen Fugen, darüber ein Fensterband unter dem weit überstehenden Dach, in der Mitte der gläserne Eingangsturm, am Westende braune Platten. Das LoD2 führt die Straßenseite mit 17,1 m, das ist die Höhe des Saalbaus dahinter.
    ANNAHME: Hofseiten geschlossen, Teilung der Ladenzone, Lage des Saalbaus. Ohne Schriftzüge"""
    P, G, H = "Putz#cfae98", "Putz#8f7d72", "Glatt#3d4043"
    A = stil(P, [(0.0, 0.3, 3.5), (4.6, 0.9, 1.7), (8.0, 0.9, 1.7)], sockel=0.25, stein="Stein#d8d0c4", rahmen=H, b=1.1, sockelstoff="Stein#a9a69e", eg="Putz#c9c3b8")
    aus = {"art": "-"}
    lad = lambda x, b, bis=3.9: e(x, je={0: dict(art="laden", ab=0.3, bis=bis, b=b), 1: aus, 2: aus, 3: aus})                            # noqa: E731
    f = lambda x: e(x, gewaende=None, je={0: aus, 3: aus})                                            # noqa: E731
    hoch = {**A, "fernje": 3, "reihen": A["reihen"] + [dict(y=11.9, stoff="Putz#94604f")], "baender": [(11.6, 0.3, 0.12), (4.2, 0.3, 0.12)]}
    h.traufen({(0, 8): 14.8, (9, 10): 14.8, 11: 11.96, (12, 15): 14.5, 16: 11.96, (17, 26): 14.8})
    h.rundum(A, {**{k: [] for k in (8, 9, 10, 13, 15, *range(18, 27))}, **{k: "weg" for k in (*range(0, 8), 11, 12, 14, 16, 17)}})
    h.front(*h.f(17), {**A, "oben": 11.96, "achsen": []})
    # Loschwitzer Straße und Westseite
    nord = {**A, "reihen": A["reihen"] + [dict(y=12.0, stoff=H)], "oben": 14.5, "baender": [(4.2, 0.3, 0.12), (7.95, 0.12, 0.05), (11.7, 0.3, 0.12)]}
    gl = lambda x, b, r_, ab, bis: e(x, je={**{i: aus for i in range(4)}, r_: dict(art="laden", ab=ab, bis=bis, b=b)})                   # noqa: E731
    band = lambda L_: [{**gl(L_ * (i + 0.5) / n, L_ / n - 0.25, 3, 12.35, 14.2), "fernlos": True} for n in (round(L_ / 4.2),) for i in range(n)]              # noqa: E731
    fw = lambda x, b=1.45: e(x, b=b, gewaende=None, je={0: aus, 3: aus})                             # noqa: E731
    platten = lambda x, b: [gl(x, b, 1, 5.3, 7.7), gl(x, b, 2, 8.8, 11.2)]                           # noqa: E731
    teil = lambda x, w, n: [lad(x + w * (i + 0.5) / 3, w / 3 - 0.75) for i in range(3)] + [fw(x + w * (i + 0.5) / n) for i in range(n)]    # noqa: E731
    fugen = []
    for f_, s_, n_ in ((0, 1, 4), (1, 3, 4), (6, 3, 4)):
        L_ = h.lang(f_)
        w = L_ / s_ if f_ < 6 else (L_ - 12.8) / 3
        ax = [a for i in range(s_) for a in teil(i * w, w, n_)] + band(L_)
        if f_ == 6:
            ax += [lad(L_ - 10.4, 3.7), lad(L_ - 6.3, 3.7), lad(L_ - 2.2, 3.7)] + [a for x, b in ((10.9, 1.2), (8.6, 1.2), (6.3, 1.2), (2.4, 3.2)) for a in platten(L_ - x, b)]
        h.front(*h.f(f_), {**nord, "fernje": 3, "achsen": ax, "felder": [(0.0, L_, {})] if f_ < 6 else [(0.0, L_ - 12.8, {}), (L_ - 12.8, L_, {1: G, 2: G})]})
        fugen += [(f_, i * w) for i in range(1, s_ + (f_ == 6))]
    L_ = h.lang(7)
    h.front(*h.f(7), {**nord, "fernje": 3, "felder": [(0.0, 13.2, {1: G, 2: G}), (13.2, L_, {})], "achsen": [lad(x, 3.6) for x in (2.3, 6.4, 10.5, 15.4, 19.4, 23.4, 27.4, 31.4)] + band(L_) + [a for x, b in ((2.4, 3.2), (5.5, 1.2), (7.7, 1.2), (10.7, 2.8)) for a in platten(x, b)] +
                      [fw(15.0 + i * 2.85) for i in range(7)]})
    fugen += [(7, 13.2), (1, 0.16)]
    for f_, x in fugen:
        h.dazu("steinfeld", f_, [(x - 0.16, x + 0.16, 0.0, 12.0)], H, 0.13)
    for f_ in (2, 3, 5):
        h.front(*h.f(f_), {**nord, "reihen": [dict(y=0.0, stoff=H)], "baender": [], "oben": 15.0, "achsen": []})
    h.front(*h.f(4), {**nord, "reihen": [dict(y=0.0, stoff=H, br=0.3, fh=3.5), *[{**r_, "stoff": H} for r_ in A["reihen"][1:]]], "baender": [], "oben": 15.0,
                      "achsen": [e(h.lang(4) / 2, je={0: dict(art="tuer", ab=0.1, bis=3.4, b=2.6, tuerglas=True, tuer=H), 1: dict(art="laden", ab=4.5, bis=8.9, b=3.3), 2: dict(art="laden", ab=9.2, bis=14.4, b=3.3)})]})
    h.dazu("steinfeld", 4, [(0.1, h.lang(4) - 0.1, 3.6, 4.2)], "Glatt#24262a", 0.5)
    for zug in (h.zug(0, 1), h.zug(6, 7)):
        h.dazu("gesims", 14.5, 0.3, 1.2, zug, "Putz#8d8a80")
    h.dazu("saeulen", 6, (h.lang(6) - 8.35, h.lang(6) - 4.25), -0.12, 0.0, 4.2, 0.24, "Putz#dcdacf")
    h.dazu("saeulen", 7, (0.1, 4.35, 8.45, 12.55), -0.12, 0.0, 4.2, 0.24, "Putz#dcdacf")
    # Dach in Höhe der Traufe, dahinter der Saalbau; an der Hüblerstraße liegt das oberste Geschoss 2,5 m zurück
    GR, KI, WE, GE = "Putz#5b4f43", "Putz#98948a", "Glatt#c9c9c4", "Blech#aab0b6"
    h.dazu("dachflaeche", h.teile[2]["rings"][0][::-1], 14.8, KI)
    k_ = lambda s, t: (5234.9 + 0.4061 * s + 0.9138 * t, -86.7 + 0.9138 * s - 0.4061 * t)              # noqa: E731
    h.dazu("stumpf", [k_(4, -0.4), k_(44, -0.4), k_(44, 16), k_(4, 16)], 14.8, 17.1, 0.25, "Putz#8d8a80", GR, 0.0)
    # Dachaufbauten nach dem Luftbild (längs der Halle, quer dazu, Höhen): begrünte Felder, Technikstreifen mit Glasband und sechs Lüftungsgeräten, Hof der Kühlgeräte, Lichtkuppeln und Attiken
    K8 = (k_(0, 0), k_(10, 0))
    h.dazu("kisten", K8, [(8.0, 25.0, -44.5, -1.2, 15.2, 15.62, KI), (15.4, 17.9, -44.0, -2.5, 15.6, 16.4, "Glatt#6f8588")] + [(s_, s_ + 3.1, t_, t_ + 9.6, 15.6, 17.5, GE) for s_ in (10.4, 20.3) for t_ in (-41.5, -27.0, -12.5)] +
           [(-11.5, -11.2, -23.5, -14.5, 14.6, 16.9, WE), (-4.3, -4.0, -23.5, -14.5, 14.6, 16.9, WE), (-11.5, -4.0, -23.8, -23.5, 14.6, 16.9, WE), (-11.5, -4.0, -14.5, -14.2, 14.6, 16.9, WE)])
    h.dazu("kisten", K8, [(s_ - 0.8, s_ + 0.8, t_ - 0.8, t_ + 0.8, y_, y_ + 0.5, WE) for s_, t_, y_ in ((29.5, -9.0, 15.2), (28.5, -18.5, 15.2), (31.5, -18.0, 15.2), (33.5, -25.0, 15.2), (39.5, -38.0, 15.2), (9.0, 3.8, 17.05), (29.5, 11.0, 17.05),
           (39.0, 6.0, 17.05), (-7.0, -9.0, 14.7), (-5.5, -5.0, 14.7))] + [(3.7, 44.3, -0.7, -0.3, 16.8, 17.45, WE), (3.7, 44.3, 15.9, 16.3, 16.8, 17.45, WE), (3.7, 4.1, -0.3, 15.9, 16.8, 17.45, WE), (43.9, 44.3, -0.3, 15.9, 16.8, 17.45, WE), (-10.4, -7.8, -21.8, -16.5, 14.6, 16.4, GE)], fern=False)
    h.front((5253.9, -44.0), (5273.1, -52.6), {**A, "reihen": [dict(y=0.0, stoff="Putz#94604f")], "oben": 14.8, "baender": [], "achsen": []})
    v_ = (h.f(11)[0], h.f(11)[1])
    L = h.lang(11)
    h.front(*v_, {**A, "reihen": [A["reihen"][0], dict(y=4.6, stoff=G)], "oben": 11.96, "achsen": [lad(2.6 + i * 4.82, 4.0) for i in range(11)] + [e(2.6 + i * 4.82, je={0: aus, 1: dict(art="laden", ab=4.9, bis=10.6, b=4.6)}) for i in range(8)] +
                  [e(43.6, je={0: aus, 1: dict(art="laden", ab=6.0, bis=9.6, b=4.4)})], "baender": [(4.2, 0.35, 0.25), (10.9, 1.0, 0.08)]})
    h.dazu("baenderung", 11, 5.0, 10.8, 5, 0.06, "Stein#d8d0c4", 0.02, frei=((-1.0, 38.7), (41.3, 45.9)), fern=False)
    A12 = {**hoch, "oben": 14.5}
    # Der Streifen hinter der Glasfront endet bei 11,96 m, das oberste Geschoss beginnt erst dahinter
    h.front(*h.f(12), {**A12, "oben": 11.96, "baender": [(11.6, 0.3, 0.12), (4.2, 0.3, 0.12)], "achsen": [e(2.6, je={0: aus, 1: dict(art="laden", ab=6.0, bis=9.6, b=3.6), 2: aus, 3: aus})] + [lad(2.7 + i * 5.03, 4.2) for i in range(7)] + [f(x) for i in range(10) for x in (6.6 + i * 2.95, 7.9 + i * 2.95) if x < 35.2]})
    h.front(*h.f(14), {**A12, "reihen": [dict(y=0.0, stoff=H, br=0.3, fh=3.5), *hoch["reihen"][1:]], "achsen": [e(1.92, je={0: dict(art="tuer", ab=0.75, bis=3.6, b=2.4, tuerglas=True, tuer=H), 1: dict(art="laden", ab=4.7, bis=11.2, b=3.0), 2: aus, 3: aus})]})
    c = 14.5
    h.front(h.f(16)[0], h.bei(16, c), {**A12, "achsen": [lad(x, 4.0) for x in (2.6, 7.3, 11.9)] + [f(x) for x in (1.6, 2.9, 4.6, 5.9, 7.6, 8.9, 10.6, 11.9, 13.5)]})
    h.front(h.bei(16, c), h.f(16)[1], {**hoch, "reihen": A["reihen"], "oben": 11.96, "achsen": [lad(x - c, 3.7) for x in (17.0, 21.2, 25.3)] + [f(x - c) for x in (16.0, 17.3, 19.0, 20.3, 22.0, 23.3, 25.0, 26.3)] + [e(17.2, je={0: dict(art="laden", ab=0.35, bis=4.1, b=5.4), 1: aus, 2: aus})]})
    h.dazu("baenderung", 16, 4.8, 11.4, 7, 0.10, "Stein#d8d0c4", 0.02, frei=((-1.0, 28.0),), fern=False)
    for f_, x0, x1, y1, stoff in ((12, 3.45, h.lang(12), 14.5, "Putz#94604f"), (11, 0.0, 3.74, 14.8, P), (17, 2.43, h.lang(17), 14.8, P)):
        h.dazu("wandfeld", f_, [(x0, 11.95), (x1, 11.95), (x1, y1), (x0, y1)], stoff)
    h.dazu("gesims", 14.25, 0.25, 0.10, [h.bei(12, 3.45), h.f(12)[1]], H, fern=False)
    return dict(dach=GR, giebelstoff=P, rueckwand="Putz#94604f", teiltraufe={2: 14.8}, ohnedach=(2,), ohnegiebel=(2,), grate=False, kranz=False, saum=False, tuer=[(14, 1.92, 0.0), (4, 1.93, 0.0)])


@V.haus("Huebler11", "EPPM", "416_5656")
def hue11(h):
    """Hüblerstraße 5 bis 11, Geschäftshaus mit Lamellenfeldern zwischen weißen Putzflächen. Foto Dresden, Hüblerstraße 11, 17.6.2.40-090808.jpg von Westen. Das LoD2 führt nur den Sockelbau mit 4,6 m, die Zeile an der Straße
    hat drei Geschosse darüber. ANNAHME: Hofseite, Tiefe der Zeile nach dem Luftbild. Ohne Schriftzüge"""
    P, H, L_, LA = "Putz#d6d3cb", "Glatt#3c3d40", "Glatt#7a4a39", "Glatt#b67a5f"
    A = stil(P, [(0.0, 0.3, 3.6), (4.7, 0.75, 1.9), (8.0, 0.75, 1.9), (11.3, 0.75, 1.9)], sockel=0.25, stein=P, rahmen=H, b=1.0, sockelstoff="Stein#a9a69e")
    h.traufen({(0, 4): 4.6})
    aus = {"art": "-"}
    unten = {**A, "reihen": A["reihen"][:1], "oben": 4.6}
    T, T1 = 13.5, 19.0
    L = h.lang(0)
    nur = lambda x, b: e(x, je={0: dict(art="laden", ab=0.3, bis=3.85, b=b), 1: aus, 2: aus, 3: aus})   # noqa: E731
    h.rundum(unten, {0: "weg", 1: "weg", 2: [e(x, b=1.4) for x in verteile(0.5, h.lang(2) - 0.5, 5)], 3: [], 4: []})
    q = lambda x, z: h.bei(0, x, z)                                                                # noqa: E731
    ax = [nur(2.2 + i * 4.1, 3.6) for i in range(3)] + [nur(16.0, 3.2), nur(19.9, 3.2), nur(23.7, 3.2), nur(27.4, 3.2)] + [nur(32.7, 3.8), nur(36.95, 3.8), nur(41.35, 3.7), nur(44.25, 1.6)]
    ax += [e(x, doppel=True, b=0.95, je={0: aus}) for x in (16.0, 19.9, 23.7, 27.4)] + [e(4.0, b=1.3, je={0: aus, 2: aus}), e(9.5, b=1.3, je={0: aus, 1: aus, 3: aus}), e(32.4, b=1.3, je={0: aus, 2: aus, 3: aus}), e(35.4, b=1.3, je={0: aus, 2: aus, 3: aus}), e(33.2, b=1.3, je={0: aus, 1: aus, 3: aus}), e(37.7, b=1.3, je={0: aus, 1: aus, 2: aus})]
    for a, b, w in ((0.0, 12.9, L_), (12.9, 30.5, P), (30.5, 39.2, L_), (39.2, L, P)):             # je Feld eine Front, sonst laufen die Spuren unter den Fenstern im falschen Ton
        h.front(h.bei(0, a), h.bei(0, b), {**A, "oben": 15.0, "achsen": [{**x, "x": x["x"] - a} for x in ax if a < x["x"] < b], "reihen": [{**r_, "stoff": w if i else P} for i, r_ in enumerate(A["reihen"])]})
    fe = lambda *w: [(x - 0.8, x + 0.8, 5.35 + 3.3 * (g - 1), 7.45 + 3.3 * (g - 1)) for x, g in w]  # noqa: E731
    h.dazu("lamellen", 0, 0.05, 12.7, 4.85, 14.6, LA, fe((4.0, 1), (4.0, 3), (9.5, 2)), ton_fern="Glatt#a46d55")
    h.dazu("lamellen", 0, 30.7, 39.15, 4.85, 14.6, LA, fe((32.4, 1), (35.4, 1), (33.2, 2), (37.7, 3)), ton_fern="Glatt#a46d55")
    h.dazu("klappladen", 0, [(4.0, 1.3, 5.45, 7.35), (33.2, 1.3, 8.75, 10.65), (37.7, 1.3, 12.05, 13.95), (9.5, 1.3, 8.75, 10.65)], LA, fern=False)
    for x in (13.4, 30.0):
        v_ = vorsprung(h, 0, x - 0.65, x + 0.65, 0.45, {**A, "oben": 16.0})
        h.front(*v_, {**A, "oben": 16.0, "achsen": [e(0.65, b=0.7, je={0: aus})]})
        h.dazu("dachflaeche", [v_[0], v_[1], q(x + 0.65, 1.2), q(x - 0.65, 1.2)], 16.0, "Blech")
        h.front(q(x + 0.65, 1.2), q(x - 0.65, 1.2), {**A, "reihen": A["reihen"][:1], "oben": 16.0, "achsen": []})
    h.dazu("steinfeld", 0, [(0.2, 12.6, 3.95, 4.5), (14.3, 29.2, 3.95, 4.5)], H, 0.10)
    h.dazu("steinfeld", 0, [(30.8, L - 0.1, 3.95, 4.5)], "Glatt#4f8f90", 0.10)
    h.dazu("gesims", 14.75, 0.3, 0.12, [h.f(0)[0], h.f(0)[1], h.bei(1, T1)], "Blech")
    # Schmalseite und Hof
    s_ = (h.f(1)[0], h.bei(1, T1))
    h.front(*s_, {**A, "oben": 15.0, "achsen": [nur(1.5, 2.2), e(2.6, b=1.0, je={0: aus}), e(6.6, b=2.2, je={0: aus}), e(10.6, b=1.0, je={0: aus}), e(13.4, b=1.0, je={0: aus}), e(16.6, b=1.0, je={0: aus})]})
    h.front(h.bei(1, T1), h.f(1)[1], {**unten, "achsen": []})
    h.dazu("klappladen", s_, [(x, 1.0, y, y + 1.9) for x, y in ((2.6, 12.05), (2.6, 5.45), (10.6, 8.75), (13.4, 5.45), (13.4, 12.05))], L_, fern=False)
    h.dazu("platte", s_, 6.6, 3.6, 11.3, "gitter", 1.3, P)
    h.dazu("platte", s_, 10.8, 2.4, 8.0, "gitter", 0.9, P, fern=False)
    I = [q(0.0, T), q(L - 12.0, T), q(L - 12.0, T1), h.bei(1, T1)]                                   # noqa: E741
    for a, b, n_ in ((I[3], I[2], 3), (I[2], I[1], 1), (I[1], I[0], 8)):
        h.front(a, b, {**A, "oben": 15.0, "achsen": [e(x, b=1.6, je={0: aus}) for x in verteile(0.4, math.dist(a, b) - 0.4, n_)]})
        if n_ > 1:
            h.dazu("bruestung", [h.bei((a, b), 0.3, -1.5), h.bei((a, b), math.dist(a, b) - 0.3, -1.5)], 8.0, "mauer", P, 0.9, fern=False)
            h.dazu("dachflaeche", [h.bei((a, b), 0.3, -1.5), h.bei((a, b), math.dist(a, b) - 0.3, -1.5), h.bei((a, b), math.dist(a, b) - 0.3, 0.0), h.bei((a, b), 0.3, 0.0)], 8.0, "Blech", fern=False)
    h.front(I[0], h.f(0)[0], {**A, "oben": 15.0, "achsen": []})
    h.dazu("dachflaeche", [h.f(0)[0], h.f(0)[1], h.bei(1, T1), I[2], I[1], I[0]], 14.8, "Blech")
    k_ = [q(15.0, 4.0), q(34.0, 4.0), q(34.0, 10.0), q(15.0, 10.0)]
    for a, b in zip(k_, k_[1:] + k_[:1]):
        h.front(a, b, {**A, "reihen": A["reihen"][:1], "oben": 17.4, "achsen": []})
    h.dazu("dachflaeche", k_, 17.4, "Blech")
    return dict(dach="Putz#6f7756", giebelstoff=P, grate=False, kranz=False, saum=False, tuer=[(0, 20.0, 0.0)])


@V.haus("Bruckner1", "EEVF", "416_5656")
def br1(h):
    """Brucknerstraße 1, Eckhaus mit Ecklaube unter spitzem Schieferhelm und Bogenläden im gequaderten Erdgeschoss. Foto Brucknerstraße 1 09-2012.jpg von Norden. ANNAHME: Hofseite, rechte Hälfte der Front an der Brucknerstraße.
    Stuck und Bauplastik als schlichte Flächen, ohne Schriftzüge"""
    P, S, Q, D, H = "Putz#d0cbbd", "Stein#b3a37f", "Stein#8f7e64", "Schiefer#4d5359", "Glatt#3f3a35"
    A = stil(P, [(0.0, 0.7, 3.0), (4.9, 0.8, 2.1), (8.1, 0.75, 1.95)], sockel=0.6, stein=S, rahmen=H, b=0.72, sockelstoff=Q, eg=Q, baender=[(4.35, 0.42, 0.22), (7.75, 0.14, 0.06)])
    h.traufen({(0, 8): 13.9})
    bg = dict(b=2.0, form="rund", br=0.5, fh=3.0)
    w = lambda x, **k: e(x, doppel=True, je={0: dict(doppel=False, **bg), 1: dict(dach="gerade", doppel=True)}, **k)                     # noqa: E731
    h.rundum(A, {8: dict(achsen=[w(2.2), w(6.1)], oben=11.15), 0: dict(achsen=[e(1.14, b=1.3, je={0: dict(art="tuer", ab=0.15, bis=3.6, b=1.5, form="rund", tuerglas=True, tuer=H), 2: dict(art="-")})], oben=11.15),
                 1: dict(achsen=[w(x) for x in (1.9, 5.2, 8.2, 11.2, 14.2, 17.0)], oben=11.15), 2: hinten(h, 2, 1), 3: [], 4: [], 5: [], 6: hinten(h, 6, 1), 7: hinten(h, 7, 6)})
    for f in (8, 0, 1):
        h.dazu("baenderung", f, 0.7, 4.3, 8, 0.06, "Stein#6f614c", 0.012, frei=[(x - 1.15, x + 1.15) for x in ((2.2, 6.1) if f == 8 else (1.14,) if f == 0 else (1.9, 5.2, 8.2, 11.2, 14.2, 17.0))], fern=False)
    h.dazu("segmentgiebel", 0, 1.14, 1.9, 7.35, 0.75, 0.2, S)
    z = [h.f(8)[0], h.f(8)[1], h.f(1)[0], h.f(1)[1]]
    h.dazu("gesims", 10.75, 0.45, 0.4, z, S)
    h.dazu("mansarde", z, 11.2, 14.1, 0.35, D)
    # Ecklaube: quadratischer Aufbau über Eck mit zwei Bogenöffnungen, darunter Kragstein
    u8, u1 = h._u(8), h._u(1)
    E_ = np.asarray(h.bei(8, h.lang(8) - 2.2, -0.35)), np.asarray(h.bei(1, 2.2, -0.35))
    spitz = np.linalg.solve(np.array([[u8[0], -u1[0]], [u8[1], -u1[1]]]), E_[1] - E_[0])
    sp = E_[0] + u8 * spitz[0]
    a, b, c = tuple(sp - u8 * 2.9), tuple(sp), tuple(sp + u1 * 2.9)
    d_ = tuple(np.asarray(a) + u1 * 2.9)
    h.dazu("stumpf", [a, b, c, d_], 10.55, 11.2, 0.0, S, S, 0.0, False, S)
    for i, (p_, q_) in enumerate(((a, b), (b, c), (c, d_), (d_, a))):
        h.dazu("eckkasten", p_, q_, 11.2, 14.3, S, [(1.5, 1.45, 12.15, 13.75)] if i < 2 else [], H)
    h.dazu("gesims", 14.1, 0.3, 0.3, [d_, a, b, c, d_], S)
    h.dazu("stumpf", [a, b, c, d_], 14.4, 16.2, 0.85, D, D, 0.45, False, S)
    h.dazu("stumpf", ringe([a, b, c, d_], 0.85), 16.2, 19.6, 0.56, D, D, 0.0, False, S)
    h.dazu("knauf", tuple((np.asarray(a) + np.asarray(c)) / 2), 19.5, 2.4)
    h.dazu("bug", 0, 0.3, 1.98, 0.5, 9.2, 10.6, (), S)
    gg = dict(stoff=S, stein=S, rahmen=H, dach=D)
    for f, x, brt in ((8, 5.2, 1.35), (1, 5.0, 1.35), (1, 12.4, 1.35)):
        h.dazu("zwerchhaus", f, x - brt, x + brt, 11.2, 13.7, [(x - 0.55, 0.75, 11.8, 13.4), (x + 0.55, 0.75, 11.8, 13.4)], "pult", 0.2, 3.0, t=-0.52, ueber=0.05, **gg)
        h.dazu("giebelwand", f, [(x - brt, 0.0), (x - brt, 0.25)] + [(x + a_, y_) for a_, y_ in ((-0.75, 0.55), (-0.62, 1.55), (-0.4, 1.95), (0.0, 2.1), (0.4, 1.95), (0.62, 1.55), (0.75, 0.55))] + [(x + brt, 0.25), (x + brt, 0.0)], S, [(x, 0.5, 0.5, 1.35)], y=13.75, stein=S, kante=0.14, ersetzt=False)
    for f, x, n_ in ((8, 1.9, 1), (1, 8.7, 3), (1, 16.6, 1)):
        h.dazu("zwerchhaus", f, x - 0.35 - n_ * 0.35, x + 0.35 + n_ * 0.35, 11.4, 13.4, [(x + (i - (n_ - 1) / 2) * 0.8, 0.65, 11.8, 13.2) for i in range(n_)], "pult", 0.3, 2.2, t=-0.52, ueber=0.12, fern=n_ == 3, **gg)
    return dict(dach=D, giebelstoff=P, grate=False, kranz_ohne=(8, 0, 1), kranz=dict(vor_=0.3), tuer=[(0, 1.14, 0.0)])


@V.haus("Bruckner2", "00Pc", "416_5656")
def br2(h):
    """Brucknerstraße 2, Eckhaus in rotem Klinker mit Sandstein, abgeschrägte Ecke mit Pavillon und Steinhaube, Läden zwischen Sandsteinpfeilern. Foto Brucknerstraße 2 08-2012.jpg von Osten. ANNAHME: Hofseite. Ohne Schriftzüge"""
    K, S, D, W = "Klinker#a05a48", "Stein#c7bda4", "Schiefer#4b4f56", "Fensterweiss"
    A = stil(K, [(0.0, 0.5, 3.4), (4.9, 0.85, 2.2), (8.6, 0.85, 2.0)], sockel=0.45, stein=S, rahmen=W, b=0.95, sockelstoff=S, eg="Stein#c0b7a2", baender=[(4.35, 0.42, 0.22), (8.25, 0.24, 0.10), (5.5, 0.16, 0.03), (7.0, 0.16, 0.03), (9.2, 0.16, 0.03), (10.7, 0.16, 0.03)])
    h.traufen({(1, 2): 13.4, 0: 15.0, 3: 15.0, (4, 6): 15.0})
    laden = lambda x, b: e(x, je={0: dict(art="laden", ab=0.45, bis=3.8, b=b), 1: dict(art="-"), 2: dict(art="-")})                      # noqa: E731
    f = lambda x: e(x, je={0: dict(art="-"), 1: dict(dach="dreieck")})                                # noqa: E731
    li, re = (1.4, 4.2, 6.6, 9.2, 11.6, 14.8), (1.5, 4.2, 5.95, 7.7, 9.45)
    h.rundum(A, {4: dict(achsen=[f(x) for x in li] + [laden(x, b) for x, b in ((1.6, 1.5), (5.3, 3.0), (9.6, 3.0), (12.8, 1.4), (14.9, 1.4))], oben=12.0), 6: dict(achsen=[f(x) for x in re] + [laden(x, b) for x, b in ((1.5, 1.4), (4.6, 2.2), (7.3, 1.8), (9.6, 1.4))], oben=12.0),
                 5: dict(achsen=[e(1.43, b=1.1, je={0: dict(art="tuer", ab=0.15, bis=3.7, b=1.4, form="rund", tuerglas=True, tuer="Glatt#4a3c33"), 1: dict(art="tuer", ab=4.9, bis=7.7, b=1.1, tuerglas=True, tuer=W, form="segment"), 2: dict(art="tuer", ab=8.6, bis=11.3, b=1.1, tuerglas=True, tuer=W, form="segment")})], oben=12.0),
                 0: hinten(h, 0, 5), 1: [], 2: hinten(h, 2, 2), 3: []})
    h.dazu("platte", 5, 1.43, 2.3, 4.85, "mauer", 0.9, S)
    h.dazu("platte", 5, 1.43, 1.9, 8.55, "gitter", 0.8, S, fern=False)
    z = [h.f(4)[0], h.f(4)[1], h.f(5)[1], h.f(6)[1]]
    h.dazu("gesims", 11.65, 0.5, 0.42, z, S)
    h.dazu("mansarde", z, 12.15, 15.0, 0.35, D, True)
    gg = dict(stein=S, rahmen=W)
    # Eckpavillon
    for fr, x0, x1 in ((4, 12.7, 16.5), (6, 0.0, 3.5)):
        x = (x0 + x1) / 2
        h.dazu("zwerchhaus", fr, x0, x1, 12.15, 14.9, [(x - 0.6, 0.85, 12.9, 14.7), (x + 0.6, 0.85, 12.9, 14.7)], "segment", 1.15, 5.0, t=-0.47, stoff=K, dach=D, ueber=0.18, **gg)
        h.dazu("steinfeld", fr, [(x0 + 0.1, x1 - 0.1, 12.2, 12.6), (x0 + 0.05, x1 - 0.05, 14.85, 15.05)], S, 0.08, fern=False)
    ec = h.f(5)
    vo = [h.bei(5, 0.0, -0.58), h.bei(5, 2.85, -0.58)]
    h.dazu("eckkasten", *vo, 12.1, 15.4, K, [(1.0, 0.72, 12.85, 14.6, "gerade"), (1.86, 0.72, 12.85, 14.6, "gerade")], W)
    h.dazu("steinfeld", tuple(vo), [(0.0, 2.85, 12.2, 12.6), (0.0, 0.5, 12.6, 14.9), (1.37, 1.49, 12.6, 14.9), (2.35, 2.85, 12.6, 14.9), (0.0, 2.85, 14.7, 15.1)], S, 0.05)
    m = [*vo, h.bei(5, 2.85, 3.2), h.bei(5, 0.0, 3.2)]
    for i in (1, 2, 3):
        h.dazu("eckkasten", m[i], m[(i + 1) % 4], 12.1, 15.4, K, [], W)
    h.dazu("gesims", 15.2, 0.35, 0.3, m + m[:1], S)
    h.dazu("stumpf", m, 15.5, 16.4, 0.75, S, S, 0.12, False, S)
    h.dazu("stumpf", ringe(m, 0.75), 16.4, 17.6, 0.5, S, S, 0.0, False, S)
    h.dazu("knauf", h.bei(5, 1.43, 1.6), 17.5, 1.9)
    for fr, xs in ((4, (2.2, 5.7, 9.3)), (6, (6.8,))):
        for x in xs:
            h.dazu("zwerchhaus", fr, x - 0.95, x + 0.95, 12.15, 14.2, [(x - 0.42, 0.62, 12.7, 14.1), (x + 0.42, 0.62, 12.7, 14.1)], "segment", 0.7, 2.6, t=-0.52, stoff=S, dach=D, ueber=0.12, **gg)
    x_ = h.bei(3, 3.4)
    r0 = [h.f(4)[0], h.f(4)[1], h.f(5)[1], h.f(6)[1], h.f(0)[1], x_]                                  # in zwei Stufen: Die kurze Eckseite läuft nach d0 aus, danach würde sich der innere Ring überschlagen
    lang_, kurz_ = math.dist(r0[1], r0[2]), math.dist(*ringe(r0, 3.0)[1:3])
    d0 = 3.0 * lang_ / (lang_ - kurz_) - 0.01
    r1 = ringe(r0, d0)
    h.dazu("stumpf", r0, 14.95, 14.95 + 0.548 * d0, d0, "Dach#8f5140", "Dach#8f5140", 0.05, False, S)
    h.dazu("stumpf", [r1[0], r1[1], *r1[3:]], 14.95 + 0.548 * d0, 14.95 + 0.548 * 4.8, 4.8 - d0, "Dach#8f5140", "Putz#62625f", 0.0, False, S)
    h.dazu("dachflaeche", [x_, h.f(0)[1], h.f(2)[0], h.f(2)[1]], 13.4, "Blech")
    h.dazu("eckkasten", h.f(0)[1], x_, 13.3, 14.97, K, [], W)
    return dict(dach=D, giebelstoff=K, grate=False, saum=False, ohnedach=(0,), kranz_ohne=(3, 4, 5, 6), tuer=[(5, 1.43, 0.0)])


AUS = {"art": "-"}


def offen(x, b, je_geschoss, form="gerade"):
    """Offene Seite einer Loggia über mehrere Geschosse, je_geschoss: {Geschoss: (unten, oben)}, in den übrigen keine Öffnung"""
    return e(x, je={g: AUS for g in range(4)} | {g: dict(art="loch", o=oeffnung(x, b, *y, form), bau=lambda *_: None) for g, y in je_geschoss.items()})



def giebel_ab(h, y, kanten=None):
    """Giebelflächen des LoD2 über dem Umriss erst ab Höhe y: darunter steht die eigene Wand, sonst schimmern sie hinter den Fenstern durch"""
    um = MultiLineString([[tuple(p), tuple(q)] for i, (p, q) in enumerate(h.kanten) if kanten is None or i in kanten]).buffer(0.15)
    for b in h.teile:
        g = list(b.get("gables") or [])
        for k in range(0, len(g) - 10, 11):
            x, z = (sum(g[k + a + 3 * i] for i in range(3)) / 3 for a in (2, 4))
            if um.contains(Point(x, z)):
                for i in (3, 6, 9):
                    g[k + i] = max(g[k + i], y + h.ref - b["ref"])
        b["gables"] = g


def raum(h, f, x, t, y):
    """Punkt der Front f in Metern: x längs (auch über die Enden hinaus), t nach innen, Höhe y"""
    u = np.asarray(h._u(f))
    return (*(h.bei(f, 0.0) + u * x + np.array([u[1], -u[0]]) * t), y)


def feld(h, f, x0, x1, t0, t1):
    """Rechteck im System der Front f (x längs, t nach innen) als Ring von außen links nach rechts, für stumpf, sattel und eckkasten"""
    return [raum(h, f, x, t, 0.0)[:2] for x, t in ((x0, t0), (x1, t0), (x1, t1), (x0, t1))]


def vorbaudach(h, a, b, y, stoff, unter, tief=1.3, hoch=0.9, einzug=1.0, ueber=0.4, bis=None, **k):
    """Kleines Walmdach über einem Vorbau oder Risalit, den das Hauptdach nicht deckt. Kanten a bis b (über die 0 hinweg erlaubt), an beiden Enden um tief unter das Hauptdach verlängert.
    bis: nur dieses Stück der letzten Kante gehört dazu"""
    n = len(h.kanten)
    K = [h.f((a + i) % n) for i in range((b - a) % n + 1)]
    P = [np.asarray(K[0][0], float)] + [np.asarray(q, float) for _, q in K]
    v0, v1 = (P[1] - P[0]) / math.dist(P[0], P[1]), (P[-1] - P[-2]) / math.dist(P[-1], P[-2])
    if bis is not None:
        P[-1] = P[-2] + v1 * bis
    h.dazu("stumpf", [P[0] - v0 * tief, *P, P[-1] + v1 * tief], y + 0.05, y + 0.05 + hoch, einzug, stoff, stoff, ueber, unter=unter, **k)


def paar(h, f, x0, x1, t=0.0):
    """Front parallel zu f in der Tiefe t, als Punktepaar für front, holzerker, laube und zwerchhaus"""
    return raum(h, f, x0, t, 0.0)[:2], raum(h, f, x1, t, 0.0)[:2]


def tuer(ab, bis, b=1.1, stoff="Fensterweiss", glas=True, **k):
    """Angaben für eine Tür in einem Geschoss einer Achse"""
    return dict(art="tuer", ab=ab, bis=bis, b=b, tuer=stoff, tuerglas=glas, **k)


def quergiebel(h, f, x0, x1, y0, y1, tief, stoff, unter=None, ueber=0.5, vorn=0.7, holz="Holzbraun", rahmen="Fensterweiss", loecher=()):
    """Aufbau mit Giebel zur Front: Seitenwände ab unter, Giebelwand, Satteldach quer zum Hauptdach und Sprengwerk"""
    w = x1 - x0
    F = feld(h, f, x0, x1, 0.0, tief)
    h.dazu("sattel", [F[1], F[2], F[3], F[0]], y0, y1, ueber, vorn, None, holz)
    h.dazu("giebelwand", (F[0], F[1]), [(0.0, 0.0), (w / 2, y1 - y0 - 0.05), (w, 0.0)], stoff, loecher, y=y0, kante=0.0)
    if unter is not None:
        for a, b in ((F[1], F[2]), (F[3], F[0])):
            h.dazu("eckkasten", a, b, unter, y0, stoff, [], rahmen)
    k = (y1 - y0) / (w / 2)
    h.dazu("ortgang", (F[0], F[1]), [(-ueber, y0 - ueber * k), (w / 2, y1), (w + ueber, y0 - ueber * k)], vorn, 0.0, sprengwerk=True, holz=holz)


@V.haus("Bruckner17", "Hhck", "416_5656")
def br17(h):
    """Brucknerstraße 17, Eckhaus zur Berggartenstraße mit steinernem Eckerker unter gekapptem Schieferhelm und dreigeschossiger Holzveranda. Foto Brucknerstraße 17 09-2012.jpg von Westen. ANNAHME: Nordost- und Südostseite"""
    P, S, D, RA = "Putz#e6dcc0", "Stein#cbb587", "Schiefer#686a6b", "Glatt#6b3a2c"
    A = stil(P, [(1.2, 0.85, 2.1), (4.8, 0.85, 2.1), (8.3, 0.85, 1.85)], sockel=1.0, stein=S, rahmen="Fensterweiss", b=1.05, sockelstoff=S, baender=[(4.35, 0.32, 0.12), (7.95, 0.22, 0.08)])
    h.traufen({(0, 14): 11.9})
    B = [{**r, "stoff": S} for r in A["reihen"]]
    dr = {1: dict(dach="dreieck")}
    h.rundum(A, {11: [e(x, je=dr) for x in (2.2, 5.6, 9.0)], 7: [e(1.5, je=dr), e(4.3, je=dr)], 3: [e(1.5)], **{k: "weg" for k in (4, 5, 6, 8, 9, 10)}, 1: [], 13: []})
    ek = dict(b=1.75, teilung="drei")
    h.front(*h.f(9), {**A, "reihen": B, "oben": 12.5, "achsen": [e(1.21, je={0: dict(**ek), 1: dict(**ek), 2: dict(art="tuer", ab=8.75, bis=11.0, b=1.2, tuerglas=True, tuer="Fensterweiss")})], "eg": S})
    for k in (8, 10):
        h.front(*h.f(k), {**A, "reihen": B, "oben": 12.5, "achsen": []})
    h.dazu("bruestung", [h.bei(9, 0.05, -0.12), h.bei(9, 2.38, -0.12)], 8.3, "mauer", S, 0.95)
    r = [h.f(9)[0], h.f(9)[1], h.bei(9, 2.43, 2.3), h.bei(9, 0.0, 2.3)]
    for k in (1, 2, 3):
        h.dazu("eckkasten", r[k], r[(k + 1) % 4], 11.5, 12.9, S, [], "Fensterweiss")
    h.dazu("steinfeld", 9, [(0.0, 2.43, 12.4, 12.9), (0.75, 1.68, 12.9, 13.7)], S, 0.02)
    h.dazu("gesims", 11.75, 0.45, 0.35, r + r[:1], S)
    h.dazu("stumpf", r, 12.9, 15.4, 0.72, D, D, 0.1, True, S)
    v_ = (h.f(4)[0], h.f(6)[1])
    h.front(*v_, {**A, "oben": 11.9, "achsen": [e(1.6, gewaende=None, je={g: dict(art="tuer", ab=y, bis=y + 2.4, b=1.3, tuerglas=True, tuer="Fensterweiss") for g, y in enumerate((1.3, 4.7, 8.2))})]})
    for y, hh, dd in ((1.2, 3.3, None), (4.6, 3.3, None), (8.1, 3.0, ("pult", D, 0.5))):
        h.dazu("laube", v_, 0.0, 3.17, y, 2.05, hh, 2, "docken", RA, dd, kragen=False, buege=0.5)
    for f, x in ((11, 5.5), (7, 3.0), (12, 4.0)):
        h.dazu("zwerchhaus", f, x - 1.6, x + 1.6, 12.2, 13.7, [(x + a, 0.8, 12.4, 13.5) for a in (-1.0, 0.0, 1.0)], "pult", 0.25, 3.0, t=1.3, stoff=D, stein="Fensterweiss", dach=D, ueber=0.12)
    return dict(dach=D, giebelstoff=P, grate=False, kranz=dict(stein=S, vor_=0.35), kranz_ohne=(4, 5, 6, 8, 9, 10), tuer=[(12, 4.0, 0.0)])


@V.haus("Bruckner22", "IxWN", "416_5656")
def br22(h):
    """Brucknerstraße 22, Landhaus mit großem Schweifgiebel, Holzveranda über Bögen und achteckigem Eckerker. Foto Brucknerstraße 22 08-2012.jpg von Südosten. ANNAHME: Nordost-, Nordwest- und Südwestseite. Der Giebel steht in einer Flucht
    mit der Veranda, der Rücksprung des LoD2 davor entfällt"""
    P, S, D, HO, R_ = "Putz#e4e1d8", "Stein#c9c2b2", "Dach#9b5145", "Glatt#4d3530", "Glatt#3f4b45"
    A = stil(P, [(1.9, 0.75, 2.1), (5.6, 0.8, 2.0)], sockel=1.5, stein=S, rahmen=R_, b=1.0, sockelstoff=S)
    h.traufen({0: 13.0, 1: 10.5, 2: 10.2, 3: 9.5, (4, 5): 8.4, 6: 9.0, (7, 8): 9.9, 9: 8.0, 10: 8.4})
    h.rundum(A, {7: "weg", 8: "weg", 9: "weg", 6: [e(x) for x in (2.6, 6.2, 10.0, 14.0, 17.4)], 10: [e(2.4, je={0: dict(b=1.7, form="rund"), 1: AUS})], 0: [], 3: [], 4: []})
    F = (h.bei(7, 0.0, -1.5), h.f(9)[1])
    L = h.lang(F)
    h.front(h.f(7)[0], F[0], {**A, "oben": 9.9, "achsen": []})
    g = 7.9
    h.front(F[0], h.bei(F, g), {**A, "oben": 9.9, "achsen": [e(1.7, b=0.8, je={0: dict(form="rund")}), e(5.3, je={0: dict(doppel=True, b=0.8, form="rund"), 1: dict(doppel=True, b=0.9)})]})
    h.front(h.bei(F, g), F[1], {**A, "oben": 8.1, "achsen": [e(1.75, je={0: dict(b=2.7, form="rund", fh=2.3), 1: AUS}), e(4.35, je={0: dict(b=1.35, form="rund", fh=2.2), 1: AUS})]})
    m = g / 2
    G = schweif(m, [(m, 0.0), (m, 0.5), (3.2, 1.5, -0.12), (2.75, 2.7, -0.1), (2.7, 3.3), (2.0, 4.4, 0.18), (1.35, 5.4, -0.14), (0.8, 6.5, -0.1), (0.62, 6.9), (0.0, 7.7)])
    h.dazu("giebelwand", F, G, P, [(m, 0.55, 3.5, 4.7, "auge")], y=9.9, first=(m, 5.9), tiefe=7.5, stein=P, kante=0.12, kappe=((m, 7.7, "kugel"),))
    for x, b in ((m - 0.95, 0.7), (m, 0.7), (m + 0.95, 0.7)):
        h.dazu("fenster", F, x, b, 10.4, 12.0, S, R_, "gerade", 0.1)
    h.dazu("platte", F, m + 0.4, 4.6, 9.75, "mauer", 0.8, P)
    h.dazu("holzerker", F, g + 0.05, L - 0.3, 4.9, 8.0, 0.3, 4, HO, 1, 1.15, 0.3, R_, 0.14, "Blech")
    h.dazu("steinfeld", F, [(g + 0.35 + i * 0.62, g + 0.72 + i * 0.62, 5.1, 5.75) for i in range(8)], P, 0.36, fern=False)
    h.dazu("pult", F, g + 0.05, L - 0.2, 0.35, 8.1, 8.45, 0.35, D)
    h.dazu("eckkasten", h.bei(F, g), h.bei(F, g, 3.5), 7.9, 10.4, P, [], R_)
    o = h.bei(10, 2.3, 1.3)
    h.dazu("turm", o, 2.15, 9.6, seiten=8, nach=130, y0=5.0, reihen=[(5.9, 2.0, 0.8)], wo=(85, 130, 40), helm=[(1.0, 0.0), (0.0, 0.02)], helmstoff=S, stoff=P, stein=S, rahmen=R_, spitze=0.0, sockel=False)
    h.dazu("turm", o, 2.3, 14.0, seiten=8, nach=130, y0=9.5, kragen=0.1, reihen=[(11.5, 1.9, 0.95)], helm=[(1.12, 0.0), (0.9, 0.28), (0.5, 0.5), (0.02, 0.62)], helmstoff="Schiefer#5d6872", stoff=HO, stein=P, rahmen=R_, baender=[(9.7, 0.9, 0.03)], spitze=0.0, sockel=False)
    return dict(dach=D, giebelstoff=P, kranz_ohne=(7, 8, 9, 10, 0), kranz=dict(stein=HO, vor_=0.35), dachloch=[(F, 0.0, g, 1.2)], tuer=[(1, 6.0, 0.0)])


@V.haus("Bruckner24", "JZdZ", "416_5656")
def br24(h):
    """Brucknerstraße 24, Landhaus mit Fachwerkgiebel unter Schopfwalm und seitlicher Holzveranda. Foto Brucknerstraße 24 08-2012.jpg von Südosten. ANNAHME: übrige Seiten, rechtes Stück der Straßenfront (vom Baum verdeckt)"""
    P, S, D, HO, R_ = "Putz#e4e1d0", "Stein#cfc8b4", "Dach#8f4b3f", "Glatt#3b2b27", "Glatt#4a3a33"
    A = stil(P, [(1.8, 0.8, 2.3), (5.6, 0.85, 2.2)], sockel=1.4, stein=S, rahmen=R_, b=1.0, sockelstoff="Stein#c4b27f")
    h.traufen({(0, 1): 8.4, 2: 9.2, 3: 9.6, (4, 5): 11.0, 6: 11.9, (7, 8): 11.7, 9: 11.8, 10: 11.5, 11: 11.8, 12: 11.9, 13: 13.5, 14: 13.6, 15: 13.6, 16: 9.4, 17: 9.3, 18: 8.4})
    dop = dict(doppel=True, b=0.8)
    h.rundum(A, {14: "weg", 12: [e(2.3, je={0: dict(b=1.6, form="rund"), 1: AUS})], 16: [e(1.8, je={0: dop, 1: dop})], 13: [], 15: [], 0: [], 2: [], 5: [], 8: [], 10: [], 18: []})
    F = h.f(14)
    L = h.lang(14)
    h.front(*F, {**A, "oben": 9.4, "achsen": [e(L / 2 - 0.1, je={0: dict(b=2.5, form="rund", fh=2.6, br=0.6), 1: dict(drilling=True, b=0.75, b2=0.75, fh=2.4)})]})
    m = L / 2
    K = [(0.0, 0.0), (0.0, 4.15), (1.9, 6.6), (L - 1.9, 6.6), (L, 4.15), (L, 0.0)]
    bal = [(0.0, y, L, y) for y in (0.1, 0.95, 3.35, 4.2)] + [(x, 0.1, x, 4.2) for x in (0.1, 1.25, 2.35, m, L - 2.35, L - 1.25, L - 0.1)] + [(x, 4.2, x, 6.4) for x in (m - 0.6, m + 0.6)] + [(0.2, 4.2, 1.9, 6.5), (L - 0.2, 4.2, L - 1.9, 6.5)]
    bal += [(a, 0.1, a + 1.15, 0.95) for a in (0.1, 1.2, 2.3, 3.4, 4.7)] + [(a + 1.15, 0.1, a, 0.95) for a in (0.1, 1.2, 2.3, 3.4, 4.7)]
    h.dazu("giebelwand", 14, K, P, [(1.8, 0.9, 1.2, 3.1), (L - 1.8, 0.9, 1.2, 3.1), (m, 0.8, 4.5, 5.7)], y=9.4, fach=bal, holz=HO, stein=HO, kante=0.0)
    h.dazu("ortgang", 14, [(-0.1, 13.3), (1.95, 16.0), (L - 1.95, 16.0), (L + 0.1, 13.3)], 0.75, 0.0)
    h.dazu("holzerker", 12, 0.25, 4.5, 5.1, 8.3, 0.8, 4, HO, 1, 1.1, 0.3, R_, 0.13, "Blech")
    h.dazu("pult", 12, 0.25, 4.5, 0.8, 8.35, 9.3, 0.35, D, HO)
    h.dazu("laube", 15, 0.0, 1.0, 10.1, 1.2, 2.6, 1, "docken", HO, ("pult", D, 0.4), kragen=True)
    return dict(dach=D, giebelstoff=P, kranz_ohne=(13, 14, 15, 12), kranz=dict(stein=HO, vor_=0.45), walm=[(14, 15.9, 1.0, 1.5, L - 1.5, 17.0)], tuer=[(16, 3.6, 0.0)])


@V.haus("Bruckner26", "HcGv", "416_5654")
def br26(h):
    """Brucknerstraße 26, Villa in gelbem Klinker mit roten Formsteinen, Eckfiale, Ziergiebel und Rundturm mit Loggia unter spitzem Schieferhelm. Foto Brucknerstraße 26 09-2012.jpg von Süden. ANNAHME: Nordost- und Nordwestseite"""
    K, R_, D, W = "Klinker#b7974f", "Klinker#7d3f33", "Schiefer#59636e", "Fensterweiss"
    A = stil(K, [(1.5, 0.8, 2.2), (5.7, 0.85, 2.1)], sockel=1.3, stein=R_, rahmen=W, b=0.95, sockelstoff=R_, baender=[(5.0, 0.35, 0.06), (9.45, 0.45, 0.12)])
    h.traufen({(0, 19): 10.2})
    ru = {0: dict(form="rund", fh=2.4), 1: dict(form="rund", fh=2.3)}
    h.rundum(A, {17: [e(3.0, je={0: dict(drilling=True, b=0.9, b2=0.6, form="segment"), 1: AUS}), e(2.5, je={0: AUS, 1: ru[1]}), e(6.5, je={0: ru[0], 1: ru[1]})], 16: [e(2.3, je=ru)], 14: [e(2.1, je={0: AUS, 1: dict(b=1.6)})], 15: [], 13: [], (18, 19): "weg", 0: "weg",
                 **{k: [] for k in (2, 3, 4, 5, 6, 7, 8, 10)}})
    Q = {**A, "oben": 10.2}
    h.front(h.f(17)[1], h.f(18)[1], {**Q, "achsen": []})
    h.front(h.f(0)[0], h.f(0)[1], {**Q, "achsen": []})
    o = h.bei(19, 1.14, 1.35)
    h.dazu("turm", o, 1.65, 10.6, seiten=8, nach=82, reihen=[(1.9, 2.0, 0.7, "rund"), (6.2, 2.7, 0.9, "rund")], wo=(127, 172, 82, 37), helm=[(1.3, 0.0), (1.0, 0.45), (0.55, 1.9), (0.02, 4.4)], helmstoff=D, stoff=K, stein=R_, rahmen="Glatt#2c2523", baender=[(5.0, 0.4, 0.08), (10.0, 0.4, 0.12)], spitze=2.0)
    m = 4.5
    h.dazu("giebelwand", 17, [(m - 0.95, 0.0), (m - 0.95, 1.5), (m, 2.6), (m + 0.95, 1.5), (m + 0.95, 0.0)], K, [(m, 0.6, 0.6, 1.5, "rund")], y=10.2, stein=R_, kante=0.18, first=(m, 2.3), tiefe=3.5)
    sp = [(1.35, 0.0), (1.0, 0.5), (0.05, 4.5)]
    for x in (m - 1.1, m + 1.1):
        h.dazu("turm", h.bei(17, x, -0.05), 0.26, 12.4, seiten=8, y0=9.0, kragen=0.8, reihen=[], helm=sp, helmstoff=D, stoff=K, stein=R_, spitze=0.8, sockel=False, fern=False)
    h.dazu("turm", h.bei(17, 0.1, 0.1), 0.55, 12.6, seiten=8, y0=8.6, kragen=0.9, reihen=[], helm=[(1.3, 0.0), (1.0, 0.3), (0.05, 3.4)], helmstoff=D, stoff=K, stein=R_, baender=[(9.5, 0.4, 0.06), (12.2, 0.3, 0.06)], spitze=1.1, sockel=False)
    h.dazu("laube", 14, 0.2, 4.0, 1.3, 1.5, 2.7, 3, "docken", "Glatt#4a2f27", ("pult", D, 0.6), kragen=False, unterbau=R_)
    return dict(dach=D, giebelstoff=K, kranz=dict(stein=R_, vor_=0.35), kranz_ohne=(18, 19, 0), tuer=[(14, 2.0, -2.0)])


@V.haus("Berggarten2", "CQM8", "416_5656")
def be2(h):
    """Berggartenstraße 2, Villa mit Rollwerkgiebel und zweigeschossigem Steinerker. Foto Berggartenstraße 2 08-2012.jpg von Osten. ANNAHME: Nord-, West- und Südseite"""
    P, S, D, W = "Putz#e8dfc8", "Stein#dcd9cc", "Dach#a5573f", "Fensterweiss"
    A = stil(P, [(1.6, 0.85, 2.1), (5.4, 0.85, 2.1)], sockel=1.4, stein=S, rahmen=W, b=1.05, sockelstoff="Stein#cbbf9f", baender=[(9.3, 0.18, 0.06)])
    h.traufen({(1, 3): 5.2, 0: 10.5, (4, 5): 10.5, (6, 7): 9.9, (8, 10): 9.4, 11: 9.9, (12, 15): 10.3})
    g0, g1 = 5.65, 11.54
    m = (g0 + g1) / 2
    h.rundum(A, {13: [e(m - 1.25), e(m + 1.25)], 15: [e(2.2)], 14: [], (1, 3): [], 6: [], 11: [], 9: [e(1.8)]})
    G = schweif(m, [(2.95, 0.0), (2.95, 1.0), (2.35, 1.75, 0.35), (2.3, 2.0), (2.05, 2.05), (1.5, 2.9, 0.35), (1.45, 3.2), (1.2, 3.25), (1.0, 4.0), (0.0, 5.0, 0.28)])
    h.dazu("giebelwand", 13, G, P, [(m - 0.5, 0.62, 0.5, 1.9), (m + 0.5, 0.62, 0.5, 1.9)], y=10.3, first=(m, 4.0), tiefe=6.0, stein=S, kante=0.2)
    h.dazu("steinfeld", 13, [(g0 + 0.02, g0 + 0.3, 1.5, 11.2), (g1 - 0.3, g1 - 0.02, 1.5, 11.2)], S, 0.06, fern=False)
    x0, x1 = 0.9, 4.9
    h.dazu("holzerker", 13, x0, x1, -0.2, 1.6, 0.6, 0, S, 0, fern=False)
    for y0, y1 in ((1.6, 5.0), (5.0, 8.9)):
        h.dazu("holzerker", 13, x0, x1, y0, y1, 0.55, 3, S, 1, 1.0 if y0 < 3 else 1.3, 0.45, W, 0.22, S)
    h.dazu("gesims", 8.75, 0.3, 0.2, [h.bei(13, x0), h.bei(13, x0, -0.55), h.bei(13, x1, -0.55), h.bei(13, x1)], S)
    h.dazu("kamin", h.bei(13, 3.6, 5.2), 13.0, 15.6, f=13)
    return dict(dach=D, giebelstoff=P, kranz_ohne=(13,), kranz_dazu=[(10.3, [h.f(13)[0], h.bei(13, g0)])], kranz=dict(stein=S, vor_=0.45), dachloch=[(h.f(13), g0, g1, 0.3)], tuer=[(2, 1.5, 0.0)])


@V.haus("Berggarten6", "CcjT", "416_5656")
def be6(h):
    """Berggartenstraße 6, Mietvilla mit zwei großen Schweifgiebeln und Eckturm mit offener Laterne. Foto Berggartenstraße 6.jpg von Südosten. ANNAHME: Nord- und Westseite, Teile der Südfront (hinter der Eibe)"""
    P, S, D, W, Z = "Putz#dcd6c8", "Stein#c8bca4", "Dach#8f4a33", "Fensterweiss", "Glatt#76858c"
    A = stil(P, [(1.3, 0.85, 2.1), (4.8, 0.85, 2.1), (7.95, 0.8, 1.85)], sockel=1.1, stein=S, rahmen=W, b=1.05, sockelstoff=S, baender=[(4.4, 0.25, 0.08)])
    h.traufen({(0, 10): 11.1})
    bt = lambda x: e(x, b=1.3, je={g: dict(art="tuer", ab=y, bis=y + 2.6, b=1.3, tuerglas=True, tuer=W) for g, y in ((1, 5.0), (2, 8.1))})   # noqa: E731
    h.rundum(A, {8: [e(1.3), bt(4.2), e(6.9)], 6: [e(1.4), bt(4.2), e(7.0)], 7: [e(2.16, b=1.3)], 5: [], 9: [], 10: [e(2.0), e(4.6), e(6.8)], 4: [e(2.2), bt(5.0), e(7.8)], 0: [e(w, gewaende=None) for w in (3.5, 9.6)], 3: [e(w, gewaende=None) for w in (3.4, 9.8)], 1: [], 2: []})
    for f, m in ((8, 4.2), (6, 4.2)):
        G = schweif(m, [(4.05, 0.0), (4.05, 0.7), (3.7, 1.0, 0.2), (2.75, 2.3, -0.2), (2.45, 3.3, -0.06), (1.7, 4.6, 0.22), (0.95, 5.0), (0.85, 5.7), (0.0, 6.0, 0.15)])
        h.dazu("giebelwand", f, G, P, [(m, 0.8, 2.3, 3.8, "auge")], y=11.1, first=(m, 4.9), tiefe=6.5, stein=S, kante=0.16, kappe=((m, 6.0, "kugel"),))
        for y in (4.9, 8.0):
            h.dazu("platte", f, m, 3.0, y, "gitter", 1.0, S, fern=False)
    h.dazu("platte", 4, 5.0, 2.6, 8.2, "gitter", 0.9, S, fern=False)
    o = h.bei(7, 2.16, 1.95)
    h.dazu("turm", o, 2.05, 15.2, seiten=8, nach=113, y0=10.5, kragen=0.1, reihen=[(11.7, 1.4, 0.85), (13.6, 1.0, 0.85)], helm=[(1.15, 0.0), (0.85, 0.45), (0.55, 1.0), (0.48, 1.15)], helmstoff=D, stoff=P, stein=Z, rahmen=W, baender=[(13.2, 0.3, 0.1)], spitze=0.0, sockel=False)
    h.dazu("turm", o, 0.85, 19.0, seiten=8, nach=113, y0=17.3, kragen=0.1, reihen=[(17.6, 1.2, 0.42, "rund")], helm=[(1.25, 0.0), (1.0, 0.25), (1.08, 0.8), (0.85, 1.35), (0.4, 1.8), (0.16, 2.3), (0.05, 3.6)], helmstoff=Z, stoff=Z, stein=Z, rahmen="Glatt#2b3034", spitze=1.0, sockel=False)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.4), kranz_ohne=(8, 6, 5), dachloch=[(h.f(8), 0.0, 8.3, 0.3), (h.f(6), 0.0, 8.3, 0.3)], kranz_dazu=[(11.1, [h.bei(8, 8.25), h.f(8)[1]])], tuer=[(4, 2.2, 0.0)])


@V.haus("Berggarten17", "Cjmb", "416_5654")
def be17(h):
    """Berggartenstraße 17, langes Mietshaus mit zwei Risaliten, Mansarde und rundlichem Eckerker unter Schieferhaube. Foto Berggartenstraße 17.jpg von Süden. ANNAHME: Nordwest-, Nordost- und rechte Hälfte der Südostseite. Bauplastik als
    schlichte Flächen"""
    P, S, D, SL, R_ = "Putz#cdbb8e", "Stein#b8a678", "Dach#96503f", "Schiefer#4a4b4e", "Fensterweiss"
    A = stil(P, [(1.5, 0.85, 2.1), (5.2, 0.85, 2.1)], sockel=1.2, stein=S, rahmen=R_, b=1.0, sockelstoff=S, baender=[(4.75, 0.3, 0.12)])
    dg = {**A, "reihen": A["reihen"] + [dict(y=8.9, stoff=P, br=0.85, fh=1.9)], "baender": A["baender"] + [(8.6, 0.3, 0.12)]}
    h.traufen({0: 11.6, (1, 5): 13.0, (6, 7): 9.4, 8: 12.4, 9: 12.4, (10, 12): 10.6, 13: 10.6, (14, 15): 11.6})
    bt = {1: dict(art="tuer", ab=5.35, bis=8.1, b=1.1, tuerglas=True, tuer=R_)}
    h.rundum(A, {4: "weg", 3: "weg", 5: "weg", **{k: "weg" for k in (1, 2, 7, 8, 9, 10, 11)}, 6: [e(x) for x in verteile(0.3, h.lang(6) - 0.3, 7)], 12: [e(x) for x in (3.4, 5.4, 8.2, 10.8)], 0: [e(x, gewaende=None) for x in verteile(1.0, 18.6, 4)],
                 13: [e(x, gewaende=None) for x in verteile(0.6, 17.0, 4)], 14: [e(3.2)]})
    for k in (1, 2, 3, 5, 7, 9):
        h.front(*h.f(k), {**dg, "oben": 12.4, "achsen": [e(0.75, b=0.6)] if k == 2 else []})
    for k, L in ((4, 2.92), (8, 2.83)):
        h.front(*h.f(k), {**dg, "oben": 12.4, "achsen": [e(L / 2, doppel=True, b=0.75, je=bt)]})
        m = L / 2
        G = schweif(m, [(m, 0.0), (m, 0.5), (1.05, 1.1, 0.25), (0.95, 1.7), (0.6, 2.3, 0.2), (0.0, 2.7, 0.1)])
        h.dazu("giebelwand", k, G, S, [(m, 0.6, 0.5, 1.4, "rund")], y=12.4, first=(m, 1.8), tiefe=2.5 if k == 4 else 6.5, stein=S, kante=0.16, kappe=((m, 2.7, "kugel"),))
        h.dazu("platte", k, m, 2.7, 5.25, "gitter", 0.95, S, fern=False)
        h.dazu("gesims", 12.1, 0.35, 0.25, h.zug(3, 5) if k == 4 else h.zug(7, 9), S)
    h.dazu("eckkasten", (5488.2, 359.7), (5487.8, 359.3), 11.5, 14.1, P, [], R_)                 # Fuge zwischen Haupt- und Seitendach
    h.dazu("turm", h.bei(1, 0.9, 0.9), 1.15, 13.2, seiten=8, nach=267, y0=12.0, kragen=0.1, reihen=[], helm=[(1.15, 0.0), (1.05, 0.5), (0.75, 1.1), (0.25, 1.5), (0.03, 2.3)], helmstoff=SL, stoff=S, stein=S, spitze=0.6, sockel=False, fern=False)
    for f in (10, 11):
        h.front(*h.f(f), {**A, "oben": 10.6, "achsen": []})
    o = h.bei(11, 0.6, 1.9)
    h.dazu("turm", o, 2.35, 14.6, seiten=8, nach=185, y0=4.9, kragen=0.7, reihen=[(6.0, 2.0, 0.85), (10.3, 2.4, 0.85)], wo=(185, 230, 140, 275, 95), helm=[(1.14, 0.0), (1.02, 0.2), (1.04, 0.6), (0.86, 1.05), (0.45, 1.4), (0.12, 1.6), (0.03, 2.0)], helmstoff=SL, stoff=P, stein=S, rahmen=R_,
           baender=[(8.9, 0.6, 0.12), (13.9, 0.35, 0.15)], spitze=0.8, sockel=False)
    h.dazu("mansarde", [h.f(6)[0], h.f(6)[1]], 9.55, 11.9, 0.35, D)
    for x in (2.2, 6.3, 10.4):
        h.dazu("zwerchhaus", 6, x - 1.3, x + 1.3, 9.7, 11.3, [(x + a, 0.75, 9.95, 11.15) for a in (-0.8, 0.0, 0.8)], "pult", 0.3, 2.5, t=-0.4, stoff=R_, stein=R_, rahmen=R_, dach=SL, ueber=0.12)
    h.dazu("zwerchhaus", 12, 6.2, 9.2, 10.7, 12.6, [(7.0, 0.9, 11.0, 12.4), (8.4, 0.9, 11.0, 12.4)], "pult", 0.3, 3.0, t=0.0, stoff=R_, stein=R_, rahmen=R_, dach=SL, ueber=0.12)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.4), kranz_ohne=(1, 2, 3, 4, 5, 7, 8, 9, 10, 11), tuer=[(6, 6.3, 0.0)])


@V.haus("Berggarten18", "Dyps", "416_5654")
def be18(h):
    """Berggartenstraße 18, Villa in Ocker mit hellen Eckquadern, weitem Dachüberstand und weißen Gauben. Foto Berggartenstraße 18 08-2012.jpg von Südwesten. ANNAHME: Nordost- und Nordwestseite, linkes Stück der Straßenfront (vom Baum verdeckt)"""
    P, S, D, W, HO = "Putz#dcc190", "Stein#dbd8cc", "Schiefer#7f8285", "Fensterweiss", "Glatt#5d3a2a"
    A = stil(P, [(1.5, 0.85, 2.3), (5.5, 0.85, 2.2)], sockel=1.2, stein=S, rahmen=W, b=1.05, sockelstoff=S, baender=[(4.95, 0.3, 0.08), (9.2, 0.3, 0.06)])
    h.traufen({(0, 15): 10.0})
    dop = dict(doppel=True, b=0.8)
    dr = {0: dict(dach="dreieck")}
    h.rundum(A, {5: [e(2.0, je=dr), e(5.4, je=dr)], 7: [e(1.6, je={0: dop, 1: dop})], 9: [e(2.0, je=dr)], 10: [e(2.4), e(5.9, je={0: dop, 1: dop}), e(9.4)], 6: [], 8: [], 1: [], 3: [], 12: [], 13: [], 14: [], 0: []})
    h.dazu("eckquader", (5, 7, 9, 10, 11), S)
    h.dazu("konsolen", h.zug(4, 10), 9.95, 0.85, HO, 1.0, 0.4)
    h.dazu("arkade", 5, 0.3, 3.6, 1.3, 4.6, 1.5, 2, True, P, S, None, None, "steindocken", "Stein#c9c5b8", 0.28, 0.13, 1)
    for f, x, form in ((5, 5.0, "pult"), (9, 1.6, "segment"), (10, 5.9, "pult")):
        h.dazu("zwerchhaus", f, x - 1.05, x + 1.05, 10.3, 12.1, [(x - 0.45, 0.65, 10.75, 11.9), (x + 0.45, 0.65, 10.75, 11.9)], form, 0.3 if form == "pult" else 0.5, 3.4, t=0.9, stoff=W, stein=W, rahmen=W, dach=D, ueber=0.2)
    return dict(dach=D, giebelstoff=P, grate=False, kranz=dict(stein=HO, vor_=0.95, hoch=0.3), tuer=[(5, 2.0, -1.5)])


@V.haus("Kretschmer14", "CVmZ", "416_5654")
def kr14(h):
    """Kretschmerstraße 14, helle Villa mit zweigeschossiger grüner Holzveranda. Foto Kretschmerstraße 14 09-2012.jpg von Süden. ANNAHME: Nordost- und Nordwestseite"""
    P, S, D, HO = "Putz#dfe2de", "Stein#a39e92", "Schiefer#6c6f72", "Glatt#2f4a3b"
    A = stil(P, [(1.1, 0.85, 2.1), (5.0, 0.85, 2.0)], sockel=0.9, stein=S, rahmen="Fensterdunkel", b=0.95, sockelstoff="Stein#c4c3bb", baender=[(4.55, 0.16, 0.05)])
    h.traufen({(0, 13): 8.75})
    ge = {0: dict(dach="gerade"), 1: dict(dach="gerade")}
    h.rundum(A, {6: [e(3.2, je=ge), e(6.8, je=ge)], 7: [e(2.0, je=ge)], **{k: "weg" for k in range(8, 13)}, 13: [e(2.0, je=ge)], 0: [e(2.6), e(6.9)], 3: [e(1.7), e(4.0)], 1: [e(1.9)], 5: [e(1.9)], 2: [], 4: []})
    F = (h.f(7)[1], h.f(12)[1])
    L = h.lang(F)
    h.front(*F, {**A, "oben": 8.75, "achsen": [e(x, je={g: dict(art="tuer", ab=y, bis=y + 2.5, b=1.2, tuerglas=True, tuer="Fensterweiss") for g, y in ((0, 1.0), (1, 4.6))}) for x in (L / 2 - 1.3, L / 2 + 1.3)]})
    for y, hh, dd in ((0.9, 3.55, None), (4.5, 3.2, ("pult", D, 0.35))):
        h.dazu("laube", F, L / 2 - 2.5, L / 2 + 2.5, y, 2.3, hh, 3, "brett", HO, dd, kragen=False, buege=0.45, unterbau="Stein#8f8a7d" if y < 1 else None)
        h.dazu("steinfeld", (h.bei(F, L / 2 - 2.5, -2.3), h.bei(F, L / 2 + 2.5, -2.3)), [(0.1, 4.9, y + hh - 0.55, y + hh - 0.15)], HO, 0.05, fern=False)
    m = L / 2 + 0.1
    h.dazu("giebelwand", F, [(m - 3.6, 0.0), (m, 1.35), (m + 3.6, 0.0)], P, (), y=8.8, first=(m, 1.3), tiefe=4.0, stein="Holzbraun", kante=0.2)
    h.dazu("zwerchhaus", 6, 2.2, 4.4, 9.2, 10.7, [(2.85, 0.75, 9.4, 10.5), (3.75, 0.75, 9.4, 10.5)], "pult", 0.2, 1.9, t=1.0, stoff=D, stein="Stein#a08c70", rahmen="Fensterdunkel", dach=D, ueber=0.12)
    h.dazu("kamin", h.bei(6, 5.2, 4.6), 9.5, 12.0, f=6, stoff="Putz#cfcdc4")
    return dict(dach=D, giebelstoff=P, grate=False, kranz=dict(stein=P, vor_=0.45), kranz_ohne=(8, 9, 10, 11, 12), ohnedach=(2,), tuer=[(0, 4.8, 0.0)])


@V.haus("Kretschmer18", "CsKq", "416_5654")
def kr18(h):
    """Kretschmerstraße 18, Villa mit achteckigem Eckturm unter spitzem Helm, Loggiarisalit und Bogengiebel. Foto Kretschmerstraße 18 08-2012.jpg von Süden. ANNAHME: Nordost- und Nordwestseite, abgewalmtes Dach"""
    P, S, D, RA = "Putz#e0d3c0", "Stein#d6cbb8", "Schiefer#67717b", "Glatt#7a3a33"
    A = stil(P, [(1.6, 0.8, 2.1), (5.4, 0.8, 2.1)], sockel=1.4, stein=S, rahmen=RA, b=1.0, sockelstoff=S, baender=[(4.85, 0.35, 0.12), (8.8, 0.25, 0.08)])
    h.traufen({(0, 3): 10.2, (4, 9): 9.5, (10, 17): 9.8, (18, 20): 9.8, (21, 32): 10.0})
    h.rundum(A, {15: [e(1.8, b=0.7), e(4.6, b=0.7)], 17: [e(1.6)], 21: [e(1.3)], **{k: "weg" for k in (18, 19, 20, *range(22, 30))}, 30: [e(1.6), e(5.6, je={0: dict(b=1.2), 1: dict(b=1.2)})], 32: [], **{k: [] for k in (1, 4, 6, 7, 8, 9, 11, 13, 14, 16, 31)}})
    o = tuple(np.mean([np.asarray(h.f(18)[0]), np.asarray(h.f(20)[1])], axis=0) + np.array([0.0, -0.35]))
    h.dazu("turm", o, 1.65, 11.7, seiten=8, nach=177, reihen=[(2.4, 2.1, 0.8), (6.2, 2.1, 0.8)], wo=(177, 222, 132), helm=[(1.22, 0.0), (0.95, 0.4), (0.5, 2.3), (0.03, 5.2)], helmstoff=D, stoff=P, stein=S, rahmen=RA, baender=[(1.3, 0.2, 0.08), (4.85, 0.35, 0.12), (8.7, 0.3, 0.1), (11.2, 0.35, 0.18)], spitze=1.0)
    giebel_ab(h, 9.4)
    # Risalit mit Bogenloggia, davor die Terrasse
    F = (h.f(21)[1], h.f(29)[1])
    L = h.lang(F)
    h.front(*F, {**A, "oben": 10.0, "achsen": []})
    B = {**A, "oben": 11.2}
    q = vorsprung(h, F, 0.5, L - 0.5, 1.35, B)
    w = h.lang(q)
    h.front(*q, {**B, "achsen": [e(w / 2, je={0: dict(art="tuer", ab=1.7, bis=4.5, b=2.0, tuerglas=True, tuer=RA), 1: AUS}), offen(w / 2, 2.7, {1: (5.5, 8.9)}, "korb")]})
    h.dazu("eckkasten", h.bei(q, 0.3, 0.8), h.bei(q, w - 0.3, 0.8), 5.4, 9.2, "Putz#c3b6a4", [(w / 2 - 0.3, 1.6, 5.6, 8.0, "gerade")], RA)
    h.dazu("bruestung", [h.bei(q, w / 2 - 1.35, 0.1), h.bei(q, w / 2 + 1.35, 0.1)], 5.5, "docken", RA, 0.85)
    h.dazu("dachflaeche", [q[0], q[1], h.bei(q, w, 1.4), h.bei(q, 0.0, 1.4)], 11.1, "Blech")
    h.dazu("gesims", 10.85, 0.35, 0.2, [h.bei(q, 0.0, 1.3), q[0], q[1], h.bei(q, w, 1.3)], S)
    h.dazu("podest", q, -0.3, w + 0.3, 1.6, 1.6, S, S)
    h.dazu("bruestung", [h.bei(q, 0.0, -0.05), h.bei(q, 0.0, -1.5), h.bei(q, w, -1.5), h.bei(q, w, -0.05)], 1.6, "steindocken", S, 0.85, fern=False)
    h.ohne.append((np.array([5219.8, 256.09]), np.array([5220.13, 256.38])))      # Knick im Umriss des LoD2, den die gerade Front 30 überdeckt
    # Bogengiebel rechts und Dachgeschoss
    h.dazu("giebelwand", 30, [(3.9 + 1.75 * (1 - math.cos(math.pi * i / 10)), 0.5 + 1.75 * math.sin(math.pi * i / 10)) for i in range(11)] + [(7.4, 0.0), (3.9, 0.0)], P, [(5.65, 1.9, 0.3, 1.75, "rund")], y=10.0, stein=S, kante=0.18, first=(5.65, 1.9), tiefe=4.5)
    for f, x0, x1 in ((21, 0.2, 2.6), (30, 0.3, 3.3)):
        n_ = 3
        h.dazu("zwerchhaus", f, x0, x1, 10.1, 12.4, [(x0 + (x1 - x0) * (i + 0.5) / n_, 0.6, 10.9, 12.1) for i in range(n_)], "pult", 0.3, 3.0, t=0.7, stoff=D, stein=RA, rahmen=RA, dach=D, ueber=0.15, fern=False)
    h.dazu("kamin", h.bei(21, 1.5, 4.5), 12.0, 16.5, f=21)
    walmdach(h, 0, 0.0, 11.9, 0.0, 20.8, 9.95, 15.5, 0.45, D, S)
    walmdach(h, 0, 5.0, 14.3, 6.3, 13.1, 9.6, 12.8, 0.4, D, S)
    return dict(dach=D, giebelstoff=P, grate=False, saum=False, ohnedach=(0,), ohnegiebel=(0,), kranz=dict(stein=S, vor_=0.4), kranz_ohne=(18, 19, 20, *range(22, 30)), dachloch=[(F, 0.0, L, 0.4)], tuer=[(15, 3.2, 0.0)])


@V.haus("Kretschmer23", "FaHZ", "416_5654")
def kr23(h):
    """Kretschmerstraße 23, gelbe Villa mit Walmdach, großer Bogengaube und Balkon auf Konsolen. Foto Kretschmerstraße 23 09-2012.jpg von Nordwesten. ANNAHME: Nordost- und Südostseite"""
    P, S, D, W, G = "Putz#e0cb8a", "Stein#ddd0a6", "Dach#8c4f42", "Fensterweiss", "Glatt#6f7f78"
    A = stil(P, [(1.6, 0.7, 2.4), (5.5, 0.85, 2.1)], sockel=1.4, stein=S, rahmen=W, b=1.05, sockelstoff=P, baender=[(1.3, 0.2, 0.08), (9.0, 0.2, 0.08)])
    h.traufen({(0, 1): 9.8, (2, 4): 11.4, (5, 20): 10.0, (21, 25): 6.7, 26: 9.6})
    ru = {0: dict(form="rund")}
    h.rundum(A, {6: [e(1.7, je=ru)], 8: [e(1.35, je=ru), e(3.6, je=ru)], 10: [e(1.4, je=ru)], 7: [], 9: [], 11: [e(1.0, b=0.7)], 12: [e(1.0, b=0.8)], 13: [e(0.6, b=0.7)], 14: [e(0.6, b=0.7)], 15: [e(1.6), e(4.9)], 16: [], 17: [e(0.6, b=0.7)], 18: [e(0.75, b=0.8)], 19: [], 20: [], 23: [], 25: [], 2: [], 3: [e(0.9, b=0.8)], 4: []})
    h.dazu("platte", 8, 2.47, 4.5, 5.45, "mauer", 1.0, S)
    x = 2.47
    h.dazu("zwerchhaus", 8, x - 1.75, x + 1.75, 10.15, 12.5, [(x, 1.15, 10.7, 12.7, "rund")], "segment", 0.85, 5.0, t=0.25, stoff=P, dach=D, ueber=0.25)
    h.dazu("altan", h.zug(21, 25), 6.75, "gitter", S, 0.15, "Blech")
    h.dazu("eckkasten", (5270.4, 267.35), (5271.75, 268.45), 6.6, 10.0, P, [], W)                     # Wand zur Terrasse, im LoD2 nur bis 8,3 m
    h.dazu("eckkasten", (5268.6, 270.45), (5270.95, 267.68), 6.6, 9.9, P, [], W)
    b = h.teile[1]                                                          # schiefe Traufecke des Seitendachs auf die Höhe der Front heben
    b["roof"] = [max(w, 9.5 + h.ref - b["ref"]) if k % 3 == 1 else w for k, w in enumerate(b["roof"])]
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.5), kranz_ohne=(21, 22, 23, 24, 25), ohnedach=(2,), tuer=[(15, 3.2, 0.0)])


@V.haus("Mendelssohn14", "IgpQ", "414_5656")
def me14(h):
    """Mendelssohnallee 14, Landhaus mit grün gestrichenem Holzvorbau: verglaste Veranda, darüber offene Laube unter flachem Giebel. Foto Mendelssohnallee 14 10-2012.jpg von Nordwesten. ANNAHME: übrige Seiten, linker Teil der Straßenfront
    (von Bäumen verdeckt)"""
    P, S, D, HO, G = "Putz#d6cba9", "Stein#cbc2a8", "Schiefer#74777c", "Glatt#5b7773", "Glatt#33503c"
    A = stil(P, [(0.9, 0.55, 2.3), (4.7, 0.8, 1.95)], sockel=0.6, stein=S, rahmen="Fensterweiss", b=1.0, sockelstoff=S)
    h.traufen({0: 10.4, 1: 10.4, 11: 10.4, 2: 8.8, 3: 8.8, (4, 7): 8.7, 8: 8.0, 9: 8.0, 10: 8.8})
    bg = {0: dict(form="rund", b=1.15)}
    h.rundum(A, {0: "weg", 1: "weg", 11: "weg", 2: [e(2.0, je=bg)], 10: [e(2.1, je=bg)], 3: [e(x, je=bg) for x in (2.2, 5.3, 8.4)], 9: [e(x, je=bg) for x in (2.4, 5.3, 8.2, 11.0)], 8: [e(x) for x in (2.2, 4.6, 7.0)], 7: [], 5: [], 4: [], 6: []})
    ho = (HO, HO)
    for f in (11, 0, 1):
        L = h.lang(f)
        h.front(*h.f(f), {**A, "reihen": A["reihen"][:1], "oben": 4.0, "achsen": [e(L / 2 + a, je=bg) for a in ((-1.4, 1.4) if f == 0 else (0.0,))]})
    F, L = h.f(0), h.lang(0)
    back = (h.f(11)[0], h.f(1)[1])
    h.front(*back, {**A, "oben": 10.4, "achsen": [e(1.7, gewaende=None, je={0: AUS, 1: AUS}), e(L / 2, je={0: AUS, 1: dict(art="tuer", ab=7.35, bis=9.7, b=2.0, tuerglas=True, tuer="Fensterweiss")})]})
    h.dazu("holzerker", back, 0.02, L - 0.02, 3.95, 7.14, 2.8, 5, HO, 3, 0.75, 0.3, HO, 0.13, "Blech")
    h.dazu("laube", back, 0.05, L - 0.05, 7.2, 2.75, 3.1, 2, "brett", HO, None, kragen=False, buege=0.4, bhoch=0.85)
    K = [(-0.05, 0.0), (L / 2, 1.35), (L + 0.05, 0.0)]
    T = (h.bei(back, 0.0, -2.8), h.bei(back, L, -2.8))
    h.dazu("giebelwand", T, K, HO, (), y=10.25, stein=HO, kante=0.0, fach=[(L / 2, 0.05, L / 2, 1.2)], holz=G)
    z = lambda x_, tt, y: raum(h, back, x_, tt, y)                                                # noqa: E731
    h.dazu("dachplatten", [(z(-0.5, -3.5, 10.12), z(L / 2, -3.5, 11.72), z(L / 2, 2.5, 11.72), z(-0.5, 2.5, 10.12)), (z(L / 2, -3.5, 11.72), z(L + 0.5, -3.5, 10.12), z(L + 0.5, 2.5, 10.12), z(L / 2, 2.5, 11.72))], None, HO)
    h.dazu("ortgang", T, [(-0.05, 10.3), (L / 2, 11.68), (L + 0.05, 10.3)], 0.8, 0.0)
    lad = lambda f, xs: h.dazu("klappladen", f, [(x_, 1.15, 1.5, 3.7) for x_ in xs], G, fern=False)      # noqa: E731
    lad(2, (2.0,)), lad(10, (2.1,)), lad(3, (2.2, 5.3, 8.4)), lad(9, (2.4, 5.3, 8.2, 11.0))
    return dict(dach=D, giebelstoff=P, kranz=dict(stein="Holzbraun", vor_=0.5), kranz_ohne=(0, 1, 11), ohnedach=(1,), tuer=[(10, 2.1, 0.0)])


@V.haus("Kretschmer16", "JOyh", "416_5654")
def kr16(h):
    """Kretschmerstraße 16, gelbes Landhaus mit rotbraunem Holzgiebel und Balkonen unter Schopfwalm. Foto Kretschmerstraße 16 01-2013.jpg von Süden. ANNAHME: Nordost- und Nordwestseite, rechter Vorbau (hinter der Fichte)"""
    P, S, D, RB, W = "Putz#dcbf55", "Stein#b9a988", "Schiefer#6b6f76", "Glatt#96452a", "Fensterweiss"
    A = stil(P, [(1.0, 0.85, 2.2), (4.75, 0.9, 2.1)], sockel=0.8, stein=S, rahmen=W, b=1.0, sockelstoff=S)
    h.traufen({0: 8.9, 1: 10.0, (2, 4): 7.5, (5, 6): 9.7, (7, 9): 5.3, 10: 8.2, (11, 15): 7.8, (16, 18): 5.7, 19: 7.8})
    EG = {**A, "reihen": A["reihen"][:1]}
    h.rundum(A, {8: [e(1.6, je={0: dict(art="tuer", ab=0.45, bis=3.4, b=1.6, form="rund", tuer="Holzbraun"), 1: AUS})], 9: [], 7: [], 5: [], 10: [], **{k: "weg" for k in range(11, 18)}, 18: [], 19: [], 2: []})
    h.dazu("eckquader", (7, 8), S)
    F = (h.f(11)[0], h.f(15)[1])
    L = h.lang(F)
    m, y = L / 2, 8.8
    h.front(*F, {**A, "oben": y, "achsen": [e(m + 0.1, je={0: AUS, 1: dict(doppel=True, b=0.8)})]})
    for k in (12, 14):
        h.front(*h.f(k), {**EG, "oben": 4.6, "achsen": []})
    h.front(*h.f(13), {**EG, "oben": 4.6, "achsen": [e(h.lang(13) / 2, drilling=True, b=0.6, b2=0.6, fh=2.4)]})
    q = [h.f(12)[0], h.f(13)[0], h.f(13)[1], h.f(14)[1]]
    h.dazu("dachplatten", [[(*w, 4.75) for w in q]], S, S, 0.2)
    h.dazu("bruestung", [h.bei(12, 0.05), h.bei(13, 0.05, 0.1), h.bei(13, h.lang(13) - 0.05, 0.1), h.bei(14, 1.1)], 4.75, "docken", RB, 0.95)
    giebel_ab(h, 8.85, (0,))
    # Holzgiebel mit Balkon über die ganze Breite
    st_ = 1.72
    h.dazu("giebelwand", F, [(0.0, 0.0), (1.72, 2.95), (L - 1.72, 2.95), (L, 0.0)], P, [(m, 1.0, 0.9, 2.4)], y=y, stein=RB, kante=0.0)
    z = lambda x_, tt, u: raum(h, F, x_, tt, u)                                                     # noqa: E731
    h.dazu("dachplatten", [[z(-0.1, -1.0, y), z(L + 0.1, -1.0, y), z(L + 0.1, 0.0, y), z(-0.1, 0.0, y)]], RB, P, 0.2)
    h.dazu("bruestung", [z(0.0, 0.0, 0)[:2], z(0.0, -0.95, 0)[:2], z(L, -0.95, 0)[:2], z(L, 0.0, 0)[:2]], y, "mauer", RB, 1.05, 0.12)
    h.dazu("konsolen", [F[0], F[1]], y - 0.2, 0.85, RB, 1.5, 0.9)
    hy = lambda x_: y + 0.05 + st_ * x_                                                             # noqa: E731
    a = 1.75
    dach = [[z(-0.55, -1.15, hy(-0.55)), z(a, -1.15, hy(a)), z(m, 0.3, hy(m)), z(m, 5.5, hy(m)), z(-0.55, 5.5, hy(-0.55))],
            [z(L - a, -1.15, hy(a)), z(L + 0.55, -1.15, hy(-0.55)), z(L + 0.55, 5.5, hy(-0.55)), z(m, 5.5, hy(m)), z(m, 0.3, hy(m))],
            [z(a, -1.15, hy(a)), z(L - a, -1.15, hy(a)), z(m, 0.3, hy(m))]]
    h.dazu("dachplatten", dach, D, RB)
    h.dazu("steinfeld", (z(0.0, -1.1, 0)[:2], z(L, -1.1, 0)[:2]), [(1.55, L - 1.55, hy(a) - 0.5, hy(a) - 0.15)], RB, 0.05, fern=False)
    V17 = {**EG, "reihen": [{**A["reihen"][0], "stoff": RB}], "stein": RB}
    h.front(*h.f(16), {**V17, "oben": 5.6, "achsen": []})
    h.front(*h.f(17), {**V17, "oben": 5.6, "achsen": [e(x, b=1.2, fh=2.6, br=0.6) for x in (1.0, 2.7, 4.4)]})
    return dict(dach=D, giebelstoff=P, rueckwand=P, grate=False, kranz=dict(stein=RB, vor_=0.6), kranz_ohne=(11, 12, 13, 14, 15), dachloch=[(F, -0.1, L + 0.1, 0.5)], tuer=[(8, 1.6, 0.0)])


@V.haus("Mendelssohn18", "Ea4b", "414_5656")
def me18(h):
    """Mendelssohnallee 18, breites Mietshaus mit zurückgesetzter Mitte und drei durchlaufenden Balkonen. Foto Mendelssohnallee 18 09-2012.jpg von Nordwesten. ANNAHME: übrige Seiten; zweites Obergeschoss seitlich (vom Laub verdeckt) wie das erste"""
    P, S, D, RA = "Putz#d2cfb2", "Stein#bbb294", "Schiefer#8a8d90", "Glatt#4a2622"
    A = stil(P, [(2.0, 0.75, 2.05), (5.7, 0.8, 2.0), (9.4, 0.65, 1.9)], sockel=1.7, stein=S, rahmen=RA, b=1.1, sockelstoff="Stein#c4bfa2", baender=[(1.65, 0.12, 0.06), (5.45, 0.2, 0.08)])
    h.traufen({0: 14.0, 1: 14.0, (2, 3): 3.0, 4: 14.0, (5, 6): 13.2, 7: 14.2})
    F = (h.f(1)[0], h.bei(1, 21.04))
    L = h.lang(F)
    a, b, t = 6.85, 14.1, 0.9
    Q = {**A, "oben": 14.0}
    h.rundum(A, {1: "weg", 2: "weg", 3: "weg", 4: "weg", 0: [e(x, gewaende=None) for x in verteile(0.6, h.lang(0) - 0.6, 5)], 5: [e(x) for x in verteile(0.6, h.lang(5) - 0.6, 5)], 6: [], 7: [e(1.9), e(5.3)]})
    h.front(h.bei(4, 0.43), h.f(4)[1], {**Q, "achsen": [e(x, gewaende=None) for x in verteile(0.6, 15.1, 5)]})
    sei = {1: dict(dach="dreieck"), 2: dict(dach="gerade")}
    h.front(F[0], h.bei(F, a), {**Q, "achsen": [e(3.6, je=sei)]})
    h.front(h.bei(F, b), F[1], {**Q, "achsen": [e(17.4 - b, je=sei)]})
    M = (h.bei(F, a, t), h.bei(F, b, t))
    h.front(h.bei(F, a), M[0], {**Q, "achsen": []})
    h.front(M[1], h.bei(F, b), {**Q, "achsen": []})
    tu = lambda x: e(x, je={g: dict(art="tuer", ab=y, bis=y + 2.75, b=1.1, tuerglas=True, tuer=RA) for g, y in enumerate((2.05, 5.75, 9.45))})     # noqa: E731
    h.front(*M, {**Q, "achsen": [e(1.55), tu(3.6), e(5.75)]})
    h.dazu("dachplatten", [[(*w, 13.3) for w in (h.bei(F, a, 0.05), h.bei(F, b, 0.05), M[1], M[0])]], P, P, 0.2)
    h.dazu("eckkasten", h.bei(F, a, 0.05), h.bei(F, b, 0.05), 13.1, 14.0, P, [], RA)
    for y in (1.95, 5.65, 9.35):
        h.dazu("platte", M, (b - a) / 2, b - a - 0.1, y, "gitter", 1.45, S)
    h.dazu("kellerfenster", F, (2.6, 4.6, 8.4, 10.5, 12.6, 16.4, 18.4), 0.6, S)
    return dict(dach=D, giebelstoff=P, grate=False, ohnedach=(0,), kranz=dict(stein=S, vor_=0.45), kranz_ohne=(1, 2, 3, 4), kranz_dazu=[(14.0, [F[0], F[1], h.f(4)[1]])], tuer=[(0, 6.0, 0.0)])


@V.haus("Mendelssohn20", "DMUL", "414_5656")
def me20(h):
    """Mendelssohnallee 20, Mietvilla mit dreigeschossiger Steinloggia an der Ecke. Foto Mendelssohnallee 20.jpg von Nordosten. ANNAHME: Ost-, Süd- und Westseite"""
    P, S, D, RA = "Putz#d8d4c9", "Stein#b6a98a", "Schiefer#7c7f83", "Glatt#5a1f24"
    A = stil(P, [(2.2, 0.85, 1.95), (5.8, 0.9, 1.95), (9.4, 0.9, 1.9)], sockel=1.95, stein=S, rahmen=RA, b=1.0, sockelstoff="Stein#cfcabd", baender=[(1.9, 0.16, 0.08), (5.45, 0.24, 0.1)])
    h.traufen({(0, 7): 14.2})
    q = 5.3
    dr, ge = {1: dict(dach="dreieck"), 2: dict(dach="gerade")}, {1: dict(dach="gerade"), 2: dict(dach="gerade")}
    st3 = ((2.2, 5.1), (5.75, 8.8), (9.35, 12.7))
    M = (h.f(0)[0], h.bei(0, q))
    W = 1.6
    h.rundum(A, {0: "weg", 7: "weg", 3: [], 5: [], 2: [e(1.8)], **{k: [e(x, gewaende=None) for x in xs] for k, xs in ((1, (2.0, 5.4, 9.5, 13.6)), (4, (1.6, 4.4)), (6, (1.6, 3.8)))}})
    h.front(h.bei(0, q), h.f(0)[1], {**A, "oben": 14.2, "achsen": [e(1.95, je=dr), e(4.0, je=dr), e(7.6, je={g: dict(doppel=True, b=0.75, **ge.get(g, {})) for g in range(3)})]})
    h.front(*M, {**A, "oben": 14.2, "achsen": [offen(q / 2, q - 0.8, {g: (y0 + 0.05, y1) for g, (y0, y1) in enumerate(st3)})]})
    s7 = h.lang(7)
    h.front(*h.f(7), {**A, "oben": 14.2, "achsen": [e(x, gewaende=None) for x in (2.2, 5.6, 9.0, 12.4)] + [offen(s7 - 0.95, 1.1, {g: (y0 + 0.05, y1) for g, (y0, y1) in enumerate(st3)})]})
    for y0, y1 in st3:
        h.dazu("loggia", M, 0.05, q - 0.05, y0, y1 + 0.1, W, [(1.4, 1.0, 0.8, 2.6), (3.75, 1.0, 0.8, 2.6)], P, (True, False))
        h.dazu("eckkasten", h.bei(M, q / 2 - 0.22, 0.02), h.bei(M, q / 2 + 0.22, 0.02), y0, y1, S, [], RA)
        h.dazu("steinfeld", M, [(0.0, 0.42, y0 + 0.9, y1), (q - 0.42, q - 0.02, y0 + 0.9, y1), (0.0, q, y0 - 0.1, y0 + 0.08), (0.0, q, y1 - 0.02, y1 + 0.35)], S, 0.06)
        h.dazu("bruestung", [h.bei(M, 0.35, 0.16), h.bei(M, q - 0.35, 0.16)], y0, "mauer", S, 0.9)
        h.dazu("bruestung", [h.bei(7, s7 - 1.6, 0.16), h.bei(7, s7 - 0.35, 0.16)], y0, "mauer", S, 0.9, fern=False)
    h.dazu("kellerfenster", 0, (1.6, 3.8, 7.3, 9.3, 12.9), 0.7, S)
    return dict(dach=D, giebelstoff=P, grate=False, kranz=dict(stein=S, vor_=0.45), kranz_ohne=(0, 7), kranz_dazu=[(14.2, [h.f(7)[0], h.f(0)[0], h.f(0)[1]])], tuer=[(6, 2.7, 0.0)])


@V.haus("Huebler15", "Fu3l", "416_5656")
def hue15(h):
    """Hüblerstraße 15, Mietvilla mit Schweifgiebeln, Schiefermansarde und Haube an der Ecke. Foto Hüblerstraße 15 08-2012.jpg von Nordwesten. ANNAHME: Ost- und Südseite, rechte Achsen der Straßenfront (hinter der Eibe)"""
    P, S, D, W = "Putz#dccba0", "Stein#bfae86", "Schiefer#50555c", "Fensterweiss"
    A = stil(P, [(1.0, 0.5, 2.4, dict(form="segment")), (5.4, 0.85, 2.4)], sockel=1.1, stein=S, rahmen=W, b=1.1, sockelstoff=S, baender=[(4.9, 0.3, 0.12)])
    h.traufen({0: 11.1, (1, 7): 10.7, (8, 10): 11.6})
    tu = lambda y, hh: dict(art="tuer", ab=y, bis=y + hh, b=1.1, tuerglas=True, tuer=W)             # noqa: E731
    g = 4.4
    h.rundum(A, {0: "weg", 10: [e(x, gewaende=None) for x in verteile(0.8, 15.7, 5)], 9: [e(x, gewaende=None) for x in verteile(0.6, 10.5, 4)], 2: [e(2.1)], 5: [e(1.4), e(3.4)], 8: [e(2.2)], 1: [], 3: [], 4: [], 6: [], 7: []})
    h.front(h.bei(0, g), h.f(0)[1], {**A, "oben": 11.1, "achsen": [e(x - g) for x in (6.75, 8.4, 10.5, 12.7)]})
    B = {**A, "oben": 14.2, "reihen": A["reihen"] + [dict(y=10.2, stoff=P, br=0.2, fh=2.5)], "baender": A["baender"] + [(10.6, 0.35, 0.18), (13.8, 0.35, 0.25)]}
    q = vorsprung(h, 0, 0.0, g, 0.35, B)
    h.front(*q, {**B, "achsen": [e(1.3, b=0.85, je={2: AUS}), e(3.0, b=0.85, je={1: tu(5.5, 2.7), 2: AUS}), e(2.2, je={0: AUS, 1: AUS, 2: dict(art="tuer", ab=10.3, bis=12.9, b=1.1, form="rund", tuerglas=True, tuer=W)})]})
    h.dazu("platte", q, 2.2, 3.7, 5.4, "gitter", 1.0, S)
    h.dazu("platte", q, 2.2, 2.4, 10.2, "gitter", 0.8, S, fern=False)
    h.front(h.bei(0, g), h.bei(0, g, 4.5), {**B, "reihen": B["reihen"][:1], "achsen": [], "baender": B["baender"][-1:]})
    m = 2.5
    h.dazu("giebelwand", q, schweif(m, [(1.85, 0.0), (1.8, 0.8), (1.45, 1.2, 0.3), (1.25, 2.4, -0.2), (0.85, 3.0, 0.3), (0.7, 3.5), (0.0, 4.2, 0.35)]), P, [(m, 0.9, 1.3, 2.1, "rund")], y=14.2, stein=S, kante=0.18)
    F = feld(h, 0, 0.0, g, 0.1, 5.5)
    h.dazu("sattel", [F[1], F[2], F[3], F[0]], 14.2, 17.0, 0.12, 0.0, D, S)
    h.dazu("eckkasten", F[3], F[0], 11.3, 14.25, P, [], W)
    h.dazu("eckkasten", F[2], F[3], 11.3, 14.25, P, [], W)
    h.dazu("giebelwand", (F[2], F[3]), dreieck(0.0, g, 2.7), P, (), y=14.2, kante=0.0)
    h.dazu("turm", h.bei(0, 1.0, 1.0), 1.25, 14.5, seiten=8, nach=332, y0=13.9, kragen=0.1, reihen=[], helm=[(1.12, 0.0), (1.08, 0.5), (0.85, 1.4), (0.45, 2.3), (0.1, 2.8), (0.03, 3.8)], helmstoff=D, stoff=P, stein=S, spitze=0.7, sockel=False)
    h.dazu("mansarde", [h.bei(0, g + 0.05), h.bei(0, 14.1)], 11.2, 14.7, 0.4, D)
    h.dazu("zwerchhaus", 0, 5.9, 8.1, 11.3, 13.6, [(6.5, 0.75, 11.6, 13.4, "rund"), (7.5, 0.75, 11.6, 13.4, "rund")], "segment", 0.5, 2.5, t=-0.45, stoff=S, stein=S, rahmen=W, dach=D, ueber=0.15)
    h.dazu("giebelwand", (h.bei(0, 10.2, -0.45), h.bei(0, 12.6, -0.45)), schweif(1.2, [(1.2, 0.0), (1.2, 2.6), (0.85, 3.3, 0.3), (0.55, 4.0), (0.5, 4.6), (0.0, 5.1, 0.35)]), P, [(0.7, 0.7, 0.5, 2.3, "rund"), (1.7, 0.7, 0.5, 2.3, "rund")], y=11.1, first=(1.2, 3.6), tiefe=3.0, stein=S, kante=0.16)
    h.dazu("giebelwand", (h.bei(0, 14.24, -0.3), h.bei(0, 14.24, 6.0)), [(0.0, 0.0), (0.0, 1.0), (0.45, 1.3), (0.7, 3.6), (1.3, 4.0), (1.5, 5.2), (2.2, 6.0), (2.9, 5.2), (3.2, 4.4), (6.3, 3.9), (6.3, 0.0)], P, (), y=11.0, stein=S, kante=0.16)
    z = lambda x, t, y: raum(h, 0, x, t, y)                                                         # noqa: E731
    h.dazu("dachplatten", [[z(14.2, 0.3, 14.4), z(9.0, 0.3, 14.4), z(9.0, 1.9, 15.6), z(14.2, 1.9, 15.6)], [z(14.2, 1.9, 15.6), z(9.0, 1.9, 15.6), z(9.0, 5.9, 14.6), z(14.2, 5.9, 14.6)]], D, S, 0.1)
    h.dazu("eckkasten", *punkte(h, 0, (14.2, 5.8), (9.0, 5.8)), 11.0, 14.65, P, [], W)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.35), kranz_ohne=(0,), kranz_dazu=[(11.1, [h.bei(0, g + 0.02), h.f(0)[1]])], tuer=[(5, 2.4, 0.0)])


@V.haus("Huebler21", "G6mv", "416_5656")
def hue21(h):
    """Hüblerstraße 21, niedriges Landhaus mit steilem Mittelgiebel und zwei Giebelgauben unter weit überstehendem Ziegeldach. Foto Hüblerstraße 21 10-2012.jpg von Nordwesten. ANNAHME: Ost- und Südseite, Sohlbänke im Erdgeschoss (hinter der Hecke)"""
    P, S, D, HO, W = "Putz#dcbf86", "Stein#cbbd9c", "Dach#a8644a", "Glatt#5a4232", "Fensterweiss"
    A = stil(P, [(1.5, 0.9, 2.0)], sockel=1.2, stein=S, rahmen=W, b=1.0, sockelstoff=S)
    h.traufen({(0, 5): 5.9, (6, 8): 5.0, (9, 10): 6.9, (11, 13): 5.8, (14, 15): 6.9, (16, 18): 8.2, 19: 5.9})
    h.rundum(A, {2: [e(2.2, drilling=True, b=0.6, b2=0.6)], 0: [e(2.0)], 4: [e(2.2, b=1.3)], 5: [e(1.4)], 7: [e(2.0)], 11: [e(1.6), e(4.2)], 1: [], 3: [], 6: [], 8: [], 10: [], 14: [], 16: [], 18: [], 9: []})
    for x in (1.8, 2.65):
        h.dazu("fenster", 2, x, 0.7, 6.0, 7.35, S, W, "gerade", 0.1)
    K = [(-0.35, 5.25), (2.2, 9.25), (4.76, 5.25)]
    h.dazu("ortgang", 2, K, 0.65, 0.0)
    for f, x in ((0, 2.3), (4, 1.6)):
        h.dazu("zwerchhaus", f, x - 0.75, x + 0.75, 5.7, 7.3, [(x, 0.8, 6.1, 7.2)], "dreieck", 1.1, 3.2, t=0.5, stoff=D, stein=W, rahmen=W, dach=D, ueber=0.3)
    for f, xs in ((5, (1.0, 1.9)), (12, None)):
        for x in xs or (h.lang(f) / 2 - 0.45, h.lang(f) / 2 + 0.45):
            h.dazu("fenster", f, x, 0.7, 6.3, 7.5, S, W, "gerade", 0.1, fern=False)
    h.dazu("kamin", h.bei(4, 0.8, 3.0), 7.5, 10.0, f=4)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=HO, vor_=0.55), kranz_ohne=(2,), tuer=[(7, 2.0, 0.0)])


@V.haus("Huebler24", "IAgu", "414_5656")
def hue24(h):
    """Hüblerstraße 24, Villa mit dunkelgrünen Läden, Zwerchhaus und verglaster Loggia. Foto Hüblerstraße 24.jpg von Südwesten. ANNAHME: Nord- und Ostseite"""
    P, S, D, L_, W = "Putz#dfbf90", "Stein#cdb68c", "Dach#ae6243", "Glatt#1f4d3c", "Fensterweiss"
    A = stil(P, [(1.7, 0.8, 2.3), (5.9, 1.2, 2.3)], sockel=1.6, stein=S, rahmen=W, b=1.25, sockelstoff=S)
    h.traufen({(0, 3): 10.3, 4: 10.6, 5: 9.4, 6: 9.4, (7, 8): 9.2, 9: 9.8, (10, 12): 6.0, 13: 10.4})
    h.rundum(A, {4: [e(3.2)], 3: [e(2.5), e(6.5), e(10.5), e(13.4)], 5: [], 7: [], 6: [e(1.5, je={0: dict(form="rund", b=1.4), 1: dict(art="tuer", ab=6.0, bis=9.0, b=1.2, tuerglas=True, tuer=W)})],
                 8: [e(2.6, je={0: dict(b=3.6, teilung="vier", fh=2.6), 1: dict(b=3.6, teilung="vier", br=0.95, fh=1.55)})], 1: [], 10: [], 12: [], 11: [e(1.8), e(4.8)]})
    h.dazu("bruestung", [h.bei(6, 0.05, 0.0), h.bei(6, 0.05, -0.9), h.bei(6, 2.95, -0.9)], 5.9, "gitter", None, 0.95)
    h.dazu("dachplatten", [[(*h.bei(6, 0.0, 0.0), 5.9), (*h.bei(6, 0.0, -1.0), 5.9), (*h.bei(6, 2.98, -1.0), 5.9), (*h.bei(6, 2.98, 0.0), 5.9)]], S, S, 0.25)
    h.dazu("klappladen", 4, [(3.2, 1.25, 2.5, 4.8), (3.2, 1.25, 7.1, 9.4)], L_)
    h.dazu("klappladen", 6, [(1.5, 1.4, 2.5, 4.8), (1.5, 1.2, 7.0, 9.0)], L_)
    h.dazu("klappladen", 3, [(x, 1.25, y, y + 2.3) for x in (2.5, 6.5, 10.5, 13.4) for y in (2.5, 7.1)], L_, fern=False)
    F = (h.f(4)[0], h.bei(4, 5.38))
    h.dazu("zwerchhaus", F, 2.9, 7.6, 10.6, 13.0, [(4.1, 1.0, 11.1, 12.6), (6.4, 1.0, 11.1, 12.6)], "walm", 2.6, 5.0, t=0.6, stoff=P, stein=S, rahmen=W, dach=D, ueber=0.5)
    h.dazu("klappladen", (h.bei(4, 0.0, 0.6), h.bei(4, 5.38, 0.6)), [(4.1, 1.0, 11.1, 12.6), (6.4, 1.0, 11.1, 12.6)], L_, fern=False)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein="Holzbraun", vor_=0.75), kranz_ohne=(10, 11, 12), tuer=[(1, 1.0, 0.0)])


@V.haus("Huebler25", "HIRI", "416_5656")
def hue25(h):
    """Hüblerstraße 25, Villa mit vieleckigem Risalit unter eigenem Zeltdach, Bogenrelief (schlicht) und Ziegelmansarde. Foto Hüblerstraße 25.jpg von Norden. ANNAHME: West-, Süd- und Ostseite"""
    P, S, D, W = "Putz#d3cdbf", "Stein#c6bfae", "Dach#8a4a42", "Fensterweiss"
    A = stil(P, [(0.7, 0.5, 2.3), (4.9, 0.8, 2.3)], sockel=0.6, stein=S, rahmen=W, b=1.1, sockelstoff=S)
    h.traufen({(0, 11): 10.9})
    M = {**A, "oben": 7.7}
    h.rundum(A, {0: "weg", 1: "weg", 2: "weg", 3: "weg", 4: "weg", 5: [], 6: [], 8: [], 9: [e(1.3)], **{k: [e(x, gewaende=None) for x in xs] for k, xs in ((7, (2.0, 4.8, 7.6)), (10, (2.0, 4.8, 7.6, 10.4)), (11, (2.0, 5.4, 8.8, 12.2)))}})
    h.front(*h.f(0), {**M, "achsen": [e(1.7)]})
    h.dazu("mansarde", [h.f(0)[0], h.f(0)[1]], 7.7, 10.9, 0.35, D)
    h.dazu("zwerchhaus", 0, 1.1, 2.5, 8.2, 10.0, [(1.8, 0.95, 8.5, 9.8)], "pult", 0.1, 1.0, t=-0.5, stoff=D, stein=W, rahmen=W, dach=D, ueber=0.08)
    h.front(*h.f(4), {**A, "oben": 10.0, "achsen": [e(2.1, je={0: dict(b=3.2, teilung="vier", fh=2.4), 1: dict(b=3.2, teilung="vier", fh=2.6)})]})
    h.dazu("mansarde", [h.f(4)[0], h.f(4)[1]], 10.0, 10.95, 0.2, D)
    T = {**A, "oben": 13.0, "reihen": A["reihen"] + [dict(y=9.6, stoff=P, br=0.75, fh=1.9)]}
    h.front(*h.f(2), {**T, "achsen": [e(0.95, b=0.8, je={1: AUS}), e(2.55, b=0.8, je={1: AUS}), e(1.75, je={0: AUS, 1: dict(b=2.3, teilung="drei"), 2: AUS})]})
    for k in (1, 3):
        h.front(*h.f(k), {**T, "achsen": [e(0.9, b=0.7)]})
    h.dazu("steinfeld", 2, [(0.02, 0.3, 0.8, 9.0), (3.2, 3.48, 0.8, 9.0)], S, 0.12)
    h.dazu("segmentgiebel", 2, 1.75, 2.6, 8.4, 0.95, 0.10, S)
    z = lambda x, tt, y: raum(h, 2, x, tt, y)                                                       # noqa: E731
    R = [z(-1.75, 1.7, 13.0), z(-0.35, -0.5, 13.0), z(3.86, -0.5, 13.0), z(5.25, 1.7, 13.0), z(5.25, 5.0, 13.0), z(-1.75, 5.0, 13.0)]
    g = z(1.75, 2.6, 15.4)
    h.dazu("dachplatten", [[a, b, g] for a, b in zip(R, R[1:] + R[:1])], D, S)
    for a, b in ((h.f(1)[0], None), (None, h.f(3)[1])):
        p, q = (z(-1.28, 5.0, 0)[:2], a) if a is not None else (b, z(4.8, 5.0, 0)[:2])
        h.dazu("eckkasten", p, q, 10.5, 13.0, P, [], W)
    h.dazu("gesims", 12.75, 0.3, 0.3, [z(-1.28, 4.8, 0)[:2], h.f(1)[0], h.f(2)[0], h.f(2)[1], h.f(3)[1], z(4.8, 4.8, 0)[:2]], S)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.4), kranz_ohne=(0, 1, 2, 3, 4), dachloch=[(h.f(2), -1.3, 4.8, 3.5)], tuer=[(5, 1.2, 0.0)])


@V.haus("Huebler31", "FPqU", "414_5656")
def hue31(h):
    """Hüblerstraße 31, Landhaus aus Sandsteinquadern mit Schultergiebel. Foto Hüblerstraße 31 08-2012.jpg von Nordosten. ANNAHME: Ost-, Süd- und Westseite, Erdgeschoss rechts (hinter Büschen)"""
    P, S, D, W, L_ = "Quaderstein", "Stein#a89c82", "Dach#8f5a45", "Fensterweiss", "Glatt#3d3430"
    A = stil(P, [(1.5, 0.6, 1.9), (5.0, 0.9, 1.25)], sockel=1.3, stein=S, rahmen=W, b=0.9, sockelstoff=S)
    h.traufen({0: 5.0, (1, 3): 7.4, (4, 6): 6.8, (7, 9): 7.3, (10, 11): 5.2})
    h.rundum(A, {2: [e(1.9, je={0: dict(b=1.3)}), e(4.3, je={0: AUS})], 4: [e(2.0, je={1: AUS}), e(6.6, je={1: AUS})], 5: [e(2.4), e(5.4)], 6: [e(2.0, je={1: AUS}), e(5.0, je={1: AUS}), e(7.8, je={1: AUS})], 8: [e(1.8), e(4.7)], 0: [e(1.6, je={1: AUS})], 11: [e(2.6, je={1: AUS})], 1: [], 3: [], 7: [], 9: [], 10: []})
    m = 3.27
    for f in (2, 8):
        K = [(0.0, 0.0), (0.0, 0.9), (0.75, 0.9), (0.75, 1.5), (m - 0.45, 3.2), (m - 0.45, 3.8), (m + 0.45, 3.8), (m + 0.45, 3.2), (2 * m - 0.75, 1.5), (2 * m - 0.75, 0.9), (2 * m, 0.9), (2 * m, 0.0)]
        h.dazu("giebelwand", f, K, P, [(m, 0.5, 0.9, 1.9)], y=7.3, stein=S, kante=0.12, kappe=((0.35, 0.9, "kugel"), (2 * m - 0.35, 0.9, "kugel"), (m, 3.8, "kugel")))
        h.dazu("steinfeld", f, [(0.0, 2 * m, 7.15, 7.4)], S, 0.1)
    h.dazu("klappladen", 2, [(1.9, 1.3, 2.1, 4.0)], L_)
    h.dazu("sattel", feld(h, 4, -3.2, 9.5, 0.0, 7.8), 6.75, 10.5, 0.35, 0.0)
    h.dazu("giebelwand", 5, [(-0.1, 0.0), (-0.1, 0.7), (0.5, 0.7), (3.55, 3.75), (3.55, 4.1), (4.25, 4.1), (4.25, 3.75), (7.3, 0.7), (7.9, 0.7), (7.9, 0.0)], P, [(3.9, 0.9, 0.7, 2.0)], y=6.7, stein=S, kante=0.12, kappe=((3.9, 4.1, "kugel"),))
    h.dazu("zwerchhaus", 4, 4.3, 7.4, 6.7, 9.0, [(5.85, 2.4, 7.0, 8.7)], "pult", 0.4, 3.2, t=0.1, stoff=S, stein=S, rahmen=W, dach=D, ueber=0.25)
    h.dazu("zwerchhaus", 4, 1.4, 2.9, 6.7, 8.2, [(2.15, 0.8, 6.95, 8.0)], "dreieck", 0.8, 3.0, t=0.1, stoff=S, stein=S, rahmen=L_, dach=S, ueber=0.08)
    h.dazu("kamin", h.bei(4, 3.6, 3.4), 9.5, 11.6, f=4, stoff=S)
    h.dazu("kamin", h.bei(2, 5.8, 3.5), 9.3, 11.4, f=2, stoff=S)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.3), kranz_ohne=(2, 4, 5, 6, 8), ohnedach=(1,), tuer=[(0, 1.6, 0.0)])


@V.haus("Huebler35", "HKkg", "414_5656")
def hue35(h):
    """Hüblerstraße 35, Haus mit steilem Satteldach, blechgedeckten Giebelschultern, drei steinernen Giebelgauben und verglastem Vorbau. Foto Hüblerstraße 35 08-2012.jpg von Nordwesten. Zuordnung über die Reihenfolge zwischen Nr. 31 und
    Pohlandplatz. ANNAHME: Ost- und Südseite"""
    P, S, D, HO, L_ = "Putz#aa9d84", "Stein#a89e8c", "Dach#8f5748", "Glatt#33271f", "Glatt#4a2f2b"
    A = stil(P, [(1.2, 0.8, 1.6), (4.6, 0.8, 1.6)], sockel=0.9, stein=S, rahmen="Holzbraun", b=0.95, sockelstoff=S)
    h.traufen({(0, 1): 5.4, (2, 4): 4.5, (5, 6): 5.4, (7, 9): 6.7, (10, 11): 5.4})
    for k in (2, 3, 4):
        h.ohne.append(h.f(k))
    EG = {**A, "reihen": A["reihen"][:1]}
    h.rundum(A, {0: "weg", 11: [e(2.0), e(4.9)], **{k: "weg" for k in range(1, 6)}, 6: [], 7: [e(2.6)], 8: [e(2.3), e(5.3)], 9: [e(2.6)], 10: []})
    h.front(*h.f(0), {**EG, "oben": 5.4, "achsen": [e(x, b=0.9) for x in (2.0, 5.9, 8.0, 10.2)]})
    h.dazu("klappladen", 0, [(x, 0.9, 2.0, 3.6) for x in (8.0, 10.2)], L_, fern=False)
    G = (h.f(1)[0], h.f(5)[1])
    b = h.lang(G)
    h.front(*G, {**A, "oben": 5.4, "achsen": []})
    g = h.lang(11)
    # steiles Satteldach mit Giebeln an beiden Schmalseiten, First längs der Straße
    y0, yf = 5.4, 11.6
    for f, L in ((G, b), (11, g)):
        m_ = L / 2
        lo = [(m_, 0.9, 0.3, 2.1), (m_, 0.45, 3.6, 4.7)]
        h.dazu("giebelwand", f, [(-0.25, 0.0), (-0.25, 0.5), (0.25, 0.9), (m_ - 0.35, yf - y0 + 0.25), (m_ + 0.35, yf - y0 + 0.25), (L - 0.25, 0.9), (L + 0.25, 0.5), (L + 0.25, 0.0)], P, lo, y=y0, stein="Blech", kante=0.12)
    z = lambda x, tt, y: raum(h, 0, x, tt, y)                                                       # noqa: E731
    w = h.lang(0)
    h.dazu("dachplatten", [[z(0.2, -0.45, y0 - 0.1), z(w - 0.2, -0.45, y0 - 0.1), z(w - 0.2, g / 2, yf), z(0.2, g / 2, yf)], [z(w - 0.2, g + 0.3, y0 + 0.1), z(0.2, g + 0.3, y0 + 0.1), z(0.2, g / 2, yf), z(w - 0.2, g / 2, yf)]], D, HO)
    for x in (5.2, 7.6, 10.0):
        h.dazu("giebelwand", (h.bei(0, x - 0.8, -0.06), h.bei(0, x + 0.8, -0.06)), [(0.0, 0.0), (0.0, 1.5), (0.8, 2.7), (1.6, 1.5), (1.6, 0.0)], S, [(0.8, 0.8, 0.2, 1.4)], y=5.75, first=(0.8, 2.5), tiefe=3.0, stein=S, kante=0.1, rahmen="Holzbraun")
    h.dazu("holzerker", G, b / 2 - 2.0, b / 2 + 2.0, 0.4, 4.1, 1.8, 4, HO, 3, 0.9, 0.35, HO, 0.14, "Blech")
    return dict(dach=D, giebelstoff=P, grate=False, kranz=False, saum=False, ohnedach=(1, 2), tuer=[(10, 1.4, 0.0)])


@V.haus("Naumann4", "EFOT", "416_5656")
def nau4(h):
    """Naumannstraße 4, Villa im italienischen Landhausstil mit aufgesetztem Turmgeschoss, Sandsteinportal und aufgemalten Zierfeldern. Foto DD-Naumannstr-04-1.jpg von Osten. ANNAHME: Nordwest- und Südwestseite. Inschrift der Bemalung fehlt"""
    P, S, D, W, HO = "Putz#d3c48f", "Stein#c2b699", "Schiefer#5a5d60", "Fensterdunkel", "Glatt#3a332d"
    A = stil(P, [(1.4, 0.75, 2.2), (5.3, 0.75, 2.2)], sockel=1.2, stein=S, rahmen=W, b=1.0, sockelstoff=P, baender=[(1.1, 0.15, 0.08), (4.75, 0.2, 0.1), (5.6, 0.14, 0.06), (8.9, 0.2, 0.06)])
    h.traufen({(0, 3): 9.9, (4, 5): 9.8, (6, 9): 9.7})
    ge = {0: dict(dach="gerade"), 1: dict(dach="gerade")}
    h.rundum(A, {9: [e(7.0, je={0: dict(art="tuer", ab=1.5, bis=4.2, b=1.3, form="rund", tuer="Holzbraun"), 1: {}}), e(9.3), e(11.1), e(14.9)], 8: [e(2.0, je=ge), e(6.4, je=ge)], 6: [e(2.7)], 7: [], 1: [], 4: [], 2: [e(1.7), e(4.9)], 0: [e(1.6), e(4.8)], 3: [e(2.0), e(5.4)], 5: [e(1.8), e(5.3), e(8.8)]})
    h.dazu("steinfeld", 9, [(6.0, 6.3, 1.4, 4.9), (7.7, 8.0, 1.4, 4.9), (5.9, 8.1, 4.5, 4.85)], S, 0.14)
    h.dazu("giebelwand", 9, [(6.0, 0.0), (7.0, 0.75), (8.0, 0.0)], S, (), y=4.85, stein=S, kante=0.12, t=-0.12, dicke=0.12)
    h.dazu("treppe", 9, 7.0, 2.2, 1.4, 7, "vor", 0.0, S)
    for x in (2.4, 4.6):
        h.dazu("steinfeld", 9, [(x - 0.45, x + 0.45, 6.5, 8.3)], "Putz#b9a25f", 0.012, fern=False)
    h.dazu("steinfeld", 9, [(6.2, 6.42, 7.0, 8.4), (7.6, 7.82, 7.0, 8.4)], S, 0.05, fern=False)
    # Turmgeschoss, bündig mit der Seitenwand und von der Straße zurückgesetzt. Das Walmdach spart es aus
    F = [h.bei(8, 0.0), h.bei(8, 5.0), h.bei(8, 5.0, 5.2), h.bei(8, 0.0, 5.2)]
    for k in range(4):
        h.dazu("eckkasten", F[k], F[(k + 1) % 4], 9.5, 12.5, P, [((3.5, 1.7)[k], 0.9, 10.3, 11.9, "gerade")] if k < 2 else [], W)
    h.dazu("stumpf", F, 12.5, 13.7, 1.9, D, D, 0.75, False, HO)
    w, k = 17.21, (12.4 - 9.65) / 5.7
    z = lambda x, tt: raum(h, 9, x, tt, 9.65 + k * (min(x, tt, w - x, 13.5 - tt) + 0.7))             # noqa: E731
    h.dazu("dachplatten", [[z(*q) for q in Q] for Q in (((-0.7, -0.7), (w + 0.7, -0.7), (w - 5, 5), (5, 5)), ((w + 0.7, -0.7), (w + 0.7, 14.2), (w - 5, 8.5), (w - 5, 5)), ((w + 0.7, 14.2), (-0.7, 14.2), (5, 8.5), (w - 5, 8.5)),
                                                        ((-0.7, 3.6), (-0.7, -0.7), (3.6, 3.6)), ((-0.7, 14.2), (-0.7, 8.7), (4.8, 8.7)), ((5, 5), (w - 5, 5), (w - 5, 8.5), (5, 8.5)))], D, HO)
    h.dazu("holzerker", 6, 0.4, 5.0, 5.2, 8.6, 0.9, 5, HO, 3, 0.8, 0.3, HO, 0.12, D)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.25), kranz_ohne=(7, 8), kranz_dazu=[(9.7, [h.bei(8, 5.05), h.f(8)[1]])], ohnedach=(0, 1, 2), neben=[dict(bei=w, oben=-0.45) for w in ((5213.37, -186.14), (5209.65, -197.74))], tuer=[(9, 7.0, -2.2)])


@V.haus("Naumann2", "DaIr", "416_5656")
def nau2(h):
    """Naumannstraße 2, Villa in rotem Klinker mit Sandsteinecken, kleinem Turmanbau, Holzgiebel und Holzvorhalle. Foto Naumannstraße 2 01-2013.jpg von Osten. Dach nach Foto und Luftbild, das LoD2 führt es zu flach. ANNAHME: Nordwest- und
    Südwestseite"""
    K, P, S, D, HO, W = "Klinker#94574a", "Putz#d8bf8c", "Stein#c2b08a", "Schiefer#70757c", "Glatt#5a2f28", "Fensterweiss"
    A = stil(K, [(2.0, 0.85, 2.3)], sockel=1.9, stein=S, rahmen=W, b=1.0, sockelstoff=S, baender=[(1.8, 0.2, 0.1), (6.0, 0.3, 0.08)])
    h.traufen({(0, 2): 9.2, (3, 12): 7.2, (13, 15): 9.2})
    T = {**A, "oben": 9.2, "reihen": A["reihen"] + [dict(y=6.0, stoff=K, br=0.7, fh=1.9)]}
    gelb = {**A, "oben": 7.2, "reihen": [{**A["reihen"][0], "stoff": P}]}
    g = 4.6
    h.rundum(A, {12: [e(2.3, doppel=True, b=0.85), e(6.2, doppel=True, b=0.85)], 9: "weg", 10: "weg", 11: [], 0: "weg", 1: "weg", 15: "weg", 14: [], 13: [], 2: [], 7: [], 3: [e(3.8)], 4: [e(1.6)]})
    h.front(h.f(9)[0], h.bei(9, g), {**A, "oben": 7.2, "achsen": [e(1.8), e(3.6, b=0.8)]})
    h.front(h.bei(9, g), h.f(9)[1], {**gelb, "achsen": [e(1.5, b=0.8), e(3.9, je={0: dict(art="tuer", ab=2.1, bis=5.2, b=1.5, form="rund", tuer="Holzbraun")})]})
    h.front(*h.f(10), {**gelb, "achsen": [e(1.4, b=0.7)]})
    h.dazu("eckquader", (12, 11, 5, 6), S)
    for k in (15, 0, 1):
        h.front(*h.f(k), {**T, "achsen": [e(h.lang(k) / 2, **(dict(doppel=True, b=0.75) if k == 0 else dict(b=0.6)))]})
    h.dazu("eckquader", (0, 1), S)
    h.dazu("steinfeld", 0, [(0.4, 2.5, 5.5, 6.2)], S, 0.08)
    # Turmdach mit Vorbau
    F = feld(h, 12, 9.0, 14.3, -0.35, 4.6)
    for k in (1, 2, 3):
        h.dazu("eckkasten", F[k], F[(k + 1) % 4], 7.0, 9.2, K, [], W)
    h.dazu("stumpf", F, 9.2, 11.6, 1.8, D, "Blech", 0.4)
    h.dazu("stumpf", feld(h, 12, 10.1, 13.0, -1.8, 2.2), 9.2, 11.0, 1.3, D, "Blech", 0.4)
    h.dazu("zwerchhaus", 0, 0.95, 1.95, 9.6, 10.5, [(1.45, 0.5, 9.75, 10.4, "rund")], "segment", 0.3, 1.2, t=0.35, stoff=HO, stein=HO, rahmen=W, dach="Blech", ueber=0.1)
    # Hauptdach aus Walmflächen, davor der Giebel über der Vorhalle
    h.dazu("stumpf", feld(h, 12, 0.0, 14.2, 0.0, 13.8), 7.2, 10.9, 3.9, D, "Blech", 0.5)
    h.dazu("stumpf", feld(h, 12, -2.75, 17.5, 7.3, 13.8), 7.25, 10.2, 3.1, D, "Blech", 0.5)
    h.dazu("stumpf", feld(h, 12, 3.8, 17.5, 8.0, 15.0), 7.2, 10.5, 3.3, D, "Blech", 0.5)
    G = feld(h, 12, -2.75, 6.0, 2.83, 2.83 + 10.94 - g)
    h.dazu("sattel", G, 7.5, 10.7, 0.5, 0.8, D, HO)
    m = (10.94 - g) / 2
    h.dazu("giebelwand", (h.bei(9, g), h.f(9)[1]), [(0.0, 0.0), (0.0, 0.3), (m, 3.45), (2 * m, 0.3), (2 * m, 0.0)], P, [(m - 0.5, 0.75, 0.3, 2.1, "rund"), (m + 0.5, 0.75, 0.3, 2.1, "rund")], y=7.2, stein=S, kante=0.0)
    h.dazu("ortgang", (h.bei(9, g), h.f(9)[1]), [(-0.5, 7.0), (m, 10.72), (2 * m + 0.5, 7.0)], 0.8, 0.0, sprengwerk=True, holz=HO)
    h.dazu("laube", 9, 4.4, 9.4, 1.9, 2.4, 2.9, 3, "docken", HO, ("pult", D, 0.8), kragen=False, unterbau=S)
    for x, tt in ((1.0, 4.9), (5.6, 5.0)):
        h.dazu("kamin", raum(h, 12, x, tt, 0)[:2], 9.0, 11.9, f=12)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.35), kranz_ohne=(9, 10), ohnedach=(0,), ohnegiebel=(0,), tuer=[(9, 8.5, -2.4)])


@V.haus("Naumann5", "00pg", "416_5656")
def nau5(h):
    """Naumannstraße 5, linker Teil der Rathausgruppe: Treppengiebel mit Glockenstuhl, Maßwerkportal und eingeschossiger Verbindungsgang. Foto 2022120407 Rathaus Blasewitz Zentralperspektive 2022.jpg von Südwesten. ANNAHME: Hofseite.
    Gedenktafel und Schriften fehlen"""
    P, S, D, W = "Putz#d6c68c", "Stein#ab9b74", "Dach#a5573c", "Fensterweiss"
    A = stil(P, [(0.6, 0.7, 1.9), (4.0, 0.8, 2.1)], sockel=0.6, stein=S, rahmen=W, b=1.2, sockelstoff=S, baender=[(3.6, 0.14, 0.05)])
    h.traufen({(0, 2): 7.9, 3: 3.6, (4, 7): 3.6, (8, 9): 8.6, (10, 11): 7.9})
    h.rundum(A, {1: "weg", 3: "weg", 2: [], 0: [e(x) for x in (2.2, 5.6, 9.0, 12.4)], 11: [e(2.2), e(6.2)], 9: [e(2.0), e(5.4)], 4: [], 5: [e(x, je={1: AUS}) for x in (1.6, 4.6)], 6: [], 7: [e(2.2, je={1: AUS})], 8: [], 10: []})
    m = 4.25
    kl = lambda x: e(x, b=0.55, je={0: dict(fh=1.2), 1: dict(fh=1.1)})                              # noqa: E731
    h.front(*h.f(1), {**A, "oben": 7.9, "achsen": [kl(1.4), kl(7.1), e(m, je={0: dict(art="tuer", ab=0.7, bis=3.0, b=1.5, form="korb", tuer="Holzbraun"), 1: AUS}), e(m - 0.95, b=1.0, je={0: AUS, 1: dict(fh=2.2)}), e(m + 0.95, b=1.0, je={0: AUS, 1: dict(fh=2.2)})]})
    h.dazu("steinfeld", 1, [(m - 1.5, m - 0.95, 0.6, 3.6), (m + 0.95, m + 1.5, 0.6, 3.6), (m - 1.5, m + 1.5, 3.3, 3.75)], S, 0.14)
    h.dazu("giebelwand", 1, [(m - 1.5, 0.0), (m - 0.6, 0.75), (m, 1.7), (m + 0.6, 0.75), (m + 1.5, 0.0)], S, (), y=3.7, stein=S, kante=0.06, t=-0.12, dicke=0.14, kappe=((m, 1.7, "kugel"),))
    K = stufen(m, [(4.29, 0.7), (3.1, 2.4), (2.4, 4.3), (1.1, 6.6)])
    h.dazu("giebelwand", 1, K, P, [(m, 0.9, 0.8, 2.4, "rund"), (m, 1.1, 4.5, 6.3, "rund")], y=7.85, stein=S, kante=0.14)
    F = feld(h, 1, 0.0, 8.55, 0.1, 14.8)
    h.dazu("sattel", [F[1], F[2], F[3], F[0]], 7.95, 13.1, 0.35, 0.0, D, S)
    h.dazu("giebelwand", 11, [(0.0, 0.0), (m, 5.1), (8.5, 0.0)], P, [(m, 1.0, 1.0, 2.6)], y=7.9, stein=S, kante=0.0)
    h.dazu("giebelwand", (h.bei(1, m - 1.1, 0.0), h.bei(1, m + 1.1, 0.0)), [(0.0, 0.0), (1.1, 1.3), (2.2, 0.0)], S, (), y=14.4, stein=S, kante=0.1, kappe=((1.1, 1.3, "kugel"),))
    h.dazu("steinfeld", 1, [(m + x - 0.14, m + x + 0.14, 8.0, y) for x, y in ((-2.1, 12.0), (-0.95, 12.3), (0.95, 12.3), (2.1, 12.0))], S, 0.1)
    # zurückgesetzter Trakt mit zwei Achsen und Treppengiebel nach Südosten
    q = 7.4
    h.front(h.f(3)[0], h.bei(3, q), {**A, "oben": 8.6, "achsen": [e(1.9), e(5.3)]})
    Q = feld(h, 3, 0.0, q, 0.0, 10.9)
    h.dazu("eckkasten", Q[1], Q[2], 3.4, 8.6, P, [], W)
    h.dazu("sattel", Q, 8.6, 13.2, 0.4, 0.0, D, S)
    M = 5.45
    h.dazu("giebelwand", (Q[1], Q[2]), stufen(M, [(5.5, 0.8), (4.2, 1.9), (3.0, 3.2), (1.8, 4.5), (0.7, 5.9)]), P, [(M, 0.8, 1.2, 2.6, "rund")], y=8.55, stein=S, kante=0.14, kappe=((M, 5.9, "kugel"),))
    for x in (1.9, 5.3):
        h.dazu("zwerchhaus", 3, x - 0.55, x + 0.55, 9.6, 10.7, [(x, 0.6, 9.8, 10.55)], "dreieck", 0.6, 2.2, t=0.9, stoff=D, stein=S, rahmen=W, dach=D, ueber=0.12)
    # Verbindungsgang
    L_ = h.lang(3) - q
    G = (h.bei(3, q), h.f(3)[1])
    B = stil(S, [(0.6, 0.65, 1.7)], sockel=0.6, stein=S, rahmen=W, b=0.75, sockelstoff=S)
    c = 5.3
    h.front(*G, {**B, "oben": 3.4, "achsen": [e(x, gewaende=None) for x in (0.8, 1.7, 2.6, 3.5, 7.1, 8.0, 8.9, 9.8)] + [e(c, je={0: dict(art="tuer", ab=0.8, bis=3.0, b=1.7, form="rund", tuer="Holzbraun")})]})
    h.dazu("sattel", [G[0], G[1], *feld(h, 3, q, h.lang(3), 0.0, 7.0)[2:]], 3.4, 5.6, 0.35, 0.0, D, S)
    h.dazu("giebelwand", G, [(c - 1.7, 0.0), (c - 1.7, 0.3), (c, 1.8), (c + 1.7, 0.3), (c + 1.7, 0.0)], S, (), y=3.3, first=(c, 1.6), tiefe=3.0, stein=S, kante=0.12, t=-0.35, dicke=0.5, kappe=((c, 1.8, "kugel"),))
    N = feld(h, 3, q, h.lang(3), 0.0, 7.0)[1:3]                                                   # Giebel am freien Ende des Gangs
    h.dazu("giebelwand", N, [(0.0, 0.0), (math.dist(*N) / 2, 2.15), (math.dist(*N), 0.0)], P, (), y=3.4, stein=S, kante=0.0)
    h.dazu("steinfeld", G, [(c - 1.7, c - 1.0, 0.0, 3.4), (c + 1.0, c + 1.7, 0.0, 3.4)], S, 0.35)
    h.dazu("treppe", G, c, 2.4, 0.7, 4, "vor", 0.3, S)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.25), kranz_ohne=(1, 3, 4, 5, 6, 7, 11), ohnedach=(0, 1, 2, 3), ohnegiebel=(0, 1, 2, 3), tuer=[(1, m, 0.0), (3, q + c, -1.6)])


@V.haus("Naumann5a", "Ctf9", "416_5656")
def nau5a(h):
    """Naumannstraße 5, rechter Teil der Rathausgruppe: Hauptbau mit Eckerkerturm unter geschweifter Ziegelhaube. Foto 2022120407 Rathaus Blasewitz Zentralperspektive 2022.jpg von Südwesten, Gauben der Südostseite nach dem Luftbild. ANNAHME:
    Fenster der Südost- und Hofseite. Schriftzug fehlt, statt der Figur zwischen den oberen Fenstern eine schlichte Konsole"""
    P, S, D, W = "Putz#cdb982", "Stein#a59570", "Dach#a5573c", "Fensterweiss"
    A = stil(P, [(1.0, 0.7, 2.0, dict(form="segment", b=1.35)), (4.3, 0.8, 2.0)], sockel=0.9, stein=S, rahmen=W, b=1.3, sockelstoff=S, baender=[(3.9, 0.16, 0.06)])
    h.traufen({(0, 1): 7.7, 2: 7.7, 3: 7.7, 4: 10.6, 5: 9.6})
    ob = dict(y=7.6, stoff=P, br=0.7, fh=1.9)
    C = {**A, "reihen": A["reihen"] + [ob]}
    h.rundum(A, {3: [e(2.4), e(5.6), e(8.8)], 2: [e(2.4), e(5.4), e(8.4)], 0: [e(1.7), e(4.4)], 1: [], 4: "weg", 5: "weg"})
    h.front(*h.f(4), {**C, "oben": 10.6, "achsen": [e(x) for x in (3.4, 6.6, 9.8, 13.0, 15.6)]})
    h.front(*h.f(5), {**A, "oben": 7.65, "achsen": [e(x) for x in (2.2, 5.6, 9.0, 12.4, 14.9)]})
    w = h.lang(3)
    h.dazu("giebelwand", 3, [(0.0, 0.0), (0.0, 0.4), (3.4, 3.3), (w, 3.3), (w, 0.0)], P, [(x, 0.75, 0.7, 2.6) for x in (4.0, 4.95, 5.9, 7.6, 8.55, 9.5)], y=7.65, stein=S, kante=0.0)
    h.dazu("steinfeld", 3, [(6.45, 7.05, 7.3, 7.8), (6.55, 6.95, 7.0, 7.3), (3.5, 10.0, 8.0, 8.2), (3.5, 10.0, 10.35, 10.6)], S, 0.12)
    h.dazu("eckquader", (3,), S)
    # Dach: links steil bis zur niedrigen Traufe, rechts flacher, vorn abgewalmt
    z = lambda x, tt, y: raum(h, 3, x, tt, y)                                                       # noqa: E731
    a, b = (5.0, 3.6, 14.4), (5.0, 13.2, 14.4)
    platten = [[z(-0.4, -0.45, 7.75), z(3.3, -0.45, 10.9), z(*a), z(*b), z(-0.4, 17.3, 7.75)], [z(3.3, -0.45, 10.9), z(w + 0.4, -0.45, 10.9), z(*a)], [z(w + 0.4, -0.45, 10.6), z(w + 0.4, 17.4, 10.6), z(*b), z(*a)], [z(w + 0.4, 17.4, 10.6), z(-0.4, 17.3, 7.75), z(*b)]]
    h.dazu("dachplatten", platten, D, S)
    h.dazu("wand_bis_dach", 5, 7.65, platten, P)
    h.dazu("stumpf", feld(h, 3, -2.4, 4.0, 10.8, 16.9), 7.7, 11.6, 2.6, D, D, 0.4)
    for x in (4.6, 8.4, 12.2):
        h.dazu("zwerchhaus", 4, x - 0.7, x + 0.7, 10.9, 12.1, [(x, 0.8, 11.1, 11.95)], "dreieck", 0.9, 3.4, t=0.5, stoff=D, stein=S, rahmen=W, dach=D, ueber=0.15)
    # Eckerkerturm an der Südecke
    h.dazu("turm", raum(h, 3, w - 0.9, 0.7, 0)[:2], 2.0, 10.9, seiten=8, nach=230, y0=3.4, kragen=1.2, reihen=[(4.9, 2.1, 1.0), (8.2, 1.9, 1.0)], wo=(230, 185, 140), stoff=S, stein=S, rahmen=W, helmstoff=D,
           helm=[(1.22, 0.0), (1.05, 0.5), (0.86, 1.3), (0.66, 2.3), (0.55, 3.0), (0.60, 3.15), (0.50, 3.7), (0.28, 4.4), (0.05, 5.0)], spitze=3.2, sockel=False)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.3), kranz_ohne=(3,), kranz_dazu=[(10.95, [h.bei(3, 3.5), h.f(3)[1]])], ohnedach=(0,), ohnegiebel=(0,), tuer=[(5, 7.3, 0.0)])


@V.haus("Justinen1", "DWWg", "416_5656")
def jus1(h):
    """Justinenstraße 1, Eckhaus zur Berggartenstraße in rosa Klinker mit Sandsteinbändern, Sprengwerkgiebeln und Freitreppe. Foto Justinenstraße 1 Dresden.JPG von Norden. Dächer nach Foto und Luftbild. ANNAHME: Hofseite. Schriften und Bildfelder
    fehlen, an ihrer Stelle stehen glatte Steinfelder"""
    K, S, D, W, HO = "Klinker#b08a76", "Stein#b3a68c", "Schiefer#62676c", "Holzbraun", "Glatt#5d352a"
    A = stil(K, [(1.7, 0.7, 2.5, dict(form="segment")), (5.9, 0.8, 2.3)], sockel=1.5, stein=S, rahmen=W, b=1.05, sockelstoff=S, baender=[(4.7, 0.75, 0.08), (5.7, 0.2, 0.16)])
    h.traufen({(0, 5): 12.3, (6, 8): 9.7, 9: 10.6, (10, 15): 9.7, (16, 18): 11.6, (19, 24): 9.7, 25: 10.6, (26, 28): 9.7, 29: 12.3})
    G = {**A, "reihen": A["reihen"] + [dict(y=10.0, stoff=K, br=0.7, fh=1.9)]}
    ga = lambda x: e(x, je={1: dict(dach="dreieck"), 2: dict(form="rund", b=1.2)})                   # noqa: E731
    h.rundum(A, {7: [e(1.6), e(4.1), e(6.6)], 27: [e(1.5), e(4.0), e(6.5)], 5: "weg", 29: "weg", 9: "weg", 25: "weg", 2: "weg", 0: [], 1: [], 3: [], 4: [], 6: [], 8: [], 10: [], 12: [], 13: [], 21: [], 24: [], 26: [], 28: [],
                 14: [e(1.8), e(4.6)], 15: [e(1.8), e(4.8)], 19: [e(2.0), e(5.0)], 22: [e(1.8), e(4.4)], 17: [], 16: [e(1.1)], 18: [e(1.6)], 11: [e(1.1)], 20: [e(1.6)], 23: [e(1.6)]})
    for k, oben in ((5, 12.3), (29, 12.3), (9, 10.6), (25, 10.6)):
        x = h.lang(k) / 2
        B = G if oben > 12 else A
        h.front(*h.f(k), {**B, "oben": oben, "achsen": [ga(x)]})
        for y in (2.6, 3.9, 6.9, 8.4) + ((10.4, 11.6) if oben > 12 else (9.8,)):
            h.dazu("steinfeld", k, [(0.0, x - 0.95, y, y + 0.22), (x + 0.95, 2 * x, y, y + 0.22)], S, 0.02, fern=False)
        h.dazu("eckquader", (k,), S)
        quergiebel(h, k, 0.0, 2 * x, oben, oben + 2.15, 6.0 if oben > 12 else 4.0, K, 9.2, holz=HO, loecher=() if oben > 12 else [(x, 1.1, 0.05, 1.25, "rund")])
    for k in (7, 27):
        for y in (2.6, 3.9, 6.9, 8.4):
            xs = (1.6, 4.1, 6.6) if k == 7 else (1.5, 4.0, 6.5)
            r = [0.0] + [v_ for x in xs for v_ in (x - 0.7, x + 0.7)] + [h.lang(k)]
            h.dazu("steinfeld", k, [(r[i], r[i + 1], y, y + 0.22) for i in range(0, len(r), 2)], S, 0.02, fern=False)
    # Mitte mit Freitreppe
    x = h.lang(2) / 2
    h.front(*h.f(2), {**A, "oben": 12.3, "achsen": [e(x, je={0: dict(art="tuer", ab=1.8, bis=4.8, b=2.0, form="rund", tuer=HO), 1: dict(dach="dreieck", b=1.3)})]})
    h.dazu("steinfeld", 2, [(0.1, x - 1.05, 1.5, 4.7), (x + 1.05, 2 * x - 0.1, 1.5, 4.7), (x - 0.7, x + 0.7, 10.3, 12.0)], S, 0.1)
    for k in (1, 3):
        c = h.lang(k) / 2
        h.dazu("steinfeld", k, [(c - 0.75, c + 0.75, 9.3, 10.6)], S, 0.07)
    h.dazu("treppe", 2, x, 3.0, 1.75, 9, "vor", 0.0, S)
    quergiebel(h, 2, 0.35, 2 * x - 0.35, 13.0, 14.7, 4.0, K, 12.0, holz=HO)
    h.dazu("eckkasten", h.bei(2, 0.35), h.bei(2, 2 * x - 0.35), 12.2, 13.05, K, [], W)
    # Dächer: zwei Flügel als Satteldach, dazwischen der hohe Mittelteil
    for k, x0, x1 in ((7, -2.0, 12.7), (27, -7.7, 10.2)):
        F = feld(h, k, x0, x1, 0.0, 9.0)
        h.dazu("sattel", F, 9.7, 13.3, 0.5, 0.3, D, HO)
        xg = 2.9 if k == 7 else 5.4
        h.dazu("zwerchhaus", k, xg - 0.75, xg + 0.75, 9.9, 11.7, [(xg, 0.85, 10.3, 11.5)], "dreieck", 1.0, 3.6, t=0.35, stoff=HO, stein=HO, rahmen=W, dach=D, ueber=0.35, fern=False)
        e_ = (F[1], F[2]) if k == 7 else (F[3], F[0])
        h.dazu("giebelwand", e_, [(0.0, 0.0), (4.5, 3.55), (9.0, 0.0)], K, [(4.5, 1.0, 0.8, 2.0, "rund")] if k == 27 else [], y=9.7, kante=0.0)
    F = feld(h, 7, 12.4, 15.2, 1.8, 9.3)                                                            # schmalerer Kopf des Flügels zur Berggartenstraße
    h.dazu("sattel", F, 9.7, 12.7, 0.5, 0.3, D, HO)
    h.dazu("giebelwand", (F[1], F[2]), [(0.0, 0.0), (3.75, 2.95), (7.5, 0.0)], K, [(3.75, 1.0, 0.6, 1.8, "rund")], y=9.7, kante=0.0)
    z = lambda x_, tt, y: raum(h, 2, x_, tt, y)                                                     # noqa: E731
    h.dazu("dachplatten", [[z(-2.6, -0.5, 12.2), z(6.5, -0.5, 12.2), z(6.8, 7.5, 14.5), z(-3.0, 7.5, 14.5)], [z(7.6, 18.4, 11.6), z(-3.8, 18.4, 11.6), z(-3.0, 7.5, 14.5), z(6.8, 7.5, 14.5)]], D, HO)
    for a, b in (((6.2, 1.0), (7.4, 17.8)), ((-3.6, 17.8), (-2.4, 1.0))):
        h.dazu("eckkasten", z(*a, 0)[:2], z(*b, 0)[:2], 9.5, 12.2, K, [], W)
    return dict(dach=D, giebelstoff=K, kranz=dict(stein=S, vor_=0.3), kranz_ohne=(5, 9, 25, 29), ohnedach=(0,), ohnegiebel=(0,), tuer=[(2, x, -3.0)])


@V.haus("Justinen4", "EuRx", "416_5656")
def jus4(h):
    """Justinenstraße 4, gelbe Villa mit weitem Dachüberstand und zweigeschossiger verglaster Holzveranda. Foto Justinenstraße 4 01-2013.jpg von Südosten. ANNAHME: Seiten- und Rückfront"""
    P, S, D, HO, W = "Putz#dcb566", "Stein#c9b98c", "Dach#8a5a48", "Glatt#3f332d", "Fensterweiss"
    A = stil(P, [(1.4, 0.8, 2.1), (5.5, 0.9, 1.9)], sockel=1.2, stein=S, rahmen=W, b=1.05, sockelstoff=S, baender=[(5.0, 0.2, 0.08)])
    ge = {0: dict(dach="dreieck")}
    h.rundum(A, {8: [e(2.2, je=ge), e(4.8, je=ge)], 10: [], 9: [], 11: [e(1.3)], 12: [], 13: [e(x) for x in (1.6, 4.4, 7.4, 10.2)], 7: [e(x) for x in (1.8, 4.6, 7.4, 9.8)], 2: [], 6: [], 1: [e(1.35)], 5: [e(1.3)], 3: [e(1.3)]})
    h.dazu("holzerker", 10, 0.15, 4.95, 0.6, 8.4, 1.5, 5, HO, 3, 0.9, 0.35, HO, 0.14, D)
    h.dazu("steinfeld", 10, [(0.1, 5.0, 4.6, 5.4)], HO, 1.55)
    h.dazu("zwerchhaus", 8, 2.6, 4.4, 10.0, 11.4, [(3.5, 1.1, 10.25, 11.25)], "walm", 0.9, 2.6, t=0.4, stoff=HO, stein=HO, rahmen=W, dach=D, ueber=0.3)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=HO, vor_=0.8), tuer=[(12, 0.8, 0.0)])


@V.haus("Justinen6", "BSRd", "414_5656")
def jus6(h):
    """Justinenstraße 6, Reformstilvilla mit offener Eckloggia und Segmentgiebel. Foto Justinenstraße 6 09-2012.jpg von Süden. ANNAHME: Nordost- und Rückseite, Erdgeschoss des Risalits (hinter Bäumen)"""
    P, S, D, HO, W = "Putz#dcbd98", "Stein#cbb794", "Dach#b0654a", "Holzbraun", "Fensterweiss"
    A = stil(P, [(1.2, 0.6, 2.2), (5.2, 0.8, 2.1)], sockel=1.1, stein=S, rahmen=W, b=1.15, sockelstoff=P, baender=[(1.0, 0.25, 0.1), (4.7, 0.14, 0.04)])
    h.traufen({(0, 13): 9.3})
    g = 4.7
    h.rundum(A, {10: "weg", 9: [e(1.9, je={1: AUS}), offen(2.6, 1.9, {1: (6.0, 8.4)})], 12: [e(2.0)], 11: [], 7: [e(1.6)], 13: [e(x) for x in (1.8, 5.2, 8.6, 12.0)], 0: [e(2.0), e(5.0), e(7.6)], 2: [e(1.6), e(4.1)], 3: [e(1.8), e(4.4)], 1: [], 4: [], 6: [], 8: [], 5: [e(1.25)]})
    h.front(h.f(10)[0], h.bei(10, g), {**A, "oben": 9.3, "achsen": [e(2.5, je={0: dict(b=2.6, teilung="drei"), 1: AUS}), offen(2.4, 3.7, {1: (6.0, 8.4)})]})
    h.front(h.bei(10, g), h.f(10)[1], {**A, "oben": 9.3, "achsen": [e(x) for x in (1.2, 3.15, 5.1)]})
    # Loggiaraum: Rückwände, Boden, Decke
    zi = "Putz#cfa684"
    h.dazu("eckkasten", raum(h, 10, 0.3, 2.4, 0)[:2], raum(h, 10, g - 0.3, 2.4, 0)[:2], 5.8, 8.6, zi, [(2.0, 1.2, 6.0, 8.0, "gerade")], W)
    h.dazu("eckkasten", raum(h, 10, g - 0.32, 2.4, 0)[:2], raum(h, 10, g - 0.32, 0.02, 0)[:2], 5.8, 8.6, zi, [], W)
    for y in (5.75, 8.6):
        h.dazu("dachplatten", [[raum(h, 10, x, tt, y) for x, tt in ((0.2, 0.2), (g - 0.2, 0.2), (g - 0.2, 3.7), (0.2, 3.7))]], zi, zi, 0.08)
    h.dazu("steinfeld", 10, [(-0.05, g, 5.85, 6.05)], S, 0.1)
    h.dazu("steinfeld", 9, [(0.3, 3.95, 5.85, 6.05)], S, 0.1)
    w = 11.0 - g
    h.dazu("zwerchhaus", 10, g + 0.02, 10.98, 9.2, 11.2, [(g + x, 1.05, 9.4, 10.95) for x in (1.2, 3.15, 5.1)], "segment", 1.9, 7.0, t=0.0, stoff=P, stein=S, rahmen=W, dach="Glatt#8b988c", ueber=0.4)
    h.dazu("steinfeld", (h.bei(10, g), h.bei(10, 11.0)), [(0.0, w, 11.1, 11.3)], "Holzbraun", 0.35)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=HO, vor_=0.7), kranz_ohne=(10,), kranz_dazu=[(9.3, [h.f(10)[0], h.bei(10, g)])], tuer=[(5, 1.25, 0.0)])


@V.haus("Justinen10", "Gajv", "414_5656")
def jus10(h):
    """Justinenstraße 10, weiße Villa mit Muschelgiebeln, Dachtürmchen und steilem Schieferturm. Foto Justinenstraße 10 09-2012.jpg von Südosten. ANNAHME: rückwärtige Seiten, Teile hinter den Bäumen"""
    P, S, D, W = "Putz#dadad4", "Stein#c3c1b8", "Schiefer#5f666e", "Fensterweiss"
    A = stil(P, [(1.4, 0.8, 2.2), (5.2, 0.9, 1.8)], sockel=1.2, stein=S, rahmen=W, b=1.0, sockelstoff=S)
    E1 = {1: AUS}
    h.traufen({0: 9.4, (1, 2): 5.7, 3: 7.4, 4: 7.0, (5, 7): 5.3, 8: 6.5, (9, 13): 7.6, (14, 17): 5.7, 18: 7.7, (19, 21): 7.8, 22: 10.4, 23: 9.8})
    h.rundum(A, {16: [e(2.9, je=E1)], 15: [e(1.6, je=E1), e(4.0, je=E1)], 17: [], 14: [e(1.3, je=E1)], 18: [e(1.82, je={0: dict(doppel=True, b=0.8), 1: dict(doppel=True, b=0.75)})], 19: [], 20: [], 21: [e(1.6), e(3.9)], 22: [e(1.6, je={1: dict(br=1.0)})],
                 23: [e(1.5), e(3.8)], 0: [], 1: [e(1.7, je=E1)], 2: [e(1.2, je=E1)], 3: [], 4: [e(1.3), e(3.2)], 5: [], 6: [e(1.4, je=E1)], 7: [], 8: [e(2.0, je=E1), e(4.6, je=E1)], 9: [e(2.0)], 10: [], 12: [], 11: [e(1.6), e(3.9)], 13: [e(2.0)]})
    def muschel(f, y, b, hoch, tief):
        m = b / 2
        K = schweif(m, [(m, 0.0), (m, 0.5), (m * 0.82, 0.9, -0.2), (m * 0.42, hoch * 0.6, 0.35), (m * 0.36, hoch * 0.66), (m * 0.36, hoch * 0.86), (0.0, hoch, 0.4)])
        h.dazu("giebelwand", f, K, P, [], y=y, first=(m, hoch * 0.62), tiefe=tief, stein=S, kante=0.14, kappe=((m, hoch, "kugel"),))
        h.dazu("steinfeld", f, [(m * 0.5, m * 1.5, y + hoch * 0.64, y + hoch * 0.68)], S, 0.14)
        h.dazu("knauf", h.bei(f, m, 0.15), y + hoch + 0.2, fern=False)
    muschel(18, 7.7, 3.64, 4.9, 3.5)
    muschel(23, 9.8, 5.29, 5.4, 3.0)
    muschel(21, 7.8, 5.38, 4.2, 3.5)
    # Dachtürmchen über dem niedrigen linken Teil
    h.dazu("zwerchhaus", 16, 2.2, 3.6, 5.9, 7.7, [(2.9, 0.75, 6.3, 7.5)], "walm", 0.1, 1.4, t=0.35, stoff=P, stein=S, rahmen=W, dach=D, ueber=0.1)
    h.dazu("stumpf", [h.bei(16, 2.2, 0.35), h.bei(16, 3.6, 0.35), h.bei(16, 3.6, 1.75), h.bei(16, 2.2, 1.75)], 7.75, 9.5, 0.62, D, D, 0.25)
    # Schieferturm
    F = feld(h, 16, 10.35, 13.3, 7.62, 10.4)
    for k in range(4):
        h.dazu("eckkasten", F[k], F[(k + 1) % 4], 10.0, 10.9, P, [], W)
    h.dazu("stumpf", F, 10.9, 15.2, 1.05, D, "Blech", 0.4, True)
    h.dazu("knauf", raum(h, 16, 11.8, 9.0, 0)[:2], 15.2)
    h.dazu("kamin", raum(h, 16, 6.8, 9.5, 0)[:2], 10.5, 13.2, f=16, stoff=S)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.35), kranz_ohne=(18, 21, 23), tuer=[(17, 0.9, 0.0)])


@V.haus("Preller19", "BbHt", "414_5656")
def pr19(h):
    """Prellerstraße 19, Landhaus mit Fachwerkgiebel unter Schopfwalm, verschiefertem Erker und großem Bogenfenster. Foto Prellerstraße 19 09-2012.jpg von Westen. ANNAHME: Nordost-, Südost- und Südwestseite"""
    P, S, D, HO, L_, W = "Putz#e0ded2", "Stein#b2aa9a", "Dach#6a5a50", "Glatt#33302a", "Glatt#2f4a3f", "Fensterweiss"
    A = stil(P, [(1.0, 0.8, 2.2), (5.0, 0.8, 2.3)], sockel=0.9, stein=S, rahmen=W, b=1.1, sockelstoff=P)
    h.traufen({(0, 7): 10.0})
    h.rundum(A, {1: "weg", 0: [e(x) for x in (2.2, 6.0, 9.8, 13.6, 17.0)], 2: [e(x) for x in (2.0, 5.6, 9.4, 13.2)], 3: [], 5: [e(1.3)], 6: [], 4: [e(1.6)], 7: [e(2.1)]})
    b = 8.95
    m = b / 2
    h.front(*h.f(1), {**A, "oben": 8.9, "achsen": [e(1.8, je={0: dict(b=1.3, form="rund", br=0.5, fh=2.1), 1: AUS}), e(6.0, je={0: dict(b=3.7, form="korb", br=0.3, fh=2.9, teilung="drei"), 1: dict(b=1.25)})]})
    h.dazu("klappladen", 1, [(6.0, 1.25, 5.8, 8.1)], L_)
    h.dazu("bug", 1, 0.35, 3.25, 1.05, 4.3, 8.3, {k: (0.95 if k == 1 else 0.75, 5.6, 7.6, "gerade") for k in range(3)}, D, 3, None, (D, 9.7, 0.0))
    bal = [(0.0, 0.1, b, 0.1), (0.0, 0.95, b, 0.95), (1.7, 2.75, b - 1.7, 2.75)] + [(x, 0.1, x, 1.3 + min(x, b - x) * 0.98 if min(x, b - x) < 1.5 else 2.7) for x in (0.1, 1.0, 1.9, 2.8, 3.55, 5.4, 6.15, 7.05, 7.95, b - 0.1)]
    h.dazu("giebelwand", 1, [(0.0, 0.0), (0.0, 1.1), (1.85, 2.95), (b - 1.85, 2.95), (b, 1.1), (b, 0.0)], P, [(m, 1.6, 1.05, 2.45)], y=8.9, fach=bal, holz=HO, stein=HO, kante=0.0)
    h.dazu("ortgang", 1, [(-0.7, 9.3), (1.9, 11.85), (b - 1.9, 11.85), (b + 0.7, 9.3)], 0.8, 0.0, holz=HO)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=HO, vor_=0.6), kranz_ohne=(1,), walm=[(1, 11.8, 1.1, 1.6, b - 1.6, 14.7)], tuer=[(7, 2.1, 0.0)])


@V.haus("Preller21", "BGp3", "414_5656")
def pr21(h):
    """Prellerstraße 21, Klinkervilla unter hohem Schopfwalmdach mit Kastengaube und Vorbau mit Balkon. Foto Prellerstraße 21 01-2013.jpg von Nordwesten. ANNAHME: Dachfarbe (im Foto verschneit), Erdgeschoss (hinter Sträuchern), übrige Seiten"""
    K, S, D, HO, W = "Klinker#8a6c50", "Stein#a5855c", "Schiefer#5b5a5a", "Glatt#3a2c26", "Fensterweiss"
    A = stil(K, [(1.4, 0.8, 2.2, dict(form="segment"))], sockel=1.2, stein=S, rahmen=W, b=1.1, sockelstoff=S)
    h.traufen({0: 5.6, 1: 5.6, (2, 4): 7.2, (5, 10): 7.2, (11, 12): 10.0, 13: 7.2})
    zw = {**A, "reihen": A["reihen"] + [dict(y=5.4, stoff=K, br=0.9, fh=1.9, form="segment")]}
    h.rundum(A, {**{k: "weg" for k in range(5, 13)}, 0: [e(2.0), e(5.8)], 1: [], 2: [], 3: [e(1.2)], 4: [e(2.6)], 13: [e(x) for x in (2.2, 5.6, 9.0, 12.2)]})
    h.front(*h.f(12), {**zw, "oben": 10.0, "achsen": [e(1.8), e(5.3), e(8.8)]})
    h.front(*h.f(11), {**zw, "oben": 10.0, "achsen": []})
    h.front(*h.f(10), {**A, "oben": 7.2, "achsen": [e(2.6)]})
    F = paar(h, 9, -4.4, 6.4)
    h.front(*F, {**A, "oben": 5.6, "achsen": [e(5.4), e(8.6), e(2.6)]})
    V_ = [raum(h, 9, x, tt, 0)[:2] for x, tt in ((-3.5, 0.0), (-3.5, -1.0), (0.0, -1.0), (0.0, 0.0))]
    for k in range(3):
        h.front(V_[k], V_[k + 1], {**A, "oben": 4.9, "achsen": [e(1.0), e(2.5)] if k == 1 else []})
    h.dazu("altan", V_, 5.0, "gitter", S)
    lo = [(x, 1.1, 0.75, 2.65, "segment") for x in (5.4, 8.6)] + [(2.6, 1.1, 0.0, 2.65, "segment")]
    h.dazu("giebelwand", F, [(0.0, 0.0), (0.0, 1.6), (2.6, 4.5), (8.2, 4.5), (10.8, 1.6), (10.8, 0.0)], K, lo, y=5.6, stein=S, kante=0.0)
    h.dazu("ortgang", F, [(-0.45, 6.6), (2.62, 10.05), (8.18, 10.05), (11.25, 6.6)], 0.45, 0.0, holz=HO, stoff=D)
    z = lambda x, tt, y: raum(h, 9, x, tt, y)                                                       # noqa: E731
    li = [z(-4.9, -0.4, 6.65), z(-1.85, -0.4, 10.1), z(1.0, 3.0, 13.3), z(1.0, 13.3, 13.3), z(-1.85, 16.7, 10.1), z(-4.9, 16.7, 6.65)]
    re_ = [z(6.9, -0.4, 6.65), z(3.85, -0.4, 10.1), z(1.0, 3.0, 13.3), z(1.0, 13.3, 13.3), z(3.85, 16.7, 10.1), z(6.9, 16.7, 6.65)]
    h.dazu("dachplatten", [li, re_, [li[1], re_[1], li[2]], [re_[4], li[4], li[3]]], D, HO)
    h.dazu("dachplatten", [[z(3.8, 5.3, 10.15), z(7.8, 5.3, 10.15), z(7.8, 16.6, 10.15), z(3.8, 16.6, 10.15)]], "Blech", S, 0.2)
    h.dazu("eckkasten", z(3.8, 5.6, 0)[:2], z(6.4, 5.6, 0)[:2], 6.8, 10.1, K, [], W)
    h.dazu("eckkasten", z(6.4, 16.3, 0)[:2], z(-4.4, 16.3, 0)[:2], 7.0, 7.3, K, [], W)
    h.dazu("giebelwand", paar(h, 13, 0.0, 10.8), [(0.0, 0.0), (2.6, 2.9), (8.2, 2.9), (10.8, 0.0)], K, [(4.0, 1.0, 0.5, 2.3), (6.8, 1.0, 0.5, 2.3)], y=7.2, stein=S, kante=0.0)
    h.dazu("zwerchhaus", F, 4.75, 6.05, 11.0, 11.9, [(5.4, 0.9, 11.15, 11.8)], "pult", 0.15, 1.6, t=0.75, stoff=HO, stein=HO, rahmen=W, dach=D, ueber=0.12)
    h.dazu("wandfeld", 13, [(0.0, 7.1), (2.68, 10.1), (0.0, 10.1)], K)                                 # Stirn des Vorbaus neben der Giebelschräge
    h.dazu("knauf", z(1.0, 3.0, 0)[:2], 13.3)
    return dict(dach=D, giebelstoff=K, ohnedach=(0, 1), ohnegiebel=(0, 1), kranz=False, saum=False, tuer=[(4, 1.0, 0.0)])


@V.haus("Preller22", "JXbS", "414_5656")
def pr22(h):
    """Prellerstraße 22, Villa mit roter Holzloggia über steinerner Vorhalle. Foto Prellerstraße 22 01-2013.jpg von Süden. ANNAHME: Nordost-, Nordwest- und Südwestseite, Fenster links der Loggia"""
    P, S, D, HO, W = "Putz#d6b27a", "Stein#c6b893", "Schiefer#666a70", "Glatt#6b2a24", "Fensterdunkel"
    A = stil(P, [(1.7, 0.8, 2.3), (5.7, 0.75, 2.3)], sockel=1.5, stein=S, rahmen=W, b=1.0, sockelstoff=S, baender=[(5.2, 0.3, 0.12)])
    h.traufen({(0, 3): 9.7, (4, 11): 9.6, (12, 13): 9.7})
    ge = {0: dict(dach="gerade"), 1: dict(dach="gerade")}
    x0, x1 = 4.0, 8.5
    h.rundum(A, {8: [e(1.9, je=ge), e(5.2, je={0: tuer(1.8, 4.7, 1.2, W), 1: tuer(5.8, 8.5, 1.2, W)}), e(7.3)], 10: [e(1.3, je=ge), e(3.1, je=ge)], 9: [], 6: [], 7: [], 5: [e(2.0), e(5.2), e(8.4)], 4: [e(x) for x in (2.0, 5.2, 8.4, 11.6)], 11: [e(2.1)], 3: [e(1.7)],
                 12: [], 13: [], 2: [], 1: [], 0: [e(1.36)]})
    h.dazu("arkade", 8, x0, x1, 1.6, 5.35, 1.9, 2, False, P, S, oben=None, unterbau=P, r=0.2, pfeiler=0.5, gesims=0.35)
    h.dazu("bruestung", [h.bei(8, x0 + 0.1, 0.0), h.bei(8, x0 + 0.1, -1.75), h.bei(8, x1 - 0.1, -1.75), h.bei(8, x1 - 0.1, 0.0)], 1.65, "mauer", S, 0.75)
    h.dazu("laube", 8, x0, x1, 5.4, 1.9, 3.1, 3, "docken", HO, ("pult", D, 0.35), kragen=False)
    h.dazu("holzerker", 8, x0 + 0.03, x0 + 1.6, 5.45, 8.3, 1.85, 1, HO, 2, 1.0, 0.3, HO, 0.1, HO)
    h.dazu("kamin", h.bei(8, 7.5, 5.0), 10.5, 13.4, f=8)
    giebel_ab(h, 9.2)
    return dict(dach=D, giebelstoff=D, kranz=dict(stein=S, vor_=0.5), tuer=[(11, 2.1, 0.0)])


@V.haus("Preller24", "HuAL", "414_5656")
def pr24(h):
    """Prellerstraße 24, Mansardvilla mit zweigeschossiger dunkelroter Holzveranda unter dem Zwerchhaus. Foto Prellerstraße 24 10-2012.jpg von Süden. ANNAHME: Nordost- und Nordwestseite, Erdgeschoss links (hinter Büschen)"""
    P, S, D, HO, W = "Putz#dccaa2", "Stein#cbc2ad", "Schiefer#4f4a48", "Glatt#5e2523", "Fensterdunkel"
    A = stil(P, [(1.3, 0.8, 2.3), (5.6, 0.8, 2.2)], sockel=1.1, stein=S, rahmen=W, b=1.05, sockelstoff=S)
    h.traufen({(0, 13): 10.0})
    h.rundum(A, {**{k: "weg" for k in range(5, 14)}, 4: [e(2.0), e(5.2), e(8.4)], 0: [e(2.0), e(5.4), e(8.8)], 1: [e(2.0), e(5.0), e(7.6)], 3: [e(2.0)], 2: []})
    F = paar(h, 9, -4.5, 9.0, 2.2)
    h.front(*F, {**A, "oben": 10.0, "achsen": [e(2.3), e(11.6), e(5.6, je={0: tuer(1.4, 4.2, 1.2, W), 1: AUS}), e(7.7, je={0: dict(b=1.3), 1: AUS})]})
    a, b = 4.5, 9.15
    h.dazu("laube", F, a, b, 1.2, 2.1, 3.3, 3, "docken", HO, None, kragen=False, unterbau=S)
    h.dazu("holzerker", F, a, b, 4.5, 8.5, 2.1, 4, HO, 2, 1.35, 0.35, HO, 0.13, HO)
    h.dazu("steinfeld", paar(h, 9, a - 4.5, b - 4.5, 0.1), [(0.1, b - a - 0.1, 4.75, 4.95), (0.1, b - a - 0.1, 5.6, 5.75)], "Glatt#7a3a33", 0.05, fern=False)
    h.dazu("pult", F, a, b, 2.1, 8.55, 9.3, 0.4, D, HO)
    R = [h.f(k)[0] for k in range(6)] + [h.f(5)[1]]                                    # Mauerlinie ohne die Veranda
    h.dazu("stumpf", R, 10.05, 12.9, 1.5, D, "Blech", 0.5, True)
    h.dazu("zwerchhaus", F, a - 0.4, b + 0.5, 10.0, 12.7, [(x, 1.0, 10.8, 12.3) for x in (5.3, 6.9, 8.5)], "pult", 0.25, 4.0, t=0.02, stoff=P, stein=S, rahmen=W, dach="Blech", ueber=0.35)
    h.dazu("zwerchhaus", 4, 3.2, 7.4, 10.1, 12.6, [(4.4, 1.0, 10.8, 12.2), (6.2, 1.0, 10.8, 12.2)], "pult", 0.25, 3.5, t=0.1, stoff=P, stein=S, rahmen=W, dach="Blech", ueber=0.3)
    for x in (2.6, 8.8):
        h.dazu("kamin", raum(h, 9, x - 1.5, 7.0, 0)[:2], 12.5, 14.8, f=9, stoff=S)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.35), kranz_ohne=tuple(range(5, 14)), kranz_dazu=[(10.0, list(F))], ohnedach=(0, 1, 2), ohnegiebel=(0, 1, 2), saum=False, tuer=[(0, 5.4, 0.0)])


@V.haus("Preller26", "FEPF", "414_5656")
def pr26(h):
    """Prellerstraße 26, Eckvilla im Schweizerstil mit flachen Giebeln, Zierbrettern und dunklem Holzbalkon in der Ecke. Foto Prellerstraße 26 09-2012.jpg von Süden. Namenszug fehlt. ANNAHME: Nordost- und Nordwestseite, Erdgeschoss
    (hinter Büschen)"""
    P, S, D, HO, W = "Putz#d2ae66", "Stein#d0cdc3", "Schiefer#54565a", "Glatt#3f2d28", "Fensterweiss"
    A = stil(P, [(1.2, 0.8, 2.2), (4.9, 0.8, 2.2)], sockel=1.0, stein=S, rahmen=W, b=1.0, sockelstoff=S)
    h.traufen({0: 9.8, (1, 4): 12.95, 5: 10.4, (6, 7): 9.6, 8: 9.6, 9: 9.7, 10: 9.8, 11: 9.9})
    h.rundum(A, {11: "weg", 8: "weg", 1: "weg", 2: "weg", 3: "weg", 4: "weg", 9: [e(2.4, je={0: tuer(1.3, 4.0, 1.3, W), 1: tuer(5.0, 7.6, 1.3, W)})], 10: [], 0: [e(x) for x in (2.0, 5.2, 8.4, 10.9)], 5: [e(1.9)], 6: [], 7: [e(2.4)]})
    h.front(*h.f(8), {**A, "oben": 8.0, "achsen": [e(2.0), e(5.0), e(8.0)]})
    h.front(*h.f(11), {**A, "oben": 8.0, "achsen": [e(2.4, je={1: dict(drilling=True, b=0.75, b2=0.6, dach="dreieck")}), e(6.7)]})
    for k, y0, yf, lo in ((8, 9.6, 11.6, [(2.0, 0.95, 0.5, 1.95), (8.0, 0.95, 0.5, 1.95)]), (11, 9.9, 11.5, [(4.0, 0.8, 0.5, 1.95), (5.0, 0.8, 0.5, 1.95)])):
        L = h.lang(k)
        h.dazu("giebelwand", k, [(0.0, 0.0), (0.0, y0 - 8.05), (L / 2, yf - 8.05), (L, y0 - 8.05), (L, 0.0)], P, lo, y=8.0, stein=S, kante=0.0)
    for k in (1, 2, 3, 4):
        h.front(*h.f(k), {**A, "oben": 12.95, "reihen": A["reihen"] + [dict(y=8.8, stoff=P, br=0.8, fh=2.0)], "achsen": [e(1.6), e(h.lang(k) - 1.6)] if k > 1 else []})
    for k, y0, yf in ((8, 9.6, 11.6), (11, 9.9, 11.5)):
        L = h.lang(k)
        g = (yf - y0) / (L / 2)
        h.dazu("ortgang", k, [(-0.8, y0 - 0.8 * g), (L / 2, yf), (L + 0.8, y0 - 0.8 * g)], 0.9, 0.0, holz=HO, brett=0.42)
    h.dazu("laube", 9, 0.25, 4.7, 5.0, 1.9, 2.9, 3, "docken", HO, ("pult", D, 0.35), kragen=False, seiten=(True, True))
    h.dazu("laube", 9, 0.25, 4.7, 1.2, 1.9, 3.6, 3, "docken", HO, None, kragen=False, unterbau=S)
    h.dazu("kamin", h.bei(8, 6.5, 5.5), 10.5, 12.6, f=8)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=HO, vor_=0.6), kranz_ohne=(1, 2, 3, 4, 8, 11), kranz_dazu=[(12.95, [h.f(k)[0] for k in (1, 2, 3, 4)] + [h.f(4)[1]])], tuer=[(0, 5.2, 0.0)])


@V.haus("Preller27", "EWhV", "414_5656")
def pr27(h):
    """Prellerstraße 27, gelbe Eckvilla mit Schiefermansarde, Turmaufsätzen und rötlicher Holzloggia an der Nordecke. Foto Prellerstraße 27 09-2012.jpg von Westen. ANNAHME: Nordost- und Südostseite"""
    P, S, D, HO, W = "Putz#dcc78a", "Stein#ccc0a3", "Schiefer#3f4042", "Glatt#8a4a38", "Glatt#5a2a24"
    A = stil(P, [(1.4, 0.8, 2.4), (6.1, 0.8, 2.2)], sockel=1.2, stein=S, rahmen=W, b=1.05, sockelstoff=S)
    h.traufen({(0, 12): 11.0})
    h.rundum(A, {4: "weg", 7: "weg", 1: "weg", 2: "weg", 3: "weg", 0: [e(x) for x in (2.2, 5.8, 9.4, 13.0, 16.6)], 5: [e(4.6), e(7.2)], 6: [], 8: [], 9: [e(1.9)], 10: [e(2.0), e(4.8), e(7.6)], 11: [], 12: []})
    h.front(*h.f(4), {**A, "oben": 11.0, "achsen": [e(1.6, je={0: AUS}), e(4.6), e(7.6), e(10.8)]})
    h.front(h.f(0)[1], h.f(4)[0], {**A, "oben": 11.0, "achsen": [e(1.2, je={0: tuer(1.5, 4.0, 1.0, W), 1: tuer(6.2, 8.8, 1.0, W)})]})
    ru = {0: dict(form="rund", fh=2.7), 1: dict(form="rund", fh=2.9)}
    h.front(*h.f(7), {**A, "oben": 11.0, "achsen": [e(1.9, je=ru), e(5.4), e(7.4)]})
    # Mansarde und zwei Turmaufsätze
    R = [h.f(k)[0] for k in (4, 5, 6, 7, 8, 9, 10, 11, 12, 0)] + [h.f(0)[1]]          # Kante 0 steht 13 Grad schräg zur Hauptfront, das Dach folgt der Mauer
    h.dazu("stumpf", R, 11.05, 14.1, 1.3, D, "Blech", 0.4, True)
    for f, x0, x1, tt, lo in ((4, 0.0, 3.3, 3.4, [(1.65, 0.8, 11.3, 12.5)]), (7, 0.0, 4.0, 3.2, [(1.4, 0.7, 11.3, 12.5), (2.6, 0.7, 11.3, 12.5)])):
        T = feld(h, f, x0, x1, 0.0, tt)
        for k in range(4):
            h.dazu("eckkasten", T[k], T[(k + 1) % 4], 10.9, 13.0, P, lo if k == 0 else [], W)
        h.dazu("stumpf", T, 13.05, 13.7, 1.4, D, D, 0.45)
    for f, x, b in ((4, 4.4, 0.9), (4, 7.4, 2.0), (4, 10.9, 0.95), (5, 4.6, 0.95), (5, 7.0, 0.95), (7, 5.6, 0.95), (7, 7.5, 0.95)):
        lo = [(x - 0.5, 0.7, 11.75, 13.0), (x + 0.5, 0.7, 11.75, 13.0)] if b > 1.5 else [(x, 0.7, 11.75, 13.0)]
        h.dazu("zwerchhaus", f, x - b / 2 - 0.15, x + b / 2 + 0.15, 11.3, 13.25, lo, "pult", 0.12, 1.4, t=0.05, stoff=S, stein=S, rahmen=W, dach="Blech", ueber=0.12)
    # Holzloggia an der Nordecke
    for k in (1, 2, 3):
        L = h.lang(k)
        n_ = 2 if L > 2 else 1
        h.dazu("eckkasten", *h.f(k), -1.0, 10.2, HO, [((i + 0.5) * L / n_, L / n_ - 0.35, y, y + 2.4, "gerade") for i in range(n_) for y in (2.2, 6.4)], HO)
        h.dazu("steinfeld", k, [(0.0, L, y, y + 0.2) for y in (1.9, 4.9, 6.1, 9.1)], "Glatt#6e3528", 0.06, fern=False)
    h.dazu("dachplatten", [[(*w, 9.4) for w in (h.f(1)[0], h.f(1)[1], h.f(2)[1], h.f(3)[1])]], "Blech", HO, 0.15)
    h.dazu("kamin", raum(h, 4, 4.8, 6.0, 0)[:2], 13.8, 16.0, f=4, stoff="Glatt#4a4644")
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.35), kranz_ohne=(1, 2, 3), ohnedach=(0,), ohnegiebel=(0,), saum=False, tuer=[(10, 4.8, 0.0)])


@V.haus("Preller33", "FXs1", "414_5656")
def pr33(h):
    """Prellerstraße 33, grüne Mansardvilla mit Schweifgiebel aus Sandstein, Rundbogenfenstern und Holzveranda links. Foto Prellerstraße 33 09-2012.jpg von Westen. ANNAHME: Nord-, Süd- und Ostseite"""
    P, S, D, HO, W = "Putz#a3b083", "Stein#d2c5a2", "Schiefer#5a5c58", "Glatt#5a2b26", "Fensterdunkel"
    A = stil(P, [(1.3, 0.8, 2.6, dict(form="rund", b=1.15)), (6.2, 0.85, 2.3)], sockel=1.1, stein=S, rahmen=W, b=1.1, sockelstoff=P, baender=[(1.0, 0.18, 0.1), (5.6, 0.3, 0.12)])
    h.traufen({(0, 6): 11.7, (7, 8): 9.7, 9: 11.7})
    ge = {1: dict(dach="gerade")}
    h.rundum(A, {3: "weg", 1: "weg", 0: "weg", 5: [e(2.2, je=ge)], 2: [], 4: [], 6: "weg", 7: [e(2.1)], 8: [e(1.6)], 9: [e(2.4), e(5.9), e(9.4)]})
    h.front(*h.f(3), {**A, "oben": 11.7, "achsen": [e(2.46, je={1: dict(doppel=True, b=0.95, dach="gerade")})]})
    v0 = 2.5
    h.front(h.bei(1, v0), h.f(1)[1], {**A, "oben": 11.7, "achsen": [e(2.2, je=ge)]})
    Z = lambda x, t: raum(h, 3, x, t, 0)[:2]                                                       # noqa: E731
    h.front(h.f(0)[0], Z(-6.8, 8.0), {**A, "oben": 11.7, "achsen": [e(2.6)]})
    h.front(Z(-6.8, 8.0), Z(-6.8 + v0, 8.0), {**A, "oben": 11.7, "achsen": []})
    h.front(Z(-6.8 + v0, 8.0), Z(-6.8 + v0, 0.7), {**A, "oben": 11.7, "achsen": []})
    E6 = h.bei(6, 12.35)
    h.front(h.f(6)[0], E6, {**A, "oben": 11.7, "achsen": [e(x) for x in (2.2, 5.8, 9.4)]})
    h.dazu("eckkasten", E6, h.f(9)[0], 9.5, 11.72, P, [], W)
    h.front(E6, h.f(6)[1], {**A, "oben": 9.7, "achsen": [e(1.7)]})
    # Holzveranda auf der Nordseite
    G = feld(h, 3, -6.8, -6.8 + v0, 0.7, 8.0)
    for a, b, n_ in ((G[0], G[1], 2), (G[2], G[3], 0), (G[3], G[0], 5)):
        L = math.dist(a, b)
        h.dazu("eckkasten", a, b, -1.2, 9.6, HO, [((i + 0.5) * L / n_, L / n_ - 0.35, y, y + 2.0, "gerade") for i in range(n_) for y in (2.5, 6.8)], HO)
    h.dazu("stumpf", G, 9.6, 10.6, 1.0, D, D, 0.35)
    h.dazu("stumpf", [Z(-6.8 + v0, 0.7), Z(9.0, 0.7), Z(9.0, 13.1), Z(-6.8, 13.1), Z(-6.8, 8.0), Z(-6.8 + v0, 8.0)], 11.75, 14.6, 1.2, D, "Blech", 0.4)
    m = 2.46
    h.dazu("giebelwand", 3, [(0.35, 0.0), (0.35, 0.5), (0.75, 0.9), (0.95, 1.9), (0.95, 2.6), (1.5, 2.6), (1.5, 3.6), (1.9, 4.2), (m, 4.5), (2 * m - 1.9, 4.2), (2 * m - 1.5, 3.6), (2 * m - 1.5, 2.6), (2 * m - 0.95, 2.6), (2 * m - 0.95, 1.9), (2 * m - 0.75, 0.9),
                                 (2 * m - 0.35, 0.5), (2 * m - 0.35, 0.0)], S, [(m - 0.5, 0.75, 0.35, 1.95), (m + 0.5, 0.75, 0.35, 1.95)], y=11.75, stein=S, kante=0.12, first=(m, 2.2), tiefe=4.0, kappe=((m, 4.5, "kugel"),))
    h.dazu("steinfeld", 3, [(0.95, 2 * m - 0.95, 14.0, 14.25), (1.5, 2 * m - 1.5, 15.2, 15.35), (m - 0.4, m + 0.4, 14.45, 15.05)], S, 0.14)
    for f, x in ((1, 4.7), (5, 2.2), (6, 4.0), (6, 9.0)):
        h.dazu("zwerchhaus", f, x - 0.65, x + 0.65, 11.9, 13.6, [(x, 0.85, 12.2, 13.4)], "pult", 0.12, 1.4, t=0.0, stoff=S, stein=S, rahmen=W, dach="Blech", ueber=0.12)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.4), kranz_ohne=(0, 1, 5, 6, 7, 8, 9), kranz_dazu=[(11.7, [*h.f(5), E6, *h.f(9), Z(-6.8, 8.0), Z(-6.8 + v0, 8.0), Z(-6.8 + v0, 0.7), h.f(1)[1]]), (9.7, [E6, h.f(6)[1], h.f(7)[1], h.f(8)[1]])], ohnedach=(1,), ohnegiebel=(1,), saum=False, tuer=[(9, 5.9, 0.0)])


@V.haus("Alemannen5", "E7pN", "414_5656")
def al5(h):
    """Alemannenstraße 5, graue Villa mit weit überstehendem flachem Walmdach, dunklem Fries und vieleckigen Vorbauten im Erdgeschoss. Foto Alemannenstraße 5 10-2012.jpg von Westen. Dach nach dem Foto, das LoD2 zeigt hier Bäume. ANNAHME: Nord-,
    Süd- und Ostseite, Erdgeschoss zwischen den Vorbauten"""
    P, S, D, HO, FR = "Putz#c7c5bd", "Stein#cbbd96", "Schiefer#4c4e50", "Glatt#3a332e", "Putz#6e5a4c"
    A = stil(P, [(0.9, 0.7, 2.2), (4.6, 0.9, 2.1)], sockel=0.8, stein=S, rahmen="Fensterweiss", b=1.05, sockelstoff=S)
    h.traufen({(0, 15): 8.95})
    h.rundum(A, {**{k: "weg" for k in range(1, 14)}, 0: [e(x) for x in (2.2, 5.8, 9.6, 13.2)], 15: [e(2.2), e(6.6), e(10.8)], 14: [e(2.1)]})
    w = 11.3
    h.front(*paar(h, 4, -3.7, 7.6), {**A, "oben": 8.95, "achsen": [e(x, je={0: AUS}) for x in (2.0, 4.3, 7.0, 9.4)] + [e(5.65, je={0: tuer(1.0, 3.9, 1.3), 1: {}})]})
    h.dazu("steinfeld", paar(h, 4, -3.7, 7.6), [(3.45, 7.85, 5.15, 5.35), (3.45, 7.85, 7.65, 7.9)], S, 0.05)
    h.front(raum(h, 4, 7.6, 0.0, 0)[:2], raum(h, 4, 7.6, 11.6, 0)[:2], {**A, "oben": 8.95, "achsen": [e(2.6), e(6.4, je={0: AUS}), e(9.4, je={0: AUS})]})
    h.front(raum(h, 4, 7.6, 11.6, 0)[:2], h.f(13)[1], {**A, "oben": 8.95, "achsen": []})
    B = {**A, "oben": 4.0, "reihen": [{**A["reihen"][0], "stoff": S}]}
    for k in (1, 2, 3, 5, 6, 7, 9, 10, 11, 12, 13):
        h.front(*h.f(k), {**B, "achsen": [e(h.lang(k) / 2, b=0.85, gewaende=None)]})
    z = lambda x, tt, y: raum(h, 4, x, tt, y)                                                       # noqa: E731
    for q in (((-3.7, 0.0), (-2.7, -1.0), (-1.1, -1.0), (0.0, 0.0)), ((4.0, 0.0), (4.8, -1.0), (6.6, -1.0), (7.6, 0.0))):
        m = (q[0][0] + q[3][0]) / 2
        u = [z(m + (x - m) * 1.12, tt - 0.25, 3.95) for x, tt in q]
        a, b = z(m - 0.7, 0.02, 5.1), z(m + 0.7, 0.02, 5.1)
        h.dazu("dachplatten", [[u[0], u[1], a], [u[1], u[2], b, a], [u[2], u[3], b]], D, HO, 0.12)
    u = [z(*q, 3.95) for q in ((7.6, 5.1), (10.4, 5.3), (11.5, 6.4), (12.1, 7.8), (11.7, 10.3), (9.6, 11.9), (7.6, 11.9))]
    a, b = z(7.62, 7.4, 5.2), z(7.62, 9.6, 5.2)
    h.dazu("dachplatten", [[u[0], u[1], a], [u[1], u[2], a], [u[2], u[3], b, a], [u[3], u[4], b], [u[4], u[5], b], [u[5], u[6], b]], D, HO, 0.12)
    for q in (paar(h, 4, -3.7, 7.6), h.f(0), (raum(h, 4, 7.6, 0.0, 0)[:2], raum(h, 4, 7.6, 11.6, 0)[:2])):
        L = math.dist(*q)
        h.dazu("steinfeld", q, [(0.0, L, 7.98, 8.95)], FR, 0.02)
    h.dazu("stumpf", feld(h, 4, -3.7, 7.6, 0.0, 15.8), 9.0, 9.9, 4.6, D, "Blech", 1.0, False, HO)
    h.dazu("stumpf", feld(h, 4, 4.0, 9.5, 11.6, 15.8), 9.0, 9.7, 2.0, D, "Blech", 1.0, False, HO)
    T = feld(h, 4, 0.6, 3.1, 3.4, 5.9)
    for k in range(4):
        h.dazu("eckkasten", T[k], T[(k + 1) % 4], 9.3, 10.7, HO, [(1.25, 1.9, 9.95, 10.5, "gerade")] if k == 0 else [], "Fensterweiss")
    h.dazu("stumpf", T, 10.7, 11.2, 1.1, D, D, 0.4)
    h.dazu("kamin", raum(h, 4, 4.4, 6.0, 0)[:2], 9.6, 11.6, f=4)
    return dict(dach=D, giebelstoff=P, kranz=False, saum=False, ohnedach=(0,), ohnegiebel=(0,), tuer=[(4, 1.95, 0.0)])


@V.haus("Alemannen8", "ISmA", "414_5656")
def al8(h):
    """Alemannenstraße 8, Giebelhaus mit dreigeschossiger rotbrauner Holzveranda, oben offen unter dem Sprengwerkgiebel. Foto Alemannenstraße 8 10-2012.jpg von Süden. ANNAHME: Nord- und Westseite, Sockel (hinter der Mauer)"""
    P, S, D, HO, W = "Putz#dcc7ae", "Stein#c79f90", "Schiefer#666a68", "Glatt#5c2f29", "Fensterweiss"
    A = stil(P, [(1.2, 0.8, 2.0), (4.5, 0.8, 2.0)], sockel=1.0, stein=S, rahmen=W, b=1.0, sockelstoff="Stein#b9a68e")
    ge = {0: dict(dach="gerade"), 1: dict(dach="gerade")}
    h.traufen({(0, 11): 8.1, 3: 9.7})
    h.rundum(A, {**{k: "weg" for k in (6, 8, 9, 10)}, 7: [e(2.3, je=ge)], 11: [e(2.2, je=ge)], 0: [e(2.2), e(6.4)], 2: [], 4: [], 3: [e(1.6), e(3.8)], 1: [e(2.0)], 5: [e(2.0)]})
    h.front(*h.f(6), {**A, "oben": 7.9, "achsen": [e(2.5, je=ge), e(5.9, je=ge)]})
    L = h.lang(6)
    h.dazu("giebelwand", 6, [(0.0, 0.0), (0.0, 0.2), (L / 2, 3.7), (L, 0.2), (L, 0.0)], P, [(L / 2 - 0.5, 0.75, 0.6, 1.9), (L / 2 + 0.5, 0.75, 0.6, 1.9)], y=7.9, stein=S, kante=0.0)
    for f, b, y0, yf in ((6, L, 8.1, 11.75), (0, h.lang(0), 8.1, 11.75)):
        g = (yf - y0) / (b / 2)
        h.dazu("ortgang", f, [(-0.6, y0 - 0.6 * g), (b / 2, yf), (b + 0.6, y0 - 0.6 * g)], 0.45, 0.0, holz="Glatt#8d8378", brett=0.2)
    F = paar(h, 9, 0.0, 4.92, 2.5)
    h.front(*F, {**A, "oben": 8.1, "achsen": [e(2.4, je={0: tuer(1.3, 3.8), 1: tuer(4.6, 7.0)})]})
    R = feld(h, 9, 0.0, 4.7, 0.05, 6.6)
    h.dazu("sattel", [R[1], R[2], R[3], R[0]], 9.65, 11.75, 0.45, 0.0, D, HO)
    for x, a, b in ((4.7, 2.5, 6.0), (0.0, 6.0, 2.5)):
        h.dazu("eckkasten", raum(h, 9, x, a, 0)[:2], raum(h, 9, x, b, 0)[:2], 7.9, 9.7, P, [], W)
    h.dazu("giebelwand", F, [(0.0, 0.0), (0.0, 1.6), (2.35, 3.5), (4.75, 1.6), (4.75, 0.0)], P, [(2.4, 1.0, 0.1, 2.2)], y=8.1, stein=S, kante=0.0)
    h.dazu("holzerker", F, 0.05, 4.6, -1.0, 3.95, 2.45, 3, HO, 1, 2.5, 0.35, W, 0.16, HO)
    h.dazu("holzerker", F, 0.05, 4.6, 3.95, 7.35, 2.45, 3, HO, 1, 1.05, 0.3, W, 0.16, HO)
    h.dazu("steinfeld", paar(h, 9, 0.05, 4.6, 0.03), [(0.0, 4.55, y, y + 0.18) for y in (3.85, 4.9, 7.2)], "Glatt#7d4a40", 0.06, fern=False)
    h.dazu("laube", F, 0.05, 4.6, 7.4, 2.45, 2.3, 2, "docken", HO, None, kragen=False)
    h.dazu("ortgang", 9, [(-0.7, 9.1), (2.3, 11.8), (5.3, 9.1)], 0.75, 0.0, sprengwerk=True, holz=HO)
    h.dazu("zwerchhaus", 7, 2.0, 3.5, 8.5, 9.8, [(2.75, 0.8, 8.75, 9.65)], "dreieck", 0.7, 3.0, t=0.5, stoff=D, stein=HO, rahmen=W, dach=D, ueber=0.25)
    h.dazu("kamin", raum(h, 9, 0.8, 7.0, 0)[:2], 10.8, 12.6, f=9)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein="Glatt#8d8378", vor_=0.45), kranz_ohne=(0, 6, 8, 9, 10), ohnedach=(0,), ohnegiebel=(0,), tuer=[])


@V.haus("Alemannen9", "HxV1", "414_5656")
def al9(h):
    """Alemannenstraße 9, Eckvilla in Orange mit Schiefermansarde, Sandsteinaufsätzen und zwei Altanen. Foto Alemannenstraße 9 10-2012.jpg von Südwesten. ANNAHME: Nord- und Ostseite, Erdgeschoss hinter Büschen"""
    P, S, D, W = "Putz#d28e4c", "Stein#c0b495", "Schiefer#43464b", "Fensterdunkel"
    A = stil(P, [(1.5, 0.8, 2.6), (6.5, 0.8, 2.6)], sockel=1.3, stein=S, rahmen=W, b=1.05, sockelstoff=S, baender=[(5.8, 0.4, 0.14)])
    h.traufen({(0, 11): 12.0})
    ge = {0: dict(dach="gerade"), 1: dict(dach="gerade")}
    h.rundum(A, {**{k: "weg" for k in (1, 2, 3, 4, 5)}, 6: [e(2.6, je=ge)], 7: [], 9: [], 8: [e(1.7, je={0: {}, 1: tuer(6.6, 9.9, 1.05, W, dach="gerade")}), e(3.65, je={0: {}, 1: tuer(6.6, 9.9, 1.05, W, dach="gerade")})], 10: [e(2.3, je=ge)],
                 0: [e(x) for x in (2.2, 6.4, 10.8, 15.2)], 11: [e(x) for x in (2.2, 6.6, 11.2, 15.6)]})
    F = paar(h, 3, -5.8, 9.5, 1.8)
    tu = {0: tuer(1.6, 4.8, 1.05, W), 1: tuer(6.6, 9.9, 1.05, W, dach="gerade")}
    h.front(*F, {**A, "oben": 12.0, "achsen": [e(1.5, je=ge), e(3.9, je=ge), e(7.05, je=tu), e(8.65, je=tu), e(11.4, je=ge), e(13.6, je=ge)]})
    h.dazu("arkade", F, 5.8, 9.86, 1.3, 5.9, 1.75, 2, True, P, S, oben="gitter", unterbau=S, r=0.18, pfeiler=0.45, gesims=0.3)
    h.dazu("arkade", 8, 0.3, 5.05, 1.3, 5.9, 1.8, 3, True, S, S, oben="docken", unterbau=S, r=0.18, pfeiler=0.45, gesims=0.35)
    R = [raum(h, 3, x, tt, 0)[:2] for x, tt in ((-5.8, 1.8), (9.5, 1.8), (11.9, 16.7), (-5.8, 19.5))]
    h.dazu("stumpf", R, 12.05, 15.5, 1.35, D, "Blech", 0.4, True)
    for f, x0, x1, xs in ((F, 5.7, 10.0, (7.05, 8.65)), (8, 0.0, 5.35, (1.7, 3.65))):
        h.dazu("zwerchhaus", f, x0, x1, 12.0, 14.9, [(x, 1.0, 12.6, 14.2) for x in xs], "pult", 0.15, 4.0, t=0.02, stoff=P, stein=S, rahmen=W, dach="Blech", ueber=0.2)
        m = (x0 + x1) / 2
        p, q = h.f(f)
        u = (np.asarray(q) - np.asarray(p)) / math.dist(p, q)
        G = (tuple(np.asarray(p) + u * (m - 0.95)), tuple(np.asarray(p) + u * (m + 0.95)))
        h.dazu("giebelwand", G, [(0.0, 0.0), (0.0, 0.3), (0.4, 0.4), (0.45, 1.0), (0.2, 1.05), (0.95, 1.65), (1.7, 1.05), (1.45, 1.0), (1.5, 0.4), (1.9, 0.3), (1.9, 0.0)], S, (), y=14.95, stein=S, kante=0.08, kappe=((0.95, 1.65, "kugel"),), fern=False)
    for f, x in ((F, 1.5), (F, 3.9), (F, 11.4), (F, 13.6), (6, 2.6), (10, 2.3)):
        h.dazu("zwerchhaus", f, x - 0.65, x + 0.65, 12.35, 14.2, [(x, 0.8, 12.65, 14.0)], "pult", 0.12, 1.4, t=0.05, stoff=S, stein=S, rahmen=W, dach="Blech", ueber=0.15)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.4), kranz_ohne=(1, 2, 3, 4, 5), kranz_dazu=[(12.0, list(F))], ohnedach=(0, 1), ohnegiebel=(0, 1), saum=False, tuer=[])


@V.haus("Kretschmer6", "Iatp", "416_5656")
def kr6(h):
    """Kretschmerstraße 6, weiße Villa mit türkisen Läden, gerundetem Altan, breitem Dachgiebel und türkiser Holzveranda rechts. Foto Kretschmerstraße 6 08-2012.jpg von Süden. ANNAHME: Nordost- und Rückseite"""
    P, S, D, T_, W = "Putz#dededb", "Stein#c9c4b6", "Dach#b8583c", "Glatt#3f9d9b", "Fensterweiss"
    A = stil(P, [(0.9, 0.8, 2.0), (4.4, 0.75, 1.95)], sockel=0.7, stein=S, rahmen=W, b=1.05, sockelstoff=S)
    h.traufen({(0, 19): 7.45})
    h.rundum(A, {**{k: "weg" for k in range(8, 19)}, 7: [e(x) for x in (1.6, 4.2, 6.9)], 0: [], 1: [], 2: [e(0.86, b=0.7)], 3: [], 4: [e(2.1)], 6: [e(1.7)], 5: [e(2.2), e(5.4), e(8.6)], 19: [e(x) for x in (2.4, 6.4, 10.4, 13.0)]})
    F = paar(h, 11, -4.7, 7.1, 2.1)
    m = 5.95
    h.front(*F, {**A, "oben": 7.45, "achsen": [e(1.8), e(10.3), e(m, je={0: AUS, 1: tuer(4.6, 7.05, 1.2)}), e(m - 1.45, b=0.8, je={0: AUS}), e(m + 1.45, b=0.8, je={0: AUS})]})
    h.front(raum(h, 11, 7.1, 2.1, 0)[:2], raum(h, 11, 7.1, 6.7, 0)[:2], {**A, "oben": 7.45, "achsen": []})
    for k in (9, 10, 11, 12, 13):
        h.front(*h.f(k), {**A, "oben": 5.4, "achsen": [e(h.lang(k) / 2, b=0.9, je={1: AUS, 0: dict(form="rund", fh=2.2)})] if k in (10, 11, 12) else []})
    h.dazu("dachplatten", [[(*w, 4.6) for w in (h.f(9)[0], h.f(10)[0], h.f(11)[0], h.f(12)[0], h.f(13)[0], h.f(13)[1])]], "Sockelstein", P, 0.1)
    h.dazu("gesims", 5.3, 0.16, 0.1, [h.f(9)[0], h.f(10)[0], h.f(11)[0], h.f(12)[0], h.f(13)[0], h.f(13)[1]], S)
    h.dazu("klappladen", F, [(1.8, 1.05, 5.15, 7.1), (10.3, 1.05, 5.15, 7.1)], T_)
    h.dazu("steinfeld", F, [(m - 2.45, m - 1.95, 5.15, 7.1), (m + 1.95, m + 2.45, 5.15, 7.1)], T_, 0.05)
    h.dazu("klappladen", 7, [(x, 1.05, 5.15, 7.1) for x in (1.6, 4.2, 6.9)], T_, fern=False)
    a, b = m - 2.75, m + 2.75
    h.dazu("zwerchhaus", F, a, b, 7.4, 10.2, [(m, 1.3, 8.2, 9.8), (m - 1.4, 0.75, 8.2, 9.8), (m + 1.4, 0.75, 8.2, 9.8)], "dreieck", 1.1, 5.5, t=0.0, stoff=P, stein=S, rahmen=W, dach=D, ueber=0.3)
    h.dazu("steinfeld", F, [(m - 2.4, m - 1.9, 8.2, 9.8), (m + 1.9, m + 2.4, 8.2, 9.8)], T_, 0.05)
    # Holzveranda
    G = feld(h, 11, 7.1, 9.05, 2.45, 6.7)
    for k in range(3):
        L = math.dist(G[k], G[k + 1])
        n_ = 2 if k != 1 else 4
        h.dazu("eckkasten", G[k], G[k + 1], -0.8, 7.0, T_, [((i + 0.5) * L / n_, L / n_ - 0.2, y, y + 1.9, "gerade") for i in range(n_) for y in (1.7, 4.9)], T_)
    h.dazu("stumpf", G, 7.0, 7.3, 0.8, "Blech", "Blech", 0.3)
    h.dazu("stumpf", feld(h, 11, -4.7, 7.1, 2.1, 12.0), 7.5, 11.4, 4.2, D, D, 0.6)
    h.dazu("stumpf", feld(h, 11, -1.2, 7.1, 4.0, 21.4), 7.5, 11.2, 4.05, D, D, 0.6)
    h.dazu("kamin", raum(h, 11, -1.0, 6.5, 0)[:2], 10.4, 12.6, f=11)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.3), kranz_ohne=tuple(range(8, 19)), kranz_dazu=[(7.45, [h.f(7)[1], F[0], F[1], raum(h, 11, 7.1, 6.7, 0)[:2]])], ohnedach=(0,), ohnegiebel=(0,), saum=False, tuer=[])


@V.haus("Kretschmer10", "IEkh", "416_5656")
def kr10(h):
    """Kretschmerstraße 10, weiße Villa mit roter Ziegelmansarde, flachem Mittelgiebel und Altan auf weißen Säulen. Foto Kretschmerstraße 10-10a 08-2012.jpg von Süden. ANNAHME: Nordost- und Nordwestseite, Balkon der Südwestseite nur im Ansatz sichtbar"""
    P, S, D, L_, W = "Putz#dedfdc", "Stein#d0cdc2", "Dach#b4533a", "Glatt#1f6b57", "Fensterweiss"
    A = stil(P, [(1.0, 0.7, 2.1), (4.3, 0.75, 1.9)], sockel=0.8, stein=S, rahmen=W, b=1.05, sockelstoff=S)
    h.traufen({(0, 11): 7.3})
    F = paar(h, 9, -4.2, 8.2, 1.7)
    h.rundum(A, {**{k: "weg" for k in (7, 8, 9, 10, 11)}, 6: [e(2.0), e(6.0), e(10.0)], 0: [e(2.2), e(6.0)], 1: [e(1.7)], 2: [], 4: [], 3: [e(2.2)], 5: [e(2.1)]})
    tu = {0: tuer(1.1, 3.6), 1: tuer(4.4, 6.9)}
    h.front(*F, {**A, "oben": 7.3, "achsen": [e(2.1), e(5.3, b=0.9), e(7.2, je=tu), e(10.4)]})
    la = [(x, 1.05 if x != 5.3 else 0.9, y, o) for x in (2.1, 5.3, 10.4) for y, o in ((1.7, 3.8), (5.05, 6.95))]
    h.dazu("klappladen", F, la, L_)
    h.dazu("klappladen", 6, [(x, 1.05, 5.05, 6.95) for x in (2.0, 6.0, 10.0)], L_, fern=False)
    # Altan auf Säulen
    a, b = 4.15, 8.75
    h.dazu("arkade", F, a, b, 1.0, 4.1, 1.75, 2, False, P, P, oben=None, unterbau=P, r=0.13, pfeiler=0.26, gesims=0.25)
    G = [h.bei(9, a - 4.2, 0.0), h.bei(9, b - 4.2, 0.0)]
    h.dazu("eckkasten", *G, 4.0, 5.1, P, [], W)
    for q in ((raum(h, 9, a - 4.2, 1.7, 0)[:2], G[0]), (G[1], raum(h, 9, b - 4.2, 1.7, 0)[:2])):
        h.dazu("eckkasten", *q, 4.0, 5.1, P, [], W)
    # Mansarde: weiße Aufbauten vor der Ziegelfläche
    R = feld(h, 9, -4.2, 8.2, 1.7, 11.0)
    h.dazu("stumpf", R, 7.4, 10.4, 1.35, D, D, 0.35)
    h.dazu("stumpf", feld(h, 9, -2.95, 6.95, 2.95, 9.75), 10.35, 12.9, 3.2, D, D, 0.15)
    h.dazu("stumpf", feld(h, 9, -4.2, 4.7, 9.0, 14.1), 7.4, 10.2, 1.35, D, D, 0.35)
    for x0, x1, x, bb in ((0.9, 3.4, 2.15, 1.15), (9.2, 11.4, 10.3, 0.95)):
        h.dazu("zwerchhaus", F, x0, x1, 7.45, 10.2, [(x, bb, 8.1, 9.7)], "pult", 0.15, 1.9, t=-0.2, stoff=P, stein=P, rahmen=W, dach="Blech", ueber=0.25)
    h.dazu("zwerchhaus", F, 4.2, 8.4, 7.35, 9.9, [(6.3, 1.1, 8.0, 9.5)], "segment", 0.7, 3.0, t=-0.12, stoff=P, stein=P, rahmen=L_, dach="Blech", ueber=0.15)
    h.dazu("zwerchhaus", 6, 3.0, 6.0, 7.45, 10.2, [(4.5, 1.1, 8.1, 9.7)], "pult", 0.15, 1.9, t=-0.2, stoff=P, stein=P, rahmen=L_, dach="Blech", ueber=0.25)
    for x in (-2.0, 4.2):
        h.dazu("zwerchhaus", paar(h, 9, x, x + 1.6, 3.4), 0.0, 1.6, 10.4, 12.3, [(0.8, 1.0, 11.0, 12.1)], "pult", 0.1, 2.6, t=0.0, stoff="Blech", stein="Blech", rahmen=W, dach="Blech", ueber=0.1)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.3), kranz_ohne=(7, 8, 9, 10, 11), kranz_dazu=[(7.35, list(F))], ohnedach=(0, 1, 2, 3), ohnegiebel=(0, 1, 2, 3), saum=False, tuer=[])


@V.haus("Kretschmer21", "ErSI", "416_5654")
def kr21(h):
    """Kretschmerstraße 21, gelbe Villa mit Turm unter geschweifter Mansardhaube, Eisengitter und Ochsenauge. Foto Kretschmerstraße 21.jpg von Nordwesten. ANNAHME: Nordost-, Südost- und Südwestseite, rechtes Ende der Straßenfront (hinter Bäumen)"""
    P, S, D, W = "Putz#dbd29a", "Stein#cfc7a8", "Schiefer#45474a", "Fensterweiss"
    A = stil(P, [(1.4, 0.8, 2.3)], sockel=1.2, stein=S, rahmen=W, b=1.15, sockelstoff=S, baender=[(5.6, 0.2, 0.1)])
    T = {**A, "oben": 11.2, "reihen": A["reihen"] + [dict(y=6.0, stoff=P, br=0.9, fh=1.9)]}
    h.traufen({(0, 2): 9.6, (3, 7): 5.9, (8, 10): 11.2, (11, 13): 6.4, (14, 21): 9.7})
    h.rundum(A, {**{k: "weg" for k in (8, 9, 10, 3, 4, 11, 0, 1, 2, *range(14, 22))}, 5: [e(0.98, b=0.8)], 6: [e(0.9, b=0.9)], 7: [e(0.86, b=0.8)], 12: [e(1.8), e(4.0)], 13: [e(2.0), e(4.4)]})
    h.front(*h.f(11), {**A, "oben": 6.4, "achsen": [e(x) for x in (1.9, 5.0, 8.1, 11.0)]})
    G = feld(h, 11, -5.3, 0.0, -1.0, 4.6)
    h.front(G[0], G[1], {**T, "achsen": [e(2.65, je={0: dict(b=1.4), 1: dict(b=0.95)})]})
    h.front(G[1], raum(h, 11, 0.0, 0.0, 0)[:2], {**T, "achsen": []})
    h.dazu("eckkasten", raum(h, 11, 0.0, 0.0, 0)[:2], G[2], 6.2, 11.2, P, [], W)
    h.dazu("eckkasten", G[2], G[3], 5.7, 11.2, P, [], W)
    h.front(G[3], G[0], {**T, "achsen": [e(2.8, je={0: AUS})]})
    zw = {**A, "oben": 9.85, "reihen": A["reihen"] + [dict(y=5.6, stoff=P, br=0.8, fh=2.0)]}
    h.front(h.f(2)[1], raum(h, 11, -4.9, 4.6, 0)[:2], {**zw, "achsen": []})
    for k, xs in ((0, (1.5,)), (2, (1.7, 4.4)), (14, (2.2, 5.5, 8.8)), (15, (2.6,)), (16, (2.6,)), (21, (1.55,)), (1, ()), (17, ()), (18, ()), (19, ()), (20, ())):
        h.front(*h.f(k), {**zw, "achsen": [e(x) for x in xs]})
    # Turmhaube
    h.dazu("stumpf", G, 11.25, 12.7, 0.45, D, D, 0.35)
    h.dazu("stumpf", ringe(G, 0.45), 12.68, 13.6, 0.8, D, "Blech", 0.0, True)
    h.dazu("zwerchhaus", (G[0], G[1]), 2.0, 3.3, 11.5, 12.6, [(2.65, 0.75, 11.65, 12.4, "auge")], "segment", 0.35, 1.0, t=0.02, stoff=S, stein=S, rahmen=W, dach=S, ueber=0.08)
    # Seitenflügel: Mansarde zur Straße, dahinter der zweigeschossige Hinterbau
    z = lambda x, tt, y: raum(h, 11, x, tt, y)                                                      # noqa: E731
    h.dazu("stumpf", feld(h, 11, -2.5, 12.5, 0.0, 5.7), 6.45, 8.8, 1.35, D, D, 0.35, False, S)
    for r, w in ((feld(h, 11, -4.85, 6.3, 5.7, 11.35), 2.2), (feld(h, 11, 1.1, 6.3, 8.0, 16.75), 2.0), (feld(h, 11, -6.05, -2.95, 8.0, 14.7), 1.3), (feld(h, 11, -4.0, -1.3, 8.0, 12.2), 1.1)):
        h.dazu("stumpf", r, 9.9, 10.5, w, D, D, 0.1, False, S)
    for x in (2.6, 6.0, 9.2):
        h.dazu("zwerchhaus", 11, x - 0.85, x + 0.85, 6.7, 8.5, [(x, 1.3, 6.95, 8.3)], "pult", 0.15, 1.6, t=0.05, stoff=D, stein=W, rahmen=W, dach=D, ueber=0.15)
    h.dazu("dachplatten", [[z(-6.75, 1.2, 5.9), z(-5.3, 0.0, 5.9), z(-5.3, 4.7, 5.9), z(-6.75, 3.3, 5.9)]], "Blech", S, 0.15)
    h.dazu("kamin", z(3.2, 7.5, 0)[:2], 9.8, 11.4, f=11)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.3), kranz_ohne=(3, 4, 5, 6, 7, 8, 9, 10, 11), kranz_dazu=[(11.2, [G[3], *G]), (6.4, list(h.f(11))), (9.85, [h.f(k)[0] for k in range(14, 22)] + [h.f(0)[0], h.f(1)[0], h.f(2)[0], h.f(2)[1]])], ohnedach=(0, 1, 2, 3), ohnegiebel=(0, 1, 2, 3), saum=False, tuer=[(16, 2.6, 0.0)])


@V.haus("Kretschmer25", "FUt7", "416_5654")
def kr25(h):
    """Kretschmerstraße 25, eingeschossige Villa auf hohem Sockel mit offener Holzloggia unter Rautenfachwerk. Foto Kretschmerstraße 25 09-2012.jpg von Nordwesten. ANNAHME: Sockelgeschoss (hinter dem Zaun), Seiten- und Rückfront. Der hohe Aufbau
    im LoD2 an der Nordecke fehlt im Foto und ist auf Traufhöhe gesetzt"""
    P, S, D, HO, W = "Putz#d3c58e", "Stein#d4d0c4", "Schiefer#4a4748", "Glatt#5a3f38", "Fensterweiss"
    A = stil(P, [(0.3, 0.9, 1.1), (3.2, 0.9, 2.1)], sockel=0.4, stein=S, rahmen=W, b=1.05, sockelstoff=S, baender=[(2.7, 0.2, 0.08)])
    h.traufen({(0, 1): 7.3, 21: 7.3, (6, 9): 7.0, (13, 20): 7.7})
    h.rundum(A, {7: "weg", 6: "weg", 8: "weg", 5: [], 4: [], 9: [], 10: [], 3: [e(2.0)], 11: [e(1.95)], 0: [e(1.5)], 1: [], 21: [], 2: [e(2.3)], 12: [e(1.45)], 13: [], 14: [e(1.6), e(4.1)], 15: [], 16: [e(1.8), e(4.9)], 17: [e(2.4)], 18: [e(1.7)], 19: [e(2.0), e(5.0), e(8.0)], 20: [e(2.1)]})
    b = 5.6
    m = b / 2
    B = {**A, "oben": 7.6}
    h.front(*h.f(7), {**B, "achsen": [e(m, je={0: AUS, 1: dict(b=1.5, fh=2.3, teilung="drei")}), e(m - 1.5, je={0: AUS, 1: dict(b=0.9, fh=2.3)}), e(m + 1.5, je={0: AUS, 1: dict(b=0.9, fh=2.3)})]})
    for k in (6, 8):
        h.front(*h.f(k), {**B, "achsen": []})
    h.dazu("steinfeld", 7, [(m - 2.2, m + 2.2, 6.45, 6.75)], S, 0.08)
    # Loggia mit Fachwerkgiebel
    G = feld(h, 7, 0.0, b, 0.0, 1.8)
    h.dazu("dachplatten", [[(*w, 6.95) for w in G]], HO, S, 0.12)
    h.dazu("eckkasten", G[3], G[2], 6.9, 9.5, P, [(x, 1.1, 7.2, 9.1, "gerade") for x in (m - 1.6, m, m + 1.6)], W)
    h.dazu("bruestung", [G[0], G[1]], 7.0, "docken", "Fensterweiss", 0.95)
    h.dazu("steinfeld", 7, [(x - 0.09, x + 0.09, 7.0, 9.5) for x in (0.1, 1.5, m, b - 1.5, b - 0.1)] + [(0.0, b, 9.3, 9.55)], HO, 0.06)
    h.dazu("sattel", [G[1], raum(h, 7, b, 8.0, 0)[:2], raum(h, 7, 0.0, 8.0, 0)[:2], G[0]], 9.5, 11.5, 0.75, 0.7, D, HO)
    K = [(0.0, 0.0), (m, 1.95), (b, 0.0)]
    h.dazu("giebelwand", tuple(punkte(h, 7, (b, 7.0), (0.0, 7.0))), K, P, (), y=9.5, kante=0.0)
    for w in (((b, 0.1), (b, 1.7)), ((0.0, 1.7), (0.0, 0.1))):
        h.dazu("bruestung", punkte(h, 7, *w), 7.0, "docken", "Fensterweiss", 0.95)
    h.dazu("giebelwand", 7, K, W, (), y=9.5, fach=rauten(K, 0.95, 1.0) + [(0.0, 0.06, b, 0.06)], holz=HO, stein=HO, kante=0.0)
    h.dazu("ortgang", 7, [(-0.75, 8.96), (m, 11.55), (b + 0.75, 8.96)], 0.7, 0.0, holz=HO)
    for a, c in ((raum(h, 7, b, 1.8, 0)[:2], raum(h, 7, b, 7.0, 0)[:2]), (raum(h, 7, 0.0, 7.0, 0)[:2], raum(h, 7, 0.0, 1.8, 0)[:2]), (raum(h, 7, b, 7.0, 0)[:2], raum(h, 7, 0.0, 7.0, 0)[:2])):
        h.dazu("eckkasten", a, c, 7.2, 9.5, P, [], W)
    for x in (-1.0, 7.0):
        h.dazu("kamin", raum(h, 7, x, 8.0, 0)[:2], 8.5, 11.2, f=7)
    walmdach(h, 0, -4.3, 7.7, 1.9, 16.8, 7.6, 10.4, 0.8, D, HO)
    walmdach(h, 0, -7.7, 1.0, 11.8, 16.6, 7.6, 9.6, 0.8, D, HO)
    vorbaudach(h, 21, 1, 7.3, D, HO, tief=4.0, hoch=1.9, einzug=1.45, ueber=0.7)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=HO, vor_=0.7), kranz_ohne=(5, 6, 7, 8, 9), dachloch=[(h.f(7), -0.2, b + 0.2, 1.9)], teiltraufe={3: 7.3}, saum=False, ohnedach=(0, 1, 2, 3), ohnegiebel=(0, 1, 2, 3), tuer=[(2, 2.3, 0.0)])


@V.haus("Kretschmer27", "CDXl", "416_5654")
def kr27(h):
    """Kretschmerstraße 27, Schule mit Säulenportal, gekuppelten Bogenfenstern im obersten Geschoss, gerundetem Eckbau und Dachreiter. Foto Schulgebäude Kretschmerstraße 27 Dresden.JPG von Westen. ANNAHME: Hof- und Querflügel, Turnhalle"""
    P, S, D, W, HO = "Putz#d8d6cd", "Stein#b0a58a", "Dach#8a4b40", "Fensterweiss", "Holzbraun"
    A = stil(P, [(1.6, 0.9, 2.3), (5.6, 0.9, 2.3), (9.5, 0.9, 2.4)], sockel=1.3, stein=S, rahmen=W, b=1.35, sockelstoff=S, baender=[(1.4, 0.25, 0.12)])
    o = {"gewaende": None}
    fl = {0: dict(b=1.5), 1: AUS, 2: AUS}
    h.traufen({(0, 2): 9.55, (3, 4): 9.0, (5, 8): 13.8, (9, 12): 13.6, (13, 14): 13.8, 15: 15.0, (16, 18): 16.55, 19: 15.1, (20, 23): 13.8, (24, 25): 9.0, (26, 27): 9.55})
    h.rundum(A, {13: "weg", **{k: "weg" for k in (9, 10, 11, 12)}, 8: [e(1.6, **o)], 14: [e(2.4, **o)], 15: [e(x) for x in (2.4, 6.2, 10.0, 13.8, 17.6, 21.4)], 16: [], 17: [e(x) for x in (2.2, 5.4, 8.6)], 18: [e(x, **o) for x in (3.2, 8.6, 14.0)],
                 19: "weg", 23: [e(x, **o) for x in (4.6, 12.6)], 7: [e(x, **o) for x in (3.4, 9.2, 15.0)], 5: "weg", 6: [], 2: [], 3: [], 4: [], 20: [], 21: [], 22: [], 25: [],
                 0: [e(x, je=fl, **o) for x in (3.6, 10.6, 17.6)], 1: [e(5.9, je=fl, **o)], 26: [e(x, je=fl, **o) for x in (4.2, 13.0)], 27: [e(5.9, je=fl, **o)], 24: []})
    h.front(h.f(5)[0], h.bei(5, 1.54), {**A, "oben": 9.0, "achsen": []})                              # vor der Hofwand steht nur der niedrige Anbau
    h.front(h.bei(5, 1.54), h.f(5)[1], {**A, "oben": 13.8, "achsen": []})
    m = 11.9
    ge = {0: {}, 1: dict(dach="gerade"), 2: AUS}
    h.front(*h.f(13), {**A, "oben": 9.6, "achsen": [e(x, je=ge) for x in (3.0, 6.9, 16.9, 20.8)] + [e(m, je={0: tuer(1.5, 4.8, 1.9, HO, False, form="rund"), 1: dict(b=1.3), 2: AUS}), e(m - 1.35, b=0.7, je={0: AUS, 2: AUS}), e(m + 1.35, b=0.7, je={0: AUS, 2: AUS})]})
    for c, a, b in ((4.7, 0.0, 8.3), (m, 8.3, 15.5), (19.0, 15.5, h.lang(13))):          # Drillingsbogenfenster, in der Fernstufe je ein Feld
        h.dazu("giebelwand", (h.bei(13, a), h.bei(13, b)), [(0.0, 0.0), (0.0, 4.2), (b - a, 4.2), (b - a, 0.0)], P, [(c - a + dx, 1.0, 0.75, 3.3, "rund") for dx in (-1.35, 0.0, 1.35)], y=9.6, stein=S, kante=0.0)
    h.front(h.f(19)[0], h.bei(19, 10.8), {**A, "oben": 16.55, "achsen": [e(5.4, **o)]})
    h.front(h.bei(19, 10.8), h.f(19)[1], {**A, "oben": 15.1, "achsen": [e(7.0, **o), e(17.0, **o)]})
    # Portal
    h.dazu("steinfeld", 13, [(m - 2.5, m - 1.1, 1.3, 5.2), (m + 1.1, m + 2.5, 1.3, 5.2), (m - 0.55, m + 0.55, 9.1, 10.0)], S, 0.12)
    h.dazu("saeulen", 13, (m - 2.2, m - 1.5, m + 1.5, m + 2.2), -0.75, 1.3, 5.0, 0.26, S, fern=False)
    Q = [h.bei(13, m - 2.8, 0.0), h.bei(13, m - 2.8, -1.25), h.bei(13, m + 2.8, -1.25), h.bei(13, m + 2.8, 0.0)]
    for a, b in zip(Q, Q[1:]):
        h.dazu("eckkasten", a, b, 4.95, 5.6, S, [], W)
        h.dazu("eckkasten", a, b, -0.6, 1.3, S, [], W)
    h.dazu("dachplatten", [[(*w, 1.3) for w in Q]], "Sockelstein", S, 0.1)
    h.dazu("dockenaltan", Q, 5.62, S)
    h.dazu("treppe", 13, m, 3.4, 1.35, 4, "vor", 1.25, S, fern=False)
    # gerundeter Eckbau mit großen Steinfenstern
    for k in (9, 10, 11, 12):
        L = h.lang(k)
        h.front(*h.f(k), {**A, "oben": 13.6, "reihen": [{**A["reihen"][0], "fh": 2.8, "br": 0.7}, {**A["reihen"][1], "fh": 4.3, "br": 1.0}], "achsen": [e(L / 2, b=L - 0.55, teilung="vier")]})
    h.dazu("stumpf", feld(h, 13, -9.3, 23.2, 0.0, 21.0), 13.9, 22.5, 9.6, D, D, 0.75, False, HO)
    # Dachaufbau in der Mitte und Dachreiter
    h.dazu("zwerchhaus", 13, 5.4, 18.4, 13.9, 16.6, [(x + dx, 0.85, 14.6, 16.2) for x in (7.1, 10.3, 13.5, 16.7) for dx in (-0.5, 0.5)], "walm", 2.6, 7.0, t=0.35, stoff=P, stein=S, rahmen=W, dach=D, ueber=0.6)
    h.dazu("turm", raum(h, 13, 6.9, 10.4, 0)[:2], 0.95, 25.2, seiten=8, nach=310, y0=21.5, kragen=0.05, reihen=[(23.4, 1.3, 0.45)], helm=ZWIEBEL, helmstoff="Schiefer#50606a", stoff="Schiefer#50606a", stein="Schiefer#50606a", rahmen=HO, spitze=1.2, sockel=False, fern=False)
    h.dazu("stumpf", feld(h, 13, 6.3, 7.5, 9.8, 11.0), 21.5, 28.0, 0.58, "Schiefer#50606a", "Schiefer#50606a", 0.0)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.6), kranz_ohne=(5,), kranz_dazu=[(13.8, [h.bei(5, 1.54), h.f(5)[1]])], saum=False, ohnedach=(0, 7), ohnegiebel=(0, 2, 3, 7), tuer=[(13, m, -1.9)])

def walmdach(h, f, x0, x1, t0, t1, y0, y1, ueber=0.5, stoff=None, unter="Fensterweiss", kurz=None, enden=(True, True)):
    """Walmdach im System der Front f (x längs, t nach innen), First längs der längeren Seite. y0: Höhe der Traufkante, kurz: Länge der Walme (sonst halbe Breite), enden: abgewalmt oder Giebel am Anfang und Ende des Firsts"""
    a, b, c, d = x0 - ueber, x1 + ueber, t0 - ueber, t1 + ueber
    z = lambda x, t, y: raum(h, f, x, t, y)                                                         # noqa: E731
    if b - a >= d - c:
        k, m = kurz or (d - c) / 2, (c + d) / 2
        M, N = z(a + k * enden[0], m, y1), z(b - k * enden[1], m, y1)
        A, B, C, D = z(a, c, y0), z(b, c, y0), z(b, d, y0), z(a, d, y0)
    else:
        k, m = kurz or (b - a) / 2, (a + b) / 2
        M, N = z(m, c + k * enden[0], y1), z(m, d - k * enden[1], y1)
        A, B, C, D = z(b, c, y0), z(b, d, y0), z(a, d, y0), z(a, c, y0)
    h.dazu("dachplatten", [[A, B, N, M], [C, D, M, N]] + ([[D, A, M]] if enden[0] else []) + ([[B, C, N]] if enden[1] else []), stoff, unter)


def schopfwalm(h, f, x0, x1, t0, t1, y0, y1, yk, ueber=0.5, vorn=0.5, tief=1.4, stoff=None, holz="Holzbraun", hinten=True):
    """Satteldach mit First in die Tiefe und gekapptem Giebel ab der Höhe yk, y0: Dachhöhe über den Seitenwänden. Gibt den Umriss der Giebelwand (Höhen über y0) zurück"""
    m, s = (x0 + x1) / 2, (y1 - y0) / ((x1 - x0) / 2)
    a = (yk - y0) / s
    z = lambda x, t, y: raum(h, f, x, t, y)                                                         # noqa: E731
    S_ = []
    for r, u in ((x0, 1), (x1, -1)):
        S_.append([z(r - u * ueber, t0 - vorn, y0 - ueber * s), z(r + u * a, t0 - vorn, yk), z(m, t0 - vorn + tief, y1)] + ([z(m, t1 + vorn - tief, y1), z(r + u * a, t1 + vorn, yk)] if hinten else [z(m, t1 + vorn, y1)]) + [z(r - u * ueber, t1 + vorn, y0 - ueber * s)])
    L, R_ = S_
    h.dazu("dachplatten", [L, R_, [L[1], R_[1], L[2]]] + ([[R_[4], L[4], L[3]]] if hinten else []), stoff, holz)
    h.dazu("ortgang", paar(h, f, x0, x1, t0), [(-ueber, y0 - ueber * s), (a, yk), (x1 - x0 - a, yk), (x1 - x0 + ueber, y0 - ueber * s)], vorn, 0.0, holz=holz, stoff=stoff, seite=0.0)
    b = 0.2 / s                                                                                    # Wand endet unter der Dachplatte
    return [(b, 0.0), (a, yk - y0 - 0.2), (x1 - x0 - a, yk - y0 - 0.2), (x1 - x0 - b, 0.0)]


def staender(x0, x1, n, y0, y1, b=0.16):
    """Senkrechte Fachwerkständer als Felder: n Stück gleichmäßig von x0 bis x1"""
    return [(x0 + (x1 - x0) * i / (n - 1) - b / 2, x0 + (x1 - x0) * i / (n - 1) + b / 2, y0, y1) for i in range(n)]


@V.haus("Franken1", "EVjS", "414_5656")
def fr1(h):
    """Frankenstraße 1, rosa Villa mit Schweifgiebel, Eckquadern und Balkon über der Vorhalle. Foto Frankenstraße 1 09-2012.jpg von Südwesten. Dachform nach dem Luftbild. ANNAHME: Nord- und Ostseite, Teilung der Vorhalle (im Schatten)"""
    P, S, D, W = "Putz#dcb096", "Stein#cdbf9a", "Schiefer#5b6068", "Holzbraun"
    A = stil(P, [(1.7, 0.9, 2.2), (5.6, 0.9, 2.2)], sockel=1.6, stein=S, rahmen=W, b=1.1, sockelstoff=S, baender=[(5.0, 0.3, 0.12), (2.45, 0.14, 0.05), (6.35, 0.14, 0.05)])
    h.traufen({(0, 17): 9.7})
    h.rundum(A, {7: "weg", 8: [], 9: [e(1.75)], 10: [e(6.4), e(8.0), e(12.0)], 11: [e(2.0)], 12: [], 13: [], 14: [e(1.0)], 15: [], 16: [], 17: [e(2.4)], 0: [e(2.2)], 1: [], 2: [e(2.6, je={0: tuer(1.7, 4.2, 1.3, W)})], 3: [], 4: [e(2.1)], 5: [], 6: "weg"})
    h.dazu("steinfeld", 10, [(a, b, c, d) for u in (2.7, 6.6) for a, b, c, d in ((0.9, 4.9, u, u + 0.12), (0.9, 4.9, u + 2.1, u + 2.22), (0.9, 1.02, u, u + 2.2), (4.78, 4.9, u, u + 2.2))], S, 0.05)
    # Giebelrisalit
    dr = dict(drilling=True, b=1.1, b2=0.55)
    F = paar(h, 7, 3.9, 8.38)
    h.front(*F, {**A, "oben": 9.7, "achsen": [e(2.24, je={0: dict(form="segment", **dr), 1: dict(dach="gerade", **dr)})]})
    h.front(h.bei(7, 3.9, 2.19), h.bei(7, 3.9), {**A, "oben": 9.7, "achsen": []})
    G = schweif(2.24, [(2.35, 0.0), (2.2, 0.55), (1.35, 2.7, -0.09), (1.2, 2.75), (1.0, 4.35), (0.0, 4.5)])
    h.dazu("giebelwand", F, G, P, [(2.24, 0.85, 0.55, 2.35)], y=9.9, stein=S, rahmen=W, abdeckung=S)
    h.dazu("steinfeld", F, [(0.8, 3.68, 12.6, 12.85), (0.0, 4.48, 9.6, 9.95)] + [(x, x + (0.5 if i % 2 else 0.34), 1.7 + 0.42 * i, 2.08 + 0.42 * i) for x in (0.0,) for i in range(18)], S, 0.07)
    h.dazu("ovalfenster", F, 2.24, 13.55, 0.42, S, None)
    h.dazu("eckquader", (8, 10, 11), S)
    h.dazu("sattel", [raum(h, 7, *w, 0)[:2] for w in ((3.95, 6.0), (3.95, 0.2), (8.33, 0.2), (8.33, 6.0))], 9.85, 13.2, 0.0, 0.0, D, S)
    # Vorhalle mit Balkon
    H = paar(h, 7, 0.0, 3.9, 2.19)
    h.front(*H, {**A, "oben": 9.7, "achsen": [e(1.9, je={0: tuer(1.7, 4.3, 1.3, W), 1: tuer(5.6, 8.0, 1.2, W)})]})
    h.dazu("arkade", H, 0.0, 3.9, 1.7, 5.3, 2.19, 2, False, S, S, None, "steindocken", "steindocken", S)
    h.dazu("stumpf", [raum(h, 7, *w, 0)[:2] for w in ((-1.0, 15.9), (-1.0, 2.2), (11.7, 2.2), (11.7, 15.9))], 9.75, 13.9, 2.3, D, "Blech", 0.35)
    h.dazu("stumpf", [raum(h, 7, *w, 0)[:2] for w in ((7.7, 15.0), (7.7, 17.3), (6.9, 18.2), (4.8, 18.2), (3.8, 17.3), (3.8, 15.0))], 9.75, 12.0, 0.9, D, "Blech", 0.3)
    h.dazu("kamin", h.bei(10, 4.0, 5.0), 12.5, 15.4, f=10)
    return dict(dach=D, giebelstoff=P, ohnedach=(0, 1, 2), ohnegiebel=(0, 1, 2), saum=False, kranz=dict(stein=S, vor_=0.35), kranz_ohne=(6, 7, (h.f(8)[1], h.f(6)[0])), kranz_dazu=[(9.7, [raum(h, 7, *w, 0)[:2] for w in ((0.0, 2.19), (3.9, 2.19), (3.9, 0.0), (8.38, 0.0))])], tuer=[(2, 2.6, 0.0)])


@V.haus("Franken3", "H0E8", "414_5656")
def fr3(h):
    """Frankenstraße 3, ockergelbes Landhaus mit verschiefertem Eckerker, Fachwerkflügel und flachem Anbau. Foto Frankenstraße 3 09-2012.jpg von Nordwesten, Dachform nach Foto und Luftbild. Torbogen an der Straße fehlt. ANNAHME: Ost- und
    Südseite"""
    P, S, D, HO, W, SF = "Putz#cf9c42", "Stein#a8977c", "Dach#a2553a", "Glatt#6d6558", "Fensterweiss", "Schiefer#6e7178"
    A = stil(P, [(1.1, 1.0, 1.9, dict(form="segment")), (4.5, 0.9, 1.6)], sockel=0.9, stein=S, rahmen=W, b=1.0, sockelstoff="Klinker#6e4339")
    B = {**A, "reihen": [A["reihen"][0], {**A["reihen"][1], "stoff": SF}]}
    z = lambda x, t, y=0: raum(h, 5, x, t, y)                                                       # noqa: E731
    q = lambda *w: [z(*p)[:2] for p in w]                                                           # noqa: E731
    h.traufen({0: 8.5, 1: 6.1, (2, 4): 3.7, 5: 6.1, (6, 8): 7.9, (9, 14): 4.9, (15, 16): 5.9, 17: 8.5, 18: 8.5})
    h.rundum(A, {**{k: "weg" for k in (1, 4, 5, 6, 7, 8)}, 0: [e(2.5)], 2: [e(1.0), e(3.0)], 3: [], 9: [e(1.0, je={0: dict(b=0.6)})], 10: [], 11: [e(1.0, je={0: dict(b=0.7)}), e(2.2, je={0: dict(b=0.7)})], 12: [], 13: [e(1.6), e(4.4)], 14: [], 15: [e(2.4)], 16: [], 17: [e(1.4)],
                 18: [e(2.2), e(4.4), e(6.6)]})
    for k, a in ((6, [e(0.9, je={0: dict(b=0.6), 1: dict(b=0.6)})]), (7, [e(0.73, je={0: dict(b=0.8), 1: dict(b=0.75)})])):
        h.front(*h.f(k), {**B, "oben": 7.9, "achsen": a})
    h.front(h.bei(8, 0.0), h.bei(8, 1.45), {**B, "oben": 7.9, "achsen": [e(0.75, je={0: dict(b=0.8), 1: dict(b=0.75)})]})
    F = (h.bei(8, 1.45), h.bei(8, 5.02))
    h.front(*F, {**A, "oben": 7.7, "achsen": [e(1.75, je={0: dict(drilling=True, b=1.0, b2=0.55), 1: dict(drilling=True, b=0.95, b2=0.55)})]})
    h.dazu("giebelwand", F, [(0.0, 0.0), (1.8, 3.2), (3.57, 0.0)], SF, [(1.8, 0.75, 0.8, 1.9)], y=7.7, stein=S, kante=0.0)
    h.dazu("steinfeld", F, [(0.4, 3.2, 4.75, 4.95), (0.4, 3.2, 5.15, 5.3), (0.5, 0.65, 4.3, 4.8), (1.7, 1.85, 4.3, 4.8), (2.95, 3.1, 4.3, 4.8)], "Glatt#54382e", 0.3)
    h.dazu("sattel", q((4.5, 4.0), (4.5, -3.3), (8.05, -3.4), (8.05, 4.0)), 7.7, 10.95, 0.5, 0.65, D, HO)
    h.dazu("stumpf", q((2.1, 1.0), (2.1, -1.8), (3.0, -3.0), (4.6, -3.2), (4.6, 1.0)), 7.9, 10.6, 1.15, D, D, 0.35, unter=HO)
    # Hauptdach und Fachwerkflügel
    h.dazu("dachplatten", [[z(1.7, 11.1, 8.0), z(1.7, -0.3, 8.0), z(6.45, 2.4, 14.3), z(6.45, 11.1, 14.3)], [z(11.2, -0.3, 8.0), z(11.2, 11.1, 8.0), z(6.45, 11.1, 14.3), z(6.45, 2.4, 14.3)], [z(1.7, -0.3, 8.0), z(11.2, -0.3, 8.0), z(6.45, 2.4, 14.3)]], D, HO)
    h.dazu("giebelwand", 18, [(0.0, 0.0), (4.4, 5.7), (8.8, 0.0)], SF, [(4.4, 1.0, 0.8, 2.1)], y=8.4, stein=S, kante=0.0)
    h.dazu("eckkasten", *q((10.8, 0.0), (10.8, 7.9)), 4.8, 8.2, P, [], W)
    h.dazu("eckkasten", *q((8.0, -3.4), (8.0, 0.0)), 4.8, 7.7, P, [], W)
    h.dazu("eckkasten", *q((8.0, 0.0), (10.8, 0.0)), 4.8, 8.2, P, [(1.4, 0.9, 5.3, 7.0, "gerade")], W)
    h.dazu("sattel", q((0.0, 0.0), (5.0, 0.0), (5.0, 5.9), (0.0, 5.9)), 6.1, 10.5, 0.45, 0.6, D, HO)
    h.front(*q((0.0, 0.0), (2.1, 0.0)), {**A, "oben": 6.1, "achsen": [e(1.1, je={0: tuer(1.2, 3.4, 1.0, "Holzbraun"), 1: AUS})]})
    h.front(*q((2.1, 5.9), (0.0, 5.9)), {**A, "oben": 6.1, "achsen": []})
    N = q((0.0, 5.9), (0.0, 0.0))
    h.front(*N, {**A, "oben": 6.1, "achsen": [e(4.9, je={1: AUS})]})
    h.front(*q((0.0, 5.9), (-0.9, 5.9)), {**A, "reihen": A["reihen"][:1], "oben": 3.7, "achsen": []})
    h.dazu("dachplatten", [[z(-1.3, 1.6, 3.7), z(-1.3, 6.2, 3.7), z(0.05, 6.2, 4.7), z(0.05, 1.6, 4.7)]], D, HO)
    h.dazu("giebelwand", N, [(0.0, 0.0), (2.95, 4.4), (5.9, 0.0)], SF, [(2.95, 0.7, 1.3, 2.4)], y=6.1, stein=S, kante=0.0)
    h.dazu("fenster", N, 3.0, 1.9, 4.85, 5.95, HO, W, "gerade", 0.12)
    h.dazu("steinfeld", N, staender(0.1, 5.8, 8, 4.1, 6.05) + [(0.0, 5.9, 3.95, 4.15), (0.0, 5.9, 5.98, 6.2)], HO, 0.05)
    h.dazu("steinfeld", q((0.0, 0.0), (2.1, 0.0)), staender(0.1, 2.0, 3, 4.1, 6.0) + [(0.0, 2.1, 3.95, 4.15)], HO, 0.05)
    h.dazu("dachplatten", [[z(-0.2, -1.9, 3.35), z(2.1, -1.9, 3.35), z(2.1, 0.0, 4.1), z(-0.2, 0.0, 4.1)]], D, HO)
    h.dazu("steinfeld", q((0.0, -1.65), (2.1, -1.65)), [(0.0, 0.16, 0.0, 3.4), (0.0, 2.1, 3.2, 3.38)], HO, 0.12)
    h.dazu("treppe", q((0.0, 0.0), (2.1, 0.0)), 1.1, 1.3, 1.2, 6, "vor", 0.3, "Sockelstein")
    h.dazu("dachflaeche", [h.f(k)[0] for k in range(9, 15)] + q((15.1, 3.0), (10.8, 3.0), (10.8, 0.0), (8.0, 0.0)), 4.85, "Blech")
    h.dazu("steinfeld", 9, [(0.0, 1.9, 4.0, 4.12)], S, 0.06)
    h.dazu("steinfeld", 11, [(0.0, 3.1, 4.0, 4.12)], S, 0.06)
    h.dazu("dachplatten", [[z(13.2, 2.7, 5.7), z(13.2, 8.3, 5.7), z(10.7, 8.3, 8.4), z(10.7, 2.7, 8.4)]], D, HO)
    h.dazu("kamin", z(4.6, 3.2)[:2], 10.5, 15.0, f=5)
    return dict(dach=D, giebelstoff=P, ohnedach=(0,), ohnegiebel=(0,), saum=False, kranz=dict(stein=S, vor_=0.2, hoch=0.3, rinne=False), kranz_ohne=(0, 1, 2, 3, 4, 5, 6, 7, 8, 15, 16, 17, 18), tuer=[(5, 1.1, -1.8)])


@V.haus("Franken7", "Bf2C", "414_5656")
def fr7(h):
    """Frankenstraße 7, Reformvilla mit Schopfwalmgiebel, Fachwerk und Holzveranda mit Dachterrasse. Foto Frankenstraße 7 09-2012.jpg von Südwesten. Der Wandbewuchs fehlt. ANNAHME: Nord- und Ostseite"""
    P, S, D, HO, W = "Putz#b49a8c", "Stein#a08a78", "Dach#93513e", "Glatt#432a24", "Fensterweiss"
    A = stil(P, [(0.7, 0.6, 2.1), (4.6, 0.9, 1.65)], sockel=0.5, stein=P, rahmen=W, b=1.05, sockelstoff=S)
    h.traufen({(0, 1): 8.8, (13, 14): 8.8, (2, 7): 8.9, 11: 8.9, 12: 8.9, (8, 10): 4.7})
    h.rundum(A, {**{k: "weg" for k in range(2, 13)}, 0: [e(2.2), e(6.0)], 1: [], 13: [], 14: []})
    h.front(h.f(2)[0], h.bei(2, 3.5), {**A, "oben": 8.9, "achsen": [e(2.0, je={0: tuer(0.8, 3.1, 1.2, "Holzbraun")})]})
    F = paar(h, 6, -4.6, 5.4)
    h.front(*F, {**A, "oben": 8.9, "achsen": [e(2.6, je={0: AUS}), e(6.4), e(8.7)]})
    h.dazu("holzerker", F, 1.1, 4.0, 0.7, 3.5, 0.9, 3, P, 1, 0.7, 0.35, W, 0.18, D)
    h.dazu("dachplatten", [[raum(h, 6, *w) for w in ((-3.8, -1.2, 3.45), (-0.3, -1.2, 3.45), (-0.5, 0.0, 4.2), (-3.6, 0.0, 4.2))]], D, HO)
    K = schopfwalm(h, 6, -4.6, 5.4, 0.0, 13.2, 8.9, 13.3, 11.7, 0.6, 0.55, 1.3, D, HO, True)
    fe = [(5.0 + d, 0.75, 0.75, 1.95) for d in (-0.95, 0.0, 0.95)]
    h.dazu("giebelwand", F, K, P, fe, y=8.9, stein=HO, kante=0.0)
    h.dazu("steinfeld", F, [(0.0, 10.0, 8.0, 8.2), (0.5, 9.5, 9.35, 9.5), (2.2, 7.8, 11.0, 11.15)] + staender(0.3, 2.9, 3, 8.2, 9.4) + staender(7.1, 9.7, 3, 8.2, 9.4) + staender(2.4, 3.4, 2, 9.5, 11.1) + staender(6.6, 7.6, 2, 9.5, 11.1), HO, 0.05)
    R_ = h.f(12)
    h.front(*R_, {**A, "oben": 8.9, "achsen": [e(2.0), e(5.0), e(8.0)]})
    h.dazu("giebelwand", R_, K, P, [(5.0, 1.0, 0.8, 2.0)], y=8.9, stein=P, kante=0.0)
    h.front(raum(h, 6, -4.6, 3.5, 0)[:2], raum(h, 6, -4.6, 0.0, 0)[:2], {**A, "oben": 8.9, "achsen": []})
    G = (raum(h, 6, 5.4, 0.0, 0)[:2], raum(h, 6, 5.4, 13.2, 0)[:2])
    h.front(*G, {**A, "oben": 8.9, "achsen": [e(3.4, je={0: AUS, 1: tuer(4.8, 6.9, 1.2, W)}), e(5.4, je={0: AUS}), e(8.6), e(11.4)]})
    # Südgiebel über der Veranda
    quergiebel(h, G, 1.7, 6.9, 9.1, 12.6, 4.6, P, 8.0, ueber=0.5, vorn=0.75, holz=HO, loecher=[(1.7 + 2.6 + d, 0.6, 0.55, 1.7) for d in (-0.75, 0.0, 0.75)])
    h.dazu("steinfeld", G, [(0.0, 9.0, 8.0, 8.2), (1.75, 6.85, 9.2, 9.35)] + staender(0.15, 8.9, 9, 8.2, 8.9), HO, 0.06)
    VA = (raum(h, 6, 5.4, 2.0, 0)[:2], raum(h, 6, 5.4, 6.6, 0)[:2])
    h.dazu("holzerker", VA, 0.0, 4.6, 0.0, 4.5, 3.4, 3, HO, 3, 1.5, 1.05, W, 0.2, "Blech")
    h.dazu("bruestung", [raum(h, 6, *w, 0)[:2] for w in ((5.4, 1.85), (8.95, 1.85), (8.95, 6.75), (5.4, 6.75))], 4.6, "docken", HO, 0.95)
    walmdach(h, 6, -7.2, -4.0, 3.5, 13.2, 8.7, 10.6, 0.4, D, HO)
    h.dazu("kamin", raum(h, 6, 1.6, 8.0, 0)[:2], 12.0, 14.6, f=6)
    return dict(dach=D, giebelstoff=P, ohnedach=(0, 1, 2, 3), ohnegiebel=(0, 1, 2, 3), saum=False, kranz=False, tuer=[(2, 2.0, 0.0)])


@V.haus("Franken8", "BnU6", "414_5656")
def fr8(h):
    """Frankenstraße 8, Villa von Gayl (1903), Fachwerkgiebel und offene Bogenloggia. Foto Frankenstraße 8 10-2012.jpg von Südosten, Dachform nach dem Luftbild. ANNAHME: Obergeschoss über der Loggia (hinter dem Baum), Nord- und Westseite"""
    P, S, D, HO, W = "Putz#dcd2be", "Stein#a49a80", "Dach#b0593c", "Glatt#2f2b2b", "Fensterweiss"
    A = stil(P, [(1.9, 0.9, 1.95), (5.7, 0.9, 1.95)], sockel=1.75, stein=S, rahmen=W, b=1.05, sockelstoff=P, baender=[(1.7, 0.16, 0.08)])
    h.traufen({(2, 6): 8.7, 0: 10.4, 1: 10.4, 7: 9.6})
    h.rundum(A, {7: "weg", 5: "weg", 6: [], 0: [e(2.0), e(5.0), e(8.4), e(11.6), e(14.0)], 1: [e(2.4), e(5.6)], 2: [], 3: [e(2.6, je={0: tuer(1.9, 4.2, 1.2, "Holzbraun")})], 4: "weg"})
    dr = dict(drilling=True, b=0.95, b2=0.8)
    h.front(*h.f(7), {**A, "oben": 9.7, "achsen": [e(4.05, je={0: dict(dach="dreieck", **dr), 1: dict(dach="gerade", **dr)})]})
    h.dazu("steinfeld", 7, [(2.4, 5.7, 8.65, 9.1)], S, 0.05)
    h.dazu("giebelwand", 7, [(0.0, 0.0), (0.0, 0.8), (4.05, 4.85), (8.1, 0.8), (8.1, 0.0)], P, [(4.05 + d, 0.65, 1.15, 2.25) for d in (-1.2, -0.4, 0.4, 1.2)], y=9.6, stein=HO, kante=0.0)
    h.dazu("steinfeld", 7, [(0.0, 8.1, 9.55, 9.85), (0.1, 8.0, 10.45, 10.6), (1.6, 6.5, 11.95, 12.12), (2.5, 5.6, 12.85, 13.0)] + staender(0.1, 8.0, 12, 9.8, 10.5, 0.14) + [w for x in (0.82, 1.54, 6.56, 7.28) for w in [(x - 0.07, x + 0.07, 10.5, 9.6 + min(x, 8.1 - x) + 0.75)]] + staender(2.3, 5.8, 5, 12.0, 12.6, 0.14), HO, 0.05)
    h.dazu("steinfeld", 7, [(2.2, 5.9, 10.5, 10.7)], HO, 0.3)
    z = lambda x, t, y=0: raum(h, 7, x, t, y)                                                       # noqa: E731
    q = lambda *w: [z(*p)[:2] for p in w]                                                           # noqa: E731
    h.dazu("sattel", q((8.1, 0.0), (8.1, 15.5), (0.0, 15.5), (0.0, 0.0)), 10.4, 14.45, 0.55, 0.65, D, HO)
    R_ = (h.f(1)[0], h.bei(1, 8.1))
    h.dazu("giebelwand", R_, [(0.0, 0.0), (4.05, 4.0), (8.1, 0.0)], P, [(4.05, 1.0, 0.8, 2.0)], y=10.4, stein=S, kante=0.0)
    # Loggia
    h.front(*h.f(5), {**A, "oben": 8.7, "achsen": [e(2.68, je={0: dict(art="loch", o=oeffnung(2.68, 3.3, 2.0, 5.8, "korb"), bau=lambda *_: None), 1: AUS}), e(1.6, je={0: AUS}), e(3.8, je={0: AUS})]})
    h.dazu("bruestung", [h.bei(5, 1.05, 0.12), h.bei(5, 4.3, 0.12)], 2.0, "docken", "Fensterweiss", 0.95)
    h.dazu("steinfeld", 5, [(0.0, 1.0, 2.95, 3.1), (4.35, 5.35, 2.95, 3.1), (0.0, 1.0, 4.4, 4.52), (4.35, 5.35, 4.4, 4.52), (0.0, 5.35, 6.25, 6.4)], S, 0.05)
    h.front(*h.f(4), {**A, "oben": 8.7, "achsen": [loch(15.5, 1.6, 2.0, 5.4, "rund"), e(12.4), e(9.4), e(5.6), e(2.4)]})
    h.dazu("loggia", 5, 0.15, 5.3, 1.95, 5.95, 2.9, [(2.9, 1.3, 0.05, 2.5, "gerade")], P, (True, False))
    h.dazu("innenwand", 5, 0.0, 5.3, 1.95, 5.95, [(2.68, 3.3, 2.0, 5.8, "korb")], P)
    h.dazu("innenwand", 4, h.lang(4) - 2.95, h.lang(4), 1.95, 5.95, [(15.5, 1.6, 2.0, 5.4, "rund")], P)
    h.dazu("dachplatten", [[z(-6.0, -1.35, 8.35), z(-0.05, -1.35, 8.35), z(-0.05, 0.8, 10.35), z(3.4, 4.6, 13.9), z(-6.0, 4.6, 13.9)], [z(3.4, 10.4, 8.35), z(-6.0, 10.4, 8.35), z(-6.0, 4.6, 13.9), z(3.4, 4.6, 13.9)], [z(-5.9, 9.0, 8.5), z(-5.9, 16.8, 8.5), z(4.05, 16.8, 14.3), z(4.05, 9.0, 14.3)]], D, HO)
    h.dazu("giebelwand", 4, [(6.4, 0.0), (11.7, 4.95), (17.02, 0.0)], P, [(11.0, 0.9, 0.7, 2.0), (12.4, 0.9, 0.7, 2.0)], y=8.7, stein=S, kante=0.0)
    h.dazu("giebelwand", 3, [(0.0, 0.0), (0.0, 3.1), (5.26, 0.05), (5.26, 0.0)], P, (), y=8.7, stein=S, kante=0.0)
    h.dazu("wandfeld", (h.bei(3, 0.0, 0.34), h.bei(3, 0.0)), [(0.0, 8.6), (0.34, 8.6), (0.34, 11.8), (0.0, 11.8)], P)
    h.dazu("kamin", z(2.4, 6.8)[:2], 13.0, 15.6, f=7)
    return dict(dach=D, giebelstoff=P, ohnedach=(0, 1), ohnegiebel=(0, 1), saum=False, kranz=False, tuer=[(3, 2.6, 0.0)])

@V.haus("Mendelssohn4", "DTTy", "414_5656")
def me4(h):
    """Mendelssohnallee 4, weiße Reformvilla mit Walmdach, Klappläden, steinernen Konsolen und Anbau mit Austritt. Foto Mendelssohnallee 4 01-2013.jpg von Osten. Zuordnung über Grundriss, Dach und Anbau im Luftbild (Kartengebäude DTTy, nicht EtWD). ANNAHME: Dachfarbe nach dem
    Luftbild (im Foto verschneit), Südwest- und Nordwestseite"""
    P, S, D, W = "Putz#dedcd4", "Stein#988c76", "Dach#9a5a48", "Fensterweiss"
    A = stil(P, [(1.1, 0.8, 1.9), (4.6, 0.8, 1.9)], sockel=0.9, stein="Stein#cfcabd", rahmen=W, b=1.0, sockelstoff=P)
    h.traufen({(2, 7): 8.0, 1: 8.0, 0: 4.1, 8: 4.1, 9: 4.1})
    h.rundum(A, {7: [e(1.7)], 1: [e(1.6)], 6: [e(2.4), e(6.4), e(10.6)], 5: [e(2.2), e(5.6), e(9.0)], 4: [], 3: [], 2: [e(2.2, je={0: tuer(1.2, 3.5, 1.2, "Holzbraun")}), e(5.6), e(9.0)], 8: [e(1.0, je={0: dict(br=0.5)})], 9: [e(1.65, b=1.3, je={0: dict(br=0.5)})], 0: [e(1.0, je={0: dict(br=0.5)})]})
    h.front(h.bei(7, 3.1), h.bei(7, 6.5), {**A, "oben": 8.0, "achsen": [e(1.7, je={0: AUS, 1: tuer(4.6, 7.3, 1.1, W)})]})
    L = lambda xs: [(x, 1.0, y, y + 1.9) for x in xs for y in (1.9, 5.4)]                           # noqa: E731
    h.dazu("klappladen", 6, L((2.4, 6.4, 10.6)), "Fensterweiss")
    h.dazu("klappladen", 7, [(1.7, 1.0, 5.4, 7.3), (4.8, 1.1, 4.9, 7.3), (7.9, 1.0, 5.4, 7.3)], "Fensterweiss")
    h.dazu("steinfeld", 7, [(x, x + 0.6, 7.25, 7.95) for x in (0.05, 2.9, 6.0, 8.95)], S, 0.2)
    h.dazu("steinfeld", 6, [(12.75, 13.35, 7.25, 7.95)], S, 0.2)
    h.dazu("steinfeld", 9, [(x, x + 0.35, 3.1, 4.0) for x in (0.05, 0.85, 2.92)], S, 0.12)
    h.dazu("altan", h.zug(8, 0), 4.2, "mauer", P, 0.18)
    walmdach(h, 7, 0.0, 9.6, 0.0, 13.4, 7.9, 12.3, 0.75, D, "Glatt#3a322e")
    h.dazu("dachplatten", [[raum(h, 7, *w) for w in ((9.0, 10.6, 8.4), (11.9, 10.6, 7.9), (11.9, 14.1, 7.9), (9.0, 14.1, 8.4))]], D, "Glatt#3a322e")
    h.dazu("zwerchhaus", 7, 3.7, 5.9, 8.4, 9.3, [(4.8, 1.7, 8.5, 9.6)], "dreieck", 1.1, 3.0, t=0.6, stoff=P, stein=P, rahmen=W, dach=D, ueber=0.25)
    h.dazu("kamin", raum(h, 7, 3.6, 7.0, 0)[:2], 11.0, 13.6, f=7)
    return dict(dach=D, giebelstoff=P, ohnedach=(0, 1), ohnegiebel=(0, 1), saum=False, kranz=False, tuer=[(2, 2.2, 0.0)])


@V.haus("Mendelssohn9", "J3os", "414_5656")
def me9(h):
    """Mendelssohnallee 9, weiße Mietvilla mit Sandsteinfenstern der Semper-Nicolai-Schule. Foto Mendelssohnallee 9 09-2012.jpg von Süden. Zuordnung nach Lage und Frontbreite, die Figuren im Garten fehlen. ANNAHME: übrige drei Seiten"""
    P, S, D, W = "Putz#e2dfd6", "Stein#bda275", "Dach#9c5744", "Fensterweiss"
    A = stil(P, [(1.8, 0.9, 2.1), (5.9, 0.9, 2.1)], sockel=1.7, stein=S, rahmen=W, b=1.05, sockelstoff=P, baender=[(1.7, 0.16, 0.08), (9.9, 0.14, 0.05)])
    h.traufen({(0, 3): 10.8})
    h.rundum(A, {2: "weg", 1: [e(2.4), e(5.6), e(8.6), e(11.6)], 3: [e(2.4), e(5.6), e(8.6), e(11.6)], 0: [e(2.6), e(6.9, je={0: tuer(1.8, 4.6, 1.3, W)}), e(11.2)]})
    dr = dict(drilling=True, b=1.0, b2=0.62)
    h.front(*h.f(2), {**A, "oben": 10.8, "achsen": [e(2.5, je={0: dict(form="rund", b=1.1, fh=2.3), 1: dict(dach="gerade")}), e(6.4, je={0: dict(dach="dreieck", **dr), 1: dict(dach="gerade", **dr)}), e(9.95, b=1.5), e(12.05, b=1.5)]})
    h.dazu("steinfeld", 2, [(0.0, 4.5, 9.85, 10.3)] + [(x, x + 0.3, y, y + 4.0 * (y < 3) + 3.1 * (y > 3)) for x in (1.45, 3.25) for y in (1.9, 6.6)] + [(1.3, 3.7, 9.4, 9.85), (0.4, 0.9, 10.2, 10.6), (1.7, 2.2, 10.2, 10.6), (2.8, 3.3, 10.2, 10.6), (3.9, 4.4, 10.2, 10.6)], S, 0.1)
    h.dazu("platte", 2, 2.5, 2.3, 5.95, "baluster", 0.45, S)
    for y0, o in ((1.9, 5.45), (6.0, 9.75)):
        h.dazu("steinfeld", 2, [(8.7, 13.3, y0, y0 + 0.75), (8.7, 13.3, o - 0.6, o), (8.7, 8.98, y0 + 0.75, o - 0.6), (13.02, 13.3, y0 + 0.75, o - 0.6), (8.6, 13.4, o, o + 0.16)], S, 0.14)
        h.dazu("saeulen", 2, (11.0,), -0.16, y0 + 0.75, o - 0.6, 0.17, S)
    h.dazu("kellerfenster", 2, (2.5, 5.9, 6.9, 10.6, 11.4), 0.75, S)
    h.dazu("kamin", h.bei(2, 5.0, 6.0), 12.5, 15.0, f=2)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.5), kranz_dazu=[(10.8, list(h.f(2)))], tuer=[(0, 6.9, 0.0)])


@V.haus("Mendelssohn11", "EKOX", "414_5656")
def me11(h):
    """Mendelssohnallee 11, Villa Ehnthold (1905) mit Fachwerk-Schopfwalmgiebel, Klappläden und offener Holzveranda im Obergeschoss. Foto Mendelssohnallee 11 09-2012.jpg von Süden. Praxisschilder und Bewuchs fehlen. ANNAHME: Erdgeschoss links
    (hinter Büschen), West- und Nordseite"""
    P, S, D, HO, W = "Putz#e3d3ae", "Stein#ab9668", "Dach#aa543b", "Glatt#5a423d", "Fensterweiss"
    A = stil(P, [(1.2, 0.9, 1.9), (4.9, 0.9, 1.7)], sockel=1.1, stein=S, rahmen=W, b=1.05, sockelstoff=S)
    h.traufen({(5, 9): 8.65, 0: 8.65, 1: 8.65, (2, 4): 5.0})
    h.rundum(A, {6: "weg", 7: "weg", 5: [e(1.7), e(4.6)], 4: [], 3: [e(1.6), e(4.3)], 2: [], 1: [e(2.4)], 0: [e(2.2, je={0: tuer(1.2, 3.5, 1.2, "Holzbraun")}), e(6.0)], 9: [], 8: [e(2.8)]})
    F = paar(h, 6, 0.0, 8.0)
    h.front(*F, {**A, "oben": 8.9, "achsen": [e(1.9), e(5.6)]})
    h.dazu("klappladen", F, [(x, 1.05, 5.8, 7.5) for x in (1.9, 5.6)], HO)
    K = schopfwalm(h, 6, 0.0, 8.0, 0.0, 12.0, 8.3, 13.4, 11.4, 0.75, 0.7, 1.3, D, HO, True)
    h.dazu("giebelwand", F, [(0.0, 0.0), (0.0, 0.0)] + K[1:-1] + [(8.0, 0.0)], P, [(4.0 + d_ * 0.72, 0.52, 0.95, 2.15) for d_ in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5)], y=8.3, stein=HO, kante=0.0)
    h.dazu("steinfeld", F, [(0.0, 8.0, 7.95, 8.2), (0.4, 7.6, 8.95, 9.1), (1.9, 6.1, 10.55, 10.7)] + staender(0.12, 7.88, 11, 8.2, 8.95) + [w for x in (0.9, 1.65, 6.35, 7.1) for w in [(x - 0.08, x + 0.08, 9.1, 8.25 + min(x, 8 - x) * 1.27)]] + staender(2.0, 6.0, 6, 10.7, 11.35), HO, 0.05)
    # rechts: Bogenfenster im Erdgeschoss, darüber offene Veranda
    G = (h.bei(6, 8.0), h.bei(6, 13.61))
    gr = dict(form="korb", b=3.5, fh=2.6, br=0.7, teilung="drei")
    h.front(*G, {**A, "oben": 4.9, "achsen": [e(2.9, je={0: gr})]})
    h.front(*paar(h, 6, 8.0, 13.6, 1.8), {**A, "oben": 8.9, "achsen": [e(1.5, je={0: AUS}), e(3.9, je={0: AUS, 1: tuer(4.9, 7.4, 1.4, W)})]})
    h.front(raum(h, 6, 8.0, 0.0, 0)[:2], raum(h, 6, 8.0, 1.8, 0)[:2], {**A, "oben": 8.9, "achsen": []})
    h.front(h.f(7)[0], h.bei(7, 1.8), {**A, "oben": 4.9, "achsen": [e(0.9, je={0: dict(b=0.8, form="rund", fh=2.3)})]})
    h.front(h.bei(7, 1.8), h.f(7)[1], {**A, "oben": 8.9, "achsen": [e(2.0), e(4.6), e(8.0), e(10.6)]})
    h.dazu("klappladen", 7, [(x, 1.05, 5.8, 7.5) for x in (3.8, 6.4, 9.8, 12.4)], HO)
    h.dazu("laube", paar(h, 6, 8.0, 13.6, 1.8), 0.05, 5.55, 4.95, 1.75, 3.6, 3, "kreuz", HO, None, kragen=False, seiten=(False, True), bhoch=1.0)
    h.dazu("steinfeld", G, [(0.0, 5.6, 4.75, 4.95)], S, 0.1)
    z = lambda x, t, y: raum(h, 6, x, t, y)                                                         # noqa: E731
    h.dazu("dachplatten", [[z(8.3, -0.6, 8.35), z(14.5, -0.6, 8.35), z(14.5, 7.0, 14.6), z(4.0, 7.0, 14.6), z(4.0, 5.5, 13.35)], [z(14.5, 14.7, 8.35), z(-0.6, 14.7, 8.35), z(3.0, 7.0, 14.6), z(14.5, 7.0, 14.6)], [z(-0.6, 14.7, 8.35), z(-0.6, 0.6, 8.35), z(3.0, 7.0, 14.6)]], D, HO)
    h.dazu("giebelwand", 7, [(0.0, 0.0), (7.05, 5.8), (14.1, 0.0)], P, [(5.9, 0.9, 0.9, 2.2), (7.05, 0.9, 0.9, 2.2), (8.2, 0.9, 0.9, 2.2)], y=8.75, stein=HO, kante=0.0)
    h.dazu("steinfeld", 7, [(0.0, 14.1, 8.6, 8.8), (1.4, 12.7, 9.4, 9.55)] + staender(0.9, 13.2, 12, 8.8, 9.4) + [(x - 0.08, x + 0.08, 9.5, 8.7 + 0.82 * min(x, 14.1 - x)) for x in (2.9, 4.4, 9.7, 11.2)], HO, 0.05)
    walmdach(h, 6, -0.6, 7.8, 13.0, 17.1, 8.7, 11.6, 0.45, D, HO)
    h.dazu("dachplatten", [[z(-2.1, 5.8, 4.9), z(-2.1, 12.6, 4.9), z(0.0, 12.6, 6.2), z(0.0, 5.8, 6.2)]], D, HO)
    h.dazu("kamin", z(8.6, 6.0, 0)[:2], 13.5, 15.8, f=6)
    return dict(dach=D, giebelstoff=P, ohnedach=(0, 1, 2), ohnegiebel=(0, 1, 2), saum=False, kranz=False, tuer=[(0, 2.2, 0.0)])


@V.haus("Mendelssohn19", "CWKq", "414_5656")
def me19(h):
    """Mendelssohnallee 19, Mietvilla mit Schiefermansarde, rundem Treppenturm unter welscher Haube und geschweiftem Giebel. Foto Mendelssohnallee 19.jpg von Südwesten. ANNAHME: rechtes Drittel der Straßenseite (hinter Nadelbäumen), Ost- und
    Nordseite"""
    P, S, D, W, L_ = "Putz#dfcd9c", "Stein#cbbd92", "Schiefer#4d535d", "Fensterweiss", "Glatt#37452f"
    A = stil(P, [(1.2, 0.8, 1.95), (4.6, 0.75, 1.85)], sockel=1.0, stein=S, rahmen=W, b=1.1, sockelstoff=S, baender=[(4.2, 0.14, 0.05)])
    h.traufen({(0, 3): 8.0, (4, 6): 8.0, (7, 13): 8.0})
    h.rundum(A, {4: "weg", 5: "weg", 6: "weg", 7: [e(1.4), e(3.9)], 8: [e(1.9), e(5.0, je={1: tuer(4.6, 7.2, 1.2, W)}), e(8.0)], 9: [], 10: [e(2.3, b=1.6), e(6.4), e(8.6)], 11: [e(2.0), e(4.8)], 12: [e(1.9)], 13: [e(2.4), e(5.6), e(8.2)], 0: [e(2.0), e(5.9), e(9.8)], 1: [], 2: [], 3: [e(1.9)]})
    h.dazu("klappladen", 8, [(x, 1.1, 5.35, 7.2) for x in (1.9, 5.0, 8.0)], L_)
    h.dazu("klappladen", 7, [(x, 1.1, 5.35, 7.2) for x in (1.4, 3.9)], L_)
    h.dazu("platte", 8, 5.0, 2.6, 4.6, "gitter", 0.9, S)
    z = lambda x, t, y=0: raum(h, 8, x, t, y)                                                       # noqa: E731
    q = lambda *w: [z(*p)[:2] for p in w]                                                           # noqa: E731
    Z = q((0.0, 10.1), (0.0, 0.0), (19.2, 0.0), (19.2, 6.8), (15.4, 6.8), (15.4, 16.3), (3.6, 16.3), (3.6, 14.0), (1.7, 14.0), (1.7, 10.1))
    h.dazu("stumpf", Z, 8.0, 11.2, 0.75, D, D, 0.45, unter=S)
    h.dazu("dachflaeche", ringe(Z, 0.7), 11.18, D)
    walmdach(h, 8, 0.9, 18.4, 0.9, 9.4, 11.15, 14.6, 0.0, D, D)
    walmdach(h, 8, 4.3, 14.7, 5.0, 15.5, 11.15, 14.6, 0.0, D, D)
    for f, xs in ((8, (3.4, 6.6)), (10, (6.2, 8.4)), (7, (1.6, 3.6)), (13, (2.4, 6.4))):
        for x in xs:
            h.dazu("zwerchhaus", f, x - 0.75, x + 0.75, 8.9, 10.75, [(x, 1.15, 9.1, 10.5)], "pult", 0.12, 1.2, t=0.02, stoff=D, stein=W, rahmen=W, dach=D, ueber=0.08)
    G = paar(h, 10, 0.05, 4.65)
    h.dazu("giebelwand", G, schweif(2.3, [(2.3, 0.0), (2.2, 0.5), (1.72, 1.7, -0.12), (1.66, 3.1), (1.45, 4.1, 0.08), (0.85, 4.85, 0.1), (0.0, 5.05, 0.06)]), P, [(1.85, 0.6, 1.5, 2.85), (2.75, 0.6, 1.5, 2.85)], y=8.05, stein=S, rahmen=W, abdeckung=S)
    h.dazu("steinfeld", G, [(0.55, 4.05, 11.1, 11.3)], S, 0.12)
    h.dazu("sattel", [w for w in (raum(h, 10, 0.75, 5.0, 0)[:2], raum(h, 10, 0.75, 0.25, 0)[:2], raum(h, 10, 3.95, 0.25, 0)[:2], raum(h, 10, 3.95, 5.0, 0)[:2])], 11.2, 12.8, 0.0, 0.0, D, D)
    # Treppenturm und Windfang
    h.dazu("turm", z(0.35, 7.95)[:2], 2.15, 11.4, seiten=16, nach=270, reihen=[(2.6, 1.7, 0.75), (5.0, 1.5, 0.75), (9.0, 1.6, 0.8)], wo=(225, 270, 315), stoff=P, stein=S, rahmen=W, helmstoff=D, baender=((7.7, 0.2, 0.08),),
           helm=[(1.1, 0.0), (1.05, 0.2), (0.93, 0.48), (0.7, 0.74), (0.4, 0.92), (0.06, 1.0)], spitze=1.6)
    h.front(*q((0.0, 10.1), (0.0, 5.8)), {**A, "oben": 8.0, "achsen": []})
    B = q((-2.6, 5.8), (-2.6, 2.4), (0.0, 2.4))
    U = {**A, "reihen": A["reihen"][:1]}
    h.front(B[0], B[1], {**U, "oben": 3.7, "achsen": [e(1.7, je={0: dict(b=0.9, fh=1.3, br=0.9), 1: AUS})]})
    h.front(B[1], B[2], {**U, "oben": 3.7, "achsen": [e(1.3, je={0: tuer(1.2, 3.4, 1.2, "Holzbraun"), 1: AUS})]})
    h.dazu("stumpf", q((-2.6, 6.0), (-2.6, 2.4), (0.3, 2.4), (0.3, 6.0)), 3.7, 5.0, 1.25, D, D, 0.4)
    h.dazu("kamin", z(9.0, 6.0)[:2], 13.0, 15.6, f=8)
    return dict(dach=D, giebelstoff=P, ohnedach=(0, 1, 2, 3, 4), ohnegiebel=(0, 1, 2, 3, 4), saum=False, kranz=False, tuer=[((B[1], B[2]), 1.3, 0.0)])


@V.haus("Mendelssohn26", "B8PU", "414_5656")
def me26(h):
    """Mendelssohnallee 26, weiße Reformvilla (nach 1913) mit weit überstehendem Schieferwalmdach, Loggienvorbau, hohen Saalfenstern und eingeschossigem Seitenbau. Foto Villa Mendelssohnallee 26.jpg von Nordwesten. ANNAHME: Tiefe des Seitenbaus,
    Süd- und Ostseite"""
    P, S, D, W = "Putz#e3dfd2", "Stein#a5977a", "Schiefer#50565e", "Fensterweiss"
    A = stil(P, [(1.0, 1.2, 1.7), (5.2, 0.55, 2.0)], sockel=0.3, stein=S, rahmen=W, b=1.0, sockelstoff=P, baender=[(5.35, 0.18, 0.05)])
    h.traufen({(0, 8): 8.2})
    h.rundum(A, {0: "weg", 1: "weg", 2: "weg", 3: "weg", 6: "weg", 4: [e(1.45, je={0: AUS, 1: dict(b=1.25, fh=1.45, br=0.6)})], 5: [e(1.5, je={0: tuer(1.1, 3.4, 1.2, W), 1: dict(b=0.85, fh=1.4, br=0.6)})], 7: [e(2.0), e(4.9), e(7.8), e(10.7)], 8: [e(2.2), e(5.2), e(8.2), e(11.2), e(14.0)]})
    z = lambda x, t, y=0: raum(h, 6, x, t, y)                                                       # noqa: E731
    q = lambda *w: [z(*p)[:2] for p in w]                                                           # noqa: E731
    N = q((-2.8, 12.9), (-2.8, 3.6))
    h.front(*N, {**A, "oben": 8.2, "achsen": [e(1.6, je={0: AUS}), e(4.3, je={0: AUS, 1: tuer(5.2, 7.75, 1.1, W)}), e(7.4)]})
    # Loggienvorbau mit Austritt
    B = q((-4.4, 12.6), (-4.4, 7.6))
    U = {**A, "reihen": A["reihen"][:1]}
    h.front(B[0], B[1], {**U, "sockel": 0.3, "baender": [], "oben": 5.0, "achsen": [e(0.65 + 0.92 * i, je={0: dict(b=0.6, form="rund", fh=2.75, br=0.9), 1: AUS}) for i in range(5)]})
    h.front(q((-2.8, 12.6))[0], B[0], {**U, "baender": [], "oben": 5.0, "achsen": []})
    h.dazu("steinfeld", (B[0], B[1]), [(0.0, 5.0, 4.75, 5.0), (0.0, 5.0, 1.75, 1.9), (0.1, 4.8, 4.72, 5.0)] + [(0.3 + i * 0.62, 0.55 + i * 0.62, 4.4, 4.75) for i in range(8)] + [(0.3 + i * 1.1, 0.6 + i * 1.1, 1.45, 1.75) for i in range(5)], S, 0.14)
    h.dazu("bruestung", q((-2.85, 12.6), (-4.4, 12.6), (-4.4, 7.6), (-2.85, 7.6)), 5.0, "mauer", S, 0.6)
    h.dazu("dachflaeche", q((-2.8, 12.6), (-4.4, 12.6), (-4.4, 7.6), (-2.8, 7.6)), 5.0, "Sockelstein")
    h.dazu("turm", z(-3.3, 7.3)[:2], 1.05, 4.95, seiten=12, nach=346, reihen=(), stoff=P, stein=S, rahmen=W, helmstoff=D, helm=[(1.12, 0.0), (1.0, 0.35), (0.75, 0.75), (0.4, 1.0), (0.05, 1.1)], spitze=0.0, sockel=False)
    # Saalfenster über dem Seitenbau
    h.front(*h.f(6), {**A, "oben": 8.2, "achsen": [e(4.1, je={0: AUS, 1: dict(b=0.9, fh=1.0, br=0.6)})] + [e(x, je={0: AUS, 1: dict(b=0.75, fh=2.6, br=0.2, teilung="hoch")}) for x in (6.6, 8.1, 9.6, 11.6)]})
    C = q((3.0, 0.0), (3.0, -2.4), (13.3, -2.4), (13.3, 0.0))
    E_ = {**U, "baender": []}
    h.front(C[0], C[1], {**E_, "oben": 5.4, "achsen": []})
    h.front(C[2], C[3], {**E_, "oben": 5.4, "achsen": []})
    h.front(C[1], C[2], {**E_, "stein": S, "oben": 4.3, "achsen": [e(0.95 + 1.4 * i, je={0: dict(b=0.62, fh=0.7, br=2.25), 1: AUS}) for i in range(7)]})
    h.dazu("steinfeld", (C[1], C[2]), [(0.1, 10.2, 3.0, 3.15), (0.1, 10.2, 4.1, 4.25)] + [(0.95 + 1.4 * i + d_, 1.28 + 1.4 * i + d_, 3.15, 4.1) for i in range(7) for d_ in (-0.75, 0.42)], S, 0.07)
    h.dazu("dachplatten", [[z(2.8, -2.75, 4.2), z(13.5, -2.75, 4.2), z(13.5, -2.1, 5.4), z(2.8, -2.1, 5.4)]], D, S)
    h.dazu("dachflaeche", q((3.0, 0.0), (3.0, -2.15), (13.3, -2.15), (13.3, 0.0)), 5.38, "Sockelstein")
    # Windfang an der Tür
    h.dazu("dachplatten", [[z(-1.6, 1.0, 3.75), z(-1.6, 3.6, 3.75), z(0.0, 3.6, 4.9), z(0.0, 1.6, 4.9)]], D, S)
    h.dazu("saeulen", (q((0.0, 3.6))[0], q((0.0, 0.0))[0]), (2.1,), -1.35, 0.9, 3.65, 0.12, W)
    h.dazu("treppe", 5, 1.5, 1.6, 1.1, 5, "vor", 0.2, "Fensterweiss")
    UB = "Putz#d3cbb6"
    walmdach(h, 6, 0.0, 13.3, 0.0, 12.9, 8.35, 14.4, 1.15, D, UB, 6.6)
    h.dazu("dachplatten", [[z(-3.95, 2.45, 8.35), z(6.0, 2.45, 8.35), z(6.0, 8.25, 13.0), z(1.5, 8.25, 13.0)], [z(6.0, 14.05, 8.35), z(-3.95, 14.05, 8.35), z(1.5, 8.25, 13.0), z(6.0, 8.25, 13.0)], [z(-3.95, 14.05, 8.35), z(-3.95, 2.45, 8.35), z(1.5, 8.25, 13.0)]], D, UB)
    h.dazu("zwerchhaus", N, 2.9, 6.9, 8.9, 10.4, [(3.9 + 0.95 * i, 0.8, 9.15, 10.2) for i in range(3)], "walm", 1.2, 3.4, t=0.6, stoff=W, stein=W, rahmen=W, dach=D, ueber=0.35)
    h.dazu("kamin", z(3.2, 5.6)[:2], 11.0, 14.6, stoff=P, f=6)
    h.dazu("kamin", z(8.6, 6.4)[:2], 12.0, 15.4, stoff="Schiefer#50565e", f=6)
    return dict(dach=D, giebelstoff=P, kranz=False, saum=False, ohnedach=(0, 1), ohnegiebel=(0, 1), tuer=[(5, 1.5, -1.6)])


@V.haus("Pohland1", "FGF9", "414_5656")
def po1(h):
    """Pohlandstraße 1, Klinkervilla der deutschen Renaissance mit Treppenturm, Eckerker und Fachwerkaufsatz. Foto Pohlandstr1 Dresden aug2017 - 3.jpg von Westen. ANNAHME: Veranda (überwachsen), Nordost- und Südostseite"""
    K, S, D, W, HO = "Klinker#a4563a", "Stein#c6bea9", "Dach#6b534c", "Holzbraun", "Glatt#3b2620"
    A = stil(K, [(1.3, 0.9, 2.0), (5.0, 0.9, 1.85)], sockel=1.1, stein=S, rahmen=W, b=1.05, sockelstoff=S)
    h.traufen({0: 8.45, (1, 3): 7.6, 4: 8.45, (5, 10): 5.0, 11: 8.45, 12: 8.45, (13, 17): 8.45})
    h.rundum(A, {**{k: "weg" for k in (4, 7, 8, 9, 10, 12)}, 11: [e(1.75)], 0: [e(2.2), e(5.6), e(9.2)], 1: [], 2: [e(1.05, je={0: dict(b=0.6), 1: dict(b=0.6, fh=1.6)})], 3: [e(0.75, je={0: dict(b=0.5), 1: dict(b=0.5, fh=1.6)})], 5: [], 6: "weg", 13: [], 14: [],
                 15: [e(2.4), e(5.4), e(8.6), e(11.6)], 16: [], 17: []})
    z = lambda x, t, y=0: raum(h, 11, x, t, y)                                                      # noqa: E731
    q = lambda *w: [z(*p)[:2] for p in w]                                                           # noqa: E731
    F = q((-11.3, 0.0), (-3.3, 0.0))
    h.front(*F, {**A, "oben": 8.7, "achsen": [e(2.2, je={0: AUS}), e(6.6, je={0: AUS})]})
    # Eckerkerhaube
    P_ = [h.f(1)[0], h.f(2)[0], h.f(3)[0], h.f(3)[1]]
    h.dazu("stumpf", P_, 7.55, 8.9, 0.85, "Schiefer#4c4c50", "Schiefer#4c4c50", 0.25, unter=S)
    h.dazu("steinfeld", 2, [(0.0, 0.3, 1.2, 7.5), (1.79, 2.09, 1.2, 7.5), (0.0, 2.09, 4.6, 4.85), (0.0, 2.09, 7.2, 7.5)], S, 0.06)
    h.dazu("steinfeld", 3, [(1.2, 1.5, 1.2, 7.5), (0.0, 1.5, 4.6, 4.85), (0.0, 1.5, 7.2, 7.5)], S, 0.06)
    # Fachwerkaufsatz links vom Turm
    B = q((-7.4, 0.0), (-3.3, 0.0))
    h.dazu("holzerker", B, 0.0, 4.1, 7.9, 10.5, 0.45, 3, K, 1, 0.75, 0.45, HO, 0.3, D)
    h.dazu("steinfeld", (raum(h, 11, -7.4, -0.45, 0)[:2], raum(h, 11, -3.3, -0.45, 0)[:2]), staender(0.08, 4.02, 7, 7.9, 10.45, 0.14) + [(0.0, 4.1, 7.85, 8.05), (0.0, 4.1, 8.5, 8.62), (0.0, 4.1, 10.2, 10.5)], HO, 0.05)
    h.dazu("dachplatten", [[z(-7.8, -0.95, 10.45), z(-3.2, -0.95, 10.45), z(-3.2, 3.6, 11.7), z(-7.8, 3.6, 11.7)]], D, HO)
    h.dazu("eckkasten", *q((-7.4, 4.0), (-7.4, 0.0)), 8.6, 10.5, K, [], W)
    h.dazu("steinfeld", F, staender(0.1, 3.8, 6, 7.7, 8.6, 0.14) + [(0.0, 3.9, 7.6, 7.78)], HO, 0.06)
    # Veranda
    h.dazu("holzerker", q((-6.7, 0.0), (-3.6, 0.0)), 0.0, 3.1, 0.4, 4.7, 2.8, 3, HO, 2, 1.7, 0.5, "Holzbraun", 0.16, "Blech")
    # Treppenturm
    T = [(-3.3, 0.6), (-3.3, -1.3), (-1.05, -1.4), (0.0, -0.4), (0.0, 4.6), (-3.3, 4.6)]
    R_ = q(*T)
    tf = {**A, "oben": 11.7}
    h.front(R_[0], R_[1], {**tf, "achsen": []})
    h.front(R_[1], R_[2], {**tf, "achsen": [e(1.15, je={0: dict(art="tuer", ab=0.4, bis=2.9, b=1.4, tuer=W), 1: AUS})]})
    h.front(R_[2], R_[3], {**tf, "achsen": []})
    h.dazu("eckkasten", R_[3], R_[4], -0.6, 11.7, K, [], W)
    h.dazu("eckkasten", q((-3.3, 4.6))[0], R_[0], 8.0, 11.7, K, [], W)
    for y in (3.7, 7.6):
        for x in (0.77, 1.53):
            h.dazu("fenster", (R_[1], R_[2]), x, 0.6, y, y + 2.35, S, W, "gerade", 0.16)
    h.dazu("steinfeld", (R_[1], R_[2]), [(0.45, 1.85, 5.0, 5.14), (0.45, 1.85, 9.0, 9.14), (0.2, 2.1, 3.05, 3.35), (0.3, 0.55, 0.4, 3.05), (1.75, 2.0, 0.4, 3.05), (0.0, 2.25, 11.35, 11.7)], S, 0.1)
    h.dazu("steinfeld", (R_[2], R_[3]), [(0.0, 1.4, 11.35, 11.7)], S, 0.1)
    h.dazu("steinfeld", (R_[3], R_[4]), [(0.0, 5.0, 11.35, 11.7)], S, 0.1)
    h.dazu("ovalfenster", (R_[1], R_[2]), 1.15, 10.75, 0.3, S, W, 0.2)
    h.dazu("stumpf", R_, 11.7, 13.1, 1.35, D, D, 0.4, unter=HO)
    h.dazu("treppe", (R_[1], R_[2]), 1.15, 1.7, 0.45, 2, "vor", 0.05, "Sockelstein")
    # Giebelseite
    h.front(*h.f(12), {**A, "oben": 8.7, "achsen": [e(1.9), e(4.6), e(7.3), e(9.9)]})
    for f, x in ((11, 1.75), (12, 1.9), (12, 4.6), (12, 7.3), (12, 9.9)):
        h.dazu("segmentgiebel", f, x, 1.35, 4.25, 0.42, 0.06, "Klinker#8a4630")
    L = 13.5
    h.dazu("giebelwand", q((4.35, 0.0), (4.35, 11.6)), [(0.0, 0.0), (6.75, 4.7), (11.6, 1.32), (11.6, 0.0)], K, [(5.4, 0.9, 0.8, 2.2), (6.9, 0.9, 0.8, 2.2)], y=8.6, stein=S, kante=0.0)
    h.dazu("ortgang", q((4.35, 0.0), (4.35, 11.6)), [(-0.5, 8.3), (6.75, 13.35), (12.1, 9.6)], 0.6, 0.0, holz=HO, brett=0.3)
    h.dazu("giebelwand", 0, [(0.0, 0.0), (5.9, 4.3), (11.7, 0.2)], K, [(5.9, 1.0, 0.8, 2.2)], y=8.6, stein=S, kante=0.0)
    h.dazu("sattel", q((-12.8, 0.0), (4.35, 0.0), (4.35, L), (-12.8, L)), 8.6, 13.3, 0.55, 0.5, D, HO)
    h.dazu("eckquader", (12, 13, 15), S)
    h.dazu("kamin", z(-4.5, 7.5)[:2], 12.5, 15.2, f=11)
    return dict(dach=D, giebelstoff=K, ohnedach=(0, 1, 2, 3), ohnegiebel=(0, 1, 2, 3), saum=False, kranz=False, tuer=[((R_[1], R_[2]), 1.15, -0.8)])


@V.haus("Pohland4", "HgCB", "414_5656")
def po4(h):
    """Pohlandstraße 4, landhausartige Villa (um 1875) mit zweigeschossiger Holzveranda und Laubsägearbeiten. Foto Pohlandstraße 4 08-2012.jpg von Südosten. ANNAHME: Seiten- und Rückfront (hinter Bäumen)"""
    P, S, D, HO, W = "Putz#b59d68", "Stein#a89b7e", "Blech", "Glatt#46302a", "Fensterweiss"
    A = stil(P, [(0.7, 0.8, 1.9), (4.2, 0.7, 1.85)], sockel=0.6, stein=S, rahmen=W, b=1.0, sockelstoff=S)
    h.traufen({(0, 14): 7.35})
    h.rundum(A, {**{k: "weg" for k in (8, 9, 10, 11, 12, 13)}, 7: [e(2.2)], 14: [e(2.0)], 6: [e(2.2), e(5.0), e(7.8)], 0: [e(2.2, je={0: tuer(0.8, 3.0, 1.1, "Holzbraun")}), e(5.0), e(7.8)], 1: [e(1.9)], 5: [e(1.9)], 3: [e(1.6), e(4.2)], 2: [], 4: []})
    F = (h.f(7)[1], h.f(14)[0])
    h.front(*F, {**A, "oben": 7.5, "achsen": [e(1.4, je={0: AUS}), e(2.9, je={0: AUS, 1: tuer(4.2, 6.7, 1.0, W)}), e(4.4, je={0: AUS})]})
    h.dazu("klappladen", 7, [(2.2, 1.0, 1.5, 3.4)], HO)
    h.dazu("klappladen", 14, [(2.0, 1.0, 1.5, 3.4)], HO)
    h.dazu("holzerker", F, 0.3, 5.45, 0.3, 4.05, 2.0, 3, HO, 1, 0.75, 0.3, HO, 0.16, HO)
    h.dazu("steinfeld", (raum(h, 10, 0.0, 0.0, 0)[:2], raum(h, 10, 5.15, 0.0, 0)[:2]), [(0.0, 5.15, 3.2, 3.32), (0.0, 5.15, 2.0, 2.1)], HO, 0.03)
    h.dazu("laube", F, 0.3, 5.45, 4.1, 2.0, 3.3, 3, "docken", HO, ("pult", D, 0.35), kragen=False, bhoch=0.95)
    R_ = [raum(h, 10, *w, 0)[:2] for w in ((-4.3, 11.8), (-4.3, 2.1), (9.25, 2.1), (9.25, 11.8))]
    h.dazu("stumpf", R_, 7.45, 8.7, 4.2, D, D, 0.75, unter=HO)
    h.dazu("dachplatten", [[raum(h, 10, *w) for w in ((5.9, 14.3, 7.35), (-0.9, 14.3, 7.35), (-0.4, 9.5, 8.2), (5.4, 9.5, 8.2))]], D, HO)
    h.dazu("kamin", raum(h, 10, 2.0, 7.4, 0)[:2], 8.4, 10.4, f=10)
    return dict(dach=D, giebelstoff=P, ohnedach=(0,), ohnegiebel=(0,), saum=False, kranz=False, tuer=[(0, 2.2, 0.0)])


@V.haus("Pohland5", "Dx1k", "414_5656")
def po5(h):
    """Pohlandstraße 5, neubarocke Mietvilla (1898/99) mit Schweifgiebel, Turmerker unter Ziegelhaube und roter Holzveranda. Foto Pohlandstraße 5 08-2012.jpg von Nordwesten, Dachform nach dem Luftbild. ANNAHME: Schweifgiebel der Südwest- und
    Südostseite (Luftbild und Denkmaltext), Nordostseite"""
    P, S, D, HO, W = "Putz#aab59c", "Stein#cbc0a4", "Dach#b2563a", "Glatt#842420", "Fensterweiss"
    A = stil(P, [(1.4, 0.7, 2.2, dict(form="korb", b=1.75)), (5.3, 0.8, 2.0), (9.0, 0.7, 1.55)], sockel=1.3, stein=S, rahmen=W, b=1.2, sockelstoff=P, baender=[(5.15, 0.18, 0.08)])
    Z = {**A, "reihen": A["reihen"][:2]}
    U = {**A, "reihen": A["reihen"][:1]}
    h.traufen({(0, 21): 9.6})
    h.rundum(Z, {**{k: "weg" for k in (1, 2, 3, 4, 5, 6, 7, 10, 13)}, 0: [e(2.0), e(5.6)], 8: [e(1.3, je={0: tuer(1.4, 3.7, 1.2, "Holzbraun"), 1: AUS})], 9: [], 11: [e(2.1)], 12: [], 14: [], 15: [e(0.54, je={0: dict(b=0.6), 1: dict(b=0.6)})], 16: [], 17: [e(2.2)], 18: [e(2.1)], 19: [], 20: [e(2.3)], 21: []})
    z = lambda x, t, y=0: raum(h, 7, x, t, y)                                                       # noqa: E731
    q = lambda *w: [z(*p)[:2] for p in w]                                                           # noqa: E731
    def giebel(F, b, oben, axs, y=11.4, auge=True):
        """Dreigeschossige Giebelwand mit geschweiftem Abschluss"""
        h.front(*F, {**A, "oben": y, "achsen": axs})
        m = b / 2
        h.dazu("giebelwand", F, schweif(m, [(m, 0.0), (m * 0.96, 0.8, 0.08), (m * 0.58, 1.75, 0.2), (m * 0.56, 2.35), (m * 0.5, 2.45), (m * 0.3, 3.1, 0.12), (0.0, 3.4, 0.08)]), P, (), y=y - 0.05, stein=S, rahmen=W, abdeckung=S)
        if auge:
            h.dazu("ovalfenster", F, m + 0.15, y + 0.95, 0.42, "Fensterweiss", W, 0.12)
        h.dazu("sattel", [raum(h, F, *w, 0)[:2] for w in ((0.1, 6.0), (0.1, 0.3), (b - 0.1, 0.3), (b - 0.1, 6.0))], y, y + 1.9, 0.0, 0.0, D, S)
        for a, c in (((0.0, 5.0), (0.0, 0.0)), ((b, 0.0), (b, 5.0))):
            h.dazu("eckkasten", raum(h, F, *a, 0)[:2], raum(h, F, *c, 0)[:2], 9.0, y, P, [], W)
    F5 = q((-4.3, 2.15), (0.0, 2.15))
    giebel(F5, 4.3, 14.8, [e(2.5, b=1.5)])
    h.dazu("steinfeld", F5, [(1.6, 3.4, 8.1, 9.6), (1.45, 3.55, 9.6, 9.75), (1.45, 3.55, 7.98, 8.1), (0.0, 0.7, 11.3, 11.5)], S, 0.08)
    h.dazu("ovalfenster", F5, 2.5, 8.85, 0.45, "Stein#b9ab88", None)
    # Straßenfront mit Turmerker
    h.front(*q((0.0, 2.15), (0.0, 0.0)), {**U, "oben": 5.3, "achsen": []})
    h.front(*q((0.0, 0.0), (0.9, 0.0)), {**U, "oben": 5.3, "achsen": []})
    h.front(*q((0.9, 0.0), (10.46, 0.0)), {**Z, "oben": 9.6, "achsen": [e(1.3, b=1.5), e(5.0), e(8.0)]})
    h.dazu("dachflaeche", q((0.0, 1.2), (0.0, 0.0), (0.9, 0.0)), 5.3, "Blech")
    E_ = q((0.0, 3.0), (0.0, 1.1), (0.9, 0.0), (3.5, 0.0), (4.4, 1.1), (4.4, 3.0))
    sf = [(0.71, 0.6, 6.1, 8.1, "gerade"), (0.71, 0.6, 9.7, 11.25, "gerade")]
    h.dazu("eckkasten", E_[0], E_[1], 5.3, 12.1, P, [], W)
    h.dazu("eckkasten", E_[1], E_[2], 5.3, 12.1, S, sf, W)
    h.dazu("eckkasten", E_[2], E_[3], 9.5, 12.1, S, [(1.3, 1.5, 9.7, 11.25, "gerade")], W)
    h.dazu("eckkasten", E_[3], E_[4], 9.5, 12.1, S, [], W)
    h.dazu("eckkasten", E_[4], E_[5], 9.5, 12.1, P, [], W)
    h.dazu("steinfeld", (E_[2], E_[3]), [(0.0, 2.6, y, y + 0.16) for y in (5.9, 8.3, 9.45)] + [(0.0, 0.42, 5.9, 8.3), (2.18, 2.6, 5.9, 8.3)], S, 0.07)
    h.dazu("steinfeld", (E_[1], E_[2]), [(0.0, 1.42, y, y + 0.16) for y in (5.9, 8.3, 9.45)], S, 0.07)
    h.dazu("stumpf", E_, 12.1, 13.9, 0.45, D, "Blech", 0.3, unter=S)
    h.dazu("zwerchhaus", (E_[2], E_[3]), 0.8, 1.8, 12.55, 13.6, [(1.3, 0.75, 12.65, 13.45)], "pult", 0.05, 0.6, t=0.0, stoff="Holzbraun", stein="Holzbraun", rahmen="Holzbraun", dach=D, ueber=0.05)
    # Veranda
    h.front(*q((-6.8, 3.4), (-6.8, 0.9)), {**U, "oben": 5.1, "achsen": []})
    h.front(*q((-6.8, 0.9), (-4.3, 0.9)), {**U, "oben": 5.1, "achsen": [e(1.25, b=1.5)]})
    h.front(*q((-4.3, 0.9), (-4.3, 2.15)), {**U, "oben": 5.1, "achsen": []})
    V_ = q((-6.8, 3.0), (-4.3, 3.0))
    h.dazu("laube", V_, 0.05, 2.45, 5.15, 2.0, 3.2, 2, "docken", HO, ("pult", D, 0.7), kragen=False, bhoch=0.95)
    h.dazu("eckkasten", *V_, 5.0, 9.6, P, [(1.2, 1.1, 5.2, 7.7, "gerade")], W)
    X = q((-6.8, 1.72))[0]                                                                          # Stirn der Seitenfront und Wangen der Laube
    h.front(h.f(0)[1], X, {**Z, "oben": 9.6, "achsen": []})
    h.dazu("eckkasten", X, V_[0], 5.1, 9.6, P, [], W)
    h.dazu("eckkasten", V_[1], F5[0], 5.1, 9.6, P, [], W)
    h.dazu("dachflaeche", q((-6.8, 3.0), (-6.8, 0.9), (-4.3, 0.9), (-4.3, 3.0)), 5.12, "Sockelstein")
    # Dächer
    M = q((-6.6, 10.1), (-6.6, 3.0), (4.4, 3.0), (4.4, 0.0), (10.5, 0.0), (11.3, 16.3), (7.2, 16.3), (7.2, 18.7), (-4.2, 18.9), (-4.2, 10.1))
    h.dazu("stumpf", M, 9.6, 13.4, 1.25, D, "Blech", 0.4, unter=S)
    for x in (6.3, 9.0):
        h.dazu("zwerchhaus", 7, x - 0.75, x + 0.75, 9.9, 11.9, [(x, 1.05, 10.2, 11.7)], "walm", 0.6, 1.8, t=0.05, stoff=D, stein=S, rahmen=W, dach=D, ueber=0.15)
    for x in (2.2, 5.8):
        h.dazu("zwerchhaus", 0, x - 0.75, x + 0.75, 9.9, 11.9, [(x, 1.05, 10.2, 11.7)], "walm", 0.6, 1.8, t=0.05, stoff=D, stein=S, rahmen=W, dach=D, ueber=0.15)
    h.front(h.bei(10, 0.0), h.bei(10, 4.2), {**Z, "oben": 9.6, "achsen": [e(2.1)]})
    h.front(h.bei(10, 8.8), h.bei(10, 13.17), {**Z, "oben": 9.6, "achsen": [e(2.1)]})
    giebel(vorsprung(h, 10, 4.2, 8.8, 0.5, {**A, "oben": 11.4}), 4.6, 14.8, [e(2.3, b=1.5)])
    giebel(vorsprung(h, 13, 0.0, 4.23, 0.5, {**A, "oben": 11.4}), 4.23, 14.8, [e(2.1, b=1.4)])
    h.dazu("treppe", 8, 1.3, 1.5, 1.4, 7, "vor", 0.1, "Sockelstein")
    h.dazu("dachplatten", [[raum(h, 8, *w) for w in ((0.4, -1.2, 4.0), (2.3, -1.2, 4.0), (2.3, 0.0, 4.6), (0.4, 0.0, 4.6))]], D, HO)
    h.dazu("kellerfenster", 7, (2.2, 5.9), 0.35, S)
    h.dazu("kamin", z(2.5, 9.0)[:2], 13.0, 15.4, f=7)
    return dict(dach=D, giebelstoff=P, ohnedach=(0,), ohnegiebel=(0,), saum=False, kranz=False, tuer=[(8, 1.3, -2.2)])


@V.haus("Berggarten10", "Islw", "416_5656")
def be10(h):
    """Berggartenstraße 10, älteres Landhaus mit flachen Giebeln und weiten Dachüberständen. Foto Berggartenstraße 10 08-2012.jpg von Nordosten. ANNAHME: Rück- und Seitenfronten. Das Relief im Giebel ist als schlichte Kartusche gebaut"""
    P, S, D, HO, W = "Putz#dcd8c8", "Stein#a59a84", "Dach#b0623f", "Glatt#33241f", "Fensterweiss"
    A = stil(P, [(1.7, 0.95, 1.55), (5.0, 0.95, 1.5)], sockel=1.6, stein="Stein#c9c2b0", rahmen=W, b=0.8, sockelstoff=S, baender=[(4.95, 0.12, 0.05)])
    N = {**A, "stein": S, "reihen": [A["reihen"][0], {**A["reihen"][1], "br": 0.95, "fh": 0.75}]}
    h.traufen({(10, 11): 8.2, 0: 8.2, (1, 3): 7.0, (7, 9): 7.0, (4, 6): 7.9})
    h.rundum(N, {11: "weg", 0: [], 10: [], 9: [e(2.0, je={0: dict(dach="gerade", b=0.95), 1: dict(b=1.0)})], 1: [e(1.8, je={0: dict(dach="gerade", b=0.95), 1: dict(b=1.0)})], 2: [e(2.4), e(4.9), e(7.4)], 8: [e(2.4), e(4.9, je={0: tuer(1.7, 4.2, 1.1, "Holzbraun")}), e(7.4)], 3: [e(2.0)], 7: [e(2.0)], 4: [], 6: [], 5: [e(1.6), e(3.8)]})
    x = h.lang(11) / 2
    h.front(*h.f(11), {**A, "oben": 8.2, "achsen": [e(1.15), e(x, b=1.4, je={0: dict(teilung="drei"), 1: dict(teilung="drei")}), e(2 * x - 1.15)]})
    h.dazu("steinfeld", 11, [(x - 0.28, x + 0.28, 8.3, 9.15), (x - 0.4, x + 0.4, 9.0, 9.15)], S, 0.1)
    h.dazu("giebelwand", 11, [(0.0, 0.0), (0.0, 0.15), (x, 1.62), (2 * x, 0.15), (2 * x, 0.0)], P, (), y=8.18, stein=P, kante=0.0)
    h.dazu("ueberstand", ueber=0.65, neig=0.55, holz=HO, stoff=D)
    for f, y0, y1 in ((11, 8.35, 9.85), (5, 8.1, 9.7), (2, 7.05, 9.75), (8, 7.05, 9.75)):
        m = h.lang(f) / 2
        g = (y1 - y0) / m
        h.dazu("ortgang", f, [(-0.65, y0 - 0.65 * g), (m, y1), (2 * m + 0.65, y0 - 0.65 * g)], 0.7, 0.0, holz=HO, stoff=D)
    h.dazu("kamin", h.bei(11, x + 0.6, 7.5), 9.4, 11.0, f=11)
    return dict(dach=D, giebelstoff=P, kranz=False, kranz_ohne=(2, 5, 8, 11), tuer=[(8, 4.9, 0.0)])

def punkte(h, f, *w):
    """Mehrere Punkte (x längs, t nach innen) der Front f in Spielkoordinaten"""
    return [raum(h, f, *p, 0)[:2] for p in w]


def nur(A, n, **k):
    """Fassadenangaben mit den unteren n Geschossen, für niedrige Vorbauten"""
    return {**A, "reihen": A["reihen"][:n], **k}


@V.haus("Scaria1", "JYGs", "416_5654")
def sc1(h):
    """Scariastraße 1, Mietvilla mit Kreuzgiebeldach und zweigeschossiger brauner Holzveranda, obenauf ein Balkon. Foto Scariastraße 1 09-2012.jpg von Westen. ANNAHME: Rück- und Seitenfronten, Erdgeschoss der Veranda (hinter der Fichte)"""
    P, S, D, HO, W = "Putz#c2a678", "Stein#d2c7ae", "Schiefer#5f6469", "Glatt#65422f", "Holzbraun"
    A = stil(P, [(1.7, 0.9, 1.95), (5.4, 0.9, 1.95)], sockel=1.5, stein=S, rahmen=W, b=1.0, sockelstoff="Stein#b0a48a", baender=[(1.5, 0.14, 0.06)])
    ge = {i: dict(dach="gerade") for i in (0, 1)}
    h.traufen({(3, 5): 9.7, (9, 11): 9.7, (0, 2): 8.6, (12, 13): 8.6, (6, 8): 8.4})
    h.rundum(A, {6: "weg", 7: "weg", 8: "weg", 5: [e(2.0, je=ge)], 9: [e(1.7, je=ge)], 4: [e(2.2), e(6.8)], 10: [e(2.2), e(6.8)], 13: [e(1.8, je={0: tuer(1.6, 3.8, 1.1, W)}), e(4.8)], 2: [e(1.4)], 12: [e(1.4)], 0: [], 1: [], 3: [], 11: []})
    F = paar(h, 7, 0.0, 5.68, 2.41)
    h.front(*F, {**A, "oben": 8.5, "achsen": []})
    G = paar(h, 7, -3.9, 9.0, 2.41)
    h.dazu("giebelwand", G, [(3.9, 0.0), (3.9, 1.2), (0.0, 1.2), (6.45, 3.4), (12.9, 1.2), (9.58, 1.2), (9.58, 0.0)], P, [(6.6, 1.5, 0.1, 2.2)], y=8.5, stein=S, rahmen=W, kante=0.0)
    N = punkte(h, 7, (9.0, 11.4), (-3.9, 11.4))
    h.dazu("giebelwand", N, [(0.0, 0.0), (6.45, 2.2), (12.9, 0.0)], P, (), y=9.65, stein=S, rahmen=W, kante=0.0)
    for k in (4, 10):
        h.dazu("giebelwand", k, [(0.0, 0.0), (4.5, 2.2), (9.0, 0.0)], P, [(4.5, 0.8, 0.4, 1.4)], y=9.65, stein=S, rahmen=W, kante=0.0)
    h.dazu("sattel", punkte(h, 7, (-3.9, 11.4), (-3.9, 2.4), (9.0, 2.4), (9.0, 11.4)), 9.7, 12.0, 0.8, 0.8, D, HO)
    h.dazu("sattel", punkte(h, 7, (-3.9, 2.4), (9.0, 2.4), (9.0, 11.4), (-3.9, 11.4)), 9.7, 12.0, 0.8, 0.8, D, HO)
    h.dazu("holzerker", F, 0.0, 5.68, 0.2, 4.75, 2.4, 3, HO, 2, 2.1, 0.4, W, 0.2, HO)
    h.dazu("holzerker", F, 0.0, 5.68, 4.75, 8.35, 2.4, 3, HO, 2, 1.35, 0.45, "Glatt#b5692f", 0.2, HO)
    V_ = punkte(h, 7, (0.0, 0.0), (5.68, 0.0))
    h.dazu("steinfeld", V_, [(-0.15, 5.83, 8.2, 8.5), (0.0, 5.68, 4.65, 4.85), (0.0, 5.68, 5.95, 6.08)] + [(x - 0.1, x + 0.1, 0.4, 8.2) for x in (0.1, 1.95, 3.75, 5.58)], HO, 0.07)
    h.dazu("bruestung", punkte(h, 7, (-0.15, 2.4), (-0.15, -0.15), (5.83, -0.15), (5.83, 2.4)), 8.5, "kreuz", HO, 1.0)
    h.dazu("ueberstand", ueber=0.8, neig=0.5, holz=HO, stoff=D)
    h.dazu("ortgang", paar(h, 7, -3.9, 9.0, 2.41), [(2.5, 9.6), (6.45, 12.0), (10.4, 9.6)], 0.8, 0.0, holz=HO, stoff=D)
    for k, m in ((4, 4.5), (10, 4.5)):
        h.dazu("ortgang", k, [(-0.8, 9.55), (m, 12.05), (2 * m + 0.8, 9.55)], 0.7, 0.0, holz=HO, stoff=D)
    h.dazu("kamin", raum(h, 7, -0.6, 7.0, 0)[:2], 10.8, 13.4, f=7)
    return dict(dach=D, giebelstoff=P, ohnedach=(0, 1), ohnegiebel=(0, 1), saum=False, kranz=False, kranz_ohne=(3, 4, 5, 6, 7, 8, 9, 10, 11, 13), tuer=[(13, 1.8, 0.0)])


@V.haus("Scaria2", "IAgE", "416_5654")
def sc2(h):
    """Scariastraße 2, weißes Eckhaus zum Niederwaldplatz mit Dreiecksgiebel und Schieferspitze an der Ecke. Foto Scariastraße 2 08-2012.jpg von Osten. ANNAHME: Platzseite, Balkone der Hofseite"""
    P, S, D, W = "Putz#e2e0d8", "Stein#cdbd92", "Schiefer#5a6068", "Holzbraun"
    A = stil(P, [(1.0, 0.75, 1.95), (4.7, 0.75, 2.0), (8.4, 0.75, 1.8)], sockel=0.9, stein=S, rahmen=W, b=1.0, sockelstoff=S, baender=[(4.35, 0.22, 0.09), (11.5, 0.2, 0.08)])
    ge = {1: dict(dach="gerade")}
    h.rundum(A, {5: [e(x, je=ge) for x in (1.5, 3.9, 6.3, 8.7, 11.0, 13.1)] + [e(16.2, je={1: dict(dach="dreieck")})], 0: [e(1.52, je={1: dict(dach="dreieck")})], 1: [e(x, je=ge) for x in (1.8, 4.4, 7.0, 9.6, 12.2, 15.2)], 2: [e(2.4, je={0: tuer(1.0, 3.3, 1.2, W)}), e(5.4), e(8.4)], 3: [], 4: [e(2.4), e(5.6), e(9.6)]})
    for f, a, b in ((5, 14.55, 17.84), (0, 0.0, 3.04), (1, 0.0, 3.2)):
        h.dazu("steinfeld", f, [(a, a + 0.35, 4.6, 11.4), (b - 0.35, b, 4.6, 11.4)], P, 0.06)
        if f != 1:
            h.dazu("giebelwand", f, [(a, 0.0), ((a + b) / 2, 1.5), (b, 0.0)], P, (), y=12.2, stein=S, rahmen=W, abdeckung=S, kante=0.1)
    o = raum(h, 0, 1.6, 1.9, 0)[:2]
    h.dazu("helm", o, 12.4, [(1.75, 0.0), (1.55, 0.35), (0.12, 4.6)], 8, 0.0, "Schiefer#4c5562", True, 1.6)
    h.dazu("kamin", raum(h, 5, 7.0, 7.0, 0)[:2], 14.0, 16.4, f=5)
    for y in (4.75, 8.45):
        h.dazu("laube", 4, 6.9, 11.6, y, 1.6, 2.7, 3, "gitter", "Glatt#4a4d50", None, kragen=False)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.5), tuer=[(2, 2.4, 0.0)])


@V.haus("Scaria3", "F5IL", "416_5654")
def sc3(h):
    """Scariastraße 3, kleine Villa mit weißer verglaster Bogenveranda und Drempelfenstern. Foto Scariastraße 3 09-2012.jpg von Süden. Der Wandbewuchs fehlt. ANNAHME: Höhe der Veranda über dem Gelände, Rück- und Seitenfronten"""
    P, S, D, W = "Putz#bba68a", "Stein#cbbfa6", "Schiefer#5d6063", "Fensterweiss"
    A = stil(P, [(1.0, 0.8, 1.9), (4.4, 0.7, 1.6)], sockel=0.8, stein=S, rahmen=W, b=0.95, sockelstoff="Stein#9f957f", baender=[(4.1, 0.16, 0.06)])
    h.traufen({5: 7.2, (0, 1): 7.1, 4: 7.1, 6: 7.1, 7: 7.1, (2, 3): 6.9, (8, 9): 5.4})
    h.rundum(A, {5: "weg", 6: [e(2.0), e(5.4), e(8.8)], 7: [e(2.1)], 8: [], 9: [e(1.9, je={0: tuer(0.8, 2.9, 1.1, "Holzbraun"), 1: AUS})], 0: [], 1: [], 2: [e(2.2)], 3: [], 4: [e(3.2)]})
    h.front(*paar(h, 5, 0.0, 6.0), {**A, "oben": 7.2, "achsen": [e(1.5, je={1: AUS}), e(3.1, je={1: AUS}), e(4.7, je={1: AUS})]})
    R_ = vorsprung(h, 5, 6.0, 10.13, 0.7, {**A, "oben": 7.4})
    h.front(*R_, {**A, "oben": 7.4, "achsen": [e(2.06, b=1.5)]})
    F = paar(h, 5, 0.0, 5.9)
    for x in (1.0, 1.7, 3.9, 4.6):
        h.dazu("fenster", F, x, 0.45, 5.7, 6.25, S, W, "gerade", 0.1)
    h.dazu("holzerker", F, 0.1, 5.8, 0.3, 4.7, 1.9, 3, W, 1, 1.3, 0.55, W, 0.22, "Blech")
    h.dazu("steinfeld", paar(h, 5, 0.1, 5.8, -1.9), [(-0.1, 5.8, 4.45, 4.75), (-0.05, 5.75, 1.45, 1.58)], W, 0.1)
    walmdach(h, 5, 0.0, 10.13, 0.0, 10.9, 7.2, 9.7, 0.45, D, P)
    walmdach(h, 5, 6.0, 10.13, -0.7, 5.0, 7.4, 9.2, 0.5, D, P)
    h.dazu("kamin", raum(h, 5, 5.4, 4.6, 0)[:2], 8.6, 11.0, f=5)
    return dict(dach=D, giebelstoff=P, ohnedach=(2,), ohnegiebel=(2,), kranz=dict(stein=S, vor_=0.45), tuer=[(9, 1.9, 0.0)])


@V.haus("Scaria4", "GGgt", "416_5654")
def sc4(h):
    """Scariastraße 4, cremegelbes Mietshaus mit zwei flachen Seitenrisaliten, Doppelfenstern und Eisenbalkonen. Foto Scariastraße 4 08-2012.jpg von Osten. ANNAHME: Seiten- und Hoffronten"""
    P, S, D, W = "Putz#d8c99a", "Stein#cbbd95", "Schiefer#5b6066", "Holzbraun"
    A = stil(P, [(0.9, 0.8, 2.0), (4.7, 0.8, 2.0), (8.5, 0.75, 1.8)], sockel=0.8, stein=S, rahmen=W, b=1.0, sockelstoff=S, baender=[(4.3, 0.22, 0.09), (8.15, 0.14, 0.05), (11.6, 0.16, 0.06)])
    ge, dr = {1: dict(dach="gerade")}, {1: dict(dach="dreieck")}
    bt = lambda o: {0: dict(b=1.7), 1: tuer(4.75, 7.45, 1.7, W), 2: tuer(8.55, 11.0, 1.7, W), **o}      # noqa: E731
    h.rundum(A, {7: "weg", 0: [e(2.4), e(5.4), e(8.5), e(11.5)], 6: [e(2.4), e(5.4), e(8.5), e(11.5)], 1: [e(2.3)], 2: [], 3: [e(1.9, je={0: tuer(0.6, 2.9, 1.2, W)})], 4: [], 5: [e(2.6)]})
    L = h.lang(7)
    h.front(h.bei(7, 3.4), h.bei(7, L - 3.4), {**A, "oben": 12.3, "achsen": [e(1.0, je=ge), e(2.65, je=dr), e(4.3, je=dr), e(5.95, je=ge)]})
    for a, b in ((0.0, 3.4), (L - 3.4, L)):
        F = vorsprung(h, 7, a, b, 0.25, {**A, "oben": 12.3})
        h.front(*F, {**A, "oben": 12.3, "achsen": [e(1.7, je=bt({}))]})
        for y in (4.65, 8.45):
            h.dazu("platte", F, 1.7, 2.6, y, "gitter", 0.9, S)
        h.dazu("steinfeld", F, [(0.0, 0.35, 4.6, 11.5), (3.05, 3.4, 4.6, 11.5)], S, 0.05)
    h.dazu("kamin", raum(h, 7, 4.0, 7.0, 0)[:2], 14.2, 16.6, f=7)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.5), kranz_umriss=True, kranz_ohne=(7,), kranz_dazu=[(12.3, [h.bei(7, 0.0, -0.25), h.bei(7, L, -0.25)])], tuer=[(3, 1.9, 0.0)])


@V.haus("Scaria8", "I0Ui", "416_5654")
def sc8(h):
    """Scariastraße 8, Mietshaus in gelbem Klinker mit Sandsteinverdachungen, Mittelrisalit und Balkon. Foto Scariastraße 8 08-2012.jpg von Norden. Der Rankenfries ist als glattes helles Band gebaut. ANNAHME: Seiten- und Hoffronten"""
    K, S, D, W = "Klinker#c09a55", "Stein#c9bb98", "Schiefer#5b6066", "Holzbraun"
    A = stil(K, [(0.9, 0.75, 2.1), (4.7, 0.75, 2.0), (8.5, 0.7, 1.6)], sockel=0.8, stein=S, rahmen=W, b=1.05, sockelstoff=S, baender=[(4.3, 0.3, 0.12), (5.2, 0.14, 0.05), (8.1, 0.16, 0.08), (9.0, 0.12, 0.05), (10.85, 0.12, 0.05)])
    dr, ge = {1: dict(dach="dreieck")}, {1: dict(dach="gerade")}
    h.rundum(A, {13: [e(1.6, je=ge), e(3.42, je={1: dict(art="tuer", ab=4.75, bis=7.45, b=1.1, tuer=W, tuerglas=True, dach="dreieck")}), e(5.24, je=ge)], 11: [e(2.25, je=dr)], 1: [e(2.2, je=dr)], 0: [], 12: [], 2: [e(2.4)], 3: [], 4: [e(1.6), e(4.5)], 5: [], 6: [e(2.5)],
                 7: [e(x) for x in (2.0, 5.0)] + [e(7.86, je={0: tuer(0.9, 3.3, 1.2, W)})] + [e(x) for x in (10.7, 13.7)], 8: [e(2.6)], 9: [], 10: [e(2.2), e(5.2), e(8.4)]})
    h.dazu("platte", 13, 3.42, 2.5, 4.7, "gitter", 1.0, S)
    for f in (13, 11, 1):
        h.dazu("steinfeld", f, [(0.0, h.lang(f), 11.0, 12.3)], "Putz#d9d2bb", 0.05)
    for f, xs in ((13, (1.6, 3.42, 5.24)), (11, (2.25,)), (1, (2.2,))):
        h.dazu("steinfeld", f, [(x - 0.75, x + 0.75, 4.75, 5.3) for x in xs], S, 0.06)
    h.dazu("kamin", raum(h, 13, 1.0, 9.0, 0)[:2], 14.4, 16.8, f=13)
    return dict(dach=D, giebelstoff=K, kranz=dict(stein=S, vor_=0.6), kranz_umriss=True, tuer=[(7, 7.86, 0.0)])


@V.haus("Scaria9", "C7fy", "416_5654")
def sc9(h):
    """Scariastraße 9, weiße Reformvilla mit Lisenen, hell eingelegten Brüstungsfeldern und steilem Schieferwalmdach. Foto Scariastraße 9 09-2012.jpg von Südwesten, Dachform nach dem Luftbild. ANNAHME: Rück- und Seitenfronten"""
    P, S, D, W, G = "Putz#dbd8cc", "Stein#c3bda9", "Schiefer#50565f", "Fensterweiss", "Glatt#8fb3a2"
    A = stil(P, [(1.2, 0.6, 2.2), (5.2, 0.7, 2.1)], sockel=1.0, stein=S, rahmen=W, b=1.25, sockelstoff=S)
    X = (1.75, 4.1, 6.42, 8.75, 11.1)
    h.traufen({(0, 10): 8.6})
    t_ = {0: tuer(1.25, 4.1, 1.4, W)}
    h.rundum(A, {2: [e(X[0], je=t_), e(X[1]), e(X[2]), e(X[3]), e(X[4], je=t_)], 1: [e(2.4), e(5.6), e(8.8)], 0: [], 3: [], 4: [], 5: [e(2.2)], 6: [], 7: [e(2.6)], 8: [e(2.2), e(5.4, je={0: tuer(1.2, 3.5, 1.2, "Holzbraun")}), e(8.6)], 9: [], 10: []})
    h.dazu("steinfeld", 2, [(x - 0.42, x + 0.42, 1.2, 8.3) for x in (0.42, 2.92, 5.26, 7.58, 9.92, 12.42)], P, 0.1)
    h.dazu("steinfeld", 2, [(x - 0.62, x + 0.62, 4.75, 5.6) for x in X], G, 0.04)
    h.dazu("steinfeld", 2, [(x - 0.42, x + 0.42, 4.9, 5.45) for x in X], S, 0.07)
    walmdach(h, 2, 0.0, 13.4, 0.0, 11.5, 8.55, 14.6, 0.5, D, P)
    h.dazu("dachplatten", [[raum(h, 2, *w) for w in ((12.6, 5.7, 8.55), (15.6, 5.7, 8.55), (15.6, 11.9, 8.55), (12.6, 11.9, 8.55))][:4]], D, P)
    h.dazu("dachplatten", [[raum(h, 2, *w) for w in ((15.6, 5.7, 8.6), (15.6, 11.9, 8.6), (11.0, 11.9, 11.2), (11.0, 5.7, 11.2))], [raum(h, 2, *w) for w in ((-0.4, 13.4, 8.55), (4.0, 13.4, 8.55), (4.3, 10.0, 10.5), (0.6, 10.0, 10.5))]], D, P)
    h.dazu("zwerchhaus", 2, 4.7, 8.2, 9.6, 11.0, [(5.35 + 1.1 * i, 0.95, 9.75, 10.8) for i in range(3)], "walm", 0.5, 3.0, t=1.0, stoff=D, stein=W, rahmen=W, dach=D, ueber=0.25)
    h.dazu("kamin", raum(h, 2, 7.4, 4.6, 0)[:2], 12.4, 15.6, stoff=D, f=2)
    return dict(dach=D, giebelstoff=P, ohnedach=(0,), ohnegiebel=(0,), saum=False, kranz=dict(stein=P, vor_=0.35), tuer=[(8, 5.4, 0.0)])


@V.haus("Scaria10", "Eood", "416_5654")
def sc10(h):
    """Scariastraße 10, rosa Villa des frühen Historismus mit offener zweigeschossiger Holzveranda und Laubsägegiebel. Foto Scariastraße 10 08-2012.jpg von Nordosten. ANNAHME: Rück- und Seitenfronten"""
    P, S, D, HO, W = "Putz#b9766a", "Stein#cbc2ae", "Schiefer#6a7068", "Glatt#4b2f2f", "Fensterweiss"
    A = stil(P, [(1.1, 0.75, 1.95), (4.4, 0.75, 1.95)], sockel=1.0, stein=S, rahmen=W, b=1.0, sockelstoff=S)
    h.traufen({(0, 7): 7.6})
    h.rundum(A, {0: "weg", 7: "weg", 6: "weg", 5: [e(1.75)], 1: [e(1.5)], 2: [e(2.4), e(5.4), e(8.4)], 4: [e(2.4), e(5.4), e(8.4)], 3: [e(2.4), e(5.4, je={0: tuer(1.1, 3.3, 1.2, "Holzbraun")}), e(8.4)]})
    F = paar(h, 7, 0.0, 4.41, 1.42)
    h.front(*F, {**A, "oben": 7.6, "achsen": [e(0.95), e(3.45, je={1: tuer(4.4, 7.1, 1.0, W)})]})
    for y in (1.15, 4.45):
        h.dazu("laube", F, -0.05, 4.46, y, 1.5, 3.1, 3, "docken", HO, None, kragen=False, unterbau=S if y < 2 else None, bhoch=0.95)
    h.dazu("steinfeld", punkte(h, 7, (-0.05, -0.08), (4.46, -0.08)), [(0.0, 4.5, 4.2, 4.5), (0.0, 4.5, 7.45, 7.7), (0.0, 4.5, 3.85, 3.95), (0.0, 4.5, 7.1, 7.2)], HO, 0.05)
    R_ = punkte(h, 7, (-0.1, 5.5), (-0.1, -0.15), (4.5, -0.15), (4.5, 5.5))
    h.dazu("sattel", R_, 7.7, 9.2, 0.75, 0.55, D, HO)
    G = (R_[1], R_[2])
    h.dazu("giebelwand", G, [(0.0, 0.0), (2.3, 1.42), (4.6, 0.0)], HO, (), y=7.7, stein=HO, kante=0.0)
    h.dazu("ortgang", G, [(-0.75, 7.2), (2.3, 9.2), (5.35, 7.2)], 0.55, 0.0, holz=HO, stoff=D, sprengwerk=True)
    for x in (1.0, 3.9):
        h.dazu("kamin", raum(h, 7, x, 5.8, 0)[:2], 8.4, 11.0, f=7)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein="Putz#d8d2c2", vor_=0.5), kranz_ohne=(6, 7, 0), saum=False, tuer=[(3, 5.4, 0.0)])


@V.haus("Scaria11", "JDgm", "416_5654")
def sc11(h):
    """Scariastraße 11, kleine Klinkervilla der Neurenaissance mit Turm, Steinerker, Säulenvorhalle und spitz behelmten Gauben. Foto Scariastraße 11 09-2012.jpg von Westen, Dachform nach Foto und Luftbild. ANNAHME: Nord- und Ostseite"""
    K, S, D, W = "Klinker#a4452c", "Stein#b1a37f", "Dach#ad5836", "Glatt#6e2a20"
    A = stil(K, [(1.1, 0.8, 1.9), (4.9, 0.8, 1.9)], sockel=0.9, stein=S, rahmen=W, b=0.95, sockelstoff=S)
    B = nur(A, 1)
    q = lambda *w: punkte(h, 10, *w)                                                                # noqa: E731
    z = lambda *w: raum(h, 10, *w, 0)                                                               # noqa: E731
    h.traufen({10: 6.2, (5, 9): 6.2, (11, 13): 9.3, (14, 15): 7.4, (0, 4): 7.4, 16: 6.6})
    h.rundum(A, {**{k: "weg" for k in (4, 5, 6, 7, 8, 9, 10, 11, 12, 13)}, 0: [e(1.7, je={1: AUS})], 1: [e(2.0)], 2: [], 3: [], 14: [], 15: [e(2.4), e(5.6), e(8.8), e(12.4, je={1: AUS})], 16: [e(2.3, je={0: tuer(1.2, 3.4, 1.1, W), 1: AUS})]})
    h.front(*h.f(10), {**B, "oben": 6.2, "achsen": [e(3.4)]})
    N = q((0.0, 7.0), (0.0, 0.0))
    h.front(*N, {**B, "oben": 6.2, "achsen": [e(4.3, je={0: tuer(1.2, 3.9, 1.6, W)}), e(1.4)]})
    h.dazu("giebelwand", N, [(0.0, 0.0), (3.5, 4.75), (7.0, 0.0)], K, [(3.9, 1.0, 0.3, 2.5)], y=6.2, stein=S, rahmen=W, kante=0.12, abdeckung=S)
    h.dazu("sattel", q((0.2, 0.0), (6.5, 0.0), (6.5, 7.0), (0.2, 7.0)), 6.2, 10.8, 0.35, 0.0, D, S)
    h.dazu("arkade", N, 3.0, 5.6, 1.1, 5.2, 1.2, 1, False, S, S, None, "gitter", S)
    h.dazu("eckquader", (10, 12), S)
    h.dazu("steinfeld", 10, [(0.0, 5.66, 5.75, 6.15)], S, 0.1)
    # Turm mit Steinerker
    T = q((5.68, 4.5), (5.68, -1.15), (11.2, -1.25), (11.2, 4.5))
    h.front(T[0], T[1], {**A, "oben": 9.3, "achsen": []})
    h.front(T[1], T[2], {**A, "oben": 9.3, "achsen": [e(4.0, je={1: AUS})]})
    h.front(T[2], T[3], {**A, "oben": 9.3, "achsen": [e(2.6)]})
    h.dazu("eckkasten", T[3], T[0], 6.5, 9.3, K, [], W)
    h.dazu("steinfeld", (T[1], T[2]), [(0.0, 5.52, 8.7, 9.25)], S, 0.1)
    h.dazu("steinfeld", (T[0], T[1]), [(0.0, 5.65, 8.7, 9.25)], S, 0.1)
    h.dazu("stumpf", T, 9.3, 13.4, 2.1, D, "Blech", 0.4, unter=S)
    h.dazu("holzerker", (T[1], T[2]), 2.6, 5.4, 4.6, 8.7, 0.95, 2, S, 1, 1.2, 0.8, W, 0.3, S)
    h.dazu("steinfeld", (T[1], T[2]), [(2.8, 3.1, 4.0, 4.6), (4.9, 5.2, 4.0, 4.6)], S, 0.6)
    h.dazu("zwerchhaus", (T[1], T[2]), 3.2, 4.8, 9.2, 10.6, [(4.0, 0.7, 9.5, 10.4)], "dreieck", 0.6, 2.6, t=-0.3, stoff=S, stein=S, rahmen=W, dach=D, ueber=0.15)
    h.dazu("turm", z(3.4, 0.55)[:2], 0.6, 8.0, seiten=8, nach=231, y0=6.4, reihen=[(6.8, 1.0, 0.55)], wo=(231,), stoff="Schiefer#6b645c", stein=S, rahmen=W, helmstoff=D, helm=[(1.35, 0.0), (0.9, 0.7), (0.05, 3.0)], spitze=0.5, sockel=False)
    # Nordteil
    h.front(*q((0.3, 7.2), (0.0, 7.0)), {**B, "oben": 6.2, "achsen": []})
    h.front(h.f(4)[0], h.f(4)[1], {**B, "oben": 7.4, "achsen": [e(2.0)]})
    walmdach(h, 10, 0.4, 13.0, 3.0, 11.3, 7.3, 11.2, 0.35, D, S)
    walmdach(h, 10, 8.0, 13.05, 0.4, 8.0, 7.3, 9.6, 0.35, D, S)
    walmdach(h, 10, 8.4, 13.0, 9.0, 14.7, 6.9, 9.6, 0.35, D, S)
    h.dazu("turm", z(1.5, 8.7)[:2], 1.15, 7.6, seiten=8, nach=0, reihen=[(4.9, 1.6, 0.6)], wo=(0, 315), stoff=K, stein=S, rahmen=W, helmstoff=D, helm=[(1.25, 0.0), (0.85, 0.6), (0.05, 2.3)], spitze=0.6)
    h.dazu("kamin", z(5.0, 5.0)[:2], 9.0, 13.2, f=10, b=1.1)
    return dict(dach=D, giebelstoff=K, ohnedach=(0,), ohnegiebel=(0,), saum=False, kranz=False, tuer=[(N, 4.3, -1.3)])


@V.haus("Scaria17", "J1eS", "416_5654")
def sc17(h):
    """Scariastraße 17, lindgrüne Villa mit gekuppelten Fenstern in Steinrahmungen. Foto Scariastraße 17 09-2012.jpg von Südwesten. ANNAHME: linker Teil (hinter der Zypresse), Seiten und Rückfront"""
    P, S, D, W = "Putz#bec389", "Stein#cfc8b2", "Schiefer#565c62", "Fensterweiss"
    A = stil(P, [(1.4, 0.7, 2.1), (5.1, 0.7, 2.0)], sockel=1.2, stein=S, rahmen=W, b=1.0, sockelstoff=S)
    h.rundum(A, {9: [e(2.15, b=1.5), e(4.0, b=1.5)], 7: [e(2.2)], 8: [], 10: [e(2.4), e(6.2)], 11: [], 12: [e(1.8), e(4.4)], 13: [e(1.8, je={0: tuer(1.3, 3.6, 1.2, "Holzbraun")}), e(4.4)], 0: [], 1: [e(2.0)], 2: [], 3: [], 4: [e(2.0)], 5: [], 6: [e(2.6)]})
    for u, o in ((1.95, 4.6), (5.6, 8.25)):
        h.dazu("steinfeld", 9, [(1.0, 5.15, u - 0.22, u), (1.05, 5.1, o - 0.3, o), (0.95, 5.2, o, o + 0.16)] + [(x, x + 0.3, u, o - 0.3) for x in (1.08, 2.93, 4.78)], S, 0.13)
    h.dazu("kamin", h.bei(9, 1.6, 4.0), 9.4, 11.4, stoff=D, f=9)
    return dict(dach=D, giebelstoff=D, kranz=dict(stein=S, vor_=0.5), tuer=[(13, 1.8, 0.0)])


@V.haus("Berggarten25", "GGqy", "416_5654")
def be25(h):
    """Berggartenstraße 25, helles Eckmietshaus mit gequadertem Bogengeschoss, viergeschossiger Ecke und Mansarde. Foto Berggartenstraße 25 09-2012.jpg von Westen. ANNAHME: Mansarde und oberstes Eckgeschoss im Einzelnen (hinter Laub), Hofseiten"""
    P, S, D, W = "Putz#d8d4c6", "Stein#ccc4ad", "Schiefer#5a5f66", "Fensterweiss"
    A = stil(P, [(0.9, 0.7, 1.95, dict(form="rund")), (4.7, 0.75, 1.9), (8.2, 0.75, 1.75)], sockel=0.7, stein=S, rahmen=W, b=1.0, sockelstoff=S, baender=[(4.25, 0.22, 0.1), (7.9, 0.12, 0.05)])
    B = {**A, "reihen": A["reihen"] + [dict(y=11.3, stoff=P, br=0.7, fh=1.5)]}
    ge, dr = {1: dict(dach="gerade")}, {1: dict(dach="dreieck")}
    h.traufen({(0, 6): 11.2})
    h.rundum(A, {1: "weg", 0: "weg", 2: "weg", 3: [e(2.4), e(5.4), e(8.4)], 4: [], 5: [e(1.8, je={0: tuer(0.9, 3.2, 1.2, "Holzbraun")}), e(4.4)], 6: [e(2.4), e(6.0), e(9.6)]})
    L = h.lang(0)
    h.front(h.bei(0, 0.0), h.bei(0, L - 3.9), {**A, "oben": 11.2, "achsen": [e(x, je=ge) for x in (1.5, 3.4)] + [e(5.3, je={1: dict(dach="rund")})] + [e(x, je=ge) for x in (7.2, 9.1)]})
    h.front(h.bei(2, 3.9), h.f(2)[1], {**A, "oben": 11.2, "achsen": [e(x, je=ge) for x in (1.3, 3.5, 5.7)]})
    E_ = [h.bei(0, L - 3.9), h.bei(0, L - 3.9, -0.15), raum(h, 1, 0.0, -0.17, 0)[:2], raum(h, 1, 3.56, -0.17, 0)[:2], h.bei(2, 3.9, -0.15), h.bei(2, 3.9)]
    for i, ax in ((0, []), (1, [e(2.0, je=dr)]), (2, [e(1.78, b=1.3, je={1: dict(art="tuer", ab=4.75, bis=7.3, b=1.2, tuer=W, tuerglas=True, dach="dreieck")})]), (3, [e(2.0, je=dr)]), (4, [])):
        h.front(E_[i], E_[i + 1], {**B, "oben": 14.3, "achsen": ax})
    h.dazu("platte", (E_[2], E_[3]), 1.78, 2.3, 4.7, "gitter", 0.95, S)
    for y in (1.6, 2.4, 3.2):
        h.dazu("steinfeld", (E_[2], E_[3]), [(0.0, 1.0, y, y + 0.05), (2.56, 3.56, y, y + 0.05)], S, 0.03, fern=False)
    R_ = [h.f(0)[0], h.bei(0, L - 3.9), h.bei(0, L - 3.9, 3.0), h.bei(2, 3.9, 3.0), h.bei(2, 3.9), h.f(3)[0], h.f(3)[1], h.f(5)[0], h.f(6)[0]]
    h.dazu("mansarde", R_ + [R_[0]], 11.25, 14.2, 0.4, D)
    for f, xs in ((0, (2.4, 5.3, 8.2)), (2, (5.4, 8.6)), (6, (3.0, 6.0, 9.0)), (3, (3.0, 7.0))):
        for x in xs:
            h.dazu("zwerchhaus", f, x - 0.65, x + 0.65, 11.6, 13.4, [(x, 0.85, 11.85, 13.2)], "dreieck", 0.5, 1.4, t=-0.45, stoff=D, stein=S, rahmen=W, dach=D, ueber=0.12)
    h.dazu("stumpf", E_[1:5] + [raum(h, 1, 3.0, 5.0, 0)[:2], raum(h, 1, 0.5, 5.0, 0)[:2]], 14.3, 15.9, 1.2, D, "Blech", 0.45, unter=S)
    h.dazu("kamin", raum(h, 0, 5.0, 6.0, 0)[:2], 15.2, 17.4, f=0)
    return dict(dach=D, giebelstoff=D, saum=False, kranz=dict(stein=S, vor_=0.4), kranz_ohne=(1,), tuer=[(5, 1.8, 0.0)])


@V.haus("Altenberger3", "FFy5", "416_5654")
def alt3(h):
    """Altenberger Straße 3, Jugendstilhaus mit geschweiftem Giebel und drei Balkonen übereinander. Foto Altenberger Straße 3.JPG von Westen. ANNAHME: Seiten- und Hoffronten"""
    P, S, D, W = "Putz#d5c79b", "Stein#cfc6aa", "Dach#96493a", "Fensterweiss"
    A = stil(P, [(1.4, 0.8, 1.9), (5.1, 0.8, 1.9), (8.7, 0.8, 1.9)], sockel=1.3, stein=S, rahmen=W, b=1.05, sockelstoff="Putz#a9a594")
    h.traufen({(0, 13): 12.0, (14, 16): 13.6, 17: 12.0})
    h.rundum(A, {5: "weg", 6: [], 7: [e(1.5), e(3.8)], 4: [e(2.5)], 3: [], 2: [e(1.5), e(3.4)], 1: [], 0: [e(2.4)], 8: [e(2.2)], 9: [], 10: [e(1.5), e(3.4)], 11: [], 12: [e(2.4)], 13: [], 14: [], 15: [e(1.5), e(4.0)], 16: [], 17: [e(1.7, je={0: tuer(0.3, 2.6, 1.1, "Holzbraun")})]})
    x = h.lang(5) / 2
    h.front(*h.f(5), {**A, "oben": 12.6, "achsen": [e(x + 0.2, je={0: tuer(1.45, 4.1, 2.0, W), 1: tuer(5.15, 7.8, 2.0, W), 2: tuer(8.75, 11.4, 2.0, W)})]})
    h.dazu("giebelwand", 5, schweif(x, [(x, 0.0), (x * 0.93, 0.75, 0.06), (x * 0.6, 1.4, -0.14), (x * 0.42, 1.95, 0.05), (0.0, 2.55, 0.12)]), P, (), y=12.55, stein=S, rahmen=W, abdeckung=S)
    h.dazu("ovalfenster", 5, x + 0.1, 13.5, 0.3, S, W, 0.14)
    h.dazu("steinfeld", 5, [(x - 0.95, x + 1.35, 11.55, 11.75)], S, 0.1)
    h.dazu("platte", 5, x + 0.2, 3.1, 1.4, "mauer", 0.7, S)
    h.dazu("platte", 5, x + 0.2, 3.1, 5.1, "gitter", 0.95, S)
    h.dazu("platte", 5, x + 0.2, 2.6, 8.7, "gitter", 0.8, S)
    h.dazu("sattel", punkte(h, 5, (0.3, 6.0), (0.3, 0.2), (2 * x - 0.3, 0.2), (2 * x - 0.3, 6.0)), 12.6, 14.4, 0.0, 0.0, D, S)
    for a, c in (((0.0, 4.0), (0.0, 0.0)), ((2 * x, 0.0), (2 * x, 4.0))):
        h.dazu("eckkasten", *punkte(h, 5, a, c), 11.9, 12.6, P, [], W)
    h.dazu("kamin", raum(h, 5, 2 * x - 1.0, 5.0, 0)[:2], 13.8, 16.2, f=5)
    return dict(dach=D, giebelstoff=D, kranz=dict(stein=S, vor_=0.35), kranz_ohne=(5,), tuer=[(17, 1.7, 0.0)])


@V.haus("Altenberger5", "GzIg", "416_5654")
def alt5(h):
    """Altenberger Straße 5, Mietvilla mit Seitenrisalit, darauf Mansardhaube mit Giebelgaube. Foto Altenberger Straße 5.JPG von Westen. ANNAHME: Seiten- und Hoffronten"""
    P, S, D, W = "Putz#c6b592", "Stein#d0c4a4", "Schiefer#5a5048", "Fensterweiss"
    A = stil(P, [(1.4, 0.85, 1.85), (5.0, 0.85, 1.8)], sockel=1.3, stein=S, rahmen=W, b=1.0, sockelstoff=S, baender=[(1.25, 0.14, 0.06), (4.6, 0.25, 0.1)])
    ge = {1: dict(dach="gerade")}
    h.traufen({(0, 17): 9.4})
    h.rundum(A, {5: [e(x, je=ge) for x in (1.6, 4.1, 6.6, 9.0)], 6: [], 7: [e(1.6, je={1: dict(art="tuer", ab=5.05, bis=7.9, b=1.05, tuer=W, tuerglas=True, dach="gerade")}), e(4.3, je={1: dict(art="tuer", ab=5.05, bis=7.9, b=1.05, tuer=W, tuerglas=True, dach="gerade")})], 4: [e(2.2)], 3: [], 2: [e(2.0), e(4.7)], 1: [], 0: [e(1.4)],
                 8: [e(2.5)], 9: [], 10: [e(2.0), e(4.9)], 11: [], 12: [e(1.4)], 13: [e(2.5)], 14: [], 15: [e(2.0, je={0: tuer(1.2, 3.6, 1.2, "Holzbraun")})], 16: [], 17: [e(2.6)]})
    h.dazu("eckquader", (5, 7), S)
    h.dazu("platte", 7, 2.95, 4.4, 4.95, "gitter", 0.9, S)
    h.dazu("steinfeld", 7, [(0.0, 5.88, 8.75, 8.95)] + [(0.2 + 0.72 * i, 0.45 + 0.72 * i, 8.95, 9.35) for i in range(8)], S, 0.12)
    h.dazu("kellerfenster", 5, (1.6, 4.1, 6.6, 9.0), 0.45, S)
    R_ = feld(h, 7, 0.0, 5.88, 0.0, 5.0)
    h.dazu("stumpf", R_, 9.5, 11.2, 0.65, D, D, 0.45, unter=S)
    h.dazu("stumpf", ringe(R_, 0.65), 11.2, 12.9, 0.45, D, "Blech", 0.0, True, unter=D)
    h.dazu("zwerchhaus", 7, 1.55, 4.35, 9.6, 11.9, [(2.4, 0.85, 9.95, 11.6), (3.5, 0.85, 9.95, 11.6)], "dreieck", 0.75, 2.2, t=0.1, stoff=S, stein=S, rahmen=W, dach=D, ueber=0.2)
    h.dazu("kamin", raum(h, 5, 6.0, 6.0, 0)[:2], 11.2, 13.2, f=5)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.45), tuer=[(15, 2.0, 0.0)])


@V.haus("Altenberger9", "DG5h", "416_5654")
def alt9(h):
    """Altenberger Straße 9, gelbe Reformvilla mit rotem Walmdach, Bogenloggia mit Terrasse und grünen Läden. Foto Altenberger Straße 9.JPG von Westen. ANNAHME: Erdgeschoss rechts (hinter Büschen), Seiten und Rückfront"""
    P, S, D, W, G = "Putz#d6b66e", "Stein#ddd5bf", "Dach#b34f35", "Glatt#3a5243", "Glatt#2c5a42"
    A = stil(P, [(1.7, 0.8, 1.9), (5.5, 0.9, 1.9)], sockel=1.5, stein=S, rahmen=W, b=1.1, sockelstoff=S)
    h.traufen({(0, 13): 9.0})
    h.rundum(A, {4: "weg", 5: "weg", 6: "weg", 7: "weg", 8: [e(2.5)], 9: [], 10: [e(1.4), e(3.4)], 11: [], 12: [e(2.6)], 13: [e(1.9), e(4.8, je={0: tuer(1.7, 4.0, 1.2, "Holzbraun")}), e(7.6)], 0: [e(2.7)], 1: [], 2: [e(1.8)], 3: []})
    q = lambda *w: punkte(h, 7, *w)                                                                 # noqa: E731
    h.front(*q((-4.75, 6.5), (-4.65, 0.0)), {**A, "oben": 9.0, "achsen": [e(2.0), e(4.6, je={0: AUS})]})
    F = q((-4.65, 0.0), (4.97, 0.0))
    h.front(*F, {**A, "oben": 9.0, "achsen": [e(1.3, je={0: AUS}), e(3.4, je={0: AUS}), e(5.9), e(8.2)]})
    h.dazu("klappladen", F, [(x, 1.1, 6.4, 8.3) for x in (5.9, 8.2)], G)
    B = q((-4.65, 0.0), (-4.65, -1.88), (0.05, -1.88), (0.05, 0.0))
    N = nur(A, 1, oben=5.2)
    h.front(B[1], B[2], {**N, "achsen": [loch(2.35, 2.7, 1.75, 4.6, "korb")]})
    h.front(B[0], B[1], {**N, "achsen": [loch(0.94, 1.1, 1.75, 4.4, "rund")]})
    h.front(B[2], B[3], {**N, "achsen": [loch(0.94, 1.1, 1.75, 4.4, "rund")]})
    h.dazu("loggia", (B[1], B[2]), 0.05, 4.65, 1.7, 4.95, 1.55, [(1.5, 1.2, 0.02, 2.3, "gerade")], P, (True, True))
    h.dazu("bruestung", B, 5.35, "mauer", P, 0.85)
    h.dazu("dachflaeche", B, 5.35, "Sockelstein")
    h.dazu("steinfeld", (B[1], B[2]), [(-0.05, 4.75, 5.05, 5.35), (-0.05, 4.75, 6.12, 6.24)], S, 0.14)
    h.dazu("steinfeld", (B[2], B[3]), [(0.0, 1.88, 5.05, 5.35)], S, 0.14)
    walmdach(h, 7, -4.75, 5.0, 0.0, 15.4, 9.0, 13.9, 0.6, D, S)
    h.dazu("zwerchhaus", F, 3.4, 6.3, 9.3, 11.1, [(4.0 + 0.85 * i, 0.72, 9.55, 10.85) for i in range(3)], "pult", 0.15, 3.0, t=0.5, stoff=D, stein=W, rahmen=W, dach="Blech", ueber=0.15)
    h.dazu("kamin", raum(h, 7, 0.1, 5.4, 0)[:2], 12.6, 15.0, f=7)
    vorbaudach(h, 1, 3, 9.0, D, S)
    vorbaudach(h, 9, 11, 9.0, D, S)
    return dict(dach=D, giebelstoff=P, ohnedach=(0,), ohnegiebel=(0,), saum=False, kranz=dict(stein=S, vor_=0.45), kranz_ohne=(4, 5, 6, 7), kranz_dazu=[(9.0, [h.f(4)[0]] + F)], tuer=[(13, 4.8, 0.0)])


@V.haus("Altenberger11", "DYGW", "416_5654")
def alt11(h):
    """Altenberger Straße 11, Jugendstileckhaus zur Polenzstraße mit drei geschweiften Giebeln, Kugelaufsätzen und bogenförmiger Eckattika. Foto Altenberger Straße 11.JPG von Westen. Der Kopf über dem Fallrohr ist als schlichte Konsole gebaut.
    ANNAHME: Nord- und Hofseite, Erdgeschoss links (hinter Büschen)"""
    P, S, D, W = "Putz#cdb98a", "Stein#dcd2b4", "Schiefer#494d54", "Fensterweiss"
    A = stil(P, [(1.0, 0.8, 1.95), (4.8, 0.85, 1.95)], sockel=0.8, stein=S, rahmen=W, b=1.05, sockelstoff="Stein#a89c80", baender=[(4.45, 0.2, 0.08)])
    B = {**A, "reihen": A["reihen"] + [dict(y=8.9, stoff=P, br=1.0, fh=1.3)]}
    h.traufen({(0, 12): 9.2})
    h.rundum(A, {1: "weg", 2: "weg", 3: "weg", 4: "weg", 5: "weg", 0: [e(2.2), e(5.6)], 6: [e(2.2), e(5.4), e(8.6), e(11.8)], 7: [], 8: [], 9: [e(0.78, b=0.7)], 10: [e(0.97, b=0.8)], 11: [], 12: [e(1.3, je={0: tuer(1.0, 3.2, 1.1, "Holzbraun")})]})
    def giebel(F, b, y, k=1.0, loecher=()):
        """Geschweifter Giebel mit Kugelaufsatz über der Wand F"""
        m = b / 2
        h.dazu("giebelwand", F, schweif(m, [(m, 0.0), (m * 0.96, 0.25), (m * 0.55, 1.0 * k, -0.18), (m * 0.5, 1.5 * k), (m * 0.42, 2.1 * k, 0.12), (0.0, 2.5 * k, 0.14)]), P, loecher, y=y - 0.03, stein=S, rahmen=W, abdeckung=S)
        h.dazu("vase", raum(h, F, m, 0.15, 0)[:2], y + 2.5 * k, 0.75, "Stein#6b6559")
        h.dazu("sattel", punkte(h, F, (0.3, 6.5), (0.3, 0.2), (b - 0.3, 0.2), (b - 0.3, 6.5)), y - 0.6, y + 1.3 * k, 0.0, 0.0, D, S)
    L = h.lang(1)
    h.front(h.bei(1, 0.0), h.bei(1, L - 4.1), {**A, "oben": 9.2, "achsen": [e(1.6), e(4.9), e(7.8), e(10.6)]})
    K1 = paar(h, 1, 3.2, 6.6, -0.12)
    h.front(*K1, {**B, "oben": 9.9, "achsen": [e(1.7, je={2: AUS})]})
    giebel(K1, 3.4, 9.9, 0.9, [(1.7, 0.85, 0.05, 1.35)])
    G1 = vorsprung(h, 1, L - 4.1, L, 0.5, {**B, "oben": 11.1})
    G2 = vorsprung(h, 5, 0.0, 4.4, 0.5, {**B, "oben": 11.1})
    h.front(*G1, {**B, "oben": 11.1, "achsen": [e(2.05)]})
    h.front(*G2, {**B, "oben": 11.1, "achsen": [e(2.2)]})
    giebel(G1, 4.1, 11.1)
    giebel(G2, 4.4, 11.1)
    E_ = (raum(h, 3, 0.0, -0.12, 0)[:2], raum(h, 3, h.lang(3), -0.12, 0)[:2])
    for F in ((G1[1], E_[0]), (E_[1], G2[0])):
        h.front(*F, {**B, "oben": 11.1, "achsen": []})
    b = math.dist(*E_)
    h.front(*E_, {**B, "oben": 11.1, "achsen": [e(b / 2, je={2: dict(b=1.2, fh=0.9)})]})
    h.dazu("giebelwand", E_, schweif(b / 2, [(b / 2, 0.0), (b * 0.3, 0.55, 0.1), (0.0, 0.75, 0.08)]), P, (), y=11.05, stein=S, rahmen=W, abdeckung=S)
    h.dazu("vase", E_[0], 11.1, 0.7, S)
    h.dazu("vase", E_[1], 11.1, 0.7, S)
    h.front(h.bei(5, 4.4), h.f(5)[1], {**A, "oben": 9.2, "achsen": [e(2.4)]})
    h.dazu("steinfeld", 5, [(4.15, 4.55, 3.2, 4.4)], S, 0.3)
    for i in range(7):
        h.dazu("steinfeld", 5, [(4.5, 6.2, 1.3 + 0.44 * i, 1.34 + 0.44 * i), (7.4, 8.5, 1.3 + 0.44 * i, 1.34 + 0.44 * i)], "Stein#a89c80", 0.02, fern=False)
    h.dazu("eckkasten", *punkte(h, 5, (4.4, 5.0), (4.4, -0.2)), 9.0, 9.1, P, [], W)
    h.dazu("kamin", raum(h, 5, 3.0, 8.0, 0)[:2], 11.4, 13.4, f=5)
    return dict(dach=D, giebelstoff=D, grate=False, kranz=dict(stein=S, vor_=0.4), kranz_umriss=True, kranz_ohne=(1, 2, 3, 4, 5), kranz_dazu=[(9.2, [h.bei(1, 0.0), h.bei(1, 3.2)]), (9.2, [h.bei(1, 6.6), h.bei(1, L - 4.1)]), (9.2, [h.bei(5, 4.4), h.f(5)[1]])], tuer=[(12, 1.3, 0.0)])


@V.haus("Altenberger25", "HYxm", "416_5654")
def alt25(h):
    """Altenberger Straße 25, Wohn- und Geschäftshaus im Jugendstil mit zwei runden Ecktürmen unter geschweiften Spitzhauben, Ladenfront, Steinbalkon und Holzloggien. Foto Altenberger Straße 25.JPG von Westen. Firmenschilder fehlen, an ihrer Stelle ein
    glattes Feld. ANNAHME: Front zur Traubestraße, Hofseiten"""
    P, S, D, W, HO = "Putz#ded8c9", "Stein#a48f64", "Dach#6b5650", "Holzbraun", "Glatt#5e3a2c"
    A = stil(P, [(0.9, 0.9, 2.0), (4.6, 0.85, 1.9), (8.1, 0.8, 1.8)], sockel=0.8, stein=S, rahmen=W, b=1.05, sockelstoff=S)
    pr = {i: dict(doppel=True) for i in range(3)}
    h.rundum(A, {3: "weg", 6: "weg", 5: [], 4: [e(3.0, je={0: tuer(0.95, 3.4, 1.3, W)}), d(5.6), d(8.3), e(11.6, je={1: tuer(4.6, 7.2, 1.2, W), 2: tuer(8.1, 10.6, 1.2, W)})],
                 2: [e(3.0), d(5.9), d(8.8), d(11.7), e(14.6)], 0: [e(2.4)], 1: [], 7: [e(2.4), e(5.2), e(8.0)], 8: [e(2.4), e(5.2)], 9: [], 10: [], 11: [], 12: [e(2.6, je={0: tuer(0.9, 3.1, 1.2, W)})], 13: [e(1.8)], 14: [], 15: [e(2.0)], 16: [], 17: [e(1.8)]})
    # Ladenfront zwischen den Türmen
    F = h.f(3)
    h.front(*F, {**A, "oben": 11.4, "achsen": [e(5.2, je={0: dict(b=5.6, fh=2.5, br=0.35, teilung="drei"), 1: AUS, 2: AUS})] + [e(5.2 + d_, je={0: AUS, 2: tuer(8.1, 10.7, 1.25, W)}) for d_ in (-1.95, 0.0, 1.95)]})
    h.dazu("steinfeld", 3, [(1.9, 8.5, 4.0, 4.65)], "Putz#e6e0cf", 0.12)
    h.dazu("steinfeld", 3, [(1.9, 8.5, 3.75, 3.95), (2.0, 2.35, 0.9, 3.75), (8.05, 8.4, 0.9, 3.75), (1.9, 8.5, 10.85, 11.3)], S, 0.14)
    h.dazu("giebelwand", 3, schweif(5.2, [(4.4, 0.0), (3.4, 0.55, -0.1), (2.9, 1.5, -0.1), (2.3, 1.9, 0.06), (0.0, 2.05)]), S, (), y=11.35, stein=S, rahmen=W, abdeckung=S)
    h.dazu("steinfeld", 3, [(3.1, 7.3, 11.7, 12.9)], P, 0.06)
    h.dazu("platte", 3, 5.2, 6.7, 8.0, "gitter", 1.1, S, fern=False)
    h.dazu("steinfeld", 3, [(x - 0.16, x + 0.16, 6.9, 7.8) for x in (2.2, 4.2, 6.2, 8.2)], S, 0.55, fern=False)
    h.dazu("sattel", punkte(h, 3, (2.6, 5.5), (2.6, 0.2), (7.8, 0.2), (7.8, 5.5)), 11.6, 13.1, 0.0, 0.0, D, S, fern=False)
    H_ = [(1.2, 0.0), (1.1, 0.25), (0.92, 0.7), (0.66, 1.25), (0.42, 1.9), (0.24, 2.6), (0.13, 3.3), (0.04, 4.0)]
    for x, wo in ((0.7, (323, 13, 278)), (9.75, (323, 275, 5))):
        h.dazu("turm", raum(h, 3, x, 0.65, 0)[:2], 1.45, 11.8, seiten=10, nach=323, y0=4.1, kragen=0.9, reihen=[(5.45, 1.9, 0.95), (8.9, 1.8, 0.95)], wo=wo, stoff=P, stein=S, rahmen=W, helmstoff="Schiefer#574a42", helm=H_, spitze=1.0, sockel=False, baender=((10.95, 0.35, 0.07),))
        h.dazu("steinfeld", 3, [(x - 0.75 if x < 5 else x - 0.35, x + 0.35 if x < 5 else 10.35, 0.8, 3.3)], S, 0.35)
    # Holzloggien und Endgiebel an der Altenberger Straße
    for y in (4.55, 8.05):
        h.dazu("laube", 4, 9.9, 13.4, y, 1.1, 3.2 if y < 5 else 3.0, 3, "brett", HO, None if y < 5 else ("pult", D, 0.4), kragen=y < 5, bhoch=0.95, fern=False)
    h.front(*h.f(6), {**A, "oben": 12.0, "achsen": [e(2.6, b=1.5, je={0: dict(b=1.7, fh=2.3)}), e(2.6, je={0: AUS, 1: AUS, 2: AUS})]})
    x = h.lang(6) / 2
    h.dazu("giebelwand", 6, schweif(x, [(x, 0.0), (x * 0.95, 0.5, 0.06), (x * 0.6, 1.25, 0.16), (0.0, 1.5, 0.08)]), S, (), y=11.95, stein=S, rahmen=W, abdeckung=S)
    h.dazu("steinfeld", 6, [(0.9, 2 * x - 0.9, 12.1, 12.9)], P, 0.06)
    h.dazu("kamin", raum(h, 4, 4.4, 5.0, 0)[:2], 13.6, 16.0, f=4, fern=False)
    h.dazu("kamin", raum(h, 4, 11.0, 4.0, 0)[:2], 13.4, 15.8, f=4, fern=False)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.4), kranz_ohne=(3, 6), tuer=[(4, 3.0, 0.0)])


@V.haus("Altenberger43", "Hxcm", "416_5654")
def alt43(h):
    """Altenberger Straße 43, ockergelbes Eckmietshaus mit abgeschrägter Ecke, zwei Balkonen und rotem Ziegeldach. Foto Altenberger Straße 43.JPG von Westen. Schilder und Markisen der Gaststätte fehlen. ANNAHME: Kipsdorfer Straße und Hofseiten"""
    P, S, D, W, L_ = "Putz#dba64f", "Stein#c0ab7e", "Dach#a94a31", "Holzbraun", "Putz#c5814c"
    A = stil(P, [(0.5, 0.9, 2.1, dict(form="rund")), (4.2, 0.8, 1.95), (8.1, 0.8, 1.9)], sockel=0.5, stein=S, rahmen=W, b=0.95, eg="Putz#b88a62", sockelstoff=S, baender=[(3.95, 0.2, 0.1), (12.0, 0.16, 0.06)])
    ge, dr = {1: dict(dach="gerade")}, {1: dict(dach="dreieck")}
    h.rundum(A, {5: [e(1.7, je={0: dict(art="tuer", ab=0.55, bis=3.6, b=1.5, form="rund", tuer=W), 1: tuer(4.25, 7.0, 1.4, W), 2: tuer(8.15, 10.8, 1.4, W)})], 6: [e(2.4, je=ge)], 7: [], 8: [e(1.7, je=ge), e(3.7, je=dr), e(6.0, je=dr), e(7.9, je=ge)], 9: [], 10: [e(2.4)], 4: [e(2.1, je=ge)], 3: [],
                 2: [e(1.4, je=dr), e(3.4, je=dr)], 1: [], 0: [e(2.4, je=ge)], 11: [e(2.0)], 12: [e(1.6), e(3.7, je={0: tuer(0.6, 2.8, 1.2, W)})], 13: [], 14: [e(2.1)], 15: [], 16: [e(2.1)]})
    for y in (4.15, 8.05):
        h.dazu("platte", 5, 1.7, 2.7, y, "gitter" if y > 5 else "mauer", 0.95, S)
    for f in (5, 6, 8, 4, 2):
        b = h.lang(f)
        h.dazu("steinfeld", f, [(0.0, 0.4, 4.2, 11.9), (b - 0.4, b, 4.2, 11.9)], L_, 0.06)
    R_ = [h.f(5)[0], h.f(5)[1]]
    h.dazu("steinfeld", 5, [(0.0, 3.4, 12.4, 13.1), (-0.05, 3.45, 13.0, 13.15)], P, 0.1)
    h.dazu("eckkasten", *R_, 12.4, 13.1, P, [], W)
    h.dazu("kamin", raum(h, 8, 3.0, 5.0, 0)[:2], 14.6, 16.6, stoff="Putz#b9b4a6", f=8)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.45), tuer=[(5, 1.7, 0.0)])


def giebeldach(h, f, kontur, y, t0, t1, stoff, unter="Fensterweiss"):
    """Dachflächen hinter einem Giebel über der Front f: je Strecke der Kontur (x, Höhe über y) eine Platte von t0 bis t1 in die Tiefe. Rückgabe: die Platten, für wand_bis_dach"""
    platten = [[raum(h, f, a[0], t0, y + a[1]), raum(h, f, b[0], t0, y + b[1]), raum(h, f, b[0], t1, y + b[1]), raum(h, f, a[0], t1, y + a[1])] for a, b in zip(kontur, kontur[1:])]
    h.dazu("dachplatten", platten, stoff, unter)
    return platten


@V.haus("Polenz8", "D2hX", "416_5654")
def pz8(h):
    """Polenzstraße 8, Reformvilla mit geschweiftem Mansardgiebel, Eckvorbau und zwei Holzbalkonen darüber. Foto Polenzstraße 8 08-2012.jpg von Nordosten. ANNAHME: Rück- und Seitenfronten"""
    P, S, D, HO, W = "Putz#c2a27e", "Stein#cfc6b2", "Dach#8b4839", "Glatt#46302b", "Fensterweiss"
    A = stil(P, [(1.7, 0.8, 2.1), (5.5, 0.8, 2.1)], sockel=1.5, stein=S, rahmen=W, b=1.15, sockelstoff=P)
    sg = {1: dict(form="segment")}
    h.traufen({(0, 21): 9.2})
    h.rundum(A, {21: "weg", 0: "weg", 20: [], 19: [e(1.8)], 18: [], 17: [], 16: [e(2.4), e(5.8)], 15: [], 14: [e(2.0, je={0: tuer(1.6, 3.9, 1.2, "Holzbraun")})], 13: [e(1.4)], 12: [], 11: [e(1.5)], 10: [], 9: [], 8: [], 7: [e(1.5)], 6: [], 5: [e(1.6)], 4: [e(2.0)], 3: [], 2: [e(1.4), e(3.8)], 1: []})
    G = punkte(h, 21, (0.0, 0.0), (6.6, 0.0))
    h.front(*G, {**A, "oben": 9.2, "achsen": [e(1.9, je=sg), e(4.6, je=sg)]})
    K = [(0.0, 0.0), (0.35, 1.3), (0.95, 3.5), (3.3, 6.1), (5.65, 3.5), (6.25, 1.3), (6.6, 0.0)]
    h.dazu("giebelwand", G, K, P, [(2.1, 1.0, 0.8, 2.6), (4.5, 1.0, 0.8, 2.6)], y=9.15, stein=S, rahmen=W, abdeckung="Putz#ddd8cc")
    h.dazu("ovalfenster", G, 3.3, 13.4, 0.42, "Putz#ddd8cc", W)
    giebeldach(h, 21, [(0.0, -0.1), (0.35, 1.2), (0.95, 3.4), (3.3, 5.9), (5.65, 3.4), (6.25, 1.2), (6.6, -0.1)], 9.15, 0.1, 7.0, D)
    # Vorbau an der Ecke, darüber zurückgesetzte Wand mit zwei Holzbalkonen
    B = nur(A, 1, oben=5.5)
    E_ = punkte(h, 21, (6.6, 0.0), (10.42, 0.0))
    h.front(*E_, {**B, "achsen": [e(1.95, b=2.4, form="segment", br=0.3, fh=2.7)]})
    h.front(h.bei(0, 0.0), h.bei(0, 1.65), {**B, "achsen": [e(0.85, b=0.75, form="rund", br=0.6, fh=2.3)]})
    h.front(h.bei(0, 1.65), h.f(0)[1], {**A, "oben": 9.2, "achsen": [e(1.6), e(4.6)]})
    F = punkte(h, 21, (6.6, 1.65), (10.42, 1.65))
    h.front(*F, {**A, "oben": 9.2, "achsen": [e(1.0, je={0: AUS}), e(2.7, je={0: AUS, 1: tuer(5.55, 8.1, 1.2, W)})]})
    h.dazu("eckkasten", *punkte(h, 21, (6.6, 0.0), (6.6, 1.65)), 5.4, 9.2, P, [], W)
    h.dazu("dachflaeche", punkte(h, 21, (6.6, 0.0), (10.42, 0.0), (10.42, 2.3), (6.6, 2.3)), 5.5, D)
    h.dazu("steinfeld", E_, [(-0.05, 3.9, 5.2, 5.5)], S, 0.14)
    h.dazu("laube", F, 0.05, 3.7, 5.6, 1.6, 3.5, 2, "brett", HO, None, kragen=False)
    h.dazu("laube", F, 0.05, 3.7, 9.15, 1.75, 1.1, 2, "docken", HO, None, kragen=False)
    h.dazu("zwerchhaus", F, 0.5, 3.4, 9.3, 11.6, [(1.3, 0.9, 9.4, 11.3), (2.5, 0.9, 9.9, 11.3)], "pult", 0.5, 3.0, t=0.3, stoff="Schiefer#6b6560", stein=W, rahmen=W, dach=D, ueber=0.2)
    h.dazu("zwerchhaus", 0, 4.4, 6.6, 9.4, 11.3, [(5.5, 1.3, 9.9, 11.1)], "walm", 0.7, 2.6, t=0.3, stoff=D, stein=W, rahmen=W, dach=D)
    h.dazu("kamin", raum(h, 21, 8.0, 5.0, 0)[:2], 12.5, 16.4, f=21)
    return dict(dach=D, giebelstoff=D, kranz=dict(stein="Putz#ddd8cc", vor_=0.45), kranz_umriss=True, kranz_ohne=(21,), tuer=[(14, 2.0, 0.0)])


@V.haus("Polenz9", "DTkp", "416_5654")
def pz9(h):
    """Polenzstraße 9, spätklassizistische Villa in graubraunem Kieselputz mit flachem Dreiecksgiebel über dem Mittelrisalit. Foto Polenzstraße 9 08-2012.jpg von Süden. Der Schriftzug im Fries fehlt. ANNAHME: Hofseiten"""
    P, S, D, W, F_ = "Putz#a49377", "Stein#cfc6a4", "Schiefer#59606a", "Fensterweiss", "Putz#d6c586"
    A = stil(P, [(1.3, 0.8, 2.1), (5.2, 0.8, 2.2)], sockel=1.1, stein=S, rahmen=W, b=1.0, sockelstoff="Stein#a89f8a", baender=[(4.8, 0.22, 0.07)])
    ge = {i: dict(dach="gerade") for i in (0, 1)}
    h.rundum(A, {4: [e(1.2), e(3.19, je={1: tuer(5.25, 8.2, 1.05, W)}), e(5.18)], 2: [e(2.0, je=ge)], 6: [e(2.2, je=ge)], 3: [], 5: [], 7: [e(2.2, je=ge), e(5.65, je=ge), e(9.0, je=ge)], 0: [e(2.2), e(5.6), e(9.2), e(12.6)], 1: [e(2.2), e(5.65, je={0: tuer(1.2, 3.6, 1.2, "Holzbraun")}), e(9.0)]})
    for f in range(8):
        h.dazu("steinfeld", f, [(0.0, h.lang(f), 8.5, 9.15)], F_, 0.05)
    h.dazu("giebelwand", 4, [(0.0, 0.0), (3.19, 1.4), (6.38, 0.0)], F_, (), y=9.5, stein="Putz#dedacb", rahmen=W, abdeckung="Putz#dedacb", kante=0.14)
    h.dazu("sattel", punkte(h, 4, (0.0, 6.0), (0.0, 0.0), (6.38, 0.0), (6.38, 6.0)), 9.5, 10.85, 0.3, 0.3, D, S)
    h.dazu("platte", 4, 3.19, 3.0, 5.1, "gitter", 1.1, S)
    for x, t in ((3.0, 6.5), (11.5, 5.0)):
        h.dazu("kamin", raum(h, 0, x, t, 0)[:2], 11.0, 13.0, stoff=D, f=0)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein="Putz#dedacb", vor_=0.6), kranz_umriss=True, tuer=[(1, 5.65, 0.0)])


@V.haus("Polenz17", "HhPY", "416_5654")
def pz17(h):
    """Polenzstraße 17, Einfamilienhaus von 1937 mit rundem Standerker und dunklem Walmdach. Foto Polenzstraße 17 Dresden 2022-03-10 2.jpg von Südwesten. ANNAHME: Seiten- und Gartenfronten"""
    P, S, D, W = "Putz#d3cebd", "Putz#c4beac", "Dach#575049", "Fensterweiss"
    A = stil(P, [(1.3, 0.9, 1.6), (4.95, 0.95, 1.4)], sockel=0.9, stein=S, rahmen=W, b=1.4, sockelstoff="Stein#8f897b")
    h.traufen({(0, 0): 4.5, 13: 4.5, (1, 7): 8.2, 12: 8.2, (8, 11): 5.0})
    h.rundum(A, {0: [], 13: [e(2.2, je={0: tuer(0.6, 2.8, 1.1, "Holzbraun"), 1: AUS})], 1: [e(4.4)], 2: [], 3: [], 4: [e(2.4, b=1.8)], 5: [], 6: [e(3.0)], 7: [e(2.0, b=1.9)], 12: [e(3.0), e(7.0), e(11.4)],
                 8: [e(0.74, b=0.7, br=0.5, fh=2.0, je={1: AUS})], 9: [e(0.83, b=1.0, br=0.5, fh=2.0, je={1: AUS})], 10: [e(0.83, b=1.0, br=0.5, fh=2.0, je={1: AUS})], 11: [e(0.9, b=0.9, br=0.5, fh=2.0, je={1: AUS})]})
    F = (h.f(7)[1], h.f(12)[0])
    h.front(*F, {**A, "oben": 8.2, "achsen": [e(2.5, je={0: AUS})]})
    zug = [h.f(k)[0] for k in range(8, 12)] + [h.f(11)[1]]
    h.dazu("dachflaeche", zug, 5.02, "Blech")
    h.dazu("gesims", 4.72, 0.3, 0.12, zug, P)
    h.dazu("zwerchhaus", (h.f(7)[0], h.f(12)[0]), 3.2, 6.2, 9.0, 10.3, [(3.85 + 0.85 * i, 0.7, 9.3, 10.1) for i in range(3)], "pult", 0.15, 2.6, t=1.4, stoff=D, stein=W, rahmen=W, dach="Blech", ueber=0.2)
    for x, t in ((2.5, 6.0), (4.6, 7.0)):
        h.dazu("stumpf", feld(h, 0, x, 9.4, -t, -1.5), 8.25, 9.7, 2.1, D, D, 0.6, False, P)
    return dict(dach=D, giebelstoff=P, ohnedach=(2, 3), ohnegiebel=(2, 3), kranz=dict(stein=P, vor_=0.6), kranz_umriss=True, kranz_ohne=(8, 9, 10, 11), kranz_dazu=[(8.2, [F[0], F[1]])], tuer=[(13, 2.2, 0.0)])


@V.haus("Polenz23", "G2PZ", "416_5654")
def pz23(h):
    """Polenzstraße 23, malerisches Mietshaus: Erdgeschoss in rotem Klinker, darüber heller Putz mit Fachwerkgiebeln, an der Ecke ein Erkerturm mit Schieferhaube, dazwischen Holzloggien. Foto Polenzstraße 23 08-2012.jpg von Südwesten.
    ANNAHME: Loggien (hinter Bäumen) im Einzelnen, Nord- und Hofseiten"""
    P, K, S, D, HO, W = "Putz#d8d1c6", "Klinker#a34434", "Stein#b9ab88", "Dach#a5503a", "Glatt#4c2b29", "Glatt#5b2f2c"
    A = stil(P, [(1.2, 0.8, 2.2), (5.0, 0.85, 2.1)], sockel=1.1, stein=S, rahmen=W, b=1.0, eg=K, sockelstoff=S, baender=[(4.75, 0.2, 0.07)])
    h.traufen({(0, 11): 10.4, (12, 15): 10.1, 16: 10.4, (17, 18): 9.8, 19: 10.4, (20, 21): 9.8})
    h.rundum(A, {7: [e(1.95)], 8: [], 10: [], 9: "weg", 11: [e(1.5)], 12: [e(3.8)], 13: [], 14: [e(x, b=0.75) for x in (2.2, 3.76, 5.3)], 15: [], 16: [e(2.2)], 17: [e(1.6), e(3.4)], 18: [], 19: [e(2.3)], 20: [], 21: [e(2.0), e(4.9)],
                 0: [e(1.5)], 1: [], 2: [e(1.5), e(3.6)], 3: [], 4: [e(2.4, je={0: tuer(1.1, 3.6, 1.3, W)})], 5: [], 6: [e(1.5), e(3.4)]})
    G = vorsprung(h, 9, 0.0, 6.7, 0.55, {**A, "oben": 10.6})
    h.front(*G, {**A, "oben": 10.6, "achsen": [e(1.3), e(3.4, je={0: AUS}), e(4.9, b=2.7, form="segment", br=0.4, fh=2.7, je={1: AUS})]})
    h.front(h.bei(9, 6.7), h.f(9)[1], {**A, "oben": 10.4, "achsen": [e(1.6, je={0: AUS, 1: tuer(5.05, 7.6, 1.2, W)})]})
    H_ = "Glatt#4c2b29"
    # Fachwerkgiebel zur Polenzstraße mit Holzerker
    k = schopfwalm(h, 9, 0.0, 6.7, -0.55, 7.0, 10.6, 15.6, 14.0, 0.5, 0.6, 1.4, D, HO)
    h.dazu("giebelwand", G, k, P, [(5.6, 0.7, 0.4, 1.5)], y=10.6, stein=HO, rahmen=W, kante=0.0)
    h.dazu("steinfeld", G, staender(0.9, 5.8, 5, 8.5, 12.0) + [(0.0, 6.7, 8.35, 8.55), (0.0, 6.7, 10.3, 10.5), (0.9, 5.8, 11.95, 12.12), (2.0, 4.7, 13.3, 13.45)] + staender(2.2, 4.5, 3, 12.0, 13.4), H_, 0.05, fern=False)
    h.dazu("holzerker", G, 1.9, 4.2, 9.2, 12.4, 0.75, 2, HO, 1, 1.0, 0.5, W, 0.14, "Schiefer#565c64")
    # Loggien
    h.dazu("laube", 9, 6.95, 9.75, 4.9, 1.0, 3.3, 2, "brett", HO, None, bhoch=1.0, fern=False)
    h.dazu("laube", 9, 6.95, 9.75, 8.3, 1.0, 2.6, 2, "brett", HO, ("pult", "Blech", 0.5), kragen=False, bhoch=1.0)
    # Eckturm
    o = raum(h, 11, h.lang(11) - 0.55, 0.55, 0)[:2]
    h.dazu("turm", o, 1.6, 15.4, seiten=8, nach=195, y0=5.3, kragen=1.5, reihen=[(6.0, 2.1, 1.0), (12.3, 1.8, 0.95)], wo=(195, 240, 150), stoff=P, stein=S, rahmen=W, helmstoff="Schiefer#59616a", helm=[(1.25, 0.0), (1.08, 0.3), (1.02, 0.9), (0.9, 1.7), (0.6, 2.2), (0.12, 2.45)], spitze=0.5, baender=((9.0, 0.22, 0.05), (11.5, 0.22, 0.05), (15.0, 0.25, 0.06)), sockel=False)
    # Giebel zur Gartenseite
    L = h.lang(14)
    k = schopfwalm(h, 14, 0.0, L, 0.0, 6.0, 10.3, 14.6, 13.2, 0.6, 0.8, 1.4, D, HO)
    h.dazu("giebelwand", 14, k, P, [(2.6, 0.8, 0.4, 1.9), (4.9, 0.8, 0.4, 1.9)], y=10.3, stein=S, rahmen=W, kante=0.0)
    h.dazu("steinfeld", 14, [(0.0, 0.5, 4.95, 10.2), (L - 0.5, L, 4.95, 10.2)], K, 0.05)
    h.dazu("kamin", raum(h, 9, 4.0, 9.0, 0)[:2], 15.0, 18.0, f=9)
    return dict(dach=D, giebelstoff=D, kranz=dict(stein=HO, vor_=0.5), kranz_umriss=True, kranz_ohne=(9, 14), kranz_dazu=[(10.4, [h.bei(9, 6.7), h.f(9)[1]])], teiltraufe={3: 9.8}, ohnegiebel=(3,), tuer=[(4, 2.4, 0.0)])


@V.haus("Polenz26", "BTgs", "416_5654")
def pz26(h):
    """Polenzstraße 26, Reformvilla mit hohem rotem Mansarddach, Bogenloggia und Balkon unter der weit vorgezogenen Traufe. Foto Polenzstraße 26 08-2012.jpg von Nordosten. ANNAHME: Seiten- und Gartenfronten, Dachaufbauten der Rückseite"""
    P, S, D, HO, W = "Putz#d6cac4", "Putz#c3b8b0", "Dach#8d4a3b", "Glatt#46302a", "Fensterweiss"
    A = stil(P, [(1.4, 0.8, 2.0), (5.0, 0.75, 2.0)], sockel=1.1, stein=S, rahmen=W, b=1.15, sockelstoff="Stein#9d9587")
    B = nur(A, 1, oben=5.1)
    h.traufen({(0, 13): 8.1})
    h.rundum(A, {0: "weg", 13: "weg", 1: [e(1.5), e(3.8)], 2: [], 3: [e(2.5, b=1.6)], 4: [], 5: [e(1.8), e(4.7)], 6: [e(2.0), e(5.6)], 7: [], 8: [e(1.4, je={0: tuer(1.2, 3.5, 1.2, "Holzbraun")})], 9: [e(2.2)], 10: [], 11: [e(2.0)], 12: []})
    q = lambda *w: punkte(h, 0, *w)                                                                 # noqa: E731
    x1 = 4.6
    h.front(*q((x1, 0.0), (10.77, 0.0)), {**A, "oben": 8.1, "achsen": [e(1.5), e(4.6)]})
    F = q((0.0, 0.0), (x1, 0.0))
    h.front(*F, {**B, "achsen": [loch(2.5, 2.9, 1.5, 4.1, "korb")]})
    h.dazu("loggia", F, 0.1, 4.5, 1.45, 4.8, 1.3, [(1.3, 1.1, 0.02, 2.2, "gerade"), (3.2, 1.1, 0.7, 2.2, "gerade")], P, (True, False))
    h.front(h.bei(13, 0.0), h.bei(13, 5.0), {**A, "oben": 8.1, "achsen": [e(2.4)]})
    h.front(h.bei(13, 5.0), h.f(13)[1], {**B, "achsen": [loch(0.76, 0.8, 1.5, 3.9, "rund")]})
    h.front(*q((0.0, 1.5), (x1, 1.5)), {**A, "oben": 8.1, "achsen": [e(1.3, je={0: AUS}), e(3.1, je={0: AUS, 1: tuer(5.15, 7.7, 1.2, W)})]})
    h.dazu("eckkasten", *q((x1, 1.5), (x1, 0.0)), 5.0, 8.1, P, [], W)
    h.dazu("dachflaeche", q((0.0, 0.0), (x1, 0.0), (x1, 1.5), (0.0, 1.5)), 5.12, "Sockelstein")
    h.dazu("bruestung", q((0.0, 1.5), (0.0, 0.0), (x1, 0.0)), 5.1, "mauer", P, 0.95)
    h.dazu("steinfeld", F, [(1.4, 4.3, 5.2, 6.12)], HO, 0.2)
    R_ = q((0.0, 0.0), (10.77, 0.0), (10.77, 16.9), (0.0, 16.9))
    h.dazu("stumpf", R_, 7.9, 11.6, 1.5, D, D, 0.9, unter=HO)
    h.dazu("stumpf", feld(h, 0, 8.0, 12.0, 5.4, 10.4), 7.9, 11.0, 1.1, D, D, 0.6, unter=HO)
    h.dazu("stumpf", feld(h, 0, -1.45, 3.0, 6.5, 10.65), 7.9, 11.0, 1.1, D, D, 0.6, unter=HO)
    walmdach(h, 0, 1.5, 9.27, 1.5, 15.4, 11.6, 15.4, 0.15, D, HO)
    G = q((x1, 0.0), (10.77, 0.0))
    K = [(0.0, 0.0), (0.9, 3.8), (5.27, 3.8), (6.17, 0.0)]
    h.dazu("giebelwand", G, K, P, [(1.85 + 1.25 * i, 0.8, 1.6, 3.2) for i in range(3)], y=8.0, stein=S, rahmen=W, kante=0.0)
    giebeldach(h, 0, [(x1 - 0.1, 0.0), (x1 + 0.8, 3.85), (x1 + 5.37, 3.85), (x1 + 6.27, 0.0)], 8.0, -0.12, 4.0, D, HO)
    walmdach(h, 0, x1 + 0.9, x1 + 5.27, 0.0, 7.0, 11.85, 13.6, 0.35, D, HO)
    h.dazu("zwerchhaus", 13, 1.2, 3.0, 8.8, 11.2, [(2.1, 1.1, 9.5, 10.9)], "walm", 0.7, 2.5, t=0.2, stoff=D, stein=W, rahmen=W, dach=D)
    h.dazu("kamin", raum(h, 0, 3.4, 4.2, 0)[:2], 12.5, 17.6, f=0)
    return dict(dach=D, giebelstoff=D, ohnedach=(0,), ohnegiebel=(0,), saum=False, kranz=False, tuer=[(8, 1.4, 0.0)])


@V.haus("Polenz27", "FaUG", "416_5654")
def pz27(h):
    """Polenzstraße 27, cremefarbene Mietvilla mit rotbrauner zweigeschossiger Holzveranda. Foto Polenzstraße 27 08-2012.jpg von Süden. ANNAHME: unteres Verandageschoss (hinter einem Busch), Nord- und Hofseite"""
    P, S, D, HO, W = "Putz#d9d09e", "Stein#c6bea6", "Schiefer#565c63", "Glatt#8a3528", "Glatt#74302a"
    A = stil(P, [(1.4, 0.8, 2.1), (5.2, 0.8, 2.1)], sockel=1.2, stein=S, rahmen=W, b=1.0, sockelstoff=S, baender=[(1.2, 0.14, 0.06)])
    ge = {1: dict(dach="gerade")}
    h.traufen({(0, 6): 9.2, (10, 15): 9.2, (7, 9): 8.1})
    h.rundum(A, {**{k: "weg" for k in (7, 8, 9)}, 6: [e(1.9, je=ge), e(5.2, je=ge)], 10: [], 11: [e(1.9), e(4.5)], 12: [], 13: [e(2.6)], 14: [], 15: [e(2.6)], 0: [e(x) for x in (1.8, 4.5, 7.2, 9.9)], 1: [e(2.0)], 2: [], 3: [e(1.8), e(4.1, je={0: tuer(1.3, 3.6, 1.2, W)}), e(6.4)], 4: [], 5: [e(2.2)]})
    F = paar(h, 8, 0.0, 4.57, 1.98)
    h.front(*F, {**A, "oben": 9.2, "achsen": [e(1.1), e(3.3, je={i: tuer(y, y + 2.7, 1.15, W) for i, y in ((0, 1.45), (1, 5.25))})]})
    h.dazu("laube", F, 0.0, 4.57, 1.4, 1.95, 3.5, 4, "brett", HO, None, kragen=False, unterbau=HO, bhoch=1.0)
    h.dazu("laube", F, 0.0, 4.57, 5.15, 1.95, 3.3, 4, "docken", HO, ("pult", D, 0.45), kragen=False, bhoch=0.95, ueber=0.6)
    h.dazu("steinfeld", punkte(h, 8, (0.0, 0.0), (4.57, 0.0)), [(-0.1, 4.67, 4.85, 5.2), (-0.1, 4.67, 7.75, 8.35)], HO, 0.08)
    h.dazu("kellerfenster", 6, (1.9, 5.2), 0.4, S)
    h.dazu("kamin", raum(h, 6, 3.0, 6.5, 0)[:2], 11.0, 13.2, stoff="Blech", f=6)
    return dict(dach=D, giebelstoff=D, ohnedach=(0,), ohnegiebel=(0,), kranz=dict(stein="Putz#d3d0c4", vor_=0.55), kranz_umriss=True, kranz_ohne=(7, 8, 9), kranz_dazu=[(9.2, [F[0], F[1]])], tuer=[(3, 4.1, 0.0)])


@V.haus("Polenz28", "JS3F", "416_5654")
def pz28(h):
    """Polenzstraße 28, Reformwohnhaus der zwanziger Jahre in ockerfarbenem Putz mit grünen Läden, langer Schleppgaube und Fledermausgauben im hohen Ziegeldach. Foto Polenzstraße 28 08-2012.jpg von Norden. ANNAHME: Garten- und Südostseite"""
    P, S, D, W, G = "Putz#b0813f", "Putz#c9a266", "Dach#8f4e3e", "Fensterweiss", "Glatt#234a3a"
    A = stil(P, [(0.7, 0.8, 1.4), (4.1, 0.8, 1.4)], sockel=0.5, stein=S, rahmen=W, b=1.05, sockelstoff="Stein#8b8272")
    X = (2.4, 5.4, 8.8)
    h.traufen({(0, 3): 7.5})
    h.rundum(A, {0: [e(x) for x in X], 1: [e(1.9, b=1.3, form="korb", br=0.6, fh=1.7), e(4.3, b=0.45, br=1.2, fh=0.8), e(6.6, b=0.9, je={0: tuer(0.4, 2.5, 1.1, "Holzbraun")})], 2: [e(x) for x in (2.2, 5.9, 9.6)], 3: [e(2.4), e(6.6)]})
    h.dazu("klappladen", 0, [(x, 1.05, y, y + 1.4) for x in X for y in (1.5, 4.9)], G)
    K = [(0.0, 0.0), (0.95, 2.7), (8.25, 2.7), (9.21, 0.0)]
    h.dazu("giebelwand", 1, K, P, [(2.2, 0.8, 0.5, 1.5), (4.3, 0.45, 0.6, 1.3), (6.6, 0.8, 0.5, 1.5)], y=7.45, stein="Putz#ddd8cc", rahmen=W, kante=0.16)
    h.dazu("giebelwand", 3, K, P, [(2.6, 0.8, 0.5, 1.5), (6.6, 0.8, 0.5, 1.5)], y=7.45, stein="Putz#ddd8cc", rahmen=W, kante=0.16)
    z = lambda x, t, y: raum(h, 0, x, t, y)                                                         # noqa: E731
    h.dazu("dachplatten", [[z(-0.12, a, y0), z(12.02, a, y0), z(12.02, b, y1), z(-0.12, b, y1)] for a, b, y0, y1 in ((-0.4, 0.95, 7.2, 10.2), (9.65, 8.25, 7.2, 10.2))], D, "Putz#ddd8cc")
    walmdach(h, 0, 0.0, 11.9, 0.95, 8.25, 10.25, 14.6, 0.2, D, D)
    h.dazu("zwerchhaus", 0, 1.3, 8.9, 7.9, 9.9, [(2.4, 1.05, 8.2, 9.6), (5.1, 1.05, 8.2, 9.6), (7.8, 1.05, 8.2, 9.6)], "pult", 0.3, 2.0, t=-0.2, stoff=P, stein=S, rahmen=W, dach=D, ueber=0.25)
    h.dazu("fledermaus", 0, 5.4, 2.2, 1.9, 11.35, 0.75, 1.19, D, W)
    h.dazu("kamin", raum(h, 0, 4.0, 4.4, 0)[:2], 13.4, 15.6, f=0)
    return dict(dach=D, giebelstoff=P, ohnedach=(0,), ohnegiebel=(0,), saum=False, kranz=False, tuer=[(1, 6.6, 0.0)])

@V.haus("Schubert26", "J1AQ", "414_5656")
def su26(h):
    """Schubertstraße 26, neugotisch gefärbtes Mietshaus mit Erkerturm, geschweiftem Giebel, Steinbalkon und grüner Holzgaube. Foto Schubertstraße 26 Dresden 2.JPG von Westen. ANNAHME: Seiten- und Hoffronten"""
    P, S, D, W, G_ = "Putz#bcc9c0", "Stein#b5a88e", "Schiefer#4b515b", "Glatt#2e5a4c", "Glatt#2f6a50"
    A = stil(P, [(1.3, 0.9, 2.1), (5.0, 0.9, 2.0)], sockel=1.1, stein=S, rahmen=W, b=1.1, sockelstoff=S)
    T = {**A, "reihen": A["reihen"] + [dict(y=8.4, stoff=P, br=0.75, fh=1.7)]}
    h.traufen({(0, 19): 8.7})
    h.rundum(A, {1: [e(1.55), e(3.55)], 2: [], 3: "weg", 4: [], 5: [e(1.6, b=1.0), e(3.7, b=1.0)], 0: [e(x) for x in (2.4, 6.0, 9.8, 13.6, 17.4)], 6: [e(2.2), e(5.4)], 7: [], 8: [e(2.4), e(5.3, je={0: tuer(1.2, 3.8, 1.3, W)}), e(8.2)], 9: [], 10: [], 11: [e(2.8)], 12: [], 13: [e(2.2)], 14: [], 15: [], 16: [], 17: [e(1.8)], 18: [], 19: []})
    F = punkte(h, 3, (0.0, 0.0), (5.9, 0.0))
    h.front(*F, {**T, "oben": 11.6, "achsen": [e(2.6, b=1.7, form="segment", br=0.7, je={1: AUS, 2: AUS}), e(4.75, je={0: dict(art="tuer", ab=1.0, bis=3.9, b=1.4, form="rund", tuer=W), 1: AUS, 2: AUS}), e(3.35, b=0.95, je={0: AUS}), e(4.75, b=0.95, je={0: AUS, 2: AUS}), e(4.35, b=0.95, je={0: AUS, 1: AUS})]})
    h.front(*punkte(h, 3, (5.9, 0.0), (9.75, 0.0)), {**A, "oben": 9.1, "achsen": [d(1.9)]})
    h.dazu("eckkasten", *punkte(h, 3, (5.9, 0.0), (5.9, 5.0)), 8.6, 11.6, P, [], W)
    h.dazu("eckkasten", *punkte(h, 3, (0.0, 5.0), (0.0, 0.0)), 8.6, 11.6, P, [], W)
    m = 2.95
    h.dazu("giebelwand", F, schweif(m, [(m, 0.0), (m * 0.98, 0.35), (1.55, 0.75, -0.15), (1.2, 1.7, -0.12), (0.75, 2.6, 0.1), (0.0, 3.1, 0.1)]), P, [(m, 0.7, 0.75, 1.35, "rund")], y=11.55, stein=S, rahmen=W, abdeckung=S)
    h.dazu("vase", raum(h, F, m, 0.15, 0)[:2], 14.65, 0.6, S, fern=False)
    h.dazu("sattel", punkte(h, 3, (0.2, 6.0), (0.2, 0.2), (5.7, 0.2), (5.7, 6.0)), 11.5, 13.4, 0.0, 0.0, D, S)
    h.dazu("turm", raum(h, 3, 1.1, 0.2, 0)[:2], 1.25, 11.5, seiten=8, nach=277, y0=4.9, kragen=1.6, reihen=[(5.9, 2.0, 0.85), (9.15, 1.7, 0.8)], wo=(277, 322, 232), stoff=P, stein=S, rahmen=W, helmstoff=D, helm=[(1.2, 0.0), (1.0, 0.3), (0.55, 0.9), (0.08, 1.4)], spitze=1.8, sockel=False)
    h.dazu("platte", F, 4.15, 3.6, 4.95, "steindocken", 1.1, S)
    h.dazu("steinfeld", 3, [(5.9, 9.75, 8.0, 8.35), (5.9, 9.75, 8.9, 9.1)], S, 0.12)
    h.dazu("bruestung", punkte(h, 3, (6.0, 0.05), (9.65, 0.05)), 9.1, "mauer", S, 0.5, fern=False)
    h.dazu("holzerker", punkte(h, 3, (0.0, 1.0), (9.75, 1.0)), 6.7, 8.9, 9.1, 11.4, 0.9, 3, G_, 1, 0.8, 0.35, G_, 0.12, D)
    h.dazu("sattel", punkte(h, 3, (6.5, 3.6), (6.5, 0.1), (9.1, 0.1), (9.1, 3.6)), 11.4, 12.3, 0.25, 0.3, D, G_)
    h.dazu("arkade", 5, 0.5, 5.0, 0.4, 4.7, 2.2, 2, False, S, S, None, None, "steindocken", S)
    h.dazu("stumpf", [raum(h, 0, *w, 0)[:2] for w in ((0.0, 0.0), (20.2, 0.0), (20.2, 19.0), (0.0, 19.0))], 8.7, 11.9, 1.6, D, "Blech", 0.5, unter=S)
    for f, x in ((1, 2.5), (5, 2.6), (0, 4.2), (0, 9.8), (0, 15.4), (8, 3.0), (8, 7.4)):
        h.dazu("zwerchhaus", f, x - 0.8, x + 0.8, 8.9, 11.0, [(x, 0.95, 9.3, 10.7)], "dreieck", 0.6, 2.2, t=-0.4, stoff=S, stein=S, rahmen=W, dach=D, ueber=0.15)
    for a in (12, 16):
        vorbaudach(h, a, a + 2, 8.7, D, S, hoch=1.6, einzug=0.8, ueber=0.5, fern=False)
    return dict(dach=D, giebelstoff=P, ohnedach=(0,), ohnegiebel=(0,), saum=False, kranz=dict(stein=S, vor_=0.5), kranz_umriss=True, kranz_ohne=(3,), tuer=[(3, 4.75, 0.0)])


@V.haus("Schubert28", "Evs7", "414_5656")
def su28(h):
    """Schubertstraße 28, cremefarbenes Mietshaus mit zwei Seitenrisaliten, Balkontür im Korbbogen und Schiefermansarde. Foto Schubertstraße 28 Dresden.JPG von Westen. ANNAHME: rechter Risalit (hinter Nadelbäumen) wie der linke, Seiten- und Hoffronten"""
    P, S, D, W = "Putz#d6cc9a", "Stein#c3b48c", "Schiefer#4a525f", "Glatt#33453f"
    A = stil(P, [(1.4, 0.8, 1.9, dict(form="segment")), (5.0, 0.9, 1.9)], sockel=1.2, stein=S, rahmen=W, b=1.0, sockelstoff=S, baender=[(4.55, 0.16, 0.06)])
    ge = {1: dict(dach="gerade")}
    h.traufen({(0, 7): 8.9, 11: 8.9, (13, 16): 8.9, (8, 10): 8.9, 12: 8.9})
    ri = lambda m: [e(m - 1.05, je={1: AUS}), e(m + 1.05, je={1: AUS}), e(m, je={0: AUS, 1: tuer(5.05, 8.0, 2.1, W, form="korb")})]                     # noqa: E731
    h.rundum(A, {1: ri(2.75), 5: ri(3.2), 3: [e(x, je=ge) for x in (0.95, 2.72, 4.49, 6.26)], 2: [], 4: [], 0: [e(x) for x in (2.2, 6.0, 10.0, 14.0)], 6: [e(x) for x in (2.2, 6.0, 10.0, 14.0)], 7: [], 8: [], 9: [e(1.8, je={0: tuer(1.3, 3.8, 1.3, W, form="segment")})], 10: [], 11: [e(1.9)], 12: [], 13: [], 14: [e(1.4)], 15: [], 16: [e(1.8), e(4.6)]})
    for f, m in ((1, 2.75), (5, 3.2)):
        h.dazu("platte", f, m, 4.4, 4.95, "gitter", 1.15, S)
        h.dazu("steinfeld", f, [(0.0, h.lang(f), 1.2, 1.9)], S, 0.05)
        h.dazu("zwerchhaus", f, m - 1.35, m + 1.35, 9.0, 10.7, [(m - 0.62, 0.95, 9.3, 10.5), (m + 0.62, 0.95, 9.3, 10.5)], "segment", 0.55, 2.0, t=-0.4, stoff=S, stein=S, rahmen=W, dach=D, ueber=0.15)
    for x in (0.95, 2.72, 4.49, 6.26):
        h.dazu("zwerchhaus", 3, x - 0.62, x + 0.62, 9.0, 10.7, [(x, 0.8, 9.35, 10.5)], "dreieck", 0.5, 2.0, t=-1.2, stoff=S, stein=S, rahmen=W, dach=D, ueber=0.12)
    for f, xs in ((0, (4.0, 8.0, 12.0)), (6, (4.0, 8.0, 12.0))):
        for x in xs:
            h.dazu("zwerchhaus", f, x - 0.62, x + 0.62, 9.0, 10.7, [(x, 0.8, 9.35, 10.5)], "dreieck", 0.5, 2.0, t=-0.4, stoff=S, stein=S, rahmen=W, dach=D, ueber=0.12)
    R_ = [raum(h, 0, *w, 0)[:2] for w in ((0.0, 0.0), (16.1, 0.0), (16.1, 19.1), (0.0, 19.1))]
    h.dazu("stumpf", R_, 8.9, 11.3, 1.1, D, D, 0.5, unter=S)
    h.dazu("stumpf", ringe(R_, 1.1), 11.3, 12.9, 6.0, D, D, 0.12, unter=D)
    h.dazu("kamin", raum(h, 0, 9.0, 7.0, 0)[:2], 12.0, 14.2, f=0)
    vorbaudach(h, 8, 10, 8.9, D, S, hoch=1.6, einzug=0.8, ueber=0.5)
    return dict(dach=D, giebelstoff=D, ohnedach=(0, 1, 2, 3), ohnegiebel=(0, 1, 2, 3), saum=False, teiltraufe={0: 8.9, 1: 8.9, 2: 8.9, 3: 8.9}, kranz=dict(stein=S, vor_=0.5), kranz_umriss=True, tuer=[(9, 1.8, 0.0)])


@V.haus("Schubert30", "B7Qu", "414_5656")
def su30(h):
    """Schubertstraße 30, Neurenaissancehaus mit Staffelgiebel, dunkler Holzveranda und zwei spitz behelmten Gauben. Foto Schubertstraße 30 Dresden 2.JPG von Westen. ANNAHME: Rückwand der Veranda (hinter einem Baum), Seiten- und Hoffronten"""
    P, S, D, HO, W = "Putz#c9ccc6", "Stein#ad9f86", "Schiefer#4a4f58", "Glatt#4a2c24", "Glatt#3b332e"
    A = stil(P, [(1.4, 0.9, 2.0), (4.9, 0.9, 2.0)], sockel=1.2, stein=S, rahmen=W, b=0.95, sockelstoff=S, baender=[(1.2, 0.14, 0.06), (4.55, 0.2, 0.08)])
    h.traufen({(0, 3): 8.6, (4, 6): 8.3, (7, 9): 8.6})
    h.rundum(A, {4: "weg", 5: "weg", 6: "weg", 1: [e(2.05, b=0.75, form="rund", je={1: AUS}), e(3.05, b=0.75, form="rund", je={1: AUS}), d(2.55, je={0: AUS, 1: dict(dach="gerade")})], 2: [], 3: [e(0.85, b=0.8)], 7: [e(1.6)], 0: [e(x) for x in (2.2, 6.0, 9.8, 13.6)], 8: [e(x) for x in (2.2, 5.8, 9.4, 13.0)], 9: [e(2.2), e(5.6), e(8.4, je={0: tuer(1.3, 3.8, 1.3, W)}), e(12.4)]})
    F = paar(h, 5, 0.0, 5.26, 1.83)
    h.front(*F, {**A, "oben": 8.6, "achsen": [e(1.4), e(3.9, je={i: tuer(y, y + 2.7, 1.1, W) for i, y in ((0, 1.45), (1, 4.95))})]})
    for y, dk in ((1.4, None), (4.95, ("pult", D, 0.4))):
        h.dazu("laube", F, 0.0, 5.26, y, 1.8, 3.3 if y < 2 else 3.0, 3, "kreuz" if y < 2 else "brett", HO, dk, kragen=False, unterbau=S if y < 2 else None, ueber=0.45)
    h.dazu("steinfeld", punkte(h, 5, (0.0, 0.0), (5.26, 0.0)), [(-0.1, 5.36, 4.65, 5.0), (-0.1, 5.36, 7.6, 8.05)], HO, 0.08)
    # Staffelgiebel
    m = 2.56
    st_ = [(2.56, 0.0), (2.56, 0.9), (2.05, 0.9), (2.05, 1.75), (1.55, 1.75), (1.55, 2.6), (1.1, 2.6), (1.1, 3.4), (0.7, 3.4), (0.7, 4.3)]
    K = [(m - a, y) for a, y in st_] + [(m, 5.0)] + [(m + a, y) for a, y in reversed(st_)]
    h.dazu("giebelwand", 1, K, P, [(m - 0.5, 0.75, 0.9, 2.4), (m + 0.5, 0.75, 0.9, 2.4)], y=8.55, stein=S, rahmen=W, abdeckung=S)
    h.dazu("steinfeld", 1, [(0.5, 4.6, 9.35, 9.5), (1.0, 4.1, 11.1, 11.25), (1.9, 3.2, 12.0, 12.8)], S, 0.06)
    h.dazu("sattel", punkte(h, 1, (0.3, 7.0), (0.3, 0.2), (4.8, 0.2), (4.8, 7.0)), 9.2, 12.2, 0.0, 0.0, D, S)
    R_ = [raum(h, 0, *w, 0)[:2] for w in ((0.0, 0.0), (15.3, 0.0), (15.3, 15.2), (0.0, 15.2))]
    h.dazu("stumpf", R_, 8.6, 11.2, 1.0, D, D, 0.45, unter=S)
    walmdach(h, 0, 1.0, 14.3, 1.0, 14.2, 11.2, 14.4, 0.15, D, S)
    L = (h.f(3)[0], h.f(7)[1])
    for x, fo, ho in ((1.1, "dreieck", 0.55), (3.9, "walm", 2.3), (6.6, "walm", 2.3), (9.0, "dreieck", 0.55)):
        h.dazu("zwerchhaus", L, x - 0.68, x + 0.68, 8.8, 10.7, [(x, 0.85, 9.15, 10.45)], fo, ho, 2.0, t=-0.4, stoff=S, stein=S, rahmen=W, dach=D, ueber=0.12)
    for f, xs in ((0, (4.0, 7.8, 11.6)), (8, (4.0, 7.6, 11.2)), (9, (4.0, 7.6, 11.2))):
        for x in xs:
            h.dazu("zwerchhaus", f, x - 0.68, x + 0.68, 8.8, 10.7, [(x, 0.85, 9.15, 10.45)], "dreieck", 0.55, 2.0, t=-0.35, stoff=S, stein=S, rahmen=W, dach=D, ueber=0.12)
    h.dazu("kamin", raum(h, 0, 9.5, 6.0, 0)[:2], 12.6, 15.4, stoff="Klinkerrot", f=0)
    return dict(dach=D, giebelstoff=D, ohnedach=(0, 1), ohnegiebel=(0, 1), saum=False, kranz=dict(stein=S, vor_=0.45), kranz_umriss=True, kranz_ohne=(1, 4, 5, 6), kranz_dazu=[(8.6, [F[0], F[1]])], tuer=[(9, 8.4, 0.0)])


@V.haus("Schubert32", "DLYs", "414_5656")
def su32(h):
    """Schubertstraße 32, ockerfarbenes Mietshaus mit dreigeschossigem Mittelrisalit unter einem Dreiecksgiebel, Balkonen und Schiefermansarde. Foto Schubertstraße 32 Dresden.JPG von Westen. ANNAHME: Seiten- und Hoffronten"""
    P, S, D, W = "Putz#99784a", "Putz#cbbfa6", "Schiefer#4a4d52", "Fensterweiss"
    A = stil(P, [(1.4, 0.8, 1.95), (4.9, 0.8, 1.95)], sockel=1.2, stein=S, rahmen=W, b=1.0, sockelstoff="Stein#7f7460")
    T = {**A, "reihen": A["reihen"] + [dict(y=8.4, stoff=P, br=0.7, fh=1.5)]}
    h.traufen({(0, 11): 8.6, (12, 14): 10.8, 15: 8.6})
    h.rundum(A, {**{k: "weg" for k in (3, 5, 6, 7, 8, 9)}, 1: [e(2.7, je={0: dict(b=1.4, form="segment", fh=1.9), 1: tuer(4.95, 7.7, 1.4, W)})], 2: [], 4: [], 0: [e(x) for x in (2.2, 6.0, 9.8, 13.6)], 10: [e(x) for x in (2.2, 6.0, 9.8, 13.6)], 11: [e(2.2), e(5.6)], 12: [], 13: [e(2.2, je={0: tuer(0.6, 3.0, 1.3, "Holzbraun")})], 14: [], 15: [e(1.4)]})
    h.dazu("platte", 1, 2.7, 3.0, 4.85, "steindocken", 1.0, S)
    F = h.f(3)
    h.front(*F, {**T, "oben": 11.2, "achsen": [e(1.35), e(3.5)]})
    m = 2.445
    h.dazu("giebelwand", F, [(0.0, 0.0), (m, 1.9), (2 * m, 0.0)], P, (), y=11.15, stein=S, rahmen=W, abdeckung=S, kante=0.18)
    h.dazu("ovalfenster", F, m, 11.95, 0.36, S, W)
    h.dazu("steinfeld", 3, [(0.0, 2 * m, 10.85, 11.15), (0.0, 2 * m, 8.3, 8.5)], S, 0.15)
    h.dazu("sattel", punkte(h, 3, (0.0, 7.0), (0.0, 0.1), (2 * m, 0.1), (2 * m, 7.0)), 11.2, 12.9, 0.25, 0.1, D, S)
    for a, c in (((0.0, 5.0), (0.0, 0.0)), ((2 * m, 0.0), (2 * m, 5.0))):
        h.dazu("eckkasten", *punkte(h, 3, a, c), 8.5, 11.2, P, [], W)
    # rechte Achse: Bogenfenster in flachem Vorbau, darüber Balkon
    B = nur(A, 1, oben=4.9)
    R5 = (h.f(5)[0], h.f(9)[1])
    h.front(*R5, {**A, "oben": 8.6, "achsen": [e(2.6, je={0: AUS, 1: tuer(4.95, 7.7, 1.4, W)})]})
    for f, ax in ((6, []), (7, [e(1.39, b=2.0, form="segment", br=0.4, fh=2.5)]), (8, [])):
        h.front(*h.f(f), {**B, "achsen": ax})
    zug = [h.f(6)[0], h.f(7)[0], h.f(8)[0], h.f(8)[1]]
    h.dazu("dachflaeche", zug, 4.9, "Sockelstein")
    h.dazu("bruestung", zug, 4.9, "steindocken", S, 0.95)
    R_ = [raum(h, 0, *w, 0)[:2] for w in ((0.0, 0.0), (16.1, 0.0), (16.1, 15.2), (0.0, 15.2))]
    h.dazu("stumpf", R_, 8.6, 11.3, 1.2, D, "Blech", 0.45, unter=S)
    for f, x in ((1, 2.7), (R5, 2.6), (0, 5.0), (0, 11.0), (10, 5.0), (10, 11.0)):
        h.dazu("zwerchhaus", f, x - 1.15, x + 1.15, 8.8, 10.6, [(x - 0.5, 0.85, 9.15, 10.4), (x + 0.5, 0.85, 9.15, 10.4)], "pult", 0.15, 2.2, t=-0.35, stoff=S, stein=S, rahmen=W, dach="Blech", ueber=0.15)
    h.dazu("kamin", raum(h, 0, 10.0, 6.0, 0)[:2], 11.2, 13.6, f=0)
    # Hofrisalit: flaches Dach auf Traufhöhe, bis in die Mansarde geführt
    b, r = h.lang(13), h.lang(12)
    h.dazu("dachflaeche", punkte(h, 13, (0.0, 0.0), (b, 0.0), (b, r + 1.0), (0.0, r + 1.0)), 10.8, "Blech")
    for a, c in (((0.0, r + 1.0), (0.0, r)), ((b, r), (b, r + 1.0))):
        h.dazu("eckkasten", *punkte(h, 13, a, c), 8.6, 10.8, P, [], W)
    return dict(dach=D, giebelstoff=P, teiltraufe={1: 8.6}, ohnedach=(0, 1), ohnegiebel=(0, 1), saum=False, kranz=dict(stein=S, vor_=0.5), kranz_umriss=True, kranz_ohne=(3, 5, 6, 7, 8, 9), kranz_dazu=[(8.6, list(R5))], tuer=[(13, 2.2, 0.0)])


@V.haus("Glatzer21", "El79", "414_5656")
def gl21(h):
    """Lene-Glatzer-Straße 21, Ecke Friedensplatz: orangefarbene Villa mit dreigeschossigem Giebelbau, daneben niedrigerer Teil mit Mansarde und grüner Holzveranda. Foto Lene-Glatzer-Straße 21 10-2012.jpg von Südosten, Dachform nach dem Luftbild.
    ANNAHME: Erdgeschoss der Südfront (hinter Büschen), Nord- und Westseite"""
    P, S, D, HO, W = "Putz#c67a50", "Stein#cbbd9b", "Schiefer#565c64", "Glatt#2b5043", "Glatt#2d5546"
    A = stil(P, [(1.1, 0.8, 1.9), (4.6, 0.75, 1.7)], sockel=0.9, stein=S, rahmen=W, b=0.95, sockelstoff=S, baender=[(4.2, 0.2, 0.07)])
    T = {**A, "reihen": A["reihen"] + [dict(y=7.6, stoff=P, br=0.55, fh=1.15)], "baender": [(4.2, 0.2, 0.07), (7.45, 0.3, 0.06)]}
    ge, ru = {1: dict(dach="gerade")}, {1: dict(dach="rund")}
    h.traufen({(0, 4): 7.5, 5: 9.7, 6: 9.7, 7: 9.7, (8, 11): 7.5})
    h.rundum(A, {**{k: "weg" for k in (5, 6, 7, 8, 9, 10)}, 0: [e(2.2), e(5.7, je={0: tuer(1.0, 3.4, 1.2, W)}), e(9.2)], 1: [e(1.8)], 2: [], 3: [], 4: [], 11: [e(1.5, je=ge), e(3.5, je=ge)]})
    h.front(*h.f(6), {**T, "oben": 9.7, "achsen": [e(3.0, je=ge), e(5.6, je=ru), e(8.2, je=ge)]})
    h.front(*h.f(7), {**T, "oben": 9.7, "achsen": [e(1.7, je={**ge, 2: AUS}), e(3.85, je={**ge, 2: AUS}), e(2.35, b=0.75, je={0: AUS, 1: AUS, 2: dict(form="rund", br=0.45, fh=1.6)}), e(3.25, b=0.75, je={0: AUS, 1: AUS, 2: dict(form="rund", br=0.45, fh=1.6)})]})
    h.front(h.bei(5, 0.0), h.bei(5, 3.3), {**A, "oben": 7.5, "achsen": [e(1.7)]})
    h.front(h.bei(5, 3.3), h.f(5)[1], {**T, "oben": 9.7, "achsen": [e(1.7), e(3.9)]})
    N = punkte(h, 6, (11.4, 5.58), (0.0, 5.58))
    h.dazu("eckkasten", *N, 7.0, 9.8, P, [], W)
    for f, L in ((7, 5.58), ((h.bei(5, 3.3), h.f(5)[1]), 5.61)):
        h.dazu("giebelwand", f, [(0.0, 0.0), (L / 2, 1.25), (L, 0.0)], P, (), y=9.65, stein=S, rahmen=W, kante=0.0)
    h.dazu("sattel", punkte(h, 6, (0.0, 0.0), (11.4, 0.0), (11.4, 5.58), (0.0, 5.58)), 9.75, 11.1, 0.7, 0.6, D, HO)
    for f in (6, 7):
        L = h.lang(f)
        h.dazu("steinfeld", f, [(0.0, 0.4, 0.9, 9.5), (L - 0.4, L, 0.9, 9.5)], S, 0.05)
    F = paar(h, 9, 0.0, 3.74, 1.3)
    h.front(*F, {**A, "oben": 7.5, "achsen": [e(1.0, je={0: AUS, 1: tuer(4.7, 7.2, 1.0, W)}), e(2.75, je={0: AUS, **ge})]})
    h.dazu("holzerker", F, 0.0, 3.74, 0.4, 4.45, 1.3, 3, HO, 1, 1.2, 0.6, HO, 0.16, HO)
    h.dazu("bruestung", punkte(h, 9, (0.0, 1.3), (0.0, 0.0), (3.74, 0.0), (3.74, 1.3)), 4.5, "docken", HO, 1.05)
    R_ = [raum(h, 0, *w, 0)[:2] for w in ((0.0, 0.0), (11.4, 0.0), (11.4, 8.7), (0.0, 8.7))]
    h.dazu("stumpf", R_, 7.5, 9.6, 0.9, D, D, 0.45, unter=S)
    walmdach(h, 0, 0.9, 10.5, 0.9, 9.4, 9.6, 10.9, 0.12, D, D)
    E_ = (h.f(7)[1], h.f(11)[1])
    for x in (1.8, 4.4, 7.0):
        h.dazu("zwerchhaus", E_, x - 0.6, x + 0.6, 7.6, 9.3, [(x, 0.8, 7.9, 9.1)], "dreieck", 0.45, 1.8, t=-0.3, stoff="Putz#cbbd9b", stein=S, rahmen=W, dach=D, ueber=0.12)
    vorbaudach(h, 2, 4, 7.5, D, S)
    return dict(dach=D, giebelstoff=P, ohnedach=(0,), ohnegiebel=(0,), saum=False, kranz=dict(stein=S, vor_=0.4), kranz_umriss=True, kranz_ohne=(5, 6, 7, 8, 9, 10), kranz_dazu=[(7.5, list(F)), (7.5, [h.bei(5, 0.0), h.bei(5, 3.3)])], tuer=[(0, 5.7, 0.0)])


@V.haus("Glatzer22", "Ds4n", "414_5656")
def gl22(h):
    """Lene-Glatzer-Straße 22, eingeschossige Villa mit Schiefermansarde und fünf hellen Giebelgauben, rechts niedriger Anbau mit Dachterrasse. Foto Lene-Glatzer-Straße 22 09-2012.jpg von Westen. ANNAHME: Garten- und Hofseiten"""
    P, S, D, W = "Putz#a8927a", "Putz#d6cdb9", "Schiefer#4d5156", "Fensterweiss"
    A = stil(P, [(1.0, 0.75, 2.2)], sockel=0.8, stein=S, rahmen=W, b=1.15, sockelstoff="Stein#a39a86")
    X = (2.2, 4.25, 7.3, 10.15, 12.0)
    h.traufen({(0, 1): 5.0, (2, 4): 5.0, (5, 7): 4.5, (8, 11): 5.0})
    h.rundum(A, {3: [e(x, b=2.3 if i == 2 else 1.15, fh=2.4 if i == 2 else 2.2, teilung="drei") if i == 2 else e(x) for i, x in enumerate(X)], 5: [e(1.75, b=1.6)], 4: [], 6: [e(2.2)], 7: [], 2: [e(2.4), e(5.6), e(8.8)], 0: [e(1.5)], 1: [], 8: [e(1.6), e(4.6)], 9: [e(2.0), e(5.6, je={0: tuer(1.0, 3.4, 1.2, "Holzbraun")})], 10: [], 11: [e(2.4)]})
    for i, x in enumerate(X):
        b = 0.95 if i == 2 else 0.6
        h.dazu("zwerchhaus", 3, x - b, x + b, 5.1, 7.0, [(x - 0.42, 0.7, 5.4, 6.8), (x + 0.42, 0.7, 5.4, 6.8)] if i == 2 else [(x, 0.8, 5.4, 6.8)], "dreieck", 0.35, 1.8, t=-0.2, stoff=S, stein=S, rahmen=W, dach="Blech", ueber=0.14)
    R_ = [raum(h, 0, *w, 0)[:2] for w in ((3.0, -1.0), (14.2, -1.0), (14.2, 12.9), (3.0, 12.9))]
    h.dazu("stumpf", R_, 5.0, 7.3, 0.7, D, D, 0.4, unter=S)
    walmdach(h, 0, 3.7, 13.5, -0.3, 12.2, 7.3, 8.6, 0.12, D, D)
    h.dazu("stumpf", [raum(h, 0, *w, 0)[:2] for w in ((0.0, 0.0), (4.0, 0.0), (4.0, 4.9), (0.0, 4.9))], 5.0, 7.0, 0.7, D, "Blech", 0.35, unter=S)
    for x in (3.0, 9.0):
        h.dazu("zwerchhaus", 2, x - 0.6, x + 0.6, 5.1, 7.0, [(x, 0.8, 5.4, 6.8)], "dreieck", 0.35, 1.8, t=0.0, stoff=S, stein=S, rahmen=W, dach="Blech", ueber=0.14)
    zug = [h.f(5)[0], h.f(6)[0], h.f(7)[0], h.f(7)[1]]
    h.dazu("dachflaeche", zug, 4.55, "Blech")
    h.dazu("bruestung", zug, 4.6, "docken", "Glatt#7c3b2e", 0.95)
    for x in (5.6, 8.0):
        h.dazu("kamin", raum(h, 3, x, 6.0, 0)[:2], 7.8, 9.6, stoff="Putz#8f8878", f=3)
    return dict(dach=D, giebelstoff=P, ohnedach=(0, 1, 2), ohnegiebel=(0, 1, 2), saum=False, kranz=dict(stein=S, vor_=0.35, ab=3.0), kranz_umriss=True, tuer=[(9, 5.6, 0.0)])


@V.haus("Glatzer23", "FoLQ", "414_5656")
def gl23(h):
    """Lene-Glatzer-Straße 23, spätklassizistische Villa: hohes Hauptgeschoss mit drei Giebelfenstern über gequadertem Sockelgeschoss, Konsolgesims. Foto Lene-Glatzer-Straße 23 10-2012.jpg von Osten. Belegt über die Lage zwischen Nummer 21 und 25 und die flache Front.
    ANNAHME: Seiten- und Gartenfronten"""
    P, Q, S, D, W = "Putz#d6d5ce", "Stein#b39b6c", "Stein#c3b28d", "Schiefer#5a5f66", "Fensterweiss"
    A = stil(P, [(0.5, 0.55, 1.3), (3.2, 1.2, 3.0)], sockel=0.4, stein=S, rahmen=W, b=1.3, eg=Q, sockelstoff=S, baender=[(2.85, 0.5, 0.16), (8.6, 0.16, 0.06)])
    X = (3.4, 8.02, 12.64)
    re = {1: dict(form="rund", b=1.35)}
    h.traufen({(0, 6): 9.6, (7, 9): 3.0, (10, 11): 9.6})
    sn = lambda *xs: [e(x, je={1: dict(b=1.1, br=1.0, fh=2.4)}) for x in xs]                       # noqa: E731
    h.rundum(A, {11: [e(x, je=re) for x in X], 5: sn(2.4, 6.2, 9.9, 13.6), 6: sn(2.4, 5.4), 7: [], 8: [e(2.0, je={0: tuer(0.4, 2.6, 1.2, "Holzbraun"), 1: AUS})], 9: [], 10: [], 0: sn(2.0, 5.0), 1: [], 2: sn(1.65), 3: [], 4: sn(2.6)})
    for x in X:
        h.dazu("steinfeld", 11, [(x - 1.25, x - 0.9, 3.7, 7.5), (x + 0.9, x + 1.25, 3.7, 7.5), (x - 1.35, x + 1.35, 7.5, 7.95), (x - 1.35, x + 1.35, 3.5, 3.75)], S, 0.14)
        m_ = punkte(h, 11, (x - 1.5, -0.12), (x + 1.5, -0.12))
        h.dazu("giebelwand", m_, [(0.0, 0.0), (1.5, 0.75), (3.0, 0.0)], S, (), y=7.95, stein=S, rahmen=W, abdeckung=S, kante=0.12, dicke=0.24, ersetzt=False)
    h.dazu("steinfeld", 11, [(0.25 + 0.86 * i, 0.5 + 0.86 * i, 8.85, 9.3) for i in range(19)], S, 0.45, fern=False)
    h.dazu("kamin", raum(h, 11, 6.2, 7.5, 0)[:2], 12.2, 14.4, stoff=D, f=11)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.75), tuer=[(8, 2.0, 0.0)])


@V.haus("Glatzer25", "FIL8", "414_5656")
def gl25(h):
    """Lene-Glatzer-Straße 25, cremefarbene Villa mit verglaster zweigeschossiger Veranda in dunklem Holz und Attika in der Mitte. Foto Lene-Glatzer-Straße 25 10-2012.jpg von Osten. Belegt über den Vorbau und das rot gedeckte Nachbarhaus. ANNAHME: Seiten- und Gartenfronten"""
    P, S, D, HO, W = "Putz#d5d0a4", "Stein#b9ac8b", "Schiefer#565b60", "Glatt#2d3f3a", "Glatt#34433f"
    A = stil(P, [(1.0, 0.8, 1.9), (4.8, 0.9, 1.9)], sockel=0.8, stein=S, rahmen=W, b=1.05, sockelstoff=S, baender=[(4.35, 0.22, 0.08)])
    ge = {i: dict(dach="gerade") for i in (0, 1)}
    h.traufen({(0, 3): 8.7, (4, 10): 8.2, 11: 8.7})
    h.rundum(A, {**{k: "weg" for k in range(4, 11)}, 3: [e(2.6, je=ge)], 11: [e(1.7, je=ge)], 0: [e(2.4), e(6.1), e(9.8)], 1: [e(2.4), e(5.6), e(8.8), e(12.0)], 2: [e(2.4), e(6.1, je={0: tuer(1.0, 3.4, 1.2, "Holzbraun")}), e(9.8)]})
    F = (h.f(3)[1], h.f(11)[0])
    L = math.dist(*F)
    h.front(*F, {**A, "oben": 8.7, "achsen": []})
    V_ = paar(h, 7, 0.0, 5.53, 1.98)
    for y0, y1 in ((0.6, 4.45), (4.45, 8.15)):
        h.dazu("holzerker", V_, 0.0, 5.53, y0, y1, 1.95, 3, HO, 1, 1.15, 0.5, W, 0.18, "Blech")
    h.dazu("klappladen", 3, [(2.6, 1.05, 1.8, 3.7)], HO)
    h.dazu("klappladen", 11, [(1.7, 1.05, 1.8, 3.7)], HO)
    m = L / 2
    h.dazu("giebelwand", F, [(0.0, 0.0), (0.0, 1.2), (m - 0.65, 1.2), (m - 0.5, 1.65), (m, 1.9), (m + 0.5, 1.65), (m + 0.65, 1.2), (L, 1.2), (L, 0.0)], P, (), y=8.65, stein=S, rahmen=W, abdeckung=S, kante=0.12)
    h.dazu("kamin", raum(h, 1, 6.0, 6.0, 0)[:2], 11.2, 12.8, f=1)
    return dict(dach=D, giebelstoff=P, ohnedach=(1,), ohnegiebel=(1,), kranz=dict(stein="Glatt#4a564f", vor_=0.6), kranz_umriss=True, kranz_ohne=tuple(range(4, 11)), tuer=[(2, 6.1, 0.0)])


@V.haus("Karass2", "HwXn", "416_5656")
def ka2(h):
    """Karasstraße 2, Reihenhaus mit Sandsteinerdgeschoss, rotem Klinker, Mansarde und Schweifgiebel über dem Seitenrisalit. Foto 2022120428 Karasstrasse 2 Zentralperspektive 2022.jpg von Nordwesten. ANNAHME: Hofseite und Dachfläche hinter der Mansarde"""
    K, S, D, W = "Klinker#a4532f", "Stein#b9ae90", "Schiefer#5f5a53", "Glatt#6a2320"
    A = stil(K, [(0.6, 1.0, 2.0, dict(form="rund")), (4.4, 0.9, 2.0)], sockel=0.55, stein=S, rahmen=W, b=1.0, sockelstoff=S, eg="Stein#b5a98a", baender=[(4.05, 0.28, 0.14)])
    G = {**A, "eg": None}
    h.traufen({0: 8.5, 2: 10.65, 3: 10.05, 4: 9.7, 5: 9.35, (6, 7): 8.75, (8, 9): 8.3, 1: 8.5, 10: 8.5})
    h.rundum(A, {0: [e(1.4), e(3.55), e(5.65), e(7.8, je={0: dict(art="tuer", ab=0.3, bis=3.5, b=1.15, form="rund", tuer=W)})], 1: [], 10: [], 2: [], 3: [], 4: [], 5: [], 6: [], 7: [e(1.2, gewaende=None)], 8: [], 9: [e(1.4, gewaende=None), e(3.8, gewaende=None)]})
    M = vorsprung(h, 0, 9.3, 13.95, 0.25, {**A, "oben": 8.5})
    m = 2.32
    h.front(*M, {**A, "oben": 8.5, "achsen": [e(1.3, je={0: AUS}), e(3.3, je={0: AUS}), e(m, je={0: dict(art="laden", ab=0.9, bis=3.4, b=2.2, form="gerade"), 1: AUS})]})
    h.dazu("steinfeld", M, [(x, x + 0.35, 4.4, 8.1) for x in (0.0, 0.42, 3.88, 4.3)] + [(0.75, 1.85, 4.5, 5.1), (2.75, 3.85, 4.5, 5.1)], S, 0.06)
    for q, c in ((10, [(-0.4, 8.0), (4.9, 12.5), (10.0, 11.2), (11.35, 8.55)]),):
        giebeldach(h, q, c, 0.0, 0.0, 11.4, D, S)
        giebeldach(h, q, [(2.5, 10.46), (4.9, 12.5), (10.0, 11.2), (11.35, 8.55)], 0.0, 11.4, 14.05, D, S)
    h.dazu("giebelwand", 10, [(0.0, -0.1), (4.9, 3.9), (10.0, 2.6), (10.97, 0.6), (10.97, 0.0)], K, (), y=8.5, kante=0.0)
    h.dazu("giebelwand", 1, [(0.0, 0.0), (0.0, 0.6), (0.97, 2.6), (6.07, 3.9), (8.18, 2.1), (8.18, 0.0)], K, (), y=8.5, kante=0.0)
    for x in (2.45, 6.65):
        h.dazu("zwerchhaus", 0, x - 1.0, x + 1.0, 8.6, 10.6, [(x - 0.42, 0.62, 9.1, 10.4), (x + 0.42, 0.62, 9.1, 10.4)], "dreieck", 0.75, 2.4, t=-0.22, stoff=S, dach=D, ueber=0.14, stein=S, rahmen=W)
    h.dazu("giebelwand", M, schweif(m, [(m, 0.0), (m, 0.5), (1.4, 1.9, -0.3), (1.4, 2.4), (1.55, 2.6), (1.2, 3.0), (0.65, 3.9, -0.22), (0.6, 4.2)]), S, [(m - 0.5, 0.72, 0.5, 2.0, "rund"), (m + 0.5, 0.72, 0.5, 2.0, "rund")], y=8.5, first=(m, 2.4), tiefe=3.4, stein=S, rahmen=W, kante=0.16)
    h.dazu("steinfeld", M, [(0.15, 0.75, 8.6, 9.2), (3.9, 4.5, 8.6, 9.2)], K, 0.07, fern=False)
    return dict(dach=D, giebelstoff=K, ohnedach=(0,), ohnegiebel=(0,), kranz=dict(stein=S, vor_=0.35), kranz_ohne=tuple(range(1, 11)), tuer=[(0, 7.8, 0.0)])


@V.haus("Karass1", "GnnP", "416_5656")
def ka1(h):
    """Karasstraße 1, Reihenhaus mit Sandsteinerdgeschoss, rotem Klinker, zwei Risaliten mit Gitterbalkonen und Mansarde. Foto Karasstraße 1 03-2013.jpg von Westen. ANNAHME: Hofseite und Dachfläche hinter der Mansarde"""
    K, S, D, W = "Klinker#a9532f", "Stein#bcb193", "Schiefer#5f5550", "Glatt#5e2422"
    A = stil(K, [(0.6, 1.0, 2.1, dict(form="rund")), (4.4, 0.9, 2.05)], sockel=0.55, stein=S, rahmen=W, b=1.0, sockelstoff=S, eg="Stein#b8ac8d", baender=[(4.05, 0.28, 0.14)])
    h.traufen({0: 8.5, 1: 8.5, 7: 8.5, (2, 6): 8.3})
    h.rundum(A, {0: [e(4.7), e(6.9, je={0: dict(art="tuer", ab=0.3, bis=3.6, b=1.15, form="rund", tuer=W)}), e(9.1), offen(1.6, 1.95, {1: (4.45, 7.35)}), offen(12.15, 1.95, {1: (4.45, 7.35)})], 1: [], 7: [], 2: [e(1.5, gewaende=None), e(3.6, gewaende=None)], 3: [], 4: [e(2.0, gewaende=None)], 5: [], 6: [e(1.3, gewaende=None), e(3.4, gewaende=None)]})
    giebeldach(h, 7, [(-0.35, 8.1), (4.6, 12.6), (10.2, 11.2), (11.55, 8.55)], 0.0, 0.0, 13.75, D, S)
    h.dazu("giebelwand", 7, [(0.0, 0.0), (4.6, 4.0), (10.2, 2.6), (11.18, 0.7), (11.18, 0.0)], K, (), y=8.5, kante=0.0)
    h.dazu("giebelwand", 1, [(0.0, 0.0), (0.0, 0.7), (0.98, 2.6), (6.58, 4.0), (11.18, 0.0)], K, (), y=8.5, kante=0.0)
    h.dazu("stumpf", feld(h, 7, -2.3, 1.0, 5.0, 9.05), 8.35, 9.0, 0.7, D, D, 0.25, False, S)
    for x0, x1 in ((0.05, 3.15), (10.6, 13.7)):
        M, m = vorsprung(h, 0, x0, x1, 0.2, {**A, "oben": 8.5}), 1.55
        h.front(*M, {**A, "oben": 8.5, "achsen": [e(m - 0.55, b=0.85, je={1: AUS}), e(m + 0.55, b=0.85, je={1: AUS}), e(m - 0.5, je={0: AUS, 1: tuer(4.5, 7.3, 0.86, W)}), e(m + 0.5, je={0: AUS, 1: tuer(4.5, 7.3, 0.86, W)})]})
        h.dazu("platte", M, m, 2.8, 4.45, "gitter", 0.95, S)
        x = (x0 + x1) / 2
        h.dazu("zwerchhaus", 0, x - 0.8, x + 0.8, 8.6, 11.1, [(x, 0.8, 9.0, 10.6, "rund")], "walm", 0.9, 2.6, t=-0.3, stoff=S, dach=D, ueber=0.14, stein=S, rahmen=W)
        h.dazu("segmentgiebel", M, m, 2.3, 7.45, 0.5, 0.16, S, fern=False)
    for x in (4.8, 6.9, 9.0):
        h.dazu("zwerchhaus", 0, x - 0.65, x + 0.65, 8.6, 10.5, [(x, 0.75, 9.1, 10.35)], "dreieck", 0.7, 2.3, t=-0.22, stoff=S, dach=D, ueber=0.12, stein=S, rahmen=W)
    return dict(dach=D, giebelstoff=K, ohnedach=(0,), ohnegiebel=(0,), kranz=dict(stein=S, vor_=0.35), kranz_ohne=(1, 7), tuer=[(0, 6.9, 0.0)])


@V.haus("Naumann8", "DwsY", "416_5656")
def na8(h):
    """Naumannstraße 8 Ecke Karasstraße, Mietshaus in gelbem Klinker mit Sandstein, Schweifgiebel links und Eckbau mit Pyramidendach und offener Laterne. Fotos Naumannstraße 8 09-2012.jpg von Osten, Karasstraße 1 03-2013.jpg (Seite Karasstraße). ANNAHME: Hofseiten. Ohne Schilder"""
    K, S, D, W = "Klinker#c79a55", "Stein#b7a885", "Schiefer#5a5b5d", "Fensterweiss"
    G = [(0.5, 1.0, 2.2, dict(form="rund")), (4.4, 0.9, 2.05), (8.0, 0.85, 1.95), (11.9, 0.6, 1.5)]
    kw = dict(sockel=0.5, stein=S, rahmen=W, b=1.0, sockelstoff=S, eg="Stein#b3a582", baender=[(4.0, 0.3, 0.14), (7.75, 0.18, 0.08)])
    A, T = stil(K, G[:3], **kw), stil(K, G, **{**kw, "baender": kw["baender"] + [(11.2, 0.35, 0.3)]})
    h.traufen({0: 14.3, (4, 11): 14.1, (2, 3): 12.7})
    h.rundum(A, {12: "weg", 0: "weg", 1: "weg", 2: [], 3: [], 4: [], 5: [], 6: [], 8: [], 10: [], 11: []}, schlicht=dict(gewaende=None))
    dr = {1: dict(dach="dreieck")}
    h.front(h.bei(12, 0.0), h.bei(12, 17.0), {**A, "oben": 11.3, "achsen": [e(1.7, b=0.95), e(3.1, b=0.95), e(6.3, je={0: tuer(0.45, 3.5, 1.1, W)}), e(8.5, je=dr), e(10.8, je={0: dict(art="tuer", ab=0.4, bis=3.6, b=1.5, form="rund", tuer="Holzbraun"), 1: tuer(4.45, 7.2, 1.1, W)}), e(13.1, je=dr), e(15.4)]})
    h.front(h.bei(12, 17.0), h.f(12)[1], {**T, "oben": 14.3, "achsen": [e(1.95, je=dr)]})
    h.front(*h.f(0), {**T, "oben": 14.3, "achsen": [e(2.37, je={0: tuer(0.4, 3.4, 1.2, "Holzbraun"), 1: tuer(4.45, 7.2, 1.1, W), 2: tuer(8.05, 10.6, 1.1, W)})]})
    h.front(h.f(1)[0], h.bei(1, 4.2), {**T, "oben": 14.3, "achsen": [e(2.1, je=dr)]})
    h.front(h.bei(1, 4.2), h.f(1)[1], {**nur(A, 2), "oben": 8.3, "baender": kw["baender"][:1], "achsen": [e(1.3), e(3.5), e(5.7)]})
    for y in (4.4, 8.0):
        h.dazu("platte", 0, 2.37, 2.3, y, "mauer", 0.9, S)
    h.dazu("platte", 12, 10.8, 2.3, 4.4, "mauer", 0.9, S)
    for y in (4.4, 8.0):
        h.dazu("platte", 12, 2.4, 3.2, y, "mauer", 0.5, S, fern=False)
    h.dazu("steinfeld", 12, [(0.0, 0.35, 4.4, 11.2), (4.6, 4.95, 4.4, 11.2), (17.0, 17.35, 4.4, 14.2), (20.6, 20.93, 4.4, 14.2)], S, 0.06)
    h.dazu("gesims", 11.05, 0.45, 0.35, [h.bei(12, 0.0), h.bei(12, 17.0)], S)
    h.dazu("gesims", 8.05, 0.4, 0.32, [h.bei(1, 4.2), h.f(1)[1]], S)
    h.dazu("steilfeld", 12, 0.0, 17.0, 11.45, 14.15, 0.3, D)
    h.dazu("steilfeld", 1, 4.2, 11.1, 8.4, 12.75, 0.3, D)
    E = [raum(h, 12, 17.0, 0.0, 0)[:2], h.f(12)[1], h.f(0)[1], h.bei(1, 4.2), raum(h, 12, 17.0, 7.1, 0)[:2]]
    for a, b in ((E[3], E[4]), (E[4], E[0])):
        h.dazu("eckkasten", a, b, 11.3, 14.3, K, [], W)
    h.dazu("stumpf", feld(h, 12, 0.0, 17.1, 0.0, 12.6), 14.12, 17.0, 5.0, D, D, 0.0, False, S)
    h.dazu("dachflaeche", [E[3], h.f(1)[1], h.f(2)[1], raum(h, 12, 15.2, 12.0, 0)[:2], E[4]], 12.72, "Blech")
    for a, b in (((17.0, 7.1), (17.0, 12.6)), ((17.0, 12.6), (15.2, 12.6))):
        h.dazu("eckkasten", *punkte(h, 12, a, b), 12.6, 14.15, K, [], W)
    h.dazu("gesims", 14.1, 0.4, 0.35, E + E[:1], S)
    h.dazu("stumpf", E, 14.45, 15.3, 1.7, D, "Blech", 0.1, False, S)
    P_ = feld(h, 0, 0.45, 4.25, 1.4, 5.2)
    c = h.bei(0, 2.35, 3.3)
    h.dazu("stumpf", P_, 14.9, 18.2, 1.2, D, "Blech", 0.2, False, S)
    h.dazu("turm", c, 0.6, 19.6, seiten=8, nach=9, y0=18.2, kragen=0.05, reihen=[(18.45, 1.0, 0.3)], helm=[(1.35, 0.0), (1.15, 0.2), (1.3, 0.7), (1.05, 1.3), (0.5, 1.75), (0.1, 2.0), (0.02, 2.5)], helmstoff="Schiefer#9aa2a4", stoff="Glatt#b9bcb8", stein="Glatt#b9bcb8", spitze=0.9, sockel=False, fern=False)
    m = 2.35
    h.dazu("giebelwand", (h.bei(12, 0.05), h.bei(12, 4.75)), schweif(m, [(m, 0.0), (m, 0.7), (1.55, 1.7, -0.3), (1.55, 3.1), (1.75, 3.3), (1.2, 4.0, -0.15), (0.6, 4.9, -0.15), (0.0, 5.2, 0.2)]), S, [(m - 0.45, 0.75, 0.7, 2.6), (m + 0.45, 0.75, 0.7, 2.6)], y=11.45, t=-0.33, first=(m, 3.0), tiefe=4.0, stein=S, rahmen=W, kante=0.18, kappe=((m, 5.1, "zapfen"),))
    for x in (7.3, 10.8, 14.3):
        h.dazu("zwerchhaus", 12, x - 0.85, x + 0.85, 11.5, 13.5, [(x, 0.95, 11.95, 13.3)], "segment", 0.7, 2.2, t=-0.33, stoff=S, dach=D, ueber=0.14, stein=S, rahmen=W)
    for x in (6.2, 9.1):
        h.dazu("zwerchhaus", 1, x - 0.8, x + 0.8, 8.45, 10.5, [(x, 0.9, 8.9, 10.3)], "dreieck", 0.7, 2.2, t=-0.5, stoff=S, dach=D, ueber=0.14, stein=S, rahmen=W)
    for f, x, w in ((12, 18.95, 1.3), (0, 2.37, 1.3), (1, 2.1, 1.3)):
        h.dazu("giebelwand", (h.bei(f, x - w), h.bei(f, x + w)), [(0.0, 0.0), (0.0, 0.3), (w, 1.35), (2 * w, 0.3), (2 * w, 0.0)], S, (), y=14.45, kante=0.14, fern=False)
    return dict(dach=D, giebelstoff=K, grate=False, saum=False, ohnedach=(0,), ohnegiebel=(0,), kranz_ohne=(0, 1, 2, 3, 10, 12), tuer=[(12, 10.8, 0.0)])


@V.haus("Bruckner7", "I1Mg", "416_5656")
def br7(h):
    """Brucknerstraße 7, zweigeschossiges Haus mit grünen Klappläden, schwarzem Balkon über der Haustür und rotem Walmdach. Foto Brucknerstraße 7 09-2012.jpg von Westen. ANNAHME: Nordost- und Südostseite, zweite Gaube nur im Ansatz zu sehen"""
    P, S, D, W, L_ = "Putz#dcdfae", "Stein#d6d6cc", "Dach#b5573b", "Glatt#a9693a", "Glatt#2f7a3a"
    A = stil(P, [(0.6, 0.75, 1.65), (3.7, 0.75, 1.6)], sockel=0.45, stein=S, rahmen=W, b=1.0, sockelstoff="Stein#77716a")
    h.rundum(A, {1: [e(1.9), e(5.1), e(8.3)], 2: [e(1.3), e(3.9), e(6.4, je={0: tuer(0.3, 2.6, 1.05, "Holzbraun", False), 1: tuer(3.75, 5.9, 1.1, W)}), e(8.9), e(10.6, b=0.8)], 0: [e(2.0), e(5.8), e(9.6)], 3: [e(1.9), e(5.0), e(8.1)]})
    lad = lambda xs, b=1.0: [(x, b, y, y + 1.62) for x in xs for y in (1.36, 4.46)]                       # noqa: E731
    h.dazu("klappladen", 1, lad((1.9, 5.1, 8.3)), L_)
    h.dazu("klappladen", 2, lad((1.3, 3.9, 8.9)), L_)
    h.dazu("platte", 2, 6.4, 2.3, 3.7, "gitter", 0.95, "Stein#8f8a7c")
    for f, x in ((1, 5.1), (2, 5.85)):
        h.dazu("zwerchhaus", f, x - 0.9, x + 0.9, 7.0, 8.7, [(x, 0.85, 7.35, 8.5)], "walm", 0.8, 3.0, t=0.75, stoff="Glatt#c27a3c", dach=D, ueber=0.3, stein="Glatt#c27a3c", rahmen=W)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.4), tuer=[(2, 6.4, 0.0)])


@V.haus("Waegner24", "08hH", "416_5654")
def wa24(h):
    """Wägnerstraße 24 und 26, dreigeschossige Schule in Rauputz mit Sandsteingewänden, Mittelbau mit Rundbogenfenstern und Giebel. Fotos Schulgebäude Wägnerstraße 24-24 Dresden.JPG und Dresden, Wägnerstraße 26, 63. Grundschule Johann Gottlieb Naumann, 17.6.2.40-090359.jpg von Osten und
    Süden. ANNAHME: Hofseiten und Nordflügel. Ohne Schriftzug"""
    P, S, D, W = "Putz#a8916f", "Stein#d0c8b4", "Schiefer#565b63", "Glatt#74302c"
    A = stil(P, [(0.0, 1.0, 2.3), (4.6, 1.0, 2.45), (9.2, 1.0, 2.6)], sockel=0.4, stein=S, rahmen=W, b=1.35, sockelstoff="Stein#9a907c", baender=[(8.75, 0.3, 0.12)])
    ru = {2: dict(form="rund", br=0.7, fh=3.3)}
    zw = lambda x: e(x, je=ru)                                                                        # noqa: E731
    al = {g: dict(form="rund") for g in range(3)}
    h.rundum(A, {27: [e(1.9), e(5.2), e(8.5)], 28: [], 30: [], 32: [], 29: [e(2.0, je={0: dict(art="tuer", ab=-1.2, bis=2.0, b=1.7, form="segment", tuer="Holzbraun")})], 31: [zw(x) for x in (1.6, 3.9, 8.2, 10.5, 14.8, 17.1)],
                 33: [e(x) for x in (2.3, 5.6, 8.9, 13.4, 16.8, 19.6, 22.2)], 26: [e(2.0, b=1.0, je=al), e(5.5), e(9.0)], 0: [e(1.8), e(5.0)], 20: [], 22: [], 18: []}, teil=8.5, schlicht=dict(gewaende=None))
    m = 9.35
    h.dazu("giebelwand", (h.bei(31, m - 3.4), h.bei(31, m + 3.4)), schweif(3.4, [(3.4, 0.0), (3.4, 0.6), (2.7, 0.9), (2.5, 1.7, -0.2), (0.45, 4.5), (0.45, 5.0), (0.0, 5.3)]), P, [(3.4, 1.3, 1.2, 3.1, "rund")], y=14.35, first=(3.4, 4.2), tiefe=7.0, stein=S, rahmen=W, kante=0.24, kappe=((3.4, 5.2, "zapfen"),))
    h.dazu("steinfeld", 31, [(m - 3.3, m + 3.3, 13.15, 13.9)], S, 0.06, fern=False)
    h.dazu("zwerchhaus", 33, 11.75, 15.05, 14.45, 17.2, [(12.75, 1.0, 14.95, 16.8), (14.05, 1.0, 14.95, 16.8)], "segment", 1.5, 5.0, t=-0.06, stoff=S, dach=D, ueber=0.2, stein=S, rahmen=W)
    h.dazu("turm", h.bei(31, 13.6, 6.0), 0.75, 22.0, seiten=4, nach=130, y0=19.2, kragen=0.05, helm=[(1.35, 0.0), (0.02, 1.1)], helmstoff=D, stoff="Glatt#4a4f55", spitze=0.0, sockel=False, fern=False)
    h.dazu("treppe", 29, 2.0, 2.2, -1.2, 3, fern=False)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.5), tuer=[(29, 2.0, 0.0)])


@V.haus("Thielau5", "FY4k", "414_5654")
def th5(h):
    """Thielaustraße 5, Mietvilla in ockergelbem Putz mit breitem Schweifgiebel, weinroter Mansarde, rundem Erker und Loggien. Foto Thielaustraße 5.jpg von Nordwesten. ANNAHME: übrige Seiten"""
    P, S, D, W, SF = "Putz#dab76e", "Stein#b0a58c", "Dach#5e2e30", "Fensterweiss", "Schiefer#3f3d42"
    A = stil(P, [(1.1, 0.75, 1.95), (4.8, 0.7, 1.9)], sockel=0.8, stein=S, rahmen=W, b=1.05, sockelstoff="Stein#8f8672")
    h.traufen({(0, 16): 8.7})
    lo = offen(13.05, 3.6, {0: (1.2, 3.95)}, "korb")
    lo2 = offen(13.05, 3.7, {1: (4.85, 8.0)})
    h.rundum(A, {5: [e(2.8), e(6.8, b=0.65, je={1: AUS}), e(7.85, b=1.05, je={1: AUS}), e(8.9, b=0.65, je={1: AUS}), lo, lo2], 6: [], 7: [e(0.47, b=0.5)], 8: [], 9: [e(0.84, b=0.8)], 10: [], 12: [], 1: [], 3: [], 15: [], 11: [e(1.9), e(5.6, je={0: tuer(1.15, 3.4, 1.1, "Holzbraun")})]}, schlicht=dict(gewaende=None))
    h.dazu("loggia", 5, 11.2, 14.9, 1.1, 4.1, 1.7, [(13.05, 1.2, 0.1, 2.4)], P, fern=False)
    h.dazu("loggia", 5, 11.2, 14.9, 4.8, 8.1, 1.7, [(13.05, 1.2, 0.05, 2.4)], P, fern=False)
    h.dazu("bruestung", [h.bei(5, 11.1, -0.12), h.bei(5, 15.0, -0.12)], 4.85, "docken", "Fensterweiss", 0.95, fern=False)
    h.dazu("bug", 5, 6.1, 9.6, 0.85, 4.35, 8.55, {1: (0.75, 5.5, 7.4), 2: (1.0, 5.5, 7.4), 3: (0.75, 5.5, 7.4)}, "Stein#b9aa86", 5, P)
    h.dazu("ueberstand", 0.6, 0.45, "Putz#c9a45e", D, None)
    h.dazu("mansarde", [h.bei(5, 14.85), *h.zug(6, 4), h.bei(5, 5.2)], 8.75, 11.3, 0.4, D)
    h.dazu("stumpf", punkte(h, 5, (0.0, 0.0), (15.2, 0.0), (16.6, 1.5), (15.9, 11.5), (15.4, 15.9), (0.0, 15.7), (-0.4, 8.0)), 11.28, 14.4, 3.7, D, "Blech", 0.0, False, D)
    w, m = 9.65, 4.83
    F = (h.bei(5, 5.2), h.bei(5, 14.85))
    K_ = [(0.0, 0.0), (0.3, 1.2), (0.75, 3.7), (m, 8.0), (w - 0.75, 3.7), (w - 0.3, 1.2), (w, 0.0)]
    h.dazu("giebelwand", F, K_, P, [(1.6, 1.0, 0.7, 2.1), (3.75, 1.0, 0.7, 2.1), (7.4, 2.2, 0.6, 2.2, "segment"), (m - 0.33, 0.5, 4.1, 4.9), (m + 0.33, 0.5, 4.1, 4.9)], y=8.75, stein=S, rahmen=W, kante=0.0)
    dk = [(x - 0.3 if x < m else x + 0.3 if x > m else x, y + (0.25 if abs(x - m) < 4.2 else 0.0)) for x, y in K_]
    giebeldach(h, F, dk, 8.75, -0.6, 7.0, D, P)
    h.dazu("ortgang", F, [(x, 8.75 + y) for x, y in dk], 0.66, 0.0, None, SF, 0.16, 0.42)
    h.dazu("klappladen", F, [(m, 1.25, 12.85, 13.65)], "Glatt#3f6a4d", fern=False)
    h.dazu("zwerchhaus", 5, 2.05, 3.55, 9.0, 10.9, [(2.8, 1.0, 9.35, 10.7)], "pult", 0.25, 1.6, t=-0.45, stoff=S, dach=D, ueber=0.12, stein=S, rahmen=W)
    return dict(dach=D, giebelstoff=P, kranz=False, grate=False, saum=False, ohnedach=(0, 1), ohnegiebel=(0, 1))


@V.haus("Nieder9", "HWa0", "416_5654")
def ni9(h):
    """Niederwaldplatz 9, weißes Wohnhaus mit zweigeschossigem Schieferkasten vor der Platzseite, Bogenfenstern darüber und rotem Walmdach. Foto Niederwaldplatz 9-1 08-2012.jpg von Westen. ANNAHME: Süd- und Ostseite"""
    P, S, D, W, SF = "Putz#dcdcd8", "Stein#cfcdc4", "Dach#bd5437", "Fensterweiss", "Schiefer#5b6068"
    G = [(2.4, 0.6, 1.8), (5.8, 0.6, 1.8), (9.0, 0.45, 1.5)]
    A = stil(P, G, sockel=2.0, stein=S, rahmen=W, b=1.15, sockelstoff="Stein#8d8474")
    B = stil(SF, G[:2] + [(9.0, 0.2, 1.35)], sockel=2.0, stein=W, rahmen=W, b=1.25, sockelstoff="Stein#8d8474")
    h.traufen({(0, 3): 11.6, (4, 6): 10.8, (7, 15): 11.6})
    h.rundum(A, {10: "weg", 9: [], 11: [], 8: [], 12: [], 7: [], 5: "weg", 6: "weg", 4: "weg", 1: [], 15: [], 13: [e(2.0), e(5.8), e(9.6), e(13.4)], 14: [e(2.0), e(6.0), e(10.0)], 0: [e(1.5)], 2: [e(1.6)], 3: [e(1.5, je={0: tuer(2.35, 4.6, 1.1, "Holzbraun")})]}, schlicht=dict(gewaende=None))
    h.front(*h.f(10), {**nur(B, 2), "oben": 8.45, "achsen": [e(0.95), e(2.55), e(4.4), e(6.0)]})
    h.front(*paar(h, 10, 0.0, 6.94, 0.5), {**A, "oben": 11.6, "achsen": [e(x, b=2.2, je={0: AUS, 1: AUS, 2: dict(form="rund", br=0.65, fh=1.5)}) for x in (1.2, 5.7)]})
    h.dazu("pult", 10, 0.0, 6.94, 0.55, 8.45, 9.05, 0.35, SF)
    for f, a in ((6, [e(0.92)]), (5, [e(1.95)]), (4, [])):
        h.front(*h.f(f), {**B, "oben": 10.8, "achsen": a})
    h.dazu("steinfeld", 10, [(1.0, 2.7, 0.0, 1.9), (3.6, 6.2, 0.0, 1.9)], "Glatt#5c2b27", 0.05, fern=False)
    walmdach(h, 10, -3.1, 10.0, 0.5, 16.1, 11.65, 16.7, 0.55, D, "Glatt#6a3a30")
    h.dazu("stumpf", feld(h, 10, -5.0, -2.6, 1.2, 5.1), 10.85, 11.7, 0.9, D, D, 0.3, False, "Glatt#6a3a30")
    h.dazu("kamin", raum(h, 10, 0.0, 6.0, 0)[:2], 14.5, 17.2, stoff="Klinkerrot", f=10)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein="Glatt#6a3a30", vor_=0.35), kranz_ohne=(4, 5, 6, 10), ohnedach=(0,), ohnegiebel=(0,), saum=False)


@V.haus("Nieder10", "IpYZ", "416_5654")
def ni10(h):
    """Niederwaldplatz 10, gelbe Villa mit achteckigem Eckturm unter Glockenhaube, weitem Dachüberstand und zweigeschossiger Loggia. Foto Niederwaldplatz 10-1 08-2012.jpg von Westen. ANNAHME: Nord- und Ostseite"""
    P, S, D, W, HO = "Putz#e0c98d", "Stein#d2bd8a", "Schiefer#6b655b", "Glatt#5a3428", "Holzbraun"
    A = stil(P, [(1.1, 0.8, 2.1), (5.0, 0.8, 2.05)], sockel=0.9, stein=S, rahmen=W, b=1.0, sockelstoff=S, baender=[(4.55, 0.3, 0.12)])
    h.traufen({(0, 3): 9.3, (4, 6): 8.6, (7, 17): 9.4, (18, 22): 6.6, (23, 26): 9.2})
    ge = {1: dict(dach="gerade")}
    h.rundum(A, {7: [e(2.0, je=ge)], (8, 12): "weg", 13: [e(2.5, je=ge)], 14: [], 15: [e(1.7, b=1.8, je=ge), e(6.2, je=ge)], 16: [e(2.2), e(5.8), e(9.4)], 17: [e(2.4)], 18: [], 19: [], 20: [], 21: [e(1.26, je={1: AUS})], 22: [], 23: [], 24: [], 25: [e(0.86, b=0.8)], 26: [e(0.98, b=0.8)], 0: [e(0.9, b=0.8, je={0: tuer(1.1, 3.4, 1.0, HO)})], 1: [], 2: [], 3: [], 4: [e(0.9, b=0.9)], 6: [],
                 5: [offen(2.4, 4.0, {0: (1.95, 4.2), 1: (5.9, 8.0)})]})
    for y0, y1 in ((1.1, 4.3), (5.0, 8.1)):
        h.dazu("loggia", 5, 0.4, 4.4, y0, y1, 1.3, [(2.4, 1.2, 0.05, 2.4)], P, fern=False)
        h.dazu("saeulen", 5, (1.75, 3.05), 0.15, y0 + 0.85, y1 - 0.1, 0.12, S, fern=False)
    c = raum(h, 7, 5.75, 0.75, 0)[:2]
    h.dazu("turm", c, 1.6, 12.4, seiten=8, nach=278, reihen=[(1.9, 2.1, 0.85), (5.8, 2.05, 0.85), (10.1, 1.5, 0.75)], wo=(233, 278, 323), helm=[(1.36, 0.0), (0.98, 0.26), (0.98, 0.62), (0.86, 1.05), (0.55, 1.4), (0.14, 1.62), (0.08, 1.9), (0.02, 2.4)], helmstoff="Schiefer#8b8a78", stoff=P, stein=S, rahmen=W,
           baender=[(4.55, 0.3, 0.12), (8.9, 0.2, 0.08), (11.75, 0.2, 0.08)], spitze=1.6)
    h.dazu("stumpf", punkte(h, 7, (-5.5, 0.4), (4.6, 0.0), (6.6, 2.1), (6.2, 15.1), (-5.5, 14.7)), 9.42, 12.1, 4.6, D, D, 0.85, unter=HO)
    h.dazu("stumpf", feld(h, 7, -4.85, 0.0, -1.4, 1.2), 8.65, 9.45, 0.8, D, D, 0.6, unter=HO)
    h.dazu("stumpf", punkte(h, 7, (-7.8, 2.0), (-6.5, 0.7), (-4.6, 0.7), (-4.6, 5.2), (-6.7, 5.2), (-7.9, 4.0)), 9.25, 10.0, 1.0, D, D, 0.5, unter=HO)
    h.dazu("stumpf", feld(h, 7, -7.45, -5.4, 5.7, 9.9), 6.65, 7.3, 0.8, D, D, 0.35, unter=HO)
    h.dazu("eckkasten", *punkte(h, 7, (-5.5, 9.95), (-5.5, 5.0)), 6.5, 9.45, P, [], W)
    h.dazu("konsolen", [h.bei(7, 0.0), h.f(7)[1]], 9.4, 0.75, HO, 1.0, 0.4, 0.13)
    h.dazu("konsolen", h.zug(13, 15), 9.4, 0.75, HO, 1.0, 0.4, 0.13)
    return dict(dach=D, giebelstoff=P, kranz=False, saum=False, ohnedach=(0, 1, 2), ohnegiebel=(0, 1, 2), tuer=[(0, 0.9, 0.0)])


@V.haus("Schandauer77", "GUUk", "416_5654")
def sc77(h):
    """Schandauer Straße 77, dreigeschossiges Eckhaus in braunem Putz mit abgeschrägter Ecke, Balkon und spitzem Schieferhelm. Foto Schandauer Straße 77 09-2012.jpg von Süden. ANNAHME: Hofseiten. Ohne Schriftzüge"""
    P, S, D, W = "Putz#b3a07a", "Stein#a3946f", "Schiefer#636a70", "Glatt#6b4038"
    A = stil(P, [(0.3, 0.6, 2.6), (4.5, 0.85, 2.05), (8.0, 0.8, 1.95)], sockel=0.5, stein=S, rahmen=W, b=1.0, sockelstoff="Klinker#7e4636", baender=[(4.0, 0.2, 0.1)])
    la = lambda x, b, ab=0.5: e(x, je={0: dict(art="laden", ab=ab, bis=3.3, b=b), 1: AUS, 2: AUS})             # noqa: E731
    og = lambda x: e(x, je={0: AUS})                                                                  # noqa: E731
    h.rundum(A, {4: [og(x) for x in (1.4, 3.0, 4.6, 7.6, 9.8, 12.0, 15.4)] + [la(1.4, 1.1), e(3.0, je={0: tuer(0.3, 3.2, 1.1, "Fensterweiss"), 1: AUS, 2: AUS}), la(4.6, 1.1), la(8.2, 3.0), la(11.8, 2.4), la(15.2, 2.2)],
                 5: [e(1.52, je={0: tuer(0.3, 3.3, 1.5, W), 1: tuer(4.55, 7.3, 1.1, W)})], 6: [e(1.7, je={0: dict(art="laden", ab=0.5, bis=3.3, b=1.8)}), e(4.7), e(7.4), e(9.9)], 1: [], 8: [], 3: [], 0: [e(2.3)], 2: [e(2.0), e(5.7)], 7: [e(2.1), e(5.7)]}, schlicht=dict(gewaende=None))
    h.dazu("steinfeld", 4, [(0.1, 5.9, 0.6, 0.95), (0.1, 5.9, 3.45, 3.95)], "Putz#cfc090", 0.04, fern=False)
    h.dazu("platte", 5, 1.52, 2.7, 4.45, "gitter", 1.0, S)
    for x0, x1, t in ((6.3, 10.6, "Glatt#c27c4a"), (10.8, 13.4, "Glatt#cbc3b2"), (14.0, 16.8, "Glatt#c4a99c")):
        h.dazu("dachplatten", [[raum(h, 4, x0, 0.0, 3.75), raum(h, 4, x0, -1.7, 2.75), raum(h, 4, x1, -1.7, 2.75), raum(h, 4, x1, 0.0, 3.75)][::-1]], t, t, 0.05, fern=False)
    T = feld(h, 5, 0.0, 3.04, 0.1, 3.2)
    h.dazu("stumpf", T, 11.6, 12.4, 0.4, D, D, 0.15, False, S)
    h.dazu("stumpf", ringe(T, 0.4), 12.4, 15.2, 1.08, D, D, 0.0, False, S)
    h.dazu("knauf", h.bei(5, 1.52, 1.65), 15.1, 2.4)
    h.dazu("zwerchhaus", 5, 1.12, 1.92, 12.0, 12.9, [(1.52, 0.42, 12.2, 12.8, "rund")], "segment", 0.3, 0.8, t=0.25, stoff=D, dach=D, ueber=0.08, stein=S, rahmen=W, fern=False)
    for x, t in ((9.4, 5.0), (12.6, 5.4)):
        h.dazu("kamin", raum(h, 4, x, t, 0)[:2], 12.8, 15.4, f=4)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.4), tuer=[(5, 1.52, 0.0)])


@V.haus("Schandauer79", "GUpQ", "416_5654")
def sc79(h):
    """Schandauer Straße 79, dreigeschossiges Eckhaus in orangefarbenem Putz mit Eckbau, zwei Gitterbalkonen und gekapptem Schieferturm. Foto Schandauer Straße 79 09-2012.jpg von Westen. ANNAHME: Hofseiten. Ohne Schriftzüge"""
    P, S, D, W = "Putz#d9a56c", "Stein#cdbf9f", "Schiefer#565b66", "Glatt#6e2f2b"
    A = stil(P, [(0.4, 0.7, 2.4), (4.4, 0.85, 2.05), (8.0, 0.8, 1.95)], sockel=0.5, stein=S, rahmen=W, b=1.0, sockelstoff="Stein#a69c88", baender=[(3.75, 0.3, 0.1)])
    dr, ge = {1: dict(dach="dreieck")}, {1: dict(dach="gerade")}
    la = lambda x, b: e(x, je={0: dict(art="laden", ab=0.7, bis=3.2, b=b), 1: AUS, 2: AUS})                 # noqa: E731
    og = lambda x: e(x, je={0: AUS, **ge})                                                            # noqa: E731
    bt = {0: tuer(0.4, 3.2, 1.3, W), 1: tuer(4.5, 7.3, 1.15, W), 2: tuer(8.05, 10.8, 1.15, W)}
    h.traufen({(2, 6): 12.4})
    h.rundum(A, {4: [e(1.43, je=bt)], 5: [e(1.8, je={0: dict(art="laden", ab=0.7, bis=3.2, b=2.3), **dr})], 3: [e(1.8, je=dr)], 2: [], 6: [], 7: [og(1.3), og(3.7), og(6.1), og(8.4), la(1.5, 1.1), e(5.0, je={0: dict(art="laden", ab=0.45, bis=3.2, b=3.0), 1: AUS, 2: AUS}), la(8.4, 1.1), e(11.0, je={0: tuer(0.45, 3.0, 1.2, W), 1: tuer(4.5, 7.2, 1.1, W)})],
                 1: [e(1.6, je=dr), e(4.4, je=ge), e(7.0, je=ge), e(9.8, je=ge)], 0: [e(2.2), e(5.1), e(8.0)], 9: [], 11: [], 14: [], 15: [e(1.4)]}, schlicht=dict(gewaende=None))
    for y in (4.4, 8.0):
        h.dazu("platte", 4, 1.43, 2.5, y, "gitter", 1.0, S)
    h.dazu("platte", 7, 11.0, 2.2, 4.4, "gitter", 0.9, S)
    T = [*h.zug(3, 5), raum(h, 5, 3.6, 4.2, 0)[:2], raum(h, 3, 0.0, 4.2, 0)[:2]]
    I = [h.f(5)[1], raum(h, 7, 0.0, 5.0, 0)[:2], h.f(3)[0]]
    for a, b in zip(I, I[1:]):
        h.dazu("eckkasten", a, b, 11.3, 12.4, P, [], W)
    h.dazu("gesims", 11.3, 0.3, 0.25, h.zug(2, 6), S)
    h.dazu("gesims", 12.25, 0.2, 0.16, h.zug(2, 6), S)
    h.dazu("dachflaeche", [*h.zug(3, 5), I[1]], 12.42, "Blech")
    Q = feld(h, 4, -0.45, 3.3, 0.5, 4.25)
    h.dazu("stumpf", Q, 12.4, 17.2, 1.15, D, "Blech", 0.12, False, S)
    h.dazu("knauf", h.bei(4, 1.43, 2.4), 17.2, 1.5)
    h.dazu("zwerchhaus", 4, 0.98, 1.88, 13.0, 14.2, [(1.43, 0.55, 13.3, 14.0, "auge")], "segment", 0.35, 1.0, t=0.6, stoff=S, dach=D, ueber=0.06, stein=S, rahmen=W, fern=False)
    return dict(dach=D, giebelstoff=P, kranz=dict(stein=S, vor_=0.35), kranz_ohne=(2, 3, 4, 5, 6), tuer=[(4, 1.43, 0.0)])



@V.haus("Karass3", "IqJz", "416_5656")
def ka3(h):
    """Karasstraße, Neubau rechts neben Nr. 2, graues Erdgeschoss, gelber Putz, hohe schmale Fenster mit Gitter und Mansarde mit breiten Gauben. Foto 2022120428 Karasstrasse 2 Zentralperspektive 2022.jpg von Nordwesten (nur die linke Achse im Bild). ANNAHME: übrige
    Achsen wie die sichtbare, Lage der Haustür, zweite Gaube, Hofseite"""
    P, G, D, W = "Putz#cbbf97", "Putz#8b8f93", "Schiefer#5c5b5c", "Fensterweiss"
    A = stil(P, [(0.3, 1.0, 1.7), (3.9, 0.15, 1.2), (5.6, 0.1, 2.1)], sockel=0.3, stein=G, rahmen=W, b=0.95, sockelstoff=G, eg=G, baender=[(3.85, 0.1, 0.05)])
    h.traufen({(0, 1): 8.5, 2: 10.2, 7: 8.5, 3: 10.3, (4, 6): 10.7})
    xs = (2.2, 4.6, 7.0, 9.4, 11.8)
    h.rundum(A, {0: [e(x, gewaende=None, je={0: tuer(0.15, 2.5, 1.2, "Glatt#5b5e62")} if x == 7.0 else {}) for x in xs], 6: [e(1.2, gewaende=None)], **{k: [] for k in (1, 2, 3, 4, 5, 7)}})
    for x in xs:
        h.dazu("steinfeld", 0, [(x - 0.52, x + 0.52, y, y + 0.035) for y in (5.85, 6.1, 6.35, 6.6)], "Gusseisen", 0.07, fern=False)
    giebeldach(h, 7, [(-0.3, 11.05), (3.3, 12.3), (6.75, 11.3), (8.7, 8.35)], 0.0, 0.0, 2.8, D, G)
    hinten_ = giebeldach(h, 7, [(-2.8, 10.2), (3.3, 12.3), (6.75, 11.3), (8.7, 8.35)], 0.0, 2.8, 13.95, D, G)
    h.dazu("wand_bis_dach", 1, 8.5, hinten_, P)
    h.dazu("wand_bis_dach", 2, 10.2, hinten_, P)
    h.dazu("giebelwand", 7, [(0.0, 0.0), (0.0, 2.5), (3.3, 3.7), (6.7, 2.7), (8.18, 0.5), (8.18, 0.0)], P, (), y=8.5, kante=0.0)
    for a in (1.0, 8.2):
        h.dazu("zwerchhaus", 0, a, a + 3.4, 8.95, 10.75, [(a + 1.0, 1.0, 9.25, 10.4), (a + 2.4, 1.0, 9.25, 10.4)], "pult", 0.3, 2.6, t=-0.3, stoff="Schiefer#4b4a50", dach=D, ueber=0.2, stein=W, rahmen=W)
    return dict(dach=D, giebelstoff=P, ohnedach=(0, 1), ohnegiebel=(0, 1), saum=False, kranz=dict(stein="Blechgrau", vor_=0.45, hoch=0.12), kranz_ohne=tuple(range(1, 8)), tuer=[(0, 7.0, 0.0)])


@V.haus("LoschwEckWest", "CIrD", "416_5656")
def lew(h):
    """Loschwitzer Straße, Eckhaus zur Karasstraße gegenüber dem Einkaufszentrum: gelber Putz über grauem Erdgeschoss mit Läden, abgeschrägte Ecke mit Eingang und Balkon, hohe schmale Fenster in Paaren, Mansarde mit Gauben.
    Foto 2022120420 Schillerplatz und Karasstrasse von Loschwitzer Strasse her 2022.jpg von Westen. Das LoD2 führt den Dachbruch der Mansarde mit 15 m als Traufe. ANNAHME: Teilung der Ladenzone, Front zur Karasstraße nach dem sichtbaren Anfang, Hofseite. Ohne Schriftzüge"""
    P, G, D, W = "Putz#cbbf97", "Putz#85898e", "Schiefer#55565a", "Fensterweiss"
    A = stil(P, [(0.0, 0.3, 3.0), (3.9, 0.3, 1.15), (5.7, 0.1, 2.1), (8.6, 0.1, 2.05)], sockel=0.3, stein=G, rahmen=W, b=0.95, sockelstoff=G, eg=G, baender=[(3.55, 0.32, 0.14)])
    aus = {"art": "-"}
    h.traufen({(0, 1): 15.0, (2, 4): 11.8, 5: 15.0})
    f = lambda x, b=0.95: e(x, b=b, gewaende=None, je={0: aus})                                      # noqa: E731
    lad = lambda x, b=2.3: e(x, gewaende=None, je={0: dict(art="laden", ab=0.3, bis=3.2, b=b), 1: aus, 2: aus, 3: aus})                 # noqa: E731
    x4, x2, m = (1.5, 3.3, 6.8, 8.9, 12.0, 13.8, 16.1, 18.3, 20.4), (1.7, 3.3, 5.9, 7.5), h.lang(3) / 2
    h.rundum(A, {0: [e(x, gewaende=None) for x in (2.0, 5.0, 8.0, 11.0)], 1: [], 5: [],
                 4: dict(achsen=[f(x) for x in x4] + [f(5.2, 0.4)] + [lad(2.0 + i * 3.05) for i in range(7)], oben=11.8), 2: dict(achsen=[f(x) for x in x2] + [lad(1.9), lad(4.7), lad(7.5)], oben=11.8),
                 3: dict(achsen=[e(m, gewaende=None, je={0: dict(art="tuer", ab=0.1, bis=3.1, b=1.7, tuerglas=True, tuer=W), 1: dict(b=1.4), 2: dict(b=1.5), 3: dict(b=1.5)})] + [e(x, b=0.32, gewaende=None, je={0: aus, 3: aus}) for x in (m - 1.4, m + 1.4)], oben=11.8)})
    for k, xs, b in ((4, x4, 1.05), (2, x2, 1.05), (3, (m,), 1.6)):
        h.dazu("steinfeld", k, [(x - b / 2, x + b / 2, y0 + dy, y0 + dy + 0.035) for x in xs for y0 in ((5.8, 8.7) if k != 3 else (5.8,)) for dy in (0.3, 0.6, 0.9)], "Gusseisen", 0.07, fern=False)
    h.dazu("platte", 3, m, 2.7, 8.6, "gitter", 0.9, P)
    z = [h.f(2)[0], h.f(3)[0], h.f(4)[0], h.f(4)[1]]
    h.dazu("gesims", 11.55, 0.25, 0.4, z, G)
    h.dazu("mansarde", z, 11.8, 15.06, 0.42, D)
    a_, b_, c_ = raum(h, 2, 0.0, 0.0, 11.7), raum(h, 2, 0.0, -0.42, 11.7), raum(h, 2, 0.0, 0.0, 15.06)
    h.dazu("dachstueck", [(a_, b_, c_), (a_, c_, b_)], D)
    gau = lambda k, a, b, n_, form="pult": h.dazu("zwerchhaus", k, a, b, 12.15, 14.1, [(a + (b - a) * (i + 0.5) / n_, (b - a) / n_ - 0.3, 12.55, 13.9) for i in range(n_)], form, 0.35, 1.8, t=-0.55, stoff="Putz#9a9a9c", dach=D, ueber=0.12, stein=W, rahmen=W)   # noqa: E731
    for a, b, n_ in ((0.5, 2.8, 2), (4.2, 5.5, 1), (6.3, 7.7, 1), (11.1, 13.9, 2), (16.3, 17.7, 1), (18.6, 20.0, 1)):
        gau(4, a, b, n_)
    gau(3, m - 1.3, m + 1.3, 2, "giebel")
    for a, b, n_ in ((1.0, 3.6, 2), (5.6, 8.0, 2)):
        gau(2, a, b, n_)
    return dict(dach=D, giebelstoff=D, rueckwand=P, saum=False, kranz=False, grate=False, tuer=[(3, m, 0.0)])


@V.haus("LoschwZeile", ("FFkA", "DYoB"), "416_5656")
def lze(h):
    """Loschwitzer Straße, zwei Häuser in der Zeile gegenüber dem Einkaufszentrum: links oranger Putz mit französischen Fenstern in drei Geschossen, rechts heller Putz, ein silberner Glaserker über die Traufe hinaus und ein Streifen oranger Klinker mit Balkonen, unten Läden.
    Fotos 2022120420 Schillerplatz und Karasstrasse von Loschwitzer Strasse her 2022.jpg von Westen, Schillergalerie Dresden 20260926.jpg von Osten. ANNAHME: Zahl der Achsen im orangen Haus, Teilung der Ladenzone, Hofseite. Ohne Schriftzüge"""
    O, P, K, S_, M, H = "Putz#cb9657", "Putz#d5bc92", "Klinker#bf8a50", "Stein#b9a893", "Blech#b9bfc2", "Glatt#3b3f45"
    A = stil(P, [(0.0, 0.3, 3.0), (3.9, 0.15, 2.25), (7.3, 0.15, 2.25), (10.7, 0.15, 2.25)], sockel=0.35, stein=S_, rahmen=H, b=1.15, sockelstoff="Stein#8d8274", eg=S_, baender=[(3.55, 0.3, 0.14)])
    aus = {"art": "-"}
    f = lambda x, b=1.15, **k: e(x, b=b, gewaende=None, je={0: aus}, **k)                            # noqa: E731
    lad = lambda x, b=2.5: e(x, gewaende=None, je={0: dict(art="laden", ab=0.35, bis=3.2, b=b), 1: aus, 2: aus, 3: aus})                # noqa: E731
    L, T, xo = h.lang(7), 16.1, (2.0, 6.0, 10.0, 14.0)
    h.rundum(A, {**{k: [e(x, gewaende=None, b=1.2) for x in verteile(0.5, h.lang(k) - 0.5, max(1, round(h.lang(k) / 3.2)))] if h.lang(k) > 2.5 else [] for k in (0, 1, 2, 4, 5)}, 3: "weg", 6: [], 8: [],
                 7: dict(fernje=2, oben=14.76, felder=[(0.0, T, {1: O, 2: O, 3: O}), (T, 26.2, {}), (26.2, L, {1: K, 2: K, 3: K})],
                         achsen=[f(x) for x in xo] + [f(x, 0.45) for x in (4.0, 8.0, 12.0)] + [f(x) for x in (17.6, 19.6, 21.6)] + [f(28.2, 1.7)] + [lad(x) for x in (1.9, 5.0, 8.1, 11.2, 14.3, 18.0, 21.2, 24.6, 28.2)])})
    h.dazu("steinfeld", 7, [(x - 0.62, x + 0.62, y0 + dy, y0 + dy + 0.035) for x in (*xo, 17.6, 19.6, 21.6) for y0 in (4.05, 7.45, 10.85) for dy in (0.3, 0.6, 0.9)], "Gusseisen", 0.07, fern=False)
    for a, b, o_ in ((0.0, 3.7, 14.79), (3.7, h.lang(3), 10.4)):                                    # Hofseite: der Anbau links ist niedriger
        h.front(h.bei(3, a), h.bei(3, b), {**A, "oben": o_, "achsen": [e(x, gewaende=None, b=1.2, je={} if o_ > 12 else {3: aus}) for x in verteile(0.4, b - a - 0.4, max(1, round((b - a) / 3.2)))]})
    for i in range(4):
        h.dazu("holzerker", 7, 22.9, 26.1, 4.0 + 3.2 * i, 7.2 + 3.2 * i, 0.95, 2, M, 1, 1.0, 0.35, H, 0.14, M)
    h.dazu("eckkasten", h.bei(7, 26.1, 0.02), h.bei(7, 22.9, 0.02), 14.5, 16.8, M, (), H)
    for i in range(3):
        h.dazu("platte", 7, 28.2, 2.6, 4.0 + 3.4 * i, "gitter", 1.0, M)
    h.dazu("gesims", 14.45, 0.3, 0.35, [h.f(7)[0], h.f(7)[1]], M)
    return dict(dach="Blech#7b8389", giebelstoff="Putz#8a4a38", rueckwand=P, saum=False, kranz=False, grate=False, tuer=[(7, 24.6, 0.0)])


@V.haus("LoschwEckOst", "EJVl", "416_5656")
def leo(h):
    """Loschwitzer Straße, Eckhaus zur Naumannstraße: oranger Klinker über einer Ladenzone aus Sandstein, davor blaugraue Glaserker und Balkone aus Stahl. Fotos Dresden, Loschwitzer Straße 52, SchillerGalerie, 17.6.2.40-090743.jpg (rechts im Bild) und
    Schillergalerie Dresden 20260926.jpg. ANNAHME: Folge der Erker und Balkone über die Bildgrenze hinaus, gerundete Ecke und Seite zur Naumannstraße mit gleichen Fenstern, Hofseite. Ohne Schriftzüge"""
    K, S_, M, H = "Klinker#bf8a50", "Stein#cdb394", "Glatt#4c5763", "Glatt#3b434c"
    A = stil(K, [(0.0, 0.5, 3.0), (4.5, 0.75, 1.75), (7.6, 0.75, 1.75), (10.7, 0.75, 1.75)], sockel=0.45, stein=S_, rahmen=H, b=1.05, sockelstoff="Stein#8d8274", eg=S_, baender=[(4.0, 0.38, 0.16)])
    aus = {"art": "-"}
    f = lambda x, **k: e(x, gewaende=None, je={0: aus}, **k)                                         # noqa: E731
    lad = lambda x, b=2.6: e(x, gewaende=None, je={0: dict(art="laden", ab=0.45, bis=3.6, b=b), 1: aus, 2: aus, 3: aus})                # noqa: E731
    L6, L14 = h.lang(6), h.lang(14)
    erker, balk, erk14 = (3.4, 19.0, 24.6), (9.3, 13.4), (6.0, 14.0, 22.0)
    h.rundum(A, {**{k: [e(x, gewaende=None) for x in verteile(0.6, h.lang(k) - 0.6, max(1, int(h.lang(k) / 3.2)))] if h.lang(k) > 2.5 else [] for k in range(0, 5)}, 5: [],
                 6: dict(fernje=2, achsen=[lad(1.9 + i * (L6 - 3.8) / 7, 2.7) for i in range(8)] + [f(x) for x in (0.9, 5.9, 16.4, 21.8, 27.4)] + [e(x, gewaende=None, b=1.9, je={0: aus, **{i: dict(br=0.05, fh=2.4) for i in (1, 2, 3)}}) for x in balk]),
                 **{k: [e(h.lang(k) / 2, gewaende=None, b=1.1, je={0: dict(art="laden", ab=0.45, bis=3.6, b=h.lang(k) - 0.45)})] for k in range(7, 14)},
                 14: dict(fernje=2, achsen=[lad(1.9 + i * (L14 - 3.8) / 6, 2.7) for i in range(7)] + [f(x) for x in (1.6, 3.4, 8.7, 11.3, 16.7, 19.3, 24.6)])})
    for k, xs in ((6, erker), (14, erk14)):
        for x in xs:
            for i in range(3):
                h.dazu("holzerker", k, x - 1.6, x + 1.6, 4.45 + 3.1 * i, 7.5 + 3.1 * i, 1.0, 3, M, 1, 0.95, 0.3, H, 0.12, M, fern=False)
            h.dazu("stufe", (2,), "stumpf", feld(h, k, x - 1.6, x + 1.6, -1.0, 0.0), 4.45, 13.7, 0.0, "Glatt#414a55", M, 0.0)
    for x in balk:
        for i in range(3):
            h.dazu("platte", 6, x, 3.2, 4.5 + 3.1 * i, "gitter", 1.35, M, fern=False)
        h.dazu("saeulen", 6, (x - 1.5, x + 1.5), -1.28, 4.4, 13.6, 0.06, M, fern=False)
    h.dazu("gesims", 14.0, 0.35, 0.45, [h.f(k)[0] for k in range(6, 15)] + [h.f(14)[1]], M)
    # Das LoD2-Dach bricht an der runden Ecke auf: Flachdach, dahinter das zurückgesetzte Blechdach nach dem Luftbild
    h.dazu("dachflaeche", [h.f(k)[0] for k in range(15)], 14.38, "Putz#8d8a84")
    h.dazu("stumpf", ringe([h.f(k)[0] for k in range(5, 15)] + [h.f(14)[1], h.f(4)[0]], 2.4), 14.38, 16.7, 1.0, "Blech#7b8389", "Blech#7b8389", 0.0)
    return dict(dach="Blech#7b8389", giebelstoff=K, rueckwand=K, ohnedach=(0,), ohnegiebel=(0,), saum=False, kranz=False, grate=False, tuer=[(6, 1.9, 0.0)])


@V.haus("Tolkewitzer8", "Has6", "416_5656")
def tk8(h):
    """Tolkewitzer Straße 8, Wohn- und Geschäftshaus mit Bibliothek: verputzte Lochfassade über einem Ladengeschoss aus Sandsteinplatten, in der Mitte ein flach gerundeter Steinerker über dem Eingang mit zwei Rundstützen, daneben französische Fenster mit
    kleinen Balkonplatten, links ein Metallband über den Schaufenstern. Fotos Bibliothek Blasewitz.jpg von Osten und Dresden, Tolkewitzer Straße 8, 17.6.2.40-090756.jpg von Südosten (nur in der Ferne). Der Ton ist aus dem Schattenfoto geschätzt.
    ANNAHME: die drei Achsen ganz links, Dachflächen ohne Aufbauten, Hofseite. Ohne Schriftzüge"""
    P, S, M, W, D, H = "Putz#cbc3ae", "Stein#bfb8a4", "Blech#c3c9cd", "Fensterweiss", "Schiefer#565a60", "Glatt#878d92"
    A = stil(P, [(0.0, 0.3, 3.0), (5.0, 0.9, 1.5), (8.05, 0.9, 1.5), (11.1, 0.9, 1.5)], sockel=0.25, stein=S, rahmen=W, b=1.0, sockelstoff="Stein#a19a88", eg=S, baender=[(4.85, 0.14, 0.05)])
    h.traufen({}, sonst=14.8)
    h.rundum(A, {k: "weg" for k in range(5)})
    h.teile = []
    a, b, c, d, f_ = (5432.49, 6.34), (5445.64, 27.97), (5447.56, 30.67), (5433.10, 41.99), (5419.10, 18.11)          # Straße Nord, Knick, Straße Süd, Hof Süd, Hof Nord
    a2, c2, ra, rc, ra2, rc2 = (5421.91, 15.64), (5436.10, 39.60), (5428.3, 10.0), (5443.2, 34.1), (5423.1, 14.5), (5437.8, 38.3)
    aus = {"art": "-"}
    lad = lambda x, w, o=3.1: e(x, je={0: dict(art="laden", ab=0.15, bis=o, b=w), 1: aus, 2: aus, 3: aus})       # noqa: E731
    fen = lambda x, w: e(x, b=w, gewaende=None, je={0: aus})                                       # noqa: E731
    fra = lambda x: e(x, gewaende=None, je={0: aus, **{i: tuer(y + 0.06, y + 2.4, 0.8, W) for i, y in ((1, 5.0), (2, 8.05), (3, 11.1))}})      # noqa: E731
    h.front(c, b, {**A, "oben": 14.8, "achsen": [lad(1.65, 2.5, 3.7), fen(1.65, 1.3)]})
    F, m = (b, a), 14.15
    h.front(*F, {**A, "oben": 14.8, "achsen": [lad(3.6, 3.9, 3.7), lad(8.35, 3.0, 3.7), lad(19.65, 2.8), lad(23.2, 2.7), fen(1.3, 1.3), fen(4.3, 1.3), fen(7.6, 1.2), fen(9.4, 1.2), fra(11.2), fra(17.1)] + [fen(x, 0.95) for x in (18.6, 20.3, 22.05, 23.8)] +
                      [e(13.4, gewaende=None, je={0: dict(art="tuer", ab=0.1, bis=2.75, b=1.7, tuerglas=True, tuer=H), 1: aus, 2: aus, 3: aus})]})
    h.dazu("steinfeld", (c, b), [(0.15, 3.3, 3.95, 4.85)], M, 0.12)
    h.dazu("steinfeld", F, [(0.0, 10.0, 3.95, 4.85)], M, 0.12)
    # Vordach und Erker über dem Eingang
    bogen_ = lambda x0, x1, t, y, k: [(*map(float, h.bei(F, (x0 + x1) / 2 - (x1 - x0) / 2 * math.cos(math.pi * i / k), -t * math.sin(math.pi * i / k))), y) for i in range(k + 1)]      # noqa: E731
    h.dazu("bug", F, 10.4, 17.9, 1.0, 3.75, 4.95, (), S, 7, S)
    h.dazu("dachplatten", [bogen_(10.4, 17.9, 1.0, 3.80, 7)], S, "Putz#d8d5cc", 0.05)
    for y0, y1 in ((4.9, 8.05), (8.05, 11.1), (11.1, 15.0)):
        h.dazu("bug", F, 12.0, 16.3, 0.7, y0, y1, {2: (1.2, y0 + 1.0 if y0 > 5 else 5.95, y0 + 2.55 if y0 > 5 else 7.45)}, S, 5, S if y1 > 14 else None)
    h.dazu("saeulen", F, (12.1, 16.0), -0.62, -0.5, 3.76, 0.2, "Stein#a9a69e")
    for y in (8.05, 11.1):
        for x in (11.2, 17.1):
            h.dazu("platte", F, x, 1.5, y, "gitter", 0.55, S, fern=False)
    h.dazu("bruestung", [h.bei(F, 10.6, 0.0), h.bei(F, 10.6, -0.3), h.bei(F, 11.9, -0.3)], 4.97, "gitter", fern=False)
    h.dazu("bruestung", [h.bei(F, 16.4, -0.3), h.bei(F, 17.7, -0.3), h.bei(F, 17.7, 0.0)], 4.97, "gitter", fern=False)
    h.dazu("steinfeld", F, [(x - 0.06, x + 0.06, 0.3, 14.5) for x in (6.55, 25.1)], "Blechgrau", 0.12, fern=False)
    # Seiten, Hof und eingeschossiger Anbau im Hof
    h.front(a, a2, {**A, "eg": P, "oben": 14.8, "achsen": []})
    h.front(c2, c, {**A, "oben": 14.8, "achsen": []})
    h.front(a2, c2, {**A, "oben": 14.8, "baender": [], "achsen": [fen(x, 1.2) for x in verteile(0.6, math.dist(a2, c2) - 0.6, 8)]})
    for p, q in ((a2, f_), (f_, d), (d, c2)):
        h.front(p, q, {**A, "reihen": [{**A["reihen"][0], "stoff": P}], "baender": [], "oben": 5.3, "achsen": [e(x, gewaende=None, b=1.4, br=1.0, fh=1.5) for x in (verteile(1.0, math.dist(p, q) - 1.0, 5) if p == f_ else ())]})
    h.dazu("dachflaeche", [a2, f_, d, c2], 5.2, "Putz#8d8a80")
    # Dach: vorn flach geneigt, oben eben, hinten steil
    u = np.array([0.8545, -0.5195]) * 0.4                                                          # Dachüberstand zur Straße
    rb = np.asarray(rc) + (np.asarray(ra) - np.asarray(rc)) * 0.116
    w = lambda p, y: (float(p[0]), float(p[1]), y)                                                 # noqa: E731
    vorn = [w(np.asarray(p) + u, 14.62) for p in (c, b, a)]
    h.dazu("dachplatten", [[vorn[0], vorn[1], w(rb, 18.8), w(rc, 18.8)], [vorn[1], vorn[2], w(ra, 18.8), w(rb, 18.8)], [w(rc, 18.8), w(ra, 18.8), w(ra2, 18.72), w(rc2, 18.72)], [w(ra2, 18.72), w(a2, 14.75), w(c2, 14.75), w(rc2, 18.72)]], D, W, 0.14)
    h.dazu("gesims", 14.5, 0.16, 0.44, [c, b, a], "Blechgrau", fern=False)
    La, Lc = math.dist(a, a2), math.dist(c2, c)
    h.dazu("giebelwand", (a, a2), [(0.0, 0.0), (math.dist(a, ra), 3.95), (math.dist(a, ra2), 3.87), (La, 0.0)], P, (), y=14.78, stein=P, kante=0.0)
    h.dazu("giebelwand", (c2, c), [(0.0, 0.0), (Lc - math.dist(c, rc2), 3.87), (Lc - math.dist(c, rc), 3.95), (Lc, 0.0)], P, (), y=14.78, stein=P, kante=0.0)
    print("REF", h.ref, [round(float(h.boden(*p) - h.ref), 2) for p in (a, b, c)])
    return dict(dach=D, giebelstoff=P, grate=False, kranz=False, saum=False, tuer=[(F, 13.4, 0.0)])


if __name__ == "__main__":
    V.lauf()
