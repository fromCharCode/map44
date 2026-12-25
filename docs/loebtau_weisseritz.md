# Weißeritz in Löbtau: Maße, Belege, Annahmen

Abschnitt von der Brücke Altplauen bis zur Fröbelstraße. Modelle: `tools/loebtau/weisseritz/bauten.py`, Einbau: `godot/scripts/loebtau_weisseritz.gd`.

Quellen: digitale Orthophotos vom 19.03. und 07.04.2024 und Oberflächenmodell DOM1 (GeoSN, dl-de/by-2-0), LoD2-Decks der Karte, OpenStreetMap, dazu Fotos aus Wikimedia Commons nur zur Ansicht. Es liegt kein Foto im Projekt.
Höhen sind Spielhöhen (über 112,77 m NHN).

| Bauwerk | gemessen | nach Foto | angenommen |
|---|---|---|---|
| Wernerstraße | Deckrand, Schiefe, Gehweg 6,48 | Kappe, Voute, Auflagerbank, gepflasterte Schräge, Spundwand, Geländer (2014, 2017) | Zustand der Spundwand nach 2020 |
| Oederaner Straße | Deckrand, Schiefe, Gehweg 10,52, Bett 5,2 | Geländer der anschließenden Ufermauer (2022) | Bauhöhe, Kappe, Brückengeländer |
| Würzburger Straße | Deckrand, Schiefe, Gehweg 15,59, Bett 9,8 | Stahlträger unter der Platte, Kappe, Pfosten auf der Südseite außen angeschraubt, Farbe (30.04.2024) | Zahl der inneren Träger, Auflagerbank und Kammerwand dahinter |
| Altplauen (Hofmühlenbrücke, 2007) | Deckrand, Schiefe, Gehweg 18,19, Bett 12,7 | schmale Kappe, Voute, Endpfeiler, Geländer (2008, 2019) | Maß der Voute |
| Steg Bienertstraße (Fachwerk von 1893) | Lage, Länge 25,5 m, Obergurt 17,45, Gehbahn 15,63 | Fachwerk, Endständer, Gittergeländer, Flügelmauern (2008, 2012, 2022) | Blechdicken, Querträger |
| Rohrleitungen am Steg | Lage, Oberkanten 16,15 und 16,75 | Blechmantel (2008, 2024) | Lagerböcke |
| Trennwand am Knick | Verlauf und Krone 4,75 bis 2,95 | glatter Beton, breite Krone (2019) | Abstand der Dehnfugen |
| Rohre an der Löbtauer Straße | Lage, Durchmesser, Oberkante 6,7 | keins | Lager auf dem Pfeiler |
| Rohrbrücke Emerich-Ambros-Ufer | Lage, Oberkante 7,05 | hellgrüne Vollwandträger, Quaderbelag der Böschung (2017, 2020) | Rohre zwischen den Trägern |
| Bermen | Steinanteil je 10 m und Ufer (`bett.py`), Höhe vor den Ufermauern (`senken.py`) | Bruchsteinplatten von 0,6 bis 1,2 m (2019, 2024), dichtes Ufergras und Stauden bis an die Mauer (Mai 2022 und 2024) | Fugenbild, Höhe der Halme, Artenmischung |
| Kanal am Emerich-Ambros-Ufer | heller Streifen am Böschungsfuß, 0,8 bis 1 m breit | vier Quaderreihen, Rohrgeländer oben (2017, 2020) | Länge der Quader |
| Einläufe | am Knick zwei Schächte hinter der Mauer im Luftbild | vergitterte Mündung mit vermauertem Bogen unterhalb Altplauen, zwei Rohre am Knick (2019) | Ort der Mündung unterhalb Altplauen nur nach Foto geschätzt (auf etwa 5 m), Durchmesser 1,2 m |
| Rohrbrücke südlich der Würzburger Straße | Verlauf im Luftbild, Oberkante 20,75, Bauhöhe 1,5 m aus der Schattenbreite | silbernes Rohr auf dunklem Träger (2024) | Bauart und Zahl der Stützen, Abgang am Westufer |
| Rohrbrücke bei z 1304 | Verlauf, Oberkante 17,0, Bauhöhe 1,0 bis 1,1 m aus der Schattenbreite, Oststütze samt Schatten | keins | Querschnitt, Rohre, Weststütze |
| Ufermauern | Verlauf aus OpenStreetMap, Höhe aus dem Höhenraster | rötlicher Bruchstein mit heller Abdeckung (2022, 2024), grauer neuer Bruchstein nördlich der Oederaner Straße (2024), Sandsteinquader und bemalte Betonwand südlich der Freiberger Straße, glatter Beton am Knick (2019), helle Sandsteinquader auf der Westseite nördlich der Löbtauer Straße (2017) | Grenzen der Strecken auf etwa 5 m, Muster der Bemalung ist frei erfunden |
| Infotafeln | Standorte aus OpenStreetMap (zwei Tafeln, die Gruppe an der Oederaner Straße steht in `loebtau_sued.gd`; zuletzt geprüft 2022 bis 2025) | grüner Grund, Seitenverhältnis, Aufteilung (2010) | Blickrichtung, Pfosten, Höhe über dem Boden. Text und Karte sind eigene Arbeit (`tafeln.py`), nicht der Wortlaut der echten Tafeln |

Wasserbreite: Die Kartenfläche ist auf der ganzen Strecke im Median 9,0 m breit, die dunkle Rinne im Luftbild vom Frühjahr 2024 nur 6,9 m (80 von 115 Querschnitten auswertbar, Mittel über je 6 m). Die Bermensteine reichen deshalb bis zu 1,1 m je Seite in die Kartenfläche hinein (`VORSTAND` im Skript). Im Kanal passt die Karte (6,2 gegen 5,8 m).

Gleite nördlich der Wernerstraße (z 332 bis 404): Die Sohle fällt auf rund 70 m um 1,2 m (DOM1). Beide Ufer liegen voll heller Blöcke, die Rinne ist nur 4 bis 5 m breit, etwa alle 7 m ragt eine Blockreihe hinein (Luftbild). Die Lage der einzelnen Blöcke im Wasser ist frei gewählt.
Rinne an der Freiberger Straße: Seit dem Umbau liegt vor und unter der Bismarckbrücke eine gerade, 7,4 m breite Rinne zwischen gepflasterten Bermen. Kanten bei s -1,9 und 5,5 im System der Brücke (Luftbild), Wasser 4,03 bei t 24, 3,73 bei t 12, 3,53 bei t -6 und 3,43 bei t -12, Bermen 4,43 stromauf und 4,2 zwischen den Brücken (DOM1 vom 30.11.2024). Zwischen den Brücken überströmt das Wasser eine Pflastersohle, die unter der Brücke von 2015 schräg abbricht (Foto 17.6.2.40-040453, Lage der Abbruchkante auf etwa 1 m geschätzt). Steinmaß des Pflasters 0,42 m angenommen. Der Wasserstand selbst steht in `stream_level.gd`.

Weißeritzmühlgraben: 1937 geschlossen. OpenStreetMap führt im Abschnitt keinen offenen Lauf mehr, nur zwei Reststücke an der Bienertmühle südlich von Altplauen (z 2326 bis 2545). Im Spiel erinnern die Infotafeln daran.

Ufermauern und Höhenraster: Das Bodenmodell läuft vor den senkrechten Ufermauern als Rampe aus, zwischen Altplauen und Würzburger Straße bis 7 m breit und 5 m hoch, ebenso bei z 805 bis 850 (Westufer) und z 640 bis 690 (Ostufer). Das Oberflächenmodell zeigt dort ebene Bermen von 0,3 bis 1,1 m über dem Wasser. `senken.py` trägt die Rampen ab (784 Flächen, `senken.json`). Unter geschlossenen Baumkronen, vor allem zwischen z 1780 und 2110, ist die Berme nicht messbar, dort gilt das Mittel der offenen Strecken als Annahme. Die Senkungen wirken erst mit dem Straßenbau (`Terrain._level_steps`), auch die Bodenmaske steht vorher nicht bereit. `StreamBank.survey` behält das erste Ergebnis. Deshalb läuft die Uferausstattung im Schritt `boden`, nie in `nach`: Ein früherer Aufruf stellt alle Ufermauern auf die alte Rampe und lässt Gras auf den Brücken wachsen. Prüfskripte müssen dieselbe Reihenfolge einhalten.

Brücke Löbtauer Straße: Ihr Deck fehlt in der Bodenmaske. `_unter_dem_deck` meldet die Mauerenden darunter als überbaut, damit Abdeckplatte und Rasenstreifen nicht durch den Gehweg stoßen.

Mauerlinie am Ostufer: Zwischen z 1096 und 1215 sowie z 1511 und 1592 liegt die Stützmauer aus OpenStreetMap bis 3,1 m vor der Kante, die das Höhenraster zeigt (bei z 1563 auch das Oberflächenmodell, sonst verdecken Baumkronen die Stelle). `VERSATZ` im Skript rückt sie dorthin.

Mauerkronen: An sieben Stellen dellt das Höhenraster die Krone um 1 bis 3 m ein, weil der Boden dahinter verschliffen ist (z 858 bis 926 West, weitere in `KRONEN`). Das Oberflächenmodell zeigt dort nur Baumkronen. Angenommen ist ein gerader Verlauf zwischen den ungestörten Nachbarwerten.

Böschungen: Am Kanal und beiderseits der Wernerstraße (z -110 bis 504) liegt eine grüne Decke mit Gras auf den Hängen, weil der Boden des Spiels über etwa 37 Grad nackte Erde zeigt. Auf den Fotos sind die Hänge dicht verwachsen, die Artenmischung ist Annahme. Die Westseite unter der Löbtauer Brücke (z 440 bis 485) ist im Höhenraster eine Böschung, die Karte malt dort Pflaster.

Bewuchs: Das Luftbild stammt aus dem Vorfrühling, dort zählt dürres Gras als hell. Der Steinanteil gilt deshalb nur an der Wasserkante voll, ab 1,5 m Abstand zu 40 %. Im Kanal und am Pflaster der Freiberger Straße bleibt er unverändert.

Deckenden: `enden.py` liefert Höhe, Borde und Neigung der vier Straßenbrücken für `elb_bridge_ends.gd` (`enden.json`). Die Datei wirkt, sobald sie dort unter `MORE` steht.

Bäume: Der Laserscan setzt sie unter die Spitze ihrer Krone. Kronen, die über die Ufermauer ragen, stünden sonst mitten im Bett. Ihre Stämme rücken 1,4 m hinter die Mauer (`_baeume_ans_ufer`).

Geländer auf den Ufermauern stehen nur auf den Strecken, die ein Foto zeigt (`GELAENDER` im Skript).
