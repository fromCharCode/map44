#!/usr/bin/env python3
"""Übergänge zwischen Straße und Deck an den Stadtbrücken. Der Datenbau senkt das Gelände unter jedem Deck um rund 12 cm, bis zu
drei Meter über das Deckende hinaus. Quer über der Fahrbahn stand deshalb eine Kante von 5 bis 20 cm. Dieses Werkzeug sucht jede
Stelle, an der ein Fahrweg auf ein Deck wechselt, und schreibt die Sollhöhe des Bodens je Meter Weg nach
godot/assets/bruecken/enden.json. Gelesen wird sie von godot/scripts/bridge_ends.gd.

Aufruf nach jedem Neubau eines Modells, dessen Deckenden sich ändern:
python3 tools/brueckenenden.py <Ordner der Kartendaten> [Ordner der Modelle]
"""
import functools, json, math, os, struct, sys
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
DATEN = sys.argv[1]
MODELLE = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HIER, "..", "godot", "assets", "models", "bruecken")
ZIEL = os.path.join(HIER, "..", "godot", "assets", "bruecken", "enden.json")
# Brücke: Kachel, Kennungen der Kartendatei, falls deren Deck stehen bleibt (sonst zählt der Belag des Modells)
BRUECKEN = {"nossener": ("408_5654", []), "nossener_zwickauer": ("408_5654", []), "loebtauer_nord": ("408_5654", []), "loebtauer_sued": ("408_5654", []), "loebtauer_rampe": ("408_5656", []),
            "loebtauer_strasse": ("408_5654", ["DESNATPU10001ukh"]), "hamburger": ("408_5656", ["DESNATPU10001Rx1", "fill:150287846"]),
            "froebelstrasse": ("408_5656", ["DESNATP1gB0001EB"])}
# Teile derselben Fahrbahn: An ihrer Naht endet kein Deck
NAHT = {"loebtauer_sued": ["loebtauer_suedrampe"]}
# Rampenkopf in Blasewitz: Die Platte vor dem Blauen Wunder steht als SLABS in elb_bridges_city.gd, hier ihre Fahrbahn (x, Höhe, z). Nur der
# genannte Weg endet am Boden, zur Brücke hin schließt das Modell an
PLATTEN = {"blasewitz": ("416_5656", 215904058, [[[5489.74, 4.65, -161.913], [5485.49, 4.66, -159.379]], [[5486.45, 4.65, -167.27], [5482.27, 4.66, -164.778]],
                                                 [[5484.4, 4.65, -170.607], [5480.27, 4.66, -168.141]]])}
# Mulden in der Querstraße dicht an einem Deck (Kachel, Weg, Mitte x/z, halbe Länge, größte Tiefe): Vor der Fröbelstraße fehlen im Gelände
# auf 3 m bis 20 cm unter der rechten Spur
MULDEN = [("408_5656", 175548740, (-1804.3, -67.5), 6.0, 0.25)]
BELAG = {"asphalt", "asphalt_alt", "radweg"}
KEIN = {"footway", "path", "cycleway", "steps", "track", "pedestrian"}
VOLL = 4.0                     # so weit vor der Deckkante liegt der Boden genau auf Straßenhöhe
AUS = 9.0                      # auf dieser Länge läuft er danach in das Gelände aus
INNEN = 1.7                    # so weit hinter der Kante ebenso: Netz und Kollision mitteln über einen Meter
# Hinter diesen Deckkanten ist der Boden stärker abgetragen (keller()), am Südende liegt die Kante dazu schräg zum Raster. Dort bleibt er
# weiter hinein auf Straßenhöhe
INNEN_R = {"loebtauer_rampe": 2.2, "loebtauer_sued": 3.2}
TIEF = 8.0                     # bis hierhin hinter der Kante ragt er nicht durch den Belag
# Überleitung an der Zwickauer Straße: Der Datenbau hielt sie bis zur Fahrbahn hinter der Kreuzung für eine Brücke, ihre Füllplatte
# lag in Fetzen 17 bis 20 cm über dem Boden. Die Platte entfällt (elb_bridges_city.gd), der Boden trägt die Straße
FLACH = {("nossener_zwickauer", 1190251235): 36.0}
# Nordrampen der Löbtauer Brücke: Fahrbahn, Kappen und Stützwände gehören zu den Modellen loebtauer_nord und loebtauer_rampe. Weg,
# Stützwand rechts und links der Achse (Meter nach Osten und Westen), bis zu dieser z-Koordinate. Südrampen (loebtauer_suedrampe): Beide
# Fahrbahnen liegen auf einem Damm, eine Wand steht nur außen. Dort läuft die Böschung des Rasters bis 10 m neben der Achse, gemessen wird
# die Umgebung deshalb weiter außen (um)
KELLER = [dict(weg=1258071477, ost=4.11, west=4.61, bis=244.5), dict(weg=1258071480, ost=4.01, west=4.86, bis=245.0),
          dict(weg=4074430, ost=None, west=5.22, bis=980.0, um=(9.2, 9.8, 10.4, 11.0)), dict(weg=156762128, ost=4.07, west=None, bis=970.0, um=(9.2, 9.8, 10.4, 11.0))]
HINTER = 2.3                                # so weit hinter der Wandflucht bleibt der Boden unten: Eine Dreieckskante des Geländenetzes liegt quer zur Wand (1,41 m),
                                           # dazu mittelt jeder Netzpunkt über 0,71 m. Mit 1,8 m schauten auf ganzer Länge 5 bis 25 cm hohe Zacken aus der Wand
# Boden vor Widerlagern der Löbtauer Brücke: Punkt auf der Wandflucht, Richtung ins Freie, Vorderwand als (quer, vor) von links nach rechts, Bereich quer, Länge
FRONT = [dict(kachel="408_5654", p=(-1692.86, 916.82), r=(-.7537, -.6572), wand=((-4.7, 3.3), (-2.0, 2.9), (1.8, 2.4), (5.4, 1.85), (7.9, 1.4), (11.8, .8)), quer=(-9.0, 14.0), bis=14.5),
         dict(kachel="408_5654", p=(-1740.3, 246.5), r=(.08, 1.0), wand=((-4.4, .5), (4.4, .5)), quer=(-4.7, 4.7), bis=4.5)]
FUSS = 3.0                                 # so weit hinter dem Rampenfuß bleibt der Boden dicht unter dem Belag, siehe keller()
# Stützmauern und Glaswände der Karte an diesen Rampen: Anfangspunkt und Zahl der Punkte
WEG = {"408_5654": [([-1628.72, 961.75], 7), ([-1696.17, 919.1], 7), ([-1800.8, 200.0], 3), ([-1782.0, 243.0], 4), ([-1752.5, 200.0], 7), ([-1736.3, 243.8], 7), ([-1790.8, 244.1], 4), ([-1799.5, 200.9], 2)],
       "408_5656": [([-1805.1, 180.8], 2), ([-1791.0, 200.0], 2), ([-1766.3, 138.6], 4), ([-1743.1, 200.0], 3), ([-1799.8, 200.0], 2)]}


@functools.lru_cache(None)
def karte(kachel):
    return json.load(open(os.path.join(DATEN, "tiles", kachel, "city.json")))


def modellbelag(name):
    """Fahrbahnflächen eines Modells in Spielkoordinaten"""
    meta = json.load(open(os.path.join(MODELLE, name + ".json")))
    a = math.radians(meta["yaw_deg"])
    b = open(os.path.join(MODELLE, name + ".glb"), "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    roh = b[28 + n:]

    def feld(i, typ, k):
        f = j["accessors"][i]
        v = j["bufferViews"][f["bufferView"]]
        return np.frombuffer(roh, typ, f["count"] * k, v.get("byteOffset", 0) + f.get("byteOffset", 0)).reshape(-1, k)
    T = []
    for nd in j["nodes"]:
        if "mesh" not in nd or nd["name"].split("_")[0].isupper():
            continue
        for p in j["meshes"][nd["mesh"]]["primitives"]:
            if j["materials"][p["material"]]["name"] in BELAG:
                v = feld(p["attributes"]["POSITION"], np.float32, 3) + np.array(nd.get("translation", [0, 0, 0]))
                i = feld(p["indices"], {5123: np.uint16, 5125: np.uint32}[j["accessors"][p["indices"]]["componentType"]], 1)[:, 0]
                w = np.stack([meta["x"] + math.cos(a) * v[:, 0] + math.sin(a) * v[:, 2], v[:, 1] + meta.get("y", 0), meta["z"] - math.sin(a) * v[:, 0] + math.cos(a) * v[:, 2]], 1)
                T.append(w[i].reshape(-1, 3, 3))
    return np.concatenate(T)


class Deck:
    def __init__(self, T):
        self.T, self.F = T, {}
        for i, t in enumerate(T):
            for a in range(int(t[:, 0].min() // 4), int(t[:, 0].max() // 4) + 1):
                for b in range(int(t[:, 2].min() // 4), int(t[:, 2].max() // 4) + 1):
                    self.F.setdefault((a, b), []).append(i)

    def hoehe(self, x, z, y0):
        """oberste Fläche höchstens 1 m neben der Straßenhöhe y0, sonst None"""
        f = self.F.get((int(x // 4), int(z // 4)))
        if f is None:
            return None
        a, b, c = self.T[f, 0], self.T[f, 1], self.T[f, 2]
        d = (b[:, 0] - a[:, 0]) * (c[:, 2] - a[:, 2]) - (c[:, 0] - a[:, 0]) * (b[:, 2] - a[:, 2])
        d = np.where(np.abs(d) < 1e-9, np.nan, d)
        u = ((x - a[:, 0]) * (c[:, 2] - a[:, 2]) - (c[:, 0] - a[:, 0]) * (z - a[:, 2])) / d
        v = ((b[:, 0] - a[:, 0]) * (z - a[:, 2]) - (x - a[:, 0]) * (b[:, 2] - a[:, 2])) / d
        y = a[:, 1] + u * (b[:, 1] - a[:, 1]) + v * (c[:, 1] - a[:, 1])
        m = (u >= -1e-4) & (v >= -1e-4) & (u + v <= 1.0001) & (np.abs(y - y0) < 1.0)
        return float(y[m].max()) if m.any() else None


class Linie:
    """Fahrweg, über seine Enden hinaus um die am wenigsten abknickenden Nachbarn verlängert"""
    def __init__(self, strassen, r):
        P = [p[:3] for p in r["pts"]]
        self.vor = 0.0
        for ende in (0, 1):
            weit, zuletzt = 0.0, r["id"]
            while weit < 60.0:
                a, b = (np.array(P[1]), np.array(P[0])) if ende == 0 else (np.array(P[-2]), np.array(P[-1]))
                d = (b - a)[:2] / max(np.hypot(*(b - a)[:2]), 1e-6)
                best = None
                for q in strassen:
                    if q["id"] == zuletzt or q["cls"] in KEIN:
                        continue
                    for g in (q["pts"], q["pts"][::-1]):
                        if math.hypot(g[0][0] - b[0], g[0][1] - b[1]) < 0.3:
                            e = np.array(g[1][:2]) - np.array(g[0][:2])
                            k = float(e @ d) / max(np.hypot(*e), 1e-6)
                            if k > 0.85 and (best is None or k > best[0]):
                                best = (k, q["id"], [p[:3] for p in g[1:]])
                if best is None:
                    break
                l = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip([list(b)] + best[2][:-1], best[2]))
                weit, zuletzt = weit + l, best[1]
                if ende == 0:
                    P, self.vor = best[2][::-1] + P, self.vor + l
                else:
                    P = P + best[2]
        self.p = np.array(P, float)
        self.l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(self.p[:, :2], axis=0).T))])

    def bei(self, s):
        x, z, y = (float(np.interp(s, self.l, self.p[:, i])) for i in range(3))
        a, b = (np.array([np.interp(min(max(s + e, 0), self.l[-1]), self.l, self.p[:, i]) for i in range(2)]) for e in (-0.5, 0.5))
        t = (b - a) / max(np.hypot(*(b - a)), 1e-6)
        return np.array([x, z]), y, np.array([-t[1], t[0]])


def enden(name, deck, strassen, boden):
    for r in strassen:
        if r["cls"] in KEIN:
            continue
        p = np.array([q[:2] for q in r["pts"]], float)
        lo, hi = deck.T[:, :, [0, 2]].min((0, 1)) - 3, deck.T[:, :, [0, 2]].max((0, 1)) + 3
        if not ((p.max(0) > lo) & (p.min(0) < hi)).all():
            continue
        L = Linie(strassen, r)
        s0, s1 = L.vor, L.vor + float(np.hypot(*np.diff(p, axis=0).T).sum())
        quer = [-0.35 * r["width"], 0.0, 0.35 * r["width"]]

        def da(s, q):
            c, y, n = L.bei(s)
            return deck.hoehe(*(c + n * q), y)
        alt, funde = None, []
        for s in np.arange(s0, s1, 0.2):
            neu = da(s, 0.0) is not None
            if alt is not None and neu != alt:
                aussen = -1 if neu else 1                      # Richtung vom Deck weg
                c, y, n = L.bei(s)
                if abs(boden(*(c + n * 0)) - y) < 1.0:
                    kante = []
                    for q in quer:                             # die Kante liegt oft schräg zur Straße
                        gut = [x for x in np.arange(s - 4.0, s + 4.0, 0.05) if (da(x, q) is None) != (da(x + 0.05, q) is None) and (da(x + 0.05, q) is not None) == neu]
                        kante.append(min(gut, key=lambda x: abs(x - s)) if gut else s)
                    if funde and abs(funde[-1][2][1] - kante[1]) < 3.0:      # Lücke im Belag dicht an der Kante: die äußere zählt
                        innen = funde.pop()
                        if innen[4] < 0:
                            kante, aussen = innen[2], -1
                    funde.append((r, L, kante, quer, aussen))
            alt = neu
        yield from funde


res = {}
for name, (kachel, ids) in list(BRUECKEN.items()) + [(n, (p[0], None)) for n, p in PLATTEN.items()]:
    ordner = os.path.join(DATEN, "tiles", kachel)
    stadt = karte(kachel)
    H = np.memmap(os.path.join(ordner, "terrain.f32"), np.float32, "r").reshape(2000, 2000)
    e, nn = (int(x) for x in kachel.split("_"))
    x0, z0 = e * 1000 - 411000, 5656200 - (nn + 2) * 1000
    boden = lambda x, z: float(H[min(max(int(z - z0), 0), 1999), min(max(int(x - x0), 0), 1999)])
    if ids is None:
        R = np.array(PLATTEN[name][2])
        T = np.array([d for a, b in zip(R[:-1], R[1:]) for d in ((a[0], a[1], b[1]), (a[0], b[1], b[0]))])
    elif ids:
        T = np.concatenate([np.array(m[k], float).reshape(-1, 3, 3) for m in stadt["bridge_meshes"] if m.get("id") in ids for k in ("top", "top_conc") if m.get(k)])
    else:
        T = np.concatenate([modellbelag(n) for n in [name] + NAHT.get(name, [])])
    deck = Deck(T)
    for r, L, kante, quer, aussen in enden(name, deck, stadt["roads"], boden):
        if ids is None and r["id"] != PLATTEN[name][1]:
            continue
        schraeg = (kante[2] - kante[0]) / (quer[2] - quer[0])
        k = kante[1]
        flach = FLACH.get((name, r["id"]), 9.0 if ids is None else VOLL)
        # Deck gegen Straßenlinie an der Kante: mittlere Höhe und Quergefälle
        ab = []
        for q in quer:
            c, y, n = L.bei(k + schraeg * q - aussen * 0.3)
            d = deck.hoehe(*(c + n * q), y)
            ab.append(0.0 if d is None else d - y)
        hoch, neig = float(np.median(ab)), (ab[2] - ab[0]) / (quer[2] - quer[0])
        neig = 0.0 if abs(neig) > 0.06 else neig
        P = []
        for u in np.arange(-TIEF, flach + AUS + 0.01, 1.0):    # u: Abstand vor der Kante
            s = k + aussen * u
            if s < 0 or s > L.l[-1]:
                continue
            c, y, n = L.bei(s)
            f = 1.0 - min(max(u / (VOLL + AUS), 0.0), 1.0)
            if u < -INNEN_R.get(name, INNEN):
                d = deck.hoehe(*c, y)
                P.append([c[0], c[1], y + hoch if d is None else d, 2.0, neig])
            else:
                w = min(max((u - flach) / AUS, 0.0), 1.0)
                rand = min(c[0] - x0, x0 + 2000 - c[0], c[1] - z0, z0 + 2000 - c[1])
                g = min(max((rand - 0.6) / 3.0, 0.0), 1.0)     # am Kachelrand bleibt die Höhe der Nachbarkachel
                h = y + hoch * f
                if ids is None and 0 < u < VOLL + AUS:                       # die Platte liegt waagerecht, die Straße steigt an: als Kuppe ausrunden
                    v, lang = 1.0 - f, VOLL + AUS
                    y1, m1 = L.bei(k + aussen * lang)[1], (L.bei(k + aussen * (lang + 1))[1] - L.bei(k + aussen * lang)[1]) * lang
                    h = (2 * v**3 - 3 * v * v + 1) * (L.bei(k)[1] + hoch) + (3 * v * v - 2 * v**3) * y1 + (v**3 - v * v) * m1
                d = deck.hoehe(*c, y) if u < 0 else None
                h = h if d is None else min(h, d)               # knickt der Belag an der Kante, folgt der Boden dem Deck
                P.append([c[0], c[1], h - 0.012, (1.0 - w * w * (3 - 2 * w)) * g * g * (3 - 2 * g), neig * f])
        if aussen < 0:                                         # Punkte immer in Richtung der Straßenlinie
            P.reverse()
        breit, tief = r["width"] / 2 + 0.4, 1.0
        res.setdefault(kachel, []).append({"m": "" if ids is None else name, "w": r["id"], "h": round(breit, 2), "t": tief, "k": round(schraeg, 3),
                                           "p": [[round(p[0], 2), round(p[1], 2), round(p[2], 3), round(p[3], 3), round(p[4], 4)] for p in P]})
        c, y, n = L.bei(k)
        print(f"{name:20s} {r['id']:11d} {r['name'][:18]:18s} Kante ({c[0]:.0f}, {c[1]:.0f}) schräg {schraeg:+.2f}  Deck gegen Straße {hoch:+.3f}, quer {neig:+.3f}  Boden gegen Straße {boden(*c) - y:+.2f}  Punkte {len(P)}")
for kachel, weg, mitte, lang, tief in MULDEN:
    strassen = karte(kachel)["roads"]
    r = next(q for q in strassen if q["id"] == weg)
    L = Linie(strassen, r)
    s0 = min(np.arange(0, L.l[-1], 0.1), key=lambda s: float(np.hypot(*(L.bei(s)[0] - np.array(mitte)))))
    P = []
    for u in np.arange(-lang, lang + 0.01, 1.0):
        c, y, n = L.bei(s0 + u)
        g = min((lang - abs(u)) / 3.5, 1.0)
        P.append([round(c[0], 2), round(c[1], 2), round(y - 0.012, 3), round(g * g * (3 - 2 * g), 3), 0.0])
    res.setdefault(kachel, []).append({"m": "", "w": weg, "h": round(r["width"] / 2 - 0.2, 2), "t": tief, "k": 0.0, "p": P})
mauerlage = {}
# Boden unter der Löbtauer Brücke: Das Höhenraster ist unter dem Deck nur geschätzt und fällt dort schon 10 m vor der Ufermauer auf
# das Flussbett ab. Im Luftbild (2024) reicht die Ebene bis an die Mauer, und diese läuft 27 m weiter nach Norden als in der Karte.
# Dort weitet sie sich zu einer kleinen gepflasterten Fläche und knickt bei z = 489 unter das Deck ab (das Stück darunter ist
# angenommen). Höhe: Rand der Ebene im Raster
res["auffuellen"] = {"408_5654": [{"p": [[-1733.0, 489.3], [-1718.5, 489.3], [-1719.7, 493.2], [-1721.0, 500.0], [-1721.1, 516.0], [-1718.9, 545.8],
    [-1723.1, 550.9], [-1720.2, 553.2], [-1726.0, 556.0], [-1733.0, 556.0]], "y": 6.5}]}
mauerlage.setdefault("408_5654", []).append({"a": [-1718.31, 556.06], "n": 5, "pts": [[-1718.31, 556.06], [-1718.79, 554.29], [-1723.06, 550.93],
    [-1718.92, 545.83], [-1721.12, 515.95], [-1721.0, 500.0], [-1719.7, 493.2], [-1718.5, 489.3], [-1729.5, 489.2]]})
# Einschnitt im Ostufer der Weißeritz für Sockel, Wangen und Nische am Pfeiler O 38 (tools/blender/bruecken/build_loebtauer.py): Das
# Höhenraster überbrückt das Ufer unter dem Deck geradlinig und liegt dort bis 2,7 m über dem Sockel. a läuft am Ufer, b in die Böschung
def einschnitt(H, x0, z0):
    aus = []
    for z in range(270, 296):
        for x in range(-1756, -1732):
            q = np.array([x + .5 + 1741.16, z + .5 - 278.36])
            a, b = q @ [.059, .994], q @ [.995, -.097]
            w = min(1.0, (a + 3.5) / 3, (10.5 - a) / 3)                   # läuft neben dem Bauteil auf 3 m aus
            if w <= 0:
                continue
            y = max(-.4, 1.05 + b * .93) if b < 4.5 else 5.24 + (b - 4.5) * 1.4
            if .8 < a < 6.3 and -.5 < b < 3.7:
                y = .95
            h = float(H[z - z0, x - x0])
            if h - y > .05:
                aus += [x - x0, z - z0, round(h + (y - h) * w, 2)]
    return aus


def keller(H, x0, z0, strassen):
    """Boden unter und neben den Nordrampen: Im Raster liegt er auf Fahrbahnhöhe und läuft neben den Stützwänden als Böschung aus. Unter
    dem Modell bleibt er einen halben Meter unter der Fahrbahn, neben den Wänden auf Höhe der Umgebung. Es wird nur abgetragen.
    Hinter dem Rampenfuß bleibt er zunächst stehen: Netz und Kollision mitteln über einen Meter, ein tiefer Boden dicht hinter der
    Deckkante zog die Straße davor um 6 cm herunter. Für die 7 cm unter dem Belag sorgt dort BridgeEnds"""
    aus = []
    for k in KELLER:
        r = next((q for q in strassen if q["id"] == k["weg"]), None)
        if r is None:
            continue
        um = k.get("um", (5.8, 6.3, 6.8, 7.3))
        P = np.array([p[:3] for p in r["pts"]], float)
        P = P[np.argsort(P[:, 1])]
        l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))])
        st = np.arange(0.0, l[-1] + .01, .5)
        A = np.stack([np.interp(st, l, P[:, i]) for i in range(3)], 1)
        d = np.gradient(A[:, :2], axis=0)
        d /= np.hypot(*d.T)[:, None]
        o = np.stack([d[:, 1], -d[:, 0]], 1)                   # nach Osten (der Weg läuft hier nach Süden)
        h = lambda q: H[np.clip((q[:, 1] - z0).astype(int), 0, 1999), np.clip((q[:, 0] - x0).astype(int), 0, 1999)].astype(float)
        G = {}
        for sg in (1, -1):                                     # Höhe der Umgebung je Seite, über 8 m geglättet
            roh = np.median([h(A[:, :2] + o * sg * w) for w in um], 0)
            G[sg] = np.array([np.median(roh[max(i - 8, 0):i + 9]) for i in range(len(st))])
            if "um" not in k:
                G[sg] = np.minimum(G[sg], 6.42 if k["weg"] == 1258071480 else 6.2)
        a, b = A.min(0), A.max(0)
        dz = 12 if "um" in k else 1                            # die Südrampen laufen schräg zum Raster
        for z in range(int(a[1] - dz), int(b[1] + dz + 1)):
            for x in range(int(a[0] - 12), int(b[0] + 12)):
                q = np.array([x + .5, z + .5])
                if not (0 <= x - x0 < 2000 and 0 <= z - z0 < 2000) or q[1] > k["bis"]:
                    continue
                i = int(np.argmin(np.hypot(*(A[:, :2] - q).T)))
                v = q - A[i, :2]
                e, lg = float(v @ o[i]), float(v @ d[i])
                sg = 1 if e > 0 else -1
                rand = k["ost"] if sg > 0 else k["west"]
                if "um" in k and rand is not None and i == 0 and -5.6 < lg <= -.8 and rand - HINTER < abs(e) < 10.5:
                    # neben den Flügelmauern des Widerlagers davor: Hier stand der Rest des Damms als 5 m hoher Klotz
                    if float(H[z - z0, x - x0]) - G[sg][0] > .12:
                        aus += [x - x0, z - z0, round(float(G[sg][0]), 2)]
                    continue
                if abs(lg) > .8 or abs(e) > (3.85 if rand is None else 10.5 if "um" in k else rand + (6.0 if sg < 0 and k["weg"] == 1258071477 else 3.2)):
                    continue
                m = (e + 5) / 10
                y, ab = A[i, 2] - .5, .03
                if abs(e) < 3.85:
                    if P[0, 1] < 199 and st[i] < FUSS:           # in der Kachel mit z = 200 am Anfang läuft die Rampe weiter
                        continue
                    if "um" in k:                              # Südrampen: am südlichen Ende, der Damm liegt nirgends unter der Umgebung
                        if st[i] > l[-1] - FUSS:
                            continue
                        if rand is not None and abs(e) > rand - HINTER:       # dicht hinter der Stützwand schaute das gemittelte Netz sonst in Zacken heraus
                            u, hier = min((l[-1] - FUSS - st[i]) / 6.0, 1.0), float(H[z - z0, x - x0])
                            y = min(y, hier + (min(G[sg][i], hier) - hier) * u * u * (3 - 2 * u))
                    else:
                        y = min(y, G[-1][i] * (1 - m) + G[1][i] * m)
                else:                                          # neben der Wand: am Rampenfuß nicht über die Kappe
                    f = A[i, 2] + .08 + max(abs(e) - 5, 0) * .15
                    y, ab = (f, .02) if f < G[sg][i] else (G[sg][i], .12)
                    if "um" in k:                              # Südrampen: Zum Fuß hin bleibt die Böschung neben der Wand stehen, sie trägt die Straße davor
                        u, hier = min(max((l[-1] - FUSS - st[i]) / 6.0, 0.0), 1.0), float(H[z - z0, x - x0])
                        y, ab = min(f, hier + (y - hier) * u * u * (3 - 2 * u)), .02
                if float(H[z - z0, x - x0]) - y > ab:
                    aus += [x - x0, z - z0, round(float(y), 2)]
    return aus


def front(H, x0, z0, kachel):
    """Boden vor einem Widerlager: Das Höhenraster läuft unter dem Deck als Schräge vom Damm hinunter, 5 m Höhe auf 8 m Länge. Neben dem Deck
    bricht sie senkrecht ab, sie ist also beim Füllen der Fläche unter dem Deck entstanden. Fotos der Auffahrt Ost zeigen eine freie Wand auf
    ebenem Boden, im Süden ist das angenommen. Der Boden verbindet jetzt das Gelände links, rechts und am Ende der Schräge"""
    aus = []
    for f in FRONT:
        if f["kachel"] != kachel:
            continue
        p, r = np.array(f["p"]), np.array(f["r"]) / np.hypot(*f["r"])
        q = np.array([-r[1], r[0]])
        h = lambda s, o: float(H[int((p + r * s + q * o)[1] - z0), int((p + r * s + q * o)[0] - x0)])
        l, m = f["quer"]
        glatt = lambda s, o: float(np.median([h(s + d, o) for d in (-1, 0, 1)]))
        eben = lambda s, o: glatt(max(s, 1.5), l) * (m - o) / (m - l) + glatt(max(s, 1.5), m) * (o - l) / (m - l)
        a = f["bis"] + 8
        for z in range(int(p[1] - a), int(p[1] + a)):
            for x in range(int(p[0] - a), int(p[0] + a)):
                v = np.array([x + .5, z + .5]) - p
                s, o = float(v @ r), float(v @ q)
                vorn = float(np.interp(o, *np.array(f["wand"]).T))
                if not (l < o < m and vorn - HINTER < s < f["bis"]):
                    continue
                u = min(max((s - vorn) / (f["bis"] - vorn), 0.0), 1.0)
                y = eben(s, o) + (glatt(f["bis"], o) - eben(f["bis"], o)) * u
                if float(H[z - z0, x - x0]) - y > .04:
                    aus += [x - x0, z - z0, round(y, 2)]
    return aus


res["abgraben"] = {}
for kachel, x0, z0 in (("408_5654", -3000, 200), ("408_5656", -3000, -1800)):
    H = np.memmap(os.path.join(DATEN, "tiles", kachel, "terrain.f32"), np.float32, "r").reshape(2000, 2000)
    cut = keller(H, x0, z0, karte(kachel)["roads"])
    print(f"Boden unter den Rampen in {kachel}: {len(cut) // 3} Zellen, tiefste {min(cut[2::3]):.2f}")
    vor = front(H, x0, z0, kachel)
    print(f"  dazu vor den Widerlagern {len(vor) // 3} Zellen")
    res["abgraben"][kachel] = cut + vor + (einschnitt(H, x0, z0) if kachel == "408_5654" else [])
    for a, n in WEG[kachel]:
        w = [q for q in karte(kachel)["barriers"] if len(q["pts"]) == n and np.hypot(q["pts"][0][0] - a[0], q["pts"][0][1] - a[1]) < .1]
        assert len(w) == 1, (kachel, a, len(w))
        mauerlage.setdefault(kachel, []).append({"a": w[0]["pts"][0][:2], "n": n, "pts": []})
res["mauern"] = mauerlage


def krone(linie, x0, z0, bis):
    """Straßenseite einer Terrassenmauer: Zellen von der Mauerachse bis 3,2 m davor, je mit der Bezugszelle auf der Straße in 3,8 m
    Abstand. Die Straße liegt rechts der Laufrichtung, wenn man von oben auf die Karte sieht (z nach Süden)"""
    aus, da = [], set()
    for a, b in zip(linie, linie[1:]):
        a, b = np.array(a, float), np.array(b, float)
        L = np.hypot(*(b - a))
        t = (b - a) / L
        q = np.array([t[1], -t[0]])
        for x in range(int(min(a[0], b[0])) - 4, int(max(a[0], b[0])) + 5):
            for z in range(int(np.floor(min(a[1], b[1]))) - 4, int(max(a[1], b[1])) + 5):
                d = np.array([x + .5, z + .5]) - a
                s, e = d @ t, d @ q
                if not (0 <= s <= L and -.1 < e < 3.2) or x + .5 > bis or (x, z) in da:
                    continue
                r = np.floor(a + t * s + q * 3.8).astype(int)
                da.add((x, z))
                aus += [x - x0, z - z0, int(r[0]) - x0, int(r[1]) - z0]
    return aus


# Rampe Blasewitz des Blauen Wunders: Südmauer (erst Karte, dann BED_WALLS aus elb_bridges_city.gd) bis zur Platte vor dem Deck. Dazu die
# Hinterkante des nördlichen Gehwegs, der dort 80 cm frei über dem Treppenkopf stand
hoch = krone([[5453.46, -137.2], [5479.72, -152.75], [5485.1, -155.5], [5491.0, -158.2]], 5000, -1800, 5486.0)
for x, z in ((5476, -171), (5477, -171), (5476, -172), (5477, -172), (5478, -172), (5476, -173), (5477, -173), (5478, -173), (5479, -173),
             (5477, -174), (5478, -174)):
    hoch += [x - 5000, z + 1800, 5480 - 5000, -169 + 1800]
for x, z in ((5475, -171), (5475, -172), (5475, -173), (5476, -174)):
    hoch += [x - 5000, z + 1800, 5474 - 5000, -170 + 1800]
res["anheben"] = {"416_5656": hoch}
print("Straßenrand an Terrassenmauern:", len(hoch) // 4, "Zellen")
print("Mauern versetzt:", {k: [(m["a"], len(m["pts"])) for m in v] for k, v in mauerlage.items()})
json.dump(res, open(ZIEL, "w"), separators=(",", ":"))
print("geschrieben:", os.path.normpath(ZIEL), os.path.getsize(ZIEL), "Byte")
