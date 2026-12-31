#!/usr/bin/env python3
"""Autobahnnetz über alle Kacheln: Züge (durchgehende Richtungsfahrbahnen und Rampen) samt Abzweigen.

Die Kartendaten schneiden jede Straße an der Kachelgrenze und an jedem Wechsel der Streifenzahl. Für Randlinien, Schutzplanken und
Einfädelungsstreifen zählt aber der ganze Zug. Deshalb werden die Stücke hier wieder zusammengesetzt (tools/autobahn_bau.py).
"""
import json, math, os, collections
import numpy as np
DATEN = os.environ.get("MAP44_DATA", os.path.expanduser("~/Library/Application Support/Godot/app_userdata/Dresden/data")) + "/tiles/"
KL = ("motorway", "motorway_link", "trunk", "trunk_link")
RANG = {"motorway": 4, "trunk": 3, "motorway_link": 2, "trunk_link": 1}


def key(p):
    return (round(p[0], 1), round(p[1], 1))


def laden():
    """alle Straßenstücke der vier Klassen: [Kachel, Straße, Punkte x z y]"""
    st = []
    for k in sorted(os.listdir(DATEN)):
        f = DATEN + k + "/city.json"
        if not os.path.exists(f):
            continue
        roh = open(f).read()
        if '"motorway' not in roh and '"trunk' not in roh:
            continue
        c = json.loads(roh)
        for i, r in enumerate(c["roads"]):
            if r["cls"] in KL:
                st.append(dict(k=k, i=i, r={a: b for a, b in r.items() if a != "pts"}, p=np.array(r["pts"], float)))
    return st


class Zug:
    """aneinandergehängte Stücke gleicher Fahrtrichtung mit Stationierung"""
    def __init__(z, st, ids):
        z.ids = ids
        P, z.von = [], []
        s = 0.0
        for j in ids:
            p = st[j]["p"]
            l = np.hypot(*np.diff(p[:, :2], axis=0).T).sum()
            z.von.append((s, s + l, j))
            s += l
            P.append(p if not P else p[1:])
        z.roh = np.vstack(P)
        z.sroh = np.r_[0, np.cumsum(np.hypot(*np.diff(z.roh[:, :2], axis=0).T))]
        z.L = z.sroh[-1]
        z.cls = st[ids[0]]["r"]["cls"]
        z.an = []          # Abzweige: (Station, Zug, "aus" oder "ein")

    def stueck(z, s):
        for a, b, j in z.von:
            if s <= b:
                return j
        return z.von[-1][2]


def zuege(st):
    """Hauptrichtung an jedem Knoten: höhere Klasse, dann breiter, dann gerader"""
    an, ab = collections.defaultdict(list), collections.defaultdict(list)
    ein = [j for j, s in enumerate(st) if int(s["r"]["oneway"]) == 1]
    for j in ein:
        ab[key(st[j]["p"][0])].append(j)
        an[key(st[j]["p"][-1])].append(j)
    def rich(j, ende):
        p = st[j]["p"][:, :2]
        q = p[::-1] if ende else p
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        w = min(d[-1], 30.0)
        e = np.array([np.interp(w, d, q[:, 0]), np.interp(w, d, q[:, 1])]) - q[0]
        return (-e if ende else e) / max(np.hypot(*e), 1e-6)
    weiter, vor = {}, {}
    for q in set(an) & set(ab):
        A, B = an[q], ab[q]
        paare = []
        for a in A:
            for b in B:
                ra, rb = st[a]["r"], st[b]["r"]
                g = float(rich(a, True) @ rich(b, False))
                if g < 0.3:
                    continue
                paare.append((RANG[ra["cls"]] + RANG[rb["cls"]] + 0.02 * (ra["width"] + rb["width"]) + 2.0 * g, a, b))
        for w, a, b in sorted(paare, reverse=True):
            if a not in weiter and b not in vor:
                weiter[a] = b
                vor[b] = a
                break                      # je Knoten eine Hauptrichtung, der Rest zweigt ab
    los = [j for j in ein if j not in vor]
    Z, frei = [], set(ein)
    for j in los + ein:
        if j not in frei:
            continue
        kette = []
        while j is not None and j in frei:
            frei.discard(j)
            kette.append(j)
            j = weiter.get(j)
        Z.append(Zug(st, kette))
    ort = {}                               # Knoten im Inneren eines Zugs
    for n, z in enumerate(Z):
        for a, b, j in z.von:
            ort.setdefault(key(st[j]["p"][0]), []).append((n, a))
        ort.setdefault(key(st[z.ids[-1]]["p"][-1]), []).append((n, z.L))
    for n, z in enumerate(Z):
        z.nr = n
        for q, art in ((key(z.roh[0]), "aus"), (key(z.roh[-1]), "ein")):
            for m, s in ort.get(q, []):
                if m != n and 0.5 < s < Z[m].L - 0.5:
                    Z[m].an.append((s, n, art))
                    setattr(z, "start" if art == "aus" else "ende", (m, s))
    return Z
