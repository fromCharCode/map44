"""Prüft die Tabelle der Stadtteilprofile: Anteile je Stadtteil vorher und nachher, dazu die Vorrangregeln.

    python pruefen.py <Zwischenordner mit bericht.json>
"""
import collections
import json
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
B = json.load(open(Path(sys.argv[1]) / "bericht.json", encoding="utf-8"))
F = {k: i for i, k in enumerate(B["feld"])}
Z = HIER.parent.parent / "godot" / "assets" / "stadtteile"
# Sollwerte aus der Fotoauswertung (Anteil an den Häusern der Bilder) für Villa, Würfelhaus, Klinker; None = dort nicht genannt
SOLL = {"Blasewitz": (65, 30, 15), "Loschwitz/Wachwitz": (65, None, 5), "Bühlau/Weißer Hirsch": (55, None, None), "davon Weißer Hirsch": (60, None, None), "Striesen-Ost": (None, 70, None), "Striesen-West": (25, 55, None), "Striesen-Süd": (15, 55, None),
        "Leipziger Vorstadt": (None, None, 35), "Pieschen-Süd": (None, 10, 10), "Pieschen-Nord/Trachenberge": (30, 10, 25), "Äußere Neustadt (Antonstadt)": (None, None, 22), "Friedrichstadt": (None, None, 15), "Löbtau-Nord": (None, 40, 20),
        "Löbtau-Süd": (None, 40, 35), "Cotta": (20, 30, 15), "Plauen": (10, 35, 10), "Trachau": (35, 20, None), "Klotzsche": (35, None, None), "Kleinzschachwitz": (35, None, None), "Laubegast": (25, None, 20), "Radeberger Vorstadt": (30, None, 10),
        "Leubnitz-Neuostra": (35, None, None), "Strehlen": (55, None, None), "Mickten": (None, None, None), "Hosterwitz/Pillnitz": (15, None, None), "Naußlitz": (15, 25, None), "Gruna": (25, None, 5)}

ALT = (1, 2, 3, 4, 5, 6, 7, 13, 14)
J = collections.defaultdict(list)
for h in B["haus"]:
    if h[F["stadtteil"]] and h[F["wohn"]]:
        J[h[F["stadtteil"]]].append(h)
        if h[F["bezirk"]] in ("Weißer Hirsch", "Loschwitz-Nordost (Rißweg)", "Loschwitz-Nordost (Am Weißen Adler)"):
            J["davon Weißer Hirsch"].append(h)
pz = lambda a, b: round(100 * a / max(b, 1))  # noqa: E731
print("| Stadtteil | Wohnhäuser | Villa vorher/nachher/Recherche | Würfelhaus v/n/R | Klinker v/n/R | Klinker am Altbau ab 3 Geschossen v/n/belegt | vor 1919 v/n | Baujahr belegt v/n | Farbe aus Profil |")
print("|---|---|---|---|---|---|---|---|---|")
for s in sorted(J, key=lambda s: -sum(h[F["era"]] != h[F["era_neu"]] for h in J[s])):
    H = J[s]
    n = len(H)
    so = SOLL.get(s, (None,) * 3)
    t = lambda q: "%d" % q if q is not None else "nicht genannt"  # noqa: E731
    sp = lambda f, w, k: "%d / %d / %s" % (pz(sum(h[F[f]] == w for h in H), n), pz(sum(h[F[f + "_neu"]] == w for h in H), n), t(so[k]))  # noqa: E731
    alt = [h for h in H if h[F["geschosse"]] >= 3 and h[F["era_neu"]] in (4, 5, 6, 7)]
    be = [h for h in alt if 1870 <= h[F["belegt"]] < 1919]
    kl = "%d / %d / %d" % (pz(sum(h[F["stil"]] == 6 for h in alt), len(alt)), pz(sum(h[F["stil_neu"]] == 6 for h in alt), len(alt)), pz(sum(bool(h[F["merkmale"]] & 2) for h in be), len(be))) if len(alt) >= 20 else "zu wenige"
    b0 = sum(bool(h[F["belegt"]]) and not (h[F["jahr"]] != h[F["jahr_neu"]] and "belegt" in h[F["quelle"]]) for h in H)
    print("| %s | %d | %s | %s | %s | %s | %d / %d %% | %d / %d %% | %d %% |" % (s, n, sp("era", 13, 0), sp("era", 5, 1), sp("stil", 6, 2), kl, pz(sum(h[F["era"]] in ALT for h in H), n), pz(sum(h[F["era_neu"]] in ALT for h in H), n), pz(b0, n), pz(sum(bool(h[F["belegt"]]) for h in H), n), pz(sum(bool(h[F["wand_neu"]]) for h in H), n)))

fehler = collections.Counter()
aend = collections.Counter()
for h in B["haus"]:
    q = h[F["quelle"]].split("+") if h[F["quelle"]] else []
    anders = (h[F["stil"]], h[F["era"]], h[F["jahr"]]) != (h[F["stil_neu"]], h[F["era_neu"]], h[F["jahr_neu"]])
    fehler["geschütztes Haus geändert"] += bool(h[F["fest"]] and (anders or h[F["wand_neu"]] or q))
    fehler["belegtes Jahr überschrieben"] += bool(h[F["belegt"]] and h[F["jahr_neu"]] != h[F["belegt"]] and h[F["jahr"]] == h[F["belegt"]])
    fehler["Profil trotz belegtem Jahr"] += bool(h[F["belegt"]] and "profil" in q and h[F["stil_neu"]] != 6)
    gem = h[F["gemessen"]] and h[F["wand_neu"]]
    aend["gemessene Farbe ersetzt, Klinkerfassade belegt"] += bool(gem and h[F["merkmale"]] & 0b1010)
    fehler["gemessene Farbe ersetzt ohne Beleg"] += bool(gem and not h[F["merkmale"]] & 0b1010)
    if anders:
        s, e = h[F["stil_neu"]], h[F["era_neu"]]
        fehler["unzulässige Verbindung von Stil und Epoche"] += (s == 6 and e not in (4, 5, 6, 7, 13)) or (s == 2) != (s == 2 and e == 11) or (e == 13 and s not in (0, 6)) or not 0 <= s <= 6 or not 1 <= e <= 15
    aend["Balkon belegt"] += h[F["balkon"]] >= 0
    for x in q:
        aend["Quelle " + x] += 1
    aend["Stil, Epoche oder Jahr anders"] += anders
    aend["Glasfassade zu Putzbau"] += "glas" in q
print("\nVorrang:", dict(fehler))
print("Änderungen:", dict(aend))
if Z.exists():
    n = 0
    k = {h[F["gid"]]: h for h in B["haus"]}
    for f in Z.glob("*_*.json"):
        t = json.loads(f.read_text(encoding="utf-8"))["h"]
        n += len(t)
        assert all(k[g][F["kachel"]] == f.stem and not k[g][F["fest"]] for g in t), f
    print("Tabellen:", n, "Einträge, jede Kennung in ihrer Kachel, kein geschütztes Haus darin")
sys.exit(1 if sum(fehler.values()) else 0)
