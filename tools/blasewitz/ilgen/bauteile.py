"""Bauteile der Villa Ilgen: Gesimse, Fenster mit Verdachung, Konsolen, Giebel, Balustrade. s ist die Stufe (0 nah, 1 mittel, 2 fern)."""
from netz import *  # noqa: F401,F403
from saeule import _umlauf
from bau import fernscheibe

PUTZ, STEIN, ALT, STUFE = "Putz#e5e3de", "Stein#c2b59f", "Altstein#857c6b", "Altstein#3f3935"
GEBAELK, SCHAFT = "Stein#cdc6b8", "Stein#c8b99d"       # Gebälk fast weiß, Säulen gelblicher als die Gewände (Foto 20040331240DR)
SCHIEFER, ZINK, BLECH, HOLZ, GLAS = "Schiefer#424851", "Blechgrau", "Blech", "Fensterweiss", "GlasHaus"
F = st(0.38, 0.0)
FD = st(0.95, 0.0)              # verwitterte Kranzplatte
BILDWERK = None                 # setzt villa.py, siehe bildwerk.py


def mulde(p, q, k=4, hohl=False):
    """Viertelbogen zwischen zwei Profilpunkten, gewölbt oder gekehlt"""
    (a0, y0), (a1, y1) = p, q
    o = []
    for i in range(k + 1):
        f = i / k * math.pi / 2
        o.append((a0 + (a1 - a0) * math.sin(f), y0 + (y1 - y0) * (1 - math.cos(f))) if not hohl else (a0 + (a1 - a0) * (1 - math.cos(f)), y0 + (y1 - y0) * math.sin(f)))
    return o


def karnies(p, q, k=3):
    """steigendes Karnies: unten gekehlt, oben gewölbt"""
    m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    return mulde(p, m, k, True)[:-1] + mulde(m, q, k)[0:]


def ring(n, mat, pts, prof, farbe=F, offen=False, knick=34.0):
    """Profil [(Ausladung, Höhe)] um einen Grundriss [(x, z)], von außen gesehen links nach rechts"""
    P = np.asarray(pts, float)
    k = len(P)
    d = E(np.diff(np.vstack([P, P[:1]]), axis=0))
    q = np.c_[-d[:, 1], d[:, 0]]
    m = []
    for i in range(k):
        a, b = q[i - 1], q[i]
        if offen and i in (0, k - 1):
            a = b = q[0] if i == 0 else q[k - 2]
        m.append((a + b) / (1 + a @ b))
    m = np.array(m)
    if not offen:
        P, m = np.vstack([P, P[:1]]), np.vstack([m, m[:1]])
    G = np.array([[(p[0] + w[0] * a, y, p[1] + w[1] * a) for p, w in zip(P, m)] for a, y in prof])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    gitter(n, mat, G, farbe, False, knick, uv=np.stack(np.meshgrid(L, [y for _, y in prof]), 2))


def spiegel(n, mat, R, x0, x1, y0, y1, b=0.02, tief=0.012, t=0.0, farbe=F):
    """vertieftes Feld mit Rahmenleiste"""
    kehlung(n, mat, R, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(0, tief), (b * 0.3, tief), (b, 0.0)], farbe, True, False, t=t)


def konsole(n, R, x, y0, y1, b, vor, s=0, mat=STEIN, t=0.0):
    """Geschwungene Konsole: oben weit vorstehend und eingerollt, unten kleine Gegenrolle; Seiten mit Schnecken, vorn ein Blatt"""
    h = y1 - y0
    if s:
        return block(n, mat, R, x - b / 2, x + b / 2, y0 + 0.2 * h, y1, vor * 0.8, F, t)
    # Umriss (vor, y) von oben nach unten
    P = kurve([(vor, 1.0), (vor * 1.02, 0.86), (vor * 0.92, 0.70), (vor * 0.62, 0.50), (vor * 0.42, 0.32), (vor * 0.50, 0.16), (vor * 0.42, 0.04), (0.0, 0.0)], 2)
    P = [(a, y0 + h * y) for a, y in P]
    X = [-0.5, -0.30, 0.0, 0.30, 0.5]
    T = [0.0, -0.010, 0.006, -0.010, 0.0]
    gitter(n, mat, np.array([[R.p(x + b * u, y, t - max(a + w, 0)) for u, w in zip(X, T)] for a, y in P]), F, False, 50.0, aussen=R.p(x, (y0 + y1) / 2, t))
    for sg in (-1, 1):
        um = [R.p(x + sg * b / 2, y, t - a) for a, y in P] + [R.p(x + sg * b / 2, y1, t)]
        nn = R.u * sg
        for i in range(len(um) - 2):                       # Fächer von der Wandkante aus
            q = [um[-1], um[i], um[i + 1]]
            n.vieleck(mat, q if np.cross(q[1] - q[0], q[2] - q[0]) @ nn > 0 else q[::-1], F, None, nn)
        for (a, y, r, w) in ((vor * 0.66, 0.80, 0.150 * h, 1), (vor * 0.27, 0.14, 0.085 * h, -1)):
            Q = Rahmen(R.p(x + sg * b / 2, y0 + h * y, t - a), -R.a * sg)
            Q.u, Q.a = -R.a * sg, nn
            ranke(n, mat, Q, spirale((0, 0), r, 1.2, 1.3 * w * sg, 0.25, 9), np.linspace(0.012, 0.007, 9), 0.004, 0.0, 3, 1.0, F, False)


def scheibenfenster(n, R, x, b, y0, y1, yk=None, s=0, tiefe=0.13, raum=0, licht=0.5, mitte=True, rb=1.6):
    """Holzfenster: zwei Flügel, darüber ein Oberlicht. b: Breite der Öffnung, yk: Kämpfer"""
    if yk is None:
        return fenster(n, R, eck(x - b / 2, x + b / 2, y0, y1), tiefe, HOLZ, GLAS, (0.5,) if mitte else (), (), 0.035, 0.05, s, licht, raum, x, rb, y1, (0.5,) if mitte else ())
    k = 0.055
    fenster(n, R, eck(x - b / 2, x + b / 2, yk + k, y1), tiefe, HOLZ, GLAS, (), (), 0.036, 0.04, s, licht, raum, x, rb, y1)
    fenster(n, R, eck(x - b / 2, x + b / 2, y0, yk - k), tiefe, HOLZ, GLAS, (0.5,) if mitte else (), (), 0.036, 0.05, s, licht, raum, x, rb, y1, (0.5,) if mitte else ())
    if s == 0:
        _umlauf(n, HOLZ, R, [(x - b / 2, -tiefe), (x - b / 2, -tiefe + 0.03), (x + b / 2, -tiefe + 0.03), (x + b / 2, -tiefe)],
                [(-0.004, yk - k - 0.002), (0.004, yk - k + 0.01), (0.004, yk - 0.012), (0.026, yk + 0.004), (0.026, yk + 0.02), (0.004, yk + 0.032), (0.0, yk + k + 0.004)], st(0.05, 0.0))
    else:
        block(n, HOLZ, R, x - b / 2, x + b / 2, yk - k, yk + k, 0.04, st(0.05, 0.0), tiefe, ohne="lr")


def gewaende(n, R, x, b, y0, y1, br=0.155, s=0, ohren=True, sohle=False, mat=STEIN, yo=0.30):
    """Rahmen um eine Öffnung: zwei Streifen mit Außenleiste, oben Ohren. b: halbe Öffnung, br: Rahmenbreite, sohle: läuft unten durch"""
    if s:
        t = 0.06 if s == 1 else 0.02
        o = [(x - b - br, y1 + br), (x + b + br, y1 + br)]
        for x0, x1, a, c in ((x - b - br, x - b, y0 - (br if sohle else 0), y1), (x + b, x + b + br, y0 - (br if sohle else 0), y1), (x - b - br - 0.04 * ohren, x + b + br + 0.04 * ohren, y1, y1 + br)) + (((x - b, x + b, y0 - br, y0),) if sohle else ()):
            block(n, mat, R, x0, x1, a, c, t, F)
        return
    pr = [(0, 0), (0, 0.040), (0.050, 0.040), (0.054, 0.052), (br - 0.045, 0.052)]
    au = [(br - 0.046, 0.05), (br - 0.040, 0.066), (br - 0.026, 0.074), (br - 0.010, 0.074), (br, 0.066), (br, 0)]
    if sohle:
        l = [(x - b, y0), (x - b, y1), (x + b, y1), (x + b, y0)]
        kehlung(n, mat, R, l, pr + au, F, True)
        return
    kehlung(n, mat, R, [(x - b, y0), (x - b, y1), (x + b, y1), (x + b, y0)], pr, F)
    e = 0.050 if ohren else 0.0
    if not ohren:
        kehlung(n, mat, R, [(x - b, y0), (x - b, y1), (x + b, y1), (x + b, y0)], au, F)
        return
    ye = y1 - yo + br
    # Der Außenrand springt oben um das Ohr nach außen; die Kehlung läuft auf Gehrung mit
    c = br
    l = [(x - b - c, y0), (x - b - c, ye), (x - b - c - e, ye), (x - b - c - e, y1 + c), (x + b + c + e, y1 + c), (x + b + c + e, ye), (x + b + c, ye), (x + b + c, y0)]
    kehlung(n, mat, R, l, [(q - c, w) for q, w in au], F)
    for sg in (-1, 1):                                      # Fläche zwischen Rahmen und Ohr
        block(n, mat, R, x + sg * (b + c - 0.05 + e / 2) - (0.05 + e) / 2, x + sg * (b + c - 0.05 + e / 2) + (0.05 + e) / 2, ye + 0.02, y1 + c - 0.02, 0.052, F, ohne="lrou")


def _fries(n, R, x, w, y0, y1, s, wk=0.155):
    """Fries zwischen Fensterrahmen und Verdachung: zwei kleine Konsolen, gerahmtes Feld, Rosette"""
    if s == 2:
        return block(n, STEIN, R, x - w, x + w, y0 - 0.04, y1, 0.05, F, ohne="ou")
    block(n, STEIN, R, x - w + 0.02, x + w - 0.02, y0 - 0.02, y1, 0.035, F, ohne="ou")
    h = y1 - y0
    for sg in (-1, 1):
        m = x + sg * (w - wk / 2)
        block(n, STEIN, R, m - wk / 2, m + wk / 2, y0, y1, 0.11, F, fase=0.012 if s == 0 else 0)
        if s == 0:
            block(n, STEIN, R, m - wk / 2 - 0.012, m + wk / 2 + 0.012, y1 - 0.035, y1, 0.125, F)
            for q in (-1, 1):
                ellips(n, STEIN, R.p(m + q * wk * 0.36, y0 + 0.62 * h, -0.108), R.u * 0.034, UP * 0.034, R.a * 0.024, 7, 3, True, F)
            akanthus(n, STEIN, R.p(m, y0 + 0.01, -0.105), R.u, UP, R.a, h * 0.72, 0.075, 0.35, 2, 0.008, 5, 5, F, False)
    if s == 0:
        xi = w - wk - 0.035
        for a, b in ((x - xi, x - 0.055), (x + 0.055, x + xi)):
            spiegel(n, STEIN, R, a, b, y0 + 0.035, y1 - 0.045, 0.016, 0.016, -0.036)
        rosette(n, STEIN, R, x, (y0 + y1) / 2 - 0.005, 0.048, -0.036, 0.034, 6, F, 0)


def schraeg(n, mat, R, x, halb, ya, steig, prof, t, farbe=F, knick=30.0, unter=True):
    """Schräges Giebelgesims beider Seiten. prof [(Höhe über der Linie, vor)], halb: Halbbreite bei vor = 0, Gehrung seitlich mit derselben Ausladung.
    ya: Höhe der Linie am Ende bei vor = 0, steig: Steigung"""
    c = math.sqrt(1 + steig * steig)
    G = []
    for h, a in prof:
        w = halb + a
        y = ya + h * c
        G.append([R.p(x - w, y - steig * a, t - a), R.p(x, y + steig * halb, t - a), R.p(x + w, y - steig * a, t - a)])
    G = np.array(G)
    gitter(n, mat, G, farbe, False, knick, flip=1.0, uv=np.stack(np.meshgrid([x - halb * c, x, x + halb * c], np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(prof), axis=0), axis=1))]), 2))


def schraegzahn(n, stein, R, x, halb, ya, steig, h0, h1, vor, tief, t, b, luecke, farbe=F):
    """Zahnschnitt unter dem Schräggesims, Klötzchen rechtwinklig zur Schräge"""
    w = math.atan(steig)
    for sg in (-1, 1):
        d, q = R.u * math.cos(w) * -sg + UP * math.sin(w), UP * math.cos(w) + R.u * math.sin(w) * sg
        a = R.p(x + sg * halb, ya, t - vor) + q * h0
        L = halb / math.cos(w)
        zahnschnitt(n, stein, *((a, a + d * (L - 0.03)) if sg < 0 else (a + d * (L - 0.03), a)), R.a, h1 - h0, b, luecke, tief, farbe, q)


def verdachung(n, R, x, y, w, art, s=0):
    """Fensterverdachung ab Höhe y (Unterkante). w: halbe Breite des Körpers. art: giebel oder gerade"""
    g = 0.255
    um = [(x - w, 0), (x - w, 0.055), (x + w, 0.055), (x + w, 0)]
    lang = [(0, y), (0.012, y + 0.004)] + karnies((0.015, y + 0.006), (0.060, y + 0.045), 2) + [(0.165, y + 0.052), (0.165, y + 0.050 - 0.004), (0.180, y + 0.046), (0.180, y + 0.105)]
    if art == "gerade":
        prof = lang + [(0.186, y + 0.110)] + karnies((0.186, y + 0.112), (g - 0.02, y + 0.165), 2) + [(g - 0.02, y + 0.185), (0.0, y + 0.200)]
        if s == 1:
            prof = [(0, y), (0.06, y + 0.045), (0.18, y + 0.05), (0.18, y + 0.105), (g - 0.02, y + 0.165), (g - 0.02, y + 0.185), (0, y + 0.2)]
        if s == 2:
            prof = [(0, y), (0.17, y + 0.05), (0.21, y + 0.185), (0, y + 0.2)]
        _umlauf(n, STEIN, R, um, prof, F)
        yo = y + 0.195
        # Aufsatz: Palmette zwischen auslaufenden Voluten
        if s == 2:
            return n.vieleck(STEIN, [R.p(x - 0.55, yo, -0.05), R.p(x + 0.55, yo, -0.05), R.p(x + 0.12, yo + 0.45, -0.05), R.p(x - 0.12, yo + 0.45, -0.05)], F, None, R.a)
        BILDWERK.fensterpalmette(n, R, getattr(R, "name", None), x, yo - 0.106, 0.0, 0.70, s)
        for sg in (-1, 1):
            um = [(x, yo), (x + sg * 0.62, yo), (x + sg * 0.60, yo + 0.03), (x + sg * 0.38, yo + 0.055), (x + sg * 0.24, yo + 0.12), (x + sg * 0.13, yo + 0.24), (x, yo + 0.26)]
            scheibe(n, STEIN, R, um[::-1] if sg > 0 else um, 0.0, 0.045, F)
            if s == 0:
                P = kurve([(x + sg * 0.55, yo + 0.028), (x + sg * 0.38, yo + 0.065), (x + sg * 0.25, yo + 0.135), (x + sg * 0.155, yo + 0.205)], 3)
                ranke(n, STEIN, R, P, np.linspace(0.012, 0.020, len(P)), 0.052, 0, 4, 1.0)
                for c, r, d in (((x + sg * 0.155, yo + 0.125), 0.078, -1), ((x + sg * 0.665, yo + 0.075), 0.062, 1)):
                    ranke(n, STEIN, R, spirale(c, r, math.pi / 2, sg * d * 1.5, 0.2, 12), np.linspace(0.019, 0.010, 12), 0.050, 0, 4, 1.0, F, False)
                    ellips(n, STEIN, R.p(*c, -0.02), R.u * r * 0.8, UP * r * 0.8, R.a * 0.03, 7, 2, True, F)
            else:
                ellips(n, STEIN, R.p(x + sg * 0.66, yo + 0.07, 0), R.u * 0.06, UP * 0.06, R.a * 0.06, 6, 3, True, F)
        return
    # Dreiecksgiebel
    steig, yb = 0.40, y + 0.125
    if s == 2:
        _umlauf(n, STEIN, R, um, [(0, y), (0.17, y + 0.05), (0.17, yb), (0, yb)], F)
        a = [R.p(x - w - 0.20, yb - 0.02, -0.22), R.p(x + w + 0.20, yb - 0.02, -0.22), R.p(x, yb + steig * (w + 0.2) + 0.05, -0.22)]
        n.vieleck(STEIN, a, F, None, R.a)
        for i, j in ((1, 2), (2, 0)):
            n.vieleck(STEIN, [a[i], a[i] - R.a * 0.22, a[j] - R.a * 0.22, a[j]], F)
        return n.vieleck(STEIN, [R.p(x - 0.10, yb + 0.35, -0.12), R.p(x + 0.10, yb + 0.35, -0.12), R.p(x + 0.08, yb + 0.72, -0.12), R.p(x - 0.08, yb + 0.72, -0.12)], F, None, R.a)
    _umlauf(n, STEIN, R, um, (lang if s == 0 else [(0, y), (0.06, y + 0.045), (0.18, y + 0.05)]) + [(0.180, y + 0.112), (0.19, yb), (0.0, yb + 0.006)], F)
    # Giebelfeld und Schräggesims
    n.vieleck(STEIN, [R.p(x - w - 0.05, yb, -0.06), R.p(x + w + 0.05, yb, -0.06), R.p(x, yb + steig * (w + 0.05), -0.06)], st(0.6, 0, 0.8), None, R.a)
    ya = yb - 0.012
    pr = [(0.0, 0.0), (0.012, 0.020), (0.030, 0.045), (0.034, 0.100), (0.038, 0.105), (0.074, 0.105)] + [(0.082, 0.118), (0.092, 0.142), (0.108, 0.150), (0.122, 0.150), (0.140, -0.055)] if s == 0 else [(0, 0), (0.034, 0.10), (0.074, 0.105), (0.108, 0.15), (0.122, 0.15), (0.14, -0.055)]
    schraeg(n, STEIN, R, x, w + 0.05, ya, steig, pr, -0.06)
    yo = ya + 0.13 * math.sqrt(1 + steig * steig) + steig * (w + 0.05)
    block(n, STEIN, R, x - 0.105, x + 0.105, yo - 0.05, yo + 0.022, 0.215, F)
    BILDWERK.stele(n, R, getattr(R, "name", None), x, yo + 0.015, -0.195, s)
    if s == 0:                                               # kleines Dreieck auf dem waagerechten Gesims
        n.vieleck(STEIN, [R.p(x - 0.10, yb, -0.16), R.p(x + 0.10, yb, -0.16), R.p(x, yb + 0.045, -0.16)], F, None, R.a)
        for sg in (-1, 1):
            a, b = [R.p(x + sg * 0.10, yb, -0.16), R.p(x, yb + 0.045, -0.16)], [R.p(x, yb + 0.045, -0.05), R.p(x + sg * 0.10, yb, -0.05)]
            n.vieleck(STEIN, a + b if sg > 0 else (a + b)[::-1], F)


def sohlbank(n, R, x, w, s=0, y1=0.665, y0=0.04):
    """Sohlbank auf zwei Konsolen, dazwischen gerahmtes Feld über einer Fußleiste"""
    um = [(x - w + 0.10, 0), (x - w + 0.10, 0.085), (x + w - 0.10, 0.085), (x + w - 0.10, 0)]
    if s == 2:
        block(n, STEIN, R, x - w, x + w, y1 - 0.12, y1, 0.17, F)
        return block(n, STEIN, R, x - w + 0.12, x + w - 0.12, y0, y1 - 0.12, 0.05, F, ohne="ou")
    pr = [(0, y1 - 0.150)] + karnies((0.01, y1 - 0.145), (0.055, y1 - 0.095), 2) + [(0.085, y1 - 0.090), (0.085, y1 - 0.045), (0.100, y1 - 0.038), (0.100, y1 - 0.014), (0.0, y1)]
    _umlauf(n, STEIN, R, um, pr if s == 0 else [(0, y1 - 0.15), (0.085, y1 - 0.09), (0.1, y1 - 0.014), (0, y1)], F)
    n.vieleck(STEIN, [R.p(x - w + 0.10, y1, -0.085), R.p(x + w - 0.10, y1, -0.085), R.p(x + w - 0.10, y1 + 0.02, 0.14), R.p(x - w + 0.10, y1 + 0.02, 0.14)], F)
    xi = w - 0.13
    block(n, STEIN, R, x - xi, x + xi, y0, y1 - 0.145, 0.040, F, ohne="ou")
    for sg in (-1, 1):
        konsole(n, R, x + sg * (w - 0.205), y0 + 0.045, y1 - 0.148, 0.125, 0.150, s)
    if s == 0:
        block(n, STEIN, R, x - w + 0.31, x + w - 0.31, y0 + 0.10, y1 - 0.20, 0.060, F)
        spiegel(n, STEIN, R, x - w + 0.36, x + w - 0.36, y0 + 0.155, y1 - 0.255, 0.018, 0.012, -0.062)
        block(n, STEIN, R, x - w + 0.31, x + w - 0.31, y0, y0 + 0.055, 0.075, F)


def fernfenster(n, R, x, b, y0, y1, br, licht=0.5, art=None, bank=False, t=0.0, unten=None):
    """Ferne Stufe: Rahmen und Scheibe als Flächen vor der geschlossenen Wand, dazu Verdachung und Sohlbank als einfache Körper"""
    q = lambda x0, x1, a, c, w: [R.p(x0, a, -w), R.p(x1, a, -w), R.p(x1, c, -w), R.p(x0, c, -w)]          # noqa: E731
    n.vieleck(STEIN, q(x - b - br, x + b + br, y0 - br if unten is None else unten, y1 + br, t + 0.04), F, None, R.a)
    l = [(x - b, y0), (x + b, y0), (x + b, y1), (x - b, y1)]
    fernscheibe(n, R, l, -t - 0.07, HOLZ, GLAS, 0.24, (1, 0, licht, 0.2), [(p - x, y - y1) for p, y in l])
    if art:
        y, w = y1 + 0.42, b + br + 0.17
        um = [(x - w, y), (x + w, y), (x + w, y + 0.10)] + ([(x, y + 0.10 + 0.42 * w)] if art == "giebel" else [(x + 0.55, y + 0.13), (x + 0.12, y + 0.52), (x - 0.12, y + 0.52), (x - 0.55, y + 0.13)]) + [(x - w, y + 0.10)]
        n.vieleck(STEIN, [R.p(*p, -0.20) for p in um], F, None, R.a)
        for i in (0, 2, 3) if art == "giebel" else (0,):
            p, r = um[i], um[(i + 1) % len(um)]
            n.vieleck(STEIN, [R.p(*p, -0.20), R.p(*p, 0), R.p(*r, 0), R.p(*r, -0.20)], F)
        n.vieleck(STEIN, q(x - b - br, x + b + br, y1 + br, y, 0.06), F, None, R.a)
    if bank:
        n.vieleck(STEIN, q(x - b - 0.27, x + b + 0.27, y0 - 0.13, y0 - 0.02, 0.18), F, None, R.a)
        n.vieleck(STEIN, [R.p(x - b - 0.27, y0 - 0.02, -0.18), R.p(x + b + 0.27, y0 - 0.02, -0.18), R.p(x + b + 0.27, y0 - 0.02, 0), R.p(x - b - 0.27, y0 - 0.02, 0)], F, None, UP)
        n.vieleck(STEIN, q(x - b - 0.18, x + b + 0.18, 0.04, y0 - 0.13, 0.05), F, None, R.a)


def prunkfenster(n, R, x, s=0, art="giebel", bank=True, b=0.60, licht=0.5, raum=0, y0=0.70, y1=2.885):
    """Fenster der Schauseiten samt Rahmen, Fries, Verdachung und Sohlbank. b: halbe Öffnung"""
    if s == 2:
        return fernfenster(n, R, x, b, y0, y1, 0.155, licht, art, bank)
    scheibenfenster(n, R, x, 2 * b, y0, y1, 2.29, s, 0.15, raum, licht)
    o = eck(x - b, x + b, y0, y1)
    leibung(n, STEIN, R, o, 0.19, st(0.3, 0.0), 0.0, False)
    gewaende(n, R, x, b, y0 - 0.03, y1, 0.155, s)
    _fries(n, R, x, b + 0.155, 3.085, 3.265, s)
    verdachung(n, R, x, 3.262, b + 0.155 - 0.02, art, s)
    if bank:
        sohlbank(n, R, x, b + 0.275, s)
    return o


def tuer(n, R, x, s=0, b=0.655, y1=2.86):
    """Flügeltür: Oberlicht, zwei Flügel mit Glas über Kassette; weißer Zierputz seitlich unten"""
    if s == 2:
        return fernfenster(n, R, x, b, 0.0, y1, 0.175, 0.5, "gerade", unten=0.0)
    o = eck(x - b, x + b, 0.0, y1)
    ts, w0 = 0.15, st(0.05, 0.0)
    leibung(n, STEIN, R, o, 0.19, st(0.3, 0.0), 0.0, False)
    fenster(n, R, eck(x - b, x + b, 2.32, y1), ts, HOLZ, GLAS, (), (), 0.05, 0.04, s, 108 / 255, 0, x, 2.0, y1)
    block(n, HOLZ, R, x - b, x + b, 2.14, 2.32, 0.03, w0, ts, ohne="lr")
    if s == 0:
        _umlauf(n, HOLZ, R, [(x - b, -ts + 0.03), (x - b, -ts + 0.031), (x + b, -ts + 0.031), (x + b, -ts + 0.03)], [(0, 2.17), (0.02, 2.19), (0.045, 2.23), (0.045, 2.26), (0, 2.275)], w0)
    fenster(n, R, eck(x - b + 0.12, x - 0.055, 0.86, 2.06), ts, HOLZ, GLAS, (), (), 0.012, 0.04, s, 108 / 255, 0, x, 2.0, y1)
    fenster(n, R, eck(x + 0.055, x + b - 0.12, 0.86, 2.06), ts, HOLZ, GLAS, (), (), 0.012, 0.04, s, 108 / 255, 0, x, 2.0, y1)
    for x0, x1, y0, y in ((x - b, x - b + 0.12, 0, 2.14), (x + b - 0.12, x + b, 0, 2.14), (x - 0.055, x + 0.055, 0, 2.14), (x - b + 0.12, x - 0.055, 2.06, 2.14), (x + 0.055, x + b - 0.12, 2.06, 2.14), (x - b + 0.12, x - 0.055, 0, 0.86), (x + 0.055, x + b - 0.12, 0, 0.86)):
        block(n, HOLZ, R, x0, x1, y0, y, 0.022, w0, ts)
    if s == 0:
        for a in (x - b / 2 - 0.03, x + b / 2 + 0.03):
            spiegel(n, HOLZ, R, a - 0.20, a + 0.20, 0.16, 0.74, 0.03, 0.014, ts - 0.024, w0)
            block(n, HOLZ, R, a - 0.13, a + 0.13, 0.23, 0.67, 0.014, w0, ts - 0.022, 0.012)
        block(n, HOLZ, R, x - 0.022, x + 0.022, 0.02, 2.13, 0.018, w0, ts - 0.022, 0.006)      # Schlagleiste
        n.rohr("Eisengrau", [R.p(x + 0.045, 1.02, ts - 0.024), R.p(x + 0.045, 1.02, ts - 0.085), R.p(x + 0.150, 1.02, ts - 0.085)], 0.010, 6)
        block(n, "Eisengrau", R, x + 0.030, x + 0.062, 0.90, 1.12, 0.008, F, ts - 0.022)
    gewaende(n, R, x, b, 0.52, y1, 0.175, s)
    for sg in (-1, 1):                                     # Sockelsteine des Rahmens
        block(n, STEIN, R, min(x + sg * b, x + sg * (b + 0.195)), max(x + sg * b, x + sg * (b + 0.195)), 0, 0.52, 0.085 if s < 2 else 0.04, F)
    _fries(n, R, x, b + 0.205, 3.085, 3.265, s)
    verdachung(n, R, x, 3.262, b + 0.205 + 0.03, "gerade", s)
    return o


def kellerfenster(n, R, x, y0, y1, b=0.43, s=0, t=0.0, tiefe=0.12):
    """Kleines Fenster mit Ohrenrahmen und Schlussstein; der Rahmen steht auf dem Sockel"""
    if s == 2:
        return fernfenster(n, R, x, b, y0, y1, 0.155, 0.2, None, False, t + 0.05, y0 - 0.5)
    o = eck(x - b, x + b, y0, y1)
    fenster(n, R, o, t + tiefe, HOLZ, GLAS, (0.5,), (), 0.03, 0.04, s, 0.2, 0, x, 1.0, y1, (0.5,))
    leibung(n, STEIN, R, o, tiefe + 0.04, st(0.4, 0.0), t)
    br, v_, e = 0.155, 0.085 - t, 0.05
    for x0, x1, a, c in ((x - b - br, x - b, y0 - 0.9, y1), (x + b, x + b + br, y0 - 0.9, y1), (x - b - br - e, x + b + br + e, y1, y1 + br), (x - b, x + b, y0 - 0.9, y0 - 0.005)):
        block(n, STEIN, R, x0, x1, a, c, v_, F, fase=0.008 if s == 0 else 0)
    if s < 2:
        for sg in (-1, 1):
            m = x + sg * (b + br / 2 + e / 2)
            block(n, STEIN, R, m - (br + e) / 2, m + (br + e) / 2, y1 - 0.12, y1 + 0.01, v_, F)
        scheibe(n, STEIN, R, [(x - 0.13, y1 - 0.012), (x + 0.13, y1 - 0.012), (x + 0.17, y1 + br + 0.06), (x - 0.17, y1 + br + 0.06)], 0.0, v_ + 0.035, F)
    return o


def schlichtfenster(n, R, x, s=0, b=0.60, y0=0.72, y1=2.885, yk=2.29, br=0.145, licht=0.5, raum=0):
    if s == 2:
        return fernfenster(n, R, x, b, y0, y1, br, licht)
    scheibenfenster(n, R, x, 2 * b, y0, y1, yk, s, 0.15, raum, licht)
    o = eck(x - b, x + b, y0, y1)
    leibung(n, STEIN, R, o, 0.19, st(0.3, 0.0))
    if s:
        gewaende(n, R, x, b, y0, y1, br, s, False, True)
    else:
        kehlung(n, STEIN, R, [(x - b, y0), (x - b, y1), (x + b, y1), (x + b, y0)], [(0, 0), (0, 0.035), (br - 0.03, 0.035), (br - 0.024, 0.045), (br, 0.045), (br, 0)], F, True)
    return o


def giebel(n, R, x, fw, zf, spitze, s=0, alt=0.38, sims=0.38):
    """Gebälk und Dreiecksgiebel eines Vorbaus. fw: halbe Breite der Friesebene, zf: ihr Abstand von der Wand, spitze: Oberkante des Giebels"""
    west = getattr(R, "name", None) == "W"
    stein = fries = STEIN if west else GEBAELK              # zur Prellerstraße heller Sandstein, nur die Oberkante des Gesimses ist schwarz (Foto 1615)
    um = [(x - fw, 0), (x - fw, zf), (x + fw, zf), (x + fw, 0)]
    f1, f2 = st(alt, 0.0), st(sims, 0.0)
    if s == 0:
        a = [(-0.012, 4.19), (0.0, 4.19), (0.0, 4.285), (0.010, 4.292), (0.018, 4.296), (0.018, 4.385)] + karnies((0.022, 4.392), (0.062, 4.435), 3) + [(0.066, 4.440), (0.066, 4.462), (0.0, 4.468)]
        g = [(0.0, 4.790)] + mulde((0.006, 4.790), (0.055, 4.835), 3) + [(0.060, 4.838), (0.060, 4.862), (0.075, 4.866), (0.075, 4.972), (0.150, 4.976)] + mulde((0.152, 4.978), (0.180, 5.004), 2) + [(0.300, 5.010), (0.300, 5.000), (0.312, 5.000), (0.312, 5.098), (0.320, 5.104)] + karnies((0.322, 5.106), (0.345, 5.140), 2) + [(0.345, 5.152), (-0.02, 5.185)]
    else:
        a = [(0, 4.19), (0, 4.29), (0.018, 4.296), (0.018, 4.39), (0.066, 4.44), (0.066, 4.462), (0, 4.468)] if s == 1 else [(0, 4.19), (0, 4.40), (0.05, 4.46), (0, 4.47)]
        g = [(0, 4.79), (0.06, 4.84), (0.075, 4.866), (0.075, 4.972), (0.18, 5.0), (0.312, 5.0), (0.312, 5.10), (0.345, 5.145), (-0.02, 5.185)] if s == 1 else [(0, 4.79), (0.10, 4.95), (0.31, 5.0), (0.34, 5.15), (-0.02, 5.18)]
    _umlauf(n, fries, R, um, a, f1, 24)
    n.vieleck(fries, [R.p(x - fw, 4.465, -zf), R.p(x + fw, 4.465, -zf), R.p(x + fw, 4.792, -zf), R.p(x - fw, 4.792, -zf)], f1, [(-fw, 4.465), (fw, 4.465), (fw, 4.792), (-fw, 4.792)], R.a)
    for sg in (-1, 1):
        q = [R.p(x + sg * fw, y, -t) for t, y in ((0, 4.465), (zf, 4.465), (zf, 4.792), (0, 4.792))]
        n.vieleck(fries, q if sg < 0 else q[::-1], f1, None, R.u * sg)
    if west:
        i = next(j for j, q in enumerate(g) if q[1] > 5.05)
        _umlauf(n, stein, R, um, g[:i + 1], f2, 24)
        _umlauf(n, ALT, R, um, g[i:], st(0.95, 0.0), 24)
    else:
        _umlauf(n, stein, R, um, g, f2, 24)
    if s == 0:
        for p, q, d in ((R.p(x - fw - 0.075 - 0.065, 4.872, -zf - 0.075), R.p(x + fw + 0.075 + 0.065, 4.872, -zf - 0.075), R.a), (R.p(x - fw - 0.075, 4.872, 0), R.p(x - fw - 0.075, 4.872, -zf - 0.075), -R.u), (R.p(x + fw + 0.075, 4.872, -zf - 0.075), R.p(x + fw + 0.075, 4.872, 0), R.u)):
            zahnschnitt(n, stein, p, q, d, 0.098, 0.078, 0.046, 0.066, f2)
    # Giebelfeld, etwas hinter der Friesebene, und Schräggesims
    hoch = 0.34                                            # Höhe des Schräggesimses rechtwinklig zur Schräge
    halb = fw - 0.02
    aus = 0.44
    steig = (spitze - 5.215) / (fw + aus)
    c = math.sqrt(1 + steig * steig)
    yl = spitze - hoch * c - steig * halb                   # Unterlinie am Ende der Friesebene
    BILDWERK.giebelfeld(n, R, getattr(R, "name", None), x, fw, spitze - 0.1, -zf + 0.06, s)
    if s == 0:
        pr = [(-0.02, -0.08), (-0.02, 0.0), (0.0, 0.006), (0.022, 0.040), (0.030, 0.055), (0.052, 0.055), (0.055, 0.068), (0.145, 0.068), (0.150, 0.140), (0.165, 0.165), (0.178, 0.185), (0.178, 0.285), (0.172, 0.285), (0.172, 0.298), (0.240, 0.298), (0.246, 0.306), (0.262, 0.340), (0.290, 0.392), (0.312, 0.425), (0.318, 0.430), (0.340, 0.430), (0.352, 0.38), (0.36, -0.30)]
    elif s == 1:
        pr = [(-0.02, -0.08), (-0.02, 0.0), (0.052, 0.055), (0.145, 0.068), (0.178, 0.185), (0.178, 0.298), (0.240, 0.298), (0.312, 0.425), (0.340, 0.430), (0.36, -0.30)]
    else:
        pr = [(-0.02, -0.08), (0.05, 0.05), (0.178, 0.29), (0.340, 0.43), (0.36, -0.30)]
    schraeg(n, stein, R, x, halb, yl, steig, pr, -zf, f2, 26)
    if s == 0:
        schraegzahn(n, stein, R, x, halb - 0.05, yl + steig * 0.05, steig, 0.058, 0.142, 0.068, 0.060, -zf, 0.076, 0.046, f2)
    return steig, yl, c, hoch


def pfosten(n, R, x0, x1, y0, y1, vor, t=0.0, s=0, mat=STEIN):
    """Postament mit Fuß- und Deckprofil"""
    um = [(x0, -t), (x0, vor), (x1, vor), (x1, -t)]
    if s == 2:
        return _umlauf(n, mat, R, um, [(0.03, y0), (0.04, y1), (-0.05, y1)], F)
    pr = [(0.035, y0), (0.035, y0 + 0.07)] + karnies((0.033, y0 + 0.075), (0.004, y0 + 0.11), 2) + [(0, y0 + 0.115), (0, y1 - 0.125)] + karnies((0.004, y1 - 0.12), (0.035, y1 - 0.085), 2) + [(0.052, y1 - 0.08), (0.052, y1 - 0.02), (0.045, y1), (-0.05, y1)]
    _umlauf(n, mat, R, um, pr if s == 0 else [(0.03, y0), (0.03, y0 + 0.08), (0, y0 + 0.1), (0, y1 - 0.12), (0.05, y1 - 0.08), (0.05, y1), (-0.05, y1)], F)
    n.vieleck(mat, [R.p(x0 - 0.045, y1, -vor - 0.045), R.p(x1 + 0.045, y1, -vor - 0.045), R.p(x1 + 0.045, y1, t), R.p(x0 - 0.045, y1, t)], F, None, UP)


def docke(n, o, y0, y1, r=0.075, s=0, mat=ALT):
    h = y1 - y0
    pr = [(0.80, 0), (0.80, 0.10), (0.45, 0.14), (0.50, 0.20), (0.92, 0.32), (1.0, 0.42), (0.86, 0.56), (0.46, 0.76), (0.42, 0.82), (0.62, 0.85), (0.62, 0.88), (0.80, 0.90), (0.80, 1.0)]
    if s:
        pr = [pr[i] for i in (0, 1, 2, 5, 7, 12)]
    drehk(n, mat, o, [(r * a, y0 + h * b) for a, b in pr], 10 if s == 0 else 5, farbe=st(0.6, 0.0), knick=50)
