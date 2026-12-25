"""Steinanteil der Bermen an der Weißeritz je 10 m und Seite.

Eingabe: Rohmessung aus dem begradigten Luftbild (GeoSN, DOP20 vom Frühjahr 2024): je 10 m Station, links und rechts jeweils
[Breite, sichtbarer Anteil, Steinanteil, Grünanteil], dazu Ort x, z. Schatten der Mauern und Brücken zählen nicht mit, dort gilt
der Wert der Nachbarn. Ausgabe: assets/models/loebtau/weisseritz/bett.json mit [x, z, links, rechts], Anteile 0 bis 1.

Aufruf: python bett.py <rohmessung.json> <ausgabe.json>
"""
import json
import sys

roh = json.load(open(sys.argv[1]))


def anteil(z, o):
    b, sicht, stein, gruen = z[o:o + 4]
    if stein is None or sicht < .3 or b < 1.0:
        return None, 0.0
    return stein / max(stein + gruen, .2) if stein + gruen > .2 else None, sicht * b


out = []
for i, z in enumerate(roh):
    r = []
    for o in (1, 5):
        su = ge = 0.0
        for d in range(12):                                # Umkreis erweitern, bis genug gemessene Fläche beisammen ist
            for j in {i - d, i + d}:
                if 0 <= j < len(roh):
                    v, g = anteil(roh[j], o)
                    if v is not None:
                        g /= 1 + d
                        su, ge = su + v * g, ge + g
            if d and ge > 9.0:
                break
        r.append(round(su / ge, 2) if ge else .5)
    out.append([z[9], z[10], *r])
json.dump(out, open(sys.argv[2], "w"), separators=(",", ":"))
print(len(out), "Punkte, links im Mittel %.2f, rechts %.2f" % tuple(sum(p[k] for p in out) / len(out) for k in (2, 3)))
