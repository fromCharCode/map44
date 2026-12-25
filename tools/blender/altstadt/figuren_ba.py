"""Bacchus auf dem trunkenen Esel (Georg Wrba, 1910) am Eingang des Ratskellers, Bronze.

Abstandsfunktion in Metern, Blick nach -z, Boden der Bronzeplatte bei y = 0. Nach neun Fotos: Der Esel liegt mit untergeschlagenen
Läufen, reckt den Hals und schreit; der Reiter hält rechts Trauben am Schenkel und hebt links die Schale.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, kasten, rot_x, rot_y, rot_z
from figuren_fein import kopf, hand
from figuren_rh import T_

PI = math.pi


def _kette(p, P, k=.03):
    """Kapseln entlang eines Linienzugs [(Ort, Halbmesser)]"""
    d = np.full(len(p), 9.0)
    for (a, r0), (b, r1) in zip(P, P[1:]):
        d = smin(d, kapsel(p, V3(*a), V3(*b), r0, r1), k)
    return d


def _eselskopf(p):
    """Kopf im eigenen Raum: Genick im Ursprung, Schnauze nach -z, Maul offen"""
    m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
    d = kapsel(p, V3(0, -.01, -.02), V3(0, -.015, -.22), .118, .096)                                # Stirn
    d = smin(d, kapsel(p, V3(0, -.015, -.22), V3(0, -.035, -.46), .088, .070), .04)                 # Nasenbein
    d = smin(d, ell(m, V3(.052, -.095, -.10), V3(.052, .115, .125)), .04)                          # Ganaschen
    d = smin(d, ell(p, V3(0, -.055, -.50), V3(.082, .058, .070)), .03)                             # Oberlippe
    d = smin(d, ell(m, V3(.045, -.030, -.525), V3(.034, .034, .038)), .015)                        # Nüstern
    d = smax(d, -ell(m, V3(.048, -.030, -.560), V3(.014, .020, .022)), .008)
    u = kapsel(p, V3(0, -.150, -.10), V3(0, -.205, -.40), .058, .040)                              # Unterkiefer hängt
    u = smin(u, ell(p, V3(0, -.205, -.43), V3(.050, .034, .052)), .02)
    d = smin(d, u, .03)
    d = smax(d, -kapsel(p, V3(0, -.120, -.62), V3(0, -.115, -.30), .040, .016), .012)              # Maulspalt
    d = np.minimum(d, kapsel(p, V3(0, -.165, -.32), V3(0, -.158, -.470), .030, .024))              # Zunge
    for i in range(3):                                                                             # Schneidezähne oben
        d = np.minimum(d, ell(m, V3(.010 + .018 * i, -.108 + .003 * i, -.535 + .010 * i * i), V3(.0095, .017, .008)))
    d = smax(d, -ell(m, V3(.098, .030, -.165), V3(.024, .024, .036)), .014)                        # Auge
    d = np.minimum(d, ell(m, V3(.082, .030, -.165), V3(.022, .021, .026)))
    d = smin(d, kapsel(m, V3(.074, .066, -.200), V3(.104, .058, -.120), .016, .012), .012)
    o = m - V3(.082, .080, .020)                                                                   # Ohren nach hinten gelegt
    o = rot_x(rot_z(o, .62), -1.90)
    ohr = ell(o, V3(0, .150, 0), V3(.050, .175, .032))
    ohr = smax(ohr, -ell(o, V3(.012, .170, -.034), V3(.030, .135, .030)), .010)
    return smin(d, ohr, .02)


def _esel(p):
    m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
    d = _kette(p, [((0, .42, .62), .30), ((0, .45, .20), .335), ((0, .47, -.22), .305)], .10)
    d = smin(d, ell(m, V3(.215, .36, .66), V3(.200, .315, .330)), .07)                             # Kruppe und Keulen
    d = smin(d, _kette(m, [((.34, .24, .56), .125), ((.40, .20, .24), .085), ((.42, .12, .46), .050), ((.44, .075, .12), .042)], .03), .04)
    d = smin(d, _kette(p, [((0, .52, .92), .040), ((.10, .30, 1.02), .032), ((.24, .09, .98), .034), ((.36, .06, .86), .050)], .02), .03)      # Schweif
    # Hals steigt steil auf, Brust tritt vor
    hals = _kette(p, [((0, .50, -.26), .275), ((.01, .78, -.42), .205), ((.03, 1.04, -.53), .150), ((.045, 1.20, -.55), .120)], .07)
    d = smin(d, hals, .08)
    d = smin(d, ell(m, V3(.120, .42, -.42), V3(.140, .200, .140)), .06)
    maehne = np.maximum(np.abs(p[:, 0] - .10 * np.clip(p[:, 1] - .7, 0, 1)) - .018 + .006 * np.sin(p[:, 1] * 120), 0)
    kamm = _kette(p, [((.0, .84, -.22), .045), ((.03, 1.08, -.36), .040), ((.045, 1.28, -.44), .045)], .02)
    d = smin(d, np.maximum(kamm, maehne - .012), .015)
    # Vorderläufe: rechts Knie hochgestellt, links nach vorn gelegt, beide Hufe eingeschlagen
    d = smin(d, _kette(p, [((.20, .40, -.36), .120), ((.23, .37, -.74), .078), ((.17, .13, -.60), .048), ((.12, .075, -.78), .042)], .025), .04)
    d = smin(d, kapsel(p, V3(.12, .075, -.78), V3(.10, .060, -.87), .045, .054), .012)
    d = smin(d, _kette(p, [((-.20, .34, -.36), .118), ((-.24, .15, -.78), .080), ((-.22, .10, -.86), .070), ((-.15, .075, -.55), .044)], .025), .04)
    d = smin(d, kapsel(p, V3(-.15, .075, -.55), V3(-.13, .060, -.44), .044, .054), .012)
    k = rot_y(p - V3(.045, 1.235, -.56), -.16)
    k = rot_x(k, .80)
    d = smin(d, _eselskopf(k / 1.10) * 1.10, .035)
    return np.minimum(d, kasten(p, V3(0, .10, .22), (.27, .12, .50), .03))                     # Stützblock unter dem Leib


def _reiter(p):
    m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = ell(p, V3(0, .905, .13), V3(.190, .145, .165))                                             # Becken
    d = smin(d, ell(p, V3(0, 1.12, .125), V3(.196, .215, .142)), .07)
    d = smin(d, ell(p, V3(0, 1.335, .115), V3(.250, .205, .168)), .06)                             # Brustkorb
    d = smin(d, kapsel(m, V3(.05, 1.485, .125), V3(.240, 1.455, .125), .078, .074), .05)
    d = smin(d, ell(m, V3(.100, 1.390, -.012), V3(.122, .074, .036)), .030)                         # Brustmuskeln
    for i, yy in enumerate((1.225, 1.150, 1.070)):                                                  # Bauch
        d = smin(d, ell(m, V3(.045, yy, .004 - .004 * i), V3(.044, .036, .016)), .020)
    d = smax(d, -kapsel(p, V3(0, 1.44, -.062), V3(0, 1.02, -.026), .008), .018)
    d = smin(d, kapsel(m, V3(.030, 1.42, .235), V3(.045, 1.02, .225), .045, .050), .04)             # Rückenstrecker
    # Beine umfassen den Leib; rechts Unterschenkel zurück, links gestreckt nach vorn
    for sx, kn, fu, sp in ((1, V3(.385, .745, -.225), V3(.435, .110, -.020), V3(.445, .045, -.200)), (-1, V3(-.375, .735, -.280), V3(-.415, .115, -.400), V3(-.415, .045, -.590))):
        hu = V3(sx * .115, .875, .06)
        d = smin(d, kapsel(p, hu, kn, .132, .084), .05)
        d = smin(d, ell(p, hu * .52 + kn * .48 + V3(0, .035, -.02), V3(.095, .075, .125)), .04)
        d = smin(d, ell(p, kn + V3(sx * .004, .010, -.030), V3(.058, .062, .050)), .02)
        d = smin(d, kapsel(p, kn, fu, .074, .048), .03)
        d = smin(d, ell(p, kn * .66 + fu * .34 + V3(sx * .010, 0, .042), V3(.058, .130, .062)), .03)
        d = smin(d, kapsel(p, kn * .85 + fu * .15 + V3(0, 0, -.048), fu + V3(0, .05, -.030), .022, .018), .015)
        d = smin(d, kapsel(p, fu + V3(0, -.030, .045), sp, .046, .034), .025)
        r = (sp - fu) * V3(1, 0, 1)
        r = r / np.linalg.norm(r)
        q = V3(-r[2], 0, r[0])
        for i in range(5):                                                                          # Zehen
            a = sp + q * (-.036 + .018 * i) - V3(0, .010, 0)
            d = smin(d, kapsel(p, a, a + r * (.052 - .005 * abs(i - (1 if sx > 0 else 3))), .0135, .0120), .005)
    # Lendentuch
    th = np.arctan2(x, -(z - .11))
    tuch = np.maximum(np.abs(np.hypot(x / .205, (z - .12) / .185) - 1) * .19 - .014 - .006 * np.sin(9 * th + 30 * y), np.abs(y - .955 + .03 * np.cos(th)) - .055)
    d = smin(d, tuch, .02)
    d = smin(d, ell(p, V3(0, .895, -.075), V3(.105, .085, .055)) - .0025 * np.sin(x * 60 + 1.2 + 14 * y), .03)
    # Arme
    sr, el, hr = V3(.285, 1.440, .120), V3(.440, 1.140, .160), V3(.415, .955, -.095)
    sl, em, hl = V3(-.285, 1.445, .115), V3(-.400, 1.165, -.035), V3(-.330, 1.450, -.190)
    for sh, e, h in ((sr, el, hr), (sl, em, hl)):
        d = smin(d, ell(p, sh + V3(0, -.010, 0), V3(.100, .108, .100)), .035)
        d = smin(d, kapsel(p, sh, e, .078, .060), .03)
        d = smin(d, ell(p, sh * .5 + e * .5 + V3(0, .0, -.030), V3(.050, .095, .048)), .025)
        d = smin(d, kapsel(p, e, h, .062, .038), .022)
        d = smin(d, ell(p, e * .72 + h * .28, V3(.056, .062, .060)), .025)
    f = 2.35
    d = smin(d, hand(p / f, hr / f, V3(.10, -.55, -.75), V3(.85, .35, -.10), 1, .50) * f, .012)
    d = smin(d, hand(p / f, hl / f, V3(.05, .55, -.75), V3(0, -.85, -.45), -1, .10) * f, .012)
    # Hals und Kopf, leicht zur Schale geneigt
    d = smin(d, kapsel(p, V3(0, 1.470, .115), V3(-.012, 1.640, .055), .078, .066), .035)
    d = smin(d, kapsel(m, V3(.060, 1.640, .080), V3(.020, 1.470, .020), .020, .016), .02)
    s = 1.98
    k = rot_x(rot_y(p - V3(-.014, 1.755, .010), .16), -.13) / s
    return smin(d, kopf(k, 'johann', .7) * s, .012)


def _trauben():
    r = np.random.default_rng(12)
    out = []
    for i in range(46):
        t = (i + .5) / 46
        w = i * 2.39996
        b = .098 * (1 - .62 * t) * (.75 + .25 * math.sin(t * 9))
        out.append(V3(.470 + b * math.cos(w), .905 - .310 * t, -.205 + b * math.sin(w)) + r.uniform(-.008, .008, 3))
    return np.array(out)


_TRAUBEN = _trauben()


def _schale(p):
    """flache Trinkschale mit gerippter Unterseite"""
    q = p - V3(-.325, 1.590, -.290)
    r, a = np.hypot(q[:, 0], q[:, 2]), np.arctan2(q[:, 2], q[:, 0])
    au = .060 + .125 * np.clip(q[:, 1] / .085, 0, 1) ** .55
    d = np.maximum(r - au - .004 * np.cos(16 * a), np.maximum(-q[:, 1], q[:, 1] - .085)) * .75
    d = smax(d, -ell(p, V3(-.325, 1.700, -.290), V3(.170, .092, .170)), .006)
    d = smin(d, np.maximum(np.abs(r - .186) - .010, np.abs(q[:, 1] - .082) - .008), .004)
    return smin(d, kapsel(p, V3(-.325, 1.535, -.280), V3(-.325, 1.595, -.290), .040, .050), .012)


def _bacchus(p):
    d = smin(_esel(p), _reiter(p), .012)
    kern = np.linalg.norm(p - V3(.470, .755, -.205), axis=1) - .20
    tr = np.where(kern > .12, kern, 0)
    nah = kern <= .12
    if nah.any():
        q = p[nah]
        t = np.full(len(q), 9.0)
        for c in _TRAUBEN:
            t = np.minimum(t, np.linalg.norm(q - c, axis=1) - .029)
        tr[nah] = t
    d = np.minimum(d, tr)
    d = smin(d, _schale(p), .006)
    platte = kasten(p, V3(0, .018, .02), (.50, .030, .96), .012) - .004 * np.sin(p[:, 0] * 23) * np.sin(p[:, 2] * 19)
    return np.maximum(smin(d, platte, .015), -p[:, 1])


FIG = {'rh_bacchus': T_((-.58, -.01, -1.22), (.62, 2.02, 1.12), _bacchus, 26000)}
FIG['rh_bacchus'].nz = 230
