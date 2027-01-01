"""Zeichenvorrat für die Glastafeln des Hauses der Presse: 12 x 6 Tafeln, jede mit lose verstreuten, angeschnittenen Buchstaben.
Frei nachempfunden, mit den Schriften des Spiels gesetzt. Aufruf: python typo.py  ->  godot/assets/models/presse/presse_typo.png"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WURZEL = Path(__file__).resolve().parents[3]
SCHRIFT = [WURZEL / "godot/assets/fonts/NotoSerif-SemiBold.ttf", WURZEL / "godot/assets/fonts/NotoSans-CondensedBold.ttf",
           WURZEL / "tools/schrift/D-DIN.ttf", WURZEL / "tools/schrift/D-DINCondensed.ttf"]
ZEICHEN = "aabcdeeffgghkmnpqrsttuwyzßäöüABCDEFGHKMPRSTUW1234567890&?!%§.,:;„“»«()/"
SP, ZE = 12, 6
B, H = 2048 // SP, 1024 // ZE


def tafel(z):
    t = Image.new("L", (B * 2, H * 2), 0)
    for _ in range(z.randint(11, 16)):
        gr = z.choice([0.22, 0.30, 0.42, 0.55, 0.75]) * H * 2
        f = ImageFont.truetype(str(z.choice(SCHRIFT)), int(gr))
        s = "".join(z.choice(ZEICHEN) for _ in range(z.choice([1, 1, 1, 2, 3])))
        l = f.getbbox(s)
        k = Image.new("L", (l[2] - l[0] + 8, l[3] - l[1] + 8), 0)
        ImageDraw.Draw(k).text((4 - l[0], 4 - l[1]), s, font=f, fill=z.choice([255, 255, 190, 130]))
        if z.random() < 0.3:
            k = k.rotate(z.choice([90, 180, 270]), expand=True)
        if z.random() < 0.35:                                   # Ausschnitt: nur ein Streifen des Zeichens
            a = z.uniform(0.2, 0.6) * k.height
            k = k.crop((0, int(a), k.width, min(k.height, int(a + 0.45 * k.height))))
        o = (int(z.uniform(-0.15, 0.85) * t.width), int(z.uniform(-0.1, 0.8) * t.height))
        t.paste(Image.new("L", k.size, 255), o, k)
    return t.resize((B, H), Image.LANCZOS)


if __name__ == "__main__":
    z = random.Random(2003)
    bild = Image.new("L", (2048, 1024), 0)
    for j in range(ZE):
        for i in range(SP):
            q = tafel(z).resize((round(2048 * (i + 1) / SP) - round(2048 * i / SP), round(1024 * (j + 1) / ZE) - round(1024 * j / ZE)))
            bild.paste(q, (round(2048 * i / SP), round(1024 * j / ZE)))
    ziel = WURZEL / "godot/assets/models/presse/presse_typo.png"
    bild.save(ziel, optimize=True)
    print(ziel, bild.size, "mittlere Deckung %.2f" % (sum(i * n for i, n in enumerate(bild.histogram())) / 255 / 2048 / 1024))
