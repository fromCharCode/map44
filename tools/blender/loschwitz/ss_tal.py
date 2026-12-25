"""Talstation der Standseilbahn am Körnerplatz: Halle mit gewölbtem Wellblechdach auf schrägen Stützen, Kassenhaus, Bahnsteig links.

Aufruf: python ss_tal.py. Grundriss aus LoD2, Dach aus DOM1 (Scheitel 11,9 bis 14,6 m), Formen nach Fotos von 2024 und 2025.
"""
import os

import numpy as np

from bau import UP, gelaender, hallendach, leuchten, schrift, st, zwischen
from lib import Netz, eins, kasten_profil, schreibe, v
from sb_tal import laengsmauer, streifen, winkel
from ss_achse import ZIEL, boden, lage, so
from ss_strecke import schraegmauer

T0, T1, QL, QR = -6.4, 16.7, -4.55, 3.35
STEIG = 0.44          # Bahnsteigkante über Schiene


def steig(t):
    """Bahnsteig links: vom Vorplatz eine Rampe hinauf, dann parallel zum Gleis"""
    return float(np.interp(t, [-6.0, 1.2, 1.3], [so(-6.0) + 0.02, so(1.2) + STEIG, so(1.3) + STEIG])) if t < 1.3 else so(t) + STEIG


def hang(t):
    return float(np.ceil((max(boden(t + d, -5.6) for d in (-1, 0, 1)) + 0.3) / 0.3) * 0.3)


def kasse(n, stufe):
    """Kassenhaus: weißer Sockel, umlaufende Scheiben, schräg auskragende gelbe Blende"""
    p, f, q = lage(-0.6)
    b = so(-0.6) - 0.05
    m = winkel(-0.6, 3.1, 0)
    e = lambda x, z, y: m + q * x + f * z + UP * (b + y)          # noqa: E731
    r = [(-1.05, -1.4), (0.95, -1.4), (0.95, 1.4), (-1.05, 1.4)]
    n.quader("PutzHell", e(-0.05, 0, 0.45), (2.0, 1.3, 2.8), q, UP, st(0.2, 0.0), ohne=("-y",))
    n.quader("GlasHaus" if stufe < 2 else "GlasFern", e(-0.05, 0, 1.6), (1.92, 1.05, 2.72), q, UP, (1, 0, 0.05, 1), ohne=("-y", "+y"))
    for i in range(4):
        (x0, z0), (x1, z1) = r[i], r[(i + 1) % 4]
        u = lambda x, z, y, k: e(x + np.sign(x) * k, z + np.sign(z) * k, y)          # noqa: E731
        a = [u(x0, z0, 2.05, 0.0), u(x1, z1, 2.05, 0.0), u(x1, z1, 2.85, 0.35), u(x0, z0, 2.85, 0.35)]
        nn = np.cross(a[1] - a[0], a[2] - a[0])
        aus = (a[0] + a[1]) / 2 - e(-0.05, 0, 2.05)
        n.vieleck("Kassengelb", a if nn @ aus > 0 else a[::-1], (1, 0, 0.3, 1))
        if stufe < 2:
            n.stab("Eisengrau", e(x0 * 0.96, z0 * 0.96, 1.05), e(x0 * 0.96, z0 * 0.96, 2.10), kasten_profil(0.09, 0.09), f, enden=False)
    n.vieleck("Wellblech", [e(x + np.sign(x) * 0.35, z + np.sign(z) * 0.35, 2.85) for x, z in r][::-1] if np.cross(q, f)[1] > 0 else [e(x + np.sign(x) * 0.35, z + np.sign(z) * 0.35, 2.85) for x, z in r], st(0.3, 0.0))
    n.vieleck("Dunkel", [e(x, z, 2.05) for x, z in r] if np.cross(q, f)[1] > 0 else [e(x, z, 2.05) for x, z in r][::-1], st(0.4, 0.0))
    if stufe < 2:
        # gelbe Säule und Aushang daneben
        tief = min(boden(-2.5, 4.8), boden(-2.5, 5.4)) - 0.1 - b          # das Gelände liegt hier tiefer als die Halle
        n.quader("Kassengelb", e(1.95, -1.9, (1.9 + tief) / 2), (0.62, 1.9 - tief, 0.34), q, UP, (1, 0, 0.3, 1))
        n.quader("PutzHell", e(1.95, -2.08, 1.10), (0.48, 1.1, 0.02), q, UP, st(0.1, 0.0))


def halle(n, stufe):
    ts = list(np.linspace(-6.0, 1.3, 3)) + list(np.linspace(1.3, 16.9, 5 if stufe < 2 else 2))[1:]
    # Bahnsteig mit Kante, rechts der tiefere Gang, vor dem Gleis der Vorplatz
    streifen(n, "Bahnsteig", ts, -4.6, -1.32, steig, st(0.45, 0.0))
    streifen(n, "Bahnsteig", ts, 1.32, 3.7, lambda t: so(t) + (0.02 if t < 1 else 0.10), st(0.5, 0.0))
    streifen(n, "Bahnsteig", [-6.0, -3.0, 0.4], -1.34, 1.34, lambda t: so(t) + 0.02, st(0.5, 0.0))
    if stufe < 2:
        schraegmauer(n, "Beton", [-5.8, 1.25, 9.0, 16.9], -1.42, 0.18, lambda t: so(t) - 0.5, lambda t: steig(t) - 0.09, st(0.4, 0.0), None)
        n.zug("PutzHell", [winkel(t, -1.45, steig(t) + 0.004) for t in (1.3, 9.0, 16.8)], kasten_profil(0.10, 0.012), farbe=st(0.1, 0.0))
    # Hangmauer bis an das Nachbarhaus (Weg -7,2), am unteren Ende um die Ecke geführt
    platte = "Werkstein" if stufe < 2 else None
    laengsmauer(n, "Bruchstein", np.linspace(-7.9, 17.0, 11 if stufe < 2 else 5), -4.85, 0.5, lambda t: so(t) - 0.9, hang, st(0.55), platte)
    yo, yu = hang(-7.0), so(-7.9) - 0.9
    n.quader("Bruchstein", winkel(-7.65, -5.72, (yo + yu) / 2), (1.26, yo - yu, 0.5), lage(-7.65)[2], UP, st(0.55), ohne=("-y",))
    if platte:
        n.quader(platte, winkel(-7.65, -5.72, yo + 0.05), (1.26, 0.10, 0.62), lage(-7.65)[2], UP, st(0.55, 0.0))
    # Bordstein vor der Platte
    n.quader("Granit", winkel(-6.08, -0.45, so(-6.0) - 0.23), (8.3, 0.5, 0.20), lage(-6.0)[2], UP, st(0.4, 0.0), ohne=("-y",))
    schraegmauer(n, "Beton", np.linspace(2.0, 16.9, 5 if stufe < 2 else 3), 3.75, 0.25, lambda t: min(boden(t, 4.4), so(t)) - 0.6, lambda t: so(t) + 0.10, st(0.5, 0.0), None)
    # Dach
    binder = [-5.9, -1.5, 2.9, 7.3, 11.7, 16.2]
    p, al, R = hallendach(n, lage, T0, T1, QL, QR, 11.95, 0.122, 1.62, stufe, "StahlDunkel", "Wellblech", "Wellblech", binder if stufe < 2 else binder[::3], [], None)
    for t in binder:
        for s, a, qf in ((-1, -al, -3.75), (1, al, 2.75)):
            kopf = p(t, a, -0.20)
            f = winkel(t, qf if t > 1.0 or s < 0 else 3.3, (steig(t) if s < 0 else so(t)) - 0.05)
            n.stab("StahlDunkel", f, kopf, kasten_profil(0.20, 0.20), lage(t)[1], enden=False)
            if stufe < 2:
                n.stab("StahlDunkel", f + (kopf - f) * 0.45, p(t, a * 0.62, -0.50), kasten_profil(0.10, 0.10), lage(t)[1], enden=False)
                n.quader("StahlDunkel", f + UP * 0.08, (0.42, 0.05, 0.42), lage(t)[2], UP)
    leuchten(n, p, lage, (-3.7, 0.7, 5.1, 9.5, 13.9), stufe)
    if stufe < 2:
        # Schriftkasten unter dem ersten Binder, lesbar vom Vorplatz
        c, f = p(-5.9, 0, -1.25), lage(-5.9)[1]
        n.quader("Kassengelb", c, (2.3, 0.50, 0.12), lage(-5.9)[2], UP, (1, 0, 0.3, 1))
        if stufe == 0:
            r = np.array([-f[2], f[0]]) / np.hypot(f[0], f[2])
            R, _ = zwischen(c[[0, 2]] - r * 1.15, c[[0, 2]] + r * 1.15)
            schrift(n, "Schwarz", R, "STANDSEILBAHN", 0.10, 2.20, c[1] - 0.12, c[1] + 0.12, -0.062, 0.032, 0.012)
    kasse(n, stufe)
    if stufe < 2:
        gelaender(n, "StahlDunkel", [winkel(t, 3.75, so(t) + 0.10) for t in (2.0, 9.0, 16.8)], 1.05, 1.9, 0.14, stufe)
        gelaender(n, "StahlDunkel", [winkel(0.35, q, so(0.35)) for q in (-1.35, 1.35)], 1.05, 1.3, 0.14, stufe)
        gelaender(n, "StahlDunkel", [winkel(t, 1.38, so(t) + 0.02) for t in (0.4, 6.0)], 1.05, 1.9, 0.14, stufe)
        gelaender(n, "StahlDunkel", [winkel(13.4, q, steig(13.4)) for q in (-3.6, -1.5)], 1.05, 1.0, 0.14, stufe)
        # Prellbock
        for s in (-1, 1):
            n.quader("StahlDunkel", winkel(0.75, s * 0.55, so(0.75) + 0.28), (0.28, 0.42, 0.45), lage(0.75)[2], UP)
        n.quader("Schwelle", winkel(0.95, 0, so(0.95) + 0.36), (1.6, 0.24, 0.14), lage(0.95)[2], UP, (1, 0, 0.5, 1))


def main():
    k = {}
    for stufe, nm in enumerate(("nah", "mittel", "fern")):
        n = Netz()
        halle(n, stufe)
        k["sshalle_tal_" + nm] = n
    n = Netz()
    halle(n, 2)
    k["sshalle_tal_kollision"] = n
    schreibe(os.path.join(ZIEL, "ss_tal.glb"), k)


if __name__ == "__main__":
    main()
