"""Verzeichnis der Modelle in godot/assets/models/reick schreiben, mit dem Werkzeug aus tools/blender/loschwitz."""
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "../loschwitz"))
import importlib.util          # noqa: E402

s = importlib.util.spec_from_file_location("verzeichnis", os.path.join(HIER, "../loschwitz/manifest.py"))
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)
m.ZIEL = os.path.join(HIER, "../../../godot/assets/models/reick")
m.TEXT = {
    "gasometer.glb": ("gasometer.py", "Großer Gasbehälter von Hans Erlwein in Dresden-Reick (1908) im heutigen Zustand: Stahlbetonmantel mit fünf Treppentürmen, oben offen, das Dach wurde 1998 gesprengt."),
    "panometer.glb": ("panometer.py", "Gasbehälter II der Gasanstalt Reick (1878), heute Panometer: Sandsteinrund mit 36 Achsen, flachem Kuppeldach und Laterne."),
}
m.main()
p = os.path.join(m.ZIEL, "MANIFEST.json")
with open(p, encoding="utf-8") as f:
    d = json.load(f)
for e in d:
    e["source"] = e["source"].replace("/loschwitz/", "/reick/")
with open(p, "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
    f.write("\n")
