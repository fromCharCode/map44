"""Standorte und Bilder der Autobahnbeschilderung (A 4, A 13, A 17) nach StVO, VwV-StVO und RWBA 2000.

    python tools/autobahn_schilder.py            schreibt godot/assets/strasse/autobahn/schilder.json und schilder.png
    python tools/autobahn_schilder.py --neu      holt vorher die OSM-Fakten frisch (tools/autobahn_osm.json)

Belegt aus OSM: Nummern, Namen, Ziele, Schilderbrücken, Kilometrierung (Stationszeichen), Tempolimits, touristische Tafeln.
Entfernungen der Zeichen 453: Straßenrouting (OSRM) bis in die Ortsmitte, abgelegt unter "ferne" in autobahn_osm.json.
Regelabstände, wo OSM keinen Standort kennt: Zeichen 448 1000 m (Dreieck zusätzlich 2000 m), 449 500 m, Baken 300/200/100 m vor
dem Beginn des Ausfädelungsstreifens, 332 an dessen Beginn, 333 in der Trenninselspitze, 453 hinter der Einfahrt.
"""
import json
import math
import sys
import urllib.request
from collections import defaultdict

from shapely.geometry import LineString, Point
from shapely.strtree import STRtree

import autobahn_bilder as B
from autobahn_schilder_netz import OSM, Achse, Netz, rand, schl, utm

ZIEL = OSM.parent.parent / "godot/assets/strasse/autobahn"
HINTEN = 2.2              # Pfosten mindestens so weit hinter dem Belagrand
LUFT = 1.35               # Vorderkante der Schutzplanke bis Pfosten: 0,35 m Planke und 1,0 m Wirkungsbereich
ORTE = {"Görlitz": (51.1528, 14.9872), "Bautzen": (51.1814, 14.4240), "Chemnitz": (50.8323, 12.9253), "Leipzig": (51.3397, 12.3731),
        "Berlin": (52.5170, 13.3889), "Cottbus": (51.7607, 14.3346), "Prag/Praha": (50.0875, 14.4213), "Pirna": (50.9617, 13.9403)}
# Fernziele je Autobahn und Richtung, wie sie in OSM an den Auffahrten stehen (destination der Rampen)
FERN = {("A 4", 1): ["Görlitz", "Berlin"], ("A 4", -1): ["Chemnitz", "Prag/Praha"], ("A 17", 1): ["Prag/Praha", "Pirna"],
        ("A 17", -1): ["Görlitz", "Chemnitz"], ("A 13", 1): ["Berlin", "Cottbus"], ("A 13", -1): ["Görlitz", "Chemnitz"]}
SYM = {"Prag/Praha": "CZ", "Dresden-Flughafen": "flug", "Dresden Flughafen": "flug"}
# Ziele, die in OSM erst hinter der ersten Gabelung der Rampe stehen (destination:lanes der Gegenrichtung und der Rampenäste)
ZIELE = {"81a": ("B 170", ["Dresden-Hellerau", "Dresden-Zentrum", "Zollamt"]), "81b": ("B 97", ["Dresden-Flughafen", "Dresden-Wilschdorf", "Weinböhla"])}
NACHBAR = {"Wilsdruff": (-14567, -1583 + 200), "Pulsnitz": (16345, -11986), "Radeburg": (769, -17805), "Pirna": (9816, 11694)}
BRAUN = {"Radebeul": "stadt", "Bierstadt Radeberg": "bier", "Lessingstadt Kamenz": "buch", "Seidenblumenstadt Sebnitz": "blume", "Schloß Moritzburg": "schloss",
         "Dresden": "stadt", "Militärhistorisches Museum": "museum", "Karl-May-Museum Radebeul": "museum", "Barockgarten Großsedlitz": "schloss",
         "Weißeritztalbahn": "bahn", "Freital Schloss Burgk": "schloss", "Deutsches Hygiene-Museum": "museum", "Dresdner Schwebebahn": "bahn",
         "Schloss Pillnitz": "schloss", "Schloss Weesenstein": "schloss"}
TUNNEL = {"Tunnel Altfranken": "345 m", "Tunnel Dölzschen": "1070 m", "Tunnel Coschütz": "2332 m", "Landschaftstunnel Meuschaer Höhe": "90 m"}
RAST = {"Rasthof Dresdner Tor": ["tank", "essen", "bett"], "Am Nöthnitzgrund": ["p", "wc"], "Am Eichelberg": ["p", "wc"]}


class Bau:
    def __init__(self):
        self.n = Netz()
        self.bilder, self.aus = {}, defaultdict(list)
        self.belegt = defaultdict(list)          # Achse -> [(Station, Seite)]
        self.zahl = defaultdict(int)
        self.brueckenteil, self.schnitt = {}, {}
        self.mauerstelle, self.led_an, self.led_ort = [], [], []
        self.linien = [LineString([q[:2] for q in k["pts"]]) for k in self.n.strassen]
        self.baum = STRtree(self.linien)
        self.wald = STRtree([Point(t[0], t[1]) for t in self.n.baeume])
        self.wand = [LineString(q) for _z, q in self.n.mauern]
        self.wandbaum = STRtree(self.wand)
        self.ferne = self.n.osm.setdefault("ferne", {})
        self.fahrt = self.n.ausfahrten()
        self.ri = {}
        for a in self.n.achsen:                  # +1 = Richtung Görlitz / Prag / Berlin
            p, q = a.p[0], a.p[-1]
            self.ri[id(a)] = 1 if (q[0] > p[0] if a.ref != "A 13" else q[1] < p[1]) else -1

    # --- Lage ---------------------------------------------------------------------------------
    def bild(self, name, machen):
        if name not in self.bilder:
            self.bilder[name] = machen()
        return name

    def frei(self, x, z, y, r, eigen=()):
        """Abstand zum nächsten befestigten Rand anderer Straßen auf gleicher Höhe (negativ = in der Fahrbahn), Brücke darüber?"""
        ab, drueber = 9.0, False
        for i in self.baum.query(Point(x, z).buffer(22)):
            k = self.n.strassen[int(i)]
            if k["cls"].startswith("motorway") and self.n.decke.form:
                l = self.linien[int(i)]
                s = l.project(Point(x, z))
                if hoehe(k, l, s) - y > 3.2 and l.distance(Point(x, z)) - k["width"] / 2 < 5:
                    drueber = True
                continue                         # zählt als gebaute Decke, siehe unten
            l = self.linien[int(i)]
            s = l.project(Point(x, z))
            d = l.distance(Point(x, z))
            # die Decke liegt nicht mittig zur Achse: rechts zählt b, links a
            u, v = l.interpolate(max(s - 0.5, 0)), l.interpolate(min(s + 0.5, l.length))
            rechts = (v.x - u.x) * (z - u.y) - (v.y - u.y) * (x - u.x) > 0
            li, re = rand(k)
            d -= re if rechts else -li
            if d > 9:
                continue
            ky = hoehe(k, l, s)
            if ky - y > 3.2:
                drueber = drueber or d < 5
            elif y - ky < 3.2:
                ab = min(ab, d)
        return min(ab, self.n.decke.abstand(x, z, y)), drueber

    def q(self, a, s):
        key = (id(a), round(s, 1))
        if key not in self.schnitt:
            self.schnitt[key] = (self.n.querschnitt(a, s), a)          # a festhalten, damit die Kennung gültig bleibt
        return self.schnitt[key][0]

    def gegen(self, a, s):
        """Breite des Mittelstreifens zwischen den Belagrändern, höchstens 12"""
        x, z, y, dx, dz, k = a.ab(s)
        return self.n.decke.mittelstreifen(x, z, y, dx, dz, self.q(a, s).li)

    def planke(self, x, z, r=LUFT):
        """Steht der Punkt im Wirkungsbereich einer Schutzplanke? (Mitte der doppelten im Mittelstreifen, Vorderkante der einfachen)"""
        p = Point(x, z)
        return any(self.n.decke.planken[int(i)][1].distance(p) < r for i in self.n.decke.plankenbaum.query(p.buffer(r)))

    def mauer(self, p, q, luft=0.35, dick=None):
        """2 = Mauer, 1 = Zaun auf der Strecke p..q (Tafelbreite samt Blick von der Fahrbahn darauf), sonst 0"""
        l, m = LineString([p, q]), 0
        for i in self.wandbaum.query(l.buffer(luft + 1.6)):
            halb = self.n.mauern[int(i)][0]
            if l.distance(self.wand[int(i)]) < luft + (halb if dick is None else min(halb, dick)):
                m = max(m, 2 if halb else 1)
        return m

    def wandlage(self, a, s):
        """(Abstand vom Belagrand bis zur Ansichtsfläche der nächsten Mauer rechts, halbe Dicke), (99, 0) ohne Mauer"""
        best = (99.0, 0.0)
        for e in (-1.5, 0, 1.5):
            u = min(max(s + e, 0.1), a.len - 0.1)
            x, z, _y, dx, dz, k = a.ab(u)
            re = self.q(a, u).re
            st = LineString([(x - dz * re, z + dx * re), (x - dz * (re + 13), z + dx * (re + 13))])
            for i in self.wandbaum.query(st):
                halb = self.n.mauern[int(i)][0]
                if halb:
                    q = self.wand[int(i)].intersection(st)
                    if not q.is_empty:
                        best = min(best, (st.project(Point(q.geoms[0].coords[0] if hasattr(q, "geoms") else q.coords[0])) - halb, halb))
        return best

    def bis_mauer(self, a, s):
        return self.wandlage(a, s)[0]

    def weg_von_mauer(self, a, s, soll, weite):
        """Nächste Station mit soll Metern bis zur Mauer, sonst die mit dem meisten Platz"""
        k = [(self.bis_mauer(a, s + e), -abs(e), s + e) for i in range(int(weite // 2.5) + 1) for e in {-2.5 * i, 2.5 * i} if 8 < s + e < a.len - 2]
        gut = [q for q in k if q[0] >= soll]
        return max(gut, key=lambda q: q[1])[2] if gut else max(k)[2]

    def fuss(self, a, s):
        """Abstand des Stützenfußes vom Belagrand: hinter der Schutzplanke; hinter eine dünne Lärmschutzwand, der Riegel liegt höher als sie;
        vor einer Stützmauer oder auf einer Brückenkappe notfalls näher"""
        if self.q(a, s).br:
            return 1.3
        flaeche, halb = self.wandlage(a, s)
        if flaeche > HINTEN + 0.75:
            return HINTEN + 0.2
        if halb < 1:
            return max(HINTEN, flaeche + 2 * halb + 0.45)
        return max(1.1, flaeche - 0.45)

    def fuss_drueben(self, a, s):
        """Standort des Fußes rechts neben der Gegenfahrbahn"""
        x, z, y, dx, dz, k = a.ab(s)
        for b in sorted((b for b in self.n.achsen if b is not a), key=lambda b: b.lot(x, z)[0]):
            d, sb, _q = b.lot(x, z)
            if d > 40:
                return None
            bx, bz, by, ex, ez, kb = b.ab(sb)
            if ex * dx + ez * dz > -0.7:
                continue
            # auf der Querachse dieser Fahrbahn bleiben, sonst steht der Riegel schief
            f = self.fuss(b, sb)
            q = -(d + self.q(b, sb).re + f)
            for _ in range(48):
                if self.frei(x - dz * q, z + dx * q, by, 0)[0] >= min(HINTEN, f) - 0.05:
                    return x - dz * q, z + dx * q
                q -= 0.25
        return None

    def ort(self, a, s, seite, hinten):
        x, z, y, dx, dz, k = a.ab(s)
        c = self.q(a, s)
        q = c.re + hinten if seite > 0 else c.li - hinten
        return x - dz * q, z + dx * q, y, math.atan2(dx, dz), k

    def stelle(self, a, s0, halb, weite=70, vorn=None, tief=0.0, streng=False, leit=3):
        """Beste Station um s0 für eine Tafel rechts: frei von Rampen, Brücken, Tunneln und Bäumen, sonst None"""
        best = None
        for i in range(int(weite // 5) + 1):
            for ds in ({0} if i == 0 else {-5 * i, 5 * i}):
                s = s0 + ds
                if not 8 < s < a.len - 2:
                    continue
                x, z, y, g, k = self.ort(a, s, 1, HINTEN + halb + tief)
                kosten = abs(ds) * 0.02
                if self.q(a, s).br or self.q(a, min(s + 6, a.len)).br or self.q(a, max(s - 6, 0)).br:
                    kosten += 60                 # hinter der Kappe ist Luft
                rx, rz = -a.ab(s)[4], a.ab(s)[3]
                for e in (-halb, 0, halb):
                    ab, dr = self.frei(x + rx * e, z + rz * e, y, 0)
                    if ab < HINTEN - 0.15:
                        kosten += 50
                    if self.planke(x + rx * e, z + rz * e):
                        kosten += 12
                    if dr:
                        kosten += 20
                kosten += (0, 2, 30)[self.mauer((x - rx * (halb + 1.6), z - rz * (halb + 1.6)), (x + rx * halb, z + rz * halb))]
                if len(self.n.decke.leitbaum.query(Point(x - rx * halb, z - rz * halb).buffer(4.0), predicate="intersects")):
                    kosten += leit                # nicht neben einen Leitpfosten
                if any(math.dist(q, (x, z)) < halb + 1.5 for q in self.n.notruf):
                    kosten += 25
                for t, w in self.belegt[id(a)]:
                    if abs(t - s) < w:
                        kosten += 8 * (1 - abs(t - s) / w) + 4
                hx, hz = a.ab(s)[3], a.ab(s)[4]
                stoer = 0.0
                for i2 in self.wald.query(LineString([(x, z), (x - hx * 60 - rx * 4, z - hz * 60 - rz * 4)]).buffer(halb + 1.2)):
                    t = self.n.baeume[int(i2)]
                    stoer += 1.5 if math.dist(t[:2], (x, z)) < halb + 2.5 else 0.4
                kosten += min(stoer, 7)
                if best is None or kosten < best[0]:
                    best = (kosten, s)
        if best is None or best[0] > (12 if streng else 45):
            return None
        return best[1]

    def setze(self, art, bild, x, z, y, g, unter, pf, k=None):
        self.aus[kachel(x, z)].append([art, bild, round(x, 2), round(z, 2), round(g, 4), round(y, 2), unter, pf])
        self.zahl[art + ":" + bild.split("_")[0]] += 1

    def tafel(self, a, s0, name, t, unter=1.9, weite=70, frei=45):
        """Große Tafel rechts neben der Fahrbahn auf zwei Pfosten"""
        halb = t.w / 2
        s = self.stelle(a, s0, halb - 0.3, weite)
        if s is None:
            self.zahl["ohne Platz"] += 1
            print("  ohne Platz:", a.ref, round(s0), name)
            return None
        x, z, y, g, k = self.ort(a, s, 1, HINTEN + halb - 0.3)
        self.bilder[name] = t
        if self.mauer((x + math.cos(g) * halb, z - math.sin(g) * halb), (x - math.cos(g) * halb, z + math.sin(g) * halb), 0.2) == 2:
            # Stützmauer oder Lärmschutzwand dicht an der Fahrbahn: neben ihr ist kein Platz, die Tafel hängt an einem Kragarm
            self.bruecke(a, s, [(name, self.q(a, s).re + self.fuss(a, s) - 0.4 - halb, 5.5)], False, f"{name}/{round(s)}")
        else:
            self.setze("t", name, x, z, y, g, unter, 2)
        self.belegt[id(a)].append((s, frei))
        return s

    def klein(self, a, s, name, t, seite=1, unter=1.6, hinten=HINTEN, weite=25, pf=1):
        """Kleine Tafel auf einem Pfosten; links in der Mitte des Mittelstreifens, wo er breit genug ist"""
        if seite < 0:
            for i in range(0, 61, 5):
                for u in {s + i, s - i}:
                    if 8 < u < a.len - 8 and (m := self.gegen(a, u)) >= 2 * HINTEN - 0.2 and not self.q(a, u).br:
                        h = m / 2 if m < 7 else HINTEN + 0.1
                        x, z, y, g, k = self.ort(a, u, -1, h)
                        if self.frei(x, z, y, 0)[0] >= HINTEN - 0.15 and not self.frei(x, z, y, 0)[1] and (m < 7 or not self.planke(x, z)):
                            self.setze("k", self.bild(name, lambda: t), x, z, y, g, unter, pf)
                            return u
            self.zahl["links kein Platz"] += 1
            return None
        s0 = s
        s = self.stelle(a, s, t.w / 2, weite, leit=8 if name.startswith("bake") else 3)
        if s is None:
            self.zahl["klein ohne Platz"] += 1
            if not name.startswith("km"):
                print("  ohne Platz:", a.ref, name, [round(q) for q in a.ab(s0)[:2]])
            return None
        if self.bis_mauer(a, s) < HINTEN + t.w / 2:
            s = self.weg_von_mauer(a, s, HINTEN + t.w / 2 + 0.15, 120 if name.startswith("led") else 20)
            x, z, y, g, k = self.ort(a, s, 1, HINTEN + t.w / 2)
            if name.startswith("km") and (self.bis_mauer(a, s) < HINTEN + t.w / 2 or self.frei(x, z, y, 0)[0] < HINTEN - 0.15):
                self.zahl["km ohne Platz"] += 1      # Wand dicht am Belagrand, dort steht keine Tafel
                return None
        hinten += t.w / 2 - 0.1 if t.w < 1.2 else 0.1
        platz = self.bis_mauer(a, s) - t.w / 2 - 0.1
        if platz < hinten:
            hinten = max(0.42 + t.w / 2, platz)
        x, z, y, g, k = self.ort(a, s, 1, hinten)
        if hinten < HINTEN - 0.15:
            self.mauerstelle.append((name, x, z))
        self.setze("k", self.bild(name, lambda: t), x, z, y, g, unter, pf)
        return s

    def bruecke(self, a, s, tafeln, voll=True, kennung=0):
        """Schilderbrücke (voll) oder Kragarm: tafeln = [(Bild, Mitte quer zur Achse, Unterkante über Fahrbahn)]"""
        if not voll and self.bis_mauer(a, s) < 1.65:
            # der Fuß passt nicht zwischen Planke und Mauer: nächste Stelle, an der er es tut
            s = self.weg_von_mauer(a, s, 1.65, 30)
        x, z, y, dx, dz, k = a.ab(s)
        c = self.q(a, s)
        li, re = c.li, c.re
        g = math.atan2(dx, dz)
        # rechter Fuß so weit außen, dass er keine Rampe trifft
        f = self.fuss(a, s)
        q1 = re + f
        while q1 < re + 24 and self.frei(x - dz * q1, z + dx * q1, y, 0)[0] < min(HINTEN, f) - 0.05:
            q1 += 0.25
        if f < HINTEN - 0.05:
            self.mauerstelle.append((tafeln[0][0], x - dz * q1, z + dx * q1))
        # linker Fuß: im Mittelstreifen nur, wenn beide Belagränder und die Planke weit genug weg sind
        m = self.gegen(a, s)
        q0, eng = li - HINTEN - 0.1, True
        for u in (li - HINTEN - 0.1, li - m / 2):
            if m >= 2 * HINTEN and self.frei(x - dz * u, z + dx * u, y, 0)[0] >= HINTEN - 0.05 and not self.planke(x - dz * u, z + dx * u, LUFT + 0.1):
                q0, eng = u, False
                break
        if not voll:
            q0 = min(b[1] - self.bilder[b[0]].w / 2 for b in tafeln) + 0.4
        p0, p1 = (x - dz * q0, z + dx * q0), (x - dz * q1, z + dx * q1)
        if voll and eng and (drueben := self.fuss_drueben(a, s)):
            # Mittelstreifen zu schmal für eine Stütze: der Riegel überspannt beide Richtungsfahrbahnen
            q0 -= math.dist(p0, drueben)
            p0 = drueben
        eintrag = ["b" if voll else "g", *(round(v, 2) for v in p0 + p1), round(y, 2), round(g, 4), [[b, round(q - q0, 2), u] for b, q, u in tafeln]]
        vor = self.brueckenteil.get(kennung)
        if vor is None or not voll:
            self.brueckenteil[kennung] = eintrag
            if voll:
                self.led_an.append((a, s, kennung, eng))
            self.aus[kachel(x, z)].append(eintrag)
        else:
            # eine Schilderbrücke über beide Richtungsfahrbahnen: ein Riegel vom rechten Fuß hier bis zum rechten Fuß drüben, keine Mittelstützen.
            # Die Tafeln der ersten Richtung behalten ihren Ort, die der zweiten tragen ihre eigene Blickrichtung
            ax, az, bx, bz = *p1, vor[3], vor[4]
            l = math.dist((ax, az), (bx, bz))
            ux, uz = (bx - ax) / l, (bz - az) / l
            lauf = lambda px, pz: round((px - ax) * ux + (pz - az) * uz, 2)
            alt = [[b, lauf(vor[1] + (vor[3] - vor[1]) * w / math.dist(vor[1:3], vor[3:5]), vor[2] + (vor[4] - vor[2]) * w / math.dist(vor[1:3], vor[3:5])), u] for b, w, u in vor[7]]
            neu = [[b, lauf(x - dz * q, z + dx * q), round(u + y - vor[5], 2), round(g, 4)] for b, q, u in tafeln]
            vor[1:5] = [round(v, 2) for v in (ax, az, bx, bz)]
            vor[7] = alt + neu
        self.zahl["Schilderbrücke" if voll else "Kragarm"] += 1
        self.belegt[id(a)].append((s, 60))

    # --- Inhalt -------------------------------------------------------------------------------
    def gerade(self, e):
        fern = FERN[(e["a"].ref, self.ri[id(e["a"])])]
        if e["a"].ref == "A 4" and self.ri[id(e["a"])] > 0 and e["s"] > 14700:
            fern = ["Görlitz", "Bautzen"]        # hinter dem Dreieck Dresden-Nord liegt Berlin nicht mehr an der A 4
        g = [q for q in e["gerade"]]
        if len(g) < 2:
            n = [q for q in self.fahrt if q["nr"] and q["a"] is e["a"] and q["s"] > e["s"] + 300]
            g = [q for q in fern if q not in g] + (g or ([min(n, key=lambda q: q["s"])["name"]] if n else []))
        return g[:3]

    def ziele(self, e):
        ref, z = ZIELE.get(e["nr"], (e["zref"], e["ziele"]))
        return ref.split(";")[0], [q for q in z][:4]

    def ferne_km(self, x, z, dx, dz, orte):
        """Straßenkilometer von hier bis zur Ortsmitte (OSRM), je Standort einmal abgefragt"""
        fehlt = [o for o in orte if f"{round(x, -1)},{round(z, -1)},{o}" not in self.ferne]
        if fehlt:
            la, lo = geo(x, z)
            ziel = ";".join(f"{ORTE[o][1]},{ORTE[o][0]}" for o in fehlt)
            kurs = round(math.degrees(math.atan2(dx, -dz))) % 360
            u = (f"https://router.project-osrm.org/table/v1/driving/{lo:.6f},{la:.6f};{ziel}?sources=0&annotations=distance"
                 f"&bearings={kurs},25{';' * len(fehlt)}")
            r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "road-sign-study/1.0"}), timeout=60))
            for o, d in zip(fehlt, r["distances"][0][1:]):
                self.ferne[f"{round(x, -1)},{round(z, -1)},{o}"] = round(d / 1000)
        return [self.ferne[f"{round(x, -1)},{round(z, -1)},{o}"] for o in orte]

    # --- Ausfahrten ---------------------------------------------------------------------------
    def bruecken_je_achse(self):
        """Schilderbrücken aus OSM je Achse: Station, quer von..bis, voll oder Kragarm"""
        je = defaultdict(list)
        for i, x0, z0, x1, z1 in self.n.osm["bruecken"]:
            for a in self.n.achsen:
                u, v = a.lot(x0, z0), a.lot(x1, z1)
                if min(u[0], v[0]) > 25 or not 2 < u[1] < a.len - 2:
                    continue
                k = a.ab(u[1])[5]
                c = self.q(a, u[1])
                li, re = c.li, c.re
                lo, hi = sorted((u[2], v[2]))
                if hi < li + 3 or lo > re - 1 and lo > re + 2:
                    continue
                je[id(a)].append({"s": u[1], "voll": lo < li + 1.5 or hi - lo > 13, "k": k, "id": i})
        return je

    def vba_zone(self, a, s):
        """Verkehrsbeeinflussung laut OSM (maxspeed=signals, maxspeed:variable) bzw. Wikipedia (A 4 zwischen den Dreiecken 77b und 82)"""
        k = a.ab(s)[5]
        o = k["osm"]
        if a.ref == "A 4" and -9600 < k["pts"][0][0] < 3400:
            return True
        return "maxspeed:variable" in o or o.get("maxspeed") == "signals"

    def anzeige(self, a, s):
        """Gezeigter Wert: beschildertes Tempo des Abschnitts, auf signalgesteuerten Strecken 120, vor freier Strecke dunkel"""
        o = a.ab(s + 30)[5]["osm"]
        v = o.get("maxspeed", "none")
        return 120 if v == "signals" else int(v) if v in ("80", "100", "120") else 0

    def ausfahrt(self, e, bruecken):
        a, s, t = e["a"], e["s"], e["t"]
        ref = {"A 4": "A 4", "A 17": "A 17", "A 13": "A 13"}[a.ref]
        name, nr = e["name"], e["nr"]
        rast = next((r for r in RAST if r == name or r in e["ziele"]), None)
        fertig = set()
        if rast:
            sy = RAST[rast]
            self.tafel(a, t - 1000, f"r_{rast}_1000", B.rast(rast, sy, "1000 m"))
            self.tafel(a, t - 500, f"r_{rast}_500", B.rast(rast, sy, "500 m"))
            self.tafel(a, t + 25, f"r_{rast}_x", B.rast(rast, sy, ""), weite=60)
        else:
            dreieck = name.startswith("Dreieck")
            zref, ziele = self.ziele(e)
            ger = self.gerade(e)
            sym = dict(SYM)
            if self.ri[id(a)] > 0 and a.ref == "A 4" and s < 14000:
                sym["Berlin"] = "flug"           # Flughafensymbol hinter Berlin, bis zur Ausfahrt 81b (OSM destination:symbol)
            elif a.ref == "A 17" and dreieck:
                sym["Dresden"] = "flug"          # so auf dem Foto der Schilderbrücke
            kn = f"{a.ref[2:]}{'v' if self.ri[id(a)] > 0 else 'z'}{nr}"
            nah = sorted((b for b in bruecken if s - 1600 < b["s"] < s + 20 and not b.get("zu")), key=lambda b: s - b["s"])
            n = min(e["nach"]["lanes"], 3)
            # Überkopf an der Ausfahrt
            b = next((b for b in nah if -20 <= s - b["s"] <= 320 and not (0 <= s - b["s"] < 12 and len(nah) > 1 and s - nah[1]["s"] < 320)), None)
            for q in nah:
                if b is not None and s - q["s"] < 320:
                    q["zu"] = True
            if b is not None:
                c = self.q(a, b["s"])
                # Fahrstreifen, die hinter der Ausfahrt weitergehen; der Rest biegt ab
                durch = self.q(Achse(self.n.rampe(e["haupt"])), 40).n if e["haupt"] is not None else self.q(a, min(s + 15, a.len)).n
                durch = max(1, min(durch, c.n))
                ab = c.n - durch
                if zref.startswith("A") and b["voll"]:
                    tz = B.t332o(zref, ziele, sym, True, max(min(ab, 2), 1), c.b)
                else:
                    tz = B.t332(zref, ziele, sym, mittig=True)
                self.bild(f"z_{kn}", lambda: tz)
                # Pfeil über der Mitte der abbiegenden Fahrstreifen, vor deren Beginn über dem Seitenstreifen
                qz = (c.mitte(durch) + c.mitte(c.n - 1)) / 2 if ab else c.R + max((c.re - c.R) / 2, tz.w / 2 - c.b / 2)
                if b["voll"]:
                    tg = B.t332o(ref if not (dreieck and a.ref == "A 17") else "A 4", ger, sym, False, min(durch, 3), c.b)
                    qg = (c.mitte(0) + c.mitte(durch - 1)) / 2
                    eng = qg + tg.w / 2 + 0.25 - (qz - tz.w / 2)
                    if eng > 0:                  # breite Zielangaben: beide Tafeln weichen zu gleichen Teilen aus
                        print("  Tafeln rücken %.2f m auseinander: %s" % (eng, kn))
                        qg, qz = qg - eng / 2, qz + eng / 2
                    self.bild(f"g_{kn}", lambda: tg)
                    self.bruecke(a, b["s"], [(f"g_{kn}", qg, 5.5), (f"z_{kn}", qz, 5.5)], True, b["id"])
                else:
                    self.bruecke(a, b["s"], [(f"z_{kn}", qz, 5.5)], False, b["id"])
                fertig.add(332)
            # Vorwegweiser
            ziel449 = [b for b in nah if not b.get("zu") and 350 < s - b["s"] <= 900 and b["voll"]]
            if ziel449:
                b = min(ziel449, key=lambda b: abs(s - b["s"] - 620))
                b["zu"] = True
                d = "500 m" if s - b["s"] < 760 else "%d m" % (round((s - b["s"] - min(e["kurz"], 250)) / 100) * 100)
                c = self.q(a, b["s"])
                tt = B.t449o(min(c.n, 3), ref, ger, zref, ziele, d, sym)
                self.bild(f"v_{kn}", lambda: tt)
                self.bruecke(a, b["s"], [(f"v_{kn}", (c.L + c.R) / 2, 5.5)], True, b["id"])
            else:
                self.tafel(a, t - 500, f"v_{kn}", B.t449(ref, ger, zref, ziele, "500 m", sym))
            # Ankündigung
            ziel448 = [b for b in nah if not b.get("zu") and 760 < s - b["s"] <= 1600]
            if ziel448:
                b = min(ziel448, key=lambda b: abs(t - b["s"] - 1000) - (300 if not b["voll"] else 0))
                b["zu"] = True
                d = round((t - b["s"]) / 100) * 100
                c = self.q(a, b["s"])
                tt = B.t448(nr, name, "%d m" % (1000 if d == 900 else d))
                self.bild(f"a_{kn}", lambda: tt)
                self.bruecke(a, b["s"], [(f"a_{kn}", c.mitte(c.n - 1), 5.5)], b["voll"], b["id"])
            else:
                # auf Talbrücken ist neben der Kappe kein Platz, dort rückt die Tafel und zeigt die wahre Entfernung
                for d in (1000, 1200, 800):
                    if t - d > 8 and self.tafel(a, t - d, f"a_{kn}", B.t448(nr, name, f"{d} m"), weite=70 if d == 1000 else 90) is not None:
                        break
            if dreieck:
                self.tafel(a, t - 2000, f"a2_{kn}", B.t448(nr, name, "2000 m"))
        # Baken
        for i in (3, 2, 1):
            self.klein(a, t - 100 * i, f"bake{i}", B.bake(i), 1, 0.75, weite=20)
        if not rast and 332 not in fertig:
            self.tafel(a, t + 5, f"z_{kn}", B.t332(zref, ziele, sym), weite=60, frei=20)
        self.insel(e)

    def insel(self, e):
        """Zeichen 333 in der Trenninselspitze hinter der Sperrfläche: erste Stelle, an der beide Pfosten 2 m vom Belag weg sind"""
        ra = Achse(self.n.rampe(e["r"]))
        wahl = None
        for i in range(4, 90):
            d = i * 3.0
            if d > ra.len - 2:
                break
            x, z, y, dx, dz, kr = ra.ab(d)
            q = self.q(ra, d).li
            luecke = self.n.decke.mittelstreifen(x, z, y, dx, dz, q, 16.0)
            if luecke < 1.6:
                continue
            ort = (x - dz * (q - luecke / 2), z + dx * (q - luecke / 2), y, math.atan2(dx, dz))
            # Stützmauer in der Insel: davor bleiben, sonst steckt das Zeichen in ihr oder sie verdeckt es
            px, pz = ort[:2]
            if any(self.mauer((px - dx * v - dz * 1.3, pz - dz * v + dx * 1.3), (px - dx * v + dz * 1.3, pz - dz * v - dx * 1.3), 0.2) == 2 for v in (0, 4, 8, 14)):
                if wahl:
                    break
                continue
            # die Rampe fällt oder steigt weg: vom Hauptstrang aus wäre das Zeichen nicht mehr zu sehen
            if wahl and abs(y - e["a"].ab(e["a"].lot(px, pz)[1])[2]) > 1.0:
                break
            if wahl is None or luecke > wahl[0] + 0.05:
                wahl = (luecke, ort, d)
            if luecke >= 5.3:
                break
        if wahl:
            self.setze("k", self.bild("ausfahrt", B.ausfahrt), *wahl[1], 1.0, 2 if wahl[0] >= 5.2 else 1)        # schmale Insel: ein Pfosten in der Mitte
            if wahl[0] < 5.2:
                print("  schmale Insel: %s %s Lücke %.1f m, %.0f m hinter dem Knoten" % (e["a"].ref, e["nr"] or e["name"], wahl[0], wahl[2]))
                self.mauerstelle.append(("Insel", *wahl[1][:2]))
            return
        self.zahl["333 ohne Platz"] += 1

    # --- Übriges ------------------------------------------------------------------------------
    def kilometer(self):
        for a in self.n.achsen:
            m = sorted((a.lot(x, z)[1], km) for x, z, km in self.n.osm["km"] if a.lot(x, z)[0] < 24)
            da = {}
            for i, (s, km) in enumerate(m):
                da.setdefault((round(km * 2), round(s / 200)), (s, km))
                if i + 1 < len(m):
                    s2, km2 = m[i + 1]
                    n = round(abs(km2 - km) * 2)
                    if n > 1 and abs(abs(km2 - km) * 1000 - (s2 - s)) < 120 * n:
                        for j in range(1, n):
                            kj = km + (km2 - km) * j / n
                            da.setdefault((round(kj * 2), round((s + (s2 - s) * j / n) / 200)), (s + (s2 - s) * j / n, kj))
            if len(m) > 1:                       # über die äußersten bekannten Zeichen hinaus fortschreiben
                for (s, km), (s2, km2) in ((m[0], m[1]), (m[-1], m[-2])):
                    ri = (km2 - km) / max(abs(km2 - km), 0.1) * (1 if s2 > s else -1)
                    v = -1 if s2 > s else 1
                    for j in range(1, 40):
                        sj, kj = s + v * 500 * j, km + v * ri * 0.5 * j
                        if not 0 < sj < a.len or kj < 0 or a.ab(sj)[5]["ref"] != a.ab(s)[5]["ref"]:
                            break
                        da.setdefault((round(kj * 2), round(sj / 200)), (sj, kj))
            letzte = -999
            for s, km in sorted(da.values()):
                if s - letzte < 150:
                    continue
                k = a.ab(s)[5]
                letzte = s
                km = round(km * 2) / 2
                ref = "A 13" if km > 100 else k["ref"]       # die Zählung der A 13 läuft bis auf die gemeinsame Fahrbahn mit der A 4
                self.klein(a, s, f"km_{ref[2:]}_{km:.1f}", B.kilometer(ref, km), 1, 1.0, weite=15)

    def tempo(self):
        for a in self.n.achsen:
            # Einfahrten: dort wird das Limit wiederholt
            ein = sorted(a.st[schl(k["alt"][-1])] for k in self.n.rampen if schl(k["alt"][-1]) in a.st)
            folge, v0 = [], None
            for i, k in enumerate(a.k):
                v = k["osm"].get("maxspeed", "none")
                s = a.st[schl(k["alt"][0])]
                if v != v0:
                    folge.append([s, v])
                    v0 = v
            folge = [f for i, f in enumerate(folge) if i + 1 == len(folge) or folge[i + 1][0] - f[0] > 150]
            alt = "none"
            stellen = []
            for i, (s, v) in enumerate(folge):
                ende = folge[i + 1][0] if i + 1 < len(folge) else a.len
                if v in ("80", "100", "120", "130"):
                    stellen.append((max(s, 12), int(v)))
                    stellen += [(q + 180, int(v)) for q in ein if s + 200 < q + 180 < ende - 100]
                elif v == "none" and alt not in ("none", "signals") and s > 30:
                    stellen.append((s, 0))
                elif v == "signals":
                    for q in [s + 60] + [q + 260 for q in ein if s + 200 < q + 260 < ende - 100]:
                        for seite in (1, -1):
                            self.klein(a, q, "led_120", B.led(120), seite, 2.0, weite=40)
                alt = v
            for s, v in stellen:
                u = self.klein(a, s, f"v_{v}", B.tempo(v), 1, 2.1, weite=120)
                self.klein(a, u if u is not None else s, f"v_{v}", B.tempo(v), -1, 2.1)

    def entfernung(self):
        for a in self.n.achsen:
            ri = self.ri[id(a)]
            ein = sorted(a.st[schl(k["alt"][-1])] for k in self.n.rampen if schl(k["alt"][-1]) in a.st)
            marken = sorted(e["s"] for e in self.fahrt if e["a"] is a and e["nr"])
            je = []
            for m0, m1 in zip([-1] + marken, marken + [a.len]):
                q = [s for s in ein if m0 < s < m1]
                if q and m1 - max(q) > 700:
                    je.append(max(q))
            if a.ref == "A 17" and a.p[0][0] < -8600 and ri > 0:
                je = [1057 - 700] + [q for q in je if q > 800]        # hinter dem Dreieck Dresden-West: Standort aus OSM (DE:453)
            for s in je:
                s += 700
                x, z, y, dx, dz, k = a.ab(s)
                ref = k["ref"] or a.ref
                eu = [("E " + q.strip()[1:].strip()) for q in k["osm"].get("int_ref", "").split(";") if q.strip()]
                andere = []
                if ref == "A 4":
                    haupt = ["Görlitz", "Bautzen"] if ri > 0 else ["Leipzig", "Chemnitz"]
                    if ri > 0 and x < 1100:
                        andere = [("A 13", "Berlin")]
                    elif ri < 0 and x > -8200:
                        andere = [("A 17", "Prag/Praha")]
                elif ref == "A 17":
                    haupt = ["Prag/Praha", "Pirna"] if ri > 0 else ["Leipzig", "Chemnitz"]
                    if ri < 0:
                        andere = [("A 4", "Görlitz")]
                else:
                    haupt = ["Berlin", "Cottbus"] if ri > 0 else ["Chemnitz"]
                    if ri < 0:
                        andere = [("A 4", "Görlitz")]
                km = self.ferne_km(x, z, dx, dz, haupt + [o for _r, o in andere])
                zl = sorted(zip(haupt, km), key=lambda q: -q[1])
                t = B.t453([ref] + eu[:2], zl, [(r, o, d) for (r, o), d in zip(andere, km[len(haupt):])])
                # an der A 4 bei -431 steht sonst 23 m davor ein 6,6 m hoher Baum in der Sichtlinie
                baum = ref == "A 4" and ri < 0 and abs(x + 431) < 25
                self.tafel(a, s + 90 * baum, f"e_{ref[2:]}_{round(s)}_{ri}", t, weite=30 if baum else 150)

    def rampen(self):
        """Zeichen 330.1 am Anfang jeder Auffahrt, 330.2 vor dem Ende jeder Ausfahrt"""
        ende_mw = {schl(k["alt"][-1]) for k in self.n.kanten}
        anfang_mw = {schl(k["alt"][0]) for k in self.n.kanten}
        rand_k = lambda p: max(abs(p[0]), abs(p[1] + 2822)) > 10950 and (abs(p[0]) > 10950 or p[1] < -15750 or p[1] > 10100)
        for k in self.n.rampen:
            for wo, menge, name in ((0, ende_mw, "autobahn_1"), (-1, anfang_mw, "autobahn_2")):
                p = k["alt"][wo]
                # Kachelschnitt: dieselbe Straße geht nebenan weiter, das zeigt die Menge der Endpunkte
                if schl(p) in menge or rand_k(p) or k["name"]:
                    continue
                kette = Achse(self.n.rampe(k)) if wo == 0 else Achse([k])
                s = min(18.0, kette.len * 0.5) if wo == 0 else max(kette.len - 22.0, kette.len * 0.5)
                best = None
                for q in range(-3, 14):
                    sq = s + q * 4 * (1 if wo == 0 else -1)
                    if not 2 < sq < kette.len - 2:
                        continue
                    x, z, y, g, kk = self.ort(kette, sq, 1, HINTEN + 0.15)
                    if self.frei(x, z, y, 0)[0] >= HINTEN - 0.1 and not self.q(kette, sq).br and self.mauer((x + 0.5 * math.cos(g), z - 0.5 * math.sin(g)), (x - 0.5 * math.cos(g), z + 0.5 * math.sin(g)), 0.1) < 2:
                        best = (x, z, y, g)
                        break
                if best:
                    self.setze("k", self.bild(name, lambda: B.autobahn(name[-1] == "2")), *best, 2.0, 1)

    def tunnel(self):
        """Zeichen 327 vor jedem Portal, an dem eine Fahrbahn endet (die Röhren selbst sind keine Straßen der Kacheldaten)"""
        for n, x0, z0, _x1, _z1 in self.n.osm["tunnel"]:
            for a in self.n.achsen:
                if n not in TUNNEL or math.dist(a.k[-1]["alt"][-1][:2], (x0, z0)) > 4:
                    continue
                t = B.tunnel(n, TUNNEL[n])
                s = a.len - 70
                x, z, y, g, k = self.ort(a, s, 1, HINTEN + t.w / 2)
                self.setze("t", self.bild("tunnel_" + n, lambda: t), x, z, y, g, 1.7, 2)
                self.belegt[id(a)].append((s, 40))

    def braun(self):
        for x, z, art, name in self.n.osm["zeichen"]:
            if art != "DE:386.3" or name not in BRAUN:
                continue
            a = min((a for a in self.n.achsen), key=lambda a: a.lot(x, z)[0])
            d, s, q = a.lot(x, z)
            if d < 25:
                self.tafel(a, s, "tour_" + name, B.tourist(name.replace("Schloß", "Schloss").replace("Deutsches ", ""), BRAUN[name]), weite=60)

    def leds(self, a, s, v, kennung):
        """Eine Anzeige über der Mitte jedes Fahrstreifens"""
        c = self.q(a, s)
        self.bild(f"led_{v}", lambda: B.led(v))
        self.bruecke(a, s, [(f"led_{v}", c.mitte(i), 5.4) for i in range(c.n)], True, kennung)
        self.led_ort.append((a, s))

    def alles(self):
        je = self.bruecken_je_achse()
        # Schilderbrücke am Ende der A 17: fehlt in OSM, ist aber durch ein Foto belegt (Commons, „Hinweisschild AD Dresden-West 2“).
        # Der Abstand zur Gabelung ist geschätzt: vier Spuren, und die Gegenfahrbahn schwenkt wie auf dem Bild schon weg,
        # sodass die linke Stütze neben der eigenen Fahrbahn Platz hat
        for e in self.fahrt:
            if e["a"].ref == "A 17" and e["name"].startswith("Dreieck") and not any(0 < e["s"] - b["s"] < 320 for b in je[id(e["a"])]):
                s = e["s"] - 60
                je[id(e["a"])].append({"s": s, "voll": True, "k": e["a"].ab(s)[5], "id": "ad-west"})
        # nächste Ausfahrt zuerst: eine Schilderbrücke gehört der Ausfahrt, zu der sie den kürzesten Weg hat
        for a in self.n.achsen:
            for e in sorted((e for e in self.fahrt if e["a"] is a), key=lambda e: e["s"]):
                self.ausfahrt(e, je[id(a)])
        for a in self.n.achsen:
            for b in je[id(a)]:
                if b.get("zu") or not b["voll"] or not self.vba_zone(a, b["s"]):
                    continue
                v = self.anzeige(a, b["s"])
                self.leds(a, b["s"], v, b["id"])
        # Bögen über beide Richtungen zeigen auch der Gegenrichtung etwas, wenn sie dort nicht schon einen eigenen in der Nähe hat
        for a, s, kennung, beide in [q for q in self.led_an if q[3] and self.brueckenteil[q[2]][7][0][0].startswith("led")]:
            x, z, y, dx, dz, _k = a.ab(s)
            for b in self.n.achsen:
                d, sb, _q = b.lot(x, z)
                if b is a or d > 40 or b.ab(sb)[3] * dx + b.ab(sb)[4] * dz > -0.7 or not self.vba_zone(b, sb):
                    continue
                if not any(c is b and abs(u - sb) < 250 for c, u in self.led_ort):
                    self.leds(b, sb, self.anzeige(b, sb), kennung)
        self.tunnel()
        self.braun()
        self.entfernung()
        self.tempo()
        self.kilometer()
        self.rampen()

    def pruefen(self):
        """Jeder Pfosten und jeder Fuß muss neben allen Fahrbahnen gleicher Höhe stehen"""
        for k, v in self.aus.items():
            for o in v:
                if o[0] in "tk":
                    c, s, w = math.cos(o[4]), -math.sin(o[4]), self.bilder[o[1]].w * 0.31 if o[7] == 2 else 0
                    fuesse = [(o[2] + c * w, o[3] + s * w), (o[2] - c * w, o[3] - s * w)]
                    y, n = o[5], o[1]
                else:
                    fuesse, y, n = [(o[1], o[2]), (o[3], o[4])] if o[0] == "b" else [(o[3], o[4])], o[5], o[7][0][0]
                d = min(self.frei(px, pz, y, 0)[0] for px, pz in fuesse)
                if d < 2.0:
                    grund = next((" (enge Stelle)" for _n, x, z in self.mauerstelle if any(math.dist((x, z), f) < 1.5 for f in fuesse)), " OHNE GRUND")
                    print("  unter 2 m:", k, o[0], n, [round(q) for q in min(fuesse, key=lambda f: self.frei(*f, y, 0)[0])], "Abstand %.2f" % d + grund)

        for k, v in self.aus.items():
            for o in v:
                c, s = math.cos(o[4]), -math.sin(o[4])
                if o[0] in "tk":
                    w = self.bilder[o[1]].w / 2
                    m = self.mauer((o[2] + c * w, o[3] + s * w), (o[2] - c * w, o[3] - s * w), 0.1)
                else:
                    m = max(self.mauer(f, f, 0.25, 0.28) for f in ([(o[1], o[2])] if o[0] == "b" else []) + [(o[3], o[4])])
                if m:
                    print("  in", ("", "Zaun", "Mauer")[m] + ":", k, o[0], o[1] if o[0] in "tk" else o[7][0][0], [round(q) for q in (o[2:4] if o[0] in "tk" else o[3:5])])

    def alte(self):
        """Zeichen und Tafeln der Kacheldaten, die hier ersetzt werden (Schlüssel wie in street_life.gd: ganze Meter)"""
        weg = defaultdict(list)
        from autobahn_schilder_netz import KACHELN
        ax = STRtree([LineString([q[:2] for q in k["pts"]]) for k in self.n.kanten])
        for n in sorted({k["kachel"] for k in self.n.kanten}):
            life = json.loads((KACHELN / n / "city.json").read_text(encoding="utf-8"))["life"]
            for b in life.get("boards", []):
                if b[0] in ("ausf", "vorweg", "ankuend"):
                    i = ax.query_nearest(Point(b[1], b[2]))
                    if len(i) and ax.geometries[int(i[0])].distance(Point(b[1], b[2])) < 24:
                        weg[n].append([math.floor(b[1]), math.floor(b[2])])
            for s in life.get("signs", []):
                for i in ax.query(Point(s[2], s[3]).buffer(20)):
                    k = self.n.kanten[int(i)]
                    if k["cls"] == "motorway" and ax.geometries[int(i)].distance(Point(s[2], s[3])) < k["width"] / 2 + 5 and s[1].split("_")[0] in ("274", "282", "278"):
                        weg[n].append([math.floor(s[2]), math.floor(s[3])])
                        break
        return weg


def kachel(x, z):
    """Kachelname zu Spielkoordinaten (2 × 2 km, benannt nach der Südwestecke in UTM-Kilometern)"""
    return "%d_%d" % (2 * math.floor((x + 411000) / 2000), 2 * math.floor((5656200 - z) / 2000))


def hoehe(k, l, s):
    u = 0.0
    p = k["pts"]
    for a, b in zip(p, p[1:]):
        d = math.dist(a[:2], b[:2])
        if u + d >= s or b is p[-1]:
            f = min(max((s - u) / max(d, 1e-6), 0), 1)
            return a[2] + (b[2] - a[2]) * f
        u += d
    return p[-1][2]


def geo(x, z):
    """Umkehrung von utm() (Newton)"""
    la, lo = 51.05, 13.7
    for _ in range(8):
        a, b = utm(la, lo)
        la += (b - z) / 111200
        lo += (x - a) / 70000
    return la, lo


if __name__ == "__main__":
    b = Bau()
    b.alles()
    b.pruefen()
    atlas, lage = B.packe(b.bilder)
    ZIEL.mkdir(parents=True, exist_ok=True)
    atlas.save(ZIEL / "schilder.png", optimize=True)
    OSM.write_text(json.dumps(b.n.osm, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    d = {"quelle": "© OpenStreetMap-Mitwirkende (ODbL), erzeugt mit tools/autobahn_schilder.py", "atlas": list(atlas.size), "bilder": lage, "kacheln": b.aus, "weg": b.alte()}
    (ZIEL / "schilder.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(atlas.size, len(lage), "Bilder", sum(len(v) for v in b.aus.values()), "Standorte", {k: len(v) for k, v in b.aus.items() if len(v) > 0})
    print(dict(b.zahl))
