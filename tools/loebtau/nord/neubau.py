"""Häuser im Norden von Löbtau, die in den Kartendaten ganz fehlen, und Schuppen, die es nicht mehr gibt.

  neubau.py suchen <osm.json> <dom-ordner> <karte/tiles> <ausgabe.json>
  neubau.py bauen  <ausgabe.json> <dom-ordner> <karte/tiles>

Das LoD2 kennt etliche Neubauten nicht einmal als Klotz, deshalb findet tools/dom_blocks.py sie nicht. Der Grundriss kommt aus
OpenStreetMap, Höhe, Staffelgeschoss und Dachform aus dem Oberflächenmodell DOM1. Wo die Karte ein Haus führt, das DOM1 aber leeren
Boden zeigt, entfällt das alte Teil. Ergebnis: godot/assets/models/loebtau/nord/haeuser_<kachel>.json mit "weg", "teile" und "baeume"
(Stämme, die im neuen Haus stünden, in Dezimetern), gelesen von scripts/loebtau_nord.gd.

ANGABEN: Aussehen je Haus. Was nicht belegt ist, steht dort als Annahme.
Läuft mit einem Python, das numpy, scipy und shapely hat. Quellen: OpenStreetMap-Mitwirkende (ODbL); GeoSN, DOM1, dl-de/by-2.0.
"""
import base64
import json
import math
import os
import sys
import zlib

import numpy as np
from shapely import contains_xy
from shapely.geometry import Polygon
from shapely.ops import unary_union

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HIER)))
import dom_blocks as db  # noqa: E402
import lod2_parts as lp  # noqa: E402

GODOT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HIER))), "godot", "assets", "models")
FELD = (-3360, 90, -1960, 900)          # Prüfgebiet x0, z0, x1, z1
KACHELN = ("408_5654", "408_5656", "406_5654", "406_5656")
LEER = 0.9                              # m über Gelände: darunter steht dort nichts
VOLL = 0.45                             # höchstens so viel des Grundrisses darf schon bebaut sein, sonst fehlt das Haus nicht

# Aussehen je OSM-Weg. wall/roof als Farbe, style und era wie in building_fix.gd. "annahme" nennt, was nicht belegt ist.
ANGABEN = json.load(open(os.path.join(HIER, "angaben.json"), encoding="utf-8")) if os.path.exists(os.path.join(HIER, "angaben.json")) else {}


def nach_spiel(lat, lon):
    """Geographische Koordinaten (ETRS89) nach Spielkoordinaten, Reihen von Krüger"""
    a, f, k0 = 6378137.0, 1 / 298.257222101, 0.9996
    n = f / (2 - f)
    m = a / (1 + n) * (1 + n * n / 4 + n ** 4 / 64)
    al = (n / 2 - 2 * n * n / 3 + 5 * n ** 3 / 16, 13 * n * n / 48 - 3 * n ** 3 / 5, 61 * n ** 3 / 240)
    p, d, s = math.radians(lat), math.radians(lon - 15), 2 * math.sqrt(n) / (1 + n)
    t = math.sinh(math.atanh(math.sin(p)) - s * math.atanh(s * math.sin(p)))
    xi, et = math.atan2(t, math.cos(d)), math.atanh(math.sin(d) / math.sqrt(1 + t * t))
    e = 5e5 + k0 * m * (et + sum(al[j] * math.cos(2 * (j + 1) * xi) * math.sinh(2 * (j + 1) * et) for j in range(3)))
    q = k0 * m * (xi + sum(al[j] * math.sin(2 * (j + 1) * xi) * math.cosh(2 * (j + 1) * et) for j in range(3)))
    return e - lp.ORIGIN_E, lp.ORIGIN_N - q


class Hoehen:
    """DOM1 (gepackt, Dezimeter über NHN) und Gelände der Karte als ein Raster über dem Prüfgebiet"""

    def __init__(self, dom, tiles):
        x0, z0, x1, z1 = FELD
        self.d = np.full((z1 - z0, x1 - x0), np.nan, np.float32)
        self.t = self.d.copy()
        for k in KACHELN:
            e, n = map(int, k.split("_"))
            hx, hz = e * 1000 - 411000, 5656200 - (n + 2) * 1000
            r0, r1, c0, c1 = max(z0, hz), min(z1, hz + 2000), max(x0, hx), min(x1, hx + 2000)
            if r1 <= r0 or c1 <= c0:
                continue
            a = np.frombuffer(zlib.decompress(open(os.path.join(dom, k), "rb").read()), "<i2").reshape(2000, 2000)
            a = np.cumsum(a, 1, dtype=np.int16).astype(np.float32) * 0.1 - lp.BASE_HEIGHT
            g = np.fromfile(os.path.join(tiles, k, "terrain.f32"), "<f4").reshape(2000, 2000)
            for ziel, q in ((self.d, a), (self.t, g)):
                ziel[r0 - z0:r1 - z0, c0 - x0:c1 - x0] = q[r0 - hz:r1 - hz, c0 - hx:c1 - hx]
        self.cx, self.cz = np.meshgrid(x0 + np.arange(x1 - x0) + 0.5, z0 + np.arange(z1 - z0) + 0.5)

    def fenster(self, p, rand=0):
        x0, z0, x1, z1 = p.bounds
        a = [max(0, int(z0 - FELD[1]) - rand), int(z1 - FELD[1]) + 2 + rand, max(0, int(x0 - FELD[0]) - rand), int(x1 - FELD[0]) + 2 + rand]
        return slice(a[0], a[1]), slice(a[2], a[3])

    def ueber_grund(self, p):
        s = self.fenster(p)
        m = contains_xy(p, self.cx[s].ravel(), self.cz[s].ravel()).reshape(self.cx[s].shape)
        return (self.d[s] - self.t[s])[m]

    def ausschnitt(self, p):
        """Ausschnitt des DOM1, wie ihn dom_blocks.regions erwartet (Dezimeter über Spielnull)"""
        s = self.fenster(p, 6)
        q = np.nan_to_num(self.d[s] * 10.0).round().astype("<i2")
        return [FELD[0] + s[1].start, FELD[1] + s[0].start, q.shape[1], q.shape[0], base64.b64encode(zlib.compress(q.tobytes())).decode()]


def karte(tiles, key):
    """Gebäudeteile der Kachel wie im Spiel nach FacadeParts.apply, je Teil mit Herkunft"""
    out = json.load(open(os.path.join(tiles, key, "city.json"), encoding="utf-8"))["buildings"]
    for art in ("lod2_parts", "dom_blocks"):
        f = os.path.join(GODOT, "facade", art, key + ".json")
        if os.path.exists(f):
            d = json.load(open(f, encoding="utf-8"))
            weg = set(d.get("weg", []))
            out = [b for b in out if b["id"] not in weg] + d.get("teile", [])
    for b in out:
        b["_bb"] = lp.box(b["rings"][0])
    return out


def im_feld(x, z):
    return FELD[0] < x < FELD[2] and FELD[1] < z < FELD[3]


def suchen(osm, dom, tiles, aus):
    h = Hoehen(dom, tiles)
    teile = [b for k in KACHELN for b in karte(tiles, k) if im_feld(*b["pos"])]
    da = unary_union([db.footprint(b) for b in teile])
    neu, weg = [], []
    for e in json.load(open(osm, encoding="utf-8"))["elements"]:
        t = e.get("tags", {})
        if "building" not in t:
            continue
        ringe = [e["geometry"]] if e.get("geometry") else [m["geometry"] for m in e.get("members", []) if m.get("role") == "outer" and m.get("geometry")]
        innen = [m["geometry"] for m in e.get("members", []) if m.get("role") == "inner" and m.get("geometry")]
        for r in ringe:
            r = [nach_spiel(q["lat"], q["lon"]) for q in r if q]
            if len(r) < 4 or not all(im_feld(*q) for q in r):
                continue
            p = Polygon(r).buffer(0)
            p = p.difference(unary_union([Polygon([nach_spiel(q["lat"], q["lon"]) for q in i]).buffer(0) for i in innen])) if innen else p
            if p.area < 30 or p.intersection(da).area > VOLL * p.area:
                continue
            u = h.ueber_grund(p)
            if u.size == 0 or np.nanmedian(u) < 2.2:
                continue
            neu.append({"osm": e["id"], "str": t.get("addr:street", ""), "nr": t.get("addr:housenumber", ""), "art": t["building"], "geschosse": t.get("building:levels", ""),
                        "name": t.get("name", ""), "m2": round(p.area), "hoch": round(float(np.nanpercentile(u, 90)), 1), "gedeckt": round(p.intersection(da).area / p.area, 2),
                        "ringe": [[[round(x, 2), round(z, 2)] for x, z in q.coords[:-1]] for g in db.polys(p) for q in [g.exterior, *g.interiors]]})
    for b in teile:
        if b.get("stacked") or b.get("elev") or b["eave"] < 1.8:
            continue
        p = db.footprint(b)
        if p.area < 18:
            continue
        u = h.ueber_grund(p)
        if u.size and np.nanmedian(u) < LEER:
            weg.append([b["id"], round(float(np.nanmedian(u)), 1), b["eave"], round(p.area), b["pos"]])
    json.dump({"neu": neu, "weg": weg}, open(aus, "w"), ensure_ascii=False, indent=1)
    print(len(neu), "fehlende Häuser,", len(weg), "Teile ohne Haus")


def schraeggeschoss(foot, v):
    """Körper mit ringsum schrägem Dachgeschoss und Flachdach, dahinter ein niedrigerer Streifen mit Terrassen.
    v: laenge des Körpers vom Nordende, traufe, kante, innen (Rücksprung), streifen (Höhe dahinter), dach und wand der Attika"""
    q = [np.array(c) for c in foot.minimum_rotated_rectangle.exterior.coords[:4]]
    if math.dist(q[0], q[1]) < math.dist(q[1], q[2]):
        q = q[1:] + q[:1]
    if q[0][1] > q[1][1]:                     # von Nord nach Süd
        q = q[2:] + q[:2]
    a, u, w = q[0], (q[1] - q[0]) / math.dist(q[0], q[1]), (q[3] - q[0]) / math.dist(q[0], q[3])
    lang, breit = math.dist(q[0], q[1]), math.dist(q[0], q[3])
    feld = lambda x0, x1, y0, y1: [[[round(float(c), 2) for c in a + u * x + w * y] for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]]
    i = v["innen"]
    return [{"h": v["kante"], "traufe": v["traufe"], "first": v["kante"], "schraege": i, "fest": [], "auf": -1, "ringe": feld(0, v["laenge"], 0, breit)},
            {"h": v["streifen"], "auf": -1, "ringe": feld(v["laenge"], lang, 0, breit)},
            {"h": v["kante"] + 0.3, "auf": 0, "ringe": feld(i, v["laenge"] - i, i, breit - i), "wall": v["attika"], "roof": v["dach"]}]


def bauen(quelle, dom, tiles):
    h, m, d = Hoehen(dom, tiles), lp.Map(tiles), json.load(open(quelle, encoding="utf-8"))
    alle = {k: karte(tiles, k) for k in KACHELN}
    fertig = {k: {"weg": [], "teile": [], "baeume": []} for k in KACHELN}
    for pid, *_ in d["weg"]:
        for k in KACHELN:
            if any(b["id"] == pid for b in alle[k]):
                fertig[k]["weg"].append(pid)
    grund = {}
    for e in d["neu"]:
        a = ANGABEN.get(str(e["osm"]))
        if a is None:
            print("ohne Angaben:", e["osm"], e["str"], e["nr"], e["m2"], "m²")
            continue
        foot = Polygon(e["ringe"][0], e["ringe"][1:]).buffer(0)
        key = lp.tile_of(foot.centroid.x + lp.ORIGIN_E, lp.ORIGIN_N - foot.centroid.y)
        s = h.fenster(foot)
        ref = float(np.nanmedian(h.t[s][contains_xy(foot, h.cx[s].ravel(), h.cz[s].ravel()).reshape(h.cx[s].shape)]))
        reg, _ = db.regions(foot, [h.ausschnitt(foot)], ref)
        gid = "DESNATosm%d" % e["osm"]
        haus = {"ref": ref, "teile": [{**{k: v for k, v in r.items() if k != "poly"}, "ringe": [[[round(x, 2), round(z, 2)] for x, z in q.coords[:-1]] for q in [r["poly"].exterior, *r["poly"].interiors]]} for r in reg]}
        if a.get("schraeg"):
            haus["teile"] = schraeggeschoss(foot, a["schraeg"])
        # Vorgänger, die zum größeren Teil im neuen Haus stecken. Bei Kleinbauten bis 60 m² genügt ein Achtel: Garagen und Anbauten,
        # die ein Neubau anschneidet, hat er ersetzt
        for b in alle[key]:
            p = db.footprint(b)
            if p.area > 0 and p.intersection(foot).area > (0.125 if p.area < 60.0 else 0.5) * p.area and b["id"] not in fertig[key]["weg"]:
                fertig[key]["weg"].append(b["id"])
        weg = set(fertig[key]["weg"])
        nah = [b for b in alle[key] if b["id"] not in weg and lp.cut(b["_bb"], lp.grown(lp.box(e["ringe"][0]), 40.0))]
        n = 0
        for i, t in enumerate(haus["teile"]):
            p = db.as_part(f"{gid}_{i}", haus, t, haus["teile"][t["auf"]] if t["auf"] >= 0 else None)
            b, grund_ = lp.build(m, p, [], nah)
            if b is None:
                print("ausgelassen:", p["id"], grund_)
                continue
            b.update(gid=gid, hn=e["nr"], name="", dk=None, kind=a.get("kind", "apartments"), style=a["style"], era=a["era"], yr=a.get("yr", 2016), wall="#" + a["wall"], levels=max(1, round(b["eave"] / 3.1)))
            farbe = {**a, **{k: t[k] for k in ("wall", "roof") if k in t}}
            b["wall"] = "#" + farbe["wall"]
            if farbe.get("roof"):
                b["roof_col"] = "#" + farbe["roof"]
            b.pop("_bb", None)
            fertig[key]["teile"].append(b)
            n += 1
        grund.setdefault(key, []).append(foot.buffer(1.0))
        print(e["str"], e["nr"] or e["name"], key, n, "Teile", [(t["h"], round(Polygon(t["ringe"][0]).area)) for t in haus["teile"]])
    ziel = os.path.join(GODOT, "loebtau", "nord")
    os.makedirs(ziel, exist_ok=True)
    for k, v in fertig.items():
        if not v["weg"] and not v["teile"]:
            continue
        flaeche = unary_union(grund.get(k, []))
        if not flaeche.is_empty:
            for t in json.load(open(os.path.join(tiles, k, "city.json"), encoding="utf-8"))["trees"]:
                if contains_xy(flaeche, t[0], t[1]):
                    v["baeume"] += [math.floor(t[0] * 10 + 0.5), math.floor(t[1] * 10 + 0.5)]
        json.dump(v, open(os.path.join(ziel, f"haeuser_{k}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print(k, len(v["weg"]), "weg,", len(v["teile"]), "neue Teile,", len(v["baeume"]) // 2, "Bäume")


if __name__ == "__main__":
    {"suchen": suchen, "bauen": bauen}[sys.argv[1]](*sys.argv[2:])
