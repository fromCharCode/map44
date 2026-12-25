# Brücken der Innenstadt und Blaues Wunder: Datenblätter und Quellen

Grundlage für `godot/scripts/bridge_masonry.gd`, `bridge_parts.gd` und `tools/blender/blaueswunder/`. Die übrigen
Elbbrücken stehen in `docs/bruecken.md`. Spalte „Quelle“: „Recherche“ meint `data/research/bruecken.md` mit den dort
genannten Belegen (Wikipedia, structurae, Landeshauptstadt Dresden, OSM-Flächen). „Nach Foto“ heißt: Form und
Verhältnisse am Bild abgenommen, ohne Kamerarückrechnung, Genauigkeit einige Dezimeter. „Angenommen“ ist nicht belegt.

Koordinaten: x = Ost, −z = Nord, y = NHN − 112,77 m. Fotos dienten nur zum Vergleich, sie liegen nicht im Projekt und
stecken in keiner Textur. Titel der Bilder: Wikimedia Commons.

## Augustusbrücke

Mitte (668,6 / −542,1), Achse (0,4146 / −0,9100). Dargestellt ist der Zustand nach der Sanierung (seit 2022).

| Merkmal | Wert | Quelle |
|---|---|---|
| Länge, Breite | 390 m, 18 m; an den Kanzeln 25 bis 32 m | Recherche (OSM-Fläche) |
| Bögen | neun Segmentbögen, lichte Weiten 17,6 / 23,0 / 35,8 / 39,3 / 39,3 / 35,8 / 31,8 / 27,3 / 20,5 m ab Altstadt | Recherche; Reihenfolge aus den Kanzellagen abgeleitet |
| Gewölbe | Stampfbeton, Stirn mit Sandstein verblendet; Laibung glatt mit Quadratrahmen, Bogensteine am Rand verzahnt | Recherche; `Augustusbrücke 2015-07-08 (02)`, `Dresden Augustusbrücke 2018.11.16.-015` |
| Pfeiler | Schaft 6,7 m breit (Landpfeiler 6,0 bis 6,6 m), läuft als Wand unter den Bögen durch | Pfeilerabstand der Kartendaten minus Lichtweiten; Foto `20250224.Dresden Neustädter Elbufer.-014`, ±0,4 m |
| Pfeilerfüße | glatter Sockel unter der ganzen Brücke, darüber unterstrom vier, oberstrom drei Wülste, die in die Flanken einlaufen; Sockel 2,4 m (oberstrom rund 3,4 m) vor dem Schaft | nach Foto `Augustusbrücke 2015-07-08 (07)`, `20250904.Augustusbrücke.-013`; am Bild geschätzt, ±0,4 m |
| Vorköpfe | oberstrom an den Pfeilern 2 bis 6 ab Altstadt, gerundete Schneide, Walmdach aus Stein 3,7 bis 5 m unter dem Gehweg | nach Foto `Dresden, die Augustusbrücke von der Carolabrücke aus gesehen`, `Dresden Augustusbrücke 2018.11.16.-013` |
| Wappen | nur oberstrom am mittleren Strompfeiler (3 ab Altstadt): Wappentafel, Krone, zwei Löwen; Traufgesims endet über Löwenmasken | `Dresden Augustusbrücke 2015 01` und `02`; Zuordnung über die Pfeilerabstände im Bild von der Carolabrücke (Restfehler 3 Bildpunkte). Bildhauerarbeit im Modell vereinfacht |
| Kanzeln | runder Kopf mit geraden Flanken, 3,1 bis 4,9 m vor der Wand, am mittleren Strompfeiler 7,4 m; in den Ecken drei Reihen gestufter Kragsteine | Grundriss nach DOP20 (Auflösung 0,5 m, ±0,7 m); Form nach `Dresden Augustusbrücke 2015 01`. Die Kartendaten nehmen pauschal 2,85 m an |
| Konsolen | alle 1,45 m, 0,70 m breit, an den Kanzeln strahlenförmig | nach Foto `Dresden Augustusbrücke 2018.11.16.-015` |
| Schifffahrtszeichen | oberstrom: Öffnung zwischen Pfeiler 1 und 2 freigegeben (gelbe und rot-weiße Rauten), nächste Öffnung gesperrt; Ausleger mit Radarreflektor an Pfeiler 2 | gleiches Bild von der Carolabrücke, `20250904.Augustusbrücke.-013`; unterstrom nicht belegt und weggelassen |
| Brüstung | Sandstein, geschlossen, rund 1,1 m hoch, Lisenen alle 2,9 m | Höhe: Recherche; Teilung nach Foto |
| Kandelaber | gusseiserner Fuß, heller Schaft, zwei hängende Opalglocken längs zur Brücke, 3,3 m über der Brüstung; je Bogen einer links und rechts der Mitte bei 0,3 der Feldlänge | nach Fotos `20220204.Augustusbrücke-Dresden.-012`, `20250224.Dresden Neustädter Elbufer.-013` und `-014`: In der Seitenansicht stehen beide Glocken nebeneinander, in der Längsansicht verdecken sie sich fast; Abstände im Foto bei 0,29 bis 0,32 der Feldlänge gemessen |
| Masten der Fahrleitung | auf der Brüstung über jedem Bogenscheitel, beidseits, 8,1 m über dem Postament, mit demselben Fuß und zwei Glocken auf Kandelaberhöhe | nach denselben Fotos und `20250904.Augustusbrücke.-012`; die Glocken sitzen dort bei 0,37 bis 0,39 der Masthöhe. An den beiden Endfeldern (Bogenmitten −128,5 und 150,5 m) sind Masten angenommen, der Bogen über dem Terrassenufer hat keinen |
| Anstrahlung | nachts je ein Strahler an beiden Flanken jedes Pfeilers, rund 2 m unter dem Gehweg, warmweiß; am Pfeiler 2 ab Altstadt orange. Hell sind Zwickelwände und Flanken, dunkel die runden Köpfe | `Augustusbrücke Dresden 2025-12-04` 02 bis 07; Lage der Strahler ±0,5 m. Nur Oberstromseite und Altstädter Flanken belegt, der Rest gespiegelt |
| Belag | Granitpflaster und Granitplatten, Straßenbahngleise, rötlich brauner Granitbordstein, keine Mittellinie | nach Foto `20220204.Augustusbrücke-Dresden.-012` |
| Steinfarbe | Ansichten und Pfeiler hell ocker (in der Sonne rund 0,62 / 0,45 / 0,28 linear), Brüstung überwiegend mit hellen neuen Steinen neben einzelnen fast schwarzen alten | gemessen an `20250904.Augustusbrücke.-013` und `20220204.Augustusbrücke-Dresden.-012` |
| Spiegelung nachts | jede Laterne zieht eine lange, helle Bahn über das Wasser, die Lampen selbst sind im Bild nur wenige Punkte groß | `Augustusbrücke Dresden 2025-12-04` 02 bis 07; im Spiel gerechnet (`shaders/water.gdshader`), Stärke nach Augenmaß |
| Verkehr | Straßenbahn, Fuß- und Radverkehr, kein Kfz | Recherche |

Offen: Stichhöhen und Kämpferlagen stammen aus den Kartendaten, sie sind nicht am Foto nachgemessen; auf den Fotos setzen
die Bögen tiefer an, knapp über der Rolle auf dem Sockel. Die Konsole am Scheitel jedes
Bogens trägt Bildhauerarbeit (Frauenkopf in `Dresden Augustusbrücke Detail 1`, Löwe mit der Jahreszahl 1949 in `Detail 2`
und `3`); im Modell sitzt überall ein vereinfachter Kopf, weil die Verteilung nicht belegt ist. Im Luftbild
liegen die Kanzeln rund 2 m weiter zur Altstadt als in den Kartendaten, das ist nicht angeglichen.

## Albertbrücke

Mitte (1715,87 / −720,25), Achse (0,5519 / 0,8339), Gehweg im Mittelteil 5,53 bis 5,61 m, zu den Ufern bis 2,7 m
fallend. Dargestellt ist der Zustand nach dem Umbau 2014 bis 2016.

| Merkmal | Wert | Quelle |
|---|---|---|
| Länge, Breite | 316 m; 22,2 m, vor dem Umbau 3,6 m schmaler | Recherche; Wikipedia „Albertbrücke“ |
| Bögen | 14 Segmentbögen: vier Stromöffnungen zu 31 m, beiderseits fünf Flutbögen | Recherche; Lage aus den Kartendaten. Mit den 6,9 m dicken Pfeilern ergeben sich im Modell 31 m |
| Kragplatte | Wände 2,35 m hinter der Plattenkante, Untersicht mit Querrippen, helle Stirn aus Werksteinen mit Deckleiste | nach Foto `Albertbrücke Dresden)2022-03-03 1` und `3`, `Albertbrücke nach Sanierung 03`; Maß am ersten Bild geschätzt, ±0,3 m |
| Kragsteine | alle 1,15 m, 0,5 m breit | Teilung aus `2022-03-03 3` abgegriffen |
| Große Pfeiler (3) | halbes Sechseck, Schaft 6,9 m breit und vorn 2,1 m; Postament mit Spiegelquadern, gekehltes Kapitell | nach Foto `Albertbrücke dresden 2018-07-03 - 1`; Breiten aus `20251106.Albertbrücke.Dresden.-013` über den Pfeilerabstand gerechnet, ±0,4 m |
| Kanzeln | halbes Sechseck, 8,6 m breit, vorn 2,5 m; Brüstung schwingt in den Schrägen ein, dort je zwei Gusspfosten | Grundriss nach DOP20 (8,4 bis 8,7 m) und gleichen Fotos |
| Kleine Pfeiler (10) | Unterbau 4,5 m, Ecken gerundet, sechs bis acht Lagen mit tiefen Lagerfugen, Schaft 2,8 m | nach Foto `2022-03-03 1` und `3` |
| Postamente | über den kleinen Pfeilern, vieleckig, mit Eckvorlagen, darunter neuer Kragstein und alte Volutenkonsole | gleiche Fotos, `Albertbrücke nach Sanierung 03` |
| Medaillons | Mittelpfeiler: oberstrom Bildnis König Alberts, unterstrom Stadtwappen, Marmorscheibe 0,94 m | `Porträt König Albert`, `Wappen-Albertbrücke2`; im Modell vereinfachte Flachreliefs |
| Zwickel | hammerrechte Schichten, über den Uferwegen (Pfeiler 112 bis 129 m) Zyklopenmauerwerk | nach Foto `2022-03-03 1` und `3`; auf welche Bögen es sich beschränkt, ist nicht belegt |
| Anstrahlung | wie Augustusbrücke, Strahler an beiden Flanken aller Pfeiler; in der Öffnung hinter dem Mittelpfeiler zur Altstadt hin orange | `Augustusbrücke Dresden 2025-12-04 03` (zeigt die Albertbrücke von unterstrom); Lage der Strahler geschätzt, Oberstromseite angenommen |
| Geländer | Gusspfosten alle 1,17 m, dazwischen Schmiedefelder mit Knaufstäben und Voluten, außen Flachstahlpfosten mit Handlauf in 1,28 m; Eisenglimmergrau | nach Foto `Albertbrücke nach Sanierung 07`, `05`; Höhen über die Gehwegplatten geschätzt, ±0,05 m |
| Schifffahrtszeichen | rot-weiße Rauten und Ausleger mit Radarreflektor an der Öffnung nördlich des Mittelpfeilers | nach Foto `2018-07-03 - 1`; Gegenstück am nächsten Pfeiler angenommen |
| Querschnitt | Gehwege 2,0 m Granit, Radwege 1,6 m | Recherche; Aufteilung im Spiel aus den Kartendaten |
| Masten | auf jedem Pfeiler mit Postament und jeder Kanzel beidseits ein hellgrauer, nach oben schlanker Doppel-T-Mast für Fahrleitung und flachen LED-Kopf am 3 m langen Ausleger, Schutzanstrich bis 2,6 m | nach Fotos `Albertbrücke nach Sanierung 05` und `09`, Standorte im Luftbild; Höhe aus `20251106.Albertbrücke-Dresden.-013` über den Pfeilerabstand geschätzt (Leuchte rund 8,7 m über dem Gehweg). Die Kartendaten setzten die Oberstromseite auf das Flussbett und teils alte Peitschenmaste |

## Marienbrücke, Straße

Mitte (114 / −1137), Fahrbahn rund 3,1 m.

| Merkmal | Wert | Quelle |
|---|---|---|
| Länge, Breite | 434 m, 20,5 m | Recherche |
| Bögen | zwölf Korbbögen zu 28,32 m, an den Enden je ein Halbkreis zu 14,16 m | Recherche |
| Pfeiler | 13, davon die meisten 4,53 m dick, die ersten Innenpfeiler und der Mittelpfeiler 6,80 m | Recherche; Lage auf ±1,5 m mit der OSM-Fläche geprüft |
| Pfeilervorlagen | oberstrom rund bis zur Brüstung, Fuß aus sieben schmalen Ringen | nach Foto `Dresden-Marienbrücke-pano`, `20250904.Marienbrücke (Dresden).-012` |
| Kanzeln | halbrund über jedem Pfeiler, 2,4 m tief; Steinbrüstung mit Pfosten und drei vertieften, gerahmten Feldern | Tiefe aus den Kartendaten, am DOP20 geprüft (±0,7 m); Gliederung nach `20250904.Marienbrücke (Dresden).-012` |
| Gesims | glatte Stirn, 0,40 m hoch, über zwei schmalen Leisten; Konsolen alle 0,92 m, 0,36 m breit: Band, Viertelrund, kleine Rolle an der Wand | nach Foto `20250904.Marienbrücke (Dresden).-012`, Maße geschätzt, ±0,1 m |
| Schifffahrtszeichen | oberstrom: Öffnung zwischen Kanzel 7 und 8 ab Altstadt freigegeben, nächste Öffnung gesperrt, zwei Ausleger mit Radarreflektor | Lage über die Pfeilerabstände aus `Dresden-Marienbrücke-pano` (Restfehler bis 3 Bildpunkte, am ersten Landpfeiler 9); Tafel auch auf `20250904.Marienbrücke (Dresden).-012`; unterstrom nicht belegt und weggelassen |
| Stromab | Verbreiterung von 1997 bis 2002 als glatter Stahlbetonbalken | Recherche |
| Geländer | Rohrhandlauf in 1,12 m, flache Pfosten alle 2,2 m, Gitter aus Gussstäben alle 0,13 m mit Knoten und kleinen Bögen; keine Steinpostamente dazwischen | nach Foto `20260520.Marienbrücke (Dresden).-012`, `20250904.Marienbrücke (Dresden).-012`; Maße geschätzt, ±0,1 m |
| Masten | auf jedem Pfeiler beidseits ein dunkler, nach oben schlanker Stahlmast für Fahrleitung und blattförmigen LED-Kopf, dazu ein kleiner Kopf für den Gehweg in 4,2 m Höhe | nach Fotos `20260520.Marienbrücke-Dresden.-012` und `-015`, Standorte im Luftbild; Höhe 8,9 m angenommen (wie Albertbrücke). Die Kartendaten setzten 13 der 26 Leuchten auf Flussbett oder Ufer |

Offen: Im Luftbild sind die Kanzeln über dem ersten Strompfeiler und am Neustädter Ende größer als die übrigen (rund 3,4 m
halbe Breite), im Modell sind alle gleich. Die vorläufige Fernwärmeleitung unter einem Bogen ist nicht dargestellt, ihre Lage ist nicht belegt.

## Marienbrücke, Eisenbahn

| Merkmal | Wert | Quelle |
|---|---|---|
| Länge, Breite | 490 m, 24,8 m, fünf Gleise | Recherche |
| Stromfelder | 36,96 / 67,70 / 65,80 / 64,86 m | Recherche |
| Überbau | Spannbetonkasten, 2,50 m hoch im Feld, 5,81 m am Pfeiler; Betonstirn dicht hinter der Plattenkante, unten vortretender Gurt | Recherche; Stirn nach Foto `20061110035DR Dresden zwei Marienbrücken` |
| Pfeiler | Sandstein mit vorstehenden Bossen und gestuftem Fuß, bis zur Plattenkante durchlaufend | nach Foto `L03 239 Marienbrücke II, Westseite`, `L03 242 Marienbrücke II, Ostseite` |
| Kanzeln | an den Uferpfeilern alte Brüstung mit Vase und Kugeln, auf den Strompfeilern Betonsockel für die Fahrleitungsmaste | nach Foto, gleiche Bilder |
| Fahrleitung | an jedem Pfeiler beidseits ein grüner Gittermast, unten 0,9 m, oben 0,4 m breit, Kopf 15,8 m über der Plattenkante; Rohrausleger 9,3 m hoch über zwei bis drei Gleise, außen am Mastkopf Traverse mit zwei V-Ketten für die Speiseleitung | nach Foto, gleiche Bilder; Höhen aus dem Bild, bezogen auf den Fahrdraht 5,5 m über der Schiene, ±1 m |
| Vorland | 203 m, sechs Sandsteinbögen | Recherche |

Offen: Die Mastreihe läuft in Wirklichkeit auf dem Vorland weiter, im Spiel endet sie mit je einem angenommenen Mastpaar rund 45 m
hinter den Uferpfeilern. Signalbrücken fehlen.

## Blaues Wunder (Loschwitzer Brücke)

Mitte (5603,191 / −235,633), Achse 59,14° (OSM-Weg 30129851), Bauskript `build_blaues_wunder.py`.

| Merkmal | Wert | Quelle |
|---|---|---|
| Stützweiten | 61,76 / 146,68 / 61,76 m, keine Strompfeiler | Recherche (Wikipedia). Das Trägerende liegt im Modell bei ±135,84 m, gemessen am DOM1 |
| Obergurt | Turmspitze 24,2 m über der Fahrbahn, Mittelstück 2,2 m, Ankerkasten 1,3 m | gemessen aus DOM1 (GeoSN, dl-de/by-2-0), mittlere Abweichung 0,2 m |
| Hauptträger | Achsen ±6,18 m, Feldweite 6,1 m in der Mittelöffnung, 6,25 m seitlich | gemessen aus DOM1 |
| Fahrbahn, Gehwege | 10,20 m; Gehwege bis ±9,85 m, 0,21 m über der Fahrbahn, Holzbohlen | Wikipedia; DOM1; `20250226.Dresden.Blaues Wunder.-015` |
| Bohlenschranke | Kanthölzer alle 2,2 m, drei waagerechte Bohlen, Stoß alle 4,4 m | nach Foto `20250226.Dresden.Blaues Wunder.-019`, `-025` |
| Geländer | Flachstahl mit senkrechten Stäben, rund 1,1 m | nach Foto, gleiche Bilder |
| Leuchten | sechseckige Laternen mit sechs Sprossen, paarweise | nach Foto, gleiche Bilder; 40 Standorte mit je zwei Leuchtpunkten |
| Untersicht | Knotenbleche, Querträger und Bogenuntersicht | Aufbau nach Recherche; die Fotos zeigen nur die Uferansicht (`20191124.Dresden Brücke Blaues Wunder.-14`) |
| Farbe | helles Graublau, #94BACD | Farbton gemittelt aus Fotos; der amtliche Ton ist nicht veröffentlicht |

Das Mittelteil ist frisch hellblau gestrichen, das übrige Tragwerk graugrün verblasst. Das Modell bildet die Grenze nach.

Abweichung vom Zustand Ende 2026: Seit Herbst 2026 stehen Gerüste auf der Blasewitzer Seite
(`20261217.Blue Wonder.-011`, `-019`). Das Modell zeigt die Brücke ohne Baustelle.

## Wasserspiegel der Weißeritz und der Bäche

Die Kartendaten kennen je Fläche nur eine Höhe. `stream_level.gd` leitet den Verlauf aus dem Höhenraster ab. Es zeigt im
Bett bereits die Wasseroberfläche vom Tag der Befliegung. Kiesbänke liegen dort 4 bis 8 cm höher, deshalb liegt der Spiegel 2 cm
unter dem Rasterwert und neben dem Umriss gilt eine Fläche erst ab 6 cm Tiefe als überflutet. Vergleich mit dem DOP20: Der
Kartenumriss trifft die dunkle Rinne. An der Bismarckbrücke gilt ein belegter Spiegel von 4,40 m, an der Mündung der Pegel der
Elbe.

## Bienertwehr im Plauenschen Grund

| Merkmal | Wert | Quelle |
|---|---|---|
| Lage | gerade Krone schräg zum Lauf, 39 m zwischen Sandsteinmauer und Krafthaus | Höhenraster (DGM1), Rasterweite 1 m |
| Höhen | Oberwasser 134,7 m, Unterwasser 130,1 m über NHN, Höhenunterschied 4,6 m | Höhenraster; zur Kaplan-Rohrturbine nennt [Waymarking](https://www.waymarking.com/waymarks/WMGT08_Wasserkraftwerk_Bienertwehr_Dresden_Sachsen_D) rund 5 m |
| Wehrkörper | kein senkrechter Absturz: niedriger Aufsatz auf der Krone, dahinter ein rund 11 m langer Rücken aus großen Steinplatten mit 33 % Neigung, darauf ein dünner Wasserfilm in weißen Bahnen | Fotos auf Wikimedia Commons: `Wehr PlauenscherGrund1` bis `3` (1. Juli 2014), `DD Wehr Plauen1` bis `5` (2015 und 2016), `Weißeritz plauen` (2013); Neigung aus dem Höhenraster |
| Fuß | Blöcke und Kies im flachen Wasser, gehäuft am Ende der Fischtreppe | gleiche Fotos, Lage der einzelnen Steine frei |
| Fischtreppe | am westlichen Ende, Bohlenwände an Stahlpfosten, rund zehn Becken | gleiche Fotos; Beckenlänge 1,4 m und Breite 2,3 m geschätzt |
| Kraftwerk | Bau 1999 bis 2000, daneben Ablaufkanal, Plattform mit blauem Rohrgeländer | Waymarking; `DD Bienertgarten Wehr 1` und `2` (2015); Schütz am Einlauf angenommen |

Das Gebäude selbst stammt aus den Kartendaten (`gebaeude`). Die Brücke oberhalb ist in Wirklichkeit eine dreibogige Sandsteinbrücke,
im Spiel noch ein flaches Deck.

## Bahnbrücken und Bahndamm an der Weißeritzmündung

| Merkmal | Wert | Quelle |
|---|---|---|
| Nördliche Brücke | ein Gleis, 24,8 × 6,1 m, helle Dienstwege beiderseits des Schotterbetts | DOP20 |
| Mittlere Brücke | zwei Gleise in durchgehendem Schotter, 10,7 m breit | DOP20; Breite aus den Gleisachsen der Karte |
| Bahndamm | Krone 127,3 m über NHN, Böschungen rund 1 : 1,5, oben die Gleise des Rangierbahnhofs | Höhenraster (DGM1) an unversehrten Querschnitten |
| Durchlässe | Weißeritz 45,6 m lang und 16,6 m weit, Flügelweg 43,6 m lang und 15,6 m weit | Länge aus der Karte (Wasserfläche und Straße sind dort unterbrochen), Weite aus Stützmauern und DOP20 |
| Bogenform, Steinbild, Flügelmauern | Segmentbogen in Sandstein | angenommen, im Luftbild sind nur die Abdeckungen der Portalwände zu sehen |

Die Kartendaten senkten das Gleis auf dem Damm bis auf den Wasserspiegel ab und schnitten dafür einen 560 m langen Graben ins
Gelände. `tools/bahndamm.py` rechnet den Dammkörper zurück. Auf dem Damm liegen in Wirklichkeit mehrere Gleise, die Karte führt eines.

## Hegereiterbrücke am Bienertwehr

| Merkmal | Wert | Quelle |
|---|---|---|
| Bauzeit | 1779 bis 1782 | Titel der Grafik in der Deutschen Digitalen Bibliothek („neu erbaut“) und Komoot-Eintrag, eine amtliche Quelle fehlt |
| Lage, Breite | Achse des LoD2-Decks, 6,0 m breit | LoD2 (GeoSN) |
| Pfeiler | Achsabstand 14,25 m, 2,95 m breit | DOP20 (Vorköpfe sichtbar), Breite aus `Hegereiterbrücke.jpg` und `20070417010DR` |
| Bögen | drei Segmentbögen, 11,3 m weit, 2,2 m Stich, Scheitel 1,5 m unter der Gesimskante | dieselben Fotos, Maßstab aus dem Pfeilerabstand |
| Widerlager | an den Uferkanten | Höhenraster (DGM1) |
| Unterstrom | rechteckige Vorlagen bis unter das Gesims, Sockel an der Wasserlinie, Kragsteine beiderseits | `Dresden-Plauen 2017 13` |
| Oberstrom | dreieckige Vorköpfe mit geneigten Deckplatten | `20070505035DR`, `DD-HoherStein-Wehr` |
| Oberseite | Granitpflaster, gewölbt, helle Gesimsplatten, anthrazitfarbenes Stabgeländer | Foto der Deutschen Fotothek 17.6.2.40-040761, `DD-HoherStein-Wehr` |

Angenommen: Höhe der Wölbung (32 cm, aus den Fotos geschätzt), Gründung, Ausladung der Kragsteine. Die Ufermauern beiderseits
der Brücke fehlen noch.

## Ufer der Weißeritz

Gebaut von `godot/scripts/stream_bank.gd` aus Höhenraster, Gewässerumriss und Stützmauern der Karte. Kein fester Grundriss: Fuß
und Kopf der Böschung werden alle 1,5 m gemessen und längs geglättet.

| Merkmal | Wert | Quelle |
|---|---|---|
| Querschnitt am Unterlauf (Kachel 408_5656) | Berme rund 4 m breit, Böschung 5,8 bis 6,2 m hoch auf 7,5 m Breite | Höhenraster, Median der Querprofile; Form bestätigt durch `20250510.Emrich-Ambros-Ufer.-011` bis `-013` (10.5.2025) |
| Steinsatz am Böschungsfuß | Lagen aus Bruchstein, 1,3 m hoch, oben vom Gras überwachsen | gleiche Fotos; Höhe und Steinmaße geschätzt, ±0,3 m |
| Blockreihe am Wasser | gebrochene Blöcke von 0,5 bis 1,2 m, mit Lücken | gleiche Fotos, Maße geschätzt |
| Ufermauern in Löbtau und Plauen | senkrechte Quadermauer mit Abdeckplatten aus Sandstein, davor ein Steinsatz aus Granitblöcken | Lage: Stützmauern der Karte (OSM); Form nach `20230903.Bienertgarten.-033` (3.9.2023) |
| Höhe der Mauern | aus dem Gelände beidseits der Kartenlinie; die Fläche steht am Fuß der Rasterrampe, also bis zu 1,9 m vor der Linie | Höhenraster (1 m), Abweichung zur wirklichen Mauer bis 1 m möglich |
| Abdeckplatten | 0,50 m breit, 0,22 m stark | angenommen nach Foto |
| Plauenscher Grund | Blöcke, dichtes Gebüsch und Weiden bis ans Wasser, kein Steinsatz | Fotos vom Bienertwehr, siehe oben; Pflanzdichte nach Augenmaß |
| Grenzen der Abschnitte | Unterlauf bis z = 1000, Plauen bis z = 2250, danach Plauenscher Grund | nach den Fotos angenommen, der genaue Wechsel ist nicht belegt |

Nicht gebaut: Geländer auf den Mauern, Rohreinläufe und Treppen in der Böschung (auf den Fotos vom Emrich-Ambros-Ufer zu
sehen). Die Mauern haben eine Kollision aus einfachen Körpern je geradem Abschnitt.

## Bäche: Prießnitz, Kaitzbach, Lockwitzbach

Gebaut von `godot/scripts/brook.gd` aus `godot/assets/bruecken/baeche/<kachel>.json`, erzeugt von `tools/baeche.py` aus dem
Gewässernetz der Karte und dem Höhenraster.

| Merkmal | Wert | Quelle |
|---|---|---|
| Lauf | Linie der Karte, um höchstens 5 m in die Sohle des Höhenrasters gerückt | OpenStreetMap (ODbL), Höhenraster 1 m |
| Breite | Prießnitz 3,0 m, Kaitzbach 1,5 m, Lockwitzbach 4,0 m, schmaler, wo das Bett keinen Platz lässt | angenommen, die Karte nennt keine Breiten |
| Spiegel | Sohle des Rasters, flussab nur fallend, 9 m weit geglättet | Höhenraster; der wirkliche Wasserstand ist nicht belegt |
| Wassertiefe | bis 0,42 m in der Mitte, als Rinne in das Gelände gegraben | angenommen |
| Ufer | Kies im Bett, Steine von 7 bis 34 cm, dichter Staudensaum mit einzelnen Weiden | Commons-Aufnahmen der Prießnitz vom 10.7.2016 und 29.8.2026; Steinmaße und Pflanzdichte geschätzt |
| Durchlässe und Verrohrungen | Stirnmauer aus Sandsteinquadern mit rechteckiger Öffnung | Form angenommen |

Das Gelände füllt neben Stützmauern jeden Graben unter 4 m Breite (`terrain.gd`, `_fill_wall_pits`). `Brook.again` öffnet das Bett danach
wieder; an der Nordstraße lag die Prießnitz sonst auf 58 m unter dem Boden. Die Bäche sind aus, bis ihre Bildzeit gemessen ist:
Umgebungsvariable `MAP44_BAECHE` schaltet sie ein.

Strecken ohne erkennbares Bett sind trocken. Kurze Lücken bis 70 m zwischen zwei Bachstücken werden überbrückt.

## Stützmauern der Karte und Tunnelrampen

`godot/scripts/walls.gd` baut die Stützmauern (OSM `retaining_wall`) aus gealtertem Sandstein. Liegt mindestens die halbe Länge
höchstens 7 m neben einem Straßentunnel oder seinem Trog, ist die Mauer aus Beton: Alle Straßentunnel der Kartendaten stammen
aus der Zeit nach 1990.

| Merkmal | Wert | Quelle |
|---|---|---|
| Rampen am Wiener Platz | helle glatte Betonbrüstung mit Abdeckung, darunter dunkelgraue, fein gerippte Schallschluckplatten mit Randleisten und Nieten; kein Geländer | `20160213130DR` und `20160213135DR Dresden-SeeVst. Reichsbahndirektion Wiener Straße` (13.2.2016, Wikimedia Commons) |
| Maße dort | Brüstungsband 1,1 m, Platten 1,4 m breit, Fugen der Brüstung alle 8 m | am Foto geschätzt |
| Übrige Tunnelrampen | Sichtbeton, Dehnfuge alle 8 m, Abdeckung alle 2 m gestoßen | angenommen |
| Sandsteinmauern an Land | Schichten von 27 bis 36 cm, Steine um 62 cm, Mörtel wenig dunkler als der Stein | geschätzt; an der Elbe bleiben die großen Quader |

Nicht gebaut: Leitplanke und heller Sockel am Fuß der Rampenwand, Konsolen der Laternen auf der Brüstung.
