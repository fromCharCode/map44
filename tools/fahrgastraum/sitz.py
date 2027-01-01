"""Fahrgastsitz für Bahn und Bus aus der Nähe: gepolsterte Einlage in einer abgerundeten Schale, breiter Haltebügel über der Lehne.
Form und Maße nach Fotos der Dresdner Stadtbahnwagen: Stoff bis knapp unter die Oberkante, Lehne mit Polster 4,5 cm dick.

Aufruf: python sitz.py [vorschau.png], schreibt godot/assets/models/props/fahrgastsitz.glb. Nullpunkt auf dem Boden unter der Sitzmitte,
Blick nach -z, Sitzfläche 0,455 m hoch. UV.x = Teilnummer, UV.y = Verdeckung wie in tram_inner.gdshader (Stoff 2, Schale 3, Bügel 13).
scripts/fahrgaeste.gd stellt ihn an die Stelle der einfachen Sitze des Wagens, solange man mitfährt oder an der Tür steht.
"""
import os
import sys

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "../blender/loschwitz"))
from lib import Netz, eins, schreibe  # noqa: E402

ZIEL = os.path.join(HIER, "../../godot/assets/models/props/fahrgastsitz.glb")
STOFF, SCHALE, BUEGEL = 2, 3, 13
# Längsschnitt der Schale auf der Sitzseite (z nach hinten, y hoch), dazu die Schalendicke
SCHNITT = np.array([(-0.222, 0.372, 0.020), (-0.229, 0.402, 0.026), (-0.214, 0.431, 0.034), (-0.165, 0.443, 0.040), (-0.060, 0.441, 0.042), (0.060, 0.430, 0.042), (0.140, 0.428, 0.042),
                    (0.190, 0.455, 0.042), (0.212, 0.520, 0.038), (0.226, 0.620, 0.034), (0.243, 0.760, 0.031), (0.260, 0.890, 0.030), (0.274, 0.985, 0.030), (0.280, 1.025, 0.028)])
HALB = 0.216


def kurve(p):
    """Catmull-Rom durch die Stützpunkte -> dicht besetzte Linie und ihre Länge bis zu jedem Punkt"""
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    fein = []
    for i in range(1, len(q) - 2):
        for t in np.linspace(0, 1, 24, endpoint=False):
            a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]
            fein.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    fein = np.array(fein + [p[-1]])
    return fein, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fein[:, :2], axis=0), axis=1))])


def gitter(netz, teil, P, ao, zu=False, N=None):
    """Punktgitter [Ring, Spalte] als glatt schattierte Fläche, zu = letzte Spalte schließt an die erste an"""
    a, b = P.shape[:2]
    if N is None:
        N = np.zeros_like(P)
        for i in range(a - 1):
            for j in range(b if zu else b - 1):
                k = (j + 1) % b
                n = np.cross(P[i, k] - P[i, j], P[i + 1, j] - P[i, j]) + np.cross(P[i + 1, j] - P[i + 1, k], P[i, k] - P[i + 1, k])
                for q in ((i, j), (i, k), (i + 1, j), (i + 1, k)):
                    N[q] += n
        N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    e, uv, nn = [], [], []
    for i in range(a - 1):
        for j in range(b if zu else b - 1):
            k = (j + 1) % b
            for q in ((i, j), (i, k), (i + 1, k), (i, j), (i + 1, k), (i + 1, j)):
                e.append(P[q])
                nn.append(N[q])
                uv.append((teil + 0.5, 1.0 - ao[q]))
    netz._rein("TramInner", e, nn, uv, np.ones((len(e), 4)))


LINIE, LANG = kurve(SCHNITT)
ENDE = LANG[-1]
KEHLE = 0.43                      # hier geht der Sitz in die Lehne über


def rahmen(s):
    """Ort, Normale und Dicke an den Stellen s der Längslinie"""
    M = np.stack([np.interp(s, LANG, LINIE[:, k]) for k in range(3)], 1)
    a, b = (np.stack([np.interp(np.clip(s + d, 0, ENDE), LANG, LINIE[:, k]) for k in range(2)], 1) for d in (-0.006, 0.006))
    t = (b - a) / np.linalg.norm(b - a, axis=1, keepdims=True)
    return M[:, :2], np.stack([-t[:, 1], t[:, 0]], 1), M[:, 2]


def teilung(von, bis, r0, r1):
    """Stellen entlang der Linie: an den runden Ecken und in der Kehle dicht, dazwischen weit"""
    w = np.linspace(0, np.pi / 2, 7)
    mitte = np.concatenate([np.linspace(von + r0, von + r0 + 0.075, 5)[1:], np.linspace(von + r0 + 0.075, KEHLE - 0.09, 5)[1:], np.linspace(KEHLE - 0.09, KEHLE + 0.10, 9)[1:], np.linspace(KEHLE + 0.10, bis - r1, 7)[1:-1]])
    return np.concatenate([von + r0 * (1 - np.cos(w)), mitte, (bis - r1 * (1 - np.cos(w)))[::-1]])


def breite(s, von, bis, h, r0, r1):
    """Halbe Breite mit runden Ecken der Halbmesser r0 (vorn) und r1 (oben)"""
    a, b = np.clip(s - von, 0, r0), np.clip(bis - s, 0, r1)
    return h - (r0 - np.sqrt(np.maximum(r0 * r0 - (r0 - a) ** 2, 0.0))) - (r1 - np.sqrt(np.maximum(r1 * r1 - (r1 - b) ** 2, 0.0)))


def sitz():
    m = Netz()
    s = teilung(0.0, ENDE, 0.030, 0.055)
    M, n, dick = rahmen(s)
    # Die Eckrundung läuft bis ans Ende der Kappe durch, sonst stünde dort ein schmaler Steg über
    vorn_, oben_ = -dick[0] * 0.5, ENDE + dick[-1] * 0.5
    H = breite(s, vorn_, oben_, HALB, 0.034, 0.060)

    def knick(s):
        return np.exp(-((s - KEHLE) / 0.05) ** 2)

    def schuessel(a):
        return 0.016 * (a / HALB) ** 2                         # die Seiten stehen etwas hoch

    def ort(i, x, e):
        return (x, M[i, 1] + n[i, 1] * e, M[i, 0] + n[i, 0] * e)

    # Schale: einmal ganz herum, vorn mit Rand neben dem Polster
    ringe, ao = [], []
    for i in range(len(s)):
        h, d = H[i], dick[i]
        r = d * 0.5
        vorn = [(x * (h - r), schuessel(x * (h - r))) for x in np.linspace(-1, 1, 5)]
        rand = schuessel(h - r)
        re = [(h - r + r * np.sin(w), rand - r + r * np.cos(w)) for w in np.linspace(0, np.pi, 7)[1:]]
        hinten = [(x * (h - r), rand - 2 * r - 0.015 * (1 - x * x)) for x in np.linspace(1, -1, 7)[1:]]
        li = [(-x, e) for x, e in re[::-1][1:]]
        loop = vorn + re + hinten + li
        ringe.append([ort(i, x, e) for x, e in loop])
        ao.append([(0.9 - 0.35 * knick(s[i])) if k < 5 else 0.85 for k in range(len(loop))])
    # Enden zu einem runden Rand zusammenziehen
    def kappe(i, richtung):
        t = np.array([0.0, -n[i, 0], n[i, 1]]) * richtung       # in Laufrichtung der Linie
        R = np.array(ringe[i])
        mitte = np.array(ort(i, 0.0, -dick[i] * 0.5 + 0.006))
        aus = []
        for w in np.linspace(0, np.pi / 2, 5)[1:]:
            q = R.copy()
            quer = np.array([0.0, n[i, 1], n[i, 0]])
            tief = (R - mitte) @ quer
            q += quer[None] * (-(tief * (1 - np.cos(w))))[:, None]
            weit = np.sin(w) * dick[i] * 0.5
            q[:, 0] *= breite(np.array([ENDE + weit if richtung > 0 else -weit]), vorn_ - 0.002, oben_ + 0.002, HALB, 0.034, 0.060)[0] / H[i]
            aus.append(q + t[None] * np.sin(w) * dick[i] * 0.5)
        return aus
    alle = [q for q in kappe(0, -1.0)[::-1]] + [np.array(r) for r in ringe] + kappe(len(s) - 1, 1.0)
    AO = np.array([ao[0]] * 4 + ao + [ao[-1]] * 4)
    gitter(m, SCHALE, np.array(alle)[:, ::-1], AO[:, ::-1], True)
    # Polster: liegt im Rand der Schale, am Saum läuft es in einer schmalen Fuge aus
    von, bis = 0.022, ENDE - 0.052
    s = teilung(von, bis, 0.030, 0.042)
    M, n, _ = rahmen(s)
    H = breite(s, von, bis, HALB - 0.020, 0.030, 0.042)
    innen = np.array([0.0, 0.004, 0.010, 0.016, 0.021, 0.030, 0.060, 0.115])          # Abstand vom Saum
    hoehe = np.array([-0.004, 0.0045, 0.0075, 0.0092, 0.0102, 0.0118, 0.0150, 0.0165])
    P, A = [], []
    for i, q in enumerate(s):
        rand = np.minimum(innen, H[i] * np.linspace(0, 0.9, len(innen)) if H[i] < 0.125 else innen)
        # auch zu den Enden hin fällt das Polster zur Fuge ab
        laengs = min(q - von, bis - q)
        e = np.minimum(hoehe, np.interp(laengs, innen, hoehe))
        x = np.concatenate([-(H[i] - rand), (H[i] - rand)[::-1]])
        e = np.concatenate([e, e[::-1]]) - 0.004 * knick(q) * (np.abs(x) < H[i] - 0.025)
        P.append([ort(i, a, schuessel(a) + b) for a, b in zip(x, e)])
        naht = np.minimum(np.concatenate([innen, innen[::-1]]), laengs)
        A.append((1.0 - 0.55 * np.exp(-(naht / 0.004) ** 2)) * (1.0 - 0.45 * knick(q)))
    gitter(m, STOFF, np.array(P)[:, ::-1], np.array(A)[:, ::-1])
    # Haltebügel: aus den Ecken der Schale schräg nach innen und gerade über die ganze Breite, flaches Oval
    o, z0 = LINIE[-1, 1], LINIE[-1, 0] + 0.012
    ecke = np.array([(-0.196, -0.070), (-0.194, -0.030), (-0.187, 0.010), (-0.175, 0.040), (-0.160, 0.058), (-0.140, 0.066), (-0.105, 0.068)])
    weg = np.array([(x, o + y, z0) for x, y in ecke] + [(-x, o + y, z0) for x, y in ecke[::-1]])
    R, N = [], []
    for i, p in enumerate(weg):
        t = eins(weg[min(i + 1, len(weg) - 1)] - weg[max(i - 1, 0)])
        u = np.array([0.0, 0.0, 1.0])
        w = np.cross(t, u)
        ww = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        R.append([p + 0.0105 * np.cos(a) * u + 0.0145 * np.sin(a) * w for a in ww])
        N.append([eins(np.cos(a) / 0.0105 * u + np.sin(a) / 0.0145 * w) for a in ww])
    gitter(m, BUEGEL, np.array(R), np.full((len(weg), 16), 0.95), True, np.array(N))
    return m


def vorschau(netz, pfad):
    sys.path.insert(0, os.path.join(HIER, "../peds"))
    import sitzen
    from haltung import mm, rx, ry
    from PIL import Image
    W, HO = 620, 760
    sitzen.MASS = 560.0
    bild = np.full((HO, W * 3, 3), 225, np.uint8)
    P, N, U, _ = (np.concatenate([t[k] for t in netz.teile["TramInner"]]) for k in range(4))
    f = {2: np.array((40, 55, 130)), 3: np.array((120, 124, 130)), 13: np.array((60, 64, 70))}
    for i, (gier, nick) in enumerate(((215.0, 25.0), (30.0, 15.0), (270.0, 5.0))):
        R = np.array(mm(rx(nick), ry(gier)))
        X = (P - (0, 0.72, 0)) @ R.T
        n = N @ R.T
        tief, aus = np.full((HO, W), -1e9), np.full((HO, W, 3), 225, np.uint8)
        L = eins(np.array((0.5, 0.8, 0.6)))
        for k in range(0, len(X), 3):
            p = np.stack([W / 2 + X[k:k + 3, 0] * 700, HO * 0.5 - X[k:k + 3, 1] * 700], 1)
            x0, y0 = np.maximum(p.min(0).astype(int), 0)
            x1, y1 = np.minimum(p.max(0).astype(int) + 1, (W - 1, HO - 1))
            d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
            if d >= -1e-9 or x1 < x0 or y1 < y0:               # Rückseiten weglassen, so fallen falsche Umläufe auf
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            a = ((gx - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (gy - p[0, 1])) / d
            b = ((p[1, 0] - p[0, 0]) * (gy - p[0, 1]) - (gx - p[0, 0]) * (p[1, 1] - p[0, 1])) / d
            z = X[k, 2] + a * (X[k + 1, 2] - X[k, 2]) + b * (X[k + 2, 2] - X[k, 2])
            m = (a >= -0.01) & (b >= -0.01) & (a + b <= 1.01) & (z > tief[y0:y1 + 1, x0:x1 + 1])
            nn = n[k] + a[..., None] * (n[k + 1] - n[k]) + b[..., None] * (n[k + 2] - n[k])
            nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-9)
            hell = (0.3 + 0.7 * np.maximum(nn @ L, 0)) * (1 - U[k, 1] * 0.8)
            tief[y0:y1 + 1, x0:x1 + 1][m] = z[m]
            aus[y0:y1 + 1, x0:x1 + 1][m] = (f[int(U[k, 0])] * hell[..., None])[m].astype(np.uint8)
        bild[:, i * W:(i + 1) * W] = aus
    Image.fromarray(bild).save(pfad)


if __name__ == "__main__":
    s = sitz()
    schreibe(ZIEL, {"Sitz": s})
    if len(sys.argv) > 1:
        vorschau(s, sys.argv[1])
