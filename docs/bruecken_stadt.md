# Stadtbrücken an Weißeritz und Bahngelände: Datenblätter und Quellen

Grundlage für `godot/scripts/elb_bridges_city.gd` und die zugehörigen Skripte in `tools/blender/bruecken/`. Elbbrücken stehen
in `docs/bruecken.md`, die Innenstadt in `docs/bruecken_innenstadt.md`. „Karte“ meint die Kacheldaten des Spiels, „Luftbild“ das
Orthofoto mit 0,5 m Auflösung. „Nach Foto“ heißt: Form und Verhältnisse am Bild abgenommen, ohne Kamerarückrechnung,
Genauigkeit einige Dezimeter. „Angenommen“ ist nicht belegt.

Koordinaten: x = Ost, −z = Nord, y = NHN − 112,77 m. s läuft längs der Brücke, t quer nach rechts. Fotos dienten nur zum
Vergleich, sie liegen nicht im Projekt und stecken in keiner Textur. Titel der Bilder: Wikimedia Commons.

## Nossener Brücke

Skript `build_nossener.py`, zwei Modelle: `nossener` (Ursprung −1415 / 1111, Achse 0,8355 / 0,5494) und `nossener_zwickauer`
(Ursprung −1185 / 1327, Achse 0,594 / 0,804). s wächst nach Südosten, t > 0 ist die Südwestseite.

Stand der Darstellung: unmittelbar vor Beginn der Abbrucharbeiten im Juni 2026, vollständiges Bauwerk mit Verkehr in beiden
Richtungen auf der Südfahrbahn und gesperrter Nordfahrbahn.

Grund: Seit Juni 2026 wird der nördliche Brückenzug erneuert, geplant bis Mai 2028. Das Straßennetz der Karte kennt nur den
Verkehr auf der Südseite. Von der Baustelle selbst liegen keine Bilder vor, Abbruch und Baugerät sind deshalb nicht dargestellt.

Quellen zum Bauzustand, abgerufen am 24.12.2026, nur als Zusammenfassung von Suchtreffern und nicht im Volltext gelesen:
Pressemitteilungen der Landeshauptstadt Dresden vom August 2026 (pm_013) und Oktober 2026 (pm_011), ms-aktuell.de vom
15.10.2026, Berliner Zeitung (Artikel 10451015). Die Rohrleitungsbrücke über den Gleisen fehlt absichtlich, sie wurde nach
denselben Treffern im Herbst 2026 abgebaut.

Die Sperrung ist angenommen, ein Bild davon gibt es nicht: an allen vier Enden der Nordfahrbahn eine Reihe Absperrschranken mit
roten Warnleuchten quer über die Fahrbahn (Hauptteil s −164 und 158, Zwickauer Straße s −31 und 97), davor sieben Leitbaken
(Zeichen 605) mit gelben Warnleuchten in schräger Reihe und zwei Zeichen 250. Die Teile baut
`absperrung.py` (eine Datei `absperrung.glb` für beide Modelle), `bridge_blocks.gd` stellt sie an die Plätze aus der JSON. Sie sind
umfahrbar (`Breakables`) und halten das Spielerauto auch beim langsamen Anfahren nicht auf.

| Merkmal | Wert | Quelle |
|---|---|---|
| Ränder, Höhen, Breite | Deck 24 bis 50 m breit, Gehwege 13,8 bis 15,9 | Karte, auf den Zentimeter übernommen |
| Folge der Bauwerke | Fabrikstraße, Damm, Kraftwerksgelände, Damm, Gleise, Damm, Zwickauer Straße | Regelungsverzeichnis Unterlage 11.1 vom 17.09.2020 (Planfeststellung Nossener Brücke / Nürnberger Straße, uvp-verbund.de) mit Bau-Kilometern; dort keine Maße des Bestands |
| Rahmen Fabrikstraße | 37 m lang, Öffnung unten 34,6 m, Scheitel 4,65 m über der Straße; schräge Stiele mit dreieckiger Nische, heller Anstrich, Brettschalung in der Untersicht | Lage und Länge: Luftbild; Form nach Foto `Nossener Brücke, Überführung Fabrikstraße, Nordseite`, `Südseite, Fahrbahn Ri. Löbtau`, `Beleuchtung`; lichte Höhe am Foto geschätzt, ±0,3 m |
| Hilfsstützen | Stahlprofile auf Betonklötzen neben der Fahrbahn | nach denselben Fotos; vier Stück, Lage angenommen |
| Balkenbrücke | sechs Felder zu 18,0 m, runde Stützen 0,65 m, sieben Balken | Fugen im Luftbild; Stützenform nach Foto `Nossener Brücke, Ansicht Ri. Nürnberger Straße`; Feldzahl und Balkenzahl angenommen |
| Notunterstützung | zwei Türme aus Betonblöcken am Südrand | nach demselben Foto, Lage ±2 m |
| Stahlbrücke über den Gleisen | vier Felder, rund 22 / 36 / 36 / 25 m, blaugrüne geschweißte Kastenträger mit Vouten, quadratische Stahlstützen | Stützenreihen aus den Lücken zwischen den Gleisen der Karte abgeleitet; Form und Farbe nach Foto `Nossener Brücke Dresden 1` bis `3`; fünf Träger angenommen |
| Schutzdächer | helle Platten außen am Geländerfuß über den Fahrleitungen | Lage nach Luftbild, Form nach Foto |
| Mauern | Sandstein im Wechselmauerwerk, glatte Eckquader | nach den Fotos der Treppenaufgänge |
| Freitreppen | drei am Hauptteil, zwei an der Zwickauer Straße, 3 m breit, Wange mit Stabgeländer | Lage: OpenStreetMap und Luftbild; Form nach Foto; Zahl der Läufe nach Länge und Höhe gerechnet |
| Rahmen Zwickauer Straße | 36 m lang, Öffnung 29 m, Scheitel 6,65 m über der Straße, untere 2,2 m heller Schutzanstrich mit Kürzeln | Lage: Luftbild; Form nach Foto `Überführung Zwickauer Straße, Nordostseite` und `Südwestseite`; Kürzel sind eigene Motive |
| Geländer | 1,1 m, Pfosten alle 3,0 m, Flachstäbe alle 0,2 m, breiter Holm, blaugrau | Teilung am Foto gezählt |
| Mittelwand, Schutzplanken | Betonwand 0,81 m, Planken vor den Radwegen | nach Foto; die Wand steht rund 1 m weiter nördlich als im Luftbild, damit die Fahrspuren der Karte frei bleiben. Zwischen s = −194 und −82 weicht sie außerdem von der Kante der Karte ab (bis 2,4 m nach Norden bei s = −162): Die Karte knickt dort, und zur Mitte der nördlichen Spur blieben nur 1,4 m. Jetzt sind es mindestens 1,9 m, gemessen gegen alle Bahnen des Verkehrsnetzes auf dem Deck. Die engste Stelle liegt am Westende bei s = −194, dort läuft der Streifen von der Löbtauer Brücke her an der Wand; östlich von s = −182 sind es überall mehr als 2,2 m |
| Leuchten | Peitschenmaste 9,4 m, 25 Stück | Lage: Schatten im Luftbild; Höhe geschätzt |
| Nordhälfte östlich der Zwickauer Straße | Rampe mit Stützmauer, Ende schräg von s = 112 an der Mittelwand bis 121 am Rand | Luftbild; Höhen von der Südhälfte der Karte übernommen, auf den letzten 10 m in das Höhenraster übergeführt (gerechneter Absatz höchstens 3 cm). Im Raster fehlt dieses Stück |

## Hamburger Straße über die Weißeritz

Skript `build_hamburger.py`, Modell `hamburger` (Ursprung −2972 / −1333,5, Achse 0,984 / 0,178). s wächst nach Osten, t > 0 ist
Süden, also stromauf. Fahrbahnen, Gleise, Borde und Gehwege bleiben aus der Karte, das Modell liefert alles darunter und daneben.

Die Nordseite stützt sich auf ein einziges Foto vom 2. Mai 2025 (`20250502 Brücken in Dresden Brücke Hamburger Straße 011`).
Standort und Brennweite sind daraus zurückgerechnet (Kamera auf dem Steg an der Mündung, Restfehler unter 3,5 Bildpunkten bei
1280). Von der Südseite gibt es kein Bild, sie ist spiegelbildlich zur Nordseite gebaut (angenommen). Baujahr und Bauunterlagen wurden nicht gefunden.

| Merkmal | Wert | Quelle |
|---|---|---|
| Ränder, Höhen, Querschnitt | 31,2 m breit, Gehweg −0,54, Fahrbahn −0,69 | Karte, auf den Zentimeter übernommen |
| Lichte Weite | 28,5 m längs der Straße, 26 m senkrecht zum Fluss | Karte (Höhenraster) und Luftbild |
| Ufermauern | glatter Beton, Oberkante auf Straßenhöhe, Sohle −6,6 | Höhenraster; Art nach Foto; Länge 14 m beiderseits angenommen |
| Kappe | Ansicht rund 0,6 m hoch, heller Beton | Rückrechnung, ±0,1 m |
| Hauptträger | dunkle Stahlträger, Unterkante rund −2,0, Quersteifen etwa alle 1,9 m | Rückrechnung ±0,3 m und Zählung am Foto; 13 Träger angenommen, im Foto leicht gevoutet, im Modell gerade |
| Bank am Ostufer | keilförmig, Oberkante −3,7, Stützen und Lager darauf | Lage der Ecke zurückgerechnet (±0,5 m); Verlauf unter der Brücke angenommen |
| Geländer | Stabgeländer 1,3 m, Pfosten alle 2 m, grau | nach Foto |
| Fallstufe stromauf | aus dem Höhenraster, dazu die Wange der rauen Rampe | Luftbild und Foto `20240512 Elbtal Dresden 042` |
| Kürzel an den Mauern | eigene Motive | Foto zeigt bemalte Mauern, Inhalt nicht übernommen |

## Löbtauer Brücke (Hochstraße der B 173)

Skript `build_loebtauer.py`, vier Modelle: `loebtauer_nord` (Ursprung −1745 / 400) mit den beiden getrennten Rampenbrücken und den
Rampen bis zur Kachelgrenze, `loebtauer_rampe` (Ursprung −1775 / 170) mit dem Rest der Rampen in der Nachbarkachel,
`loebtauer_sued` (Ursprung −1760 / 700) mit dem gemeinsamen Überbau und `loebtauer_suedrampe` (Ursprung −1660 / 945) mit den Rampen
vor der Nossener Brücke. Alle sind gerade gebaut und auf die Achse gebogen. Stationen
W zählen auf der Westfahrbahn von Norden (0 bei −1786 / 243), Stationen O ebenso auf der Ostfahrbahn (0 bei −1740 / 244).

Die Pfeiler der Hauptbrücke stammen aus einem gemeinsamen Ausgleich von zehn Fotos mit zurückgerechneter Kamera (Standorte und
Brennweiten der Bilder als Näherung, Deckränder und Pfeilerkanten als Beobachtung), die der Rampen aus vier einzelnen Fotos.
Baupläne wurden nicht gefunden. Der Katalog der Deutschen Fotothek nennt 998 m Länge und die Baujahre 1989 bis 1996, das schließt
die Dämme ein.

| Merkmal | Wert | Quelle |
|---|---|---|
| Achsen und Fahrbahnhöhen | W 0 bis 709, höchster Punkt 18,7 bei W 500 | Karte; Quergefälle nicht dargestellt |
| Deckränder | Süden 17,4 m breit, Rampen je 9,5 m; ab W 163 liegen beide Rampen Fuge an Fuge | Luftbild, ±0,3 m. Das Deck der Karte war im Westen rund 2 m zu breit |
| Fugen | W 79,8 / 257,3 / 579,3 / 709,6, O 0,7 / 253,3 | helle Querstreifen in den Luftbildern 2018, 2021 und 2026, ±0,5 m |
| Widerlager | Vorderkante 2,4 m vor der Fuge (W 82,2, O 3,1 und im Süden 707,2) | Foto `Auffahrt Ost Emerich-Ambros-Ufer`: Kamera aus Deckrand, Kastenunterkante und zwei Laternen bestimmt, Rest unter 2 Bildpunkten, Vorderkante O 3,3, Fuge O 1,2 |
| Pfeiler der Hauptbrücke | W 331, 394, 438 (±2), 511,5 und 549,4 (±1,5), 609, 639, 670 (±4); 6,1 × 1,8 m | Ausgleich der Fotos; W 294,5 aus dem Foto `20080322015DR` (±6) |
| Fugenpfeiler | W 579: 10,2 × 6 m, zwei Scheiben mit niedrigerer Füllwand und Tür | Fotos |
| Fugenpfeiler W 257 | 12,8 × 5,6 m, Auflagerbank 0,85 m unter dem Kasten, an der Südseite zwei höhere Eckpfeiler neben dem Kasten | Foto `20080322015DR`; Breite ±1,5 m, Nordseite angenommen |
| Pfeiler der Westrampe | W 123,5 (±2), 160 (±4), 210 (±6); 3,8 × 2 m | Fotos `Höhe Wernerstraße 1` und `2` |
| Pfeiler der Ostrampe | O 38 (±1,2), 102 (±3) schmal mit runder Nase zum Oberwasser, 153 (±5); 207 angenommen | O 38 aus gemeinsamer Lösung der Fotos `Weißeritz Höhe Löbtauer Brücke Dresden Auffahrt West Emerich-Ambros-Ufer` und `Weißeritz047`, übrige aus `Weißeritz047` |
| Form der Wasserpfeiler | 1,24 m breit, hinten 1,1 m gerade, davor eine Nase von 2,1 m Länge | O 38 zurückgerechnet (±0,3 m); O 102 zeigt in `Weißeritz047` dieselbe Rundung, seine Länge ist angenommen |
| Sockel am Pfeiler O 38 | Beton, 7,1 × 2,7 m, Oberkante 1,15 (±0,3); Wangen 1,7 m breit und rund 43° steil, dazwischen offene Nische von 3,6 m | dieselben Fotos; Kameras aus Rohrbrücke, Deckunterkante und Pfeilerkanten bestimmt |
| Hohlkasten | einzellig, Unterkante 2,8 m unter der Fahrbahn, Boden 6,1 m (Rampen 4,1 m), leicht geneigte Stege, Brettschalung | Maße aus denselben Ausgleichen, ±0,2 m |
| Verkleidung | glatte helle Sandsteinplatten, in Pfeilermitte eine Nut mit Edelstahlblech und Fallrohr, oben Aussparung | nach Foto `20240304 Löbtauer Brücke 01` |
| Kappe | Ansicht 0,6 m, senkrecht geschalt | Foto; Höhe am Bild gemessen |
| Lärmschutzwand | 2,45 m, Pfosten alle 2,0 m, weißes Blech am Fuß | Teilung am Foto gezählt; außen durchgehend bis W 706, danach Geländer (Luftbild 2018) |
| Mitteltrennung | Betonfertigteile auf der Fahrbahn, 0,81 m, je 3 m | Fotos `Lärmschutzwand` und `bei Nacht`; Länge ±0,5 m. Nördlich W 300 stehen Schutzplanken auf einer Kappe, angenommen |
| Schutzplanken | einfacher Holm, Pfosten alle 2 m, 0,4 m hinter dem Bord | Foto `Lärmschutzwand` |
| Leuchten | Paare, Mast 7,9 m, kurzer Ausleger | Höhe aus vier Fotos 7,3 bis 8,8 m; W 337, 382, 420, 459, 517, 563 zurückgerechnet (±3 m), übrige aus der Karte, deren Masten auf dem Boden unter dem Deck standen |
| Rampenwände | verkleidet wie die Pfeiler, Blockfugen alle 9,6 m | Foto `Rampen Emerich-Ambros-Ufer`; die Bemalung ist nur als übermalte Farbfläche ohne Motive angedeutet (`make_farbflaechen.py`), Lage frei verteilt |
| Leuchten unter dem Kragarm | drei Stück am Ebertplatz | Foto von 2014, Lage ungefähr |

### Rampen am Emerich-Ambros-Ufer

Nördlich der Widerlager laufen beide Fahrbahnen zwischen Stützwänden auf den Boden, die Westrampe bis z 182, die Ostrampe bis z 137. Die
Karte zeigte dort grobe Quadermauern, einen Gehwegstreifen und weiße Kästen anstelle der Glaswand. Grundlage sind die Luftbilder von
2018, 2021 und 2026 sowie die Fotos `Rampen Emerich-Ambros-Ufer 2020 04`, `Auffahrt Ost` und `Auffahrt West`.

| Merkmal | Wert | Quelle |
|---|---|---|
| Achsen und Höhen | wie die Karte, Rampenfüße bei Station W −62,4 und O −109,0 | Karte; ihre Achse liegt 0,7 bis 1,5 m neben dem Luftbild |
| Querschnitt | Kappen, Schutzplanken, Geländer und Glaswand laufen von der Brücke durch | Foto `Auffahrt West` |
| Schutzplanken | am Rampenfuß auf 4 m abgesenkt | Länge angenommen |
| Glaswand der Westrampe | reicht 4,8 m über den Rampenfuß hinaus | Luftbild |
| Glaswand der Ostrampe | endet am Rampenfuß | In Wirklichkeit rund 4,5 m weiter nördlich (z 132). Dort läge sie im Spiel auf der Fahrbahn des Wegs 4076591 |
| Leuchten | W −40,9 und −0,8, O −81,5 und −39,0 | Luftbild. Die Masten der Karte bei z 184 und 188 zeigt keiner der drei Jahrgänge, sie entfallen |

Die Fahrbahn gehört auf ganzer Länge zum Modell. Der Boden darunter liegt 0,5 m tiefer und neben den Wänden auf Umgebungshöhe
(`abgraben` in `enden.json`), die Mauern und Glaswände der Karte entfallen (`mauern` mit leerem Verlauf). Die beiden Wege gelten beim
Laden als Brücke (`DECK_ROADS`), damit Markierung und Verkehr der Fahrbahnhöhe folgen.

### Rampen vor der Nossener Brücke

Hinter dem südlichen Widerlager laufen beide Fahrbahnen auf einem gemeinsamen Damm bis z 972 (West) und z 966 (Ost) hinunter. Die Karte
stellte dort 3,2 m dicke Terrassenmauern an den Fahrbahnrand. Grundlage sind die Luftbilder von 2021 und 2025, Fotos dieser Stelle
wurden nicht gefunden.

| Merkmal | Wert | Quelle |
|---|---|---|
| Achsen und Höhen | wie die Karte, Station W 712 bis 790,4 | Karte. Die Geländer enden im Luftbild bei −1629 / 962 und −1638 / 976, das sind auch die Enden der Wege |
| Querschnitt | wie der Überbau südlich von W 300, zum Fuß hin außen 0,2 bis 0,4 m schmaler | Luftbild |
| Außenseite | Stabgeländer wie auf den letzten Metern der Brücke, keine Glaswand | Luftbild; Bauart übernommen |
| Schutzplanke | nur an der Westseite | Luftbild; auf der Ostseite ist keine zu erkennen. Dort endet sie 4 m hinter der Brücke im Beton (angenommen) |
| Trennwand | Betonfertigteile wie auf der Brücke, am Fuß auf 2,5 m abgesenkt | Luftbild; in Wirklichkeit läuft sie bis zur Nossener Brücke weiter |
| Stützwände | verkleidet wie im Norden, Blockfugen alle 9,6 m | angenommen; die Karte kennt beide Linien als Stützmauer |
| Leuchten | W 739,0 und 783,8, je ein Paar | Luftbild 2025, deckungsgleich mit der Karte |

Der Damm fällt im Höhenraster 5 bis 9 m neben der Achse als Böschung ab. Neben den Wänden liegt der Boden jetzt auf Höhe des
Grasstreifens davor (`abgraben`, gemessen 9 bis 11 m neben der Achse), auf den letzten 9 m bleibt die Böschung stehen. Auch
2,3 m hinter die Wände und neben den Flügelmauern des südlichen Widerlagers ist der Boden abgetragen: Das gezeichnete Netz mittelt
über einen Meter, dazu liegt an der Ostwand eine Dreieckskante quer zur Wand. Sonst schaut der alte Damm in Zacken durch die Verkleidung.

Vor dem südlichen Widerlager lief das Höhenraster unter dem Deck als Schräge vom Damm hinunter, 5 m Höhe auf 8 m Länge, und brach neben
dem Deck senkrecht ab. Vor dem Widerlager der Ostrampe im Norden lag ein 1,3 m hoher Rest. Das Foto der Auffahrt Ost zeigt dort eine
freie Wand auf ebenem Boden, die Schräge ist also beim Füllen der Fläche unter dem Deck entstanden. Der Boden verbindet jetzt das
Gelände links, rechts und am Ende der Schräge (`FRONT` in `tools/brueckenenden.py`). Im Süden ist das eine Annahme, Fotos der Wand fehlen.

Unter der Westrampe trug die Karte eine zweite Rampe (`DESNATPU10005ygI`), dazu einen Geländehöcker bei z 397 bis 413. Alle Fotos
zeigen dort einen ebenen Parkplatz. Der Eintrag nimmt beides weg und legt den Fahrweg 33168824 auf den Boden. Unter
der Ostrampe quert bei O 79 bis 90 eine Rohrbrücke mit zwei hellgrünen Vollwandträgern die Weißeritz. Sie gehört nicht zu diesem Modell,
sondern zu den Bauten an der Weißeritz.

Zwischen der Löbtauer Straße und z = 489 ist das Höhenraster unter dem Deck nur geschätzt: Es fiel 10 m vor der Ufermauer um 4,5 m auf
das Flussbett ab. Im Luftbild reicht die Ebene bis an die Mauer. `BridgeEnds` füllt sie bis dorthin auf 6,5 m auf (`auffuellen` in
`enden.json`) und verlängert die Mauer der Karte von z = 516 bis 489. Das Mauerstück unter dem Deck ist angenommen.

## Löbtauer Straße über die Weißeritz

Skript `build_weisseritz.py loebtauer`, Modell `loebtauer_strasse` (Ursprung −1701 / 544, Achse 0,622 / −0,783). s wächst nach
Nordosten, t > 0 ist stromauf. Fahrbahn, Gleise und Gehwege bleiben aus der Karte. Einzige Ansicht ist das Foto
`20080322015DR Dresden-Löbtau Hochstraße Löbtauer Brücke`, aufgenommen stromauf am Ostufer. Seine Kamera ließ sich nur grob
zurückrechnen (Reste bis 7 Bildpunkte), Höhen am Überbau sind deshalb auf ±0,3 m, Teilungen auf ±10 % genau.

Eine kurze Suche am 24.12.2026 ergab kein Bild nach 2019. Gebaut wurde die Brücke von April 2006 bis April 2007 (Umweltbericht der
Stadt 2005/2006, Anlage 2). Das passt zum Foto vom März 2008 mit der fertigen Betonbrücke. Die dort ebenfalls genannten Jahre 2009 und
2010 betreffen den folgenden Ausbau des Flussbetts.

| Merkmal | Wert | Quelle |
|---|---|---|
| Widerlager und Pfeiler | schief zur Straße, s = c − 0,82 t mit c = −24,9 / −0,3 / 25,3 | Mauerlinien aus OpenStreetMap, vom Höhenraster und dem Foto bestätigt (Pfeilerkopf dort bei s = −8 ±2) |
| Überbau | Platte über zwei Felder, über den Stützungen gevoutet, 1,05 bis 1,95 m unter Gehweg | Form nach Foto; Feldmaß und Voutenlänge geschätzt |
| Kappe | Ansicht 0,85 m, heller Beton | am Foto gemessen |
| Pfeiler | Wand in Flussrichtung, 0,9 m dick, Kopf ragt 1 m stromauf vor die Kappe | nach Foto; Dicke aus der Karte |
| Ufer | Westen gepflasterte Böschung vor niedrigem Widerlager, Osten hohe Betonwand | Foto und Höhenraster |
| Geländer | dunkles Stabgeländer mit zwei Holmen, 1,15 m, Pfosten alle 2,4 m | nach Foto, am Bild gezählt |
| Nordseite | wie die Südseite | angenommen |
| Bordkanten | gerade durchlaufend, Bordsteinkopf 16 cm Granit | Luftbild 2025. Die Karte wechselt an beiden Enden auf 2 m Länge die Breite um 60 cm (`KERBS` in `elb_bridges_city.gd`) |
| Belag | Asphalt und graue Gehwegplatten wie auf der Straße davor | Foto `20090609055DR`: Asphalt mit Gleisen, grauer Gehweg mit Bord. Der breite Gehweg stromab wirkt im Luftbild 2025 leicht bräunlich, sein Belag ist nicht belegt |

## Fröbelstraße über die Weißeritz

Skript `build_weisseritz.py froebel`, Modell `froebelstrasse` (Ursprung −1839 / −71,5, Achse 0,931 / −0,366). Von der Brücke selbst
gibt es nur eine Teilansicht aus der Ferne (Foto `Dresden, Kreuzung Fröbelstraße - Emerich-Ambros-Ufer, 17.6.2.40-060296`): hellgraues
Stabgeländer mit einem Holm auf heller Betonkappe, davor am Fahrbahnrand eine Schutzplanke mit abgesenkten Enden. Die Farbe des
Geländers folgt dem Foto. Die städtischen Luftbilder von 2018, 2021 und 2026 zeigen an beiden Fahrbahnrändern Schutzplanken: im Süden von
s = −17 bis 19, im Norden von −18 bis 20,5, Pfosten alle 1,33 m, Enden auf 3 bis 5 m abgesenkt. Zwischen nördlicher Planke und Gleis
steht ein Geländer mit Pfosten alle 2,5 m von s = −15 bis 17 (Länge der Pfostenschatten rund 1,2 m, Füllung angenommen). Belegt sind
sonst nur Ränder, Höhen und Querschnitt der Fahrbahnen sowie die Lage der Ufer (Karte). Der Überbau aus 13 Plattenbalken in einem Feld von
31 m, die Widerlager, die Kappen und die Teilung des Geländers sind angenommen und bewusst schlicht gehalten.

## Betonmauern am Unterlauf der Weißeritz

Zwischen der Brücke an der Mündung und der Hamburger Straße fließt die Weißeritz auf rund 95 m zwischen zwei senkrechten Betonmauern. Die
Karte führt sie nicht, und das Höhenraster zieht den Absatz auf zwei Meter Breite auseinander. Im Spiel stand dort eine Grasklippe.

| Merkmal | Ostufer | Westufer | Herkunft |
|---|---|---|---|
| Länge | 100 m | 80 m | Höhenraster und Luftbild, die südlichen Enden liegen an der Hamburger Brücke |
| Höhe über dem Fuß | 4,2 bis 6,5 m | 4,3 bis 5,8 m | Höhenraster |
| Oberfläche | graubrauner Beton, Dehnfugen mit Kalkfahnen, helles Fußband von rund 0,8 m | wie Ostufer | Fotos |
| Krone | Gebüsch, hängt über | grüner Maschendrahtzaun, dahinter Rasen | Fotos |

Fotos (Wikimedia Commons, nur angesehen): Hamburger Straße vom 2. Mai 2025, Elbtal Dresden vom 12. Mai 2024 und eine Aufnahme der
Mündung zwischen Friedrichstadt und Cotta.

`tools/ufermauern.py <Kartendaten>` misst Verlauf, Krone und Fuß alle 5 m und schreibt `godot/assets/bruecken/ufermauern.json`.
`godot/scripts/stream_walls.gd` senkt den Boden vor der Mauer auf den Fuß, hebt ihn dahinter auf die Krone und baut Mauer, Zaun,
Gebüsch und Kollision. Steinsatz, Blockreihe und Kies aus `stream_bank.gd` entfallen in diesem Abschnitt.
Im letzten Feld der Westmauer reicht der Gehweg der Hamburger Straße bis an die Krone. Dort bleibt der Boden unverändert, und die Krone ist
1,8 m breit (`FEST` im Werkzeug, `WIDE` im Skript).

Angenommen sind der Fugenabstand von 8 m (auf den Fotos etwa 10 m), die Zaunhöhe von 1,25 m und die Verteilung der Sträucher. Blockrampe
und Grasinseln in der Sohle fehlen. Flussauf der Hamburger Straße gibt es keine Fotos mit einer Mauer, dort bleibt die Böschung.

## Brücke an der Weißeritzmündung

Der Kartenbau stufte die Brücke nach einer Typregel als Sandsteinbrücke mit massiver Brüstung ein. Drei Fotos und das Luftbild zeigen einen
flachen Betonbogen.

| Merkmal | Wert | Herkunft |
|---|---|---|
| Lage, Länge und Breite der Platte | 5,5 m breit, Oberkante 107,7 m über NHN | LoD2 |
| Bogen | ein Feld von Mauer zu Mauer, 24,5 m, Stich 2,2 m | Lage aus dem Höhenraster, Stich am Geländer des Fotos von 2005 geschätzt |
| Geländer | Stahl mit senkrechten Stäben, rot, ausgeblichen | Fotos von 2005 und 2020 |
| Mitte | je Seite ein Betonblock, 1,5 m breit, 1,4 m hoch | Fotos, Maße geschätzt |
| Deck | grauer Beton | Luftbild vom 7. März 2025 |

Fotos (Wikimedia Commons, nur angesehen): Dresden Weißeritzmündung (2005), Brücke an der Mündung der Weißeritz und Mündung der Weißeritz in
die Elbe (beide 2. Oktober 2020).

`elb_bridges_city.gd` (`_mouth`) stellt Geländer und Baustoff in den gelesenen Daten um, `stream_walls.gd` (`_arch`) baut Bogen, Gesims, Blöcke
und deren Kollision. Am Ostende hörte das Geländer der Karte bis zu 2,3 m zu früh auf, zwei kurze Stücke schließen die offene Kante bis an
Ufermauer und Böschung (`MOUTH_MORE`). Die Jahreszahlen auf den Blöcken fehlen, sie sind auf den Fotos nicht sicher lesbar. Auch der runde Austritt am
nordwestlichen Ende und das Geländer entlang der Rampe zum Westufer fehlen.

## Brüstungen aus der Typregel

Der Kartenbau gibt jeder Bogenbrücke ohne eigenen Eintrag in `data/research/bruecken.json` eine 1,05 m hohe Sandsteinbrüstung. Elf Stellen
waren betroffen, keine der neun fotografisch belegten stimmte ganz. Bismarckbrücke und Freiberger Straße sind durch das eigene Modell erledigt, die übrigen
zehn stellt `elb_bridges_city.gd` (`_rail_style`, Tabellen `RAIL_STYLE` und `VAULTS`) beim Laden um.

| Brücke | Lage x, z | Jetzt gebaut | Beleg (Wikimedia Commons, nur angesehen) |
|---|---|---|---|
| Eisenbahn über den Flügelweg | −2850, −995 | Rohrgeländer, verzinkt, drei waagerechte Rohre | 20250510.Eisenbahnbrücke Flügelweg, Nr. 012, 015, 111, 114, 212 |
| Eisenbahn am Bischofsplatz | 1299, −2360 | dunkelgraues Stahlgeländer mit senkrechten Stäben | Haltepunkt Dresden-Bischofsplatz, Blick zur Straßenbahnhaltestelle (1), 28. September 2025 |
| Eisenbahn über die Eschenstraße | 1229, −2236 | Rohrgeländer, dunkelgrau | Eschenstraße dresden 2018-05-18, 1 5 und 3 3; 20260626.Bahnsanierung Dammweg-Eschenstraße.-012 |
| Eisenbahn über die Tannenstraße | 1498, −2660 | Rohrgeländer, graubraun | Tannenstraße Dresden Eisenbahnbrücke |
| Mordgrundbrücke | 5772, −1414 | graugrünes Stahlgeländer mit senkrechten Stäben | 20250226.Mordgrundbrücke (Dresden), Nr. 012, 014.1, 016; DD-Mordgrundbrücke-1 |
| Kuhschwanzbrücke | 6843, −5078 | Granitmauer 0,55 m mit Rohrhandlauf, Sandweg | Kuhschwanzbruecke; Dresden, Dresdner Heide, Kuhschwanzbrücke, Prießnitz |
| Große Hengstbrücke | 7936, −4777 | anthrazitfarbenes Stahlgeländer mit senkrechten Stäben | Hengstbruecke Dresdner Heide (2007) |
| Lausaer Straße, Grünberg | 8188, −12320 | Granitmauer 1,0 m, Lage nach dem Luftbild | Grünberg-LausaerStr-Brücke (2017) |
| Untere Röderbrücke | 7960, −12401 | Steinbrüstung bleibt | kein Foto, nur Luftbild |
| Brücke zur Grundmühle | 11372, −10075 | bemooste Bruchsteinmauer 0,45 m, Kleinpflaster | Radeberg Liegau Grundmühle (2014); Seifersdorfer-Tal Grundmühle 20230906 133012 |

Luftbilder: Landeshauptstadt Dresden, für die drei letzten Stellen Digitale Orthophotos des Landes Sachsen (GeoSN).

Angenommen:

- Untere Röderbrücke: Das Luftbild zeigt auf beiden Seiten ein helles, breites Band. Es wird als massive Brüstung gelesen, Stein und Höhe sind
  nicht belegt. Die rot-weißen Leitwände auf der Fahrbahn gelten als vorübergehend und fehlen.
- Mordgrundbrücke: Das jüngste Luftbild zeigt eine Baustelle. Gebaut ist der Zustand vom Februar 2025.
- Alle Mauerhöhen sind an den Fotos geschätzt.

Stücke quer zur Brücke entfallen. Sie stammten aus Versprüngen der Platte und ragten an der Unteren Röderbrücke in die Fahrbahn. Die Mauern
baut `bridge_masonry.gd` (`_rubble_wall`, Tabelle `RUBBLE`), das Rohrgeländer `bridge_parts.gd` (`TUBES`). `bridge_stone.gdshader` wechselt an
den drei Lagen auf Granit. Die Kollision der Mauern endet auf ihrer Oberkante.

Abweichungen: Bischofsplatz, Flügelweg (Nordseite) und Eschenstraße bestehen in Wirklichkeit teilweise aus Beton und Stahlträgern, der
Baukörper der Karte bleibt aus Sandstein.

Von der Kuhschwanzbrücke und der Brücke zur Grundmühle kennt die Karte nur eine flache, 1 m dicke Platte, die über dem Bach schwebt.
`_vault` (Tabelle `VAULTS`) ersetzt sie durch einen Bogen mit Stirnwänden und leicht gewölbtem Weg:

| | Kuhschwanzbrücke | Grundmühle | Herkunft |
|---|---|---|---|
| Grundriss mit Mauern | 4,7 bis 5,8 m breit, zu den Enden geschweift | 4,1 m breit | Luftbild |
| Mauern | 9,4 m | 10,2 m | Luftbild |
| Bogen, Spannweite und Stich | 4,4 m und 2,35 m | 6,2 m und 2,4 m | am Foto geschätzt, Lage nach dem Bachbett |
| Wölbung des Wegs | 0,26 m | 0,27 m | geschätzt |

## Deckenden

Der Datenbau senkt das Gelände unter jedem Deck um rund 12 cm, bis zu drei Meter über das Deckende hinaus. An allen sieben Brücken
stand deshalb quer über der Fahrbahn eine Kante von 5 bis 20 cm. `tools/brueckenenden.py <Kartendaten>` sucht jede Stelle, an der
ein Fahrweg auf ein Deck wechselt, misst Höhe, Quergefälle und Schräge der Kante und schreibt die Sollhöhe des Bodens je Meter Weg
nach `godot/assets/bruecken/enden.json`. `godot/scripts/bridge_ends.gd` gleicht damit beim Laden Gelände und Kollision an: 4 m vor der
Kante genau auf Straßenhöhe, danach auf 9 m in das vorhandene Gelände auslaufend. Hinter der Kante bleibt der Boden 7 cm unter dem
Belag, am Anfang der Westrampe der Löbtauer Brücke ragte er bis 13 cm darüber. Nach einem Neubau der Modelle mit anderen Deckenden
muss das Werkzeug erneut laufen.

Vor dem Blauen Wunder in Blasewitz stieg der Boden an der waagerechten Platte des Rampenkopfs auf einem Meter um 15 cm. Dort führt eine
ausgerundete Kuppe von 13 m Länge auf die Platte (`PLATTEN` im Werkzeug, Lage aus `SLABS` in `elb_bridges_city.gd`).

Bei der Überleitung an der Zwickauer Straße (Weg 1190251235) reicht das nicht: Der Datenbau hielt 36 m Straße hinter der Kreuzung für
eine Brücke und legte eine Füllplatte darüber, die in Fetzen 17 bis 20 cm über dem Boden lag. Sie entfällt, der Boden trägt die Straße.

Zwei Straßenränder neben den Decks:

- Nordostecke der Brücke Löbtauer Straße: Neben dem Deckende fiel das Raster zur Flusssohle ab, im Gehweg klaffte ein Loch von rund
  1,2 m Kantenlänge. Ein Gehwegstück schließt es (`SLABS`).
- Rampe Blasewitz des Blauen Wunders: Das Spiel senkt den Boden an Stützmauern ab 45 cm vor der Mauerachse. Hinter der 3,2 m dicken
  Südmauer brach dadurch der Fahrbahnrand bis 1 m vor der Mauer weg, und unter der Hinterkante des nördlichen Gehwegs stand ein Spalt von
  80 cm offen. Diese Zellen bekommen wieder die Höhe der Straße daneben (`anheben`, nach dem Senken).

Hinter den Rampenfüßen der Löbtauer Brücke bleibt der Boden auf den ersten 3 m dicht unter dem Belag (`FUSS`). Netz und Kollision mitteln über einen
Meter: Ein halber Meter Abtrag dicht hinter der Deckkante zog die Straße davor um 6 cm herunter. Gemessen mit dem Spielerwagen bei 50 und
90 km/h auf beiden Spuren aller vier Rampen: Absatz am Rampenfuß höchstens 1,4 cm, Räder auf den Rampen höchstens 2,2 cm neben der
gezeichneten Fläche, keine Stöße. An der Naht zwischen Südmodell und Südrampe beträgt die Stufe höchstens
1,6 cm.
