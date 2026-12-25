"""Bauplastik des Finanzministeriums als Abstandsfelder: Löwenwappen der Seitengiebel, Pfeilerkapitell, Masken, Eckzier, Säulentrommel.

Maße in Metern, Blick nach -z, +x liegt vom Betrachter aus links, die Wand liegt bei z = 0. Vorbild sind Nahfotos von Giebel, Seitenportal und
Elbfront; Eckzier und Säulentrommeln sind auf den Fotos nur in groben Zügen erkennbar und im Einzelnen frei ergänzt.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, kasten
from figuren_alt import Loewenmaske
from figuren_nm import linie, spirale, R_
from figuren_co import glatt, blatt, laub, bogen
from figuren_ku import _teil
from figuren_jp import _muschel, _m
from figuren_sk import gesicht, straehnen, rolle, oval

PI = math.pi
_LM = Loewenmaske()


def _kette(p, P, R, k=.03):
    """weich verbundene Kapseln entlang räumlicher Punkte mit eigenen Halbmessern"""
    d = np.full(len(p), 9.0)
    for a, b, r, s in zip(P, P[1:], R, R[1:]):
        d = smin(d, kapsel(p, V3(*a), V3(*b), r, s), k)
    return d


def _dreh(p, c, w):
    """Punkte um die Hochachse durch c drehen"""
    q = p - V3(*c)
    a, b = math.cos(w), math.sin(w)
    return np.stack([a * q[:, 0] + b * q[:, 2], q[:, 1], -b * q[:, 0] + a * q[:, 2]], 1)


# ---------------------------------------------------------------- Giebelwappen
def _loewe_steigend(p):
    """schreitender Löwe, der die Pranken auf den Schild legt; steht bei positivem x und blickt nach vorn"""
    d = _kette(p, [(1.16, .98, -.24), (1.42, .80, -.22), (1.75, .66, -.19), (2.08, .60, -.19), (2.28, .50, -.18)], [.27, .25, .205, .20, .20], .05)
    d = smin(d, ell(p, V3(2.20, .47, -.20), V3(.29, .29, .19)), .12)                                      # Keule
    d = smin(d, ell(p, V3(1.24, .92, -.32), V3(.21, .26, .20)), .05)                                      # Schulter
    # Hinterläufe: einer gestreckt nach außen, einer angewinkelt unter dem Leib
    d = smin(d, _kette(p, [(2.32, .42, -.24), (2.46, .28, -.24), (2.56, .15, -.21), (2.72, .06, -.25), (2.86, .055, -.27)], [.19, .120, .080, .085, .060], .05), .10)
    d = smin(d, _kette(p, [(2.08, .42, -.18), (1.92, .30, -.27), (2.02, .15, -.22), (1.86, .07, -.29), (1.72, .06, -.31)], [.17, .115, .080, .085, .055], .05), .09)
    # Vorderläufe auf dem Rollwerk
    d = smin(d, _kette(p, [(1.20, .82, -.36), (1.04, .66, -.45), (.90, .60, -.48), (.78, .56, -.50)], [.145, .105, .085, .095], .035), .03)
    d = smin(d, _kette(p, [(1.10, 1.08, -.32), (.98, .98, -.44), (.86, .98, -.47), (.76, .98, -.49)], [.130, .100, .080, .090], .035), .03)
    for cx, cy, cz in ((.72, .55, -.53), (.70, .97, -.52), (2.90, .05, -.31), (1.68, .055, -.35)):          # Zehen
        for i in (-1, 0, 1):
            d = smin(d, ell(p, V3(cx, cy + i * .042, cz) if cy > .3 else V3(cx, cy, cz + i * .05), V3(.062, .032, .042) if cy > .3 else V3(.062, .036, .030)), .010)
    d = smax(d, -ell(p, V3(1.62, .36, -.37), V3(.30, .09, .10)), .04)                                      # eingezogene Flanke
    for i in range(4):                                                                                     # Rippen
        d = smin(d, kapsel(p, V3(1.42 + .10 * i, .92 - .05 * i, -.40), V3(1.50 + .10 * i, .60 - .02 * i, -.40), .012), .03)
    # Bauchzotten
    d = _teil(d, p, (1.35, .34, -.5), (2.0, .66, -.1), lambda q: laub(np.stack([q[:, 0], q[:, 1], q[:, 2]], 1), [(1.95, .46), (1.70, .47), (1.40, .56)], .12, .035, 3, -.33, 9, (1,)), .02)
    # Schweif mit Quasten
    S = glatt([(2.38, .52), (2.64, .34), (2.86, .42), (2.78, .66), (2.46, .84), (2.38, 1.04), (2.52, 1.18), (2.70, 1.14)], 6)
    d = _teil(d, p, (2.6, .2, -.4), (3.06, .8, .05), lambda q: linie(q, spirale(2.90, .62, .10, 3.6, 6.0, 14), .040, .018, -.12), .015)
    d = _teil(d, p, (2.4, .3, -.4), (2.9, .8, .05), lambda q: linie(q, spirale(2.62, .60, .085, -.6, 5.4, 14), .036, .016, -.12), .015)
    d = _teil(d, p, (2.2, .2, -.4), (3.0, 1.4, .05), lambda q: linie(q, S, .085, .052, -.14), .035)
    for a, e in (((2.62, 1.17), (2.40, 1.30)), ((2.62, 1.17), (2.62, 1.34)), ((2.62, 1.17), (2.84, 1.26)), ((2.84, .44), (2.98, .62)), ((2.84, .42), (2.99, .34)), ((2.42, .92), (2.26, .84))):
        d = _teil(d, p, (min(a[0], e[0]) - .1, min(a[1], e[1]) - .1, -.35), (max(a[0], e[0]) + .1, max(a[1], e[1]) + .1, .05), lambda q, a=a, e=e: blatt(q, a, e, .075, -.13, .045, 3), .015)
    # Kopf mit Mähne, leicht zum Wappen gedreht
    c, g = (1.22, 1.02, -.26), .98
    q = _dreh(p, c, -.52) / g
    e = np.full(len(p), 9.0)
    nah = np.all((q > _LM.lo - .06) & (q < _LM.hi + .06), 1)
    if nah.any():
        k = q[nah]
        f = _LM(k)
        qm = _m(k)
        f = smin(f, ell(qm, V3(.106, .628, -.318), V3(.030, .021, .024)), .004)
        f = smax(f, -ell(k, V3(0, .315, -.44), V3(.085, .070, .10)), .012)                                # brüllendes Maul
        f = smin(f, ell(k, V3(0, .285, -.385), V3(.052, .020, .055)), .008)
        for u in (-.052, .052):
            f = smin(f, kapsel(k, V3(u, .372, -.455), V3(u * .92, .330, -.460), .013, .005), .004)
        L = [((.10 + .11 * i, .86 - .15 * i, -.20 + .03 * i), (.26 + .09 * i, .74 - .24 * i, -.18 + .03 * i), .075, .036) for i in range(4)]
        f = smin(f, straehnen(qm, L, 60, .016), .03)
        e[nah] = f * g
    d = smin(d, e, .03)
    M = [((1.05 + .08 * i, 1.10 - .03 * (i % 2), -.42), (1.00 + .13 * i, .72 + .05 * (i % 3), -.42 + .02 * i), .070, .030) for i in range(5)]
    d = _teil(d, p, (.9, .6, -.6), (1.7, 1.3, -.1), lambda q: straehnen(q, M, 54, .016), .03)             # Brustmähne
    return d


def _wappen(p):
    """Giebelfeld der Seitenrisalite: ovaler Rautenkranzschild in Rollwerk mit Krone, gehalten von zwei Löwen"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    cy = .87
    d = np.full(len(p), 9.0)
    B = lambda f, lo, hi, k=.015: _teil(d, m, lo, hi, f, k)
    # Rollwerkrahmen
    rahmen = lambda q: np.maximum(np.abs(np.hypot(q[:, 0] / .70, (q[:, 1] - .90) / .86) - 1) * .72 - .105, np.abs(q[:, 2] + .20) - .16)
    d = B(rahmen, (0, 0, -.45), (.95, 1.95, .05))
    d = smin(d, np.maximum(np.hypot(x / .74, (y - .90) / .88) - 1, np.abs(z) - .20) * .6, .02)
    d = B(lambda q: rolle(q, [(.42, 1.62), (.62, 1.46), (.84, 1.36), (.96, 1.20)], .085, .080, -.30, 1.0, (.84, 1.14, .15, .6, 6.6), .5), (.2, .9, -.6), (1.2, 1.8, .05), .02)
    d = B(lambda q: rolle(q, [(.90, .96), (.84, .72), (.80, .48), (.62, .26), (.46, .14)], .080, .070, -.28, 1.0, (.55, .10, .12, 2.6, 6.4), .5), (.3, -.05, -.6), (1.1, 1.1, .05), .02)
    d = B(lambda q: rolle(q, [(.0, 1.76), (.16, 1.82), (.34, 1.76), (.44, 1.62)], .090, .080, -.34, 1.0, (.24, 1.60, .150, .4, -6.8), .5), (0, 1.35, -.65), (.7, 2.0, .05), .02)
    d = B(lambda q: linie(q, [(0, .10), (.16, .07), (.30, .13)], .075, .06, -.28), (0, -.05, -.5), (.45, .3, .05), .02)
    d = B(lambda q: ell(q, V3(0, .06, -.34), V3(.13, .09, .10)), (0, -.05, -.5), (.3, .25, .05), .02)
    # Schild: gewölbtes Oval mit Leiste, Balken und schrägem Rautenkranz
    a, b = .56, .64
    r = np.hypot(x / a, (y - cy) / b)
    flaeche = -.25 - .13 * (1 - np.clip(r, 0, 1) ** 2)
    d = smin(d, np.maximum((r - 1) * a * .9, flaeche - z), .01)
    d = smin(d, np.maximum(np.abs(r - 1.04) * a - .034, np.abs(z + .28) - .06), .010)
    vorn = z - flaeche
    innen = (r - .97) * a * .9
    w = y - cy + .10 * (x / a) ** 2                                                                        # die Balken laufen gewölbt um den Schild
    d = np.minimum(d, np.maximum(innen, np.maximum(np.abs(vorn) - .022, np.abs(np.arcsin(np.sin(w * PI / .13))) * .13 / PI - .033)))
    niet = np.hypot(np.arcsin(np.sin(x * PI / .075)) * .075 / PI, np.arcsin(np.sin((w + .065) * PI / .13)) * .13 / PI)
    d = np.minimum(d, np.maximum(innen, np.hypot(niet, vorn) - .017))
    t, l = (-x * .82 + (y - cy) * .57), (x * .57 + (y - cy) * .82)
    d = smin(d, np.maximum(innen, np.maximum(np.abs(vorn + .012) - .030, np.abs(t) - .062 - .026 * np.abs(np.sin(l * PI / .16)))), .006)
    # Krone: Reif mit Zacken, darüber ausladende, laubbesetzte Bügel, Reichsapfel und Kreuz
    kc = V3(0, 1.93, -.30)
    e = np.full(len(p), 9.0)
    nah = (np.abs(x) < .72) & (y > 1.85) & (y < 2.80)
    if nah.any():
        q = p[nah] - kc
        r = np.hypot(q[:, 0], q[:, 2])
        a = np.arctan2(q[:, 0], -q[:, 2])
        ring = np.maximum(np.abs(r - .335 - .10 * q[:, 1]) - .035, np.abs(q[:, 1] - .07) - .075)
        f = np.minimum(ring, np.hypot(r - .36, q[:, 1] - .015) - .030)
        f = np.minimum(f, np.hypot(np.hypot((np.mod(a + PI / 14, PI / 7) - PI / 14) * .36, q[:, 1] - .155), r - .37) - .030)
        for i in range(8):                                                                                 # Bügel, die hinteren verschwinden in der Wand
            w = i * PI / 4
            s = np.stack([np.sin(a - w) * r, q[:, 1], np.cos(a - w) * r], 1)
            B = [(0, .14, .36), (0, .30, .47), (0, .45, .50), (0, .56, .40), (0, .60, .22), (0, .60, .06)]
            g_ = _kette(s, B, [.050, .070, .085, .075, .055, .045], .03) + .016 * np.sin(s[:, 1] * 52) * np.cos(s[:, 0] * 40)
            f = smin(f, g_, .012)
            f = smin(f, _kette(s, [(.0, .16, .40), (.06, .27, .47), (.10, .34, .50)], [.04, .045, .02], .02), .012)
            f = smin(f, _kette(s, [(.0, .16, .40), (-.06, .27, .47), (-.10, .34, .50)], [.04, .045, .02], .02), .012)
        f = smin(f, ell(q, V3(0, .30, 0), V3(.30, .26, .30)), .02)                                         # Haube zwischen den Bügeln
        f = smin(f, ell(q, V3(0, .665, 0), V3(.075, .070, .075)), .01)
        f = np.minimum(f, kasten(q, V3(0, .77, 0), (.022, .070, .022), .004))
        f = np.minimum(f, kasten(q, V3(0, .785, 0), (.065, .020, .020), .004))
        e[nah] = f
    d = smin(d, e, .01)
    # Schriftband am Fuß, Inschrift nur als unlesbare Wellen
    bd = np.maximum(np.abs(y - .075 - .035 * np.sin(m[:, 0] * 5.5)) - .062, np.abs(z + .13 + .03 * np.sin(m[:, 0] * 7)) - .022)
    bd = np.maximum(bd, np.maximum(.62 - m[:, 0], m[:, 0] - 1.52)) - .004 * (np.sin(m[:, 0] * 95) > .2) * (np.abs(y - .075 - .035 * np.sin(m[:, 0] * 5.5)) < .036)
    d = np.minimum(d, bd)
    # Löwen
    nah = (m[:, 0] > .58) & (y < 2.25)
    e = np.full(len(p), 9.0)
    if nah.any():
        e[nah] = _loewe_steigend(m[nah])
    d = smin(d, e, .015)
    return np.maximum(np.maximum(d, z - .02), -y - .03)


# ---------------------------------------------------------------- Pfeilerkapitell
def _kapitell(p):
    """Kapitell der breiten Eckpfeiler: Blattkranz, darüber Ranken um ein mittleres Blattbüschel, Eckvoluten"""
    m = _m(p)
    h = .96
    d = np.maximum(np.maximum(np.abs(p[:, 2] + .02) - .05, np.abs(p[:, 0]) - .965), np.maximum(-p[:, 1], p[:, 1] - .74))
    for i in range(6):
        x = .16 + .32 * i if i < 3 else .32 * (i - 3)
        o = 0 if i < 3 else 1
        d = _teil(d, m, (x - .22, -.02, -.32), (x + .22, .60, .05), lambda q, x=x, o=o: blatt(q, (x, .0), (x, .33 + .12 * o), .125, -.055 - .035 * (1 - o), .034, 5), .012)
        if x < .9:
            d = _teil(d, m, (x - .1, .2, -.3), (x + .1, .55, .05), lambda q, x=x, o=o: ell(q, V3(x, .32 + .12 * o, -.135 - .02 * (1 - o)), V3(.075, .035, .055)), .015)
    d = _teil(d, m, (.0, .28, -.35), (.75, .80, .05), lambda q: linie(q, glatt([(.10, .30), (.20, .48), (.38, .58), (.50, .52)]), .032, .026, -.10), .012)
    d = _teil(d, m, (.10, .30, -.35), (.75, .80, .05), lambda q: linie(q, spirale(.40, .50, .135, 1.4, -7.0, 20), .034, .016, -.12), .010)
    d = _teil(d, m, (.55, .30, -.35), (1.20, .85, .05), lambda q: linie(q, glatt([(.55, .32), (.70, .46), (.82, .60), (.96, .68)]), .034, .032, -.11), .012)
    d = _teil(d, m, (.70, .35, -.40), (1.24, .85, .05), lambda q: linie(q, spirale(.965, .565, .150, 1.6, -7.2, 22), .040, .018, -.17), .010)
    d = _teil(d, m, (.80, .40, -.40), (1.15, .75, .05), lambda q: ell(q, V3(.965, .565, -.19), V3(.045, .045, .045)), .01)
    d = _teil(d, p, (-.35, .30, -.40), (.35, .92, .05), lambda q: _muschel(q, (0, .52), .26, -.13, 7, 1), .012)
    d = _teil(d, p, (-.2, .60, -.40), (.2, .95, .05), lambda q: ell(q, V3(0, .74, -.17), V3(.085, .10, .09)), .015)
    d = _teil(d, m, (.02, .30, -.35), (.80, .80, .05), lambda q: laub(q, glatt([(.12, .34), (.24, .56), (.44, .66), (.62, .58), (.74, .66)]), .17, .050, 4, -.10, 12), .010)
    pl = np.maximum(np.maximum(np.abs(p[:, 0]) - 1.02, np.abs(p[:, 1] - .735) - .025), np.abs(p[:, 2]) - .16)
    d = np.minimum(d, pl)
    return np.maximum(d, p[:, 2] - .02)


def _halsranke(p):
    """zwei gegenläufige Ranken im Halsfeld des Pfeilers"""
    m = _m(p)
    d = np.full(len(p), 9.0)
    d = _teil(d, m, (0, 0, -.12), (.95, .30, .03), lambda q: linie(q, spirale(.17, .145, .105, 3.0, -6.6, 18), .019, .009, -.022, .9), .005)
    d = _teil(d, m, (0, 0, -.12), (.95, .30, .03), lambda q: linie(q, glatt([(.24, .06), (.36, .09), (.47, .17), (.60, .15), (.72, .08)]), .017, .008, -.020, .9), .005)
    d = _teil(d, m, (0, 0, -.12), (.95, .32, .03), lambda q: laub(q, glatt([(.22, .07), (.36, .09), (.47, .17), (.60, .15), (.74, .08)]), .115, .030, 6, -.022, 9), .006)
    d = smin(d, np.maximum(np.abs(p[:, 0]) - .012, np.maximum(np.abs(p[:, 1] - .145) - .13, np.abs(p[:, 2]) - .03)), .004)
    return np.maximum(d, p[:, 2] - .012)


# ---------------------------------------------------------------- Schlusssteine
def _maske(p):
    """Blumenbekränzter Kopf über zwei nach unten gestreckten Voluten (Rustikaportal)"""
    m = _m(p)
    h = .46
    d = gesicht(p - V3(0, .60, -.09), h, True)
    rng = np.random.default_rng(5)
    for i in range(17):
        a = PI * (i + .5) / 17
        for r, k in ((.205, .058), (.145, .050)):
            c = V3(math.cos(a) * r * 1.05, .86 + math.sin(a) * r * .72, -.13 - .06 * (r < .18) + rng.uniform(-.015, .015))
            d = _teil(d, p, tuple(c - .1), tuple(c + .1), lambda q, c=c, k=k: ell(q, c, V3(k, k, k * .9)) + .010 * np.cos(np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0]) * 5), .010)
    d = _teil(d, m, (0, .0, -.35), (.45, .78, .05), lambda q: linie(q, glatt([(.24, .02), (.21, .30), (.15, .52), (.07, .57)]), .040, .036, -.12), .010)
    d = _teil(d, m, (0, .0, -.35), (.45, .78, .05), lambda q: linie(q, glatt([(.17, .03), (.145, .28), (.10, .46)]), .022, .020, -.10), .010)
    d = _teil(d, m, (0, .40, -.35), (.35, .75, .05), lambda q: linie(q, spirale(.095, .555, .085, 1.0, 6.6, 18), .032, .014, -.15), .008)
    d = smin(d, kasten(m, V3(.205, .02, -.10), (.075, .025, .06), .008), .008)
    for a, e, b in (((.17, .56), (.36, .74), .060), ((.18, .50), (.38, .54), .060), ((.18, .40), (.35, .36), .050), ((.06, .34), (.0, .22), .045), ((.05, .24), (.10, .14), .035)):
        d = _teil(d, m, (min(a[0], e[0]) - .08, min(a[1], e[1]) - .08, -.3), (max(a[0], e[0]) + .08, max(a[1], e[1]) + .08, .05), lambda q, a=a, e=e, b=b: blatt(q, a, e, b, -.07, .026, 4), .008)
    return np.maximum(d, p[:, 2] - .02)


def _loewenkopf(p):
    """Löwenkopf mit Zottenkragen auf einem Schlussstein"""
    q = p - V3(0, .10, 0)
    d = np.full(len(p), 9.0)
    nah = np.all((q > _LM.lo - .06) & (q < _LM.hi + .06), 1)
    d[nah] = _LM(q[nah])
    m = _m(q)
    d = smin(d, ell(m, V3(.106, .628, -.318), V3(.030, .021, .024)), .004)
    d = smax(d, -ell(q, V3(0, .335, -.44), V3(.060, .034, .06)), .012)
    L = [((.36 - .09 * i, .52 - .05 * i, -.13), (.30 - .09 * i, -.02 + .05 * (i % 2), -.10), .075, .034) for i in range(4)]
    d = smin(d, straehnen(m, L, 62, .016), .03)
    return np.maximum(d, p[:, 2] - .02)


# ---------------------------------------------------------------- Eckzier auf dem Hauptgesims
def _eckzier(p):
    """Aufsatz über den Hausecken: Sockel, Kartusche zwischen Voluten, darüber ein Helm mit Laubwerk; Blick aus der Ecke heraus"""
    m = _m(p)
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = np.maximum(np.maximum(np.abs(x) - .60 + .10 * np.clip(y, 0, 1), np.abs(z - .10) - .44), np.maximum(-y, y - .34)) * .9
    d = smin(d, ell(p, V3(0, .80, .06), V3(.46, .66, .34)), .06)
    d = _teil(d, m, (0, .1, -.8), (1.0, 1.6, .5), lambda q: linie(q, glatt([(.46, .20), (.62, .44), (.54, .74), (.36, 1.04), (.24, 1.34)]), .125, .090, -.10, 1.7), .03)
    d = _teil(d, m, (.2, .0, -.8), (1.1, .75, .5), lambda q: linie(q, spirale(.62, .30, .22, 2.2, 7.0, 20), .085, .036, -.16, 1.5), .015)
    d = _teil(d, m, (.0, 1.0, -.8), (.7, 1.7, .5), lambda q: linie(q, spirale(.33, 1.32, .17, .2, -6.8, 20), .070, .030, -.18, 1.5), .015)
    d = smin(d, oval(p, .76, .33, .42, -.36, .20), .02)
    d = smin(d, np.maximum(np.abs(np.hypot(x / .37, (y - .76) / .46) - 1) * .36 - .045, np.abs(z + .34) - .10), .012)
    for a, e, b in (((.06, .42), (.44, .12), .13), ((.10, 1.16), (.52, 1.10), .11), ((.02, .34), (.02, .06), .12), ((.42, .70), (.74, .88), .11)):
        d = _teil(d, m, (min(a[0], e[0]) - .15, min(a[1], e[1]) - .15, -.7), (max(a[0], e[0]) + .15, max(a[1], e[1]) + .15, .2), lambda q, a=a, e=e, b=b: blatt(q, a, e, b, -.40, .05, 4), .015)
    # Helm mit geöffnetem Visier und Halsberge
    d = smin(d, ell(p, V3(0, 1.72, -.02), V3(.25, .30, .30)), .03)
    d = smin(d, np.maximum(np.abs(x) - .028 + .02 * np.clip(z, 0, 1), np.abs(np.hypot((y - 1.70) / 1.05, (z + .02)) - .34) - .045), .02)
    d = smin(d, ell(p, V3(0, 1.46, -.08), V3(.27, .09, .29)), .02)
    d = smax(d, -kasten(p, V3(0, 1.66, -.33), (.17, .065, .10), .02), .015)
    d = smin(d, linie(m, [(0, 1.765), (.20, 1.74)], .026, .022, -.27), .01)
    for i in range(5):
        d = smin(d, kapsel(p, V3((i - 2) * .072, 1.58, -.285), V3((i - 2) * .072, 1.745, -.285), .012), .006)
    d = _teil(d, m, (0, 1.4, -.4), (.8, 2.3, .5), lambda q: laub(q, glatt([(.16, 1.62), (.34, 1.50), (.46, 1.22)]), .24, .075, 8, -.10, 8), .015)
    d = smin(d, _kette(p, [(0, 1.96, .02), (0, 2.12, .08), (0, 2.18, .22), (0, 2.02, .36)], [.09, .085, .075, .05], .03), .03)
    return np.maximum(d, -y)


# ---------------------------------------------------------------- Säulentrommel
def _trommel(p):
    """unteres Schaftstück der Giebelsäulen mit umlaufendem Laub- und Fruchtrelief zwischen zwei Wulsten"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    r = np.hypot(x, z)
    a = np.arctan2(x, -z)
    R = .475
    d = np.maximum(r - R, np.maximum(-y, y - 1.40))
    n = 5
    b = (np.mod(a + PI / n, 2 * PI / n) - PI / n) * R                                                      # abgewickelte Kachel, fünfmal rundum
    m = np.stack([np.abs(b), y, r * 0 - (r - R)], 1)
    d = smin(d, linie(m, spirale(.155, .46, .115, 2.8, -6.8, 16), .030, .014, -.022) * .9, .010)
    d = smin(d, linie(m, spirale(.150, .92, .105, -.4, 6.6, 16), .028, .014, -.022) * .9, .010)
    d = smin(d, linie(m, glatt([(.0, .16), (.05, .42), (.02, .70), (.06, .96), (.0, 1.24)]), .034, .026, -.02) * .9, .012)
    for u, e, w in (((.0, .14), (.17, .24), .055), ((.03, .66), (.22, .70), .055), ((.02, 1.10), (.20, 1.22), .060), ((.26, .20), (.27, .42), .05), ((.0, .30), (.0, .56), .05), ((.0, .84), (.0, 1.08), .055)):
        d = smin(d, blatt(m, u, e, w, -.024, .030, 3) * .9, .010)
    for u, e, w in (((.10, .60), (.26, .62), .05), ((.10, 1.02), (.27, 1.06), .05), ((.16, .30), (.05, .24), .04), ((.27, .46), (.27, .66), .045), ((.27, .88), (.27, 1.24), .05), ((.10, .78), (.24, .82), .045), ((.12, 1.26), (.26, 1.20), .045)):
        d = smin(d, blatt(m, u, e, w, -.030, .034, 4) * .9, .010)
    for u in ((.155, .46), (.150, .92), (.0, .70)):
        d = smin(d, ell(m, V3(*u, -.045), V3(.050, .050, .040)) * .9, .010)
    for yy in (.055, 1.345):
        d = smin(d, np.hypot(r - R, y - yy) - .050, .012)
    return np.maximum(d, np.maximum(-y, y - 1.40))


FIG = {}
for _n, (_f, _t, _z) in {
    'fm_wappen': (R_((-3.06, -.05, -.98), (3.06, 2.80, .03), _wappen), 38000, 330),
    'fm_kapitell': (R_((-1.22, -.03, -.46), (1.22, .90, .03), _kapitell), 14000, 170),
    'fm_halsranke': (R_((-.92, -.02, -.10), (.92, .33, .02), _halsranke), 4000, 170),
    'fm_maske': (R_((-.45, -.03, -.46), (.45, 1.12, .03), _maske), 9000, 150),
    'fm_loewenkopf': (R_((-.62, -.02, -.54), (.62, 1.18, .03), _loewenkopf), 9000, 130),
    'fm_eckzier': (R_((-1.02, -.03, -.80), (1.02, 2.32, .64), _eckzier), 9000, 150),
    'fm_trommel': (R_((-.62, -.02, -.62), (.62, 1.42, .62), _trommel), 5500, 150),
}.items():
    _f.tris, _f.nz = _t, _z
    FIG[_n] = _f
