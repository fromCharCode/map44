"""Bauplastik des Coselpalais: Stucktafeln, Fensterkronen, Giebelwappen, Rüstungen der Flügel, Kindergruppen der Torpfeiler, Wandbrunnen.

Abstandsfunktionen wie in figuren.py: Blick nach -z, +x liegt vom Betrachter aus links, die Wand liegt bei z = 0.
Tafeln und Kindergruppen sind 1 hoch, Fensterkronen und Wappen rechnen in Metern.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, rot_x, rot_y, rot_z, kasten, grat, maske
from figuren_alt import Gruppe
from figuren_nm import linie, spirale, blattwerk, R_, Kind, Frucht, Harnisch, _rundschild

PI = math.pi


def bogen(cx, cy, a, b, w0, w1, n=16):
    """Linienzug auf einer Ellipse, Winkel in Grad gegen die Waagerechte"""
    return [(cx + a * math.cos(math.radians(w)), cy + b * math.sin(math.radians(w))) for w in np.linspace(w0, w1, n)]


def glatt(P, n=6):
    """Linienzug mit Catmull-Rom-Kurven verfeinern"""
    P = np.array(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for u in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return out + [P[-1]]


def blatt(p, a, e, br, z, dick=.03, zack=5):
    """einzelnes gebuchtetes Akanthusblatt von a nach e, zur Spitze hin nach vorn gewölbt"""
    a, e = np.array(a, float), np.array(e, float)
    l = np.linalg.norm(e - a)
    t = (e - a) / l
    u = (p[:, 0] - a[0]) * t[0] + (p[:, 1] - a[1]) * t[1]
    v = -(p[:, 0] - a[0]) * t[1] + (p[:, 1] - a[1]) * t[0]
    k = np.clip(u / l, 0, 1)
    rand = br * np.sqrt(np.clip(k * (1 - k) * 4, 0, 1)) * (.78 + .22 * np.abs(np.sin(k * PI * zack)))
    return np.maximum(np.maximum(np.abs(v) - rand, np.maximum(-u, u - l)) * .7, np.abs(p[:, 2] - z + .10 * l * k * k - .5 * np.abs(v)) - dick)


def traube(p, P, r, seed, z=-.04, dick=1.0):
    """dichtes Blumen- oder Laubgehänge entlang des Linienzugs P: Blüten im Wechsel mit Blättern"""
    P = np.array(P, float)
    c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(4, int(c[-1] / (r * .52)))
    rng = np.random.default_rng(seed)
    d = np.full(len(p), 9.0)
    for i in range(n):
        s = c[-1] * (i + .5) / n
        x, y = np.interp(s, c, P[:, 0]), np.interp(s, c, P[:, 1])
        x, y = x + rng.uniform(-.55, .55) * r, y + rng.uniform(-.55, .55) * r
        g = r * rng.uniform(.58, .85)
        q = p - V3(x, y, z)
        h = np.hypot(q[:, 0], q[:, 1])
        a = np.arctan2(q[:, 1], q[:, 0]) + rng.uniform(0, 6)
        bl = np.maximum((h - g * (.89 + .11 * np.cos(a * 5))) * .75, np.abs(q[:, 2] + .25 * h) - g * .34 * dick)
        d = smin(d, smin(bl, np.linalg.norm(q + V3(0, 0, g * .35), axis=1) - g * .30, .006), .008)
    return d


def laub(p, P, l, b, seed, z=-.03, n=None, seiten=(1, -1)):
    """Blätter wechselnd zu beiden Seiten eines Rankenzugs, nach vorn geneigt und unterschiedlich lang"""
    P = np.array(P, float)
    c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = n or max(2, int(c[-1] / (l * .55)))
    rng = np.random.default_rng(seed)
    d = np.full(len(p), 9.0)
    for i in range(n):
        s = c[-1] * (i + .5) / n
        a = np.array([np.interp(s, c, P[:, 0]), np.interp(s, c, P[:, 1])])
        e = np.array([np.interp(min(c[-1], s + .02), c, P[:, 0]), np.interp(min(c[-1], s + .02), c, P[:, 1])]) - a
        w = math.atan2(e[1], e[0]) + seiten[i % len(seiten)] * rng.uniform(.55, 1.05)
        k = l * rng.uniform(.75, 1.2)
        d = smin(d, blatt(p, a, a + k * np.array([math.cos(w), math.sin(w)]), b * rng.uniform(.8, 1.15), z, .024, 4), .007)
    return d


# ---------------------------------------------------------------- Stucktafeln der Risalite
def _tafel_quer(s):
    """niedrige Tafel (1,39 breit): schräg liegende Muschelkartusche, unten Rollwerk, Ranken in den Ecken; s spiegelt"""
    def f(p):
        p = p * V3(s, 1, 1)
        q = rot_z(p - V3(.02, .46, 0), .28)
        d = np.maximum((np.hypot(q[:, 0] / .36, q[:, 1] / .19) - 1) * .19, np.abs(q[:, 2]) - .05 - .05 * np.clip(1 - np.hypot(q[:, 0] / .36, q[:, 1] / .19), 0, 1))
        # Muschelkrause über der Kartusche
        a = np.arctan2(q[:, 1] / .22, q[:, 0] / .40)
        o = np.hypot(q[:, 0] / .40, q[:, 1] / .22)
        kr = np.maximum(np.abs((o - 1.22) * .26) - .055, np.abs(q[:, 2] + .035) - .050 - .018 * np.cos(a * 19))
        d = smin(d, np.maximum(kr, -.10 - q[:, 1]) * .8, .01)
        d = smin(d, linie(p, [(.44, .22), (.24, .14), (.0, .13), (-.24, .24), (-.44, .50), (-.52, .72)], .050, .030, -.05), .015)
        d = smin(d, linie(p, spirale(.44, .32, .11, -1.6, 5.4), .034, .020, -.05), .012)
        d = smin(d, linie(p, spirale(-.44, .76, .10, 2.8, -5.2), .030, .018, -.05), .012)
        for A, E, b in (((.40, .62), (.62, .92), .085), ((.36, .70), (.34, .97), .07), ((.48, .52), (.67, .62), .06), ((-.50, .52), (-.67, .28), .08), ((-.40, .36), (-.60, .08), .075), ((-.22, .20), (-.36, .03), .05),
                        ((.30, .15), (.52, .03), .06), ((-.10, .80), (-.24, .97), .06), ((.52, .30), (.67, .16), .05)):
            d = smin(d, blatt(p, A, E, b, -.03, .024), .008)
        d = smin(d, laub(p, [(.50, .24), (.24, .12), (.0, .11), (-.26, .20), (-.48, .46), (-.56, .78)], .17, .045, 51), .008)
        d = smin(d, laub(p, [(-.34, .74), (-.08, .84), (.22, .80), (.50, .70)], .16, .042, 52, seiten=(1,)), .008)
        for P, sd in (([(.44, .72), (.56, .80), (.66, .74)], 53), ([(-.46, .20), (-.58, .16), (-.66, .24)], 54)):
            d = smin(d, traube(p, P, .050, sd, -.045), .008)
        return np.maximum(d, p[:, 2] - .02)
    return f


def _tafel_quer_mitte(p):
    """niedrige Mitteltafel: runder Spiegel im Kranz aus C-Schwüngen, seitlich Laub, oben Muschel"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = np.stack([np.abs(x), y, z], 1)
    r = np.hypot(x, y - .47)
    d = np.maximum(r - .27, np.abs(z) - .05 - .05 * np.clip(1 - r / .27, 0, 1))
    a = np.arctan2(y - .47, x)
    d = smin(d, np.maximum(np.abs(r - .315 - .012 * np.cos(a * 16)) - .032, np.abs(z + .05) - .040), .010)
    d = smin(d, blattwerk(p, (0, .80), .20, PI / 2, 7, -.04), .012)
    for P, r0, r1 in ((bogen(.0, .47, .41, .41, 60, -40), .034, .034), (spirale(.44, .20, .095, 2.2, -5), .030, .018), (spirale(.34, .84, .085, -1.0, 5), .028, .016), ([(.10, .07), (.26, .10), (.40, .10)], .034, .024)):
        d = smin(d, linie(m, P, r0, r1, -.045), .012)
    for A, E, b in (((.44, .42), (.64, .62), .08), ((.42, .58), (.60, .92), .085), ((.46, .30), (.66, .34), .06), ((.40, .14), (.62, .06), .07), ((.12, .92), (.28, .98), .04), ((.06, .12), (.0, .0), .05)):
        d = smin(d, blatt(m, A, E, b, -.03, .024), .008)
    d = smin(d, traube(m, [(.50, .52), (.56, .30), (.58, .14)], .050, 5, -.05), .008)
    d = smin(d, laub(m, bogen(.0, .47, .44, .44, 62, -44), .16, .042, 55, seiten=(-1,), n=6), .008)
    d = smin(d, laub(m, [(.08, .10), (.24, .12), (.44, .10)], .13, .036, 56), .008)
    return np.maximum(d, z - .02)


def _tafel_hoch(s):
    """hohe Tafel (quadratisch): zwei gekreuzte Rocailleschwünge mit Muschelfächern und Blumen"""
    def f(p):
        p = p * V3(s, 1, 1)
        d = linie(p, [(-.40, .95), (-.31, .88), (-.24, .80), (-.17, .70), (-.12, .60), (-.06, .51), (.02, .43), (.11, .35), (.20, .30), (.30, .26), (.40, .24)], .026, .034, -.055)
        d = smin(d, linie(p, [(.42, .92), (.32, .91), (.22, .86), (.15, .79), (.10, .70), (.08, .61), (.06, .52), (.01, .42), (-.06, .34), (-.16, .26), (-.26, .22)], .024, .032, -.06), .014)
        d = smin(d, linie(p, spirale(.40, .34, .10, -1.4, 5.2), .032, .018, -.055), .012)
        d = smin(d, linie(p, spirale(-.28, .32, .10, -1.6, -5.2), .032, .018, -.055), .012)
        d = smin(d, linie(p, spirale(.38, .82, .09, 1.6, -5.0), .028, .016, -.05), .012)
        for c, r, w, n in (((.03, .30), .30, 1.35, 9), ((-.16, .62), .26, 2.5, 7), ((.22, .52), .24, .35, 7)):
            a = np.arctan2(p[:, 1] - c[1], p[:, 0] - c[0]) - w
            R = np.hypot(p[:, 0] - c[0], p[:, 1] - c[1])
            a = np.arctan2(np.sin(a), np.cos(a))
            fa = np.maximum(np.maximum(R - r * (.86 + .14 * np.abs(np.cos(a * n * .9))), (np.abs(a) - .95) * R) * .75, np.abs(p[:, 2] + .035 + .16 * R) - .026 - .018 * np.abs(np.cos(a * n * .9)))
            d = smin(d, fa, .008)
        for A, E, b in (((-.34, .84), (-.47, .60), .06), ((-.30, .90), (-.12, .98), .05), ((-.30, .52), (-.48, .44), .05), ((.40, .66), (.48, .48), .045), ((.12, .84), (.20, .98), .045), ((-.20, .24), (-.02, .06), .07),
                        ((.12, .28), (.24, .06), .07), ((.40, .22), (.48, .06), .05), ((-.36, .24), (-.48, .30), .045), ((.0, .72), (-.06, .92), .05)):
            d = smin(d, blatt(p, A, E, b, -.03, .022), .008)
        d = smin(d, laub(p, [(-.42, .94), (-.24, .80), (-.12, .60), (.02, .44), (.20, .30), (.42, .24)], .17, .042, 57, n=13), .008)
        d = smin(d, laub(p, [(.44, .90), (.22, .86), (.10, .70), (.06, .52), (-.06, .34), (-.28, .22)], .16, .040, 58, n=12), .008)
        d = smin(d, laub(p, [(-.46, .92), (-.44, .64), (-.42, .40)], .12, .034, 59, n=6), .008)
        d = smin(d, laub(p, [(.46, .80), (.44, .60), (.46, .42)], .12, .034, 60, n=5), .008)
        d = smin(d, traube(p, [(-.22, .20), (-.32, .12), (-.44, .06)], .055, 8, -.05), .008)
        d = smin(d, traube(p, [(.26, .14), (.36, .09), (.46, .05)], .050, 9, -.05), .008)
        return np.maximum(d, p[:, 2] - .02)
    return f


def _tafel_hoch_mitte(p):
    """hohe Mitteltafel: blanker, leicht gewölbter Schild in breiter Muschelkrause, oben Palmette, Zweige in den Ecken"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = np.stack([np.abs(x), y, z], 1)
    a = np.arctan2(y - .50, x)
    r = np.hypot(x / 1.02, y - .50) * (1 + .055 * np.cos(4 * a) - .035 * np.sin(a))
    d = np.maximum(r - .265, np.abs(z) - .05 - .07 * np.clip(1 - (r / .265) ** 2, 0, 1))
    d = smin(d, np.maximum(np.abs(r - .30) - .024, np.abs(z + .055) - .035), .010)
    d = smin(d, np.maximum(np.abs(r - .375 - .014 * np.cos(a * 22)) - .055, np.abs(z + .02 - .25 * (r - .33)) - .045 - .012 * np.cos(a * 22)) * .8, .012)
    d = smin(d, blattwerk(p, (0, .82), .19, PI / 2, 7, -.05), .012)
    d = smin(d, blattwerk(p, (0, .15), .17, -PI / 2, 5, -.05), .012)
    for P, r0, r1 in ((spirale(.33, .84, .085, -2.4, 5.4), .030, .016), (spirale(.34, .17, .085, 2.4, -5.4), .030, .016)):
        d = smin(d, linie(m, P, r0, r1, -.05), .012)
    for A, E, b in (((.38, .78), (.48, .97), .05), ((.40, .24), (.48, .04), .05), ((.42, .60), (.49, .70), .035), ((.20, .92), (.32, .99), .035), ((.22, .08), (.34, .01), .035)):
        d = smin(d, blatt(m, A, E, b, -.03, .022), .008)
    return np.maximum(d, z - .02)


# ---------------------------------------------------------------- Fensterschmuck der Hoffront (Maße in Metern)
def _facher(p, y0, y1, bu, bo, z0, tief=.16):
    """geriefter Schlussstein, nach oben breiter, oben eingerollt"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    b = np.interp(y, [y0, y1], [bu, bo])
    t = z0 + tief * np.interp(y, [y0, y0 + .7 * (y1 - y0), y1], [.45, .75, 1.0])
    r = .014 * np.cos(np.clip(x / np.maximum(b, .01), -1, 1) * PI * 3)
    d = np.maximum(np.maximum(np.abs(x) - b, np.maximum(y0 - y, y - y1)) * .85, np.abs(z) - t - r)
    return smin(d, np.maximum(np.hypot(y - y1 + .035, z + t) - .045, np.abs(x) - b - .02), .01)


def _ovalkrone(art):
    """Krone eines Ovalfensters (Nullpunkt Fenstermitte, Faschenrand .80/.95): Schlussstein, Blumengehänge, oben Helm oder Blütenstrauß"""
    def f(p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        d = _facher(p, .86, 1.26, .10, .19, .06, .12)
        d = np.minimum(d, kasten(p, V3(0, 1.29, -.06), (.24, .022, .10), .01))
        d = smin(d, traube(m, bogen(0, 0, .84, 1.02, 80, 24 if art else 40), .095, 11 + art, -.07), .010)
        if art:                                          # Strauß zwischen gespreizten Palmblättern
            for w, l in ((.30, .52), (.62, .50), (.98, .40)):
                d = smin(d, blatt(m, (.05, 1.30), (.05 + l * math.cos(w), 1.32 + l * math.sin(w)), .075, -.06, .026, 7), .010)
            for q in ((0, 1.42), (.13, 1.50), (.02, 1.60), (.17, 1.66), (.07, 1.75)):
                g = m - V3(*q, -.10)
                h = np.hypot(g[:, 0], g[:, 1])
                a = np.arctan2(g[:, 1], g[:, 0])
                d = smin(d, np.maximum((h - .082 * (.85 + .15 * np.cos(5 * a))) * .8, np.abs(g[:, 2] + .3 * h) - .045), .010)
        else:                                            # Helm mit Federbusch, seitlich ein Lorbeerzweig
            c = p - V3(.0, 1.46, -.11)
            d = smin(d, np.maximum(ell(c, V3(0, 0, 0), V3(.145, .150, .12)), -.09 - c[:, 1]), .010)
            d = smin(d, np.maximum(np.abs(c[:, 1] + .02 + .35 * c[:, 0]) - .016, ell(c, V3(-.02, 0, 0), V3(.165, .16, .14))), .008)
            for i, (a, l) in enumerate(((1.9, .26), (1.5, .30), (1.1, .26), (2.4, .22))):
                e = V3(.02 + l * math.cos(a), .10 + l * math.sin(a), -.02)
                d = smin(d, kapsel(c, V3(.02, .10, -.01), e, .045, .065) - .010 * grat(c[:, 0] * 60 + c[:, 1] * 40 + i), .012)
            for A, E in (((.12, 1.33), (.44, 1.42)), ((.20, 1.34), (.40, 1.56)), ((.05, 1.32), (.34, 1.33)), ((-.10, 1.33), (-.32, 1.38))):
                d = smin(d, blatt(p, A, E, .055, -.05, .022, 5), .008)
        return np.maximum(d, z - .02)
    return f


def _mittelkrone(p):
    """Krone der Mittelachse bis unter das Bogengesims: Fensterschluss mit Anker, zwei Wappenschilde, Gehänge, Helm auf Voluten"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = np.stack([np.abs(x), y, z], 1)
    ax = m[:, 0]
    d = _facher(p, .84, 1.22, .10, .20, .06, .12)
    d = smin(d, traube(m, [(.24, 1.26), (.40, 1.14), (.55, 1.00), (.68, .78), (.74, .56)], .095, 21, -.07), .010)
    for w, l in ((.05, .44), (.35, .40), (.62, .30)):
        d = smin(d, blatt(m, (.42, 1.20), (.42 + l * math.cos(w), 1.20 + l * math.sin(w)), .065, -.05, .024, 6), .010)
    d = np.minimum(d, kapsel(p, V3(-.24, 1.31, -.10), V3(.24, 1.31, -.10), .028))                 # Ankerstock mit Ring
    d = np.minimum(d, np.maximum(np.abs(np.hypot(x, y - 1.42) - .060) - .016, np.abs(z + .10) - .018))
    # zwei geneigte Schilde mit Rollrand
    q = rot_z(m - V3(.235, 1.62, 0), .42)
    o = np.maximum(np.hypot(q[:, 0] / .185, q[:, 1] / .245), .9 * np.abs(q[:, 1]) / .20)
    d = smin(d, np.maximum((o - 1) * .185, np.abs(z) - .10 - .05 * np.clip(1 - o, 0, 1)), .012)
    d = smin(d, np.maximum(np.abs((o - .93) * .185) - .018, np.abs(z + .12) - .025), .006)
    st = np.arctan2(q[:, 1], q[:, 0])                                                             # Strahlen der Schildbilder
    d = np.minimum(d, np.maximum(o - .62, np.abs(z + .135) - .020 - .010 * np.cos(st * 9)))
    for cx, cy, r, w, u in ((.50, 1.46, .085, .5, 5.2), (.46, 1.78, .080, -.6, -5.0), (.30, 2.02, .095, -1.0, -5.4), (.14, 1.40, .055, 2.0, 5.0)):
        d = smin(d, linie(m, spirale(cx, cy, r, w, u), .034, .020, -.085), .012)
    d = smin(d, linie(m, [(.10, 1.84), (.17, 1.98), (.25, 2.10)], .060, .055, -.08), .02)
    # Helm mit Visier und Federn
    c = p - V3(0, 2.10, -.13)
    d = smin(d, ell(c, V3(0, .02, 0), V3(.140, .165, .13)), .014)
    d = smax(d, -np.maximum(np.maximum(np.abs(c[:, 0]) - .085 + .3 * (c[:, 1] + .02), np.abs(c[:, 1] + .045) - .055), c[:, 2] + .05), .008)
    d = smin(d, np.maximum(np.abs(c[:, 1] - .035) - .014, ell(c, V3(0, .02, -.01), V3(.155, .18, .15))), .006)
    for i, a in enumerate((.7, 1.15, 1.6, 2.05, 2.5)):
        e = V3(.17 * math.cos(a), .15 + .15 * math.sin(a), -.05)
        d = smin(d, kapsel(c, V3(.03 * math.cos(a), .15, -.02), e, .040, .058) - .009 * grat(c[:, 0] * 70 + c[:, 1] * 50 + i), .012)
    return np.maximum(d, z - .02)


def _bogenschmuck(p):
    """Schluss eines Rundbogenfensters (Nullpunkt Kämpfermitte, Faschenrand 1,075): geriefter Keil, Blattgehänge auf dem Bogen, Horn und Beile"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = np.stack([np.abs(x), y, z], 1)
    d = _facher(p, .86, 1.44, .12, .24, .08, .16)
    d = np.minimum(d, kasten(p, V3(0, 1.462, -.10), (.27, .022, .15), .01))
    P = np.array(bogen(0, 0, 1.13, 1.13, 74, 26, 22))
    for i, (a, b) in enumerate(zip(P[:-1:2], P[2::2])):                                             # Lorbeer in Lagen
        t = (b - a) / np.linalg.norm(b - a)
        n = np.array([-t[1], t[0]])
        for e in (-1, 1):
            d = smin(d, blatt(m, a, b + t * .06 + n * e * .062, .040, -.055, .024, 1), .006)
        d = smin(d, ell(m, V3(*(a + n * .02), -.075), V3(.026, .026, .026)), .006)
    # Waffen kreuzen sich hinter dem Keil: links vom Betrachter ein Horn, rechts Beil und Keule
    d = np.minimum(d, kapsel(p, V3(.20, 1.24, -.05), V3(.74, 1.38, -.05), .026, .060))
    h = p - V3(.80, 1.395, -.05)
    d = np.minimum(d, np.maximum(np.abs(np.hypot(h[:, 1], h[:, 2]) - .080 - .10 * np.clip(h[:, 0] + .06, 0, .1)) - .014, np.abs(h[:, 0]) - .055))
    d = np.minimum(d, kapsel(p, V3(.20, 1.36, -.045), V3(.70, 1.20, -.045), .022))
    d = np.minimum(d, kapsel(p, V3(-.20, 1.22, -.05), V3(-.88, 1.40, -.05), .022))
    d = np.minimum(d, kapsel(p, V3(-.20, 1.38, -.045), V3(-.72, 1.20, -.045), .024, .050))
    b = rot_z(p - V3(-.80, 1.38, -.05), .26)
    d = np.minimum(d, np.maximum(np.maximum(np.abs(b[:, 0]) - .035 - .22 * np.abs(b[:, 1]), np.abs(b[:, 1] - .04) - .115), np.abs(b[:, 2]) - .018))
    return np.maximum(d, z - .02)


def _fensterkranz(p):
    """kleiner Schluss mit Laub über den oberen Fenstern der Mitte (Nullpunkt auf der Fasche, Meter)"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = np.stack([np.abs(x), y, z], 1)
    d = _facher(p, -.10, .26, .07, .13, .04, .10)
    d = smin(d, traube(m, [(.15, .15), (.30, .13), (.46, .06), (.62, -.06)], .070, 31, -.055), .008)
    d = smin(d, blatt(m, (.10, .20), (.32, .30), .05, -.05, .022), .008)
    return np.maximum(d, z - .02)


def _wappen(p):
    """Giebelfeld in Metern (6,1 breit, 2,1 hoch): geteiltes Wappen im Rollwerk unter der Grafenkrone, beiderseits Helme und Fahnen"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = np.stack([np.abs(x), y, z], 1)
    ax = m[:, 0]
    # Schild: oben eingezogen, unten spitz
    b = np.interp(y, [.12, .22, .45, .80, 1.10, 1.32, 1.42], [.0, .28, .52, .55, .46, .50, .36])
    d = np.maximum(np.maximum(ax - b, np.maximum(.12 - y, y - 1.42)) * .75, np.abs(z) - .13 - .05 * np.clip(1 - ax / .55, 0, 1))
    rand = np.abs(np.maximum(ax - b, np.maximum(.12 - y, y - 1.40)) * .8) - .035
    d = smin(d, np.maximum(rand, np.abs(z + .15) - .05), .012)
    d = np.minimum(d, np.maximum(np.maximum(ax - .014, np.abs(y - .80) - .56), np.abs(z + .19) - .03))
    # Bilder: links vom Betrachter ein steigender Löwe, rechts ein Adler
    q = p - V3(.27, .76, -.17)
    l = linie(q, glatt([(.10, -.26), (.05, -.12), (.0, .04), (-.02, .16)]), .085, .095)                       # Rumpf
    l = smin(l, ell(q, V3(-.02, .20, -.01), V3(.120, .130, .06)) - .012 * grat(q[:, 0] * 38 + q[:, 1] * 24), .02)  # Mähne
    l = smin(l, ell(q, V3(-.06, .36, -.02), V3(.075, .070, .05)), .02)
    l = smin(l, kapsel(q, V3(-.09, .36, -.02), V3(-.155, .335, -.02), .036, .028), .015)
    for P in ([(-.06, .16), (-.15, .17), (-.20, .27)], [(-.05, .06), (-.15, .03), (-.21, .09)], [(.08, -.22), (-.03, -.29), (-.09, -.42), (-.16, -.43)], [(.12, -.24), (.14, -.36), (.09, -.50), (.02, -.51)]):
        l = smin(l, linie(q, glatt(P), .044, .028), .015)
    l = smin(l, linie(q, glatt([(.14, -.26), (.22, -.14), (.17, .02), (.21, .18), (.15, .28)]), .018, .030), .01)
    d = smin(d, np.maximum(l, np.abs(q[:, 2]) - .050), .006)
    q = p - V3(-.27, .78, -.17)
    k = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1)
    e = ell(q, V3(0, -.04, 0), V3(.080, .20, .05)) - .006 * np.sin(q[:, 1] * 70)
    e = smin(e, linie(q, glatt([(0, .10), (.01, .22), (-.04, .30), (-.10, .27)]), .042, .020), .015)
    for i in range(6):                                                                                       # Schwungfedern
        w = 1.15 - .36 * i
        e = smin(e, blatt(k, (.05, .10 - .02 * i), (.05 + .25 * math.cos(w), .10 - .02 * i + (.30 - .01 * i) * math.sin(w)), .036, 0, .030, 1), .006)
    for w in (-2.1, -1.57, -1.04):
        e = smin(e, blatt(q, (0, -.18), (.28 * math.cos(w), -.18 + .28 * math.sin(w)), .050, 0, .030, 2), .008)
    e = smin(e, linie(k, [(.04, -.16), (.13, -.24), (.17, -.34)], .026, .018), .01)
    d = smin(d, np.maximum(e, np.abs(q[:, 2]) - .050), .006)
    # Rollwerk: hohe S-Schwünge zu beiden Seiten, unten Muschel, oben Polster und Krone
    S = [(.70, 1.24), (.60, 1.36), (.72, 1.45), (.82, 1.32), (.78, 1.10), (.66, .92), (.70, .68), (.80, .48), (.70, .26), (.50, .18), (.32, .10)]
    d = smin(d, linie(m, glatt(S), .058, .068, -.11), .02)
    for c, r, w, u in (((.62, 1.30), .10, .4, 5.0), ((.62, .36), .12, -.6, -5.2)):
        d = smin(d, linie(m, spirale(*c, r, w, u), .045, .026, -.13), .015)
    d = smin(d, blattwerk(p, (0, .16), .24, -PI / 2, 7, -.11), .015)
    d = smin(d, blatt(m, (.70, .60), (.92, .84), .075, -.06, .028), .01)
    d = smin(d, linie(m, [(.44, 1.44), (.26, 1.54), (.10, 1.50)], .060, .070, -.11), .02)
    d = smin(d, ell(p, V3(0, 1.56, -.14), V3(.16, .12, .12)) - .008 * grat(x * 40), .02)
    r = np.hypot(x, (z + .10) * 1.2)
    d = np.minimum(d, np.maximum(np.abs(r - .20 - .22 * np.clip(y - 1.74, 0, .3)) - .024, np.abs(y - 1.735) - .045))
    for i in range(-2, 3):
        c = V3(i * .115, 1.95 - .012 * i * i, -.21 + .025 * i * i)
        d = np.minimum(d, np.minimum(kapsel(p, V3(i * .09, 1.76, -.20 + .02 * i * i), c, .030, .016), np.linalg.norm(p - c, axis=1) - .036))
    # Helm mit Straußenfedern, davor Panzerhandschuh
    c = m - V3(1.14, .44, -.13)
    c = rot_z(c, -.3)
    h = np.maximum(ell(c, V3(0, 0, 0), V3(.235, .205, .15)), -.12 - c[:, 1])
    h = smin(h, np.maximum(np.abs(c[:, 1] + .02 - .3 * c[:, 0]) - .022, ell(c, V3(0, 0, 0), V3(.265, .23, .18))), .01)
    d = smin(d, h, .012)
    for i, (A, E) in enumerate((((1.06, .60), (1.30, .98)), ((1.02, .62), (1.12, 1.08)), ((.98, .60), (.96, .92)), ((1.10, .60), (1.48, .92)), ((1.12, .58), (1.60, .80)))):
        d = smin(d, blatt(m, A, E, .070, -.10, .036, 6), .012)
    d = smin(d, linie(m, [(.95, .62), (.86, .44), (.90, .22), (1.02, .12)], .060, .050, -.12) - .008 * np.sin(y * 70), .012)
    d = smin(d, np.maximum(np.abs(np.hypot(ax - 1.18, y - .16) - .10) - .042, np.abs(z + .10) - .07), .012)
    # Fahnen und Lanzen, schräg nach außen
    for A, E in (((1.20, .34), (2.18, .84)), ((1.20, .22), (2.42, .50)), ((1.20, .12), (2.30, .06))):
        a, e = np.array(A), np.array(E)
        d = np.minimum(d, kapsel(m, V3(*A, -.06), V3(*E, -.06), .024))
        t = (e - a) / np.linalg.norm(e - a)
        d = np.minimum(d, blatt(m, e, e + t * .24, .055, -.06, .022, 1))
    T = [(1.36, .62), (1.62, .40), (1.90, .30), (2.02, .56)]
    u = (ax - 1.30) / .74
    ob, un = .40 + .52 * u, .30 - .16 * np.sin(np.clip(u, 0, 1) * PI) - .02 * np.sin(u * 14)
    tu = np.maximum(np.maximum(y - ob, un - y), np.maximum(1.30 - ax, ax - 2.04 + .10 * np.sin(y * 9)))
    d = smin(d, np.maximum(tu * .6, np.abs(z + .05) - .040 - .028 * grat(26 * ax - 22 * y)), .012)
    d = smin(d, ell(m, V3(2.02, .62, -.09), V3(.038, .085, .035)), .008)
    b = m - V3(2.16, .10, -.07)
    d = np.minimum(d, np.maximum(np.maximum(np.abs(b[:, 0]) - .035 - .20 * np.abs(b[:, 1]), np.abs(b[:, 1]) - .13), np.abs(b[:, 2]) - .022))
    return np.maximum(np.maximum(d, z - .02), -y)


def _palmzweig(p):
    """Zweige im Bogenfeld der Flügelgiebel (Meter, 1,9 breit): gebundene Palmblätter, nach außen fallend"""
    m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
    d = ell(p, V3(0, .16, -.06), V3(.075, .11, .06))
    for w, l, b in ((1.45, .52, .070), (1.05, .60, .075), (.66, .76, .080), (.36, .92, .080), (.10, .84, .070), (-.12, .58, .055)):
        P = np.array([(.03 + l * t * math.cos(w), .14 + l * t * math.sin(w) - .30 * (l * t) ** 2) for t in (0, .5, 1)])
        d = smin(d, blatt(m, P[0], P[1] + (P[1] - P[0]) * .25, b, -.045, .026, 4), .010)
        d = smin(d, blatt(m, P[1] - (P[1] - P[0]) * .35, P[2], b * .85, -.040, .024, 4), .010)
    return np.maximum(d, p[:, 2] - .02)


def _bluetenkart(p):
    """Kartusche über dem Mittelfenster der Flügel (Meter, 1,15 breit): Muschelschild im Rollwerk mit Blütenranken"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = np.stack([np.abs(x), y, z], 1)
    o = np.hypot(x / .20, (y - .30) / .17)
    d = np.maximum((o - 1) * .17, np.abs(z) - .06 - .05 * np.clip(1 - o, 0, 1))
    d = smin(d, np.maximum(np.abs((o - 1.14) * .17) - .030, np.abs(z + .06) - .045), .010)
    for c, r, w, u in (((.27, .44), .075, .4, 5.2), ((.25, .15), .070, -.5, -5.2)):
        d = smin(d, linie(m, spirale(*c, r, w, u), .032, .018, -.055), .012)
    d = smin(d, blattwerk(p, (0, .46), .16, PI / 2, 7, -.06), .012)
    d = smin(d, laub(m, [(.28, .30), (.42, .26), (.56, .14)], .16, .040, 71), .008)
    d = smin(d, traube(m, [(.30, .32), (.42, .27), (.54, .16)], .060, 72, -.05), .008)
    return np.maximum(d, z - .02)


# ---------------------------------------------------------------- Rüstungen der Flügelgiebel
def _loewenpranken(p):
    """liegendes Fell mit Pranken und Rollen seitlich der Rüstungen"""
    m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
    d = kapsel(m, V3(.40, .10, .02), V3(.72, .07, -.02), .085, .060) - .008 * grat(m[:, 0] * 55)
    d = smin(d, kapsel(m, V3(.72, .07, -.02), V3(.76, .22, .0), .055, .050), .03)
    for i in range(3):
        d = smin(d, kapsel(m, V3(.76, .24, -.04 + .04 * i), V3(.70, .31, -.06 + .05 * i), .026, .020), .012)
    return smin(d, ell(m, V3(.56, .16, .04), V3(.13, .10, .09)) - .007 * grat(m[:, 0] * 40 + m[:, 1] * 30), .03)


def _helm_liegend(p):
    """großer Helm mit offenem Visier und Federbusch, liegt neben dem Kind (Nullpunkt Boden)"""
    q = rot_x(p - V3(0, .20, 0), -.35)
    d = ell(q, V3(0, 0, .02), V3(.165, .185, .19))
    d = smax(d, -ell(q, V3(0, -.06, -.13), V3(.115, .125, .15)), .012)
    d = smin(d, np.maximum(np.abs(np.hypot(q[:, 0] / 1.0, (q[:, 1] + .05) / 1.1) - .135) - .014, np.abs(q[:, 2] + .11) - .030), .008)
    d = smin(d, np.maximum(np.abs(q[:, 1] - .085 + .3 * q[:, 2]) - .014, ell(q, V3(0, 0, -.01), V3(.185, .20, .21))), .006)
    for i in range(6):
        a = -.9 + .36 * i
        e = V3(.20 * math.sin(a), .24 + .035 * math.cos(3 * a), .02 + .05 * math.sin(i * 2.1))
        d = smin(d, kapsel(q, V3(.05 * math.sin(a), .155, .05), e, .040, .056) - .008 * grat(q[:, 0] * 70 + q[:, 1] * 40 + i), .012)
    return np.maximum(d, -p[:, 1])


def _koecher(p):
    """Bündel oder Köcher auf der Schulter: gerieftes Rohr mit Wulst und Pfeilen (entlang +y, Fuß im Nullpunkt)"""
    r, a = np.hypot(p[:, 0], p[:, 2]), np.arctan2(p[:, 0], p[:, 2])
    y = p[:, 1]
    d = np.maximum(r - .056 - .012 * y - .006 * np.cos(a * 12), np.abs(y - .24) - .24)
    d = np.minimum(d, np.maximum(np.hypot(r - .070, y - .42) - .022, -1))
    return np.minimum(d, np.maximum(r - .060 - .016 * np.cos(a * 7), np.abs(y - .55) - .09))


def _laterne(p):
    """Prunklaterne, die zwei Kinder halten: Fuß, durchbrochener Korb, Kuppel mit Knauf"""
    r, a, y = np.hypot(p[:, 0], p[:, 2]), np.arctan2(p[:, 0], p[:, 2]), p[:, 1]
    k = np.interp(y, [0, .05, .09, .13, .17, .19, .40, .42, .45, .50, .54, .58, .62, .66], [.03, .035, .025, .060, .085, .100, .105, .118, .118, .085, .055, .028, .036, .0])
    d = np.maximum((r - k) * .75, np.abs(y - .33) - .33)
    return smax(d, -np.maximum(np.maximum(.080 - r, np.abs(y - .295) - .072), .30 - np.abs(np.cos(a * 3))), .006)


def _trommel(p):
    r, y = np.hypot(p[:, 0], p[:, 2]), p[:, 1]
    d = np.maximum(r - .150 + .004 * np.cos(np.arctan2(p[:, 0], p[:, 2]) * 12), np.abs(y - .13) - .115)
    return np.minimum(d, np.maximum(r - .164, np.abs(np.abs(y - .13) - .100) - .018))


def _sockelfels(p):
    return np.maximum(ell(p, V3(0, -.02, 0), V3(.40, .10, .26)) - .010 * np.sin(p[:, 0] * 31) * np.sin(p[:, 2] * 27), -p[:, 1])


T_ = lambda f, h, b, t=None: R_((-b, -.02, -(t or b)), (b, h, t or b), f)
HELM, KOECHER, LAT, TROM, FELS = T_(_helm_liegend, .60, .32), T_(_koecher, .68, .12), T_(_laterne, .70, .14), T_(_trommel, .29, .19), T_(_sockelfels, .12, .44, .30)


class Schraeg:
    """Beiwerk in beliebiger Lage: Fußpunkt o, Achse nach e"""

    def __init__(self, f, o, e, s=1.0):
        self.f, self.o, self.s = f, V3(*o), s
        y = V3(*e) - self.o
        y = y / np.linalg.norm(y)
        x = np.cross(y, V3(0, 0, 1.0) if abs(y[2]) < .8 else V3(1.0, 0, 0))
        x = x / np.linalg.norm(x)
        self.M = np.stack([x, y, np.cross(x, y)])
        E = np.array([[(f.lo, f.hi)[i >> k & 1][k] for k in range(3)] for i in range(8)]) * s @ self.M + self.o
        self.lo, self.hi = E.min(0), E.max(0)

    def __call__(self, p):
        return self.f((p - self.o) @ self.M.T / self.s) * self.s


def _prunkvase(p):
    """Vase mit Buckelfuß, zwei Henkeln, Gehänge und Blumenstrauß; Höhe 1"""
    r, a, y = np.hypot(p[:, 0], p[:, 2]), np.arctan2(p[:, 0], -p[:, 2]), p[:, 1]
    k = np.interp(y, [0, .035, .07, .13, .17, .20, .27, .38, .48, .54, .575, .60, .66, .70], [.105, .105, .062, .050, .062, .085, .160, .200, .205, .180, .135, .105, .100, .135])
    d = np.maximum((r - k - .010 * np.abs(np.cos(a * 9)) * (y < .33)) * .75, np.maximum(-y, y - .70))
    m = np.stack([np.abs(p[:, 0]), y, p[:, 2]], 1)
    d = smin(d, linie(m, glatt([(.185, .40), (.25, .42), (.285, .50), (.25, .565), (.205, .53)]), .020, .024), .012)
    for i in range(5):                                             # Gehänge um den Bauch
        w = 2 * PI * i / 5 + .3
        for j in range(5):
            v = w + (j - 2) * .25
            q = V3(math.sin(v) * .205, .53 - .055 * math.cos((j - 2) * .75), -math.cos(v) * .205)
            d = smin(d, np.linalg.norm(p - q, axis=1) - .030 + .006 * np.cos(p[:, 0] * 160) * np.cos(y * 150), .010)
    rng = np.random.default_rng(77)
    for i in range(26):                                            # Strauß
        w, e = rng.uniform(0, 6.283), rng.uniform(-.15, 1.45)
        c = V3(math.cos(w) * math.cos(e) * .135, .78 + .165 * math.sin(e), math.sin(w) * math.cos(e) * .135)
        q = p - c
        n = (c - V3(0, .74, 0)) / np.linalg.norm(c - V3(0, .74, 0))
        h = q @ n
        rr = np.sqrt(np.maximum(0, (q ** 2).sum(1) - h * h))
        d = smin(d, smax(np.abs(h + .45 * rr) - .013, rr - .048 - .006 * np.cos(np.arctan2(q @ np.cross(n, V3(.3, .1, 1)), q @ np.cross(np.cross(n, V3(.3, .1, 1)), n)) * 5), .006), .012)
    return smin(d, ell(p, V3(0, .77, 0), V3(.115, .13, .115)), .015)


HOCKE = lambda s=1: ((V3(.105, .235, -.150), V3(.080, .050, -.075)), (V3(-.105, .200, -.150), V3(-.050, .045, -.060)))
K = lambda *a, **k: Kind(*a, platte=False, **k)


def _spiegel(G):
    """dieselbe Gruppe seitenverkehrt"""
    h = R_(G.lo * V3(1, 1, 1), G.hi, None)
    h.lo, h.hi = V3(-G.hi[0], G.lo[1], G.lo[2]), V3(-G.lo[0], G.hi[1], G.hi[2])
    h.f = lambda p: G(p * V3(-1, 1, 1))
    return h


# zwei Kinder heben gemeinsam eine Laterne: das eine steht, das andere kniet
LATERNE = Gruppe([(K(201, 1, armr=(V3(.185, .56, -.06), V3(.215, .620, -.150)), arml=(V3(-.120, .52, -.10), V3(.080, .500, -.190)), neig=.12, dreh=-.55), (-.085, .035, .02), .10, .92),
                  (K(202, -1, armr=(V3(.150, .62, -.04), V3(.080, .790, -.06)), arml=(V3(-.150, .66, -.05), V3(-.075, .800, -.08)), neig=-.10, dreh=.6, beine=HOCKE()), (.255, .0, .06), .5, .74),
                  (LAT, (.115, .455, -.135), .3, .80), (FELS, (.06, .02, .0), 0, .95)], platte=(.40, .035, .24))
# stehend mit Köcher auf der Schulter, daneben der Helm
KOECHERKIND = Gruppe([(K(203, 1, armr=(V3(.150, .56, -.09), V3(.190, .690, -.120)), arml=(V3(-.130, .60, -.10), V3(.090, .640, -.170)), neig=.18, dreh=.35), (.12, .035, .02), -.10, .95),
                      (Schraeg(KOECHER, (.215, .53, -.06), (.36, .92, -.02)), (0, 0, 0), 0, 1), (HELM, (-.165, .03, -.02), .35, 1.0), (FELS, (0, .02, 0), 0, .95)], platte=(.40, .035, .24))
# sitzend, untersucht den Helm
HELMKIND = Gruppe([(K(204, 1, armr=(V3(.160, .50, -.09), V3(.090, .400, -.200)), arml=(V3(-.140, .49, -.11), V3(-.200, .420, -.220)), neig=.34, dreh=-.35, beine=HOCKE()), (.10, -.035, .06), -.15, .98),
                   (HELM, (-.18, .03, -.05), .45, 1.05), (FELS, (0, .02, 0), 0, .95)], platte=(.40, .035, .24))
# stehend, stemmt ein Rutenbündel gegen die Schulter, Helm am Boden
BUENDELKIND = Gruppe([(K(205, -1, armr=(V3(.165, .62, -.02), V3(.120, .770, -.07)), arml=(V3(-.150, .60, -.06), V3(-.045, .690, -.140)), neig=.05, dreh=-.45, umhang=True), (-.09, .035, .02), .15, .93),
                      (Schraeg(KOECHER, (.145, .40, -.06), (-.045, 1.05, .0), 1.25), (0, 0, 0), 0, 1), (HELM, (.18, .03, -.02), -.35, .95), (FELS, (0, .02, 0), 0, .95)], platte=(.40, .035, .24))
# mit Fackel über der Trommel, an der ein kleineres Kind lehnt
FACKELKIND = Gruppe([(K(206, 1, armr=(V3(.175, .60, -.03), V3(.215, .750, -.09)), arml=(V3(-.170, .52, -.02), V3(-.130, .400, -.120)), neig=.05, dreh=.45), (.04, .035, .03), -.1, .95),
                     (Schraeg(T_(lambda p: np.minimum(np.maximum(np.hypot(p[:, 0], p[:, 2]) - .018 - .03 * p[:, 1], np.abs(p[:, 1] - .22) - .22), ell(p, V3(0, .50, 0), V3(.045, .085, .045)) - .010 * np.sin(p[:, 1] * 60)), .62, .08), (.235, .62, -.07), (.29, 1.1, -.03), .72), (0, 0, 0), 0, 1),
                     (TROM, (-.20, .03, -.03), 0, 1.0), (K(207, -1, armr=(V3(.14, .52, -.10), V3(.03, .47, -.17)), arml=(V3(-.16, .55, -.06), V3(-.10, .60, -.16)), neig=.2, dreh=-.4, beine=HOCKE()), (.29, -.02, .02), .5, .66),
                     (FELS, (.02, .02, 0), 0, 1.0)], platte=(.42, .035, .24))
# Dachputten: zwei Kinder mit Blumengehänge
_GEH = R_((-.36, .30, -.26), (.36, .70, -.06), lambda p: traube(p, [(-.30, .60), (-.16, .46), (.0, .42), (.16, .46), (.30, .60)], .060, 41, -.17, 1.5))
DACH = Gruppe([(K(208, 1, armr=(V3(.170, .53, -.05), V3(.150, .400, -.120)), arml=(V3(-.150, .57, -.08), V3(-.120, .540, -.190)), neig=.05, dreh=-.5, umhang=True), (.22, .035, .0), -.1, .95),
               (K(209, -1, armr=(V3(.155, .58, -.07), V3(.110, .560, -.180)), arml=(V3(-.180, .56, -.02), V3(-.260, .500, -.09)), neig=.0, dreh=.45, umhang=True), (-.22, .035, .0), .1, .93), (_GEH, (0, .06, .02), 0, 1)], platte=(.40, .035, .20))
RUEST = Gruppe([(Harnisch(211, 1), (.235, -.10, .0), -.22, 1.02), (Harnisch(212, -1), (-.235, -.11, .0), .22, 1.02), (R_((-.84, -.02, -.20), (.84, .40, .20), _loewenpranken), (0, .02, .02), 0, 1)], platte=(.80, .05, .24))


# ---------------------------------------------------------------- Wandbrunnen
def _fischmuschel(p):
    """Brunnenstock in Metern (Nullpunkt Unterkante der Schale): geriefte Muschelschale auf Rocaillefuß, Volutenpaar, darüber der Delphin mit aufgerichtetem Schwanz"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = np.stack([np.abs(x), y, z], 1)
    a = np.arctan2(x, -z)
    r = np.hypot(x / 1.35, z)
    k = np.interp(y, [.0, .10, .24, .32, .36], [.10, .26, .42, .47, .455])
    w = .022 * np.cos(a * 11)
    d = np.maximum(np.maximum((r - k - w) * .7, np.abs(y - .18) - .18), -np.maximum((r - k + .05 - w) * .7, .28 - y))
    d = smin(d, np.maximum((r - np.interp(y, [-.95, -.7, -.4, .0, .05], [.34, .20, .15, .20, .16]) - .045 * np.sin(a * 5 + y * 9) * np.cos(y * 7)) * .6, np.maximum(y - .06, -.95 - y)), .03)
    for P, r0, r1 in ((glatt([(.12, -.02), (.32, -.16), (.36, -.38), (.22, -.62), (.30, -.84), (.50, -.92)]), .050, .060), (spirale(.24, .58, .15, -1.2, 5.6), .055, .030), ([(.34, .40), (.44, .46), (.36, .60)], .05, .04)):
        d = smin(d, linie(m, P, r0, r1, -.10), .02)
    d = smin(d, blattwerk(p, (0, .40), .36, PI / 2, 7, -.10), .02)
    for A, E, b in (((.20, -.10), (.44, -.34), .10), ((.10, -.10), (.16, -.42), .10), ((.30, -.30), (.52, -.60), .09), ((.16, -.50), (.30, -.92), .11), ((.34, -.66), (.64, -.90), .09), ((.0, -.30), (.02, -.80), .10)):
        d = smin(d, blatt(m, A, E, b, -.17, .035, 5), .02)                                                 # Rocaille am Fuß
    for A, E in (((.46, .30), (.68, .70)), ((.50, .28), (.78, .56)), ((.42, .34), (.56, .84))):                # Schilf
        d = smin(d, blatt(m, A, E, .05, -.05, .022, 1), .01)
    # Delphin: Maul vorn, Leib steigt in einer Schleife auf, Schwanzflosse als Fächer
    F = [V3(.0, .88, -.36), V3(.02, .98, -.22), V3(.06, 1.14, -.14), V3(.05, 1.34, -.13), V3(-.03, 1.52, -.14), V3(-.01, 1.72, -.13)]
    R = [.135, .185, .160, .120, .078, .038]
    for A, B, r0, r1 in zip(F, F[1:], R, R[1:]):
        d = smin(d, kapsel(p, A, B, r0, r1) - .004 * np.sin(y * 85) * np.sin(x * 85), .03)
    d = smax(d, -np.maximum(np.abs(y - .84 + .12 * np.abs(x)) - .020, np.maximum(z + .33, np.abs(x) - .10)), .008)
    for q in (-1, 1):
        d = smin(d, ell(p, V3(q * .075, .965, -.375), V3(.030, .026, .026)), .010)
    d = smin(d, blattwerk(p, (-.01, 1.70), .24, PI / 2, 5, -.13), .02)
    return np.maximum(d, z - .02)


BRUNNEN = Gruppe([(R_((-.82, -1.0, -.68), (.82, 1.98, .02), _fischmuschel), (0, 0, 0), 0, 1),
                  (K(214, 1, armr=(V3(.150, .56, -.07), V3(.050, .660, -.130)), arml=(V3(-.120, .62, -.08), V3(-.180, .800, -.08)), neig=.15, dreh=-.45), (.36, .55, -.16), -.25, 1.05),
                  (K(215, -1, armr=(V3(.145, .56, -.08), V3(.200, .500, -.160)), arml=(V3(-.160, .52, -.08), V3(-.060, .430, -.180)), neig=.25, dreh=.40, beine=((V3(.085, .235, -.120), V3(.075, .035, -.090)), (V3(-.110, .225, -.120), V3(-.125, .030, -.090)))), (-.38, .42, -.18), .35, 1.02)],
                 platte=(.02, .02, .02))

FIG = {
    'co_quer_l': R_((-.72, -.01, -.16), (.72, 1.01, .04), _tafel_quer(1)), 'co_quer_r': R_((-.72, -.01, -.16), (.72, 1.01, .04), _tafel_quer(-1)), 'co_quer_m': R_((-.72, -.01, -.16), (.72, 1.01, .04), _tafel_quer_mitte),
    'co_hoch_l': R_((-.52, -.01, -.16), (.52, 1.01, .04), _tafel_hoch(1)), 'co_hoch_r': R_((-.52, -.01, -.16), (.52, 1.01, .04), _tafel_hoch(-1)), 'co_hoch_m': R_((-.52, -.01, -.20), (.52, 1.01, .04), _tafel_hoch_mitte),
    'co_oval_helm': R_((-.98, .28, -.32), (.98, 1.98, .04), _ovalkrone(0)), 'co_oval_bluete': R_((-.98, .28, -.32), (.98, 1.98, .04), _ovalkrone(1)),
    'co_mitte': R_((-.96, .40, -.36), (.96, 2.58, .04), _mittelkrone), 'co_bogen': R_((-1.30, .38, -.34), (1.30, 1.62, .04), _bogenschmuck), 'co_kranz': R_((-.76, -.18, -.22), (.76, .40, .04), _fensterkranz),
    'co_wappen': R_((-2.75, -.01, -.42), (2.75, 2.06, .05), _wappen), 'co_palmzweig': R_((-1.0, -.12, -.20), (1.0, .76, .04), _palmzweig),
    'co_bluetenkart': R_((-.70, -.02, -.20), (.70, .66, .04), _bluetenkart), 'co_ruestung': RUEST, 'co_laterne': LATERNE, 'co_laterne_r': _spiegel(LATERNE), 'co_koecher': KOECHERKIND, 'co_koecher_r': _spiegel(KOECHERKIND), 'co_helmkind': HELMKIND, 'co_buendel': BUENDELKIND,
    'co_fackel': FACKELKIND, 'co_fackel_r': _spiegel(FACKELKIND), 'co_vase': R_((-.34, -.01, -.27), (.34, 1.01, .27), _prunkvase), 'co_dach': DACH, 'co_dach_r': _spiegel(DACH), 'co_brunnen': BRUNNEN,
}
