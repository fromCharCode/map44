"""Sucht an fertigen Hausmodellen fehlende Wandstücke: Stellen, an denen man von außen auf die Rückseite einer Wand sieht, also ins Haus hinein.

  python3 tools/blasewitz/wandlos.py                     alle Verzeichnisse mit Häusern unter godot/assets/models/blasewitz
  python3 tools/blasewitz/wandlos.py ost ufer            nur diese Verzeichnisse
  python3 tools/blasewitz/wandlos.py ost/Haus            ein Haus, auch Pfade zu einzelnen .glb gehen
  python3 tools/blasewitz/wandlos.py --alles ost         auch die kleinen Treffer (Schlitze an Traufen, einzelne Strahlen)

Braucht numpy und shapely. Rückgabewert 1, wenn Treffer gefunden wurden. Rechnet mit fünf Prozessen, etwa eine Sekunde je Haus.

Verfahren: Die Außenkanten kommen aus dem Kollisionskörper (_kollision). Vor jeder Kante gehen alle 0,5 m waagerechte Strahlen auf das Haus, senkrecht und je 20 Grad schräg. Trifft ein Strahl mehr als
0,4 m hinter der Kante als Erstes die Rückseite einer Fläche, fehlt davor die Wand. Gemeldet wird die Kante in Koordinaten des Modells mit der Lage der Treffer: Meter von links (von außen gesehen) und Höhe.

Strahlen, die schon in einem Bauteil beginnen (Kante hinter Turm oder Vorbau, Dachüberstand), zählen nicht.
Kein Fehler sind meist: offene Loggien und Treffer nur knapp über der Traufe. Immer am Bild prüfen:
Der angegebene Azimut ist die Seite, von der aus man die Stelle sieht (0 Nord, 90 Ost).
"""
import math, os, sys
from multiprocessing import Pool
import numpy as np
from shapely.geometry import LineString, Point
from shapely.ops import polygonize, unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dachluecke import ORT, lade  # noqa: E402


def kanten(K):
    """Außenkanten (Anfang, Ende, Richtung nach außen) aus dem Kollisionskörper, dazu der Umriss"""
    S = set()
    for t in K:
        if np.ptp(t[:, 1]) > 0.5:
            p = {(round(float(a), 2), round(float(b), 2)) for a, b in t[:, [0, 2]]}
            if len(p) == 2:
                S.add(tuple(sorted(p)))
    um = unary_union(list(polygonize(unary_union([LineString(s) for s in S])))) if S else None
    aus = []
    for p, q in S if um is not None and not um.is_empty else ():
        p, q = np.array(p), np.array(q)
        L = math.dist(p, q)
        if L < 0.7:
            continue
        n = np.array([(q - p)[1], -(q - p)[0]]) / L
        innen = [um.contains(Point((p + q) / 2 + n * w)) for w in (0.15, -0.15)]
        if innen[0] == innen[1]:
            continue
        n = -n if innen[0] else n
        if (q - p) @ np.array([-n[1], n[0]]) < 0:                         # von außen gesehen links nach rechts
            p, q = q, p
        aus.append((p, q, n))
    return aus


def pruefe(pfad, alles=False):
    k, w = lade(pfad, "_kollision"), lade(pfad, "_nah")
    if k is None or w is None:
        return None
    T = w[0]
    a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    no, yu, yo = np.cross(e1, e2), T[:, :, 1].min(1), T[:, :, 1].max(1)
    zeilen = []
    for p, q, n in kanten(k[0]):
        L, u, tr = math.dist(p, q), (q - p) / math.dist(p, q), {}
        for y in np.arange(1.0, yo.max(), 0.5):
            i = np.where((yu <= y) & (yo >= y))[0]
            for g in (0, -20, 20):
                c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
                D = np.array([-n[0] * c + n[1] * s, 0.0, -n[0] * s - n[1] * c])
                h = np.cross(D, e2[i])
                det = (e1[i] * h).sum(1)
                ok = abs(det) > 1e-9
                inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
                for x in np.arange(0.3, L - 0.2, 0.5):
                    o = p + u * x - D[[0, 2]] * 0.9
                    v = np.array([o[0], y, o[1]]) - a[i]
                    f, r = (v * h).sum(1) * inv, np.cross(v, e1[i])
                    b, t = (D * r).sum(1) * inv, (e2[i] * r).sum(1) * inv
                    drin = ok & (f >= 0) & (b >= 0) & (f + b <= 1)
                    m, z = drin & (t > 0), drin & (t < 0)
                    if z.any() and no[i[np.argmax(np.where(z, t, -1e9))]] @ D < 0:
                        continue                                          # hinter dem Anfang liegt eine Vorderseite: der Strahl beginnt in einem Bauteil oder unter einem Dachüberstand
                    if m.any():
                        j = np.argmin(np.where(m, t, 1e9))
                        if no[i[j]] @ D > 0 and t[j] > 1.3:
                            tr.setdefault((round(float(x), 1), round(float(y), 1)), set()).add(g)
        P = [k_ for k_, g in tr.items() if len(g) >= 2]
        if not P:
            continue
        xs, ys = [w[0] for w in P], [w[1] for w in P]
        if len(P) >= (4 if alles else 6) and (alles or max(ys) - min(ys) >= 1.5):
            zeilen.append("  wandlos  %4.1f m²  Wand (%.1f %.1f) bis (%.1f %.1f), %.1f m lang, Azimut %d: %.1f bis %.1f m von links, Höhe %.1f bis %.1f" % (
                len(P) * 0.25, *p, *q, L, round(math.degrees(math.atan2(n[0], -n[1]))) % 360, min(xs), max(xs), min(ys), max(ys)))
    return zeilen


def _eins(w):
    return w[0], pruefe(*w)


def lauf(argv):
    alles = "--alles" in argv
    ziele, pfade = [w for w in argv if not w.startswith("--")], []
    for z in ziele or sorted(os.listdir(ORT)):
        o = z if os.path.exists(z) else os.path.join(ORT, z)
        if os.path.isdir(o):
            pfade += [os.path.join(o, f) for f in sorted(os.listdir(o)) if f.endswith(".glb")]
        elif os.path.exists(o) or os.path.exists(o + ".glb"):
            pfade.append(o if o.endswith(".glb") else o + ".glb")
    n = m = 0
    with Pool(5) as P:
        for pfad, r in P.imap(_eins, [(p, alles) for p in pfade]):
            if r is None:
                continue
            n += 1
            if r:
                m += 1
                print(os.path.relpath(pfad, ORT))
                print("\n".join(r), flush=True)
    print("%d Häuser geprüft, %d mit fehlenden Wandstücken" % (n, m))
    return 1 if m else 0


if __name__ == "__main__":
    sys.exit(lauf(sys.argv[1:]))
