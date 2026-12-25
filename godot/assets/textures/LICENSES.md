# Texturen-Lizenzen

Die Texturen stammen von ambientCG (https://ambientcg.com), soweit unten nicht anders angegeben, und stehen unter CC0 1.0
(Public Domain, https://creativecommons.org/publicdomain/zero/1.0/). Keine Namensnennung
erforderlich, wird aber gern gesehen. Die Zuordnung Material -> Asset-ID steht in MANIFEST.json.
Dateien wurden nur umbenannt (Color->albedo, NormalGL->normal, Roughness, AmbientOcclusion->ao,
Metalness->metallic); Aufloesung 2048x2048 (2K-JPG), unveraendert.

## facade/ (Texturfelder für Wände, Dächer und Innenräume)

`walls_*.jpg` und `roofs_*.jpg` sind mit tools/blender/facade_textures.py aus folgenden Texturen von Poly Haven
(https://polyhaven.com, CC0 1.0) zusammengesetzt, farblich normiert und ergänzt (Fugen, Kachelung, Rauheit im Blaukanal):
bitumen, concrete_wall_008, gravel_concrete, gravel_embedded_concrete, grey_roof_01, large_sandstone_blocks_01, plastered_wall, plastered_wall_03, red_brick, roof_09, roof_tiles, sandstone_blocks_04, tarred_gravel.
Dazu die bereits oben genannten ambientCG-Sätze: metal_painted, roof_flat.

`rooms.jpg` (leere Räume) und `rooms_fg.png` (Einrichtung, Alpha = Tiefe, dazu `rooms_depth.png` mit der Tiefe allein) zeigen 24 mit tools/blender/facade_rooms.py gerechnete Innenräume. Raumhülle, Regale, Theken und Waren sind
selbst gebaut, die Möbel stammen von Poly Haven (CC0 1.0): ArmChair_01, CashRegister_01, Chandelier_01, Chandelier_03, ClassicNightstand_01, GothicBed_01, GreenChair_01, Ottoman_01, SchoolChair_01, Shelf_01, Sofa_01, WoodenTable_01, bar_chair_round_01, book_encyclopedia_set_01, brass_vase_01, cardboard_box_01, carrot_cake, ceramic_vase_01, ceramic_vase_02, ceramic_vase_03, classic_laptop, coffee_table_round_01, croissant, desk_lamp_arm_01, dining_chair_02, dining_table, drawer_cabinet, electric_stove, fancy_picture_frame_01, fancy_picture_frame_02, gallinera_chair, hanging_picture_frame_01, hanging_picture_frame_02, horse_statue_01, mantel_clock_01, marble_bust_01, metal_office_desk, mid_century_lounge_chair, modern_arm_chair_01, modern_coffee_table_01, modern_coffee_table_02, modern_wooden_cabinet, ornate_mirror_01, painted_wooden_cabinet, painted_wooden_chair_01, painted_wooden_sofa, potted_plant_01, potted_plant_02, potted_plant_04, round_wooden_table_01, round_wooden_table_02, side_table_01, side_table_tall_01, sofa_02, sofa_03, steel_frame_shelves_03, strawberry_chocolate_cake, tea_set_01, throw_pillows_01, vintage_cabinet_01, vintage_day_bed, vintage_grandfather_clock_01, wall_clock, wicker_basket_01, wooden_bookshelf_worn, wooden_display_shelves_01.
Von Poly Haven (https://polyhaven.com), ebenfalls CC0 1.0, 2K-JPG, nur umbenannt
(diff->albedo, nor_gl->normal, rough->roughness):

| Ordner | Asset-ID | Verwendung |
|---|---|---|
| stone_face | sandstone_cracks | Steinoberfläche der Brückenquader (ohne eigene Fugen) |
| concrete_boards | concrete_layers_02 | Sichtbeton der Brücken |
| river_rocks | river_small_rocks | Flussgrund und Uferdeckwerk der Elbe |
| rock_cliff | marble_cliff_03 | Felswände an steilen Waldhängen (im Shader auf Syenit umgefärbt) |

Selbst erzeugt: assets/water/waves_*.png (tools/bridge_water_waves.py).
Selbst erzeugt: bruecken/eb_motive.png (Bemalung der Elbbrücken, tools/blender/bruecken/make_graffiti.py), alle Schriftzüge frei erfunden.
Selbst erzeugt: bruecken/loebtau_farbe.png (übermalte Stellen an den Rampen der Löbtauer Brücke, tools/blender/bruecken/make_farbflaechen.py), ohne Motive und Schrift.
`ground/<schicht>/` (Bodenschichten des Geländes): Ausgangsmaterial ebenfalls ambientCG (CC0), bearbeitet mit
`tools/make_ground_textures.py` (Albedo auf gemessene Zielwerte gebracht, großflächige Helligkeitsunterschiede entfernt,
Rauheit und Höhe in einem Bild `rh.jpg`). Die Schichten slabs_granite, granite und damage sind vollständig gerechnet.
## Vegetation (assets/models/vegetation/veg_*.res)

Zweigkarten, Rinden und Graskarten sind aus folgenden Vorlagen zusammengesetzt, alle CC0 1.0. Die Einzelnachweise
stehen in MANIFEST.json, die Skripte dazu in tools/blender/ (veg_sprays.py, veg_pack.py, veg_grass.py):

- ambientCG: LeafSet004, LeafSet010, LeafSet014, LeafSet016, LeafSet019, LeafSet023, LeafSet024 (Blätter), Bark001,
  Bark003, Bark004, Bark007, Bark009, Bark012, Bark014 (Rinden), Foliage001, Foliage002, Foliage003, Foliage004,
  Foliage006 (Halme und Rispen)
- Poly Haven (https://polyhaven.com, CC0): pine_tree_01 (Kiefernzweig), nettle_plant, weed_plant_02, dandelion_01
  (Blätter)
- veg_far_*.res sind Aufnahmen der eigenen Baummodelle.
- veg_boden_col.png und veg_boden_nrm.png (Bodenpflanzen, tools/blender/veg_boden.py): ambientCG LeafSet017 und LeafSet029
  (Efeu), Poly Haven nettle_plant (Brennnessel) und weed_plant_02 (Ampfer). Samenstand und Stängel sind gerechnet.
- veg_beet_col.res (Beetpflanze, tools/blender/veg_beet.py): Blätter aus veg_boden_col.png (Poly Haven nettle_plant und
  weed_plant_02), die Blüten sind gezeichnet.

## Eigene Zeichnungen

- `altstadt/sgraffito.jpg`: Rankenfries, Rollwerk, Sonnenuhr und Wappen des Stallhofs, gezeichnet von `tools/blender/altstadt/sgraffito.py` (kein Foto, keine fremde Vorlage im Bild)

## Eigene Zeichnungen

- `altstadt/sgraffito.jpg`: Rankenfries, Rollwerk, Sonnenuhr und Wappen des Stallhofs, gezeichnet von `tools/blender/altstadt/sgraffito.py` (kein Foto, keine fremde Vorlage im Bild)

## Eigene Zeichnungen

- `altstadt/sgraffito.jpg`: Rankenfries, Rollwerk, Sonnenuhr und Wappen des Stallhofs, gezeichnet von `tools/blender/altstadt/sgraffito.py` (kein Foto, keine fremde Vorlage im Bild)
- `neustadt/majolika.jpg`: Giebelbild des Finanzministeriums, eigene Nachzeichnung mit `tools/blender/neustadt/majolika.py` (keine Fotobildpunkte).
  Vorlage ist das gemeinfreie Majolikagemälde nach Entwurf von Anton Dietrich (1833 bis 1904), ausgeführt 1896 bei Villeroy & Boch
## Eigene Zeichnungen der Wahrzeichen

Keine fremden Vorlagen im Bild, keine Lizenzpflichten. Vollständige Liste in `landmarks/CREDITS.md`.

- Residenzschloss: landmarks/schloss_sgraffito.png, schloss_schrift.png, schloss_relief.png, schloss_fresko.png
  (gezeichnet mit tools/blender/landmarks/schloss_bilder.py)
- veg_boden_col.png und veg_boden_nrm.png (Bodenpflanzen, tools/blender/veg_boden.py): ambientCG LeafSet017 und LeafSet029
  (Efeu), Poly Haven nettle_plant (Brennnessel) und weed_plant_02 (Ampfer). Samenstand und Stängel sind gerechnet.

## Belag der Wege, Plätze und Grünflächen (assets/strasse/belag/*.json)

Keine Textur, sondern abgeleitete Kartendaten: je Kachel ein Bild mit dem Belag aus OpenStreetMap (`surface`, `landuse`,
`leisure`, `natural`), Abruf 24.12.2026, erzeugt mit tools/wegebelag.py. © OpenStreetMap-Mitwirkende
(https://www.openstreetmap.org/copyright), Lizenz ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1-0/). Die Dateien stehen
ebenfalls unter der ODbL.

`assets/strasse/boden.json` (Korrekturen des Höhenrasters auf Fahrbahnen und Plätzen, tools/bodenkorrektur.py) ist aus dem
Geländemodell DGM1 abgeleitet: © GeoSN, Datenlizenz Deutschland, Namensnennung, Version 2.0.
`assets/strasse/wege/*.json` (Ränder der Gehwege und Plätze, tools/wegraender.py) ist aus den Bodenmasken der Kacheln gerechnet. Wo
Rasen statt Pflaster liegt, entscheidet dort und in `belag` der Bewuchsindex aus dem Infrarot-Luftbild: © GeoSN, Datenlizenz
Deutschland, Namensnennung, Version 2.0. Der Gehwegbelag je Straßenseite stammt aus OpenStreetMap (ODbL 1.0).
`assets/strasse/gleis/*.json` (Kante des Gleispflasters, tools/gleispflaster.py) ist aus den Gleislinien von OpenStreetMap
abgeleitet: © OpenStreetMap-Mitwirkende, ODbL 1.0.

`damage/damage_detail.png` (Kratzer, Lackabplatzer, Wolken und feine Beulen für beschädigte Fahrzeuge) und
`damage/damage_crumple.png` (Knickmuster für zerknülltes Blech, 3D-Textur) sind vollständig gerechnet mit tools/damage/texture.py, ohne fremde Vorlage.
`damage/damage_fire.png` (Flammen als Bildfolge) stammt aus einer eigenen Strömungsrechnung, tools/damage/fire.py, ebenfalls ohne fremde Vorlage.

## Fußgänger (assets/models/peds/ped_frau1.*, ped_mann1.*, ped_cloth_*, ped_hair_*)

Gebaut mit tools/peds/build.py aus Daten des Projekts MakeHuman, alle CC0 1.0. Urheber laut Dateikopf: Data Collection AB,
Joel Palmius und Jonas Hauquier (2020), im Paket als "makehuman_system" geführt.

- Grundkörper `hm08` und Formziele: https://github.com/makehumancommunity/mpfb2, Commit
  30c159e4632ce72a6c0c6ec9650987cf432608cc, Ordner src/mpfb/data (LICENSE.ASSETS.md: CC0)
- Kleidung, Schuhe, Haare, Brauen, Wimpern, Augen und Haut: Paket makehuman_system_assets,
  https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip,
  SHA-256 b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107. Die verwendeten Teile stehen einzeln in MANIFEST.json.

Bearbeitet: Jede Figur mischt drei Herkunftsformen, mehrere Gesichtsziele und zwei Hautbilder, sie bildet keine bestimmte Person
ab. Übernommen sind nur Kopf, Hals und Hände sowie die Kleidung, der Körper darunter ist nicht enthalten. Von den Bildern der
Kleidung bleiben Falten und Helligkeitsmuster, Farben und Aufdrucke nicht. Knochengewichte, Umhängetasche, Strähnen am
Haaransatz und Fernstufen sind selbst gerechnet, Skelett und Bewegungen stammen aus tools/blender/peds_build.py.

## Amtliche Gebäudedaten in `assets/models/facade/`

`lod2_heights/` (Höhenkorrektur je Gebäudeteil) und `lod2_parts/` (Gebäudeteile jenseits der Kachelgrenzen) sind mit
`tools/lod2_heights.py` und `tools/lod2_parts.py` aus den 3D-Gebäudemodellen LoD2 abgeleitet:
© GeoSN – Staatsbetrieb Geobasisinformation und Vermessung Sachsen, Datenlizenz Deutschland – Namensnennung – Version 2.0
(https://www.govdata.de/dl-de/by-2-0), Daten bearbeitet.

`dom_blocks/` (zu niedrig vermessene Neubauten) ist mit `tools/dom_heights.py` und `tools/dom_blocks.py` aus dem digitalen
Oberflächenmodell DOM1 und den Grundrissen des LoD2 abgeleitet, Quelle und Lizenz wie oben. Darin mit `tools/osm_neubau.py`
ergänzte Häuser (Kennung `DESNATosm…`), die im LoD2 fehlen: Grundriss, Geschosszahl und Hausnummer aus OpenStreetMap,
© OpenStreetMap-Mitwirkende, ODbL 1.0 (https://www.openstreetmap.org/copyright), Höhe aus dem DOM1.

`leerstand.json` (Ruinen, leerstehende Häuser, Baustellen) und `betrieb.json` (Betriebsbauten auf Bahn- und
Industrieflächen), die Baujahre in `baujahr.json`,
die gezählten Geschosse in `geschosse.json` und die Ladenarten in `ladenart.json` stammen aus OpenStreetMap: © OpenStreetMap-Mitwirkende, ODbL 1.0
(https://www.openstreetmap.org/copyright).
- Schloss Pillnitz: pillnitz/chinoiserie.png (Figuren, Pagoden, Vögel und Pflanzen der gemalten Friese und Wandfelder) und
  pillnitz/gitter.png (Geländer), gezeichnet mit tools/blender/pillnitz/malerei.py, keine Fotovorlage im Bild
- veg_beet_col.res (Beetpflanze, tools/blender/veg_beet.py): Blätter aus veg_boden_col.png (Poly Haven nettle_plant und
  weed_plant_02), die Blüten sind gezeichnet.

## assets/models/loebtau/sued

Abgeleitete Kartendaten für Löbtau Süd, erzeugt mit tools/loebtau/sued/ (neubau.py, parks.py, aussehen.py, luftfarben.py, mansarden.py,
parkflaechen.py, sport.py, baeume.py, traufen.py, knoten.py): Umrisse, Geschosszahlen, Dachformen, Hausnummern, Spielgeräte, Einzelbäume, Hecken und Parkwege aus OpenStreetMap, © OpenStreetMap-Mitwirkende
(https://www.openstreetmap.org/copyright), ODbL 1.0. Höhen und Dachformen aus dem Oberflächenmodell DOM1, Dachfarben, Wegbreiten und
Platzflächen nach dem Luftbild DOP20: © GeoSN, Datenlizenz Deutschland, Namensnennung, Version 2.0.

Die Modelle sp_*.glb (Spielgeräte), pk_*.glb (Stücke der Parks und des Straßenraums), helm_*.glb, giebel_*.glb, eck_*.glb, turm_*.glb,
dach_*.glb, balkon_*.glb, gaube_*.glb, attika_*.glb, loggia_*.glb und vor_*.glb (Turmaufsätze, Ziergiebel, Eckgeschosse, Sandsteinbalkone, Sandsteingauben, Attiken, Loggia und Säulenlaube), zaun_*.glb und tor_*.glb (Einfriedung der 35. Oberschule) sowie bau_*.glb
(Turnhalle Bünaustraße, Sporthalle der 35. Oberschule, Geschäftshäuser Kesselsdorfer Straße 1, 2 bis 6 und 8, Wohnblock Löbtauer Straße von 2026, 35. Grundschule mit Anbau, Stützmauern am Rathauspark, an der Anton-Weck-Straße, über der Weißeritz und in Höfen an der Tharandter Straße, zwei Tiefgaragenrampen, Wohn- und Geschäftshäuser Reisewitzer Straße 5, 68, 72, 78 und 80, Tharandter Straße 13 und 74) sind eigene Arbeiten, erzeugt mit
tools/loebtau/sued/spielgeraete.py, parkstuecke.py, helme.py, bauten.py, knoten.py, schule12.py, haeuser22.py und mauern.py, ohne Bildtexturen. Fotos bei Wikimedia Commons (Häuser am
Bonhoefferplatz, am Ebertplatz, an der Reisewitzer, Tharandter, Hainsberger, Bünau-, Würzburger, Anton-Weck-, Clara-Zetkin-, Clara-Viebig-,
Waldheimer, Frankenberg-, Post-, Schilling- und Wernerstraße, am Schillingplatz, dazu die Kategorien Zentralhaltestelle Kesselsdorfer Straße, Kesselsdorfer Straße, Löbtau-Passage, Drei-Kaiser-Hof und
35. Oberschule Dresden, darunter die Reihe 17.6.2.40 des Stadtarchivs Dresden, nach der die Häuser aus haeuser22.py vermessen sind) sowie die Broschüren und
Ausstellungstafeln der Landeshauptstadt Dresden zur Stadterneuerung in Löbtau (www.dresden.de, 2018 bis 2025) dienten nur zum Ansehen von Form und
Farbe und zum Abmessen der Fensterlagen, es ist kein Bildinhalt übernommen. Wandfarben und Material der übrigen Häuser (luftfarben.py)
sind an den Orthophotos der Landeshauptstadt Dresden, Jahrgänge 2003 bis 2025/2026, abgelesen (WMS unter kommisdd.dresden.de, als offene Daten
gekennzeichnet, ohne Gebühren und Zugriffsbeschränkung laut Dienstbeschreibung), ebenso Lage, Maße und Linien der Kunststoffplätze und
Spielflächen (sport.py). Auch daraus ist kein Bildinhalt übernommen. Schrift und Beschilderung der Tafeln und Kunstwerke sind weggelassen.
