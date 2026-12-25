"""Kann build.py mit diesen Fahrzeugmodellen etwas anfangen? Vorprüfung vor dem teuren Bau, reines Python ohne Blender.

  python3 tools/damage/precheck.py <Ordner mit den GLB> [Namen …]

build.py setzt die Schadensfassung aus fünf festen Paaren von Knoten und Werkstoff zusammen und rechnet ohne Knotenlage. Was es nicht
kennt, fehlte dem Wagen vom ersten Treffer an, ohne dass der Bau etwas meldete. Geprüft werden deshalb Knoten, Werkstoffe, Lage, die
Werkstoffnummern in UV.x und dass jedes Rad da ist. Rückgabe 1, sobald ein Modell nicht passt."""
import array
import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NEED = {("Body", "CarPaint"), ("Body", "CarDetail"), ("Glass", "Glass"), ("Interior", "CarDetail"), ("Lights", "LampEmit")}
FREE = re.compile(r"^(Far|Shade|Wheel_|Rim_|Tire_)")          # Fernmodell und Räder übernimmt der Bau unverändert, den Schattenkörper verformt das Spiel
SRC = open(os.path.join(HERE, "build.py"), encoding="utf-8").read()
KINDS = re.search(r'^KIND = .*?enumerate\("([^"]+)"', SRC, re.M).group(1).split()
MODELS = json.loads(re.search(r"^MODELS = (\[.*?\])", SRC, re.M | re.S).group(1))


def kinds(g, blob, acc):
    """Werkstoffnummern (ganzzahliger Teil von UV.x) eines Netzes"""
    a = g["accessors"][acc]
    v = g["bufferViews"][a["bufferView"]]
    at = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    step = v.get("byteStride", 8) // 4
    f = array.array("f", blob[at:at + ((a["count"] - 1) * step + 2) * 4])
    return {int((x + 0.01) // 1) for x in f[0::step]}         # wie Soup.kind()


def check(path):
    raw = open(path, "rb").read()
    n = struct.unpack("<I", raw[12:16])[0]
    g, blob = json.loads(raw[20:20 + n]), raw[28 + n:]
    bad, seen = [], []
    for nd in g["nodes"]:
        nm = nd["name"]
        if "mesh" not in nd or FREE.match(nm):
            continue
        if any(abs(x) > 1e-6 for x in nd.get("translation", [])) or "matrix" in nd or any(abs(x) > 1e-6 for x in nd.get("rotation", [0, 0, 0, 1])[:3]) \
                or any(abs(x - 1) > 1e-6 for x in nd.get("scale", [])):
            bad.append("Knoten %s hat eine eigene Lage" % nm)
        for p in g["meshes"][nd["mesh"]]["primitives"]:
            key = (nm, g["materials"][p["material"]]["name"] if "material" in p else "ohne Werkstoff")
            tris = g["accessors"][p["indices"]]["count"] // 3 if "indices" in p else 0
            if key not in NEED:
                bad.append("%s/%s ist unbekannt, %d Dreiecke gingen verloren" % (*key, tris))
            elif key in seen:
                bad.append("%s/%s kommt doppelt vor, nur das letzte Stück bliebe" % key)
            seen.append(key)
            if key[1] == "CarDetail" and key in NEED:
                far = sorted(k for k in kinds(g, blob, p["attributes"]["TEXCOORD_0"]) if not 0 <= k < len(KINDS))
                if far:
                    bad.append("%s/%s nutzt Werkstoffnummern %s, bekannt sind 0 bis %d" % (*key, far, len(KINDS) - 1))
    bad += ["%s/%s fehlt" % k for k in sorted(NEED - set(seen))]
    names = {nd["name"] for nd in g["nodes"]}
    bad += ["Rad %s fehlt" % w for w in ("Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR") if w not in names]
    return bad


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    wrong = 0
    for nm in sys.argv[2:] or MODELS:
        f = os.path.join(sys.argv[1], nm + ".glb")
        bad = check(f) if os.path.exists(f) else ["Datei fehlt"]
        wrong += bool(bad)
        print("%-20s %s" % (nm, "gut" if not bad else "FALSCH: " + "; ".join(bad)))
    print("URTEIL %d Modelle passen nicht zu build.py" % wrong)
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
