"""Figuren an den Kirchen der Stadtteile, als Formfunktionen wie in tools/blender/landmarks/figuren.py (Blick nach -z, Fuß bei y = 0)."""
from figuren import *
from figuren_fein import falte, hand, kopf as feinkopf


class Christus:
    """thronender Christus mit ausgebreiteten Armen (Christuskirche Strehlen): Oberkörper frei, der Mantel liegt auf den Schultern, fällt hinter
    den Armen herab und deckt Schoß und Beine; langes Haar, Bart. Einheit Körpergröße 1, Sitzhöhe rund 0,8"""

    nz, tris = 230, 10000

    def __init__(self, seed=3):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 12)
        self.arm = {s: (V3(s * .115, .555, .010), V3(s * .225, .435, -.045), V3(s * .335, .468, -.135)) for s in (1, -1)}
        self.lo, self.hi = V3(-.47, -.012, -.36), V3(.47, .83, .20)

    def __call__(self, p):
        ph = self.ph
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        # Beine unter dem Tuch: Knie auseinander, das Tuch hängt dazwischen in tiefen Falten
        rock = None
        for s in (1, -1):
            hip, kn, fu = V3(s * .060, .275, .02), V3(s * .095, .315, -.215), V3(s * .072, .040, -.235)
            b = smin(kapsel(p, hip, kn, .080, .058), kapsel(p, kn, fu, .056, .058), .03)
            rock = b if rock is None else smin(rock, b, .050)
        bahn = smax(kasten(p, V3(0, .145, -.205), (.090, .135, .020), .018), y - .235 - 3.0 * x ** 2, .02)
        rock = smin(rock, bahn, .030)
        u = np.clip((.290 - y) / .08, 0, 1)
        rock = rock - u * (.0120 * falte(x * 88 + 5 * y + ph[0]) + .0045 * falte(x * 190 - 9 * y + ph[1])) - (1 - u) * .0060 * falte(z * 85 + 60 * np.abs(x) + ph[2])
        rock = smax(rock, .030 + .008 * np.sin(x * 46 + ph[3]) - y, .010)
        d = smin(rock, kasten(p, V3(0, .13, .055), (.150, .13, .110), .012), .012)
        for s in (1, -1):
            d = smin(d, ell(p, V3(s * .074, .020, -.285), V3(.026, .020, .056)), .008)
        # freier, schlanker Oberkörper: Brustkorb, Taille, Schlüsselbein, Rippenbogen
        r = smin(ell(p, V3(0, .465, .005), V3(.092, .120, .068)), ell(p, V3(0, .335, .010), V3(.076, .110, .060)), .05)
        r = smin(r, kapsel(p, V3(-.095, .560, .008), V3(.095, .560, .008), .036), .045)
        m = np.stack([np.abs(x), y, z], 1)
        r = smin(r, ell(m, V3(.042, .505, -.050), V3(.042, .032, .020)), .020)
        r = smax(r, -kapsel(p, V3(0, .545, -.082), V3(0, .33, -.074), .006), .012)
        r = smax(r, -kapsel(m, V3(.012, .425, -.080), V3(.075, .375, -.050), .006), .014)
        d = smin(d, r, .012)
        # Mantel: liegt schwer auf beiden Schultern, vorn offen, die Ärmel weit und hinter den Unterarmen bis auf den Sitz fallend
        for s in (1, -1):
            sh, el, ha = self.arm[s]
            q = (p - sh) @ (el - sh)
            ae = kapsel(p, sh + V3(-s * .015, .008, .012), el + V3(0, -.008, .012), .054, .058) - .0055 * falte(q * 520 + 34 * z + ph[4])
            ae = smin(ae, kapsel(p, el + V3(0, -.010, .012), el + (ha - el) * .42 + V3(0, -.014, .012), .056, .046) - .004 * falte(x * 170 + ph[4]), .016)
            w = p - V3(s * .235, .315, .012)
            fall = kasten(rot_z(w, -s * .16), V3(0, 0, 0), (.066, .145, .020), .018) - .0100 * falte(x * 105 + 16 * y * s + ph[5]) - .003 * falte(x * 260 + ph[6])
            d = smin(d, smin(ae, fall, .035), .008)
            bahn = kapsel(p, V3(s * .072, .585, -.010), V3(s * .108, .315, -.050), .030, .040) - .0065 * falte(x * 190 + y * 26 * s + ph[6])
            d = smin(d, bahn, .006)
            d = smin(d, kapsel(p, el + (ha - el) * .3, ha, .024, .0165), .008)
            d = smin(d, hand(p / 1.15, ha / 1.15, V3(s * .80, .30, -.30), V3(-s * .20, -.55, .80), s, .12) * 1.15, .003)
        ru = kasten(p, V3(0, .43, .062), (.130, .17, .034), .028) - .0055 * falte(x * 110 + ph[7])
        d = smin(d, ru, .015)
        # Kopf mit langem, auf die Schultern fallendem Haar
        c = V3(0, .700, -.012)
        d = smin(d, kapsel(p, V3(0, .58, .010), c + V3(0, -.03, .008), .034, .030), .022)
        h = (p - c) / 1.08
        d = smin(d, feinkopf(h, 'apostel', ph[8]) * 1.08, .006)
        lo = falte(np.arctan2(x, -z - .012) * 13 + 3 * np.sin(y * 55 + ph[9])) * .0032
        return smin(d, kapsel(m, V3(.044, .705, .004), V3(.062, .578, -.018), .023, .019) - lo, .007)


class Engel(Heiliger):
    """Relieffigur mit eng angelegten, steil aufragenden Flügeln (Portal der Christuskirche Strehlen)"""

    nz, tris = 210, 6000

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.lo, self.hi = np.minimum(self.lo, V3(-.20, 0, -.3)), np.maximum(self.hi, V3(.20, 1.10, .20))

    def __call__(self, p):
        m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
        # Schwinge: oben gerundet über der Schulter, unten spitz an der Hüfte; Federreihen als flache Riefen
        q = rot_z(m - V3(.128, .80, -.040), .10)
        d = ell(q, V3(0, 0, 0), V3(.052, .285, .040))
        d = smin(d, kapsel(m, V3(.070, .840, -.030), V3(.120, 1.045, -.040), .030, .026), .03)
        d = d - .0045 * falte(m[:, 0] * 120 + 9 * m[:, 1]) * np.clip((.95 - m[:, 1]) / .1, 0, 1) - .003 * falte(m[:, 1] * 90 + 30 * m[:, 0])
        return smin(super().__call__(p), d, .010)


class Sitzadler:
    """aufgerichtet sitzender Adler mit angelegten Schwingen, blockhaft (Pfeileraufsätze der Christuskirche Strehlen); Höhe 1"""

    nz, tris = 130, 1800

    def __init__(self):
        self.lo, self.hi = V3(-.27, -.01, -.24), V3(.27, 1.01, .24)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        d = ell(p, V3(0, .42, .0), V3(.165, .37, .150)) - .006 * falte(y * 75 + 12 * np.abs(x))
        fl = ell(rot_z(m - V3(.165, .42, .02), .06), V3(0, 0, 0), V3(.060, .38, .135)) - .008 * falte(y * 42 + 20 * z)
        d = smin(d, fl, .012)
        d = smin(d, kapsel(p, V3(0, .70, -.01), V3(0, .87, -.02), .105, .085), .05)
        d = smin(d, ell(p, V3(0, .895, -.035), V3(.088, .095, .105)), .03)
        d = smin(d, kapsel(p, V3(0, .895, -.12), V3(0, .845, -.20), .036, .014), .015)
        d = smin(d, kapsel(m, V3(.075, .16, -.10), V3(.080, .03, -.14), .050, .040), .03)
        return smin(d, kasten(p, V3(0, .03, 0), (.22, .04, .19), .01), .01)


H = Heiliger


def knapp(fn, tris):
    """Figur mit eigener Dreieckszahl"""
    fn.tris = tris
    return fn


FIGUREN = {
    'ki_christus': Christus(),
    'ki_engel_l': Engel(41, 1, kopf='locken', mantel=1, armr=(V3(.165, .62, -.05), V3(.030, .70, -.16)), arml=(V3(-.18, .62, -.04), V3(-.30, .61, -.11)), schritt=.04, dreh=-.35),
    'ki_engel_r': Engel(42, -1, kopf='locken', mantel=-1, armr=(V3(.19, .61, -.05), V3(.31, .62, -.11)), arml=(V3(-.165, .59, -.05), V3(-.01, .62, -.17)), schritt=.05, dreh=.20),
    'ki_adler': Sitzadler(),
    'ki_heiliger': H(43, 1, kopf='bart', mantel=1),
    # Heilig-Geist-Kirche Blasewitz: weisende und mahnende Gestalt am Portal, Segnender im Westgiebel; nur Haltung und Größe nach Foto
    'ki_weisender': knapp(H(51, 1, kopf='bart', mantel=-1, armr=(V3(.17, .70, -.14), V3(.12, .63, -.40)), arml=(V3(-.18, .64, -.03), V3(-.05, .64, -.16)), schritt=.09), 6000),
    'ki_mahner': knapp(H(52, -1, kopf='bart', mantel=1, armr=(V3(.17, .92, .02), V3(.12, 1.17, -.01)), arml=(V3(-.17, .62, -.13), V3(-.02, .66, -.18)), schritt=.06), 6000),
    'ki_segnender': knapp(H(53, 1, kopf='bart', mantel=1, armr=(V3(.19, .62, -.03), V3(.25, .50, -.17)), arml=(V3(-.19, .62, -.03), V3(-.25, .50, -.17))), 6000),
}
