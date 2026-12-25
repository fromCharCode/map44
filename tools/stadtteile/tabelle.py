"""Rechnet je Kachel die Tabelle der Stadtteilprofile aus: Häuser, die im Spiel anders aussehen sollen als in den Kartendaten.

    python tabelle.py <Zwischenordner mit teile.pkl> <Ordner mit L137.json und L138.json> [weitere building_fix.gd ...] [--nur-zaehlen]

Eingaben: teile.pkl (auszug.py), denkmale.json (denkmale.py), fotos.json (an Straßenfotos abgelesen), profile.json (von Hand). Ausgabe: godot/assets/stadtteile/<kachel>.json, gelesen von
godot/scripts/stadtteil_profil.gd, und bericht.json für pruefen.py. Das Spiel entscheidet nichts mehr, alle Lose fallen hier, je Haus aus seiner Kennung.

Vorrang: LOOK_GID, LOOK_NAME, survey.json und overrides.json, dann Straßenfoto, belegtes Baujahr und belegte Merkmale, dann gemessene oder in OpenStreetMap
angegebene Farbe, dann das Profil, dann das heutige Los.

Eintrag: "#rrggbb" (nur Wandfarbe) oder [Farbe|0, Stil|-1, Epoche|-1, Jahr|0, Block|-1, Oberfläche|-1, Balkon|-1, alter Stil|-1, alte Epoche|-1],
hinten gekürzt. Block, Oberfläche und Balkon liest BuildingFix._plan aus dem Feld "pf" des Hauses. Die beiden letzten Felder stehen nur bei Häusern mit Anbauten anderer Bauart: Geändert werden dann nur Teile mit diesem Stil und dieser Epoche.
"""
import collections
import colorsys
import hashlib
import json
import pickle
import re
import sys
import warnings
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import shape

warnings.filterwarnings("ignore", message=".*oriented_envelope")
HIER = Path(__file__).resolve().parent
WURZEL = HIER.parent.parent
ZIEL = WURZEL / "godot" / "assets" / "stadtteile"
sys.path.insert(0, str(HIER))
from denkmale import MERKMAL  # noqa: E402

M = {n: 1 << i for i, n in enumerate(MERKMAL)}
SCHMUCK = {"Erker": 2, "Eckquader": 4, "Fensterverdachung": 8, "Zwerchhaus oder Schmuckgiebel": 16, "Klappläden": 32, "Ecktürmchen": 64, "Fachwerk": 128, "Zierfachwerk": 128, "Rustika": 256}      # Bits im Feld Schmuck der Ausgabe, dazu 1 Sandstein
VILLA, MIETVILLA, KLINKER, ZIEGEL, PUTZ, BALKON = (M[n] for n in ("Villa oder Landhaus", "Mietvilla", "Klinkerfassade", "Ziegelfassade", "Putzfassade", "Balkon"))
# Farben, die build_city.py auslost (STYLE_PALETTE). Alles andere ist gemessen oder angegeben und bleibt.
AUSGELOST = set("edebe4 e6d9b8 d4b98a e0a5a0 ebdfc4 e2cf9f efe8da dfb594 c5d1b0 d9c3a5 e8d3a3 b4c1cf b8a98c a99b80 c2b49a b3a58a ecebe6 e4e2db f1efe8 dcd9d0 d4d0c8 e9e5d8 efe3b8 ebe0c6 e8d9a8 f0ebd8 dcc9a0 e5d5b5 "
                "e9d38f d9b48a 6d7b88 58656f 7c8a96 8b95a0 4d5963 b9b4a8 a9a49a c4bdb0 9c978d a65a43 9a4f3a b0654a 8f5a46".split())
WOHNEN = {"yes", "apartments", "house", "detached", "semidetached_house", "terrace", "residential", "dormitory", "farm", ""}
EIGEN = {"church", "cathedral", "chapel", "castle", "palace", "historic", "synagogue", "ruins", "bridge", "construction", "greenhouse", "roof", "train_station", "grandstand"}
KLASSE = {3: "alt", 4: "alt", 5: "alt", 7: "alt", 13: "villa", 6: "klinker", 8: "siedlung", 9: "siedlung", 10: "siedlung", 11: "neu", 12: "neu", 1: "dorf", 2: "dorf", 14: "dorf"}


def los(gid, salz):
    return int.from_bytes(hashlib.md5((gid + ":" + salz).encode()).digest()[:4], "little") / 4294967296.0


MITTE = {1: 1750, 2: 1820, 3: 1860, 4: 1888, 7: 1908, 8: 1928, 9: 1938, 10: 1955, 11: 1975, 12: 2000, 14: 1860}      # Jahr, wenn im Umkreis keines belegt ist


BEGINN = {2: 1770, 3: 1845, 4: 1872, 7: 1898, 8: 1919, 9: 1934, 10: 1946, 11: 1963, 12: 1991}
AM_HAUS = re.compile(r"malung|malerei|stuck|sgraffit|treppenhaus|decke|gewände|portal|fenster|keller", re.I)      # Teile, die ein Haus voraussetzen


def epoche(jahr):
    for grenze, e in ((1770, 1), (1845, 2), (1872, 3), (1898, 4), (1919, 7), (1934, 8), (1946, 9), (1963, 10), (1991, 11)):
        if jahr < grenze:
            return e
    return 12


def geschuetzt(weitere):
    """Kennungen und Namen, deren Aussehen von Hand festgelegt ist. weitere: noch nicht übernommene Fassungen von building_fix.gd."""
    name = gid = ""
    for f in [WURZEL / "godot/scripts/building_fix.gd"] + weitere:
        t = f.read_text(encoding="utf-8")
        name += t[t.index("const LOOK_NAME"):t.index("\n}", t.index("const LOOK_NAME"))] + "\n"
        gid += t[t.index("const LOOK_GID"):t.index("\n}", t.index("const LOOK_GID"))]
        if "const MANSARD_GID" in t:
            gid += t[t.index("const MANSARD_GID"):t.index("const LOT_TONES")]
        gid += "".join(re.findall(r"const NEW_LOTS.*", t))
    o = json.loads((WURZEL / "tools/overrides.json").read_text(encoding="utf-8"))
    G = {g.split("_")[0] for g in re.findall(r'"(DESNAT\w+)"', gid)} | {g.split("_")[0] for g in list(o.get("look_by_gid", {})) + list(o.get("era_by_gid", {}))}
    f = WURZEL / "godot/assets/models/facade/survey.json"
    if f.exists():
        G |= set(json.loads(f.read_text(encoding="utf-8")))
    return G, set(re.findall(r'^\t"([^"]+)":', name, re.M)) | set(o.get("look_by_name", {}))


def farben(text):
    c = text.split()
    w = [max(1.0 - 0.17 * i, 0.3) for i in range(len(c))]
    return c, np.cumsum(w) / sum(w)


def gedeckt(h, sa, v):
    """Ausgeloste Putzfarben zurücknehmen: Der Farbton des Viertels bleibt, kräftig oder dunkel ist nur eine belegte Farbe."""
    grund = 0.18 if 25 / 360 <= h <= 65 / 360 else 0.12      # Ocker und Creme dürfen etwas satter sein als Rosa, Grün und Blau
    return h, sa if sa <= grund else grund + (sa - grund) * 0.25, max(v, 0.80)


def ziehe(prof, klasse, ersatz, gid, meiden=None):
    """Farbe aus dem Profil, um höchstens 4 % heller oder dunkler; an Reihenhäusern nicht die Farbe des Nachbarn. Putz nur gedeckt."""
    k = klasse if klasse in prof else next((e for e in ersatz.get(klasse, []) if e in prof), None)
    if k is None:
        return None, None
    c, s = farben(prof[k])
    for n in range(4):
        i = min(int(np.searchsorted(s, los(gid, "farbe%d" % n))), len(c) - 1)
        if not meiden or c[i] not in meiden or len(c) < 3:
            break
    r, g, b = (int(c[i][j:j + 2], 16) / 255 for j in (0, 2, 4))
    h, sa, v = colorsys.rgb_to_hsv(r, g, b)
    if klasse != "klinker":
        h, sa, v = gedeckt(h, sa, v)
    v = min(v * (0.96 + 0.07 * los(gid, "hell")), 0.985)
    sa = min(sa * (0.90 + 0.20 * los(gid, "satt")), 1.0)
    return "#%02x%02x%02x" % tuple(round(q * 255) for q in colorsys.hsv_to_rgb(h, sa, v)), c[i]


def lade(cache, geo):
    z = pickle.load(open(cache / "teile.pkl", "rb"))
    F = {k: i for i, k in enumerate(z["feld"])}
    T, P = z["teile"], shapely.from_wkb(z["ringe"])
    fl = shapely.area(P)
    H = collections.OrderedDict()
    for i, t in enumerate(T):
        H.setdefault(t[F["gid"]], []).append(i)
    L = []
    for g, ii in H.items():
        m = max(ii, key=lambda i: fl[i] * min(T[i][F["eave"]], 24.0) * (0.1 if T[i][F["stacked"]] or T[i][F["elev"]] else 1.0) * (1.0 if T[i][F["eave"]] >= 5 else 0.25))
        t = T[m]
        unten = [i for i in ii if not T[i][F["stacked"]]]
        ref = min(T[i][F["ref"]] for i in ii)
        q = P[m]
        r = shapely.minimum_rotated_rectangle(q)
        c = shapely.get_coordinates(r)
        a, b = (np.hypot(*(c[1] - c[0])), np.hypot(*(c[2] - c[1]))) if len(c) > 3 else (1.0, 1.0)
        L.append(dict(gid=g, kachel=t[F["kachel"]], teile=ii, haupt=m, stil=t[F["style"]], era=t[F["era"]], jahr=t[F["yr"]], dk=next((T[i][F["dk"]] for i in ii if T[i][F["dk"]]), None), wand=t[F["wall"]].lstrip("#").lower(),
                      osm=any(T[i][F["osm"]] for i in ii), g=t[F["levels"]], traufe=t[F["eave"]], first=max(T[i][F["first"]] + T[i][F["ref"]] - ref for i in ii), steil=t[F["first"]] - t[F["eave"]], flaeche=float(sum(fl[i] for i in unten)),
                      art=t[F["kind"]], name=next((T[i][F["name"]] for i in ii if T[i][F["name"]]), ""), lang=max(a, b) / max(min(a, b), 0.1), x=t[F["x"]], z=t[F["z"]],
                      bauarten=len({(T[i][F["style"]], T[i][F["era"]]) for i in unten}) > 1))
    # Freistehend heißt: kein anderes Haus ab 60 m² und 5 m Traufe berührt es. Das Feld "pw" der Karte taugt dafür nicht, es zählt auch Schuppen und
    # eigene Anbauten mit (Blasewitz: 343 statt 911 freistehende Häuser). Deshalb fehlten Villen und Würfelhäuser schon beim Kachelbau.
    umriss = [shapely.union_all(P[[q for q in h["teile"] if not T[q][F["stacked"]]] or [h["haupt"]]]) for h in L]
    gross = np.array([h["flaeche"] >= 60 and h["traufe"] >= 5 for h in L])
    a, b = shapely.STRtree(umriss).query(umriss, predicate="dwithin", distance=0.4)
    an = np.bincount(a[gross[b] & (a != b)], minlength=len(L))
    for h, u, n in zip(L, umriss, an):
        h["umriss"], h["frei"] = u, n == 0
    X = shapely.points([h["x"] + 411000.0 for h in L], [5656200.0 - h["z"] for h in L])
    for datei, feld in (("L137.json", "stadtteil"), ("L138.json", "bezirk")):
        f = json.load(open(geo / datei, encoding="utf-8"))["features"]
        G = [shape(q["geometry"]) for q in f]
        for h in L:
            h[feld] = ""
        for i, j in zip(*shapely.STRtree(G).query(X, predicate="within")):
            L[i][feld] = f[j]["properties"]["bez"]
    return L, F, T, P


def main():
    cache, geo = Path(sys.argv[1]), Path(sys.argv[2])
    L, F, T, P = lade(cache, geo)
    D = json.loads((HIER / "denkmale.json").read_text(encoding="utf-8"))
    D, falsch = D["haus"], D["teil"]
    pro = json.loads((HIER / "profile.json").read_text(encoding="utf-8"))
    G, N = geschuetzt([Path(a) for a in sys.argv[3:] if a.endswith(".gd")])
    XY = np.array([(h["x"], h["z"]) for h in L])
    baum = shapely.STRtree(shapely.points(XY))
    zahl = collections.Counter()

    def nah(i, r):
        return baum.query(shapely.Point(XY[i]), predicate="dwithin", distance=r)

    for h in L:
        e = D.get(h["gid"].removeprefix("DESNAT"))
        h["d"], h["m"] = e, (e[5] if e else 0)
        h["teil"] = falsch.get(h["gid"].removeprefix("DESNAT"))
        if h["teil"]:                                   # Jahr der Karte gilt nur einer Ausmalung, einem Portal, einem Umbau: kein Baujahr
            h["dk"] = None
        h["fest"] = h["gid"] in G or h["name"] in N
        h["bj"] = (int(h["dk"][0]) if h["dk"] and h["dk"][0] else None) or (e[0] if e else None)
        h["von"] = h["bj"] or (e[1] + (e[2] - e[1]) // 2 if e and e[1] else None)
        h["neu"] = {}
        h["quelle"] = set()
        h["wohn"] = h["stil"] != 5 and h["flaeche"] >= 70 and h["first"] >= 7.0 and h["art"] in WOHNEN
        h["gemessen"] = h["osm"] or h["wand"] not in AUSGELOST
        steil = h["steil"] >= 2.0
        h["steildach"] = steil
        h["villenform"] = h["frei"] and steil and h["g"] <= 3 and 100 <= h["flaeche"] <= 420 and h["traufe"] >= 5.8 and h["lang"] <= 2.2 and h["art"] in WOHNEN
        h["wuerfelform"] = h["frei"] and 3 <= h["g"] <= 4 and 130 <= h["flaeche"] <= 480 and h["lang"] <= 1.7 and h["traufe"] >= 8.0 and h["art"] in WOHNEN

    def setze(h, stil=None, era=None, jahr=None, quelle=""):
        if stil is not None and stil != h["stil"]:
            h["neu"]["stil"] = stil
        if era is not None and era != h["era"]:
            h["neu"]["era"] = era
        if jahr and jahr != h["jahr"]:
            h["neu"]["jahr"] = jahr
        h["quelle"].add(quelle)

    st = lambda h: h["neu"].get("stil", h["stil"])  # noqa: E731
    er = lambda h: h["neu"].get("era", h["era"])  # noqa: E731

    # 1. Belegt: Baujahr und Merkmale aus den Denkmallisten
    for h in L:
        if h["fest"] or not h["d"] or h["art"] in EIGEN or h["stil"] == 1:
            continue
        j, m, neu_jahr = h["von"], h["m"], h["dk"] is None and h["d"][0]
        if h["dk"] is None and j and not h["bj"] and not h["d"][1] <= h["jahr"] <= h["d"][2]:
            neu_jahr = j                                # belegt ist nur eine Spanne, das Jahr der Karte liegt außerhalb: Mitte der Spanne
        s, e = h["stil"], h["era"]
        if h["dk"] is None and j:
            e = epoche(j)
            if j < 1900 and h["g"] <= 2 and e in (1, 2, 3, 4) and h["art"] in WOHNEN and not m & (VILLA | MIETVILLA):
                e = 14
            if s == 4 or (s == 2 and j < 1946) or (s == 3 and j < 1919) or (s == 5 and (m & (VILLA | MIETVILLA) or h["wohn"])):
                s = 0
            if e in (4, 7) and h["wuerfelform"]:
                e = 5
            if s == 5:
                e = 15
            if s == 2 and e != 11:                      # Großplatten gibt es nur in Epoche 11; mit Steildach ist es ein gemauerter Bau
                s, e = (3, e) if h["steildach"] else (2, 11)
        if m & (VILLA | MIETVILLA) and s in (0, 3, 4, 6) and (not j or j < 1946):
            s = 0
            e = 13 if (not j or j < 1919) and not (m & MIETVILLA and h["wuerfelform"]) else (5 if (not j or j < 1919) else e)
        if m & (KLINKER | ZIEGEL) and s in (0, 3, 4, 6):
            if j and j >= 1919 and e not in (4, 5, 6, 7, 13):
                s = 0
                h["neu"]["ob"] = 4                      # Klinkerbau der Zwischen- und Nachkriegszeit: Fenster seiner Epoche, Wand aus Ziegel
            else:
                s, e = 6, e if e in (5, 13) else 6      # Würfelhaus und Villa in Klinker behalten ihre Bauform
        elif s == 6 and m & PUTZ:
            s = 0
            e = epoche(j) if j else 4
        if m & BALKON and h["g"] >= 3 and s in (0, 3, 6) and e in (4, 5, 6, 7, 11, 12, 13):
            # Dass ein Balkon da ist, steht in der Liste, die Form nicht: Eisen am Altbau überwiegt, Putzbrüstung nur an Reformbauten
            h["neu"]["balkon"] = 4 if e >= 11 and e != 13 else (3 if e in (5, 7, 13) and los(h["gid"], "balkon") > 0.6 else 2)
        if (s, e) != (h["stil"], h["era"]) or neu_jahr or "balkon" in h["neu"] or "ob" in h["neu"]:
            setze(h, s, e, neu_jahr or None, "belegt")
        # Bauschmuck nur nach der Liste, das Spiel lost ihn nicht mehr
        z = int(bool(m & (M["Sandsteingliederung"] | M["Sandsteinfassade"])))
        for n, b in SCHMUCK.items():
            z |= b if m & M[n] else 0
        if z and st(h) in (0, 3, 6):
            h["neu"]["schmuck"] = z
            for n, b in SCHMUCK.items():
                zahl["belegt " + n] += bool(m & M[n])
            zahl["belegt Sandstein"] += z & 1
        h["belegt"] = True

    belegt = [i for i, h in enumerate(L) if h["d"] and h["von"]]
    BP = shapely.STRtree(shapely.points(XY[belegt]))

    def nachbarn(i, r, wahl, n):
        """Die n nächsten belegten Häuser im Umkreis r, die wahl erfüllen."""
        j = BP.query(shapely.Point(XY[i]), predicate="dwithin", distance=r)
        c = sorted((float(np.hypot(*(XY[belegt[k]] - XY[i]))), belegt[k]) for k in j if belegt[k] != i and wahl(L[belegt[k]]))
        return [L[k] for _, k in c[:n]]

    # 1b. Häuser, deren Jahr nur ein Teil betraf und für die kein anderes belegt ist: Epoche nach den Nachbarn mit gleicher Höhe und Dachform
    def schaetze(i):
        """(Epoche, Jahr, Anteil der Stimmen) aus den Häusern im Umkreis; belegte zählen dreifach, angebaute doppelt, nahe mehr als ferne"""
        h, stimme, jahre = L[i], collections.Counter(), collections.defaultdict(list)
        for j in nah(i, 120.0):
            q = L[j]
            if j == i or q["teil"] or not q["wohn"] or st(q) not in (0, 3, 6) or er(q) == 13 or q["steildach"] != h["steildach"] or abs(q["traufe"] - h["traufe"]) > 2.5:
                continue
            e = {5: 4, 6: 4}.get(er(q), er(q))
            stimme[e] += (3.0 if q["bj"] else 1.0) * (2.0 if h["umriss"].distance(q["umriss"]) < 0.4 else 1.0) / (1.0 + float(np.hypot(*(XY[j] - XY[i]))) / 40.0)
            jahre[e] += [q["jahr"]] if q["bj"] and q["jahr"] and epoche(q["jahr"]) == e else []
        if h["teil"] and AM_HAUS.search(h["teil"][2]):  # Das Haus kann nicht jünger sein als seine Ausmalung
            stimme = collections.Counter({e: w for e, w in stimme.items() if BEGINN.get(e, 0) <= h["teil"][0]})
        if not stimme:
            return None
        e, w = stimme.most_common(1)[0]
        return 5 if e in (4, 7) and h["wuerfelform"] else e, sorted(jahre[e])[len(jahre[e]) // 2] if jahre[e] else MITTE.get(e, 1900), w / sum(stimme.values())

    if "--nachbarprobe" in sys.argv:                    # Trifft die Schätzung an Häusern mit belegtem Jahr?
        gr = lambda e: 0 if e in (1, 2, 3, 4, 5, 6, 7, 13, 14) else (1 if e in (8, 9) else 2)  # noqa: E731
        p = [(gr(er(L[i])), gr(s[0]), s[2] > 0.6) for i in belegt if L[i]["wohn"] and st(L[i]) in (0, 3, 6) and (s := schaetze(i))]
        for n, v in (("alle", p), ("Anteil über 60 %", [q for q in p if q[2]])):
            print("Nachbarprobe", n, len(v), "richtig", round(sum(a == b for a, b, _ in v) / max(len(v), 1), 3), "vor 1919 richtig", round(sum(a == b for a, b, _ in v if a == 0) / max(sum(a == 0 for a, _, _ in v), 1), 3))
    for i, h in enumerate(L):
        if not h["teil"]:
            continue
        zahl["Jahr nur aus Teileintrag"] += 1
        if h["von"] or h["fest"] or h["art"] in EIGEN or st(h) not in (0, 3, 6):
            continue
        s = schaetze(i)
        if s:
            setze(h, None, s[0], s[1], "nachbarn")
            if s[2] <= 0.6:                             # keine klare Mehrheit: 512 im Feld Schmuck, das Spiel baut dort nichts Auffälliges
                h["neu"]["schmuck"] = h["neu"].get("schmuck", 0) | 512
                zahl["Epoche unsicher"] += 1
            zahl["Epoche nach Nachbarn"] += 1
            zahl["Epoche nach Nachbarn geändert"] += h["era"] != s[0]

    # 2. Villen und Würfelhäuser
    je = collections.defaultdict(list)
    for i, h in enumerate(L):
        if h["stadtteil"]:
            je[h["stadtteil"]].append(i)
    ist_villa = lambda h: er(h) == 13  # noqa: E731
    for s, ii in je.items():
        b = pro["bauweise"].get(s, {})
        wohn = [i for i in ii if L[i]["wohn"]]
        for art, ziel_era, form in (("villa", 13, "villenform"), ("wuerfel", 5, "wuerfelform")):
            if not b.get(art + "_alle"):
                continue
            wo = [i for i in wohn if not b.get("nur") or L[i]["bezirk"] in b["nur"]]
            hat = sum(er(L[i]) == ziel_era for i in wo)
            k = [i for i in wo if L[i][form] and er(L[i]) != ziel_era and not L[i]["fest"] and not L[i]["bj"] and st(L[i]) in (0, 3, 4) and er(L[i]) not in ((5,) if art == "villa" and L[i]["g"] >= 3 else ())]
            # Umgeben von belegten Häusern nach 1919: Siedlung, keine Villa
            k = [i for i in k if not (len(n := nachbarn(i, 80, lambda q: True, 3)) >= 2 and all(q["von"] >= 1919 for q in n))]
            # Zuerst Häuser, die belegten Villen oder Mietshäusern nahe stehen und deren Höhe dazu passt
            def rang(i):
                h = L[i]
                n = nachbarn(i, 120, lambda q: q["von"] < 1919, 6)
                return -(len(n) + (3 if h["traufe"] >= 6.8 else 0) + (2 if h["jahr"] < 1919 else 0) + (1 if 110 <= h["flaeche"] <= 330 else 0)), h["gid"]
            k.sort(key=rang)
            platz = int(b[art + "_deckel"] * len(wo)) - hat
            for i in k[:max(platz, 0)]:
                setze(L[i], 0, ziel_era, None, "profil")
                zahl[s + " " + art] += 1
            zahl[s + " " + art + " über Deckel"] += max(len(k) - max(platz, 0), 0)
        # Würfelhäuser nach der Regel des Kachelbaus (facade_eras.py), aber mit richtig bestimmter Freistellung
        for i in ii:
            h = L[i]
            if not b.get("wuerfel_alle") and not h["fest"] and not h["quelle"] and h["wuerfelform"] and h["steildach"] and h["flaeche"] >= 170 and st(h) == 0 and er(h) in (3, 4, 7) and not h["m"] & (VILLA | MIETVILLA) and not h["bj"]:
                setze(h, None, 5, None, "profil")
        if b.get("villa_alle") and not b.get("nur"):
            continue
        # Andere Stadtteile: Anteil der Villen unter den nächsten belegten Häusern, nur wo auch das ausgeloste Jahr vor 1919 liegt
        for i in wohn:
            h = L[i]
            if h["fest"] or h["bj"] or h["quelle"] or not h["villenform"] or h["jahr"] >= 1919 or st(h) not in (0, 3) or er(h) not in (3, 4, 7):
                continue
            n = nachbarn(i, 250, lambda q: q["von"] < 1919, 8)
            if len(n) >= 3 and los(h["gid"], "villa") < sum(ist_villa(q) for q in n) / len(n):
                setze(h, 0, 13, None, "profil")

    # 3. Klinker nur mit Beleg: Denkmalliste (oben), Materialangabe in OpenStreetMap (Kachelbau) oder Handeintrag. Ohne Beleg bleibt es Putz

    # 4. Glasfassaden an Bauten mit Steildach
    for h in L:
        if h["fest"] or st(h) != 4 or not h["steildach"] or h["steil"] < 0.16 * h["flaeche"] ** 0.5 or h["art"] in EIGEN or not (h["stadtteil"] or h["art"] in WOHNEN):
            continue
        setze(h, 0, epoche(h["bj"] or h["jahr"]) if (h["bj"] or h["jahr"]) else 12, None, "glas")
        if not h["stadtteil"] and not h["gemessen"]:    # Wohnhäuser in den Nachbargemeinden: ohne Profil, aber nicht im Grau der Glasfassaden
            h["neu"]["farbe"] = ziehe(pro["allgemein"], "neu", {}, h["gid"])[0]

    # 5. Plattenbauten: Häuser, die sich berühren, bilden einen Block mit einer Farbe
    pl = [i for i, h in enumerate(L) if st(h) == 2 and not h["fest"] and h["stadtteil"] and h["stadtteil"] != "Innere Altstadt"]
    ges = [L[i]["umriss"] for i in pl]
    v = list(range(len(pl)))

    def wurzel(a):
        while v[a] != a:
            v[a] = v[v[a]]
            a = v[a]
        return a
    for a, c in zip(*shapely.STRtree(ges).query(ges, predicate="dwithin", distance=0.6)):
        if a < c:
            v[wurzel(int(c))] = wurzel(int(a))
    block = collections.defaultdict(list)
    for a in range(len(pl)):
        block[wurzel(a)].append(pl[a])
    for ii in block.values():
        ii.sort(key=lambda i: L[i]["gid"])
        k = L[ii[0]]
        plan = pro["stadtteile"].get(k["stadtteil"], {}).get("platte") or pro["allgemein"]["platte"]
        w = np.cumsum([p[2] for p in plan])
        p = plan[int(np.searchsorted(w / w[-1], los(k["gid"], "platte")))]
        # Ist an einem Teil des Blocks eine Farbe gemessen, gilt die mittlere davon auch für die Aufgänge ohne Messung
        gem = sorted((L[i]["wand"] for i in ii if L[i]["gemessen"]), key=lambda c: sum(int(c[j:j + 2], 16) for j in (0, 2, 4)))
        farbe = gem[len(gem) // 2] if gem else p[0]
        for i in ii:
            h = L[i]
            h["neu"].update(block=int(los(k["gid"], "block") * 8191), ob=p[1])
            h["quelle"].add("block")
            if not h["gemessen"]:
                h["neu"]["farbe"] = "#" + farbe
        zahl["Plattenblöcke"] += 1
        zahl["Plattenblöcke mit gemessener Farbe"] += bool(gem)

    # 6. Wandfarbe je Stadtteil
    gewaehlt = {}
    for i in sorted(range(len(L)), key=lambda i: L[i]["gid"]):
        h = L[i]
        p = pro["stadtteile"].get(h["stadtteil"])
        e, s = er(h), st(h)
        if h["fest"] or not p or h["art"] in EIGEN or s in (1, 2, 5) or (s == 4 and h["stil"] == 4):
            continue
        if h["flaeche"] < 40 and h["first"] < 5 and not h["quelle"]:
            continue                                    # Schuppen und Garagen behalten ihre Farbe, das spart ein Viertel der Ladezeit
        klinker = s == 6 or h["neu"].get("ob") == 4
        if h["gemessen"] and not (klinker and h["m"] & (KLINKER | ZIEGEL) and not h["osm"]):
            continue                                    # gemessen oder angegeben; nur eine belegte Klinkerfassade geht vor (siehe bericht.json)
        kl = "klinker" if klinker else KLASSE.get(e, "alt" if s == 0 else "siedlung")
        meiden = None
        if not h["frei"]:
            meiden = {gewaehlt[j] for j in nah(i, 24.0) if j in gewaehlt}
        q = p if kl != "klinker" or "klinker" in p else pro["allgemein"]
        f, roh = ziehe(q, kl, pro["ersatz"], h["gid"], meiden)
        if f:
            h["neu"]["farbe"] = f
            gewaehlt[i] = roh
            h["quelle"].add("farbe")

    # 7. Belege aus Straßenfotos (fotos.json) gehen vor, die Lose der Nachbarn bleiben. Handvorgaben gelten weiter
    foto = json.loads((HIER / "fotos.json").read_text(encoding="utf-8"))["haus"] if (HIER / "fotos.json").exists() else {}
    for h in L:
        q = foto.get(h["gid"])
        if not q or h["fest"]:
            zahl["Foto, aber Handvorgabe"] += bool(q)
            continue
        n, s = h["neu"], q.get("stil", st(h))
        n["farbe"] = q["farbe"]
        e = q.get("era", er(h))
        if q["klinker"] and s in (0, 3, 4, 6):
            s, e = 6, e if s == 6 else 6
        elif not q["klinker"] and s == 6:
            s, e = 0, epoche(h["bj"] or h["jahr"]) if e == 6 else e
        n.pop("ob", None)
        if q["klinker"] and s != 6:
            n["ob"] = 4
        if s != h["stil"] or "stil" in n:
            n["stil"] = s
        if e != h["era"] or "era" in n:
            n["era"] = e
        n["schmuck"] = n.get("schmuck", 0) & ~512 | q.get("schmuck", 0)
        mehr = {"gauben": q["gauben"]} if "gauben" in q else {}
        if q.get("klinkerfaschen"):
            mehr["klinker"] = 1                 # Fensterfaschen und Treppenhausachse aus Klinker (Fassadenteile)
        if mehr:
            n["mehr"] = mehr
        h["quelle"].add("foto")
        zahl["Foto"] += 1

    # Ausgabe
    aus, bericht = collections.defaultdict(dict), []
    for h in L:
        n = h["neu"]
        if n:
            alt = [h["stil"], h["era"]] if h["bauarten"] else [-1, -1]
            z = [n.get("farbe", 0), n.get("stil", -1), n.get("era", -1), n.get("jahr", 0), n.get("block", -1), n.get("ob", -1), n.get("balkon", -1)] + alt + [n.get("schmuck", 0), n.get("mehr", 0)]
            leer = [0, -1, -1, 0, -1, -1, -1, -1, -1, 0, 0]
            while z and z[-1] == leer[len(z) - 1]:
                z.pop()
            if z:
                aus[h["kachel"]][h["gid"]] = z[0] if len(z) == 1 else z
        bericht.append([h["gid"], h["stadtteil"], int(h["wohn"]), h["stil"], h["era"], h["jahr"], h["bj"] or 0, st(h), er(h), n.get("jahr", h["jahr"]), int(h["gemessen"]), int(h["fest"]), h["wand"], n.get("farbe", ""), h["m"], "+".join(sorted(h["quelle"] - {""})), n.get("block", -1), h["g"], round(h["x"]), round(h["z"]), h["kachel"], int(h["steildach"]), h["bezirk"], n.get("ob", -1), n.get("balkon", -1)])
    json.dump({"feld": "gid stadtteil wohn stil era jahr belegt stil_neu era_neu jahr_neu gemessen fest wand wand_neu merkmale quelle block geschosse x z kachel steildach bezirk oberflaeche balkon".split(), "haus": bericht}, open(cache / "bericht.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(dict(sorted(zahl.items())))
    print(len(L), "Häuser,", sum(map(len, aus.values())), "Einträge")
    if "--nur-zaehlen" in sys.argv:
        return
    ZIEL.mkdir(parents=True, exist_ok=True)
    for f in ZIEL.glob("*_*.json"):
        f.unlink()
    for k, h in aus.items():
        (ZIEL / (k + ".json")).write_text(json.dumps({"v": 1, "h": h}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    g = [f.stat().st_size for f in ZIEL.glob("*_*.json")]
    print(len(g), "Kacheln,", round(sum(g) / 1e6, 2), "MB, größte", round(max(g) / 1e3), "KB")


if __name__ == "__main__":
    main()
