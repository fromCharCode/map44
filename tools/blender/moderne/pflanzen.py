"""Bepflanzung der modernen Bauten: Kübel, Beete, Hecken und Bäume auf Höfen und Terrassen.

Die Modelle tragen nur noch Kübel und Erde. Nahe der Kamera setzt moderne.gd die Pflanzen des Spiels ein (assets/models/vegetation, wie in den
Kleingärten), denn Blätter aus einfachen Flächen sehen daneben aus wie Papier. Die Plätze stehen in pflanzen.json, je Modell und Art als
[x, y, z, Drehung in Grad, Maßstab x, y, z] in den Achsen des Modells. In den Fernstufen bleiben einfache Körper im Modell.
"""
import json
import math
import os

import lmlib

# Höhe und Halbmesser der Netze (tools/blender/veg_trees.py), die Hecke ist 1 m lang, 1 m hoch und 0,7 m dick
MASS = {'strauch_a': (2.5, 1.35), 'strauch_b': (1.35, .90), 'strauch_c': (3.6, 1.70), 'obst_a': (4.8, 2.1), 'obst_b': (4.0, 1.5), 'ahorn_b': (9.0, 2.9),
        'linde_b': (9.5, 2.9), 'hecke_a': (1.0, .35)}
LISTE = {}


def setze(art, x, y, z, h, r, dreh=None):
    """Pflanze mit der Höhe h und dem Halbmesser r, Fuß bei y"""
    if lmlib.GROB:
        return
    if dreh is None:                                          # aus der Lage, damit der Zufallsgeber des Modells in Nah- und Fernstufe gleich weiterläuft
        dreh = (x * 97.3 + z * 57.1) % 360
    H, R = MASS[art]
    LISTE.setdefault(art, {})[(round(float(x), 3), round(float(y), 3), round(float(z), 3))] = (round(dreh % 360, 1), round(r / R, 3), round(h / H, 3), round(r / R, 3))


def hecke(w, s0, s1, d, y, h, dick=.5):
    """Schnitthecke entlang der Wand w von s0 bis s1, Mitte im Abstand d"""
    if lmlib.GROB:
        return
    n = max(1, round(s1 - s0))
    l = (s1 - s0) / n
    a, b = w.xz(s0, d), w.xz(s1, d)
    dreh = -math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    for i in range(n):
        x, z = w.xz(s0 + l * (i + .5), d)
        # jedes zweite Stück umgedreht, sonst wiederholt sich dieselbe Hecke sichtbar
        LISTE.setdefault('hecke_a', {})[(round(float(x), 3), round(float(y), 3), round(float(z), 3))] = (round((dreh + 180 * (i % 2)) % 360, 1), round(l * 1.05, 3), round(h, 3), round(dick / .7, 3))


def schreibe(datei, mitte, ziel):
    """Plätze eines Modells in pflanzen.json eintragen; ein Modell ohne Pflanzen verliert seinen Eintrag"""
    p = os.path.join(ziel, 'pflanzen.json')
    alle = json.load(open(p)) if os.path.exists(p) else {}
    alle.pop(datei, None)
    if LISTE:
        alle[datei] = {art: [[round(x - mitte[0], 3), y, round(z - mitte[1], 3), *m] for (x, y, z), m in sorted(L.items())] for art, L in sorted(LISTE.items())}
    with open(p, 'w') as f:
        f.write('{\n' + ',\n'.join('"%s": %s' % (k, json.dumps(v)) for k, v in sorted(alle.items())) + '\n}\n')
