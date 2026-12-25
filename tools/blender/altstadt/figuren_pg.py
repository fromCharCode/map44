"""Bauplastik des Palais im Großen Garten: Fruchtschnüre, dreiteilige Gehänge, Köpfe mit Tüchern über den Bogenfenstern, Büsten vor
drapierten Rundnischen, Giebelreliefs, Blüten des Firstgitters, Zapfen der Flügeldächer.

Abstandsfunktionen wie in figuren.py: Blick nach -z, +x liegt vom Betrachter aus links, die Wand liegt bei z = 0. Alle Maße in Metern,
abgegriffen aus der entzerrten Südwestfront und dem frontalen Foto der Hauptfront. Kindergruppen tragen Lendentücher.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, rot_x, rot_y, rot_z, kasten, grat
from figuren_alt import kopf_, Heiliger, Akt, Liegend, Trophaee
from figuren_nm import linie, spirale, blattwerk, R_, Kind, Frucht
from figuren_co import glatt, blatt, traube, laub
from figuren_ku import _teil, _tuch
from figuren_ta import _schleife

PI = math.pi
_m = lambda p: np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
LEER = lambda p: np.full(len(p), 9.0)


def _mit(f, n):
    """Dreieckszahl des Zierteils festlegen: die Reliefs haben echte Maße, ihr Maßstab sagt nichts über die Größe"""
    f.tris = n
    return f


# ---------------------------------------------------------------- Gehänge
def _schnur(l, seed):
    """senkrechte Frucht- und Blattschnur zwischen den Pilastern, oben eine Schleife; Nullpunkt oben, l lang"""
    n = max(3, round(l / .27))

    def f(p):
        d = np.maximum(np.abs(p[:, 0]) - .02, np.abs(p[:, 2] + .02) - .02)
        d = np.maximum(d, np.maximum(p[:, 1], -l + .1 - p[:, 1]))
        for i in range(n):
            y = -.20 - (l - .34) * i / max(1, n - 1)
            r = .165 * (1.0 if i % 2 else .84) * (1 if i < n - 1 else .75)
            d = _teil(d, p, (-.30, y - .30, -.24), (.30, y + .30, .02), lambda q, y=y, r=r, i=i: smin(Frucht(seed + i, (0, y, 0), r, 11, 6)(q), np.minimum(
                blatt(q, (.02, y + .04), (.20, y - .15), .055, -.050), blatt(q, (-.02, y + .04), (-.20, y - .15), .055, -.050)), .008), .010)
        d = _teil(d, p, (-.24, -.12, -.12), (.24, .10, .02), lambda q: _schleife(q, -.02, .20, .09), .008)
        return np.maximum(d, p[:, 2] - .015)
    return f


def _feston(p):
    """Relief über den Fenstern: zwei durchhängende Fruchtbögen an drei Rosetten, darunter je ein fallendes Bündel; 1,36 breit, .80 hoch, Nullpunkt oben Mitte"""
    m = _m(p)
    P = glatt([(.02, -.05), (.12, -.19), (.31, -.27), (.50, -.19), (.60, -.05)])
    d = _teil(LEER(p), m, (-.05, -.46, -.2), (.72, .06, .02), lambda s: smin(traube(s, P, .100, 611, -.060), laub(s, P, .18, .050, 612, -.040), .008))
    for cx, l in ((0.0, .66), (.60, .54)):
        d = _teil(d, m, (cx - .10, -.12, -.16), (cx + .10, .08, .02), lambda s, cx=cx: np.maximum(np.hypot(s[:, 0] - cx, s[:, 1] + .03) - .070 - .012 * np.cos(np.arctan2(s[:, 1] + .03, s[:, 0] - cx) * 6),
                                                                                                                                    np.abs(s[:, 2] + .04) - .045), .006)
        for k, r in ((.36, .075), (.62, .100), (.88, .072)):
            d = _teil(d, m, (cx - .16, -l * k - .14, -.2), (cx + .16, -l * k + .14, .02), lambda s, cx=cx, k=k, r=r, l=l: Frucht(620 + int(k * 10), (cx, -l * k, 0), r, 7, 5)(s), .008)
        d = smin(d, kapsel(m, V3(cx, -.05, -.03), V3(cx, -l * .9, -.03), .016, .012), .006)
    return np.maximum(d, p[:, 2] - .015)


def _brustfeston(p):
    """flaches Gehänge der Brüstungsfelder: ein Bogen mit Mittelblüte und aufgebogenen Enden; 1,30 breit, .38 hoch, Nullpunkt Mitte"""
    m = _m(p)
    P = glatt([(.0, -.10), (.22, -.08), (.42, .03), (.58, .14)])
    d = _teil(LEER(p), m, (-.05, -.26, -.18), (.72, .22, .02), lambda s: smin(traube(s, P, .080, 631, -.055), laub(s, P, .16, .045, 632, -.040), .008))
    d = smin(d, linie(m, spirale(.56, .09, .085, PI / 2, -4.8, 12), .020, .012, -.035), .006)
    d = _teil(d, p, (-.18, -.26, -.2), (.18, .10, .02), lambda s: Frucht(633, (0, -.09, 0), .125, 11, 6)(s), .008)
    return np.maximum(d, p[:, 2] - .015)


# ---------------------------------------------------------------- Bogenfenster
def _tuchkopf(mann):
    """Kopf auf dem Bogenscheitel, dessen Kopftuch in zwei Bögen zur Seite schwingt und neben dem Bogen herabfällt; 2,3 breit, 1,5 hoch,
    Nullpunkt = Bogenscheitel"""
    def f(p):
        m = _m(p)
        # Tuchbögen: breite Bahn mit Längsfalten vom Kopf zum seitlichen Knoten
        P = glatt([(.10, .46), (.30, .34), (.52, .30), (.74, .38), (.92, .50)])
        u = np.clip((m[:, 0] - .1) / .82, 0, 1)
        yb = np.interp(m[:, 0], [q[0] for q in P], [q[1] for q in P])
        h = .055 + .085 * np.sin(u * PI)
        fal = grat((m[:, 1] - yb) * 26 + 3 * u) * .022
        d = np.maximum(np.maximum(np.abs(m[:, 1] - yb + .02) - h, np.maximum(.06 - m[:, 0], m[:, 0] - .93)) * .8, np.abs(p[:, 2] + .02) - .055 - fal)
        d = smin(d, ell(m, V3(.92, .50, -.05), V3(.075, .075, .075)), .02)
        # fallende Tuchenden an den Seiten
        d = _teil(d, m, (.76, -.70, -.2), (1.14, .54, .02), lambda s: _tuch(s, [(.50, .87, .97), (.10, .82, 1.02), (-.60, .80, 1.10)], -.025, 641), .015)
        # Muschelartige Haube hinter dem Kopf
        a, r = np.arctan2(p[:, 0], p[:, 1] - .42), np.hypot(p[:, 0], p[:, 1] - .42)
        w = np.cos(a * 11)
        d = smin(d, np.maximum(np.maximum(r - .36 * (1 + .05 * w), .30 - p[:, 1]) * .8, np.abs(p[:, 2] + .05 - .12 * r) - .030 - .016 * w * np.clip(r / .36, 0, 1)), .010)
        k = kopf_(p, V3(0, .42, -.15), .22, .0, .0, 'bart' if mann else 'lang', 1.3, 3.0)
        d = smin(d, k, .015)
        if mann:                                                   # Löwenfell: Mähne und Tatzenknoten
            t = np.arctan2(p[:, 0], p[:, 1] - .44)
            R = np.hypot(p[:, 0], p[:, 1] - .44)
            d = smin(d, np.maximum(np.abs(R - .225 - .012 * np.sin(t * 17)) - .055, np.abs(p[:, 2] + .11) - .075) * .8, .02)
        else:
            for i in range(7):                                     # Federkranz
                w_ = -1.0 + i / 3
                d = smin(d, blatt(p, (.10 * math.sin(w_), .54), (.33 * math.sin(w_), .56 + .30 * math.cos(w_)), .060, -.13, .022, 3), .006)
        for s, e in (((.06, .20), (.05, -.02)), ((.16, .22), (.24, -.02))):
            d = smin(d, blatt(m, s, e, .060, -.06), .010)
        return np.maximum(d, p[:, 2] - .015)
    return f


def _satyr(p):
    """lachender Satyr mit Widderhörnern und Weinlaub über dem Portal, seitlich Eichengehänge; 2,7 breit, 1,55 hoch, Nullpunkt Kinn"""
    m = _m(p)
    c, R = V3(0, .66, -.16), .50
    h = (p - c) / R
    n = np.stack([np.abs(h[:, 0]), h[:, 1], h[:, 2]], 1)
    d = ell(h, V3(0, .04, .05), V3(.74, .94, .66))
    d = smin(d, kapsel(n, V3(.08, .34, -.62), V3(.52, .42, -.38), .10, .07), .06)                      # Brauenwulst
    d = smin(d, kapsel(h, V3(0, .28, -.62), V3(0, .02, -.80), .09, .15), .05)
    d = smin(d, ell(n, V3(.11, .02, -.66), V3(.10, .08, .10)), .03)
    d = smin(d, ell(n, V3(.42, -.04, -.44), V3(.24, .20, .20)), .06)                                   # hochgezogene Wangen
    d = smax(d, -ell(n, V3(.27, .20, -.66), V3(.17, .10, .18)), .03)
    d = np.minimum(d, ell(n, V3(.27, .20, -.56), V3(.12, .085, .10)))
    q = h[:, 1] + .30 - .95 * n[:, 0] ** 2                                                              # lachender Mund, nach oben gezogen
    mund = np.maximum(np.maximum(np.abs(q) - .13 * np.sqrt(np.clip(1 - (n[:, 0] / .44) ** 2, 0, 1)), n[:, 0] - .44), np.abs(h[:, 2] + .60) - .28)
    d = smax(d, -mund, .03)
    d = np.minimum(d, np.maximum(np.maximum(np.abs(q - .075) - .035, n[:, 0] - .34), np.abs(h[:, 2] + .46) - .08))
    # Locken: Stirnhaar und Bart in gedrehten Strähnen
    a = np.arctan2(h[:, 0], h[:, 1])
    rr = np.hypot(h[:, 0], h[:, 1])
    haar = np.maximum(np.maximum(np.abs(rr - .92 - .07 * np.sin(a * 11)) - .16 - .05 * np.sin(a * 23), np.abs(h[:, 2] + .22) - .32), .10 - h[:, 1])
    d = smin(d, haar * .75, .05)
    for i in range(6):
        x = .08 + .16 * (i % 3)
        y0 = -.46 + .10 * (i % 3) ** 1.3
        L = [V3(x, y0, -.50 + .06 * (i % 3)), V3(x + .10, y0 - .26 - .10 * (i // 3), -.42), V3(x + .02, y0 - .46 - .16 * (i // 3), -.34)]
        d = smin(d, np.minimum(kapsel(n, L[0], L[1], .10, .085), kapsel(n, L[1], L[2], .085, .03)) - .015 * np.sin(h[:, 1] * 26 + i), .04)
    d = d * R
    # Hörner: seitlich ausladend und eingerollt, quer gerieft
    H = glatt([(.26, 1.00), (.44, 1.12), (.64, 1.08), (.72, .90), (.64, .74), (.52, .78), (.55, .88)])
    d = smin(d, linie(m, H, .105, .035, -.17) - .012 * np.sin(np.arctan2(m[:, 1] - .90, m[:, 0] - .56) * 16), .015)
    d = smin(d, ell(rot_z(m - V3(.46, .62, -.12), -.5), V3(0, 0, 0), V3(.16, .065, .05)), .02)         # spitze Ohren
    for i in range(9):                                                                                  # Weinlaubkranz
        w = -1.15 + 2.3 * i / 8
        d = smin(d, blattwerk(p, (.42 * math.sin(w), .82 + .44 * math.cos(w)), .17, PI / 2 - w, 5, -.27 + .10 * abs(w)), .010)
    # Blattgehänge zu beiden Seiten
    P = glatt([(.62, .62), (.86, .52), (1.10, .56), (1.28, .74)])
    d = _teil(d, m, (.5, .2, -.26), (1.40, 1.0, .02), lambda s: smin(laub(s, P, .26, .085, 645, -.060), traube(s, P, .085, 646, -.09), .010), .012)
    Q = glatt([(1.28, .74), (1.31, .50), (1.24, .24)])
    d = _teil(d, m, (1.05, .02, -.24), (1.45, .92, .02), lambda s: smin(laub(s, Q, .22, .070, 647, -.050), linie(s, Q, .035, .02, -.05), .010), .012)
    K = np.maximum(ell(p, V3(0, .72, 0), V3(.60, .60, .60)), np.abs(p[:, 2] + .02) - .06)             # runder Rücken hält Laub und Hörner zusammen
    return np.maximum(np.minimum(d, K), p[:, 2] - .02)


# ---------------------------------------------------------------- Attika: Büsten in Rundnischen
def _nischentuch(p):
    """Tuch um die Rundnische: oben an drei Knoten gerafft, seitlich in Falten herabfallend, unten zwei Quasten; 2,0 x 2,2, Nullpunkt Nischenmitte"""
    x, y = p[:, 0], p[:, 1]
    m = _m(p)
    R = np.hypot(x, y)
    P = glatt([(.0, 1.00), (.30, .90), (.62, .90), (.90, 1.02)])
    yb = np.interp(m[:, 0], [q[0] for q in P], [q[1] for q in P])
    u = np.clip(m[:, 0] / .90, 0, 1)
    d = np.maximum(np.maximum(np.abs(y - yb) - .045 - .055 * np.sin(u * PI), m[:, 0] - .92) * .8, np.abs(p[:, 2] + .01) - .05 - .020 * grat((y - yb) * 30 + 4 * u))
    d = _teil(d, m, (.62, -1.05, -.2), (1.06, 1.02, .02), lambda s: np.maximum(_tuch(s, [(1.0, .84, .98), (.5, .76, 1.0), (-.2, .84, 1.02), (-.92, .70, 1.04)], -.015, 651), .845 - np.hypot(s[:, 0], s[:, 1])), .015)
    for c in ((.0, 1.0), (.90, 1.01)):
        d = smin(d, ell(m, V3(*c, -.05), V3(.075, .070, .065)), .015)
    P = glatt([(.72, -.60), (.52, -.86), (.24, -1.00), (.0, -1.03)])
    d = _teil(d, m, (-.05, -1.2, -.16), (.85, -.5, .02), lambda s: np.minimum(linie(s, P, .055, .065, -.03, .8) - .010 * np.sin(s[:, 0] * 50), 9.0), .012)
    d = _teil(d, p, (-.2, -1.2, -.2), (.2, -.86, .02), lambda s: Frucht(655, (0, -1.02, 0), .12, 9, 6)(s), .008)
    return np.maximum(np.maximum(d, .835 - R), p[:, 2] - .015)


def _bueste(art):
    """römisches Brustbild auf Rundfuß; 1,30 hoch, frei in der Nische"""
    def f(p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        h = np.hypot(x, z)
        d = np.maximum((h - np.interp(y, [0, .06, .07, .14, .22, .24], [.17, .17, .12, .08, .12, .14])) * .7, np.maximum(-y, y - .26))
        br = ell(p, V3(0, .56, .03), V3(.40, .29, .21))
        br = np.maximum(br, np.maximum(.24 + .9 * np.maximum(0, np.abs(x) - .12) - y, -9))
        d = smin(d, br, .03)
        m = _m(p)
        d = smin(d, ell(m, V3(.30, .70, .02), V3(.13, .12, .13)), .05)
        d = smin(d, kapsel(p, V3(0, .74, .02), V3(0, .94, -.02), .105, .095), .05)
        d = smin(d, kopf_(p, V3(0, 1.06, -.05), .05, .25 if art else -.3, .0, 'bart' if art == 1 else 'locken' if art == 0 else 'lang', art * 1.7, 2.45), .02)
        q = rot_z(p - V3(0, .56, 0), .55 if art % 2 else -.55)     # Mantel schräg über der Brust
        huelle = smin(br, ell(m, V3(.30, .70, .02), V3(.13, .12, .13)), .05)
        d = smin(d, np.maximum(huelle - .018 - .020 * grat(q[:, 1] * 34 + 5 * q[:, 0]), np.maximum(np.abs(q[:, 1]) - .12, .27 - y)) * .8, .008)
        if art == 1:
            for i in range(9):                                     # Lorbeer
                a = -1.6 + .4 * i
                d = smin(d, ell(p, V3(.150 * math.sin(a), 1.155 - .01 * abs(a), -.05 - .150 * math.cos(a)), V3(.042, .024, .030)), .006)
        return np.maximum(d, -y)
    return f


# ---------------------------------------------------------------- Giebelreliefs
class _Relief:
    """flache Gruppe aus Einzelfiguren vor der Giebelwand: [(Figur, (x, y), Drehung, Neigung, Maßstab)], Tiefe gestaucht"""

    def __init__(self, lo, hi, teile, rest, oben, tief=.62):
        self.lo, self.hi, self.t, self.rest, self.oben, self.k = V3(*lo), V3(*hi), teile, rest, oben, tief

    def __call__(self, p):
        d = self.rest(p)
        for f, (x, y), a, r, s in self.t:
            q = (p - V3(x, y, -.17)) * V3(1, 1, 1 / self.k)
            q = rot_y(rot_z(q, r), a) / s
            nah = np.all((q > f.lo - .06) & (q < f.hi + .06), 1)
            if nah.any():
                e = np.full(len(p), 9.0)
                e[nah] = f(q[nah]) * s * self.k
                d = smin(d, e, .012)
        return np.maximum(np.maximum(d, p[:, 2] - .02), self.oben(p))


def _schild(p, hy=.0):
    """gekröntes Wappenschild im Rollwerkrahmen; 1,3 breit, 1,75 hoch, Nullpunkt unten Mitte"""
    p = p - V3(0, hy, 0)
    m = _m(p)
    x, y, z = m[:, 0], p[:, 1], p[:, 2]
    b = .40 * np.sqrt(np.clip((y - .10) / .30, 0, 1)) + .015 * np.cos(y * 9)
    s = np.maximum(x - b, np.maximum(.10 - y, y - 1.02))
    d = np.maximum(s, np.abs(z + .12 - .30 * x * x) - .13)
    d = smin(d, np.maximum(np.abs(s) - .030, np.abs(z + .20) - .080), .02)
    for i in range(3):                                             # Felder des Wappens
        d = smax(d, -np.maximum(np.abs(y - .36 - .26 * i) - .012, np.maximum(x - .36, np.abs(z + .27) - .035)), .004)
    d = smax(d, -np.maximum(x - .012, np.maximum(np.abs(y - .56) - .42, np.abs(z + .27) - .035)), .004)
    for A in (glatt([(.30, .02), (.50, .10), (.58, .30), (.50, .44), (.42, .36), (.48, .28)]), glatt([(.44, .60), (.58, .74), (.56, .96), (.40, 1.06), (.34, .96), (.42, .90)]), glatt([(.0, .0), (.16, -.02), (.30, .04)])):
        d = smin(d, linie(m, A, .055, .032, -.13), .015)
    # Kurhut mit Bügeln
    q = p - V3(0, 1.22, -.12)
    w = np.arctan2(q[:, 0], -q[:, 2])
    R = np.hypot(q[:, 0], q[:, 2])
    k = np.maximum(np.abs(R - .30) - .050 - .012 * np.cos(w * 14), np.abs(q[:, 1]) - .085)
    k = smin(k, ell(q, V3(0, .10, 0), V3(.29, .30, .29)), .02)
    for i in range(6):
        a = i * PI / 3
        for t in np.linspace(.2, 1, 4):
            k = smin(k, np.linalg.norm(q - V3(.31 * math.sin(a) * math.cos(t * 1.4), .10 + .31 * math.sin(t * 1.4), -.31 * math.cos(a) * math.cos(t * 1.4)), axis=1) - .036, .012)
    k = smin(k, ell(q, V3(0, .47, 0), V3(.065, .065, .065)), .01)
    return smin(d, k, .02)


_K = [Kind(661, 1, armr=(V3(.17, .56, -.05), V3(.20, .70, -.12)), arml=(V3(-.19, .60, .0), V3(-.26, .74, -.04)), haar='locken'),
      Kind(662, -1, armr=(V3(.20, .62, .0), V3(.28, .76, -.05)), arml=(V3(-.16, .52, -.05), V3(-.10, .60, -.14)), haar='locken'),
      Kind(663, 1, armr=(V3(.18, .54, -.04), V3(.26, .48, -.10)), arml=(V3(-.18, .62, -.02), V3(-.16, .78, -.06)), haar='kurz'),
      Kind(664, -1, armr=(V3(.17, .62, -.02), V3(.12, .78, -.08)), arml=(V3(-.18, .54, -.04), V3(-.25, .50, -.11)), haar='kurz')]


def _fahnen(p, P, seed):
    """Fahnen und Speere hinter den Figuren: P = [(Fuß, Spitze, Tuchbreite)]"""
    d = LEER(p)
    for i, (a, e, b) in enumerate(P):
        a, e = np.array(a, float), np.array(e, float)
        t = (e - a) / np.linalg.norm(e - a)
        d = np.minimum(d, kapsel(p, V3(*a, -.07), V3(*e, -.09), .022, .018))
        d = np.minimum(d, ell(rot_z(p - V3(*(e + t * .06), -.09), math.atan2(t[0], t[1])), V3(0, 0, 0), V3(.030, .085, .018)))
        if b:
            u, v = (p[:, 0] - a[0]) * t[0] + (p[:, 1] - a[1]) * t[1], (p[:, 0] - a[0]) * t[1] - (p[:, 1] - a[1]) * t[0]
            L = np.linalg.norm(e - a)
            s = np.maximum(np.maximum(-np.sign(b) * v, np.sign(b) * v - abs(b) * (1 - .2 * np.sin(u * 6 + i))), np.maximum(L * .45 - u, u - L * .94))
            d = smin(d, np.maximum(s * .7, np.abs(p[:, 2] + .055) - .030 - .030 * grat(v * 13 + 2.5 * u + i)), .010)
    return d


def _grund(p, oben, seed):
    """bewegter Tuch- und Wolkengrund, der das Giebelfeld hinter den Figuren füllt"""
    x, y = p[:, 0], p[:, 1]
    f = .5 + .5 * np.sin(x * 5.1 + 2.2 * np.sin(y * 3.7 + seed) + seed) * np.sin(y * 6.3 + 1.8 * np.sin(x * 2.9 + seed))
    g = grat(x * 3.4 + 2.5 * y + 1.6 * np.sin(y * 4 + x * 2.2))
    return np.maximum(np.maximum(np.abs(p[:, 2]) - .065 - .150 * f - .050 * g, np.maximum(oben(p) + .06, -y)) * .6, -9)


def _segment():
    """Relief des Segmentgiebels: gekröntes Wappen, je zwei Knaben mit Fahnen, Trommel, Harnisch und Schild; 7,4 breit, 1,85 hoch, Nullpunkt unten Mitte"""
    r, s = (3.75 ** 2 + 1.75 ** 2) / (2 * 1.75), 1.75
    feld = lambda p: np.hypot(p[:, 0], p[:, 1] - s + r) - r

    def rest(p):
        d = _teil(_grund(p, feld, .7), p, (-.75, -.05, -.45), (.75, 1.85, .02), _schild)
        m = p
        d = np.minimum(d, _fahnen(p, [((.9, .1), (1.45, 1.42), .55), ((1.4, .1), (2.35, 1.08), .42), ((-.9, .1), (-1.45, 1.42), -.55), ((-1.4, .1), (-2.35, 1.08), -.42), ((.6, .3), (.98, 1.60), 0), ((-.6, .3), (-.98, 1.60), 0),
                                      ((2.0, .1), (2.95, .74), .22), ((-2.0, .1), (-2.95, .74), -.22)], 1))
        a = _m(m)
        for c, r, l in ((2.32, .20, .16),):                        # Trommel
            h = np.hypot(a[:, 0] - c, a[:, 1] - .22)
            d = np.minimum(d, np.maximum(h - r, np.abs(p[:, 2] + .16) - l))
            d = np.minimum(d, np.maximum(np.abs(h - r) - .018, np.abs(np.abs(p[:, 2] + .16) - l + .03) - .022))
        h = np.hypot((a[:, 0] - 2.80) / 1.25, a[:, 1] - .20)       # Rundschild
        d = smin(d, np.maximum(h - .20, np.abs(p[:, 2] + .06 + .22 * (.04 - h * h)) - .035), .01)
        d = smin(d, ell(a, V3(2.80, .20, -.13), V3(.060, .050, .045)), .01)
        for x0, x1, s in ((2.9, 3.5, 671), (-2.9, -3.5, 672)):     # Lorbeer läuft in den Zwickeln aus
            P = glatt([(x0, .20), ((x0 + x1) / 2, .13), (x1, .06)])
            d = _teil(d, p, (min(x0, x1) - .2, -.02, -.2), (max(x0, x1) + .2, .45, .02), lambda q, P=P, s=s: smin(laub(q, P, .20, .055, s, -.05), linie(q, P, .025, .012, -.05), .008))
        return np.minimum(d, np.maximum(np.maximum(np.abs(p[:, 0]) - 3.5, np.maximum(-p[:, 1], p[:, 1] - .05)), np.abs(p[:, 2] + .12) - .12))
    R = _Relief((-3.72, -.01, -.50), (3.72, 1.86, .04), [(_K[0], (.92, .05), .5, .10, 1.22), (_K[1], (-.92, .05), -.5, -.10, 1.22), (_K[2], (1.72, .05), .7, .34, 1.06), (_K[3], (-1.72, .05), -.7, -.34, 1.06), (_K[1], (2.62, .36), .5, .95, .74), (_K[0], (-2.62, .36), -.5, -.95, .74)], rest,
                lambda p: np.where(np.abs(p[:, 0]) < .55, -9.0, feld(p)))
    return _mit(R, 15000)


def _dreieck():
    """Relief des Dreiecksgiebels: Kartusche, gelagerte Gewandfiguren und Knaben, Ranken in den Spitzen; 11 breit, 2,1 hoch, Nullpunkt unten Mitte"""
    feld = lambda p: (p[:, 1] - 2.15 * (1 - np.abs(p[:, 0]) / 5.05)) * .9

    def rest(p):
        d = _teil(_grund(p, feld, 2.1), p / 1.05, (-.75, -.05, -.45), (.75, 1.85, .02), _schild) * 1.05
        d = np.minimum(d, _fahnen(p, [((.7, .2), (1.30, 1.42), .45), ((-.7, .2), (-1.30, 1.42), -.45), ((.62, .3), (.92, 1.62), 0), ((-.62, .3), (-.92, 1.62), 0)], 2))
        for q in (1, -1):
            P = glatt([(q * 3.05, .10), (q * 3.40, .42), (q * 3.75, .44), (q * 3.86, .24), (q * 3.70, .16), (q * 3.62, .26)])
            Q = glatt([(q * 3.80, .10), (q * 4.15, .24), (q * 4.45, .18), (q * 4.85, .07)])
            for A, s in ((P, 681), (Q, 682)):
                x = [a[0] for a in A]
                d = _teil(d, p, (min(x) - .3, -.02, -.24), (max(x) + .3, .80, .02), lambda v, A=A, s=s: smin(laub(v, A, .24, .065, s, -.05), linie(v, A, .040, .020, -.06), .008))
        return np.minimum(d, np.maximum(np.maximum(np.abs(p[:, 0]) - 4.6, np.maximum(-p[:, 1], p[:, 1] - .05)), np.abs(p[:, 2] + .12) - .12))
    L, M = Liegend(685, 1, 'lang', bei='garbe'), Liegend(686, -1, 'lang', bei='garbe')
    R = _Relief((-5.0, -.01, -.52), (5.0, 2.05, .04), [(L, (1.95, .04), .0, .0, 1.28), (M, (-1.95, .04), .0, .0, 1.28), (_K[1], (2.92, .04), .4, .45, .62), (_K[2], (-2.92, .04), -.4, -.45, .62)], rest,
                feld)
    return _mit(R, 15000)


# ---------------------------------------------------------------- Dach
def _bluete(p):
    """eiserne Blüte des Firstgitters: Vasenfuß, fünf ausschwingende Blätter und ein stehender Fruchtknoten; 1,75 hoch"""
    h, y = np.hypot(p[:, 0], p[:, 2]), p[:, 1]
    r = np.interp(y, [0, .06, .08, .16, .30, .46, .60, .68, .74, .80, .90], [.15, .15, .06, .07, .165, .185, .12, .07, .10, .10, .05])
    d = np.maximum((h - r) * .7, np.maximum(-y, y - .90))
    a = np.arctan2(p[:, 0], -p[:, 2])
    t = np.linspace(0, 1, 9)
    S = [(.06 + .52 * k - .02 * k * k, .82 + .36 * math.sin(k * 2.2) - .20 * k ** 3) for k in t]
    for i in range(6):                                             # Blätter schwingen aus und rollen an der Spitze ab
        w = i * PI / 3
        q = np.stack([p[:, 0] * math.sin(w) - p[:, 2] * math.cos(w), y, p[:, 0] * math.cos(w) + p[:, 2] * math.sin(w)], 1)
        for (x0, y0), (x1, y1), k in zip(S, S[1:], t):
            b = .035 + .105 * math.sin(min(1, k * 1.15 + .12) * PI)
            e = kapsel(q * V3(1, 1, .30), V3(x0, y0, 0), V3(x1, y1, 0), b * .30, b * .30)
            d = smin(d, e, .012)
    # Mittelknospe aus drei Lagen
    for y0, r0, l in ((1.00, .13, .34), (1.16, .10, .36), (1.34, .07, .38)):
        k = np.clip((y - y0) / l, 0, 1)
        d = smin(d, np.maximum(h - r0 * np.sqrt(np.clip(1 - k ** 2, 0, 1)) * (1 + .16 * np.cos(a * 5 + y0 * 20)), np.maximum(y0 - y, y - y0 - l)) * .7, .015)
    d = smin(d, kapsel(p, V3(0, .85, 0), V3(0, 1.72, 0), .05, .012), .01)
    return d


def _zapfen(p):
    """Zapfenurne auf dem First der Flügeldächer: Fuß, Kelch mit Blattrand, geschuppter Zapfen; 1,65 hoch"""
    h, y = np.hypot(p[:, 0], p[:, 2]), p[:, 1]
    a = np.arctan2(p[:, 0], -p[:, 2])
    r = np.interp(y, [0, .10, .12, .22, .36, .44, .56, .62], [.21, .21, .13, .09, .13, .28, .36, .37])
    d = np.maximum((h - r) * .7, np.maximum(-y, y - .62))
    d = d - .014 * np.maximum(0, np.cos(a * 10)) * ((y > .36) & (y < .60))
    k = np.clip((y - .60) / 1.02, 0, 1)
    z = .37 * np.sqrt(np.clip(1 - k ** 1.9, 0, 1)) * (.93 + .07 * np.sin(np.clip(k * 9, 0, 1) * PI / 2))
    u, v = a * 11 / (2 * PI), y * 8.5
    s = np.abs(np.sin(PI * (u + v * .5))) * np.abs(np.sin(PI * (u - v * .5)))
    e = np.maximum((h - z - .040 * s) * .62, np.maximum(.58 - y, y - 1.62))
    d = smin(d, e, .015)
    return smin(d, kapsel(p, V3(0, 1.55, 0), V3(0, 1.66, 0), .040, .015), .02)


def _fruchtvase(p):
    """Steinvase mit Fruchtkegel an den Giebelenden; 1,85 hoch"""
    h, y = np.hypot(p[:, 0], p[:, 2]), p[:, 1]
    a = np.arctan2(p[:, 0], -p[:, 2])
    r = np.interp(y, [0, .12, .13, .20, .32, .36, .50, .72, .82, .90, .96, 1.0], [.25, .25, .19, .12, .11, .16, .30, .37, .36, .28, .34, .35])
    d = np.maximum((h - r) * .7, np.maximum(-y, y - 1.0))
    d = d - .020 * np.maximum(0, np.cos(a * 12)) * ((y > .38) & (y < .72))
    rng = np.random.default_rng(691)
    m = _m(p)
    for q in (0, 1, 2, 3):                                         # Fruchtgehänge am Bauch
        w = q * PI / 2 + PI / 4
        c = V3(.36 * math.sin(w), .80, -.36 * math.cos(w))
        d = smin(d, ell(p, c, V3(.085, .085, .085)), .02)
    for j, (yy, rr, n) in enumerate(((1.04, .27, 9), (1.20, .23, 8), (1.36, .18, 7), (1.52, .12, 5), (1.66, .05, 3))):
        for i in range(n):
            w = 2 * PI * (i + .5 * (j % 2)) / n + rng.uniform(-.1, .1)
            g = rng.uniform(.085, .115) * (1 - .06 * j)
            d = smin(d, np.linalg.norm(p - V3(rr * math.sin(w), yy + rng.uniform(-.03, .03), -rr * math.cos(w)), axis=1) - g, .012)
    d = smin(d, np.maximum(h - np.interp(y, [.95, 1.7, 1.8], [.25, .05, .0]), np.maximum(.95 - y, y - 1.8)) * .8, .02)
    return smin(d, ell(p, V3(0, 1.76, 0), V3(.075, .09, .075)), .015)


FIG = {
    'pg_schnur': _mit(R_((-.30, -2.34, -.26), (.30, .10, .04), _schnur(2.30, 601)), 2600), 'pg_schnur_k': _mit(R_((-.30, -1.52, -.26), (.30, .10, .04), _schnur(1.48, 607)), 1700),
    'pg_schnur_s': _mit(R_((-.30, -.90, -.26), (.30, .10, .04), _schnur(.86, 613)), 1100),
    'pg_feston': _mit(R_((-.76, -.80, -.22), (.76, .10, .04), _feston), 2600), 'pg_brust': _mit(R_((-.76, -.30, -.22), (.76, .26, .04), _brustfeston), 1700),
    'pg_kopf_a': _mit(R_((-1.18, -.74, -.44), (1.18, .92, .04), _tuchkopf(True)), 4200), 'pg_kopf_b': _mit(R_((-1.18, -.74, -.44), (1.18, .98, .04), _tuchkopf(False)), 4200),
    'pg_satyr': _mit(R_((-1.50, -.20, -.68), (1.50, 1.48, .04), _satyr), 7000),
    'pg_tuch': _mit(R_((-1.10, -1.20, -.20), (1.10, 1.12, .04), _nischentuch), 3200),
    'pg_bueste_a': _mit(R_((-.50, -.01, -.34), (.50, 1.32, .32), _bueste(0)), 2600), 'pg_bueste_b': _mit(R_((-.50, -.01, -.34), (.50, 1.32, .32), _bueste(1)), 2600),
    'pg_bueste_c': _mit(R_((-.50, -.01, -.34), (.50, 1.32, .32), _bueste(2)), 2600),
    'pg_segment': _segment(), 'pg_dreieck': _dreieck(),
    'pg_bluete': _mit(R_((-.72, -.01, -.72), (.72, 1.78, .72), _bluete), 1900), 'pg_zapfen': _mit(R_((-.46, -.01, -.46), (.46, 1.70, .46), _zapfen), 2200),
    'pg_vase': _mit(R_((-.50, -.01, -.50), (.50, 1.90, .50), _fruchtvase), 2600),
}
