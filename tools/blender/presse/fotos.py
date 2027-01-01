"""Echte Wandbilder der Bahnbögengalerie: entzerrte freie Fotos von Wikimedia Commons für die Bögen 1 bis 41 (ohne 31, dort ist der Personentunnel)
und die dreizehn zugesetzten Fenster des Bahnhofs Mitte.

  python fotos.py nachweis    schreibt nur die Nennungen neu (LICENSES.md, MANIFEST.json und die Liste in THIRD_PARTY.md)
  python fotos.py <ordner>    lädt fehlende Fotos (1920 px) in den Ordner und schreibt nach godot/assets/models/presse:
                              galerie_sued.webp (Bogen 1 bis 23), galerie_nord.webp (24 bis 41 und Bahnhof), LICENSES.md, MANIFEST.json

Alle Fotos stehen unter CC BY-SA 4.0, die beiden Bilder deshalb auch. Sie bleiben getrennt von den eigenen Zeichnungen des Spiels.

bahnboegen_fotos.json nennt je Feld das Foto, seine Lage (Abbildung vom Feld, u und v von 0 bis 1, v von oben, auf das Foto in Fotobreiten), Scheitel- und
Kämpferhöhe im Verhältnis zur Breite und die Störstellen. Masten, Kästen, Ampeln, Autos und Passanten vor der Wand werden durch dieselbe Stelle aus einem
zweiten Foto mit anderem Standort ersetzt ("flicken"). Nur wo es keines gibt, wird aus der Umgebung ergänzt: hinter dem Strauch rechts in Bogen 14
("dehnen") und hinter den Fahrradbügeln in Bogen 32 ("klon", "glatt").
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HIER = Path(__file__).resolve().parent
ZIEL = HIER.parents[2] / "godot/assets/models/presse"
DATEN = json.load(open(HIER / "bahnboegen_fotos.json"))
G = 4096
BREITE = 1920


def plaetze():
    """Feld -> (Atlas, x, y, Breite, Höhe) in Pixeln"""
    p = {}
    for atlas, l in (("sued", range(1, 24)), ("nord", [x for x in range(24, 42) if x != 31])):
        for i, nr in enumerate(l):
            p[str(nr)] = (atlas, (i % 3) * 1365, (i // 3) * 512, 1365, 512)
    for i in range(13):
        p["m%d" % i] = ("nord", (i % 7) * 585, 3072 + (i // 7) * 512, 585, 512)
    return p


def laden(ordner):
    ordner.mkdir(parents=True, exist_ok=True)
    fehlt = [n for n in DATEN["dateien"] if not (ordner / n.replace(" ", "_")).exists()]
    kopf = {"User-Agent": "reference-photo-viewer/1.0 (low-rate, non-commercial viewing)"}
    hole = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=kopf), timeout=60).read()          # noqa: E731
    for i in range(0, len(fehlt), 20):
        q = urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url", "iiurlwidth": BREITE, "titles": "|".join("File:" + n for n in fehlt[i:i + 20])})
        for s in json.loads(hole("https://commons.wikimedia.org/w/api.php?" + q))["query"]["pages"].values():
            time.sleep(1.5)
            (ordner / s["title"][5:].replace(" ", "_")).write_bytes(hole(s["imageinfo"][0]["thumburl"]))


def weich(a, r):
    """Dreifacher Kastenfilter, nahe an einer Glocke mit Streuung r"""
    k = max(1, int(round(r)))
    for achse in (0, 1):
        for _ in range(3):
            b = np.pad(a, [(k + 1, k) if i == achse else (0, 0) for i in range(a.ndim)], mode="edge").cumsum(achse)
            n = a.shape[achse]
            a = (np.take(b, np.arange(2 * k + 1, n + 2 * k + 1), achse) - np.take(b, np.arange(0, n), achse)) / (2 * k + 1)
    return a


def entzerrt(ordner, name, lage, w, h, unten=1.0):
    """Feld aus dem Foto, doppelt abgetastet und verkleinert"""
    bild = Image.open(ordner / name.replace(" ", "_")).convert("RGB")
    m = np.diag([bild.width, bild.width, 1.0]) @ np.array(lage) @ np.diag([1 / (2 * w), unten / (2 * h), 1.0])
    m /= m[2, 2]
    t = bild.transform((2 * w, 2 * h), Image.Transform.PERSPECTIVE, [*m[0], *m[1], *m[2][:2]], Image.Resampling.BICUBIC)
    return np.asarray(t.resize((w, h), Image.Resampling.LANCZOS), np.float64)


def maske(flaechen, w, h):
    m = Image.new("L", (w, h))
    for f in flaechen:
        ImageDraw.Draw(m).polygon([(u * w / 100, v * h / 100) for u, v in f], fill=255)
    return np.asarray(m, np.float64) / 255


def ausgleich(ziel, quelle, m, innen):
    """Helligkeit und Farbton der Quelle an die Umgebung der Störstelle angleichen. Der Wert schließt am Rand genau an und läuft weich ins Innere;
    Mauerwerk und dunkle Flächen, in denen das Verhältnis nur Rauschen ist, zählen nicht oder wenig"""
    ring = np.clip(weich(m, 10) * 8, 0, 1) * (1 - np.clip(weich(m, 1) * 9, 0, 1)) * innen * (quelle.sum(2) > 12)
    n = weich(ring, 5)[..., None] + 1e-6
    a, b = weich(ziel * ring[..., None], 5) / n, weich(quelle * ring[..., None], 5) / n
    log = np.log((a + 8) / (b + 8))
    gut = ring * (0.02 + (np.minimum(a.min(2), b.min(2)) / 255) ** 1.5)
    g = np.median(log[gut > gut.max() * 0.2], 0)
    log = log - g
    l = log.mean(2, keepdims=True)
    log = np.clip(l, -0.45, 0.45) + np.clip(log - l, -0.08, 0.08)           # Farbstich nur wenig ändern, sonst färbt Sonne auf Weiß den Flicken
    z, n = 0.0, 1e-7
    for r, c in ((5, 1.0), (12, 0.08), (30, 0.006), (80, 0.0004)):
        z = z + c * weich(log * gut[..., None], r)
        n = n + c * weich(gut, r)[..., None]
    return np.clip(quelle * np.exp(g + z / n), 0, 255)


def feld(ordner, e, w, h):
    unten = e.get("unten", 1.0)
    a = entzerrt(ordner, e["foto"], e["lage"], w, h, unten)
    o = bogen_maske(e, w, h, unten)
    for f in e.get("flicken", ()):
        m = maske(f["flaechen"], w, h)
        q = ausgleich(a, entzerrt(ordner, f["foto"], f["lage"], w, h, unten), m, o * (1 - maske(f.get("aus", ()), w, h)))
        k = weich(m, 2)[..., None]
        a = a * (1 - k) + q * k
    for s0, s1, v in e.get("dehnen", ()):                                  # Spalten s0 bis s1 ab Höhe v bis zum rechten Rand strecken
        x = np.arange(w) / w * 100
        x = np.where(x > s0, s0 + (x - s0) * (s1 - s0) / (100 - s0), x) * w / 100
        i = np.minimum(x.astype(int), w - 2)
        b = a[:, i] * (1 - (x - i))[None, :, None] + a[:, i + 1] * (x - i)[None, :, None]
        k = weich(maske([[[s0, v], [100, v], [100, 100], [s0, 100]]], w, h), 2)[..., None]
        a = a * (1 - k) + b * k
    for du, dv, fl in e.get("klon", ()):
        b = np.roll(a, (int(dv * h / 100), int(du * w / 100)), (0, 1))
        k = weich(maske(fl, w, h), 2)[..., None]
        a = a * (1 - k) + b * k
    if "glatt" in e:                                                       # Fläche ohne Zeichnung: vom Rand nach innen mitteln
        m = maske(e["glatt"], w, h) > 0.5
        f = np.where(m[..., None], a[~m].mean(0), a)
        for r in (60, 30, 15, 8, 4, 2):
            for _ in range(40):
                f = np.where(m[..., None], weich(f, r), a)
        korn = a - weich(a, 3)
        f = np.where(m[..., None], f + np.roll(korn, -int(0.16 * h), 0) * 0.6, a)
        a = f
    # Weißpunkt: Die Aufnahmen sind je nach Himmel verschieden hell belichtet
    hell = np.percentile(a.max(2)[o], 99.0)
    return np.clip(a * np.clip(236.0 / hell, 1.0, 2.6 if "glatt" in e else 1.35), 0, 255)


def bogen_maske(e, w, h, unten=1.0):
    s = e["hoch"] - e["kaempfer"]
    r = (0.25 + s * s) / (2 * s)
    x, y = (np.arange(w) + 0.5) / w - 0.5, e["hoch"] * (1 - unten * (np.arange(h) + 0.5) / h)
    return y[:, None] < (e["hoch"] - r + np.sqrt(np.maximum(r * r - x * x, 0)))[None]


def nennung(d):
    """Nennung im Wortlaut der Urheberin oder des Urhebers. C.Suthorn verlangt drei Verweise: Urheber, Lizenz und Bilddatei"""
    if d["urheber"] == "C.Suthorn":
        return "[C.Suthorn](https://commons.wikimedia.org/wiki/Creator:C.Suthorn) / [cc-by-sa-4.0](https://creativecommons.org/licenses/by-sa/4.0/legalcode) / [commons.wikimedia.org](%s)" % d["bild"]
    return "[%s](https://commons.wikimedia.org/wiki/User:%s)" % (d["urheber"], d["urheber"])


def liste_dritte():
    """Lückenlose Liste für THIRD_PARTY.md, die jedem Paket beiliegt"""
    aus = ["Die beiden Bilder `galerie_sued.webp` und `galerie_nord.webp` sind aus den folgenden %d Fotos abgeleitet: entzerrt, zugeschnitten, Masten, Autos und Passanten entfernt," % len(DATEN["dateien"]),
           "Helligkeit angeglichen. Die bearbeiteten Bilder stehen selbst wieder unter [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.de)."]
    for u in sorted({d["urheber"] for d in DATEN["dateien"].values()}, reverse=True):
        aus += ["", "Fotos von %s, jeweils [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0):" % u, ""]
        aus += ["- [%s](%s): %s" % (n, d["seite"].replace("(", "%28").replace(")", "%29"), nennung(d)) for n, d in DATEN["dateien"].items() if d["urheber"] == u]
    datei = HIER.parents[2] / "THIRD_PARTY.md"
    s = datei.read_text()
    a, b = "<!-- Bahnbögengalerie Anfang, erzeugt von tools/blender/presse/fotos.py -->", "<!-- Bahnbögengalerie Ende -->"
    datei.write_text(s[:s.index(a) + len(a)] + "\n" + "\n".join(aus) + "\n" + s[s.index(b):])


def nachweis():
    l = ["# Quellen der Bilder in diesem Ordner", "", "## galerie_sued.webp und galerie_nord.webp", "",
         "Wandbilder der Bahnbögengalerie an der Könneritzstraße und am Bahnhof Dresden Mitte. Beide Dateien sind aus Fotos von Wikimedia Commons abgeleitet und stehen wie diese unter",
         "[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.de). Änderungen: entzerrt, auf den Bogen zugeschnitten, aufgehellt, Masten, Schaltkästen, Ampeln, Autos und Passanten",
         "vor der Wand durch dieselbe Stelle aus einem zweiten Foto ersetzt, zu zwei Sammelbildern zusammengesetzt (`tools/blender/presse/fotos.py`).", "",
         "Nennung: Fotos von DynaMoToR und C.Suthorn / cc-by-sa-4.0 / commons.wikimedia.org", "",
         "Die Wandbilder selbst befinden sich bleibend an einer öffentlichen Straße (§ 59 UrhG).", "", "| Foto | Urheber | Lizenz | Datum | verwendet für |", "|---|---|---|---|---|"]
    wo = {}
    for k, e in DATEN["felder"].items():
        n = "Bahnhof, Feld %d von Süden" % (int(k[1:]) + 1) if k[0] == "m" else "Bogen " + k
        for f in [e["foto"]] + [f["foto"] for f in e.get("flicken", ())]:
            wo.setdefault(f, [])
            if n not in wo[f]:
                wo[f].append(n)
    for n, d in DATEN["dateien"].items():
        l.append("| [%s](%s) | %s | [%s](%s) | %s | %s |" % (n, d["seite"].replace("(", "%28").replace(")", "%29"), nennung(d), d["lizenz"], d["lizenz_url"], d["datum"], ", ".join(wo[n])))
    l += ["", "## Übrige Bilder", "", "`presse_typo.png` und alle Modelle sind für dieses Projekt erzeugt (Skripte in `tools/blender/presse/`)."]
    (ZIEL / "LICENSES.md").write_text("\n".join(l) + "\n")
    m = [{"file": "galerie_%s.webp" % a, "license": "CC BY-SA 4.0", "authors": sorted({DATEN["dateien"][f]["urheber"] for k, e in DATEN["felder"].items() if plaetze()[k][0] == a for f in [e["foto"]] + [x["foto"] for x in e.get("flicken", ())]}),
          "source": "Wikimedia Commons, je Foto in LICENSES.md", "script": "tools/blender/presse/fotos.py", "fields": {k: list(p[1:]) for k, p in plaetze().items() if p[0] == a},
          "sources": {f: {"page": DATEN["dateien"][f]["seite"], "sha1": DATEN["dateien"][f]["sha1"]} for f in sorted({f for k, e in DATEN["felder"].items() if plaetze()[k][0] == a for f in [e["foto"]] + [x["foto"] for x in e.get("flicken", ())]})}} for a in ("sued", "nord")]
    (ZIEL / "MANIFEST.json").write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n")
    liste_dritte()


if __name__ == "__main__":
    if sys.argv[1:] == ["nachweis"]:                                       # nur die Nennungen neu schreiben
        nachweis()
        sys.exit()
    ordner = Path(sys.argv[1])
    laden(ordner)
    atlas = {a: Image.new("RGB", (G, G), (120, 105, 80)) for a in ("sued", "nord")}
    for k, (a, x, y, w, h) in plaetze().items():
        if len(sys.argv) > 2 and k not in sys.argv[2:]:
            continue
        atlas[a].paste(Image.fromarray(feld(ordner, DATEN["felder"][k], w, h).round().astype(np.uint8)), (x, y))
        print(k, flush=True)
    for a, b in atlas.items():
        b.save((ZIEL if len(sys.argv) < 3 else ordner) / ("galerie_%s.webp" % a), quality=90, method=6)
    nachweis()
