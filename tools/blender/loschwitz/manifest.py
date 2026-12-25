"""Verzeichnis der Modelle in godot/assets/models/loschwitz schreiben: Hülle, Dreiecke und Werkstoffe aus den GLB-Dateien, dazu Herkunft der Maße."""
import json
import os
import struct

ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/models/loschwitz")
QUELLE = "Maße aus DOM1, DGM1 und LoD2 (GeoSN, dl-de/by-2-0) und OpenStreetMap (ODbL), Einzelheiten nach Fotos geschätzt. Keine fremden Texturen oder Modellteile."
TEXT = {
    "sb_strecke.glb": ("sb_strecke.py", "Schwebebahn Loschwitz: Stützen, Träger, Seil und Sockel in drei Abschnitten, Stufen nah, mittel, fern und weit, dazu Kollision."),
    "sb_tal.glb": ("sb_tal.py", "Talstation der Schwebebahn an der Pillnitzer Landstraße mit Flügelmauern, Vorhalle und Bahnsteighalle."),
    "sb_berg.glb": ("sb_berg.py", "Bergstation Oberloschwitz mit Maschinenhaus, Bahnsteighalle und Aussichtsplattform."),
    "sb_wagen.glb": ("sb_wagen.py", "Wagen der Schwebebahn mit Gehänge und Laufwerk. Das Wappen ist nur vereinfacht angedeutet."),
    "ss_strecke.glb": ("ss_strecke.py", "Standseilbahn Körnerplatz–Weißer Hirsch: Gleis mit Abtscher Ausweiche, Viadukt mit elf Stahljochen, Brücke über den Rietschelweg, Mauern und beide Tunnel."),
    "ss_tal.glb": ("ss_tal.py", "Talstation der Standseilbahn: Halle mit gewölbtem Wellblechdach, Bahnsteig und Kassenhaus."),
    "ss_berg.glb": ("ss_berg.py", "Bergstation Weißer Hirsch: Empfangshaus aus Klinker mit Fachwerkgiebeln und Dachreiter, dahinter die Bahnsteighalle."),
    "ss_wagen.glb": ("ss_wagen.py", "Wagen der Standseilbahn. Das Wappen ist nur vereinfacht angedeutet."),
    "pl_marie.glb": ("pl_marie.py", "Villa Marie am Blauen Wunder mit Turm, Loggia und Pergola über dem Elbufer."),
    "pl_schiller.glb": ("pl_schiller.py", "Schillergarten in Blasewitz: Gasthaus mit Fachwerkgiebeln, verglaste Veranda, Biergarten und Pavillon."),
    "pl_koerner.glb": ("pl_koerner.py", "Eckhaus am Körnerplatz: Klinker und Sandstein, Mittelrisalit mit Loggien, Uhrgiebel und zwei Seitengiebel."),
    "pl_luisenhof.glb": ("pl_luisenhof.py", "Luisenhof am Weißen Hirsch: Zinnenturm, Altbau, Glasgiebel, Balkonbänder und Aussichtsterrasse."),
    "pl_sanremo.glb": ("pl_sanremo.py", "Villa San Remo am Weißen Hirsch mit Turm und Volutengiebeln."),
    "pl_saloppe.glb": ("pl_saloppe.py", "Wasserwerk Saloppe an der Elbe: Maschinenhalle mit Lichtband, drei Türme und Freitreppe."),
}


def lies(pfad):
    with open(pfad, "rb") as f:
        f.read(12)
        n = struct.unpack("<II", f.read(8))[0]
        return json.loads(f.read(n))


def main():
    aus = []
    for datei, (skript, text) in TEXT.items():
        p = os.path.join(ZIEL, datei)
        g = lies(p)
        a = g["accessors"]
        lo, hi, stufen = [1e9] * 3, [-1e9] * 3, {}
        for k in g["nodes"]:
            if "mesh" not in k:
                continue
            for t in g["meshes"][k["mesh"]]["primitives"]:
                q = a[t["attributes"]["POSITION"]]
                lo = [min(x, y) for x, y in zip(lo, q["min"])]
                hi = [max(x, y) for x, y in zip(hi, q["max"])]
                stufen[k["name"]] = stufen.get(k["name"], 0) + a[t.get("indices", t["attributes"]["POSITION"])]["count"] // 3
        aus.append({"file": datei, "bbox_min": [round(x, 3) for x in lo], "bbox_max": [round(x, 3) for x in hi], "tris": stufen,
                    "materials": sorted(m["name"] for m in g.get("materials", [])), "source": "tools/blender/loschwitz/" + skript,
                    "origin": QUELLE, "notes": text, "size_bytes": os.path.getsize(p)})
    with open(os.path.join(ZIEL, "MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(aus, f, ensure_ascii=False, indent=1)
        f.write("\n")
    for e in aus:
        print(e["file"], round(e["size_bytes"] / 1e6, 2), "MB", sum(e["tris"].values()), "Dreiecke", len(e["materials"]), "Werkstoffe")


if __name__ == "__main__":
    main()
