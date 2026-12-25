"""Laternen für dunkle Stellen an Hauptstraßen ergänzen (Nachbearbeitung, Kartendaten bleiben unverändert).

  python tools/lamp_fill.py            schreibt godot/assets/lamp_fill.json: {"E_N": [[x, z, y, Leuchtentyp], ...]}

build_city.build_lamps verwirft Laternen, die am Bordstein weiter als 3 m verschoben werden müssten. Auf großen Kreuzungen betrifft
das fast alle. Benannte Nebenstraßen neben Häusern und Bahnsteige gelten ebenfalls als beleuchtet. Hier werden Plätze am Bordstein und neben vorhandenen Masten gesucht, die möglichst viel dunkle Fahrbahn erreichen. Dressing hängt die
Liste beim Kachelaufbau an city["lamps"] an. Brücken bleiben außen vor, ihre Leuchten gehören zum Brückenmodell. Unter niedrigen
Brücken steht ebenfalls kein Mast, sein Kopf (7,6 m) ragte sonst durch die Fahrbahnplatte.
"""
import json, math, os, sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

DATA = os.path.expanduser(os.environ.get("DRESDEN_DATA", "~/Library/Application Support/Godot/app_userdata/Dresden/data")) + "/tiles"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "godot", "assets", "lamp_fill.json")
DARK = 25.0       # Fahrbahnpunkte weiter weg von jeder Laterne gelten als dunkel
REACH = 21.0      # so weit leuchtet eine ergänzte Mastleuchte die Fahrbahn aus
SETBACK = 0.75    # Abstand des Masts zum Bordstein
MIN_GAIN = 12.0   # m dunkle Fahrbahn, die eine Laterne mindestens erreichen muss
CELL = 20.0
MAIN = ("primary", "secondary", "tertiary", "trunk", "residential", "unclassified", "living")
NEAR_HOUSE = 25.0 # benannte Nebenstraßen (service) gelten nur neben Häusern als beleuchtet
CLEAR = 10.0      # so hoch muss eine Brücke über dem Mastfuß liegen (Mast 7,6 m, Leuchte, Fahrbahnplatte)
RAIL = 2.4        # Abstand des Masts zur Gleisachse
NO_MAST = {"Waldschlößchenbrücke"}     # Licht kommt aus dem Handlauf; die Rampen sind in den Daten nicht als Brücke markiert


class Grid:
    def __init__(self, pts=()):
        self.g = defaultdict(list)
        for p in pts:
            self.add(p)

    def add(self, p):
        self.g[(int(p[0] // CELL), int(p[1] // CELL))].append(p)

    def near(self, x, z, r):
        n = int(r // CELL) + 1
        cx, cz = int(x // CELL), int(z // CELL)
        for i in range(cx - n, cx + n + 1):
            for j in range(cz - n, cz + n + 1):
                for p in self.g.get((i, j), ()):
                    if (p[0] - x) ** 2 + (p[1] - z) ** 2 < r * r:
                        yield p

    def any(self, x, z, r):
        return next(self.near(x, z, r), None) is not None


def load(key):
    with open(f"{DATA}/{key}/city.json") as f:
        return json.load(f)


def lamps_of(key):
    return key, [[l[0], l[1], l[2], int(l[3]) if len(l) > 3 else 0] for l in load(key).get("lamps", [])]


def seg_dist(x, z, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    q = dx * dx + dz * dz
    t = max(0.0, min(1.0, ((x - a[0]) * dx + (z - a[1]) * dz) / q)) if q else 0.0
    return math.hypot(a[0] + dx * t - x, a[1] + dz * t - z)


def inside(x, z, ring):
    r = False
    for i in range(len(ring)):
        a, b = ring[i - 1], ring[i]
        if (a[1] > z) != (b[1] > z) and x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]:
            r = not r
    return r


def polylines(o):
    """alle Punktfolgen in verschachtelten Kartendaten"""
    if isinstance(o, dict):
        for v in ([o["pts"]] if "pts" in o else o.values()):
            yield from polylines(v)
    elif isinstance(o, list) and o:
        if isinstance(o[0], list) and len(o[0]) >= 2 and all(isinstance(t, (int, float)) for t in o[0][:2]):
            yield o
        else:
            for v in o:
                yield from polylines(v)


def tile(job):
    key, lamps = job
    c = load(key)
    lg = Grid(lamps)
    segs = defaultdict(list)      # Fahrbahnstücke je Rasterfeld
    decks = defaultdict(list)     # Brückenfahrbahnen je Rasterfeld
    houses = defaultdict(list)
    for b in c["buildings"]:
        if b.get("elev") or b.get("stacked") or not b.get("rings"):
            continue
        r = b["rings"][0]
        xs, zs = [p[0] for p in r], [p[1] for p in r]
        for i in range(int(min(xs) // CELL), int(max(xs) // CELL) + 1):
            for j in range(int(min(zs) // CELL), int(max(zs) // CELL) + 1):
                houses[(i, j)].append(r)

    def beside(x, z):
        """Haus höchstens NEAR_HOUSE entfernt: Feldwege und Betriebsstraßen ohne Bebauung bleiben dunkel"""
        n = int(NEAR_HOUSE // CELL) + 1
        cx, cz = int(x // CELL), int(z // CELL)
        return any(seg_dist(x, z, r[k - 1], r[k]) < NEAR_HOUSE for i in range(cx - n, cx + n + 1) for j in range(cz - n, cz + n + 1)
                   for r in houses.get((i, j), ()) for k in range(len(r)))
    dark = []
    for e in c["graph"]["edges"]:
        cls = e["cls"].split("_")[0]
        for a, b in zip(e["pts"], e["pts"][1:]):
            for i in range(int((min(a[0], b[0]) - 12) // CELL), int((max(a[0], b[0]) + 12) // CELL) + 1):
                for j in range(int((min(a[1], b[1]) - 12) // CELL), int((max(a[1], b[1]) + 12) // CELL) + 1):
                    segs[(i, j)].append((a, b, float(e["width"])))
                    if e["bridge"]:
                        decks[(i, j)].append((a, b, float(e["width"])))
            if e["bridge"] or e.get("name") in NO_MAST:
                continue
            if cls not in MAIN and not (cls == "service" and e.get("name")):
                continue
            s = math.hypot(b[0] - a[0], b[1] - a[1])
            n = int(s // 4) + 1
            for i in range(n):
                t = (i + 0.5) / n
                x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                if not lg.any(x, z, DARK) and (cls in MAIN or beside(x, z)):
                    dark.append((x, z, s / n, cls))
    for pf in (c.get("stops") or {}).get("platforms", []):      # Bahnsteige der Haltestellen
        pts = pf["pts"]
        for a, b in zip(pts, pts[1:]):
            s = math.hypot(b[0] - a[0], b[1] - a[1])
            n = int(s // 4) + 1
            for i in range(n):
                t = (i + 0.5) / n
                x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                if not lg.any(x, z, DARK):
                    dark.append((x, z, s / n, "stop"))
    before = sum(d[2] for d in dark)
    if before < MIN_GAIN:
        return key, [], before, before

    rails = defaultdict(list)     # Gleisachsen je Rasterfeld
    for line in polylines(c.get("rails", [])):
        for a, b in zip(line, line[1:]):
            for i in range(int((min(a[0], b[0]) - RAIL) // CELL), int((max(a[0], b[0]) + RAIL) // CELL) + 1):
                for j in range(int((min(a[1], b[1]) - RAIL) // CELL), int((max(a[1], b[1]) + RAIL) // CELL) + 1):
                    rails[(i, j)].append((a, b))

    def on_rail(x, z):
        return any(seg_dist(x, z, a, b) < RAIL for a, b in rails.get((int(x // CELL), int(z // CELL)), ()))

    def on_road(x, z):
        return any(seg_dist(x, z, a, b) < w * 0.5 + 0.35 for a, b, w in segs.get((int(x // CELL), int(z // CELL)), ()))

    def under(x, z, y):
        for a, b, w in decks.get((int(x // CELL), int(z // CELL)), ()):
            if seg_dist(x, z, a, b) < w * 0.5 + 3.0 and 1.5 < max(a[2], b[2]) - y < CLEAR:
                return True
        return False
    dg = Grid(dark)
    solid = Grid([o for n in ("tram_poles", "signals", "signal_heads", "trees", "props", "parked") for o in c.get(n, []) if isinstance(o, list)])
    def built(x, z):
        return any(inside(x, z, r) or any(seg_dist(x, z, r[i - 1], r[i]) < 0.6 for i in range(len(r)))
                   for r in houses.get((int(x // CELL), int(z // CELL)), ()))
    # Plätze neben dem Bordstein, die etwas Dunkles erreichen
    cand = []
    for line in c.get("curbs", []):
        pos = 1.0        # Weg bis zum nächsten Prüfpunkt, alle 2 m einer
        for a, b in zip(line, line[1:]):
            s = math.hypot(b[0] - a[0], b[1] - a[1])
            while pos < s:
                t = pos / s
                pos += 2.0
                mx, mz, nx, nz = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, -(b[1] - a[1]) / s, (b[0] - a[0]) / s
                if not dg.any(mx, mz, REACH):
                    continue
                for sd in (1, -1):
                    x, z = mx + nx * SETBACK * sd, mz + nz * SETBACK * sd
                    y = a[2] + (b[2] - a[2]) * t
                    if on_road(x, z) or on_rail(x, z) or solid.any(x, z, 1.3) or lg.any(x, z, 14.0) or built(x, z) or under(x, z, y):
                        continue
                    cand.append([x, z, y])
            pos -= s
    # Haltestelleninseln und Mittelstreifen: dort steht schon ein Bahn- oder Ampelmast, die Leuchte kommt daneben
    for n in ("tram_poles", "signals", "signal_heads"):
        for o in c.get(n, []):
            if not dg.any(o[0], o[1], REACH):
                continue
            for i in range(8):
                x, z = o[0] + 1.35 * math.cos(i * math.pi / 4), o[1] + 1.35 * math.sin(i * math.pi / 4)
                if not (on_road(x, z) or on_rail(x, z) or solid.any(x, z, 1.3) or lg.any(x, z, 14.0) or built(x, z) or under(x, z, o[2])):
                    cand.append([x, z, o[2]])
    new, left = [], {(d[0], d[1]): d for d in dark}
    while cand:
        best, gain = None, MIN_GAIN
        for p in cand:
            g = sum(d[2] for d in dg.near(p[0], p[1], REACH) if (d[0], d[1]) in left)
            if g > gain:
                best, gain = p, g
        if best is None:
            break
        x, z, y = best
        side = all(d[3] not in ("primary", "secondary", "trunk") for d in dg.near(x, z, REACH))
        around = sorted((math.hypot(l[0] - x, l[1] - z), l[3]) for l in lg.near(x, z, 70.0))[:5]
        kinds = [k for _, k in around]
        # Hauptverkehrsstraßen haben hohe Masten; Nebenstrecken wie die Nachbarschaft
        kind = 0 if not side or not kinds else max(set(kinds), key=kinds.count)
        new.append([round(x, 2), round(z, 2), round(y, 2), kind])
        for d in list(dg.near(x, z, REACH)):
            left.pop((d[0], d[1]), None)
        cand = [p for p in cand if math.hypot(p[0] - x, p[1] - z) > 16.0]
    return key, new, before, sum(d[2] for d in left.values())


if __name__ == "__main__":
    keys = sorted(k for k in os.listdir(DATA) if os.path.exists(f"{DATA}/{k}/city.json"))
    with ProcessPoolExecutor(2) as ex:
        lamps = dict(ex.map(lamps_of, keys))
        jobs = []
        for k in keys:
            e, n = map(int, k.split("_"))
            jobs.append((k, [l for i in (-2, 0, 2) for j in (-2, 0, 2) for l in lamps.get(f"{e + i}_{n + j}", ())]))
        res = {k: (new, a, b) for k, new, a, b in ex.map(tile, jobs)}
    out = {k: v[0] for k, v in res.items() if v[0]}
    with open(OUT, "w") as f:
        f.write("{\n" + ",\n".join(f'"{k}": {json.dumps(v)}' for k, v in out.items()) + "\n}\n")
    print(f"{sum(map(len, out.values()))} Laternen in {len(out)} Kacheln, dunkel vorher {sum(v[1] for v in res.values()) / 1000:.1f} km, "
          f"nachher {sum(v[2] for v in res.values()) / 1000:.1f} km (von {sum(map(len, lamps.values()))} vorhandenen Laternen)")
