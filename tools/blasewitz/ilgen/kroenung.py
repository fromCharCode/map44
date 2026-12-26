"""Freie Zierteile der Villa Ilgen: Giebelkrönungen (Palmette über Voluten und Rosetten), die Palmetten der Fensterverdachungen und die Greifen.

Vorlagen: "die Villa Ilgen" (Dguendel), Fotos 1615, 1617 (Kalispera Dell), Seitenansicht. Gartenseite: Greif mit erhobener Pranke auf einem Felsblock.
Prellerstraße: Greif mit Bügelkrone, die Pranke hält einen aufrechten Rossstirnschild."""
import os

from figur import *  # noqa: F401,F403
from netz import st
from relief import krone_

TIPS = ((0, .940), (.139, .885), (.225, .800), (.262, .680), (.255, .550), (.205, .430))


def volute(x, y, r, dreh=1, gang=2.2):
    """Schneckenrelief: Abstand vom Rand, Höhe 0 bis 1"""
    a, w = np.hypot(x, y), np.arctan2(y, x * dreh)
    s = np.mod(a / r * gang - w / (2 * np.pi), 1)
    return a - r, np.where(a < r * .22, 1.0, glatt(.0, .22, s) * (1 - glatt(.72, .95, s)))


def faecher(x, y, tips, fuss, breit):
    """Palmettenfächer: Rand und Höhe der muldenförmigen Blätter mit aufgewölbtem Saum"""
    S, H = np.full(x.shape, 9.0), np.zeros(x.shape)
    for tx, ty in sorted({(s * a, b) for a, b in tips for s in (1, -1)}):
        a, b = np.array(fuss), np.array((tx, ty))
        L = np.linalg.norm(b - a)
        e = (b - a) / L
        u, l = (x - a[0]) * e[0] + (y - a[1]) * e[1], -(x - a[0]) * e[1] + (y - a[1]) * e[0]
        l = l + .10 * np.sign(tx) * L * np.sin(np.clip(u / L, 0, 1) * np.pi) * (abs(e[0]))           # Blätter schwingen nach außen
        t = np.clip(u / L, 0, 1)
        w = breit * (.16 + .84 * t ** .9) * np.sqrt(np.clip(1 - np.clip((t - .80) / .20, 0, 1) ** 1.9, 0, 1))
        d = np.maximum(np.abs(l) - w, np.maximum(-u, u - L))
        v = np.clip(np.abs(l) / np.maximum(w, .004), 0, 1)
        h = .30 + .70 * glatt(.50, .86, v) + .25 * (1 - glatt(.0, .16, v)) * (1 - t)
        m = d < S
        S, H = np.where(m, d, S), np.where(m, h, H)
    return S, H


class Krone:
    """Platte mit Relief: 2D-Umriss und Höhe; gross: Giebelkrönung, sonst Fensterpalmette"""

    def __init__(self, gross=True):
        self.g = gross
        self.lo, self.hi = (V3(-.52, -.12, -.17), V3(.52, .96, .10)) if gross else (V3(-.24, .30, -.17), V3(.24, .96, .02))

    def feld(self, x, y):
        s, ax = np.sign(x), np.abs(x)
        S, h = faecher(x, y, TIPS if self.g else [(.78 * a, b) for a, b in TIPS], (0, .47), .068 if self.g else .052)
        H = .020 + .040 * h

        def auf(d, hoehe):
            nonlocal S, H
            H = np.where(d < 0, np.maximum(H, hoehe), H)
            S = np.minimum(S, d)
        # Herz aus zwei Schnecken mit Knospe
        d = np.full(x.shape, 9.0)
        P = [(.020, .640), (.085, .672), (.130, .625), (.120, .545), (.065, .480), (.0, .440)]
        for a, b in zip(P[:-1], P[1:]):
            d = np.minimum(d, zug(ax, y, [a, b]))
        innen = np.hypot(ax - .045, (y - .565) * .85) - .085
        auf(innen, .050 + 0 * x)
        auf(d - .017, .098 - .9 * d)
        d, v = volute(ax - .055, y - .612, .043, -1)
        auf(d, .080 + .022 * v)
        d = zug(ax, y, [(0, .505), (0, .555)]) - .019
        auf(d, .100 - .5 * np.maximum(d + .019, 0))
        # Halsband und Stiel
        auf(np.maximum(ax - .055 - .05 * np.abs(y - .37), np.abs(y - .37) - .030), .085 + .012 * np.cos((y - .37) * 160))
        auf(np.maximum(ax - .045 - .35 * np.abs(y - .40), np.abs(y - .40) - .075), .062 + 0 * x)
        # Rosetten oder Schnecken
        X, Y, r = ax - .154, y - .375, .102
        a, w = np.hypot(X, Y), np.arctan2(Y, X)
        if self.g:
            b = .55 + .45 * np.abs(np.cos(w * 3))
            auf(a - r, np.where(a > .074, .105 + .010 * np.cos((a - .088) * 200), np.where(a < .020, .098, .055 + .040 * glatt(b + .06, b - .20, a / .066))))
            # Rankenarm, äußere Schnecke, Nebenschnecke
            d = np.minimum(zug(ax, y, [(.10, .285), (.18, .255), (.27, .285), (.34, .345)]), zug(ax, y, [(.20, .20), (.30, .215), (.36, .28), (.42, .325)]))
            auf(d - .030, .085 + .014 * np.cos(d * 190))
            d, v = volute(ax - .420, y - .245, .086, -1)
            auf(d, .090 + .030 * v)
            d, v = volute(ax - .318, y - .375, .036, 1, 1.3)
            auf(d, .075 + .022 * v)
            auf(np.maximum(ax - .500, y - np.interp(ax, [0, .20, .30, .40, .50], [.33, .27, .25, .26, .24])), .045 + 0 * x)
        return S, H

    def __call__(self, p):
        x, y, z = -p[:, 0], p[:, 1], -p[:, 2]
        S, H = self.feld(x, y)
        z = z - (.030 * np.clip((y - .60) / .34, 0, 1) ** 2 if self.g else 0)          # die Spitzen neigen sich nach vorn
        return np.maximum(np.maximum(S * .9, (z - H) * .55), -z - (.085 if self.g else .0))


class Stele(Krone):
    """Eiförmiger Aufsatz der Fenster mit Dreiecksgiebel: gerahmtes Feld mit siebenteiliger Palmette über zwei Schnecken. 2,3-fach vergrößert"""

    def __init__(self):
        self.g = False
        self.lo, self.hi = V3(-.26, -.01, -.06), V3(.26, .72, .47)

    def feld(self, x, y):
        ax = np.abs(x)
        w = np.interp(y, [0, .06, .14, .26, .36, .46, .55, .63, .675, .70], [.165, .205, .229, .235, .226, .200, .158, .098, .045, .004])
        S = np.maximum((ax - w) * .86, -y)
        H = .034 * glatt(-.040, -.026, S)
        T = [(0, .640), (.098, .585), (.168, .470), (.178, .330)]
        s, h = faecher(x, y, T, (0, .20), .052)
        H = np.maximum(H, np.where(s < 0, .006 + .030 * h, 0))
        d, v = volute(ax - .098, y - .125, .052, -1, 1.6)
        H = np.maximum(H, np.where(d < 0, .014 + .022 * v, 0))
        d = np.minimum(zug(ax, y, [(.0, .235), (.045, .195), (.090, .180)]), zug(ax, y, [(0, .06), (.05, .062), (.10, .070)])) - .014
        return S, np.maximum(H, np.where(d < 0, .036, 0))

    def __call__(self, p):
        x, y, z = -p[:, 0], p[:, 1], -p[:, 2]
        S, H = self.feld(x, y)
        return np.maximum(np.maximum(S * .9, (z - H) * .55), -z - .45)


class Greif:
    """Greif im Bildmaß: blickt nach +X, Boden Y = 0, Schauseite +Z. schild: Prellerstraße"""

    def __init__(self, schild=False):
        self.s = schild
        self.lo, self.hi = V3(-.66, -.01, -.40), V3(.72, 1.22, .40)

    def __call__(self, p):
        P = p * V3(-1, 1, -1)
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        m = np.stack([x, y, np.abs(z)], 1)
        o = lambda *c: V3(*c)          # noqa: E731
        # Rumpf: sitzender Löwe mit aufgerichteter Brust
        d = kette(P, (o(-.265, .235, 0), o(-.200, .350, 0), o(-.060, .470, 0), o(.075, .550, 0)), (.145, .142, .136, .152), .06)
        d = smin(d, ell(P, o(.115, .545, 0), V3(.158, .190, .150)), .05)
        d = smin(d, ell(m, o(.120, .500, .098), V3(.098, .130, .070)), .018)                    # Schulterblatt
        d = smin(d, ell(m, o(.205, .560, .050), V3(.070, .115, .062)), .014)                    # Brustmuskeln, in der Mitte geteilt
        # Hinterläufe
        d = smin(d, ell(m, o(-.235, .245, .095), V3(.150, .175, .085)), .04)
        d = smin(d, kette(m, (o(-.225, .250, .120), o(-.075, .345, .150), o(-.118, .190, .150), o(-.155, .070, .140)), (.092, .064, .043, .035), .025), .022)
        d = smin(d, kapsel(m, o(-.150, .042, .135), o(-.010, .036, .140), .040, .038), .025)
        for i in range(4):
            d = smin(d, kapsel(m, o(-.030, .038, .112 + .019 * i), o(.036 - .006 * abs(i - 1.5), .022, .108 + .022 * i), .019, .014), .008)
        d = smin(d, kette(m, (o(-.330, .300, .120), o(-.240, .385, .150), o(-.120, .375, .160)), (.030, .040, .026), .03), .020)          # Muskelwulst am Schenkel
        # stehender Vorderlauf auf dem Felsblock (Schauseite)
        d = smin(d, kette(P, (o(.125, .520, .090), o(.150, .350, .105), o(.270, .200, .105), o(.335, .130, .105)), (.105, .070, .050, .044), .03), .035)
        d = smin(d, kapsel(P, o(.130, .365, .100), o(.090, .310, .100), .040, .012), .02)          # Haarbüschel am Ellbogen
        d = smin(d, ell(P, o(.395, .125, .105), V3(.078, .042, .056)), .02)
        for i in range(4):
            c = .105 + (i - 1.5) * .030
            d = smin(d, kette(P, (o(.420, .128, c), o(.468, .128, c), o(.492, .092, c)), (.020, .021, .013), .01), .006)
        r = kasten(P, o(.345, .036, .105), (.115, .050, .085), .018) + .010 * np.sin(x * 31 + z * 17) * np.sin(y * 40 + x * 11)
        d = np.minimum(d, r)
        # erhobene Pranke (Hausseite)
        E, H = ((.310, .350), (.355, .520)) if not self.s else ((.335, .470), (.415, .610))
        d = smin(d, kette(P, (o(.140, .540, -.090), o(E[0], E[1], -.110), o(H[0], H[1], -.105)), (.100, .056, .042), .03), .035)
        d = smin(d, kapsel(P, o(E[0], E[1], -.11), o(E[0] - .02, E[1] - .06, -.11), .040, .012), .02)
        if not self.s:
            d = smin(d, ell(rot_z(P - o(.395, .600, -.105), .25), V3(0, 0, 0), V3(.047, .074, .060)), .02)
            for a, b, c in ((.440, .748, -.075), (.490, .725, -.105), (.480, .655, -.135), (.420, .520, -.120)):
                e = o(.405, .630 if b > .6 else .580, .5 * (c - .105))
                k = o(.5 * (e[0] + a) + .012, .5 * (e[1] + b), c)
                d = smin(d, kette(P, (e, k, o(a, b, c), o(a + .022, b - .010, c)), (.026, .022, .023, .009), .008), .006)
        else:
            d = smin(d, ell(P, o(.455, .665, -.095), V3(.050, .050, .056)), .02)
            for i in range(4):
                c = -.095 + (i - 1.5) * .028
                d = smin(d, kette(P, (o(.470, .690, c), o(.515, .712, c), o(.545, .690, c)), (.020, .019, .012), .01), .006)
        # Hals und Kopf
        n = kette(P, (o(.065, .640, 0), o(.030, .770, 0), o(.015, .900, 0), o(.035, .985, 0)), (.150, .122, .098, .088), .05)
        t = np.clip((y - .56) / .40, 0, 1)
        w = np.arctan2(z, x - .03)
        zeile = y / .062 + .12 * np.sin(w * 4)
        ro = np.floor(zeile)
        q1 = np.abs(np.mod(w * 2.9 + .5 * np.mod(ro, 2) + .16 * np.sin(y * 70 + w * 2), 1) - .5) * 2
        locke = np.clip(1.25 * (1 - np.mod(zeile, 1)) - 1.15 * q1 ** 1.4, 0, 1) - .22 * np.cos(q1 * 9)
        n = n - .017 * locke * glatt(1.04, .98, y)
        d = smin(d, n, .03)
        k = P - o(.050, 1.005, 0)
        km = np.stack([k[:, 0], k[:, 1], np.abs(k[:, 2])], 1)
        h = smin(ell(k, o(0, 0, 0), V3(.092, .078, .074)), ell(k, o(.065, .010, 0), V3(.060, .052, .050)), .03)
        h = smin(h, kapsel(km, o(.030, .062, .042), o(.100, .036, .034), .020, .013), .010)          # Brauen
        h = smin(h, np.linalg.norm(km - o(.062, .030, .046), axis=1) - .015, .003)                    # Augen
        s = kette(k * V3(1, 1, 1.3), (o(.070, .006, 0), o(.125, .016, 0), o(.172, .006, 0), o(.198, -.024, 0), o(.204, -.066, 0)), (.048, .041, .029, .016, .002), .02)
        s = smax(s, -(k[:, 1] + .024) - 3.2 * np.maximum(k[:, 0] - .166, 0), .005)
        h = smin(h, s, .010)
        u = kette(k * V3(1, 1, 1.2), (o(.030, -.055, 0), o(.088, -.118, 0), o(.140, -.166, 0), o(.163, -.158, 0)), (.042, .031, .017, .003), .02)
        h = smin(h, u, .012)
        h = smin(h, kette(k, (o(.065, -.055, 0), o(.125, -.082, 0), o(.156, -.072, 0)), (.015, .013, .005), .01), .004)          # Zunge
        d = smin(d, h, .020)
        e = kette(km, (o(-.045, .050, .050), o(-.040, .105, .062), o(-.012, .162, .066)), (.026, .023, .005), .02)
        d = smin(d, smax(e * .9, -ell(km, o(-.018, .098, .082), V3(.014, .042, .018)), .004), .010)
        # Flügel, beidseits gleich: Lage in der Flügelebene (s nach hinten, y hoch, n nach außen)
        ca, sa = np.cos(.31), np.sin(.31)
        q_, zz = -(x - .02), np.abs(z) - .105
        s, nn = q_ * ca + zz * sa, -q_ * sa + zz * ca
        A = ((.125, .600), (.085, .690), (.075, .785), (.125, .865), (.215, .890))
        T = ((.655, 1.060), (.700, .985), (.715, .900), (.705, .812), (.672, .728), (.622, .655), (.562, .594), (.495, .546), (.425, .512), (.355, .490))
        f = np.full(x.shape, 9.0)

        def blatt(a, b, br, lage, dick=.010):
            nonlocal f
            a, b = np.array(a), np.array(b)
            L = np.linalg.norm(b - a)
            e = (b - a) / L
            u, l = (s - a[0]) * e[0] + (y - a[1]) * e[1], -(s - a[0]) * e[1] + (y - a[1]) * e[0]
            t = np.clip(u / L, 0, 1)
            w = br * (.5 + .5 * np.clip(t / .3, 0, 1)) * np.sqrt(np.clip(1 - np.clip((t - .84) / .16, 0, 1) ** 2, 0, 1))
            g = np.maximum(np.maximum(np.abs(l) - w, np.maximum(-u, u - L)) * .85, np.abs(nn - lage + .30 * l) - dick - .005 * np.exp(-(l / .006) ** 2))
            f = smin(f, g, .003)
        B = np.array(A)
        ort = lambda t: np.array([np.interp(t, np.linspace(0, 1, 5), B[:, i]) for i in (0, 1)])          # noqa: E731
        for i, b in enumerate(T):
            blatt(ort(1 - .88 * i / 9), b, .0335 - .0010 * abs(i - 4), .012 + .0016 * i)
        for i in range(8):                                   # Deckfedern
            a = ort(1 - .95 * i / 7)
            b = a + (np.array(T[min(i + 1, 9)]) - a) * (.60 if i < 5 else .70)
            blatt(a, b, .033, .032, .009)
        for i in range(6):
            a = ort(.92 - .90 * i / 5)
            b = a + (np.array(T[min(int(i * 1.6) + 1, 9)]) - a) * .30
            blatt(a, b, .030, .048, .008)
        a = kette(np.stack([s, y, nn * .8], 1), [o(.13, .545, .0), *[o(*c, .020) for c in A], o(.330, .893, .015), o(.480, .935, .012), o(.640, 1.050, .010)], (.040, .036, .034, .034, .032, .029, .024, .018, .009), .03)
        f = smin(f, a, .010)
        d = smin(d, f, .012)
        for j, (x0, y0, y1, k0) in enumerate(((-.24, .500, .425, 7), (-.22, .555, .485, 6), (-.19, .610, .545, 5))):          # Federreihen auf der Flanke
            for i in range(k0):
                c = x0 + .058 * i
                hz = .150 + .012 * j - .25 * max(c - .02, 0) - .10 * max(-.12 - c, 0)
                d = smin(d, ell(m, o(c - .012, .5 * (y0 + y1) + .10 * c, hz), V3(.030, .5 * (y0 - y1) + .012, .018)), .005)
        # Schweif mit Quaste
        d = smin(d, kette(P, (o(-.340, .110, -.02), o(-.440, .200, -.02), o(-.425, .330, -.02), o(-.440, .440, -.02), o(-.505, .480, -.02), o(-.560, .430, -.02)), (.040, .028, .023, .021, .020, .020), .03), .02)
        d = smin(d, kette(P, (o(-.545, .455, -.02), o(-.580, .370, -.02), o(-.565, .285, -.02), o(-.555, .235, -.02)), (.018, .036, .030, .004), .03) - .004 * np.sin(x * 190 + y * 60), .010)
        return d


def schildplatte(p):
    """Rossstirnschild auf der Kante stehend, quer zur Blickrichtung"""
    x, y, z = -p[:, 0] - .600, p[:, 1], -p[:, 2] + .035
    hw = np.interp(y, [.0, .06, .20, .42, .55, .56, .68, .685, .76], [.06, .120, .185, .215, .190, .165, .165, .215, .195])
    c = .050 * np.cos(np.clip(z / .22, -1, 1) * 1.4) - .040
    d = np.maximum(np.maximum((np.abs(z) - hw) * .8, np.maximum(-y, y - .760 + .04 * np.abs(z) / .2)), np.abs(x - c) - .036)
    return smin(d, np.maximum(np.maximum(np.abs(np.abs(z) - hw + .022) - .010, np.maximum(-y, y - .72)), np.abs(x - c - .036) - .008), .004)


FELD = (512, 360)               # Kartenfeld je Seite eines Greifs
INNEN = (256, 192)              # Innenseite des jeweils hinteren Flügels, die der vordere sonst verdeckt


def greif(schild, stufen=(0, 1)):
    """-> (Karte der Schauseite, Karte der Rückseite), Teile je Stufe"""
    fn = Greif(schild)
    d = .0036
    kk = [Karte(m - FELD[0] / 2 * d, m + FELD[0] / 2 * d, 1.285, *FELD, .6) for m in (.03, -.03)]
    kk += [Karte(a, a + INNEN[0] * d, 1.06, *INNEN, .6) for a in (-.76, .76 - INNEN[0] * d)]
    kk = [(kk[0], False, 0), (kk[1], True, 0), (kk[2], False, -1), (kk[3], True, 1)]
    F = st(.55, 0.0)
    T = [(Form(lambda p: fn(p), (-.72, -.01, -.40), (.66, 1.22, .40)), .0065, 6200, GREIF, F)]
    if schild:
        T.append((Form(schildplatte, (-.67, -.005, -.21), (-.53, .775, .28)), .009, 180, GREIF, F))
        T.append((Lage(krone_((0, 0, 0), .062), q(.030, 1.105, 0), 0, 1.0), .0055, 330, GREIF, F))
    return kk, bauen(T, stufen, karte=kk, name="greif%d" % schild, quellen=(os.path.abspath(__file__), os.path.abspath(sys.modules["relief"].__file__)))


GREIF = "Altstein#9d8768"


def aufteilen(teile, stein, alter, haut):
    """Vorderseite aus der Karte, Rücken und Kanten in glattem Stein"""
    aus = []
    for _, _, P, N in teile:
        n = np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3])
        v = np.repeat(n[:, 2] > .30 * np.linalg.norm(n, axis=1), 3)
        aus += [(haut, st(alter, 0.0), P[v], N[v]), (stein, st(alter, 0.0), P[~v], N[~v])]
    return [a for a in aus if len(a[2])]


def giebelkrone(stufen=(0, 1)):
    fn = Krone(True)
    return bauen([(fn, .0105, 1500, "x", st())], stufen, name="krone", quellen=(os.path.abspath(__file__),))


def stele(stufen=(0, 1)):
    return bauen([(Stele(), .015, 130, "x", st())], stufen, name="stele", quellen=(os.path.abspath(__file__),))


def fensterpalmette(stufen=(0, 1)):
    fn = Krone(False)
    A = bauen([(fn, .0105, 260, "x", st())], stufen, name="palmette", quellen=(os.path.abspath(__file__),))
    aus = {}
    for s, l in A.items():                                   # die Rückseite liegt auf der Wand
        m, f, P, N = l[0]
        g = np.repeat(P.reshape(-1, 3, 3)[:, :, 2].max(1) > .004, 3)
        aus[s] = [(m, f, P[g], N[g])]
    return aus


ECKEN = dict(krone=(-1, .54), palmette=(1, .34), stele=(1, .83))            # Bildseite, Abstand vom Rand des Relieffelds


def stempeln(k, welche):
    """Krönung in die freie obere Ecke der Reliefkarte legen, gibt die Verschiebung zurück"""
    fn = Stele() if welche == "stele" else Krone(welche == "krone")
    dx = ECKEN[welche][0] * (k.w - ECKEN[welche][1])
    dy = k.y1 - (.705 if welche == "stele" else .955)
    H, B = k.Z.shape
    X, Y = np.meshgrid(k.x0 + (np.arange(B) + .5) * k.d - dx, k.y1 - (np.arange(H) + .5) * k.d - dy)
    m = (X > fn.lo[0]) & (X < fn.hi[0]) & (Y > fn.lo[1]) & (Y < .96)
    e = .0016
    h = lambda x, y: np.where(fn.feld(x, y)[0] < 0, fn.feld(x, y)[1], 0)          # noqa: E731
    k.Z[m] = h(X[m], Y[m])
    gx, gy = ((h(X[m] + a, Y[m] + b) - h(X[m] - a, Y[m] - b)) / (2 * e) for a, b in ((e, 0), (0, e)))
    g = np.stack([-np.clip(gx, -2.2, 2.2), -np.clip(gy, -2.2, 2.2), np.ones(m.sum())], 1)
    k.N[m] = g / np.linalg.norm(g, axis=1, keepdims=True)
    return dx, dy


if __name__ == "__main__":
    from relief import schau
    if len(sys.argv) > 1:
        for i in (0, 1):
            for j, (k, _, _) in enumerate(greif(bool(i))[0]):
                np.savez_compressed(os.path.join(sys.argv[1], f"k_g{i}{j}.npz"), Z=k.Z, N=k.N)
    import time
    t = time.time()
    for w, A in (("krone", giebelkrone()), ("palmette", fensterpalmette()), ("greif", greif(False)[1]), ("greif mit Schild", greif(True)[1])):
        print(w, {s: sum(len(a[2]) for a in l) // 3 for s, l in A.items()}, round(time.time() - t, 1), "s")
