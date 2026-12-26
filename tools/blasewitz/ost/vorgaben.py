"""Vorgaben für belegte Häuser ohne eigenes Modell -> aussehen.json (gelesen von haeuser.py).

Je Zeile: Adresse | Kennung | Kachel | Foto auf Commons | Putz oder K (Klinker) | Epoche | Wandfarbe | Werksteinfarbe | Vollgeschosse | weitere Schlüssel aus facade_vorgaben.gd als JSON
Farben nach dem Foto, höchstens d9d6cd. Für das Spiellicht dämpft blasewitz_villen.gd sie, hier nichts von Hand abziehen. Unsanierte Häuser: "sauber": 0. Seiten ohne Foto bleiben schlicht (ANNAHME).
Straßenseiten: Tauscherstraße gerade 318, ungerade 138; Hofmannstraße gerade 313, ungerade 130; Schaufußstraße gerade 125, ungerade 305; Ludwig-Hartmann-Straße gerade 127, ungerade 307;
Sebastian-Bach-Straße gerade 137, ungerade 317; Reinhold-Becker-Straße gerade 139, ungerade 319; Jüngststraße gerade 131, ungerade 310.

Aufruf mit dem Ordner der Karte (vorgaben.py <karte/tiles>): dazu eine Wandfarbe für Altbauten ohne Foto in der Nachbarschaft, damit nicht mehrere im selben Hellcreme nebeneinander stehen.
Die Töne stammen von den Fotos dieser Straßen, ihre Verteilung auf die Häuser ist ANNAHME.
"""
import json
import math
import os
import sys
import zlib

S4, S6 = "416_5654", "416_5656"
F = " 08-2012.jpg"
T = r"""
Fuchsstraße 5-11|CnbD|6|Fuchsstraße 5-7@|P|8|cfcbb8|c3bca6|2|
Ludwig-Hartmann-Straße 32|F8oh|4|Ludwig-Hartmann-Straße 32 Dresden.jpg|P|4|d9bf7f|cbc1a4|2|{"stein":1,"quader":1,"verdachung":2,"achsen":[[127,4]]}
Reinhold-Becker-Straße 6|Ia7u|6|Reinhold-Becker-Straße 6 01-2013.jpg|P|3|d3cdb0|bdb596|2|
Schaufußstraße 28|BuNT|4|Schaufußstraße 28@|P|8|d5d5d1|c6c3b9|2|
Schaufußstraße 28b|FnFN|4|Schaufußstraße 28b@|P|8|d5d3cd|c6c0b4|2|{"klinker":1,"achsen":[[124,2]]}
Schaufußstraße 30|Fvg6|4|Schaufußstraße 30-30c@|P|8|b98d74|c3b79f|2|{"laeden":1}
Schaufußstraße 32-42|CyB1|4|Schaufußstraße 38-40@|P|7|d6d5cf|c9c5ba|3|
Tauscherstraße 15|E8JJ|4|Tauscherstraße 15-17@|P|8|d6cfb0|c4b48f|2|{"laeden":1}
Tauscherstraße 17|ECLU|4|Tauscherstraße 15-17@|P|8|d6cfb0|c4b48f|2|{"laeden":1}
Tauscherstraße 19|BD5P|4|Tauscherstraße 19 09-2012.jpg|P|8|d6cfb0|c4b48f|2|{"laeden":1}
Tauscherstraße 21-25|FT9z|4|Tauscherstraße 21-25@|P|8|d6cfb0|c4b48f|2|{"laeden":1}
Tauscherstraße 40|Gf1s|4|Tauscherstraße 40-42@|P|8|a9bfa0|c6c8b8|3|{"klinker":1}
Tauscherstraße 42|DF8w|4|Tauscherstraße 40-42@|P|8|a9bfa0|c6c8b8|3|{"klinker":1}
Jüngststraße 6|HNVC|4|Jüngststraße 6-8 01-2013.jpg|P|2|d9c17c|b9a678|2|{"achsen":[[131,4]]}
Jüngststraße 8|GdDY|4|Jüngststraße 6-8 01-2013.jpg|P|2|d9c17c|b9a678|2|{"achsen":[[131,4]]}
Oehmestraße 14|IK6F|4|Oehmestraße 14@|P|3|a59880|b5a98e|2|{"stein":1,"achsen":[[118,4]]}
Heinrich-Schütz-Straße 17|C7Vs|4|Heinrich-Schütz-Straße 19-21 09-2012.jpg|P|8|d6d3c6|c9c2ae|3|{"laeden":0}
Heinrich-Schütz-Straße 19|Gwzm|4|Heinrich-Schütz-Straße 19-21 09-2012.jpg|P|8|dcbf7c|cdb887|3|
Heinrich-Schütz-Straße 21|J2kZ|4|Heinrich-Schütz-Straße 19-21 09-2012.jpg|P|8|dcbf7c|cdb887|3|
Heinrich-Schütz-Straße 21b|F95C|4|Heinrich-Schütz-Straße 19-21 09-2012.jpg|P|8|d3834f|cdb494|3|
Maystraße 34|GPao|4|Maystraße 34@|P|7|b5a386|d2ccbc|2|
Tolkewitzer Straße 15|G7ON|6|Tolkewitzer Straße 15-17@|P|8|c8c4b0|bdb59b|2|
Tolkewitzer Straße 17|GGkZ|6|Tolkewitzer Straße 15-17@|P|8|c8c4b0|bdb59b|2|
Tolkewitzer Straße (Nordhaus der Anlage 15-17)|D7Ar|6|Tolkewitzer Straße 15-17@|P|8|c8c4b0|bdb59b|2|
Tolkewitzer Straße 50|DA4f|4|Tolkewitzer Straße 50@|P|3|a99c84|9c9078|2|{"stein":1}
"""

# Nur Putz- und Werksteinfarbe nach Foto, Gliederung bleibt die der Karte: Adresse | Kennung | Kachel | Foto | Wandfarbe | Werksteinfarbe. Gilt nach der Streuung, damit sich die Nachbarhäuser nicht mit ändern.
NUR_FARBE = r"""
Draesekestraße 13|DESNATPU1000B2il|4|Draesekestraße Dresden 2020-04-19 .jpg|cdc2a4|b3a27e
Draesekestraße 17|DESNATPU1000GWw2|4|Drasekestraße Dresden 2020-04-06.jpg|a4c86c|d9d6cd
"""

# Wandtöne nach den Fotos mit ihrer ungefähren Häufigkeit: Weiß, Creme, Sand, Hellgrau, Grünweiß, Beige überwiegen, Gelb, Ocker, Rosa, Lachs, Grün und Graublau sind seltener
TOENE = dict(d0d0ca=4, d6cdb0=4, c6b594=3, c1c0b8=3, cbd0ba=3, ccb9a4=3, d8c68c=2, d2b57c=1.5, cda593=1.5, d3ae8d=1.5, bcc6aa=1.5, b7bfc2=1)
UMKREIS = 75.0                                                            # so weit um die Häuser der Tabelle


def lab(ton):
    r, g, b = ((int(ton[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
    f = [w ** (1 / 3) for w in ((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.9505, 0.2126 * r + 0.7152 * g + 0.0722 * b, (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.089)]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])


def streuung(tiles, aus):
    """Altbauten (Putz, Epochen 4 bis 8, Grundfläche 70 bis 500 m²) ohne Foto und Modell: ein Ton nach Häufigkeit, der sich von den drei nächsten Häusern sichtbar abhebt"""
    ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/models/blasewitz")
    eigen = set()
    fest, fremd = {w["gid"]: w["look"]["wall"] for w in aus.values() if isinstance(w, dict)}, set()
    for teil in sorted(os.listdir(ziel)):
        for datei in ("modelle.json", "aussehen.json") if os.path.isdir(os.path.join(ziel, teil)) else ():
            q = os.path.join(ziel, teil, datei)
            if os.path.exists(q) and not (teil == "ost" and datei == "aussehen.json"):
                w = json.load(open(q, encoding="utf-8"))
                fremd |= {g for l in w.values() for m in l for g in m["weg"]} if datei == "modelle.json" else set(w)
                if teil == "ost":
                    eigen |= {g for l in w.values() for m in l for g in m["weg"]}
    haus, mein = [], []
    for k in (S4, S6):
        for art in ("lod2_parts", "dom_blocks"):                          # im Spiel durch andere Bauteile ersetzt
            q = os.path.join(ziel, "../facade", art, k + ".json")
            fremd |= set(json.load(open(q, encoding="utf-8")).get("weg", [])) if os.path.exists(q) else set()
        for b in json.load(open(os.path.join(tiles, k, "city.json"), encoding="utf-8"))["buildings"]:
            r = [p[:2] for p in b["rings"][0]]
            x, z = sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)
            a = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(r, r[1:] + r[:1]))) / 2
            ton = fest.get(b["gid"][-4:])
            if b["gid"] in eigen:
                mein.append((x, z))
            if ton:
                mein.append((x, z))
                haus.append([x, z, ton])
            elif b["gid"] not in fremd and b["style"] == 0 and 4 <= b["era"] <= 8 and 70 <= a <= 500 and b["eave"] > 4.5 and b["kind"] in ("apartments", "yes", "detached", "house", "residential") and not b.get("stacked"):
                haus.append([x, z, None, b["gid"], k])
                fremd.add(b["gid"])                                       # weitere Teile desselben Hauses nicht noch einmal
    n = 0
    for h in sorted((h for h in haus if h[2] is None), key=lambda h: (round(h[0] / 40), h[1])):
        if min(math.dist(h[:2], m) for m in mein) > UMKREIS:
            continue
        nah = [lab(q[2]) for q in sorted((q for q in haus if q[2] and math.dist(h[:2], q[:2]) < 60), key=lambda q: math.dist(h[:2], q[:2]))[:3]]
        frei = {t: min([math.dist(lab(t), q) for q in nah] or [99]) for t in TOENE}
        los = lambda t: ((zlib.crc32((h[3] + t).encode()) % 9973 + 1) / 9974) ** (1 / TOENE[t])  # noqa: E731
        h[2] = max([t for t in TOENE if frei[t] > 11] or [max(frei, key=frei.get)], key=los)
        aus["ohne Foto %s" % h[3]] = {"gid": h[3], "kachel": h[4], "foto": "", "look": {"wall": h[2]}}
        n += 1
    print(n, "Wandfarben ohne Foto")


def geschosse(aus):
    """Feste Geschosszahl oder niedrigerer Sockel für Kartenhäuser, an denen sonst ein Wandstreifen ohne Fenster bliebe (geschosse.py)"""
    q = os.path.join(os.path.dirname(os.path.abspath(__file__)), "geschosse.json")
    kachel = {}
    for k in (S4, S6) if len(sys.argv) > 1 else ():
        for b in json.load(open(os.path.join(sys.argv[1], k, "city.json"), encoding="utf-8"))["buildings"]:
            kachel[b["gid"][-4:]] = (b["gid"], k)
    da = {w["gid"][-4:]: w["look"] for w in aus.values() if isinstance(w, dict)}
    q_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/models/blasewitz/ost/modelle.json")
    fertig = {g[-4:] for l in json.load(open(q_, encoding="utf-8")).values() for m in l for g in m["weg"]}          # inzwischen mit eigenem Modell
    for g, look in json.load(open(q, encoding="utf-8")).items() if kachel else ():
        if g in fertig:
            continue
        if g in da:
            for a, w in look.items():
                da[g].setdefault(a, w)
        elif g in kachel:
            aus["Geschosse %s" % g] = {"gid": kachel[g][0], "kachel": kachel[g][1], "foto": "", "look": look}


def main():
    aus = {"_": "Erzeugt von vorgaben.py aus der Tabelle dort"}
    for z in T.strip().split("\n"):
        adr, g, k, foto, art, era, wand, stein, st, mehr = z.split("|")
        look = {"balkon": [], "erker": [], "zwerch": [], "turm": False, "laeden": 0, "style": 6 if art == "K" else 0, "era": int(era), "wall": wand, "trim": stein, "st": int(st)}
        look.update(json.loads(mehr or "{}"))
        aus[adr] = {"gid": g, "kachel": S4 if k == "4" else S6, "foto": foto.replace("@", F), "look": look}
    n = len(aus) - 1
    if len(sys.argv) > 1:
        streuung(sys.argv[1], aus)
    geschosse(aus)
    for w in aus.values():                                                # Ohne Foto sagt die Vorgabe nichts über das Dach, dort gelten die Regeln aus blasewitz_dach.gd weiter
        if isinstance(w, dict) and not w["foto"]:
            w["look"]["dachregel"] = 1
    for z in NUR_FARBE.strip().split("\n"):
        adr, g, k, foto, wand, stein = z.split("|")
        look = {**aus.pop("ohne Foto " + g, {"look": {}})["look"], "wall": wand, "trim": stein, "dachregel": 1}
        aus[adr] = {"gid": g, "kachel": S4 if k == "4" else S6, "foto": foto, "look": look}
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "aussehen.json"), "w", encoding="utf-8") as f:
        f.write("{\n" + ",\n".join(" %s: %s" % (json.dumps(a, ensure_ascii=False), json.dumps(w, ensure_ascii=False)) for a, w in aus.items()) + "\n}\n")
    print(n, "Vorgaben nach Foto")


if __name__ == "__main__":
    main()
