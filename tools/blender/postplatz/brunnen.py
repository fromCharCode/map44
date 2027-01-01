"""Wasserbecken "Bastion Saturn" auf dem Postplatz: schräg abfallende Steinfläche, die ins Wasser läuft, am tiefen Ende eine helle Mauer mit Speiern.

    python brunnen.py

Belege: Lage und Umriss aus dem Orthophoto 2025/26, Aufbau nach einem frei lizenzierten Foto von 2022. Nullpunkt: Mitte des Beckens auf Platzhöhe.
Annahme: Das Gelände ist hier nicht ausgeschnitten, deshalb liegt das Becken nicht vertieft, sondern hinter einer 28 cm hohen Kante.
"""
from grund import *  # noqa: F403
from grund import UP, ZIEL, Netz, eins, f, np, schreibe, v

M = np.array([157.2, -112.0])
# innere Ecken: Nordost, Südost, Südwest, Nordwest
ECK = np.array([[160.1, -121.2], [163.1, -113.9], [154.3, -102.8], [151.3, -110.2]]) - M
H = 0.28


def aussen(p, t):
    """Umriss um t nach außen versetzt"""
    r = []
    for i in range(4):
        a, b, c = p[i - 1], p[i], p[(i + 1) % 4]
        d0, d1 = (b - a) / np.hypot(*(b - a)), (c - b) / np.hypot(*(c - b))
        n0, n1 = np.array([d0[1], -d0[0]]), np.array([d1[1], -d1[0]])
        if n0 @ (b - p.mean(axis=0)) < 0:
            n0, n1 = -n0, -n1
        r.append(b + (n0 + n1) / (1 + n0 @ n1) * t)
    return np.array(r)


def becken(stufe):
    n = Netz()
    A, B = aussen(ECK, 0.95), aussen(ECK, 0.45)
    for i in range(4):
        j = (i + 1) % 4
        for p, q, ya, yb, c in ((A, A, -0.25, H * 0.5, f(0.8, 0.5)), (A, B, H * 0.5, H * 0.5, f(1, 0.35)), (B, B, H * 0.5, H, f(0.8, 0.45)), (B, ECK, H, H, f(1, 0.3))):
            w = [v(p[i][0], ya, p[i][1]), v(p[j][0], ya, p[j][1]), v(q[j][0], yb, q[j][1]), v(q[i][0], yb, q[i][1])]
            aus = eins(v(*(p[i] + p[j])[[0]], 0, (p[i] + p[j])[1])) if ya != yb else UP
            n.vieleck("Beckenstein", w if np.cross(w[1] - w[0], w[2] - w[0]) @ aus > 0 else w[::-1], c, [(x[0], x[2]) if ya == yb else (np.hypot(x[0], x[2]), x[1]) for x in (w if np.cross(w[1] - w[0], w[2] - w[0]) @ aus > 0 else w[::-1])])
    # helle Schrägfläche: am Nordwestrand auf Kantenhöhe, an der Mauer im Südosten am tiefsten. 0 = Nordwestseite, 1 = Südostseite
    NW, SO = (ECK[3], ECK[0]), (ECK[2], ECK[1])
    P = lambda s, t, y: v(*((NW[0] * (1 - s) + NW[1] * s) * (1 - t) + (SO[0] * (1 - s) + SO[1] * s) * t)[[0]], y, ((NW[0] * (1 - s) + NW[1] * s) * (1 - t) + (SO[0] * (1 - s) + SO[1] * s) * t)[1])       # noqa: E731
    tief, ufer = 0.05, 0.36
    yb = lambda t: H - 0.02 - (H - 0.02 - tief) * t                                                 # noqa: E731
    w = [P(0, 0, yb(0)), P(1, 0, yb(0)), P(1, 1, yb(1)), P(0, 1, yb(1))]
    w = w if np.cross(w[1] - w[0], w[2] - w[0])[1] > 0 else w[::-1]
    n.vieleck("Beckenplatten", w, f(1, 0.3, 0, 1), [(x[0], x[2]) for x in w])
    y = yb(ufer)
    w = [P(0, ufer, y), P(1, ufer, y), P(1, 1, y), P(0, 1, y)]
    w = w if np.cross(w[1] - w[0], w[2] - w[0])[1] > 0 else w[::-1]
    n.vieleck("Beckenwasser", w, (1, 1, 1, 1), [(x[0], x[2]) for x in w], UP)
    # Mauer aus hellem Sandstein mit fünf Speiern
    a, b = P(0, 1, 0), P(1, 1, 0)
    u = eins(b - a)
    q = np.cross(u, UP)
    innen = q if q @ (P(0.5, 0.5, 0) - P(0.5, 1, 0)) > 0 else -q
    L = float(np.linalg.norm(b - a))
    n.quader("Beckenmauer", (a + b) / 2 - innen * 0.20 + UP * 0.32, (L + 0.7, 0.86, 0.50), u, UP, f(1, 0.3, 0, 1), ("-y",))
    if stufe < 2:
        for s in np.linspace(0.2, 0.8, 5):
            m = a + (b - a) * s + UP * 0.52 + innen * 0.04
            n.rohr("Banksitz", [m, m + innen * 0.16], 0.045, 8 if stufe == 0 else 5, farbe=f())
            bahn = [m + innen * (0.16 + 0.42 * t) - UP * (0.52 - y) * t * t * 0.96 for t in np.linspace(0, 1, 6 if stufe == 0 else 3)]
            n.rohr("Speierwasser", bahn, 0.028, 5 if stufe == 0 else 3, enden=False, farbe=(1, 1, 1, 1))
    return n


def kollision():
    n = Netz()
    A = aussen(ECK, 0.45)
    for i in range(4):
        j = (i + 1) % 4
        n.vieleck("K", [v(A[i][0], -0.2, A[i][1]), v(A[j][0], -0.2, A[j][1]), v(A[j][0], H, A[j][1]), v(A[i][0], H, A[i][1])])
    n.vieleck("K", [v(p[0], H - 0.12, p[1]) for p in A], f(), None, UP)
    a, b = v(ECK[2][0], 0, ECK[2][1]), v(ECK[1][0], 0, ECK[1][1])
    n.quader("K", (a + b) / 2 + UP * 0.3, (float(np.linalg.norm(b - a)) + 0.7, 0.9, 0.6), eins(b - a), UP)
    return n


if __name__ == "__main__":
    schreibe(str(ZIEL / "brunnen.glb"), {"brunnen_nah": becken(0), "brunnen_mittel": becken(1), "brunnen_fern": becken(2), "brunnen_kollision": kollision()})
