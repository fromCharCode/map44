"""Holzveranden an Villen und Mietvillen, deren Denkmaleintrag eine Veranda nennt.

    python veranden.py <Kachelordner>

184 Häuser tragen das Merkmal in denkmale.json, bei 67 davon enthält LoD2 (© GeoSN, dl-de/by-2-0) einen eigenen schmalen Baukörper, der die Veranda sein kann.
Diese 67 sind einzeln mit einem freien Foto (Wikimedia Commons, nur angesehen) verglichen. TAFEL enthält die Häuser, an denen eine hölzerne Veranda zu sehen
ist oder der Eintrag Holz nennt (Vermerk "Text"). Weggelassen sind gemauerte Veranden und Häuser ohne sicheren Befund.
Aus dem Foto: Geschosse, Farbe, verglast oder offen, Austritt, gemauertes Untergeschoss. Geschätzt: Höhen in Metern, auf rund 0,5 m. Aus LoD2: Lage und Grundriss.
Ausgabe godot/assets/stadtteile/veranden.json, gelesen von veranda.gd:
Kachel -> Teilkennung -> [Geschosse, Holzfarbe, Farbe der Füllungen, Art, Unterbau m, Höhe m über Gelände (0 = Traufe der Karte),
Abschluss (0 Dach, 1 Austritt mit Geländer, 2 Dach mit verbrettertem Giebel), Farbe des Unterbaus, freie Kanten als Bitmaske]
"""
import json
import sys
from pathlib import Path

import numpy as np
import shapely

HIER = Path(__file__).resolve().parent
ROT, ZIEGEL, BRAUN, HELLBRAUN, DUNKEL, GRUEN, LAUB, MINT, GRAU, WEISS, BLAU = "#5b221f", "#8a3324", "#4a2c1f", "#7b4a2b", "#33261f", "#22473a", "#5c9455", "#c3d2c8", "#8b8a86", "#dfdcd2", "#5b6a78"
GLAS, OFFEN, OBEN, UNTEN = 0, 1, 2, 3                                   # verglast, offen, nur oben offen, nur unten offen
UNTERBAU = {"PU1000IVg6_5": "#b9a988", "PU1000CRA5_0": "#cdb991", "PU1000HPba_1": "#cfc9bd", "PU1000Ehxf_0": "#a8a08f", "PU1000Haei_2": "#d9d6c9", "PU1000Hyl5_1": "#8f8c86", "PU1000JXWs_1": "#d9d7d0", "PU1000ChJS_1": "#b09468",
            "PU1000DNtP_0": "#d8d0b8"}                                  # sonst Sandstein
TAFEL = {
    "PU1000D4xq_1": (1, ROT, "#a8793f", GLAS, 1.0, 4.6, 0),               # Seußlitzer Straße 3; 3a
    "PU1000IVg6_5": (2, DUNKEL, DUNKEL, OFFEN, 5.0, 0, 1),                # Bayreuther Straße 9, über gemauerter Bogenhalle
    "PU1000CRA5_0": (1, WEISS, "#cdb991", GLAS, 1.7, 5.4, 1),             # Elsa-Brändström-Straße 2
    "PU1000HPba_1": (2, ROT, ROT, GLAS, 1.2, 0, 0),                       # Dorotheenstraße 18
    "PU1000Ehxf_0": (1, BRAUN, BRAUN, GLAS, 5.0, 0, 0),                    # Herderstraße 1, Holz nur im Obergeschoss
    "PU1000GCho_1": (2, GRAU, GRAU, GLAS, 1.2, 0, 0),                     # Regerstraße 26
    "PU1000C0NN_1": (1, HELLBRAUN, HELLBRAUN, OFFEN, 1.4, 5.0, 1),        # Goethestraße 5
    "PU1000C0NN_2": (1, HELLBRAUN, HELLBRAUN, OFFEN, 1.4, 5.0, 1),        # Goethestraße 5
    "PU1000CJUR_1": (2, ZIEGEL, ZIEGEL, OBEN, 0.9, 0, 0),                 # Kieler Straße 20
    "PU1000ELej_0": (2, LAUB, LAUB, GLAS, 0.6, 5.8, 0),                   # August-Wagner-Straße 3
    "PU1000Cmhr_2": (2, DUNKEL, DUNKEL, OFFEN, 0.8, 0, 0),                # Reinhold-Becker-Straße 10, halb verdeckt
    "PU1000Ddpf_1": (2, "#3d3c3b", "#3d3c3b", OFFEN, 1.0, 0, 0),          # Hofmannstraße 47
    "PU1000EJtB_0": (2, GRUEN, GRUEN, OFFEN, 1.1, 0, 0),                  # Schaufußstraße 8
    "PU1000F5IL_1": (2, WEISS, WEISS, GLAS, 0.8, 0, 0),                   # Scariastraße 3, Text, Foto fast ganz verdeckt
    "PU1000F8oh_0": (2, BRAUN, BRAUN, GLAS, 1.0, 0, 0),                   # Ludwig-Hartmann-Straße 32, Text, auf dem Foto nicht zu sehen
    "PU1000GVxl_1": (1, ROT, ROT, GLAS, 0.9, 0, 0),                       # Behrischstraße 19, Text, Gartenseite
    "PU1000GxvR_0": (2, DUNKEL, DUNKEL, OFFEN, 1.6, 0, 1),                # Behrischstraße 8
    "PU1000IeEO_2": (2, HELLBRAUN, HELLBRAUN, UNTEN, 1.2, 0, 2),          # Tauscherstraße 34
    "PU1000Bces_0": (2, ROT, WEISS, GLAS, 0.5, 0, 0),                     # Sonnenleite 17
    "PU1000Frha_3": (2, "#3f7558", "#3f7558", OBEN, 0.8, 0, 0),           # Lehnertstraße 6
    "PU1000Hj9x_0": (2, DUNKEL, DUNKEL, GLAS, 0.8, 0, 2),                 # Wuttkestraße 5
    "PU1000Hyl5_1": (2, DUNKEL, DUNKEL, GLAS, 3.0, 0, 0),                 # Oskar-Pletsch-Straße 7
    "PU1000JXWs_1": (2, DUNKEL, DUNKEL, GLAS, 2.6, 0, 1),                 # Plattleite 35
    "PU1000CeJi_1": (1, BRAUN, BRAUN, OFFEN, 0.7, 4.4, 1),                # Pillnitzer Landstraße 203
    "PU1000ChJS_1": (1, WEISS, WEISS, GLAS, 3.3, 0, 1),                   # Meußlitzer Straße 1
    "PU1000Haei_2": (1, MINT, MINT, GLAS, 5.0, 8.9, 0),                   # Niederpoyritzer Straße 3
    "PU1000HshP_1": (2, ROT, ROT, GLAS, 1.2, 0, 1),                       # Österreicher Straße 16
    "PU1000Io6Y_1": (2, ROT, WEISS, GLAS, 0.9, 0, 0),                     # Liehrstraße 3
    "PU1000DNtP_0": (1, BLAU, BLAU, GLAS, 3.4, 6.6, 0),                   # Schillerstraße 5
    "P1Vq0000w1_2": (1, GRUEN, GRUEN, GLAS, 0.5, 0, 0),                   # Söbrigener Straße 2
    "PU1000GEQ5_1": (2, WEISS, WEISS, GLAS, 0.9, 0, 0),                   # Bautzner Landstraße 254
    "PU1000BBJg_0": (1, BRAUN, BRAUN, GLAS, 1.0, 4.4, 0),                 # Regerstraße 28
    "PU1000HuAL_2": (2, ROT, ROT, UNTEN, 0.7, 0, 0),                      # Prellerstraße 24
    "PU1000I5JA_1": (2, GRUEN, GRUEN, GLAS, 0.9, 7.8, 0),                 # Regerstraße 38
    "PU1000EI0R_1": (2, MINT, MINT, GLAS, 0.9, 0, 0),                     # Voglerstraße 4
    "PU1000FaUG_0": (2, ZIEGEL, ZIEGEL, OFFEN, 1.1, 0, 0),                # Polenzstraße 27
    "PU1000Ft15_1": (2, DUNKEL, DUNKEL, GLAS, 0.9, 0, 0),                 # Rißweg 33
    "PU1000Hq1V_3": (2, GRAU, WEISS, GLAS, 0.8, 0, 0),                    # Luboldtstraße 11
    "PU1000IMYQ_0": (3, ROT, ROT, OBEN, 1.2, 0, 0),                       # Eisenacher Straße 29
}


def freie_kanten(teile, b):
    """Kanten des Baukörpers, die an kein anderes Teil desselben Hauses stoßen"""
    rand = shapely.union_all([shapely.Polygon(c["rings"][0]).buffer(0) for c in teile if c is not b]).buffer(0.25)
    r = np.array(b["rings"][0])
    return sum(1 << i for i, (p, q) in enumerate(zip(r, np.roll(r, -1, axis=0)))
               if np.hypot(*(q - p)) > 0.05 and shapely.LineString([p, q]).intersection(rand).length < 0.6 * np.hypot(*(q - p)))


def main():
    soll = {"DESNAT" + k: v for k, v in TAFEL.items()}
    aus = {}
    for ordner in sorted(Path(sys.argv[1]).iterdir()):
        if not (ordner / "city.json").exists():
            continue
        je = {}
        for b in json.load(open(ordner / "city.json", encoding="utf-8"))["buildings"]:
            je.setdefault(b.get("gid", ""), []).append(b)
        for teile in je.values():
            for b in teile:
                if b["id"] in soll:
                    aus.setdefault(ordner.name, {})[b["id"]] = [*soll.pop(b["id"]), UNTERBAU.get(b["id"].removeprefix("DESNAT"), "#b0a287"), freie_kanten(teile, b)]
    ziel = HIER / "../../godot/assets/stadtteile/veranden.json"
    ziel.write_text('{"quelle":"Grundrisse LoD2: © GeoSN, dl-de/by-2-0","kachel":{\n' + ",\n".join(json.dumps(k) + ":" + json.dumps(v, separators=(",", ":")) for k, v in sorted(aus.items())) + "\n}}\n", encoding="utf-8")
    print({k: len(v) for k, v in aus.items()}, sum(map(len, aus.values())), "Veranden,", ziel.stat().st_size, "Byte; nicht gefunden:", list(soll))


if __name__ == "__main__":
    main()
