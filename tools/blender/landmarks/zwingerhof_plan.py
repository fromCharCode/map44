"""Grundriss des Zwingerhofs: Becken, Rasenfelder, Ornamentlinien und Plattenwege.

Vermessen aus dem Senkrechtluftbild (Becken, 20 cm Auflösung), entzerrten Schrägluftbildern (2014 und während der Hofsanierung) und einem
Foto vom Kronentor. Der Hof ist spiegelsymmetrisch zu zwei Achsen: u läuft vom Semperbau zum
Kronentor, v vom Glockenspiel- zum Wallpavillon. Deshalb stehen hier nur die Formen eines Viertels.

Aufruf ohne Blender: python3 zwingerhof_plan.py <ziel.json> schreibt die Rasenfelder in Spielkoordinaten.
"""
import json
import math
import sys

MITTE = (4.8, 50.6)                       # Achsenkreuz in Modellkoordinaten von zwinger.glb
BOGENMITTE = (12.9, 12.9)                 # Mittelpunkt der einspringenden Beckenbögen (u, v), Radius 4,1
HOF_Y = -2.22                             # Spielhöhe des Hofs (landmarks.gd, HOF_Y)
RASEN_Y = HOF_Y + 0.10                    # Oberkante Erde in den Feldern, die Einfassung steht bündig
ORT = (280.0, -240.0, math.radians(-150.4))


def _einheit(x, y):
    n = math.hypot(x, y)
    return x / n, y / n


# Beide Achsen sind gemessen: Durchgang Semperbau bis Kronentor, Glockenspiel- bis Wallpavillon
U = _einheit(138.2, -4.8)
V = _einheit(4.1, 203.0)


def modell(p):
    """Hofachsen (u, v) nach Modellkoordinaten (x, z)"""
    return MITTE[0] + p[0] * U[0] + p[1] * V[0], MITTE[1] + p[0] * U[1] + p[1] * V[1]


def welt(p):
    """Hofachsen (u, v) nach Spielkoordinaten (x, z)"""
    x, z = modell(p)
    c, s = math.cos(ORT[2]), math.sin(ORT[2])
    return ORT[0] + x * c + z * s, ORT[1] - x * s + z * c


def bogen(a, m, b, n=8):
    """Kreisbogen durch drei Punkte"""
    (ax, ay), (mx, my), (bx, by) = a, m, b
    d = 2 * (ax * (my - by) + mx * (by - ay) + bx * (ay - my))
    q = [ax * ax + ay * ay, mx * mx + my * my, bx * bx + by * by]
    cx = (q[0] * (my - by) + q[1] * (by - ay) + q[2] * (ay - my)) / d
    cy = (q[0] * (bx - mx) + q[1] * (ax - bx) + q[2] * (mx - ax)) / d
    r = math.hypot(ax - cx, ay - cy)
    w = [math.atan2(y - cy, x - cx) for x, y in (a, m, b)]
    for i in (1, 2):
        w[i] = w[i - 1] + (w[i] - w[i - 1] + math.pi) % (2 * math.pi) - math.pi
    return [(cx + r * math.cos(w[0] + (w[2] - w[0]) * i / (n - 1)), cy + r * math.sin(w[0] + (w[2] - w[0]) * i / (n - 1))) for i in range(n)]


def spiegel(ps):
    """an der Diagonale u = v"""
    return [(y, x) for x, y in reversed(ps)]


def kreis(c, r, n=24, ry=None):
    return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + (ry or r) * math.sin(2 * math.pi * i / n)) for i in range(n)]


def glatt(ps, n=3, knick=38):
    """weiche Kurve durch alle Punkte (Catmull-Rom), Ecken über knick Grad bleiben Ecken"""
    def richtung(a, b):
        return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    ecke = [True] + [abs((richtung(b, c) - richtung(a, b) + 180) % 360 - 180) > knick for a, b, c in zip(ps, ps[1:], ps[2:])] + [True]
    out = [ps[0]]
    for i in range(len(ps) - 1):
        b, c = ps[i], ps[i + 1]
        a = (2 * b[0] - c[0], 2 * b[1] - c[1]) if ecke[i] else ps[i - 1]
        d = (2 * c[0] - b[0], 2 * c[1] - b[1]) if ecke[i + 1] else ps[i + 2]
        for k in range(1, n + 1):
            t = k / n
            out.append(tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - e) * t * t + (3 * q - p - 3 * r + e) * t ** 3) for p, q, r, e in zip(a, b, c, d)))
    return out


# Außenkante des Beckenrands (Viertel u > 0, v > 0)
_halb = [(13.5, 5.8), (23.7, 5.8), (25.1, 8.4), (23.5, 12.8)]
BECKEN = bogen((8.8, 12.9), (9.8, 9.8), (12.9, 8.8)) + _halb + bogen((23.2, 14.6), (20.0, 20.0), (14.6, 23.2)) + spiegel(_halb)

# Innenseite des Rasenviertels: Ecke, Schwung, tief eingezogener Haken und runde Zunge bis zur Mündung der Ornamentlinie. Entzerrt aus
# einem Foto vom Kronentor (beide Hälften gemittelt, rund 30 cm genau); das Muster ist zur Diagonale u = v spiegelgleich
_rand = [(28.95, 6.2), (28.63, 7.35), (28.1, 9.35), (27.4, 11.35), (26.35, 13.45), (26.55, 14.35), (26.58, 15.35), (26.45, 16.35), (26.0, 17.35), (25.25, 18.35),
         (24.65, 18.8), (24.3, 18.5), (23.75, 18.22), (23.2, 18.18), (22.65, 18.42), (22.22, 18.92), (22.02, 19.6), (22.08, 20.25), (22.36, 20.92)]
_rand = glatt(_rand)
_nase = [(22.36, 21.28), (22.05, 21.05), (21.6, 20.96), (21.25, 21.02)]
_nase = glatt(_nase + [_nase[-1][::-1]])[:-1]
VIERTEL = ([(6.2, 38.2)] + [(v, u) for u, v in _rand] + [(v, u) for u, v in _nase] + _nase[::-1] + _rand[::-1] + [(41.6, 6.2), (41.6, 8.0), (44.0, 8.0)]
           + bogen((44.0, 33.8), (39.4, 35.4), (37.0, 39.7), 10) + [(12.8, 39.7), (12.8, 38.2)])

# Rundbeet und Kranz: Der Kranz besteht aus kleinen Bögen, die nach außen ausbauchen, und trifft auf beiden Seiten die umlaufende Linie
BEET = (23.0, 23.0)
KRANZ = (24.1, 24.1)
_KNOTEN = (26.75, 19.45)


def _kranz(n=10):
    w0 = math.atan2(_KNOTEN[1] - KRANZ[1], _KNOTEN[0] - KRANZ[0])
    w1 = math.pi / 2 - w0
    p = lambda w, r: (KRANZ[0] + r * math.cos(w), KRANZ[1] + r * math.sin(w))
    r = [5.35 + .55 * min(1.0, i * 1.5 / n, (n - i) * 1.5 / n) for i in range(n + 1)]
    ps, spitzen = [], []
    for i in range(n):
        a, b = w0 + (w1 - w0) * i / n, w0 + (w1 - w0) * (i + 1) / n
        ps += bogen(p(a, r[i]), p((a + b) / 2, (r[i] + r[i + 1]) / 2 + .55), p(b, r[i + 1]), 7)[0 if i == 0 else 1:]
        if i:
            spitzen.append(p(a, r[i]))
    return ps, spitzen


_bogen, _spitzen = _kranz()
# Die Linie läuft in 1,9 m Abstand um das ganze Viertel, folgt innen den Schwüngen und mündet beiderseits der Nase in den Splitt
_linie = [(22.3, 21.1), (22.8, 21.12), (23.35, 21.14), (24.35, 21.08), (25.35, 20.65), (26.2, 19.98), _KNOTEN, (27.3, 18.4), (27.85, 17.35), (28.25, 16.3), (28.38, 15.35),
          (28.35, 14.35), (28.2, 13.5), (28.75, 12.35), (29.35, 10.85), (29.95, 9.3), (30.4, 8.05)]
_linie = glatt(_linie)
_umlinie = (_linie + [(39.9, 8.05), (39.9, 9.8), (42.2, 9.8)] + bogen((42.2, 32.4), (38.2, 34.2), (35.5, 37.9), 9) + [(14.6, 37.9), (14.6, 36.4), (8.05, 36.4)]
            + [(v, u) for u, v in _linie[::-1]])

# Ornamentlinien aus rotem Splitt [Breite, Punkte]
LINIEN = [(0.36, _umlinie), (0.34, _bogen)]
# schmale Keile von den Spitzen des Kranzes zum Rundbeet hin
KEILE = [[(q[0] + (BEET[0] - q[0]) * a + (q[1] - BEET[1]) * b / 5.5, q[1] + (BEET[1] - q[1]) * a - (q[0] - BEET[0]) * b / 5.5) for a, b in ((.03, .11), (.42, .025), (.42, -.025), (.03, -.11))]
         for q in _spitzen]

# Randbeete vor Semperbau (u < 0) und Langgalerie (u > 0), je zu beiden Seiten der Querachse
# Vor dem Semperbau liegt das Gelände 1,4 m höher (Geländemodell und Foto vom Kronentor): eine schmale Terrasse vor der Wand, in der
# Mitte eine breite Freitreppe, beiderseits Rasen, der als Böschung zum Hof abfällt. Vom flachen Fuß der Böschung an wachsen Halme
TERRASSE_Y = -0.73
RAND_SEMPER = [(55.6, 10.6), (54.0, 10.6), (54.0, 17.9), (55.6, 17.9)]
RAND_LANG = [(56.2, 11.4), (54.0, 11.4)] + bogen((54.0, 11.4), (51.7, 12.4), (50.9, 14.8), 5)[1:] + [(50.9, 34.0)] + bogen((50.9, 34.0), (51.7, 36.2), (54.0, 37.2), 5)[1:] + [(56.2, 37.2)]
# Beete vor dem Glockenspielpavillon: zwei Felder mit eingezogenen Seiten, dazwischen ein Oval
GLOCKE_1 = ([(6.0, 52.6), (6.6, 52.0), (9.2, 52.0), (9.7, 54.4), (10.3, 52.0), (12.7, 52.0), (13.3, 54.4), (13.8, 52.0), (16.4, 52.0), (17.0, 52.6), (17.0, 65.2)]
            + bogen((17.0, 65.2), (13.6, 64.3), (11.5, 61.8), 5)[1:] + bogen((11.5, 61.8), (9.4, 64.3), (6.0, 65.2), 5)[1:])
GLOCKE_2 = kreis((11.5, 70.3), 5.4, 28, 3.6)
GLOCKE_3 = ([(17.0, 75.4), (17.0, 84.6), (15.6, 87.2), (12.8, 88.0), (10.2, 88.0), (7.4, 87.2), (6.0, 84.6), (6.0, 75.4)]
            + bogen((6.0, 75.4), (9.4, 76.3), (11.5, 78.8), 5)[1:] + bogen((11.5, 78.8), (13.6, 76.3), (17.0, 75.4), 5)[1:-1])

# Glatte graubeige Wege: Achsenkreuz mit abgeschrägter Mitte, Vorplätze an Semperbau und Wallpavillon
PLATTEN = [
    [(-56.0, -2.4), (-6.5, -2.4), (-2.4, -6.5), (-2.4, -90.0), (2.4, -90.0), (2.4, -6.5), (6.5, -2.4), (50.0, -2.4), (50.0, 2.4), (6.5, 2.4), (2.4, 6.5),
     (2.4, 38.2), (8.0, 42.0), (10.6, 44.4), (11.3, 46.2), (11.3, 50.3), (-2.4, 50.3), (-2.4, 6.5), (-6.5, 2.4), (-56.0, 2.4)],
]


def gespiegelt(ps, su, sv):
    q = [(x * su, y * sv) for x, y in ps]
    return q if su * sv > 0 else q[::-1]


def streifen(ps, b):
    """Polygon um eine offene Linie der Breite b, Ecken auf Gehrung"""
    li, re = [], []
    for i, p in enumerate(ps):
        t0 = _einheit(p[0] - ps[i - 1][0], p[1] - ps[i - 1][1]) if i else None
        t1 = _einheit(ps[i + 1][0] - p[0], ps[i + 1][1] - p[1]) if i < len(ps) - 1 else None
        t0, t1 = t0 or t1, t1 or t0
        n = _einheit(-(t0[1] + t1[1]), t0[0] + t1[0])
        m = b / 2 / max(-n[0] * t0[1] + n[1] * t0[0], .45)
        li.append((p[0] + n[0] * m, p[1] + n[1] * m))
        re.append((p[0] - n[0] * m, p[1] - n[1] * m))
    return li + re[::-1]


def rasen():
    """[(Name, Umriss, [Aussparungen])] in Hofachsen"""
    out = []
    loecher = [kreis(BEET, 1.2, 24)] + [streifen(p, b) for b, p in LINIEN] + KEILE
    for su, a in ((1, 'Kronentor'), (-1, 'Semperbau')):
        for sv, b in ((-1, 'Glockenspiel'), (1, 'Wall')):
            out.append((f'Viertel {a}/{b}', gespiegelt(VIERTEL, su, sv), [gespiegelt(l, su, sv) for l in loecher]))
    for sv in (-1, 1):
        out.append(('Randbeet Semperbau', gespiegelt(RAND_SEMPER, -1, sv), []))
        out.append(('Randbeet Langgalerie', gespiegelt(RAND_LANG, 1, sv), []))
    for su in (-1, 1):
        for f in (GLOCKE_1, GLOCKE_2, GLOCKE_3):
            out.append(('Beet Glockenspiel', gespiegelt(f, su, -1), []))
    return out


def schreiben(ziel):
    r = lambda ps: [[round(c, 3) for c in welt(p)] for p in ps]
    d = {
        'beschreibung': 'Rasenfelder im Zwingerhof in Spielkoordinaten [x, z, Höhe]. Halme nur innerhalb von umriss und außerhalb aller aussparungen (Splittlinien und Rundbeete).',
        'quelle': 'tools/blender/landmarks/zwingerhof_plan.py',
        'hoehe': round(RASEN_Y, 3),
        'felder': [{'name': n, 'umriss': [[*q, round(RASEN_Y, 3)] for q in r(u)], 'aussparungen': [r(l) for l in ls]} for n, u, ls in rasen()],
    }
    with open(ziel, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=None, separators=(',', ':'))
    return d


if __name__ == '__main__':
    print(len(schreiben(sys.argv[1])['felder']), 'Felder')
