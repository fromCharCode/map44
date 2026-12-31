#!/usr/bin/env python3
"""Seitlicher Versatz zwischen Autobahndecke und Tunnelröhre an jedem Portal -> godot/assets/strasse/tunnel_anschluss.json

Die Decken (tools/autobahn_bau.py) folgen dem Luftbild, die Röhren der Karte. In der Röhre liegen die Fahrstreifen mittig zur Achse.
Bis 0,9 m Abweichung führt scripts/tunnels.gd die Linien auf den ersten 50 m auf die Decke zu, mehr gehört an der Decke berichtigt
und wird hier nur gemeldet. Dazu Röhren, die in eine Nachbarkachel hineinreichen (nachbar). Nach jeder Änderung an assets/strasse/autobahn/*.json neu starten.

Aufruf: tools/tunnel_anschluss.py <Verzeichnis mit den Kacheln>
"""
import json, math, os, sys

WURZEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot", "assets", "strasse")
HOECHST = 0.9
VOR = 7.0            # so weit vor dem Portal wird verglichen


def lage(p, a, d):
    x, z = p[0] - a[0], p[1] - a[1]
    return x * d[0] + z * d[1], -x * d[1] + z * d[0]


def linien(stuecke, a, d, bei):
    """Querlage der durchgehenden Linien an der Stelle bei (längs), rechts positiv"""
    res = []
    for l in stuecke:
        if l[0] < 0.25:
            continue
        q = l[2:]
        for i in range(0, len(q) - 5, 3):
            s0, q0 = lage(q[i:i + 2], a, d)
            s1, q1 = lage(q[i + 3:i + 5], a, d)
            if min(s0, s1) <= bei <= max(s0, s1) and abs(s1 - s0) > 0.01 and abs(q0) < 12.0:
                res.append(q0 + (q1 - q0) * (bei - s0) / (s1 - s0))
                break
    return sorted(res)


def nachbarn(daten):
    """Portale, die so dicht am Kachelrand liegen, dass die Röhre in die Nachbarkachel reicht, ohne dass deren Daten sie kennen:
    Kachel -> Anfang der Röhre. scripts/tunnels.gd schneidet damit auch dort Gelände und Kollision frei"""
    alle = {}
    for k in sorted(os.listdir(daten)):
        stadt = os.path.join(daten, k, "city.json")
        if os.path.exists(stadt):
            t = json.load(open(stadt)).get("tunnels") or []
            if t:
                alle[k] = t
    res = {}
    for k, tl in alle.items():
        e, n = map(int, k.split("_"))
        x0, z0 = e * 1000 - 411000, 5656200 - (n * 1000 + 2000)
        for t in tl:
            for ende in (0, 1):
                if not t["p%d" % ende]:
                    continue
                p = t["pts"][-ende]
                rand = t["w"] / 2 + 1.5
                for nah, de, dn in ((p[0] - x0, -2, 0), (x0 + 2000 - p[0], 2, 0), (p[1] - z0, 0, 2), (z0 + 2000 - p[1], 0, -2)):
                    nk = "%d_%d" % (e + de, n + dn)
                    if nah > rand or any(math.hypot(q[0] - p[0], q[1] - p[1]) < 2.0 for u in alle.get(nk, []) for q in u["pts"]):
                        continue
                    if nk not in alle:
                        print("Nachbar ohne eigene Tunnel, tile.gd baut dort keine:", k, nk)
                        continue
                    st = slice(0, 10) if ende == 0 else slice(-10, None)
                    res.setdefault(nk, []).append({"name": t.get("name", ""), "w": t["w"], "p0": ende == 0, "p1": ende == 1,
                                                   "pts": [[round(v, 3) for v in q] for q in t["pts"][st]], "box": t["box"][st]})
                    print("Röhre reicht in die Nachbarkachel:", k, "->", nk)
    return res


def main(daten):
    aus, weit = [], []
    ordner = os.path.join(WURZEL, "autobahn")
    for datei in sorted(os.listdir(ordner)):
        kachel = datei[:-5]
        stadt = os.path.join(daten, kachel, "city.json")
        if not os.path.exists(stadt):
            continue
        tunnel = json.load(open(stadt)).get("tunnels", [])
        if not tunnel:
            continue
        stuecke = json.load(open(os.path.join(ordner, datei)))["linie"]
        for nr, t in enumerate(tunnel):
            if t["w"] < 10.0:
                continue
            streifen = 3 if t["w"] > 12.0 else 2
            for ende in (0, 1):
                if not t["p%d" % ende]:
                    continue
                a, b = (t["pts"][0], t["pts"][4]) if ende == 0 else (t["pts"][-1], t["pts"][-5])
                l = math.hypot(b[0] - a[0], b[1] - a[1])
                d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
                paare = [((u + v) / 2, v - u) for li in (linien(stuecke, a, d, -VOR),) for i, u in enumerate(li) for v in li[i + 1:]
                         if abs(v - u - streifen * 3.75 - 0.3) < 0.8]
                if not paare:
                    weit.append((kachel, nr, ende, "keine Randlinien im passenden Abstand"))
                    continue
                q = min(paare, key=lambda e: abs(e[0]))[0]
                if abs(q) > HOECHST:
                    weit.append((kachel, nr, ende, "%.2f m" % q))
                    continue
                aus.append([round(a[0], 1), round(a[1], 1), round(-d[1] * q, 3), round(d[0] * q, 3)])
                print(kachel, nr, ende, "%.2f m" % q)
    for w in weit:
        print("nicht angeglichen:", *w)
    with open(os.path.join(WURZEL, "tunnel_anschluss.json"), "w") as f:
        json.dump({"v": 1, "portale": aus, "nachbar": nachbarn(daten)}, f, separators=(",", ":"))


main(sys.argv[1])
