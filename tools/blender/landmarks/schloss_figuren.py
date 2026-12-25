"""Figuren des Georgenbaus: Herzog Georg zu Pferd (Christian Behrens, 1901), Krieger am Mittelbogen, Hermen am
Mittelfenster, Wappengruppe mit zwei Löwen,
Hellebardiere auf dem Giebel. Trägt sich in figuren.FIGUREN ein; gebaut wird wie dort aus weich verschmolzenen Körpern.
"""
import math

import numpy as np

import figuren
from figuren import V3, ell, grat, kapsel, kasten, maske, rot_x, rot_y, rot_z, smax, smin
from figuren_fein import falte, glatt, hand, kopf, straehne
from reiter import Ross, kette

GEORG = dict(
    kruppe=(0, 1.80, .92), bauch=(0, 1.76, .0), brust=(0, 1.90, -.92),
    hals=[(0, 2.14, -1.00), (0, 2.76, -1.32), (0, 3.06, -1.72)], ganasche=(0, 2.80, -1.84), maul=(0, 2.31, -1.97), ohr=(0, 3.42, -1.71),
    vl=[(-.23, 1.62, -1.00), (-.22, .98, -1.10), (-.22, .30, -1.05), (-.22, .08, -1.15)],
    vr=[(.23, 1.66, -1.06), (.23, 1.32, -1.60), (.23, .78, -1.48), (.23, .58, -1.38)],
    hl=[(-.22, 1.70, .90), (-.28, 1.30, .50), (-.27, .80, .84), (-.27, .26, .50), (-.27, .08, .34)],
    hr=[(.22, 1.72, .98), (.28, 1.34, .80), (.27, .88, 1.38), (.27, .27, 1.34), (.27, .08, 1.22)],
    schweif=[(0, 2.02, 1.38), (0, 1.86, 1.66), (0, 1.20, 1.76), (0, .60, 1.64), (0, .30, 1.70)],
    decke=(0, 2.2, .25),
    reiter=dict(art='harnisch', huefte=(0, 2.40, .02), brust=(0, 3.06, .02), nacken=(0, 3.44, .0), kopf=(0, 3.72, -.05),
                ell_l=(-.54, 2.84, .10), hand_l=(-.16, 2.66, -.46), ell_r=(.52, 2.98, -.26), hand_r=(.24, 3.26, -.60),
                knie=(.52, 2.08, -.42), ferse=(.56, 1.38, -.22), spitze=(.60, 1.27, -.54)))


class Georg(Ross):
    """Herzog Georg der Bärtige im Harnisch, Streitkolben in der Rechten; das Pferd im Schritt mit langer Prunkdecke"""

    nz, tris = 230, 26000

    def __init__(self):
        super().__init__(GEORG, (-.80, -.01, -2.24), (.80, 4.02, 2.04))

    def zeug(self, p, d):
        P = {k: V3(*v) for k, v in self.J['reiter'].items() if not isinstance(v, str)}
        hu, br, ko, h = P['huefte'], P['brust'], P['kopf'], P['hand_r']
        # Kugelbrust mit Mittelgrat, Bauchreifen, Beintaschen
        b = ell(p, br + V3(0, -.02, -.03), V3(.36, .34, .29)) - .012 * np.exp(-(p[:, 0] / .03) ** 2)
        d = smin(d, b, .03)
        for i in range(4):
            y = hu[1] + .10 + .075 * i
            r = np.hypot(p[:, 0] / 1.12, p[:, 2] - hu[2])
            d = smin(d, np.maximum(np.abs(p[:, 1] - y) - .036, r - .315 + .02 * i), .014)
        ta = ell(p, hu + V3(0, -.12, -.02), V3(.47, .27, .44))
        ta = smax(ta, p[:, 1] - hu[1] - .06, .03) + .010 * np.sign(np.sin((p[:, 1] - hu[1]) * 62))
        d = smin(d, ta, .02)
        for sx in (-1, 1):
            # Schulterplatten geschiftet, Ellbogenkacheln, Kniebuckel
            q = br + V3(sx * .41, .12, .02)
            d = smin(d, ell(p, q, V3(.185, .185, .20)) + .010 * np.sign(np.sin((p[:, 1] - q[1]) * 56 + sx * p[:, 0] * 20)), .015)
            el = P['ell_r'] if sx > 0 else P['ell_l']
            d = smin(d, ell(p, el, V3(.115, .115, .115)), .015)
            kn = P['knie'] * V3(sx, 1, 1)
            d = smin(d, ell(p, kn + V3(0, .02, -.05), V3(.135, .135, .125)), .012)
        # Kragen, langer geteilter Bart, Barett mit Krempe
        d = smin(d, ell(p, br + V3(0, .30, .0), V3(.21, .075, .19)), .02)
        lo = .012 * grat(p[:, 0] * 70 + 4 * np.sin(p[:, 1] * 22))
        for sx in (-1, 1):
            d = smin(d, kapsel(p, ko + V3(sx * .035, -.10, -.13), ko + V3(sx * .065, -.36, -.20), .075, .030) - lo, .02)
        d = smin(d, ell(p, ko + V3(0, .150, .0), V3(.205, .045, .200)), .012)
        d = smin(d, ell(p, ko + V3(0, .185, .02), V3(.170, .080, .170)) - .008 * grat(np.arctan2(p[:, 0], p[:, 2] - ko[2]) * 9), .02)
        # Streitkolben mit Schlagblättern
        a, e = h + V3(.03, -.20, .06), h + V3(-.10, .52, -.20)
        t = (e - a) / np.linalg.norm(e - a)
        d = smin(d, kapsel(p, a, e, .026), .010)
        m = p - (e - t * .06)
        l = m @ t
        r = m - l[:, None] * t
        w = np.arctan2(r[:, 0], r[:, 2])
        d = smin(d, np.maximum(np.linalg.norm(r, axis=1) - (.085 + .032 * np.cos(w * 7)) * np.clip(1.25 - np.abs(l) / .13, .3, 1), np.abs(l) - .13), .010)
        # Schwert an der linken Hüfte
        d = smin(d, kapsel(p, hu + V3(-.50, .10, .10), hu + V3(-.60, -.70, .80), .034, .022), .012)
        d = smin(d, kapsel(p, hu + V3(-.60, .13, .02), hu + V3(-.42, .06, .20), .024), .010)
        d = smin(d, kapsel(p, hu + V3(-.50, .10, .10), hu + V3(-.44, .34, -.12), .026), .010)
        return d

    def __call__(self, p):
        a = self.pferd(p)
        # Decke mit gewelltem, gefasstem Saum über Rücken und Kruppe; Brustriemen und Kreuzriemen aufgelegt
        y, z = p[:, 1], p[:, 2]
        saum = 1.60 + .045 * np.abs(np.sin(z * 9.5)) + .10 * np.clip(-z, 0, 1)
        m = np.minimum(np.minimum(1.34 - z, z + .52), y - saum)
        dick = .040 + .022 * (np.abs(m - .07) < .055) + .012 * (np.abs(np.mod(z + .1, .30) - .15) < .020)
        a = np.minimum(a, smax(a - dick, -m, .015))
        b0 = np.abs(y - (1.98 + .22 * np.clip(z + 1.3, -1, 1))) - .065
        a = np.minimum(a, np.maximum(a - .035, np.maximum(b0, z + .42)))
        a = np.minimum(a, np.maximum(a - .055, np.maximum(np.abs(b0 + .065) - .030, np.maximum(z + .42, np.abs(np.mod(z, .19) - .095) - .045))))
        # Wülste des Kriegssattels
        for zz, h in ((-.40, .24), (.42, .26)):
            a = smin(a, kasten(p, V3(0, 2.20, zz), (.30, h, .035), .03), .03)
        b = self.zeug(p, self.mensch(p))
        return smin(a, b, .030)


def arm(p, sh, el, ha, ri, ru, sx, griff, d, k=1.0):
    """kräftiger Arm mit Deltamuskel, Beuger und Unterarm bis zur Hand; k = Stärke"""
    d = smin(d, ell(p, sh + (el - sh) * .10, V3(.058, .056, .056) * k), .030)
    d = smin(d, kapsel(p, sh, el, .046 * k, .034 * k), .022)
    d = smin(d, ell(p, sh + (el - sh) * .55 + V3(0, .006, -.012), V3(.041, .046, .040) * k), .022)
    d = smin(d, kapsel(p, el, el + (ha - el) * .45, .036 * k, .036 * k), .012)
    d = smin(d, kapsel(p, el + (ha - el) * .40, ha, .035 * k, .021 * k), .014)
    return smin(d, hand(p / 1.22, ha / 1.22, ri, ru, sx, griff) * 1.22, .006)


def gesicht(p, c, dreh, ph, bart, gr=1.12):
    """bärtiges Kriegergesicht; dreh = Neigung um x, y, z, bart = Länge -> Abstand, Punkte im Kopfraum"""
    h = rot_y(rot_x(rot_z(p - c, dreh[2]), dreh[0]), dreh[1]) / gr
    k = kopf(h, 'sophokles', ph)
    l = straehne(h[:, 0] * 230 + 6 * np.sin(h[:, 1] * 52 + ph) + h[:, 2] * 60)
    b = smin(kapsel(h, V3(-.015, -.052, -.044), V3(-.024, -.052 - bart, -.050), .030, .013), kapsel(h, V3(.015, -.052, -.044), V3(.020, -.060 - bart, -.046), .030, .012), .014) - .0055 * l
    k = smin(k, b, .008)
    # schwere Brauen
    m = np.stack([np.abs(h[:, 0]), h[:, 1], h[:, 2]], 1)
    k = smin(k, kapsel(m, V3(.006, .017, -.058), V3(.034, .015, -.045), .0075, .0055), .005)
    return k * gr, h


class Recke:
    """Krieger am Mittelbogen, trägt mit Nacken und Schultern die Balkonkonsole. art l: Lederwams und Kapuzenhelm, der linke Arm
    hält das Schriftband über dem Bogen, der rechte stützt sich ab. art r: Schienenpanzer, Drachenhelm, langer Bart, linke Hand in
    der Hüfte, die rechte rafft den Umhang. Beide setzen einen Fuß auf erbeutete Rüstungen. Höhe 1 mit Beutestücken, nach Fotos"""

    # 4,45 m hoch auf Augenhöhe: doppelte Dreiecke und vierfache Karte in der Nahstufe
    nz, tris, nah, feld = 260, 20000, 16000, 1024

    def __init__(self, art):
        self.art = art
        self.lo, self.hi = (V3(-.42, -.012, -.27), V3(.23, 1.03, .16)) if art == 'l' else (V3(-.29, -.012, -.27), V3(.32, 1.05, .16))

    def beute(self, p, d, s):
        """Rüstungshaufen unter dem Spielbein: großer Schaller mit Busch, Schulterplatte, Schildrand"""
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        h = rot_z(p - V3(-.005 * s, .115, -.115), .22 * s)
        e = ell(h, V3(0, 0, 0), V3(.112, .082, .098))
        e = smax(e, -ell(h, V3(-.030 * s, -.030, -.085), V3(.066, .040, .060)), .006)                         # Sehöffnung
        e = np.minimum(e, np.maximum(np.abs(ell(h, V3(0, 0, 0), V3(.120, .088, .104))) - .004, np.abs(h[:, 1] + .020 + .25 * h[:, 2]) - .007))
        a = np.arctan2(h[:, 1], h[:, 2])
        bu = np.maximum(np.abs(np.hypot(h[:, 1], h[:, 2]) - .105) - .030, np.abs(h[:, 0]) - .022) - .010 * falte(a * 22) - .004 * np.sin(h[:, 0] * 260)
        e = smin(e, np.maximum(bu, -h[:, 1] - .01), .012)
        # Schulterplatten, geschiftet
        q = p - V3(.105 * s, .075, -.085)
        e = smin(e, ell(q, V3(0, 0, 0), V3(.062, .072, .072)) - .006 * np.sign(np.sin(q[:, 1] * 230)), .010)
        q = p - V3(-.115 * s, .070, -.060)
        e = smin(e, ell(q, V3(0, 0, 0), V3(.046, .062, .060)) - .005 * falte(np.arctan2(q[:, 0], q[:, 1]) * 9), .012)
        # Rundschild hinter dem Haufen
        r = np.hypot(x - .055 * s, y - .185)
        e = smin(e, np.maximum(r - .125, np.abs(z + .010 - .35 * r ** 2) - .012) - .006 * (np.abs(r - .108) < .012), .006)
        e = smin(e, kasten(p, V3(0, .008, -.02), (.165, .020, .170), .006) - .004 * np.sin(x * 60) * np.sin(z * 57), .012)
        return smin(d, e, .006)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        l = self.art == 'l'
        s = 1 if l else -1                                       # Seite des Standbeins: außen am Bogen
        ph = .7 if l else 2.9
        # ---- Beine: außen gestrecktes Standbein, innen das Spielbein mit gebeugtem Knie auf der Beute
        hs, ks, fs = V3(s * .058, .545, .000), V3(s * .083, .385, -.040), V3(s * .090, .075, .000)
        hk, kk, fk = V3(-s * .052, .545, -.015), V3(-s * .020, .455, -.165), V3(-s * .030, .245, -.115)
        b = smin(kapsel(p, hs, ks, .066, .046), kapsel(p, ks, fs, .045, .031), .020)
        b = smin(b, ell(p, V3(s * .088, .285, -.002), V3(.047, .075, .048)), .022)
        b = smin(b, ell(p, ks + V3(0, 0, -.026), V3(.032, .034, .026)), .012)
        b = smin(b, ell(p, V3(s * .097, .040, -.035), V3(.034, .028, .068)), .016)
        c = smin(kapsel(p, hk, kk, .068, .050), kapsel(p, kk, fk, .047, .032), .016)
        c = smin(c, ell(p, V3(-s * .026, .350, -.118), V3(.043, .062, .045)), .020)
        c = smin(c, ell(p, fk + V3(0, -.030, -.034), V3(.034, .028, .066)), .014)
        b = np.minimum(b, c)
        # Stiefel mit umgeschlagenem Pelzrand
        for m, q in ((V3(s * .088, .215, -.012), .052), (V3(-s * .027, .330, -.130), .054)):
            v = p - m
            rr = np.hypot(v[:, 0], v[:, 2])
            aa = np.arctan2(v[:, 0], v[:, 2])
            b = smin(b, np.hypot(np.maximum(rr - q * .82, 0), v[:, 1] * .8) - .017 - .006 * falte(aa * 13 + ph) - .003 * np.sin(v[:, 1] * 260), .006)
        d = b
        # ---- Rumpf, unter der Last nach vorn geneigt
        r = smin(ell(p, V3(0, .585, -.012), V3(.092, .080, .074)), ell(p, V3(.004 * s, .745, -.048), V3(.122, .118, .092)), .06)
        r = smin(r, kapsel(p, V3(-.125, .862, -.040), V3(.125, .862, -.040), .055, .055), .05)
        r = smin(r, ell(p, V3(0, .875, .010), V3(.115, .060, .070)), .04)                                      # Nacken und Rücken unter der Last
        a = np.arctan2(x, -(z + .02))
        if l:
            # Lederwams: Knopfleiste, Querfalten zur Taille, zackig ausgeschnittener Kragen
            f = falte(y * 150 + 1.6 * np.sin(a * 2.5 + ph) + 5 * x) * .0045 * glatt(.80, .70, y) + falte(y * 63 + 14 * x + ph) * .0050 * glatt(.72, .60, y)
            r = r - f
            r = smin(r, ell(np.stack([np.abs(x), y, z], 1), V3(.050, .770, -.118), V3(.056, .048, .028)), .018)
            kr = np.maximum(np.abs(ell(p, V3(0, .840, -.040), V3(.140, .100, .110))) - .008, np.maximum(.812 + .022 * np.abs(np.sin(a * 5)) - y, z + .01))
            r = smin(r, kr, .006)
            for i in range(5):
                r = smin(r, np.linalg.norm(p - V3(.006, .775 - .036 * i, -.143 + .012 * i), axis=1) - .0085, .004)
        else:
            # Schienenpanzer: gewölbte Reifen mit Rand, darüber Brustplatten
            t = np.mod(y - .575, .0365) / .0365
            r = r - .0075 * np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)) * (y < .765) * (y > .575) + .004
            m = np.stack([np.abs(x), y, z], 1)
            r = smin(r, ell(m, V3(.060, .795, -.108), V3(.074, .044, .040)), .012)
            r = smin(r, kapsel(m, V3(.014, .590, -.098), V3(.016, .755, -.140), .0060), .004)
        d = smin(d, r, .02)
        # ---- Gürtel, Waffenrock oder Lederstreifen
        gx = (np.hypot(x / .098, (z + .010) / .080) - 1) * .085
        d = smin(d, np.maximum(np.abs(gx) - .012, np.abs(y - .588 + .10 * x * s) - .017) - .003 * (np.abs(np.abs(y - .588 + .10 * x * s) - .013) < .003), .004)
        if l:
            ro = (np.hypot(x / (.102 + .13 * (.585 - y)), (z + .012) / (.088 + .22 * (.585 - y))) - 1) * .095 - falte(a * 15 + 6 * np.sin(y * 22) + ph) * .0085
            d = smin(d, np.maximum(ro, np.maximum(y - .585, .455 + .012 * np.sin(a * 5) - y)), .012)
            # Wehrgehänge mit Schnalle, hängt an der Bogenseite schräg herab
            u, v = V3(-.075, .770, -.120), V3(-.128, .585, -.105)
            t = (v - u) / np.linalg.norm(v - u)
            w = (p - u) @ t
            n = V3(t[1], -t[0], 0)
            q = np.abs((p - u) @ n)
            ba = np.maximum(np.maximum(q - .022, np.abs(z + .112 - .35 * np.abs(x + .1)) - .012), np.maximum(-w, w - .20))
            d = smin(d, ba - .003 * (np.abs(q - .017) < .003), .004)
            sn = np.maximum(np.abs(np.maximum(q - .024, np.abs(w - .150) - .022)) - .006, np.abs(z + .118) - .016)
            d = np.minimum(d, sn)
        else:
            for i in range(9):
                w = -1.75 + 3.5 * i / 8
                u = V3(.100 * math.sin(w), .565, -.012 - .082 * math.cos(w))
                v = V3(.132 * math.sin(w) - .010, .400 + .030 * (i % 2), -.020 - .118 * math.cos(w))
                t = (v - u) / np.linalg.norm(v - u)
                n = V3(math.cos(w), 0, math.sin(w))
                q = p - u
                h = q @ t
                lg = np.linalg.norm(v - u)
                e = q - np.clip(h, 0, lg)[:, None] * t
                st = np.sqrt(np.maximum(np.abs(e @ n) - .012, 0) ** 2 + (e @ np.cross(n, t)) ** 2 + (h - np.clip(h, 0, lg)) ** 2) - .0095
                d = smin(d, st, .004)
        # ---- Umhang hinter dem Körper, über der Schulter gefasst
        cx = s * .055
        br = .125 + .035 * glatt(.85, .55, y)
        um = np.maximum(np.maximum(np.abs(z - .060) - .034, np.abs(x - cx) - br), np.maximum(y - .885, .335 + .10 * np.abs(x - cx) - y))
        um = um - falte(x * 95 + 2.4 * np.sin(y * 13 + ph) + ph) * .011 - falte(x * 41 - 9 * y) * .007
        d = smin(d, um, .014)
        # ---- Kopf, tief zwischen die Schultern gedrückt
        c = V3(.045, .905, -.115) if l else V3(-.004, .888, -.108)
        dr = (-.42, .25, .10) if l else (-.16, -.08, .0)
        k, h = gesicht(p, c, dr, ph, .040 if l else .085)
        d = smin(d, kapsel(p, V3(0, .845, -.030), c + V3(0, -.02, .03), .058, .052), .03)
        m = np.stack([np.abs(h[:, 0]), h[:, 1], h[:, 2]], 1)
        # Helm: Glocke mit Stirnreif, seitlich herabgezogen, im Nacken auf dem Umhang
        he = ell(h, V3(0, .028, .010), V3(.066, .066, .074))
        he = smax(he, -(h[:, 1] - .022 + .9 * np.maximum(0, h[:, 2] + .012) - 1.0 * np.maximum(0, h[:, 2])), .004)
        wa = np.maximum(np.abs(ell(h, V3(0, -.012, .008), V3(.063, .098, .070))) - .005, np.maximum(-h[:, 2] - .030 + .10 * np.abs(h[:, 1]), h[:, 1] - .03))
        he = smin(he, np.maximum(wa, -.105 - h[:, 1]), .006)
        he = smin(he, np.maximum(np.abs(ell(h, V3(0, .028, .010), V3(.069, .069, .077))) - .0045, np.abs(h[:, 1] - .026 + .12 * h[:, 2]) - .008), .003)
        if l:
            # genarbte Kapuzenhaube mit Mittelgrat und herabhängender Spitze
            he = he - .0022 * np.sin(h[:, 0] * 190) * np.sin(h[:, 1] * 190) * (h[:, 1] > .035)
            he = smin(he, np.maximum(np.abs(np.hypot(h[:, 1] - .022, h[:, 2] - .010) - .072) - .010, np.abs(h[:, 0]) - .007), .005)
            he = smin(he, kapsel(h, V3(0, .060, .060), V3(0, -.080, .105), .040, .022) - .006 * falte(h[:, 0] * 120 + 20 * h[:, 1]), .02)
        else:
            # Drachenkopf mit Flügeln als Helmzier
            he = smin(he, ell(h, V3(0, .092, -.030), V3(.018, .020, .040)), .012)
            he = smin(he, kapsel(h, V3(0, .090, -.055), V3(0, .080, -.086), .012, .007), .006)
            fl = np.maximum(np.abs(m[:, 0] - .030 - .55 * np.maximum(0, h[:, 1] - .07)) - .008, np.hypot((h[:, 1] - .078) / 1.0, (h[:, 2] - .012) / 1.15) - .046)
            he = smin(he, fl - .004 * falte(np.arctan2(h[:, 2] - .03, h[:, 1] - .05) * 15), .006)
            # lange Strähnen neben dem Bart
            he = smin(he, kapsel(m, V3(.050, -.050, -.010), V3(.058, -.125, -.030), .018, .009) - .004 * falte(h[:, 0] * 260 + 50 * h[:, 1]), .008)
        k = np.minimum(k, he * 1.12)
        d = smin(d, k, .006)
        # ---- Arme
        if l:
            d = arm(p, V3(.132, .852, -.045), V3(.110, .715, -.120), V3(.038, .600, -.150), V3(-.45, -.80, -.25), V3(.35, -.1, -.9), 1, .55, d)
            # Ärmelwulst und Schulterklappe am ausgestreckten Arm
            d = arm(p, V3(-.128, .866, -.045), V3(-.205, .868, -.085), V3(-.318, .880, -.060), V3(-.80, .45, .0), V3(.1, .3, -.95), -1, .60, d)
            q = p - V3(-.150, .868, -.055)
            d = smin(d, np.maximum(np.abs(np.hypot(q[:, 1], q[:, 2]) - .060) - .009, np.abs(q[:, 0]) - .036) - .003 * np.sign(np.sin(q[:, 0] * 260)), .006)
            for i in range(3):                                     # gerafftes Hemd am Ellbogen
                d = smin(d, np.hypot(np.hypot(y - .868, z + .083) - .034, x + .222 + .015 * i) - .0085, .006)
            # Schriftband: gerollt in der Hand, läuft unter dem Arm zum Bogen hinab
            t = np.clip((x + .405) / .300, 0, 1)                    # 0 außen, 1 am Körper
            my = .912 - .165 * t ** 1.25 + .012 * np.sin(t * 7)
            zz = .040 - .030 * np.sin(t * 6.0)
            hoe = .060
            bd = np.maximum(np.maximum(np.abs(z - zz) - .010, (np.abs(y - my) - hoe) * .9), np.maximum(-x - .405, x + .100))
            bd = bd - .004 * (np.abs(np.abs(y - my) - hoe + .006) < .004)
            zei = np.sin(x * 420 + 3 * np.sin(x * 90)) * np.sin((y - my) * 140)
            bd = bd + .0035 * (np.abs(y - my) < .046) * (zei > .15)
            d = smin(d, bd, .004)
            q = p - V3(-.372, .925, .020)
            d = smin(d, np.maximum(np.abs(np.hypot(q[:, 0] + .4 * q[:, 1], q[:, 2]) - .020) - .008, np.abs(q[:, 1]) - .055), .006)
        else:
            d = arm(p, V3(-.130, .860, -.040), V3(-.232, .735, -.020), V3(-.128, .612, -.085), V3(.62, -.55, -.35), V3(-.45, -.1, -.9), -1, .50, d)
            q = p - V3(-.170, .815, -.050)                         # Achselstück mit Ringbuckel
            d = smin(d, ell(q, V3(0, 0, 0), V3(.070, .062, .070)) - .004 * np.sign(np.sin((q[:, 1] - .5 * q[:, 0]) * 210)), .008)
            v = np.hypot(q[:, 0] + .020, q[:, 1] + .006)
            d = smin(d, np.hypot(v - .024, z + .118) - .0095, .005)
            d = arm(p, V3(.130, .862, -.040), V3(.212, .822, -.030), V3(.262, .722, -.090), V3(.25, -.85, -.25), V3(.60, .2, -.75), 1, .80, d)
            # über den Unterarm geschlagener Umhang, fällt neben dem Leib herab
            t = np.clip((.900 - y) / .30, 0, 1)
            q = np.maximum(np.maximum(np.abs(x - .225 - .030 * t) - .058 - .014 * t, np.abs(z - .000 + .04 * t) - .040), np.maximum(y - .880 + .6 * np.abs(x - .20), .560 + .25 * np.abs(x - .23) - y))
            d = smin(d, q - .010 * falte(x * 150 + 6 * y + ph) - .006 * falte(y * 70 + 40 * x), .014)
            # gestürzter Schild mit Fratze an der Bogenseite
            q = p - V3(.142, .430, -.030)
            sd = np.maximum((np.hypot(q[:, 0] / .060, q[:, 1] / .105) - 1) * .06, np.abs(q[:, 2] + .25 * q[:, 0] ** 2 / .06) - .018)
            sd = smin(sd, maske(q / .15 * V3(1, 1, 1) + V3(0, 0, .10), 1.0) * .15, .008)
            d = smin(d, sd, .008)
        # Tuch über dem Knie des Spielbeins
        q = p - V3(-s * .022, .400, -.140)
        tu = np.hypot(q[:, 0] / .064, (q[:, 2] - .010) / .066) * .064 - .064
        tu = np.maximum(np.abs(tu) - .009, np.maximum(q[:, 1] - .085 - .3 * q[:, 2], -.115 - .5 * np.abs(q[:, 0]) - q[:, 1])) - falte(np.arctan2(q[:, 0], -q[:, 2]) * 11 + 12 * q[:, 1]) * .0065
        d = smin(d, tu, .008)
        d = self.beute(p, d, s)
        # Rückenpfeiler verbindet Figur und Wand
        d = smin(d, kasten(p, V3(.02 * s, .46, .105), (.105, .44, .050), .02), .03)
        return np.maximum(np.maximum(d, -.010 - y), z - .150)


class Volutenherme:
    """Trägerin am Mittelfenster: Mieder, beide Hände an der Hüfte, der Leib läuft in ein Blattkleid und einen Volutenschaft mit
    Fratze und Perlschnur aus, auf dem Kopf ein ionisches Kapitell. Höhe 1"""

    nz, tris = 250, 14000

    def __init__(self, s=1):
        self.s = s
        self.lo, self.hi = V3(-.150, -.005, -.150), V3(.150, 1.005, .10)

    def __call__(self, p):
        p = p * V3(self.s, 1, 1)
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        ax = m[:, 0]
        # ---- Schaft mit vertieftem Rand
        b = np.interp(y, [0, .20, .36], [.034, .048, .066])
        d = np.maximum(np.maximum(ax - b, np.abs(z - .035) - .055), np.maximum(-y, y - .42))
        d = d + .006 * ((ax < b - .010) & (z < 0) & (ax > b - .020))
        # Zunge mit Perlschnur, Rosette, Fratze
        zu = np.maximum(np.maximum(ax - np.interp(y, [.0, .20], [.014, .026]), np.abs(z + .022) - .018), np.maximum(.010 - y, y - .24))
        d = smin(d, np.hypot(np.maximum(zu, 0), 0) + np.minimum(zu, 0) - .003, .004)
        for i in range(9):
            d = smin(d, np.linalg.norm(p - V3(0, .038 + .0165 * i, -.042), axis=1) - .0072, .002)
        r = np.hypot(x, y - .098)
        d = smin(d, np.hypot(np.maximum(r - .020, 0), z + .040) - .008 - .003 * np.cos(np.arctan2(x, y - .098) * 6), .004)
        g = maske((p - V3(0, .250, -.030)) / .115, 1.0) * .115
        d = smin(d, g, .006)
        # Volutenrollen neben der Fratze und an der Hüfte
        for cx, cy, R in ((.064, .222, .024), (.060, .275, .015), (.094, .520, .024), (.082, .445, .014)):
            v = np.hypot(ax - cx, y - cy)
            a = np.arctan2(y - cy, ax - cx)
            d = smin(d, np.maximum(np.hypot(np.maximum(v - R, 0), 0) - .001 + np.minimum(v - R, 0), np.abs(z - .005) - .046) - .0035 * np.sin(v / R * 9 + a), .004)
            d = smin(d, np.sqrt(v ** 2 + (z + .042) ** 2) - R * .42, .003)
        # Strebebänder von der Hüfte zum Schaft
        for u, v, r0 in ((V3(.098, .505, -.012), V3(.084, .420, -.020), .011), (V3(.084, .420, -.020), V3(.052, .300, -.026), .011), (V3(.090, .500, -.030), V3(.030, .345, -.050), .007)):
            d = smin(d, kapsel(m, u, v, r0), .008)
        # ---- Leib: Hüfte im Blattkleid, nach unten spitz zulaufend
        a = np.arctan2(x, -(z - .010))
        hu = smin(ell(p, V3(0, .545, .005), V3(.080, .090, .066)), kapsel(p, V3(.010, .510, -.006), V3(0, .355, -.012), .064, .026), .03)
        hu = hu - falte(a * 13 + 7 * np.sin(y * 17)) * .0040 * glatt(.60, .50, y)
        d = smin(d, hu, .008)
        # Schoßblatt in drei Lappen mit gerolltem Rand
        for sx, w, l_ in ((-1, .55, .105), (1, .55, .105), (0, 0, .150)):
            q = rot_z(p - V3(sx * .026, .618, -.062 + .012 * abs(sx)), sx * w * .5)
            br = .034 * np.sqrt(np.clip(1 + q[:, 1] / l_, 0, 1)) * (1 + .22 * np.cos(q[:, 1] * 130))
            la = np.maximum(np.maximum(np.abs(q[:, 0]) - br, np.abs(q[:, 2] + .012 + .10 * q[:, 1]) - .006), np.maximum(q[:, 1], -l_ - q[:, 1]))
            d = smin(d, la - .003 * falte(np.arctan2(q[:, 0], q[:, 1] + l_ * 1.6) * 34), .004)
        # Oberkörper im geschnürten Mieder
        t = smin(ell(p, V3(0, .655, -.002), V3(.056, .060, .046)), ell(p, V3(0, .735, -.006), V3(.069, .060, .052)), .035)
        t = smin(t, ell(m, V3(.031, .737, -.044), V3(.030, .029, .025)), .014)
        t = smin(t, kapsel(m, V3(.020, .783, .002), V3(.070, .772, .002), .026, .024), .022)
        t = t - .0016 * falte(y * 300 + 8 * ax) * glatt(.715, .69, y) - .003 * (np.abs(y - .765 - .35 * ax * (ax < .05) + .0) < .004) * (z < -.02)
        t = smin(t, kapsel(p, V3(0, .640, -.050), V3(0, .725, -.058), .0045), .003)
        for i in range(4):
            t = smin(t, kapsel(m, V3(0, .650 + .020 * i, -.052), V3(.017, .658 + .020 * i, -.049), .0035), .002)
        d = smin(d, t, .008)
        # Gürtel mit Tuchwulst
        gu = np.hypot((np.hypot(x / .062, z / .050) - 1) * .055, y - .622 + .25 * ax) - .010 - .003 * falte(a * 17 + y * 90)
        d = smin(d, gu, .004)
        # Arme mit Puffärmel, Hände greifen an die Hüfte; der rechte Arm liegt vor dem Leib
        for sx in (1, -1):
            sh = V3(sx * .083, .768, .000)
            el = V3(sx * .118, .672, .012)
            ha, ri = (V3(sx * .088, .600, -.046), V3(-sx * .55, -.65, -.45)) if sx < 0 else (V3(.052, .668, -.062), V3(-.95, .12, -.15))
            d = smin(d, kapsel(p, sh, el, .025, .020), .010)
            q = sh + (el - sh) * .28
            d = smin(d, ell(p, q, V3(.034, .038, .036)) - .0035 * falte(((p - sh) @ (el - sh)) * 2400 + np.arctan2(x - q[0], z - q[2]) * 3), .008)
            d = smin(d, kapsel(p, el, ha, .020, .0125), .005)
            d = smin(d, hand(p / .82, ha / .82, ri, V3(sx * .3, .2, -.9), sx, .45) * .82, .002)
        # Hals, Kopf mit Diadem und gedrehten Locken bis auf die Schultern
        c = V3(0, .868, -.022)
        d = smin(d, kapsel(p, V3(0, .785, .000), c + V3(0, -.02, .012), .021, .019), .014)
        h = rot_y(rot_x(p - c, .06), .10) / .82
        d = smin(d, kopf(h, 'nymphe', .5) * .82, .003)
        for i, (u, v) in enumerate(((V3(.046, .885, -.004), V3(.060, .835, -.004)), (V3(.060, .835, -.004), V3(.066, .795, -.018)))):
            d = smin(d, kapsel(m, u, v, .013, .010) - .0045 * falte(y * 330 + 60 * ax), .005)
        v = np.hypot(ax - .078, y - .806)
        d = smin(d, np.hypot(np.hypot(v - .012, 0), z + .010) - .0065, .004)
        # Rückwand als flacher Pilaster hinter Kopf und Leib
        d = smin(d, kasten(p, V3(0, .66, .070), (.074, .32, .026), .004), .008)
        # ---- Kapitell: Kissen mit Zungen, Voluten, geschweifte Deckplatte
        rr = np.hypot(x, (z - .010) * 1.1)
        d = smin(d, np.hypot(np.maximum(rr - .034, 0), y - .926) - .012 - .003 * falte(a * 13), .006)
        for q in (ax,):
            v, w = np.hypot(q - .078, y - .938), np.arctan2(y - .938, q - .078)
            e = np.maximum(v - .030, np.abs(z - .005) - .056)
            e = e - .0050 * np.cos(v * 420 - w)
            d = smin(d, smin(e, np.sqrt(v ** 2 + (z + .054) ** 2) - .009, .003), .004)
        pl = np.maximum(np.maximum(ax - .098 + .018 * np.cos(np.clip(x / .10, -1, 1) * 1.57), np.abs(z - .010) - .070 + .014 * np.cos(np.clip(x / .10, -1, 1) * 1.57)), np.abs(y - .984) - .014)
        d = smin(d, pl, .004)
        d = smin(d, np.maximum(np.maximum(ax - .080, np.abs(z - .010) - .050), np.abs(y - .958) - .014), .004)
        d = smin(d, ell(p, V3(0, .975, -.058), V3(.016, .020, .014)) - .002 * falte(np.arctan2(x, y - .96) * 12), .003)
        return np.maximum(np.maximum(d, -y), z - .095)


class Schildloewe:
    """aufgerichteter Löwe mit Wappenschild und Helm auf den Balkonenden der Sophienstraße; Höhe 1"""

    nz, tris = 170, 9000

    def __init__(self, s=1):
        self.s = s
        self.lo, self.hi = V3(-.34, -.01, -.30), V3(.34, 1.02, .24)

    def __call__(self, p):
        p = p * V3(self.s, 1, 1)
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        d = kasten(p, V3(0, .025, .0), (.27, .035, .20), .008)
        # sitzender Leib, Hinterläufe
        d = smin(d, ell(p, V3(.05, .20, .07), V3(.175, .165, .140)), .03)
        d = smin(d, kapsel(p, V3(.045, .24, .06), V3(.035, .54, -.01), .135, .115), .06)
        for sx in (-1, 1):
            d = smin(d, ell(p, V3(.05 + sx * .15, .145, -.03), V3(.065, .100, .110)), .03)
            d = smin(d, ell(p, V3(.05 + sx * .165, .070, -.135), V3(.046, .034, .075)) - .004 * np.cos(x * 150), .015)
        # Kopf mit Mähne, offenes Maul
        k = V3(.045, .715, -.105)
        a = np.arctan2(x - k[0], y - k[1])
        ma = ell(p, V3(.045, .665, -.005), V3(.135, .180, .115)) - .008 * grat(a * 14 + np.hypot(x - k[0], y - k[1]) * 46) - .005 * np.sin(x * 95) * np.sin(y * 88)
        d = smin(d, ma, .03)
        d = smin(d, ell(p, k, V3(.084, .088, .086)), .015)
        d = smin(d, ell(p, k + V3(0, -.024, -.072), V3(.046, .040, .044)), .012)
        d = smax(d, -ell(p, k + V3(0, -.056, -.092), V3(.030, .015, .036)), .006)
        for sx in (-1, 1):
            d = smax(d, -ell(p, k + V3(sx * .031, .020, -.076), V3(.015, .010, .016)), .005)
            d = smin(d, ell(p, k + V3(sx * .066, .070, -.010), V3(.022, .026, .018)), .008)
        # Schild vor der Brust, geschweift, mit gekreuzten Schwertern
        q = rot_z(p - V3(-.085, .330, -.165), .10)
        br = np.interp(q[:, 1], [-.22, -.15, .02, .17, .20], [.01, .085, .140, .125, .150])
        sr = np.maximum(np.abs(q[:, 0]) - br, np.abs(q[:, 1]) - .21)
        sch = smax(sr * .85, np.abs(q[:, 2] - .9 * q[:, 0] ** 2) - .020, .010) - .008 * (np.abs(sr + .012) < .010)
        for sx in (-1, 1):
            w = np.abs(q[:, 0] - sx * .55 * q[:, 1])
            sch = sch - .009 * np.clip(1 - w / .013, 0, 1) * (np.abs(q[:, 1]) < .14)
        d = np.minimum(d, sch)
        # Vorderpranken fassen den Schild
        for u, v, w in ((V3(.135, .535, -.05), V3(.150, .430, -.165), V3(.055, .400, -.200)), (V3(-.060, .540, -.06), V3(-.150, .560, -.150), V3(-.130, .505, -.200))):
            d = smin(d, smin(kapsel(p, u, v, .060, .046), kapsel(p, v, w, .045, .036), .015), .02)
            d = smin(d, ell(p, w + V3(0, 0, -.010), V3(.044, .036, .036)) - .004 * np.cos((x - w[0]) * 160), .010)
        # Krone und Schweif
        r = np.hypot(x - k[0], z + .045)
        d = smin(d, np.maximum(np.abs(r - .060) - .010, np.abs(y - .825) - .030 - .018 * np.cos(np.arctan2(x - k[0], z + .045) * 6)), .006)
        d = smin(d, ell(p, V3(.045, .850, -.045), V3(.048, .052, .048)), .012)
        d = smin(d, np.linalg.norm(p - V3(.045, .915, -.045), axis=1) - .018, .006)
        T = [V3(.18, .12, .12), V3(.285, .22, .10), V3(.265, .42, .08), V3(.300, .56, .07)]
        for u, v in zip(T[:-1], T[1:]):
            d = smin(d, kapsel(p, u, v, .026, .022), .012)
        d = smin(d, ell(p, T[-1], V3(.040, .062, .038)) - .010 * grat(x * 90 + y * 60), .012)
        return np.maximum(d, -.010 - y)


class Loewenwappen:
    """Wappengruppe: gewölbter Schild, zwei hockende Löwen, drei gekrönte Helme mit Helmzier, auslaufende Voluten; Höhe 1, Breite etwa 1,9"""

    nz, tris = 130, 10000

    def __init__(self, helme=True):
        self.helme = helme
        self.lo, self.hi = V3(-1.0, -.06, -.40), V3(1.0, 1.04 if helme else .78, .06)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        ax = np.abs(x)
        m = np.stack([ax, y, z], 1)
        # Schild mit Feldern
        br = np.interp(y, [-.02, .06, .20, .52], [.02, .13, .205, .215])
        sch = np.maximum(ax - br, np.maximum(y - .52, -.02 - y)) * .8
        d = smax(sch, np.abs(z + .19 - .10 * (x / .22) ** 2) - .055, .02)
        d = d - .010 * np.sign(np.sin(x * 30)) * np.sign(np.sin(y * 27)) * (sch < -.03) - .014 * (np.abs(sch + .012) < .012)
        d = smin(d, ell(p, V3(0, -.01, -.17), V3(.13, .060, .09)) - .010 * np.cos(np.arctan2(x, y + .1) * 12), .02)
        # Löwe, einmal gebaut und gespiegelt
        l = ell(m, V3(.47, .17, -.10), V3(.140, .150, .125))
        l = smin(l, kapsel(m, V3(.47, .20, -.12), V3(.375, .42, -.15), .115, .105), .05)
        l = smin(l, ell(m, V3(.56, .09, -.17), V3(.115, .085, .080)), .03)
        for a, b in ((V3(.36, .33, -.21), V3(.33, .05, -.25)), (V3(.42, .34, -.20), V3(.265, .30, -.27))):
            l = smin(l, kapsel(m, a, b, .054, .036), .02)
            l = smin(l, ell(m, b + V3(-.01, -.012, -.02), V3(.044, .030, .050)), .012)
        l = smin(l, ell(m, V3(.52, .03, -.24), V3(.075, .034, .050)), .02)
        kf = V3(.375, .585, -.215)
        ma = ell(m, kf + V3(.015, -.045, .055), V3(.135, .180, .115)) - .009 * grat(np.arctan2(ax - kf[0], y - kf[1]) * 9 + np.hypot(ax - kf[0], y - kf[1]) * 46) - .006 * np.sin(ax * 120) * np.sin(y * 110)
        l = smin(l, ma, .02)
        l = smin(l, ell(m, kf, V3(.078, .084, .085)), .015)
        l = smin(l, ell(m, kf + V3(0, -.028, -.072), V3(.048, .042, .045)), .015)
        l = smax(l, -ell(m, kf + V3(0, -.062, -.095), V3(.030, .014, .035)), .008)
        for q in (-1, 1):
            l = smax(l, -ell(m, kf + V3(q * .032, .018, -.082), V3(.016, .010, .016)), .006)
            l = smin(l, ell(m, kf + V3(q * .070, .075, -.02), V3(.024, .028, .020)), .010)
        # Schweif im Bogen mit Quaste
        T = [V3(.58, .12, -.06), V3(.70, .22, -.07), V3(.68, .40, -.09), V3(.57, .46, -.10)]
        for a, b in zip(T[:-1], T[1:]):
            l = smin(l, kapsel(m, a, b, .026), .015)
        l = smin(l, ell(m, T[-1], V3(.060, .045, .045)) - .010 * grat(ax * 90 + y * 70), .015)
        d = smin(d, l, .015)
        # auslaufende Voluten
        for cx, cy, R in ((.80, .115, .105), (.93, .050, .060)):
            rr, a = np.hypot(ax - cx, y - cy), np.arctan2(y - cy, ax - cx)
            d = smin(d, np.hypot(rr - R * (.80 + .12 * np.sin(a + .8)), z + .09) - R * .26, .012)
            d = smin(d, np.sqrt(rr ** 2 + (z + .10) ** 2) - R * .36, .012)
        d = smin(d, kapsel(m, V3(.60, .05, -.07), V3(.88, .04, -.07), .045, .028), .02)
        if self.helme:
            for hx, h in ((0, .665), (.150, .640)):
                q = np.stack([(ax if hx else x) - hx, y - h, z + .20], 1)
                e = ell(q, V3(0, 0, 0), V3(.072, .086, .085))
                e = smin(e, ell(q, V3(0, -.075, .0), V3(.080, .032, .075)), .015)
                e = smax(e, -np.maximum(np.abs(q[:, 1]) - .020, np.maximum(q[:, 2] + .035, np.abs(np.mod(q[:, 0] + .010, .020) - .010) - .006)), .004)
                e = smin(e, np.maximum(np.abs(np.hypot(q[:, 0], q[:, 2]) - .062) - .012, np.abs(q[:, 1] - .088) - .020 - .010 * np.cos(np.arctan2(q[:, 0], q[:, 2]) * 6)), .008)
                d = smin(d, e, .008)
            # Helmzier: Spitzhut mit Federbusch, seitlich Büffelhörner und Flug
            d = smin(d, kapsel(p, V3(0, .75, -.19), V3(0, .93, -.18), .055, .034), .01)
            d = smin(d, ell(p, V3(0, .97, -.18), V3(.055, .055, .045)) - .012 * np.cos(np.arctan2(x, y - .93) * 9), .012)
            for a, b, r in ((V3(.120, .74, -.19), V3(.105, .85, -.18), .020), (V3(.105, .85, -.18), V3(.135, .93, -.18), .015), (V3(.185, .74, -.19), V3(.205, .85, -.18), .022), (V3(.205, .85, -.18), V3(.180, .92, -.18), .016)):
                d = smin(d, kapsel(m, a, b, r), .012)
            # Helmdecken als Laub zwischen Helmen und Löwen
            d = smin(d, ell(m, V3(.215, .565, -.14), V3(.110, .100, .060)) - .018 * grat(ax * 60 + y * 34), .02)
        return np.maximum(d, z - .02)


class Hellebardier:
    """Krieger in antikischer Rüstung mit Hellebarde, eine Hand in der Hüfte; Höhe 1 bis zum Helm"""

    nz, tris = 150, 6000

    def __init__(self, s=1, spiess=True):
        self.s, self.spiess = s, spiess
        self.lo, self.hi = V3(-.36, -.01, -.26), V3(.36, 1.34, .22)

    def __call__(self, p):
        p = p * V3(self.s, 1, 1)
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        d = kasten(p, V3(0, .008, .01), (.16, .014, .14), .006)
        for hue, kn, fu in ((V3(.05, .49, 0), V3(.090, .275, -.045), V3(.105, .04, -.005)), (V3(-.05, .49, 0), V3(-.065, .27, -.01), V3(-.075, .04, .05))):
            b = kapsel(p, hue, kn, .068, .045)
            b = smin(b, kapsel(p, kn + V3(0, 0, .008), fu, .048, .028), .02)
            b = smin(b, ell(p, fu + V3(0, -.018, -.045), V3(.030, .024, .070)), .015)
            b = smin(b, np.maximum(np.abs(y - .205) - .012, np.linalg.norm(p - V3((kn[0] + fu[0]) / 2, .205, 0), axis=1) - .058), .008)   # Stiefelstulpe
            d = smin(d, b, .02)
        # Muskelpanzer, Lederstreifen, Gürtel
        r = smin(ell(p, V3(.0, .70, -.01), V3(.112, .125, .082)), ell(p, V3(0, .58, -.005), V3(.092, .090, .070)), .05)
        for sx in (-1, 1):
            r = smin(r, ell(p, V3(sx * .048, .735, -.072), V3(.050, .036, .024)), .012)
        d = smin(d, r, .02)
        th = np.arctan2(x, -z)
        sk = (np.hypot(x / (.118 + .10 * (.54 - y)), z / (.095 + .10 * (.54 - y))) - 1) * .10 - .010 * np.sign(np.cos(th * 11)) * (y < .50)
        d = smin(d, np.maximum(sk, np.maximum(y - .535, .385 + .012 * np.cos(th * 11) - y)), .010)
        # Umhang hinten
        um = np.maximum(np.abs(np.hypot(x / .165, (z - .01) / .125) - 1) * .12 - .016, np.maximum(-z + .035, np.maximum(y - .80, .10 - y))) - .010 * grat(x * 75 + 3 * y)
        d = smin(d, um, .015)
        d = smin(d, kapsel(p, V3(-.110, .795, .0), V3(.110, .795, .0), .046), .03)
        # Arme: rechts am Schaft, links in die Hüfte gestemmt
        for A in ((V3(.130, .785, 0), V3(.225, .665, -.02), V3(.235, .790, -.11)), (V3(-.130, .785, 0), V3(-.245, .655, .03), V3(-.115, .560, -.05))):
            d = smin(d, ell(p, A[0], V3(.056, .052, .055)), .02)
            d = smin(d, kapsel(p, A[0], A[1], .040, .034), .02)
            d = smin(d, kapsel(p, A[1], A[2], .034, .020), .012)
            r_ = A[0][0] > 0
            d = smin(d, hand(p / 1.12, A[2] / 1.12, V3(-.75, .10, -.35) if r_ else V3(.80, -.40, -.30), V3(.4, .3, -.8) if r_ else V3(-.3, .5, -.8), 1 if r_ else -1, .95 if r_ else .45) * 1.12, .004)
        # Kopf mit Bart und Kammhelm
        k0 = V3(.005, .930, -.015)
        d = smin(d, kapsel(p, V3(0, .82, 0), k0, .040, .036), .02)
        k = kopf(rot_y(p - k0, -.2), 'apostel', 1.3)
        he = np.maximum(ell(p, k0 + V3(0, .016, .008), V3(.066, .074, .076)), k0[1] + .016 - y - .5 * np.maximum(0, z))
        k = np.minimum(k, he)
        k = np.minimum(k, np.maximum(np.hypot(y - k0[1] - .010, z - .006) - .100, np.maximum(np.abs(x - k0[0]) - .010, k0[1] + .05 - y)))
        if self.spiess:
            # Hellebarde: Schaft, Beil, Haken und Stoßklinge
            k = np.minimum(k, kapsel(p, V3(.238, .02, -.145), V3(.238, 1.20, -.125), .0085))
            u, v = np.abs(x - .238), y - 1.115
            beil = np.maximum(np.maximum(np.abs(v) - .020 - .60 * np.maximum(0, .238 - x), np.hypot(x - .30, v) - .165), np.maximum(x - .245, np.abs(z + .126) - .0065))
            haken = np.maximum(np.maximum(np.abs(v + .5 * (x - .238)) - .030 + .30 * np.maximum(0, x - .238), .238 - x), np.maximum(x - .325, np.abs(z + .126) - .0065))
            spitze = np.maximum(np.maximum(u - .020 * np.clip((1.33 - y) / .13, 0, 1), 1.17 - y), np.abs(z + .125) - .0075)
            k = np.minimum(k, np.minimum(beil, np.minimum(haken, spitze)))
        d = smin(d, k, .010)
        return d


NEU = {
    'georg': Georg(), 'recke_l': Recke('l'), 'recke_r': Recke('r'), 'hermine_a': Volutenherme(1), 'hermine_b': Volutenherme(-1),
    'schildloewe_l': Schildloewe(1), 'schildloewe_r': Schildloewe(-1), 'loewenwappen': Loewenwappen(), 'loewen': Loewenwappen(False),
    'krieger_l': Hellebardier(1), 'krieger_r': Hellebardier(-1)}
figuren.FIGUREN.update(NEU)
