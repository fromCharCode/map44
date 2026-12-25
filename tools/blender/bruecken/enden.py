#!/usr/bin/env python3
"""Deckenden der Elbbrücken: wo die Straße vom Gelände auf das Deck wechselt, wie hoch das Deck dort liegt und mit welcher
Neigung es ankommt. Ergebnis: godot/assets/models/bruecken/enden.json, gelesen von godot/scripts/elb_bridge_ends.gd.

Aufruf nach jedem Neubau eines Modells, dessen Deckenden sich ändern: python3 enden.py <Ordner der Kartendaten> [Brücken]
Mit Namen von Brücken werden nur deren Enden neu berechnet, die übrigen bleiben stehen.
"""
import json, math, os, struct, sys
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
MODELLE = os.path.join(HIER, "..", "..", "..", "godot", "assets", "models", "bruecken")
STEP = 0.5                     # Abstand der Stationen quer zur Straße
REACH = 6.0                    # so weit vor und hinter der angegebenen Stelle wird die Kante gesucht
FAHR = {"asphalt", "wegbelag", "vorplatz", "belag", "schotter", "top", "dehnfuge", "dehnband"}
GEH = {"gehweg", "gehweg_alt", "bord", "bord_beton", "sockel", "mittelkappe", "kappe", "pflaster", "noppen", "riffel", "top_walk", "top_conc", "curb", "beton_hell"}
# Hafen- und Eisenbahnbrücke fehlen hier: Ihre Wege laufen mit eigenen Rampen auf den Boden aus (Bauskripte).
# Brücke, Kachel, Enden: [s, t der Mitte, Richtung nach außen (ds, dt), halbe Breite, höchstens abgetragen (sonst 0,6 m)]
# Auf der Mole liegt das Raster am Rampenende bis 0,8 m über dem Weg, den das Oberflächenmodell (DOM1) zeigt. Abgetragen wird höchstens 1,5 m
ENDEN = {
    "waldschloesschen": ("414_5656", [(-353.5, 0, -1, 0, 12.2), (311.0, 0, 1, 0, 12.2)]),
    "fluegelweg": ("408_5656", [(-138.5, 0, -1, 0, 13.4), (179.1, 0, 1, 0, 14.0)]),
    "autobahn_a4": ("406_5658", [(-302.3, 0, -1, 0, 21.2), (238.0, -10.6, 1, 0, 10.6), (250.0, 11.4, 1, 0, 9.8)]),
    "niederwartha_strasse": ("402_5660", [(-212.0, -38.3, -0.93, -0.36, 5.2), (349.0, 0, 1, 0, 5.0)]),
    "molenbruecke": ("410_5658", [(-32.1, 1.375, -0.6252, -0.7804, 5.6), (127.19, -18.55, 0.96063, -0.27782, 1.5, 1.5)]),
    "budapester": ("410_5654", [(-168.2, -12.5, -1, 0, 7.4), (-161.6, 11.6, -1, 0, 7.2), (-46.3, -108.3, -0.35, -0.94, 7.3), (31.2, 107.0, 0.35, 0.94, 6.1),
                                (165.4, -10.3, 1, 0, 7.4), (162.5, 13.0, 1, 0, 7.0)]),
    "bismarckbruecke": ("408_5654", [(-22.7, -16.7, -1, 0, 5.5), (-20.9, 0.5, -1, 0, 6.9), (21.6, 0.5, 1, 0, 6.9), (30.8, -17.1, 1, 0, 5.8)]),
}
# Flügelmauern vor dem Deckende (Bauskript, Fluegel): Brücke, Nummer des Endes: [Länge links, rechts], so weit reicht der Boden hinter
# der Deckkante auf Deckhöhe (sonst 1,7 m, das stünde hier vor der Widerlagerwand), Breite der Randplatte auf der Mauer, Lage der
# Widerlagerwand hinter der Deckkante und Tiefe des Bodens davor (das Raster schüttet dort bis unter das Deck an)
FLUEGEL = {("budapester", 2): ([7.0, 7.0], 1.6, 1.5, [2.0, 3.3]), ("budapester", 3): ([7.0, 7.0], 1.4, 1.5, [2.0, 3.3])}
# Neben der Autobahnbrücke fällt ein Gehweg auf drei Metern um zwei Meter ab: Dort hebt der Übergang ihn mit an. Sonst gilt ein Weg
# ab 1,2 m unter dem Deck als untere Straße und bleibt, wie er ist
UNTEN = {("autobahn_a4", 1): 3.0, ("autobahn_a4", 2): 3.0}
LOD2 = {"budapester": ["DESNATPU10001iUZ", "DESNATPU10001idN", "DESNATPU10001uns", "DESNATPU10001pO5", "fill:205947956"], "bismarckbruecke": ["DESNATPU10001lbT", "DESNATPU100025K2"]}
# Datenreste auf der Fahrbahn: Gehwegflächen in diesen Rechtecken (s0, s1, t0, t1) sind Fahrbahn, Bordstücke entfallen ("eben" in elb_bridges.gd)
EBEN = {"bismarckbruecke": [(-21.4, -11.5, -4.6, -0.3), (19.3, 20.0, -2.5, -1.0)]}


def flaechen(name, meta):
    """nach oben zeigende Belagsflächen in s, t, y mit Stoffnamen"""
    b = open(os.path.join(MODELLE, name + ".glb"), "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    roh = b[28 + n:]

    def feld(i, typ, k):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        return np.frombuffer(roh, typ, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    T, M = [], []
    for nd in j["nodes"]:
        if "mesh" not in nd or nd["name"].split("_")[0].isupper():
            continue
        for p in j["meshes"][nd["mesh"]]["primitives"]:
            mat = j["materials"][p["material"]]["name"] if "material" in p else ""
            if mat not in FAHR and mat not in GEH or name != "waldschloesschen" and mat.startswith("dehn"):       # Fuge liegt dort auf dem Belag
                continue
            v = feld(p["attributes"]["POSITION"], np.float32, 3) + np.array(nd.get("translation", [0, 0, 0]))
            i = feld(p["indices"], {5123: np.uint16, 5125: np.uint32}[j["accessors"][p["indices"]]["componentType"]], 1)[:, 0]
            t = v[i].reshape(-1, 3, 3)
            t = np.stack([-t[:, :, 2], t[:, :, 0], t[:, :, 1]], 2)
            t = t[np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2] < 0]        # nur Oberseiten (die Umstellung der Achsen kehrt den Umlauf um)
            T.append(t)
            M += [mat] * len(t)
    if name in LOD2:
        a = math.radians(meta["yaw_deg"])
        for m in json.load(open(os.path.join(sys.argv[1], "tiles", ENDEN[name][0], "city.json")))["bridge_meshes"]:
            if m["id"] in LOD2[name]:
                for art in ("top", "top_walk", "top_conc", "curb"):
                    v = np.array(m.get(art, []), float).reshape(-1, 3, 3)
                    if len(v):
                        dx, dz = v[:, :, 0] - meta["x"], v[:, :, 2] - meta["z"]
                        d = np.stack([-math.sin(a) * dx - math.cos(a) * dz, math.cos(a) * dx - math.sin(a) * dz, v[:, :, 1]], 2)
                        stoff = np.full(len(d), art, dtype=object)
                        for s0, s1, t0, t1 in EBEN.get(name, []) if art in ("top_walk", "curb") else []:
                            r = ((d[:, :, 0] > s0) & (d[:, :, 0] < s1) & (d[:, :, 1] > t0) & (d[:, :, 1] < t1)).all(1)
                            d[r, :, 2] -= 0.15
                            stoff[r] = "top"
                        ok = (stoff != "top") | (art != "curb")
                        T.append(d[ok])
                        M += list(stoff[ok])
    T = np.concatenate(T)
    nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    ok = np.abs(nn[:, 2]) > 0.5 * np.linalg.norm(nn, axis=1)
    return T[ok], np.array(M)[ok]


def hoehe(T, P):
    """höchste Fläche an den Punkten P (s, t): Höhe und Nummer des Dreiecks, NaN ohne Deck"""
    y, w = np.full(len(P), np.nan), np.full(len(P), -1)
    for i, (a, b, c) in enumerate(T):
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-9:
            continue
        u = ((P[:, 0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (P[:, 1] - a[1])) / det
        v = ((b[0] - a[0]) * (P[:, 1] - a[1]) - (P[:, 0] - a[0]) * (b[1] - a[1])) / det
        h = a[2] + (b[2] - a[2]) * u + (c[2] - a[2]) * v
        m = (u > -1e-4) & (v > -1e-4) & (u + v < 1.0001) & ~(h <= np.nan_to_num(y, nan=-1e9))
        y[m], w[m] = h[m], i
    return y, w


def deckel(T, st, r, o, n, s_t, kachel):
    """Rasterzellen hinter der Deckkante, deren Boden über das Deck ragte: [Spalte, Zeile, höchste Bodenhöhe]. Das Deck krümmt sich dort
    im Grundriss oder in der Höhe, und neben ihm steht das Raster teils höher als der Belag."""
    e, nn = (int(x) for x in kachel.split("_"))
    x0, z0 = e * 1000 - 411000, 5656200 - (nn + 2) * 1000
    roh = np.memmap(os.path.join(sys.argv[1], "tiles", kachel, "terrain.f32"), np.float32, "r").reshape(2000, 2000)
    q = np.array([-n[1], n[0]])
    S = np.array([z[:4] for z in st], float)
    Z = []
    for i in range(int(o[0] - x0) - 34, int(o[0] - x0) + 35):
        for j in range(int(o[1] - z0) - 34, int(o[1] - z0) + 35):
            w = np.array([x0 + i + 0.5, z0 + j + 0.5]) - o
            l = float(w @ q)
            u = float(w @ n) - float(np.interp(l, S[:, 0], S[:, 1]))
            if -16.0 < u < -2.2 and r[0] - 9 < l < r[1] + 9 and 0 <= i < 2000 and 0 <= j < 2000:
                Z.append((i, j, l, u))
    if not Z:
        return []
    um = [(a, b) for a in (-0.9, -0.45, 0, 0.45, 0.9) for b in (-0.9, -0.45, 0, 0.45, 0.9)]
    G = np.array([s_t(x0 + i + 0.5 + a, z0 + j + 0.5 + b) for i, j, _, _ in Z for a, b in um])
    dn = np.array(um) @ n
    lo, hi = G.min(0) - 1, G.max(0) + 1
    nah = T[((T[:, :, :2].max(1) > lo) & (T[:, :, :2].min(1) < hi)).all(1)]
    y = hoehe(nah, G)[0].reshape(len(Z), 25)
    aus = []
    for (i, j, l, u), h in zip(Z, y):
        if np.isnan(h).all():
            continue
        h = h - float(np.interp(l, S[:, 0], S[:, 3])) * dn        # Längsneigung zählt nicht
        grenze = float(np.nanmin(np.where(h > np.nanmax(h) - 0.3, h, np.nan))) - 0.015        # Gesimse unterhalb des Belags zählen nicht
        boden = float(roh[j, i])
        if r[0] <= l <= r[1] and u > -11.0:
            boden = max(boden, float(np.interp(l, S[:, 0], S[:, 2]) + np.interp(l, S[:, 0], S[:, 3]) * u) - 0.015)
        if 0.01 < boden - grenze < 1.5:
            aus.append([i, j, round(grenze, 3)])
    return aus


NUR = sys.argv[2:]
res = json.load(open(os.path.join(MODELLE, "enden.json"))) if NUR else {}
for name, (kachel, liste) in ENDEN.items():
    if NUR and name not in NUR:
        continue
    res.pop(kachel, None)
    meta = json.load(open(os.path.join(MODELLE, name + ".json")))
    T, M = flaechen(name, meta)
    a = math.radians(meta["yaw_deg"])
    welt = lambda s, t: (meta["x"] + math.cos(a) * t - math.sin(a) * s, meta["z"] - math.sin(a) * t - math.cos(a) * s)
    aus = []
    for s0, t0, ds, dt, half, *ab in liste:
        d = np.array([ds, dt]) / math.hypot(ds, dt)
        q = np.array([-d[1], d[0]])
        c = np.array([s0, t0], float)
        L = np.arange(-half, half + 0.01, STEP)
        U = np.arange(-REACH - 4.0, REACH, 0.05)
        nah = T[(np.abs(((T[:, :, :2].min(1) + T[:, :, :2].max(1)) / 2 - c)) < (T[:, :, :2].max(1) - T[:, :, :2].min(1)) / 2 + half + REACH + 4).all(1)]
        art = M[(np.abs(((T[:, :, :2].min(1) + T[:, :, :2].max(1)) / 2 - c)) < (T[:, :, :2].max(1) - T[:, :, :2].min(1)) / 2 + half + REACH + 4).all(1)]
        P = (c + L[:, None, None] * q + U[None, :, None] * d).reshape(-1, 2)
        y, w = hoehe(nah, P)
        y, w = y.reshape(len(L), -1), w.reshape(len(L), -1)
        st = []
        for i, l in enumerate(L):
            da = np.flatnonzero(~np.isnan(y[i]))
            if not len(da):
                continue
            k = da[-1]
            z = k - int(2.0 / 0.05)
            kd = (y[i, k] - y[i, z]) / 2.0 if z >= 0 and not np.isnan(y[i, z]) and abs(y[i, k] - y[i, z]) < 0.2 else 0.0
            # Einschnitt im Deck hinter der Kante (Keil zwischen zwei Fahrbahnästen): Der Boden muss ihn bis zum inneren Rand füllen
            loch = [z for z in range(da[0], k) if np.isnan(y[i, z]) and k - z < int(9.5 / 0.05)]
            tief = min((k - loch[0]) * 0.05 + 2.2, 11.0) if len(loch) > 2 else 3.0
            if len(loch) > 2 and loch[0] > da[0]:
                kd = (y[i, k] - y[i, loch[0] - 1]) / ((k - loch[0] + 1) * 0.05)       # über den Einschnitt hinweg
                if (art[w[i, k]] in FAHR) != (art[w[i, loch[0] - 1]] in FAHR):
                    kd = math.nan                                                  # Fahrbahn gegen Gehwegkopf: Neigung der Nachbarn
            st.append([float(l), float(U[k]), float(y[i, k]), float(kd), "fahr" if art[w[i, k]] in FAHR else "geh", tief])
        # Randstationen, die schon neben dem Deckende liegen (Kante springt um mehr als 2 m), gehören nicht dazu
        while name != "fluegelweg" and len(st) > 2 and abs(st[0][1] - st[1][1]) > 2.0:
            st.pop(0)
        while name != "fluegelweg" and len(st) > 2 and abs(st[-1][1] - st[-2][1]) > 2.0:
            st.pop()
        gut = [z for z in st if not math.isnan(z[3])]
        for z in st:
            if math.isnan(z[3]):
                z[3] = min(gut, key=lambda g: abs(g[0] - z[0]))[3]
        # Die Neigung über einem Bord ist keine: Median über 2 m. Die Tiefe gilt auch 2 m daneben, das Netz mittelt
        for x, g, h in zip(st, [float(np.median([z[3] for z in st[max(k - 2, 0):k + 3]])) for k in range(len(st))], [max(z[5] for z in st[max(k - 4, 0):k + 5]) for k in range(len(st))]):
            x[3], x[5] = g, h
        # Einzelne Spitzen (Fuß einer Schutzwand, Pfosten) sind keine Gehwegfläche
        for k in range(1, len(st) - 1):
            m = (st[k - 1][2] + st[k + 1][2]) / 2
            if st[k][4] == "geh" and st[k][2] - m > 0.08 and abs(st[k - 1][2] - st[k + 1][2]) < 0.15:
                st[k][2] = m
        assert all(abs(b[0] - a[0] - STEP) < 1e-6 for a, b in zip(st[:-1], st[1:])), f"{name}: Lücke zwischen den Stationen"
        # Borde: wo Fahrbahn und Gehweg aneinanderstoßen, auf 1 cm genau
        borde, wechsel = [], []
        SL, SU = np.array([e[0] for e in st]), np.array([e[1] for e in st])

        def punkt(l):
            """Deck 10 cm hinter der Kante an der Stelle l quer: Höhe und Art"""
            y1, w1 = hoehe(nah, (c + l * q + (np.interp(l, SL, SU) - 0.1) * d).reshape(1, 2))
            return float(y1[0]), ("" if w1[0] < 0 else "fahr" if art[w1[0]] in FAHR else "geh")
        for e, f in zip(st[:-1], st[1:]):
            if e[4] != f[4]:
                x0, x1 = e[0], f[0]
                for _ in range(7):
                    m = (x0 + x1) / 2
                    x0, x1 = (m, x1) if punkt(m)[1] == e[4] else (x0, m)
                wechsel.append(((x0 + x1) / 2, 1 if f[4] == "geh" else -1))
        for i, (l, s) in enumerate(wechsel):
            hoch = [punkt(l + s * x)[0] for x in (-0.1, 0.25)]
            nb = i + s
            insel = 0 <= nb < len(wechsel)
            rand = wechsel[nb][0] if insel else (SL[-1] if s > 0 else SL[0])
            breit = abs(rand - l)
            if not (0.04 < hoch[1] - hoch[0] < 0.35):
                print(f"    Bord bei {l:.2f} ausgelassen, Anschlag {hoch[1] - hoch[0]:.2f}")
                continue
            quer = punkt(l + s * max(breit - 0.2, 0.25))[0] - hoch[1]
            # Insel zwischen zwei Fahrbahnen: jede Seite deckt die Hälfte. Schmale und waagerechte Gehwege bleiben eben und tauchen hinten ein.
            eben = insel or breit < 1.5 or (breit < 5.6 and abs(quer) < 0.03)
            weit = breit / 2 + 0.03 if insel else breit + 0.4 if eben else min(breit + 0.4, 3.0)
            borde.append([round(l - s * 0.005, 3), s, round(hoch[0], 3), round(hoch[1], 3), round(weit, 2), int(eben)])
        # Rand des Decks auf 5 cm genau, die äußerste Station liegt bis zu 0,5 m davor
        saum = []
        for l, s in ((st[0][0], -1), (st[-1][0], 1)):
            x = 0.0
            while x < 0.5 and punkt(l + s * (x + 0.05))[1]:
                x += 0.05
            saum.append(round(l + s * x, 2))
        wand = {}
        if (name, len(aus)) in FLUEGEL:
            w, r, platte, vor = FLUEGEL[name, len(aus)]
            wand = {"w": w, "rand": r, "vor": vor}
            for b in borde:                                 # der Gehwegstreifen endet 10 cm unter der Randplatte und bleibt bis dorthin eben
                breit = abs(saum[b[1] > 0] - b[0])
                b[4:] = [round(breit - min(platte, breit - 0.45) + 0.1, 2), 1]
        if (name, len(aus)) in UNTEN:
            wand["unten"] = UNTEN[name, len(aus)]
        # Der erste Meter Gehweg am Bord bleibt auf Fahrbahnhöhe: Das Geländenetz mittelt über einen Meter und zöge sonst den
        # Fahrbahnrand hoch. Bord und Gehwegstreifen setzt das Spiel selbst darauf.
        roh = [list(x) for x in st]
        for x in st:
            if x[4] == "geh":
                f = [z for z in roh if z[4] == "fahr" and abs(z[0] - x[0]) <= 1.05]
                if f:
                    z = min(f, key=lambda z: abs(z[0] - x[0]))
                    if x[2] > z[2]:
                        x[2], x[4] = z[2], "bord"
        x, z = welt(*c)
        s_t = lambda wx, wz: (-math.sin(a) * (wx - meta["x"]) - math.cos(a) * (wz - meta["z"]), math.cos(a) * (wx - meta["x"]) - math.sin(a) * (wz - meta["z"]))
        o = np.array(welt(*(c + d))) - np.array([x, z])
        aus.append({"x": round(x, 3), "z": round(z, 3), "nx": round(float(o[0]), 5), "nz": round(float(o[1]), 5),
                    "st": [[round(v, 3) for v in e[:3]] + [round(e[3], 4)] + [int(e[4] == "geh"), round(e[5], 1)] for e in st], "r": saum, "b": borde, **({"ab": ab[0]} if ab else {}), **wand})
        d_k = [] if ab else deckel(T, st, saum, np.array([x, z]), o, s_t, kachel)
        if d_k:
            aus[-1]["deckel"] = d_k
        f = [e for e in roh if e[4] == "fahr"]
        print(f"{name:22s} s {s0:7.1f} t {t0:6.1f}  Stationen {len(st):3d}  Kante u {min(e[1] for e in st):.2f}..{max(e[1] for e in st):.2f}  Fahrbahn y {np.mean([e[2] for e in f]) if f else float('nan'):.2f}  Gehweg y {np.mean([e[2] for e in roh if e[4] == 'geh'] or [np.nan]):.2f}  Neigung {np.mean([e[3] for e in st]) * 100:.1f} %  Tiefe bis {max(e[5] for e in st):.1f}  Rand {st[0][0]:.1f}>{saum[0]} {st[-1][0]:.1f}>{saum[1]}  Deckel {len(d_k)}  Borde {[(b[0], b[1], round(b[3] - b[2], 2), b[4], b[5]) for b in borde]}")
    res.setdefault(kachel, []).extend(aus)
json.dump(res, open(os.path.join(MODELLE, "enden.json"), "w"), separators=(",", ":"))
