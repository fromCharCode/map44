"""Gerade Ränder für frei liegende Wege und Plätze als Abstandsrampe je Kachel.

Die Bodenmaske der Kartendaten (splat0) ist ohne Kantenglättung mit 0,5 m gerastert. An Wegen durch Wiesen und Parks bleiben
davon Wellen von 10 bis 20 cm, aus der Ferne Zacken. Weichzeichnen hilft nicht: Wege unter 2 m werden dabei schmaler oder
verschwinden. Hier wird die Kante zurückgewonnen: Umriss verfolgen, in gerade Stücke teilen (Douglas-Peucker), durch die
Punkte jedes Stücks eine Ausgleichsgerade legen, Ecken aus den Schnittpunkten. Abgelegt wird der Abstand zur Kante als
lineare Rampe (Kante 0,5, 1 m innen 1,0, 1 m außen 0). Eine Rampe übersteht die Abtastung im Shader ohne Wellen.
Neben Fahrbahnen und Gleisen bleibt die Maske, wie sie ist: Dort liegt der Bordstein als Geometrie.

assets/strasse/wege/<kachel>.json: "webp" = verlustfreies RGBA-Bild in Base64, 2000 x 2000, 1 m je Pixel, G Gehweg, B Platz,
A = 1 oder 2 von 255, wo die Pixel die Maske ersetzen (Terrain._path_edges), 1 nur an der Kante freier Wege. WebP sagt Rampen fast genau voraus und bleibt klein.
Dicht an der Fahrbahn wird nur umgebucht, denn dort hat das Spiel die Bordecken gerundet: "gehweg" (Platz wird Gehweg) und
"rasen" (Platz entfällt) und "voll" (Aussparung unter einem Straßenbaum schließen, nur mit MAP44_BAUMSCHEIBEN=1) sind Listen
aus Anfang und Länge (int32, mit deflate gepackt, Base64), "n" ihre ungepackten Längen.

Mit --luft wird vorher geklärt, was neben der Straße überhaupt Pflaster ist. Die Kartendaten füllen den Rest der
Straßenparzelle hinter dem Gehweg mit "Platz". Der Shader zeichnet dort Großpflaster oder Segmentbogen, in Wohnstraßen steht
aber ein durchgehender Gehweg bis zur Hauswand oder ein Grünstreifen. Je Teilfläche entscheidet der Bewuchsindex aus dem
Infrarot-Luftbild (GeoSN), Baumkronen zählen nicht mit: grün wird Rasen, sonst Gehweg. Große Restflächen an Rampen und
Bahnanlagen werden punktweise geteilt, ihr befestigter Teil bekommt Asphalt (Annahme). Flächen mit eigenem Belag aus OSM
und große Plätze abseits davon bleiben. Lücken bis 1,2 m zwischen Gehweg und Hauswand werden Gehweg (Annahme), Vorgärten bleiben, auch
flache mit Zaun oder Hecke (--gaerten: Ordner assets/stadtteile/gaerten, Linien aus tools/stadtteile/gaerten.py).
Mit --osm bekommt jedes Gehwegpixel den Belag, den OSM für die nächste Straßenseite nennt (sidewalk:left:surface).
Rasen, Asphalt und Gehwegbelag trägt das Werkzeug in assets/strasse/belag/<kachel>.json nach, es läuft also nach wegebelag.py.

Die von Hand vermessenen Flächen aus wegebelag.TERRASSE kommen als Platz hinzu, die Kartendaten kennen sie nicht.

Aufruf: python3 wegraender.py <Ordner tiles> <Zielordner> [--luft <Ordner>] [--osm <datei>[,<datei>]] [--gaerten <Ordner>] [<kachel> ...]
<Ordner> nimmt die abgerufenen Bewuchskarten auf (nd_<kachel>.png, 1 m je Pixel).
Overpass für --osm: way[highway][~"^sidewalk:(both|left|right):surface$"~"."]; out tags geom; Braucht numpy, Pillow und scipy.
"""
import base64
import glob
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

import wegebelag as wb

RAMPE = 2.0            # Meter von 0 bis 1
WEIT = 1.5             # bis zu diesem Abstand von der Kante wird die Maske ersetzt
FREI = 1.0             # so weit müssen Fahrbahn und Gleise entfernt sein (näher liegt der Gehwegstreifen aus curb_lines.gd)
GLATT = 2.6            # so weit bleibt das Gelände neben der Fahrbahn, wie es ist: Dort richtet es sich nach dem Bordstein
STUFEN = 63            # 63 Stufen: 3 cm je Stufe, nach der Filterung im Shader unter 1 cm Fehler
TOL = 0.30             # Abweichung der gerasterten von der geraden Kante in m
GRUEN = 132            # Bewuchsindex, ab dem ein Pixel bewachsen ist (Fahrbahnen: 95 % unter 119, Rasen: 75 % über 144)
SPALT = 1.2            # m, bis dahin gehört der Streifen zwischen Gehweg und Hauswand zum Gehweg
TIEF = 12.0            # m, so weit hinter dem Fahrbahnrand gilt der Belag der Straßenseite
SCHEIBEN = os.environ.get("MAP44_BAUMSCHEIBEN", "") != ""      # Aussparungen der Baumscheiben schließen (nur zusammen mit baumscheiben.gd)
RASEN, BEET, ASPHALT = 7, 12, 4      # Kennzahlen aus wegebelag.py
FEST = (5, 6, 9, 10)   # Pflaster, Platten und Beton
LISTEN = ("gehweg", "rasen", "voll")
WMS = "https://geodienste.sachsen.de/wms_geosn_dop-cir/guest?"
Image.MAX_IMAGE_PIXELS = None


def umrisse(f):
    """Umrisse der Fläche f > 0,5 als Punktfolgen in Pixeln (Marching Squares), Fläche links in Laufrichtung"""
    h, w = f.shape
    f = f - 0.5
    f[f == 0] = 1e-6
    i = f > 0
    k = i[:-1, :-1] + 2 * i[:-1, 1:] + 4 * i[1:, 1:] + 8 * i[1:, :-1]
    zz, xx = np.nonzero((k > 0) & (k < 15))
    k = k[zz, xx]
    # Zellkanten: 0 oben, 1 rechts, 2 unten, 3 links; je Fall [von, nach]
    fall = {1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)], 5: [(3, 0), (1, 2)], 6: [(0, 2)], 7: [(3, 2)], 8: [(2, 3)],
            9: [(2, 0)], 10: [(0, 1), (2, 3)], 11: [(2, 1)], 12: [(1, 3)], 13: [(1, 0)], 14: [(0, 3)]}
    von, nach = [], []
    kante = lambda z, x, e: ((z + (e == 2)) * w + x) * 2 if e in (0, 2) else (z * w + x + (e == 1)) * 2 + 1
    for c, paare in fall.items():
        m = k == c
        for a, b in paare:
            von.append(kante(zz[m], xx[m], a))
            nach.append(kante(zz[m], xx[m], b))
    von, nach = np.concatenate(von), np.concatenate(nach)
    folge = dict(zip(von.tolist(), nach.tolist()))
    ziele = set(nach.tolist())
    ketten = []
    for anfang in [q for q in folge if q not in ziele] + list(folge):
        if anfang not in folge:
            continue
        kette = [anfang]
        q = anfang
        while q in folge:
            q = folge.pop(q)
            kette.append(q)
            if q == anfang:
                break
        if len(kette) > 3:
            ketten.append(np.array(kette))
    out = []
    for kt in ketten:
        z, x = np.divmod(kt >> 1, w)
        senk = (kt & 1) == 1
        z2, x2 = np.where(senk, z + 1, z), np.where(senk, x, x + 1)
        a, b = f[z, x], f[np.minimum(z2, h - 1), np.minimum(x2, w - 1)]
        t = a / (a - b)
        out.append(np.c_[x + (x2 - x) * t + 0.5, z + (z2 - z) * t + 0.5])
    return out


def stuecke(p, tol):
    """Teilpunkte nach Douglas-Peucker (Indizes)"""
    n = len(p)
    offen, fest = [(0, n - 1)], {0, n - 1}
    if np.hypot(*(p[0] - p[-1])) < 1e-6 and n > 8:           # geschlossen: am entferntesten Punkt teilen
        m = int(np.hypot(*(p - p[0]).T).argmax())
        offen, fest = [(0, m), (m, n - 1)], {0, m, n - 1}
    while offen:
        a, b = offen.pop()
        if b - a < 2:
            continue
        d = p[b] - p[a]
        L = np.hypot(*d)
        q = p[a + 1:b] - p[a]
        e = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / L if L > 1e-9 else np.hypot(*q.T)
        m = int(e.argmax())
        if e[m] > tol:
            m += a + 1
            fest.add(m)
            offen += [(a, m), (m, b)]
    return sorted(fest)


def geraden(p):
    """Kantenzug aus Ausgleichsgeraden durch die Punkte der Teilstücke, Ecken als Schnittpunkte"""
    ix = stuecke(p, TOL)
    zu = np.hypot(*(p[0] - p[-1])) < 1e-6
    ger = []
    for a, b in zip(ix, ix[1:]):
        q = p[a:b + 1]
        r = q[1:-1] if len(q) > 5 else q                      # Endpunkte liegen schon in der Rundung der Ecke
        m = r.mean(0)
        if len(q) > 3:
            _, _, vt = np.linalg.svd(r - m, full_matrices=False)
            d = vt[0]
        else:
            d = q[-1] - q[0]
            d = d / max(np.hypot(*d), 1e-9)
        ger.append((m, d if d @ (q[-1] - q[0]) >= 0 else -d))
    def ecke(i, j, alt):
        (m, d), (n, e) = ger[i], ger[j]
        k = d[0] * e[1] - d[1] * e[0]
        if abs(k) > 0.05:
            s = m + d * (((n - m)[0] * e[1] - (n - m)[1] * e[0]) / k)
            if np.hypot(*(s - alt)) < 0.8:
                return s
        return ((m + d * ((alt - m) @ d)) + (n + e * ((alt - n) @ e))) / 2
    out = [ecke(-1, 0, p[0]) if zu else ger[0][0] + ger[0][1] * ((p[0] - ger[0][0]) @ ger[0][1])]
    out += [ecke(i - 1, i, p[ix[i]]) for i in range(1, len(ix) - 1)]
    out.append(out[0] if zu else ger[-1][0] + ger[-1][1] * ((p[-1] - ger[-1][0]) @ ger[-1][1]))
    return np.array(out)


def rampe(f, sperre, n):
    """f: Maske 0..1 mit m Pixeln je Meter. Rückgabe: Werte (n x n, uint8) und wo sie gelten"""
    m = f.shape[0] / n
    d1 = np.full((n, n), 99.0, "f4")
    seite = np.zeros((n, n), "f4")
    for p in umrisse(f.copy()):
        p = p / m
        q = np.clip(p.astype(int), 0, n - 1)
        frei = ~sperre[q[:, 1], q[:, 0]]
        if frei.sum() < 4 or np.hypot(*np.ptp(p, axis=0)) < 1.0:
            continue
        # zusammenhängende freie Strecken
        g = np.flatnonzero(np.diff(np.r_[False, frei, False].astype(int)))
        for a, b in zip(g[::2], g[1::2]):
            if b - a < 4:
                continue
            z = geraden(p[a:b])
            for (x0, z0), (x1, z1) in zip(z, z[1:]):
                a0, b0 = max(int(min(x0, x1) - WEIT - 1), 0), min(int(max(x0, x1) + WEIT) + 2, n)
                c0, e0 = max(int(min(z0, z1) - WEIT - 1), 0), min(int(max(z0, z1) + WEIT) + 2, n)
                ux, uz = x1 - x0, z1 - z0
                L2 = ux * ux + uz * uz
                if a0 >= b0 or c0 >= e0 or L2 < 1e-8:
                    continue
                zz, xx = np.mgrid[c0:e0, a0:b0] + 0.5
                t = np.clip(((xx - x0) * ux + (zz - z0) * uz) / L2, 0, 1)
                d = np.hypot(x0 + ux * t - xx, z0 + uz * t - zz)
                sl = (slice(c0, e0), slice(a0, b0))
                naeher = d < d1[sl]
                d1[sl][naeher] = d[naeher]
                seite[sl][naeher] = np.sign((xx - x0) * uz - (zz - z0) * ux)[naeher]
    k = int(m)
    klein = f.reshape(n, k, n, k).mean((1, 3))
    innen = np.where(d1 > 0.35, np.where(klein >= 0.5, 1.0, -1.0), seite)
    w = 0.5 + innen * np.minimum(d1, 50) / RAMPE
    # Der Shader liest die Maske nah mit einem B-Spline, der schmale Wege abrundet: einmal gegenschärfen
    e = np.pad(np.clip(w, -0.5, 1.5), 1, mode="edge")
    gl = (e[:-2] + 4 * e[1:-1] + e[2:]) / 6
    gl = (gl[:, :-2] + 4 * gl[:, 1:-1] + gl[:, 2:]) / 6
    w = 2 * np.clip(w, -0.5, 1.5) - gl
    return (np.clip(w, 0, 1) * STUFEN + 0.5).astype("u1"), d1 < WEIT


def bewuchs(kachel, ablage):
    """Bewuchsindex 0..255 (128 = 0) mit 1 m je Pixel aus dem Infrarot-Luftbild; das Bild selbst wird nicht abgelegt"""
    fn = os.path.join(ablage, "nd_" + kachel + ".png")
    if os.path.exists(fn):
        return np.asarray(Image.open(fn))
    e, n = (int(v) for v in kachel.split("_"))
    out = np.zeros((2000, 2000), "u1")
    for iz in range(2):
        for ix in range(2):
            x, y = e * 1000 + ix * 1000, (n + 2) * 1000 - iz * 1000
            q = {"SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "LAYERS": "sn_dop_020_cir", "STYLES": "", "CRS": "EPSG:25833",
                 "BBOX": "%d,%d,%d,%d" % (x, y - 1000, x + 1000, y), "WIDTH": 2000, "HEIGHT": 2000, "FORMAT": "image/jpeg"}
            for v in range(5):
                try:
                    f = urllib.request.Request(WMS + urllib.parse.urlencode(q), headers={"User-Agent": "map-tool/1.0"})
                    im = Image.open(io.BytesIO(urllib.request.urlopen(f, timeout=90).read())).convert("RGB")
                    break
                except OSError:
                    if v == 4:
                        raise
                    time.sleep(5 * (v + 1))
            a = np.asarray(im).astype("f4").reshape(1000, 2, 1000, 2, 3).mean((1, 3))
            nd = (a[..., 0] - a[..., 1]) / (a[..., 0] + a[..., 1] + 1)
            out[iz * 1000:iz * 1000 + 1000, ix * 1000:ix * 1000 + 1000] = np.clip(nd * 127 + 128, 0, 255)
            time.sleep(1)
    os.makedirs(ablage, exist_ok=True)
    Image.fromarray(out).save(fn)
    return out


def seiten(belag, weg, city, seite, ox, oz):
    """Gehwegbelag je Straßenseite: Jedes Gehwegpixel ohne eigenen Belag gehört zur nächsten Straßenkante"""
    n = belag.shape[0]
    im = Image.new("I", (n * 2, n * 2), 0)
    dr = ImageDraw.Draw(im)
    wert = [0]
    for r in city["roads"]:
        if r["bridge"] or r["cls"] in ("service", "track", "motorway", "motorway_link"):
            continue
        p = np.array([q[:2] for q in r["pts"]], float)
        d = np.gradient(p, axis=0) if len(p) > 2 else np.repeat(p[1:] - p[:1], 2, 0)
        d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]
        # z zeigt nach Süden: rechts der Laufrichtung (dx, dz) liegt (-dz, dx)
        for s, k in ((-1, 0), (1, 1)):
            v = seite.get(r["id"], (None, None))[k]
            wert.append(v or 0)
            q = p + s * (r["width"] / 2 + 0.4) * np.c_[-d[:, 1], d[:, 0]]
            dr.line([((x - ox) * 2, (z - oz) * 2) for x, z in q], fill=len(wert) - 1, width=1)
    nr = np.asarray(im)
    ab, ix = ndimage.distance_transform_edt(nr == 0, return_indices=True)
    v = np.array(wert, "u1")[nr[ix[0], ix[1]]][1::2, 1::2]
    # ein Pixel über den Rand hinaus: Der Shader nimmt den Belag vom nächstgelegenen der vier Nachbarn
    gilt = ndimage.binary_dilation(weg, np.ones((3, 3), bool)) & (belag == 0) & (ab[1::2, 1::2] / 2 < TIEF) & (v > 0)
    belag[gilt] = v[gilt]
    return int(gilt.sum())


def gehwege(c, ordner, belag, luft, seite, gaerten=""):
    """Ordnet "Platz" neben der Straße zu. c: Kanäle der Maske (Straße, Gehweg, Platz, Gleis; 0..1, 0,5 m), wird geändert.
    Rückgabe: Belagskarte (Kennzahlen, 1 m) mit nachgetragenem Rasen und Asphalt, Bilanz in m²"""
    n = c[0].shape[0]
    kachel = os.path.basename(os.path.normpath(ordner))
    e, no = (int(v) for v in kachel.split("_"))
    ox, oz = e * 1000 - 411000, 5656200 - (no + 2) * 1000
    city = json.load(open(os.path.join(ordner, "city.json")))
    gr = np.kron(bewuchs(kachel, luft) > GRUEN, np.ones((2, 2), bool))
    code = np.kron(belag, np.ones((2, 2), "u1"))
    # Unter Baumkronen zeigt das Luftbild den Boden nicht
    im = Image.new("1", (n, n), 0)
    dr = ImageDraw.Draw(im)
    for b in city["trees"]:
        x, z, rad = (b[0] - ox) * 2, (b[1] - oz) * 2, float(b[5]) * 2
        dr.ellipse((x - rad, z - rad, x + rad, z + rad), fill=1)
    sicht = ~np.asarray(im)
    im = Image.new("1", (n, n), 0)
    dr = ImageDraw.Draw(im)
    for b in city["buildings"]:
        if b.get("rings") and not b.get("elev") and float(b.get("min_h", 0) or 0) < 2.0:
            dr.polygon([((p[0] - ox) * 2, (p[1] - oz) * 2) for p in b["rings"][0]], fill=1)
    haus = np.asarray(im)
    # Rampen, Schnellstraßen und Brücken: nur an ihnen ist eine große befestigte Restfläche Asphalt, sonst ist es ein Platz
    im = Image.new("1", (n, n), 0)
    dr = ImageDraw.Draw(im)
    for b in city["roads"]:
        if b["cls"].endswith("_link") or b["cls"] in ("motorway", "trunk") or (b["bridge"] and b["cls"] in ("primary", "secondary")):
            dr.line([((p[0] - ox) * 2, (p[1] - oz) * 2) for p in b["pts"]], fill=1, width=int(b["width"] * 2 + 24))
    rampe_nah = np.asarray(im)
    fahr = np.maximum(c[0], c[3]) > 0.5
    weg = (c[1] > 0.5) & ~fahr
    platz = (c[2] > 0.5) & ~fahr & ~weg
    kern = np.ones((3, 3), bool)
    bilanz = {"Gehweg": 0.0, "Rasen": 0.0, "Asphalt": 0.0, "bleibt": 0.0, "Spalt": 0.0}
    zu_weg, zu_rasen, asphalt = np.zeros((n, n), bool), np.zeros((n, n), bool), np.zeros((n, n), bool)
    lb, zahl = ndimage.label(platz, kern)
    innen = ndimage.distance_transform_edt(np.pad(platz, 1))[1:-1, 1:-1] / 2
    for i, sl in enumerate(ndimage.find_objects(lb), 1):
        sl = tuple(slice(max(s.start - 4, 0), s.stop + 4) for s in sl)
        t = lb[sl] == i
        fl = t.sum() / 4
        eigen = t & (code[sl] > 0) & (code[sl] != RASEN) & (code[sl] != BEET)
        if eigen.sum() > 0.5 * t.sum():
            bilanz["bleibt"] += fl
            continue
        s = t & sicht[sl]
        rad = innen[sl][t].max()
        if fl < 600 or rad <= 7:
            kart = np.isin(code[sl][t], (RASEN, BEET)).mean() > 0.5
            gruen = kart or (s.sum() >= max(0.25 * t.sum(), 24) and gr[sl][s].mean() > 0.65)
            (zu_rasen if gruen else zu_weg)[sl] |= t
            bilanz["Rasen" if gruen else "Gehweg"] += fl
            continue
        # Große Restfläche: geglättete Mehrheit der sichtbaren Pixel, unter Kronen aus der Umgebung
        g = ndimage.gaussian_filter((gr[sl] & s).astype("f4"), 4) / np.maximum(ndimage.gaussian_filter(s.astype("f4"), 4), 1e-3)
        g = ((g > 0.5) | np.isin(code[sl], (RASEN, BEET))) & t
        g = ndimage.binary_opening(ndimage.binary_closing(g, kern, 4) & t, kern, 3)
        zu_rasen[sl] |= g
        bilanz["Rasen"] += g.sum() / 4
        if (rampe_nah[sl] & t).sum() < 0.15 * t.sum():
            bilanz["bleibt"] += (t & ~g).sum() / 4
            continue
        zu_weg[sl] |= t & ~g
        asphalt[sl] |= t & ~g & (code[sl] == 0)
        bilanz["Asphalt"] += (t & ~g).sum() / 4
    # Spalt zur Hauswand; unter der Wand 0,5 m weiter, damit am Sockel keine Kante liegt
    alles = weg | zu_weg
    frei = ~fahr & ~alles & ~platz & ~haus & ~(gr & sicht) & (code == 0)
    aw, iw = ndimage.distance_transform_edt(~alles, return_indices=True)
    ah, ih = ndimage.distance_transform_edt(~haus, return_indices=True)
    spalt = frei & (aw <= SPALT * 2) & (ah <= SPALT * 2)
    zaun = os.path.join(gaerten, kachel + ".json")
    if gaerten and os.path.exists(zaun):
        im = Image.new("1", (n, n), 0)
        dr = ImageDraw.Draw(im)
        with open(zaun) as f:
            for z in json.load(f):
                dr.line([((x - ox) * 2, (y - oz) * 2) for x, y in zip(z[4][::2], z[4][1::2])], fill=1, width=int(SPALT * 4) + 1)
        spalt &= ~np.asarray(im)
    # nur was wirklich dazwischen liegt: Gehweg und Wand in entgegengesetzten Richtungen, sonst wüchse der Weg um die Hausecken
    z, x = np.nonzero(spalt)
    skal = (iw[0][z, x] - z) * (ih[0][z, x] - z) + (iw[1][z, x] - x) * (ih[1][z, x] - x)
    spalt[z, x] = skal < -0.6 * aw[z, x] * ah[z, x]
    bilanz["Spalt"] = spalt.sum() / 4
    neu = zu_weg | spalt
    neu |= haus & ~fahr & (ndimage.distance_transform_edt(~(alles | spalt)) / 2 <= 0.75)
    w = ndimage.binary_dilation(neu, kern) & ~fahr
    c[1][w] = np.maximum(c[1], np.where(neu, 1.0, c[2]))[w]
    weg_da = ndimage.binary_dilation(neu | zu_rasen, kern, 2) & ~ndimage.binary_dilation(platz & ~zu_weg & ~zu_rasen, kern)
    c[2][weg_da] = 0.0
    belag = belag.copy()
    h = lambda q: q.reshape(n // 2, 2, n // 2, 2).mean((1, 3)) >= 0.5
    belag[h(zu_rasen) & (belag == 0)] = RASEN
    belag[h(asphalt)] = ASPHALT
    if seite:
        bilanz["Belag nach Straßenseite"] = seiten(belag, h(((c[1] > 0.5) | (c[2] > 0.5)) & ~fahr), city, seite, ox, oz)
    return belag, bilanz


def weiten(m, r):
    """Fläche m um r Pixel weiten"""
    im = Image.fromarray(m.astype("u1") * 255)
    return np.asarray(im.filter(ImageFilter.MaxFilter(2 * int(r) + 1))) > 0


def parks(c, platz, ordner, belag):
    """Vermessene Wege und Plätze in Parks (tools/**/parkflaechen.json) statt der gerasterten 2-m-Wege. In "frei" gilt nur das
    Vermessene; Gehwege am Rand bleiben: Unter ihnen steht in der ursprünglichen Maske auch "Platz" (platz)"""
    e, nn = map(int, os.path.basename(os.path.normpath(ordner)).split("_"))
    ox, oz = e * 1000 - wb.E0, wb.N0 - (nn + 2) * 1000
    h, w = c[1].shape

    def flaeche(ring, loecher=()):
        im = Image.new("L", (w, h), 0)
        for r, v in [(ring, 1)] + [(q, 0) for q in loecher]:
            ImageDraw.Draw(im).polygon([((x - ox) * 2 - 0.5, (z - oz) * 2 - 0.5) for x, z in r], fill=v)
        return np.asarray(im) > 0

    # Spielsand ist hell; die Kennzahl für Erde ist im Shader dunkelbraun
    art = lambda q: wb.WASSERGEBUNDEN if q["belag"] == "sand" else wb.SURFACE[q["belag"]]
    drin = lambda r: any(0 <= x - ox < w / 2 and 0 <= z - oz < h / 2 for x, z in r)
    for fn in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "**", "parkflaechen.json"), recursive=True)):
        d = json.load(open(fn))
        for r in filter(drin, d.get("frei", [])):
            c[1][flaeche(r) & (platz < 0.5)] = 0
        for r in filter(drin, d.get("gruen", [])):          # Rasen, den die Karte als befestigten Platz führt
            m = flaeche(r) & (c[0] < 0.3)
            c[1][m] = 0
            c[2][m] = 0
        teile = []
        for q in d["flaechen"]:
            if drin(q["ring"]):
                m = flaeche(q["ring"], q.get("loecher", ())) & (c[0] < 0.3)
                c[1][m] = 1
                teile.append((m[1::2, 1::2], art(q)))
        if belag is None:
            continue
        # erst ein Pixel über den Rand hinaus (der Shader nimmt den nächstgelegenen der vier Nachbarn), dann die Flächen selbst
        for m, a in teile:
            belag[ndimage.binary_dilation(m, np.ones((3, 3), bool)) & (c[1][1::2, 1::2] < 0.5)] = a
        for m, a in teile:
            belag[m] = a


def streifen(belag, weg, schmal=3, weit=3.0):
    """Schmale Streifen aus anderem Pflaster entlang eines Gehwegs ohne Angabe bekommen dessen Regelaufbau. Sie bleiben übrig, wo ein
    Weg mit eigenem Belag auf den Gehweg trifft und seine Farbe am Rand weiterläuft. Was weiter als 3 m vom Gehweg wegführt, ist ein
    Weg für sich und bleibt. Gibt die Fläche in m² zurück"""
    voll = np.ones((3, 3), bool)
    regel = ndimage.binary_opening(weg & (belag == 0), voll)
    summe = 0
    ab = ndimage.distance_transform_edt(~regel)
    for v in FEST:
        q = weg & (belag == v)
        q &= ~ndimage.binary_opening(q, np.ones((schmal + 1, schmal + 1), bool))
        lb, zahl = ndimage.label(q, voll)
        if zahl:
            nr = range(1, zahl + 1)
            gut = (ndimage.minimum(ab, lb, nr) < 1.5) & (ndimage.maximum(ab, lb, nr) <= weit) & (ndimage.sum(q, lb, nr) >= 4)
            m = np.r_[False, gut][lb]
            belag[m] = 0
            summe += int(m.sum())
    return summe


def luecken(belag, weg, schmal=3, weit=2.5):
    """Schmale Reste ohne Belag bekommen den ihres Nachbarn. Zwischen zwei vermessenen Flächen, am Bordstein und an der Rasenkante
    bleiben sonst Streifen von ein bis zwei Metern im Regelaufbau stehen, im Bild sind das Flecken und Sägezähne aus fremdem Pflaster.
    Breite Gehwege ohne Angabe behalten den Regelaufbau. Gibt die gefüllte Fläche in m² zurück"""
    offen = weg & (belag == 0)
    breit = ndimage.binary_opening(offen, np.ones((schmal + 1, schmal + 1), bool))
    fest = (belag > 0) & (belag != RASEN) & (belag != BEET)
    if not fest.any():
        return 0
    ab, (iz, ix) = ndimage.distance_transform_edt(~fest, return_indices=True)
    m = offen & ~breit & (ab <= weit)
    belag[m] = belag[iz[m], ix[m]]
    return int(m.sum())


def kachel(ordner, belag=None, luft="", seite=None, gaerten=""):
    """RGBA-Bild (n x n) der ersetzten Pixel: G Gehweg, B Platz, A = 1 oder 2 gilt, sonst alles 0. Dazu Belagskarte und Bilanz"""
    im = Image.open(os.path.join(ordner, "splat0.png")).convert("RGBA")
    n = im.width // 2
    c = [np.array(q, "f4") / 255 for q in im.split()]
    vorher = [c[1].copy(), c[2].copy()]
    loch = np.zeros((n, n), bool)
    if SCHEIBEN:
        # Die Karte spart unter jedem Straßenbaum ein Oval aus. Geschlossen wird es hier und nicht in splat0: Bordlinien und
        # Kollision lesen die Maske vor diesem Schritt und bleiben gleich
        import baumscheiben
        s0 = np.array(im)
        e, no = (int(v) for v in os.path.basename(os.path.normpath(ordner)).split("_"))
        with open(os.path.join(ordner, "city.json")) as f:
            baeume = json.load(f)["trees"]
        baumscheiben.fuellen(s0, baeume, e, no)
        baumscheiben.gehoelze(s0, baeume, e, no)
        c = [np.array(s0[..., k], "f4") / 255 for k in range(4)]
        loch = (s0 != np.asarray(im)).any(-1).reshape(n, 2, n, 2).any((1, 3))
    e, nn = map(int, os.path.basename(os.path.normpath(ordner)).split("_"))
    dazu = Image.new("L", im.size)
    for _, ring in wb.TERRASSE:
        ImageDraw.Draw(dazu).polygon([((x - e * 1000 + wb.E0) * 2 - 0.5, (z - wb.N0 + (nn + 2) * 1000) * 2 - 0.5) for x, z in ring], fill=1)
    dazu = np.asarray(dazu) > 0
    c[1][dazu], c[2][dazu] = 0, 1
    bilanz = {}
    if belag is not None:
        belag, bilanz = gehwege(c, ordner, belag, luft, seite or {}, gaerten)
        parks(c, vorher[1], ordner, belag)
        eins = lambda q: q.reshape(n, 2, n, 2).max((1, 3))
        belegt = eins(np.maximum(c[1], c[2])) > 0.5
        bilanz["Streifen"] = streifen(belag, belegt)
        bilanz["Lücken im Belag"] = luecken(belag, belegt)
    halb = lambda q: q.reshape(n, 2, n, 2).max((1, 3))
    alt = lambda q: np.round(q.reshape(n, 2, n, 2).mean((1, 3)) * STUFEN).astype("u1")
    nah = weiten(np.maximum(halb(c[0]), halb(c[3])) > 0.3, round(FREI))
    dazu = halb(dazu)
    if dazu.any():                                     # die Brühlsche Gasse liegt 8 m unter der Terrasse, ihre Maske obenauf
        hoch = np.fromfile(os.path.join(ordner, "terrain.f32"), "<f4").reshape(n, n) > wb.TERRASSE_HOCH
        nah &= ~(dazu & hoch)
    weg, gw = rampe(c[1], nah, n)
    gw &= ~nah
    # Plätze liegen unter den Gehwegen: nur Kanten, an denen kein Gehweg anschließt
    zu = nah | weiten(halb(c[1]) > 0.3, 2)
    platz, gp = rampe(c[2], zu, n)
    gp &= ~zu
    out = np.zeros((n, n, 4), "u1")
    # Auch im Innern gilt, was sich geändert hat
    klein = lambda q: q.reshape(n, 2, n, 2).mean((1, 3))
    gilt = gw | gp | (dazu & ~nah)
    if belag is not None:
        gilt |= (np.maximum(np.abs(klein(c[1] - vorher[0])), np.abs(klein(c[2] - vorher[1]))) > 0.05) & ~nah
    out[..., 1] = np.where(gw, weg, alt(c[1])) * 4 * gilt
    out[..., 2] = np.where(gp, platz, alt(c[2])) * 4 * gilt
    # 1 = Wegkante, dort glättet das Spiel auch das Gelände (Terrain._level_paths, vor den Bordlinien). 2 = nur die Maske ersetzen
    kante = (gw | gp) & ~weiten(np.maximum(halb(c[0]), halb(c[3])) > 0.3, round(GLATT))
    out[..., 3] = np.where(kante, 1, 2) * gilt
    fort = nah & (klein(vorher[1]) - klein(c[2]) > 0.05)
    weg_dazu = fort & (klein(c[1]) - klein(vorher[0]) > 0.02)
    voll = nah & loch & ~fort & (klein(c[1]) > 0.5)
    return out, belag, bilanz, (weg_dazu, fort & ~weg_dazu, voll)


def laeufe(m):
    """Pixel der Fläche m als Anfang und Länge, gepackt; dazu die ungepackte Länge in Bytes"""
    v = np.diff(np.r_[False, m.ravel(), False].astype("i1"))
    a, b = np.flatnonzero(v == 1), np.flatnonzero(v == -1)
    roh = np.c_[a, b - a].astype("<i4").tobytes()
    return base64.b64encode(zlib.compress(roh, 9)).decode(), len(roh)


def belag_lesen(fn):
    """Kennzahlen (1 m) aus assets/strasse/belag/<kachel>.json und das Bild dazu"""
    im = np.array(Image.open(io.BytesIO(base64.b64decode(json.load(open(fn))["png"]))).convert("RGB"))
    g = im[..., 1].astype("i2")
    return np.where(g > 128, (g - 128) // 4, 0).astype("u1"), im


def main(tiles, ziel, nur, luft, osm, gaerten):
    os.makedirs(ziel, exist_ok=True)
    seite = {}
    if osm:
        seite = wb.sides(osm.split(","))
    zahl = px = gr = 0
    for t in nur or sorted(os.listdir(tiles)):
        if not os.path.exists(os.path.join(tiles, t, "splat0.png")):
            continue
        fb = os.path.join(ziel, "..", "belag", t + ".json")
        belag, bild = belag_lesen(fb) if luft and os.path.exists(fb) else (None, None)
        r, neu, bilanz, dicht = kachel(os.path.join(tiles, t), belag, luft, seite, gaerten)
        if neu is not None:
            anders = neu != belag
            bild[anders, 1] = 128 + 4 * neu[anders]
            buf = io.BytesIO()
            Image.fromarray(bild).save(buf, "PNG", optimize=True)
            with open(fb, "w") as f:
                json.dump({"png": base64.b64encode(buf.getvalue()).decode()}, f)
            print(t, ", ".join("%s %d m²" % (k, v) for k, v in bilanz.items()))
        if r[..., 3].any():
            p = os.path.join(ziel, t + ".json")
            buf = io.BytesIO()
            Image.fromarray(r).save(buf, "WEBP", lossless=True, exact=True, quality=80, method=4)
            js = {"webp": base64.b64encode(buf.getvalue()).decode()}
            if any(m.any() for m in dicht):
                js["n"] = []
                for name, m in zip(LISTEN, dicht):
                    js[name], laenge = laeufe(m)
                    js["n"].append(laenge)
            with open(p, "w") as f:
                json.dump(js, f)
            zahl, px, gr = zahl + 1, px + int((r[..., 3] > 0).sum()), gr + os.path.getsize(p)
    print("Kacheln %d, Pixel %d, %.1f MB" % (zahl, px, gr / 1e6))


if __name__ == "__main__":
    arg = sys.argv[1:]
    opt = {"--luft": "", "--osm": "", "--gaerten": ""}
    for o in opt:
        if o in arg:
            i = arg.index(o)
            opt[o] = arg[i + 1]
            del arg[i:i + 2]
    main(arg[0], arg[1], arg[2:], opt["--luft"], opt["--osm"], opt["--gaerten"])
