"""Figuren des Denkmals für Friedrich August II. auf dem Neumarkt (Ernst Hähnel, 1867): der stehende König und die vier sitzenden Tugenden.

Abstandsfunktionen wie in figuren.py: Höhe 1 = Scheitel, Blick nach -z, +x ist die rechte Körperseite. Haltung und Beiwerk nach Fotos.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, kasten, grat, rot_y
from figuren_alt import kopf_, Sitzfigur, Gruppe, Kranz, Tafel, Schwert, Zottel
from figuren_rh import T_

PI = math.pi


def _ab(p, a, b):
    """Anteil auf der Strecke a-b und Abstand quer dazu"""
    e = b - a
    t = np.clip(((p - a) @ e) / (e @ e), 0, 1)
    return t, p - a - t[:, None] * e


class StandKoenig:
    """König in Uniform mit Hermelinkragen und langem Mantel: Standbein links, die Rechte hängt mit einer Schriftrolle herab, die Linke fasst
    in Hüfthöhe den Säbelgriff, über den Unterarm fällt der Mantel in Stufen bis unter das Knie. Der Kopf wendet sich zur rechten Schulter."""

    def __init__(self, seed=0):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 12)
        self.lo, self.hi = V3(-.30, -.012, -.24), V3(.27, 1.03, .27)

    def __call__(self, p):
        ph = self.ph
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        # lange Hosen, Stiefelspitzen; das rechte Bein ist vorgesetzt und nach außen gedreht
        d = np.full(len(p), 9.0)
        for h, k, f, s, o in ((V3(.052, .50, .0), V3(.080, .285, -.050), V3(.098, .040, -.040), V3(.122, .020, -.105), .3), (V3(-.050, .50, .012), V3(-.052, .285, -.004), V3(-.050, .040, .020), V3(-.058, .020, -.052), 1.7)):
            q = smin(kapsel(p, h, k, .069, .048), kapsel(p, k, f, .047, .036), .022)
            # Zugfalten in Schritt und Kniekehle, am Schaft liegt der Stoff glatt
            q = q - .0035 * grat(y * 58 + 22 * x + o) * np.exp(-((y - .40) / .10) ** 2) - .002 * grat(y * 90 - 30 * x + o) * np.exp(-((y - .10) / .05) ** 2)
            q = smin(q, kapsel(p, f + V3(0, -.012, .012), s, .027, .021), .012)
            d = smin(d, np.maximum(q, .002 - y), .012)
        # Rumpf im zugeknöpften Rock, Feldbinde, Knopfreihe
        r = ell(p, V3(0, .660, -.002), V3(.094, .180, .074))
        r = smin(r, ell(p, V3(0, .535, .004), V3(.088, .075, .074)), .03)
        r = smin(r, kapsel(p, V3(-.100, .790, .008), V3(.100, .790, .008), .050), .05)
        r = r - .0025 * grat(y * 70 + 40 * np.abs(x) + ph[0]) * (x > .02)
        d = smin(d, r, .02)
        d = smin(d, np.maximum(np.abs(np.hypot(x / 1.22, z + .002) - .073) - .007, np.abs(y - .608) - .016) - .0015 * grat(y * 420), .004)
        ky = np.clip(np.round((y - .650) / .036), 0, 3) * .036 + .650
        d = np.minimum(d, np.sqrt((x - .006) ** 2 + (y - ky) ** 2 + (z + .073) ** 2) - .0068)
        # hoher gestickter Stehkragen
        ha = V3(.004, .850, .000)
        k = np.maximum(np.abs(np.hypot(x - .004, (z + .001) * .95) - .040 - .10 * np.maximum(0, y - .84)) - .008, np.abs(y - .853) - .027)
        k = np.maximum(k, .012 - np.abs(x - .010) - np.maximum(0, z + .01) * 3) - .0012 * np.sin(np.arctan2(x, -z) * 26) * np.sin(y * 420)
        d = smin(d, np.minimum(k, kapsel(p, ha - V3(0, .04, 0), ha + V3(0, .035, 0), .034, .032)), .004)
        # Kopf mit seitlich gelegtem Haar, dessen Strähnen über das Ohr nach vorn laufen
        c = V3(.004, .938, -.010)
        d = smin(d, kopf_(p, c, .02, .50, .0, 'glatt', 0, 1.08), .008)
        h = rot_y(p - c, .50) / 1.08
        s = grat(h[:, 1] * 120 + 95 * h[:, 2] + 30 * np.abs(h[:, 0]) + ph[1]) * .0040
        haar = np.maximum(ell(h, V3(0, .018, .012), V3(.0545, .0600, .0600)), -(h[:, 2] + .022 + .30 * np.maximum(0, h[:, 1] - .03) + .55 * np.minimum(0, h[:, 1] - .005)))
        for sx in (-1, 1):
            haar = smin(haar, ell(h, V3(sx * .049, .012, -.014), V3(.010, .024, .017)), .008)
            d = smin(d, ell(h, V3(sx * .050, -.010, .006), V3(.007, .015, .010)) * 1.08, .003)
        d = smin(d, (haar - s) * 1.08, .005)
        # rechter Arm hängt, Aufschlag bestickt, die Hand hält die Rolle
        sh, el, hd = V3(.126, .782, .010), V3(.176, .640, .026), V3(.160, .500, -.040)
        t, _ = _ab(p, el, hd)
        a = smin(kapsel(p, sh, el, .045, .037), kapsel(p, el, hd + V3(0, .02, .005), .036, .026) - .004 * (np.abs(t - .74) < .15), .012)
        a = a - .002 * grat(y * 110 + 50 * x + ph[2]) * (t < .2)
        a = smin(a, ell(p, hd, V3(.021, .029, .025)), .010)
        for i in range(3):
            a = smin(a, kapsel(p, hd + V3(-.012 + .008 * i, -.012, -.016), hd + V3(-.014 + .009 * i, -.040, -.012), .0075, .006), .004)
        d = smin(d, a, .012)
        d = np.minimum(d, smax(kapsel(p, hd + V3(.004, .020, .050), hd + V3(-.004, -.034, -.052), .0175), -kapsel(p, hd + V3(-.004, -.034, -.056), hd + V3(-.004, -.034, -.050), .009), .002))
        # linker Arm: Ellbogen am Körper, Unterarm nach vorn, Faust am Griff
        sl, ell_, hl = V3(-.126, .782, .010), V3(-.192, .640, .022), V3(-.098, .612, -.128)
        d = smin(d, smin(kapsel(p, sl, ell_, .048, .044), kapsel(p, ell_, hl, .042, .027), .02), .012)
        d = smin(d, ell(p, hl, V3(.025, .025, .026)), .008)
        g0, g1 = hl + V3(.006, .060, -.012), hl + V3(-.012, -.040, .010)
        sa = np.minimum(kapsel(p, g0, g1, .0085), ell(p, g0 + V3(0, .006, 0), V3(.012, .013, .012)))
        sa = np.minimum(sa, kapsel(p, g1 + V3(.026, 0, -.010), g1 + V3(-.026, 0, .010), .0062))
        sa = np.minimum(sa, kapsel(p, g1, V3(-.120, .120, .030), .0105, .008))
        sa = np.minimum(sa, smin(kapsel(p, g1 + V3(.016, .0, -.018), g1 + V3(.014, -.075, -.020), .005), kapsel(p, g1 + V3(.014, -.075, -.020), g1 + V3(.014, -.108, -.020), .009, .012) - .001 * grat(np.arctan2(x - .0, z) * 9), .004))
        d = np.minimum(d, sa)
        # Mantel: Schale hinter dem Körper, vorn von der Schließe weg nach beiden Seiten geöffnet
        u = np.clip((.83 - y) / .81, 0, 1)
        zc = .012 + .034 * u
        rx, rz = .134 + .068 * u ** .8, .086 + .098 * u ** .8
        rx = rx + .046 * np.exp(-((y - .640) / .15) ** 2)
        th = np.arctan2(x, -(z - zc))
        f = (grat(8 * th + ph[3] + 1.8 * u) * .6 + grat(13 * th + ph[4] - 2.2 * u) * .4) * .022 * u ** .6
        rr = (np.hypot(x / rx, (z - zc) / rz) - 1) * np.minimum(rx, rz) - f
        kr = np.interp(y, [0, .30, .52, .66, .76, .82], [2.25, 2.15, 2.0, 1.72, .75, .12])        # Kante auf der rechten Seite
        kl = np.interp(y, [0, .30, .52, .60, .70, .82], [1.75, 1.70, 1.60, .95, .42, .06])        # über dem linken Arm
        ka = np.where(th > 0, kr - th, kl + th) * .14
        m = smax(np.abs(rr + .004 * u) - .011 - .008 * u, ka, .010)                # an den Falten liegt der Stoff schräg, deshalb nach unten dicker
        m = np.maximum(np.maximum(m, y - .835), .004 - y) * .8
        # Stoff über dem linken Unterarm, darunter hängt er in zwei Lagen mit schrägen Säumen
        fa = .005 * grat(((p - sl) @ (ell_ - sl)) * 520 + 40 * x + ph[5])
        m = smin(m, kapsel(p, sl, ell_, .060, .058) - fa, .02)
        m = smin(m, kapsel(p, ell_, ell_ + (hl - ell_) * .72, .058, .046) - fa, .02)
        a, e = ell_ + V3(-.012, 0, .02), hl + V3(-.018, 0, .040)
        ax = (e - a) * V3(1, 0, 1)
        L = np.linalg.norm(ax)
        ax = ax / L
        qn = np.array([-ax[2], 0, ax[0]])
        for n, (saum, schr, vs) in enumerate(((.415, .10, .0), (.265, -.16, -.020))):
            q = p - a
            s_, w_ = q @ ax, q @ qn - vs
            fl = (grat(s_ * 78 + 3 * y + ph[6 + n]) * .6 + grat(s_ * 47 - 5 * y + ph[8 + n]) * .4) * (.009 + .019 * np.clip((.62 - y) / .35, 0, 1))
            hem = saum + schr * (s_ / L - .5) + .022 * np.sin(s_ * 60 + ph[7])
            bahn = np.maximum(np.abs(w_ + fl) - .017, np.maximum(np.maximum(-.02 - s_, s_ - L - .012), np.maximum(hem - y, y - .64)))
            m = smin(m, bahn * .62, .012)
        d = np.minimum(d, m)
        # Hermelinkragen: kurze Schulterlage mit Schwänzchen am Saum, rechts zurückgeschlagen
        ks = smin(kapsel(p, V3(-.112, .782, .010), V3(.108, .784, .012), .064), ell(p, V3(0, .800, .016), V3(.098, .062, .078)), .03)
        saum = .752 + .020 * np.cos(th * 1.0) - .030 * (th < 0) * np.clip(-th, 0, 1.2)
        ks = np.maximum(np.maximum(ks - .002 * np.sin(x * 210) * np.sin(z * 190), saum - y), np.where(th > 0, .55 - th, .10 + th) * .10)
        ks = np.maximum(ks, .046 - np.hypot(x - .004, z))
        d = np.minimum(d, ks)
        for w in (-2.6, -1.9, -1.35, -.85, -.42, .9, 1.45, 2.0, 2.7):
            o = V3(.150 * math.sin(w), .752 + .020 * math.cos(w) - .030 * (w < 0) * min(-w, 1.2), .010 - .078 * math.cos(w))
            d = np.minimum(d, kapsel(p, o + V3(0, .004, 0), o - V3(0, .026, 0), .0055, .0025))
        # Schließe mit Kette, Ordenskreuz und Bruststern
        d = np.minimum(d, ell(p, V3(.006, .800, -.080), V3(.022, .010, .010)))
        d = np.minimum(d, np.minimum(kapsel(p, V3(.006, .792, -.084), V3(.010, .748, -.086), .0045), ell(p, V3(.010, .738, -.086), V3(.010, .013, .008))))
        q = p - V3(-.066, .735, -.094)
        w = np.arctan2(q[:, 1], q[:, 0])
        d = np.minimum(d, np.maximum(np.hypot(q[:, 0], q[:, 1]) - .021 - .006 * np.cos(w * 8), np.abs(q[:, 2] - .2 * np.abs(q[:, 0])) - .008))
        # Der Mantel staut sich hinten auf der Platte
        return smin(d, kasten(p, V3(-.01, .0, .02), (.19, .006, .17), .004), .004)


class Loewenfell:
    """Löwenkopf als Haube über dem Scheitel der Stärke, die Mähne fällt auf die Schultern"""

    def __init__(self, c):
        self.c = c
        self.lo, self.hi = c - V3(.17, .30, .15), c + V3(.17, .13, .20)

    def __call__(self, p):
        h = p - self.c
        x, y, z = h[:, 0], h[:, 1], h[:, 2]
        th = np.arctan2(x, y)
        lo = .010 * grat(th * 13 + 50 * z + 40 * y) * np.clip((z + .06) / .06, 0, 1)
        d = smax(ell(h, V3(0, .018, .020), V3(.082, .082, .086)) - lo, -(z + .030 + .50 * (y - .03)), .006)
        d = smin(d, ell(h, V3(0, .072, -.040), V3(.034, .024, .046)), .016)                     # Schnauze über der Stirn
        for sx in (-1, 1):
            d = smin(d, ell(h, V3(sx * .050, .086, .006), V3(.014, .016, .010)), .006)
            d = smin(d, kapsel(h, V3(sx * .072, -.01, .012), V3(sx * .105, -.17, .020), .030, .040) - lo, .02)
        return smin(d, ell(h, V3(0, -.11, .075), V3(.115, .12, .045)) - lo, .02)


class Keule:
    def __init__(self, a, b, r0, r1):
        self.a, self.b, self.r0, self.r1 = a, b, r0, r1
        self.lo, self.hi = np.minimum(a, b) - .07, np.maximum(a, b) + .07

    def __call__(self, p):
        t, q = _ab(p, self.a, self.b)
        w = np.arctan2(q[:, 0], q[:, 2])
        return kapsel(p, self.a, self.b, self.r0, self.r1) - .006 * np.maximum(0, np.sin(w * 3 + t * 21) * np.sin(t * 34)) * (1 - t)


class Block:
    """Armlehne oder Sitzstein; c = Mitte, h = halbe Maße"""

    def __init__(self, c, h):
        self.c, self.h = V3(*c), h
        self.lo, self.hi = self.c - V3(*h) - .02, self.c + V3(*h) + .02

    def __call__(self, p):
        return kasten(p, self.c, self.h, .006)


_S, _G = Sitzfigur, lambda teile, tris: (lambda g: T_(tuple(g.lo), tuple(g.hi), g, tris))(Gruppe(teile, platte=(.225, .022, .275)))
_o = (0, 0, 0)
_K = StandKoenig(171)
FIG = {
    'fa_koenig': T_(tuple(_K.lo), tuple(_K.hi), _K, 17000),
    # Frömmigkeit: verschleiert, das Kreuz lehnt aus dem Schoß gegen die rechte Schulter, die Linke liegt auf der Armlehne
    'fa_fromm': _G([(_S(172, neig=.10, armr=(V3(.215, .585, -.03), V3(.095, .505, -.205)), arml=(V3(-.215, .610, -.02), V3(-.150, .655, -.175)), knie=(.0, .01), schleier=(V3(.110, .72, .080), V3(.150, .46, .070)), fels=False), (0, .02, 0), 0, 1),
                    (Kranz(None, staebe=(((.030, .455, -.235), (.215, .835, -.150), .0125), ((.120, .800, -.190), (.258, .728, -.140), .0125))), _o, 0, 1),
                    (Block((-.200, .540, -.075), (.038, .085, .095)), _o, 0, 1)], 9000),
    # Gerechtigkeit: das Schwert ragt über das rechte Knie, die Linke ruht auf der hochkant gestellten Gesetzestafel
    'fa_gerecht': _G([(_S(173, haar='lang', neig=.12, dreh=.12, armr=(V3(.225, .590, -.02), V3(.165, .505, -.200)), arml=(V3(-.225, .650, -.01), V3(-.155, .735, -.150)), knie=(.02, .0), fels=False), (0, .02, 0), 0, 1),
                      (Schwert(V3(.150, .480, -.150), V3(.235, .800, -.480), .020, V3(0, 1, 1)), _o, 0, 1),
                      (Tafel(V3(-.150, .595, -.170), (.078, .125, .022), .06, .10, False), _o, 0, 1)], 9000),
    # Weisheit: Sternendiadem, aufgeschlagenes Buch auf den Knien, die Rechte weist nach vorn
    'fa_weise': _G([(_S(174, haar='lang', neig=.05, dreh=.05, armr=(V3(.240, .625, -.07), V3(.262, .675, -.270)), arml=(V3(-.220, .590, -.02), V3(-.160, .535, -.200)), knie=(.0, .0), fels=False), (0, .02, 0), 0, 1),
                    (Tafel(V3(.088, .528, -.215), (.092, .068, .011), PI / 2 - .10, .0, False), _o, 0, 1), (Tafel(V3(-.088, .528, -.215), (.092, .068, .011), PI / 2 - .10, .0, False), _o, 0, 1),
                    (Kranz(None, staebe=tuple(((0, 1.012, -.030), (.030 * math.sin(i * PI / 3), 1.012 + .030 * math.cos(i * PI / 3), -.030), .0045) for i in range(6)) + tuple(((.062 * math.sin(a), .972, .026 - .062 * math.cos(a)), (.062 * math.sin(a + .5), .972, .026 - .062 * math.cos(a + .5)), .010) for a in np.arange(-1.5, 1.3, .5))), _o, 0, 1),
                    (Zottel(V3(-.115, .800, .040), V3(-.170, .37, .030)), _o, 0, 1)], 9000),
    # Stärke: Löwenfell über dem Haupt, die Rechte auf der Keule, die Linke auf das Knie gestützt
    'fa_stark': _G([(_S(175, haar='locken', neig=.05, dreh=-.12, armr=(V3(.215, .610, -.02), V3(.150, .640, -.190)), arml=(V3(-.265, .600, .010), V3(-.165, .495, -.185)), knie=(.0, .02), fels=False), (0, .02, 0), 0, 1),
                    (Loewenfell(V3(.0, .930, .030)), _o, 0, 1), (Keule(V3(.165, .060, -.250), V3(.148, .660, -.195), .040, .018), _o, 0, 1)], 9000),
}
