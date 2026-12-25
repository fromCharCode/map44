"""Kastenlinden der Brühlschen Terrasse: hochstämmige Linden, die Kronen zu einem geschlossenen Block geschnitten.

Nutzt den Baumgenerator des Projekts (veg_trees.py: Raumkolonisation, Zweigkarten, drei Detailstufen) mit einer kastenförmigen
Krone. Maße aus Fotos: Stamm bis 2,2 m frei, Kronenoberkante rund 5,6 m, Pflanzabstand rund 4,4 m.
Aufruf: python kastenlinde.py <zielordner> [Namensanfang]
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import veg_trees as vt

HALB, UNTEN, OBEN = 2.28, 2.15, 5.55
SORTEN = {
    'kastenlinde_a': dict(H=OBEN, R=HALB, base=UNTEN, dbh=.155, env=vt.BREIT, lead=.52, clump=.80, cards=1500, size=.74, leaf='linde', bark='furche', trop=.12, seed=61, gnarl=.17),
    'kastenlinde_b': dict(H=OBEN, R=HALB, base=UNTEN, dbh=.135, env=vt.BREIT, lead=.50, clump=.80, cards=1500, size=.74, leaf='linde', bark='furche', trop=.12, seed=74, gnarl=.20),
}
MASS = {OBEN: (HALB, UNTEN, OBEN, 2800, 620)}      # halbe Breite, Unter- und Oberkante, Zahl der Punkte und Randkarten


def punkte(m, rng):
    """Anziehungspunkte gleichmäßig im Kasten, an den Schnittflächen dichter"""
    if m['H'] not in MASS:
        return _punkte(m, rng)
    HALB, UNTEN, OBEN, n, _ = MASS[m['H']]
    p = np.stack([rng.uniform(-HALB, HALB, n), rng.uniform(UNTEN + .15, OBEN - .1, n), rng.uniform(-HALB, HALB, n)], 1)
    k = rng.random(n) < .45
    a = rng.integers(0, 2, n) * 2
    p[k, a[k]] = np.sign(p[k, a[k]]) * rng.uniform(HALB - .35, HALB, k.sum())
    return p, p[:40]


def karten(m, daten, rng):
    """Zweigkarten wie beim freien Baum, danach auf den Schnitt zurückgenommen; dazu eine dichte Lage auf den Schnittflächen"""
    b, d, n, s, c = _karten(m, daten, rng)
    if m['H'] not in MASS:
        return b, d, n, s, c
    HALB, UNTEN, OBEN, _, N = MASS[m['H']]
    fl = rng.choice(5, N, p=[.17, .17, .17, .17, .32])
    u, v = rng.uniform(-HALB, HALB, N), rng.uniform(UNTEN + .1, OBEN - .05, N)
    q = np.zeros((N, 3))
    aus = np.zeros((N, 3))
    for i, (ax, vz) in enumerate(((0, 1), (0, -1), (2, 1), (2, -1))):
        k = fl == i
        q[k, ax], q[k, 2 - ax], q[k, 1] = vz * (HALB - .32), u[k], v[k]
        aus[k, ax] = vz
    k = fl == 4
    q[k] = np.stack([u[k], np.full(k.sum(), OBEN - .34), rng.uniform(-HALB, HALB, k.sum())], 1)
    aus[k, 1] = 1
    dr = vt.norm(aus * .55 + rng.normal(0, .55, (N, 3)) + np.array([0, .25, 0]))
    no = aus * .9 + vt.UP * .4 + rng.normal(0, .35, (N, 3))
    no = vt.norm(no - dr * (no * dr).sum(1, keepdims=True))
    b, d, n, s = np.concatenate([b, q]), np.concatenate([d, dr]), np.concatenate([n, no]), np.concatenate([s, rng.uniform(.5, .78, N)])
    # Spitze jeder Karte bleibt im Kasten, einzelne Triebe stehen über den Schnitt hinaus
    spitze = b + d * (s * .8)[:, None]
    frei = rng.uniform(-.06, .16, len(b))
    lim = np.stack([HALB + frei, np.full(len(b), OBEN) + frei * 1.4, HALB + frei], 1)
    b = b + np.minimum(0, lim - spitze) * (spitze > lim)
    b[:, [0, 2]] += (np.maximum(0, -lim[:, [0, 2]] - spitze[:, [0, 2]]))
    tief = np.minimum(b[:, 1], b[:, 1] + d[:, 1] * s)
    b[:, 1] += np.maximum(0, UNTEN - .12 - tief)
    return b, d, n, s, np.array([0, (UNTEN + OBEN) / 2, 0])


_punkte, _karten = vt.attractors, vt.place_cards
vt.attractors, vt.place_cards = punkte, karten
vt.MODELS.update(SORTEN)


def bauen(ziel, nur=''):
    for nm in SORTEN:
        if not nm.startswith(nur):
            continue
        L, _ = vt.build(nm)
        vt.write_glb(os.path.join(ziel, nm + '.glb'), nm, L)
        print(nm, [len(l[5]) // 3 if np.ndim(l[5]) == 1 else len(l[5]) for l in L])


if __name__ == '__main__':
    bauen(*sys.argv[1:3])
