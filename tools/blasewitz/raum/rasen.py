"""Boden der Grundstücke in Blasewitz: zusammenhängender Rasen statt der Flecken aus dem Luftbild.

    python rasen.py <Kachelordner> <Bilder> <nutzung.json> <haeuser.json> [<Ordner für Prüfbilder>]

Die Wiesenmaske der Karte (splat1, Rot) besteht in Gärten aus einzelnen Punkten, dazwischen zeigt der Shader den grauen Grundboden. Dafür gibt es
die Klassen der Grundflächen aus tools/grundflaechen.py. In den Kacheln 414_5656 und 416_5654 fehlten sie, in 416_5656 blieben Lücken, auch am Elbhang. Hier entstehen sie nach denselben Regeln,
aber nur auf den Grundstücken in Blasewitz: höchstens 30 m um ein Haus aus haeuser.json, außerhalb der Grundstücke in aussparen.json (eigener
Garten) und nur, wo noch keine Klasse und keine Elbwiese (wiese.py) steht.
Belag bleibt nur, wo ihn das Luftbild in der Sonne zeigt. Danach wird aufgefüllt: Inseln unter 15 m² gehören zu ihrer Umgebung, der Rand ist geglättet. Befestigt bleibt, was das Luftbild als größere graue
Fläche zeigt, was unter einem geparkten Auto oder vor einer Garage liegt und was die Karte als Weg, Hof oder Zufahrt führt.
Dazu entsteht bewuchs_frei.json für blasewitz_raum.gd: Zellen des Bewuchsbilds (2 m), auf denen nichts wachsen darf, weil dort ein Parkplatz der
Karte oder befestigter Boden liegt. Die Karte führt solche Flächen unter Baumkronen als Wald, dann stehen Farn und Efeu auf dem Asphalt.
Nach wiese.py laufen lassen, das die Kacheln neu anlegt. Schon eingeteilte Punkte bleiben, ein zweiter Lauf ändert nichts.
<Bilder>: siehe tools/grundflaechen.py. Schreibt den Rotkanal von godot/assets/strasse/belag/<kachel>.json, alles andere darin bleibt.
"""
import base64
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER / "../.."))
import grundflaechen as gf  # noqa: E402

KACHELN = ("414_5656", "416_5654")                     # Boden ohne Einteilung
ALLE = ("414_5654", "414_5656", "416_5654", "416_5656")
ZIEL = HIER / "../../../godot/assets/models/blasewitz/raum/bewuchs_frei.json"
WEIT = 30                                               # m um das Haus
INSEL = 15                                              # m²
UFER = 130                                              # m um das Haus, Gärten am Elbhang
GROSS = 1000                                            # m²


def gebiet(k, haeuser, haus):
    """Grundstücke: alles bis WEIT um die Häuser des Viertels, dazwischen geschlossen, ohne die ausgesparten Grundstücke"""
    e, n = map(int, k.split("_"))
    x0, z0 = e * 1000 - gf.E0, gf.N0 - (n + 2) * 1000
    lab, _ = nd.label(haus)
    eigen = np.zeros(lab.max() + 1, bool)
    orte = np.zeros((gf.N, gf.N), bool)
    for h in haeuser:
        i, j = int(h["z"] - z0), int(h["x"] - x0)
        if 0 <= i < gf.N and 0 <= j < gf.N:
            orte[i, j] = True
            eigen[lab[i, j]] = True
    eigen[0] = False
    ab = nd.distance_transform_edt(~(orte | eigen[lab]))
    m = nd.distance_transform_edt(ab < WEIT + 10) > 10
    im = Image.new("1", (gf.N, gf.N))
    for w in json.loads((HIER / "aussparen.json").read_text(encoding="utf-8")).values():
        if w["gid"]:                                    # nur Grundstücke mit Haus, nicht die Lauben
            ImageDraw.Draw(im).polygon([(x - x0, z - z0) for x, z in w["umriss"]], fill=1)
    return m & ~nd.binary_dilation(np.asarray(im), iterations=2)


def nur_belegtes(kl, m, luft, s0, auto):
    """Schatten und kahle Kronen hält die Einteilung in Gärten oft für Belag. Hier bleibt er nur, wo der Boden in der Sonne grau ist, unter
    geparkten Autos und vor Garagen"""
    grau = sonnengrau(luft, s0)
    hart = (kl > gf.RASEN) & (kl != gf.WALDBODEN) & m
    fest = hart & ((nd.gaussian_filter(grau.astype(np.float32), 2.5) > 0.40) | nd.binary_dilation(auto, iterations=2))
    grund = (kl > 0) & m
    for _ in range(2):
        fest = hart & (gf.glatt(fest, grund, 1.5) > 0.5)
    # Zufahrt unter einem Baum: Was zusammenhängt, nicht größer als 800 m² ist und zu einem Drittel in der Sonne grau, bleibt ganz
    lab, n = nd.label(hart)
    gr = np.bincount(lab.ravel(), minlength=n + 1)
    ganz = (gr <= 800) & (np.bincount(lab.ravel(), weights=grau.ravel(), minlength=n + 1) > 0.33 * gr)
    ganz[0] = False
    weg = hart & ~fest & ~ganz[lab]
    kl[weg] = gf.RASEN
    return int(weg.sum())


def auffuellen(kl, m):
    """Inseln unter INSEL bekommen die Klasse, die sie am längsten berührt"""
    zahl = 0
    for klasse in range(1, 6):
        lab, n = nd.label(kl == klasse)
        gr = np.bincount(lab.ravel(), minlength=n + 1)
        for nr, s in enumerate(nd.find_objects(lab), 1):
            if gr[nr] >= INSEL:
                continue
            s = tuple(slice(max(q.start - 1, 0), q.stop + 1) for q in s)
            d = lab[s] == nr
            if not m[s][d].all():
                continue
            r = kl[s][nd.binary_dilation(d) & ~d]
            r = r[r > 0]
            if len(r):
                kl[s][d] = np.bincount(r).argmax()
                zahl += 1
    return zahl


def ufergaerten(haeuser, k, s1):
    """Gärten am Elbhang der Kachel 416_5656 bis UFER m vom Haus, nur auf der Blasewitzer Seite des Wassers"""
    e, n = map(int, k.split("_"))
    x0, z0 = e * 1000 - gf.E0, gf.N0 - (n + 2) * 1000
    orte = np.zeros((gf.N, gf.N), bool)
    for h in haeuser:
        i, j = int(h["z"] - z0), int(h["x"] - x0)
        if 0 <= i < gf.N and 0 <= j < gf.N:
            orte[i, j] = True
    land, _ = nd.label(s1[..., 3] < 0.4)
    seite = np.unique(land[orte])
    return (nd.distance_transform_edt(~orte) < UFER) & np.isin(land, seite[seite > 0])


def schliessen(rot, m, luft, s0, s1, haus, weg, art):
    """Punkte, für die weder eine Klasse noch die Karte einen Boden nennt, zeigt der Shader als nackten Kies. Sie werden Rasen, oder Pflaster,
    wenn der Fleck in der Sonne grau ist. Sportplätze und Streifen über GROSS (Uferböschung am Anleger) bleiben. Gibt die Fläche in m² zurück"""
    offen = (rot == 0) & ~weg & ~haus & (s1.max(-1) < 0.5) & (art != gf.SPORT)
    lab, n = nd.label(offen)
    grau = sonnengrau(luft, s0)
    gr = np.bincount(lab.ravel(), minlength=n + 1)
    fest = np.bincount(lab.ravel(), weights=grau.ravel(), minlength=n + 1) > 0.5 * gr
    gut = gr <= GROSS
    gut[0] = False
    neu = gut[lab] & m
    rot[neu] = np.where(fest[lab], 4 * gf.PFLASTER, 4 * gf.RASEN)[neu]
    return int(neu.sum())


def sonnengrau(luft, s0):
    lin = np.where(luft <= 0.04045, luft / 12.92, ((luft + 0.055) / 1.055) ** 2.4).astype(np.float32)
    r, g, b = (nd.gaussian_filter(lin[..., c], 1.0) for c in range(3))
    hell = (r + g + b) / 3
    sonne = np.percentile(hell[s0[..., :3].max(-1) > 0.95], 60)
    return (hell > 0.62 * sonne) & ((2 * g - r - b) / (r + g + b + 0.02) < 0.06)


def kahl(tiles, k, s1, rot, m):
    """Rechtecke [Spalte, Zeile, Breite, Höhe] im Bewuchsbild (1000 Punkte je Kachel), die leer bleiben"""
    c = np.asarray(Image.open(tiles / k / "cover.png").convert("RGB")) > 127
    hart = ((s1[..., 2] > 0.5) | np.isin(rot, [4 * q for q in (gf.PFLASTER, gf.ASPHALT, gf.SPLITT)])) & m
    z = (hart.reshape(1000, 2, 1000, 2).sum((1, 3)) > 1) & c[..., 1] & c[..., 2]
    aus = []
    offen = {}
    for i in range(1001):
        zeile = np.flatnonzero(np.diff(np.r_[0, z[i], 0])) if i < 1000 else np.zeros(0, int)
        jetzt = {(int(a), int(b)) for a, b in zip(zeile[::2], zeile[1::2])}
        for q in [q for q in offen if q not in jetzt]:
            aus.append([q[0], offen[q], q[1] - q[0], i - offen.pop(q)])
        for q in jetzt:
            offen.setdefault(q, i)
    return sorted(aus), int(z.sum()) * 4


def schreiben(fn, js, rgb):
    buf = io.BytesIO()
    Image.fromarray(rgb).save(buf, "PNG", optimize=True)
    js["png"] = base64.b64encode(buf.getvalue()).decode()
    fn.write_text(json.dumps(js, separators=(",", ":")))


def main():
    tiles, bilder = Path(sys.argv[1]), Path(sys.argv[2])
    flaechen = gf.nutzung(sys.argv[3])
    haeuser = json.loads(Path(sys.argv[4]).read_text(encoding="utf-8"))
    leer = {}
    for k in ALLE:
        luft, s0, s1, s2, city = gf.lesen(tiles, bilder, k)
        haus, bahn = gf.zeichne(k, city)
        haus, _ = gf.ergaenzte(k, haus)
        fn = gf.OUT / (k + ".json")
        js = json.loads(fn.read_text())
        rgb = np.array(Image.open(io.BytesIO(base64.b64decode(js["png"]))).convert("RGB"))
        ganz = gebiet(k, haeuser, haus)
        art = gf.nutzungsbild(flaechen, k, city)
        weg = gf.belegt(k, s0)
        if k not in KACHELN:                            # Boden dort schon eingeteilt, nur Lücken und der Bewuchs fehlen
            m = ganz | ufergaerten(haeuser, k, s1) if k == "416_5656" else ganz
            n = schliessen(rgb[..., 0], m, luft, s0, s1, haus, weg, art)
            leer[k], w = kahl(tiles, k, s1, rgb[..., 0], ganz)
            print(k, "Lücken geschlossen %d m², Wald auf befestigtem Boden %d m², Rechtecke %d" % (n, w, len(leer[k])))
            if n and len(sys.argv) <= 5:
                schreiben(fn, js, rgb)
            continue
        auto = gf.stellflaechen(k, city, haus, s0, s1)
        kl, grund, fest, _ = gf.einteilen(luft, s0, s1, s2, haus, bahn, art, auto, gf.steil(tiles / k), None)
        gf.saeume(kl, weg, haus)
        m = ganz & (rgb[..., 0] == 0)
        schatten = nur_belegtes(kl, m, luft, s0, auto)
        inseln = auffuellen(kl, m)
        frei = m & grund
        print(k, "Grundstücke %.1f ha, Rasen %.0f %%, Pflaster %.0f %%, Asphalt %.0f %%, Waldboden %.0f %%, Wiesenmaske bisher %.0f %%, Schatten statt Belag %d m², Inseln aufgefüllt %d" % (
            frei.sum() / 1e4, *(100 * (kl[frei] == c).mean() for c in (gf.RASEN, gf.PFLASTER, gf.ASPHALT, gf.WALDBODEN)), 100 * (s1[..., 0][frei] > 0.5).mean(), schatten, inseln))
        rgb[..., 0][m] = 4 * kl[m]
        n = schliessen(rgb[..., 0], ganz, luft, s0, s1, haus, weg, art)
        leer[k], w = kahl(tiles, k, s1, rgb[..., 0], ganz)
        print(k, "Lücken geschlossen %d m², Wald auf befestigtem Boden %d m², Rechtecke %d" % (n, w, len(leer[k])))
        if len(sys.argv) > 5:
            f = np.array([[0, 0, 0], [70, 160, 50], [200, 150, 110], [120, 120, 130], [180, 170, 140], [90, 60, 30]], np.uint8)
            b = f[np.where(m, kl, 0)]
            b[(b == 0).all(-1)] = (luft[(b == 0).all(-1)] * 110).astype(np.uint8)
            b[s0[..., :3].max(-1) > 0.5] = (225, 225, 225)
            b[haus] = (150, 40, 40)
            b[m & fest] = (30, 100, 90)
            Image.fromarray(b).save(Path(sys.argv[5]) / (k + "_rasen.png"))
            continue
        schreiben(fn, js, rgb)
    if len(sys.argv) <= 5:
        ZIEL.write_text(json.dumps(leer, separators=(",", ":")))


if __name__ == "__main__":
    main()
