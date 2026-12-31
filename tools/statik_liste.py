"""Schreibt godot/scripts/statik_liste.gd: alle statischen Felder, die Behälter oder Objekte halten können.

main.gd leert sie beim Beenden, sonst gibt Godot die darin gehaltenen Ressourcen erst nach dem Renderer frei (Absturz beim Beenden).
Nach neuen statischen Feldern erneut aufrufen: python tools/statik_liste.py. Kontrolle: Lauf mit --statik (dev/statik_pruef.gd).
"""
import re
from pathlib import Path

ORT = Path(__file__).resolve().parent.parent / "godot/scripts"
WERT = re.compile(r"^(bool|int|float|String|StringName|Vector\w*|Color|Rect2i?|Basis|Transform\w*|Plane|AABB|Mutex|Semaphore|Callable|RID|Packed\w+)\b")
aus = {}
for p in sorted(ORT.rglob("*.gd")):
    if "dev" in p.parts or p.name == "statik_liste.gd":
        continue
    for m in re.finditer(r"^static var (\w+)\s*(?::\s*([\w\[\], ]+?))?\s*(?::?=\s*(.*))?$", p.read_text(), re.M):
        name, typ, wert = m[1], (m[2] or "").strip(), (m[3] or "").strip()
        if WERT.match(typ) or (not typ and (re.match(r"^(-?[\d.]+|true|false|\"|&\"|PI|TAU|INF)", wert) or WERT.match(wert))):
            continue
        aus.setdefault(p.relative_to(ORT).as_posix(), []).append(name)
z = ["extends RefCounted", "## Erzeugt von tools/statik_liste.py, nicht von Hand ändern: statische Felder, die main.gd beim Beenden leert", "",
     "const LISTE := {"]
z += ['\t"%s": [%s],' % (k, ", ".join('"%s"' % n for n in v)) for k, v in aus.items()]
(ORT / "statik_liste.gd").write_text("\n".join(z + ["}", ""]))
print(len(aus), "Skripte", sum(map(len, aus.values())), "Felder")
