"""Figuren für Löbtau als Formfunktionen wie in tools/blender/landmarks/figuren.py (Blick nach -z, Fuß bei y = 0)."""
from figuren import *
from figuren_fein import falte, kopf as feinkopf


class Gekreuzigter:
    """Korpus eines Kruzifixes ohne Kreuz: hängender Körper, steil gestreckte Arme, geneigtes Haupt, Lendentuch, leicht gebeugte Knie
    (Kapelle des Alten Annenfriedhofs). Einheit Körpergröße 1, die Hände liegen bei y = 1,09"""

    nz, tris = 230, 9000

    def __init__(self, seed=5):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 8)
        self.lo, self.hi = V3(-.37, -.02, -.19), V3(.37, 1.15, .12)

    def __call__(self, p):
        ph = self.ph
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        # Brustkorb weit gedehnt, Leib eingezogen
        d = smin(ell(p, V3(0, .715, -.004), V3(.090, .120, .062)), ell(p, V3(0, .575, .004), V3(.064, .110, .048)), .045)
        d = smin(d, kapsel(p, V3(-.090, .800, .0), V3(.090, .800, .0), .036), .045)
        d = smin(d, ell(m, V3(.040, .755, -.048), V3(.042, .034, .018)), .020)
        d = smax(d, -kapsel(p, V3(0, .790, -.074), V3(0, .560, -.056), .0055), .012)
        d = smax(d, -kapsel(m, V3(.010, .660, -.070), V3(.072, .600, -.044), .0065), .014)
        for i in range(3):
            d = smax(d, -kapsel(m, V3(.045, .715 - .026 * i, -.062), V3(.084, .694 - .027 * i, -.034), .0025), .014)
        # Arme steil nach oben, Achsel und Oberarm gespannt
        el, ha = V3(.205, .945, -.012), V3(.318, 1.082, .012)
        d = smin(d, kapsel(m, V3(.108, .806, .0), el, .034, .024), .030)
        d = smin(d, kapsel(m, el, ha, .025, .0155), .012)
        d = smin(d, ell(m, ha + V3(.012, .022, -.004), V3(.017, .028, .013)), .010)
        # Beine nebeneinander, Knie nach vorn, Füße gestreckt
        for s in (1, -1):
            hu, kn, fu = V3(s * .046, .470, .002), V3(s * .040 + .010, .268, -.082), V3(s * .020 + .004, .062, -.016)
            d = smin(d, smin(kapsel(p, hu, kn, .056, .038), kapsel(p, kn, fu, .037, .021), .014), .012)
            d = smin(d, kapsel(p, V3(s * .020 + .004, .050, -.014), V3(s * .024 + .004, .014, -.072), .023, .014), .020)
        # Lendentuch mit seitlich herabhängendem Ende
        t = smin(ell(p, V3(0, .485, -.004), V3(.090, .070, .072)), ell(p, V3(.004, .415, -.026), V3(.098, .070, .078)), .03)
        t = smin(t, kapsel(p, V3(.082, .500, .0), V3(.098, .330, -.006), .022, .030), .020)
        t = t - .0060 * falte(x * 120 + 95 * y + ph[0]) - .0030 * falte(x * 230 - 60 * y + ph[1])
        d = smin(d, smax(t, .372 - .5 * np.clip(x, 0, .1) * 1.6 - y, .010), .006)
        # Haupt nach vorn und zur Seite gesunken
        c = V3(.026, .892, -.052)
        d = smin(d, kapsel(p, V3(0, .815, -.002), c + V3(0, -.030, .014), .031, .027), .018)
        h = rot_x(rot_z(p - c, .30), -.38) / 1.02
        d = smin(d, feinkopf(h, 'apostel', ph[2]) * 1.02, .006)
        lo = falte(np.arctan2(x - c[0], -(z - c[2]) - .012) * 13 + 3 * np.sin(y * 55 + ph[3])) * .003
        d = smin(d, kapsel(p, c + V3(.040, .0, .010), c + V3(.052, -.105, .020), .020, .014) - lo, .008)
        return smin(d, kapsel(p, c + V3(-.040, .0, .010), c + V3(-.046, -.100, .024), .020, .014) - lo, .008)


FIGUREN = {
    'lk_korpus': Gekreuzigter(),
    # verhüllte Gestalt mit erhobenem Arm am Hauptweg des Alten Annenfriedhofs; nur Haltung und Größe nach Foto
    'lk_weisende': Heiliger(61, 1, kopf='schleier', mantel=1, armr=(V3(.185, .80, -.02), V3(.205, 1.085, -.03)), arml=(V3(-.18, .60, -.02), V3(-.23, .43, -.09)), schritt=.05, dreh=-.12),
}
FIGUREN['lk_weisende'].hi = np.maximum(FIGUREN['lk_weisende'].hi, V3(.33, 1.17, .2))
