"""Macht die GLB des Blauen Wunders kleiner, ohne dass man im Spiel etwas davon sieht.  python3 -I schlank.py <datei.glb>

Blender schreibt Eckpunktfarben mit 16 Bit je Kanal, Godot legt sie beim Import ohnehin mit 8 Bit ab. Die zweite
Texturkoordinate (Abstand zur Schmutzkante) lesen nur Stahl- und Steinshader, Holz, Laternenglas und Gitter nicht."""
import array
import json
import struct
import sys

SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
COUNT = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
NO_UV2 = ("BridgeTimber", "BridgeWood", "BridgeLampGlass", "BridgeMesh")


def run(path):
    data = open(path, "rb").read()
    n = struct.unpack("<I", data[12:16])[0]
    g = json.loads(data[20:20 + n])
    old = data[28 + n:]
    for m in g["meshes"]:
        for p in m["primitives"]:
            if g["materials"][p["material"]]["name"] in NO_UV2:
                p["attributes"].pop("TEXCOORD_1", None)
    used = {}                                   # nur noch benutzte Zugriffe, neu gezählt
    colors = set()
    for m in g["meshes"]:
        for p in m["primitives"]:
            for k, i in p["attributes"].items():
                used.setdefault(i, len(used))
                if k.startswith("COLOR"):
                    colors.add(i)
            used.setdefault(p["indices"], len(used))
    out = bytearray()
    acc, views = [], []
    for i in used:
        a = dict(g["accessors"][i])
        v = g["bufferViews"][a["bufferView"]]
        assert "byteStride" not in v and "sparse" not in a, "unerwarteter Aufbau"
        o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        raw = old[o:o + a["count"] * SIZE[a["componentType"]] * COUNT[a["type"]]]
        if i in colors and a["componentType"] == 5123:
            wide = array.array("H")
            wide.frombytes(raw)
            raw = bytes((c + 128) // 257 for c in wide)
            a["componentType"] = 5121
            a.pop("min", None)
            a.pop("max", None)
        a["bufferView"] = len(views)
        a.pop("byteOffset", None)
        w = {"buffer": 0, "byteOffset": len(out), "byteLength": len(raw)}
        if "target" in v:
            w["target"] = v["target"]
        views.append(w)
        acc.append(a)
        out += raw + b"\0" * (-len(raw) % 4)
    for m in g["meshes"]:
        for p in m["primitives"]:
            p["attributes"] = {k: used[i] for k, i in p["attributes"].items()}
            p["indices"] = used[p["indices"]]
    assert not g.get("images") and not g.get("skins") and not g.get("animations"), "nur für reine Netze gedacht"
    g["accessors"], g["bufferViews"], g["buffers"] = acc, views, [{"byteLength": len(out)}]
    js = json.dumps(g, separators=(",", ":"), ensure_ascii=False).encode()
    js += b" " * (-len(js) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(out)))
        f.write(struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(out), b"BIN\0") + out)
    print("GLB %.2f -> %.2f MB" % (len(data) / 1e6, (28 + len(js) + len(out)) / 1e6))


if __name__ == "__main__":
    run(sys.argv[1])
