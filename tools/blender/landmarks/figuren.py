"""Gewandfiguren der Wahrzeichen (Heilige, Allegorien, Engel, Raubkatzen der Quadriga) als Abstandsfunktion modelliert.

Jede Figur ist eine Funktion p (n, 3) -> Abstand; die Oberfläche entsteht mit Surface Nets, die Normalen direkt aus der
Funktion (dadurch bleiben die Gewandfalten auch nach dem Ausdünnen der Dreiecke sichtbar).
Höhe 1 = Scheitel der stehenden Figur, Blick nach -z, Standfläche y = 0.
"""
import math
import numpy as np


def V3(*a):
    return np.array(a, float)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def kapsel(p, a, b, r0, r1=None):
    """Kapsel mit veränderlichem Radius"""
    r1 = r0 if r1 is None else r1
    ba = b - a
    h = np.clip(((p - a) @ ba) / (ba @ ba), 0, 1)
    return np.linalg.norm(p - a - h[:, None] * ba, axis=1) - (r0 + (r1 - r0) * h)


def ell(p, c, r):
    q = (p - c) / r
    k = np.linalg.norm(q, axis=1)
    return (k - 1) * min(r)


def rot_y(p, a):
    c, s = math.cos(a), math.sin(a)
    return np.stack([p[:, 0] * c - p[:, 2] * s, p[:, 1], p[:, 0] * s + p[:, 2] * c], 1)


def rot_x(p, a):
    c, s = math.cos(a), math.sin(a)
    return np.stack([p[:, 0], p[:, 1] * c - p[:, 2] * s, p[:, 1] * s + p[:, 2] * c], 1)


def rot_z(p, a):
    c, s = math.cos(a), math.sin(a)
    return np.stack([p[:, 0] * c - p[:, 1] * s, p[:, 0] * s + p[:, 1] * c, p[:, 2]], 1)


def kasten(p, c, h, r=0.0):
    q = np.abs(p - c) - (np.array(h) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r


def grat(x):
    """Falte: scharfer Grat, runde Tiefe"""
    return 1 - 2 * np.abs(np.sin(x * 0.5)) ** 0.8


class Heiliger:
    """stehende Gewandfigur mit Mantel; kw: seite (+1/-1 Standbein), arme [(ellbogen, hand)] rechts/links, kopf, falten"""

    nz, tris = 200, 8000

    def __init__(self, seed=0, seite=1, armr=None, arml=None, kopf='bart', mantel=1, schritt=0.05, buch=None, dreh=0.0, fluegel=False, stab=None, kreuz=None):
        self.r = np.random.default_rng(seed)
        self.ph = self.r.uniform(0, 6.28, 12)
        self.s = seite
        self.armr = armr or (V3(.175, .60, -.02), V3(.10, .60, -.17))
        self.arml = arml or (V3(-.185, .60, .01), V3(-.13, .50, -.12))
        self.kopf, self.mantel, self.schritt, self.buch, self.dreh, self.fluegel = kopf, mantel, schritt, buch, dreh, fluegel
        self.stab, self.kreuz = stab, kreuz
        self.lo, self.hi = V3(-.36, -.005, -.34), V3(.36, 1.12 if kopf == 'mitra' else 1.05, .30)
        for a in (self.armr, self.arml):
            for q in a:
                self.lo = np.minimum(self.lo, q - .09)
                self.hi = np.maximum(self.hi, q + .09)
        if fluegel:
            self.lo = np.minimum(self.lo, V3(-.42, 0, -.3))
            self.hi = np.maximum(self.hi, V3(.42, 1.15, .42))

    def __call__(self, p):
        from figuren_fein import falte, hand, kopf as feinkopf          # erst hier: figuren_fein baut selbst auf diesem Modul auf
        s, ph = self.s, self.ph
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        # Körperachse mit Hüftschwung (Kontrapost)
        ax = s * (.028 * np.sin(np.clip(y, 0, 1) * math.pi * 1.05) - .012 * np.clip((y - .75) / .25, 0, 1))
        az = -.012 * np.sin(y * 2.6)
        q = np.stack([x - ax, y, z - az], 1)
        th = np.arctan2(q[:, 0], -q[:, 2])
        # Untergewand: Glocke mit senkrechten Falten, zum Saum hin tiefer
        t = np.clip(y / .60, 0, 1)
        rx = .152 - .040 * t + .03 * np.clip((.10 - y) / .10, 0, 1)
        rz = .118 - .030 * t + .025 * np.clip((.10 - y) / .10, 0, 1)
        rr = np.hypot(q[:, 0] / rx, q[:, 2] / rz)
        f = (grat(9 * th + ph[0] + 2.2 * np.sin(y * 6 + ph[1])) * .55 + grat(5 * th + ph[2] - y * 5) * .45)
        amp = .026 * (1 - .70 * t) * np.clip((.66 - y) / .2, 0, 1)
        rock = (rr - 1) * np.minimum(rx, rz) - f * amp - falte(23 * th + 3 * np.sin(y * 9 + ph[11]) + ph[3]) * .0042 * np.clip((.62 - y) / .2, 0, 1)
        rock = np.maximum(rock, np.maximum(-y, y - .66))
        # Spielbein drückt durch den Stoff
        kn = V3(-s * .055 + s * .01, .30, -.105)
        d = smin(rock, kapsel(p, V3(-s * .05, .52, -.03), kn, .062, .050), .045)
        d = smin(d, kapsel(p, kn, V3(-s * .062, .05, -.075 - self.schritt), .046, .036), .04)
        # Rumpf
        tw = self.dreh
        r = rot_y(p - V3(s * .02, 0, 0), tw)
        rumpf = ell(r, V3(0, .655, -.004), V3(.112, .165, .082))
        rumpf = smin(rumpf, kapsel(r, V3(-.105, .775, .004), V3(.105, .775, .004), .050), .05)
        rf = grat(r[:, 0] * 60 + 26 * (y - .6) * np.sign(self.mantel) + ph[4]) * .009 * np.clip((.78 - y) / .1, 0, 1)
        d = smin(d, rumpf - rf, .03)
        # Gürtel
        # Mantel: Schale über einer Schulter, schräg über den Leib gezogen
        m = self.mantel
        if m:
            sg = np.sign(m)
            rm = np.hypot(q[:, 0] / (.150 - .02 * t), (q[:, 2] - .012) / (.125 - .012 * t))
            fm = grat(4.5 * th * sg + 15 * y + ph[5] + .8 * np.sin(6 * y + ph[6])) * .55 + grat(7 * th * sg - 6 * y + ph[7]) * .45
            ob = np.clip((y - .60) / .2, 0, 1)
            sch = (rm - 1 + .28 * ob) * .118 - fm * (.030 - .016 * ob)
            # Kante: vorn schräg von der Hüfte zur Schulter, hinten ganz geschlossen
            unten = (.12 + .10 * np.sin(th * 1.0 + ph[9]) * .5 + .05 * sg * np.sin(th)) - y
            sch = smax(sch, (.30 + .9 * (sg * q[:, 0] + .10) - y) * np.where(q[:, 2] < .03, .55, -1), .012)
            sch = smax(sch, unten * .8, .012)
            sch = smax(sch, y - .80, .03)
            d = smin(d, sch, .010)
        # Hals, Kopf
        hc = V3(s * .018, .925, -.012)
        d = smin(d, kapsel(p, V3(s * .018, .80, .0), hc, .036, .032), .03)
        h = rot_y(p - hc, -tw * .8 + s * .25)
        k = self.kopf
        kopf = feinkopf(h, {'bart': 'apostel', 'mitra': 'apostel', 'kahl': 'kahl', 'schleier': 'frau'}.get(k, 'juengling'), ph[10])
        if k == 'schleier':
            sl = ell(h, V3(0, -.012, .014), V3(.070, .100, .072))
            sl = np.maximum(sl, -(h[:, 2] + .026 - np.clip(-h[:, 1] - .05, 0, 1) * .4)) - grat(h[:, 0] * 90 + 30 * h[:, 1] + ph[10]) * .004
            kopf = smin(kopf, sl, .008)
        if k == 'mitra':
            mz = np.maximum(np.maximum(np.abs(h[:, 0]) * .86 + (h[:, 1] - .15) * .5, np.abs(h[:, 2]) - .045 + np.clip(h[:, 1] - .05, 0, 1) * .3), .040 - h[:, 1])
            kopf = np.minimum(kopf, np.maximum(mz, np.abs(h[:, 0]) - .060))
        if k == 'helm':
            kopf = np.minimum(kopf, np.maximum(ell(h, V3(0, .012, 0), V3(.064, .074, .072)), .016 - h[:, 1] + .5 * np.maximum(0, -h[:, 2] - .03)))
            kopf = np.minimum(kopf, np.maximum(np.maximum(np.abs(h[:, 0]) - .009, np.hypot(h[:, 1] - .030, h[:, 2] - .010) - .088 - .003 * grat(np.arctan2(h[:, 1], h[:, 2]) * 24)), .040 - h[:, 1]))
        d = smin(d, kopf, .012)
        # Arme mit weiten Ärmeln
        for sx, (el, ha) in ((1, self.armr), (-1, self.arml)):
            sh = V3(s * .02, 0, 0) + rot_y(V3(sx * .112, .768, .004)[None], -tw)[0]
            fa = grat(((p - sh) @ (el - sh)) * 420 + ph[3] + 3 * x) * .0035
            d = smin(d, kapsel(p, sh, el, .046, .040) - fa, .030)
            mid = el + (ha - el) * .72
            fb = grat(((p - el) @ (ha - el)) * 420 + ph[8] + 4 * y) * .004
            # weiter Ärmel, am Unterarm offen, der Stoff hängt darunter in Falten herab
            d = smin(d, kapsel(p, el, mid, .037, .040) - fb, .018)
            hae = kapsel(p, mid, mid + V3(0, -.100, .012), .034, .010) - .0055 * falte(((p - mid) @ (ha - el)) * 700 + ph[8])
            d = smin(d, hae, .016)
            t_ = (ha - el) / np.linalg.norm(ha - el)
            d = smax(d, -(kapsel(p, mid + t_ * .030, ha, .029, .036)), .006)
            d = smin(d, kapsel(p, mid, ha, .0205, .0150), .004)
            fasst = sx > 0 and (self.stab is not None or self.kreuz is not None)
            ri = V3(-.55, -.05, -.45) if fasst else t_ + V3(-sx * .10, .06, -.12)
            d = smin(d, hand(p / 1.12, ha / 1.12, ri, V3(sx * .55, .60, -.55), sx, .95 if fasst else .28) * 1.12, .003)
        # Füße
        d = smin(d, ell(p, V3(-s * .065, .016, -.125 - self.schritt), V3(.026, .022, .055)), .012)
        d = smin(d, ell(p, V3(s * .045, .016, -.125), V3(.026, .022, .050)), .012)
        if self.buch is not None:
            b = rot_y(rot_x(p - self.buch, .35), .5)
            d = np.minimum(d, kasten(b, V3(0, 0, 0), (.048, .062, .017), .004))
        if self.stab is not None:
            a, b, r = self.stab
            d = np.minimum(d, kapsel(p, a, b, r))
        if self.kreuz is not None:
            a, b, arm, r = self.kreuz
            d = np.minimum(d, kapsel(p, a, b, r))
            c = b + (a - b) * .18
            d = np.minimum(d, kapsel(p, c - arm, c + arm, r))
        if self.fluegel:
            for sx in (-1, 1):
                w = p - V3(sx * .06, .74, .085)
                w = rot_y(w, sx * .85)
                u = np.stack([w[:, 0] * sx, w[:, 1], w[:, 2]], 1)
                L = np.hypot(u[:, 0] - .05, (u[:, 1] + .04) * .62)
                fl = np.maximum(L - .21, np.maximum(-.02 - u[:, 0], np.abs(u[:, 2]) - .016))
                fl = np.maximum(fl, (u[:, 1] - .26 - .4 * u[:, 0]) * .8)
                fl = fl - grat(np.arctan2(u[:, 0] + .1, u[:, 1] + .5) * 60) * .005
                d = smin(d, fl, .012)
        # Plinthe
        return np.minimum(d, kasten(p, V3(0, .008, -.01), (.155, .014, .15), .004))


class Sitzend:
    """sitzende Gewandfigur auf Giebelschräge oder Attika: Tuch über den Knien, das dazwischen in Falten zum Boden fällt"""

    nz, tris = 200, 8000

    def __init__(self, seed=0, seite=1, arm=None):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 10)
        self.s = seite
        self.arm = V3(seite * .26, .72, -.10) if arm is None else arm
        self.lo, self.hi = V3(-.42, -.01, -.40), V3(.42, .88, .26)

    def __call__(self, p):
        from figuren_fein import falte, hand, kopf as feinkopf          # erst hier: figuren_fein baut selbst auf diesem Modul auf
        s, ph = self.s, self.ph
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        # Rock: Schenkel und Schienbeine weich verbunden, damit das Tuch zwischen den Knien durchhängt
        B = [(V3(sx * .06, .25, .03), V3(sx * kx + s * .04, .285, -.20), V3(sx * kx + s * .06, .05, -.225 - .03 * sx * s)) for sx, kx in ((1, .10), (-1, .07))]
        rock = 1e9
        for hip, kn, fu in B:
            bein = smin(kapsel(p, hip, kn, .080, .062), kapsel(p, kn, fu, .060, .066), .03)
            rock = bein if np.isscalar(rock) else smin(rock, bein, .075)
        # die Stoffbahn zwischen den Schienbeinen, oben als Mulde durchhängend
        a, b = B[1], B[0]
        bahn = kasten(p, V3((a[2][0] + b[2][0]) / 2, .135, -.195), (.105, .125, .022), .020)
        bahn = smax(bahn, y - .225 - 2.6 * (x - (a[1][0] + b[1][0]) / 2) ** 2, .02)
        rock = smin(rock, bahn, .035)
        unten = np.clip((.27 - y) / .10, 0, 1)
        rock = rock - unten * (.0105 * falte(x * 105 + 7 * y + ph[0]) + .0045 * falte(x * 230 - 12 * y + ph[1]))
        rock = rock - (1 - unten) * .0065 * falte(z * 95 + 70 * np.abs(x - s * .04) + ph[2])
        rock = smax(rock, .022 + .010 * np.sin(x * 40 + ph[3]) - y, .010)
        d = smin(kasten(p, V3(0, .10, .06), (.155, .10, .14), .012), rock, .012)
        for hip, kn, fu in B:
            d = smin(d, ell(p, V3(fu[0], .020, fu[2] - .055), V3(.026, .020, .052)), .008)
        # Oberkörper, leicht zur Seite geneigt; Gürtel unter der Brust
        n = s * .16
        t = rot_z(p - V3(s * .02, .28, .04), n)
        r = smin(ell(t, V3(0, .115, 0), V3(.092, .160, .074)), kapsel(t, V3(-.098, .232, 0), V3(.098, .232, 0), .043), .05)
        r = smin(r, ell(np.stack([np.abs(t[:, 0]), t[:, 1], t[:, 2]], 1), V3(.040, .165, -.052), V3(.036, .036, .030)), .022)
        ob = np.clip((t[:, 1] - .115) / .02, 0, 1)
        r = r - .0050 * ob * falte(t[:, 0] * 150 + 60 * (t[:, 1] - .2) * np.sign(t[:, 0]) + ph[4]) - .0065 * (1 - ob) * falte(t[:, 0] * 120 + ph[5])
        r = smin(r, np.maximum(np.hypot(t[:, 0] / .094, t[:, 2] / .078) * .085 - .088, np.abs(t[:, 1] - .112) - .007), .004)
        d = smin(d, r, .018)
        # Mantel: von der Schulter über den Rücken und quer über den Schoß
        ma = kapsel(t, V3(-s * .095, .250, .025), V3(-s * .125, .030, .055), .042, .058)
        ma = smin(ma, kapsel(t, V3(-s * .125, .020, .045), V3(s * .080, -.005, -.120), .046, .040), .03)
        ma = ma - .0080 * falte((t[:, 1] * s + t[:, 0]) * 125 + 40 * t[:, 2] + ph[6]) - .003 * falte(t[:, 1] * 260 + 90 * t[:, 0] + ph[7])
        d = smin(d, ma, .010)
        # Arme: Ärmel bis zum Ellbogen, Unterarm und Hand frei
        for sx, ha in ((s, self.arm), (-s, V3(-s * .19, .335, -.135))):
            q = V3(sx * .105, .232, 0)
            sh = V3(q[0] * math.cos(n) + q[1] * math.sin(n), -q[0] * math.sin(n) + q[1] * math.cos(n), 0) + V3(s * .02, .28, .04)
            el = (sh + ha) / 2 + V3(sx * .055, -.05, .03)
            u = el - sh
            d = smin(d, kapsel(p, sh, sh + u * .86, .044, .043) - .0050 * falte((p - sh) @ u * 620 + 34 * x * sx + 45 * z + ph[8]) - .0016 * falte((p - sh) @ u * 1300 - 60 * z + ph[9]), .018)
            d = smin(d, kapsel(p, el, el + (ha - el) * .45, .029, .028), .010)
            d = smin(d, kapsel(p, el + (ha - el) * .4, ha, .027, .0165), .008)
            hoch = sx == s
            ri = (ha - el) / np.linalg.norm(ha - el) + (V3(sx * .1, .1, -.25) if hoch else V3(sx * .2, -.35, -.2))
            d = smin(d, hand(p / 1.08, ha / 1.08, ri, V3(sx * .5, .2, .8) if hoch else V3(sx * .2, 1, -.1), sx, .25 if hoch else .40) * 1.08, .003)
        hc = V3(0, .388, -.012)
        d = smin(d, kapsel(t, V3(0, .25, 0), hc + V3(0, -.03, .008), .033, .029), .022)
        h = rot_z(rot_y(t - hc, s * .45), -n * .8)
        return smin(d, feinkopf(h, 'frau', ph[9]), .008)


class Panther:
    """schreitende Raubkatze der Quadriga; Länge etwa 1, Blick nach -z"""

    def __init__(self, phase=0.0, kopf=0.0):
        self.f, self.k = phase, kopf
        self.lo, self.hi = V3(-.20, -.01, -.62), V3(.20, .80, .66)

    def __call__(self, p):
        f = self.f
        d = kapsel(p, V3(0, .44, .28), V3(0, .47, -.20), .125, .135)
        d = smin(d, ell(p, V3(0, .43, .28), V3(.115, .15, .15)), .05)
        d = smin(d, ell(p, V3(0, .45, -.22), V3(.115, .165, .13)), .05)
        hd = V3(.05 * self.k, .66, -.44)
        d = smin(d, kapsel(p, V3(0, .52, -.26), hd, .095, .075), .06)
        d = smin(d, ell(p, hd, V3(.075, .078, .088)), .03)
        d = smin(d, ell(p, hd + V3(0, -.028, -.075), V3(.044, .040, .050)), .02)
        for sx in (-1, 1):
            d = smin(d, ell(p, hd + V3(sx * .052, .072, .02), V3(.022, .030, .014)), .01)
            for z0, ph in ((-.24, f), (.30, f + math.pi)):
                sw = .13 * math.sin(ph + (0 if sx > 0 else math.pi))
                li = max(0.0, .07 * math.cos(ph + (0 if sx > 0 else math.pi)))
                a = V3(sx * .075, .40, z0)
                k = V3(sx * .085, .21 + li, z0 + sw * .4 + (.05 if z0 > 0 else -.02))
                fu = V3(sx * .085, .035 + li, z0 + sw)
                d = smin(d, kapsel(p, a, k, .070, .042), .035)
                d = smin(d, kapsel(p, k, fu, .040, .030), .02)
                d = smin(d, ell(p, fu + V3(0, -.008, -.025), V3(.036, .028, .052)), .015)
        T = [V3(0, .48, .40), V3(0, .36, .52), V3(.03, .24, .56), V3(.06, .22, .62)]
        for a, b in zip(T[:-1], T[1:]):
            d = smin(d, kapsel(p, a, b, .024, .020), .015)
        return d


class Greif(Panther):
    """sitzender bis schreitender Greif mit erhobenen Flügeln (Ecken des Bühnenhauses)"""

    def __init__(self, phase=0.0):
        super().__init__(phase, 0.0)
        self.lo, self.hi = V3(-.30, -.01, -.64), V3(.30, 1.12, .70)

    def __call__(self, p):
        d = Panther.__call__(self, p)
        # Schnabel und aufgerichteter Hals
        d = smin(d, kapsel(p, V3(0, .52, -.26), V3(0, .80, -.40), .10, .070), .06)
        d = smin(d, ell(p, V3(0, .84, -.43), V3(.066, .070, .090)), .03)
        d = smin(d, kapsel(p, V3(0, .83, -.50), V3(0, .775, -.575), .034, .012), .02)
        for sx in (-1, 1):
            q = p - V3(sx * .11, .52, -.10)
            q = rot_z(q, sx * -.22)
            # Flügel: gebogene Platte, Federn als Riefen, nach hinten oben auslaufend
            u, v = q[:, 2], q[:, 1]
            r = np.hypot(u - .42, v + .02)
            form = np.maximum(np.abs(r - .30) - .15 * np.clip(1.15 - np.abs(np.arctan2(v + .02, u - .42) - 1.75) * .75, .05, 1), -(v + .06))
            fe = .012 * np.sin(np.arctan2(v + .02, u - .42) * 26)
            pl = np.maximum(form, np.abs(q[:, 0]) - .020 - fe * .6)
            d = smin(d, pl, .03)
        return d


class Putto:
    """stehendes Kind mit Hüfttuch, die Arme mit Blumen oder Muschel erhoben (Balustraden des Zwingers); Höhe 1"""

    nz, tris = 190, 8000

    def __init__(self, seed=0, seite=1, armr=(.26, .62, -.10), arml=(-.24, .50, -.16)):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 8)
        self.s, self.r, self.l = seite, V3(*armr), V3(*arml)
        self.lo, self.hi = V3(-.38, -.01, -.36), V3(.38, 1.06, .30)

    def __call__(self, p):
        from figuren_fein import falte, hand, kopf as feinkopf
        s, ph = self.s, self.ph
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        d = ell(p, V3(.01 * s, .47, -.008), V3(.132, .130, .118))
        d = smin(d, ell(p, V3(0, .62, -.005), V3(.118, .125, .094)), .05)
        d = smin(d, ell(m, V3(.052, .655, -.070), V3(.044, .036, .028)), .03)
        for sx in (-1, 1):
            vor = -.07 if sx != s else .01
            hue, kn, fu = V3(sx * .065, .42, 0), V3(sx * .085, .235, vor - .015), V3(sx * .085, .05, vor + .03)
            d = smin(d, kapsel(p, hue, kn, .083, .060), .04)
            d = smin(d, ell(p, kn + V3(0, .002, -.030), V3(.036, .034, .030)), .015)
            d = smin(d, kapsel(p, kn, fu, .056, .038), .016)
            d = smin(d, ell(p, kn * .6 + fu * .4 + V3(0, 0, .016), V3(.050, .062, .048)), .02)
            d = smin(d, ell(p, fu + V3(0, -.02, -.035), V3(.034, .026, .062)), .014)
            for i in range(5):
                d = smin(d, ell(p, fu + V3(sx * (-.022 + .0115 * i), -.028, -.094 + .005 * i), V3(.0075 - .0005 * i, .009, .012)), .004)
            h = self.r if sx > 0 else self.l
            sh = V3(sx * .112, .69, 0)
            el = (sh + h) / 2 + V3(sx * .05, -.05, .02)
            d = smin(d, kapsel(p, sh, el, .050, .041), .03)
            d = smin(d, kapsel(p, el, el + (h - el) * .5, .041, .040), .010)
            d = smin(d, kapsel(p, el + (h - el) * .5, h, .038, .026), .010)
            u = (h - el) / np.linalg.norm(h - el)
            d = smin(d, hand(p / 1.5, h / 1.5, u + V3(0, .15, -.1), V3(sx * .6, -.5, .5), sx, .55) * 1.5, .005)
        # Kinderkopf: großer Schädel, volle Wangen, kurze Locken
        hc = V3(.02 * s, .862, -.015)
        d = smin(d, kapsel(p, V3(0, .70, 0), hc + V3(0, -.05, .01), .052, .050), .03)
        h = rot_y(p - hc, s * .22)
        k = feinkopf(h / 1.95, 'nymphe' if s > 0 else 'juengling', ph[5]) * 1.95
        hm = np.stack([np.abs(h[:, 0]), h[:, 1], h[:, 2]], 1)
        k = smin(k, ell(hm, V3(.048, -.040, -.060), V3(.036, .036, .032)), .025)
        # Locken in die Stirn, sonst wirkt der hohe Haaransatz greisenhaft
        for i in range(9):
            w = -1.15 + 2.3 * i / 8
            c = V3(.098 * math.sin(w), .066 + .022 * math.cos(w) + .006 * (i % 2), .012 - .108 * math.cos(w))
            q = h - c
            k = smin(k, np.linalg.norm(q * V3(1, .8, 1), axis=1) - .021 - .0035 * falte(np.arctan2(q[:, 1], q[:, 0]) * 2 + 420 * np.hypot(q[:, 0], q[:, 1])), .007)
        d = smin(d, k, .012)
        # Tuch um die Hüfte, vorn geschlossen, hinten bis zum Boden als Stütze
        th = np.arctan2(x, -z)
        tu = (np.hypot(x / .166, z / .150) - 1) * .145 - .0100 * falte(9 * th + 22 * y + ph[3]) - .0045 * falte(21 * th - 16 * y + ph[4])
        tu = smax(tu, np.abs(y - .435 - .035 * np.sin(th + s)) - .088 - .008 * np.sin(5 * th + ph[6]), .010)
        d = smin(d, tu, .010)
        st = kapsel(p, V3(s * .10, .02, .11), V3(s * .09, .44, .10), .075, .055) - .0110 * falte(x * 100 + 6 * y + ph[4])
        d = smin(d, st, .02)
        # Blumenstrauß: einzelne Blüten statt einer Kugel
        rg = np.random.default_rng(int(ph[0] * 1000))
        d = smin(d, np.linalg.norm(p - self.r - V3(0, .062, -.020), axis=1) - .050, .004)
        for i in range(14):
            v = rg.normal(size=3)
            c = self.r + V3(0, .062, -.020) + v / np.linalg.norm(v) * .050
            q = p - c
            w = np.arctan2(q[:, 0], q[:, 1] + .3 * q[:, 2])
            d = smin(d, np.linalg.norm(q, axis=1) - .026 - .005 * np.cos(5 * w + i), .004)
        return smin(d, kasten(p, V3(0, .0, .03), (.19, .025, .17), .01), .010)


class Held:
    """stehender Held mit erhobenem rechtem Arm, Mauerkrone und Füllhorn, ein Tuch um die Hüften (Goldener Mann auf dem
    Rathausturm); Höhe 1 bis zum Scheitel"""

    nz, tris = 200, 8000

    def __init__(self):
        self.lo, self.hi = V3(-.36, -.01, -.30), V3(.36, 1.30, .26)

    def __call__(self, p):
        from figuren_fein import falte, hand, kopf as feinkopf, leib
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        d = np.maximum(leib(p, 1), y - .86)
        for hue, kn, fu in ((V3(.05, .50, 0), V3(.085, .275, -.05), V3(.075, .04, .01)), (V3(-.05, .50, 0), V3(-.07, .27, .0), V3(-.085, .04, .075))):
            d = smin(d, kapsel(p, hue, kn, .066, .044), .035)
            d = smin(d, ell(p, kn + V3(0, .004, -.022), V3(.030, .034, .026)), .012)
            d = smin(d, kapsel(p, kn + V3(0, 0, .008), fu, .044, .026), .02)
            d = smin(d, ell(p, kn * .62 + fu * .38 + V3(0, 0, .022), V3(.040, .068, .040)), .02)
            d = smin(d, ell(p, fu + V3(0, -.018, -.045), V3(.028, .022, .070)), .015)
        # Tuch um die Hüften, an der Seite geknotet
        th = np.arctan2(x, -z)
        q = y + .10 * x
        tu = (np.hypot(x / (.112 + .10 * (.54 - y)), z / (.092 + .14 * (.54 - y))) - 1) * .095 - .0085 * falte(9 * th + 26 * y) - .004 * falte(21 * th - 12 * y)
        d = smin(d, np.maximum(tu, np.maximum(q - .555, .395 + .030 * np.sin(th * 2 + 1) - y)), .010)
        d = smin(d, kapsel(p, V3(.118, .530, -.02), V3(.140, .330, .01), .026, .034) - .007 * falte(z * 150 + 9 * y), .015)
        # rechter Arm hoch, linker hält das Füllhorn
        for sx, sh, el, ha, ri, ru, gr in ((1, V3(.125, .795, .0), V3(.205, .925, -.03), V3(.175, 1.075, -.07), V3(-.10, 1, -.25), V3(.5, .1, .6), .15),
                                           (-1, V3(-.125, .785, .0), V3(-.190, .620, .03), V3(-.150, .510, -.060), V3(.15, -.55, -.8), V3(-.8, .5, -.2), .55)):
            d = smin(d, ell(p, sh, V3(.050, .050, .050)), .025)
            d = smin(d, kapsel(p, sh, el, .040, .031), .02)
            d = smin(d, kapsel(p, el, el + (ha - el) * .5, .032, .030), .012)
            d = smin(d, kapsel(p, el + (ha - el) * .45, ha, .029, .018), .012)
            d = smin(d, hand(p / 1.12, ha / 1.12, ri, ru, sx, gr) * 1.12, .004)
        T = [V3(-.165, .540, -.120), V3(-.205, .420, -.030), V3(-.200, .270, .050), V3(-.165, .150, .070)]
        for i, (a, b) in enumerate(zip(T[:-1], T[1:])):
            d = smin(d, kapsel(p, a, b, (.062, .048, .030)[i], (.048, .030, .010)[i]) - .003 * falte((p - a) @ (b - a) * 1500), .012)
        rg = np.random.default_rng(4)
        for i in range(9):                                       # Früchte am Rand des Füllhorns
            a = i * 2.4
            d = smin(d, np.linalg.norm(p - T[0] - V3(.040 * math.cos(a), .030 + .012 * (i % 3), .040 * math.sin(a)), axis=1) - float(rg.uniform(.018, .026)), .006)
        hc = V3(.008, .932, -.018)
        d = smin(d, kapsel(p, V3(.0, .82, 0), hc + V3(0, -.03, .01), .036, .033), .025)
        h = rot_y(p - hc, .25)
        d = smin(d, feinkopf(h, 'juengling', .4), .010)
        # Mauerkrone
        rr = np.hypot(h[:, 0], h[:, 2] - .010)
        a = np.arctan2(h[:, 0], h[:, 2] - .010)
        kr = np.maximum(np.abs(rr - .060) - .008, np.abs(h[:, 1] - .068) - .018 - .010 * (np.sin(a * 6) > 0))
        d = np.minimum(d, kr)
        return smin(d, kasten(p, V3(0, .008, .02), (.17, .016, .15), .008), .015)


class Vase:
    """Prunkvase mit Früchten; Höhe 1"""

    def __init__(self):
        self.lo, self.hi = V3(-.40, -.01, -.40), V3(.40, 1.04, .40)

    def __call__(self, p):
        r, y = np.hypot(p[:, 0], p[:, 2]), p[:, 1]
        Y = np.array([0, .06, .10, .16, .22, .30, .42, .52, .58, .62, .66, .70])
        Rr = np.array([.20, .20, .13, .075, .12, .24, .30, .27, .22, .25, .29, .26])
        th = np.arctan2(p[:, 0], p[:, 2])
        rr = np.interp(y, Y, Rr) + .010 * np.cos(12 * th) * ((y > .24) & (y < .50))
        d = np.maximum((r - rr) * .75, np.maximum(-y, y - .70))
        f = np.linalg.norm((p - V3(0, .76, 0)) / V3(1.15, .9, 1.15), axis=1) - .19 - .035 * np.sin(p[:, 0] * 34) * np.sin(p[:, 1] * 34 + 1) * np.sin(p[:, 2] * 34 + 2)
        d = smin(d, f, .02)
        for sx in (-1, 1):
            q = p - V3(sx * .27, .52, 0)
            d = smin(d, np.hypot(np.hypot(q[:, 0], q[:, 1]) - .085, q[:, 2]) - .026, .02)
        return d


class Kartusche:
    """Wappenkartusche: gewölbtes Schild, Rollwerk, Muschel am Fuß, Krone oder Maske darüber; Höhe 1, Rückseite bei z = 0"""

    def __init__(self, krone=True):
        self.krone = krone
        self.lo, self.hi = V3(-.50, -.02, -.34), V3(.50, 1.06, .06)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        c = V3(0, .44, 0)
        d = ell(p, c, V3(.25, .32, .17))
        # Wappenfelder als flaches Relief
        d = d - .008 * np.sign(np.sin(x * 26)) * np.sign(np.sin((y - .44) * 24)) * (np.hypot(x / .2, (y - .44) / .26) < 1)
        r = np.hypot(x / .30, (y - .44) / .375)
        d = smin(d, np.hypot((r - 1) * .32, z + .055) - .036, .015)
        for sx in (-1, 1):
            q = x * sx
            for cx, cy, R, t in ((.335, .70, .085, .034), (.375, .27, .075, .032), (.20, .085, .07, .03), (.17, .845, .06, .028)):
                rr = np.hypot(q - cx, y - cy)
                a = np.arctan2(y - cy, q - cx)
                d = smin(d, np.hypot(rr - R * (.80 + .16 * np.sin(a)), z + .07) - t, .02)
                d = smin(d, np.sqrt((q - cx) ** 2 + (y - cy) ** 2 + (z + .085) ** 2) - t * 1.15, .012)
            d = smin(d, kapsel(p, V3(sx * .40, .33, -.06), V3(sx * .40, .62, -.05), .040, .034), .04)
            # Akanthuslaub an den Flanken
            d = smin(d, ell(p, V3(sx * .30, .17, -.05), V3(.10, .06, .05)) - .012 * grat(40 * x + 30 * y), .03)
        th = np.arctan2(x, y + .02)
        mu = np.maximum(np.hypot(x, y - .02) - .145 - .012 * np.cos(th * 14), np.abs(z + .06 + .05 * np.cos(th * 14) * .3) - .035)
        d = smin(d, np.maximum(mu, -y), .02)
        if self.krone:
            rk = np.hypot(x, (z + .06) * 1.1)
            k = np.abs(rk - (.125 + .035 * np.sin(np.clip((y - .84) / .16, 0, 1) * 2.6))) - .016 - .010 * np.cos(np.arctan2(x, -z - .06) * 8)
            d = smin(d, np.maximum(k, np.maximum(.83 - y, y - .985)), .015)
            d = smin(d, ell(p, V3(0, .94, -.06), V3(.135, .055, .12)), .02)
            d = smin(d, np.linalg.norm(p - V3(0, 1.015, -.06), axis=1) - .034, .01)
        else:
            d = smin(d, maske(p - V3(0, .74, -.02), .30), .02)
        return np.maximum(d, z - .02)


def maske(p, h):
    """Maskaron der Höhe h, Fuß bei y = 0"""
    q = p / h
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    ax = np.abs(x)
    d = ell(q, V3(0, .50, -.10), V3(.25, .36, .26))
    m = np.stack([ax, y, z], 1)
    d = smin(d, kapsel(q, V3(0, .60, -.34), V3(0, .44, -.40), .032, .055), .04)
    d = smin(d, kapsel(m, V3(.045, .635, -.35), V3(.19, .625, -.27), .035, .03), .03)
    d = smin(d, ell(m, V3(.125, .44, -.27), V3(.075, .06, .06)), .03)
    d = -smin(-d, ell(m, V3(.105, .565, -.345), V3(.050, .032, .04)), .015)
    d = -smin(-d, ell(q, V3(0, .325, -.34), V3(.085, .030, .07)), .015)
    d = smin(d, ell(m, V3(.07, .375, -.325), V3(.09, .025, .04)), .02)
    a = np.arctan2(x, y - .5)
    la = np.maximum(np.hypot(x / 1.0, (y - .52) / 1.05) - .40 - .055 * np.cos(a * 11), np.abs(z + .10 - .10 * np.cos(a * 11) * .5) - .09)
    d = smin(d, np.maximum(la, .40 - np.hypot(x, y - .52) - .16), .05)
    ba = ell(q, V3(0, .17, -.18), V3(.17, .19, .13)) - .022 * np.sin(x * 60 + 3 * np.sin(y * 20))
    return smin(d, ba, .04) * h


class Maske:
    def __init__(self):
        self.lo, self.hi = V3(-.52, -.06, -.50), V3(.52, 1.06, .06)

    def __call__(self, p):
        return np.maximum(maske(p, 1.0), p[:, 2] - .02)


class Adler:
    """polnischer Adler mit angehobenen Schwingen, trägt die Krone des Kronentors; Höhe 1"""

    def __init__(self):
        self.lo, self.hi = V3(-.56, -.01, -.42), V3(.56, 1.06, .34)

    def __call__(self, p):
        d = ell(p, V3(0, .42, 0), V3(.17, .27, .16)) - .012 * np.sin(p[:, 1] * 44) * np.sin(p[:, 0] * 50)
        d = smin(d, kapsel(p, V3(0, .60, -.03), V3(0, .84, -.10), .095, .065), .06)
        d = smin(d, ell(p, V3(0, .90, -.13), V3(.066, .066, .088)), .03)
        d = smin(d, kapsel(p, V3(0, .89, -.20), V3(0, .845, -.285), .034, .010), .015)
        for sx in (-1, 1):
            q = p - V3(sx * .14, .60, .05)
            u, v = q[:, 0] * sx, q[:, 1]
            r = np.hypot(u, v + .10)
            a = np.arctan2(v + .10, u)
            fe = .5 + .5 * np.cos(a * 22)
            fl = np.maximum(r - (.40 - .10 * np.abs(a - .25)) + .03 * fe, np.abs(q[:, 2] + u * .25) - .035 - .012 * fe)
            fl = np.maximum(fl, -u - .04)
            d = smin(d, fl, .04)
            d = smin(d, kapsel(p, V3(sx * .07, .22, -.01), V3(sx * .08, .04, -.06), .060, .035), .03)
        return smin(d, ell(p, V3(0, .13, .13), V3(.12, .13, .05)), .03)


class Bueste:
    """bärtiger Kopf auf kurzem Pfeiler (Attika des Zuschauerhauses); Höhe 1"""

    def __init__(self, seed=0):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 4)
        self.lo, self.hi = V3(-.42, -.01, -.40), V3(.42, 1.04, .36)

    def __call__(self, p):
        d = kasten(p, V3(0, .10, 0), (.26, .11, .20), .02)
        br = ell(p, V3(0, .30, .02), V3(.33, .22, .20))
        d = smin(d, np.maximum(br, .12 - p[:, 1]), .04)
        d = smin(d, kapsel(p, V3(0, .42, 0), V3(0, .62, -.02), .13, .12), .05)
        k = ell(p, V3(0, .76, -.03), V3(.165, .21, .185))
        k = smin(k, kapsel(p, V3(0, .76, -.20), V3(0, .70, -.245), .022, .034), .03)
        k = np.where(p[:, 1] < 2, smax(k, -ell(p, V3(-.075, .775, -.215), V3(.045, .025, .04)), .02), k)
        k = smax(k, -ell(p, V3(.075, .775, -.215), V3(.045, .025, .04)), .02)
        lo = .016 * np.sin(p[:, 0] * 60 + self.ph[0]) * np.sin(p[:, 1] * 55 + self.ph[1]) * np.sin(p[:, 2] * 50)
        haar = ell(p, V3(0, .83, .035), V3(.195, .185, .195)) - lo
        bart = ell(p, V3(0, .575, -.135), V3(.115, .145, .095)) - lo
        return smin(smin(d, k, .02), smin(haar, bart, .02), .025)


def werte(fn, P):
    """Formfunktion an vielen Punkten, in vier Strängen: NumPy gibt die Sperre von Python während der Rechnung frei"""
    global _straenge
    if len(P) < 30000:
        return np.asarray(fn(P), float) if len(P) else np.zeros(0)
    if _straenge is None:
        from concurrent.futures import ThreadPoolExecutor
        _straenge = ThreadPoolExecutor(4)
    return np.concatenate(list(_straenge.map(lambda i: np.asarray(fn(P[i:i + 30000]), float), range(0, len(P), 30000))))


_straenge = None


def _gitterwerte(fn, ax, dim, h):
    """Werte auf dem Gitter. Erst jeder vierte Punkt, genau gerechnet wird nur dort, wo die Oberfläche in der Nähe liegen kann"""
    K = 4
    gr = [np.minimum(np.arange(0, n + K - 1, K), n - 1) for n in dim]
    X, Y, Z = np.meshgrid(*[a[g] for a, g in zip(ax, gr)], indexing='ij')
    G = werte(fn, np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)).reshape(X.shape)
    # Block nah genug: kleinster Betrag seiner acht Ecken unter dem Doppelten der Blockdiagonale (die Formfunktionen sind nur ungefähr Abstände)
    e = [G[i:G.shape[0] - 1 + i, j:G.shape[1] - 1 + j, k:G.shape[2] - 1 + k] for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    nah = np.min(np.abs(e), 0) < 2 * math.sqrt(3) * K * h
    bl = [np.minimum(np.arange(n) // K, m - 1) for n, m in zip(dim, nah.shape)]
    D = G[np.ix_(*bl)].copy()
    m = nah[np.ix_(*bl)]
    # auch die gemeinsamen Flächen zum Nachbarblock genau rechnen
    for a in range(3):
        v = np.roll(m, 1, a)
        v[tuple(slice(0, 1) if b == a else slice(None) for b in range(3))] = False
        m = m | v
    i = np.argwhere(m)
    D[m] = werte(fn, np.stack([ax[q][i[:, q]] for q in range(3)], 1))
    return D


def netz(fn, nz=110):
    """Surface Nets auf einem Gitter mit nz Zellen in der Höhe -> V, N, F"""
    lo, hi = fn.lo, fn.hi
    h = (hi[1] - lo[1]) / nz
    dim = np.ceil((hi - lo) / h).astype(int) + 3
    ax = [lo[i] - h + np.arange(dim[i]) * h for i in range(3)]
    D = _gitterwerte(fn, ax, dim, h)
    neg = D < 0
    c = [neg[i:dim[0] - 1 + i, j:dim[1] - 1 + j, k:dim[2] - 1 + k] for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    act = np.any(c, 0) & ~np.all(c, 0)
    idx = -np.ones(act.shape, int)
    cells = np.argwhere(act)
    idx[act] = np.arange(len(cells))
    acc = np.zeros((len(cells), 3))
    cnt = np.zeros(len(cells))
    cor = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for a in range(8):
        for b in range(a + 1, 8):
            if sum(abs(cor[a][q] - cor[b][q]) for q in range(3)) != 1:
                continue
            da = D[tuple((cells + cor[a]).T)]
            db = D[tuple((cells + cor[b]).T)]
            m = (da < 0) != (db < 0)
            t = np.where(m, da / np.where(m, da - db, 1), 0)
            acc += np.where(m[:, None], np.array(cor[a]) + (np.array(cor[b]) - np.array(cor[a])) * t[:, None], 0)
            cnt += m
    V = np.array([a[0] for a in ax]) + (cells + acc / cnt[:, None]) * h
    F = []
    for a in range(3):
        u, v = (a + 1) % 3, (a + 2) % 3
        s0 = [slice(None)] * 3
        s1 = [slice(None)] * 3
        s0[a], s1[a] = slice(0, -1), slice(1, None)
        e = np.argwhere(neg[tuple(s0)] != neg[tuple(s1)])
        e = e[(e[:, u] > 0) & (e[:, v] > 0) & (e[:, u] < dim[u] - 1) & (e[:, v] < dim[v] - 1)]
        eu, ev = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[v]
        q = [idx[tuple((e - o).T)] for o in (eu * 0, eu, eu + ev, ev)]
        F += [np.stack([q[0], q[1], q[2]], 1), np.stack([q[0], q[2], q[3]], 1)]
    F = np.concatenate(F)
    F = F[(F >= 0).all(1)]
    N = normalen(fn, V)
    g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    fl = np.einsum('ij,ij->i', g, N[F].sum(1)) < 0
    F[fl] = F[fl][:, [0, 2, 1]]
    return V, N, F


def normalen(fn, V, e=.004):
    N = np.stack([werte(fn, V + np.eye(3)[i] * e) - werte(fn, V - np.eye(3)[i] * e) for i in range(3)], 1)
    return N / np.maximum(1e-9, np.linalg.norm(N, axis=1, keepdims=True))


H = Heiliger
FIGUREN = {
    'heil_a': H(1, 1, kopf='bart', mantel=1, buch=V3(-.135, .555, -.15), armr=(V3(.19, .63, -.03), V3(.23, .84, -.10))),
    'heil_b': H(2, -1, kopf='mitra', mantel=-1, armr=(V3(.18, .62, -.03), V3(.20, .60, -.18)), stab=(V3(.215, .02, -.20), V3(.21, 1.04, -.19), .011), buch=V3(-.12, .53, -.14)),
    'heil_c': H(3, 1, kopf='schleier', mantel=1, armr=(V3(.165, .60, -.05), V3(.035, .69, -.16)), arml=(V3(-.17, .60, -.05), V3(-.02, .67, -.17)), dreh=.12),
    'heil_d': H(4, -1, kopf='locken', mantel=-1, armr=(V3(.20, .66, .02), V3(.27, .55, -.13)), arml=(V3(-.17, .60, -.04), V3(-.06, .72, -.15)), dreh=-.18),
    'heil_e': H(5, 1, kopf='bart', mantel=-1, kreuz=(V3(.16, .03, -.19), V3(.20, 1.02, -.12), V3(.13, .0, .02), .014), armr=(V3(.18, .62, -.04), V3(.175, .62, -.17)), dreh=.2),
    'heil_f': H(6, -1, kopf='kahl', mantel=1, armr=(V3(.19, .64, -.01), V3(.30, .74, -.14)), buch=V3(-.14, .56, -.14), dreh=-.15, schritt=.09),
    'heil_g': H(7, 1, kopf='helm', mantel=-1, armr=(V3(.19, .61, .0), V3(.22, .68, -.15)), stab=(V3(.23, .02, -.17), V3(.235, 1.05, -.16), .009), arml=(V3(-.18, .61, .02), V3(-.15, .47, -.08))),
    'heil_h': H(8, -1, kopf='schleier', mantel=1, armr=(V3(.17, .62, -.03), V3(.15, .80, -.17)), arml=(V3(-.18, .60, .0), V3(-.22, .47, -.10)), dreh=.1),
    'engel': H(9, 1, kopf='locken', mantel=1, armr=(V3(.19, .68, -.02), V3(.24, .90, -.10)), fluegel=True, schritt=.10, dreh=.15),
    'sitz_l': Sitzend(11, 1),
    'sitz_r': Sitzend(12, -1),
    'panther_a': Panther(.4, -1),
    'panther_b': Panther(2.2, 1),
    'bacchus': H(21, 1, kopf='locken', mantel=-1, armr=(V3(.21, .74, -.02), V3(.29, .93, -.06)), arml=(V3(-.19, .64, -.05), V3(-.12, .62, -.20)), stab=(V3(.31, .40, -.10), V3(.285, 1.12, -.05), .012), schritt=.12, dreh=.2),
    'ariadne': H(22, -1, kopf='locken', mantel=1, armr=(V3(.18, .66, .0), V3(.12, .72, -.16)), arml=(V3(-.22, .76, .02), V3(-.33, .88, .0)), schritt=.10, dreh=-.25),
    'greif': Greif(.5),
    'bueste': Bueste(3),
    'putto_a': Putto(1, 1),
    'putto_b': Putto(2, -1, (.22, .74, -.12), (-.13, .60, -.20)),
    'vase': Vase(),
    'held': Held(),
    'adler': Adler(),
    'wappen': Kartusche(True),
    'kartusche': Kartusche(False),
    'maske': Maske(),
}
