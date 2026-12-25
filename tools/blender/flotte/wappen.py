"""Wappen und Zierrat als flache, gestaffelte Geometrie. Jede Figur ist selbst gezeichnet: Linienzüge mit veränderlicher Breite und
Vielecke im Einheitsmaß. Rückgabe: Liste (Punkte, Dreiecke, Werkstoff, Lage), x nach rechts, y nach oben."""
import numpy as np
from netz import A, norm, dreiecke, gitterflaechen
from stoffe import *


def glatt(p, n=6):
    """Catmull-Rom durch die Stützpunkte"""
    p = A(p, float); q = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]); o = []
    for i in range(1, len(q) - 2):
        for t in np.arange(n) / n: o.append(.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3))
    o.append(p[-1]); return A(o)


def strich(p, b, mat, lage=1, n=6):
    """Pinselstrich: Mittellinie p, Breiten b an den Stützpunkten"""
    P = glatt(np.c_[A(p, float), A(b, float)], n); m = P[:, :2]; w = np.maximum(P[:, 2], .002) / 2; d = norm(np.gradient(m, axis=0)); q = np.stack([-d[:, 1], d[:, 0]], 1) * w[:, None]
    return (np.stack([m - q, m + q], 1).reshape(-1, 2), gitterflaechen(len(m), 2), mat, lage)


def flaeche(p, mat, lage=0, rund=0):
    p = glatt(np.concatenate([p, p[:1]]), rund)[:-1] if rund else A(p, float); return (p, dreiecke(p), mat, lage)


def kreis(c, r, mat, lage=1, n=14):
    a = np.arange(n) * 2 * np.pi / n; return flaeche(np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1), mat, lage)


def loewe(mat=SCHRIFT, krone=None):
    """Steigender Löwe, nach links gewendet, im Feld 0,62 breit und 1 hoch"""
    t = [strich([(.44, .20), (.42, .36), (.33, .52), (.25, .68), (.22, .80)], [.20, .17, .15, .22, .20], mat)]           # Rumpf und Mähne
    t += [kreis((.205, .835), .085, mat), flaeche([(.17, .90), (.07, .865), (.055, .835), (.115, .825), (.075, .79), (.10, .765), (.19, .775)], mat, 1)]   # Kopf mit offenem Rachen
    for a in (20, 55, 90, 125, 160): c = np.radians(a); t.append(flaeche(A([(.23 + .09 * np.cos(c - .3), .82 + .09 * np.sin(c - .3)), (.23 + .155 * np.cos(c), .82 + .155 * np.sin(c)), (.23 + .09 * np.cos(c + .3), .82 + .09 * np.sin(c + .3))]), mat, 1))
    for k in ([(.24, .68), (.13, .70), (.06, .74), (.02, .72)], [(.26, .58), (.16, .54), (.09, .57), (.03, .53)]): t.append(strich(k, [.11, .075, .06, .07], mat))
    for x, y in ((.02, .72), (.03, .53), (.13, .045), (.50, .035)):                                                  # Pranken
        for d in (-.035, 0, .035): t.append(flaeche(A([(x + .02, y + d + .018), (x - .055, y + d), (x + .02, y + d - .018)]), mat, 1))
    t += [strich([(.42, .24), (.29, .23), (.24, .13), (.15, .05)], [.18, .12, .07, .06], mat), strich([(.46, .22), (.54, .16), (.50, .08), (.51, .03)], [.18, .11, .07, .06], mat)]
    t += [strich([(.48, .24), (.60, .32), (.56, .47), (.47, .58), (.52, .72), (.58, .80), (.53, .92)], [.05, .042, .04, .04, .045, .075, .01], mat), strich([(.55, .76), (.63, .82), (.62, .90)], [.03, .045, .005], mat)]
    if krone is not None: t.append(flaeche(A([(.13, .91), (.11, 1.0), (.165, .95), (.20, 1.02), (.235, .95), (.29, 1.0), (.27, .91)]), krone, 1))
    return t


def setzen(t, x=0, y=0, m=1.0, spiegel=False, lage=0):
    r = []
    for P, F, a, l in t:
        P = A(P) * [-1 if spiegel else 1, 1] * m + [x, y]; r.append((P, F[:, ::-1] if spiegel else F, a, l + lage))
    return r


def schild(b=1.0, h=1.18, mat=WAPPENGOLD, rand=SCHRIFT, n=8):
    """Halbrunder Schild, Mitte oben im Ursprung minus halbe Höhe"""
    def form(d):
        x = b / 2 - d; a = np.linspace(0, np.pi, 2 * n + 1); y0 = -h / 2 + (b / 2) * 1.0; return np.concatenate([[(x, h / 2 - d)], [(-x, h / 2 - d)], np.stack([-x * np.cos(a), y0 - (h / 2 + y0 - d) * np.sin(a)], 1)])
    return [flaeche(form(0), rand, 0), flaeche(form(.03), mat, 1)]


def dresden_schild(m=1.0):
    """Gespalten von Gold: rechts der Meißner Löwe, links die Landsberger Pfähle"""
    t = schild(1.0, 1.2); t += setzen(loewe(), -.47, -.42, .92, lage=1)
    for x in (.09, .29): t.append(flaeche(A([(x, -.43 if x > .2 else -.56), (x + .11, -.33 if x > .2 else -.52), (x + .11, .565), (x, .565)]), SCHRIFT, 2))
    return setzen(t, m=m)


def helmdecke(a=SCHATTEN, b=KUPFER, helm=STAHL):
    """Gezaddelte Helmdecke beiderseits des Schilds, darüber der Bügelhelm; Schildbreite 1"""
    t = []
    zug = [([(.10, .80), (.42, .86), (.66, .70), (.78, .84), (.96, .82), (.98, .66), (.86, .64)], a), ([(.40, .72), (.70, .52), (.88, .56), (1.12, .50), (1.16, .32), (1.02, .30)], b), ([(.52, .52), (.76, .34), (.94, .36), (1.20, .22), (1.24, .02), (1.10, .02)], a),
           ([(.54, .30), (.78, .12), (.98, .12), (1.22, -.08), (1.20, -.28), (1.06, -.22)], b), ([(.56, .06), (.76, -.12), (.94, -.14), (1.12, -.34), (1.04, -.52), (.92, -.42)], a), ([(.54, -.16), (.68, -.34), (.80, -.36), (.92, -.56), (.80, -.68), (.70, -.56)], b), ([(.50, -.38), (.58, -.56), (.66, -.62), (.60, -.80)], a)]
    for p, m in zug:
        w = [.13, .19, .16, .15, .12, .07, .02][:len(p)]; w[-1] = .02
        for sg in (1, -1): q = A(p) * [sg, 1]; t.append(strich(q, w, m, 0)); t.append(strich(q[:-1] + [0, .045], [x * .22 for x in w[:-1]], WEISS if m == a else WAPPENGOLD, 1))
    t += [flaeche([(-.2, .60), (.2, .60), (.24, .74), (.17, .92), (.0, .98), (-.17, .92), (-.24, .74)], helm, 2, 3)]
    for x in (-.12, -.04, .04, .12): t.append(strich([(x * 1.2, .66), (x * 1.3, .78), (x, .88)], [.025, .03, .02], SCHRIFT, 3))
    return t


HELL = 100       # Zuschlag zur Werkstoffnummer: Blattgold statt Goldfarbe, Lachsrot statt Rot


def kartusche(figur, m=1.0):
    """Barocker Schild in Blattgold mit Muschel über der Oberkante, wie an den Radkästen von Dresden und Leipzig"""
    h = A([(0, -.70), (.13, -.665), (.31, -.61), (.42, -.50), (.46, -.30), (.43, -.06), (.405, .10), (.46, .15), (.55, .22), (.585, .33), (.53, .415), (.44, .385), (.375, .41), (.355, .52)])
    mu = A([(.355, .52), (.375, .58), (.33, .645), (.24, .70), (.12, .735), (0, .745)]); ganz = np.concatenate([h, mu[1:]]); um = lambda q: np.concatenate([q, (q * [-1, 1])[-2:0:-1]])
    t = [flaeche(um(ganz * [1.045, 1.02]), SCHRIFT, 0), flaeche(um(ganz), WAPPENGOLD + HELL, 1)]
    for x in (-.27, -.18, -.09, 0, .09, .18, .27): t.append(strich([(x * .55, .56), (x * .85, .63), (x * 1.02, .715 - abs(x) * .22)], [.018, .045, .035], SCHRIFT, 2, 3))
    t.append(strich([(-.36, .52), (0, .545), (.36, .52)], [.03, .035, .03], SCHRIFT, 2, 4))
    for sg in (-1, 1): t.append(strich(A([(.42, .13), (.49, .22), (.52, .31), (.47, .34)]) * [sg, 1], [.012, .02, .025, .01], SCHRIFT, 2, 4))
    return setzen(t + figur, m=m)


def dresden_figur():
    return setzen(loewe(), -.40, -.50, .86, lage=2) + [flaeche(A([(x, -.62 if x < .2 else -.54), (x + b, -.60 if x < .2 else -.44), (x + b, .47), (x, .47)]), SCHRIFT, 3) for x, b in ((.07, .10), (.25, .085))]


def leipzig_figur():
    return setzen(loewe(), -.40, -.50, .86, lage=2) + [flaeche(A([(x, -.62 if x < .2 else -.54), (x + b, -.60 if x < .2 else -.44), (x + b, .47), (x, .47)]), BLAU, 3) for x, b in ((.07, .10), (.25, .085))]


def blatt(x, y, winkel, laenge, oeffnung, mat, lage=0, lappen=6):
    """Akanthusblatt: aus dem Ansatz (x, y) auffächernde Lappen mit dunkler Kontur und Rippen"""
    a0 = np.radians(winkel); o = np.radians(oeffnung) / 2; a = np.linspace(-o, o, lappen * 6 + 1); u = (a + o) / (2 * o) * lappen; b = u - np.floor(u); r = laenge * (.80 + .20 * np.sqrt(np.clip(1 - (2 * b - 1) ** 2, 0, 1))) * (1 - .30 * (a / o) ** 2)
    P = np.concatenate([[(x, y)], np.stack([x + r * np.cos(a0 + a), y + r * np.sin(a0 + a)], 1)]); c = P.mean(0); d = P - c; d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
    t = [flaeche(P + d * .016, SCHRIFT, lage), flaeche(P, mat, lage + 1)]
    for k in range(1, lappen):
        w = a0 - o + 2 * o * k / lappen; bieg = .10 * np.sign(winkel - 90 if winkel > 0 else winkel + 90); q = [(x + laenge * l * np.cos(w + bieg * (1 - l)), y + laenge * l * np.sin(w + bieg * (1 - l))) for l in (.22, .5, .74)]; t.append(strich(q, [.008, .018, .012], SCHRIFT, lage + 2, 3))
    return t


def akanthus():
    """Helmdecke der großen Dampfer: blaugraue Blätter, dahinter lachsrote Umschläge; auf beiden Seiten des Schilds"""
    ROT = WAPPENROT + HELL; t = []
    blaetter = [(.52, .22, 62, .34, 130, ROT, 0), (.98, .06, 38, .34, 140, ROT, 0), (.50, -.28, 20, .26, 170, ROT, 0), (1.32, -.36, 48, .26, 150, ROT, 0), (.62, -.60, -30, .22, 150, ROT, 0),
                (.54, .27, -30, .74, 96, SCHATTEN, 3), (1.06, -.04, -46, .62, 100, SCHATTEN, 3), (.52, -.18, -50, .60, 92, SCHATTEN, 6), (1.40, -.38, -40, .36, 120, SCHATTEN, 6)]
    for x, y, w, l, o, m, lage in blaetter:
        for B in blatt(x, y, w, l, o, m, lage, 5 if l < .4 else 7):
            P = B[0].copy(); P[:, 1] = np.maximum(P[:, 1], -.72); t.append((P, *B[1:])); t.append((P * [-1, 1], B[1][:, ::-1], *B[2:]))
    return t


def auftragen(s, t, tc, zc, y, mass, seiten=(1, -1), stufe=.0035, netz=None):
    """Figur auf die Bordwand legen; auf beiden Seiten lesbar, nicht gespiegelt"""
    for sg in seiten:
        for P, F, m, l in t: s.platz(A(P) * mass, F, m % HELL, tc, zc, y + stufe * l, sg, netz, float(m >= HELL))


def quer(s, t, tq, y, z, mass, stufe=.003):
    """Figur auf eine nach vorn (zum Bug) weisende Fläche bei t = tq legen; von vorn gesehen liegt Steuerbord links"""
    for P, F, m, l in t:
        P = A(P) * mass; X = np.stack([np.full(len(P), tq - .004 - stufe * l), y - P[:, 0], z + P[:, 1]], 1); s.k.dazu(X, F, m % HELL, N=np.tile([-1.0, 0, 0], (len(P), 1)), UV=P, var=float(m >= HELL))


def turm(x, y, b, h, mat, lage=2):
    """Zinnenturm mit Tor, Fuß bei (x, y)"""
    z = b / 5; P = [(x - b / 2, y), (x + b / 2, y), (x + b / 2, y + h)]
    for i in range(4, 0, -1): P += [(x - b / 2 + z * i, y + h), (x - b / 2 + z * i, y + h - z * (.9 if i % 2 == 0 else 0))] if False else [(x - b / 2 + z * i, y + h - (z * .9 if i % 2 == 1 else 0)), (x - b / 2 + z * i, y + h - (z * .9 if i % 2 == 0 else 0))]
    P += [(x - b / 2, y + h)]; a = np.linspace(0, np.pi, 7); r = b * .22
    return [flaeche(A(P), mat, lage), flaeche(np.concatenate([[(x - r, y), (x + r, y)], np.stack([x + r * np.cos(a), y + h * .28 + r * np.sin(a)], 1)]), SCHRIFT, lage + 1)]


def meissen_schild(m=1.0):
    """In Gold ein roter Turm und ein schwarzer steigender Löwe"""
    t = schild(1.0, 1.2); t += setzen(loewe(), -.04, -.42, .84, spiegel=False, lage=1); t += turm(-.27, -.34, .28, .74, WAPPENROT); return setzen(t, m=m)


def pirna_schild(m=1.0):
    """In Gold ein grüner Baum zwischen zwei roten Löwen"""
    t = schild(1.0, 1.2); t += setzen(loewe(WAPPENROT), .02, -.36, .56, lage=1) + setzen(loewe(WAPPENROT), -.02, -.36, .56, spiegel=True, lage=1)
    t.append(strich([(0, -.44), (.01, -.1), (0, .18)], [.09, .06, .04], MAHAGONI, 2)); a = np.arange(14) * 2 * np.pi / 14; t.append(flaeche(np.stack([.27 * np.cos(a) * (1 + .12 * np.cos(5 * a)), .33 + .22 * np.sin(a) * (1 + .12 * np.cos(5 * a))], 1), WASSERPASS, 3))
    for x, y in ((-.13, .30), (.02, .42), (.14, .28), (-.03, .22)): t.append(kreis((x, y), .035, WAPPENGOLD, 4, 8))
    return setzen(t, m=m)


def pirna_feld():
    """Birnbaum zwischen zwei roten Löwen, seitlich Blüten und Blattwerk; Mitte unten im Ursprung, Halbmesser 1"""
    t = [flaeche([(-.24, .0), (.24, .0), (.17, .075), (.0, .10), (-.17, .075)], WASSERPASS, 3, 2), strich([(0, .03), (.012, .34), (0, .66)], [.075, .05, .035], WASSERPASS, 3)]
    for x, y, r in ((0, .72, .12), (-.17, .70, .11), (.17, .70, .11), (-.33, .64, .085), (.33, .64, .085)):              # Krone mit goldenen Birnen
        a = np.arange(16) * 2 * np.pi / 16; k = r * (1 + .16 * np.cos(5 * a + x * 9)); t.append(flaeche(np.stack([x + k * 1.15 * np.cos(a), y + k * .8 * np.sin(a)], 1), WASSERPASS, 3))
    for x, y in ((-.24, .655), (-.09, .70), (.05, .665), (.10, .735), (.23, .655)): t += [kreis((x, y), .030, WAPPENGOLD, 4, 9), kreis((x, y + .036), .015, WAPPENGOLD, 4, 6)]
    for sp in (False, True): t += setzen(loewe(WAPPENROT), .02 if not sp else -.02, .05, .63, spiegel=sp, lage=2)
    for x, y, w, l in ((.10, .40, 10, .34), (.12, .16, -4, .32), (.36, .36, 18, .26)):                                 # rote Blattfächer hinter den Löwen
        for B in blatt(x, y, w, l, 120, WAPPENROT + HELL, -3, 5): t += [B, (B[0] * [-1, 1], B[1][:, ::-1], *B[2:])]
    for sg in (1, -1):
        for x, y, r in ((.53, .45, .115), (.68, .27, .13), (.49, .20, .095), (.83, .10, .10), (.62, .07, .075)):          # Blüten: fünf Blätter um einen goldenen Stempel
            for w in np.arange(5) * 2 * np.pi / 5 + x * 7: t.append(kreis((sg * (x + r * .62 * np.cos(w)), y + r * .62 * np.sin(w)), r * .46, WAPPENROT, 1, 8))
            t.append(kreis((sg * x, y), r * .36, WAPPENGOLD, 2, 8))
        for p in ([(.40, .10), (.52, .14), (.60, .17)], [(.55, .33), (.60, .38), (.64, .41)], [(.70, .19), (.78, .24), (.80, .29)], [(.68, .05), (.80, .04), (.88, .05)], [(.38, .34), (.42, .30), (.47, .31)]): t.append(strich(A(p) * [sg, 1], [.02, .055, .01], WAPPENGOLD, 1))
    return t


def wehlen_schild(m=1.0):
    """In Blau ein goldenes Schiff mit Mast, darin eine stehende Figur"""
    t = schild(1.0, 1.2, BLAU, WEISS); t.append(flaeche([(-.38, -.10), (-.30, -.14), (.30, -.14), (.38, -.10), (.27, -.34), (-.27, -.34)], WAPPENGOLD, 2, 2)); t.append(strich([(.12, -.12), (.12, .2), (.12, .46)], [.035, .03, .02], WAPPENGOLD, 2))
    t += [flaeche([(-.02, .40), (.12, .44), (.12, .04), (-.10, .02)], WEISS, 3, 2), kreis((-.14, .26), .055, WEISS, 3, 10), strich([(-.14, .2), (-.15, .02), (-.16, -.12)], [.11, .13, .17], WAPPENROT, 3)]
    for k in range(3): t.append(strich([(-.40 + .06 * k, -.40 - .055 * k), (-.14, -.365 - .06 * k), (.1, -.405 - .055 * k), (.38 - .06 * k, -.37 - .06 * k)], [.012, .02, .02, .012], WEISS, 2))
    return setzen(t, m=m)


def spross(p, b, mat, lage=1):
    """Eingerollter Blattspross mit Nebenblättern; p = Mittellinie"""
    P = glatt(A(p, float), 5); d = norm(np.gradient(P, axis=0)); n = len(P); t = [strich(p, [b * .7, b, b * .8, b * .6, b * .25][:len(p)], mat, lage, 5)]
    for k in range(3, n - 4, 4):
        for sg in (1, -1): q = np.array([-d[k, 1], d[k, 0]]) * sg; t.append(strich([P[k], P[k] + q * b * 1.1 + d[k] * b * .7, P[k] + q * b * 1.5 + d[k] * b * 1.9], [b * .55, b * .6, b * .08], mat, lage, 3))
    return t


def wehlen_feld():
    """Blaues Schiff mit stehender Figur zwischen Lorbeerzweigen, außen Ranken; Mitte unten im Ursprung, Halbmesser 1"""
    t = [flaeche([(-.27, .345), (-.20, .315), (.0, .30), (.20, .315), (.27, .345), (.235, .22), (.17, .15), (-.17, .15), (-.235, .22)], BLAU, 2), strich([(-.24, .30), (0, .27), (.24, .30)], [.012, .016, .012], WEISS, 3)]
    t += [strich([(-.09, .30), (-.11, .50), (-.085, .66)], [.27, .24, .15], BLAU, 2), strich([(-.075, .31), (-.075, .48), (-.07, .62)], [.10, .12, .08], WAPPENROT + HELL, 3), kreis((-.075, .715), .058, WAPPENROT + HELL, 4), flaeche([(-.145, .74), (-.075, .80), (-.005, .74), (-.075, .755)], BLAU, 5)]
    t += [strich([(.05, .31), (.045, .60), (.04, .93)], [.022, .018, .012], BLAU, 1), flaeche([(.04, .93), (.19, .915), (.13, .895), (.19, .87), (.04, .885)], WAPPENROT + HELL, 1), strich([(.05, .84), (.19, .68), (.235, .48), (.22, .33)], [.010, .018, .018, .012], BLAU, 1), strich([(.05, .60), (.12, .52), (.21, .50)], [.008, .010, .008], BLAU, 1)]
    for k in range(3): t.append(strich([(-.26 + .05 * k, .105 - .045 * k), (-.10, .13 - .045 * k), (.06, .095 - .045 * k), (.26 - .05 * k, .12 - .045 * k)], [.012, .022, .022, .012], BLAU, 1))
    for sg in (1, -1):
        st = glatt([(.10, .02), (.30, .10), (.385, .28), (.40, .50), (.375, .68)], 6); t.append(strich(st[::4] * [sg, 1], [.02] * len(st[::4]), BLAU, 1)); d = norm(np.gradient(st, axis=0))
        for k in range(2, len(st), 2):                            # Lorbeerblätter paarweise am Zweig
            for q in (1, -1): r = np.array([-d[k, 1], d[k, 0]]) * q; e = st[k] + r * .075 + d[k] * .065; t.append(strich(A([st[k], (st[k] + e) / 2 + r * .012, e]) * [sg, 1], [.012, .052, .006], BLAU, 2, 3))
        for p in ([(.42, .04), (.58, .16), (.66, .36), (.60, .53), (.50, .50)], [(.46, .03), (.70, .10), (.84, .27), (.78, .40), (.70, .34)], [(.52, .02), (.76, .035), (.95, .09), (.93, .17), (.86, .15)]): t += [(P * [sg, 1], F if sg > 0 else F[:, ::-1], m, l) for P, F, m, l in spross(p, .058, BLAU)]
    return t


def meissen_feld():
    """Wappen mit rotem Turm und schwarzem Löwen auf Gold, beiderseits graue und rote Helmdecken; Mitte unten im Ursprung"""
    t = setzen(meissen_schild(), 0, .47, .62, lage=8)
    for sg in (1, -1):
        for x, y, w, l, o, m, lage in ((.34, .62, 48, .24, 150, WAPPENROT + HELL, 0), (.62, .36, 30, .24, 150, WAPPENROT + HELL, 0), (.80, .10, 25, .18, 150, WAPPENROT + HELL, 0), (.30, .64, -28, .46, 104, SCHATTEN, 3), (.56, .36, -38, .40, 110, SCHATTEN, 3), (.30, .34, -42, .40, 104, SCHATTEN, 6)):
            for B in blatt(x, y, w, l, o, m, lage, 5 if l < .3 else 7):
                P = B[0].copy(); P[:, 1] = np.maximum(P[:, 1], .02); t.append((P * [sg, 1], B[1] if sg > 0 else B[1][:, ::-1], *B[2:]))
    return t


def rathen_schild(m=1.0):
    """Dunkler Schild mit goldenem Felsentor"""
    t = schild(1.0, 1.2, SCHRIFT, WAPPENGOLD); a = np.linspace(-.3, np.pi + .3, 13); t.append(strich(np.stack([.27 * np.cos(a), .02 + .32 * np.sin(a)], 1), [.13] * 13, WAPPENGOLD, 2, 2)); t.append(strich([(-.36, -.30), (-.1, -.26), (.14, -.31), (.36, -.27)], [.03, .05, .05, .03], WASSERPASS, 2)); return setzen(t, m=m)


def leipzig_schild(m=1.0):
    """Gespalten von Gold: vorn der schwarze Löwe, hinten zwei blaue Pfähle"""
    t = schild(1.0, 1.2); t += setzen(loewe(), -.47, -.42, .92, lage=1)
    for x in (.09, .29): t.append(flaeche(A([(x, -.43 if x > .2 else -.56), (x + .11, -.33 if x > .2 else -.52), (x + .11, .565), (x, .565)]), BLAU, 2))
    return setzen(t, m=m)


def rankenzier(m=1.0, a=BLAU, b=SCHATTEN):
    """Blattranken beiderseits eines Schilds der Breite 1"""
    t = []
    for sg in (1, -1):
        for p, w, f in (([(.52, -.45), (.80, -.30), (1.02, -.02), (.96, .26), (.74, .28), (.70, .10)], [.04, .09, .10, .08, .06, .02], a), ([(.60, -.38), (.96, -.42), (1.30, -.30), (1.42, -.08), (1.26, .04), (1.16, -.08)], [.03, .08, .09, .07, .05, .02], b), ([(.55, .20), (.62, .44), (.52, .66), (.34, .70)], [.03, .08, .07, .02], a), ([(.98, .10), (1.16, .30), (1.12, .52)], [.03, .07, .01], b)): t.append(strich(A(p) * [sg, 1], w, f, 0))
    return setzen(t, m=m)
