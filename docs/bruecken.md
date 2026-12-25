# Elbbrücken: Datenblätter und Quellen

Grundlage der Modelle unter `tools/blender/bruecken/` und `godot/assets/models/bruecken/`. Zu jedem Wert steht die
Quelle. „Gemessen“ heißt: aus amtlichen Geodaten (DOM1, DOP20, DGM1 des GeoSN, dl-de/by-2-0) oder aus Fotos mit
rückgerechneter Kamera bestimmt; die Genauigkeit liegt dann bei wenigen Dezimetern. Was nicht belegt ist, trägt den
Vermerk „angenommen“.

Koordinaten: x = Ost, −z = Nord, y = NHN − 112,77 m. Im Brückensystem ist s die Station (Norden positiv), t quer
(Osten positiv). Fotos dienten nur zum Vergleich, sie liegen nicht im Projekt und stecken in keiner Textur.

Bemalung: Alle Schriftzüge sind frei erfunden (`make_graffiti.py`, Bogen `eb_motive.png`, Maße in `motive.json`). Jedes Motiv
ist einzeln gesetzt (`bemalung.py`) mit eigener Größe, Höhe und Neigung; Anordnung und Menge folgen den Fotos. Der Bau bricht
ab, wenn ein Motiv über den Rand der Fläche ragt. Flächen, die auf Fotos sauber sind, bleiben sauber.

Entfernungsstufen: Ab 150 m ersetzt eine eigene Fernfassung (Netze `FERN_`) den Baukörper. Sie entsteht aus einem zweiten
Durchlauf desselben Bauskripts (`Kit.fern`): Kleinteile entfallen, Querschnitte und Stationen werden auf 5 cm Abweichung
ausgedünnt. Das Geländer wechselt bei 48 m auf eine Fläche, deren Deckung der Shader `eb_rods` aus Stäben, Pfosten und
Gurten berechnet, der Handlauf bei 150 m auf vier Flächen. Schutzplanken, Wandpfosten, Holme und Absperrschranken wechseln ebenfalls bei
150 m auf einfache Fernteile (Endung `_fern`, von Hand gesetzt in `balken.py` und den Bauskripten). Schutzplanken und
die Pfosten der Glaswände haben dazwischen ab 60 m eine Mittelstufe ohne Schrauben, Klemmen und Blechkanten (`_mittel`). Die
Bismarckbrücke hat nur die Geländerstufe, ihr Mauerwerk ist schon einfach genug.

Fahrbahnbelag: `eb_belag.gdshader` rechnet mit denselben Bodentexturen, Bauabschnitten, Rissen und Pfützen wie `terrain.gdshader`,
in Weltkoordinaten. Am Deckende laufen Körnung, Ton und Nässe deshalb weiter. Risse sind halb so stark wie auf der Straße.
Die Budapester Straße und die Bismarckbrücke behalten ihr Spieldeck (LoD2). Es bekommt über `ElbBridges.deck_mats` (eine Zeile in
`roads.gd`) denselben Asphalt und auf den Gehwegen die Betonplatten des Geländes; der Plattenbelag ist angenommen, kein Foto zeigt ihn.
Auf der Fahrbahn der Bismarckbrücke lagen Datenreste (ein 30 cm schmaler Gehwegkeil, drei quer stehende Bordstücke). Sie sind eingeebnet
(Feld `eben`, dieselben Rechtecke als `EBEN` in `enden.py`).

Deckenden: Der Datenbau senkt das Gelände unter jedem Deck um rund 12 cm, bis zu drei Meter über das Ende hinaus.
`elb_bridge_ends.gd` hebt Boden und Kollision dort wieder an und lässt sie in 6 bis 14 m auf die alte Höhe auslaufen. Bis 1,4 m
neben der Ecke des Decks steht der Boden auf Deckhöhe, weil das Netz über mehrere Zellen mittelt und den Rand des Gehwegs sonst
hinunterzöge. Dahinter klingt die Änderung mit 28 cm je Meter ab und endet vor tiefer liegenden Wegen, damit im Gelände keine neue
Kante entsteht. An den beiden Rampen der Budapester Straße liegt der Boden neben der Flügelmauer bis 4,4 m tiefer. Dort bleibt er,
wie er ist, und das Modell führt Kappe, Randplatte und Geländer 7 m weit auf der Mauer weiter (`Fluegel` im Bauskript, Feld `w` in
`enden.json`). Der Gehwegstreifen der Straße endet unter dieser Platte. Vor der Widerlagerwand dieser Rampen schüttete das Raster den
Boden bis unter das Deck an, dort wird er auf 3,3 m unter Deckhöhe abgetragen (Feld `vor`), das Feld `rand` begrenzt die Anhebung
auf die Tiefe der Wand. An der A 4 fällt der Gehweg neben der Ecke auf drei Metern um zwei Meter ab; Wege bis 3 m unter dem Deck
gelten dort noch als anschließend (Feld `unten`, sonst 1,2 m). Rasterzellen hinter der Kante, deren Boden über das Deck ragte, stehen
mit ihrer Obergrenze im Feld `deckel`. Kante, Höhe und Neigung des Decks und die Lage seiner Seitenränder stehen in `enden.json`. Nach dem Neubau einer Brücke, deren Deckende sich ändert, ist
`enden.py <Ordner der Kartendaten> [Brücken]` neu zu starten. Die Bordlinien der Karte enden an der Deckkante und laufen auf den letzten
drei Metern auf den Bord des Decks zu, die Bodenmaske folgt der neuen Lage. Wo keine Linie ankommt, läuft der Bord des Decks auf
1,5 bis 3 m flach aus (gestalterische Ergänzung, kein Fotobeleg). Die Breite des Gehwegs geht auf 12 m in die des Decks über,
waagerechte Gehwege bis 5,6 m Breite bleiben dabei eben. Gehwege einer Straße, die unter dem Deckende verläuft, enden am Widerlager (Budapester Straße). Am Rampenende der Molenbrücke liegt das Raster bis 0,8 m über dem
Weg, den das Oberflächenmodell (DOM1) zeigt. Dieser Buckel wird im Bereich des Auslaufs auf voller Breite abgetragen, die Flanken der
Mole bleiben. `ElbBridges.deck_y` nennt die Belagshöhe an einer Stelle, für alles, was auf dem Deck aufliegt und nicht als
Brückenstraße in den Kartendaten steht. Hafen- und Eisenbahnbrücke stehen nicht in `enden.json`, ihre Wege haben eigene Rampen im Modell. Diese enden mit gerader Kante 1 cm über dem Boden.

Fahrbahnübergänge: Eine Stahlfuge, 30 cm breit, zwei Profile mit dunklem Dehnband, liegt nur dort, wo das Luftbild sie zeigt:
auf der Waldschlößchenbrücke bündig über der Vorderkante der Widerlager, auf der Budapester Straße 8 bis 12 mm über dem Belag.
Bauart und Breite sind angenommen. An den Modellenden aller Brücken stößt Belag bündig an Belag. Für A 4, Flügelwegbrücke und
Niederwarthaer Straßenbrücke fehlt ein Beleg für die Lage, dort ist keine Fuge gebaut.

Abschnitte: Das Spiel wechselt alle 60 m einzeln zwischen Nah- und Fernfassung. `abschnitte.py` teilt deshalb alle Netze genau auf
den Abschnittsgrenzen, sonst fehlten neben einer Nahfassung bis zu 8 m der benachbarten Fernfassung. `kit.export` vergleicht nach der
Ausgabe die Dreiecke jedes Netzes mit der Datei (Zeile `VERGLEICH`).

Gleise: In der Karte endet das Brückengleis der Eisenbahnbrücke und der Bismarckbrücke zwei bis vier Meter vor dem Deckende, der Rest
folgte dem Boden unter dem Deck. `ElbBridges._split_rails` teilt solche Gleise genau an der Deckkante (Feld `tracks`).

Wandfüße: `Kit.gruenden` verlängert Wände, die über dem gezeichneten Gelände enden, bis 35 cm unter den Boden. Gemessen wird gegen
das Netz des Spiels (Eckpunkte auf ganzen Metern, Mittel der vier Rasterzellen ringsum), nicht gegen das Raster selbst.

Laternen: Eigene Maste haben nur die Flügelwegbrücke (20) und die Eisenbahnbrücke Niederwartha (10). An der Budapester Straße
stehen die Laternen der Kartendaten. An der A 4 entfällt eine Kartenlaterne der darunterliegenden Straße (s 195, t −15), ihr Kopf
ragte in den Hauptträger.

## Waldschlößchenbrücke

Bauskript `build_waldschloesschen.py`, Ursprung s = 0 im Bogenscheitel (3290,65 / −1439,07), Achse 2,44° westlich von Nord.

| Merkmal | Wert | Quelle |
|---|---|---|
| Gesamtlänge, Stromfeld | 636,10 m, 148 m | Flyer der Landeshauptstadt Dresden „Der neue Weg über die Elbe“, August 2013 |
| Breite | 24,40 m im Vorland, 28,80 m im Stromfeld (Wikipedia: 28,6 m) | Flyer |
| Fahrbahnplatte | 36 cm Stahlbeton | Flyer |
| Überbauhöhe | höchstens 2,21 m im Stromfeld, 3,11 m am Bogenfuß | Flyer; Fotos bestätigen 3,1 m am Bogenfuß und ergeben rund 2,3 m (Trog) im Scheitel |
| Querträgerform | im Bogenfeld 0,55 m unter die Tröge gezogen, im Vorland bündig mit ihnen; Kragarm mit Knick 1,4 m neben dem Trog, 0,93 m über der Unterkante | gemessen aus drei Fotos (Februar 2026, Untersicht, Abendfoto vom Neustädter Ufer) |
| Gesims | Beton, 0,79 m hoch, zwei Bänder | gemessen: 0,55 bis 0,77 m am Februarfoto, 0,82 bis 0,92 m am Abendfoto, gebaut im Mittel |
| Bogenhöhe im Scheitel | Flyer 1,70 m, aus Fotos gemessen 1,20 bis 1,40 m, gebaut 1,40 m; am Deck 2,0 m, am Fuß 1,8 m | Flyer, gemessen (Widerspruch nicht aufgelöst) |
| Bogenlinie | über dem Deck Kreis mit R = 131,9 m, Scheitel 132,54 m NHN, Mitte auf 0,05 m genau; unter dem Deck steiler und fast gerade (30° am Fuß), Beinende bei s = ±71,5. Beide Bogenebenen stehen senkrecht, 8,75 m neben der Brückenachse | Kreis aus DOM1, Beine aus dem Ausgleich über vier Seitenfotos |
| Genauigkeit der Beine | Kanten in vier Ausgleichsfotos im Mittel 0,17 m, höchstens 0,4 m neben dem Foto. Unabhängige Probe (Foto vom 1. Oktober 2021, nicht im Ausgleich): Rücken höchstens 0,28 m, Unterseite 0,28 bis 0,39 m; danach wäre das Bein bis 0,3 m dünner | Kamerarückrechnung |
| Bogenquerschnitt | trapezförmiger Stahlkasten, Rücken je Seite 0,35 m breiter als die Unterseite. Rücken 1,5 m im Scheitel, 2,1 m am Deck, 3,1 m am Fuß; Unterseite 1,4 m am Deck, 2,4 m am Fuß; unten mit Beton gefüllt | gemessen (DOP20, Untersicht, Abendfoto); Breite des Rückens am Fuß aus Unterseite und Überstand gerechnet; Füllung: structurae (Suchauszug) |
| Hänger | je Bogen acht quer gestellte Bleche in A-Form im Abstand von 10 m (s = ±5, ±15, ±25, ±35); oben 1,3 m voll, darunter zwei Stäbe, am Gehweg eine geschlossene Fußplatte | Abstand gemessen aus vier Fotos (9,84 bis 10,0 m), Zahl gezählt, Form nach `DD_Waldschlößchenbrücke_Bogen_pano` (Wikimedia Commons): Schlitz beginnt 1,27 bis 1,35 m unter dem Bogen, Fuß mindestens 1,23 m, Kopf mindestens 0,43 m breit; Blechdicke 10 cm angenommen |
| Querträger | alle 10 m im Bogenfeld, 11 bis 14 m im Vorland, zum Ende enger; zwischen Landstrebe und erster V-Stütze zwei am Neustädter, drei am Altstädter Ufer | gemessen, gezählt |
| Haupttragwerk Deck | zwei trapezförmige Stahltröge mit Kopfbolzen, Betonplatte im Verbund | Wikipedia, THIS 1/2012 |
| V-Stützen | sieben Achsen: Altstadt s = −153,8 / −221,0 / −277,8 / −321,5, Neustadt 145,5 / 206,0 / 255,5 | Ausgleich über fünf Fotos (Abendfoto, 2018, zwei vom Februar 2026, Luftbild 2024), Maßstab aus dem Bogen im DOM1; Standardabweichung 0,5 bis 1,5 m. Größte und kleinste Feldweite laut structurae (80,16 und 30,38 m) passen dazu. Die Stadt nennt vier Achsen für die Neustädter Seite, Fotos und DOP zeigen sie auf der Altstädter. Die äußerste Altstädter Achse ist um 2 m unsicher |
| Stiele der V-Stützen | quer 3,1 m breit am Kopf, 1,9 m am Fuß; Fuß längs 2,1 m, Blech in der Gabel 0,95 m über dem Fuß, 25 cm hoher Klotz auf dem Betonsockel | gemessen am Abendfoto |
| Lager | Kalottenlager aus Edelstahl unter Bogenfüßen und Stützen | KuK, Fotos |
| Fahrstreifen | 4 × 3,25 m, Geh- und Radweg je 2,35 m plus Sicherheitsstreifen | Wikipedia |
| Größte Steigung | 4,3 % | Wikipedia |
| Geländer | nach innen geneigte Doppelflachstähle auf Konsolen, neun liegende Flachstäbe, Handlauf mit Lichtleiste, Feldlänge 2,5 m, feuerverzinkt | Fotos, Flyer (Titelbild) |
| Beleuchtung | nur aus dem Handlauf: rund 8000 LED, zwölf je Meter; keine Maste. Bogen und Hänger leuchten im Streulicht der Leisten mit | Flyer, Wikipedia; Nachtfoto 6. November 2025 |
| Signalbrücken | zwei Ausleger zwischen den Bögen bei s = ±33,3, 5,3 m über der Fahrbahn; je Richtung Fahrstreifensignal, Geschwindigkeitsanzeige, Fahrstreifensignal im Abstand von 1,62 m, Kästen rund 1 m groß | gemessen aus drei Fotos. Das DOP20 zeigt sie um 2,5 m versetzt, weil hohe Bauteile dort kippen |
| Treppen | vier, Stahllauf 1,1 m über dem Bogenrücken und parallel dazu, auf kurzen Böcken; Antritt bei s = −54,0 und +54,9, ab s = ±71 Betonlauf mit Wangen | gemessen (DOP20, Februarfoto 2026) |
| Landstreben | trapezförmiger Kasten, 1,4 m hoch, Achse von s = ±75,9 am Fuß bis ±90,5 am Trog | gemessen aus fünf Fotos (±0,9 m) |
| Sockel der Bogenfüße | geglätteter Beton ohne sichtbare Schaltafelfugen, weiche Wolken, waagerechte Glättspuren, schmaler Schmutzsaum am Pflaster; Moos nur angenommen | Foto `DD_Waldschlößchenbrücke_Fuss_pano` (Wikimedia Commons) |
| Lagerblöcke der Landstreben | massiv, die schräge Stirn unter dem Lager läuft in einer Ebene bis zum Pflaster; landseitig dazwischen eine gefaltete Rippe, zu den Blöcken eine dunkle Fuge | Foto `DD_Waldschlößchenbrücke_Fuss_pano`; Fugenbreite rund 4 cm geschätzt |
| Dehnfugen | bei s = −347,0 und +288,0 über der Vorderkante der Widerlager, bündig, 30 cm breit | Lage aus dem DOP20; Bauart und Breite angenommen |
| Farbe | Stahl und Beton hellgrau, DB-Eisenglimmer angenommen | Fotos (Farbton gemittelt), Bezeichnung nicht belegt |
| Zustand | in Betrieb, Graffiti an Sockeln und Bogenfüßen, graue Übermalungen, Laufspuren unter den Fugen | Fotos 2021 bis 2026 |
| Bemalung | an den Wangen der Bogenfüße ein grüner Zug, ein blasses Silberstück, ein Kürzel und eine überrollte Stelle, an zehn Stielflächen je ein Kürzel | Foto `DD_Waldschlößchenbrücke_Fuss_pano` für Art und Menge; Verteilung auf die Füße angenommen |

Abweichungen des Modells: Die Fahrbahn folgt der Gradiente des LoD2-Modells, weil Straßen, Verkehr und Markierungen
darauf liegen. Sie verläuft bis 0,75 m tiefer als die wirkliche; der Bogen sitzt deshalb 0,55 m tiefer. Unter dem Deck läuft dieser
Versatz bis zum Fuß auf 0,10 m aus, sonst stieße das Bein auf das Pflaster. Die große
Wegweisertafel am Altstädter Gehweg fehlt, weil ihr Inhalt nicht belegt ist. Die Säulen neben der Fahrbahn sind die
Geschwindigkeitsmesser, sie kommen aus `speed_cams.gd`.

## Flügelwegbrücke

Bauskript `build_fluegelweg.py`, Ursprung (−2801,3 / −1582,2), Achse (−0,1166 / −0,9932), s nach Norden.

| Merkmal | Wert | Quelle |
|---|---|---|
| Länge, Stützweiten | 285 m; 40 / 65 / 115 / 65 m von Nord nach Süd | `data/research/bruecken.md` (B0179); Lage der Pfeiler gemessen |
| Breite | 31 m, zwei getrennte Überbauten mit Mittelfuge; Deckkanten t −16,4 / +14,6 | ebenda; gemessen (DOP20) |
| Tragwerk | Stahlverbund, je Überbau ein Stahltrog mit außen liegenden Schrägen unter der Kragplatte | ebenda, Fotos |
| Trog | oben 8,7 m, unten 5,4 m breit (Recherche: 5,25 m), Mitten t −8,25 / +6,70 | gemessen aus drei Fotos vom 4. September 2025 (Reste 1 bis 5 px) |
| Trogunterkante unter Fahrbahn | 5,10 m am Strompfeiler, 4,12 m in Strommitte, 3,47 m am Pfeiler P3, 3,25 m am Südwiderlager | gemessen, gleiche Fotos |
| Widerlager, Pfeiler | s −124,5 und 160,5; −57,5 / 57,5 / 122,5 | gemessen (DOM1, DOP20, Fotos). Die Pfeiler der alten Kartendaten (−79,8 / −14,8 / 100,2) waren falsch |
| Pfeiler | Betonscheiben mit waagerechten Schalungsnuten im Abstand von 30 cm | Fotos |
| Bemalung | Nordpfeiler zur Elbe: oben zwei blasse große Schriftzüge, unten bunte Einzelstücke; Pfeiler P3 zur Elbe ebenso, blasser; Widerlager Kaditz schwarze Kürzel, Widerlager Cotta blasse Buchstaben über kleinen Stücken | Fotos September 2025 und Juni 2022. Südpfeiler zur Elbe angenommen, die übrigen Seiten ohne Beleg und sauber |
| Farbe | dunkles Marineblau, Beton hellbeige | Fotos (Farbton gemittelt) |
| Beleuchtung | Mastleuchten auf beiden Seiten, 31 bis 32 m Abstand, rund 9,5 m hoch, LED-Köpfe | gemessen (DOP20, Fotos) |
| Sonstiges | vier weiße Stangen am Rand, am Ufer ein altes Rollenlager als Denkmal | Fotos |

## Autobahnbrücke A 4 (Dresden-Kaditz)

Bauskript `build_autobahn_a4.py`, Ursprung (−4071,58 / −2594,74), Achse (−0,9564 / 0,2921), s nach Westen, t nach Norden.

| Merkmal | Wert | Quelle |
|---|---|---|
| Länge, Stützweiten | 496 m; 55 / 73 / 130 / 73 / 68 / 56,6 / 40,4 m von Ost nach West | `data/research/bruecken.md` (B0191), Lage gemessen |
| Breite | 43,2 m zwischen den Gesimskanten | gemessen (DOP20) |
| Tragwerk | je Richtung zwei Stahlkästen, Stege t 3,60 bis 7,30 und 13,90 bis 17,60 | gemessen (sechs Fotos 2019 und 2025, Reste meist unter 2 px) |
| Trägerhöhe | 6,4 m an den Strompfeilern, 3,9 m in Strommitte, 4,08 m in den Seitenfeldern | gemessen, gleiche Fotos |
| Querverbände | Rohr mit Muffen und V-Streben zwischen den Kästen, rund alle 12,5 m | gemessen (12,2 bis 13 m) |
| Pfeiler | 43,2 m lang, rund 3,1 m dick (unsicher, 2,7 bis 5 m), gerundete Köpfe, ohne Sockelabsatz, Betonkopf 1,02 m | gemessen; Fotos |
| Mauerwerk | rötlicher, bossierter Naturstein im Wechselmauerwerk: Schichten 0,25 / 0,40 / 0,41 m im Wechsel, Steine rund 0,85 m lang, stehende Steine über zwei Schichten, helle Fugen rund 2,5 cm | gemessen am Foto vom 2. Mai 2025 (Maßstab: Betonkopf); Nahaufnahmen 2019 |
| Mittelfeld der Pfeiler | glatteres, graueres Mauerwerk von t −8,2 bis +11,8; Oberkante −3,4 / −1,7 / −1,0 (Spielhöhe) an den Pfeilern s −149,5 / −19,6 / 53,5 | gemessen aus drei Fotos, Seitenkanten auf 0,5 m gleich. An den Pfeilern s −222,3 und 121,5 nicht belegt, dort nicht gebaut |
| Bemalung | große silberne Einzelstücke am Fuß, am Kaditzer Strompfeiler zwei Reihen, am zweiten Pfeiler ein Stück über der Reihe, dazwischen freie und überrollte Stellen | Fotos 2019, 2025 und März 2026; Seiten (0, ±1), (3, −1) und (4, −1) nur in der Menge belegt, Pfeiler 4 Ostseite ohne Beleg und deshalb sauber. Schriftzüge frei erfunden |
| Westende | Reihe aus vier Rundstützen bei s 178, Widerlager bei s 219, beide schräg zur Achse (0,645 m je Meter Breite) | gemessen (Fahrbahnfuge im DOP20), Fotos |
| Ostwiderlager | stark geneigte Natursteinwand; Neigung vorn 0,55, seitlich 0,2 | Fotos, Neigung abgeschätzt |
| Glaswände | t ±18,5, 3,6 m hoch, Pfosten alle 2,22 m, Drahteinlage, Fangseile | Fotos (Höhe und Teilung gemessen) |
| Geländer | 1,30 m, waagerechte Lamellen, roter Handlauf, Pfosten alle 2,22 m | Fotos |
| Mitte | Schutzplanken auf zwei Kappen, dazwischen offener Lichtspalt | Fotos (Untersicht 2019) |
| Beleuchtung | keine | Fotos |

Nicht gebaut: die Treppe an einer Flügelwand und die Schilderbrücke am Ostende, weil ihre Lage aus den Fotos nicht
hervorgeht.

Die Kamerastandorte der beiden Fotos vom 2. Mai 2025 waren anfangs mit falscher Brennweite gerechnet (1183 statt 948
Bildpunkte auf 1280 Breite). Der freie Ausgleich mit der richtigen ergibt Trägerhöhen und Stege auf höchstens 0,08 m wie
gebaut, die Pfeilerdicke 3,3 statt 2,7 m (gebaut 3,1) und die Oberkante des äußeren Stegs 0,1 bis 0,3 m anders. Alle Pfeiler
gemeinsam rücken dabei 2 m längs; das können die Fotos nicht entscheiden, ihre Lage bleibt deshalb die aus dem DOP20.
Das alte Deck der Kartendatei hatte Stahlkästen 20 m neben der Brücke, sie sind mit ausgeblendet.

## Straßenbrücke Niederwartha

Bauskript `build_niederwartha_strasse.py`, Ursprung (−8659,70 / −5114,65), Achse (−0,2449 / −0,9696), s nach Norden.

| Merkmal | Wert | Quelle |
|---|---|---|
| Bauart | einhüftige Schrägseilbrücke, A-förmiger Betonpylon am Radebeuler Ufer, neun Seilpaare je Ebene | Wikipedia „Elbebrücken Niederwartha“, LAP, `data/research/bruecken.md` (B0058) |
| Stützweiten | südliche Vorlandbrücke 24,7 / 30,9 × 4 / 24,7 m; Strombrücke 22 / 23 / 23 / 23,5 / 192 / 82,5 m | `data/research/bruecken.md` (B0058, B0066); Pfeiler gemessen bei s −15,1 / 7,9 / 30,9 / 54,4, Pylon 246,4, Nordende 329 |
| Pylon | 77 m hoch, Knick auf y −2,95 bei t ±10,8, Riegel y −1,8 bis −4,36 | Höhe: Recherche; Form gemessen (DOM1, Fotos) |
| Querschnitt | Kanten t −6,75 / +6,65, Fahrbahn 7,3 m, Querneigung 3,73 % nach Westen | gemessen (DOM1, DOP20) |
| Hauptfeld, Seitenfeld | Stahlverbund mit weißen Randträgern; Beton mit Brettschalung | Fotos, Recherche |
| Seile | rot ummantelt, Klemmen am Überbau | Fotos |
| Schutzwand | 2,0 m Glas mit rotem Holm, davor Stahlschutzplanke, keine Gehwege | Recherche, Fotos |
| Beleuchtung | keine | Fotos |
| Bemalung | keine | Pylonbein am Radebeuler Ufer sauber (Foto `20250904_Elbbrücke_Niederwartha_021`); die Vorlandpfeiler sind auf keinem Foto nah genug zu sehen |

Fotoabgleich: Mittel 0,08 m, größte Abweichung 0,19 m (Foto 021) und 0,07 / 0,15 m (Foto 019). Unabhängige Probe mit
„Niederwartha Elbe Strassen5“ aus rund 300 m: 17 Merkmale, Mittel 0,20 m, größte 0,42 m.

## Eisenbahnbrücke Niederwartha

Bauskript `build_niederwartha_bahn.py`, Ursprung (−8673,5 / −5280,6), Achse (−0,2453 / −0,9694), s nach Norden.

| Merkmal | Wert | Quelle |
|---|---|---|
| Bauart | drei Stromfelder zu je 63,9 m aus zwei durchlaufenden Stahlhohlkästen, Vorlandfelder aus Spannbeton, auf den alten Sandsteinpfeilern | Wikipedia, `data/research/bruecken.md` (B0053), Lage gemessen |
| Pfeiler | s −109,65 / −45,9 / 18,0 / 81,5, Köpfe bei t −9,45 und 11,0; Vorland −181,3 / −157,3 / −133,3 und 105,6 / 128,4; Widerlager −204,5 / 151,8 | gemessen (DOM1, DOP20, drei Fotos) |
| Querschnitt | je Gleis ein Trog, Unterkante 2,05 m unter Schienenoberkante; Kanten t −7,70 / +8,35, Geh- und Radweg auf der Ostseite 0,33 m über den Schienen | gemessen aus Fotos |
| Pfeilerform | Sandstein, 4,6 m dick, halbrunde Köpfe, Kopfbalken aus Beton | gemessen, Fotos |
| Bemalung | ein silberner Schriftzug von 10 m Länge auf der Stromseite des rechten Uferpfeilers (s 81,5), alle anderen Pfeiler sauber | Fotos `20250904_Elbbrücke_Niederwartha_019` und `_021`; Wortlaut erfunden |
| Ausstattung | je Strompfeiler zwei Gittermaste der Oberleitung (t −6,55 und 9,15) bis y 11,6, jeder trägt den Ausleger seines Gleises; Radarausleger mit gelbem Reflektor, Schifffahrtszeichen | Fotos |
| Beleuchtung | Mastleuchten am Radweg, rund 3,6 m hoch, alle 25,6 m | Fotos |

Die Lage der Gittermaste stammt aus dem Schnitt zweier Fotos (Unsicherheit rund 0,4 m), auf den Vorlandbrücken ist die
westliche Mastreihe nur am Nordende belegt und sonst entsprechend angenommen. Die Zeichen am Überbau sind nur nach Lage
und Farbe belegt.

Fotoabgleich: Mittel 0,06 m, größte Abweichung 0,10 m (Foto 021) und 0,08 / 0,23 m (Foto 019). Unabhängige Probe mit
„Niederwartha Elbe Strassen5“ aus rund 300 m: neun Merkmale der Bahnbrücke, Mittel 0,27 m, größte Abweichung 0,37 m.

Die Gehwege der Vorlandbrücken liegen an den Enden 20 bis 45 cm über dem Bahndamm. Rampen mit höchstens 8 % führen auf den Boden
(`anschluesse` im Bauskript). Das ist eine Annahme: Im DOP20 geht der Weg am Südende in den Haltepunkt und am Nordende in einen Weg
neben dem Damm über, ein Foto dieser Stellen fehlt.

## Hafenbrücke am Alberthafen („Kleines Blaues Wunder“)

Bauskript `build_hafenbruecke.py`, Ursprung (−2173,0 / −1600,5), Achse (0,91355 / −0,40674), s vom Flügelweg zum Hafenweg,
t nach Süden zur Hafenseite.

| Merkmal | Wert | Quelle |
|---|---|---|
| Bauart | zwei eiserne Rautenfachwerke nebeneinander, Fahrbahn unten; 1894, Entwurf Claus Köpcke | Wikipedia „Hafenbrücke (Dresden)“ |
| Straßenbrücke | 77,0 × 6,8 m, hellblau, seit 2013 für Kraftfahrzeuge gesperrt, heute Elberadweg | `data/research/bruecken.md` (B0253), Wikipedia |
| Eisenbahnbrücke | 76,7 × 5,1 m, dunkelblau | `data/research/bruecken.md` (B0256), Wikipedia |
| Felder | 24 je 3,2 m, Hauptträger um 5 bzw. 3 Felder gegeneinander versetzt | ausgezählt (Foto von 2025), DOP20, DOM1 |
| Achsabstand der Hauptträger | 8,6 m und 4,8 m | gemessen (DOM1) |
| Höhen | Obergurt y 7,90, an den ersten Knoten 2,37 / 5,10 / 6,75 / 7,64; Untergurt −1,72 bis −1,09; Weg −0,60 | DOM1, Rückrechnung zweier Fotos (Rest 1 Bildpunkt) |
| Geländer | 1,30 m hoch, Pfosten alle 2,4 m, Füllung aus Wellengitter; lichte Wegbreite 4,7 m | gemessen aus Fotos |
| Durchfahrtshöhe | 4,85 m | OSM, Wikipedia |
| Beleuchtung | keine (`lit=no`) | OSM |

Annahmen ohne Beleg: Höhe der Querträger, unterer Windverband, Lager und der Untergurt der Eisenbahnbrücke (wie bei der
Straßenbrücke angesetzt). Die Rampen des Radwegs sind 15 m lang und laufen auf die Geländehöhe aus, die sie am Ende antreffen. Buckel dazwischen heben den Weg an (2 cm über der höchsten Stelle im Umkreis von 60 cm), sonst stieß das Gelände bis 17 cm durch den Asphalt. Erst auf dem letzten Meter taucht er in den Boden ein. Das LoD2-Deck lag 0,57 m zu tief (y −1,17); weil dort weder Straße noch Straßengraph
verläuft, liegt der Weg jetzt auf der gemessenen Höhe.

Fotoabgleich: neun Kanten, Mittel 0,04 m, größte 0,11 m (Elbseite, 2025). Unabhängige Probe mit dem Portalfoto von 2021:
zehn Merkmale, Mittel 0,11 m, größte 0,23 m.

## Molenbrücke Pieschen

Bauskript `build_molenbruecke.py`, Ursprung (−806,124 / −2932,753), Achse (0,42808 / 0,90374), s von der Leipziger Straße
nach Süden, s = 0 in der Mastachse, t nach Westen zur Elbe.

| Merkmal | Wert | Quelle |
|---|---|---|
| Bauart | Schrägseilbrücke für Fuß- und Radweg, luftdicht verschweißter Hohlkasten, A-förmiger Mast; EIBS, eröffnet 9. September 2010 | Wikipedia „Molenbrücke (Dresden)“, `data/research/bruecken.md` (B0272) |
| Längen | 150 m gesamt, Hauptfeld 62,35 m, Rampe 61,35 m | Wikipedia; im DOP20 nachgemessen |
| Breite | 3,7 m über alles, 3,2 m zwischen den Wangen (Recherche: 3,4 m) | gemessen (DOP20, Abstand der Wangen 3,4 m) |
| Weghöhe | y −1,48 am Widerlager, −0,08 im Scheitel bei s 27, −0,72 am Podest, −4,12 am Rampenende | gemessen (DOM1), Ausgleich durch Parabel, Rest 0,02 m |
| Mast | Spitze y 30,4 bis 30,8 (34 m über dem Pfeiler), Rohr rund 0,71 m, Knick bei y 19,75, Riegel 22,05 bis 25,9 und 19,42 bis 20,42 | Höhe: Wikipedia, DOM1; Form aus gemeinsamer Rückrechnung von vier Fotos; Mastmitte bei s −0,91 ± 0,16 am Fuß, −1,00 am Knick |
| Mastpfeiler | bauchiger Grundriss mit runden Köpfen, oben 11,4 × 3,1 m, bei y −7 13,9 × 4,0 m | Länge gemessen (vier Fotos, Rest oben bis 0,2 m, im Foto von 2010 bis 0,64 m), Dicke unten und Unterwasserteil angenommen |
| Mastfüße | 8,64 ± 0,12 m Abstand, 45° schräg zur Achse, oben fast quer | gemessen (gemeinsamer Ausgleich über vier Fotos) |
| Seile | je Seite zwei Rückhalteseile (s −24,6 / −14,3) und vier im Hauptfeld (16,7 / 26,7 / 36,8 / 46,8) | gemessen (DOP20), Köpfe aus Fotos |
| Podest | Kreis mit 3,45 m Halbmesser auf einer Rundstütze mit Trichter | gemessen (DOP20, Fotos) |
| Rampe | fünf Rundstützen: erstes Feld 12,8 m, dann fünf Felder zu 9,7 m | gemessen (vier Fotos vom anderen Elbufer und vom Hafen: 12,81 ± 0,10 und 9,68 ± 0,03 m) |
| Geländer | Edelstahlhandlauf 1,26 m über dem Weg, Doppellaschen alle 1,87 m, Seilnetz | gemessen aus Fotos |
| Beleuchtung | LED nur im südlichen, also elbseitigen Handlauf | Wikipedia |
| Bemalung | am Mastpfeiler je Längsseite ein größeres und ein kleines Stück | Foto „DD Molenbrücke 2“ von 2017 zeigt auf der Elbseite ein kleines buntes Motiv rechts unten und sonst hellen Beton; Menge und Gegenseite angenommen |

Nordende: Die Brücke beginnt in einer Öffnung der Ufermauer. Deren Vorderkante läuft schräg zur Brückenachse von (−36,5 / 4,9) nach
(−27,7 / −2,15), in der Flucht der Mauer und des Geländers (DOP20, dunkle Linie zwischen den Mauerenden, dazu die Kante im DGM1). Davor
liegt der Gehweg der Leipziger Straße. Eine frühere Fassung zog die Fläche rechtwinklig bis s −38,5 und damit auf die Fahrbahn. Belag:
Kleinpflaster wie auf dem Gehweg (Foto „Molenbrücke Dresden 3“ und ein Foto von der Leipziger Straße). Beidseits der Öffnung setzen
sich Mauer, Gesims und das grüngraue Füllstabgeländer mit breitem Holm fort (dieselben Fotos), im Modell nach Westen bis (−45,8 / 12,4)
und nach Osten bis (7,1 / −22,2); weiter außen übernimmt der Zaun der Kartendaten. Die dunkle Linie ist als Rinne gedeutet (Annahme).

Annahmen ohne Beleg: Seildurchmesser (40 und 52 mm), Dicke der Riegel, Aufbau der Übergangskonstruktion, Rohrdurchmesser der
Rampenstützen (0,55 m). Das LoD2-Deck lag bis zu 2,9 m zu tief (durchgehend y −3,03) und ist ersetzt. Die Plastik „Undine
kommt“ am Nordende gehört nicht zum Modell.

Fotoabgleich: Mast, Pfeiler und Stützenteilung stammen aus einem gemeinsamen Ausgleich über vier Fotos (Uferfoto, Hafenfoto von
2024, „DD Molenbrücke 1“ und „2“ von 2017). Rest im Mittel 0,08 / 0,19 / 0,09 / 0,16 m, größte Abweichung 0,21 / 0,65 / 0,17 /
0,34 m; das Hafenfoto ist perspektivisch entzerrt und deshalb ungenauer. Die frei gerechnete Brennweite des zweiten Fotos (1597 px)
passt zu den Aufnahmedaten (1602 px).

Unabhängige Probe der Stützen: „Molenbrücke DD“ und ein Foto vom Juli 2010 gingen nicht in den Ausgleich ein. Die Lage der Stützen
auf der geraden Rampe passt dort auf 1,4 und 0,8 Bildpunkte. Mit der früher angenommenen Teilung von 12,27 m (vier Stützen) blieben
bis zu 21 Bildpunkte Rest, sie war falsch.

## Brücke Budapester Straße

Bauskript `build_budapester.py`, Ursprung (−361,0 / 719,0), Achse (0,80295 / −0,59605), s von der Nürnberger Straße nach
Osten zum Dippoldiswalder Platz, t nach Süden. Zwei Überbauten nebeneinander (Nord, Süd) und zwei Rampen zur Ammonstraße.

| Merkmal | Wert | Quelle |
|---|---|---|
| Bauart, Bauzeit | Spannbeton, 1963 bis 1967, Planung Eckhardt Thürmer; 2010 bis 2012 saniert, seit Mai 2026 teilweise gesperrt und mit Hilfsstützen gesichert | Wikipedia „Brücke Budapester Straße“ |
| Gesamtlänge | 850 m (alle vier Überbauten zusammen), 22 Pfeiler | Wikipedia |
| Lage und Höhe der Fahrbahn | aus der Kartendatei, unverändert | LoD2 |
| Lage der Pfeiler | je Hauptbrücke neun, Süd in gleichen Feldern von 34,2 m; je Rampe zwei | gemeinsamer Ausgleich über sieben Fotos mit den Deckrändern aus dem DOM1; Süd ± 0,3 m, Nord bei s 54 und 91 ± 0,6 m, Nord westlich davon ± 1,5 bis 3 m; siehe Annahmen |
| Pfeilerform | rund, Durchmesser 2,3 m; über den Bahngleisen länglich, 2,7 × 1,2 m | gemessen aus Fotos |
| Bemalung | einzelne Stücke und Kürzel auf zwei Dritteln der runden Pfeiler, Rest sauber | Fotos Juni 2026 für Art und Menge; Verteilung angenommen |
| Untersicht | zur Mitte gewölbt, 0,43 m am Rand, 1,6 m in der Mitte, ebener Streifen 4 m; Schaltafeln 1,30 × 0,90 m | gemessen aus Fotos (Mitte dort bis 1,7 m) |
| Kappen | außen Matrizenbeton mit senkrechten Rillen, 0,56 m hoch; innen glatt, 0,60 m | gemessen aus Fotos |
| Geländer | außen Füllstäbe, innen Handlauf mit einem Holm; Feld 2 m | Fotos |
| Schutzdächer über den Gleisen | Nord innen s −150 bis −60, außen −155 bis −69; Süd innen −142 bis −57, außen −136 bis −55; 1,25 m breit | DOP20, Fotos |
| Fahrbahnübergänge | an den Enden der Überbauten, im Luftbild bei s −172,5 / 155 (Nord) und −163 / 165 (Süd) | DOP20 |
| Treppen zur Haltestelle | zwei, je drei Läufe, 16 m lang, 2,2 m breit, Podest 4,6 m | OSM (Lage, Breite), DOP20 (Läufe), Foto (Fuß) |
| Hilfsstützen | Stahltürme mit blauen Pressen: Nord s 81 und 101, Süd 88,6 und 110,4 | Fotos Juni bis August 2026, ± 2 m |
| Flügelmauern der Rampen | 7 m über das Deckende hinaus, darauf Kappe und Füllstabgeländer wie auf der Rampe, am Ende bei tiefer Böschung ein kurzes Querfeld | Höhenunterschied aus den Kartendaten; Länge, Randplatte und Querfeld angenommen, kein Fotobeleg |
| Beleuchtung | Mastleuchten im Mittelstreifen (Kartendatei), Kastenleuchten unter dem Überbau an Ammonstraße und Haltestelle | Fotos |

Abweichung vom Vorbild: Die Überbauten der Kartendatei liegen gegenüber dem DOM1 zu weit zur Mitte, der südliche um 1,4 bis
2,0 m (wahre Ränder bei t 6,4 und 21,4), der nördliche um 0,4 bis 2,2 m (wahr −21,4 und −6,2). Weil Fahrbahn und Straßengraph
daran hängen, bleibt die Decklage unverändert, und die Pfeiler stehen mittig unter diesem Deck, quer also um dasselbe Maß
neben dem Vorbild.

Fotoabgleich der Pfeiler, gerechnet mit der wahren Querlage: Süd zehn Ablesungen in sechs Fotos, Mittel 0,25 m, größte
Abweichung 0,64 m (aus 95 m Entfernung). Nord fünf Ablesungen in zwei Fotos, Mittel 0,2 m, größte 0,75 m; jeder Nordpfeiler ist
nur in einem Foto zu sehen, seine Längslage also nicht unabhängig geprüft. Der Pfeiler Nord s −87 käme im Ausgleich auf −84,3 und
stünde dann auf einem Gleis der Kartendatei; er bleibt deshalb bei −87,0. Die Brennweite ergab sich zu 885 Bildpunkten,
erwartet sind 888 (24 mm Kleinbild).

Annahmen ohne Beleg: Pfeiler Nord s −120, 17,6, 125,6 und −153 sowie Süd −139,7 und 31,3 sind über die Feldweite
ergänzt, ebenso die beiden Pfeiler je Rampe. Lager, Innenleben der Hilfsstützen, Zahl der Kastenleuchten, Aufbau der
nördlichen Treppe (wie die südliche angesetzt), Material der Widerlager am Westende. Schriftzüge an den Pfeilern sind
erfunden.

## Bismarckbrücke (Chausseehausbrücke), Weißeritz in Löbtau

Bauskript `build_bismarckbruecke.py`, Ursprung (−1801,5 / 742,3), Achse (0,9124 / 0,4094), s vom Ebertplatz nach Osten, t nach
Süden (stromauf).

| Merkmal | Wert | Quelle |
|---|---|---|
| Bauart, Baujahr | drei Segmentbögen aus Sandstein, 1837, Kulturdenkmal | `data/research/bruecken.md` (B0233), Bildbeschreibungen auf Wikimedia Commons |
| Länge zwischen den Endpostamenten | 36,1 m | DOP20 |
| Bögen | lichte Weite 9,3 / 11,1 / 9,3 m, Halbmesser 5,5 und 6,8 m, Scheitel der Laibung y 9,12 / 9,17 / 8,87 | gemeinsamer Ausgleich zweier Fotos mit Gesimshöhe und Deckbreite aus dem DOM1; gemessen 9,17 / 9,29 / 8,82, ± 0,05 m |
| Gesims | Süd 10,45 bis s 5, fallend auf 10,13 bei s 20 | DOM1 (Kachel 408_5654, Stand 30.11.2024) |
| Postamente stromab | rund 0,55 m gegen die südlichen nach Osten versetzt | DOM1 (−5,6 / 1,5 / 8,7), Fotos vereinbar |
| Pfeiler | Mitte s −6,1 und 8,0, rund 3,2 m dick; stromauf Vorlagen mit 1,62 m Halbmesser, Haube bis y 8,5 | Rückrechnung |
| Vorlagen stromab | Keil mit Pyramidenhaube | Foto von 2022 |
| Mauerwerk | stromauf Zyklopenmauerwerk, stromab Quader; Bogensteine stromauf bossiert | Fotos |
| Geländer | Gusspfosten mit Kugel alle 1,1 m, 1,39 m hoch, Rankenfelder; Postamente 1,24 und 1,96 m breit | gemessen aus Fotos |
| Medaillon | am südlichen Scheitelpostament zur Fahrbahn, Durchmesser 0,43 m | Fotos von 2013, 2014, 2020, 2025 |

Abweichung vom Vorbild: Die Breite folgt dem Deck der Kartendatei (14,2 m zwischen den Ansichten, DOM1 rund 14,6 m, Recherche 14,8 m) und
liegt damit 1,3 bis 1,9 m nördlicher als das Vorbild.
Mit im Modell liegt die Straßenbrücke von 2015 unmittelbar stromab (LoD2 `DESNATPU100025K2`): Betonplatte mit gerillter Kappe,
helles Füllstabgeländer, Pfeiler mit Natursteinfuß und Betonkopf nach dem Foto von 2022. Die Kartendatei hatte dort gemauerte
Bögen. Zahl der Pfeiler (zwei), ihre Dicke und die Plattendicke sind angenommen.

Fotoabgleich: Mittel 0,06 m, größte Abweichung 0,13 m (Foto vom November 2014) und 0,10 / 0,23 m (Foto „Brücke Löbtau Straße“).
Beide Fotos gingen in die Form ein. Unabhängige Probe mit einem dritten Foto (November 2014, Südansicht vom Ostufer, alle drei
Bögen): zehn Merkmale, Mittel 0,09 m, größte Abweichung 0,26 m (Breite des westlichen Pfeilerkopfs). Die Längslage der südlichen Postamente ist nur auf rund
0,6 m bestimmt.

Flussbett: In und vor den Seitenbögen ist die Sohle auf 4,2 gesenkt, damit dort beim Spiegel von 4,4 (DOM1, Fotos) 20 cm Wasser
stehen. Im mittleren Bogen bleibt das Bett bei rund 3,6. Die Sohlschwelle liegt laut zwei Fotos quer vor dem mittleren Bogen
bei t 8, in Wirklichkeit steht das Wasser dahinter rund 0,8 m tiefer.

Gründung: Alle Pfeiler, Widerlager und Ufermauern reichen bis y 2,4. Die tiefste Stelle der Sohle liegt nach der Senkung bei
3,29, die Einbindung beträgt also mindestens 0,89 m.

Annahmen ohne Beleg: Tiefe der Keilvorlagen, Form der Rückseiten der Postamente, Gründung. Im Geländemodell liegt unter
der Brücke statt des Flussbetts eine Böschung, die den östlichen Bogen weitgehend füllt.
