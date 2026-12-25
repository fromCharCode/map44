#!/usr/bin/env python3
"""Boden rings um die Nossener Brücke und an den Flanken des Bahndamms: Böschungen mit Gebüsch statt Pflaster und nackter Erde.

OpenStreetMap führt die ganze Umgebung der Brücke seit dem Beginn des Ersatzneubaus als Baufläche. Der Kartenbau hat daraus
in der Bodenmaske einen Platz gemacht, das Spiel zeichnete Großpflaster auf Böschungen und unter Bäumen. Im Luftbild sind es
bewachsene Böschungen, unter der Brücke Schotter, östlich der Rampe liegt die gesperrte Nordfahrbahn mit Gehweg.
Der Bahndamm an der Weißeritz trägt laut Luftbild Gras und Sträucher, die Kartendaten lassen seine Flanken offen.
Ausgabe godot/assets/bruecken/boden.json, gelesen von scripts/bridge_ground.gd, je Kachel:
  "zeilen"  [z, x0, x1, Art, ...] Läufe in halben Metern ab der Kachelecke, x1 ausschließlich.
            Art 0 Böschung, 1 Fahrbahn, 2 Gehweg, 3 Schotter unter der Brücke, 4 Böschung ohne Eingriff in die Bodenmaske
  "busch"   [x, z, ...] Standorte für Sträucher
Aufruf: python3 tools/bauflaeche.py <Kachelordner der Kartendaten> <Ordner mit nos.jpg und damm.jpg> [Vorschau]
  nos.jpg   Luftbild 409480,5654700,409980,5655200 mit 1000 x 1000 Punkten
  damm.jpg  Luftbild 407950,5657050,408350,5657350 mit 800 x 600 Punkten
Luftbild: GeoSN, dl-de/by-2-0. Braucht numpy, scipy und Pillow."""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

HIER = os.path.dirname(os.path.abspath(__file__))
X0, Z0, N = -3000, 200, 4000                       # Kachelecke, Bildpunkte zu 0,5 m
# gesperrte Nordfahrbahn zwischen Rampe und Kreuzung, danach der Gehweg an ihrer Außenseite (aus dem Luftbild)
FAHRBAHN = [(-1113.3, 1409.7), (-1090.0, 1436.0), (-1070.0, 1456.5), (-1057.0, 1467.5), (-1051.0, 1461.5), (-1064.3, 1451.0), (-1084.3, 1430.5), (-1107.6, 1404.2)]
GEHWEG = [(-1107.6, 1404.2), (-1084.3, 1430.5), (-1064.3, 1451.0), (-1051.0, 1461.5), (-1048.2, 1458.6), (-1061.9, 1448.6), (-1081.9, 1428.1), (-1105.2, 1401.8)]
KREUZUNG = [(-1057.0, 1467.5), (-1048.2, 1457.5), (-1030.0, 1440.0), (-1000.0, 1440.0), (-1000.0, 1520.0), (-1057.0, 1520.0)]
STREIFEN = [(-1131.0, 1385.0), (-1110.5, 1412.0), (-1115.0, 1417.0), (-1136.0, 1390.0)]          # Mittelstreifen am Rampenende, bisher ohne Belag
MODELLE = [("nossener", (0.8355, 0.5494)), ("nossener_zwickauer", (0.594, 0.804))]        # Datei, Brückenachse
FREI = 2.2                                         # ab dieser lichten Höhe gilt der Boden als überdacht


def flaeche(pts):
    im = Image.new("1", (N, N))
    ImageDraw.Draw(im).polygon([((x - X0) * 2, (z - Z0) * 2) for x, z in pts], fill=1)
    return np.array(im)


def umriss(name, ax):
    """Deckfläche aus den Geländerfeldern des Modells: [Eckpunkte, mittlere Höhe] je Feld"""
    d = json.load(open(os.path.join(HIER, "../godot/assets/models/bruecken", name + ".json")))
    seiten = {}
    for s, u0, v0, y0, u1, v1, y1 in d["feld"]:
        seiten.setdefault(s, []).append((u0, s * v0, y0))
    u = np.arange(min(p[0] for p in seiten[1]), max(p[0] for p in seiten[1]) + 0.1, 3.0)
    r = {}
    for s, p in seiten.items():
        p.sort()
        r[s] = (np.interp(u, [q[0] for q in p], [q[1] for q in p]), np.interp(u, [q[0] for q in p], [q[2] for q in p]))
    welt = lambda uu, vv: (d["x"] + ax[0] * uu - ax[1] * vv, d["z"] + ax[1] * uu + ax[0] * vv)
    return [([welt(u[i], r[-1][0][i]), welt(u[i + 1], r[-1][0][i + 1]), welt(u[i + 1], r[1][0][i + 1]), welt(u[i], r[1][0][i])], r[1][1][i]) for i in range(len(u) - 1)]


def laeufe(art):
    ys, _ = np.nonzero(art >= 0)
    zeilen = []
    for z in range(ys.min(), ys.max() + 1):
        r = art[z]
        c = np.flatnonzero(np.diff(np.concatenate([[-1], r, [-1]])))
        for a, b in zip(c[:-1], c[1:]):
            if r[a] >= 0:
                zeilen += [z, int(a), int(b), int(r[a])]
    return zeilen


def straeucher(frei, h, z0, luft, x1, z1, baum, hang, eben, weit):
    """Standorte an dunklen Stellen des Luftbilds (Ecke x1, z1, 0,5 m je Punkt): hang und eben sind die Helligkeitsgrenzen, weit der Abstand"""
    bild = nd.uniform_filter(np.array(Image.open(luft).convert("L")).astype(float), 5)
    g = np.hypot(*np.gradient(nd.uniform_filter(h, 3)))
    rnd = random.Random(1964)
    busch, raster = [], {}
    orte = [(x, z) for z, x in zip(*np.nonzero(frei))]
    rnd.shuffle(orte)
    for px, pz in orte:
        x, z = X0 + px / 2 + 0.25, z0 + pz / 2 + 0.25
        bx, bz = int((x - x1) * 2), int((z - z1) * 2)
        dunkel = bild[bz, bx] if 0 <= bx < bild.shape[1] and 0 <= bz < bild.shape[0] else 999
        if dunkel > (hang if g[pz // 2, px // 2] > 0.15 else eben):
            continue
        q = (int(x // weit), int(z // weit))
        if any(math.hypot(x - a, z - b) < weit for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in raster.get((q[0] + i, q[1] + j), [])):
            continue
        if any(abs(x - a) < 1.2 and abs(z - b) < 1.2 for a, b in baum):
            continue
        raster.setdefault(q, []).append((x, z))
        busch += [round(x, 1), round(z, 1)]
    return busch


def schau(art, z0, luft, x1, z1, busch, ziel):
    F = np.array([[150, 110, 60], [90, 90, 90], [190, 190, 190], [120, 120, 160], [150, 110, 60]], np.uint8)
    a = np.array(Image.open(luft).convert("RGB"))
    if x1 < X0:                                    # Bild reicht über die Kachel hinaus
        a = a[:, (X0 - x1) * 2:]
        x1 = X0
    s = art[(z1 - z0) * 2:(z1 - z0) * 2 + a.shape[0], (x1 - X0) * 2:(x1 - X0) * 2 + a.shape[1]]
    o = a.copy()
    o[s >= 0] = (a[s >= 0] * 0.45 + F[s[s >= 0]] * 0.55).astype(np.uint8)
    im = Image.fromarray(np.concatenate([a, o], 1))
    d = ImageDraw.Draw(im)
    for i in range(0, len(busch), 2):
        x, y = a.shape[1] + (busch[i] - x1) * 2, (busch[i + 1] - z1) * 2
        d.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill=(40, 200, 40))
    im.save(ziel, quality=85)


def nossener(ordner, luft, ziel):
    m = np.array(Image.open(os.path.join(ordner, "splat0.png")).convert("RGBA")) > 127
    blau = m[..., 2] & ~m[..., 0] & ~m[..., 1] & ~m[..., 3]
    # Lücken von Bäumen und schmalen Wegen schließen, dann das zusammenhängende Stück an der Brücke nehmen
    lab, _ = nd.label(nd.binary_dilation(blau, iterations=3))
    k = [lab[int((z - Z0) * 2), int((x - X0) * 2)] for x, z in [(-1300, 1175), (-1450, 1085), (-1100, 1400), (-1500, 1040), (-1340, 1160), (-1477, 1060)]]
    leer = ~m.any(axis=2)
    flur = blau & np.isin(lab, [v for v in k if v]) & ~flaeche(KREUZUNG)
    flur[:, int((-1046 - X0) * 2):] = False
    flur |= leer & flaeche(STREIFEN)
    h = np.fromfile(os.path.join(ordner, "terrain.f32"), "<f4").reshape(2000, 2000)
    hh = h.repeat(2, 0).repeat(2, 1)
    deck = np.zeros((N, N), bool)
    offen = np.zeros((N, N), bool)
    for name, ax in MODELLE:
        for ecken, y in umriss(name, ax):
            f = flaeche(ecken)
            deck |= f
            offen |= f & (hh < y - 1.4 - FREI)
    fahr, geh = flaeche(FAHRBAHN), flaeche(GEHWEG)
    art = np.full((N, N), -1, np.int8)
    art[flur] = 0
    art[flur & offen] = 3
    art[fahr & ~m[..., 0]] = 1
    art[geh & ~m[..., 0]] = 2
    frei = (art == 0) & ~nd.binary_dilation(deck, iterations=4) & ~nd.binary_dilation(m[..., 0] | m[..., 1] | fahr | geh, iterations=3)
    c = json.load(open(os.path.join(ordner, "city.json")))
    baum = [(t[0], t[1]) for t in c["trees"] if -1540 < t[0] < -1020 and 980 < t[1] < 1500]
    busch = straeucher(frei, h, Z0, luft, -1520, 1000, baum, 118, 92, 2.2)
    if ziel:
        schau(art, Z0, luft, -1520, 1000, busch, ziel + "_nossener.jpg")
    return {"zeilen": laeufe(art), "busch": busch}


def damm(ordner, luft, ziel):
    """Flanken des Bahndamms an der Weißeritz: nur die Klasse Rasen und Gebüsch, die Bodenmaske bleibt"""
    z0 = -1800
    h = np.fromfile(os.path.join(ordner, "terrain.f32"), "<f4").reshape(2000, 2000).copy()
    neu = json.load(open(os.path.join(HIER, "../godot/assets/bruecken/bahndamm.json")))
    for z, x, ys in neu["gelaende"]:
        for i, y in enumerate(ys):
            if 0 <= z - z0 < 2000 and 0 <= x + i - X0 < 2000:
                h[z - z0, x + i - X0] = y * 0.01
    m = np.array(Image.open(os.path.join(ordner, "splat0.png")).convert("RGBA")) > 127
    g = np.hypot(*np.gradient(nd.uniform_filter(h, 3)))
    steil = nd.binary_opening(g > 0.24, iterations=1).repeat(2, 0).repeat(2, 1)
    c = json.load(open(os.path.join(ordner, "city.json")))
    nass = np.zeros((N, N), bool)
    for w in c["water"]:
        im = Image.new("1", (N, N))
        ImageDraw.Draw(im).polygon([((p[0] - X0) * 2, (p[1] - z0) * 2) for p in w["rings"][0]], fill=1)
        nass |= np.array(im)
    feld = np.zeros((N, N), bool)
    feld[(-1090 - z0) * 2:(-860 - z0) * 2, :(-2660 - X0) * 2] = True
    loch = np.zeros((N, N), bool)                      # Durchlässe, muss zu rail_dam.gd passen
    for (ax, az), (bx, bz), hw in [((-2925.5, -1021.0), (-2929.2, -975.5), 8.3), ((-2855.1, -977.4), (-2866.5, -935.3), 7.8)]:
        L = math.hypot(ax - bx, az - bz)
        qx, qz = -(az - bz) / L * (hw + 0.8), (ax - bx) / L * (hw + 0.8)
        im = Image.new("1", (N, N))
        ImageDraw.Draw(im).polygon([((x - X0) * 2, (z - z0) * 2) for x, z in [(ax + qx, az + qz), (ax - qx, az - qz), (bx - qx, bz - qz), (bx + qx, bz + qz)]], fill=1)
        loch |= np.array(im)
    art = np.full((N, N), -1, np.int8)
    art[steil & feld & ~nass & ~loch & ~m[..., 0] & ~m[..., 3]] = 4
    haus = np.zeros((N, N), bool)
    for b in c["buildings"]:
        p = b["rings"][0]
        if -3000 < p[0][0] < -2640 and -1110 < p[0][1] < -840:
            im = Image.new("1", (N, N))
            ImageDraw.Draw(im).polygon([((q[0] - X0) * 2, (q[1] - z0) * 2) for q in p], fill=1)
            haus |= np.array(im)
    frei = (art == 4) & ~nd.binary_dilation(m[..., 0] | m[..., 1] | m[..., 3] | haus | loch, iterations=4) & ~nd.binary_dilation(nass, iterations=5)
    baum = [(t[0], t[1]) for t in c["trees"] if -3040 < t[0] < -2640 and -1110 < t[1] < -840]
    busch = straeucher(frei, h, z0, luft, -3050, -1150, baum, 112, 0, 3.2)
    if ziel:
        schau(art, z0, luft, -3050, -1150, busch, ziel + "_damm.jpg")
    return {"zeilen": laeufe(art), "busch": busch}


def main():
    wurzel, bilder = sys.argv[1:3]
    ziel = sys.argv[3] if len(sys.argv) > 3 else ""
    r = {"v": 1, "408_5654": nossener(os.path.join(wurzel, "408_5654"), os.path.join(bilder, "nos.jpg"), ziel),
         "408_5656": damm(os.path.join(wurzel, "408_5656"), os.path.join(bilder, "damm.jpg"), ziel)}
    for k in list(r)[1:]:
        print(k, len(r[k]["zeilen"]) // 4, "Läufe,", len(r[k]["busch"]) // 2, "Sträucher")
    json.dump(r, open(os.path.join(HIER, "../godot/assets/bruecken/boden.json"), "w"), separators=(",", ":"))


main()
