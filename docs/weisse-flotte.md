# Weiße Flotte: Schiffe, Anleger, Fahrplan

Datenblatt zu den Schiffen und Anlegern der Sächsischen Dampfschifffahrt im Spiel. Stand der Quellen: Dezember 2026.
Modelle: `tools/blender/flotte/` (Bauteile und Maße), `godot/assets/models/schiffe/` (Ergebnis).

Kürzel der Quellen:

- [W] deutschsprachige Wikipedia, Artikel zum jeweiligen Schiff (Infobox und Abschnitt zur Technik), abgerufen im Dezember 2026
- [B] Betreiberseite `saechsische-dampfschifffahrt.de/flotte/…` zum jeweiligen Schiff, abgerufen im Dezember 2026
- [P] Fahrplan 2026 des Betreibers (PDF)
- [F] Fotovermessung aus Bildern von Wikimedia Commons (Kameralage aus bekannter Schiffslänge ausgeglichen). Genauigkeit entlang des Schiffs etwa 0,1 m, in der Höhe etwa 0,1 m, quer etwa 0,2 m
- [O] OpenStreetMap
- [D] Digitales Geländemodell der Karte
- [A] Annahme, nicht belegt

## Hauptmaße

Länge, Breite, Seitenhöhe, Tiefgang (voll beladen und leer), Rad und Plätze aus [W]. Die Höhen über dem Wasserspiegel stammen aus [F].

| Schiff | Baujahr | Länge m | Breite m | über Radkästen m | Seitenhöhe m | Tiefgang m (leer) | Rad m | Schornstein m | umgelegt m | Sitzplätze / Personen |
|---|---|---|---|---|---|---|---|---|---|---|
| Stadt Wehlen | 1879 | 59,21 | 5,24 | 10,40 | 2,25 | 1,13 (0,74) | 3,00 | 10,5 | 7,5 | 271 / 419 |
| Diesbar | 1884 | 52,72 | 5,07 | 10,28 | 2,23 | 1,05 (0,69) | 3,80 | 9,6 | 5,7 | 164 / 292 |
| Meissen | 1885 | 65,67 | 5,56 | 11,17 | 2,24 | 1,08 (0,77) | 3,00 | 10,1 | 7,0 | 264 / 390 |
| Pillnitz | 1886 | 65,51 | 5,53 | 11,22 | 2,24 | 1,07 (0,79) | 3,00 | 9,7 | 6,8 | 270 / 386 |
| Krippen | 1892 | 54,64 | 4,77 | 9,95 | 2,23 | 1,11 (0,85) | 3,80 | 9,9 | 6,3 | 208 / 309 |
| Kurort Rathen | 1896 | 57,15 | 5,04 | 10,19 | 2,25 | 1,12 (0,81) | 3,50 | 10,8 | 7,4 | 256 / 385 |
| Pirna | 1898 | 57,07 | 5,04 | 10,40 | 2,25 | 1,14 (0,78) | 3,50 | 10,8 | 7,4 | 267 / 385 |
| Dresden | 1926 | 68,70 | 6,90 | 12,90 | 2,23 | 1,13 (0,80) | 3,20 | 10,9 | 7,3 | 405 / 628 |
| Leipzig | 1929 | 70,10 | 6,95 | 12,90 | 2,35 | 1,13 (0,77) | 3,20 | 11,4 | 7,7 | 452 / 673 |
| August der Starke | 1994 | 75,03 | 10,60 | – | – | – (0,95) | – | – | – | [B] nach Räumen: 144 Conference Deck, 57 Panoramabar, 48 Fine Dining, 74 Lounge, 165 Sonnendeck |
| Gräfin Cosel | 1994 | 75,03 | 10,60 | – | – | – (0,95) | – | – | – | wie August der Starke |

Abweichung der Quellen: Die Länge der Diesbar steht in der Flottenliste mit 53,5 m, im Einzelartikel mit 52,72 m. Verwendet ist der Einzelartikel, er passt zur Fotovermessung.
Schwimmlage: Im Spiel liegen die Schiffe so hoch wie auf den Fotos am Liegeplatz, also fast leer. Freibord in der Mitte (Deckskante über Wasser): Stadt Wehlen 1,62 m, Diesbar 1,55, Meissen 1,55, Pillnitz 1,53, Krippen 1,52, Kurort Rathen 1,52, Pirna 1,52, Dresden 1,47, Leipzig 1,60 m. Gegenprobe ist die Seitenhöhe abzüglich Leertiefgang aus der Tabelle, dazu rund 0,1 m Deckskante [W], [F]. Der Wert `hub` in der JSON-Datei jedes Schiffs hebt das Modell gegenüber dem Bezug der übrigen Höhenangaben an.

## Rumpf der sieben älteren Dampfer

Anstrich von der Deckskante abwärts [F], gemessen an Kurort Rathen (September 2025), Diesbar (2016) und Stadt Wehlen (September 2025), verglichen mit allen Schiffen im gleichen Licht bei der Flottenparade am 5. Mai 2024: Band mit den Fenstern bis 1,00 m, grüne Zierlinie bis 1,22 m, weißer Streifen bis 1,44 m, darunter grüner Unterwasseranstrich. Kurort Rathen und Pirna 5 cm tiefer, Krippen 8 cm höher. Zierlinie und Streifen folgen dem Deckssprung.

| Schiff | Fenster unter Deck (Breite mal Höhe, Mitte unter der Deckskante) | Laibung | Farbe der Radkästen 2024/2025 |
|---|---|---|---|
| Stadt Wehlen | einzeln, 0,70 mal 0,50 m, 0,63 m | 7 cm, sandfarben | blass |
| Diesbar | paarweise, 0,44 mal 0,44 m, 0,68 m, scharfe Ecken | 7 cm, weiß | kräftig |
| Meissen | paarweise, 0,51 mal 0,42 m, 0,60 m | 4 cm | kräftig |
| Pillnitz | paarweise, 0,45 mal 0,44 m, 0,62 m | 4 cm | etwas blasser |
| Krippen | paarweise, 0,44 mal 0,48 m, 0,61 m, scharfe Ecken | 7 cm | blass, gelblich |
| Kurort Rathen | paarweise, 0,59 mal 0,42 m, 0,63 m | 14 cm, auf Schrägaufnahmen deutlich zu sehen | am blassesten, grauer |
| Pirna | wie Kurort Rathen | 14 cm | kräftig (2016) |

Die Schürze unter dem Radkasten hat bei jedem Schiff eine eigene Form (Zahlen in `flotte_alt.py`, aus den Aufnahmen vom 5. Mai 2024): vorn senkrecht abgeschnitten bei Kurort Rathen, Krippen und Pillnitz, schräg auslaufend bei Diesbar und Stadt Wehlen, bei Meissen als flacher Bogen bis zum Bug hin. Pirna ist von Kurort Rathen übernommen [A]. Der Abweisbalken der Meissen ist grün, obwohl die Deckskante blau ist.

## Antrieb

| Schiff | Maschine und Kessel | Leistung | Quelle |
|---|---|---|---|
| Stadt Wehlen | oszillierende Zweizylinder-Verbundmaschine, 2-Flammrohr-Zylinderkessel, Heizöl | 180 PS | [W] |
| Diesbar | oszillierende Zweizylinder-Zwillingsmaschine von 1841, 2-Flammrohr-Kofferkessel, Kohle; 10 Stahlschaufeln je Rad | 110 PS | [W] |
| Meissen | oszillierende Verbundmaschine | 230 PS | [W] |
| Pillnitz | oszillierende Verbundmaschine, 11 Schaufeln je Rad | 230 PS | [W] |
| Krippen | oszillierende Zwillingsmaschine, 1-Flammrohr-Kessel | 125 bis 140 PS | [W] |
| Kurort Rathen | oszillierende Verbundmaschine, 2-Flammrohr-Zylinderkessel | 145 PS | [W] |
| Pirna | oszillierende Verbundmaschine, 2-Flammrohr-Zylinderkessel | 140 bis 145 PS | [W] |
| Dresden | schrägliegende Zweizylinder-Heißdampf-Verbundmaschine mit Lenz-Ventilsteuerung, 2-Flammrohr-Zylinderkessel, Heizöl; 9 Stahlschaufeln je Rad | 300 PS | [W] |
| Leipzig | wie Dresden | 350 PS | [W] |
| August der Starke, Gräfin Cosel | zwei Dieselmotoren zu je 340 kW | 680 kW | [W], [B] |

Fahrt: stromauf 8 bis 14 km/h, stromab 12 bis 20 km/h [W]. Im Spiel ergibt sich die Fahrt aus dem Fahrplan: 7,3 bis 9,5 km/h stromauf, 11 bis 17 km/h stromab.

## Aussehen

Lage von Fenstern, Bullaugen, Masten, Lüftern, Steuerhaus, Radkasten, Salons, Dächern und Oberdeck: [F]. Zahlen je Schiff in `schiffe.py`, `flotte_alt.py` und `salonschiff.py`.

| Schiff | Merkmale im Modell | Bildstand |
|---|---|---|
| Stadt Wehlen | sandfarbenes Rumpfband, etwas blassere Radkästen, Schürzen mit brauner Scheuerleiste, rostroter Streifen am Wasserspiegel, im weißen Bogen blaues Schiff mit Figur zwischen Lorbeerzweigen, langes Zeltdach, weißer Klappmast mit Bock auf dem Vordeck | 2024, 09/2025 |
| Diesbar | kürzestes Schiff, schmaler Fächer im schwarz gerandeten Radkastenbogen, zwei braune Scheuerhölzer, brauner Abweisbalken mit weißen Stielen, kurzer dünner Schornstein (von Hand geklappt), freiliegendes, rotbraunes Ruderblatt (2019, 2016 noch grün), das knapp aus dem Wasser ragt, offenes Vorschiff, am Bug und Heck braune Deckskante über grüner Planke, Netz nur in der oberen Hälfte der Reling, fahrbarer Steg auf dem hinteren Dach, weißer Getriebekasten an der Heckwinde | 2016, 2019, 2024 |
| Meissen | blaue Deckskante bei grünen Rumpflinien, Radkasten mit Wappen und grauroter Helmdecke, Beiboote cremefarben mit blauem Rand, langer Vordersalon (Maße unten), Oberdeck mit Zeltdach | 2019, 2024 |
| Pillnitz | Schwester der Meissen mit grünen Linien und Fächer im Bogen, lange weiße Kiste mit grünem Deckel auf dem Radkasten, Taukorb mit gelber Leine auf dem Salondach | 07/2024, 01/2025 |
| Krippen | Glattdecker ohne Oberdeck, große Räder, Fächer im Bogen, grüner Abweisbalken (2016 noch mit weißen Stielen), braune Deckskante, am Bug darunter eine grüne Planke, Namensbrett am Heckgeländer, Beiboot mit olivbraunem Rumpf | 2016, 2024 |
| Kurort Rathen | vorderer Decksalon, Fächer im Bogen, weiße Stützen am Oberdeck, cremefarbenes Beiboot, weißer Ankerausleger, braune Deckskante am Bug, unten weißer Bugmast, „RATHEN“ am Bug und „KURORT RATHEN“ am Heckbrett | 10/2024, 09/2025 |
| Pirna | Schwester der Kurort Rathen, andere Fenster- und Dachteilung, Birnbaum mit zwei Löwen im Bogen, untere Schürze sandfarben, zwei Kisten auf dem Radkasten, weißer Bugmast, brauner Ankerausleger, kein Name am Bug | 2016, 2024 |
| Dresden | größter Radkasten mit Stadtwappen und Helmdecke im Bogen, durchgehende Salons, Oberdeck mit weißem Zeltdach, grünes Schornsteinfeld mit Raute und Anker, Scheuerleiste 2026 fast schwarz (bis 2025 grün), rote Rettungsringe | 04/2023, 05/2024, 07/2026 |
| Leipzig | wie Dresden, dunkelblaue Scheuerleiste, weiße Radabweiser und Oberdeckskante, anderer Bogen und Steuerhaus, rote Rettungsringe | 2024, 2026 |
| August der Starke, Gräfin Cosel | Salonschiffe mit umlaufenden Scheiben, Bogen mit Schriftzug, Sonnendeck, Zeltdach, schwarzes Spiegelheck mit weißer Beschriftung und Trittleiste, Beiboot und Davit am Heck, schwarzes Feld zwischen zwei Pfosten mit schmal gesetztem Namen unter dem Querriegel, petrolfarbene Bänke, weiße Tische mit grauer Einlage und Theke auf dem Sonnendeck, weiße Brüstung an dessen achterem Ende, Mast umgelegt | 04/2026 (Gräfin Cosel), 07/2026 (August der Starke) |

### Vordersalon von Meissen und Pillnitz

Fenster, Tür, Stützen und Dachkante aus je einer Breitseite über die Kamera der Fotovermessung [F], Grundriss vorn aus einer zweiten Aufnahme schräg von vorn. Längsmaße ab Vorsteven, Genauigkeit längs etwa 0,1 m, quer 0,2 m.

| Bauteil | Meissen | Pillnitz |
|---|---|---|
| Stirn | bei 9,84 m, 1,9 m breit, ein breites Fenster | bei 8,49 m, 1,6 m breit, ein breites Fenster |
| schräge Flanke | 9,84 bis 11,5 m, darin das erste Fenster | 8,49 bis 9,8 m, darin das erste Fenster |
| Seitenfenster | 10,16 bis 11,40; 12,04 bis 13,47; 14,00 bis 15,35; 15,90 bis 17,33; 17,79 bis 19,22; 19,68 bis 21,13; 21,56 bis 22,44 m | 8,60 bis 9,61; 9,90 bis 11,18; 11,56 bis 12,86; 13,31 bis 14,45; 15,04 bis 16,30; 16,81 bis 18,15; 18,57 bis 19,43 m |
| Höhe der Fenster über Wasser | 2,50 bis 3,46 m | 2,34 bis 3,26 m |
| Gittertür am Radkasten | 22,47 bis 23,28 m | 19,46 bis 20,10 m |
| Stützen an der Deckskante | 11,34; 13,38; 15,44; 17,42; 19,43; 21,40; 23,42 m, weiß (2024, 2016 noch grün) | 9,06; 10,87; 12,69; 14,56; 16,43; 18,30; 20,13 m, grün |
| Dach | Stehfalzblech bis über die Bordwand, weiße Blende, Traufe 3,68 m | ebenso, Traufe 3,54 m |

Bei der Meissen passt der Dachüberstand vorn nur auf etwa 0,3 m zur zweiten Aufnahme, er folgt im Modell wie bei der Pillnitz der Deckskante [A]. Die Firstabdeckung ist für beide Schiffe zu sehen, ihre Breite geschätzt.

### Maße der Salonschiffe

Gemeinsamer Ausgleich von drei Aufnahmen [F]: August der Starke von Backbord (09/2012) und am Bug (07/2026), Gräfin Cosel von Steuerbord (2024). Mittlerer Fehler 1,4 Bildpunkte, Maßstab ist die Schiffslänge von 75,03 m. Längsmaße ab Bugspitze, Höhen über Wasser, Genauigkeit etwa 0,1 bis 0,2 m.

| Bauteil | Maß |
|---|---|
| Pfosten | 25 je Seite im Abstand von 2,26 m, der vorderste steht bei 10,7 m, Neigung 0,565 m je Meter Höhe (29 Grad) |
| Namensfeld | zwischen dem sechsten und siebten Pfosten, unten 22,0 bis 24,3 m |
| Eingangsbogen | Mitte 32,45 m, Öffnung 6,7 m breit und 2,4 m hoch |
| Steuerhaus | 23,2 bis 26,2 m, einzelne Scheiben in weißen Rahmen, Tür an der Seite |
| Vorschiffdach | grau gestrichen, graues Podest unter dem Steuerhaus (21,8 bis 27,7 m), schwarz gerahmtes Oberlicht mit First bei 33 m; Lage aus den Fotos 11 und 12 vom 12.07.2026 geschätzt, auf der Gräfin Cosel ebenso angenommen |
| Treppe zum Oberdeck | zwischen Namensfeld und Bogen, 25,9 bis 29,5 m (Lage unter dem Bogen angenommen) |
| Decks | Hauptdeck 1,8 m, Oberdeck vorn 4,3 m, Dach vorn 6,8 m, Promenade achtern 3,5 m, Sonnendeck 6,1 m |
| Ausschnitt im Schanzkleid am Bug | 5,4 bis 8,5 m, darin je Seite drei Poller |

Gleiche Pfostenabstände sind eine Annahme des Ausgleichs. Sie passt auf allen drei Aufnahmen mit Restfehlern unter 5 Bildpunkten, die meisten unter 2. Glastüren und Zeltdach liegen auf beiden Schiffen verschieden und sind je Schiff vermessen, das Zeltdach der Gräfin Cosel nur überschlägig nach zwei Aufnahmen vom April 2026.

### Unsicher oder angenommen

- Farben von 2026 sind nur für Dresden, Leipzig, August der Starke und Gräfin Cosel belegt. Alle übrigen Schiffe tragen den Anstrich der jüngsten Aufnahme (Spalte Bildstand).
- Rumpffenster der sieben älteren Dampfer: schlichte Öffnungen mit schmalem braunem Rahmen, bei Diesbar und Krippen mit scharfen, bei den übrigen mit gerundeten Ecken [F]. Die tiefe Laibung bei Kurort Rathen und Pirna ist auf Schrägaufnahmen zu sehen (2016, 2025), das Maß von 14 cm geschätzt. Bei den übrigen ist die Tiefe angenommen [A].
- Unterwasseranstrich: Der rostrote Streifen am Wasserspiegel ist bei Stadt Wehlen (2025), Diesbar (2016, 2019, 2024) und Krippen (2016, 2024) zu sehen, seine Höhe hängt von der Beladung ab.
- Dächer: Helligkeit aus dem Verhältnis zu weißen Flächen auf denselben Fotos geschätzt.
- Die Wappen sind selbst gezeichnete Vereinfachungen. Beim Wappen der Kurort Rathen ist die Lesart unsicher, die Fotos zeigen es nur klein.
- Inneneinrichtung, Unterseite des Rumpfs und Maschinenschacht sind sinngemäß ergänzt [A].
- Farbe der Beiboote von Meissen und Pillnitz sowie Zahl und Farbe der Rettungsringe je nach Aufnahme verschieden.
- Dresden 2026: Haupt- und Bugmast erscheinen auf allen Aufnahmen fast schwarz (2023 noch holzfarben) und sind so umgesetzt. Ob die schwarze Scheuerleiste auch um den Radkasten läuft, ist nicht zu sehen und so angenommen.
- Heck der älteren Dampfer: Lage des Hinterstevens aus Aufnahmen von Pirna, Kurort Rathen, Diesbar und Krippen abgeleitet, für Stadt Wehlen, Meissen und Pillnitz gleich angesetzt. Beschriftung am Heck lesbar nur bei Krippen, Diesbar und Kurort Rathen (teilweise), bei Meissen und Pirna angenommen.
- Salonschiffe: Heck und weiße Wände am Oberdeck sind nur für die Gräfin Cosel belegt, Bänke, Theke und Dachkante nur für August der Starke. Beides ist jeweils auf das Schwesterschiff übertragen [A]. Die Schiffsnummer 0580 32 20 steht nur auf August der Starke, bei der Gräfin Cosel war keine Nummer zu lesen. Das Brauereilogo neben dem Bogen der Gräfin Cosel ist Werbung und weggelassen.
- Zeltdächer: Eine Kugelleuchte ist nur bei August der Starke zu sehen (07/2026). Zahl und Lage der Leuchten sowie die Leuchten auf den Dampfern sind angenommen [A].
- Krippen: Beiboot nur auf der Steuerbordseite belegt (2024).
- Pirna: Auf einer undatierten älteren Aufnahme sind die Scheuerleisten am Radkasten aus Holz, auf den übrigen grün. Umgesetzt ist grün.
- Abweisbalken vor den Rädern: Form und Farbe nach Fotos [F], Abstand zum Rumpf und Streben angenommen [A].
- Fahrgäste an Deck sind frei verteilt, ihre Zahl folgt keiner Quelle.
- Ausschank auf dem Oberdeck der Dresden: Theke mit Edelstahlplatte, Edelstahlschrank, Kühlschrank mit Glastür, Geschirrschrank, blauer Vorhang und Zapfsäule sind auf einem Foto zu sehen ([Dresden (ship, 1926) (17).jpg](https://commons.wikimedia.org/wiki/File:Dresden_(ship,_1926)_(17).jpg)). Die Werbung darauf ist weggelassen. Länge (1,9 m), Rückseite mit Preistafel und die Übertragung auf die Leipzig sind angenommen, am Schiff wirkt er gut doppelt so lang.

Umrisse für die Berührung beim Selbststeuern: `tools/flotte/umriss.py` misst sie aus den fertigen Modellen und schreibt `umriss.json`. Nach Änderungen an Rumpf, Radkasten oder Beibooten neu aufrufen, nach Änderungen an begehbaren Decks ebenso `tools/flotte/decks.py`. Prüfung ohne Stadt: `godot/scripts/dev/dampfer_sim.gd`.

## Anlegestellen im Kartengebiet

Lage der Stege: [O] `man_made=pier`. Kaihöhe und Rampen im Kai: [D]. Aussehen: Aufnahmen vom April und Juli 2026.

| Anleger | Uferpunkt (Spiel x, z) | Ponton (Spiel x, z) | Aussehen |
|---|---|---|---|
| Terrassenufer 1 | 702,5 / −371,9 | 707,1 / −386,5 | Ponton mit weißem Häuschen und blauer Nummer |
| Terrassenufer 2 | 780,1 / −351,1 | 782,6 / −366,3 | wie 1 |
| Terrassenufer 3 | 841,6 / −341,1 | 843,5 / −356,5 | wie 1 |
| Terrassenufer 4 | 928,3 / −334,6 | 929,5 / −349,5 | wie 1 |
| Terrassenufer 5 | 1023,4 / −332,2 | 1023,7 / −347,2 | wie 1 |
| Terrassenufer 6 | 1090,2 / −334,2 | 1089,1 / −350,2 | wie 1 |
| Terrassenufer 7 | 1160,4 / −343,2 | 1156,2 / −363,2 | wie 1 |
| Terrassenufer 9 | 1256,0 / −370,8 | 1250,9 / −383,4 | wie 1 |
| Terrassenufer 10 | 1291,4 / −381,7 | 1285,9 / −395,4 | wie 1 |
| Terrassenufer 11 | 1330,5 / −398,3 | 1324,3 / −411,9 | wie 1 |
| Terrassenufer 12 | 1363,4 / −417,1 | 1357,9 / −428,5 | wie 1 |
| Terrassenufer 14 | 1441,1 / −458,6 | 1434,0 / −471,3 | wie 1 |
| Terrassenufer 15 | 1483,6 / −481,6 | 1474,7 / −494,9 | wie 1 |
| Terrassenufer 17 | 1561,0 / −530,7 | 1553,5 / −542,8 | wie 1 |
| Terrassenufer 20 | 1660,0 / −594,1 | 1651,3 / −606,8 | wie 1 |
| Blasewitz | 5598,1 / −24,7 | 5635,2 / −46,7 | dunkler Ponton mit Bühne, 31 m langer Landgang, Stützboot (April 2026) |
| Pillnitz, zwei Stege | 9948,6 / 5098,4 und 9966,1 / 5136,6 | 9926,7 / 5113,4 und 9949,9 / 5148,9 | Lage [O], Aussehen wie Blasewitz [A] |
| Radebeul | −7503,8 / −6017,1 | −7505,5 / −6001,4 | Lage [O], Aussehen wie Blasewitz [A] |
| Loschwitz | 5690,5 / −221,9 | 5667,5 / −209,2 | Lage [O], Aussehen wie Blasewitz [A]; kein Halt im Fahrplan 2026 |

Die Nummern 8, 13, 16, 18 und 19 fehlen in OpenStreetMap und im Spiel. Fähren (Johannstadt, Laubegast, Pillnitz, Gauernitz) gehören nicht zur Weißen Flotte.
Ein Ticketpavillon am Kai ist nicht belegt: Verkauft wird im Laden Georg-Treu-Platz 3 [B]. Am Kai stehen Säulen mit Abfahrten und Banner „Fahrplan & Ticket“.

Kaikante und Belag nach Aufnahmen vom Juli 2026: breite, fleckige Sandsteinplatten an der Kante, dahinter grobes Bruchsteinpflaster aus länglichen, an den Ecken gerundeten Steinen mit sehr ungleich breiten erdigen Fugen und Grasbüscheln, verzinktes Rohrgeländer 1,5 m hinter der Kante. Die Häuschen auf den Pontons sind geschlossen (weißes Trapezblech, graues Stehfalzdach), die blaue Nummer steht auf der Landseite und weiß auf blauem Feld an den Tafeln der Landgänge. Werbung auf Tafeln und Schiffen ist weggelassen.

## Liegeplätze und Fahrplan

Belegte Liegeplätze nach Fotos: Dresden 1 (2023) und 5 (2026), Gräfin Cosel 3 und August der Starke 4 (2026), Diesbar 6 (2016), Krippen 20. Im Spiel: Dresden 1, Gräfin Cosel 3, August der Starke 4, Diesbar 5, Stadt Wehlen 6, Kurort Rathen 7, Leipzig 9, Meissen 12, Pillnitz 14, Pirna 17, Krippen 20 [A]. Die Dresden steht nicht an 5, weil Brücke 6 dann wie auf dem Foto von 2026 leer bliebe und für elf Schiffe ein Platz fehlte. Alle Schiffe liegen mit dem Bug stromauf.

Steht im Spiel die Königin-Carola-Brücke von 1895 (`assets/bruecken/carola.json` vorhanden), liegt Brücke 7 unter ihrem Seitenbogen. Der Steg entfällt dann, die Kurort Rathen liegt an der Anlegestelle Loschwitz [A]. Das ist eine Folge der gewünschten historischen Brücke, kein heutiger Zustand. Die Leipzig dreht bei der Rückkehr 28 m oberhalb ihres Stegs, damit sie den Strompfeiler nicht berührt.

Lage am Ponton nach Fotos von 2006, 2016, 2023 und 2026: Der Ponton liegt am schmalen Vorschiff und endet dicht vor dem Radkasten, der dahinter zum Ufer hin vorsteht. Aus zwei vermessenen Aufnahmen der Dresden ergibt sich die Pontonmitte 19 bis 21 m hinter dem Steven, im Spiel sind es 20,1 m.

Fahrten nach dem Sommerfahrplan 2026 [P], Fahrzeiten zwischen den Halten daraus übernommen:

| Linie | Abfahrten ab Terrassenufer | im Spiel gefahren von [A] |
|---|---|---|
| 61 Schlösserfahrt (Blasewitz, Pillnitz und zurück, 3:15 h) | 10:00, 12:00, 14:00, 19:00 | Dresden, Leipzig, Dresden, Krippen |
| 72 Stadtfahrt (Blasewitz und zurück, 1:30 h) | 11:00, 13:00, 15:00, 16:00 (im Spiel legt die Pirna um 13:10 und 15:10 ab, weil sie sonst unter der Albertbrücke dem Gegenverkehr begegnet) | Gräfin Cosel, Pirna, Pirna, August der Starke |
| 12 Richtung Bad Schandau | 9:30, zurück 19:15 | Pillnitz |
| 21 Richtung Seußlitz | 9:45, zurück 18:15 | Meissen |

Welches Schiff welche Linie fährt, wechselt in Wirklichkeit. Fahrten nur an einzelnen Wochentagen (Linie 51, 52, Abendfahrten) fehlen. Die Fahrt um 19:00 findet laut Fahrplan nur an einzelnen Tagen statt, im Spiel täglich.

Kielwasser und Rauch:

- Auf den Aufnahmen fahrender Schiffe (Dresden 2010, 2021 und 2024, Diesbar 2024) ist der Schaum mäßig: ein kurzer Kamm am Vorsteven und aufgewühltes Wasser hinter den Schaufelrädern. Über dem Schornstein ist fast nichts zu sehen [F]. Umgesetzt sind zurückhaltender Schaum, eine schwache Abgasfahne und eine etwas dunklere bei der kohlegefeuerten Diesbar.
- Länge und Ausbreitung der Schaumbahnen sowie die Höhe der Wellenkämme sind angenommen [A].

Beleuchtung:

- Am Liegeplatz sind die Schiffe auf Nachtaufnahmen des Terrassenufers (zwei vor bzw. aus dem Frühjahr 2008, eine weitere ohne Datum) dunkel bis auf Strahler: Bei den Dampfern leuchten zwei Lampen von der Dachkante auf den Namenszug am Radkasten, bei den Salonschiffen zwei Lampen auf den Eingangsbogen und eine auf das Namensfeld [F]. So ist es umgesetzt. Eine Ansichtskarte von 2016 (Brück & Sohn, Nr. 33695, Aufnahmejahr nicht genannt) zeigt dasselbe Bild in der Dämmerung: warmweiß angestrahlte Bögen und Namensfelder an beiden Salonschiffen, dahinter ein Dampfer mit angestrahltem Radkasten [F]. Eine jüngere Nachtaufnahme liegt nicht vor. Ob die Strahler heute noch in Betrieb sind, ist nicht belegt.
- Salonlicht im Fahrbetrieb abends voll, am Liegeplatz schwaches Arbeitslicht, nach 23:30 Uhr nur Notbeleuchtung [A].

## Brücken

Lichte Höhen über dem Wasserspiegel aus den Brückennetzen der Karte. Der Schornstein wird umgelegt, wo weniger als 0,5 m Luft über der Mündung bliebe: Niederwartha 7 m, Flügelweg 10 m, Marienbrücken 9 m (Öffnung 22 m breit), Augustusbrücke 9 m, Albertbrücke 10,5 m, Blaues Wunder 11,3 m [O]. Die Carolabrücke von 1971 ist abgetragen und fehlt. Für die historische Carolabrücke, sofern sie im Spiel steht, gelten 9,9 m an der Kurslinie der Talfahrer, gerechnet aus den Bogenmaßen des Modells (Scheitel 11,2 m).
