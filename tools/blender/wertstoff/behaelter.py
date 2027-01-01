"""Behälter der Wertstoffhöfe: Absetzmulden, Abrollcontainer, Rollbehälter, Gitterboxen. Maße nach DIN 30720, DIN 30722 und DIN EN 840,
Form und Beschriftung der orangen Mulden nach Straßenfotos vom Hammerweg (Mai 2026)."""
import numpy as np

from satz import BILD, FEST, GUMMI, KUNST, LACK, MATT, NUMMER, ROH, SCHWARZ, STAHL, WEISS, Teil, eins, farbe, v

L0, L1, B, HB = 1.80, 1.00, 0.86, 0.78          # halbe Länge oben und unten, halbe Breite, Höhe des Knicks der Seitenwand
L2 = L1 + (L0 - L1) * (HB - .12) / (1.10 - .12)


def _wanne(t, oben, fein):
    """Blechwanne einer Absetzmulde bis zur Oberkante oben"""
    lk = farbe(WEISS, LACK)
    lu = farbe(WEISS, LACK, .8)
    b = B - .05
    for s in (-1, 1):
        r = lambda p: p if s > 0 else [q * v(-1, 1, 1) for q in p[::-1]]          # noqa: E731
        t.eck(r([v(b, .12, L1), v(b, .12, -L1), v(b, HB, -L2), v(b, HB, L2)]), lu, [.55, .55, .9, .9] if s > 0 else [.9, .9, .55, .55])
        t.eck(r([v(b, HB, L2), v(b, HB, -L2), v(B, HB, -L2), v(B, HB, L2)]), farbe(WEISS, LACK, .45))
        t.eck(r([v(B, HB, L2), v(B, HB, -L2), v(B, 1.10, -L0), v(B, oben, -L0), v(B, oben, L0), v(B, 1.10, L0)]), lk)
        # Stirnseiten: unten schräg, oben senkrecht
        q = (lambda p: p) if s > 0 else (lambda p: [x * v(-1, 1, -1) for x in p])
        t.eck(q([v(-b, .12, L1), v(b, .12, L1), v(b, HB, L2), v(-b, HB, L2)]), lu, [.35, .35, .7, .7])
        t.eck(q([v(-B, HB, L2), v(B, HB, L2), v(B, 1.10, L0), v(-B, 1.10, L0)]), lk, [.7, .7, 1, 1])
        t.eck(q([v(-B, 1.10, L0), v(B, 1.10, L0), v(B, oben, L0), v(-B, oben, L0)]), lk)
    t.eck([v(-b, .12, -L1), v(b, .12, -L1), v(b, .12, L1), v(-b, .12, L1)], farbe(WEISS, ROH, .2))
    if not fein:
        return
    for s in (-1, 1):
        x = s * B
        t.kiste((x + s * .025, HB + .01, 0), (.07, .09, 2 * L2 + .05), lk)
        for z in (-.62, .62):
            t.kiste((x + s * .02, (HB + oben) / 2, z), (.05, oben - HB - .05, .09), lk)
        for z in (-.98, .98):                                   # Aufnahmezapfen mit Verstärkungsblech
            t.eck([v(x + s * .012, .84, z + s * .17), v(x + s * .012, .84, z - s * .17), v(x + s * .012, 1.24, z - s * .11), v(x + s * .012, 1.24, z + s * .11)], lk)
            t.walze((x, 1.05, z), (x + s * .13, 1.05, z), .045, farbe(STAHL, ROH), 10)
            t.walze((x + s * .13, 1.05, z), (x + s * .15, 1.05, z), .065, farbe(WEISS, LACK), 10)
        for z in (-1, 1):                                       # Sicken der schrägen Stirnwand
            a, e = v(s * .42, .16, z * (L1 + .03)), v(s * .42, 1.08, z * (L0 - .01))
            d = eins(e - a)
            t.kiste((a + e) / 2, (.08, np.linalg.norm(e - a), .045), lk, (1, 0, 0), d)
        t.kiste((s * .55, .06, 0), (.10, .12, 2 * L1 - .1), farbe(WEISS, ROH, .5), ohne=("y+",))


def _rand(t, oben, fein):
    lk = farbe(WEISS, LACK)
    for s in (-1, 1):
        t.kiste((s * (B - .01), oben, 0), (.135, .07, 2 * L0 + .1), lk, ohne=() if fein else ("y-",))
        t.kiste((0, oben, s * (L0 + .015)), (2 * B - .05, .07, .085), lk, ohne=("x-", "x+"))


def _innen(t, oben, tief=.14):
    b = B - .07
    f = farbe(WEISS, ROH)
    l = lambda y: L1 + (L0 - L1) * np.clip((y - .12) / .98, 0, 1) - .02          # noqa: E731
    lu, lo = l(tief), L0 - .02
    for s in (-1, 1):
        q = (lambda p: p) if s > 0 else (lambda p: [x * v(-1, 1, -1) for x in p])
        t.eck(q([v(b, tief, -lu), v(b, tief, lu), v(b, 1.10, lo), v(b, oben, lo), v(b, oben, -lo), v(b, 1.10, -lo)]), f, [.25, .25, .6, .9, .9, .6])
        t.eck(q([v(b, tief, lu), v(-b, tief, lu), v(-b, 1.10, lo), v(b, 1.10, lo)]), f, [.25, .25, .6, .6])
        t.eck(q([v(b, 1.10, lo), v(-b, 1.10, lo), v(-b, oben, lo), v(b, oben, lo)]), f, [.6, .6, .9, .9])
    t.eck([v(-b, tief, lu), v(b, tief, lu), v(b, tief, -lu), v(-b, tief, -lu)], f, [.25] * 4)


def _zier(t, oben, loecher=True):
    """Beschriftung, Warnstreifen, Lochreihe"""
    for s in (-1, 1):
        x = s * (B + .008)
        r = (0, 0, -s)
        y = HB + .16
        t.bild((x, y, s * 1.45), .46, .115, "warn", r, rand=40)
        t.bild((x, y + .22, s * 1.46), .56, .18, "nummer", r, art=NUMMER)
        t.bild((x, min(y + .30, oben - .28), -s * .16), .62, .40, "etikett", r)
        t.bild((x, oben - .24, s * .84), .19, .19, "rot", r)
        if loecher:
            for k in range(9):
                t.scheibe((x, oben - .13, s * .42 - s * k * .20), (s, 0, 0), .024, farbe(SCHWARZ, FEST))
        z = s * (L0 + .008)
        for e in (-1, 1):
            t.bild((e * (B - .10), 1.30, z), .34, .11, "warn", (0, 1, 0), (-s, 0, 0), rand=90)
        t.bild((0, 1.33, z), .60, .19, "nummer", (s, 0, 0), art=NUMMER)


def mulde(fein=True):
    """Offene Absetzmulde 7 m3: 3,6 m lang, 1,8 m breit, 1,5 m hoch"""
    t = Teil()
    _wanne(t, 1.52, fein)
    _rand(t, 1.52, fein)
    _innen(t, 1.55)
    if fein:
        _zier(t, 1.52)
    return t


def _giebel(t, trauf, first, dach, art, fein, rippen):
    """Satteldeckel, First längs. Die Dachhälften klappen seitlich auf"""
    f = farbe(dach, art)
    x, z = B + .07, L0 + .06
    for s in (-1, 1):
        q = (lambda p: p) if s > 0 else (lambda p: [e * v(-1, 1, -1) for e in p])
        t.eck(q([v(x, trauf, z), v(x, trauf, -z), v(.02, first, -z), v(.02, first, z)]), f)
        t.eck(q([v(x, trauf - .05, z), v(x, trauf - .05, -z), v(x, trauf, -z), v(x, trauf, z)]), f)
        t.eck([v(-x, trauf - .05, s * (L0 + .01)), v(x, trauf - .05, s * (L0 + .01)), v(x, trauf, s * (L0 + .01)), v(0, first, s * (L0 + .01)), v(-x, trauf, s * (L0 + .01))][::s], farbe(dach, art, .7))
        if fein:
            d = eins(v(s * x, trauf - first, 0))
            for k in range(rippen):
                zz = -z + .06 + (2 * z - .12) * k / (rippen - 1)
                m = (v(s * x, trauf, zz) + v(0, first, zz)) / 2 + v(0, .012, 0)
                t.kiste(m, (np.hypot(x, first - trauf) - .04, .03, .05), f, d, np.cross((0, 0, s), d), ohne=("y-",))
            for zz in (-1.1, 1.1):
                t.walze((s * (x + .02), trauf - .10, zz - .09), (s * (x + .02), trauf - .10, zz + .09), .014, farbe(STAHL, ROH), 6)
    if fein:
        t.walze((0, first + .01, -z), (0, first + .01, z), .025, f, 8)


def mulde_deckel(fein=True):
    """Geschlossene Absetzmulde 10 m3 mit Stahldeckel, 2,2 m hoch"""
    t = Teil()
    _wanne(t, 1.95, fein)
    _rand(t, 1.95, fein)
    _giebel(t, 2.01, 2.20, WEISS, LACK, fein, 5)
    if fein:
        _zier(t, 1.95, False)
        for s in (-1, 1):                                       # Einwurfklappe in der Seitenwand
            x = s * (B + .03)
            for z in (-.05, .85):
                t.kiste((x, 1.42, -s * z), (.03, .95, .05), farbe(WEISS, LACK, .9))
            for y in (1.12, 1.72):
                t.kiste((x + s * .01, y, s * .07), (.05, .07, .10), farbe(STAHL, ROH))
    return t


def mulde_kunst(fein=True):
    """Absetzmulde mit schwarzem Kunststoffdeckel"""
    t = Teil()
    _wanne(t, 1.52, fein)
    _rand(t, 1.52, fein)
    _giebel(t, 1.60, 1.98, (.020, .021, .022), FEST, fein, 13)
    if fein:
        _zier(t, 1.52)
        for s in (-1, 1):
            d = eins(v(s * .93, -.38, 0))
            n = np.cross((0, 0, 1), d)
            n = n if n[1] > 0 else -n
            m = v(s * .55, 1.98 - .38 * .55 / .93, .5) + n * .035
            t.eck([m - d * .05 * s + v(0, 0, .16), m + d * .05 * s + v(0, 0, .16), m + d * .05 * s - v(0, 0, .16), m - d * .05 * s - v(0, 0, .16)], farbe((.62, .46, .03), FEST))
    return t


AL, AB, AH = 3.25, 1.225, 2.35                 # Abrollcontainer: halbe Länge, halbe Breite, Höhe


def _roller(t, fein, zu=False):
    lk = farbe(WEISS, LACK)
    for s in (-1, 1):
        t.kiste((s * .53, .11, 0), (.07, .18, 2 * AL - .2), farbe(WEISS, LACK, .6))
        t.walze((s * .78, .15, AL - .30), (s * .98, .15, AL - .30), .15, farbe(STAHL, ROH, .6), 12 if fein else 6)
        t.walze((s * .78, .12, -AL + .45), (s * .98, .12, -AL + .45), .11, farbe(STAHL, ROH, .6), 12 if fein else 6)
    if fein:
        # Aufnahmebügel an der Stirnseite
        for s in (-1, 1):
            t.kiste((s * .30, .95, -AL - .05), (.10, 1.50, .09), lk)
        t.walze((-.34, 1.57, -AL - .12), (.34, 1.57, -AL - .12), .028, farbe(STAHL, ROH), 8)
        t.kiste((0, 1.68, -AL - .05), (.70, .10, .09), lk)


def _kasten(t, fein, dach):
    lk, lo = farbe(WEISS, LACK), AH
    for s in (-1, 1):
        x = s * AB
        q = (lambda p: p) if s > 0 else (lambda p: [e * v(-1, 1, -1) for e in p])
        t.eck(q([v(AB, .22, AL), v(AB, .22, -AL), v(AB, lo, -AL), v(AB, lo, AL)]), lk, [.6, .6, 1, 1])
        t.eck(q([v(-AB, .22, AL), v(AB, .22, AL), v(AB, lo, AL), v(-AB, lo, AL)]), lk, [.6, .6, 1, 1])
        t.kiste((x + s * .03, lo - .05, 0), (.13, .12, 2 * AL + .12), lk)
        t.kiste((x + s * .025, .27, 0), (.10, .12, 2 * AL + .02), farbe(WEISS, LACK, .7))
        t.kiste((0, lo - .05, s * (AL + .02)), (2 * AB - .05, .12, .10), lk, ohne=("x-", "x+"))
        if fein:
            n = 10
            for k in range(n + 1):
                z = -AL + .05 + (2 * AL - .1) * k / n
                t.kiste((x + s * .035, (lo + .27) / 2, z), (.07, lo - .42, .075), lk, ohne=("y-", "y+", "x-" if s > 0 else "x+"))
    t.eck([v(-AB, .22, -AL), v(AB, .22, -AL), v(AB, .22, AL), v(-AB, .22, AL)], farbe(WEISS, ROH, .15))
    if dach:
        t.eck([v(-AB, lo + .01, AL), v(AB, lo + .01, AL), v(AB, lo + .01, -AL), v(-AB, lo + .01, -AL)], farbe(WEISS, LACK, .95))
        if fein:
            for k in range(9):
                t.kiste((0, lo + .03, -AL + .4 + k * .72), (2 * AB - .1, .05, .10), lk, ohne=("y-", "x-", "x+"))
    else:
        b, l, f = AB - .02, AL - .02, farbe(WEISS, ROH)
        for s in (-1, 1):
            q = (lambda p: p) if s > 0 else (lambda p: [e * v(-1, 1, -1) for e in p])
            t.eck(q([v(b, .28, -l), v(b, .28, l), v(b, lo, l), v(b, lo, -l)]), f, [.2, .2, .9, .9])
            t.eck(q([v(b, .28, l), v(-b, .28, l), v(-b, lo, l), v(b, lo, l)]), f, [.2, .2, .9, .9])
        t.eck([v(-b, .28, l), v(b, .28, l), v(b, .28, -l), v(-b, .28, -l)], f, [.2] * 4)
    if fein:
        # Flügeltür hinten: Mittelholm, Verriegelung, Bänder
        z = AL + .03
        for x in (-1.10, -.10, .10, 1.10):
            t.kiste((x, 1.25, z), (.09, 1.95, .05), lk)
        for y in (.55, 1.25, 1.95):
            t.kiste((0, y, z), (2.20, .07, .04), lk)
        t.walze((.0, .35, z + .05), (.0, 2.2, z + .05), .022, farbe(STAHL, ROH), 8)
        t.kiste((.18, 1.05, z + .07), (.42, .035, .03), farbe(STAHL, ROH))
        for s in (-1, 1):
            t.bild((s * 1.16, 1.3, z + .035), .70, .12, "warn", (0, 1, 0), (-1, 0, 0), rand=40)
            x = s * (AB + .078)
            t.bild((x, 1.75, s * .33 * 3.2), .95, .30, "nummer", (0, 0, -s), art=NUMMER)
            t.bild((x, 1.55, -s * 1.3), .72, .46, "etikett", (0, 0, -s))
            for e in (-1, 1):
                t.bild((x, .62, e * (AL - .42)), .55, .12, "warn", (0, 0, -s), rand=40)


def abroll(fein=True):
    """Offener Abrollcontainer: 6,5 m lang, 2,45 m breit, 2,35 m hoch"""
    t = Teil()
    _roller(t, fein)
    _kasten(t, fein, False)
    return t


def presse(fein=True):
    """Abrollcontainer als Presse: vorn der Schacht mit Aggregat, dahinter der geschlossene Kasten"""
    t = Teil()
    _roller(t, fein)
    _kasten(t, fein, True)
    if fein:
        for s in (-1, 1):                       # Einwurfschacht: dunkle Öffnung mit Rahmen in der Seitenwand
            x = s * (AB + .075)
            q = (0, 0, -s)
            m = v(x, 1.45, -2.25)
            r, o = v(*q) * .72, v(0, .48, 0)
            t.eck([m - r - o, m + r - o, m + r + o, m - r + o], farbe((.01, .01, .01), FEST))
            for d in (-1, 1):
                t.kiste(m + r * d, (.06, 1.06, .07), farbe((.62, .46, .03), FEST))
                t.kiste(m + o * d, (.06, .07, 1.50), farbe((.62, .46, .03), FEST))
            t.kiste((s * (AB + .14), 1.15, -1.10), (.16, .55, .40), farbe((.32, .33, .34), FEST))
            t.walze((s * (AB + .22), 1.28, -1.10), (s * (AB + .245), 1.28, -1.10), .035, farbe((.5, .02, .02), FEST), 8)
    return t


def _gross(t, fein, koerper):
    """Rumpf eines Rollbehälters 1100 l: 1,37 m breit, 1,07 m tief"""
    f, fu = koerper, tuple(np.array(koerper[:3]) * .62) + (koerper[3],)
    ob, un = (.66, .50), (.56, .40)
    y0, y1 = .24, 1.16
    e = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for k in range(4):
        a, b = e[k], e[(k + 1) % 4]
        p = [v(a[0] * un[0], y0, a[1] * un[1]), v(b[0] * un[0], y0, b[1] * un[1]), v(b[0] * ob[0], y1, b[1] * ob[1]), v(a[0] * ob[0], y1, a[1] * ob[1])][::-1]
        t.eck(p, np.array([f, f, fu, fu]))
    t.eck([v(-un[0], y0, -un[1]), v(un[0], y0, -un[1]), v(un[0], y0, un[1]), v(-un[0], y0, un[1])], farbe(SCHWARZ, FEST, .5))
    for s in (-1, 1):
        t.kiste((0, y1, s * ob[1]), (2 * ob[0] + .05, .09, .06), f)
        t.kiste((s * ob[0], y1, 0), (.06, .09, 2 * ob[1]), f)
        if fein:
            for x in (-.34, 0, .34):
                t.kiste((x, .72, s * (un[1] + (ob[1] - un[1]) * .52 + .006)), (.07, .74, .03), f, uy=(0, .92, s * .10))
            t.walze((s * ob[0], 1.02, 0), (s * (ob[0] + .09), 1.02, 0), .026, farbe(STAHL, FEST), 8)
            t.walze((s * (ob[0] + .035), .96, -.34), (s * (ob[0] + .035), .96, .34), .014, farbe(STAHL, FEST), 6)
    for sx in (-1, 1):
        for sz in (-1, 1):
            if fein:
                t.kiste((sx * .44, .215, sz * .30), (.10, .05, .12), farbe(STAHL, FEST, .7))
                t.walze((sx * .44 - .022, .10, sz * .33), (sx * .44 + .022, .10, sz * .33), .10, farbe(GUMMI, FEST), 12)
            else:
                t.kiste((sx * .44, .12, sz * .32), (.05, .22, .18), farbe(GUMMI, FEST))


def tonne(fein=True):
    """240-l-Tonne auf zwei Rädern, 0,58 m breit, 0,73 m tief, 1,07 m hoch, ganz in der Farbe der Instanz"""
    t = Teil()
    f = farbe(WEISS, KUNST)
    fu = tuple(np.array(f[:3]) * .66) + (f[3],)
    e = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    o = [v(a * .285, .98, b * .33 - .01) for a, b in e]
    u = [v(a * .225, .05, b * .24 + .01) for a, b in e]
    for k in range(4):
        q = (k + 1) % 4
        t.eck([u[k], u[q], o[q], o[k]][::-1], np.array([f, f, fu, fu]))
    t.kiste((0, .985, -.005), (.60, .05, .70), f)
    t.eck([v(-.29, 1.01, .34), v(.29, 1.01, .34), v(.27, 1.065, .0), v(-.27, 1.065, .0)], f)
    t.eck([v(-.27, 1.065, .0), v(.27, 1.065, .0), v(.29, 1.01, -.36), v(-.29, 1.01, -.36)], f)
    if fein:
        for s in (-1, 1):
            t.eck([v(s * .29, 1.01, -.36), v(s * .27, 1.065, 0), v(s * .29, 1.01, .34)][::-s], f)
            t.walze((s * .235, .10, .27), (s * .285, .10, .27), .10, farbe(GUMMI, FEST), 12)
            t.kiste((s * .20, 1.00, .385), (.04, .04, .09), f)
        t.walze((-.22, 1.00, .42), (.22, 1.00, .42), .016, f, 6)
        t.kiste((0, .62, -.305), (.30, .46, .02), f, uy=(0, 1, -.16))
    return t


def rollbehaelter(fein=True):
    """1100-l-Behälter mit rundem Schiebedeckel, ganz in der Farbe der Instanz"""
    t = Teil()
    lk = farbe(WEISS, KUNST)
    _gross(t, fein, lk)
    n = 10 if fein else 4
    w = np.linspace(0, np.pi, n + 1)
    R = lambda a: v(0, 1.18 + .30 * np.sin(a), .54 * np.cos(a))          # noqa: E731
    N = lambda a: eins(v(0, .54 * np.sin(a), .29 * np.cos(a)))          # noqa: E731
    x = .70
    for i in range(n):
        p = [R(w[i]) + v(x, 0, 0), R(w[i + 1]) + v(x, 0, 0), R(w[i + 1]) - v(x, 0, 0), R(w[i]) - v(x, 0, 0)]
        t.vieleck("Satz", p[::1], lk, [(0, 0), (0, .2), (1, .2), (1, 0)], np.array([N(w[i]), N(w[i + 1]), N(w[i + 1]), N(w[i])]))
    for s in (-1, 1):
        q = [R(a) + v(s * x, 0, 0) for a in w]
        t.eck(q[::-1] if s > 0 else q, lk)
    if fein:
        for xx in (-.45, -.15, .15, .45):
            for i in range(1, n - 1):
                a, b = R(w[i]), R(w[i + 1])
                m = (a + b) / 2 + N((w[i] + w[i + 1]) / 2) * .008
                t.kiste(m + v(xx, 0, 0), (.05, .02, np.linalg.norm(b - a) * 1.02), lk, (1, 0, 0), N((w[i] + w[i + 1]) / 2), ohne=("y-",))
        t.kiste((0, 1.24, -.57), (.9, .035, .05), lk)
    return t


def rollbehaelter_gelb(fein=True):
    """1100-l-Behälter für Altglas: Flachdeckel aus zwei gelben Klappen, Einwurföffnungen"""
    t = Teil()
    _gross(t, fein, farbe(WEISS, KUNST))
    gelb = farbe((.60, .47, .03), FEST)
    for s in (-1, 1):
        t.kiste((s * .355, 1.24, 0), (.67, .06, 1.10), gelb)
        if fein:
            for z in (-.30, 0, .30):
                t.kiste((s * .355, 1.285, z), (.60, .035, .09), gelb, ohne=("y-",))
            t.walze((s * .355, 1.27, -.30), (s * .355, 1.31, -.30), .09, farbe(SCHWARZ, FEST), 10)
    if fein:
        t.bild((0, .80, -.487), .46, .27, "glas", (-1, 0, 0), eins((0, 1, -.1)))
        t.bild((0, .80, .487), .46, .27, "glas", (1, 0, 0), eins((0, 1, .1)))
    return t


def kleider(fein=True):
    """Altkleidercontainer: 1,15 m breit, 2,15 m hoch, Rahmen in der Farbe der Instanz"""
    t = Teil()
    lk = farbe(WEISS, LACK)
    t.kiste((0, 1.10, 0), (1.15, 2.06, 1.12), lk, ohne=("z-",))
    t.eck([v(.575, .07, -.56), v(-.575, .07, -.56), v(-.575, 1.50, -.56), v(.575, 1.50, -.56)], lk)
    # Einwurf: zurückliegende Trommel unter dem Vordach
    t.eck([v(.575, 1.50, -.56), v(-.575, 1.50, -.56), v(-.575, 1.62, -.22), v(.575, 1.62, -.22)], lk, [1, 1, .5, .5])
    t.eck([v(.575, 1.62, -.22), v(-.575, 1.62, -.22), v(-.575, 2.00, -.30), v(.575, 2.00, -.30)], farbe((.02, .02, .02), FEST))
    t.kiste((0, 2.065, -.43), (1.15, .13, .26), lk)
    if fein:
        for s in (-1, 1):
            t.eck([v(s * .575, 1.50, -.56), v(s * .575, 1.62, -.22), v(s * .575, 2.00, -.30), v(s * .575, 2.00, -.56)][::s], lk, doppelt=True)
            t.kiste((s * .60, .25, 0), (.05, .12, .9), lk)
        t.kiste((0, .80, -.575), (.94, 1.20, .03), farbe((.030, .115, .060), FEST), ohne=("z+",))
        t.bild((0, .95, -.593), .52, .65, "tafel", (-1, 0, 0), art=BILD, zelle=7)
        t.walze((-.40, 1.72, -.33), (.40, 1.72, -.33), .016, farbe(STAHL, FEST), 6)
    return t


def gitterbox(fein=True, inhalt=True):
    """Gitterbox für Elektrogeräte: 1,24 x 0,84 x 0,97 m, gefüllt mit Kleingeräten"""
    t = Teil()
    st = farbe((.20, .21, .21), ROH)
    bx, bz, h = .62, .42, .97
    for sx in (-1, 1):
        for sz in (-1, 1):
            t.kiste((sx * (bx - .025), .53, sz * (bz - .025)), (.05, .88, .05), st)
            t.kiste((sx * (bx - .06), .05, sz * (bz - .06)), (.12, .10, .12), st)
    for y in (.13, .55, h):
        for s in (-1, 1):
            t.kiste((0, y, s * (bz - .02)), (2 * bx, .045, .035), st)
            t.kiste((s * (bx - .02), y, 0), (.035, .045, 2 * bz), st)
    t.kiste((0, .13, 0), (2 * bx - .05, .03, 2 * bz - .05), farbe((.16, .11, .07), MATT))
    if fein:
        for s in (-1, 1):
            for k in range(1, 20):
                t.kiste((-bx + 2 * bx * k / 20, .55, s * (bz - .015)), (.006, .84, .006), st, ohne=("y-", "y+"))
            for k in range(1, 14):
                t.kiste((s * (bx - .015), .55, -bz + 2 * bz * k / 14), (.006, .84, .006), st, ohne=("y-", "y+"))
            for k in range(1, 8):
                t.kiste((0, .13 + k * .105, s * (bz - .012)), (2 * bx, .006, .006), st, ohne=("x-", "x+"))
                t.kiste((s * (bx - .012), .13 + k * .105, 0), (.006, .006, 2 * bz), st, ohne=("z-", "z+"))
    if inhalt:
        z = np.random.default_rng(5)
        ton = [(.55, .55, .53), (.40, .40, .39), (.05, .05, .055), (.62, .60, .54), (.10, .11, .13), (.30, .31, .33), (.45, .12, .08)]
        for k in range(26 if fein else 7):
            g = z.uniform(.16, .42, 3) if fein else z.uniform(.34, .5, 3)
            m = v(z.uniform(-.40, .40), z.uniform(.28, .92), z.uniform(-.23, .23))
            w = z.uniform(-.5, .5)
            t.kiste(m, g, farbe(ton[k % len(ton)], FEST, .45 + .55 * m[1]), (np.cos(w), z.uniform(-.2, .2), np.sin(w)), (0, 1, 0))
    return t


def ibc(fein=True):
    """Weißer Tankbehälter auf Palette mit Rohrkäfig: 1,2 x 1,0 x 1,15 m"""
    t = Teil()
    t.kiste((0, .66, 0), (1.10, .92, .92), farbe((.58, .59, .57), FEST))
    t.kiste((0, .09, 0), (1.20, .16, 1.00), farbe((.05, .05, .05), FEST))
    t.walze((0, 1.12, 0), (0, 1.16, 0), .09, farbe((.5, .03, .03), FEST), 8)
    st = farbe((.36, .37, .37), ROH)
    for y in ((.30, .55, .80, 1.04) if fein else (.42, 1.0)):
        for s in (-1, 1):
            t.kiste((0, y, s * .49), (1.20, .022, .022), st)
            t.kiste((s * .59, y, 0), (.022, .022, .98), st)
    if fein:
        for s in (-1, 1):
            for k in range(6):
                t.kiste((-.55 + k * .22, .65, s * .485), (.02, .96, .02), st, ohne=("y-",))
                t.kiste((s * .585, .65, -.45 + k * .18), (.02, .96, .02), st, ohne=("y-",))
    return t
