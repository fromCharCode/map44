"""Bauplastik des Neumarkts als Abstandsfelder: Johanneum (Putten, Rüstungen, Königswappen, Tierköpfe, Reiterrelief, Rankenfelder).

Bauweise und Maße wie figuren_alt.py: Höhe etwa 1, Blick nach -z, +x ist die rechte Hand der Figur. Reliefs haben ihre Rückseite bei z = 0.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, rot_x, rot_y, rot_z, kasten, grat
from figuren_alt import kopf_, Gruppe, Schwinge, Haarkranz


def linie(p, P, r0, r1=None, z=0.0, tief=1.0):
    """Abstand zu einem Linienzug P [(x, y)] in der Ebene z, Radius von r0 nach r1; tief staucht die Tiefe (flaches Relief)"""
    P = np.array(P, float)
    r1 = r0 if r1 is None else r1
    n = len(P) - 1
    q = np.stack([p[:, 0], p[:, 1]], 1)
    zz = ((p[:, 2] - z) / tief) ** 2
    d = np.full(len(p), 9.0)
    for i in range(n):
        a, e = P[i], P[i + 1] - P[i]
        t = np.clip(((q - a) @ e) / max(1e-9, e @ e), 0, 1)
        r = r0 + (r1 - r0) * (i + t) / n
        d = np.minimum(d, np.sqrt(((q - a - t[:, None] * e) ** 2).sum(1) + zz) - r)
    return d


def spirale(cx, cy, r, a0, dreh, n=16, eng=.80):
    """Volute: von außen (r) nach innen"""
    t = np.linspace(0, 1, n)
    return [(cx + r * (1 - eng * u) * math.cos(a0 + dreh * u), cy + r * (1 - eng * u) * math.sin(a0 + dreh * u)) for u in t]


def blattwerk(p, c, r, w, n=5, z=0.0):
    """gelappter Blattfächer: Mitte c, Radius r, Richtung w (Winkel der Mittelrippe)"""
    x, y = p[:, 0] - c[0], p[:, 1] - c[1]
    a = np.arctan2(y, x) - w
    a = np.arctan2(np.sin(a), np.cos(a))
    R = np.hypot(x, y)
    rand = r * (.62 + .38 * np.abs(np.cos(a * n * .5))) * np.clip(1.25 - np.abs(a) / 1.5, 0, 1)
    return np.maximum((R - rand) * .6, np.abs(p[:, 2] - z) - r * .16 * (.4 + .6 * np.abs(np.cos(a * n * .5))) * np.clip(1.2 - R / r, .2, 1))


class Frucht:
    """Bündel aus Äpfeln, Birnen und Blättern (flach vor der Wand); Mitte c, Halbmesser r"""

    def __init__(self, seed, c, r, n=15, blatt=6):
        rng = np.random.default_rng(seed)
        self.c, self.r = V3(*c), r
        w = rng.uniform(0, 6.283, n)
        q = np.sqrt(rng.uniform(0, 1, n))
        self.k = [(self.c + V3(q[i] * math.cos(w[i]) * r * .72, q[i] * math.sin(w[i]) * r * .60, -r * (.25 + .50 * (1 - q[i] ** 2))), r * rng.uniform(.20, .30)) for i in range(n)]
        self.b = [(self.c[:2] + V3(math.cos(a), math.sin(a) * .8, 0)[:2] * r * .55, a) for a in np.linspace(0, 6.283, blatt, endpoint=False) + rng.uniform(0, 1)]

    def __call__(self, p):
        d = np.full(len(p), 9.0)
        m = np.abs(p - self.c).max(1) < self.r * 2.2
        if not m.any():
            return d
        q = p[m]
        e = np.full(len(q), 9.0)
        for c, r in self.k:
            e = np.minimum(e, np.linalg.norm(q - c, axis=1) - r)
        for c, a in self.b:
            e = np.minimum(e, blattwerk(q, c, self.r * .72, a, 5, -self.r * .10))
        d[m] = e
        return d


# ---------------------------------------------------------------- Putten
class Kind:
    """stehendes Kind mit Lendentuch, vier Köpfe hoch; s = Standbein, Arme als (Ellbogen, Hand), beine überschreibt (Knie, Fuß) je Seite"""

    def __init__(self, seed=0, s=1, armr=None, arml=None, neig=.15, dreh=0.0, roll=0.0, haar='locken', beine=None, umhang=False, tuch=True, platte=True):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 8)
        self.s, self.neig, self.dreh, self.roll, self.haar, self.umhang, self.tuch, self.platte = s, neig, dreh, roll, haar, umhang, tuch, platte
        self.r = armr or (V3(.170, .52, -.02), V3(.09, .47, -.13))
        self.l = arml or (V3(-.170, .52, -.02), V3(-.06, .50, -.14))
        b = {1: (V3(.060, .205, -.015), V3(.058, .042, .016)), -1: (V3(-.060, .205, -.015), V3(-.058, .042, .016))}
        b[-s] = (V3(-s * .088, .215, -.070), V3(-s * .102, .042, -.005))
        self.b = b if beine is None else dict(zip((1, -1), beine))
        P = [q for a in (self.r, self.l, self.b[1], self.b[-1]) for q in a]
        self.lo, self.hi = np.minimum(np.min(P, 0) - .10, V3(-.22, -.01, -.22)), np.maximum(np.max(P, 0) + .10, V3(.22, 1.02, .20))

    def __call__(self, p):
        s, ph = self.s, self.ph
        be, br = V3(s * .016, .405, .004), V3(-s * .004, .590, .006)
        d = ell(p, be, V3(.094, .078, .080))
        d = smin(d, ell(p, V3(s * .010, .492, -.020), V3(.090, .088, .084)), .040)
        d = smin(d, ell(p, br, V3(.098, .086, .070)), .040)
        d = smin(d, kapsel(p, br + V3(-.086, .056, .004), br + V3(.086, .056, .004), .038), .035)
        for sx in (-1, 1):
            d = smin(d, ell(p, br + V3(sx * .042, .012, -.050), V3(.042, .034, .026)), .018)
            hu = be + V3(sx * .046, -.022, 0)
            kn, fu = self.b[sx]
            d = smin(d, kapsel(p, hu, kn, .066, .046), .030)
            d = smin(d, ell(p, hu * .55 + kn * .45 + V3(sx * .010, 0, -.004), V3(.056, .070, .058)), .024)
            d = smin(d, kapsel(p, kn, fu, .043, .029), .016)
            d = smin(d, ell(p, kn * .60 + fu * .40 + V3(sx * .004, 0, .010), V3(.040, .056, .042)), .016)
            v = fu - kn
            zeh = V3(0, -.020, -.036) if abs(v[1]) > .08 else V3(0, -.03, .02)
            d = smin(d, ell(p, fu + zeh, V3(.028, .021, .052)), .014)
        for sx, (el, ha) in ((1, self.r), (-1, self.l)):
            sh = br + V3(sx * .114, .050, .006)
            d = smin(d, ell(p, sh, V3(.044, .046, .044)), .020)
            d = smin(d, kapsel(p, sh, el, .040, .033), .018)
            d = smin(d, kapsel(p, el, ha, .035, .023), .012)
            d = smin(d, ell(p, ha + (ha - el) * .10, V3(.027, .029, .025)), .010)
        ko = V3(-self.roll * .07, .838 - .02 * self.neig, -.012 - .10 * self.neig)
        d = smin(d, kapsel(p, br + V3(0, .075, 0), ko - V3(0, .06, 0), .044, .044), .024)
        d = smin(d, kopf_(p, ko, self.neig, self.dreh, self.roll, 'locken' if self.haar == 'hut' else self.haar, ph[0], 1.80), .014)
        h = rot_y(rot_x(rot_z(p - ko, self.roll), self.neig), self.dreh)
        for sx in (-1, 1):                               # Pausbacken
            d = smin(d, ell(h, V3(sx * .044, -.036, -.064), V3(.042, .040, .034)), .026)
        if self.haar == 'hut':                           # breiter Hut mit hängender Krempe
            r = np.hypot(h[:, 0], h[:, 2] - .008)
            k = np.maximum(np.abs(h[:, 1] - .070 + .42 * np.maximum(r - .085, 0) + .010 * np.sin(np.arctan2(h[:, 0], h[:, 2]) * 3 + ph[1])) - .010, r - .195)
            kr = np.maximum(np.hypot(r, np.maximum(h[:, 1] - .06, 0) * .85) - .108, .060 - h[:, 1])
            d = smin(d, smin(k * .8, kr, .014), .006)
        if self.haar == 'locken':
            rng = np.random.default_rng(int(ph[0] * 1000))
            for i in range(20):
                a, e = rng.uniform(-2.5, 2.5), rng.uniform(-.25, 1.2)
                c = V3(math.sin(a) * math.cos(e) * .104, .018 + math.sin(e) * .108, .012 + math.cos(a) * math.cos(e) * .100)
                d = smin(d, np.linalg.norm(h - c, axis=1) - rng.uniform(.020, .029), .006)
        if self.tuch:
            th = np.arctan2(p[:, 0] - be[0], -p[:, 2])
            r = np.hypot((p[:, 0] - be[0]) / .112, p[:, 2] / .098)
            f = grat(5 * th + 70 * p[:, 1] + ph[2]) * .006
            m = .385 - .020 * np.cos(th) + .014 * np.sin(th + ph[3])
            d = smin(d, np.maximum(np.abs((r - 1) * .10) - .008 - f, np.abs(p[:, 1] - m) - .036), .018)
            d = smin(d, kapsel(p, V3(be[0] - .008, .385, -.092), V3(be[0] + .016, .285, -.092), .034, .018) - grat(p[:, 0] * 150 + ph[4]) * .005, .020)
        if self.umhang:
            x, y = p[:, 0], p[:, 1]
            b = .135 + .075 * np.clip((.66 - y) / .5, 0, 1)
            f = (grat(38 * x + ph[5] + 3 * y) * .6 + grat(22 * x - 7 * y + ph[6]) * .4) * .022
            tu = np.maximum(np.maximum(np.abs(p[:, 2] - .082 + 2.6 * x * x * np.clip((y - .2) / .5, 0, 1)) - .020 - f, np.abs(x) - b), np.maximum(y - .70, .10 - y))
            d = smin(d, tu, .016)
            d = smin(d, kapsel(p, V3(-.115, .655, -.012), V3(.075, .625, -.075), .032, .028) - grat(60 * x + 40 * y) * .006, .018)
        if not self.platte:
            return d
        return np.minimum(d, kasten(p, V3(0, .008, .0), (.150, .016, .130), .006))


class Teil:
    """Beiwerk aus einer Funktion mit Hüllquader"""

    def __init__(self, lo, hi, f):
        self.lo, self.hi, self.f = V3(*lo), V3(*hi), f

    def __call__(self, p):
        return self.f(p)


def _loewenkasten(p):
    """kleine Schandmaske auf einem Kasten, die der Knabe mit Hut im Arm hält"""
    q = p - V3(.135, .50, -.135)
    d = kasten(q, V3(0, .10, 0), (.046, .052, .044), .008)
    for sx in (-1, 1):
        d = smax(d, -ell(q, V3(sx * .020, .122, -.048), V3(.012, .010, .012)), .004)
        d = smin(d, ell(q, V3(sx * .032, .150, -.030), V3(.014, .014, .016)), .006)
    d = smax(d, -kasten(q, V3(0, .078, -.050), (.032, .010, .014), .003), .004)
    d = smin(d, ell(q, V3(0, .104, -.050), V3(.012, .012, .012)), .006)
    d = smin(d, kapsel(q, V3(0, .05, 0), V3(-.012, -.055, .0), .026, .032), .010)
    return np.minimum(d, kasten(q, V3(-.014, -.105, 0), (.042, .048, .040), .006))


def _kruke(p):
    """bauchige Flasche mit Knauf"""
    q = rot_z(p - V3(-.085, .50, -.140), -.10)
    r = np.hypot(q[:, 0], q[:, 2])
    yy = [-.13, -.11, -.085, -.02, .06, .11, .135, .175, .20]
    rr = [.0, .046, .046, .060, .048, .026, .024, .036, .0]
    return np.maximum((r - np.interp(q[:, 1], yy, rr)) * .75, np.abs(q[:, 1] - .035) - .165)


def _stamm(p):
    """Baumstumpf im Rücken, stützt die freie Figur"""
    a = np.arctan2(p[:, 0] + .07, p[:, 2] - .11)
    return np.maximum((np.hypot(p[:, 0] + .07, p[:, 2] - .11) - .060 - .05 * np.clip(.16 - p[:, 1], 0, 1) - .007 * np.sin(a * 5 + p[:, 1] * 9)) * .85, np.maximum(p[:, 1] - .36, -p[:, 1]))


def _rundschild(cx, cy, cz, r, a):
    def f(p):
        q = rot_y(p - V3(cx, cy, cz), a)
        h = np.hypot(q[:, 0], q[:, 1])
        d = np.maximum(h - r, np.abs(q[:, 2] - .9 * h * h / r * .3) - .012 - .008 * (np.abs(h - r * .88) < r * .08)) * .85
        return smin(d, ell(q, V3(0, 0, -.012), V3(r * .25, r * .25, .025)), .01)
    return f


def _keule(p):
    d = kapsel(p, V3(.02, .06, -.19), V3(.055, .44, -.16), .012, .014)
    return np.minimum(d, kapsel(p, V3(.055, .44, -.16), V3(.062, .52, -.155), .034, .026) - .008 * np.sin(p[:, 1] * 120) * np.sin(p[:, 0] * 120))


# ---------------------------------------------------------------- Rüstungen und Wappen
class Harnisch:
    """leere antike Rüstung als Attikafigur: Muskelpanzer, Lederstreifen, Federhelm, Köcher und Beil an den Seiten"""

    def __init__(self, seed=0, s=1):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 6)
        self.s = s
        self.lo, self.hi = V3(-.34, -.01, -.28), V3(.34, 1.06, .26)

    def __call__(self, p):
        ph = self.ph
        p = p * V3(self.s, 1, 1)
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        th = np.arctan2(x, -z)
        r = np.hypot(x / 1.18, z / .92)
        k = np.interp(y, [.18, .30, .38, .46, .56, .63, .67, .70], [.150, .132, .110, .112, .132, .122, .085, .050])
        d = np.maximum((r - k) * .8, np.maximum(.22 - y, y - .70))
        for sx in (-1, 1):
            d = smin(d, ell(p, V3(sx * .058, .585, -.092), V3(.056, .040, .028)), .018)
        d = smin(d, ell(p, V3(0, .43, -.098), V3(.050, .055, .020)), .020)
        # zwei Lagen Lederstreifen, darunter der Rock
        for y0, y1, r0, dr, n in ((.20, .345, .168, .10, 9), (.075, .235, .192, .14, 7)):
            rr = r0 + dr * np.clip(y1 - y, 0, 1)
            st = np.abs(np.sin(th * n + y0 * 20))
            d = smin(d, np.maximum(np.abs(r - rr) - .012 - .006 * (st > .25), np.maximum(y0 + .018 * (st < .25) - y, y - y1)) * .85, .006)
        d = smin(d, np.maximum(np.abs(r - .152) - .012, np.abs(y - .352 + .02 * np.cos(th)) - .016), .008)
        # Löwenköpfe als Achselstücke, abgeschnittene Armstreifen
        d = smin(d, ell(m, V3(.150, .640, .0), V3(.060, .056, .062)) - .006 * grat(m[:, 0] * 90 + 60 * z), .018)
        am = kapsel(m, V3(.165, .62, .0), V3(.205, .505, .0), .046, .054)
        d = smin(d, np.maximum(am - .007 * grat(np.arctan2(m[:, 0] - .19, z) * 8), .515 - y), .012)
        # Helm mit Federbusch
        c = V3(.0, .790, -.012)
        h = rot_y(p - c, .22)
        d = smin(d, kapsel(p, V3(0, .66, 0), V3(0, .75, 0), .050, .042), .02)
        he = np.maximum(ell(h, V3(0, .010, .0), V3(.074, .086, .088)), .0 - h[:, 1] - .7 * h[:, 2] - .055)
        d = smin(d, he, .010)
        d = smin(d, np.maximum(ell(h, V3(0, .022, -.078), V3(.070, .012, .048)), -1), .008)
        for sx in (-1, 1):
            d = smin(d, ell(h, V3(sx * .058, -.050, -.036), V3(.012, .044, .030)), .008)
        for i, (a, e, w) in enumerate(((V3(0, .085, .01), V3(-.01, .190, -.055), .040), (V3(0, .08, .02), V3(.055, .165, .035), .042), (V3(0, .08, .02), V3(-.055, .165, .045), .042), (V3(0, .06, .05), V3(.0, .06, .125), .045))):
            d = smin(d, kapsel(h, a, e, w * .7, w) - .007 * grat(h[:, 0] * 110 + h[:, 2] * 90 + i), .012)
        # Mantel im Rücken
        f = (grat(44 * x + ph[0]) * .6 + grat(27 * x - 6 * y + ph[1]) * .4) * .020
        d = smin(d, np.maximum(np.maximum(np.abs(z - .125) - .024 - f, np.abs(x) - .165 - .05 * (.7 - y)), np.maximum(y - .68, .06 - y)), .02)
        # Köcher rechts, Beil links, Schild am Boden
        q = rot_z(p - V3(.215, .43, .06), -.16)
        d = np.minimum(d, np.maximum(np.hypot(q[:, 0], q[:, 2]) - .042 - .006 * (np.abs(np.abs(q[:, 1]) - .13) < .015), np.abs(q[:, 1]) - .16))
        d = np.minimum(d, np.maximum(np.hypot(q[:, 0], q[:, 2]) - .034 - .012 * np.sin(q[:, 0] * 160), np.abs(q[:, 1] - .20) - .06))
        d = np.minimum(d, kapsel(p, V3(-.235, .06, .02), V3(-.225, .70, .05), .013))
        d = np.minimum(d, np.maximum(np.abs(np.hypot(x + .30, y - .60) - .02) - .055, np.abs(z - .045) - .010))
        d = np.minimum(d, _rundschild(-.20, .16, -.06, .135, .45)(p))
        return np.minimum(d, kasten(p, V3(0, .030, .0), (.235, .034, .185), .006))


class Ecktrophaee:
    """Kriegsgerät auf den Ecken der Attika: Harnisch mit Drachenhelm, zwei Schilde, gesenkte Fahnen, Trommel"""

    def __init__(self, s=1):
        self.s = s
        self.h = Harnisch(77, 1)
        self.lo, self.hi = V3(-.66, -.01, -.34), V3(.66, 1.08, .30)

    def __call__(self, p):
        p = p * V3(self.s, 1, 1)
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        q = (rot_y(p, .15) - V3(.02, .16, .02)) / .82
        d = np.maximum(self.h(q) * .82, .10 - y)
        # Drache auf dem Helm: Hals nach vorn, Schwinge nach hinten
        c = V3(.02, .16 + .83 * .82, .0)
        d = smin(d, kapsel(p, c + V3(0, .03, .03), c + V3(-.03, .12, -.02), .034, .028), .014)
        d = smin(d, kapsel(p, c + V3(-.03, .12, -.02), c + V3(-.075, .105, -.09), .028, .016), .010)
        d = smin(d, np.maximum(np.abs(rot_y(p - c, .5)[:, 0]) - .012, ell(p, c + V3(.05, .13, .06), V3(.10, .085, .10)) - .012 * np.sin(y * 90)), .010)
        # Fahnen: Stangen fächern hinten auseinander, das Tuch hängt in Falten
        for a, l, k in ((-.62, .86, 0.3), (.58, .82, 1.7), (-.25, .98, 2.2), (.95, .62, 3.1)):
            o, e = V3(.0, .18, .10), V3(math.sin(a) * l, .18 + math.cos(a) * l * .86, .13)
            d = np.minimum(d, kapsel(p, o, e, .012))
            f = rot_z(p - (o * .3 + e * .7), -a)
            tu = np.maximum(np.maximum(np.abs(f[:, 2] - .010 * np.sin(f[:, 0] * 40 + k)) - .020 - .012 * grat(f[:, 0] * 45 + k), np.abs(f[:, 0] - .045 * np.sign(a)) - .095 - .03 * np.sin(f[:, 1] * 9 + k)), np.abs(f[:, 1] + .08) - .20)
            d = smin(d, tu, .010)
        d = np.minimum(d, _rundschild(-.27, .235, -.10, .165, .70)(p))
        d = np.minimum(d, _rundschild(.285, .215, -.05, .150, -.75)(p))
        r = np.hypot(x - .05, z + .16)                      # Trommel und Kugeln am Fuß
        d = np.minimum(d, np.maximum(r - .105 - .010 * (np.abs(np.abs(y - .13) - .075) < .014), np.abs(y - .13) - .095))
        for c in (V3(-.13, .085, -.20), V3(.21, .085, -.17), V3(.30, .085, -.09)):
            d = np.minimum(d, np.linalg.norm(p - c, axis=1) - .052)
        return np.minimum(d, kasten(p, V3(0, .022, -.01), (.345, .026, .215), .006))


class Koenigswappen:
    """ovaler Schild in Rollwerk, zwei aufgerichtete Löwen als Halter, Königskrone; Breite 1,3 (der Schild selbst liegt im Bauwerk darüber)"""

    def __init__(self):
        self.lo, self.hi = V3(-.70, -.01, -.24), V3(.70, 1.04, .20)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        ax = m[:, 0]
        # Rollwerk um den Schild
        o = np.hypot(ax / .150, (y - .385) / .195)
        d = np.maximum((o - 1.18) * .15, np.abs(z + .02) - .060)
        d = smin(d, np.maximum(np.abs((o - 1.16) * .15) - .020, np.abs(z + .075) - .030), .012)
        for cx, cy, r in ((.185, .56, .052), (.205, .215, .050), (.120, .155, .036)):
            rr = np.hypot(ax - cx, y - cy)
            d = smin(d, np.maximum(np.abs(rr - r * .72) - r * .30, np.abs(z + .055) - .060), .012)
        d = smin(d, kapsel(m, V3(.185, .54, -.02), V3(.215, .24, -.02), .040, .046), .02)
        d = smin(d, ell(p, V3(0, .165, -.06), V3(.105, .040, .055)), .02)
        for i in range(5):                                   # Schildbild: Balken, darüber der Rautenkranz
            yb = .245 + i * .070
            d = np.minimum(d, np.maximum(np.maximum(np.abs(y - yb) - .017, np.abs(z + .078) - .012), (o - 1.0) * .15))
        d = np.minimum(d, np.maximum(linie(p, [(.10, .54), (.03, .44), (-.03, .33), (-.10, .23)], .018, .018, -.090) - .008 * np.sin(y * 95), (o - 1.0) * .15))
        # Maske und Kissen unter der Krone
        d = smin(d, ell(p, V3(0, .640, -.045), V3(.080, .070, .075)), .02)
        d = smin(d, ell(p, V3(0, .625, -.118), V3(.036, .034, .030)), .012)
        for sx in (-1, 1):
            d = smax(d, -ell(p, V3(sx * .032, .655, -.110), V3(.016, .012, .016)), .006)
        d = smin(d, ell(p, V3(0, .705, -.01), V3(.118, .038, .085)), .012)
        # Krone: Reif, acht Bügel mit Perlen, Reichsapfel mit Kreuz
        th = np.arctan2(x, z)
        r = np.hypot(x, z)
        d = smin(d, np.maximum(np.abs(r - .100 - .12 * np.clip(y - .74, 0, .06)) - .014, np.abs(y - .760) - .034), .008)
        d = np.minimum(d, np.maximum(r - .098, np.abs(y - .745) - .02))
        a8 = np.abs(np.arctan2(np.sin(4 * th), np.cos(4 * th))) / 4
        rb = np.interp(y, [.78, .82, .86, .90, .93, .945], [.112, .138, .140, .112, .062, .0])
        d = smin(d, np.maximum(np.maximum(np.abs(r - rb) - .012 - .007 * np.sin(y * 210), a8 * r - .015), np.maximum(.775 - y, y - .945)) * .7, .006)
        bl = np.maximum(np.abs(r - .118) - .010, np.hypot(a8 * r, y - .800) - .026)
        d = smin(d, bl * .8, .005)
        d = np.minimum(d, ell(p, V3(0, .950, 0), V3(.026, .024, .026)))
        d = np.minimum(d, np.minimum(kasten(p, V3(0, .998, 0), (.008, .032, .008), .002), kasten(p, V3(0, 1.004, 0), (.024, .008, .008), .002)))
        # Löwen: Hinterhand am Boden, Brust und Mähne aufgerichtet, Pranke am Schild
        l = kapsel(m, V3(.455, .150, .02), V3(.400, .400, .0), .080, .082)
        l = smin(l, ell(m, V3(.485, .125, .02), V3(.092, .095, .078)), .03)
        l = smin(l, ell(m, V3(.395, .455, -.015), V3(.098, .115, .090)), .04)
        l = smin(l, kapsel(m, V3(.480, .100, -.05), V3(.365, .085, -.075), .050, .036), .02)
        l = smin(l, kapsel(m, V3(.365, .085, -.075), V3(.350, .028, -.095), .032, .030), .015)
        l = smin(l, kapsel(m, V3(.520, .080, .05), V3(.590, .028, .0), .046, .032), .02)
        l = smin(l, kapsel(m, V3(.385, .430, -.06), V3(.265, .365, -.110), .042, .030), .02)
        l = smin(l, kapsel(m, V3(.265, .365, -.110), V3(.195, .385, -.115), .028, .032), .014)
        l = smin(l, kapsel(m, V3(.375, .400, .02), V3(.290, .240, -.05), .038, .028), .02)
        l = smin(l, kapsel(m, V3(.290, .240, -.05), V3(.225, .250, -.085), .026, .028), .012)
        # Kopf blickt nach vorn außen, Mähne in Strähnen
        k = rot_y(m - V3(.415, .650, -.030), -.35)
        ma = ell(k, V3(0, -.035, .030), V3(.108, .140, .098)) - .014 * grat(np.arctan2(k[:, 0], k[:, 1]) * 9 + 20 * np.hypot(k[:, 0], k[:, 1]))
        l = smin(l, ma, .02)
        l = smin(l, ell(k, V3(0, .010, -.045), V3(.066, .070, .062)), .014)
        l = smin(l, ell(k, V3(0, -.020, -.100), V3(.040, .034, .038)), .014)
        l = smin(l, ell(k, V3(0, -.004, -.134), V3(.018, .012, .012)), .006)
        l = smax(l, -kapsel(k, V3(-.030, -.040, -.125), V3(.030, -.040, -.125), .009), .006)
        for sx in (-1, 1):
            l = smax(l, -ell(k, V3(sx * .028, .028, -.095), V3(.014, .010, .016)), .006)
            l = smin(l, ell(k, V3(sx * .062, .070, .0), V3(.022, .026, .016)), .010)
        T = [V3(.565, .10, .06), V3(.625, .20, .07), V3(.600, .32, .07), V3(.640, .41, .07)]
        for a, b in zip(T, T[1:]):
            l = smin(l, kapsel(m, a, b, .020, .017), .012)
        l = smin(l, ell(m, T[-1], V3(.036, .050, .030)) - .006 * grat(m[:, 1] * 80 + 60 * ax), .012)
        d = smin(d, l, .008)
        # Fahnen und Zweige füllen den Raum zwischen Schild und Löwen
        d = smin(d, kapsel(m, V3(.20, .10, .08), V3(.300, .580, .11), .040, .028) - .008 * grat(ax * 90 + 30 * y), .02)
        return np.minimum(d, kasten(p, V3(0, .008, .0), (.62, .018, .150), .004))


class Tierschild:
    """Rollwerkschild mit Tierkopf über den Portalen; art: hund, pferd, baer"""

    def __init__(self, art='hund'):
        self.art = art
        self.lo, self.hi = V3(-.42, -.02, -.40), V3(.42, 1.06, .04)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        ax = m[:, 0]
        w = np.interp(y, [.02, .10, .25, .45, .62, .80, .92], [.05, .17, .235, .215, .240, .225, .10])
        d = np.maximum(np.maximum(ax - w, np.abs(y - .47) - .45) * .8, np.abs(z + .035) - .045 - .25 * np.clip(.2 - ax, 0, 1) * .3)
        d = smin(d, linie(m, [(.10, .06), (.20, .16), (.255, .30), (.225, .46), (.265, .62), (.24, .80), (.13, .93)], .026, z=-.085), .012)
        for cx, cy, r in ((.305, .22, .058), (.300, .53, .050), (.255, .90, .062), (.115, .035, .050)):
            rr = np.hypot(ax - cx, y - cy)
            d = smin(d, np.maximum(np.abs(rr - r * .70) - r * .30, np.abs(z + .065) - .060), .012)
        d = smin(d, linie(m, [(.02, .20), (.09, .17), (.15, .22), (.17, .32)], .034, .020, -.090) - .008 * np.sin(y * 90) * np.sin(ax * 90), .010)     # Laubgehänge
        c = V3(0, .72, -.10)
        q = rot_x(p - c, {'hund': .35, 'pferd': .75, 'baer': .15}[self.art])
        qm = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1)
        if self.art == 'pferd':
            k = kapsel(q, V3(0, .04, .02), V3(0, .0, -.21), .080, .046)
            k = smin(k, ell(q, V3(0, -.005, -.225), V3(.050, .046, .038)), .02)
            k = smin(k, kapsel(p, V3(0, .50, -.03), c + V3(0, .02, -.02), .115, .085), .04)
            k = smax(k, -ell(qm, V3(.028, .012, -.250), V3(.010, .012, .012)), .005)
            k = smin(k, kapsel(qm, V3(.052, .10, .02), V3(.066, .190, .01), .026, .008), .012)
            k = smin(k, linie(q, [(0, .20), (0, .13), (0, .06)], .026, .018, -.03) - .006 * grat(q[:, 1] * 120), .014)
            au = V3(.066, .045, -.055)
        else:
            lang = .17 if self.art == 'hund' else .13
            k = ell(q, V3(0, .02, .0), V3(.105, .092, .095))
            k = smin(k, kapsel(q, V3(0, .0, -.05), V3(0, -.015, -.05 - lang), .060, .042), .03)
            k = smin(k, ell(q, V3(0, .008, -.075 - lang), V3(.026, .020, .020)), .010)
            k = smin(k, kapsel(q, V3(0, -.055, -.02), V3(0, -.075, -.02 - lang * .8), .046, .028), .015)       # offener Fang
            k = smin(k, kapsel(p, V3(0, .46, -.02), c, .125, .092), .05)
            o = V3(.082, .085, .02) if self.art == 'hund' else V3(.078, .092, .01)
            k = smin(k, kapsel(qm, o, o + (V3(.030, -.085, -.02) if self.art == 'hund' else V3(.012, .020, .0)), .030, .024), .010)
            k = k - .004 * grat(q[:, 0] * 80 + q[:, 1] * 60)
            au = V3(.042, .038, -.085)
        k = smax(k, -ell(qm, au, V3(.016, .011, .016)), .006)
        k = smin(k, ell(qm, au + V3(0, .020, .0), V3(.024, .010, .018)), .008)
        d = smin(d, k, .02)
        return np.maximum(d, z - .02)


class Hirschkopf:
    """Hirschkopf auf kleinem Rollwerkschild, Geweih mit fünf Enden je Stange"""

    def __init__(self):
        self.lo, self.hi = V3(-.42, -.02, -.44), V3(.42, 1.10, .04)

    def __call__(self, p):
        m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
        d = np.maximum(ell(p, V3(0, .24, .0), V3(.155, .26, .10)), -1)
        for cx, cy, r in ((.13, .10, .045), (.15, .34, .045)):
            rr = np.hypot(m[:, 0] - cx, m[:, 1] - cy)
            d = smin(d, np.maximum(np.abs(rr - r * .7) - r * .3, np.abs(m[:, 2] + .06) - .055), .012)
        d = smin(d, kapsel(p, V3(0, .20, -.04), V3(0, .47, -.12), .105, .072) - .006 * grat(p[:, 0] * 90), .04)
        d = smin(d, kapsel(p, V3(0, .52, -.12), V3(0, .36, -.30), .074, .040), .025)
        d = smin(d, ell(p, V3(0, .345, -.325), V3(.040, .036, .030)), .014)
        d = smax(d, -ell(m, V3(.056, .500, -.180), V3(.018, .014, .020)), .006)
        d = smin(d, kapsel(m, V3(.060, .550, -.10), V3(.205, .535, -.09), .026, .014), .012)
        S = [V3(.040, .580, -.09), V3(.105, .660, -.07), V3(.175, .760, -.08), V3(.200, .880, -.10), V3(.175, 1.00, -.13)]
        for i, (a, b) in enumerate(zip(S, S[1:])):
            d = smin(d, kapsel(m, a, b, .020 - .002 * i, .018 - .002 * i), .006)
        for a, b in ((S[0], V3(.070, .640, -.200)), (S[1], V3(.130, .735, -.200)), (S[2], V3(.265, .830, -.12)), (S[3], V3(.270, .960, -.10)), (S[3], V3(.130, .960, -.11))):
            d = smin(d, kapsel(m, a, b, .015, .008), .006)
        return np.maximum(d, p[:, 2] - .02)


class Reiter:
    """Relief eines geharnischten Reiters im Schritt nach links, Lanze im Arm, wehender Helmbusch; Breite etwa 0,95"""

    def __init__(self):
        self.lo, self.hi = V3(-.52, -.02, -.17), V3(.56, 1.06, .04)

    def __call__(self, p):
        q = p * V3(1, 1, 1.5)
        x, y, z = q[:, 0], q[:, 1], q[:, 2]
        d = ell(q, V3(-.02, .43, -.02), V3(.225, .108, .15))
        d = smin(d, ell(q, V3(-.20, .455, -.02), V3(.110, .112, .15)), .04)
        d = smin(d, ell(q, V3(.165, .450, -.02), V3(.105, .110, .15)), .04)
        d = smin(d, kapsel(q, V3(.185, .49, -.02), V3(.290, .680, -.04), .082, .056), .04)
        d = smin(d, kapsel(q, V3(.300, .705, -.05), V3(.400, .560, -.06), .050, .030), .02)
        d = smin(d, linie(q, [(.250, .765), (.205, .68), (.150, .57)], .034, .044, -.05) - .010 * grat(y * 70 + 40 * x), .02)
        d = smin(d, kapsel(q, V3(.292, .74, -.05), V3(.288, .795, -.05), .018, .008), .01)
        # Beine: vorn erhoben, sonst schreitend
        for a, b, c, f, zt in ((V3(.205, .38, 0), V3(.330, .300, 0), V3(.285, .165, 0), V3(.310, .120, 0), -.07), (V3(.150, .36, 0), V3(.155, .210, 0), V3(.135, .070, 0), V3(.165, .035, 0), -.02),
                               (V3(-.225, .40, 0), V3(-.200, .255, 0), V3(-.265, .100, 0), V3(-.235, .035, 0), -.07), (V3(-.200, .38, 0), V3(-.115, .240, 0), V3(-.130, .090, 0), V3(-.100, .035, 0), -.02)):
            o = V3(0, 0, zt)
            d = smin(d, kapsel(q, a + o, b + o, .062, .032), .025)
            d = smin(d, kapsel(q, b + o, c + o, .028, .021), .012)
            d = smin(d, kapsel(q, c + o, f + o, .022, .030), .010)
        d = smin(d, linie(q, [(-.290, .53), (-.365, .52), (-.395, .42), (-.375, .28), (-.405, .19)], .030, .046, -.04) - .012 * grat(x * 90 + 20 * y), .015)
        # Rossharnisch: Kanten an Brust und Kruppe, Gehänge
        d = smin(d, np.maximum(np.abs(ell(q, V3(-.02, .44, -.02), V3(.330, .150, .19))) - .004, np.abs(y - .47 + .10 * np.abs(x + .02)) - .016) , .006)
        # Reiter
        d = smin(d, kapsel(q, V3(-.030, .56, -.05), V3(-.010, .740, -.05), .078, .086), .03)
        d = smin(d, kapsel(q, V3(-.020, .55, -.12), V3(.075, .400, -.15), .060, .040), .02)
        d = smin(d, kapsel(q, V3(.075, .400, -.15), V3(.055, .245, -.15), .038, .026), .014)
        d = smin(d, ell(q, V3(.085, .225, -.15), V3(.050, .020, .035)), .010)
        d = smin(d, kapsel(q, V3(-.030, .755, -.12), V3(.030, .640, -.17), .046, .036), .02)
        d = smin(d, kapsel(q, V3(.030, .640, -.17), V3(.130, .640, -.16), .034, .026), .012)
        d = smin(d, ell(q, V3(.010, .865, -.05), V3(.056, .066, .085)), .012)
        d = smin(d, kapsel(q, V3(.050, .845, -.05), V3(.072, .855, -.05), .032, .020), .012)
        d = smin(d, linie(q, [(-.01, .945), (-.09, .980), (-.20, .930), (-.30, .950)], .042, .026, -.05) - .012 * grat(x * 60 + 40 * y), .012)
        d = smin(d, linie(q, [(-.04, .885), (-.14, .860), (-.24, .830)], .030, .018, -.05) - .010 * grat(x * 70 - 30 * y), .012)
        d = np.minimum(d, kapsel(q, V3(-.300, .510, -.17), V3(.480, .985, -.12), .013, .009))
        d = np.minimum(d, kasten(q, V3(.02, .012, -.05), (.44, .014, .12), .004))
        return np.maximum(d * .8, p[:, 2] - .015)


class Rokokoherr:
    """Nischenfigur der Porzellansammlung: Dreispitz, Schoßrock, Kniehosen, eine Schale in der erhobenen Linken, Vase am Boden"""

    def __init__(self, seed=0):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 8)
        self.lo, self.hi = V3(-.40, -.01, -.30), V3(.30, 1.05, .22)

    def __call__(self, p):
        ph = self.ph
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        d = np.full(len(p), 9.0)
        for a, b, c in ((V3(.050, .50, .0), V3(.055, .285, -.012), V3(.060, .050, .020)), (V3(-.050, .50, .0), V3(-.075, .290, -.050), V3(-.095, .050, -.020))):
            d = smin(d, kapsel(p, a, b, .064, .046), .02)
            d = smin(d, kapsel(p, b, c, .040, .026), .012)
            d = smin(d, ell(p, b * .62 + c * .38 + V3(0, 0, .014), V3(.036, .060, .038)), .014)
            d = smin(d, np.maximum(np.abs(p - b - V3(0, -.025, 0)).max(1) - .044, -1), .012)
            d = smin(d, ell(p, c + V3(0, -.022, -.038), V3(.030, .022, .064)), .012)
        rumpf = smin(ell(p, V3(0, .655, -.006), V3(.098, .180, .078)), kapsel(p, V3(-.098, .785, .006), V3(.098, .785, .006), .048), .05)
        d = smin(d, rumpf, .03)
        u = np.clip((.62 - y) / .32, 0, 1)
        th = np.arctan2(x, -z)
        rx, rz = .114 + .066 * u, .094 + .058 * u
        fa = (grat(8 * th + ph[1] + 3 * u) * .6 + grat(13 * th + ph[2]) * .4) * .020 * u
        rr = (np.hypot(x / rx, (z - .012) / rz) - 1) * rz - fa
        sch = np.maximum(np.abs(rr) - .013, np.where(z < 0, .022 + .05 * np.clip((.78 - y) / .5, 0, 1) - np.abs(x), -1))
        d = smin(d, np.maximum(sch, np.maximum(.300 - y, y - .80)), .010)
        for i in range(8):                                   # Knopfreihe
            d = np.minimum(d, np.linalg.norm(p - V3(.034 + .006 * i * .5, .74 - .045 * i, -.092 - .004 * i), axis=1) - .008)
        d = smin(d, kapsel(p, V3(0, .80, .0), V3(.0, .900, -.008), .042, .036), .02)
        d = smin(d, ell(p, V3(0, .800, -.075), V3(.032, .046, .022)) - .005 * grat(y * 160), .010)          # Jabot
        ha_l = V3(-.265, .700, -.150)
        for a, e, h in ((V3(.110, .775, .004), V3(.180, .610, .010), V3(.105, .520, -.115)), (V3(-.110, .775, .004), V3(-.225, .640, -.010), ha_l)):
            d = smin(d, kapsel(p, a, e, .048, .044) - grat(((p - a) @ (e - a)) * 380) * .003, .022)
            d = smin(d, kapsel(p, e, e + (h - e) * .60, .044, .056), .010)
            d = smin(d, kapsel(p, e, h, .032, .022), .010)
            d = smin(d, ell(p, h, V3(.026, .024, .026)), .010)
        q = p - ha_l - V3(-.012, .045, -.012)
        r = np.hypot(q[:, 0], q[:, 2])
        d = np.minimum(d, np.maximum(np.abs(r - np.interp(q[:, 1], [-.03, .0, .04], [.030, .062, .085])) - .008, np.abs(q[:, 1] - .005) - .035))
        c = V3(.0, .940, -.018)
        d = smin(d, kopf_(p, c, .12, .25, 0, 'lang', ph[5], 1.06, .8), .010)
        h = rot_y(p - c, .25)                                # Dreispitz
        r, t = np.hypot(h[:, 0], h[:, 2]), np.arctan2(h[:, 0], -h[:, 2])
        R = .100 + .030 * np.cos(3 * t)
        k = np.maximum(np.abs(h[:, 1] - .040 - .040 * (1 - np.cos(3 * t)) * np.clip(r / .1, 0, 1.2) * .5) - .009, r - R)
        d = smin(d, smin(k * .75, np.maximum(ell(h, V3(0, .040, .004), V3(.066, .052, .068)), .03 - h[:, 1]), .01), .006)
        v = p - V3(.165, .0, .02)                            # Vase
        r = np.hypot(v[:, 0], v[:, 2])
        d = np.minimum(d, np.maximum((r - np.interp(v[:, 1], [.0, .03, .05, .09, .17, .22, .25, .28], [.045, .042, .026, .052, .066, .034, .030, .044])) * .8, np.maximum(-v[:, 1], v[:, 1] - .28)))
        return np.minimum(d, kasten(p, V3(0, .008, .0), (.215, .018, .160), .004))


class Profil:
    """Bildnis im Profil: s = 1 blickt vom Betrachter nach rechts; Spitzbart oder Vollbart, Halskrause oder Pelzkragen"""

    def __init__(self, seed=0, s=1, voll=True, krause=False, haar=.0):
        self.seed, self.s, self.voll, self.krause, self.haar = seed, s, voll, krause, haar
        self.lo, self.hi = V3(-.44, -.02, -.17), V3(.44, 1.02, .06)

    def __call__(self, p):
        q = p * V3(-self.s, 1, 2.4)
        k = ell(q, V3(.0, .72, 0), V3(.148, .182, .16))
        k = smin(k, ell(q, V3(.095, .62, 0), V3(.078, .096, .12)), .05)
        k = smin(k, kapsel(q, V3(.138, .755, 0), V3(.196, .680, 0), .020, .030), .02)
        k = smin(k, ell(q, V3(.125, .775, 0), V3(.050, .018, .15)), .014)
        for y in (.632, .606):
            k = smin(k, ell(q, V3(.158, y, 0), V3(.030, .016, .09)), .010)
        k = smax(k, -ell(q, V3(.118, .742, -.150), V3(.028, .014, .06)), .008)
        k = smin(k, ell(q, V3(-.015, .700, -.150), V3(.026, .042, .030)), .008)
        rng = np.random.default_rng(self.seed)
        B = 34 if self.voll else 16
        for i in range(B):                                  # Bart in Strähnen
            u = i / B
            c = V3(.02 + .13 * rng.uniform(0, 1), .60 - (.17 if self.voll else .09) * rng.uniform(0, 1), rng.uniform(-.10, -.03)) if u > .3 else V3(-.01 + .05 * u, .66 - .12 * u, -.10)
            k = smin(k, ell(q, c, V3(.026, .050, .035)), .010)
        for i in range(30):
            a, r = rng.uniform(1.0, 3.9), rng.uniform(.09, .165)
            k = smin(k, np.linalg.norm(q - V3(-.02 + r * math.cos(a), .755 + r * math.sin(a), rng.uniform(-.12, -.04)), axis=1) - rng.uniform(.024, .036), .010)
        k = smin(k, kapsel(q, V3(-.03, .58, 0), V3(-.05, .40, 0), .092, .11), .04)
        if self.krause:
            u = q - V3(.0, .475, 0)
            v = rot_z(u, -.18)
            k = smin(k, np.maximum(np.abs(v[:, 1]) - .034 - .012 * np.sin(v[:, 0] * 90), ell(v, V3(0, 0, 0), V3(.165, .12, .24))), .010)
        else:
            for a, b in ((V3(.09, .43, -.05), V3(-.02, .16, -.10)), (V3(-.16, .44, -.05), V3(-.20, .16, -.08))):
                k = smin(k, kapsel(q, a, b, .050, .062) - .010 * np.sin(q[:, 0] * 60) * np.sin(q[:, 1] * 60), .02)
        f = grat(q[:, 0] * 30 + 14 * q[:, 1]) * .012
        k = smin(k, np.maximum(ell(q, V3(-.03, .15, 0), V3(.33, .27, .20)) - f, -q[:, 1]), .03)
        return np.maximum(k * .55, p[:, 2] - .02)


# ---------------------------------------------------------------- Ornamentreliefs
class Rankenfeld:
    """Füllung zwischen den Fenstern: Vase in der Mitte, symmetrische Voluten mit Blättern. bh = Breite/Höhe"""

    def __init__(self, bh=.52, hoch=True):
        self.b, self.hoch = bh / 2, hoch
        self.lo, self.hi = V3(-bh / 2 - .02, -.01, -.075), V3(bh / 2 + .02, 1.01, .03)
        b = self.b
        S, B = [], []
        if hoch:
            X = b * .52
            for cy, r, a, dr in ((.815, .110, -2.2, 6.2), (.590, .100, 2.2, -6.0), (.355, .110, -2.2, 6.2), (.130, .090, 2.2, -5.8)):
                r = min(r, b * .42)
                sp = spirale(X, cy, r, a, dr, 20)
                S.append((sp, .021, .012))
                S.append(([(b * .10, cy + (.09 if a < 0 else -.09)), (b * .20, cy + (.085 if a < 0 else -.085)), sp[0]], .015, .021))
                B += [((X, cy), .042, 0, 7)]
                for u, w, g in ((5, .9, .075), (9, .9, .070), (2, -.9, .066)):
                    q = sp[u]
                    n = math.atan2(q[1] - cy, q[0] - X)
                    B.append((q, min(g, b * .32), n + w * (1 if dr > 0 else -1) * .5, 5))
            S += [([(b * .05, .0), (b * .16, .12), (b * .07, .24), (b * .18, .37), (b * .07, .48), (b * .18, .61), (b * .07, .73), (b * .16, .85), (b * .03, .97)], .015, .013)]
            self.mitte = ((.485, .080, 8), (.735, .058, 6), (.240, .058, 6), (.955, .045, 5))
        else:
            for cx, cy, r, a, dr in ((.30, .29, .175, 2.4, -6.6), (.30, .73, .160, -2.4, 6.6)):
                X = cx * b / .5
                sp = spirale(X, cy, r, a, dr, 24)
                S.append((sp, .026, .013))
                S.append(([(.05, .50), (.10, .50), sp[0]], .020, .026))
                B += [((X, cy), .060, 0, 7)]
                for u, w, g in ((4, .5, .105), (8, .5, .110), (12, .5, .085), (2, -.5, .090)):
                    q = sp[u]
                    n = math.atan2(q[1] - cy, q[0] - X)
                    B.append((q, g, n + w * (1 if dr > 0 else -1), 5))
            S += [([(.02, .06), (.10, .08), (.17, .05)], .024, .014), ([(.03, .88), (.10, .95), (.20, .92)], .022, .014)]
            self.mitte = ((.62, .070, 6), (.86, .060, 6), (.10, .065, 5))
        self.S, self.B = S, B

    def __call__(self, p):
        m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
        x, y, z = m[:, 0], m[:, 1], m[:, 2]
        d = np.full(len(p), 9.0)
        for P, r0, r1 in self.S:
            d = np.minimum(d, linie(m, P, r0, r1, -.010))
        for c, r, w, n in self.B:
            d = smin(d, blattwerk(m, c, r, w, n, -.012), .006)
        if self.hoch:                                        # Rosetten übereinander
            for cy, r, n in self.mitte:
                R, t = np.hypot(x, y - cy), np.arctan2(p[:, 0], y - cy)
                d = smin(d, np.maximum((R - r * (.80 + .20 * np.cos(n * t))) * .7, np.abs(z) - .040 + .3 * np.abs(R - r * .55)), .006)
                d = smin(d, ell(p, V3(0, cy, -.02), V3(r * .3, r * .3, .035)), .006)
        else:                                                # Kandelabervase
            k = np.interp(y, [.05, .09, .14, .20, .30, .42, .50, .56, .60, .70, .76, .92], [.10, .075, .030, .050, .075, .110, .120, .055, .075, .045, .022, .005])
            d = smin(d, np.maximum(np.maximum((x - k) * .7, .05 - y), np.abs(z) - .055 + .25 * x) - .004 * grat(p[:, 0] * 110) * (y < .5), .006)
        return np.maximum(np.maximum(d, z - .02), np.maximum(x - self.b, np.maximum(-y, y - 1)))


def _palmette(p):
    """Akanthuspalmette mit zwei Voluten über den Medaillons; Breite 1,05"""
    m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
    d = blattwerk(p, (0, .16), .80, math.pi / 2, 7, -.03)
    d = smin(d, linie(m, spirale(.26, .80, .16, 1.6, -4.6), .050, .030, -.05), .02)
    d = smin(d, linie(m, [(.05, .10), (.13, .40), (.12, .70), (.24, .95)], .060, .045, -.05), .03)
    d = smin(d, linie(m, spirale(.40, .30, .11, 2.6, 4.6), .040, .025, -.04), .02)
    return np.maximum(d, p[:, 2] - .02)


def _kart_klein(p):
    """kleine Rollwerkkartusche über dem Fensterscheitel"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = np.stack([np.abs(x), y, z], 1)
    o = np.hypot(x / .27, (y - .50) / .34)
    d = np.maximum((o - 1) * .27, np.abs(z) - .055 - .045 * np.clip(1 - o, 0, 1))
    d = smin(d, np.maximum(np.abs((o - 1.10) * .27) - .030, np.abs(z + .03) - .045), .010)
    for cx, cy, r in ((.30, .80, .080), (.33, .22, .080), (.12, .07, .060), (.12, .94, .060)):
        rr = np.hypot(m[:, 0] - cx, y - cy)
        d = smin(d, np.maximum(np.abs(rr - r * .68) - r * .32, np.abs(z + .03) - .055), .015)
    return np.maximum(d, z - .02)


_FG = [Frucht(31, (0, .32, 0), .26, 18, 8), Frucht(32, (.62, .56, 0), .15, 11, 5), Frucht(33, (-.62, .56, 0), .15, 11, 5)]


def _gehaenge(p):
    """Fruchtgehänge zwischen Kartusche und Medaillon: großes Bündel in der Mitte, zwei kleine außen, flatternde Bänder"""
    m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
    d = np.minimum(np.minimum(_FG[0](p), _FG[1](p)), _FG[2](p))
    d = smin(d, linie(m, [(.10, .30), (.34, .36), (.52, .48), (.66, .62), (.76, .82)], .055, .030, -.035) - .012 * np.sin(m[:, 0] * 60) * np.sin(m[:, 1] * 60), .02)
    d = np.minimum(d, linie(m, [(.76, .86), (.60, .92), (.48, .84), (.36, .90), (.26, .84)], .026, .014, -.02))
    return np.maximum(d, p[:, 2] - .02)


_MG = [Frucht(41, (0, .20, 0), .24, 16, 7), Frucht(42, (.46, .50, 0), .16, 11, 5), Frucht(43, (-.46, .50, 0), .16, 11, 5)]


def _medaillongehaenge(p):
    """Gehänge unter dem Medaillon"""
    m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
    d = np.minimum(np.minimum(_MG[0](p), _MG[1](p)), _MG[2](p))
    d = smin(d, linie(m, [(.08, .22), (.28, .32), (.46, .50), (.58, .72), (.62, .92)], .048, .028, -.035) - .010 * np.sin(m[:, 0] * 60) * np.sin(m[:, 1] * 60), .02)
    d = np.minimum(d, linie(m, spirale(.60, .92, .065, 0, 6.0), .020, .016, -.02))
    return np.maximum(d, p[:, 2] - .02)


def _friesplatte(p):
    """Plättchen mit Akanthusenden im Fries; Breite etwa 4, Höhe 1"""
    m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
    d = np.minimum(kasten(p, V3(0, .5, -.02), (.92, .36, .12), .02), kasten(p, V3(0, .5, -.05), (.70, .20, .16), .05))
    for cx, r in ((1.00, .80), (1.35, .62)):
        d = np.minimum(d, blattwerk(m, (cx, .5), r, 0, 7, -.04))
    return np.maximum(d, p[:, 2] - .02)


class Hermlein:
    """schlanke Herme zwischen den Halbgeschossfenstern: Sockel, verjüngter Schaft mit Gehänge, Brustbild, Polster als Kapitell"""

    def __init__(self):
        self.lo, self.hi = V3(-.12, -.01, -.13), V3(.12, 1.01, .05)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        d = kasten(p, V3(0, .055, -.03), (.082, .058, .068), .004)
        w = .044 + .042 * np.clip((y - .12) / .50, 0, 1)
        d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - w, np.abs(z + .025) - .040 - .012 * np.clip((y - .12) / .5, 0, 1)), np.abs(y - .37) - .255))
        d = smin(d, np.maximum(np.maximum(np.abs(np.abs(x) - w + .010) - .006, np.abs(z + .025) - .056), np.abs(y - .36) - .20), .004)
        d = smin(d, ell(p, V3(0, .46, -.075), V3(.024, .090, .020)) - .004 * np.sin(y * 150), .008)
        d = smin(d, ell(p, V3(0, .665, -.030), V3(.082, .055, .060)), .012)
        d = smin(d, kopf_(p, V3(0, .795, -.055), .05, 0, 0, 'lang', 1.0, .92), .014)
        d = smin(d, kapsel(p, V3(0, .70, -.03), V3(0, .76, -.045), .032), .012)
        d = smin(d, ell(p, V3(0, .868, -.045), V3(.050, .030, .045)), .010)
        d = np.minimum(d, kasten(p, V3(0, .905, -.030), (.080, .022, .065), .008))
        for sx in (-1, 1):
            d = np.minimum(d, np.maximum(np.hypot(x - sx * .078, y - .905) - .026, np.abs(z + .035) - .066))
        d = np.minimum(d, kasten(p, V3(0, .965, -.030), (.105, .034, .080), .003))
        return np.maximum(d, z - .03)


def _tuerwappen(p):
    """Eichenholzrelief im Bogenfeld der Torflügel: gekröntes sächsisches Wappen zwischen Eichenzweigen; Breite etwa 2,1"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = np.stack([np.abs(x), y, z], 1)
    ax = m[:, 0]
    w = np.interp(y, [.04, .12, .30, .76, .78], [.05, .24, .30, .30, .30])
    d = np.maximum(np.maximum(ax - w, np.abs(y - .41) - .37) * .85, np.abs(z) - .050 - .10 * np.clip(.3 - ax, 0, 1))
    d = np.minimum(d, np.maximum(np.maximum(np.abs(ax - w) - .016, np.abs(y - .42) - .36), np.abs(z) - .080))
    for a, b in (((-.04, .16), (-.26, .68)), ((-.26, .16), (-.04, .68))):              # gekreuzte Schwerter (heraldisch rechts)
        q = V3(-a[0], a[1], -.082), V3(-b[0], b[1], -.082)
        d = np.minimum(d, kapsel(p, q[0], q[1], .012))
        e = (q[1] - q[0]) * .16 + q[0]
        n = V3(-(q[1] - q[0])[1], (q[1] - q[0])[0], 0) * .10
        d = np.minimum(d, kapsel(p, e - n, e + n, .010))
    for i in range(7):                                                                    # Balken und Rautenkranz
        d = np.minimum(d, kasten(p, V3(-.155, .20 + i * .080, -.060), (.130, .018, .022), .002))
    d = np.minimum(d, linie(p, [(-.03, .70), (-.10, .50), (-.19, .32), (-.28, .20)], .022, .022, -.085) - .010 * np.sin(y * 70))
    d = np.minimum(d, np.maximum(np.abs(y - .84) - .040, np.maximum(ax - .235, np.abs(z) - .075)))
    for i in range(-2, 3):
        d = smin(d, ell(p, V3(i * .105, .915, -.03), V3(.042, .060, .045)), .010)
    A = [(.16, .10), (.42, .13), (.62, .26), (.72, .46), (.70, .70)]
    d = np.minimum(d, linie(m, A, .024, .012, -.03))
    d = np.minimum(d, linie(m, [(.50, .17), (.76, .20), (1.00, .14)], .018, .010, -.03))
    for c, a, r in (((.44, .15), 2.0, .15), ((.60, .26), .3, .16), ((.62, .30), 2.6, .14), ((.72, .46), .3, .15), ((.70, .48), 2.8, .13), ((.71, .64), .8, .14), ((.70, .68), 2.2, .14), ((.70, .72), 1.55, .16),
                    ((.76, .20), .9, .13), ((.80, .18), -.7, .12), ((.98, .14), .4, .14), ((.97, .14), -.5, .12), ((.34, .10), .9, .13)):
        u, v = m[:, 0] - c[0], m[:, 1] - c[1]
        s, t = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
        b = r * .34 * (1 + .30 * np.cos(s / r * 22)) * np.sqrt(np.clip(4 * (s / r) * (1 - s / r), 0, 1))
        d = np.minimum(d, np.maximum(np.maximum(np.abs(t) - b, np.maximum(-s, s - r)) * .7, np.abs(z + .030 + .8 * np.abs(t) * .4) - .016))
    for i in range(5):
        c = V3(.30 + .045 * i, .085 + .02 * (i % 2), -.05)
        d = np.minimum(d, ell(m, c, V3(.030, .024, .030)))
    d = smin(d, linie(m, spirale(.10, .035, .06, 2.0, -5), .022, .014, -.05), .01)
    return np.maximum(d, z - .02)


def _namensschild(p):
    """Schrifttafel mit Rollwerk zwischen den fliegenden Putten; Breite etwa 2,3, Höhe 1"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = np.stack([np.abs(x), y, z], 1)
    d = kasten(p, V3(0, .46, -.03), (.92, .30, .09), .01)
    d = np.minimum(d, np.maximum(-kasten(p, V3(0, .46, -.10), (.84, .22, .08), .0), kasten(p, V3(0, .46, -.07), (.96, .34, .08), .01)))
    for cx, cy in ((1.02, .16), (1.02, .76)):
        rr = np.hypot(m[:, 0] - cx, y - cy)
        d = smin(d, np.maximum(np.abs(rr - .085) - .045, np.abs(z + .04) - .090), .02)
    d = smin(d, linie(m, [(.02, .90), (.16, .96), (.30, .86)], .055, .030, -.05), .02)
    d = smin(d, ell(p, V3(0, .97, -.05), V3(.10, .10, .08)), .02)
    return np.maximum(d, z - .02)


def _flieger(s):
    """fliegender Putto im Bogenzwickel, hält mit beiden Händen die Tafel zur Seite s hin"""
    f = lambda a, b, c: V3(a * s, b, c)
    k = dict(armr=(f(.215, .66, -.04), f(.300, .72, -.10)), arml=(f(-.080, .56, -.13), f(.120, .60, -.20))) if s > 0 else dict(arml=(f(.215, .66, -.04), f(.300, .72, -.10)), armr=(f(-.080, .56, -.13), f(.120, .60, -.20)))
    b = {1: (V3(.075, .215, -.070), V3(.045, .055, .010)), -1: (V3(-.075, .190, -.040), V3(-.085, .020, .030))}
    bb = (b[1], b[-1]) if s > 0 else ((V3(.075, .190, -.040), V3(.085, .020, .030)), (V3(-.075, .215, -.070), V3(-.045, .055, .010)))
    return Gruppe([(Kind(60 + s, s, neig=.10, dreh=s * .75, beine=bb, platte=False, tuch=True, **k), (0, 0, 0), 0, 1),
                   (Schwinge(-s, wurzel=V3(.05, .60, .05), spitze=V3(.30, .90, .07), breit=.20), (0, 0, 0), 0, 1)], platte=(.01, .01, .01))


R_ = lambda lo, hi, f: Teil(lo, hi, f)
FIG = {
    'jo_putto_hut': Gruppe([(Kind(51, 1, armr=(V3(.172, .52, -.02), V3(.150, .515, -.125)), arml=(V3(-.168, .52, -.06), V3(.060, .490, -.165)), neig=.12, dreh=.15, haar='hut'), (0, 0, 0), 0, 1),
                            (R_((.05, .32, -.22), (.21, .70, -.06), _loewenkasten), (0, 0, 0), 0, 1), (R_((-.22, -.01, .0), (.08, .37, .24), _stamm), (0, 0, 0), 0, 1)], platte=(.155, .04, .155)),
    'jo_putto_kruke': Gruppe([(Kind(52, 1, armr=(V3(.165, .52, -.07), V3(-.020, .455, -.175)), arml=(V3(-.175, .54, -.02), V3(-.125, .585, -.165)), neig=.28, dreh=-.25), (0, 0, 0), 0, 1),
                              (R_((-.18, .34, -.24), (.02, .74, -.05), _kruke), (0, 0, 0), 0, 1), (R_((-.22, -.01, .0), (.08, .37, .24), _stamm), (0, 0, 0), 0, 1)], platte=(.155, .04, .155)),
    'jo_putten_a': Gruppe([(Kind(53, 1, armr=(V3(.170, .53, -.02), V3(.120, .42, -.14)), arml=(V3(-.175, .54, .0), V3(-.190, .40, -.06)), neig=.02, dreh=-.2, haar='hut', umhang=True), (-.115, .0, .0), .15, .98),
                           (Kind(54, -1, armr=(V3(.165, .60, -.05), V3(.140, .765, -.09)), arml=(V3(-.150, .50, -.07), V3(.0, .445, -.16)), neig=.30, dreh=.5, haar='hut',
                                 beine=((V3(.10, .27, -.14), V3(.09, .055, -.12)), (V3(-.07, .06, -.10), V3(-.05, .05, .08)))), (.175, .0, -.02), -.35, .86),
                           (R_((-.40, .0, -.20), (-.10, .36, .10), _rundschild(-.27, .165, -.05, .150, 1.0)), (0, 0, 0), 0, 1), (R_((-.02, .02, -.26), (.12, .58, -.10), _keule), (0, 0, 0), 0, 1)], platte=(.36, .05, .20)),
    'jo_putten_b': Gruppe([(Kind(55, -1, armr=(V3(.170, .53, -.02), V3(.115, .43, -.14)), arml=(V3(-.165, .60, -.05), V3(-.150, .74, -.10)), neig=.10, dreh=.25, umhang=True), (.120, .0, .0), -.15, .98),
                           (Kind(56, 1, armr=(V3(.150, .50, -.07), V3(.02, .46, -.17)), arml=(V3(-.165, .52, -.05), V3(-.09, .40, -.15)), neig=.25, dreh=-.4, haar='hut',
                                 beine=((V3(.07, .06, -.10), V3(.05, .05, .08)), (V3(-.10, .27, -.14), V3(-.09, .055, -.12)))), (-.170, .0, -.02), .35, .86),
                           (R_((.08, .0, -.20), (.42, .36, .10), _rundschild(.275, .165, -.05, .150, -1.0)), (0, 0, 0), 0, 1), (R_((-.02, .02, -.26), (.12, .58, -.10), _keule), (-.04, 0, 0), 0, 1)], platte=(.36, .05, .20)),
    'jo_flieger_l': _flieger(-1), 'jo_flieger_r': _flieger(1),
    'jo_harnisch_a': Harnisch(71, 1), 'jo_harnisch_b': Harnisch(72, -1),
    'jo_eck_a': Ecktrophaee(1), 'jo_eck_b': Ecktrophaee(-1),
    'jo_wappen': Koenigswappen(),
    'jo_hund': Tierschild('hund'), 'jo_pferd': Tierschild('pferd'), 'jo_baer': Tierschild('baer'),
    'jo_hirsch': Hirschkopf(), 'jo_reiter': Reiter(), 'jo_nische': Rokokoherr(81),
    'jo_profil_a': Profil(1, 1, True, False), 'jo_profil_b': Profil(2, -1, True, True), 'jo_profil_c': Profil(3, 1, False, True), 'jo_profil_d': Profil(4, -1, False, False),
    'jo_ranke': Rankenfeld(.55, True), 'jo_ranke_breit': Rankenfeld(1.0, False),
    'jo_palmette': R_((-.58, -.02, -.20), (.58, 1.02, .04), _palmette),
    'jo_kart': R_((-.44, -.02, -.15), (.44, 1.02, .04), _kart_klein),
    'jo_gehaenge': R_((-.86, -.02, -.32), (.86, 1.02, .04), _gehaenge),
    'jo_medgehaenge': R_((-.72, -.06, -.30), (.72, 1.02, .04), _medaillongehaenge),
    'jo_friesplatte': R_((-2.1, -.02, -.22), (2.1, 1.02, .04), _friesplatte),
    'jo_herme': Hermlein(),
    'jo_tuerwappen': R_((-1.18, -.03, -.13), (1.18, 1.02, .04), _tuerwappen),
    'jo_schild': R_((-1.18, -.02, -.20), (1.18, 1.10, .04), _namensschild),
}


# ---------------------------------------------------------------- Friedensbrunnen
class Friede:
    """Friedensgöttin im Kriegskleid: Federhelm, Schuppenpanzer mit Lappen, Schärpe, Lorbeerkranz vor dem Leib, gesenkte Fahne links,
    das linke Bein auf einem Helm"""

    def __init__(self, seed=5):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 9)
        self.lo, self.hi = V3(-.36, -.01, -.34), V3(.34, 1.12, .28)

    def __call__(self, p):
        ph = self.ph
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        be, br = V3(.030, .515, .0), V3(-.004, .690, -.006)
        # Beine mit gewickelten Stiefeln
        d = kapsel(p, V3(.072, .49, .0), V3(.070, .275, -.020), .066, .046)
        d = smin(d, kapsel(p, V3(.070, .275, -.020), V3(.068, .050, .010), .043, .028), .014)
        d = smin(d, ell(p, V3(.072, .185, .010), V3(.042, .075, .044)), .02)
        d = smin(d, ell(p, V3(.070, .026, -.030), V3(.034, .026, .070)), .014)
        d = smin(d, kapsel(p, V3(-.040, .49, .0), V3(-.110, .325, -.130), .068, .048), .02)
        d = smin(d, kapsel(p, V3(-.110, .325, -.130), V3(-.090, .125, -.085), .044, .030), .014)
        d = smin(d, ell(p, V3(-.092, .098, -.110), V3(.034, .028, .068)), .014)
        d = d - .0035 * np.sin(y * 170) * (y < .24)
        d = smin(d, ell(p, V3(-.105, .040, -.070), V3(.095, .050, .100)), .016)        # Helm unter dem Fuß
        # Rumpf mit Panzer
        r = smin(ell(p, V3(.018, .600, -.004), V3(.090, .10, .074)), ell(p, br, V3(.104, .095, .082)), .05)
        for sx in (-1, 1):
            r = smin(r, ell(p, br + V3(sx * .046, .012, -.066), V3(.043, .040, .034)), .018)
        d = smin(d, r, .03)
        # Rock und Lederlappen
        th = np.arctan2(x - be[0], -(z - be[2]))
        u = np.clip((.56 - y) / .20, 0, 1.15)
        rr = np.hypot((x - be[0] + .02 * u) / (.112 + .080 * u), (z - be[2] + .03 * u) / (.092 + .085 * u))
        f = (grat(9 * th + ph[0] + 2 * u) * .6 + grat(15 * th + ph[1]) * .4) * .022 * u
        d = smin(d, np.maximum((rr - 1) * .10 - f - .010, np.maximum(.330 + .020 * np.sin(5 * th + ph[2]) - y, y - .575)), .014)
        la = np.abs(np.sin(th * 5.5 + .4))
        d = smin(d, np.maximum(np.abs((rr - 1) * .11 - .012) - .010 - .003 * np.sin(y * 210), np.maximum(np.maximum(.40 - y, y - .565), (.42 - la) * .05)), .006)
        # Schärpe quer über die Hüfte, Mantel im Rücken bis zum Boden
        q = rot_z(p - V3(.01, .545, 0), .28)
        d = smin(d, np.maximum(np.abs(np.hypot(q[:, 0] / 1.22, q[:, 2]) - .108) - .020 - .010 * grat(q[:, 1] * 90 + 3 * q[:, 0]), np.abs(q[:, 1] + .02 * np.sin(q[:, 0] * 20)) - .036), .016)
        k = (grat(30 * x + ph[3] + 3 * y) * .65 + grat(19 * x - 6 * y + ph[4]) * .35) * .046 * np.clip(1.05 - y, .25, 1)
        zc = .078 + .055 * np.clip(.80 - y, 0, 1) - .9 * (x - .04) ** 2
        m = smax(np.abs(z - zc) - .020 - k * .8, np.abs(x - .045) - .115 - .085 * np.clip(.80 - y, 0, 1) - .012 * np.sin(y * 17 + ph[5]), .03)
        d = smin(d, smax(smax(m, y - .800 + .35 * np.abs(x - .02), .03), -y, .01) * .8, .03)
        d = smin(d, kapsel(p, V3(.150, .10, .10), V3(.165, .60, .06), .052, .036) - .014 * grat(60 * x + 20 * y), .03)
        # Arme: rechter vor dem Leib mit Kranz, linker hält die Fahne
        for a, e, h, w in ((V3(.112, .755, .004), V3(.188, .620, -.030), V3(.030, .575, -.170), .040), (V3(-.112, .755, .004), V3(-.190, .660, .010), V3(-.150, .730, -.060), .038)):
            d = smin(d, ell(p, a, V3(.050, .050, .048)), .018)
            d = smin(d, kapsel(p, a, e, w + .004, w - .004), .018)
            d = smin(d, kapsel(p, e, h, w - .005, .023), .012)
            d = smin(d, ell(p, h, V3(.028, .026, .028)), .010)
            la = p - a
            d = smin(d, np.maximum(np.abs(np.linalg.norm(la * V3(1, .8, 1), axis=1) - .058) - .012 - .006 * grat(np.arctan2(la[:, 0], la[:, 2]) * 5), np.abs(la[:, 1] + .02) - .045), .010)
        c = p - V3(-.045, .530, -.190)                        # Lorbeerkranz
        c = rot_y(c, .35)
        w_ = np.arctan2(c[:, 0], c[:, 1])
        kr = np.hypot(np.hypot(c[:, 0], c[:, 1]) - .072, c[:, 2]) - .026 - .010 * np.sin(w_ * 13 + 90 * c[:, 2]) * np.cos(c[:, 2] * 70 + w_ * 7)
        d = smin(d, kr * .8, .006)
        # Fahne hinter der linken Schulter
        d = np.minimum(d, kapsel(p, V3(-.215, .10, .055), V3(-.150, 1.03, .035), .012))
        d = np.minimum(d, ell(p, V3(-.147, 1.055, .034), V3(.016, .045, .016)))
        xp, zp = -.215 + .070 * (y - .10), .055 - .021 * (y - .10)
        tw = np.arctan2(x - xp, z - zp)
        tu = np.hypot((x - xp - .012) / 1.25, z - zp - .012) - .030 - .034 * np.clip(1.0 - y, 0, .55) - .016 * grat(4 * tw + 9 * y + ph[5])
        d = smin(d, smax(tu * .7, np.maximum(y - .985, .36 + .05 * np.sin(3 * tw) - y), .012), .014)
        # Kopf mit Helm und Federbüschen
        ko = V3(.006, .905, -.020)
        d = smin(d, kapsel(p, br + V3(0, .09, 0), ko - V3(0, .05, 0), .040, .036), .022)
        d = smin(d, kopf_(p, ko, .02, -.20, .05, 'locken', ph[6], 1.12, 1.0), .010)
        h = rot_y(p - ko, -.20) / 1.12
        he = np.maximum(ell(h, V3(0, .034, .010), V3(.068, .062, .074)), .030 - h[:, 1] - .45 * h[:, 2])
        d = smin(d, he, .006)
        d = smin(d, np.maximum(ell(h, V3(0, .050 , -.040), V3(.066, .011, .046)), -1), .006)
        for i, (a, e, w) in enumerate(((V3(-.01, .085, -.01), V3(-.03, .130, .030), .036), (V3(.015, .090, .0), V3(.045, .135, .030), .038), (V3(.035, .075, .030), V3(.085, .095, .060), .040), (V3(.03, .040, .060), V3(.080, .020, .090), .038), (V3(-.02, .075, .04), V3(-.045, .095, .085), .036))):
            d = smin(d, kapsel(h, a, e, w * .6, w) - .009 * grat(h[:, 0] * 80 + h[:, 1] * 70 + i), .010)
        return np.minimum(d, kasten(p, V3(0, .006, .0), (.225, .014, .190), .004))


def _rosette(p):
    """Blüte mit neun Blättern in den Kassetten der Beckenwand; Durchmesser 1"""
    x, y, z = p[:, 0], p[:, 1] - .5, p[:, 2]
    R, t = np.hypot(x, y), np.arctan2(x, y)
    a = np.abs(np.sin(t * 4.5))                             # 0 in der Blattmitte, 1 an der Kerbe
    rand = .50 * (1 - .20 * a ** 3)
    d = np.maximum((R - rand) * .8, np.abs(z) - .115 * (1 - .45 * a ** 2) - .06 * np.clip(R - .2, 0, 1) + .045 * np.exp(-(a / .16) ** 2))
    return np.maximum(smin(d, ell(p, V3(0, .5, -.05), V3(.095, .095, .11)), .015), z - .02)


_FF = [Frucht(61, (.0, .10, 0), .15, 12, 5), Frucht(62, (.0, -.16, 0), .11, 9, 4)]


def _pokaleck(p):
    """Fruchtgehänge über den Ecken des Pokals mit fallendem Blattstrang; Höhe 1"""
    q = p - V3(0, .74, 0)
    d = np.minimum(_FF[0](q * V3(1, 1, 1)), _FF[1](q))
    for i in range(5):
        y = .46 - .085 * i
        d = smin(d, ell(p, V3(.02 * (-1) ** i, y, -.05), V3(.085 - .010 * i, .060, .060)) - .010 * np.sin(p[:, 0] * 90 + i), .015)
    return np.maximum(d, p[:, 2] - .05)


def _pokalschild(p):
    """ovales Schild mit Rollwerkrahmen, oben Blattbund; Höhe 1"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = np.stack([np.abs(x), y, z], 1)
    o = np.hypot(x / (.27 + .06 * (y - .5)), (y - .52) / .37)
    d = np.maximum((o - 1) * .27, np.abs(z) - .040 - .050 * np.clip(1 - o, 0, 1))
    d = smin(d, np.maximum(np.abs((o - 1.12) * .27) - .032, np.abs(z + .03) - .050), .012)
    d = smin(d, linie(m, spirale(.105, .115, .080, 1.6, -5.2), .034, .022, -.05), .014)
    d = smin(d, ell(p, V3(0, .09, -.03), V3(.075, .10, .060)), .02)
    for i, a in enumerate((-.9, -.3, .3, .9)):
        d = smin(d, blattwerk(p, (.05 * a, .90), .17, math.pi / 2 - a, 3, -.05), .012)
    return np.maximum(d, z - .03)


FIG.update({
    'fb_friede': Friede(), 'fb_rosette': R_((-.53, -.03, -.20), (.53, 1.03, .04), _rosette),
    'fb_gehaenge': R_((-.24, -.02, -.24), (.24, 1.06, .07), _pokaleck), 'fb_schild': R_((-.44, -.02, -.16), (.44, 1.10, .05), _pokalschild),
})
