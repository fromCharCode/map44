"""Elbwiese in Blasewitz und Johannstadt: Mahdstreifen, feuchte Rinnen und Trittpfade nach dem städtischen Luftbild.

    python wiese.py <Luftbild 2025/26> <Luftbild 2021> <Kachelordner>

Beide Bilder decken x 3000 bis 5500, z -1400 bis -500 mit 1 Punkt je Meter ab (WMS der Landeshauptstadt Dresden, Fees none).
- Ton: Helligkeit gegen das Mittel der 70 m ringsum, aus beiden Jahrgängen, auf 2,5 m geglättet. Er steht im Grünkanal von
  assets/strasse/belag/<kachel>.json als 218 + 37 * Ton (181 bis 255). Diese Werte sind als Belag nicht vergeben, der Bodenshader färbt damit das Gras.
- Trittpfade: Die Karte führt jeden Trampelpfad 2 m breit. Im Luftbild sind es Spuren von 0,5 bis 1 m. Die Rampe in
  assets/strasse/wege/<kachel>.json wird dort auf 1,2 m verengt, der Elberadweg (Asphalt) bleibt. Schmaler geht es nicht: Zwischen zwei
  Rasterpunkten fiele die Maske unter die Hälfte, der Pfad zerfiele in Striche.
- Nordrand des Käthe-Kollwitz-Ufers: Die Platzmaske der Karte reicht 6 bis 10 m zu weit in die Wiese. Im Luftbild liegt an der Fahrbahn nur
  ein Gehweg von gut 2 m, dahinter beginnt das Gras.
"""
import base64
import io
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

W = Path(__file__).resolve().parent / "../../../godot/assets"
X0, Z0, B, H = 3000, -1400, 2500, 900
KACHELN = {"414_5656": (3000, -1800), "416_5656": (5000, -1800)}
ERDE = 3
SPUR = 0.60                    # halbe Breite eines Trittpfads
STREU = 0.075                  # so viel Helligkeitsunterschied (Anteil am Mittel) gilt als voller Ton
# Wiese zwischen Käthe-Kollwitz-Ufer und Fluss, Nordrand grob im Wasser. Die Auwiesenmaske reicht nur bis 5 m über den Wasserspiegel
WIESE = np.array([[3850, -1066], [3950, -1034], [4065, -1003], [4390, -933], [4610, -863], [4810, -768], [4910, -707], [4990, -648], [5030, -615],
                  [5090, -628], [5180, -612], [5215, -552], [5320, -462], [5350, -480], [5330, -620], [5250, -790], [5120, -930], [4860, -1090],
                  [4400, -1230], [4000, -1330], [3850, -1350]], np.int32)
X_WIESE = 3850
NORDRAND = 3620, 4985           # x, von wo bis wo
GEHWEG = 2.3                   # Meter ab Fahrbahnrand
FEIN = 4                       # Punkte je Meter für die Mittellinie der Pfade


def bild(b64):
    return np.array(Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGBA"))


def b64(im, art, **k):
    o = io.BytesIO()
    im.save(o, art, **k)
    return base64.b64encode(o.getvalue()).decode()


def nordrand(city, splat, tx, tz):
    """Zu breite Platzmaske nördlich der Uferstraße: [Fläche, die Wiese wird; Fläche mit neuer Kante; neue Platzmaske;
    Gehwege beiderseits, die durchgehend Asphalt sind]"""
    zone = np.zeros((2000, 2000), np.uint8)
    beide = zone.copy()
    for r in city["roads"]:
        if r.get("name") != "Käthe-Kollwitz-Ufer":
            continue
        p = np.array([q[:2] for q in r["pts"]], float)
        p = p[(p[:, 0] > NORDRAND[0] - 60) & (p[:, 0] < NORDRAND[1] + 60)]
        if len(p) < 2:
            continue
        for a, b in zip(p[:-1], p[1:]):
            n = np.array([b[1] - a[1], a[0] - b[0]]) / max(np.hypot(*(b - a)), 0.01)
            n *= -np.sign(n[1])
            v = (b - a) / max(np.hypot(*(b - a)), 0.01) * 2
            cv2.fillPoly(zone, [np.round(np.array([a - v, b + v, b + v + n * 19, a - v + n * 19]) - (tx, tz)).astype(np.int32)], 1)
            cv2.fillPoly(beide, [np.round(np.array([a - v - n * 19, b + v - n * 19, b + v + n * 19, a - v + n * 19]) - (tx, tz)).astype(np.int32)], 1)
    zone[:, :max(NORDRAND[0] - tx, 0)] = 0
    zone[:, max(NORDRAND[1] - tx, 0):] = 0
    weit = (cv2.distanceTransform((splat[..., 2] < 128).astype(np.uint8), cv2.DIST_L2, 5) / 2)[::2, ::2]
    platz = splat[::2, ::2, 0]
    rand = (zone > 0) & (weit > 1.2) & (platz > 0)
    neu = np.minimum(platz, np.round(255 * np.clip(0.5 + (GEHWEG - weit) * 0.5, 0, 1))).astype(np.uint8)
    gras = rand & (weit > GEHWEG)
    # Die Kennung liegt in der Karte nur auf der Wegmitte. Daneben blieben am Bord Zungen aus Kleinpflaster stehen. Der Shader nimmt die
    # Mehrheit der vier Nachbarpunkte, deshalb reicht sie auch 2,5 m unter die Fahrbahn, dort ist sie nicht zu sehen
    unter = (cv2.distanceTransform((splat[..., 2] >= 128).astype(np.uint8), cv2.DIST_L2, 5) / 2)[::2, ::2]
    asphalt = (beide > 0) & (weit > 0) & (weit < 3.5) & (splat[::2, ::2, :2].max(2) > 0) & ~(gras & (weit > GEHWEG + 1))
    asphalt |= (beide > 0) & (unter > 0) & (unter < 2.5)
    return gras, rand, np.where(rand, neu, platz), asphalt


def ton(luft, maske):
    g = cv2.GaussianBlur(cv2.imread(luft)[..., :3].astype(np.float32).mean(2), (0, 0), 1.1)
    m = maske.astype(np.float32)
    nah = cv2.GaussianBlur(g * m, (0, 0), 1.3) / np.maximum(cv2.GaussianBlur(m, (0, 0), 1.3), 0.02)
    fern = cv2.GaussianBlur(g * m, (0, 0), 35) / np.maximum(cv2.GaussianBlur(m, (0, 0), 35), 0.02)
    return (nah / np.maximum(fern, 1) - 1) / STREU


def main():
    tiles = Path(sys.argv[3])
    aue = json.loads((W / "models/vegetation/elbwiesen.json").read_text())
    maske = np.zeros((H, B), bool)
    daten = {}
    for k, (tx, tz) in KACHELN.items():
        belag = json.loads((W / f"strasse/belag/{k}.json").read_text())
        wege = json.loads((W / f"strasse/wege/{k}.json").read_text())
        be, we = bild(belag["png"]), bild(wege["webp"])
        roh = aue[k]
        au = np.array(Image.open(io.BytesIO(base64.b64decode(roh if isinstance(roh, str) else next(v for v in roh.values() if isinstance(v, str))))).convert("RGB"))
        land = cv2.resize(au[..., 2], (2000, 2000), interpolation=cv2.INTER_LINEAR) > 36
        oben = np.zeros((2000, 2000), np.uint8)
        cv2.fillPoly(oben, [WIESE - (tx, tz)], 1)
        au = (cv2.resize(au[..., 0], (2000, 2000), interpolation=cv2.INTER_LINEAR) > 110) | (oben > 0) & land
        city = json.loads((tiles / k / "city.json").read_text())
        s0 = cv2.imread(str(tiles / k / "splat0.png"), -1)
        gras, rand, platz, asphalt = nordrand(city, s0, tx, tz)
        s0 = s0[::2, ::2].copy()
        s0[..., 0] = platz
        weg = np.where(we[..., 3] > 0, we[..., 1], s0[..., 1])
        we[rand] = np.stack([np.zeros_like(platz), weg, platz, np.ones_like(platz)], 2)[rand]
        be[gras, 0] = 4                                         # Klasse Rasen
        be[gras & (be[..., 1] == 144), 1] = 0
        be[asphalt & (be[..., 1] == 0), 1] = 144
        au |= gras & (np.arange(2000)[None] + tx > X_WIESE)
        print(k, "Nordrand", int(gras.sum()), "m² Wiese statt Pflaster")
        frei = au & (s0.max(2) < 90)
        for b in city["trees"]:
            x, z = int(b[0] - tx), int(b[1] - tz)
            if 0 <= x < 2000 and 0 <= z < 2000 and frei[max(z - 9, 0):z + 9, max(x - 9, 0):x + 9].any():
                cv2.circle(au_leer := np.zeros((2000, 2000), np.uint8), (x, z), int(b[5] + 3), 1, -1)       # Krone und Schatten
                frei &= au_leer == 0
        daten[k] = (belag, wege, be, we, s0, au, frei)
        a = max(X0, tx), max(Z0, tz), min(X0 + B, tx + 2000), min(Z0 + H, tz + 2000)
        maske[a[1] - Z0:a[3] - Z0, a[0] - X0:a[2] - X0] = frei[a[1] - tz:a[3] - tz, a[0] - tx:a[2] - tx]
    t = 0.6 * ton(sys.argv[1], maske) + 0.4 * ton(sys.argv[2], maske)
    rand = cv2.GaussianBlur(maske.astype(np.float32), (0, 0), 2.5)
    t = np.clip(t, -1, 1) * np.clip(rand * 1.6 - 0.5, 0, 1)
    t[:, :120] *= np.linspace(0, 1, 120)[None]                      # zur Nachbarkachel im Westen auslaufen
    print("Wiese", int(maske.sum()), "m², Ton", np.percentile(t[maske], (5, 25, 50, 75, 95)).round(2))
    wert = np.round(218 + 36 * np.round(t * 12) / 12).astype(np.uint8)
    for k, (tx, tz) in KACHELN.items():
        belag, wege, be, we, s0, au, frei = daten[k]
        a = max(X0, tx), max(Z0, tz), min(X0 + B, tx + 2000), min(Z0 + H, tz + 2000)
        ziel = np.s_[a[1] - tz:a[3] - tz, a[0] - tx:a[2] - tx]
        teil = np.s_[a[1] - Z0:a[3] - Z0, a[0] - X0:a[2] - X0]
        g = be[..., 1].copy()
        g[g > 180] = 0
        leer = (g == 0) & (au | frei)
        voll = np.zeros((2000, 2000), np.uint8)
        voll[ziel] = np.where(maske[teil], wert[teil], 0)
        be[..., 1] = np.where(leer & (voll > 0), voll, g)
        # Trittpfade: Abstand zur Mittellinie der Wegfläche, daraus die schmale Rampe
        weg = np.where(we[..., 3] > 0, we[..., 1], s0[..., 1])
        kenn = np.where((g >= 128), (g.astype(int) - 128) // 4, 0)
        auwiese = cv2.dilate(au.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
        erde = (weg > 100) & (kenn == ERDE) & auwiese
        mitte = mittellinie(np.where(erde, weg, 0))
        d = cv2.distanceTransform((mitte == 0).astype(np.uint8), cv2.DIST_L2, 5)[FEIN // 2::FEIN, FEIN // 2::FEIN] / FEIN
        nah = (cv2.dilate(erde.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & auwiese & ((kenn == ERDE) | (kenn == 0)) & (s0[..., 2] < 60) & (s0[..., 0] < 60)
        rampe = np.clip(0.5 + (SPUR - d) * 0.5, 0, 1)
        we[..., 1] = np.where(nah, np.round(rampe * 255), we[..., 1])
        we[..., 3] = np.where(nah, np.maximum(we[..., 3], 1), we[..., 3])
        wege["webp"] = b64(Image.fromarray(we, "RGBA"), "WEBP", lossless=True, quality=100, method=6, exact=True)
        vorher = len(belag["png"])
        belag["png"] = b64(Image.fromarray(be[..., :3], "RGB"), "PNG", optimize=True)
        (W / f"strasse/belag/{k}.json").write_text(json.dumps(belag, separators=(",", ":")))
        (W / f"strasse/wege/{k}.json").write_text(json.dumps(wege, separators=(",", ":")))
        print(k, "Trittpfad", int((nah & (d < 0.5)).sum()), "m, Belag", vorher // 1024, "->", len(belag["png"]) // 1024, "KB")


def mittellinie(weg):
    """Grat des Abstands zum Wegrand, auf 25 cm genau"""
    fein = cv2.resize(weg.astype(np.float32), None, fx=FEIN, fy=FEIN, interpolation=cv2.INTER_LINEAR)
    d = cv2.distanceTransform((cv2.GaussianBlur(fein, (0, 0), 2) > 110).astype(np.uint8), cv2.DIST_L2, 5)
    return ((d > 1.5) & (d >= cv2.dilate(d, np.ones((3, 3), np.uint8)) - 0.35)).astype(np.uint8)


if __name__ == "__main__":
    main()
