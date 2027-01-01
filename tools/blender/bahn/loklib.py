"""Dampflokomotiven des Eisenbahnmuseums Dresden-Altstadt, aus Maßen zusammengesetzt.

Belegt sind Länge über Puffer, Gesamtachsstand, Rad- und Kesselmaße der Baureihen, Achsfolge und Aussehen nach Fotos; die Teilung der
Achsstände innerhalb der Lok ist daraus abgeleitet. Maße d zählen von der vorderen Pufferebene nach hinten, y ab Schienenoberkante.
Die Werkstoffe Lok* stehen in godot/scripts/eisenbahnmuseum.gd.
"""
from bahnlib import *

LOK19 = dict(luep=22.632, hinten=13.75, achsen=[(1.90, .5325, 'l'), (4.70, .9525, 'k'), (6.72, .9525, 't'), (8.74, .9525, 'k'), (10.76, .9525, 'k'), (13.0, .6305, 'l')],
    kessel=(1.95, 4.05, 9.2, 11.55), r=.97, yk=2.98, bf=1.05, umlauf=1.98, zyl=(3.15, 1.15, .36, .98), haus=(11.45, 13.55), hy=(2.05, 3.55), hub=.315, blech=(.75, 3.7, 1.42, 3.45),
    schlot=(2.95, .33, .62), dome=[(5.3, .38, .38), (7.3, .42, .42)], band='LokMessing', stufe=False,
    tender=dict(d0=14.10, d1=22.05, achsen=[16.05, 17.80, 19.30, 21.082], r=.5, y=(1.22, 3.05), b=1.50, kohle=(14.5, 19.3, .55)))
LOK03 = dict(luep=23.905, hinten=14.75, achsen=[(1.95, .425, 'l'), (4.15, .425, 'l'), (6.05, 1.0, 'k'), (8.30, 1.0, 't'), (10.55, 1.0, 'k'), (13.95, .625, 'l')],
    kessel=(1.75, 4.35, 10.2, 12.45), r=.96, yk=3.10, bf=1.03, umlauf=2.12, zyl=(3.05, 1.10, .37, 1.0), haus=(12.35, 14.55), hy=(2.15, 3.62), hub=.33, blech=(.70, 4.0, 1.50, 3.65),
    schlot=(2.75, .36, .42), dome=[(5.0, .36, .32), (6.9, .40, .32), (8.8, .36, .30)], band='LokSchwarz', stufe=True,
    tender=dict(d0=15.05, d1=23.30, achsen=[16.475, 18.375, 20.275, 22.175], r=.5, y=(1.22, 3.15), b=1.50, kohle=(15.5, 20.2, .62)))
LOK62 = dict(luep=17.14, hinten=16.55, achsen=[(1.92, .425, 'l'), (4.12, .425, 'l'), (6.17, .875, 'k'), (8.02, .875, 't'), (9.87, .875, 'k'), (13.02, .425, 'l'), (15.22, .425, 'l')],
    kessel=(1.75, 3.95, 9.0, 10.85), r=.93, yk=3.02, bf=1.0, umlauf=2.02, zyl=(3.05, 1.05, .35, .90), haus=(10.75, 12.95), hy=(2.10, 3.55), hub=.33, blech=(.70, 3.6, 1.42, 3.50),
    schlot=(2.65, .36, .46), dome=[(4.7, .38, .34), (6.6, .42, .36), (8.2, .34, .30)], band='LokSchwarz', stufe=True,
    kasten=dict(d0=12.95, d1=16.50, y=(1.35, 3.30), b=1.50, kohle=(13.0, 15.3, .95)))
LOK89 = dict(luep=14.368, hinten=7.35, achsen=[(2.35, .55, 'k'), (4.05, .55, 't'), (5.35, .55, 'k')],
    kessel=(1.15, 1.95, 4.75, 5.75), r=.60, yk=2.02, bf=.62, umlauf=1.24, zyl=(1.55, .75, .26, .62), haus=(5.65, 7.45), hy=(1.35, 2.75), hub=.275, blech=None,
    schlot=(1.60, .19, 1.55), dome=[(3.0, .40, .62)], band='LokSchwarz', stufe=False, seitlich=(3.35, 5.65, 1.26, 2.30, 1.38),
    tender=dict(d0=7.95, d1=13.75, achsen=[9.35, 11.0, 12.65], r=.5, y=(1.20, 2.42), b=1.40, kohle=(8.3, 11.9, .42)))


def platte(g, mat, P, z, d, q=1, rand=True):
    """Blech in der Längsebene: P [(x, y)] konvex, Außenseite bei q * z, Dicke d nach innen"""
    if lmlib.GROB and max(np.ptp([p[0] for p in P]), np.ptp([p[1] for p in P])) < lmlib.GROB * 1.5:
        return
    a, b = [(x, y, q * z) for x, y in P], [(x, y, q * (z - d)) for x, y in P]
    g.poly(mat, a, n=(0, 0, q), **N0)
    g.poly(mat, b, n=(0, 0, -q), **N0)
    if not rand:
        return
    m = np.mean(P, 0)
    for i in range(len(P)):
        j = (i + 1) % len(P)
        e = np.array(P[j]) - np.array(P[i])
        n = np.array([e[1], -e[0]])
        if n @ (np.array(P[i]) - m) < 0:
            n = -n
        g.poly(mat, [a[i], a[j], b[j], b[i]], n=(n[0], n[1], 0), **N0)


def leiste(g, mat, a, b, h0, h1, z, d, q=1):
    """Stange zwischen zwei Punkten der Längsebene, Höhen h0 und h1 an den Enden"""
    a, b = np.array(a, float), np.array(b, float)
    t = (b - a) / np.linalg.norm(b - a)
    n = np.array([-t[1], t[0]])
    platte(g, mat, [tuple(a - n * h0 / 2), tuple(b - n * h1 / 2), tuple(b + n * h1 / 2), tuple(a + n * h0 / 2)], z, d, q)


def auge(g, mat, x, y, r, z, d, q):
    w = Wand([(x - 1, q * z), (x + 1, q * z)]) if q > 0 else Wand([(x + 1, q * z), (x - 1, q * z)])
    g.scheibe(w, 1.0, y, [(r, -d), (r, 0), (r * .45, .012), (0, .012)], 12, mat, **N0)


def lampe(g, x, y, z, q=1, r=.135):
    dreh_x(g, 'LokSchwarz', [(x - .16 * q, 0), (x - .16 * q, r * .7), (x - .10 * q, r), (x + .03 * q, r)], y, z, 14)
    dreh_x(g, 'LokWeiss', [(x + .03 * q, r), (x + .045 * q, r * 1.12), (x + .05 * q, r * .92)], y, z, 14)
    dreh_x(g, 'LokLampe', [(x + .035 * q, r * .92), (x + .05 * q, r * .5), (x + .055 * q, 0)], y, z, 14)
    klotz(g, 'LokSchwarz', x - .08, x + .02, y - r - .14, y - r + .02, z - .04, z + .04)


def kohle(g, x0, x1, b, y, h, saat=7):
    """Kohlenhaufen: faustgroße bis kopfgroße Brocken auf einer geböschten Schüttung. Vom Führerstand liegt er zwei Meter vor den Augen"""
    z = np.random.default_rng(saat)
    w = .11
    nx, nz = (int((x1 - x0) / w), int(2 * b / w)) if not lmlib.GROB else (4, 3)
    X, Z = np.linspace(x0, x1, nx + 1), np.linspace(-b, b, nz + 1)
    i, j = np.arange(nx + 1), np.arange(nz + 1)
    rand = np.minimum(np.minimum(i, nx - i)[:, None] * (x1 - x0) / nx / .90, np.minimum(j, nz - j)[None] * 2 * b / nz / .62)
    f = np.sin(np.clip(rand, 0, 1) * math.pi / 2)
    PX, PZ = np.repeat(X[:, None], nz + 1, 1), np.repeat(Z[None], nx + 1, 0)
    Y = h * f * .80
    if lmlib.GROB:
        Y = Y * 1.1
    else:
        innen = (rand > .01) * w * .32
        PX, PZ = PX + innen * z.uniform(-1, 1, PX.shape), PZ + innen * z.uniform(-1, 1, PX.shape)
        Y = Y + .05 * h * np.sin(PX * 2.3 + saat) * np.cos(PZ * 3.1) * f
        buckel = np.zeros_like(Y)
        for _ in range(int((x1 - x0) * 2 * b / .019)):            # gekippte Kappen, jede ein Brocken
            cx, cz, r = z.uniform(x0, x1), z.uniform(-b, b), z.uniform(.09, .16)
            dx, dz = PX - cx, PZ - cz
            k = (1 - (dx * dx + dz * dz) / (r * r)) * r * .75 + dx * z.uniform(-.35, .35) + dz * z.uniform(-.35, .35)
            buckel = np.where(dx * dx + dz * dz < r * r, np.maximum(buckel, k), buckel)
        Y = Y + buckel * np.clip(rand * 2, 0, 1)
    V = np.stack([PX, y + Y, PZ], -1)
    for i in range(nx):
        for j in range(nz):
            for T in ((V[i, j], V[i, j + 1], V[i + 1, j + 1]), (V[i, j], V[i + 1, j + 1], V[i + 1, j])):
                n = np.cross(T[1] - T[0], T[2] - T[0])
                n = n if n[1] > 0 else -n
                g.poly('LokKohle', [tuple(p) for p in T], n=n, **N0)
    if lmlib.GROB:
        return
    a = (1 + math.sqrt(5)) / 2                                    # lose Stücke obenauf, verbeulte Zwanzigflächner
    E = np.array([(-1, a, 0), (1, a, 0), (-1, -a, 0), (1, -a, 0), (0, -1, a), (0, 1, a), (0, -1, -a), (0, 1, -a), (a, 0, -1), (a, 0, 1), (-a, 0, -1), (-a, 0, 1)]) / math.hypot(1, a)
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(int((x1 - x0) * 2 * b * 15)):
        i, j = z.integers(1, nx), z.integers(1, nz)
        r = z.uniform(.035, .085)
        P = E * z.uniform(.70, 1.15, (12, 1)) * z.uniform(.7, 1.2, 3) * r
        w = z.uniform(0, math.tau)
        P = np.stack([P[:, 0] * math.cos(w) - P[:, 2] * math.sin(w), P[:, 1], P[:, 0] * math.sin(w) + P[:, 2] * math.cos(w)], -1) + V[i, j] + [0, r * .35, 0]
        for t in F:
            T = P[list(t)]
            n = np.cross(T[1] - T[0], T[2] - T[0])
            g.poly('LokKohle', [tuple(q) for q in T], n=n if n @ (T.mean(0) - P.mean(0)) > 0 else -n, **N0)


def fahrwerk(g, p, X):
    ax = p['achsen']
    tr = [(d, r) for d, r, a in ax if a in 'kt']
    ta = next(d for d, r, a in ax if a == 't')
    hub, zy = p['hub'], p['zyl']
    for q in (1, -1):                                            # Rahmenwangen
        platte(g, 'LokRot', [(X(p['hinten']), .86), (X(.70), .86), (X(.70), 1.24), (X(p['hinten']), 1.24)], .56, .05, q)
    for d, r, a in ax:
        if a == 'l':
            achse(g, X(d), r, speichen=10 if r > .5 else 9, nabe=.10)
        else:
            for q in (1, -1):
                w0 = 200 if q > 0 else 110
                rad(g, X(d), .80, r, q, speichen=17 if r > .9 else (15 if r > .7 else 11), nabe=.15, gegen=(w0 + 180 if q > 0 else 180 - w0 + 180))
            if not lmlib.GROB:
                g.tube('LokStahl', [(X(d), r, -.7), (X(d), r, .7)], .10, 8, **N0)
    lauf = [d for d, r, a in ax if a == 'l']
    for a, b in zip(lauf, lauf[1:]):                             # Drehgestellwangen
        if b - a < 2.6:
            for q in (1, -1):
                platte(g, 'LokRot', [(X(b) - .35, .42), (X(a) + .35, .42), (X(a) + .42, .62), (X(a) - .3, .74), (X(b) + .3, .74), (X(b) - .42, .62)], .60, .04, q)
    # Zylinder, Kreuzkopf, Stangen. Rechts eilt die Kurbel eine Vierteldrehung voraus
    d, L, rz, y = zy
    for q in (1, -1):
        z = 1.13 if p['r'] > .8 else 1.0
        w = math.radians(200 if q > 0 else 110)
        kx, ky = hub * math.cos(w), hub * math.sin(w)
        x0, x1 = X(d) - L / 2, X(d) + L / 2
        dreh_x(g, 'LokSchwarz', [(x1 + .06, 0), (x1 + .06, rz * .55), (x1 + .02, rz * .62), (x1 + .02, rz + .06), (x1 - .05, rz + .06), (x1 - .05, rz), (x0 + .05, rz), (x0 + .05, rz + .06), (x0 - .02, rz + .06), (x0 - .02, rz * .4), (x0 - .10, rz * .35), (x0 - .10, 0)], y, q * z, 20)
        ys, rs = y + rz + .24, rz * .52
        dreh_x(g, 'LokSchwarz', [(x1 + .16, 0), (x1 + .16, rs), (x0 - .16, rs), (x0 - .16, 0)], ys, q * (z - .06), 16)
        klotz(g, 'LokSchwarz', x0 + .06, x1 - .06, y - .1, ys + .05, q * .5, q * (z + rz * .72))
        if lmlib.GROB:
            continue
        t = X(ta)
        yk, zk, zs = ky + tr[0][1], .98, .90
        xk = t + kx + math.sqrt(max((x0 - .55 - t) ** 2, 1.0)) * .985
        g.tube('LokStahl', [(x0, y, q * z), (xk, y, q * z)], .038, 8, **N0)
        for s in (.12, -.12):
            klotz(g, 'LokStahl', xk - .45, x0, y + s * 1.25 - .03, y + s * 1.25 + .03, q * (z - .05), q * (z + .05))
        klotz(g, 'LokStahl', xk - .13, xk + .13, y - .13, y + .13, q * (z - .07), q * (z + .06))
        klotz(g, 'LokRot', xk - .52, xk - .44, y - .25, ys + .3, q * .6, q * (z + .06))
        leiste(g, 'LokStahl', (xk, y), (t + kx, yk), .12, .15, z + .10, .05, q)
        auge(g, 'LokStahl', t + kx, yk, .13, z + .12, .24, q)
        P = [X(a) for a, _ in tr]
        for a, b in zip(P, P[1:]):
            leiste(g, 'LokStahl', (a + kx, yk), (b + kx, yk), .12, .12, zs, .055, q)
        for a in P:
            auge(g, 'LokStahl', a + kx, yk, .115, zs + .015, .12, q)
            auge(g, 'LokStahl', a, tr[0][1], .085, .825, .05, q)
        # Heusingersteuerung: Schwinge, Gegenkurbel, Schieberschubstange, Voreilhebel
        sx = (xk + t) / 2 + .15
        sy = ys + .02
        leiste(g, 'LokStahl', (t + kx, yk), (t + kx * .35, yk + .22), .08, .07, z + .20, .04, q)
        leiste(g, 'LokStahl', (t + kx * .35, yk + .22), (sx, sy - .42), .06, .06, z + .20, .04, q)
        platte(g, 'LokRot', [(sx - .05, sy - .42), (sx + .05, sy - .42), (sx + .10, sy), (sx + .04, sy + .36), (sx - .06, sy + .36), (sx - .02, sy)], z + .14, .06, q)
        leiste(g, 'LokStahl', (sx, sy + .06), (xk + .25, sy), .06, .05, z + .06, .04, q)
        leiste(g, 'LokStahl', (xk + .22, sy + .08), (xk + .06, y - .28), .05, .05, z + .14, .035, q)
        g.tube('LokStahl', [(xk + .25, sy, q * (z - .03)), (x0, sy, q * (z - .06))], .024, 6, **N0)
        platte(g, 'LokRot', [(sx - .30, sy - .12), (sx + .34, sy - .12), (sx + .34, sy + .44), (sx - .30, sy + .44)], z - .06, .05, q)
        # Bremsklötze und Sandrohre
        for a, r in tr:
            k = X(a) + r + .06
            klotz(g, 'LokRot', k - .03, k + .05, r - .20, r + .20, q * .70, q * .79)
            leiste(g, 'LokRot', (k + .02, r + .05), (k + .03, 1.2), .05, .05, .72, .04, q)


def umlauf(g, p, X):
    y, b = p['umlauf'], 1.42 if p['r'] > .8 else 1.36
    d1 = p['haus'][0]
    d0 = p['zyl'][0] + p['zyl'][1] / 2 + .3 if p['stufe'] or p['blech'] else .75
    zi = p['r'] * .72
    for q in (1, -1):
        klotz(g, 'LokSchwarz', X(d1), X(d0), y - .03, y + .01, q * zi, q * b)
        klotz(g, 'LokRot', X(d1), X(d0), y - .12, y + .015, q * (b - .01), q * (b + .02))
        if p['stufe']:                                            # Schräge vor den Zylindern bis auf die Bohle, wie bei den Einheitsloks
            P = [(X(d0), y), (X(1.35), 1.34)]
            for (xa, ya), (xb, yb) in zip(P, P[1:]):
                n = (yb - ya, -(xb - xa), 0)
                g.poly('LokSchwarz', [(xa, ya, q * zi), (xb, yb, q * zi), (xb, yb, q * b), (xa, ya, q * b)], n=(-n[0], -n[1], 0), **N0)
                g.poly('LokSchwarz', [(xa, ya - .04, q * zi), (xb, yb - .04, q * zi), (xb, yb - .04, q * b), (xa, ya - .04, q * b)], n=n, **N0)
                leiste(g, 'LokRot', (xa, ya - .05), (xb, yb - .05), .13, .13, b + .02, .03, q)
        elif p['blech']:                                          # Schürze hinter den Zylindern wie bei der sächsischen XX HV
            klotz(g, 'LokSchwarz', X(d0) - .02, X(d0) + .02, 1.3, y, q * zi, q * b)
        if not lmlib.GROB:                                        # Träger unter dem Umlauf
            n = int((d1 - d0) / 1.35)
            for i in range(1, n):
                x = X(d0 + (d1 - d0) * i / n)
                leiste(g, 'LokRot', (x, y - .03), (x, y - .03 - .001), .05, .05, b - .1, .5, q)
                g.poly('LokRot', [(x, y - .04, q * .58), (x, y - .04, q * (b - .05)), (x, 1.2, q * .58)], n=(1, 0, 0), **N0)
                g.poly('LokRot', [(x - .02, y - .04, q * .58), (x - .02, y - .04, q * (b - .05)), (x - .02, 1.2, q * .58)], n=(-1, 0, 0), **N0)
    # Bohle mit Puffern, Lampen, Tritten
    klotz(g, 'LokRot', X(.74), X(.585), .80, 1.30, -1.36, 1.36)
    klotz(g, 'LokSchwarz', X(1.95 if p['r'] > .8 else 1.2), X(.60), 1.30, 1.34, -1.36, 1.36)
    puffer(g, X(.585), 1.06, 1)
    kupplung(g, X(.585), 1)
    for q in (1, -1):
        lampe(g, X(.72), 1.56 if p['r'] > .8 else 1.52, q * (.98 if p['r'] > .8 else .92))
        if not lmlib.GROB:
            platte(g, 'LokSchwarz', [(X(.95), .18), (X(.85), .18), (X(.70), .80), (X(.82), .80)], .82, .06, q)
            klotz(g, 'LokSchwarz', X(.98), X(.72), .52, .55, q * 1.0, q * 1.32)
            g.tube('LokSchwarz', [(X(.74), 1.3, q * 1.22), (X(.74), 1.72, q * 1.22), (X(.74), 1.80, q * 1.14), (X(.74), 1.72, q * 1.06), (X(.74), 1.3, q * 1.06)], .014, 5, **N0)


def kessel(g, p, X):
    d0, d1, d2, d3 = p['kessel']
    r, y = p['r'], p['yk']
    s = 36 if not lmlib.GROB else 12
    # Rauchkammer mit gewölbter Tür
    dreh_x(g, 'LokSchwarz', [(X(d0) + .17, 0), (X(d0) + .165, r * .25), (X(d0) + .13, r * .52), (X(d0) + .06, r * .74), (X(d0) + .02, r * .80), (X(d0) + .02, r * .84), (X(d0), r * .84), (X(d0), r * .985), (X(d0) - .03, r + .01), (X(d1), r + .01), (X(d1), r * .97)], y, 0, s)
    dreh_x(g, 'LokSchwarz', [(X(d1), r * .97), (X(d3), r * .97), (X(d3), 0)], y, 0, s)
    if not lmlib.GROB:
        for i in range(10):
            a = 2 * math.pi * (i + .5) / 10
            c, n = math.cos(a), math.sin(a)
            klotz(g, 'LokSchwarz', X(d0) + .02, X(d0) + .06, y + c * r * .86 - .03, y + c * r * .86 + .03, n * r * .86 - .03, n * r * .86 + .03)
        for h in (.28, -.28):
            g.tube('LokSchwarz', [(X(d0) + .03, y + r * h, r * .90), (X(d0) + .09, y + r * h, r * .72), (X(d0) + .15, y + r * h, r * .35)], .022, 6, **N0)
        g.tube('LokSchwarz', [(X(d0) + .14, y, 0), (X(d0) + .26, y, 0)], .035, 8, **N0)
        k = [(X(d0) + .24, y + .15 * math.cos(t), .15 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 15)]
        g.tube('LokStahl', k, .014, 6, **N0)
        for t in (0, math.pi / 2):
            g.tube('LokStahl', [(X(d0) + .24, y + .15 * math.cos(t), .15 * math.sin(t)), (X(d0) + .24, y - .15 * math.cos(t), -.15 * math.sin(t))], .010, 5, **N0)
        n = max(3, int((d3 - d1) / 1.15))
        for i in range(n + 1):
            x = X(d1 + .06 + (d3 - d1 - .15) * i / n)
            dreh_x(g, p['band'], [(x + .028, r * .97), (x + .028, r * .97 + .010), (x - .028, r * .97 + .010), (x - .028, r * .97)], y, 0, 32)
        # Griffstange und Leitungen am Kessel
        for q in (1, -1):
            for w, rr, st in ((62, .022, 'LokStahl'), (96, .030, 'LokSchwarz'), (104, .024, 'LokSchwarz')):
                a = math.radians(w)
                R = r + .075
                pt = lambda d: (X(d), y + R * math.cos(a), q * R * math.sin(a))
                g.tube(st, [pt(d0 + .25), pt(min(d3 - .05, p['haus'][0] + .02))], rr, 6, **N0)      # endet in der Stirnwand
                if w == 62:
                    for i in range(7):
                        a_ = pt(d0 + .4 + (d3 - d0 - .6) * i / 6)
                        g.tube('LokSchwarz', [a_, (a_[0], y + (r - .02) * math.cos(a), q * (r - .02) * math.sin(a))], .014, 5, **N0)
    lampe(g, X(d0) + .06, y + r + (.12 if p['r'] > .8 else .16), 0)
    # Stehkessel, Aschkasten, Sattel
    klotz(g, 'LokSchwarz', X(d3) , X(d2), p['umlauf'] - .75, y, -p['bf'] * .97, p['bf'] * .97)
    klotz(g, 'LokSchwarz', X(d3) + .1, X(d2) - .1, .55, p['umlauf'] - .75, -.52, .52)
    zd = p['zyl'][0]
    klotz(g, 'LokSchwarz', X(zd) - .55, X(zd) + .55, 1.2, y - r * .6, -.62, .62)
    if p['r'] < .8:                                               # schräge Schürze unter der Rauchkammer der alten Preußin
        g.poly('LokSchwarz', [(X(.80), 1.34, -1.0), (X(.80), 1.34, 1.0), (X(d0) + .01, y + .1, r * .97), (X(d0) + .01, y + .1, -r * .97)], n=(1, .4, 0), **N0)
        for q in (1, -1):
            g.poly('LokSchwarz', [(X(.80), 1.34, q * 1.0), (X(d1), 1.34, q * 1.0), (X(d1), y + .1, q * r * .98), (X(d0) + .01, y + .1, q * r * .97)], n=(0, .4, q), **N0)
    # Schornstein
    d, rs, h = p['schlot']
    yo = y + math.sqrt(max(r * r - rs * rs, 0)) - .05
    if p['r'] < .8:
        P = [(rs * 1.5, yo), (rs * 1.05, yo + .16), (rs * .92, yo + .22), (rs * 1.18, yo + h - .12), (rs * 1.38, yo + h - .10), (rs * 1.38, yo + h), (rs * 1.05, yo + h), (rs * .85, yo + h - .5)]
    else:
        P = [(rs * 1.35, yo), (rs * 1.05, yo + .13), (rs, yo + .20), (rs * 1.02, yo + h - .06), (rs * 1.16, yo + h - .04), (rs * 1.16, yo + h + .05), (rs * .92, yo + h + .05), (rs * .80, yo + h - .3)]
    g.lathe('LokSchwarz', (X(d), 0), P, 24 if not lmlib.GROB else 8, **N0)
    for i, (d, rd, h) in enumerate(p['dome']):
        yo = y + math.sqrt(max(r * r - rd * rd, 0)) - .06
        g.lathe('LokSchwarz', (X(d), 0), [(rd * 1.16, yo), (rd * 1.02, yo + .08), (rd, yo + .12), (rd, yo + h), (rd * .93, yo + h + .06), (rd * .70, yo + h + .13), (rd * .35, yo + h + .165), (0, yo + h + .175)], 20 if not lmlib.GROB else 8, **N0)
        if i == 1 or len(p['dome']) == 1 and not lmlib.GROB:      # Sandfallrohre
            for q in (1, -1):
                for v in (-.22, 0, .22):
                    A = [(X(d) + v, y + (r + .03) * math.cos(t), q * (r + .03) * math.sin(t)) for t in np.radians([24, 45, 70, 95])]
                    if not lmlib.GROB:
                        g.tube('LokSchwarz', A + [(X(d) + v * 4, p['umlauf'], q * (r + .02))], .022, 5, **N0)
    if not lmlib.GROB:
        x = X(d3 - .55)
        for q in (1, -1):                                         # Sicherheitsventile, Pfeife, Lichtmaschine
            g.lathe('LokMessing', (x, q * .16), [(.07, y + r - .06), (.07, y + r + .10), (.045, y + r + .14), (.045, y + r + .26), (.06, y + r + .28), (0, y + r + .30)], 10, **N0)
        g.lathe('LokMessing', (x + .5, .28), [(.02, y + r - .08), (.02, y + r + .10), (.045, y + r + .12), (.045, y + r + .30), (0, y + r + .32)], 10, **N0)
        if p['r'] > .8:
            dreh_x(g, 'LokSchwarz', [(X(d0 + 1.65), 0), (X(d0 + 1.65), .13), (X(d0 + 2.05), .13), (X(d0 + 2.05), 0)], y + r + .08, .38, 12)
            # Luft- und Speisepumpe an den Kesselseiten
            for q, dd in ((1, d1 + 1.1), (-1, d1 + 1.6)):
                for v in (0, .34):
                    g.lathe('LokSchwarz', (X(dd + v), q * (r + .24)), [(0, p['umlauf'] - .45), (.13, p['umlauf'] - .45), (.13, p['umlauf'] - .05), (.09, p['umlauf']), (.09, p['umlauf'] + .12), (.15, p['umlauf'] + .15), (.15, p['umlauf'] + .58), (.10, p['umlauf'] + .64), (0, p['umlauf'] + .64)], 12, **N0)
        # Luftbehälter unter dem Umlauf
        if p['r'] > .8:
            for q in (1, -1):
                dreh_x(g, 'LokRot', [(X(d2 + .25), 0), (X(d2 + .28), .15), (X(d2 + .36), .19), (X(d2 + 1.35), .19), (X(d2 + 1.43), .15), (X(d2 + 1.46), 0)], p['umlauf'] - .38, q * 1.16, 14)
    if p['blech']:                                                # große Windleitbleche, vorn nach innen gezogen
        a, b, y0, y1 = p['blech']
        for q in (1, -1):
            z = 1.46
            platte(g, 'LokSchwarz', [(X(b), y0), (X(a) - .35, y0), (X(a) - .35, y1), (X(b) + .12, y1), (X(b), y1 - .12)], z, .02, q)
            for n, e in ((1, 0), (-1, .02)):
                g.poly('LokSchwarz', [(X(a) - .35, y0, q * (z - e)), (X(a), y0, q * (z - .13 - e)), (X(a), y1 - .35, q * (z - .13 - e)), (X(a) - .12, y1 - .08, q * (z - .08 - e)), (X(a) - .35, y1, q * (z - e))], n=(.25 * n, 0, q * n), **N0)
            if not lmlib.GROB:
                for d in (b - .4, (a + b) / 2, a + .8):
                    for h in (y0 + .5, y1 - .25):
                        zi = math.sqrt(max(p['r'] ** 2 - (h - y) ** 2, .02))
                        g.tube('LokSchwarz', [(X(d), h, q * (z - .02)), (X(d), h, q * zi)], .018, 5, **N0)
                g.tube('LokStahl', [(X(a) - .4, y1 - .5, q * (z + .05)), (X(a) - .4, y0 + .55, q * (z + .05))], .014, 5, **N0)
    if p.get('seitlich'):                                         # Wasserkästen neben dem Kessel
        a, b, y0, y1, z = p['seitlich']
        for q in (1, -1):
            klotz(g, 'LokSchwarz', X(b), X(a), y0, y1, q * p['r'] * .8, q * z)


def fuehrerhaus(g, p, X):
    """begehbares Führerhaus: Boden, Seiten mit Fenstern, Dach, Stehkesselrückwand mit Armaturen"""
    a, b = p['haus']
    yf, yt = p['hy']
    x0, x1, L = X(b), X(a), b - a
    z, k = 1.48 if p['r'] > .8 else 1.36, .04
    yu = p['umlauf'] - .55 if p['r'] > .8 else 1.24
    fy = (yf + .92, yt - .10)
    for q in (1, -1):
        w = seite(x0, x1, z, q)
        s = lambda x: x - x0 if q > 0 else x1 - x
        fe = Op(s(x0 + L * .58), .92, *fy)
        g.panel(w, 0, L, yu, yt, [fe], mat='LokSchwarz', **N0)
        i = Wand([(x1, q * (z - k)), (x0, q * (z - k))]) if q > 0 else Wand([(x0, q * (z - k)), (x1, q * (z - k))])
        fi = Op(L - fe.c, .92, *fy)
        g.panel(i, 0, L, yf - .02, yt, [fi], mat='LokInnen', **N0)
        g.fenster(w, fe, k, frame=[(.05, 0), (.05, .02), (0, .02), (0, 0)], glas=None, mat='LokSchwarz', age=0)
        if not lmlib.FLACH:                                       # hintere Hälfte verglast, vordere aufgeschoben
            c = x0 + L * .58 - .23
            for n in (1, -1):
                g.poly('LokGlas', [(c - .22, fy[0], q * (z - .02)), (c + .22, fy[0], q * (z - .02)), (c + .22, fy[1], q * (z - .02)), (c - .22, fy[1], q * (z - .02))], n=(0, 0, q * n), **N0)
            klotz(g, 'LokHolz', x0 + L * .58 - .5, x0 + L * .58 + .5, fy[0] - .05, fy[0], q * (z - .05), q * (z + .09))
            klotz(g, 'LokSchwarz', c + .20, c + .25, *fy, q * (z - .035), q * (z - .01))
        if not lmlib.GROB:                                        # Griffstangen und Tritte
            for x in (x0 - .05,):
                g.tube('LokStahl', [(x, yf + .1, q * (z + .03)), (x, yf + 1.35, q * (z + .03))], .018, 6, **N0)
            for j in range(3):
                h = .42 + j * (yf - .55) / 2.6
                klotz(g, 'LokSchwarz', x0 - .42, x0 - .06, h, h + .03, q * (z - .22), q * (z + .02))
            klotz(g, 'LokSchwarz', x0 - .06, x0 - .03, .42, yf, q * (z - .22), q * (z + .02))
        # Stirnwand neben dem Kessel mit Fenster
        zi, m = p['bf'] * .97, (z + p['bf'] * .97) / 2
        yk = p['yk']
        for n, xx in ((1, x1), (-1, x1 - k)):
            mt = 'LokSchwarz' if n > 0 else 'LokInnen'
            g.poly(mt, [(xx, yu if n > 0 else yf, q * zi), (xx, yu if n > 0 else yf, q * z), (xx, fy[0], q * z), (xx, fy[0], q * zi)], n=(n, 0, 0), **N0)
            zo = math.sqrt(max(p['r'] ** 2 - max(fy[0] - yk, 0) ** 2, .05)) * .95
            zp = math.sqrt(max(p['r'] ** 2 - (min(fy[1], yk + p['r'] * .98) - yk) ** 2, .0)) * .95
            v0, v1 = max(zo, z - .46), z - .08
            g.poly(mt, [(xx, fy[0], q * v1), (xx, fy[0], q * z), (xx, yt, q * z), (xx, yt, q * v1)], n=(n, 0, 0), **N0)
            g.poly(mt, [(xx, fy[0], q * min(zo, v0) * .98), (xx, fy[0], q * v0), (xx, fy[1], q * v0), (xx, fy[1], q * zp)], n=(n, 0, 0), **N0)
            g.poly(mt, [(xx, fy[1], q * zp), (xx, fy[1], q * v1), (xx, yt, q * v1), (xx, yt, 0), (xx, fy[1], 0)], n=(n, 0, 0), **N0)
            g.poly('LokGlas', [(xx - .02 * n, fy[0], q * v0), (xx - .02 * n, fy[0], q * v1), (xx - .02 * n, fy[1], q * v1), (xx - .02 * n, fy[1], q * v0)], n=(n, 0, 0), **N0)
    # Dach, unten hell gestrichen
    t = np.linspace(-1, 1, 15 if not lmlib.GROB else 7)
    P = [(u * (z + .10), yt - .02 + .42 * (1 - abs(u) ** 2.4)) for u in t]
    hint = .55 if p.get('tender') else .05
    haut(g, 'LokSchwarz', P, x0 - hint, x1 + .22, enden=(True, False))
    haut(g, 'LokInnen', [(u, v - .04) for u, v in P[::-1]], x0 - hint, x1 + .02)
    klotz(g, 'LokSchwarz', x0 + .4, x1 - .5, yt + .38, yt + .52, -.45, .45)
    g.poly('LokInnen', [(x1 - k - .01, yt - .05, -z), (x1 - k - .01, yt - .05, z), (x1 - k - .01, yt + .2, z * .8), (x1 - k - .01, yt + .37, 0), (x1 - k - .01, yt + .2, -z * .8)], n=(-1, 0, 0), **N0)
    # Boden aus Bohlen
    flaeche(g, 'LokHolz', x0 - (.5 if p.get('tender') else 0), x1, -z + k, z - k, yf, True, 2)
    klotz(g, 'LokSchwarz', x0 - .02, x1, yf - .22, yf - .01, -z + .02, z - .02)
    g.boden([(x0 - .55, -z), (x1, -z), (x1, z), (x0 - .55, z)], yf)
    if lmlib.GROB:
        return
    rueckwand(g, X(p['kessel'][3]) - .38, x1, yf, min(p['yk'] + p['r'] * .96, yt + .20), p['bf'] * .92)
    # Steuerungsrad auf der Führerseite (rechts), Bremsventil, Sitze
    xs = x1 - .55
    c = [(xs, yf + 1.0 + .20 * math.cos(t), z - .30 + .20 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)]
    g.tube('LokStahl', c, .015, 6, **N0)
    for t in (0, math.pi / 3, 2 * math.pi / 3):
        g.tube('LokStahl', [(xs, yf + 1.0 + .2 * math.cos(t), z - .3 + .2 * math.sin(t)), (xs, yf + 1.0 - .2 * math.cos(t), z - .3 - .2 * math.sin(t))], .010, 5, **N0)
    g.tube('LokSchwarz', [(xs, yf + 1.0, z - .3), (x1 - .05, yf + 1.0, z - .3)], .030, 8, **N0)
    g.lathe('LokMessing', (x1 - .30, z - .16), [(.05, yf + 1.12), (.07, yf + 1.16), (.07, yf + 1.24), (.03, yf + 1.28), (0, yf + 1.29)], 10, **N0)
    g.tube('LokStahl', [(x1 - .30, yf + 1.27, z - .16), (x1 - .46, yf + 1.30, z - .24)], .012, 5, **N0)
    for q in (1, -1):
        klotz(g, 'LokHolz', x0 + .22, x0 + .62, yf + .52, yf + .57, q * (z - .48), q * (z - .08))
        klotz(g, 'LokSchwarz', x0 + .28, x0 + .56, yf, yf + .52, q * (z - .42), q * (z - .10))


def rueckwand(g, xr, x1, yf, yo, zb):
    """Stehkesselrückwand mit Armaturen, von hinten gesehen: xr Blechebene, x1 Stirnwand, yf Boden, yo Scheitel, zb halbe Breite.
    Maße der Armaturen gelten für einen Kessel von 1,70 m über dem Boden, die kleine Preußin bekommt sie verkleinert"""
    H = yo - yf
    k = min(1.0, H / 1.70 * 1.08)
    Y = lambda h: yf + h * H / 1.70
    Z = lambda z: z * min(zb / .74, 1.15)
    R = .06
    t = np.linspace(0, math.pi, 29)
    rund = min(.62, H * .42)

    def umriss(e):
        """Kante um e nach innen gerückt, von rechts unten über den Scheitel nach links unten: z, y, Richtung nach außen"""
        q = [(zb - e, yf, 1, 0)]
        for w in t:
            n = np.array([math.cos(w) / zb, math.sin(w) / rund])
            n /= np.linalg.norm(n)
            q.append((zb * math.cos(w) - e * n[0], yo - rund + rund * math.sin(w) - e * n[1], *n))
        return np.array(q + [(-zb + e, yf, -1, 0)])

    ringe = [(x1, 0.0, 0.0)] + [(xr + R * (1 - math.sin(a)), R * (1 - math.cos(a)), math.sin(a)) for a in np.radians([0, 30, 60, 90])]
    L = [(umriss(e), x, n) for x, e, n in ringe]
    for (A, xa, na), (B, xb, nb) in zip(L[:-1], L[1:]):           # Mantel und gerundete Umbugkante in einem Zug
        V = np.stack([np.stack([np.full(len(q), x), q[:, 1], q[:, 0]], -1) for q, x in ((A, xa), (B, xb))], 1)
        M = np.stack([np.stack([np.full(len(q), -n), q[:, 3] * math.sqrt(max(0, 1 - n * n)), q[:, 2] * math.sqrt(max(0, 1 - n * n))], -1) for q, n in ((A, na), (B, nb))], 1)
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(A[:, :2], axis=0).T))])
        g.grid('LokSchwarz', V, M, np.stack([np.repeat(s[:, None], 2, 1), np.tile([0, .1], (len(s), 1))], -1), **N0)
    E = L[-1][0]
    g.poly('LokSchwarz', [(xr, y, z) for z, y, _, _ in E], n=(-1, 0, 0), **N0)
    knopf = lambda z, y, r, h, m='LokSchwarz', s=8: dreh_x(g, m, [(xr, r), (xr - h * .6, r * .9), (xr - h, r * .45), (xr - h, 0)], y, z, s)
    U = umriss(.105)
    weg = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(U[:, :2], axis=0).T))])
    for s in np.linspace(.08, weg[-1] - .08, int(weg[-1] / .135)):   # Nietreihe an der Umbugkante
        knopf(np.interp(s, weg, U[:, 0]), np.interp(s, weg, U[:, 1]), .017, .016)
    yt = Y(.58)
    for h in (.14, .32, .50, .68, .86):                           # Stehbolzen um das Feuerloch
        for z in (-.56, -.38, .38, .56):
            knopf(Z(z), Y(h), .012, .010, s=6)

    # Feuerloch: Rahmen mit Schrauben, zweiteilige Tür, Griff, Schaufelblech
    r = .27 * k
    dreh_x(g, 'LokStahl', [(xr, r * 1.22), (xr - .022, r * 1.22), (xr - .030, r * 1.17), (xr - .030, r), (xr - .012, r)], yt, 0, 28)
    dreh_x(g, 'LokSchwarz', [(xr - .012, r), (xr - .040, r * .95), (xr - .052, r * .60), (xr - .056, 0)], yt, 0, 28)
    for i in range(10):
        a = 2 * math.pi * (i + .5) / 10
        dreh_x(g, 'LokStahl', [(xr - .028, .016), (xr - .042, .014), (xr - .042, 0)], yt + r * 1.11 * math.cos(a), r * 1.11 * math.sin(a), 6)
    klotz(g, 'LokStahl', xr - .066, xr - .050, yt - r * .93, yt + r * .93, -.012, .012)
    for q in (1, -1):
        klotz(g, 'LokStahl', xr - .070, xr - .046, yt + r * .36, yt + r * .36 + .035, q * .03, q * r * .92)
        klotz(g, 'LokStahl', xr - .070, xr - .046, yt - r * .36 - .035, yt - r * .36, q * .03, q * r * .92)
    g.tube('LokStahl', [(xr - .06, yt + .01, .05), (xr - .13, yt + .02, .08), (xr - .13, yt + .05, .22 * k), (xr - .13, yt + .11, .30 * k)], .013, 8, **N0)
    g.poly('LokStahl', [(xr - .01, yt - r * 1.30, -r * .95), (xr - .01, yt - r * 1.30, r * .95), (xr - .24, yt - r * 1.48, r * .80), (xr - .24, yt - r * 1.48, -r * .80)], n=(-.5, 1, 0), **N0)
    g.poly('LokStahl', [(xr - .01, yt - r * 1.31, -r * .95), (xr - .01, yt - r * 1.31, r * .95), (xr - .24, yt - r * 1.49, r * .80), (xr - .24, yt - r * 1.49, -r * .80)], n=(.5, -1, 0), **N0)

    # zwei Wasserstände: Köpfe mit Hähnen, Glas vor gestreiftem Grund, rote Marke am niedrigsten Stand
    for q in (1, -1):
        z, y0, y1, b = Z(.53) * q, Y(.84), Y(1.16), .030 * k
        for y, s in ((y0, -1), (y1, 1)):
            dreh_x(g, 'LokMessing', [(xr, b * 1.5), (xr - .015, b * 1.5), (xr - .02, b * .8), (xr - .05, b * .8)], y, z, 12)
            klotz(g, 'LokMessing', xr - .095, xr - .045, y - b, y + b, z - b, z + b)
            g.tube('LokMessing', [(xr - .07, y, z), (xr - .07, y, z + .085 * k * q)], .009, 6, **N0)
            g.tube('LokHolz', [(xr - .07, y, z + .075 * k * q), (xr - .07, y - .075 * k, z + .095 * k * q)], .012, 6, **N0)
        klotz(g, 'LokWeiss', xr - .052, xr - .046, y0 + b, y1 - b, z - b * 1.25, z + b * 1.25)
        for i in range(5):
            y = y0 + b + (y1 - y0 - 2 * b) * (i + .5) / 5
            g.poly('LokSchwarz', [(xr - .053, y - .012, z - b * 1.2), (xr - .053, y + .002, z - b * 1.2), (xr - .053, y + .014, z + b * 1.2), (xr - .053, y, z + b * 1.2)], n=(-1, 0, 0), **N0)
        y = y0 + (y1 - y0) * .30
        klotz(g, 'LokRot', xr - .056, xr - .050, y - .005, y + .005, z - b * 1.9, z + b * 1.9)
        g.tube('LokStahl', [(xr - .072, y0 + b, z), (xr - .072, y1 - b, z)], .008, 8, **N0)
        for d in (1, -1):
            g.tube('LokMessing', [(xr - .085, y0 + b, z + d * b * .8), (xr - .085, y1 - b, z + d * b * .8)], .0045, 5, **N0)

    # Druckmesser: Kessel in der Mitte, daneben Schieberkasten, Heizung und Bremse
    for z, h, r, w in ((0, 1.53, .115, -35), (-.29, 1.44, .088, -120), (.29, 1.44, .088, -95), (.47, 1.30, .062, 20)):
        z, y, r = Z(z), Y(h), r * k
        dreh_x(g, 'LokMessing', [(xr, r * .9), (xr - .035, r * .9), (xr - .040, r), (xr - .066, r), (xr - .072, r * .94), (xr - .070, r * .87), (xr - .058, r * .86)], y, z, 28)
        dreh_x(g, 'LokWeiss', [(xr - .058, r * .87), (xr - .058, 0)], y, z, 28)
        x = xr - .0595
        strich = lambda a, r0, r1, b, m: g.poly(m, [(x - (.001 if m == 'LokRot' else 0), y + c * math.cos(a) - d * math.sin(a), z - c * math.sin(a) - d * math.cos(a)) for c, d in ((r0, -b), (r1, -b), (r1, b), (r0, b))], n=(-1, 0, 0), **N0)
        for i in range(13):                                       # Teilung über 270 Grad, am Ende der rote Strich
            strich(math.radians(-135 + 270 * i / 12), r * (.62 if i % 3 == 0 else .70), r * .80, .0022 if i % 3 else .0034, 'LokSchwarz')
        strich(math.radians(75), r * .55, r * .82, .004, 'LokRot')
        x -= .002
        strich(math.radians(w), -r * .18, r * .68, .0035, 'LokSchwarz')
        dreh_x(g, 'LokMessing', [(x, r * .09), (x - .004, r * .07), (x - .004, 0)], y, z, 8)

    # Dampfentnahmestutzen mit Ventilen, darunter der Regler
    y = Y(1.27)
    za, zc = Z(-.40), Z(.34)
    g.tube('LokMessing', [(xr - .05, y, za), (xr - .05, y, zc)], .030 * k, 12, **N0)
    for q in (za, zc):
        g.lathe('LokMessing', (xr - .05, q), [(0, y - .045 * k), (.040 * k, y - .03 * k), (.045 * k, y), (.040 * k, y + .03 * k), (0, y + .045 * k)], 12, **N0)
    for q in (Z(-.30), Z(-.10), Z(.10), Z(.27)):
        g.tube('LokMessing', [(xr - .05, y, q), (xr - .135, y, q)], .012, 8, **N0)
        c = [(xr - .13, y + .048 * k * math.cos(w), q + .048 * k * math.sin(w)) for w in np.linspace(0, 2 * math.pi, 15)]
        g.tube('LokRot', c, .0075, 6, **N0)
        for w in (0, math.pi / 2):
            g.tube('LokRot', [(xr - .13, y + .046 * k * math.cos(w), q + .046 * k * math.sin(w)), (xr - .13, y - .046 * k * math.cos(w), q - .046 * k * math.sin(w))], .005, 5, **N0)
    y = Y(1.06)
    dreh_x(g, 'LokMessing', [(xr, .075 * k), (xr - .018, .075 * k), (xr - .024, .045 * k), (xr - .075, .040 * k), (xr - .080, 0)], y, 0, 18)
    for i in range(4):
        a = math.pi * (i + .5) / 2
        dreh_x(g, 'LokStahl', [(xr - .016, .012), (xr - .028, .010), (xr - .028, 0)], y + .058 * k * math.cos(a), .058 * k * math.sin(a), 6)
    g.tube('LokStahl', [(xr - .07, y, 0), (xr - .125, y, 0)], .022, 10, **N0)
    ze = Z(.36)
    g.tube('LokStahl', [(xr - .115, y + .03, -Z(.06)), (xr - .118, y, 0), (xr - .125, y - .05, ze * .6), (xr - .15, y - .09, ze)], [.012, .020, .015, .013], 8, **N0)
    g.tube('LokHolz', [(xr - .148, y - .085, ze - .01), (xr - .17, y - .115, ze + .12 * k)], [.016, .020], 10, **N0)

    # Kupferrohre vom Stutzen und von den Strahlpumpen hinab zum Boden
    for z0, h0, z1, h1 in ((-.40, 1.27, -.69, .06), (.34, 1.27, .69, .06), (-.10, 1.25, -.33, .88), (.29, 1.36, .40, .96), (-.29, 1.36, -.42, 1.00)):
        a, b = np.array([Y(h0), Z(z0)]), np.array([Y(h1), Z(z1)])
        P = [(xr - .05, *a), (xr - .035, a[0] - .05, a[1] + (b[1] - a[1]) * .35), (xr - .03, a[0] - .13, b[1] - (b[1] - a[1]) * .12), (xr - .03, a[0] - .22, b[1]), (xr - .03, (a[0] - .22 + b[0]) / 2, b[1]), (xr - .03, b[0], b[1])]
        g.tube('LokKupfer', P, .015 if h1 < .5 else .009, 8, **N0)
        if h1 < .5:
            for h in (.35, .75):
                klotz(g, 'LokMessing', xr - .05, xr, Y(h) - .012, Y(h) + .012, b[1] - .028, b[1] + .028)
    for i in range(3):                                            # Probierhähne
        y, z = Y(.86 + .10 * i), Z(-.36)
        g.tube('LokMessing', [(xr, y, z), (xr - .06, y, z), (xr - .075, y - .03, z)], .009, 6, **N0)
        g.tube('LokStahl', [(xr - .04, y, z), (xr - .04, y + .035, z + .03)], .005, 5, **N0)


def kasten(g, x0, x1, b, y0, y1, xk, kh, saat):
    """Wasserkasten mit Kohlenraum: xk = (hinten, vorn) des Kohlenraums"""
    klotz(g, 'LokSchwarz', x0, x1, y0, y1, -b, b)
    a, c = xk
    for q in (1, -1):                                             # schräge Aufsatzbleche
        for n, e in ((1, 0), (-1, .03)):
            g.poly('LokSchwarz', [(a, y1, q * (b - .06 - e)), (c, y1, q * (b - .06 - e)), (c, y1 + kh, q * (b - .30 - e)), (a, y1 + kh, q * (b - .30 - e))], n=(0, .3 * n, q * n), **N0)
    klotz(g, 'LokSchwarz', a - .02, a + .02, y1, y1 + kh, -b + .28, b - .28)
    kohle(g, a + .02, c, b - .34, y1, kh * 1.05, saat)
    if lmlib.GROB:
        return
    for q in (1, -1):                                             # Nietreihen als schmale Leisten, Einstieg, Griffe
        for x in np.linspace(x0 + .05, x1 - .05, 5):
            klotz(g, 'LokSchwarz', x - .03, x + .03, y0, y1, q * b, q * (b + .008))
        klotz(g, 'LokSchwarz', x0, x1, y1 - .05, y1 + .02, q * (b - .02), q * (b + .02))
        klotz(g, 'LokSchwarz', x0, x1, y0, y0 + .06, q * b, q * (b + .012))


def tender(g, p, X):
    t = p['tender']
    x0, x1 = X(t['d1']), X(t['d0'])
    y0, y1 = t['y']
    for q in (1, -1):
        platte(g, 'LokRot', [(x0, .92), (x1, .92), (x1, y0), (x0, y0)], 1.0, .05, q)
    klotz(g, 'LokRot', x0, x1, y0 - .06, y0, -t['b'] + .1, t['b'] - .1)
    D = t['achsen']
    for d in D:
        achse(g, X(d), t['r'], speichen=0 if len(D) == 4 else 9, nabe=.10)
    paare = [D[:2], D[2:]] if len(D) == 4 else [D]
    for P in paare:                                               # Drehgestelle mit Achslagern und Federn, sonst ein fester Rahmen
        for q in (1, -1):
            a, b = X(P[-1]) - .48, X(P[0]) + .48
            platte(g, 'LokRot', [(a, .50), (b, .50), (b + .1, .66), (b, .88), (a, .88), (a - .1, .66)], 1.02, .05, q)
            if lmlib.GROB:
                continue
            for d in P:
                klotz(g, 'LokRot', X(d) - .13, X(d) + .13, .36, .66, q * 1.0, q * 1.16)
                klotz(g, 'LokSchwarz', X(d) - .09, X(d) + .09, .40, .60, q * 1.16, q * 1.19)
                for i in range(4):
                    klotz(g, 'LokRot', X(d) - .42 + i * .09, X(d) + .42 - i * .09, .72 + i * .028, .744 + i * .028, q * 1.04, q * 1.13)
    a, b, kh = t['kohle']
    kasten(g, x0, x1, t['b'], y0, y1, (X(b), X(a)), kh, 11)
    hinten(g, x0, t['b'], y0, y1)
    # Übergangsblech zur Lok
    klotz(g, 'LokSchwarz', x1, X(p['haus'][1]) + .1, p['hy'][0] - .06, p['hy'][0] - .01, -.95, .95)
    g.kol([(x0, t['b']), (x1, t['b']), (x1, -t['b']), (x0, -t['b'])], .4, y1 + kh * .8)


def hinten(g, x0, b, y0, y1):
    klotz(g, 'LokRot', x0 - .02, x0 + .13, .80, 1.30, -1.36, 1.36)
    puffer(g, x0 - .02, 1.06, -1)
    kupplung(g, x0 - .02, -1)
    for q in (1, -1):
        lampe(g, x0 - .12, 1.56, q * .98, -1)
        if not lmlib.GROB:
            g.tube('LokStahl', [(x0 - .05, y0 + .15, q * (b - .12)), (x0 - .05, y1 + .1, q * (b - .12))], .016, 6, **N0)
    lampe(g, x0 - .10, y1 + .22, 0, -1)
    if not lmlib.GROB:                                            # Leiter
        for z in (-.22, .22):
            g.tube('LokStahl', [(x0 - .08, 1.35, z + .5), (x0 - .08, y1 + .05, z + .5)], .016, 6, **N0)
        for i in range(6):
            y = 1.5 + (y1 - 1.6) * i / 5
            g.tube('LokStahl', [(x0 - .08, y, .28), (x0 - .08, y, .72)], .013, 5, **N0)


def dampflok(p):
    g = Geo()
    H = p['luep'] / 2
    X = lambda d: H - d
    fahrwerk(g, p, X)
    umlauf(g, p, X)
    kessel(g, p, X)
    fuehrerhaus(g, p, X)
    if p.get('tender'):
        tender(g, p, X)
    else:
        k = p['kasten']
        a, b, kh = k['kohle']
        kasten(g, X(k['d1']), X(k['d0']), k['b'], *k['y'], (X(b), X(a)), kh, 5)
        for n, x in ((1, X(k['d0']) + .01),):
            g.poly('LokInnen', [(x, p['hy'][0], -1.44), (x, p['hy'][0], 1.44), (x, p['hy'][1], 1.44), (x, p['hy'][1], -1.44)], n=(n, 0, 0), **N0)
        hinten(g, X(k['d1']), k['b'], *k['y'])
        g.kol([(X(k['d1']), 1.5), (X(k['d0']), 1.5), (X(k['d0']), -1.5), (X(k['d1']), -1.5)], .4, 4.2)
    # Kollision: Kessel, Fahrwerk, Wände des Führerhauses. Hinten hält ein niedriger Riegel, damit niemand vom Führerstand fällt
    a, b = X(p['haus'][0]), X(.0)
    z = 1.48 if p['r'] > .8 else 1.36
    yf, yt = p['hy']
    g.kol([(a, 1.45), (b, 1.45), (b, -1.45), (a, -1.45)], .1, p['yk'] + p['r'])
    x0 = X(p['haus'][1])
    r = .55 if p.get('tender') else 0
    for q in (1, -1):
        za, zb = sorted((q * z, q * (z - .06)))
        g.kol([(x0 - r, zb), (a, zb), (a, za), (x0 - r, za)], .3, yt)
    b = p['bf'] * .92
    g.kol([(a - .50, b), (a, b), (a, -b), (a - .50, -b)], yf, yt)
    g.kol([(x0 - r, 1.4), (a, 1.4), (a, -1.4), (x0 - r, -1.4)], .3, yf - .02)
    return g
