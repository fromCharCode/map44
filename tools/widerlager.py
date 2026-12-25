#!/usr/bin/env python3
"""Widerlager unter Brücken: Mauer über die ganze Durchfahrt, davor ebener Gehweg.

Die Karte führt unter vielen Decks die Stützmauer des Widerlagers. Das Höhenraster (1 m) kennt ihre Lage aber nur verschliffen und ist
unter Decks geschätzt: Zwischen Mauer und Gehweg bleibt ein zackiger Wall stehen, der die Mauer verdeckt. Hier wird je Mauer und Deck
gerechnet, was scripts/underpass.gd beim Laden einsetzt:

  mauern  [x, z, Oberkante, ...] und Unterkante. Unter dem Deck reicht die Mauer bis in die Platte, zwischen zwei Decks bis an den Damm
  kappen  Vielecke mit Höchsthöhe (city["height_caps"]): Gehweghöhe vor der Mauer und unter ihrem Fuß, vor den Portalen mit 33 Grad steigend
  gehweg  Zeilen der Bodenmaske (0,5 m): z, x0, x1. Wo bisher Böschung war, liegt jetzt Gehweg
  wege    Achse und halbe Breite: dort entfallen die Kantensteine der Kartenwege
  fuesse  [Stelle in bridge_arches.tris, y alt, y neu]: Unterkanten gemauerter Pfeiler, die im abgetragenen Boden steckten
  weg     Dreiecke in bridge_arches.tris: Ersatzwiderlager flacher Decks, an ihrer Stelle steht die Mauer

Fehlt die Mauer in der Karte, entsteht sie dort, wo das Gelände unter dem Deck steiler als 45 Grad ansteigt (wall_like). Flachere
Böschungen bleiben Böschungen.

Aufruf: python3 tools/widerlager.py <Datenordner mit tiles/> godot/assets/bruecken/widerlager.json [Kachel ...]
"""
import json, os, sys
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
STEP = 0.5            # Stationen entlang der Mauer
GAP = 14.0            # so weit dürfen zwei Decks auseinanderliegen, dazwischen läuft die Mauer durch
REACH = 12.0          # Mauer höchstens so weit neben dem Fahrbahnrand
CLEAR = 2.2           # lichte Höhe, ab der ein Deck über der Straße liegt
FRONT, BACK = 0.36, 2.9      # Vorderkante vor der Mauerlinie (deckt die Mauer der Karte samt Abdeckung), Rückseite dahinter
UNDER = 1.85          # so weit hinter der Linie liegt der Boden noch tief: Jede Netzecke mittelt vier Zellen, sonst stehen Zacken vor der Mauer
SLOPE = 0.65          # Böschung vor den Portalen
# Brücken mit eigenem Modell oder eigener Bearbeitung (elb_bridges.gd, elb_bridges_city.gd, hegereiter.gd, rail_decks.gd)
OWN = set("""DESNATP1gB0001Qv DESNATPU10000hyN DESNATPU10000zuB DESNATPU10001AgH DESNATPU10001f1h DESNATPU10001idN DESNATPU10001iUZ
DESNATPU10001lbT DESNATPU10001pO5 DESNATPU10001uns DESNATPU100025K2 DESNATPU10002GYn DESNATPU10004Cdx DESNATPU10004DCD DESNATP1gB0001DD
DESNATPU100015tJ DESNATPU10001ukh DESNATPU10003eof DESNATPU10003zJV DESNATPU10001UEf DESNATPU100048MW DESNATPU100049FY DESNATPU10003oh0
DESNATP1cN0000BZ DESNATP1gB0001EB DESNATPU10000gyl DESNATPU10000xzt DESNATPU10000yl0 DESNATPU10001Rx1 DESNATPU1000240a DESNATPU10003Uc9
DESNATPU10005ygI DESNATPU10005yxB DESNATPU2000035T DESNATPU10000jYU DESNATPU100019jd DESNATPU10001Gkk DESNATPU10001IN1 DESNATPU10002CAS""".split())


def deck_y(p, tris):
    """Unterkante des Decks über p, nan daneben"""
    out = np.full(len(p), np.nan)
    for t in tris:
        a, b, c = t[:, [0, 2]]
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-6:
            continue
        v = ((p[:, 0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (p[:, 1] - a[1])) / det
        w = ((b[0] - a[0]) * (p[:, 1] - a[1]) - (p[:, 0] - a[0]) * (b[1] - a[1])) / det
        m = (v >= -1e-6) & (w >= -1e-6) & (v + w <= 1 + 1e-6)
        out[m] = t[0, 1] + v[m] * (t[1, 1] - t[0, 1]) + w[m] * (t[2, 1] - t[0, 1])
    return out


def smooth(v, r):
    n = len(v)
    med = np.array([np.nanmedian(v[max(i - r, 0):i + r + 1]) if np.isfinite(v[max(i - r, 0):i + r + 1]).any() else np.nan for i in range(n)])
    return np.array([np.nanmean(med[max(i - r, 0):i + r + 1]) if np.isfinite(med[max(i - r, 0):i + r + 1]).any() else np.nan for i in range(n)])


class Tile:
    def __init__(self, root, key):
        d = f"{root}/tiles/{key}/"
        self.key = key
        self.c = json.load(open(d + "city.json"))
        e, n = map(int, key.split("_"))
        self.x0, self.z0 = e * 1000 - 411000, 5656200 - (n * 1000 + 2000)
        self.d = d
        self._h = self._m = None

    def h(self, p):
        """Höhe wie gezeichnet: zwischen den Zellmitten linear"""
        if self._h is None:
            self._h = np.fromfile(self.d + "terrain.f32", "<f4").reshape(2000, 2000)
        x = np.clip(p[..., 0] - self.x0 - 0.5, 0, 1998.999)
        z = np.clip(p[..., 1] - self.z0 - 0.5, 0, 1998.999)
        i, j = x.astype(int), z.astype(int)
        fx, fz = x - i, z - j
        H = self._h
        return (H[j, i] * (1 - fx) + H[j, i + 1] * fx) * (1 - fz) + (H[j + 1, i] * (1 - fx) + H[j + 1, i + 1] * fx) * fz

    def mask(self):
        if self._m is None:
            self._m = np.asarray(Image.open(self.d + "splat0.png").convert("RGB")).astype(int).sum(2)
        return self._m


def stations(pts):
    """Stationen alle STEP m: Punkt, Richtung, Weglänge"""
    P, U, A = [], [], []
    run = 0.0
    for a, b in zip(pts, pts[1:]):
        L = np.hypot(*(b - a))
        if L < 0.05:
            continue
        n = max(1, int(np.ceil(L / STEP)))
        for k in range(n):
            P.append(a + (b - a) * (k + 0.5) / n)
            U.append((b - a) / L)
            A.append(run + L * (k + 0.5) / n)
        run += L
    return np.array(P), np.array(U), np.array(A)


def roads_of(c):
    out = []
    for r in c["roads"]:
        if r["bridge"] or r.get("tunnel") or r["cls"] == "steps" or len(r["pts"]) < 2:
            continue
        p = np.array([q[:3] for q in r["pts"]], float)
        out.append((p, r["width"] / 2, r.get("name") or r["cls"], p[:, :2].min(0) - 20, p[:, :2].max(0) + 20))
    return out


def look(v, u, s, roads, walls):
    """Nächster Fahrbahnrand von v aus zur Seite s: Abstand, Höhe der Achse, Name. Eine Mauer dazwischen beendet die Suche"""
    best = None
    for p, hw, name, lo, hi in roads:
        if (v < lo).any() or (v > hi).any():
            continue
        d = p[1:, :2] - p[:-1, :2]
        ll = np.maximum((d ** 2).sum(1), 1e-9)
        t = np.clip(((v - p[:-1, :2]) * d).sum(1) / ll, 0, 1)
        q = p[:-1, :2] + d * t[:, None]
        dd = np.hypot(*(q - v).T)
        k = dd.argmin()
        if dd[k] < 0.5 or dd[k] > hw + REACH or (q[k] - v) @ s < 0.7 * dd[k] or abs(d[k] @ u) < 0.7 * ll[k] ** 0.5:
            continue
        if best is None or dd[k] - hw < best[0]:
            best = (dd[k] - hw, p[k, 2] + (p[k + 1, 2] - p[k, 2]) * t[k], name, (q[k] - v) / dd[k])
    if best is None or best[0] < 0.6:
        return None
    a, b = v + s * 0.6, v + s * best[0]
    for x, y in walls:
        d1, d2 = b - a, y - x
        den = d1[0] * d2[1] - d1[1] * d2[0]
        if abs(den) < 1e-9:
            continue
        w = x - a
        t, r = (w[0] * d2[1] - w[1] * d2[0]) / den, (w[0] * d1[1] - w[1] * d1[0]) / den
        if 0 < t < 1 and 0 <= r <= 1:
            return None
    return best


def openings(pts, c):
    """Weglängen, an denen ein Weg oder eine Treppe die Mauer kreuzt: [von, bis]"""
    out, run = [], 0.0
    lines = [([q[:2] for q in r["pts"]], r["width"] / 2) for r in c["roads"] if not r["bridge"]] \
        + [(s["pts"], float(s["width"]) / 2) for s in c.get("steps", [])] + [([q[:2] for q in p["pts"]], float(p["w"]) / 2) for p in c.get("passages", [])]
    lo, hi = pts.min(0) - 3, pts.max(0) + 3
    near = []
    for l, hw in lines:
        l = np.array(l, float)
        if len(l) > 1 and not ((l.max(0) < lo).any() or (l.min(0) > hi).any()):
            near += [(a, b, hw) for a, b in zip(l, l[1:])]
    for a, b in zip(pts, pts[1:]):
        L = np.hypot(*(b - a))
        for x, y, hw in near:
            d1, d2 = b - a, y - x
            den = d1[0] * d2[1] - d1[1] * d2[0]
            m = np.hypot(*d2)
            if L < 0.05 or m < 0.05 or abs(den) < 0.35 * L * m:
                continue
            w = x - a
            t, r = (w[0] * d2[1] - w[1] * d2[0]) / den, (w[0] * d1[1] - w[1] * d1[0]) / den
            if 0 <= t <= 1 and 0 <= r <= 1:
                e = (hw + 0.6) / (abs(den) / (L * m))
                out.append((run + t * L - e, run + t * L + e))
        run += L
    return out


def chains(roads):
    """Abschnitte derselben Straße zu einem Zug verbinden, sonst zerfällt die Mauer an jeder Stückelung der Karte"""
    rs = [dict(r) for r in roads if not r["bridge"] and not r.get("tunnel") and r.get("name") and len(r["pts"]) > 1]
    rest = [r for r in roads if not r.get("name")]
    at = lambda p: (round(p[0], 1), round(p[1], 1))
    head = lambda p, q: np.arctan2(q[1] - p[1], q[0] - p[0])
    go = True
    while go:
        go = False
        for a in rs:
            fit = [b for b in rs if b is not a and at(b["pts"][0]) == at(a["pts"][-1]) and b["name"] == a["name"] and b["cls"] == a["cls"] and abs(b["width"] - a["width"]) < 1.0
                   and np.cos(head(*a["pts"][-2:]) - head(*b["pts"][:2])) > 0.9]
            if len(fit) == 1:
                a["pts"] = a["pts"] + fit[0]["pts"][1:]
                rs = [b for b in rs if b is not fit[0]]
                go = True
                break
    return rs + rest


def wall_like(T, decks, walls):
    """Mauerlinien neben Fahrbahnen unter Decks, wo die Karte keine führt, das Gelände aber wie an einer Mauer ansteigt"""
    out = []
    segs = np.array([[*p[:2], *q[:2]] for b in walls for p, q in zip(b["pts"], b["pts"][1:])], float).reshape(-1, 4)
    for r in chains(T.c["roads"]):
        if r["bridge"] or r.get("tunnel") or r["cls"] in ("steps", "footway", "path", "cycleway", "track", "pedestrian") or len(r["pts"]) < 2:
            continue
        p = np.array([q[:3] for q in r["pts"]], float)
        over = [d for d in decks if not ((d[1][:, :, [0, 2]].max((0, 1)) < p[:, :2].min(0)).any() or (d[1][:, :, [0, 2]].min((0, 1)) > p[:, :2].max(0)).any())]
        if not over:
            continue
        P, U, A = stations(p[:, :2])
        lens = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]
        y = np.interp(A, lens, p[:, 2])
        yb = np.nanmin(np.vstack([deck_y(P, d[1]) for d in over] + [np.full(len(P), 1e9)]), 0)
        on = (yb < 1e8) & (yb - y > CLEAR)
        hw = r["width"] / 2
        for sg in (1, -1):
            N = np.c_[-U[:, 1], U[:, 0]] * sg
            i = 0
            while i < len(P):
                if not on[i]:
                    i += 1
                    continue
                j = k = i
                while k + 1 < len(P) and A[k + 1] - A[j] < GAP and U[k + 1] @ U[k] > 0.9:
                    k += 1
                    if on[k]:
                        j = k
                ix = np.arange(i, j + 1)
                i = j + 1
                if A[ix[-1]] - A[ix[0]] < 3.0:
                    continue
                off = np.arange(0.0, 9.1, 0.25)
                D, share = [], 0
                for s in ix:
                    a, b = P[s] + N[s] * hw * 0.8, P[s] + N[s] * (hw + 10.0)
                    if len(segs):
                        d1, d2 = b - a, segs[:, 2:] - segs[:, :2]
                        den = d1[0] * d2[:, 1] - d1[1] * d2[:, 0]
                        w = segs[:, :2] - a
                        with np.errstate(all="ignore"):
                            t, q = (w[:, 0] * d2[:, 1] - w[:, 1] * d2[:, 0]) / den, (w[:, 0] * d1[1] - w[:, 1] * d1[0]) / den
                        share += bool(((t > 0) & (t < 1) & (q >= 0) & (q <= 1)).any())
                    h = T.h(P[s] + N[s] * (hw + off)[:, None]) - y[s]
                    if not on[s]:
                        continue
                    top = h.max()
                    if top < 2.0 or top < 0.6 * (yb[s] - y[s]):
                        D.append((np.nan, 0.0))
                        continue
                    up = np.argmax(h >= 0.15 * top), np.argmax(h >= 0.5 * top), np.argmax(h >= 0.85 * top)
                    D.append((off[up[1]], 0.7 * top / max(off[up[2]] - off[up[0]], 0.25)))
                D = np.array(D)
                if share > 0.3 * len(ix) or np.isfinite(D[:, 0]).mean() < 0.75:
                    continue
                d50, steep = np.nanmedian(D[:, 0]), np.median(D[:, 1])
                if steep < 1.0 or d50 > 7.0 or np.nanstd(D[:, 0]) > 1.6:
                    continue
                # Mitte des verschliffenen Sprungs, mindestens 1,5 m Gehweg
                pts = P[ix] + N[ix] * (hw + max(d50, 1.5))
                out.append({"kind": "retaining_wall", "pts": pts[[*range(0, len(pts) - 1, 4), len(pts) - 1]].tolist(), "neu": True})
    return out


def runs(T):
    c = T.c
    decks = [(b["id"], np.array(b["bot"], float).reshape(-1, 3, 3), np.array(b.get("side") or [0, 1e9, 0], float).reshape(-1, 3)) for b in c["bridge_meshes"]
             if b["id"] not in OWN and len(b.get("bot", [])) >= 9]
    bars = [b for b in c["barriers"] if b["kind"] in ("retaining_wall", "city_wall") and not b.get("bridge")]
    if not decks:
        return
    roads = roads_of(c)
    bars += wall_like(T, decks, [b for b in c["barriers"] if b["kind"] != "fence"])
    if not bars:
        return
    segs = [(np.array(p[:2], float), np.array(q[:2], float), i) for i, b in enumerate(bars) for p, q in zip(b["pts"], b["pts"][1:])]
    for wi, b in enumerate(bars):
        pts = np.array([q[:2] for q in b["pts"]], float)
        lo, hi = pts.min(0), pts.max(0)
        over = [d for d in decks if not ((d[1][:, :, [0, 2]].max((0, 1)) < lo).any() or (d[1][:, :, [0, 2]].min((0, 1)) > hi).any())]
        if not over:
            continue
        P, U, A = stations(pts)
        yb = np.full(len(P), np.nan)
        yt = np.full(len(P), np.nan)
        who = np.full(len(P), -1)
        for k, (_, tris, side) in enumerate(over):
            y = deck_y(P, tris)
            m = np.isfinite(y) & ~(y <= yb)
            yb[m], who[m] = y[m], k
            yt[m] = y[m] + (side[:, 1].max() - tris[:, :, 1].max())
        if not np.isfinite(yb).any():
            continue
        near = [(x, y) for x, y, i in segs if i != wi and (np.maximum(x, y) > lo - 15).all() and (np.minimum(x, y) < hi + 15).all()]
        free = np.zeros(len(P), bool)
        for x, y in openings(pts, c):
            free |= (A > x) & (A < y)
        cand = []
        for sg in (1, -1):
            N = np.c_[-U[:, 1], U[:, 0]] * sg
            in_deck = np.flatnonzero(np.isfinite(yb))
            want = np.zeros(len(P), bool)
            for i in in_deck:
                want |= np.abs(A - A[i]) < GAP
            R = [look(P[i], U[i], N[i], roads, near) if want[i] else None for i in range(len(P))]
            ok = np.array([r is not None for r in R])
            for i in in_deck:
                ok[i] &= R[i] is not None and yb[i] - R[i][1] > CLEAR
            good = ok & np.isfinite(yb) & ~free
            i = 0
            while i < len(P):
                if not good[i]:
                    i += 1
                    continue
                j = k = i
                while k + 1 < len(P) and ok[k + 1] and A[k + 1] - A[j] < GAP and U[k + 1] @ U[k] > 0.6:
                    k += 1
                    if good[k]:
                        j = k
                cand.append((sg, i, j, N, R))
                i = j + 1
        yield wi, b, P, U, A, yb, yt, who, over, free, cand


def build(T, log):
    res = {"mauern": [], "kappen": [], "gehweg": [], "wege": [], "fuesse": [], "weg": []}
    spans = set()
    zones = []
    roads = roads_of(T.c)
    for wi, b, P, U, A, yb, yt, who, over, free, cand in runs(T):
        kept = []
        for sg, i, j, N, R in cand:
            ix = np.arange(i, j + 1)
            if A[j] - A[i] < 2.0:
                continue
            rand = np.array([R[k][0] for k in ix])
            axis = np.array([R[k][1] for k in ix])
            # Höhe am Fahrbahnrand, ruhig entlang der Durchfahrt; das Netz unter Decks ist dort verlässlich
            edge = np.array([T.h(P[k] + R[k][3] * (r + 0.6)) for k, r in zip(ix, rand)])
            base = smooth(axis + np.clip(edge - axis, -0.3, 0.3), 5)
            off = np.arange(-3.5, 12.0, 0.5)
            H = np.array([T.h(P[k] + N[k] * off[:, None]) for k in ix]) - base[:, None]
            back = np.median(H[:, (off <= -1.5)].max(1))
            front = np.array([H[n, (off >= 0.5) & (off <= max(rand[n] - 0.4, 0.5))].max() for n in range(len(ix))])
            foot = np.median([H[n, np.abs(off - max(rand[n] - 0.6, 0.0)).argmin()] for n in range(len(ix))])
            # breiter als 9,5 m ist kein Gehweg mehr, sondern ein Platz oder eine Böschung
            use = back > (2.0 if b.get("neu") else 1.8) and foot < 1.2 and np.percentile(front, 80) > 0.4 and np.median(rand) < 9.5
            # hinter der Mauer liegt ein Damm und keine zweite Fahrbahn
            if use and any(on_road(np.array([P[ix[a]] + N[ix[a]] * o, P[ix[min(a + 6, len(ix) - 1)]] + N[ix[min(a + 6, len(ix) - 1)]] * o]), roads) for a in range(0, len(ix), 6) for o in (FRONT, -BACK / 2, -BACK - 0.1)):
                use = False
            kept.append(dict(sg=sg, i=i, j=j, N=N, R=R, ix=ix, rand=rand, base=base, back=back, front=front.max(), foot=foot, use=use))
        kept.sort(key=lambda q: -q["back"])
        done = np.zeros(len(P), bool)
        for q in kept:
            ix = q["ix"]
            name = "/".join(sorted({q["R"][k][2] for k in ix}))
            ids = sorted({over[who[k]][0] for k in ix if who[k] >= 0})
            if q["use"] and done[ix].any():
                q["use"] = False
            log.append((T.key, ids, name, wi, q["sg"], round(A[ix[-1]] - A[ix[0]], 1), round(float(q["back"]), 1), round(float(q["front"]), 1), round(float(q["foot"]), 1), round(float(np.median(q["rand"])), 1), "neu" if b.get("neu") else "Karte", bool(q["use"]), P[ix[len(ix) // 2]].round(0).tolist()))
            if not q["use"]:
                continue
            done[ix] = True
            q["tops"] = emit(T, q, P, U, A, yb, yt, who, free, res, spans)
            zones.append((P[ix], q["N"][ix], q["rand"], q["base"]))
        used = sorted((q for q in kept if q["use"]), key=lambda q: q["i"])
        for q, w in zip(used, used[1:]):
            if q["sg"] == w["sg"] and 0 < A[w["i"]] - A[q["j"]] < GAP and not free[q["j"]:w["i"]].any():
                jog(T, q, w, P, A, res, spans)
    close(T, zones, res)
    feet(T, zones, res)
    rows = {}
    for z, x in spans:
        rows.setdefault(z, []).append(x)
    for z in sorted(rows):
        xs = sorted(rows[z])
        a = p = xs[0]
        for x in xs[1:] + [None]:
            if x is None or x > p + 1:
                res["gehweg"] += [z, a, p + 1]
                a = x
            p = x
    return res


def emit(T, q, P, U, A, yb, yt, who, free, res, spans):
    ix, N, R, rand, base = q["ix"], q["N"], q["R"], q["rand"], q["base"]
    r2 = lambda v: [round(float(x), 2) for x in v]
    # Oberkante: im Deck, zwischen den Decks bis an den Damm dahinter
    tops = np.where(np.isfinite(yb[ix]), yb[ix] + 0.2, np.nan)
    gap = ~np.isfinite(tops)
    if gap.any():
        dam = np.array([max(T.h(P[k] - N[k] * o) for o in (2.5, 3.5, 4.5)) for k in ix])
        cap = np.interp(A[ix], A[ix][~gap], yt[ix][~gap]) - 0.15
        tops[gap] = np.clip(smooth(dam, 2) + 0.15, base + 1.0, cap)[gap]
    # Stücke: gleicher Zustand (ein Deck oder Lücke), Öffnungen bleiben frei
    kind = np.where(free[ix], -9, who[ix])
    a = 0
    while a < len(ix):
        e = a
        while e + 1 < len(ix) and kind[e + 1] == kind[a]:
            e += 1
        if kind[a] != -9:
            # halbe Station weiter, damit die Stücke aneinanderstoßen
            sel = list(range(a, e + 1))
            c = -(BACK - FRONT) / 2
            pts = [P[ix[a]] - U[ix[a]] * STEP / 2] + [P[ix[k]] for k in sel] + [P[ix[e]] + U[ix[e]] * STEP / 2]
            nn = [N[ix[a]]] + [N[ix[k]] for k in sel] + [N[ix[e]]]
            yy = [tops[a]] + [tops[k] for k in sel] + [tops[e]]
            line = [[*(p + n * c), y] for p, n, y in zip(pts, nn, yy)]
            line = thin(line)
            res["mauern"].append({"p": [r2(p) for p in line], "u": round(float(base[a:e + 1].min()) - 0.6, 2), "s": round(float(A[ix[a]]), 1)})
        a = e + 1
    # Kappen je Station, auch vor den Portalen
    ends = []
    for at, way in ((0, -1), (len(ix) - 1, 1)):
        k = ix[at]
        # Fällt das Gelände kurz hinter dem Ende der Mauer wieder ab, bliebe davor ein einzelner Haufen stehen: bis dorthin eben
        flat = 0.0
        for d in np.arange(1.0, 6.1, 0.5):
            g = P[k] + U[k] * way * d + N[k] * np.linspace(0.0, max(rand[at] - 0.4, 0.5), 6)[:, None]
            if T.h(g).max() < base[at] + 0.6:
                flat = d
                break
        n, d = k + way, STEP
        while 0 <= n < len(P) and abs(A[n] - A[k]) < 14.0 and U[n] @ U[k] > 0.9:
            d = abs(A[n] - A[k])
            ends.append((P[n], N[n], U[n], max(d - 0.7 - flat, 0.01), at))
            n += way
        # Endet die Linie der Karte früher, läuft der Übergang geradeaus weiter, sonst bleibt vor der Ecke eine Zacke
        if not 0 <= n < len(P) or U[n] @ U[k] <= 0.9:
            o = P[n - way]
            for x in np.arange(STEP, 14.0 - d, STEP):
                ends.append((o + U[k] * way * x, N[k], U[k], max(d + x - 0.7 - flat, 0.01), at))
    items = [(P[k], N[k], U[k], 0.0, n) for n, k in enumerate(ix) if not free[k]] + ends
    caps = items[::2] + [items[len(ix) - 1 - int(free[ix].sum())]]      # Vielecke von 1,1 m Länge
    m = T.mask()
    for at, s, u, e, n, cap in [(*i, False) for i in items] + [(*i, True) for i in caps]:
        e = max(e, 0.0)
        w = rand[n]
        y0 = base[n]
        if e > 0.0:
            y0 = base[n] + SLOPE * e
        a0 = -UNDER if e == 0.0 else -0.2
        stripes = max(1, int(np.ceil((w - 0.2 - a0) / 3.0)))
        for z in range(stripes if cap else 0):
            o0, o1 = a0 + (w - 0.2 - a0) * z / stripes, a0 + (w - 0.2 - a0) * (z + 1) / stripes
            y = y0 + 0.12 + 0.02 * (w - (o0 + o1) / 2)
            quad = [at - u * 0.55 + s * o0, at + u * 0.55 + s * o0, at + u * 0.55 + s * o1, at - u * 0.55 + s * o1]
            o = np.linspace(o0, o1, 7)[:, None]
            if (e == 0.0 and z == 0) or (T.h(at + s * o) > y + 0.01).any() or (T.h(at + s * o + u * 0.5) > y + 0.01).any():
                res["kappen"].append([r2(p) for p in quad] + [round(float(y), 2)])
        if e == 0.0 and not cap:
            for o in np.arange(-0.8, w - 0.1, 0.2):
                for t in (-0.25, 0.0, 0.25):
                    p = (at + s * o + u * t - (T.x0, T.z0)) * 2
                    x, z = int(p[0]), int(p[1])
                    if 0 <= x < 4000 and 0 <= z < 4000 and m[z, x] < 128:
                        spans.add((z, x))
    mid = [P[k] + N[k] * (r / 2) for k, r in zip(ix, rand)]
    res["wege"].append([r2(mid[0]), r2(mid[-1]), round(float(np.median(rand)) / 2 + 0.3, 2)])
    return tops


def jog(T, q, w, P, A, res, spans):
    """Kurzes Stück der Mauer zwischen zwei Abschnitten (Versatz, Ecke): Mauer verbinden, Boden davor eben"""
    a, b = q["j"], w["i"]
    N = q["N"]
    k = np.arange(a, b + 1)
    f = (A[k] - A[a]) / (A[b] - A[a])
    y = q["tops"][-1] + (w["tops"][0] - q["tops"][-1]) * f
    c = -(BACK - FRONT) / 2
    line = np.c_[P[k] + N[k] * c, y]
    res["mauern"].append({"p": [[round(float(x), 2) for x in l] for l in thin(line.tolist())], "u": round(float(min(q["base"][-1], w["base"][0])) - 0.6, 2), "s": round(float(A[a]), 1)})
    # Fläche zwischen Mauer und Fahrbahnrand, hinter der Linie um UNDER erweitert
    ring = [P[i] - N[i] * UNDER for i in k] + [P[b] + N[b] * (w["rand"][0] - 0.2), P[a] + N[a] * (q["rand"][-1] - 0.2)]
    lev = float(q["base"][-1] + w["base"][0]) / 2 + 0.15
    res["kappen"].append([[round(float(x), 2) for x in p] for p in ring] + [round(lev, 2)])
    r = np.array(ring)
    m = T.mask()
    lo, hi = ((r.min(0) - (T.x0, T.z0)) * 2).astype(int), ((r.max(0) - (T.x0, T.z0)) * 2).astype(int) + 1
    for z in range(lo[1], hi[1]):
        for x in range(lo[0], hi[0]):
            px, pz = T.x0 + (x + 0.5) / 2, T.z0 + (z + 0.5) / 2
            s = np.roll(r, -1, 0)
            with np.errstate(all="ignore"):
                hit = ((r[:, 1] > pz) != (s[:, 1] > pz)) & (px < (s[:, 0] - r[:, 0]) * (pz - r[:, 1]) / (s[:, 1] - r[:, 1]) + r[:, 0])
            if hit.sum() % 2 and 0 <= x < 4000 and 0 <= z < 4000 and m[z, x] < 128:
                spans.add((z, x))


def on_road(p, roads, slack=0.15):
    """Liegt eine Strecke zwischen zwei der Punkte auf einer Fahrbahn? Sicherung, damit keine Fläche die Durchfahrt verschließt"""
    f = np.linspace(0, 1, 25)[:, None]
    q = np.concatenate([p[i] + (p[j] - p[i]) * f for i in range(len(p)) for j in range(i)])
    for c, hw, _, lo, hi in roads:
        if (q.max(0) < lo).any() or (q.min(0) > hi).any():
            continue
        for a, b in zip(c[:, :2], c[1:, :2]):
            d = b - a
            s = np.clip((q - a) @ d / max(d @ d, 1e-9), 0, 1)
            if (np.hypot(*(q - a - d * s[:, None]).T) < hw - slack).any():
                return True
    return False


def close(T, zones, res):
    """Einzelne Zellen neben den Kappen (Knick oder Versatz der Mauer, Rand der Fahrbahn) blieben als schmaler Grat stehen: mit absenken"""
    T.h(np.zeros(2))
    H = T._h.astype(float)
    cut = np.zeros(H.shape, bool)
    for q in res["kappen"]:
        p = np.array(q[:-1])
        lo, hi = np.floor(p.min(0) - (T.x0, T.z0)).astype(int).clip(0, 1999), np.ceil(p.max(0) - (T.x0, T.z0)).astype(int).clip(0, 1999)
        gx, gz = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
        x, z = gx + T.x0 + 0.5, gz + T.z0 + 0.5
        hit = np.zeros(gx.shape, bool)
        for a, b in zip(p, np.roll(p, -1, 0)):
            if a[1] != b[1]:
                hit ^= ((a[1] > z) != (b[1] > z)) & (x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0])
        cut[gz[hit], gx[hit]] = True
        H[gz[hit], gx[hit]] = np.minimum(H[gz[hit], gx[hit]], q[-1])
    todo = set()
    for P, N, rand, base in zones:
        for k in range(len(P)):
            for o in np.arange(-1.0, rand[k] - 0.2, 0.5):
                q = P[k] + N[k] * o - (T.x0, T.z0)
                todo |= {(int(q[1]) + a, int(q[0]) + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    for _ in range(2):
        for z, x in sorted(todo):
            if not (0 < z < 1999 and 0 < x < 1999):
                continue
            for a, b in ((0, 1), (1, 0), (1, 1), (1, -1)):
                y = max(H[z + a, x + b], H[z - a, x - b])
                if (cut[z + a, x + b] or cut[z - a, x - b]) and H[z, x] > y + 0.3:
                    u, v = T.x0 + x, T.z0 + z
                    res["kappen"].append([[u + 0.02, v + 0.02], [u + 0.98, v + 0.02], [u + 0.98, v + 0.98], [u + 0.02, v + 0.98], round(float(y), 2)])
                    H[z, x], cut[z, x] = y, True
                    break


def feet(T, zones, res):
    """Pfeilerstücke der Brücken (bridge_arches), die im abgetragenen Boden steckten und jetzt vor der Mauer in der Luft hingen.
    Unter Bögen wachsen sie bis in den Boden, unter flachen Decks entfallen sie: Dort trägt die neue Mauer"""
    f = np.array((T.c.get("bridge_arches") or {}).get("tris", []), float).reshape(-1, 3, 3)
    if not len(f) or not zones:
        return
    n = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    key = lambda v: (round(v[0], 2), round(v[1], 2), round(v[2], 2))
    K = [{key(v) for v in t} for t in f]
    # Vierecke wie in BridgePen.quads_of (a b c, a c d). Die Daten sind nicht durchgehend paarweise abgelegt
    quads, i = [], 0
    while i < len(f):
        two = i + 1 < len(f) and (f[i][0] == f[i + 1][0]).all() and (f[i][2] == f[i + 1][1]).all()
        quads.append((i, i + 1) if two else (i,))
        i += len(quads[-1])
    slope = (np.abs(n[:, 1]) > 0.05) & (np.abs(n[:, 1]) < 0.985)
    arch = f[slope].mean(1)
    # Ecken, an denen Laibung oder Gesims hängen: Stirnflächen reichen dort von Kämpfer zu Kämpfer quer über die Straße
    held = {k for i in np.flatnonzero(slope) for k in K[i]}
    roads = roads_of(T.c)
    # Körper: Vierecke, die Ecken teilen
    boss = {}

    def root(k):
        while boss.setdefault(k, k) != k:
            boss[k] = boss[boss[k]]
            k = boss[k]
        return k

    for q in quads:
        ks = [k for i in q for k in K[i]]
        for k in ks[1:]:
            boss[root(k)] = root(ks[0])
    body = {}
    for q in quads:
        body.setdefault(root(next(iter(K[q[0]]))), []).append(q)

    def base_at(v):
        """Gehweghöhe, falls v vor einer der neuen Mauern liegt"""
        for P, N, rand, base in zones:
            d = v[[0, 2]] - P
            k = np.hypot(*d.T).argmin()
            if abs(d[k][0] * N[k][1] - d[k][1] * N[k][0]) < 0.8 and -2.6 < d[k] @ N[k] < rand[k] + 0.3:
                return base[k]
        return None

    for qs in body.values():
        ids = [i for q in qs for i in q]
        v = f[ids].reshape(-1, 3)
        lo = v[:, 1].min()
        low = v[v[:, 1] < lo + 0.03]
        ys = [y for y in map(base_at, low) if y is not None]
        if not ys or not min(ys) + 0.05 < lo < min(ys) + 9.0:
            continue
        box = len(v) <= 36 and not slope[ids].any()
        mid = low.mean(0)
        flat = not len(arch) or np.hypot(*(arch - mid)[:, [0, 2]].T).min() > np.hypot(*(low - mid)[:, [0, 2]].T).max() + 2.5
        if box and flat:
            res["weg"] += ids
            continue
        for q in qs:
            w = f[list(q)].reshape(-1, 3)
            if abs(n[q[0]][1]) > 0.05 and abs(n[q[0]][1]) < 0.985:
                continue
            l = w[:, 1].min()
            foot = {key(p) for p in w if p[1] < l + 0.03}
            upright = abs(n[q[0]][1]) <= 0.05
            if len({(k[0], k[2]) for k in foot}) < 2 or (upright and w[:, 1].max() - l < 0.3) or (not upright and l > lo + 0.03):
                continue
            if l > lo + 0.03 or foot & held or on_road(np.array([[k[0], k[2]] for k in foot]), roads):
                continue
            for i in q:
                for c in range(3):
                    if f[i][c][1] < l + 0.03:
                        res["fuesse"] += [i * 9 + c * 3 + 1, round(float(f[i][c][1]), 3), round(float(min(ys)) - 0.6, 2)]


def thin(l):
    """Punkte auf geraden Stücken weglassen: höchstens 2 cm daneben, geprüft gegen alle ausgelassenen"""
    l = np.array(l)
    out, a = [0], 0
    while a < len(l) - 1:
        b = a + 1
        for e in range(a + 2, len(l)):
            t = np.linspace(0, 1, 2)
            d = l[e] - l[a]
            f = ((l[a + 1:e, :2] - l[a, :2]) @ d[:2]) / max(d[:2] @ d[:2], 1e-9)
            if np.abs(l[a] + d * f[:, None] - l[a + 1:e]).max() > 0.02:
                break
            b = e
        out.append(b)
        a = b
    keep = [out[0]]
    for i in out[1:]:
        if np.hypot(*(l[i, :2] - l[keep[-1], :2])) > 0.24 or i == out[-1]:
            keep.append(i)
    return l[keep].tolist()


def main():
    root, out = sys.argv[1:3]
    only = sys.argv[3:]
    log, res = [], {}
    for key in sorted(os.listdir(root + "/tiles")):
        if (only and key not in only) or not os.path.exists(f"{root}/tiles/{key}/city.json"):
            continue
        got = build(Tile(root, key), log)
        if got["mauern"]:
            res[key] = got
    json.dump(res, open(out, "w"), separators=(",", ":"))
    for l in log:
        print(*l)
    print("Durchfahrten", sum(l[-2] for l in log), "in", len(res), "Kacheln, Kappen", {k: (len(v["kappen"]), len(v["fuesse"]) // 3, len(v["weg"]) // 2) for k, v in res.items()}, "Bytes", os.path.getsize(out))


if __name__ == "__main__":
    main()
