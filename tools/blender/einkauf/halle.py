"""Haupthalle des Elbeparks zum Betreten: Eingang am Parkplatz, Ladenstraße und ovaler Mittelplatz auf zwei Ebenen.

python halle.py <zielordner>
Nach freien Fotos von 2011 und 2012 (Commons): cremeweiße Decken mit ovalen Oberlichtern und gelbem Lichtband, helle Fliesen mit dunklen Einlegern,
Glasgeländer mit Holzhandlauf, über dem Mittelplatz das linsenförmige Deckenelement mit leuchtenden Rippen auf schrägen Stützen, darum ein Glasring.
Die Lage folgt dem ovalen Dach im DOM. Aufteilung, Auslagen und Namen der Läden sind frei erfunden, die Querpassagen sind geschlossen.
COLOR: r Verdeckung, g Fugen, b Tageslicht aus Oberlichtern, a Lampenlicht (shaders/einkauf_innen.gdshader)
"""
import math
import sys

import numpy as np

import teile
from teile import UP, Wand, bauen, wandbau, zufall

EG, OG, DECKE_EG, DECKE_OG = -2.05, 3.05, 2.45, 7.2
X1, Z0, Z1, ZM = 49.2, 117.5, 130.5, 124.0          # Ladenstraße
M = (77.5, 124.5)                                   # Mittelplatz
AUSSEN, LOCH = (31.0, 16.0), (17.0, 6.5)
LOCH_W = (22.0, 124.0, 8.0, 2.9)                    # ovale Öffnung in der Ladenstraße
teile.wandbau.FERN.update({k: (0.3, 0.28, 0.25) for k in ("IFliese", "IRand", "IDecke", "IWand", "IPfeiler", "ILeuchte", "ITag", "ISaeule", "IHolz", "IStahl", "IKissen", "IGruen", "IKuebel", "IStufe", "ISchildA", "ISchildB", "ISchildC", "ISchildD", "Ladenglas", "Gelaenderglas")})
teile.wandbau.VORN.update({"Ladenglas": 0.05})


def tag(x, y, z):
    """Anteil des Tageslichts: unter dem Glasring des Mittelplatzes, unter dem Oberlicht der Ladenstraße und nahe am Eingang"""
    r = math.hypot((x - M[0]) / 29.0, (z - M[1]) / 13.0)
    t = 0.85 * math.exp(-max(r - 0.75, 0.0) ** 2 / 0.05) * (1.0 if y > OG - 0.5 else (0.75 if math.hypot((x - M[0]) / 18, (z - M[1]) / 7.5) < 1.1 else 0.22))
    q = math.hypot((x - LOCH_W[0]) / 10.0, (z - LOCH_W[1]) / 5.0)
    t += 0.55 * math.exp(-q * q) * (1.0 if y > OG - 0.5 else 0.6)
    t += 0.7 * math.exp(-max(x + 4.0, 0.0) / 5.0) if y < DECKE_EG else 0.0
    return min(t, 1.0)


def hell(p, ao, fugen, lampe):
    return (ao, fugen, tag(*p), lampe)


def netz(st, mat, P, n, ao=1.0, fugen=0.0, lampe=0.8, uv=None):
    """Gitter aus Punkten [Zeile][Spalte] mit Licht je Eckpunkt"""
    n = np.asarray(n, float)
    for j in range(len(P) - 1):
        for i in range(len(P[0]) - 1):
            q = [P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]]
            m = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))
            if m @ m < 1e-12:
                m = np.cross(np.subtract(q[2], q[0]), np.subtract(q[3], q[0]))
            if m @ n < 0:
                q = q[::-1]
            st.quad(mat, q, n, [(a[0], a[2]) for a in q] if uv is None else [uv(a) for a in q], [hell(a, ao, fugen, lampe) for a in q])


def feld(st, mat, x0, x1, z0, z1, y, oben=True, schritt=2.5, **w):
    nx, nz = max(1, round((x1 - x0) / schritt)), max(1, round((z1 - z0) / schritt))
    f = y if callable(y) else (lambda x: y)
    netz(st, mat, [[(x0 + (x1 - x0) * i / nx, f(x0 + (x1 - x0) * i / nx), z0 + (z1 - z0) * j / nz) for i in range(nx + 1)] for j in range(nz + 1)], UP if oben else -UP, **w)


def ellipse(m, r, n):
    return [(m[0] + r[0] * math.cos(-2 * math.pi * k / n), m[1] + r[1] * math.sin(-2 * math.pi * k / n)) for k in range(n + 1)]


def eckig(x0, x1, z0, z1, m, n):
    """Punkte auf dem Rand eines Rechtecks in den Richtungen der Ellipse, damit sich Ringe um ovale Öffnungen schließen"""
    P = []
    for k in range(n + 1):
        c, s = math.cos(-2 * math.pi * k / n), math.sin(-2 * math.pi * k / n)
        t = min(((x1 if c > 0 else x0) - m[0]) / c if abs(c) > 1e-6 else 1e9, ((z1 if s > 0 else z0) - m[1]) / s if abs(s) > 1e-6 else 1e9)
        P.append((m[0] + c * t, m[1] + s * t))
    for q in ((x0, z0), (x1, z0), (x1, z1), (x0, z1)):          # Ecken einfangen, sonst bleiben dort Dreiecke offen
        P[min(range(1, n), key=lambda k: math.dist(P[k], q))] = q
    return P


def ring(st, mat, A, B, ya, yb, oben, teil=1, n=None, **w):
    """Band zwischen zwei gleich langen Punktfolgen"""
    R = [[(a[0] + (b[0] - a[0]) * t / teil, ya + (yb - ya) * t / teil, a[1] + (b[1] - a[1]) * t / teil) for a, b in zip(A, B)] for t in range(teil + 1)]
    netz(st, mat, R, (UP if oben else -UP) if n is None else n, **w)


def wandring(st, mat, P, y0, y1, innen=True, **w):
    """Senkrechtes Band entlang eines Zugs, sichtbar von innen (zur Mitte) oder von außen"""
    for a, b in zip(P[:-1], P[1:]):
        v = Wand(st, b, a) if innen else Wand(st, a, b)
        p = [v.p(0, y0), v.p(v.L, y0), v.p(v.L, y1), v.p(0, y1)]
        st.quad(mat, p, v.n, [(0, y0), (v.L, y0), (v.L, y1), (0, y1)], [hell(q, w.get("ao", 1.0), w.get("fugen", 0.0), w.get("lampe", 0.8)) for q in p])


# Ladennamen: gewöhnliche Hauptwörter, keine Firmen. Die erste Liste hängt über Läden mit Kleiderstangen, die zweite über Läden mit Regalen
NAMEN = (
    ("Silberlinde", "Zwirn & Faden", "Nadelspiel", "Lieblingsjacke", "Wollwiese", "Kleiderkiste", "Knopf & Kragen", "Sonntagskleid", "Hutschachtel", "Strumpfladen", "Mantel & Mütze",
     "Hemdenstube", "Rockzipfel", "Jeanswerkstatt", "Festtagsmode", "Regenjacke", "Damenmode", "Herrenmode", "Kindermode", "Wäschetruhe", "Gürtel & Tuch", "Strickliesel", "Wanderzeug", "Blusenbügel",
     "Schal & Handschuh", "Winterpelle", "Badehose", "Schneiderpuppe"),
    ("Bücherwinkel", "Schuhkarton", "Teedose", "Spielkiste", "Papierboot", "Brillenetui", "Seifenblase", "Uhrenkasten", "Kaffeemühle", "Blumentopf", "Tintenfass", "Taschenladen", "Pralinenschachtel",
     "Notenblatt", "Lampenladen", "Kerzen & Düfte", "Gewürzregal", "Bilderrahmen", "Reisekoffer", "Weinregal", "Brettspiele", "Hausrat", "Schreibwaren", "Schmuckkasten", "Backstube", "Schuhregal",
     "Federmappe", "Kuchenblech", "Puppenstube", "Werkzeugkiste"))
VERGEBEN = [0, 0]


def warenart(h):
    """0 Kleidung, 1 Regale: dieselbe Rechnung wie typ in einkauf_innen.gdshader, damit Name und Auslage zusammenpassen"""
    f = np.float32
    p = np.array([f(h) * f(91.0) * f(123.34), f(3.0) * f(345.45)], np.float32) % f(1.0)
    p = p + np.float32(p[0] * (p[0] + f(34.345)) + p[1] * (p[1] + f(34.345)))
    return int((p[0] * p[1]) % f(1.0) >= 0.5)


def ladenschild(st, w, u0, u1, yk, decke, z, art):
    """Beleuchtete Buchstaben über dem Schaufenster, entweder frei auf der Wand oder vor einer dunklen Blende. Ab der mittleren Stufe ein Balken"""
    farbe = ("ISchildA", "ISchildB", "ISchildC", "ISchildD", "ISchildC")[int(z * 40) % 5]
    m, breit = (u0 + u1) / 2, (u1 - u0) * 0.86
    dunkel = farbe == "ISchildC"
    if dunkel:
        w.leiste("IKissen", u0 + 0.1, u1 - 0.1, yk + 0.10, yk + 0.78, 0.0, 0.07, "lrou", hell(w.p(m, yk), 1, 0, 0.9))
    if st.s:
        w.leiste(farbe, m - breit * 0.33, m + breit * 0.33, yk + 0.32, yk + 0.54, 0.0, 0.09, "lrou", (0.8, 0, 0, 1))
        return
    text = NAMEN[art][VERGEBEN[art] % len(NAMEN[art])]
    VERGEBEN[art] += 1
    if not wandbau.SCHRIFT:
        wandbau.zeile(st, farbe, lambda x, y: (w.p(m, yk), w.n), "", 0.01)          # lädt die Umrisse
    lang = sum(wandbau.SCHRIFT["_zeichen"][c][0] for c in text) / 46.0
    hoch = min(0.36, breit / lang)
    wandbau.zeile(st, farbe, lambda x, y: (w.p(m + x, yk + 0.44 - hoch / 2 + y, 0.10), w.n), text, hoch, "m", 1.0)


def laeden(st, w, y, decke, nr, pfeiler=True):
    """Ladenfront auf einer Ebene: Pfeiler, Scheiben mit Raum dahinter, leeres Leuchtschild"""
    L = w.L
    n = max(1, int(round(L / 6.4)))
    b = L / n
    yk = y + 3.0
    c = lambda u, y_, ao=1.0, l=0.75: hell(w.p(u, y_), ao, 0, l)          # noqa: E731
    w.st.quad("IWand", [w.p(0, yk), w.p(L, yk), w.p(L, decke), w.p(0, decke)], w.n, [(0, yk), (L, yk), (L, decke), (0, decke)], [c(0, yk), c(L, yk), c(L, decke, 0.85), c(0, decke, 0.85)])
    w.st.quad("IRand", [w.p(0, y, 0.01), w.p(L, y, 0.01), w.p(L, y + 0.12, 0.01), w.p(0, y + 0.12, 0.01)], w.n, None, [c(0, y)] * 4)
    for k in range(n):
        u0, u1 = k * b + 0.32, (k + 1) * b - 0.32
        z = zufall(nr, k, int(y * 10) + 50)
        w.glasfeld(u0, u1, [y + 0.12, yk], (u1 - u0) / 3, -0.04, 1, "Ladenglas", 3, nr * 20 + k, 0.05, 0.06)
        if st.s < 2:
            ladenschild(st, w, u0, u1, yk, decke, z, warenart(zufall(w.seed, nr * 20 + k, int((y + 0.12) * 10))))
    for k in range(n + 1):
        u = min(max(k * b, 0.32), L - 0.32)
        q = [w.p(u - 0.32, y, 0.14), w.p(u + 0.32, y, 0.14), w.p(u + 0.32, yk, 0.14), w.p(u - 0.32, yk, 0.14)]
        st.quad("IPfeiler", q, w.n, [(0, 0), (0.64, 0), (0.64, 3), (0, 3)], [c(u, y, 0.85), c(u, y, 0.85), c(u, yk), c(u, yk)])
        if st.s == 0:
            for s, r in ((-0.32, False), (0.32, True)):
                w.seite("IPfeiler", u + s, y, yk, -0.04, 0.14, r, (0.75, 0, tag(*w.p(u, y)), 0.6))


def gelaender(st, P, y, auf=None):
    """Glasgeländer mit Stahlpfosten und rundem Handlauf aus hellem Holz. auf(x, z): hier bleibt es offen"""
    nr = 0
    for a, b in zip(P[:-1], P[1:]):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if auf and auf(*m):
            continue
        nr += 1
        w = Wand(st, a, b)
        L = w.L
        l = (1.0, 0, tag(m[0], y + 1, m[1]), 0.8)
        st.stab("IHolz", w.p(0, y + 1.02), w.p(L, y + 1.02), 0.032, 7 if st.s == 0 else 4, l)
        if st.s:
            continue
        for v in (w, Wand(st, b, a)):
            v.recht("Gelaenderglas", 0.03, L - 0.03, y + 0.06, y + 0.94, 0.004, (0, (L - 0.06) / 8, 0.88 / 12, 0),
                    [(-L / 2 + 0.03 + 64 * nr, 0), (L / 2 - 0.03 + 64 * nr, 0), (L / 2 - 0.03 + 64 * nr, 0.88), (-L / 2 + 0.03 + 64 * nr, 0.88)])
        st.stab("IStahl", w.p(0, y - 0.25), w.p(0, y + 1.0), 0.022, 5, l)


def spots(st, P, y):
    for x, z in P:
        st.quad("ILeuchte", [(x - 0.09, y - 0.006, z - 0.09), (x + 0.09, y - 0.006, z - 0.09), (x + 0.09, y - 0.006, z + 0.09), (x - 0.09, y - 0.006, z + 0.09)], -UP, None, (1, 0, 0, 1))


def kuebel(st, x, z, y, gross=1.0, seed=1):
    """Sitzinsel mit dunklen Polstern und Pflanze im roten Kübel"""
    l = lambda ao: (ao, 0, tag(x, y, z), 0.8)          # noqa: E731
    st.kasten("IWand", x - 0.95, x + 0.95, y, y + 0.12, z - 0.95, z + 0.95, l(0.6))
    for a, b in ((-1.05, -0.45), (0.45, 1.05)):
        st.kasten("IKissen", x + a, x + b, y + 0.12, y + 0.46, z - 1.05, z + 1.05, l(0.9))
        st.kasten("IKissen", x - 0.45, x + 0.45, y + 0.12, y + 0.46, z + a, z + b, l(0.9))
    st.kasten("IKuebel", x - 0.42, x + 0.42, y + 0.12, y + 0.85, z - 0.42, z + 0.42, l(0.9))
    pflanze(st, x, y + 0.85, z, 2.6 * gross, 0.72 * gross, seed, seed % 3 == 0)


def blatt(st, a, m, b, breit, ton, c):
    """Ein Blatt aus zwei Hälften, in der Mitte geknickt, von beiden Seiten sichtbar"""
    a, m, b = (np.asarray(q, float) for q in (a, m, b))
    s = np.cross(b - a, UP)
    s = s / max(np.linalg.norm(s), 1e-6) * breit / 2
    for p, q, r in ((a, m - s, m + s), (b, m + s, m - s)):
        n = np.cross(q - p, r - p)
        n = n / max(np.linalg.norm(n), 1e-9)
        f = [(ton * (0.45 if e is a else (1.0 if e is b else 0.8)),) + c for e in (p, q, r)]
        st.quad("IGruen", [p, q, r], n, None, f)
        st.quad("IGruen", [r, q, p], -n, None, [(e[0] * 0.7,) + c for e in f[::-1]])


def pflanze(st, x, y, z, hoch, r, seed, baum=False):
    """Blattpflanze mit breiten überhängenden Blättern, als Baum mit Stamm und runder Krone darüber"""
    rn = np.random.default_rng(seed)
    c = (0, tag(x, y + 1, z), 0.85)
    if st.s:
        teile.kugel(st, "IGruen", (x, y + 0.35, z), (r * 0.8, 0.5, r * 0.8), 7, 4, (0.6,) + c)
        if baum:
            st.stab("IHolz", (x, y, z), (x, y + hoch * 0.7, z), 0.05, 4, (0.7,) + c)
            teile.kugel(st, "IGruen", (x, y + hoch * 0.78, z), (r, hoch * 0.24, r), 8, 5, (0.7,) + c)
        return
    n = 60 if baum else 110
    for k in range(n):
        w = k * 2.39996 + 0.5 * rn.random()
        t = (k + 0.5) / n                                   # innen steil, außen überhängend
        l = (0.55 + 0.35 * rn.random()) * (0.8 if baum else 1.0) * (0.7 + 0.5 * r)
        aus, auf = l * (0.25 + 0.75 * t), l * (1.05 - 0.75 * t)
        d = np.array([math.cos(w), 0, math.sin(w)])
        a = np.array([x, y + 0.02, z]) + d * 0.10 * t
        m = a + d * aus * 0.55 + UP * auf * 0.85
        e = a + d * aus + UP * auf * (0.95 - 0.8 * t)
        blatt(st, a, m, e, 0.11 + 0.06 * rn.random(), 0.55 + 0.45 * rn.random(), c)
    if baum:
        for s in (-1, 1):
            st.stab("IHolz", (x + 0.05 * s, y, z), (x + 0.12 * s, y + hoch * 0.66, z + 0.1 * s), 0.035, 6, (0.8,) + c)
        for k in range(210):
            v = rn.normal(size=3)
            v /= np.linalg.norm(v)
            q = 0.55 + 0.45 * rn.random()
            a = np.array([x + v[0] * r * q, y + hoch * 0.78 + v[1] * hoch * 0.22 * q, z + v[2] * r * q])
            d = v * np.array([1, 0.3, 1]) + 0.7 * (rn.random(3) - 0.5)
            d /= max(np.linalg.norm(d), 1e-6)
            l = 0.24 + 0.12 * rn.random()
            blatt(st, a - d * l / 2, a + UP * 0.05, a + d * l / 2 - UP * 0.06, 0.17 + 0.06 * rn.random(), (0.35 + 0.65 * q) * (0.6 + 0.4 * rn.random()) * (0.8 + 0.2 * v[1]), c)


def rolltreppe(st, x0, x1, z):
    """Rolltreppe von unten (x0) nach oben (x1): Stufen, Seitenwangen, Glasbalustrade mit schwarzem Handlauf"""
    b, d = 0.5, 1.1
    a0, a1 = x0 + d, x1 - d
    y = lambda x: EG + (OG - EG) * min(max((x - a0) / (a1 - a0), 0), 1)          # noqa: E731
    l = lambda ao, yy=0.0: (ao, 0, tag((x0 + x1) / 2, OG, z) * 0.8, 0.75)          # noqa: E731
    n = 24 if st.s == 0 else 1
    for s0, s1, h in ((x0, a0, EG + 0.03), (a1, x1, OG + 0.03)):
        st.quad("IStufe", [(s0, h, z + b), (s1, h, z + b), (s1, h, z - b), (s0, h, z - b)], UP, [(s0, b), (s1, b), (s1, -b), (s0, -b)], l(0.9))
    if st.s:
        st.eck("IStufe", [(a0, EG, z + b), (a1, OG, z + b), (a1, OG, z - b), (a0, EG, z - b)], l(0.8))
    else:
        t, h = (a1 - a0) / n, (OG - EG) / n
        for k in range(n):
            u, v = a0 + k * t, EG + k * h
            st.quad("IStufe", [(u, v, z + b), (u, v, z - b), (u, v + h, z - b), (u, v + h, z + b)][::-1], (-1, 0, 0), [(0, 0), (1, 0), (1, h), (0, h)], l(0.55))
            st.quad("IStufe", [(u, v + h, z + b), (u + t, v + h, z + b), (u + t, v + h, z - b), (u, v + h, z - b)], UP, [(u, b), (u + t, b), (u + t, -b), (u, -b)], l(0.95))
    zug = [(x0 - 0.35, EG), (a0, EG), (a1, OG), (x1 + 0.35, OG)]
    for s in (-1, 1):
        for w0, w1, r in ((b, b + 0.24, 1), (b, b + 0.24, -1)):
            pass
        for (xa, ya), (xb, yb) in zip(zug[:-1], zug[1:]):
            for dz, k in ((s * b, -s), (s * (b + 0.24), s)):                # Wangen innen und außen
                q = [(xa, ya - 0.55, z + dz), (xb, yb - 0.55, z + dz), (xb, yb + 0.22, z + dz), (xa, ya + 0.22, z + dz)]
                st.quad("IStahl", q if k > 0 else q[::-1], (0, 0, k), [(xa, 0), (xb, 0), (xb, 1), (xa, 1)], l(0.85))
            o = [(xa, ya + 0.22, z + s * b), (xb, yb + 0.22, z + s * b), (xb, yb + 0.22, z + s * (b + 0.24)), (xa, ya + 0.22, z + s * (b + 0.24))]
            st.eck("IStahl", o if s > 0 else o[::-1], l(1.0))
            o = [(p[0], p[1] - 0.77, p[2]) for p in o]
            st.eck("IStahl", o[::-1] if s > 0 else o, l(0.5))
            m = z + s * (b + 0.12)
            st.stab("IKissen", (xa, ya + 0.98, m), (xb, yb + 0.98, m), 0.04, 6 if st.s == 0 else 3, l(1.0))
            if st.s == 0:
                for k in (-1, 1):
                    q = [(xa, ya + 0.22, m + 0.005 * k), (xb, yb + 0.22, m + 0.005 * k), (xb, yb + 0.95, m + 0.005 * k), (xa, ya + 0.95, m + 0.005 * k)]
                    st.quad("Gelaenderglas", q if k > 0 else q[::-1], (0, 0, k), [(-1, 0), (1, 0), (1, 0.7), (-1, 0.7)], (0, 0.4, 0.06, 0))
        for xe, ye, r in ((x0 - 0.35, EG, -1), (x1 + 0.35, OG, 1)):      # Umlenkung des Handlaufs
            m = z + s * (b + 0.12)
            B = [(xe + r * 0.38 * math.sin(w), ye + 0.60 + 0.38 * math.cos(w), m) for w in np.linspace(0, math.pi, 6 if st.s == 0 else 3)]
            for p, q in zip(B[:-1], B[1:]):
                st.stab("IKissen", p, q, 0.04, 5 if st.s == 0 else 3, l(1.0))


def rampe(x):
    return EG - 0.57 * min(max((-2.5 - x) / 7.1, 0.0), 1.0)


def halle(st):
    n = (48, 24, 12)[st.s]
    VERGEBEN[:] = [0, 0]
    if st.s == 2:
        return fern(st)
    # Windfang: leichte Rampe vom Gehweg, seitliche Glasfelder, zwei offene Schiebetüren
    feld(st, "IFliese", -9.5, 0.0, 118.2, 129.8, rampe, schritt=2.4, fugen=1, lampe=0.55)
    feld(st, "IDecke", -5.6, 0.0, 118.2, 129.8, 0.72, False, lampe=0.7)
    for A, E in (((-5.6, 118.2), (0.0, 118.2)), ((0.0, 129.8), (-5.6, 129.8))):
        w = Wand(st, A, E)
        w.st.quad("IWand", [w.p(0, -2.7), w.p(w.L, -2.7), w.p(w.L, 0.75), w.p(0, 0.75)], w.n, None, [hell(w.p(u, -1), 0.9, 0, 0.6) for u in (0, w.L, w.L, 0)])
    for z0, z1, sgn in ((117.5, 118.2, 1), (129.8, 130.5, 1)):
        netz(st, "IWand", [[(0.0, EG, z0), (0.0, EG, z1)], [(0.0, DECKE_EG, z0), (0.0, DECKE_EG, z1)]], (1, 0, 0), lampe=0.7)
    netz(st, "IWand", [[(0.0, 0.72, 118.2), (0.0, 0.72, 129.8)], [(0.0, DECKE_EG, 118.2), (0.0, DECKE_EG, 129.8)]], (1, 0, 0), lampe=0.7)
    for z0, z1 in ((118.2, 119.4), (122.4, 125.6), (128.6, 129.8)):
        for A, E in (((-5.5, z0), (-5.5, z1)), ((-5.5, z1), (-5.5, z0))):
            w = Wand(st, A, E)
            w.recht("Gelaenderglas", 0, w.L, -2.5, 0.72, 0.01, (0, w.L / 8, 3.2 / 12, 0), [(-w.L / 2, 0), (w.L / 2, 0), (w.L / 2, 3.2), (-w.L / 2, 3.2)])
        for z in (z0, z1):
            st.kasten("IStahl", -5.56, -5.44, -2.6, 0.72, z - 0.04, z + 0.04, (1, 0, 0.6, 0.6))
    st.kasten("IStahl", -5.62, -5.38, 0.30, 0.74, 118.2, 129.8, (1, 0, 0.6, 0.6), True)
    feld(st, "IRand", -4.6, -1.6, 119.2, 128.8, lambda x: rampe(x) + 0.006, schritt=3.0, lampe=0.5)        # Schmutzfangmatte
    # Ladenstraße: Boden unten, Decke unten und Boden oben mit ovaler Öffnung, Decke oben mit ovalem Oberlicht
    r = 0.55
    feld(st, "IFliese", 0.0, X1 + 1.2, Z0 + r, Z1 - r, EG, fugen=1)
    for z0, z1 in ((Z0, Z0 + r), (Z1 - r, Z1)):
        feld(st, "IRand", 0.0, X1 + 1.2, z0, z1, EG, lampe=0.7)
        feld(st, "IRand", 0.0, X1 + 1.2, z0, z1, OG, lampe=0.7)
    m, rw = LOCH_W[:2], LOCH_W[2:]
    E, K = ellipse(m, rw, n), eckig(10.0, 34.0, Z0 + r, Z1 - r, m, n)
    KD = eckig(10.0, 34.0, Z0, Z1, m, n)
    ring(st, "IFliese", E, K, OG, OG, True, 2, fugen=1)
    ring(st, "IDecke", E, KD, DECKE_EG, DECKE_EG, False, 2, lampe=0.72)
    wandring(st, "IDecke", E, DECKE_EG, OG + 0.02, lampe=0.9)
    for x0, x1 in ((0.0, 10.0), (34.0, X1 + 1.2)):
        feld(st, "IFliese", x0, x1, Z0 + r, Z1 - r, OG, fugen=1)
        feld(st, "IDecke", x0, x1, Z0, Z1, DECKE_EG, False, lampe=0.72)
        feld(st, "IDecke", x0, x1, Z0, Z1, DECKE_OG, False, lampe=0.72)
    gelaender(st, E, OG)
    F = ellipse(m, (rw[0] + 0.5, rw[1] + 0.5), n)
    ring(st, "IDecke", F, KD, DECKE_OG, DECKE_OG, False, 2, lampe=0.72)
    G, H = ellipse(m, (rw[0] + 0.9, rw[1] + 0.9), n), ellipse(m, (rw[0] - 0.5, rw[1] - 0.45), n)
    ring(st, "ILeuchte", F, G, DECKE_OG + 0.12, DECKE_OG + 0.12, False, lampe=1)             # Lichtband hinter der Kante
    wandring(st, "ILeuchte", G, DECKE_OG + 0.12, DECKE_OG + 0.55, lampe=1)
    ring(st, "IDecke", H, G, DECKE_OG + 0.75, DECKE_OG + 0.5, False, lampe=1.0)
    ring(st, "ITag", [m] * (n + 1), H, DECKE_OG + 0.75, DECKE_OG + 0.75, False, lampe=1)
    for k in (-0.5, 0.0, 0.5):                                   # Stege im Oberlicht
        h = rw[1] * math.sqrt(1 - k * k) * 0.85
        st.kasten("IDecke", m[0] + rw[0] * k - 0.35, m[0] + rw[0] * k + 0.35, DECKE_OG + 0.55, DECKE_OG + 0.74, m[1] - h, m[1] + h, (1, 0, 0.6, 1), True)
    for i, (A, E_) in enumerate((((0.0, Z0), (X1, Z0)), ((X1, Z1), (0.0, Z1)))):
        for y, d in ((EG, DECKE_EG), (OG, DECKE_OG)):
            laeden(st, Wand(st, A, E_), y, d, 11 + i + (4 if y > 0 else 0))
    w = Wand(st, (0.0, Z1), (0.0, Z0))
    laeden(st, w, OG, DECKE_OG, 19)
    # Mittelplatz
    nn = n
    A = ellipse(M, AUSSEN, nn)
    AR = ellipse(M, (AUSSEN[0] - r, AUSSEN[1] - r), nn)
    L = ellipse(M, LOCH, nn)
    ring(st, "IFliese", [M] * (nn + 1), AR, EG, EG, True, 6, fugen=1)
    ring(st, "IRand", AR, A, EG, EG, True, lampe=0.7)
    ring(st, "IFliese", L, AR, OG, OG, True, 4, fugen=1)
    ring(st, "IRand", AR, A, OG, OG, True, lampe=0.7)
    ring(st, "IDecke", L, A, DECKE_EG, DECKE_EG, False, 4, lampe=0.72)
    wandring(st, "IDecke", L, DECKE_EG, OG + 0.02, lampe=0.9)
    gelaender(st, L, OG, lambda x, z: x > M[0] + LOCH[0] * 0.93 and abs(z - M[1]) < 1.9)
    T = (27.5, 11.6)
    B = ellipse(M, T, nn)
    B2 = ellipse(M, (T[0] + 0.45, T[1] + 0.45), nn)
    ring(st, "IDecke", B, A, DECKE_OG, DECKE_OG, False, 2, lampe=0.72)
    ring(st, "ILeuchte", B, B2, DECKE_OG + 0.14, DECKE_OG + 0.14, False, lampe=1)
    wandring(st, "ILeuchte", B2, DECKE_OG + 0.14, DECKE_OG + 0.42, lampe=1)
    ring(st, "IDecke", B, B2, DECKE_OG + 0.42, DECKE_OG + 0.42, False, lampe=1)
    wandring(st, "IDecke", B, DECKE_OG + 0.42, 11.3, lampe=0.75)
    if st.s == 0:                                                 # Fries aus kleinen Feldern, darüber schmale Fenster
        for a, b in zip(B[:-1], B[1:]):
            v = Wand(st, b, a)
            k = max(1, int(v.L / 0.62))
            for j in range(k):
                u = (j + 0.5) * v.L / k
                v.recht("IPfeiler", u - 0.13, u + 0.13, 8.65, 8.91, 0.01, hell(v.p(u, 8.8), 0.8, 0, 0.7))
            v.recht("ITag", 0.25, v.L - 0.25, 9.6, 10.35, 0.012, (0.55, 0, 1, 1))
            v.leiste("IRand", 0.2, v.L - 0.2, 9.94, 10.0, 0.01, 0.04, "ou", (1, 0, 0.8, 0.5))
            v.leiste("IWand", 0, v.L, 8.3, 8.42, 0.0, 0.10, "ou", hell(v.p(1, 8.4), 1, 0, 0.9))
    C = ellipse(M, (23.5, 8.2), nn)
    ring(st, "ITag", C, B, 12.7, 11.3, False, lampe=1)
    for k in range(nn):                                          # weiße Balken vor dem Glasring
        a, b = np.array([B[k][0], 11.22, B[k][1]]), np.array([C[k][0], 12.62, C[k][1]])
        st.stab("IDecke", a, b, 0.13, 4, (1, 0, 0.9, 0.8))
        if st.s == 0:
            for t in (0.2, 0.4, 0.6, 0.8):
                p, q = a + (b - a) * t, None
                j = (k + 1) % nn
                a2, b2 = np.array([B[j][0], 11.22, B[j][1]]), np.array([C[j][0], 12.62, C[j][1]])
                q = a2 + (b2 - a2) * t
                st.stab("IStahl", p, q, 0.03, 3, (0.6, 0, 0.6, 0.5))
    ring(st, "IDecke", [M] * (nn + 1), C, 12.7, 12.7, False, 2, lampe=0.5)
    # Deckenelement: flacher Linsenkörper mit leuchtenden Rippen
    re, he, ym = (20.5, 6.6), 2.1, 11.9
    nr_, mr = (36, 9) if st.s == 0 else (18, 5)
    punkt = lambda t, w: (M[0] + re[0] * math.sin(t) * math.cos(w), ym - he * math.cos(t), M[1] + re[1] * math.sin(t) * math.sin(w))          # noqa: E731

    def nrm(p):
        q = np.array([(p[0] - M[0]) / re[0] ** 2, (p[1] - ym) / he ** 2, (p[2] - M[1]) / re[1] ** 2])
        return q / np.linalg.norm(q)

    for j in range(mr):
        for i in range(nr_):
            t0, t1, w0, w1 = math.pi / 2 * j / mr, math.pi / 2 * (j + 1) / mr, 2 * math.pi * i / nr_, 2 * math.pi * (i + 1) / nr_
            q = [punkt(t0, w0), punkt(t1, w0), punkt(t1, w1), punkt(t0, w1)]
            q = q if j else q[:3]
            g = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))
            N = [nrm(p) for p in q]
            if g @ N[0] < 0:
                q, N = q[::-1], N[::-1]
            st.quad("IDecke", q, N, None, [(1, 0, 0.35 + 0.5 * abs(p[2] - M[1]) / re[1], 0.66 + 0.1 * (p[1] < ym - 1.5)) for p in q])
    rand = lambda x: math.sqrt(max(0.0, 1 - ((x - M[0]) / re[0]) ** 2))          # noqa: E731

    def auf(x, z):
        q = 1 - ((x - M[0]) / re[0]) ** 2 - ((z - M[1]) / re[1]) ** 2
        return np.array([x, ym - he * math.sqrt(max(q, 0.0)) - 0.05, z])

    def rippe(P, b):
        for a, c in zip(P[:-1], P[1:]):
            d = (c - a) / np.linalg.norm(c - a)
            s = np.cross(d, UP)
            s /= np.linalg.norm(s)
            st.eck("ILeuchte", [a - s * b, c - s * b, c + s * b, a + s * b], (1, 0, 0, 1))

    k = 20 if st.s == 0 else 8
    rippe([auf(M[0] + re[0] * 0.985 * t, M[1]) for t in np.linspace(-1, 1, k)], 0.14)
    saeulen = (64.5, 73.0, 81.5)
    for x in saeulen + (90.0, 57.8):
        for s in (-1, 1):
            rippe([auf(x + 3.4 * t * (1 if x < 78 else -1), M[1] + s * re[1] * 0.97 * t * rand(x + 3.4 * t * (1 if x < 78 else -1))) for t in np.linspace(0, 1, 9 if st.s == 0 else 4)], 0.09)
    for x in saeulen:
        o = auf(x, M[1])
        f = (x - 1.2, EG, M[1] + 0.9)
        st.stab("ISaeule", f, tuple(o), 0.36, 16 if st.s == 0 else 6, (0.95, 0, 0.55, 0.7))
        st.kasten("IRand", f[0] - 0.5, f[0] + 0.5, EG, EG + 0.10, f[2] - 0.5, f[2] + 0.5, (1, 0, 0.4, 0.7))
    # Läden ringsum, zur Ladenstraße offen
    for y, d in ((EG, DECKE_EG), (OG, DECKE_OG)):
        i = 0
        while i < nn:
            s = max(1, nn // 16)
            a, b = A[i], A[min(i + s, nn)]
            i += s
            mi = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if mi[0] < M[0] and Z0 - 0.4 < mi[1] < Z1 + 0.4:
                continue
            laeden(st, Wand(st, b, a), y, d, 30 + i + (60 if y > 0 else 0))
    # Zwickel zwischen Ladenstraße und Ring
    for s, z in ((1, Z0), (-1, Z1)):
        q = [p for p in A if p[0] < M[0] and (Z0 - 3.5 < p[1] < Z0 + 0.5 if s > 0 else Z1 - 0.5 < p[1] < Z1 + 3.5)]
        if q:
            p = min(q, key=lambda e: abs(e[1] - z))
            for y, d in ((EG, DECKE_EG), (OG, DECKE_OG)):
                st.stab("IPfeiler", (p[0], y, p[1]), (p[0], d, p[1]), 0.5, 12 if st.s == 0 else 6, (1, 0, 0.3, 0.75))
    rolltreppe(st, 82.9, 94.6, M[1] - 0.95)
    rolltreppe(st, 82.9, 94.6, M[1] + 0.95)
    # Sitzinseln, große Pflanzen am Rand der Öffnung, Abfallbehälter, Leuchten
    for i, (x, z, y) in enumerate(((6.0, 124.0, EG), (37.5, 124.0, EG), (42.5, 124.0, OG), (5.0, 124.0, OG), (53.5, 119.5, EG), (54.0, 130.0, OG), (100.5, 119.0, EG), (77.0, 113.2, OG), (77.5, 135.6, OG), (100.5, 131.0, OG))):
        kuebel(st, x, z, y, 1.0 + 0.35 * zufall(i, 2), 40 + i)
    for i, (x, z) in enumerate(((68.5, 127.6), (77.5, 121.4), (70.0, 121.0), (79.0, 128.2))):
        st.kasten("IKuebel", x - 0.55, x + 0.55, EG, EG + 0.8, z - 0.55, z + 0.55, (0.9, 0, 0.7, 0.7))
        pflanze(st, x, EG + 0.8, z, 4.0, 1.15, 70 + i, True)
    for x, z, y in ((11.0, 118.6, EG), (33.0, 129.4, EG), (12.0, 129.4, OG), (57.0, 116.5, OG), (95.5, 130.8, OG)):
        st.stab("IStahl", (x, y, z), (x, y + 0.95, z), 0.2, 12 if st.s == 0 else 5, (0.9, 0, 0.3, 0.7))
        st.stab("IKissen", (x, y + 0.95, z), (x, y + 1.0, z), 0.17, 8, (0.9, 0, 0.3, 0.7))
    if st.s == 0:
        S = [(x, z) for x in np.arange(2.0, 48.0, 3.2) for z in (118.9, 129.1)]
        spots(st, S, DECKE_EG)
        spots(st, S, DECKE_OG)
        for q in (0.80, 0.94):
            S = [(M[0] + AUSSEN[0] * q * math.cos(w), M[1] + AUSSEN[1] * q * math.sin(w)) for w in np.arange(0, 2 * math.pi, 0.157)]
            spots(st, S, DECKE_EG)
            if q > 0.9:
                spots(st, S, DECKE_OG)


def fern(st):
    """Aus der Ferne verdecken Wände und Portal die Halle: nur ein Platzhalter für die gemeinsame Hülle"""
    st.quad("IDecke", [(0, 7.0, 118), (1, 7.0, 118), (1, 7.0, 119), (0, 7.0, 119)][::-1], UP, None, (1, 0, 0, 0.5))


def k_halle(k):
    k.eck("K", [(-9.6, rampe(-9.6), 118.2), (-9.6, rampe(-9.6), 129.8), (-2.5, EG, 129.8), (-2.5, EG, 118.2)])
    k.flaeche("K", [(-2.5, 130.5), (51.0, 130.5), (51.0, 117.5), (-2.5, 117.5)], EG)
    m, rw = LOCH_W[:2], LOCH_W[2:]
    n = 24
    E, K = ellipse(m, rw, n), eckig(-0.3, X1 + 1.5, Z0, Z1, m, n)

    def rund(A, B, y):
        for i in range(len(A) - 1):
            q = [(A[i][0], y, A[i][1]), (A[i + 1][0], y, A[i + 1][1]), (B[i + 1][0], y, B[i + 1][1]), (B[i][0], y, B[i][1])]
            k.eck("K", q[::-1])

    rund(E, K, OG)
    rund(E, K, DECKE_EG)
    for a, b in zip(E[:-1], E[1:]):
        Wand(k, a, b).recht("K", 0, math.dist(a, b), DECKE_EG, OG + 1.05)
    A, L = ellipse(M, AUSSEN, n), ellipse(M, LOCH, n)
    rund([M] * (n + 1), A, EG)
    rund(L, A, OG)
    rund(L, A, DECKE_EG)
    for a, b in zip(L[:-1], L[1:]):
        mi = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        oben = OG if mi[0] > M[0] + LOCH[0] * 0.9 else OG + 1.05
        Wand(k, a, b).recht("K", 0, math.dist(a, b), DECKE_EG, oben)
    for a, b in zip(A[:-1], A[1:]):
        mi = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if not (mi[0] < M[0] and Z0 + 0.5 < mi[1] < Z1 - 0.5):
            Wand(k, b, a).recht("K", 0, math.dist(a, b), EG - 0.3, 9.0)
    for a, b in (((0.0, Z0), (X1, Z0)), ((X1, Z1), (0.0, Z1))):
        Wand(k, a, b).recht("K", 0, X1, EG - 0.5, 9.0)
    for z0, z1 in ((Z0 - 3.6, 118.2), (129.8, Z1 + 3.6)):
        k.kasten("K", -1.6, 0.0, -3.5, 8.0, z0, z1)
    k.kasten("K", -1.6, 0.0, 0.72, 8.0, 118.2, 129.8)
    for z0, z1 in ((118.2, 119.4), (122.4, 125.6), (128.6, 129.8)):
        k.kasten("K", -5.56, -5.44, -3.0, 0.72, z0, z1)
    for z in (M[1] - 0.95, M[1] + 0.95):                    # Rolltreppen als Rampen mit Wangen
        x0, a0, a1, x1 = 82.9, 84.0, 93.5, 94.9
        for xa, ya, xb, yb in ((x0, EG + 0.03, a0, EG + 0.03), (a0, EG + 0.03, a1, OG + 0.03), (a1, OG + 0.03, x1, OG + 0.03)):
            k.eck("K", [(xa, ya, z + 0.5), (xb, yb, z + 0.5), (xb, yb, z - 0.5), (xa, ya, z - 0.5)])
            for s in (-0.62, 0.62):
                k.eck("K", [(xa, ya - 0.5, z + s), (xb, yb - 0.5, z + s), (xb, yb + 1.0, z + s), (xa, ya + 1.0, z + s)])
    for x in (64.5, 73.0, 81.5):
        k.kasten("K", x - 1.6, x - 0.7, EG, EG + 3.0, M[1] + 0.45, M[1] + 1.35)
    for x, z, y in ((6.0, 124.0, EG), (37.5, 124.0, EG), (42.5, 124.0, OG), (5.0, 124.0, OG), (53.5, 119.5, EG), (54.0, 130.0, OG), (100.5, 119.0, EG), (77.0, 113.2, OG), (77.5, 135.6, OG), (100.5, 131.0, OG)):
        k.kasten("K", x - 1.05, x + 1.05, y, y + 0.46, z - 1.05, z + 1.05)
        k.kasten("K", x - 0.42, x + 0.42, y, y + 1.9, z - 0.42, z + 0.42)
    for x, z in ((68.5, 127.6), (77.5, 121.4), (70.0, 121.0), (79.0, 128.2)):
        k.kasten("K", x - 0.55, x + 0.55, EG, EG + 2.5, z - 0.55, z + 0.55)


if __name__ == "__main__":
    bauen(sys.argv[1], {"elbe_halle": halle}, {"elbe_halle": k_halle})
