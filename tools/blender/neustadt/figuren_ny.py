"""Figurengruppen der beiden Nymphenbrunnen am Neustädter Markt als Abstandsfelder, in Metern.

Belegt: Haltung und Größe aus je einem Frontfoto (2011 und 2016) mit dem Sockel als Maßstab: lagernde Nymphe auf einem Delphin, am westlichen
Brunnen mit zwei Kindern, am östlichen mit einem Kind und einem Ruder aus Kupfer. Ursprung ist die Mitte der Sockeloberkante, x nach rechts
und +z zum Betrachter. Angenommen: alle Tiefen, die Rückseiten und verdeckte Glieder.
Abweichung vom Original: Die Nymphen und Kinder tragen ein geschlossenes Gewand.
"""
import math
import numpy as np
from figuren import V3, smin, smax, grat
from leiblib import *

FIG = {}


def fels(ph, h):
    """flacher, grob behauener Fels über dem Sockel; h = Höhe über x, zur Rückseite hin etwas höher"""
    X, H = zip(*h)

    def f(p):
        x, y, z = p.T
        o = np.interp(x, X, H) + .05 * np.clip(-z / .3, 0, 1) - .13 * np.abs(z / .47) ** 5
        o = o + .020 * grat(x * 7 + 2.2 * np.sin(z * 5 + ph)) + .014 * np.sin(x * 23 + ph) * np.sin(z * 19 + 2 * ph)
        r = .022 * np.sin(x * 7 + ph) + .016 * grat(x * 15 + 9 * y + ph) + .012 * np.sin(x * 31 - 26 * y + ph) + .014 * grat(26 * y + 3 * np.sin(x * 4))
        s = .026 * np.sin(z * 9 + 5 * y + ph) + .016 * grat(z * 14 - 8 * y + ph) + .012 * np.sin(z * 33 + 24 * y)
        return np.maximum(np.maximum((y - o) * .75, (np.abs(z) - .455 - r + .10 * np.clip(y, 0, .4)) * .75), (np.abs(x) - 1.245 - s + .14 * np.clip(y, 0, .4)) * .75)
    return flaeche_(f, [(-1.30, -.03, -.50), (1.30, .56, .50)], .04, .02)


def wedel(p, w, q, L, n, b, r=.034, ph=0.0, roll=.10):
    """Blattflosse: n Finger strahlen aus w in Richtung L (Punkte) und rollen am Ende ein; q = Flächennormale"""
    w, q = np.asarray(w, float), eins(q)
    e = np.asarray(L, float) - w
    s = eins(np.cross(q, e))
    d = np.full(len(p), 9.0)
    for i in range(n):
        t = (i / max(1, n - 1) - .5) * 2
        l = 1 - .28 * t * t
        z = w + e * l + s * b * t
        P = [w + s * b * t * .12, w + e * l * .40 + s * b * t * .62 + q * .040, w + e * l * .78 + s * b * t * .98 + q * .030, z + s * roll * .35 * t - q * roll * .35]
        a, _, u, v = lauf(p, glatt_(P, 3))
        c = v @ q
        breit = np.sqrt(np.maximum(0, a * a - c * c + (1.7 * c) ** 2))                                     # flacher als breit
        d = smin(d, breit - np.interp(u / 9, [0, .35, .75, 1], [r * .8, r * 1.25, r, r * .35]), .010)
    return d


def delphin(P, R, blick, kopf, laub):
    """barocker Delphin: hoher Kopf mit Wulstlippen und Kugelauge, Leib als Schlauch, Blattflossen"""
    A = schau(blick)
    kopf = np.asarray(kopf, float)

    def f(p):
        d = schweif(p, P, R, .080, .009, .6)
        q = (p - kopf) @ A.T
        d = smin(d, ell(q, V3(0, .01, .06), V3(.185, .205, .230)), .07)
        d = smin(d, ell(q, V3(0, .110, -.09), V3(.120, .085, .135)), .05)                          # Stirnwulst
        d = smin(d, ell(q, V3(0, -.045, -.130), V3(.135, .105, .130)), .05)                        # Schnauze
        lippe = lambda y0, y1, v, r: schlauch(q, [(-.145, y1, -.10), (-.115, (y0 + y1) / 2, -.20), (0, y0, -v), (.115, (y0 + y1) / 2, -.20), (.145, y1, -.10)], [r * .7, r, r * 1.12, r, r * .7])[0]
        d = smin(d, lippe(.015, -.045, .285, .036), .022)
        d = smin(d, lippe(-.150, -.085, .240, .032), .022)
        d = smax(d, -ell(q, V3(0, -.066, -.265), V3(.092, .040, .170)), .012)                      # Maul
        for s in (-1, 1):
            e = q - V3(s * .135, .085, -.075)
            r = np.linalg.norm(e, axis=1)
            d = smin(d, r - .036, .008)
            d = smin(d, np.maximum(np.abs(r - .062) - .012, np.abs(e[:, 0] * s - .012) - .028), .010)     # Lidring
            d = smin(d, wedel(q, V3(s * .165, -.02, .08), V3(s, .1, 0), V3(s * .22, -.10, .30), 4, .11, .024), .012)      # Kiemen
        return d

    def b(p):
        d = np.full(len(p), 9.0)
        for j, (w, e, br, q, n) in enumerate(laub):
            d = smin(d, wedel(p, w, q, e, n, br, ph=j), .010)
        return d
    Q = np.vstack([np.asarray(P, float), kopf[None]])
    L = [q for w, e, *_ in laub for q in (w, e)]
    return [flaeche_(f, Q, .03, .36), flaeche_(b, L, .015, .17)]


def _west():
    N = Leib(61, 1.98, (.20, .62, -.10), (.05, 1.20, -.04), (.60, 1.19, -.06), (.36, 1.52, .02), (-.36, -.06, .92), armr=((-.17, 1.17, -.12), (-.40, 1.15, -.20)), arml=((.79, .88, -.02), (.96, .56, .08)),
             beinr=((-.34, .82, -.06), (-.92, .47, .02), (-1.14, .44, .10)), beinl=((-.29, .58, .20), (-.84, .38, .25), (-1.05, .40, .33)), beckenx=(-.80, -.05, .55), art='frau', kleid='kittel', haar='lang', saum=1.0,
             haende=(False, False), ruecken=((0, 1, .2), (0, 1, .3)), kopfg=1.12, rock=((-.12, .70, .06), (-.34, .64, .08), (-.62, .47, .13)), rockr=(.100, .115, .110, .070))
    N.rockachsen = (V3(0, 1, 0), V3(0, 0, 1))
    nk = N.ko
    K = Leib(62, 1.42, (-.72, .70, -.16), (-.83, 1.00, -.11), (-.58, 1.02, -.13), (-.71, 1.25, -.05), (.62, -.10, .78), armr=((-.80, .78, .02), (-.73, .57, .12)), arml=((-.50, .88, -.10), (-.46, 1.02, .0)),
             beinr=((-.78, .50, .0), (-.80, .32, -.12)), beinl=((-.62, .50, -.02), (-.60, .32, -.14)), art='kind', kleid='kittel', haende=(False, False), kopfg=1.36, saum=1.0)
    M = Leib(63, 1.40, (-.34, .72, -.24), (-.47, .97, -.18), (-.24, .97, -.22), (-.43, 1.20, -.07), (-.15, -.55, .82), armr=((-.52, .84, -.06), (-.50, .72, .04)), arml=((-.16, .86, -.20), (-.14, .74, -.10)),
             beinr=((-.44, .52, -.12), (-.46, .34, -.24)), beinl=((-.26, .52, -.14), (-.28, .34, -.26)), art='kind', kleid='kittel', haende=(False, False), kopfg=1.36, saum=1.0)

    def tuch(p):                                                 # Bahn über der Schulter, Falten im Schoß, Zipfel vor dem Fels
        d = straehnen(p, [[(.13, 1.26, -.02), (.02, 1.29, .03), (-.05, 1.12, .07), (-.02, .92, .08), (.06, .76, .10)], [(.08, 1.27, -.08), (-.05, 1.28, -.02), (-.13, 1.08, .01), (-.10, .88, .02), (-.02, .74, .06)],
                          [(.04, 1.26, -.13), (-.10, 1.25, -.08), (-.18, 1.04, -.06), (-.15, .86, -.05), (-.10, .72, .0)], [(.10, 1.24, -.16), (-.06, 1.20, -.16), (-.14, .98, -.14), (-.08, .78, -.13), (.02, .64, -.12)]], .046, .050, .036, .005)
        d = smin(d, straehnen(p, [[(.40, .74, .10), (.12, .84, .13), (-.16, .92, .05), (-.33, .90, -.02)], [(.41, .66, .18), (.10, .75, .23), (-.20, .82, .16), (-.42, .80, .06)],
                                  [(.40, .58, .23), (.08, .64, .29), (-.22, .70, .24), (-.52, .66, .13)], [(.26, .50, .27), (-.05, .54, .31), (-.32, .58, .27), (-.64, .54, .18)]], .048, .026, .034, .006), .03)
        return smin(d, haut(p, [(.10, .66, .30), (.02, .46, .38), (-.02, .26, .43)], [(-.20, .60, .30), (-.18, .42, .38), (-.14, .30, .43)], .034, 0, .020, 2.2, 3, True), .03)
    return Szene([
        fels(1.0, [(-1.3, .26), (-1.0, .34), (-.4, .35), (.2, .36), (.7, .32), (1.05, .34), (1.3, .20)]),
        teil(N, .015), flaeche_(lambda p: schopf(p, N.R, nk, 2.12, .05, 3.0, .012), [nk - .20, nk + .20], .01), flaeche_(tuch, [(-.45, .22, -.25), (.40, 1.36, .48)], .015),
        teil(K, .012), flaeche_(lambda p: schopf(p, K.R, K.ko, 2.02, 0, 2.0, .017), [K.ko - .19, K.ko + .19], .01),
        teil(M, .012), flaeche_(lambda p: schopf(p, M.R, M.ko, 1.98, 0, 1.0, .017), [M.ko - .19, M.ko + .19], .01),
        *delphin([(.30, .47, .18), (.50, .53, .17), (.76, .49, .15), (.97, .40, .13), (1.09, .28, .17), (1.12, .14, .27)], [.185, .200, .185, .150, .105, .060], (-.18, -.20, .96), (.27, .45, .30),
                 [((.52, .46, .36), (.80, .34, .46), .13, (.1, .3, .95), 5), ((.50, .30, .42), (.70, .10, .49), .11, (0, .2, .98), 4), ((.72, .60, .30), (1.10, .50, .36), .10, (.1, .8, .6), 5), ((.84, .42, .33), (1.18, .24, .40), .12, (.2, .3, .93), 5),
                  ((.80, .24, .42), (1.02, .06, .50), .11, (.1, .2, .97), 4), ((1.04, .22, .36), (1.22, .06, .44), .08, (.4, .2, .9), 4), ((.08, .34, .42), (-.04, .12, .49), .08, (0, .2, .98), 3)]),
    ], lambda p: -p[:, 1] - .02)


def _ost():
    N = Leib(64, 1.98, (-.24, .60, -.08), (-.70, 1.13, -.02), (-.22, 1.07, -.06), (-.46, 1.42, .04), (.12, -.04, .99), armr=((-.88, 1.08, .12), (-.67, 1.36, .20)), arml=((-.13, .82, .06), (-.06, .78, .27)),
             beinr=((.24, .62, .16), (.80, .39, .24), (.99, .41, .32)), beinl=((.34, .84, -.12), (.62, .42, -.02), (.76, .36, .08)), beckenx=(-.70, .05, -.60), art='frau', kleid='kittel', haar='lang', saum=1.0,
             haende=(True, True), ruecken=((-.6, .2, .6), (0, 1, .3)), kopfg=1.12, rock=((.04, .66, .06), (.30, .66, .08), (.58, .47, .13)), rockr=(.100, .115, .110, .070))
    N.rockachsen = (V3(0, 1, 0), V3(0, 0, 1))
    nk = N.ko
    K = Leib(65, 1.18, (.80, .47, -.04), (.70, .70, .02), (.92, .70, -.06), (.86, .87, .0), (-.62, .55, .52), armr=((.62, .60, .12), (.76, .58, .18)), arml=((1.01, .56, -.04), (1.07, .38, .06)),
             beinr=((.66, .46, .16), (.72, .34, .28)), beinl=((.92, .46, .16), (.98, .33, .26)), art='kind', kleid='kittel', haende=(True, False), kopfg=1.36, saum=1.0)

    def tuch(p):
        d = straehnen(p, [[(-.44, 1.14, .02), (-.56, 1.20, .07), (-.62, 1.02, .10), (-.58, .82, .08), (-.46, .62, .08)], [(-.50, 1.18, -.03), (-.66, 1.20, .02), (-.72, 1.00, .02), (-.68, .80, .0), (-.56, .60, .02)],
                          [(-.52, 1.16, -.08), (-.72, 1.16, -.05), (-.80, .96, -.06), (-.76, .76, -.08), (-.64, .56, -.08)], [(-.44, 1.10, -.12), (-.64, 1.10, -.12), (-.72, .90, -.14), (-.68, .70, -.16), (-.52, .52, -.14)]], .046, .050, .036, .005)
        d = smin(d, haut(p, [(.10, .56, .26), (.20, .36, .36), (.42, .24, .42), (.66, .24, .42)], [(.30, .56, .24), (.40, .42, .34), (.56, .34, .40), (.74, .34, .38)], .036, 0, .020, 2.2, 2, True), .03)
        return smin(d, straehnen(p, [[(-.16, .72, .06), (.06, .80, -.02), (.26, .88, -.08), (.38, .86, -.08)], [(-.14, .62, .18), (.10, .74, .18), (.32, .74, .16), (.54, .60, .17)],
                                     [(-.10, .54, .20), (.14, .64, .25), (.38, .62, .23), (.62, .50, .20)], [(.40, .84, -.04), (.50, .68, .0), (.58, .52, .06)]], .044, .026, .034, .006), .03)
    schnecke = lambda p: schlauch(p, [(.62, .52, .22), (.72, .56, .24), (.84, .62, .24)], [.026, .052, .020])[0] - .008 * grat((p[:, 0] + .4 * p[:, 1]) * 46)
    return Szene([
        fels(2.0, [(-1.3, .20), (-1.0, .28), (-.5, .34), (.1, .32), (.6, .32), (1.0, .36), (1.3, .28)]),
        teil(N, .015), flaeche_(lambda p: schopf(p, N.R, nk, 2.12, .05, 3.0, .012), [nk - .20, nk + .20], .01), flaeche_(tuch, [(-.85, .18, -.22), (.80, 1.26, .48)], .015),
        teil(K, .012), flaeche_(lambda p: schopf(p, K.R, K.ko, 1.68, 0, 2.0, .017), [K.ko - .17, K.ko + .17], .01), flaeche_(schnecke, [(.6, .5, .2), (.86, .64, .26)], .01),
        *delphin([(-.44, .46, .18), (-.60, .56, .12), (-.82, .50, .08), (-1.00, .36, .10), (-1.10, .20, .20)], [.185, .205, .175, .130, .070], (.62, -.16, .77), (-.38, .44, .30),
                 [((-.58, .44, .36), (-.90, .36, .44), .12, (-.1, .3, .95), 5), ((-.56, .30, .42), (-.80, .10, .49), .12, (0, .2, .98), 5), ((-.74, .60, .24), (-1.06, .58, .30), .10, (-.1, .7, .7), 5), ((-.86, .40, .30), (-1.20, .30, .38), .11, (-.3, .3, .9), 5),
                  ((-.88, .22, .42), (-1.10, .06, .50), .10, (-.1, .2, .97), 4), ((-1.02, .26, .34), (-1.24, .14, .40), .08, (-.5, .2, .85), 4)]),
    ], lambda p: -p[:, 1] - .02)


def _dazu(name, f, tris, nz):
    f.tris, f.nz = tris, nz
    FIG[name] = f


_dazu('ny_west', _west(), 26000, 210)
_dazu('ny_ost', _ost(), 24000, 210)
