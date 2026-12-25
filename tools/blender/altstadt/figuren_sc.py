"""Bauplastik des Schauspielhauses: Giebelgruppe mit Rautenwappen und Krone, vier Knaben auf dem Balkon, Muscheln, Tuchgehänge,
Bildnismedaillons, Rundreliefs und Deckelvasen.

Abstandsfunktionen wie in figuren.py: Blick nach -z, +x liegt vom Betrachter aus links, die Wand liegt bei z = 0. Maße in Metern,
abgegriffen aus den Fotos. Die Aktfiguren tragen hier Lendentücher.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, grat, kasten, rot_x, rot_y, rot_z
from figuren_alt import kopf_, Akt
from figuren_nm import R_, linie, blattwerk, Profil
from figuren_co import blatt, glatt, traube
from figuren_ku import _teil

PI = math.pi


def _maske(p, c, r, ph=0.0):
    """Theatermaske: bärtiges Gesicht mit offenem Mund, Blick nach vorn"""
    h = (p - V3(*c)) / r
    m = np.stack([np.abs(h[:, 0]), h[:, 1], h[:, 2]], 1)
    d = ell(h, V3(0, .02, 0), V3(.74, .98, .62))
    d = smin(d, kapsel(m, V3(.08, .30, -.60), V3(.50, .34, -.40), .09, .07), .06)
    d = smin(d, kapsel(h, V3(0, .24, -.62), V3(0, -.10, -.78), .08, .13), .05)
    d = smin(d, ell(m, V3(.36, -.10, -.46), V3(.20, .17, .16)), .08)
    d = smax(d, -ell(m, V3(.28, .15, -.62), V3(.17, .10, .20)), .03)
    d = smax(d, -ell(h, V3(0, -.42, -.60), V3(.26, .15, .30)), .03)
    a = np.arctan2(h[:, 0], h[:, 1])
    R = np.hypot(h[:, 0], h[:, 1])
    lock = np.maximum(np.abs(R - 1.0 - .09 * np.sin(a * 13 + ph)) - .17 - .05 * np.sin(a * 21), np.abs(h[:, 2] + .12) - .34)
    d = smin(d, lock * .75, .05)
    bart = np.maximum(ell(h, V3(0, -.84, -.34), V3(.52, .46, .34)) - .06 * grat(m[:, 0] * 16 + 5 * h[:, 1]), h[:, 1] + .50)
    return smin(d, bart * .8, .05) * r


# ---------------------------------------------------------------- Giebelgruppe
def _lagernd(p, frau):
    """Gestalt neben dem Wappen: Oberkörper aufrecht, ein Arm gestützt, der andere hält die Maske; x zählt vom Wappen nach außen"""
    g = 3.0
    s = np.stack([p[:, 0], p[:, 1], p[:, 2]], 1)
    be, br = V3(1.36, .66, -.06), V3(1.13, 1.27, .0)
    d = ell(rot_z(s - be, .20), V3(0, 0, 0), V3(.33, .26, .28))
    d = smin(d, kapsel(s, be + V3(-.03, .12, 0), br - V3(.0, .12, 0), .245 if frau else .285, .265 if frau else .300), .14)
    q = rot_y(rot_z(s - br, .10), .25)
    d = smin(d, ell(q, V3(0, .02, 0), V3(.295 if frau else .365, .32, .235 if frau else .260)), .12)
    d = smin(d, kapsel(q, V3(-.30, .22, .03), V3(.30, .22, .03), .125 if not frau else .105), .10)
    for e in (-1, 1):
        if frau:
            d = smin(d, ell(q, V3(e * .135, .03, -.20), V3(.115, .115, .105)), .05)
        else:
            d = smin(d, ell(q, V3(e * .160, .11, -.205), V3(.170, .115, .060)), .05)
            d = smin(d, ell(q, V3(e * .080, -.23, -.225), V3(.070, .20, .050)), .04)
    # Beine: eines aufgestellt, eines unter dem Tuch ausgestreckt
    kn, fu = V3(2.17, 1.02, -.22), V3(2.58, .14, -.24)
    d = smin(d, kapsel(s, be + V3(.10, .02, -.10), kn, .215, .140), .09)
    d = smin(d, kapsel(s, kn, fu, .130, .075), .05)
    d = smin(d, ell(s, kn * .62 + fu * .38 + V3(.05, 0, .03), V3(.115, .23, .125)), .06)
    d = smin(d, ell(s, fu + V3(.13, -.07, -.03), V3(.23, .070, .090)), .04)
    d = smin(d, kapsel(s, V3(1.55, .50, .10), V3(2.55, .52, .06), .20, .15), .08)
    d = smin(d, kapsel(s, V3(2.55, .52, .06), V3(3.30, .14, .0), .14, .075), .05)
    d = smin(d, ell(s, V3(3.45, .09, -.03), V3(.22, .070, .085)), .04)
    # Arme: Stützarm am Wappen, der andere über der Maske
    sh, so = br + V3(-.36, .20, .02), br + V3(.36, .16, -.02)
    w = 1.0 if not frau else .84
    d = smin(d, ell(s, sh, V3(.150, .155, .150) * w), .06)
    d = smin(d, kapsel(s, sh, V3(.755, .93, .0), .130 * w, .098 * w), .05)
    d = smin(d, kapsel(s, V3(.755, .93, .0), V3(.80, .50, -.10), .100 * w, .062), .04)
    d = smin(d, ell(s, V3(.80, .44, -.16), V3(.085, .060, .110)), .03)
    ha = V3(2.30, 1.36, -.10)
    d = smin(d, ell(s, so, V3(.150, .150, .150) * w), .06)
    d = smin(d, kapsel(s, so, V3(1.93, 1.26, .04), .128 * w, .095 * w), .05)
    d = smin(d, kapsel(s, V3(1.93, 1.26, .04), ha, .096 * w, .060), .04)
    d = smin(d, ell(s, ha + V3(.06, .0, -.02), V3(.105, .055, .075)), .03)
    # Kopf im Dreiviertelprofil nach außen
    ko = V3(1.22, 1.93, -.04)
    d = smin(d, kapsel(s, br + V3(.02, .30, .02), ko - V3(.0, .10, 0), .125, .110), .07)
    d = smin(d, kopf_(s / g, ko / g, .02, -1.05, .0, 'lang' if frau else 'locken', 1.7 if frau else .4, 1.10) * g, .03)
    if frau:
        d = smin(d, ell(s, ko + V3(-.17, -.02, .04), V3(.12, .13, .12)) - .012 * np.sin(s[:, 1] * 60), .04)
    # Tuch: über den Schoß, unter der Maske hinab zum Fuß
    f = grat(s[:, 1] * 30 - 9 * s[:, 0] + 8 * s[:, 2]) * .5 + grat(s[:, 1] * 47 + 7 * s[:, 0] + 1.3) * .3 + grat(s[:, 0] * 23 + 6 * s[:, 1]) * .2
    t = kapsel(s, V3(1.18, .56, -.16), V3(1.80, .74, -.20), .27, .25) - .026 * f
    t = smin(t, kapsel(s, V3(1.70, .44, .0), V3(2.62, .46, .0), .32, .24) - .032 * f, .10)
    t = smin(t, kapsel(s, V3(2.55, .60, -.02), V3(3.22, .10, .0), .20, .13) - .028 * f, .08)
    if frau:
        t = smin(t, kapsel(s, V3(1.75, .74, -.20), V3(2.10, .92, -.22), .235, .195) - .025 * f, .08)
    d = smin(d, np.maximum(t, -s[:, 1]), .05)
    return smin(d, _maske(s, (2.42, 1.06, -.10), .255, 1.0 if frau else .0), .02)


def _giebel(p):
    """liegendes Paar zu Seiten des gekrönten Rautenwappens; 7,3 breit, 2,55 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = kasten(p, V3(0, .21, .02), (2.62, .21, .44), .02)
    d = _teil(d, p, (.40, -.02, -.70), (3.75, 2.40, .60), lambda q: _lagernd(q, False), .02)
    d = _teil(d, p * V3(-1, 1, 1), (.40, -.02, -.70), (3.75, 2.40, .60), lambda q: _lagernd(q, True), .02)
    ax = np.abs(x)
    m = np.stack([ax, y, z], 1)
    # Schild mit zehn Balken und schräg gelegtem Rautenkranz
    b = .60 * np.sqrt(np.clip((y - .40) / .22, 0, 1)) + .02 * np.cos((y - .4) * 5)
    s = np.maximum(ax - b, np.maximum(.42 - y, y - 1.72))
    r = .16 * x * x
    d = np.minimum(d, np.maximum(s, np.abs(z + .12 - r) - .28))
    d = smin(d, np.maximum(np.maximum(np.abs(s + .035) - .028, y - 1.75), np.abs(z + .40 - r) - .030), .012)
    d = smin(d, np.maximum(np.maximum(s + .08, np.abs(np.sin(y * PI / .13)) - .72) * .1, np.abs(z + .40 - r) - .012), .006)
    v = (y - 1.08) * .72 - x * .70                                   # Abstand zur Schräge von links oben nach rechts unten
    u = x * .72 + (y - 1.08) * .70
    kr = np.maximum(np.abs(v + .04 * np.cos(u * 2.4)) - .050, np.abs(z + .41 - r) - .030)
    d = smin(d, np.maximum(kr, s + .07), .008)
    for i in range(6):
        c = -.52 + .22 * i
        o = V3(c * .72 - .12 * .70, 1.08 + c * .70 + .12 * .72, -.43)
        k = np.linalg.norm((p - o) * V3(1, 1, 1.4), axis=1) - .060 + .012 * np.sin(np.arctan2(x - o[0], y - o[1]) * 3)
        d = smin(d, np.maximum(k, s + .06), .012)
    # Mantelenden an den Schildseiten
    f = grat(y * 17 + 20 * ax) * .03
    for a, e, r0, r1 in ((V3(.28, 1.92, .10), V3(.62, 1.62, .08), .09, .17), (V3(.62, 1.62, .08), V3(.70, .60, .08), .17, .11)):
        d = smin(d, kapsel(m, a, e, r0, r1) - f, .04)
    # Bügelkrone mit Reichsapfel
    w = np.arctan2(x, -z)
    R = np.hypot(x, z)
    k = np.maximum(np.abs(R - .40) - .040, np.abs(y - 1.86) - .085)
    k = np.minimum(k, np.maximum(np.abs(R - .425) - .030, np.maximum(1.92 - y, y - 2.13 + .12 * np.abs(np.sin(w * 4)))) * .8)
    for i in range(8):
        a = i * PI / 4
        k = smin(k, np.linalg.norm(p - V3(.44 * math.sin(a), 1.86, -.44 * math.cos(a)), axis=1) - .038, .01)
        for t in np.linspace(.15, 1.0, 5):
            q = V3(.45 * math.sin(a) * math.cos(t * 1.45), 2.04 + .34 * math.sin(t * 1.45), -.45 * math.cos(a) * math.cos(t * 1.45))
            k = smin(k, np.linalg.norm(p - q, axis=1) - .046, .02)
    k = smin(k, ell(p, V3(0, 2.02, 0), V3(.36, .32, .36)), .02)
    k = smin(k, ell(p, V3(0, 2.43, 0), V3(.07, .07, .07)), .01)
    k = np.minimum(k, np.maximum(np.minimum(np.abs(x) - .020, np.abs(y - 2.56) - .020), np.maximum(np.maximum(np.abs(x) - .065, np.abs(y - 2.55) - .10), np.abs(z) - .022)))
    return np.minimum(d, k)


# ---------------------------------------------------------------- Knaben auf der Balkonbrüstung (Einheitshöhe 1)
_A = Akt(301, 1, armr=(V3(.190, .640, .000), V3(.060, .620, -.120)), arml=(V3(-.185, .620, -.010), V3(-.150, .480, -.090)), neig=-.10, dreh=-.35, tuch=1, haar='kurz')
_B = Akt(302, -1, armr=(V3(.262, .865, -.020), V3(.120, .965, -.050)), arml=(V3(-.262, .865, -.020), V3(-.120, .965, -.050)), neig=.05, dreh=.10, tuch=1, haar='bart')
_C = Akt(303, 1, armr=(V3(.215, .815, .010), V3(.115, .870, -.010)), arml=(V3(-.195, .650, -.040), V3(-.190, .770, -.130)), neig=.0, dreh=-.75, tuch=1, haar='kurz')
_D = Akt(304, -1, armr=(V3(.185, .630, .010), V3(.150, .480, -.010)), arml=(V3(-.205, .650, -.050), V3(-.150, .800, -.130)), neig=-.05, dreh=-.45, tuch=-1, haar='kurz')


def _bahn(p, P, r0, r1, seed):
    """fallende Stoffbahn in Röhrenfalten entlang der Punkte P"""
    f = grat(p[:, 0] * 95 + 60 * p[:, 2] + seed) * .55 + grat(p[:, 0] * 58 - 25 * p[:, 1] + 2 * seed) * .45
    d = np.full(len(p), 9.0)
    n = len(P) - 1
    for i in range(n):
        d = smin(d, kapsel(p, V3(*P[i]), V3(*P[i + 1]), r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n), .02)
    return (d - f * .010) * .85


def _haar_kurz(p, c, dreh, ph):
    h = rot_y(p - V3(*c), dreh) / 1.06
    lo = .004 * np.sin(h[:, 0] * 170 + ph) * np.sin(h[:, 1] * 150) * np.sin(h[:, 2] * 160)
    return np.maximum(ell(h, V3(0, .016, .010), V3(.052, .058, .058)), -(h[:, 2] + .036 + .3 * (h[:, 1] - .03))) - lo


def _garbe(p):
    """Laub- und Ährenbündel in der erhobenen Linken"""
    d = ell(p, V3(-.205, .815, -.125), V3(.060, .100, .050))
    rng = np.random.default_rng(313)
    for i in range(26):
        w = rng.uniform(-1.5, 1.5)
        a = np.array([-.200 + .030 * math.sin(w), .770 + .075 * rng.uniform(0, 1)])
        l = rng.uniform(.085, .130)
        d = smin(d, blatt(p, a, a + l * np.array([math.sin(w) - .10, math.cos(w) * .95]), rng.uniform(.016, .026), -.125 - rng.uniform(0, .060), .014, 3), .006)
    return smin(d, kapsel(p, V3(-.185, .77, -.13), V3(-.165, .62, -.09), .030, .018), .012)


def _knabe(art):
    def f(p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        if art == 'a':                       # hält das umgelegte Tuch vor der Brust, in der Linken eine Traube
            d = _A(p)
            d = smin(d, _haar_kurz(p, (.014, .937, -.012), -.35, 1.0), .008)
            d = smin(d, _bahn(p, [(-.10, .79, -.02), (.02, .740, -.085), (.15, .690, -.06), (.175, .45, -.01), (.170, .12, .02)], .040, .055, 1.0), .015)
            d = smin(d, _bahn(p, [(-.12, .80, .02), (.13, .81, .02)], .045, .045, .3), .02)
            d = _teil(d, p, (-.28, .22, -.20), (-.06, .50, .02), lambda q: traube(q, [(-.155, .46), (-.160, .30)], .055, 311, -.09, 1.6), .008)
        elif art == 'b':                     # hebt die Maske vor das Gesicht
            d = _B(p)
            d = smin(d, _maske(p, (-.012, .925, -.060), .088, .6), .010)
            for s in (-1, 1):
                d = smin(d, _bahn(p, [(s * .150, .80, .03), (s * .190, .64, .03), (s * .170, .40, .02)], .036, .050, s * 1.7), .015)
            d = smin(d, _bahn(p, [(-.15, .47, -.02), (-.02, .43, -.09), (.06, .28, -.08)], .038, .030, 2.0), .015)
        elif art == 'c':                     # trägt eine Garbe, das Tuch über der anderen Schulter
            d = _C(p)
            d = smin(d, _haar_kurz(p, (.014, .935, -.018), -.75, 2.0), .008)
            d = smin(d, _bahn(p, [(.115, .85, .0), (.170, .70, -.03), (.185, .50, -.01), (.150, .36, .0)], .042, .050, 3.0), .015)
            d = _teil(d, p, (-.40, .60, -.28), (-.04, 1.02, .02), _garbe, .008)
            d = smin(d, _bahn(p, [(-.17, .66, -.07), (-.155, .45, -.02), (-.15, .30, .02)], .040, .040, 4.0), .015)
        else:                                # drückt eine bärtige Maske an die Schulter
            d = _D(p)
            d = smin(d, _haar_kurz(p, (-.014, .936, -.016), -.45, 3.0), .008)
            d = smin(d, _maske(p, (-.150, .735, -.110), .082, 1.9), .008)
            d = smin(d, _bahn(p, [(.13, .77, -.03), (.0, .69, -.095), (-.13, .62, -.08), (-.19, .40, -.02), (-.165, .12, .02)], .038, .062, 5.0), .015)
        # Felsstück als Standstütze hinter den Beinen
        k = ell(p, V3(0, .15, .07), V3(.075, .17, .065)) - .008 * grat(x * 70 + 30 * y)
        return smin(d, np.maximum(k, -y), .02)
    return f


# ---------------------------------------------------------------- Reliefs
def _muschel(p):
    """Muschel über den Fenstern des zweiten Obergeschosses; 1,16 breit, 0,56 hoch, Nullpunkt unten Mitte"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    a, r = np.arctan2(x, y * 1.06 - .02), np.hypot(x, y * 1.06 - .02)
    w = np.abs(np.cos(a * 8.5))
    rand = .555 + .022 * w
    h = .030 + .085 * np.clip(r / .55, 0, 1) ** 1.6                    # nach außen aufgebogen
    d = np.maximum(np.maximum(r - rand, .0 - y) * .8, np.abs(z + h * .75) - .024 - .026 * w * np.clip(r / .5, 0, 1))
    d = smin(d, np.maximum(np.maximum(r - .52, -y) * .8, -z - .030), .02)
    d = smin(d, np.maximum(np.abs(r - .43) - .010, np.maximum(-y, np.abs(z + .085) - .022)), .012)
    for s in (-1, 1):
        q = np.hypot(x - s * .100, y - .055)
        d = smin(d, np.maximum(np.abs(q - .036) - .016, np.abs(z + .050) - .055), .008)
        d = smin(d, np.maximum(q - .016, np.abs(z + .060) - .055), .006)
    d = smin(d, np.maximum(np.maximum(np.abs(x) - .10, np.abs(y - .050 - 1.2 * x * x) - .026), np.abs(z + .045) - .050), .012)
    return np.maximum(d, z - .015)


def _gehaenge(p):
    """zwei Tuchbögen zwischen drei Rosetten mit fallenden Enden; 1,50 breit, Nullpunkt oben Mitte"""
    ax, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    m = np.stack([ax, y, z], 1)
    u = np.clip(ax / .66, 0, 1)
    b = -.050 - .110 * np.sin(u * PI)
    f = grat((y - b) * 75 + 5 * u) * .010
    d = np.maximum(np.maximum(np.abs(y - b) - .028 - .034 * np.sin(u * PI), ax - .66) * .8, np.abs(z + .010) - .040 - f)
    for cx, l in ((0.0, .30), (.68, .24)):
        q = m - V3(cx, -.055, -.045)
        h = np.hypot(q[:, 0], q[:, 1])
        a = np.arctan2(q[:, 1], q[:, 0])
        d = smin(d, np.maximum((h - .062 * (.86 + .14 * np.cos(a * 6))) * .8, np.abs(q[:, 2]) - .030), .008)
        d = smin(d, np.linalg.norm(q + V3(0, 0, .03), axis=1) - .022, .005)
        for s, k in ((-1, 1.0), (1, .8)):
            e = V3(cx + s * .055, -.08 - l * k, -.030)
            d = smin(d, kapsel(m, V3(cx, -.08, -.030), e, .016, .034) - grat(q[:, 0] * 130) * .005, .010)
    return np.maximum(d, z - .012)


def _kranzring(p, r, n, l, z=-.045):
    """Lorbeerkranz aus schräg liegenden Blättern"""
    x, y = p[:, 0], p[:, 1]
    R = np.hypot(x, y)
    d = np.sqrt((R - r) ** 2 + (p[:, 2] - z * .5) ** 2) - .030
    for i in range(n):
        a = 2 * PI * (i + .5) / n
        s = 1 if math.sin(a) >= 0 or True else -1
        for e in (-.26, .26):
            c = np.array([r * math.cos(a), r * math.sin(a)])
            t = a + PI / 2 * (1 if math.cos(a) > 0 else -1) * s + e * 1.8
            d = smin(d, blatt(p, c, c + l * np.array([math.cos(t), math.sin(t)]), l * .26, z, .016, 1), .006)
    return d


def _medaillon(s):
    """Bildnis im Lorbeerkranz über den Festsaalfenstern; 1,05 breit, 1,0 hoch, Nullpunkt in der Mitte"""
    kopf = Profil(320 + s, s, voll=s > 0, krause=False)

    def f(p):
        d = _kranzring(p, .405, 22, .125)
        g = .74
        k = kopf((p - V3(-s * .0, -.40, .0)) / V3(g, g, g)) * g
        d = np.minimum(d, np.maximum(k, np.hypot(p[:, 0], p[:, 1]) - .36))
        m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
        # Zweige, die unten nach beiden Seiten auslaufen
        d = smin(d, linie(m, glatt([(.02, -.44), (.20, -.50), (.40, -.46), (.52, -.52)]), .016, .008, -.02), .008)
        for a, e in (((.18, -.50), (.27, -.58)), ((.30, -.49), (.40, -.40)), ((.40, -.47), (.50, -.43)), ((.44, -.49), (.55, -.57))):
            d = smin(d, blatt(m, a, e, .026, -.02, .014, 2), .006)
        return np.maximum(d, p[:, 2] - .012)
    return f


def _rosette(p):
    """Blüte im gebundenen Kranz unter den Fenstern des ersten Obergeschosses; Durchmesser 0,62"""
    R = np.hypot(p[:, 0], p[:, 1])
    a = np.arctan2(p[:, 1], p[:, 0])
    d = _kranzring(p, .235, 16, .085, -.035)
    d = smin(d, np.maximum((R - .130 * (.82 + .18 * np.abs(np.cos(a * 2.5)))) * .8, np.abs(p[:, 2] + .020 + .10 * R) - .022), .008)
    d = smin(d, ell(p, V3(0, 0, -.045), V3(.036, .036, .024)), .006)
    return np.maximum(d, p[:, 2] - .012)


def _rundbild(akt, s):
    """vertieftes Rundfeld mit einer tanzenden Gestalt; Durchmesser 1,5"""
    def f(p):
        R = np.hypot(p[:, 0], p[:, 1])
        d = np.maximum(np.abs(R - .715) - .035, np.abs(p[:, 2]) - .030)
        g = 1.22
        q = (p - V3(0, -.61, -.02)) / g
        k = akt(q * V3(1, 1, 2.3)) * g * .55
        f_ = grat(q[:, 0] * 60 - 34 * q[:, 1]) * .012
        w = glatt([(s * .02, .80), (-s * .22, .74), (-s * .34, .52), (-s * .22, .34), (-s * .34, .16)])
        k = smin(k, (linie(q, w, .030, .060, -.01, .7) - f_) * g * .8, .02)
        d = np.minimum(d, np.maximum(k, R - .70))
        b = np.maximum(np.abs(p[:, 1] + .56 + .03 * np.sin(p[:, 0] * 9)) - .045, np.abs(p[:, 2]) - .06)
        return np.maximum(np.minimum(d, np.maximum(b, R - .70)), p[:, 2] - .012)
    return f


_T1 = Akt(331, 1, armr=(V3(.215, .800, .0), V3(.255, .650, -.05)), arml=(V3(-.225, .830, .0), V3(-.260, .990, -.02)), neig=.10, dreh=-.9, roll=.15, tuch=0, haar='lang')
_T2 = Akt(332, -1, armr=(V3(.225, .830, .0), V3(.130, .980, -.02)), arml=(V3(-.215, .700, .0), V3(-.300, .600, -.05)), neig=.10, dreh=.9, roll=-.15, tuch=0, haar='lang')


def _vase(p):
    """Deckelvase auf der oberen Rotunde mit Masken als Henkeln; 1,12 hoch, 0,80 breit"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    r, a = np.hypot(x, z), np.arctan2(x, -z)
    Y = [0, .04, .10, .15, .20, .30, .48, .66, .70, .74, .78, .86, .92, .97, 1.02, 1.08, 1.12]
    R = [.20, .20, .17, .09, .11, .23, .325, .345, .30, .29, .345, .33, .24, .13, .07, .075, .0]
    b = np.interp(y, Y, R)
    rippe = .010 * np.abs(np.cos(a * 11)) * ((y > .20) & (y < .46)) + .008 * np.abs(np.cos(a * 11)) * ((y > .79) & (y < .95))
    d = np.maximum(r - b - rippe, np.maximum(-y, y - 1.12)) * .7
    for s in (-1, 1):
        q = rot_y(p - V3(s * .33, .56, 0), -s * PI / 2)
        d = _teil(d, p, (min(s * .20, s * .52), .32, -.22), (max(s * .20, s * .52), .80, .22), lambda u, s=s: _maske(rot_y(u - V3(s * .33, .56, 0), s * PI / 2), (0, 0, .0), .125, .4), .012)
    t = np.maximum(np.abs(y - .60 + .055 * np.abs(np.sin(a * 2 + PI / 2)) * 2 - .05) - .030, np.abs(r - .345) - .028) - .006 * grat(a * 26)
    return np.maximum(smin(d, t * .7, .012), -y)


FIG = {
    'sc_giebel': R_((-3.80, -.02, -.72), (3.80, 2.70, .62), _giebel),
    'sc_knabe_a': R_((-.32, -.01, -.27), (.32, 1.04, .22), _knabe('a')), 'sc_knabe_b': R_((-.36, -.01, -.27), (.36, 1.08, .22), _knabe('b')),
    'sc_knabe_c': R_((-.38, -.01, -.28), (.32, 1.04, .22), _knabe('c')), 'sc_knabe_d': R_((-.32, -.01, -.27), (.32, 1.04, .22), _knabe('d')),
    'sc_muschel': R_((-.62, -.03, -.18), (.62, .60, .03), _muschel), 'sc_gehaenge': R_((-.80, -.42, -.12), (.80, .04, .03), _gehaenge),
    'sc_medaillon_a': R_((-.60, -.64, -.16), (.60, .56, .03), _medaillon(1)), 'sc_medaillon_b': R_((-.60, -.64, -.16), (.60, .56, .03), _medaillon(-1)),
    'sc_rosette': R_((-.34, -.34, -.10), (.34, .34, .03), _rosette),
    'sc_tanz_a': R_((-.76, -.76, -.16), (.76, .76, .03), _rundbild(_T1, 1)), 'sc_tanz_b': R_((-.76, -.76, -.16), (.76, .76, .03), _rundbild(_T2, -1)),
    'sc_vase': R_((-.54, -.01, -.42), (.54, 1.14, .42), _vase),
}
