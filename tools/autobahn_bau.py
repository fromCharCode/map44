#!/usr/bin/env python3
"""Baut aus Kartennetz, Luftbildmessung und Geländehöhen die Autobahnstrecke: Decke, Markierung, Schutzplanken, Leitpfosten,
Notrufsäulen, Lärmschutzwände. Schreibt je Kachel godot/assets/strasse/autobahn/<kachel>.json (gelesen von scripts/autobahn.gd).
Aufruf: autobahn_bau.py [Bericht.json]     vorher einmal autobahn_mess.py

Alles wird im Querschnitt eines Zugs beschrieben: Station s längs, u quer (rechts positiv), Bezug ist die Achse. Auf Autobahnen
liegt der linke Rand des linken Streifens überall im selben Abstand C zur Achse, zusätzliche Streifen kommen rechts dazu.
Maße: Fahrstreifen 3,75 m, Seitenstreifen 2,50 m, Randstreifen 0,50 m; Rampen einstreifig 6,00 m mit 4,50 m Streifen, zweistreifig 3,50 m je Streifen.
"""
import re, sys, os, json, math, base64, zlib, collections
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, Point, box
from shapely.strtree import STRtree
from scipy.ndimage import gaussian_filter1d, median_filter, maximum_filter1d, minimum_filter1d, binary_dilation, distance_transform_edt
from scipy.spatial import cKDTree
import rasterio.features, rasterio.transform
import autobahn_netz as A

HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = HIER + "/../godot/assets/strasse/autobahn/"
VERZUG = 30.0                  # halbe Länge der Verziehung, wo ein Streifen ohne Rampe beginnt oder endet
NASE = 4.5                     # so breit wird die Sperrfläche, dahinter beginnt Grün
RAMPE1, RAMPE2, HAUPT = 4.5, 3.5, 3.75
SEITE, RAND, RRAND = 2.5, 0.5, 0.75
bericht = collections.defaultdict(list)
# Dreieck Dresden-West: Die Kartendaten legen die A 4 Richtung Görlitz auf die Brücke der Rampe, die in Wahrheit 7 m über ihr kreuzt. Zwischen
# den beiden Punkten läuft sie geradlinig weiter wie die Gegenfahrbahn, über der unteren Rampe auf eigener Platte
EBENE = [dict(wege=(164189335, 99064094, 4310941, 4233975), von=(-8838.0, -1532.0), bis=(-8603.0, -1576.0), platte=4310941, fort="fill:4310941")]


def mitte(k):
    e, n = map(int, k.split("_"))
    return (e * 1000 + 1000) - 411000, 5656200 - (n * 1000 + 1000)


class Gelaende:
    def __init__(g):
        g.t = {}
    def __call__(g, x, z):
        x, z = np.asarray(x, float), np.asarray(z, float)
        out = np.full(x.shape, np.nan)
        e = (np.floor((x + 411000) / 2000) * 2).astype(int)
        n = (np.floor((5656200 - z) / 2000) * 2).astype(int)
        for a, b in set(zip(e.ravel().tolist(), n.ravel().tolist())):
            k = f"{a}_{b}"
            if k not in g.t:
                f = A.DATEN + k + "/terrain.f32"
                g.t[k] = np.memmap(f, "<f4", "r", shape=(2000, 2000)) if os.path.exists(f) else None
            if g.t[k] is None:
                continue
            m = (e == a) & (n == b)
            cx, cz = mitte(k)
            fx, fz = np.clip(x[m] - cx + 999.5, 0, 1998.99), np.clip(z[m] - cz + 999.5, 0, 1998.99)
            i, j = fx.astype(int), fz.astype(int)
            u, v = fx - i, fz - j
            h = g.t[k]
            out[m] = (h[j, i] * (1 - u) + h[j, i + 1] * u) * (1 - v) + (h[j + 1, i] * (1 - u) + h[j + 1, i + 1] * u) * v
        return out


H = Gelaende()


def weich(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Fahrbahn:
    """ein Zug auf 1-m-Raster"""
    def __init__(f, z, st, mess):
        f.z, f.nr = z, z.nr
        n = max(int(z.L), 2)
        f.s = np.linspace(0, z.L, n + 1)
        f.P = np.c_[np.interp(f.s, z.sroh, z.roh[:, 0]), np.interp(f.s, z.sroh, z.roh[:, 1])]
        f.y = np.interp(f.s, z.sroh, z.roh[:, 2])
        j = np.array([z.stueck(s) for s in np.clip(f.s, 0.01, z.L - 0.01)])
        r = [st[q]["r"] for q in range(len(st))]
        f.j = j
        # Manche Hauptfahrbahn beginnt in den Kartendaten mit einem Stück Rampe (Tangente im Dreieck): Es zählt die längere Klasse,
        # die Maße des Querschnitts wechseln dort, wo die Karte wechselt
        hs = np.array([r[q]["cls"] in ("motorway", "trunk") for q in j])
        f.haupt = bool(hs.mean() > 0.5)
        f.hs = hs if f.haupt else np.zeros(n + 1, bool)
        f.n = np.array([max(int(r[q]["lanes"]), 1) for q in j])
        f.w = np.array([float(r[q]["width"]) for q in j])
        f.br = np.array([bool(r[q]["bridge"]) for q in j])
        f.wid = np.array([int(r[q]["id"]) for q in j])
        f.auto = bool(np.mean([r[q]["cls"].startswith("motorway") for q in j]) > 0.5)
        # kurze Zwischenstücke ohne eigene Streifenzahl (Brückendecks) nehmen die der Nachbarn
        P = gaussian_filter1d(f.P, 6.0 if f.haupt else 3.0, axis=0, mode="nearest")
        P[0], P[-1] = f.P[0], f.P[-1]
        f.P = P
        f.beton = np.zeros(n + 1, bool)
        m = mess.get(f"{z.roh[0][0]:.0f}_{z.roh[0][1]:.0f}")
        f.C = None
        if m is not None:
            m = np.array(m)
            sm = np.arange(len(m)) * 5.0
            hell = median_filter(m[:, 4], 21, mode="nearest")
            f.beton = np.interp(f.s, sm, hell) > 172
            if f.haupt:
                gut = (m[:, 1] > 0.35) & (np.interp(sm, f.s, f.hs.astype(float)) > 0.5)
                if gut.mean() > 0.3:
                    l = np.interp(sm, sm[gut], m[gut, 0]) + 0.15
                    l = gaussian_filter1d(median_filter(l, 13, mode="nearest"), 8.0, mode="nearest")
                    f.C = float(np.median(l))
                    f.richte()
                    f.P = f.P + f.N * ((np.interp(f.s, sm, l) - f.C) * gaussian_filter1d(f.hs.astype(float), 15.0, mode="nearest"))[:, None]
        f.richte()
        if f.haupt and f.C is None:
            f.C = -HAUPT * float(np.median(f.n[f.hs])) / 2
        f.ohne = f.haupt and not f.auto and np.median((f.w - HAUPT * f.n)[f.hs]) < 1.5       # B 173 ohne Seitenstreifen
        lw = np.where(f.hs, RAMPE2 if f.ohne else HAUPT, np.where(f.n == 1, RAMPE1, RAMPE2))
        if f.haupt and f.ohne:
            f.C = -RAMPE2 * float(np.median(f.n[f.hs])) / 2 if m is None else f.C
        f.L = np.where(f.hs, f.C if f.haupt else 0.0, -lw * f.n / 2)
        f.ml = np.where(f.hs, RAND, RRAND)
        f.mr = np.where(f.hs, RAND if f.ohne else SEITE, RRAND)
        if f.haupt and not hs.all():
            lw, f.L, f.ml, f.mr = [gaussian_filter1d(v.astype(float), 12.0, mode="nearest") for v in (lw, f.L, f.ml, f.mr)]
        f.lw = lw
        f.R = f.L + lw * f.n                  # rechter Rand der Streifen, noch ohne Verziehung
        f.block, f.keile, f.auxr = [], [], []
        f.zweig = {}
        f.links = None                        # abweichende Punkte des linken Belagrands (Trenninsel)
        f.rechts = None
        f.lweg = np.zeros(n + 1, bool)        # dort keine linke Randlinie (Streifen läuft in der Hauptfahrbahn)
        f.rweg = np.zeros(n + 1, bool)

    def richte(f):
        T = np.gradient(f.P, axis=0)
        T = gaussian_filter1d(T, 2.0, axis=0, mode="nearest")
        f.T = T / np.maximum(np.hypot(T[:, 0], T[:, 1]), 1e-6)[:, None]
        f.N = np.c_[-f.T[:, 1], f.T[:, 0]]

    def neu(f, P):
        """neue Achse, gleiche Zahl von Punkten: Station bleibt Rasterindex, s wird neu gemessen"""
        f.P = P
        f.s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        f.richte()

    def pt(f, i, u):
        return f.P[i] + f.N[i] * np.asarray(u)[..., None]

    def lot(f, q, i0, i1):
        """nächster Punkt der Achse im Bereich i0..i1: (Index, Versatz)"""
        t = cKDTree(f.P[i0:i1 + 1])
        _, i = t.query(q)
        i = i + i0
        d = ((q - f.P[i]) * f.N[i]).sum(1)
        return i, d


def verziehen(f, knoten):
    """Streifenzahl ändert sich ohne Rampe: Rand läuft über 60 m, an Rampen übernimmt die Rampe"""
    R = f.R.copy()
    L = f.L.copy()
    n = len(f.s) - 1
    for c in np.nonzero(np.diff(f.n))[0]:
        if any(abs(c - k) < 6 for k in knoten):
            continue
        a, b = max(int(c - VERZUG), 0), min(int(c + VERZUG), n)
        for k in knoten:                       # nicht über eine Rampe hinweg
            if a < k < c: a = k + 1
            if c < k < b: b = k - 1
        t = weich((np.arange(a, b + 1) - a) / max(b - a, 1))
        R[a:b + 1] = f.R[a] * (1 - t) + f.R[b] * t
        L[a:b + 1] = f.L[a] * (1 - t) + f.L[b] * t
    f.Rt, f.Lt = R, L


def anschluss(f, F, wo):
    """Achse der Rampe f an Haupt F legen: Sie beginnt nicht auf der Kartenachse, sondern auf ihrem eigenen Streifen"""
    m, sm = getattr(f.z, "start" if wo == "aus" else "ende")
    g = F[m]
    i0 = int(np.argmin(np.hypot(*(g.P - (f.P[0] if wo == "aus" else f.P[-1])).T)))
    lang = min(len(f.s) - 1, 420)
    if wo == "aus":
        idx = np.arange(0, lang + 1)
        a, b = max(i0 - 5, 0), min(i0 + 460, len(g.s) - 1)
        nach, vor = min(i0 + 4, len(g.s) - 1), max(i0 - 4, 0)
    else:
        idx = np.arange(len(f.s) - 1, len(f.s) - 2 - lang, -1)
        a, b = max(i0 - 460, 0), min(i0 + 5, len(g.s) - 1)
        nach, vor = max(i0 - 4, 0), min(i0 + 4, len(g.s) - 1)
    if b - a < 12:
        return
    i, d = g.lot(f.P[idx], a, b)
    weg = np.nonzero(np.abs(d) > 9.0)[0]
    probe = int(weg[0]) if len(weg) else len(d) - 1
    seite = 1.0 if d[probe] >= 0 else -1.0
    k = max(int(g.n[vor]) - int(g.n[nach]), 0)
    nb = int(f.n[idx[min(5, lang)]])
    lwb = HAUPT if (k >= 1 and nb == 1) else (HAUPT if nb == 1 else RAMPE2)
    rand = (g.R[nach] if seite > 0 else g.L[nach])
    if k == 0:
        rand -= seite * HAUPT * 0.9            # kein eigener Streifen: Die Rampe löst sich aus dem rechten Fahrstreifen
    # Ein Streifen der Hauptfahrbahn geht in eine zweistreifige Rampe über: Der zweite öffnet sich erst auf ihr
    b0 = k * HAUPT if 1 <= k < nb else nb * lwb
    if b0 != nb * lwb: bericht["aufweitung"].append([m, wo, *np.round(g.P[i0], 0).tolist()])
    ziel = rand + seite * b0 / 2
    e = 1.2
    dn = seite * (seite * d + seite * ziel + np.sqrt((seite * d - seite * ziel) ** 2 + e * e)) / 2
    ende = np.nonzero(seite * (d - ziel) > 7.0)[0]
    ende = int(ende[0]) if len(ende) else len(d) - 1
    # Rückführung auf die Karte, wo sich beide getrennt haben
    ue = weich((np.arange(len(d)) - (ende - 25)) / 25.0)
    neu = g.P[i] + g.N[i] * dn[:, None]
    # längs glätten, sonst springt der Fußpunkt von Raster zu Raster
    lauf = np.arange(len(d))
    neu = neu * (1 - ue)[:, None] + f.P[idx] * ue[:, None]
    neu = gaussian_filter1d(neu, 5.0, axis=0, mode="nearest")
    neu[0] = g.P[i0] + g.N[i0] * ziel
    P = f.P.copy()
    m2 = min(ende + 20, len(d))
    P[idx[:m2]] = neu[:m2]
    f.neu(P)
    ub = weich(np.arange(len(d)) / 45.0)       # Streifenbreite 3,75 m -> Rampe
    halb0, halb1 = b0 / 2, f.R[idx]
    f.L[idx] = -(halb0 * (1 - ub) + -f.L[idx] * ub)
    f.R[idx] = halb0 * (1 - ub) + halb1 * ub
    um = weich(np.arange(len(d)) / 35.0)
    aussen = f.mr if seite > 0 else f.ml
    aussen[idx] = np.where(True, (g.mr[vor] if seite > 0 else g.ml[vor]) * (1 - um) + aussen[idx] * um, 0)
    f.zweig[wo] = dict(g=m, i0=i0, seite=seite, k=k, nb=nb, vor=vor, nach=nach)
    g.zuw.append((i0, f.nr, wo, seite, k))


def trennung(f, F, wo):
    """Trenninsel zwischen Haupt und Rampe: Blockmarkierung, Sperrfläche, gemeinsamer Belagrand"""
    q = f.zweig.get(wo)
    if q is None:
        return
    g = F[q["g"]]
    i0, seite, nach = q["i0"], q["seite"], q["nach"]
    lang = min(len(f.s) - 1, 420)
    idx = np.arange(0, lang + 1) if wo == "aus" else np.arange(len(f.s) - 1, len(f.s) - 2 - lang, -1)
    innen = f.pt(idx, f.L[idx] if seite > 0 else f.R[idx])
    a, b = (max(i0 - 3, 0), min(i0 + 460, len(g.s) - 1)) if wo == "aus" else (max(i0 - 460, 0), min(i0 + 3, len(g.s) - 1))
    i, d = g.lot(innen, a, b)
    rand = g.Rt[i] if seite > 0 else g.Lt[i]
    spalt = seite * (d - rand)
    naht = np.nonzero(spalt > NASE)[0]
    ende = int(naht[0]) if len(naht) else len(spalt) - 1
    sp = np.nonzero(spalt[:ende + 1] > 0.6)[0]
    spitze = int(sp[0]) if len(sp) else ende
    if not len(naht):
        bericht["keine_nase"].append([f.nr, wo, round(float(spalt.max()), 1), *np.round(f.P[idx[-1]], 0).tolist()])
    ii = np.clip(i, 0, len(g.s) - 1)
    # Belagrand der Hauptfahrbahn im Zwickel
    lo, hi = min(i0, int(ii[ende])), max(i0, int(ii[ende]))
    o = np.argsort(ii[:ende + 1], kind="stable")
    gsp = np.interp(np.arange(lo, hi + 1), ii[:ende + 1][o], np.maximum(spalt[:ende + 1][o], 0.0))
    if seite > 0:
        g.mrz[lo:hi + 1] = gsp * 0.55
        g.rweg[lo:hi + 1] |= gsp < 0.6
    else:
        g.mlz[lo:hi + 1] = gsp * 0.55
        g.lweg[lo:hi + 1] |= gsp < 0.6
    grenze = g.pt(ii[:ende + 1], (rand[:ende + 1] + seite * np.maximum(spalt[:ende + 1], 0) * 0.55))
    attr = "links" if seite > 0 else "rechts"
    if getattr(f, attr) is None:
        setattr(f, attr, np.full((len(f.s), 2), np.nan))
    getattr(f, attr)[idx[:ende + 1]] = grenze
    (f.lweg if seite > 0 else f.rweg)[idx[:spitze + 1]] = True
    u_block = g.R[nach] if seite > 0 else g.L[nach]
    g.block.append((min(i0, int(ii[spitze])), max(i0, int(ii[spitze])), float(u_block)))
    keil = [(int(ii[t]), float(rand[t]), float(d[t])) for t in range(spitze, ende + 1)]
    g.keile.append((seite, sorted(keil), wo, f.nr))
    f.beton[idx[:min(ende + 14, len(idx))]] = g.beton[int(np.clip(ii[ende // 2], 0, len(g.beton) - 1))]
    f.nase = getattr(f, "nase", {})
    f.nase[wo] = (ende, idx, int(ii[ende]))
    bericht["rampen"].append(dict(art=wo, zug=f.nr, haupt=g.nr, x=round(float(g.P[i0][0])), z=round(float(g.P[i0][1])), streifen=q["k"], seite=seite,
        spitze_m=abs(int(ii[spitze]) - i0), nase_m=abs(int(ii[ende]) - i0), sperrflaeche_m=abs(int(ii[ende]) - int(ii[spitze]))))


def glatt(x, sigma):
    """Gaußfilter mit geradliniger Fortsetzung an den Enden: Im Gefälle zöge der Rand sonst nach oben oder unten"""
    n = min(int(4 * sigma), len(x) - 1)
    if n < 2: return x.copy()
    v = np.r_[2 * x[0] - x[n:0:-1], x, 2 * x[-1] - x[-2:-n - 2:-1]]
    return gaussian_filter1d(v, sigma)[n:n + len(x)]


def hoehen(folge, F, platten):
    """Oberfläche jeder Fahrbahn als y = c(s) + q(s) * u, längs geglättet. Das Laserraster rauscht um ein, zwei Zentimeter von Meter zu
    Meter, bei 200 km/h wäre das ein Rütteln. Das Spiel legt danach sein Gelände auf diese Fläche. Brückenplatten sind Teil der Modelle und
    bleiben, wo sie sind: Die Fläche hebt sich über je 60 m sanft auf sie. Rampen übernehmen bis zur Trenninsel die Ebene der Hauptfahrbahn"""
    for nr in folge:
        f = F[nr]; n = len(f.s)
        f.ul = ((f.pl - f.P) * f.N).sum(1); f.ur = ((f.pr - f.P) * f.N).sum(1)
        u = f.ul[:, None] + 0.7 + np.maximum(f.ur - f.ul - 1.4, 0.3)[:, None] * np.linspace(0, 1, 11)[None]
        X = f.P[:, None] + f.N[:, None] * u[..., None]
        h = np.array(H(X[..., 0], X[..., 1]))
        fy = f.y[:, None]
        h = np.where(np.isnan(h) | (f.br | f.fest)[:, None], fy, h)
        nb = maximum_filter1d(f.br.astype(np.uint8), 81) > 0
        h[nb] = np.clip(h[nb], fy[nb] - 0.35, fy[nb] + 0.35)      # vor dem Widerlager fällt das Gelände unter die Brücke
        top = np.full(h.shape, np.nan)
        if platten is not None:
            d, t = platten[0].query(X.reshape(-1, 2), distance_upper_bound=0.8)
            ok = np.isfinite(d); v = np.full(len(d), np.nan); v[ok] = platten[1][t[ok]]
            v = v.reshape(h.shape); top = np.where(np.abs(v - fy) < 1.5, v, np.nan)
            h = np.where(np.isnan(top), h, top)
        h = np.clip(h, np.median(h, 1)[:, None] - 0.25, np.median(h, 1)[:, None] + 0.25)
        um = u.mean(1); du = u - um[:, None]
        q = (h * du).sum(1) / np.maximum((du ** 2).sum(1), 1e-3)
        q = np.clip(q, -0.08, 0.08)
        f.q = glatt(q, 18.0)
        f.c = glatt(h.mean(1) - q * um, 14.0)
        kappe = ((u < f.Lt[:, None]) | (u > f.Rt[:, None])) & (top - f.c[:, None] - f.q[:, None] * u > 0.3)
        top = np.where(kappe, np.nan, top)          # Kappen am Rand der Platte dürfen herausschauen
        fehl = np.nan_to_num(np.nanmax(np.where(np.isnan(top), -9.0, top - f.c[:, None] - f.q[:, None] * u), 1) + 0.015, nan=0.0)
        fehl = np.maximum(fehl, 0.0)
        if fehl.any():
            f.c += gaussian_filter1d(maximum_filter1d(fehl, 121, mode="nearest"), 20.0, mode="nearest", truncate=3.0)
            bericht["anhebung"].append([f.nr, round(float(fehl.max()), 2), *np.round(f.P[int(fehl.argmax())]).tolist()])
        for wo, (ende, idx, _) in getattr(f, "nase", {}).items():
            g = F[f.zweig[wo]["g"]]
            if not hasattr(g, "c"): continue
            m = idx[:min(ende + 76, len(idx))]
            i0 = f.zweig[wo]["i0"]
            i, d = g.lot(f.P[m], max(i0 - 480, 0), min(i0 + 480, len(g.s) - 1))
            w = 1.0 - weich((np.arange(len(m)) - ende - 14) / 60.0)
            # Fußpunkt zwischen den Rasterpunkten, sonst springt die Höhe im Gefälle um Zentimeter
            x = i + ((f.P[m] - g.P[i]) * g.T[i]).sum(1); gx = np.arange(len(g.s))
            gq = np.interp(x, gx, g.q)
            f.c[m] = (np.interp(x, gx, g.c) + gq * d) * w + f.c[m] * (1 - w)
            f.q[m] = gq * w + f.q[m] * (1 - w)
            bericht["naht"].append(round(float(np.abs(np.diff(f.c[m], 2)).max()), 4))
        # Wo die Rampe sonst noch auf einer früheren Fahrbahn liegt (zwei Rampen laufen ohne Trenninsel zusammen), gilt deren Ebene
        dc, dq, nah = np.zeros(n), np.zeros(n), np.zeros(n, bool)
        for nv in folge[:folge.index(nr)]:
            g = F[nv]
            d, i = g.baum.query(f.P, distance_upper_bound=22.0)
            k = np.nonzero(np.isfinite(d))[0]
            if not len(k): continue
            i = i[k]; r_ = f.P[k] - g.P[i]; ug = (r_ * g.N[i]).sum(1); x = i + (r_ * g.T[i]).sum(1)
            quer = (f.N[k] * g.N[i]).sum(1)                                # gegenläufige Fahrbahn: Neigung dreht das Vorzeichen
            gx = np.arange(len(g.s)); gq = np.interp(x, gx, g.q); gc = np.interp(x, gx, g.c) + gq * ug
            m = (ug > g.ul[i] - 1.5) & (ug < g.ur[i] + 1.5) & (np.abs(quer) > 0.8) & (np.abs(gc - f.c[k]) < 1.2) & ~nah[k] & (x > -0.5) & (x < len(g.s) - 0.5)
            dc[k[m]] = gc[m] - f.c[k[m]]; dq[k[m]] = gq[m] * np.sign(quer[m]) - f.q[k[m]]; nah[k[m]] = True
        if nah.any() and np.abs(dc).max() > 0.01:
            dist, j = distance_transform_edt(~nah, return_indices=True)
            w = 1.0 - weich(dist / 60.0)
            f.c, f.q = f.c + dc[j[0]] * w, f.q + dq[j[0]] * w
        # Bleibt ein Knick (Ende an einer Kreuzung, Wechsel der Bezugsfahrbahn), wird er örtlich weiter ausgerundet
        for sig in (8.0, 12.0, 18.0):
            a_ = np.r_[0.0, np.abs(np.diff(gaussian_filter1d(f.c, 1.3), 2)), 0.0] * np.where(f.hs, 200 / 3.6, 80 / 3.6) ** 2
            a_[:7] = 0; a_[-7:] = 0
            if a_.max() < 2.5: break
            w = gaussian_filter1d((maximum_filter1d(a_, int(sig * 5)) > 2.0).astype(float), sig)
            f.c = f.c * (1 - w) + glatt(f.c, sig) * w
        if f.haupt:                                # das Ausrunden darf die Fläche nicht unter eine Platte drücken
            fehl = np.nan_to_num(np.nanmax(np.where(np.isnan(top), -9.0, top - f.c[:, None] - f.q[:, None] * u), 1) + 0.012, nan=0.0)
            if fehl.max() > 0: f.c += gaussian_filter1d(maximum_filter1d(np.maximum(fehl, 0.0), 121, mode="nearest"), 20.0, mode="nearest", truncate=3.0)
        # Am Portal gilt die Höhe der Röhre, der Rest gleicht sich auf 40 m davor aus
        for t, yp in f.portal:
            dy = yp - float(f.c[t] + f.q[t] * (f.L[t] + f.R[t]) / 2)
            bericht["portalhoehe"].append([f.nr, round(dy, 3), *np.round(f.P[t]).tolist()])
            if abs(dy) < 0.8: f.c += dy * (1.0 - weich(np.abs(np.arange(n) - t) / 40.0))
        f.baum = cKDTree(f.P)
        f.hl, f.hr = f.c + f.q * f.ul, f.c + f.q * f.ur
        # Vertikalbeschleunigung bei 200 km/h auf dem rechten Fahrstreifen (Rampen bei 80 km/h), über einen Radstand gemittelt
        uf = (f.L + f.R) / 2
        y = gaussian_filter1d(f.c + f.q * gaussian_filter1d(uf, 15.0, mode="nearest"), 1.3)[6:-6]
        if len(y) > 20:
            v = np.where(f.hs[7:-7], 200 / 3.6, 80 / 3.6)
            a_ = np.abs(np.diff(y, 2)) * v ** 2
            k_ = int(a_.argmax()); bericht["ruck"].append([f.nr, int(f.haupt), round(float(np.percentile(a_, 99)), 2), round(float(a_[k_]), 2), *np.round(f.P[k_ + 7]).tolist()])
        f.hoehe = (f.hl + f.hr) / 2


def kappen(G, gel_, quads, cx, cz):
    """Gelände unter jede Fahrbahn drücken, die über ihm liegen soll, einschließlich 1,5 m daneben: Das Netz zieht seine Dreiecke bis dorthin.
    Liegen zwei Fahrbahnen übereinander, zählt die untere. Zurück kommt, welche Zellen unter einer Decke auf dem Boden liegen"""
    lim = np.full((2000, 2000), np.inf); innen = np.zeros((2000, 2000), bool)
    Q = quads[(np.abs(quads[:, 2] - cx) < 1012) & (np.abs(quads[:, 3] - cz) < 1012) & ((quads[:, 0].astype(int) & 64) == 0)]
    # Wo die Karte die Fahrbahn zu hoch hatte (EBENE), hat sie auch einen Damm aufgeschüttet: der geht 18 m weit mit weg
    for q in Q:
        l0, r0, l1, r1 = q[2:4], q[4:6], q[12:14], q[14:16]
        e = np.stack([l0, r0, l1, r1]); weit = 18.0 if int(q[0]) & 128 else 1.5
        a = np.floor(e.min(0) - (cx - 1000, cz - 1000) - weit).astype(int); b = np.ceil(e.max(0) - (cx - 1000, cz - 1000) + weit).astype(int)
        a, b = np.clip(a, 0, 2000), np.clip(b, 0, 2000)
        if (b <= a).any(): continue
        X, Y = np.meshgrid(np.arange(a[0], b[0]) + cx - 999.5, np.arange(a[1], b[1]) + cz - 999.5)
        P = np.stack([X, Y], -1); m0 = (l0 + r0) / 2; d = (l1 + r1) / 2 - m0; ll = np.hypot(*d)
        if ll < 0.2: continue
        s = ((P - m0) @ d) / ll ** 2; sc = np.clip(s, 0, 1)[..., None]
        l, r = l0 + (l1 - l0) * sc, r0 + (r1 - r0) * sc; w = np.maximum(np.hypot(*np.moveaxis(r - l, -1, 0)), 0.1)
        t = ((P - l) * (r - l)).sum(-1) / w ** 2
        aus_ = np.maximum(np.maximum(-t, t - 1) * w, np.maximum(-s, s - 1) * ll)
        if weit > 2: t, s = np.clip(t, 0, 1), np.clip(s, 0, 1)
        y = (q[10] + (q[20] - q[10]) * s) * (1 - t) + (q[11] + (q[21] - q[11]) * s) * t - np.where(aus_ > 0, 0.02, 0.0)
        br = int(q[0]) & 2
        f = (slice(a[1], b[1]), slice(a[0], b[0]))
        lim[f] = np.minimum(lim[f], np.where(aus_ <= weit, y - (0.15 if br else 0.0), np.inf))
        if not br: innen[f] |= aus_ <= 0
    H0 = np.where(np.isnan(G), gel_, G); m = H0 > lim
    bericht["gekappt"].append([int(cx), int(cz), int(m.sum()), round(float((H0 - lim)[m].max()), 2) if m.any() else 0.0])
    G[m] = lim[m]
    return innen & ~np.isnan(G)


def raster(k, F, teile, decke, cx, cz, quads):
    """Geländehöhen unter der Decke und 3 m daneben, damit das Spielgelände genau an ihr liegt: [Tiefster Wert, Läufe (Zeile, Spalte, Zahl),
    Höhen in 2 mm als Differenz zum Vorgänger], Raster 1 m, Zellmitten"""
    j, i = np.nonzero(decke)
    X = np.c_[cx - 999.5 + i, cz - 999.5 + j]
    gel_ = np.asarray(H.t[k]) if H.t.get(k) is not None else None
    if gel_ is None: return [], decke
    y = np.full(len(X), np.nan); best = np.full(len(X), 1e9)
    for nr, st_ in teile.items():
        f = F[nr]
        d, t = cKDTree(f.P[st_]).query(X, distance_upper_bound=26.0)
        ok = np.nonzero(np.isfinite(d))[0]
        if not len(ok): continue
        t = st_[t[ok]]
        r_ = X[ok] - f.P[t]; u = (r_ * f.N[t]).sum(1); ds = (r_ * f.T[t]).sum(1)
        aus_ = np.maximum(np.maximum(f.ul[t] - u, u - f.ur[t]), 0.0)
        v = np.interp(t + ds, np.arange(len(f.s)), f.c) + f.q[t] * u
        # Liegen zwei Fahrbahnen übereinander, gehört das Gelände zu der, die ihm näher ist
        guete = np.where(aus_ < 0.4, 0.0, aus_) * 4.0 + np.abs(v - gel_[j[ok], i[ok]]) + 100.0 * f.br[t]
        m = (guete < best[ok]) & (aus_ < 1.5)
        y[ok[m]] = v[m]; best[ok[m]] = guete[m]
    G = np.full((2000, 2000), np.nan); G[j, i] = y
    hat = ~np.isnan(G)
    if not hat.any(): return [], decke
    dist, (nj, ni) = distance_transform_edt(~hat, return_indices=True)
    ring = (dist > 0) & (dist <= 3.2) & ~decke
    w = weich((dist[ring] - 1.0) / 2.2)
    G[ring] = G[nj[ring], ni[ring]] * (1 - w) + gel_[ring] * w
    G[G - gel_ > 1.2] = np.nan               # unter Brücken bleibt das Gelände, wo es ist. Ragt es in die Fahrbahn, wird es abgetragen
    innen = kappen(G, gel_, quads, cx, cz)
    hat = ~np.isnan(G)
    basis = float(np.floor(np.nanmin(G))) - 1.0
    Z = np.round((np.nan_to_num(G, nan=basis) - basis) * 500).astype(np.int64)
    lauf, wert = [], []
    for z_ in np.nonzero(hat.any(1))[0]:
        for a, b in laeufe(hat[z_]):
            lauf += [int(z_), int(a), int(b - a + 1)]
            wert += np.diff(np.r_[0, Z[z_, a:b + 1]]).tolist()
    out = [basis]
    for v in (lauf, wert):
        roh = np.array(v, "<u2" if v is lauf else "<i4").astype("<i2").tobytes()
        co = zlib.compressobj(9, zlib.DEFLATED, 15)
        out += [len(roh), base64.b64encode(co.compress(roh) + co.flush()).decode()]
    return out, innen


def aux_marken(g):
    """Blockmarkierung längs der Ein- und Ausfädelungsstreifen auf der Hauptfahrbahn"""
    n = len(g.s) - 1
    for i0, _, wo, seite, k in g.zuw:
        if k < 1 or seite < 0:
            if k < 1: bericht["ohne_streifen"].append([g.nr, wo, *np.round(g.P[i0], 0).tolist()])
            continue
        d = -1 if wo == "aus" else 1
        nach = int(np.clip(i0 - 4 * d, 0, n)); vor = int(np.clip(i0 + 4 * d, 0, n))
        u = g.R[nach]
        i = vor
        while 0 < i < n and g.R[i] > u + 1.0 and abs(i - i0) < 900:
            i += d
        l = abs(i - i0)
        bericht["fs_laenge"].append([wo, l, g.nr, *np.round(g.P[i0], 0).tolist()])
        if l > 420:                            # eigener Streifen: Blockmarkierung nur nahe der Rampe
            i = i0 + d * 300
        elif 0 < i < n:
            i -= d * 4
        a, b = min(i, i0), max(i, i0)
        # Rampen liegen mittig auf ihrer Achse, dort wandert die Streifengrenze mit dem rechten Rand
        g.block.append((a, b, float(u) if g.haupt else g.R[a:b + 1] - k * g.lw[a:b + 1]))
        g.auxr.append((a, b, float(u)))


def laeufe(m):
    """zusammenhängende Bereiche (von, bis einschließlich)"""
    m = np.r_[False, m, False]
    a = np.nonzero(m[1:] & ~m[:-1])[0]
    b = np.nonzero(~m[1:] & m[:-1])[0] - 1
    return list(zip(a.tolist(), b.tolist()))


def schliessen(m, luecke, kurz):
    m = m.copy()
    for a, b in laeufe(~m):
        if a > 0 and b < len(m) - 1 and b - a < luecke: m[a:b + 1] = True
    for a, b in laeufe(m):
        if b - a < kurz: m[a:b + 1] = False
    return m


# Schiefe Unterführung mit rechtwinkliger Platte: Neben der Decke bliebe eine kahle Betonecke. Sie bekommt wie andere Autobahnbrücken
# eine eigene Platte unter der Decke, mit Kappe, Planke und Geländer
ECKIG = [dict(k="408_5660", fort=["DESNATPU10001D0B", "fill:4233995", "fill:4234001"], wege=(4233995, 4234001))]


def tunnel_achsen(ka):
    """Autobahntunnel der Karte: [Achse mit Höhe, Breite, Portal am Anfang, Portal am Ende]"""
    aus = []
    for k in ka:
        for t in json.load(open(A.DATEN + k + "/city.json")).get("tunnels") or []:
            if len(t["pts"]) > 2 and float(t["w"]) > 7: aus.append((np.array([p[:3] for p in t["pts"]], float), float(t["w"]), bool(t["p0"]), bool(t["p1"])))
    return aus


def auf_roehre(f, roehren):
    """An den Portalen läuft die Fahrbahn auf die Röhrenachse ein: Dort liegen die Fahrstreifen mittig (scripts/tunnels.gd), das Luftbild
    gibt vor dem Berg bis zu 3 m andere Werte. Die Verschiebung klingt über 160 m aus, zwischen zwei nahen Tunneln geht sie ineinander über"""
    n = len(f.s); f.innen = np.zeros(n, bool); f.portal = []
    ver = np.full(n, np.nan); mitte_ = (f.L + f.R) / 2
    for Q, w, p0, p1 in roehren:
        if np.hypot(*(f.P - Q[len(Q) // 2, :2]).T).min() > len(Q) * 2 + 50: continue
        st_ = np.r_[0, np.cumsum(np.hypot(*np.diff(Q[:, :2], axis=0).T))]
        s = np.arange(0.0, st_[-1], 0.5); X = np.c_[np.interp(s, st_, Q[:, 0]), np.interp(s, st_, Q[:, 1])]; yq = np.interp(s, st_, Q[:, 2])
        # Die Achse geht 14 m vor dem Portal geradeaus weiter, damit die Fahrbahn auch in ihrer Richtung einläuft
        v0, v1 = X[0] - X[min(16, len(X) - 1)], X[-1] - X[max(len(X) - 17, 0)]; g_ = np.arange(0.5, 14.1, 0.5)
        X = np.vstack([X[0] + np.outer(g_[::-1], v0 / np.hypot(*v0)), X, X[-1] + np.outer(g_, v1 / np.hypot(*v1))])
        s = np.r_[-g_[::-1], s, s[-1] + g_]; yq = np.r_[np.full(len(g_), yq[0]), yq, np.full(len(g_), yq[-1])]
        d, i = cKDTree(X).query(f.P + f.N * mitte_[:, None])
        drin = (d < 7.0) & (np.abs(f.y - yq[i]) < 4.0) & (i > 0) & (i < len(s) - 1)
        if not (drin & (s[i] > -1.5) & (s[i] < st_[-1] + 1.5)).any(): continue
        ver[drin] = ((X[i] - f.P) * f.N).sum(1)[drin] - mitte_[drin]
        f.innen |= drin & (s[i] > 2.0) & (s[i] < st_[-1] - 2.0)          # an der Kachelgrenze überlappen sich die Röhrenstücke
        for da, yp, j in ((p0, Q[0, 2], Q[0, :2]), (p1, Q[-1, 2], Q[-1, :2])):
            t = int(np.hypot(*(f.P + f.N * mitte_[:, None] - j).T).argmin())
            if da and np.hypot(*(f.P[t] + f.N[t] * mitte_[t] - j)) < 8: f.portal.append((t, float(yp)))
    k = np.nonzero(~np.isnan(ver))[0]
    if not len(k): return
    bericht["portal"].append([f.nr, len(k), round(float(np.abs(ver[k]).max()), 2), *np.round(f.P[k[0]]).tolist(), int(f.n[k[0]]), [round(y, 2) for _, y in f.portal]])
    i = np.arange(n); vor = np.maximum.accumulate(np.where(np.isnan(ver), -1, i)); nach = np.minimum.accumulate(np.where(np.isnan(ver), n, i)[::-1])[::-1]
    a = np.where(vor >= 0, ver[np.maximum(vor, 0)], 0.0); b = np.where(nach < n, ver[np.minimum(nach, n - 1)], 0.0)
    da, db = np.where(vor >= 0, i - vor, 10 ** 6), np.where(nach < n, nach - i, 10 ** 6)
    zwischen = da + db < 330
    x = np.where(zwischen, weich(da / np.maximum(da + db, 1)), 0.0)
    v = np.where(zwischen, a * (1 - x) + b * x, a * (1 - weich(da / 160.0)) + b * (1 - weich(db / 160.0)))
    v = np.where(np.isnan(ver), v, ver)
    f.neu(f.P + f.N * gaussian_filter1d(v, 6.0, mode="nearest")[:, None])


def hindernisse(O, stadt, bericht):
    """Brückenpfeiler, die in die verbreiterte Decke ragen, stehen danach gleichlaufend zur Fahrbahn wie an echten Überführungen und rücken so
    weit wie nötig hinter die Schutzplanke ("pfeiler": x, z, neues x, neues z, neuer Winkel). Lichtmasten einer Nachbarkachel, die auf der Decke stehen, entfallen ("mast"): autobahn.gd prüft nur die eigene Kachel"""
    Q = np.array([q for o in O.t.values() for q in o["decke"]], float)
    M = (Q[:, 2:4] + Q[:, 4:6] + Q[:, 12:14] + Q[:, 14:16]) / 4
    baum = cKDTree(M)
    def lage(x, z):
        for i in sorted(baum.query_ball_point([x, z], 18.0)):
            q = Q[i]; l = q[2:4]; b = np.hypot(*(q[4:6] - l)); t = q[12:14] - l; tl = np.hypot(*t)
            if tl < 0.3 or b < 1: continue
            n = (q[4:6] - l) / b; v = np.array([x, z]) - l
            if -0.2 <= v @ t / tl < tl: yield v @ n, b, n, (q[10] + q[11]) / 2
    bericht["pfeiler"] = []; bericht["pfeiler_bleibt"] = []; bericht["mast"] = []
    for k in O.t:
        if k not in stadt: continue                       # Randkachel ohne Kartendaten
        e, n_ = map(int, k.split("_")); x0 = e * 1000 - 411000; z0 = 5656200 - n_ * 1000 - 2000
        ba = stadt[k].get("bridge_arches") or {}
        for p in ba.get("piers", []) + ba.get("gpiers", []):
            for u, b, n, y in lage(p[0], p[1]):
                if not p[5] - 1 < y < p[4] - 3: continue
                ax = np.array([math.cos(p[2]), -math.sin(p[2])]); az = np.array([math.sin(p[2]), math.cos(p[2])])
                halb = abs(ax @ n) * p[3] / 2 + abs(az @ n) * (p[6] / 2 if len(p) > 6 else 1.1)
                rechts = u > b / 2; frei = (u - b if rechts else -u) - halb
                if frei > 0.05 or frei < -halb - 6: continue
                halb = p[6] / 2 if len(p) > 6 else 1.1
                weit = max(1.0 - ((u - b if rechts else -u) - halb), 0.0)
                q = np.array(p[:2]) + n * weit * (1 if rechts else -1)
                # Pfeiler im Mittelstreifen haben auf der anderen Seite die Gegenfahrbahn: Dann bleibt er stehen und kommt nur in den Bericht
                if any(-halb - 0.3 < u2 < b2 + halb + 0.3 and p[5] - 1 < y2 < p[4] - 3 for u2, b2, _, y2 in lage(*q)):
                    bericht["pfeiler_bleibt"].append([k, p[0], p[1], round(-frei, 2)]); break
                O.t[k].setdefault("pfeiler", []).append([p[0], p[1], round(float(q[0]), 2), round(float(q[1]), 2), round(math.atan2(n[0], n[1]), 3)]); bericht["pfeiler"].append([k, round(p[0]), round(p[1]), round(-frei, 2), round(weit, 2)])
                break
        for l in stadt[k].get("lamps", []):
            x, z = float(l[0]), float(l[1])
            if x0 <= x < x0 + 2000 and z0 <= z < z0 + 2000: continue
            if any(-0.5 < u < b + 0.5 and abs(y - l[2]) < 3 for u, b, n, y in lage(x, z)):
                O.t[k].setdefault("mast", []).append([l[0], l[1]]); bericht["mast"].append([k, l[0], l[1]])


class Ausgabe:
    def __init__(o):
        o.t = collections.defaultdict(lambda: collections.defaultdict(list))
    def k(o, x, z):
        e = int(math.floor((x + 411000) / 2000) * 2); n = int(math.floor((5656200 - z) / 2000) * 2)
        return o.t[f"{e}_{n}"]


def main():
    st = A.laden()
    Z = A.zuege(st)
    mess = json.load(open(HIER + "/autobahn_mess.json"))
    F = {z.nr: Fahrbahn(z, st, mess) for z in Z if z.L > 12}
    röhren = tunnel_achsen(sorted({s["k"] for s in st}))
    for f in F.values(): auf_roehre(f, röhren)
    for f in F.values():
        f.zuw = []
        f.mrz = np.full(len(f.s), np.nan); f.mlz = f.mrz.copy()
    weg_breite = {}; PLATTE = {}
    for k in sorted({s["k"] for s in st}):
        c = json.load(open(A.DATEN + k + "/city.json"))
        eig = {int(b["id"]) for b in c.get("bridges") or []} & {int(r["id"]) for r in c["roads"] if r["cls"] in A.KL and int(r["oneway"]) == 1}
        for i in eig: PLATTE.setdefault(i, set()).add(k)
        for eb in ECKIG:
            if eb["k"] == k:
                for i in eb["wege"]: PLATTE.setdefault(i, set())
        for r in c["roads"]:
            if r["cls"] in ("service", "unclassified", "residential", "tertiary"):
                for p in r["pts"]: weg_breite[A.key(p)] = float(r["width"])
    # Haupt vor Rampe
    fertig, rest = [], list(F)
    while rest:
        dran = [n for n in rest if all(getattr(F[n].z, a)[0] in fertig or getattr(F[n].z, a)[0] not in F for a in ("start", "ende") if hasattr(F[n].z, a))] or rest[:1]
        for n in dran:
            for a, wo in (("start", "aus"), ("ende", "ein")):
                if hasattr(F[n].z, a) and getattr(F[n].z, a)[0] in F:
                    anschluss(F[n], F, wo)
            fertig.append(n); rest.remove(n)
    fn = HIER + "/autobahn_platten.json"                # Oberkanten der Brückenplatten, im Spiel gemessen (scripts/dev/autobahn_pruef.gd)
    platten = None
    if os.path.exists(fn):
        p = np.array(json.load(open(fn)), float).reshape(-1, 3)
        platten = (cKDTree(p[:, :2]), p[:, 2])
    for f in F.values():
        verziehen(f, [i0 for i0, *_ in f.zuw])
    for f in F.values():
        trennung(f, F, "aus"); trennung(f, F, "ein")
    for g in F.values():
        if not g.haupt: continue
        g.beton = schliessen(schliessen(g.beton, 250, 250), 250, 1)
        m = np.zeros(len(g.s), bool)                  # im Bereich einer Rampe kein Wechsel, er rückt davor oder dahinter
        for i0, nr, wo, *_ in g.zuw:
            e = F[nr].nase[wo][2] if wo in getattr(F[nr], "nase", {}) else i0
            m[max(min(i0, e) - 25, 0):max(i0, e) + 40] = True
        for a, b in laeufe(m):
            if 0 < g.beton[a:b + 1].mean() < 1: g.beton[a:b + 1] = g.beton[a:b + 1].mean() > 0.5
        for i0, nr, wo, *_ in g.zuw:
            if wo not in getattr(F[nr], "nase", {}): continue
            ende, idx, e = F[nr].nase[wo]
            F[nr].beton[idx[:min(ende + 14, len(idx))]] = g.beton[min(e, len(g.s) - 1)]
        bericht["belagwechsel"] += [[g.nr, *np.round(g.P[t]).tolist()] for t in np.nonzero(np.diff(g.beton.astype(int)))[0]]
    for f in F.values():
        aux_marken(f)
        # Belagränder
        ml = np.where(np.isnan(f.mlz), f.ml, np.minimum(f.mlz, f.ml * 0 + 9)); mr = np.where(np.isnan(f.mrz), f.mr, f.mrz)
        f.PL, f.PR = f.Lt - ml, f.Rt + mr
        # Rampe geht in einen schmaleren Weg über (Rastplatz): Belag läuft über 20 m auf dessen Breite
        for ende_, attr in ((0, "start"), (len(f.s) - 1, "ende")):
            if f.haupt or hasattr(f.z, attr): continue
            t = np.clip(np.abs(np.arange(len(f.s)) - ende_) / 20.0, 0, 1)
            w = weg_breite.get(A.key(f.z.roh[ende_ and -1]), 0.0) / 2
            if w < 1.2 or w > (f.PR[ende_] - f.PL[ende_]) / 2 - 0.3: continue
            c = (f.PR + f.PL) / 2; hb_ = (f.PR - f.PL) / 2
            hb_ = hb_ * weich(t) + w * (1 - weich(t))
            f.PL, f.PR = c - hb_, c + hb_
            f.lweg |= t < 0.7; f.rweg |= t < 0.7
        i = np.arange(len(f.s))
        f.pl, f.pr = f.pt(i, f.PL), f.pt(i, f.PR)
        for attr, ziel in (("links", f.pl), ("rechts", f.pr)):
            q = getattr(f, attr)
            if q is not None:
                g = ~np.isnan(q[:, 0]); ziel[g] = q[g]
        f.fest = np.zeros(len(f.s), bool)
        for eb in EBENE:
            if not np.isin(f.wid, eb["wege"]).any(): continue
            a, b = (int(np.hypot(*(f.P - p).T).argmin()) for p in (eb["von"], eb["bis"]))
            f.y[a:b + 1] = np.linspace(f.y[a], f.y[b], b - a + 1); f.fest[a:b + 1] = True
        # Unterführungen, die in den Kartendaten nicht als Brücke stehen: Das Geländemodell hat dort den Einschnitt der unteren Straße,
        # die Autobahn fiele bis zu 10 m hinein. Sie gelten als Brücke und bekommen im Spiel eine einfache Platte
        hm = np.nanmedian(np.array([H(*f.pt(i, f.PL * (1 - t) + f.PR * t).T) for t in (0.1, 0.3, 0.5, 0.7, 0.9)]), 0)
        loch = np.nan_to_num(f.y - hm, nan=0.0) > 0.6
        f.loch = (maximum_filter1d(loch.astype(np.uint8), 7) > 0) & ~f.br
        # Autobahnbrücken ohne Bauwerk im Stadtmodell: Ihre einfache Platte (roads.gd) deckte die Decke zu, sie bekommen dieselbe wie Unterführungen
        eigen = f.br & np.isin(f.wid, list(PLATTE) + [e["platte"] for e in EBENE])
        f.kap = eigen.copy()
        for a, b in laeufe(f.loch):
            if np.nanmax(np.r_[0.0, (f.y - hm)[a:b + 1]]) > 1.8 and b - a >= 6: f.kap[a:b + 1] = True
        f.loch |= eigen
        f.br = f.br | f.loch
        for a, b in laeufe(f.loch): bericht["unterfuehrung"].append([f.nr, b - a + 1, *np.round(f.P[(a + b) // 2]).tolist()])
    # Der Belagrand der Rampe beginnt bündig am Rand der Hauptfahrbahn und läuft über 45 m auf seine eigene Lage, sonst steht dort eine Ecke
    for nr in fertig:
        f = F[nr]
        for wo, q in f.zweig.items():
            if wo not in getattr(f, "nase", {}): continue
            g = F[q["g"]]; idx = f.nase[wo][1][:46]
            ran, gr, eig = (f.pr, g.pr, f.PR) if q["seite"] > 0 else (f.pl, g.pl, f.PL)
            e = idx[0]; dl = float((gr[q["vor"]] - ran[e]) @ f.N[e])
            bericht["ecke"].append(round(dl, 2))
            if 0.1 < abs(dl) < 6.0:
                eig[idx] += dl * (1 - weich(np.arange(len(idx)) / 45.0))
                ran[idx] = f.pt(idx, eig[idx])
    hoehen(fertig, F, platten)
    # --- fremde Straßen, Geländer, Mauern
    ka = sorted({s["k"] for s in st})
    fbr, fserv = [], []
    fremd, fy, gel, waende, baeume, bruecke = [], [], [], [], {}, []
    stadt = {}; roehre = []
    # Etliche Brücken liegen im Stadtmodell bis 4 m neben der Fahrbahn, ihr Geländer stünde auf dem Seitenstreifen oder im rechten Fahrstreifen. Es rückt an den
    # Rand der Decke: Die alten Stücke entfallen, dort bekommt die Decke eine eigene Kappe mit derselben Bauart
    for f in F.values(): f.neurand = {1: np.zeros(len(f.s), bool), -1: np.zeros(len(f.s), bool)}; f.glas = np.zeros(len(f.s), bool)
    hb = [f for f in F.values() if f.haupt]; hw = np.concatenate([np.full(len(f.s), f.nr) for f in hb]); hi = np.concatenate([np.arange(len(f.s)) for f in hb])
    hbaum = cKDTree(np.vstack([f.P for f in hb]))
    def im_fahrraum(g):
        l = math.hypot(g[2] - g[0], g[3] - g[1]); n_ = max(int(l), 1); treffer = []
        for t in np.linspace(0.5 / n_, 1 - 0.5 / n_, n_):
            q = np.array([g[0] + (g[2] - g[0]) * t, g[1] + (g[3] - g[1]) * t])
            for i_ in hbaum.query_ball_point(q, 14.0):
                f = F[hw[i_]]; a = hi[i_]; r_ = q - f.P[a]
                if abs(r_ @ f.T[a]) > 0.6 or abs(f.hoehe[a] - g[4]) > 1.6 or not f.br[a]: continue
                u = r_ @ f.N[a]; tief = min(u - f.ul[a], f.ur[a] - u)
                if tief > 0.7: treffer.append((f, a, (1 if f.ur[a] - u < u - f.ul[a] else -1) if abs((g[2] - g[0]) * f.T[a][0] + (g[3] - g[1]) * f.T[a][1]) > 0.9 * l else 0))
        if len(treffer) > 0.5 * n_ or any(t[2] == 0 for t in treffer):
            for f, a, sd in treffer:
                if sd: f.neurand[sd][a] = True; f.glas[a] |= g[5] == "glass"          # Querstücke am Brückenende entfallen ohne Ersatz
            return True
        return False
    for k in ka:
        c = json.load(open(A.DATEN + k + "/city.json"))
        stadt[k] = c
        for t in c.get("tunnels") or []:
            if len(t["pts"]) > 1: roehre.append(LineString([p[:2] for p in t["pts"]]).buffer(float(t["w"]) / 2 + 2.0, cap_style="flat"))
        for r in c["roads"]:
            if (r["cls"] in A.KL and int(r["oneway"]) == 1) or r["cls"] in ("footway", "path", "cycleway", "steps"):
                continue
            l = LineString([(p[0], p[1]) for p in r["pts"]])
            fserv.append(r["cls"] in ("service", "track")); fbr.append(bool(r["bridge"])); fremd.append(l.buffer(float(r["width"]) / 2, cap_style="flat")); fy.append(float(np.mean([p[2] for p in r["pts"]])))
        for r in c["roads"]:
            if r["bridge"]: bruecke.append((LineString([(p[0], p[1]) for p in r["pts"]]), float(np.mean([p[2] for p in r["pts"]])), float(r["width"])))
        eck = [np.array((b_.get("top") or []) + (b_.get("top_conc") or []), float).reshape(-1, 3) for eb in ECKIG if eb["k"] == k for b_ in c["bridge_meshes"] if b_.get("id") in eb["fort"]]
        eck = np.vstack(eck) if eck else None
        eckf = shapely.convex_hull(shapely.multipoints(eck[:, [0, 2]])).buffer(1.5) if eck is not None else None
        for g in list(c.get("bridge_rails", [])):
            m_ = ((g[0] + g[2]) / 2, (g[1] + g[3]) / 2); weg_ = False
            for f in F.values():
                if not f.fest.any(): continue
                t = int(np.hypot(*(f.P - m_).T).argmin()); r_ = np.array([g[2] - g[0], g[3] - g[1]])
                weg_ |= f.fest[t] and np.hypot(*(f.P[t] - m_)) < 16 and g[4] > f.y[t] + 3 and abs(r_ @ f.T[t]) > 0.9 * np.hypot(*r_)
            weg_ |= eckf is not None and abs(g[4] - eck[:, 1].mean()) < 2.5 and shapely.contains_xy(eckf, *m_)
            weg_ = weg_ or im_fahrraum(g)
            if weg_:
                bericht["gel_weg"].append([k, *g[:5]]); continue
            n = max(int(math.hypot(g[2] - g[0], g[3] - g[1])), 1)
            for t in np.linspace(0, 1, n + 1): gel.append((g[0] + (g[2] - g[0]) * t, g[1] + (g[3] - g[1]) * t, g[4]))
        for b in c.get("barriers", []):
            if b["kind"] == "wall" and (b["h"] or 0) >= 3 and b.get("mat") != "glass": waende.append((k, b))
    for f in F.values():
        for sd in (1, -1):
            if not f.neurand[sd].any(): continue
            f.neurand[sd] = schliessen(f.neurand[sd], 60, 4) & f.br
            a, e = np.nonzero(f.neurand[sd])[0][[0, -1]]
            bericht["neurand"].append([f.nr, sd, int(f.neurand[sd].sum()), *np.round(f.P[a]).tolist(), *np.round(f.P[e]).tolist()])
            f.glas = maximum_filter1d(f.glas.astype(np.uint8), 61) > 0
    roehre = shapely.union_all(roehre) if roehre else Polygon()
    shapely.prepare(roehre)
    for f in F.values(): f.tunnel = shapely.contains_xy(roehre, f.P[:, 0], f.P[:, 1])
    baum = STRtree(fremd); fy = np.array(fy); fserv = np.array(fserv)
    gel = np.array(gel); gb = cKDTree(gel[:, :2])
    def in_fremd(P, y, mehr=0.0, stadt_=False):
        q = shapely.points(P)
        a, b = baum.query(q, predicate="dwithin", distance=max(mehr, 1e-3))
        m = np.zeros(len(P), bool)
        g = np.abs(fy[b] - np.asarray(y)[a]) < 3.0
        if stadt_: g &= ~fserv[b]              # Rastplatzwege: Die Rampe reicht bis an sie heran
        m[a[g]] = True
        return m
    def an_gelaender(P, y, r=2.2):
        m = np.zeros(len(P), bool)
        for i, l in enumerate(gb.query_ball_point(P, r)):
            m[i] = any(abs(gel[t, 2] - y[i]) < 2.5 for t in l)
        return m
    # Belagflächen aller Züge
    flaeche, fnr = [], []
    for f in F.values():
        for a in range(0, len(f.s) - 1, 20):
            b = min(a + 21, len(f.s))
            p = Polygon(np.r_[f.pl[a:b], f.pr[a:b][::-1]])
            flaeche.append(p if p.is_valid else shapely.union_all(shapely.convex_hull(shapely.multipoints(np.stack([f.pl[a:b - 1], f.pr[a:b - 1], f.pr[a + 1:b], f.pl[a + 1:b]], 1))))); fnr.append((f.nr, float(f.hoehe[a])))
    ftree = STRtree(flaeche); fh = np.array([h for _, h in fnr])
    def auf_decke(P, y, mehr=0.35):
        a, b = ftree.query(shapely.points(P), predicate="dwithin", distance=mehr)
        m = np.zeros(len(P), bool); g = np.abs(fh[b] - np.asarray(y)[a]) < 3.0; m[a[g]] = True
        return m
    # Bauwerke über und unter der Autobahn: Daneben wächst nichts, vom Fahrersitz aus stünde es auf der Brücke
    bau = [(l.buffer(w / 2, cap_style="flat"), by) for l, by, w in bruecke if len(ftree.query(l, predicate="dwithin", distance=2.0))]
    bautree = STRtree([p for p, _ in bau]); bauy = np.array([y for _, y in bau])
    O = Ausgabe()
    r2, r3 = (lambda v: round(float(v), 2)), (lambda v: round(float(v), 3))
    for f in F.values():
        i = np.arange(len(f.s)); n = len(i) - 1
        mitten = f.pt(i, (f.Lt + f.Rt) / 2)
        f.zu = in_fremd(mitten, f.hoehe, 0.0, True) | f.innen  # Rampenende in der Kreuzung: dort gilt der Belag der Stadtstraße
        # --- Decke: Zeilen alle 4 m, an der Nase doppelt
        kl, kr = ((f.kap | f.neurand[sd]) & ~auf_decke(p + f.N * sd * 1.3, f.hoehe) & ~in_fremd(p + f.N * sd * 1.3, f.hoehe, 0.0, True) for sd, p in ((-1, f.pl), (1, f.pr)))
        kl &= ~f.tunnel; kr &= ~f.tunnel
        kopf = lambda m, a, b: (256 if a and not m[a - 1] else 0) + (512 if b < n and not m[min(b + 1, n)] else 0)     # Anfang und Ende der Kappe
        halt = set(range(0, n + 1, 4)) | {n} | {t for t in range(0, n + 1, 2) if f.br[t]}
        sprung = np.nonzero(np.hypot(*np.diff(f.pr, axis=0).T) > 1.6)[0].tolist() + np.nonzero(np.hypot(*np.diff(f.pl, axis=0).T) > 1.6)[0].tolist()
        sprung += np.nonzero(np.diff(f.beton.astype(int)))[0].tolist() + np.nonzero(np.diff(f.br.astype(int)))[0].tolist()
        halt |= set(np.nonzero(np.diff(f.innen.astype(int)))[0].tolist())
        for c in sprung: halt |= {c, c + 1}
        halt = sorted(halt)
        for a, b in zip(halt, halt[1:]):
            if f.zu[a] and f.zu[b]: continue
            m = (f.pl[a] + f.pr[b]) / 2
            z = []
            QL, QR = [f.pl[a], f.pl[b]], [f.pr[a], f.pr[b]]
            if b == a + 1:
                # Sprung des Rands (Knoten, Trenninselspitze): der breitere Rand gilt für den ganzen Meter, sonst bleibt ein Zwickel offen
                for Q, sd in ((QL, -1), (QR, 1)):
                    u = [((Q[h] - f.P[t]) * f.N[t]).sum() for h, t in enumerate((a, b))]
                    if abs(u[0] - u[1]) > 1.2:
                        w = max(u) if sd > 0 else min(u)
                        for h, t in enumerate((a, b)):
                            if abs(u[h] - w) > 0.3: Q[h] = f.P[t] + f.N[t] * w      # die breite Zeile bleibt, wie die Nachbarzeile sie kennt
            W_ = [f.Rt[a] - f.Lt[a], f.Rt[b] - f.Lt[b]]
            if b == a + 1 and abs(W_[0] - W_[1]) > 1.2: W_ = [max(W_)] * 2        # ein Streifen endet: Rollspuren bis an den Stoß
            for h, t in enumerate((a, b)):
                ul = ((QL[h] - f.P[t]) * f.N[t]).sum(); ur = ((QR[h] - f.P[t]) * f.N[t]).sum()
                z += [r2(QL[h][0]), r2(QL[h][1]), r2(QR[h][0]), r2(QR[h][1]), r2(ul - f.Lt[t]), r2(ur - f.Lt[t]), r2(W_[h]), r2(f.s[t]), round(float(f.c[t] + f.q[t] * ul), 4), round(float(f.c[t] + f.q[t] * ur), 4)]
            O.k(*m)["decke"].append([int(f.beton[a]) + 2 * int(f.br[a]) + 8 * int((f.loch[a] and f.loch[b]) or any(v[a] and v[b] for v in f.neurand.values())) + 4 * int(not f.hs[a]), r2(f.lw[a])] + z)
            for bit, drin in ((16, kl), (32, kr), (64, f.tunnel), (128, f.fest), (4096, f.glas)):
                if drin[a] and drin[b]: O.k(*m)["decke"][-1][0] += bit + (kopf(kl, a, b) if bit == 16 else 4 * kopf(kr, a, b) if bit == 32 else 0)
        # --- Markierung
        def strich(ii, u, breite, art=0):
            if len(ii) < 2: return
            p = f.pt(ii, u)
            zu = in_fremd(p, f.hoehe[ii], 0.8) | f.innen[ii]
            for a, b in laeufe(~zu):
                if b <= a: continue
                m = p[(a + b) // 2]
                O.k(*m)["linie"].append([breite, int(f.br[ii[a]])] + [w for t in range(a, b + 1) for w in (r2(p[t][0]), r2(p[t][1]), r2(f.y[ii[t]]))])
        def durch(maske, u, breite):
            for a, b in laeufe(maske & ~f.innen):
                for c in range(a, b, 40):                       # Stücke zu 40 m, damit jede Kachel ihre eigenen hat
                    e = min(c + 40, b)
                    ii = np.unique(np.r_[np.arange(c, e, 4), e])
                    strich(ii, u[ii], breite)
        def takt(maske, u, breite, an, periode):
            for c in range(0, n + 1, periode):
                ii = np.arange(c, min(c + an, n) + 1, 2)
                if len(ii) > 1 and maske[ii].all(): strich(ii, u[ii], breite)
        breit = f.haupt
        bl = 0.30 if breit else 0.15
        nahe = np.zeros(n + 1, bool)
        durch(~f.lweg, f.Lt - bl / 2, bl)
        durch(~f.rweg, f.Rt + bl / 2, bl)
        blockm = np.zeros(n + 1, bool); blocku = np.zeros(n + 1)
        for a, b, u in f.block:
            blockm[a:b + 1] = True; blocku[a:b + 1] = u
        takt(blockm, blocku, 0.30, 6, 12)
        lw = f.lw
        for q in range(1, int(f.n.max())):
            u = f.Lt + lw * q
            da = (f.Rt > u + 2.4) & ~(blockm & (np.abs(blocku - u) < 1.8))
            takt(da, u, 0.15, 6, 18)
        # --- Sperrflächen
        for seite, keil, wo, _ in f.keile:
            if len(keil) < 4: continue
            ki = np.array([t[0] for t in keil]); k0 = np.array([t[1] for t in keil]); k1 = np.array([t[2] for t in keil])
            a, b = ki.min(), ki.max()
            fu = lambda q, w: np.interp(q, ki, w)
            for c in np.arange(a + 1.0, b - 0.5, 3.0):
                for h in (0, 1):
                    ecke = []
                    for ds in (0.0, 1.0):
                        s0 = c + ds
                        m0 = (fu(s0, k0) + fu(s0, k1)) / 2
                        w = abs(fu(s0, k1) - fu(s0, k0)) / 2
                        s1 = min(s0 + w * 1.1, b)
                        e = (fu(s1, k0) + seite * 0.28) if h == 0 else (fu(s1, k1) - seite * 0.28)
                        ecke += [(s0, m0), (s1, e)]
                    if abs(ecke[0][1] - ecke[1][1]) < 0.12: continue
                    pk = []
                    for s0, u in (ecke[0], ecke[1], ecke[3], ecke[2]):
                        j = int(np.clip(round(s0), 0, n)); q = f.P[j] + f.N[j] * u + f.T[j] * (s0 - j)
                        pk += [r2(q[0]), r2(q[1])]
                    O.k(pk[0], pk[1])["sperr"].append(pk + [r2(f.y[int(np.clip(round(c), 0, n))]), int(f.br[int(np.clip(round(c), 0, n))])])
        # --- Bankett
        for sd, p, h in ((-1, f.pl, f.PL), (1, f.pr, f.PR)):
            q = p + f.N * (sd * 1.5)
            frei = ~auf_decke(p + f.N * sd * 0.9, f.hoehe, 0.05) & ~f.br & ~in_fremd(q, f.hoehe, 0.2) & ~f.zu
            for a, b in laeufe(frei):
                ii = np.unique(np.r_[np.arange(a, b, 4), b])
                for c, e in zip(ii, ii[1:]):
                    if np.hypot(*(p[c] - p[e])) > 8: continue
                    O.k(*p[c])["bankett"].append([sd] + [r2(w) for t in (c, e) for w in (p[t][0], p[t][1], q[t][0], q[t][1], f.y[t], f.s[t])])
            # Am Sprung des Rands reicht die Decke noch einen Meter weiter, das Bankett auch
            up = ((p - f.P) * f.N).sum(1) * sd
            for c in np.nonzero(np.abs(np.diff(up)) > 1.2)[0]:
                t = c if up[c] > up[c + 1] else c + 1
                if not frei[t]: continue
                w = [f.P[e] + f.N[e] * sd * (up[t] + v) for e in (c, c + 1) for v in (0.0, 1.5)]
                O.k(*w[0])["bankett"].append([sd] + [r2(v) for h_, e in enumerate((c, c + 1)) for v in (*w[2 * h_], *w[2 * h_ + 1], f.y[t], f.s[e])])
    # --- Mittelstreifen und Schutzplanken
    hp = [f for f in F.values() if f.haupt or f.z.L > 1200]
    alle = np.vstack([f.pl for f in hp]); wer = np.concatenate([np.full(len(f.s), f.nr) for f in hp]); wo = np.concatenate([np.arange(len(f.s)) for f in hp])
    at = cKDTree(alle)
    summe = collections.Counter()
    # Stützen großer Tafeln und Brücken (tools/autobahn_stuetzen.json, aus den Schildern gerechnet) verlangen eine Planke davor
    fn = HIER + "/autobahn_stuetzen.json"; stuetzen = json.load(open(fn)) if os.path.exists(fn) else []
    schild = collections.defaultdict(list)
    kr_ = [(f.nr, sd, t) for f in F.values() for sd in (1, -1) for t in range(len(f.s))]
    kt = cKDTree(np.vstack([p for f in F.values() for p in (f.pr, f.pl)]))
    for x_, z_, *_ in stuetzen:
        for i_ in kt.query((x_, z_), k=12)[1]:
            nr_, sd_, t_ = kr_[i_]; f = F[nr_]; p_ = (f.pr if sd_ > 0 else f.pl)[t_]
            if 0.3 < (np.array((x_, z_)) - p_) @ f.N[t_] * sd_ < 9.0: schild[(nr_, sd_)].append(t_); break
        else: bericht["stuetze_ohne_rand"].append([x_, z_])
    def planke(typ, P, y, halt_a, halt_e, seite):
        """Linie an die Kacheln verteilen, in Stücken zu 48 m; an echten Enden die Absenkung"""
        l = len(P) - 1
        if l < 4: return
        summe[typ] += l
        for a in range(0, l, 48):
            b = min(a + 48, l)
            if l - b < 12: b = l
            ii = np.unique(np.r_[np.arange(a, b, 4), b])
            O.k(*P[(a + b) // 2])["planke"].append([typ, seite, int(a == 0 and halt_a), int(b == l and halt_e), a] + [w for t in ii for w in (r2(P[t][0]), r2(P[t][1]), r2(y[t]))])
            if b == l: break
    for f in F.values():
        i = np.arange(len(f.s)); n = len(i) - 1
        # links: Gegenfahrbahn
        gegen = np.full(n + 1, -1); spalt = np.full(n + 1, 99.0); gi = np.zeros(n + 1, int)
        if f in hp:
            d, q = at.query(f.pl, k=60, distance_upper_bound=16.0)
            for t in i:
                for dd, qq in zip(d[t], q[t]):
                    if not np.isfinite(dd): break
                    g = F[int(wer[qq])]
                    if g is f: continue
                    if g.T[wo[qq]] @ f.T[t] < -0.8 and (g.pl[wo[qq]] - f.pl[t]) @ -f.N[t] > 0 and abs(g.hoehe[wo[qq]] - f.hoehe[t]) < 2.5:
                        gegen[t], spalt[t], gi[t] = g.nr, dd, wo[qq]; break
        f.spalt = spalt
        f.zwei = np.zeros(n + 1, bool)
        bericht["mittelstreifen"].append([f.nr, round(float(np.median(spalt[spalt < 90])), 1) if (spalt < 90).any() else None, int((spalt < 90).sum()), n])
        ost = f.auto and f.P[:, 0].mean() > 1200 and f.P[:, 1].mean() < -9000        # A 4 östlich Dresden-Nord und A 13: zwei Linien, Grün dazwischen
        mst = spalt < 7.5
        mst = schliessen(mst, 12, 10)
        # Eine Linie oder zwei entscheidet die Breite auf 400 m, nicht die der ganzen Strecke
        breite_ = median_filter(np.where(spalt < 90, spalt, 7.5)[::4], 101, mode="nearest").repeat(4)[:n + 1]
        zw = schliessen(breite_ > (3.3 if ost else 5.0), 160, 160)
        for a, b in [(a + c, a + e) for a, b in laeufe(mst) for zz in (True, False) for c, e in laeufe(zw[a:b + 1] == zz)]:
            ii = np.arange(a, b + 1)
            zwei = bool(zw[a])
            f.zwei[ii] = zwei
            if zwei:
                P = f.pl[ii] - f.N[ii] * 0.5
                y = f.hl[ii]
                m = ~an_gelaender(P, y, 1.8) & ~auf_decke(P, y, 0.1) & ~f.tunnel[ii]
                for c, e in laeufe(schliessen(m, 3, 8)): planke("ESP", P[c:e + 1], y[c:e + 1], c > 0 or True, True, -1)
            elif f.nr < np.bincount(gegen[ii][gegen[ii] >= 0]).argmax():
                g = np.array([F[int(w)].pl[k] if w >= 0 else f.pl[t] - f.N[t] * 2 for w, k, t in zip(gegen[ii], gi[ii], ii)])
                P = gaussian_filter1d((f.pl[ii] + g) / 2, 4.0, axis=0, mode="nearest")
                y = f.hl[ii]
                m = ~an_gelaender(P, y, 2.6) & ~auf_decke(P, y, 0.1) & ~f.tunnel[ii]
                for c, e in laeufe(schliessen(m, 3, 8)): planke("DDSP", P[c:e + 1], y[c:e + 1], True, True, 0)
            # Grün im Mittelstreifen
            for t in ii[::2]:
                if zwei and f.nr < gegen[t] and not f.br[t] and spalt[t] > 3.3:
                    q = (f.pl[t] + F[int(gegen[t])].pl[gi[t]]) / 2
                    if not f.br[t] and platten[0].query(q)[0] > 8.0 and not len(bautree.query(Point(q), predicate="dwithin", distance=8.0)) and not auf_decke(q[None], f.hoehe[t:t + 1], 0.8)[0]: O.k(*q)["busch"].append([r2(q[0]), r2(q[1]), r2(f.hl[t])])
        # außen: nur wo RPS eine Schutzeinrichtung verlangt
        f.aussen = {}
        for sd in (1, -1):
            p, hk = (f.pr, f.hr) if sd > 0 else (f.pl, f.hl)
            P = p + f.N * sd * 0.5
            tief = np.full(n + 1, -99.0)
            for o in (5.0, 7.0, 9.0, 12.0):
                q = p + f.N * sd * o
                tief = np.maximum(tief, hk - np.nan_to_num(H(q[:, 0], q[:, 1]), nan=99.0))
            soll = (tief > 3.0) | f.br
            grund = dict(damm=int((tief > 3).sum()))
            # Überführungen: Pfeiler und Widerlager neben der Fahrbahn
            for l, by, _ in bruecke:
                if l.distance(Point(f.P[n // 2])) > n + 50: continue
                d = shapely.distance(shapely.points(f.P[::10]), l)
                t = int(d.argmin()) * 10
                if d.min() < 8 and by > f.hoehe[t] + 3.8: soll[max(t - 60, 0):t + 25] = True
            for _, b in waende:
                d = shapely.distance(shapely.points(P[::5]), LineString(b["pts"])); 
                for t in np.nonzero(d < 9)[0]: soll[max(t * 5 - 25, 0):t * 5 + 15] = True
            if not f.haupt and sd < 0: soll &= (tief > 3.0) | f.br
            for t in schild[(f.nr, sd)]: soll[max(t - 25, 0):t + 8] = True
            soll = schliessen(soll, 90, 20)
            for a, b in laeufe(soll): soll[max(a - 45, 0):b + 25] = True
            # Auf Brücken steht die Planke vor dem Geländer, sie rückt dafür bis an den Seitenstreifen heran
            brn = maximum_filter1d(f.br.astype(np.uint8), 25) > 0
            vorn = brn & an_gelaender(p + f.N * sd * 0.4, hk, 2.4)
            ab_ = np.full(n + 1, 0.5)
            for t in np.nonzero(vorn)[0]:
                g_ = gel[gb.query_ball_point(p[t], 3.2)]
                r_ = g_[:, :2] - p[t]; quer = r_ @ f.N[t] * sd
                ok = (np.abs(g_[:, 2] - hk[t]) < 2.5) & (np.abs(r_ @ f.T[t]) < 1.6) & (quer > -1.2)
                if ok.any(): ab_[t] = min(0.5, float(quer[ok].min()) - 0.42)
            # höchstens bis 0,4 m vor den Fahrstreifen, links ist der Randstreifen schmal
            platz = ((p - f.P) * f.N).sum(1) * sd - (f.Rt if sd > 0 else -f.Lt)
            ab_ = np.maximum(gaussian_filter1d(-maximum_filter1d(-np.clip(ab_, -0.8, 0.5), 13), 4.0, mode="nearest"), np.minimum(0.4 - platz, 0.5))
            if sd < 0: soll &= ~mst | vorn
            frei = ~auf_decke(P + f.N * sd * 0.1, hk, 0.3) & ~in_fremd(P, hk, 1.0) & ~f.zu & ~f.tunnel
            P = p + f.N * sd * ab_[:, None]
            an = an_gelaender(P, hk, 1.6) & ~brn
            spr = np.nonzero(np.hypot(*np.diff(P, axis=0).T) > 1.3)[0]
            frei &= ~an
            for c in spr: frei[max(c - 1, 0):c + 3] = False
            # Ein Holm knickt nicht: Wo die Karte die Achse bricht (Rampenende an einer Kreuzung), bleibt er weg
            Pg = gaussian_filter1d(P, 2.0, axis=0, mode="nearest"); r_ = Pg[4:] - Pg[:-4]; r_ /= np.maximum(np.hypot(*r_.T), 1e-6)[:, None]
            kn = np.zeros(n + 1, bool)
            if n > 12: kn[4:-4] = np.arccos(np.clip((r_[4:] * r_[:-4]).sum(1), -1, 1)) > math.radians(11)
            frei &= maximum_filter1d(kn.astype(np.uint8), 7) == 0
            f.aussen[sd] = [soll & frei, frei, P, hk, an]
    # --- Trenninselspitzen. Beginnt dahinter innerhalb von 60 m eine Planke, steht ein Anpralldämpfer und beide Seiten schließen an ihn an.
    #     Beginnt sie erst später, taucht sie mit Absenkung auf; ohne Gefahrstelle bleibt die Insel frei überfahrbar
    kopf_an = set()
    for f in F.values():
        for wo_, (ende, idx, gi_) in getattr(f, "nase", {}).items():
            q = f.zweig[wo_]; g = F[q["g"]]
            if wo_ != "aus" or not g.haupt: continue
            sf, sg = (-1, 1) if q["seite"] > 0 else (1, -1)
            fi = idx[min(ende + 9, len(idx) - 1):min(ende + 60, len(idx))]; gg = np.arange(gi_ + 9, min(gi_ + 60, len(g.s)))
            fs, gs = f.aussen[sf], g.aussen[sg]
            nah_ = bool(fs[0][fi].any() or gs[0][gg].any())
            spaeter = bool(fs[0][idx[min(ende + 60, len(idx) - 1):min(ende + 150, len(idx))]].any() or gs[0][gi_ + 60:gi_ + 150].any())
            platz_ = len(fi) > 20 and fs[1][fi[:20]].all() and gs[1][gg[:20]].all()
            if nah_ and platz_:
                form = "daempfer"
                fs[0][fi[:40]] |= fs[1][fi[:40]]; gs[0][gg[:40]] |= gs[1][gg[:40]]
                kopf_an |= {(f.nr, sf, int(fi[0])), (g.nr, sg, int(gg[0]))}
                e = min(ende + 3, len(idx) - 1); ge = min(gi_ + 3, len(g.s) - 1)
                m = ((f.pl if sf < 0 else f.pr)[idx[e]] + (g.pr if sg > 0 else g.pl)[ge]) / 2
                O.k(*m)["daempfer"].append([r2(m[0]), r2(m[1]), r2(f.hoehe[idx[e]]), r3(math.atan2(-g.T[gi_][0], -g.T[gi_][1]))])
            else: form = "abgesenkt" if nah_ or spaeter else "frei"
            bericht["nase_form"].append([form, *np.round(f.P[idx[ende]]).tolist()])
    for f in F.values():
        for sd, (soll, frei, P, hk, an) in f.aussen.items():
            soll = schliessen(soll & frei, 1, 24)
            if sd > 0: f.rplanke = soll
            else: f.lplanke = soll
            for a, b in laeufe(soll):
                planke("ESP", P[a:b + 1], hk[a:b + 1], not an[max(a - 4, 0):a + 1].any() and not f.tunnel[max(a - 4, 0):a + 1].any() and (f.nr, sd, a) not in kopf_an,
                       not an[b:b + 5].any() and not f.tunnel[b:b + 5].any(), sd)
    # Wie viele der großen Schilderstützen hinter einer Planke stehen
    pl_ = np.array([p[5 + 3 * i:7 + 3 * i] for o in O.t.values() for p in o["planke"] for i in range((len(p) - 5) // 3)])
    if len(stuetzen):
        q = np.array([s_[:2] for s_ in stuetzen]); pd, rd = cKDTree(pl_).query(q)[0], kt.query(q)[0]
        bericht["stuetzen"] = [[*s_[:3], round(float(a), 1), round(float(b), 1), int(a < b + 0.7)] for s_, a, b in zip(stuetzen, pd, rd)]
    # --- Leitpfosten, Notrufsäulen
    for f in F.values():
        n = len(f.s) - 1
        yaw = np.arctan2(-f.T[:, 0], -f.T[:, 1])
        kr = np.abs(np.gradient(np.unwrap(yaw))); kr = gaussian_filter1d(kr, 10)
        sos = list(range(700, n - 300, 2000)) if f.auto and f.haupt and f.z.L > 2500 else []
        for sd, p, h, pl in ((1, f.pr, f.hr, f.rplanke), (-1, f.pl, f.hl, f.lplanke | (f.spalt < 7.5))):
            t = 25.0
            while t < n:
                a = int(t)
                q = p[a] + f.N[a] * sd * (0.5 if not pl[a] else 0.62)
                if not f.br[a] and not auf_decke(q[None], f.hoehe[a:a + 1], 0.2)[0] and not in_fremd(q[None], f.hoehe[a:a + 1], 1.0)[0] and not f.zu[a]:
                    pf = 0
                    if sos and sd > 0:
                        nn = min(sos, key=lambda v: abs(v - a)); pf = 1 if nn > a else 2           # Pfeil zur nächsten Notrufsäule
                    if sd > 0 or not (f.spalt[a] < 7.5):
                        gelb = int(any(sd == sz and -70 < a - i0 < 90 for i0, _, _, sz, _ in f.zuw))
                        O.k(*q)["pfosten"].append([r2(q[0]), r2(q[1]), r2(h[a]), r3(yaw[a]), sd, int(pl[a]), pf, gelb])
                    else:
                        # Rückstrahler auf der Mittelplanke: bei einer Doppelplanke in der Mitte, sonst auf der eigenen
                        w = 0.5 if f.zwei[a] else f.spalt[a] / 2 - 0.42
                        q = p[a] - f.N[a] * w
                        O.k(*q)["refl"].append([r2(q[0]), r2(q[1]), r2(h[a]), r3(yaw[a])])
                rad = 1.0 / max(kr[a], 1e-5)
                t += 50.0 if rad > 900 else (33.0 if rad > 400 else (25.0 if rad > 150 else 15.0))
        for a in sos:
            while a < n - 50 and (f.br[a] or auf_decke((f.pr[a] + f.N[a] * 2.0)[None], f.hoehe[a:a + 1], 0.3)[0]): a += 10
            q = f.pr[a] + f.N[a] * 1.9
            O.k(*q)["notruf"].append([r2(q[0]), r2(q[1]), r2(f.hr[a]), r3(yaw[a])])
    # --- Bäume im Seitenraum: Der Laserscan kennt auch Büsche und Schilder als Bäume, näher als 7 m steht an der Autobahn keiner
    for k in ka:
        b = [q for q in stadt[k].get("trees", [])]
        if not b: continue
        q = shapely.points(np.array([[v[0], v[1]] for v in b], float))
        a, c = ftree.query(q, predicate="dwithin", distance=7.0)
        w = {int(i) for i, j in zip(a, c) if abs(fh[j] - b[i][2]) < 7.0}
        a, c = bautree.query(q, predicate="dwithin", distance=8.0)
        w_ = {int(i) for i, j in zip(a, c) if b[i][2] < bauy[j] + 3.0 and b[i][2] + b[i][3] > bauy[j] - 1.0}        # tief im Tal unter der Platte darf er bleiben
        summe["bäume an brücken weg"] += len(w_ - w); w |= w_
        for f in F.values():                       # auf dem Damm, der an der EBENE entfällt
            if f.fest.any(): w |= {i for i, v in enumerate(b) if np.hypot(*(f.P[f.fest] - v[:2]).T).min() < 12.0}
        O.t[k]["baeume"] = [[b[i][0], b[i][1]] for i in sorted(w)]
        summe["bäume weg"] += len(w)
    # --- Lärmschutzwände
    for k, b in waende:
        l = LineString([(p[0], p[1]) for p in b["pts"]])
        best = min((l.distance(shapely.points(f.P[t])), f.nr, t) for f in F.values() for t in range(0, len(f.s), 25))
        if best[0] > 30: continue
        f = F[best[1]]
        d = np.array([l.project(Point(*f.P[max(best[2] - 1, 0)]))])
        n = max(int(round(l.length / 4.0)), 1)
        q = np.array([l.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, n + 1)])
        _, ii = cKDTree(f.P).query(q)
        seite = float(np.sign(np.median(((q - f.P[ii]) * f.N[ii]).sum(1))))
        O.k(*q[len(q) // 2])["wand"].append([float(b["h"]), int(seite), *[r2(v) for v in b["pts"][0][:2]]] + [w for p in q for w in (r2(p[0]), r2(p[1]))])
        summe["wand"] += l.length
    # --- Wege und Netzkanten auf die neue Lage
    wege = collections.defaultdict(dict)
    for f in F.values():
        z = f.z
        for a, b, j in z.von:
            s = st[j]
            t0, t1 = a / z.L * (len(f.s) - 1), b / z.L * (len(f.s) - 1)
            m = int((t0 + t1) / 2)
            R0, L0 = (float(np.median(f.R[int(t0) + 1:max(int(t1), int(t0) + 2)])), float(np.median(f.L[int(t0) + 1:max(int(t1), int(t0) + 2)])))
            lw = float(f.lw[m]); nl = int(f.n[m])
            wege[s["k"]][s["i"]] = (f, t0, t1, lw, nl, L0, R0)
    def neue_punkte(f, t0, t1):
        a, b = int(math.ceil(t0 + 1.0)), int(math.floor(t1 - 1.0))
        ii = [t0] + list(range(a, b, 6)) + [t1]
        if len(ii) < 2: ii = [t0, t1]
        x = np.arange(len(f.s)); mu = np.zeros(len(f.s)) if f.haupt else (f.Lt + f.Rt) / 2
        q = f.P + f.N * mu[:, None]
        q = np.c_[q, f.c + f.q * mu]
        p = np.c_[[np.interp(ii, x, q[:, c]) for c in range(3)]].T
        # entbehrliche Punkte weg, 3 cm genau
        l = shapely.simplify(LineString(p), 0.03)
        return [[r2(v) for v in c] for c in l.coords]
    for k, w in wege.items():
        c = stadt[k]
        o = O.t[k]
        kanten = collections.defaultdict(list)
        for ei, e in enumerate(c["graph"]["edges"]):
            if e["cls"] in A.KL and int(e["oneway"]) == 1: kanten[e["wid"]].append(ei)
        for i, (f, t0, t1, lw, nl, L0, R0) in w.items():
            r = c["roads"][i]
            ml = float(np.median(f.ml[int(t0):int(t1) + 1])); mr = float(np.median(f.mr[int(t0):int(t1) + 1]))
            if not f.haupt: L0, R0 = -lw * nl / 2, lw * nl / 2
            br = R0 - L0 + ml + mr
            werte = [r2(br), r2(L0 - ml + br / 2), r2(br / 2 - R0 - mr), r2(ml), r2(lw), r2(mr)]
            o["wege"].append([i, int(r["id"])] + werte + [neue_punkte(f, t0, t1)])
            for ei in kanten.get(r["id"], []):
                e = c["graph"]["edges"][ei]
                q = np.array([e["pts"][0][:2], e["pts"][-1][:2]], float)
                roh = np.array(r["pts"], float)[:, :2]
                dd = [np.hypot(*(roh - v).T) for v in q]
                if dd[0].min() > 0.3 or dd[1].min() > 0.3: continue
                sr = np.r_[0, np.cumsum(np.hypot(*np.diff(roh, axis=0).T))]
                ga, gb_ = sr[dd[0].argmin()] / sr[-1], sr[dd[1].argmin()] / sr[-1]
                o["kanten"].append([ei, int(r["id"])] + werte + [neue_punkte(f, t0 + ga * (t1 - t0), t0 + gb_ * (t1 - t0))])
    def gleich(t):
        """fremde Straße auf derselben Höhe wie die Decke, nicht darunter hindurch"""
        i = ftree.query(fremd[t])
        return len(i) == 0 or np.abs(fh[i] - fy[t]).min() < 2.5
    # --- Bodenmaske: Asphalt unter der Decke, Rasen, wo die Karte Asphalt neben ihr hatte
    for i in {int(i) for f in F.values() for i in f.wid} & set(PLATTE):
        for k in PLATTE[i]: O.t[k].setdefault("platten", []).append(i)
    for eb in ECKIG: O.t[eb["k"]].setdefault("fort", []).extend(eb["fort"])
    for k, *g in bericht["gel_weg"]: O.t[k].setdefault("gel_weg", []).append([r2(v) for v in g[:5]])
    for eb in EBENE:
        for k in ka:
            if any(b.get("id") == eb["fort"] for b in stadt[k].get("bridge_meshes", [])): O.t[k].setdefault("fort", []).append(eb["fort"])
    # --- Mauern an der Fahrbahn sind Stützwände aus Beton, lange Zäune neben ihr Wildschutzzaun
    for k in ka:
        for b in stadt[k].get("barriers", []):
            if len(b["pts"]) < 2 or b.get("mat") == "glass": continue
            l = LineString([p[:2] for p in b["pts"]])
            q = shapely.points(np.array([l.interpolate(t).coords[0] for t in np.arange(0, l.length + 1, 5.0)]))
            nah = np.zeros(len(q), bool); nah[ftree.query(q, predicate="dwithin", distance=14.0 if b["kind"] == "wall" else 45.0)[0]] = True
            if b["kind"] == "wall" and nah.mean() > 0.4: O.t[k].setdefault("beton", []).append([b["pts"][0][0], b["pts"][0][1]])
            elif b["kind"] == "fence" and l.length > 120 and nah.sum() * 5 > 100: O.t[k].setdefault("wild", []).append([b["pts"][0][0], b["pts"][0][1]])
            else: continue
            summe["mauer beton" if b["kind"] == "wall" else "wildzaun"] += 1
    # --- Zäune und Mauern der Karte, die durch die Decke liefen: das Stück auf ihr entfällt
    alle_d = [f for f in F.values()]
    for k in ka:
        cx, cz = mitte(k)
        fl = [shapely.Polygon([f.pl[a], f.pr[a], f.pr[b], f.pl[b]]).buffer(0.35) for f in alle_d for a in range(0, len(f.s) - 1, 5) for b in (min(a + 5, len(f.s) - 1),)
              if abs(f.P[a][0] - cx) < 1010 and abs(f.P[a][1] - cz) < 1010 and not f.br[a] and not f.tunnel[a]]
        if not fl: continue
        fl = shapely.union_all([p if p.is_valid else p.buffer(0) for p in fl]); shapely.prepare(fl)
        for b in stadt[k].get("barriers", []):
            if len(b["pts"]) < 2: continue
            l = LineString([p[:2] for p in b["pts"]])
            if not fl.intersects(l) or l.intersection(fl).length < 0.3: continue
            rest = l.difference(fl)
            teile_ = [list(map(lambda c_: [r2(c_[0]), r2(c_[1])], g.coords)) for g in getattr(rest, "geoms", [rest]) if g.length > 1.5]
            O.t[k].setdefault("zaun", []).append([b["pts"][0][0], b["pts"][0][1], teile_]); bericht["zaun"].append([k, b["kind"], round(l.length), round(l.length - rest.length), *np.round(b["pts"][0][:2]).tolist()])
    quads = np.array([q for o in O.t.values() for q in o["decke"]], float)
    # Am Anfang einer Rampe ist die Decke breiter als ihr Rand (Sprungzeile): Leitpfosten, die dort auf ihr stünden, entfallen
    qt = STRtree(shapely.convex_hull(shapely.multipoints(np.stack([quads[:, 2:4], quads[:, 4:6], quads[:, 12:14], quads[:, 14:16]], 1))))
    for o in O.t.values():
        if not o.get("pfosten"): continue
        i, j = qt.query(shapely.points(np.array([p_[:2] for p_ in o["pfosten"]], float)), predicate="dwithin", distance=0.15)
        auf = {int(a) for a, b in zip(i, j) if abs(quads[b, 10] - o["pfosten"][a][2]) < 2}
        summe["leitpfosten auf der decke weg"] += len(auf)
        o["pfosten"] = [p_ for a, p_ in enumerate(o["pfosten"]) if a not in auf]
    for k in ka:
        cx, cz = mitte(k)
        tr = rasterio.transform.from_origin(cx - 1000, -(cz - 1000), 1, 1)
        kb = box(cx - 1005, cz - 1005, cx + 1005, cz + 1005)
        sp = lambda g: shapely.transform(g, lambda c: np.c_[c[:, 0], -c[:, 1]])
        ras = lambda gs: rasterio.features.rasterize([(sp(g), 1) for g in gs if not g.is_empty] or [(sp(Point(9e6, 9e6)), 1)], (2000, 2000), transform=tr, dtype=np.uint8).astype(bool)
        neu = [flaeche[t] for t in ftree.query(kb)]
        neub = []; neub_f = {}
        for f in F.values():
            hm = np.nan_to_num(H(f.P[:, 0], f.P[:, 1]), nan=-99.0)
            m = np.where(f.br, (hm > f.hoehe - 0.5) & (hm < f.hoehe + 1.5), hm > f.hoehe - 1.2) & (minimum_filter1d(f.zu.astype(np.uint8), 11) == 0) & ~f.tunnel & (np.abs(f.P[:, 0] - cx) < 1030) & (np.abs(f.P[:, 1] - cz) < 1030)
            i = np.nonzero(m[:-1] & m[1:])[0]
            if len(i): neub_f[f.nr] = i
            if len(i): neub += list(shapely.convex_hull(shapely.multipoints(np.stack([f.pl[i], f.pr[i], f.pr[i + 1], f.pl[i + 1]], 1))))
        if not neub: continue
        A1 = ras(neub)
        alt = [LineString([(p[0], p[1]) for p in r["pts"]]).buffer(float(r["width"]) / 2 + 0.9) for r in stadt[k]["roads"] if r["cls"] in A.KL and int(r["oneway"]) == 1 and not r["bridge"]]
        and_ = [fremd[t].buffer(0.6) for t in baum.query(kb) if not fbr[t] and gleich(t)]
        fr = ras(and_)
        # Rastplatzwege schließen am Ende der Rampe an: dort bleibt ihr Asphalt liegen
        dienst = ras([fremd[t].buffer(2.4) for t in baum.query(kb) if fserv[t] and not fbr[t] and gleich(t)])
        gras = ras(alt) & ~A1 & ~fr & ~dienst
        rand_ = ras([shapely.union_all(neub).buffer(16.0)]) & ~A1 & ~fr
        senk = A1                              # auch wo eine Stadtstraße an die Rampe stößt: Oben liegt überall die Decke
        # Rasen dicht neben der Decke liegt unter dem Bankett mit tiefer, sonst sticht das Geländenetz durch ihren Rand
        saum = binary_dilation(A1, np.ones((3, 3), bool)) & ~A1 & ~fr & ~dienst
        bild = np.zeros((2000, 2000), np.uint8)
        bild[rand_] = 1; bild[gras] = 2; bild[senk] = 4; bild[saum] = 5
        O.t[k]["hoehen"], innen = raster(k, F, neub_f, A1, cx, cz, quads)
        bild[innen] = 4
        lst = []
        for zeile in np.nonzero(bild.any(1))[0]:
            v = bild[zeile]
            g = np.r_[0, np.nonzero(np.diff(v))[0] + 1, 2000]
            for a, b in zip(g, g[1:]):
                if v[a]: lst += [int(zeile), int(a), int(b), int(v[a])]
        roh = np.array(lst, "<i2").tobytes()
        co = zlib.compressobj(9, zlib.DEFLATED, 15)
        O.t[k]["boden"] = [len(roh), base64.b64encode(co.compress(roh) + co.flush()).decode()]
    hindernisse(O, stadt, bericht)
    os.makedirs(ZIEL, exist_ok=True)
    for f in os.listdir(ZIEL):
        if re.fullmatch(r"\d+_\d+\.json", f): os.remove(ZIEL + f)          # schilder.json im selben Ordner gehört tools/autobahn_schilder.py
    gr = 0
    for k, o in sorted(O.t.items()):
        if not os.path.exists(A.DATEN + k): continue
        json.dump({"v": 1, **{a: b for a, b in o.items()}}, open(ZIEL + k + ".json", "w"), separators=(",", ":"))
        gr += os.path.getsize(ZIEL + k + ".json")
    bericht["summe"] = dict(summe)
    json.dump(bericht, open(sys.argv[1] if len(sys.argv) > 1 else "/dev/null", "w"), default=float)
    print("Kacheln", len(O.t), "MB", round(gr / 1e6, 1), dict(summe), "Rampen", len(bericht["rampen"]), {a: len(b) for a, b in bericht.items() if isinstance(b, list)})
    return F


if __name__ == "__main__":
    main()
