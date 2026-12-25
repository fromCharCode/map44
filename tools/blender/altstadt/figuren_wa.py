"""Bauplastik der Altstädter Wache: Giebelgruppen Saxonia und Mars (Joseph Herrmann), Akroterien, Kränze.

Abstandsfunktionen wie in figuren.py: Blick nach -z, +x liegt vom Betrachter aus links, die Wand liegt bei z = 0. Alle Maße in Metern,
abgegriffen aus den beiden Giebelfotos über das Zahnschnittmaß von 21,5 cm.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, grat, kasten, rot_x, rot_y, rot_z
from figuren_alt import kopf_
from figuren_nm import linie, spirale, blattwerk, R_
from figuren_co import glatt, laub
from figuren_ku import _teil

PI = math.pi
_spieg = lambda p: np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)


def _kette(p, P, R, k=.02):
    d = np.full(len(p), 9.0)
    for a, b, r0, r1 in zip(P[:-1], P[1:], R[:-1], R[1:]):
        d = smin(d, kapsel(p, V3(*a), V3(*b), r0, r1), k)
    return d


def _hand(p, c, v, q, g=1.0, faust=True):
    """Hand am Punkt c: v Richtung des Handrückens, q Achse des gehaltenen Schaftes; vier gekrümmte Finger und Daumen"""
    c, v, q = V3(*c), V3(*v) / np.linalg.norm(v), V3(*q) / np.linalg.norm(q)
    n = np.cross(v, q)
    n = n / np.linalg.norm(n) * (1 if n[2] < 0 else -1)
    d = kapsel(p, c - q * .016 * g, c + q * .016 * g, .027 * g, .027 * g)
    for i in range(4):
        o = c + q * (i - 1.5) * .019 * g
        a, b = o + v * .030 * g + n * .014 * g, o + v * (.040 if faust else .072) * g + n * (-.022 if faust else .004) * g
        d = smin(d, np.minimum(kapsel(p, o + n * .012 * g, a, .0125 * g, .0115 * g), kapsel(p, a, b, .0115 * g, .009 * g)), .004)
    return smin(d, kapsel(p, c - q * .030 * g + n * .010 * g, c - q * .024 * g + v * .038 * g + n * .020 * g, .012 * g, .010 * g), .006)


def _falten(s, r, stark=1.0):
    """Stoff mit einer Hauptrichtung: s läuft quer zu den Falten, r längs; ungleiche Abstände statt gekreuzter Wellen"""
    u = s + .035 * np.sin(r * 7 + s * 3) + .012 * np.sin(r * 17 + 1.3)
    return (.60 * grat(u * 46) + .28 * grat(u * 91 + 1.9 + 1.2 * np.sin(r * 5)) + .12 * np.sin(u * 19)) * stark


def _loewenhaupt(p):
    """Löwenkopf von vorn, 0,58 breit, Mitte im Nullpunkt, Gesicht nach -z"""
    x, y = p[:, 0], p[:, 1]
    m = _spieg(p)
    d = ell(p, V3(0, .04, -.05), V3(.135, .155, .150))
    d = smin(d, ell(p, V3(0, -.055, -.185), V3(.078, .062, .085)), .03)                       # Schnauze
    d = smin(d, kapsel(p, V3(0, .10, -.165), V3(0, -.012, -.255), .030, .036), .02)            # Nasenrücken
    d = smin(d, ell(p, V3(0, -.022, -.272), V3(.036, .020, .018)), .008)
    d = smin(d, ell(m, V3(.036, -.070, -.245), V3(.042, .032, .032)), .010)
    d = smin(d, ell(p, V3(0, -.135, -.195), V3(.045, .028, .045)), .015)
    d = smax(d, -kapsel(m, V3(0, -.103, -.285), V3(.070, -.112, -.210), .013), .008)            # Maul
    d = smin(d, kapsel(m, V3(.030, .098, -.188), V3(.100, .122, -.140), .018, .015), .018)     # Brauen
    d = smax(d, -ell(m, V3(.062, .062, -.200), V3(.028, .017, .024)), .008)
    d = smin(d, ell(m, V3(.062, .062, -.176), V3(.017, .012, .014)), .004)
    d = smin(d, ell(m, V3(.120, .170, -.050), V3(.036, .042, .026)), .012)
    a, r = np.arctan2(x, y - .02), np.hypot(x, (y - .02) * .95)
    rl = .275 + .030 * np.sin(a * 5 + 1.0) + .012 * np.sin(a * 13) + .04 * np.clip(-y, 0, .3)
    st = .55 * grat(a * 13 + 16 * r) + .45 * grat(a * 23 - 22 * r + 1)
    ma = np.maximum(r - rl, np.abs(p[:, 2] + .005 + .40 * np.clip(.26 - r, -.05, .16)) - .062 - .022 * st)
    return smin(d, np.maximum(ma, .105 - r) * .75, .03)


def _saxonia(p):
    """Saxonia mit Zackenkrone und Lanze, links der Löwe, rechts der Rautenschild; Platte 2,65 breit, Lanze bis 1,65 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = kasten(p, V3(0, .045, -.20), (1.32, .050, .235), .008)
    # Körper: aufrechter Oberkörper leicht nach links, Beine nach rechts ausgestreckt
    br, be = V3(.115, .895, -.150), V3(.050, .500, -.150)
    k = ell(p, be, V3(.215, .165, .170))
    k = smin(k, _kette(p, [(.065, .56, -.15), (.115, .73, -.15), (.115, .88, -.15)], [.155, .128, .145]), .06)
    k = smin(k, ell(p, br, V3(.175, .150, .118)), .05)
    k = smin(k, kapsel(p, V3(.285, 1.005, -.145), V3(-.065, .990, -.145), .062, .062), .05)
    for sx in (-1, 1):
        k = smin(k, ell(p, V3(.112 + sx * .074, .890, -.248), V3(.064, .064, .056)), .030)
    f = (grat(x * 44 + 10 * np.abs(x - .11) * (y - .6) * 8 + .4) * .5 + grat(x * 27 - 12 * y + 1.7) * .5)
    k = k - .007 * f * np.clip((1.00 - y) * 5, 0, 1)
    gu = np.maximum(np.abs(np.hypot((x - .10) / 1.10, z + .15) - .137) - .014, np.abs(y - .735) - .016)      # Gürtel unter der Brust
    k = smin(k, gu, .012)
    # Beine unter dem Gewand
    kn1, fu1 = V3(-.015, .640, -.370), V3(-.030, .150, -.370)
    kn2, fu2 = V3(-.470, .555, -.300), V3(-.860, .170, -.310)
    b1 = smin(kapsel(p, V3(.08, .50, -.16), kn1, .140, .105), kapsel(p, kn1, fu1, .078, .048), .04)
    b2 = smin(kapsel(p, V3(-.02, .50, -.16), kn2, .130, .088), kapsel(p, kn2, fu2, .078, .042), .04)
    fa = _falten(y - .85 * x, x + y)
    k = smin(k, b1 - .009 * fa, .06)
    k = smin(k, b2 - .010 * fa, .05)
    # Rock: Röhrenfalten vom vorderen Knie zum Boden, nach rechts schräg zum zweiten Fuß gespannt
    rf = _falten(x * .75 + .10 * (y - .6) * (x + .02) * 6, y, .020)
    vz = -.455 - .030 * np.clip(.62 - y, 0, .6) + .10 * np.clip(np.abs(x + .015) / .20, 0, 1.6) ** 2
    r1 = np.maximum(np.maximum(np.abs(x - .02 - .03 * (y - .4)) - .165 - .16 * np.clip(.62 - y, 0, .6), np.maximum(y - .640 + .5 * (x + .015) ** 2 * 9, .085 - y)), np.maximum(vz - z, z + .06)) - rf
    k = smin(k, r1 * .8, .06)
    oben = .60 + (x + .10) * 1.02                                             # Oberkante läuft vom Knie zum Knöchel ab
    sf = _falten((y - 1.0 * x) * .62, x, .017)
    r2 = np.maximum(np.maximum(np.maximum(x - .02, -.80 - x), np.maximum((y - oben) * .70, .085 - y)), np.maximum(-.345 - z + .06 * np.clip(-x - .3, 0, .5), z + .05)) - sf
    k = smin(k, r2 * .8, .05)
    for fu in (fu1 + V3(.0, -.045, -.055), fu2 + V3(-.075, -.040, -.02)):
        k = smin(k, ell(p, fu, V3(.045, .038, .095) if fu[0] > -.5 else V3(.110, .036, .045)), .02)
    # Mantel über dem Rücken und dem linken Arm
    mf = _falten(x + .30 * y, y, .011)
    k = smin(k, _kette(p, [(-.085, 1.00, -.12), (-.165, .84, -.13), (-.215, .68, -.16), (-.20, .52, -.16)], [.068, .080, .085, .100]) - mf, .04)
    k = smin(k, _kette(p, [(.22, .98, -.23), (.12, .93, -.285), (.0, .83, -.27)], [.030, .028, .030]) - .005 * grat(y * 90 + 40 * x), .02)
    # rechter Arm mit Lanze
    k = smin(k, _kette(p, [(.300, 1.000, -.150), (.530, .865, -.215), (.440, 1.170, -.265)], [.066, .052, .034], .022), .02)
    k = smin(k, _hand(p, (.436, 1.205, -.276), (-.25, .35, -1), (.14, -1, .0), 1.25), .008)
    k = smin(k, _kette(p, [(.30, 1.00, -.15), (.40, .93, -.18)], [.080, .070]) - .008 * _falten(y - .7 * x, x), .02)
    d = smin(d, k, .015)
    d = np.minimum(d, kapsel(p, V3(.360, 1.56, -.275), V3(.500, .55, -.265), .017, .019))
    s = rot_z(p - V3(.352, 1.60, -.275), .138)
    d = np.minimum(d, np.maximum(np.maximum(np.abs(s[:, 0]) - .036 * np.clip((.10 - s[:, 1]) / .14, 0, 1), np.abs(s[:, 1] - .02) - .085), np.abs(s[:, 2]) - .012) * .7)
    # Hals, Haupt, Zackenkrone
    d = smin(d, kapsel(p, V3(.080, 1.02, -.150), V3(.045, 1.16, -.165), .062, .056), .03)
    hk = V3(.036, 1.270, -.175)
    d = smin(d, kopf_(p, hk, -.02, .15, .06, 'lang', 1.3, 2.05), .015)
    h = p - hk
    th = np.arctan2(h[:, 0], -h[:, 2])
    zk = np.maximum(np.abs(np.hypot(h[:, 0] / 1.02, h[:, 2]) - .116 - .10 * (h[:, 1] - .07)) - .012, np.maximum(.070 - h[:, 1], h[:, 1] - .128 - .020 * np.cos(th * 11) - .022 * np.clip(-h[:, 2] / .1, -.3, 1))) * .8
    d = np.minimum(d, zk)
    # Schild mit Rauten und Kranz, die Hand liegt obenauf
    q = rot_y(rot_z(p - V3(-.545, .690, -.200), .12), -.12)
    r = np.hypot(q[:, 0], q[:, 1])
    s = np.maximum(r - .292, np.abs(q[:, 2] + .030 * np.cos(np.clip(r / .30, 0, 1) * 1.5)) - .040)
    s = np.minimum(s, np.maximum(np.abs(r - .272) - .018, np.abs(q[:, 2] + .035) - .030))
    ov = np.hypot(q[:, 0] / .85, q[:, 1]) - .130
    s = np.minimum(s, np.maximum(np.abs(ov) - .010, np.abs(q[:, 2] + .062) - .026))
    s = np.minimum(s, np.maximum(np.maximum(ov, np.abs(np.sin(q[:, 1] * 52)) * -.012 + .004), np.abs(q[:, 2] + .055) - .026))
    for i in range(10):
        a = i * .6283
        s = smin(s, ell(q, V3(.205 * math.sin(a), .205 * math.cos(a), -.066), V3(.026, .026, .016)), .006)
    d = np.minimum(d, s)
    d = smin(d, _kette(p, [(-.30, .93, -.19), (-.44, 1.005, -.215)], [.050, .034]), .02)
    d = smin(d, _hand(p, (-.500, 1.005, -.225), (-1, -.25, -.1), (0, .15, 1), 1.25, False), .010)
    # Löwe: Haupt, Pranken, Leib hinter der Figur, Schweif rechts
    lo = V3(.655, .385, -.215)
    d = np.minimum(d, _teil(np.full(len(p), 9.0), p, lo - .40, lo + .40, lambda s: _loewenhaupt(rot_y(s - lo, .10)), .01))
    d = smin(d, _kette(p, [(.56, .30, -.12), (.20, .33, -.10), (-.60, .27, -.10), (-1.10, .20, -.12)], [.20, .20, .17, .10]) - .004 * grat(x * 40 + y * 20), .02)
    for a, e, zz in (((.74, .22), (1.10, .150), -.30), ((.60, .16), (.93, .135), -.38)):
        d = smin(d, kapsel(p, V3(a[0], a[1], zz + .06), V3(e[0], e[1], zz), .072, .058), .02)
        for j in (-1, 0, 1):
            d = smin(d, ell(p, V3(e[0] + .050, e[1] - .012, zz + j * .036), V3(.052, .038, .021)), .006)
    d = smin(d, _kette(p, [(-1.12, .18, -.14), (-1.25, .17, -.16), (-1.23, .27, -.17), (-1.02, .36, -.18), (-.84, .43, -.18), (-.82, .53, -.18), (-.92, .575, -.19)], [.10, .056, .046, .044, .042, .040, .050], .02), .02)
    d = smin(d, ell(rot_z(p - V3(-1.000, .560, -.19), .25), V3(0, 0, 0), V3(.105, .058, .055)) - .008 * grat(x * 80 + 60 * y), .02)
    return np.maximum(d, z - .02)


def _mars(p):
    """ruhender Mars mit korinthischem Helm, Schwert und Lanze, an seinen Schild gelehnt; 2,2 breit, Helmbusch bis 1,28"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    # Rumpf nach links zurückgelehnt
    k = _kette(p, [(.115, .235, -.17), (.050, .390, -.175), (-.010, .560, -.180)], [.165, .130, .150], .05)
    k = smin(k, ell(rot_z(p - V3(-.015, .580, -.180), .10), V3(0, 0, 0), V3(.205, .150, .125)), .04)
    k = smin(k, kapsel(p, V3(.205, .655, -.170), V3(-.225, .695, -.175), .066, .066), .05)
    for u, v in ((.075, .590), (-.095, .610)):
        k = smin(k, ell(p, V3(u, v, -.288), V3(.088, .060, .034)), .020)
    for u, v in ((.075, .470), (.020, .455), (.095, .395), (.040, .380)):
        k = smin(k, ell(p, V3(u, v, -.285), V3(.036, .040, .020)), .012)
    # rechtes Bein: Knie hoch, Fuß weit nach links; linkes Bein untergeschlagen
    kn, fu = V3(.700, .430, -.330), V3(.880, .075, -.270)
    k = smin(k, kapsel(p, V3(.170, .235, -.20), kn, .135, .086), .05)
    k = smin(k, kapsel(p, kn, fu, .078, .046), .03)
    k = smin(k, ell(p, kn * .65 + fu * .35 + V3(-.02, 0, .03), V3(.070, .125, .070)), .03)
    k = smin(k, ell(p, V3(.985, .040, -.270), V3(.125, .038, .048)), .02)
    k = smin(k, _kette(p, [(.10, .22, -.26), (.36, .235, -.40), (.44, .085, -.30)], [.125, .085, .055]), .04)
    k = smin(k, ell(p, V3(.52, .045, -.28), V3(.090, .036, .045)), .02)
    # Arme: rechte Hand am Schwertgriff, linker Arm quer vor der Brust an der Lanze
    k = smin(k, _kette(p, [(.225, .640, -.165), (.335, .470, -.215), (.475, .605, -.275)], [.068, .052, .034]), .02)
    k = smin(k, _kette(p, [(-.250, .690, -.180), (-.430, .565, -.265), (-.060, .575, -.375)], [.070, .055, .036]), .02)
    k = smin(k, _hand(p, (.482, .632, -.285), (.25, .5, -1), (.32, 1, .0), 1.2), .008)
    k = smin(k, _hand(p, (-.035, .578, -.392), (1, .15, -.55), (-.87, .49, -.10), 1.2), .008)
    d = k
    # Lendentuch und Fell, das unter dem Schild nach rechts ausläuft
    t = _kette(p, [(.300, .270, -.300), (.150, .270, -.335), (.030, .235, -.330), (-.120, .150, -.290)], [.075, .098, .105, .120], .04) - _falten(y * .9 + .55 * x, x, .013)
    d = smin(d, t, .02)
    d = smin(d, _kette(p, [(.22, .10, -.30), (-.02, .08, -.32), (-.40, .09, -.25), (-.80, .09, -.20), (-.99, .05, -.20)], [.09, .12, .12, .11, .05], .05) - _falten(x * .55 + y * .75, y, .016), .03)
    q = p - V3(-.780, .185, -.170)
    d = smin(d, ell(q, V3(0, 0, 0), V3(.235, .140, .150)) - _falten(q[:, 1] * .8 - q[:, 0] * .5 - .8 * q[:, 0] ** 2, q[:, 0], .014), .04)
    d = smin(d, _kette(p, [(-.70, .27, -.20), (-.88, .30, -.20), (-.985, .24, -.21)], [.050, .046, .030]) - _falten(y, x, .008), .02)
    # Rundschild, schräg angelehnt
    q = rot_y(rot_z(p - V3(-.300, .300, -.330), -.42), .55)
    r = np.hypot(q[:, 0], q[:, 1])
    s = np.maximum(r - .285, np.abs(q[:, 2] + .055 * np.cos(np.clip(r / .285, 0, 1) * 1.5)) - .022)
    s = np.minimum(s, np.maximum(np.abs(r - .268) - .017, np.abs(q[:, 2] + .010) - .026))
    s = np.minimum(s, np.maximum(np.abs(r - .165) - .007, np.abs(q[:, 2] + .040) - .026))
    s = smin(s, np.maximum(r - .135 * (.72 + .28 * np.cos(np.arctan2(q[:, 1], q[:, 0]) * 8)), np.abs(q[:, 2] + .062) - .020) * .7, .006)
    d = np.minimum(d, s)
    # Lanze und Schwert
    d = np.minimum(d, kapsel(p, V3(.300, .385, -.300), V3(-.880, 1.045, -.440), .016, .016))
    s = rot_z(p - V3(-.955, 1.088, -.449), -1.060)
    d = np.minimum(d, np.maximum(np.maximum(np.abs(s[:, 0]) - .040 * np.clip((.115 - s[:, 1]) / .16, 0, 1), np.abs(s[:, 1]) - .115), np.abs(s[:, 2]) - .013) * .7)
    d = np.minimum(d, kapsel(p, V3(.520, .765, -.285), V3(.455, .560, -.280), .019, .022))
    d = np.minimum(d, ell(p, V3(.524, .785, -.285), V3(.030, .030, .030)))
    s = rot_z(p - V3(.400, .455, -.265), -.42)
    d = np.minimum(d, kasten(s, V3(0, 0, 0), (.042, .135, .020), .008))
    # Hals und Haupt mit Helm
    d = smin(d, kapsel(p, V3(-.010, .705, -.175), V3(-.012, .820, -.185), .064, .058), .025)
    hk = V3(-.018, .930, -.200)
    d = smin(d, kopf_(p, hk, .0, .72, -.03, 'locken', 2.1, 2.0), .012)
    h = rot_y(p - hk, .72)
    he = np.maximum(ell(h, V3(0, .055, .012), V3(.126, .128, .150)), .050 - h[:, 1] - .30 * h[:, 2] - .10 * np.abs(h[:, 0]))
    he = smin(he, np.maximum(ell(h, V3(0, .062, -.070), V3(.112, .036, .120)), np.abs(h[:, 1] - .070 - .35 * (h[:, 2] + .10)) - .012), .010)
    d = np.minimum(d, he)
    r, a = np.hypot(h[:, 1] - .080, h[:, 2] - .030), np.arctan2(h[:, 1] - .080, -(h[:, 2] - .030))
    bu = np.maximum(np.maximum(np.abs(r - .183 - .02 * np.sin(a)) - .066, np.abs(h[:, 0]) - .022 - .007 * np.cos(a * 30)), np.maximum(.55 - a, a - 3.6) * np.where(a < -1.2, 0, 1) * .15 + np.where((a > -1.2) & (a < .55), .05, 0) - .01 * 0) * .8
    d = smin(d, bu, .006)
    d = smin(d, _kette(p, [(.140, .945, -.055), (.200, .860, -.080), (.205, .760, -.120), (.165, .690, -.175)], [.034, .044, .036, .016]) - _falten(x + .25 * y, y * .5, .005), .015)
    return np.maximum(np.maximum(d, z - .02), -y)


def _faecher(p, c, r0, r1, n, w0, w1, dick, breit=.92):
    """Palmettenblätter von c aus zwischen den Winkeln w0..w1 (von der Senkrechten), Länge r0 innen am Rand, r1 in der Mitte; Rand gelappt"""
    x, y = p[:, 0] - c[0], p[:, 1] - c[1]
    R, a = np.hypot(x, y), np.arctan2(x, y)
    st = (w1 - w0) / (n - 1)
    i = np.clip(np.round((a - w0) / st), 0, n - 1)
    da = a - w0 - i * st
    L = r1 + (r0 - r1) * np.abs((w0 + i * st) / max(abs(w0), abs(w1))) ** 1.6
    q = np.abs(da) * R
    b = np.minimum(R * abs(st) * .5, L * .5) * breit
    ende = L * .105
    kopf = np.hypot(np.maximum(R - (L - ende), 0), q * 1.0) - np.minimum(b, ende * 1.25)
    kehle = .55 + .45 * np.clip(q / np.maximum(b, 1e-3), 0, 1) ** 2                     # Blatt ist gehöhlt, der Rand steht hoch
    return np.maximum(np.maximum(kopf, R - L), np.abs(p[:, 2]) - dick * kehle * np.clip(1.25 - .45 * R / L, .5, 1.2)) * .8


def _akroter(p):
    """Firstakroterion: Frauenkopf mit Diadem vor dem Palmettenfächer, Voluten zu beiden Seiten; 1,28 breit, 0,80 hoch, frei stehend"""
    m = _spieg(p)
    d = kasten(p, V3(0, .025, 0), (.63, .028, .115), .008)
    d = np.minimum(d, _faecher(p, (0, .235), .285, .560, 17, -1.85, 1.85, .080))
    d = smin(d, _faecher(m, (.475, .150), .150, .200, 6, -1.05, .45, .060), .010)
    q = m - V3(.540, .115, 0)
    r, th = np.hypot(q[:, 0], q[:, 1]), np.arctan2(q[:, 1], q[:, 0])
    d = smin(d, np.maximum(r - .100, np.abs(q[:, 2]) - .105 - .016 * np.cos((r / .022 - th / (2 * PI)) * 2 * PI) * np.clip(r / .03, 0, 1)), .008)
    P = glatt([(.500, .030), (.390, .070), (.300, .170), (.215, .250), (.150, .235), (.155, .175), (.200, .180)])
    d = smin(d, linie(m, P, .044, .026, 0, .42), .010)
    v = _spieg(p)
    f = np.abs(p[:, 2])
    b = np.stack([p[:, 0], p[:, 1], -f], 1)                                     # beidseitig gleich
    d = smin(d, blattwerk(b, (0, .070), .165, PI / 2, 7, -.115), .010)
    d = smin(d, blattwerk(np.stack([v[:, 0], p[:, 1], -f], 1), (.200, .060), .105, PI / 2 + .3, 5, -.085), .010)
    k = kopf_(b, V3(0, .400, -.085), .03, 0, 0, 'lang', 1.3, 2.25)
    k = smin(k, kapsel(b, V3(0, .200, -.065), V3(0, .310, -.080), .062, .055), .02)
    h = b - V3(0, .400, -.085)
    dia = np.maximum(np.abs(np.hypot(h[:, 0], h[:, 2] * 1.0) - .128) - .013, np.abs(h[:, 1] - .092 - .10 * np.clip(-h[:, 2], 0, 1)) - .026 - .022 * np.clip(1 - np.abs(h[:, 0]) / .07, 0, 1))
    k = np.minimum(k, dia)
    return smin(d, np.maximum(k, -b[:, 2] * -1), .012)


def _palmette(p):
    """Firstpalmette der Flügel mit Volutenfuß; 1,0 breit, 0,82 hoch"""
    m = _spieg(p)
    d = kasten(p, V3(0, .045, 0), (.50, .048, .165), .010)
    d = np.minimum(d, _faecher(p, (0, .205), .330, .615, 13, -1.65, 1.65, .115))
    q = m - V3(.395, .170, 0)
    r, th = np.hypot(q[:, 0], q[:, 1]), np.arctan2(q[:, 1], q[:, 0])
    d = smin(d, np.maximum(r - .098, np.abs(q[:, 2]) - .125 - .016 * np.cos((r / .024 - th / (2 * PI)) * 2 * PI) * np.clip(r / .03, 0, 1)), .010)
    d = smin(d, linie(m, glatt([(.350, .090), (.230, .110), (.120, .190), (.060, .250), (.0, .235)]), .046, .034, 0, .38), .012)
    b = np.stack([p[:, 0], p[:, 1], -np.abs(p[:, 2])], 1)
    return smin(d, blattwerk(b, (0, .090), .170, PI / 2, 7, -.120), .012)


def _eck(p):
    """Eckakroterion: Palmette, um die Gebäudeecke gefaltet. Kante im Nullpunkt, Hälften laufen nach +x und +z; 0,42 breit, 0,68 hoch"""
    d = np.maximum(np.maximum(kasten(p, V3(.20, .035, .20), (.265, .036, .265), .006), np.minimum(p[:, 0], p[:, 2]) - .10), .0 - 9)
    for q in (p, p[:, [2, 1, 0]]):
        s = np.stack([q[:, 0], q[:, 1], q[:, 2] - .045], 1)
        e = _faecher(s, (.0, .150), .240, .530, 9, .0, 1.75, .062)
        v = s - V3(.335, .125, 0)
        r, th = np.hypot(v[:, 0], v[:, 1]), np.arctan2(v[:, 1], v[:, 0])
        e = smin(e, np.maximum(r - .075, np.abs(v[:, 2]) - .070 - .012 * np.cos((r / .020 - th / (2 * PI)) * 2 * PI) * np.clip(r / .03, 0, 1)), .008)
        e = smin(e, linie(s, glatt([(.300, .060), (.190, .080), (.100, .150), (.03, .175)]), .034, .026, 0, .45), .008)
        d = np.minimum(d, np.maximum(e, -.045 - q[:, 0]))
    return d


def _kranz(p):
    """Lorbeerkranz im Giebelfeld der Flügel; Außendurchmesser 0,86, Nullpunkt in der Mitte"""
    x, y = p[:, 0], p[:, 1]
    d = np.full(len(p), 9.0)
    for q in (1, -1):
        P = [(q * .335 * math.sin(a), -.335 * math.cos(a)) for a in np.linspace(.02, PI - .05, 13)]
        d = np.minimum(d, np.minimum(linie(p, P, .036, .030, -.045), laub(p, P, .125, .034, 301 + q, -.050, n=17)))
        d = np.minimum(d, laub(p, P, .100, .030, 305 + q, -.085, n=15))
    d = smin(d, ell(p, V3(0, -.335, -.075), V3(.050, .062, .040)), .008)
    for q in (1, -1):
        d = smin(d, _kette(p, [(q * .03, -.35, -.06), (q * .13, -.42, -.05), (q * .20, -.40, -.04)], [.020, .024, .010]), .008)
    return np.maximum(d, p[:, 2] - .015)


FIG = {
    'wa_saxonia': R_((-1.36, -.02, -.58), (1.36, 1.72, .04), _saxonia),
    'wa_mars': R_((-1.10, -.02, -.56), (1.14, 1.30, .04), _mars),
    'wa_akroter': R_((-.68, -.02, -.28), (.68, .84, .28), _akroter),
    'wa_palmette': R_((-.54, -.02, -.22), (.54, .86, .22), _palmette),
    'wa_eck': R_((-.10, -.02, -.10), (.50, .74, .50), _eck),
    'wa_kranz': R_((-.48, -.50, -.16), (.48, .48, .04), _kranz),
}
