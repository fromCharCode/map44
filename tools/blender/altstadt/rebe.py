"""Rebstück der Weinberge an den Elbhängen: 2,4 m Zeile mit zwei Stöcken, einem Pfahl und Laubwand am Draht.

Nutzt Zweigkarten und Dateiformat des Baumgenerators (veg_trees.py), Blatt des Ahorns, das dem Weinlaub am nächsten kommt.
Maße nach Fotos: Laubwand rund 0,65 bis 1,95 m hoch und 0,5 m dick, Pfähle 2,0 m.
Aufruf: python rebe.py <zielordner>
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import veg_trees as vt

LANG, HOCH, DICK = 2.4, 1.98, .23


def rebe(seed=7):
    rng = np.random.default_rng(seed)
    n = 58
    # Fußpunkte der Triebe gleichmäßig in der Laubwand, oben etwas lichter, einzelne Ranken stehen über
    u = (np.arange(n) + rng.uniform(0, 1, n)) / n * LANG - LANG / 2
    u = u[rng.permutation(n)]
    y = .56 + 1.02 * (np.arange(n) + rng.uniform(0, 1, n)) / n
    seite = np.where(np.arange(n) % 2 == 0, 1.0, -1.0)
    z = seite * rng.uniform(.03, DICK, n) * (1 - .35 * (y - .56))
    b = np.stack([u, y, z], 1)
    d = vt.norm(np.stack([rng.normal(0, .55, n), rng.uniform(.25, 1.0, n), seite * rng.uniform(-.05, .5, n)], 1))
    o = np.stack([np.zeros(n), np.full(n, .35), seite], 1) + rng.normal(0, .35, (n, 3))
    nn = vt.norm(o - d * (o * d).sum(1, keepdims=True))
    s = rng.uniform(.36, .54, n)
    spitze = b[:, 1] + d[:, 1] * s
    b[:, 1] -= np.maximum(0, spitze - HOCH - rng.uniform(-.05, .14, n))
    b[:, 0] = np.clip(b[:, 0], -LANG / 2 + .05, LANG / 2 - .05)
    dens = vt.Density(b + d * s[:, None] * .5, s * s * .42, HOCH, .12)
    aus = []
    for lod, m in ((0, n), (1, 30), (2, 10)):
        mesh = vt.Mesh()
        for x in (-.62, .60) if lod < 2 else ():                    # Stöcke, unten knorrig
            p = np.array([[x, -.12, 0], [x + .03, .22, .02], [x - .02, .48, -.02], [x + .05, .74, .01], [x + .42, .84, 0]])
            r = np.array([.034, .026, .024, .022, .010])
            p, r = (p, r) if lod == 0 else (p[[0, 2, 3]], r[[0, 2, 3]])
            vt.tube(mesh, p, r, 6 if lod == 0 else 3, vt.BARK['furche'], HOCH, np.full(len(p), .55), np.zeros(len(p)), 0.0, rng=np.random.default_rng(3), tile=.5)
        p = np.array([[-1.17, -.2, 0], [-1.17, 2.0, 0]])            # Pfahl
        vt.tube(mesh, p, np.array([.026, .026]), 5 if lod == 0 else 3, vt.BARK['glatt'], HOCH, np.array([.8, 1.0]), np.zeros(2), 0.0, tile=.6)
        k = np.arange(n) if lod == 0 else vt.thin_out(np.random.default_rng(4), b, s, m)
        f = [1.0, 1.30, 1.95][lod]
        g = s[k] * f
        bs = b[k] - d[k] * (g * (1 - 1 / f) * .5)[:, None]
        bs[:, 1] = np.maximum(bs[:, 1], .42)
        vt.cards_mesh(mesh, bs, d[k], nn[k], g, vt.LEAF['ahorn'], dens, np.array([0, 1.15, 0]), HOCH, np.random.default_rng(9), np.random.default_rng(10).uniform(.1, .4, len(k)), [(1, 2), (1, 1), (1, 1)][lod])
        v, no, uv, uv2, c, i = mesh.arrays()
        L = uv2[:, 0] < 64
        # Normalen der Laubwand: nach vorn und hinten, oben zum Himmel. Sichtbarer Himmel nimmt nach unten ab
        fl = np.stack([np.zeros(len(v)), np.clip((v[:, 1] - 1.2) / .7, 0, 1), np.sign(v[:, 2]) * .9], 1)
        no[L] = vt.norm(fl + no * .55)[L]
        c[L, 0] = np.clip(.34 + .62 * (v[:, 1] - .5) / 1.4, .25, 1)[L]
        c[L, 3] *= .5
        aus.append((v, no, uv, uv2, c, i))
    return aus


if __name__ == '__main__':
    L = rebe()
    vt.write_glb(os.path.join(sys.argv[1], 'rebe.glb'), 'rebe', L)
    print('rebe', [len(l[5]) // 3 for l in L], [np.round(l[0].min(0), 2).tolist() + np.round(l[0].max(0), 2).tolist() for l in L])
