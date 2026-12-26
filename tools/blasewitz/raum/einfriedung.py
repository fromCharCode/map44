"""Einfriedungen in Blasewitz: schließt die Lücken, die tools/stadtteile/gaerten.py an breiten und tiefen Villengrundstücken lässt.

    python einfriedung.py <Zwischenordner> <Ordner der Stadtteilgrenzen> <Kachelordner> <DOM1-Packdateien> <belege.json> <haeuser.json>

gaerten.py legt den Zaun nur vor das Haus selbst (Haus höchstens 16 m hinter der Grenze, seitlich höchstens 9 m daneben). In Blasewitz stehen Villen
bis 40 m zurück, und die Grundstücke sind doppelt so breit wie das Haus. Hier läuft der Zaun deshalb an der ganzen Straßenfront und um die Ecke:
Jeder Punkt der Grenze gehört zum nächsten Haus dahinter. Einfahrten und Wege bleiben offen.
Anbauten und Nebengebäude mit eigener Kennung zählen zum eingefriedeten Haus daneben, sonst risse der Zaun vor ihnen ab. Ein freies Ende knickt
zum Haus hin ab (ANNAHME), bis es auf Haus, Weg oder Nachbarzaun trifft, höchstens 12 m weit.
Baumscheiben und andere Inseln im Gehweg unter 60 m² gelten als Gehweg, sonst bekäme jeder Straßenbaum seinen eigenen Zaun.

Eingefriedet wird ein Haus, wenn die Denkmalliste es nennt (belege.json), wenn gaerten.py es schon eingefriedet hat (gemessene Hecke, erschlossene
Straße) oder wenn mindestens drei der fünf nächsten Häuser eingefriedet sind (bei freistehenden zwei) und es ein Wohnhaus oder eine umgenutzte Villa
ohne Laden mit Vorgarten ab 2 m ist.
Grundstücke in aussparen.json gestaltet ein eigenes Modul: Häuser mit den Kennungen unter "gid" bekommen hier keinen Zaun, und kein Zaun der Nachbarn
läuft in den Umriss. Er endet dort ohne Knick zum Haus. Ein Nachbarzaun, der auf der Grenze beginnt, bleibt.
Art und Aussehen je Haus: aussehen.json (nach Foto, Schlüssel Adresse oder Feld "gid"), sonst nach Bauzeit, im Muster je Grundstück verschieden (ANNAHME).
"stuecke" darin sind Abschnitte, die anders aussehen: [Ort, Meter, Bauart, Steinton, Farbe, Hecke], Ort ist "ecke", "links" oder "rechts" (von der
Straße gesehen) oder ein Punkt [x, z] mit Meter als Halbmesser. Die Längen sind aus den Fotos geschätzt (ANNAHME).
"tor" nennt ein Torhaus aus vorgarten.gd (TORE), "pforte" die Stelle [x, z] der Pforte, wenn das Foto sie zeigt.

Schreibt godot/assets/stadtteile/gaerten/<kachel>.json neu (Häuser außerhalb von haeuser.json unverändert) und
godot/assets/models/blasewitz/raum/zaeune_weg.json: Zäune und Mauern der Karte [Nummer, x, z, Teile, Stützmauer]. Vom Zaun an derselben Grenze steht darin,
was von ihm bleibt. Vor einem Haus ohne Foto und ohne Denkmaltext bleibt der Zaun der Karte, und es kommt kein eigener. Mauern ohne Höhe und
Werkstoff zeichnete walls.gd 1,9 m hoch: Je Teil steht unter Stützmauer 0 für einen Sockel mit Zaun, sonst die Höhe der Stützmauer im Hang.
Art 6 ist eine Einfahrt: zwei Torflügel zwischen den beiden Punkten.
Zug: [Kennung, Art, Hecke in dm, Tiefe in dm, [x, z, ...], Aussehen] mit Aussehen = [Bauart, Steinton, Farbe, Tor, x, z der Pforte], siehe vorgarten.gd.
"""
import collections
import json
import re
import sys
import zlib
from pathlib import Path

import cv2
import numpy as np
import shapely
import shapely.ops

HIER = Path(__file__).resolve().parent
WURZEL = HIER / "../../.."
sys.path.insert(0, str(WURZEL / "tools/stadtteile"))
import gaerten  # noqa: E402
import tabelle  # noqa: E402
from tabelle import M  # noqa: E402

AUS = WURZEL / "godot/assets/stadtteile/gaerten"
RAUM = WURZEL / "godot/assets/models/blasewitz/raum"
KACHELN = ("414_5654", "414_5656", "416_5654", "416_5656")
X0, Z0, N = 3000.0, -1800.0, 8000                       # Mosaik der vier Kacheln, 0,5 m je Punkt
WEIT = {"belegt": 75.0, "bestand": 75.0, "erschlossen": 75.0}
NEUBAU = 12                                             # Bauzeit in tabelle.py: ab 1990
GEWERBE = {"office", "retail", "commercial", "hotel"}
VILLA = {"office", "hotel", "kindergarten", "public", "university", "school", "commercial"}      # Villen, die heute Büro, Kita oder Hochschule sind
INSEL = 240                                             # Punkte zu 0,25 m²
EISEN, LATTEN, MAUER, HECKE, ZAUN = 1, 2, 3, 4, 5
# Einfriedungen, die an keiner Straßengrenze stehen. Hecke am Elberadweg beim Fährgäßchen: Foto von Kalispera Dell, Linie aus dem Luftbild 2026 (1 m genau)
ZUSATZ = {"416_5656": [["Elberadweg Fährgäßchen", HECKE, 22, 10, [5456.6, -260.0, 5444.0, -280.0]]]}


def ecke(k):
    e, n = map(int, k.split("_"))
    return e * 1000 - 411000.0, 5656200.0 - (n + 2) * 1000


def mosaik(tiles, dom):
    roh = np.zeros((N, N), np.uint8)
    m = np.zeros((N, N), np.uint8)
    hoch = np.zeros((N // 2, N // 2), np.float32)
    staedte = {}
    for k in KACHELN:
        x, z = ecke(k)
        i, j = int((z - Z0) * 2), int((x - X0) * 2)
        city = staedte[k] = json.load(open(tiles / k / "city.json", encoding="utf-8"))
        st = [(np.round((np.array([q[:2] for q in r["pts"]]) - (x, z)) * 2).astype(np.int32), r["width"] + r.get("pl", 0) + r.get("pr", 0))
              for r in city["roads"] if r["cls"] != "service" and not r["bridge"] and not r["nomv"]]
        a, b = gaerten.flaechen(tiles / k, st)
        roh[i:i + 4000, j:j + 4000], m[i:i + 4000, j:j + 4000] = a, b
        h1 = np.cumsum(np.frombuffer(zlib.decompress((dom / k).read_bytes()), "<i2").reshape(2000, 2000), 1, dtype=np.int16) * 0.1 - 112.77
        g1 = np.fromfile(tiles / k / "terrain.f32", "<f4").reshape(2000, 2000)
        hoch[i // 2:i // 2 + 2000, j // 2:j // 2 + 2000] = h1 - g1
    return roh, m, hoch, staedte


def inseln_fuellen(m):
    zahl, bild, st, _ = cv2.connectedComponentsWithStats(1 - m, connectivity=4)
    klein = st[:, cv2.CC_STAT_AREA] < INSEL
    klein[0] = False
    m = m.copy()
    m[klein[bild]] = 1
    return m


def grenzen(m):
    """Wie gaerten.grenzen, aber für das Mosaik: Punkte, Normalen vom Gehweg weg, Stücknummern, alles in Metern der Karte"""
    g = cv2.GaussianBlur(m * 255, (0, 0), 1.6)
    k, _ = cv2.findContours(cv2.resize(g, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR)[:, :] // 128, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    P, R, Z, nr = [], [], [], 0
    for c in k:
        if len(c) < 60:
            continue
        q = cv2.approxPolyDP(c, 1.8, True)[:, 0].astype(float) * 0.25 + 0.125
        for a, b in zip(q, np.roll(q, -1, axis=0)):
            d = b - a
            l = float(np.hypot(*d))
            nr += 1
            if l < 0.3 or min(a.min(), b.min()) < 0.6 or max(a.max(), b.max()) > N / 2 - 0.6:
                nr += 1
                continue
            t = np.arange(0.25, l, 0.5) if l > 0.5 else np.array([l / 2])
            p = a + d / l * t[:, None]
            n = np.array([-d[1], d[0]]) / l
            i = np.clip(((p[len(p) // 2] + n) * 2).astype(int), 0, N - 1)
            if m[i[1], i[0]]:
                n = -n
            P.append(p)
            R.append(np.repeat(n[None], len(p), 0))
            Z.append(np.full(len(p), nr))
        nr += 2
    return np.concatenate(P) + (X0, Z0), np.concatenate(R), np.concatenate(Z)


def lies(b, w):
    """Werte eines Mosaiks an Kartenpunkten w"""
    f = b.shape[0] / 4000.0
    i = np.clip(((w - (X0, Z0)) * f).astype(int), 0, b.shape[0] - 1)
    return b[i[..., 1], i[..., 0]]


def adressen(text):
    """Einzelne Adressen aus Käthe-Kollwitz-Ufer 76; 77"""
    m = re.match(r"(.*?)\s+(\d.*)", text)
    return [m[1] + " " + nr.strip() for nr in m[2].split(";")] if m else []


def aussehen(gid, art, era, jahr, foto):
    """[Bauart, Steinton, Farbe]: nach Foto, sonst nach Bauzeit und Los je Grundstück"""
    los = zlib.crc32(gid.encode())
    f = foto.get(gid, {})
    bau = f.get("bauart")
    if art == HECKE or art in (ZAUN, LATTEN) and not bau:
        return None
    if not bau:
        if art == MAUER:
            bau = "3"
        elif era in (3, 4, 5, 6, 7, 13) or jahr and jahr < 1920:
            bau = ("1", "1", "1b", "1c", "1c", "1d", "1e")[los % 7]
        else:
            bau = ("1b", "1f", "1f")[los % 3]
    stein = f.get("stein", (los >> 5) % 6)
    farbe = f.get("farbe", (0, 0, 0, 1, 2, 2, 3, 4)[(los >> 9) % 8])
    return [bau, stein, farbe]


def im_hang(boden, k, l, t):
    """Punkte t der Linie l, an denen der Boden beiderseits (2,5 m) um mehr als 1 m verschieden hoch liegt, und wie weit er sie überragt.
    Kleinere Sprünge fängt der Sockel auf. Abschnitte unter 6 m gehen im Nachbarn auf"""
    x0, z0 = ecke(k)
    p = shapely.get_coordinates(shapely.line_interpolate_point(l, t))
    r = shapely.get_coordinates(shapely.line_interpolate_point(l, np.minimum(t + 0.3, l.length))) - shapely.get_coordinates(shapely.line_interpolate_point(l, np.maximum(t - 0.3, 0.0)))
    r = np.c_[-r[:, 1], r[:, 0]] / np.maximum(np.hypot(*r.T), 1e-6)[:, None] * 2.5
    def lies_boden(q):
        q = np.clip(np.floor(q - (x0, z0)).astype(int), 0, 1999)
        return boden[q[:, 1], q[:, 0]]
    a, b = lies_boden(p + r), lies_boden(p - r)
    h, hoch = np.abs(a - b), np.maximum(a, b) - lies_boden(p)
    n = min(24, len(h))
    glatt = np.convolve(np.pad(h, (n // 2, n - 1 - n // 2), mode="edge"), np.ones(n) / n, "valid")
    hang = glatt > 1.0
    while True:
        u = np.split(np.arange(len(hang)), np.flatnonzero(np.diff(hang.astype(int))) + 1)
        kurz = [v for v in u if len(v) < 24]
        if len(u) == 1 or not kurz:
            return hang, hoch
        v = min(kurz, key=len)
        hang[v] = ~hang[v]


def abschnitte(zuege, stuecke, zahl):
    """Teilt die Züge eines Hauses [(Zug, Linie vor dem Anstückeln der Enden)] nach stuecke, gibt die neuen Züge zurück"""
    lang = max(zuege, key=lambda q: q[1].length)[1]
    a = np.array(lang.coords)
    t = (a[-1] - a[0]) / max(np.hypot(*(a[-1] - a[0])), 1e-6)                                   # Garten links der Laufrichtung: Anfang ist links von der Straße aus
    def lage(q):
        c = np.array(q[1].coords)
        return (c[-1] - c[0]) @ t / max(q[1].length, 1e-6)
    front = sorted((q for q in zuege if lage(q) > 0.8), key=lambda q: np.array(q[1].coords)[0] @ t) or [max(zuege, key=lambda q: q[1].length)]
    knick = []
    for _, l in zuege:
        c = np.array(l.coords)
        for u, v, w in zip(c, c[1:], c[2:]):
            f = np.degrees(np.arccos(np.clip((v - u) @ (w - v) / max(np.hypot(*(v - u)) * np.hypot(*(w - v)), 1e-6), -1, 1)))
            knick.append((f, *v))
        for _, m in zuege:
            d = np.array(m.coords)
            if m is not l and np.hypot(*(d[0] - c[-1])) < 6.0:                                  # zwei Züge treffen sich an der Straßenecke
                f = np.degrees(np.arccos(np.clip((c[-1] - c[-2]) @ (d[1] - d[0]) / max(np.hypot(*(c[-1] - c[-2])) * np.hypot(*(d[1] - d[0])), 1e-6), -1, 1)))
                knick.append((f, *((c[-1] + d[0]) / 2)))
    aus = []
    orte = []
    for ort, meter, *schau in stuecke:
        if ort == "ecke":
            if not knick or max(knick)[0] < 25:
                zahl["Stück ohne Ecke"] += 1
                print("ohne Ecke", zuege[0][0][0])
                continue
            orte.append((shapely.Point(max(knick)[1:]).buffer(meter), None, schau))
        elif isinstance(ort, list):
            orte.append((shapely.Point(ort).buffer(meter), None, schau))
        else:
            q = front[0] if ort == "links" else front[-1]
            orte.append((min(meter, 0.6 * q[1].length), (id(q[0]), ort), schau))
    for zug, kern in zuege:
        l = shapely.LineString(np.array(zug[4]).reshape(-1, 2))
        s = np.arange(0.0, l.length + 0.05, 0.1)
        wer = np.full(len(s), -1)
        for nr, (form, ziel, _) in enumerate(orte):
            if ziel is None:
                wer[shapely.contains(form, shapely.line_interpolate_point(l, s))] = nr
            elif ziel[0] == id(zug):
                wer[s <= l.project(shapely.Point(kern.coords[0])) + form if ziel[1] == "links" else s >= l.project(shapely.Point(kern.coords[-1])) - form] = nr
        g = [u for u in np.split(np.arange(len(s)), np.flatnonzero(np.diff(wer)) + 1)]
        while len(g) > 1 and min(map(len, g)) < 12:                                             # Splitter unter 1,2 m zum Nachbarn
            k = min(range(len(g)), key=lambda k: len(g[k]))
            n = k - 1 if k else 1
            wer[g[k]] = wer[g[n][0]]
            g = np.split(np.arange(len(s)), np.flatnonzero(np.diff(wer)) + 1)
        for u in g:
            c = np.round(shapely.get_coordinates(shapely.ops.substring(l, s[u[0]], s[u[-1] + 1] if u[-1] + 1 < len(s) else l.length)), 2).ravel().tolist()
            nr = wer[u[0]]
            if nr < 0:
                aus.append(zug[:4] + [c] + zug[5:])
                continue
            bau, stein, farbe, *hecke = orte[nr][2]
            art = ZAUN if bau == "2d" else {"1": EISEN, "2": LATTEN, "3": MAUER}[bau[0]]
            if stein is None:
                stein = zug[5][1] if len(zug) > 5 else zlib.crc32(zug[0].encode()) % 5
            aus.append([zug[0], art, hecke[0] if hecke else (0 if art == MAUER and bau != "3n" else zug[2]), zug[3], c, [bau, stein, farbe]])
            zahl["Stücke nach Foto"] += 1
    return aus


def main():
    cache, geo, tiles, dom, belege, liste = (Path(a) for a in sys.argv[1:7])
    L, *_ = tabelle.lade(cache, geo)
    B = json.loads(belege.read_text(encoding="utf-8"))
    gebiet = {h["gid"]: h for h in json.loads(liste.read_text(encoding="utf-8"))}
    nach = json.loads((HIER / "aussehen.json").read_text(encoding="utf-8"))
    foto = {}
    for g, h in B["haeuser"].items():
        for d in h["denkmal"]:
            for a in adressen(d["adresse"]):
                if a in nach and d["lage"] == "adresse":
                    foto[g] = nach[a]
    for g, h in gebiet.items():
        for a in adressen(h["adresse"]):
            if a in nach:
                foto.setdefault(g, nach[a])
    foto.update({w["gid"]: w for w in nach.values() if "gid" in w})
    for h in L:                                                     # Häuser nach Foto knapp außerhalb der Liste
        if h["gid"] in foto and h["gid"] not in gebiet:
            gebiet[h["gid"]] = {"gid": h["gid"], "x": h["x"], "z": h["z"], "adresse": "", "strasse": ""}
    D = json.loads((WURZEL / "tools/stadtteile/denkmale.json").read_text(encoding="utf-8"))["haus"]
    alt = {k: json.loads((AUS / (k + ".json")).read_text(encoding="utf-8")) for k in KACHELN}
    bestand = {z[0]: (z[1], z[2]) for k in KACHELN for z in alt[k]}
    L = [h for h in L if (h["flaeche"] >= 45 and h["first"] >= 4.0 or h["gid"] in foto) and h["kachel"] in KACHELN]
    beleg = {}
    for g, h in B["haeuser"].items():
        t = " ".join((d["name"] or "") + " " + (d["text"] or "") for d in h["denkmal"])
        if "infried" in t:
            beleg[g] = MAUER if "infriedungsmauer" in t and "zaun" not in t.lower() else EISEN
    for h in L:
        e = D.get(h["gid"].removeprefix("DESNAT"))
        if e and e[5] & M["Einfriedung"]:
            beleg.setdefault(h["gid"], HECKE if e[5] & M["Hecke"] else LATTEN if e[5] & M["Zaun aus Holz"] else EISEN)
    for g, w in foto.items():
        if w.get("art") != 0:
            beleg[g] = w.get("art") or beleg.get(g, EISEN)
    roh, m0, hoch, staedte = mosaik(tiles, dom)
    m = inseln_fuellen(m0)
    laden = {s[0].rsplit("_", 1)[0] if s[0].count("_") else s[0] for c in staedte.values() for s in c.get("life", {}).get("shops", [])}
    P, R, Z = grenzen(m)
    im = {h["gid"] for h in L} & set(gebiet)
    kasten = np.array([[gebiet[g]["x"], gebiet[g]["z"]] for g in im])
    nah = ((P > kasten.min(0) - 60) & (P < kasten.max(0) + 60)).all(1)
    P, R, Z = P[nah], R[nah], Z[nah]
    U = np.array([h["umriss"] for h in L], object)
    baum = shapely.STRtree(U)
    pk = shapely.points(P)
    i, j = baum.query(pk, predicate="dwithin", distance=75.0)
    v = shapely.get_coordinates(shapely.shortest_line(pk[i], U[j]))[1::2] - P[i]
    d = np.hypot(*v.T)
    tief = np.einsum("ij,ij->i", v, R[i])
    quer = np.sqrt(np.maximum(d * d - tief * tief, 0))
    ok = (tief > 1.0) & (quer < 5.0 + 1.6 * tief)
    i, j, v, d, tief, quer = (a[ok] for a in (i, j, v, d, tief, quer))
    o = np.lexsort((d + 0.35 * quer, i))
    i, j, v, d, tief = (a[o] for a in (i, j, v, d, tief))
    e = np.r_[True, i[1:] != i[:-1]]
    i, j, v, d, tief = (a[e] for a in (i, j, v, d, tief))
    # Zwischen Grenze und Haus darf keine Straße liegen, sonst gehört der Garten zu einem anderen Grundstück oder ist ein Park
    quert = np.zeros(len(i), bool)
    for f in np.linspace(0.12, 0.88, 14):
        q = P[i] + v * f
        quert |= (lies(m, q) > 0) & (d * f > 2.5)
    i, j, d, tief = (a[~quert] for a in (i, j, d, tief))
    offen = lies(roh, P[i] + R[i] * 1.0) > 0
    aussparen = json.loads((HIER / "aussparen.json").read_text(encoding="utf-8")).values()
    fremd = [shapely.Polygon(w["umriss"]) for w in aussparen]
    tabu = np.zeros(len(i), bool)
    if fremd:
        assert all(f.is_valid for f in fremd), "Umriss in aussparen.json überschneidet sich selbst"
        eigen = {g for w in aussparen for g in w["gid"]}
        tabu = np.array([L[b]["gid"] in eigen for b in j]) | shapely.contains(shapely.union_all([f.buffer(-0.2) for f in fremd]), pk[i])
    # Zäune der Karte an der Grenze: im Gebiet ersetzt sie der eigene Zaun
    weg = collections.defaultdict(list)
    kartenzaun = []
    grenze = shapely.STRtree(pk[i])
    fest = []
    for k, c in staedte.items():
        for nr, b in enumerate(c["barriers"]):
            if len(b["pts"]) < 2:
                continue
            l = shapely.linestrings([q[:2] for q in b["pts"]])
            t = shapely.line_interpolate_point(l, np.arange(0.5, max(l.length, 1.0), 1.0))
            a = np.zeros(len(t), bool)
            a[grenze.query(t, predicate="dwithin", distance=2.5)[0]] = True
            if a.sum() > 4 and b["kind"] in ("fence", "wall") and b.get("mat", "") in ("", "metal"):
                weg[k].append([nr, b["pts"][0][0], b["pts"][0][1], l, b["kind"] == "wall"])
                if b["kind"] == "fence":
                    kartenzaun.append(l)
            else:
                if b["kind"] == "wall" and not b.get("mat") and b.get("h") is None:
                    weg[k].append([nr, b["pts"][0][0], b["pts"][0][1], l, True])
                fest.append(l)
    if fest:
        offen |= shapely.distance(pk[i], shapely.union_all(fest)) < 2.0
    h1 = np.stack([lies(hoch, P[i] + R[i] * a) for a in (0.3, 0.8, 1.3)]).max(0)
    je = collections.defaultdict(list)
    for a, b in enumerate(j):
        je[L[b]["gid"]].append(a)
    haus = {h["gid"]: h for h in L}
    herkunft = {}
    for g in je:
        if g not in gebiet:
            continue
        if g in beleg:
            herkunft[g] = "belegt"
        elif g in bestand:
            herkunft[g] = "bestand"
    X = {g: np.array([haus[g]["x"], haus[g]["z"]]) for g in je if g in gebiet}
    alle = [g for g in X if haus[g]["flaeche"] >= 60]
    XA = np.array([X[g] for g in alle])
    zu = np.array([g in herkunft for g in alle])
    for g in alle:
        h = haus[g]
        if g in herkunft or g in laden or not (h["art"] in tabelle.WOHNEN or h["frei"] and h["art"] in VILLA and h["flaeche"] < 700):
            continue
        r = np.hypot(*(XA - X[g]).T)
        n = np.argsort(r)[1:6]
        if (zu[n] & (r[n] < 90)).sum() >= (2 if h["frei"] else 3):
            herkunft[g] = "erschlossen"
    aus = collections.defaultdict(list)
    zahl = collections.Counter()
    # Anbau oder Nebengebäude ohne eigene Einfriedung: Seine Grenze gehört zum eingefriedeten Haus daneben
    herren = [g for g in herkunft if foto.get(g, {}).get("art") != 0]
    hof = shapely.STRtree([haus[g]["umriss"] for g in herren])
    for g in list(je):
        if g in herkunft or g in laden or foto.get(g, {}).get("art") == 0:
            continue
        h = haus[g]
        n = hof.nearest(h["umriss"])
        r = shapely.distance(h["umriss"], haus[herren[n]]["umriss"])
        if r < 1.0 or h["flaeche"] < 140 and r < 16.0 and h["art"] not in tabelle.WOHNEN:
            je[herren[n]] = je[herren[n]] + je[g]
            zahl["Anbauten übernommen"] += 1
    # Ohne Foto oder Denkmaltext bleibt der Zaun, den die Karte dort hat
    if kartenzaun:
        an = shapely.distance(pk[i], shapely.union_all(kartenzaun)) < 2.5
        for g in je:
            if herkunft.get(g) != "belegt":
                a = np.array(je[g])
                zahl["Punkte am Kartenzaun"] += int((an[a] & ~offen[a]).sum())
                offen[a] |= an[a]
    ohne = {}
    belegt = []
    zuege = []                                                  # [Zug, Richtung ins Grundstück am Anfang, am Ende]
    for g, art0 in herkunft.items():
        a = np.array(je[g])
        a = a[np.argsort(i[a], kind="stable")]
        a = a[(d[a] < WEIT[art0]) & ~offen[a]]
        if len(a) < 6:
            zahl["ohne Grenze"] += 1
            ohne[g] = "keine Grenze"
            continue
        s = float(np.percentile(tief[a], 5))
        if s < (1.2 if art0 == "belegt" else 2.0):
            zahl["zu schmal"] += 1
            ohne[g] = "Streifen %.1f m" % s
            continue
        w = h1[a]
        hecke = (w >= 0.9) & (w <= 3.2)
        hd = int(round(np.clip(np.median(w[hecke]), 0.9, 2.2) * 10)) if hecke.sum() >= 8 and hecke.sum() > 0.55 * max((w < 3.4).sum(), 1) else 0
        if foto.get(g, {}).get("art") == 0:
            zahl["nach Foto offen"] += 1
            continue
        art = bestand.get(g, (0, 0))[0]
        if art == HECKE and haus[g]["era"] in (3, 4, 5, 6, 7, 13):      # Fotos: Die Hecke steht dort hinter Sockel und Eisenzaun
            art = EISEN
        if art0 == "belegt":
            art = beleg[g]
        elif art0 == "erschlossen":
            art = EISEN if haus[g]["era"] in (3, 4, 5, 6, 7, 13) else (HECKE if hd else ZAUN)
        if foto.get(g, {}).get("art"):
            art = foto[g]["art"]
        # Büros, Läden und Neubauten ab 1990 haben zur Straße weder Latten noch Maschendraht: gemessene Hecke, niedrig geschnitten, sonst offen
        neu = haus[g]["era"] == NEUBAU or (haus[g]["jahr"] or 0) >= 1990 or haus[g]["art"] in GEWERBE or g in laden
        if art in (LATTEN, ZAUN) and neu and art0 != "belegt":
            if not hd:
                zahl["Neubau offen"] += 1
                continue
            art, hd = HECKE, min(hd, 12)
            zahl["Neubau mit Hecke"] += 1
            bestand[g] = (HECKE, hd)
        hd = foto.get(g, {}).get("hecke", bestand.get(g, (0, hd))[1] or hd) or (14 if art == HECKE else 0)
        if art == HECKE:
            hd = max(hd, 11)
        elif art != MAUER and g in foto and "hecke" not in foto[g]:                                # Foto zeigt den Zaun und nennt keine Hecke: Sie kann ihn nicht überragen (ANNAHME)
            hd = min(hd, 14)
        schau = aussehen(g, art, haus[g]["era"], haus[g]["jahr"], foto)
        zahl["Punkte ausgespart"] += int(tabu[a].sum())
        a = a[~tabu[a]]                                                                     # erst hier: Tiefe und Hecke gelten für die ganze Grenze
        if len(a) < 3:
            continue
        p, z, ii = P[i[a]], Z[i[a]], i[a]
        kn = (p[:, 0] >= 5000).astype(int) * 2 + (p[:, 1] < 200).astype(int)                # Kachel des Punkts
        bruch = np.flatnonzero((np.diff(ii) != 1) | (np.diff(z) > 1) | (np.hypot(*np.diff(p, axis=0).T) > 1.2) | (np.diff(kn) != 0)) + 1
        enden = []
        for u in np.split(np.arange(len(a)), bruch):
            if len(u) < 3:
                continue
            c = [p[u[0]]] + [p[y] for x, y in zip(u[:-1], u[1:]) if z[x] != z[y]] + [p[u[-1]]]
            c = np.round(shapely.get_coordinates(shapely.LineString(c).simplify(0.12)), 2)
            lang = float(np.hypot(*np.diff(c, axis=0).T).sum())
            if lang < 1.6:
                continue
            n0 = R[i[a[u[0]]]]
            n1 = R[i[a[u[-1]]]]
            if (c[1] - c[0]) @ np.array([-n0[1], n0[0]]) < 0:                                # Garten links der Laufrichtung
                c = c[::-1]
                n0, n1 = n1, n0
            zug = [g, art, hd, int(min(s, 25.0) * 10), c.ravel().tolist()]
            if schau:
                zug.append(schau)
            if schau and lang > 2.4:                                                        # kein Tor an einem Rest neben einer Baumscheibe
                enden.append((c[0], c[-1], kn[u[0]]))
            aus[KACHELN[kn[u[0]]]].append(zug)
            zuege.append([zug, n0, n1])
            belegt.append(shapely.LineString(c))
            zahl["Züge", art0] += 1
            zahl["Meter", art0] += lang
        # Einfahrten: Lücke von 2,2 bis 6,5 m zwischen zwei Zügen desselben Hauses, in der Belag bis ins Grundstück läuft
        for x, (_, e1, k1) in enumerate(enden):
            for y, (e0, _, k0) in enumerate(enden):
                l = float(np.hypot(*(e0 - e1)))
                if x == y or k0 != k1 or not 2.2 < l < 6.5:
                    continue
                q = (e0 + e1) / 2 + np.array([(e0 - e1)[1], -(e0 - e1)[0]]) / l
                if lies(roh, q[None])[0]:
                    aus[KACHELN[k0]].append([g, 6, 0, 0, np.round(np.r_[e1, e0], 2).tolist(), schau])
                    zahl["Einfahrt"] += 1
        zahl["Häuser", art0] += 1
        zahl["Art", art] += 1
    # Freie Enden: zurück zum Haus, sonst stünde der Zaun mitten im Rasen
    alles = shapely.STRtree(belegt)
    tore = [q for k in KACHELN for z in aus[k] if z[1] == 6 for q in (z[4][:2], z[4][2:])]
    tor = shapely.STRtree(shapely.points(tore))
    rest = shapely.STRtree(fest + fremd + [shapely.LineString(np.array(z[4]).reshape(-1, 2)) for k in KACHELN for z in alt[k] if z[0] not in gebiet])
    spitzen = np.array([[z[4][:2], z[4][-2:]] for z, *_ in zuege]).reshape(-1, 2)              # 2 * Nummer: Anfang, + 1: Ende
    kachel = {id(z): k for k in KACHELN for z in aus[k]}
    fertig = set()
    for nr, (zug, n0, n1) in enumerate(zuege):
        c = np.array(zug[4]).reshape(-1, 2)
        kurz = belegt[nr].length < 5.0
        for ende, n in ((0, n0), (-1, n1)):
            e = shapely.points(c[ende])
            if (alles.query(e, predicate="dwithin", distance=1.4) != nr).any() or len(tor.query(e, predicate="dwithin", distance=0.3)) or len(rest.query(e, predicate="dwithin", distance=2.0)):
                continue
            # Lücke bis 6 m ohne Weg darin: schließen. Sie stammt von einer Zacke der Grenze oder einem Baum
            r = np.hypot(*(spitzen - c[ende]).T)
            r[2 * nr:2 * nr + 2] = np.inf
            r[-ende::2] = np.inf                                # alle Züge laufen gleich herum: Ein Ende trifft nur auf einen Anfang
            b = int(np.argmin(r))
            if 2 * nr - ende in fertig:
                continue
            if r[b] < 6.0:
                q = np.linspace(c[ende], spitzen[b], 9)
                f = np.linspace(0, 1, 9)[:, None]
                innen = n * (1 - f) + zuege[b // 2][1 + b % 2] * f                              # an einer Ecke dreht die Richtung ins Grundstück mit
                if not lies(roh, np.r_[q + innen * 0.5, q + innen * 1.5]).any() and kachel[id(zuege[b // 2][0])] == kachel[id(zug)]:
                    c = np.r_[spitzen[b][None], c] if ende == 0 else np.r_[c, spitzen[b][None]]
                    fertig |= {b, 2 * nr - ende}
                    zahl["Lücke geschlossen"] += 1
                    continue
            if kurz:
                zahl["Ende offen"] += 1
                continue
            weit = 0.0
            for l in np.arange(0.5, 12.1, 0.5):
                q = c[ende] + n * l
                qp = shapely.points(q)
                if lies(roh, q[None])[0] or len(baum.query(qp, predicate="dwithin", distance=0.35)):
                    break
                if l > 1.5 and (alles.query(qp, predicate="dwithin", distance=0.8) != nr).any():
                    break
                weit = l
            if weit < 1.5:
                zahl["Ende offen"] += 1
                continue
            q = np.round(c[ende] + n * weit, 2)[None]
            c = np.r_[q, c] if ende == 0 else np.r_[c, q]
            zahl["Ende zum Haus"] += 1
        zug[4] = c.ravel().tolist()
    # Einzelne Stücke unter 3 m, die nichts berühren, sind Reste an Baumscheiben auf Plätzen
    for nr, (zug, *_) in enumerate(zuege):
        if belegt[nr].length < 3.0 and not {2 * nr, 2 * nr + 1} & fertig and len(alles.query(belegt[nr], predicate="dwithin", distance=1.4)) == 1:
            k = kachel[id(zug)]
            rand = np.array(zug[4])[[0, 1, -2, -1]].reshape(2, 1, 2)
            aus[k] = [z for z in aus[k] if z is not zug and (z[1] != 6 or np.hypot(*(rand - np.array(z[4]).reshape(1, 2, 2)).transpose(2, 0, 1)).min() > 0.3)]
            zahl["Einzelstück entfernt"] += 1
    # Kurze Reststücke sehen aus wie der längste Zaun, an den sie stoßen
    for nr, (zug, *_) in enumerate(zuege):
        if belegt[nr].length < 5.0:
            b = max(alles.query(belegt[nr], predicate="dwithin", distance=1.4), key=lambda b: belegt[b].length)
            if belegt[b].length >= 5.0:
                zug[1:3] = zuege[b][0][1:3]
                zug[5:] = zuege[b][0][5:]
                zahl["Reststück angeglichen"] += 1
    je_haus = collections.defaultdict(list)
    for nr, (zug, *_) in enumerate(zuege):
        if foto.get(zug[0], {}).get("stuecke") and any(z is zug for z in aus[kachel[id(zug)]]):
            je_haus[zug[0], kachel[id(zug)]].append((zug, belegt[nr]))
    for (g, k), q in je_haus.items():
        neu = abschnitte(q, foto[g]["stuecke"], zahl)
        aus[k] = [z for z in aus[k] if not any(z is w for w, _ in q)] + neu
    for g, w in foto.items():                                       # Tor nach Foto, "pforte" legt seine Stelle fest
        if "tor" not in w and "pforte" not in w:
            continue
        q = [z for k in KACHELN for z in aus[k] if z[0] == g and z[1] != 6 and len(z) > 5]
        if "pforte" in w:
            q = sorted(q, key=lambda z: (round(shapely.LineString(np.array(z[4]).reshape(-1, 2)).distance(shapely.Point(w["pforte"])), 1), z[1] == MAUER))[:1]
        for z in q:
            z[5] = z[5][:3] + [w.get("tor", "")] + w.get("pforte", [])
            zahl["Tor nach Foto"] += 1
    if "-f" in sys.argv:                                            # Häuser nach Foto ohne Zaun, mit Grund
        for g, w in sorted(foto.items()):
            if w.get("art") != 0 and not any(z[0] == g for k in KACHELN for z in aus[k]):
                print("ohne Zaun", g, next(k for k, v in nach.items() if v is w), herkunft.get(g), ohne.get(g), "Punkte", len(je.get(g, [])), "offen", int(offen[je[g]].sum()) if g in je else "")
    if "-p" in sys.argv:                                            # was an einem Punkt der Grenze gilt: -p x z
        q = np.array(sys.argv[sys.argv.index("-p") + 1:][:2], float)
        for a in np.flatnonzero(np.hypot(*(P[i] - q).T) < 6)[::3]:
            g = L[j[a]]["gid"]
            print("Punkt", P[i[a]], g, herkunft.get(g), ohne.get(g), "offen" if offen[a] else "", "Abstand", d[a].round(1), "tief", tief[a].round(1))
    if "-v" in sys.argv:                                            # Häuser an den Hauptstraßen, die offen bleiben, mit Grund
        for g in sorted(set(X) - set(herkunft) | set(ohne), key=lambda g: (gebiet[g]["strasse"], X[g][0])):
            if gebiet[g]["strasse"] in ("Loschwitzer Straße", "Käthe-Kollwitz-Ufer", "Tolkewitzer Straße", "Goetheallee", "Draesekestraße", "Maystraße") or "-vv" in sys.argv:
                h = haus[g]
                print("offen", gebiet[g]["strasse"], X[g].round(), g, ohne.get(g, "Laden" if g in laden else "Nutzung " + h["art"] if h["art"] not in tabelle.WOHNEN else "Nachbarn"), h["era"], round(h["flaeche"]), "Denkmal" if g in B["haeuser"] else "")
    # Bestand außerhalb des Gebiets: bleibt, nur die Kästen um Baumscheiben entfallen
    neu = shapely.union_all(belegt)
    for k in KACHELN:
        for z in alt[k]:
            c = np.array(z[4]).reshape(-1, 2)
            if z[0] in gebiet:
                continue
            q = P[:0]
            mitte = c.mean(0)
            if lies(m, mitte[None])[0] and not lies(m0, mitte[None])[0]:
                zahl["Baumkasten entfernt"] += 1
                continue
            l = shapely.LineString(c)
            if shapely.intersection(l, shapely.buffer(neu, 0.6)).length > 0.5 * l.length:
                zahl["doppelt entfernt"] += 1
                continue
            if any(l.intersects(f) for f in fremd):                                         # läuft in ein ausgespartes Grundstück: nur der Rest davor
                zahl["Bestand gekürzt"] += 1
                for u in shapely.get_parts(shapely.difference(l, shapely.union_all(fremd))):
                    if u.length >= 2.5:
                        q = shapely.get_coordinates(u)
                        q = q[::-1] if l.project(shapely.points(q[0])) > l.project(shapely.points(q[-1])) else q      # Garten bleibt links
                        aus[k].append(z[:4] + [np.round(q, 2).ravel().tolist()])
                continue
            aus[k].append(z[:5])
    for k, z in ZUSATZ.items():
        aus[k] = [q for q in aus[k] if q[0] not in {w[0] for w in z}] + z
    RAUM.mkdir(parents=True, exist_ok=True)
    fort = {}
    orte = shapely.STRtree(shapely.points([[h["x"], h["z"]] for h in gebiet.values()]))
    boden = {k: np.fromfile(tiles / k / "terrain.f32", "<f4").reshape(2000, 2000) for k in KACHELN}
    for k, w in weg.items():
        for nr, x, z, l, mauer in w:
            # fort muss, was am neuen Zaun entlangläuft, und was bis 5 m davor auf dem Gehweg steht
            t = np.arange(0.0, l.length + 0.24, 0.25)
            q = shapely.line_interpolate_point(l, t)
            r = shapely.distance(q, neu)
            bleibt = (r > 2.6) & ~((r < 5.0) & (lies(m, shapely.get_coordinates(q)) > 0))
            ganz = bleibt.sum() * 0.25 > l.length - 1.5
            if mauer:
                # Mauer der Karte ohne Höhe und Werkstoff: im Hang Stützmauer, sonst Sockel mit Zaun
                if not len(orte.query(l, predicate="dwithin", distance=40.0)) or any(l.intersects(f) for f in fremd):
                    if ganz:
                        continue
                else:
                    hang, rand = im_hang(boden[k], k, l, t)
                    bleibt |= ganz
                    teile, stuetze = [], []
                    marke = np.where(bleibt, 1 + hang, 0)
                    for u in np.split(np.arange(len(t)), np.flatnonzero(np.diff(marke)) + 1):
                        if marke[u[0]] and (len(u) > 12 or ganz):
                            c = shapely.get_coordinates(shapely.ops.substring(l, t[u[0]], min(t[u[-1]] + 0.25, l.length)))
                            teile.append(np.round(c, 2).tolist())
                            stuetze.append(0 if marke[u[0]] == 1 else round(float(np.percentile(rand[u], 80)) + 0.3, 2))
                            zahl["Kartenmauer m " + ("im Hang" if stuetze[-1] else "Sockel mit Zaun")] += shapely.LineString(c).length
                    fort.setdefault(k, []).append([nr, x, z, teile, stuetze])
                    continue
            if ganz:
                continue
            teile = []
            for u in np.split(np.arange(len(t)), np.flatnonzero(np.diff(bleibt.astype(int))) + 1):
                if bleibt[u[0]] and len(u) > 12:
                    teile.append(np.round(shapely.get_coordinates(shapely.ops.substring(l, t[u[0]], min(t[u[-1]], l.length))), 2).tolist())
            fort.setdefault(k, []).append([nr, x, z, teile])
    (RAUM / "zaeune_weg.json").write_text(json.dumps(fort, separators=(",", ":")) + "\n", encoding="utf-8")
    zahl["Kartenzäune entfallen"] = sum(map(len, fort.values()))
    for k in KACHELN:
        (AUS / (k + ".json")).write_text("[\n" + ",\n".join(json.dumps(a, separators=(",", ":")) for a in sorted(aus[k], key=lambda a: a[0])) + "\n]\n", encoding="utf-8")
    for k, w in sorted(zahl.items(), key=str):
        print(k, round(w))


if __name__ == "__main__":
    main()
