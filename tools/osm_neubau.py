"""Häuser, die das Landesmodell gar nicht kennt, und Häuser, die es nicht mehr gibt (nach dom_blocks.py bauen).

  osm_neubau.py <haeuser.jsonl> <dom-ordner> <karte/tiles> <facade-ordner> [--ohne datei ...] [--feld x0,z0,x1,z1 ...] [--modelle skript ...]

LoD2 kennt etliche Neubauten nicht einmal als Klotz, deshalb findet dom_blocks.py sie nicht. Der Grundriss kommt aus OpenStreetMap, Höhe,
Staffelgeschoss und Dachform aus dem Oberflächenmodell DOM1. Ist der Bau jünger als die Befliegung, zählen die Geschosse der Karte. Wo das
Landesmodell ein Haus führt, OSM keins kennt und das DOM1 leeren Boden zeigt, entfällt es. Beides wird in facade/dom_blocks/<kachel>.json
ergänzt ("weg" und "teile"). haeuser.jsonl: je Zeile ein Gebäude mit "i" (Kennung), "t" (Merkmale) und "r" (Umrisse in Spielkoordinaten).
dom-ordner: je Kachel das DOM1 in Dezimetern, zeilenweise als Unterschied zum Vorgänger gepackt.
--feld lässt Gebiete aus, die ein anderes Werkzeug ergänzt, --modelle nennt Einbauskripte, deren Modelle den Platz schon füllen.
Quellen: © OpenStreetMap-Mitwirkende (ODbL 1.0) und © GeoSN, DOM1, Datenlizenz Deutschland Namensnennung 2.0.
"""
import base64
import functools
import json
import math
import os
import re
import sys
import zlib

import numpy as np
from shapely import STRtree, contains_xy
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dom_blocks as db  # noqa: E402
import dom_heights as dh  # noqa: E402
import lod2_parts as lp  # noqa: E402

# Leichte Bauten, Gewächshäuser und Lauben führt das Spiel an anderer Stelle oder gar nicht
LIGHT = {"roof", "carport", "greenhouse", "shed", "hut", "allotment_house", "tent", "container", "ruins", "construction", "bridge", "kiosk", "toilets", "tank", "silo", "storage_tank",
         "stable", "sty", "cowshed", "static_caravan", "cabin", "summer_house", "bungalow", "pavilion", "tower", "bunker", "collapsed", "demolished", "no", "gasometer", "transformer_tower",
         "digester", "grandstand", "stadium", "chimney", "cooling_tower", "water_tower", "ship", "houseboat", "church", "chapel", "cathedral", "monument", "gate", "wall"}
WORK = {"garage", "garages", "industrial", "warehouse", "hangar", "service", "farm_auxiliary", "barn", "commercial", "retail", "supermarket", "parking", "depot", "manufacture", "sports_hall", "sports_centre", "hall", "riding_hall"}
WALLS = ("#e6e2d8", "#dad5c9", "#cdc8bc", "#e0d8c6")
FULL = 0.45          # höchstens so viel des Grundrisses darf schon bebaut sein, sonst fehlt das Haus nicht
SIZE = 45.0          # kleinster Grundriss in m²
STOREY = 3.1
FLIGHT = 2024        # Befliegung des DOM1


def game_parts(tiles, facade, key):
    """Gebäudeteile der Kachel wie im Spiel nach FacadeParts.apply"""
    out = dh.load(f"{tiles}/{key}/city.json").get("buildings", [])
    out = out + dh.load(f"{facade}/lod2_parts/{key}.json").get("teile", [])
    d = dh.load(f"{facade}/dom_blocks/{key}.json")
    gone = set(d.get("weg", []))
    out = [b for b in out if b["id"] not in gone] + d.get("teile", [])
    for b in out:
        b["_bb"] = lp.box(b["rings"][0])
    return out


class Heights:
    """DOM1 und Gelände einer Kachel"""

    def __init__(self, dom, tiles, key):
        self.x, self.z = dh.corner(key)
        a = np.frombuffer(zlib.decompress(open(f"{dom}/{key}", "rb").read()), "<i2").reshape(2000, 2000)
        self.d = np.cumsum(a, 1, dtype=np.int16).astype(np.float32) * 0.1 - lp.BASE_HEIGHT
        self.t = np.fromfile(f"{tiles}/{key}/terrain.f32", "<f4").reshape(2000, 2000)

    def window(self, p, rim=0):
        x0, z0, x1, z1 = p.bounds
        n, w = self.d.shape
        return (slice(max(0, int(z0 - self.z) - rim), min(n, int(z1 - self.z) + 2 + rim)), slice(max(0, int(x0 - self.x) - rim), min(w, int(x1 - self.x) + 2 + rim)))

    def over(self, p):
        """(Höhe über Grund, Gelände, Anteil ebener Felder) im Umriss"""
        s = self.window(p, 1)
        cz, cx = np.mgrid[s[0], s[1]]
        m = contains_xy(p, cx.ravel() + self.x + 0.5, cz.ravel() + self.z + 0.5).reshape(cx.shape)
        d = self.d[s]
        lap = np.full(d.shape, 9.0, np.float32)
        lap[1:-1, 1:-1] = np.abs(4 * d[1:-1, 1:-1] - d[:-2, 1:-1] - d[2:, 1:-1] - d[1:-1, :-2] - d[1:-1, 2:])
        return (d - self.t[s])[m], self.t[s][m], float((lap[m] < 1.2).mean()) if m.any() else 0.0

    def cutout(self, p):
        s = self.window(p, 6)
        q = np.clip(np.nan_to_num(self.d[s] * 10.0).round(), -9999, 9999).astype("<i2")
        return [self.x + s[1].start, self.z + s[0].start, q.shape[1], q.shape[0], base64.b64encode(zlib.compress(q.tobytes())).decode()]


def number(v):
    m = re.match(r"\s*(\d+(?:[.,]\d+)?)", str(v or ""))
    return float(m[1].replace(",", ".")) if m else 0.0


def taken(scripts):
    """Grundrisse eigener Modelle: Rasterfelder aus lod2_parts, ohne lesbares Modell ein Kreis um die Einbaustelle"""
    cells, spots = set(), []
    for f in scripts:
        n = 0
        for e in lp.entries(f):
            n += 1
            if e["path"]:
                cells |= lp.footprint(e)
            else:
                spots.append(Point(e["x"], e["z"]).buffer(35))
        if not n:
            spots += [Point(float(a), float(b)).buffer(35) for a, b in re.findall(r'"ort": Vector3\((-?[\d.]+), -?[\d.]+, (-?[\d.]+)\)', open(f, encoding="utf-8").read())]
    return cells, unary_union(spots)


def looks(t, kind, h, m2, gid):
    """Bauform nach Nutzung: Was das Landesmodell nicht kennt, ist fast immer nach 2015 gebaut. Farbe und Baujahr der Karte gehen vor"""
    b = form(kind, h, m2, gid)
    y = int(number(t.get("start_date")))
    if 1500 < y < 1991:
        b["era"] = next(e for end, e in ((1770, 1), (1845, 2), (1872, 3), (1898, 4), (1919, 7), (1934, 8), (1946, 9), (1963, 10), (1991, 11)) if y < end)
        b["style"] = 0 if b["style"] == 4 else b["style"]
    if re.fullmatch(r"#[0-9a-fA-F]{6}", t.get("building:colour", "")):
        b.update(wall=t["building:colour"].lower(), wall_osm=True)
    return b


def form(kind, h, m2, gid):
    if h > 24.0 and h > 3.0 * math.sqrt(m2):
        return {"style": 5, "era": 15}          # Silo oder Turm, kein Wohnhaus
    if kind in WORK and not (kind in ("commercial", "retail") and h > 9.0) or kind == "yes" and (m2 > 600 and h < 8.0 or h < 3.4):
        return {"style": 5, "era": 15}
    if kind in ("office", "commercial", "retail"):
        return {"style": 4, "era": 12}
    return {"style": 0, "era": 12, "wall": WALLS[int(lp.rand(gid + "w") * len(WALLS)) % len(WALLS)]}


def fits(h, b, foot):
    """Steht das vorhandene Haus in der gemessenen Höhe da? Dann ist nur der Umriss in OpenStreetMap größer gezeichnet"""
    u, _, _ = h.over(foot)
    if not u.size:
        return True
    top = max([b["eave"], *b.get("roof", [])[1::3]])
    return b["eave"] - 2.0 < float(np.median(u)) < top + 2.0


def cranes(h, reg, late):
    """Baustellen und Baumkronen: Was uneben weit über den Hauptbau ragt, gehört nicht zum Haus und geht im Nachbarn mit der längsten gemeinsamen
    Kante auf. late = erst nach der Befliegung fertig: Dann zeigt das DOM1 den Rohbau, und jede unebene Fläche ist Gerüst oder Kran"""
    if len(reg) < 2:
        return reg
    first = max(range(len(reg)), key=lambda n: reg[n]["poly"].area)
    main = reg[first]
    even = [h.over(r["poly"])[2] for r in reg]
    bad = {i for i, r in enumerate(reg) if r is not main and (late and even[i] < 0.45 or even[i] < 0.35 and r["h"] > main["h"] + 5.0)}
    into = {}
    for i in sorted(bad, key=lambda n: reg[n]["poly"].area):
        p = reg[i]["poly"]
        near = max((n for n in range(len(reg)) if n not in bad), key=lambda n: reg[n]["poly"].buffer(0.1).intersection(p).area)
        into[i] = near
        if reg[i]["auf"] >= 0:
            continue                    # Aufsatz: Die Fläche darunter läuft durch
        whole = max(db.polys(reg[near]["poly"].union(p.buffer(0.05, join_style="mitre")).buffer(0)), key=lambda q: q.area)
        reg[near] = {**{k: v for k, v in reg[near].items() if k not in ("traufe", "first", "schraege")}, "poly": whole}
    # Nebenteile über offenem Boden: Dort zeichnet OpenStreetMap den Umriss zu groß
    left = [i for i in range(len(reg)) if i not in bad and (i == first or float((h.over(reg[i]["poly"])[0] < 1.0).mean()) <= 0.3)]
    for i in left:
        low = into.get(reg[i]["auf"], reg[i]["auf"])
        reg[i] = {**reg[i], "auf": left.index(low) if low in left and low != i and reg[low]["h"] < reg[i]["h"] - 1.0 else -1}
    return [reg[i] for i in left]


class Patch(Heights):
    """Ausschnitt um einen Umriss auf der Kachelgrenze, aus allen berührten Kacheln zusammengesetzt"""

    def __init__(self, load, p):
        x0, z0, x1, z1 = p.bounds
        self.x, self.z = math.floor(x0) - 8, math.floor(z0) - 8
        w, h = int(x1 - self.x) + 10, int(z1 - self.z) + 10
        self.d, self.t = np.full((h, w), np.nan, np.float32), np.full((h, w), np.nan, np.float32)
        for key in touched(p):
            s = load(key)
            if s is None:
                continue
            a, b, c, e = max(self.x, s.x), min(self.x + w, s.x + 2000), max(self.z, s.z), min(self.z + h, s.z + 2000)
            here, there = np.s_[c - self.z:e - self.z, a - self.x:b - self.x], np.s_[c - s.z:e - s.z, a - s.x:b - s.x]
            self.d[here], self.t[here] = s.d[there], s.t[there]


def touched(p):
    """Kacheln, in denen der Umriss liegt"""
    x0, z0, x1, z1 = p.bounds
    return sorted({lp.tile_of(x + lp.ORIGIN_E, lp.ORIGIN_N - z) for x in (x0, x1) for z in (z0, z1)})


def main():
    src, dom, tiles, facade = sys.argv[1:5]
    opt = {k: [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == k] for k in ("--ohne", "--feld", "--modelle")}
    skip = db.skipped(opt["--ohne"])
    fields = unary_union([box(*map(float, q.split(","))) for q in opt["--feld"]])
    cells, spots = taken(opt["--modelle"])
    osm = {}
    for line in open(src, encoding="utf-8"):
        h = json.loads(line)
        r = h["r"]
        if not r or len(r[0]) < 4:
            continue
        key = lp.tile_of(r[0][0][0] + lp.ORIGIN_E, lp.ORIGIN_N - r[0][0][1])
        osm.setdefault(key, []).append((h["i"], h["t"], r))
    m, notes, total, foreign, across = lp.Map(tiles), {}, [0, 0, 0, 0], [], []
    fresh, gone, before = {}, {}, {}      # je Kachel neue Teile und entfallene Kennungen, je neuem Haus seine Vorgänger (Kachel, Kennung)

    def note(why):
        notes[why] = notes.get(why, 0) + 1

    @functools.lru_cache(4)
    def load(key):
        return Heights(dom, tiles, key) if os.path.exists(f"{dom}/{key}") else None

    @functools.lru_cache(4)
    def known(key):
        parts = game_parts(tiles, facade, key)
        foot = [db.footprint(b) for b in parts]
        for b in parts:
            b["_k"] = key
        roads = [LineString([q[:2] for q in r["pts"]]).buffer(r["width"] / 2, cap_style="flat") for r in dh.load(f"{tiles}/{key}/city.json").get("roads", []) if len(r["pts"]) > 1 and not r.get("bridge")]
        return parts, foot, STRtree(foot), roads, STRtree(roads)

    def on_road(p, keys):
        return any(roads[q].intersection(p).area > 2.0 for k in keys for _, _, _, roads, rt in [known(k)] for q in rt.query(p, predicate="intersects"))

    def raise_house(key, h, i, t, kind, p, cand):
        """Baut ein fehlendes Haus. cand = vorhandene Teile der Umgebung mit ihrem Grundriss"""
        # Vorgänger, die zum größeren Teil im neuen Haus stecken. Bei Kleinbauten genügt ein Achtel: Der Neubau hat sie ersetzt
        old, stays = [], []
        for b, f in cand:
            a = f.intersection(p).area
            if a > (0.125 if f.area < 60.0 else 0.5) * f.area and b["gid"] not in skip and not (a > 0.1 * p.area and fits(h, b, f)):
                old.append((b["_k"], b["id"]))
            elif a > 0.0:
                stays.append(f)
        if stays:
            # Was stehen bleibt, schneidet seinen Platz aus dem neuen Grundriss heraus, sonst lägen zwei Wände ineinander
            rest = p.difference(unary_union(stays)).buffer(-0.8, join_style="mitre").buffer(0.8, join_style="mitre").intersection(p)
            p, whole = unary_union([q for q in db.polys(rest) if q.area > 20.0]), p.area
            if p.area < max(SIZE * 0.8, 0.7 * whole):
                note("steht schon")
                return
        u, g, even = h.over(p)
        if not u.size:
            return
        if not (np.isfinite(u).all() and np.isfinite(g).all()):
            note("ohne Höhenmodell")
            return
        ref, med, levels = float(np.median(g)), float(np.median(u)), number(t.get("building:levels"))
        gid = "DESNATosm" + re.sub(r"\D", "", i)
        by_dom = med > 2.2 and even > 0.45
        if by_dom:
            reg, _ = db.regions(p, [h.cutout(p)], ref)
            reg = cranes(h, reg, number(t.get("start_date")) > FLIGHT)
            bodies = [{**{k: v for k, v in r.items() if k != "poly"}, "ringe": [[[round(a, 2), round(c, 2)] for a, c in q.coords[:-1]] for q in [r["poly"].exterior, *r["poly"].interiors]]} for r in reg]
        elif med < 0.9 and levels >= 2:
            eave = levels * STOREY + 0.5
            bodies = [{"ringe": [[[round(a, 2), round(c, 2)] for a, c in q.coords[:-1]] for q in [r.exterior, *r.interiors]], "h": eave, "fest": [], "auf": -1} for r in db.polys(p.simplify(0.1))]
        else:
            note("Bäume statt Haus" if med > 2.2 else "flach und ohne Geschosse")
            return
        if not bodies:
            note("ohne Körper")
            return
        before[gid] = old
        lost = {n for v in gone.values() for n in v} | {n for v in before.values() for _, n in v}
        near = [b for b, _ in cand if b["id"] not in lost] + [b for k in touched(p.buffer(40.0)) for b in fresh.get(k, []) if lp.cut(b["_bb"], lp.grown(p.bounds, 40.0))]
        for n, q in enumerate(bodies):
            pid = f"{gid}_{n}"
            b, why = lp.build(m, db.as_part(pid, {"ref": ref}, q, bodies[q["auf"]] if q["auf"] >= 0 else None), [], near)
            if b is None:
                note(why)
                continue
            b.update(gid=gid, hn=t.get("addr:housenumber", ""), name="", dk=None, kind=kind, yr=int(number(t.get("start_date")) or 2018), levels=max(1, round(b["eave"] / STOREY)), **looks(t, kind, b["eave"], p.area, gid))
            b["_bb"] = lp.box(b["rings"][0])
            fresh.setdefault(key, []).append(b)
            total[1 if by_dom else 2] += n == 0

    def around(p, keys):
        frame = p.buffer(40.0)
        return [(parts[q], foot[q]) for k in keys for parts, foot, tree, _, _ in [known(k)] for q in tree.query(frame)]

    every = sorted(k for k in os.listdir(tiles) if re.fullmatch(r"\d+_\d+", k))
    for key in every:
        h = load(key)
        if h is None or key not in osm:
            continue
        parts, foot, tree, _, _ = known(key)
        tile = box(h.x + 2, h.z + 2, h.x + 1998, h.z + 1998)
        foreign += [(b["id"], q) for b, q in zip(parts, foot) if not tile.contains(q)]      # reicht in die Nachbarkachel, dort kennt sie sonst niemand
        new, bases = [], []
        for i, t, rings in osm[key]:
            shape = Polygon(rings[0]).buffer(0)
            bases.append(shape)
            kind = t.get("building", "")
            if not kind or kind in LIGHT or shape.is_empty or shape.area < SIZE or number(t.get("min_height")) > 1 or number(t.get("building:min_level")) > 0 or number(t.get("layer")) < 0 or t.get("location") == "underground" or t.get("historic") == "ruins" or t.get("ruins") == "yes":
                continue
            holes = [q for r in rings[1:] if len(r) > 3 and (q := Polygon(r).buffer(0)).within(shape)]
            p = shape.difference(unary_union(holes)) if holes else shape
            near = [foot[q] for q in tree.query(p, predicate="intersects")]
            if near and unary_union(near).intersection(p).area > FULL * p.area:
                continue
            if not fields.is_empty and fields.intersects(p):
                note("anderes Werkzeug")
            elif not spots.is_empty and spots.intersects(p) or any(lp.cell(*q) in cells for q in lp.probe([list(g.exterior.coords)[:-1] for g in db.polys(p)][:1])):
                note("eigenes Modell")
            elif not tile.contains(p):
                across.append((i, t, kind, p))
            elif on_road(p, [key]):
                note("Fahrweg")
            else:
                new.append((i, t, kind, p))
        ot = STRtree(bases)
        for b, p in zip(parts, foot):
            if b.get("stacked") or b.get("elev") or b["eave"] < 1.8 or p.area < 18 or b.get("dk") or b["gid"] in skip or b["gid"].startswith("DESNATP1") or not tile.contains(p) or not fields.is_empty and fields.intersects(p):
                continue
            u, _, _ = h.over(p)
            # Kennungen mit P1 sind junge Nachträge, sie können nach der Befliegung gebaut sein
            if u.size and np.nanpercentile(u, 80) < 0.9 and not len(ot.query(p, predicate="intersects")):
                gone.setdefault(key, set()).add(b["id"])
                total[3] += 1
        for i, t, kind, p in new:
            raise_house(key, h, i, t, kind, p, around(p, [key]))
    # Häuser auf der Kachelgrenze: Höhen und Nachbarn aus allen berührten Kacheln
    ft = STRtree([q for _, q in foreign])
    for i, t, kind, p in sorted(across, key=lambda q: touched(q[3])):
        keys = [k for k in touched(p) if k in every]
        cand = around(p, keys)
        there = [f for _, f in cand if f.intersects(p)] + [foreign[q][1] for q in ft.query(p, predicate="intersects")]
        if there and unary_union(there).intersection(p).area > FULL * p.area:
            continue
        if on_road(p, keys):
            note("Fahrweg")
            continue
        key = lp.tile_of(p.centroid.x + lp.ORIGIN_E, lp.ORIGIN_N - p.centroid.y)
        n = len(fresh.get(key, []))
        raise_house(key, Patch(load, p), i, t, kind, p, cand)
        total[0] += len(fresh.get(key, [])) > n
    # Häuser am Rand, die eine Nachbarkachel schon führt
    feet = {}
    for b in (b for v in fresh.values() for b in v):
        feet.setdefault(b["gid"], []).append(db.footprint(b))
    twice = set()
    for g, ps in feet.items():
        u, mine = unary_union(ps), {n for _, n in before[g]}
        if sum(foreign[q][1].intersection(u).area for q in ft.query(u) if foreign[q][0] not in mine) > 0.3 * u.area:
            twice.add(g)
    for key in every:
        add = [b for b in fresh.get(key, []) if b["gid"] not in twice]
        away = gone.get(key, set()) | {n for g, v in before.items() if g not in twice and g in feet for k, n in v if k == key}
        if not add and not away:
            continue
        out = dh.load(f"{facade}/dom_blocks/{key}.json") or {"weg": [], "teile": []}
        own = {b["id"] for b in out["teile"]}
        out["teile"] = [b for b in out["teile"] if b["id"] not in away] + [{k: v for k, v in b.items() if k not in ("_bb", "_k")} for b in add]
        out["weg"] = out["weg"] + sorted(away - own)
        with open(f"{facade}/dom_blocks/{key}.json.neu", "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
        os.replace(f"{facade}/dom_blocks/{key}.json.neu", f"{facade}/dom_blocks/{key}.json")
        print(key, len({b["gid"] for b in add}), "neue Häuser,", len(away), "Teile entfallen", flush=True)
    print(f"{len(feet) - len(twice)} Häuser ergänzt, davon {total[0]} auf einer Kachelgrenze. {total[1]} Höhen aus dem DOM1, {total[2]} nach Geschosszahl, {total[3]} Teile ohne Haus entfallen. Schon in der Nachbarkachel: {len(twice)}. Ausgelassen:", notes)


if __name__ == "__main__":
    main()
