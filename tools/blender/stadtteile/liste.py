"""Schreibt godot/assets/models/stadtteile/MANIFEST.json: Dreiecke je Stufe, Werkstoffe und Größe aller Einzelbauten.

    python liste.py
"""
import json
import struct
from pathlib import Path

ORT = Path(__file__).resolve().parent / "../../../godot/assets/models/stadtteile"
BAU = {"technische_sammlungen": "Technische Sammlungen (früher Kamerawerk), Junghansstraße 1", "pfunds_molkerei": "Pfunds Molkerei, Bautzner Straße 79", "ballhaus_watzke": "Ballhaus Watzke, Kötzschenbroder Straße 1",
       "dresdner_muehle": "Dresdner Mühle, Hamburger Straße", "laubegaster_werft": "Laubegaster Werft, Österreicher Straße 95"}
aus = []
for d in sorted(ORT.glob("*.glb")):
    b = d.read_bytes()
    g = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]])
    z = {}
    for m in g["meshes"]:
        z[m["name"].rsplit("_", 1)[1]] = z.get(m["name"].rsplit("_", 1)[1], 0) + sum(g["accessors"][p["indices"]]["count"] // 3 for p in m["primitives"])
    aus.append({"file": d.name, "bau": BAU[d.stem], "tris": z, "materials": sorted(m["name"] for m in g["materials"]), "script": "tools/blender/stadtteile/%s.py" % d.stem,
                "quellen": "Grundriss LoD2 und Höhen DOM1: © GeoSN, dl-de/by-2-0; Gestaltung nach frei lizenzierten Fotos nachgebaut, keine Fotos enthalten"})
(ORT / "MANIFEST.json").write_text(json.dumps(aus, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(aus), "Bauten,", {a["file"]: a["tris"] for a in aus})
