"""Bauteile für Häuser: Wände mit Öffnungen, Fenster, Gesimse, Drehkörper, Hallenbinder. Farben für shaders/landmark_stone.gdshader."""
import numpy as np

from lib import GITTER, eins, kasten_profil, v

UP = v(0, 1, 0)


def st(alter=0.4, fugen=1.0, ao=1.0):
    return (ao, fugen, alter, 1.0)


class Rahmen:
    """Wandebene: Nullpunkt o (Höhe 0), Laufrichtung u nach rechts (von außen gesehen), Außenrichtung a"""

    def __init__(self, o, u):
        self.o = v(o[0], 0, o[1]) if len(o) == 2 else np.asarray(o, float)
        self.u = eins(v(u[0], 0, u[1]) if len(u) == 2 else u)
        self.a = np.cross(self.u, UP)

    def p(self, x, y, t=0.0):
        """x längs, y Höhe, t Tiefe hinter der Wandfläche"""
        return self.o + self.u * x + UP * y - self.a * t


def zwischen(p, q):
    """Rahmen einer Wand von p nach q (links nach rechts von außen gesehen) samt Länge"""
    p, q = np.asarray(p, float), np.asarray(q, float)
    return Rahmen(p, q - p), float(np.hypot(*(q - p)))


def bogen(xm, w, yk, yb, hoch=None, n=10):
    """Öffnung mit Rundbogen: Kämpfer yk, Sohle yb. hoch: Stich, sonst Halbkreis"""
    r = w / 2
    h = r if hoch is None else hoch
    a = np.linspace(np.pi, 0, n + 1)
    return {"oben": [(xm + r * np.cos(x), yk + h * np.sin(x)) for x in a], "yb": yb}


def oval(xm, w, y0, y1, n=10):
    """Öffnung mit Rundbogen oben und unten"""
    r = w / 2
    a = np.linspace(np.pi, 0, n + 1)
    return {"oben": [(xm + r * np.cos(x), y1 - r + r * np.sin(x)) for x in a], "unten": [(xm + r * np.cos(x), y0 + r - r * np.sin(x)) for x in a], "yb": y0}


def _sohle(o):
    return o.get("unten") or [(o["oben"][0][0], o["yb"]), (o["oben"][-1][0], o["yb"])]


def eck(x0, x1, yb, yt):
    return {"oben": [(x0, yt), (x1, yt)], "yb": yb}


def _kurve(l, x):
    return float(np.interp(x, [p[0] for p in l], [p[1] for p in l]))


def wand(n, mat, R, unten, oben, loecher=(), farbe=st(), t=0.0):
    """Wandfläche zwischen zwei Linienzügen mit Öffnungen, ohne Haarrisse an den Teilungen. farbe: Wert oder Funktion (x, y)"""
    xs = {round(p[0], 5) for l in [unten, oben] + [o["oben"] for o in loecher] for p in l}
    xs = sorted(x for x in xs if unten[0][0] - 1e-4 <= x <= unten[-1][0] + 1e-4)
    felder, hoehen = [], {}
    for a, b in zip(xs[:-1], xs[1:]):
        if b - a < 1e-4:
            continue
        ea, eb = a + 1e-5, b - 1e-5
        g = [((_kurve(unten, ea), _kurve(unten, eb)), None)]
        for o in sorted((o for o in loecher if o["oben"][0][0] <= ea and o["oben"][-1][0] >= eb), key=lambda o: o["yb"]):
            g.append(((_kurve(o["oben"], ea), _kurve(o["oben"], eb)), (_kurve(_sohle(o), ea), _kurve(_sohle(o), eb))))
        for i, (u, _) in enumerate(g):
            d = g[i + 1][1] if i + 1 < len(g) else (_kurve(oben, ea), _kurve(oben, eb))
            if d[0] - u[0] < 1e-4 and d[1] - u[1] < 1e-4:
                continue
            felder.append((a, b, u, d))
            hoehen.setdefault(a, set()).update((round(u[0], 4), round(d[0], 4)))
            hoehen.setdefault(b, set()).update((round(u[1], 4), round(d[1], 4)))
    f = farbe if callable(farbe) else None
    for a, b, u, d in felder:
        re = [y for y in sorted(hoehen[b]) if u[1] - 1e-3 < y < d[1] + 1e-3]
        li = [y for y in sorted(hoehen[a], reverse=True) if u[0] - 1e-3 < y < d[0] + 1e-3]
        p = [(b, y) for y in re] + [(a, y) for y in li]
        if len(p) < 3:
            continue
        if len(re) > 2 or len(li) > 2:
            m = ((a + b) / 2, sum(y for _, y in p) / len(p))
            teile = [[m, p[i], p[(i + 1) % len(p)]] for i in range(len(p))]
        else:
            teile = [p]
        for q in teile:
            n.vieleck(mat, [R.p(x, y, t) for x, y in q], [f(x, y) for x, y in q] if f else farbe, [(x, y) for x, y in q], R.a)


def leibung(n, mat, R, o, tiefe, farbe=st(0.3, 0.0, 0.8), t=0.0, sohle=True, seiten=True):
    l = [(o["oben"][0][0], o["yb"])] + list(o["oben"]) + [(o["oben"][-1][0], o["yb"])]
    if not seiten:
        l = l[1:-1]
    if "unten" in o:
        l = list(o["oben"]) + list(o["unten"])[::-1]
    elif sohle:
        l = l + [l[0]]
    for (x0, y0), (x1, y1) in zip(l[:-1], l[1:]):
        if abs(x1 - x0) + abs(y1 - y0) < 1e-5:
            continue
        s = np.hypot(x1 - x0, y1 - y0)
        n.vieleck(mat, [R.p(x0, y0, t + tiefe), R.p(x1, y1, t + tiefe), R.p(x1, y1, t), R.p(x0, y0, t)], farbe, [(tiefe, y0), (tiefe, y0 + s), (0, y0 + s), (0, y0)])


def fernscheibe(n, R, l, t, rahmen, glas, anteil, farbe, uv=None):
    """Fenster der Fernstufe: volle Öffnung in der Farbe des Rahmens, davor die verkleinerte Scheibe. anteil: Fläche von Rahmen und Sprossen, damit die Stufe
    im Mittel so hell ist wie das ausgeführte Fenster"""
    m = np.array([(min(p[i] for p in l) + max(p[i] for p in l)) / 2 for i in (0, 1)])
    k = np.sqrt(1.0 - min(anteil, 0.6))
    n.vieleck(rahmen, [R.p(x, y, t) for x, y in l], (1.0, 0.0, 0.02, 1.0), None, R.a)
    n.vieleck(glas, [R.p(*(m + (np.array(p) - m) * k), t - 0.03) for p in l], farbe, uv, R.a)


def fenster(n, R, o, tiefe, rahmen, glas, senk=(), waag=(), br=0.07, spr=0.035, stufe=0, licht=0.5, raum=0, rm=None, rb=None, ro=None, dick=()):
    """Scheibe mit umlaufendem Rahmen und Sprossen. senk, waag: Lage der Sprossen in Anteilen der Breite bzw. in Höhen
    raum: Art des Raums dahinter (shaders/haus_glas.gdshader), rm, rb, ro: Mitte, halbe Breite und Oberkante, sonst je Scheibe ein Raum
    dick: Werte aus senk und waag, die als breite Pfosten und Kämpfer gebaut werden (anderthalbfache Rahmenbreite), die übrigen bleiben Sprossen"""
    l = [(o["oben"][-1][0], o["yb"])] + list(o["oben"])[::-1] + [(o["oben"][0][0], o["yb"])]
    if "unten" in o:
        l = list(o["oben"])[::-1] + list(o["unten"])[1:-1]
    xa, xb, yt = min(x for x, _ in l), max(x for x, _ in l), max(y for _, y in l) if ro is None else ro
    rm, rb = (xa + xb) / 2 if rm is None else rm, (xb - xa) / 2 + 1.0 if rb is None else rb
    farbe, uv = (1, raum / 16, licht, min(rb / 8, 1)), [(x - rm, y - yt) for x, y in l]
    if stufe == 2:
        b, h = max(x for x, _ in l) - min(x for x, _ in l), max(y for _, y in l) - min(y for _, y in l)
        q = [1.45 * br * sum(x in dick for x in m) + spr * f * sum(x not in dick for x in m) for m, f in ((senk, 1.4), (waag, 1.0))]
        return fernscheibe(n, R, l, tiefe, rahmen, glas, 2 * br * (1 / b + 1 / h) + q[0] / b + q[1] / h, farbe, uv)
    n.vieleck(glas, [R.p(x, y, tiefe) for x, y in l], farbe, uv, R.a)
    x0, x1 = o["oben"][0][0], o["oben"][-1][0]
    ring = l + [l[0]] if stufe == 0 else [l[0], (x1, _kurve(o["oben"], x1)), (x0, _kurve(o["oben"], x0)), l[-1], l[0]]
    flach = stufe == 1                                                 # Mittelstufe: Rahmen und Sprossen als flache Streifen
    if not flach or br > 0.055:
        for (xa, ya), (xb, yb) in zip(ring[:-1], ring[1:]):
            if abs(xa - xb) + abs(ya - yb) > 1e-4:
                leiste(n, rahmen, R, (xa, ya), (xb, yb), br * 2, tiefe - 0.02, 0.025, flach, aussen=False)
    for s in senk:
        if dick and stufe and s not in dick:
            continue
        x = x0 + (x1 - x0) * s
        leiste(n, rahmen, R, (x, _kurve(_sohle(o), x)), (x, _kurve(o["oben"], x)), 1.45 * br if s in dick else spr * (2 if s == 0.5 and stufe == 0 and not dick else 1.4), tiefe - 0.02, 0.022 if s in dick else 0.02, flach)
    for y in waag:
        if stufe == 0 or (y in dick if dick else y == waag[-1]):
            xa, xb = x0, x1
            if y > min(o["oben"][0][1], o["oben"][-1][1]) + 1e-3:
                inn = [x for x in np.linspace(x0, x1, 60) if _kurve(o["oben"], x) > y]
                xa, xb = (inn[0], inn[-1]) if inn else (x0, x0)
            if xb > xa:
                leiste(n, rahmen, R, (xa, y), (xb, y), 1.45 * br if y in dick else spr, tiefe - 0.02, 0.021 if y in dick else 0.018, flach)


def leiste(n, mat, R, p, q, breit, t, vor, flach=False, aussen=True, f=(1.0, 0.0, 0.02, 1.0)):
    """Rahmenholz auf der Scheibe: Vorderseite und die sichtbaren Schmalseiten, Rückseite und Enden bleiben weg. aussen=False: nur die innere (linke) Schmalseite"""
    d = np.array(q, float) - np.array(p, float)
    d = d / max(np.hypot(*d), 1e-9)
    s = np.array([-d[1], d[0]]) * breit / 2
    a, b, c, e = p - s, q - s, q + s, p + s
    n.vieleck(mat, [R.p(*w, t - vor) for w in (a, b, c, e)], f, None, R.a)
    if flach:
        return
    for u, w in ((c, e), (a, b)) if aussen else ((c, e),):
        n.vieleck(mat, [R.p(*w, t + 0.02), R.p(*w, t - vor), R.p(*u, t - vor), R.p(*u, t + 0.02)], f)


def umlauf(n, mat, ring, profil, farbe=st(), offen=False, deckel=None):
    """Profil [(Ausladung, Höhe)] von unten nach oben um einen Grundriss [(x, z)] ziehen, der von oben gesehen im Uhrzeigersinn läuft
    (von außen gesehen links nach rechts gezählt). offen: Linienzug ohne Schluss. deckel: obere Fläche schließen"""
    P = [np.asarray(p, float) for p in ring]
    m = len(P)
    auss = []
    for i in range(m if not offen else m - 1):
        d = P[(i + 1) % m] - P[i]
        d = d / np.hypot(*d)
        auss.append(np.array([-d[1], d[0]]))
    gehr = []
    for i in range(m):
        if offen and i == 0:
            gehr.append(auss[0])
        elif offen and i == m - 1:
            gehr.append(auss[-1])
        else:
            a, b = auss[i - 1], auss[i % len(auss)]
            gehr.append((a + b) / (1 + a @ b))
    k = [0.0]
    for (a0, y0), (a1, y1) in zip(profil[:-1], profil[1:]):
        k.append(k[-1] + float(np.hypot(a1 - a0, y1 - y0)))
    lauf = 0.0
    for i in range(len(auss)):
        j = (i + 1) % m
        L = float(np.hypot(*(P[j] - P[i])))
        for s, ((a0, y0), (a1, y1)) in enumerate(zip(profil[:-1], profil[1:])):
            if abs(a0 - a1) + abs(y0 - y1) < 1e-6:
                continue
            q = [P[i] + gehr[i] * a0, P[j] + gehr[j] * a0, P[j] + gehr[j] * a1, P[i] + gehr[i] * a1]
            y = [y0, y0, y1, y1]
            steil = abs(y1 - y0) >= abs(a1 - a0)
            vv = [y0, y0, y1, y1] if steil else [y0 + k[s], y0 + k[s], y0 + k[s + 1], y0 + k[s + 1]]
            n.vieleck(mat, [v(c[0], h, c[1]) for c, h in zip(q, y)], farbe(s) if callable(farbe) else farbe, [(lauf, vv[0]), (lauf + L, vv[1]), (lauf + L, vv[2]), (lauf, vv[3])])
        lauf += L
    if deckel:
        a, y = profil[-1]
        n.vieleck(deckel if isinstance(deckel, str) else mat, [v((P[i] + gehr[i] * a)[0], y, (P[i] + gehr[i] * a)[1]) for i in range(m)], farbe(len(profil) - 1) if callable(farbe) else farbe, None, UP)


def dreh(n, mat, m, profil, seg=12, farbe=st(0.4, 0.0), weich=True):
    """Drehkörper um die Senkrechte durch m (x, z). profil [(Halbmesser, Höhe)] von unten nach oben"""
    a = np.arange(seg) * 2 * np.pi / seg
    R = [np.c_[m[0] + r * np.cos(a), np.full(seg, y), m[1] - r * np.sin(a)] for r, y in profil]
    for (r0, y0), (r1, y1), A, B in zip(profil[:-1], profil[1:], R[:-1], R[1:]):
        nq, ny = (y1 - y0), -(r1 - r0)
        l = max(np.hypot(nq, ny), 1e-9)
        for i in range(seg):
            j = (i + 1) % seg
            N = [v(np.cos(a[k]) * nq / l, ny / l, -np.sin(a[k]) * nq / l) for k in (i, j, j, i)]
            q, w = [A[i], A[j], B[j], B[i]], [(a[i] * max(r0, r1), y0), ((a[i] + a[1]) * max(r0, r1), y0), ((a[i] + a[1]) * max(r0, r1), y1), (a[i] * max(r0, r1), y1)]
            if r1 < 1e-6:
                q, w, N = q[:3], w[:3], N[:3]
            elif r0 < 1e-6:
                q, w, N = [q[0], q[2], q[3]], [w[0], w[2], w[3]], [N[0], N[2], N[3]]
            n.vieleck(mat, q, farbe, w, np.array(N) if weich else None)


BUCHSTABEN = {
    "S": [[(.9, .84), (.5, 1), (.12, .80), (.18, .60), (.84, .40), (.9, .18), (.5, 0), (.1, .15)]], "C": [[(.9, .85), (.5, 1), (.12, .75), (.12, .25), (.5, 0), (.9, .15)]],
    "H": [[(.14, 0), (.14, 1)], [(.86, 0), (.86, 1)], [(.14, .42), (.86, .58)]], "W": [[(0, 1), (.25, 0), (.5, .85), (.75, 0), (1, 1)]],
    "E": [[(.85, 1), (.15, 1), (.15, 0), (.85, 0)], [(.15, .56), (.70, .56)]], "B": [[(.15, 0), (.15, 1), (.68, .97), (.76, .62), (.15, .54)], [(.15, .54), (.80, .48), (.86, .06), (.15, 0)]],
    "A": [[(.05, 0), (.5, 1), (.95, 0)], [(.2, .34), (.8, .34)]], "N": [[(.12, 0), (.12, 1), (.88, 0), (.88, 1)]],
    "T": [[(.05, 1), (.95, 1)], [(.5, 1), (.5, 0)]], "D": [[(.15, 0), (.15, 1), (.60, .95), (.88, .65), (.88, .35), (.60, .05), (.15, 0)]], "I": [[(.5, 0), (.5, 1)]], "L": [[(.2, 1), (.2, 0), (.88, 0)]],
    "K": [[(.15, 0), (.15, 1)], [(.85, 1), (.18, .45)], [(.38, .60), (.88, 0)]], "P": [[(.15, 0), (.15, 1), (.70, .97), (.82, .74), (.68, .50), (.15, .46)]], "Z": [[(.12, 1), (.88, 1), (.12, 0), (.88, 0)]],
    "V": [[(.05, 1), (.5, 0), (.95, 1)]], "M": [[(.08, 0), (.14, 1), (.5, .30), (.86, 1), (.92, 0)]], "R": [[(.15, 0), (.15, 1), (.70, .97), (.82, .72), (.68, .50), (.15, .46)], [(.50, .47), (.90, 0)]],
    "O": [[(.5, 1), (.12, .72), (.12, .28), (.5, 0), (.88, .28), (.88, .72), (.5, 1)]], "U": [[(.14, 1), (.14, .22), (.5, 0), (.86, .22), (.86, 1)]], "Ü": [[(.14, .82), (.14, .20), (.5, 0), (.86, .20), (.86, .82)], [(.28, .92), (.36, 1)], [(.64, .92), (.72, 1)]], "Ä": [[(.05, 0), (.5, .82), (.95, 0)], [(.2, .28), (.8, .28)], [(.28, .92), (.36, 1)], [(.64, .92), (.72, 1)]],
    "K": [[(.15, 0), (.15, 1)], [(.85, 1), (.15, .46), (.88, 0)]], "F": [[(.85, 1), (.15, 1), (.15, 0)], [(.15, .56), (.70, .56)]], "P": [[(.15, 0), (.15, 1), (.70, .97), (.84, .72), (.68, .47), (.15, .44)]],
    "G": [[(.9, .85), (.5, 1), (.12, .75), (.12, .25), (.5, 0), (.9, .15), (.9, .48), (.55, .48)]]}


def schrift(n, mat, R, text, x0, x1, y0, y1, t=0.0, dick=0.05, vor=0.03):
    w = (x1 - x0) / len(text)
    for i, c in enumerate(text):
        for l in BUCHSTABEN[c]:
            p = [R.p(x0 + w * (i + 0.09 + 0.80 * a), y0 + (y1 - y0) * b, t - vor / 2) for a, b in l]
            n.zug(mat, p, kasten_profil(dick, vor), R.a)


def glasgelaender(n, mat, glas, punkte, hoch=1.0, feld=1.9, stufe=0):
    """Geländer aus Glasscheiben zwischen schlanken Pfosten, dünner Handlauf"""
    P = [np.asarray(p, float) for p in punkte]
    n.zug(mat, [p + UP * hoch for p in P], kasten_profil(0.045, 0.03), UP)
    for a, b in zip(P[:-1], P[1:]):
        m = max(1, int(round(np.linalg.norm(b - a) / feld)))
        for i in range(m + 1):
            n.stab(mat, a + (b - a) * i / m, a + (b - a) * i / m + UP * hoch, kasten_profil(0.045, 0.045), eins(b - a), enden=False)
        u, o = UP * 0.09, UP * (hoch - 0.03)
        for q in ([a + u, b + u, b + o, a + o], [b + u, a + u, a + o, b + o]):
            n.vieleck(glas, q, (1, 0, 0.5, 1))


def gelaender(n, mat, punkte, hoch=1.0, feld=1.5, stab=0.13, stufe=0, holme=(1.0,), r=0.02):
    """Geländer über einem Linienzug aus Raumpunkten: Handlauf, Pfosten, dünne Füllstäbe"""
    P = [np.asarray(p, float) for p in punkte]
    for h in holme:
        n.rohr(mat, [p + UP * hoch * h for p in P], r * (1.3 if h == 1.0 else 0.8), 6 if stufe == 0 else 4)
    n.rohr(mat, [p + UP * 0.12 for p in P], r * 0.8, 4, enden=False)
    for a, b in zip(P[:-1], P[1:]):
        L = np.linalg.norm(b - a)
        m = max(1, int(round(L / feld)))
        for i in range(m + 1):
            n.rohr(mat, [a + (b - a) * i / m, a + (b - a) * i / m + UP * hoch], r * 1.1, 4, enden=False)
        if stufe == 0 and stab:
            k = int(L / stab)
            for i in range(1, k):
                c = a + (b - a) * i / k
                n.stab(mat, c + UP * 0.12, c + UP * hoch, kasten_profil(0.014, 0.014), eins(b - a), GITTER, enden=False)


def hallendach(n, lage, t0, t1, q0, q1, y0, neig, stich, stufe, stahl, blech, unterblech, binder, stuetzen, fuss, zier=True, ab=0.0):
    """Tonnendach über einer Bahnsteighalle. y0: Scheitelhöhe bei t0, neig: Steigung, fuss(t, q): Höhe des Stützenfußes, ab: Überstand der Traufe"""
    m, w = (q0 + q1) / 2, (q1 - q0) / 2
    R = (w * w + stich * stich) / (2 * stich)
    al = np.arcsin(w / R)
    seg = 16 if stufe == 0 else 10 if stufe == 1 else 6
    A = np.linspace(-al, al, seg + 1)

    def p(t, a, d=0.0):
        c, f, q = lage(t)
        c = v(c[0], 0, c[2]) + q * (m + (R + d) * np.sin(a))
        return c + UP * (y0 + neig * (t - t0) - R + (R + d) * np.cos(a))
    ts = np.linspace(t0, t1, 2 if stufe == 2 else 5)
    for ta, tb in zip(ts[:-1], ts[1:]):
        for i in range(seg):
            a, b = A[i], A[i + 1]
            nn = [eins(np.cross(p(tb, x) - p(ta, x), p(ta, x + 0.01) - p(ta, x))) for x in (a, b, b, a)]
            nn = np.array([-x if x[1] < 0 else x for x in nn])
            q = [p(ta, a), p(ta, b), p(tb, b), p(tb, a)]
            uv = [(ta, a * R), (ta, b * R), (tb, b * R), (tb, a * R)]
            if np.cross(q[1] - q[0], q[2] - q[0])[1] < 0:
                q, uv, nn = q[::-1], uv[::-1], nn[::-1]
            n.vieleck(blech, q, st(0.35, 0.0), uv, nn)
            if stufe < 2:
                n.vieleck(unterblech, [x - UP * 0.03 for x in q[::-1]], st(0.5, 0.0, 0.7), uv[::-1], -nn[::-1])
    for s, a in ((-1, -al), (1, al)):
        # Rinne und Traufpfette
        l = [p(t, a) + lage(t)[2] * s * 0.08 - UP * 0.06 for t in ts]
        n.zug(blech, l, kasten_profil(0.16, 0.16), farbe=st(0.5, 0.0))
        if stufe < 2:
            n.zug(stahl, [p(t, a, -0.18) - lage(t)[2] * s * 0.12 for t in ts], kasten_profil(0.12, 0.22))
    if stufe < 2:
        for a in np.linspace(-al, al, 7)[1:-1]:
            n.zug(stahl, [p(t, a, -0.10) for t in ts], kasten_profil(0.07, 0.12), enden=False)
    # Bogenbinder: Obergurt unter dem Blech, flacherer Untergurt, dazwischen Zickzack
    for t in binder:
        c, f, q = lage(t)
        unt = lambda x: p(t, x, -0.18) - UP * (0.62 * np.cos(np.pi / 2 * x / al) ** 0.6 if abs(x) < al else 0)          # noqa: E731
        B = np.linspace(-al, al, 15 if stufe == 0 else 9)
        if stufe == 2:
            n.zug(stahl, [p(t, x, -0.3) for x in np.linspace(-al, al, 5)], kasten_profil(0.10, 0.45), enden=False)
        else:
            n.zug(stahl, [p(t, x, -0.18) for x in B], kasten_profil(0.10, 0.09), enden=False)
            n.zug(stahl, [unt(x) for x in B], kasten_profil(0.10, 0.07), enden=False)
            for i in range(len(B) - 1):
                a, b = (p(t, B[i], -0.18), unt(B[i + 1])) if i % 2 == 0 else (unt(B[i]), p(t, B[i + 1], -0.18))
                n.stab(stahl, a, b, kasten_profil(0.05, 0.05), f, GITTER, enden=False)
    for t in stuetzen:
        c, f, q = lage(t)
        for s, a in ((-1, -al), (1, al)):
            kopf = p(t, a, -0.18) - q * s * 0.10
            y = fuss(t, m + s * (w - 0.1))
            n.stab(stahl, v(kopf[0], y, kopf[2]), kopf, kasten_profil(0.18, 0.20), f, enden=False)
            if stufe < 2:
                # Kopfband zum Binder, leicht geschwungen
                x = p(t, a * 0.62, -0.62)
                l = [v(kopf[0], kopf[1] - 2.0, kopf[2]) - q * s * 0.05, kopf - UP * 1.15 - q * s * 0.28, x]
                n.zug(stahl, l, kasten_profil(0.08, 0.10), f, enden=False)
                n.quader(stahl, v(kopf[0], y + 0.03, kopf[2]), (0.36, 0.06, 0.40), q, UP, (1, 0, 0.3, 1))
    return p, al, R


def leuchten(n, p, lage, ts, stufe):
    """Lange Wannenleuchten unter den Bindern, zwei Reihen über dem Bahnsteig. p: Dachpunkt aus hallendach"""
    if stufe == 2:
        return
    for t in ts:
        f = eins(p(t + 0.5, 0) - p(t - 0.5, 0))
        for a in (-0.10, 0.10):
            c = p(t, a, -1.02)
            n.quader("Leuchte", c, (1.35, 0.06, 0.13), f, UP, st(0.2, 0.0))
            n.quader("Kabine", c + UP * 0.06, (1.45, 0.06, 0.18), f, UP, st(0.3, 0.0))


def stirnblende(n, p, al, t, mat, lage, stufe, vz=1):
    """Zierblende vor dem Bogen: Blech mit Randwulst, Muschel im Scheitel, Schnecken an den Traufen. vz: Blickseite (1 bergwärts, -1 talwärts)"""
    c, f, q = lage(t)
    B = np.linspace(-al, al, 21 if stufe == 0 else 11 if stufe == 1 else 7)
    o = f * vz * 0.10
    F = st(0.35, 0.0)
    for a, b in zip(B[:-1], B[1:]):
        u = [p(t, a, -0.34) + o, p(t, b, -0.34) + o, p(t, b, 0.14) + o, p(t, a, 0.14) + o]
        for s, e in ((1, 0), (-1, -0.05)):
            w = [x + f * vz * e for x in u]
            nn = eins(np.cross(w[1] - w[0], w[2] - w[0]))
            if nn @ (f * vz * s) < 0:
                w, nn = w[::-1], -nn
            n.vieleck(mat, w, F, None, nn)
    if stufe < 2:
        for d in (0.16, -0.34):
            n.zug(mat, [p(t, a, d) + o for a in B], kasten_profil(0.16, 0.08), farbe=F, enden=False)
    s = p(t, 0.0, 0.30) + o
    if stufe < 2:
        k = 14 if stufe == 0 else 8
        fa = [s + q * 0.52 * np.cos(x) + UP * 0.52 * np.sin(x) - UP * 0.12 for x in np.linspace(0, np.pi, k)]
        for e, g in ((0.10, 1), (-0.06, -1)):
            w = [x + f * vz * e for x in fa]
            nn = eins(np.cross(w[1] - w[0], w[2] - w[0]))
            if nn @ (f * vz * g) < 0:
                w, nn = w[::-1], -nn
            n.vieleck(mat, w, F, None, nn)
        n.zug(mat, [x + f * vz * 0.02 for x in fa], kasten_profil(0.18, 0.10), f, farbe=F)
        n.zug(mat, [s + q * 0.24 * np.cos(x) + UP * (0.24 * np.sin(x) + 0.06) + f * vz * 0.12 for x in np.linspace(0, 2 * np.pi, 11)], kasten_profil(0.06, 0.06), f, farbe=F, enden=False)
        for z in (-1, 1):
            e = p(t, z * al, -0.06) + o + q * z * 0.16
            sp = [e + q * z * (0.36 - 0.034 * i) * np.cos(i * 0.62) + UP * (0.36 - 0.034 * i) * np.sin(i * 0.62) for i in range(10)]
            n.zug(mat, sp, kasten_profil(0.14, 0.09), f, farbe=F)
