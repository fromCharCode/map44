"""Beetpflanze als Kartenpaar: Seitenansicht und Draufsicht eines dicht belaubten Polsters mit gefüllten Blüten.

Die Karten mit Wiesenkräutern (veg_grass.py) stehen auf Halmen. Dicht gepflanzt wirken sie wie eine Blumenwiese, zwischen den Halmen
bleibt die Erde sichtbar. Ein Schmuckbeet ist im Sommer geschlossen: Laub bis zum Boden, Blüten nur oben. Von schräg oben sieht man
bei stehenden Karten außerdem zwischen ihnen hindurch, deshalb trägt das Netz (park_gardens.gd polster_netz) eine gewölbte Decke mit
der Draufsicht.

Die Blätter sind die fotografierten aus veg_boden_col.png (Poly Haven nettle_plant und weed_plant_02, CC0), die Blüten gezeichnet.

Rot und Grün tragen das Laub, Blau die Helligkeit der Blüten; ihre Farbe setzt veg_card.gdshader je Pflanze. Mit gezeichneten hellen
Blüten musste der Shader sie an ihrer Farbe erkennen. In den kleinen Mip-Stufen sind sie mit dem Laub vermischt, das gelang dort nicht
und ein Beet in 30 m Entfernung war graubeige. Die getrennten Kanäle mitteln sich richtig: Laub hat immer genau LAUB_BLAU * Grün.

Aufruf:  python tools/blender/veg_beet.py <veg_boden_col.png> <ausgabe>
Ergebnis: rohe Mip-Ketten + pack.json für godot/scripts/dev/veg_pack.gd (veg_beet_col, Schicht 0 Seite, 1 Draufsicht), Vorschau b_*.png
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import veg_boden as VB  # noqa: E402
import veg_pack as VP  # noqa: E402
import veg_sprays as VS  # noqa: E402

OUT, SS = 512, 3
N = OUT * SS
LAUB_BLAU = .26        # Blau je Grün im Laub, dieselbe Zahl in veg_card.gdshader
HELL = 1.95            # die Blattaufnahmen sind für Pflanzen im Halbschatten abgeglichen, das Beet liegt in der Sonne
LAUB = ("nessel1", "nessel2", "nessel3", "ampfer1", "ampfer2")


class Karte:
    """Einheitsquadrat, x nach rechts, y nach oben"""

    def __init__(self):
        self.rgb, self.a = np.zeros((N, N, 3), np.float32), np.zeros((N, N), np.float32)

    def feld(self, x, y, r):
        x0, x1 = max(int((x - r) * N), 2), min(int((x + r) * N) + 1, N - 2)
        y0, y1 = max(int((1 - y - r) * N), 2), min(int((1 - y + r) * N) + 1, N)
        if x1 <= x0 or y1 <= y0:
            return None
        yy, xx = np.mgrid[y0:y1, x0:x1]
        return np.s_[y0:y1, x0:x1], (xx + .5) / N - x, 1 - (yy + .5) / N - y

    def blatt(self, bild, x, y, w, lang, kipp, ton):
        """Blatt mit dem Stielansatz bei (x, y), Spitze in Richtung w (0 = oben), kipp = Verkürzung quer zur Mittelrippe"""
        f = self.feld(x, y, lang * 1.1)
        if f is None:
            return
        sl, dx, dy = f
        v = (dx * np.sin(w) + dy * np.cos(w)) / lang
        u = (dx * np.cos(w) - dy * np.sin(w)) / (lang * kipp)
        n = bild.shape[0]
        px, py = (u * (.97 - VB.FUSS) + .5) * n, (1 - VB.FUSS - v * (.97 - VB.FUSS)) * n
        ok = (px >= 0) & (px < n - 1) & (py >= 0) & (py < n - 1)
        q = bild[np.where(ok, py, 0).astype(int), np.where(ok, px, 0).astype(int)]
        ok &= q[..., 3] > .5
        # zur Spitze heller, eine Blatthälfte liegt im Licht
        t = ton * (.72 + .38 * np.clip(v, 0, 1)) * (1 + .13 * np.sign(u))
        self.rgb[sl][ok] = (q[..., :3] * t[..., None] * HELL)[ok]
        self.a[sl][ok] = 1

    def schatten(self, x, y, r, staerke):
        f = self.feld(x, y, r)
        if f is not None:
            sl, dx, dy = f
            self.rgb[sl] *= (1 - staerke * np.clip(1.25 - np.hypot(dx, dy) / r * 1.25, 0, 1))[..., None]

    def bluete(self, rng, x, y, r, flach, w, ton):
        """Gefüllte Blüte: drei Kränze von Blütenblättern, von der Seite gesehen (flach < 1) gestaucht und um w gedreht"""
        self.schatten(x, y - r * .35, r * 1.55, .55)
        f = self.feld(x, y, r * 1.15)
        if f is None:
            return
        sl, dx, dy = f
        a, b = dx * np.cos(w) + dy * np.sin(w), (-dx * np.sin(w) + dy * np.cos(w)) / flach
        rad, win = np.hypot(a, b) / r, np.arctan2(b, a)
        for k, (n, gross, hell) in enumerate(((9, 1.0, .74), (8, .72, 1.0), (5, .40, .82))):
            ph = rng.uniform(0, 6.28)
            z = np.abs(((win + ph) * n / 6.283) % 1 - .5) * 2             # 0 in der Mitte des Blütenblatts, 1 am Rand
            rand = gross * (1 - .26 * z ** 3) * (1 + .05 * np.sin(win * 3 + ph))
            m = rad < rand
            t = hell * ton * (.45 + .55 * np.clip(rad / gross, 0, 1) ** 1.3) * (1 - .45 * z ** 4)
            self.rgb[sl][m] = 0
            self.rgb[sl][m, 2] = np.clip(t * 1.03, .41, 1)[m]
            self.a[sl][m] = 1


def abstand(rng, n, wuerfel, d):
    """Punkte mit Mindestabstand d; wuerfel() liefert einen Ort oder None"""
    out = []
    for _ in range(6000):
        p = wuerfel()
        if p is not None and all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > d * d for q in out):
            out.append(p)
            if len(out) == n:
                break
    return out


def seite(rng, blaetter):
    k = Karte()
    hoehe = lambda x: .80 * max(0.0, 1 - (abs(x) / .5) ** 2.6) ** .5       # Umriss des Polsters
    U = rng.uniform
    n = 330
    for i in range(n):
        f = i / n                                                         # hinten nach vorn
        x = U(-.40, .40)
        y = hoehe(x) * (U(.05, .98) if f < .55 else U(-.02, .84))
        w = np.arctan2(x * 1.5, y + .30) + rng.normal(0, .55)
        lang = U(.13, .21)
        ton = (.34 + .66 * f) * (.52 + .55 * y / .8) * U(.82, 1.18)
        farbe = np.float32((U(.92, 1.12), 1, U(.85, 1.1))) * ton
        k.blatt(blaetter[rng.integers(len(blaetter))], .5 + x, y, w, lang, U(.55, .95), 1.0 * farbe.mean())
    orte = abstand(rng, 34, lambda: (lambda x, t: (x, hoehe(x) * t + .02))(U(-.42, .42), 1 - .55 * U() ** 1.4), .072)
    for x, y in sorted(orte, key=lambda p: -p[1]):                        # die unteren stehen weiter vorn
        t = y / max(hoehe(x), .05)
        k.bluete(rng, .5 + x, y + .03, U(.044, .066), .50 + .40 * (1 - t) / .5, -x * .9, U(.88, 1.08))
    return k


def oben(rng, blaetter):
    k = Karte()
    U = rng.uniform
    n = 300
    for i in range(n):
        f = i / n                                                         # außen und unten zuerst
        w = U(0, 6.283)
        r = (.37 - .33 * f) * U(.6, 1.0)
        lang = U(.13, .20)
        ton = (.42 + .58 * f) * U(.80, 1.18)
        k.blatt(blaetter[rng.integers(len(blaetter))], .5 + np.sin(w) * r, .5 + np.cos(w) * r, w + rng.normal(0, .5), lang, U(.6, 1.0), ton)
    def ort():
        w, r = U(0, 6.283), np.sqrt(U()) * .40
        return np.sin(w) * r, np.cos(w) * r
    for x, y in abstand(rng, 36, ort, .096):
        k.bluete(rng, .5 + x, .5 + y, U(.044, .066), U(.86, 1.0), U(0, 3), U(.88, 1.08))
    return k


def sichern(k, name, out):
    k.rgb[..., 2] = np.where(k.rgb[..., 1] > 0, k.rgb[..., 1] * LAUB_BLAU, k.rgb[..., 2])
    a = k.a.reshape(OUT, SS, OUT, SS).mean((1, 3))
    c = (k.rgb * k.a[..., None]).reshape(OUT, SS, OUT, SS, 3).mean((1, 3)) / np.maximum(a, 1e-4)[..., None]
    i = ndimage.distance_transform_edt(a < .3, return_distances=False, return_indices=True)
    img = np.dstack([VS.lin2srgb(c[i[0], i[1]]), np.clip(a * 1.2, 0, 1)]).astype(np.float32)
    Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(f"{out}/b_{name}.png")
    open(f"{out}/veg_beet_{name}.raw", "wb").write(b"".join(m.tobytes() for m in VP.mips_leaf(img)))
    voll = a > .5
    hell = voll & (c[..., 2] > c[..., 1])
    print(f"{name}: Deckung {voll.mean():.2f}, davon Blüten {hell.sum() / voll.sum():.2f}, Laub im Mittel {np.round(c[voll & ~hell].mean(0), 3)}")


def main():
    quelle, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    atlas = np.asarray(Image.open(quelle).convert("RGBA"), np.float32) / 255
    z = VB.ZELLE
    blaetter = []
    for b in LAUB:
        i = VB.NR[b]
        q = atlas[i // 4 * z:(i // 4 + 1) * z, i % 4 * z:(i % 4 + 1) * z]
        blaetter.append(np.dstack([VS.srgb2lin(q[..., :3]), q[..., 3]]))
    rng = np.random.default_rng(8)
    sichern(seite(rng, blaetter), "seite", out)
    sichern(oben(rng, blaetter), "oben", out)
    json.dump({"veg_beet_col": dict(size=OUT, kind="bc3", layers=["veg_beet_seite.raw", "veg_beet_oben.raw"])}, open(f"{out}/pack.json", "w"), indent=1)


if __name__ == "__main__":
    main()
