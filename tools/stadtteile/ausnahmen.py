"""Nimmt Häuser aus den Stadtteiltabellen, die andere Teile des Projekts selbst gestalten.

    python ausnahmen.py [--nur-zaehlen]

Liest tools/stadtteile/ausnahmen/<name>.json: {"profil": [Kennungen], "garten": [Kennungen]}, volle Hauskennung ohne Teilnummer.
Entfernt die Einträge aus godot/assets/stadtteile/<kachel>.json und gaerten/<kachel>.json. Die Lose der Nachbarn bleiben, wie sie sind.
Nach jedem Lauf von tabelle.py oder gaerten.py erneut ausführen, beide schreiben alle Einträge neu.
"""
import json
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
ZIEL = HIER.parents[1] / "godot/assets/stadtteile"


def main():
    weg = {"profil": set(), "garten": set()}
    for f in sorted((HIER / "ausnahmen").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        for k in weg:
            weg[k] |= set(d.get(k, []))
    n = {"profil": 0, "garten": 0}
    for f in sorted(ZIEL.glob("*_*.json")) + sorted((ZIEL / "gaerten").glob("*_*.json")):
        garten = f.parent.name == "gaerten"
        d = json.loads(f.read_text(encoding="utf-8"))
        if garten:
            neu = [z for z in d if z[0] not in weg["garten"]]
            fort = len(d) - len(neu)
        else:
            neu = {"v": d["v"], "h": {g: e for g, e in d["h"].items() if g not in weg["profil"]}}
            fort = len(d["h"]) - len(neu["h"])
        n["garten" if garten else "profil"] += fort
        if fort and "--nur-zaehlen" not in sys.argv:
            f.write_text(json.dumps(neu, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("entfernt:", n, "genannt:", {k: len(v) for k, v in weg.items()})


if __name__ == "__main__":
    main()
