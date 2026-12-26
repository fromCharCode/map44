"""Sucht an fertigen Hausmodellen offene Streifen zwischen Mauerkrone und Dach sowie Dachflächen, die weit über die Mauer hinausstehen.

  python3 tools/blasewitz/dachluecke.py                     alle Verzeichnisse mit Häusern unter godot/assets/models/blasewitz
  python3 tools/blasewitz/dachluecke.py ost ufer            nur diese Verzeichnisse
  python3 tools/blasewitz/dachluecke.py ost/Haus            ein Haus, auch Pfade zu einzelnen .glb gehen
  python3 tools/blasewitz/dachluecke.py --offen ost         nur die offenen Streifen, ohne die Überstände

Braucht numpy. Rückgabewert 1, wenn offene Streifen gefunden wurden.

Verfahren: Die Mauern kommen aus dem Kollisionskörper (_kollision), alles andere aus der nahen Stufe (_nah). Von oben fällt je Mauer alle 0,5 m ein Lot. 0,75 m hinter der Mauer muss die oberste Fläche höchstens
0,6 m unter der Mauerkrone liegen, sonst ist der Streifen offen („nichts“: dort liegt gar keine Fläche, man sieht durch das Haus). 1,2 m vor der Mauer soll kein Dach mehr sein.

Kein Fehler sind meist: offene Loggien und Dachterrassen, Blendgiebel und Attiken über einem flachen Dach, weite Dachüberstände nach Foto. Eine einzelne Probe
(0,5 m) an einer Hausecke kann ein Messfehler sein. „nichts“ immer ansehen.
"""
import json, os, struct, sys
import numpy as np

ORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "godot", "assets", "models", "blasewitz")
TYP = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
DACH = ("Dach", "Schiefer", "Biber", "Blech", "Ziegel", "Kupfer")


def lade(pfad, name):
    """Dreiecke (n, 3, 3) und Werkstoffnamen aller Knoten, in deren Namen name vorkommt. Ohne solchen Knoten None"""
    d = open(pfad, "rb").read()
    n = struct.unpack("<I", d[12:16])[0]
    j, b = json.loads(d[20:20 + n]), d[28 + n:]

    def feld(i):
        a = j["accessors"][i]
        w, k = j["bufferViews"][a["bufferView"]], {"SCALAR": 1, "VEC3": 3}[a["type"]]
        return np.frombuffer(b, TYP[a["componentType"]], a["count"] * k, w.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)

    T, M = [], []
    for kn in j["nodes"]:
        if "mesh" in kn and name in kn.get("name", ""):
            for p in j["meshes"][kn["mesh"]]["primitives"]:
                P, I = feld(p["attributes"]["POSITION"]).astype(float), feld(p["indices"]).reshape(-1, 3).astype(int)
                T.append(P[I])
                M += [j["materials"][p["material"]]["name"] if "material" in p else "?"] * len(I)
    return (np.concatenate(T), np.array(M)) if T else None


def treffer(T, O, D, weit):
    """Trifft der Strahl von O in Richtung D innerhalb von weit eine Fläche?"""
    a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    h = np.cross(D, e2)
    det = (e1 * h).sum(1)
    ok = abs(det) > 1e-9
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = O - a
    u, q = (s * h).sum(1) * inv, np.cross(s, e1)
    w, t = (D * q).sum(1) * inv, (e2 * q).sum(1) * inv
    return bool((ok & (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6) & (t > 0.0) & (t < weit)).any())


def oben(T, M, x, z):
    """Oberste Fläche über (x, z): Höhe, Werkstoff und Höhe der nächsten Fläche mindestens 0,6 m darunter"""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    d = (b[:, 2] - c[:, 2]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 2] - c[:, 2])
    ok = abs(d) > 1e-7
    i = np.where(ok, 1 / np.where(ok, d, 1), 0)
    l1 = ((b[:, 2] - c[:, 2]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (z - c[:, 2])) * i
    l2 = ((c[:, 2] - a[:, 2]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (z - c[:, 2])) * i
    k = np.where(ok & (l1 >= -1e-6) & (l2 >= -1e-6) & (l1 + l2 <= 1 + 1e-6))[0]
    if not len(k):
        return -99.0, "nichts", -99.0
    y = l1[k] * a[k, 1] + l2[k] * b[k, 1] + (1 - l1[k] - l2[k]) * c[k, 1]
    m = int(np.argmax(y))
    r = y[y < y[m] - 0.6]
    return float(y[m]), str(M[k[m]]), float(r.max()) if len(r) else -99.0


def pruefe(pfad):
    """Liste (Art, Text) der Befunde eines Modells, None für Modelle unter 2,8 m Höhe (Zäune, Höfe) oder ohne Kollisionskörper"""
    nah, kol = lade(pfad, "_nah"), lade(pfad, "_kollision")
    if nah is None or kol is None or kol[0][:, :, 1].max() < 2.8:
        return None
    (T, M), W = nah, {}
    for t in kol[0]:                                                       # senkrechte Wände: Grundlinie und Oberkante
        n = np.cross(t[1] - t[0], t[2] - t[0])
        if np.linalg.norm(n) < 1e-6 or abs(n[1]) > 0.05 * np.linalg.norm(n):
            continue
        p = sorted({(round(float(q[0]), 2), round(float(q[2]), 2)) for q in t})
        if len(p) == 2:
            W[tuple(p)] = max(W.get(tuple(p), -99), float(t[:, 1].max()))

    def drin(x, z):
        c = False
        for (ax, az), (bx, bz) in W:
            if (az > z) != (bz > z) and x < (bx - ax) * (z - az) / (bz - az) + ax:
                c = not c
        return c

    aus = []
    for (p, q), h in W.items():
        p, q = np.array(p), np.array(q)
        L = float(np.linalg.norm(q - p))
        if L < 0.8:
            continue
        u = (q - p) / L
        n = np.array([u[1], -u[0]])
        if drin(*((p + q) / 2 + n * 0.1)):
            n = -n                                                         # n zeigt nach außen
        lo, ue = [], 0
        for s in np.arange(0.35, L - 0.3, 0.5):
            w = p + u * s
            if drin(*(w - n * 0.75)):
                y, st, _ = oben(T, M, *(w - n * 0.75))
                o, y_ = w + n * 1.0, max(y, 1.0)
                if y < h - 0.6 and all(treffer(T, np.array([o[0], t, o[1]]), np.array([-n[0], 0.0, -n[1]]), 1.25) for t in (y_ + 0.4 * (h - y_), h - 0.5)):
                    lo.append("nichts" if st == "nichts" else "%.1f m tiefer %s" % (h - y, st))
            if not drin(*(w + n * 1.2)):
                y, st, r = oben(T, M, *(w + n * 1.2))
                ue += y > h - 1.5 and r < 2.0 and st.startswith(DACH)
        t = "Wand (%.1f %.1f) bis (%.1f %.1f), %.1f m lang, Krone %.1f" % (*p, *q, L, h)
        if lo:
            aus.append(("offen", "%4.1f m  %s: %s" % (len(lo) * 0.5, t, "nichts" if "nichts" in lo else lo[0])))
        if ue >= 2:
            aus.append(("Überstand", "%4.1f m  %s" % (ue * 0.5, t)))
    return aus


def dateien(w):
    """Pfade zu einem Aufrufwort: Verzeichnis, Verzeichnis/Haus oder Datei"""
    for p in (w, os.path.join(ORT, w), os.path.join(ORT, w + ".glb")):
        if os.path.isfile(p):
            return [p]
        if os.path.isdir(p) and any(f.endswith(".glb") for f in os.listdir(p)):
            return [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.endswith(".glb")]
    sys.exit("Nicht gefunden: %s (Verzeichnisse: %s)" % (w, ", ".join(sorted(os.listdir(ORT)))))


def lauf(worte):
    nur_offen = "--offen" in worte
    worte = [w for w in worte if w != "--offen"] or [d for d in sorted(os.listdir(ORT)) if os.path.isdir(os.path.join(ORT, d)) and any(f.endswith(".glb") for f in os.listdir(os.path.join(ORT, d)))]
    anzahl = offen = ohne = 0
    for w in worte:
        for pfad in dateien(w):
            aus = pruefe(pfad)
            if aus is None:
                ohne += 1
                continue
            anzahl += 1
            aus = [a for a in aus if not nur_offen or a[0] == "offen"]
            offen += any(a[0] == "offen" for a in aus)
            if aus:
                print("%s/%s" % (os.path.basename(os.path.dirname(os.path.abspath(pfad))), os.path.basename(pfad)))
                print("\n".join("  %-9s %s" % a for a in aus))
    print("%d Häuser geprüft, %d mit offenen Streifen, %d Dateien ohne Haus übersprungen" % (anzahl, offen, ohne))
    return 1 if offen else 0


if __name__ == "__main__":
    sys.exit(lauf(sys.argv[1:]))
