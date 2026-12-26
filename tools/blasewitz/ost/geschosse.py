"""Kartenhäuser mit leeren Wandstreifen -> geschosse.json (gelesen von vorgaben.py). Aufruf: geschosse.py <Ausgabe von wand.gd>

Ursache: BuildingFix._grid nimmt ein Geschoss weniger, wenn die Geschosshöhe das Mindestmaß der Epoche knapp verfehlt, und deckelt die Höhe des verbliebenen. Darüber bleiben 2 m und mehr
Wand ohne Fenster (Beispiel 02Bm: Traufe 6,16 m, zwei Geschosse zu 2,58 m statt mindestens 2,70 m). Hier bekommt jedes solche Haus eine feste Geschosszahl (Schlüssel st).
Passt nur die oberste Fensterreihe um wenige Zentimeter nicht unter die Dachkante, wird der Sockel entsprechend niedriger (Schlüssel y0).
Gilt nur für Häuser im eigenen Gebiet: höchstens 75 m neben einem eigenen Modell, ohne Modell oder Vorgabe eines anderen Teils.
Vor einem neuen Lauf geschosse.json leeren ({}) und vorgaben.py aufrufen, sonst misst wand.gd die schon berichtigten Häuser."""
import json
import math
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(HIER, "../../../godot/assets/models/blasewitz")
FREI, MIND, HOECHST = 1.95, 2.5, 4.6                                      # leere Wand ab, Geschosshöhe von bis
GESIMS = {1: 0.80, 2: 0.65, 3: 0.80, 4: 0.75, 5: 0.70, 6: 0.75, 7: 0.60, 8: 0.40, 9: 0.40, 10: 0.50, 11: 0.40, 12: 0.40, 13: 0.65, 14: 0.30}


def main():
    fremd, orte = set(), []
    for teil in sorted(os.listdir(ZIEL)):
        for datei in ("modelle.json", "aussehen.json") if os.path.isdir(os.path.join(ZIEL, teil)) else ():
            q = os.path.join(ZIEL, teil, datei)
            if os.path.exists(q) and not (teil == "ost" and datei == "aussehen.json"):
                w = json.load(open(q, encoding="utf-8"))
                fremd |= {g for l in w.values() for m in l for g in m["weg"]} if datei == "modelle.json" else set(w)
                if teil == "ost" and datei == "modelle.json":
                    orte += [(m["ort"][0], m["ort"][-1]) for l in w.values() for m in l]
    kurz = {g[-4:] for g in fremd}
    aus, alle, ab, hoch = {}, {}, set(), {}
    for z in open(sys.argv[1], encoding="utf-8"):
        q = z.strip().split("|")
        if q[0] not in "WK" or len(q) < 8 or q[2] in kurz:
            continue
        nah = min(math.dist((float(q[3]), float(q[4])), o) for o in orte) < 75.0
        w = {t.rsplit(" ", 1)[0]: float(t.rsplit(" ", 1)[1]) for t in q[5:] if " " in t and t.rsplit(" ", 1)[-1].replace(".", "").replace("-", "").isdigit()}
        if q[0] == "W" and q[-1] == "nw false" and w["rows"] >= 1:
            art, era = (int(t[1:]) for t in q[6].split())
            hoch[q[2]] = max(hoch.get(q[2], 0), w["h"])
            if art in (0, 1, 3, 6) and era in GESIMS and float(q[5]) > alle.get(q[2], (0,))[0]:
                alle[q[2]] = (float(q[5]), w, era, nah)
        if q[0] == "K" and w["rows"] >= 2 and w["len"] >= 5.0 and w["fehlt"] < 0.2 and w["y0"] > 0.5 and nah:
            aus.setdefault(q[2], {})["y0"] = round(min(aus.get(q[2], {}).get("y0", 9), max(0.3, w["y0"] - w["fehlt"] - 0.2)), 2)
    for g, (_, w, era, nah) in alle.items():
        n, raum = int(w["rows"]) + 1, w["h"] - w["y0"] - GESIMS[era]
        if w["frei"] > FREI and hoch[g] < w["h"] + 1.5 and MIND <= raum / n <= HOECHST:
            ab.add(g)
            if nah:
                aus.setdefault(g, {})["st"] = n
    json.dump(dict(sorted(aus.items())), open(os.path.join(HIER, "geschosse.json"), "w"), indent=0)
    print("%d Häuser mit leerem Streifen im ganzen Umkreis, davon hier %d mit fester Geschosszahl, %d mit niedrigerem Sockel" % (len(ab), sum("st" in w for w in aus.values()), sum("y0" in w for w in aus.values())))
    print("übrige:", " ".join(sorted(ab - set(aus))))


main()
