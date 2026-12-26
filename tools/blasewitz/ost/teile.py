"""Gemeinsame Bauteile der Häuser an Tolkewitzer, Draeseke- und Maystraße, Aufsatz auf villa.py: tiefer liegende Traufe mit Mansarde darüber, Gauben mit Spitzhelm, Bogengauben, Fugen."""
import math
import os
import sys

from shapely import constrained_delaunay_triangles

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from villa import *  # noqa: E402,F401,F403
from villa import H_, LineString, Polygon, UP, Rahmen, Villa, flaeche, kiste, leiste, np, prisma, st, umlauf  # noqa: E402


def kreuz(a, b):
    return a[0] * b[1] - a[1] * b[0]


def nur(g, x, n=3, **k):
    """Achse, die nur im Geschoss g ein Fenster hat"""
    return e(x, je={i: ({} if i == g else {"art": "-"}) for i in range(n)}, **k)


def fenster(x, *je, **k):
    """Achse mit eigenen Angaben je Geschoss: ein Wörterbuch oder None (kein Fenster) je Geschoss von unten"""
    return e(x, je={i: ({"art": "-"} if w is None else w) for i, w in enumerate(je)}, **k)


def abheben(h, *nr, y=None, decke=None):
    """Dach und Giebelflächen des LoD2 von den Bauteilen nr nehmen, y: neue Traufe über dem Hausfuß, decke: Werkstoff einer flachen Abdeckung in dieser Höhe,
    damit neben dem neuen Dach (Risalite, Anbauten) keine offene Mauerkrone bleibt"""
    for i in nr:
        h.teile[i]["roof"], h.teile[i]["gables"] = [], []
        if y is not None:
            h.teile[i]["eave"] = y + h.ref - h.teile[i]["ref"]
        if decke:
            h.dazu("decke", [q[:2] for q in h.teile[i]["rings"][0]], h.teile[i]["eave"] + h.teile[i]["ref"] - h.ref - 0.03, decke)


def stueck(h, nr, *x):
    """Kante nr bei x Metern teilen, die folgenden Nummern rücken auf"""
    p, q = h.kanten[nr]
    P = [p] + [p + (q - p) * a / math.dist(p, q) for a in x] + [q]
    h.kanten[nr:nr + 1] = list(zip(P, P[1:]))


def rund(h, A, besch, tief, unten, teil=3.2, schlicht=None, kranz=True):
    """Wie h.rundum, doch die Kanten in unten enden an der Traufe tief, darüber steigt die Mansarde bis zum Dach des LoD2. Übrige Kanten reichen bis zur Traufe der Karte."""
    n, neu = len(h.kanten), dict(besch)
    for i in range(n):
        L = h.lang(i)
        w = neu.get(i, "auto")
        if w is None or w == "weg":
            continue
        if w == "auto":
            w = [e(x, **(schlicht or {})) for x in verteile(0.2, L - 0.2, max(1, round(L / teil)))] if L > 2.2 else []
        w = dict(w) if isinstance(w, dict) else {"achsen": w}
        if i in unten:
            w.setdefault("oben", tief)
        w.setdefault("steilbis", (0.0, L) if L > 1.2 else False)
        neu[i] = w
    h.rundum(A, neu)
    h.a.setdefault("mansarde", True)
    if kranz:
        zuege, l = [], sorted(unten)
        for i in l:
            if zuege and zuege[-1][-1] == i - 1:
                zuege[-1].append(i)
            else:
                zuege.append([i])
        if len(zuege) > 1 and zuege[0][0] == 0 and zuege[-1][-1] == n - 1:
            zuege[0] = zuege.pop() + zuege[0]
        for z in zuege:
            h.dazu("traufe_an", h.zug(z[0], z[-1]), tief, len(z) == n)
    lang = [h.lang(i) > 1.2 for i in range(n)]
    for i in unten:
        j = (i + 1) % n
        if not lang[i] and lang[i - 1] and lang[j] and (i - 1) % n in unten and j in unten:           # Rücksprung der Flucht: Wange zwischen den beiden Schrägen
            h.dazu("stufe", i, tief)
            continue
        for x, k, l in ((0.0, i - 1, i), (h.lang(i), i, j)):                                          # einspringende Ecke: Zwickel neben der Schräge
            (a, b), (c, d_) = h.kanten[k], h.kanten[l]
            if lang[i] and kreuz(b - a, d_ - c) > 0.3 * math.dist(a, b) * math.dist(c, d_):
                h.dazu("zwickel", i, x, tief)
    return tuple(unten)


def _traufe_an(self, s, zug, y, zu=False, vor_=0.42, hoch=0.5, stein=None, rinne=True):
    """Kranzgesims mit Rinne in der Höhe y über einem Linienzug"""
    stein, q = stein or self.fronten[0][2].get("stein", "Sandstein"), hoch / 0.62
    P = [self.lokal(p) for p in (zug[:-1] if zu else zug)]
    prof = [(0.0, y - 0.62 * q), (0.05, y - 0.60 * q), (0.05, y - 0.34 * q), (0.16, y - 0.26 * q), (vor_ - 0.05, y - 0.17 * q), (vor_, y - 0.04), (vor_, y), (0.0, y + 0.05), (-0.3, y + 0.12)]
    umlauf(self.netze[s], stein, P, prof if s < 2 else [prof[0], prof[5], prof[7]], st(0.5, 0.0, 0.9), offen=not zu)
    if s < 2 and rinne:
        umlauf(self.netze[s], "Rinne", P, [(vor_ - 0.02, y), (vor_ + 0.10, y + 0.02), (vor_ + 0.12, y + 0.12), (vor_ - 0.02, y + 0.12)], st(0.4, 0.0), offen=not zu)


def _wange(self, s, f, x, tief, y0, y1, vorn=None, stoff=None, steigung=2.7):
    """Seitenwand eines höheren Risalits hinter der Front f bei x, wo daneben die Mansarde zurückweicht. vorn: Traufe des Risalits, darüber folgt die Wand seiner eigenen Dachschräge"""
    p, q = self.f(f)
    R = Rahmen(self.lokal(p), q - p)
    k = [(0.0, y0), (tief, y0), (tief, y1)] + ([(0.0, y1)] if vorn is None else [((y1 - vorn) / steigung, y1), (0.0, vorn)])
    vz = 1 if x < math.dist(p, q) / 2 else -1                             # sichtbar von der Mansarde her, 2 cm vor einem Zwickel in derselben Ebene
    flaeche(self.netze[s], stoff or self.fronten[0][2]["reihen"][-1]["stoff"], [R.p(x + 0.02 * vz, y, t) for t, y in k], st(0.42, 0.0, 0.9), R.u * vz)


def _dachhoehe(self, w):
    """Höhe des LoD2-Dachs über einem Punkt in Spielkoordinaten, None: kein Dach"""
    aus = None
    for b in self.teile:
        D, dy = b["roof"] or [], b["ref"] - self.ref
        for i in range(0, len(D) - 8, 9):
            (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = D[i:i + 3], D[i + 3:i + 6], D[i + 6:i + 9]
            n = (z1 - z2) * (x0 - x2) + (x2 - x1) * (z0 - z2)
            if abs(n) < 1e-6:
                continue
            u, v_ = ((z1 - z2) * (w[0] - x2) + (x2 - x1) * (w[1] - z2)) / n, ((z2 - z0) * (w[0] - x2) + (x0 - x2) * (w[1] - z2)) / n
            if min(u, v_, 1 - u - v_) > -0.02:
                y = u * y0 + v_ * y1 + (1 - u - v_) * y2 + dy
                aus = y if aus is None else max(aus, y)
    return aus


def _treff(self, ort, ein, y):
    """Höhe über y, in der die Schräge ab der Traufe das Dach des LoD2 trifft"""
    steig = self.a.get("steigung", 2.7)
    for i in range(1, 60):
        t = i * 0.05
        d_ = _dachhoehe(self, np.asarray(ort) + ein * t)
        if d_ is not None and d_ <= y + steig * t:
            return steig * t
    return 0.6


def _ein(p, q):
    return np.array([(q - p)[1], -(q - p)[0]]) / math.dist(p, q)


def flaeche_(n, s, stoff, pts, farbe, aus):
    """Zwischenstück im Dach. Nah und mittel genügt eine Seite, die Werkstoffe zeigen beide. Die Fernstufe zeichnet nur Vorderseiten und bekommt daher zwei"""
    flaeche(n, stoff, pts, farbe, aus)
    if s == 2:
        flaeche(n, stoff, pts, farbe, -aus)


def _stufe_(self, s, i, y):
    """Wange am Rücksprung der Mansarde über der kurzen Kante i"""
    (a, b), (p, q), (c, d_) = self.kanten[i - 1], self.kanten[i], self.kanten[(i + 1) % len(self.kanten)]
    e1, e2, steig = _ein(a, b), _ein(c, d_), self.a.get("steigung", 2.7)
    k1, k2 = _treff(self, p + (a - b) / math.dist(a, b) * 0.1, e1, y), _treff(self, q + (d_ - c) / math.dist(c, d_) * 0.1, e2, y)
    k1 = k2 = min(k1, k2)
    P, Q, P2, Q2 = (self.lokal(w) for w in (p, q, p + e1 * k1 / steig, q + e2 * k2 / steig))
    aus = np.asarray(P, float) - np.asarray(self.lokal(p + _ein(p, q)), float)
    flaeche_(self.netze[s], s, self.a.get("mansardstoff", "Schiefer"), [np.array(w) for w in ((P[0], y, P[1]), (Q[0], y, Q[1]), (Q2[0], y + k2, Q2[1]), (P2[0], y + k1, P2[1]))], st(0.42, 1.0), np.array([aus[0], 0.0, aus[1]]))


def _zwickel(self, s, i, x, y):
    """Dreieck zwischen der Schräge der Front i und dem Dach daneben an einer einspringenden Ecke"""
    p, q = self.kanten[i]
    u, ein, steig = (q - p) / math.dist(p, q), _ein(p, q), self.a.get("steigung", 2.7)
    w, vz = p + u * x, (0.1 if x > 0 else -0.1)
    k, oben = _treff(self, w - u * vz, ein, y), _dachhoehe(self, w + u * vz + ein * 0.1)
    if oben is None or oben > y + k + 0.5:        # daneben kein Dach dieses Hauses oder ein höherer Teil mit eigener Wand
        return
    P, P2 = self.lokal(w), self.lokal(w + ein * k / steig)
    aus = np.asarray(self.lokal(w - u * vz), float) - np.asarray(P, float)
    flaeche_(self.netze[s], s, self.a.get("mansardstoff", "Schiefer"), [np.array(z) for z in ((P[0], y - 0.05, P[1]), (P2[0], y + k, P2[1]), (P[0], max(oben or 0.0, y + 0.1), P[1]))], st(0.42, 1.0), np.array([aus[0], 0.0, aus[1]]))


def _bogenkopf(self, s, f, x, y, r, t0=-0.12, t1=1.6, stoff=None, dach="Schiefer", stich=0.75):
    """Segmentgiebel über einer Gaube: halbrunde Stirn mit gebogenem Dach dahinter"""
    p, q = self.f(f)
    R, k = Rahmen(self.lokal(p), q - p), (10, 6, 4)[s]
    stoff = stoff or self.fronten[0][2].get("stein", "Sandstein")
    b = [(x + r * math.cos(math.pi * i / k), y + r * stich * math.sin(math.pi * i / k)) for i in range(k + 1)]
    prisma(self.netze[s], stoff, R, b, t0, t0 + 0.22)
    for (xa, ya), (xb, yb) in zip(b, b[1:]):
        flaeche(self.netze[s], dach, [R.p(xa, ya, t0 + 0.2), R.p(xb, yb, t0 + 0.2), R.p(xb, yb, t1), R.p(xa, ya, t1)], st(0.42, 1.0), UP * ((ya + yb) / 2 - y + 0.01) + R.u * ((xa + xb) / 2 - x))


def _kasten(self, s, f, x0, x1, t0, t1, y0, y1, stoff=None, farbe=None):
    """Quader hinter (t positiv) oder vor (t negativ) der Front f"""
    p, q = self.f(f)
    kiste(self.netze[s], stoff or self.fronten[0][2]["reihen"][-1]["stoff"], Rahmen(self.lokal(p), q - p), x0, x1, y0, y1, t0, t1, farbe or st(0.42, 0.0))


def _lunette(self, s, f, x, y, b, h, stoff="Klinkerrot", vor_=0.03):
    """Flaches Bogenfeld auf der Wand, etwa der Klinkerbogen über einem Fenster"""
    if s == 2:
        return
    p, q = self.f(f)
    k = 8 if s == 0 else 4
    prisma(self.netze[s], stoff, Rahmen(self.lokal(p), q - p), [(x + b / 2 * math.cos(math.pi * i / k), y + h * math.sin(math.pi * i / k)) for i in range(k + 1)], -vor_, 0.0)


def _klebdach(self, s, zug, y, aus=0.9, hoch=0.8, stoff=None, holz="Holzdunkel", zu=False):
    """Schmales Ziegeldach längs der Wand zwischen zwei Geschossen"""
    P, n = [self.lokal(p) for p in zug], self.netze[s]
    umlauf(n, stoff or self.a.get("dach", "Ziegeldach"), P, [(aus, y), (aus, y + 0.10), (0.0, y + hoch)], st(0.42, 1.0), offen=not zu)
    umlauf(n, holz, P, [(0.0, y - 0.22), (aus - 0.05, y - 0.02), (aus, y)], st(0.4, 0.0, 0.7), offen=not zu)
    if s < 2:
        umlauf(n, "Rinne", P, [(aus, y), (aus + 0.10, y + 0.02), (aus + 0.11, y + 0.12), (aus, y + 0.12)], st(0.4, 0.0), offen=not zu)


def _mansarddach(self, s, zug, y, hoch, einzug, first=0.0, stoff="Schiefer", oben=None):
    """Eigenes Mansarddach statt des LoD2 über einem ausspringenden Umriss: steile Fläche bis hoch über der Traufe y, darüber flaches Zelt der Höhe first"""
    n, P = self.netze[s], [np.asarray(self.lokal(p), float) for p in zug]
    umlauf(n, stoff, P, [(0.02, y), (-einzug * 0.55, y + hoch * 0.62), (-einzug, y + hoch)] if s < 2 else [(0.02, y), (-einzug, y + hoch)], st(0.42, 1.0))
    m = len(P)
    ein = [np.array([(P[(i + 1) % m] - P[i])[1], -(P[(i + 1) % m] - P[i])[0]]) / math.dist(P[i], P[(i + 1) % m]) for i in range(m)]
    I = [P[i] + (ein[i - 1] + ein[i]) / (1 + ein[i - 1] @ ein[i]) * einzug for i in range(m)]
    c = np.mean(I, axis=0)
    if not first:                                                         # ebenes Oberteil, auch über einem Winkel
        n.vieleck(oben or stoff, [np.array([a[0], y + hoch, a[1]]) for a in I], st(0.42, 1.0), None, UP, doppelt=True)
    for a, b in zip(I, I[1:] + I[:1]):
        if first:
            flaeche(n, oben or stoff, [np.array([a[0], y + hoch, a[1]]), np.array([b[0], y + hoch, b[1]]), np.array([c[0], y + hoch + first, c[1]])], st(0.42, 1.0), UP)
        if s == 0 and first < hoch:
            n.rohr("Schiefergrat" if stoff.startswith("Schiefer") else stoff, [np.array([a[0], y + hoch + 0.02, a[1]]), np.array([b[0], y + hoch + 0.02, b[1]])], 0.07, 5, enden=False)


def _aufbau(self, s, ecken, y0, y1, stoff, deckel="Dachbahn", innen=None):
    """Geschlossener Baukörper über einem Vieleck, etwa ein höherer Gebäudekopf hinter seinen Fronten. innen: nur die ersten Ecken bekommen Wände, den Rest zeichnen die Fronten"""
    P, n = [self.lokal(p) for p in ecken], self.netze[s]
    umlauf(n, stoff, P[:innen] if innen else P, [(0.0, y0), (0.0, y1)], st(0.42, 0.0), offen=bool(innen))
    n.vieleck(deckel, [np.array([a[0], y1, a[1]]) for a in P], st(0.42, 1.0), None, UP, doppelt=True)


def _decke(self, s, ecken, y, stoff="Dachbahn"):
    """Waagerechte Dachfläche über einem beliebigen, auch einspringenden Vieleck"""
    for d in constrained_delaunay_triangles(Polygon(ecken).buffer(0)).geoms:
        flaeche(self.netze[s], stoff, [np.array([a[0], y, a[1]]) for a in (self.lokal(p) for p in list(d.exterior.coords)[:3])], st(0.42, 1.0), UP)


Villa.decke = _decke


def schnitt(k, l):
    """Schnittpunkt zweier Kanten (p, q) in Spielkoordinaten"""
    (a, b), (c, d_) = [[np.asarray(w, float) for w in z] for z in (k, l)]
    return a + (b - a) * kreuz(c - a, d_ - c) / kreuz(b - a, d_ - c)


def _zwerchdach(self, s, f, kontur, tiefe, y=None, stoff=None, ueber=0.3, holz="Holzdunkel", brett=True):
    """Dachhaut hinter einem Giebel in dessen Umriss, mit kleinem Überstand und Windbrett (brett=False: nur die Dachhaut)"""
    p, q = self.f(f)
    R, n, y = Rahmen(self.lokal(p), q - p), self.netze[s], self.hoehe(p, q) if y is None else y
    k = [(a, y + h) for a, h in kontur]
    m = (k[0][0] + k[-1][0]) / 2
    for (xa, ya), (xb, yb) in zip(k, k[1:]):
        if abs(xb - xa) < 0.02:
            continue
        aus = np.array([-(yb - ya), xb - xa])
        aus = aus / np.linalg.norm(aus)
        flaeche(n, stoff or self.a.get("dach", "Schiefer"), [R.p(xa, ya + 0.12, -ueber), R.p(xb, yb + 0.12, -ueber), R.p(xb, yb + 0.12, tiefe), R.p(xa, ya + 0.12, tiefe)], st(0.42, 1.0), R.u * aus[0] + UP * aus[1])
        if not brett:
            continue
        flaeche(n, holz, [R.p(xa, ya, -ueber), R.p(xb, yb, -ueber), R.p(xb, yb, 0.1), R.p(xa, ya, 0.1)], st(0.4, 0.0, 0.7), -(R.u * aus[0] + UP * aus[1]))
        leiste(n, holz, R, (xa, ya + 0.02), (xb, yb + 0.02), 0.24, -ueber, 0.05, flach=s > 1, f=st(0.4, 0.0))


def _kehle(self, s, f, innen_, aussen, tief, y, stoff):
    """Schräge Dachuntersicht zwischen der Giebelkante innen_ an der Wand und der Dachkante aussen im Abstand tief davor, beide als Punktfolge gleicher Länge"""
    p, q = self.f(f)
    R, n = Rahmen(self.lokal(p), q - p), self.netze[s]
    for a, b, c, d_ in zip(innen_, innen_[1:], aussen[1:], aussen):
        n.vieleck(stoff, [R.p(a[0], y + a[1], 0.0), R.p(b[0], y + b[1], 0.0), R.p(c[0], y + c[1], -tief), R.p(d_[0], y + d_[1], -tief)], st(0.45, 0.0), doppelt=True)


def _walmdach(self, s, ecken, y, hoch, ueber=0.7, stoff=None, holz="Holzdunkel", dick=0.14):
    """Eigenes Walmdach über einem Rechteck (vier Punkte im Umlauf, von außen links nach rechts) mit Überstand, Untersicht und Rinne; First längs der längeren Seite"""
    n, P, stoff = self.netze[s], [np.asarray(self.lokal(p), float) for p in ecken], stoff or self.a.get("dach", "Schiefer")
    if math.dist(P[0], P[1]) < math.dist(P[1], P[2]):
        P = P[1:] + P[:1]
    B = math.dist(P[1], P[2]) / 2
    u, w = (P[1] - P[0]) / math.dist(P[0], P[1]), (P[2] - P[1]) / math.dist(P[1], P[2])
    neig = hoch / B
    f0, f1 = (P[0] + P[3]) / 2 + u * B, (P[1] + P[2]) / 2 - u * B
    A = [P[0] - u * ueber - w * ueber, P[1] + u * ueber - w * ueber, P[2] + u * ueber + w * ueber, P[3] - u * ueber + w * ueber]
    yt = y - ueber * neig
    K = lambda p, h: np.array([p[0], h, p[1]])  # noqa: E731
    for l in ((A[0], A[1], f1, f0), (A[1], A[2], f1), (A[2], A[3], f0, f1), (A[3], A[0], f0)):
        flaeche(n, stoff, [K(p, yt + dick if i < 2 else y + hoch + dick) for i, p in enumerate(l)], st(0.42, 1.0), UP)
    for a, b, c, d_ in zip(A, A[1:] + A[:1], P[1:] + P[:1], P):
        flaeche(n, holz, [K(a, yt), K(b, yt), K(c, y), K(d_, y)], st(0.4, 0.0, 0.7), -UP)
    umlauf(n, holz, A, [(0.0, yt - 0.10), (0.02, yt + dick)], st(0.4, 0.0))
    if s < 2:
        umlauf(n, "Rinne", A, [(0.0, yt + 0.02), (0.10, yt + 0.03), (0.12, yt + 0.13), (0.0, yt + 0.13)], st(0.4, 0.0))
        for a, b in ((A[0], f0), (A[3], f0), (A[1], f1), (A[2], f1), (f0, f1)):
            if math.dist(a, b) > 0.3:
                n.rohr("Schiefergrat" if stoff.startswith("Schiefer") else stoff, [K(a, yt + dick if a is not f0 else y + hoch + dick), K(b, y + hoch + dick)], 0.09, 6 if s == 0 else 4, enden=False, farbe=st(0.45, 0.0))


def _zeltdach(self, s, ecken, ort, y, hoch, stoff=None, holz="Holzdunkel", zu=True):
    """Zeltdach: Dreiecke von den Traufpunkten ecken zur gemeinsamen Spitze über ort, mit Untersicht und Rinne. zu=False: offener Zug, etwa über einem Erker"""
    n, stoff = self.netze[s], stoff or self.a.get("dach", "Schiefer")
    P, c = [np.asarray(self.lokal(p), float) for p in ecken], np.asarray(self.lokal(ort), float)
    K = lambda p, h: np.array([p[0], h, p[1]])  # noqa: E731
    for a, b in list(zip(P, P[1:] + P[:1]))[:len(P) if zu else -1]:
        flaeche(n, stoff, [K(a, y + 0.12), K(b, y + 0.12), K(c, y + hoch)], st(0.42, 1.0), UP)
        flaeche(n, holz, [K(a, y), K(b, y), K(c, y)], st(0.4, 0.0, 0.7), -UP)
    umlauf(n, holz, P, [(0.0, y - 0.04), (0.02, y + 0.12)], st(0.4, 0.0), offen=not zu)
    if s < 2:
        umlauf(n, "Rinne", P, [(0.0, y), (0.10, y + 0.01), (0.12, y + 0.11), (0.0, y + 0.11)], st(0.4, 0.0), offen=not zu)
        for p in P:
            n.rohr("Schiefergrat" if stoff.startswith("Schiefer") else stoff, [K(p, y + 0.12), K(c, y + hoch)], 0.09, 6 if s == 0 else 4, enden=False, farbe=st(0.45, 0.0))


def _fernwand(self, s, zug, y0, y1, stoff):
    """Brüstung in der Fernstufe: nur eine dünne Fläche von beiden Seiten. Nah und mittel zeichnet sie die Brüstung selbst (fern=False)"""
    if s == 2:
        P, n = [self.lokal(p) for p in zug], self.netze[s]
        for a, b in zip(P, P[1:]):
            n.vieleck(stoff, [np.array([a[0], y0, a[1]]), np.array([b[0], y0, b[1]]), np.array([b[0], y1, b[1]]), np.array([a[0], y1, a[1]])], st(0.45, 0.0), doppelt=True)


def _spitzreihe(self, s, f, x0, x1, n_, y0, y1, stoff=None, glas="Glatt#33383c", spitze=0.35, steg=0.16, boden=None, t=0.0):
    """Reihe schmaler, oben spitz geschlossener Öffnungen zwischen Stegen. y1: feste Höhe oder Funktion von x (Höhe der Spitze)"""
    p, q = self.f(f)
    R, n, stoff = Rahmen(self.lokal(p), q - p), self.netze[s], stoff or self.fronten[0][2]["reihen"][-1]["stoff"]
    hoch, w = y1 if callable(y1) else (lambda x: y1), (x1 - x0) / n_
    if s == 2:
        n.vieleck(glas, [R.p(x0, y0, -0.03 + t), R.p(x1, y0, -0.03 + t), R.p(x1, hoch(x1) - 0.2, -0.03 + t), R.p((x0 + x1) / 2, hoch((x0 + x1) / 2) - 0.2, -0.03 + t), R.p(x0, hoch(x0) - 0.2, -0.03 + t)], st(0.3, 0.0))
        return
    for i in range(n_):
        a, b = x0 + w * i + steg / 2, x0 + w * (i + 1) - steg / 2
        m = (a + b) / 2
        o = hoch(m)
        n.vieleck(glas, [R.p(a, y0, -0.012 + t), R.p(b, y0, -0.012 + t), R.p(b, o - spitze, -0.012 + t), R.p(m, o, -0.012 + t), R.p(a, o - spitze, -0.012 + t)], st(0.3, 0.0))
        for u, v_ in ((a, m), (b, m)):
            leiste(n, stoff, R, (u, o - spitze), (v_, o), 0.09, -0.10 + t, 0.0, flach=s > 0, f=st(0.45, 0.0))
    for i in range(n_ + 1):
        x = x0 + w * i
        kiste(n, stoff, R, x - steg / 2, x + steg / 2, y0, min(hoch(max(x0, x - w / 2)), hoch(min(x1, x + w / 2))) - spitze + 0.05, -0.10 + t, 0.0, st(0.45, 0.0))
    kiste(n, boden or stoff, R, x0 - 0.15, x1 + 0.15, y0 - 0.16, y0, -0.16 + t, 0.0, st(0.45, 0.0))


def _tonne(self, s, f, x0, x1, y, hoch, t0, t1, stoff="Dachbahn", ueber=0.0, teile=20, stirn=None, hinten=None):
    """Flaches Tonnendach quer zur Front f, von t0 bis t1 dahinter. hinten: Nummer der Rückwand, an der es endet, wenn diese schräg steht oder kürzer ist. stirn: Stoff der Segmentflächen an beiden Enden"""
    p, q = self.f(f)
    R, n, k = Rahmen(self.lokal(p), q - p), self.netze[s], teile if s < 2 else max(6, teile // 3)
    B, m = (x1 - x0) / 2, (x0 + x1) / 2
    r = (B * B + hoch * hoch) / (2 * hoch)
    w = math.asin(B / r)
    K = [(m + r * math.sin(a), y + hoch - r + r * math.cos(a), a) for a in np.linspace(-w, w, k + 1)]
    ende = lambda x, y: R.p(x, y, t1 + ueber)  # noqa: E731
    if hinten is not None:
        v, w_ = (np.asarray(self.lokal(o), float) for o in self.f(hinten))
        ende = lambda x, y: np.array([*(w_ + (v - w_) * (x - x0) / (x1 - x0)), y])[[0, 2, 1]]  # noqa: E731
    for (xa, ya, a), (xb, yb, b) in zip(K, K[1:]):
        flaeche(n, stoff, [R.p(xa, ya, t0 - ueber), R.p(xb, yb, t0 - ueber), ende(xb, yb), ende(xa, ya)], st(0.45, 1.0), R.u * math.sin((a + b) / 2) + UP * math.cos((a + b) / 2))
    if stirn:
        for t in (t0, t1):
            n.vieleck(stirn, [R.p(xa, ya, t) for xa, ya, _ in K], st(0.42, 0.0), doppelt=True)
    return K


def _oberlicht(self, s, f, x0, x1, y, hoch, t0, t1, glas="Glatt#a9b1b2", gitter="Glatt#d2d1cb"):
    """Gewölbtes Oberlicht auf einem Tonnendach mit Rautengitter und flachem Lüfter"""
    K = self.tonne(s, f, x0, x1, y, hoch, t0, t1, glas, teile=12, stirn=glas)
    p, q = self.f(f)
    R, n, m = Rahmen(self.lokal(p), q - p), self.netze[s], (x0 + x1) / 2
    kiste(n, "Stein#8f897b", R, m - 1.0, m + 1.0, y + hoch - 0.1, y + hoch + 0.55, (t0 + t1) / 2 - 0.7, (t0 + t1) / 2 + 0.7, st(0.45, 0.0))
    if s < 2:
        kiste(n, "Rinne", R, m - 1.25, m + 1.25, y + hoch + 0.55, y + hoch + 0.65, (t0 + t1) / 2 - 0.95, (t0 + t1) / 2 + 0.95, st(0.45, 1.0))
        for t in (t0, t1):
            for (xa, ya, _), (xb, yb, _) in zip(K, K[1:]):
                n.rohr(gitter, [R.p(xa, ya + 0.02, t), R.p(xb, yb + 0.02, t)], 0.09, 4, enden=False)
    if s == 0:
        z = 7
        for i in range(-z, len(K) - 1):                                   # beide Richtungen der Rauten
            for vz in (1, -1):
                zug = []
                for j in range(z + 1):
                    if 0 <= i + j < len(K):
                        xa, ya, _ = K[i + j]
                        t = t0 + (t1 - t0) * j / z
                        zug.append(R.p(xa, ya + 0.05, t if vz > 0 else t0 + t1 - t))
                if len(zug) > 1:
                    n.rohr(gitter, zug, 0.035, 3, enden=False)


def _rueckgiebel(self, s, f, kontur, y, t, stoff, vorn=False):
    """Schlichte Giebelfläche im Abstand t hinter der Front f, die Rückseite eines durchgehenden Satteldachs. vorn: sichtbar von der Front her"""
    p, q = self.f(f)
    R = Rahmen(self.lokal(p), q - p)
    flaeche(self.netze[s], stoff, [R.p(x, y + h, t) for x, h in kontur], st(0.42, 0.0), R.a if vorn else -R.a)


for _n, _f in dict(aufbau=_aufbau, kehle=_kehle, oberlicht=_oberlicht, rueckgiebel=_rueckgiebel, spitzreihe=_spitzreihe, tonne=_tonne, walmdach=_walmdach, kasten=_kasten, lunette=_lunette, klebdach=_klebdach, mansarddach=_mansarddach, zwerchdach=_zwerchdach).items():
    setattr(Villa, _n, _f)
Villa.traufe_an, Villa.wange, Villa.stufe, Villa.zwickel, Villa.bogenkopf = _traufe_an, _wange, _stufe_, _zwickel, _bogenkopf


# ---------------------------------------------------------------------- sparsamere Mittel- und Fernstufe
_ecken, _band, _giebel, _helm, _arkade = Villa.eckquader, Villa.baenderung, Villa.giebelwand, Villa.helm, Villa.arkade
_gaube = Villa.dachgaube


def _eckquader(self, s, nr=None, stoff=None, hoch=0.38, lang=0.52, kurz=0.32, y0=None, **k):
    """Ab der Mittelstufe liegen die Quader als Flächen auf der Wand"""
    if s == 0:
        return _ecken(self, s, nr, stoff, hoch, lang, kurz, y0=y0, **k)
    n, A = len(self.kanten), self.fronten[0][2]
    for i in range(n) if nr is None else nr:
        (a, b), (c, d_) = self.kanten[i - 1], self.kanten[i % n]
        if nr is None and (math.dist(a, b) < 1.4 or math.dist(c, d_) < 1.4 or kreuz(b - a, d_ - c) > -0.3 * math.dist(a, b) * math.dist(c, d_)):
            continue
        u, top = A.get("sockel", 0.9) if y0 is None else y0, min(self.hoehe(a, b), self.hoehe(c, d_)) - 0.5
        R1, R2, L = Rahmen(self.lokal(a), b - a), Rahmen(self.lokal(c), d_ - c), math.dist(a, b)
        m = max(1, round((top - u) / hoch)) if s == 1 else 1
        for j in range(m):
            y, o = u + (top - u) * j / m, u + (top - u) * (j + 1) / m
            x1, x2 = ((lang, kurz) if j % 2 == 0 else (kurz, lang)) if s == 1 else ((lang + kurz) / 2,) * 2
            for R, xa, xb in ((R1, L - x1, L + 0.03), (R2, -0.03, x2)):
                self.netze[s].vieleck(stoff or A.get("stein", "Sandstein"), [R.p(*w, -0.03) for w in ((xa, y), (xb, y), (xb, o), (xa, o))], st(0.45, 0.0), None, R.a)


def _baenderung(self, s, f, y0, y1, n, hoch=0.12, *a, **k):
    if s == 0 or hoch > 0.05:                     # Fugen nur aus der Nähe
        _band(self, s, f, y0, y1, n, hoch, *a, **k)


def _giebelwand(self, s, f, kontur, stoff=None, loecher=(), **k):
    if s and len(kontur) > 7:
        kontur = [tuple(p) for p in LineString(kontur).simplify((0, 0.05, 0.4)[s]).coords]
    if s == 2:
        loecher = [w for w in loecher if len(w) < 5 or w[4] != "auge"]
    _giebel(self, s, f, kontur, stoff, loecher, **k)


def _turmhelm(self, s, ort, y, profil, seiten=8, drehung=0.0, stoff="Schiefer", grat=True, spitze=0.0):
    if s == 2:
        i = max(range(1, len(profil) - 1), key=lambda i: profil[i][0] * profil[i][1]) if len(profil) > 2 else 0
        profil, spitze = [profil[0]] + ([profil[i]] if i else []) + [profil[-1]], 0.0
    _helm(self, s, ort, y, profil, seiten, drehung, stoff, grat, spitze)


def _dachgaube(self, s, f, x, y, **k):
    if s < 2 or k.get("b", 1.25) >= 0.7:          # Zwerggauben entfallen in der Fernstufe
        _gaube(self, s, f, x, y, **k)


def _altan(self, s, f, x0, x1, y0, y1, tiefe=2.0, n=3, bogen_=True, *a, **k):
    _arkade(self, s, f, x0, x1, y0, y1, tiefe, n if s < 2 else max(1, n - 1), bogen_ and s < 2, *a, **({**k, "brust": None} if s == 2 else k))


_laube_ = Villa.laube


def _laube(self, s, f, x0, x1, y, tiefe=1.4, hoch=2.6, felder=3, brust="docken", *a, **k):
    _laube_(self, s, f, x0, x1, y, tiefe, hoch, felder if s < 2 else 1, brust if s < 2 or brust == "kreuz" else None, *a, **k)


Villa.laube = _laube
_bruestung = Villa._brust


def _brust(self, s, a, b, art, stoff, *w, **k):
    """In der Fernstufe geschlossene Brüstung statt einzelner Docken"""
    _bruestung(self, s, a, b, "mauer" if s == 2 and art in ("steindocken", "docken", "brett") else art, stoff, *w, **k)


Villa._brust = _brust


def _gekappt(P, schnitte):
    """Wie in haus.py, doch bleiben Dachflächen ganz, die eine begrenzte Ebene in ihrem Streifen nicht erreichen"""
    teile = [P]
    for m, d_, o, u, _, _, _, bis in schnitte:
        neu = []
        for Q in teile:
            if not bis:
                neu.append(H_.kappen(Q, [(m, d_)]))
                continue
            a, b = u @ o + bis[0], u @ o + bis[1]
            drin = H_.kappen(Q, [(-u, -a), (u, b)])
            if not drin or max(m @ w for w in drin) < d_ + 1e-3:
                neu.append(Q)
            else:
                neu += [H_.kappen(Q, [(u, a)]), H_.kappen(Q, [(-u, -b)]), H_.kappen(drin, [(m, d_)])]
        teile = [q for q in neu if q]
    return teile


def _grate(self, s):
    """Gratziegel wie in villa.py, gekürzt an den Ebenen der Mansarde"""
    if s == 2 or self.a.get("grate") is False:
        return
    K, E = {}, self.steil()
    for j, b in enumerate(self.teile):
        D, dy = b["roof"] or [], b["ref"] - self.ref
        for i in range(0, len(D) - 8, 9):
            P = [np.array([D[i + k] - self.ort[0], D[i + k + 1] + dy, D[i + k + 2] - self.ort[1]]) for k in (0, 3, 6)]
            nn = np.cross(P[1] - P[0], P[2] - P[0])
            if np.linalg.norm(nn) < 1e-6:
                continue
            nn = nn / np.linalg.norm(nn) * (1 if nn[1] >= 0 else -1)
            for x, y in ((0, 1), (1, 2), (2, 0)):
                K.setdefault(tuple(sorted((tuple(np.round(P[x], 2)), tuple(np.round(P[y], 2))))), []).append((nn, P[3 - x - y], j))
    stoff = "Schiefergrat" if self.a.get("dach", "Schiefer").startswith("Schiefer") else self.a["dach"]
    for (a, c), l in K.items():
        if len(l) != 2 or l[0][0] @ l[1][0] > 0.97 or l[0][0] @ (l[1][1] - np.array(a)) > -0.02:
            continue
        a, c = np.array(a), np.array(c)
        w = [(0.0, 1.0)]
        for m, d_, o, u, _, _, teile, bis in E:
            if teile is not None and l[0][2] not in teile:
                continue
            t0, t1 = 0.0, 1.0                     # Abschnitt der Kante, der über der Ebene und in ihrem Streifen liegt
            for nv, g in [(-m, -d_)] + ([(-u, -(u @ o + bis[0])), (u, u @ o + bis[1])] if bis else []):
                p, q = nv @ a - g, nv @ c - g
                if p > 0 and q > 0:
                    t0, t1 = 1.0, 0.0
                elif p > 0:
                    t0 = max(t0, p / (p - q))
                elif q > 0:
                    t1 = min(t1, p / (p - q))
            if t1 > t0:
                w = [z for x, y in w for z in ((x, min(y, t0)), (max(x, t1), y)) if z[1] - z[0] > 1e-3]
        for x, y in w:
            if math.dist(a, c) * (y - x) > 0.5:
                self.netze[s].rohr(stoff, [a + (c - a) * x + UP * 0.02, a + (c - a) * y + UP * 0.02], 0.09, 6 if s == 0 else 4, enden=False, farbe=st(0.45, 0.0))


Villa.eckquader, Villa.baenderung, Villa.giebelwand, Villa.helm, Villa.arkade, Villa._gekappt, Villa.grate = _eckquader, _baenderung, _giebelwand, _turmhelm, _altan, staticmethod(_gekappt), _grate
Villa.dachgaube = _dachgaube


def fugen(h, f, y0, y1, stoff, frei=(), teil=0.36):
    """Waagerechte Fugen im Quaderputz"""
    h.dazu("baenderung", f, y0, y1, max(1, round((y1 - y0) / teil)), 0.03, stoff, 0.006, frei)


def spitz(h, f, ort, y, profil, stoff=None, spitze=0.0, seiten=4):
    """Helm, dessen Flächen nach der Front f stehen"""
    h.dazu("helm", ort, y, profil, seiten, 90.0 - h.azimut(*h.f(f)), stoff or h.a.get("dach", "Schiefer"), spitze=spitze)


def spitzgaube(h, f, x, y, b=1.7, hh=1.35, doppel=True, t=0.0, hoch=1.9, dach="Schiefer", **k):
    """Stehende Gaube mit geschweiftem Spitzhelm"""
    h.dazu("dachgaube", f, x, y, b=b, h=hh, t=t, giebel=False, gesims=True, doppel=doppel, tief=2.2, **k)
    w = b / 2 + 0.2
    spitz(h, f, h.bei(f, x, t + w * 0.75), y + hh + 0.2, [(w * 1.2, 0.0), (w * 0.94, hoch * 0.07), (w * 0.62, hoch * 0.30), (w * 0.34, hoch * 0.56), (w * 0.14, hoch * 0.80), (0.03, hoch)], dach, 0.6)


def laeden(h, f, achsen, y0, y1, b=1.05, stoff="Fenstertuerkis", breit=0.52):
    """Offene Klappläden beiderseits der Fenster"""
    h.dazu("steinfeld", f, [w for x in achsen for w in ((x - b / 2 - 0.2 - breit, x - b / 2 - 0.2, y0, y1), (x + b / 2 + 0.2, x + b / 2 + 0.2 + breit, y0, y1))], stoff, 0.055)


def ring(h, *nr):
    """Ecken eines vereinfachten Umrisses aus den Fluchten der Kanten nr"""
    return [schnitt(h.kanten[a], h.kanten[b]) for a, b in zip(nr[-1:] + nr[:-1], nr)]


def innen(P, t):
    """Vieleck um t nach innen versetzt, Umlauf wie bei ring()"""
    P = [np.asarray(p, float) for p in P]
    m = len(P)
    e_ = [np.array([-(P[(i + 1) % m] - P[i])[1], (P[(i + 1) % m] - P[i])[0]]) / math.dist(P[i], P[(i + 1) % m]) for i in range(m)]
    c = np.mean(P, axis=0)
    if (c - P[0]) @ e_[0] < 0:
        e_ = [-w for w in e_]
    return [P[i] + (e_[i - 1] + e_[i]) / (1 + e_[i - 1] @ e_[i]) * t for i in range(m)]


def block(h, f, x0, x1, tief):
    """Ecken eines Rechtecks hinter der Front f: vorn links, vorn rechts, hinten rechts, hinten links"""
    return [h._pkt(f, x0, 0.0), h._pkt(f, x1, 0.0), h._pkt(f, x1, tief), h._pkt(f, x0, tief)]


def risalit(h, f, x0, x1, tief, y0, y1, stoff, deckel="Dachbahn"):
    """Wangen und Rückwand eines höheren Vorbaus, die Front selbst zeichnet h.rundum"""
    p = block(h, f, x0, x1, tief)
    h.dazu("aufbau", [p[1], p[2], p[3], p[0]], y0, y1, stoff, deckel, innen=4)
    return p


def _untersicht(self, s, ecken, y, stoff):
    """Waagerechte Fläche nach unten, etwa unter einem auskragenden Flachdach"""
    flaeche(self.netze[s], stoff, [np.array([a[0], y, a[1]]) for a in (self.lokal(p) for p in ecken)], st(0.42, 0.0, 0.7), -UP)


Villa.zeltdach, Villa.fernwand = _zeltdach, _fernwand
Villa.untersicht = _untersicht


def qsteine(h, f, x, y0, y1, stoff=None, b=0.55, hoch=0.34, abst=0.74):
    """Einzelne Quader in Abständen übereinander, breit und schmal im Wechsel"""
    n = max(1, int((y1 - y0) / abst))
    h.dazu("steinfeld", f, [(x - w / 2, x + w / 2, y0 + i * abst, y0 + i * abst + hoch) for i in range(n) for w in (b if i % 2 else b * 0.62,)], stoff, 0.05, fern=False)


def bogen(m, b, hoch):
    """Flacher, gebrochener Bogengiebel"""
    return [(m - b, 0.0), (m - b * 0.62, hoch * 0.72), (m - b * 0.25, hoch * 0.97), (m, hoch), (m + b * 0.25, hoch * 0.97), (m + b * 0.62, hoch * 0.72), (m + b, 0.0)]


def mansarde(h, nr, y, hoch, einzug, first=0.6, stoff=None, oben=None):
    """Ganzes Haus bis zur Traufe y, darüber ein eigenes Mansarddach über den Fluchten nr"""
    abheben(h, *range(len(h.teile)), y=y)
    h.dazu("mansarddach", ring(h, *nr), y, hoch, einzug, first, stoff or h.a.get("dach", "Schiefer"), oben)


_front_ganz = Villa._front


def _front_schwebend(self, s, p, q, a, nr):
    """Fronten, die erst hoch über dem Boden beginnen (Gauben, Turmgeschosse, Vorbauten), enden dort. Sonst steht ihre Sockelwand bis zum Boden im Haus und verdeckt die Scheiben der Front davor"""
    if a.get("sockel", 0.0) < 3.0:
        return _front_ganz(self, s, p, q, a, nr)
    self.grund = lambda *_: a["sockel"] - 0.25 + 0.5
    try:
        _front_ganz(self, s, p, q, a, nr)
    finally:
        del self.grund


Villa._front = _front_schwebend

_bauen = Villa.bauen


def _glatt(self):
    """Kleine Absätze, die der vereinfachte Umriss glättet, bekommen keine Wand, sonst bleibt dort ein Streifen stehen"""
    for b in self.teile:
        r = [np.array(w[:2]) for w in b["rings"][0]]
        self.ohne += [(p, q) for p, q in zip(r, r[1:] + r[:1]) if 0.05 < math.dist(p, q) < 0.6 and not self._auf_front(p, q)]
    return _bauen(self)


Villa.bauen = _glatt


# ---------------------------------------------------------------------- Gartenbauten aus Holz
def _flaechig(self, s, f, vielecke, stoff, t=0.0, nur_=2):
    """Dünne, von beiden Seiten sichtbare Flächen in der Ebene t hinter der Front f, jede als Punktfolge (x, y). nur_: letzte Stufe, in der sie gezeichnet werden"""
    if s <= nur_:
        p, q = self.f(f)
        R = Rahmen(self.lokal(p), q - p)
        for P in vielecke:
            self.netze[s].vieleck(stoff, [R.p(x, y, t) for x, y in P], st(0.42, 0.0), None, R.a, doppelt=True)


def lattenwerk(x0, x1, y0, y1, teil, breit):
    """Lattengitter aus schrägen Stäben über dem Rechteck, als Vielecke für flaechig"""
    aus, feld = [], Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    for r in (1, -1):
        for i in range(int((x1 - x0 + (y1 - y0) / 1.6) / teil) + 2):
            a = (x0 if r > 0 else x1) + r * (i * teil - (y1 - y0) / 1.6)
            g = LineString([(a, y0), (a + r * (y1 - y0) / 1.6, y1)]).buffer(breit / 2, cap_style=3).intersection(feld)
            if g.area > 0.002 and g.geom_type == "Polygon":
                aus.append(list(g.exterior.coords)[:-1])
    return aus


def _rahmendach(self, s, unten, oben, y0, y1, stoff, holz, dick=0.1):
    """Dachstumpf zwischen zwei Ringen gleicher Eckenzahl mit Untersicht und Traufbrett"""
    n, P, Q = self.netze[s], [self.lokal(p) for p in unten], [self.lokal(p) for p in oben]
    K = lambda p, h: np.array([p[0], h, p[1]])  # noqa: E731
    for a, b, c, d_ in zip(P, P[1:] + P[:1], Q[1:] + Q[:1], Q):
        for D in ([K(a, y0 + dick), K(b, y0 + dick), K(c, y1)], [K(a, y0 + dick), K(c, y1), K(d_, y1)]):
            flaeche(n, stoff, D, st(0.42, 1.0), UP)
    umlauf(n, holz, P, [(0.0, y0), (0.015, y0 + dick)], st(0.4, 0.0))
    n.vieleck(holz, [K(p, y0 + 0.02) for p in P], st(0.4, 0.0, 0.7), None, -UP, doppelt=True)


def _fest(self, s, ecken, y0, y1):
    """Unsichtbarer Körper zum Anstoßen für Bauten neben dem Haus"""
    if s == 0:
        P = [self.lokal(p) for p in ecken]
        for a, b in zip(P, P[1:] + P[:1]):
            self.kollision.vieleck("Putz", [np.array([w[0], y, w[1]]) for w, y in ((a, y0), (b, y0), (b, y1), (a, y1))], doppelt=True)


def _flaechig_ab(self, s, f, vielecke, stoff, t=0.0, ab=1):
    """Wie flaechig, aber erst ab der Stufe ab, etwa ein geschlossenes Brett anstelle der Löcher"""
    if s >= ab:
        _flaechig(self, s, f, vielecke, stoff, t)


def _dachunter(self, s, f, kontur, t0, t1, y, stoff):
    """Untersicht eines Giebeldachs in seiner ganzen Tiefe"""
    p, q = self.f(f)
    R = Rahmen(self.lokal(p), q - p)
    for (xa, ya), (xb, yb) in zip(kontur, kontur[1:]):
        self.netze[s].vieleck(stoff, [R.p(xa, y + ya + 0.05, t0), R.p(xb, y + yb + 0.05, t0), R.p(xb, y + yb + 0.05, t1), R.p(xa, y + ya + 0.05, t1)], st(0.4, 0.0, 0.7), None, -UP, doppelt=True)


Villa.flaechig, Villa.flaechig_ab, Villa.rahmendach, Villa.fest, Villa.dachunter = _flaechig, _flaechig_ab, _rahmendach, _fest, _dachunter


# ---------------------------------------------------------------------- Dächer aus eigenen Platten, schlichte Häuser des 20. Jahrhunderts
def _dachplatte(self, s, f, x0, x1, a, b, stoff=None, holz="Holzdunkel", dick=0.16, rinne=False, ort=(True, True)):
    """Ebene Dachfläche als Platte: x0 bis x1 längs der Front f, a und b = (Tiefe hinter der Front, Höhe der Unterseite), a die Traufe, b die Firstseite. ort: Ortgang links, rechts mit Ziegelkante"""
    n, (p, q), stoff = self.netze[s], self.f(f), stoff or self.a.get("dach", "Ziegeldach")
    R = Rahmen(self.lokal(p), q - p)
    K = lambda x, w, o=0.0: R.p(x, w[1] + o, w[0])  # noqa: E731
    flaeche(n, stoff, [K(x0, a, dick), K(x1, a, dick), K(x1, b, dick), K(x0, b, dick)], st(0.42, 1.0), UP)
    flaeche(n, holz, [K(x0, a), K(x1, a), K(x1, b), K(x0, b)], st(0.4, 0.0, 0.7), -UP)
    vorn = R.a if a[0] < b[0] else -R.a
    flaeche(n, holz, [K(x0, a), K(x1, a), K(x1, a, dick), K(x0, a, dick)], st(0.4, 0.0), vorn)
    for x, vz, an in ((x0, -1, ort[0]), (x1, 1, ort[1])):
        if not an:
            continue
        flaeche(n, stoff, [K(x, a, 0.02), K(x, b, 0.02), K(x, b, dick), K(x, a, dick)], st(0.42, 0.0), R.u * vz)
        if s == 0:                                                        # Ortgangziegel greifen über die Kante
            flaeche(n, stoff, [K(x + 0.03 * vz, a, -0.02), K(x + 0.03 * vz, b, -0.02), K(x + 0.03 * vz, b, dick + 0.03), K(x + 0.03 * vz, a, dick + 0.03)], st(0.42, 0.0), R.u * vz)
            flaeche(n, stoff, [K(x + 0.03 * vz, a, dick + 0.03), K(x + 0.03 * vz, b, dick + 0.03), K(x - 0.14 * vz, b, dick + 0.03), K(x - 0.14 * vz, a, dick + 0.03)], st(0.42, 0.0), UP)
            flaeche(n, stoff, [K(x - 0.14 * vz, a, dick), K(x - 0.14 * vz, b, dick), K(x - 0.14 * vz, b, dick + 0.03), K(x - 0.14 * vz, a, dick + 0.03)], st(0.42, 0.0), R.u * -vz)
    if rinne and s < 2:
        z = a[0] + (-0.07 if a[0] < b[0] else 0.07)
        n.rohr("Rinne", [R.p(x0 + 0.05, a[1] + dick - 0.05, z), R.p(x1 - 0.05, a[1] + dick - 0.05, z)], 0.065, 8 if s == 0 else 5, enden=True, farbe=st(0.4, 0.0))


def _firstziegel(self, s, f, x0, x1, t, y, stoff=None, r=0.11):
    if s < 2:
        p, q = self.f(f)
        R = Rahmen(self.lokal(p), q - p)
        self.netze[s].rohr(stoff or self.a.get("dach", "Ziegeldach"), [R.p(x0, y, t), R.p(x1, y, t)], r, 8 if s == 0 else 5, enden=True, farbe=st(0.45, 0.0))


def _dachluke(self, s, f, x, b, unten, oben, rahmen="Fensterdunkel"):
    """Liegendes Dachfenster: unten und oben = (Tiefe, Höhe der Dachhaut) der Unter- und Oberkante"""
    if s == 2:
        return
    n, (p, q) = self.netze[s], self.f(f)
    R, U, O = Rahmen(self.lokal(p), q - p), np.array(unten, float), np.array(oben, float)
    L = math.dist(U, O)
    e_ = (O - U) / L
    m = np.array([-e_[1], e_[0]]) * (1 if e_[0] > 0 else -1)              # senkrecht aus dem Dach heraus: (Tiefe, Höhe)
    P = lambda u, w, h: R.p(x + u, *((U + e_ * w + m * h)[::-1]))  # noqa: E731
    v_, r = b / 2, 0.09
    for u0, u1, w0, w1 in ((-v_, -v_ + r, 0, L), (v_ - r, v_, 0, L), (-v_, v_, 0, r), (-v_, v_, L - r * 1.6, L)):
        K = [P(u0, w0, 0.09), P(u1, w0, 0.09), P(u1, w1, 0.09), P(u0, w1, 0.09)]
        N = [P(u0, w0, -0.02), P(u1, w0, -0.02), P(u1, w1, -0.02), P(u0, w1, -0.02)]
        flaeche(n, rahmen, K, st(0.45, 0.0), UP)
        mitte = sum(N) / 4
        for i in range(4):
            j = (i + 1) % 4
            flaeche(n, rahmen, [N[i], N[j], K[j], K[i]], st(0.4, 0.0), (N[i] + N[j]) / 2 - mitte)
    flaeche(n, "GlasHaus", [P(-v_ + r, r, 0.055), P(v_ - r, r, 0.055), P(v_ - r, L - r, 0.055), P(-v_ + r, L - r, 0.055)], (1.0, 0.0, 0.35, 0.15), UP)


def _blechhaube(self, s, ort, y, b, l, hoch, f=0, stoff="Blech", frei=0.28):
    """Gewölbte Abdeckhaube aus Blech auf vier Stützen über einem Schornstein. b quer, l längs der Front f, frei: Höhe der Stützen"""
    n, c, u = self.netze[s], self.lokal(ort), self._u(f)
    U, Q, C = np.array([u[0], 0, u[1]]), np.array([-u[1], 0, u[0]]), np.array([c[0], y, c[1]])
    k = (8, 4, 2)[s]
    B = [(-l / 2 * math.cos(math.pi * i / k), frei + hoch * math.sin(math.pi * i / k)) for i in range(k + 1)]
    for (a, ya), (d_, yb) in zip(B, B[1:]):
        P = [C + U * a + UP * ya - Q * b / 2, C + U * d_ + UP * yb - Q * b / 2, C + U * d_ + UP * yb + Q * b / 2, C + U * a + UP * ya + Q * b / 2]
        n.vieleck(stoff, P, st(0.42, 0.0), doppelt=True)
    if s < 2:
        for i in (-1, 1):
            for j in (-1, 1):
                o = C + U * i * (l / 2 - 0.05) + Q * j * (b / 2 - 0.05) + UP * frei / 2
                n.quader("Eisengrau", tuple(o), (0.03, frei + 0.06, 0.03), tuple(U), farbe=st(0.45, 0.0))


def _spitzverdachung(self, s, f, x, b, y, hoch, vor_=0.3, stein=None, dach="Schiefer"):
    """Kleiner Dreiecksgiebel über einem Fenster: Bodengesims, Giebelfeld und dunkel abgedeckte Dachschrägen"""
    n, (p, q), stein = self.netze[s], self.f(f), stein or self.fronten[0][2].get("stein", "Sandstein")
    R, w = Rahmen(self.lokal(p), q - p), b / 2
    if s == 2:
        n.vieleck(dach, [R.p(x - w, y, -0.05), R.p(x + w, y, -0.05), R.p(x, y + hoch, -0.05)], st(0.42, 0.0), None, R.a)
        return
    kiste(n, stein, R, x - w, x + w, y - 0.10, y, -vor_, 0.0)
    kiste(n, stein, R, x - w + 0.06, x + w - 0.06, y - 0.17, y - 0.10, -vor_ * 0.6, 0.0)
    prisma(n, stein, R, [(x - w + 0.05, y), (x + w - 0.05, y), (x, y + hoch - 0.04)], -vor_ + 0.07, 0.0)
    for vz in (-1, 1):
        a, o = np.array([x + vz * (w + 0.03), y + 0.0]), np.array([x, y + hoch])
        m = np.array([(o - a)[1], -(o - a)[0]]) * vz / math.dist(a, o) * 0.05 * -1
        m = m if m[1] > 0 else -m
        K = lambda w_, t: R.p(w_[0], w_[1], t)  # noqa: E731
        flaeche(n, dach, [K(a + m, -vor_ - 0.03), K(o + m, -vor_ - 0.03), K(o + m, 0.0), K(a + m, 0.0)], st(0.42, 0.0), UP)
        flaeche(n, dach, [K(a, -vor_ - 0.03), K(o, -vor_ - 0.03), K(o + m, -vor_ - 0.03), K(a + m, -vor_ - 0.03)], st(0.45, 0.0), R.a)
        flaeche(n, stein, [K(a, -vor_ - 0.03), K(o, -vor_ - 0.03), K(o, 0.0), K(a, 0.0)], st(0.42, 0.0, 0.75), -UP)


def _gesimsdach(self, s, zug, y, vor_=0.4, hoch=0.22, stoff="Schiefer"):
    """Schmaler abgedeckter Dachstreifen auf einem Gesims"""
    umlauf(self.netze[s], stoff, [self.lokal(p) for p in zug], [(vor_, y), (vor_, y + 0.03), (0.0, y + hoch)] if s < 2 else [(vor_, y), (0.0, y + hoch)], st(0.42, 0.0), offen=True)


def _fallrohr(self, s, f, x, oben, vor_, t=-0.09, unten=None, r=0.05, stoff="Rinne"):
    """Regenfallrohr mit Schwanenhals: oben Höhe der Rinne, vor_ ihr Abstand vor der Wand"""
    if s == 2:
        return
    n, (p, q) = self.netze[s], self.f(f)
    R, u = Rahmen(self.lokal(p), q - p), self.grund(p, q) + 0.05 if unten is None else unten
    n.rohr(stoff, [R.p(x, oben, -vor_), R.p(x, oben - 0.18, -vor_), R.p(x, oben - 0.62, t), R.p(x, u, t)], r, 8 if s == 0 else 4, enden=True, farbe=st(0.45, 0.0))
    if s == 0:
        y = u + 1.2
        while y < oben - 0.9:                                             # Rohrschellen
            n.quader(stoff, tuple(R.p(x, y, t + 0.03)), (r * 2 + 0.03, 0.035, abs(t) + r), tuple(R.u), farbe=st(0.45, 0.0))
            y += 2.1


def _brettbruestung(self, s, f, zug, y, hoch=1.0, holz="Holzdunkel", brett=0.16, luft=0.03, boden=0.16):
    """Geschlossene Brüstung aus senkrechten Brettern mit breitem Handlauf über dem Linienzug zug = [(x, Tiefe)], samt Bodenplatte darunter"""
    n, (p, q) = self.netze[s], self.f(f)
    R = Rahmen(self.lokal(p), q - p)
    for (xa, ta), (xb, tb) in zip(zug, zug[1:]):
        A, B = R.p(xa, 0.0, ta), R.p(xb, 0.0, tb)
        L = float(np.linalg.norm(B - A))
        u = (B - A) / L
        S_ = Rahmen(A, u)
        if s:
            n.vieleck(holz, [S_.p(0, y - 0.1, 0.03), S_.p(L, y - 0.1, 0.03), S_.p(L, y + hoch, 0.03), S_.p(0, y + hoch, 0.03)], st(0.42, 0.0), doppelt=True)
        else:
            k = max(1, round(L / (brett + luft)))
            w = L / k
            for i in range(k):
                n.quader(holz, tuple(S_.p(w * (i + 0.5), y + hoch / 2 - 0.09, 0.03)), (w - luft, hoch - 0.06, 0.028), tuple(u), farbe=st(0.42, 0.0))
            for h_ in (0.12, hoch - 0.22):
                n.quader(holz, tuple(S_.p(L / 2, y + h_, 0.07)), (L, 0.09, 0.045), tuple(u), farbe=st(0.4, 0.0))
        n.quader(holz, tuple(S_.p(L / 2, y + hoch + 0.0, 0.05)), (L + 0.1, 0.16, 0.16), tuple(u), farbe=st(0.45, 0.0))


def _schraege(self, s, f, xa, xb, ya, yb, hoch, dick, stoff, deckel="Blech"):
    """Schräg ansteigender Mauerstreifen hinter der Front f mit Abdeckung, etwa eine Brandmauer über dem Dach"""
    n, (p, q) = self.netze[s], self.f(f)
    R = Rahmen(self.lokal(p), q - p)
    for t, vz in ((0.0, 1), (dick, -1)):
        flaeche(n, stoff, [R.p(xa, ya, t), R.p(xb, yb, t), R.p(xb, yb + hoch, t), R.p(xa, ya + hoch, t)], st(0.42, 0.0), R.a * vz)
    for x, y, vz in ((xa, ya, -1), (xb, yb, 1)):
        flaeche(n, stoff, [R.p(x, y, 0), R.p(x, y, dick), R.p(x, y + hoch, dick), R.p(x, y + hoch, 0)], st(0.42, 0.0), R.u * vz)
    o = 0.05 if s < 2 else 0.0
    flaeche(n, deckel, [R.p(xa, ya + hoch + 0.03, -o), R.p(xb, yb + hoch + 0.03, -o), R.p(xb, yb + hoch + 0.03, dick + o), R.p(xa, ya + hoch + 0.03, dick + o)], st(0.45, 0.0), UP)


def _traufe_blech(self, s, ecken, y):
    """Randblech eines Flachdachs"""
    umlauf(self.netze[s], "Blech", [self.lokal(p) for p in ecken], [(0.0, y - 0.16), (0.05, y - 0.16), (0.05, y + 0.06), (-0.12, y + 0.06), (-0.12, y - 0.05)] if s < 2 else [(0.02, y - 0.16), (0.02, y + 0.06)], st(0.45, 0.0))


for _f in (_schraege, _traufe_blech, _dachplatte, _firstziegel, _dachluke, _blechhaube, _spitzverdachung, _gesimsdach, _fallrohr, _brettbruestung):
    setattr(Villa, _f.__name__[1:], _f)


def garagentor(stoff="Glatt#5a4032", felder=5):
    """Inhalt einer Öffnung art="loch": Sektionaltor mit waagerechten Fugen"""
    def bau(h, s, R, o):
        x0, x1, y0, y1 = spann(o)
        n, t = h.netze[s], 0.18 if s < 2 else 0.0
        if s:
            n.vieleck(stoff, [R.p(x0, y0, t), R.p(x1, y0, t), R.p(x1, y1, t), R.p(x0, y1, t)], st(0.4, 0.0), None, R.a)
        else:
            w = (y1 - y0) / felder
            n.vieleck("Eisengrau", [R.p(x0, y0, t + 0.02), R.p(x1, y0, t + 0.02), R.p(x1, y1, t + 0.02), R.p(x0, y1, t + 0.02)], st(0.3, 0.0), None, R.a)
            for i in range(felder):
                kiste(n, stoff, R, x0, x1, y0 + w * i + 0.008, y0 + w * (i + 1) - 0.008, t - 0.025, t + 0.02, st(0.42, 0.0))
            n.quader("Eisengrau", tuple(R.p((x0 + x1) / 2, y0 + 0.75, t - 0.05)), (0.16, 0.03, 0.04), tuple(R.u), farbe=st(0.5, 0.0))
        if s < 2:
            for a, b, r_ in ((R.p(x0, 0, 0), R.p(x0, 0, t), R.u), (R.p(x1, 0, 0), R.p(x1, 0, t), -R.u)):
                flaeche(n, "Putz#a9ab9f", [a + UP * y0, b + UP * y0, b + UP * y1, a + UP * y1], st(0.38, 0.0, 0.8), r_)
            flaeche(n, "Putz#a9ab9f", [R.p(x0, y1, 0), R.p(x1, y1, 0), R.p(x1, y1, t), R.p(x0, y1, t)], st(0.38, 0.0, 0.7), -UP)
    return bau


class Frei:
    """Bauten ohne eigenes Gebäude in der Karte. Beim Bauen steht ein Nachbarhaus Pate (Kachel, Bezugshöhe), in modelle.json bleibt weg danach leer, damit der Nachbar stehen bleibt"""
    namen = {}

    @classmethod
    def ort(cls, h, ort, ecken, hoch):
        h.ort, h.teile = np.round(np.array(ort, float), 1), []
        h.kanten = [(np.array(a, float), np.array(b, float)) for a, b in zip(ecken, ecken[1:] + ecken[:1])]
        h.hoehe = lambda p, q: hoch
        h.tueren = lambda wege: []

    @classmethod
    def lauf(cls, V):
        import json
        pfad = os.path.join(V.ziel, "modelle.json")

        def setzen(fn):
            if os.path.exists(pfad):
                d = json.load(open(pfad))
                for l in d.values():
                    for q in l:
                        if q["datei"] in cls.namen:
                            q["weg"] = fn(q)
                json.dump(d, open(pfad, "w"), indent=1)
        setzen(lambda q: ["frei:" + q["datei"]])
        try:
            V.lauf()
        finally:
            setzen(lambda q: [])
