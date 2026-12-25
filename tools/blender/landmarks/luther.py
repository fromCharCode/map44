"""Martin-Luther-Denkmal auf dem Neumarkt: Figur von Ernst Rietschel, Sockel aus dunklem Syenit auf grauem Granit, 1885.

Grundriss und Lage nach dem amtlichen Luftbild (Bodenplatte 7,8 m, Stufe 5,65 m, Granitfuß 2,5 m, um 45 Grad zu den Himmelsrichtungen
gedreht), Höhen und Haltung nach Fotos von vorn, von der Seite und von der Kuppel der Frauenkirche. Vorn = -z, Maße in Metern.
"""
import math

import numpy as np

import figuren
import lmlib
import reiter
from figuren import V3, ell, kapsel, kasten, rot_x, rot_y, rot_z, smax, smin
from figuren_fein import falte, glatt, hand, straehne
from figuren_fein import kopf as gesicht
from lmlib import *

INFO = {"file": "luther.glb", "zelle": 60.0, "teilhoehe": 60.0, "ao_weite": 1.6,
        "notes": "Martin-Luther-Denkmal: Bronzefigur im Talar mit Bibel, Syenitsockel mit vergoldeter Inschrift und Bronzekranz, Stufen aus Granit."}
Y0 = .12                                                   # Oberkante der Bodenplatte
YS = 3.84                                                  # Standfläche der Figur auf der Bronzeplinthe


def linie(x, P, weich=.07):
    """Kennlinie aus Stützpunkten, Knicke über sieben Zentimeter gemittelt, sonst zeichnen sie sich als waagerechte Kanten ab"""
    a, b = [q[0] for q in P], [q[1] for q in P]
    return sum(np.interp(x + weich * e, a, b) for e in (-1, -.5, 0, .5, 1)) / 5


class Gewand:
    """Luther ohne Kopf: rechter Fuß vor, die rechte Faust auf der Bibel, die der linke Unterarm trägt. Schaube mit breitem Kragen und
    weiten hängenden Ärmeln, darunter der Talar mit senkrechten Falten. Höhe mit Kopf 3,15 m"""
    CX = [(0, .10), (.5, .09), (1.0, .06), (1.5, .03), (1.9, .01), (2.3, 0), (2.62, -.03)]
    RX = [(0, .645), (.5, .605), (1.0, .540), (1.5, .480), (1.9, .455), (2.2, .455), (2.42, .430), (2.55, .30), (2.66, .17)]
    RZ = [(0, .48), (.5, .450), (1.0, .405), (1.5, .360), (1.9, .335), (2.2, .315), (2.42, .285), (2.55, .22), (2.66, .16)]
    ARM = {1: (V3(.36, 2.42, .02), V3(.47, 1.90, -.12), V3(-.17, 2.09, -.50)), -1: (V3(-.40, 2.40, .03), V3(-.60, 1.90, -.10), V3(-.44, 1.95, -.52))}

    def __init__(self):
        self.lo, self.hi = V3(-1.02, -.02, -.98), V3(1.0, 2.80, .66)
        a = V3(-.88, .40, -.20)
        self.a = a / np.linalg.norm(a)                     # Längsachse der Bibel, steigt zu seiner linken Hand hin an
        n = V3(.30, .88, -.36)
        n = n - self.a * (n @ self.a)
        self.n = n / np.linalg.norm(n)                     # Deckel
        self.b = np.cross(self.n, self.a)                  # vom Rücken zum Schnitt
        if self.b[2] < 0:
            self.b = -self.b
        self.m = V3(-.50, 2.07, -.60)

    def bibel(self, p):
        q = p - self.m
        u, v, w = q @ self.a, q @ self.b, q @ self.n
        L = np.stack([u, v, w], 1)
        d = kasten(L, V3(0, .012, 0), (.272, .190, .050), .004)
        for s in (-1, 1):
            d = np.minimum(d, kasten(L, V3(0, .006, s * .060), (.292, .206, .010), .004))
        r = np.maximum(np.hypot(np.maximum(0, -(v + .165)) * 1.0, w) - .070, np.maximum(np.abs(u) - .290, v + .150))
        d = smin(d, r, .006)
        for k in (-.20, -.07, .07, .20):                   # Bünde auf dem Rücken
            d = smin(d, np.maximum(np.hypot(np.maximum(0, -(v + .165)), w) - .085, np.maximum(np.abs(u - k) - .014, v + .150)), .006)
        return d

    def aermel(self, p, s):
        sh, el, ha = self.ARM[s]
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        d = smin(kapsel(p, sh, el, .185, .205), kapsel(p, el, el + (ha - el) * .80, .200, .140), .06)
        # unter dem Unterarm hängt der weite Ärmel als Tasche herab
        e = np.array([ha[0] - el[0], ha[2] - el[2]])
        lang = float(np.linalg.norm(e))
        e = e / lang
        t = ((x - el[0]) * e[0] + (z - el[2]) * e[1]) / lang
        w = (x - el[0]) * -e[1] + (z - el[2]) * e[0]
        yo = el[1] + (ha[1] - el[1]) * np.clip(t, 0, 1)
        kurve = ([(-.30, .04), (-.10, .16), (.20, .32), (.50, .49), (.74, .56), (.92, .42), (1.04, .16)] if s > 0 else [(-.50, .05), (-.25, .40), (.10, .68), (.45, .76), (.72, .66), (.95, .34), (1.1, .10)])
        tief = linie(t, kurve)
        dick = .125 - .040 * np.clip((yo - y) / .6, 0, 1)
        tasche = smax(smax(np.abs(w) - dick, (yo - tief) - y, .05), y - yo, .05)
        tasche = smax(tasche, ((-.26 if s > 0 else -.42) - t) * lang, .06)
        # Zugfalten laufen in Bögen von der Schulter zum Handgelenk
        o = sh + V3(-s * .26, .20, -.12)
        r = np.linalg.norm((p - o) * V3(1, 1, .7), axis=1)
        zug = np.clip((y - (yo - tief)) / .25, .25, 1)
        zug = (.0215 * falte(r * 41 + 3.0 * np.sin(x * 5 + s)) + .008 * falte(r * 88 + 5 * np.sin(y * 6))) * zug
        # vorn offen: Die Höhlung folgt der glatten Hülle ohne Falten, sonst würde die Wand an steilen Falten dünner als eine Netzzelle
        innen = linie(np.minimum(t, .78 if s > 0 else .62), kurve) - .050
        hohl = np.maximum(np.maximum(np.abs(w) - dick + .056, (yo - innen) - y), np.maximum((.45 - t) * lang, y - yo + .15))
        tasche = tasche - zug
        d = smin(d - zug, smax(tasche, (t - 1.02) * lang, .005), .07)
        d = smax(d, -hohl, .005)
        # Öffnung am Handgelenk
        v = (ha - el) / np.linalg.norm(ha - el)
        return smax(d, -kapsel(p, ha - v * .13 + V3(0, -.04, 0), ha + v * .3 + V3(0, -.10, 0), .085, .13), .018)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        cx, rx, rz = linie(y, self.CX), linie(y, self.RX), linie(y, self.RZ)
        q = x - cx
        th = np.arctan2(q / rx, -z / rz)
        rr = (np.abs(q / rx) ** 2.3 + np.abs(z / rz) ** 2.3) ** (1 / 2.3)
        k = (rr - 1) * np.minimum(rx, rz) * .92
        # rechtes Bein vorgestellt, das Knie drückt den Stoff nach vorn
        hue, kn, fu = V3(.19, 1.45, -.06), V3(.25, .86, -.33), V3(.35, .16, -.35)
        k = smin(k, smin(kapsel(p, hue, kn, .20, .165), kapsel(p, kn, fu, .165, .150), .06), .16)
        hint = glatt(-.10, .12, z)
        ruecken = .030 * falte(15 * th + .7 * np.sin(y * 2.2)) + .012 * falte(33 * th + 1.5 * np.sin(y * 3))
        # vorn ziehen die Falten von der Hand unter der Bibel schräg zum rechten Fuß
        fx, fy = x + .34, 1.98 - y
        phi = np.arctan2(fx, np.maximum(fy, .05))
        vorn = (.030 * falte(phi * 19 + .9 * np.sin(y * 3.1)) + .007 * falte(phi * 43 + 1.6 * np.sin(y * 5))) * np.clip((1.95 - y) / .5, 0, 1) * np.clip(1.1 - .85 * np.exp(-((x - .27) ** 2 / .045 + (y - .80) ** 2 / .16)), .22, 1)
        brust = .013 * falte((x * .8 + y) * 34 + 1.5 * np.sin(y * 7)) * np.clip((y - 1.85) / .2, 0, 1) * np.clip((2.45 - y) / .15, 0, 1)
        glattk = k
        k = k - (ruecken * hint + (vorn + brust) * (1 - hint)) * np.clip((2.62 - y) / .12, 0, 1)
        # Saum: vorn von seiner rechten Ferse schräg zum linken Knie hinauf, hinten fast am Boden
        saum = linie(x, [(-.60, .54), (-.40, .47), (-.10, .33), (.20, .24), (.70, .20)]) * (1 - hint) + .07 * hint
        saum = saum + .022 * np.sin(th * 11 + 1)
        d = smax(k, saum - y, .018)
        d = smax(d, -np.maximum(k + .045, y - saum - .10), .008)
        # Talar darunter: gerade Röhrenfalten bis zum Boden
        rt = np.hypot((x + .06) / .50, (z + .02) / .37)
        tw = np.arctan2((x + .06) / .50, -(z + .02) / .37)
        tal = (rt - 1) * .38 - .030 * falte(19 * tw + .5 * np.sin(y * 5)) - .010 * falte(43 * tw)
        # über dem Saum steckt er zweieinhalb Zentimeter in der Schaube. Ein Spalt schmaler als eine Netzzelle gäbe Löcher
        tal = smax(tal, .025 - y, .02)
        tal = np.maximum(tal, k + .020 - 4 * np.maximum(0, saum - .03 - y))
        tal = smax(tal, -kapsel(p, V3(.30, .02, -.27), V3(.44, .10, -.55), .15, .20), .03)
        d = np.minimum(d, tal)
        # Schuhe mit Sohle und Lasche
        for a, b, r0, r1 in ((V3(.31, .085, -.30), V3(.46, .062, -.60), .094, .068), (V3(-.16, .085, -.28), V3(-.22, .058, -.50), .090, .064)):
            sc = smin(kapsel(p, a, b, r0, r1), kapsel(p, a, a + V3(-.02, .20, .03), .088, .082), .04)
            e = (b - a) * V3(1, 0, 1)
            e = e / np.linalg.norm(e)
            u, w = (p - a) @ e, (p - a) @ np.array([-e[2], 0, e[0]])
            sc = sc + .006 * (np.abs(np.abs(w) - .030) < .006) * (u > .02) * (u < .18)
            so = np.maximum(np.maximum(np.hypot(np.maximum(0, np.maximum(-u - .02, u - .36 * np.linalg.norm(b - a) / .43)), w) - .092, y - .030), -y)
            d = np.minimum(d, smin(smax(sc, .004 - y, .01), so, .008))
        # Brust und Schultern unter dem Kragen
        d = smin(d, kapsel(p, V3(-.33, 2.42, .03), V3(.30, 2.44, .02), .165, .165), .06)
        kern = smin(glattk, kapsel(p, V3(-.33, 2.42, .03), V3(.30, 2.44, .02), .165, .165), .06)
        for s in (1, -1):
            d = smin(d, self.aermel(p, s), .035)          # der Guss füllt die Winkel zwischen Ärmel und Körper
        # Kragen: vom Nacken über beide Schultern, die Aufschläge laufen vor der Brust unter die Bibel
        for A, B, b0, b1 in ((V3(.205, 2.70, 0), V3(-.17, 2.10, 0), .085, .150), (V3(-.255, 2.70, 0), V3(-.36, 2.16, 0), .080, .125)):
            e = B - A
            t = np.clip(((x - A[0]) * e[0] + (y - A[1]) * e[1]) / (e[0] ** 2 + e[1] ** 2), 0, 1)
            band = np.hypot(x - A[0] - t * e[0], y - A[1] - t * e[1]) - (b0 + (b1 - b0) * t)
            rand = .004 * np.clip(1 - np.abs(band + .016) / .008, 0, 1)
            d = np.minimum(d, smax(smax(kern - .046 - .012 * t - rand, band, .010), z - .04, .02))
        w = np.hypot(np.hypot((x + .025) / 1.10, (z - .045) / .95) - .185, (y - 2.655 - .10 * z) / 1.5) - .046
        d = smin(d, smax(w, -z - .10, .04), .025)
        # Hals mit dem stehenden Kragen des Untergewands
        d = smin(d, kapsel(p, V3(-.02, 2.40, .01), V3(-.03, 2.78, -.02), .160, .112), .03)
        e = np.arctan2(x + .028, -(z + .015))
        umschlag = np.maximum(np.hypot(x + .028, z + .010) - .150 - .55 * np.clip(2.690 - y - .25 * z, 0, .06), np.abs(y - 2.672 + .25 * z + .05 * np.clip(.5 - np.abs(e), 0, 1)) - .030)
        d = np.minimum(d, np.maximum(umschlag, .012 - np.abs(x + .028) - .35 * np.clip(2.690 - y - .25 * z, 0, 1) - 9 * (z > 0)))
        # Bibel und Hände
        d = smin(d, self.bibel(p), .012)
        g = 3.35
        for s in (1, -1):
            sh, el, ha = self.ARM[s]
            d = smin(d, kapsel(p, el + (ha - el) * .6, ha, .082, .062), .02)
        f = self.m + self.n * .132 + self.a * -.135 + self.b * -.02
        d = np.minimum(d, hand(p / g, (f + V3(.13, -.005, .035)) / g, V3(-.90, .10, -.32), self.n, 1, .74) * g)
        d = smin(d, kapsel(p, self.ARM[1][2], f + V3(.13, -.005, .035), .064, .052), .02)
        h = self.m - self.n * .105 - self.a * .03 - self.b * .02
        d = np.minimum(d, hand(p / g, h / g, V3(.55, .05, -.80), -self.n, -1, -.25) * g)
        d = smin(d, kapsel(p, self.ARM[-1][2], h, .066, .054), .02)
        return d


class Kopf:
    """breites Gesicht mit kräftigem Kinn, Locken bis auf die Ohren und in die Stirn, der Blick geht nach oben"""

    def __init__(self):
        self.c, self.s = V3(-.03, 2.905, -.045), 3.10
        self.lo, self.hi = self.c + V3(-.27, -.36, -.30), self.c + V3(.27, .30, .30)

    def __call__(self, p):
        h = rot_y(rot_x(p - self.c, -.24), -.10) / self.s
        m = np.stack([np.abs(h[:, 0]), h[:, 1], h[:, 2]], 1)
        d = gesicht(h, 'johann', 2.1)
        d = smin(d, ell(m, V3(.0245, -.036, -.024), V3(.0180, .0215, .0220)), .012)          # Wangen und Kinnlade
        d = smin(d, ell(h, V3(0, -.062, -.024), V3(.021, .012, .022)), .010)              # Unterkinn
        d = smin(d, kapsel(m, V3(.001, -.0275, -.0585), V3(.0140, -.0302, -.0520), .0024, .0012), .003)       # Lippen
        d = smin(d, kapsel(m, V3(0, -.0365, -.0570), V3(.0110, -.0350, -.0520), .0030, .0016), .003)
        d = smin(d, ell(h, V3(0, -.0530, -.0450), V3(.0125, .0085, .0110)), .008)                               # Kinn
        d = smax(d, -kapsel(m, V3(0, -.0315, -.0625), V3(.0175, -.0328, -.0535), .0017), .0015)
        d = smax(d, -kapsel(m, V3(.0092, -.0150, -.0635), V3(.0215, -.0330, -.0530), .0014), .003)             # Falten von der Nase zum Mund
        d = smax(d, -(np.hypot(m[:, 0] - .0178, m[:, 1] - .0016) - .0024 + 9 * (h[:, 2] > -.044)), .001)         # gebohrte Augensterne
        rg = np.random.default_rng(1483)
        # welliges Haar, das über den Ohren breiter wird, dazu einzelne Locken in Stirn und Nacken
        w = np.arctan2(h[:, 0], -(h[:, 2] - .010))
        welle = falte(9 * w + 150 * h[:, 1] + 2.2 * np.sin(h[:, 1] * 95 + 3 * w)) * .0030 + falte(21 * w - 210 * h[:, 1]) * .0013
        welle = welle * np.clip(np.hypot(h[:, 0], h[:, 2] - .010) / .030 - .2, 0, 1)                             # am Wirbel laufen die Strähnen aus
        haar = smin(ell(h, V3(0, .022, .013), V3(.0580, .0610, .0660)), ell(m, V3(.046, -.004, .014), V3(.0185, .034, .034)), .016) - welle
        haar = smax(haar, -(h[:, 2] + .030 + np.clip(.044 - h[:, 1], -.03, .06) * .62), .008)
        d = smin(d, smax(haar, -(h[:, 1] + .040), .010), .004)
        for i, (w0, y0, r0) in enumerate(((-.62, .044, .0135), (-.36, .055, .0145), (-.08, .058, .0155), (.20, .056, .0140), (.46, .050, .0135), (.72, .040, .0125), (-.88, .030, .0120), (.95, .026, .0120),
                                          (1.25, -.026, .0125), (-1.25, -.026, .0125), (1.65, -.034, .0135), (-1.65, -.034, .0135), (2.1, -.038, .0135), (-2.1, -.038, .0135), (2.6, -.040, .0135), (-2.6, -.040, .0135))):
            c = V3(.0545 * math.sin(w0), y0, .010 - .0575 * math.cos(w0))
            e = h - c
            u = np.arctan2(e[:, 1], e[:, 0] * math.cos(w0) + e[:, 2] * math.sin(w0))
            f = np.linalg.norm(e * V3(1, .85, 1), axis=1) - r0 - float(rg.uniform(-.001, .001))
            d = smin(d, f - .0022 * falte(u + 620 * np.linalg.norm(e, axis=1) + i), .009)
        d = smin(d, kapsel(h, V3(0, -.03, .010), V3(0, -.105, .014), .036, .038), .008)
        return d * self.s


reiter.NETZE['luther'] = [(Gewand(), .0105, 52000), (Kopf(), .0048, 22000)]


def quadrat(a, c=0.0):
    """Umriss, mit c > 0 sind die Ecken abgeschrägt"""
    if c:
        return [(-a + c, a), (a - c, a), (a, a - c), (a, -a + c), (a - c, -a), (-a + c, -a), (-a, -a + c), (-a, a - c)]
    return [(-a, a), (a, a), (a, -a), (-a, -a)]


class Kranz:
    """Kranz aus gefüllten Rosen und Lorbeerblättern, Mitte im Ursprung, lehnt nach hinten"""
    R, r = .272, .088

    def __init__(self):
        self.lo, self.hi = V3(-.42, -.42, -.21), V3(.42, .42, .12)
        rg = np.random.default_rng(1885)
        self.rosen, self.blatt = [], []
        for i in range(17):                                # zwei Reihen Rosen: Rücken des Wulstes und innen
            for reihe, (rad, vor, gr) in enumerate(((.305, .050, .066), (.222, .058, .054))):
                a = 2 * math.pi * (i + .5 * reihe) / 17 + float(rg.uniform(-.07, .07))
                if reihe and i % 3 == 2:
                    continue
                self.rosen.append((V3(rad * math.sin(a), rad * math.cos(a), -vor - float(rg.uniform(0, .018))), gr * float(rg.uniform(.86, 1.10)), float(rg.uniform(0, 6.3)), V3(.45 * math.sin(a), .45 * math.cos(a), -1.0)))
        for i in range(44):                                # Blätter schauen außen und innen zwischen den Rosen hervor
            a = 2 * math.pi * i / 44 + float(rg.uniform(-.06, .06))
            aus = i % 3 != 0
            rad = .352 if aus else .178
            w = a + (float(rg.uniform(.35, .85)) if aus else math.pi - .6)
            self.blatt.append((V3(rad * math.sin(a), rad * math.cos(a), -.045 - float(rg.uniform(0, .05))), V3(math.sin(w), math.cos(w), -.35), float(rg.uniform(.050, .066))))

    def __call__(self, p):
        q = np.hypot(p[:, 0], p[:, 1])
        d = np.hypot(q - self.R, p[:, 2] + .015) - .062
        for c, gr, dreh, n in self.rosen:
            e = p - c
            nah = np.abs(e).max(1) < gr * 1.7
            if not nah.any():
                continue
            e = e[nah]
            n = n / np.linalg.norm(n)
            u = np.cross(n, V3(0, 1, .2))
            u /= np.linalg.norm(u)
            v = np.cross(n, u)
            h, x, y = e @ n, e @ u, e @ v
            s, w = np.hypot(x, y), np.arctan2(y, x) + dreh
            # Blütenblätter als Spirale, die Ränder in fünf Bögen ausgezogen
            f = np.sqrt((s / (1 + .07 * np.cos(5 * w))) ** 2 + (h * 1.12) ** 2) - gr
            spirale = np.sin(s / gr * 15.5 + w - .4 * np.cos(5 * w))
            f = f + gr * .115 * (1 - np.clip(spirale * 1.6 + .5, 0, 1)) * np.clip(h / gr * 2 + .35, 0, 1)
            m = d[nah]
            d[nah] = smin(m, f, .008)
        for c, n, l in self.blatt:
            e = p - c
            nah = np.abs(e).max(1) < l * 1.6
            if not nah.any():
                continue
            e = e[nah]
            n = n / np.linalg.norm(n)
            q = np.cross(n, V3(0, 0, 1))
            q /= np.linalg.norm(q)
            o = np.cross(q, n)
            u, v, w = e @ n, e @ q, e @ o
            br = l * .40 * np.sqrt(np.clip(1 - (u / l) ** 2, 0, 1)) * (1 - .25 * u / l)
            f = np.maximum(np.hypot(np.maximum(0, np.abs(v) - br), np.maximum(0, np.abs(u) - l)) - .002, np.abs(w - 2.2 * v * v / l + .10 * u * u / l) - .0100 + .0025 * (np.abs(v) < .003))           # Blätter vier Netzzellen dick, dünnere bekämen Löcher
            d[nah] = smin(d[nah], f * .8, .010)
        return d


reiter.NETZE['luther_kranz'] = [(Kranz(), .0052, 30000)]


def kranz(g):
    """Bronzekranz mit Schleife, lehnt vorn am Sockelfuß; die Bandenden liegen auf dem Granit"""
    M, K = 'BronzeDunkel', dict(age=.5, ash=0)
    if lmlib.FLACH:
        return
    y, z0 = YK + .372, -1.010
    reiter.standbild(g, 'luther_kranz', (0, y, z0), M, .5)
    if lmlib.GROB:
        return
    w = Wand([(-1.4, z0), (1.4, z0)][::-1])
    m = w.L / 2

    def band(P, br, wolb=.006):
        """gewölbtes Band mit Umschlag an den Rändern, die Breite liegt quer zur Laufrichtung"""
        P = np.array(P, float)
        t = np.gradient(P, axis=0)
        t /= np.maximum(1e-9, np.linalg.norm(t, axis=1))[:, None]
        br = np.broadcast_to(br, (len(P),))[:, None]
        q = np.stack([-t[:, 1], t[:, 0], 0 * t[:, 0]], 1)
        steil = np.linalg.norm(q, axis=1, keepdims=True)
        q = np.where(steil > .15, q / np.maximum(steil, 1e-9), np.array([[0, 1.0, 0]]))
        n = np.cross(t, q)
        n *= np.where(n[:, 2:3] < 0, -1, 1)
        E = np.array([-1, -.86, -.4, 0, .4, .86, 1])
        W = np.array([0, 1, .25, -.2, .25, 1, 0]) * wolb
        for seite in (1, -1):
            Q = P[:, None] + q[:, None] * (br * E)[:, :, None] + n[:, None] * (W[None, :, None] + .0035 * seite)
            nn = np.repeat(n[:, None] * seite, 7, 1)
            V, N = w.map(m + Q[..., 0], Q[..., 1], Q[..., 2], nn)
            g.grid(M, V, N, np.stack([Q[..., 0], Q[..., 1]], -1), **K)

    for sx in (-1, 1):
        u = np.linspace(0, 1, 33)
        si, co, pi = np.sin, np.cos, math.pi
        # Schleife oben, zwei Bänder in der Mitte herab
        band(np.stack([sx * (.02 + .150 * si(pi * u) ** .8), y + .335 - .052 * si(2 * pi * u), .115 + .055 * si(pi * u)], 1), .036 + .012 * si(pi * u))
        band(np.stack([sx * (.015 + .075 * u + .012 * si(u * 8)), y + .325 - .40 * u, .125 + .012 * si(u * 11 + sx)], 1), .034 + .008 * u)
        # breite Schriftbänder quer über den unteren Wulst, die Enden wellig nach außen auf den Granit
        band(np.stack([sx * (.115 + .285 * u), y - .100 - .075 * u + .018 * si(u * 5), .085 + .085 * si(pi * u)], 1), .058)
        band(np.stack([sx * (.30 + .42 * u), YK + .064 + .026 * si(u * 17), .110 + .060 * u + .030 * co(u * 17)], 1), .046 - .006 * u)
    g.lathe(M, (0, z0 - .150), [(0, y + .295), (.036, y + .310), (.044, y + .335), (.034, y + .362), (0, y + .374)], 12, **K)


YK = Y0 + .46 + .70                                       # Oberkante Granitfuß, dort beginnt der Syenit


def bau():
    g = Geo()
    G, D = 'Granit', 'Syenit'
    k = dict(age=.35, ash=1)
    glatt_ = dict(age=.25, ash=0)
    # Bodenplatte fast bündig im Pflaster, Kante leicht gebrochen
    g.sweep(G, quadrat(3.90), [(0, -.5), (0, Y0 - .012), (-.012, Y0)], closed=True, **k)
    g.poly(G, [(x, Y0, z) for x, z in quadrat(3.888)], n=(0, 1, 0), **k)
    g.kol(quadrat(3.90), -.5, Y0)
    # breite Stufe mit rundem Wulst, die Oberseite steigt als flaches Zeltdach zum Fuß an
    y = Y0
    g.sweep(G, quadrat(2.80), [(-.05, y), (-.05, y + .13), (-.03, y + .15), (0, y + .18), (.022, y + .225), (.022, y + .27), (.004, y + .31), (-.04, y + .335)], closed=True, **k)
    g.sweep(G, quadrat(2.76), [(0, y + .335), (-1.45, y + .46)], closed=True, smooth=False, **k)
    g.kol(quadrat(2.80), y, y + .34)
    g.band(quadrat(2.76), y + .335, quadrat(1.31), y + .46)
    # Granitfuß: unten glatte Schicht, darüber Wulst und Kehle
    y = Y0 + .44
    g.sweep(G, quadrat(1.25, .20), [(0, y - .02), (0, y + .26), (-.012, y + .275), (.006, y + .29), (.012, y + .33), (-.010, y + .375), (-.055, y + .42), (-.120, y + .48), (-.170, y + .54), (-.195, y + .60),
                               (-.200, y + .625), (-.180, y + .635), (-.180, y + .71), (-.190, y + .72), (-.40, y + .72)], closed=True, **k)
    g.kol(quadrat(1.22, .20), y - .05, y + .72)
    # Syenit
    y = YK
    g.sweep(D, quadrat(.935), [(0, y), (0, y + .30), (-.012, y + .315), (-.045, y + .335), (-.050, y + .37), (-.085, y + .43), (-.125, y + .52), (-.145, y + .61), (-.147, y + .64), (-.125, y + .655), (-.105, y + .70), (-.105, y + .74),
                               (-.128, y + .785), (-.165, y + .805), (-.215, y + .815), (-.232, y + .84), (-.252, y + .90), (-.270, y + 1.00), (-.375, y + 1.98)], closed=True, **glatt_)
    g.sweep(D, quadrat(.56), [(0, y + 1.98), (.022, y + 1.985), (.022, y + 2.07), (.040, y + 2.085), (.085, y + 2.13), (.105, y + 2.185), (.095, y + 2.235), (.070, y + 2.255), (.085, y + 2.27), (.085, y + 2.40), (.070, y + 2.42), (-.60, y + 2.43)], closed=True, **glatt_)
    g.kol(quadrat(.93), y - .05, y + .8)
    g.kol(quadrat(.67), y + .8, YS)
    # Bronzeplinthe
    g.sweep('BronzeDunkel', quadrat(.565), [(0, y + 2.42), (0, YS - .008), (-.008, YS)], closed=True, age=.4, ash=0)
    g.poly('BronzeDunkel', [(x, YS, z) for x, z in quadrat(.557)], n=(0, 1, 0), age=.4, ash=0)
    kranz(g)
    reiter.standbild(g, 'luther', (0, YS, 0), 'BronzeDunkel', .45)
    # Inschrift auf der geneigten Vorderseite; die Wand liegt in Höhe der Buchstaben auf der Fläche
    v = y + 1.62
    t = .935 - .270 - (.375 - .270) * (v + .055 - y - 1.0) / .98
    w = Wand([(-.8, -t), (.8, -t)][::-1])
    reiter.schrift(g, [('MARTIN LUTHER', w, w.L / 2, v, .0, .118, 'Gold', None, .92)])
    return g


def strahler():
    return reiter.spots(6.0, .4, 700.0) + reiter.spots(9.0, 6.0, 350.0)
