"""Ballwerfer vor dem Deutschen Hygiene-Museum: Athlet im Ausfallschritt, Ball neben der Hüfte, linker Unterarm quer vor der Brust.

Gelenkpunkte aus zwei Frontalfotos abgegriffen (Höhe 1 = Sohle bis Scheitel, Blick nach -z). Statt des Aktes mit Lendentuch.
"""
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, rot_z, grat
from figuren_alt import kopf_


class Ballwerfer:
    def __init__(self):
        self.lo, self.hi = V3(-.29, -.01, -.24), V3(.30, 1.03, .17)

    def __call__(self, p):
        be, br = V3(.000, .515, .0), V3(.004, .725, .004)
        # Becken und Brustkorb, linke Schulter hochgezogen
        d = ell(rot_z(p - be, .06), V3(0, 0, 0), V3(.084, .072, .066))
        d = smin(d, ell(p - be, V3(0, -.03, .032), V3(.074, .056, .056)), .03)
        d = smin(d, ell(p, V3(.002, .612, -.002), V3(.086, .105, .060)), .045)
        d = smin(d, kapsel(p, V3(.002, .56, .0), V3(.004, .68, .002), .070, .078), .03)
        bk = rot_z(p - br, .26)
        d = smin(d, ell(bk, V3(0, .005, -.002), V3(.116, .112, .078)), .045)
        d = smin(d, kapsel(bk, V3(-.104, .080, .010), V3(.100, .070, .014), .042), .045)
        for sx in (-1, 1):
            d = smin(d, ell(bk, V3(sx * .046, .030, -.058), V3(.050, .036, .024)), .016)
            d = smin(d, ell(p, V3(.002 + sx * .026, .60, -.049), V3(.022, .062, .016)), .014)
            d = smin(d, ell(bk, V3(sx * .078, -.02, .018), V3(.036, .080, .044)), .025)
        d = smax(d, -kapsel(p, V3(.004, .69, -.082), V3(.002, .55, -.072), .006), .012)
        # Beine: rechtes senkrecht unter der Last, linkes weit zur Seite gestellt, Fuß nach außen gedreht
        for hu, kn, fu, sp in ((V3(.048, .487, .0), V3(.032, .285, -.012), V3(.016, .046, .022), V3(.026, .018, -.052)),
                               (V3(-.052, .487, .0), V3(-.122, .280, -.040), V3(-.212, .048, .016), V3(-.236, .018, -.056))):
            d = smin(d, kapsel(p, hu, kn, .062, .042), .030)
            d = smin(d, ell(p, hu * .52 + kn * .48 + V3(0, .0, -.014), V3(.046, .105, .050)), .03)
            d = smin(d, ell(p, kn + V3(0, .0, -.018), V3(.029, .036, .026)), .014)
            d = smin(d, kapsel(p, kn, fu, .039, .024), .02)
            d = smin(d, ell(p, kn * .64 + fu * .36 + V3(0, .0, .020), V3(.036, .070, .036)), .02)
            d = smin(d, kapsel(p, fu + V3(0, -.018, .016), sp, .026, .019), .014)
            d = smin(d, kapsel(p, sp, sp * 1.0 + (sp - fu) * V3(.22, 0, .22), .018, .013), .008)
        # rechter Arm hängt leicht zurück, die Hand trägt den Ball von unten
        d = smin(d, ell(p, V3(.102, .765, .012), V3(.044, .050, .046)), .022)
        d = smin(d, kapsel(p, V3(.106, .765, .014), V3(.116, .590, .062), .039, .030), .02)
        d = smin(d, kapsel(p, V3(.116, .590, .062), V3(.176, .474, .010), .032, .019), .014)
        d = smin(d, ell(p, V3(.197, .456, -.004), V3(.034, .014, .024)), .012)
        for i in range(4):
            a = -.7 + .45 * i
            d = smin(d, kapsel(p, V3(.205, .454, -.006 + a * .024), V3(.242 - abs(a) * .008, .466, -.012 + a * .050), .0085, .0065), .005)
        d = np.minimum(d, ell(p, V3(.216, .503, -.010), V3(.046, .046, .046)))
        # linker Arm angehoben, Unterarm waagerecht vor der Brust, Hand hängt locker
        d = smin(d, ell(p, V3(-.100, .822, .004), V3(.046, .046, .046)), .022)
        d = smin(d, kapsel(p, V3(-.104, .820, .002), V3(-.196, .785, -.072), .039, .031), .02)
        d = smin(d, kapsel(p, V3(-.196, .785, -.072), V3(-.012, .742, -.142), .031, .020), .014)
        d = smin(d, ell(p, V3(.012, .732, -.146), V3(.028, .020, .015)), .012)
        for i in range(4):
            d = smin(d, kapsel(p, V3(.020 + .006 * i, .738 - .009 * i, -.150), V3(.052 - .008 * i, .712 - .012 * i, -.146), .0085, .0065), .005)
        # Hals und Kopf, Blick über die linke Schulter
        d = smin(d, kapsel(p, V3(.020, .805, .008), V3(.036, .895, -.008), .041, .035), .025)
        d = smin(d, kopf_(p, V3(.040, .940, -.018), .03, .62, .04, 'locken', 1.7, 1.06), .012)
        # Lendentuch: glatter Wickel mit flachen Schrägfalten, vorn ein kurzer Zipfel
        q = rot_z(p - V3(.0, .488, .0), .05)
        r = np.hypot(q[:, 0] / .118, (q[:, 2] - .004) / .096)
        f = np.sin(170 * q[:, 1] + 26 * q[:, 0] + 9 * q[:, 2]) * .0022
        d = smin(d, np.maximum((r - 1) * .100 - f, np.abs(q[:, 1]) - .040), .010)
        b_ = .078 - .10 * np.clip(.47 - p[:, 1], 0, .1)            # vorn eine breite, nach unten schmalere Stoffbahn
        z_ = -.076 + .55 * (p[:, 0] - .004) ** 2 / .08 + np.sin(120 * p[:, 0] + 12 * p[:, 1]) * .0020
        d = smin(d, np.maximum(np.maximum(np.abs(p[:, 0] - .004) - b_, np.abs(p[:, 2] - z_) - .012), np.maximum(p[:, 1] - .49, .385 + .015 * np.sin(30 * p[:, 0]) - p[:, 1])), .010)
        return np.maximum(d, -p[:, 1])


FIG = {'hy_ballwerfer': Ballwerfer()}
