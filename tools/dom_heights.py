"""Gebäudehöhen gegen das amtliche Oberflächenmodell DOM1 prüfen und zu niedrig vermessene Häuser berichtigen.

LoD2 führt Neubauten ohne Laserpunkte als Klotz von 3 m Höhe. Das DOM1 (1 m Raster, Befliegung 2024) kennt ihre wahre Höhe.

  dom_heights.py sammeln <ordner mit *.npy> <karte/tiles> <facade-ordner> <ausgabe> <kachel> [<kachel> ...]
  dom_heights.py bericht <ausgabe>          (mit MIT_BLOCKS=1 beim Sammeln: Gegenprobe nach dom_blocks.py)

sammeln: legt die Dachflächen aller Häuser (Karte v20, dazu lod2_parts und lod2_heights) als Raster an und vergleicht sie mit dem DOM1.
Gezählt werden nur Bildpunkte, die mit allen Nachbarn zum selben Haus gehören und auf einer ebenen Fläche liegen (Baumkronen und
Kanten scheiden aus). Je Haus entstehen zwei Häufigkeiten in halben Metern: DOM minus Modell und DOM über dem Hausfuß.
Weicht ein Haus deutlich ab, liegt sein Ausschnitt des DOM1 bei (Dezimeter über Spielnull), daraus baut dom_blocks.py den Ersatz.
Ein Haus an der Kachelgrenze taucht in beiden Kacheln auf, bericht zählt die Teile zusammen.
Die Höhentabelle lod2_heights gilt je Teil nur, wenn das DOM1 sie bestätigt: Liegt die alte Höhe näher, fällt der Eintrag weg
(table_checked schreibt die bereinigte Tabelle nach lod2_heights_neu).
Quelle: © GeoSN, DOM1, Datenlizenz Deutschland Namensnennung 2.0.
"""
import base64
import json
import os
import sys
import zlib

import numpy as np

BASE = 112.77
STEP = 0.5
OFF = 160            # Klasse 0 = -80 m
N = 2000


def corner(tile):
    """Nordwestecke einer Kachel in Spielkoordinaten"""
    e, n = (int(v) for v in tile.split("_"))
    return e * 1000 - 411000, 5656200 - (n + 2) * 1000


def load(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def parts_of(tiles, facade, key):
    """Alle Teile einer Kachel mit berichtigter Höhe: (Kennung, Teil, Höhenfehler)"""
    checked = f"{facade}/lod2_heights_neu/{key}.json"
    err = load(checked if os.path.exists(checked) else f"{facade}/lod2_heights/{key}.json")
    blds = load(f"{tiles}/{key}/city.json").get("buildings", [])
    known = {b["id"] for b in blds}
    blds += [b for b in load(f"{facade}/lod2_parts/{key}.json").get("teile", []) if b["id"] not in known]
    if os.environ.get("MIT_BLOCKS"):          # Gegenprobe: Stand nach dom_blocks.py
        new = load(f"{facade}/dom_blocks/{key}.json")
        gone = set(new.get("weg", []))
        blds = [b for b in blds if b["id"] not in gone] + new.get("teile", [])
    for b in blds:
        if not b.get("roof") or isinstance(b["roof"][0], list):
            continue
        d = err.get(b["id"].replace("DESNAT", "", 1), 0) * 0.01
        if not (b.get("stacked") or b.get("elev")) and b["eave"] - d < 2.2:
            d = 0.0
        yield b, d


def surface(tiles, facade, key):
    """Höchste Dachfläche je Bildpunkt, die Nummer ihres Hauses und die Nummer ihres Teils"""
    x0, z0 = corner(key)
    e, n = (int(v) for v in key.split("_"))
    top = np.full((N, N), -999.0, np.float32)
    own = np.zeros((N, N), np.int32)
    prt = np.zeros((N, N), np.int32)
    houses = [None]
    parts = [None]
    index = {}
    for de in (0, -2, 2):
        for dn in (0, -2, 2):
            for b, d in parts_of(tiles, facade, f"{e + de}_{n + dn}"):
                r = np.asarray(b["roof"], np.float64).reshape(-1, 3, 3)
                gx, gz = r[:, :, 0] - x0 - 0.5, r[:, :, 2] - z0 - 0.5
                if gx.max() < 0 or gz.max() < 0 or gx.min() > N - 1 or gz.min() > N - 1:
                    continue
                gy = r[:, :, 1] + b["ref"] - d
                gid = b.get("gid", b["id"])
                k = index.get(gid)
                if k is None:
                    k = index[gid] = len(houses)
                    houses.append({"gid": gid, "k": f"{e + de}_{n + dn}", "m2": 0.0, "ref": 1e9, "hi": -1e9, "big": 0.0})
                parts.append((b["id"], k, d))
                h = houses[k]
                h["hi"] = max(h["hi"], float(gy.max()))
                if not b.get("stacked"):
                    q = np.asarray(b["rings"][0])
                    a = abs(float(np.dot(q[:, 0], np.roll(q[:, 1], 1)) - np.dot(q[:, 1], np.roll(q[:, 0], 1)))) / 2
                    h["m2"] += a
                    h["ref"] = min(h["ref"], b["ref"])
                    if a > h["big"]:
                        h.update(big=a, pos=[round(v) for v in b["pos"][:2]], lv=b.get("levels", 0), eave=b["eave"] - d, name=b.get("name", ""),
                                 kind=b.get("kind", ""), yr=b.get("yr"), id=b["id"])
                for i in range(len(r)):
                    x, z, y = gx[i], gz[i], gy[i]
                    c0, c1 = max(int(np.ceil(x.min())), 0), min(int(x.max()), N - 1)
                    r0, r1 = max(int(np.ceil(z.min())), 0), min(int(z.max()), N - 1)
                    det = (z[1] - z[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (z[0] - z[2])
                    if c1 < c0 or r1 < r0 or abs(det) < 1e-6:
                        continue
                    cc, rr = np.meshgrid(np.arange(c0, c1 + 1), np.arange(r0, r1 + 1))
                    u = ((z[1] - z[2]) * (cc - x[2]) + (x[2] - x[1]) * (rr - z[2])) / det
                    v = ((z[2] - z[0]) * (cc - x[2]) + (x[0] - x[2]) * (rr - z[2])) / det
                    w = 1.0 - u - v
                    hy = u * y[0] + v * y[1] + w * y[2]
                    t = top[r0:r1 + 1, c0:c1 + 1]
                    m = (u >= -1e-6) & (v >= -1e-6) & (w >= -1e-6) & (hy > t)
                    t[m] = hy[m]
                    own[r0:r1 + 1, c0:c1 + 1][m] = k
                    prt[r0:r1 + 1, c0:c1 + 1][m] = len(parts) - 1
    return top, own, houses, prt, parts


def hist(v):
    c = np.bincount(np.clip(np.round(v / STEP).astype(int) + OFF, 0, 2 * OFF))
    i = np.flatnonzero(c)
    return [[int(j) - OFF, int(c[j])] for j in i]


def collect(folder, tiles, facade, out, keys):
    os.makedirs(out, exist_ok=True)
    extra = load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dom_extra.json"))
    always = set(extra.get("immer", [])) | set(extra.get("flach", []))
    for key in keys:
        dom = np.load(f"{folder}/{key}.npy").astype(np.float32) - BASE
        top, own, houses, prt, parts = surface(tiles, facade, key)
        c = own[1:-1, 1:-1]
        inner = c > 0
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                inner &= own[1 + dr:N - 1 + dr, 1 + dc:N - 1 + dc] == c
        d = dom[1:-1, 1:-1]
        lap = np.abs(4 * d - dom[:-2, 1:-1] - dom[2:, 1:-1] - dom[1:-1, :-2] - dom[1:-1, 2:])
        good = inner & (d > -200)
        ids = c[good]
        order = np.argsort(ids, kind="stable")
        ids = ids[order]
        diff = (d - top[1:-1, 1:-1])[good][order]
        high = d[good][order]
        flat = (lap[good] < 1.2)[order]
        cut = np.searchsorted(ids, np.arange(len(houses) + 1))
        # Teile mit Tabelleneintrag: [Kennung, ebene Bildpunkte, DOM1 minus berichtigte Höhe, Eintrag]
        pid = prt[1:-1, 1:-1][good][order][flat]
        by = np.argsort(pid, kind="stable")
        pcut = np.searchsorted(pid[by], np.arange(len(parts) + 1))
        pdiff = diff[flat][by]
        table = {}
        for i in range(1, len(parts)):
            if parts[i][2] and pcut[i + 1] - pcut[i] >= 12:
                table.setdefault(parts[i][1], []).append([parts[i][0], int(pcut[i + 1] - pcut[i]), round(float(np.median(pdiff[pcut[i]:pcut[i + 1]])), 2), round(parts[i][2], 2)])
        res = []
        for i in range(1, len(houses)):
            a, b = cut[i], cut[i + 1]
            h = houses[i]
            if b - a < 20:
                continue
            f = flat[a:b]
            ref = h["ref"] if h["ref"] < 1e8 else 0.0
            rec = {**{q: (round(v, 2) if isinstance(v, float) else v) for q, v in h.items()}, "n": int(b - a), "eben": int(f.sum()),
                        "diff": hist(diff[a:b][f]), "hoch": hist(high[a:b][f] - ref)}
            if i in table:
                rec["tab"] = table[i]
            if h["gid"] in always or f.sum() >= 20 and abs(float(np.median(diff[a:b][f]))) > 2.0:
                rr, cc = np.nonzero(own == i)
                r0, r1, c0, c1 = max(rr.min() - 4, 0), min(rr.max() + 5, N), max(cc.min() - 4, 0), min(cc.max() + 5, N)
                cutout = np.clip(np.round(dom[r0:r1, c0:c1] * 10), -9999, 9999).astype("<i2")
                x0, z0 = corner(key)
                rec["dom"] = [int(x0 + c0), int(z0 + r0), int(c1 - c0), int(r1 - r0), base64.b64encode(zlib.compress(cutout.tobytes(), 9)).decode()]
            res.append(rec)
        with open(f"{out}/{key}.json.neu", "w", encoding="utf-8") as fo:
            json.dump(res, fo, ensure_ascii=False, separators=(",", ":"))
        os.replace(f"{out}/{key}.json.neu", f"{out}/{key}.json")
        print(f"{key}: {len(res)} Häuser verglichen", flush=True)


def quantile(h, q):
    s = sum(c for _, c in h)
    t = 0
    for j, c in h:
        t += c
        if t >= q * s:
            return j * STEP
    return 0.0


def worse(t):
    """Trifft die alte Höhe das DOM1 besser als die berichtigte?"""
    return abs(t[2] - t[3]) + 0.3 < abs(t[2])


def merged(out):
    al = {}
    for f in sorted(os.listdir(out)):
        if not f[0].isdigit():
            continue
        for h in load(f"{out}/{f}"):
            g = al.get(h["gid"])
            if g is None:
                al[h["gid"]] = h
                continue
            if "dom" in h:
                g.setdefault("dom2", []).append(h["dom"])
            tab = {t[0]: t for t in g.get("tab", [])}
            for t in h.get("tab", []):
                if t[0] not in tab or tab[t[0]][1] < t[1]:
                    tab[t[0]] = t
            if tab:
                g["tab"] = list(tab.values())
            g["n"] += h["n"]
            g["eben"] += h["eben"]
            for q in ("diff", "hoch"):
                m = dict(map(tuple, g[q]))
                for j, c in h[q]:
                    m[j] = m.get(j, 0) + c
                g[q] = sorted(map(list, m.items()))
    # Verworfene Einträge: Das Haus zählt wieder mit seiner alten Höhe
    for h in al.values():
        bad = [t for t in h.get("tab", []) if worse(t)]
        if bad and sum(t[1] for t in bad) > 0.5 * h["eben"]:
            back = round(sum(t[1] * t[3] for t in bad) / sum(t[1] for t in bad) / STEP)
            h["diff"] = [[j - back, c] for j, c in h["diff"]]
    return al


def table_checked(out, facade):
    """Bereinigte Höhentabelle neben die alte schreiben"""
    drop = {t[0].replace("DESNAT", "", 1) for h in merged(out).values() for t in h.get("tab", []) if worse(t)}
    os.makedirs(f"{facade}/lod2_heights_neu", exist_ok=True)
    left = 0
    for f in sorted(os.listdir(f"{facade}/lod2_heights")):
        if f.endswith(".json"):
            t = {k: v for k, v in load(f"{facade}/lod2_heights/{f}").items() if k not in drop}
            left += len(t)
            with open(f"{facade}/lod2_heights_neu/{f}", "w", encoding="utf-8") as fo:
                json.dump(t, fo, separators=(",", ":"))
    print(f"Höhentabelle: {len(drop)} Einträge verworfen, weil die alte Höhe besser zum DOM1 passt, {left} bleiben")


def report(out):
    al = [h for h in merged(out).values() if h["eben"] >= 20]
    for h in al:
        h["d"] = quantile(h["diff"], 0.5)
        h["dom"] = quantile(h["hoch"], 0.5)
        h["anteil"] = h["eben"] / h["n"]
    sure = [h for h in al if h["anteil"] >= 0.5]
    print(f"{len(al)} Häuser mit mindestens 20 ebenen Bildpunkten, {len(sure)} davon zur Hälfte frei von Bäumen")
    ds = np.array([h["d"] for h in sure])
    print("Abweichung DOM1 minus Modell:", ", ".join(f"{a} bis {b} m: {int(((ds >= a) & (ds < b)).sum())}" for a, b in
          ((-80, -10), (-10, -3), (-3, -1), (-1, 1.01), (1.01, 3.01), (3.01, 10), (10, 80))))
    gone = [h for h in sure if h["d"] < -3 and h["dom"] < 2]
    lower = [h for h in sure if h["d"] < -3 and h["dom"] >= 2]
    higher = [h for h in sure if h["d"] > 3]
    for t, li in (("Im DOM1 höher als im Spiel", higher), ("Im DOM1 niedriger", lower), ("Im DOM1 nicht mehr oder noch nicht da", gone)):
        print(f"\n{t}: {len(li)} Häuser, {sum(h['m2'] for h in li):.0f} m²")
        for h in sorted(li, key=lambda q: -q["m2"])[:int(os.environ.get("ZEILEN", "20"))]:
            print(f"  {h['gid'][6:]} {h['k']} {h['pos']} {h['m2']:.0f} m², Dach {h['hi'] - h['ref']:.1f} m, DOM1 {h['dom']:.1f} m (10 bis 90 %: {quantile(h['hoch'], .1):.1f} bis "
                  f"{quantile(h['hoch'], .9):.1f}), Geschosse {h['lv']}, {h['yr']}, {h['kind']} {h['name']}")


if __name__ == "__main__":
    if sys.argv[1] == "sammeln":
        collect(*sys.argv[2:6], sys.argv[6:])
    else:
        report(sys.argv[2])
