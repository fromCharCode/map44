"""Freistehende Villen in Blasewitz: Aufsatz auf tools/loebtau/nord/haus.py (dort: Fronten, Fenster, Giebel, Gauben, Helme, Rückwände, LoD2-Dach).

KURZANLEITUNG
  Sammlung anlegen (tools/blasewitz/<teil>/haeuser.py), je Haus eine Beschreibung:

    from villa import *                                       # liefert auch e, d, oeffnung, verteile, st aus haus.py
    V = Sammlung("ufer")                                      # Ziel godot/assets/models/blasewitz/ufer
    @V.haus("kku92", "HGHh", "414_5656")                      # Name, letzte vier Zeichen der gid (oder Liste), Kachel
    def kku92(h):
        '''Käthe-Kollwitz-Ufer 92. Foto <Datei auf Commons>. ANNAHME: ...'''
        A = stil("Putzcreme", [(1.0, 0.9, 1.9), (4.6, 0.8, 1.9)], sockel=1.0, rahmen="Fensterdunkel")      # Geschosse: (Fußboden, Brüstung, Fensterhöhe)
        h.rundum(A, {0: [e(1.5), d(4.0)], (3, 4): [], 7: dict(achsen=[...], oben=5.0)})                    # Kanten nach dem Plan, der Rest bekommt schlichte Achsen
        h.dazu("turm", h.bei(2, 0.4, 0.8), 1.5, 12.0, helm=ZWIEBEL)                                        # Bauteile: Name der Methode ohne s
        return dict(dach="Ziegeldach")
    if __name__ == "__main__": V.lauf()

  haeuser.py <karte/tiles> [Name ...]     bauen, dazu modelle.json, aussehen.json, MANIFEST.json
  haeuser.py <karte/tiles> plan Name ...  Kanten des Umrisses ausgeben (Nummer, Länge, Himmelsrichtung, Traufe). Bild dazu: $S/blasewitz/plan.py

  Kanten laufen von außen links nach rechts um das Haus (Nord, West, Süd, Ost), Nummer 0 beginnt an der Nordostecke. Wo eine Front verlangt wird, geht eine Kantennummer,
  ein Paar (von, bis) für mehrere Kanten einer Flucht oder ((x, z), (x, z)). Höhen zählen ab dem Hausfuß (ref der Karte), x längs der Front von links, Tiefen t nach hinten positiv.

  h.traufen({(0, 3): 11.7}, sonst=9.5) vor rundum(): wirkliche Traufhöhen, wo das LoD2 nur den niedrigsten Dachpunkt führt. Dachpunkte je Kante: $S/blasewitz/dach.py <Kopie> <kachel:gid4>.
  Rückgabe der Beschreibung (dict): dach, giebelstoff, mansardstoff, ohnedach=(Teile), ohnegiebel=(Teile), dachhub=(alte, neue Traufe), dachloch=[((p, q), x0, x1, Tiefe)] (Dach im Streifen vor und bis Tiefe hinter der Front
  weg), dachmin={Teil: Höhe} (schiefe Traufe gerade), teiltraufe={Teil: Höhe} (falsche Höhe eines Bauteils, etwa ein Baum), auch_weg=(gid4, ...) (Vorbauten, die die Karte als eigenes Gebäude führt), walm=[(Front, y, Neigung, x0, x1, First)] (Schopfwalm), tuer=[(Front, x, Tiefe)] (Haustür für Pforte und Gartenweg, sonst aus treppe und art="tuer" abgeleitet), kranz=False, kranz_ohne=(Kanten), kranz_dazu=[(Höhe, Linienzug)], saum=False.

  Werkstoffe: alle Namen aus stadtteilbauten.gd und loebtau_nord.gd (Klinkerrot, KlinkerDunkel, Sandstein, Quaderstein, Sockelstein, Ziegeldach, Biberschwanz, Schiefer, Fensterweiss,
  Fensterdunkel, Holzbraun, Gusseisen, Rinne ...). Eigene Töne je Haus über den Namen: Putz#cbb58c, Klinker#8a4030, Stein#b5a583, Dach#7c4a38, Schiefer#50555c, Glatt#3b2a20 (sRGB).
  Farben so angeben, wie das Foto sie zeigt: blasewitz_villen.gd dämpft sie für das Spiellicht. Sockel, Balustraden und Treppen aus Stein# werden von selbst grauer und dunkler (Sockel#, Altstein#).

  Bauteile (alle mit h.dazu("name", ...)):
    turm(ort, r, y1, seiten=16, y0=None, reihen=[(Sohle, Höhe)], wo=(Azimute), helm=Profil)   rund (16) oder eckig (8, 4), ab Gelände oder mit Kragstein ab y0; auch für Erkertürme
    giebelwand(f, kontur, stoff, loecher, first=(x, h), fach=[...])     Giebel über der Front; kontur aus dreieck(), schweif(), stufen(); fach: Balken [(x0, y0, x1, y1)] oder rauten()
    ortgang(f, kontur, ueber, sprengwerk=True)                          vorstehendes Dach am Giebel mit Windbrettern, dazu Sprengwerk
    laube(f, x0, x1, y, tiefe, hoch, felder, brust, dach)               Holzveranda, Holzloggia, Holzbalkon
    arkade(f, x0, x1, y0, y1, tiefe, n)                                 steinerne Loggia oder Altan auf Säulen mit Bögen (bogen=False: gerader Sturz), oben Terrasse mit Brüstung
    bruestung(zug, y, art)                                              Docken, Gitter oder Mauer über einem Linienzug
    treppe(f, x, b, oben, stufen, lauf="vor"|"links"|"rechts")          Freitreppe mit Wangen
    eckquader(nr=None), baenderung(f, y0, y1, n), gesims(y, hoch, vor, zug)   Werkstein: Ecken, Bänder im Klinker, umlaufendes Gesims
    zwerchhaus(f, x0, x1, y0, y1, loecher, form, hoch, tiefe)           Aufbau über der Traufe mit Walm-, Sattel-, Bogen- oder Schleppdach, auch für breite Gauben
    altan(h.zug(von, bis), y), pult(f, x0, x1, tiefe, aussen, innen)    Terrasse auf einem Vorbau; Pultdach vor der Front
    ueberstand(ueber, neig)                                             breite Traufe mit Untersicht und Sparrenköpfen statt Kranzgesims (kranz läuft sonst von selbst, kranz=False schaltet ab)
    dachstueck([((x, z, h), (x, z, h), (x, z, h))])                     Lücke im LoD2-Dach schließen. Jedes Bauteil nimmt fern=False: entfällt in der Fernstufe
    kamin(ort, y0, y1), knauf(ort, y), gaube wie in haus.py (h.dazu("dachgaube", f, x, y, ...))
"""
import json
import math
import os
import sys

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.join(HIER, "..", "..")
sys.path.insert(0, os.path.join(WURZEL, "tools", "loebtau", "nord"))
sys.path.insert(0, os.path.join(WURZEL, "tools"))
from shapely import constrained_delaunay_triangles  # noqa: E402
from shapely.geometry import LineString, Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import haus as H_  # noqa: E402
import lod2_parts as lp  # noqa: E402
from haus import R0, UP, kappen, frei as frei_, Haus, Rahmen, aufsatz, balkon, d, e, flaeche, kiste, oeffnung, prisma, spann, st, verteile  # noqa: E402,F401
from bau import bogen, dreh, eck, fernscheibe, leibung, leiste, umlauf  # noqa: E402
from lib import eins, schreibe, v  # noqa: E402
from neubau import karte  # noqa: E402

# Turmhelme: [(halbe Breite geteilt durch r, Höhe geteilt durch r)]
KEGEL = [(1.18, 0.0), (1.0, 0.22), (0.02, 2.6)]
SPITZ = [(1.18, 0.0), (0.95, 0.28), (0.02, 3.6)]
ZWIEBEL = [(1.10, 0.0), (1.02, 0.12), (1.10, 0.55), (1.06, 1.0), (0.82, 1.45), (0.45, 1.75), (0.22, 1.95), (0.16, 2.3), (0.02, 3.1)]
HAUBE = [(1.12, 0.0), (0.86, 0.28), (0.72, 0.85), (0.70, 1.08), (0.84, 1.20), (0.86, 1.42), (0.76, 1.68), (0.50, 1.90), (0.18, 2.05), (0.08, 2.20), (0.02, 2.65)]
GLOCKE = [(1.18, 0.0), (1.02, 0.15), (0.98, 0.6), (0.86, 1.05), (0.60, 1.5), (0.30, 1.8), (0.10, 2.05), (0.02, 2.5)]


# Fernstufe: Wände ohne ausgeschnittene Öffnungen, Fenster als drei Flächen davor (Gewände, Rahmen, Glas). wand, gewaende und scheibe werden dafür in haus.py und hier gemeinsam umgestellt
_GENAU = (H_.wand, H_.gewaende, H_.scheibe)
wand, gewaende, scheibe = _GENAU


def _wand_fern(n, mat, R, unten, oben, loecher=(), farbe=st(), t=0.0):
    _GENAU[0](n, mat, R, unten, oben, (), farbe if not callable(farbe) else st(0.38), t)


def _gewaende_fern(n, R, loecher, mat, s, gw=0.17, sohle=True, f=st(0.42, 0.0)):
    g = [spann(o) for o in loecher]
    x0, x1, y0, y1 = min(q[0] for q in g) - gw, max(q[1] for q in g) + gw, min(q[2] for q in g) - 0.1, max(q[3] for q in g) + gw
    n.vieleck(mat, [R.p(*w, -0.02) for w in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], f, None, R.a)
    return x0, x1, y1


def _scheibe_fern(n, R, o, s, rahmen, key, art="kreuz", raum=0, tief=0.0):
    x0, x1, y0, y1 = spann(o)
    m = (x0 + x1) / 2
    rb = min((x1 - x0) / 2 + 1.0, 8.0)
    k = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    fernscheibe(n, R, k, -0.035, rahmen, "GlasHaus", 0.32, (1, raum / 16, H_.zufall(*key), rb / 8), [(x - m, y - y1) for x, y in k])


def _oeffnung_mittel(x, b, y0, y1, form="gerade"):
    if form == "segment":
        return bogen(x, b, y1 - 0.13, y0, 0.13, 3)
    if form == "rund":
        return bogen(x, b, y1 - b / 2, y0, None, 5)
    if form == "korb":
        return bogen(x, b, y1 - b * 0.28, y0, b * 0.28, 4)
    return _GENAU_O(x, b, y0, y1, form)


_GENAU_O = H_.oeffnung


def _wand_nah(n, mat, R, unten, oben, loecher=(), farbe=st(), t=0.0):
    _GENAU[0](n, mat, R, unten, oben, loecher, farbe, t)
    if not _im_gewaende:
        _putz[:] = _putz[-9:] + [(mat, R, t, min(w[1] for w in unten), max(w[1] for w in oben), min(w[0] for w in unten), max(w[0] for w in unten))]


def _gewaende_nah(n, R, loecher, mat, s, *a, **k):
    """Ablaufspuren unter der Sohlbank: dunkle Mitte, nach unten und zu den Seiten auslaufend"""
    for o in loecher if k.get("sohle", True) else ():
        x0, x1, y0, _ = spann(o)
        # Wand, auf der das Fenster sitzt: gleiche Außenrichtung, Sohlbank in ihrer Höhe, Fenstermitte in ihrer Breite (Giebel bauen danach noch ihre Rückwand)
        w = next((w for w in reversed(_putz) if float(np.dot(w[1].a, R.a)) > 0.99 and w[3] + 0.25 < y0 - 0.1 < w[4]
                  and w[5] < float(np.dot(R.p((x0 + x1) / 2, 0, 0) - w[1].p(0, 0, 0), w[1].p(1, 0, 0) - w[1].p(0, 0, 0))) < w[6]), None)
        if w is None or y0 < 1.2 or not w[0].startswith(("Putz", "Klinker")):
            continue
        t = float(np.dot(w[1].p(0, 0, w[2]) - R.p(0, 0, 0), R.p(0, 0, 1) - R.p(0, 0, 0))) - 0.006
        if abs(t) < 0.3:
            m, u = (x0 + x1) / 2 + (H_.zufall(round(x0, 2), round(y0, 2)) - 0.5) * 0.4, max(w[3] + 0.02, y0 - 0.8 - 0.6 * H_.zufall(round(y0, 2), round(x1, 2)))
            for a_, b_, fa, fb in ((x0 - 0.16, m, 0.42, 0.74), (m, x1 + 0.16, 0.74, 0.42)):
                n.vieleck(w[0], [R.p(a_, u, t), R.p(b_, u, t), R.p(b_, y0 - 0.1, t), R.p(a_, y0 - 0.1, t)], [st(0.40), st(0.40), st(fb), st(fa)], None, R.a)
    _im_gewaende.append(1)
    try:
        return _GENAU[1](n, R, loecher, mat, s, *a, **k)
    finally:
        _im_gewaende.pop()


_putz, _im_gewaende = [], []                                              # zuletzt gebaute Wandflächen: Werkstoff, Rahmen, Tiefe, Unter- und Oberkante, linker und rechter Rand


def altstein(stoff, fuer="Altstein"):
    """Sockel, Balustraden und Treppen: derselbe Stein, aber grauer und dunkler als die Gewände (blasewitz_villen.gd)"""
    return fuer + stoff[5:] if stoff and stoff.startswith("Stein#") else "Sandsteingrau" if stoff == "Sandstein" else stoff


def _stufe(s):
    global wand, gewaende, scheibe, oeffnung
    H_.oeffnung = oeffnung = _GENAU_O if s == 0 else _oeffnung_mittel
    wand, gewaende, scheibe = (_wand_fern, _gewaende_fern, _scheibe_fern) if s == 2 else (_wand_nah, _gewaende_nah, _GENAU[2]) if s == 0 else _GENAU
    _putz.clear()
    H_.wand, H_.gewaende, H_.scheibe = wand, gewaende, scheibe


def stil(wand_, geschosse, sockel=0.9, stein="Sandstein", rahmen="Fensterweiss", b=1.05, eg=None, **k):
    """Angaben, die für alle Fronten gelten. geschosse: (Fußboden, Brüstung, Fensterhöhe[, weitere Schlüssel der Reihe]); eg: anderer Wandstoff im Erdgeschoss"""
    reihen = []
    for i, (y, br, fh, *mehr) in enumerate(geschosse):
        reihen.append({"y": y, "stoff": eg if eg and i == 0 else wand_, "br": br, "fh": fh, **(mehr[0] if mehr else {})})
    return {"sockel": sockel, "stein": stein, "rahmen": rahmen, "b": b, "reihen": reihen, **k}


# ---------------------------------------------------------------------- Umrisse von Giebeln: [(x, Höhe)] von links nach rechts
def dreieck(x0, x1, h):
    return [(x0, 0.0), ((x0 + x1) / 2, h), (x1, 0.0)]


def schweif(x, punkte, k=5):
    """Geschweifter Giebel um die Mitte x aus der linken Hälfte, von unten nach oben: (halbe Breite, Höhe[, Bauch]). Bauch: Ausbiegung des Stücks bis zu
    diesem Punkt im Verhältnis zu seiner Länge, positiv nach außen, negativ hohl. Endet die Hälfte nicht bei Breite 0, ist der Giebel oben gerade."""
    li = [(-punkte[0][0], punkte[0][1])]
    for (a, ya, *_), (b, yb, *w) in zip(punkte, punkte[1:]):
        w = w[0] if w else 0.0
        dx, dy = a - b, yb - ya
        for i in range(1, (k if w else 1) + 1):
            t = i / (k if w else 1)
            li.append((-a + dx * t - dy * w * 4 * t * (1 - t), ya + dy * t + dx * w * 4 * t * (1 - t)))
    re = [(-a, c) for a, c in li[::-1]]
    return [(x + a, c) for a, c in li + (re[1:] if li[-1][0] > -1e-6 else re)]


def stufen(x, punkte):
    """Treppengiebel: linke Hälfte als (halbe Breite, Höhe der Stufe)"""
    li, h0 = [], 0.0
    for b, h in punkte:
        li += [(-b, h0), (-b, h)]
        h0 = h
    return [(x + a, c) for a, c in li + [(-a, c) for a, c in li[::-1]]]


def rauten(kontur, teil=1.1, steil=1.35, frei=()):
    """Gekreuzte Streben im Fachwerkgiebel, frei: ausgesparte Rechtecke (x0, x1, y0, y1)"""
    P = Polygon(kontur).buffer(-0.05)
    for x0, x1, y0, y1 in frei:
        P = P.difference(Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]))
    a0, b0, a1, b1 = P.bounds
    aus, h = [], b1 - b0
    m = (a0 + a1) / 2
    k = int((a1 - a0 + h / steil) / teil) + 1
    for i in range(-k, k + 1):
        for vz in (-1, 1):
            c = m + (i + 0.5) * teil
            s = P.intersection(LineString([(c, b0), (c + vz * h / steil, b1)]))
            aus += [(*g.coords[0], *g.coords[-1]) for g in getattr(s, "geoms", [s]) if g.length > 0.3]
    return aus


def fenster_oeffnen(n):
    """Wandflächen, die bis 0,3 m vor einer Scheibe liegen (Giebelstück des LoD2, Rückwand oder Wandscheibe über einer höher gezogenen Front), bekommen dort eine Öffnung.
    Zugesetzte Läden und Holzteile bleiben: Es zählen nur Putz, Mauerwerk und senkrechte Dachflächen. Scheiben, vor denen schon ein anderes Fenster sitzt, bleiben verdeckt"""
    glas = []
    for P, N, _, _ in n.teile.get("GlasHaus", ()):
        nn = N[0].astype(float)
        if abs(nn[1]) < 0.05:
            tt = np.array([nn[2], 0.0, -nn[0]])
            V = unary_union([Polygon(np.c_[P[k:k + 3] @ tt, P[k:k + 3, 1]]).buffer(0.004, join_style=2) for k in range(0, len(P), 3)])
            glas.append((nn, tt, float(P[0].astype(float) @ nn), V))
    offen = 0
    for mat, liste in n.teile.items():
        if not mat.startswith(("Putz", "Klinker", "Stein", "Altstein", "Quader", "Sockel", "Sandstein", "Dach#", "Schiefer")):
            continue
        for i, (P, N, U, C) in enumerate(liste):
            if abs(N[0][1]) > 0.05 or np.ptp(P[:, 1]) < 0.5:
                continue
            nn, tt = N[0].astype(float), np.array([N[0][2], 0.0, -N[0][0]], float)
            d = float(P[0].astype(float) @ nn)
            vor = [g for g in glas if g[0] @ nn > 0.99 and 0.015 < d - float(np.mean(np.array(g[3].bounds)[[0, 2]]) * (g[1] @ nn) + g[2] * (g[0] @ nn)) < 0.3]
            if not vor:
                continue
            neu, treffer = [], False
            for k in range(0, len(P), 3):
                A, B = P[k:k + 3].astype(float), np.c_[P[k:k + 3].astype(float) @ tt, P[k:k + 3, 1].astype(float)]
                D = Polygon(B)
                weg = [g[3] for g in vor if D.is_valid and D.area > 0.001 and D.intersection(g[3].buffer(-0.012, join_style=2)).area > 0.002
                       and not any(o is not g and o[0] @ g[0] > 0.9995 and g[2] + 0.02 < o[2] < d + 0.3 and o[3].buffer(0.1).intersects(g[3]) for o in glas)]
                if not weg:
                    neu.append((A, N[k:k + 3], U[k:k + 3], C[k:k + 3]))
                    continue
                treffer = True
                R = D.difference(unary_union(weg))
                M = np.linalg.inv(np.c_[B, np.ones(3)])                   # Gewichte der Ecken, damit Maßstab und Farbe des Stoffs weiterlaufen
                for T in getattr(R, "geoms", [R]):
                    for q in (constrained_delaunay_triangles(T).geoms if T.geom_type == "Polygon" and T.area > 1e-3 else ()):
                        Q = np.array(q.exterior.coords[:3])
                        w = np.c_[Q, np.ones(3)] @ M
                        if np.cross(*(np.diff(w @ A, axis=0))) @ nn < 0:
                            w = w[::-1]
                        neu.append((w @ A, w @ N[k:k + 3], w @ U[k:k + 3], w @ C[k:k + 3]))
            if treffer:
                offen += 1
                neu = neu or [(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 2)), np.zeros((0, 4)))]
                liste[i] = tuple(np.concatenate([x[j] for x in neu]).astype(np.float32) for j in range(4))
        liste[:] = [x for x in liste if len(x[0])]
    return offen


class Villa(Haus):
    TREPPE = 0.30
    OEFFNEN = False                                                       # True: verdeckte Fenster öffnen (fenster_oeffnen), je Haus mit oeffnen=False abzuschalten

    def __init__(self, teile, boden, angaben):
        super().__init__(teile, boden, angaben)
        self.liste, self.tuerme, self.ohne, self.giebelan, self.tr = [], [], [], [], {}
        ring = [np.array(p) for p in self.umriss.exterior.coords[:-1]]
        if self.umriss.exterior.is_ccw:                                   # Karte: z zeigt nach Süden. Umlauf Nord, West, Süd, Ost
            ring = ring[::-1]
        k = list(zip(ring, ring[1:] + ring[:1]))
        a = max(range(len(ring)), key=lambda i: ring[i][0] - ring[i][1])
        self.kanten = k[a:] + k[:a]

    # ------------------------------------------------------------------ Lage
    def f(self, f):
        """Front aus Kantennummer, Paar von Kantennummern oder Punktpaar"""
        if isinstance(f, (int, np.integer)):
            return tuple(self.kanten[f % len(self.kanten)])
        if isinstance(f[0], (int, np.integer)):
            return self.kanten[f[0] % len(self.kanten)][0], self.kanten[f[1] % len(self.kanten)][1]
        return np.asarray(f[0], float), np.asarray(f[1], float)

    def bei(self, f, x, tief=0.0):
        """Punkt in Spielkoordinaten: x Meter längs der Front, tief Meter dahinter (negativ: davor). x < 0 zählt vom Ende"""
        p, q = self.f(f)
        u = (q - p) / math.dist(p, q)
        return tuple(p + u * (x if x >= 0 else math.dist(p, q) + x) + np.array([u[1], -u[0]]) * tief)

    def lang(self, f):
        return math.dist(*self.f(f))

    def zug(self, von, bis):
        """Eckpunkte von Kante von bis Kante bis (auch über 0 hinweg)"""
        n = len(self.kanten)
        k = [(von + i) % n for i in range((bis - von) % n + 1)]
        return [self.kanten[i][0] for i in k] + [self.kanten[k[-1]][1]]

    @staticmethod
    def azimut(p, q):
        """Himmelsrichtung, in die die Front zeigt: 0 Nord, 90 Ost, 180 Süd, 270 West"""
        return math.degrees(math.atan2(-(q[1] - p[1]), -(q[0] - p[0]))) % 360

    def _teil(self, p, q):
        """Bauteil hinter der Kante"""
        i = Point(self._innen(p, q))
        return min((b for b in self.teile if not b.get("stacked")), key=lambda b: Polygon(b["rings"][0]).buffer(0).distance(i))

    def traufen(self, werte, sonst=None):
        """Traufhöhen je Kante vor rundum() setzen: {Kante oder (von, bis): Höhe}, sonst: alle übrigen Kanten. Das LoD2 nennt je Bauteil nur den niedrigsten Dachpunkt ($S/blasewitz/dach.py zeigt alle).
        Liegt das Dach über der Kante höher, schließt ein geschweifter Dachsaum die Lücke, so entsteht auch die Mansarde"""
        n = len(self.kanten)
        if sonst is not None:
            self.tr = {i: sonst for i in range(n)}
        for k, y in werte.items():
            for i in [k % n] if isinstance(k, int) else [(k[0] + i) % n for i in range((k[1] - k[0]) % n + 1)]:
                self.tr[i] = y

    def _kante(self, p, q):
        """Nummer der Umrisskante, auf der die Strecke liegt"""
        for i in self.tr:
            if self._an(p, q, [self.kanten[i]]):
                return i

    def dachrand(self, p, q, linie=False):
        """Höhe des LoD2-Dachs über der Strecke p-q: (niedrigster, höchster Punkt) oder None. linie: Höhen (am Anfang, am Ende)"""
        p, q = np.asarray(p, float), np.asarray(q, float)
        u, y = (q - p) / math.dist(p, q), []
        for t in (0.04, 0.27, 0.5, 0.73, 0.96):
            c = p + (q - p) * t + np.array([u[1], -u[0]]) * 0.08
            h = []
            for b in self.teile:
                D = b["roof"] or []
                for i in range(0, len(D) - 8, 9):
                    A, B, C = (np.array([D[i + k], D[i + k + 2]]) for k in (0, 3, 6))
                    n = (B - A)[0] * (C - A)[1] - (B - A)[1] * (C - A)[0]
                    if abs(n) < 1e-4:
                        continue
                    v_ = ((c - A)[0] * (C - A)[1] - (c - A)[1] * (C - A)[0]) / n
                    w = ((B - A)[0] * (c - A)[1] - (B - A)[1] * (c - A)[0]) / n
                    if v_ >= -1e-6 and w >= -1e-6 and v_ + w <= 1 + 1e-6:
                        h.append(D[i + 1] + v_ * (D[i + 4] - D[i + 1]) + w * (D[i + 7] - D[i + 1]) + b["ref"] - self.ref)
            y += [max(h)] if h else []
        return None if not y else (y[0], y[-1]) if linie else (min(y), max(y))

    def hoehe(self, p, q):
        i = self._kante(p, q) if self.tr else None
        if i is not None:
            return self.tr[i]
        b = self._teil(p, q)
        return b["ref"] + b["eave"] - self.ref

    def plan(self):
        for i, b in enumerate(self.teile):
            r = b["roof"] or [0, 0, 0]
            print("   Teil %d  %5.0f m²  Traufe %.2f  First %.2f%s" % (i, Polygon(b["rings"][0]).area, b["ref"] + b["eave"] - self.ref, max(r[1::3]) + b["ref"] - self.ref, "  gestapelt" if b.get("stacked") else ""))
        for i, (p, q) in enumerate(self.kanten):
            print("   %2d  L %5.2f  nach %3.0f°  Traufe %5.2f  Boden %5.2f  (%.1f, %.1f) bis (%.1f, %.1f)" % (i, math.dist(p, q), self.azimut(p, q), self.hoehe(p, q), self.grund(p, q), *p, *q))

    # ------------------------------------------------------------------ Beschreibung
    def rundum(self, A, besch, teil=3.2, schlicht=None):
        """Alle Kanten als Fronten. besch: {Kante oder (von, bis): Achsen | dict(achsen=..., oben=Höhe, wandstoff=..., weitere Angaben) | None}. None: Kante bleibt den Rückwänden (schlicht, Stoff rueckwand),
        "weg": keine Wand, etwa weil ein Turm davor steht. Was fehlt, bekommt gleichmäßig verteilte Achsen im Abstand teil, schlicht: Zusatz für diese Achsen, etwa dict(gewaende=None)"""
        n, zu = len(self.kanten), set()
        for k in besch:
            zu |= {k % n} if isinstance(k, int) else {(k[0] + i) % n for i in range((k[1] - k[0]) % n + 1)}
        alle = [(k, w) for k, w in besch.items()] + [(i, "auto") for i in range(n) if i not in zu]
        alle.sort(key=lambda t: (t[0] if isinstance(t[0], int) else t[0][0]) % n)
        for k, w in alle:
            if w is None:
                continue
            if w == "weg":
                self.ohne += [self.f(k)] if isinstance(k, int) else [self.kanten[(k[0] + i) % n] for i in range((k[1] - k[0]) % n + 1)]
                continue
            p, q = self.f(k)
            L, oben = math.dist(p, q), self.hoehe(p, q)
            if w == "auto":
                w = [e(x, **(schlicht or {})) for x in verteile(0.2, L - 0.2, max(1, round(L / teil)))] if L > 2.2 else []
            w = dict(w) if isinstance(w, dict) else {"achsen": w}
            top = w.get("oben", oben)
            alt = [r for r in A["reihen"] if r is A["reihen"][0] or r["y"] + r["br"] + r["fh"] * 0.8 < top]
            for x in w["achsen"]:                                     # Fenster, die über die Traufe hinausragen, entfallen
                x["je"] = {**{g: {"art": "-"} for g, r in enumerate(alt) if r["y"] + r["br"] + r["fh"] > top - 0.35}, **x.get("je", {})}
            if "wandstoff" in w:
                alt = [{**r, "stoff": w["wandstoff"]} for r in alt]
            self.front(p, q, {**A, "oben": top + 0.06, "reihen": alt, **w})
        self.a.setdefault("rueckreihen", tuple(r["y"] for r in A["reihen"]) + (99.0,) * (len(A["reihen"]) < 2))
        self.a.setdefault("rueckwand", A["reihen"][-1]["stoff"])

    def front(self, p, q, a):
        super().front(p, q, {**a, "sockelstoff": altstein(a.get("sockelstoff", "Sockelstein"), "Sockel")})

    _tief = None

    def grund(self, p, q):
        g = super().grund(p, q)
        return g if self._tief is None else min(g, self._tief)

    def _front(self, s, p, q, a, nr):
        """Alle Wände reichen bis zum tiefsten Punkt des Hauses, am Hang endet sonst ein Vorbau in der Luft"""
        if a.get("baender"):                                              # Bänder oberhalb der Wand hingen sonst frei in der Luft
            so = a.get("sockel") or 0.0                                   # ein Band, das in das Sockelgesims hineinreicht, beginnt darüber: beide lägen sonst in einer Ebene
            a = {**a, "baender": [(so, w[1] - so + w[0], *w[2:]) if w[0] < so < w[0] + w[1] - 0.02 else w for w in a["baender"] if w[0] + w[1] <= a.get("oben", self.traufe) + 0.12]}
        if not any(w.get("art") == "tuer" and "ab" not in w for x in a["achsen"] for w in (x, *x.get("je", {}).values())):
            self._tief = min(Haus.grund(self, *k) for k in self.kanten)
        try:
            super()._front(s, p, q, a, nr)
        finally:
            self._tief = None

    def tueren(self, wege):
        """Haustüren als [x, z, nx, nz]: Fuß der Freitreppe oder Schwelle, dazu die Richtung von der Wand weg. Haupteingang zuerst, Nebeneingänge nur zur Straße hin.
        wege: Linienzüge der Straßen. Eigene Angabe: Rückgabeschlüssel tuer=[(Front, x, Tiefe)]"""
        T = [(self.f(f), x, t) for f, x, t in self.a.get("tuer", ())]
        if not T:
            for name, a, k in self.liste:
                if name == "treppe":
                    f, x, b, _, n, lauf, tief = (*a, *(None, None, None, None, 6, "vor", 0.0)[len(a):])[:7]
                    n, lauf, tief = k.get("stufen", n), k.get("lauf", lauf), k.get("tiefe", tief)
                    T.append((self.f(f), x, -tief - n * self.TREPPE) if lauf == "vor" else (self.f(f), x + (-1 if lauf == "links" else 1) * n * self.TREPPE, -tief - b / 2))
            orte = [self._pkt(*w) for w in T]
            for p, q, a in self.fronten:
                for x in a["achsen"]:
                    if any(w.get("art") == "tuer" for w in (x, *x.get("je", {}).values())) and all(math.dist(self._pkt((p, q), x["x"], 0.0), o) > 5.0 for o in orte):
                        T.append(((p, q), x["x"], 0.0))
        aus = []
        for f, x, t in T:
            p, q = (np.asarray(w, float) for w in f)
            u = (q - p) / math.dist(p, q)
            nn, o = np.array([-u[1], u[0]]), np.asarray(self._pkt((p, q), x, t), float)
            z = min((w.interpolate(w.project(Point(o))) for w in wege), key=lambda w: w.distance(Point(o)), default=None)
            hin = 1.0 if z is None else float(nn @ (np.array([z.x, z.y]) - o)) / max(z.distance(Point(o)), 0.1)
            aus.append(((0 if z is None else z.distance(Point(o))) + (12.0 if hin < 0.3 else 0.0), hin >= 0.3, [round(float(w), 2) for w in (*o, *nn)]))
        aus.sort(key=lambda w: w[0])
        fertig = []                                                       # zwei Läufe derselben Freitreppe zählen einmal
        for i, (_, zur_strasse, w) in enumerate(aus):
            if (i == 0 or zur_strasse) and not any(w[2] * o[2] + w[3] * o[3] > 0.98 and math.dist(w[:2], o[:2]) < 25.0 for o in fertig):
                fertig.append(w)
        return fertig

    def dazu(self, name, *a, **k):
        """Bauteil vormerken. Türme und Giebel verdrängen dabei die Wände und Giebel des LoD2 an ihrer Stelle"""
        if name == "turm":
            ort, r = a[0], a[1]
            self.tuerme.append((Point(ort).buffer(r * 1.02), k.get("y0"), a[2]))
        if name == "giebelwand" and k.pop("ersetzt", True):
            self.giebelan.append(self.f(a[0]))
        self.liste.append((name, a, k))

    # ------------------------------------------------------------------ Eingriffe in haus.py
    def _auf_front(self, p, q):
        m = Point((np.asarray(p) + np.asarray(q)) / 2)
        return super()._auf_front(p, q) or self._an(p, q, self.ohne) or any(y0 is None and T.contains(m) for T, y0, _ in self.tuerme)

    def _vor_giebel(self, P, hoch):
        for p, q in self.giebelan + self.ohne:
            u = (q - p) / math.dist(p, q)
            nn = np.array([-u[1], u[0]])
            if all(abs((np.asarray(x) - p) @ nn) < 0.6 and -0.6 < (np.asarray(x) - p) @ u < math.dist(p, q) + 0.6 for x in P):
                return True
        for p, q, a in self.fronten:                                      # Streifen, den schon die Front selbst abdeckt. Nur 3 cm Spiel: Ein flaches Dreieck am Giebelfuß ließ sonst einen Keil offen
            u = (q - p) / math.dist(p, q)
            nn = np.array([-u[1], u[0]])
            if hoch <= a["oben"] + 0.03 and all(abs((np.asarray(x) - p) @ nn) < 0.4 and -0.5 < (np.asarray(x) - p) @ u < math.dist(p, q) + 0.5 for x in P):
                return True
        return False

    @staticmethod
    def _an(p, q, liste):
        """Liegt die Kante p-q auf einer der Strecken?"""
        for a, b in liste:
            L = math.dist(a, b)
            u = (b - a) / L
            m, e_ = (np.asarray(p) + np.asarray(q)) / 2 - a, (np.asarray(q) - np.asarray(p)) / max(math.dist(p, q), 1e-6)
            if abs(e_ @ u) > 0.94 and abs(m @ np.array([-u[1], u[0]])) < 0.5 and -0.2 < m @ u < L + 0.2:
                return True
        return False

    def offene_zuege(self):
        """Traufkanten, an denen kein ebenso hoher Teil anschließt: [(Höhe, Linienzug, geschlossen)]"""
        if self.a.get("kranz_umriss"):                                    # eigenes Dach: Gesims allein nach den Kanten des Umrisses, nicht nach den LoD2-Teilen
            weg = {i for k in self.a.get("kranz_ohne", ()) if isinstance(k, int) for i in [k % len(self.kanten)]}
            zuege, vor = [], None
            for i, (p, q) in enumerate(self.kanten):
                y = None if i in weg else self.hoehe(p, q)
                if y is not None and vor is not None and abs(y - vor) < 0.02:
                    zuege[-1][1].append(q)
                elif y is not None:
                    zuege.append((y, [p, q]))
                vor = y
            if len(zuege) == 1 and not weg:
                zuege = [(zuege[0][0], zuege[0][1][:-1], True)]
            else:
                if len(zuege) > 1 and not {0, len(self.kanten) - 1} & weg and abs(zuege[0][0] - zuege[-1][0]) < 0.02:
                    y, k = zuege.pop()
                    zuege[0] = (y, k[:-1] + zuege[0][1])
                zuege = [(y, k, False) for y, k in zuege if sum(math.dist(a, c) for a, c in zip(k, k[1:])) > 0.6]
            return zuege + [(y, [np.asarray(p, float) for p in zug], False) for y, zug in self.a.get("kranz_dazu", ())]
        ohne = self.ohne + [self.f(k) for k in self.a.get("kranz_ohne", ())] + [self.f(k) for k in self.giebelan]
        aus, T = [], [(b, Polygon(b["rings"][0]).buffer(0)) for b in self.teile if not b.get("stacked")]
        for b, P in T:
            ring = [np.array(x[:2]) for x in b["rings"][0]]
            if math.dist(ring[0], ring[-1]) < 0.01:
                ring = ring[:-1]
            if Polygon(ring).exterior.is_ccw:
                ring = ring[::-1]
            fein = []                                                     # lange Kanten des Bauteils an den Ecken des Umrisses teilen
            for p, q in zip(ring, ring[1:] + ring[:1]):
                L = max(math.dist(p, q), 1e-6)
                u = (q - p) / L
                fein += [p] + [p + u * x for x in sorted({round(float((k[0] - p) @ u), 2) for k in self.kanten if abs((k[0] - p) @ np.array([-u[1], u[0]])) < 0.2 and 0.3 < (k[0] - p) @ u < L - 0.3})] * bool(self.tr)
            ring = fein
            hoch = b["ref"] + b["eave"]
            G = b.get("gables") or []
            frei, ys = [], []
            for p, q in zip(ring, ring[1:] + ring[:1]):
                nr = self._kante(p, q) if self.tr and math.dist(p, q) > 1e-3 else None
                ys.append(hoch - self.ref if nr is None else self.tr[nr])
                L = max(math.dist(p, q), 1e-6)
                aus_ = np.array([-(q - p)[1], (q - p)[0]]) / L
                m = Point((p + q) / 2 + aus_ * 0.3)
                zu = any(c is not b and Q.contains(m) and c["ref"] + c["eave"] > hoch - 0.3 for c, Q in T) or self._an(p, q, ohne) or any(t.contains(Point((p + q) / 2)) for t, _, _ in self.tuerme)
                giebel = any(all(abs((np.array([w[k], w[k + 2]]) - p) @ aus_) < 0.3 and -0.3 < (np.array([w[k], w[k + 2]]) - p) @ (q - p) / L < L + 0.3 for k in (0, 3, 6)) and max(w[1::3]) - min(w[1::3]) > 1.0
                             for w in (G[i + 2:i + 11] for i in range(0, len(G) - 10, 11)))
                frei.append(not zu and (nr is not None or not giebel))
            if all(frei) and max(ys) - min(ys) < 0.02:
                aus.append((ys[0], ring, True))
                continue
            n = len(ring)
            for i in range(n):
                if frei[i] and not (frei[i - 1] and abs(ys[i - 1] - ys[i]) < 0.02):
                    k = [ring[i]]
                    j = i
                    while frei[j % n] and abs(ys[j % n] - ys[i]) < 0.02 and j < i + n:
                        k.append(ring[(j + 1) % n])
                        j += 1
                    if sum(math.dist(a, c) for a, c in zip(k, k[1:])) > 0.6:
                        aus.append((ys[i], k, False))
        glatt = []                                                        # doppelte Ecken und Kehrtwenden des LoD2 ergeben sonst endlose Gehrungen
        for y, k, zu in aus:
            i = 1
            while i < len(k):
                if math.dist(k[i - 1], k[i]) < 0.12:
                    k = k[:i] + k[i + 1:]
                elif i + 1 < len(k) and (k[i] - k[i - 1]) @ (k[i + 1] - k[i]) < -0.5 * math.dist(k[i - 1], k[i]) * math.dist(k[i], k[i + 1]):
                    k, i = k[:i] + k[i + 1:], max(1, i - 1)
                else:
                    i += 1
            if len(k) > 1:
                glatt.append((y, k, zu and len(k) > 2))
        aus = glatt
        return aus + [(y, [np.asarray(p, float) for p in zug], False) for y, zug in self.a.get("kranz_dazu", ())]

    def saum(self, s, y, zug, zu, o):
        """Dachstück zwischen Traufe und LoD2-Dach, wenn dieses über der Kante höher liegt: unten flach auslaufend, darüber steil"""
        h = [w for w in (self.dachrand(p, q) for p, q in zip(zug, zug[1:] + zug[:1] * zu) if math.dist(p, q) > 0.3) if w]
        rh = max((w[1] if w[1] - w[0] < 1.5 else w[0] for w in h), default=y)      # Giebelseiten zählen mit ihrem niedrigsten Punkt
        eigen = any(self._kante(p, q) is not None for p, q in zip(zug, zug[1:]) if math.dist(p, q) > 0.05) or any(abs(w[0] - y) < 1e-6 and math.dist(w[1][0], zug[0]) < 1e-6 for w in self.a.get("kranz_dazu", ()))
        if self.a.get("saum", True) is False or not self.tr or not 0.2 <= rh - y < (4.5 if eigen else 1.6):     # Innenkanten über einem niedrigen Anbau nur bei kleinem Versatz
            return
        d_ = rh - y
        stoff = self.a.get("mansardstoff", self.a.get("dach", "Schiefer"))
        prof = [(o, y + 0.04), (o, y + 0.12), (o * 0.45, y + 0.12 + d_ * 0.28), (0.02, y + d_ + 0.06), (-0.25, y + d_ + 0.10)] if s < 2 else [(o, y + 0.04), (-0.1, y + d_ + 0.08)]
        oben = []                                                         # Anteil der Höhe je Kante am Anfang und Ende: Die Schürze endet am Dach und steht nicht als Brüstung darüber
        for p, q in zip(zug, zug[1:] + zug[:1] * zu):
            w = self.dachrand(p, q) if math.dist(p, q) > 0.05 else None
            e_ = (rh, rh) if w is None else self.dachrand(p, q, True) if w[1] - w[0] < 1.5 else (w[0], w[0])
            oben.append([min(1.0, max(0.03, (x - y) / d_)) for x in e_])
        netz, nr = self.netze[s], iter(range(10 ** 6))

        class Angepasst:
            @staticmethod
            def vieleck(mat, pts, *a):
                f = oben[next(nr) // (len(prof) - 1)]
                netz.vieleck(mat, [v(c[0], c[1] if c[1] <= y + 0.121 else y + 0.12 + (c[1] - y - 0.12) * f[k in (1, 2)], c[2]) for k, c in enumerate(pts)], *a)
        umlauf(Angepasst, stoff, [self.lokal(p) for p in zug], prof, st(0.42, 1.0), offen=not zu)

    def bauen(self):
        for i, y in self.a.get("teiltraufe", {}).items():
            self.teile[i]["eave"] = y + self.ref - self.teile[i]["ref"]
        l = self.liste
        z = list(self.a.get("zutaten", []))
        if self.a.get("kranz", True) is not False and not any(q[0] == "ueberstand" for q in l):
            z.append(lambda h, s: h.kranz(s, **(h.a["kranz"] if isinstance(h.a.get("kranz"), dict) else {})))
        for name, a, k in l:
            k = dict(k)
            fern = k.pop("fern", True)                                    # fern=False: Kleinteil entfällt in der Fernstufe
            z.append(lambda h, s, name=name, a=a, k=k, fern=fern: getattr(h, name)(s, *a, **k) if s < 2 or fern else None)
        z.append(lambda h, s: h.grate(s))
        namen, zaehlen = ["kranz"] * (len(z) - len(l) - 1) + [q[0] for q in l] + ["grate"], os.environ.get("ZAEHLEN")
        self.a.setdefault("mansarde", False)
        self.a.setdefault("stufe_bis", 2.5)                               # Türen ab 2,5 m über dem Gelände ohne Stufenblock
        if self.a.get("dachhub"):                                         # (alte, neue Traufhöhe): Dach gestaucht, der First bleibt
            alt, neu = self.a["dachhub"]
            top = max(max(b["roof"][1::3]) + b["ref"] for b in self.teile if b["roof"]) - self.ref
            um = lambda b, w: (lambda h: neu + (h - alt) * (top - neu) / (top - alt) if h > alt - 0.3 else h)(w + b["ref"] - self.ref) - b["ref"] + self.ref
            for b in self.teile:
                b["roof"] = [um(b, w) if i % 3 == 1 else w for i, w in enumerate(b["roof"] or [])]
                b["gables"] = [um(b, w) if i % 11 in (3, 6, 9) else w for i, w in enumerate(b.get("gables") or [])]
        for i, y in self.a.get("dachmin", {}).items():                    # schiefe Traufen des LoD2 geraderücken: Dachpunkte des Teils unter y auf y heben
            b = self.teile[i]
            b["roof"] = [max(w, y + self.ref - b["ref"]) if k % 3 == 1 else w for k, w in enumerate(b["roof"] or [])]
            b["gables"] = []
        for i in self.a.get("ohnegiebel", ()):
            self.teile[i]["gables"] = []
        for i in self.a.get("ohnedach", ()):                              # Dachstücke des LoD2, die ein eigener Giebel oder Helm ersetzt
            self.teile[i]["roof"], self.teile[i]["gables"] = [], []
        try:
            for s in range(3):
                _stufe(s)
                for i, (p, q, a) in enumerate(self.fronten):
                    self._front(s, p, q, a, i)
                if zaehlen == str(s):
                    print("      Teil fronten %d" % self.netze[s].dreiecke())
                self._rueck(s)
                self._dach(s)
                if zaehlen == str(s):
                    print("      Teil mitdach %d" % self.netze[s].dreiecke())
                for w, nm in zip(z, namen):
                    vorher = self.netze[s].dreiecke() if zaehlen == str(s) else 0
                    w(self, s)
                    if zaehlen == str(s):
                        print("      Teil %-12s %5d" % (nm, self.netze[s].dreiecke() - vorher))
        finally:
            _stufe(0)
        if self.a.get("oeffnen", self.OEFFNEN):
            for netz in self.netze[:3]:
                fenster_oeffnen(netz)
        for p, q in self.kanten:
            a, b, u, o = self.lokal(p), self.lokal(q), self.grund(p, q) - 0.5, self.hoehe(p, q)
            self.kollision.vieleck("Putz", [v(a[0], u, a[1]), v(b[0], u, b[1]), v(b[0], o, b[1]), v(a[0], o, a[1])], doppelt=True)
        return {"haus_nah": self.netze[0], "haus_mittel": self.netze[1], "haus_fern": self.netze[2], "haus_kollision": self.kollision}

    def _dachloch(self, P):
        aus = super()._dachloch(P)
        for f, y0, neig, *_ in self.a.get("walm", ()):
            p, q = self.f(f)
            R = Rahmen(self.lokal(p), q - p)
            m = UP + R.a * neig
            aus = [w for w in (kappen(Q, [(m, y0 + neig * (R.a @ R.p(0, 0, 0)))]) for Q in aus) if w]
        return aus

    def _dach(self, s):
        super()._dach(s)
        for f, y0, neig, xa, xb, first in self.a.get("walm", ()):         # Schopfwalm: Dreieck vom gekappten Giebel zum First
            p, q = self.f(f)
            R = Rahmen(self.lokal(p), q - p)
            flaeche(self.netze[s], self.a.get("dach", "Schiefer"), [R.p(xa, y0, -0.25), R.p(xb, y0, -0.25), R.p((xa + xb) / 2, first, (first - y0) / neig)], st(0.42, 1.0), UP)

    def _loggia(self, s, R, o, e, r, a, key, tief=0.8):
        if s < 2:
            return super()._loggia(s, R, o, e, r, a, key, tief)
        x0, x1, y0, y1 = spann(o)
        self.netze[2].vieleck(r["stoff"], [R.p(*w, -0.02) for w in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], st(0.4, 0.0, 0.35), None, R.a)

    # ------------------------------------------------------------------ Traufe und Gesimse
    def kranz(self, s, stein=None, vor_=0.42, hoch=0.50, rinne=True, ab=4.0):
        """Kranzgesims an allen freien Traufen höher als ab"""
        stein, k = stein or self.fronten[0][2].get("stein", "Sandstein"), hoch / 0.62
        for y, zug, zu in self.offene_zuege():
            self.saum(s, y, zug, zu, vor_)
            w = 1.0 if y > ab else 0.45
            q = k * w
            o = vor_ * w
            prof = [(0.0, y - 0.62 * q), (0.05, y - 0.60 * q), (0.05, y - 0.34 * q), (0.16 * w, y - 0.26 * q), (o - 0.05, y - 0.17 * q), (o, y - 0.04), (o, y), (0.0, y + 0.05), (-0.3, y + 0.12)]
            ring = [self.lokal(p) for p in zug]
            umlauf(self.netze[s], stein, ring, prof if s == 0 else [prof[0], prof[3], prof[5], prof[6], prof[8]] if s == 1 else [prof[0], prof[5]], st(0.5, 0.0, 0.9), offen=not zu)
            if rinne and s < 2:
                umlauf(self.netze[s], "Rinne", ring, [(o - 0.02, y), (o + 0.10, y + 0.02), (o + 0.12, y + 0.12), (o - 0.02, y + 0.12)], st(0.4, 0.0), offen=not zu)

    def ueberstand(self, s, ueber=0.7, neig=0.7, holz="Holzbraun", stoff=None, sparren=0.85, ab=4.0, fries=None):
        """Breite Traufe: Dach um ueber verlängert (neig: Steigung), Untersicht aus Brettern, Sparrenköpfe, Rinne"""
        n, stoff = self.netze[s], stoff or self.a.get("dach", "Schiefer")
        for y, zug, zu in self.offene_zuege():
            self.saum(s, y, zug, zu, ueber if y > ab else ueber * 0.5)
            o = ueber if y > ab else ueber * 0.5
            ring = [self.lokal(p) for p in zug]
            umlauf(n, stoff, ring, [(o, y - o * neig), (o, y - o * neig + 0.10), (-0.05, y + 0.12)], st(0.42, 1.0), offen=not zu)
            umlauf(n, holz, ring, [(0.0, y - 0.10), (o, y - o * neig)], st(0.4, 0.0, 0.7), offen=not zu)
            if fries and s < 2:
                umlauf(n, fries, ring, [(0.0, y - 0.55), (0.05, y - 0.55), (0.05, y - 0.05)], st(0.5, 0.0, 0.85), offen=not zu)
            if s < 2:
                umlauf(n, "Rinne", ring, [(o, y - o * neig), (o + 0.10, y - o * neig + 0.02), (o + 0.11, y - o * neig + 0.12), (o, y - o * neig + 0.12)], st(0.4, 0.0), offen=not zu)
            if s == 0 and sparren:
                for p, q in zip(ring, ring[1:] + ring[:1] * zu):
                    R, L = Rahmen(p, q - p), math.dist(p, q)
                    k = int(L / sparren)
                    for i in range(k):
                        x = L * (i + 0.5) / k
                        prisma_quer(n, holz, R, x, 0.10, [(0.0, y - 0.28), (-o * 0.86, y - o * neig - 0.02), (-o * 0.86, y - o * neig + 0.08), (0.0, y - 0.08)])

    def gesims(self, s, y, hoch=0.22, vor_=0.10, zug=None, stoff=None):
        """Umlaufendes Gurtgesims mit Gehrungen; zug: Punkte aus h.zug(von, bis), sonst um das ganze Haus"""
        ring = [self.lokal(p) for p in (zug or [k[0] for k in self.kanten])]
        prof = [(0.0, y), (vor_ * 0.55, y + hoch * 0.25), (vor_ * 0.55, y + hoch * 0.5), (vor_, y + hoch * 0.7), (vor_, y + hoch * 0.92), (0.0, y + hoch)] if s == 0 else [(0.0, y), (vor_, y + hoch * 0.4), (vor_, y + hoch * 0.9), (0.0, y + hoch)]
        umlauf(self.netze[s], stoff or self.fronten[0][2].get("stein", "Sandstein"), ring, prof if s < 2 else [(0.0, y), (0.02, y + 0.01), (0.02, y + hoch), (0.0, y + hoch)], st(0.5, 0.0, 0.95), offen=zug is not None)

    def baenderung(self, s, f, y0, y1, n, hoch=0.12, stoff="Sandstein", vor_=0.02, frei=()):
        """n waagerechte Werksteinstreifen in einer Klinkerwand, frei: ausgesparte Strecken (x0, x1) an den Fenstern"""
        if s == 2:
            return
        p, q = self.f(f)
        R, L = Rahmen(self.lokal(p), q - p), math.dist(p, q)
        for i in range(n):
            y = y0 + (y1 - y0) * (i + 0.5) / n
            for a, b in frei_([(0.0, L)], list(frei)):
                kiste(self.netze[s], stoff, R, a, b, y - hoch / 2, y + hoch / 2, -vor_, 0.0)

    def eckquader(self, s, nr=None, stoff=None, hoch=0.38, lang=0.52, kurz=0.32, vor_=0.035, y0=None):
        """Verzahnte Eckquader; nr: Kanten, an deren Anfang die Ecke steht, sonst alle ausspringenden Ecken"""
        if s == 2:
            return
        n = len(self.kanten)
        A = self.fronten[0][2]
        stoff = stoff or A.get("stein", "Sandstein")
        for i in range(n) if nr is None else nr:
            (a, b), (c, d_) = self.kanten[i - 1], self.kanten[i % n]
            if nr is None and (math.dist(a, b) < 1.4 or math.dist(c, d_) < 1.4 or (b - a)[0] * (d_ - c)[1] - (b - a)[1] * (d_ - c)[0] > -0.3 * math.dist(a, b) * math.dist(c, d_)):
                continue
            u, top = A.get("sockel", 0.9) if y0 is None else y0, min(self.hoehe(a, b), self.hoehe(c, d_)) - 0.5
            R1, R2, L = Rahmen(self.lokal(a), b - a), Rahmen(self.lokal(c), d_ - c), math.dist(a, b)
            m = max(1, round((top - u) / hoch))
            g = (top - u) / m
            for j in range(m if s < 2 else 1):
                y, o = (u + j * g, u + (j + 1) * g - 0.015) if s < 2 else (u, top)
                x1, x2 = (lang, kurz) if j % 2 == 0 else (kurz, lang)
                w = vor_ if s < 2 else 0.012
                if s:
                    for R_, u0, u1 in ((R1, L - x1, L + w), (R2, -w, x2)):
                        self.netze[s].vieleck(stoff, [R_.p(u0, y, -w), R_.p(u1, y, -w), R_.p(u1, o, -w), R_.p(u0, o, -w)], st(0.45, 0.0), None, R_.a)
                    continue
                kiste(self.netze[s], stoff, R1, L - x1, L + w, y, o, -w, 0.0)
                kiste(self.netze[s], stoff, R2, -w, x2, y, o, -w, 0.0)

    def grate(self, s):
        """First- und Gratziegel an allen ausspringenden Kanten des LoD2-Dachs"""
        if s == 2 or self.a.get("grate") is False:
            return
        K = {}
        for b in self.teile:
            D, dy = b["roof"] or [], b["ref"] - self.ref
            for i in range(0, len(D) - 8, 9):
                P = [np.array([D[i + k] - self.ort[0], D[i + k + 1] + dy, D[i + k + 2] - self.ort[1]]) for k in (0, 3, 6)]
                nn = np.cross(P[1] - P[0], P[2] - P[0])
                if np.linalg.norm(nn) < 1e-6:
                    continue
                nn = eins(nn) * (1 if nn[1] >= 0 else -1)
                for x, y in ((0, 1), (1, 2), (2, 0)):
                    k = tuple(sorted((tuple(np.round(P[x], 2)), tuple(np.round(P[y], 2)))))
                    K.setdefault(k, []).append((nn, P[3 - x - y]))
        stoff = {"Schiefer": "Schiefergrat", "Schieferschuppen": "Schiefergrat"}.get(self.a.get("dach", "Schiefer"), self.a.get("dach", "Schiefer"))
        for (a, c), l in K.items():
            for f, y0, neig, *_ in self.a.get("walm", ()):                 # am Schopfwalm kürzen
                R = Rahmen(self.lokal(self.f(f)[0]), self.f(f)[1] - self.f(f)[0])
                m, d_ = UP + R.a * neig, y0 + neig * (R.a @ R.p(0, 0, 0))
                g, h = m @ np.array(a) - d_, m @ np.array(c) - d_
                if g > 0 and h > 0:
                    l = []
                elif g > 0 or h > 0:
                    x = np.array(a) + (np.array(c) - a) * g / (g - h)
                    a, c = (x, c) if g > 0 else (a, x)
            if len(l) == 2 and l[0][0] @ l[1][0] < 0.97 and l[0][0] @ (l[1][1] - np.array(a)) < -0.02 and math.dist(a, c) > 0.5:
                self.netze[s].rohr(stoff, [np.array(a) + UP * 0.02, np.array(c) + UP * 0.02], 0.09, 6 if s == 0 else 4, enden=False, farbe=st(0.45, 0.0))

    # ------------------------------------------------------------------ Türme
    def turm(self, s, ort, r, y1, seiten=16, y0=None, reihen=(), wo=None, helm=KEGEL, stoff=None, stein=None, rahmen=None, b=0.55, form="gerade", nach=0.0, helmstoff=None, baender=(), spitze=0.9, gw=0.10, kragen=0.9, sockel=True, offen=None):
        """Turm mit seiten Ecken und dem Halbmesser r (Mitte bis Fläche) bis zur Traufe y1. nach: Azimut einer Seitenfläche. y0: Höhe der Unterkante, darunter läuft ein Kragstein aus;
        ohne y0 steht er auf dem Gelände. reihen: Fenster (Sohle, Höhe[, Breite[, Form]]); wo: Azimute, an denen Fenster sitzen, sonst jede Seite. baender: (y, Höhe, Vorsprung)"""
        n, c = self.netze[s], self.lokal(ort)
        A = self.fronten[0][2] if self.fronten else {}
        stoff, stein, rahmen = stoff or A["reihen"][-1]["stoff"], stein or A.get("stein", "Sandstein"), rahmen or A.get("rahmen", "Fensterweiss")
        k = seiten if s < 2 or seiten <= 8 else 8
        R_ = r / math.cos(math.pi / k)
        # Ecken von außen links nach rechts: Azimut fällt
        az = [nach + 180.0 / k - i * 360.0 / k for i in range(k)]
        E = [np.array([c[0] + R_ * math.sin(math.radians(w)), c[1] - R_ * math.cos(math.radians(w))]) for w in az]
        fuss = min(x for x in (self.boden(ort[0] + dx, ort[1] + dz) for dx in (-r, 0, r) for dz in (-r, 0, r)) if x is not None) - self.ref - 0.5 if y0 is None else y0
        L = 2 * r * math.tan(math.pi / k)
        an = {round((w - nach) / (360.0 / k)) % k for w in wo} if wo is not None else set(range(k))
        so = A.get("sockel", 0.9)
        breit = max([w[0] if w else b for _, _, *w in reihen], default=0.0)
        if s == 0 and breit > L - 0.12 + 0.02:                            # Fenster passen sich der Seite an, das soll man beim Bauen sehen
            print("      Turm mit %d Seiten: Fenster %.2f m auf %.2f m verschmälert (Seite %.2f m)" % (k, breit, L - 0.12, L))
        for i in range(k):
            p, q = E[i], E[(i + 1) % k]
            R = Rahmen(p, q - p)
            lo = [oeffnung(L / 2, min(w[0] if w else b, L - 0.12), u, u + h, w[1] if len(w) > 1 else form) for u, h, *w in reihen] if (-i) % k in an else []
            if y0 is None and sockel and s < 2:
                wand(n, A.get("sockelstoff", "Sockelstein"), R, [(0, fuss), (L, fuss)], [(0, so), (L, so)], (), st(0.4))
            wand(n, stoff, R, [(0, so if y0 is None and sockel and s < 2 else fuss), (L, so if y0 is None and sockel and s < 2 else fuss)], [(0, y1), (L, y1)], lo, st(0.38))
            for j, o in enumerate(lo):
                gewaende(n, R, [o], stein, s, gw=min(gw, (L - spann(o)[1] + spann(o)[0]) / 2 - 0.005))
                if s < 2:
                    leibung(n, stein, R, o, 0.16, st(0.4, 0.0, 0.8), -0.045)
                scheibe(n, R, o, s, rahmen, (i, j, ort[0]), "kreuz" if L > 0.9 else "hoch", tief=0.12 if s < 2 else -0.004)
        ring = E
        for y, h, w in baender if s < 2 else ():
            umlauf(n, stein, ring, [(0.0, y), (w, y + h * 0.3), (w, y + h * 0.85), (0.0, y + h)] if s < 2 else [(0.0, y), (0.02, y), (0.02, y + h), (0.0, y + h)], st(0.5, 0.0))
        umlauf(n, stein, ring, [(0.0, y1 - 0.34), (0.05, y1 - 0.30), (0.10, y1 - 0.14), (r * 0.16, y1 - 0.02), (r * 0.16, y1 + 0.02), (0.0, y1 + 0.04)] if s < 2 else [(0.0, y1 - 0.3), (r * 0.16, y1), (0.0, y1 + 0.02)], st(0.5, 0.0, 0.9))
        if y0 is not None:                                                # Kragstein: eingezogene Kehle
            prof = [(r * (0.28 + 0.72 * math.sin(math.pi / 2 * t)), y0 - kragen * (1 - t) ** 1.0) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
            for (ra, ya), (rb, yb) in zip(prof, prof[1:]):
                for i in range(k):
                    a_, b_ = (E[i] - c) / r, (E[(i + 1) % k] - c) / r
                    n.vieleck(stein, [v(c[0] + a_[0] * ra, ya, c[1] + a_[1] * ra), v(c[0] + b_[0] * ra, ya, c[1] + b_[1] * ra), v(c[0] + b_[0] * rb, yb, c[1] + b_[1] * rb), v(c[0] + a_[0] * rb, yb, c[1] + a_[1] * rb)], st(0.45, 0.0, 0.8))
            n.vieleck(stein, [v(c[0] + (x - c)[0] * 0.28, y0 - kragen, c[1] + (x - c)[1] * 0.28) for x in E[::-1]], st(0.5, 0.0, 0.7))
        if helm:
            self.helm(s, ort, y1, [(w * r, h * r) for w, h in helm], k, 90.0 - nach + 0.0, helmstoff or self.a.get("dach", "Schiefer"), grat=k <= 8, spitze=spitze)
        else:
            n.vieleck(stein, [v(x[0], y1 + 0.03, x[1]) for x in E], st(0.5, 0.0))

    def helm(self, s, ort, y, profil, seiten=8, drehung=0.0, stoff="Schiefer", grat=True, spitze=0.0):
        if s == 2:
            profil = list(LineString(profil).simplify(0.14 * max(w[0] for w in profil)).coords)
        super().helm(s, ort, y, profil, seiten, drehung, stoff, grat and s < 2, spitze if s < 2 else 0.0)

    # ------------------------------------------------------------------ Giebel
    def giebelwand(self, s, f, kontur, stoff=None, loecher=(), y=None, first=None, tiefe=4.0, fach=None, holz="Holzbraun", kante=0.16, t=0.0, stein=None, rahmen=None, dicke=0.34, abdeckung=None, kappe=(), balkenbreit=0.15):
        """Giebel über der Front f ab Höhe y (sonst Traufe der Front). loecher: (x, Breite, Sohle, Oberkante, Form) in Höhen über y. first=(x, Höhe): Satteldach dahinter, tiefe Meter lang"""
        p, q = self.f(f)
        A = self.fronten[0][2]
        y = self.hoehe(p, q) if y is None else y
        dicke = max(dicke, 0.2) if len(loecher) else dicke                # Scheiben liegen 0,16 m tief, die innere Wandebene muss dahinter bleiben
        if s == 2:                                                        # Umriss ohne Stufen und Bögen, eine gemeinsame Fensterfläche
            m_ = max(kontur, key=lambda w: w[1])[1]
            kontur, kappe = [tuple(w) for w in LineString(kontur).simplify(0.07 * m_).coords], ()
            if len(loecher) > 1:
                loecher = [((min(w[0] - w[1] / 2 for w in loecher) + max(w[0] + w[1] / 2 for w in loecher)) / 2, max(w[0] + w[1] / 2 for w in loecher) - min(w[0] - w[1] / 2 for w in loecher), min(w[2] for w in loecher), max(w[3] for w in loecher))]
        elif s == 1:
            kontur = [tuple(w) for w in LineString(kontur).simplify(0.05).coords]
        lo = [oeffnung(x, b, y + u, y + o, *(form or ["gerade"])) for x, b, u, o, *form in loecher]
        self.giebel(s, p, q, kontur, stoff or A["reihen"][-1]["stoff"], lo, dicke=dicke, stein=stein or A.get("stein", "Sandstein"), y=y, t=t, tiefe=tiefe, first=first, rahmen=rahmen or A.get("rahmen", "Fensterweiss"), kante=kante, kappe=kappe, abdeckung=abdeckung)
        if fach:
            R = R0(Rahmen(self.lokal(p), q - p), t)
            for a, b, c, d_, *w in fach:
                leiste(self.netze[s], holz, R, (a, y + b), (c, y + d_), w[0] if w else balkenbreit, 0.0, 0.035 if s < 2 else 0.012, flach=s > 0, f=st(0.4, 0.0))

    def ortgang(self, s, f, kontur, ueber=0.6, y=None, stoff=None, holz="Holzbraun", dick=0.14, brett=0.26, sprengwerk=False, tief=0.35, t=0.0, seite=0.45):
        """Dachüberstand vor dem Giebel längs der Kontur (gerade Dachschrägen), mit Windbrett. seite: Überstand über den Fuß hinaus. sprengwerk: Hängesäule, Zange und Bogenstreben unter der Spitze"""
        n = self.netze[s]
        p, q = self.f(f)
        R, y = R0(Rahmen(self.lokal(p), q - p), t), self.hoehe(p, q) if y is None else y
        k = [np.array([a, y + h]) for a, h in kontur]
        k = [k[0] + (k[0] - k[1]) / np.linalg.norm(k[0] - k[1]) * seite] + k[1:-1] + [k[-1] + (k[-1] - k[-2]) / np.linalg.norm(k[-1] - k[-2]) * seite]
        stoff = stoff or self.a.get("dach", "Schiefer")
        for a, b in zip(k, k[1:]):
            o = np.array([0.0, dick])
            n.vieleck(stoff, [R.p(*(a + o), -ueber), R.p(*(b + o), -ueber), R.p(*(b + o), tief), R.p(*(a + o), tief)], st(0.42, 1.0))
            n.vieleck(holz, [R.p(*a, tief), R.p(*b, tief), R.p(*b, -ueber), R.p(*a, -ueber)], st(0.4, 0.0, 0.7))
            m = np.array([0.0, dick - brett / 2])
            leiste(n, holz, R, tuple(a + m), tuple(b + m), brett, -ueber, 0.04, flach=s > 1, f=st(0.4, 0.0))
        for a in (k[0], k[-1]):                                           # Stirn am Fuß
            n.vieleck(holz, [R.p(a[0], a[1], -ueber), R.p(a[0], a[1], tief), R.p(a[0], a[1] + dick, tief), R.p(a[0], a[1] + dick, -ueber)], st(0.4, 0.0), doppelt=True)
        if sprengwerk and s < 2:
            i = max(range(1, len(k) - 1), key=lambda i: k[i][1])
            S, l, r_ = k[i], k[i - 1], k[i + 1]
            h = (S[1] - max(l[1], r_[1])) * (sprengwerk if isinstance(sprengwerk, float) else 0.45)
            xl, xr = (S[0] + (w[0] - S[0]) * h / (S[1] - w[1]) for w in (l, r_))
            z = -ueber + 0.10
            yz = S[1] - h
            leiste(n, holz, R, (xl, yz), (xr, yz), 0.16, z, 0.12, f=st(0.4, 0.0))
            leiste(n, holz, R, (S[0], yz - 0.45), (S[0], S[1]), 0.16, z, 0.14, f=st(0.4, 0.0))
            for vz, x in ((-1, xl), (1, xr)):
                bg = [(S[0] + (x - S[0]) * 0.92 * math.sin(w), yz + h * 0.62 - h * 0.62 * math.sin(w) ** 2.2) for w in np.linspace(0.0, math.pi / 2, 6)]
                for a, b in zip(bg, bg[1:]):
                    leiste(n, holz, R, a, b, 0.11, z, 0.10, f=st(0.4, 0.0))

    # ------------------------------------------------------------------ Holz
    def laube(self, s, f, x0, x1, y, tiefe=1.4, hoch=2.6, felder=3, brust="docken", holz="Holzbraun", dach=("pult", None, 0.8), stoff=None, bhoch=0.9, buege=0.55, kragen=True, seiten=(True, True), pfosten=0.15, platte=0.18, unterbau=None, ueber=0.35):
        """Holzveranda oder Holzbalkon vor der Front: Boden y, Pfosten bis y + hoch. brust: docken, gitter, brett, kreuz oder None. dach: (pult, Stoff, Anstieg), (flach, Stoff, Dicke) oder None.
        kragen: geschwungene Knaggen unter dem Boden; unterbau: Wandstoff bis zum Gelände statt Knaggen; seiten: linke, rechte Schmalseite offen"""
        n = self.netze[s]
        p, q = self.f(f)
        R = Rahmen(self.lokal(p), q - p)
        F, w, o = st(0.4, 0.0), pfosten / 2, y + hoch
        kiste(n, holz, R, x0, x1, y - platte, y, -tiefe, 0.0, F)
        n.vieleck(holz, [R.p(x0, y, 0.0), R.p(x0, y, -tiefe), R.p(x1, y, -tiefe), R.p(x1, y, 0.0)][::-1], st(0.4, 0.0, 0.75), None, UP)
        if unterbau:
            u = self.grund(p, q) - 0.5
            kiste(n, unterbau, R, x0 + 0.05, x1 - 0.05, u, y - platte, -tiefe + 0.05, 0.0)
        elif kragen and s < 2:
            for i in range(felder + 1):
                x = x0 + w + (x1 - x0 - pfosten) * i / felder
                pr = [(0.0, y - platte - tiefe * 0.62)] + [(-tiefe * 0.85 * math.sin(a), y - platte - tiefe * 0.62 * math.cos(a) ** 1.5) for a in np.linspace(0.2, math.pi / 2, 5)]
                for a, b in zip(pr, pr[1:]):
                    prisma_quer(n, holz, R, x, 0.12, [a, b, (b[0], b[1] + 0.16), (a[0], a[1] + 0.16)])
        X = [x0 + w + (x1 - x0 - pfosten) * i / felder for i in range(felder + 1)]
        front = -tiefe + w
        for i, x in enumerate(X):
            kiste(n, holz, R, x - w, x + w, y, o, front - w, front + w, F)
        for i, vz in ((0, -1), (1, 1)):                                    # Wandpfosten
            x = X[0] if vz < 0 else X[-1]
            if seiten[i] and s < 2:
                kiste(n, holz, R, x - w, x + w, y, o, -0.12, 0.0, F)
        kiste(n, holz, R, x0, x1, o - 0.18, o, front - w - 0.02, front + w + 0.02, F)
        for i, x in ((0, X[0]), (1, X[-1])):
            if seiten[i]:
                kiste(n, holz, R, x - w, x + w, o - 0.18, o, front, 0.0, F)
        if buege and s < 2:                                                # Kopfbänder: Viertelbögen
            for a, b in zip(X, X[1:]):
                g = min(buege, (b - a) * 0.42)
                for x, vz in ((a + w, 1), (b - w, -1)):
                    bg = [(x + vz * g * (1 - math.cos(z)), o - 0.18 - g * (1 - math.sin(z))) for z in np.linspace(0, math.pi / 2, 4 if s == 0 else 2)]
                    for m, k in zip(bg, bg[1:]):
                        leiste(n, holz, R, m, k, 0.09, front + 0.04, 0.09, f=F)
        W = [(R.p(X[0], y, front), R.p(X[-1], y, front))] + [(R.p(x, y, -0.05), R.p(x, y, front)) for i, x in ((0, X[0]), (1, X[-1])) if seiten[i]]
        for i, (a, b) in enumerate(W):
            self._brust(s, a, b, brust, holz, bhoch, pfosten=False)
        if dach:
            art, ds, h = dach
            ds, u = ds or stoff or self.a.get("dach", "Schiefer"), ueber
            a, b = x0 - u * 0.6, x1 + u * 0.6
            if art == "pult":
                n.vieleck(ds, [R.p(a, o + 0.06, -tiefe - u), R.p(b, o + 0.06, -tiefe - u), R.p(b - min(0.5, h * 0.4), o + h, 0.0), R.p(a + min(0.5, h * 0.4), o + h, 0.0)], st(0.42, 1.0))
                for x, x2 in ((a, a + min(0.5, h * 0.4)), (b, b - min(0.5, h * 0.4))):
                    flaeche(n, ds, [R.p(x, o + 0.06, -tiefe - u), R.p(x2, o + h, 0.0), R.p(x, o + 0.06, 0.0)], st(0.42, 1.0), UP + R.u * (1 if x > (a + b) / 2 else -1))
                kiste(n, holz, R, a, b, o, o + 0.06, -tiefe - u, 0.0, F)
            else:
                kiste(n, holz, R, a, b, o, o + h * 0.7, -tiefe - u, 0.0, F)
                kiste(n, ds, R, a - 0.03, b + 0.03, o + h * 0.7, o + h, -tiefe - u - 0.03, 0.0)

    def loggia(self, s, f, x0, x1, y0, y1, tiefe=1.8, loecher=(), stoff=None, seiten=(False, False), boden="Sockelstein", decke="Putzcreme"):
        """Zurückgesetztes Geschoss hinter der Front f: Rückwand mit Öffnungen (x, Breite, Sohle, Oberkante, Form, Teilung) in Metern über y0, Boden, Decke, seitliche Wände (seiten: offen).
        Die Front selbst endet dort mit oben=y0, darüber folgt der Giebel oder eine zweite Front"""
        n, (p, q) = self.netze[s], self.f(f)
        A = self.fronten[0][2]
        stoff = stoff or A["reihen"][0]["stoff"]
        W = Rahmen(self.lokal(p), q - p)
        R = R0(W, tiefe)
        lo = [oeffnung(x, b, y0 + u, y0 + o, *form[:1]) for x, b, u, o, *form in loecher]
        wand(n, stoff, R, [(x0, y0), (x1, y0)], [(x0, y1), (x1, y1)], lo, st(0.35, 0.0, 0.78))
        for i, (o, w) in enumerate(zip(lo, loecher)):
            gewaende(n, R, [o], A.get("stein", "Sandstein"), s, sohle=False)
            if s < 2:
                leibung(n, stoff, R, o, 0.16, st(0.4, 0.0, 0.7), -0.045)
            scheibe(n, R, o, s, A.get("rahmen", "Fensterweiss"), (i, x0, self.ort[0]), w[5] if len(w) > 5 else "kreuz", tief=0.12 if s < 2 else -0.004)
        flaeche(n, boden, [W.p(x0, y0, 0), W.p(x1, y0, 0), W.p(x1, y0, tiefe), W.p(x0, y0, tiefe)], st(0.45, 0.0, 0.7), UP)
        flaeche(n, decke, [W.p(x0, y1, 0), W.p(x1, y1, 0), W.p(x1, y1, tiefe), W.p(x0, y1, tiefe)], st(0.4, 0.0, 0.6), -UP)
        for x, vz, zu in ((x0, 1, not seiten[0]), (x1, -1, not seiten[1])):
            if zu:
                flaeche(n, stoff, [W.p(x, y0, 0), W.p(x, y0, tiefe), W.p(x, y1, tiefe), W.p(x, y1, 0)], st(0.35, 0.0, 0.75), W.u * vz)

    def zwerchhaus(self, s, f, x0, x1, y0, y1, loecher=(), form="walm", hoch=2.0, tiefe=4.0, stoff=None, dach=None, ueber=0.35, t=0.0, stein=None, rahmen=None, gw=0.1):
        """Aufbau über der Traufe: Wand x0 bis x1 von y0 bis y1, Fenster (x, Breite, Sohle, Oberkante, Form) in Höhen über dem Hausfuß, Wangen und Dach.
        form: walm (nach vorn abgewalmt), dreieck (Satteldach mit Giebel), segment (Bogendach), pult (Schleppdach); hoch: Höhe des Dachs, tiefe: Länge nach hinten"""
        n, (p, q) = self.netze[s], self.f(f)
        A = self.fronten[0][2]
        stoff, dach, m = stoff or A["reihen"][-1]["stoff"], dach or self.a.get("dach", "Schiefer"), (x0 + x1) / 2
        R = R0(Rahmen(self.lokal(p), q - p), t)
        lo = [oeffnung(x, b, u, o, *(g or ["gerade"])) for x, b, u, o, *g in loecher]
        if form == "segment":
            k = 8 if s == 0 else 5 if s == 1 else 3
            ob = [(m + (x1 - m) * -math.cos(math.pi * i / k), y1 + hoch * math.sin(math.pi * i / k)) for i in range(k + 1)]
        elif form == "dreieck":
            ob = [(x0, y1), (m, y1 + hoch), (x1, y1)]
        else:
            ob = [(x0, y1), (x1, y1)]
        wand(n, stoff, R, [(x0, y0), (x1, y0)], ob, lo, st(0.4))
        for i, o in enumerate(lo):
            gewaende(n, R, [o], stein or A.get("stein", "Sandstein"), s, gw=gw)
            if s < 2:
                leibung(n, stoff, R, o, 0.14, st(0.4, 0.0, 0.8), -0.045)
            scheibe(n, R, o, s, rahmen or A.get("rahmen", "Fensterweiss"), (i, m, p[0]), "kreuz", tief=0.12 if s < 2 else -0.004)
        hinten = y1 + (hoch if form == "pult" else 0.0)
        for x, r_ in ((x0, -R.u), (x1, R.u)):
            flaeche(n, stoff, [R.p(x, y0, 0), R.p(x, y1, 0), R.p(x, hinten, tiefe), R.p(x, y0, tiefe)], st(0.42, 0.0), r_)
        a, b, d_ = x0 - ueber, x1 + ueber, st(0.42, 1.0)
        if form == "walm":
            g = min((b - a) / 2, tiefe)
            u, F_ = y1 - 0.04, y1 + hoch
            K = [R.p(a, u, -ueber), R.p(b, u, -ueber), R.p(b, u, tiefe), R.p(a, u, tiefe)]
            I, J = R.p(m, F_, g - ueber), R.p(m, F_, max(tiefe, g))
            flaeche(n, dach, [K[0], K[1], I], d_, UP)
            flaeche(n, dach, [K[1], K[2], J, I], d_, UP)
            flaeche(n, dach, [K[3], K[0], I, J], d_, UP)
            flaeche(n, "Holzbraun", K, st(0.4, 0.0, 0.7), -UP)
        elif form == "pult":
            K = [R.p(a, y1 - 0.02, -ueber), R.p(b, y1 - 0.02, -ueber), R.p(b, hinten + 0.1, tiefe), R.p(a, hinten + 0.1, tiefe)]
            flaeche(n, dach, [w + UP * 0.08 for w in K], d_, UP)
            flaeche(n, "Holzbraun", K, st(0.4, 0.0, 0.7), -UP)
            kiste(n, "Holzbraun", R, a, b, y1 - 0.06, y1 + 0.08, -ueber - 0.02, -ueber + 0.04)
        else:
            O = [(m + (x - m) * (1 + ueber / (x1 - m)), y + 0.06 - (0.0 if form == "segment" else ueber * hoch / (x1 - m) * abs(x - m) / (x1 - m))) for x, y in ob]
            for (xa, ya), (xb, yb) in zip(O, O[1:]):
                flaeche(n, dach, [R.p(xa, ya, -ueber * 0.6), R.p(xb, yb, -ueber * 0.6), R.p(xb, yb, tiefe), R.p(xa, ya, tiefe)], d_, UP)
                flaeche(n, stein or A.get("stein", "Sandstein"), [R.p(xa, ya - 0.2, -ueber * 0.6), R.p(xb, yb - 0.2, -ueber * 0.6), R.p(xb, yb, -ueber * 0.6), R.p(xa, ya, -ueber * 0.6)], st(0.45, 0.0), R.a)
                if s < 2:
                    flaeche(n, stein or A.get("stein", "Sandstein"), [R.p(xa, ya - 0.2, -ueber * 0.6), R.p(xb, yb - 0.2, -ueber * 0.6), R.p(xb, yb - 0.2, 0), R.p(xa, ya - 0.2, 0)], st(0.45, 0.0, 0.7), -UP)

    def pult(self, s, f, x0, x1, tiefe, aussen, innen, ueber=0.35, stoff=None, wange=None):
        """Pultdach vor der Front f: an der Wand in der Höhe innen, vorn in der Höhe aussen; wange: Stoff der seitlichen Dreiecke"""
        n, (p, q) = self.netze[s], self.f(f)
        R, m = Rahmen(self.lokal(p), q - p), (innen - aussen) / tiefe
        a, b, u = x0 - ueber * 0.6, x1 + ueber * 0.6, aussen - ueber * m
        K = [R.p(a, u, -tiefe - ueber), R.p(b, u, -tiefe - ueber), R.p(b, innen, 0), R.p(a, innen, 0)]
        flaeche(n, stoff or self.a.get("dach", "Schiefer"), [w + UP * 0.12 for w in K], st(0.42, 1.0), UP)
        flaeche(n, "Holzbraun", K, st(0.4, 0.0, 0.7), -UP)
        for i, j, r_ in ((0, 1, R.a), (1, 2, R.u), (3, 0, -R.u)):
            flaeche(n, "Holzbraun", [K[i], K[j], K[j] + UP * 0.12, K[i] + UP * 0.12], st(0.4, 0.0), r_)
        for x, r_ in ((x0, -R.u), (x1, R.u)):
            flaeche(n, wange or self.fronten[0][2]["reihen"][0]["stoff"], [R.p(x, aussen, -tiefe), R.p(x, aussen, 0), R.p(x, innen, 0)], st(0.42, 0.0), r_)

    def dachstueck(self, s, dreiecke, stoff=None):
        """Ergänzte Dachflächen, wo das LoD2 eine Lücke lässt: [((x, z, Höhe), (x, z, Höhe), (x, z, Höhe))]"""
        for t in dreiecke:
            flaeche(self.netze[s], stoff or self.a.get("dach", "Schiefer"), [v(*self.lokal(w[:2])[:1], w[2], self.lokal(w[:2])[1]) for w in t], st(0.42, 1.0), UP)

    def altan(self, s, zug, y, brust="steindocken", stoff=None, vor_=0.12, boden="Sockelstein", pfosten=None):
        """Terrasse auf einem Vorbau: Boden, Randgesims und Brüstung über dem Linienzug (h.zug). pfosten=(bis, Stoff, Dicke): Stützen an den Ecken, so wird daraus eine Loggia; liegt bis unter y, stehen sie unter der Terrasse"""
        n, stoff = self.netze[s], stoff or self.fronten[0][2].get("stein", "Sandstein")
        L = [self.lokal(p) for p in zug]
        flaeche(n, boden, [v(p[0], y + 0.02, p[1]) for p in L], st(0.45, 0.0), UP)
        umlauf(n, stoff, L, [(0.0, y - 0.28), (vor_ * 0.5, y - 0.2), (vor_, y - 0.08), (vor_, y + 0.02), (-0.2, y + 0.04)] if s < 2 else [(0.0, y - 0.25), (vor_, y), (-0.2, y + 0.03)], st(0.5, 0.0), offen=True)
        if brust:
            self.bruestung(s, zug, y + 0.03, brust, None if brust == "gitter" else pfosten[1] if pfosten and pfosten[0] > y else stoff, einzug=0.10)
        if pfosten:
            bis, holz, w = pfosten
            for i, p in enumerate(L):
                a = eins(v(*(np.asarray(L[min(i + 1, len(L) - 1)]) - L[max(i - 1, 0)])[[0]], 0, (np.asarray(L[min(i + 1, len(L) - 1)]) - L[max(i - 1, 0)])[1]))
                n.quader(holz, (p[0], (y + bis) / 2, p[1]), (w, abs(bis - y), w), a, farbe=st(0.4, 0.0))
            if bis > y:
                umlauf(n, holz, L, [(-w / 2, bis - 0.32), (w / 2, bis - 0.32), (w / 2, bis), (-w / 2, bis)], st(0.4, 0.0), offen=True)

    def podest(self, s, f, x0, x1, tiefe, oben, stoff="Sockelstein", kante="Sandstein"):
        """Terrasse vor der Front"""
        stoff, kante = altstein(stoff, "Sockel"), altstein(kante)
        p, q = self.f(f)
        R = Rahmen(self.lokal(p), q - p)
        kiste(self.netze[s], stoff, R, x0, x1, self.grund(p, q) - 1.0, oben - 0.06, -tiefe, 0.0)       # endet in der Deckplatte, nicht an ihrer Unterseite
        kiste(self.netze[s], kante, R, x0 - 0.06, x1 + 0.06, oben - 0.12, oben, -tiefe - 0.06, 0.0)

    def _brust(self, s, a, b, art, stoff, hoch=0.9, pfosten=True, abst=0.17):
        """Brüstung zwischen zwei Raumpunkten auf Höhe des Bodens"""
        stoff = altstein(stoff)
        if not art:
            return
        n, L = self.netze[s], float(np.linalg.norm((b - a)[[0, 2]]))
        if L < 0.15:
            return
        R = Rahmen(a, eins(v(*(b - a))))
        R.o = v(a[0], 0, a[2])
        y, F = a[1], st(0.45, 0.0)
        if art == "mauer":
            beidseits(n, stoff, R, 0, L, y, y + hoch - 0.08, 0.10, F)
            beidseits(n, stoff, R, -0.04, L + 0.04, y + hoch - 0.08, y + hoch, 0.14, F)
            return
        stein = art == "steindocken"
        if s == 2:
            beidseits(n, stoff, R, 0, L, y, y + hoch, 0.08 if stein else 0.02, st(0.45, 0.0, 0.8))
            return
        m = 0.11 if stein else 0.05
        beidseits(n, stoff, R, 0, L, y + hoch - (0.14 if stein else 0.08), y + hoch, m * 1.15, F)
        beidseits(n, stoff, R, 0, L, y + (0.0 if stein else 0.08), y + (0.14 if stein else 0.15), m, F)
        u, o = y + (0.14 if stein else 0.15), y + hoch - (0.14 if stein else 0.08)
        if stein:
            abst = 0.26
        k = max(1, int(L / abst))
        for i in range(k):
            x = L * (i + 0.5) / k
            c = R.p(x, 0, 0)
            if stein:
                dreh(n, stoff, (c[0], c[2]), [(0.045, u), (0.085, u + (o - u) * 0.30), (0.035, u + (o - u) * 0.72), (0.06, o)] if s == 0 else [(0.05, u), (0.08, u + (o - u) * 0.3), (0.045, o)], 6 if s == 0 else 4, st(0.45, 0.0))
            elif art == "docken":
                r = 0.036
                for (ra, ya), (rb, yb) in (((r * 0.6, u), (r * 1.25, u + (o - u) * 0.35)), ((r * 1.25, u + (o - u) * 0.35), (r * 0.6, o))) if s == 0 else (((r, u), (r, o)),):
                    for ux, uz in ((R.u, R.a), (R.a, -R.u), (-R.u, -R.a), (-R.a, R.u)):
                        n.vieleck(stoff, [c + ux * w * g + uz * w + UP * z for w, z, g in ((ra, ya, 1), (ra, ya, -1), (rb, yb, -1), (rb, yb, 1))][::-1], F, None, uz)
            elif art == "brett":
                beidseits(n, stoff, R, x - abst * 0.36, x + abst * 0.36, u, o, 0.015, F)
            elif art == "gitter":
                n.stab(stoff, c + UP * u, c + UP * o, [(-0.008, -0.008), (0.008, -0.008), (0.008, 0.008), (-0.008, 0.008)], R.u, enden=False)
        if art == "kreuz":
            g = max(1, round(L / 0.9))
            for i in range(g):
                x, z = L * i / g, L * (i + 1) / g
                for vz in (0, 1):
                    H = Rahmen(R.p(L, 0, 0), -R.u) if vz else R
                    for y2, y3 in ((u, o), (o, u)):
                        leiste(n, stoff, H, (x, y2), (z, y3), 0.07, 0.0, 0.03, f=F)

    def bruestung(self, s, zug, y, art="steindocken", stoff=None, hoch=0.95, pfosten=0.26, geschlossen=False, einzug=0.0):
        """Brüstung über einem Linienzug aus Punkten in Spielkoordinaten (h.bei, h.zug), Pfosten an den Ecken. art: steindocken, docken, gitter, mauer, kreuz"""
        stoff = altstein(stoff or ("Gusseisen" if art == "gitter" else "Sandstein"))
        P = [self.lokal(p) for p in zug]
        P = [v(p[0], y, p[1]) for p in P + P[:1] * geschlossen]
        for a, b in zip(P, P[1:]):
            L = float(np.linalg.norm(b - a))
            u, k = (b - a) / L, max(1, round(L / 2.6)) if pfosten and s < 2 else 1
            for i in range(k):
                self._brust(s, a + u * (L * i / k + (pfosten / 2 if pfosten else 0)), a + u * (L * (i + 1) / k - (pfosten / 2 if pfosten else 0)), art, stoff, hoch)
                if pfosten and i and s < 2:
                    self.netze[s].quader(stoff, a + u * L * i / k + UP * (hoch + 0.04) / 2, (pfosten * 0.9, hoch + 0.04, pfosten * 0.9), u, farbe=st(0.5, 0.0))
        if pfosten and s < 2:
            for i, p in enumerate(P[:-1] if geschlossen else P):
                u = eins(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)] if 0 < i < len(P) - 1 else P[1] - P[0])
                self.netze[s].quader(stoff, p + UP * (hoch + 0.10) / 2, (pfosten, hoch + 0.10, pfosten), u, farbe=st(0.5, 0.0))

    # ------------------------------------------------------------------ Stein
    def saeule(self, s, R, x, t, y0, y1, r=0.17, stoff="Sandstein"):
        """Säule mit Basis und Kapitell"""
        c = R.p(x, 0, t)
        h = y1 - y0
        prof = [(r * 1.35, y0), (r * 1.35, y0 + 0.10), (r * 1.05, y0 + 0.18), (r, y0 + 0.24), (r * 0.86, y1 - 0.30), (r * 1.0, y1 - 0.26), (r * 1.35, y1 - 0.10)] if s == 0 else [(r * 1.2, y0), (r, y0 + 0.2), (r * 0.86, y1 - 0.28), (r * 1.3, y1 - 0.1)]
        dreh(self.netze[s], stoff, (c[0], c[2]), prof, (12, 7, 4)[s], st(0.45, 0.0))
        kiste(self.netze[s], stoff, R, x - r * 1.45, x + r * 1.45, y1 - 0.10, y1, t - r * 1.45, t + r * 1.45)
        kiste(self.netze[s], stoff, R, x - r * 1.45, x + r * 1.45, y0 - 0.02, y0 + 0.04, t - r * 1.45, t + r * 1.45) if s < 2 else None

    def arkade(self, s, f, x0, x1, y0, y1, tiefe=2.0, n=3, bogen_=True, stoff=None, saeulen="Sandstein", kaempfer=None, brust=None, oben="steindocken", unterbau="Sockelstein", dick=0.32, r=0.17, seitlich=1, pfeiler=0.42, obenhoch=0.95, gesims=0.24):
        """Offene Vorhalle, steinerne Loggia oder Altan: Boden y0, Oberkante y1 (Terrasse). n Öffnungen vorn, seitlich je Schmalseite. bogen_: Rundbögen über Säulen, sonst gerader Architrav.
        brust: Brüstung zwischen den Säulen, oben: Brüstung der Terrasse (None: keine), unterbau: Stoff bis zum Gelände, None: frei"""
        nn = self.netze[s]
        p, q = self.f(f)
        W = Rahmen(self.lokal(p), q - p)
        A = self.fronten[0][2]
        stoff = stoff or A["reihen"][-1]["stoff"]
        ecken = [W.p(x0, 0, 0.0), W.p(x0, 0, -tiefe), W.p(x1, 0, -tiefe), W.p(x1, 0, 0.0)]
        fuss = self.grund(p, q) - 0.6
        if unterbau:
            kiste(nn, unterbau, W, x0 - 0.08, x1 + 0.08, fuss, y0 - 0.02, -tiefe - 0.08, 0.0)
        flaeche(nn, "Sockelstein", [W.p(x0 - 0.08, y0 + 0.002, 0), W.p(x0 - 0.08, y0 + 0.002, -tiefe - 0.08), W.p(x1 + 0.08, y0 + 0.002, -tiefe - 0.08), W.p(x1 + 0.08, y0 + 0.002, 0)], st(0.45, 0.0, 0.8), UP)
        # Umlauf: linke Schmalseite, Front, rechte Schmalseite, jeweils von außen links nach rechts
        for a, b, m in ((ecken[0], ecken[1], seitlich), (ecken[1], ecken[2], n), (ecken[2], ecken[3], seitlich)):
            L = float(np.linalg.norm(b - a))
            R = Rahmen(v(a[0], 0, a[2]), b - a)
            if not m:
                wand(nn, stoff, R, [(0, y0), (L, y0)], [(0, y1), (L, y1)], (), st(0.4))
                continue
            feld = (L - pfeiler) / m
            b_ = feld - pfeiler * 0.8
            if bogen_:
                ky = kaempfer or y1 - gesims - 0.35 - b_ / 2
                lo = [bogen(pfeiler / 2 + feld * (i + 0.5), b_, ky, ky - 0.001, min(b_ / 2, y1 - gesims - 0.2 - ky), 10 if s == 0 else 6) for i in range(m)]
            else:
                ky = kaempfer or y1 - gesims - 0.5
                lo = []
            wand(nn, stoff, R, [(0, ky), (L, ky)], [(0, y1), (L, y1)], lo, st(0.4))
            H = Rahmen(R.p(L, 0, dick), -R.u)
            wand(nn, stoff, H, [(dick, ky), (L - dick, ky)], [(dick, y1), (L - dick, y1)], [{"oben": [(L - x, y) for x, y in o["oben"]][::-1], "yb": o["yb"]} for o in lo], st(0.35, 0.0, 0.75))
            for o in lo:
                leibung(nn, stoff if s else saeulen, R, o, dick, st(0.4, 0.0, 0.8), 0.0, sohle=False)
                if s == 0:
                    xs = [(x, y) for x, y in o["oben"]]
                    for g, h in zip(xs, xs[1:]):
                        leiste(nn, saeulen, R, h, g, 0.10, 0.0, 0.04, f=st(0.5, 0.0))
            grenzen = [0.0] + [pfeiler / 2 + feld * i for i in range(1, m)] + [L]
            for i, x in enumerate(grenzen):
                if 0 < i < m:
                    nn.vieleck(stoff, [R.p(x - pfeiler * 0.4, ky, 0), R.p(x - pfeiler * 0.4, ky, dick), R.p(x + pfeiler * 0.4, ky, dick), R.p(x + pfeiler * 0.4, ky, 0)], st(0.4, 0.0, 0.8))
                    self.saeule(s, R, x, dick / 2, y0, ky, r, saeulen)
            if brust:
                for x, z in zip(grenzen, grenzen[1:]):
                    self._brust(s, R.p(x + 0.2, y0, dick / 2), R.p(z - 0.2, y0, dick / 2), brust, "Gusseisen" if brust == "gitter" else saeulen)
        for x, t in ((x0, -tiefe), (x1, -tiefe)):                         # Eckpfeiler und Wandvorlagen
            ky = (kaempfer or y1 - gesims - 0.6)
            if not bogen_:
                kiste(nn, saeulen, W, min(x, x + (pfeiler if x == x0 else -pfeiler)), max(x, x + (pfeiler if x == x0 else -pfeiler)), y0, ky, t, t + pfeiler)
            if bogen_:
                self.saeule(s, W, x + (pfeiler / 2 if x == x0 else -pfeiler / 2), t + pfeiler / 2, y0, self._kaempfer(x0, x1, y1, n, pfeiler, gesims, kaempfer), r, saeulen)
        flaeche(nn, "Putz", [W.p(x0, y1 - 0.2, 0), W.p(x0, y1 - 0.2, -tiefe), W.p(x1, y1 - 0.2, -tiefe), W.p(x1, y1 - 0.2, 0)], st(0.4, 0.0, 0.6), -UP)
        zug = [np.array([w[0], w[2]]) for w in ecken]
        umlauf(nn, saeulen, zug, [(0.0, y1 - gesims), (0.06, y1 - gesims * 0.6), (0.16, y1 - gesims * 0.3), (0.16, y1), (-0.3, y1 + 0.03)], st(0.5, 0.0), offen=True)
        flaeche(nn, "Sockelstein", [W.p(x0, y1 + 0.02, 0), W.p(x0, y1 + 0.02, -tiefe), W.p(x1, y1 + 0.02, -tiefe), W.p(x1, y1 + 0.02, 0)], st(0.45, 0.0), UP)
        if oben:
            self.bruestung(s, [self.bei(f, x0 + 0.12, 0.0) if x0 + 0.12 >= 0 else tuple(np.asarray(self.bei(f, 0.0)) - np.asarray(self._u(f)) * -(x0 + 0.12)), self._pkt(f, x0 + 0.12, -tiefe + 0.12), self._pkt(f, x1 - 0.12, -tiefe + 0.12), self._pkt(f, x1 - 0.12, 0.0)], y1 + 0.02, oben, None if oben == "gitter" else saeulen, obenhoch)

    @staticmethod
    def _kaempfer(x0, x1, y1, n, pfeiler, gesims, kaempfer):
        return kaempfer or y1 - gesims - 0.35 - ((x1 - x0 - pfeiler) / n - pfeiler * 0.8) / 2

    def _u(self, f):
        p, q = self.f(f)
        return (q - p) / math.dist(p, q)

    def _pkt(self, f, x, t):
        """Wie bei(), aber ohne Zählung vom Ende: x darf vor dem Anfang der Front liegen"""
        p, u = self.f(f)[0], self._u(f)
        return tuple(p + u * x + np.array([u[1], -u[0]]) * t)

    def treppe(self, s, f, x, b, oben, stufen=6, lauf="vor", tiefe=0.0, stoff="Sockelstein", wangen=True, gelaender=None, boden=None):
        """Freitreppe von oben bis zum Gelände. lauf vor: von der Wand weg, links oder rechts: längs der Wand (b ist dann die Tiefe). tiefe: Abstand der obersten Stufe von der Wand"""
        stoff = altstein(stoff)
        n = self.netze[s]
        p, q = self.f(f)
        R, tr = Rahmen(self.lokal(p), q - p), self.TREPPE
        fuss = self.grund(p, q) if boden is None else boden
        h = (oben - fuss) / stufen
        k = stufen if s < 2 else 2
        h, tr = (oben - fuss) / k, tr * stufen / k
        for i in range(k):
            o, a = oben - i * h, i * tr
            if lauf == "vor":
                kiste(n, stoff, R, x - b / 2, x + b / 2, fuss - 0.5, o, -tiefe - a - tr, -tiefe - a)
                flaeche(n, stoff, [R.p(x - b / 2, o, -tiefe - a), R.p(x + b / 2, o, -tiefe - a), R.p(x + b / 2, o, -tiefe - a - tr), R.p(x - b / 2, o, -tiefe - a - tr)], st(0.4, 0.0), UP)
            else:
                vz = -1 if lauf == "links" else 1
                xa, xb = sorted((x + vz * a, x + vz * (a + tr)))
                kiste(n, stoff, R, xa, xb, fuss - 0.5, o, -tiefe - b, -tiefe)
        lang = k * tr
        if wangen:
            for vz in (-1, 1):
                seite = [(0.0, fuss - 0.5), (lang + 0.1, fuss - 0.5), (lang + 0.1, fuss + 0.35), (0.2, oben + 0.35), (0.0, oben + 0.35)]
                if lauf == "vor":
                    prisma_quer(n, stoff, R, x + vz * (b / 2 + 0.13), 0.26, [(-tiefe - a, y) for a, y in seite])
                elif vz > 0:
                    w = -1 if lauf == "links" else 1
                    k_ = [(x + w * a, y) for a, y in seite]
                    prisma(n, stoff, R, k_ if w > 0 else k_[::-1], -tiefe - b - 0.24, -tiefe - b)
                    prisma(n, stoff, Rahmen(R.p(0, 0, -tiefe - b), -R.u), [(-a, y) for a, y in (k_[::-1] if w > 0 else k_)], 0.0, 0.24)

    def kamin(self, s, ort, y0, y1, b=0.75, t=0.55, stoff="Klinkerrot", f=0, kopf="Sandstein"):
        """Schornstein, ausgerichtet nach der Front f"""
        n, c = self.netze[s], self.lokal(ort)
        u = self._u(f)
        ux = (u[0], 0, u[1])
        n.quader(stoff, (c[0], (y0 + y1) / 2, c[1]), (b, y1 - y0, t), ux, farbe=st(0.5, 1.0))
        if s < 2:
            n.quader(kopf, (c[0], y1 + 0.05, c[1]), (b + 0.14, 0.12, t + 0.14), ux, farbe=st(0.7, 0.0))
            n.quader(stoff, (c[0], y1 - 0.35, c[1]), (b + 0.07, 0.10, t + 0.07), ux, farbe=st(0.5, 0.0))
            for i in range(2 if b > 0.6 else 1) if s == 0 else ():
                q = c + np.array(u) * ((i - 0.5) * b * 0.45 if b > 0.6 else 0.0)
                dreh(n, "Klinkerbogen", tuple(q), [(0.11, y1 + 0.10), (0.09, y1 + 0.36), (0.0, y1 + 0.36)], 8)

    def knauf(self, s, ort, y, hoch=1.0, stoff="Schiefergrat"):
        """Dachspitze: gedrehter Schaft mit Kugel"""
        if s < 2:
            c = self.lokal(ort)
            dreh(self.netze[s], stoff, tuple(c), [(0.11, y - 0.1), (0.05, y + hoch * 0.2), (0.04, y + hoch * 0.5), (0.11, y + hoch * 0.62), (0.03, y + hoch * 0.74), (0.0, y + hoch)], 6 if s == 0 else 4)

    def dachgaube(self, s, f, x, y, **k):
        self.gaube(s, *self.f(f), x, y, **{"stoff": self.a.get("dach", "Schiefer"), **k})

    def steinfeld(self, s, f, felder, stoff=None, vor_=0.05):
        """Werksteinflächen auf der Wand: [(x0, x1, y0, y1)], etwa Pilaster, Brüstungsfelder, Kartuschen"""
        stoff = stoff or self.fronten[0][2].get("stein", "Sandstein")
        if s < 2:
            return self.pilaster(s, *self.f(f), felder, stoff, vor_)
        p, q = self.f(f)
        R = Rahmen(self.lokal(p), q - p)
        for x0, x1, y0, y1 in felder:
            self.netze[s].vieleck(stoff, [R.p(x0, y0, -vor_), R.p(x1, y0, -vor_), R.p(x1, y1, -vor_), R.p(x0, y1, -vor_)], st(0.45, 0.0), None, R.a)

    def platte(self, s, f, x, b, y, brust="gitter", tiefe=1.0, stoff=None):
        """Balkon mit Steinplatte auf Kragsteinen; brust: gitter, baluster, mauer"""
        p, q = self.f(f)
        balkon(self.netze[s], Rahmen(self.lokal(p), q - p), x, b, y, s, stoff or self.fronten[0][2].get("stein", "Sandstein"), "Gusseisen", tiefe, brust)


def beidseits(n, mat, R, x0, x1, y0, y1, d_, f=st(0.45, 0.0)):
    """Quader der Dicke 2 d_ um die Ebene R, ohne Boden"""
    m = R.p((x0 + x1) / 2, (y0 + y1) / 2, 0)
    n.quader(mat, m, (x1 - x0, y1 - y0, 2 * d_), R.u, farbe=f)


def prisma_quer(n, mat, R, x, b, seite, f=st(0.45, 0.0)):
    """Körper quer zur Front: Seitenansicht [(t, y)] mit t hinter der Wand (davor negativ), Mitte x, Breite b"""
    for vz in (-1, 1):
        flaeche(n, mat, [R.p(x + vz * b / 2, y, t) for t, y in seite], f, R.u * vz)
    m = np.mean(np.array(seite), axis=0)
    for (ta, ya), (tb, yb) in zip(seite, seite[1:] + seite[:1]):
        if abs(ta - tb) + abs(ya - yb) < 1e-5:
            continue
        aus = np.array([yb - ya, -(tb - ta)])
        if aus @ (np.array([(ta + tb) / 2, (ya + yb) / 2]) - m) < 0:
            aus = -aus
        flaeche(n, mat, [R.p(x - b / 2, ya, ta), R.p(x + b / 2, ya, ta), R.p(x + b / 2, yb, tb), R.p(x - b / 2, yb, tb)], f, UP * aus[1] - R.a * aus[0])


# ---------------------------------------------------------------------- Bau und Verzeichnisse
class Sammlung:
    def __init__(self, teil):
        self.teil, self.haeuser = teil, {}
        self.ziel = os.path.normpath(os.path.join(WURZEL, "godot", "assets", "models", "blasewitz", teil))
        self.hier = os.path.join(HIER, teil)

    def haus(self, name, gids, kachel):
        def nimm(fn):
            self.haeuser[name] = ([gids] if isinstance(gids, str) else list(gids), kachel, fn)
            return fn
        return nimm

    def _laden(self, tiles, kachel, gids, alle, m):
        if kachel not in alle:
            alle[kachel] = karte(tiles, kachel)
        voll = [next((b["gid"] for b in alle[kachel] if b["gid"].endswith(g)), None) for g in gids]
        if None in voll:
            raise SystemExit("Kennung nicht gefunden: %s in %s" % (gids, kachel))
        h = Villa([b for b in alle[kachel] if b["gid"] in voll], lambda x, z: m.ground(x, z), {})
        bb = h.umriss.buffer(4).bounds
        h.a = {"nachbarn": unary_union([Polygon(b["rings"][0]).buffer(0) for b in alle[kachel] if b["gid"] not in voll and b["eave"] > 7.0 and lp.cut(b["_bb"], bb)])}
        return h, voll

    @staticmethod
    def _wege(tiles, kachel):
        """Straßen und Wege mit Namen aus der Kachel und ihren Nachbarn"""
        x, y = (int(w) for w in kachel.split("_"))
        aus = []
        for a in (-2, 0, 2):
            for b in (-2, 0, 2):
                f = os.path.join(tiles, "%d_%d" % (x + a, y + b), "city.json")
                if os.path.exists(f):
                    aus += [LineString([w[:2] for w in c["pts"]]) for c in json.load(open(f, encoding="utf-8"))["roads"] if c.get("name") and len(c["pts"]) > 1]
        return aus

    def lauf(self):
        tiles, nur = sys.argv[1], sys.argv[2:]
        m, alle = lp.Map(tiles), {}
        os.makedirs(self.ziel, exist_ok=True)
        if nur[:1] == ["plan"]:
            for name in nur[1:]:
                gids, kachel, _ = self.haeuser[name] if name in self.haeuser else ([name.split(":")[1]], name.split(":")[0], None)
                print(name, kachel, gids)
                self._laden(tiles, kachel, gids, alle, m)[0].plan()
            return
        pfad = os.path.join(self.ziel, "modelle.json")
        verz = json.load(open(pfad)) if os.path.exists(pfad) else {}
        tpfad, wege = os.path.join(self.ziel, "tueren.json"), {}
        tueren = json.load(open(tpfad)) if os.path.exists(tpfad) else {}
        for name, (gids, kachel, fn) in self.haeuser.items():
            if nur and name not in nur:
                continue
            h, voll = self._laden(tiles, kachel, gids, alle, m)
            h.a.update({k: w for k, w in fn(h).items()})
            h.traufe = h.a.get("traufe", h.traufe)
            netze = h.bauen()
            ort = [float(h.ort[0]), round(h.ref, 3), float(h.ort[1])]
            schreibe(os.path.join(self.ziel, name + ".glb"), netze, {"ort": ort, "gids": voll, "kachel": kachel})
            t = [netze[k].dreiecke() for k in ("haus_nah", "haus_mittel", "haus_fern")]
            print("   %-10s Dreiecke %6d %6d %5d%s" % (name, *t, "  ZU VIEL" if t[0] > 45000 or t[1] > 9000 or t[2] > 1200 else ""))
            verz.setdefault(kachel, [])[:] = [q for q in verz.get(kachel, []) if q["datei"] != name] + [{"datei": name, "ort": ort, "weg": voll + [b["gid"] for b in {b["gid"]: b for b in alle[kachel]}.values() if b["gid"].endswith(tuple(h.a.get("auch_weg", ())) or ("?",))]}]
            tuer = h.tueren(wege.setdefault(kachel, wege.get(kachel) or self._wege(tiles, kachel)))
            tueren = {g: w for g, w in tueren.items() if g != voll[0]} | ({voll[0]: tuer} if tuer else {})
        verz = {k: sorted((q for q in l if q["datei"] in self.haeuser), key=lambda q: q["datei"]) for k, l in sorted(verz.items())}
        with open(pfad, "w") as f:
            json.dump(verz, f, indent=1)
        da = {q["weg"][0] for l in verz.values() for q in l}
        with open(tpfad, "w") as f:                                       # {gid: [[x, z, nx, nz], ...]} für Pforte und Gartenweg
            json.dump({g: w for g, w in sorted(tueren.items()) if g in da}, f, indent=1)
        self.aussehen(tiles, alle)
        self.manifest()

    def aussehen(self, tiles, alle):
        """Vorgaben für Häuser ohne Modell: aussehen.json neben haeuser.py, je Adresse {gid (letzte vier Zeichen), kachel, foto, look}"""
        q, looks = os.path.join(self.hier, "aussehen.json"), {}
        if os.path.exists(q):
            for adresse, w in json.load(open(q, encoding="utf-8")).items():
                if adresse == "_":
                    continue
                if w["kachel"] not in alle:
                    alle[w["kachel"]] = karte(tiles, w["kachel"])
                g = next((b["gid"] for b in alle[w["kachel"]] if b["gid"].endswith(w["gid"])), None)
                if g:
                    looks[g] = w["look"]
                else:
                    print("   ohne Haus:", adresse)
        with open(os.path.join(self.ziel, "aussehen.json"), "w") as f:
            json.dump(looks, f, indent=1)

    def fotos(self, text):
        """Autoren der genannten Fotos aus fotos.json neben haeuser.py: {Dateiname: [Autor, Lizenz]}"""
        q, t = os.path.join(self.hier, "fotos.json"), text.lower()
        if not os.path.exists(q):
            return []
        return ["%s (%s, %s)" % (n, *a) for n, a in json.load(open(q, encoding="utf-8")).items() if n.rsplit(".", 1)[0].lower() in t]

    def manifest(self):
        l = [{"file": "aussehen.json, modelle.json", "inhalt": "Vorgaben für den Fassadenbau je Haus und Verzeichnis der eigenen Modelle", "script": f"tools/blasewitz/{self.teil}/haeuser.py", "quellen": "nach frei lizenzierten Fotos bei Wikimedia Commons beschrieben, keine Bilder enthalten"}]
        for name, (_, _, fn) in sorted(self.haeuser.items()):
            pfad = os.path.join(self.ziel, name + ".glb")
            if not os.path.exists(pfad):
                continue
            with open(pfad, "rb") as f:
                kopf = f.read(20)
                g = json.loads(f.read(int.from_bytes(kopf[12:16], "little")))
            l.append({"file": name + ".glb", "bau": " ".join(fn.__doc__.split()), "tris": {m["name"].split("_")[-1]: sum(g["accessors"][q["indices"]]["count"] for q in m["primitives"]) // 3 for m in g["meshes"]},
                      "materials": sorted(m["name"] for m in g["materials"]), "script": f"tools/blasewitz/{self.teil}/haeuser.py",
                      "fotos": self.fotos(fn.__doc__), "quellen": "Grundriss und Dach LoD2, Gelände DGM1: © GeoSN, dl-de/by-2-0. Ansichten nach den genannten Fotos bei Wikimedia Commons nachgebaut, keine Bilder enthalten"})
        q = os.path.join(self.hier, "aussehen.json")
        if os.path.exists(q):
            l[0]["fotos"] = sorted({z for w in json.load(open(q, encoding="utf-8")).values() if isinstance(w, dict) for z in self.fotos(w.get("foto", ""))})
        with open(os.path.join(self.ziel, "MANIFEST.json"), "w") as f:
            json.dump(l, f, indent=1, ensure_ascii=False)
