"""Bauplastik des Gewandhauses: Dinglingerbrunnen (1718, Entwurf Johann Melchior Dinglinger zugeschrieben) und Stadtwappen über dem Portal.

Abstandsfunktionen wie in figuren.py: Blick nach -z, +x liegt vom Betrachter aus links, die Wand liegt bei z = 0. Maße in Metern,
abgegriffen aus zwei Frontalaufnahmen (Lagerfugen des Putzes als Maßstab). Die Kinder tragen im Modell Lendentücher.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, kasten, maske
from figuren_alt import Gruppe
from figuren_nm import linie, spirale, blattwerk, R_
from figuren_co import K, HOCKE, glatt, blatt, traube, _spiegel
from figuren_rh import T_, _zug, LOEWE

PI = math.pi


def _sp(p):
    return np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)


def _faecher(p, c, r, n, z0, neig, dick=.035, unten=0.0, welle=.035):
    """Muschelschale: Rippenfächer um c mit gewelltem Rand, zum Rand hin nach vorn gebogen"""
    x, y = p[:, 0] - c[0], p[:, 1] - c[1]
    a, q = np.arctan2(x, y), np.hypot(x / r[0], y / r[1])
    w = np.cos(a * n)
    rand = 1 + welle * w
    z = p[:, 2] - z0 + neig * q ** 1.7 + .030 * w * np.clip(q, 0, 1)
    k = min(r)
    d = np.maximum(np.maximum((q - rand) * k, unten - y) * .7, np.abs(z) - dick)
    lippe = np.maximum(np.hypot((q - rand) * k, z + .02) - .038, unten - y)
    return smin(d, lippe * .8, .015)


def _bocksmaske(p):
    """schreiende Faunsmaske mit gedrehten Hörnern, Trauben an den Schläfen; Nullpunkt Unterkante Kinn, 0,95 hoch"""
    m = _sp(p)
    h = .74
    g, gm = p / h, m / h
    d = maske(p + V3(0, 0, .06), h)
    k = ell(g, V3(0, .52, -.16), V3(.25, .38, .27))
    k = smin(k, kapsel(g, V3(0, .64, -.38), V3(0, .46, -.47), .036, .058), .03)
    k = smin(k, kapsel(gm, V3(.03, .665, -.40), V3(.20, .74, -.28), .040, .028), .025)
    k = smin(k, ell(gm, V3(.14, .46, -.32), V3(.085, .075, .068)), .03)
    k = smax(k, -ell(gm, V3(.110, .600, -.395), V3(.056, .036, .046)), .012)
    k = np.minimum(k, ell(gm, V3(.108, .600, -.362), V3(.036, .030, .032)))
    k = smax(k, -ell(g, V3(0, .290, -.40), V3(.088, .092, .13)), .010)
    st = np.sin(gm[:, 0] * 55 + 2 * np.sin(gm[:, 1] * 15)) * .014
    for A, B, r0, r1 in (((.05, .37, -.38), (.21, .29, -.31), .042, .046), ((.19, .34, -.28), (.16, .02, -.27), .080, .045), ((.08, .18, -.35), (.07, -.02, -.32), .070, .040)):
        k = smin(k, kapsel(gm, V3(*A), V3(*B), r0, r1) - st, .02)
    H = glatt([(.09, .84, -.34), (.17, 1.00, -.36), (.27, 1.08, -.30), (.35, 1.02, -.24), (.34, .92, -.24)], 4)            # Hörner
    for i, (A, B) in enumerate(zip(H, H[1:])):
        r = .062 - .040 * i / len(H)
        k = smin(k, kapsel(gm, V3(*A), V3(*B), r, r - .002) - .006 * np.sin(gm[:, 1] * 70 + gm[:, 0] * 60), .012)
    d = np.minimum(d, k * h)
    rng = np.random.default_rng(61)                                                                                    # Weintrauben
    for i in range(26):
        t = i / 26
        c = V3(.235 + .075 * math.sin(i * 2.4) * (1 - t * .7), .70 - .46 * t, -.15 - .070 * math.cos(i * 2.4) * (1 - t * .6))
        d = smin(d, np.linalg.norm(m - c, axis=1) - rng.uniform(.034, .042), .006)
    d = smin(d, blattwerk(m, (.27, .70), .17, .6, 5, -.12), .012)
    return np.maximum(d, p[:, 2] - .03)


def _obermuschel(p):
    """große und kleine Muschel über dem Gebälk mit Sockelwelle und Weingehängen"""
    d = _faecher(p, (0, .06), (1.10, .98), 17, -.10, .34, unten=-.02)
    d = smin(d, _faecher(p, (0, .10), (.56, .66), 11, -.22, .22, .030, unten=0), .01)
    d = smin(d, kasten(p, V3(0, .03, -.24), (1.62, .045, .22), .02), .02)
    m = _sp(p)
    d = smin(d, traube(m, [(.80, .16), (1.00, .24), (1.20, .16), (1.42, .10)], .085, 62, -.30, 1.6), .015)
    d = smin(d, traube(m, [(.74, .44), (.72, .28), (.80, .14)], .070, 63, -.36, 1.4), .015)
    return np.maximum(d, p[:, 2] - .03)


MUSCHEL = Gruppe([(R_((-1.70, -.03, -.62), (1.70, 1.14, .04), _obermuschel), (0, 0, 0), 0, 1),
                  (K(301, 1, armr=(V3(.165, .60, -.05), V3(.205, .700, -.05)), arml=(V3(-.180, .62, -.02), V3(-.260, .740, .02)), neig=-.05, dreh=-.45, beine=HOCKE()), (.56, -.02, -.34), -.35, 1.00),
                  (K(302, -1, armr=(V3(.180, .62, -.02), V3(.270, .700, .02)), arml=(V3(-.150, .56, -.08), V3(-.110, .450, -.150)), neig=.10, dreh=.45, beine=HOCKE()), (-.56, -.02, -.34), .35, 1.00),
                  (K(303, 1, armr=(V3(.150, .52, -.07), V3(.060, .440, -.150)), arml=(V3(-.150, .54, -.07), V3(-.180, .420, -.140)), neig=.0, dreh=-.55), (1.42, .05, -.24), -.30, .72),
                  (K(304, -1, armr=(V3(.150, .54, -.07), V3(.180, .420, -.140)), arml=(V3(-.150, .52, -.07), V3(-.060, .440, -.150)), neig=.0, dreh=.55), (-1.42, .05, -.24), .30, .72)], platte=(.02, .02, .02))


def _delfin_oben(p):
    """Delphin, der sich auf dem Kopf stehend um das Kapitell rollt; Nullpunkt Maul, 0,72 hoch"""
    P = [V3(.0, .06, -.30), V3(.02, .16, -.24), V3(.05, .30, -.17), V3(.03, .44, -.15), V3(-.03, .55, -.19), V3(.02, .64, -.27)]
    R = [.115, .135, .112, .080, .055, .034]
    d = np.full(len(p), 9.0)
    for A, B, a, b in zip(P, P[1:], R, R[1:]):
        d = smin(d, kapsel(p, A, B, a, b) - .004 * np.sin(p[:, 1] * 95) * np.sin(p[:, 0] * 95), .025)
    d = smax(d, -np.maximum(np.abs(p[:, 1] - .045) - .016, np.maximum(p[:, 2] + .30, np.abs(p[:, 0]) - .09)), .008)
    m = _sp(p)
    d = smin(d, ell(m, V3(.070, .150, -.335), V3(.028, .024, .024)), .010)
    d = smin(d, blattwerk(p, (.03, .62), .17, PI / 2, 3, -.28), .015)
    d = smin(d, blatt(m, (.08, .20), (.21, .34), .06, -.20, .022, 3), .012)
    return d


def _herme(p):
    """Pilaster mit Kinderherme: Volutenfuß, verjüngter Schaft mit Glockenblumen, Tuch über Schnecken, Brustbild mit gekreuzten Armen; 2,92 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _sp(p)
    b = np.interp(y, [0, .26, .30, 1.12, 1.16], [.17, .15, .115, .185, .19])
    t = np.interp(y, [0, .26, .30, 1.12], [.13, .12, .10, .19])
    d = np.maximum(np.maximum(np.abs(x) - b, -z - t) * .95, np.abs(y - .60) - .60)
    d = smin(d, np.maximum(np.abs(np.abs(x) - b + .012) - .012, np.maximum(np.abs(z + t) - .016, np.abs(y - .70) - .42)), .004)
    d = smin(d, blattwerk(p, (0, .02), .26, PI / 2, 7, -.12), .015)                                     # Fußblatt
    for i in range(6):                                                                               # Glockenblumen
        yy = 1.02 - i * .125
        d = smin(d, ell(p, V3(0, yy, -.10 - .09 * (yy - .3) / .82 - .012), V3(.034 - .003 * i, .044, .030)), .010)
    d = smin(d, np.maximum(np.hypot(y - 1.20, z + .16) - .095, np.abs(x) - .235), .02)                 # Schnecken unter dem Tuch
    d = smin(d, np.maximum(np.hypot(np.hypot(y - 1.20, z + .16) - .070, np.abs(x) - .235) - .018, 0 * x - 1), .005)
    f = np.sin(x * 46 + 6 * np.sin(y * 9)) * .010
    d = smin(d, ell(p, V3(0, 1.32, -.17), V3(.245, .115, .165)) - f, .025)
    d = smin(d, traube(p, [(-.05, 1.30), (.0, 1.14), (.03, 1.02)], .055, 64, -.29, 1.4), .015)
    k = K(305, 1, armr=(V3(.165, .50, -.06), V3(-.035, .535, -.150)), arml=(V3(-.165, .51, -.06), V3(.050, .505, -.160)), neig=.12, dreh=-.30, umhang=True)
    q = (p - V3(0, .72, -.15)) / 1.36
    e = np.full(len(p), 9.0)
    n = np.all((q > k.lo - .05) & (q < k.hi + .05), 1)
    if n.any():
        e[n] = k(q[n]) * 1.36
    d = smin(d, smax(e, 1.34 - y, .02), .02)
    d = smin(d, np.maximum(np.maximum(np.abs(x) - .215, np.abs(y - 2.02) - .92), np.abs(z + .02) - .06), .01)      # Rücklage
    d = smin(d, np.maximum(np.maximum(np.abs(x) - .200, np.abs(y - 2.26) - .115), np.abs(z + .10) - .12), .012)      # Block über dem Kopf
    for yy, r in ((2.34, .080), (2.18, .060)):
        d = smin(d, np.maximum(np.hypot(y - yy, z + .20) - r, np.abs(x) - .215), .008)
    e = _delfin_oben((p - V3(.03, 2.26, .02)) / 1.0)
    d = smin(d, e, .012)
    return np.maximum(d, z - .03)


def _schale(p):
    """bärtiger Flussgott vor der Muschel, darunter die tropfende Schale auf Voluten"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _sp(p)
    d = _faecher(p, (0, .56), (.47, .52), 13, -.10, .17, .028, unten=-.06)
    g = p - V3(0, .44, -.17)
    k = maske(g, .52)
    gm = _sp(g)
    st = np.sin(gm[:, 0] * 80 + 3 * np.sin(gm[:, 1] * 22)) * .008
    for A, B, r0, r1 in (((.03, .19, -.20), (.14, .14, -.17), .024, .028), ((.10, .20, -.16), (.13, -.04, -.18), .055, .030), ((.04, .10, -.20), (.05, -.08, -.21), .048, .024), ((.17, .44, -.05), (.24, .20, -.06), .050, .038)):
        k = smin(k, kapsel(gm, V3(*A), V3(*B), r0, r1) - st, .015)
    d = np.minimum(d, k)
    d = smin(d, blattwerk(p, (0, .90), .22, PI / 2, 7, -.22), .015)
    a = np.arctan2(x, -z + .04)                                                                      # Schale
    r = np.hypot(x / 1.45, z - .02)
    w = .018 * np.cos(a * 15)
    q = np.interp(y, [.12, .20, .30, .37, .40], [.10, .20, .30, .335, .33])
    s = np.maximum((r - q - w) * .8, np.abs(y - .26) - .14)
    s = np.maximum(s, -np.maximum((r - q + .04 - w) * .8, .31 - y))
    d = smin(d, s, .010)
    for i in range(15):                                                                              # Tropfsteine unter dem Rand
        t = -1.45 + 2.9 * i / 14
        c = V3(.300 * 1.45 * math.sin(t), .27, .02 - .300 * math.cos(t))
        d = smin(d, kapsel(p, c, c - V3(0, .10 + .05 * math.sin(i * 4.1), 0), .024, .010), .008)
    d = smin(d, kasten(p, V3(0, .06, -.12), (.62, .06, .14), .02), .02)
    for P, r0, r1 in ((glatt([(.06, .07), (.22, .15), (.40, .10), (.58, .12)]), .045, .035), (spirale(.60, .10, .085, PI / 2, -5.4), .032, .018)):
        d = smin(d, linie(m, P, r0, r1, -.25), .012)
    d = smin(d, traube(m, [(.62, .30), (.80, .20), (1.00, .10), (1.12, .05)], .075, 65, -.20, 1.6), .015)
    return np.maximum(d, z - .03)


SCHALE = Gruppe([(R_((-1.20, -.02, -.52), (1.20, 1.16, .04), _schale), (0, 0, 0), 0, 1),
                 (K(306, 1, armr=(V3(.150, .52, -.08), V3(.040, .420, -.170)), arml=(V3(-.150, .52, -.08), V3(-.080, .400, -.170)), neig=.20, dreh=.10, beine=HOCKE()), (.62, .02, -.20), -.30, .66),
                 (K(307, -1, armr=(V3(.150, .55, -.08), V3(.060, .520, -.170)), arml=(V3(-.150, .50, -.08), V3(-.060, .400, -.160)), neig=.05, dreh=-.35, beine=HOCKE()), (-.62, .02, -.20), .30, .66)], platte=(.02, .02, .02))

BA, BB = 1.13, .98                                                    # Halbachsen des Beckens in Höhe des Reliefs


def _beckenrelief(p):
    """zwei Delphine und das aufgerissene Maul am Beckenbauch; Nullpunkt Mitte der Wandlinie, y ab Standplatte"""
    a = np.arctan2(p[:, 0] / BA, -p[:, 2] / BB)
    h = (np.hypot(p[:, 0] / BA, p[:, 2] / BB) - 1) * 1.02
    h = h + np.interp(p[:, 1], [0, .15, .45, .7], [.16, .08, .0, -.02])                               # der Bauch weicht nach unten zurück
    u = a * 1.06
    q = np.stack([u, p[:, 1], -h], 1)
    m = _sp(q)
    st = np.sin(m[:, 0] * 60 + 14 * m[:, 1]) * .006
    d = np.full(len(p), 9.0)
    for P, r0, r1 in ((glatt([(.20, .30), (.36, .16), (.56, .12), (.78, .17), (.98, .33), (1.18, .43)]), .125, .045), (glatt([(.10, .46), (.22, .52), (.34, .42), (.34, .28)]), .050, .036)):
        d = smin(d, linie(m, P, r0, r1, -.01, .75) - st, .02)
    for A, E, b in (((.36, .22), (.44, .52), .10), ((.44, .20), (.62, .50), .10), ((.54, .18), (.82, .46), .09), ((1.12, .40), (1.34, .58), .08), ((1.12, .42), (1.40, .38), .07)):       # Flossen
        d = smin(d, blatt(m, A, E, b, -.06, .035, 5), .014)
    d = smin(d, ell(m, V3(.27, .36, -.11), V3(.036, .030, .030)), .012)                                # Auge
    k = np.hypot(q[:, 0] / .205, (q[:, 1] - .31) / .255)                                               # Maul
    d = smin(d, np.maximum(np.abs(k - 1) * .20 - .045, np.abs(q[:, 2] + .06) - .085) - st, .02)
    d = smax(d, -np.maximum((k - .80) * .2, -.10 - q[:, 2] - .2), .010)
    for i in range(7):
        w = PI * (i + .5) / 7
        d = smin(d, ell(q, V3(.185 * math.cos(w), .31 + .235 * math.sin(w), -.12), V3(.026, .036, .026)), .006)
    d = smin(d, ell(q, V3(0, .17, -.05), V3(.10, .05, .05)), .015)                                     # Zunge
    d = np.maximum(d * .8, -h - .10)
    return np.maximum(d, np.maximum(p[:, 2] - .02, np.abs(a) - 1.50))


def _stadtwappen(p):
    """vergoldetes Stadtwappen: Schild mit Löwe und Pfählen, Bügelhelm mit Zier, Helmdecken, darunter Rollwerk, zu beiden Seiten Palmfächer; 2,5 breit"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _sp(p)
    u, v, h = -x, y - .50, -z
    b = np.interp(y, [.18, .24, .38, .62, .78, .82], [.0, .17, .245, .255, .235, .27])
    d = np.maximum(np.maximum(m[:, 0] - b, np.abs(y - .50) - .32) * .8, h - .10)
    d = np.minimum(d, np.maximum(np.maximum(np.abs(m[:, 0] - b) - .018, np.abs(y - .50) - .33) * .8, h - .135))
    auf = lambda e, t: np.maximum(np.maximum(e, h - .10 - t * np.sqrt(np.clip(1 - (1 + np.clip(e, -.02, 0) / .02) ** 2, 0, 1))), .06 - h) * .8
    for P, r0, r1 in LOEWE:
        d = np.minimum(d, auf(_zug(u, v, [(a * .42 - .115, c * .58) for a, c in P], r0 * .50, r1 * .50), .04))
    for q in (.075, .165):
        d = np.minimum(d, auf(np.maximum(np.abs(u - q) - .022, np.abs(v) - .27), .025))
    d = smin(d, ell(p, V3(0, .94, -.13), V3(.085, .115, .10)), .015)                                 # Helm
    d = smax(d, -np.maximum(np.abs(y - .94) - .012, np.maximum(np.abs(x) - .06, z + .17)), .005)
    for i in range(7):                                                                               # Helmzier
        w = PI / 2 + (i - 3) * .20
        d = smin(d, kapsel(p, V3(.03 * math.cos(w), 1.03, -.12), V3(.20 * math.cos(w) * 1.1, 1.03 + .20 * math.sin(w), -.12), .022, .030), .010)
    for P, r0, r1 in ((glatt([(.08, 1.00), (.20, 1.05), (.30, .96), (.26, .86), (.18, .90)]), .034, .020), (glatt([(.22, .92), (.36, .90), (.40, .78), (.32, .72), (.28, .80)]), .036, .020),
                      (glatt([(.27, .70), (.38, .64), (.36, .52), (.29, .54)]), .032, .018), (glatt([(.02, .16), (.16, .28), (.32, .28), (.38, .18), (.30, .12), (.26, .18)]), .040, .020),
                      (glatt([(.42, .34), (.56, .56), (.60, .80), (.74, .92), (.80, .86)]), .038, .026), (glatt([(.0, -.06), (.06, .05), (.14, .14)]), .055, .030)):
        d = smin(d, linie(m, P, r0, r1, -.10), .012)
    for A, E, br in (((.24, .98), (.44, 1.04), .06), ((.34, .90), (.50, .96), .05), ((.36, .70), (.50, .70), .05), ((.0, .05), (.0, -.18), .08)):
        d = smin(d, blatt(m, A, E, br, -.10, .026, 4), .010)
    for w, l, r in ((-.42, .86, .070), (-.22, .92, .075), (.02, .88, .075), (.24, .80, .070), (.46, .66, .060), (-.60, .62, .060)):       # Palmfächer
        A = (.34, .26)
        d = smin(d, blatt(m, A, (A[0] + l * math.cos(w), A[1] + l * math.sin(w)), r, -.07, .022, 9), .008)
    return np.maximum(d, z - .02)


def _tris(G, n):
    G.tris = n
    return G


_H = R_((-.30, -.02, -.52), (.30, 3.02, .04), _herme)
FIG = {
    'gw_muschel': _tris(MUSCHEL, 11000), 'gw_faun': T_((-.42, -.04, -.46), (.42, .92, .04), _bocksmaske, 4200),
    'gw_herme': _tris(_H, 5200), 'gw_herme_r': _tris(_spiegel(_H), 5200), 'gw_schale': _tris(SCHALE, 7000),
    'gw_becken': T_((-1.36, -.02, -1.24), (1.36, .74, .02), _beckenrelief, 6000), 'gw_wappen': T_((-1.28, -.22, -.24), (1.28, 1.30, .03), _stadtwappen, 6500),
}
