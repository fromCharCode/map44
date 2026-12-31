"""Achsen, Ausfahrten und Fakten der Autobahnen A 4, A 13 und A 17 im Kartenausschnitt (Grundlage für autobahn_schilder.py).

Fahrbahnen stammen aus den Kacheln (city.json), alles übrige aus OpenStreetMap (© Mitwirkende, ODbL): Nummern und Namen der
Anschlussstellen, Ziele (destination), Stationszeichen (highway=milestone), Schilderbrücken (man_made=gantry), Tempolimits und
touristische Tafeln. Der Auszug liegt als tools/autobahn_osm.json bei, --neu holt ihn frisch von Overpass.
"""
import bisect
import json
import math
import os
import sys
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.strtree import STRtree

HIER = Path(__file__).resolve().parent
OSM = HIER / "autobahn_osm.json"
KACHELN = Path(os.environ.get("MAP44_DATA", Path.home() / "Library/Application Support/Godot/app_userdata/Dresden/data")) / "tiles"
# Berichtigte Fahrbahnen aus dem Luftbild (tools/autobahn_bau.py), gleiche Regeln wie Autobahn._wege im Spiel
STRECKE = Path(os.environ.get("MAP44_STRECKE", HIER.parent / "godot/assets/strasse/autobahn"))
BB = "50.90,13.50,51.22,13.98"
FRAGE = f"""[out:json][timeout:170];
(way["highway"="motorway"]({BB});way["highway"="motorway_link"]({BB}););out tags geom;
node["highway"="motorway_junction"]({BB});out;
node["highway"="milestone"]({BB});out;
way["highway"="motorway"]({BB});node["traffic_sign"](around:25);out;
way["man_made"="gantry"]({BB});out tags geom;"""


def utm(lat, lon):
    """Geografisch -> Spielkoordinaten (UTM 33N, Ursprung 411000 / 5656200, z nach Süden)"""
    f = 1 / 298.257222101
    k0, l0, n = .9996, math.radians(15), f / (2 - f)
    p, l = math.radians(lat), math.radians(lon)
    a = 6378137.0 / (1 + n) * (1 + n * n / 4 + n ** 4 / 64)
    q = 2 * math.sqrt(n) / (1 + n)
    t = math.sinh(math.atanh(math.sin(p)) - q * math.atanh(q * math.sin(p)))
    xi, et = math.atan2(t, math.cos(l - l0)), math.atanh(math.sin(l - l0) / math.sqrt(1 + t * t))
    al = [n / 2 - 2 * n * n / 3 + 5 * n ** 3 / 16, 13 * n * n / 48 - 3 * n ** 3 / 5, 61 * n ** 3 / 240]
    nn = k0 * a * (xi + sum(al[i] * math.sin(2 * (i + 1) * xi) * math.cosh(2 * (i + 1) * et) for i in range(3)))
    ee = 500000 + k0 * a * (et + sum(al[i] * math.cos(2 * (i + 1) * xi) * math.sinh(2 * (i + 1) * et) for i in range(3)))
    return round(ee - 411000, 1), round(5656200 - nn, 1)


def osm():
    if OSM.exists() and "--neu" not in sys.argv:
        return json.loads(OSM.read_text(encoding="utf-8"))
    r = urllib.request.Request("https://overpass-api.de/api/interpreter", data=urllib.parse.urlencode({"data": FRAGE}).encode(),
                               headers={"User-Agent": "road-sign-study/1.0"})
    auszug(json.load(urllib.request.urlopen(r, timeout=200))["elements"])
    return json.loads(OSM.read_text(encoding="utf-8"))


def auszug(el):
    """Nur was die Beschilderung braucht, auf Spielkoordinaten umgerechnet"""
    aus = {"wege": {}, "knoten": [], "km": [], "bruecken": [], "zeichen": [], "tunnel": []}
    da = set()
    for e in el:
        t = e.get("tags", {})
        if (e["type"], e["id"]) in da:
            continue
        da.add((e["type"], e["id"]))
        if e["type"] == "way" and t.get("highway") in ("motorway", "motorway_link"):
            aus["wege"][str(e["id"])] = {k: v for k, v in t.items() if k.startswith("destination") or k in (
                "maxspeed", "maxspeed:variable", "turn:lanes", "lanes", "bridge:name", "ref", "int_ref")}
            if t.get("tunnel:name") and t["highway"] == "motorway":        # Tunnelröhren fehlen im Straßennetz der Kacheln
                g = e["geometry"]
                aus["tunnel"].append([t["tunnel:name"], *utm(g[0]["lat"], g[0]["lon"]), *utm(g[-1]["lat"], g[-1]["lon"])])
        elif t.get("man_made") == "gantry" and "geometry" in e:
            g = e["geometry"]
            aus["bruecken"].append([e["id"], *utm(g[0]["lat"], g[0]["lon"]), *utm(g[-1]["lat"], g[-1]["lon"])])
        elif t.get("highway") == "motorway_junction":
            aus["knoten"].append([*utm(e["lat"], e["lon"]), t.get("ref", ""), t.get("name", "")])
        elif t.get("highway") == "milestone" and t.get("distance"):
            aus["km"].append([*utm(e["lat"], e["lon"]), float(t["distance"].split()[0].replace(",", "."))])
        elif "traffic_sign" in t:
            aus["zeichen"].append([*utm(e["lat"], e["lon"]), t["traffic_sign"], t.get("name") or t.get("description", "")])
    OSM.write_text(json.dumps(aus, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def schl(p):
    return round(p[0], 1), round(p[1], 1)


class Achse:
    """Durchgehende Richtungsfahrbahn: Stützpunkte mit Station, dazu je Abschnitt die Straße aus der Kachel"""

    def __init__(self, kanten):
        self.k = kanten
        self.p, self.s, self.e = [], [], []
        for i, k in enumerate(kanten):
            for q in k["pts"] if not self.p else k["pts"][1:]:
                if self.p:
                    d = math.dist(q[:2], self.p[-1][:2])
                    if d < 0.01:
                        continue
                    self.s.append(self.s[-1] + d)
                    self.e.append(i)
                else:
                    self.s.append(0.0)
                self.p.append(q)
        self.len = self.s[-1]
        self.ref = max({k["ref"] for k in kanten}, key=lambda r: sum(k["len"] for k in kanten if k["ref"] == r))
        # Stationen der Kartenknoten: Anfang und Ende je Kante, dazwischen das Lot auf die berichtigte Linie
        self.st = {}
        for i, k in enumerate(kanten):
            u = bisect.bisect_left(self.e, i)
            v = bisect.bisect_right(self.e, i)
            for j, q in enumerate(k["alt"]):
                s = self.s[u] if j == 0 else self.s[v] if j == len(k["alt"]) - 1 else self.lot(q[0], q[1], u, v)[1]
                self.st.setdefault(schl(q), s)

    def ab(self, s):
        """(x, z, y, dx, dz, Kante) an Station s; Richtung über 12 m gemittelt"""
        s = min(max(s, 0.0), self.len)
        i = min(max(bisect.bisect_right(self.s, s) - 1, 0), len(self.e) - 1)
        f = (s - self.s[i]) / (self.s[i + 1] - self.s[i])
        a, b = self.p[i], self.p[i + 1]
        q = [a[j] + (b[j] - a[j]) * f for j in range(3)]
        u, v = self.roh(s - 6), self.roh(s + 6)
        d = math.dist(u, v) or 1.0
        return q[0], q[1], q[2], (v[0] - u[0]) / d, (v[1] - u[1]) / d, self.k[self.e[i]]

    def roh(self, s):
        s = min(max(s, 0.0), self.len)
        i = min(max(bisect.bisect_right(self.s, s) - 1, 0), len(self.e) - 1)
        f = (s - self.s[i]) / (self.s[i + 1] - self.s[i])
        a, b = self.p[i], self.p[i + 1]
        return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f

    def lot(self, x, z, von=0, bis=None):
        """(Abstand, Station, seitlicher Versatz: positiv = rechts der Fahrtrichtung)"""
        best = (1e9, 0.0, 0.0)
        for i in range(von, len(self.p) - 1 if bis is None else bis):
            a, b = self.p[i], self.p[i + 1]
            dx, dz = b[0] - a[0], b[1] - a[1]
            l2 = dx * dx + dz * dz
            t = min(max(((x - a[0]) * dx + (z - a[1]) * dz) / l2, 0), 1)
            ex, ez = x - a[0] - t * dx, z - a[1] - t * dz
            d = math.hypot(ex, ez)
            if d < best[0]:
                l = math.sqrt(l2)
                best = (d, self.s[i] + t * l, (dx * ez - dz * ex) / l)
        return best


def rand(k):
    """Ränder des befestigten Streifens (links, rechts) wie a und b in roads.gd"""
    return -k["width"] / 2 + k["pl"], k["width"] / 2 - k["pr"]


class Quer:
    """Querschnitt quer zur Achse (rechts positiv): Belagrand li..re, Fahrstreifen ab L mit Zahl n und Breite b, auf Brücke?"""
    def __init__(self, li, re, L, n, b, br):
        self.li, self.re, self.L, self.n, self.b, self.br = li, re, L, n, b, br
        self.R = L + n * b

    def mitte(self, i):
        return self.L + self.b * (i + 0.5)


class Decke:
    """Gebaute Fahrbahndecke, Planken und Leitpfosten aus den Dateien von autobahn_bau.py: Ränder, Fahrstreifen, Abstände"""
    def __init__(self):
        self.stueck, self.form, self.planken, self.leit = [], [], [], []
        for f in sorted(STRECKE.glob("4*_5*.json")):
            d = json.loads(f.read_text(encoding="utf-8"))
            for q in d.get("decke", []):
                n = (len(q) - 2) // 2                # zwei Stellen je Stück, die Zahl der Werte je Stelle hat sich schon geändert
                u, v = q[2:2 + n], q[2 + n:2 + 2 * n]
                p = Polygon([u[0:2], u[2:4], v[2:4], v[0:2]])
                if not p.is_valid or p.area < 0.01:
                    p = p.convex_hull
                self.stueck.append((not q[0] & 4, q[1], u, v, bool(q[0] & 2)))
                self.form.append(p)
            for q in d.get("planke", []):
                self.planken.append((q[0], LineString([q[i:i + 2] for i in range(5, len(q) - 2, 3)])))
            self.leit += [q[:2] for q in d.get("pfosten", [])]
        self.baum = STRtree(self.form)
        self.plankenbaum = STRtree([q[1] for q in self.planken])
        self.leitbaum = STRtree([Point(q) for q in self.leit])

    def abstand(self, x, z, y, r=14.0):
        """Abstand zum nächsten Belagrand auf gleicher Höhe, 0 auf der Decke"""
        p, best = Point(x, z), r
        for i in self.baum.query(p.buffer(r)):
            if abs(self.stueck[int(i)][2][8] - y) < 3.2:
                best = min(best, self.form[int(i)].distance(p))
        return best

    def quer(self, x, z, y, dx, dz, haupt=True):
        """Querschnitt an einem Achspunkt: Belagrand links und rechts, linker Rand des linken Fahrstreifens, Zahl und Breite der Fahrstreifen"""
        best = None
        for i in self.baum.query(Point(x, z).buffer(3.0)):
            h, b, u, v, br = self.stueck[int(i)]
            mx, mz = (v[0] + v[2] - u[0] - u[2]) / 2, (v[1] + v[3] - u[1] - u[3]) / 2
            l = math.hypot(mx, mz)
            if l < 0.05 or (mx * dx + mz * dz) / l < 0.8 or abs(u[8] - y) > 3:
                continue
            f = min(max(((x - (u[0] + u[2]) / 2) * mx + (z - (u[1] + u[3]) / 2) * mz) / l / l, 0), 1)
            w = [p + (q - p) * f for p, q in zip(u, v)]
            li, re = (-(w[0] - x) * dz + (w[1] - z) * dx, -(w[2] - x) * dz + (w[3] - z) * dx)
            guete = (h != haupt, max(li, -re, 0), self.form[int(i)].distance(Point(x, z)))
            if best is None or guete < best[0]:
                best = (guete, Quer(li, re, li - w[4], max(round(w[6] / b), 1), b, br))
        return best[1] if best else None

    def mittelstreifen(self, x, z, y, dx, dz, li, weit=12.0):
        """Breite des unbefestigten Streifens links der Fahrbahn bis zur nächsten Decke"""
        l = LineString([(x - dz * (li - 0.1), z + dx * (li - 0.1)), (x - dz * (li - weit), z + dx * (li - weit))])
        o, best = Point(l.coords[0]), weit
        for i in self.baum.query(l):
            if abs(self.stueck[int(i)][2][8] - y) < 3 and self.form[int(i)].intersects(l):
                best = min(best, self.form[int(i)].distance(o) + 0.1)
        return best


class Netz:
    def __init__(self):
        self.decke = Decke()
        self.osm = osm()
        self.strassen, self.baeume, self.kanten, self.mauern = [], [], [], []
        self.notruf = []                         # Notrufsäulen der berichtigten Strecke
        namen = sorted(p.name for p in KACHELN.iterdir() if (p / "city.json").exists())
        for n in namen:
            c = json.loads((KACHELN / n / "city.json").read_text(encoding="utf-8"))
            if not any(r["cls"] in ("motorway", "motorway_link") for r in c["roads"]):
                continue
            if (STRECKE / f"{n}.json").exists():
                neu = json.loads((STRECKE / f"{n}.json").read_text(encoding="utf-8"))
                for q in neu.get("wege", []):
                    r = c["roads"][q[0]] if q[0] < len(c["roads"]) else {}
                    if int(r.get("id", -1)) == int(q[1]) and math.dist(r["pts"][0][:2], q[8][0][:2]) <= 22:
                        r["alt"] = r["pts"]           # die Knoten bleiben: über sie hängen Fahrbahnen und Rampen zusammen
                        r["pts"], r["width"], r["pl"], r["pr"] = q[8], q[2], q[3], q[4]
                weg = {(round(b[0] * 10), round(b[1] * 10)) for b in neu.get("baeume", [])}
                c["trees"] = [b for b in c["trees"] if (round(b[0] * 10), round(b[1] * 10)) not in weg]
                self.notruf += [q[:2] for q in neu.get("notruf", [])]
                # Lärmschutzwände baut autobahn.gd selbst: [Höhe, Seite, x, z des Kartenanfangs, x, z, ...]
                wand = {(round(w[2] * 10), round(w[3] * 10)) for w in neu.get("wand", [])}
                c["barriers"] = [b for b in c["barriers"] if (b["h"] or 0) < 3 or (round(b["pts"][0][0] * 10), round(b["pts"][0][1] * 10)) not in wand]
                self.mauern += [(0.15, [w[i:i + 2] for i in range(4, len(w) - 1, 2)]) for w in neu.get("wand", []) if len(w) > 7]
            for r in c["roads"]:
                pts = [list(map(float, q[:3])) for q in r["pts"]]
                if len(pts) < 2 or r["cls"] in ("footway", "path", "cycleway", "steps", "track"):
                    continue
                alt = [list(map(float, q[:3])) for q in r.get("alt", r["pts"])]
                if int(r["oneway"]) < 0:
                    pts.reverse()
                    alt.reverse()
                k = {"kachel": n, "id": int(r["id"]), "cls": r["cls"], "ref": r.get("ref", ""), "pts": pts, "alt": alt, "lanes": int(r.get("lanes", 1)),
                     "width": float(r["width"]), "pl": float(r.get("pl", 0)), "pr": float(r.get("pr", 0)), "bruecke": bool(r["bridge"]),
                     "dest": r.get("dest", ""), "dref": r.get("dref", ""), "name": r.get("name", ""),
                     "len": sum(math.dist(a[:2], b[:2]) for a, b in zip(pts, pts[1:]))}
                self.strassen.append(k)
                if r["cls"] in ("motorway", "motorway_link"):
                    k["osm"] = self.osm["wege"].get(str(k["id"]), {})
                    self.kanten.append(k)
            self.baeume += [t[:6] for t in c["trees"]]
            # halbe Dicke: hohe Stützmauern zeichnet walls.gd 3,2 m dick, weil sie die Rasterstufen der Geländekante verdecken
            self.mauern += [({"fence": 0.0, "retaining_wall": 1.6}.get(b["kind"], 0.15), [q[:2] for q in b["pts"]]) for b in c["barriers"] if len(b["pts"]) > 1]
        self._achsen()

    def _achsen(self):
        haupt = [k for k in self.kanten if k["cls"] == "motorway"]
        ab, an = defaultdict(list), defaultdict(list)
        for k in haupt:
            ab[schl(k["alt"][0])].append(k)
            an[schl(k["alt"][-1])].append(k)
        self.achsen, weg = [], set()
        for k in sorted(haupt, key=lambda k: bool(an[schl(k["alt"][0])])):
            if id(k) in weg:
                continue
            kette = []
            while k is not None and id(k) not in weg:
                weg.add(id(k))
                kette.append(k)
                n = [q for q in ab[schl(k["alt"][-1])] if id(q) not in weg]
                k = max(n, key=lambda q: q["lanes"]) if n else None
            self.achsen.append(Achse(kette))
        self.achsen.sort(key=lambda a: -a.len)
        self.rampen = [k for k in self.kanten if k["cls"] == "motorway_link"]
        self.r_ab = defaultdict(list)
        for k in self.rampen:
            self.r_ab[schl(k["alt"][0])].append(k)

    def querschnitt(self, a, s):
        """Querschnitt der gebauten Decke an Station s, ohne Streckendateien aus den Kartendaten"""
        x, z, y, dx, dz, k = a.ab(s)
        q = self.decke.quer(x, z, y, dx, dz, k["cls"] == "motorway")
        if q is None:
            li, re = rand(k)
            q = Quer(li, re, li + 0.5, max(k["lanes"], 1), 3.75, k["bruecke"])
        return q

    def rampe(self, k, n=8):
        """Rampenkette ab k (geradeaus, bis zur ersten Gabelung)"""
        kette = [k]
        while len(kette) < n:
            w = self.r_ab.get(schl(kette[-1]["alt"][-1]), [])
            if len(w) != 1:
                break
            kette.append(w[0])
        return kette

    def ausfahrten(self):
        """Je Abzweig: Achse, Station der Trenninselspitze, Beginn des Ausfädelungsstreifens, Rampe, Nummer, Name, Ziele"""
        aus = []
        for a in self.achsen:
            for p, s in a.st.items():
                ziel = self.r_ab.get(p, [])
                if not ziel or s < 60:
                    continue
                ende = s > a.len - 1
                x, z, y, dx, dz, k0 = a.ab(s - 1)

                def quer(k):
                    q = Achse(self.rampe(k)).roh(60)
                    return (q[1] - p[1]) * dx - (q[0] - p[0]) * dz

                ziel = sorted(ziel, key=quer)
                r = ziel[-1]                                   # am weitesten rechts
                haupt = ziel[0] if ende and len(ziel) > 1 else None
                if ende and haupt is None:
                    continue
                danach = haupt or a.ab(s + 2)[5]
                kn = min(self.osm["knoten"], key=lambda q: math.dist(q[:2], p))
                nr, name = (kn[2], kn[3]) if math.dist(kn[:2], p) < 90 else ("", "")
                # Ausfädelungsstreifen: zusätzliche Streifen vor der Trenninsel; ohne Angabe 250 m (RAA)
                t = s
                while t > 5 and s - t < 900 and a.ab(t - 3)[5]["lanes"] > danach["lanes"]:
                    t -= 5
                kurz = s - t
                if haupt is not None or kurz < 60 or kurz > 600:
                    t = s - 250
                # gebaute Strecke: der Streifen beginnt, wo die Fahrstreifen rechts wieder so schmal sind wie hinter der Ausfahrt
                q = self.querschnitt(a, s + 4)
                if haupt is None and q:
                    u = s - 4
                    while u > 5 and s - u < 900 and (v := self.querschnitt(a, u)) and v.R > q.R + 1.0:
                        u -= 3
                    if 40 <= s - u < 900:
                        t, kurz = u, s - u
                rz = next((q for q in self.rampe(r) if q["dest"] or q["osm"].get("destination")), r)      # erstes Stück mit Zielangabe
                dest = rz["osm"].get("destination") or rz["dest"]
                dref = rz["osm"].get("destination:ref") or rz["dref"]
                gerade = danach["osm"].get("destination") or danach["dest"]
                aus.append({"a": a, "s": s, "t": t, "kurz": kurz, "r": r, "nr": nr, "name": name, "ziele": [q.strip() for q in dest.split(";") if q.strip()],
                            "zref": dref, "gerade": [q.strip() for q in gerade.split(";") if q.strip()], "haupt": haupt, "nach": danach,
                            "sym": r["osm"].get("destination:symbol", ""), "p": p})
        return aus


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].endswith(".json"):
        auszug(json.load(open(sys.argv[1]))["elements"])
    n = Netz()
    for i, a in enumerate(n.achsen):
        print(i, a.ref, round(a.len), [round(v) for v in a.p[0]], [round(v) for v in a.p[-1]])
    for e in n.ausfahrten():
        print(n.achsen.index(e["a"]), e["a"].ref, "s", round(e["s"]), "Ausf.", round(e["kurz"]), "|", e["nr"], e["name"], "|", e["zref"], e["ziele"], "| gerade", e["gerade"], [round(v) for v in e["p"]])
    for b in n.osm["bruecken"]:
        m = ((b[1] + b[3]) / 2, (b[2] + b[4]) / 2)
        for i, a in enumerate(n.achsen):
            u, v = a.lot(b[1], b[2]), a.lot(b[3], b[4])
            w = a.ab(u[1])[5]["width"] / 2
            lo, hi = sorted((u[2], v[2]))
            if min(u[0], v[0]) < 25 and hi > -w + 2 and lo < w - 2 and 1 < u[1] < a.len - 1:
                nx = [(round(e["s"] - u[1]), e["nr"] or e["name"]) for e in n.ausfahrten() if e["a"] is a and -100 < e["s"] - u[1] < 2600]
                print("B", i, a.ref, "s", round(u[1]), "quer %.1f..%.1f w %.1f" % (lo, hi, w), a.ab(u[1])[5]["osm"].get("maxspeed"), a.ab(u[1])[5]["osm"].get("maxspeed:variable"), nx[:3])
