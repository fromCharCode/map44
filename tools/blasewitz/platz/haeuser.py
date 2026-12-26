"""Eigene Modelle für Schillerplatz und Loschwitzer Straße in Blasewitz -> godot/assets/models/blasewitz/platz/haus_<kennung>.glb

  haeuser.py <karte/tiles> [Kennung ...]

Baukörper und Dach: LoD2 des GeoSN. Fronten: nach frei lizenzierten Fotos bei Wikimedia Commons (nur angesehen), je Haus im Text genannt.
Werkzeug: tools/loebtau/nord/haus.py (Fronten, Giebel, Erker, Helme, Gauben) samt den Bauteilen der Häuser dort. Rückseiten und alles, was
das Foto nicht zeigt, sind ANNAHMEN und im Text so bezeichnet. aussehen.json: Vorgaben für den Fassadenbau der übrigen belegten Häuser.
"""
import copy
import importlib
import json
import math
import os
import sys

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
WERK = os.path.dirname(os.path.dirname(HIER))
for p in (WERK, os.path.dirname(HIER), os.path.join(WERK, "loebtau", "nord"), HIER):
    sys.path.insert(0, p)
from shapely.geometry import Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import lod2_parts as lp  # noqa: E402
from haus import Haus, flaeche, kappen, st  # noqa: E402
from lib import schreibe  # noqa: E402
from neubau import karte  # noqa: E402
from teile import glaetten  # noqa: E402
import haus  # noqa: E402
import teile as teile_  # noqa: E402
import villa  # noqa: E402

_balkon, _gitter = haus.balkon, haus.gitter


def balkon(n, R, x, b, y, s, mat="Sandstein", gel="Gusseisen", tiefe=0.95, brust="gitter"):
    """Balkon aus haus.py. Dort wird die Balusterbrüstung in der Mittelstufe ein geschlossener Kasten, hier bleibt sie durchbrochen"""
    if s != 1 or brust != "baluster" or not teile_.FEIN:
        return _balkon(n, R, x, b, y, s, mat, gel, tiefe, brust)
    haus.gitter = lambda *a, **k: None
    try:
        _balkon(n, R, x, b, y, s, mat, gel, tiefe, "gitter")
    finally:
        haus.gitter = _gitter
    teile_.balkon_mitte(n, R, x, b, y, mat, tiefe)


haus.balkon = balkon

ZIEL = os.path.join(WERK, "..", "godot", "assets", "models", "blasewitz", "platz")
TEILE = ("zeile_platz", "markt")                 # Module mit HAEUSER = {Name: (Kennungen, Kachel, Funktion)}
HAEUSER = {}
for t in TEILE:
    if os.path.exists(os.path.join(HIER, t + ".py")):
        HAEUSER.update(importlib.import_module(t).HAEUSER)


def entschlacken(n, ziel=1200, stufen=((0.13, 0.45), (0.17, 0.60), (0.22, 0.80), (0.28, 1.0), (0.34, 1.3)), dicht=False):
    """Fernstufe (ab 380 m): Dreiecke streichen, die schmaler oder kürzer sind, als ein Bildpunkt dort groß ist, notfalls in mehreren Schritten.
    dicht: schmale Dreiecke bleiben, wenn sie an ein großes derselben Fläche grenzen, sonst fehlten der Wand neben den Fenstern Splitter"""
    for breit, spanne in stufen:
        for l in n.teile.values():
            D = [np.asarray(P).reshape(-1, 3, 3) for P, *_ in l]
            gut = []
            for T in D:
                k = np.stack([np.linalg.norm(T[:, a] - T[:, b], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))])
                fl = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
                hoch = fl / np.maximum(k.max(0), 1e-6)
                gut.append(((k.max(0) > spanne) | (dicht & (hoch > 0.12))) & (hoch > breit))                     # Leibungen sind kurz und breit, ohne sie sähe man in die Wand
            if dicht and D:
                T, g = np.round(np.concatenate(D) * 500).astype(int), np.concatenate(gut)
                N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]).astype(float)
                N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
                kante = lambda i: [tuple(sorted((tuple(T[i, a]), tuple(T[i, b])))) for a, b in ((0, 1), (1, 2), (2, 0))]          # noqa: E731
                for _ in range(2):
                    an = {}
                    for i in np.where(g)[0]:
                        for q in kante(i):
                            an.setdefault(q, []).append(i)
                    for i in np.where(~g)[0]:
                        g[i] = any(N[i] @ N[j] > 0.97 for q in kante(i) for j in an.get(q, ()))
                gut = np.split(g, np.cumsum([len(w) for w in D])[:-1])
            for i, (P, *rest) in enumerate(l):
                g3 = np.repeat(gut[i], 3)
                l[i] = tuple(np.asarray(w)[g3] for w in (P, *rest))
        if n.dreiecke() <= ziel:
            return


class Zeilenhaus(Haus):
    """Haus in geschlossener Zeile; die Fernstufe nimmt die vereinfachten Wände und Fenster aus villa.py. plan: Höhe des ebenen Dachs aus teile.plandach, darüber steht kein Giebel des LoD2"""
    plan = None

    def _front(self, s, p, q, a, i):
        villa._stufe(s)
        super()._front(s, p, q, a, i)

    def _loggia(self, s, R, o, e, r, a, key, *w):
        if s < 2:
            return super()._loggia(s, R, o, e, r, a, key, *w)
        x0, x1, y0, y1 = villa.spann(o)
        self.netze[2].vieleck(r["stoff"], [R.p(*q, -0.02) for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], villa.st(0.4, 0.0, 0.35), None, R.a)

    def _giebel_kuerzen(self):
        """Giebeldreiecke des LoD2 beginnen oft unter der Oberkante der Wand und lägen dort auf ihr. Übrig bleibt der Teil darüber, bis zum ebenen Dach. Rückgabe: Giebel an Außenkanten [(Normale, Abstand, von, bis)]"""
        aus = []
        for b in self.teile:
            y, neu, G = b["eave"] + 0.06, [], b.get("gables") or []
            for i in range(0, len(G) - 10, 11):
                nn, P = np.array(G[i:i + 2], float), np.array(G[i + 2:i + 11], float).reshape(3, 3)
                if self.umriss.exterior.distance(Point(P[:, [0, 2]].mean(0))) < 0.8:
                    q = P[:, [0, 2]]
                    w = q @ np.array([-nn[1], nn[0]])
                    if P[:, 1].max() > y + 0.6:
                        aus.append((nn, float(q[0] @ nn), w.min(), w.max()))
                    P = kappen(P, [(np.array([0.0, -1.0, 0.0]), -y)] + ([(np.array([0.0, 1.0, 0.0]), self.plan + self.ref - b["ref"])] if self.plan else []))
                for k in range(1, len(P) - 1):
                    neu += [*nn, *P[0], *P[k], *P[k + 1]]
            b["gables"] = [float(x) for x in neu]
        return aus

    def _rueck(self, s):
        """brandstoff: Stoff der Wandflächen über der Traufe (Brandwandköpfe zwischen den Dächern, Giebeldreiecke)"""
        hell, dunkel, n = self.a.get("rueckwand", "Putz"), self.a.get("brandstoff"), self.netze[s]
        giebel, mans = self._giebel_kuerzen(), self.a.get("mansardstoff")
        vor, vorm = len(n.teile.get(hell, ())), len(n.teile.get(mans, ()))
        super()._rueck(s)
        # Das LoD2 führt die Mansarde als senkrechte Wand. An Brandwänden und unter einem Giebel ist sie wirklich Wand: Putz statt Ziegel, an der Dachschräge der Front gekürzt
        neu = n.teile[mans][vorm:] if mans in n.teile else []
        if neu:
            del n.teile[mans][vorm:]
        for P, *rest in neu:
            D = np.asarray(P, float).reshape(-1, 3, 3)
            nn = np.cross(D[:, 1] - D[:, 0], D[:, 2] - D[:, 0])
            nn = nn[:, [0, 2]] / np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]
            m = D.mean(1)[:, [0, 2]] + np.asarray(self.ort)
            wand_ = [self.a["nachbarn"].intersects(Point(c + a * 0.95)) or any(a @ g > 0.99 and abs(c @ g - d) < 0.3 and u - 0.3 < c @ np.array([-g[1], g[0]]) < o + 0.3 for g, d, u, o in giebel) for c, a in zip(m, nn)]
            for k in np.where(wand_)[0]:
                Q = kappen(D[k], [q[:2] for q in self.steil()])
                if Q:
                    flaeche(n, hell, Q, st(0.45, 1.0), np.array([nn[k][0], 0.0, nn[k][1]]))
            w = ~np.repeat(np.array(wand_, bool), 3)
            if w.any():
                n.teile.setdefault(mans, []).append(tuple(np.asarray(q)[w] for q in (P, *rest)))
        if not dunkel:
            return
        neu, n.teile[hell] = n.teile[hell][vor:], n.teile[hell][:vor]
        for P, *rest in neu:
            oben = np.repeat(np.asarray(P).reshape(-1, 3, 3)[:, :, 1].min(1) > self.traufe - 1.5, 3)
            for stoff, w in ((dunkel, oben), (hell, ~oben)):
                if w.any():
                    n.teile.setdefault(stoff, []).append(tuple(np.asarray(q)[w] for q in (P, *rest)))

    def bauen(self):
        try:
            return super().bauen()
        finally:
            villa._stufe(0)


def lang(k):
    return k if k.startswith("DESNAT") else "DESNATPU1000" + k


def tueren(h, gids):
    """Hauseingänge der Fronten: [x, z, nx, nz], Fußpunkt an der Wand und Richtung zum Gehweg, Hauseingang vor den verglasten Ladentüren"""
    liste = []
    for p, q, a in h.fronten:
        u = (q - p) / np.hypot(*(q - p))
        for x, je in ((t["x"], t["je"][0]) for t in a["achsen"] if (t.get("je") or {}).get(0, {}).get("art") == "tuer"):
            liste.append((je.get("tuerglas", False), je.get("form") != "rund", -je.get("b", 1.0), [round(float(w), 2) for w in (*(p + u * x), -u[1], u[0])]))
    return {gids[0]: [t[3] for t in sorted(liste)]} if liste else {}


def tueren_schreiben(neu):
    """tueren.json für die Vorgärten: Türen der Platzhäuser, die der Villen schreibt villa.py je Sammlung"""
    pfad = os.path.join(ZIEL, "tueren.json")
    alle = json.load(open(pfad)) if os.path.exists(pfad) else {}
    alle.update(neu)
    with open(pfad, "w") as f:
        f.write("{\n" + ",\n".join(f' "{k}": {json.dumps(v)}' for k, v in sorted(alle.items())) + "\n}\n")


def manifest():
    """MANIFEST.json: Herkunft je Datei, Dreiecke und Werkstoffe aus den fertigen Modellen gelesen, Autoren und Lizenzen der Fotos aus fotos.json: {Dateiname: [Autor, Lizenz]}"""
    with open(os.path.join(HIER, "fotos.json"), encoding="utf-8") as f:
        fotos = json.load(f)
    liste = [{"file": "modelle.json, tueren.json", "inhalt": "Verzeichnis der eigenen Modelle und ihre Hauseingänge", "script": "tools/blasewitz/platz/haeuser.py",
              "quellen": "nach frei lizenzierten Fotos bei Wikimedia Commons beschrieben (Autor, Lizenz und Seite je Haus im Feld fotos), keine Bilder enthalten",
              "annahme": "Rückseiten; Merkmale, die auf den Fotos nicht zu sehen sind, bleiben weg"}]
    for kurz, (_, _, fn) in sorted(HAEUSER.items()):
        pfad = os.path.join(ZIEL, f"haus_{kurz}.glb")
        if not os.path.exists(pfad):
            continue
        with open(pfad, "rb") as f:
            kopf = f.read(20)
            g = json.loads(f.read(int.from_bytes(kopf[12:16], "little")))
        liste.append({"file": f"haus_{kurz}.glb", "bau": " ".join(fn.__doc__.split()),
                      "tris": {m["name"].split("_")[-1]: sum(g["accessors"][q["indices"]]["count"] for q in m["primitives"]) // 3 for m in g["meshes"]},
                      "materials": sorted(m["name"] for m in g["materials"]), "script": "tools/blasewitz/platz/haeuser.py",
                      "fotos": ["%s (%s, %s, https://commons.wikimedia.org/wiki/File:%s)" % (n, *w, n.replace(" ", "_")) for n, w in fotos.items() if n.rsplit(".", 1)[0].lower() in fn.__doc__.lower()],
                      "quellen": "Grundriss und Dach LoD2: © GeoSN, dl-de/by-2-0; Ansichten nach den im Text genannten Fotos bei Wikimedia Commons nachgebaut, keine Bilder enthalten",
                      "annahme": "Fenster und Stoff der Rückseiten und Hofwände, Tiefe der Loggien"})
    with open(os.path.join(ZIEL, "MANIFEST.json"), "w") as f:
        json.dump(liste, f, indent=1, ensure_ascii=False)


def main():
    tiles, nur = sys.argv[1], sys.argv[2:]
    os.makedirs(ZIEL, exist_ok=True)
    m, alle, pfad, eingang = lp.Map(tiles), {}, os.path.join(ZIEL, "modelle.json"), {}
    boden = lambda x, z: m.ground(x, z)                                                     # noqa: E731
    verzeichnis = json.load(open(pfad)) if os.path.exists(pfad) else {}
    for kurz, (gids, kachel, fn) in HAEUSER.items():
        if nur and kurz not in nur:
            continue
        if kachel not in alle:
            alle[kachel] = karte(tiles, kachel)
        gids = [lang(g) for g in gids]
        for teile_.FEIN in (True, False):                                                   # erst mit der feinen Mittelstufe, sonst ohne sie
            teile = copy.deepcopy([b for b in alle[kachel] if b["gid"] in gids])
            h = Zeilenhaus(teile, boden, {})
            bb = h.umriss.buffer(4).bounds
            h.a = {"nachbarn": unary_union([Polygon(b["rings"][0]).buffer(0) for b in alle[kachel] if b["gid"] not in gids and b["eave"] > 7.0 and lp.cut(b["_bb"], bb)])}
            h.a.update(fn(h))
            h.traufe = h.a.get("traufe", h.traufe)
            glaetten(h)
            netze = h.bauen()
            stufen = ((0.04, 0.10), (0.048, 0.40), (0.048, 0.70), (0.048, 1.00), (0.048, 1.15), (0.048, 1.30), (0.06, 0.20), (0.08, 0.28), (0.10, 0.35))
            if netze["haus_mittel"].dreiecke() > 9000:
                entschlacken(netze["haus_mittel"], 9000, stufen[:2] if teile_.FEIN else stufen, True)
            if netze["haus_mittel"].dreiecke() <= 9000:
                break
        alle[kachel][:] = [b for b in alle[kachel] if b["gid"] not in gids] + teile             # die Nachbarn richten sich nach dem berichtigten Umriss
        eingang.update(tueren(h, gids))
        entschlacken(netze["haus_fern"])
        ort = [float(h.ort[0]), round(h.ref, 3), float(h.ort[1])]
        print(kurz, "Traufe %.2f" % h.traufe, "Fronten", [(tuple(np.round(p, 1).tolist()), round(math.dist(p, q), 1)) for p, q, _ in h.fronten], "Dreiecke", [netze[k].dreiecke() for k in ("haus_nah", "haus_mittel", "haus_fern")])
        schreibe(os.path.join(ZIEL, f"haus_{kurz}.glb"), netze, {"ort": ort, "gids": gids, "kachel": kachel})
        verzeichnis.setdefault(kachel, [])[:] = [e for e in verzeichnis.get(kachel, []) if e["datei"] != f"haus_{kurz}"] + [{"datei": f"haus_{kurz}", "ort": ort, "weg": gids}]
    q = os.path.join(HIER, "aussehen.json")
    if os.path.exists(q):
        looks = {lang(a["gid"]): a["look"] for k, a in json.load(open(q, encoding="utf-8")).items() if k != "_"}
        with open(os.path.join(ZIEL, "aussehen.json"), "w") as f:
            json.dump(looks, f, indent=1)
    with open(pfad, "w") as f:
        json.dump({k: sorted(l, key=lambda e: e["datei"]) for k, l in sorted(verzeichnis.items())}, f, indent=1)
    tueren_schreiben(eingang)
    manifest()


if __name__ == "__main__":
    main()
