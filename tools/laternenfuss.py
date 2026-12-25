"""Straßenleuchten: runde Nahhülle und sparsames Grundmodell.

Altstadtlaterne (streetlamp_old): Im alten Modell hatte der Fuß 12 und der Schaft 8 Kanten, beide steckten ineinander. Aus der
Nähe war das kantig und die Glanzkante am Übergang gezackt. Jetzt gibt es zwei Dateien:
  streetlamp_old.glb      Grundmodell, höchstens 600 Dreiecke. Fuß und Schaft liegen überall innerhalb der Nahhülle.
  streetlamp_old_nah.glb  Nahhülle: Fuß, Schaft, Wülste und Kugeln als runde Drehkörper mit Normalen aus dem Profil. Sie wird nur
                          für die nächsten Laternen gezeichnet (scripts/lamp_near.gd) und verdeckt dort das Grundmodell.
Laternenkopf, Arme und Materialien bleiben unverändert.
Stadtleuchte (streetlamp): Der gerade Mast hatte 24 Ringe ohne Form, der Ausleger doppelt so viele wie nötig.

Aufruf: python3 laternenfuss.py <Ordner mit den Modellen> (schreibt dorthin, mehrfach ausführbar), braucht numpy.
"""
import json
import math
import struct
import sys

import numpy as np

SEG = 32


def wulst(r0, r1, y0, y1, n=4):
    """Halbrund von (r0, y0) über r1 zurück zu (r0, y1)"""
    return [(r0 + (r1 - r0) * math.sin(math.pi * i / n), y0 + (y1 - y0) * (0.5 - 0.5 * math.cos(math.pi * i / n))) for i in range(n + 1)]


def kehle(r0, y0, r1, y1, n=3):
    """Hohlkehle: läuft waagerecht an und senkrecht aus"""
    return [(r1 + (r0 - r1) * (1 - math.sin(math.pi / 2 * i / n)), y1 - (y1 - y0) * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]


# Teilflächen [(Radius, Höhe), ...] von unten nach oben; zwischen zwei Teilflächen liegt eine harte Kante
FUSS = [
    [(0.220, 0.000), (0.220, 0.050)],
    [(0.220, 0.050), (0.212, 0.060)],
    kehle(0.212, 0.060, 0.170, 0.155),
    wulst(0.170, 0.183, 0.155, 0.215),
    kehle(0.170, 0.215, 0.131, 0.330) + [(0.129, 0.380), (0.132, 0.430)],
    wulst(0.132, 0.153, 0.430, 0.545, 6),
    kehle(0.132, 0.545, 0.105, 0.650),
    wulst(0.105, 0.115, 0.650, 0.745),
    kehle(0.105, 0.745, 0.080, 0.850),
]
SCHAFT = [[(0.080, 0.850), (0.071, 1.350)], [(0.071, 1.350), (0.0615, 2.160)], [(0.0615, 2.160), (0.052, 3.010)]]
RINGE = [wulst(0.066, 0.087, 1.360, 1.440, 6), wulst(0.058, 0.085, 2.160, 2.240, 6), wulst(0.050, 0.085, 3.010, 3.090, 6),
         [(0.052, 3.085), (0.062, 3.105), (0.062, 3.140), (0.045, 3.200)]]


def drehkoerper(profil, seg, rillen=0):
    pos, nor, uv, idx = [], [], [], []
    p = np.array(profil, float)
    t = np.gradient(p, axis=0) if len(p) > 2 else np.repeat([p[1] - p[0]], 2, axis=0)
    n = np.c_[t[:, 1], -t[:, 0]]
    n /= np.linalg.norm(n, axis=1)[:, None]
    lauf = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    for k, (r, y) in enumerate(p):
        for i in range(seg + 1):
            a = 2 * math.pi * i / seg
            rr, dr = r, 0.0
            if rillen:                       # Kanneluren: flache Rillen, die zu den Enden hin auslaufen
                tief = 0.0045 * math.sin(math.pi * k / (len(p) - 1)) ** 0.2
                rr -= tief * (0.5 - 0.5 * math.cos(rillen * a))
                dr = -tief * 0.5 * rillen * math.sin(rillen * a)
            c, s = math.cos(a), math.sin(a)
            pos.append((rr * c, y, rr * s))
            # Ableitung längs des Umfangs kippt die Normale in die Rille
            v = np.array([n[k, 0] * (c + dr / rr * s), n[k, 1], n[k, 0] * (s - dr / rr * c)])
            nor.append(v / np.linalg.norm(v))
            uv.append((i / seg, float(lauf[k])))
    w = seg + 1
    for k in range(len(p) - 1):
        for i in range(seg):
            a, b, c, d = k * w + i, k * w + i + 1, (k + 1) * w + i, (k + 1) * w + i + 1
            idx += [(a, c, b), (b, c, d)]
    return np.array(pos), np.array(nor), np.array(uv), np.array(idx)


# Grundmodell: innerhalb der Nahhülle, also schmaler als deren schmalste Stelle (Rillen, Hohlkehlen)
GROB = [(0.215, 0.000), (0.215, 0.052), (0.166, 0.080), (0.166, 0.213), (0.130, 0.250), (0.126, 0.430), (0.148, 0.4875),
        (0.1035, 0.560), (0.0712, 0.850), (0.0550, 2.160), (0.0440, 3.200)]
GROBRINGE = [[(0.064, 1.362), (0.084, 1.400), (0.064, 1.438)], [(0.056, 2.162), (0.082, 2.200), (0.056, 2.238)], [(0.048, 3.012), (0.082, 3.050), (0.048, 3.088)]]


def kugel(mitte, r, seg, ringe):
    p, n, u, t = drehkoerper([(r * math.sin(math.pi * k / ringe) + 1e-5, -r * math.cos(math.pi * k / ringe)) for k in range(ringe + 1)], seg)
    n = p / np.linalg.norm(p, axis=1)[:, None]
    return p + mitte, n, u, t


def pruefe_innen():
    """Grundmodell gegen Nahhülle: kleinster Abstand der Oberflächen in Metern (muss positiv sein)"""
    def radius(teile, y, faktor):
        r = [np.interp(y, [a[1] for a in q], [a[0] for a in q]) for q in teile if q[0][1] <= y <= q[-1][1]]
        return max(r) * faktor if r else 0.0
    schaft = [[(r - 0.0045, y) for r, y in q] for q in SCHAFT]
    # Die Bänder eines n-Ecks liegen in ihrer Mitte um den Faktor cos(pi / n) weiter innen
    return min((max(radius(FUSS + schaft, v, math.cos(math.pi / SEG)), radius(RINGE, v, math.cos(math.pi / 24)))
                - radius([GROB] + GROBRINGE, v, 1.0), v) for v in np.linspace(0.001, 3.199, 6000))


def neu():
    teile = [drehkoerper(q, SEG) for q in FUSS]
    for q in SCHAFT:
        (r0, y0), (r1, y1) = q
        teile.append(drehkoerper([(r0 + (r1 - r0) * f, y0 + (y1 - y0) * f) for f in (0, 0.06, 0.94, 1)], 40, 10))
    teile += [drehkoerper(q, 24) for q in RINGE]
    return teile


def lesen(pfad):
    """GLB mit einem Netz: Grundgerüst und je Material Punkte, Normalen, UV, Dreiecke"""
    roh = open(pfad, "rb").read()
    n = struct.unpack("<I", roh[12:16])[0]
    j = json.loads(roh[20:20 + n])
    daten = roh[28 + n:]

    def feld(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        t = {5126: "<f4", 5123: "<u2", 5125: "<u4"}[a["componentType"]]
        k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        return np.frombuffer(daten, t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)

    teile = {}
    for p in j["meshes"][0]["primitives"]:
        at = p["attributes"]
        teile[j["materials"][p["material"]]["name"]] = [feld(at["POSITION"]).astype(float), feld(at["NORMAL"]).astype(float), feld(at["TEXCOORD_0"]).astype(float),
                                                      feld(p["indices"]).reshape(-1, 3).astype(int)]
    return j, teile


def schreiben(pfad, j, teile, name):
    """teile: Material -> [Punkte, Normalen, UV, Dreiecke]; Materialien und Szene kommen aus j"""
    puffer, views, accs, prim = bytearray(), [], [], []

    def feld(a, typ, art, grenzen=False):
        while len(puffer) % 4:
            puffer.append(0)
        views.append({"buffer": 0, "byteOffset": len(puffer), "byteLength": a.nbytes, "target": 34963 if art == "SCALAR" else 34962})
        puffer.extend(a.tobytes())
        e = {"bufferView": len(views) - 1, "componentType": typ, "count": len(a), "type": art}
        if grenzen:
            e["min"], e["max"] = [float(v) for v in a.min(0)], [float(v) for v in a.max(0)]
        accs.append(e)
        return len(accs) - 1

    mats = [m for m in j["materials"] if m["name"] in teile]
    n = 0
    for i, m in enumerate(mats):
        pos, nor, uv, idx = teile[m["name"]]
        n += len(idx)
        prim.append({"attributes": {"POSITION": feld(pos.astype("<f4"), 5126, "VEC3", True), "NORMAL": feld(nor.astype("<f4"), 5126, "VEC3"),
                                    "TEXCOORD_0": feld(uv.astype("<f4"), 5126, "VEC2")}, "indices": feld(idx.astype("<u2").ravel(), 5123, "SCALAR"), "material": i})
    while len(puffer) % 4:
        puffer.append(0)
    j = dict(j, materials=mats, meshes=[{"name": name, "primitives": prim}], nodes=[{"mesh": 0, "name": name}], bufferViews=views, accessors=accs,
             buffers=[{"byteLength": len(puffer)}])
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    with open(pfad, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(puffer)) + struct.pack("<I4s", len(js), b"JSON") + js
                + struct.pack("<I4s", len(puffer), b"BIN\0") + puffer)
    print("%s: %d Dreiecke" % (pfad.split("/")[-1], n))


def koerper(pos, idx):
    """zusammenhängende Teile als Listen von Dreiecksnummern"""
    orte = {}
    m = [orte.setdefault(tuple(np.round(q, 4)), len(orte)) for q in pos]
    par = list(range(len(orte)))

    def wurzel(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for t in idx:
        a, b, c = (wurzel(m[q]) for q in t)
        par[b] = a
        par[wurzel(c)] = a
    gr = {}
    for k, t in enumerate(idx):
        gr.setdefault(wurzel(m[t[0]]), []).append(k)
    return list(gr.values())


def nur(teil, dreiecke):
    pos, nor, uv, idx = teil
    idx = idx[sorted(dreiecke)]
    benutzt = np.unique(idx)
    um = np.zeros(len(pos), int)
    um[benutzt] = np.arange(len(benutzt))
    return [pos[benutzt], nor[benutzt], uv[benutzt], um[idx]]


def dazu(teil, neue):
    for a, b, c, d in neue:
        teil = [np.r_[teil[0], a], np.r_[teil[1], b], np.r_[teil[2], c], np.r_[teil[3], d + len(teil[0])]]
    return teil


LEER = [np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 2)), np.zeros((0, 3), int)]
KUGELN = [(-0.39, 2.95, 0.0), (0.39, 2.95, 0.0)]


def kandelaber(ordner):
    j, t = lesen(ordner + "/streetlamp_old.glb")
    pos, _, _, idx = t["CastIron"]
    bleibt = []
    for ts in koerper(pos, idx):
        q = pos[idx[ts].ravel()]
        mitte, mass = (q.min(0) + q.max(0)) / 2, q.max(0) - q.min(0)
        mast = np.abs(mitte[[0, 2]]).max() < 0.02 and np.hypot(q[:, 0], q[:, 2]).max() < 0.23 and q[:, 1].max() < 3.22
        ende = abs(mitte[0]) > 0.35 and mass.max() < 0.075
        if not (mast or ende):
            bleibt += ts
    grob = dazu(nur(t["CastIron"], bleibt), [drehkoerper(GROB, 8)] + [drehkoerper(q, 6) for q in GROBRINGE] + [kugel(k, 0.028, 4, 2) for k in KUGELN])
    abstand = pruefe_innen()
    assert abstand[0] > 0.0005, "Grundmodell ragt bei Höhe %.3f m aus der Nahhülle: %.4f" % (abstand[1], abstand[0])
    schreiben(ordner + "/streetlamp_old.glb", j, {"CastIron": grob, "LampEmit": t["LampEmit"], "Brass": dazu(LEER, [kugel((0, 4.18, 0), 0.029, 4, 2)])}, "streetlamp_old")
    schreiben(ordner + "/streetlamp_old_nah.glb", j, {"CastIron": dazu(LEER, neu() + [kugel(k, 0.031, 12, 8) for k in KUGELN]),
                                                    "Brass": dazu(LEER, [kugel((0, 4.18, 0), 0.031, 12, 8)])}, "streetlamp_old_nah")


def stadtleuchte(ordner):
    j, t = lesen(ordner + "/streetlamp.glb")
    pos, nor, uv, idx = t["Metal"]
    alle = []
    for ts in koerper(pos, idx):
        q = pos[idx[ts].ravel()]
        if q[:, 1].min() < 0.01:
            # Mast: zwischen 1,25 m und dem oberen Ende gerade, dort genügt ein Band
            hoch = np.unique(np.round(q[:, 1], 3))
            u, o = hoch[hoch > 1.2][0], hoch[-1]
            behalten = [k for k in ts if not (pos[idx[k], 1].min() > u - 0.001)]
            ringe = []
            for y in (u, o):
                r = [v for v in np.unique(idx[ts]) if abs(pos[v, 1] - y) < 0.001 and np.hypot(nor[v, 0], nor[v, 2]) > 0.5]
                ringe.append(sorted(r, key=lambda v: math.atan2(pos[v, 2], pos[v, 0])))
            assert len(ringe[0]) == len(ringe[1])
            m = len(ringe[0])
            neue = [d for i in range(m) for d in ((ringe[0][i], ringe[1][i], ringe[0][(i + 1) % m]), (ringe[0][(i + 1) % m], ringe[1][i], ringe[1][(i + 1) % m]))]
            alle += [tuple(idx[k]) for k in behalten] + neue
        elif len(ts) == 256:
            # Ausleger: 17 Ringe zu 8 Punkten, jeder zweite entfällt
            v = np.unique(idx[ts])
            assert len(v) == 136, "Ausleger hat %d Punkte" % len(v)
            for k in range(0, 16, 2):
                a, b = v[k * 8:k * 8 + 8], v[k * 8 + 16:k * 8 + 24]
                alle += [d for i in range(8) for d in ((a[i], b[i], a[(i + 1) % 8]), (a[(i + 1) % 8], b[i], b[(i + 1) % 8]))]
        else:
            alle += [tuple(idx[k]) for k in ts]
    d = np.array(alle)
    # Umlauf nach den Normalen ausrichten
    g = np.einsum("ij,ij->i", np.cross(pos[d[:, 1]] - pos[d[:, 0]], pos[d[:, 2]] - pos[d[:, 0]]), nor[d].mean(1))
    d[g < 0] = d[g < 0][:, [0, 2, 1]]
    t["Metal"] = nur([pos, nor, uv, d], range(len(d)))
    schreiben(ordner + "/streetlamp.glb", j, t, "streetlamp")


if __name__ == "__main__":
    kandelaber(sys.argv[1])
    stadtleuchte(sys.argv[1])
