"""Bauplastik am Heinrich-Schütz-Haus: Kinderreigen des Erkerfrieses (1. Hälfte 16. Jahrhundert, Nachbildung) und Herme der Brüstung.

Abstandsfunktionen wie in figuren.py: Blick nach -z, +x liegt vom Betrachter aus links, die Wand liegt bei z = 0. Die Kinder stehen dicht
gedrängt auf einem Bogen, dessen Krümmung zum Erker passt (Halbmesser 1,80 m bei Maßstab 0,385). Alle tragen Lendentücher.
"""
import math
import numpy as np
from figuren import V3, smin, kapsel, ell
from figuren_alt import Gruppe
from figuren_nm import R_, linie, spirale
from figuren_co import K, _spiegel, blatt
from figuren_rh import T_

RB = 1.80 / .385


def _korb(p):
    """flacher Fruchtkorb"""
    d = ell(p, V3(0, 0, 0), V3(.150, .055, .110))
    for i in range(9):
        a = i * 2 * math.pi / 8
        r = .075 if i < 8 else 0
        d = smin(d, np.linalg.norm(p - V3(r * math.cos(a), .050 + (.03 if i == 8 else 0), r * math.sin(a) * .8), axis=1) - .042, .008)
    return d


def _trommel(p):
    r = np.hypot(p[:, 0], (p[:, 1]) * .9 + p[:, 2] * .3)
    return np.maximum(np.hypot(p[:, 0], p[:, 2]) - .095, np.abs(p[:, 1]) - .060) - .006 + 0 * r


def _floete(p):
    return kapsel(p, V3(0, 0, 0), V3(.15, -.09, -.05), .013, .018)


def _bogen(liste):
    """setzt die Teile (Figur, Bogenmaß x, Höhe, Tiefe, Drehung, Maßstab) auf den Erkerbogen"""
    T = []
    for f, x, y, z, a, s in liste:
        t = x * 1.20 / RB
        T.append((f, (math.sin(t) * (RB - z), y, RB - math.cos(t) * (RB - z)), a - t, s))
    g = Gruppe(T, platte=(.02, .01, .02))
    g.tris = 8000
    return g


def _reigen(n):
    auf = dict(armr=(V3(.175, .665, -.03), V3(.115, .900, -.04)), arml=(V3(-.175, .665, -.03), V3(-.115, .900, -.04)))
    tanz = dict(armr=(V3(.215, .600, -.05), V3(.330, .640, -.07)), arml=(V3(-.190, .690, -.02), V3(-.150, .880, -.04)))
    fass = dict(armr=(V3(.200, .560, -.06), V3(.310, .500, -.08)), arml=(V3(-.200, .560, -.06), V3(-.310, .520, -.08)))
    trom = dict(armr=(V3(.165, .520, -.08), V3(.070, .520, -.19)), arml=(V3(-.165, .560, -.08), V3(-.080, .640, -.19)))
    floe = dict(armr=(V3(.160, .610, -.10), V3(.050, .790, -.17)), arml=(V3(-.160, .590, -.11), V3(.085, .755, -.19)))
    knie = (V3(.120, .240, -.120), V3(.130, .060, -.010)), (V3(-.050, .205, -.015), V3(-.060, .042, .016))
    schritt = (V3(.075, .205, -.030), V3(.140, .050, .010)), (V3(-.090, .215, -.060), V3(-.170, .060, .000))
    if n == 'a':
        return _bogen([
            (K(401, 1, neig=.05, dreh=.3, beine=schritt, **auf), 1.00, .01, .02, .15, .93), (_korb, 1.00, .915, .0, 0, 1.0),
            (K(402, -1, neig=.15, dreh=-.5, beine=knie, **tanz), .56, .02, .03, -.35, .95),
            (K(403, 1, neig=.30, dreh=.2, **trom), .10, .00, .05, .10, .96), (_trommel, .10, .425, .185, 0, 1.0),
            (K(404, -1, neig=.10, dreh=.6, beine=schritt, **fass), -.38, .02, .02, .30, .90),
            (K(405, 1, neig=.05, dreh=-.3, **floe), -.92, .00, .04, -.20, .97), (_floete, -.86, .765, .185, .4, 1.0),
            (K(406, 1, neig=.20, dreh=.1, haar='locken', **fass), .33, .06, -.09, 0, .90), (K(407, -1, neig=.10, dreh=-.4, **tanz), -.64, .07, -.09, .2, .88), (K(408, 1, neig=.10, dreh=.5, **auf), .80, .05, -.10, 0, .84)])
    return _bogen([
        (K(411, 1, neig=.25, dreh=-.2, beine=knie, **fass), 1.02, .00, .03, .30, .94),
        (K(412, -1, neig=.05, dreh=.5, **auf), .50, .01, .02, -.10, .92), (_korb, .50, .915, .0, 0, 1.0),
        (K(413, 1, neig=.10, dreh=-.5, beine=schritt, **tanz), .02, .02, .04, .25, .96),
        (K(414, -1, neig=.35, dreh=.1, **trom), -.46, .00, .05, -.15, .92), (_trommel, -.46, .415, .180, 0, .95),
        (K(415, 1, neig=.10, dreh=.4, beine=schritt, **tanz), -.98, .01, .03, .35, .95),
        (K(416, 1, neig=.20, dreh=-.3, **floe), .76, .06, -.09, .1, .90), (K(417, -1, neig=.15, dreh=.3, **fass), -.22, .07, -.09, -.1, .88), (K(418, 1, neig=.10, dreh=-.5, **auf), -.72, .05, -.10, 0, .84)])


for _f in (_korb, _trommel, _floete):                              # Gruppe braucht die Grenzen jedes Teils
    _f.lo, _f.hi = V3(-.20, -.12, -.16), V3(.20, .14, .16)


def _herme(p):
    """Knabe mit erhobenen Armen, der aus einem nach unten schmaler werdenden Schaft wächst"""
    d = _HK(p)
    q = p[:, 1]
    b = .060 + .075 * np.clip(q / .42, 0, 1)
    schaft = np.maximum(np.maximum(np.abs(p[:, 0]) - b, np.abs(p[:, 2] + .01) - b * .75), np.maximum(q - .44, -q)) * .9
    d = np.where(q < .30, 9.0, d)
    d = smin(d, schaft, .03)
    for i in range(3):                                             # Blattgehänge auf dem Schaft
        d = smin(d, ell(p, V3(0, .34 - i * .10, -.075 - .010 * i * -1), V3(.060 - i * .010, .052, .040)), .012)
    return smin(d, np.maximum(np.maximum(np.abs(p[:, 0]) - .13, np.abs(p[:, 2]) - .11), np.abs(q - .97) - .03), .01)


_HK = K(421, 1, armr=(V3(.165, .680, -.01), V3(.080, .930, -.02)), arml=(V3(-.165, .680, -.01), V3(-.080, .930, -.02)), neig=.10, dreh=.1, tuch=False)
_H = R_((-.24, -.01, -.24), (.24, 1.02, .18), _herme)
_H.tris = 2600
# ---------------------------------------------------------------- Köhlersches Haus: Kinder bei Böttcherarbeit, Weinberg, Trauben
def _traube(p, c=(0, 0, 0), k=1.0, seed=1):
    """hängende Weintraube, oben breit, unten spitz"""
    rng = np.random.default_rng(seed)
    d = ell(p, V3(c[0], c[1] - .095 * k, c[2]), V3(.085, .150, .050) * k)
    for y in range(6):
        r = (.105 - .017 * y) * k
        n = max(1, int(6 - y))
        for i in range(n):
            a = math.pi * (i + .5) / n
            q = V3(c[0] + r * math.cos(a), c[1] - y * .046 * k, c[2] - r * .55 * math.sin(a) - .015 * k)
            d = smin(d, np.linalg.norm(p - q, axis=1) - rng.uniform(.028, .034) * k, .006)
    for sx in (-1, 1):
        d = smin(d, blatt(p, (c[0] + sx * .02 * k, c[1] + .03 * k), (c[0] + sx * .15 * k, c[1] + .09 * k), .055 * k, c[2] - .03 * k, .012), .008)
    return d


def _fass(p, c, r, h):
    """stehendes, bauchiges Fass mit Reifen, zur Hälfte in der Wand"""
    q = p - V3(*c)
    v = np.clip(q[:, 1] / h, -1, 1)
    b = r * (1 - .20 * v * v)
    R = np.hypot(q[:, 0], q[:, 2])
    d = np.maximum(R - b - .006 * np.abs(np.cos(np.arctan2(q[:, 0], q[:, 2]) * 9)), np.abs(q[:, 1]) - h) * .8
    for y in (-.80, -.42, .42, .80):
        d = smin(d, np.maximum(R - r * (1 - .20 * y * y) - .018, np.abs(q[:, 1] - y * h) - .022) * .8, .004)
    return d


def _platte_(p, lo, hi):
    """Hintergrund des Reliefs: eine dünne Bodenleiste"""
    return np.maximum(np.maximum(lo[0] - p[:, 0], p[:, 0] - hi[0]), np.maximum(np.abs(p[:, 1] - .012) - .020, np.abs(p[:, 2] + .06) - .06))


def _kind(k, x, y, z, a, s):
    def f(p):
        q = p - V3(x, y, z)
        c, n = math.cos(-a), math.sin(-a)
        q = np.stack([q[:, 0] * c + q[:, 2] * n, q[:, 1], -q[:, 0] * n + q[:, 2] * c], 1) / s
        m = np.all((q > k.lo - .06) & (q < k.hi + .06), 1)
        d = np.full(len(p), 9.0)
        if m.any():
            d[m] = k(q[m]) * s
        return d
    return f


_zieh = dict(armr=(V3(.190, .560, -.10), V3(.260, .620, -.16)), arml=(V3(-.120, .560, -.12), V3(.120, .600, -.17)))
_schlag = dict(armr=(V3(.200, .640, -.06), V3(.260, .800, -.08)), arml=(V3(-.150, .540, -.11), V3(-.020, .520, -.19)))
_leg = ((V3(.130, .230, -.050), V3(.180, .050, .010)), (V3(-.070, .215, -.030), V3(-.130, .050, .010)))


def _fass_a(p):
    """zwei Kinder richten Dauben zu, seitlich lehnen fertige Bretter"""
    d = _platte_(p, (-.86,), (.86,))
    d = smin(d, _kind(_KA, .30, .02, -.04, -.5, .60)(p), .01)
    d = smin(d, _kind(_KB, -.30, .02, -.04, .6, .60)(p), .01)
    for a, e, r in (((.42, .26), (-.10, .44), .030), ((.18, .06), (-.42, .20), .036), ((.10, .14), (-.36, .30), .024)):
        d = smin(d, linie(p, [a, e], r, z=-.10, tief=.8), .008)
    for x, h, n in ((.72, .46, -.10), (.63, .43, -.04), (-.70, .48, .08), (-.61, .45, .03)):
        d = smin(d, linie(p, [(x, .03), (x + n * .5, h)], .042, .036, z=-.02, tief=.8), .006)
    return d


def _fass_b(p):
    """zwei Kinder treiben die Reifen auf ein Fass, darüber eine Rocaille"""
    d = _platte_(p, (-.86,), (.86,))
    d = smin(d, _fass(p, (0, .225, .02), .190, .200), .008)
    d = smin(d, _kind(_KC, .46, .02, -.03, .5, .60)(p), .01)
    d = smin(d, _kind(_KD, -.46, .02, -.03, -.5, .60)(p), .01)
    d = smin(d, linie(p, [(.30, .47), (.18, .52)], .012, z=-.09), .004)
    d = smin(d, linie(p, [(-.30, .47), (-.18, .52)], .012, z=-.09), .004)
    for s in (-1, 1):
        d = smin(d, linie(p, spirale(s * .13, .50, .075, 1.57 - s * 1.57, s * 5.2), .016, .008, z=-.03), .010)
        d = smin(d, _fass(p, (s * .73, .125, -.02), .080, .105), .006)
    return d


_KA, _KB = K(431, 1, neig=.25, dreh=.2, beine=_leg, **_zieh), K(432, -1, neig=.30, dreh=-.2, beine=_leg, **_zieh)
_KC, _KD = K(433, 1, neig=.20, dreh=.3, beine=_leg, **_schlag), _spiegel(K(434, 1, neig=.20, dreh=.3, beine=_leg, **_schlag))


def _weinberg(p):
    """linke Hälfte des Portalreliefs: Kinder bei der Lese zwischen Rebstöcken auf ansteigendem Boden"""
    d = np.full(len(p), 9.0)
    for x, y, h, s in ((.40, .16, .62, 1), (.78, .10, .56, 2), (1.10, .02, .46, 3), (.10, .18, .60, 4)):
        d = smin(d, linie(p, [(x, y), (x + .03, y + h * .5), (x - .02, y + h)], .013, .009, z=-.02), .006)
        for i in range(4):
            u, q = y + h * (.30 + .22 * i), (-1) ** i
            d = smin(d, blatt(p, (x, u), (x + q * .13, u + .05), .050, -.035, .014), .006)
            d = smin(d, _traube(p, (x - q * .075, u + .02, -.02), .55, s * 7 + i), .006)
    d = smin(d, _kind(_KE, .58, .055, -.04, .3, .46)(p), .01)
    d = smin(d, _kind(_KF, .96, -.055, -.04, -.5, .44)(p), .01)
    boden = p[:, 1] - (.17 - .20 * np.clip(p[:, 0], 0, 1.3) ** 1.6) - .012 * np.sin(p[:, 0] * 23)
    return smin(d, np.maximum(np.maximum(np.maximum(boden, -boden - .10), np.abs(p[:, 2] + .03) - .05), np.maximum(-p[:, 0], p[:, 0] - 1.28)), .010)


_KE = K(441, 1, neig=.05, dreh=-.3, **dict(armr=(V3(.175, .665, -.03), V3(.150, .880, -.05)), arml=(V3(-.175, .600, -.05), V3(-.080, .520, -.16))))
_KF = K(442, -1, neig=.35, dreh=.4, beine=_leg, **_zieh)
_W = T_((-.02, -.30, -.16), (1.34, .86, .03), _weinberg, 7500)
_W2 = _spiegel(_W)
_W2.tris = 7500


FIG = {'hs_reigen_a': _reigen('a'), 'hs_reigen_b': _reigen('b'), 'hs_herme': _H,
       'hs_fass_a': T_((-.90, -.02, -.26), (.90, .66, .04), _fass_a, 5200), 'hs_fass_b': T_((-.90, -.02, -.26), (.90, .66, .04), _fass_b, 5600),
       'hs_weinberg': _W, 'hs_weinberg_r': _W2, 'hs_traube': T_((-.20, -.32, -.14), (.20, .16, .04), _traube, 900)}
