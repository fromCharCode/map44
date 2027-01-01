"""Grundrisse mit Innenhof: einheitlicher Umlaufsinn, Dachfläche mit Loch, Hofwände."""
from grund import UP, f, np, v

from bau import Rahmen, eck, fenster  # noqa: E402  (Pfad setzt grund.py)


def flaeche2(r):
    r = np.asarray(r, float)
    return float(np.sum(r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1]))


def links(r):
    """Umlaufsinn, den bau.umlauf (Ausladung nach außen) und nach oben zeigende Vielecke brauchen"""
    r = np.asarray(r, float)
    return r if flaeche2(r) < 0 else r[::-1]


def versatz(r, t):
    """Umriss im Sinn von links() um t nach außen, bei negativem t nach innen versetzt"""
    d = np.roll(r, -1, axis=0) - r
    d = d / np.hypot(d[:, 0], d[:, 1])[:, None]
    a = np.stack([-d[:, 1], d[:, 0]], axis=1)
    b = np.roll(a, 1, axis=0)
    return r + (a + b) / (1 + np.sum(a * b, axis=1))[:, None] * t


def ohren(p):
    """Dreiecke eines Vielecks im Sinn von links(), auch mit doppelten Punkten an der Naht zum Hof"""
    kreuz = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])          # noqa: E731
    i, r = list(range(len(p))), []
    while len(i) > 3:
        for k in range(len(i)):
            a, b, c = p[i[k - 1]], p[i[k]], p[i[(k + 1) % len(i)]]
            if kreuz(a, b, c) > -1e-9:
                continue
            if any(kreuz(a, b, p[m]) < -1e-9 and kreuz(b, c, p[m]) < -1e-9 and kreuz(c, a, p[m]) < -1e-9 for m in i):
                continue
            r.append((i[k - 1], i[k], i[(k + 1) % len(i)]))
            del i[k]
            break
        else:
            raise ValueError("Umriss überschneidet sich")
    return r + [tuple(i)]


def dach(n, mat, ring, loch, y, farbe):
    """Ebene Dachfläche, der Hof über eine Naht an der engsten Stelle ausgeschnitten"""
    p = links(ring)
    if loch is not None:
        q = links(loch)[::-1]
        i, j = np.unravel_index(np.argmin(np.hypot(*(p[:, None] - q[None]).transpose(2, 0, 1))), (len(p), len(q)))
        p = np.vstack([p[:i + 1], np.roll(q, -j, axis=0), q[j:j + 1], p[i:]])
    for t in ohren(p):
        n.vieleck(mat, [v(p[k][0], y, p[k][1]) for k in t], farbe, [(p[k][0], p[k][1]) for k in t], UP)


def hofwaende(n, mat, loch, y0, y1, erste, hoch, stock, zahl, stufe, rng, rahmen, glas):
    """Schlichte Hofseiten: glatte Wand, Fenster bündig davor. Man sieht sie nur aus der Luft"""
    q = links(loch)
    for a, b in zip(q, np.roll(q, -1, axis=0)):
        L = float(np.hypot(*(b - a)))
        R = Rahmen(a, b - a)
        d = (b - a) / L
        if R.a @ v(-d[1], 0, d[0]) > 0:                                # Blickseite liegt im Hof, also auf der Innenseite des Rings
            R = Rahmen(b, a - b)
        n.vieleck(mat, [R.p(0, y0), R.p(L, y0), R.p(L, y1), R.p(0, y1)], f(0.8, 0.35), None, R.a)
        z = int(L / 2.9)
        for i in range(z):
            m = L * (i + 0.5) / z
            for k in range(zahl):
                y = erste + stock * k
                fenster(n, R, eck(m - 0.65, m + 0.65, y, y + hoch), -0.03, rahmen, glas, (0.5,), (), 0.05, 0.04, max(stufe, 1), float(rng.uniform(0.02, 0.98)), 0, None, 1.8)
