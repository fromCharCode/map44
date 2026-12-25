"""Bauplastik der Annenkirche als Abstandsfelder: Pilasterkapitelle, Konsolen und Fruchtgehänge, Portalreliefs, Schlussstein, Giebelkreuz.

Bauweise wie figuren_fm.py: Maße in Metern, Blick nach -z, +x liegt vom Betrachter aus links, die Wand liegt bei z = 0.
Belegt durch Nahfotos: Kapitell, Konsole, Fruchtgehänge, Rahmen und Hauptgestalten der beiden Reliefs (Lesende mit Gesetzestafeln und Kind;
Gestalt mit Strahlenkranz, Kreuz und Buch). Nur im Umriss erkennbar und deshalb frei ergänzt: Beiwerk der Reliefs, Gesicht über den Turmtüren,
die Gruppe am Schlussstein (Mutter und Kind) und die verhüllte Gestalt am Giebelkreuz.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, kasten, rot_x, rot_y, rot_z, grat
from figuren_nm import linie, spirale, R_, Kind
from figuren_co import glatt, blatt, traube, laub, bogen
from figuren_ku import _teil
from figuren_jp import Relief, Bekleidet, _muschel, _m
from figuren_sk import gesicht, straehnen, rolle

PI = math.pi


def _kette(p, P, R, k=.03):
    d = np.full(len(p), 9.0)
    for a, b, r, s in zip(P, P[1:], R, R[1:]):
        d = smin(d, kapsel(p, V3(*a), V3(*b), r, s), k)
    return d


class Kittelkind(Kind):
    """stehendes Kind in knielangem, gegürtetem Kittel"""

    def __call__(self, p):
        d = super().__call__(p)
        x, y, z, ph = p[:, 0], p[:, 1], p[:, 2], self.ph
        t = np.clip((.64 - y) / .42, 0, 1)
        a = np.arctan2(x, -z)
        g = np.where(y > .455, (y - .455) * .12, (.455 - y) * .16)                      # Gürtel zieht den Stoff ein
        k = (np.hypot(x / (.104 + .030 * t + g), z / (.088 + .036 * t + g)) - 1) * .10 - grat(7 * a + ph[0] + 9 * y) * .010 * t
        d = smin(d, np.maximum(np.maximum(k, y - .665), .195 - y) * .9, .018)
        for sx, (el, ha) in ((1, self.r), (-1, self.l)):
            sh = V3(sx * .095, .640, .008)
            d = smin(d, kapsel(p, sh, sh * .35 + el * .65, .050, .052) - grat(y * 80 + sx * x * 70 + ph[1]) * .006, .018)
        return d


# ---------------------------------------------------------------- Kapitell
def _kapitell_(H, tief):
    """Kompositkapitell: Kehlen mit Blattzungen, Eckvoluten, Blütengehänge, geschweifte Deckplatte mit Rosette; H = halbe Schaftbreite"""
    ganz = H > .4
    V, A = H - .02, H + .165                                   # Achse der Schnecken, Ecke der Deckplatte
    zf = -tief                                                 # Vorderseite des Schafts

    def f(p):
        m = _m(p)
        x, y, z = m[:, 0], p[:, 1], p[:, 2]
        # Glocke, nach oben ausladend, mit Halsring
        t = np.clip((y - .10) / .42, 0, 1)
        kehl = np.cos(p[:, 0] / (2 * H) * 2 * PI * (6 if ganz else 3)) if ganz else np.cos(p[:, 0] / H * PI * 1.5)
        vor = .035 + .075 * t ** 2.2 + .016 * kehl * np.clip((.50 - y) / .06, 0, 1) * np.clip((y - .10) / .03, 0, 1)
        d = np.maximum(np.maximum(x - H - .025 - .05 * t ** 2, zf - vor - z), np.maximum(y - 1.02, .015 - y)) * .8
        hals = np.maximum(np.maximum(np.hypot(np.maximum(x - H - .02, 0), 0) - .035, np.abs(y - .062) - .034), zf - .055 - z)
        d = smin(d, hals, .012)
        # Blattzungen in zwei Größen zwischen den Kehlen
        n = 7 if ganz else 4
        for i in range(n // 2 + 1):
            u = 2 * H * i / n if n % 2 else 2 * H * (i + .5) / n
            if u > H:
                continue
            h = .36 if i % 2 == 0 else .29
            d = _teil(d, m, (u - .07, .08, zf - .22), (u + .07, .52, 0), lambda q: smin(
                blatt(q, (u, .10), (u, .10 + h), .062, zf - .062, .020, 5),
                ell(q, V3(u, .10 + h + .012, zf - .115), V3(.034, .026, .040)), .015), .012)
        # Eierstab über den Blättern
        for i in range(n + 1):
            u = 2 * H * i / (n + 1)
            if u < H - .03:
                d = _teil(d, m, (u - .06, .54, zf - .20), (u + .06, .70, 0), lambda q: ell(q, V3(u, .615, zf - .105), V3(.044, .066, .050)), .008)
        # Eckblätter unter den Schnecken
        d = _teil(d, m, (H - .10, .28, zf - .30), (H + .22, .66, .02), lambda q: _kette(q, [(H - .01, .30, zf - .05), (H + .03, .44, zf - .10), (H + .07, .55, zf - .17), (H + .09, .555, zf - .235)], [.050, .046, .040, .034], .02), .02)
        # Schnecken über Eck: vorn sichtbar, nach außen gedreht
        q = m - V3(V, .775, zf - .115)
        c, s = math.cos(.42), math.sin(.42)
        q = np.stack([c * q[:, 0] - s * q[:, 2], q[:, 1], s * q[:, 0] + c * q[:, 2]], 1)
        r = .205 if ganz else .165
        sch = np.maximum(np.hypot(q[:, 0], q[:, 1]) - r, np.abs(q[:, 2]) - .050) * .9
        sch = smin(sch, linie(q, spirale(0, 0, r - .022, PI * .55, -4.6 * PI, 44, .88), .030, .014, -.055), .008)
        sch = smin(sch, ell(q, V3(0, 0, -.060), V3(.034, .034, .040)), .008)
        d = smin(d, sch, .012)
        # Seitenansicht der Schnecke: Polster bis auf die Wand
        d = smin(d, kapsel(m, V3(H + .03, .775, zf - .06), V3(H + .02, .775, 0), r * .74, r * .62) - .010 * np.cos(z * 46), .02)
        # Band der Schnecken läuft unter der Deckplatte zur Mitte
        d = smin(d, linie(m, glatt([(V - .02, .965), (V * .62, .930), (V * .30, .905), (.07, .93)]), .030, .024, zf - .105), .012)
        # Gehänge aus Blüten zwischen Schnecke und Mitte
        if ganz:
            d = _teil(d, m, (.06, .58, zf - .28), (V - .05, .92, 0), lambda q_: traube(q_, glatt([(V - .13, .80), (V * .62, .715), (V * .40, .72), (.13, .82)]), .098, 5, zf - .155, 1.15), .012)
        # Mittelstück: zwei kleine Schnecken, Palmette, Blüte bis über die Deckplatte
        k = 1.0 if ganz else .62
        d = _teil(d, m, (0, .70, zf - .30), (.24 * k, 1.17, 0), lambda q_: smin(smin(
            linie(q_, spirale(.095 * k, .845, .078 * k, PI * .2, 3.4 * PI, 26, .84), .022 * k, .012, zf - .175),
            blatt(q_, (0, .80), (.13 * k, 1.04), .045, zf - .185, .024, 4), .01),
            smin(blatt(q_, (0, .82), (0, 1.13), .060 * k, zf - .200, .030, 5), ell(q_, V3(0, 1.075, zf - .225), V3(.050 * k, .046, .045)), .012), .01), .012)
        # Deckplatte: zwischen den Ecken eingezogen
        e = np.clip(x / A, 0, 1.2)
        ein = zf - .105 - .175 * e ** 2.4
        pl = lambda y0, y1, o: np.maximum(np.maximum(ein - o - z, x - A - o * .6), np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2)
        ec = (x + (-z + zf)) - (A + .255)                      # abgeschnittene Ecken
        dk = np.minimum(np.minimum(pl(.985, 1.045, .0), pl(1.045, 1.075, .018)), pl(1.075, 1.15, .038))
        d = smin(d, np.maximum(dk, ec * .7) * .8, .006)
        return np.maximum(np.maximum(d, z - .02), y - 1.15 - .05 * (x < .10))
    return f


# ---------------------------------------------------------------- Fensterbank
def _konsole(p):
    """Tragstein mit fünf Rundstäben, oben seitlich eingerollt, unten Blatt und Tropfen"""
    m = _m(p)
    x, y, z = m[:, 0], p[:, 1], p[:, 2]
    t = np.clip((y - .20) / .62, 0, 1)
    b = .150 + .055 * t ** 1.4
    tief = .110 + .155 * t ** 2 + .018 * np.sin(t * PI)
    st = np.abs(np.cos(np.clip(p[:, 0] / b, -1, 1) * PI * 2.5)) ** .7
    d = np.maximum(np.maximum(x - b, -tief + .030 - .030 * st - z), np.maximum(y - .84, .17 - y)) * .75
    ro = np.hypot(y - .735, z + .130)
    d = smin(d, np.maximum(ro - .092 - .034 * st, x - b) * .75, .012)                      # die Stäbe laufen über die Einrollung
    d = smin(d, np.maximum(ro - .105, x - .245) * .9, .006)
    d = smin(d, np.maximum(np.hypot(y - .735, z + .130) - .045, x - .285), .006)
    for i in range(3):                                         # Blattmanschette
        u = i * .085
        d = smin(d, blatt(m, (u, .30), (u * 1.25, .085), .056, -.128, .030, 4), .010)
        d = smin(d, ell(m, V3(u, .285, -.135), V3(.050, .030, .035)), .010)
    d = smin(d, _kette(p, [(0, .16, -.07), (0, .09, -.085), (0, .045, -.075)], [.075, .060, .034], .02), .015)
    for s in (-1, 1):
        d = smin(d, blatt(p, (0, .13), (s * .10, .035), .042, -.075, .028, 3), .012)
    return np.maximum(d, z - .015)


def _gehaenge(p):
    """Fruchtgehänge: Granatapfel in der Mitte, Äpfel, Birnen, Trauben, zu den Enden Blüten an einer Kette"""
    d = np.full(len(p), 9.0)
    P = glatt([(.93, .50), (.80, .30), (.62, .16), (.38, .035), (.0, -.03), (-.38, .035), (-.62, .16), (-.80, .30), (-.93, .50)])
    d = smin(d, linie(p, P, .020, .020, -.030), .01)
    k = lambda x, y, r: V3(x, y, -r * .62 - .01)
    frucht = [(.0, -.02, .125), (.135, -.045, .062), (-.150, -.030, .068), (.215, .045, .088), (-.235, .045, .082), (-.330, .015, .060), (.335, .015, .058),
              (-.405, .105, .078), (.390, .115, .070), (.105, .095, .060), (-.115, .100, .064), (-.500, .150, .060), (.480, .140, .058)]
    for i, (x, y, r) in enumerate(frucht):
        def f(q, x=x, y=y, r=r, i=i):
            c = k(x, y, r)
            e = np.linalg.norm(q - c, axis=1) - r
            if i == 0:                                         # aufgeplatzter Granatapfel mit Kernen
                a = np.linalg.norm(q - c - V3(-.035, -.01, -r * .55), axis=1) - r * .62
                e = smax(e, -a, .008)
                g = np.sin(q[:, 0] * 165) * np.sin(q[:, 1] * 165 + 1)
                e = np.minimum(e, np.maximum(np.linalg.norm(q - c, axis=1) - r * .80 - .010 * g, a - .01))
            elif i % 3 == 0:                                   # Birne
                e = smin(e, ell(q, c + V3(math.copysign(r * .9, x), r * .55, 0), V3(r * .55, r * .5, r * .5)), r * .5)
            else:                                              # Blütengrube des Apfels
                e = smax(e, -(np.linalg.norm(q - c - V3(.25 * r, -.1 * r, -r * 1.02), axis=1) - r * .20), .010)
            return e
        d = _teil(d, p, (x - 2 * r, y - 1.5 * r, -.26), (x + 2 * r, y + 1.8 * r, .02), f, .006)
    for x, y, w, n, s in ((.075, -.145, .055, 3, 1), (-.075, -.150, .055, 3, 2), (.285, -.055, .050, 3, 3), (-.285, -.060, .050, 3, 4), (.300, .125, .045, 2, 5)):
        rng = np.random.default_rng(s)                         # Trauben
        for i in range(n):
            for j in range(n):
                q = V3(x + (j - (n - 1) / 2) * .040 + (i % 2) * .018, y + (i - (n - 1) / 2) * .036, -.050 - rng.uniform(0, .02))
                d = _teil(d, p, q - .03, q + .03, lambda a, q=q: np.linalg.norm(a - q, axis=1) - .024, .004)
    for a, e, w in (((.0, .08), (-.06, .24), .055), ((.04, .10), (.13, .22), .050), ((.24, .12), (.33, .23), .045), ((-.27, .12), (-.33, .24), .045), ((.05, -.12), (.17, -.22), .050), ((-.05, -.13), (-.03, -.27), .055),
                    ((-.20, -.08), (-.33, -.16), .045), ((.28, -.04), (.42, -.10), .045), ((.43, .02), (.56, .0), .045), ((-.43, .02), (-.57, .01), .045), ((-.46, .20), (-.50, .31), .045), ((.46, .19), (.49, .30), .045)):
        d = _teil(d, p, np.append(np.minimum(a, e) - .05, -.12), np.append(np.maximum(a, e) + .05, .02), lambda q: blatt(q, a, e, w, -.040, .022, 5), .007)
    for s in (-1, 1):
        d = _teil(d, p, (min(s * .52, s * .86), .10, -.14), (max(s * .52, s * .86), .44, .02), lambda q: traube(q, [(s * .56, .19), (s * .66, .235), (s * .76, .315)], .066, 7 + s, -.055), .008)
        for x, y in ((.80, .335), (.845, .385), (.885, .440)):
            d = smin(d, ell(p, V3(s * x, y, -.035), V3(.030, .030, .026)), .006)
    return np.maximum(d, p[:, 2] - .012)


# ---------------------------------------------------------------- Portalreliefs
def _rahmen(p):
    """Rollwerkrahmen mit Muschel, Lorbeerzweigen und Schlusssteinblatt über dem Türbogen"""
    m = _m(p)
    x, y, z = m[:, 0], p[:, 1], p[:, 2]
    d = np.full(len(p), 9.0)
    # Grund des Bildfelds, leicht gewölbt
    r = np.hypot(x / .86, (y - 1.10) / .60)
    d = np.maximum((r - 1) * .5, np.abs(z + .015 + .03 * (1 - np.clip(r, 0, 1))) - .022)
    # zwei C-Voluten je Seite
    d = smin(d, rolle(m, [(.36, .60), (.62, .62), (.86, .78), (.94, 1.02), (.86, 1.24)], .060, .050, -.055, 1.0, (.79, 1.25, .105, -.1, 7.5), .5), .012)
    d = smin(d, rolle(m, [(.86, 1.40), (.72, 1.56), (.50, 1.68), (.28, 1.70)], .050, .042, -.050, 1.0, (.27, 1.61, .085, 1.5, 7.2), .5), .012)
    d = smin(d, rolle(m, [(1.00, .92), (1.16, .80), (1.24, .60), (1.18, .42)], .050, .040, -.045, 1.0, (1.10, .43, .085, -.1, -7.2), .5), .012)
    d = smin(d, blatt(m, (.90, 1.10), (1.16, 1.30), .070, -.05, .026, 5), .010)
    d = smin(d, blatt(m, (.94, .92), (1.24, 1.02), .060, -.05, .024, 5), .010)
    # Muschel im Scheitel
    d = _teil(d, p, (-.36, 1.42, -.22), (.36, 1.92, .02), lambda q: _muschel(q, (0, 1.50), .34, -.06, 9), .012)
    d = smin(d, ell(p, V3(0, 1.50, -.10), V3(.070, .055, .055)), .010)
    # Lorbeerzweige auf dem Türbogen
    zw = glatt([(.40, .53), (.70, .40), (.98, .20), (1.22, -.06)])
    d = smin(d, linie(m, zw, .022, .012, -.030), .008)
    d = _teil(d, m, (.30, -.20, -.14), (1.42, .66, .02), lambda q: laub(q, zw, .17, .046, 3, -.045, 15), .007)
    for u, v in ((.62, .50), (.86, .20), (1.04, .22), (1.10, -.02)):
        d = smin(d, ell(m, V3(u, v, -.055), V3(.028, .028, .028)), .005)
    # Akanthusblatt des Schlusssteins
    d = smin(d, kasten(p, V3(0, .52, -.06), (.16, .17, .075), .02), .010)
    for e, w in (((.0, .36), .10), ((.13, .42), .075), ((.20, .56), .065)):
        d = smin(d, blatt(m, (0, .74), e, w, -.125, .034, 5), .012)
    return smax(d, 1.392 - np.hypot(x, y + .88), .006)


def _buch(p, c, w, neig, g=1.0):
    """aufgeschlagenes Buch, dem Betrachter leicht zugeneigt"""
    q = rot_x(rot_y(p - V3(*c), w), neig) / g
    s = np.abs(q[:, 0])
    return np.maximum(np.maximum(s - .125, np.abs(q[:, 1]) - .090), np.abs(q[:, 2] + .035 * np.sin(np.clip(s / .125, 0, 1) * PI * .8)) - .016 - .0025 * np.sin(q[:, 1] * 260)) * g * .8


def _beiwerk_c(p):
    d = _rahmen(p)
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    # zwei Gesetzestafeln links
    for i, w in ((0, .22), (1, .05)):
        q = rot_z(p - V3(.40 + i * .13, .98 + i * .02, -.055 - .02 * i), w)
        t = np.maximum(np.maximum(np.abs(q[:, 0]) - .085, np.maximum(-q[:, 1] - .16, q[:, 1] - .10 - np.sqrt(np.maximum(0, .085 ** 2 - q[:, 0] ** 2)))), np.abs(q[:, 2]) - .030)
        d = np.minimum(d, t + .003 * (np.sin(q[:, 1] * 230) > .55) * (np.abs(q[:, 0]) < .06))
    # Wolke mit Strahlen oben rechts
    for u, v, r in ((-.34, 1.52, .075), (-.44, 1.46, .070), (-.25, 1.57, .055), (-.52, 1.38, .055)):
        d = smin(d, ell(p, V3(u, v, -.040), V3(r, r * .72, .045)), .020)
    for a in np.linspace(-2.15, -.95, 7):
        d = smin(d, linie(p, [(-.38 + .09 * math.cos(a), 1.47 + .09 * math.sin(a)), (-.38 + .40 * math.cos(a), 1.47 + .40 * math.sin(a))], .013, .003, -.035), .004)
    # ferne Stadt mit Kirchturm
    for u, b, h in ((-.66, .030, .10), (-.60, .020, .22), (-.54, .035, .11), (.66, .030, .10), (.58, .035, .13)):
        d = np.minimum(d, kasten(p, V3(u, .98 + h / 2, -.035), (b, h / 2, .018), .004))
    d = np.minimum(d, np.maximum(np.maximum(np.abs(x + .60) - .024 * (1.30 - y) / .10, 1.19 - y), np.maximum(y - 1.31, np.abs(z + .035) - .018)) * .8)
    # Boden
    d = smin(d, ell(p, V3(0, .70, -.03), V3(.66, .060, .085)) - .008 * np.sin(x * 38) * np.sin(y * 50), .02)
    return np.minimum(d, _buch(p, (.03, 1.075, -.285), .10, .75, .95))


def _beiwerk_e(p):
    d = _rahmen(p)
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    # großes Kreuz rechts neben der Gestalt, leicht geneigt
    q = rot_z(p - V3(-.36, 1.10, -.050), -.10)
    d = np.minimum(d, np.minimum(kasten(q, V3(0, 0, 0), (.034, .44, .030), .006), kasten(q, V3(0, .22, 0), (.17, .034, .030), .006)))
    # Tisch mit Buch und Kelch links
    d = np.minimum(d, kasten(p, V3(.50, .83, -.060), (.15, .13, .055), .010) + .006 * np.cos(x * 90))
    d = np.minimum(d, _buch(p, (.47, 1.035, -.090), .35, .55, .80))
    ke = p - V3(.64, .97, -.055)
    r = np.hypot(ke[:, 0], ke[:, 2])
    w = np.interp(ke[:, 1], [0, .015, .03, .09, .11, .17, .18], [.045, .040, .014, .012, .030, .046, .046])
    d = smin(d, np.maximum(r - w, np.maximum(-ke[:, 1], ke[:, 1] - .18)) * .8, .004)
    # Bäume im Hintergrund
    for u, v, s in ((.62, 1.36, 1), (-.62, 1.30, 2)):
        d = smin(d, linie(p, [(u, .95), (u + .01, v)], .016, .012, -.028), .008)
        d = _teil(d, p, (u - .16, v - .14, -.12), (u + .16, v + .16, .02), lambda a: traube(a, [(u - .06, v - .02), (u + .02, v + .06), (u + .07, v - .02)], .062, s, -.035, .8), .008)
    # Strahlenkranz um das Haupt
    for a in np.linspace(0, 2 * PI, 19)[:-1]:
        d = smin(d, linie(p, [(.045 + .10 * math.cos(a), 1.475 + .10 * math.sin(a)), (.045 + .185 * math.cos(a), 1.475 + .185 * math.sin(a))], .011, .003, -.045), .003)
    return smin(d, ell(p, V3(0, .70, -.03), V3(.66, .060, .085)) - .008 * np.sin(x * 41) * np.sin(y * 47), .02)


_lesende = Bekleidet(31, haar='lang', armr=(V3(.215, .570, -.03), V3(.115, .480, -.235)), arml=(V3(-.215, .575, -.03), V3(-.115, .480, -.235)), neig=.42, dreh=.12, schleier=(V3(.16, .60, .06), V3(.20, .40, .04)))
_glaube = Bekleidet(37, haar='lang', armr=(V3(.225, .575, -.05), V3(.300, .500, -.200)), arml=(V3(-.235, .600, -.02), V3(-.330, .700, -.080)), neig=.12, dreh=-.65, um=-1)
_kind_c = Kittelkind(41, 1, armr=(V3(.17, .55, -.03), V3(.15, .66, -.13)), arml=(V3(-.17, .62, -.02), V3(-.20, .84, -.06)), dreh=.5)
_kind_e = Kittelkind(43, -1, armr=(V3(.17, .55, -.03), V3(.12, .60, -.14)), arml=(V3(-.17, .52, -.03), V3(-.21, .62, -.12)), dreh=.4)

_relief_c = Relief((-1.44, -.22, -.38), (1.44, 1.94, .02), [(_lesende, (.0, .64, -.205), .10, .90), (_kind_c, (-.42, .70, -.125), .35, .56)], _beiwerk_c, .62)
_relief_e = Relief((-1.44, -.22, -.38), (1.44, 1.94, .02), [(_glaube, (.02, .64, -.205), -.30, .90), (_kind_e, (-.60, .69, -.115), .45, .50)], _beiwerk_e, .62)


# ---------------------------------------------------------------- Köpfe und Schlussstein
def _kopf(p):
    """Frauenkopf mit Stirnband im Feld über den Türen neben dem Turm"""
    h = .66
    q = p - V3(0, -.02, -.02)
    m = _m(q)
    d = gesicht(q, h, True)
    d = smin(d, straehnen(m, [((.02, .60, -.13), (.13, .52, -.12), .055, .055), ((.13, .52, -.12), (.165, .36, -.08), .055, .050), ((.165, .36, -.08), (.150, .20, -.06), .050, .036), ((.150, .20, -.06), (.185, .10, -.04), .036, .020)], 70, .009), .015)
    b = np.maximum(np.abs(np.hypot(q[:, 0] / .168, (q[:, 2] + .06) / .205) - 1) * .16 - .012, np.abs(q[:, 1] - .505 - .02 * np.cos(q[:, 0] * 9)) - .018)
    d = smin(d, b, .006)
    d = smin(d, ell(q, V3(0, .515, -.265), V3(.030, .030, .020)), .006)
    d = smin(d, kapsel(q, V3(0, .02, -.05), V3(0, .16, -.07), .085, .070), .03)
    d = smin(d, _kette(m, [(0, .02, -.09), (.12, .035, -.07), (.20, .02, -.03)], [.036, .034, .022], .02) - grat(q[:, 0] * 90) * .005, .02)
    return np.maximum(d, np.maximum(p[:, 2] - .012, -p[:, 1]))


_mutter = Bekleidet(47, haar='lang', armr=(V3(.215, .570, -.03), V3(.110, .520, -.215)), arml=(V3(-.215, .580, -.02), V3(-.150, .500, -.200)), neig=.30, dreh=.30, schleier=(V3(.16, .60, .06), V3(.20, .40, .04)))
_kleine = Kittelkind(53, 1, armr=(V3(.15, .58, -.05), V3(.05, .66, -.15)), arml=(V3(-.16, .54, -.02), V3(-.10, .50, -.13)), dreh=-.35, neig=-.05)


def _stein(p):
    """Keilstein hinter der Gruppe, unten mit Blatt"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    b = .25 + .13 * np.clip(y / 1.0, 0, 1)
    d = np.maximum(np.maximum(np.abs(x) - b, np.maximum(-y, y - 1.02)), -.115 - z) * .9
    d = smin(d, kasten(p, V3(0, .20, -.13), (.27, .035, .10), .015), .01)
    m = _m(p)
    for e, w in (((0, .0), .075), ((.12, .03), .06), ((.21, .10), .05)):
        d = smin(d, blatt(m, (0, .22), e, w, -.150, .030, 4), .010)
    return d


_anna = Relief((-.46, -.03, -.52), (.46, 1.10, .02), [(_mutter, (.06, .20, -.29), .05, .80), (_kleine, (-.20, .23, -.36), .30, .52)], _stein, .74, 15000, 150)


# ---------------------------------------------------------------- Giebelkreuz
def _kreuz(p):
    """schweres Steinkreuz mit runden Armenden, an das sich eine verhüllte Gestalt lehnt; links am Fuß eine Volute"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    r = .016 * np.sin(x * 9 + 2 * y) * np.sin(y * 11) * np.sin(z * 12 + 1)            # verwitterte Kanten
    d = kasten(p, V3(0, 1.45, .02), (.20, 1.45, .15), .035)
    d = np.minimum(d, kasten(p, V3(0, 2.18, .02), (.72, .175, .15), .035))
    for c in (V3(.72, 2.18, .02), V3(-.72, 2.18, .02), V3(0, 2.86, .02)):
        q = p - c
        d = smin(d, np.maximum(np.hypot(q[:, 0], q[:, 1]) - .215, np.abs(q[:, 2]) - .15) * .95, .03)
    d = d - r * .6
    # Gestalt rechts, den Kopf an den Stamm gelehnt, der Arm greift um das Kreuz
    f = grat(x * 26 + 7 * y + 1) * .020 + grat(x * 15 - 9 * y) * .014
    g = _kette(p, [(-.52, .02, -.10), (-.50, .45, -.13), (-.46, .85, -.12), (-.40, 1.22, -.08)], [.30, .26, .205, .19], .10)
    g = smin(g, _kette(p, [(-.60, .10, -.16), (-.52, .62, -.25), (-.44, .92, -.16)], [.13, .14, .10], .08), .08) - f
    g = smin(g, ell(p, V3(-.255, 1.56, -.11), V3(.125, .165, .145)) - grat(y * 40 + x * 22) * .006, .05)
    g = smin(g, kapsel(p, V3(-.37, 1.30, -.06), V3(-.27, 1.50, -.09), .15, .13), .06)
    g = smax(g, -ell(p, V3(-.225, 1.535, -.265), V3(.060, .085, .055)), .03)                      # Gesicht im Schatten des Tuchs
    g = smin(g, _kette(p, [(-.42, 1.28, -.15), (-.20, 1.20, -.27), (.10, 1.36, -.235), (.235, 1.44, -.12)], [.100, .085, .070, .050], .05) - f * .4, .04)
    g = smin(g, _kette(p, [(-.50, 1.25, .06), (-.62, .80, .06), (-.72, .20, .02)], [.13, .13, .15], .08) - f, .08)
    d = smin(d, g, .03)
    # Volute und Fels am Fuß
    v = np.maximum(np.hypot(x - .50, y - .34) - .30, np.abs(z + .0) - .17) * .9
    v = smin(v, linie(p, spirale(.50, .34, .26, 2.2, 9.5, 30, .85), .050, .025, -.17), .02)
    v = smin(v, _kette(p, [(.24, .55, 0), (.20, .85, 0), (.19, 1.10, 0)], [.17, .11, .05], .06), .05)
    d = smin(d, v - r, .04)
    d = smin(d, kasten(p, V3(-.02, .02, -.02), (.92, .13, .28), .05) - r * 1.5, .05)
    return np.maximum(d, -y - .06)


# ---------------------------------------------------------------- Giebelfeld des Turms
def _giebel(p):
    """Kleeblattkreuz zwischen auslaufenden Ranken"""
    m = _m(p)
    q = p - V3(0, .40, -.045)
    d = np.minimum(kasten(q, V3(0, 0, 0), (.050, .33, .040), .010), kasten(q, V3(0, .07, 0), (.235, .050, .040), .010))
    for c in ((0, .36), (.26, .07), (-.26, .07), (0, -.33)):
        for a in (0, PI / 2, PI, -PI / 2):
            d = smin(d, ell(q, V3(c[0] + .045 * math.cos(a), c[1] + .045 * math.sin(a), 0), V3(.050, .050, .042)), .012)
    ra = glatt([(.10, .06), (.42, .16), (.62, .40), (.86, .46), (1.08, .28), (1.34, .12), (1.62, .20), (1.84, .32), (2.08, .22), (2.34, .10), (2.60, .11)])
    d = smin(d, linie(m, ra, .034, .012, -.030), .010)
    for cx, cy, r, a, dr in ((.46, .43, .165, -1.5, 7.4), (.86, .23, .150, 1.5, -7.0), (1.28, .33, .125, -1.4, 6.8), (1.66, .10, .090, 1.5, -6.4), (2.04, .13, .075, -1.4, 6.0)):
        d = smin(d, linie(m, spirale(cx, cy, r, a, dr, 20), .024, .012, -.030), .008)
        d = smin(d, ell(m, V3(cx, cy, -.045), V3(.036, .036, .030)), .006)
    d = _teil(d, m, (.08, -.04, -.12), (2.72, .72, .02), lambda s: laub(s, ra, .16, .040, 9, -.035, 26), .007)
    d = np.minimum(d, np.maximum(np.maximum(y_dach(m), -p[:, 1]), np.abs(p[:, 2]) - .008))       # dünner Grund
    return np.maximum(np.maximum(d, p[:, 2] - .008), np.maximum(y_dach(m), -p[:, 1] - .02))


def y_dach(m):
    """über der Dachschräge des Giebels"""
    return (m[:, 1] - .92 + .255 * m[:, 0]) * .96


FIG = {'ak_relief_c': _relief_c, 'ak_relief_e': _relief_e, 'ak_anna': _anna}
for _n, (_f, _t, _z) in {
    'ak_kap': (R_((-.84, -.02, -.70), (.84, 1.22, .03), _kapitell_(.545, .28)), 4000, 150),
    'ak_kap_s': (R_((-.56, -.02, -.56), (.56, 1.22, .03), _kapitell_(.270, .14)), 3000, 130),
    'ak_konsole': (R_((-.30, -.02, -.34), (.30, .88, .02), _konsole), 3000, 130),
    'ak_gehaenge': (R_((-.97, -.30, -.26), (.97, .54, .02), _gehaenge), 6000, 120),
    'ak_kopf': (R_((-.27, -.01, -.38), (.27, .66, .02), _kopf), 4000, 130),
    'ak_kreuz': (R_((-1.02, -.08, -.50), (1.02, 3.12, .32), _kreuz), 9000, 150),
    'ak_giebel': (R_((-2.80, -.03, -.14), (2.80, .96, .02), _giebel), 11000, 110),
}.items():
    _f.tris, _f.nz = _t, _z
    FIG[_n] = _f
_relief_c.tris = _relief_e.tris = 22000
_relief_c.nz = _relief_e.nz = 190
