"""Verzeichnis der Brückenmodelle: liest alle .glb im Modellordner und schreibt MANIFEST.json (Dreiecke, Stoffe, Quelle).
Einträge fremder Dateien bleiben stehen, noch nicht vorhandene Modelle werden übersprungen. Aufruf nach jedem Neubau: python3 manifest.py"""
import json
import os
import struct

HIER = os.path.dirname(os.path.abspath(__file__))
ORDNER = os.path.join(HIER, "..", "..", "..", "godot", "assets", "models", "bruecken")
NAMEN = {
    "waldschloesschen": "Waldschlößchenbrücke", "fluegelweg": "Flügelwegbrücke", "autobahn_a4": "Autobahnbrücke A 4",
    "niederwartha_strasse": "Niederwarthaer Straßenbrücke", "niederwartha_bahn": "Eisenbahnbrücke Niederwartha",
    "molenbruecke": "Molenbrücke", "hafenbruecke": "Hafenbrücke", "budapester": "Brücke Budapester Straße",
    "bismarckbruecke": "Bismarckbrücke",
}
# Stadtbrücken: Name und Skript, mehrere Modelle kommen aus demselben Skript. Datenblatt ist docs/bruecken_stadt.md
STADT = {
    "nossener": ("Nossener Brücke", "build_nossener"), "nossener_zwickauer": ("Nossener Brücke über der Zwickauer Straße", "build_nossener"),
    "loebtauer_nord": ("Löbtauer Brücke, Nordteil", "build_loebtauer"), "loebtauer_rampe": ("Löbtauer Brücke, Rampen am Emerich-Ambros-Ufer", "build_loebtauer"),
    "loebtauer_sued": ("Löbtauer Brücke, Südteil", "build_loebtauer"), "loebtauer_strasse": ("Löbtauer Straße über die Weißeritz", "build_weisseritz"),
    "froebelstrasse": ("Fröbelstraße über die Weißeritz", "build_weisseritz"), "hamburger": ("Hamburger Straße über die Weißeritz", "build_hamburger"),
    "absperrung": ("Absperrung gesperrter Fahrbahnen (Schranke, Leitbake, Verbotszeichen)", "absperrung"),
}


def lesen(pfad):
    """Dreiecke je Art (nah, fern, Kollision) und Stoffe aus dem Kopf der Datei"""
    b = open(pfad, "rb").read()
    j = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]])
    z, stoffe = {"nah": 0, "fern": 0, "kollision": 0}, set()
    for n in j["nodes"]:
        if "mesh" not in n:
            continue
        art = {"FERN": "fern", "KOL": "kollision"}.get(n["name"].split("_")[0], "nah")
        for q in j["meshes"][n["mesh"]]["primitives"]:
            z[art] += j["accessors"][q["indices"]]["count"] // 3
            if art != "kollision" and "material" in q:
                stoffe.add(j["materials"][q["material"]]["name"])
    return z, sorted(stoffe), len(b)


def main():
    ziel = os.path.join(ORDNER, "MANIFEST.json")
    alt = json.load(open(ziel, encoding="utf-8")) if os.path.exists(ziel) else []
    neu = {e["file"]: e for e in alt}
    alle = [(n, t, "build_" + n, "docs/bruecken.md") for n, t in NAMEN.items()] + [(n, t, s, "docs/bruecken_stadt.md") for n, (t, s) in STADT.items()]
    for name, titel, skript, blatt in alle:
        if not os.path.exists(os.path.join(ORDNER, name + ".glb")):
            print("fehlt noch:", name)
            continue
        z, stoffe, groesse = lesen(os.path.join(ORDNER, name + ".glb"))
        neu[name + ".glb"] = {
            "file": name + ".glb", "tris": z["nah"], "tris_fern": z["fern"], "tris_kollision": z["kollision"], "materials": stoffe,
            "source": "tools/blender/bruecken/%s.py" % skript, "license": "eigenes Modell",
            "notes": titel + ", nach Fotos und Geodaten gebaut. Maße und Quellen: %s. Wiederholteile sind je einmal gezählt." % blatt,
            "size_bytes": groesse,
        }
    with open(ziel, "w", encoding="utf-8") as f:
        json.dump([neu[k] for k in sorted(neu)], f, ensure_ascii=False, indent=1)
        f.write("\n")
    for k in sorted(neu):
        print(k, neu[k].get("tris"), neu[k].get("tris_fern"), neu[k].get("size_bytes"))


if __name__ == "__main__":
    main()
