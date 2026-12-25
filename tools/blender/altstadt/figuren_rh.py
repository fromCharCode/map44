"""Bauplastik des Neuen Rathauses: Bronzelöwe der Goldenen Pforte, sieben Wappensteine der Partnerstädte, Ratskellerwappen, Hofkartusche.

Abstandsfunktionen wie in figuren.py: Blick nach -z, die Wand liegt bei z = 0. Die Reliefs sind in Betrachterkoordinaten
gezeichnet: u nach rechts (= -x), v nach oben, h aus der Wand heraus (= -z). Maße in Metern, abgegriffen aus Nahaufnahmen.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, kasten, rot_x, rot_y, rot_z
from figuren_nm import R_
from figuren_co import glatt

PI = math.pi


def T_(lo, hi, f, tris):
    """Teil mit eigener Dreieckszahl"""
    t = R_(lo, hi, f)
    t.tris = tris
    return t


# ---------------------------------------------------------------- ebene Formen (u, v)
def _s2(u, v, a, b, r0, r1=None):
    r1 = r0 if r1 is None else r1
    dx, dy = b[0] - a[0], b[1] - a[1]
    h = np.clip(((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1)
    return np.hypot(u - a[0] - h * dx, v - a[1] - h * dy) - (r0 + (r1 - r0) * h)


def _zug(u, v, P, r0, r1=None, n=5):
    """weicher Linienzug, Dicke läuft von r0 nach r1"""
    r1 = r0 if r1 is None else r1
    Q = glatt([(a, b, 0) for a, b in P], n) if n else [np.array((a, b, 0.0)) for a, b in P]
    m = len(Q) - 1
    d = np.full(len(u), 9.0)
    for i in range(m):
        d = np.minimum(d, _s2(u, v, Q[i], Q[i + 1], r0 + (r1 - r0) * i / m, r0 + (r1 - r0) * (i + 1) / m))
    return d


def _oval(u, v, c, r, w=0.0):
    x, y = u - c[0], v - c[1]
    x, y = x * math.cos(w) + y * math.sin(w), -x * math.sin(w) + y * math.cos(w)
    return (np.hypot(x / r[0], y / r[1]) - 1) * min(r)


def _viel(u, v, P):
    """Abstand zum Vieleck, innen negativ"""
    d, s = np.full(len(u), 9.0), np.ones(len(u))
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        d = np.minimum(d, _s2(u, v, a, b, 0))
        k = ((a[1] > v) != (b[1] > v)) & (u < (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
        s = np.where(k, -s, s)
    return d * s


def _auf(d, e, h, z0, t, r=.012):
    """Relief der Form e auf der Fläche h = z0, Höhe t mit gerundeten Kanten, vereinigt mit d"""
    rund = t * np.sqrt(np.clip(1 - (1 + np.clip(e, -r * 2.2, 0) / (r * 2.2)) ** 2, 0, 1))
    return np.minimum(d, np.maximum(np.maximum(e, h - z0 - rund), z0 - .03 - h) * .8)


# ---------------------------------------------------------------- Wappenstein: 1,57 breit, 1,20 hoch, 0,30 stark
Z0, B_, O_, U_ = .150, .765, .575, -.600


def _stein(p):
    u, v, h = -p[:, 0], p[:, 1], -p[:, 2]
    a = np.abs(u)
    def form(e):
        r = .46
        q = np.hypot(np.maximum(a - (B_ - e - r), 0), np.maximum((U_ + e + r) - v, 0)) - r
        s = np.maximum(np.maximum(a - (B_ - e), (U_ + e) - v), v - O_)
        return np.where((a > B_ - e - r) & (v < U_ + e + r), q, s)
    k = np.maximum(np.maximum(form(0.0) + .10 * np.clip(.18 - h, 0, 1) * (v < .5), h - .270), -.02 - h)
    # vertieftes Feld mit geneigtem Rand
    f = np.maximum(form(.055) + .55 * np.clip(.270 - h, 0, .12), Z0 - h)
    return smax(k, -f, .012), u, v, h


def _wappen(motiv):
    def f(p):
        d, u, v, h = _stein(p)
        return motiv(d, u, v, h)
    return T_((-.80, -.66, -.30), (.80, .60, .03), f, 2600)


def _schiff(d, u, v, h):
    w = v + .30 - .012 * np.sin(u * 60 + 6 * np.sin(v * 45))
    d = _auf(d, np.maximum(w, _oval(u, v, (0, 0), (.62, .60))), h, Z0, .030)
    d = _auf(d, _viel(u, v, [(-.52, -.13), (-.47, -.27), (-.30, -.335), (.34, -.325), (.44, -.24), (.57, -.10), (.30, -.175), (-.30, -.185)]), h, Z0, .075, .02)
    for x, o in ((-.30, .40), (.03, .47), (.30, .38)):
        d = _auf(d, _s2(u, v, (x, -.18), (x, o), .011), h, Z0, .045)
        d = _auf(d, _viel(u, v, [(x, o), (x, o - .05), (x + .10, o - .035), (x + .09, o - .012)]), h, Z0, .03)
    for x, b, y0, y1 in ((-.30, .105, .13, .33), (.03, .125, .14, .40), (.30, .10, .13, .31)):
        d = _auf(d, _viel(u, v, [(x - b, y0), (x - b * .82, y1), (x + b * .80, y1), (x + b, y0), (x + b * .5, y0 + .03), (x - b * .5, y0 + .03)]), h, Z0, .085, .035)
    d = _auf(d, _viel(u, v, [(-.52, -.15), (-.31, .10), (-.19, -.06), (-.20, -.15), (-.34, -.12)]), h, Z0, .075, .03)
    d = _auf(d, _viel(u, v, [(.22, -.16), (.28, .10), (.36, .08), (.56, -.08), (.40, -.10), (.32, -.16)]), h, Z0, .075, .03)
    d = _auf(d, _zug(u, v, [(-.16, .08), (.03, .055), (.22, .08)], .018), h, Z0, .06)
    for x in (-.13, -.07, .11, .17):
        d = _auf(d, _s2(u, v, (x, -.18), (x * .4 + .02, .05), .010), h, Z0, .04)
    return d


def _saeule(d, u, v, h):
    d = _auf(d, _viel(u, v, [(-.085, .47), (.085, .47), (.085, -.17), (.215, -.155), (.225, -.285), (-.085, -.285)]), h, Z0, .115, .008)
    for q in (-1, 1):
        d = _auf(d, _zug(u, v, [(q * .09, .17 + q * .055), (q * .30, .215 + q * .09), (q * .56, .23 + q * .16)], .040, .030), h, Z0, .075, .02)
        for x0, y0, x1, y1 in ((.22, .20, .33, .36), (.34, .21, .50, .13), (.40, .24, .54, .36), (.24, .18, .36, .08)):
            d = _auf(d, _s2(u, v, (q * x0, y0 + q * .07), (q * x1, y1 + q * .10), .022, .034), h, Z0, .065, .02)
    for x, y in ((-.345, -.30), (.0, -.415), (.345, -.31)):
        a, r = np.arctan2(v - y, u - x), np.hypot(u - x, v - y)
        d = _auf(d, r - .135 * (.80 + .20 * np.abs(np.cos(2.5 * a + .6))), h, Z0, .055, .02)
        d = _auf(d, np.maximum(r - .100 * (.86 + .14 * np.cos(5 * a)), .058 - r), h, Z0, .085, .012)
        d = _auf(d, r - .036, h, Z0, .085, .015)
    return d


def _tier(d, u, v, h, zuege, t=.085):
    for P, r0, r1 in zuege:
        d = smin(d, _auf(np.full(len(u), 9.0), _zug(u, v, P, r0, r1), h, Z0, t * min(1.0, r0 / .055) ** .5, max(.012, r0 * .45)), .008)
    return d


LOEWE = [([(-.03, .22), (.02, .03), (-.02, -.13)], .115, .085), ([(-.02, .25), (-.07, .35)], .105, .075), ([(-.10, .36), (-.17, .33)], .045, .030),      # Leib, Mähne, Schnauze
         ([(-.04, .17), (-.17, .20), (-.26, .29)], .046, .030), ([(-.02, .05), (-.16, .02), (-.27, -.03)], .046, .030),                                  # Vorderpranken
         ([(-.02, -.14), (-.15, -.19), (-.19, -.30), (-.29, -.32)], .075, .028), ([(.02, -.15), (.07, -.28), (.02, -.40), (-.08, -.43)], .080, .028),     # Hinterläufe
         ([(.05, -.09), (.17, -.02), (.10, .12), (.18, .24), (.13, .33)], .022, .034)]                                                                     # Schweif


def _loewe_pfaehle(d, u, v, h):
    L = [([(a - .335, b + .02) for a, b in P], r, s) for P, r, s in LOEWE]
    d = _tier(d, u, v, h, L, .10)
    for a, y, w in ((-.36, .44, .3), (-.28, .40, .7), (-.27, .30, .9), (-.40, .30, -.2), (-.34, .24, .4), (-.26, .20, .8), (-.41, .21, -.3)):      # Zotteln der Mähne
        d = _auf(d, _s2(u, v, (a, y), (a + .085 * math.sin(w), y - .095), .034, .010), h, Z0, .125, .025)
    for x in (.075, .275, .475):
        d = _auf(d, np.maximum(np.abs(u - x) - .055, np.abs(v + .02) - .52), h, Z0, .055 * (x < .4) + .055, .010)
    return d


def _elefant(d, u, v, h):
    Z = [([(-.12, .05), (.10, .07), (.27, .02)], .195, .175), ([(-.33, .13), (-.38, .06)], .125, .090), ([(-.42, .05), (-.44, -.12), (-.43, -.29), (-.40, -.36)], .060, .028),
         ([(-.17, -.05), (-.17, -.36)], .078, .062), ([(-.05, -.05), (-.04, -.35)], .066, .055), ([(.27, -.05), (.24, -.21), (.29, -.36)], .085, .058),
         ([(.13, -.05), (.12, -.34)], .062, .052), ([(.44, .05), (.47, -.08), (.46, -.20)], .016, .012)]
    d = _tier(d, u, v, h, Z, .105)
    d = _auf(d, _zug(u, v, [(-.40, -.02), (-.50, -.05), (-.56, .0)], .024, .010), h, Z0, .10, .015)                                      # Stoßzahn
    d = _auf(d, _viel(u, v, [(-.32, .16), (-.21, .18), (-.17, .06), (-.22, -.04), (-.29, .02)]), h, Z0, .125, .03)                      # Ohr
    d = _auf(d, _viel(u, v, [(-.12, .24), (.22, .22), (.26, -.02), (-.13, -.03)]), h, Z0, .122, .012)                                    # Decke
    for x in (-.075, .045, .165):                                                                                                        # Turm
        d = _auf(d, np.maximum(np.abs(u - x) - .054, np.abs(v - .325) - .085), h, Z0, .095, .01)
        for e in (-.036, 0, .036):
            d = _auf(d, np.maximum(np.abs(u - x - e) - .011, np.abs(v - .425) - .025), h, Z0, .095, .006)
    return d


def _geviert(d, u, v, h):
    d = _auf(d, np.maximum(np.abs(v - .02) - .012, np.abs(u) - .62), h, Z0, .028)
    d = _auf(d, np.maximum(np.abs(u) - .012, np.maximum(v - .50, -.55 - v)), h, Z0, .028)
    L = [([(a * .62 - .34, b * .52 + .28) for a, b in P], r * .55, max(.012, s * .55)) for P, r, s in LOEWE]
    d = _tier(d, u, v, h, L, .075)
    # Adler: Leib, Kopf, gefächerte Schwingen und Stoß
    d = _auf(d, _oval(u, v, (.34, .23), (.062, .125)), h, Z0, .085, .03)
    d = _auf(d, _zug(u, v, [(.34, .33), (.335, .40), (.285, .405)], .034, .012), h, Z0, .08, .015)
    for q in (-1, 1):
        for i in range(6):
            a = 1.15 - i * .34
            d = _auf(d, _s2(u, v, (.34 + q * .055, .30 - i * .014), (.34 + q * (.055 + .23 * math.cos(a * .9)), .30 + .21 * math.sin(a) - .05), .020, .014), h, Z0, .062, .012)
        d = _auf(d, _s2(u, v, (.34 + q * .03, .13), (.34 + q * .085, .055), .014, .020), h, Z0, .06, .012)
    d = _auf(d, _viel(u, v, [(.31, .13), (.37, .13), (.40, .055), (.34, .04), (.28, .055)]), h, Z0, .055, .015)
    # Buchstabe W
    d = _auf(d, _zug(u, v, [(-.53, -.10), (-.43, -.42), (-.34, -.16), (-.25, -.42), (-.14, -.10)], .030, n=0), h, Z0, .075, .008)
    # verschleierte Büste
    d = _auf(d, _viel(u, v, [(.18, -.44), (.20, -.30), (.27, -.24), (.28, -.12), (.35, -.07), (.43, -.12), (.44, -.24), (.50, -.30), (.52, -.42)]), h, Z0, .070, .03)
    d = _auf(d, _oval(u, v, (.355, -.19), (.050, .070)), h, Z0, .098, .03)
    # Haupt des Johannes in der runden Mitte
    r = np.hypot(u, v - .01)
    d = _auf(d, r - .172, h, Z0, .075, .01)
    d = np.maximum(d, -np.maximum(r - .150, Z0 + .055 - h))
    d = _auf(d, _oval(u, v, (0, .01), (.078, .125)), h, Z0 + .055, .045, .02)
    d = _auf(d, _oval(u, v, (0, .015), (.044, .070)), h, Z0 + .055, .075, .02)
    return d


def _lilie(d, u, v, h):
    a = np.abs(u)
    d = _auf(d, _viel(u, v, [(0, .44), (.085, .31), (.030, -.14), (-.030, -.14), (-.085, .31)]), h, Z0, .115 - .55 * np.clip(a, 0, .1), .03)
    for P, r0, r1 in (([(.04, -.12), (.10, .06), (.25, .20), (.40, .15), (.43, .03), (.35, .0)], .058, .040), ([(.03, -.10), (.09, .12), (.22, .14), (.33, .09)], .034, .022),
                      ([(.03, -.19), (.10, -.27), (.20, -.31), (.28, -.25)], .042, .028), ([(.02, -.19), (.06, -.31), (.13, -.38)], .026, .020)):
        d = _auf(d, _zug(a, v, P, r0, r1), h, Z0, .085, .02)
    d = _auf(d, _zug(a, v, [(.06, .05), (.13, .22), (.25, .34)], .015, .012), h, Z0, .06)                                                 # Blütenstängel
    for x, y in ((.27, .37), (.16, .32), (.27, .26), (.20, .22)):
        d = _auf(d, _s2(a, v, (x - .02, y - .03), (x + .035, y + .035), .018, .026), h, Z0, .075, .015)
    r, w = np.hypot(a - .335, v + .10), np.arctan2(v + .10, a - .335)
    d = _auf(d, r - .062 * (.78 + .22 * np.abs(np.cos(2 * w))), h, Z0, .075, .02)
    d = _auf(d, np.maximum(np.abs(v + .155) - .034, a - .082), h, Z0, .125, .012)
    d = _auf(d, _viel(u, v, [(-.035, -.19), (.035, -.19), (.075, -.36), (0, -.46), (-.075, -.36)]), h, Z0, .105, .03)
    return d


def _ross(d, u, v, h):
    Z = [([(-.10, .06), (.06, .04), (.19, -.02)], .100, .098), ([(-.13, .10), (-.19, .24), (-.22, .33)], .080, .050), ([(-.22, .345), (-.31, .27)], .046, .026),
         ([(-.13, .0), (-.28, -.02), (-.35, -.13), (-.34, -.18)], .044, .024), ([(-.11, -.02), (-.23, -.10), (-.31, -.05), (-.36, -.09)], .040, .022),
         ([(.20, -.06), (.22, -.20), (.16, -.31), (.20, -.42)], .065, .026), ([(.22, -.03), (.32, -.15), (.29, -.28), (.34, -.40)], .062, .026),
         ([(.27, .04), (.38, .08), (.42, -.02), (.40, -.14)], .030, .022)]
    d = _tier(d, u, v, h, Z, .10)
    d = _auf(d, _zug(u, v, [(-.18, .36), (-.12, .26), (-.09, .14)], .024, .018), h, Z0, .095, .015)                                      # Mähne
    r, w = np.hypot(u - .31, v - .30), np.arctan2(v - .30, u - .31)
    d = _auf(d, r - .118 * (.76 + .24 * np.abs(np.cos(3 * w))), h, Z0, .065, .02)
    d = _auf(d, np.maximum(r - .045, .020 - r), h, Z0, .095, .01)
    return d


# ---------------------------------------------------------------- Bronzelöwe
def _strang(n, c, r, seed, laenge, dick, gesicht=None):
    """Zotteln auf einem Ellipsoid: Strähnen fallen vom Scheitel (am Kopf vom Gesicht weg) und rollen sich an der Spitze auf"""
    rg = np.random.default_rng(seed)
    out = []
    for i in range(n):
        y = 1 - 2 * (i + .5) / n
        w = i * 2.39996 + rg.uniform(-.2, .2)
        q = V3(math.sqrt(1 - y * y) * math.sin(w), y, -math.sqrt(1 - y * y) * math.cos(w))
        if gesicht is not None and q[2] < 0 and np.hypot(q[0] / gesicht[0], (q[1] - gesicht[2]) / gesicht[1]) < 1:
            continue
        nn = q / r
        nn = nn / np.linalg.norm(nn)
        fall = V3(q[0] * 1.6, -.9, .5) if gesicht is not None else V3(rg.uniform(-.25, .25), -1, 0)
        fall = fall - nn * (fall @ nn)
        fall = fall / np.linalg.norm(fall)
        quer = np.cross(nn, fall) * rg.choice([-1, 1])
        l, d = laenge * rg.uniform(.8, 1.25), dick * rg.uniform(.85, 1.15)
        o = c + q * r
        out.append((o - nn * d * .3, o + fall * l * .55 + nn * d * .55 + quer * l * .16, d * .80, d))
        out.append((out[-1][1], o + fall * l + nn * d * .75 - quer * l * .10, d, d * .55))
        out.append((out[-1][1], o + fall * l * 1.02 + nn * d * 1.7 - quer * l * .34, d * .55, d * .22))
    return out


_BRUST = _strang(150, V3(0, 1.17, -.07), V3(.350, .50, .300), 5, .20, .042)
_KOPF = _strang(120, V3(0, 1.80, -.03), V3(.295, .325, .250), 9, .17, .036, (.66, .66, -.10))


def _buschel(p, L, k):
    d = np.full(len(p), 9.0)
    for a, b, r0, r1 in L:
        d = smin(d, kapsel(p, a, b, r0, r1), k)
    return d


def _bronzeloewe(p):
    """aufrecht sitzender Löwe, 2,15 hoch, die Tatze (Betrachter links) ruht auf dem Schildrand"""
    d = ell(p, V3(0, .50, .27), V3(.36, .42, .42))
    for q in (-1, 1):                                                                   # Keulen und Hinterpfoten
        d = smin(d, ell(p, V3(q * .30, .38, .12), V3(.150, .32, .36)), .05)
        d = smin(d, kapsel(p, V3(q * .37, .10, .30), V3(q * .37, .085, -.20), .085, .095), .03)
        for t in (-.055, 0, .055):
            d = smin(d, kapsel(p, V3(q * .37 + t, .075, -.18), V3(q * .37 + t * 1.2, .05, -.315), .038, .034), .012)
    d = smin(d, kapsel(p, V3(0, .60, .24), V3(0, 1.32, .02), .34, .28), .08)
    # stehendes Vorderbein
    d = smin(d, kapsel(p, V3(-.17, 1.02, -.16), V3(-.17, .52, -.24), .135, .100), .05)
    d = smin(d, kapsel(p, V3(-.17, .52, -.24), V3(-.17, .12, -.27), .098, .078), .03)
    for t in (-.075, -.025, .025, .075):
        d = smin(d, kapsel(p, V3(-.17 + t, .085, -.28), V3(-.17 + t * 1.15, .055, -.425), .042, .036), .012)
    # gehobenes Bein mit Tatze auf dem Schild
    d = smin(d, kapsel(p, V3(.18, 1.10, -.12), V3(.40, .98, -.24), .135, .105), .05)
    d = smin(d, kapsel(p, V3(.40, .98, -.24), V3(.62, 1.13, -.40), .100, .080), .04)
    for t in (-.07, -.02, .03, .08):
        d = smin(d, kapsel(p, V3(.63 + t * .8, 1.15 - t * .2, -.42), V3(.67 + t, 1.10 - t * .35, -.555), .042, .034), .012)
    # Brust- und Kopfmähne
    d = smin(d, smin(ell(p, V3(0, 1.17, -.07), V3(.350, .50, .300)), _buschel(p, _BRUST, .010), .012), .02)
    d = smin(d, smin(ell(p, V3(0, 1.80, -.03), V3(.295, .325, .250)), _buschel(p, _KOPF, .010), .012), .015)
    # Gesicht: breite Schnauze, herabgezogene Lefzen, tief liegende Augen
    x = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
    k = ell(p, V3(0, 1.80, -.21), V3(.200, .220, .165))
    k = smin(k, kapsel(p, V3(0, 1.735, -.30), V3(0, 1.725, -.395), .122, .100), .05)
    k = smin(k, kapsel(x, V3(.030, 1.900, -.335), V3(.034, 1.775, -.455), .042, .044), .025)     # Nasenrücken
    k = smin(k, ell(x, V3(.030, 1.762, -.487), V3(.052, .032, .030)), .010)
    k = smin(k, ell(x, V3(.068, 1.700, -.430), V3(.078, .066, .068)), .012)
    k = smin(k, kapsel(x, V3(.075, 1.690, -.42), V3(.150, 1.625, -.32), .052, .040), .02)          # Lefzen
    k = smin(k, kapsel(p, V3(0, 1.590, -.30), V3(0, 1.605, -.400), .062, .050), .015)
    k = smax(k, -kapsel(x, V3(0, 1.648, -.505), V3(.120, 1.622, -.400), .015), .008)
    k = smax(k, -kapsel(p, V3(0, 1.665, -.52), V3(0, 1.735, -.52), .010), .008)
    k = smax(k, -ell(x, V3(.095, 1.842, -.385), V3(.044, .026, .050)), .014)
    k = np.minimum(k, ell(x, V3(.093, 1.838, -.345), V3(.024, .020, .024)))
    k = smin(k, kapsel(x, V3(.045, 1.890, -.375), V3(.150, 1.905, -.300), .030, .022), .018)
    d = smin(d, k, .012)
    d = smin(d, ell(x, V3(.235, 1.985, -.16), V3(.055, .062, .038)), .015)
    # Quaste liegt neben der Keule
    d = smin(d, kapsel(p, V3(-.10, .10, .62), V3(-.42, .08, .56), .050, .045), .03)
    d = smin(d, kapsel(p, V3(-.42, .08, .56), V3(-.53, .08, .18), .045, .040), .02)
    d = smin(d, ell(p, V3(-.52, .10, .10), V3(.075, .080, .13)), .02)
    return np.maximum(d, -p[:, 1])


def _schildoval(p):
    """gewölbter Ovalschild mit Randleiste, unten auf dem Sockel stehend"""
    q = rot_z(rot_x(p - V3(0, .60, 0), .10), -.10)
    r = np.hypot(q[:, 0] / .395, q[:, 1] / .600)
    z = -q[:, 2] - .060 * (1 - r * r)
    d = np.maximum((r - 1) * .395, np.abs(z) - .028)
    return np.minimum(d, np.maximum(np.abs((r - .955) * .395) - .020, np.abs(z - .010) - .034))


def _ratswappen(p):
    """rundes Bronzewappen: Löwe und Pfähle im Kranz aus Laub und Bändern, 1,15 groß"""
    u, v, h = -p[:, 0], p[:, 1], -p[:, 2]
    r, a = np.hypot(u, v), np.arctan2(v, u)
    d = np.maximum(r - .47, np.maximum(h - .05, -.01 - h))
    kr = np.hypot(r - .475, h - .06) - .062 - .024 * np.sin(a * 16 + 9 * r) * np.cos(a * 8)
    d = smin(d, np.maximum(kr, -h), .015)
    for i in range(12):
        w = 2 * PI * i / 12 + .2
        d = smin(d, kapsel(p, V3(-.52 * math.cos(w), .52 * math.sin(w), -.05), V3(-.60 * math.cos(w + .16), .60 * math.sin(w + .16), -.03), .030, .012), .012)
    def auf(e, t):
        return np.maximum(np.maximum(e, h - .05 - t * np.sqrt(np.clip(1 - (1 + np.clip(e, -.03, 0) / .03) ** 2, 0, 1))), .02 - h) * .8
    for P, r0, r1 in LOEWE:
        d = np.minimum(d, auf(_zug(u, v, [(x * .82 - .14, y * .80) for x, y in P], r0 * .78, r1 * .78), .055))
    for x in (.16, .27):
        d = np.minimum(d, auf(np.maximum(np.abs(u - x) - .028, np.abs(v) - .33), .035))
    return d


def _hofkartusche(p):
    """Rollwerkkartusche mit Stadtwappen über der Hofdurchfahrt, 1,55 breit, 2,1 hoch"""
    u, v, h = -p[:, 0], p[:, 1], -p[:, 2]
    a = np.abs(u)
    d = np.maximum(_oval(u, v, (0, 0), (.50, .66)), np.maximum(h - .13, -.02 - h))
    d = smax(d, -np.maximum(_oval(u, v, (0, 0), (.42, .575)), .10 - h), .015)
    for P, r0, r1, t in (([(.08, .92), (.28, .84), (.46, .70), (.60, .72), (.62, .58), (.52, .55)], .085, .045, .15), ([(.56, .50), (.70, .22), (.62, -.05), (.72, -.20), (.66, -.34)], .095, .055, .14),
                         ([(.62, -.36), (.50, -.62), (.30, -.80), (.10, -.86)], .095, .070, .15), ([(.10, -.80), (.20, -.95), (.32, -.90)], .055, .035, .12)):
        Q = glatt([(x, y, 0) for x, y in P], 4)
        for i in range(len(Q) - 1):
            r = r0 + (r1 - r0) * i / (len(Q) - 1)
            m = np.stack([a, v, h], 1)
            d = smin(d, kapsel(m, V3(Q[i][0], Q[i][1], t * .55), V3(Q[i + 1][0], Q[i + 1][1], t * .55), r), .02)
    m = np.stack([a, v, h], 1)
    d = smin(d, ell(m, V3(0, .90, .12), V3(.16, .15, .12)), .03)
    def auf(e, t):
        return np.maximum(np.maximum(e, h - .10 - t * np.sqrt(np.clip(1 - (1 + np.clip(e, -.03, 0) / .03) ** 2, 0, 1))), .06 - h) * .8
    for P, r0, r1 in LOEWE:
        d = np.minimum(d, auf(_zug(u, v, [(x * .62 - .17, y * .98) for x, y in P], r0 * .72, r1 * .72), .06))
    for x in (.12, .235):
        d = np.minimum(d, auf(np.maximum(np.abs(u - x) - .032, np.abs(v) - .42), .04))
    return np.maximum(d, -.02 - h)


FIG = {
    'rh_schild1': _wappen(_schiff), 'rh_schild2': _wappen(_saeule), 'rh_schild3': _wappen(_loewe_pfaehle), 'rh_schild4': _wappen(_elefant),
    'rh_schild5': _wappen(_geviert), 'rh_schild6': _wappen(_lilie), 'rh_schild7': _wappen(_ross),
    'rh_loewe': T_((-.68, -.01, -.62), (.82, 2.20, .86), _bronzeloewe, 9000), 'rh_loewe_r': T_((-.82, -.01, -.62), (.68, 2.20, .86), lambda p: _bronzeloewe(p * V3(-1, 1, 1)), 9000), 'rh_schildoval': T_((-.50, -.05, -.24), (.50, 1.26, .20), _schildoval, 1100),
    'rh_ratswappen': T_((-.66, -.66, -.17), (.66, .66, .02), _ratswappen, 3600), 'rh_kartusche': T_((-.86, -1.06, -.30), (.86, 1.10, .03), _hofkartusche, 4200),
}
