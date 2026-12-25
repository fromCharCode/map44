"""Fernstufe eines Wahrzeichens: dasselbe Bauskript mit grober Gliederung, dazu alle Figuren stark ausgedünnt, je Werkstoff ein Netz.

landmarks.gd blendet diesen einen Knoten (grob) ab 70 m Abstand statt der vielen Einzelteile ein und nimmt ihn in der Nähe als Schattenkörper.
Verdeckung und Anstrahlung werden nicht neu gebacken, sondern von den nächsten Eckpunkten des genauen Netzes übernommen.
"""
import math

import bpy
import numpy as np
from mathutils.kdtree import KDTree

import lmlib

GLIED_WEIT = .30        # Weitstufe ab 200 m (landmarks.gd, WEIT_AB): Umriss, Giebel, Türme und Gauben, Fenster als Felder auf der Wand
GLIED = .09             # Glieder darunter entfallen: aus 70 m kleiner als ein Bildpunkt (landmarks.gd, GROB_AB)
OHNE = {'LaternenGlas', 'Kerzenschaft', 'Fontaene'}


class Naechste:
    """Werte des genauen Netzes an beliebigen Stellen: Mittel der nächsten Eckpunkte mit ähnlicher Normale"""

    def __init__(self, V, N, W):
        self.N, self.W = N, W
        self.t = KDTree(len(V))
        for i, p in enumerate(V.tolist()):
            self.t.insert(p, i)
        self.t.balance()

    def __call__(self, V, N, k=6):
        out = np.empty((len(V),) + self.W.shape[1:])
        for i, p in enumerate(V.tolist()):
            tr = self.t.find_n(p, k)
            j = np.array([q[1] for q in tr])
            d = np.array([q[2] for q in tr])
            g = np.maximum(.02, self.N[j] @ N[i]) ** 2 / (d * d + .01)
            out[i] = (self.W[j] * g.reshape((-1,) + (1,) * (self.W.ndim - 1))).sum(0) / g.sum()
        return out


def ausduennen(v, f, ziel):
    """Netz mit Blender auf rund 'ziel' Dreiecke verringern (Spielkoordinaten bleiben, gerechnet wird nur mit den Punkten)"""
    if len(f) <= ziel:
        return v, f
    me = bpy.data.meshes.new('d')
    me.from_pydata(v.tolist(), [], f.tolist())
    ob = bpy.data.objects.new('d', me)
    bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new('d', 'DECIMATE')
    md.ratio = ziel / len(f)
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    ev.calc_loop_triangles()
    a = np.empty(len(ev.vertices) * 3, np.float32)
    ev.vertices.foreach_get('co', a)
    b = np.empty(len(ev.loop_triangles) * 3, np.int32)
    ev.loop_triangles.foreach_get('vertices', b)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return a.reshape(-1, 3).astype(float), b.reshape(-1, 3)


def figur_ziel(hoehe):
    """Dreiecke einer Figur in der Fernstufe nach ihrer Höhe in Metern: Kapitellschmuck 40, Statue 200, höchstens 250"""
    return int(min(250, max(40, 50 * hoehe ** 1.9)))


def bauen(mod, figs, V, N, ao, fl, mit_figuren=True, weit=False):
    """-> [(Werkstoff, V, N, U, C, F)]; V, N, ao, fl vom gebackenen genauen Netz. Mit Figurenbibliothek stehen die Figuren als eigene
    Grundmodelle im GLB (figurstufen.py) und fehlen hier"""
    lmlib.GROB, lmlib.FLACH = (GLIED_WEIT, True) if weit else (GLIED, False)
    try:
        g = mod.bau()
        teile = g.merge()
    finally:
        lmlib.GROB, lmlib.FLACH = 0.0, False
    wert = Naechste(V, N, np.stack([ao, fl], 1))
    sammlung = {}
    for (gr, mat), (v, n, u, c, f) in teile.items():
        if gr == 'nah' or mat in OHNE or not len(f):
            continue
        if gr != 'glas':
            c[:, [0, 3]] = wert(v, n)
        sammlung.setdefault(mat, []).append((v, n, u, c, f))
    # Figuren: je Netz und Größenklasse einmal ausdünnen, dann an ihre Plätze setzen
    netze, zahl = {}, 0
    for i, (nm, p, yaw, s) in enumerate(g.inst if mit_figuren else []):
        v0, n0, f0, c0 = figs[nm]
        ziel = figur_ziel(float(np.ptp(v0[:, 1])) * s)
        if weit:
            if ziel < 60:
                continue
            ziel = max(40, ziel // 3)
        klasse = int(round(math.log2(ziel) * 2))
        if (nm, klasse) not in netze:
            v, f = ausduennen(v0, f0, int(2 ** (klasse / 2)))
            t = KDTree(len(v0))
            for q, r in enumerate(v0.tolist()):
                t.insert(r, q)
            t.balance()
            j = np.array([t.find(r)[1] for r in v.tolist()])
            netze[(nm, klasse)] = v, n0[j], c0[j], f
        v, n, c, f = netze[(nm, klasse)]
        a, b = math.cos(yaw), math.sin(yaw)
        R = np.array([[a, 0, b], [0, 1, 0], [-b, 0, a]])
        sammlung.setdefault(g.figmat.get(i, 'Stone'), []).append((v @ R.T * s + np.array(p), n @ R.T, np.zeros((len(v), 2)), c.astype(float), f))
        zahl += len(f)
    out = []
    for mat, L in sorted(sammlung.items()):
        off = np.cumsum([0] + [len(t[0]) for t in L])
        out.append((mat,) + tuple(np.concatenate([t[i] for t in L]) for i in range(4)) + (np.concatenate([t[4] + o for t, o in zip(L, off)]),))
    print(f'   {"Weitstufe" if weit else "Fernstufe"}: {sum(len(t[-1]) for t in out)} Dreiecke in {len(out)} Flächen, davon Figuren {zahl}')
    return out
