"""Löbtau Süd: fehlende Neubauten, abgerissene Häuser und Dachfarben für scripts/loebtau_sued.gd.

  neubau.py <osm.json> <dom-ordner> <karte/tiles> <facade-ordner> <ausgabeordner>

osm.json: Gebäudeumrisse aus OpenStreetMap in Spielkoordinaten. dom-ordner: DOM1 je Kachel als Differenzen in Dezimetern (zlib).
Den Umriss liefert OSM, Höhe und Dachform kommen mit den Funktionen aus tools/dom_blocks.py aus dem DOM1. Ergebnis je Kachel:
"weg" (Kennungen abgerissener Häuser), "teile" (Neubauten im Kartenformat), "dach" (Kennung -> Farbe), "umbau" (Kennung -> neue Teile eines
vorhandenen Hauses), "tank_weg" (überzählige Tankstellendächer). Bäume und Fahrzeuge im Grundriss der Neubauten entfernt das Spielskript.
Quellen: © GeoSN, DOM1 (30.11.2024), Datenlizenz Deutschland Namensnennung 2.0; © OpenStreetMap-Mitwirkende, ODbL.
"""
import base64
import json
import math
import os
import sys
import zlib

import numpy as np
from shapely import constrained_delaunay_triangles
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import dom_blocks as db  # noqa: E402
import lod2_parts as lp  # noqa: E402

# Stadthaus Reisewitz, Reisewitzer 19, Gröbelstraße 4, Cortile Bianco und Kesselsdorfer 15 liefert tools/loebtau/nord/neubau.py.
# OSM-Weg: Angaben für das Haus. Geschosse und Dachform laut OSM oder DOM1. Wandfarben sind Annahmen, solange kein Foto vorliegt.
NEU = {
    1575045074: {"wall": "#dcd6ca", "levels": 6},
    1575045075: {"wall": "#d8d9d6", "levels": 6},
    1213792467: {"wall": "#ddd4c0", "levels": 4, "hn": "61"},
    1117570534: {"wall": "#e0d8c8", "levels": 4, "hn": "12"},
    # Doppelhaus Dölzschener Straße 62 und 64, in OpenStreetMap zu klein gezeichnet: Umriss aus dem Luftbild (dort noch Rohbau), Dach aus dem DOM1
    "doe62": {"wall": "#e6e3dc", "levels": 2, "hn": "62", "p": [(-2295.3, 2197.0), (-2281.8, 2195.6), (-2280.5, 2209.9), (-2293.1, 2211.4)]},
    543915123: {"wall": "#e4e3dd", "levels": 1, "hn": "48", "gewerbe": True, "eben": 4.2},     # zu klein für die Zerlegung
    1211227403: {"wall": "#d8d6cf", "levels": 1, "gewerbe": True, "dach": "#8a3230"},          # Halle mit rotem Blechdach, Ebertplatz 7
    1460799814: {"wall": "#d6d2c6", "levels": 1, "gewerbe": True, "eben": 3.9},                # Flachbau unter Bäumen. ANNAHME: Wandfarbe
    # weißer Anbau Tharandter Straße 48, in OpenStreetMap nicht einzeln gezeichnet: Umriss aus dem Luftbild
    "th48": {"wall": "#e4e3dd", "levels": 1, "hn": "48", "gewerbe": True, "p": [(-1861.0, 1548.3), (-1841.3, 1547.1), (-1840.3, 1557.6), (-1860.3, 1559.7)]},
}
# Umrisse eigener Modelle auf freiem Grund (knoten.py): Was die Karte dort an Bäumen und Möbeln führt, entfällt. Wohnblock Löbtauer Straße, OSM 1575045073
PLATZ = {"408_5654": [{"rings": [[[-1827.1, 677.1], [-1785.7, 625.6], [-1788.1, 594.1], [-1810.2, 596.7], [-1807.8, 618.4], [-1829.5, 646.7], [-1852.8, 625.5], [-1866.0, 639.1]]]}]}
# Tankstellendächer, die tools/fuel.py aus dem OSM-Umriss des Verkaufsgebäudes zusätzlich angelegt hat: [x, z]
TANK_WEG = {"408_5654": [[-1863.7, 1601.63]]}
# Vorhandene Häuser, deren Baukörper falsch ist: neu aus dem DOM1. "form" gibt Traufe, First und Breite der Schräge vor (m über Gelände), sonst entscheidet
# die Zerlegung. "eben": flaches Dach in dieser Höhe, wo Bäume das DOM1 verdecken.
UMBAU = {
    "DESNATPU1000C10B": {"style": 0, "era": 12},                                              # Winkelbau auf dem Sockel, Kesselsdorfer Ecke Reisewitzer Straße. ANNAHME: Bauzeit
    "DESNATP1cN0000YT": {"style": 5, "era": 15, "wall": "#d9d8d2"},                           # Sachsengarage: Flachdachhalle, 7 m
    "DESNATPU1000GYHF": {"form": (15.7, 20.7, 6.5), "dach": "#8f4a35"},                       # Schillingstraße 2: Schrägdach mit roten Ziegeln
    "DESNATPU1000JeSs": {"form": (14.9, 17.6, 2.6), "dach": "#8f4a35"},                       # Bienertstraße 2: rote Schrägen um ein flaches Mittelstück
    # Eckhäuser Waldheimer und Frankenbergstraße: Das LoD2 lässt die Mansarde weg. Traufe hier an ihrer Oberkante, die Schräge schneidet das Spiel nach der
    # Vorgabe "mansarde" (aussehen.py) darunter ein. Maße aus dem DOM1: Knick 0,9 m hinter der Wand, darüber 0,63 m Anstieg je Meter
    "DESNATPU1000HDPp": {"form": (14.97, 17.7, 5.6), "dach": "#4e4c4c"},                      # Waldheimer Straße 12
    "DESNATPU1000GRYX": {"form": (15.03, 17.5, 5.4), "dach": "#4b4e53"},                      # Frankenbergstraße 16
    "DESNATPU1000FvFT": {"form": (14.6, 17.2, 5.6), "dach": "#4b4e53"},                       # Frankenbergstraße 20: Hauptgesims 12,4 m statt 11,5 m
    "DESNATPU1000Ew0x": {"eben": 2.1},                                                        # Tharandter Straße 126, Nebenbau, war 4 m zu hoch
    # Höhen, die gegen das DOM1 mehr als 1,6 m danebenlagen
    "DESNATPU1000Cxqe": {"dach": "#a9a18f"},                                                  # Kindergarten: zweigeschossig, die Karte führt 4,3 m
    "DESNATPU1000I4MI": {"dach": "#6d6248"},                                                  # Kindergarten Bünaustraße: Gründach in 6,4 m statt 8,8 m
    "DESNATP1cN0000j8": {"eben": 18.8, "dach": "#a39f95"},                                    # Wohnhaus Columbusstraße, ein Geschoss höher
    "DESNATP1cN0000Ze": {"dach": "#c9c6bd"},                                                  # Döhlener Straße: 15,3 m statt 19,5 m
    "DESNATP1cN0000hM": {"dach": "#b5553c"},                                                  # Remisen Altlöbtau: Satteldächer mit roten Ziegeln
    "DESNATPU1000C34t": {"dach": "#8f8a7e"},                                                  # Schulturnhalle in Plauen: niedriger Umgang, darüber die Halle
    "DESNATPU1000C417": {"eben": 2.2},
    # Fabrik an der Weißeritz, Tharandter Straße: Hallen und Scheddächer, die Karte führt sie 3 bis 6 m zu hoch als glatte Klötze
    **{f"DESNATPU1000{q}": {"dach": f} for q, f in (("JZOS", "#6f7270"), ("Cw4G", "#74797a"), ("CepP", "#777a76"), ("Gy14", "#8a8d8c"), ("Dmvd", "#6c6e6c"), ("Egu2", "#777a76"), ("EqQ2", "#777a76"),
                                                    ("JMEn", "#5f6163"), ("EhGY", "#5f5d5a"))},
    "DESNATPU1000D9kw": {"eben": 2.5},                                                        # Garagenreihe unter Bäumen
    # Eckhäuser mit einem Geschoss mehr an der Ecke. Die Vermessung führt nur eine Traufe für das ganze Haus, Foto und DOM1 zeigen zwei. "teile": je Teil der
    # Ausschnitt des Umrisses ("feld", ohne Angabe der Rest) und die Form. Geschosse und Mansarde je Teil nennt aussehen.py (TEIL, Kennung _970 und folgende)
    "DESNATPU1000JDQr": {"dach": "#4b4e53", "teile": [                                        # Reisewitzer Straße 63: Ecke viergeschossig, daneben drei und Mansarde
        {"feld": [(-2002, 1484.66), (-1983.64, 1483.56), (-1980.0, 1483.0), (-1980.0, 1500), (-2002, 1500)], "form": (14.45, 17.4, 4.5)},
        {"feld": [(-2002, 1470), (-1983.0, 1470), (-1983.64, 1483.56), (-2002, 1484.66)], "form": (14.45, 17.4, 4.5)},
        {"form": (14.45, 17.4, 4.5)}]},
    "DESNATPU1000DmZz": {"dach": "#3f4247", "teile": [                                        # Tharandter Straße 77: viertes Geschoss unter Schweifgiebel und Eckturm
        {"feld": [(-2024.0, 2088.0), (-2016.4, 2089.15), (-2017.2, 2094.4), (-2019.6, 2098.6), (-2024.0, 2098.6)], "form": (16.7, 19.6, 4.6)},
        {"form": (13.63, 21.0, 5.6)}]},
    "DESNATPU1000BlHt": {"dach": "#54565c", "teile": [                                        # Bonhoefferplatz 13: Flügel an der Clara-Zetkin-Straße mit Mansarde
        {"feld": [(-2042.9, 1343.045), (-2030.0, 1343.045), (-2030.0, 1353), (-2042.9, 1353)], "form": (15.1, 17.4, 4.5)},
        {"form": (15.8, 18.2, 4.5)}]},
    "DESNATPU1000GNrn": {"dach": "#54565c", "teile": [                                        # Bonhoefferplatz 24: Flügel nach Süden mit Mansarde
        {"feld": [(-2056.3, 1178.0), (-2040.0, 1178.0), (-2044.87, 1191.515), (-2055.73, 1191.515), (-2055.73, 1183.58)], "form": (14.3, 17.3, 4.5)},
        {"form": (14.8, 18.1, 5.8)}]},
    "DESNATPU1000HbjU": {"dach": "#775141", "teile": [                                        # Schillingstraße 7: viertes Geschoss an der gekappten Ecke, sonst Mansarde
        {"feld": [(-2048, 860), (-2037.43, 860), (-2037.1, 870.6), (-2048, 871.6)], "form": (14.0, 16.7, 4.5)},
        {"form": (14.0, 16.7, 4.5)}]},
    "DESNATPU1000HkHb": {"dach": "#8f4a35", "teile": [                                        # Tharandter Straße 67: niedriges Obergeschoss an der Ecke, sonst Gauben
        {"feld": [(-1998.4, 1964.0), (-1997.6, 1970.0), (-2000.7, 1973.2), (-2007.0, 1972.3), (-2007.0, 1964.0)], "form": (15.0, 17.5, 3.6)},
        {"form": (12.78, 17.5, 3.0)}]},
    "DESNATPU1000FCdc": {"dach": "#4b4e53", "teile": [                                        # Tharandter Straße 44: Attika über dem Mittelrisalit, sonst Mansarde
        {"feld": [(-1806.2, 1447.3), (-1799.0, 1448.1), (-1799.0, 1454.8), (-1807.4, 1453.8)], "form": (15.1, 16.9, 4.5)},
        {"form": (14.9, 16.9, 4.5)}]},
}
# Dachaufbauten, die in der Vermessung fehlen: Kennung -> (Umriss aus dem DOM1, Höhe des Dachs darunter, Höhe des Aufbaus)
AUFBAU = {}
WEG = ["DESNATPU1000GWPE", "DESNATPU1000JaI1", "DESNATPU1000Bz3X", "DESNATPU1000Aztz", "DESNATPU1000JNyr", "DESNATPU1000Cz8f",
       "DESNATPU1000ClbV", "DESNATPU1000BHAz", "DESNATPU1000EhW6", "DESNATPU1000DYaU", "DESNATP16f00004a", "DESNATPU1000I1FG",
       "DESNATPU1000Btp5",
       "DESNATPU1000GyWy", "DESNATPU1000GwOA", "DESNATPU1000Guok",                               # im DOM1 vom 30.11.2024 und im Luftbild vom 13.03.2026 fort
       "DESNATPU1000D7Fp", "DESNATPU1000Iccg", "DESNATPU1000DeQ5",            # Turnhalle Bünaustraße mit Anbauten: eigenes Modell (bauten.py)
       "DESNATPU1000I7XB",                                                    # Sporthalle der 35. Oberschule: eigenes Modell (bauten.py)
       "DESNATPU1000Bpbv", "DESNATP1cN0000h2", "DESNATP1cN0000h6",             # 35. Grundschule, Bünaustraße 12, mit Turm und Anbau: eigene Modelle (schule12.py)
       "DESNATPU1000HmkX", "DESNATPU1000DXE7", "DESNATP16f0000EU",            # Kesselsdorfer Straße 1, 2 bis 6 und 8: eigene Modelle (knoten.py)
       "DESNATPU1000HEvu", "DESNATPU1000ISIU", "DESNATP1cN0000Y5", "DESNATPU1000I7GB", "DESNATPU1000HcvS", "DESNATP1cN0000Ye",
       "DESNATPU1000HQxP", "DESNATPU1000Efpi", "DESNATPU1000Fs7o", "DESNATPU1000D9LW"]            # Reisewitzer Straße 78, 80 mit Halle, 72, 68 und 5, Tharandter Straße 74 und 13 (haeuser22.py)
# Graues Dach laut Luftbild, das die stadtweite Messung (tools/dachfarben.gd) nicht erfasst: sein Braun stammt nicht aus der Zufallsfarbe der Karte
DACH = {"DESNATPU1000Je7R": "#54575b"}
GRAU = ["#54575b", "#5c5f62", "#4c4f54", "#626466"]     # Schiefer und graue Ziegel, Sättigung unter der Ziegelschwelle


def surface(folder, g):
    """Ausschnitte des DOM1 über allen berührten Kacheln im Format von dom_blocks.regions"""
    x0, z0, x1, z1 = (int(math.floor(v)) for v in g.buffer(6).bounds)
    out = []
    for key in sorted({lp.tile_of(x + lp.ORIGIN_E, lp.ORIGIN_N - z) for x in (x0, x1) for z in (z0, z1)}):
        e, n = (int(v) for v in key.split("_"))
        kx, kz = e * 1000 - 411000, 5656200 - (n + 2) * 1000
        a = np.cumsum(np.frombuffer(zlib.decompress(open(os.path.join(folder, key), "rb").read()), "<i2").reshape(2000, 2000), 1, dtype=np.int16)
        c0, c1, r0, r1 = max(x0 - kx, 0), min(x1 - kx, 2000), max(z0 - kz, 0), min(z1 - kz, 2000)
        if c1 > c0 and r1 > r0:
            cut = np.round(a[r0:r1, c0:c1] - lp.BASE_HEIGHT * 10).astype("<i2")
            out.append([kx + c0, kz + r0, c1 - c0, r1 - r0, base64.b64encode(zlib.compress(cut.tobytes())).decode()])
    return out


def from_dom(g, dom, ref):
    """Umriss aus dem DOM1, wo der gezeichnete nur ungefähr stimmt: alles über 2,5 m in Reichweite, Kanten begradigt"""
    cells = []
    near = g.buffer(9)
    for px, pz, pw, ph, raw in dom:
        a = np.frombuffer(zlib.decompress(base64.b64decode(raw)), "<i2").reshape(ph, pw) * 0.1 - ref
        cells += [box(px + s, pz + r, px + e, pz + r + 1) for r in range(ph) for s, e in db.runs(a[r] > 2.5)]
    body = [p for p in db.polys(db.tidy(unary_union(cells), 1.6).intersection(near)) if p.area > 60 and p.intersection(g).area > 0.5 * p.area]
    dirs = db.headings(g)
    return unary_union([db.square(p, dirs) for p in body]).buffer(0)


def schraeg(g, eave, top, wide, nur=None):
    """Dachflächen über beliebigem Umriss als Dreiecke: Höhe steigt mit dem Abstand vom Rand bis wide, darüber eben. Verträgt Vorsprünge, an denen
    das Einrücken einzelner Kanten (dom_blocks.offset) scheitert. nur = Ausschnitt, die Höhen richten sich weiter nach dem ganzen Umriss"""
    stufen = [i / 4 for i in range(5)]
    ringe = [g.buffer(-wide * s, join_style="mitre", mitre_limit=4) if s else g for s in stufen]
    rand = g.boundary
    hoch = lambda q: eave + (top - eave) * min(rand.distance(Point(q)) / wide, 1.0)      # noqa: E731
    out = []
    for aussen, innen in zip(ringe, ringe[1:] + [Polygon()]):
        band = aussen.difference(innen) if not innen.is_empty else aussen
        for p in db.polys(band if nur is None else band.intersection(nur)):
            for t in constrained_delaunay_triangles(p).geoms:
                if t.area > 1e-4:
                    out.append([[(x, z, hoch((x, z))) for x, z in list(t.exterior.coords)[:3]]])
    return out


def fugen(b, teil, g, form):
    """Giebelwände an den Fugen zwischen den Teilen eines Hauses, von der Traufe bis unter das Dach dieses Teils: schließen die Stufe zum niedrigeren Dach. Daran
    erkennt FacadeVorgaben.mansard auch, dass die Wand dort gerade hochgeht und nicht als Schräge einrückt"""
    rand, (eave, top, wide) = g.boundary, form
    hoch = lambda x, z: b["eave"] + max((top - eave) * min(rand.distance(Point(x, z)) / wide, 1.0), 0.02)      # noqa: E731
    r = teil.exterior if teil.exterior.is_ccw else teil.exterior.reverse()
    for (x0, z0), (x1, z1) in zip(r.coords, r.coords[1:]):
        lang = math.dist((x0, z0), (x1, z1))
        if lang > 0.3 and g.boundary.distance(Point((x0 + x1) / 2, (z0 + z1) / 2)) > 0.15:
            n = ((z1 - z0) / lang, -(x1 - x0) / lang)
            m = max(2, math.ceil(lang / 1.0))
            p = [(x0 + (x1 - x0) * i / m, z0 + (z1 - z0) * i / m) for i in range(m + 1)]
            for (ax, az), (cx, cz) in zip(p, p[1:]):
                for d in ((ax, b["eave"], az, cx, b["eave"], cz, cx, hoch(cx, cz), cz), (ax, b["eave"], az, cx, hoch(cx, cz), cz, ax, hoch(ax, az), az)):
                    b["gables"] += [round(v, 3) for v in (*n, *d)]


def umbau(gid, info, m, folder, facade):
    """Neue Teile für ein vorhandenes Haus. Liefert (Kachel, Teile)"""
    for key in ("408_5654", "408_5652"):
        old = [b for b in m.get(key)["blds"] if b["gid"] == gid]
        if old:
            break
    low = [b for b in old if not b["stacked"] and not b["elev"]]
    g = unary_union([Polygon(b["rings"][0], b["rings"][1:]).buffer(0.02, join_style="mitre") for b in low]).buffer(-0.02, join_style="mitre")
    ref = min(b["ref"] for b in low)
    if "eben" in info:
        reg = [{"h": info["eben"], "fest": [], "auf": -1, "poly": g}]
    elif "form" in info:
        reg = [{"h": info["form"][1], "fest": [], "auf": -1, "poly": g}]
    elif "teile" in info:
        reg, rest = [], g
        for t in info["teile"]:
            p = max(db.polys(rest.intersection(Polygon(t["feld"])) if "feld" in t else rest), key=lambda q: q.area)
            rest = rest.difference(p.buffer(0.01, join_style="mitre"))
            reg.append({"h": t["form"][1], "fest": [], "auf": -1, "poly": p.buffer(0.005, join_style="mitre").simplify(0.02), "form": t["form"]})
        if rest.area > 0.02 * g.area:
            sys.exit(f"{gid}: {rest.area:.1f} m² gehören zu keinem Teil")
    else:
        reg, _ = db.regions(g, surface(folder, g), ref)
    h = {"k": key, "ref": ref}
    bb = lp.grown(g.bounds, 60.0)
    around = [b for b in m.get(key)["blds"] if lp.cut(b["_bb"], bb) and b["gid"] != gid and b["gid"] not in WEG]
    out = []
    for i, r in enumerate(reg):
        t = {**r, "ringe": [[[round(x, 2), round(z, 2)] for x, z in q.coords[:-1]] for q in [r["poly"].exterior, *r["poly"].interiors]]}
        p = db.as_part(f"{gid}_{970 + i}", h, t, None)
        form = r.get("form", info.get("form"))
        if form:
            utm = lambda q: [q[0] + lp.ORIGIN_E, lp.ORIGIN_N - q[1], q[2] + ref + lp.BASE_HEIGHT]      # noqa: E731
            p["roofs"], p["walls"], p["rt"] = [[[utm(q) for q in f[0]]] for f in schraeg(g if "teile" in info else r["poly"], *form, nur=r["poly"] if "teile" in info else None)], [], 3400
        b, why = lp.build(m, p, [dict(o, stacked=False) for o in old], around)
        if b is None:
            print("  ausgelassen", gid, why)
            continue
        b.update({k: v for k, v in info.items() if k in ("style", "era", "wall", "look")}, rinfo=None, levels=max(1, round(b["eave"] / 3.2)))
        if "dach" in info:
            b["roof_col"] = info["dach"]
        if "teile" in info:
            hub = b["ref"] - ref                                                              # gemeinsamer Bezug, sonst springen die Geschosse an der Fuge
            b["roof"][1::3] = [round(v + hub, 2) for v in b["roof"][1::3]]
            b.update(ref=ref, eave=round(b["eave"] + hub, 2), gables=[], hn="" if out else next((o["hn"] for o in low if o["hn"]), ""))
            fugen(b, r["poly"], g, form)
        b.pop("_bb", None)
        out.append(b)
    print(gid, key, "Teile", [(b["eave"], round(max(b["roof"][1::3]), 1)) for b in out])
    return key, out


def belegt(facade, g):
    """Fläche, auf der schon ein ergänztes Haus steht (lod2_parts: Teile jenseits der Kachelgrenze, dom_blocks: Neubauten aus dem DOM1). Die Kartendaten
    allein zeigen dort eine Lücke"""
    return max((Polygon(b["rings"][0]).buffer(0).intersection(g).area for ordner in ("lod2_parts", "dom_blocks") for key in ("408_5652", "408_5654")
                for b in json.load(open(os.path.join(facade, ordner, key + ".json"), encoding="utf-8"))["teile"]), default=0.0)


def main():
    osm, folder, tiles, facade, out = sys.argv[1:6]
    ways = {w["id"]: w for w in json.load(open(osm, encoding="utf-8"))["wege"]}
    m, res = lp.Map(tiles), {}
    for wid, info in NEU.items():
        g = Polygon(info.get("p") or ways[wid]["p"]).buffer(0)
        key = lp.tile_of(g.centroid.x + lp.ORIGIN_E, lp.ORIGIN_N - g.centroid.y)
        ref = round(float(np.median([m.ground(x, z) for x, z in g.exterior.coords])), 2)
        dom = surface(folder, g)
        if info.get("umriss") == "dom":
            g = from_dom(g, dom, ref)
        if belegt(facade, g) > 0.2 * g.area:
            sys.exit(f"{wid}: dort steht schon ein ergänztes Haus")
        reg = [{"h": info["eben"], "fest": [], "auf": -1, "poly": g}] if "eben" in info else db.regions(g, dom, ref)[0]
        gid = f"DESNATosm{wid}" if isinstance(wid, int) else f"DESNATsued{wid}"
        h = {"k": key, "ref": ref, "teile": [{**{k: v for k, v in r.items() if k != "poly"}, "ringe": [[[round(x, 2), round(z, 2)] for x, z in q.coords[:-1]] for q in [r["poly"].exterior, *r["poly"].interiors]]} for r in reg]}
        bb = lp.grown(g.bounds, 60.0)
        around = [b for k in sorted({key, *(lp.tile_of(x + lp.ORIGIN_E, lp.ORIGIN_N - z) for x in bb[::2] for z in bb[1::2])}) for b in (m.get(k) or {"blds": []})["blds"] if lp.cut(b["_bb"], bb) and b["gid"] not in WEG]
        note = []
        for i, t in enumerate(h["teile"]):
            low = h["teile"][t["auf"]] if t["auf"] >= 0 else None
            b, why = lp.build(m, db.as_part(f"{gid}_{i}", h, t, low), [], around)
            if b is None:
                note.append(why)
                continue
            b.update(gid=gid, name="", kind="apartments", hn=info.get("hn", ""), levels=max(1, min(info["levels"], round(b["eave"] / 2.8))))
            b.update(style=0, era=12, yr=2020, wall=info["wall"], dk=None)
            if info.get("gewerbe"):
                b.update(kind="commercial", style=5, era=15, yr=1995)
            if b["rinfo"] is None and max(b["roof"][1::3]) - min(b["roof"][1::3]) > 1.5 or b["rinfo"]:
                b["roof_col"] = GRAU[wid % 4 if isinstance(wid, int) else 0]
            b["roof_col"] = info.get("dach", b["roof_col"])
            b.pop("_bb", None)
            res.setdefault(key, {}).setdefault("teile", []).append(b)
        print(wid, key, "m²", round(g.area), "Teile", [(round(t["h"], 1), t.get("traufe"), t.get("first"), t["auf"]) for t in h["teile"]], note)
    for gid, info in UMBAU.items():
        key, teile = umbau(gid, info, m, folder, facade)
        if teile:
            res.setdefault(key, {}).setdefault("umbau", {})[gid] = teile
    for gid, (ring, unten, oben) in AUFBAU.items():
        key, old = next((k, o) for k in ("408_5654", "408_5652") for o in [[b for b in m.get(k)["blds"] if b["gid"] == gid]] if o)
        haus = max(old, key=lambda b: b["eave"] * Polygon(b["rings"][0]).area)
        t = {"h": oben, "ringe": [[list(p) for p in ring]], "fest": [], "auf": 0}
        b, why = lp.build(m, db.as_part(f"{gid}_970", {"k": key, "ref": haus["ref"]}, t, {"h": unten}), [dict(o, stacked=False) for o in old], [])
        if b is None:
            sys.exit(f"Aufbau {gid}: {why}")
        b.update(gid=gid, rinfo=None, levels=1, stacked=True)
        b.pop("_bb", None)
        res.setdefault(key, {}).setdefault("teile", []).append(b)
        print(gid, key, "Aufbau", b["base"], b["ref"], b["eave"], b["min_h"], b["elev"], b["stacked"], b["style"], b["wall"])
    for gid, farbe in DACH.items():
        key = next(k for k in ("408_5654", "408_5652") if any(b["gid"] == gid for b in m.get(k)["blds"]))
        res.setdefault(key, {}).setdefault("dach", {})[gid] = farbe
    for key in ("408_5652", "408_5654"):
        have = {b["gid"] for b in m.get(key)["blds"]}
        res.setdefault(key, {})["weg"] = [g for g in WEG if g in have]
    miss = set(WEG) - {g for r in res.values() for g in r.get("weg", [])}
    os.makedirs(out, exist_ok=True)
    for key, r in sorted(res.items()):
        r = {"weg": r.get("weg", []), "teile": r.get("teile", []), "dach": r.get("dach", {}), "umbau": r.get("umbau", {}), "tank_weg": TANK_WEG.get(key, []), "platz": PLATZ.get(key, [])}
        json.dump(r, open(os.path.join(out, key + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print(key, "weg", len(r["weg"]), "Teile", len(r["teile"]), "Dachfarben", len(r["dach"]), "Umbau", len(r["umbau"]))
    print("Abrisse ohne Treffer", sorted(miss))


if __name__ == "__main__":
    main()
