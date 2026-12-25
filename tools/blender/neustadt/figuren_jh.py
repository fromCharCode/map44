"""Zwei kleine Bildhauerarbeiten am Jägerhof: Wappenstein vor dem Giebel und Tier im Schlussstein des Portals.

Belegt: Lage, Größe und Umriss beider Stücke aus Fotos (Wappen auch aus dem Aufriss bei Gurlitt 1903). Angenommen: das Wappenbild, das auf
keinem Foto lesbar ist und deshalb nur als flache Teilung angedeutet wird, und die Tierart; gezeigt wird ein schreitender Löwe.
"""
import numpy as np
from figuren import smin
from leiblib import V3, kapsel, ell

FIG = {}


def _rel(P, s, y, d):
    """Punkt aus Wandmaßen: s nach rechts von außen gesehen, y hoch, d vor die Wand. Die Figur blickt nach -z, rechts ist deshalb -x"""
    return np.array([-s, y, -d])


def wappen(P):
    x, y, z = -P[..., 0], P[..., 1], -P[..., 2]
    # ovaler gewölbter Schild
    r = np.sqrt((x / .135) ** 2 + ((y + .01) / .20) ** 2)
    schild = np.maximum((r - 1) * .13, z - (.075 - .035 * np.clip(r, 0, 1.2) ** 2))
    schild = np.maximum(schild, -.03 - z)
    teil = np.minimum(np.abs(x), np.abs(y - .02)) - .006      # angedeutete Teilung des Felds
    schild = np.maximum(schild, .004 - np.maximum(teil, .062 - z - .03 * r))
    rand = np.sqrt(((r - 1.06) * .14) ** 2 + (z - .045) ** 2) - .020
    f = np.minimum(schild, rand)
    grund = np.maximum(np.maximum(np.abs(x) - .215, np.abs(y) - .30), np.abs(z - .005) - .018) - .004
    f = np.minimum(f, grund)
    for q in (-1, 1):                                          # Rollwerk um den Schild
        for a, b, c in (((.17, .20), (.21, .10), .030), ((.21, .10), (.165, .0), .024), ((.165, .0), (.21, -.10), .024), ((.21, -.10), (.13, -.22), .028), ((.10, .27), (.17, .20), .030), ((.13, -.22), (.03, -.275), .026)):
            f = smin(f, kapsel(P, _rel(P, q * a[0], a[1], .035), _rel(P, q * b[0], b[1], .035), c), .012)
        f = np.minimum(f, ell(P, _rel(P, q * .19, .215, .045), (.034, .034, .030)))
        f = np.minimum(f, ell(P, _rel(P, q * .185, -.155, .045), (.030, .030, .026)))
    for s, h in ((-.07, .255), (0, .275), (.07, .255)):        # Krone
        f = smin(f, ell(P, _rel(P, s, h, .05), (.026, .030, .024)), .008)
    f = smin(f, kapsel(P, _rel(P, -.09, .222, .045), _rel(P, .09, .222, .045), .018), .008)
    return f


wappen.lo, wappen.hi, wappen.tris, wappen.nz = V3(-.27, -.34, -.12), V3(.27, .34, .06), 4200, 170
FIG['jh_wappen'] = wappen


def tier(P):
    R = lambda s, y, d: _rel(P, s, y, d)
    K = lambda a, b, r: kapsel(P, R(*a), R(*b), r)
    k = .018
    f = K((-.13, .015, .035), (.12, .005, .035), .055)         # Rumpf
    f = smin(f, ell(P, R(-.13, .03, .035), (.075, .072, .05)), k)
    f = smin(f, K((-.16, .05, .04), (-.20, .085, .05), .050), k)      # Hals mit Mähne
    f = smin(f, ell(P, R(-.215, .10, .055), (.048, .045, .040)), .012)
    f = smin(f, K((-.235, .09, .06), (-.275, .075, .06), .022), .010)
    for a in ((-.20, .145), (-.235, .14)):
        f = smin(f, ell(P, R(a[0], a[1], .06), (.012, .018, .012)), .006)
    for x0, x1, x2, d in ((-.17, -.215, -.20, .055), (-.12, -.10, -.125, .025), (.08, .10, .075, .055), (.13, .165, .15, .025)):
        f = smin(f, K((x0, -.02, d), (x1, -.075, d), .026), .014)
        f = smin(f, K((x1, -.075, d), (x2, -.125, d), .018), .010)
        f = smin(f, K((x2, -.128, d), (x2 - .035, -.132, d), .015), .008)
    Q = [(.165, .02), (.215, .045), (.225, .095), (.19, .125), (.205, .155)]                  # Schweif
    for a, b in zip(Q, Q[1:]):
        f = smin(f, K((*a, .03), (*b, .03), .013), .008)
    f = smin(f, ell(P, R(.21, .165, .03), (.022, .026, .018)), .008)
    return f


tier.lo, tier.hi, tier.tris, tier.nz = V3(-.28, -.18, -.13), V3(.32, .22, .05), 2600, 150
FIG['jh_tier'] = tier
