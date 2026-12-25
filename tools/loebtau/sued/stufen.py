"""Grundlinie der gebogenen Sitzstufen am Ebertplatz, gemeinsam für parkstuecke.py (Modell) und parks.py (Gelände darunter). Ohne Zusatzpakete,
weil Blender sie nicht mitbringt. Außenkante aus dem Luftbild (20 cm), Höhen aus dem DOM1. Punkte in Weltmetern [x, z]."""
import math

MITTE = (-1703.0, 960.0)
VORPLATZ = 9.7                                 # m, Höhe der hellen Fläche vor den Stufen
KANTE = [(-1716.3, 927.9), (-1713.7, 934.3), (-1711.8, 940.4), (-1710.0, 942.9), (-1705.0, 947.9), (-1699.3, 953.6), (-1695.0, 957.9),
         (-1692.9, 961.4), (-1692.4, 965.0), (-1693.2, 968.2), (-1695.7, 971.8), (-1705.0, 983.2), (-1712.3, 991.4)]
# innere und äußere Kante je Reihe (m von der Außenkante), Oberkante über dem Vorplatz, ausgelassene Punkte der Linie am Anfang und Ende
REIHEN = ((0.95, 0.0, 1.32, 0, 0), (1.85, 0.9, 0.9, 3, 3), (2.75, 1.8, 0.5, 6, 5))


def kurve(p, n=4):
    """Glatte Linie durch die Punkte (Catmull-Rom), n Stücke je Abschnitt"""
    aus = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for k in range(n):
            t = k / n
            aus.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return aus + [p[-1]]


def versatz(p, w):
    """Linie um w zur Wiese hin (nach Westen) versetzt"""
    aus = []
    for i, q in enumerate(p):
        a, b = p[max(i - 1, 0)], p[min(i + 1, len(p) - 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dz)
        aus.append((q[0] - dz / l * w, q[1] + dx / l * w))
    return aus
