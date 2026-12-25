"""Karyatiden am Haus Neumarkt 13: zwei Gewandfiguren, die auf den Pfeilerkapitellen stehen und die Balkonkonsolen tragen."""
import numpy as np
from figuren import V3, smin, kapsel, ell, kasten, Heiliger


class Karyatide(Heiliger):
    """Gewandfigur mit Polster auf dem Kopf und quer über die Hüfte gezogenem Tuch"""

    def __init__(self, seed, seite, armr, arml, kopf):
        super().__init__(seed, seite, armr, arml, kopf, mantel=0, schritt=.03, dreh=.05 * seite)
        self.hi[1] = 1.09

    def __call__(self, p):
        d = super().__call__(p)
        s = self.s
        # Tuch: schräger Wulst mit Falten von der einen Hüfte zum anderen Knie
        for i, (y0, y1) in enumerate(((.55, .50), (.50, .42), (.45, .33), (.39, .25))):
            a, m, e = V3(-s * .135, y0, -.02), V3(s * .01, (y0 + y1) / 2 - .025, -.128 + .004 * i), V3(s * .135, y1, -.02)
            d = smin(d, smin(kapsel(p, a, m, .024, .020), kapsel(p, m, e, .020, .024), .02), .018)
        d = smin(d, kapsel(p, V3(-s * .150, .56, -.01), V3(-s * .165, .28, -.02), .034, .022), .02)      # herabfallendes Ende
        # Haarkranz, Tragpolster und Deckplatte
        h = p - V3(s * .018, .925, -.012)
        d = smin(d, np.maximum(ell(h, V3(0, .016, .010), V3(.060, .064, .060)), -(h[:, 2] + .026)), .008)
        r = np.hypot(h[:, 0], h[:, 2] * 1.05)
        d = smin(d, np.maximum(np.abs(r - .030) - .030, np.abs(h[:, 1] - .078) - .014) - .008, .010)
        d = np.minimum(d, kasten(p, V3(0, 1.052, -.006), (.105, .020, .095), .006))
        d = np.minimum(d, kasten(p, V3(0, .008, -.02), (.150, .012, .125), .004))
        return d


FIG = {
    'vi_kary_a': Karyatide(611, 1, (V3(.170, .600, -.03), V3(.060, .640, -.150)), (V3(-.190, .590, .00), V3(-.165, .440, -.07)), 'locken'),
    'vi_kary_b': Karyatide(612, -1, (V3(.175, .600, -.02), V3(-.020, .575, -.155)), (V3(-.175, .600, -.02), V3(.030, .600, -.150)), 'locken'),
}
