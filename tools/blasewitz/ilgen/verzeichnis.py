"""MANIFEST.json der Villa Ilgen: Inhalt, Dreiecke, Vorlagen und Annahmen je Modell. Aufruf nach dem Bau der Modelle, ohne Argumente."""
import json, os

WURZEL = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
ZIEL = os.path.join(WURZEL, "godot", "assets", "models", "blasewitz", "ilgen")
KD, JB, PA = "Kalispera Dell, CC BY 3.0", "Jörg Blobelt, CC BY-SA 4.0", "Paulae, CC BY-SA 3.0"
FOTOS = [f"{q} Dresden-Blasewitz Villa Ilgen Loschwitzer Str 37.jpg ({JB})" for q in ("20040331200DR", "20040331220DR", "20040331240DR", "20040331260DR")] + [
    "Dresden-Blasewitz, die Villa Ilgen.jpg (Dguendel, CC BY-SA 4.0)", "Loschwitzer Str 37 Dresden.jpg (Ricardalovesmonuments, CC BY-SA 4.0)",
    *[f"Loschwitzer Straße 57, Dresden ({q}).jpg ({KD})" for q in (585, 586, 587, 588, 590)], "Pavillon Loschwitzer Straße 37 Prellerstraße Blasewitz.JPG (Brücke-Osteuropa, CC0)",
    *[f"Villa Ilgen ({q}).jpg ({KD})" for q in (589, 1613, 1615, 1616, 1617, 1618, 1619, 1621, 1622, 1625)], "Villa Ilgen - Dresden -Bild 001.jpg (Lupus in Saxonia, CC BY-SA 4.0)",
    "Villa Ilgen Seitenansicht.JPG (Paulae, CC BY 3.0)", f"Villa Ilgen gesamt.jpg ({PA})", f"Vorhalle Villa Ilgen.JPG ({PA})", f"Tafel Hermann Ilgen.JPG ({PA})"]
QUELLEN = "Grundriss und Traufhöhe LoD2, Gelände DGM1, Dachaufsicht DOP: © GeoSN, dl-de/by-2-0. Bauteile nach den genannten Fotos bei Wikimedia Commons vermessen und nachgebaut, keine Bilder enthalten"
TEILE = {
    "villa_ilgen": ("villa.py", "Villa Ilgen, Loschwitzer Straße 37, 1891: Portikus mit vier kannelierten Säulen und Kompositkapitellen, Kassettendecke, Freitreppe, Fenster mit Verdachungen auf Konsolen, Vorbau mit Balustrade zur Prellerstraße, Attikageschoss mit Vasen im Osten, Schieferdach mit Oberlicht. Beide Giebel mit Relief (Garten: Siegesgöttin mit Kränzen zwischen Landbau und Krieg, Prellerstraße: thronende Landesmutter zwischen Gewerbe und Künsten), Palmettenkrönung und zwei Greifen auf Zinksockeln",
                    ["Hofseite: westliche Hälfte zwischen Tür und Eckfenstern gespiegelt, die Fotos zeigen nur den Ostteil und die Nordwestecke", "Kellerfenster der Hofseite in den Achsen der Fenster darüber",
                     "Räume hinter den Scheiben: Darstellung des Glasshaders, Vorhänge nur dort, wo Fotos sie zeigen", "Alle Personen der Reliefs sind mit langen Gewändern bekleidet ausgeführt, auch wo die Vorbilder freier gestaltet sind", "Rückseiten der Greifen und Krönungen gespiegelt oder schlicht, kein Foto zeigt sie", "Mittlere Gewichtung von Verwitterung und Farbe nach den Aufnahmen von 2004 bis 2022"]),
    "zaun_a": ("garten.py", "Eisenzaun an der Loschwitzer Straße: Sandsteinsockel, Rundstäbe mit Ring und Lanzenspitze, Pfosten mit Kugel, Schnecken und Strebe", ["Stababstand 13 cm und Zaunhöhe 1,67 m über dem Sockel am Foto geschätzt"]),
    "zaun_b": ("garten.py", "Zaun an der Ecke und am Anfang der Prellerstraße", ["Abgeschrägte Ecke mit heller Einfassung nach den Luftbildern von 2009 bis 2025, ihre Höhe und der Zaun darauf wie an den Seiten", "Lage an der Ecke bis zu 1,5 m weiter innen als im Luftbild, weil die Fahrbahn der Karte dort zu breit ist"]),
    "zaun_c": ("garten.py", "Zaun an der Prellerstraße mit verbogenen Spitzen", ["Lage der verbogenen Spitzen ungefähr"]),
    "zaun_d": ("garten.py", "Zaun an der Prellerstraße bis zum Hoftor", []),
    "tor": ("garten.py", "Tor an der Loschwitzer Straße mit drei Sandsteinpfeilern, Pforte, zwei Flügeln mit Rankenwerk, geschlossenes Mauerstück mit Bronzetafel, Fahnenmast", ["Pforte steht offen, damit der Garten zu betreten ist", "Tafel ohne lesbaren Text", "Pfeiler des Nachbarn vereinfacht"]),
    "hof": ("garten.py", "Hoftor an der Prellerstraße mit offenen Flügeln, helle Wandtafeln, Zaunstück bis zum Podest des Pavillons", ["Breite der Zufahrt 3,9 m nach dem Luftbild geschätzt", "Firmenschild weggelassen"]),
    "auffahrt": ("garten.py", "Stützmauern der angehobenen Auffahrt auf der Nordseite mit Baumrondell", ["Verlauf nach DGM1 und Luftbild 2009, Mauerwerk nach zwei Aufnahmen aus der Ferne"]),
    "pavillon": ("pavillon.py", "Dunkelroter Holzpavillon an der Prellerstraße: Stützenpaare, Gebälk mit Zahnschnitt, vier Zwerchgiebel mit gezacktem Rundbogen und Hängezapfen, Zinkdach mit geschweifter Haube und Urne, auf einem Podest aus Sandstein",
                 ["Alle vier Seiten gleich, das Foto zeigt zwei", "Lage belegt: DOP 2012 zeigt das helle Zinkdach mit vier Zwerchgiebeln bei (4878,5; -269,2), DOP 2009 halb unter Laub an derselben Stelle, Abweichung höchstens 0,5 m", "Grundmaß 4,7 m an der Traufe und Höhe aus dem Verhältnis zu Zaun und Luftbild geschätzt", "Podesthöhe nach dem Foto über dem Gehweg geschätzt", "Treppe zum Garten: kein Foto", "Innenseite der Dächer als schlichte Schalung"]),
}


# Lage in der Welt (Nullpunkt des Modells) und Gebäude der Karte, die das Modell ersetzt
LAGE = {"414_5656": [("villa_ilgen", (4852.63, 3.20, -216.88), ["DESNATPU1000IFTF"]), ("pavillon", (4878.72, 3.05, -269.52), [])] + [(n, (4850.0, 0.0, -220.0), []) for n in ("zaun_a", "zaun_b", "zaun_c", "zaun_d", "tor", "hof", "auffahrt")]}


def dreiecke(pfad):
    with open(pfad, "rb") as f:
        kopf = f.read(20)
        g = json.loads(f.read(int.from_bytes(kopf[12:16], "little")))
    return {m["name"].split("_")[-1]: sum(g["accessors"][q["indices"]]["count"] for q in m["primitives"]) // 3 for m in g["meshes"]}, sorted(m["name"] for m in g["materials"])


def main():
    with open(os.path.join(ZIEL, "modelle.json"), "w") as f:
        json.dump({k: [{"datei": d, "ort": list(o), "weg": w} for d, o, w in l if os.path.exists(os.path.join(ZIEL, d + ".glb"))] for k, l in LAGE.items()}, f, indent=1)
        f.write("\n")
    l = [{"file": "modelle.json", "inhalt": "Lage der Modelle und das ersetzte LoD2-Gebäude", "script": "tools/blasewitz/ilgen/verzeichnis.py"},
         {"file": "garten.json", "inhalt": "Wege, Bäume, Sträucher und Kübelpflanzen. ANNAHME: Arten und Größen nach Fotos von 2004 bis 2022 gemischt, Standorte nach DOP 2009 und 2025", "script": "tools/blasewitz/ilgen/garten.py"},
         {"file": "relief.png", "inhalt": "Normalen und Verschattung von Giebelreliefs, Greifen und Krönungen, aus Formfunktionen gerechnet, keine Fotos", "script": "tools/blasewitz/ilgen/bildwerk.py"}]
    for name, (skript, text, annahmen) in TEILE.items():
        pfad = os.path.join(ZIEL, name + ".glb")
        if os.path.exists(pfad):
            t, m = dreiecke(pfad)
            l.append({"file": name + ".glb", "bau": text, "tris": t, "materials": m, "script": "tools/blasewitz/ilgen/" + skript, "annahmen": annahmen, "fotos": FOTOS, "quellen": QUELLEN})
    with open(os.path.join(ZIEL, "MANIFEST.json"), "w") as f:
        json.dump(l, f, indent=1, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
