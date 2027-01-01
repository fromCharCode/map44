"""Schilderblatt der Wertstoffhöfe (selbst gezeichnet): Tafeln je Abfallart, Behälternummern, Warnstreifen, Aufkleber, Hoftafel.

Aufruf: venv/bin/python tools/blender/wertstoff/schilder.py
Ausgabe: godot/assets/models/wertstoff/schilder.png (2048 x 1024). Die Lage der Felder steht in FELD und wird von bausatz.py benutzt.
Abfallarten, Öffnungszeiten und Farbgebung nach dem Abfallratgeber der Stadt und Fotos der Höfe. Die Logos der Betreiber fehlen mit Absicht.
"""
import os

from PIL import Image, ImageDraw, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.join(HIER, "..", "..", "..", "godot")
B, H = 2048, 1024
# Name -> (x, y, Breite, Höhe) in Bildpunkten. "tafel" und "nummer" sind jeweils das erste von 8 x 2 Feldern
FELD = {"tafel": (0, 0, 256, 320), "nummer": (0, 640, 256, 80), "hof": (0, 800, 700, 224), "zeit": (700, 800, 260, 224), "zeit2": (960, 800, 260, 224),
        "etikett": (1220, 800, 300, 200), "rot": (1520, 800, 100, 100), "gelb": (1520, 900, 100, 100), "warn": (1620, 800, 428, 100), "glas": (1620, 900, 214, 124),
        "papier": (1834, 900, 214, 124)}
TAFELN = [("Grünabfall", (38, 110, 46)), ("Altholz", (122, 78, 40)), ("Sperrmüll", (70, 74, 80)), ("Schrott", (52, 84, 122)), ("Pappe", (30, 92, 150)), ("Elektrogeräte", (176, 96, 20)),
          ("Bauschutt", (128, 60, 46)), ("Altkleider", (120, 40, 92)), ("15", (118, 52, 134)), ("1", (186, 30, 34)), ("3", (186, 30, 34)), ("7", (118, 52, 134)), ("Papier", (30, 92, 150)),
          ("Glas", (34, 104, 60)), ("Schadstoffe", (196, 120, 20)), ("Anmeldung", (40, 44, 50))]
NUMMERN = ["7406", "7410", "7415", "7402", "9062D", "7423", "7418", "9058D", "7431", "7409", "9071D", "7427", "7433", "9064D", "7412", "7436"]


def schrift(gr, schmal="Bold"):
    return ImageFont.truetype(os.path.join(GODOT, "assets", "fonts", "NotoSans-Condensed%s.ttf" % schmal), gr)


def mitte(d, kasten, text, farbe, gr, schmal="Bold"):
    x0, y0, x1, y1 = kasten
    while gr > 10:
        f = schrift(gr, schmal)
        b = d.textbbox((0, 0), text, font=f)
        if b[2] - b[0] <= x1 - x0:
            break
        gr -= 2
    d.text(((x0 + x1 - b[2] - b[0]) / 2, (y0 + y1 - b[3] - b[1]) / 2), text, font=f, fill=farbe)


def sinnbild(d, art, x, y, c):
    """Schlichte Sinnbilder in einem Feld von 150 x 120"""
    if art == "Grünabfall":
        d.line([(x + 75, y + 118), (x + 75, y + 30)], fill=c, width=9)
        for s in (-1, 1):
            for k in range(3):
                d.ellipse([x + 75 + s * 34 - 28, y + 8 + k * 30, x + 75 + s * 34 + 28, y + 34 + k * 30], fill=c)
    elif art == "Altholz":
        for k in range(4):
            d.polygon([(x + 8 + k * 6, y + 22 + k * 24), (x + 136 + k * 4, y + 8 + k * 26), (x + 138 + k * 4, y + 24 + k * 26), (x + 10 + k * 6, y + 38 + k * 24)], fill=c)
    elif art == "Sperrmüll":
        d.rounded_rectangle([x + 10, y + 20, x + 140, y + 80], 14, fill=c)
        d.rounded_rectangle([x, y + 56, x + 150, y + 104], 12, fill=c)
        d.rectangle([x + 14, y + 104, x + 26, y + 118], fill=c)
        d.rectangle([x + 124, y + 104, x + 136, y + 118], fill=c)
    elif art == "Schrott":
        d.ellipse([x + 4, y + 46, x + 72, y + 114], outline=c, width=9)
        d.ellipse([x + 78, y + 46, x + 146, y + 114], outline=c, width=9)
        d.line([(x + 38, y + 80), (x + 62, y + 30), (x + 104, y + 34), (x + 112, y + 80)], fill=c, width=8)
        d.line([(x + 62, y + 30), (x + 78, y + 80), (x + 104, y + 34)], fill=c, width=8)
    elif art in ("Pappe", "Papier"):
        d.polygon([(x + 75, y + 4), (x + 140, y + 30), (x + 75, y + 56), (x + 10, y + 30)], fill=c)
        d.polygon([(x + 10, y + 40), (x + 70, y + 64), (x + 70, y + 118), (x + 10, y + 92)], fill=c)
        d.polygon([(x + 140, y + 40), (x + 80, y + 64), (x + 80, y + 118), (x + 140, y + 92)], fill=c)
    elif art == "Elektrogeräte":
        d.rounded_rectangle([x + 28, y + 2, x + 122, y + 118], 8, fill=c)
        d.ellipse([x + 44, y + 40, x + 106, y + 102], fill=(255, 255, 255))
        d.ellipse([x + 56, y + 52, x + 94, y + 90], fill=c)
    elif art == "Bauschutt":
        for k, (a, b) in enumerate([(0, 82), (52, 82), (104, 82), (26, 46), (78, 46), (52, 10)]):
            d.rectangle([x + a, y + b, x + a + 46, y + b + 30], fill=c)
    elif art == "Altkleider":
        d.polygon([(x + 48, y + 6), (x + 102, y + 6), (x + 148, y + 40), (x + 126, y + 62), (x + 108, y + 48), (x + 108, y + 116), (x + 42, y + 116), (x + 42, y + 48), (x + 24, y + 62), (x + 2, y + 40)], fill=c)
    elif art == "Glas":
        d.rounded_rectangle([x + 52, y + 42, x + 98, y + 118], 10, fill=c)
        d.rectangle([x + 66, y + 2, x + 84, y + 48], fill=c)
    elif art == "Schadstoffe":
        d.polygon([(x + 75, y + 2), (x + 146, y + 116), (x + 4, y + 116)], outline=c, width=11)
        d.rectangle([x + 69, y + 42, x + 81, y + 82], fill=c)
        d.ellipse([x + 68, y + 90, x + 82, y + 104], fill=c)
    else:
        d.rounded_rectangle([x + 20, y + 6, x + 130, y + 82], 10, fill=c)
        d.polygon([(x + 50, y + 80), (x + 84, y + 80), (x + 50, y + 112)], fill=c)


def main():
    im = Image.new("RGBA", (B, H), (235, 120, 30, 0))
    d = ImageDraw.Draw(im)
    x0, y0, b, h = FELD["tafel"]
    for i, (name, farbe) in enumerate(TAFELN):
        x, y = x0 + i % 8 * b, y0 + i // 8 * h
        d.rectangle([x, y, x + b - 1, y + h - 1], fill=(240, 240, 236, 255))
        if name.isdigit():
            d.rectangle([x + 8, y + 8, x + b - 9, y + h - 9], fill=farbe + (255,))
            mitte(d, (x + 20, y + 20, x + b - 20, y + h - 20), name, (246, 246, 244, 255), 210)
        else:
            d.rectangle([x + 8, y + 214, x + b - 9, y + h - 9], fill=farbe + (255,))
            sinnbild(d, name, x + 53, y + 52, farbe + (255,))
            mitte(d, (x + 20, y + 218, x + b - 20, y + h - 14), name, (246, 246, 244, 255), 66)
    x0, y0, b, h = FELD["nummer"]
    for i, name in enumerate(NUMMERN):
        x, y = x0 + i % 8 * b, y0 + i // 8 * h
        d.rectangle([x, y, x + b - 1, y + h - 1], fill=(14, 12, 10, 0))
        mitte(d, (x + 12, y, x + b - 12, y + h), name, (14, 12, 10, 255), 82)
    # Hoftafel: weiß mit orangen Schrägstreifen links, darüber die Schrift
    x, y, b, h = FELD["hof"]
    d.rectangle([x, y, x + b - 1, y + h - 1], fill=(242, 242, 238, 255))
    for k in range(4):
        s = x + 24 + k * 40
        d.polygon([(s, y + h - 24), (s + 24, y + h - 24), (s + 84, y + 24), (s + 60, y + 24)], fill=(232, 104, 20, 255))
    mitte(d, (x + 236, y + 20, x + b - 24, y + 140), "Wertstoffhof", (24, 26, 30, 255), 116)
    mitte(d, (x + 236, y + 140, x + b - 24, y + 208), "Landeshauptstadt Dresden", (60, 64, 70, 255), 44, "SemiBold")
    for nm, zeile in (("zeit", "Mo bis Fr 7 bis 19 Uhr"), ("zeit2", "Mo bis Fr 12 bis 19 Uhr")):
        x, y, b, h = FELD[nm]
        d.rectangle([x, y, x + b - 1, y + h - 1], fill=(240, 240, 236, 255))
        d.rectangle([x + 8, y + 8, x + b - 9, y + 66], fill=(232, 104, 20, 255))
        mitte(d, (x + 16, y + 8, x + b - 16, y + 66), "Öffnungszeiten", (250, 250, 248, 255), 42)
        mitte(d, (x + 12, y + 84, x + b - 12, y + 134), zeile, (24, 26, 30, 255), 36, "SemiBold")
        mitte(d, (x + 12, y + 134, x + b - 12, y + 184), "Sa 8 bis 14 Uhr", (24, 26, 30, 255), 36, "SemiBold")
    x, y, b, h = FELD["etikett"]
    d.rectangle([x, y, x + b - 1, y + h - 1], fill=(238, 238, 232, 255))
    d.rectangle([x + 16, y + 18, x + 150, y + 74], fill=(28, 28, 30, 255))
    for k in range(5):
        d.rectangle([x + 16, y + 94 + k * 18, x + 90 + (k * 67) % 170, y + 101 + k * 18], fill=(70, 72, 76, 255))
    x, y, b, h = FELD["rot"]
    d.rectangle([x, y, x + b - 1, y + h - 1], fill=(186, 26, 30, 255))
    d.ellipse([x + 20, y + 14, x + 80, y + 74], outline=(245, 245, 245, 255), width=8)
    d.line([(x + 30, y + 24), (x + 70, y + 64)], fill=(245, 245, 245, 255), width=8)
    d.rectangle([x + 12, y + 82, x + 88, y + 90], fill=(245, 245, 245, 255))
    x, y, b, h = FELD["gelb"]
    d.rectangle([x, y, x + b - 1, y + h - 1], fill=(222, 178, 16, 255))
    d.polygon([(x + 50, y + 12), (x + 90, y + 84), (x + 10, y + 84)], outline=(12, 12, 12, 255), width=8)
    x, y, b, h = FELD["warn"]
    d.rectangle([x, y, x + b - 1, y + h - 1], fill=(236, 236, 232, 255))
    for k in range(-1, 6):
        s = x + k * 86
        d.polygon([(max(s, x), y + h - 1), (min(s + 43, x + b - 1), y + h - 1), (min(s + 143, x + b - 1), y), (max(min(s + 100, x + b - 1), x), y)], fill=(178, 20, 24, 255))
    for nm, text, farbe in (("glas", "Glas", (34, 104, 60)), ("papier", "Papier", (30, 92, 150))):
        x, y, b, h = FELD[nm]
        d.rectangle([x, y, x + b - 1, y + h - 1], fill=(240, 240, 236, 255))
        d.rectangle([x + 6, y + 6, x + b - 7, y + h - 7], outline=farbe + (255,), width=6)
        mitte(d, (x + 18, y + 10, x + b - 18, y + h - 10), text, farbe + (255,), 74)
    im.save(os.path.join(GODOT, "assets", "models", "wertstoff", "schilder.png"), optimize=True)


if __name__ == "__main__":
    main()
